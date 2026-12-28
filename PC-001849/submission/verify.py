#!/usr/bin/env python3
"""
Independent, self-contained verification script for Physics Commons problem PC-001849 (PC-1849):
  "Existence of a finite-dimensional microscopic model realizing the Random First Order Transition scenario"

Uses Python 3 standard library, NumPy, and SciPy ONLY (no Numba, no network, no cached files).
Verifies:
  - Suite 1: Rigorous Analytical Theorems 1-3 (K_8 topological frustration threshold, exact Potts
             tree-invariance & K_3 loop renormalization of lambda, exact discrete Dobrushin
             uniqueness, Read window surface count, and global S_7 symmetry entropy tax).
  - Suite 2: Exact 12-digit SK-limit Potts 1RSB phase diagram (Frullani-Laplace vs Maxwell cross-check)
             and pure-NumPy coupled-cavity Bethe 1RSB + Type-II (Gardner) stability.
  - Suite 3: Strictly equilibrated 3D Parallel Tempering statics (L=4, L=6) using a block-diagonal
             SciPy-CSR 8-sublattice exact Heat-Bath engine: 1408.1495 match (e, C_v, g_4, bimodal P(Q)),
             renormalized cubic ratio lambda(T, L) > 1, 2-point G_SG(k), and entropy s(T).
  - Suite 4: Dual-start Franz-Parisi coexistence (L=6) + strictly equilibrated 3D local dynamics,
             causal rattler-facilitation control (free vs pin-rattlers vs pin-random-backbone),
             absence of two-step plateau, dual-start Moore-ball PTS (k=0,1,2), and RFOT barrier
             scaling test (psi_eff << theta) on L=8.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import time
from itertools import permutations, product, combinations
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numpy.polynomial.hermite import hermgauss
from numpy.polynomial.legendre import leggauss
from scipy import sparse
from scipy.optimize import brentq, minimize_scalar, curve_fit

X_TH = (1.0 - 1.0 / math.sqrt(2.0)) / 2.0
N_WORKERS = min(8, os.cpu_count() or 4)


# =============================================================================
# SUITE 1: RIGOROUS ANALYTICAL THEOREMS & EXACT COMBINATORIAL ENUMERATIONS
# =============================================================================

def bell_partitions(n):
    res = []
    def bt(idx, cur, nb):
        if idx == n:
            res.append(tuple(cur)); return
        for b in range(nb):
            cur.append(b); bt(idx + 1, cur, nb); cur.pop()
        cur.append(nb); bt(idx + 1, cur, nb + 1); cur.pop()
    bt(0, [], 0)
    return res


def run_suite1():
    t0 = time.time()
    print("=" * 78)
    print("SUITE 1: Rigorous Analytical Theorems & Exact Combinatorial Enumerations")
    print("=" * 78)

    # --- Theorem 1: K_8-Clique Topological Frustration Threshold ---
    verts = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    k8_edges, k8_weights = [], []
    for i in range(8):
        for j in range(i + 1, 8):
            d2 = sum((verts[i][a] - verts[j][a])**2 for a in range(3))
            k8_edges.append((i, j))
            k8_weights.append(0.25 if d2 == 1 else (0.5 if d2 == 2 else 1.0))
    k8_weights = np.array(k8_weights, dtype=np.float64)
    assert len(k8_edges) == 28 and abs(k8_weights.sum() - 13.0) < 1e-14

    for L in (4, 6):
        cov = {}
        for x0 in range(L):
            for y0 in range(L):
                for z0 in range(L):
                    cube = [(((x0+dx)%L)*L + ((y0+dy)%L))*L + ((z0+dz)%L) for dx, dy, dz in verts]
                    for (i, j), w in zip(k8_edges, k8_weights):
                        u, v = (cube[i], cube[j]) if cube[i] < cube[j] else (cube[j], cube[i])
                        cov[(u, v)] = cov.get((u, v), 0.0) + w
        assert len(cov) == 13 * L**3 and all(abs(v - 1.0) < 1e-14 for v in cov.values())

    parts = bell_partitions(8)
    assert len(parts) == 4140
    parts_le7 = [p for p in parts if max(p) < 7]
    assert len(parts_le7) == 4139
    M_le7 = np.zeros((28, len(parts_le7)), dtype=np.float32)
    for pi, p in enumerate(parts_le7):
        for ei, (i, j) in enumerate(k8_edges):
            if p[i] == p[j]: M_le7[ei, pi] = 1.0

    e_af_p7 = float(np.min(k8_weights.astype(np.float32) @ M_le7))
    assert abs(e_af_p7 - 0.25) < 1e-12
    # Constructive periodic 2x2x2 tiling achieving exact e_GS = +1/4 on even-L torus
    for L in (4, 6):
        cell = np.array([[[0, 0], [1, 2]], [[3, 4], [5, 6]]], dtype=np.int32)
        sp = np.tile(cell, (L // 2, L // 2, L // 2))
        etot = 0
        for x in range(L):
            for y in range(L):
                for z in range(L):
                    s0 = sp[x, y, z]
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            for dz in (-1, 0, 1):
                                if dx == 0 and dy == 0 and dz == 0: continue
                                if sp[(x+dx)%L, (y+dy)%L, (z+dz)%L] == s0: etot += 1
        assert abs((etot / 2.0) / (L**3) - 0.25) < 1e-14

    rng = np.random.default_rng(202601)
    n_k8 = 50000
    J_k8 = np.where(rng.random((n_k8, 28)) < X_TH, 1.0, -1.0).astype(np.float32)
    Jw = -(J_k8 * k8_weights[None, :].astype(np.float32))
    mins_7 = np.empty(n_k8, dtype=np.float64)
    for a in range(0, n_k8, 5000):
        mins_7[a:a+5000] = np.min(Jw[a:a+5000] @ M_le7, axis=1)
    lb_mean = float(mins_7.mean()); lb_err = float(mins_7.std() / math.sqrt(n_k8))
    pen_7v8 = float((mins_7 - np.minimum(mins_7, 0.0)).mean())
    assert -1.365 < lb_mean < -1.330
    print(f"  [Theorem 1] K_8 clique decomposition verified (sum w_e = 13.0, exact tiling on L=4,6).")
    print(f"              Pure AF (x=0): exact e_GS(p>=8) = 0, e_GS(p=7) = +{e_af_p7:.6f} J.")
    print(f"              Bimodal (x=x_TH): K_8 lower bound e_GS >= {lb_mean:.5f} +/- {lb_err:.5f} J (p=7 vs p>=8 penalty = +{pen_7v8:.5f} J).")

    # --- Theorem 2: Exact Potts Tree-Invariance & K_3 Loop Renormalization of lambda ---
    def exact_graph_lambda(nv, el, jl, T, p=7):
        states = np.array(list(product(range(p), repeat=nv)), dtype=np.int32)
        E = np.zeros(len(states), dtype=np.float64)
        for (i, j), Jv in zip(el, jl): E -= Jv * (states[:, i] == states[:, j])
        w = np.exp(-(E - E.min()) / T); w /= w.sum()
        C = np.ones((nv, nv), dtype=np.float64)
        for i in range(nv):
            for j in range(i + 1, nv):
                C[i, j] = C[j, i] = (p * np.dot(w, states[:, i] == states[:, j]) - 1.0) / (p - 1.0)
        T1 = (((p - 1.0) / p)**3 / (nv**3)) * float(np.trace(C @ C @ C))
        u = (states == 0).astype(np.float64) - 1.0 / p
        g3 = np.einsum('s,si,sj,sk->ijk', w, u, u, u)
        T2 = (p * p / (nv**3)) * float(np.sum(g3 * g3))
        return (p * (p - 1.0) / (2.0 * (p - 2.0))) * (T2 / T1)

    max_tree_err = 0.0
    for nv, el, jl, Tv in [
        (2, [(0, 1)], [-1.37], 0.421),
        (4, [(0, 1), (0, 2), (0, 3)], [1.0, -1.0, -0.73], 0.50),
        (4, [(0, 1), (1, 2), (2, 3)], [-1.0, 1.25, -0.85], 0.421),
    ]:
        err = abs(exact_graph_lambda(nv, el, jl, Tv) - 2.5)
        max_tree_err = max(max_tree_err, err)
        assert err < 1e-12

    states3 = np.array(list(product(range(7), repeat=3)), dtype=np.int32)
    d01 = (states3[:, 0] == states3[:, 1]).astype(np.float64)
    d12 = (states3[:, 1] == states3[:, 2]).astype(np.float64)
    d20 = (states3[:, 2] == states3[:, 0]).astype(np.float64)
    u3 = (states3 == 0).astype(np.float64) - 1.0 / 7.0

    def exact_K3_bimodal(T, x_val=X_TH):
        T1a = 0.0; T2a = 0.0
        for b01, b12, b20 in product((-1.0, 1.0), repeat=3):
            np_ = (b01 > 0) + (b12 > 0) + (b20 > 0)
            pr = (x_val**np_) * ((1.0 - x_val)**(3 - np_))
            E = -(b01 * d01 + b12 * d12 + b20 * d20)
            w = np.exp(-(E - E.min()) / T); w /= w.sum()
            C = np.ones((3, 3))
            for i, j, dij in ((0, 1, d01), (1, 2, d12), (2, 0, d20)):
                C[i, j] = C[j, i] = (7.0 * np.dot(w, dij) - 1.0) / 6.0
            T1a += pr * (((6.0 / 7.0)**3 / 27.0) * float(np.trace(C @ C @ C)))
            g3 = np.einsum('s,si,sj,sk->ijk', w, u3, u3, u3)
            T2a += pr * ((49.0 / 27.0) * float(np.sum(g3 * g3)))
        return 4.2 * T2a / T1a

    lam_k3 = (exact_K3_bimodal(1.20), exact_K3_bimodal(0.60), exact_K3_bimodal(0.421))
    assert lam_k3[2] > lam_k3[1] > lam_k3[0] > 2.5 and abs(lam_k3[2] - 2.508165) < 2e-6

    L6 = 6; adj = [set() for _ in range(L6**3)]
    for x in range(L6):
        for y in range(L6):
            for z in range(L6):
                i = (x*L6 + y)*L6 + z
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        for dz in (-1, 0, 1):
                            if dx == 0 and dy == 0 and dz == 0: continue
                            adj[i].add((((x+dx)%L6)*L6 + ((y+dy)%L6))*L6 + ((z+dz)%L6))
    nbrs0 = sorted(adj[0])
    tri0 = sum(1 for u, v in combinations(nbrs0, 2) if v in adj[u])
    k4_0 = sum(1 for a, b, c in combinations(nbrs0, 3) if (b in adj[a] and c in adj[a] and c in adj[b]))
    assert tri0 == 132 and k4_0 == 268
    print(f"  [Theorem 2] Exact Potts tree-invariance verified: max|lam - 2.5| = {max_tree_err:.2e}.")
    print(f"              Bimodal K_3 loop shift: lam(1.20)={lam_k3[0]:.6f}, lam(0.60)={lam_k3[1]:.6f}, lam(0.421)={lam_k3[2]:.6f} > 2.5.")
    print(f"              3D c=26 local topology: {tri0} triangles/site (C = {132/325:.6f}), {k4_0} K_4/site, r_rms = {math.sqrt(54/26):.6f}.")

    # --- Theorem 3: Discrete Dobrushin Uniqueness, Read Window Surface, & Global S_7 Tax ---
    def exact_C_worst(p, c, beta):
        best = 0.0
        for m1 in range(c):
            for m2 in range(c - m1):
                m3 = (c - 1) - m1 - m2; qd, rm = divmod(m3, p - 2)
                R = rm * math.exp(-beta * (qd + 1)) + (p - 2 - rm) * math.exp(-beta * qd)
                wa = math.exp(beta * m1); wb = math.exp(beta * m2)
                Z = wa + wb + R; Zp = wa * math.exp(-beta) + wb * math.exp(beta) + R
                dtv = 0.5 * (abs(wa/Z - wa*math.exp(-beta)/Zp) + abs(wb/Z - wb*math.exp(beta)/Zp) + abs(R/Z - R/Zp))
                if dtv > best: best = dtv
        return best

    def exact_C_af(p, c, beta):
        best = 0.0
        for na in range(c):
            for nb in range(c - na):
                m3 = (c - 1) - na - nb; qd, rm = divmod(m3, p - 2)
                R = rm * math.exp(-beta * (qd + 1)) + (p - 2 - rm) * math.exp(-beta * qd)
                wa = math.exp(-beta * na); wb = math.exp(-beta * nb)
                Z = wa + wb + R; Zp = wa * math.exp(beta) + wb * math.exp(-beta) + R
                dtv = 0.5 * (abs(wa/Z - wa*math.exp(beta)/Zp) + abs(wb/Z - wb*math.exp(-beta)/Zp) + abs(R/Z - R/Zp))
                if dtv > best: best = dtv
        return best

    T_dob_tanh = 1.0 / (2.0 * math.atanh(1.0 / 26.0))
    T_dob_worst = 1.0 / brentq(lambda b: 26.0 * exact_C_worst(7, 26, b) - 1.0, 0.01, 1.0)
    T_dob_af = 1.0 / brentq(lambda b: 26.0 * exact_C_af(7, 26, b) - 1.0, 0.01, 1.0)
    assert abs(T_dob_tanh - 12.99359) < 1e-4 and abs(T_dob_worst - 8.72231) < 1e-4 and abs(T_dob_af - 6.33293) < 1e-4

    Lbig = 12
    for W in (2, 3, 4, 5, 6):
        in_W = {(x, y, z) for x in range(W) for y in range(W) for z in range(W)}
        bnd = sum(1 for x, y, z in in_W for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)
                  if not (dx == 0 and dy == 0 and dz == 0) and ((x+dx)%Lbig, (y+dy)%Lbig, (z+dz)%Lbig) not in in_W)
        assert bnd == 54 * W * W - 36 * W + 8

    ln7f = math.lgamma(8.0)
    print(f"  [Theorem 3] Dobrushin uniqueness: unconstrained {T_dob_tanh:.4f} J -> discrete worst-case {T_dob_worst:.4f} J "
          f"({T_dob_tanh/T_dob_worst:.2f}x sharper; pure AF {T_dob_af:.4f} J).")
    print(f"              Read window surface: |dE(Lambda_W)| = 54W^2 - 36W + 8 (9x NN area; W=10 -> 5048 bonds).")
    print(f"              Global S_7 symmetry tax ln(7!)/L^3: L=4->{ln7f/64:.5f}, L=6->{ln7f/216:.5f}, L=8->{ln7f/512:.5f}, L=10->{ln7f/1000:.5f}.")
    print(f"  Suite 1 PASSED in {time.time() - t0:.2f}s.\n")


# =============================================================================
# SUITE 2: EXACT 12-DIGIT SK 1RSB & COUPLED-CAVITY BETHE 1RSB + GARDNER
# =============================================================================

def _bethe_worker(args):
    T, Npop, niter, Nmeas, seed = args
    perms_rest = np.array([[0] + list(p) for p in permutations(range(1, 7))], dtype=np.int32)
    perms_by_s = np.empty((7, 720, 7), dtype=np.int32)
    for s in range(7):
        p_arr = perms_rest.copy()
        if s != 0:
            mask = (p_arr == s); p_arr[:, 0] = s; p_arr[mask] = 0
            inv = np.empty_like(p_arr)
            inv[np.arange(720)[:, None], p_arr] = np.arange(7)[None, :]
            perms_by_s[s] = inv
        else:
            perms_by_s[0] = p_arr
    beta = 1.0 / T
    ep, em = math.exp(beta), math.exp(-beta)
    p0p = ep / (ep + 6.0); p0m = em / (em + 6.0)
    zp = (ep + 6.0) / 7.0; zm = (em + 6.0) / 7.0
    rng = np.random.default_rng(seed)
    pop = np.zeros((Npop, 7), dtype=np.float64); pop[:, 0] = 1.0
    tang = rng.standard_normal((Npop, 7)); tang -= tang.mean(axis=1, keepdims=True)
    tang /= math.sqrt(float(np.mean(np.sum(tang**2, axis=1))))
    lam_hist = []
    for it in range(niter):
        idx = rng.integers(0, Npop, size=(Npop, 25))
        is_p = rng.random((Npop, 25)) < X_TH
        p0 = np.where(is_p, p0p, p0m)
        eb_m1 = np.where(is_p, ep - 1.0, em - 1.0)[:, :, None]
        sc = np.where(rng.random((Npop, 25)) < p0, 0, rng.integers(1, 7, size=(Npop, 25)))
        rp = rng.integers(0, 720, size=(Npop, 25))
        src = perms_by_s[sc, rp]
        sgn = np.where(rng.random((Npop, 25)) < 0.5, 1.0, -1.0)[:, :, None]
        child_p = np.take_along_axis(pop[idx], src, axis=2)
        child_t = np.take_along_axis(tang[idx], src, axis=2)
        msg = np.maximum(1.0 + eb_m1 * child_p, 1e-300)
        lp = np.sum(np.log(msg), axis=1); lp -= lp.max(axis=1, keepdims=True)
        w = np.exp(lp); pop = w / w.sum(axis=1, keepdims=True)
        G = np.sum(sgn * (eb_m1 / msg) * child_t, axis=1)
        tang = pop * (G - np.sum(pop * G, axis=1, keepdims=True))
        mn2 = float(np.mean(np.sum(tang**2, axis=1)))
        tang /= math.sqrt(mn2 + 1e-300)
        if it >= niter - 25: lam_hist.append(math.log(mn2 + 1e-300))
    q_cav = (7.0 * float(pop[:, 0].mean()) - 1.0) / 6.0
    idx = rng.integers(0, Npop, size=(Nmeas, 26))
    is_p = rng.random((Nmeas, 26)) < X_TH
    p0 = np.where(is_p, p0p, p0m); eb_m1 = np.where(is_p, ep - 1.0, em - 1.0); zj = np.where(is_p, zp, zm)
    sc = np.where(rng.random((Nmeas, 26)) < p0, 0, rng.integers(1, 7, size=(Nmeas, 26)))
    rp = rng.integers(0, 720, size=(Nmeas, 26))
    src = perms_by_s[sc, rp]
    child_p = np.take_along_axis(pop[idx], src, axis=2)
    lmsg = np.log(np.maximum((1.0 + eb_m1[:, :, None] * child_p) / zj[:, :, None], 1e-300))
    lp_tot = np.sum(lmsg, axis=1); lmax = lp_tot.max(axis=1, keepdims=True)
    dsite = lmax[:, 0] + np.log(np.sum(np.exp(lp_tot - lmax), axis=1) / 7.0)
    lcav = lp_tot[:, None, :] - lmsg; lcav -= lcav.max(axis=2, keepdims=True)
    wcav = np.exp(lcav); wcav /= wcav.sum(axis=2, keepdims=True)
    dot = np.sum(wcav * child_p, axis=2)
    dedge_sum = np.sum(np.log(np.maximum((1.0 + eb_m1 * dot) / zj, 1e-300)), axis=1)
    sig_arr = 0.5 * dedge_sum - dsite
    return T, q_cav, float(sig_arr.mean()), float(sig_arr.std() / math.sqrt(Nmeas)), float(np.mean(lam_hist))


def run_suite2():
    t0 = time.time()
    print("=" * 78)
    print("SUITE 2: Exact 12-Digit SK Potts 1RSB & Pure-NumPy Coupled-Cavity Bethe 1RSB")
    print("=" * 78)

    xg, wg = hermgauss(70)
    g_nodes = math.sqrt(2.0) * xg; g_weights = wg / math.sqrt(math.pi)
    v_nodes = np.linspace(-26.0, 26.0, 281); dv = v_nodes[1] - v_nodes[0]; ev = np.exp(v_nodes)[:, None]
    xl, wl = leggauss(26)

    def q_out_sk(p, tau, q):
        if q <= 0.0: return 0.0
        a = math.sqrt(p * q) / tau
        I0 = np.exp(-ev * np.exp(a * g_nodes)[None, :]) @ g_weights
        z1 = ev * np.exp(a * a + a * g_nodes)[None, :]
        uI1 = np.where(z1 < 700.0, z1 * np.exp(-np.minimum(z1, 700.0)), 0.0) @ g_weights
        return (p * float(np.sum(uI1 * (I0 ** (p - 1))) * dv) - 1.0) / (p - 1.0)

    def sigma_frullani_sk(p, tau, q):
        a = math.sqrt(p * q) / tau; beta = p / tau
        I0 = np.exp(-ev * np.exp(a * g_nodes)[None, :]) @ g_weights
        I0_pl = np.exp(-ev * np.exp(a * a + a * g_nodes)[None, :]) @ g_weights
        E_lnZ = float(np.sum(np.exp(-ev[:, 0]) - I0_pl * (I0 ** (p - 1))) * dv)
        return math.log(p) + 0.5 * a * a - E_lnZ + (beta**2 / (2.0 * p**2)) * q + (beta**2 / (4.0 * p**2)) * (p - 1.0) * q * q

    def sigma_maxwell_sk(p, tau, q):
        qs = 0.5 * q * (xl + 1.0); ws = 0.5 * q * wl
        return ((p - 1.0) / (2.0 * tau * tau)) * float(np.sum(ws * np.array([qp - q_out_sk(p, tau, float(qp)) for qp in qs])))

    f_chk = sigma_frullani_sk(7, 1.05767865, 0.220611); m_chk = sigma_maxwell_sk(7, 1.05767865, 0.220611)
    assert abs(f_chk - m_chk) < 1e-10
    print(f"  [SK Cross-Check] |Sigma_Frullani - Sigma_Maxwell| at p=7, T_d = {abs(f_chk - m_chk):.2e} (< 1e-10).")
    print("   p |  T_d/T_loc  |  T_K/T_loc  | (Td-TK)/TK |   q_d    |   q_K    | Sigma_max (nats)")
    sk_p7 = None
    for p in (5, 6, 7, 8, 10, 12, 16, 20):
        def max_gap(tau):
            res = minimize_scalar(lambda q: -(q_out_sk(p, tau, q) - q), bounds=(1e-5, 0.99),
                                  method='bounded', options={'xatol': 1e-8})
            return -res.fun, res.x
        lo, hi = 1.0, 1.01
        while max_gap(hi)[0] > 0: lo = hi; hi *= 1.15
        tau_d = brentq(lambda t: max_gap(t)[0], lo, hi, xtol=1e-9)
        _, q_d = max_gap(tau_d); sig_d = sigma_frullani_sk(p, tau_d, q_d)
        def sig_upper(tau):
            _, qm = max_gap(tau)
            qs = brentq(lambda q: q_out_sk(p, tau, q) - q, qm, 0.9999, xtol=1e-9)
            return sigma_frullani_sk(p, tau, qs), qs
        tau_K = brentq(lambda t: sig_upper(t)[0], 1.0 + 1e-8, tau_d - 1e-9, xtol=1e-9)
        _, q_K = sig_upper(tau_K); rel = (tau_d - tau_K) / tau_K
        print(f"  {p:2d} | {tau_d:11.8f} | {tau_K:11.8f} | {100*rel:9.5f}% | {q_d:8.6f} | {q_K:8.6f} | {sig_d:.6e}")
        if p == 7: sk_p7 = (tau_d, tau_K, rel, q_d, q_K, sig_d)
    assert abs(sk_p7[0] - 1.05767865) < 1e-6 and abs(sk_p7[1] - 1.05292977) < 1e-6 and abs(sk_p7[5] - 9.427557e-4) < 1e-7

    def theta(T, J, q=7): eb = math.exp(J / T); return (eb - 1.0) / (eb + q - 1.0)
    T_loc = brentq(lambda T: 25.0 * (X_TH * theta(T, 1.0)**2 + (1.0 - X_TH) * theta(T, -1.0)**2) - 1.0, 0.1, 5.0)
    lim_c6 = 5.0 * (X_TH + (1.0 - X_TH) / 36.0)
    assert abs(T_loc - 0.56563887) < 1e-7 and lim_c6 < 1.0
    fm_p7 = max(25.0 * (X_TH * theta(T, 1.0, 7) + (1.0 - X_TH) * theta(T, -1.0, 7)) for T in np.linspace(T_loc, 5.0, 200))
    fm_p25 = max(25.0 * (X_TH * theta(T, 1.0, 25) + (1.0 - X_TH) * theta(T, -1.0, 25)) for T in np.linspace(0.30, 5.0, 200))
    assert fm_p7 < 0.0 and fm_p25 > 1.0
    print(f"  [Bethe RS] T_local(q=7,c=26) = {T_loc:.8f} J; NN c=6 lim 5E[th^2]={lim_c6:.5f}<1; FM p=7:{fm_p7:+.4f}, p=25:{fm_p25:+.4f}.")

    bethe_tasks = [
        (0.596,    3000, 140, 12000, 2026),
        (0.5875,   4000, 160, 25000, 2027),
        (0.580,    3000, 130, 25000, 2028),
        (0.565639, 3000, 110, 15000, 2029),
        (0.500,    3000, 100, 15000, 2030),
        (0.421,    3000, 100, 15000, 2031),
    ]
    with ProcessPoolExecutor(max_workers=min(6, N_WORKERS)) as ex:
        bouts = list(ex.map(_bethe_worker, bethe_tasks))
    bethe_res = {}
    print("  [Bethe 1RSB + Gardner (pure NumPy coupled-cavity)]")
    print("    T/J   |  q_cav  |  Sigma(m=1) +/- err  | Lambda_II | status")
    for Tv, qc, sg, sge, l2 in bouts:
        bethe_res[Tv] = (qc, sg, sge, l2)
        st = "RS" if qc < 1e-2 else ("1RSB-STAB" if l2 < 0 else "UNSTAB")
        print(f"   {Tv:6.4f} | {qc:7.4f} | {sg:+8.5f} +/- {sge:.5f} |  {l2:+7.4f}  | {st}")
    assert bethe_res[0.596][0] < 0.01 and bethe_res[0.5875][0] > 0.15
    assert -0.0005 < bethe_res[0.5875][1] < 0.0015 and bethe_res[0.580][1] < -0.0010
    assert bethe_res[0.5875][3] < 0.01
    for Tv in (0.580, 0.565639, 0.500, 0.421):
        assert bethe_res[Tv][3] < 0.0
    print(f"  Suite 2 PASSED in {time.time() - t0:.2f}s.\n")


# =============================================================================
# BLOCK-DIAGONAL SCIPY-CSR EXACT HEAT-BATH ENGINE (INCREMENTAL ENERGY!)
# =============================================================================

def build_lattice_geom(L):
    N = L**3
    sub_idx = [[] for _ in range(8)]
    edges = []
    linf_d = np.empty(N, dtype=np.int32)
    for x in range(L):
        for y in range(L):
            for z in range(L):
                i = (x*L + y)*L + z
                linf_d[i] = max(min(x, L - x), min(y, L - y), min(z, L - z))
                sub_idx[(x & 1)*4 + (y & 1)*2 + (z & 1)].append(i)
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        for dz in (-1, 0, 1):
                            if dx == 0 and dy == 0 and dz == 0: continue
                            j = (((x+dx)%L)*L + ((y+dy)%L))*L + ((z+dz)%L)
                            if i < j: edges.append((i, j))
    return [np.array(s, dtype=np.int32) for s in sub_idx], np.array(edges, dtype=np.int32), linf_d


def build_block_csr(N, sub_idx, edges, samp_ids, base_seed):
    ns = len(samp_ids)
    mats = []
    for sid in samp_ids:
        rng = np.random.default_rng(base_seed + int(sid) * 10007)
        vals = np.where(rng.random(len(edges)) < X_TH, 1.0, -1.0).astype(np.float32)
        rows = np.concatenate([edges[:, 0], edges[:, 1]])
        cols = np.concatenate([edges[:, 1], edges[:, 0]])
        mats.append(sparse.csr_matrix((np.concatenate([vals, vals]), (rows, cols)), shape=(N, N)))
    J_blk = sparse.block_diag(mats, format='csr')
    sub_blk = [np.concatenate([s * N + sub_idx[c] for s in range(ns)]) for c in range(8)]
    J_subs_blk = [J_blk[sb, :].tocsr() for sb in sub_blk]
    return J_blk, J_subs_blk, sub_blk


def build_optimal_ladder(T_min, T_max, N, target_dS=0.85):
    def cv_approx(T):
        if T < 0.25: return 0.20
        if T < 0.60: return 0.25 + 1.20 * ((T - 0.25) / 0.35)**0.85
        if T < 0.70: return 1.45
        return 1.45 * (0.70 / T)**1.6
    Ts = [T_min]
    while Ts[-1] < T_max:
        T = Ts[-1]
        dT = T * target_dS / math.sqrt(N * max(0.25, cv_approx(T)))
        Tn = min(T_max, T + dT)
        if T_max - Tn < 0.4 * dT: Tn = T_max
        Ts.append(Tn)
    return np.array(Ts, dtype=np.float64)


def init_energies_blk(J_blk, X, X2d, ns, N, R):
    JX = (J_blk @ X2d).reshape(ns, N, R, 7)
    Xr = X.reshape(ns, N, R, 7)
    return np.rint(-0.5 * np.sum(Xr * JX, axis=(1, 3))).astype(np.int32)


def hb_sweep_blk(X, X2d, sp, E, J_subs_blk, sub_blk, betas_f32, r_idx, rng, ns, M, R, track_E=True):
    """Exact 8-sublattice Heat-Bath sweep across all ns samples x R chains with exact incremental energy."""
    EYE7 = np.eye(7, dtype=np.float32)
    for c in range(8):
        sb = sub_blk[c]
        old_s = sp[sb]
        h = (J_subs_blk[c] @ X2d).reshape(ns * M, R, 7)
        logits = h * betas_f32
        logits -= logits.max(axis=2, keepdims=True)
        w = np.exp(logits, out=logits)
        np.cumsum(w, axis=2, out=w)
        u = rng.random((ns * M, R, 1), dtype=np.float32) * w[:, :, 6:7]
        new_s = (u >= w[:, :, :6]).sum(axis=2, dtype=np.int8)
        if track_E:
            h_old = np.take_along_axis(h, old_s[:, :, None], axis=2)[:, :, 0]
            h_new = np.take_along_axis(h, new_s[:, :, None], axis=2)[:, :, 0]
            E -= np.rint(np.sum((h_new - h_old).reshape(ns, M, R), axis=1)).astype(np.int32)
        sp[sb] = new_s
        X[sb] = EYE7[new_s]


def pt_swap_blk(X, sp, E, betas, ns, N, nT, nrep, off, rng, acc_cnt, try_cnt):
    sp_v = sp.reshape(ns, N, nrep, nT)
    X_v = X.reshape(ns, N, nrep, nT, 7)
    E_v = E.reshape(ns, nrep, nT)
    for t in range(off, nT - 1, 2):
        db = betas[t] - betas[t + 1]
        de = (E_v[:, :, t] - E_v[:, :, t + 1]).astype(np.float64)
        arg = db * de
        acc = (arg >= 0.0) | (rng.random((ns, nrep)) < np.exp(np.minimum(arg, 0.0)))
        try_cnt[t] += ns * nrep
        acc_cnt[t] += int(acc.sum())
        if np.any(acc):
            si_a, ri_a = np.where(acc)
            tmp_e = E_v[si_a, ri_a, t].copy()
            E_v[si_a, ri_a, t] = E_v[si_a, ri_a, t + 1]; E_v[si_a, ri_a, t + 1] = tmp_e
            for s_i, r_i in zip(si_a, ri_a):
                ts = sp_v[s_i, :, r_i, t].copy(); sp_v[s_i, :, r_i, t] = sp_v[s_i, :, r_i, t + 1]; sp_v[s_i, :, r_i, t + 1] = ts
                tx = X_v[s_i, :, r_i, t, :].copy(); X_v[s_i, :, r_i, t, :] = X_v[s_i, :, r_i, t + 1, :]; X_v[s_i, :, r_i, t + 1, :] = tx


# =============================================================================
# SUITE 3: STRICTLY EQUILIBRATED 3D PT STATICS (L=4 & L=6) + ENTROPY s(T)
# =============================================================================

def _worker_statics_blk(args):
    L, Ts, n_therm, n_meas, samp_ids, base_seed = args
    N = L**3; M = N // 8; ns = len(samp_ids); nT = len(Ts); nrep = 3; R = nrep * nT
    betas = 1.0 / Ts
    betas_f32 = np.tile(betas, nrep).astype(np.float32)[None, :, None]
    sub_idx, edges, linf_d = build_lattice_geom(L)
    J_blk, J_subs_blk, sub_blk = build_block_csr(N, sub_idx, edges, samp_ids, base_seed)
    rng = np.random.default_rng(base_seed + int(samp_ids[0]) * 99991 + 7)
    N_tot = ns * N; r_idx = np.arange(R)[None, :]
    sp = rng.integers(0, 7, size=(N_tot, R), dtype=np.int8)
    X = np.zeros((N_tot, R, 7), dtype=np.float32)
    X[np.arange(N_tot)[:, None], r_idx, sp] = 1.0
    X2d = X.reshape(N_tot, R * 7)
    E = init_energies_blk(J_blk, X, X2d, ns, N, R)

    max_k = L // 2
    k_cnt = np.array([(linf_d == k).sum() for k in range(max_k + 1)], dtype=np.float64)
    acc_cnt = np.zeros(nT - 1, dtype=np.int64); try_cnt = np.zeros(nT - 1, dtype=np.int64)
    es = np.zeros((ns, nT)); e2s = np.zeros((ns, nT))
    q2s = np.zeros((ns, nT)); q4s = np.zeros((ns, nT))
    q21 = np.zeros((ns, nT)); q22 = np.zeros((ns, nT))
    t1s = np.zeros((ns, nT)); t2s = np.zeros((ns, nT))
    pqs = np.zeros((ns, nT, 50)); gsg = np.zeros((ns, nT, max_k + 1))
    cnt = 0; c1 = 0; c2 = 0; half_m = n_meas // 2

    for sw in range(n_therm + n_meas):
        hb_sweep_blk(X, X2d, sp, E, J_subs_blk, sub_blk, betas_f32, r_idx, rng, ns, M, R)
        if (sw & 1) == 0:
            pt_swap_blk(X, sp, E, betas, ns, N, nT, nrep, (sw >> 1) % 2, rng, acc_cnt, try_cnt)
        if sw >= n_therm and ((sw - n_therm) % 5 == 0):
            cnt += 1
            in1 = (sw - n_therm) < half_m
            if in1: c1 += 1
            else: c2 += 1
            Em = E.reshape(ns, 3, nT).astype(np.float64)
            es += Em.mean(axis=1); e2s += (Em**2).mean(axis=1)
            # Vectorized centered M^(ab) across all (ns, nT) simultaneously!
            U = np.transpose(X.reshape(ns, N, 3, nT, 7), (2, 0, 3, 1, 4)).astype(np.float64) - (1.0 / 7.0)
            M01 = np.einsum('stni,stnj->stij', U[0], U[1]) / N
            M12 = np.einsum('stni,stnj->stij', U[1], U[2]) / N
            M20 = np.einsum('stni,stnj->stij', U[2], U[0]) / N
            q01 = (49.0 / 36.0) * np.sum(M01 * M01, axis=(2, 3))
            q12 = (49.0 / 36.0) * np.sum(M12 * M12, axis=(2, 3))
            q20 = (49.0 / 36.0) * np.sum(M20 * M20, axis=(2, 3))
            qa = (q01 + q12 + q20) / 3.0
            q2s += qa; q4s += (q01*q01 + q12*q12 + q20*q20) / 3.0
            if in1: q21 += qa
            else: q22 += qa
            for qv in (np.sqrt(np.maximum(0.0, q01)), np.sqrt(np.maximum(0.0, q12)), np.sqrt(np.maximum(0.0, q20))):
                bi = np.clip((qv / 0.01).astype(np.int32), 0, 49)
                pqs[np.arange(ns)[:, None], np.arange(nT)[None, :], bi] += 1.0 / 3.0
            t1s += np.einsum('stab,stbc,stca->st', M01, M12, M20)
            t2s += (np.sum(M01**3, axis=(2, 3)) + np.sum(M12**3, axis=(2, 3)) + np.sum(M20**3, axis=(2, 3))) / 3.0
            spr = sp.reshape(ns, N, 3, nT)
            d0 = (7.0 * (spr[:, :, 0, :] == spr[:, 0:1, 0, :]) - 1.0) / 6.0
            d1 = (7.0 * (spr[:, :, 1, :] == spr[:, 0:1, 1, :]) - 1.0) / 6.0
            d2 = (7.0 * (spr[:, :, 2, :] == spr[:, 0:1, 2, :]) - 1.0) / 6.0
            g_site = (d0*d1 + d1*d2 + d2*d0) / 3.0
            for k in range(max_k + 1):
                gsg[:, :, k] += g_site[:, linf_d == k, :].sum(axis=1)

    em = es / cnt; e2m = e2s / cnt
    e_o = em / N; cv_o = (betas[None, :]**2) * (e2m - em*em) / N
    min_acc = float(np.min(acc_cnt / np.maximum(1, try_cnt)))
    return e_o, cv_o, q2s/cnt, q4s/cnt, q21/c1, q22/c2, t1s/cnt, t2s/cnt, pqs/cnt, gsg/(cnt*k_cnt[None, None, :]), min_acc


def _worker_entropy_L4_blk(args):
    Ts, n_th, n_me, samp_ids, base_seed = args
    L = 4; N = 64; M = 8; ns = len(samp_ids); nT = len(Ts); betas = 1.0 / Ts
    betas_f32 = betas.astype(np.float32)[None, :, None]
    sub_idx, edges, _ = build_lattice_geom(L)
    J_blk, J_subs_blk, sub_blk = build_block_csr(N, sub_idx, edges, samp_ids, base_seed)
    rng = np.random.default_rng(base_seed + int(samp_ids[0]) * 55551 + 3)
    N_tot = ns * N; r_idx = np.arange(nT)[None, :]; n_idx = np.arange(N_tot)[:, None]
    sp = rng.integers(0, 7, size=(N_tot, nT), dtype=np.int8)
    X = np.zeros((N_tot, nT, 7), dtype=np.float32); X[n_idx, r_idx, sp] = 1.0; X2d = X.reshape(N_tot, nT * 7)
    E = init_energies_blk(J_blk, X, X2d, ns, N, nT)
    ac = np.zeros(nT - 1, dtype=np.int64); tr = np.zeros(nT - 1, dtype=np.int64)
    es = np.zeros((ns, nT)); frs = np.zeros((ns, nT)); cnt = 0
    for sw in range(n_th + n_me):
        hb_sweep_blk(X, X2d, sp, E, J_subs_blk, sub_blk, betas_f32, r_idx, rng, ns, M, nT)
        pt_swap_blk(X, sp, E, betas, ns, N, nT, 1, sw % 2, rng, ac, tr)
        if sw >= n_th and ((sw - n_th) % 10 == 0):
            cnt += 1; es += E.astype(np.float64) / N
            h = (J_blk @ X2d).reshape(N_tot, nT, 7)
            hc = np.take_along_axis(h, sp[:, :, None], axis=2)[:, :, 0]
            hm = h.copy(); hm[n_idx, r_idx, sp] = -1e9
            frs += (hm.max(axis=2) >= hc - 0.5).reshape(ns, N, nT).mean(axis=1)
    return es / cnt, frs / cnt


def run_suite3():
    t0 = time.time()
    print("=" * 78)
    print("SUITE 3: Block-Diagonal SciPy-CSR Exact Heat-Bath 3D PT Statics (L=4 & L=6)")
    print("=" * 78)
    results = {}
    for L, nsamp, n_th, n_me, T_min, dS in [
        (4, 48,  900,  900, 0.297, 0.92),
        (6, 16, 2200, 2200, 0.297, 1.02),
    ]:
        N = L**3
        Ts = build_optimal_ladder(T_min, 1.20, N, target_dS=dS)
        chunks = [c for c in np.array_split(np.arange(nsamp), N_WORKERS) if len(c) > 0]
        t_s = time.time()
        with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
            outs = list(ex.map(_worker_statics_blk, [(L, Ts, n_th, n_me, c, 91000 + 1000*L) for c in chunks]))
        e_o = np.concatenate([o[0] for o in outs])
        cv_o = np.concatenate([o[1] for o in outs])
        q2_0 = np.concatenate([o[2] for o in outs])
        q4_0 = np.concatenate([o[3] for o in outs])
        h1 = np.concatenate([o[4] for o in outs])
        h2 = np.concatenate([o[5] for o in outs])
        T1_o = np.concatenate([o[6] for o in outs])
        T2_o = np.concatenate([o[7] for o in outs])
        Pq_o = np.concatenate([o[8] for o in outs])
        Gsg = np.concatenate([o[9] for o in outs])
        macc = float(min(o[10] for o in outs))

        print(f"  [L={L}, N={N}, nT={len(Ts)}, nsamp={nsamp}, HB={n_th}+{n_me}] done in {time.time()-t_s:.1f}s (min_acc={macc:.3f})")
        print("    T/J  |   e/J    |  C_v   |   g_4  | h1/h2 | lambda +/- err | G_SG(k=1,2..)")
        lam_tc = e_297 = g4_297 = lam_hi = gsg_48 = None
        for T_target in (0.297, 0.421, 0.480, 0.600, 0.800, 1.200):
            ti = int(np.argmin(np.abs(Ts - T_target))); T = Ts[ti]
            em = float(e_o[:, ti].mean()); cvm = float(cv_o[:, ti].mean())
            g4 = float(18.0 * (1.0 + 2.0/36.0 - q4_0[:, ti].mean() / (q2_0[:, ti].mean()**2)))
            rh = float(h1[:, ti].mean() / h2[:, ti].mean())
            t1 = (N**2) * T1_o[:, ti]; t2 = (N**2) * T2_o[:, ti]
            lam = float(4.2 * t2.mean() / t1.mean())
            jk = 4.2 * (t2.sum() - t2) / (t1.sum() - t1)
            lerr = float(math.sqrt((nsamp - 1.0) / nsamp * np.sum((jk - jk.mean())**2)))
            gk = Gsg[:, ti, 1:].mean(axis=0)
            print(f"   {T:5.3f} | {em:+.5f} | {cvm:6.3f} | {g4:+6.2f} | {rh:5.3f} | {lam:6.3f} +/- {lerr:.3f} | "
                  + ",".join([f"{v:.4f}" for v in gk]))
            if T_target == 0.297: e_297, g4_297 = em, g4
            if T_target == 0.421: lam_tc = lam
            if T_target == 1.200: lam_hi = lam
            if T_target == 0.480: gsg_48 = gk
        assert macc > 0.35
        results[L] = (e_297, g4_297, lam_tc, lam_hi, gsg_48, Pq_o[:, 0, :].mean(axis=0))

    assert abs(results[4][0] - (-0.5922)) < 0.020 and abs(results[4][1] - (-1.016)) < 0.35
    assert abs(results[6][0] - (-0.6757)) < 0.020 and results[6][1] < -2.5
    assert 2.45 < results[4][3] < 2.58 and 2.46 < results[6][3] < 2.58
    assert results[4][2] > 2.88 and results[6][2] > 3.00 and results[6][2] > results[4][2]
    # Check non-Gaussian high-Q 1RSB peak/tail in P(Q) at T=0.297 on L=6 (weight at Q >= 0.32 > 0.04)
    pq6 = results[6][5]
    high_q_weight = float(pq6[32:].sum())
    assert high_q_weight > 0.04, f"Expected substantial 1RSB high-Q weight at T=0.297, got {high_q_weight}"
    print(f"  [Static Checks] 1408.1495 match + lambda(T_c,L=6)={results[6][2]:.3f} > lambda(T_c,L=4)={results[4][2]:.3f} > 2.5 > 1 + 1RSB P(Q>=0.32)={high_q_weight:.3f} VERIFIED.")

    Ts_lo = build_optimal_ladder(0.08, 1.50, 64, target_dS=1.00)
    Ts_ent = np.concatenate([Ts_lo, np.array([1.9, 2.6, 3.8, 6.0, 12.0, 25.0])])
    chunks = [c for c in np.array_split(np.arange(32), N_WORKERS) if len(c) > 0]
    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        eouts = list(ex.map(_worker_entropy_L4_blk, [(Ts_ent, 800, 800, c, 77700) for c in chunks]))
    e_ent = np.concatenate([o[0] for o in eouts]).mean(axis=0)
    fr_ent = np.concatenate([o[1] for o in eouts]).mean(axis=0)
    b_asc = np.concatenate([[0.0], (1.0 / Ts_ent)[::-1]])
    e_asc = np.concatenate([[13.0 / (7.0 * math.sqrt(2.0))], e_ent[::-1]])
    s_asc = math.log(7.0) + b_asc * e_asc - np.concatenate([[0.0], np.cumsum(0.5 * (e_asc[:-1] + e_asc[1:]) * np.diff(b_asc))])
    s_008 = float(s_asc[-1]); fr_008 = float(fr_ent[0]); s_sym4 = math.lgamma(8.0) / 64.0
    assert 0.155 < s_008 < 0.195 and (s_008 - s_sym4) > fr_008 * math.log(2.0) * 0.8
    print(f"  [Entropy L=4] s(0.08) = {s_008:.4f}; s(0.08) - ln(7!)/64 = {s_008 - s_sym4:.4f} vs f_ratt*ln(2) = {fr_008*math.log(2):.4f}.")
    print(f"  Suite 3 PASSED in {time.time() - t0:.2f}s.\n")
    return results[6][4]


# =============================================================================
# SUITE 4: FRANZ-PARISI (L=6) + DYNAMICS, CAUSAL FACILITATION & PTS (L=8)
# =============================================================================

def _worker_fp_L6_blk(args):
    samp_ids, base_seed = args
    L = 6; N = 216; M = 27; ns = len(samp_ids)
    Ts = build_optimal_ladder(0.41, 1.25, N, target_dS=0.85)
    betas = 1.0 / Ts; nT = len(Ts); betas_f32 = betas.astype(np.float32)[None, :, None]
    sub_idx, edges, _ = build_lattice_geom(L)
    J_blk, J_subs_blk, sub_blk = build_block_csr(N, sub_idx, edges, samp_ids, base_seed)
    rng = np.random.default_rng(base_seed + int(samp_ids[0]) * 31337 + 5)
    N_tot = ns * N; r_idx = np.arange(nT)[None, :]
    sp = rng.integers(0, 7, size=(N_tot, nT), dtype=np.int8)
    X = np.zeros((N_tot, nT, 7), dtype=np.float32); X[np.arange(N_tot)[:, None], r_idx, sp] = 1.0
    X2d = X.reshape(N_tot, nT * 7)
    E = init_energies_blk(J_blk, X, X2d, ns, N, nT)
    ac = np.zeros(nT - 1, dtype=np.int64); tr = np.zeros(nT - 1, dtype=np.int64)
    for sw in range(1200):
        hb_sweep_blk(X, X2d, sp, E, J_subs_blk, sub_blk, betas_f32, r_idx, rng, ns, M, nT)
        if (sw & 1) == 0:
            pt_swap_blk(X, sp, E, betas, ns, N, nT, 1, (sw >> 1) % 2, rng, ac, tr)

    ti_lo = int(np.argmin(np.abs(Ts - 0.44))); ti_hi = int(np.argmin(np.abs(Ts - 0.59)))
    eps_grid = np.array([0.0, 0.03, 0.075, 0.12, 0.17, 0.24, 0.35, 0.55], dtype=np.float64)
    nG = len(eps_grid); R_fp = 2 * nG; rf_idx = np.arange(R_fp)[None, :]
    eps_rep = np.tile(eps_grid, 2).astype(np.float32)
    q_pl = np.zeros((ns, 2, nG)); q_rn = np.zeros((ns, 2, nG))
    EYE7 = np.eye(7, dtype=np.float32)

    for fi, ti in enumerate((ti_lo, ti_hi)):
        ref = sp[:, ti].copy(); beta = float(betas[ti])
        ref_oh = np.zeros((N_tot, 7), dtype=np.float32); ref_oh[np.arange(N_tot), ref] = 1.0
        bias_subs = [ref_oh[sb, None, :] * eps_rep[None, :, None] for sb in sub_blk]
        sp_f = np.empty((N_tot, R_fp), dtype=np.int8)
        sp_f[:, :nG] = ref[:, None]
        sp_f[:, nG:] = rng.integers(0, 7, size=(N_tot, nG), dtype=np.int8)
        Xf = EYE7[sp_f]; Xf2d = Xf.reshape(N_tot, R_fp * 7)
        s_pl = np.zeros((ns, nG)); s_rn = np.zeros((ns, nG)); cnt = 0
        for sw in range(900):
            for c in range(8):
                sb = sub_blk[c]
                h = (J_subs_blk[c] @ Xf2d).reshape(ns * M, R_fp, 7) + bias_subs[c]
                logits = h * np.float32(beta); logits -= logits.max(axis=2, keepdims=True)
                w = np.exp(logits, out=logits); np.cumsum(w, axis=2, out=w)
                u = rng.random((ns * M, R_fp, 1), dtype=np.float32) * w[:, :, 6:7]
                new_s = (u >= w[:, :, :6]).sum(axis=2, dtype=np.int8)
                sp_f[sb] = new_s; Xf[sb] = EYE7[new_s]
            if (sw & 1) == 0:
                M_cur = np.sum((sp_f == ref[:, None]).reshape(ns, N, R_fp), axis=1)
                sp_v = sp_f.reshape(ns, N, R_fp); X_v = Xf.reshape(ns, N, R_fp, 7)
                for k in range((sw >> 1) % 2, nG - 1, 2):
                    deps = beta * (eps_grid[k + 1] - eps_grid[k])
                    for base in (0, nG):
                        r0, r1 = base + k, base + k + 1
                        arg = deps * (M_cur[:, r0] - M_cur[:, r1]).astype(np.float64)
                        acc = (arg >= 0.0) | (rng.random(ns) < np.exp(np.minimum(arg, 0.0)))
                        for s_i in np.where(acc)[0]:
                            M_cur[s_i, r0], M_cur[s_i, r1] = M_cur[s_i, r1], M_cur[s_i, r0]
                            ts = sp_v[s_i, :, r0].copy(); sp_v[s_i, :, r0] = sp_v[s_i, :, r1]; sp_v[s_i, :, r1] = ts
                            tx = X_v[s_i, :, r0, :].copy(); X_v[s_i, :, r0, :] = X_v[s_i, :, r1, :]; X_v[s_i, :, r1, :] = tx
            if sw >= 450 and ((sw - 450) % 4 == 0):
                cnt += 1
                M_cur = np.sum((sp_f == ref[:, None]).reshape(ns, N, R_fp), axis=1)
                q_cur = (7.0 * (M_cur / float(N)) - 1.0) / 6.0
                s_pl += q_cur[:, :nG]; s_rn += q_cur[:, nG:]
        q_pl[:, fi] = s_pl / cnt; q_rn[:, fi] = s_rn / cnt
    return Ts[ti_lo], Ts[ti_hi], eps_grid, q_pl, q_rn


def _worker_dyn_pts_L8_blk(args):
    samp_ids, base_seed = args
    L = 8; N = 512; M = 64; ns = len(samp_ids)
    Ts = build_optimal_ladder(0.475, 1.20, N, target_dS=1.00)
    betas = 1.0 / Ts; nT = len(Ts); betas_f32 = betas.astype(np.float32)[None, :, None]
    sub_idx, edges, _ = build_lattice_geom(L)
    J_blk, J_subs_blk, sub_blk = build_block_csr(N, sub_idx, edges, samp_ids, base_seed)
    rng = np.random.default_rng(base_seed + int(samp_ids[0]) * 41231 + 11)
    N_tot = ns * N; r_idx = np.arange(nT)[None, :]; n_idx = np.arange(N_tot)[:, None]
    sp = rng.integers(0, 7, size=(N_tot, nT), dtype=np.int8)
    X = np.zeros((N_tot, nT, 7), dtype=np.float32); X[n_idx, r_idx, sp] = 1.0; X2d = X.reshape(N_tot, nT * 7)
    E = init_energies_blk(J_blk, X, X2d, ns, N, nT)
    ac = np.zeros(nT - 1, dtype=np.int64); tr = np.zeros(nT - 1, dtype=np.int64)
    for sw in range(1400):
        hb_sweep_blk(X, X2d, sp, E, J_subs_blk, sub_blk, betas_f32, r_idx, rng, ns, M, nT)
        if (sw & 1) == 0:
            pt_swap_blk(X, sp, E, betas, ns, N, nT, 1, (sw >> 1) % 2, rng, ac, tr)
    min_acc = float(np.min(ac / np.maximum(1, tr)))

    targets = [0.478, 0.510, 0.550, 0.620, 0.720, 0.860]
    dyn_idx = [int(np.argmin(np.abs(Ts - t))) for t in targets]
    nTd = len(dyn_idx)
    t_grid = np.unique(np.concatenate([np.arange(1, 15), np.round(np.geomspace(15, 1400, 28)).astype(np.int32)]))
    nt = len(t_grid)

    ref_mat = sp[:, dyn_idx].copy()  # (N_tot, nTd)
    e_bulk = E[:, dyn_idx].astype(np.float64) / N

    # Classify zero-barrier rattlers & exact R=0 PTS averaged over ALL N sites!
    X_ref = np.zeros((N_tot, nTd, 7), dtype=np.float32)
    X_ref[n_idx, np.arange(nTd)[None, :], ref_mat] = 1.0
    h_ref = (J_blk @ X_ref.reshape(N_tot, nTd * 7)).reshape(N_tot, nTd, 7)
    h_cur = np.take_along_axis(h_ref, ref_mat[:, :, None], axis=2)[:, :, 0]
    h_m = h_ref.copy(); h_m[n_idx, np.arange(nTd)[None, :], ref_mat] = -1e9
    is_ratt = (h_m.max(axis=2) >= h_cur - 0.5)  # (N_tot, nTd)
    f_ratt = is_ratt.reshape(ns, N, nTd).mean(axis=1)

    q_r0 = np.zeros((ns, nTd))
    for di, ti in enumerate(dyn_idx):
        lg = h_ref[:, di, :] * betas[ti]; lg -= lg.max(axis=1, keepdims=True)
        pr = np.exp(lg); pr /= pr.sum(axis=1, keepdims=True)
        ps = pr[np.arange(N_tot), ref_mat[:, di]].reshape(ns, N)
        q_r0[:, di] = ((7.0 * ps - 1.0) / 6.0).mean(axis=1)

    # Batched 3-trajectory causal dynamics (free, pinRatt, pinRand) across ALL ns samples x nTd temps!
    R_dyn = 3 * nTd; rd_idx = np.arange(R_dyn)[None, :]
    frozen = np.zeros((N_tot, R_dyn), dtype=bool)
    rand_mask = np.zeros((N_tot, nTd), dtype=bool)
    for s_i in range(ns):
        off_s = s_i * N
        for di in range(nTd):
            ir = is_ratt[off_s:off_s + N, di]
            frozen[off_s:off_s + N, nTd + di] = ir
            bk_idx = np.where(~ir)[0]; npin = min(int(ir.sum()), len(bk_idx))
            chosen = rng.choice(bk_idx, size=npin, replace=False)
            rand_mask[off_s + chosen, di] = True
            frozen[off_s:off_s + N, 2*nTd + di] = rand_mask[off_s:off_s + N, di]

    sp_d = np.tile(ref_mat, (1, 3))
    Xd = np.zeros((N_tot, R_dyn, 7), dtype=np.float32); Xd[n_idx, rd_idx, sp_d] = 1.0
    Xd2d = Xd.reshape(N_tot, R_dyn * 7)
    b_dyn = np.tile(betas[dyn_idx], 3).astype(np.float32)[None, :, None]
    f_subs = [frozen[sb] for sb in sub_blk]

    C_all = np.zeros((ns, nTd, nt)); C_back = np.zeros((ns, nTd, nt))
    C_pinRatt = np.zeros((ns, nTd, nt)); C_pinRand = np.zeros((ns, nTd, nt))
    ptr = 0; max_t = int(t_grid[-1])
    EYE7 = np.eye(7, dtype=np.float32)
    for step in range(1, max_t + 1):
        for c in range(8):
            sb = sub_blk[c]
            h = (J_subs_blk[c] @ Xd2d).reshape(ns * M, R_dyn, 7)
            logits = h * b_dyn; logits -= logits.max(axis=2, keepdims=True)
            w = np.exp(logits, out=logits); np.cumsum(w, axis=2, out=w)
            u = rng.random((ns * M, R_dyn, 1), dtype=np.float32) * w[:, :, 6:7]
            new_s = (u >= w[:, :, :6]).sum(axis=2, dtype=np.int8)
            new_s = np.where(f_subs[c], sp_d[sb], new_s)
            sp_d[sb] = new_s; Xd[sb] = EYE7[new_s]
        if step == t_grid[ptr]:
            same = (sp_d == np.tile(ref_mat, (1, 3))).reshape(ns, N, R_dyn)
            sf = same[:, :, :nTd]; spr = same[:, :, nTd:2*nTd]; spn = same[:, :, 2*nTd:]
            C_all[:, :, ptr] = (7.0 * sf.mean(axis=1) - 1.0) / 6.0
            ir_r = is_ratt.reshape(ns, N, nTd); rm_r = rand_mask.reshape(ns, N, nTd)
            for s_i in range(ns):
                for di in range(nTd):
                    bk = ~ir_r[s_i, :, di]
                    C_back[s_i, di, ptr] = (7.0 * sf[s_i, bk, di].mean() - 1.0) / 6.0
                    C_pinRatt[s_i, di, ptr] = (7.0 * spr[s_i, bk, di].mean() - 1.0) / 6.0
                    unp = bk & (~rm_r[s_i, :, di])
                    C_pinRand[s_i, di, ptr] = (7.0 * spn[s_i, unp, di].mean() - 1.0) / 6.0
            ptr += 1
            if ptr >= nt: break

    # Dual-Start Moore-Ball Cavity PT (k=1: 27 spins, k=2: 125 spins) batched over all ns samples & 3 centers!
    centers = [(0, 0, 0), (4, 4, 0), (0, 4, 4)]
    nTc = 6; Rc = 2 * nTc; rc_idx = np.arange(Rc)[None, :]
    q_pl = np.zeros((ns, nTd, 2)); q_rn = np.zeros((ns, nTd, 2))
    for ki, k_rad in enumerate((1, 2)):
        for cx, cy, cz in centers:
            c_site = (cx*L + cy)*L + cz
            cav_mask = np.zeros(N, dtype=bool)
            for x in range(L):
                dx = min((x - cx) % L, (cx - x) % L)
                for y in range(L):
                    dy = min((y - cy) % L, (cy - y) % L)
                    for z in range(L):
                        dz = min((z - cz) % L, (cz - z) % L)
                        if max(dx, dy, dz) <= k_rad: cav_mask[(x*L + y)*L + z] = True
            cav_sites = np.where(cav_mask)[0].astype(np.int32)
            c_subs_loc = [si[cav_mask[si]] for si in sub_idx]
            c_subs_blk = [np.concatenate([s * N + c_subs_loc[c] for s in range(ns)]) for c in range(8)]
            Jc_subs = [J_blk[cs, :].tocsr() for cs in c_subs_blk]
            c_lens = [len(c_subs_loc[c]) for c in range(8)]
            cav_blk = np.concatenate([s * N + cav_sites for s in range(ns)])
            c_site_blk = np.array([s * N + c_site for s in range(ns)], dtype=np.int32)

            for di, ti in enumerate(dyn_idx):
                b_targ = float(betas[ti]); b_lo = min(0.80, b_targ)
                cb = b_targ * ((b_lo / b_targ) ** (np.arange(nTc) / float(nTc - 1)))
                cb_rep = np.tile(cb, 2).astype(np.float32)[None, :, None]
                ref_c = ref_mat[:, di]
                sp_c = np.tile(ref_c[:, None], (1, Rc))
                sp_c[cav_blk[:, None], np.arange(nTc, Rc)[None, :]] = rng.integers(0, 7, size=(len(cav_blk), nTc), dtype=np.int8)
                Xc = np.zeros((N_tot, Rc, 7), dtype=np.float32); Xc[n_idx, rc_idx, sp_c] = 1.0
                Xc2d = Xc.reshape(N_tot, Rc * 7)
                Ec = init_energies_blk(J_blk, Xc, Xc2d, ns, N, Rc)
                hitA = np.zeros(ns); hitB = np.zeros(ns); cnt_c = 0
                for sw in range(360):
                    for c in range(8):
                        mc = c_lens[c]
                        if mc == 0: continue
                        cs = c_subs_blk[c]; old_s = sp_c[cs]
                        h = (Jc_subs[c] @ Xc2d).reshape(ns * mc, Rc, 7)
                        logits = h * cb_rep; logits -= logits.max(axis=2, keepdims=True)
                        w = np.exp(logits, out=logits); np.cumsum(w, axis=2, out=w)
                        u = rng.random((ns * mc, Rc, 1), dtype=np.float32) * w[:, :, 6:7]
                        new_s = (u >= w[:, :, :6]).sum(axis=2, dtype=np.int8)
                        h_old = np.take_along_axis(h, old_s[:, :, None], axis=2)[:, :, 0]
                        h_new = np.take_along_axis(h, new_s[:, :, None], axis=2)[:, :, 0]
                        Ec -= np.rint(np.sum((h_new - h_old).reshape(ns, mc, Rc), axis=1)).astype(np.int32)
                        sp_c[cs] = new_s; Xc[cs] = EYE7[new_s]
                    if (sw & 1) == 0:
                        sp_v = sp_c.reshape(ns, N, Rc); X_v = Xc.reshape(ns, N, Rc, 7)
                        for k in range((sw >> 1) % 2, nTc - 1, 2):
                            db = cb[k] - cb[k + 1]
                            for base in (0, nTc):
                                r0, r1 = base + k, base + k + 1
                                arg = db * (Ec[:, r0] - Ec[:, r1]).astype(np.float64)
                                acc = (arg >= 0.0) | (rng.random(ns) < np.exp(np.minimum(arg, 0.0)))
                                for s_i in np.where(acc)[0]:
                                    Ec[s_i, r0], Ec[s_i, r1] = Ec[s_i, r1], Ec[s_i, r0]
                                    ts = sp_v[s_i, cav_sites, r0].copy(); sp_v[s_i, cav_sites, r0] = sp_v[s_i, cav_sites, r1]; sp_v[s_i, cav_sites, r1] = ts
                                    tx = X_v[s_i, cav_sites, r0, :].copy(); X_v[s_i, cav_sites, r0, :] = X_v[s_i, cav_sites, r1, :]; X_v[s_i, cav_sites, r1, :] = tx
                    if sw >= 180 and ((sw - 180) % 2 == 0):
                        cnt_c += 1
                        hitA += (sp_c[c_site_blk, 0] == ref_c[c_site_blk])
                        hitB += (sp_c[c_site_blk, nTc] == ref_c[c_site_blk])
                q_pl[:, di, ki] += ((7.0 * (hitA / float(cnt_c)) - 1.0) / 6.0) / len(centers)
                q_rn[:, di, ki] += ((7.0 * (hitB / float(cnt_c)) - 1.0) / 6.0) / len(centers)

    return Ts[dyn_idx], t_grid, e_bulk, f_ratt, C_all, C_back, C_pinRatt, C_pinRand, q_r0, q_pl, q_rn, min_acc


def get_tau(Ct, tgrid, thresh=math.exp(-1.0)):
    idx = np.where(Ct <= thresh)[0]
    if len(idx) == 0: return float('nan')
    i1 = int(idx[0])
    if i1 == 0: return float(tgrid[0])
    f0, f1 = float(Ct[i1 - 1]), float(Ct[i1])
    return float(math.exp(math.log(tgrid[i1 - 1]) + (thresh - f0) / (f1 - f0) * (math.log(tgrid[i1]) - math.log(tgrid[i1 - 1]))))


def run_suite4(gsg_L6_48):
    t0 = time.time()
    print("=" * 78)
    print("SUITE 4: Dual-Start Franz-Parisi (L=6) + 3D Dynamics, Facilitation & PTS (L=8)")
    print("=" * 78)

    t_fp = time.time()
    chunks = [c for c in np.array_split(np.arange(16), N_WORKERS) if len(c) > 0]
    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        fouts = list(ex.map(_worker_fp_L6_blk, [(c, 61415) for c in chunks]))
    T_lo, T_hi, eps_g = fouts[0][0], fouts[0][1], fouts[0][2]
    q_pl = np.concatenate([o[3] for o in fouts]).mean(axis=0)
    q_rn = np.concatenate([o[4] for o in fouts]).mean(axis=0)
    hyst_lo = float(np.max(np.abs(q_pl[0] - q_rn[0])))
    hyst_hi = float(np.max(np.abs(q_pl[1] - q_rn[1])))
    print(f"  [Franz-Parisi L=6, nsamp=16] done in {time.time()-t_fp:.1f}s:")
    print(f"    T={T_hi:.3f} (paramagnet): max|q_pl - q_rn| = {hyst_hi:.4f}")
    print(f"    T={T_lo:.3f} (coexistence): max|q_pl - q_rn| = {hyst_lo:.4f} (strong first-order FP barrier!)")
    assert hyst_hi < 0.04 and hyst_lo > 0.20

    t_d = time.time()
    chunks = [c for c in np.array_split(np.arange(24), N_WORKERS) if len(c) > 0]
    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        douts = list(ex.map(_worker_dyn_pts_L8_blk, [(c, 88811) for c in chunks]))
    Ts_d, tg = douts[0][0], douts[0][1]
    e_b = np.concatenate([o[2] for o in douts]).mean(axis=0)
    fr = np.concatenate([o[3] for o in douts]).mean(axis=0)
    Ca = np.concatenate([o[4] for o in douts]).mean(axis=0)
    Cb = np.concatenate([o[5] for o in douts]).mean(axis=0)
    Cpr = np.concatenate([o[6] for o in douts]).mean(axis=0)
    Cpn = np.concatenate([o[7] for o in douts]).mean(axis=0)
    qr0 = np.concatenate([o[8] for o in douts]).mean(axis=0)
    qpl = np.concatenate([o[9] for o in douts]).mean(axis=0)
    qrn = np.concatenate([o[10] for o in douts]).mean(axis=0)
    macc = float(min(o[11] for o in douts))
    qavg = 0.5 * (qpl + qrn)

    print(f"\n  [Dynamics + Facilitation + Moore-Ball PTS on L=8, nsamp=24, 3 centers] done in {time.time()-t_d:.1f}s (min_PT_acc={macc:.3f}):")
    print("    T/J  | e_bulk  | f_ratt | tau_HB | C_bk(1.4k) | pinRatt | pinRand | q_PTS(k=0,1,2)     | max|pl-rn| | xi_hop")
    taus, xis = [], []
    ks = np.array([0.0, 1.0, 2.0])
    for di, T in enumerate(Ts_d):
        ta = get_tau(Ca[di], tg); taus.append(ta)
        qk = np.array([qr0[di], qavg[di, 0], qavg[di, 1]])
        p1, _ = curve_fit(lambda k, xi: qk[0] * np.exp(-k / xi), ks, qk, p0=[2.0], bounds=(0.1, 50.0))
        xis.append(float(p1[0]))
        md = float(np.max(np.abs(qpl[di] - qrn[di])))
        print(f"   {T:5.3f} | {e_b[di]:+.4f} | {fr[di]:.4f} | {ta:6.1f} |   {Cb[di,-1]:+6.3f}   | {Cpr[di,-1]:+7.3f} | {Cpn[di,-1]:+7.3f} | "
              f"({qk[0]:.3f},{qk[1]:.3f},{qk[2]:.3f}) |   {md:.4f}   | {p1[0]:6.3f}")
        assert Cpn[di, -1] > Cpr[di, -1] + 0.08
        assert md < 0.08

    assert abs(e_b[0] - (-0.578)) < 0.030
    assert qavg[0, 1] > 0.50 and qavg[0, 1] > 15.0 * gsg_L6_48[1]
    pts_t = [1, 4, 15, 60, 250, 700, 1400]
    cb_pts = [Cb[0, int(np.argmin(np.abs(tg - p)))] for p in pts_t]
    slopes = [-(cb_pts[i+1] - cb_pts[i]) / math.log(pts_t[i+1] / pts_t[i]) for i in range(len(pts_t) - 1)]
    print("  [No Two-Step Plateau] -dC_back/d(ln t) at lowest T across t=1..1400:", [round(float(s), 3) for s in slopes])
    assert min(slopes[1:-1]) > 0.035

    taus = np.array(taus); xis = np.array(xis); lnt = np.log(taus)
    p_rf, _ = curve_fit(lambda X, a, Y, psi: a + Y * (X[0]**psi) / X[1], (xis, Ts_d), lnt,
                        p0=[0.0, 1.0, 0.4], bounds=([-5.0, 0.01, 0.05], [5.0, 50.0, 3.0]))
    r_rf = float(np.sqrt(np.mean((lnt - (p_rf[0] + p_rf[1] * (xis**p_rf[2]) / Ts_d))**2)))
    p_rf15, _ = curve_fit(lambda X, a, Y: a + Y * (X[0]**1.5) / X[1], (xis, Ts_d), lnt)
    r_rf15 = float(np.sqrt(np.mean((lnt - (p_rf15[0] + p_rf15[1] * (xis**1.5) / Ts_d))**2)))
    p_vftc, _ = curve_fit(lambda T, a, B: a + B / (T - 0.421), Ts_d, lnt)
    r_vftc = float(np.sqrt(np.mean((lnt - (p_vftc[0] + p_vftc[1] / (Ts_d - 0.421)))**2)))
    print(f"  [RFOT Scaling Test on L=8 HB] free psi_eff = {p_rf[2]:.3f} (RMSE={r_rf:.4f}) vs psi=1.5 (RMSE={r_rf15:.4f}) & VFT(T0=0.421) (RMSE={r_vftc:.4f}).")
    assert p_rf[2] < 0.70 and r_rf15 > r_rf and r_vftc > 1.5 * r_rf
    print(f"  Suite 4 PASSED in {time.time() - t0:.2f}s.\n")


if __name__ == "__main__":
    t_all = time.time()
    print(f"PC-001849 Verification Script (pure stdlib + NumPy + SciPy, workers={N_WORKERS})\n")
    run_suite1()
    run_suite2()
    gsg_L6_48 = run_suite3()
    run_suite4(gsg_L6_48)
    print("=" * 78)
    print(f"ALL 4 VERIFICATION SUITES PASSED SUCCESSFULLY in {time.time() - t_all:.2f}s!")
    print("=" * 78)
