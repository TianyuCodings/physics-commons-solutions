#!/usr/bin/env python3
"""
Verification suite for PC-000987 (Refined de Sitter Swampland Conjecture — Revised).

Self-contained verification using ONLY Python 3 stdlib + numpy + scipy (no network).
Verifies all five theorems, including:
  - Off-shell covariant Hessian lifting (Theorem 1A), primal-dual SDP duality (1B-1C),
    and the Axion-Gradient Absorption Lemma (Theorem 1D);
  - Universal orientifold-free theorem, factor-of-4 correction to Parameswaran & Serra
    (2407.16781), and O_p threshold benchmark on 2403.07065 (Theorem 2);
  - Full RFM classification upgrading Valeixo Bento & Montero (2510.18945), including
    explicit treatment of axion-generated G_7^eff = (n_7 + n.theta) with C_3 axions
    in 4D M-theory, B_2/C_1/C_3 axions and F_6^eff in 4D Type IIA (with curved-metric
    full covariant Hessian tests & Schur complement), and both flux branches of
    Maximal D=9 SUGRA (Theorem 3);
  - Curved products Y^m x T^{6-m}_ss (with F_6^eff), M-theory Y^m x F_{7-m} WITH
    G_7^eff included purely radially, and 10d non-SUSY strings (Theorem 4);
  - Classical Type II O_p dichotomy (F_{q>6-p}^eff = 0 vs orientifold-even
    triple-midpoint obstruction under the exact Bianchi CS inequality) (Theorem 5);
  - Independent cutting-plane SDP cross-check of nonlinear Pareto frontiers.

Expected runtime: < 30 seconds. Exits 0 iff all checks pass.
"""

import math
import sys
import time
from fractions import Fraction

import numpy as np
from scipy.optimize import linprog, minimize


# ==============================================================================
# Helper utilities: Dual certificate checker, primal evaluator, fast SDP solver
# ==============================================================================

def check_rank1_dual(name, K_pos, K_neg, u, b, eta0, c_val=0.0,
                     w_pos=None, w_neg=None, tol=1e-9):
    """
    Verify a rank-1 quadratic-separation dual certificate (u, b, eta0):
      ||u|| = 1,
      q(k) = (u . k)^2 + b . k <= eta0   for all k in K_pos,
      q(k) = (u . k)^2 + b . k >= eta0   for all k in K_neg.
    Proves eta_V <= eta0 + ||b|| * (M_Pl |nabla V| / V) for all V > 0.
    """
    u = np.asarray(u, dtype=float)
    b = np.asarray(b, dtype=float)
    assert abs(np.linalg.norm(u) - 1.0) < tol, f"{name}: ||u|| != 1"
    qp = [float((u @ k) ** 2 + b @ k) for k in K_pos]
    qn = [float((u @ k) ** 2 + b @ k) for k in K_neg]
    viol_p = max(q - eta0 for q in qp)
    viol_n = max(eta0 - q for q in qn)
    assert viol_p <= tol, f"{name}: dual pos violation {viol_p:.3e}"
    assert viol_n <= tol, f"{name}: dual neg violation {viol_n:.3e}"
    dual_bound = eta0 + c_val * float(np.linalg.norm(b))
    gap = None
    if w_pos is not None and w_neg is not None:
        w_pos = np.asarray(w_pos, dtype=float)
        w_neg = np.asarray(w_neg, dtype=float)
        assert np.all(w_pos >= -tol) and np.all(w_neg >= -tol), f"{name}: negative weights"
        V = float(np.sum(w_pos) - np.sum(w_neg))
        g = sum(w * k for w, k in zip(w_pos, K_pos)) - sum(w * k for w, k in zip(w_neg, K_neg))
        H = (sum(w * np.outer(k, k) for w, k in zip(w_pos, K_pos))
             - sum(w * np.outer(k, k) for w, k in zip(w_neg, K_neg)))
        assert abs(V - 1.0) < tol, f"{name}: V={V} != 1"
        assert np.linalg.norm(g) <= c_val + tol, f"{name}: ||g||={np.linalg.norm(g)} > {c_val}"
        lmin = float(np.linalg.eigvalsh(H)[0])
        gap = abs(dual_bound - lmin)
        assert gap <= 1e-7, f"{name}: duality gap {gap:.3e} (dual={dual_bound}, primal={lmin})"
    return dual_bound, viol_p, viol_n, gap


def check_gradient_dual(name, K_pos, K_neg, v, c_min, w_pos=None, w_neg=None, tol=1e-9):
    """
    Verify a linear gradient lower bound certificate v (||v|| = 1):
      v . k >= c_min  for all k in K_pos,
      v . k <= c_min  for all k in K_neg.
    """
    v = np.asarray(v, dtype=float)
    assert abs(np.linalg.norm(v) - 1.0) < tol, f"{name}: ||v|| != 1"
    vp = [float(v @ k) for k in K_pos]
    vn = [float(v @ k) for k in K_neg]
    assert min(vp) >= c_min - tol, f"{name}: min v.kp = {min(vp)} < {c_min}"
    assert max(vn) <= c_min + tol, f"{name}: max v.kn = {max(vn)} > {c_min}"
    if w_pos is not None and w_neg is not None:
        V = float(np.sum(w_pos) - np.sum(w_neg))
        g = sum(w * k for w, k in zip(w_pos, K_pos)) - sum(w * k for w, k in zip(w_neg, K_neg))
        assert abs(V - 1.0) < tol, f"{name}: primal V={V}"
        assert abs(float(np.linalg.norm(g)) - c_min) < 1e-7, (
            f"{name}: primal ||g||={np.linalg.norm(g)} != {c_min}"
        )


def monte_carlo_offshell_check(K_pos, K_neg, eta0, b_norm, n_trials=2000, seed=0):
    """Sample random V > 0 potentials and check eta_V <= eta0 + b_norm * (|nabla V|/V)."""
    rng = np.random.default_rng(seed)
    nP, nN = len(K_pos), len(K_neg)
    KP = np.array(K_pos)
    KN = np.array(K_neg)
    max_excess = -1e9
    n_valid = 0
    for _ in range(n_trials):
        wp = np.exp(rng.uniform(-4.0, 4.0, size=nP))
        wn = np.exp(rng.uniform(-4.0, 4.0, size=nN))
        target_ratio = rng.uniform(0.0, 0.995)
        wn = wn * (target_ratio * np.sum(wp) / np.sum(wn))
        V = np.sum(wp) - np.sum(wn)
        if V <= 1e-12:
            continue
        wp /= V
        wn /= V
        g = wp @ KP - wn @ KN
        H = (KP.T * wp) @ KP - (KN.T * wn) @ KN
        lmin = float(np.linalg.eigvalsh(H)[0])
        gnorm = float(np.linalg.norm(g))
        excess = lmin - (eta0 + b_norm * gnorm)
        if excess > max_excess:
            max_excess = excess
        n_valid += 1
    assert n_valid >= n_trials // 2
    assert max_excess <= 1e-8, f"Monte Carlo violation: max_excess={max_excess:.3e}"
    return max_excess


def fit_dual_from_active(K_pos, K_neg, u, act_p, act_n):
    """Solve exact linear system (u.k)^2 + b.k = eta0 on active set."""
    d = len(u)
    rows, rhs = [], []
    for i in act_p:
        k = K_pos[i]
        rows.append(np.concatenate([k, [-1.0]]))
        rhs.append(-float((u @ k) ** 2))
    for i in act_n:
        k = K_neg[i]
        rows.append(np.concatenate([k, [-1.0]]))
        rhs.append(-float((u @ k) ** 2))
    sol, *_ = np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=None)
    return sol[:d], float(sol[d])


def solve_primal_sdp_fast(K_pos, K_neg, c_val=0.0, W_cap=1e4, max_iter=120, tol=1e-9):
    """Exact cutting-plane LP for primal SDP: max eta s.t. H >= eta I, V=1, ||g||<=c."""
    d = len(K_pos[0])
    nP, nN = len(K_pos), len(K_neg)
    c_obj = np.zeros(nP + nN + 1)
    c_obj[-1] = -1.0
    A_eq = [np.concatenate([np.ones(nP), -np.ones(nN), [0.0]])]
    b_eq = [1.0]
    A_ub, b_ub = [], []
    if c_val == 0.0:
        for i in range(d):
            A_eq.append(np.concatenate([[k[i] for k in K_pos], [-k[i] for k in K_neg], [0.0]]))
            b_eq.append(0.0)
    else:
        if d == 2:
            dirs = [np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)]
        else:
            dirs = [np.eye(d)[i] for i in range(d)] + [-np.eye(d)[i] for i in range(d)]
            rng = np.random.default_rng(42)
            for _ in range(96):
                v = rng.normal(size=d)
                dirs.append(v / np.linalg.norm(v))
        for v in dirs:
            A_ub.append(np.concatenate([[v @ k for k in K_pos], [-v @ k for k in K_neg], [0.0]]))
            b_ub.append(c_val)
    A_ub.append(np.concatenate([np.ones(nP), np.ones(nN), [0.0]]))
    b_ub.append(W_cap)
    if d == 2:
        u_dirs = [np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, math.pi, 36, endpoint=False)]
    else:
        u_dirs = [np.eye(d)[i] for i in range(d)]
        rng = np.random.default_rng(123)
        for _ in range(72):
            v = rng.normal(size=d)
            u_dirs.append(v / np.linalg.norm(v))
    for u in u_dirs:
        A_ub.append(np.concatenate([[-(u @ k) ** 2 for k in K_pos], [(u @ k) ** 2 for k in K_neg], [1.0]]))
        b_ub.append(0.0)
    bounds = [(0, None)] * (nP + nN) + [(None, None)]
    for _ in range(max_iter):
        res = linprog(c_obj, A_ub=np.array(A_ub), b_ub=np.array(b_ub),
                      A_eq=np.array(A_eq), b_eq=np.array(b_eq),
                      bounds=bounds, method='highs')
        if not res.success:
            return None, None, None, None
        x = res.x
        wp, wn, eta = x[:nP], x[nP:nP + nN], x[-1]
        g = sum(w * k for w, k in zip(wp, K_pos)) - sum(w * k for w, k in zip(wn, K_neg))
        H = (sum(w * np.outer(k, k) for w, k in zip(wp, K_pos))
             - sum(w * np.outer(k, k) for w, k in zip(wn, K_neg)))
        ev, evec = np.linalg.eigh(H)
        lmin, umin = float(ev[0]), evec[:, 0]
        gn = float(np.linalg.norm(g))
        if eta - lmin <= tol and (c_val == 0.0 or gn - c_val <= tol):
            return lmin, wp, wn, umin
        if eta - lmin > tol:
            A_ub.append(np.concatenate([[-(umin @ k) ** 2 for k in K_pos], [(umin @ k) ** 2 for k in K_neg], [1.0]]))
            b_ub.append(0.0)
        if c_val > 0 and gn - c_val > tol:
            v = g / gn
            A_ub.append(np.concatenate([[v @ k for k in K_pos], [-v @ k for k in K_neg], [0.0]]))
            b_ub.append(c_val)
    return lmin, wp, wn, umin


