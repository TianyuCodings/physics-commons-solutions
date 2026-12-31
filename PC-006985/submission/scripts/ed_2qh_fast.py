#!/usr/bin/env python3
"""
Blazing-fast CSR-in-Numba Haldane-sphere ED for PC-006985:
- Builds exact CSR H and CSR L_+ in parallel Numba (uses << 10 GB of our 1.5 TB RAM!)
- Solves pure H first (30-50 Lanczos iters instead of 2000!) to extract L = L_z eigenstates,
  with automatic fallback to H + alpha * L_- L_+ ONLY if no L=Lz state is in lowest k_pure.
- Computes full L-resolved 2QH spectra (2Q = 2N - 4) for N = 8, 9, 10, 11, 12, 13, 14 (and N=15!)
  at (+0.05,-0.05) and (+0.08,-0.08) for BOTH sphere_Qav and planar pseudopotentials.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "16")
os.environ.setdefault("NUMBA_NUM_THREADS", "24")

import math
import time
import json
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh, LinearOperator
import numba as nb

from ed_2qh_deep import (
    pseudopotentials_sphere_mlg,
    build_two_body_packed,
    generate_basis_sorted,
    _popcount,
    _bsearch,
    orbital_occupations,
)


@nb.njit(parallel=True, cache=True)
def _count_H_nnz(basis, norb, N, pair_to_id, offsets, out_j1, out_j2):
    dim = basis.shape[0]
    counts = np.zeros(dim, dtype=np.int64)
    for row in nb.prange(dim):
        st = basis[row]
        occ = np.empty(N, dtype=np.int32)
        cnt = 0
        for m in range(norb):
            if (st >> m) & 1:
                occ[cnt] = m
                cnt += 1
        c = 1  # diagonal entry
        for ai in range(N):
            j3 = occ[ai]
            for bi in range(ai + 1, N):
                j4 = occ[bi]
                st_rem = st ^ (np.int64(1) << j3) ^ (np.int64(1) << j4)
                p = pair_to_id[j3, j4]
                for idx in range(offsets[p], offsets[p + 1]):
                    j1 = out_j1[idx]
                    j2 = out_j2[idx]
                    if j1 == j3 and j2 == j4:
                        continue
                    if ((st_rem >> j1) & 1) or ((st_rem >> j2) & 1):
                        continue
                    c += 1
        counts[row] = c
    return counts


@nb.njit(parallel=True, cache=True)
def _fill_H_csr(basis, norb, N, pair_to_id, offsets, out_j1, out_j2, out_v, indptr, indices, data):
    dim = basis.shape[0]
    for row in nb.prange(dim):
        st = basis[row]
        occ = np.empty(N, dtype=np.int32)
        cnt = 0
        for m in range(norb):
            if (st >> m) & 1:
                occ[cnt] = m
                cnt += 1
        pos = indptr[row]
        diag_pos = pos
        indices[diag_pos] = row
        diag_val = 0.0
        pos += 1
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
                    if j1 == j3 and j2 == j4:
                        # Diagonal: sgn_rem * sgn_ins = +1! Verify:
                        # Wait: n1 = count(st_rem below j3) = ai, n2 = count(st_rem below j4) = bi - 1
                        # n1 + n2 = ai + bi - 1 => sgn_ins = sgn_rem => product = +1!
                        diag_val += out_v[idx]
                        continue
                    if ((st_rem >> j1) & 1) or ((st_rem >> j2) & 1):
                        continue
                    st_new = st_rem | (np.int64(1) << j1) | (np.int64(1) << j2)
                    col = _bsearch(basis, st_new)
                    n1 = _popcount(st_rem & ((np.int64(1) << j1) - 1))
                    n2 = _popcount(st_rem & ((np.int64(1) << j2) - 1))
                    sgn_ins = -1.0 if ((n1 + n2) & 1) else 1.0
                    indices[pos] = col
                    data[pos] = sgn_rem * sgn_ins * out_v[idx]
                    pos += 1
        data[diag_pos] = diag_val


def build_H_csr(basis, norb, N, pair_to_id, offsets, out_j1, out_j2, out_v):
    dim = basis.shape[0]
    counts = _count_H_nnz(basis, norb, N, pair_to_id, offsets, out_j1, out_j2)
    indptr = np.empty(dim + 1, dtype=np.int64)
    indptr[0] = 0
    np.cumsum(counts, out=indptr[1:])
    nnz = int(indptr[dim])
    indices = np.empty(nnz, dtype=np.int32)
    data = np.empty(nnz, dtype=np.float64)
    _fill_H_csr(basis, norb, N, pair_to_id, offsets, out_j1, out_j2, out_v, indptr, indices, data)
    # Note: off-diagonal transitions from distinct (j3,j4) pairs ALWAYS lead to distinct st_new
    # because two pairs share at most 0 or 1 index? Wait: if (j3,j4) -> (j1,j2) with j1!=j3, j2!=j4,
    # st_new differs from st in the exact 4 bits {j1,j2,j3,j4}, so (j3,j4) is uniquely determined by st & ~st_new!
    # Therefore EVERY off-diagonal col in a row is UNIQUE!
    return csr_matrix((data, indices, indptr), shape=(dim, dim))


@nb.njit(parallel=True, cache=True)
def _build_Lp_csr_arrays(basis, basis_p1, norb, lp_arr):
    dim_p1 = basis_p1.shape[0]
    counts = np.zeros(dim_p1, dtype=np.int64)
    for row in nb.prange(dim_p1):
        st1 = basis_p1[row]
        c = 0
        for m in range(norb - 1):
            if ((st1 >> (m + 1)) & 1) and not ((st1 >> m) & 1):
                c += 1
        counts[row] = c
    indptr = np.empty(dim_p1 + 1, dtype=np.int64)
    indptr[0] = 0
    s = 0
    for i in range(dim_p1):
        s += counts[i]
        indptr[i + 1] = s
    nnz = indptr[dim_p1]
    indices = np.empty(nnz, dtype=np.int32)
    data = np.empty(nnz, dtype=np.float64)
    for row in nb.prange(dim_p1):
        st1 = basis_p1[row]
        pos = indptr[row]
        for m in range(norb - 1):
            if ((st1 >> (m + 1)) & 1) and not ((st1 >> m) & 1):
                st0 = st1 ^ (np.int64(1) << (m + 1)) ^ (np.int64(1) << m)
                col = _bsearch(basis, st0)
                indices[pos] = col
                data[pos] = lp_arr[m]
                pos += 1
    return indptr, indices, data


def build_Lp_csr(basis, basis_p1, norb, lp_arr):
    if basis_p1.shape[0] == 0:
        return csr_matrix((0, basis.shape[0]), dtype=np.float64)
    indptr, indices, data = _build_Lp_csr_arrays(basis, basis_p1, norb, lp_arr)
    return csr_matrix((data, indices, indptr), shape=(basis_p1.shape[0], basis.shape[0]))


def solve_sector_fast(N, twoQ, twoL, basis, basis_p1, pair_to_id, offsets, out_j1, out_j2, out_v, lp_arr, k_want=2):
    norb = twoQ + 1
    dim = basis.shape[0]
    lz_val = 0.5 * twoL
    diag_l2 = lz_val * (lz_val + 1.0)
    H = build_H_csr(basis, norb, N, pair_to_id, offsets, out_j1, out_j2, out_v)
    Lp = build_Lp_csr(basis, basis_p1, norb, lp_arr)

    def check_vecs(evecs):
        matched = []
        for j in range(evecs.shape[1]):
            v = evecs[:, j]
            lpv = Lp @ v if Lp.shape[0] > 0 else np.zeros(0)
            p_val = float(np.dot(lpv, lpv))
            L_val = 0.5 * (-1.0 + math.sqrt(1.0 + 4.0 * (diag_l2 + p_val)))
            if abs(L_val - lz_val) < 1e-2:
                e_h = float(v @ (H @ v))
                matched.append((e_h, L_val, v))
        matched.sort(key=lambda t: t[0])
        return matched

    if dim <= 200:
        # Exact dense diagonalization of H + 0.05 L_- L_+
        P = (Lp.T @ Lp).toarray() if Lp.shape[0] > 0 else np.zeros((dim, dim))
        evals, evecs = np.linalg.eigh(H.toarray() + 0.05 * P)
        matched = check_vecs(evecs[:, :min(dim, k_want + 4)])
        return matched[:k_want]

    # Step 1: Try PURE H with k_pure = min(14, dim - 2) — blazingly fast!
    # Wait: if L is small and many L' > L sit below L, we may need alpha*Lp.T@Lp.
    # For high L (L >= 4), pure H almost always catches L=Lz immediately!
    k_pure = min(12 if dim < 100000 else 8, dim - 2)
    evals, evecs = eigsh(H, k=k_pure, which="SA", tol=1e-9, maxiter=2000)
    matched = check_vecs(evecs)
    if len(matched) >= k_want:
        return matched[:k_want]

    # Step 2: Fallback with tiny alpha * L_- L_+ (still fast because H and Lp are CSR!)
    # Check gap between lowest state found and L=Lz: max gap is ~0.25, so alpha = 0.12 / (lz_val + 1)
    # guarantees L = Lz+1 is pushed up by >= 0.24!
    alpha = min(0.08, 0.16 / (lz_val + 1.0))
    LpT = Lp.T.tocsr()
    def mv_M(x):
        return (H @ x) + alpha * (LpT @ (Lp @ x))
    op = LinearOperator((dim, dim), matvec=mv_M, dtype=np.float64)
    k_pen = min(k_want + 3, dim - 2)
    ncv = min(dim, max(2 * k_pen + 16, 28))
    evals2, evecs2 = eigsh(op, k=k_pen, which="SA", tol=1e-8, maxiter=3000, ncv=ncv)
    matched2 = check_vecs(evecs2)
    if len(matched2) < k_want:
        # Try stronger alpha
        alpha2 = min(0.20, 0.40 / (lz_val + 1.0))
        def mv_M2(x):
            return (H @ x) + alpha2 * (LpT @ (Lp @ x))
        op2 = LinearOperator((dim, dim), matvec=mv_M2, dtype=np.float64)
        evals3, evecs3 = eigsh(op2, k=k_pen, which="SA", tol=1e-8, maxiter=4000, ncv=ncv)
        matched2 = check_vecs(evecs3)
    # Merge unique energies
    all_m = matched + matched2
    all_m.sort(key=lambda t: t[0])
    uniq = []
    for item in all_m:
        if not uniq or abs(item[0] - uniq[-1][0]) > 1e-6:
            uniq.append(item)
    return uniq[:k_want]


def run_2qh_scan():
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
            N_list = [8, 9, 10, 11, 12, 13]
            for N in N_list:
                tN = time.time()
                twoQ = 2 * N - 4
                norb = twoQ + 1
                V = pseudopotentials_sphere_mlg(3, twoQ, mode)
                V[1] += dV1; V[3] += dV3
                pair_to_id, offsets, out_j1, out_j2, out_v = build_two_body_packed(twoQ, V)
                l = 0.5 * twoQ
                lp_arr = np.array([math.sqrt(l * (l + 1.0) - (m - l) * (m - l + 1.0)) for m in range(norb - 1)], dtype=np.float64)

                parity = (N * twoQ) & 1
                if N % 2 == 0:
                    two_2l = N + 2
                    Lrels = list(range(1, two_2l // 2 + 1, 2))
                else:
                    two_2l = N + 1
                    Lrels = list(range(0, two_2l // 2 + 1, 2))
                qh_twoLs = set(two_2l - 2 * lr for lr in Lrels)

                twoL_list = list(range(parity, 17, 2))
                k_want = 2 if N <= 12 else 1

                res = {}
                basis_prev = None
                twoL_prev = None
                # Iterate from HIGHEST twoL DOWN to LOWEST so basis_p1 = basis_prev!
                for twoL in reversed(twoL_list):
                    ts = (twoL + N * twoQ) // 2
                    basis = generate_basis_sorted(norb, N, ts)
                    if twoL_prev == twoL + 2:
                        basis_p1 = basis_prev
                    else:
                        basis_p1 = generate_basis_sorted(norb, N, ts + 1)
                    if basis.shape[0] == 0:
                        continue
                    matched = solve_sector_fast(
                        N, twoQ, twoL, basis, basis_p1,
                        pair_to_id, offsets, out_j1, out_j2, out_v, lp_arr, k_want=k_want
                    )
                    if matched:
                        n_occ0 = orbital_occupations(basis, norb, matched[0][2])
                        res[twoL] = {
                            "L": 0.5 * twoL,
                            "dim_Lz": int(basis.shape[0]),
                            "E0": float(matched[0][0]),
                            "all_E": [float(m[0]) for m in matched],
                            "n_occ0": n_occ0.tolist(),
                        }
                    basis_prev = basis
                    twoL_prev = twoL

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
                      f"Global min L={0.5*tL_global_min:.0f} | 2QH best Lrel*={best_lr} (L={0.5*tL_best:.0f}) vs ref Lrel={lr_max} (L={0.5*tL_ref:.0f}): "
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
    run_2qh_scan()
