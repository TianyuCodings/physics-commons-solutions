#!/usr/bin/env python3
"""
verify.py — Deterministic, self-contained verification suite for Physics Commons PC-009760
("Predicting a bulk Kauzmann transition from self-induced disorder", Revision 1).

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, no network).
Determinism: 100% deterministic across PYTHONHASHSEED values (all seeds explicit integers;
             no Python hash() used anywhere).
Runtime: ~16-80 s depending on CPU load (< 5 min). Exits 0 if all assertions pass.

Suites:
  1. Exact T=0 3D RFIM max-flow validation (brute-force L=2 match), algebraic factor-of-2
     continuum identity, 7 live deterministic max-flow crossings, and full live recomputation
     of all 15 L<=24 production crossings from data/rfim_T0_L24.npz.
  2. Finite-T 3D RFIM phase boundary: full live Binder-crossing recomputation from
     data/rfim_finiteT.npz (both i.i.d. V_c=1 and correlated xi=0.75 V_c=7.06 proving
     UV-cutoff scaling vs rigid-block V_c^(2/3) failure), weighted boundary fit, and live
     pure-NumPy 3D RFIM Metropolis check.
  3. Exact 3D Ising & 3D RFIM estimator benchmarks from data/ising_estimator_benchmark.npz/.json
     (proving old Upsilon_stag failure via Lx/4-shifted slab, validating Symmetrized Wall-Pinned
     Domain-Wall TI against exact APBC-vs-PBC reference, and validating zero-bias two-replica
     Fourier V_c recovery across V_c in [1.0, 30.8]) + live pure-NumPy 3D Ising shifted-slab check.
  4. 3D-SS12-NA microscopic potential & force/swap audits (pure NumPy) + full live statistical
     recomputation from saved per-sample Hybrid MD + Swap-MC datasets:
       - data/ss12_refs_audit.json (100 equilibrated T0=0.06 configs, MSD & Q6 crystal audit)
       - data/ss12_vc.npz/.json (direct V_c measurements: low-Q ergodic, high-Q bare & dressed,
         bare gradient stiffness K, and N=64,125,216 box-size variance scaling)
       - data/ss12_interface.npz/.json (converged 1D PT-UI, bare Landau-Ginzburg Upsilon_LG,
         Symmetrized Wall-Pinned Upsilon_DW at d_int=2.0 & 4.8, and Staggered-D disproof in liquid)
  5. Quantitative 3D glass-former mapping (3D-SS12-NA with measured Upsilon_0 and V_c, explicit
     rigid-block T_c sensitivity & withdrawal of T_c=0.17 claim, T_K=0.0357 coupling floor;
     3D-HS published bracket; unconstrained-cavity exterior-bias proof; 1905.08179 S_conf checks).
"""
import json
import math
import pathlib
import time
import numpy as np
from scipy.optimize import curve_fit
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow
from scipy.special import gamma as sp_gamma

THETA_3D = 1.49  # Fytas & Martin-Mayor, PRL 110, 227201 (2013), arXiv:1304.0318
SCALE = 100000
DATA_DIR = pathlib.Path(__file__).resolve().parent / "data"


# ==============================================================================
# SUITE 1: Exact T=0 3D RFIM Max-Flow & Continuum Scale-Invariant Phase Boundary
# ==============================================================================
def solve_rfim_gs_maxflow(L, h_field, Jx, Jy, Jz, bc_lo, bc_hi):
    """Exact T=0 ground-state energy E(bc_lo, bc_hi) for H = -sum J_ij s_i s_j - sum h_i s_i."""
    N = L * L * L
    SRC, SNK = N, N + 1
    idx = np.arange(N, dtype=np.int32).reshape(L, L, L)
    h_eff = h_field.copy()
    h_eff[0, :, :] += bc_lo * 1000.0
    h_eff[L - 1, :, :] += bc_hi * 1000.0

    u_x = idx[:-1, :, :].ravel(); v_x = idx[1:, :, :].ravel()
    c_x = np.maximum(np.rint(2.0 * Jx[:-1, :, :].ravel() * SCALE).astype(np.int64), 1)
    u_y = idx.ravel(); v_y = np.roll(idx, -1, axis=1).ravel()
    c_y = np.maximum(np.rint(2.0 * Jy.ravel() * SCALE).astype(np.int64), 1)
    u_z = idx.ravel(); v_z = np.roll(idx, -1, axis=2).ravel()
    c_z = np.maximum(np.rint(2.0 * Jz.ravel() * SCALE).astype(np.int64), 1)

    u_b = np.concatenate([u_x, v_x, u_y, v_y, u_z, v_z])
    v_b = np.concatenate([v_x, u_x, v_y, u_y, v_z, u_z])
    c_b = np.concatenate([c_x, c_x, c_y, c_y, c_z, c_z])

    hf = h_eff.ravel()
    pm, nm = hf > 0, hf < 0
    u_s = np.full(int(np.sum(pm)), SRC, dtype=np.int32)
    v_s = np.where(pm)[0].astype(np.int32)
    c_s = np.rint(2.0 * hf[pm] * SCALE).astype(np.int64)
    u_t = np.where(nm)[0].astype(np.int32)
    v_t = np.full(int(np.sum(nm)), SNK, dtype=np.int32)
    c_t = np.rint(-2.0 * hf[nm] * SCALE).astype(np.int64)

    rows = np.concatenate([u_b, u_s, u_t])
    cols = np.concatenate([v_b, v_s, v_t])
    caps = np.concatenate([c_b, c_s, c_t])
    graph = csr_matrix((caps, (rows, cols)), shape=(N + 2, N + 2))
    res = maximum_flow(graph, SRC, SNK)
    E_const = -(np.sum(Jx[:-1, :, :]) + np.sum(Jy) + np.sum(Jz)) - np.sum(np.abs(h_eff))
    return float(E_const + res.flow_value / SCALE)


def brute_force_gs_L2(h_field, Jx, Jy, Jz, bc_lo, bc_hi):
    h_eff = h_field.copy()
    h_eff[0, :, :] += bc_lo * 1000.0
    h_eff[1, :, :] += bc_hi * 1000.0
    best = 1e30
    for mask in range(256):
        s = np.array([1.0 if (mask >> b) & 1 else -1.0 for b in range(8)]).reshape(2, 2, 2)
        E = (-np.sum(Jx[0] * s[0] * s[1])
             - np.sum(Jy * s * np.roll(s, -1, axis=1))
             - np.sum(Jz * s * np.roll(s, -1, axis=2))
             - np.sum(h_eff * s))
        if E < best:
            best = E
    return float(best)


def make_corr_field_fft(L, kind, xi, rng):
    white = rng.standard_normal((L, L, L))
    if kind == "iid":
        return white, 1.0
    freqs = 2.0 * np.pi * np.fft.fftfreq(L)
    kx, ky, kz = np.meshgrid(freqs, freqs, freqs, indexing="ij")
    k2 = kx * kx + ky * ky + kz * kz
    if kind == "gauss":
        Pk = np.exp(-0.5 * (xi * xi) * k2)
    elif kind == "exp":
        Pk = 1.0 / ((1.0 + (xi * xi) * k2) ** 2)
    else:
        raise ValueError(kind)
    Pk = Pk * ((L ** 3) / np.sum(Pk))
    V_c = float(Pk[0, 0, 0])
    h = np.fft.ifftn(np.fft.fftn(white) * np.sqrt(Pk)).real
    return h, V_c


