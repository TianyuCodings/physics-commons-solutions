#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-3739 (PC-003739, issue #11752):
  Universality classes of the continuum massless chiral phase transition
  across the Columbia plot.

Requirements: Python 3 stdlib + numpy + scipy ONLY. No network, no external files.
Reproduces and asserts every numerical claim in SOLUTION.md across all four
three-dimensional investigations (scoped strictly to each scheme and truncation):
  [1] 6-loop 3D MSbar (without eps-expansion, both div_xi=True and div_xi=False,
      exact conformal-Borel parameter-shift identity, positive-control calibration
      on U(8)xU(2) and U(6)xU(2), and independent PBL cross-checks) + 6-to-10-loop
      fixed-dimension MZM (benchmarked against Butti-Pelissetto-Vicari hep-ph/0307036
      and Ribeca 2610.39307) + tau^9 pseudo-epsilon resummation of n^+(m, 3).
  [2] Machine-precision 3D Litim LPA/LPA' FRG truncation audit of Fejos (2201.07909)
      and Fejos-Hatsuda (2404.00554) O(Phi^6) fixed points (Schur-complement full-space
      stability, complex eigenvalues vs Grahl 1410.0985, rank-1 global vacuum of V_*,
      LPA' eta continuation, O(Phi^8) homotopy breakdown, global ODE shooting &
      chiral-minimum multi-start search).
  [3] Exact symbolic 5-loop (2+eps)D SU(2)_0 [= O(4)/O(3) NLSM] operator dimensions
      and Pade-Borel / Borel-Leroy resummations (2612.12675, 2603.09977).
  [4] 18-mode N_f = 2+1 3D Litim LPA FRG demonstration of strange-mode decoupling,
      exact 9-fold strange Goldstone Ward identity, KMT anomaly transmission
      Delta M^2_{U(1)_A} = 2 c_3 x_s (conditional universality argument -> 3D O(4)
      for 0 < m_s < infty when continuous and c_3 != 0, vs c_3 = 0 control), and
      universal strange-mass crossover scaling phi_s = beta_3 * delta_3.
