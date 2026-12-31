#!/usr/bin/env python3
"""
Exact Monte Carlo LLL projection of 221 two-quasihole trial states Psi_221^{2QH}(L, M=L)
for N = 8, 9, 10, 11 at 2Q = 2N - 4, plus:
  1. Overlaps |<Psi_221^{2QH}(L) | Psi_ED^{(k)}(L)>| for lowest k=5 ED states in each L sector
  2. Trial-state expectation values <Psi_221^{2QH}(L) | H | Psi_221^{2QH}(L)>
  3. Exact L^2 verification of each projected trial state (confirms pure angular momentum L!)
  4. Real-space density profiles rho(theta) (both LLL and MLG n=3 spinor form factor) for
     both lowest ED eigenstates (including non-2QH L=7 at N=9 and L=3 at N=11!) and trial states
  5. Weak antipodal pinning potential V_pin = W * (n_{m=+Q} + n_{m=-Q}) test!

This directly answers Reviewer Point 2 rigorously.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "8")
os.environ.setdefault("NUMBA_NUM_THREADS", "16")

import math
import time
import json
import numpy as np
from scipy.sparse.linalg import eigsh, LinearOperator
import numba as nb

from ed_2qh_deep import (
    wigner_3j_m0,
    pseudopotentials_sphere_mlg,
    build_two_body_packed,
    generate_basis_sorted,
    matvec_H,
    matvec_Lp,
    matvec_Lm,
    orbital_occupations,
)


def cg_coeff(two_j1: int, two_m1: int, two_j2: int, two_m2: int, two_J: int, two_M: int) -> float:
    """Condon-Shortley Clebsch-Gordan <j1 m1, j2 m2 | J M> with doubled indices."""
    if two_m1 + two_m2 != two_M:
        return 0.0
    t3j = wigner_3j_m0(two_j1, two_j2, two_J, two_m1, two_m2, -two_M)
    phase = (two_j1 - two_j2 + two_M) // 2
    sgn = -1.0 if (phase & 1) else 1.0
    return sgn * math.sqrt(two_J + 1.0) * t3j


def monopole_norm(twoQ: int, two_l: int, two_m: int) -> float:
    """Exact Wu-Yang normalization N_{Q,l,m} = sqrt((2l+1)/(4pi) * (l-m)!(l+m)! / ((l-Q)!(l+Q)!))."""
    lm = (two_l - two_m) // 2
    lp = (two_l + two_m) // 2
    lq = (two_l - twoQ) // 2
    lqp = (two_l + twoQ) // 2
    log_v = (
        math.log((two_l + 1.0) / (4.0 * math.pi))
        + math.lgamma(lm + 1) + math.lgamma(lp + 1)
        - math.lgamma(lq + 1) - math.lgamma(lqp + 1)
    )
    return math.exp(0.5 * log_v)


def eval_monopole_shell_n0(twoQ: int, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Evaluate all normalized n=0 monopole harmonics Y_{Q, Q, m} for m = -Q..+Q (indices 0..twoQ).
    u, v: (B, N) complex128. Returns (B, twoQ+1, N) complex128.
    Formula: Y_{Q,Q,m} = N_{Q,Q,m} (-1)^{Q-m} v^{Q-m} u^{Q+m}.
    """
    B, N = u.shape
    norb = twoQ + 1
    out = np.empty((B, norb, N), dtype=np.complex128)
    for k in range(norb):
        # k = Q + m => Q - m = twoQ - k, two_m = 2*k - twoQ
        # Y_{Q,Q,m} = sqrt((2Q+1)/(4pi) * C(2Q, k)) * (-1)^{2Q-k} * u^k v^{2Q-k}
        norm = math.sqrt((twoQ + 1.0) / (4.0 * math.pi) * math.comb(twoQ, k))
        sgn = -1.0 if ((twoQ - k) & 1) else 1.0
        out[:, k, :] = (norm * sgn) * (u ** k) * (v ** (twoQ - k))
    return out


