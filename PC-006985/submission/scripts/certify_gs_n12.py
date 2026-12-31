#!/usr/bin/env python3
"""
Independently recompute and certify EVERY ground-state phase-certification number in Table 1:
  - N=8, 2Q=11 (Qav & planar): neutral gap, L0, |<Psi_221|GS>| for all (dV1, dV3)
  - N=12, 2Q=19 (Qav & planar): neutral gap, L0, |<Psi_221|GS>| (projected onto exact ker(L_+)),
    and spherical orbital entanglement spectrum S_vN at (l_A=10, n_A=6) vs projected Psi_221!
  - Competing Pfaffian shift 2Q = 2N - 3 at N=8 (2Q=13) and N=10 (2Q=17) verifying L0 != 0.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("NUMBA_NUM_THREADS", "4")

import math
import time
import json
import numpy as np
from scipy.sparse.linalg import eigsh

from ed_2qh_deep import (
    pseudopotentials_sphere_mlg,
    build_two_body_packed,
    generate_basis_sorted,
)
from ed_2qh_fast import build_H_csr, build_Lp_csr
from proj_2qh_overlaps import (
    eval_monopole_shell_n0,
    eval_monopole_shell_n1,
    eval_slater_basis_batch,
)


def compute_exact_L0_basis(N, twoQ):
    norb = twoQ + 1
    l = 0.5 * twoQ
    lp_arr = np.array([math.sqrt(l * (l + 1.0) - (m - l) * (m - l + 1.0)) for m in range(norb - 1)], dtype=np.float64)
    ts = (N * twoQ) // 2
    basis = generate_basis_sorted(norb, N, ts)
    basis_p1 = generate_basis_sorted(norb, N, ts + 1)
    Lp = build_Lp_csr(basis, basis_p1, norb, lp_arr)
    dim = basis.shape[0]
    d_L0 = dim - basis_p1.shape[0]
    if dim <= 2500:
        _, s, Vt = np.linalg.svd(Lp.toarray(), full_matrices=True)
        rank = int(np.sum(s > 1e-9))
        U_L0 = Vt[rank:, :].T.copy()
    else:
        # Use sparse eigsh on Lp.T @ Lp to find the exact d_L0 zero modes!
        P = (Lp.T @ Lp).tocsr()
        # Shift-invert or smallest eigenvalues of P with sigma=-1e-4? No, P is PSD, smallest algebraic with k = d_L0+4
        # Wait: d_L0 for N=12, 2Q=19 is ~52? Let's check exact d_L0!
        # Actually P is only ~8000x8000 and sparse (nnz ~ 250k) -> eigsh(P, k=d_L0+2, which='SM') or better:
        # Use shift-invert? Even faster: eigsh(P, k=d_L0+4, which='SA', tol=1e-10, maxiter=5000) or dense QR?
        # Wait: dim_Lz=0 for N=12, 2Q=19 is only ~6000! Let's check exact dim first!
        evals, evecs = eigsh(P, k=d_L0 + 4, which="SA", tol=1e-11, maxiter=5000)
        U_L0 = evecs[:, evals < 1e-8].copy()
    assert U_L0.shape[1] == d_L0, f"Expected d_L0={d_L0}, got {U_L0.shape[1]}"
    return basis, Lp, U_L0


def project_psi221_gs(N, twoQ, basis, U_L0, n_chains=128, n_burn=50, n_meas=80, seed=2026):
    norb = twoQ + 1
    twoQ2 = N // 2 - 2
    d_L0 = U_L0.shape[1]
    occ_idx = np.array([[m for m in range(norb) if (st >> m) & 1] for st in basis], dtype=np.int32)
    inv_sqrt_nfac = 1.0 / math.sqrt(math.factorial(N))

    def eval_psi_batch(u, v):
        B = u.shape[0]
        Y0 = eval_monopole_shell_n0(twoQ2, u, v)
        Y1 = eval_monopole_shell_n1(twoQ2, u, v)
        det2 = np.linalg.det(np.concatenate([Y0, Y1], axis=1))
        phi1 = np.ones(B, dtype=np.complex128)
        for i in range(N):
            for j in range(i + 1, N):
                phi1 *= (u[:, i] * v[:, j] - u[:, j] * v[:, i])
        return det2 * det2 * phi1

    rng = np.random.default_rng(seed)
    B = n_chains
    cos_th = rng.uniform(-1.0, 1.0, size=(B, N))
    phi = rng.uniform(0.0, 2.0 * math.pi, size=(B, N))
    th = np.arccos(cos_th)
    u = np.cos(0.5 * th) * np.exp(0.5j * phi)
    v = np.sin(0.5 * th) * np.exp(-0.5j * phi)
    psi = eval_psi_batch(u, v)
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
            psi_n = eval_psi_batch(u_new, v_new)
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
    bs = n_meas // n_blocks
    blk_c = np.zeros((n_blocks, d_L0), dtype=np.complex128)
    for blk in range(n_blocks):
        acc_c = np.zeros(d_L0, dtype=np.complex128)
        for _ in range(bs):
            u, v, cos_th, phi, psi, w = sweep(u, v, cos_th, phi, psi, w)
            Y_lll = eval_monopole_shell_n0(twoQ, u, v)
            sl = eval_slater_basis_batch(Y_lll, occ_idx, inv_sqrt_nfac)
            phi_L0 = sl @ U_L0
            acc_c += np.mean(np.conj(phi_L0) / np.conj(psi)[:, None], axis=0)
        blk_c[blk] = acc_c / bs

    mean_c = np.mean(blk_c, axis=0)
    kmax = int(np.argmax(np.abs(mean_c)))
    phase_fix = np.exp(-1j * np.angle(mean_c[kmax]))
    mc = mean_c * phase_fix
    imag_r = float(np.linalg.norm(mc.imag) / max(1e-30, np.linalg.norm(mc.real)))
    c_L0 = mc.real / np.linalg.norm(mc.real)
    jk_c = []
    for blk in range(n_blocks):
        cj = (np.sum(blk_c, axis=0) - blk_c[blk]) / (n_blocks - 1)
        cj = (cj * phase_fix).real
        jk_c.append(cj / np.linalg.norm(cj))
    return c_L0, jk_c, imag_r


def orbital_entanglement_entropy(basis, norb, vec, l_A):
    """Compute full orbital entanglement entropy S_vN across cut [0..l_A-1] | [l_A..norb-1],
    plus sector (n_A = N//2) entanglement spectrum.
    """
    mask_A = (1 << l_A) - 1
    blocks = {}  # (nA, sumA) -> dict of (stA, stB) -> coeff
    for idx, st in enumerate(basis):
        val = float(vec[idx])
        if abs(val) < 1e-15:
            continue
        stA = int(st) & mask_A
        stB = int(st) >> l_A
        # Note: in bit ordering orbital 0..l_A-1 are ALL below l_A..norb-1, so NO fermionic swap sign!
        nA = stA.bit_count()
        blocks.setdefault(nA, []).append((stA, stB, val))
    all_sv2 = []
    es_by_nA = {}
    for nA, entries in blocks.items():
        sA_list = sorted(set(e[0] for e in entries))
        sB_list = sorted(set(e[1] for e in entries))
        mapA = {s: i for i, s in enumerate(sA_list)}
        mapB = {s: i for i, s in enumerate(sB_list)}
        M = np.zeros((len(sA_list), len(sB_list)), dtype=np.float64)
        for stA, stB, val in entries:
            M[mapA[stA], mapB[stB]] = val
        sv = np.linalg.svd(M, compute_uv=False)
        sv2 = sv * sv
        all_sv2.extend(sv2.tolist())
        es_by_nA[nA] = sorted((-2.0 * math.log(max(x, 1e-30)) for x in sv if x > 1e-12))[:12]
    all_sv2 = np.array(all_sv2)
    all_sv2 = all_sv2[all_sv2 > 1e-30]
    svn = float(-np.sum(all_sv2 * np.log(all_sv2)))
    return svn, es_by_nA


def main():
    t0 = time.time()
    out = {}
    params = [(0.00, 0.00), (0.03, -0.03), (0.04, -0.04), (0.05, -0.05), (0.06, -0.06), (0.08, -0.08), (0.10, -0.10)]

    for (N, twoQ) in [(8, 11), (12, 19)]:
        t1 = time.time()
        norb = twoQ + 1
        basis, Lp, U_L0 = compute_exact_L0_basis(N, twoQ)
        print(f"\n=== N={N}, 2Q={twoQ}: dim(Lz=0)={len(basis)}, dim(L=0)={U_L0.shape[1]} (built in {time.time()-t1:.1f}s) ===")
        nc = 128 if N == 8 else 64
        nm = 96 if N == 8 else 48
        c_L0, jk_c, imag_r = project_psi221_gs(N, twoQ, basis, U_L0, n_chains=nc, n_burn=45, n_meas=nm, seed=777 + N)
        psi221_full = U_L0 @ c_L0
        print(f"  Projected Psi_221 (N={N}): imag_ratio={imag_r:.4f} ({time.time()-t1:.1f}s)")
        out[f"N{N}"] = {"dim_Lz0": int(len(basis)), "dim_L0": int(U_L0.shape[1]), "imag_ratio": imag_r, "runs": {}}

        for mode in ["Qav", "planar"]:
            out[f"N{N}"]["runs"][mode] = {}
            V_base = pseudopotentials_sphere_mlg(3, twoQ, mode)
            print(f"  --- N={N}, 2Q={twoQ} [{mode}] ---")
            for (dV1, dV3) in params:
                V = V_base.copy(); V[1] += dV1; V[3] += dV3
                pair_to_id, offsets, out_j1, out_j2, out_v = build_two_body_packed(twoQ, V)
                H = build_H_csr(basis, norb, N, pair_to_id, offsets, out_j1, out_j2, out_v)
                if len(basis) <= 200:
                    evals, evecs = np.linalg.eigh(H.toarray())
                    evals, evecs = evals[:4], evecs[:, :4]
                else:
                    evals, evecs = eigsh(H, k=4, which="SA", tol=1e-10, maxiter=3000)
                    order = np.argsort(evals)
                    evals, evecs = evals[order], evecs[:, order]
                v0 = evecs[:, 0]
                lpv = Lp @ v0
                L0 = 0.5 * (-1.0 + math.sqrt(1.0 + 4.0 * float(np.dot(lpv, lpv))))
                gap = float(evals[1] - evals[0])
                ov = abs(float(np.dot(psi221_full, v0)))
                ov_jk = [abs(float(np.dot(U_L0 @ cj, v0))) for cj in jk_c]
                ov_err = math.sqrt((len(jk_c) - 1) / len(jk_c) * sum((x - np.mean(ov_jk)) ** 2 for x in ov_jk))
                pkey = f"({dV1:+.2f},{dV3:+.2f})"
                rec = {"L0": float(L0), "E0": float(evals[0]), "gap": gap, "overlap": ov, "overlap_err": ov_err}
                if N == 12 and mode == "Qav" and (dV1, dV3) in [(0.05, -0.05), (0.08, -0.08)]:
                    svn_gs, es_gs = orbital_entanglement_entropy(basis, norb, v0, 10)
                    svn_tr, es_tr = orbital_entanglement_entropy(basis, norb, psi221_full, 10)
                    rec["S_vN_lA10_GS"] = svn_gs
                    rec["S_vN_lA10_221"] = svn_tr
                    rec["OES_nA6_GS_top6"] = es_gs.get(6, [])[:6]
                    rec["OES_nA6_221_top6"] = es_tr.get(6, [])[:6]
                    print(f"    {pkey}: L0={L0:.2f}, gap={gap:.4f}, |<221|GS>|={ov:.4f}±{ov_err:.4f} | "
                          f"S_vN(GS)={svn_gs:.4f} vs S_vN(221)={svn_tr:.4f}")
                else:
                    print(f"    {pkey}: L0={L0:.2f}, gap={gap:.4f}, |<221|GS>|={ov:.4f}±{ov_err:.4f}")
                out[f"N{N}"]["runs"][mode][pkey] = rec

    # Check competing Pfaffian shift 2Q = 2N - 3 at N=8 (2Q=13) and N=10 (2Q=17)
    out["pfaffian_check"] = {}
    for (N, twoQ) in [(8, 13), (10, 17)]:
        norb = twoQ + 1
        l = 0.5 * twoQ
        lp_arr = np.array([math.sqrt(l * (l + 1.0) - (m - l) * (m - l + 1.0)) for m in range(norb - 1)], dtype=np.float64)
        ts = (N * twoQ) // 2
        basis = generate_basis_sorted(norb, N, ts)
        basis_p1 = generate_basis_sorted(norb, N, ts + 1)
        Lp = build_Lp_csr(basis, basis_p1, norb, lp_arr)
        V = pseudopotentials_sphere_mlg(3, twoQ, "Qav"); V[1] += 0.05; V[3] -= 0.05
        pair_to_id, offsets, out_j1, out_j2, out_v = build_two_body_packed(twoQ, V)
        H = build_H_csr(basis, norb, N, pair_to_id, offsets, out_j1, out_j2, out_v)
        evals, evecs = eigsh(H, k=3, which="SA", tol=1e-10)
        order = np.argsort(evals)
        v0 = evecs[:, order[0]]
        lpv = Lp @ v0
        L0 = 0.5 * (-1.0 + math.sqrt(1.0 + 4.0 * float(np.dot(lpv, lpv))))
        print(f"  Pfaffian shift N={N}, 2Q={twoQ} (+0.05,-0.05): L0={L0:.2f}")
        out["pfaffian_check"][f"N{N}_2Q{twoQ}"] = float(L0)

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs", "certify_gs_n12.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nDone in {time.time()-t0:.1f}s!")


if __name__ == "__main__":
    main()