"""

import base64
import json
import math
import os
import time
import zlib
from fractions import Fraction

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize, root
from scipy.special import gammaln, zeta

# ==============================================================================
# EMBEDDED EXACT PERTURBATIVE COEFFICIENTS (from 2104.12195 & 2610.39307 anc/)
#   - msbar6: 6-loop MSbar RG functions in Pelissetto-Vicari (1309.5446) (u,v)
#             normalization for U(2)xU(2), U(3)xU(3), U(6)xU(2), U(8)xU(2)
#   - mzm10 : 10-loop fixed-dim MZM beta functions for U(2)xU(2), U(3)xU(3)
#   - peps  : 10-loop (tau^9) pseudo-epsilon series for n^+(2,3), n^+(3,3)
# ==============================================================================
_EMBEDDED_B64 = (
    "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"
    "/nyi53R5qBWiTjjoWuNYMya4JkLq/wGy+2N/"
)

DATA = json.loads(zlib.decompress(base64.b64decode(_EMBEDDED_B64)).decode("ascii"))

# Precomputed quadrature nodes (64-pt Gauss-Legendre on [0,1] & Gauss-Laguerre)
_GL_X, _GL_W = np.polynomial.legendre.leggauss(64)
_W_NODES = 0.5 * (_GL_X + 1.0)
_W_WEIGHTS = 0.5 * _GL_W
_OMW = 1.0 - _W_NODES
_W_TBASE = 4.0 * _W_NODES / (_OMW * _OMW)
_W_DTBASE = 4.0 * (1.0 + _W_NODES) / (_OMW ** 3)
_LAG_T, _LAG_W = np.polynomial.laguerre.laggauss(64)

C0_LITIM = 1.0 / (6.0 * np.pi**2)
SQRT2 = math.sqrt(2.0)
INV_SQRT2 = 1.0 / SQRT2

# Cache conformal-Borel quadrature-folded linear kernels Q[(K, b, alpha)] of shape (64, K+1)
_CB_Q_CACHE = {}


def _get_cb_Q(K, b, alpha):
    key = (K, float(b), float(alpha))
    Q = _CB_Q_CACHE.get(key)
    if Q is not None:
        return Q
    ks = np.arange(K + 1, dtype=float)
    inv_gam = np.exp(-gammaln(ks + b + 1.0))
    M = np.zeros((K + 1, K + 1))
    for m in range(K + 1):
        p = alpha - 2.0 * m
        coeff = 1.0
        M[m, m] = inv_gam[m]
        for r in range(1, K - m + 1):
            coeff *= (r - 1.0 - p) / r
            M[m + r, m] = inv_gam[m] * coeff
    omw_pow = _OMW ** (-alpha)
    w_pows = np.vander(_W_NODES, N=K + 1, increasing=True)  # (64, K+1)
    P = (w_pows * omw_pow[:, None]) @ M  # (64, K+1)
    w_fac = _W_WEIGHTS * _W_DTBASE * (_W_TBASE ** b)
    Q = (w_fac[:, None] * P) * (4.0 ** ks)[None, :]
    _CB_Q_CACHE[key] = Q
    return Q


# ==============================================================================
# SECTION 1: 6-LOOP 3D MSbar (WITHOUT EPS-EXPANSION) & 10-LOOP MZM ANALYSIS
# ==============================================================================
def _terms_to_dict(terms):
    return {(int(i), int(j)): float(v) for i, j, v in terms}


class FastPoly2D:
    """Fast exact matrix evaluator for homogeneous-degree ray projections F_d = sum_{i+j=d} c_{ij} u^i v^j."""
    def __init__(self, terms, max_deg):
        self.max_deg = max_deg
        self.C = np.zeros((max_deg + 1, max_deg + 1))
        self.Cr = np.zeros((max_deg + 1, max_deg + 1))  # indexed by (d, j) for |u| > |v|
        for i, j, c in terms:
            ii, jj = int(i), int(j)
            d = ii + jj
            if d <= max_deg:
                self.C[d, ii] += float(c)
                self.Cr[d, jj] += float(c)

    def ray_coeffs(self, u, v, deg):
        ks = np.arange(deg + 1, dtype=float)
        if abs(v) >= abs(u) and v != 0.0:
            r = u / v
            return (self.C[:deg + 1, :deg + 1] @ (r ** ks)) * (v ** ks)
        if u != 0.0:
            r = v / u
            return (self.Cr[:deg + 1, :deg + 1] @ (r ** ks)) * (u ** ks)
        out = np.zeros(deg + 1)
        out[0] = self.C[0, 0]
        return out


def conformal_borel_eval(F, a_q, b, alpha):
    if a_q <= 1e-12:
        return np.nan
    K = len(F) - 1
    Q = _get_cb_Q(K, b, alpha)
    t = _W_TBASE / a_q
    ev = np.zeros_like(t)
    mask = t < 700.0
    ev[mask] = np.exp(-t[mask])
    p_inv = (1.0 / a_q) ** (b + 1.0 + np.arange(K + 1, dtype=float))
    return float(((ev @ Q) * p_inv) @ F)


def conformal_borel_pair(Fu, Fv, a_q, b, Q):
    if a_q <= 1e-12:
        return np.nan, np.nan
    t = _W_TBASE / a_q
    ev = np.zeros_like(t)
    mask = t < 700.0
    ev[mask] = np.exp(-t[mask])
    p_inv = (1.0 / a_q) ** (b + 1.0 + np.arange(len(Fu), dtype=float))
    ker = (ev @ Q) * p_inv
    return float(ker @ Fu), float(ker @ Fv)


def pade_coeffs(c, m, n):
    if n == 0:
        return np.array(c[:m + 1], dtype=float), np.array([1.0])
    A = np.zeros((n, n))
    rhs = np.zeros(n)
    for i in range(n):
        k = m + 1 + i
        rhs[i] = -c[k]
        for j in range(n):
            idx = k - 1 - j
            A[i, j] = c[idx] if idx >= 0 else 0.0
    try:
        q_tail = np.linalg.solve(A, rhs)
    except np.linalg.LinAlgError:
        return None, None
    Q = np.concatenate([[1.0], q_tail])
    P = np.zeros(m + 1)
    for k in range(m + 1):
        for j in range(min(k, n) + 1):
            P[k] += Q[j] * c[k - j]
    return P, Q


def pbl_eval(F, m, n, b_leroy=0.0):
    K = m + n
    B = np.array([F[k] / math.gamma(k + b_leroy + 1.0) for k in range(K + 1)])
    P, Q = pade_coeffs(B, m, n)
    if P is None:
        return np.nan, True
    poles = np.roots(Q[::-1]) if n > 0 else np.array([])
    if any((abs(p.imag) < 1e-5 and p.real > 0.0) for p in poles):
        return np.nan, True
    num = np.polyval(P[::-1], _LAG_T)
    den = np.polyval(Q[::-1], _LAG_T)
    return float(np.dot(_LAG_W, (_LAG_T ** b_leroy) * (num / den))), False


def load_msbar_model(key):
    raw = DATA["msbar6"][key]
    bu = FastPoly2D(raw["bu"], 7)
    bv = FastPoly2D(raw["bv"], 7)
    ep = FastPoly2D(raw["eta"], 6)
    mrg_terms = [(0, 0, 2.0)] + [(int(i), int(j), float(v)) for i, j, v in raw["mrg"]]
    inv_nu = FastPoly2D(mrg_terms, 6)
    return bu, bv, ep, inv_nu


def run_investigation_1():
    print("=" * 78)
    print("INVESTIGATION 1: 6-LOOP 3D MSbar (NO eps-EXP) & 10-LOOP MZM + tau^9 n^+")
    print("=" * 78)

    # 1.1 Exact benchmarks: (a) 6L MSbar vs PV13 (1309.5446 App. A.2), (b) MZM vs BPV03 (hep-ph/0307036)
    bu2_d = _terms_to_dict(DATA["msbar6"]["2x2"]["bu"])
    bv2_d = _terms_to_dict(DATA["msbar6"]["2x2"]["bv"])
    ep2_d = _terms_to_dict(DATA["msbar6"]["2x2"]["eta"])
    assert abs(bu2_d[(1, 0)] - (-1.0)) < 1e-14
    assert abs(bu2_d[(2, 0)] - 4.0) < 1e-14
    assert abs(bu2_d[(1, 1)] - 4.0) < 1e-14
    assert abs(bu2_d[(0, 2)] - 1.5) < 1e-14
    assert abs(bv2_d[(1, 1)] - 3.0) < 1e-14
    assert abs(bv2_d[(0, 2)] - 2.0) < 1e-14
    assert abs(bu2_d[(3, 0)] - (-7.125)) < 1e-14
    assert abs(ep2_d[(2, 0)] - 0.3125) < 1e-14

    bu3_m = _terms_to_dict(DATA["mzm10"]["3x3"]["bu"])
    bv3_m = _terms_to_dict(DATA["mzm10"]["3x3"]["bv"])
    N3, D3 = 3, 13
    assert abs(bu3_m[(1, 0)] - (-1.0)) < 1e-14 and abs(bu3_m[(2, 0)] - 1.0) < 1e-14
    assert abs(bu3_m[(1, 1)] - 4.0 * N3 / D3) < 1e-14 and abs(bu3_m[(0, 2)] - 3.0 / D3) < 1e-14
    assert abs(bu3_m[(3, 0)] - (-(190 + 82 * N3**2) / (27 * D3**2))) < 1e-14
    assert abs(bv3_m[(1, 1)] - 6.0 / D3) < 1e-14 and abs(bv3_m[(0, 2)] - 2.0 * N3 / D3) < 1e-14
    b40_bpv = (99.8202086 + 79.8954292 * N3**2 + 16.4329798 * N3**4 + 0.674471379 * N3**6) / (D3**4)
    b70_bpv = (-16956.2524 - 18511.7426 * N3**2 - 6735.47522 * N3**4 - 924.744197 * N3**6
               - 32.1576679 * N3**8 + 0.314797775 * N3**10 + 0.0117120916 * N3**12) / (D3**7)
    rel_3l = abs(bu3_m[(4, 0)] - b40_bpv) / abs(b40_bpv)
    rel_6l = abs(bu3_m[(7, 0)] - b70_bpv) / abs(b70_bpv)
    assert rel_3l < 1e-6 and rel_6l < 5e-6
    print("[1.1] Benchmarks: 6L MSbar vs PV13 (1309.5446) < 1e-14; MZM N_f=3 vs BPV03 (hep-ph/0307036)")
    print(f"      1L-2L exact < 1e-14, 3L bu(4,0) rel={rel_3l:.2e}, 6L bu(7,0) rel={rel_6l:.2e}.")

    # 1.2 Exact conformal-Borel parameter-shift identity + 3D O(8) benchmark
    bu2, bv2, ep2, inv_nu2 = load_msbar_model("2x2")
    max_shift_diff = 0.0
    aq_t = 0.75 * max(-0.55 + 1.22, -0.55 + 0.61)
    for L in (4, 5, 6):
        Fu = bu2.ray_coeffs(-0.55, 1.22, L + 1)
        for b in (0.0, 5.0, 9.0):
            for alpha in (0.0, 2.0, 4.0):
                d_val = abs(conformal_borel_eval(Fu, aq_t, b, alpha)
                            - conformal_borel_eval(Fu[1:], aq_t, b + 1.0, alpha - 2.0))
                max_shift_diff = max(max_shift_diff, d_val)
    assert max_shift_diff < 1e-14
    print(f"\n[1.2] Exact conformal-Borel shift identity F_full(b,alpha) == F_div(b+1,alpha-2): max|diff|={max_shift_diff:.2e}")
    print("      Benchmark: 3D O(8) (v=0) in 3D MSbar without eps-expansion:")
    for L in (4, 5, 6):
        us_l, nu_l, et_l, om_l = [], [], [], []
        for b in (4.0, 5.0, 6.0, 7.0, 8.0):
            for alpha in (0.0, 1.0, 2.0):
                def f_o8(u):
                    if u <= 0.05:
                        return 1.0
                    return conformal_borel_eval(bu2.ray_coeffs(u, 0.0, L + 1), 0.75 * u, b, alpha)
                u_s = brentq(f_o8, 0.15, 0.75, xtol=1e-10)
                om = (f_o8(u_s + 1e-5) - f_o8(u_s - 1e-5)) / 2e-5
                et = conformal_borel_eval(ep2.ray_coeffs(u_s, 0.0, L), 0.75 * u_s, b, alpha)
                inu = conformal_borel_eval(inv_nu2.ray_coeffs(u_s, 0.0, L), 0.75 * u_s, b, alpha)
                us_l.append(u_s); nu_l.append(1.0 / inu); et_l.append(et); om_l.append(om)
        print(f"        L={L}: u*={np.mean(us_l):.4f}({np.std(us_l):.4f}), "
              f"nu={np.mean(nu_l):.4f}({np.std(nu_l):.4f}), "
              f"eta={np.mean(et_l):.4f}({np.std(et_l):.4f}), "
              f"omega={np.mean(om_l):.4f}({np.std(om_l):.4f})")
        if L == 6:
            assert 0.83 < np.mean(nu_l) < 0.87 and 0.024 < np.mean(et_l) < 0.035

    # 1.3 Single-point PV13 parameter test (b=5, alpha_u=2, alpha_v=1) in BOTH conventions
    print("\n[1.3] U(2)xU(2) u2u2pv at single PV13 parameter point (b=5, alpha_u=2, alpha_v=1):")
    pv_status = {}
    for div_xi in (True, False):
        lbl = "div_xi=True (beta/xi)" if div_xi else "div_xi=False (full beta == div_xi at b=6,au=0,av=-1)"
        print(f"  Convention: {lbl}")
        for L in (4, 5, 6):
            def f_pv(xy):
                u, v = xy
                qm = max(u + v, u + 0.5 * v)
                if qm <= 1e-3:
                    return [100.0, 100.0]
                aq = 0.75 * qm
                Fu = bu2.ray_coeffs(u, v, L + 1)
                Fv = bv2.ray_coeffs(u, v, L + 1)
                if div_xi:
                    return [conformal_borel_eval(Fu[1:], aq, 5.0, 2.0),
                            conformal_borel_eval(Fv[1:], aq, 5.0, 1.0)]
                return [conformal_borel_eval(Fu, aq, 5.0, 2.0),
                        conformal_borel_eval(Fv, aq, 5.0, 1.0)]
            sol = root(f_pv, [-0.55, 1.22], method="hybr", tol=1e-10)
            ok = sol.success and np.linalg.norm(f_pv(sol.x)) < 1e-6 and (-2.0 < sol.x[0] < -0.05) and (0.1 < sol.x[1] < 3.5)
            pv_status[(div_xi, L)] = ok
            if ok:
                us, vs = sol.x
                aq = 0.75 * max(us + vs, us + 0.5 * vs)
                et = conformal_borel_eval(ep2.ray_coeffs(us, vs, L), aq, 5.0, 1.5)
                inu = conformal_borel_eval(inv_nu2.ray_coeffs(us, vs, L), aq, 5.0, 1.5)
                print(f"    L={L}: u*={us:+.4f}, v*={vs:+.4f}, nu={1.0/inu:.4f}, eta={et:.4f}")
                if div_xi and L == 5:
                    assert abs(us - (-0.5496)) < 0.005 and abs(vs - 1.1937) < 0.005
            else:
                print(f"    L={L}: NONE (absent at this parameter choice)")
    assert (not pv_status[(True, 4)]) and pv_status[(True, 5)] and (not pv_status[(True, 6)])
    assert pv_status[(False, 4)] and pv_status[(False, 5)] and pv_status[(False, 6)]

    # 1.4 Full 169-pair 3D MSbar conformal-Borel scan in BOTH div_xi=True and div_xi=False
    print("\n[1.4] 169-pair 3D MSbar conformal-Borel scan (BOTH div_xi=True and div_xi=False) & Ribeca (4,5,6) score:")
    bs = np.arange(0.0, 13.0, 1.0)
    alphas = np.arange(-2.0, 11.0, 1.0)

    def scan_msbar_169(key, m, n, label, div_xi, starts, window, orders=(4, 5, 6)):
        bu, bv, ep, inv_nu = load_msbar_model(key)
        p_min = min(m, n)
        umin, umax, vmin, vmax = window
        print(f"\n  --- {label} | div_xi={div_xi} (m={m}, n={n}) ---")
        res_by_L = {}
        for L in orders:
            grid_sol = {}
            K_cb = L if div_xi else L + 1
            for ib, b in enumerate(bs):
                for ia, alpha in enumerate(alphas):
                    Q_cb = _get_cb_Q(K_cb, b, alpha)
                    def f_b(xy):
                        u, v = xy
                        qm = max(u + v, u + v / p_min)
                        if qm <= 1e-3:
                            return [100.0, 100.0]
                        aq = 0.75 * qm
                        Fu = bu.ray_coeffs(u, v, L + 1)
                        Fv = bv.ray_coeffs(u, v, L + 1)
                        if div_xi:
                            Fu, Fv = Fu[1:], Fv[1:]
                        ru, rv = conformal_borel_pair(Fu, Fv, aq, b, Q_cb)
                        return [ru, rv]
                    for st in starts:
                        sol = root(f_b, st, method="hybr", tol=1e-9, options={"maxfev": 150})
                        if not sol.success:
                            continue
                        us, vs = sol.x
                        if not (umin <= us <= umax and vmin <= vs <= vmax):
                            continue
                        if np.linalg.norm(f_b([us, vs])) > 1e-6:
                            continue
                        eps_d = 1e-5
                        J = np.zeros((2, 2))
                        for j in range(2):
                            dp = np.zeros(2); dp[j] = eps_d
                            J[:, j] = (np.array(f_b([us, vs] + dp)) - np.array(f_b([us, vs] - dp))) / (2.0 * eps_d)
                        eigs = np.linalg.eigvals(J)
                        if np.all(eigs.real > 0):
                            q1, q2 = us + vs, us + vs / p_min
                            qm = max(q1, q2)
                            rho = min(q1, q2) / qm
                            aq = 0.75 * qm
                            et = conformal_borel_eval(ep.ray_coeffs(us, vs, L), aq, b, alpha)
                            inu = conformal_borel_eval(inv_nu.ray_coeffs(us, vs, L), aq, b, alpha)
                            nu = 1.0 / inu if (np.isfinite(inu) and inu > 0.1) else np.nan
                            is_focus = bool(abs(eigs[0].imag) > 1e-4)
                            grid_sol[(ib, ia)] = (us, vs, rho, nu, et, is_focus)
                            break
            res_by_L[L] = grid_sol
            ns = len(grid_sol)
            if ns > 0:
                us_a = np.array([v[0] for v in grid_sol.values()])
                vs_a = np.array([v[1] for v in grid_sol.values()])
                rh_a = np.array([v[2] for v in grid_sol.values()])
                nu_a = np.array([v[3] for v in grid_sol.values() if np.isfinite(v[3])])
                et_a = np.array([v[4] for v in grid_sol.values() if np.isfinite(v[4])])
                nf = sum(1 for v in grid_sol.values() if v[5])
                phys = sum(1 for (ib, ia) in grid_sol if 3 <= bs[ib] <= 9 and 0 <= alphas[ia] <= 5)
                print(f"    L={L}: STABLE={ns:3d}/169 ({100*ns/169:5.1f}%), phys(42)={phys:2d}/42, focus={nf:3d} | "
                      f"u*={np.median(us_a):+.4f}, v*={np.median(vs_a):+.4f}, rho={np.median(rh_a):+.3f} | "
                      f"nu={np.median(nu_a):.4f}, eta={np.median(et_a):.4f}")
            else:
                print(f"    L={L}: STABLE=  0/169 (  0.0%)")

        best_score, best_pair = np.inf, None
        for ib in range(1, len(bs) - 1):
            for ia in range(1, len(alphas) - 1):
                ok = True
                p4, p5, p6 = [], [], []
                for db in (-1, 0, 1):
                    for da in (-1, 0, 1):
                        k = (ib + db, ia + da)
                        if k not in res_by_L[4] or k not in res_by_L[5] or k not in res_by_L[6]:
                            ok = False; break
                        p4.append(res_by_L[4][k][:2]); p5.append(res_by_L[5][k][:2]); p6.append(res_by_L[6][k][:2])
                    if not ok: break
                if not ok: continue
                p4, p5, p6 = np.array(p4), np.array(p5), np.array(p6)
                delta = max(np.max(np.linalg.norm(p6 - p5, axis=1)), np.max(np.linalg.norm(p5 - p4, axis=1)))
                sigma = 0.5 * max(np.ptp(p6[:, 0]), np.ptp(p6[:, 1]))
                if delta + sigma < best_score:
                    best_score = delta + sigma
                    best_pair = (ib, ia, delta, sigma)
        if best_pair is not None:
            ib, ia, delta, sigma = best_pair
            print(f"    >> Ribeca (4,5,6) score={best_score:.4f} (d={delta:.4f}, s={sigma:.4f}) at (b={bs[ib]:.0f}, alpha={alphas[ia]:.0f})")
            for L in (4, 5, 6):
                u_, v_, r_, nu_, et_, foc_ = res_by_L[L][(ib, ia)]
                print(f"       L={L}: u*={u_:+.4f}, v*={v_:+.4f}, rho={r_:+.3f}, nu={nu_:.4f}, eta={et_:.4f}, focus={foc_}")
        else:
            print("    >> Ribeca (4,5,6): NOT SELECTED (no 3x3 stable neighborhood)")
        return res_by_L, best_score

    scores = {}
    for div_xi in (True, False):
        r8, s8 = scan_msbar_169("8x2", 2, 8, "U(8)xU(2) positive control", div_xi, [(-0.04, 0.25)], (-0.5, 0.5, 0.05, 1.0), (4, 5, 6))
        r6, s6 = scan_msbar_169("6x2", 2, 6, "U(6)xU(2) positive control", div_xi, [(-0.08, 0.35)], (-0.5, 0.5, 0.05, 1.2), (4, 5, 6))
        r2, s2 = scan_msbar_169("2x2", 2, 2, "U(2)xU(2) u2u2pv (v>0)", div_xi, [(-0.55, 1.22), (-0.75, 1.65)], (-2.0, -0.02, 0.1, 3.5), (4, 5, 6))
        r3, s3 = scan_msbar_169("3x3", 3, 3, "U(3)xU(3) chiral (v>0)", div_xi, [(-0.35, 0.90), (-0.60, 1.50), (-0.20, 0.60)], (-2.5, 0.5, 0.05, 4.0), (3, 4, 5, 6))
        scores[div_xi] = (s8, s6, s2, s3)
        # Positive controls ALSO drop from odd L=5 to even L=6 (parity oscillation in 3D MSbar)
        assert len(r8[6]) < len(r8[5]) and len(r6[6]) < len(r6[5])
        assert s8 < 0.02 and s6 < 0.025 and s2 > 0.50 and s2 / s8 > 50.0
        assert len(r3[6]) == 0 and not np.isfinite(s3)
    # Exact shift invariance of interior optimal Ribeca (4,5,6) scores
    assert abs(scores[True][0] - scores[False][0]) < 1e-6
    assert abs(scores[True][2] - scores[False][2]) < 1e-6

    # 1.5 Independent Pade-Borel-Leroy (PBL) cross-check in BOTH conventions
    print("\n[1.5] Independent Pade-Borel-Leroy (PBL) cross-check in 3D MSbar (BOTH div_xi=True and False):")
    for div_xi in (True, False):
        print(f"  === PBL convention: div_xi={div_xi} ===")
        pades_cfg = [(4, [(3, 1)]), (5, [(3, 2)]), (6, [(4, 2), (3, 3), (2, 4)])] if div_xi else \
                    [(4, [(4, 1)]), (5, [(4, 2)]), (6, [(5, 2), (4, 3), (3, 4)])]
        for key, label, st, win in [
            ("8x2", "U(8)xU(2) control", (-0.04, 0.25), (-0.5, 0.5, 0.05, 1.0)),
            ("6x2", "U(6)xU(2) control", (-0.08, 0.35), (-0.5, 0.5, 0.05, 1.2)),
            ("2x2", "U(2)xU(2) u2u2pv",  (-0.55, 1.22), (-2.0, -0.02, 0.1, 3.5)),
            ("3x3", "U(3)xU(3) v>0",     (-0.35, 0.90), (-2.5, 0.5, 0.05, 4.0)),
        ]:
            bu, bv, _, _ = load_msbar_model(key)
            umin, umax, vmin, vmax = win
            print(f"  --- PBL: {label} ---")
            for L, pades in pades_cfg:
                for pm, pn in pades:
                    ok_pts = []
                    for b in (0.0, 2.0, 4.0, 6.0, 8.0, 10.0):
                        def f_pbl(xy):
                            u, v = xy
                            Fu = bu.ray_coeffs(u, v, L + 1)
                            Fv = bv.ray_coeffs(u, v, L + 1)
                            if div_xi:
                                Fu, Fv = Fu[1:], Fv[1:]
                            vu, pu = pbl_eval(Fu, pm, pn, b)
                            vv, pv = pbl_eval(Fv, pm, pn, b)
                            if pu or pv or not np.isfinite(vu) or not np.isfinite(vv):
                                return [100.0, 100.0]
                            return [vu, vv]
                        sol = root(f_pbl, st, method="hybr", tol=1e-10, options={"maxfev": 150})
                        if not sol.success: continue
                        us, vs = sol.x
                        if not (umin <= us <= umax and vmin <= vs <= vmax): continue
                        if np.linalg.norm(f_pbl([us, vs])) > 1e-6: continue
                        eps_d = 1e-5; J = np.zeros((2, 2))
                        for j in range(2):
                            dp = np.zeros(2); dp[j] = eps_d
                            J[:, j] = (np.array(f_pbl([us, vs] + dp)) - np.array(f_pbl([us, vs] - dp))) / (2.0 * eps_d)
                        if np.all(np.linalg.eigvals(J).real > 0):
                            ok_pts.append((us, vs))
                    if ok_pts:
                        um = np.median([p[0] for p in ok_pts]); vm = np.median([p[1] for p in ok_pts])
                        print(f"    L={L} [{pm}/{pn}]: {len(ok_pts)}/6 pole-free stable | median (u*,v*)=({um:+.4f}, {vm:+.4f})")
                    else:
                        print(f"    L={L} [{pm}/{pn}]: 0/6 pole-free stable")
                    diag_6 = (3, 3) if div_xi else (4, 3)
                    off_6 = ((4, 2), (2, 4)) if div_xi else ((5, 2), (3, 4))
                    if key == "8x2" and L == 6 and (pm, pn) in off_6:
                        assert len(ok_pts) == 0  # Explicitly verify off-diagonal 6L gives 0/6 even on positive control!
                    if key == "8x2" and L == 6 and (pm, pn) == diag_6:
                        assert len(ok_pts) == 4
                    if key == "2x2" and L == 6 and (pm, pn) == diag_6:
                        assert len(ok_pts) <= 1
                    if key == "3x3" and L in (5, 6):
                        assert len(ok_pts) == 0

    # 1.6 6-to-10-loop fixed-dim MZM 169-pair scan (rho > -1, warm + multi-start, enlarged U(3)xU(3) window)
    A_INST_3D = 113.3835078
    print(f"\n[1.6] 6-to-10-loop fixed-dim MZM 169-pair scan (A={A_INST_3D:.4f}, rho>-1, multi-start):")
    for key, m_val, label, starts, win in [
        ("2x2", 2, "U(2)xU(2) u2u2pv [Benchmark vs Ribeca 128,94,53,30,1]",
         [(-3.4, 5.3), (-4.0, 6.0), (-2.8, 4.7), (-4.8, 6.9), (-3.0, 6.5)], (-6.5, -1.5, 3.5, 9.0)),
        ("3x3", 3, "U(3)xU(3) vbar>0 [Enlarged box ubar in [-10,4], vbar in [0.2,16]]",
         [(-1.5, 3.0), (-3.0, 5.0), (-5.0, 8.0), (1.0, 2.0), (-0.5, 1.5), (-7.0, 12.0)], (-10.0, 4.0, 0.2, 16.0)),
    ]:
        bu = FastPoly2D(DATA["mzm10"][key]["bu"], 11)
        bv = FastPoly2D(DATA["mzm10"][key]["bv"], 11)
        umin, umax, vmin, vmax = win
        print(f"  --- {label} ---")
        counts = []
        prev_sol = {}
        for L in (6, 7, 8, 9, 10):
            pts, rhos = [], []
            cur_sol = {}
            for ib, b in enumerate(bs):
                for ia, alpha in enumerate(alphas):
                    Q_mzm = _get_cb_Q(L + 1, b, alpha)
                    def f_mzm(xy):
                        ub, vb = xy
                        u = 3.0 * ub / (m_val * m_val + 4.0)
                        v = 3.0 * vb / (m_val * m_val + 4.0)
                        qm = max(u + v, u + v / m_val)
                        if qm <= 1e-4:
                            return [100.0, 100.0]
                        aq = (8.0 * math.pi / A_INST_3D) * qm
                        Fu = bu.ray_coeffs(ub, vb, L + 1)
                        Fv = bv.ray_coeffs(ub, vb, L + 1)
                        ru, rv = conformal_borel_pair(Fu, Fv, aq, b, Q_mzm)
                        return [ru, rv]
                    st_list = ([prev_sol[(ib, ia)]] if (ib, ia) in prev_sol else []) + starts
                    for st in st_list:
                        sol = root(f_mzm, st, method="hybr", tol=1e-9, options={"maxfev": 150})
                        if not sol.success: continue
                        us, vs = sol.x
                        if not (umin <= us <= umax and vmin <= vs <= vmax): continue
                        if np.linalg.norm(f_mzm([us, vs])) > 1e-6: continue
                        u = 3.0 * us / (m_val * m_val + 4.0)
                        v = 3.0 * vs / (m_val * m_val + 4.0)
                        q1, q2 = u + v, u + v / m_val
                        rho = min(q1, q2) / max(q1, q2)
                        if rho <= -1.0:
                            continue
                        eps_d = 1e-5; J = np.zeros((2, 2))
                        for j in range(2):
                            dp = np.zeros(2); dp[j] = eps_d
                            J[:, j] = (np.array(f_mzm([us, vs] + dp)) - np.array(f_mzm([us, vs] - dp))) / (2.0 * eps_d)
                        if np.all(np.linalg.eigvals(J).real > 0):
                            rhos.append(rho)
                            pts.append((us, vs))
                            cur_sol[(ib, ia)] = (us, vs)
                            break
            prev_sol = cur_sol
            counts.append(len(pts))
            if pts:
                pa = np.array(pts)
                print(f"    L={L:2d}: STABLE={len(pts):3d}/169 ({100*len(pts)/169:5.1f}%) | "
                      f"ubar*={np.median(pa[:,0]):+.3f}, vbar*={np.median(pa[:,1]):+.3f}, rho={np.median(rhos):+.3f}")
            else:
                print(f"    L={L:2d}: STABLE=  0/169 (  0.0%)")
        if key == "2x2":
            assert counts[0] == 128 and counts[1] == 94 and 48 <= counts[2] <= 55 and 28 <= counts[3] <= 32 and counts[4] == 1
        if key == "3x3":
            assert all(c == 0 for c in counts)

    print("\n[1.7] 10-loop (tau^9) pseudo-epsilon resummation of marginal flavor number n^+(m, 3):")
    for key, m_val in [("unum2", 2), ("unum3", 3)]:
        taus = DATA["peps"][key]
        c = np.array([t[0] for t in taus])
        for K in (6, 7, 8, 9):
            vals = []
            for M in range(K // 2 - 1, K // 2 + 2):
                N = K - M
                if N < 1 or M < 1: continue
                for b in (0.0, 1.0, 2.0, 3.0):
                    v, bad = pbl_eval(c[:K + 1], M, N, b)
                    if not bad and np.isfinite(v) and 0 < v < 30:
                        vals.append(v)
            print(f"  n^+({m_val},3) K={K}: partial_sum={np.sum(c[:K+1]):.4f} | PBL ({len(vals):2d}): median={np.median(vals):.4f} +/- {np.std(vals):.4f}")
            if K == 8:
                assert np.median(vals) > m_val + 2.0


# ==============================================================================
# SECTION 2: 3D LITIM LPA/LPA' FRG TRUNCATION AUDIT OF FEJOS-HATSUDA (2404.00554)
# ==============================================================================
def ps_mul(a, b):
    M = len(a) - 1
    out = np.zeros(M + 1)
    for i in range(M + 1):
        if a[i] != 0.0:
            out[i:] += a[i] * b[:M + 1 - i]
    return out


def ps_inv(a):
    M = len(a) - 1
    inv = np.zeros(M + 1)
    inv[0] = 1.0 / a[0]
    for k in range(1, M + 1):
        inv[k] = -np.dot(a[1:k + 1], inv[k - 1::-1]) * inv[0]
    return inv


def ps_div(num, den):
    return ps_mul(num, ps_inv(den))


def ps_mat_inv_trace(Mat):
    Nf = Mat.shape[0]
    M = Mat.shape[2] - 1
    X = np.zeros((Nf, Nf, M + 1))
    X0 = np.linalg.inv(Mat[:, :, 0])
    X[:, :, 0] = X0
    for k in range(1, M + 1):
        acc = np.zeros((Nf, Nf))
        for j in range(1, k + 1):
            acc += Mat[:, :, j] @ X[:, :, k - j]
        X[:, :, k] = -X0 @ acc
    return np.einsum("aak->k", X)


def fejos_eq4_betas(Nf, m2, g1, g2, l1, l2, g3):
    pi2 = np.pi**2
    d1 = 1.0 + m2
    bm2 = -2*m2 - 2*(g1*Nf*(Nf**2+1) + g2*(Nf**2-1))/(3*pi2*Nf*d1**2)
    bg1 = (-g1 + 4*(g1**2*Nf**2*(Nf**2+4) + 2*g1*g2*Nf*(Nf**2-1) + 2*g2**2*(Nf**2-1))/(3*pi2*Nf**2*d1**3)
           - (3*l1*Nf*(Nf**2+2) + 2*l2*(Nf**2-1))/(3*pi2*Nf*d1**2))
    bg2 = (-g2 + 8*(3*g1*g2*Nf + g2**2*(Nf**2-3))/(3*pi2*Nf*d1**3)
           - (3*g3*(Nf**2-4) + l2*Nf*(Nf**2+4))/(3*pi2*Nf*d1**2))
    bl1 = (4*(g1*Nf**2*(3*l1*Nf*(Nf**2+7) + 2*l2*(Nf**2-1)) + g2*Nf*(Nf**2-1)*(3*Nf*l1 + 4*l2))/(3*pi2*Nf**3*d1**3)
           - 4*(2*g1**3*Nf**3*(Nf**2+13) + 6*g1**2*g2*Nf**2*(Nf**2-1) + 12*g1*g2**2*Nf*(Nf**2-1) + 8*g2**3*(Nf**2-1))/(3*pi2*Nf**3*d1**4))
    bl2 = (4*(g1*Nf*(l2*Nf*(Nf**2+19) + 3*g3*(Nf**2-4)) + g2*(15*g3*(Nf**2-4) + Nf*(18*l1*Nf + l2*(5*Nf**2-1))))/(3*pi2*Nf**2*d1**3)
           - 4*(72*Nf**2*g1**2*g2 + 6*g1*g2**2*Nf*(2*Nf**2+3) + g2**3*(24*Nf**2-90))/(3*pi2*Nf**2*d1**4))
    bg3 = (4*(5*Nf*g1*g3 + 4*Nf*g2*l2 + (2*Nf**2-17)*g2*g3)/(pi2*Nf*d1**3)
           - 4*(54*g1*g2**2*Nf + g2**3*(4*Nf**2-54))/(3*pi2*Nf*d1**4)) if Nf > 2 else 0.0
    return np.array([bm2, bg1, bg2, bl1, bl2, bg3])


class ExactSeriesWetterich:
    """Fast machine-precision 3D Litim LPA/LPA' origin-expansion Wetterich engine for U(Nf)xU(Nf) up to O(Phi^{2M})."""
    def __init__(self, Nf, M):
        self.Nf = Nf
        self.M = M
        self.basis = []
        for deg in range(1, M + 1):
            for r in range(0, (deg // 3) + 1 if Nf >= 3 else 1):
                for q in range(0, ((deg - 3 * r) // 2) + 1):
                    p = deg - 2 * q - 3 * r
                    self.basis.append((p, q, r))
        self.by_deg = {}
        for idx, (p, q, r) in enumerate(self.basis):
            self.by_deg.setdefault(p + 2*q + 3*r, []).append((idx, p, q, r))
        max_n = max(len(v) for v in self.by_deg.values())
        rng = np.random.default_rng(20260001 + Nf * 100 + M)
        self.rays = []
        for _ in range(max_n + 4):
            v = rng.uniform(0.3, 1.8, size=Nf)
            while np.min(np.abs(v[:, None] - v[None, :]) + np.eye(Nf)) < 0.08:
                v = rng.uniform(0.3, 1.8, size=Nf)
            self.rays.append(v / np.sum(v))
        self.pinvs = {}
        for deg, items in self.by_deg.items():
            A = np.zeros((len(self.rays), len(items)))
            for s, v in enumerate(self.rays):
                i1, i2, i3 = self._inv(v)
                for col, (_, p, q, r) in enumerate(items):
                    A[s, col] = (i1 ** p) * (i2 ** q) * (i3 ** r)
            self.pinvs[deg] = np.linalg.pinv(A)
        # Precompute linear maps coeffs -> (Va, Vab) for each ray (exact to 1e-16, ~20x faster)
        nb = len(self.basis)
        self._ray_maps = []
        for v in self.rays:
            i1, i2, i3 = self._inv(v)
            d = v - i1 / Nf
            dv1 = np.ones(Nf); dv2 = 2.0 * d; dv3 = 3.0 * (d**2 - i2 / Nf)
            d2v2 = 2.0 * (np.eye(Nf) - np.ones((Nf, Nf)) / Nf)
            d2v3 = np.array([[6.0 * (d[a]*(1.0 if a == b else 0.0) - (d[a]+d[b])/Nf) for b in range(Nf)] for a in range(Nf)])
            Va_m = np.zeros((Nf, M + 1, nb))
            Vab_m = np.zeros((Nf, Nf, M + 1, nb))
            for ci, (p, q, r) in enumerate(self.basis):
                deg = p + 2*q + 3*r
                if deg - 1 <= M:
                    g1 = p * (i1**(p-1) if p > 0 else 0.0) * (i2**q) * (i3**r)
                    g2 = q * (i1**p) * (i2**(q-1) if q > 0 else 0.0) * (i3**r)
                    g3 = r * (i1**p) * (i2**q) * (i3**(r-1) if r > 0 else 0.0)
                    Va_m[:, deg - 1, ci] = g1 * dv1 + g2 * dv2 + g3 * dv3
                if deg - 2 <= M and deg >= 2:
                    h11 = p*(p-1)*(i1**(p-2) if p > 1 else 0.0)*(i2**q)*(i3**r)
                    h22 = q*(q-1)*(i1**p)*(i2**(q-2) if q > 1 else 0.0)*(i3**r)
                    h33 = r*(r-1)*(i1**p)*(i2**q)*(i3**(r-2) if r > 1 else 0.0)
                    h12 = p*q*(i1**(p-1) if p > 0 else 0.0)*(i2**(q-1) if q > 0 else 0.0)*(i3**r)
                    h13 = p*r*(i1**(p-1) if p > 0 else 0.0)*(i2**q)*(i3**(r-1) if r > 0 else 0.0)
                    h23 = q*r*(i1**p)*(i2**(q-1) if q > 0 else 0.0)*(i3**(r-1) if r > 0 else 0.0)
                    g2 = q * (i1**p) * (i2**(q-1) if q > 0 else 0.0) * (i3**r)
                    g3 = r * (i1**p) * (i2**q) * (i3**(r-1) if r > 0 else 0.0)
                    Vab_m[:, :, deg - 2, ci] = (
                        h11*np.outer(dv1, dv1) + h22*np.outer(dv2, dv2) + h33*np.outer(dv3, dv3)
                        + h12*(np.outer(dv1, dv2) + np.outer(dv2, dv1))
                        + h13*(np.outer(dv1, dv3) + np.outer(dv3, dv1))
                        + h23*(np.outer(dv2, dv3) + np.outer(dv3, dv2))
                        + g2*d2v2 + g3*d2v3
                    )
            self._ray_maps.append((v, Va_m, Vab_m))

    def _inv(self, v):
        i1 = float(np.sum(v))
        d = v - i1 / self.Nf
        return i1, float(np.sum(d**2)), float(np.sum(d**3))

    def _trace_series_ray(self, ray_pack, coeffs):
        Nf, M = self.Nf, self.M
        v, Va_m, Vab_m = ray_pack
        Va = Va_m @ coeffs
        Vab = Vab_m @ coeffs
        tr = np.zeros(M + 1)
        for a in range(Nf):
            s = Va[a].copy(); s[0] += 1.0
            tr += ps_inv(s)
        Mat = np.zeros((Nf, Nf, M + 1))
        for a in range(Nf):
            Mat[a, a, :] = Va[a]; Mat[a, a, 0] += 1.0
        for a in range(Nf):
            Mat[a, :, 1:] += 2.0 * v[a] * Vab[a, :, :M]
        tr += ps_mat_inv_trace(Mat)
        for a in range(Nf):
            s1 = Va[a].copy(); s1[0] += 1.0
            s1sq = ps_mul(s1, s1)
            for b in range(a + 1, Nf):
                s2 = Va[b].copy(); s2[0] += 1.0
                s2sq = ps_mul(s2, s2)
                inv_dv = 1.0 / (v[a] - v[b])
                num_ab = 2.0 * (v[a] * s1 - v[b] * s2) * inv_dv
                den_ab = (v[a] * s1sq - v[b] * s2sq) * inv_dv
                tr += 2.0 * ps_div(num_ab, den_ab)
        return tr

    def beta_functions(self, coeffs, eta=0.0):
        pref = (1.0 - eta / 5.0) * C0_LITIM
        trs = np.array([self._trace_series_ray(rp, coeffs) for rp in self._ray_maps])
        betas = np.zeros(len(self.basis))
        for deg, items in self.by_deg.items():
            loop_c = self.pinvs[deg] @ (pref * trs[:, deg])
            dim_f = -3.0 + (1.0 + eta) * deg
            for col, (idx, _, _, _) in enumerate(items):
                betas[idx] = dim_f * coeffs[idx] + loop_c[col]
        return betas


class ExactSU3AnomalyWetterich:
    """Exact 18-mode N_f=3 SU(3)xSU(3) + KMT anomaly I_det Wetterich engine at theta != 0."""
    def __init__(self, Dmax=6):
        self.Dmax = Dmax
        self.basis = []
        for deg in range(2, Dmax + 1):
            for s in range(0, deg // 3 + 1):
                rem = deg - 3 * s
                if rem % 2 != 0: continue
                m = rem // 2
                for r in range(0, m // 3 + 1):
                    for q in range(0, (m - 3 * r) // 2 + 1):
                        p = m - 2 * q - 3 * r
                        self.basis.append((p, q, r, s))
        self.by_deg = {}
        for idx, (p, q, r, s) in enumerate(self.basis):
            self.by_deg.setdefault(2*p + 4*q + 6*r + 3*s, []).append((idx, p, q, r, s))
        max_n = max(len(v) for v in self.by_deg.values())
        rng = np.random.default_rng(20263333 + Dmax)
        self.rays = []
        for _ in range(max_n + 6):
            x = rng.uniform(0.35, 1.4, size=3)
            while np.min(np.abs(x[:, None] - x[None, :]) + np.eye(3)) < 0.12:
                x = rng.uniform(0.35, 1.4, size=3)
            x = x / np.sqrt(np.sum(x**2))
            th = float(rng.uniform(0.25, 1.35))
            self.rays.append((x, th))
        self.pinvs = {}
        for deg, items in self.by_deg.items():
            A = np.zeros((len(self.rays), len(items)))
            for s_i, (x, th) in enumerate(self.rays):
                I1 = float(np.sum(x**2))
                d = x**2 - I1 / 3.0
                I2 = float(np.sum(d**2)); I3 = float(np.sum(d**3))
                Id = float(2.0 * x[0] * x[1] * x[2] * np.cos(th))
                for col, (_, p, q, r, s) in enumerate(items):
                    A[s_i, col] = (I1**p) * (I2**q) * (I3**r) * (Id**s)
            self.pinvs[deg] = np.linalg.pinv(A)
        nb = len(self.basis)
        D = self.Dmax
        self._ray_maps = []
        for x, theta in self.rays:
            rho = x**2
            I1 = float(np.sum(rho))
            d = rho - I1 / 3.0
            I2 = float(np.sum(d**2)); I3 = float(np.sum(d**3))
            ct, st = math.cos(theta), math.sin(theta)
            Id = float(2.0 * x[0] * x[1] * x[2] * ct)
            dv1 = np.ones(3); dv2 = 2.0 * d; dv3 = 3.0 * (d**2 - I2 / 3.0)
            d2v2 = 2.0 * (np.eye(3) - np.ones((3, 3)) / 3.0)
            d2v3 = np.array([[6.0 * (d[a]*(1.0 if a == b else 0.0) - (d[a]+d[b])/3.0) for b in range(3)] for a in range(3)])
            dId_s = np.array([2.0*x[1]*x[2]*ct, 2.0*x[0]*x[2]*ct, 2.0*x[0]*x[1]*ct])
            dId_p = np.array([-2.0*x[1]*x[2]*st, -2.0*x[0]*x[2]*st, -2.0*x[0]*x[1]*st])
            gs_ch = [2.0*x*dv1, 2.0*x*dv2, 2.0*x*dv3]
            Va_m = np.zeros((3, D + 1, nb))
            Vd_m = np.zeros((D + 1, nb))
            H6_m = np.zeros((6, 6, D + 1, nb))
            for ci, (p, q, r, s) in enumerate(self.basis):
                deg = 2*p + 4*q + 6*r + 3*s
                g = [
                    p*(I1**(p-1) if p > 0 else 0.0)*(I2**q)*(I3**r)*(Id**s),
                    q*(I1**p)*(I2**(q-1) if q > 0 else 0.0)*(I3**r)*(Id**s),
                    r*(I1**p)*(I2**q)*(I3**(r-1) if r > 0 else 0.0)*(Id**s),
                ]
                gd = s*(I1**p)*(I2**q)*(I3**r)*(Id**(s-1) if s > 0 else 0.0)
                if deg - 2 <= D:
                    Va_m[:, deg - 2, ci] = g[0]*dv1 + g[1]*dv2 + g[2]*dv3
                    for a in range(3):
                        H6_m[a, a, deg - 2, ci] += Va_m[a, deg - 2, ci]
                        H6_m[3+a, 3+a, deg - 2, ci] += Va_m[a, deg - 2, ci]
                    h = np.zeros((4, 4))
                    exps = (p, q, r, s)
                    vals = (I1, I2, I3, Id)
                    for I in range(4):
                        for J in range(I, 4):
                            if I == J:
                                if exps[I] < 2: continue
                                f = exps[I] * (exps[I] - 1)
                                for K in range(4):
                                    e = exps[K] - (2 if K == I else 0)
                                    if e > 0: f *= vals[K] ** e
                                h[I, I] = f
                            else:
                                if exps[I] < 1 or exps[J] < 1: continue
                                f = exps[I] * exps[J]
                                for K in range(4):
                                    e = exps[K] - (1 if (K == I or K == J) else 0)
                                    if e > 0: f *= vals[K] ** e
                                h[I, J] = h[J, I] = f
                    Mss = np.zeros((3, 3))
                    for I in range(3):
                        for J in range(3):
                            Mss += 0.5 * h[I, J] * np.outer(gs_ch[I], gs_ch[J])
                    Mss += 2.0 * np.outer(x, x) * (g[1]*d2v2 + g[2]*d2v3)
                    H6_m[:3, :3, deg - 2, ci] += Mss
                    for I in range(3):
                        if h[I, 3] != 0.0:
                            H6_m[:3, :3, deg - 2, ci] += 0.5 * h[I, 3] * (np.outer(gs_ch[I], dId_s) + np.outer(dId_s, gs_ch[I]))
                            H6_m[:3, 3:, deg - 2, ci] += 0.5 * h[I, 3] * np.outer(gs_ch[I], dId_p)
                            H6_m[3:, :3, deg - 2, ci] += 0.5 * h[I, 3] * np.outer(dId_p, gs_ch[I])
                    if h[3, 3] != 0.0:
                        H6_m[:3, :3, deg - 2, ci] += 0.5 * h[3, 3] * np.outer(dId_s, dId_s)
                        H6_m[:3, 3:, deg - 2, ci] += 0.5 * h[3, 3] * np.outer(dId_s, dId_p)
                        H6_m[3:, :3, deg - 2, ci] += 0.5 * h[3, 3] * np.outer(dId_p, dId_s)
                        H6_m[3:, 3:, deg - 2, ci] += 0.5 * h[3, 3] * np.outer(dId_p, dId_p)
                if deg - 3 <= D and deg >= 3 and gd != 0.0:
                    Vd_m[deg - 3, ci] = gd
                    for a in range(3):
                        for b in range(a + 1, 3):
                            c_idx = 3 - a - b
                            xc = x[c_idx]
                            H6_m[a, b, deg - 2, ci] += gd * ct * xc
                            H6_m[b, a, deg - 2, ci] += gd * ct * xc
                            H6_m[3+a, 3+b, deg - 2, ci] -= gd * ct * xc
                            H6_m[3+b, 3+a, deg - 2, ci] -= gd * ct * xc
                            H6_m[a, 3+b, deg - 2, ci] -= gd * st * xc
                            H6_m[3+b, a, deg - 2, ci] -= gd * st * xc
                            H6_m[b, 3+a, deg - 2, ci] -= gd * st * xc
                            H6_m[3+a, b, deg - 2, ci] -= gd * st * xc
            self._ray_maps.append((x, rho, ct, st, Va_m, Vd_m, H6_m))

    def _trace_series_ray(self, ray_pack, coeffs):
        D = self.Dmax
        x, rho, ct, st, Va_m, Vd_m, H6_m = ray_pack
        Va = Va_m @ coeffs
        Vd = Vd_m @ coeffs
        H6 = H6_m @ coeffs
        for a in range(6):
            H6[a, a, 0] += 1.0
        tr = ps_mat_inv_trace(H6)
        for a, b, c_idx in [(0, 1, 2), (0, 2, 1), (1, 2, 0)]:
            ra, rb = rho[a], rho[b]
            D_s = (ra * Va[a] - rb * Va[b]) / (ra - rb)
            D_s[0] += 1.0
            O_s = (x[a] * x[b] * (Va[a] - Va[b])) / (ra - rb)
            Ac = np.zeros(D + 1); As = np.zeros(D + 1)
            Ac[1:] = Vd[:D] * ct * x[c_idx]
            As[1:] = Vd[:D] * st * x[c_idx]
            H4 = np.zeros((4, 4, D + 1))
            for i in range(4): H4[i, i, :] = D_s
            OmA = O_s - Ac
            H4[0, 1, :] = H4[1, 0, :] = OmA
            H4[2, 3, :] = H4[3, 2, :] = -OmA
            H4[0, 3, :] = H4[3, 0, :] = As
            H4[1, 2, :] = H4[2, 1, :] = As
            tr += ps_mat_inv_trace(H4)
        return tr

    def beta_functions(self, coeffs, eta=0.0):
        pref = (1.0 - eta / 5.0) * C0_LITIM
        trs = np.array([self._trace_series_ray(rp, coeffs) for rp in self._ray_maps])
        betas = np.zeros(len(self.basis))
        for deg, items in self.by_deg.items():
            loop_c = self.pinvs[deg] @ (pref * trs[:, deg])
            dim_f = -3.0 + 0.5 * (1.0 + eta) * deg
            for col, (idx, _, _, _, _) in enumerate(items):
                betas[idx] = dim_f * coeffs[idx] + loop_c[col]
        return betas


class MinimumExpansionWetterich:
    """Fast machine-precision 3D Litim LPA Wetterich engine around chiral minimum Phi = sqrt(kappa/Nf) * 1_{Nf}."""
    def __init__(self, Nf, M):
        self.Nf = Nf; self.M = M
        self.eq_basis = []
        for deg in range(1, M + 1):
            for r in range(0, (deg // 3) + 1 if Nf >= 3 else 1):
                for q in range(0, ((deg - 3 * r) // 2) + 1):
                    self.eq_basis.append((deg - 2*q - 3*r, q, r))
        self.basis = self.eq_basis[1:]
        self.by_deg = {}
        for idx, (p, q, r) in enumerate(self.eq_basis):
            self.by_deg.setdefault(p + 2*q + 3*r, []).append((idx, p, q, r))
        max_n = max(len(v) for v in self.by_deg.values())
        rng = np.random.default_rng(20269999)
        self.rays = []
        for s in range(max_n + 4):
            w = np.array([1.0, 0.0]) if (Nf == 2 and s == 0) else (
                np.array([1.0, -0.5, -0.5]) if (Nf == 3 and s == 0) else rng.uniform(-1.0, 1.0, size=Nf)
            )
            while np.min(np.abs(w[:, None] - w[None, :]) + np.eye(Nf)) < 0.08:
                w = rng.uniform(-1.0, 1.0, size=Nf)
            self.rays.append(w / np.linalg.norm(w))
        self.pinvs = {}
        for deg, items in self.by_deg.items():
            A = np.zeros((len(self.rays), len(items)))
            for s, w in enumerate(self.rays):
                s1 = float(np.sum(w))
                dw = w - s1 / Nf
                s2 = float(np.sum(dw**2)); s3 = float(np.sum(dw**3))
                for col, (_, p, q, r) in enumerate(items):
                    A[s, col] = (s1**p) * (s2**q) * (s3**r)
            self.pinvs[deg] = np.linalg.pinv(A)
        nb = len(self.basis)
        self._ray_maps = []
        for w in self.rays:
            s1 = float(np.sum(w))
            dw = w - s1 / Nf
            s2 = float(np.sum(dw**2)); s3 = float(np.sum(dw**3))
            dv1 = np.ones(Nf); dv2 = 2.0 * dw; dv3 = 3.0 * (dw**2 - s2 / Nf)
            d2v2 = 2.0 * (np.eye(Nf) - np.ones((Nf, Nf)) / Nf)
            d2v3 = np.array([[6.0*(dw[a]*(1.0 if a==b else 0.0) - (dw[a]+dw[b])/Nf) for b in range(Nf)] for a in range(Nf)])
            Va_m = np.zeros((Nf, M + 1, nb))
            Vab_m = np.zeros((Nf, Nf, M + 1, nb))
            for ci, (p, q, r) in enumerate(self.basis):
                deg = p + 2*q + 3*r
                if deg - 1 <= M:
                    g1 = p*(s1**(p-1) if p>0 else 0.0)*(s2**q)*(s3**r)
                    g2 = q*(s1**p)*(s2**(q-1) if q>0 else 0.0)*(s3**r)
                    g3 = r*(s1**p)*(s2**q)*(s3**(r-1) if r>0 else 0.0)
                    Va_m[:, deg - 1, ci] = g1*dv1 + g2*dv2 + g3*dv3
                if deg - 2 <= M and deg >= 2:
                    h11 = p*(p-1)*(s1**(p-2) if p>1 else 0.0)*(s2**q)*(s3**r)
                    h22 = q*(q-1)*(s1**p)*(s2**(q-2) if q>1 else 0.0)*(s3**r)
                    h33 = r*(r-1)*(s1**p)*(s2**q)*(s3**(r-2) if r>1 else 0.0)
                    h12 = p*q*(s1**(p-1) if p>0 else 0.0)*(s2**(q-1) if q>0 else 0.0)*(s3**r)
                    h13 = p*r*(s1**(p-1) if p>0 else 0.0)*(s2**q)*(s3**(r-1) if r>0 else 0.0)
                    h23 = q*r*(s1**p)*(s2**(q-1) if q>0 else 0.0)*(s3**(r-1) if r>0 else 0.0)
                    g2 = q*(s1**p)*(s2**(q-1) if q>0 else 0.0)*(s3**r)
                    g3 = r*(s1**p)*(s2**q)*(s3**(r-1) if r>0 else 0.0)
                    Vab_m[:, :, deg - 2, ci] = (
                        h11*np.outer(dv1, dv1) + h22*np.outer(dv2, dv2) + h33*np.outer(dv3, dv3)
                        + h12*(np.outer(dv1, dv2) + np.outer(dv2, dv1))
                        + h13*(np.outer(dv1, dv3) + np.outer(dv3, dv1))
                        + h23*(np.outer(dv2, dv3) + np.outer(dv3, dv2))
                        + g2*d2v2 + g3*d2v3
                    )
            self._ray_maps.append((w, Va_m, Vab_m))

    def _trace_series_ray(self, ray_pack, kappa, coeffs):
        Nf, M = self.Nf, self.M
        w, Va_m, Vab_m = ray_pack
        r0 = kappa / Nf
        Va = Va_m @ coeffs
        Vab = Vab_m @ coeffs
        tr = np.zeros(M + 1)
        for a in range(Nf):
            s = Va[a].copy(); s[0] += 1.0
            tr += ps_inv(s)
        Mat = np.zeros((Nf, Nf, M + 1))
        for a in range(Nf):
            Mat[a, a, :] = Va[a]; Mat[a, a, 0] += 1.0
        Mat += 2.0 * r0 * Vab
        for a in range(Nf):
            Mat[a, :, 1:] += 2.0 * w[a] * Vab[a, :, :M]
        tr += ps_mat_inv_trace(Mat)
        for a in range(Nf):
            s1s = Va[a].copy(); s1s[0] += 1.0
            s1sq = ps_mul(s1s, s1s)
            for b in range(a + 1, Nf):
                s2s = Va[b].copy(); s2s[0] += 1.0
                rb_s = np.zeros(M + 1); rb_s[0] = r0; rb_s[1] = w[b]
                q_ab = np.zeros(M + 1)
                q_ab[:M] = (s1s[1:] - s2s[1:]) / (w[a] - w[b])
                num_ab = 2.0 * (s1s + ps_mul(rb_s, q_ab))
                den_ab = s1sq + ps_mul(rb_s, ps_mul(s1s + s2s, q_ab))
                tr += 2.0 * ps_div(num_ab, den_ab)
        return tr

    def beta_functions(self, x):
        kappa = x[0]; coeffs = x[1:]
        trs = np.array([self._trace_series_ray(rp, kappa, coeffs) for rp in self._ray_maps])
        L = {}
        for deg, items in self.by_deg.items():
            loop_c = self.pinvs[deg] @ (C0_LITIM * trs[:, deg])
            for col, (idx, p, q, r) in enumerate(items):
                L[(p, q, r)] = loop_c[col]
        c_map = {t: coeffs[i] for i, t in enumerate(self.basis)}
        g1 = c_map[(2, 0, 0)]
        dt_kappa = -kappa - L[(1, 0, 0)] / (2.0 * g1)
        out = np.zeros(len(x))
        out[0] = dt_kappa
        for i, (p, q, r) in enumerate(self.basis):
            deg = p + 2*q + 3*r
            shift = (p + 1) * c_map.get((p + 1, q, r), 0.0) * (dt_kappa + kappa)
            out[i + 1] = (deg - 3.0) * coeffs[i] + L[(p, q, r)] + shift
        return out


def shoot_ON_global_lpa(N, m2_bracket, rho_max=4.0):
    c0 = 6.0 * np.pi**2
    def rhs(rho, Y):
        y, yp = Y
        d1 = 1.0 + y; d2 = 1.0 + y + 2.0 * rho * yp
        if d1 <= 1e-6 or d2 <= 1e-6 or abs(y) > 1e5 or abs(yp) > 1e5:
            return [0.0, 0.0]
        ypp = (d2**2 * (c0 * (-2.0*y + rho*yp) - (N - 1.0)*yp/(d1**2)) - 3.0*yp) / (2.0 * rho)
        return [yp, ypp]
    def stop_ev(rho, Y):
        y, yp = Y
        return min(yp, 1e4 - yp, 1.0 + y - 1e-4, 1.0 + y + 2.0*rho*yp - 1e-4)
    stop_ev.terminal = True

    def integrate_from(m2, dense=False):
        d1 = 1.0 + m2
        yp0 = -2.0 * c0 * m2 * (d1**2) / (N + 2.0)
        ypp0 = (d1**2 / (N + 4.0)) * (-c0 * yp0 + 2.0 * (N + 8.0) * (yp0**2) / (d1**3))
        r_eps = 1e-5
        Y0 = [m2 + yp0*r_eps + 0.5*ypp0*r_eps**2, yp0 + ypp0*r_eps]
        sol = solve_ivp(rhs, (r_eps, rho_max), Y0, events=stop_ev, rtol=1e-9, atol=1e-11, method="DOP853", dense_output=dense)
        if len(sol.t_events[0]) > 0:
            return (1.0 if sol.y_events[0][0][1] > 1.0 else -1.0), sol
        y_e, yp_e = sol.y[:, -1]
        return (1.0 if yp_e > 2.0 * y_e / rho_max else -1.0), sol

    lo, hi = m2_bracket
    s_lo, _ = integrate_from(lo); s_hi, _ = integrate_from(hi)
    assert s_lo * s_hi < 0
    for _ in range(38):
        mid = 0.5 * (lo + hi)
        s_m, _ = integrate_from(mid)
        if s_m == s_lo: lo = mid
        else: hi = mid
    m2_star = 0.5 * (lo + hi)
    _, sol = integrate_from(m2_star, dense=True)
    idx = np.where(np.diff(np.sign(sol.y[0])))[0]
    kappa = brentq(lambda r: float(sol.sol(r)[0]), sol.t[idx[0]], sol.t[idx[0] + 1], xtol=1e-11)

    def lin_shoot(lam):
        d1 = 1.0 + m2_star
        yp0 = -2.0 * c0 * m2_star * (d1**2) / (N + 2.0)
        ypp0 = (d1**2 / (N + 4.0)) * (-c0 * yp0 + 2.0 * (N + 8.0) * (yp0**2) / (d1**3))
        vp0 = (d1**2 / (N + 2.0)) * (-c0 * (lam + 2.0) + 2.0 * (N + 2.0) * yp0 / (d1**3))
        r_eps = 1e-5; r_end = min(sol.t[-1] * 0.85, 2.2)
        def rhs4(rho, Z):
            y, yp, v, vp = Z
            d1_ = 1.0 + y; d2_ = 1.0 + y + 2.0*rho*yp
            if d1_ <= 1e-6 or d2_ <= 1e-6: return [0.0]*4
            ypp = (d2_**2 * (c0*(-2.0*y + rho*yp) - (N - 1.0)*yp/(d1_**2)) - 3.0*yp) / (2.0 * rho)
            rv = (c0*(-(lam + 2.0)*v + rho*vp) + 2.0*(3.0*yp + 2.0*rho*ypp)*(v + 2.0*rho*vp)/(d2_**3)
                  - (N - 1.0)*vp/(d1_**2) + 2.0*(N - 1.0)*yp*v/(d1_**3))
            vpp = (d2_**2 * rv - 3.0*vp) / (2.0 * rho)
            return [yp, ypp, vp, vpp]
        def stop_v(rho, Z): return 1e5 - max(abs(Z[2]), abs(Z[3]))
        stop_v.terminal = True
        Z0 = [m2_star + yp0*r_eps + 0.5*ypp0*r_eps**2, yp0 + ypp0*r_eps, 1.0 + vp0*r_eps, vp0]
        s4 = solve_ivp(rhs4, (r_eps, r_end), Z0, events=stop_v, rtol=1e-9, atol=1e-11, method="DOP853")
        return s4.y[2, -1]

    lam_grid = np.linspace(-1.30, -1.02, 8)
    vals = [lin_shoot(l) for l in lam_grid]
    lam_star = np.nan
    for i in range(len(lam_grid) - 1):
        if vals[i] * vals[i + 1] < 0:
            lam_star = brentq(lin_shoot, lam_grid[i], lam_grid[i + 1], xtol=1e-8)
            break
    return m2_star, kappa, -1.0 / lam_star


def run_investigation_2():
    print("\n" + "=" * 78)
    print("INVESTIGATION 2: 3D LITIM LPA/LPA' FRG AUDIT OF FEJOS-HATSUDA (2404.00554)")
    print("=" * 78)

    # 2.1 Verify general 2*Nf^2-mode Wetterich engine vs Fejos-Hatsuda Eq. (4a)-(4f)
    print("[2.1] Machine-precision verification of 2*Nf^2-mode Wetterich vs 2404.00554 Eq. (4):")
    test_c = [-0.25, 0.55, -0.42, 0.31, -0.27, 0.88]
    for Nf in (2, 3, 4, 5, 6):
        eng = ExactSeriesWetterich(Nf, M=3)
        imap = {t: i for i, t in enumerate(eng.basis)}
        keys = [(1,0,0), (2,0,0), (0,1,0), (3,0,0), (1,1,0)] + ([] if Nf == 2 else [(0,0,1)])
        vec = np.zeros(len(eng.basis))
        for k, v in zip(keys, test_c): vec[imap[k]] = v
        got = np.array([eng.beta_functions(vec)[imap[k]] for k in keys])
        ref = fejos_eq4_betas(Nf, *test_c)[:len(keys)]
        diff = float(np.max(np.abs(got - ref)))
        print(f"  Nf={Nf}: max |diff| = {diff:.3e}")
        assert diff < 1e-11

    # 2.2 Full-space vs Papenbrock-Wetterich Schur-reduced stability audit (+ Grahl 1410.0985 match)
    print("\n[2.2] Full-space vs Schur-reduced stability audit of 2404.00554 O(Phi^6) FPs:")
    cases_af = [
        (2, "Ctilde_2",  [-0.20599, 1.33367, -1.88211], 1, 1, 2),
        (2, "Chat_2",    [-0.26318, 0.33093, +1.71728], 1, 1, 2),
        (3, "Ctilde_3",  [-0.38262, 0.59725, -0.62042], 1, 1, 2),
        (4, "Ctilde_4",  [-0.38129, 0.31042, -0.25480], 1, 3, 4),
        (5, "Ctilde_5",  [-0.36068, 0.19128, -0.12675], 1, 3, 4),
        (6, "Ctilde_6",  [-0.34848, 0.12934, -0.06954], 1, 3, 4),
        (10,"Ctilde_10", [-0.33641, 0.044669, -0.012667], 1, 3, 2),
        (10,"C_10",      [-0.43356, 0.048876, -0.082581], 1, 4, 2),
        (20,"C_20",      [-0.38411, 0.012287, -0.030728], 1, 4, 2),
    ]
    for Nf, name, r3_g, exp_red, exp_full, min_cplx in cases_af:
        dim = 5 if Nf == 2 else 6
        def solve_m(r3):
            b0 = fejos_eq4_betas(Nf, r3[0], r3[1], r3[2], 0, 0, 0)[3:dim]
            A = np.zeros((dim - 3, dim - 3))
            for j in range(dim - 3):
                e = [0.0, 0.0, 0.0]; e[j] = 1.0
                A[:, j] = fejos_eq4_betas(Nf, r3[0], r3[1], r3[2], *e)[3:dim] - b0
            return np.linalg.solve(A, -b0)
        def f_red(r3):
            m = solve_m(r3)
            return fejos_eq4_betas(Nf, r3[0], r3[1], r3[2], m[0], m[1], 0.0 if Nf == 2 else m[2])[:3]
        sol = root(f_red, r3_g, tol=1e-13)
        assert sol.success
        r3 = sol.x; mv = solve_m(r3)
        full = np.concatenate([r3, mv, [0.0] if Nf == 2 else []])
        eps = 1e-7
        Jr = np.column_stack([(f_red(r3 + eps*np.eye(3)[j]) - f_red(r3 - eps*np.eye(3)[j]))/(2*eps) for j in range(3)])
        Jf = np.column_stack([(fejos_eq4_betas(Nf, *(full + eps*np.eye(6)[j]))[:dim]
                               - fejos_eq4_betas(Nf, *(full - eps*np.eye(6)[j]))[:dim])/(2*eps) for j in range(dim)])
        er = sorted(np.linalg.eigvals(Jr), key=lambda z: z.real)
        ef = sorted(np.linalg.eigvals(Jf), key=lambda z: z.real)
        rd_r = sum(1 for z in er if z.real < 0)
        rd_f = sum(1 for z in ef if z.real < 0)
        nc = sum(1 for z in ef if abs(z.imag) > 1e-4)
        e_s = ", ".join(f"{z.real:+.3f}" + (f"{z.imag:+.3f}i" if abs(z.imag)>1e-4 else "") for z in ef[:4])
        print(f"  {name:10s} (Nf={Nf:2d}): g2={r3[2]:+.5f} | RD_red={rd_r} -> RD_full={rd_f} (cplx={nc}) | eigs[:4]=[{e_s}]")
        assert rd_r == exp_red and rd_f == exp_full and nc >= min_cplx
        if name == "Chat_2":  # Benchmark vs Grahl (1410.0985) Table I F_1^(6)
            assert abs(ef[0].real - (-1.3743)) < 1e-3 and abs(ef[1].real - 0.6245) < 1e-3
        if name == "Ctilde_2":  # Benchmark vs Grahl (1410.0985) Table I F_2^(6)
            assert abs(ef[0].real - (-1.5108)) < 1e-3 and abs(ef[1].real - 1.1882) < 1e-3

    # 2.3 Exact N_f=3 SU(3)xSU(3) + KMT anomaly (9D): A_4^3, A_{1*}^3, and Ctilde_3 in full 9D
    print("\n[2.3] Exact 18-mode N_f=3 SU(3)xSU(3) + KMT anomaly (Dmax=6, 9 couplings):")
    eng_su3 = ExactSU3AnomalyWetterich(6)
    imap6 = {t: i for i, t in enumerate(eng_su3.basis)}
    rel_k = [(1,0,0,0), (2,0,0,0), (0,1,0,0), (0,0,0,1), (1,0,0,1)]
    mrg_k = [(3,0,0,0), (1,1,0,0), (0,0,1,0), (0,0,0,2)]

    def solve_su3(r5_g, label):
        def solve_m(r5):
            x0 = np.zeros(9)
            for k, v in zip(rel_k, r5): x0[imap6[k]] = v
            b0 = eng_su3.beta_functions(x0)
            b0m = np.array([b0[imap6[k]] for k in mrg_k])
            A = np.zeros((4, 4))
            for j, mk in enumerate(mrg_k):
                xj = x0.copy(); xj[imap6[mk]] = 1.0
                A[:, j] = [(eng_su3.beta_functions(xj) - b0)[imap6[k]] for k in mrg_k]
            return np.linalg.solve(A, -b0m)
        def f_r(r5):
            m4 = solve_m(r5); x = np.zeros(9)
            for k, v in zip(rel_k, r5): x[imap6[k]] = v
            for k, v in zip(mrg_k, m4): x[imap6[k]] = v
            bf = eng_su3.beta_functions(x)
            return np.array([bf[imap6[k]] for k in rel_k])
        sol = root(f_r, r5_g, tol=1e-13)
        assert sol.success
        r5 = sol.x; m4 = solve_m(r5); xf = np.zeros(9)
        for k, v in zip(rel_k, r5): xf[imap6[k]] = v
        for k, v in zip(mrg_k, m4): xf[imap6[k]] = v
        assert np.linalg.norm(eng_su3.beta_functions(xf)) < 1e-11
        eps = 1e-7
        Jr = np.column_stack([(f_r(r5 + eps*np.eye(5)[j]) - f_r(r5 - eps*np.eye(5)[j]))/(2*eps) for j in range(5)])
        Jf = np.column_stack([(eng_su3.beta_functions(xf + eps*np.eye(9)[j]) - eng_su3.beta_functions(xf - eps*np.eye(9)[j]))/(2*eps) for j in range(9)])
        er = sorted(np.linalg.eigvals(Jr), key=lambda z: z.real)
        ef = sorted(np.linalg.eigvals(Jf), key=lambda z: z.real)
        rd_r = sum(1 for z in er if z.real < 0); rd_f = sum(1 for z in ef if z.real < 0)
        e_s = ", ".join(f"{z.real:+.3f}" + (f"{z.imag:+.3f}i" if abs(z.imag)>1e-4 else "") for z in ef[:4])
        print(f"  {label:12s}: m2={r5[0]:+.5f} g1={r5[1]:+.5f} g2={r5[2]:+.5f} a={r5[3]:+.5f} | RD_red={rd_r} -> RD_full={rd_f} | eigs[:4]=[{e_s}]")
        return xf, rd_r, rd_f

    _, rd_a4_r, _ = solve_su3([-0.01786, 0.091631, -0.14148, -0.11900, 0.39087], "A_4^3")
    xf_a1, rd_a1_r, rd_a1_f = solve_su3([-0.41126, 0.73099, -0.88199, -0.46585, -0.91131], "A_{1*}^3")
    xf_ct3, rd_ct3_r, rd_ct3_f = solve_su3([-0.38262, 0.59725, -0.62042, 0.0, 0.0], "Ctilde_3(9D)")
    assert rd_a1_r == 1 and rd_a1_f == 3
    assert rd_ct3_r == 2 and rd_ct3_f == 2

    # 2.4 Global vacuum minimum depth of truncated V_*(Phi) at Ctilde_3 and A_{1*}^3
    print("\n[2.4] Global minimum V_min of truncated O(Phi^6) V_*(Phi): rank-3 (U(3)_V) vs rank-2 vs rank-1:")
    def min_ray(m2, v4, v6, ar=0.0, br=0.0):
        rs = np.linspace(0.0, 3.0, 3001)
        f = lambda r: m2*r**2 + ar*r**3 + v4*r**4 + br*r**5 + v6*r**6
        i = int(np.argmin(f(rs)))
        res = minimize(lambda x: f(x[0]), [rs[i]], bounds=[(0.0, 10.0)])
        return float(res.x[0]), float(res.fun)

    c_det = 2.0 / (3.0 * math.sqrt(3.0))
    m2c, g1c, g2c, l1c, l2c, g3c = [xf_ct3[imap6[k]] for k in [(1,0,0,0),(2,0,0,0),(0,1,0,0),(3,0,0,0),(1,1,0,0),(0,0,1,0)]]
    _, v_ct3_ch = min_ray(m2c, g1c, l1c)
    _, v_ct3_r2 = min_ray(m2c, g1c + g2c/6.0, l1c + l2c/6.0 - g3c/36.0)
    _, v_ct3_r1 = min_ray(m2c, g1c + 2*g2c/3.0, l1c + 2*l2c/3.0 + 2*g3c/9.0)
    print(f"  Ctilde_3: V_min(U(3)_V)={v_ct3_ch:+.7f}, V_min(rank-2)={v_ct3_r2:+.7f}, V_min(rank-1)={v_ct3_r1:+.7f}  [RANK-1 GLOBAL MIN]")
    assert v_ct3_r1 < v_ct3_r2 < v_ct3_ch

    m2a, g1a, g2a, aa, ba, l1a, l2a, g3a, a2a = [xf_a1[imap6[k]] for k in [(1,0,0,0),(2,0,0,0),(0,1,0,0),(0,0,0,1),(1,0,0,1),(3,0,0,0),(1,1,0,0),(0,0,1,0),(0,0,0,2)]]
    _, v_a1_ch = min_ray(m2a, g1a, l1a + a2a*4.0/27.0, aa*c_det, ba*c_det)
    _, v_a1_r2 = min_ray(m2a, g1a + g2a/6.0, l1a + l2a/6.0 - g3a/36.0)
    _, v_a1_r1 = min_ray(m2a, g1a + 2*g2a/3.0, l1a + 2*l2a/3.0 + 2*g3a/9.0)
    print(f"  A_{{1*}}^3: V_min(U(3)_V)={v_a1_ch:+.7f}, V_min(rank-2)={v_a1_r2:+.7f}, V_min(rank-1)={v_a1_r1:+.7f}  [RANK-1 GLOBAL MIN]")
    assert v_a1_r1 < v_a1_ch

    # 2.5 LPA' (eta in [0, 0.20]) test of A_{1*}^3
    print("\n[2.5] 3D LPA' (eta = 0.00 -> 0.20) continuation of A_{1*}^3:")
    x_cur = xf_a1.copy()
    lost_a1 = False
    for eta in (0.00, 0.05, 0.10, 0.15, 0.20):
        sol = root(lambda xv: eng_su3.beta_functions(xv, eta=eta), x_cur, method="hybr", tol=1e-12)
        if not sol.success or np.linalg.norm(eng_su3.beta_functions(sol.x, eta=eta)) > 1e-8:
            print(f"  A_{{1*}}^3 at eta={eta:.2f}: LOST / VANISHED")
            lost_a1 = True; break
        x_cur = sol.x
        Jf = np.column_stack([(eng_su3.beta_functions(x_cur + 1e-7*np.eye(9)[j], eta=eta)
                               - eng_su3.beta_functions(x_cur - 1e-7*np.eye(9)[j], eta=eta))/2e-7 for j in range(9)])
        ef = sorted(np.linalg.eigvals(Jf), key=lambda z: z.real)
        rd_f = sum(1 for z in ef if z.real < 0)
        nc = sum(1 for z in ef if abs(z.imag) > 1e-4)
        print(f"  A_{{1*}}^3 at eta={eta:.2f}: g2={x_cur[imap6[(0,1,0,0)]]:+.4f} | RD_full={rd_f} (cplx={nc})")
        assert rd_f == 3 and nc >= 4
    assert lost_a1

    # 2.6 O(Phi^8) origin truncation homotopy breakdown test (Ctilde_2, Chat_2, Ctilde_3)
    print("\n[2.6] O(Phi^8) (M=4) homotopy continuation test:")
    for Nf, name, seed_d in [
        (2, "Ctilde_2", {(1,0,0):-0.20599, (2,0,0):1.33367, (0,1,0):-1.88211, (3,0,0):2.45578, (1,1,0):-2.86150}),
        (2, "Chat_2",   {(1,0,0):-0.26318, (2,0,0):0.33093, (0,1,0):+1.71728, (3,0,0):1.67295, (1,1,0):+0.86451}),
        (3, "Ctilde_3", {(1,0,0):-0.38262, (2,0,0):0.59726, (0,1,0):-0.62042, (3,0,0):0.55319, (1,1,0):-0.62278, (0,0,1):2.13380}),
    ]:
        eng4 = ExactSeriesWetterich(Nf, M=4)
        imap4 = {t: i for i, t in enumerate(eng4.basis)}
        hi = [i for i, (p, q, r) in enumerate(eng4.basis) if p + 2*q + 3*r == 4]
        x = np.zeros(len(eng4.basis))
        for k, v in seed_d.items(): x[imap4[k]] = v
        ok = True
        for s_h in np.linspace(0.05, 1.0, 20):
            def fh(xv):
                xm = xv.copy(); xm[hi] *= s_h
                bm = eng4.beta_functions(xm)
                out = bm.copy()
                for i in hi: out[i] = (1.0 - s_h)*xv[i] + s_h*bm[i]
                return out
            sol = root(fh, x, method="hybr", tol=1e-11)
            if not sol.success or np.linalg.norm(fh(sol.x)) > 1e-7:
                print(f"  {name:10s} at M=4 (Phi^8): HOMOTOPY BROKE at s={s_h:.2f}")
                ok = False; break
            x = sol.x
        assert not ok

    # 2.7 Global non-polynomial 3D Litim LPA ODE shooting + chiral-minimum expansion
    print("\n[2.7] Global non-polynomial 3D Litim LPA ODE shooting (O(4), O(8), O(18)):")
    for N, br, nu_ref in [(4, (-0.292, -0.284), 0.80435), (8, (-0.340, -0.330), 0.89734), (18, (-0.370, -0.360), 0.95611)]:
        m2s, kap, nu_g = shoot_ON_global_lpa(N, br)
        print(f"  O({N:2d}) global LPA: m2*={m2s:+.7f}, kappa*={kap:.7f}, nu_global={nu_g:.7f}")
        assert abs(nu_g - nu_ref) < 2e-4

    print("\n[2.8] Chiral-minimum expansion benchmark (O(18), M=3..6) & M=3 multi-start search:")
    for M in (3, 4, 5, 6):
        eng_m = MinimumExpansionWetterich(3, M)
        imap_m = {t: i + 1 for i, t in enumerate(eng_m.basis)}
        x0 = np.zeros(len(eng_m.basis) + 1)
        x0[0] = 0.305; x0[imap_m[(2, 0, 0)]] = 0.50
        sol = root(eng_m.beta_functions, x0, method="hybr", tol=1e-13)
        assert sol.success and np.linalg.norm(eng_m.beta_functions(sol.x)) < 1e-11
        xm = sol.x
        Jm = np.column_stack([(eng_m.beta_functions(xm + 1e-7*np.eye(len(xm))[j])
                               - eng_m.beta_functions(xm - 1e-7*np.eye(len(xm))[j]))/2e-7 for j in range(len(xm))])
        eigs = sorted(np.linalg.eigvals(Jm).real)
        print(f"  O(18) chiral-min M={M} (Phi^{2*M:2d}, n={len(xm):2d}): kappa*={xm[0]:.7f}, nu={-1.0/eigs[0]:.7f}")
        if M == 6:
            assert abs(xm[0] - 0.30492) < 1e-4 and abs(-1.0 / eigs[0] - 0.95611) < 1e-4

    rng = np.random.default_rng(2026)
    for Nf in (2, 3):
        eng_m = MinimumExpansionWetterich(Nf, 3)
        imap_m = {t: i + 1 for i, t in enumerate(eng_m.basis)}
        rd1_chiral = 0
        for _ in range(40):
            x0 = np.zeros(len(eng_m.basis) + 1)
            x0[0] = rng.uniform(0.05, 0.45)
            x0[imap_m[(2, 0, 0)]] = rng.uniform(0.2, 2.5)
            x0[imap_m[(0, 1, 0)]] = rng.uniform(0.1, 3.0)
            sol = root(eng_m.beta_functions, x0, method="hybr", tol=1e-11, options={"maxfev": 250})
            if not sol.success or np.linalg.norm(eng_m.beta_functions(sol.x)) > 1e-8: continue
            if sol.x[0] <= 1e-4 or sol.x[imap_m[(0, 1, 0)]] <= 1e-3: continue
            Jm = np.column_stack([(eng_m.beta_functions(sol.x + 1e-7*np.eye(len(sol.x))[j])
                                   - eng_m.beta_functions(sol.x - 1e-7*np.eye(len(sol.x))[j]))/2e-7 for j in range(len(sol.x))])
            rd = sum(1 for z in np.linalg.eigvals(Jm) if z.real < 0)
            if rd == 1:
                rd1_chiral += 1
        print(f"  Nf={Nf} chiral-min multi-start (M=3, 40 starts): RD=1 fixed points with g2>0 = {rd1_chiral}")
        assert rd1_chiral == 0


# ==============================================================================
# SECTION 3: EXACT 5-LOOP (2+eps)D SU(2)_0 [= O(4) NLSM] VIA 2612.12675
# ==============================================================================
class ExactNum:
    """Exact arithmetic in Q + Q*zeta(3) + Q*pi^4 using Python fractions.Fraction."""
    def __init__(self, r=0, z3=0, pi4=0):
        self.r = Fraction(r); self.z3 = Fraction(z3); self.pi4 = Fraction(pi4)
    def __add__(self, o):
        if not isinstance(o, ExactNum): o = ExactNum(o)
        return ExactNum(self.r + o.r, self.z3 + o.z3, self.pi4 + o.pi4)
    def __sub__(self, o):
        if not isinstance(o, ExactNum): o = ExactNum(o)
        return ExactNum(self.r - o.r, self.z3 - o.z3, self.pi4 - o.pi4)
    def __neg__(self):
        return ExactNum(-self.r, -self.z3, -self.pi4)
    def __mul__(self, o):
        if not isinstance(o, ExactNum): o = ExactNum(o)
        assert (self.z3 == 0 or o.z3 == 0) and (self.pi4 == 0 or o.pi4 == 0)
        assert (self.z3 == 0 or o.pi4 == 0) and (self.pi4 == 0 or o.z3 == 0)
        return ExactNum(self.r * o.r, self.r * o.z3 + self.z3 * o.r, self.r * o.pi4 + self.pi4 * o.r)
    def __rmul__(self, o): return self * o
    def __truediv__(self, o):
        return ExactNum(self.r / o, self.z3 / o, self.pi4 / o)
    def to_float(self):
        return float(self.r) + float(self.z3) * float(zeta(3)) + float(self.pi4) * (math.pi ** 4)
    def __repr__(self):
        parts = []
        if self.r != 0: parts.append(f"{self.r}")
        if self.z3 != 0: parts.append(f"({self.z3})*zeta(3)")
        if self.pi4 != 0: parts.append(f"({self.pi4})*pi^4")
        return " + ".join(parts) if parts else "0"


def ps_mul_ex(a, b, deg):
    out = [ExactNum(0) for _ in range(deg + 1)]
    for i in range(deg + 1):
        for j in range(deg + 1 - i):
            out[i + j] = out[i + j] + a[i] * b[j]
    return out


def pade_borel_ray(series, m, n_deg, b_leroy=0.0):
    K = m + n_deg
    B = np.array([series[k] / math.gamma(k + b_leroy + 1.0) for k in range(K + 1)])
    P, Q = pade_coeffs(B, m, n_deg)
    poles = np.roots(Q[::-1]) if n_deg > 0 else np.array([])
    pos_poles = [p.real for p in poles if abs(p.imag) < 1e-8 and p.real > 0]
    phi = 0.0
    if pos_poles:
        min_ang = 0.2
        for p in poles:
            if p.real > 0 and p.imag > 1e-8:
                min_ang = min(min_ang, 0.5 * math.atan2(p.imag, p.real))
        phi = min(0.15, min_ang)
    ef = np.exp(1j * phi)
    def f_re(r):
        z = r * ef
        return ((z ** b_leroy) * np.exp(-z) * ef * (np.polyval(P[::-1], z) / np.polyval(Q[::-1], z))).real
    def f_im(r):
        z = r * ef
        return ((z ** b_leroy) * np.exp(-z) * ef * (np.polyval(P[::-1], z) / np.polyval(Q[::-1], z))).imag
    re_v = quad(f_re, 0, np.inf, limit=200, epsabs=1e-11, epsrel=1e-11)[0]
    im_v = quad(f_im, 0, np.inf, limit=200, epsabs=1e-11, epsrel=1e-11)[0]
    return re_v, abs(im_v), poles


def run_investigation_3():
    print("\n" + "=" * 78)
    print("INVESTIGATION 3: EXACT 5-LOOP (2+eps)D SU(2)_0 [= O(4) NLSM] (2612.12675)")
    print("=" * 78)

    n = Fraction(4); nm2 = n - 2
    b = [
        ExactNum(0), ExactNum(1),
        ExactNum(-2 * nm2),
        ExactNum(-4 * nm2),
        ExactNum(-2 * nm2 * (2 + n)),
        ExactNum(Fraction(4, 3)*nm2*(34 - 22*n + n**2), Fraction(4, 3)*nm2*(54 - 18*n), 0),
        ExactNum(Fraction(1, 30)*nm2*(5320 - 2320*n - 110*n**2 - 30*n**3),
                 Fraction(1, 30)*nm2*(54600 - 23220*n + 1440*n**2 + 60*n**3),
                 Fraction(1, 30)*nm2*(54 - 45*n + 9*n**2)),
    ]

    def gamma_q_ex(q):
        q = Fraction(q); fac = q * (n - 2 + q)
        return [
            ExactNum(0), ExactNum(fac), ExactNum(0), ExactNum(3 * nm2 * fac),
            ExactNum(-Fraction(2, 3)*nm2*fac*(-20 + 4*n), -Fraction(2, 3)*nm2*fac*(-6 - 6*q + 3*n*q + 3*q**2), 0),
            ExactNum(Fraction(1, 60)*nm2*fac*(-540 + 210*n + 150*n**2),
                     Fraction(1, 60)*nm2*fac*(3060 - 1080*n + 180*n**2 + 1440*q - 720*n*q - 720*q**2),
                     Fraction(1, 60)*nm2*fac*(-1 - n + 8*q - 8*n*q + 2*n**2*q - 4*q**2 + 2*n*q**2)),
        ]

    g = [ExactNum(0) for _ in range(7)]
    g[1] = ExactNum(Fraction(-1, 1) / b[2].r)
    for m in range(2, 6):
        res = ExactNum(0)
        gp = [ExactNum(0) for _ in range(7)]; gp[0] = ExactNum(1)
        for k in range(1, m + 2):
            gp = ps_mul_ex(gp, g, 6)
            if k >= 2: res = res + b[k] * gp[m + 1]
        g[m] = (-res) / (ExactNum(1) + ExactNum(2) * b[2] * g[1]).r

    bp = [ExactNum(0) for _ in range(6)]; bp[1] = ExactNum(1)
    gp = [ExactNum(0) for _ in range(6)]; gp[0] = ExactNum(1)
    for k in range(2, 7):
        gp = ps_mul_ex(gp, g[:6], 5)
        bp = [bp[i] + ExactNum(k) * b[k] * gp[i] for i in range(6)]
    dE_ex = [bp[i] for i in range(6)]
    dE_ex[0] = dE_ex[0] + ExactNum(2)
    dE_ex[1] = dE_ex[1] + ExactNum(1)

    def eval_dq(q):
        gq = gamma_q_ex(q)
        dq = [ExactNum(0) for _ in range(6)]
        gp_ = [ExactNum(0) for _ in range(6)]; gp_[0] = ExactNum(1)
        for k in range(1, 6):
            gp_ = ps_mul_ex(gp_, g[:6], 5)
            dq = [dq[i] + gq[k] * gp_[i] for i in range(6)]
        return dq

    dU_ex = eval_dq(1); dQ2_ex = eval_dq(2); dQ4_ex = eval_dq(4)

    assert dE_ex[0].r == 2 and dE_ex[1].r == 0 and dE_ex[2].r == Fraction(-1, 2) and dE_ex[3].r == Fraction(-1, 4)
    assert dE_ex[4].r == Fraction(-5, 16) and dE_ex[4].z3 == Fraction(-9, 16) and dE_ex[4].pi4 == 0
    assert dE_ex[5].r == Fraction(-5, 16) and dE_ex[5].z3 == Fraction(-53, 32) and dE_ex[5].pi4 == Fraction(3, 640)
    assert dU_ex[1].r == Fraction(3, 4) and dU_ex[2].r == Fraction(-3, 8) and dU_ex[3].r == Fraction(3, 8)
    assert dU_ex[4].r == Fraction(-27, 64) and dU_ex[4].z3 == Fraction(-3, 16)
    assert dU_ex[5].r == Fraction(15, 32) and dU_ex[5].z3 == Fraction(-3, 32) and dU_ex[5].pi4 == Fraction(1, 640)

    print("[3.1] Exact symbolic 5-loop (2+eps)D SU(2)_0 series (certified in Q + Q*zeta(3) + Q*pi^4):")
    for lbl, ser in [("Delta_E", dE_ex), ("Delta_U (Q=1)", dU_ex), ("Delta_{Q=2}", dQ2_ex), ("Delta_{Q=4}", dQ4_ex)]:
        print(f"  {lbl}:")
        for k in range(6):
            if k == 0 and ser[k].to_float() == 0.0: continue
            print(f"    eps^{k}: {ser[k]}  (= {ser[k].to_float():+.12f})")

    dE = [x.to_float() for x in dE_ex]
    dU = [x.to_float() for x in dU_ex]

    print("\n[3.2] Pade-Borel resummation (b=0): 4L benchmark (2603.09977 Table S1) vs 5L:")
    print("  Delta_E 4-loop (2603.09977 Table S1 benchmark):")
    for (m, nd), ref_re, ref_im in [((3, 1), 1.639, 0.050), ((2, 2), 1.943, 0.557), ((1, 3), 1.760, 0.008)]:
        re_v, im_v, _ = pade_borel_ray(dE, m, nd, 0.0)
        print(f"    [{m}/{nd}]: {re_v:.5f} +/- {im_v:.5f}  (2603.09977: {ref_re:.3f} +/- {ref_im:.3f})")
        assert abs(re_v - ref_re) < 0.002 and abs(im_v - ref_im) < 0.002

    print("  Delta_E 5-loop:")
    for m, nd in [(4, 1), (3, 2), (2, 3), (1, 4)]:
        re_v, im_v, poles = pade_borel_ray(dE, m, nd, 0.0)
        ps = ", ".join(f"{p.real:+.2f}" + (f"{p.imag:+.2f}i" if abs(p.imag) > 1e-3 else "") for p in poles)
        print(f"    [{m}/{nd}]: {re_v:.5f} +/- {im_v:.5f}  (poles: {ps})")
        if (m, nd) == (3, 2):
            assert abs(re_v - 1.95162) < 1e-4 and abs(im_v - 0.47622) < 1e-4
        if (m, nd) == (2, 3):
            assert abs(re_v - 1.95557) < 1e-4 and abs(im_v - 0.48459) < 1e-4

    print("  Delta_U 3-loop (2603.09977), 4-loop, and 5-loop (all positive real poles shown):")
    for tag, pades in [("3L", [(2, 1), (1, 2)]), ("4L", [(3, 1), (2, 2), (1, 3)]), ("5L", [(4, 1), (3, 2), (2, 3), (1, 4)])]:
        row = []
        for m, nd in pades:
            re_v, im_v, poles = pade_borel_ray(dU, m, nd, 0.0)
            pos = sorted([p.real for p in poles if abs(p.imag) < 1e-5 and p.real > 0])
            p_s = "[" + ",".join(f"+{x:.2f}" for x in pos) + "]" if pos else ""
            row.append(f"[{m}/{nd}]={re_v:.4f}+/-{im_v:.4f}{p_s}")
            if tag == "5L" and (m, nd) == (2, 3):
                assert len(pos) == 2 and abs(pos[0] - 1.336) < 0.01 and abs(pos[1] - 9.814) < 0.01
        print(f"    {tag}: " + "  |  ".join(row))

    print("  Delta_E & Delta_U 5L Borel-Leroy cross-check (b = 0.0, 0.5, 1.0, 2.0):")
    for b_l in (0.0, 0.5, 1.0, 2.0):
        e32, ie32, _ = pade_borel_ray(dE, 3, 2, b_l)
        e23, ie23, _ = pade_borel_ray(dE, 2, 3, b_l)
        u32, iu32, _ = pade_borel_ray(dU, 3, 2, b_l)
        u23, iu23, _ = pade_borel_ray(dU, 2, 3, b_l)
        print(f"    b={b_l:.1f}: dE[3/2]={e32:.4f}+/-{ie32:.4f}, dE[2/3]={e23:.4f}+/-{ie23:.4f} | "
              f"dU[3/2]={u32:.4f}+/-{iu32:.4f}, dU[2/3]={u23:.4f}+/-{iu23:.4f}")


# ==============================================================================
# SECTION 4: 18-MODE N_f=2+1 3D LPA FRG DECOUPLING, ANOMALY TRANSMISSION,
#            AND UNIVERSAL STRANGE-MASS CROSSOVER SCALING (0 < m_s < infty)
# ==============================================================================
def _mul5(a, b):
    a0, a1, a2, a3, a4 = a; b0, b1, b2, b3, b4 = b
    return (a0*b0, a0*b1+a1*b0, a0*b2+a1*b1+a2*b0, a0*b3+a1*b2+a2*b1+a3*b0, a0*b4+a1*b3+a2*b2+a3*b1+a4*b0)

def _inv5(a):
    a0, a1, a2, a3, a4 = a
    i0 = 1.0 / a0
    i1 = -(a1*i0) * i0
    i2 = -(a1*i1 + a2*i0) * i0
    i3 = -(a1*i2 + a2*i1 + a3*i0) * i0
    i4 = -(a1*i3 + a2*i2 + a3*i1 + a4*i0) * i0
    return (i0, i1, i2, i3, i4)

def _div5(n, d): return _mul5(n, _inv5(d))

def _mul3(a, b):
    a0, a1, a2 = a; b0, b1, b2 = b
    return (a0*b0, a0*b1+a1*b0, a0*b2+a1*b1+a2*b0)

def _inv3(a):
    a0, a1, a2 = a; i0 = 1.0 / a0
    i1 = -(a1*i0) * i0
    i2 = -(a1*i1 + a2*i0) * i0
    return (i0, i1, i2)

def _div3(n, d): return _mul3(n, _inv3(d))


def _numerical_18x18_eigs(x3, m2, g1, g2, c3):
    def eval_U(v18):
        S = v18[:9].reshape((3, 3)); P = v18[9:].reshape((3, 3))
        Phi = (S + 1j * P) * INV_SQRT2
        M = Phi.conj().T @ Phi
        I1 = float(np.trace(M).real)
        Mt = M - (I1 / 3.0) * np.eye(3)
        I2 = float(np.trace(Mt @ Mt).real)
        Id = float((np.linalg.det(Phi) + np.linalg.det(Phi.conj().T)).real)
        return m2 * I1 + g1 * (I1 ** 2) + g2 * I2 - c3 * Id
    v0 = np.zeros(18)
    for a in range(3): v0[a * 3 + a] = SQRT2 * x3[a]
    eps = 1e-4
    H = np.zeros((18, 18))
    u0 = eval_U(v0)
    for i in range(18):
        ei = np.zeros(18); ei[i] = eps
        H[i, i] = (eval_U(v0 + ei) - 2.0 * u0 + eval_U(v0 - ei)) / (eps ** 2)
        for j in range(i + 1, 18):
            ej = np.zeros(18); ej[j] = eps
            H[i, j] = H[j, i] = (eval_U(v0 + ei + ej) - eval_U(v0 + ei - ej)
                                 - eval_U(v0 - ei + ej) + eval_U(v0 - ei - ej)) / (4.0 * eps ** 2)
    return np.sort(np.linalg.eigvalsh(H))


def _nf2plus1_valley_W(k, rl0, L2e, L3e, L4e, xs0, Ls1, Lss, Lls, g2, c3):
    k2 = k * k
    A12 = 2.0 * xs0 * Lls - c3
    A22 = 2.0 * Ls1 + 4.0 * xs0 * xs0 * Lss
    al = -A12 / A22
    L2_fix = L2e + A12 * A12 / A22
    xs2 = (xs0*xs0, 2.0*xs0*al, al*al, 0.0, 0.0)
    rl = (rl0, 1.0, 0.0, 0.0, 0.0)
    mp = (0.0, L2e, 0.5*L3e, L4e/6.0, 0.0)
    Vll = (L2_fix, L3e, 0.5*L4e, 0.0, 0.0)
    Vs = (Ls1, Lls + Lss*xs2[1], Lss*xs2[2], 0.0, 0.0)
    t_pi = _inv5((k2, mp[1], mp[2], mp[3], 0.0))
    c2 = 2.0 * c3; g2_2 = 2.0 * g2
    t_a0 = _inv5((k2 + g2_2*rl0 + c2*xs0, mp[1] + g2_2 + c2*al, mp[2], mp[3], 0.0))
    a11 = (k2 + c2*xs0, mp[1] + c2*al, mp[2], mp[3], 0.0)
    a22 = (k2 + Vs[0], Vs[1], Vs[2], 0.0, 0.0)
    p_aa = _mul5(a11, a22); c32 = c3 * c3
    t_eta = _div5((a11[0]+a22[0], a11[1]+a22[1], a11[2]+a22[2], a11[3], a11[4]),
                  (p_aa[0] - c32*rl0, p_aa[1] - c32, p_aa[2], p_aa[3], p_aa[4]))
    rV = _mul5(rl, Vll)
    s11 = (k2 + 2.0*rV[0], mp[1] + 2.0*rV[1], mp[2] + 2.0*rV[2], mp[3] + 2.0*rV[3], 2.0*rV[4])
    s22 = (k2 + Vs[0] + 2.0*Lss*xs2[0], Vs[1] + 2.0*Lss*xs2[1], Vs[2] + 2.0*Lss*xs2[2], 0.0, 0.0)
    A12s = (A12, 2.0*Lls*al, 0.0, 0.0, 0.0)
    rA = _mul5(rl, _mul5(A12s, A12s))
    p_ss = _mul5(s11, s22)
    t_sig = _div5((s11[0]+s22[0], s11[1]+s22[1], s11[2]+s22[2], s11[3], s11[4]),
                  (p_ss[0]-rA[0], p_ss[1]-rA[1], p_ss[2]-rA[2], p_ss[3]-rA[3], p_ss[4]-rA[4]))
    DK = (k2 + Vs[0] + g2*rl0, Vs[1] + g2, Vs[2], 0.0, 0.0)
    OA = (SQRT2*g2*xs0 + c3*INV_SQRT2, SQRT2*g2*al, 0.0, 0.0, 0.0)
    rOA = _mul5(rl, _mul5(OA, OA)); DK2 = _mul5(DK, DK)
    t_K = _div5(DK, (DK2[0]-rOA[0], DK2[1]-rOA[1], DK2[2]-rOA[2], DK2[3]-rOA[3], DK2[4]-rOA[4]))
    pref = C0_LITIM * (k ** 5)
    return tuple(pref * (3.0*t_pi[j] + 3.0*t_a0[j] + t_eta[j] + t_sig[j] + 8.0*t_K[j]) for j in range(5))


def _nf2plus1_xs_theta_W(k, rl0, L2_fix, xs0, Ls1, Lss, Lls, g2, c3):
    k2 = k * k; pref = C0_LITIM * (k ** 5)
    eps_rl = 1e-30; rl = complex(rl0, eps_rl); drl = complex(0.0, eps_rl)
    xs2_s = (xs0*xs0, 2.0*xs0, 1.0)
    Vl = (c3*xs0 + L2_fix*drl, Lls*2.0*xs0, Lls)
    Vs = (Ls1 + Lls*drl, Lss*2.0*xs0, Lss)
    mp = (Vl[0] - c3*xs0, Vl[1] - c3, Vl[2])
    t_pi = _inv3((k2 + mp[0], mp[1], mp[2]))
    t_a0 = _inv3((k2 + 2.0*g2*rl + Vl[0] + c3*xs0, Vl[1] + c3, Vl[2]))
    a11 = (k2 + Vl[0] + c3*xs0, Vl[1] + c3, Vl[2]); a22 = (k2 + Vs[0], Vs[1], Vs[2])
    p_aa = _mul3(a11, a22)
    t_eta = _div3((a11[0]+a22[0], a11[1]+a22[1], a11[2]+a22[2]), (p_aa[0] - c3*c3*rl, p_aa[1], p_aa[2]))
    s11 = (k2 + 2.0*rl*L2_fix + mp[0], mp[1], mp[2])
    s22 = (k2 + Vs[0] + 2.0*Lss*xs2_s[0], Vs[1] + 2.0*Lss*xs2_s[1], Vs[2] + 2.0*Lss)
    A12sq = _mul3((2.0*Lls*xs0 - c3, 2.0*Lls, 0.0), (2.0*Lls*xs0 - c3, 2.0*Lls, 0.0))
    p_ss = _mul3(s11, s22)
    t_sig = _div3((s11[0]+s22[0], s11[1]+s22[1], s11[2]+s22[2]),
                  (p_ss[0]-rl*A12sq[0], p_ss[1]-rl*A12sq[1], p_ss[2]-rl*A12sq[2]))
    DK = (k2 + g2*rl + Vs[0], Vs[1], Vs[2])
    OAsq = _mul3((SQRT2*g2*xs0 + c3*INV_SQRT2, SQRT2*g2, 0.0), (SQRT2*g2*xs0 + c3*INV_SQRT2, SQRT2*g2, 0.0))
    DK2 = _mul3(DK, DK)
    t_K = _div3(DK, (DK2[0]-rl*OAsq[0], DK2[1]-rl*OAsq[1], DK2[2]-rl*OAsq[2]))
    W1_c = pref * (3.0*t_pi[1] + 3.0*t_a0[1] + t_eta[1] + t_sig[1] + 8.0*t_K[1])
    W2_c = pref * (3.0*t_pi[2] + 3.0*t_a0[2] + t_eta[2] + t_sig[2] + 8.0*t_K[2])
    dW_dxs = W1_c.real
    W_rsrs = (2.0 * W2_c.real - dW_dxs / xs0) / (4.0 * xs0 * xs0)
    W_rl_rs = (W1_c.imag / eps_rl) / (2.0 * xs0)
    if abs(c3) > 1e-14:
        D12 = k2 + c3*xs0 + g2*rl0
        S12 = k2 * (k2 + 2.0*c3*xs0 + 2.0*g2*rl0)
        dt_c3_12 = pref * 1.5 * (-8.0 * D12 * g2 * c3) / (S12 * S12)
        DK0 = k2 + Ls1 + g2*rl0
        OK_m_AK = math.sqrt(rl0) * (SQRT2*xs0*g2 + c3*INV_SQRT2)
        SK0 = DK0*DK0 - OK_m_AK*OK_m_AK
        dt_c3_K = pref * 2.0 * (-8.0 * DK0 * g2 * c3) / (SK0 * SK0)
        sr = math.sqrt(rl0)
        ms00 = k2 + 2.0*rl0*L2_fix; ms01 = sr*(2.0*xs0*Lls - c3); ms11 = k2 + Ls1 + 2.0*xs0*xs0*Lss
        detMs = ms00*ms11 - ms01*ms01
        gs00 = ms11/detMs; gs01 = -ms01/detMs; gs11 = ms00/detMs
        mp00 = k2 + 2.0*c3*xs0; mp01 = c3*sr; mp11 = k2 + Ls1
        detMp = mp00*mp11 - mp01*mp01
        gp00 = mp11/detMp; gp01 = -mp01/detMp; gp11 = mp00/detMp
        me00 = c3 * (-k2*(k2 + Ls1)*xs0 + c3*(2.0*k2 + c3*xs0)*rl0) / detMp
        me01 = c3 * sr * (-k2*(k2 + Ls1) - c3*c3*rl0) / detMp
        me11 = 2.0 * c3*c3 * (k2 + Ls1) * rl0 / detMp
        tr1 = (gs00*gs00 + gs01*gs01)*me00 + 2.0*gs01*(gs00 + gs11)*me01 + (gs01*gs01 + gs11*gs11)*me11
        b00 = c3*xs0; b01 = c3*sr
        bg00 = b00*gs00 + b01*gs01; bg01 = b00*gs01 + b01*gs11; bg10 = b01*gs00
        n00 = b00 + 2.0*(bg00*b00 + bg01*b01); n01 = b01 + 2.0*(bg00*b01); n11 = 2.0*(bg10*b01)
        tr2 = (gp00*gp00 + gp01*gp01)*n00 + 2.0*gp01*(gp00 + gp11)*n01 + (gp01*gp01 + gp11*gp11)*n11
        dt_c3 = dt_c3_12 + dt_c3_K + pref * (tr1 + tr2) / (rl0 * xs0)
    else:
        dt_c3 = 0.0
    return dW_dxs, W_rsrs, W_rl_rs, dt_c3


def _pure_ON_M4(N):
    def betas(x):
        kap, l2, l3, l4 = x
        rho = (kap, 1.0, 0.0, 0.0, 0.0)
        mp = (0.0, l2, 0.5*l3, l4/6.0, 0.0); Vll = (l2, l3, 0.5*l4, 0.0, 0.0)
        t_pi = _inv5((1.0, mp[1], mp[2], mp[3], 0.0))
        rV = _mul5(rho, Vll)
        t_sig = _inv5((1.0 + 2.0*rV[0], mp[1]+2.0*rV[1], mp[2]+2.0*rV[2], mp[3]+2.0*rV[3], 2.0*rV[4]))
        W = tuple(C0_LITIM * ((N - 1.0)*t_pi[j] + t_sig[j]) for j in range(5))
        dt_rl = -W[1] / l2
        return np.array([-kap + dt_rl, -l2 + 2.0*W[2] + l3*dt_rl, 6.0*W[3] + l4*dt_rl, l4 + 24.0*W[4]])
    sol = root(betas, [N/(6*np.pi**2), 20.0/N, 150.0/N, 500.0/N], tol=1e-14)
    x = sol.x
    J = np.column_stack([(betas(x + 1e-7*np.eye(4)[j]) - betas(x - 1e-7*np.eye(4)[j]))/2e-7 for j in range(4)])
    return float(x[0]), float(x[1]), float(-1.0 / sorted(np.linalg.eigvals(J).real)[0])


def run_investigation_4():
    print("\n" + "=" * 78)
    print("INVESTIGATION 4: 3D DECOUPLING, KMT TRANSMISSION & STRANGE-MASS CROSSOVER")
    print("=" * 78)

    m2, g1, g2, c3 = -0.35, 0.50, 0.80, 0.30
    Aq = 2*g1 - 2.0*g2/3.0
    xs_c = (c3 + math.sqrt(c3**2 - 4*Aq*m2)) / (2*Aq)
    hs_c = xs_c * (m2 + (2*g1 + 4.0*g2/3.0)*xs_c**2)
    eigs = _numerical_18x18_eigs([0.0, 0.0, xs_c], m2, g1, g2, c3)
    err_o4 = float(np.max(np.abs(eigs[0:4])))
    err_u1a = float(np.max(np.abs(eigs[4:8] - 2.0*c3*xs_c)))
    err_str9 = float(np.max(np.abs(eigs[8:17] - hs_c/xs_c)))
    err_sigs = float(abs(eigs[17] - (hs_c/xs_c + 4.0*(g1 + 2.0*g2/3.0)*xs_c**2)))
    print(f"[4.1] 18-mode N_f=2+1 Hessian spectrum at critical point (xl=0, xs={xs_c:.5f}, hs={hs_c:.5f}):")
    print(f"  4 light O(4) (sigma_l, pi)     : M^2 = {np.mean(eigs[0:4]):+.2e} (err vs 0        = {err_o4:.2e})")
    print(f"  4 light U(1)_A (eta_l, a_0)    : M^2 = {np.mean(eigs[4:8]):+.6f} (err vs 2 c3 xs  = {err_u1a:.2e})")
    print(f"  9 strange Goldstone (K,k,eta_s): M^2 = {np.mean(eigs[8:17]):+.6f} (err vs hs / xs  = {err_str9:.2e})")
    print(f"  1 radial strange (sigma_s)     : M^2 = {eigs[17]:+.6f} (err vs exact    = {err_sigs:.2e})")
    assert max(err_o4, err_u1a, err_str9, err_sigs) < 1e-6

    kap_o4, l2_o4, nu_o4 = _pure_ON_M4(4)
    print(f"\n[4.2] 18-mode N_f=2+1 3D LPA FRG flow (g1=0.80, g2=0.40, c3_UV=0.02) vs pure LPA 3D O(4) (kap*={kap_o4:.6f}, nu={nu_o4:.5f}):")

    def uv_state(m2_uv, g1_u, g2_u, c3_u, hs_u):
        L2_0 = 2*g1_u + g2_u/3.0; Lls_0 = 2*g1_u - 2*g2_u/3.0; Lss_0 = 2*g1_u + 4*g2_u/3.0
        def eqs(z):
            rl, xs = z
            return [m2_uv + L2_0*rl + Lls_0*xs*xs - c3_u*xs, 2*xs*(m2_uv + Lls_0*rl + Lss_0*xs*xs) - c3_u*rl - 2*hs_u]
        xs_g = max(0.3, (hs_u / max(Lss_0, 0.1))**(1.0/3.0), math.sqrt(max(-m2_uv/(2*g1_u), 0.1)))
        rl_g = max(0.1, (-m2_uv + c3_u*xs_g - Lls_0*xs_g*xs_g) / L2_0)
        sol = root(eqs, [rl_g, xs_g], tol=1e-13)
        rl0, xs0 = sol.x
        Ls1_0 = (hs_u + 0.5*c3_u*rl0) / xs0
        A12_0 = 2*xs0*Lls_0 - c3_u; A22_0 = 2*Ls1_0 + 4*xs0*xs0*Lss_0
        return np.array([rl0, L2_0 - A12_0*A12_0/A22_0, 0.0, 0.0, xs0, Lss_0, Lls_0, c3_u])

    def run_flow(m2_uv, g1_u, g2_u, c3_u, hs_u, t_end=-14.0, rtol=1e-10):
        y0 = uv_state(m2_uv, g1_u, g2_u, c3_u, hs_u)
        def rhs(t, y):
            kap, l2e, l3e, l4e, xs, Lss, Lls, c3v = y
            if kap <= 1e-6 or kap > 2.0 or l2e <= 1e-5 or xs <= 1e-7:
                return [0.0]*8
            k = math.exp(t); rl0 = k * kap; L2e = l2e * k; L3e = l3e; L4e = l4e / k
            Ls1 = (hs_u + 0.5*c3v*rl0) / xs
            A12 = 2*xs*Lls - c3v; A22 = 2*Ls1 + 4*xs*xs*Lss
            L2_fix = L2e + A12*A12/A22
            W = _nf2plus1_valley_W(k, rl0, L2e, L3e, L4e, xs, Ls1, Lss, Lls, g2_u, c3v)
            dW_dxs, W_rsrs, W_rl_rs, dt_c3 = _nf2plus1_xs_theta_W(k, rl0, L2_fix, xs, Ls1, Lss, Lls, g2_u, c3v)
            dt_rl = -W[1] / L2e
            dt_xs = (-dW_dxs - A12 * dt_rl) / A22
            return [-kap + dt_rl/k, -l2e + (2*W[2] + L3e*dt_rl)/k, 6*W[3] + L4e*dt_rl, l4e + 24*k*W[4], dt_xs, W_rsrs, W_rl_rs, dt_c3]
        def stop_ev(t, y): return min(y[0] - 2e-3, 1.0 - y[0], y[1] - 1e-3)
        stop_ev.terminal = True
        sol = solve_ivp(rhs, (0.0, t_end), y0, events=stop_ev, method="DOP853", rtol=rtol, atol=rtol*1e-2)
        return (1.0 if sol.y[0, -1] > 0.05 else -1.0), sol

    for hs, br in [(1e-3, (-0.456, -0.451)), (1e-2, (-0.479, -0.474)), (1e-1, (-0.680, -0.674)), (1.0, (-1.817, -1.811))]:
        lo, hi = br
        assert run_flow(lo, 0.80, 0.40, 0.02, hs, -11.0, 1e-9)[0] > 0
        assert run_flow(hi, 0.80, 0.40, 0.02, hs, -11.0, 1e-9)[0] < 0
        for step in range(28):
            mid = 0.5 * (lo + hi)
            s_m, _ = run_flow(mid, 0.80, 0.40, 0.02, hs, -9.0 if step < 12 else -13.0, 1e-9 if step < 12 else 1e-10)
            if s_m > 0: lo = mid
            else: hi = mid
        m2_c = 0.5 * (lo + hi)
        dm = 1e-7
        _, sp = run_flow(m2_c + dm, 0.80, 0.40, 0.02, hs, -14.0, 1e-11)
        _, sm = run_flow(m2_c - dm, 0.80, 0.40, 0.02, hs, -14.0, 1e-11)
        t_min = max(sp.t[-1], sm.t[-1]) + 0.3
        ts = np.linspace(0.0, t_min, 300)
        kp = np.interp(ts, sp.t[::-1], sp.y[0, ::-1])
        km = np.interp(ts, sm.t[::-1], sm.y[0, ::-1])
        dk = np.abs(km - kp); kc = 0.5 * (kp + km)
        valid = np.where((dk > 5e-6) & (dk < 4e-3) & (ts < min(-5.5, t_min*0.55)))[0]
        sel = valid[len(valid)//3:]
        nu_ir = float(-1.0 / np.polyfit(ts[sel], np.log(dk[sel]), 1)[0])
        tp = float(ts[sel[len(sel)//2]]); kp_s = math.exp(tp)
        yp = np.array([np.interp(tp, sm.t[::-1], sm.y[j, ::-1]) for j in range(8)])
        r_u1a = (2.0 * yp[7] * yp[4]) / (kp_s ** 2)
        r_k = ((hs + 0.5 * yp[7] * kp_s * yp[0]) / yp[4]) / (kp_s ** 2)
        print(f"  h_s={hs:7.1e}: m2_c={m2_c:+.8f} | kap_IR={yp[0]:.6f} | nu_IR={nu_ir:.5f} | "
              f"xs={yp[4]:.4f} c3={yp[7]:.4f} | M2_U1A/k2={r_u1a:.1e} M2_K/k2={r_k:.1e}")
        assert abs(yp[0] - kap_o4) / kap_o4 < 0.03 and abs(nu_ir - nu_o4) / nu_o4 < 0.015
        assert r_u1a > 1e4 and r_k > 1e4
        if hs == 1e-2:
            prof = []
            for tq in (-1.5, -3.0, -5.0, -7.0):
                idx = int(np.argmin(np.abs(ts - tq)))
                sl = (math.log(dk[idx + 3]) - math.log(dk[idx - 3])) / (ts[idx + 3] - ts[idx - 3])
                prof.append(f"t={tq:.1f}->nu_eff={-1.0/sl:.4f}(kap={kc[idx]:.5f})")
            print("    Finite-scale crossover profile (h_s=1e-2): " + ", ".join(prof))

    _, s0_lo = run_flow(-0.55, 0.80, 0.40, 0.0, 1e-2, -10.0, 1e-9)
    _, s0_hi = run_flow(-0.45, 0.80, 0.40, 0.0, 1e-2, -10.0, 1e-9)
    assert s0_lo.y[7, -1] == 0.0 and s0_hi.y[7, -1] == 0.0
    print("\n[4.3] Anomaly-free control (c3_UV=0, h_s=1e-2): c3(k) == 0.0 identically -> M^2_{U(1)_A} == 0 (8-mode U(2)xU(2) sector, NOT O(4)).")

    print("\n[4.4] Universal strange-mass crossover exponent phi_s = beta_3 * delta_3, T_c(m_s) - T_c(0) ~ m_s^{1/phi_s}:")
    for name, yt, dyt, dphi, ddphi in [
        ("3D O(18) exact LPA",        1.0/0.956107, 0.0,    0.5000, 0.0),
        ("3D O(18) 6-loop / large-N", 1.0/0.935,    0.005,  0.5075, 0.001),
        ("SU(3)_0 CFT (2603.09977)",  3.0 - 1.76,   0.67,   0.64,   0.02),
    ]:
        yh = 3.0 - dphi
        inv_phi = yt / yh
        d_inv_phi = inv_phi * math.sqrt((dyt / yt) ** 2 + (ddphi / yh) ** 2)
        print(f"  {name:26s}: y_t={yt:.4f}+/-{dyt:.4f}, y_h={yh:.4f}+/-{ddphi:.4f} | "
              f"1/phi_s={inv_phi:.4f}+/-{d_inv_phi:.4f} (phi_s={yh/yt:.3f})")
        if "SU(3)_0" in name:
            assert abs(inv_phi - 0.5254) < 1e-3 and abs(yh / yt - 1.903) < 0.01


def main():
    t0 = time.time()
    run_investigation_1()
    run_investigation_2()
    run_investigation_3()
    run_investigation_4()
    print("\n" + "=" * 78)
    print(f"ALL PC-3739 VERIFICATION CHECKS PASSED! Total runtime: {time.time() - t0:.2f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
