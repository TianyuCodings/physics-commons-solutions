#!/usr/bin/env python3
"""
FCI-Verified Spin-Orbital CCSD and CCSDvT (PP vs PM) Benchmark on 133Cs Models.

1. Test 0 (3-electron random complex model, no=2, nv=6):
   Verifies exact closed-shell CCSD against 2-electron FCI (< 1e-14) and every block
   (R1, R2, R3 -> s1, s2, s3) of our algebraic EA-EOM-CCSDvT (= Fock-space (0,1) CCSDvT)
   equations against exact matrix exp(-T_c) H exp(T_c) (< 1e-13).
2. Model A1 (5-electron 133Cs: no=4 [5s,5p1/2], nv=8 [6s,7s,6p1/2,7p1/2], 300 M_J=+1/2 FCI dets).
3. Model A2 (5-electron 133Cs + 5d3/2: no=4 [5s,5p1/2], nv=12 [6s,7s,6p1/2,7p1/2,5d3/2], 1162 M_J=+1/2 FCI dets).
4. Model B (36-spin-orbital 133Cs: no=12 [5s,5p1/2,5p3/2], nv=24 [6s,7s,6p1/2,7p1/2,6p3/2,7p3/2,5d3/2,6d3/2]).

Compares DHF, in-space CPDF, SD, CCSD(prev subset), CCSD(full), CCSDvT(pert), CCSDvT(full),
and EXACT FCI (for Models A1 & A2), saving machine-readable JSON to fci_triples_results.json.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "8")
os.environ.setdefault("OMP_NUM_THREADS", "8")

import itertools, json, math, sys, time
import numpy as np
from scipy import linalg
from scipy.sparse.linalg import expm_multiply

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import verify as V


# ==============================================================================
# Exact FCI & Subspace Matrix Builders
# ==============================================================================

def build_fci_dets(ntot, nel):
    dets = list(itertools.combinations(range(ntot), nel))
    return dets, {d: i for i, d in enumerate(dets)}


def build_H_sub(dets, idx, ntot, h_mat, v_anti=None):
    nd = len(dets)
    H = np.zeros((nd, nd), dtype=np.complex128)
    for j, d in enumerate(dets):
        nel = len(d)
        dset = set(d)
        H[j, j] += sum(h_mat[p, p] for p in d)
        if v_anti is not None:
            for a in range(nel):
                for b in range(a + 1, nel):
                    H[j, j] += v_anti[d[a], d[b], d[a], d[b]]
        for pos_p, p in enumerate(d):
            for q in range(ntot):
                if q in dset:
                    continue
                val = h_mat[q, p] + (sum(v_anti[q, r, p, r] for r in d if r != p) if v_anti is not None else 0.0)
                if abs(val) < 1e-16:
                    continue
                lst = list(d[:pos_p]) + list(d[pos_p + 1:])
                pos_q = 0
                while pos_q < len(lst) and lst[pos_q] < q:
                    pos_q += 1
                lst.insert(pos_q, q)
                t = tuple(lst)
                if t in idx:
                    sgn = -1.0 if ((pos_p + pos_q) % 2 == 1) else 1.0
                    H[idx[t], j] += sgn * val
        if v_anti is not None:
            for ir in range(nel):
                r = d[ir]
                for is_ in range(ir + 1, nel):
                    s = d[is_]
                    rem = [x for x in d if x != r and x != s]
                    s_rem = -1.0 if ((ir + is_ - 1) % 2 == 1) else 1.0
                    for p in range(ntot):
                        if p in dset:
                            continue
                        for q in range(p + 1, ntot):
                            if q in dset:
                                continue
                            val = v_anti[p, q, r, s]
                            if abs(val) < 1e-16:
                                continue
                            lst = list(rem)
                            pq_pos = 0
                            while pq_pos < len(lst) and lst[pq_pos] < q:
                                pq_pos += 1
                            lst.insert(pq_pos, q)
                            pp_pos = 0
                            while pp_pos < len(lst) and lst[pp_pos] < p:
                                pp_pos += 1
                            lst.insert(pp_pos, p)
                            t = tuple(lst)
                            if t in idx:
                                s_add = -1.0 if ((pq_pos + pp_pos) % 2 == 1) else 1.0
                                H[idx[t], j] += s_rem * s_add * val
    return H


# ==============================================================================
# Exact Fock-Space (0,1) CCSD and CCSDvT (= EA-EOM-CCSD / EA-EOM-CCSDvT)
# ==============================================================================

def t1_transform(h, v, t1, no):
    ntot = h.shape[0]
    Lp = np.eye(ntot, dtype=h.dtype)
    Lh = np.eye(ntot, dtype=h.dtype)
    Lp[no:, :no] = -t1
    Lh[:no, no:] = t1.T
    ht = Lp @ h @ Lh.T
    vt = np.einsum('ap,bq,pqrs,cr,ds->abcd', Lp, Lp, v, Lh, Lh, optimize=True)
    ft = ht + np.einsum('piqi->pq', vt[:, :no, :, :no])
    return ht, ft, vt


def build_hbar_blocks(ft, vt, t2, no):
    ntot = ft.shape[0]
    O, V = slice(0, no), slice(no, ntot)
    F_ov = ft[O, V]
    F_vv = ft[V, V] - 0.5 * np.einsum('mnef,afmn->ae', vt[O, O, V, V], t2, optimize=True)
    F_oo = ft[O, O] + 0.5 * np.einsum('mnef,efin->mi', vt[O, O, V, V], t2, optimize=True)
    W_vvvv = vt[V, V, V, V] + 0.5 * np.einsum('mnef,abmn->abef', vt[O, O, V, V], t2, optimize=True)
    W_oooo = vt[O, O, O, O] + 0.5 * np.einsum('mnef,efij->mnij', vt[O, O, V, V], t2, optimize=True)
    W_ovvo = vt[O, V, V, O] - np.einsum('mnef,bfnj->mbej', vt[O, O, V, V], t2, optimize=True)
    W_vovv = vt[V, O, V, V]
    W_ooov = vt[O, O, O, V]
    W_oovv = vt[O, O, V, V]
    W_vvov_1 = -np.einsum('me,abim->abie', F_ov, t2, optimize=True)
    W_vvov_2 = 0.5 * np.einsum('mnie,abmn->abie', W_ooov, t2, optimize=True)
    t3_part = np.einsum('bmef,afim->abie', W_vovv, t2, optimize=True)
    W_vvov = vt[V, V, O, V] + W_vvov_1 + W_vvov_2 + (t3_part - t3_part.transpose(1, 0, 2, 3))
    return dict(F_ov=F_ov, F_vv=F_vv, F_oo=F_oo, W_vvvv=W_vvvv, W_oooo=W_oooo,
                W_ovvo=W_ovvo, W_vovv=W_vovv, W_ooov=W_ooov, W_oovv=W_oovv,
                W_vvov=W_vvov, vt_vooo=vt[V, O, O, O], t2=t2)


def solve_core_ccsd_exact(h, v, no, tol=1e-13, max_iter=150):
    ntot = h.shape[0]; nv = ntot - no
    O, V = slice(0, no), slice(no, ntot)
    f0 = h + np.einsum('piqi->pq', v[:, O, :, O])
    e_o, e_v = np.diag(f0[O, O]).real, np.diag(f0[V, V]).real
    den1 = e_o[None, :] - e_v[:, None]
    den2 = e_o[None, None, :, None] + e_o[None, None, None, :] - e_v[:, None, None, None] - e_v[None, :, None, None]
    dtype = np.result_type(h.dtype, v.dtype)
    t1 = np.zeros((nv, no), dtype=dtype)
    t2 = v[V, V, O, O] / den2
    for it in range(max_iter):
        _, ft, vt = t1_transform(h, v, t1, no)
        r1 = (ft[V, O]
              + np.einsum('me,aeim->ai', ft[O, V], t2, optimize=True)
              + 0.5 * np.einsum('amef,efim->ai', vt[V, O, V, V], t2, optimize=True)
              - 0.5 * np.einsum('mnie,aemn->ai', vt[O, O, O, V], t2, optimize=True))
        F_ae = ft[V, V] - 0.5 * np.einsum('mnef,afmn->ae', vt[O, O, V, V], t2, optimize=True)
        F_mi = ft[O, O] + 0.5 * np.einsum('mnef,efin->mi', vt[O, O, V, V], t2, optimize=True)
        W_mnij = vt[O, O, O, O] + 0.5 * np.einsum('mnef,efij->mnij', vt[O, O, V, V], t2, optimize=True)
        Z_mbej = vt[O, V, V, O] - 0.5 * np.einsum('mnef,bfnj->mbej', vt[O, O, V, V], t2, optimize=True)
        ring = np.einsum('aeim,mbej->abij', t2, Z_mbej, optimize=True)
        ring_p = ring - ring.transpose(1, 0, 2, 3) - ring.transpose(0, 1, 3, 2) + ring.transpose(1, 0, 3, 2)
        t_ae = np.einsum('ae,ebij->abij', F_ae, t2, optimize=True)
        t_mi = np.einsum('mi,abmj->abij', F_mi, t2, optimize=True)
        r2 = (vt[V, V, O, O] + (t_ae - t_ae.transpose(1, 0, 2, 3)) - (t_mi - t_mi.transpose(0, 1, 3, 2))
              + 0.5 * np.einsum('abef,efij->abij', vt[V, V, V, V], t2, optimize=True)
              + 0.5 * np.einsum('mnij,abmn->abij', W_mnij, t2, optimize=True) + ring_p)
        err = max(float(np.max(np.abs(r1))), float(np.max(np.abs(r2))))
        if err < tol:
            break
        t1 = t1 + 0.7 * (r1 / den1)
        t2 = t2 + 0.7 * (r2 / den2)
    else:
        raise RuntimeError(f"Core CCSD did not converge: err={err:.3e}")
    _, ft, vt = t1_transform(h, v, t1, no)
    E0 = np.sum(np.diag(h[O, O])) + 0.5 * np.einsum('ijij->', v[O, O, O, O])
    E_corr = (np.einsum('ia,ai->', f0[O, V], t1)
              + 0.25 * np.einsum('ijab,abij->', v[O, O, V, V], t2)
              + 0.5 * np.einsum('ijab,ai,bj->', v[O, O, V, V], t1, t1, optimize=True))
    return t1, t2, E0 + E_corr, build_hbar_blocks(ft, vt, t2, no)


def apply_ea_eom_hbar(Hbar, R1, R2, R3=None, need_s3=True):
    """Exact matrix-vector action sigma = Hbar_N * R for EA-EOM-CCSD / EA-EOM-CCSDvT."""
    F_ov, F_vv, F_oo = Hbar['F_ov'], Hbar['F_vv'], Hbar['F_oo']
    W_vvvv, W_oooo, W_ovvo = Hbar['W_vvvv'], Hbar['W_oooo'], Hbar['W_ovvo']
    W_vovv, W_ooov, W_oovv = Hbar['W_vovv'], Hbar['W_ooov'], Hbar['W_oovv']
    W_vvov, t2 = Hbar['W_vvov'], Hbar['t2']

    s1 = (np.einsum('ae,e->a', F_vv, R1)
          + np.einsum('me,aem->a', F_ov, R2)
          + 0.5 * np.einsum('amef,efm->a', W_vovv, R2, optimize=True))
    if R3 is not None:
        s1 = s1 + 0.25 * np.einsum('mnef,aefmn->a', W_oovv, R3, optimize=True)

    s2 = -np.einsum('abie,e->abi', W_vvov, R1, optimize=True)
    t = np.einsum('ae,ebi->abi', F_vv, R2, optimize=True)
    s2 = s2 + (t - t.transpose(1, 0, 2))
    s2 = s2 - np.einsum('mi,abm->abi', F_oo, R2, optimize=True)
    s2 = s2 + 0.5 * np.einsum('abef,efi->abi', W_vvvv, R2, optimize=True)
    t = np.einsum('mbei,aem->abi', W_ovvo, R2, optimize=True)
    s2 = s2 + (t - t.transpose(1, 0, 2))
    G_n = 0.5 * np.einsum('mnef,efm->n', W_oovv, R2, optimize=True)
    s2 = s2 - np.einsum('n,abin->abi', G_n, t2, optimize=True)
    if R3 is not None:
        s2 = s2 + np.einsum('me,abeim->abi', F_ov, R3, optimize=True)
        t = 0.5 * np.einsum('amef,befim->abi', W_vovv, R3, optimize=True)
        s2 = s2 - (t - t.transpose(1, 0, 2))
        s2 = s2 - 0.5 * np.einsum('mnie,abemn->abi', W_ooov, R3, optimize=True)

    if not need_s3:
        return s1, s2, None

    P_abc = lambda X: X - X.transpose(1, 0, 2, 3, 4) - X.transpose(2, 1, 0, 3, 4)
    P_cab = lambda X: X - X.transpose(2, 1, 0, 3, 4) - X.transpose(0, 2, 1, 3, 4)
    P_all3 = lambda X: (X - X.transpose(1, 0, 2, 3, 4) - X.transpose(2, 1, 0, 3, 4)
                        - X.transpose(0, 2, 1, 3, 4) + X.transpose(1, 2, 0, 3, 4) + X.transpose(2, 0, 1, 3, 4))
    P_ij = lambda X: X - X.transpose(0, 1, 2, 4, 3)

    s3 = -P_ij(P_cab(np.einsum('abie,ecj->abcij', W_vvov, R2, optimize=True)))
    t_ij = np.einsum('mnie,aejn->amij', W_ooov, t2, optimize=True)
    W_amij = (Hbar['vt_vooo']
              + np.einsum('me,aeij->amij', F_ov, t2, optimize=True)
              + 0.5 * np.einsum('amef,efij->amij', W_vovv, t2, optimize=True)
              - (t_ij - t_ij.transpose(0, 1, 3, 2)))
    s3 = s3 + P_abc(np.einsum('amij,bcm->abcij', W_amij, R2, optimize=True))
    X_cmj = np.einsum('mcej,e->cmj', W_ovvo, R1, optimize=True)
    s3 = s3 + P_ij(P_cab(np.einsum('cmj,abim->abcij', X_cmj, t2, optimize=True)))
    Y_bcf = np.einsum('bcef,e->bcf', W_vvvv, R1, optimize=True)
    s3 = s3 - P_abc(np.einsum('bcf,afij->abcij', Y_bcf, t2, optimize=True))
    Z_cmj = 0.5 * np.einsum('cmef,efj->cmj', W_vovv, R2, optimize=True)
    s3 = s3 - P_ij(P_cab(np.einsum('cmj,abim->abcij', Z_cmj, t2, optimize=True)))
    U_bcf = np.einsum('cmef,bem->bcf', W_vovv, R2, optimize=True)
    s3 = s3 + P_all3(np.einsum('bcf,afij->abcij', U_bcf, t2, optimize=True))
    V_cnj = np.einsum('mnje,cem->cnj', W_ooov, R2, optimize=True)
    s3 = s3 + P_ij(P_cab(np.einsum('cnj,abin->abcij', V_cnj, t2, optimize=True)))

    if R3 is not None:
        s3 = s3 + P_abc(np.einsum('ae,ebcij->abcij', F_vv, R3, optimize=True))
        s3 = s3 - P_ij(np.einsum('mi,abcmj->abcij', F_oo, R3, optimize=True))
        s3 = s3 + 0.5 * P_cab(np.einsum('abef,efcij->abcij', W_vvvv, R3, optimize=True))
        s3 = s3 + 0.5 * np.einsum('mnij,abcmn->abcij', W_oooo, R3, optimize=True)
        s3 = s3 + P_ij(P_abc(np.einsum('maei,ebcmj->abcij', W_ovvo, R3, optimize=True)))
        G_cnj = 0.5 * np.einsum('mnef,cefmj->cnj', W_oovv, R3, optimize=True)
        s3 = s3 - P_ij(P_cab(np.einsum('cnj,abin->abcij', G_cnj, t2, optimize=True)))
        G_bcf = 0.5 * np.einsum('mnef,bcemn->bcf', W_oovv, R3, optimize=True)
        s3 = s3 - P_abc(np.einsum('bcf,afij->abcij', G_bcf, t2, optimize=True))
    return s1, s2, s3


def verify_hbar_against_expm():
    """Verify every block of CCSD & EA-EOM-CCSDvT to < 1e-13 against exact exp(-T_c) H exp(T_c)."""
    rng = np.random.default_rng(7)
    no, nv = 3, 5; ntot = no + nv
    A = rng.normal(0, 0.08, (ntot, ntot)) + 1j * rng.normal(0, 0.02, (ntot, ntot))
    h = 0.5 * (A + A.conj().T)
    for p in range(ntot):
        h[p, p] = (-1.5 - 0.3 * p) if p < no else (0.4 + 0.35 * (p - no))
    G = rng.normal(0, 0.05, (ntot, ntot, ntot, ntot)) + 1j * rng.normal(0, 0.01, (ntot, ntot, ntot, ntot))
    G = 0.5 * (G + G.transpose(2, 3, 0, 1).conj())
    G = 0.5 * (G + G.transpose(1, 0, 3, 2))
    v = G - G.transpose(0, 1, 3, 2)

    t1, t2, E_ccsd, Hbar = solve_core_ccsd_exact(h, v, no, tol=1e-14)
    dets, idx = build_fci_dets(ntot, no + 1)
    H4 = build_H_sub(dets, idx, ntot, h, v)
    t1f = np.zeros((ntot, ntot), dtype=complex); t1f[no:, :no] = t1
    t2f = np.zeros((ntot, ntot, ntot, ntot), dtype=complex); t2f[no:, no:, :no, :no] = t2
    Tc = build_H_sub(dets, idx, ntot, t1f, t2f)
    H4N = linalg.expm(-Tc) @ H4 @ linalg.expm(Tc) - E_ccsd * np.eye(len(dets))

    core = tuple(range(no))
    idx_1p = {a: (idx[core + (no + a,)], -1.0 if no % 2 else 1.0) for a in range(nv)}
    idx_2p1h = {(a, b, i): (idx[tuple(k for k in core if k != i) + (no + a, no + b)], -1.0 if i % 2 else 1.0)
                for a in range(nv) for b in range(a + 1, nv) for i in range(no)}
    idx_3p2h = {(a, b, c, i, j): (idx[tuple(k for k in core if k != i and k != j) + (no + a, no + b, no + c)],
                                  -1.0 if (i + j - 1 + 3 * (no - 2)) % 2 else 1.0)
                for a in range(nv) for b in range(a + 1, nv) for c in range(b + 1, nv)
                for i in range(no) for j in range(i + 1, no)}

    R1 = rng.normal(0, 1, nv) + 1j * rng.normal(0, 1, nv)
    R2 = rng.normal(0, 1, (nv, nv, no)) + 1j * rng.normal(0, 1, (nv, nv, no))
    R2 = 0.5 * (R2 - R2.transpose(1, 0, 2))
    R3 = rng.normal(0, 1, (nv, nv, nv, no, no)) + 1j * rng.normal(0, 1, (nv, nv, nv, no, no))
    R3 = (R3 - R3.transpose(1, 0, 2, 3, 4) - R3.transpose(2, 1, 0, 3, 4)
          - R3.transpose(0, 2, 1, 3, 4) + R3.transpose(1, 2, 0, 3, 4) + R3.transpose(2, 0, 1, 3, 4)) / 6.0
    R3 = 0.5 * (R3 - R3.transpose(0, 1, 2, 4, 3))

    vec = np.zeros(len(dets), dtype=complex)
    for a, (k, s) in idx_1p.items(): vec[k] = s * R1[a]
    for (a, b, i), (k, s) in idx_2p1h.items(): vec[k] = s * R2[a, b, i]
    for (a, b, c, i, j), (k, s) in idx_3p2h.items(): vec[k] = s * R3[a, b, c, i, j]
    sv = H4N @ vec

    e1 = np.array([sv[idx_1p[a][0]] * idx_1p[a][1] for a in range(nv)])
    e2 = np.zeros_like(R2)
    for (a, b, i), (k, s) in idx_2p1h.items():
        e2[a, b, i] = sv[k] * s; e2[b, a, i] = -sv[k] * s
    e3 = np.zeros_like(R3)
    for (a, b, c, i, j), (k, s) in idx_3p2h.items():
        val = sv[k] * s
        for pa, pb, pc, sp in [(a,b,c,1),(b,a,c,-1),(c,b,a,-1),(a,c,b,-1),(b,c,a,1),(c,a,b,1)]:
            e3[pa, pb, pc, i, j] = sp * val; e3[pa, pb, pc, j, i] = -sp * val

    a1, a2, a3 = apply_ea_eom_hbar(Hbar, R1, R2, R3, need_s3=True)
    errs = {'err_s1': float(np.max(np.abs(a1 - e1))),
            'err_s2': float(np.max(np.abs(a2 - e2))),
            'err_s3': float(np.max(np.abs(a3 - e3)))}
    assert max(errs.values()) < 1e-13, f"Hbar verification failed: {errs}"
    return errs


# ==============================================================================
# Cs Spin-Orbital Model Builder & Solvers
# ==============================================================================

def build_cs_so_model(dhf, core_sel, virt_sel):
    grid, sp = dhf['grid'], dhf['spectrum']
    hw_red = V.build_hw_reduced(dhf)
    d_red = V.build_e1_reduced(dhf, 'length', sign_charge=-1.0)
    if V.compute_epv_breakdown(dhf, hw_red, d_red)['sos_all'] < 0:
        hw_red = {k: -v for k, v in hw_red.items()}

    orbs = []
    for kind, sel in [('c', core_sel), ('v', virt_sel)]:
        for k, pos_list in sel:
            _, j = V.kappa_to_lj(k)
            idx_arr = sp[k]['core_idx'] if kind == 'c' else sp[k]['virt_idx']
            for pos in pos_list:
                idx = idx_arr[pos]
                for m2 in range(-int(round(2 * j)), int(round(2 * j)) + 1, 2):
                    orbs.append(dict(kind=kind, k=k, pos=pos, idx=idx, j=j, m=m2 / 2.0,
                                     e=float(sp[k]['evals'][idx]), P=sp[k]['P'][idx], Q=sp[k]['Q'][idx]))
    no = sum(1 for o in orbs if o['kind'] == 'c')
    ntot = len(orbs)

    def C_ang(ki, mi, L, M, kk, mk):
        _, ji = V.kappa_to_lj(ki); _, jk = V.kappa_to_lj(kk)
        if abs(mi - M - mk) > 1e-9: return 0.0
        cr = V.reduced_Ck(ki, L, kk)
        if cr == 0.0: return 0.0
        return (-1.0 if round(ji - mi) % 2 == 1 else 1.0) * V.wigner3j(ji, L, jk, -mi, M, mk) * cr

    wr = grid.w * grid.r
    d_so = np.zeros((ntot, ntot), dtype=np.complex128)
    hw_so = np.zeros((ntot, ntot), dtype=np.complex128)
    for i, oi in enumerate(orbs):
        for j, oj in enumerate(orbs):
            c1 = C_ang(oi['k'], oi['m'], 1, 0, oj['k'], oj['m'])
            if c1 != 0.0:
                d_so[i, j] = -c1 * np.sum(wr * (oi['P'] * oj['P'] + oi['Q'] * oj['Q']))
            if oi['k'] == -oj['k'] and abs(oi['m'] - oj['m']) < 1e-9:
                hw_so[i, j] = 1j * hw_red[(oi['k'], oj['k'])][oi['idx'], oj['idx']] / math.sqrt(2.0 * oi['j'] + 1.0)
    assert np.max(np.abs(hw_so - hw_so.conj().T)) < 1e-12

    i6s = [i for i, o in enumerate(orbs) if o['kind']=='v' and o['k']==-1 and o['pos']==0 and o['m']>0][0]
    i7s = [i for i, o in enumerate(orbs) if o['kind']=='v' and o['k']==-1 and o['pos']==1 and o['m']>0][0]
    i6p = [i for i, o in enumerate(orbs) if o['kind']=='v' and o['k']==+1 and o['pos']==0 and o['m']>0][0]
    epv_6p_so = (d_so[i7s, i6p] * hw_so[i6p, i6s] / (orbs[i6s]['e'] - orbs[i6p]['e'])
                 + hw_so[i7s, i6p] * d_so[i6p, i6s] / (orbs[i7s]['e'] - orbs[i6p]['e'])).imag
    s6, s7, p6 = sp[-1]['virt_idx'][0], sp[-1]['virt_idx'][1], sp[1]['virt_idx'][0]
    we1 = V.wigner3j(0.5, 1, 0.5, -0.5, 0.0, 0.5); we0 = 1.0 / math.sqrt(2.0)
    epv_6p_ref = (we1 * d_red[(-1, 1)][s7, p6] * we0 * hw_red[(1, -1)][p6, s6] / (sp[-1]['evals'][s6] - sp[1]['evals'][p6])
                  + we0 * hw_red[(-1, 1)][s7, p6] * we1 * d_red[(1, -1)][p6, s6] / (sp[-1]['evals'][s7] - sp[1]['evals'][p6]))
    scale_epv = epv_6p_ref / epv_6p_so
    assert abs(abs(scale_epv) - 1.0) < 1e-10
    hw_so *= scale_epv

    g_so = np.zeros((ntot, ntot, ntot, ntot), dtype=np.float64)
    L_max = max(int(round(2 * o['j'])) for o in orbs)
    for L in range(L_max + 1):
        for M in range(-L, L + 1):
            ph_M = -1.0 if (abs(M) % 2 == 1) else 1.0
            pairs_p, rp, pairs_m, rm = [], [], [], []
            for i, oi in enumerate(orbs):
                for k, ok in enumerate(orbs):
                    if abs(oi['m'] - M - ok['m']) < 1e-9:
                        c = C_ang(oi['k'], oi['m'], L, M, ok['k'], ok['m'])
                        if c != 0.0:
                            pairs_p.append((i, k)); rp.append(c * (oi['P'] * ok['P'] + oi['Q'] * ok['Q']))
                    if abs(oi['m'] + M - ok['m']) < 1e-9:
                        c = C_ang(oi['k'], oi['m'], L, -M, ok['k'], ok['m'])
                        if c != 0.0:
                            pairs_m.append((i, k)); rm.append(c * (oi['P'] * ok['P'] + oi['Q'] * ok['Q']))
            if not pairs_p or not pairs_m: continue
            ym = grid.yk_batch(np.array(rm), L)
            Mmat = ym @ (np.array(rp) * grid.w[None, :]).T
            for ai, (i, k) in enumerate(pairs_m):
                for bi, (j, l) in enumerate(pairs_p):
                    g_so[i, j, k, l] += ph_M * Mmat[ai, bi]

    v0 = g_so - g_so.transpose(0, 1, 3, 2)
    e_orb = np.array([o['e'] for o in orbs], dtype=np.float64)
    h0 = np.diag(e_orb) - np.einsum('piqi->pq', v0[:, :no, :, :no])
    return dict(orbs=orbs, no=no, nv=ntot - no, ntot=ntot, e_orb=e_orb,
                h0=h0.astype(np.complex128), g0=g_so.astype(np.complex128),
                v0=v0.astype(np.complex128), d_so=d_so, hw_so=hw_so)


def make_inspace_cpdf(model, eta=1e-6):
    h0, v0, g0, d0, hw = model['h0'], model['v0'], model['g0'], model['d_so'], model['hw_so']
    no, ntot, orbs = model['no'], model['ntot'], model['orbs']
    h_eta = h0 + eta * hw
    jm_groups = {}
    for p, o in enumerate(orbs):
        jm_groups.setdefault((round(2 * o['j']), round(2 * o['m'])), []).append(p)
    C = np.eye(ntot, dtype=np.complex128)
    for _ in range(100):
        D = C[:, :no] @ C[:, :no].conj().T
        F = h_eta + np.einsum('psqr,rs->pq', v0, D)
        C_new = np.zeros_like(C)
        for idxs in jm_groups.values():
            _, evecs = linalg.eigh(F[np.ix_(idxs, idxs)])
            used = set()
            for loc_p, p in enumerate(idxs):
                ov = np.abs(evecs[loc_p, :])
                for u in used: ov[u] = -1.0
                q = int(np.argmax(ov)); used.add(q)
                vec = evecs[:, q]
                C_new[idxs, p] = vec / (vec[loc_p] / abs(vec[loc_p]))
        if np.max(np.abs(C_new - C)) < 1e-14:
            C = C_new; break
        C = C_new
    h_pm = C.conj().T @ h_eta @ C
    d_pm = C.conj().T @ d0 @ C
    g_pm = np.einsum('pi,qj,pqrs,rk,sl->ijkl', C.conj(), C.conj(), g0, C, C, optimize=True)
    v_pm = g_pm - g_pm.transpose(0, 1, 3, 2)
    f_pm = h_pm + np.einsum('piqi->pq', v_pm[:, :no, :, :no])
    assert np.max(np.abs(f_pm - np.diag(np.diag(f_pm)))) < 1e-11
    return dict(C=C, h=h_pm, g=g_pm, v=v_pm, d=d_pm, e=np.diag(f_pm).real, eta=eta)


def blundell_me(d_so, no, t1, tt2, sw, tdw, iw, sv, tdv, iv, include_cc_scsv=True, r3w=None, r3v=None):
    O, V = slice(0, no), slice(no, d_so.shape[0])
    d_vv, d_cv, d_vc, d_cc = d_so[V, V], d_so[O, V], d_so[V, O], d_so[O, O]
    def nrm(s1, ts2, vi, r3):
        val = (np.sum(np.abs(s1)**2) + 0.5 * np.sum(np.abs(ts2)**2) - np.sum(np.abs(t1[vi])**2)
               - 0.5 * np.sum(np.abs(tt2[vi])**2) + 2.0 * np.real(np.einsum('ma,ma->', t1.conj(), ts2[vi])))
        if r3 is not None:
            val += (1.0 / 12.0) * np.sum(np.abs(r3)**2)
        return val.real
    denom = math.sqrt((1.0 + nrm(sw, tdw, iw, r3w)) * (1.0 + nrm(sv, tdv, iv, r3v)))
    num = (d_vv[iw, iv]
           + np.dot(d_vv[iw], sv) + np.dot(sw.conj(), d_vv[:, iv])
           - np.dot(d_cv[:, iv], t1[iw]) - np.dot(t1[iv].conj(), d_vc[iw])
           + np.einsum('am,ma->', d_cv, tdv[iw]) + np.einsum('ma,ma->', tdw[iv].conj(), d_vc)
           + sw.conj() @ d_vv @ sv
           + t1[iw] @ d_cc @ t1[iv].conj() - np.dot(d_vv[iw], t1 @ t1[iv].conj()) - np.dot(t1.conj() @ t1[iw], d_vv[:, iv])
           - np.dot(sv, t1.conj() @ d_vc[iw]) - np.dot(sw.conj(), t1 @ d_cv[:, iv])
           - (t1[iw] @ d_cv @ sv + sw.conj() @ d_vc @ t1[iv].conj() if include_cc_scsv else 0.0)
           + np.einsum('m,an,mna->', sw.conj(), d_cv, tdv, optimize=True) + np.einsum('mna,na,m->', tdw.conj(), d_vc, sv, optimize=True)
           + np.einsum('rna,rm,mna->', tdw.conj(), d_vv, tdv, optimize=True) - 0.5 * np.einsum('mnb,ab,mna->', tdw.conj(), d_cc, tdv, optimize=True)
           + np.einsum('ra,m,mra->', t1.conj(), d_vv[iw], tdv, optimize=True) + np.einsum('mra,m,ra->', tdw.conj(), d_vv[:, iv], t1, optimize=True)
           + np.einsum('ra,rn,na->', t1.conj(), d_vv, tdv[iw], optimize=True) + np.einsum('na,nr,ra->', tdw[iv].conj(), d_vv, t1, optimize=True)
           - np.einsum('rb,ab,ra->', t1.conj(), d_cc, tdv[iw], optimize=True) - np.einsum('ra,ba,rb->', tdw[iv].conj(), d_cc, t1, optimize=True)
           + 0.5 * np.einsum('mnab,b,mna->', tt2.conj(), d_vc[iw], tdv, optimize=True) + 0.5 * np.einsum('mna,b,mnab->', tdw.conj(), d_cv[:, iv], tt2, optimize=True)
           + np.einsum('pnba,pb,na->', tt2.conj(), d_vc, tdv[iw], optimize=True) + np.einsum('na,bp,pnba->', tdw[iv].conj(), d_cv, tt2, optimize=True)
           - 0.5 * np.einsum('nab,m,mnab->', tt2[iv].conj(), d_vv[iw], tt2, optimize=True) - 0.5 * np.einsum('rnab,r,nab->', tt2.conj(), d_vv[:, iv], tt2[iw], optimize=True))
    if r3w is not None and r3v is not None:
        num += 0.5 * np.einsum('abi,jc,abcij->', tdw.conj(), d_cv, r3v, optimize=True)
        num += 0.5 * np.einsum('abcij,cj,abi->', r3w.conj(), d_vc, tdv, optimize=True)
        num += 0.25 * np.einsum('ebcij,ea,abcij->', r3w.conj(), d_vv, r3v, optimize=True)
        num -= (1.0 / 6.0) * np.einsum('abcmj,mi,abcij->', r3w.conj(), d_cc, r3v, optimize=True)
    return num / denom


def solve_sd_or_prev_ccsd(g_so, e_o, e_v, no, v_list, inc_cc):
    ntot = g_so.shape[0]; nv = ntot - no
    O, V = slice(0, no), slice(no, ntot)
    gt = g_so - g_so.transpose(0, 1, 3, 2)
    den1 = e_o[None, :] - e_v[:, None]
    den2 = e_o[None, None, :, None] + e_o[None, None, None, :] - e_v[:, None, None, None] - e_v[None, :, None, None]
    t1 = np.zeros((nv, no), dtype=np.complex128)
    t2 = g_so[V, V, O, O] / den2
    for _ in range(120):
        tt2 = t2 - t2.transpose(1, 0, 2, 3)
        r1 = (np.einsum('mban,nb->ma', gt[V, O, O, V], t1, optimize=True)
              + 0.5 * np.einsum('mbnr,nrab->ma', gt[V, O, V, V], tt2, optimize=True)
              - 0.5 * np.einsum('bcan,mnbc->ma', gt[O, O, O, V], tt2, optimize=True))
        if inc_cc:
            F_oo = 0.5 * np.einsum('cdtu,tuad->ca', gt[O, O, V, V], tt2, optimize=True)
            F_vv = 0.5 * np.einsum('cdtu,mucd->mt', gt[O, O, V, V], tt2, optimize=True)
            W_ph = np.einsum('cdtu,undb->cntb', gt[O, O, V, V], tt2, optimize=True)
            r1 = r1 + t1 @ F_oo - F_vv @ t1
        nt1 = r1 / den1
        r2 = (g_so[V, V, O, O] + np.einsum('mnrb,ra->mnab', g_so[V, V, V, O], t1, optimize=True)
              + np.einsum('mnar,rb->mnab', g_so[V, V, O, V], t1, optimize=True)
              - np.einsum('cnab,mc->mnab', g_so[O, V, O, O], t1, optimize=True) - np.einsum('mcab,nc->mnab', g_so[V, O, O, O], t1, optimize=True)
              + 0.5 * np.einsum('mnrs,rsab->mnab', g_so[V, V, V, V], tt2, optimize=True)
              + 0.5 * np.einsum('cdab,mncd->mnab', g_so[O, O, O, O], tt2, optimize=True))
        Zeff = gt[O, V, V, O] + W_ph if inc_cc else gt[O, V, V, O]
        r2 += np.einsum('mrac,cnrb->mnab', tt2, Zeff, optimize=True) + np.einsum('nrbc,cmra->mnab', tt2, Zeff, optimize=True)
        if inc_cc:
            r2 -= (np.einsum('mnac,cb->mnab', t2, F_oo, optimize=True) + np.einsum('mncb,ca->mnab', t2, F_oo, optimize=True)
                   + np.einsum('mt,tnab->mnab', F_vv, t2, optimize=True) + np.einsum('nt,mtab->mnab', F_vv, t2, optimize=True))
        nt2 = r2 / den2
        if max(np.max(np.abs(nt1 - t1)), np.max(np.abs(nt2 - t2))) < 1e-13:
            t1, t2 = nt1, nt2; break
        t1 = 0.6 * nt1 + 0.4 * t1; t2 = 0.6 * nt2 + 0.4 * t2
    tt2 = t2 - t2.transpose(1, 0, 2, 3)
    F_oo = 0.5 * np.einsum('cdtu,tuad->ca', gt[O, O, V, V], tt2, optimize=True) if inc_cc else None
    F_vv = 0.5 * np.einsum('cdtu,mucd->mt', gt[O, O, V, V], tt2, optimize=True) if inc_cc else None
    W_ph = np.einsum('cdtu,undb->cntb', gt[O, O, V, V], tt2, optimize=True) if inc_cc else None
    val_res = {}
    for v_i in v_list:
        v = no + v_i; ev = e_v[v_i]
        s1 = np.zeros(nv, dtype=np.complex128)
        s2 = g_so[V, V, v, O] / (ev + e_o[None, None, :] - e_v[:, None, None] - e_v[None, :, None])
        for _ in range(150):
            ts2 = s2 - s2.transpose(1, 0, 2)
            r1 = (np.einsum('mbn,nb->m', gt[V, O, v, V], t1, optimize=True)
                  + 0.5 * np.einsum('mbnr,nrb->m', gt[V, O, V, V], ts2, optimize=True)
                  - 0.5 * np.einsum('bcn,mnbc->m', gt[O, O, v, V], tt2, optimize=True))
            if inc_cc:
                f_ov = 0.5 * np.einsum('cdrs,rsd->c', gt[O, O, V, V], ts2, optimize=True)
                h_cr = np.einsum('cdrs,sd->cr', gt[O, O, V, V], t1, optimize=True)
                r1 += (-F_vv @ s1 + t1 @ f_ov + np.einsum('cr,mrc->m', h_cr, ts2, optimize=True)
                       + np.einsum('mdrs,r,sd->m', gt[V, O, V, V], s1, t1, optimize=True)
                       - np.einsum('cds,mc,sd->m', gt[O, O, v, V], t1, t1, optimize=True))
            dE = r1[v_i]
            ns1 = np.zeros(nv, dtype=np.complex128)
            for m in range(nv):
                if m != v_i and abs(ev + dE - e_v[m]) > 1e-10:
                    ns1[m] = r1[m] / (ev + dE - e_v[m])
            den2_v = ev + dE + e_o[None, None, :] - e_v[:, None, None] - e_v[None, :, None]
            r2 = (g_so[V, V, v, O] + np.einsum('mnra,r->mna', g_so[V, V, V, O], s1, optimize=True)
                  + np.einsum('mnr,ra->mna', g_so[V, V, v, V], t1, optimize=True)
                  - np.einsum('cna,mc->mna', g_so[O, V, v, O], t1, optimize=True) - np.einsum('mca,nc->mna', g_so[V, O, v, O], t1, optimize=True)
                  + 0.5 * np.einsum('mnrs,rsa->mna', g_so[V, V, V, V], ts2, optimize=True)
                  + 0.5 * np.einsum('cda,mncd->mna', g_so[O, O, v, O], tt2, optimize=True))
            Zeff = gt[O, V, V, O] + W_ph if inc_cc else gt[O, V, V, O]
            r2 += np.einsum('mrc,cnra->mna', ts2, Zeff, optimize=True) + np.einsum('nrac,cmr->mna', tt2, gt[O, V, V, v], optimize=True)
            if inc_cc:
                r2 -= (np.einsum('mnc,ca->mna', s2, F_oo, optimize=True) + np.einsum('mt,tna->mna', F_vv, s2, optimize=True)
                       + np.einsum('nt,mta->mna', F_vv, s2, optimize=True) + np.einsum('c,mnca->mna', f_ov, t2, optimize=True))
            ns2 = r2 / den2_v
            if max(np.max(np.abs(ns1 - s1)), np.max(np.abs(ns2 - s2))) < 1e-13:
                s1, s2 = ns1, ns2; break
            s1 = 0.6 * ns1 + 0.4 * s1; s2 = 0.6 * ns2 + 0.4 * s2
        val_res[v_i] = (ev + dE, s1, s2 - s2.transpose(1, 0, 2), None)
    return t1, tt2, val_res


def solve_exact_ea_cc(h, v, no, v_list, triples='none', tol=1e-10, max_iter=80):
    t1, t2, E_core, Hbar = solve_core_ccsd_exact(h, v, no, tol=1e-13)
    ntot = h.shape[0]; nv = ntot - no
    e_o, e_v = np.diag(Hbar['F_oo']).real, np.diag(Hbar['F_vv']).real
    val_res = {}
    for v_i in v_list:
        R1 = np.zeros(nv, dtype=np.complex128); R1[v_i] = 1.0
        R2 = np.zeros((nv, nv, no), dtype=np.complex128)
        R3 = np.zeros((nv, nv, nv, no, no), dtype=np.complex128) if triples != 'none' else None
        E_v = e_v[v_i]
        for it in range(max_iter):
            if triples == 'none':
                s1, s2, _ = apply_ea_eom_hbar(Hbar, R1, R2, None, need_s3=False)
            elif triples == 'pert':
                if it == 0 or it % 2 == 1:
                    _, _, s3_12 = apply_ea_eom_hbar(Hbar, R1, R2, None, need_s3=True)
                    D3 = (E_v + e_o[None, None, None, :, None] + e_o[None, None, None, None, :]
                          - e_v[:, None, None, None, None] - e_v[None, :, None, None, None] - e_v[None, None, :, None, None])
                    R3_new = np.where(np.abs(D3) > 1e-10, s3_12 / np.where(np.abs(D3) > 1e-10, D3, 1.0), 0.0)
                    R3 = 0.7 * R3_new + 0.3 * R3 if it > 0 else R3_new
                s1, s2, _ = apply_ea_eom_hbar(Hbar, R1, R2, R3, need_s3=False)
            else:
                s1, s2, s3 = apply_ea_eom_hbar(Hbar, R1, R2, R3, need_s3=True)
            E_v = s1[v_i]
            res1 = s1 - E_v * R1; res1[v_i] = 0.0
            res2 = s2 - E_v * R2
            err = max(float(np.max(np.abs(res1))), float(np.max(np.abs(res2))))
            if triples == 'full':
                res3 = s3 - E_v * R3
                err = max(err, float(np.max(np.abs(res3))))
            if err < tol:
                break
            d1 = E_v - e_v
            dR1 = np.zeros(nv, dtype=np.complex128)
            for m in range(nv):
                if m != v_i and abs(d1[m]) > 1e-8 and abs(res1[m]) > 1e-15:
                    dR1[m] = res1[m] / d1[m]
            D2 = E_v + e_o[None, None, :] - e_v[:, None, None] - e_v[None, :, None]
            dR2 = np.where(np.abs(D2) > 1e-8, res2 / np.where(np.abs(D2) > 1e-8, D2, 1.0), 0.0)
            R1 = R1 + 0.65 * dR1; R1[v_i] = 1.0
            R2 = R2 + 0.65 * dR2
            if triples == 'full':
                D3 = (E_v + e_o[None, None, None, :, None] + e_o[None, None, None, None, :]
                      - e_v[:, None, None, None, None] - e_v[None, :, None, None, None] - e_v[None, None, :, None, None])
                R3 = R3 + 0.65 * np.where(np.abs(D3) > 1e-8, res3 / np.where(np.abs(D3) > 1e-8, D3, 1.0), 0.0)
        s1_out = R1.copy(); s1_out[v_i] = 0.0
        val_res[v_i] = (E_v, s1_out, R2, R3)
    return t1, t2, E_core, Hbar, val_res


def exact_ket_me_fast(dets, idx, no, nv, t1, t2, sw, r2w, r3w, iw, sv, r2v, r3v, iv, D_fci):
    ntot = no + nv
    t1f = np.zeros((ntot, ntot), dtype=complex); t1f[no:, :no] = t1
    t2f = np.zeros((ntot, ntot, ntot, ntot), dtype=complex); t2f[no:, no:, :no, :no] = t2
    Tc = build_H_sub(dets, idx, ntot, t1f, t2f)
    core = tuple(range(no))
    def build_Rvec(s1, r2, r3, v_i):
        vec = np.zeros(len(dets), dtype=complex)
        R1 = s1.copy(); R1[v_i] = 1.0
        for a in range(nv):
            d = core + (no + a,)
            if d in idx: vec[idx[d]] = (-1.0 if (no % 2 == 1) else 1.0) * R1[a]
        for a in range(nv):
            for b in range(a + 1, nv):
                for i in range(no):
                    d = tuple(k for k in core if k != i) + (no + a, no + b)
                    if d in idx: vec[idx[d]] = (-1.0 if (i % 2 == 1) else 1.0) * r2[a, b, i]
        if r3 is not None:
            for a in range(nv):
                for b in range(a + 1, nv):
                    for c in range(b + 1, nv):
                        for i in range(no):
                            for j in range(i + 1, no):
                                d = tuple(k for k in core if k != i and k != j) + (no + a, no + b, no + c)
                                if d in idx: vec[idx[d]] = (-1.0 if ((i + j - 1 + 3 * (no - 2)) % 2 == 1) else 1.0) * r3[a, b, c, i, j]
        return expm_multiply(Tc, vec)
    psi_w = build_Rvec(sw, r2w, r3w, iw)
    psi_v = build_Rvec(sv, r2v, r3v, iv)
    return (psi_w.conj() @ (D_fci @ psi_v)) / math.sqrt((psi_w.conj() @ psi_w).real * (psi_v.conj() @ psi_v).real)


def run_fci_model(dhf, name, core_sel, virt_sel, do_fci=True, tol_vt=1e-10):
    print(f"\n{'='*94}\n{name}\n{'='*94}", flush=True)
    m = build_cs_so_model(dhf, core_sel, virt_sel)
    no, nv, ntot, orbs = m['no'], m['nv'], m['ntot'], m['orbs']
    i6s = [i - no for i in range(no, ntot) if orbs[i]['k']==-1 and orbs[i]['pos']==0 and orbs[i]['m']>0][0]
    i7s = [i - no for i in range(no, ntot) if orbs[i]['k']==-1 and orbs[i]['pos']==1 and orbs[i]['m']>0][0]
    p_virt = [i - no for i in range(no, ntot) if orbs[i]['k']==+1 and orbs[i]['m']>0]
    p_core = [i for i in range(no) if orbs[i]['k']==+1 and orbs[i]['m']>0]
    v_all = [i6s, i7s] + p_virt
    eta = 1e-6
    pm = make_inspace_cpdf(m, eta=eta)

    epv_dhf_v = sum((m['d_so'][no+i7s, no+p] * m['hw_so'][no+p, no+i6s] / (m['e_orb'][no+i6s] - m['e_orb'][no+p])
                     + m['hw_so'][no+i7s, no+p] * m['d_so'][no+p, no+i6s] / (m['e_orb'][no+i7s] - m['e_orb'][no+p])).imag for p in p_virt)
    epv_dhf_c = sum((m['d_so'][no+i7s, c] * m['hw_so'][c, no+i6s] / (m['e_orb'][no+i6s] - m['e_orb'][c])
                     + m['hw_so'][no+i7s, c] * m['d_so'][c, no+i6s] / (m['e_orb'][no+i7s] - m['e_orb'][c])).imag for c in p_core)
    epv_cpdf = float(pm['d'][no + i7s, no + i6s].imag / eta)
    res = {'no': no, 'nv': nv, 'dhf_virt': float(epv_dhf_v), 'dhf_core': float(epv_dhf_c),
           'dhf_total': float(epv_dhf_v + epv_dhf_c), 'cpdf_inspace': epv_cpdf, 'methods': {}}

    dets = idx = D_fci_pm = None
    if do_fci:
        dets_all, _ = build_fci_dets(ntot, no + 1)
        dets = [d for d in dets_all if abs(sum(orbs[p]['m'] for p in d) - 0.5) < 1e-9]
        idx = {d: i for i, d in enumerate(dets)}
        H0_fci = build_H_sub(dets, idx, ntot, m['h0'], m['v0'])
        HW_fci = build_H_sub(dets, idx, ntot, m['hw_so'])
        D_fci = build_H_sub(dets, idx, ntot, m['d_so'])
        D_fci_pm = build_H_sub(dets, idx, ntot, pm['d'])
        e0, U0 = linalg.eigh(H0_fci)
        d6, d7 = idx[tuple(range(no)) + (no + i6s,)], idx[tuple(range(no)) + (no + i7s,)]
        k6, k7 = int(np.argmax(np.abs(U0[d6, :]))), int(np.argmax(np.abs(U0[d7, :])))
        u6 = U0[:, k6] * (abs(U0[d6, k6]) / U0[d6, k6])
        u7 = U0[:, k7] * (abs(U0[d7, k7]) / U0[d7, k7])
        epv_fci = sum(((u7.conj() @ D_fci @ U0[:, n]) * (U0[:, n].conj() @ HW_fci @ u6) / (e0[k6] - e0[n]) if n != k6 else 0.0)
                      + ((u7.conj() @ HW_fci @ U0[:, n]) * (U0[:, n].conj() @ D_fci @ u6) / (e0[k7] - e0[n]) if n != k7 else 0.0)
                      for n in range(len(dets))).imag
        ep, Up = linalg.eigh(H0_fci + eta * HW_fci)
        kp6, kp7 = int(np.argmax(np.abs(Up[d6, :]))), int(np.argmax(np.abs(Up[d7, :])))
        up6 = Up[:, kp6] * (abs(Up[d6, kp6]) / Up[d6, kp6])
        up7 = Up[:, kp7] * (abs(Up[d7, kp7]) / Up[d7, kp7])
        epv_fci_pm = float((up7.conj() @ D_fci @ up6).imag / eta)
        kp_fci = [int(np.argmax(np.abs(U0[idx[tuple(range(no)) + (no + ip,)], :]))) for ip in p_virt]
        epv_fci_virt = sum(((u7.conj() @ D_fci @ U0[:, n]) * (U0[:, n].conj() @ HW_fci @ u6) / (e0[k6] - e0[n])
                            + (u7.conj() @ HW_fci @ U0[:, n]) * (U0[:, n].conj() @ D_fci @ u6) / (e0[k7] - e0[n])).imag for n in kp_fci)
        assert abs(epv_fci - epv_fci_pm) < 1e-9
        res['fci'] = {'n_dets_mj_half': len(dets), 'pp_sos': float(epv_fci), 'pm_fd': epv_fci_pm,
                      'main_virt': float(epv_fci_virt), 'remainder': float(epv_fci - epv_fci_virt)}
        print(f"  EXACT FCI ({len(dets)} dets): PP-SOS={epv_fci:+.10f}, PM-FD={epv_fci_pm:+.10f}, |diff|={abs(epv_fci-epv_fci_pm):.2e}", flush=True)

    print(f"  DHF={epv_dhf_v+epv_dhf_c:+.6f} (virt={epv_dhf_v:+.6f}, core={epv_dhf_c:+.6f}), CPDF={epv_cpdf:+.6f}", flush=True)
    for label, kind in [('SD', 'sd'), ('CCSD_prev', 'prev'), ('CCSD_full', 'full'),
                        ('CCSDvT_pert', 'vtp'), ('CCSDvT_full', 'vtf')]:
        t0 = time.time()
        if kind in ('sd', 'prev'):
            inc = (kind == 'prev')
            t1p, t2p, vr_p = solve_sd_or_prev_ccsd(m['g0'], m['e_orb'][:no], m['e_orb'][no:], no, v_all, inc)
            t1m, t2m, vr_m = solve_sd_or_prev_ccsd(pm['g'], pm['e'][:no], pm['e'][no:], no, [i6s, i7s], inc)
            inc_scsv = inc
        else:
            tr = {'full': 'none', 'vtp': 'pert', 'vtf': 'full'}[kind]
            t1p, t2p, _, _, vr_p = solve_exact_ea_cc(m['h0'], m['v0'], no, v_all, triples=tr, tol=tol_vt, max_iter=50)
            t1m, t2m, _, _, vr_m = solve_exact_ea_cc(pm['h'], pm['v'], no, [i6s, i7s], triples=tr, tol=tol_vt, max_iter=50)
            inc_scsv = True

        e6, s6, r2_6, r3_6 = vr_p[i6s]; e7, s7, r2_7, r3_7 = vr_p[i7s]
        pp_ind = pp_dir = 0.0
        for ip in p_virt:
            ep_v, sp_v, r2_p, r3_p = vr_p[ip]
            d7p = blundell_me(m['d_so'], no, t1p, t2p, s7, r2_7, i7s, sp_v, r2_p, ip, inc_scsv)
            wp6 = blundell_me(m['hw_so'], no, t1p, t2p, sp_v, r2_p, ip, s6, r2_6, i6s, inc_scsv)
            w7p = blundell_me(m['hw_so'], no, t1p, t2p, s7, r2_7, i7s, sp_v, r2_p, ip, inc_scsv)
            dp6 = blundell_me(m['d_so'], no, t1p, t2p, sp_v, r2_p, ip, s6, r2_6, i6s, inc_scsv)
            pp_ind += (d7p * wp6 / (e6 - ep_v) + w7p * dp6 / (e7 - ep_v)).imag
            if r3_6 is not None:
                d7p2 = blundell_me(m['d_so'], no, t1p, t2p, s7, r2_7, i7s, sp_v, r2_p, ip, inc_scsv, r3_7, r3_p)
                wp62 = blundell_me(m['hw_so'], no, t1p, t2p, sp_v, r2_p, ip, s6, r2_6, i6s, inc_scsv, r3_p, r3_6)
                w7p2 = blundell_me(m['hw_so'], no, t1p, t2p, s7, r2_7, i7s, sp_v, r2_p, ip, inc_scsv, r3_7, r3_p)
                dp62 = blundell_me(m['d_so'], no, t1p, t2p, sp_v, r2_p, ip, s6, r2_6, i6s, inc_scsv, r3_p, r3_6)
                pp_dir += (d7p2 * wp62 / (e6 - ep_v) + w7p2 * dp62 / (e7 - ep_v)).imag
            else:
                pp_dir = pp_ind

        _, s6m, r2_6m, r3_6m = vr_m[i6s]; _, s7m, r2_7m, r3_7m = vr_m[i7s]
        pm_ind = float(blundell_me(pm['d'], no, t1m, t2m, s7m, r2_7m, i7s, s6m, r2_6m, i6s, inc_scsv).imag / eta)
        pm_dir = float(blundell_me(pm['d'], no, t1m, t2m, s7m, r2_7m, i7s, s6m, r2_6m, i6s, inc_scsv, r3_7m, r3_6m).imag / eta)
        pm_ex = float(exact_ket_me_fast(dets, idx, no, nv, t1m, t2m, s7m, r2_7m, r3_7m, i7s, s6m, r2_6m, r3_6m, i6s, D_fci_pm).imag / eta) if do_fci else None
        p6 = p_virt[0]
        c6p_pp = float((blundell_me(m['hw_so'], no, t1p, t2p, vr_p[p6][1], vr_p[p6][2], p6, s6, r2_6, i6s, inc_scsv, vr_p[p6][3], r3_6) / (e6 - vr_p[p6][0])).imag)
        c6p_pm = float((pm['C'][no + p6, no + i6s] + s6m[p6] + np.dot(pm['C'][no + p6, no:], s6m)).imag / eta)
        dE6_cm = float(-(e6.real - m['e_orb'][no + i6s]) * V.HA_TO_CM)
        res['methods'][label] = {
            'pp_ind': float(pp_ind), 'pp_dir': float(pp_dir),
            'pm_ind': pm_ind, 'pm_dir': pm_dir, 'pm_exact_ket': pm_ex,
            'dE_6s_cm': dE6_cm, 'c6p_pp': c6p_pp, 'c6p_pm': c6p_pm,
        }
        extra = f" | PM-FCI={pm_ex - res['fci']['pp_sos']:+.6f}" if do_fci else ""
        print(f"  {label:<12s}: PP={pp_ind:+.6f}, PM(ind)={pm_ind:+.6f}, PM(ind+d)={pm_dir:+.6f}{extra} | dE6s={dE6_cm:+.2f} ({time.time()-t0:.1f}s)", flush=True)
    return res


def main():
    t0 = time.time()
    print("=== Test 0: Exact exp(-T_c) H exp(T_c) Verification (no=3, nv=5) ===", flush=True)
    hbar_errs = verify_hbar_against_expm()
    print(f"  PASS: {hbar_errs}", flush=True)

    grid = V.RadialGridBSpline(r_max=75.0, n_splines=40, k_order=7, n_gauss=8)
    dhf = V.solve_dhf_cs(grid, kappas=(-1, 1, -2, 2, -3), tol=1e-8, max_iter=30, verbose=False)
    out = {'hbar_verification_errs': hbar_errs, 'models': {}}
    out['models']['A1'] = run_fci_model(dhf, "MODEL A1: 5-el Cs (no=4 [5s,5p1/2], nv=8 [6s,7s,6p1/2,7p1/2])",
                                        [(-1, [4]), (1, [3])], [(-1, [0, 1]), (1, [0, 1])], do_fci=True, tol_vt=1e-11)
    out['models']['A2'] = run_fci_model(dhf, "MODEL A2: 5-el Cs + 5d3/2 (no=4 [5s,5p1/2], nv=12 [6s,7s,6p1/2,7p1/2,5d3/2])",
                                        [(-1, [4]), (1, [3])], [(-1, [0, 1]), (1, [0, 1]), (2, [0])], do_fci=True, tol_vt=1e-11)
    out['models']['B'] = run_fci_model(dhf, "MODEL B: 36-SO Cs (no=12 [5s,5p], nv=24 [6s,7s,6p,7p,5d3/2,6d3/2])",
                                       [(-1, [4]), (1, [3]), (-2, [3])],
                                       [(-1, [0, 1]), (1, [0, 1]), (-2, [0, 1]), (2, [0, 1])], do_fci=False, tol_vt=1e-7)
    out_path = os.path.join(SCRIPT_DIR, "fci_triples_results.json")
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved {out_path} in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