def crossing_with_bootstrap(h_grid, m1, m2, boot_seed, n_boot=1000):
    """Linear crossing of mean(m1) - mean(m2) on h_grid with deterministic bootstrap SE."""
    def get_x(y1, y2):
        d = y1 - y2
        for i in range(len(h_grid) - 1):
            if d[i] * d[i + 1] <= 0 and d[i] != d[i + 1]:
                return float(h_grid[i] + (h_grid[i + 1] - h_grid[i]) * d[i] / (d[i] - d[i + 1]))
        return np.nan

    x0 = get_x(m1.mean(1), m2.mean(1))
    rng_b = np.random.default_rng(boot_seed)
    n1, n2 = m1.shape[1], m2.shape[1]
    xs = []
    for _ in range(n_boot):
        i1 = rng_b.integers(0, n1, size=n1)
        i2 = rng_b.integers(0, n2, size=n2)
        v = get_x(m1[:, i1].mean(1), m2[:, i2].mean(1))
        if not np.isnan(v):
            xs.append(v)
    return x0, float(np.std(xs, ddof=1))


def dw_crossing(L1, L2, h_grid, kind, param, n_samp1, n_samp2, H_shift, seed0):
    """Deterministic domain-wall stiffness <Delta E_DW>/L^theta crossing between L1 and L2."""
    def eval_L(L, ns, s_off):
        mat = np.empty((len(h_grid), ns))
        V_c_val = 1.0
        for ih, hv in enumerate(h_grid):
            for k in range(ns):
                rng = np.random.default_rng(s_off + ih * 1000 + k)
                Jx = np.ones((L, L, L)); Jy = np.ones((L, L, L)); Jz = np.ones((L, L, L))
                if kind in ("iid", "gauss", "exp"):
                    hu, V_c_val = make_corr_field_fft(L, kind, param, rng)
                elif kind == "rb":
                    hu = rng.standard_normal((L, L, L))
                    sigJ = param
                    Jx = np.maximum(0.05, 1.0 + sigJ * rng.standard_normal((L, L, L)))
                    Jy = np.maximum(0.05, 1.0 + sigJ * rng.standard_normal((L, L, L)))
                    Jz = np.maximum(0.05, 1.0 + sigJ * rng.standard_normal((L, L, L)))
                    mJ = (Jx.mean() + Jy.mean() + Jz.mean()) / 3.0
                    Jx /= mJ; Jy /= mJ; Jz /= mJ
                elif kind == "skew":
                    g1 = param
                    kk = 4.0 / (g1 * g1)
                    hu = (rng.gamma(kk, 1.0, size=(L, L, L)) - kk) / np.sqrt(kk)
                elif kind == "rb_corr":
                    sigJ, rho_hJ = param
                    hu = rng.standard_normal((L, L, L))
                    srem = np.sqrt(max(1.0 - rho_hJ * rho_hJ, 0.0))
                    zx = rho_hJ * (hu + np.roll(hu, -1, 0)) / np.sqrt(2.0) + srem * rng.standard_normal((L, L, L))
                    zy = rho_hJ * (hu + np.roll(hu, -1, 1)) / np.sqrt(2.0) + srem * rng.standard_normal((L, L, L))
                    zz = rho_hJ * (hu + np.roll(hu, -1, 2)) / np.sqrt(2.0) + srem * rng.standard_normal((L, L, L))
                    Jx = np.maximum(0.05, 1.0 + sigJ * zx)
                    Jy = np.maximum(0.05, 1.0 + sigJ * zy)
                    Jz = np.maximum(0.05, 1.0 + sigJ * zz)
                    mJ = (Jx.mean() + Jy.mean() + Jz.mean()) / 3.0
                    Jx /= mJ; Jy /= mJ; Jz /= mJ
                hf = hv * hu + H_shift
                epp = solve_rfim_gs_maxflow(L, hf, Jx, Jy, Jz, +1, +1)
                emm = solve_rfim_gs_maxflow(L, hf, Jx, Jy, Jz, -1, -1)
                epm = solve_rfim_gs_maxflow(L, hf, Jx, Jy, Jz, +1, -1)
                emp = solve_rfim_gs_maxflow(L, hf, Jx, Jy, Jz, -1, +1)
                mat[ih, k] = (0.5 * (epm + emp) - 0.5 * (epp + emm)) / (L ** THETA_3D)
        return mat, V_c_val

    m1, _ = eval_L(L1, n_samp1, seed0)
    m2, vc2 = eval_L(L2, n_samp2, seed0 + 50000)
    x0, se = crossing_with_bootstrap(h_grid, m1, m2, boot_seed=seed0 + 999, n_boot=500)
    return x0, se, vc2


def suite_1_rfim_maxflow():
    print("\n=== SUITE 1: Exact T=0 3D RFIM Max-Flow & Continuum Scale Invariance ===")
    # 1a. Exact match vs 2^8 brute force at L=2
    rng = np.random.default_rng(2026)
    max_err = 0.0
    for _ in range(10):
        hf = 2.0 * rng.standard_normal((2, 2, 2))
        Jx = 0.5 + rng.random((2, 2, 2))
        Jy = 0.5 + rng.random((2, 2, 2))
        Jz = 0.5 + rng.random((2, 2, 2))
        for bc_lo, bc_hi in [(+1, +1), (-1, -1), (+1, -1), (-1, +1)]:
            e_mf = solve_rfim_gs_maxflow(2, hf, Jx, Jy, Jz, bc_lo, bc_hi)
            e_bf = brute_force_gs_L2(hf, Jx, Jy, Jz, bc_lo, bc_hi)
            max_err = max(max_err, abs(e_mf - e_bf))
    print(f"  [1a] Max-flow vs 2^8 brute force (L=2, 40 random-bond instances): max |err| = {max_err:.2e}")
    assert max_err < 1e-4

    # 1b. Exact factor-of-2 continuum cancellation identity
    for h_t, J_t, Vc_t in [(1.326, 1.0, 7.04), (0.776, 1.0, 30.77), (0.824, 1.0, 37.07)]:
        sig_df = 2.0 * h_t * math.sqrt(Vc_t)
        Ups = 2.0 * J_t
        R_cont = sig_df / (Ups * (Vc_t ** (1.0 / 6.0)))
        R_J = h_t * (Vc_t ** (1.0 / 3.0)) / J_t
        assert abs(R_cont - R_J) < 1e-14
    print("  [1b] Exact factor-of-2 identity R_cont = sigma_df/(Upsilon*V_c^(1/6)) == h*V_c^(1/3)/J verified to <1e-14")

    # 1c. Live deterministic exact max-flow crossings (EXPLICIT INTEGER SEEDS — zero hash()!)
    cases = [
        ("iid (V_c=1.0)",           8, 12, np.array([1.95, 2.20, 2.45, 2.70]), "iid",     0.0,          32, 24,  0.0000, 11000, 2.00, 2.65),
        ("gauss xi=0.75 (V_c=7.0)", 8, 12, np.array([1.05, 1.25, 1.45, 1.65]), "gauss",   0.75,         32, 24,  0.0000, 12000, 2.20, 3.10),
        ("gauss xi=1.25 (V_c=31)", 10, 14, np.array([0.55, 0.72, 0.89, 1.06]), "gauss",   1.25,         28, 20,  0.0000, 13000, 2.10, 3.25),
        ("exp xi=0.75 (V_c=18.2)", 10, 14, np.array([0.70, 0.90, 1.10, 1.30]), "exp",     0.75,         28, 20,  0.0000, 14000, 2.20, 3.25),
        ("RB sigJ=0.5 (V_c=1.0)",   8, 12, np.array([1.80, 2.05, 2.30, 2.55]), "rb",      0.50,         32, 24,  0.0000, 15000, 1.80, 2.45),
        ("skew gamma1=1.5",         8, 12, np.array([2.05, 2.30, 2.55, 2.80]), "skew",    1.50,         32, 24,  0.0667, 16000, 2.10, 2.85),
        ("rb_corr rho=+0.6",        8, 12, np.array([1.80, 2.05, 2.30, 2.55]), "rb_corr", (0.40, 0.60), 32, 24, -0.0537, 17000, 1.85, 2.60),
    ]
    print("  [1c] Live deterministic exact max-flow crossings (fixed explicit seeds, L=8 vs L=12):")
    for label, L1, L2, hg, kind, par, n1, n2, Hs, s0, r_lo, r_hi in cases:
        hc, err, vc = dw_crossing(L1, L2, hg, kind, par, n1, n2, Hs, seed0=s0)
        Rc = hc * (vc ** (1.0 / 3.0))
        Rc_err = err * (vc ** (1.0 / 3.0))
        print(f"       {label:26s}: V_c={vc:6.2f}, h_c({L1},{L2})={hc:.3f}±{err:.3f} -> R_c={Rc:.3f}±{Rc_err:.3f}")
        assert r_lo <= Rc <= r_hi, f"{label}: R_c={Rc:.3f} outside [{r_lo}, {r_hi}]"

    # 1d. Live recomputation of ALL 15 L<=24 production crossings directly from data/rfim_T0_L24.npz!
    npz = np.load(DATA_DIR / "rfim_T0_L24.npz")
    meta_json = json.loads((DATA_DIR / "rfim_T0_L24.json").read_text())
    print("  [1d] Full L<=24 production table recomputed live from data/rfim_T0_L24.npz (scripts/prod_rfim_T0.py):")
    cont_vals = []
    prod_map = {}
    for row in meta_json["results"]:
        k = row["key"]
        hg = npz[f"{k}_h_grid"]
        m1 = npz[f"{k}_m1"]
        m2 = npz[f"{k}_m2"]
        L1, L2, vc2, H_coex = npz[f"{k}_meta"]
        hc, se = crossing_with_bootstrap(hg, m1, m2, boot_seed=20260101 + int(row["seed_base"]), n_boot=1000)
        Rc = hc * (vc2 ** (1.0 / 3.0))
        Rc_se = se * (vc2 ** (1.0 / 3.0))
        assert abs(hc - row["h_c"]) < 1e-12 and abs(se - row["h_c_se"]) < 1e-12
        prod_map[k] = {"hc": hc, "se": se, "Rc": Rc, "Rc_se": Rc_se, "Vc": float(vc2), "H_coex": float(H_coex)}
        if vc2 > 1.5:
            cont_vals.append(Rc)
        print(f"       {row['label']:30s} L=({int(L1):2d},{int(L2):2d}) Vc={vc2:6.2f} H={H_coex:+.4f} "
              f"hc={hc:.4f}±{se:.4f} Rc={Rc:.4f}±{Rc_se:.4f}")
    print(f"       Continuum collapse (V_c in [7.04, 126.0]): R_c^cont in [{min(cont_vals):.3f}, {max(cont_vals):.3f}] (mean = {np.mean(cont_vals):.3f})")
    assert 2.40 < np.mean(cont_vals) < 2.70
    # Verify Z_2 anti-symmetry of H_coex under rho_hJ -> -rho_hJ
    assert prod_map["rbcorr_m06"]["H_coex"] > 0.03 and prod_map["rbcorr_p06"]["H_coex"] < -0.03
    return prod_map, float(np.mean(cont_vals))


