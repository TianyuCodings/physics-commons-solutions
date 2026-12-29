#!/usr/bin/env python3
"""
Independent verification suite for PC-000930 (PC-930):
Resolution of Makarov-Smirnov's massive SLE_3 program (Problems A & B) for the
thermal near-critical spin-Ising interface on the Dobrushin square (0,1)^2 for
both mass signs m > 0 and m < 0.

Uses ONLY Python standard library, numpy, and scipy. No network access.
"""

import time
import math
from collections import deque
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve

t_start = time.time()
beta_c = 0.5 * math.log(1.0 + math.sqrt(2.0))


def suite_1_target1_ito_and_exponents():
    print("=== SUITE 1: Exact kappa=3 pole-canceling kernel, phi(Z) Ito bounds & exponents ===")
    rng = np.random.default_rng(2026)

    # 1a. Exact kappa=3 rank-one cancellation in dP_t(z,w) and dQ_t(z,w)
    max_err_P = 0.0
    max_err_Q = 0.0
    for _ in range(200):
        Z = rng.uniform(-2.0, 2.0) + 1j * rng.uniform(0.2, 2.0)
        U = rng.uniform(-2.0, 2.0) + 1j * rng.uniform(0.2, 2.0)
        if abs(U - Z) < 0.1 or abs(np.conj(U) - Z) < 0.1:
            continue
        kappa = 3.0
        P = 1.0 / Z + 1.0 / (U - Z)
        dt_P = (-1.0 / Z**2 - 1.0 / U**2) * P - 2.0 / Z**3 + 2.0 / (U * Z * (U - Z)) + 0.5 * kappa * (2.0 / Z**3)
        max_err_P = max(max_err_P, abs(dt_P - (-1.0 / (Z**2 * U))))
        Ub = np.conj(U)
        Q = 1.0 / Z + 1.0 / (Ub - Z)
        dt_Q = (-1.0 / Z**2 - 1.0 / Ub**2) * Q - 2.0 / Z**3 + 2.0 / (Ub * Z * (Ub - Z)) + 0.5 * kappa * (2.0 / Z**3)
        max_err_Q = max(max_err_Q, abs(dt_Q - (-1.0 / (Z**2 * Ub))))
    print(f"  1a. dP_t, dQ_t exact kappa=3 cancellation: max_err_P={max_err_P:.3e}, max_err_Q={max_err_Q:.3e}")
    assert max_err_P < 1e-13 and max_err_Q < 1e-13

    # 1b. Exact Ito inequalities for phi(Z) = R^2 / (1 + R^2)^(1/4)
    logR = rng.uniform(-6.0, 4.0, size=100000)
    R = 10.0**logR
    th = rng.uniform(1e-6, math.pi - 1e-6, size=100000)
    X = R * np.cos(th)
    Y = R * np.sin(th)
    s = R**2
    phi = s * (1.0 + s)**(-0.25)
    fp = (1.0 + 0.75 * s) * (1.0 + s)**(-1.25)
    fpp = (-0.5 - 0.1875 * s) * (1.0 + s)**(-2.25)
    dX_phi = 2.0 * X * fp
    dY_phi = 2.0 * Y * fp
    dXX_phi = 2.0 * fp + 4.0 * X**2 * fpp

    # Finite-difference sanity check
    for i in range(30):
        if R[i] < 1e-2 or R[i] > 1e2:
            continue
        x0, y0 = X[i], Y[i]
        h = 1e-4 * max(1.0, R[i])
        phi_fn = lambda x, y: (x**2 + y**2) * (1.0 + x**2 + y**2)**(-0.25)
        assert abs((phi_fn(x0 + h, y0) - phi_fn(x0 - h, y0)) / (2 * h) - dX_phi[i]) / (abs(dX_phi[i]) + 1e-12) < 1e-5
        assert abs((phi_fn(x0, y0 + h) - phi_fn(x0, y0 - h)) / (2 * h) - dY_phi[i]) / (abs(dY_phi[i]) + 1e-12) < 1e-5
        assert abs((phi_fn(x0 + h, y0) - 2 * phi_fn(x0, y0) + phi_fn(x0 - h, y0)) / h**2 - dXX_phi[i]) / (abs(dXX_phi[i]) + 1e-12) < 1e-5

    drift_0 = 4.0 * (X**2 - Y**2) / s * fp + 3.0 * fp + 6.0 * X**2 * fpp
    r_d0 = np.max(np.abs(drift_0) / ((1.0 + s)**(-0.25)))
    r_db = np.max(np.abs(2.0 * X * fp) / (R * (1.0 + s)**(-0.25)))
    r_yg = np.max((6.0 * dX_phi**2 / phi) / ((1.0 + s)**(-0.25)))
    print(f"  1b. phi(Z) Ito bounds: drift_0/w <= {r_d0:.6f} (<=7), drift_b/(R*w) <= {r_db:.6f} (<=2), Young/w <= {r_yg:.6f} (<=24)")
    assert r_d0 <= 7.0001 and r_db <= 2.0001 and r_yg <= 24.0001

    # 1c. Reverse-SLE_3 exponent check at lambda = 97/48 in (2, 49/24)
    lam = 97.0 / 48.0
    alpha = (7.0 - math.sqrt(49.0 - 24.0 * lam)) / 3.0
    beta = -3.0 * alpha**2 / 8.0
    r_exp = (alpha + beta) / lam - 2.0 + 1.0
    th_exp = beta / lam
    t_exp = -0.5 * (alpha + beta)
    # Check Ito drift equations in Lemma 2.4
    eq_X = 1.5 * alpha**2 - 3.5 * alpha + 2.0 * beta + 2.0 * lam
    eq_Y = 3.5 * alpha + 2.0 * beta - 2.0 * lam
    eta = 1.0 / 192.0
    assert abs(eq_X) < 1e-13 and abs(eq_Y) < 1e-13
    assert r_exp > -1.0 and th_exp > -1.0 and t_exp > -1.0
    assert 2.0 * (1.0 + 2.0 * eta) <= lam + 1e-15
    print(f"  1c. Lemma 2.4 at lam=97/48: alpha={alpha:.5f}, beta={beta:.5f}, "
          f"r_exp={r_exp:.5f}>-1, th_exp={th_exp:.5f}>-1, t_exp={t_exp:.5f}>-1, 2*(1+2*eta)={2*(1+2*eta):.6f}<=lam")