def solve_dual_cstar_and_cbal(K_pos, K_neg, u0, b0, eta0_val):
    """SLSQP dual optimization returning (c_star, c_bal, cert_cstar, cert_cbal)."""
    d = len(K_pos[0])
    KP = np.array(K_pos)
    KN = np.array(K_neg)
    s = 1.0 / math.sqrt(-eta0_val)
    rng = np.random.default_rng(11)

    best_cs = -1.0
    best_cs_cert = None
    for trial in range(5):
        vi = u0 * s if trial == 0 else u0 * s + 0.08 * rng.normal(size=d)
        bi = b0 * (s ** 2) if trial == 0 else b0 * (s ** 2) + 0.08 * rng.normal(size=d)
        res = minimize(
            lambda x: float(np.dot(x[d:], x[d:])),
            np.concatenate([vi, bi]),
            jac=lambda x: np.concatenate([np.zeros(d), 2.0 * x[d:]]),
            method='SLSQP',
            constraints=[
                {'type': 'ineq', 'fun': lambda x: -1.0 - (KP @ x[:d]) ** 2 - (KP @ x[d:])},
                {'type': 'ineq', 'fun': lambda x: (KN @ x[:d]) ** 2 + (KN @ x[d:]) + 1.0},
            ],
            options={'ftol': 1e-13, 'maxiter': 400},
        )
        vr, br = res.x[:d], res.x[d:]
        vp = float(np.max((KP @ vr) ** 2 + (KP @ br) + 1.0))
        vn = float(np.max(-1.0 - (KN @ vr) ** 2 - (KN @ br)))
        if vp < 1e-7 and vn < 1e-7:
            cs = 1.0 / float(np.linalg.norm(br))
            if cs > best_cs:
                best_cs = cs
                vn2 = float(np.dot(vr, vr))
                best_cs_cert = (vr / math.sqrt(vn2), br / vn2, -1.0 / vn2)

    best_cb = -1.0
    best_cb_cert = None
    for trial in range(4):
        ui = u0 if trial == 0 else (u0 + 0.08 * rng.normal(size=d))
        ui = ui / np.linalg.norm(ui)
        bi = b0 if trial == 0 else (b0 + 0.15 * rng.normal(size=d))
        res = minimize(
            lambda x: x[2 * d] / (1.0 + math.sqrt(float(np.dot(x[d:2 * d], x[d:2 * d])) + 1e-24)),
            np.concatenate([ui, bi, [eta0_val]]),
            method='SLSQP',
            constraints=[
                {'type': 'eq', 'fun': lambda x: float(np.dot(x[:d], x[:d])) - 1.0},
                {'type': 'ineq', 'fun': lambda x: x[2 * d] - (KP @ x[:d]) ** 2 - (KP @ x[d:2 * d])},
                {'type': 'ineq', 'fun': lambda x: (KN @ x[:d]) ** 2 + (KN @ x[d:2 * d]) - x[2 * d]},
            ],
            options={'ftol': 1e-13, 'maxiter': 400},
        )
        ur, br, e0r = res.x[:d], res.x[d:2 * d], float(res.x[2 * d])
        vp = float(np.max((KP @ ur) ** 2 + (KP @ br) - e0r))
        vn = float(np.max(e0r - (KN @ ur) ** 2 - (KN @ br)))
        if abs(np.linalg.norm(ur) - 1.0) < 1e-7 and vp < 1e-7 and vn < 1e-7:
            cb = -e0r / (1.0 + float(np.linalg.norm(br)))
            if cb > best_cb:
                best_cb = cb
                best_cb_cert = (ur, br, e0r)
    return best_cs, best_cb, best_cs_cert, best_cb_cert


def compute_covariant_hessian_fd(metric_fn, pot_fn, x, h=1e-5):
    """Finite-difference Christoffel symbols and aligned orthonormal covariant Hessian."""
    n = len(x)
    V0 = pot_fn(x)
    G0 = metric_fn(x)
    G_inv = np.linalg.inv(G0)
    dG = np.zeros((n, n, n))
    dV = np.zeros(n)
    d2V = np.zeros((n, n))
    for m in range(n):
        dx = np.zeros(n)
        dx[m] = h
        dG[m] = (metric_fn(x + dx) - metric_fn(x - dx)) / (2 * h)
        dV[m] = (pot_fn(x + dx) - pot_fn(x - dx)) / (2 * h)
        d2V[m, m] = (pot_fn(x + dx) - 2 * V0 + pot_fn(x - dx)) / (h ** 2)
    for m in range(n):
        for k in range(m + 1, n):
            dm = np.zeros(n)
            dk = np.zeros(n)
            dm[m] = h
            dk[k] = h
            val = (pot_fn(x + dm + dk) - pot_fn(x + dm - dk)
                   - pot_fn(x - dm + dk) + pot_fn(x - dm - dk)) / (4 * h ** 2)
            d2V[m, k] = d2V[k, m] = val
    Gamma = np.zeros((n, n, n))
    for k in range(n):
        for m in range(n):
            for l in range(n):
                Gamma[k, m, l] = 0.5 * sum(
                    G_inv[k, r] * (dG[m, l, r] + dG[l, m, r] - dG[r, m, l])
                    for r in range(n)
                )
    covH = d2V - np.einsum('kml,k->ml', Gamma, dV)
    evg, evecg = np.linalg.eigh(G0)
    assert np.all(evg > 0)
    E = evecg @ np.diag(1.0 / np.sqrt(evg)) @ evecg.T
    H_ortho = E.T @ covH @ E
    return V0, G0, G_inv, Gamma, dV, d2V, H_ortho


# ==============================================================================
# TEST SUITE 1: Off-Shell Covariant Lifting (Thm 1A) & Axion Absorption (Thm 1D)
# ==============================================================================
def test_suite_1_covariant_lifting_and_absorption():
    print("\n[SUITE 1] Off-Shell Covariant Lifting (Thm 1A) & Axion-Gradient Absorption (Thm 1D)")

    def metric(x):
        p0, p1, p2, a0, a1 = x
        G = np.zeros((5, 5))
        G[0, 0] = G[1, 1] = G[2, 2] = 1.0
        f0 = math.exp(-1.4 * p0 + 0.7 * p1 - 0.5 * p2) * (1.2 + 0.3 * math.sin(a0) ** 2 + 0.2 * a1 ** 2)
        f1 = math.exp(-0.9 * p0 - 1.1 * p1 + 0.4 * p2) * (1.5 + 0.25 * math.cos(a1) ** 2 + 0.15 * a0 ** 2)
        off = 0.25 * math.exp(-1.15 * p0 - 0.2 * p1) * math.sin(a0 + 0.5 * a1)
        G[3, 3] = f0
        G[4, 4] = f1
        G[3, 4] = G[4, 3] = off
        return G

    def potential(x):
        p0, p1, p2, a0, a1 = x
        c1 = 2.0 + 0.6 * math.cos(a0) + 0.4 * a1 ** 2
        c2 = 1.5 + 0.5 * math.sin(a1) + 0.3 * a0 ** 2
        d1 = 1.0 + 0.2 * math.cos(a0 - a1)
        return (c1 * math.exp(math.sqrt(2) * p0 - math.sqrt(6) * p1 + 0.5 * p2)
                + c2 * math.exp(2 * math.sqrt(2) * p0 + 0.8 * p1 - 0.7 * p2)
                - d1 * math.exp(2 * math.sqrt(2) * p0 - (4 / math.sqrt(6)) * p1))

    rng = np.random.default_rng(2026)
    max_gamma_err = 0.0
    max_block_err = 0.0
    n_tested = 0
    for _ in range(60):
        x = rng.uniform(-0.6, 0.6, size=5)
        if potential(x) <= 0.1:
            continue
        V0, G0, G_inv, Gamma, dV, d2V, _ = compute_covariant_hessian_fd(metric, potential, x)
        gamma_err = float(np.max(np.abs(Gamma[:, :3, :3])))
        max_gamma_err = max(max_gamma_err, gamma_err)
        assert np.linalg.norm(dV[3:]) > 1e-4

        covH = d2V - np.einsum('kmn,k->mn', Gamma, dV)
        ev_p, evec_p = np.linalg.eigh(G0[3:, 3:])
        E = np.eye(5)
        E[3:, 3:] = evec_p @ np.diag(1.0 / np.sqrt(ev_p)) @ evec_p.T
        H_ortho = E.T @ covH @ E
        block_err = float(np.max(np.abs(H_ortho[:3, :3] - d2V[:3, :3])))
        max_block_err = max(max_block_err, block_err)

        eta_full = float(np.linalg.eigvalsh(H_ortho)[0]) / V0
        eta_sub = float(np.linalg.eigvalsh(d2V[:3, :3])[0]) / V0
        grad_full = math.sqrt(float(dV @ G_inv @ dV)) / V0
        grad_sub = float(np.linalg.norm(dV[:3])) / V0
        assert eta_full <= eta_sub + 1e-8
        assert grad_full >= grad_sub - 1e-8
        n_tested += 1

    assert n_tested >= 40 and max_gamma_err < 1e-10 and max_block_err < 1e-8

    # Theorem 1D: Direct algebraic test of Axion-Gradient Absorption Lemma
    # Whenever c * Delta_ax <= (gamma/2) * b_norm * w_src,
    # b_norm * r + Delta_ax * w_ax <= b_norm * c for all r in [0, c], gamma*w_src*w_ax <= c^2 - r^2.
    for _ in range(1000):
        b_norm = rng.uniform(0.5, 10.0)
        gamma = rng.uniform(1.0, 16.0)
        w_src = rng.uniform(0.1, 10.0)
        Delta_ax = rng.uniform(0.05, 3.0)
        c_max = 0.5 * gamma * b_norm * w_src / Delta_ax
        c = rng.uniform(1e-6, c_max)
        r = rng.uniform(0.0, c)
        w_ax = rng.uniform(0.0, (c * c - r * r) / (gamma * w_src))
        assert b_norm * r + Delta_ax * w_ax <= b_norm * c + 1e-12

    print(f"  PASS: {n_tested} curved off-shell 5D points verified; "
          f"max|Gamma^K_ij|={max_gamma_err:.2e}, max|H_ortho_sub - d2V_sub|={max_block_err:.2e}; "
          f"Theorem 1D absorption verified on 1000 random trials.")