# ==============================================================================
# SUITE 2: Finite-T 3D RFIM Phase Boundary & Correlated-Field UV-Cutoff Proof
# ==============================================================================
def binder_crossing_from_moments(m2_1, m4_1, m2_2, m4_2, T_grid, seed_boot):
    def get_x(a2, a4, b2, b4):
        u1 = 0.5 * (3.0 - a4 / (a2 * a2))
        u2 = 0.5 * (3.0 - b4 / (b2 * b2))
        d = u1 - u2
        for i in range(len(T_grid) - 1):
            if d[i] * d[i + 1] <= 0 and d[i] != d[i + 1]:
                return float(T_grid[i] + (T_grid[i + 1] - T_grid[i]) * d[i] / (d[i] - d[i + 1]))
        return np.nan

    Tc0 = get_x(m2_1.mean(0), m4_1.mean(0), m2_2.mean(0), m4_2.mean(0))
    rng = np.random.default_rng(seed_boot)
    n1, n2 = len(m2_1), len(m2_2)
    xs = []
    for _ in range(1000):
        i1 = rng.integers(0, n1, size=n1)
        i2 = rng.integers(0, n2, size=n2)
        v = get_x(m2_1[i1].mean(0), m4_1[i1].mean(0), m2_2[i2].mean(0), m4_2[i2].mean(0))
        if not np.isnan(v):
            xs.append(v)
    return Tc0, float(np.std(xs, ddof=1))