def suite_2_target1_reciprocity():
    print("\n=== SUITE 2: Rotated Fredholm operator T_tilde & Green reciprocity Gamma^* = -sqrt(3)*c_t*s'(0) ===")

    def mu_smooth(u, m):
        r = np.abs(u)
        return m * np.exp(-0.5 / (r**2 + 1e-12)) * (1.0 + 0.5 * np.real(u) / (1.0 + r)) / (1.0 + r**2)

    def mu_singular(u, m):
        # Scales as |u|^{0.45} near 0 => mu/|u|^2 ~ |u|^{-1.55} in L^1(H) \ L^{4/3}(H)!
        r = np.abs(u)
        return m * (r**0.45) * (1.0 + 0.6 * np.real(u) / (r + 0.2)) / (1.0 + r**2)**1.225

    def run_case(mu_func, label):
        print(f"  [{label}]")
        for m in [0.6, -0.6]:
            errs = []
            for Nr in [16, 24, 32]:
                Nth = Nr
                r_edges = np.geomspace(1e-4, 40.0, Nr + 1)
                r_mid = np.sqrt(r_edges[:-1] * r_edges[1:])
                dr = r_edges[1:] - r_edges[:-1]
                th_edges = np.linspace(0.0, math.pi, Nth + 1)
                th_mid = 0.5 * (th_edges[:-1] + th_edges[1:])
                dth = th_edges[1:] - th_edges[:-1]
                RR, TT = np.meshgrid(r_mid, th_mid, indexing='ij')
                DR, DT = np.meshgrid(dr, dth, indexing='ij')
                U = (RR * np.exp(1j * TT)).ravel()
                dA = (RR * DR * DT).ravel()
                N = len(U)
                mu = mu_func(U, m)

                V = U[:, None]
                Uj = U[None, :]
                Ubj = np.conj(Uj)
                diff = Uj - V
                np.fill_diagonal(diff, np.inf)
                K1 = (2j / math.pi) * (mu * dA)[None, :] / diff
                K2 = -(2j / math.pi) * (mu * dA)[None, :] / (Ubj - V)

                def real_mat(Ah, Ahbar):
                    M = np.empty((2 * N, 2 * N))
                    M[:N, :N] = np.real(Ah + Ahbar)
                    M[:N, N:] = np.imag(-Ah + Ahbar)
                    M[N:, :N] = np.imag(Ah + Ahbar)
                    M[N:, N:] = np.real(Ah - Ahbar)
                    return M

                def solve_op(Mop, rhs):
                    b = np.concatenate([np.real(rhs), np.imag(rhs)])
                    sol = np.linalg.solve(np.eye(2 * N) - Mop, b)
                    return sol[:N] + 1j * sol[N:]

                MT = real_mat(K2, K1)
                g_hat = solve_op(MT, np.ones(N, dtype=complex))
                phase = np.conj(g_hat) / g_hat
                s0 = np.sum((2j / math.pi) * mu * dA * (phase / U - np.conj(phase) / np.conj(U)))
                sp0 = np.sum((2j / math.pi) * mu * dA * (phase / U**2 - np.conj(phase) / np.conj(U)**2))
                g0 = float(np.real(np.exp(s0)))
                c_t = 1.0 / g0
                if m > 0:
                    assert 0.0 < c_t < 1.0
                else:
                    assert c_t > 1.0

                rot = U / np.conj(U)
                K1t = K1 * rot[None, :]
                K2t = K2 * np.conj(rot)[None, :]
                MTt = real_mat(K2t, K1t)
                s3c = math.sqrt(3.0) * c_t
                rhs_rt = K1t @ (s3c / np.conj(U)) + K2t @ (s3c / U)
                r_tilde = solve_op(MTt, rhs_rt)
                B_star = s3c / U + r_tilde
                A_star = B_star / U
                Gamma_star = float((4.0 / math.pi) * np.sum(mu * dA * np.imag(A_star)))
                target = float(-math.sqrt(3.0) * c_t * np.real(sp0))
                rel_err = abs(Gamma_star - target) / abs(target)
                errs.append(rel_err)
                print(f"    m={m:+.1f}, {Nr}x{Nth}: c_t={c_t:.5f}, Gamma^*={Gamma_star:+.6f}, "
                      f"-sqrt(3)c s'(0)={target:+.6f}, rel_err={rel_err:.2e}")
            assert errs[-1] < 0.01 and errs[-1] < errs[0]

    run_case(mu_smooth, "Smooth asymmetric density")
    run_case(mu_singular, "Full-mass singular density mu~|u|^0.45 (mu/|u|^2 in L^1 \\ L^{4/3})")