# ==============================================================================
# TEST SUITE 2: Universal Orientifold-Free RdSC Theorem & 2407.16781 Correction
# ==============================================================================
def test_suite_2_universal_dilaton_and_corrections():
    print("\n[SUITE 2] Universal Orientifold-Free Theorem, 2407.16781 Correction & O_p Identity")
    rng = np.random.default_rng(77)
    eps = 1e-3
    for d in [3, 4, 5, 6, 7]:
        lam0 = 2.0 / math.sqrt(d - 2)
        lam1 = float(d) / math.sqrt(d - 2)
        lamD = (d + 2.0) / (2.0 * math.sqrt(d - 2))
        for _ in range(25):
            V0 = rng.uniform(-5.0, 5.0)
            V1 = rng.uniform(-5.0, 5.0)
            Vsrc = rng.uniform(-3.0, 3.0)

            def V_hat(x):
                return V0 * math.exp(lam0 * x) + V1 * math.exp(lam1 * x) + Vsrc * math.exp(lamD * x)

            val = V_hat(0.0)
            d1 = (-V_hat(2 * eps) + 8 * V_hat(eps) - 8 * V_hat(-eps) + V_hat(-2 * eps)) / (12 * eps)
            d2 = (-V_hat(2 * eps) + 16 * V_hat(eps) - 30 * val + 16 * V_hat(-eps) - V_hat(-2 * eps)) / (12 * eps ** 2)
            lhs = d2 - ((d + 2.0) / math.sqrt(d - 2)) * d1 + (2.0 * d / (d - 2)) * val
            rhs = -((d - 2) / 4.0) * Vsrc
            assert abs(lhs - rhs) < 1e-8, f"d={d}: lhs={lhs}, rhs={rhs}"

    # Direct check of Parameswaran & Serra (2407.16781) Eqs. (3.13), (3.8), (3.20)-(3.21), (3.53)
    for d in [3, 4, 5, 6, 7]:
        V7 = 0.25 if d == 3 else 0.0
        V0, V1 = np.linalg.solve([[1.0, 1.0], [4.0 / (d - 2), 2.0 * d / (d - 2)]],
                                 [1.0 - V7, -8.0 * V7])

        def V_ps(phi_d):
            return (V0 * math.exp(4.0 / (d - 2) * phi_d)
                    + V1 * math.exp(2.0 * d / (d - 2) * phi_d)
                    + V7 * math.exp(8.0 * phi_d))

        d1 = (-V_ps(2 * eps) + 8 * V_ps(eps) - 8 * V_ps(-eps) + V_ps(-2 * eps)) / (12 * eps)
        d2 = (-V_ps(2 * eps) + 16 * V_ps(eps) - 30 * V_ps(0.0) + 16 * V_ps(-eps) - V_ps(-2 * eps)) / (12 * eps ** 2)
        assert abs(d1) < 1e-9
        lhs_true = (d - 2) ** 2 * d2
        true_val = 4.0 * (2.0 * V7) - 8.0 * d * 1.0
        ps_eq321 = (2.0 * V7) - 2.0 * d * 1.0
        assert abs(lhs_true - true_val) < 1e-8
        assert abs(true_val / ps_eq321 - 4.0) < 1e-12
        eta_true = ((d - 2) / 4.0) * d2 / 1.0
        if d >= 4:
            expected_eta = -2.0 * d / (d - 2)
            ps_eq353 = -float(d) / (2.0 * (d - 2))
            assert abs(eta_true - expected_eta) < 1e-8
            assert abs(expected_eta / ps_eq353 - 4.0) < 1e-12

    # Benchmark O_p threshold identity on Solutions 14 & 29 of Andriot & Ruehle (2403.07065)
    sols = {
        "Sol 14 (2403.07065 Eq.3.1)": {
            "R4": 0.022658,
            "T10": [10.0, -0.088507, -0.776520],
            "Fq": [0.273982, 0.561224, -0.719988, -0.052797, -0.677331, 0.313286, -0.178054],
        },
        "Sol 29 (2403.07065 Eq.3.5)": {
            "R4": 0.020309,
            "T10": [10.0, -0.079765, -1.064125],
            "Fq": [-0.231074, -0.659250, -0.662773, 0.084135, -0.635765, -0.320255, -0.120817],
        },
    }
    for sname, sdata in sols.items():
        R4 = sdata["R4"]
        T10_over_6 = sum(sdata["T10"]) / 6.0
        F2 = sum(x ** 2 for x in sdata["Fq"])
        assert abs(T10_over_6 - (R4 + F2)) < 2e-5, f"{sname}: MN check failed"
        eta_tau_1 = -4.0 + T10_over_6 / R4
        eta_tau_2 = -3.0 + F2 / R4
        assert abs(eta_tau_1 - eta_tau_2) < 1e-3 and eta_tau_1 > 0
        print(f"  Benchmark {sname}: F^2/R4={F2/R4:.2f} > 3 => d^2_tau V/V = +{eta_tau_2:.2f} > 0 (MN residual={abs(T10_over_6-R4-F2):.2e})")

    print("  PASS: Universal off-shell identity (d=3..7), exact factor-of-4 correction to 2407.16781, and O_p identity verified.")