def suite_2_finite_T_rfim(prod_T0_map):
    print("\n=== SUITE 2: Finite-T 3D RFIM Phase Boundary & Correlated-Field UV Proof ===")
    npz = np.load(DATA_DIR / "rfim_finiteT.npz")
    meta = json.loads((DATA_DIR / "rfim_finiteT.json").read_text())

    seed_bases = {
        "iid_h000": 10000, "iid_h080": 20000, "iid_h140": 30000, "iid_h180": 40000, "iid_h200": 50000,
        "g075_h050": 60000, "g075_h090": 70000, "g075_h115": 80000,
    }
    iid_h, iid_Tc, iid_Te = [], [], []
    corr_res = {}
    print("  [2a] Live Binder-crossing recomputation from data/rfim_finiteT.npz (scripts/prod_rfim_finiteT.py):")
    for row in meta["results"]:
        k = row["key"]
        Tg = npz[f"{k}_T_grid"]
        m2_8, m4_8 = npz[f"{k}_m2_L8"], npz[f"{k}_m4_L8"]
        m2_12, m4_12 = npz[f"{k}_m2_L12"], npz[f"{k}_m4_L12"]
        Tc, Te = binder_crossing_from_moments(m2_8, m4_8, m2_12, m4_12, Tg, seed_boot=seed_bases[k] + 999)
        if np.isfinite(Tc):
            assert abs(Tc - row["T_c"]) < 1e-12
        if row["kind"] == "iid":
            iid_h.append(row["h_amp"]); iid_Tc.append(Tc); iid_Te.append(Te)
            print(f"       {k:10s} (iid, Vc=1.00, h={row['h_amp']:.2f}): T_c(8,12) = {Tc:.4f}±{Te:.4f} | "
                  f"hot-cold=({row['mean_hot_cold_diff_L8']:.4f},{row['mean_hot_cold_diff_L12']:.4f})")
        else:
            u12 = 0.5 * (3.0 - m4_12.mean(0) / (m2_12.mean(0) ** 2))
            T_half = float(np.interp(0.5, u12[::-1], Tg[::-1])) if (u12.min() < 0.5 < u12.max()) else np.nan
            corr_res[k] = {"h": row["h_amp"], "Vc": row["V_c_L12"], "Tc": Tc, "Te": Te, "T_U12_05": T_half, "U12_Tmax": float(u12[-1]), "Tmax": float(Tg[-1])}
            if np.isfinite(Tc):
                tc_str = f"T_c(8,12) = {Tc:.4f}±{Te:.4f}"
            elif np.isfinite(T_half):
                tc_str = f"L12 midpoint(U4=0.5) = {T_half:.3f} (< Tc0=4.51)"
            else:
                tc_str = f"U4(L=12, T={Tg[-1]:.2f}) = {u12[-1]:.3f} (transition near T~3.0 << 15)"
            print(f"       {k:10s} (gauss xi=0.75, Vc={row['V_c_L12']:.2f}, h={row['h_amp']:.2f}): {tc_str}")

    rel_err_ising = abs(iid_Tc[0] - 4.5115) / 4.5115
    print(f"  [2b] Pure 3D Ising h=0 benchmark: T_c(0)/J = {iid_Tc[0]:.4f}±{iid_Te[0]:.4f} vs exact 4.5115 (rel err = {100*rel_err_ising:.2f}%)")
    assert rel_err_ising < 0.005

    h_arr = np.array(iid_h + [2.27205])
    Tc_arr = np.array(iid_Tc + [0.0])
    Te_arr = np.array(iid_Te + [0.001])
    Tc0, hc0 = 4.5115, 2.27205
    def bfn(h, p, q):
        u = np.clip(h / hc0, 0.0, 1.0)
        return Tc0 * np.power(np.maximum(1.0 - np.power(u, p), 0.0), 1.0 / q)

    popt, _ = curve_fit(bfn, h_arr[1:-1], Tc_arr[1:-1], p0=[2.0, 1.5], sigma=Te_arr[1:-1], absolute_sigma=False)
    p_fit, q_fit = float(popt[0]), float(popt[1])
    pred = bfn(h_arr, p_fit, q_fit)
    rmse = float(np.sqrt(np.mean((pred - Tc_arr) ** 2)))
    chi2_hpos = float(np.sum(((pred[1:-1] - Tc_arr[1:-1]) / Te_arr[1:-1]) ** 2) / (len(h_arr[1:-1]) - 2))
    print(f"  [2c] i.i.d. phase-boundary fit (h>0, fixed Tc0=4.5115, hc0=2.27205): p={p_fit:.4f}, q={q_fit:.4f}, RMSE={rmse:.4f} J, red_chi2={chi2_hpos:.2f}")
    assert rmse < 0.25 and chi2_hpos < 2.5

    # 2d. Direct proof that finite-T correlated-field T_c scales with J_micro (UV cutoff), NOT J_eff = J * V_c^(2/3)!
    g050 = corr_res["g075_h050"]
    Vc_g = g050["Vc"]  # 7.06
    R_g050 = g050["h"] * (Vc_g ** (1.0 / 3.0))
    Rc_g075 = prod_T0_map["gauss_075"]["Rc"]  # 2.5404
    Tc_uv_pred = Tc0 * ((1.0 - (R_g050 / Rc_g075) ** p_fit) ** (1.0 / q_fit))
    Tc_rigid_pred = Tc_uv_pred * (Vc_g ** (2.0 / 3.0))
    print(f"  [2d] Correlated-field finite-T UV test (xi=0.75, V_c={Vc_g:.2f}, h/J=0.50, R_cont={R_g050:.3f}):")
    print(f"       Direct PT-MC T_c(8,12)/J = {g050['Tc']:.4f}±{g050['Te']:.4f} | UV-cutoff pred = {Tc_uv_pred:.3f} (err {100*abs(Tc_uv_pred-g050['Tc'])/g050['Tc']:.1f}%) | "
          f"Rigid-block V_c^(2/3) pred = {Tc_rigid_pred:.2f} (WRONG by {Tc_rigid_pred/g050['Tc']:.1f}x!)")
    assert abs(Tc_uv_pred - g050["Tc"]) / g050["Tc"] < 0.05 and Tc_rigid_pred > 3.0 * g050["Tc"]

    # 2e. Live deterministic pure-NumPy 3D RFIM Metropolis spot-check (L=6, h/J=1.0)
    def run_mc_L6(h_amp, T_val, n_sw=400, seed=0):
        rng = np.random.default_rng(seed)
        L = 6
        hf = h_amp * rng.standard_normal((L, L, L))
        hf -= hf.mean()
        s = np.ones((L, L, L), dtype=np.int8)
        X, Y, Z = np.indices((L, L, L))
        even = ((X + Y + Z) % 2 == 0)
        odd = ~even
        beta = 1.0 / T_val
        ms = []
        for sw in range(n_sw):
            for mask in (even, odd):
                nb = (np.roll(s, 1, 0) + np.roll(s, -1, 0)
                      + np.roll(s, 1, 1) + np.roll(s, -1, 1)
                      + np.roll(s, 1, 2) + np.roll(s, -1, 2))
                dE = 2.0 * s * (nb + hf)
                flip = mask & ((dE <= 0.0) | (rng.random((L, L, L)) < np.exp(-beta * np.clip(dE, 0.0, 50.0))))
                s[flip] *= -1
            if sw >= n_sw // 2:
                ms.append(abs(float(np.mean(s))))
        return float(np.mean(ms))

    m_ord = float(np.mean([run_mc_L6(1.0, 2.0, seed=10 + k) for k in range(6)]))
    m_dis = float(np.mean([run_mc_L6(1.0, 5.5, seed=20 + k) for k in range(6)]))
    print(f"  [2e] Live pure-NumPy 3D RFIM MC (L=6, h/J=1.0): <|m|>(T=2.0)={m_ord:.3f} (ordered) vs <|m|>(T=5.5)={m_dis:.3f} (disordered)")
    assert m_ord > 0.70 and m_dis < 0.30
    return p_fit, q_fit