def suite_3_exact_ising_enumeration():
    print("\n=== SUITE 3: Exact finite-lattice Dobrushin slit-square Ising enumeration ===")
    # 4 x 3 interior primal grid Omega_4x3 = {1..4} x {1..3}, outer boundary on {0,5}x{0..4} and {0..5}x{0,4}.
    # Dobrushin b.c.: ix <= 2 is +1, ix >= 3 is -1.
    # Add a rough hooked slit inspecting (2,1)=+1, (3,1)=-1, (3,2)=-1, (4,1)=-1 -> creates a dead-end pocket at face (3,1)?
    # Even cleaner: inspect (2,1)=+1, (3,1)=-1 (vertical step 1), then (2,2)=+1, (3,2)=-1 (vertical step 2),
    # and test exact 1-step martingale identity from step 1 to step 2 AND exact s-holomorphicity + H >= 0!
    W, H = 4, 3
    delta = 1.0 / W

    def exact_ising_observable(fixed_dict, a_edge, b_edge, beta):
        """
        Compute exact Dobrushin Ising partition function Z_Dob, all-plus Z_+,
        and exact Kadanoff-Ceva observable X(u, v) = exp(-2*beta)*E^Dob[sigma_u * mu_{v, b*}]
        for every active corner (u, v) by exact enumeration over all 2^{|free|} spin configs.
        """
        free_verts = [(ix, iy) for ix in range(1, W + 1) for iy in range(1, H + 1)
                      if (ix, iy) not in fixed_dict]
        n_free = len(free_verts)
        free_idx = {v: i for i, v in enumerate(free_verts)}
        # Build all nearest-neighbor edges touching at least one free vertex, PLUS edges between fixed vertices?
        # Constant fixed-fixed edges cancel in expectation; include all edges in [0..W+1]x[0..H+1] touching >=1 interior vertex.
        # Better: include ALL edges with at least one endpoint in free_verts.
        int_edges = []
        for ix in range(0, W + 2):
            for iy in range(0, H + 2):
                for dx, dy in [(1, 0), (0, 1)]:
                    u1, u2 = (ix, iy), (ix + dx, iy + dy)
                    if u2[0] <= W + 1 and u2[1] <= H + 1:
                        if u1 in free_idx or u2 in free_idx:
                            int_edges.append((u1, u2))

        # Vectorized spin enumeration over 2^n_free configurations
        n_cfg = 1 << n_free
        bits = ((np.arange(n_cfg, dtype=np.int32)[:, None] >> np.arange(n_free)) & 1)
        spins_free = 2 * bits - 1  # shape (n_cfg, n_free) in {-1, +1}

        def get_spin_vec(u):
            if u in free_idx:
                return spins_free[:, free_idx[u]]
            return np.full(n_cfg, fixed_dict[u], dtype=np.int32)

        energy = np.zeros(n_cfg, dtype=np.float64)
        for u1, u2 in int_edges:
            energy += get_spin_vec(u1) * get_spin_vec(u2)
        weights = np.exp(beta * energy)
        Z_Dob = float(np.sum(weights))

        # Active dual faces (fx, fy) in {0..W} x {0..H} not cut off by fixed opposite-spin edges behind slit:
        # Here we compute X(u, v) on any active face v by picking a dual path from v to b* = (2, H) crossing only
        # interior/active edges (for each face v, BFS on dual graph without crossing fixed-fixed edges!).
        # Define active dual edges: those dual to primal edges NOT connecting two fixed vertices (except b_edge and a_edge).
        # Wait: in our slit domain, a primal edge between two fixed vertices is a boundary edge of the slit domain;
        # crossing a boundary edge with SAME fixed spins multiplies mu by exp(-2*beta) (constant, irrelevant for interior dual paths!).
        # Simply restrict dual BFS to dual edges crossing primal edges with at least one free endpoint!
        dual_adj = {}
        for fx in range(0, W + 1):
            for fy in range(0, H + 1):
                dual_adj[(fx, fy)] = []
        # Horizontal primal edge ((ix, iy), (ix+1, iy)) separates faces (ix, iy-1) and (ix, iy)
        for ix in range(0, W + 1):
            for iy in range(1, H + 1):
                u1, u2 = (ix, iy), (ix + 1, iy)
                if u1 in free_idx or u2 in free_idx:
                    dual_adj[(ix, iy - 1)].append(((ix, iy), (u1, u2)))
                    dual_adj[(ix, iy)].append(((ix, iy - 1), (u1, u2)))
        # Vertical primal edge ((ix, iy), (ix, iy+1)) separates faces (ix-1, iy) and (ix, iy)
        for ix in range(1, W + 1):
            for iy in range(0, H + 1):
                u1, u2 = (ix, iy), (ix, iy + 1)
                if u1 in free_idx or u2 in free_idx:
                    dual_adj[(ix - 1, iy)].append(((ix, iy), (u1, u2)))
                    dual_adj[(ix, iy)].append(((ix - 1, iy), (u1, u2)))

        b_face = b_edge[1]  # inner face adjacent to top marked edge b
        # BFS from b_face to get a dual path to every reachable face
        parent = {b_face: None}
        q = deque([b_face])
        while q:
            cur = q.popleft()
            for nxt, pedge in dual_adj[cur]:
                if nxt not in parent:
                    parent[nxt] = (cur, pedge)
                    q.append(nxt)

        # Compute mu_{v, b_face} for each reachable face v
        mu_vec = {b_face: np.ones(n_cfg, dtype=np.float64)}
        order = [b_face]
        q = deque([b_face])
        seen = {b_face}
        while q:
            cur = q.popleft()
            for nxt, pedge in dual_adj[cur]:
                if nxt not in seen and parent[nxt][0] == cur:
                    seen.add(nxt)
                    u1, u2 = pedge
                    mu_vec[nxt] = mu_vec[cur] * np.exp(-2.0 * beta * get_spin_vec(u1) * get_spin_vec(u2))
                    q.append(nxt)
                    order.append(nxt)

        # Compute X_abs(u, v) = |E^Dob[sigma_u * mu_{v, b_face}]| (note: at b_face, u_L=(2,H+1) has +1, u_R=(3,H+1) has -1,
        # so |E[sigma_{u_L} * 1]| = 1!). Normalize so X(u_L, b_face) = 1.
        X_sq = {}
        for v in order:
            fx, fy = v
            for u in [(fx, fy), (fx + 1, fy), (fx + 1, fy + 1), (fx, fy + 1)]:
                val = float(np.sum(weights * get_spin_vec(u) * mu_vec[v]) / Z_Dob)
                X_sq[(u, v)] = val**2
        return Z_Dob, order, X_sq, free_idx, spins_free, weights

    # Base outer boundary Dobrushin condition
    base_fixed = {}
    for ix in range(0, W + 2):
        for iy in range(0, H + 2):
            if ix == 0 or ix == W + 1 or iy == 0 or iy == H + 1:
                base_fixed[(ix, iy)] = +1 if ix <= 2 else -1

    # Slit g0: bottom step only -> (2,1)=+1, (3,1)=-1 fixed
    g0 = dict(base_fixed)
    g0[(2, 1)] = +1
    g0[(3, 1)] = -1

    # From g0, the interface enters face (2, 1) with ahead corners F_L=(2,2), F_R=(3,2).
    # Yu Feng turning rule:
    #   Branch 1: sigma(2,2) = -1 (turn left, only (2,2) inspected)
    #   Branch 2: sigma(2,2) = +1, sigma(3,2) = -1 (go straight)
    #   Branch 3: sigma(2,2) = +1, sigma(3,2) = +1 (turn right)
    g_L = dict(g0); g_L[(2, 2)] = -1
    g_S = dict(g0); g_S[(2, 2)] = +1; g_S[(3, 2)] = -1
    g_R = dict(g0); g_R[(2, 2)] = +1; g_R[(3, 2)] = +1

    for m_val in [-0.5, 0.0, +0.5]:
        beta = beta_c - m_val * delta
        th = 2.0 * math.atan(math.exp(-2.0 * beta))
        comp_bound = 1.0 + 4.0 * math.cos(th)**2 / (math.sin(th)**4)

        Z0, faces0, Xsq0, fidx0, sp0, w0 = exact_ising_observable(g0, ('H', 2, 1), ('H', (2, H)), beta)
        # Compute exact branch probabilities under g0
        s22 = sp0[:, fidx0[(2, 2)]]
        s32 = sp0[:, fidx0[(3, 2)]]
        p_L = float(np.sum(w0[s22 == -1]) / Z0)
        p_S = float(np.sum(w0[(s22 == +1) & (s32 == -1)]) / Z0)
        p_R = float(np.sum(w0[(s22 == +1) & (s32 == +1)]) / Z0)
        assert abs(p_L + p_S + p_R - 1.0) < 1e-14

        _, _, XsqL, _, _, _ = exact_ising_observable(g_L, None, ('H', (2, H)), beta)
        _, _, XsqS, _, _, _ = exact_ising_observable(g_S, None, ('H', (2, H)), beta)
        _, _, XsqR, _, _, _ = exact_ising_observable(g_R, None, ('H', (2, H)), beta)

        # Check exact martingale identity for X(u, v) at bulk corner ((1, 2), (1, 2))!
        # Wait: X has a sign, here check signed expectation directly via sqrt with consistent sign on top row:
        # At face v=(1, 2) and u=(1, 3), both X have same sign (+1) since sigma_u is near + boundary!
        c_test = ((1, 3), (1, 2))
        mart_err = abs(math.sqrt(Xsq0[c_test]) - (p_L * math.sqrt(XsqL[c_test]) + p_S * math.sqrt(XsqS[c_test]) + p_R * math.sqrt(XsqR[c_test])))

        # Integrate H^circ, H^bull on g_S (a 2-step slit domain) and check H >= 0, comparability, inc_err!
        _, facesS, XsqS_full, fidxS, _, _ = exact_ising_observable(g_S, None, ('H', (2, H)), beta)
        Hc, Hb = {(0, 0): 0.0}, {}
        u2v, v2u = {}, {}
        for v in facesS:
            fx, fy = v
            v2u[v] = [(fx, fy), (fx + 1, fy), (fx + 1, fy + 1), (fx, fy + 1)]
            for u in v2u[v]:
                u2v.setdefault(u, []).append(v)
        q = deque([('u', (0, 0))])
        inc_err = 0.0
        while q:
            k, nd = q.popleft()
            if k == 'u':
                for v in u2v.get(nd, []):
                    val = Hc[nd] + delta * XsqS_full[(nd, v)]
                    if v not in Hb:
                        Hb[v] = val
                        q.append(('v', v))
                    else:
                        inc_err = max(inc_err, abs(Hb[v] - val))
            else:
                for u in v2u[nd]:
                    val = Hb[nd] - delta * XsqS_full[(u, nd)]
                    if u not in Hc:
                        Hc[u] = val
                        q.append(('u', u))
                    else:
                        inc_err = max(inc_err, abs(Hc[u] - val))
        min_Hc = min(Hc.values())
        max_bdry_Hc = max(abs(Hc[u]) for u in Hc if u not in fidxS)
        max_comp = max(Hb[v] / Hc[u] for u in fidxS if Hc[u] > 1e-12 for v in u2v[u])
        print(f"  m={m_val:+.1f}: mart_err={mart_err:.2e}, inc_err={inc_err:.2e}, max|Hc|_bdry={max_bdry_Hc:.2e}, "
              f"min_Hc={min_Hc:.2e}, max(Hb/Hc)={max_comp:.4f} (<= {comp_bound:.4f})")
        assert mart_err < 1e-13 and inc_err < 1e-13 and max_bdry_Hc < 1e-13
        assert min_Hc > -1e-13 and max_comp <= comp_bound + 1e-9