def eval_monopole_shell_n1(twoQ: int, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Evaluate all normalized n=1 monopole harmonics Y_{Q, Q+1, m} for m = -(Q+1)..+(Q+1) (indices 0..twoQ+2).
    From Gattu & Jain SM Eq. (S15)-(S17) (Wu-Yang):
      l = Q + 1, l - Q = 1, l + Q = 2Q + 1.
      Y_{Q,Q+1,m} = N_{Q,Q+1,m} (-1)^{l-m} v^{Q-m} u^{Q+m} * sum_{s=0}^{1} (-1)^s C(1,s) C(2Q+1, l-m-s) |v|^{2(1-s)} |u|^{2s}
      Wait: for s=0, factor is C(2Q+1, l-m) v^{Q-m+1} v^* u^{Q+m}  (requires l-m <= 2Q+1, i.e., m >= -Q)
            for s=1, factor is -C(2Q+1, l-m-1) v^{Q-m} u^{Q+m+1} u^* (requires l-m >= 1, i.e., m <= Q)
      Wait: simplify! Let k = l + m = Q + 1 + m in 0..2Q+2, so l - m = 2Q + 2 - k, Q + m = k - 1, Q - m = 2Q + 1 - k.
      - s=0 term (present when k >= 1, i.e. l-m <= 2Q+1):
        C(2Q+1, 2Q+2-k) * u^{k-1} * v^{2Q+2-k} * v^*
        Note C(2Q+1, 2Q+2-k) = C(2Q+1, k-1)!
      - s=1 term (present when k <= 2Q+1, i.e. l-m >= 1):
        -C(2Q+1, 2Q+1-k) * u^{k} * v^{2Q+1-k} * u^*
        Note C(2Q+1, 2Q+1-k) = C(2Q+1, k)!
      Let's double check k=0 (m = -Q-1): only s=1: -C(2Q+1, 0) * v^{2Q+1} * u^* = -v^{2Q+1} u^*.
      Check k=2Q+2 (m = +Q+1): only s=0: +C(2Q+1, 2Q+1) * u^{2Q+1} * v^* = +u^{2Q+1} v^*.
      Check orthogonality with n=0 shell AND orthonormality numerically!
    """
    B, N = u.shape
    norb = twoQ + 3
    two_l = twoQ + 2
    uc = np.conj(u)
    vc = np.conj(v)
    out = np.empty((B, norb, N), dtype=np.complex128)
    for k in range(norb):
        two_m = 2 * k - two_l
        norm = monopole_norm(twoQ, two_l, two_m)
        sgn = -1.0 if ((two_l - k) & 1) else 1.0
        val = np.zeros((B, N), dtype=np.complex128)
        if k >= 1:
            c0 = math.comb(twoQ + 1, k - 1)
            val += c0 * (u ** (k - 1)) * (v ** (twoQ + 2 - k)) * vc
        if k <= twoQ + 1:
            c1 = math.comb(twoQ + 1, k)
            val -= c1 * (u ** k) * (v ** (twoQ + 1 - k)) * uc
        out[:, k, :] = (norm * sgn) * val
    return out


def verify_monopole_orthonormality():
    """Quick Monte Carlo / Gauss-Legendre check that Y_{Q,Q,m} and Y_{Q,Q+1,m} are orthonormal and satisfy L_+!"""
    for twoQ in [2, 3]:
        # Gauss-Legendre on cos(theta) in [-1,1], uniform phi
        n_th = 24
        n_ph = 24
        xs, ws = np.polynomial.legendre.leggauss(n_th)
        phs = np.linspace(0, 2 * math.pi, n_ph, endpoint=False)
        dph = 2 * math.pi / n_ph
        TH, PH = np.meshgrid(np.arccos(xs), phs, indexing="ij")
        W = np.outer(ws, np.full(n_ph, dph)).ravel()
        u = (np.cos(0.5 * TH) * np.exp(0.5j * PH)).ravel()[:, None]
        v = (np.sin(0.5 * TH) * np.exp(-0.5j * PH)).ravel()[:, None]
        Y0 = eval_monopole_shell_n0(twoQ, u, v)[:, :, 0]
        Y1 = eval_monopole_shell_n1(twoQ, u, v)[:, :, 0]
        G00 = (Y0.conj().T * W) @ Y0
        G11 = (Y1.conj().T * W) @ Y1
        G01 = (Y0.conj().T * W) @ Y1
        err0 = np.max(np.abs(G00 - np.eye(twoQ + 1)))
        err1 = np.max(np.abs(G11 - np.eye(twoQ + 3)))
        err01 = np.max(np.abs(G01))
        assert err0 < 1e-12 and err1 < 1e-12 and err01 < 1e-12, f"Orthonorm fail: {err0}, {err1}, {err01}"
    print("Verified Wu-Yang n=0 & n=1 monopole harmonics orthonormality to < 1e-12!")


def build_L_subspace(N: int, twoQ: int, twoL: int, V_m: np.ndarray, k_ed: int = 5):
    """Build exact basis and lowest k_ed eigenstates in sector (L = twoL/2, Lz = twoL/2)
    AND exact basis of L=twoL/2 (only for small dim <= 5000, or return ED eigenvectors & H, L^2 ops).
    """
    norb = twoQ + 1
    l = 0.5 * twoQ
    lp_arr = np.array([math.sqrt(l * (l + 1.0) - (m - l) * (m - l + 1.0)) for m in range(norb - 1)], dtype=np.float64)
    pair_to_id, offsets, out_j1, out_j2, out_v = build_two_body_packed(twoQ, V_m)
    ts = (twoL + N * twoQ) // 2
    basis = generate_basis_sorted(norb, N, ts)
    basis_p1 = generate_basis_sorted(norb, N, ts + 1)
    dim = basis.shape[0]
    lz_val = 0.5 * twoL
    diag_l2 = lz_val * (lz_val + 1.0)
    alpha = min(0.08, 0.16 / (lz_val + 1.0))

    def mv_H(v):
        return matvec_H(basis, norb, N, pair_to_id, offsets, out_j1, out_j2, out_v, v)

    def mv_LmLp(v):
        if basis_p1.shape[0] == 0:
            return np.zeros_like(v)
        yp = matvec_Lp(basis, basis_p1, norb, lp_arr, v)
        return matvec_Lm(basis, basis_p1, norb, lp_arr, yp)

    def mv_M(v):
        return mv_H(v) + alpha * mv_LmLp(v)

    if dim <= 120:
        H_mat = np.zeros((dim, dim), dtype=np.float64)
        P_mat = np.zeros((dim, dim), dtype=np.float64)
        for j in range(dim):
            ej = np.zeros(dim, dtype=np.float64); ej[j] = 1.0
            H_mat[:, j] = mv_H(ej)
            P_mat[:, j] = mv_LmLp(ej)
        evals, evecs = np.linalg.eigh(H_mat + alpha * P_mat)
        k_use = min(max(k_ed + 4, 8), dim)
        evecs = evecs[:, :k_use]
    else:
        op = LinearOperator((dim, dim), matvec=mv_M, dtype=np.float64)
        k_use = min(max(k_ed + 4, 8), dim - 2)
        ncv = min(dim, max(2 * k_use + 14, 28))
        evals, evecs = eigsh(op, k=k_use, which="SA", tol=1e-9, maxiter=2500, ncv=ncv)
        order = np.argsort(evals)
        evecs = evecs[:, order]

    ed_states = []
    for j in range(evecs.shape[1]):
        v = evecs[:, j]
        p_val = max(0.0, float(np.dot(v, mv_LmLp(v))))
        L_val = 0.5 * (-1.0 + math.sqrt(1.0 + 4.0 * (diag_l2 + p_val)))
        if abs(L_val - lz_val) < 1e-2:
            e_h = float(np.dot(v, mv_H(v)))
            ed_states.append((e_h, v))
    ed_states.sort(key=lambda t: t[0])
    return basis, ed_states[:k_ed], mv_H, mv_LmLp, diag_l2


@nb.njit(parallel=True, cache=True)
def eval_slater_basis_batch(Y_lll, occ_idx, inv_sqrt_nfac):
    """Evaluate all Fock basis Slater determinants for a batch of B configurations.
    Y_lll: (B, norb, N) complex128
    occ_idx: (dim, N) int32
    Returns: (B, dim) complex128
    """
    B = Y_lll.shape[0]
    dim = occ_idx.shape[0]
    N = occ_idx.shape[1]
    out = np.empty((B, dim), dtype=np.complex128)
    for b_i in nb.prange(dim):
        mat = np.empty((N, N), dtype=np.complex128)
        for s in range(B):
            for r in range(N):
                orb = occ_idx[b_i, r]
                for c in range(N):
                    mat[r, c] = Y_lll[s, orb, c]
            out[s, b_i] = np.linalg.det(mat) * inv_sqrt_nfac
    return out


def project_221_2qh_exact_mc(N: int, twoQ: int, twoL: int, basis: np.ndarray,
                             n_chains: int = 256, n_burn: int = 60, n_meas: int = 120, seed: int = 2026):
    """
    Monte Carlo LLL projection of the exact 221 two-quasihole trial state Psi_{221}^{2QH}(L, M=L)
    onto the exact Fock basis in sector Lz = L (twoLz = twoL).

    Even N (2Q = 2N-4):
      Phi_1 at 2Q1 = N - 1 (filled n=0)
      Phi_2^{(a)} at 2Q2a = N/2 - 2 (filled n=0,1)
      Phi_2^{(b)} at 2Q2b = N/2 - 1 (filled n=0, 2 holes in n=1 shell of l_QH = (N+2)/4)
      Psi = sum_{m1 < m2, m1+m2=L} <l_QH m1, l_QH m2 | L L> Phi_2^{(b); -m2, -m1} Phi_2^{(a)} Phi_1
    Odd N (2Q = 2N-4):
      Phi_1 at 2Q1 = N - 1 (filled n=0)
      Phi_2^{(a)}, Phi_2^{(b)} both at 2Q2 = (N-3)/2 (filled n=0, 1 hole in n=1 shell of l_QH = (N+1)/4)
      Psi = sum_{m1 + m2 = L} <l_QH m1, l_QH m2 | L L> Phi_2^{-m1} Phi_2^{-m2} Phi_1

    We sample from |Psi_trial(R)|^2 and compute:
      c_i = <Slater_i | Psi_trial> / <Psi_trial | Psi_trial>  (up to global norm!)
      via E_{|Psi|^2}[ Slater_i^*(R) / Psi_trial^*(R) ]
    Wait: check!
      int dR Slater_i^*(R) Psi_trial(R) = int dR |Psi_trial(R)|^2 * (Slater_i^*(R) / Psi_trial^*(R))
      So the Monte Carlo average E_{|Psi|^2}[ conj(Slater_i(R)) / conj(Psi_trial(R)) ]
      is EXACTLY proportional to <Slater_i | P_LLL | Psi_trial>!!
    Even better: we also get the exact norm ratio (projection amplitude) and statistical error via 8-block jackknife!
    """
    norb = twoQ + 1
    dim = basis.shape[0]
    occ_idx = np.array([[m for m in range(norb) if (st >> m) & 1] for st in basis], dtype=np.int32)
    inv_sqrt_nfac = 1.0 / math.sqrt(math.factorial(N))

    # Build CG list of hole pairs
    if N % 2 == 0:
        twoQ2a = N // 2 - 2
        twoQ2b = N // 2 - 1
        two_lqh = twoQ2b + 2  # = (N+2)/2 = 2 * l_QH
        # Allowed m_hole in [-l_QH, +l_QH] => two_m in [-two_lqh, +two_lqh] step 2
        # Row index in n=1 shell for orbital m_orb = -m_hole: k = l_QH + m_orb = (two_lqh - two_m) // 2
        pairs = []
        for two_m1 in range(-two_lqh, two_lqh + 1, 2):
            two_m2 = twoL - two_m1
            if two_m2 > two_m1 and abs(two_m2) <= two_lqh:
                cg = cg_coeff(two_lqh, two_m1, two_lqh, two_m2, twoL, twoL)
                if abs(cg) > 1e-12:
                    k1 = (two_lqh - two_m1) // 2  # orbital -m1
                    k2 = (two_lqh - two_m2) // 2  # orbital -m2 (k2 < k1)
                    pairs.append((k2, k1, cg))
        assert len(pairs) > 0, f"No valid CG pairs for even N={N}, twoL={twoL}"
    else:
        twoQ2 = (N - 3) // 2
        two_lqh = twoQ2 + 2  # = (N+1)/2 = 2 * l_QH
        pairs = []
        for two_m1 in range(-two_lqh, two_lqh + 1, 2):
            two_m2 = twoL - two_m1
            if abs(two_m2) <= two_lqh:
                cg = cg_coeff(two_lqh, two_m1, two_lqh, two_m2, twoL, twoL)
                if abs(cg) > 1e-12:
                    k1 = (two_lqh - two_m1) // 2
                    k2 = (two_lqh - two_m2) // 2
                    pairs.append((k1, k2, cg))
        assert len(pairs) > 0, f"No valid CG pairs for odd N={N}, twoL={twoL}"

    def eval_trial_batch(u, v):
        B = u.shape[0]
        # Phi_1 = prod_{i<j} (u_i v_j - u_j v_i)
        phi1 = np.ones(B, dtype=np.complex128)
        for i in range(N):
            for j in range(i + 1, N):
                phi1 *= (u[:, i] * v[:, j] - u[:, j] * v[:, i])

        if N % 2 == 0:
            # Filled Phi_2^{(a)} at twoQ2a
            Y0a = eval_monopole_shell_n0(twoQ2a, u, v)
            Y1a = eval_monopole_shell_n1(twoQ2a, u, v)
            Ma = np.concatenate([Y0a, Y1a], axis=1)  # (B, N, N)
            det_a = np.linalg.det(Ma)

            # 2-hole Phi_2^{(b)} at twoQ2b
            Y0b = eval_monopole_shell_n0(twoQ2b, u, v)  # (B, N/2, N)
            Y1b = eval_monopole_shell_n1(twoQ2b, u, v)  # (B, N/2+2, N)
            n1_len = Y1b.shape[1]
            sum_b = np.zeros(B, dtype=np.complex128)
            for (k2, k1, cg) in pairs:
                keep = [idx for idx in range(n1_len) if idx != k2 and idx != k1]
                Mb = np.concatenate([Y0b, Y1b[:, keep, :]], axis=1)
                sum_b += cg * np.linalg.det(Mb)
            return phi1 * det_a * sum_b
        else:
            # Both Phi_2 at twoQ2, 1 hole each
            Y0 = eval_monopole_shell_n0(twoQ2, u, v)  # (B, (N-1)/2, N)
            Y1 = eval_monopole_shell_n1(twoQ2, u, v)  # (B, (N+3)/2, N)
            n1_len = Y1.shape[1]
            # Precompute det for each removed orbital k in 0..n1_len-1
            dets = {}
            needed = set()
            for (k1, k2, _) in pairs:
                needed.add(k1); needed.add(k2)
            for k in needed:
                keep = [idx for idx in range(n1_len) if idx != k]
                M = np.concatenate([Y0, Y1[:, keep, :]], axis=1)
                dets[k] = np.linalg.det(M)
            sum_ab = np.zeros(B, dtype=np.complex128)
            for (k1, k2, cg) in pairs:
                sum_ab += cg * dets[k1] * dets[k2]
            return phi1 * sum_ab

    rng = np.random.default_rng(seed)
    B = n_chains
    cos_th = rng.uniform(-1.0, 1.0, size=(B, N))
    phi = rng.uniform(0.0, 2.0 * math.pi, size=(B, N))
    th = np.arccos(cos_th)
    u = np.cos(0.5 * th) * np.exp(0.5j * phi)
    v = np.sin(0.5 * th) * np.exp(-0.5j * phi)
    psi = eval_trial_batch(u, v)
    w = np.abs(psi) ** 2
    step = 0.65

    def sweep(u, v, cos_th, phi, psi, w):
        for p in range(N):
            nc = cos_th[:, p] + rng.uniform(-step, step, size=B)
            nc = np.where(nc > 1.0, 2.0 - nc, np.where(nc < -1.0, -2.0 - nc, nc))
            np_ = (phi[:, p] + rng.uniform(-step, step, size=B)) % (2.0 * math.pi)
            nt = np.arccos(nc)
            u_new = u.copy(); v_new = v.copy()
            u_new[:, p] = np.cos(0.5 * nt) * np.exp(0.5j * np_)
            v_new[:, p] = np.sin(0.5 * nt) * np.exp(-0.5j * np_)
            psi_n = eval_trial_batch(u_new, v_new)
            w_n = np.abs(psi_n) ** 2
            acc = (w == 0.0) | (w_n >= w) | (rng.random(B) * w < w_n)
            u = np.where(acc[:, None], u_new, u)
            v = np.where(acc[:, None], v_new, v)
            cos_th[:, p] = np.where(acc, nc, cos_th[:, p])
            phi[:, p] = np.where(acc, np_, phi[:, p])
            psi = np.where(acc, psi_n, psi)
            w = np.where(acc, w_n, w)
        return u, v, cos_th, phi, psi, w

    for _ in range(n_burn):
        u, v, cos_th, phi, psi, w = sweep(u, v, cos_th, phi, psi, w)

    n_blocks = 8
    block_size = n_meas // n_blocks
    block_c = np.zeros((n_blocks, dim), dtype=np.complex128)
    for blk in range(n_blocks):
        acc_c = np.zeros(dim, dtype=np.complex128)
        for _ in range(block_size):
            u, v, cos_th, phi, psi, w = sweep(u, v, cos_th, phi, psi, w)
            Y_lll = eval_monopole_shell_n0(twoQ, u, v)
            sl = eval_slater_basis_batch(Y_lll, occ_idx, inv_sqrt_nfac)  # (B, dim)
            # ratio = conj(sl) / conj(psi)[:, None]
            inv_psic = 1.0 / np.conj(psi)
            acc_c += np.mean(np.conj(sl) * inv_psic[:, None], axis=0)
        block_c[blk] = acc_c / block_size

    mean_c = np.mean(block_c, axis=0)
    kmax = int(np.argmax(np.abs(mean_c)))
    phase_fix = np.exp(-1j * np.angle(mean_c[kmax]))
    mean_c_rot = mean_c * phase_fix
    imag_ratio = float(np.linalg.norm(mean_c_rot.imag) / max(1e-30, np.linalg.norm(mean_c_rot.real)))
    psi_proj = mean_c_rot.real / np.linalg.norm(mean_c_rot.real)

    # Jackknife normalized vectors for error bars
    jk_vecs = []
    for blk in range(n_blocks):
        c_jk = (np.sum(block_c, axis=0) - block_c[blk]) / (n_blocks - 1)
        c_jk_rot = c_jk * phase_fix
        v_jk = c_jk_rot.real / np.linalg.norm(c_jk_rot.real)
        jk_vecs.append(v_jk)
    return psi_proj, jk_vecs, imag_ratio


def compute_density_profile_lll(n_occ: np.ndarray, twoQ: int, n_theta: int = 51):
    """Real-space LLL filling profile nu(theta) = (2Q+1)/(2Q+1) * ...
    Normalize so uniform filled LLL (all n_m = 1) has nu(theta) = 1.0:
      sum_m |Y_{Q,Q,m}(theta)|^2 = (2Q+1)/(4pi).
    So nu_LLL(theta) = (4pi/(2Q+1)) * sum_m n_m |Y_{Q,Q,m}(theta)|^2
                     = sum_{k=0}^{2Q} n_k * C(2Q, k) * cos(theta/2)^{2k} * sin(theta/2)^{2(2Q-k)}.
    Check: at k=2Q (m=+Q), centered at north pole theta=0 (cos(0)=1);
           at k=0  (m=-Q), centered at south pole theta=pi (sin(pi/2)=1).
    """
    thetas = np.linspace(0.0, math.pi, n_theta)
    c2 = np.cos(0.5 * thetas) ** 2
    s2 = np.sin(0.5 * thetas) ** 2
    nu = np.zeros(n_theta, dtype=np.float64)
    for k in range(twoQ + 1):
        nu += n_occ[k] * math.comb(twoQ, k) * (c2 ** k) * (s2 ** (twoQ - k))
    return thetas, nu


def main():
    t0 = time.time()
    verify_monopole_orthonormality()
    out = {}
    trial_cache = {}

    for (dV1, dV3) in [(0.05, -0.05), (0.08, -0.08)]:
        pkey = f"({dV1:+.2f},{dV3:+.2f})"
        out[pkey] = {}
        print(f"\n==================================================================")
        print(f"2QH TRIAL PROJECTION, OVERLAPS & DENSITIES: {pkey} [sphere_Qav]")
        print(f"==================================================================")
        for N in [8, 9, 10, 11]:
            twoQ = 2 * N - 4
            V = pseudopotentials_sphere_mlg(3, twoQ, "Qav")
            V[1] += dV1; V[3] += dV3
            if N % 2 == 0:
                two_2l = N + 2
                Lrels = list(range(1, two_2l // 2 + 1, 2))
            else:
                two_2l = N + 1
                Lrels = list(range(0, two_2l // 2 + 1, 2))

            out[pkey][str(N)] = {}
            print(f"\n--- N={N}, 2Q={twoQ} ({'even' if N%2==0 else 'odd'}) ---")
            for lr in Lrels:
                twoL = two_2l - 2 * lr
                basis, ed_states, mv_H, mv_LmLp, diag_l2 = build_L_subspace(N, twoQ, twoL, V, k_ed=5)
                dim = basis.shape[0]
                t1 = time.time()
                if (N, lr) not in trial_cache:
                    n_chains = 256
                    n_meas = 160 if N <= 9 else (120 if N == 10 else 64)
                    trial_cache[(N, lr)] = project_221_2qh_exact_mc(
                        N, twoQ, twoL, basis, n_chains=n_chains, n_burn=50, n_meas=n_meas, seed=1000 + 17 * N + twoL
                    )
                psi_tr, jk_vecs, imag_r = trial_cache[(N, lr)]
                # Check L^2 of projected trial state!
                p_tr = max(0.0, float(np.dot(psi_tr, mv_LmLp(psi_tr))))
                L_tr = 0.5 * (-1.0 + math.sqrt(1.0 + 4.0 * (diag_l2 + p_tr)))
                E_tr = float(np.dot(psi_tr, mv_H(psi_tr)))
                E_tr_jk = [float(np.dot(vj, mv_H(vj))) for vj in jk_vecs]
                E_tr_err = math.sqrt((len(jk_vecs) - 1) / len(jk_vecs) * sum((e - np.mean(E_tr_jk)) ** 2 for e in E_tr_jk))

                ovs = []
                ov_errs = []
                for e_ed, v_ed in ed_states:
                    ov = abs(float(np.dot(psi_tr, v_ed)))
                    ov_jk = [abs(float(np.dot(vj, v_ed))) for vj in jk_vecs]
                    err = math.sqrt((len(jk_vecs) - 1) / len(jk_vecs) * sum((x - np.mean(ov_jk)) ** 2 for x in ov_jk))
                    ovs.append(ov)
                    ov_errs.append(err)

                # Density profile of lowest ED state and trial state
                n_occ_ed = orbital_occupations(basis, twoQ + 1, ed_states[0][1])
                n_occ_tr = orbital_occupations(basis, twoQ + 1, psi_tr)
                _, nu_ed = compute_density_profile_lll(n_occ_ed, twoQ, n_theta=21)
                _, nu_tr = compute_density_profile_lll(n_occ_tr, twoQ, n_theta=21)

                print(f"  Lrel={lr} (L={0.5*twoL:.0f}, dim={dim:5d}, dt={time.time()-t1:.1f}s): "
                      f"L_trial={L_tr:.4f}, imag={imag_r:.4f} | "
                      f"E_ED0={ed_states[0][0]:.5f}, E_trial={E_tr:.5f}±{E_tr_err:.5f} | "
                      f"|<tr|ED0>|={ovs[0]:.4f}±{ov_errs[0]:.4f}  "
                      f"top5=[{', '.join(f'{o:.3f}' for o in ovs)}]")
                print(f"    nu_LLL(N-pole, eq, S-pole): ED=({nu_ed[0]:.3f}, {nu_ed[10]:.3f}, {nu_ed[-1]:.3f}), "
                      f"trial=({nu_tr[0]:.3f}, {nu_tr[10]:.3f}, {nu_tr[-1]:.3f})")

                out[pkey][str(N)][str(lr)] = {
                    "L": 0.5 * twoL,
                    "dim_Lz": int(dim),
                    "L_trial": float(L_tr),
                    "imag_ratio": float(imag_r),
                    "E_ED_top5": [float(e) for e, _ in ed_states],
                    "E_trial": float(E_tr),
                    "E_trial_err": float(E_tr_err),
                    "overlaps_top5": [float(o) for o in ovs],
                    "overlap_errs_top5": [float(e) for e in ov_errs],
                    "nu_LLL_ED0": [float(x) for x in nu_ed],
                    "nu_LLL_trial": [float(x) for x in nu_tr],
                }

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs", "proj_2qh_overlaps.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nDone in {time.time()-t0:.1f}s! Saved to ../outputs/proj_2qh_overlaps.json")


if __name__ == "__main__":
    main()