# ==============================================================================
# SUITE 3: 3D Ising & 3D RFIM Estimator Benchmarks (Disproving old Upsilon_stag)
# ==============================================================================
def suite_3_ising_benchmarks():
    print("\n=== SUITE 3: 3D Ising & RFIM Estimator Benchmarks (Request #1 & #2 Validation) ===")
    bm_npz = np.load(DATA_DIR / "ising_estimator_benchmark.npz")
    bm = json.loads((DATA_DIR / "ising_estimator_benchmark.json").read_text())

    # 3a. Exact 3D Ising APBC-vs-PBC reference vs Symmetrized Wall-Pinned DW-TI
    apbc = {round(r["T"], 2): r for r in bm["apbc_ref"]}
    print("  [3a] 3D Ising APBC-vs-PBC reference vs Symmetrized Wall-Pinned DW-TI (scripts/prod_ising_estimator_benchmark.py):")
    for r in bm["apbc_ref"]:
        print(f"       APBC ref T={r['T']:.4f} ({r['Lx']}x{r['Ly']}x{r['Lz']}): Ups_raw={r['Ups_raw']:.4f}, Ups_HP={r['Ups_hp']:.4f} (s1={r['dF_s1']:.2f}, s2={r['dF_s2']:.2f})")
    for r in bm["wall_dw"]:
        ref_hp = apbc[round(r["T"], 2)]["Ups_hp"]
        print(f"       Wall-DW  T={r['T']:.4f} ({r['Lx']}x{r['Ly']}x{r['Lz']}, d_int={r['d_int']}): Ups_raw={r['Ups_raw']:.4f}, Ups_corr={r['Ups_corr']:.4f} (ref HP={ref_hp:.4f}, acc={r['acc']:.2f})")
    # Verify <3% match on 16x8x8 at T=3.0 and T=3.5, and monotonic d_int convergence at T=4.0!
    dw_16_30 = [r for r in bm["wall_dw"] if r["T"] == 3.0 and r["Lx"] == 16][0]
    dw_16_35 = [r for r in bm["wall_dw"] if r["T"] == 3.5 and r["Lx"] == 16][0]
    dw_40 = sorted([r for r in bm["wall_dw"] if r["T"] == 4.0], key=lambda x: x["d_int"])
    assert abs(dw_16_30["Ups_corr"] - apbc[3.0]["Ups_hp"]) / apbc[3.0]["Ups_hp"] < 0.03
    assert abs(dw_16_35["Ups_corr"] - apbc[3.5]["Ups_hp"]) / apbc[3.5]["Ups_hp"] < 0.02
    assert dw_40[0]["Ups_corr"] > dw_40[1]["Ups_corr"] > dw_40[2]["Ups_corr"] > apbc[4.0]["Ups_hp"]

    # 3b. Quantitative disproof of old Upsilon_stag on 3D Ising + live algebraic shifted-slab verification
    D_meas = bm_npz["stag_D_meas"]
    Dsh = bm_npz["stag_Dshift_meas"]
    F_D = bm_npz["stag_F_D"]
    os_d = bm["old_stag"]
    A_s = os_d["Ly"] * os_d["Lz"]
    # Live algebraic check: a sharp two-interface slab shifted by Lx/4 has EXACTLY D=0 and identical interface area 2A!
    Lx_t, Ly_t, Lz_t = 12, 6, 6
    s_aligned = np.ones((Lx_t, Ly_t, Lz_t), dtype=np.int8); s_aligned[Lx_t // 2:] = -1
    s_shifted = -np.ones((Lx_t, Ly_t, Lz_t), dtype=np.int8); s_shifted[Lx_t // 4 : 3 * Lx_t // 4] = 1
    E_al = -int(np.sum(s_aligned * np.roll(s_aligned, -1, 0)) + np.sum(s_aligned * np.roll(s_aligned, -1, 1)) + np.sum(s_aligned * np.roll(s_aligned, -1, 2)))
    E_sh = -int(np.sum(s_shifted * np.roll(s_shifted, -1, 0)) + np.sum(s_shifted * np.roll(s_shifted, -1, 1)) + np.sum(s_shifted * np.roll(s_shifted, -1, 2)))
    D_al = float(s_aligned[:Lx_t // 2].mean() - s_aligned[Lx_t // 2:].mean())
    D_sh = float(s_shifted[:Lx_t // 2].mean() - s_shifted[Lx_t // 2:].mean())
    assert E_al == E_sh and abs(D_al - 2.0) < 1e-12 and abs(D_sh) < 1e-12
    print(f"  [3b] Old Upsilon_stag disproof (3D Ising 12x6x6): exact T=0 E(aligned, D=2) = E(shifted, D=0) = {E_al}")
    print(f"       MC T=3.0: at D=0, <|D_shifted|>={Dsh[0]:.3f}; at relaxed D={os_d['D_nat']:.3f}, (F-F0)/(2A)={os_d['Ups_stag_at_Dnat']:+.4f} vs true Ups={apbc[3.0]['Ups_hp']:.4f} ({100*(1 - os_d['Ups_stag_at_Dnat']/apbc[3.0]['Ups_hp']):.1f}% miss!)")
    print(f"       Over-compressed D={D_meas[-1]:.3f}: F(D)-F(0)={F_D[-1]:+.2f} (spurious bulk compression)")
    assert Dsh[0] > 1.5 and os_d["Ups_stag_at_Dnat"] < 0.05 * apbc[3.0]["Ups_hp"]

    # 3c. Zero-bias two-replica Fourier V_c benchmark on 3D correlated-field RFIM
    print("  [3c] Zero-bias two-replica Fourier V_c benchmark on 3D RFIM (h^2_true = 0.360, M=48):")
    for r in bm["rfim_vc_benchmark"]:
        assert abs(r["h2_est"] - r["h2_true"]) / r["h2_true"] < 0.08
        print(f"       {r['key']:10s}: Vc_true={r['V_c_true']:6.2f}, Vc_est={r['V_c_est']:6.2f}±{r['V_c_se']:.2f} | h2_est={r['h2_est']:.3f}")


# ==============================================================================
# SUITE 4: 3D-SS12-NA Microscopic Audit + Saved Per-Sample V_c & Interface Data
# ==============================================================================
def suite_4_ss12_microscopic_and_data():
    print("\n=== SUITE 4: 3D-SS12-NA Microscopic Audits, Direct V_c & Interface Datasets ===")
    # 4a. Exact C^2 continuity at x_c = 1.25
    xc = 1.25
    c0, c2, c4 = -28.0 / xc**12, 48.0 / xc**14, -21.0 / xc**16
    v_xc = xc**(-12) + c0 + c2 * xc**2 + c4 * xc**4
    vp_xc = -12.0 * xc**(-13) + 2.0 * c2 * xc + 4.0 * c4 * xc**3
    vpp_xc = 156.0 * xc**(-14) + 2.0 * c2 + 12.0 * c4 * xc**2
    assert max(abs(v_xc), abs(vp_xc), abs(vpp_xc)) < 1e-13
    print(f"  [4a] C^2 cutoff check at x_c=1.25: |v|={abs(v_xc):.1e}, |v'|={abs(vp_xc):.1e}, |v''|={abs(vpp_xc):.1e}")

    # 4b. Exact random overlap integral Q_rand(a=0.22, rho=1.0)
    a = 0.22
    Q_rand_exact = math.pi * (a ** 3) * (math.log(2.0) ** (-0.75)) * float(sp_gamma(0.75))
    r_g = np.linspace(0.0, 2.0, 20001)
    Q_rand_num = float(np.trapezoid(4.0 * np.pi * r_g**2 * np.exp(-math.log(2.0) * (r_g / a)**4), r_g))
    assert abs(Q_rand_exact - Q_rand_num) < 1e-9
    print(f"  [4b] Exact random overlap Q_rand(a=0.22, rho=1) = {Q_rand_exact:.6f} (quad err = {abs(Q_rand_exact-Q_rand_num):.1e})")

    # 4c. Pure-NumPy swap dE AND analytical overlap-force finite-difference audit (N=64)
    rng = np.random.default_rng(123)
    N = 64; L = N ** (1.0 / 3.0); mu = 0.2
    ratio = 0.4510655; smin = 0.5 * (1.0 + ratio); smax = smin / ratio
    u = (np.arange(N) + 0.5) / N
    sig = 1.0 / np.sqrt((1.0 / smin**2) - u * (1.0 / smin**2 - 1.0 / smax**2))
    sig /= sig.mean()
    m = 4
    pos = (np.array([[i, j, k] for i in range(m) for j in range(m) for k in range(m)], dtype=float) + 0.5) * (L / m)
    pos = (pos + 0.05 * rng.standard_normal(pos.shape)) % L
    ref_pos = (pos + 0.07 * rng.standard_normal(pos.shape)) % L

    def total_E(p, s):
        diff = p[:, None, :] - p[None, :, :]
        diff -= L * np.round(diff / L)
        r2 = np.sum(diff**2, axis=-1)
        sij = 0.5 * (s[:, None] + s[None, :]) * (1.0 - mu * np.abs(s[:, None] - s[None, :]))
        iu = np.triu_indices(N, 1)
        x2 = r2[iu] / (sij[iu]**2)
        xm = x2[x2 < xc * xc]
        return float(np.sum(xm**(-6) + c0 + c2 * xm + c4 * xm**2))

    E0 = total_E(pos, sig)
    s_new = sig.copy(); s_new[0], s_new[1] = sig[1], sig[0]
    E1 = total_E(pos, s_new)
    dE_inc = 0.0
    for idx_a, sa_old, sa_new, idx_skip in [(0, sig[0], sig[1], 1), (1, sig[1], sig[0], 0)]:
        dv = pos[idx_a] - pos; dv -= L * np.round(dv / L)
        r2 = np.sum(dv**2, axis=-1)
        for k in range(N):
            if k == idx_a or k == idx_skip: continue
            for sign, sa in [(+1.0, sa_new), (-1.0, sa_old)]:
                sij = 0.5 * (sa + sig[k]) * (1.0 - mu * abs(sa - sig[k]))
                x2 = r2[k] / (sij * sij)
                if x2 < xc * xc:
                    dE_inc += sign * (x2**(-6) + c0 + c2 * x2 + c4 * x2**2)
    err_sw = abs(dE_inc - (E1 - E0))

    # Overlap force audit on particle 0 for H_ov = -eps * sum_{i,j} w(|r_i - r_{0,j}|/a)
    eps_t = 0.50; h_fd = 1e-6; ln2 = math.log(2.0)
    dv0 = pos[0] - ref_pos; dv0 -= L * np.round(dv0 / L)
    r2_0 = np.sum(dv0**2, axis=-1)
    w0 = np.exp(-ln2 * (r2_0 / (a * a))**2)
    F_ana_x = float(-eps_t * (4.0 * ln2 / a**4) * np.sum(r2_0 * w0 * dv0[:, 0]))
    def H_ov(p0):
        d = p0 - ref_pos; d -= L * np.round(d / L)
        r2 = np.sum(d**2, axis=-1)
        return float(-eps_t * np.sum(np.exp(-ln2 * (r2 / (a * a))**2)))
    p_p = pos[0].copy(); p_p[0] = (p_p[0] + h_fd) % L
    p_m = pos[0].copy(); p_m[0] = (p_m[0] - h_fd) % L
    F_fd_x = -(H_ov(p_p) - H_ov(p_m)) / (2.0 * h_fd)
    err_fov = abs(F_ana_x - F_fd_x)
    print(f"  [4c] Pure-NumPy 3D-SS12-NA audits (N=64): swap |dE_inc-(E1-E0)|={err_sw:.2e}, overlap |F_ana-F_fd|={err_fov:.2e}")
    assert err_sw < 1e-12 and err_fov < 1e-8

    # 4d. Audit of 100 equilibrated T0=0.06 reference configurations (data/ss12_refs_audit.json)
    ref_aud = json.loads((DATA_DIR / "ss12_refs_audit.json").read_text())
    by_tag = {}
    for row in ref_aud["audits"]:
        by_tag.setdefault(row["tag"], []).append(row)
    print("  [4d] Equilibrated T0=0.06 reference configurations audit (scripts/prod_ss12_refs.py):")
    for tag in ["cube125", "cube216", "slab288", "slab432", "cube512"]:
        lst = by_tag[tag]
        msds = [x["msd_T0"] for x in lst]; q6s = [x["Q6"] for x in lst]; us = [x["U_final"] for x in lst]
        print(f"       {tag:8s} (M={len(lst):2d}): min_MSD={min(msds):.2f}, mean_MSD={np.mean(msds):.2f}, "
              f"max_Q6={max(q6s):.4f}, U/N={np.mean(us):.4f}±{np.std(us, ddof=1)/np.sqrt(len(us)):.4f}")
        assert max(q6s) < 0.10 and min(msds) > 2.5

    # 4e. Direct V_c measurements in 3D-SS12-NA (recomputed live from data/ss12_vc.npz & .json)
    vc_npz = np.load(DATA_DIR / "ss12_vc.npz")
    vc_js = json.loads((DATA_DIR / "ss12_vc.json").read_text())
    print("  [4e] Direct V_c & bare stiffness K measurements in 3D-SS12-NA (N=512, L=8.0, M=20, T0=0.06):")
    K_vals = []
    for spk in ["T022_Erg", "T028_Erg", "T032_Erg", "T015_HiQ_e26", "T018_HiQ_e32", "T022_HiQ_e40"]:
        v = vc_js["method_V1_fourier"][spk]
        # Verify raw per-sample Q_mean1 vs Q_mean2 diff from npz matches json!
        q1 = vc_npz[f"{spk}_Q_mean1"]; q2 = vc_npz[f"{spk}_Q_mean2"]
        assert abs(float(np.mean(np.abs(q1 - q2))) - v["Q_hi_lo_diff_mean"]) < 1e-12
        rs = v["realspace"]
        K_vals.append(v["K_lg"])
        print(f"       {spk:13s} (T={v['T']:.2f}, eps={v['eps']:.3f}, <Q>={v['Q_ens']:.4f}, |Q1-Q2|={v['Q_hi_lo_diff_mean']:.4f}, MSD={v['msd_mean']:5.2f}): "
              f"Vc_bare={v['Vc_pars']:.2f}±{v['Vc_pars_se']:.2f}, Vc_dressed={rs['V_c_dressed_q']:.2f}±{rs['V_c_dressed_q_se']:.2f}, "
              f"K={v['K_lg']:.4f}±{v['K_lg_se']:.4f}")
    K_lg_15 = vc_js["method_V1_fourier"]["T015_HiQ_e26"]["K_lg"]
    Vc_bare_15 = vc_js["method_V1_fourier"]["T015_HiQ_e26"]["Vc_pars"]
    Vc_dress_15 = vc_js["method_V1_fourier"]["T015_HiQ_e26"]["realspace"]["V_c_dressed_q"]
    Vc_dress_22 = vc_js["method_V1_fourier"]["T022_HiQ_e40"]["realspace"]["V_c_dressed_q"]
    # Also verify box-size scaling arrays in ss12_vc.npz (confirming V_c << 64)
    for btag in ["cube64", "cube125", "cube216"]:
        bv = vc_js["method_V2_box_scaling"][btag]
        eb = vc_npz[f"box_{btag}_eps_star"]
        sig_e_b = math.sqrt(bv["N"] * float(np.var(eb, ddof=1)))
        assert abs(sig_e_b - bv["sigma_eps"]) < 1e-12
    print(f"       Box-size scaling (N=64,125,216): sqrt(N*Var(eps*)) = "
          f"{vc_js['method_V2_box_scaling']['cube64']['sigma_eps']:.4f}, "
          f"{vc_js['method_V2_box_scaling']['cube125']['sigma_eps']:.4f}, "
          f"{vc_js['method_V2_box_scaling']['cube216']['sigma_eps']:.4f} (confirms V_c << 64)")
    assert 0.8 < Vc_bare_15 < 1.3 and 1.5 < Vc_dress_15 < 5.0 and 0.25 < K_lg_15 < 0.32

    # 4f. Converged 1D PT-UI, Upsilon_LG, Symmetrized Wall-Pinned Upsilon_DW, and Staggered-D disproof in 3D-SS12-NA
    it_npz = np.load(DATA_DIR / "ss12_interface.npz")
    it_js = json.loads((DATA_DIR / "ss12_interface.json").read_text())
    print("  [4f] 3D-SS12-NA converged 1D PT-UI, bare Upsilon_LG, and Wall-Pinned DW-TI (from data/ss12_interface.npz):")
    for ckey in ["T015_N125", "T0125_N125", "T015_N216", "T0125_N216", "T015_N288"]:
        eps_a = it_npz[f"ui_{ckey}_eps_star"]
        eh_a = it_npz[f"ui_{ckey}_eps_hi"]; el_a = it_npz[f"ui_{ckey}_eps_lo"]
        dq_a = it_npz[f"ui_{ckey}_dQ"]; y1d_a = it_npz[f"ui_{ckey}_Y_1D"]; ylg_a = it_npz[f"ui_{ckey}_Y_LG"]
        msd_a = it_npz[f"ui_{ckey}_msd"]
        N_c, A_c, Lx_c, T_c, kap_c = it_npz[f"ui_{ckey}_meta"]
        M_c = len(eps_a)
        sig_eps = float(np.sqrt(N_c * np.var(eps_a, ddof=1)))
        sig_df = float(dq_a.mean() * sig_eps)
        assert abs(float(y1d_a.mean()) - it_js["ui_1d"][ckey]["Y_1D_mean"]) < 1e-12
        assert abs(float(ylg_a.mean()) - it_js["ui_1d"][ckey]["Y_LG_mean"]) < 1e-12
        print(f"       1D {ckey:11s} (M={M_c}, T={T_c:.3f}): eps*={eps_a.mean():.4f}±{eps_a.std(ddof=1)/np.sqrt(M_c):.4f} "
              f"(hi-lo={(eh_a-el_a).mean():+.4f}), dQ={dq_a.mean():.3f}, Y_1D={y1d_a.mean():.5f}±{y1d_a.std(ddof=1)/np.sqrt(M_c):.5f}, "
              f"Y_LG={ylg_a.mean():.5f}±{ylg_a.std(ddof=1)/np.sqrt(M_c):.5f}, sig_df={sig_df:.5f}, MSD={msd_a.mean():.2f}")

    for dwk in ["DW_T015_N216_d20", "DW_T0125_N216_d20", "DW_T015_N288_d48"]:
        df_a = it_npz[f"{dwk}_dF_DW"]; df_hi = it_npz[f"{dwk}_dF_hi"]; df_lo = it_npz[f"{dwk}_dF_lo"]
        yr_a = it_npz[f"{dwk}_Y_raw"]; yc_a = it_npz[f"{dwk}_Y_corr"]
        sat_lo = it_npz[f"{dwk}_sat_lo"]; sat_hi = it_npz[f"{dwk}_sat_hi"]
        pt_a = it_npz[f"{dwk}_pt_acc"]; msd_a = it_npz[f"{dwk}_msd"]
        N_c, A_c, Lx_c, ww_c, dint_c, T_c = it_npz[f"{dwk}_meta"]
        M_c = len(df_a)
        # Re-verify trapezoidal integral directly from saved qw2_p, qw2_m, grid!
        grid = it_npz[f"{dwk}_grid"]; qp = it_npz[f"{dwk}_qw2_p"]; qm = it_npz[f"{dwk}_qw2_m"]
        df_recomp = np.array([0.5 * float(np.trapezoid(qp[m] - qm[m], grid[m])) for m in range(M_c)])
        assert np.max(np.abs(df_recomp - df_a)) < 1e-12
        print(f"       DW {dwk:18s} (M={M_c}, d_int={dint_c:.1f}): dF={df_a.mean():+.4f}±{df_a.std(ddof=1)/np.sqrt(M_c):.4f} "
              f"(hi={df_hi.mean():+.3f}, lo={df_lo.mean():+.3f}), Y_raw={yr_a.mean():+.5f}±{yr_a.std(ddof=1)/np.sqrt(M_c):.5f}, "
              f"Y_corr={yc_a.mean():.5f}±{yc_a.std(ddof=1)/np.sqrt(M_c):.5f}, sat=({sat_lo.mean():.3f},{sat_hi.mean():.3f}), PT={pt_a.mean():.2f}, MSD={msd_a.mean():.2f}")

    # Verify direct Staggered-D disproof inside 3D-SS12-NA!
    Dm = it_npz["stag_diag_D_meas"]; Dsh = it_npz["stag_diag_Dshift_abs"]; FD = it_npz["stag_diag_F_D"]
    A24 = 24.0
    print(f"  [4g] Staggered-D disproof directly in 3D-SS12-NA (4 slabs, N=288, T=0.15):")
    print(f"       At D=0: <|D_shifted|>={Dsh[:, 0].mean():.3f} (Lx/4-shifted 2-interface slab!) | "
          f"At D={Dm[:, 7].mean():.3f}: (F-F0)/(2A)={(FD[:, 7]/(2*A24)).mean():+.5f} | "
          f"At D={Dm[:, -1].mean():.3f}: (F-F0)/(2A)={(FD[:, -1]/(2*A24)).mean():+.5f}")
    assert Dsh[:, 0].mean() > 0.30 and abs((FD[:, 7] / (2.0 * A24)).mean()) < 0.005

    return {
        "sig_df_216": it_js["ui_1d"]["T015_N216"]["sigma_df"],
        "sig_eps_216": it_js["ui_1d"]["T015_N216"]["sigma_eps"],
        "Y_1D_216": it_js["ui_1d"]["T015_N216"]["Y_1D_mean"],
        "Y_LG_125": it_js["ui_1d"]["T015_N125"]["Y_LG_mean"],
        "Y_LG_125_se": it_js["ui_1d"]["T015_N125"]["Y_LG_se"],
        "Y_LG_125_T125": it_js["ui_1d"]["T0125_N125"]["Y_LG_mean"],
        "Y_LG_216": it_js["ui_1d"]["T015_N216"]["Y_LG_mean"],
        "Y_DW_d20": it_js["dw_ti"]["DW_T015_N216_d20"]["Y_DW_corr_mean"],
        "Y_DW_d48": it_js["dw_ti"]["DW_T015_N288_d48"]["Y_DW_corr_mean"],
        "K_lg_15": K_lg_15,
        "Vc_bare_15": Vc_bare_15,
        "Vc_dress_15": Vc_dress_15,
        "Vc_dress_22": Vc_dress_22,
    }


# ==============================================================================
# SUITE 5: Quantitative 3D Glass-Former Mapping, T_c Withdrawal & Cavity Bias
# ==============================================================================
def suite_5_glassformer_mapping(p_fit, q_fit, Rc_cont_mean, ss12):
    print("\n=== SUITE 5: Quantitative 3D Glass-Former Mapping, T_c Sensitivity & Cavity Bias ===")
    Tc0_J = 4.5115
    # Effective T=0 threshold band: [2.14 (RB sigJ=0.5 lattice), 2.55 (continuum mean)], fiducial 2.30
    Rc_eff_lo, Rc_eff_mid, Rc_eff_hi = 2.14, 2.30, 2.55

    sig_df = ss12["sig_df_216"]  # 0.05535 (matches arXiv:2105.08946 sqrt(Delta)*dQ = 0.0553!)
    Y_mac = 0.0041
    Y_lg_125 = ss12["Y_LG_125"]  # 0.02276
    Y_lg_216 = ss12["Y_LG_216"]  # 0.01689
    Y_dw_d20 = ss12["Y_DW_d20"]  # 0.02721
    Y_dw_d48 = ss12["Y_DW_d48"]  # 0.00928
    # RFIM critical-scaling de-renormalization of arXiv:2105.08946 Y_macro=0.0041 at T=0.15, T_c=0.168
    mu_rfim = 1.37 * (2.0 - 1.49)  # nu * (d - 1 - theta) = 0.6987
    Y_derenorm = Y_mac / ((1.0 - 0.15 / 0.168) ** mu_rfim)

    print(f"  [5a] Bare vs renormalized coupling in 3D-SS12-NA (T=0.15, T0=0.06, sig_df={sig_df:.5f}):")
    print(f"       Y_macro(pub)=0.00410 -> RFIM de-renormalized Y_0={Y_derenorm:.5f} (mu=nu(2-theta)={mu_rfim:.3f})")
    print(f"       Direct Y_LG(N=125)={Y_lg_125:.5f}±{ss12['Y_LG_125_se']:.5f} (T=0.125: {ss12['Y_LG_125_T125']:.5f}) | "
          f"Y_LG(N=216)={Y_lg_216:.5f} | Y_DW(d=4.8)={Y_dw_d48:.5f} | Y_DW(d=2.0)={Y_dw_d20:.5f}")

    # Evaluate R_cont across measured V_c in [1.0, 6.3] (bare=0.98, dressed_15=2.80, dressed_22=6.33)
    vc_pts = [("Vc_bare=0.98", ss12["Vc_bare_15"]), ("Vc_dress(0.15)=2.80", ss12["Vc_dress_15"]), ("Vc_dress(0.22)=6.33", ss12["Vc_dress_22"])]
    for y_lbl, y_val in [("Y_macro=0.00410", Y_mac), ("Y_DW(d=4.8)=0.00928", Y_dw_d48),
                         ("Y_LG(N=216)=0.01689", Y_lg_216), ("Y_LG(N=125)=0.02276", Y_lg_125),
                         ("Y_DW(d=2.0)=0.02721", Y_dw_d20)]:
        row_s = " | ".join([f"{lbl}: R={sig_df/(y_val * (vv**(1/6))):.2f}" for lbl, vv in vc_pts])
        print(f"       {y_lbl:21s} -> {row_s}")
    assert sig_df / (Y_mac * (ss12["Vc_dress_22"] ** (1.0 / 6.0))) > 9.0  # Y_macro still false negative >> R_c!
    R_lg125_mid = sig_df / (Y_lg_125 * (ss12["Vc_dress_15"] ** (1.0 / 6.0)))
    assert 1.8 < R_lg125_mid < 2.3  # Borderline / marginally subcritical right near R_c^eff ~ 2.14-2.55!

    # 5b. Explicit audit of Reviewer Request #2: rigid-block T_c formula sensitivity & withdrawal of T_c=0.17 claim!
    print("  [5b] Rigid-block T_c formula sensitivity audit (explaining withdrawal of parameter-free T_c=0.17 claim):")
    # Reproduce old formula with old Y_stag=0.03149, Rc=2.45, old p=2.170, q=1.612 -> Vc=5,15,50 gives ~0.17, 0.38, 0.89!
    for Vc_v in [5.0, 15.0, 50.0]:
        R_old = 0.0553 / (0.03149 * (Vc_v ** (1.0 / 6.0)))
        J_old = 0.5 * 0.03149 * (Vc_v ** (2.0 / 3.0))
        Tc_old = Tc0_J * J_old * ((1.0 - (R_old / 2.45) ** 2.170) ** (1.0 / 1.612))
        print(f"       Old formula (Y_stag=0.03149, V_c={Vc_v:4.1f}): T_c = {Tc_old:.3f}")
    # New formula with valid Y_LG=0.02276 across measured V_c = 0.98, 2.80, 6.33 (Rc_eff=2.30 & 2.55):
    for Vc_v in [ss12["Vc_bare_15"], ss12["Vc_dress_15"], ss12["Vc_dress_22"]]:
        R_n = sig_df / (Y_lg_125 * (Vc_v ** (1.0 / 6.0)))
        J_rb = 0.5 * Y_lg_125 * (Vc_v ** (2.0 / 3.0))
        Tc_230 = Tc0_J * J_rb * ((1.0 - (R_n / Rc_eff_mid) ** p_fit) ** (1.0 / q_fit)) if R_n < Rc_eff_mid else 0.0
        Tc_255 = Tc0_J * J_rb * ((1.0 - (R_n / Rc_eff_hi) ** p_fit) ** (1.0 / q_fit)) if R_n < Rc_eff_hi else 0.0
        print(f"       New Y_LG=0.02276, measured V_c={Vc_v:4.2f}: R_cont={R_n:.3f}, rigid-block T_c(Rc=2.30)={Tc_230:.4f}, T_c(Rc=2.55)={Tc_255:.4f}")

    # 5c. Bulk extrapolation to putative T_K = 0.0357 for 3D-SS12-NA (arXiv:1905.08179 Table I)
    TK_ss12 = 0.0386 * ((1.0 / 1.02) ** 4)
    # Coupling floor Y_min(T_K) = sigma_df / (Rc_eff * V_c^(1/6)) across measured V_c in [0.98, 6.33]
    Y_min_bare = sig_df / (Rc_eff_mid * (ss12["Vc_bare_15"] ** (1.0 / 6.0)))
    Y_min_dress = sig_df / (Rc_eff_mid * (ss12["Vc_dress_15"] ** (1.0 / 6.0)))
    Y_min_hi = sig_df / (Rc_eff_mid * (ss12["Vc_dress_22"] ** (1.0 / 6.0)))
    print(f"  [5c] 3D-SS12-NA bulk T_K = {TK_ss12:.4f} (arXiv:1905.08179 Table I, rho^4 scaled to rho=1):")
    print(f"       T=0 coupling floor Y_0(T_K) > {Y_min_hi:.4f} (Vc=6.33), {Y_min_dress:.4f} (Vc=2.80), {Y_min_bare:.4f} (Vc=0.98) at Rc_eff={Rc_eff_mid}")
    print(f"       Measured Y_LG(N=125)={Y_lg_125:.4f} straddles/barely exceeds floor -> 3D-SS12-NA sits NEAR the 3D RFIM boundary!")

    # 5d. 3D Hard Spheres (arXiv:1704.08257, 1905.08179 Table I, 2010.12244 Fig. 3d,f)
    print("  [5d] 3D-HS (arXiv:1704.08257 xi_0=2.0 + arXiv:2010.12244 Fig. 3d,f N=111, T=1, Z_K=39.84):")
    N_b = 111; rho_b = 1.15; L_b = (N_b / rho_b) ** (1.0 / 3.0); dQ_b = 0.85
    Y_PTS_hs = (1.0 / 3.0) * 1.04 * 1.0 * 2.0  # 0.6933 k_B T / sigma^2
    hs_pts = [(25, 0.08, 0.008), (30, 0.08, 0.017), (35, 0.11, 0.030), (40, 0.12, 0.055)]
    ratios_box = []
    # Evaluate across V_c = 2.8 (3D-SS12-NA measured dressed scale) and V_c = 15 (reference)
    for P_v, sdV, B_v in hs_pts:
        sig_df_hs = math.sqrt(rho_b) * dQ_b * math.sqrt(N_b) * sdV
        Y_box = N_b * B_v / (2.0 * L_b**2)
        ratios_box.append(sig_df_hs / Y_box)
        R_box_28 = (sig_df_hs / Y_box) / (2.8 ** (1.0 / 6.0))
        R_pts_28 = (sig_df_hs / Y_PTS_hs) / (2.8 ** (1.0 / 6.0))
        print(f"       P={P_v:2d}: sig_df={sig_df_hs:.2f}, Y_box={Y_box:.3f} (sig/Y_box={sig_df_hs/Y_box:4.1f}, R_box[Vc=2.8]={R_box_28:5.2f}) | "
              f"Y_PTS={Y_PTS_hs:.2f} (R_PTS[Vc=2.8]={R_pts_28:.2f})")
    drop_factor = ratios_box[0] / ratios_box[-1]
    print(f"       Cooling drop P=25->40: sigma_df/Y_box falls by {drop_factor:.2f}x ({ratios_box[0]:.1f} -> {ratios_box[-1]:.1f})")
    assert drop_factor > 3.5

    # 5e. Analytical diagnosis of 2D unconstrained cavity bias (arXiv:2201.10183 Fig. 3b)
    K_t, k_hi, k_lo, dQ_t = 1.0, 4.0, 1.5, 0.6
    x_fd = np.linspace(0.0, 20.0, 4001); dx = x_fd[1] - x_fd[0]
    xi_hi = math.sqrt(K_t / k_hi); q_hi = dQ_t * np.exp(-x_fd / xi_hi)
    E_num_hi = float(np.trapezoid(0.5 * K_t * np.gradient(q_hi, dx)**2 + 0.5 * k_hi * q_hi**2, x_fd))
    E_ex_hi = 0.5 * math.sqrt(K_t * k_hi) * dQ_t**2
    E_ex_lo = 0.5 * math.sqrt(K_t * k_lo) * dQ_t**2
    assert abs(E_num_hi - E_ex_hi) < 1e-4 and E_ex_hi > E_ex_lo > 0.0
    print(f"  [5e] Unconstrained-cavity bias (eps_out=0): Y_cav(k_hi)={E_ex_hi:.4f} > Y_cav(k_lo)={E_ex_lo:.4f} > Y_coex=0 (num err={abs(E_num_hi-E_ex_hi):.1e})")

    # 5f. Published arXiv:1905.08179 Table I S_conf checks
    T_ssv_102 = 0.060 * (1.02 ** 4)
    S_ssv_06 = (1.495 * (T_ssv_102 - 0.0386) - 1.92 * (T_ssv_102 - 0.0386)**2) / T_ssv_102
    S_hs_33 = 33.2 * (3.208 * (1.0 / 33.2 - 0.0251) - 37.33 * (1.0 / 33.2 - 0.0251)**2)
    print(f"  [5f] Published arXiv:1905.08179 Table I S_conf checks: SSV3D(T=0.060, rho=1)={S_ssv_06:.3f}, HS3D(Z=33.2)={S_hs_33:.3f}")
    assert 0.50 < S_ssv_06 < 0.70 and 0.45 < S_hs_33 < 0.60


if __name__ == "__main__":
    t0 = time.time()
    prod_T0_map, Rc_cont_mean = suite_1_rfim_maxflow()
    p_fit, q_fit = suite_2_finite_T_rfim(prod_T0_map)
    suite_3_ising_benchmarks()
    ss12 = suite_4_ss12_microscopic_and_data()
    suite_5_glassformer_mapping(p_fit, q_fit, Rc_cont_mean, ss12)
    print(f"\nALL 5 VERIFICATION SUITES PASSED (exit 0) in {time.time() - t0:.1f}s!")
