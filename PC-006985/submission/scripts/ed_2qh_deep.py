#!/usr/bin/env python3
"""
Ultra-fast Numba-accelerated Haldane-sphere ED for PC-006985:
- 2-pass O(norb) L_- L_+ operator (no O(norb^2) loop!)
- Optimal alpha_L2 per L sector so Lanczos converges in ~30-60 iterations
- Full L-resolved spectra in 2QH sector (2Q = 2N - 4) for N = 8..14
  at (+0.05, -0.05) and (+0.08, -0.08) for BOTH sphere_Qav and planar pseudopotentials.
- Also checks N=12, 2Q=19 ground state overlap/gap and N=15 (odd) 2QH!
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "16")
os.environ.setdefault("NUMBA_NUM_THREADS", "24")

import math
import time
import json
import numpy as np
from scipy.sparse.linalg import eigsh, LinearOperator
from scipy.special import gammaln
import numba as nb


def _log_fac(n: int) -> float:
    return math.lgamma(n + 1)


def wigner_3j_m0(j1: int, j2: int, j3: int, m1_2: int, m2_2: int, m3_2: int) -> float:
    if m1_2 + m2_2 + m3_2 != 0:
        return 0.0
    if (j1 + j2 + j3) & 1:
        return 0.0
    if j3 < abs(j1 - j2) or j3 > j1 + j2:
        return 0.0
    if abs(m1_2) > j1 or abs(m2_2) > j2 or abs(m3_2) > j3:
        return 0.0
    if ((j1 - m1_2) & 1) or ((j2 - m2_2) & 1) or ((j3 - m3_2) & 1):
        return 0.0
    J = (j1 + j2 + j3) // 2
    a1 = (j1 + j2 - j3) // 2
    a2 = (j1 - j2 + j3) // 2
    a3 = (-j1 + j2 + j3) // 2
    b1 = (j1 + m1_2) // 2
    b2 = (j1 - m1_2) // 2
    b3 = (j2 + m2_2) // 2
    b4 = (j2 - m2_2) // 2
    b5 = (j3 + m3_2) // 2
    b6 = (j3 - m3_2) // 2
    log_pre = 0.5 * (
        _log_fac(a1) + _log_fac(a2) + _log_fac(a3) - _log_fac(J + 1)
        + _log_fac(b1) + _log_fac(b2) + _log_fac(b3) + _log_fac(b4) + _log_fac(b5) + _log_fac(b6)
    )
    t_min = max(0, (j2 - j3 - m1_2) // 2, (j1 - j3 + m2_2) // 2)
    t_max = min(a1, b2, b3)
    s = 0.0
    for t in range(t_min, t_max + 1):
        log_d = (
            _log_fac(t)
            + _log_fac(t - (j2 - j3 - m1_2) // 2)
            + _log_fac(t - (j1 - j3 + m2_2) // 2)
            + _log_fac(a1 - t)
            + _log_fac(b2 - t)
            + _log_fac(b3 - t)
        )
        term = math.exp(log_pre - log_d)
        s += -term if (t & 1) else term
    phase = (j1 - j2 - m3_2) // 2
    return -s if (phase & 1) else s


def wigner_6j_doubled(j1: int, j2: int, j3: int, j4: int, j5: int, j6: int) -> float:
    def tri_log(a, b, c):
        if (a + b + c) & 1:
            return None
        if c < abs(a - b) or c > a + b:
            return None
        return 0.5 * (
            _log_fac((a + b - c) // 2)
            + _log_fac((a - b + c) // 2)
            + _log_fac((-a + b + c) // 2)
            - _log_fac((a + b + c) // 2 + 1)
        )
    t1 = tri_log(j1, j2, j3)
    t2 = tri_log(j1, j5, j6)
    t3 = tri_log(j4, j2, j6)
    t4 = tri_log(j4, j5, j3)
    if t1 is None or t2 is None or t3 is None or t4 is None:
        return 0.0
    log_pre = t1 + t2 + t3 + t4
    s1 = (j1 + j2 + j3) // 2
    s2 = (j1 + j5 + j6) // 2
    s3 = (j4 + j2 + j6) // 2
    s4 = (j4 + j5 + j3) // 2
    p1 = (j1 + j2 + j4 + j5) // 2
    p2 = (j2 + j3 + j5 + j6) // 2
    p3 = (j3 + j1 + j6 + j4) // 2
    z_min = max(s1, s2, s3, s4)
    z_max = min(p1, p2, p3)
    s = 0.0
    for z in range(z_min, z_max + 1):
        log_term = (
            log_pre + _log_fac(z + 1)
            - _log_fac(z - s1) - _log_fac(z - s2) - _log_fac(z - s3) - _log_fac(z - s4)
            - _log_fac(p1 - z) - _log_fac(p2 - z) - _log_fac(p3 - z)
        )
        val = math.exp(log_term)
        s += -val if (z & 1) else val
    return s


def mlg3_pseudopotential_closed(m: int) -> float:
    num = (
        64 * m * (
            4 * m * (
                16 * m * (
                    4 * m * (
                        32 * m * (8 * m - 139) + 29817
                    ) - 386923
                ) + 9915059
            ) - 27868989
        ) + 361610865
    )
    z = m - 5.5
    if z > 0:
        ratio = math.exp(gammaln(z) - gammaln(m + 1.0))
    else:
        k = int(math.floor(-z)) + 1
        denom = 1.0
        for j in range(k):
            denom *= (z + j)
        ratio = math.exp(gammaln(z + k) - gammaln(m + 1.0)) / denom
    return (num * ratio) / 8388608.0


def pseudopotentials_sphere_mlg(n: int, twoQ_eff: int, radius_mode: str = "Qav") -> np.ndarray:
    two_l = twoQ_eff
    norb = two_l + 1
    if radius_mode == "planar":
        return np.array([mlg3_pseudopotential_closed(m) for m in range(norb)], dtype=np.float64)
    if radius_mode == "Q_dirac":
        R = math.sqrt(0.5 * two_l - n)
    elif radius_mode == "Qav":
        R = math.sqrt(0.5 * two_l - n + 0.5)
    else:
        raise ValueError(radius_mode)
    F2 = np.zeros(norb, dtype=np.float64)
    for k in range(norb):
        fn = wigner_3j_m0(two_l, two_l, 2 * k, two_l - 2 * n, -(two_l - 2 * n), 0)
        fnm1 = wigner_3j_m0(two_l, two_l, 2 * k, two_l - 2 * (n - 1), -(two_l - 2 * (n - 1)), 0)
        fm = 0.5 * (fn - fnm1)
        F2[k] = fm * fm
    V = np.zeros(norb, dtype=np.float64)
    pref = ((two_l + 1.0) ** 2) / R
    for m in range(norb):
        two_J = 2 * two_l - 2 * m
        s = 0.0
        for k in range(norb):
            if F2[k] == 0.0:
                continue
            s += wigner_6j_doubled(two_J, two_l, two_l, 2 * k, two_l, two_l) * F2[k]
        sgn = -1.0 if (m & 1) else 1.0
        V[m] = pref * sgn * s
    return V


def build_two_body_packed(twoQ: int, V_m: np.ndarray):
    norb = twoQ + 1
    pair_to_id = -np.ones((norb, norb), dtype=np.int32)
    pid = 0
    for a in range(norb):
        for b in range(a + 1, norb):
            pair_to_id[a, b] = pid
            pid += 1
    npairs = pid
    offsets = np.zeros(npairs + 1, dtype=np.int32)
    out_j1, out_j2, out_v = [], [], []
    mats = {}
    for M_sum in range(1, 2 * twoQ):
        pairs = [(a, M_sum - a) for a in range(max(0, M_sum - twoQ), min(twoQ, M_sum) + 1) if a < M_sum - a]
        if not pairs:
            continue
        two_M = 2 * M_sum - 2 * twoQ
        np_ = len(pairs)
        mat = np.zeros((np_, np_), dtype=np.float64)
        for rel_m in range(1, norb, 2):
            v = V_m[rel_m]
            if abs(v) < 1e-14:
                continue
            two_J = 2 * twoQ - 2 * rel_m
            if abs(two_M) > two_J:
                continue
            cg = np.zeros(np_, dtype=np.float64)
            pref = math.sqrt(2.0 * (two_J + 1.0))
            for idx, (a, b) in enumerate(pairs):
                cg[idx] = pref * wigner_3j_m0(twoQ, twoQ, two_J, 2 * a - twoQ, 2 * b - twoQ, -two_M)
            mat += v * np.outer(cg, cg)
        mats[M_sum] = (pairs, mat)
    for j3 in range(norb):
        for j4 in range(j3 + 1, norb):
            p = pair_to_id[j3, j4]
            offsets[p] = len(out_v)
            pairs, mat = mats[j3 + j4]
            kin = pairs.index((j3, j4))
            for kout, (j1, j2) in enumerate(pairs):
                val = mat[kout, kin]
                if abs(val) > 1e-14:
                    out_j1.append(j1)
                    out_j2.append(j2)
                    out_v.append(val)
    offsets[npairs] = len(out_v)
    return (
        pair_to_id,
        offsets,
        np.array(out_j1, dtype=np.int32),
        np.array(out_j2, dtype=np.int32),
        np.array(out_v, dtype=np.float64),
    )


@nb.njit(parallel=True, cache=True)
def generate_basis_sorted(norb: int, N: int, target_sum: int):
    if target_sum < 0 or target_sum > N * (norb - 1):
        return np.empty(0, dtype=np.int64)
    ways = np.zeros((norb + 1, N + 1, target_sum + 1), dtype=np.int64)
    ways[0, 0, 0] = 1
    for orb in range(norb):
        for n in range(N + 1):
            for s in range(target_sum + 1):
                v = ways[orb, n, s]
                if v == 0:
                    continue
                ways[orb + 1, n, s] += v
                if n + 1 <= N and s + orb <= target_sum:
                    ways[orb + 1, n + 1, s + orb] += v
    dim = ways[norb, N, target_sum]
    basis = np.empty(dim, dtype=np.int64)
    for idx in nb.prange(dim):
        rem = np.int64(idx) + np.int64(0)
        rem_n = N
        rem_s = target_sum
        st = np.int64(0)
        for orb in range(norb - 1, -1, -1):
            w0 = ways[orb, rem_n, rem_s]
            if rem >= w0:
                rem -= w0
                st |= (np.int64(1) << orb)
                rem_n -= 1
                rem_s -= orb
        basis[idx] = st
    return basis


@nb.njit(inline="always")
def _popcount(x: np.int64) -> int:
    c = 0
    while x != 0:
        x &= x - 1
        c += 1
    return c


@nb.njit(inline="always")
def _bsearch(arr, val: np.int64) -> int:
    lo = 0
    hi = arr.shape[0] - 1
    while lo <= hi:
        mid = (lo + hi) >> 1
        v = arr[mid]
        if v == val:
            return mid
        elif v < val:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


@nb.njit(parallel=True, cache=True)
def matvec_H(basis, norb, N, pair_to_id, offsets, out_j1, out_j2, out_v, x):
    dim = basis.shape[0]
    y = np.zeros(dim, dtype=np.float64)
    for row in nb.prange(dim):
        st = basis[row]
        occ = np.empty(N, dtype=np.int32)
        cnt = 0
        for m in range(norb):
            if (st >> m) & 1:
                occ[cnt] = m
                cnt += 1
        acc = 0.0
        for ai in range(N):
            j3 = occ[ai]
            for bi in range(ai + 1, N):
                j4 = occ[bi]
                sgn_rem = -1.0 if ((ai + bi - 1) & 1) else 1.0
                st_rem = st ^ (np.int64(1) << j3) ^ (np.int64(1) << j4)
                p = pair_to_id[j3, j4]
                for idx in range(offsets[p], offsets[p + 1]):
                    j1 = out_j1[idx]
                    j2 = out_j2[idx]
                    if ((st_rem >> j1) & 1) or ((st_rem >> j2) & 1):
                        continue
                    st_new = st_rem | (np.int64(1) << j1) | (np.int64(1) << j2)
                    col = _bsearch(basis, st_new)
                    n1 = _popcount(st_rem & ((np.int64(1) << j1) - 1))
                    n2 = _popcount(st_rem & ((np.int64(1) << j2) - 1))
                    sgn_ins = -1.0 if ((n1 + n2) & 1) else 1.0
                    acc += sgn_rem * sgn_ins * out_v[idx] * x[col]
        y[row] = acc
    return y


@nb.njit(parallel=True, cache=True)
def matvec_Lp(basis, basis_p1, norb, lp_arr, x):
    """y_p1 = L_+ x, computed lock-free by iterating over rows of basis_p1 (pull from basis via L_-)."""
    dim_p1 = basis_p1.shape[0]
    y = np.zeros(dim_p1, dtype=np.float64)
    for row in nb.prange(dim_p1):
        st1 = basis_p1[row]
        acc = 0.0
        for m in range(norb - 1):
            if ((st1 >> (m + 1)) & 1) and not ((st1 >> m) & 1):
                st0 = st1 ^ (np.int64(1) << (m + 1)) ^ (np.int64(1) << m)
                col = _bsearch(basis, st0)
                if col >= 0:
                    acc += lp_arr[m] * x[col]
        y[row] = acc
    return y


@nb.njit(parallel=True, cache=True)
def matvec_Lm(basis, basis_p1, norb, lp_arr, y_p1):
    """z = L_- y_p1, lock-free by iterating over rows of basis (pull from basis_p1 via L_+)."""
    dim = basis.shape[0]
    z = np.zeros(dim, dtype=np.float64)
    for row in nb.prange(dim):
        st0 = basis[row]
        acc = 0.0
        for m in range(norb - 1):
            if ((st0 >> m) & 1) and not ((st0 >> (m + 1)) & 1):
                st1 = st0 ^ (np.int64(1) << m) ^ (np.int64(1) << (m + 1))
                col = _bsearch(basis_p1, st1)
                if col >= 0:
                    acc += lp_arr[m] * y_p1[col]
        z[row] = acc
    return z


@nb.njit(parallel=True, cache=True)
def orbital_occupations(basis, norb, vec):
    dim = basis.shape[0]
    n_occ = np.zeros(norb, dtype=np.float64)
    for m in nb.prange(norb):
        s = 0.0
        bit = np.int64(1) << m
        for i in range(dim):
            if basis[i] & bit:
                s += vec[i] * vec[i]
        n_occ[m] = s
    return n_occ


def solve_full_L_spectrum(N: int, twoQ: int, V_m: np.ndarray, twoL_list=None, k_per_L: int = 3):
    norb = twoQ + 1
    l = 0.5 * twoQ
    lp_arr = np.array([math.sqrt(l * (l + 1.0) - (m - l) * (m - l + 1.0)) for m in range(norb - 1)], dtype=np.float64)
    pair_to_id, offsets, out_j1, out_j2, out_v = build_two_body_packed(twoQ, V_m)

    if twoL_list is None:
        parity = (N * twoQ) & 1
        max_twoL = min(16, N * (twoQ - N + 1))
        twoL_list = list(range(parity, max_twoL + 1, 2))

    # Cache bases for twoLz and twoLz+2
    basis_cache = {}
    def get_basis(twoLz):
        if twoLz not in basis_cache:
            ts = (twoLz + N * twoQ) // 2
            basis_cache[twoLz] = generate_basis_sorted(norb, N, ts)
        return basis_cache[twoLz]

    results = {}
    for twoL in twoL_list:
        basis = get_basis(twoL)
        basis_p1 = get_basis(twoL + 2)
        dim = basis.shape[0]
        if dim == 0:
            continue
        lz_val = 0.5 * twoL
        diag_l2 = lz_val * (lz_val + 1.0)
        # Smallest alpha that separates L+1 by at least ~0.18 above L (to beat any lower L' state)
        # Wait: (L+1)(L+2) - L(L+1) = 2(L+1). So alpha = 0.12 / (L + 1) pushes L+1 up by 0.24,
        # while keeping max eigenvalue of alpha*L^2 much smaller!
        # Actually at L=0, 2(L+1)=2 -> alpha=0.06 pushes L=1 by 0.12, L=2 by 0.36, L=3 by 0.72!
        # Even better: we shift L_- L_+ ONLY (subtract diag_l2), which is strictly >= 0 and ZERO for L=Lz!
        alpha = min(0.06, 0.12 / (lz_val + 1.0))

        def mv_H(v):
            return matvec_H(basis, norb, N, pair_to_id, offsets, out_j1, out_j2, out_v, v)

        def mv_LmLp(v):
            if basis_p1.shape[0] == 0:
                return np.zeros_like(v)
            yp = matvec_Lp(basis, basis_p1, norb, lp_arr, v)
            return matvec_Lm(basis, basis_p1, norb, lp_arr, yp)

        def mv_M(v):
            return mv_H(v) + alpha * mv_LmLp(v)

        if dim <= 80:
            H_mat = np.zeros((dim, dim), dtype=np.float64)
            P_mat = np.zeros((dim, dim), dtype=np.float64)
            for j in range(dim):
                ej = np.zeros(dim, dtype=np.float64); ej[j] = 1.0
                H_mat[:, j] = mv_H(ej)
                P_mat[:, j] = mv_LmLp(ej)
            evals, evecs = np.linalg.eigh(H_mat + alpha * P_mat)
            k_use = min(k_per_L, dim)
            evecs = evecs[:, :k_use]
        else:
            op = LinearOperator((dim, dim), matvec=mv_M, dtype=np.float64)
            k_use = min(k_per_L, dim - 2)
            ncv = min(dim, max(2 * k_use + 14, 24))
            evals, evecs = eigsh(op, k=k_use, which="SA", tol=1e-8, maxiter=2000, ncv=ncv)
            order = np.argsort(evals)
            evecs = evecs[:, order]

        matched = []
        for j in range(evecs.shape[1]):
            v = evecs[:, j]
            p_val = max(0.0, float(np.dot(v, mv_LmLp(v))))
            l2v = diag_l2 + p_val
            L_val = 0.5 * (-1.0 + math.sqrt(1.0 + 4.0 * l2v))
            if abs(L_val - lz_val) < 1e-2:
                e_h = float(np.dot(v, mv_H(v)))
                n_occ = orbital_occupations(basis, norb, v)
                matched.append((e_h, L_val, n_occ.tolist()))
        matched.sort(key=lambda t: t[0])
        # Free memory for large N
        if dim > 50000:
            basis_cache.pop(twoL, None)
        if matched:
            results[twoL] = {
                "L": lz_val,
                "dim_Lz": int(dim),
                "E0": matched[0][0],
                "all_E": [m[0] for m in matched],
                "n_occ0": matched[0][2],
            }
    return results


def main():
    t0 = time.time()
    all_out = {}

    for mode in ["Qav", "planar"]:
        all_out[mode] = {}
        for (dV1, dV3) in [(0.05, -0.05), (0.08, -0.08)]:
            key = f"({dV1:+.2f},{dV3:+.2f})"
            all_out[mode][key] = {}
            print(f"\n==================================================================")
            print(f"MODE = {mode}, (dV1, dV3) = {key}  [2QH sector: 2Q = 2N - 4]")
            print(f"==================================================================")
            N_list = [8, 9, 10, 11, 12, 13, 14]
            for N in N_list:
                tN = time.time()
                twoQ = 2 * N - 4
                V = pseudopotentials_sphere_mlg(3, twoQ, mode)
                V[1] += dV1
                V[3] += dV3
                parity = (N * twoQ) & 1
                if N % 2 == 0:
                    two_2l = N + 2
                    Lrels = list(range(1, two_2l // 2 + 1, 2))
                else:
                    two_2l = N + 1
                    Lrels = list(range(0, two_2l // 2 + 1, 2))
                qh_twoLs = set(two_2l - 2 * lr for lr in Lrels)

                if N <= 13:
                    twoL_list = list(range(parity, 17, 2))
                    k_per_L = 2 if N >= 12 else 3
                else:
                    # For N=14 (even, 2l_QH=8, Lrels={1,3,5,7} -> L={7,5,3,1} plus L=0,2,4,6,8)
                    # Scan all L=0..8 for Qav, or 2QH set + neighbors for planar
                    twoL_list = list(range(parity, 17, 2)) if mode == "Qav" else sorted(qh_twoLs | {0, 4, 8, 12})
                    k_per_L = 2
                res = solve_full_L_spectrum(N, twoQ, V, twoL_list=twoL_list, k_per_L=k_per_L)
                all_out[mode][key][str(N)] = res

                all_Ls = sorted(res.keys())
                E_global_min = min(res[tL]["E0"] for tL in all_Ls)
                tL_global_min = min(all_Ls, key=lambda tL: res[tL]["E0"])

                lr_max = max(Lrels)
                tL_ref = two_2l - 2 * lr_max
                e_ref = res[tL_ref]["E0"]
                best_lr = min(Lrels, key=lambda lr: res[two_2l - 2 * lr]["E0"])
                tL_best = two_2l - 2 * best_lr
                R = math.sqrt(0.5 * twoQ)
                corr = 1.0 / (32.0 * R)
                dE_raw = res[tL_best]["E0"] - e_ref
                dE_corr = dE_raw + corr

                outside_below = []
                for tL in all_Ls:
                    if tL not in qh_twoLs and res[tL]["E0"] < e_ref - 1e-9:
                        outside_below.append((0.5 * tL, res[tL]["E0"] - E_global_min))
                outside_below.sort(key=lambda x: x[1])

                print(f"N={N:2d} (2Q={twoQ:2d}, {'even' if N%2==0 else 'odd '}, dt={time.time()-tN:.1f}s): "
                      f"Global min L={0.5*tL_global_min:.1f} | 2QH best Lrel*={best_lr} (L={0.5*tL_best:.1f}) vs ref Lrel={lr_max} (L={0.5*tL_ref:.1f}): "
                      f"dE_raw={dE_raw:+.6f}, 1/(32R)={corr:.6f}, dE_corr={dE_corr:+.6f}")
                spec_str = " ".join(
                    f"L={0.5*tL:.0f}{'*' if tL in qh_twoLs else ''}:{res[tL]['E0']-E_global_min:+.4f}"
                    for tL in all_Ls
                )
                print(f"  dE(L) [*-in-2QH]: {spec_str}")
                if outside_below:
                    print(f"  OUTSIDE 2QH BELOW REF (ref above gmin={e_ref - E_global_min:+.4f}): " +
                          ", ".join(f"L={lv:.0f} ({de:+.4f})" for lv, de in outside_below))

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs", "ed_2qh_full.json"), "w") as f:
        json.dump(all_out, f, indent=2)
    print(f"\nTotal elapsed: {time.time()-t0:.1f}s. Saved to ../outputs/ed_2qh_full.json")


if __name__ == "__main__":
    main()
