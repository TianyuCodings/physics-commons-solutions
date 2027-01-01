#!/usr/bin/env python3
"""
Standalone deterministic generator for exact full-spectrum finite-T ED on the
N=16 periodic torus L1=(4,0), L2=(0,4) at J'/J = 0.79 across
T/J in [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.75, 1.00].

Exploits:
  1. Exact C_2 spatial 180-deg rotation parity (+1/-1) on all (nd, k) blocks
     for C_2-even Hamiltonians (H0, Q_dim, Q_sq, Q_dip, Q_dip_nn, V_dip_iso,
     H_Jp, V_perp) and observables (Pe, Pf, Nz, N+), splitting max dim 3270 -> 1635.
  2. Exact C_2 * X (spatial 180-deg rotation times spin flip) parity in Sz=0
     (nd=8) for in-plane DM perturbations (tVx_D, tVx_s, tVx_ns and pairs),
     splitting max dim 3270 -> 1635 (Pe, Pf are C_2*X-even; Nz is C_2*X-odd).
  3. Exact S_4 equivalence of k=(pi,0) and k=(0,pi) for S_4-invariant perturbations.
  4. numpy.linalg.eigh (LAPACK evd divide-and-conquer) with 1 BLAS thread/worker.

Dependencies: Python 3 stdlib, numpy, scipy, and local verify.py.
Outputs: finiteT_ed16_data.json in the same directory as this script.
Runtime: ~18 min on 24 cores (strictly 1 BLAS thread per worker, < 4 GB RAM).
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import sys
import gc
import json
import time
import argparse
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
from scipy.sparse import coo_matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import verify as vmod

T_LIST = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.75, 1.00]
JP = 0.79
E_REF = -7.32


def build_c2_perm_16(lat):
    """Exact 180-deg spatial rotation C_2 = S_4^2: (x, y) -> (1 - x, 1 - y) mod torus."""
    N = lat["N"]
    perm = np.zeros(N, dtype=np.int32)
    for i, (x, y) in enumerate(lat["sites"]):
        perm[i] = lat["site_idx"][lat["wrap"](1 - x, 1 - y)]
    assert np.array_equal(perm[perm], np.arange(N))
    return perm


def build_involution_basis(sec, k, chars, perm, spin_flip=False, N=16):
    """Sparse orthogonal projectors Q_p, Q_m for involution C_2 (or C_2*X) on (nd, k)."""
    kd = sec["k_data"][k]
    dim = kd["dim"]
    if dim == 0:
        return coo_matrix((0, 0)), coo_matrix((0, 0))
    reps = kd["reps"]
    st = sec["st"]
    rep_of_st = sec["rep_of_st"]
    g_from_rep = sec["g_from_rep"]
    rep_to_k = kd["rep_to_k_pos"]
    chi_k = np.real(chars[k])
    assert np.max(np.abs(np.imag(chars[k]))) < 1e-12

    img = np.zeros(dim, dtype=np.uint32)
    for i in range(N):
        img |= ((reps >> i) & 1) << int(perm[i])
    if spin_flip:
        img ^= np.uint32((1 << N) - 1)

    st_pos = np.searchsorted(st, img)
    dst_k = rep_to_k[rep_of_st[st_pos]]
    assert np.all(dst_k >= 0)
    sgn = chi_k[g_from_rep[st_pos]]
    assert np.array_equal(dst_k[dst_k], np.arange(dim))
    assert np.allclose(sgn * sgn[dst_k], 1.0)

    r_p, c_p, d_p = [], [], []
    r_m, c_m, d_m = [], [], []
    col_p = col_m = 0
    inv_s2 = 1.0 / np.sqrt(2.0)
    for i in range(dim):
        j = int(dst_k[i])
        s = float(sgn[i])
        if j == i:
            if s > 0:
                r_p.append(i); c_p.append(col_p); d_p.append(1.0); col_p += 1
            else:
                r_m.append(i); c_m.append(col_m); d_m.append(1.0); col_m += 1
        elif i < j:
            r_p.extend([i, j]); c_p.extend([col_p, col_p]); d_p.extend([inv_s2, s * inv_s2]); col_p += 1
            r_m.extend([i, j]); c_m.extend([col_m, col_m]); d_m.extend([inv_s2, -s * inv_s2]); col_m += 1

    Qp = coo_matrix((d_p, (r_p, c_p)), shape=(dim, col_p), dtype=np.float64).tocsr()
    Qm = coo_matrix((d_m, (r_m, c_m)), shape=(dim, col_m), dtype=np.float64).tocsr()
    assert col_p + col_m == dim
    return Qp, Qm


def kubo_accum_same(ev, Osq_map, dre_map, betas, wt, S_O, mean_O):
    E = ev - E_REF
    dE = E[None, :] - E[:, None]
    for ti, b in enumerate(betas):
        w = np.exp(-b * E)
        for oname, dre in dre_map.items():
            mean_O[oname][ti] += wt * float(np.sum(w * dre))
        x = b * dE
        sm = np.abs(x) < 1e-6
        K = np.where(sm, b * w[:, None] * (1.0 - 0.5 * x + x**2 / 6.0 - x**3 / 24.0),
                     (w[:, None] - w[None, :]) / np.where(sm, 1.0, dE))
        for oname, Osq in Osq_map.items():
            S_O[oname][ti] += wt * float(np.sum(K * Osq))


def kubo_accum_pair(ev_L, ev_R, Msq, betas, wt, out_arr):
    EL = ev_L - E_REF
    ER = ev_R - E_REF
    dE = ER[None, :] - EL[:, None]
    for ti, b in enumerate(betas):
        wL = np.exp(-b * EL)
        wR = np.exp(-b * ER)
        x = b * dE
        sm = np.abs(x) < 1e-6
        K = np.where(sm, b * wL[:, None] * (1.0 - 0.5 * x + x**2 / 6.0 - x**3 / 24.0),
                     (wL[:, None] - wR[None, :]) / np.where(sm, 1.0, dE))
        out_arr[ti] += wt * float(np.sum(K * Msq))


_W = {}


def _init_w():
    lat = vmod.build_ss_torus((4, 0), (0, 4))
    perms, chars = vmod.build_translation_perms(lat)
    sectors = vmod.build_sz_momentum_bases(16, perms, chars, sz_max=None)
    terms = vmod.make_bond_terms(lat)
    c2_perm = build_c2_perm_16(lat)
    c2_proj = {}
    c2x_proj = {}
    for k in range(len(chars)):
        for nd in range(9):
            c2_proj[(nd, k)] = build_involution_basis(sectors[nd], k, chars, c2_perm, spin_flip=False, N=16)
        c2x_proj[k] = build_involution_basis(sectors[8], k, chars, c2_perm, spin_flip=True, N=16)
    O_dict = {"Pe": terms["Pe"], "Pf": terms["Pf"], "Nz": terms["Nz"]}
    _W.clear()
    _W.update({
        "sectors": sectors, "chars": chars, "neel": lat["neel_signs"],
        "O_dict": O_dict, "c2_proj": c2_proj, "c2x_proj": c2x_proj, "N": 16
    })


def _run_job(job):
    lbl, k, mode, H_terms, T_list = job
    sectors, chars, neel, O_dict = _W["sectors"], _W["chars"], _W["neel"], _W["O_dict"]
    betas = 1.0 / np.array(T_list, dtype=np.float64)
    n_T = len(T_list)
    half_N = 8

    Z = np.zeros(n_T)
    S_O = {o: np.zeros(n_T) for o in ["Pe", "Pf", "Nz", "Nx"]}
    mean_O = {o: np.zeros(n_T) for o in ["Pe", "Pf"]}

    if mode == "c2_even":
        prev_pm = None
        for nd in range(half_N + 1):
            dim = sectors[nd]["k_data"][k]["dim"]
            if dim == 0:
                prev_pm = None
                continue
            H_csr = vmod.build_k_csr(sectors[nd], k, chars, H_terms[0], H_terms[1])
            Qp, Qm = _W["c2_proj"][(nd, k)]
            cur_pm = []
            for Q in (Qp, Qm):
                if Q.shape[1] == 0:
                    cur_pm.append(None)
                    continue
                ev, U = np.linalg.eigh((Q.T @ (H_csr @ Q)).toarray())
                cur_pm.append((ev, U))
            del H_csr

            wt = 1.0 if nd == half_N else 2.0
            for blk in cur_pm:
                if blk is None:
                    continue
                E = blk[0] - E_REF
                for ti, b in enumerate(betas):
                    Z[ti] += wt * float(np.sum(np.exp(-b * E)))

            if nd >= 1 and prev_pm is not None:
                Np_csr = vmod.build_k_csr_Nplus(sectors[nd], sectors[nd - 1], k, chars, neel)
                Qp_d, Qm_d = _W["c2_proj"][(nd - 1, k)]
                for p_idx, (Q_s, Q_d) in enumerate([(Qp, Qp_d), (Qm, Qm_d)]):
                    if cur_pm[p_idx] is None or prev_pm[p_idx] is None:
                        continue
                    ev_s, U_s = cur_pm[p_idx]
                    ev_d, U_d = prev_pm[p_idx]
                    Npsq = np.abs(U_d.conj().T @ ((Q_d.T @ (Np_csr @ Q_s)) @ U_s))**2
                    kubo_accum_pair(ev_d, ev_s, Npsq, betas, 1.0, S_O["Nx"])
                    del Npsq
                del Np_csr
            prev_pm = None

            O_csrs = {on: vmod.build_k_csr(sectors[nd], k, chars, ot[0], ot[1]) for on, ot in O_dict.items()}
            for p_idx, Q in enumerate((Qp, Qm)):
                if cur_pm[p_idx] is None:
                    continue
                ev, U = cur_pm[p_idx]
                Osq_map, dre_map = {}, {}
                for oname, O_csr in O_csrs.items():
                    Oe = U.conj().T @ ((Q.T @ (O_csr @ Q)) @ U)
                    Osq_map[oname] = np.abs(Oe)**2
                    if oname in mean_O:
                        dre_map[oname] = np.real(np.diag(Oe))
                    del Oe
                kubo_accum_same(ev, Osq_map, dre_map, betas, wt, S_O, mean_O)
                del Osq_map, dre_map
            del O_csrs
            prev_pm = cur_pm if nd < half_N else None
            if nd == half_N:
                del cur_pm
                gc.collect()
        return lbl, k, Z, S_O, mean_O

    # mode == "inplane_dm": full eigh for nd=0..7, C_2*X split for nd=8 (3270 -> 1635 + 1635)
    prev_block = None
    for nd in range(half_N):
        dim = sectors[nd]["k_data"][k]["dim"]
        if dim == 0:
            prev_block = None
            continue
        ev, U = np.linalg.eigh(vmod.build_k_csr(sectors[nd], k, chars, H_terms[0], H_terms[1]).toarray())
        E = ev - E_REF
        wt = 2.0
        for ti, b in enumerate(betas):
            Z[ti] += wt * float(np.sum(np.exp(-b * E)))
        if nd >= 1 and prev_block is not None:
            ev_d, U_d = prev_block
            Np_csr = vmod.build_k_csr_Nplus(sectors[nd], sectors[nd - 1], k, chars, neel)
            Npsq = np.abs(U_d.conj().T @ (Np_csr @ U))**2
            del prev_block, U_d, Np_csr
            kubo_accum_pair(ev_d, ev, Npsq, betas, 1.0, S_O["Nx"])
            del ev_d, Npsq
        else:
            prev_block = None

        Osq_map, dre_map = {}, {}
        for oname, ot in O_dict.items():
            Om = vmod.build_k_csr(sectors[nd], k, chars, ot[0], ot[1])
            Oe = U.conj().T @ (Om @ U)
            Osq_map[oname] = np.abs(Oe)**2
            if oname in mean_O:
                dre_map[oname] = np.real(np.diag(Oe))
            del Oe
        kubo_accum_same(ev, Osq_map, dre_map, betas, wt, S_O, mean_O)
        del Osq_map, dre_map
        prev_block = (ev, U)

    # nd == 8 (Sz=0): split by C_2 * X
    H_csr = vmod.build_k_csr(sectors[8], k, chars, H_terms[0], H_terms[1])
    Qp, Qm = _W["c2x_proj"][k]
    ev_p, U_p = np.linalg.eigh((Qp.T @ (H_csr @ Qp)).toarray())
    ev_m, U_m = np.linalg.eigh((Qm.T @ (H_csr @ Qm)).toarray())
    del H_csr

    for ev_s in (ev_p, ev_m):
        E = ev_s - E_REF
        for ti, b in enumerate(betas):
            Z[ti] += float(np.sum(np.exp(-b * E)))

    if prev_block is not None:
        ev_d, U_d = prev_block
        Np_csr = vmod.build_k_csr_Nplus(sectors[8], sectors[7], k, chars, neel)
        for Q_s, ev_s, U_s in [(Qp, ev_p, U_p), (Qm, ev_m, U_m)]:
            Npsq = np.abs(U_d.conj().T @ ((Np_csr @ Q_s) @ U_s))**2
            kubo_accum_pair(ev_d, ev_s, Npsq, betas, 1.0, S_O["Nx"])
            del Npsq
        del prev_block, ev_d, U_d, Np_csr

    for oname in ("Pe", "Pf"):
        O_csr = vmod.build_k_csr(sectors[8], k, chars, *O_dict[oname])
        for Q_s, ev_s, U_s in [(Qp, ev_p, U_p), (Qm, ev_m, U_m)]:
            Oe = U_s.conj().T @ ((Q_s.T @ (O_csr @ Q_s)) @ U_s)
            kubo_accum_same(ev_s, {oname: np.abs(Oe)**2}, {oname: np.real(np.diag(Oe))}, betas, 1.0, S_O, mean_O)
            del Oe
        del O_csr

    Nz_csr = vmod.build_k_csr(sectors[8], k, chars, *O_dict["Nz"])
    Nz_pm = U_p.conj().T @ ((Qp.T @ (Nz_csr @ Qm)) @ U_m)
    kubo_accum_pair(ev_p, ev_m, np.abs(Nz_pm)**2, betas, 2.0, S_O["Nz"])
    del Nz_csr, Nz_pm, ev_p, U_p, ev_m, U_m
    gc.collect()
    return lbl, k, Z, S_O, mean_O


def main():
    ap = argparse.ArgumentParser(description="Exact full-spectrum finite-T ED on N=16.")
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--output", type=str, default=os.path.join(SCRIPT_DIR, "finiteT_ed16_data.json"))
    args = ap.parse_args()

    t0 = time.time()
    lat = vmod.build_ss_torus((4, 0), (0, 4))
    perms, chars = vmod.build_translation_perms(lat)
    terms = vmod.make_bond_terms(lat)

    sectors = vmod.build_sz_momentum_bases(16, perms, chars, sz_max=None)
    c2_perm = build_c2_perm_16(lat)
    H0 = vmod.combine_terms((1.0, terms["H_J"]), (JP, terms["H_Jp"]))
    Qp8, Qm8 = build_involution_basis(sectors[8], 0, chars, c2_perm, spin_flip=False, N=16)
    Qp8x, Qm8x = build_involution_basis(sectors[8], 0, chars, c2_perm, spin_flip=True, N=16)
    H_vp = vmod.build_k_csr(sectors[8], 0, chars, *vmod.combine_terms((1.0, H0), (0.05, terms["V_perp"])))
    H_dx = vmod.build_k_csr(sectors[8], 0, chars, *vmod.combine_terms((1.0, H0), (0.05, terms["tVx_D"])))
    Nz_8 = vmod.build_k_csr(sectors[8], 0, chars, *terms["Nz"])
    Pe_8 = vmod.build_k_csr(sectors[8], 0, chars, *terms["Pe"])
    err_c2 = float(np.max(np.abs((Qp8.T @ (H_vp @ Qm8)).toarray())))
    err_c2x = float(np.max(np.abs((Qp8x.T @ (H_dx @ Qm8x)).toarray())))
    err_pe_x = float(np.max(np.abs((Qp8x.T @ (Pe_8 @ Qm8x)).toarray())))
    err_nz_x = float(np.max(np.abs((Qp8x.T @ (Nz_8 @ Qp8x)).toarray())))
    print(f"Symmetry checks (dim 3270 -> {Qp8.shape[1]}+{Qm8.shape[1]}): "
          f"C2={err_c2:.1e}, C2X={err_c2x:.1e}, Pe={err_pe_x:.1e}, Nz={err_nz_x:.1e}", flush=True)
    assert max(err_c2, err_c2x, err_pe_x, err_nz_x) < 1e-13
    del sectors, H_vp, H_dx, Nz_8, Pe_8

    k_pi0 = [k for k in range(len(chars)) if abs(np.real(chars[k, 1]) + np.real(chars[k, 2])) < 1e-6]
    k_keep_s4 = [k for k in range(len(chars)) if k != k_pi0[1]]
    k_wt_s4 = {k: (2.0 if k == k_pi0[0] else 1.0) for k in k_keep_s4}

    eps1, eps2 = 2e-4, 2e-3
    lin_names = ["Q_dim", "Q_sq", "Q_dip", "Q_dip_nn", "V_dip_iso", "H_Jp"]
    dm_pairs = [("tVx_D", "tVx_s"), ("tVx_D", "tVx_ns"), ("tVx_s", "tVx_ns")]

    s4_perts = [("H0", H0)]
    for vn in lin_names:
        s4_perts.append((f"lin+_{vn}", vmod.combine_terms((1.0, H0), (+eps1, terms[vn]))))
        s4_perts.append((f"lin-_{vn}", vmod.combine_terms((1.0, H0), (-eps1, terms[vn]))))
    s4_perts.append(("dm_V_perp", vmod.combine_terms((1.0, H0), (eps2, terms["V_perp"]))))

    inplane_perts = []
    for dn in ["tVx_D", "tVx_s", "tVx_ns"]:
        inplane_perts.append((f"dm_{dn}", vmod.combine_terms((1.0, H0), (eps2, terms[dn]))))
    for a, b in dm_pairs:
        inplane_perts.append((f"dm_{a}+{b}", vmod.combine_terms((1.0, H0), (eps2, terms[a]), (eps2, terms[b]))))

    jobs = []
    for lbl, Ht in s4_perts:
        for k in k_keep_s4:
            jobs.append((lbl, k, "c2_even", Ht, T_LIST))
    for lbl, Ht in inplane_perts:
        for k in range(len(chars)):
            jobs.append((lbl, k, "inplane_dm", Ht, T_LIST))

    print(f"Launching {len(jobs)} jobs ({args.workers} workers x 1 BLAS thread)...", flush=True)
    raw_k = {}
    ctx = mp.get_context("spawn")
    done = 0
    with ProcessPoolExecutor(max_workers=args.workers, mp_context=ctx, initializer=_init_w) as ex:
        futs = [ex.submit(_run_job, j) for j in jobs]
        for fut in as_completed(futs):
            lbl, k, Z, S_O, mean_O = fut.result()
            raw_k[(lbl, k)] = (Z, S_O, mean_O)
            done += 1
            if done % 10 == 0 or done == len(jobs):
                print(f"  Completed {done}/{len(jobs)} jobs ({time.time()-t0:.1f}s)", flush=True)

    betas = 1.0 / np.array(T_LIST, dtype=np.float64)
    chi_by_lbl, Z_by_lbl = {}, {}
    all_lbls = [lbl for lbl, _ in s4_perts] + [lbl for lbl, _ in inplane_perts]
    s4_set = {lbl for lbl, _ in s4_perts}
    for lbl in all_lbls:
        Z = np.zeros(len(T_LIST))
        S_O = {o: np.zeros(len(T_LIST)) for o in ["Pe", "Pf", "Nz", "Nx"]}
        m_O = {o: np.zeros(len(T_LIST)) for o in ["Pe", "Pf"]}
        if lbl in s4_set:
            for k in k_keep_s4:
                w = k_wt_s4[k]
                zk, sk, mk = raw_k[(lbl, k)]
                Z += w * zk
                for o in S_O:
                    S_O[o] += w * sk[o]
                for o in m_O:
                    m_O[o] += w * mk[o]
        else:
            for k in range(len(chars)):
                zk, sk, mk = raw_k[(lbl, k)]
                Z += zk
                for o in S_O:
                    S_O[o] += sk[o]
                for o in m_O:
                    m_O[o] += mk[o]
        chi = {o: S_O[o] / Z for o in S_O}
        for o in m_O:
            chi[o] -= betas * (m_O[o] / Z)**2
        chi_by_lbl[lbl] = chi
        Z_by_lbl[lbl] = Z

    data_out = []
    chi0 = chi_by_lbl["H0"]
    nmap = {"tVx_D": "D", "tVx_s": "s", "tVx_ns": "ns"}
    for ti, T in enumerate(T_LIST):
        c0 = {k: float(chi0[k][ti]) for k in chi0}
        su2 = abs(c0["Nz"] - c0["Nx"]) / c0["Nz"]
        assert su2 < 1e-11, f"SU2 err {su2} at T={T}"
        lin_res = {}
        for vn in lin_names:
            cp, cm = chi_by_lbl[f"lin+_{vn}"], chi_by_lbl[f"lin-_{vn}"]
            lin_res[vn] = {k: float((cp[k][ti] - cm[k][ti]) / (2.0 * eps1 * c0[k])) for k in c0}
        dm_hess = {}
        c_p = {k: float((chi_by_lbl["dm_V_perp"][k][ti] - c0[k]) / (eps2**2 * c0[k])) for k in c0}
        dm_hess["perp*perp"] = {"Pe": c_p["Pe"], "Pf": c_p["Pf"], "Nxy": c_p["Nx"], "Nz": c_p["Nz"]}
        for tn, pn in nmap.items():
            ca = {k: float((chi_by_lbl[f"dm_{tn}"][k][ti] - c0[k]) / (eps2**2 * c0[k])) for k in c0}
            dm_hess[f"{pn}*{pn}"] = {"Pe": 2.0 * ca["Pe"], "Pf": 2.0 * ca["Pf"], "Nxy": ca["Nz"] + ca["Nx"], "Nz": 2.0 * ca["Nx"]}
        for ta, tb in dm_pairs:
            pa, pb = nmap[ta], nmap[tb]
            ca = {k: float((chi_by_lbl[f"dm_{ta}+{tb}"][k][ti] - chi_by_lbl[f"dm_{ta}"][k][ti]
                            - chi_by_lbl[f"dm_{tb}"][k][ti] + c0[k]) / (eps2**2 * c0[k])) for k in c0}
            dm_hess[f"{pa}*{pb}"] = {"Pe": 2.0 * ca["Pe"], "Pf": 2.0 * ca["Pf"], "Nxy": ca["Nz"] + ca["Nx"], "Nz": 2.0 * ca["Nx"]}
        data_out.append({"T": T, "Z": float(Z_by_lbl["H0"][ti]), "chi0": c0, "lin": lin_res, "dm": dm_hess})

    payload = {
        "N": 16, "L1": [4, 0], "L2": [0, 4], "Jp": JP,
        "T_LIST": T_LIST, "data": data_out,
    }
    with open(args.output, "w") as f:
        json.dump(payload, f, indent=2)
    print(f"Saved exact N=16 finite-T ED data to {args.output} in {time.time()-t0:.1f}s.", flush=True)


if __name__ == "__main__":
    main()