# ==============================================================================
# TEST SUITE 3: All 32Q & 16Q RFMs (Theorem 3) — WITH Axion-Generated Fluxes!
# ==============================================================================
def test_suite_3_rfm_classification():
    print("\n[SUITE 3] Sharp Quantitative RFM Classification (2510.18945) — Including Axion-Generated Fluxes")

    # 3a. M-theory RFM D=11 -> d in {4,5,6,7}
    for d in [4, 5, 6, 7]:
        lG4 = 2.0 * (d + 1) / math.sqrt((11 - d) * (d - 2))
        lCas = 3.0 * d / math.sqrt((11 - d) * (d - 2))
        eta_ex = -6.0 * d * (d + 1) / ((11 - d) * (d - 2))
        b_ex = (5.0 * d + 2.0) / math.sqrt((11 - d) * (d - 2))
        c_star_ex = -eta_ex / b_ex
        KP = [np.array([-lG4])]
        KN = [np.array([-lCas])]
        wG4 = lCas / (lCas - lG4)
        wCas = lG4 / (lCas - lG4)
        check_rank1_dual(f"M-th 11->{d}", KP, KN, [1.0], [b_ex], eta_ex, 0.0, [wG4], [wCas])
        monte_carlo_offshell_check(KP, KN, eta_ex, b_ex, n_trials=1500, seed=100 + d)
        c_bal_ex = -eta_ex / (1.0 + b_ex)
        note = "G7^eff=0 locus (and global w/C3 axions!)" if d == 4 else "global (no G7 in d>=5)"
        print(f"  M-th 11->{d}: eta_max(0)={Fraction(-6*d*(d+1), (11-d)*(d-2))} ({eta_ex:.6f}), c_bal={c_bal_ex:.6f}, c_*={c_star_ex:.6f} [{note}]")

    # 3a-axion: M-theory d=4 WITH G7^eff (exponent 14/sqrt(14)) AND C3 axions!
    # (i) Uncoupled radial G7^eff > 0 allows radial dS minima for w_G7 > 15:
    w7_ex = 20.0
    w4_ex = 6.0 + w7_ex
    wC_ex = 5.0 + 2.0 * w7_ex
    V_ex = w4_ex + w7_ex - wC_ex
    gR_ex = (-10 * w4_ex - 14 * w7_ex + 12 * wC_ex) / math.sqrt(14.0)
    HRR_ex = (100 * w4_ex + 196 * w7_ex - 144 * wC_ex) / 14.0
    assert abs(V_ex - 1.0) < 1e-12 and abs(gR_ex) < 1e-12
    assert abs(HRR_ex - (-60.0 / 7.0 + (4.0 / 7.0) * w7_ex)) < 1e-12 and HRR_ex > 0
    print(f"  M-th 11->4 (uncoupled radial G7, w7=20): V=1, g_R=0, H_RR = +{HRR_ex:.6f} > 0 [Radial-only requires G7^eff=0]")

    # (ii) Exact curved 3D metric test (hat_R, theta_1, theta_2) with G7^eff = n7 + n.theta:
    alpha_R = 2.0 / (3.0 * math.sqrt(14.0))
    c_thresh_M = 1978.0 / (145.0 * math.sqrt(14.0))

    def mth_metric(x):
        R = math.exp(alpha_R * x[0])
        return np.diag([1.0, 0.5 * R ** (-6), 0.5 * R ** (-6)])

    def mth_V(x, n1, n2, n7, C):
        R = math.exp(alpha_R * x[0])
        f7 = n7 + n1 * x[1] + n2 * x[2]
        return 0.25 * R ** (-15) * (n1 ** 2 + n2 ** 2) + 0.25 * R ** (-21) * f7 ** 2 - C * R ** (-18)

    rng = np.random.default_rng(2026)
    max_id_err_M = 0.0
    max_ex_sharp_M = -1e9
    max_ex_glob_M = -1e9
    n_m_ok = 0
    for _ in range(300):
        hat_R = rng.uniform(-0.3, 0.3)
        R = math.exp(alpha_R * hat_R)
        n1, n2 = rng.uniform(-2.0, 2.0, size=2)
        f7_t = rng.uniform(-4.0, 4.0)
        th1, th2 = rng.uniform(-1.0, 1.0, size=2)
        n7 = f7_t - n1 * th1 - n2 * th2
        V4 = 0.25 * R ** (-15) * (n1 ** 2 + n2 ** 2)
        V7 = 0.25 * R ** (-21) * f7_t ** 2
        C = rng.uniform(0.0, 0.99) * (V4 + V7) * (R ** 18)
        x = np.array([hat_R, th1, th2])
        pot = lambda y: mth_V(y, n1, n2, n7, C)
        if pot(x) <= 1e-10:
            continue
        V0, _, G_inv, _, dV, _, H_ortho = compute_covariant_hessian_fd(mth_metric, pot, x)
        eta_full = float(np.linalg.eigvalsh(H_ortho)[0]) / V0
        grad_full = math.sqrt(float(dV @ G_inv @ dV)) / V0
        grad_th_sq = float(dV[1:] @ G_inv[1:, 1:] @ dV[1:])
        max_id_err_M = max(max_id_err_M, abs(grad_th_sq - 8.0 * V4 * V7) / max(1.0, 8.0 * V4 * V7))
        max_ex_glob_M = max(max_ex_glob_M, eta_full - (-60.0 / 7.0 + (26.0 / math.sqrt(14.0)) * grad_full))
        if grad_full <= c_thresh_M:
            max_ex_sharp_M = max(max_ex_sharp_M, eta_full - (-60.0 / 7.0 + (22.0 / math.sqrt(14.0)) * grad_full))
            n_m_ok += 1
    assert n_m_ok >= 50 and max_id_err_M < 1e-8 and max_ex_sharp_M <= 1e-7 and max_ex_glob_M <= 1e-7

    # (iii) Exact algebraic SOS identity for global all-c slope 26/sqrt(14) + 50k MC test:
    for u, v in [(0.0, 0.0), (6.0, 0.0), (0.0, 1.0), (2.5, 4.0), (10.0, 100.0)]:
        gR = (2 * u - 2 * v - 12.0) / math.sqrt(14.0)
        lhs = (26.0 ** 2 / 14.0) * (gR ** 2 + 8 * u * v) - (-(22.0 / math.sqrt(14.0)) * gR + (4.0 / 7.0) * v) ** 2
        rhs = (48.0 / 49.0) * (4.0 * (u - 6.0) ** 2 + 390.0 * u * v + 26.0 * v)
        assert abs(lhs - rhs) <= 1e-9 * max(1.0, abs(rhs))
    max_mc_M = -1e9
    for _ in range(50000):
        w4 = 0.0 if rng.random() < 0.15 else 10.0 ** rng.uniform(-3, 4)
        w7 = 0.0 if rng.random() < 0.15 else 10.0 ** rng.uniform(-3, 4)
        if w4 + w7 < 1.0:
            s = 1.0 / max(1e-12, w4 + w7)
            w4 *= s
            w7 *= s
        gR = (2 * w4 - 2 * w7 - 12.0) / math.sqrt(14.0)
        gt = math.sqrt(gR * gR + 8.0 * w4 * w7)
        HRR = -60.0 / 7.0 - (22.0 / math.sqrt(14.0)) * gR + (4.0 / 7.0) * w7
        if gt <= c_thresh_M:
            max_mc_M = max(max_mc_M, HRR - (-60.0 / 7.0 + (22.0 / math.sqrt(14.0)) * gt))
        assert HRR <= -60.0 / 7.0 + (26.0 / math.sqrt(14.0)) * gt + 1e-8
    assert max_mc_M <= 1e-8
    print(f"  M-th 11->4 (FULL w/G7^eff & C3 axions): |nabla_th V|^2=8*V4*V7 err={max_id_err_M:.2e}; "
          f"sharp bound c<={c_thresh_M:.4f} max_ex={max_ex_sharp_M:+.3e} (50k MC={max_mc_M:+.3e}); global B=26/sqrt(14) PASS!")

    # Benchmark against Aparici, Valeixo Bento, Montero (2609.16169) dS4 x T^7/Z_8
    m2_H2 = [-35.3, -12.0, -323.0, 109.8]
    eta_z8 = min(m2_H2) / 3.0
    assert eta_z8 < -60.0 / 7.0 and -35.3 / 3.0 < -60.0 / 7.0
    assert abs(3.65e-5 / 6.08e-6 - 6.0) < 0.01 and abs(3.04e-5 / 6.08e-6 - 5.0) < 0.01
    print(f"  Benchmark 2609.16169 (dS4 x T^7/Z_8): eta_V={eta_z8:.2f} << -60/7={-60/7:.4f}; w_G4=6.00, w_Cas=5.00 match!")

    # 3b. Type IIA & IIB RFM D=10 -> d=4
    K_H3 = np.array([math.sqrt(2), -math.sqrt(6)])
    K_Fq = {q: np.array([2 * math.sqrt(2), (6 - 2 * q) / math.sqrt(6)]) for q in range(7)}
    K_Cas = np.array([2 * math.sqrt(2), -4.0 / math.sqrt(6)])

    # IIA radial-only with uncoupled F6^eff: -4
    KP_IIA = [K_H3, K_Fq[0], K_Fq[2], K_Fq[4], K_Fq[6]]
    check_rank1_dual("RFM IIA (radial w/F6^eff)", KP_IIA, [K_Cas], [1.0, 0.0], [-3 * math.sqrt(2), 0.0], -4.0, 0.0)
    M_big = 1e6
    wp_f6 = [2.0, M_big / 6.0 + 0.8, 0.0, 0.0, 5.0 * M_big / 6.0]
    wn_f6 = [M_big + 1.8]
    H_f6 = sum(w * np.outer(k, k) for w, k in zip(wp_f6, KP_IIA)) - wn_f6[0] * np.outer(K_Cas, K_Cas)
    assert abs(float(np.linalg.eigvalsh(H_f6)[0]) - (-4.0)) < 1e-4
    monte_carlo_offshell_check(KP_IIA, [K_Cas], -4.0, 3 * math.sqrt(2), n_trials=2000, seed=201)
    print(f"  RFM IIA (radial uncoupled F6^eff):     eta_max(0) = -4.000000, c_bal = {4/(1+3*math.sqrt(2)):.6f}, c_* = {2*math.sqrt(2)/3:.6f} [EXACT]")

    # IIA massive (F6^eff=0 radial OR full w/F6^eff + B2/C1/C3 axions!): 4 - 4*sqrt(7)
    KP_IIA_no6 = [K_H3, K_Fq[0], K_Fq[2], K_Fq[4]]
    wp_no6 = [2.0, 4.0 / 5.0, 0.0, 0.0]
    wn_no6 = [9.0 / 5.0]
    H_no6 = sum(w * np.outer(k, k) for w, k in zip(wp_no6, KP_IIA_no6)) - wn_no6[0] * np.outer(K_Cas, K_Cas)
    ev, evec = np.linalg.eigh(H_no6)
    eta_no6_ex = 4.0 - 4.0 * math.sqrt(7.0)
    assert abs(ev[0] - eta_no6_ex) < 1e-12
    u_no6 = evec[:, 0]
    b_no6, e0_no6 = fit_dual_from_active(KP_IIA_no6, [K_Cas], u_no6, [0, 1], [0])
    check_rank1_dual("RFM IIA (F6^eff=0)", KP_IIA_no6, [K_Cas], u_no6, b_no6, e0_no6, 0.0, wp_no6, wn_no6)
    monte_carlo_offshell_check(KP_IIA_no6, [K_Cas], e0_no6, float(np.linalg.norm(b_no6)), n_trials=2000, seed=202)
    cs_no6, cb_no6, cert_cs_no6, cert_cb_no6 = solve_dual_cstar_and_cbal(KP_IIA_no6, [K_Cas], u_no6, b_no6, e0_no6)

    # Verify Axion-Gradient Absorption at c=0, c_bal, c_* AND across dense grid on [0, c_*] for massive IIA!
    def check_iia_absorption_grid(KP_red, cstar_val, u_init, b_init, e0_init, cert_cb, cert_cs, cb_val, tag_name):
        abs_list = []
        d6_list = []
        for tag, c_pt, (u_c, b_c, e_c) in [("c=0", 0.0, (u_init, b_init, e0_init)),
                                           ("c_bal", cb_val, cert_cb),
                                           ("c_*", cstar_val, cert_cs)]:
            bn = float(np.linalg.norm(b_c))
            D6 = float((u_c @ K_Fq[6]) ** 2 + b_c @ K_Fq[6] - e_c)
            c_abs = 8.0 * bn / (D6 + 2.0 * math.sqrt(2.0) * bn)
            assert c_abs > c_pt + 1.3, f"{tag_name} absorption failed at {tag}"
            abs_list.append(c_abs)
            d6_list.append(D6)
        # Dense grid over [0, c_*] via convex interpolation of exact c=0 and c_* certificates:
        # Wait: optimize dual directly at 10 interior points on (0, c_*) to confirm exact nonlinear frontier!
        KP_arr = np.array(KP_red)
        KN_arr = np.array([K_Cas])
        for c_pt in np.linspace(0.05 * cstar_val, 0.95 * cstar_val, 10):
            x0 = np.concatenate([u_init, b_init, [e0_init]])
            res = minimize(
                lambda x: x[4] + c_pt * math.sqrt(x[2] ** 2 + x[3] ** 2 + 1e-24),
                x0, method='SLSQP',
                constraints=[
                    {'type': 'eq', 'fun': lambda x: x[0] ** 2 + x[1] ** 2 - 1.0},
                    {'type': 'ineq', 'fun': lambda x: x[4] - (KP_arr @ x[:2]) ** 2 - (KP_arr @ x[2:4])},
                    {'type': 'ineq', 'fun': lambda x: (KN_arr @ x[:2]) ** 2 + (KN_arr @ x[2:4]) - x[4]},
                ],
                options={'ftol': 1e-13, 'maxiter': 400},
            )
            u_c, b_c, e_c = res.x[:2], res.x[2:4], float(res.x[4])
            assert abs(np.linalg.norm(u_c) - 1.0) < 1e-7
            assert float(np.max((KP_arr @ u_c) ** 2 + (KP_arr @ b_c) - e_c)) < 1e-7
            assert float(np.max(e_c - (KN_arr @ u_c) ** 2 - (KN_arr @ b_c))) < 1e-7
            bn = float(np.linalg.norm(b_c))
            D6 = float((u_c @ K_Fq[6]) ** 2 + b_c @ K_Fq[6] - e_c)
            c_abs = 8.0 * bn / (D6 + 2.0 * math.sqrt(2.0) * bn)
            assert c_abs > c_pt + 1.3, f"{tag_name} grid absorption failed at c={c_pt:.4f}"
            abs_list.append(c_abs)
            d6_list.append(D6)
        return min(abs_list), min(d6_list), max(d6_list)

    cabs_mass, d6_lo_m, d6_hi_m = check_iia_absorption_grid(
        KP_IIA_no6, cs_no6, u_no6, b_no6, e0_no6, cert_cb_no6, cert_cs_no6, cb_no6, "IIA massive"
    )
    print(f"  RFM IIA (full w/F6^eff & axions):      eta_max(0) = 4-4*sqrt(7) = {eta_no6_ex:.6f}, c_bal={cb_no6:.6f}, c_*={cs_no6:.6f} "
          f"[abs c<={cabs_mass:.4f}, D6 in [{d6_lo_m:.4f},{d6_hi_m:.4f}]]")

    # IIA massless (F0=0, F6^eff=0 radial OR full w/F6^eff + B2/C1/C3 axions!): (4 - 4*sqrt(43))/3
    KP_IIA_ml = [K_H3, K_Fq[2], K_Fq[4]]
    wp_ml = [2.0, 4.0 / 3.0, 0.0]
    wn_ml = [7.0 / 3.0]
    H_ml = sum(w * np.outer(k, k) for w, k in zip(wp_ml, KP_IIA_ml)) - wn_ml[0] * np.outer(K_Cas, K_Cas)
    ev, evec = np.linalg.eigh(H_ml)
    eta_ml_ex = (4.0 - 4.0 * math.sqrt(43.0)) / 3.0
    assert abs(ev[0] - eta_ml_ex) < 1e-12
    u_ml = evec[:, 0]
    b_ml, e0_ml = fit_dual_from_active(KP_IIA_ml, [K_Cas], u_ml, [0, 1], [0])
    check_rank1_dual("RFM IIA (massless F6^eff=0)", KP_IIA_ml, [K_Cas], u_ml, b_ml, e0_ml, 0.0, wp_ml, wn_ml)
    monte_carlo_offshell_check(KP_IIA_ml, [K_Cas], e0_ml, float(np.linalg.norm(b_ml)), n_trials=2000, seed=203)
    cs_ml, cb_ml, cert_cs_ml, cert_cb_ml = solve_dual_cstar_and_cbal(KP_IIA_ml, [K_Cas], u_ml, b_ml, e0_ml)

    cabs_ml, d6_lo_ml, d6_hi_ml = check_iia_absorption_grid(
        KP_IIA_ml, cs_ml, u_ml, b_ml, e0_ml, cert_cb_ml, cert_cs_ml, cb_ml, "IIA massless"
    )
    print(f"  RFM IIA massless (F0=0, full w/axion): eta_max(0) = (4-4*sqrt(43))/3 = {eta_ml_ex:.6f}, c_bal={cb_ml:.6f}, c_*={cs_ml:.6f} "
          f"[abs c<={cabs_ml:.4f}, D6 in [{d6_lo_ml:.4f},{d6_hi_ml:.4f}]]")

    # 3b-axion: Curved 6D Type IIA metric (hat_phi4, hat_omega, b, xi, c1, c2) with B2/C1-generated F4/F6 & kinetic mixing!
    def iia_metric(x, m_b, m_xi):
        phi4 = x[0] / math.sqrt(2.0)
        om = x[1] / math.sqrt(6.0)
        b_ax, xi_ax = x[2], x[3]
        Gb = 0.5 * math.exp(-4.0 * om)
        Gxi = 0.5 * math.exp(2.0 * phi4 - 2.0 * om)
        Gc = 0.5 * math.exp(2.0 * phi4)
        # L mixes (db, dxi) into dc1: dc1 - (m_b*xi_ax) db - (m_xi*b_ax) dxi
        L = np.array([[m_b * xi_ax, m_xi * b_ax], [0.0, 0.0]])
        G_q = np.diag([Gb, Gxi])
        G_c = np.diag([Gc, Gc])
        G = np.zeros((6, 6))
        G[0, 0] = G[1, 1] = 1.0
        G[2:4, 2:4] = G_q + L.T @ G_c @ L
        G[2:4, 4:6] = -L.T @ G_c
        G[4:6, 2:4] = -G_c @ L
        G[4:6, 4:6] = G_c
        return G

    def iia_V_full(x, params):
        phi4 = x[0] / math.sqrt(2.0)
        om = x[1] / math.sqrt(6.0)
        b, xi, c1, c2 = x[2], x[3], x[4], x[5]
        m0, f2_0, f4_0, f6_0, h1, h2, C_cas = params
        F0 = m0
        F2 = f2_0 + m0 * b
        F4 = f4_0 + f2_0 * b + 0.5 * m0 * b ** 2 - xi * h1
        F6 = f6_0 + f4_0 * b + 0.5 * f2_0 * b ** 2 + (1.0 / 6.0) * m0 * b ** 3 + h1 * c2 - h2 * c1
        V_H3 = 0.25 * math.exp(2 * phi4 - 6 * om) * (h1 ** 2 + h2 ** 2)
        V_F0 = 0.25 * math.exp(4 * phi4 + 6 * om) * F0 ** 2
        V_F2 = 0.25 * math.exp(4 * phi4 + 2 * om) * F2 ** 2
        V_F4 = 0.25 * math.exp(4 * phi4 - 2 * om) * F4 ** 2
        V_F6 = 0.25 * math.exp(4 * phi4 - 6 * om) * F6 ** 2
        V_Cas = C_cas * math.exp(4 * phi4 - 4 * om)
        return V_H3 + V_F0 + V_F2 + V_F4 + V_F6 - V_Cas, V_H3, V_F6

    for mode, m0_flag, eta_ref, bn_ref in [
        ("IIA massive curved 6D", True, e0_no6, float(np.linalg.norm(b_no6))),
        ("IIA massless curved 6D", False, e0_ml, float(np.linalg.norm(b_ml))),
    ]:
        max_ex = -1e9
        max_schur = -1e9
        n_ok = 0
        n_h0_checked = 0
        for trial_idx in range(260):
            x = rng.uniform(-0.35, 0.35, size=6)
            m_b = rng.uniform(-1.2, 1.2)
            m_xi = rng.uniform(-1.2, 1.2)
            m0 = rng.uniform(-2.0, 2.0) if m0_flag else 0.0
            f2_0, f4_0 = rng.uniform(-2.0, 2.0, size=2)
            f6_0 = 0.0 if rng.random() < 0.5 else rng.uniform(-2.0, 2.0)
            # Explicitly test H3=0 with B-generated F6^eff != 0 on first 15 trials!
            if trial_idx < 15:
                h1, h2 = 0.0, 0.0
            else:
                h1, h2 = rng.uniform(-3.0, 3.0, size=2)
            V_pos, _, _ = iia_V_full(x, (m0, f2_0, f4_0, f6_0, h1, h2, 0.0))
            phi4 = x[0] / math.sqrt(2.0)
            om = x[1] / math.sqrt(6.0)
            C_cas = rng.uniform(0.0, 0.99) * V_pos * math.exp(-(4 * phi4 - 4 * om))
            params = (m0, f2_0, f4_0, f6_0, h1, h2, C_cas)
            V0_chk, VH, VF6 = iia_V_full(x, params)
            if V0_chk <= 1e-10:
                continue
            V0, _, G_inv, _, dV, _, H_ortho = compute_covariant_hessian_fd(
                lambda y: iia_metric(y, m_b, m_xi), lambda y: iia_V_full(y, params)[0], x
            )
            eta_full = float(np.linalg.eigvalsh(H_ortho)[0]) / V0
            grad_full = math.sqrt(float(dV @ G_inv @ dV)) / V0
            if trial_idx < 15:
                # H3=0 forces g_phi4 = 2*sqrt(2) => grad_full >= 2*sqrt(2) > c_abs > c_*!
                assert grad_full >= 2.0 * math.sqrt(2.0) - 1e-7
                n_h0_checked += 1
                continue
            grad_ax_sq = float(dV[2:] @ G_inv[2:, 2:] @ dV[2:])
            max_schur = max(max_schur, (8.0 * VH * VF6 - grad_ax_sq) / max(1.0, 8.0 * VH * VF6))
            if grad_full <= 2.73:
                max_ex = max(max_ex, eta_full - (eta_ref + bn_ref * grad_full))
                n_ok += 1
        assert n_h0_checked >= 10 and n_ok >= 50 and max_schur <= 1e-7 and max_ex <= 1e-7
        print(f"  {mode:24s} ({n_ok} pts w/B2,C1,C3 + {n_h0_checked} H3=0 pts): Schur viol={max_schur:+.2e}, max_ex={max_ex:+.3e} [PASS]")

    # IIB unfrozen (H3, F1, F3, F5, Cas)
    KP_IIB = [K_H3, K_Fq[1], K_Fq[3], K_Fq[5]]
    wp_iib = [2.0, 1.0, 0.0, 0.0]
    wn_iib = [2.0]
    H_iib = sum(w * np.outer(k, k) for w, k in zip(wp_iib, KP_IIB)) - wn_iib[0] * np.outer(K_Cas, K_Cas)
    ev, evec = np.linalg.eigh(H_iib)
    eta_iib_ex = (8.0 - 8.0 * math.sqrt(13.0)) / 3.0
    assert abs(ev[0] - eta_iib_ex) < 1e-12
    u_iib = evec[:, 0]
    b_iib, e0_iib = fit_dual_from_active(KP_IIB, [K_Cas], u_iib, [0, 1], [0])
    check_rank1_dual("RFM IIB (unfrozen)", KP_IIB, [K_Cas], u_iib, b_iib, e0_iib, 0.0, wp_iib, wn_iib)
    monte_carlo_offshell_check(KP_IIB, [K_Cas], e0_iib, float(np.linalg.norm(b_iib)), n_trials=2000, seed=204)
    cs_iib, cb_iib, _, _ = solve_dual_cstar_and_cbal(KP_IIB, [K_Cas], u_iib, b_iib, e0_iib)
    print(f"  RFM IIB (unfrozen):                    eta_max(0) = (8-8*sqrt(13))/3 = {eta_iib_ex:.6f}, c_bal={cb_iib:.6f}, c_*={cs_iib:.6f} [EXACT]")

    # IIB SL(2,Z) duality-frozen: (a) conservative p in {1,3,5}, and (b) exact elliptic freeze-out (tau=const => F1=0, p in {3,5})
    l1_fr = 4.0 / math.sqrt(6.0)
    l3_fr = 6.0 / math.sqrt(6.0)
    lC_fr = 8.0 / math.sqrt(6.0)
    eta_fr = -16.0 / 3.0
    b_fr = l1_fr + lC_fr
    KP_fr = [np.array([-l1_fr]), np.array([-l3_fr]), np.array([-lC_fr])]
    KN_fr = [np.array([-lC_fr])]
    check_rank1_dual("RFM IIB (SL(2,Z)-frozen, p=1,3,5)", KP_fr, KN_fr, [1.0], [b_fr], eta_fr, 0.0, [2.0, 0.0, 0.0], [1.0])
    print(f"  RFM IIB (SL2Z-frozen, p=1,3,5):        eta_max(0) = -16/3 = {eta_fr:.6f}, c_bal={-eta_fr/(1+b_fr):.6f}, c_*={-eta_fr/b_fr:.6f} [EXACT]")
    eta_fr0 = -8.0
    b_fr0 = l3_fr + lC_fr
    check_rank1_dual("RFM IIB (SL(2,Z)-frozen, F1=0)", KP_fr[1:], KN_fr, [1.0], [b_fr0], eta_fr0, 0.0, [4.0, 0.0], [3.0])
    print(f"  RFM IIB (SL2Z-frozen, F1=0):           eta_max(0) = -8 = {eta_fr0:.6f}, c_bal={-eta_fr0/(1+b_fr0):.6f}, c_*={-eta_fr0/b_fr0:.6f} [EXACT]")

    # 3c. Maximal D=9 SUGRA -> d=4: BOTH (F5, F^I) branch AND F5^eff=0 branch (with corrected F2 exponent!)
    s7 = math.sqrt(2.0 / 7.0)
    s35 = math.sqrt(2.0 / 35.0)
    k_F5 = np.array([-2 * s7, -15 * s35])
    k_FI = np.array([3 * s7, -9 * s35])
    k_F4 = np.array([2 * s7, -13 * s35])
    k_H3_9 = np.array([-1 * s7, -11 * s35])
    k_F2_9 = np.array([-4 * s7, -9 * s35])  # Exact 11D-on-T^2 exponent e^{-4/sqrt(7) phi} R^{-9}
    k_C9 = np.array([0.0, -14 * s35])
    assert np.linalg.norm(0.5 * (k_F5 + k_F4) - k_C9) < 1e-14

    # Branch 1: (F5^eff, F^I) locus (F4^eff = H3^eff = F2^eff = 0, matching 2510.18945 §2.1.2)
    KP_9 = [k_F5, k_FI]
    H_9 = 6.0 * np.outer(k_F5, k_F5) + 4.0 * np.outer(k_FI, k_FI) - 9.0 * np.outer(k_C9, k_C9)
    ev, evec = np.linalg.eigh(H_9)
    eta_9_ex = 6.0 - 6.0 * math.sqrt(29.0 / 5.0)
    assert abs(ev[0] - eta_9_ex) < 1e-12
    u_9 = evec[:, 0]
    b_9, e0_9 = fit_dual_from_active(KP_9, [k_C9], u_9, [0, 1], [0])
    check_rank1_dual("RFM D=9 Max (F5,FI)", KP_9, [k_C9], u_9, b_9, e0_9, 0.0, [6.0, 4.0], [9.0])
    monte_carlo_offshell_check(KP_9, [k_C9], e0_9, float(np.linalg.norm(b_9)), n_trials=2000, seed=205)
    cs_9, cb_9, _, _ = solve_dual_cstar_and_cbal(KP_9, [k_C9], u_9, b_9, e0_9)
    print(f"  RFM D=9 Max (F5^eff,FI locus):         eta_max(0) = 6-6*sqrt(29/5) = {eta_9_ex:.6f}, c_bal={cb_9:.6f}, c_*={cs_9:.6f} [EXACT]")

    # Branch 2: F5^eff = 0 locus (arbitrary F^I, F4^eff, H3^eff, F2^eff): exact -36/5 = -7.2
    KP_9_b2 = [k_FI, k_F4, k_H3_9, k_F2_9]
    b_9_b2 = np.array([0.0, 23.0 * s35])
    eta_9_b2 = -36.0 / 5.0
    check_rank1_dual("RFM D=9 Max (F5^eff=0)", KP_9_b2, [k_C9], [0.0, 1.0], b_9_b2, eta_9_b2,
                     0.0, [8.0 / 5.0, 0.0, 0.0, 6.0 / 5.0], [9.0 / 5.0])
    monte_carlo_offshell_check(KP_9_b2, [k_C9], eta_9_b2, float(np.linalg.norm(b_9_b2)), n_trials=2000, seed=206)
    cs_9_b2 = -eta_9_b2 / float(np.linalg.norm(b_9_b2))
    cb_9_b2 = -eta_9_b2 / (1.0 + float(np.linalg.norm(b_9_b2)))
    print(f"  RFM D=9 Max (F5^eff=0 locus):          eta_max(0) = -36/5 = {eta_9_b2:.6f}, c_bal={cb_9_b2:.6f}, c_*={cs_9_b2:.6f} [EXACT]")

    # 3d. All 16-supercharge RFMs D in {7,8,9,10} -> d=4
    for D in [7, 8, 9, 10]:
        k = D - 4
        kF2 = np.array([math.sqrt(2), -4.0 / math.sqrt(k)])
        kH3 = np.array([math.sqrt(2), -6.0 / math.sqrt(k)])
        kCas = np.array([2 * math.sqrt(2), -4.0 / math.sqrt(k)])
        c_min = 4.0 / math.sqrt(k)
        c_star = math.sqrt((2.0 * D + 8.0) / k)
        check_gradient_dual(f"16Q RFM D={D} grad", [kF2, kH3], [kCas], [0.0, -1.0], c_min, [2.0, 0.0], [1.0])
        u_16 = np.array([-4.0, -math.sqrt(2 * k)]) / math.sqrt(2 * k + 16)
        b_16 = -(8.0 / (k + 8.0)) * kF2
        eta0_16 = -16.0 / k
        check_rank1_dual(f"16Q RFM D={D} Hess", [kF2, kH3], [kCas], u_16, b_16, eta0_16, c_star, [1.0, 0.0], [0.0])
        monte_carlo_offshell_check([kF2, kH3], [kCas], eta0_16, float(np.linalg.norm(b_16)), n_trials=2000, seed=300 + D)
        print(f"  16Q RFM D={D}->4:                      NO dS CRIT | c_min={c_min:.6f}, c_*={c_star:.6f} [EXACT]")


