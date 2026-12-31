#!/usr/bin/env python3
"""
Verification script for PC-006241 (revision round 2 of issue #11833):
Explicit all-orders cyclic shallow BV_infty^Box algebra of 4D pure Yang-Mills theory
(flat Minkowski/Euclidean and curved 4-manifolds with a parallel non-null self-dual 2-form)
and constructive S_{r+1}-equivariant universal cobar generation of manifestly local
color-dual (BCJ) tree numerators.

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external packages).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import time
from math import comb
from itertools import combinations, permutations
from collections import defaultdict
import numpy as np
from scipy import sparse

T_START = time.time()


# =============================================================================
# PART 0: Exterior Algebra on R^4 (x) (C + C eps), |eps| = -1  (32-dim a_#)
# =============================================================================
FORMS = [c for p in range(5) for c in combinations(range(4), p)]
FIDX = {f: i for i, f in enumerate(FORMS)}
DEGS_32 = [len(FORMS[i]) if i < 16 else len(FORMS[i - 16]) - 1 for i in range(32)]
FORM_PARITY = np.array([(-1) ** len(f) for f in FORMS], dtype=complex)


def perm_sign(seq):
    s = 1
    arr = list(seq)
    for i in range(len(arr)):
        for j in range(i + 1, len(arr)):
            if arr[i] > arr[j]:
                arr[i], arr[j] = arr[j], arr[i]
                s = -s
    return s


def wedge_forms(f1, f2):
    if set(f1) & set(f2):
        return None, 0
    comb_f = list(f1) + list(f2)
    return tuple(sorted(comb_f)), perm_sign(comb_f)


W16 = np.zeros((16, 16, 16), dtype=complex)
for _a in range(16):
    for _b in range(16):
        _res, _sgn = wedge_forms(FORMS[_a], FORMS[_b])
        if _res is not None:
            W16[_a, FIDX[_res], _b] = _sgn
W16_2D = np.ascontiguousarray(W16.reshape(16, 256))


def w16(a, b):
    return (a @ W16_2D).reshape(16, 16) @ b


W16_2D_R = np.ascontiguousarray(W16.real.reshape(16, 256))
W16_P_2D_R = np.ascontiguousarray((W16.real * FORM_PARITY.real[None, None, :]).reshape(16, 256))


def mul2(x, y):
    out = np.zeros(32, dtype=complex)
    x0, x1 = x[:16], x[16:]
    y0, y1 = y[:16], y[16:]
    nx0 = x0.any(); nx1 = x1.any(); ny0 = y0.any(); ny1 = y1.any()
    if nx0:
        M0 = (x0 @ W16_2D_R).reshape(16, 16)
        if ny0:
            out[:16] = M0 @ y0
        if ny1:
            out[16:] = M0 @ y1
    if nx1 and ny0:
        out[16:] += (x1 @ W16_P_2D_R).reshape(16, 16) @ y0
    return out


# Canonical non-degenerate BV pairing G[a, b] = int (e_a . e_b)|_{e0123 eps} (degree -3)
G_PAIR = np.zeros((32, 32), dtype=complex)
for _a in range(32):
    for _b in range(32):
        _ea, _eb = _a // 16, _b // 16
        if _ea + _eb != 1:
            continue
        _fa, _fb = FORMS[_a % 16], FORMS[_b % 16]
        if len(_fa) + len(_fb) != 4:
            continue
        _res, _sgn = wedge_forms(_fa, _fb)
        if _res == (0, 1, 2, 3):
            G_PAIR[_a, _b] = _sgn if _ea == 0 else _sgn * ((-1) ** len(_fb))

E_OPS = [np.zeros((16, 16), dtype=complex) for _ in range(4)]
I_OPS = [np.zeros((16, 16), dtype=complex) for _ in range(4)]
for _mu in range(4):
    for _idx, _f in enumerate(FORMS):
        _res, _sgn = wedge_forms((_mu,), _f)
        if _res is not None:
            E_OPS[_mu][FIDX[_res], _idx] = _sgn
        if _mu in _f:
            _pos = _f.index(_mu)
            _rem = _f[:_pos] + _f[_pos + 1:]
            I_OPS[_mu][FIDX[_rem], _idx] = (-1) ** _pos

UNSHUFFLES = {}
for _n in range(0, 7):
    for _k in range(0, _n + 1):
        _lst = []
        for _I in combinations(range(_n), _k):
            _Iset = set(_I)
            _J = tuple(i for i in range(_n) if i not in _Iset)
            _mI = sum(1 << i for i in _I)
            _mJ = ((1 << _n) - 1) ^ _mI
            _lst.append((_I, _J, _mI, _mJ))
        UNSHUFFLES[(_n, _k)] = _lst


def koszul_sign(perm, degs):
    s = 1
    m = len(perm)
    for i in range(m):
        pi = perm[i]
        if degs[pi] & 1:
            for j in range(i + 1, m):
                if pi > perm[j] and (degs[perm[j]] & 1):
                    s = -s
    return s


def koszul_bracket_fast(op_mat, r, vecs, degs, op_deg=None):
    if r == 1:
        return op_mat @ vecs[0]
    full = (1 << r) - 1
    P = [None] * (full + 1)
    D_mask = [0] * (full + 1)
    for i in range(r):
        bit = 1 << i
        P[bit] = vecs[i]
        D_mask[bit] = degs[i]
    for mask in range(1, full + 1):
        lsb = mask & -mask
        rest = mask ^ lsb
        if rest != 0:
            dm = D_mask[lsb] + D_mask[rest]
            D_mask[mask] = dm
            if -1 <= dm <= 4 and P[lsb] is not None and P[rest] is not None:
                v = mul2(P[lsb], P[rest])
                if np.abs(v).max() > 1e-15:
                    P[mask] = v
    out = np.zeros(32, dtype=complex)
    lo_d, hi_d = (2, 3) if op_deg == -2 else ((3, 4) if op_deg == -4 else (-1, 4))
    for k_s in range(1, r + 1):
        sgn_k = (-1) ** (r - k_s)
        for I, J, mI, mJ in UNSHUFFLES[(r, k_s)]:
            dI = D_mask[mI]
            if dI < lo_d or dI > hi_d:
                continue
            pI = P[mI]
            if pI is None:
                continue
            if mJ != 0 and P[mJ] is None:
                continue
            Dp = op_mat @ pI
            if np.abs(Dp).max() < 1e-15:
                continue
            term = Dp if mJ == 0 else mul2(Dp, P[mJ])
            out += (sgn_k * koszul_sign(I + J, degs)) * term
    return out


def build_signature(sig="lorentzian"):
    if sig == "lorentzian":
        eta = np.diag([-1.0, 1.0, 1.0, 1.0])
        sigma = 1j
        c_z, c_w, c_3, c_g = -1j, -1j, -1j, 1j
    elif sig == "euclidean":
        eta = np.diag([1.0, 1.0, 1.0, 1.0])
        sigma = 1.0
        c_z, c_w, c_3, c_g = 1j, 1j, 1.0, -1.0
    else:
        raise ValueError(sig)

    star = np.zeros((16, 16), dtype=complex)
    for i, f in enumerate(FORMS):
        comp = tuple(x for x in range(4) if x not in f)
        neg = -1 if (sig == "lorentzian" and 0 in f) else 1
        star[FIDX[comp], i] = neg * perm_sign(f + comp)

    omega = np.zeros(16, dtype=complex)
    omega[FIDX[(0, 1)]] = 1.0
    omega[FIDX[(2, 3)]] = sigma

    P_plus = np.zeros((16, 16), dtype=complex)
    P_minus = np.zeros((16, 16), dtype=complex)
    for i, f in enumerate(FORMS):
        if len(f) == 2:
            P_plus[:, i] = 0.5 * (np.eye(16)[:, i] + (1.0 / sigma) * star[:, i])
            P_minus[:, i] = 0.5 * (np.eye(16)[:, i] - (1.0 / sigma) * star[:, i])

    D0_MAT = np.zeros((32, 32), dtype=complex)
    for i, f in enumerate(FORMS):
        D0_MAT[i, 16 + i] = (-1) ** len(f)
    DK_MATS = np.zeros((4, 32, 32), dtype=complex)
    HK_MATS = np.zeros((4, 32, 32), dtype=complex)
    for mu in range(4):
        s_mu = eta[mu, mu]
        DK_MATS[mu, :16, :16] = s_mu * E_OPS[mu]
        DK_MATS[mu, 16:, 16:] = s_mu * E_OPS[mu]
        HK_MATS[mu, :16, :16] = I_OPS[mu]
        HK_MATS[mu, 16:, 16:] = I_OPS[mu]

    def make_d(kv):
        return D0_MAT + np.tensordot(kv, DK_MATS, axes=1)

    def make_h_hash(kv):
        return np.tensordot(kv, HK_MATS, axes=1)

    f1 = np.zeros((32, 32), dtype=complex)
    g1 = np.zeros((32, 32), dtype=complex)
    for i, f in enumerate(FORMS):
        if len(f) == 2:
            v = np.zeros(16, dtype=complex)
            for j, fj in enumerate(FORMS):
                if omega[j] != 0:
                    res, sgn = wedge_forms(fj, f)
                    if res is not None:
                        v[FIDX[res]] += omega[j] * sgn
            f1[:16, i] = c_z * (star @ v)
        elif len(f) == 3:
            f1[:16, i] = c_3 * star[:, i]
            f1[16:, 16 + i] = -c_3 * star[:, i]
        elif len(f) == 4:
            for j in (FIDX[(0, 1)], FIDX[(2, 3)]):
                f1[16 + j, 16 + i] = c_w * omega[j] * star[FIDX[()], i]
            g1[FIDX[()], i] = c_g * star[FIDX[()], i]
            g1[16 + FIDX[()], 16 + i] = -c_g * star[FIDX[()], i]

    idx2 = [i for i, f in enumerate(FORMS) if len(f) == 2]
    U_p, S_p, _ = np.linalg.svd(P_plus[:, idx2], full_matrices=False)
    B_2p = U_p[:, S_p > 0.5]
    U_m, S_m, _ = np.linalg.svd(P_minus[:, idx2], full_matrices=False)
    B_2m = U_m[:, S_m > 0.5]

    P_tilde = np.zeros((32, 32), dtype=complex)
    P_tilde[:16, :16] = np.eye(16)
    P_tilde[16:, 16:] = P_plus.copy()
    for i, f in enumerate(FORMS):
        if len(f) >= 3:
            P_tilde[16 + i, 16 + i] = 1.0

    P_ideal = np.zeros((32, 32), dtype=complex)
    P_ideal[:16, :16] = P_minus.copy()
    for i, f in enumerate(FORMS):
        if len(f) >= 3:
            P_ideal[i, i] = 1.0

    P_a = P_tilde - P_ideal

    a_by_deg = {0: [], 1: [], 2: [], 3: []}
    v = np.zeros(32, dtype=complex); v[FIDX[()]] = 1.0; a_by_deg[0].append(v)
    for mu in range(4):
        v = np.zeros(32, dtype=complex); v[FIDX[(mu,)]] = 1.0; a_by_deg[1].append(v)
    for c in range(3):
        v = np.zeros(32, dtype=complex); v[16:] = B_2p[:, c]; a_by_deg[1].append(v)
    for c in range(3):
        v = np.zeros(32, dtype=complex); v[:16] = B_2p[:, c]; a_by_deg[2].append(v)
    for i, f in enumerate(FORMS):
        if len(f) == 3:
            v = np.zeros(32, dtype=complex); v[16 + i] = 1.0; a_by_deg[2].append(v)
    v = np.zeros(32, dtype=complex); v[16 + FIDX[(0, 1, 2, 3)]] = 1.0; a_by_deg[3].append(v)

    I_by_deg = {2: [], 3: [], 4: []}
    for c in range(3):
        v = np.zeros(32, dtype=complex); v[:16] = B_2m[:, c]; I_by_deg[2].append(v)
    for i, f in enumerate(FORMS):
        if len(f) == 3:
            v = np.zeros(32, dtype=complex); v[i] = 1.0; I_by_deg[3].append(v)
    v = np.zeros(32, dtype=complex); v[FIDX[(0, 1, 2, 3)]] = 1.0; I_by_deg[4].append(v)

    amb_by_deg = {d: [] for d in range(-1, 5)}
    for idx in range(32):
        va = np.zeros(32, dtype=complex); va[idx] = 1.0
        amb_by_deg[DEGS_32[idx]].append(va)

    return dict(
        sig=sig, eta=eta, sigma=sigma, star=star, omega=omega, P_plus=P_plus,
        f1=f1, g1=g1, make_d=make_d, make_h_hash=make_h_hash,
        P_tilde=P_tilde, P_ideal=P_ideal, P_a=P_a,
        a_by_deg=a_by_deg, I_by_deg=I_by_deg, amb_by_deg=amb_by_deg,
    )


class CyclicShallowBVAlgebra:
    """
    Explicit Koszul-simplicial (n <= 5) + formal-diffeomorphism PDE recursion (all n)
    cyclic shallow BV_infty^Box algebra on a_# -> a.
    """
    def __init__(self, ctx, umax=8):
        self.ctx = ctx
        self.f1 = ctx["f1"]
        self.g1 = ctx["g1"]
        self.eta = ctx["eta"]
        self.make_d = ctx["make_d"]
        self.make_h_hash = ctx["make_h_hash"]
        self._cache = {}
        self._cache_th = {}
        self._cache_psi = {}
        self._cache_th_pde = {}
        self.F = {k: (lambda v, d, kk=k: self._eval_K("F", self.f1, -2, kk, v, d)) for k in range(1, 6)}
        self.Gop = {k: (lambda v, d, kk=k: self._eval_K("G", self.g1, -4, kk, v, d)) for k in range(1, 6)}
        # Precompute affine representation of h(k) = H0 + sum_mu k[mu] * HK[mu]
        z4 = np.zeros(4)
        D0 = self.make_d(z4)
        self._H0 = -(D0 @ self.f1 - self.f1 @ D0)
        self._HK = np.zeros((4, 32, 32), dtype=complex)
        for mu in range(4):
            em = np.zeros(4); em[mu] = 1.0
            Dm = self.make_d(em) - D0
            self._HK[mu] = self.make_h_hash(em) - (Dm @ self.f1 - self.f1 @ Dm)
        # Linear flow psi_1(u) = exp(-(u f1 + u^2 g1)) = I - u f1 - u^2 g1 (exact by f1^2=g1^2=[f1,g1]=0)
        self.psi1 = [np.zeros((32, 32), dtype=complex) for _ in range(umax + 1)]
        self.psi1[0] = np.eye(32, dtype=complex)
        self.psi1[1] = -self.f1
        self.psi1[2] = -self.g1

    def clear_cache(self):
        self._cache.clear()
        self._cache_th.clear()
        self._cache_psi.clear()
        self._cache_th_pde.clear()

    @staticmethod
    def _canon_sym(vecs, degs):
        n = len(vecs)
        vbytes = [v.tobytes() for v in vecs]
        order = sorted(range(n), key=lambda i: (degs[i], vbytes[i]))
        ks = koszul_sign(order, degs)
        return (
            [vecs[i] for i in order],
            [degs[i] for i in order],
            tuple(degs[i] for i in order),
            tuple(vbytes[i] for i in order),
            ks,
        )

    def _eval_K(self, tag, op_mat, op_deg, r, vecs, degs):
        out_deg = sum(degs) + op_deg
        if out_deg < -1 or out_deg > 4:
            return np.zeros(32, dtype=complex)
        if r == 1:
            return op_mat @ vecs[0]
        if sum(1 for v in vecs if not v[:16].any()) >= 2:
            return np.zeros(32, dtype=complex)
        c_vecs, c_degs, c_dt, c_bt, ks = self._canon_sym(vecs, degs)
        key = (tag, r, c_dt, c_bt)
        res = self._cache.get(key)
        if res is None:
            res = koszul_bracket_fast(op_mat, r, c_vecs, c_degs, op_deg=op_deg)
            if len(self._cache) < 100000:
                self._cache[key] = res
        return ks * res

    def make_h(self, kv):
        return self._H0 + np.tensordot(kv, self._HK, axes=1)

    def comp_sym(self, fnA, degA, arA, fnB, degB, arB, vecs, degs):
        tot_deg = sum(degs) + degA + degB
        if tot_deg < -1 or tot_deg > 4:
            return np.zeros(32, dtype=complex)
        N = arA + arB - 1
        out = np.zeros(32, dtype=complex)
        for I, J, _, _ in UNSHUFFLES[(N, arB)]:
            b_deg = sum(degs[i] for i in I) + degB
            if b_deg < -1 or b_deg > 4:
                continue
            b_val = fnB([vecs[i] for i in I], [degs[i] for i in I])
            if np.abs(b_val).max() < 1e-15:
                continue
            ks = koszul_sign(I + J, degs)
            out += ks * fnA([b_val] + [vecs[j] for j in J], [b_deg] + [degs[j] for j in J])
        return out

    def nr_even(self, fnA, degA, arA, fnB, degB, arB, vecs, degs):
        return (self.comp_sym(fnA, degA, arA, fnB, degB, arB, vecs, degs)
                - self.comp_sym(fnB, degB, arB, fnA, degA, arA, vecs, degs))

    def theta2(self, vecs, degs):
        return mul2(vecs[0], vecs[1])

    def theta3(self, vecs, degs):
        return self.F[3](vecs, degs)

    def theta4(self, vecs, degs):
        out_deg = sum(degs) - 4
        if out_deg < -1 or out_deg > 4 or sum(1 for v in vecs if not v[:16].any()) >= 2:
            return np.zeros(32, dtype=complex)
        c_vecs, c_degs, c_dt, c_bt, ks = self._canon_sym(vecs, degs)
        key = (4, c_dt, c_bt)
        res = self._cache_th.get(key)
        if res is None:
            F = self.F
            res = (self.Gop[4](c_vecs, c_degs)
                   + 0.5 * self.nr_even(F[1], -2, 1, F[4], -2, 4, c_vecs, c_degs)
                   + 0.5 * self.nr_even(F[2], -2, 2, F[3], -2, 3, c_vecs, c_degs))
            if len(self._cache_th) < 100000:
                self._cache_th[key] = res
        return ks * res

    def theta5(self, vecs, degs):
        out_deg = sum(degs) - 6
        if out_deg < -1 or out_deg > 4 or sum(1 for v in vecs if not v[:16].any()) >= 2:
            return np.zeros(32, dtype=complex)
        c_vecs, c_degs, c_dt, c_bt, ks = self._canon_sym(vecs, degs)
        key = (5, c_dt, c_bt)
        res = self._cache_th.get(key)
        if res is None:
            F, Gop = self.F, self.Gop
            t_FG = (self.nr_even(F[1], -2, 1, Gop[5], -4, 5, c_vecs, c_degs)
                    + self.nr_even(F[2], -2, 2, Gop[4], -4, 4, c_vecs, c_degs)
                    + self.nr_even(Gop[1], -4, 1, F[5], -2, 5, c_vecs, c_degs)
                    + self.nr_even(Gop[2], -4, 2, F[4], -2, 4, c_vecs, c_degs)
                    + self.nr_even(Gop[3], -4, 3, F[3], -2, 3, c_vecs, c_degs))

            def _inner_FF(b, c, v, d):
                od = sum(d) - 4
                if od < -1 or od > 4 or sum(1 for x in v if not x[:16].any()) >= 2:
                    return np.zeros(32, dtype=complex)
                cv, cd, cdt, cbt, iks = self._canon_sym(v, d)
                ikey = ("FF", b, c, cdt, cbt)
                ires = self._cache.get(ikey)
                if ires is None:
                    ires = self.nr_even(F[b], -2, b, F[c], -2, c, cv, cd)
                    if len(self._cache) < 200000:
                        self._cache[ikey] = ires
                return iks * ires

            def nest(a, b, c):
                inner = lambda v, d, _b=b, _c=c: _inner_FF(_b, _c, v, d)
                return self.nr_even(F[a], -2, a, inner, -4, b + c - 1, c_vecs, c_degs)

            t_FFF = nest(1, 1, 5) + nest(1, 2, 4) + nest(2, 1, 4) + nest(2, 2, 3) + nest(3, 3, 1)
            res = 0.5 * t_FG + (1.0 / 6.0) * t_FFF
            if len(self._cache_th) < 100000:
                self._cache_th[key] = res
        return ks * res

    # All-arity recursion directly from u (D^2 psi_u)(v,w) + dpsi_u(v) . dpsi_u(w) = dpsi_u(T(v,w))
    def _pde_W(self, N, vecs, degs, max_u):
        W = [np.zeros(32, dtype=complex) for _ in range(max_u + 1)]
        x, y = vecs[N - 2], vecs[N - 1]
        dx, dy = degs[N - 2], degs[N - 1]
        pref_v, pref_d = vecs[:N - 2], degs[:N - 2]
        for a in range(2, N):
            b = N + 1 - a
            for I, J, _, _ in UNSHUFFLES[(N - 2, a - 1)]:
                sgn = koszul_sign(I + J, pref_d)
                tb = self.theta_pde(b, [pref_v[j] for j in J] + [x, y], [pref_d[j] for j in J] + [dx, dy])
                if np.max(np.abs(tb)) < 1e-15:
                    continue
                deg_tb = sum(pref_d[j] for j in J) + dx + dy + (4 - 2 * b)
                pa = self.eval_psi(a, [pref_v[i] for i in I] + [tb], [pref_d[i] for i in I] + [deg_tb], max_u)
                for k in range(max_u + 1):
                    W[k] += sgn * pa[k]
        for a in range(1, N):
            b = N - a
            for I, J, _, _ in UNSHUFFLES[(N - 2, a - 1)]:
                sgn = koszul_sign(I + (N - 2,) + J + (N - 1,), degs)
                pa = self.eval_psi(a, [pref_v[i] for i in I] + [x], [pref_d[i] for i in I] + [dx], max_u)
                pb = self.eval_psi(b, [pref_v[j] for j in J] + [y], [pref_d[j] for j in J] + [dy], max_u)
                for k1 in range(max_u + 1):
                    if np.max(np.abs(pa[k1])) < 1e-15:
                        continue
                    for k2 in range(max_u + 1 - k1):
                        if np.max(np.abs(pb[k2])) < 1e-15:
                            continue
                        W[k1 + k2] -= sgn * mul2(pa[k1], pb[k2])
        return W

    def eval_psi(self, n, vecs, degs, max_u):
        if n == 1:
            return [self.psi1[k] @ vecs[0] for k in range(max_u + 1)]
        eff_u = min(max_u, (sum(degs) + 3 - 2 * n) // 2)
        if eff_u < 0 or any(not v.any() for v in vecs) or sum(1 for v in vecs if not v[:16].any()) >= 2:
            return [np.zeros(32, dtype=complex) for _ in range(max_u + 1)]
        c_vecs, c_degs, c_dt, c_bt, ks = self._canon_sym(vecs, degs)
        key = (n, c_dt, c_bt)
        cached = self._cache_psi.get(key)
        if cached is not None and len(cached) > eff_u:
            out = [ks * cached[k] for k in range(eff_u + 1)]
            if eff_u < max_u:
                out.extend(np.zeros(32, dtype=complex) for _ in range(max_u - eff_u))
            return out
        W = self._pde_W(n, c_vecs, c_degs, eff_u + 1)
        thN = self.theta_pde(n, c_vecs, c_degs)
        res = [W[k + 1] + self.psi1[k + 1] @ thN for k in range(eff_u + 1)]
        if len(self._cache_psi) < 200000:
            self._cache_psi[key] = res
        out = [ks * res[k] for k in range(eff_u + 1)]
        if eff_u < max_u:
            out.extend(np.zeros(32, dtype=complex) for _ in range(max_u - eff_u))
        return out

    def theta_pde(self, n, vecs, degs):
        if n == 2:
            return mul2(vecs[0], vecs[1])
        out_deg = sum(degs) + 4 - 2 * n
        if out_deg < -1 or out_deg > 4 or any(not v.any() for v in vecs) or sum(1 for v in vecs if not v[:16].any()) >= 2:
            return np.zeros(32, dtype=complex)
        c_vecs, c_degs, c_dt, c_bt, ks = self._canon_sym(vecs, degs)
        key = (n, c_dt, c_bt)
        res = self._cache_th_pde.get(key)
        if res is not None:
            return ks * res
        res = -self._pde_W(n, c_vecs, c_degs, 0)[0]
        if len(self._cache_th_pde) < 200000:
            self._cache_th_pde[key] = res
        return ks * res

    def theta_n(self, n, vecs, degs):
        if n == 2: return self.theta2(vecs, degs)
        if n == 3: return self.theta3(vecs, degs)
        if n == 4: return self.theta4(vecs, degs)
        if n == 5: return self.theta5(vecs, degs)
        return self.theta_pde(n, vecs, degs)

    def comm_linear_with_map(self, op_fn, op_deg, map_fn, map_deg, vecs, degs, ks):
        ktot = sum(ks)
        out = op_fn(ktot) @ map_fn(vecs, degs)
        sign_base = -((-1) ** (op_deg * map_deg))
        for i in range(len(vecs)):
            prev = sum(degs[:i])
            sgn = sign_base * ((-1) ** (op_deg * prev))
            v2 = list(vecs); d2 = list(degs)
            v2[i] = op_fn(ks[i]) @ vecs[i]
            if np.max(np.abs(v2[i])) < 1e-15:
                continue
            d2[i] = degs[i] + op_deg
            out += sgn * map_fn(v2, d2)
        return out

    def b_n(self, n, vecs, degs, ks):
        return self.comm_linear_with_map(
            self.make_h, -1,
            lambda v, d: self.theta_n(n, v, d), 4 - 2 * n,
            vecs, degs, ks,
        )

    def nr_bracket_general(self, fnA, degA, arA, fnB, degB, arB, vecs, degs, ks):
        N = arA + arB - 1

        def comp(f1, d1, a1, f2, d2, a2):
            res = np.zeros(32, dtype=complex)
            for I, J, _, _ in UNSHUFFLES[(N, a2)]:
                val2 = f2([vecs[i] for i in I], [degs[i] for i in I], [ks[i] for i in I])
                if np.max(np.abs(val2)) < 1e-15:
                    continue
                ksgn = koszul_sign(I + J, degs)
                kI = sum(ks[i] for i in I)
                degI = sum(degs[i] for i in I) + d2
                res += ksgn * f1(
                    [val2] + [vecs[j] for j in J],
                    [degI] + [degs[j] for j in J],
                    [kI] + [ks[j] for j in J],
                )
            return res

        return (comp(fnA, degA, arA, fnB, degB, arB)
                - ((-1) ** (degA * degB)) * comp(fnB, degB, arB, fnA, degA, arA))


def rand_homog(by_deg, d, rng):
    basis = by_deg[d]
    coeffs = rng.normal(size=len(basis)) + 1j * rng.normal(size=len(basis))
    coeffs /= np.linalg.norm(coeffs)
    return sum(c * v for c, v in zip(coeffs, basis))


# =============================================================================
# SECTION 1 & 2: Linear Symplectic Isomorphism, Theorem 3 Proof Check, & n=2..6
# =============================================================================
def verify_section_1_and_2():
    print("=" * 78)
    print("SECTION 1 & 2: LINEAR ISOMORPHISM, CYCLICITY PROOF & SHALLOW BV_infty^Box (n=2..6)")
    print("=" * 78)

    # 2.0 Universal Theorem 3 proof check on a random ungraded Frobenius algebra R[x]/(x^4):
    # Verify Omega_u(phi) = J_{-u}(phi)^* J_u(phi) = Id and cyclicity through n=6 for random f1(+1), g1(-1)!
    d_toy = 4
    G_toy = np.fliplr(np.eye(d_toy))
    M_toy = np.zeros((d_toy, d_toy, d_toy))
    for i in range(d_toy):
        for j in range(d_toy - i):
            M_toy[i + j, i, j] = 1.0
    rng_t = np.random.default_rng(123)
    A_t = rng_t.normal(size=(d_toy, d_toy))
    f1_t = np.linalg.solve(G_toy, 0.5 * (G_toy @ A_t + (G_toy @ A_t).T))
    B_t = rng_t.normal(size=(d_toy, d_toy))
    g1_t = np.linalg.solve(G_toy, 0.5 * (G_toy @ B_t - (G_toy @ B_t).T))
    UMAX_T = 8
    L_t = np.zeros((UMAX_T + 1, d_toy, d_toy)); L_t[1] = -f1_t; L_t[2] = -g1_t
    psi1_t = np.zeros((UMAX_T + 1, d_toy, d_toy)); psi1_t[0] = np.eye(d_toy)
    cur_t = psi1_t.copy()
    for k in range(1, UMAX_T + 1):
        nxt_t = np.zeros_like(cur_t)
        for i in range(UMAX_T + 1):
            for j in range(UMAX_T + 1 - i):
                nxt_t[i + j] += cur_t[i] @ L_t[j]
        cur_t = nxt_t / k
        psi1_t += cur_t
    psi_t = {1: psi1_t}
    th_t = {2: M_toy.copy()}
    toy_cyc = {}
    for N in range(2, 7):
        mu = UMAX_T - (N - 1) + 1
        W = np.zeros((mu + 1,) + (d_toy,) * (N + 1))
        for a in range(2, N):
            b = N + 1 - a
            for I, J, _, _ in UNSHUFFLES[(N - 2, a - 1)]:
                cur_ord = I + J + (N - 2, N - 1)
                inv_ord = [0] * N
                for pos, orig in enumerate(cur_ord): inv_ord[orig] = pos + 1
                for k in range(mu + 1):
                    c = np.tensordot(psi_t[a][k], th_t[b], axes=([-1], [0]))
                    W[k] += np.transpose(c, (0,) + tuple(inv_ord))
        for a in range(1, N):
            b = N - a
            for I, J, _, _ in UNSHUFFLES[(N - 2, a - 1)]:
                cur_ord = I + (N - 2,) + J + (N - 1,)
                inv_ord = [0] * N
                for pos, orig in enumerate(cur_ord): inv_ord[orig] = pos + 1
                for k1 in range(mu + 1):
                    t1 = np.tensordot(M_toy, psi_t[a][k1], axes=([1], [0]))
                    for k2 in range(mu + 1 - k1):
                        t2 = np.tensordot(t1, psi_t[b][k2], axes=([1], [0]))
                        W[k1 + k2] -= np.transpose(t2, (0,) + tuple(inv_ord))
        if N >= 3:
            th_t[N] = -W[0]
        R = W.copy()
        for k in range(mu + 1):
            R[k] += np.tensordot(psi1_t[k], th_t[N], axes=([1], [0]))
        assert np.max(np.abs(R[0])) < 1e-13
        psiN = np.zeros((UMAX_T + 1,) + (d_toy,) * (N + 1))
        for k in range(mu):
            psiN[k] = R[k + 1]
        psi_t[N] = psiN
        T_cov = np.tensordot(G_toy, th_t[N], axes=([1], [0]))
        toy_cyc[N] = float(np.max(np.abs(T_cov - np.swapaxes(T_cov, 0, 1))) / np.max(np.abs(T_cov)))
        assert toy_cyc[N] < 1e-13
    # Verify Omega_u(phi) = J_{-u}(phi)^* J_u(phi) == I directly for random phi via exact 2D Taylor series
    # in (deg_phi <= 3, deg_u <= 2). Note (psi_u - psi_{-u})/u only receives odd powers of u, so it is regular at u=0!
    phi_t = 0.05 * rng_t.normal(size=d_toy)

    def mul_toy_vec(x, y):
        return np.einsum("cab,a,b->c", M_toy, x, y)

    KPHI, KU = 4, 3  # phi deg 0..3, u deg 0..2
    dpsi_p = np.zeros((KPHI, KU, d_toy, d_toy))
    psi_odd = np.zeros((KPHI, KU, d_toy))  # (psi_u - psi_{-u})/u = 2 * sum_{j>=0} u^{2j} psi_{2j+1}
    fact = 1.0
    for n in range(1, KPHI + 1):
        if n > 1: fact *= n
        for m in range(KU):
            # dpsi_u at phi^{n-1}, u^m: coeff 1/(n-1)!
            M_n = psi_t[n][m]
            for _ in range(n - 1): M_n = np.tensordot(M_n, phi_t, axes=([1], [0]))
            dpsi_p[n - 1, m] = M_n / (fact / n)
        if n < KPHI:
            for j in range((KU + 1) // 2):
                u_idx = 2 * j + 1
                if u_idx <= 3:
                    V_n = psi_t[n][u_idx]
                    for _ in range(n): V_n = np.tensordot(V_n, phi_t, axes=([1], [0]))
                    psi_odd[n, 2 * j] = 2.0 * V_n / fact
    # Compute E_prod = exp_mul(psi_odd) in 2D truncated power series (phi deg 0..3, u deg 0..2)
    def series_vec_mul(A, B):
        out = np.zeros((KPHI, KU, d_toy))
        for p1 in range(KPHI):
            for p2 in range(KPHI - p1):
                for u1 in range(KU):
                    for u2 in range(KU - u1):
                        out[p1 + p2, u1 + u2] += mul_toy_vec(A[p1, u1], B[p2, u2])
        return out
    E_prod = np.zeros((KPHI, KU, d_toy)); E_prod[0, 0, 0] = 1.0
    pw_s = E_prod.copy()
    for k in range(1, KPHI):
        pw_s = series_vec_mul(pw_s, psi_odd) / k
        E_prod += pw_s
    # Convert E_prod to multiplication operator M_E[p, u]
    M_E = np.einsum("cab,pua->pucb", M_toy, E_prod)
    # dpsi_{-u}^*
    dpsi_m_star = np.zeros_like(dpsi_p)
    for p in range(KPHI):
        for m in range(KU):
            sgn_u = (-1.0) ** m
            dpsi_m_star[p, m] = sgn_u * np.linalg.solve(G_toy, dpsi_p[p, m].T @ G_toy)
    def series_mat_mul(A, B):
        out = np.zeros((KPHI, KU, d_toy, d_toy))
        for p1 in range(KPHI):
            for p2 in range(KPHI - p1):
                for u1 in range(KU):
                    for u2 in range(KU - u1):
                        out[p1 + p2, u1 + u2] += A[p1, u1] @ B[p2, u2]
        return out
    Omega_ser = series_mat_mul(series_mat_mul(dpsi_m_star, M_E), dpsi_p)
    Omega_ser[0, 0] -= np.eye(d_toy)
    err_Omega = float(np.max(np.abs(Omega_ser)))
    assert err_Omega < 1e-13
    print(f"\n[THEOREM 3 UNIVERSAL CHECK on random Frobenius R[x]/(x^4)]")
    print(f"  Flat-connection pairing identity max|Omega_u(phi) - I| (deg_phi<=3, deg_u<=2) = {err_Omega:.2e}")
    print("  Relative cyclicity of theta_n (random f1*=+f1, g1*=-g1): "
          + ", ".join(f"n={k}:{toy_cyc[k]:.1e}" for k in range(2, 7)))

    # 2.0b Direct Z-graded Grassmann test of Theorem 3 on the actual 32-dim ambient a_# with odd coordinates:
    # Verifies graded adjoint A^* (with Koszul sign (-1)^{|e_a||e_g|}), M_E^* = M_E, and Omega_u(phi) = Id
    # over R = Lambda/truncated-poly(xi_1, xi_2, xi_3) with |xi_i| = 2 - |x_i| (including odd Grassmann xi_i).
    ctx_g = build_signature("lorentzian")
    alg_g = CyclicShallowBVAlgebra(ctx_g, umax=8)
    rng_g = np.random.default_rng(314)
    b_par = np.array([d % 2 for d in DEGS_32], dtype=int)
    G_inv = np.linalg.inv(G_PAIR)
    sgn_adj = np.array([[(-1.0) ** (b_par[a] * b_par[g]) for g in range(32)] for a in range(32)])
    M32 = np.zeros((32, 32, 32), dtype=complex)
    for _a in range(32):
        _ea = np.zeros(32, dtype=complex); _ea[_a] = 1.0
        for _c in range(32):
            _ec = np.zeros(32, dtype=complex); _ec[_c] = 1.0
            M32[:, _a, _c] = mul2(_ea, _ec)
    print("\n[THEOREM 3 Z-GRADED GRASSMANN CHECK on 32-dim a_# (odd + even coordinates)]")
    for xs_degs in [(1, 1, 2), (1, 1, 1)]:
        K_g = len(xs_degs)
        xi_degs = [(2 - d) % 2 for d in xs_degs]
        alg_g.clear_cache()
        xs_g = [rand_homog(ctx_g["amb_by_deg"], d, rng_g) for d in xs_degs]
        nM = 1 << K_g
        mask_par = [sum(xi_degs[i] for i in range(K_g) if (m >> i) & 1) % 2 for m in range(nM)]
        gr_sgn = np.zeros((nM, nM), dtype=float)
        for m1 in range(nM):
            l1 = [i for i in range(K_g) if (m1 >> i) & 1]
            for m2 in range(nM):
                if m1 & m2:
                    continue
                l2 = [i for i in range(K_g) if (m2 >> i) & 1]
                inv = sum(1 for a in l1 if xi_degs[a] for b in l2 if xi_degs[b] and a > b)
                gr_sgn[m1, m2] = (-1.0) ** inv

        def op_comp_g(A, B):
            out = np.zeros((nM, 32, 32), dtype=complex)
            for m2 in range(nM):
                if not np.any(B[m2]):
                    continue
                for m1 in range(nM):
                    s = gr_sgn[m2, m1]
                    if s != 0.0 and np.any(A[m1]):
                        out[m1 | m2] += s * (A[m1] @ B[m2])
            return out

        def op_adj_g(A, include_koszul=True):
            out = np.zeros((nM, 32, 32), dtype=complex)
            for m in range(nM):
                if not np.any(A[m]):
                    continue
                M = A[m].T @ G_PAIR
                if include_koszul:
                    M = M * sgn_adj
                out[m] = G_inv @ M
            return out

        def vec_mul_even_g(a_vec, b_vec):
            out = np.zeros((nM, 32), dtype=complex)
            for m1 in range(nM):
                if not np.any(a_vec[m1]):
                    continue
                for m2 in range(nM):
                    s = gr_sgn[m1, m2]
                    if s != 0.0 and np.any(b_vec[m2]):
                        ks = (-1.0) ** (mask_par[m1] * mask_par[m2])
                        out[m1 | m2] += (s * ks) * mul2(a_vec[m1], b_vec[m2])
            return out

        def pair_R_g(Y, Z):
            out = np.zeros(nM, dtype=complex)
            for m1 in range(nM):
                for a in range(32):
                    if abs(Y[m1, a]) < 1e-16:
                        continue
                    for m2 in range(nM):
                        s = gr_sgn[m1, m2]
                        if s != 0.0:
                            ks = (-1.0) ** (b_par[a] * mask_par[m2])
                            out[m1 | m2] += s * ks * Y[m1, a] * (G_PAIR[a, :] @ Z[m2])
            return out

        def apply_op_g(A, Y):
            out = np.zeros((nM, 32), dtype=complex)
            for m2 in range(nM):
                if not np.any(Y[m2]):
                    continue
                for m1 in range(nM):
                    s = gr_sgn[m2, m1]
                    if s != 0.0 and np.any(A[m1]):
                        out[m1 | m2] += s * (A[m1] @ Y[m2])
            return out

        KU_g, UMAX_g = 3, 3
        psi_ug = np.zeros((UMAX_g + 1, nM, 32), dtype=complex)
        dpsi_ug = np.zeros((KU_g, nM, 32, 32), dtype=complex)
        for m in range(nM):
            S = [i for i in range(K_g) if (m >> i) & 1]
            nS = len(S)
            ks_S = (-1.0) ** sum(xs_degs[S[a]] * xi_degs[S[b]] for a in range(nS) for b in range(a + 1, nS))
            if nS >= 1:
                vals = alg_g.eval_psi(nS, [xs_g[i] for i in S], [xs_degs[i] for i in S], UMAX_g)
                for uk in range(UMAX_g + 1):
                    psi_ug[uk, m] = ks_S * vals[uk]
            for alpha in range(32):
                ea = np.zeros(32, dtype=complex); ea[alpha] = 1.0
                vals_d = alg_g.eval_psi(nS + 1, [xs_g[i] for i in S] + [ea],
                                        [xs_degs[i] for i in S] + [DEGS_32[alpha]], KU_g - 1)
                for uk in range(KU_g):
                    dpsi_ug[uk, m, :, alpha] = ks_S * vals_d[uk]

        Yr = rng_g.normal(size=(nM, 32)) + 1j * rng_g.normal(size=(nM, 32))
        Zr = rng_g.normal(size=(nM, 32)) + 1j * rng_g.normal(size=(nM, 32))
        adj_ok = float(np.max(np.abs(pair_R_g(apply_op_g(dpsi_ug[1], Yr), Zr)
                                     - pair_R_g(Yr, apply_op_g(op_adj_g(dpsi_ug[1], True), Zr)))))
        adj_bad = float(np.max(np.abs(pair_R_g(apply_op_g(dpsi_ug[1], Yr), Zr)
                                      - pair_R_g(Yr, apply_op_g(op_adj_g(dpsi_ug[1], False), Zr)))))

        psi_odd_g = np.zeros((KU_g, nM, 32), dtype=complex)
        for j in range((KU_g + 1) // 2):
            psi_odd_g[2 * j] = 2.0 * psi_ug[2 * j + 1]
        E_g = np.zeros((KU_g, nM, 32), dtype=complex)
        E_g[0, 0, FIDX[()]] = 1.0
        pw_g = E_g.copy()
        for k in range(1, K_g + 1):
            nxt_g = np.zeros((KU_g, nM, 32), dtype=complex)
            for u1 in range(KU_g):
                for u2 in range(KU_g - u1):
                    nxt_g[u1 + u2] += vec_mul_even_g(pw_g[u1], psi_odd_g[u2])
            pw_g = nxt_g / float(k)
            E_g += pw_g
        ME_g = np.array([np.einsum("bac,ma->mbc", M32, E_g[uk]) for uk in range(KU_g)])
        err_ME_sa = float(max(np.max(np.abs(op_adj_g(ME_g[uk], True) - ME_g[uk])) for uk in range(KU_g)))

        def _eval_om_g(include_koszul):
            dm = np.array([((-1.0) ** uk) * op_adj_g(dpsi_ug[uk], include_koszul) for uk in range(KU_g)])
            def _scomp(A, B):
                out = np.zeros((KU_g, nM, 32, 32), dtype=complex)
                for u1 in range(KU_g):
                    for u2 in range(KU_g - u1):
                        out[u1 + u2] += op_comp_g(A[u1], B[u2])
                return out
            Om = _scomp(_scomp(dm, ME_g), dpsi_ug)
            Om[0, 0] -= np.eye(32)
            return float(np.max(np.abs(Om)))

        om_ok = _eval_om_g(True)
        om_bad = _eval_om_g(False)
        assert adj_ok < 1e-12 and adj_bad > 1.0 and err_ME_sa < 1e-14 and om_ok < 1e-13 and om_bad > 0.5
        print(f"  degs={xs_degs}: adj_err={adj_ok:.2e} (no-Koszul:{adj_bad:.2e}), "
              f"|M_E^*-M_E|={err_ME_sa:.1e}, |Omega_u(phi)-I|={om_ok:.2e} (no-Koszul:{om_bad:.2e})")

    for sig in ["lorentzian", "euclidean"]:
        ctx = build_signature(sig)
        alg = CyclicShallowBVAlgebra(ctx)
        P_tilde, P_ideal, P_a = ctx["P_tilde"], ctx["P_ideal"], ctx["P_a"]
        a_by_deg, I_by_deg, amb_by_deg = ctx["a_by_deg"], ctx["I_by_deg"], ctx["amb_by_deg"]
        f1, g1 = ctx["f1"], ctx["g1"]
        rng = np.random.default_rng(101 if sig == "lorentzian" else 202)

        # 1a. Pairing rank & descent to a
        rk_amb = np.linalg.matrix_rank(G_PAIR)
        err_GI = np.max(np.abs(P_ideal.T @ G_PAIR @ P_tilde))
        rk_a = np.linalg.matrix_rank(P_a.T @ G_PAIR @ P_a)
        assert rk_amb == 32 and err_GI < 1e-14 and rk_a == 16

        # 1b. Linear symplectic isomorphism
        k = rng.normal(size=4)
        D, Dm = ctx["make_d"](k), ctx["make_d"](-k)
        Hh, Hhm = ctx["make_h_hash"](k), ctx["make_h_hash"](-k)
        H, Hm = alg.make_h(k), alg.make_h(-k)
        k2 = float(k @ ctx["eta"] @ k)

        e_nilp = max(
            np.max(np.abs(f1 @ f1)), np.max(np.abs(g1 @ g1)),
            np.max(np.abs(f1 @ g1 - g1 @ f1)),
            np.max(np.abs(D @ D)), np.max(np.abs(Hh @ Hh)), np.max(np.abs(H @ H)),
        )
        e_box = np.max(np.abs(D @ H + H @ D - k2 * np.eye(32)))
        df1_m = D @ f1 - f1 @ D
        dg1_m = D @ g1 - g1 @ D
        hf1_m = Hh @ f1 - f1 @ Hh
        f1_df1_m = f1 @ df1_m - df1_m @ f1
        e_mc_u2 = np.max(np.abs(dg1_m + hf1_m + 0.5 * f1_df1_m))
        assert np.max(np.abs(f1_df1_m)) > 1.0 and e_mc_u2 < 1e-14
        e_iso = 0.0
        for u in (0.3, -0.7, 1.2 + 0.5j):
            L1 = u * f1 + (u ** 2) * g1
            e_iso = max(e_iso, np.max(np.abs((np.eye(32) + L1) @ (D + u * Hh) @ (np.eye(32) - L1) - (D + u * H))))
        e_H_sub = np.max(np.abs((np.eye(32) - P_tilde) @ H @ P_tilde))
        e_H_id = np.max(np.abs((np.eye(32) - P_ideal) @ H @ P_ideal))

        def check_cyc(Opk, Opmk, odeg, expected_s):
            err = 0.0
            for a in range(32):
                for b in range(32):
                    lhs = Opk[:, a] @ G_PAIR[:, b]
                    rhs = expected_s * ((-1) ** (odeg * DEGS_32[a])) * (G_PAIR[a, :] @ Opmk[:, b])
                    err = max(err, abs(lhs - rhs))
            return err

        e_cyc_lin = max(
            check_cyc(D, Dm, 1, -1),
            check_cyc(Hh, Hhm, -1, +1),
            check_cyc(f1, f1, -2, +1),
            check_cyc(g1, g1, -4, -1),
            check_cyc(H, Hm, -1, +1),
        )
        assert e_nilp < 1e-14 and e_box < 1e-13 and e_iso < 1e-13
        assert e_H_sub < 1e-14 and e_H_id < 1e-14 and e_cyc_lin < 1e-14
        print(f"\n[{sig.upper()}] Pairing ranks: amb={rk_amb}, a={rk_a}, <I,a_tilde>={err_GI:.2e}")
        print(f"  Linear iso: nilp={e_nilp:.2e}, [d,h]-k^2={e_box:.2e}, O(u^2)MC={e_mc_u2:.2e}, e^L1(d+uh_#)e^-L1-(d+uh)={e_iso:.2e}, "
              f"h-sub/id=({e_H_sub:.1e},{e_H_id:.1e}), cyc(d,h_#,f1,g1,h)={e_cyc_lin:.2e}")

        # 1c. Verify PDE recursion matches explicit Koszul-brace formulas for n=3,4,5 on full ambient a_#
        #     and demonstrate explicitly that individual Koszul pieces (e.g. F_2, F_4) are NOT cyclic
        if sig == "lorentzian":
            e_pde_match = {}
            for n_p, dt_p in [(3, (1, 2, 2)), (4, (1, 2, 2, 2)), (5, (1, 2, 2, 2, 3))]:
                alg.clear_cache()
                vs_p = [rand_homog(amb_by_deg, d, rng) for d in dt_p]
                th_k = alg.theta_n(n_p, vs_p, list(dt_p))
                th_p = alg.theta_pde(n_p, vs_p, list(dt_p))
                e_pde_match[n_p] = float(np.linalg.norm(th_k - th_p))
                assert e_pde_match[n_p] < 1e-13
            # Show F_2 = Lambda_2(0) is NOT cyclic (proving why naive Lambda_k cyclicity fails!)
            v2a, v2b, v1c = rand_homog(amb_by_deg, 2, rng), rand_homog(amb_by_deg, 2, rng), rand_homog(amb_by_deg, 1, rng)
            f2_lhs = alg.F[2]([v2a, v2b], [2, 2]) @ G_PAIR @ v1c
            f2_rhs = v2a @ G_PAIR @ alg.F[2]([v2b, v1c], [2, 1])
            f2_noncyc = min(abs(f2_lhs - f2_rhs), abs(f2_lhs + f2_rhs))
            assert f2_noncyc > 1e-3
            print(f"  PDE vs Koszul-brace match on a_#: n=3:{e_pde_match[3]:.1e}, n=4:{e_pde_match[4]:.1e}, n=5:{e_pde_match[5]:.1e} "
                  f"| non-cyclicity of Lambda_2(0)=F_2: min|lhs+-rhs|={f2_noncyc:.2e}")

        # 2a. Arity 2..6 subalgebra, ideal, cyclicity, BV-cyclicity, [h, b_n]=0, Depth 0
        make_box = lambda kv: (kv @ ctx["eta"] @ kv) * np.eye(32, dtype=complex)
        test_dts = {
            2: [(1, 1), (1, 2)],
            3: [(1, 1, 1), (1, 1, 2), (2, 1, 1)],
            4: [(1, 1, 1, 2), (1, 1, 2, 2), (2, 1, 1, 2)],
            5: [(1, 1, 1, 2, 2), (1, 1, 2, 2, 2)],
            6: [(1, 1, 2, 2, 2, 2)],
        }
        for n in [2, 3, 4, 5, 6]:
            err_sub = err_id = err_cyc = err_bvc = err_hb = err_d0 = 0.0
            max_th = max_rhs0 = 0.0
            for dt in test_dts[n]:
                alg.clear_cache()
                ds = list(dt)
                vs = [rand_homog(a_by_deg, d, rng) for d in ds]
                ks = [rng.normal(size=4) for _ in range(n)]
                k_last = -sum(ks)

                th = alg.theta_n(n, vs, ds)
                max_th = max(max_th, np.linalg.norm(P_a @ th))
                err_sub = max(err_sub, np.linalg.norm((np.eye(32) - P_tilde) @ th))

                d_I = 2 if (sum(ds[1:]) + 2 + (4 - 2 * n) <= 4) else 3
                v_I = rand_homog(I_by_deg, d_I, rng)
                th_I = alg.theta_n(n, [v_I] + vs[1:], [d_I] + ds[1:])
                err_id = max(err_id, np.linalg.norm((np.eye(32) - P_ideal) @ th_I))

                d0_th = 3 - (sum(ds) + 4 - 2 * n)
                if 0 <= d0_th <= 3:
                    x0 = rand_homog(a_by_deg, d0_th, rng)
                    lhs_c = th @ G_PAIR @ x0
                    rhs_c = vs[0] @ G_PAIR @ alg.theta_n(n, vs[1:] + [x0], ds[1:] + [d0_th])
                    swp_c = alg.theta_n(n, vs[:-1] + [x0], ds[:-1] + [d0_th]) @ G_PAIR @ vs[-1]
                    err_cyc = max(err_cyc, abs(lhs_c - rhs_c),
                                  abs(swp_c - ((-1) ** (d0_th * ds[-1])) * lhs_c))

                d0_b = 3 - (sum(ds) + 3 - 2 * n)
                if 0 <= d0_b <= 3:
                    x0b = rand_homog(a_by_deg, d0_b, rng)
                    bn = alg.b_n(n, vs, ds, ks)
                    bn_sh = alg.b_n(n, vs[1:] + [x0b], ds[1:] + [d0_b], ks[1:] + [k_last])
                    lhs_bv = (bn @ G_PAIR @ x0b) + ((-1) ** ds[0]) * (vs[0] @ G_PAIR @ bn_sh)
                    rhs_bv = 0.0j
                    for j in range(1, n):
                        vj = alg.make_h(ks[j]) @ vs[j]
                        if np.max(np.abs(vj)) < 1e-15:
                            continue
                        rhs_bv += -2.0 * ((-1) ** sum(ds[:j])) * (
                            vs[0] @ G_PAIR @ alg.theta_n(n, vs[1:j] + [vj] + vs[j + 1:] + [x0b],
                                                         ds[1:j] + [ds[j] - 1] + ds[j + 1:] + [d0_b])
                        )
                    err_bvc = max(err_bvc, abs(lhs_bv - rhs_bv))

                hb = alg.comm_linear_with_map(alg.make_h, -1, lambda v, d, kk=ks: alg.b_n(n, v, d, kk), 3 - 2 * n, vs, ds, ks)
                err_hb = max(err_hb, np.linalg.norm(P_a @ hb))

                # Depth 0: [d, b_n] + 1/2 sum [b_k, b_l] = [Box, theta_n]
                lhs0 = alg.comm_linear_with_map(ctx["make_d"], 1, lambda v, d, kk=ks: alg.b_n(n, v, d, kk), 3 - 2 * n, vs, ds, ks)
                for k_ar in range(2, (n + 1) // 2 + 1):
                    l_ar = n + 1 - k_ar
                    wt = 0.5 if k_ar == l_ar else 1.0
                    lhs0 = lhs0 + wt * alg.nr_bracket_general(
                        lambda v, d, kk, ka=k_ar: alg.b_n(ka, v, d, kk), 3 - 2 * k_ar, k_ar,
                        lambda v, d, kk, la=l_ar: alg.b_n(la, v, d, kk), 3 - 2 * l_ar, l_ar,
                        vs, ds, ks,
                    )
                rhs0 = alg.comm_linear_with_map(make_box, 0, lambda v, d: alg.theta_n(n, v, d), 4 - 2 * n, vs, ds, ks)
                err_d0 = max(err_d0, np.linalg.norm(P_a @ (lhs0 - rhs0)))
                max_rhs0 = max(max_rhs0, np.linalg.norm(P_a @ rhs0))

            assert err_sub < 1e-13 and err_id < 1e-13 and err_cyc < 1e-13 and err_bvc < 1e-12
            assert err_hb < 1e-12 and err_d0 < 1e-11 and max_th > 0.1
            print(f"  n={n}: sub={err_sub:.1e}, id={err_id:.1e}, cyc(th)={err_cyc:.1e}, BV-cyc(b)={err_bvc:.1e}, "
                  f"[h,b]={err_hb:.1e}, Depth0={err_d0:.1e} (|th|_a={max_th:.2f}, |RHS|={max_rhs0:.2f})")

        # Physical degree-1 truncation check: theta_4(a^1^4) = 0, b_3(a^1^3) != 0
        v1_4 = [rand_homog(a_by_deg, 1, rng) for _ in range(4)]
        th4_a1 = np.linalg.norm(P_a @ alg.theta4(v1_4, [1, 1, 1, 1]))
        b3_a1 = np.linalg.norm(P_a @ alg.b_n(3, v1_4[:3], [1, 1, 1], [rng.normal(size=4) for _ in range(3)]))
        assert th4_a1 < 1e-14 and b3_a1 > 1e-3
        print(f"  Degree-1 sector: |theta_4(a^1^4)|={th4_a1:.2e} (vanishes), |b_3(a^1^3)|={b3_a1:.4f} (nonzero)")

        # 2b. Depth -2 coherence & Depth -1 homotopy Poisson (Lorentzian, N=2..5)
        if sig == "lorentzian":
            def bar_theta(n, vecs, vdegs):
                xdegs = [vd + 1 for vd in vdegs]
                sgn = ((-1) ** (n * (n - 1) // 2)) * ((-1) ** sum((n - 1 - i) * vdegs[i] for i in range(n)))
                return sgn * alg.theta_n(n, vecs, xdegs)

            def bar_b(n, vecs, vdegs, ks):
                xdegs = [vd + 1 for vd in vdegs]
                sgn = ((-1) ** (n * (n - 1) // 2)) * ((-1) ** sum((n - 1 - i) * vdegs[i] for i in range(n)))
                return sgn * alg.b_n(n, vecs, xdegs, ks)

            def apply_Theta_k(k, singletons, pairs, triples):
                W_list = ([("S", x, x[1] - 1) for x in singletons]
                          + [("P", x, x[0][1] + x[1][1] - 1) for x in pairs]
                          + [("T", x, x[0][1] + x[1][1] + x[2][1] - 1) for x in triples])
                W_degs = [w[2] for w in W_list]
                m = len(W_list)
                if m < k - 1:
                    return []
                s_map = (-1) ** (k - 1)
                results = []
                for I, J, _, _ in UNSHUFFLES[(m, k - 1)]:
                    sub = [W_list[i] for i in I]; rem = [W_list[j] for j in J]
                    nP = sum(1 for w in sub if w[0] == "P"); nT = sum(1 for w in sub if w[0] == "T")
                    if (nP == 0 and nT == 0) or nT > 1 or (nT == 1 and nP > 0) or nP > 2:
                        continue
                    ksgn = koszul_sign(I + J, W_degs)
                    ord_S = [idx for idx, w in enumerate(sub) if w[0] == "S"]
                    ord_R = [idx for idx, w in enumerate(sub) if w[0] != "S"]
                    perm_sub = ord_S + ord_R
                    sgn_sort = koszul_sign(perm_sub, [w[2] for w in sub])
                    sub_s = [sub[idx] for idx in perm_sub]
                    sgn_des = (-1) ** sum((k - 2 - a) * sub_s[a][2] for a in range(k - 1))
                    base_sgn = s_map * ksgn * sgn_sort * sgn_des
                    S_it = [w[1] for w in sub_s[:len(ord_S)]]
                    Sv = [x[0] for x in S_it]; Sd = [x[1] for x in S_it]; Sk = [x[2] for x in S_it]
                    kS = sum(Sk, np.zeros(4))
                    if nP == 1 and nT == 0:
                        (u1, ud1, uk1), (u2, ud2, uk2) = sub_s[-1][1]
                        vo = bar_theta(k, Sv + [u1, u2], Sd + [ud1, ud2])
                        if np.max(np.abs(vo)) > 1e-15:
                            vdo = sum(Sd) + ud1 + ud2 + (3 - k)
                            results.append((base_sgn, [("S", (vo, vdo, kS + uk1 + uk2), vdo - 1)] + rem))
                    elif nT == 1 and nP == 0:
                        (u1, ud1, uk1), (u2, ud2, uk2), (u3, ud3, uk3) = sub_s[-1][1]
                        D2 = (3 - k) + sum(Sd)
                        v12 = bar_theta(k, Sv + [u1, u2], Sd + [ud1, ud2])
                        if np.max(np.abs(v12)) > 1e-15:
                            vd12 = D2 + ud1 + ud2
                            results.append((base_sgn, [("P", ((v12, vd12, kS + uk1 + uk2), (u3, ud3, uk3)), vd12 + ud3 - 1)] + rem))
                        v23 = bar_theta(k, Sv + [u2, u3], Sd + [ud2, ud3])
                        if np.max(np.abs(v23)) > 1e-15:
                            vd23 = D2 + ud2 + ud3
                            results.append((base_sgn * ((-1) ** (ud1 * D2)), [("P", ((u1, ud1, uk1), (v23, vd23, kS + uk2 + uk3)), ud1 + vd23 - 1)] + rem))
                    elif nP == 2 and nT == 0:
                        (u1, ud1, uk1), (u2, ud2, uk2) = sub_s[-2][1]
                        (u3, ud3, uk3), (u4, ud4, uk4) = sub_s[-1][1]
                        D3 = (3 - k) + sum(Sd)
                        swp = -((-1) ** ((ud1 + ud2) * (ud3 + ud4)))
                        for (au, bu, cu, du, xs, fst) in [
                            ((u1, ud1, uk1), (u2, ud2, uk2), (u3, ud3, uk3), (u4, ud4, uk4), (-1) ** (ud1 * D3), True),
                            ((u2, ud2, uk2), (u1, ud1, uk1), (u3, ud3, uk3), (u4, ud4, uk4), (-1) ** (ud2 * (ud3 + ud4)), False),
                            ((u3, ud3, uk3), (u4, ud4, uk4), (u1, ud1, uk1), (u2, ud2, uk2), swp * ((-1) ** (ud3 * D3)), True),
                            ((u4, ud4, uk4), (u3, ud3, uk3), (u1, ud1, uk1), (u2, ud2, uk2), swp * ((-1) ** (ud4 * (ud1 + ud2))), False),
                        ]:
                            vo = bar_theta(k, Sv + [bu[0], cu[0], du[0]], Sd + [bu[1], cu[1], du[1]])
                            if np.max(np.abs(vo)) > 1e-15:
                                vd = D3 + bu[1] + cu[1] + du[1]
                                it = (vo, vd, kS + bu[2] + cu[2] + du[2])
                                results.append((base_sgn * xs, [("P", (au, it) if fst else (it, au), au[1] + vd - 1)] + rem))
                return results

            def apply_B_k(k, singletons, pairs):
                W_list = [("S", x, x[1] - 1) for x in singletons] + [("P", x, x[0][1] + x[1][1] - 1) for x in pairs]
                W_degs = [w[2] for w in W_list]
                m = len(W_list)
                if m < k:
                    return []
                s_map = (-1) ** k
                results = []
                for I, J, _, _ in UNSHUFFLES[(m, k)]:
                    sub = [W_list[i] for i in I]; rem = [W_list[j] for j in J]
                    nP = sum(1 for w in sub if w[0] == "P")
                    if nP > 1:
                        continue
                    ksgn = koszul_sign(I + J, W_degs)
                    ord_S = [idx for idx, w in enumerate(sub) if w[0] == "S"]
                    ord_P = [idx for idx, w in enumerate(sub) if w[0] == "P"]
                    perm_sub = ord_S + ord_P
                    sgn_sort = koszul_sign(perm_sub, [w[2] for w in sub])
                    sub_s = [sub[idx] for idx in perm_sub]
                    sgn_des = (-1) ** sum((k - 1 - a) * sub_s[a][2] for a in range(k))
                    base_sgn = s_map * ksgn * sgn_sort * sgn_des
                    S_it = [w[1] for w in sub_s[:len(ord_S)]]
                    Sv = [x[0] for x in S_it]; Sd = [x[1] for x in S_it]; Sk = [x[2] for x in S_it]
                    kS = sum(Sk, np.zeros(4))
                    if nP == 0:
                        if k == 1:
                            vo = ctx["make_d"](Sk[0]) @ Sv[0]; vdo = Sd[0] + 1; ko = Sk[0]
                        else:
                            vo = bar_b(k, Sv, Sd, Sk); vdo = sum(Sd) + (2 - k); ko = kS
                        if np.max(np.abs(vo)) > 1e-15:
                            results.append((base_sgn, [("S", (vo, vdo, ko), vdo - 1)] + rem))
                    else:
                        (u1, ud1, uk1), (u2, ud2, uk2) = sub_s[-1][1]
                        if k == 1:
                            v1 = ctx["make_d"](uk1) @ u1; vd1 = ud1 + 1; k1 = uk1
                            v2 = ctx["make_d"](uk2) @ u2; vd2 = ud2 + 1; k2 = uk2
                        else:
                            v1 = bar_b(k, Sv + [u1], Sd + [ud1], Sk + [uk1]); vd1 = sum(Sd) + ud1 + (2 - k); k1 = kS + uk1
                            v2 = bar_b(k, Sv + [u2], Sd + [ud2], Sk + [uk2]); vd2 = sum(Sd) + ud2 + (2 - k); k2 = kS + uk2
                        if np.max(np.abs(v1)) > 1e-15:
                            results.append((base_sgn, [("P", ((v1, vd1, k1), (u2, ud2, uk2)), vd1 + ud2 - 1)] + rem))
                        if np.max(np.abs(v2)) > 1e-15:
                            results.append((base_sgn * (-((-1) ** (ud1 * ud2))), [("P", ((v2, vd2, k2), (u1, ud1, uk1)), vd2 + ud1 - 1)] + rem))
                return results

            def eval_Th_comp(k, l, S, P, T):
                out = np.zeros(32, dtype=complex)
                for c1, W1 in apply_Theta_k(l, S, P, T):
                    S1 = [w[1] for w in W1 if w[0] == "S"]; P1 = [w[1] for w in W1 if w[0] == "P"]; T1 = [w[1] for w in W1 if w[0] == "T"]
                    ord1 = [i for i, w in enumerate(W1) if w[0] == "S"] + [i for i, w in enumerate(W1) if w[0] == "P"] + [i for i, w in enumerate(W1) if w[0] == "T"]
                    so = koszul_sign(ord1, [w[2] for w in W1])
                    for c2, W2 in apply_Theta_k(k, S1, P1, T1):
                        if len(W2) == 1 and W2[0][0] == "S":
                            out += (c1 * so * c2) * W2[0][1][0]
                return out

            for N, dt in [(3, (1, 1, 1)), (4, (1, 1, 2, 2)), (5, (1, 1, 1, 1, 2))]:
                alg.clear_cache()
                items = [(rand_homog(a_by_deg, d, rng), d - 1, rng.normal(size=4)) for d in dt]
                tT = [P_a @ eval_Th_comp(k, N + 1 - k, items[:N - 3], [], [(items[N - 3], items[N - 2], items[N - 1])]) for k in range(2, N)]
                eT = np.linalg.norm(sum(tT))
                ePP = 0.0
                if N >= 4:
                    tPP = [P_a @ eval_Th_comp(k, N + 1 - k, items[:N - 4], [(items[N - 4], items[N - 3]), (items[N - 2], items[N - 1])], []) for k in range(2, N)]
                    ePP = np.linalg.norm(sum(tPP))
                assert eT < 1e-13 and ePP < 1e-13
                print(f"  Depth -2 coherence N={N} {dt}: err(triple)={eT:.2e}" + (f", err(pair,pair)={ePP:.2e}" if N >= 4 else ""))

            for N, dt in [(2, (1, 1)), (3, (1, 1, 2)), (4, (1, 1, 2, 2)), (5, (1, 1, 1, 2, 2))]:
                alg.clear_cache()
                items = [(rand_homog(a_by_deg, d, rng), d - 1, rng.normal(size=4)) for d in dt]
                S_in = items[:N - 2]; P_in = [(items[N - 2], items[N - 1])]
                tot = np.zeros(32, dtype=complex); mxt = 0.0
                for k in range(1, N):
                    l = N + 1 - k
                    tk = np.zeros(32, dtype=complex)
                    for c1, W1 in apply_Theta_k(l, S_in, P_in, []):
                        S1 = [w[1] for w in W1 if w[0] == "S"]; P1 = [w[1] for w in W1 if w[0] == "P"]
                        ord1 = [i for i, w in enumerate(W1) if w[0] == "S"] + [i for i, w in enumerate(W1) if w[0] == "P"]
                        so = koszul_sign(ord1, [w[2] for w in W1])
                        for c2, W2 in apply_B_k(k, S1, P1):
                            if len(W2) == 1 and W2[0][0] == "S":
                                tk += (c1 * so * c2) * W2[0][1][0]
                    for c1, W1 in apply_B_k(k, S_in, P_in):
                        S1 = [w[1] for w in W1 if w[0] == "S"]; P1 = [w[1] for w in W1 if w[0] == "P"]
                        ord1 = [i for i, w in enumerate(W1) if w[0] == "S"] + [i for i, w in enumerate(W1) if w[0] == "P"]
                        so = koszul_sign(ord1, [w[2] for w in W1])
                        for c2, W2 in apply_Theta_k(l, S1, P1, []):
                            if len(W2) == 1 and W2[0][0] == "S":
                                tk += (c1 * so * c2) * W2[0][1][0]
                    mxt = max(mxt, np.linalg.norm(P_a @ tk))
                    tot += tk
                eP = np.linalg.norm(P_a @ tot)
                assert eP < 1e-13
                print(f"  Depth -1 homotopy Poisson N={N} {dt}: err={eP:.2e} (|term|={mxt:.3f})")


# =============================================================================
# SECTION 3: Curved-Space Check on Fubini-Study CP^2 (d, h, Box, f1, g1 & arity 2, 3)
# =============================================================================
def verify_section_3_curved_cp2():
    print("\n" + "=" * 78)
    print("SECTION 3: CURVED-SPACE CHECK ON FUBINI-STUDY CP^2 (EXACT 3-JET ARITHMETIC)")
    print("  Scope: linear (d_#, h_#, h, Box_HdR, f1, g1) + arity 2, 3 (theta_2, b_2, theta_3, b_3)")
    print("  (Arities n >= 4 on curved space follow from Theorems 1-3; not separately run in 3-jets.)")
    print("=" * 78)

    monoms = []
    for deg_m in range(4):
        def gen_m(d, start=0):
            if d == 0:
                yield ()
                return
            for i in range(start, 4):
                for rest in gen_m(d - 1, i):
                    yield (i,) + rest
        monoms.extend(gen_m(deg_m))
    NJET = len(monoms)
    assert NJET == 35

    counts = [tuple(m.count(k) for k in range(4)) for m in monoms]
    cidx = {c: i for i, c in enumerate(counts)}
    prod_rules = [[] for _ in range(NJET)]
    for gi, g in enumerate(counts):
        for ai, a in enumerate(counts):
            if all(a[k] <= g[k] for k in range(4)):
                bi = cidx[tuple(g[k] - a[k] for k in range(4))]
                cf = 1
                for k in range(4):
                    cf *= comb(g[k], a[k])
                prod_rules[gi].append((ai, bi, cf))

    J_MUL_T = np.zeros((NJET, NJET, NJET), dtype=float)
    for gi, rules in enumerate(prod_rules):
        for ai, bi, cf in rules:
            J_MUL_T[ai, gi, bi] = cf
    J_MUL_2D = np.ascontiguousarray(J_MUL_T.reshape(NJET, NJET * NJET))

    def j_mul(f, g):
        return (f @ J_MUL_2D).reshape(NJET, NJET) @ g

    def j_const(val):
        v = np.zeros(NJET, dtype=complex); v[0] = val; return v

    def j_inv(f):
        inv = np.zeros(NJET, dtype=complex); inv[0] = 1.0 / f[0]
        for gi in range(1, NJET):
            s = sum(cf * f[ai] * inv[bi] for ai, bi, cf in prod_rules[gi] if bi < gi)
            inv[gi] = -s / f[0]
        return inv

    def j_sqrt(f):
        sq_j = np.zeros(NJET, dtype=complex); sq_j[0] = np.sqrt(f[0])
        for gi in range(1, NJET):
            s = sum(cf * sq_j[ai] * sq_j[bi] for ai, bi, cf in prod_rules[gi] if 0 < ai < gi and 0 < bi < gi)
            sq_j[gi] = (f[gi] - s) / (2.0 * sq_j[0])
        return sq_j

    def j_diff(f, mu):
        out = np.zeros(NJET, dtype=complex)
        for mi, c in enumerate(counts):
            if sum(c) <= 2:
                c2 = list(c); c2[mu] += 1
                out[mi] = f[cidx[tuple(c2)]]
        return out

    def j_coord(mu, val):
        v = np.zeros(NJET, dtype=complex); v[0] = val
        c = [0, 0, 0, 0]; c[mu] = 1; v[cidx[tuple(c)]] = 1.0
        return v

    p0 = np.array([0.37, -0.52, 0.29, 0.44])
    X = [j_coord(mu, p0[mu]) for mu in range(4)]
    z = [X[0] + 1j * X[1], X[2] + 1j * X[3]]
    zb = [X[0] - 1j * X[1], X[2] - 1j * X[3]]
    r = j_const(1.0) + j_mul(z[0], zb[0]) + j_mul(z[1], zb[1])
    rinv = j_inv(r); rinv2 = j_mul(rinv, rinv)
    h_ab = [[(rinv if a == b else np.zeros(NJET, dtype=complex)) - j_mul(j_mul(zb[a], z[b]), rinv2)
             for b in range(2)] for a in range(2)]
    dz = [np.array([1, 1j, 0, 0]), np.array([0, 0, 1, 1j])]
    dzb = [np.array([1, -1j, 0, 0]), np.array([0, 0, 1, -1j])]

    g_dn = [[np.zeros(NJET, dtype=complex) for _ in range(4)] for _ in range(4)]
    om_dn = [[np.zeros(NJET, dtype=complex) for _ in range(4)] for _ in range(4)]
    for mu in range(4):
        for nu in range(4):
            gm = sum(0.5 * h_ab[a][b] * (dz[a][mu] * dzb[b][nu] + dz[a][nu] * dzb[b][mu]) for a in range(2) for b in range(2))
            om = sum(0.5j * h_ab[a][b] * (dz[a][mu] * dzb[b][nu] - dz[a][nu] * dzb[b][mu]) for a in range(2) for b in range(2))
            g_dn[mu][nu] = gm.real.astype(complex)
            om_dn[mu][nu] = om.real.astype(complex)

    perms4 = [(p, perm_sign(p)) for p in permutations(range(4))]
    perms3 = [(p, perm_sign(p)) for p in permutations(range(3))]
    detg = sum(s * j_mul(j_mul(g_dn[0][p[0]], g_dn[1][p[1]]), j_mul(g_dn[2][p[2]], g_dn[3][p[3]])) for p, s in perms4)
    sqrtg = j_sqrt(detg); inv_detg = j_inv(detg)
    g_up = [[None] * 4 for _ in range(4)]
    for mu in range(4):
        for nu in range(4):
            minor = [[g_dn[i][j] for j in range(4) if j != mu] for i in range(4) if i != nu]
            cof = ((-1) ** (mu + nu)) * sum(s * j_mul(j_mul(minor[0][p[0]], minor[1][p[1]]), minor[2][p[2]]) for p, s in perms3)
            g_up[mu][nu] = j_mul(cof, inv_detg)

    Gamma = [[[sum(0.5 * j_mul(g_up[lam][sig], j_diff(g_dn[sig][nu], mu) + j_diff(g_dn[sig][mu], nu) - j_diff(g_dn[mu][nu], sig))
                   for sig in range(4)) for nu in range(4)] for mu in range(4)] for lam in range(4)]

    R_max = 0.0
    Ric = np.zeros((4, 4), dtype=complex)
    for rho in range(4):
        for sig in range(4):
            for mu in range(4):
                for nu in range(4):
                    Rval = (j_diff(Gamma[rho][nu][sig], mu)[0] - j_diff(Gamma[rho][mu][sig], nu)[0]
                            + sum(Gamma[rho][mu][l][0] * Gamma[l][nu][sig][0] - Gamma[rho][nu][l][0] * Gamma[l][mu][sig][0] for l in range(4)))
                    R_max = max(R_max, abs(Rval))
                    if rho == mu:
                        Ric[sig, nu] += Rval
    e_nabla_om = max(
        np.max(np.abs((j_diff(om_dn[mu][nu], rho) - sum(j_mul(Gamma[l][rho][mu], om_dn[l][nu]) + j_mul(Gamma[l][rho][nu], om_dn[mu][l]) for l in range(4)))[:5]))
        for rho in range(4) for mu in range(4) for nu in range(4)
    )
    assert R_max > 1.0 and np.max(np.abs(Ric)) > 1.0 and e_nabla_om < 1e-14

    STAR = [[np.zeros(NJET, dtype=complex) for _ in range(16)] for _ in range(16)]
    for i, f_in in enumerate(FORMS):
        p = len(f_in)
        for j, f_out in enumerate(FORMS):
            if len(f_out) != 4 - p:
                continue
            b_comp = tuple(x for x in range(4) if x not in f_out)
            sgn_bf = perm_sign(b_comp + f_out)
            val = np.zeros(NJET, dtype=complex)
            for perm in permutations(range(p)):
                prod = j_const(1.0)
                for k in range(p):
                    prod = j_mul(prod, g_up[b_comp[k]][f_in[perm[k]]])
                val += perm_sign(perm) * prod
            STAR[j][i] = sgn_bf * j_mul(sqrtg, val)

    def apply_star16(alpha):
        return [sum((j_mul(STAR[j][i], alpha[i]) for i in range(16) if np.any(STAR[j][i])), np.zeros(NJET, dtype=complex)) for j in range(16)]

    def apply_d16(alpha):
        out = [np.zeros(NJET, dtype=complex) for _ in range(16)]
        for i, f in enumerate(FORMS):
            for mu in range(4):
                res, sgn = wedge_forms((mu,), f)
                if res is not None:
                    out[FIDX[res]] += sgn * j_diff(alpha[i], mu)
        return out

    def apply_del16(alpha):
        return apply_star16(apply_d16(apply_star16(alpha)))

    def wedge16(a, b):
        out = [np.zeros(NJET, dtype=complex) for _ in range(16)]
        for i, fi in enumerate(FORMS):
            if not np.any(a[i]):
                continue
            for j, fj in enumerate(FORMS):
                if not np.any(b[j]):
                    continue
                res, sgn = wedge_forms(fi, fj)
                if res is not None:
                    out[FIDX[res]] += sgn * j_mul(a[i], b[j])
        return out

    def mul32(x, y):
        u1, l1 = x[:16], x[16:]
        u2, l2 = y[:16], y[16:]
        u = wedge16(u1, u2)
        l_a = wedge16(u1, l2)
        u2p = [((-1) ** len(FORMS[i])) * u2[i] for i in range(16)]
        l_b = wedge16(l1, u2p)
        return u + [l_a[i] + l_b[i] for i in range(16)]

    omega16 = [np.zeros(NJET, dtype=complex) for _ in range(16)]
    for mu in range(4):
        for nu in range(mu + 1, 4):
            omega16[FIDX[(mu, nu)]] = om_dn[mu][nu]
    star_om = apply_star16(omega16)
    e_sd_om = max(np.max(np.abs(star_om[i] - omega16[i])) for i in range(16))
    assert e_sd_om < 1e-13

    def apply_d_hash(psi):
        u, l = psi[:16], psi[16:]
        du = apply_d16(u); dl = apply_d16(l)
        for i, f in enumerate(FORMS):
            du[i] = du[i] + ((-1) ** len(f)) * l[i]
        return du + dl

    def apply_h_hash(psi):
        return apply_del16(psi[:16]) + apply_del16(psi[16:])

    def apply_f1(psi):
        u, l = psi[:16], psi[16:]
        fu = [np.zeros(NJET, dtype=complex) for _ in range(16)]
        fl = [np.zeros(NJET, dtype=complex) for _ in range(16)]
        u2 = [u[i] if len(FORMS[i]) == 2 else np.zeros(NJET, dtype=complex) for i in range(16)]
        fu[0] = 1j * apply_star16(wedge16(omega16, u2))[0]
        u3 = [u[i] if len(FORMS[i]) == 3 else np.zeros(NJET, dtype=complex) for i in range(16)]
        su3 = apply_star16(u3)
        for i, f in enumerate(FORMS):
            if len(f) == 1: fu[i] = su3[i]
        l3 = [l[i] if len(FORMS[i]) == 3 else np.zeros(NJET, dtype=complex) for i in range(16)]
        sl3 = apply_star16(l3)
        for i, f in enumerate(FORMS):
            if len(f) == 1: fl[i] = -sl3[i]
        l4 = [l[i] if len(FORMS[i]) == 4 else np.zeros(NJET, dtype=complex) for i in range(16)]
        s4 = apply_star16(l4)[0]
        for i, f in enumerate(FORMS):
            if len(f) == 2: fl[i] = 1j * j_mul(omega16[i], s4)
        return fu + fl

    def apply_g1(psi):
        u, l = psi[:16], psi[16:]
        gu = [np.zeros(NJET, dtype=complex) for _ in range(16)]
        gl = [np.zeros(NJET, dtype=complex) for _ in range(16)]
        u4 = [u[i] if len(FORMS[i]) == 4 else np.zeros(NJET, dtype=complex) for i in range(16)]
        l4 = [l[i] if len(FORMS[i]) == 4 else np.zeros(NJET, dtype=complex) for i in range(16)]
        gu[0] = -apply_star16(u4)[0]
        gl[0] = +apply_star16(l4)[0]
        return gu + gl

    def zero32(): return [np.zeros(NJET, dtype=complex) for _ in range(32)]
    def add32(a, b, ca=1.0, cb=1.0): return [ca * a[i] + cb * b[i] for i in range(32)]
    def apply_H(psi): return add32(apply_h_hash(psi), add32(apply_d_hash(apply_f1(psi)), apply_f1(apply_d_hash(psi)), 1.0, -1.0), 1.0, -1.0)
    def apply_Box(psi): return add32(apply_d_hash(apply_h_hash(psi)), apply_h_hash(apply_d_hash(psi)))
    def val0_norm(a, b=None): return max(abs(a[i][0] - (0.0 if b is None else b[i][0])) for i in range(32))

    rng = np.random.default_rng(999)
    psi = [(rng.normal(size=NJET) + 0.3j * rng.normal(size=NJET)) for _ in range(32)]

    e_d2 = val0_norm(apply_d_hash(apply_d_hash(psi)))
    e_hh2 = val0_norm(apply_h_hash(apply_h_hash(psi)))
    e_h2 = val0_norm(apply_H(apply_H(psi)))
    e_dh = val0_norm(add32(apply_d_hash(apply_H(psi)), apply_H(apply_d_hash(psi))), apply_Box(psi))
    e_bf1 = val0_norm(apply_Box(apply_f1(psi)), apply_f1(apply_Box(psi)))
    e_bg1 = val0_norm(apply_Box(apply_g1(psi)), apply_g1(apply_Box(psi)))

    u_val = 0.73
    def apply_expL(x, sgn=1.0):
        res = [v.copy() for v in x]; term = [v.copy() for v in x]
        for k in range(1, 6):
            term = [sgn * v / k for v in add32(apply_f1(term), apply_g1(term), u_val, u_val ** 2)]
            res = add32(res, term)
        return res
    B1_lhs = apply_expL(add32(apply_d_hash(apply_expL(psi, -1.0)), apply_h_hash(apply_expL(psi, -1.0)), 1.0, u_val), +1.0)
    B1_rhs = add32(apply_d_hash(psi), apply_H(psi), 1.0, u_val)
    e_exp = val0_norm(B1_lhs, B1_rhs)

    def proj_sd(alpha16, sign=+1.0):
        a2 = [alpha16[i] if len(FORMS[i]) == 2 else np.zeros(NJET, dtype=complex) for i in range(16)]
        sa2 = apply_star16(a2)
        return [0.5 * (a2[i] + sign * sa2[i]) for i in range(16)]

    def leak_sub(x):
        asd_out = proj_sd(x[16:], -1.0)
        return max(max(abs(x[16 + i][0]) for i, f in enumerate(FORMS) if len(f) <= 1),
                   max(abs(asd_out[i][0]) for i in range(16)))

    def leak_id(x):
        sd_u_out = proj_sd(x[:16], +1.0)
        return max(max(abs(x[i][0]) for i, f in enumerate(FORMS) if len(f) <= 1),
                   max(abs(sd_u_out[i][0]) for i in range(16)),
                   max(abs(x[16 + i][0]) for i in range(16)))

    psi_sub = [v.copy() for v in psi[:16]] + [np.zeros(NJET, dtype=complex) for _ in range(16)]
    sd_l2 = proj_sd(psi[16:], +1.0)
    for i, f in enumerate(FORMS):
        if len(f) == 2: psi_sub[16 + i] = sd_l2[i]
        elif len(f) >= 3: psi_sub[16 + i] = psi[16 + i]
    e_h_sub_cp2 = leak_sub(apply_H(psi_sub))

    psi_id = zero32()
    asd_u2 = proj_sd(psi[:16], -1.0)
    for i, f in enumerate(FORMS):
        if len(f) == 2: psi_id[i] = asd_u2[i]
        elif len(f) >= 3: psi_id[i] = psi[i]
    e_h_id_cp2 = leak_id(apply_H(psi_id))

    assert max(e_d2, e_hh2, e_h2, e_dh, e_bf1, e_bg1, e_exp, e_h_sub_cp2, e_h_id_cp2) < 1e-11
    print(f"  CP^2 curvature at p0={p0.tolist()}: max|Riem|={R_max:.4f}, max|Ric|={np.max(np.abs(Ric)):.4f}")
    print(f"  Parallel self-dual Kahler form: |nabla omega|={e_nabla_om:.2e}, |*omega - omega|={e_sd_om:.2e}")
    print(f"  Linear (d_#,h_#,h,Box,f1,g1): |d_#^2|={e_d2:.2e}, |h_#^2|={e_hh2:.2e}, |h^2|={e_h2:.2e}, "
          f"|[d_#,h]-Box_HdR|={e_dh:.2e}")
    print(f"  Commutation & iso: |[Box_HdR,f1]|={e_bf1:.2e}, |[Box_HdR,g1]|={e_bg1:.2e}, "
          f"|e^L1(d+uh_#)e^-L1-(d+uh)|={e_exp:.2e}")
    print(f"  Curved subalgebra/ideal preservation of h: sub={e_h_sub_cp2:.2e}, ideal={e_h_id_cp2:.2e}")

    # Arity 2 and 3 curved-space operations on CP^2: theta_2, b_2, theta_3 = F_3, b_3 = [h, theta_3]
    def theta3_cp2(vs, ds):
        out = zero32()
        for k_s in range(1, 4):
            sgn_k = (-1) ** (3 - k_s)
            for I, J, _, _ in UNSHUFFLES[(3, k_s)]:
                pI = vs[I[0]]
                for idx in I[1:]: pI = mul32(pI, vs[idx])
                Dp = apply_f1(pI)
                if not J:
                    term = Dp
                else:
                    pJ = vs[J[0]]
                    for idx in J[1:]: pJ = mul32(pJ, vs[idx])
                    term = mul32(Dp, pJ)
                out = add32(out, term, 1.0, sgn_k * koszul_sign(I + J, ds))
        return out

    def b2_cp2(x, y, dx, dy):
        t = apply_H(mul32(x, y))
        t = add32(t, mul32(apply_H(x), y), 1.0, -1.0)
        t = add32(t, mul32(x, apply_H(y)), 1.0, -((-1) ** dx))
        return t

    def b3_cp2(vs, ds):
        t = apply_H(theta3_cp2(vs, ds))
        for i in range(3):
            v2 = list(vs); v2[i] = apply_H(vs[i])
            d2 = list(ds); d2[i] = ds[i] - 1
            t = add32(t, theta3_cp2(v2, d2), 1.0, -((-1) ** sum(ds[:i])))
        return t

    rng_c = np.random.default_rng(7777)
    def rand_sec_a(deg):
        raw = [(rng_c.normal(size=NJET) + 0.3j * rng_c.normal(size=NJET)) for _ in range(32)]
        out = zero32()
        if deg == 1:
            for i, f in enumerate(FORMS):
                if len(f) == 1: out[i] = raw[i]
            sd = proj_sd(raw[16:], +1.0)
            for i, f in enumerate(FORMS):
                if len(f) == 2: out[16 + i] = sd[i]
        elif deg == 2:
            sd = proj_sd(raw[:16], +1.0)
            for i, f in enumerate(FORMS):
                if len(f) == 2: out[i] = sd[i]
            for i, f in enumerate(FORMS):
                if len(f) == 3: out[16 + i] = raw[16 + i]
        return out

    x1, x2, x3, x0 = rand_sec_a(1), rand_sec_a(1), rand_sec_a(2), rand_sec_a(1)
    ds3 = [1, 1, 2]
    th3 = theta3_cp2([x1, x2, x3], ds3)
    raw_i = [(rng_c.normal(size=NJET) + 0.3j * rng_c.normal(size=NJET)) for _ in range(32)]
    vI2 = zero32(); asd_i = proj_sd(raw_i[:16], -1.0)
    for i, f in enumerate(FORMS):
        if len(f) == 2: vI2[i] = asd_i[i]
    e_th3_sub = leak_sub(th3)
    e_th3_id = leak_id(theta3_cp2([vI2, x2, x3], [2, 1, 2]))
    cyc_lhs = mul32(th3, x0)[16 + 15][0]
    cyc_rhs = mul32(x1, theta3_cp2([x2, x3, x0], [1, 2, 1]))[16 + 15][0]
    e_th3_cyc = abs(cyc_lhs - cyc_rhs)
    assert abs(cyc_lhs) > 1e-2

    d_th3 = apply_d_hash(th3)
    for i in range(3):
        v2 = [x1, x2, x3]; v2[i] = apply_d_hash(v2[i]); d2 = list(ds3); d2[i] += 1
        d_th3 = add32(d_th3, theta3_cp2(v2, d2), 1.0, -((-1) ** sum(ds3[:i])))
    S3 = apply_H(mul32(mul32(x1, x2), x3))
    S3 = add32(S3, mul32(apply_H(mul32(x1, x2)), x3), 1.0, -1.0)
    S3 = add32(S3, mul32(x1, apply_H(mul32(x2, x3))), 1.0, -((-1) ** ds3[0]))
    S3 = add32(S3, mul32(x2, apply_H(mul32(x1, x3))), 1.0, -((-1) ** ((ds3[0] + 1) * ds3[1])))
    S3 = add32(S3, mul32(mul32(apply_H(x1), x2), x3), 1.0, +1.0)
    S3 = add32(S3, mul32(mul32(x1, apply_H(x2)), x3), 1.0, +((-1) ** ds3[0]))
    S3 = add32(S3, mul32(mul32(x1, x2), apply_H(x3)), 1.0, +((-1) ** (ds3[0] + ds3[1])))
    e_cp2_d1_3 = val0_norm(add32(S3, d_th3))

    db2 = apply_d_hash(b2_cp2(x1, x2, 1, 1))
    db2 = add32(db2, b2_cp2(apply_d_hash(x1), x2, 2, 1), 1.0, +1.0)
    db2 = add32(db2, b2_cp2(x1, apply_d_hash(x2), 1, 2), 1.0, -1.0)
    box_m2 = add32(apply_Box(mul32(x1, x2)), add32(mul32(apply_Box(x1), x2), mul32(x1, apply_Box(x2))), 1.0, -1.0)
    e_cp2_d0_2 = val0_norm(db2, box_m2)

    hb3 = apply_H(b3_cp2([x1, x2, x3], ds3))
    for i in range(3):
        v2 = [x1, x2, x3]; v2[i] = apply_H(v2[i]); d2 = list(ds3); d2[i] -= 1
        hb3 = add32(hb3, b3_cp2(v2, d2), 1.0, +((-1) ** sum(ds3[:i])))
    e_cp2_hb3 = val0_norm(hb3)

    db3 = apply_d_hash(b3_cp2([x1, x2, x3], ds3))
    for i in range(3):
        v2 = [x1, x2, x3]; v2[i] = apply_d_hash(v2[i]); d2 = list(ds3); d2[i] += 1
        db3 = add32(db3, b3_cp2(v2, d2), 1.0, +((-1) ** sum(ds3[:i])))
    b2b2 = zero32()
    vs3 = [x1, x2, x3]
    for I, J, _, _ in UNSHUFFLES[(3, 2)]:
        ks = koszul_sign(I + J, ds3)
        v_in = b2_cp2(vs3[I[0]], vs3[I[1]], ds3[I[0]], ds3[I[1]])
        b2b2 = add32(b2b2, b2_cp2(v_in, vs3[J[0]], ds3[I[0]] + ds3[I[1]] - 1, ds3[J[0]]), 1.0, ks)
    rhs0_3 = apply_Box(th3)
    for i in range(3):
        v2 = [x1, x2, x3]; v2[i] = apply_Box(v2[i])
        rhs0_3 = add32(rhs0_3, theta3_cp2(v2, ds3), 1.0, -1.0)
    e_cp2_d0_3 = val0_norm(add32(db3, b2b2), rhs0_3)

    assert max(e_th3_sub, e_th3_id, e_th3_cyc, e_cp2_d1_3, e_cp2_d0_2) < 1e-12
    assert max(e_cp2_hb3, e_cp2_d0_3) < 1e-10
    print(f"  Curved arity 2 & 3 (theta_2,b_2,theta_3,b_3): |theta_3|={val0_norm(th3):.2f}, "
          f"sub={e_th3_sub:.1e}, ideal={e_th3_id:.1e}, pt-cyc={e_th3_cyc:.1e}")
    print(f"    Depth -1 (n=3) |S+[d,th3]|={e_cp2_d1_3:.2e} (|S|={val0_norm(S3):.2f}), "
          f"[h,b3]={e_cp2_hb3:.2e}")
    print(f"    Depth  0 (n=2)={e_cp2_d0_2:.2e} (|RHS|={val0_norm(box_m2):.2f}), "
          f"Depth 0 (n=3)={e_cp2_d0_3:.2e} (|RHS|={val0_norm(rhs0_3):.2f})")


# =============================================================================
# SECTION 4 & 5: S_{r+1}-Equivariant Universal Cobar Contraction & BCJ Numerators
# =============================================================================
ETA_LOR = np.diag([-1.0, 1.0, 1.0, 1.0])


def dot4(u, v):
    return np.sum(ETA_LOR.diagonal() * u * v)


def lie_deg(cyc, degs):
    return sum(degs[x] for x in cyc) - (len(cyc) - 1)


def word_deg(word, degs):
    return sum(lie_deg(c, degs) for c in word)


def prod_words(w1, w2, degs):
    combined = list(w1) + list(w2)
    ldegs = [lie_deg(c, degs) for c in combined]
    sgn = 1
    n = len(combined)
    for i in range(n):
        for j in range(0, n - 1 - i):
            if combined[j][0] > combined[j + 1][0]:
                if (ldegs[j] & 1) and (ldegs[j + 1] & 1):
                    sgn = -sgn
                combined[j], combined[j + 1] = combined[j + 1], combined[j]
                ldegs[j], ldegs[j + 1] = ldegs[j + 1], ldegs[j]
    return tuple(combined), sgn


def bracket_cycles(c1, c2, degs):
    d1, d2 = lie_deg(c1, degs), lie_deg(c2, degs)
    if c1[0] > c2[0]:
        s = -((-1) ** ((d1 + 1) * (d2 + 1)))
        return {k: s * v for k, v in bracket_cycles(c2, c1, degs).items()}
    if len(c2) == 1:
        return {c1 + c2: 1}
    b, x = c2[:-1], (c2[-1],)
    db = lie_deg(b, degs)
    out = defaultdict(int)
    for cab, c_ab in bracket_cycles(c1, b, degs).items():
        for cres, c_r in bracket_cycles(cab, x, degs).items():
            out[cres] += c_ab * c_r
    s2 = (-1) ** ((d1 + 1) * (db + 1))
    for cres, c_r in bracket_cycles(b, c1 + x, degs).items():
        out[cres] += s2 * c_r
    return {k: v for k, v in out.items() if v != 0}


def bracket_words(w1, w2, degs):
    out = defaultdict(int)
    d1s = [lie_deg(c, degs) for c in w1]
    d2s = [lie_deg(c, degs) for c in w2]
    if len(w1) == 1 and len(w2) == 1:
        for cyc, c in bracket_cycles(w1[0], w2[0], degs).items():
            out[(cyc,)] += c
        return {k: v for k, v in out.items() if v != 0}
    if len(w1) > 1:
        A, B = (w1[0],), w1[1:]
        dA, dB = d1s[0], sum(d1s[1:])
        for wb, cb in bracket_words(B, w2, degs).items():
            wp, sp = prod_words(A, wb, degs); out[wp] += cb * sp
        s_ab = (-1) ** (dA * dB)
        for wa, ca in bracket_words(A, w2, degs).items():
            wp, sp = prod_words(B, wa, degs); out[wp] += s_ab * ca * sp
        return {k: v for k, v in out.items() if v != 0}
    dA, B, C, dB = d1s[0], (w2[0],), w2[1:], d2s[0]
    for wb, cb in bracket_words(w1, B, degs).items():
        wp, sp = prod_words(wb, C, degs); out[wp] += cb * sp
    s_ab = (-1) ** ((dA + 1) * dB)
    for wc, cc in bracket_words(w1, C, degs).items():
        wp, sp = prod_words(B, wc, degs); out[wp] += s_ab * cc * sp
    return {k: v for k, v in out.items() if v != 0}


def tt_gerst(w, degs):
    if len(w) <= 1:
        return {}
    out = defaultdict(int)
    A, B = (w[0],), w[1:]
    sA = (-1) ** lie_deg(w[0], degs)
    for wb, cb in bracket_words(A, B, degs).items():
        out[wb] += sA * cb
    for wt, ct in tt_gerst(B, degs).items():
        wp, sp = prod_words(A, wt, degs); out[wp] += sA * ct * sp
    return {k: v for k, v in out.items() if v != 0}


def qq_gerst(w, degs, ks):
    out = defaultdict(complex)
    if len(w) == 1:
        cyc = w[0]
        if len(cyc) == 1:
            return {}
        L, x = cyc[:-1], (cyc[-1],)
        dL = lie_deg(L, degs)
        kL = sum(ks[i] for i in L); kx = ks[cyc[-1]]
        wp, sp = prod_words((L,), (x,), degs)
        out[wp] += ((-1) ** dL) * (2.0 * dot4(kL, kx)) * sp
        for wq, cq in qq_gerst((L,), degs, ks).items():
            for wb, cb in bracket_words(wq, (x,), degs).items():
                out[wb] += cq * cb
        return {k: v for k, v in out.items() if abs(v) > 1e-15}
    A, B = (w[0],), w[1:]
    dA = lie_deg(w[0], degs)
    for wa, ca in qq_gerst(A, degs, ks).items():
        wp, sp = prod_words(wa, B, degs); out[wp] += ca * sp
    sA = (-1) ** dA
    for wb, cb in qq_gerst(B, degs, ks).items():
        wp, sp = prod_words(A, wb, degs); out[wp] += sA * cb * sp
    return {k: v for k, v in out.items() if abs(v) > 1e-15}


def gerst_basis(S):
    S = tuple(sorted(S))
    if not S:
        return [()]
    out = []
    first, rest = S[0], S[1:]
    m = len(rest)
    for mask in range(1 << m):
        in_cyc = [rest[i] for i in range(m) if (mask >> i) & 1]
        rem = tuple(rest[i] for i in range(m) if not ((mask >> i) & 1))
        subs = gerst_basis(rem)
        for perm in permutations(in_cyc):
            cyc = (first,) + perm
            for sb in subs:
                out.append((cyc,) + sb)
    return out


def set_partitions(S):
    if not S:
        yield ()
        return
    first, rest = S[0], S[1:]
    m = len(rest)
    for mask in range(1 << m):
        blk = (first,) + tuple(rest[i] for i in range(m) if (mask >> i) & 1)
        rem = tuple(rest[i] for i in range(m) if not ((mask >> i) & 1))
        for p in set_partitions(rem):
            yield (blk,) + p


def apply_der_gerst_word(w, target, X_dict, degs_G_in, degs_G_out, op_deg):
    def has_t(sub):
        return any(target in cyc for cyc in sub)

    if len(w) == 1:
        cyc = w[0]
        if len(cyc) == 1:
            return dict(X_dict) if cyc[0] == target else {}
        L, x = (cyc[:-1],), ((cyc[-1],),)
        dL = lie_deg(cyc[:-1], degs_G_in)
        out = defaultdict(int)
        if has_t(L):
            for wL, cL in apply_der_gerst_word(L, target, X_dict, degs_G_in, degs_G_out, op_deg).items():
                for wr, cr in bracket_words(wL, x, degs_G_out).items():
                    out[wr] += cL * cr
        else:
            s = (-1) ** (op_deg * (dL - 1))
            for wx, cx in apply_der_gerst_word(x, target, X_dict, degs_G_in, degs_G_out, op_deg).items():
                for wr, cr in bracket_words(L, wx, degs_G_out).items():
                    out[wr] += s * cx * cr
        return {k: v for k, v in out.items() if v != 0}
    A, B = (w[0],), w[1:]
    dA = lie_deg(w[0], degs_G_in)
    out = defaultdict(int)
    if has_t(A):
        for wA, cA in apply_der_gerst_word(A, target, X_dict, degs_G_in, degs_G_out, op_deg).items():
            wp, sp = prod_words(wA, B, degs_G_out); out[wp] += cA * sp
    else:
        s = (-1) ** (op_deg * dA)
        for wB, cB in apply_der_gerst_word(B, target, X_dict, degs_G_in, degs_G_out, op_deg).items():
            wp, sp = prod_words(A, wB, degs_G_out); out[wp] += s * cB * sp
    return {k: v for k, v in out.items() if v != 0}


def eval_gerst_relabeled(w, perm_map, degs_out):
    def eval_cyc(cyc):
        res = {((perm_map[cyc[0]],),): 1}
        for x in cyc[1:]:
            nxt = defaultdict(int)
            for wk, ck in res.items():
                for wb, cb in bracket_words(wk, ((perm_map[x],),), degs_out).items():
                    nxt[wb] += ck * cb
            res = {k: v for k, v in nxt.items() if v != 0}
        return res
    res = None
    for cyc in w:
        ec = eval_cyc(cyc)
        if res is None:
            res = ec
        else:
            nxt = defaultdict(int)
            for w1, c1 in res.items():
                for w2, c2 in ec.items():
                    wp, sp = prod_words(w1, w2, degs_out)
                    nxt[wp] += c1 * c2 * sp
            res = {k: v for k, v in nxt.items() if v != 0}
    return res


def build_rho_zero_sparse(m, perm, basis_K, idx_K):
    """Exact sparse matrix of the S_m operadic action rho(perm) on K_{m-1}(0,...,0)."""
    dim = len(basis_K)
    degs_G = {i: 2 for i in range(m)}
    def c_deg(cw): return -word_deg(cw, degs_G)
    def cw_deg_A(cw): return c_deg(cw) + 2

    inv_perm = [0] * m
    for i, p in enumerate(perm):
        inv_perm[p] = i

    sigma_C = defaultdict(list)
    for mask in range(1, 1 << m):
        S_img = tuple(i for i in range(m) if (mask >> i) & 1)
        for w_img in gerst_basis(S_img):
            for w_src, coeff in eval_gerst_relabeled(w_img, inv_perm, degs_G).items():
                sigma_C[w_src].append((w_img, coeff))

    def wrap_e(elem):
        kmap, dmap = {}, {}; ow = []
        for cyc in elem:
            ck = []
            for cw in cyc:
                k = cw[0][0]; kmap[k] = cw; dmap[k] = cw_deg_A(cw); ck.append(k)
            ow.append(tuple(ck))
        return tuple(ow), kmap, dmap

    def unwrap(res, kmap):
        out = defaultdict(float)
        for w, c in res.items():
            out[tuple(tuple(kmap[k] for k in cyc) for cyc in w)] += c
        return {k: v for k, v in out.items() if abs(v) > 1e-15}

    def outer_prod(e1, e2):
        w1, m1, d1 = wrap_e(e1); w2, m2, d2 = wrap_e(e2)
        m1.update(m2); d1.update(d2)
        w, sp = prod_words(w1, w2, d1)
        return unwrap({w: sp}, m1)

    def outer_br(e1, e2):
        w1, m1, d1 = wrap_e(e1); w2, m2, d2 = wrap_e(e2)
        m1.update(m2); d1.update(d2)
        return unwrap(bracket_words(w1, w2, d1), m1)

    def eval_elem_sigma(elem):
        def eval_outer_cyc(cyc):
            res = {((w_img,),): c for w_img, c in sigma_C[cyc[0]]}
            for cw in cyc[1:]:
                nxt = defaultdict(float)
                for eL, cL in res.items():
                    for w_img, cR in sigma_C[cw]:
                        for eb, cb in outer_br(eL, ((w_img,),)).items():
                            nxt[eb] += cL * cR * cb
                res = {k: v for k, v in nxt.items() if abs(v) > 1e-15}
            return res
        res = None
        for cyc in elem:
            ec = eval_outer_cyc(cyc)
            if res is None:
                res = ec
            else:
                nxt = defaultdict(float)
                for e1, c1 in res.items():
                    for e2, c2 in ec.items():
                        for ep, cp in outer_prod(e1, e2).items():
                            nxt[ep] += c1 * c2 * cp
                res = {k: v for k, v in nxt.items() if abs(v) > 1e-15}
        return res

    rows, cols, vals = [], [], []
    for j, elem in enumerate(basis_K):
        for er, cr in eval_elem_sigma(elem).items():
            rows.append(idx_K[er]); cols.append(j); vals.append(cr)
    return sparse.csr_matrix((vals, (rows, cols)), shape=(dim, dim), dtype=float)


def build_cobar_base_zero(m):
    """Build K_{m-1}(0,...,0), base homotopy g_0, S_m generators, and equivariant g_eq = g_av u g_av."""
    degs_G = {i: 2 for i in range(m)}
    def c_deg(cw): return -word_deg(cw, degs_G)
    def cw_deg_A(cw): return c_deg(cw) + 2

    subsets = [tuple(i for i in range(m) if (mask >> i) & 1) for mask in range(1, 1 << m)]
    basis_C = {S: gerst_basis(S) for S in subsets}
    Delta0, Delta_m1, tt_C = defaultdict(list), defaultdict(list), defaultdict(list)

    for S in subsets:
        for wG in basis_C[S]:
            for w_out, coeff in tt_gerst(wG, degs_G).items():
                tt_C[w_out].append((coeff * ((-1) ** c_deg(w_out)), wG))
        if len(S) >= 2:
            k = len(S)
            for mask1 in range(1, (1 << k) - 1):
                S1 = tuple(S[i] for i in range(k) if (mask1 >> i) & 1)
                S2 = tuple(S[i] for i in range(k) if not ((mask1 >> i) & 1))
                for w1 in basis_C[S1]:
                    d1c = c_deg(w1)
                    for w2 in basis_C[S2]:
                        d2c = c_deg(w2)
                        spair = (-1) ** (d1c * d2c)
                        wp, sp = prod_words(w1, w2, degs_G)
                        Delta0[wp].append((0.5 * sp * spair, w1, w2))
                        for wb, sb in bracket_words(w1, w2, degs_G).items():
                            Delta_m1[wb].append((0.5 * sb * spair * ((-1) ** c_deg(wb)), w1, w2))

    basis_K, pq_of = [], []
    for part in set_partitions(tuple(range(m))):
        s = len(part)
        def prod_cws(idx, acc):
            if idx == s:
                yield acc; return
            for cw in basis_C[part[idx]]:
                yield from prod_cws(idx + 1, acc + (cw,))
        outer_t = gerst_basis(range(s))
        for cws in prod_cws(0, ()):
            nmC = sum(len(cw) - 1 for cw in cws)
            nlC = sum(sum(len(c) for c in cw) - len(cw) for cw in cws)
            for ow in outer_t:
                elem = tuple(tuple(cws[j] for j in cyc) for cyc in ow)
                nmA = len(ow) - 1; nlA = s - len(ow)
                basis_K.append(elem)
                pq_of.append((nlC + nmA, nmC + nlA))
    idx_K = {e: i for i, e in enumerate(basis_K)}
    dim = len(basis_K)

    def wrap_e(elem):
        kmap, dmap = {}, {}; ow = []
        for cyc in elem:
            ck = []
            for cw in cyc:
                k = cw[0][0]; kmap[k] = cw; dmap[k] = cw_deg_A(cw); ck.append(k)
            ow.append(tuple(ck))
        return tuple(ow), kmap, dmap

    def unwrap(res, kmap):
        out = defaultdict(float)
        for w, c in res.items():
            out[tuple(tuple(kmap[k] for k in cyc) for cyc in w)] += c
        return {k: v for k, v in out.items() if abs(v) > 1e-15}

    def outer_prod(e1, e2):
        w1, m1, d1 = wrap_e(e1); w2, m2, d2 = wrap_e(e2)
        m1.update(m2); d1.update(d2)
        w, sp = prod_words(w1, w2, d1)
        return unwrap({w: sp}, m1)

    def outer_br(e1, e2):
        w1, m1, d1 = wrap_e(e1); w2, m2, d2 = wrap_e(e2)
        m1.update(m2); d1.update(d2)
        return unwrap(bracket_words(w1, w2, d1), m1)

    def apply_der(elem, fn_cw, op_deg):
        if len(elem) == 1:
            cyc = elem[0]
            if len(cyc) == 1:
                return fn_cw(cyc[0])
            Le, xe = (cyc[:-1],), ((cyc[-1],),)
            dL = sum(cw_deg_A(cw) for cw in cyc[:-1]) - (len(cyc) - 2)
            out = defaultdict(float)
            for eL, cL in apply_der(Le, fn_cw, op_deg).items():
                for er, cr in outer_br(eL, xe).items():
                    out[er] += cL * cr
            sgn = (-1) ** (op_deg * (dL - 1))
            for ex, cx in fn_cw(cyc[-1]).items():
                for er, cr in outer_br(Le, ex).items():
                    out[er] += sgn * cx * cr
            return {k: v for k, v in out.items() if abs(v) > 1e-15}
        A, B = (elem[0],), elem[1:]
        dA = sum(cw_deg_A(cw) for cw in elem[0]) - (len(elem[0]) - 1)
        out = defaultdict(float)
        for eA, cA in apply_der(A, fn_cw, op_deg).items():
            for er, cr in outer_prod(eA, B).items():
                out[er] += cA * cr
        sgn = (-1) ** (op_deg * dA)
        for eB, cB in apply_der(B, fn_cw, op_deg).items():
            for er, cr in outer_prod(A, eB).items():
                out[er] += sgn * cB * cr
        return {k: v for k, v in out.items() if abs(v) > 1e-15}

    def fn_u(cw):
        out = defaultdict(float)
        for coeff, c1, c2 in Delta_m1.get(cw, []):
            s = (-1) ** cw_deg_A(c1)
            for er, cr in outer_prod(((c1,),), ((c2,),)).items():
                out[er] += coeff * s * cr
        for coeff, z1, z2 in Delta0.get(cw, []):
            s = (-1) ** (cw_deg_A(z1) - 1)
            for er, cr in outer_br(((z1,),), ((z2,),)).items():
                out[er] += coeff * s * cr
        return {k: v for k, v in out.items() if abs(v) > 1e-15}

    def fn_ttC(cw):
        out = defaultdict(float)
        for coeff, cout in tt_C.get(cw, []):
            out[((cout,),)] += coeff
        return {k: v for k, v in out.items() if abs(v) > 1e-15}

    U = np.zeros((dim, dim), dtype=float)
    V = np.zeros((dim, dim), dtype=float)
    for j, elem in enumerate(basis_K):
        for er, cr in apply_der(elem, fn_u, +1).items():
            U[idx_K[er], j] += cr
        ow, kmap, dmap = wrap_e(elem)
        for er, cr in unwrap(tt_gerst(ow, dmap), kmap).items():
            V[idx_K[er], j] += cr
        for er, cr in apply_der(elem, fn_ttC, -1).items():
            V[idx_K[er], j] += cr

    if m == 1:
        return dict(dim=1, basis_K=basis_K, idx_K=idx_K, pq_of=pq_of,
                    U=U, V=V, U_sp=sparse.csr_matrix(U), V_sp=sparse.csr_matrix(V),
                    d_vec=np.ones(1, dtype=float), G_raw=np.zeros((1, 1)), G_hom=np.zeros((1, 1)), gens=[])

    # Step 1: Inductive left-to-right v-anticommuting base homotopy g_raw (non-equivariant for r >= 3)
    r = m - 1
    by_q = defaultdict(list)
    for idx, (p, q) in enumerate(pq_of):
        by_q[q].append(idx)
    G_raw = np.zeros((dim, dim), dtype=float)
    G_blks = {}
    for q in range(r + 1):
        idxs = by_q[q]; Uq = U[np.ix_(idxs, idxs)]; dq = len(idxs)
        if q == 0:
            Gq = Uq.T @ np.linalg.inv(Uq @ Uq.T + Uq.T @ Uq)
        else:
            pidxs = by_q[q - 1]; Vq = V[np.ix_(idxs, pidxs)]
            Usvd, Ssvd, Vt = np.linalg.svd(Vq, full_matrices=True)
            rk = int(np.sum(Ssvd > 1e-10))
            Q_A, Q_C = Usvd[:, :rk], Usvd[:, rk:]
            Vq_pinv_QA = Vt[:rk, :].T @ np.diag(1.0 / Ssvd[:rk])
            G_A = -(Q_A.T @ Vq @ G_blks[q - 1] @ Vq_pinv_QA)
            U_C = Q_C.T @ Uq @ Q_C
            U_AC = Q_A.T @ Uq @ Q_C
            if U_C.shape[0] > 0:
                G_C = U_C.T @ np.linalg.inv(U_C @ U_C.T + U_C.T @ U_C)
                G_AC = -G_A @ U_AC @ G_C
            else:
                G_C = np.zeros((0, 0)); G_AC = np.zeros((rk, 0))
            Q = np.hstack([Q_A, Q_C])
            Gq = Q @ np.block([[G_A, G_AC], [np.zeros((dq - rk, rk)), G_C]]) @ Q.T
        G_blks[q] = Gq
        G_raw[np.ix_(idxs, idxs)] = Gq

    # Step 2: Exact S_m averaging via subgroup-coset chain S_2 <= S_3 <= ... <= S_m
    #         using sparse adjacent transpositions s_i = (i, i+1), then G_eq = G_av @ U @ G_av!
    gens = []
    for i in range(m - 1):
        perm = list(range(m)); perm[i], perm[i + 1] = perm[i + 1], perm[i]
        gens.append(build_rho_zero_sparse(m, perm, basis_K, idx_K))

    G_eq = np.zeros((dim, dim), dtype=float)
    for q, idxs in by_q.items():
        ia = np.array(idxs, dtype=int)
        X = G_raw[np.ix_(ia, ia)].copy()
        Uq = U[np.ix_(ia, ia)]
        gens_q = [R[ia, :][:, ia].tocsr() for R in gens]
        gens_qT = [R.T.tocsr() for R in gens_q]
        for k in range(2, m + 1):
            acc = X.copy(); cur = X
            # Left coset reps of S_{k-1} in S_k: e, s_{k-2}, s_{k-3}s_{k-2}, ..., s_0...s_{k-2}
            for step in range(k - 2, -1, -1):
                cur = gens_q[step] @ (gens_qT[step] @ cur.T).T
                acc += cur
            X = acc / float(k)
        G_eq[np.ix_(ia, ia)] = X @ Uq @ X

    return dict(dim=dim, basis_K=basis_K, idx_K=idx_K, pq_of=pq_of,
                U=U, V=V, U_sp=sparse.csr_matrix(U), V_sp=sparse.csr_matrix(V),
                d_vec=np.ones(dim, dtype=float), G_raw=G_raw, G_hom=G_eq, gens=gens)


def direct_sign_diag_from_zero(m, parities, basis_K):
    """Canonical O(dim) Koszul diagonal +-1 vector D(p) transporting K_{m-1}(0..0) -> K_{m-1}(parities)."""
    dim = len(basis_K)
    d_vec = np.ones(dim, dtype=float)
    cur = [0] * m
    for target in range(m):
        if parities[target] == 0:
            continue
        degs_G = {i: 2 - cur[i] for i in range(m)}
        def cw_deg_A(cw): return -word_deg(cw, degs_G) + 2
        for idx, elem in enumerate(basis_K):
            cyc_degs = [sum(cw_deg_A(cw) for cw in cyc) - (len(cyc) - 1) for cyc in elem]
            found = False
            for ci, cyc in enumerate(elem):
                for cj, cw in enumerate(cyc):
                    S_cw = tuple(sorted(i for c in cw for i in c))
                    if target in S_cw:
                        sgn_out = ((-1) ** sum(cyc_degs[:ci])) * ((-1) ** sum(cw_deg_A(cyc[b]) - 1 for b in range(cj)))
                        p_ratio = (-1) ** sum(cur[x] for x in S_cw if x != target)
                        sgn_ex = (-1) ** (len(S_cw) - len(cw))
                        sgn_in = 1
                        for inner_c in cw:
                            if target in inner_c:
                                ip = inner_c.index(target)
                                if ip > 0:
                                    dL = sum(2 - cur[x] for x in inner_c[:ip]) - (ip - 1)
                                    sgn_in *= (-1) ** (dL - 1)
                                break
                            else:
                                dA = sum(2 - cur[x] for x in inner_c) - (len(inner_c) - 1)
                                sgn_in *= (-1) ** dA
                        d_vec[idx] *= (sgn_out * p_ratio * sgn_ex * sgn_in)
                        found = True
                        break
                if found:
                    break
        cur[target] = 1
    return d_vec


COBAR_ZERO_CACHE = {}
COBAR_CACHE = {}


def get_cobar(s, parities):
    parities = tuple(parities)
    key = (s, parities)
    if key in COBAR_CACHE:
        return COBAR_CACHE[key]
    if s not in COBAR_ZERO_CACHE:
        COBAR_ZERO_CACHE[s] = build_cobar_base_zero(s)
    cob0 = COBAR_ZERO_CACHE[s]
    if all(p == 0 for p in parities):
        COBAR_CACHE[key] = cob0
        return cob0
    d_vec = direct_sign_diag_from_zero(s, parities, cob0["basis_K"])
    sgn = (-1.0) ** sum(parities)
    D_L = sparse.diags(sgn * d_vec, format="csr")
    D_R = sparse.diags(d_vec, format="csr")
    Up_sp = (D_L @ cob0["U_sp"] @ D_R).tocsr()
    Vp_sp = (D_L @ cob0["V_sp"] @ D_R).tocsr()
    Gp = sgn * (d_vec[:, None] * cob0["G_hom"] * d_vec[None, :])
    Gp_raw = sgn * (d_vec[:, None] * cob0["G_raw"] * d_vec[None, :])
    out = dict(dim=cob0["dim"], basis_K=cob0["basis_K"], idx_K=cob0["idx_K"], pq_of=cob0["pq_of"],
               U_sp=Up_sp, V_sp=Vp_sp, d_vec=d_vec, G_hom=Gp, G_raw=Gp_raw)
    COBAR_CACHE[key] = out
    return out


CODER_DUAL_CACHE = {}
def get_coder_dual(S_parities, T_indices, mode):
    key = (tuple(S_parities), tuple(T_indices), mode)
    if key in CODER_DUAL_CACHE:
        return CODER_DUAL_CACHE[key]
    S = tuple(range(len(S_parities)))
    T = tuple(T_indices); r = len(T); new_id = T[0]
    S_prime = tuple(sorted((set(S) - set(T)) | {new_id}))
    degs_G_S = {i: 2 - S_parities[i] for i in S}
    if mode == "d":
        op_deg = +1; d_new_A = (S_parities[new_id] + 1) % 2; X_dict = {((new_id,),): 1}
    elif mode == "h":
        op_deg = -1; d_new_A = (S_parities[new_id] - 1) % 2; X_dict = {((new_id,),): 1}
    elif mode == "b":
        op_deg = +1; d_new_A = (sum(S_parities[i] for i in T) + 3 - 2 * r) % 2; X_dict = {tuple((i,) for i in T): 1}
    elif mode == "theta":
        op_deg = +1; d_new_A = (sum(S_parities[i] for i in T) + 4 - 2 * r) % 2; X_dict = tt_gerst(tuple((i,) for i in T), degs_G_S)
    degs_G_Sp = {i: degs_G_S[i] for i in S_prime}; degs_G_Sp[new_id] = 2 - d_new_A

    def pair_sgn(elems, dmap):
        p = 0
        for ia in range(len(elems)):
            da = dmap[elems[ia]]
            for ib in range(ia + 1, len(elems)):
                p += da * dmap[elems[ib]]
        return (-1) ** p

    dA_S = {i: S_parities[i] for i in S}
    dA_Sp = {i: S_parities[i] for i in S_prime}; dA_Sp[new_id] = d_new_A
    p_ratio = pair_sgn(S, dA_S) * pair_sgn(S_prime, dA_Sp)

    res = defaultdict(list)
    for w_p in gerst_basis(S_prime):
        for w_s, coeff in apply_der_gerst_word(w_p, new_id, X_dict, degs_G_Sp, degs_G_S, op_deg).items():
            if mode == "theta":
                sgn_ex = (-1) ** (-word_deg(w_s, degs_G_S))
            else:
                sgn_ex = (-1) ** (op_deg * (len(S) - len(w_s)))
            res[w_s].append((coeff * p_ratio * sgn_ex, w_p))
    CODER_DUAL_CACHE[key] = dict(res)
    return CODER_DUAL_CACHE[key]


SIGNS_COBAR = {"d": +1, "h": +1, "theta": {2: -1, 3: -1, 4: -1, 5: -1}, "b": {2: +1, 3: +1, 4: +1, 5: +1}}
SPARSE_TRANS_CACHE = {}


def get_sparse_transitions(s, parities, include_d=False, include_higher=True, is_h=False):
    key = (s, tuple(parities), include_d, include_higher, is_h)
    if key in SPARSE_TRANS_CACHE:
        return SPARSE_TRANS_CACHE[key]
    cob = get_cobar(s, parities)
    basis_K = cob["basis_K"]
    op_deg = -1 if is_h else +1
    degs_G_full = {i: 2 - parities[i] for i in range(s)}
    def cw_deg_A(cw): return -word_deg(cw, degs_G_full) + 2

    trans = defaultdict(lambda: defaultdict(float))
    meta = {}
    for elem_idx, elem in enumerate(basis_K):
        cyc_degs = [sum(cw_deg_A(cw) for cw in cyc) - (len(cyc) - 1) for cyc in elem]
        for ci, cyc in enumerate(elem):
            sgn_ci = (-1) ** (op_deg * sum(cyc_degs[:ci]))
            for cj, cw in enumerate(cyc):
                sgn_out = sgn_ci * ((-1) ** (op_deg * sum(cw_deg_A(cyc[b]) - 1 for b in range(cj))))
                S_cw = tuple(sorted(i for c in cw for i in c))
                k_cw = len(S_cw)
                lmap = {o: idx for idx, o in enumerate(S_cw)}
                imap = {idx: o for idx, o in enumerate(S_cw)}
                cw_loc = tuple(tuple(lmap[i] for i in c) for c in cw)
                S_par = tuple(parities[o] for o in S_cw)

                modes_Ts = []
                if is_h:
                    modes_Ts = [("h", (i,)) for i in range(k_cw)]
                else:
                    if include_d:
                        modes_Ts.extend([("d", (i,)) for i in range(k_cw)])
                    if include_higher and k_cw >= 2:
                        for r_sz in range(2, min(k_cw, 5) + 1):
                            for T_loc in combinations(range(k_cw), r_sz):
                                modes_Ts.append(("theta", T_loc))
                                modes_Ts.append(("b", T_loc))

                for mode, T_loc in modes_Ts:
                    img_list = get_coder_dual(S_par, T_loc, mode).get(cw_loc)
                    if not img_list:
                        continue
                    T_orig = tuple(imap[i] for i in T_loc)
                    r_sz = len(T_orig)
                    if mode == "d":
                        dn = (parities[T_orig[0]] + 1) % 2; sm = SIGNS_COBAR["d"]
                    elif mode == "h":
                        dn = (parities[T_orig[0]] - 1) % 2; sm = SIGNS_COBAR["h"]
                    elif mode == "theta":
                        dn = (sum(parities[i] for i in T_orig) + 4 - 2 * r_sz) % 2; sm = SIGNS_COBAR["theta"][r_sz]
                    else:
                        dn = (sum(parities[i] for i in T_orig) + 3 - 2 * r_sz) % 2; sm = SIGNS_COBAR["b"][r_sz]

                    new_slots = sorted([i for i in range(s) if i not in T_orig] + [T_orig[0]])
                    o2n = {oi: ni for ni, oi in enumerate(new_slots)}
                    new_s = len(new_slots)
                    new_par = tuple(dn if oi == T_orig[0] else parities[oi] for oi in new_slots)
                    new_cob = get_cobar(new_s, new_par)
                    meta[(mode, T_orig)] = (new_s, new_par, new_cob["dim"], new_slots)

                    def rel_cw(ocw):
                        return tuple(tuple(o2n[i] for i in c) for c in ocw)

                    for cc, cw_p_loc in img_list:
                        cw_new = tuple(tuple(o2n[imap[i]] for i in c) for c in cw_p_loc)
                        new_elem = tuple(
                            tuple(rel_cw(x) for x in a_cyc) if ai != ci
                            else tuple(cw_new if bj == cj else rel_cw(b_cw) for bj, b_cw in enumerate(a_cyc))
                            for ai, a_cyc in enumerate(elem)
                        )
                        trans[(mode, T_orig)][(new_cob["idx_K"][new_elem], elem_idx)] += sgn_out * sm * cc

    out = {}
    for k_mt, pairs in trans.items():
        new_s, new_par, new_dim, new_slots = meta[k_mt]
        rows, cols, vals = [], [], []
        for (ri, ci_e), v in pairs.items():
            if abs(v) > 1e-14:
                rows.append(ri); cols.append(ci_e); vals.append(v)
        if vals:
            ra = np.array(rows, dtype=np.int32)
            ca = np.array(cols, dtype=np.int32)
            va = np.array(vals, dtype=np.float64)
            csr_mat = sparse.csr_matrix((va, (ra, ca)), shape=(new_dim, cob["dim"]))
            out[k_mt] = (new_s, new_par, new_dim, new_slots, ra, ca, va, csr_mat)
    SPARSE_TRANS_CACHE[key] = out
    return out


QQ_ZERO_BASIS_CACHE = {}
QQ_SP_CACHE = {}


def qq_gerst_basis_pairs(w, degs, elem_sets):
    """Exact linear decomposition of qq_gerst(w) into coefficients of s_{ab} = 2 k_a . k_b (a < b)."""
    out = defaultdict(lambda: defaultdict(float))
    if len(w) == 1:
        cyc = w[0]
        if len(cyc) == 1:
            return {}
        L, x = cyc[:-1], (cyc[-1],)
        dL = lie_deg(L, degs)
        wp, sp = prod_words((L,), (x,), degs)
        pref = ((-1) ** dL) * sp
        setL = [i for u in L for i in elem_sets[u]]
        setX = elem_sets[cyc[-1]]
        for a in setL:
            for b in setX:
                pair = (a, b) if a < b else (b, a)
                out[pair][wp] += pref
        for pair, wdict in qq_gerst_basis_pairs((L,), degs, elem_sets).items():
            for wq, cq in wdict.items():
                for wb, cb in bracket_words(wq, (x,), degs).items():
                    out[pair][wb] += cq * cb
        return {p: {k: v for k, v in d.items() if abs(v) > 1e-15} for p, d in out.items()}
    A, B = (w[0],), w[1:]
    dA = lie_deg(w[0], degs)
    for pair, wdict in qq_gerst_basis_pairs(A, degs, elem_sets).items():
        for wa, ca in wdict.items():
            wp, sp = prod_words(wa, B, degs)
            out[pair][wp] += ca * sp
    sA = (-1) ** dA
    for pair, wdict in qq_gerst_basis_pairs(B, degs, elem_sets).items():
        for wb, cb in wdict.items():
            wp, sp = prod_words(A, wb, degs)
            out[pair][wp] += sA * cb * sp
    return {p: {k: v for k, v in d.items() if abs(v) > 1e-15} for p, d in out.items()}


def get_qq_zero_basis(s):
    if s in QQ_ZERO_BASIS_CACHE:
        return QQ_ZERO_BASIS_CACHE[s]
    cob = get_cobar(s, (0,) * s)
    dim, basis_K, idx_K = cob["dim"], cob["basis_K"], cob["idx_K"]
    degs_G = {i: 2 for i in range(s)}
    unit_sets = {i: (i,) for i in range(s)}
    def c_deg(cw): return -word_deg(cw, degs_G)
    def cw_deg_A(cw): return c_deg(cw) + 2
    def cw_set(cw): return tuple(i for c in cw for i in c)

    qq_C_by_pair = defaultdict(lambda: defaultdict(list))
    for mask in range(1, 1 << s):
        S = tuple(i for i in range(s) if (mask >> i) & 1)
        if len(S) < 2:
            continue
        for wG in gerst_basis(S):
            for pair, wdict in qq_gerst_basis_pairs(wG, degs_G, unit_sets).items():
                for w_out, coeff in wdict.items():
                    qq_C_by_pair[pair][w_out].append((-coeff * ((-1) ** c_deg(w_out)), wG))

    def wrap_e(elem):
        km, dm, sm = {}, {}, {}; ow = []
        for cyc in elem:
            ck = []
            for cw in cyc:
                k = cw[0][0]; km[k] = cw; dm[k] = cw_deg_A(cw); sm[k] = cw_set(cw); ck.append(k)
            ow.append(tuple(ck))
        return tuple(ow), km, dm, sm

    def unwrap(res, km):
        out = defaultdict(float)
        for w, c in res.items():
            out[tuple(tuple(km[k] for k in cyc) for cyc in w)] += c
        return {k: v for k, v in out.items() if abs(v) > 1e-15}

    def outer_prod(e1, e2):
        w1, m1, d1, _ = wrap_e(e1); w2, m2, d2, _ = wrap_e(e2)
        m1.update(m2); d1.update(d2)
        w, sp = prod_words(w1, w2, d1)
        return unwrap({w: sp}, m1)

    def outer_br(e1, e2):
        w1, m1, d1, _ = wrap_e(e1); w2, m2, d2, _ = wrap_e(e2)
        m1.update(m2); d1.update(d2)
        return unwrap(bracket_words(w1, w2, d1), m1)

    def apply_der(elem, fn_cw):
        if len(elem) == 1:
            cyc = elem[0]
            if len(cyc) == 1:
                return fn_cw(cyc[0])
            Le, xe = (cyc[:-1],), ((cyc[-1],),)
            dL = sum(cw_deg_A(cw) for cw in cyc[:-1]) - (len(cyc) - 2)
            out = defaultdict(float)
            for eL, cL in apply_der(Le, fn_cw).items():
                for er, cr in outer_br(eL, xe).items():
                    out[er] += cL * cr
            sgn = (-1) ** (dL - 1)
            for ex, cx in fn_cw(cyc[-1]).items():
                for er, cr in outer_br(Le, ex).items():
                    out[er] += sgn * cx * cr
            return {k: v for k, v in out.items() if abs(v) > 1e-15}
        A, B = (elem[0],), elem[1:]
        dA = sum(cw_deg_A(cw) for cw in elem[0]) - (len(elem[0]) - 1)
        out = defaultdict(float)
        for eA, cA in apply_der(A, fn_cw).items():
            for er, cr in outer_prod(eA, B).items():
                out[er] += cA * cr
        sgn = (-1) ** dA
        for eB, cB in apply_der(B, fn_cw).items():
            for er, cr in outer_prod(A, eB).items():
                out[er] += sgn * cB * cr
        return {k: v for k, v in out.items() if abs(v) > 1e-15}

    entries = defaultdict(lambda: defaultdict(float))
    for j, elem in enumerate(basis_K):
        ow, km, dm, sm = wrap_e(elem)
        for pair, wdict in qq_gerst_basis_pairs(ow, dm, sm).items():
            for er, cr in unwrap(wdict, km).items():
                entries[pair][(idx_K[er], j)] += cr
        for pair, qC in qq_C_by_pair.items():
            def fn_qqC(cw, _qC=qC):
                out = defaultdict(float)
                for coeff, cout in _qC.get(cw, []):
                    out[((cout,),)] += coeff
                return {k: v for k, v in out.items() if abs(v) > 1e-15}
            for er, cr in apply_der(elem, fn_qqC).items():
                entries[pair][(idx_K[er], j)] += cr

    basis_mats = {}
    for pair, ed in entries.items():
        rows, cols, vals = [], [], []
        for (ri, ci), v in ed.items():
            if abs(v) > 1e-15:
                rows.append(ri); cols.append(ci); vals.append(v)
        if vals:
            basis_mats[pair] = sparse.csr_matrix((vals, (rows, cols)), shape=(dim, dim), dtype=float)
    QQ_ZERO_BASIS_CACHE[s] = basis_mats
    return basis_mats


def build_qq_matrix_sparse(s, parities, slot_ks):
    parities = tuple(parities)
    qkey = (s, parities, tuple(np.round(np.real(k), 12).tobytes() + np.round(np.imag(k), 12).tobytes() for k in slot_ks))
    cached = QQ_SP_CACHE.get(qkey)
    if cached is not None:
        return cached
    cob = get_cobar(s, parities)
    basis_mats = get_qq_zero_basis(s)
    dim = cob["dim"]
    Q0 = sparse.csr_matrix((dim, dim), dtype=complex)
    for (a, b), mat in basis_mats.items():
        sab = 2.0 * dot4(slot_ks[a], slot_ks[b])
        if abs(sab) > 1e-15:
            Q0 = Q0 + sab * mat
    if all(p == 0 for p in parities):
        res = Q0
    else:
        d_vec = cob["d_vec"]
        sgn = (-1.0) ** sum(parities)
        res = (sparse.diags(sgn * d_vec, format="csr") @ Q0 @ sparse.diags(d_vec, format="csr")).tocsr()
    if len(QQ_SP_CACHE) < 4000:
        QQ_SP_CACHE[qkey] = res
    return res


_VNORM_CACHE = {}


def _norm_vec_key(v):
    vb = v.tobytes()
    cached = _VNORM_CACHE.get(vb)
    if cached is not None:
        return cached
    av = np.abs(v)
    im = int(av.argmax())
    vm = v[im]
    if av[im] < 1e-15:
        res = (None, 0.0j, None)
    else:
        nv = v / vm
        nk = np.round(nv.real, 10).tobytes() + np.round(nv.imag, 10).tobytes()
        res = (nv, vm, nk)
    if len(_VNORM_CACHE) < 50000:
        _VNORM_CACHE[vb] = res
    return res


class CobarBatchState:
    def __init__(self, ks_ext, n_batch):
        self.ks_ext = ks_ext
        self.n_batch = n_batch
        self.groups = defaultdict(dict)

    def add_matrix(self, subsets, degs, vecs, mat):
        if np.abs(mat).max() < 1e-15:
            return
        scale = 1.0 + 0.0j; normed = []; vkeys = []
        for v in vecs:
            nv, vm, nk = _norm_vec_key(v)
            if nv is None:
                return
            scale *= vm; normed.append(nv); vkeys.append(nk)
        smat = mat * scale
        if np.abs(smat).max() < 1e-15:
            return
        vk = tuple(vkeys)
        gd = self.groups[(subsets, degs)]
        if vk not in gd:
            gd[vk] = [tuple(normed), smat.copy()]
        else:
            gd[vk][1] += smat

    def add_state(self, other, factor=1.0):
        for (subsets, degs), gd in other.groups.items():
            for vecs, mat in gd.values():
                self.add_matrix(subsets, degs, vecs, mat * factor)

    def proj_A0(self, P_a):
        out = np.zeros((32, self.n_batch), dtype=complex)
        for (subsets, degs), gd in self.groups.items():
            if len(subsets) == 1:
                for vecs, mat in gd.values():
                    out += np.outer(vecs[0], mat[0])
        return P_a @ out

    def is_empty_gt0(self):
        for (subsets, degs), gd in self.groups.items():
            if len(subsets) >= 2:
                for _, mat in gd.values():
                    if np.abs(mat).max() > 1e-14:
                        return False
        return True


def apply_g_batch(state, use_raw=False):
    out = CobarBatchState(state.ks_ext, state.n_batch)
    gkey = "G_raw" if use_raw else "G_hom"
    for (subsets, degs), gd in state.groups.items():
        s = len(subsets)
        if s <= 1:
            continue
        G_hom = get_cobar(s, tuple(d % 2 for d in degs))[gkey]
        for vecs, mat in gd.values():
            out.add_matrix(subsets, degs, vecs, G_hom @ mat)
    return out


def apply_cobar_batch(state, alg, ctx, include_u=True, include_qq=True, include_d=True, include_higher=True, is_h=False):
    P_a = ctx["P_a"]
    out = CobarBatchState(state.ks_ext, state.n_batch)
    ks_ext = state.ks_ext
    eval_cache = {}
    for (subsets, degs), gd in state.groups.items():
        s = len(subsets)
        parities = tuple(d % 2 for d in degs)
        cob = get_cobar(s, parities)
        slot_ks = [sum(ks_ext[i] for i in S) for S in subsets]
        M_op = None
        if is_h:
            M_op = cob["V_sp"]
        else:
            if include_u:
                M_op = cob["U_sp"]
            if include_qq and s >= 2:
                Q_sp = build_qq_matrix_sparse(s, parities, slot_ks)
                M_op = Q_sp if M_op is None else (M_op + Q_sp)
        trans = get_sparse_transitions(s, parities, include_d=include_d, include_higher=include_higher, is_h=is_h)

        for vecs, mat in gd.values():
            if np.abs(mat).max() < 1e-15:
                continue
            if M_op is not None and M_op.nnz > 0:
                out.add_matrix(subsets, degs, vecs, M_op @ mat)
            for (mode, T_orig), (new_s, new_par, new_dim, new_slots, rows, cols, vals, csr_mat) in trans.items():
                r_sz = len(T_orig)
                d_T_in = [degs[i] for i in T_orig]
                if mode == "d": d_new = d_T_in[0] + 1
                elif mode == "h": d_new = d_T_in[0] - 1
                elif mode == "theta": d_new = sum(d_T_in) + (4 - 2 * r_sz)
                else: d_new = sum(d_T_in) + (3 - 2 * r_sz)
                if d_new < 0 or d_new > 3:
                    continue
                new_mat = csr_mat @ mat
                if np.abs(new_mat).max() < 1e-15:
                    continue
                v_T_in = [vecs[i] for i in T_orig]
                T_subs = tuple(subsets[i] for i in T_orig)
                ekey = (mode, T_subs, tuple(v.tobytes() for v in v_T_in))
                if ekey not in eval_cache:
                    if mode == "d": eval_cache[ekey] = P_a @ (ctx["make_d"](slot_ks[T_orig[0]]) @ v_T_in[0])
                    elif mode == "h": eval_cache[ekey] = P_a @ (alg.make_h(slot_ks[T_orig[0]]) @ v_T_in[0])
                    elif mode == "theta": eval_cache[ekey] = P_a @ alg.theta_n(r_sz, v_T_in, d_T_in)
                    else: eval_cache[ekey] = P_a @ alg.b_n(r_sz, v_T_in, d_T_in, [slot_ks[i] for i in T_orig])
                v_new = eval_cache[ekey]
                if np.abs(v_new).max() < 1e-15:
                    continue
                if np.abs(new_mat).max() < 1e-15:
                    continue
                merged_ext = tuple(sorted(x for i in T_orig for x in subsets[i]))
                new_subsets = tuple(merged_ext if oi == T_orig[0] else subsets[oi] for oi in new_slots)
                new_degs = tuple(d_new if oi == T_orig[0] else degs[oi] for oi in new_slots)
                new_vecs = tuple(v_new if oi == T_orig[0] else vecs[oi] for oi in new_slots)
                out.add_matrix(new_subsets, new_degs, new_vecs, new_mat)
    return out


def apply_pmap_batch(state, alg, ctx, max_iter=30, use_raw=False):
    P_a = ctx["P_a"]
    p0 = state.proj_A0(P_a)
    z_tot = CobarBatchState(state.ks_ext, state.n_batch)
    cur = state
    for _ in range(max_iter):
        g_cur = apply_g_batch(cur, use_raw=use_raw)
        if g_cur.is_empty_gt0():
            break
        z_tot.add_state(g_cur, +1.0)
        t1 = apply_cobar_batch(g_cur, alg, ctx, include_u=False, include_qq=True, include_d=False, include_higher=True)
        t2 = apply_g_batch(apply_cobar_batch(cur, alg, ctx, include_u=False, include_qq=True, include_d=False, include_higher=True), use_raw=use_raw)
        nxt = CobarBatchState(state.ks_ext, state.n_batch)
        nxt.add_state(t1, -1.0); nxt.add_state(t2, -1.0)
        if nxt.is_empty_gt0():
            break
        cur = nxt
    if not z_tot.is_empty_gt0():
        dz = apply_cobar_batch(z_tot, alg, ctx, include_u=False, include_qq=False, include_d=False, include_higher=True)
        p0 = p0 - dz.proj_A0(P_a)
    return P_a @ p0


def verify_section_4_cobar(ctx, alg):
    print("\n" + "=" * 78)
    print("SECTION 4: S_{r+1}-EQUIVARIANT GERSTENHABER COBAR CONTRACTION (r=1..4)")
    print("=" * 78)
    P_a = ctx["P_a"]

    # 4a. Universal operadic complex K_r and S_{r+1}-equivariant homotopy g_eq = g_av u g_av
    for m in [2, 3, 4, 5]:
        cob0 = get_cobar(m, (0,) * m)
        U, V, G_raw, G_eq, gens = cob0["U"], cob0["V"], cob0["G_raw"], cob0["G_hom"], cob0["gens"]
        e_u2 = np.max(np.abs(U @ U)); e_v2 = np.max(np.abs(V @ V)); e_uv = np.max(np.abs(U @ V + V @ U))
        e_g2 = np.max(np.abs(G_eq @ G_eq))
        e_ug = np.max(np.abs(U @ G_eq + G_eq @ U - np.eye(cob0["dim"])))
        e_vg = np.max(np.abs(V @ G_eq + G_eq @ V))
        e_R_raw = max(np.max(np.abs(R @ G_raw - (R.T @ G_raw.T).T)) for R in gens)
        e_R_eq = max(np.max(np.abs(R @ G_eq - (R.T @ G_eq.T).T)) for R in gens)
        e_R_U = max(np.max(np.abs(R @ U - (R.T @ U.T).T)) for R in gens)
        e_R_V = max(np.max(np.abs(R @ V - (R.T @ V.T).T)) for R in gens)
        # Verify D(d)g + gD(d) = 0 and D(h)g + gD(h) = 0 across ALL slots and both odd & mixed parities!
        e_dg = 0.0; e_hg = 0.0
        for test_par in [(1,) * m, tuple(i % 2 for i in range(m))]:
            cob_p = get_cobar(m, test_par)
            for is_h, mode in [(False, "d"), (True, "h")]:
                tr = get_sparse_transitions(m, test_par, include_d=(not is_h), include_higher=False, is_h=is_h)
                for slot in range(m):
                    ns, npar, ndim, nslots, rows, cols, vals, _ = tr[(mode, (slot,))]
                    cob_new = get_cobar(ns, npar)
                    s_vec = np.zeros(ndim); s_vec[rows] = vals
                    err_op = np.max(np.abs(s_vec[:, None] * cob_p["G_hom"] + cob_new["G_hom"] * s_vec[None, :]))
                    if is_h: e_hg = max(e_hg, err_op)
                    else: e_dg = max(e_dg, err_op)
        assert max(e_u2, e_v2, e_uv, e_g2, e_ug, e_vg, e_R_eq, e_R_U, e_R_V, e_dg, e_hg) < 1e-13
        print(f"  K_{m-1} (m={m}, dim={cob0['dim']:4d}): g_eq^2={e_g2:.1e}, ug+gu-I={e_ug:.1e}, vg+gv={e_vg:.1e} | "
              f"[R,g_raw]={e_R_raw:.2e} -> [R,g_eq]={e_R_eq:.1e} | D(d)g+gD(d)={e_dg:.1e}, D(h)g+gD(h)={e_hg:.1e}")

    # 4b. Verify P(a_0 . a_1) = theta_2, d_A^2 = 0, [d_A, h_A] = Box, P d_A = d P, P h_A = h P!
    rng = np.random.default_rng(2026)
    ks2 = [rng.normal(size=4), rng.normal(size=4)]
    v0 = rand_homog(ctx["a_by_deg"], 1, rng); v1 = rand_homog(ctx["a_by_deg"], 1, rng)
    cob2 = get_cobar(2, (1, 1))
    st2 = CobarBatchState(ks2, 1)
    m2 = np.zeros((4, 1), dtype=complex); m2[cob2["idx_K"][((((0,),),), (((1,),),))], 0] = 1.0
    st2.add_matrix(((0,), (1,)), (1, 1), (v0, v1), m2)
    p2 = apply_pmap_batch(st2, alg, ctx)[:, 0]
    th2_ref = P_a @ mul2(v0, v1)
    e_p2 = np.linalg.norm(p2 - th2_ref)
    assert e_p2 < 1e-14
    print(f"  Binary projection check: |P(a_0 . a_1) - theta_2(x_0, x_1)| = {e_p2:.2e}")

    for m in [2, 3, 4]:
        ks_m = [rng.normal(size=4) for _ in range(m)]
        degs_m = tuple(1 if i < m - 1 else (1 if m == 2 else 2) for i in range(m))
        vecs_m = tuple(rand_homog(ctx["a_by_deg"], d, rng) for d in degs_m)
        cob_m = get_cobar(m, tuple(d % 2 for d in degs_m))
        st = CobarBatchState(ks_m, 1)
        rc = (rng.normal(size=(cob_m["dim"], 1)) + 0.3j * rng.normal(size=(cob_m["dim"], 1)))
        st.add_matrix(tuple((i,) for i in range(m)), degs_m, vecs_m, rc)

        d1 = apply_cobar_batch(st, alg, ctx, is_h=False)
        d2 = apply_cobar_batch(d1, alg, ctx, is_h=False)
        h1 = apply_cobar_batch(st, alg, ctx, is_h=True)
        dh = apply_cobar_batch(h1, alg, ctx, is_h=False)
        hd = apply_cobar_batch(d1, alg, ctx, is_h=True)
        comm = CobarBatchState(ks_m, 1)
        comm.add_state(dh, 1.0); comm.add_state(hd, 1.0); comm.add_state(st, -dot4(sum(ks_m), sum(ks_m)))
        e_dd0 = np.linalg.norm(d2.proj_A0(P_a))
        e_dh0 = np.linalg.norm(comm.proj_A0(P_a))

        pw = apply_pmap_batch(st, alg, ctx)[:, 0]
        pdw = apply_pmap_batch(d1, alg, ctx)[:, 0]
        dpw = P_a @ (ctx["make_d"](sum(ks_m)) @ pw)
        phw = apply_pmap_batch(h1, alg, ctx)[:, 0]
        hpw = P_a @ (alg.make_h(sum(ks_m)) @ pw)
        e_pd = np.linalg.norm(pdw - dpw)
        e_ph = np.linalg.norm(phw - hpw)
        assert max(e_dd0, e_dh0, e_pd, e_ph) < 1e-12
        print(f"  Cobar quasi-iso m={m}: d_A^2|_A0={e_dd0:.2e}, [d_A,h_A]-Box|_A0={e_dh0:.2e}, "
              f"|P d_A - d P|={e_pd:.2e}, |P h_A - h P|={e_ph:.2e}")


# =============================================================================
# SECTION 5: Explicit Local BCJ Numerators, Amplitudes & S_{n-1} Equivariance
# =============================================================================
def spinor_to_vec(lam, tlam):
    M = np.outer(lam, tlam)
    return np.array([
        0.5 * (M[0, 0] + M[1, 1]), 0.5 * (M[0, 1] + M[1, 0]),
        0.5j * (M[0, 1] - M[1, 0]), 0.5 * (M[0, 0] - M[1, 1]),
    ], dtype=complex)


def ang(l1, l2): return l1[0] * l2[1] - l1[1] * l2[0]
def sq(t1, t2): return t1[1] * t2[0] - t1[0] * t2[1]


def gen_n_point_kinematics(n, seed=42):
    r = np.random.default_rng(seed)
    lams = [r.normal(size=2) + 1j * r.normal(size=2) for _ in range(n)]
    tlams = [r.normal(size=2) + 1j * r.normal(size=2) for _ in range(n - 2)]
    rhs = -sum(np.outer(lams[i], tlams[i]) for i in range(n - 2))
    L = np.column_stack([lams[n - 2], lams[n - 1]])
    sol = np.linalg.solve(L, rhs)
    tlams.extend([sol[0], sol[1]])
    return lams, tlams, [spinor_to_vec(lams[i], tlams[i]) for i in range(n)]


def pol_vec(lam, tlam, hel, ref_l, ref_t):
    if hel == -1:
        return spinor_to_vec(lam, ref_t) / (np.sqrt(2.0) * sq(tlam, ref_t))
    return spinor_to_vec(ref_l, tlam) / (np.sqrt(2.0) * ang(ref_l, lam))


def make_on_shell_state(k, ep, ctx):
    A = np.zeros(16, dtype=complex)
    ep_c = ETA_LOR @ ep
    for mu in range(4):
        A[FIDX[(mu,)]] = ep_c[mu]
    kc = ETA_LOR @ k
    F = sum(kc[mu] * E_OPS[mu] for mu in range(4)) @ A
    x = np.zeros(32, dtype=complex)
    x[:16] = A
    x[16:] = -(ctx["P_plus"] @ F)
    return x


def ym_bg_amp_standard(ks, eps):
    n = len(ks)
    J = {(i, i + 1): (eps[i], ks[i]) for i in range(n - 1)}
    for length in range(2, n):
        for i in range(0, n - length):
            j = i + length; ktot = sum(ks[i:j]); val = np.zeros(4, dtype=complex)
            for m in range(i + 1, j):
                e1, p1 = J[(i, m)]; e2, p2 = J[(m, j)]
                val += (dot4(e1, e2) * (p1 - p2) + 2 * dot4(p2, e1) * e2 - 2 * dot4(p1, e2) * e1) / np.sqrt(2.0)
            for m1 in range(i + 1, j - 1):
                for m2 in range(m1 + 1, j):
                    e1, e2, e3 = J[(i, m1)][0], J[(m1, m2)][0], J[(m2, j)][0]
                    val += (2 * dot4(e1, e3) * e2 - dot4(e1, e2) * e3 - dot4(e2, e3) * e1) / 2.0
            if length < n - 1:
                J[(i, j)] = (val / dot4(ktot, ktot), ktot)
            else:
                return dot4(eps[n - 1], val)


def ym_bg_amp_first_order(ks, xs, alg):
    n = len(ks)
    J = {(i, i + 1): (xs[i], ks[i]) for i in range(n - 1)}
    for length in range(2, n):
        for i in range(0, n - length):
            j = i + length; ktot = sum(ks[i:j]); val = np.zeros(32, dtype=complex)
            for m in range(i + 1, j):
                val += mul2(J[(i, m)][0], J[(m, j)][0])
            if length < n - 1:
                J[(i, j)] = ((alg.make_h(ktot) @ val) / dot4(ktot, ktot), ktot)
            else:
                return xs[n - 1] @ G_PAIR @ val


def all_cubic_trees(leaves):
    if len(leaves) == 1:
        return [leaves[0]]
    first, rest = leaves[0], leaves[1:]; m = len(rest); trees = []
    for mask in range(0, (1 << m) - 1):
        L_l = (first,) + tuple(rest[i] for i in range(m) if (mask >> i) & 1)
        R_l = tuple(rest[i] for i in range(m) if not ((mask >> i) & 1))
        for tL in all_cubic_trees(L_l):
            for tR in all_cubic_trees(R_l):
                trees.append((tL, tR))
    return trees


def tree_leaves(T):
    return (T,) if isinstance(T, int) else tuple(sorted(tree_leaves(T[0]) + tree_leaves(T[1])))


def relabel_tree(T, perm):
    return perm[T] if isinstance(T, int) else (relabel_tree(T[0], perm), relabel_tree(T[1], perm))


def canonicalize_tree(T):
    if isinstance(T, int):
        return T, 1
    cL, sL = canonicalize_tree(T[0]); cR, sR = canonicalize_tree(T[1])
    return ((cL, cR), sL * sR) if min(tree_leaves(cL)) < min(tree_leaves(cR)) else ((cR, cL), -sL * sR)


def tree_internal_edges(T, is_root=True):
    if isinstance(T, int):
        return []
    edges = [] if is_root else [tree_leaves(T)]
    return edges + tree_internal_edges(T[0], False) + tree_internal_edges(T[1], False)


def tree_denom(T, ks):
    d = 1.0 + 0.0j
    for S in tree_internal_edges(T, True):
        kS = sum(ks[i] for i in S); d *= dot4(kS, kS)
    return d


def planar_trees_for_ordering(order):
    if len(order) == 1:
        return [(order[0], 1)]
    out = []
    for split in range(1, len(order)):
        for tL, sL in planar_trees_for_ordering(order[:split]):
            for tR, sR in planar_trees_for_ordering(order[split:]):
                ct, sc = canonicalize_tree((tL, tR)); out.append((ct, sL * sR * sc))
    return out


def all_jacobi_triplets(trees):
    triplets = {}
    def walk(T, rebuild):
        if isinstance(T, int):
            return
        L, R = T
        if not isinstance(L, int):
            A, B = L; C = R
            t1, s1 = canonicalize_tree(rebuild(((A, B), C)))
            t2, s2 = canonicalize_tree(rebuild(((B, C), A)))
            t3, s3 = canonicalize_tree(rebuild(((C, A), B)))
            key = tuple(sorted([t1, t2, t3], key=repr))
            if key not in triplets:
                triplets[key] = [(t1, s1), (t2, s2), (t3, s3)]
            walk(L, lambda sub: rebuild((sub, R)))
        if not isinstance(R, int):
            A, B = R; C = L
            t1, s1 = canonicalize_tree(rebuild((C, (A, B))))
            t2, s2 = canonicalize_tree(rebuild((A, (B, C))))
            t3, s3 = canonicalize_tree(rebuild((B, (C, A))))
            key = tuple(sorted([t1, t2, t3], key=repr))
            if key not in triplets:
                triplets[key] = [(t1, s1), (t2, s2), (t3, s3)]
            walk(R, lambda sub: rebuild((L, sub)))
    for T in trees:
        walk(T, lambda x: x)
    return list(triplets.values())


def tree_to_gca_word(T, degs_A):
    def to_lie(sub):
        if isinstance(sub, int):
            return {((sub,),): 1}
        dL, dR = to_lie(sub[0]), to_lie(sub[1]); out = defaultdict(int)
        for wL, cL in dL.items():
            for wR, cR in dR.items():
                for wb, cb in bracket_words(wL, wR, degs_A).items():
                    out[wb] += -cL * cR * cb
        return {k: v for k, v in out.items() if v != 0}
    dL, dR = to_lie(T[0]), to_lie(T[1]); out = defaultdict(int)
    for wL, cL in dL.items():
        for wR, cR in dR.items():
            wp, sp = prod_words(wL, wR, degs_A); out[wp] += cL * cR * sp
    return {k: v for k, v in out.items() if v != 0}


def compute_cobar_bcj_numerators(ks, xs, alg, ctx, use_raw=False):
    n = len(ks); m = n - 1
    degs_A = {i: 1 for i in range(m)}
    cob = get_cobar(m, (1,) * m)
    idx_K = cob["idx_K"]
    trees = all_cubic_trees(tuple(range(m)))
    tree_words, needed_list, needed_idx = {}, [], {}
    for T in trees:
        tw = tree_to_gca_word(T, degs_A)
        tree_words[T] = tw
        for ow in tw:
            if ow not in needed_idx:
                needed_idx[ow] = len(needed_list)
                needed_list.append(ow)
    n_batch = len(needed_list)
    mat_init = np.zeros((cob["dim"], n_batch), dtype=complex)
    for col, ow in enumerate(needed_list):
        elem = tuple(tuple(((i,),) for i in cyc) for cyc in ow)
        mat_init[idx_K[elem], col] = 1.0
    st = CobarBatchState(ks[:m], n_batch)
    st.add_matrix(tuple((i,) for i in range(m)), (1,) * m, tuple(xs[:m]), mat_init)
    p_mat = apply_pmap_batch(st, alg, ctx, use_raw=use_raw)
    word_vals = (xs[n - 1] @ G_PAIR) @ p_mat
    nums = {T: sum(c * word_vals[needed_idx[ow]] for ow, c in tree_words[T].items()) for T in trees}
    return trees, nums, n_batch


def check_perm_equivariance(ks, xs, nums, perms_to_check, alg, ctx, use_raw=False, return_dict=False):
    m = len(ks) - 1
    max_num = max(abs(v) for v in nums.values())
    per_perm = {}
    for perm in perms_to_check:
        ks_p = [ks[i] for i in perm] + [ks[m]]
        xs_p = [xs[i] for i in perm] + [xs[m]]
        _, nums_p, _ = compute_cobar_bcj_numerators(ks_p, xs_p, alg, ctx, use_raw=use_raw)
        p_rel = 0.0
        for T_p, val_p in nums_p.items():
            T_orig, sgn = canonicalize_tree(relabel_tree(T_p, perm))
            p_rel = max(p_rel, abs(val_p * sgn - nums[T_orig]) / max_num)
        per_perm[perm] = p_rel
    max_rel = max(per_perm.values()) if per_perm else 0.0
    return (max_rel, per_perm) if return_dict else max_rel


def verify_section_5_bcj(ctx, alg):
    print("\n" + "=" * 78)
    print("SECTION 5: MANIFESTLY LOCAL S_{n-1}-EQUIVARIANT BCJ NUMERATORS (n=4,5,6)")
    print("=" * 78)
    rng = np.random.default_rng(2026)
    ref_l = rng.normal(size=2) + 1j * rng.normal(size=2)
    ref_t = rng.normal(size=2) + 1j * rng.normal(size=2)
    ref_l2 = rng.normal(size=2) + 1j * rng.normal(size=2)
    ref_t2 = rng.normal(size=2) + 1j * rng.normal(size=2)

    # 5a. Closed-form 4-point and 3-term 5-point formulas directly from theta_2, h, theta_3
    lams4, tlams4, ks4 = gen_n_point_kinematics(4, seed=504)
    eps4 = [pol_vec(lams4[i], tlams4[i], (-1, -1, 1, 1)[i], ref_l, ref_t) for i in range(4)]
    xs4 = [make_on_shell_state(ks4[i], eps4[i], ctx) for i in range(4)]
    trees4, nums4_cob, _ = compute_cobar_bcj_numerators(ks4, xs4, alg, ctx)
    e_4match = 0.0
    for T in trees4:
        (i, j), k = (T[0], T[1]) if isinstance(T[0], tuple) else (T[1], T[0])
        sgn = 1 if isinstance(T[0], tuple) else -1
        n_cl = sgn * (xs4[3] @ G_PAIR @ mul2(alg.make_h(ks4[i] + ks4[j]) @ mul2(xs4[i], xs4[j]), xs4[k]))
        e_4match = max(e_4match, abs(n_cl - nums4_cob[T]))
    assert e_4match < 1e-13
    print(f"  Closed-form n=4 vs cobar: max |N_closed - N_cobar| = {e_4match:.2e}")

    lams5, tlams5, ks5 = gen_n_point_kinematics(5, seed=505)
    eps5 = [pol_vec(lams5[i], tlams5[i], (-1, 1, -1, 1, 1)[i], ref_l, ref_t) for i in range(5)]
    xs5 = [make_on_shell_state(ks5[i], eps5[i], ctx) for i in range(5)]
    def s2_5(i, j): return dot4(ks5[i] + ks5[j], ks5[i] + ks5[j])
    def s3_5(i, j, k): return dot4(ks5[i] + ks5[j] + ks5[k], ks5[i] + ks5[j] + ks5[k])
    def ta(i, j, k, l): return xs5[4] @ G_PAIR @ alg.theta3([mul2(xs5[i], xs5[j]), xs5[k], xs5[l]], [2, 1, 1])
    def tb(i, j, k, l): return xs5[4] @ G_PAIR @ mul2(alg.theta3([xs5[i], xs5[j], xs5[k]], [1, 1, 1]), xs5[l])
    def nc_cl(i, j, k, l):
        v12 = alg.make_h(ks5[i] + ks5[j]) @ mul2(xs5[i], xs5[j])
        v123 = alg.make_h(ks5[i] + ks5[j] + ks5[k]) @ mul2(v12, xs5[k])
        return (xs5[4] @ G_PAIR @ mul2(v123, xs5[l])
                - (1.0 / 3.0) * s2_5(i, j) * tb(i, j, k, l)
                + (1.0 / 3.0) * s3_5(i, j, k) * ta(i, j, k, l))
    def ns_cl(i, j, k, l):
        v12 = alg.make_h(ks5[i] + ks5[j]) @ mul2(xs5[i], xs5[j])
        v34 = alg.make_h(ks5[k] + ks5[l]) @ mul2(xs5[k], xs5[l])
        return (xs5[4] @ G_PAIR @ mul2(v12, v34)
                + (1.0 / 3.0) * s2_5(i, j) * ta(k, l, i, j)
                - (1.0 / 3.0) * s2_5(k, l) * ta(i, j, k, l))
    e_c4_1 = abs(ta(0, 1, 2, 3) + ta(1, 2, 0, 3) + ta(2, 0, 1, 3) + 2.0 * tb(0, 1, 2, 3))
    e_c4_2 = abs(tb(0, 1, 2, 3) - tb(0, 1, 3, 2) + 2.0 * ta(0, 1, 2, 3) + ta(2, 3, 0, 1))
    e_5A = max(abs(nc_cl(i, j, k, l) - nc_cl(i, j, l, k) - ns_cl(i, j, k, l)) for i, j, k, l in permutations(range(4)))
    e_5B = max(abs(nc_cl(i, j, k, l) + nc_cl(j, k, i, l) + nc_cl(k, i, j, l)) for i, j, k, l in permutations(range(4)))
    e_5amp = 0.0
    for a, b, c, d in permutations(range(4)):
        A_cl = (nc_cl(a, b, c, d) / (s2_5(a, b) * s3_5(a, b, c))
                - nc_cl(b, c, a, d) / (s2_5(b, c) * s3_5(a, b, c))
                + ns_cl(a, b, c, d) / (s2_5(a, b) * s2_5(c, d))
                - nc_cl(b, c, d, a) / (s2_5(b, c) * s3_5(b, c, d))
                + nc_cl(c, d, b, a) / (s2_5(c, d) * s3_5(b, c, d)))
        A_ref = ym_bg_amp_first_order([ks5[a], ks5[b], ks5[c], ks5[d], ks5[4]],
                                      [xs5[a], xs5[b], xs5[c], xs5[d], xs5[4]], alg)
        e_5amp = max(e_5amp, abs(A_cl - A_ref) / abs(A_ref))
    assert max(e_c4_1, e_c4_2, e_5A, e_5B, e_5amp) < 1e-13
    print(f"  Closed-form 3-term n=5: c4_ids=({e_c4_1:.1e},{e_c4_2:.1e}), TypeA={e_5A:.1e}, TypeB={e_5B:.1e}, max_amp_err(24 perms)={e_5amp:.2e}")

    # 5b. Universal equivariant cobar BCJ numerators for n = 4, 5, 6 + S_{n-1} relabelling invariance!
    perm_tests = {
        4: [(1, 0, 2), (0, 2, 1), (2, 0, 1)],
        5: [(1, 0, 2, 3), (0, 2, 1, 3), (3, 1, 0, 2)],
        6: [(1, 0, 2, 3, 4), (0, 2, 1, 3, 4), (3, 0, 4, 1, 2)],
    }
    test_cases = [
        (4, [(1, 1, 1, 1), (-1, 1, 1, 1), (-1, -1, 1, 1), (-1, 1, -1, 1), (1, 1, -1, -1)]),
        (5, [(-1, -1, 1, 1, 1), (-1, 1, -1, 1, 1), (1, 1, -1, -1, -1)]),
        (6, [(-1, -1, 1, 1, 1, 1), (1, 1, -1, -1, -1, -1), (-1, -1, -1, 1, 1, 1), (-1, 1, -1, 1, -1, 1)]),
    ]
    for n, hels_list in test_cases:
        lams, tlams, ks = gen_n_point_kinematics(n, seed=500 + n)
        m = n - 1
        trees = all_cubic_trees(tuple(range(m)))
        triplets = all_jacobi_triplets(trees)
        all_perms = list(permutations(range(m)))
        expected_ratio = -1j * (np.sqrt(2.0) ** (n - 4))
        print(f"\n  [n={n}: {len(trees)} cubic trees, {len(triplets)} Jacobi triplets, {len(all_perms)} color-ordered amps]")

        for hels in hels_list:
            t_h = time.time()
            eps = [pol_vec(lams[i], tlams[i], hels[i], ref_l, ref_t) for i in range(n)]
            xs = [make_on_shell_state(ks[i], eps[i], ctx) for i in range(n)]
            _, nums, n_basis = compute_cobar_bcj_numerators(ks, xs, alg, ctx)
            max_num = max(abs(v) for v in nums.values())
            max_jac = max(abs(sum(s * nums[T] for T, s in trip)) for trip in triplets)

            ptrees0 = planar_trees_for_ordering(tuple(range(m)))
            A0_std = ym_bg_amp_standard(ks, eps)
            if abs(A0_std) < 1e-10:
                A0_bcj = sum(s * nums[T] / tree_denom(T, ks) for T, s in ptrees0)
                assert abs(A0_bcj) < 1e-12
                print(f"    hels={hels}: vanishing sector |A_bcj|={abs(A0_bcj):.2e}, |A_std|={abs(A0_std):.2e}")
                continue

            rel_jac = max_jac / max_num
            max_err_fo = 0.0
            max_err_std = 0.0
            for perm in all_perms:
                ptrees = planar_trees_for_ordering(perm)
                A_bcj = sum(s * nums[T] / tree_denom(T, ks) for T, s in ptrees)
                ks_p = [ks[i] for i in perm] + [ks[n - 1]]
                xs_p = [xs[i] for i in perm] + [xs[n - 1]]
                eps_p = [eps[i] for i in perm] + [eps[n - 1]]
                A_fo = ym_bg_amp_first_order(ks_p, xs_p, alg)
                A_std = ym_bg_amp_standard(ks_p, eps_p)
                max_err_fo = max(max_err_fo, abs(A_bcj - A_fo) / abs(A_fo))
                max_err_std = max(max_err_std, abs(A_bcj - expected_ratio * A_std) / abs(expected_ratio * A_std))

            rel_perm, last_perm_errs = check_perm_equivariance(ks, xs, nums, perm_tests[n], alg, ctx, return_dict=True)
            assert rel_jac < 1e-13 and max_err_fo < 1e-10 and max_err_std < 1e-10 and rel_perm < 1e-13
            print(f"    hels={hels} ({n_basis:2d} basis, {time.time()-t_h:4.2f}s): "
                  f"rel_Jac={rel_jac:.2e}, S_{m}_relabel={rel_perm:.2e}, "
                  f"err_1stOrd={max_err_fo:.2e}, err_FeynYM={max_err_std:.2e}")

        # Gauge invariance (reference spinor shift) & pure-gauge Ward identity (eps_0 = k_0)
        h_g = hels_list[-1]
        eps1 = [pol_vec(lams[i], tlams[i], h_g[i], ref_l, ref_t) for i in range(n)]
        xs1 = [make_on_shell_state(ks[i], eps1[i], ctx) for i in range(n)]
        A1 = ym_bg_amp_first_order(ks, xs1, alg)

        eps2 = [pol_vec(lams[i], tlams[i], h_g[i], ref_l2, ref_t2) for i in range(n)]
        xs2 = [make_on_shell_state(ks[i], eps2[i], ctx) for i in range(n)]
        _, nums2, _ = compute_cobar_bcj_numerators(ks, xs2, alg, ctx)
        ptrees_id = planar_trees_for_ordering(tuple(range(m)))
        A2 = sum(s * nums2[T] / tree_denom(T, ks) for T, s in ptrees_id)
        e_gauge = abs(A2 - A1) / abs(A1)
        rel_jac2 = max(abs(sum(s * nums2[T] for T, s in trip)) for trip in triplets) / max(abs(v) for v in nums2.values())

        eps_w = list(eps1); eps_w[0] = ks[0]
        xs_w = [make_on_shell_state(ks[i], eps_w[i], ctx) for i in range(n)]
        _, nums_w, _ = compute_cobar_bcj_numerators(ks, xs_w, alg, ctx)
        A_w = sum(s * nums_w[T] / tree_denom(T, ks) for T, s in ptrees_id)
        e_ward = abs(A_w) / abs(A1)

        assert e_gauge < 1e-11 and rel_jac2 < 1e-13 and e_ward < 1e-11
        print(f"    Gauge & Ward on {h_g}: gauge_err={e_gauge:.2e}, rel_Jac(ref2)={rel_jac2:.2e}, Ward(eps_0=k_0)={e_ward:.2e}")

        # Direct before-vs-after diagnostic at n=6: old non-equivariant g_raw vs new g_eq under swap(0,1) & swap(1,2)
        if n == 6:
            _, nums_raw, _ = compute_cobar_bcj_numerators(ks, xs1, alg, ctx, use_raw=True)
            raw_01 = check_perm_equivariance(ks, xs1, nums_raw, [(1, 0, 2, 3, 4)], alg, ctx, use_raw=True)
            raw_12 = check_perm_equivariance(ks, xs1, nums_raw, [(0, 2, 1, 3, 4)], alg, ctx, use_raw=True)
            eq_01 = last_perm_errs[(1, 0, 2, 3, 4)]
            eq_12 = last_perm_errs[(0, 2, 1, 3, 4)]
            assert raw_01 > 1e-2 and raw_12 > 1e-2 and eq_01 < 1e-13 and eq_12 < 1e-13
            print(f"    Before/after g_raw -> g_eq relabelling on {h_g}: "
                  f"swap(0,1) {raw_01:.2e} -> {eq_01:.2e}, swap(1,2) {raw_12:.2e} -> {eq_12:.2e}")


if __name__ == "__main__":
    verify_section_1_and_2()
    verify_section_3_curved_cp2()
    ctx_lor = build_signature("lorentzian")
    alg_lor = CyclicShallowBVAlgebra(ctx_lor)
    verify_section_4_cobar(ctx_lor, alg_lor)
    verify_section_5_bcj(ctx_lor, alg_lor)
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {time.time() - T_START:.2f}s (EXIT 0)")
    print("=" * 78)