def suite_4_local_discrete_inequalities():
    print("\n=== SUITE 4: Local vertex inequalities, H^(1/2) superharmonicity, 1D massive exp & harmonic measure ===")
    rng = np.random.default_rng(12345)
    delta = 0.01

    # 4a. Sharp comparability constant q_min(th) = sin^4(th) / (4 cos^2(th))
    for m_test in [-1.0, 0.0, +1.0]:
        th = 2.0 * math.atan(math.exp(-2.0 * (beta_c - m_test * delta)))
        exact_qmin = (math.sin(th)**4) / (4.0 * math.cos(th)**2)
        s = math.sin(th)
        t2 = math.tan(th)**2
        Y = rng.normal(size=(200000, 4))
        Y /= np.max(np.abs(Y), axis=1, keepdims=True)
        q0 = t2 * (Y[:, 0]**2 + Y[:, 1]**2 - 2.0 * Y[:, 0] * Y[:, 1] / s)
        q1 = t2 * (Y[:, 1]**2 + Y[:, 2]**2 - 2.0 * Y[:, 1] * Y[:, 2] / s)
        q2 = t2 * (Y[:, 2]**2 + Y[:, 3]**2 - 2.0 * Y[:, 2] * Y[:, 3] / s)
        q3 = t2 * (Y[:, 3]**2 + Y[:, 0]**2 + 2.0 * Y[:, 3] * Y[:, 0] / s)
        Q = np.stack([q0, q1, q2, q3], axis=1)
        qmax = np.max(Q, axis=1)
        # Also evaluate exact minimizer y = (1, sin(th)/2, 0, -sin(th)/2)? Wait: y1 = (1/s) - sqrt(1/s^2 - 1 + s^2/4) = s/2!
        # Check: (1/s - s/2)^2 = 1/s^2 - 1 + s^2/4 => y1 = s/2 EXACTLY!
        a_opt = 0.5 * s
        q_opt = t2 * (1.0 + a_opt**2 - 2.0 * a_opt / s)
        assert abs(q_opt - exact_qmin) < 1e-15 and abs(t2 * a_opt**2 - exact_qmin) < 1e-15
        assert np.min(qmax) >= exact_qmin - 1e-12
        print(f"  4a. m={m_test:+.1f}: exact q_min={exact_qmin:.8f}, MC min(qmax)={np.min(qmax):.8f}, sharp ratio 1+1/q_min={1+1/exact_qmin:.4f}")

    # 4b. Discrete massive superharmonicity Delta^circ(H^{1/2}) <= C_3 m^2 H^{1/2} for m < 0
    for m_test in [-0.5, -1.0, -2.0]:
        th = 2.0 * math.atan(math.exp(-2.0 * (beta_c - m_test * delta)))
        s = math.sin(th)
        t2 = math.tan(th)**2
        Y = rng.normal(size=(200000, 4))
        Y /= np.max(np.abs(Y), axis=1, keepdims=True)
        Q = np.stack([
            t2 * (Y[:, 0]**2 + Y[:, 1]**2 - 2.0 * Y[:, 0] * Y[:, 1] / s),
            t2 * (Y[:, 1]**2 + Y[:, 2]**2 - 2.0 * Y[:, 1] * Y[:, 2] / s),
            t2 * (Y[:, 2]**2 + Y[:, 3]**2 - 2.0 * Y[:, 2] * Y[:, 3] / s),
            t2 * (Y[:, 3]**2 + Y[:, 0]**2 + 2.0 * Y[:, 3] * Y[:, 0] / s),
        ], axis=1)
        qmax = np.max(Q, axis=1)
        H0 = qmax * (1.0 + np.exp(rng.uniform(-6.0, 8.0, size=len(qmax))))
        Hs = H0[:, None] - Q
        ratio = np.sum(np.sqrt(Hs) - np.sqrt(H0)[:, None], axis=1) / (delta**2 * m_test**2 * np.sqrt(H0))
        print(f"  4b. m={m_test:+.1f}: max [Delta^circ(H^1/2) / (m^2 H^1/2)] = {np.max(ratio):.4f} (continuum = 16.0)")
        assert np.max(ratio) < 16.5

    # 4c. Boundary-modified Park Lemma 4.3 for m > 0 with shifted H0 = H + C0 (n_bdry = 0,1,2,3)
    m_pos = 1.0
    th = 2.0 * math.atan(math.exp(-2.0 * (beta_c - m_pos * delta)))
    c_th, s_th = math.cos(th), math.sin(th)
    cot2 = (c_th / s_th)**2
    w_bdry = 2.0 * math.tan(math.pi / 8.0)
    for n_bdry in [0, 1, 2, 3]:
        n_free = 4 - n_bdry if n_bdry > 0 else 4
        Z = rng.normal(size=(80000, n_free))
        Z /= np.max(np.abs(Z), axis=1, keepdims=True)
        X4 = np.zeros((len(Z), 4))
        if n_bdry == 0:
            X4 = Z
            H0v = np.exp(rng.uniform(-4.0, 10.0, size=len(Z)))
            dH_list, w_list = [], []
        else:
            for j in range(n_bdry + 1):
                X4[:, j] = Z[:, 0]
            for j in range(n_bdry + 1, 4):
                X4[:, j] = Z[:, j - n_bdry]
            Hv = X4[:, 0]**2
            C0 = np.exp(rng.uniform(-6.0, 10.0, size=len(Z))) * (rng.random(len(Z)) > 0.1)
            H0v = Hv + C0
            dH_list = [-Hv for _ in range(n_bdry)]
            w_list = [w_bdry for _ in range(n_bdry)]
        for k in range(n_bdry, 4):
            k2 = (k + 1) % 4
            sgn = -1.0 if k == 3 else 1.0
            dH_list.append(cot2 * (X4[:, k]**2 + X4[:, k2]**2 - 2.0 * sgn * X4[:, k] * X4[:, k2] / c_th))
            w_list.append(1.0)
        grad2 = sum(w * (dH**2) for w, dH in zip(w_list, dH_list))
        lapH = sum(w * dH for w, dH in zip(w_list, dH_list))
        lapH0_sq = grad2 + 2.0 * H0v * lapH
        min_r = float(np.min(lapH0_sq / ((m_pos * delta)**2 * (H0v**2 + 1e-30))))
        print(f"  4c. m=+1.0, n_bdry={n_bdry}: min [Delta_mod((H+C0)^2) / (m^2 (H+C0)^2)] = {min_r:+.4f}")
        assert min_r > -40.0

    # 4d. Exact 1D discrete massive exponential F_m^delta on delta*Z^2 (top boundary F in i*R)
    for m_test in [+1.0, 0.0, -1.0]:
        th_t = 2.0 * math.atan(math.exp(-2.0 * (beta_c - m_test * delta)))
        ratio_row = (math.sin(0.5 * th_t) / math.sin(0.25 * math.pi - 0.5 * th_t)) * \
                    (math.sin(0.25 * math.pi + 0.5 * th_t) / math.cos(0.5 * th_t))
        # Verify CIM Lemma 3.5 on CCW half-rhombus (u^- = u_R, v = v_up, u^+ = u_L)
        F_z = 1j
        Fc_minus = np.exp(-1j * math.pi / 8.0) * (-math.sin(0.5 * th_t))  # u_R
        Fc_plus = np.exp(1j * math.pi / 8.0) * (math.sin(0.5 * th_t))     # u_L
        lhs = (math.sin(0.5 * (th_t + 0.25 * math.pi)) / (2.0 * math.sin(0.25 * math.pi))) * F_z * (+delta) \
              + Fc_minus * (0.5 * delta * (-1.0 + 1j)) + Fc_plus * (0.5 * delta * (-1.0 - 1j))
        d_cim = delta / math.sqrt(2.0)
        area_tri = 0.25 * delta**2
        rhs = (math.sin(0.5 * (th_t - 0.25 * math.pi)) / (d_cim * 0.5)) * np.conj(F_z) * area_tri
        cim_err = abs(lhs - rhs)
        exp_diff = abs(ratio_row - math.exp(4.0 * m_test * delta))
        print(f"  4d. 1D massive exp m={m_test:+.1f}: row_ratio={ratio_row:.8f}, exp(+4m*d)={math.exp(4*m_test*delta):.8f}, "
              f"diff={exp_diff:.2e}, CIM_Lem3.5_err={cim_err:.2e}")
        assert exp_diff < 4e-4 and cim_err < 1e-15

    # 4e. Discrete harmonic measure of boundary-hugging barrier K at height eps = delta (refuting #7786 flag on CS12 p.40)
    for N in [30, 60]:
        # Square {0..N}^2, barrier K = {ix in [N//4, 3*N//4], iy = 1} (height 1 lattice step above bottom wall!)
        idx = {}
        for ix in range(1, N):
            for iy in range(1, N):
                if not (iy == 1 and N // 4 <= ix <= 3 * N // 4):
                    idx[(ix, iy)] = len(idx)
        M = len(idx)
        rows, cols, vals = [], [], []
        rhs = np.zeros(M)
        for (ix, iy), i in idx.items():
            rows.append(i); cols.append(i); vals.append(4.0)
            for nx, ny in [(ix + 1, iy), (ix - 1, iy), (ix, iy + 1), (ix, iy - 1)]:
                if (nx, ny) in idx:
                    rows.append(i); cols.append(idx[(nx, ny)]); vals.append(-1.0)
                elif ny == 1 and N // 4 <= nx <= 3 * N // 4:
                    rhs[i] += 1.0
        sol = spsolve(sparse.csc_matrix((vals, (rows, cols)), shape=(M, M)), rhs)
        hm_center = sol[idx[(N // 2, N // 2)]]
        print(f"  4e. Discrete harmonic measure of height-delta barrier K (N={N}): omega(center; K) = {hm_center:.6f} (O(1)!)")
        assert hm_center > 0.14


def suite_5_cranston_mcconnell():
    print("\n=== SUITE 5: Self-contained Cranston-McConnell constant & fjord-domain verification ===")
    # 5a. Verify pointwise inequality on 1/2 <= |w| < 1 and exact constant (10 + 4 ln 2)/pi
    r_grid = np.linspace(0.5, 0.999999, 2000)
    th_grid = np.linspace(0.0, 2.0 * math.pi, 400, endpoint=False)
    RR, TT = np.meshgrid(r_grid, th_grid, indexing='ij')
    W = RR * np.exp(1j * TT)
    val = (1.0 / math.pi) * np.log(1.0 / RR) * (1.0 - RR**2) / (np.abs(1.0 - W)**2 + 1e-30)
    # Exclude exact w=1
    max_val = float(np.max(val))
    c_cm = (10.0 + 4.0 * math.log(2.0)) / math.pi
    print(f"  5a. max_{{1/2<=|w|<1}} [G_D(0,w)*P(w,1)] = {max_val:.6f} (<= 8/pi = {8/math.pi:.6f}), "
          f"exact C_CM = (10+4ln2)/pi = {c_cm:.6f} (<= 5)")
    assert max_val <= 8.0 / math.pi + 1e-6 and c_cm < 4.1

    # 5b. Direct numerical check of E_c[tau_D | B_tau in K] <= C_CM * Area(D) on a narrow-slit square!
    # Take square (0,1)^2 with a long vertical slit x=1/2, y in [0, 0.7] and small target K = {y=0, x in [0, r]}
    N = 40
    delta = 1.0 / N
    idx = {}
    for ix in range(1, N):
        for iy in range(1, N):
            if ix == N // 2 and iy <= int(0.7 * N):
                continue
            idx[(ix, iy)] = len(idx)
    M = len(idx)
    rows, cols, vals = [], [], []
    rhs_h = np.zeros(M)
    for (ix, iy), i in idx.items():
        rows.append(i); cols.append(i); vals.append(4.0)
        for nx, ny in [(ix + 1, iy), (ix - 1, iy), (ix, iy + 1), (ix, iy - 1)]:
            if (nx, ny) in idx:
                rows.append(i); cols.append(idx[(nx, ny)]); vals.append(-1.0)
            elif ny == 0 and nx <= 3:  # tiny boundary arc K of size 3*delta on bottom-left!
                rhs_h[i] += 1.0
    L = sparse.csc_matrix((vals, (rows, cols)), shape=(M, M))
    h = spsolve(L, rhs_h)  # harmonic measure omega_D(z; K)
    # Solve -(1/2) Delta u = h  <=>  L u = 2 * delta^2 * h! Then E_z^h[tau_D] = u(z) / h(z)!
    u = spsolve(L, 2.0 * (delta**2) * h)
    c_pt = (3 * N // 4, N // 4)  # on the OTHER side of the slit from K!
    e_tau_cond = u[idx[c_pt]] / h[idx[c_pt]]
    area_D = M * delta**2
    print(f"  5b. Slit-square conditioned lifetime (across slit to tiny arc K, omega={h[idx[c_pt]]:.3e}): "
          f"E_c^h[tau_D]={e_tau_cond:.5f} <= {c_cm * area_D:.5f} (C_CM * Area)")
    assert e_tau_cond <= c_cm * area_D


def suite_6_hooked_slit_convergence():
    print("\n=== SUITE 6: Direct discrete-to-continuum convergence on hooked-slit Dobrushin squares ===")
    # Solve the exact discrete massive s-holomorphic BVP on a non-trivial hooked (L-shaped) slit square:
    # Slit goes straight up at x = 1/2 from y = 0 to y = 1/3, then turns RIGHT to x = 2/3 at y = 1/3!
    # Refine N = 12, 24, 36 (all divisible by 12 so hooked slit geometry is EXACT at every N!)
    def solve_hooked(N, m):
        delta = 1.0 / N
        th = 2.0 * math.atan(math.exp(-2.0 * (beta_c - m * delta)))
        comp_bound = 1.0 + 4.0 * math.cos(th)**2 / (math.sin(th)**4)
        half = N // 2
        y_turn = N // 3
        x_end = (2 * N) // 3

        # Active dual faces: {0..N}^2 minus the dual slit faces:
        # Vertical leg: fx = half, fy in 0..y_turn-1 (bottom face (half,0) up to (half, y_turn-1))
        # Horizontal leg: fy = y_turn, fx in half..x_end-1!
        # Wait: so the tip dual face is a_g* = (x_end, y_turn) entered from the left across vertical edge ('V', x_end, y_turn)!
        slit_faces = set()
        for fy in range(0, y_turn):
            slit_faces.add((half, fy))
        for fx in range(half, x_end):
            slit_faces.add((fx, y_turn))
        active_faces = {(fx, fy) for fx in range(0, N + 1) for fy in range(0, N + 1) if (fx, fy) not in slit_faces}

        # Marked boundary edges:
        # Pole a_g: ('V', x_end, y_turn) (separates cut face (x_end-1, y_turn) on left from active face (x_end, y_turn) on right!)
        # Normalization b: ('H', half, N+1) (top boundary edge above face (half, N))
        edges = []
        edge_idx = {}
        for ix in range(0, N + 1):
            for iy in range(0, N + 2):
                f_dn = (ix, iy - 1) in active_faces
                f_up = (ix, iy) in active_faces
                if f_dn or f_up:
                    edge_idx[('H', ix, iy)] = len(edges)
                    edges.append(('H', ix, iy, not (f_dn and f_up), f_dn, f_up))
        for ix in range(0, N + 2):
            for iy in range(0, N + 1):
                f_L = (ix - 1, iy) in active_faces
                f_R = (ix, iy) in active_faces
                if f_L or f_R:
                    edge_idx[('V', ix, iy)] = len(edges)
                    edges.append(('V', ix, iy, not (f_L and f_R), f_L, f_R))

        def hat_eta(u, v, zc):
            dv = complex(v[0] + 0.5 - u[0], v[1] + 0.5 - u[1])
            dz = complex(v[0] + 0.5 - zc[0], v[1] + 0.5 - zc[1])
            arg_vu = math.atan2(dv.imag, dv.real)
            arg_vz = math.atan2(dz.imag, dz.real)
            diff = (arg_vu - arg_vz + math.pi) % (2.0 * math.pi) - math.pi
            sgn = 1.0 if diff > 0.0 else -1.0
            return np.exp(1j * math.pi / 4.0) * np.exp(-0.5j * (arg_vu + sgn * (th - math.pi / 4.0)))

        nE = len(edges)
        rows, cols, vals = [], [], []
        rhs = np.zeros(2 * nE)
        eq = 0

        for (fx, fy) in sorted(active_faces):
            v = (fx, fy)
            corners = [
                ((fx, fy),         ('H', fx, fy),     (fx + 0.5, fy),     ('V', fx, fy),     (fx, fy + 0.5)),
                ((fx + 1, fy),     ('H', fx, fy),     (fx + 0.5, fy),     ('V', fx + 1, fy), (fx + 1, fy + 0.5)),
                ((fx + 1, fy + 1), ('H', fx, fy + 1), (fx + 0.5, fy + 1), ('V', fx + 1, fy), (fx + 1, fy + 0.5)),
                ((fx, fy + 1),     ('H', fx, fy + 1), (fx + 0.5, fy + 1), ('V', fx, fy),     (fx, fy + 0.5)),
            ]
            for (u, e1k, z1, e2k, z2) in corners:
                i1, i2 = edge_idx[e1k], edge_idx[e2k]
                h1 = np.conj(hat_eta(u, v, z1))
                h2 = np.conj(hat_eta(u, v, z2))
                rows.extend([eq, eq, eq, eq])
                cols.extend([2 * i1, 2 * i1 + 1, 2 * i2, 2 * i2 + 1])
                vals.extend([h1.real, -h1.imag, -h2.real, h2.imag])
                eq += 1

        bdry_primal = set()
        for idx_e, (etype, ix, iy, is_bdry, f1, f2) in enumerate(edges):
            if not is_bdry:
                continue
            if etype == 'H':
                bdry_primal.add((ix, iy)); bdry_primal.add((ix + 1, iy))
            else:
                bdry_primal.add((ix, iy)); bdry_primal.add((ix, iy + 1))
            if etype == 'V' and ix == x_end and iy == y_turn:
                continue  # POLE a_g!
            if etype == 'H' and ix == half and iy == N + 1:
                rows.append(eq); cols.append(2 * idx_e); vals.append(1.0); rhs[eq] = 0.0; eq += 1
                rows.append(eq); cols.append(2 * idx_e + 1); vals.append(1.0); rhs[eq] = 1.0; eq += 1
                continue
            tau = (1.0 + 0j if f2 else -1.0 + 0j) if etype == 'H' else (1j if f1 else -1j)
            sq_tau = np.sqrt(tau)
            rows.extend([eq, eq])
            cols.extend([2 * idx_e, 2 * idx_e + 1])
            vals.extend([sq_tau.imag, sq_tau.real])
            eq += 1

        assert eq == 2 * nE
        sol = spsolve(sparse.csc_matrix((vals, (rows, cols)), shape=(2 * nE, 2 * nE)), rhs)
        F_val = sol[0::2] + 1j * sol[1::2]

        # Integrate H^circ, H^bull
        u2v, v2u, Xc = {}, {}, {}
        for (fx, fy) in active_faces:
            v = (fx, fy)
            v2u[v] = []
            for (u, ek, zc) in [
                ((fx, fy), ('H', fx, fy), (fx + 0.5, fy)),
                ((fx + 1, fy), ('H', fx, fy), (fx + 0.5, fy)),
                ((fx + 1, fy + 1), ('H', fx, fy + 1), (fx + 0.5, fy + 1)),
                ((fx, fy + 1), ('H', fx, fy + 1), (fx + 0.5, fy + 1)),
            ]:
                Xc[(u, v)] = float(np.real(F_val[edge_idx[ek]] * np.conj(hat_eta(u, v, zc))))
                v2u[v].append(u)
                u2v.setdefault(u, []).append(v)

        Hc, Hb = {(0, 0): 0.0}, {}
        q = deque([('u', (0, 0))])
        inc_err = 0.0
        while q:
            k, nd = q.popleft()
            if k == 'u':
                for v in u2v.get(nd, []):
                    val = Hc[nd] + delta * Xc[(nd, v)]**2
                    if v not in Hb:
                        Hb[v] = val
                        q.append(('v', v))
                    else:
                        inc_err = max(inc_err, abs(Hb[v] - val))
            else:
                for u in v2u[nd]:
                    val = Hb[nd] - delta * Xc[(u, nd)]**2
                    if u not in Hc:
                        Hc[u] = val
                        q.append(('u', u))
                    else:
                        inc_err = max(inc_err, abs(Hc[u] - val))

        max_bdry = max(abs(Hc[u]) for u in bdry_primal)
        min_Hc = min(Hc.values())
        int_u = [u for u in Hc if u not in bdry_primal]
        max_comp = max(Hb[v] / Hc[u] for u in int_u if Hc[u] > 1e-12 for v in u2v[u])

        # Check discrete Laplacians on ALL interior primal / dual vertices
        max_lap_circ = -1e9
        max_lap_Hhalf_ratio = -1e9
        for (ix, iy) in int_u:
            hu = Hc[(ix, iy)]
            lap = (Hc[(ix + 1, iy)] + Hc[(ix - 1, iy)] + Hc[(ix, iy + 1)] + Hc[(ix, iy - 1)] - 4.0 * hu) / delta**2
            max_lap_circ = max(max_lap_circ, lap)
            if m < 0 and hu > 1e-12:
                lap_half = (math.sqrt(max(0.0, Hc[(ix + 1, iy)])) + math.sqrt(max(0.0, Hc[(ix - 1, iy)]))
                            + math.sqrt(max(0.0, Hc[(ix, iy + 1)])) + math.sqrt(max(0.0, Hc[(ix, iy - 1)]))
                            - 4.0 * math.sqrt(hu)) / delta**2
                max_lap_Hhalf_ratio = max(max_lap_Hhalf_ratio, lap_half / (m**2 * math.sqrt(hu)))

        min_lap_bull = 1e9
        for (fx, fy) in active_faces:
            if all((fx + dx, fy + dy) in active_faces for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]):
                hv = Hb[(fx, fy)]
                lapb = (Hb[(fx + 1, fy)] + Hb[(fx - 1, fy)] + Hb[(fx, fy + 1)] + Hb[(fx, fy - 1)] - 4.0 * hv) / delta**2
                min_lap_bull = min(min_lap_bull, lapb)

        # Sample at fixed bulk points p1 = (1/4, 3/4), p2 = (3/4, 3/4) and check discrete PDE residual at p1!
        ix1, iy1 = N // 4, (3 * N) // 4
        ix2, iy2 = (3 * N) // 4, (3 * N) // 4
        # Notice: F_val on edges has CIM normalization, while H = delta * X^2 = (1/2) Im int F^2 dz!
        # Let's check exact PDE dbar F + 2im Fbar = 0 and Delta H + 4m |F|^2 = 0 (CIM normalization!)
        F_p1 = F_val[edge_idx[('H', ix1, iy1)]]
        F_p2 = F_val[edge_idx[('H', ix2, iy2)]]
        H_p1 = Hc[(ix1, iy1)]
        H_p2 = Hc[(ix2, iy2)]
        # Central-difference dbar F at ('H', ix1, iy1):
        dFx = (F_val[edge_idx[('H', ix1 + 1, iy1)]] - F_val[edge_idx[('H', ix1 - 1, iy1)]]) / (2.0 * delta)
        dFy = (F_val[edge_idx[('H', ix1, iy1 + 1)]] - F_val[edge_idx[('H', ix1, iy1 - 1)]]) / (2.0 * delta)
        dbar_res = abs(0.5 * (dFx + 1j * dFy) + 2j * m * np.conj(F_p1)) / (abs(F_p1) + 1e-12)
        lapH_p1 = (Hc[(ix1 + 1, iy1)] + Hc[(ix1 - 1, iy1)] + Hc[(ix1, iy1 + 1)] + Hc[(ix1, iy1 - 1)] - 4.0 * H_p1) / delta**2
        # Exact scaling on square grid with H(v)-H(u) = delta * X(u,v)^2 (where delta = sqrt(2)*delta_CIM):
        # H(u1)-H(u0) = (1/sqrt(2)) Im(F^2 (u1-u0)), so h = (1/sqrt(2)) Im int F^2 dz => Delta h = -4*sqrt(2)*m*|F|^2
        # (equivalently Delta h = -8*m*|grad h|, independent of scalar normalization of H!).
        c_lap = 4.0 * math.sqrt(2.0)
        lapH_res = abs(lapH_p1 + c_lap * m * abs(F_p1)**2) / (c_lap * abs(m) * abs(F_p1)**2 + 1e-12)

        assert inc_err < 1e-12 and max_bdry < 1e-12 and min_Hc > -1e-12
        assert max_comp <= comp_bound + 1e-8
        if m > 0:
            assert max_lap_circ <= 1e-9
        else:
            assert min_lap_bull >= -1e-9
            assert max_lap_Hhalf_ratio < 16.5
        return F_p1, F_p2, H_p1, H_p2, max_comp, comp_bound, dbar_res, lapH_res, max_lap_Hhalf_ratio

    for m_val in [+0.8, -0.8]:
        print(f"  [Hooked-slit Dobrushin square, m = {m_val:+.1f}]")
        res_list = []
        for N in [12, 24, 36]:
            out = solve_hooked(N, m_val)
            res_list.append(out)
            F1, F2, H1, H2, mc, cb, dr, lr, lh = out
            extra = f", max Delta(H^1/2)/(m^2 H^1/2)={lh:.2f}" if m_val < 0 else ""
            print(f"    N={N:2d}: F(1/4,3/4)={F1.real:+.5f}{F1.imag:+.5f}i, H={H1:.5f}, "
                  f"max(Hb/Hc)={mc:.3f}<={cb:.2f}, dbar_res={dr:.2e}, lapH_res={lr:.2e}{extra}")
        # Verify Cauchy convergence and decaying PDE residuals as N increases 12 -> 24 -> 36
        diff_12_24 = abs(res_list[1][0] - res_list[0][0]) + abs(res_list[1][1] - res_list[0][1])
        diff_24_36 = abs(res_list[2][0] - res_list[1][0]) + abs(res_list[2][1] - res_list[1][1])
        print(f"    Cauchy convergence |F_24 - F_12|={diff_12_24:.4e} -> |F_36 - F_24|={diff_24_36:.4e}")
        assert diff_24_36 < 0.6 * diff_12_24
        assert res_list[2][6] < res_list[0][6] and res_list[2][7] < res_list[0][7]


if __name__ == "__main__":
    suite_1_target1_ito_and_exponents()
    suite_2_target1_reciprocity()
    suite_3_exact_ising_enumeration()
    suite_4_local_discrete_inequalities()
    suite_5_cranston_mcconnell()
    suite_6_hooked_slit_convergence()
    print(f"\nALL 6 VERIFICATION SUITES PASSED in {time.time() - t_start:.2f}s.")