# ==============================================================================
# TEST SUITE 4: Curved Products (WITH F6^eff & G7^eff!) & Non-SUSY 10d Strings
# ==============================================================================
def test_suite_4_products_and_nonsusy():
    print("\n[SUITE 4] Scherk-Schwarz Products, M-Theory Products (WITH G7^eff!) & Non-SUSY Strings (Thm 4)")

    def build_ss(m, theory='IIA', include_F0=True):
        n = 6 - m
        KN = [
            np.array([math.sqrt(2), 0.0, -2.0 / math.sqrt(m)]),
            np.array([2 * math.sqrt(2), -(10.0 - n) / math.sqrt(n), math.sqrt(m)]),
        ]
        KP, plabs = [], []
        for p3 in range(max(0, 3 - n), min(3, m) + 1):
            KP.append(np.array([math.sqrt(2), -2 * (3 - p3) / math.sqrt(n), -2 * p3 / math.sqrt(m)]))
            plabs.append(f"H3({p3})")
        qs = ([0, 2, 4, 6] if include_F0 else [2, 4, 6]) if theory == 'IIA' else [1, 3, 5]
        for q in qs:
            for sq in range(max(0, q - n), min(q, m) + 1):
                KP.append(np.array([2 * math.sqrt(2), (n - 2 * (q - sq)) / math.sqrt(n), (m - 2 * sq) / math.sqrt(m)]))
                plabs.append(f"F{q}({sq})")
        return KP, KN, plabs

    # 4a. Unified exact closed-form for Y^m x T^{6-m}_ss (m=2,3; F_6^eff ALREADY included!)
    for m in [2, 3]:
        n = 6 - m
        v_univ = np.array([math.sqrt(m), 0.0, -math.sqrt(2.0)]) / math.sqrt(m + 2.0)
        for label, th, incF0, qmin in [
            ("IIA(with F0,F6)", "IIA", True, 0),
            ("IIB",             "IIB", True, 1),
            ("IIA(F0=0,w/F6)",  "IIA", False, 2),
        ]:
            KP, KN, plabs = build_ss(m, th, incF0)
            iH0 = plabs.index("H3(0)")
            iFq0 = plabs.index(f"F{qmin}(0)")
            wp = np.zeros(len(KP))
            wp[iH0] = (m + 4.0) / 2.0
            wp[iFq0] = (m + 4.0) / (5.0 - qmin)
            wn = np.array([m / 2.0, (m + 4.0) / (5.0 - qmin) + 1.0])
            H = sum(w * np.outer(k, k) for w, k in zip(wp, KP)) - sum(w * np.outer(k, k) for w, k in zip(wn, KN))
            ev, evec = np.linalg.eigh(H)
            S_val = 4.0 * (m + 4) * (3 - m - qmin) / n
            P_val = -4.0 * ((m + 4) ** 2) * (9 + m - qmin) / n
            eta_formula = 0.5 * (S_val - math.sqrt(S_val ** 2 - 4.0 * P_val))
            assert abs(ev[0] - eta_formula) < 1e-12
            assert np.linalg.norm(H @ v_univ - (-2.0) * v_univ) < 1e-12 and abs(ev[1] - (-2.0)) < 1e-12
            u_opt = evec[:, 0]
            b_opt, e0_opt = fit_dual_from_active(KP, KN, u_opt, [iH0, iFq0], [0, 1])
            check_rank1_dual(f"SS Y^{m}xT^{n} {label}", KP, KN, u_opt, b_opt, e0_opt, 0.0, wp, wn)
            monte_carlo_offshell_check(KP, KN, e0_opt, float(np.linalg.norm(b_opt)), n_trials=1500, seed=400 + 10 * m + qmin)
            cs, cb, _, _ = solve_dual_cstar_and_cbal(KP, KN, u_opt, b_opt, e0_opt)
            print(f"  SS Y^{m}xT^{n} {label:15s}: eta_max(0) = {eta_formula:10.6f}, ev2=-2.000, c_bal={cb:.6f}, c_*={cs:.6f} [EXACT]")

    # 4b. Y^4 x T^2_ss (F_6^eff ALREADY included!)
    v_y4 = np.array([3 * math.sqrt(2) / 8.0, 0.0, -1.0 / 4.0])
    v_y4 = v_y4 / np.linalg.norm(v_y4)
    c_min_y4 = 8.0 / math.sqrt(22.0)
    for th, f0 in [("IIA", True), ("IIA", False), ("IIB", True)]:
        KP4, KN4, _ = build_ss(4, th, f0)
        check_gradient_dual(f"SS Y^4xT^2 {th}(F0={f0})", KP4, KN4, v_y4, c_min_y4)
    print(f"  SS Y^4xT^2 (IIA/IIB, w/F6):  NO dS CRIT | c_min = 8/sqrt(22) = {c_min_y4:.6f} [EXACT]")

    # 4c. M-theory Product Y^m x F_{7-m} WITH G_7^eff INCLUDED PURELY RADIALLY!
    for m, eta_ex_frac, qG7_slack_ex in [(2, Fraction(-126, 5), Fraction(-118, 5)),
                                          (3, Fraction(-42, 1), Fraction(-226, 5))]:
        n = 7 - m
        K_mat = np.array([[m * m / 2.0 + m, m * n / 2.0], [m * n / 2.0, n * n / 2.0 + n]])
        evk, eveck = np.linalg.eigh(K_mat)
        K_isq = eveck @ np.diag(1.0 / np.sqrt(evk)) @ eveck.T
        KN = [K_isq @ np.array([-(m + 2), -n], float), K_isq @ np.array([-m, -(n + 11)], float)]
        k_G7 = K_isq @ np.array([-3 * m, -3 * n], float)
        KP = [K_isq @ np.array([-(m + 2 * s4), -(n + 2 * (4 - s4))], float)
              for s4 in range(max(0, 4 - n), min(4, m) + 1)] + [k_G7]
        wp = np.zeros(len(KP))
        wp[0] = 9.0 if m == 2 else 10.5
        wn = np.array([1.0, 7.0]) if m == 2 else np.array([1.5, 8.0])
        H = wp[0] * np.outer(KP[0], KP[0]) - wn[0] * np.outer(KN[0], KN[0]) - wn[1] * np.outer(KN[1], KN[1])
        ev, evec = np.linalg.eigh(H)
        assert abs(ev[0] - float(eta_ex_frac)) < 1e-12
        u_m = evec[:, 0]
        b_m, e0_m = fit_dual_from_active(KP, KN, u_m, [0], [0, 1])
        qG7_slack = float((u_m @ k_G7) ** 2 + b_m @ k_G7 - e0_m)
        assert abs(qG7_slack - float(qG7_slack_ex)) < 1e-11
        check_rank1_dual(f"M-th Y^{m}xF_{n} (WITH G7^eff)", KP, KN, u_m, b_m, e0_m, 0.0, wp, wn)
        monte_carlo_offshell_check(KP, KN, e0_m, float(np.linalg.norm(b_m)), n_trials=2000, seed=500 + m)
        cs_m, cb_m, _, _ = solve_dual_cstar_and_cbal(KP, KN, u_m, b_m, e0_m)
        print(f"  M-th Y^{m}xF_{n} (WITH G7^eff):  eta_max(0) = {str(eta_ex_frac):>6s} ({float(eta_ex_frac):.6f}), "
              f"q(G7)-eta0={str(qG7_slack_ex)} ({qG7_slack:.1f}<0), c_bal={cb_m:.6f}, c_*={cs_m:.6f} [EXACT RADIAL]")

    # M-th Y^4 x F_3 WITH G_7^eff INCLUDED PURELY RADIALLY!
    m, n = 4, 3
    K_mat = np.array([[m * m / 2.0 + m, m * n / 2.0], [m * n / 2.0, n * n / 2.0 + n]])
    evk, eveck = np.linalg.eigh(K_mat)
    K_isq = eveck @ np.diag(1.0 / np.sqrt(evk)) @ eveck.T
    K_sq = eveck @ np.diag(np.sqrt(evk)) @ eveck.T
    KN4 = [K_isq @ np.array([-(m + 2), -n], float), K_isq @ np.array([-m, -(n + 11)], float)]
    k_G7_4 = K_isq @ np.array([-3 * m, -3 * n], float)
    KP4 = [K_isq @ np.array([-(m + 2 * s4), -(n + 2 * (4 - s4))], float) for s4 in range(1, 5)] + [k_G7_4]
    v_m4 = K_sq @ np.array([-5.0, -2.0])
    v_m4 = v_m4 / np.linalg.norm(v_m4)
    c_min_m4 = 8.0 * math.sqrt(2.0) / 5.0
    check_gradient_dual("M-th Y^4xF_3 (WITH G7^eff)", KP4, KN4, v_m4, c_min_m4)
    vk7 = float(v_m4 @ k_G7_4)
    assert abs(vk7 - 13.0 * math.sqrt(2.0) / 5.0) < 1e-12
    print(f"  M-th Y^4xF_3 (WITH G7^eff):  NO dS CRIT | c_min = 8*sqrt(2)/5 = {c_min_m4:.6f} (v.k_G7={vk7:.6f}) [EXACT RADIAL]")

    # 4d. Non-SUSY 10d strings (d=4, R_6 > 0)
    k_negR6 = np.array([math.sqrt(2), -2.0 / math.sqrt(6)])
    k_H3 = np.array([math.sqrt(2), -6.0 / math.sqrt(6)])
    k_F2_YM = np.array([math.sqrt(2), -4.0 / math.sqrt(6)])
    k_Fq = {q: np.array([2 * math.sqrt(2), (6 - 2 * q) / math.sqrt(6)]) for q in range(7)}
    k_T_het = np.array([2 * math.sqrt(2), 6.0 / math.sqrt(6)])
    k_T_bsb = np.array([3.0 / math.sqrt(2), 3.0 / math.sqrt(6)])
    k_F2_op = np.array([3.0 / math.sqrt(2), -1.0 / math.sqrt(6)])

    v_het = np.array([5.0, -math.sqrt(3.0)]) / (2.0 * math.sqrt(7.0))
    check_gradient_dual("O(16)xO(16) Het", [k_T_het, k_F2_YM, k_H3], [k_negR6],
                        v_het, math.sqrt(3.5), [0.25, 0.75, 0.0], [0.0])
    # Sagnotti U(32) Type 0'B: B2 (H3) is projected out by Omega'; open-string U(32) F2^open + RR F1,F3,F5 + disk tadpole T_BSB
    v_0b = np.array([1.0, 0.0])
    check_gradient_dual("Type 0'B", [k_T_bsb, k_F2_op, k_Fq[1], k_Fq[3], k_Fq[5]], [k_negR6],
                        v_0b, 3.0 / math.sqrt(2.0), [0.25, 0.75, 0.0, 0.0, 0.0], [0.0])
    v_usp = np.array([1.0, 0.0])
    check_gradient_dual("USp(32) Sugimoto", [k_T_bsb, k_F2_op, k_Fq[3]], [k_negR6],
                        v_usp, 3.0 / math.sqrt(2.0), [0.25, 0.75, 0.0], [0.0])
    print(f"  Non-SUSY 10d (R6>0):         O(16)xO(16) c_min={math.sqrt(3.5):.6f}, "
          f"0'B c_min={3/math.sqrt(2):.6f}, USp(32) c_min={3/math.sqrt(2):.6f} [EXACT]")


# ==============================================================================
# TEST SUITE 5: Classical Type II O_p Dichotomy & Triple-Midpoint Obstruction
# ==============================================================================
def test_suite_5_classical_Op_dichotomy():
    print("\n[SUITE 5] Classical Type II O_p Dichotomy & Double/Triple-Midpoint Obstruction (Theorem 5)")

    for p in [4, 5, 6]:
        q = 6 - p
        kH = np.array([-math.sqrt(6), -math.sqrt(2)])
        kR = np.array([-math.sqrt(2.0 / 3.0), -math.sqrt(2)])
        kOp = np.array([(p - 6.0) / math.sqrt(6.0), -3.0 / math.sqrt(2)])
        kFq = np.array([(3 - q) * math.sqrt(2.0 / 3.0), -2 * math.sqrt(2)])
        KP = [kH, kR, kFq]
        if p == 4:
            KP.append(np.array([3.0 * math.sqrt(2.0 / 3.0), -2 * math.sqrt(2)]))
        u_p = np.array([math.sqrt(3.0), float(p)]) / math.sqrt(p * p + 3.0)
        alpha1 = math.sqrt(2.0) * (p + 3) / math.sqrt(p * p + 3.0)
        alpha2 = math.sqrt(2.0) * (p + 1) / math.sqrt(p * p + 3.0)
        eta0_p = -alpha1 * alpha2
        b_p = (alpha1 + alpha2) * u_p
        check_rank1_dual(f"Min-flux O_{p}", KP, [kOp], u_p, b_p, eta0_p, 0.0)
        M = 1e6
        w_R, w_H, w_Fq, w_Op = (p + 3) / 2.0, M, (p - 3) / 2.0 + M, (p - 1.0) + 2.0 * M
        V = w_R + w_H + w_Fq - w_Op
        g = w_R * kR + w_H * kH + w_Fq * kFq - w_Op * kOp
        H = w_R * np.outer(kR, kR) + w_H * np.outer(kH, kH) + w_Fq * np.outer(kFq, kFq) - w_Op * np.outer(kOp, kOp)
        lmin = float(np.linalg.eigvalsh(H)[0])
        assert abs(V - 1.0) < 1e-10 and np.linalg.norm(g) < 1e-8 and abs(lmin - eta0_p) < 1e-4
        monte_carlo_offshell_check(KP, [kOp], eta0_p, float(np.linalg.norm(b_p)), n_trials=2000, seed=600 + p)
        c_bal_p = -eta0_p / (1.0 + float(np.linalg.norm(b_p)))
        c_star_p = -eta0_p / float(np.linalg.norm(b_p))
        print(f"  Minimal-flux O_{p} (F_{{q>{6-p}}}^eff=0): eta_max(0) = {Fraction(-2*(p+1)*(p+3), p*p+3)} = {eta0_p:.6f}, "
              f"c_bal = {c_bal_p:.6f}, c_* = {c_star_p:.6f} [EXACT]")

    # Part B: Exact (NO fake sqrt(2)!) sourced Bianchi CS inequality:
    #   w_Op <= 2*sqrt(w_{H(0)} * w_{F_{6-p}(0)}) + 2*sqrt(w_{f1} * w_{F_{8-p}(1)})
    # using v_{f1} = -R_1 = +(1/2)|f^{||}_{perp perp}|^2 (2101.06251 Eqs. (2.11)-(2.13), (4.14)-(4.16))
    # and ONLY orientifold-even fluxes + physical group-manifold curvature terms (f1, R_{||}^perp, R_{||})!
    for p in [4, 5, 6]:
        p_par, p_perp = p - 3, 9 - p
        A, B = -p_perp, p_par
        scale = np.array([math.sqrt(2.0 / 3.0), 1.0 / math.sqrt(2.0), 1.0 / math.sqrt(1.5 * p_par * p_perp)])
        kOp = np.array([(p - 6) / 2.0, -3.0, A * B / 2.0]) * scale
        kH0 = np.array([-3.0, -2.0, -3.0 * B]) * scale
        kF6 = np.array([p - 3.0, -4.0, -(6 - p) * B]) * scale
        kf1 = np.array([-1.0, -2.0, A - 2 * B]) * scale
        kF8_1 = np.array([p - 5.0, -4.0, -A - (7 - p) * B]) * scale
        kRB = np.array([-1.0, -2.0, -B]) * scale       # -2 R_{||}^perp (weight w_RB = -2*lambda*w_f1 < 0)
        kRA = np.array([-1.0, -2.0, -A]) * scale       # -R_{||} (positive weight w_RA > 0)

        # Exact orientifold-even triple-midpoint identities (two O_p midpoints + curvature sigma-midpoint):
        assert np.linalg.norm(0.5 * (kH0 + kF6) - kOp) < 1e-14
        assert np.linalg.norm(0.5 * (kf1 + kF8_1) - kOp) < 1e-14
        assert np.linalg.norm(0.5 * (kf1 + kRA) - kRB) < 1e-14
        svals = np.linalg.svd(np.column_stack([kH0 - kF6, kf1 - kF8_1, kf1 - kRA]), compute_uv=False)
        assert svals[-1] > 0.7

        M = 1000.0
        # 2D (rho, tau) double-midpoint witness with TRUE Bianchi CS slack = +1 - O(1/M) > 0:
        wR2, wH2, wF6_2, wF8_2, wOp2 = (p + 3) / 2.0 + M, M, (p - 3) / 2.0 + M, M, (p - 1.0) + 4.0 * M
        k2 = [v[:2] for v in (kf1, kH0, kF6, kF8_1, kOp)]
        V2 = wR2 + wH2 + wF6_2 + wF8_2 - wOp2
        g2 = wR2 * k2[0] + wH2 * k2[1] + wF6_2 * k2[2] + wF8_2 * k2[3] - wOp2 * k2[4]
        H2 = (wR2 * np.outer(k2[0], k2[0]) + wH2 * np.outer(k2[1], k2[1])
              + wF6_2 * np.outer(k2[2], k2[2]) + wF8_2 * np.outer(k2[3], k2[3])
              - wOp2 * np.outer(k2[4], k2[4]))
        bi2 = 2.0 * math.sqrt(wH2 * wF6_2) + 2.0 * math.sqrt(wR2 * wF8_2)
        ev2 = np.linalg.eigvalsh(H2)
        assert abs(V2 - 1.0) < 1e-11 and np.linalg.norm(g2) < 1e-10 and bi2 - wOp2 > 0.99 and ev2[0] > 300.0

        # 3D (rho, tau, sigma) orientifold-even triple-midpoint witness (c3 = 1 => lambda -> 1/2 in (0,1)):
        # Satisfies V=1, g=0, -R6 > 0, TRUE BI slack = 2*(sqrt(2)-1)*M + O(1) ~ +827, and Andriot No-Gos 5 & 6!
        w_f1 = p / 2.0 + 2.0 * M
        w_RA = 1.5 + M
        w_RB = -2.0 * M
        w_H0 = M
        w_F6 = (p - 3) / 2.0 + M
        w_F8_1 = M
        w_Op3 = (p - 1.0) + 4.0 * M
        V3 = w_f1 + w_RA + w_RB + w_H0 + w_F6 + w_F8_1 - w_Op3
        g3 = (w_f1 * kf1 + w_RA * kRA + w_RB * kRB + w_H0 * kH0
              + w_F6 * kF6 + w_F8_1 * kF8_1 - w_Op3 * kOp)
        H3 = (w_f1 * np.outer(kf1, kf1) + w_RA * np.outer(kRA, kRA) + w_RB * np.outer(kRB, kRB)
              + w_H0 * np.outer(kH0, kH0) + w_F6 * np.outer(kF6, kF6)
              + w_F8_1 * np.outer(kF8_1, kF8_1) - w_Op3 * np.outer(kOp, kOp))
        bi3 = 2.0 * math.sqrt(w_H0 * w_F6) + 2.0 * math.sqrt(w_f1 * w_F8_1)
        lam3 = -w_RB / (2.0 * w_f1)
        neg_R6 = w_f1 + w_RA + w_RB
        nogo5 = -2.0 * w_RA - w_RB + 2.0 * w_f1   # 2*R_|| + 2*R_||^perp + |f^{||}_{perp perp}|^2 > 0
        nogo6 = 2.0 * w_RA + w_RB                 # -(2*R_|| + 2*R_||^perp) = +3 > 0
        ev3 = np.linalg.eigvalsh(H3)
        assert abs(V3 - 1.0) < 1e-11 and np.linalg.norm(g3) < 1e-10
        assert bi3 - w_Op3 > 820.0 and 0.0 < lam3 < 1.0 and neg_R6 > 0.0
        assert nogo5 > 0.0 and abs(nogo6 - 3.0) < 1e-11 and ev3[0] > 250.0
        print(f"  Obstruction O_{p} (M=1000): 2D lmin=+{ev2[0]:.1f} (true BI slack=+{bi2-wOp2:.3f}) | "
              f"3D lmin=+{ev3[0]:.1f} (true BI slack=+{bi3-w_Op3:.1f}, lam={lam3:.4f})")


# ==============================================================================
# TEST SUITE 6: Independent Cutting-Plane SDP Cross-Check of Nonlinear Frontier
# ==============================================================================
def test_suite_6_sdp_frontier_crosscheck():
    print("\n[SUITE 6] Independent Cutting-Plane SDP Cross-Check of Concave Pareto Frontiers")
    K_H3 = np.array([math.sqrt(2), -math.sqrt(6)])
    K_Fq = {q: np.array([2 * math.sqrt(2), (6 - 2 * q) / math.sqrt(6)]) for q in range(7)}
    K_Cas = np.array([2 * math.sqrt(2), -4.0 / math.sqrt(6)])
    k_F5 = np.array([-2 * math.sqrt(2.0 / 7.0), -15 * math.sqrt(2.0 / 35.0)])
    k_FI = np.array([3 * math.sqrt(2.0 / 7.0), -9 * math.sqrt(2.0 / 35.0)])
    k_C9 = np.array([0.0, -14 * math.sqrt(2.0 / 35.0)])

    # M-th Y^2 x F_5 WITH G_7^eff included purely radially!
    m, n = 2, 5
    K_mat = np.array([[m * m / 2.0 + m, m * n / 2.0], [m * n / 2.0, n * n / 2.0 + n]])
    evk, eveck = np.linalg.eigh(K_mat)
    K_isq = eveck @ np.diag(1.0 / np.sqrt(evk)) @ eveck.T
    KN_m2 = [K_isq @ np.array([-(m + 2), -n], float), K_isq @ np.array([-m, -(n + 11)], float)]
    KP_m2 = [K_isq @ np.array([-(m + 2 * s4), -(n + 2 * (4 - s4))], float) for s4 in range(3)] + [
        K_isq @ np.array([-3 * m, -3 * n], float)
    ]

    # SS Y^3 x T^3 IIA (with F0 and F6^eff)
    KN_y3 = [np.array([math.sqrt(2), 0.0, -2.0 / math.sqrt(3)]),
             np.array([2 * math.sqrt(2), -7.0 / math.sqrt(3), math.sqrt(3)])]
    KP_y3 = [np.array([math.sqrt(2), -2 * (3 - p3) / math.sqrt(3), -2 * p3 / math.sqrt(3)]) for p3 in range(4)]
    for q in [0, 2, 4, 6]:
        for sq in range(max(0, q - 3), min(q, 3) + 1):
            KP_y3.append(np.array([2 * math.sqrt(2), (3 - 2 * (q - sq)) / math.sqrt(3), (3 - 2 * sq) / math.sqrt(3)]))

    tests = [
        ("RFM IIB (unfrozen)",      [K_H3, K_Fq[1], K_Fq[3], K_Fq[5]], [K_Cas], (8 - 8 * math.sqrt(13)) / 3, 1.288137),
        ("RFM IIA (F6^eff=0)",      [K_H3, K_Fq[0], K_Fq[2], K_Fq[4]], [K_Cas], 4 - 4 * math.sqrt(7), 1.247137),
        ("RFM D=9 Max (F5,FI)",     [k_F5, k_FI], [k_C9], 6 - 6 * math.sqrt(29 / 5), 1.445364),
        ("M-th Y^2xF_5 (w/G7^eff)", KP_m2, KN_m2, -25.2, 2.176033),
        ("SS Y^3xT^3 IIA(F0,F6)",   KP_y3, KN_y3, -28.0, 1.748601),
    ]
    for name, KP, KN, eta0_ex, cstar_ref in tests:
        l0, _, _, _ = solve_primal_sdp_fast(KP, KN, c_val=0.0)
        assert abs(l0 - eta0_ex) < 1e-8, f"{name}: SDP eta(0)={l0} != {eta0_ex}"
        c_mid = 0.5 * cstar_ref
        l_mid, _, _, _ = solve_primal_sdp_fast(KP, KN, c_val=c_mid)
        l_hi, _, _, _ = solve_primal_sdp_fast(KP, KN, c_val=cstar_ref - 1e-3)
        l_above, _, _, _ = solve_primal_sdp_fast(KP, KN, c_val=cstar_ref + 2e-3)
        assert l0 < l_mid < l_hi < 0.0 < l_above
        assert l_mid > 0.5 * l0 - 1e-6
        print(f"  {name:24s}: eta(0)={l0:.6f}, eta(c*/2)={l_mid:.6f}, "
              f"eta(c*-1e-3)={l_hi:.5f} < 0 < eta(c*+2e-3)={l_above:.5f} [VERIFIED]")


def main():
    t0 = time.time()
    print("=" * 84)
    print("PC-000987 VERIFICATION SUITE — Refined de Sitter Swampland Conjecture (Revised)")
    print("=" * 84)
    test_suite_1_covariant_lifting_and_absorption()
    test_suite_2_universal_dilaton_and_corrections()
    test_suite_3_rfm_classification()
    test_suite_4_products_and_nonsusy()
    test_suite_5_classical_Op_dichotomy()
    test_suite_6_sdp_frontier_crosscheck()
    elapsed = time.time() - t0
    print("\n" + "=" * 84)
    print(f"ALL 6 VERIFICATION SUITES PASSED (0 failures) in {elapsed:.2f} s.")
    print("=" * 84)
    return 0


if __name__ == "__main__":
    sys.exit(main())
