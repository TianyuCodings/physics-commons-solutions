#!/usr/bin/env python3
"""
Standalone deterministic generator for Fixed-Projector Symmetric Correlated
Double-Krylov Finite-Temperature Lanczos Method (FTLM) on the girth-6 N=20
tilted torus L1=(4,2), L2=(-2,4) at J'/J = 0.79 across
T/J in [0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.75, 1.00].

Key algorithmic features:
  1. Exact dense numpy.linalg.eigh for nd = 0..4 (dim <= 969).
  2. Fixed unperturbed low-lying eigenspace U_low(H0) (computed by eigsh)
     with exact trace decomposition Tr(A(eps)) = sum_{v in U_low} <v|A(eps)|v>
     + dim_perp * E_{r perp U_low}[<r|A(eps)|r>], avoiding perturbed-projector
     discontinuities near degeneracies.
  3. Correlated R=16 orthogonal Rademacher-complex random vectors (seed 202607225)
     shared identically across H0 and all +-eps perturbations.
  4. Exact N=20 torus symmetry folding:
     - S_4-invariant perturbations (H0, V_perp, Q_dim, Q_sq, Q_dip, V_dip_iso):
       k in {0, 1} with weights {0: 1, 1: 4}.
     - In-plane DM perturbations (tVx_D, tVx_s, tVx_ns and pairs):
       k in {0, 1, 2} with weights {0: 1, 1: 2, 2: 2}, exact after +eps/-eps
       symmetrization because C_2 maps (k, +eps) <-> (-k, -eps).
  5. Leave-one-out jackknife standard errors across the R=16 correlated samples
     for all individual channels, gauge-basis combinations, and total material budgets.

Usage:
  python3 compute_finiteT_ftlm20.py --self-test
  python3 compute_finiteT_ftlm20.py --all --workers 40
  python3 compute_finiteT_ftlm20.py --assemble-only --stage1 s1.pkl --stage2 s2.pkl

Dependencies: Python 3 stdlib, numpy, scipy, and local verify.py.
Outputs: finiteT_ftlm20_data.json in the same directory as this script.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import sys
import json
import time
import pickle
import argparse
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
from scipy.sparse.linalg import eigsh

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import verify as vmod

T_LIST = [0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.75, 1.00]
BETAS = 1.0 / np.array(T_LIST, dtype=np.float64)
JP = 0.79
E_REF = -8.93
KEYS = ["Z", "mean_Pe", "mean_Pf", "S_Pe", "S_Pf", "S_Nz", "S_Nx"]
R_SAMPLES = 16
SEED = 202607225
M_HIGH = 65
M_MID = 55
EPS1 = 2e-4
EPS2 = 3e-3


# ==============================================================================
# 1. ROW-MAJOR DOUBLE-KRYLOV LANCZOS KERNEL
# ==============================================================================

def lanczos_fast(H_csr, v0, M):
    """M-step Hermitian Lanczos with row-major V (m, dim) and full two-pass reorthogonalization."""
    dim = H_csr.shape[0]
    m = min(M, dim)
    dtype = np.result_type(H_csr.dtype, v0.dtype)
    V = np.empty((m, dim), dtype=dtype)
    alphas = np.empty(m, dtype=np.float64)
    betas = np.empty(max(m - 1, 0), dtype=np.float64)

    q = v0.astype(dtype, copy=True)
    nrm = float(np.linalg.norm(q))
    if nrm < 1e-15:
        return np.zeros(0), np.zeros((0, 0), dtype=np.float64), np.zeros((0, dim), dtype=dtype)
    q /= nrm
    V[0] = q

    k_eff = m
    for j in range(m):
        vj = V[j]
        w = H_csr @ vj
        if j > 0:
            w -= betas[j - 1] * V[j - 1]
        a = float(np.real(np.vdot(vj, w)))
        alphas[j] = a
        w -= a * vj
        Vj = V[:j + 1]
        h = Vj.conj() @ w
        w -= h @ Vj
        h2 = Vj.conj() @ w
        w -= h2 @ Vj
        if j + 1 < m:
            b = float(np.linalg.norm(w))
            if b < 1e-13:
                k_eff = j + 1
                break
            betas[j] = b
            V[j + 1] = w / b

    alphas = alphas[:k_eff]
    betas = betas[:k_eff - 1]
    V = V[:k_eff]
    if k_eff == 1:
        evals, U_tri = alphas.copy(), np.ones((1, 1), dtype=np.float64)
    else:
        T_mat = np.diag(alphas) + np.diag(betas, 1) + np.diag(betas, -1)
        evals, U_tri = np.linalg.eigh(T_mat)
    return evals, U_tri, V


def kubo_kernel(eL, eR, betas, e_shift):
    EL = eL - e_shift
    ER = eR - e_shift
    dE = ER[None, :] - EL[:, None]
    out = np.empty((len(betas), len(eL), len(eR)), dtype=np.float64)
    for ti, b in enumerate(betas):
        wL = np.exp(-b * EL)
        wR = np.exp(-b * ER)
        x = b * dE
        sm = np.abs(x) < 1e-6
        out[ti] = np.where(
            sm,
            b * wL[:, None] * (1.0 - 0.5 * x + x**2 / 6.0 - x**3 / 24.0),
            (wL[:, None] - wR[None, :]) / np.where(sm, 1.0, dE),
        )
    return out


def make_nz_diag(sec, k, neel):
    reps = sec["k_data"][k]["reps"]
    dv = np.zeros(len(reps), dtype=np.float64)
    for i, sgn in enumerate(neel):
        dv += float(sgn) * np.where(((reps >> i) & 1) == 0, 0.5, -0.5)
    return dv


def eval_sample_fast(H_b, H_bp, Pe_csr, Pf_csr, Nz_diag, Np_csr, r_vec, M, betas, e_shift):
    """Double-Krylov single-vector estimator for Z, <Pe>, <Pf>, and Kubo S_Pe, S_Pf, S_Nz, S_Nx."""
    ev_r, U_r, V_r = lanczos_fast(H_b, r_vec, M)
    c_r = U_r[0, :]
    E_r = ev_r - e_shift
    c_r2 = c_r**2
    out = {"Z": np.array([float(np.sum(c_r2 * np.exp(-b * E_r))) for b in betas])}

    for oname, O_csr in (("Pe", Pe_csr), ("Pf", Pf_csr)):
        Or = O_csr @ r_vec
        psi_or = U_r.T @ (V_r.conj() @ Or)
        out[f"mean_{oname}"] = np.array([
            float(np.real(np.sum(c_r * np.exp(-b * E_r) * psi_or))) for b in betas
        ])
        nrm_o = float(np.linalg.norm(Or))
        if nrm_o < 1e-15:
            out[f"S_{oname}"] = np.zeros(len(betas))
            continue
        ev_o, U_o, V_o = lanczos_fast(H_b, Or / nrm_o, M)
        d_o = U_o[0, :]
        OVoT = O_csr @ V_o.T
        M_mat = U_r.T @ (V_r.conj() @ OVoT) @ U_o
        W_jl = np.real((c_r[:, None] * M_mat) * d_o[None, :]) * nrm_o
        K = kubo_kernel(ev_r, ev_o, betas, e_shift)
        out[f"S_{oname}"] = np.einsum("tjl,jl->t", K, W_jl)

    Nzr = Nz_diag * r_vec
    nrm_z = float(np.linalg.norm(Nzr))
    if nrm_z < 1e-15:
        out["S_Nz"] = np.zeros(len(betas))
    else:
        ev_z, U_z, V_z = lanczos_fast(H_b, Nzr / nrm_z, M)
        d_z = U_z[0, :]
        M_mat = U_r.T @ ((V_r.conj() * Nz_diag[None, :]) @ V_z.T) @ U_z
        W_jl = np.real((c_r[:, None] * M_mat) * d_z[None, :]) * nrm_z
        K = kubo_kernel(ev_r, ev_z, betas, e_shift)
        out["S_Nz"] = np.einsum("tjl,jl->t", K, W_jl)

    if Np_csr is not None and H_bp is not None:
        Npr = Np_csr @ r_vec
        nrm_n = float(np.linalg.norm(Npr))
        if nrm_n < 1e-15:
            out["S_Nx"] = np.zeros(len(betas))
        else:
            ev_n, U_n, V_n = lanczos_fast(H_bp, Npr / nrm_n, M)
            d_n = U_n[0, :]
            NpVrT = Np_csr @ V_r.T
            M_mat = U_r.T @ (NpVrT.conj().T @ V_n.T) @ U_n
            W_jl = np.real((c_r[:, None] * M_mat) * d_n[None, :]) * nrm_n
            K = kubo_kernel(ev_r, ev_n, betas, e_shift)
            out["S_Nx"] = np.einsum("tjl,jl->t", K, W_jl)
    else:
        out["S_Nx"] = np.zeros(len(betas))
    return out


# ==============================================================================
# 2. PARALLEL N=20 FTLM DRIVER
# ==============================================================================

_W = {}


def _init_w(basis_path):
    lat = vmod.build_ss_torus((4, 2), (-2, 4))
    perms, chars = vmod.build_translation_perms(lat)
    sectors = vmod.build_sz_momentum_bases(20, perms, chars, sz_max=None)
    terms = vmod.make_bond_terms(lat)
    with open(basis_path, "rb") as f:
        basis = pickle.load(f)
    _W.clear()
    _W.update({"sectors": sectors, "chars": chars, "neel": lat["neel_signs"],
               "terms": terms, "basis": basis})


def _run_vec_batch(job):
    lbl, k, nd, H_terms, kind, indices, M = job
    sectors, chars, neel, terms = _W["sectors"], _W["chars"], _W["neel"], _W["terms"]
    Hb = vmod.build_k_csr(sectors[nd], k, chars, *H_terms)
    Hbp = (vmod.build_k_csr(sectors[nd - 1], k, chars, *H_terms)
           if nd >= 1 and sectors[nd - 1]["k_data"][k]["dim"] > 0 else None)
    Pe = vmod.build_k_csr(sectors[nd], k, chars, *terms["Pe"])
    Pf = vmod.build_k_csr(sectors[nd], k, chars, *terms["Pf"])
    Nzd = make_nz_diag(sectors[nd], k, neel)
    Np = vmod.build_k_csr_Nplus(sectors[nd], sectors[nd - 1], k, chars, neel) if Hbp is not None else None

    if kind == "exact":
        ex_p = {key: np.zeros(len(T_LIST)) for key in KEYS}
        ev, U = np.linalg.eigh(Hb.toarray())
        E = ev - E_REF
        for ti, b in enumerate(BETAS):
            ex_p["Z"][ti] = float(np.sum(np.exp(-b * E)))
        K = kubo_kernel(ev, ev, BETAS, E_REF)
        for oname, O_csr in (("Pe", Pe), ("Pf", Pf)):
            Oe = U.conj().T @ (O_csr @ U)
            Osq = np.abs(Oe)**2
            dre = np.real(np.diag(Oe))
            for ti, b in enumerate(BETAS):
                ex_p[f"mean_{oname}"][ti] = float(np.sum(np.exp(-b * E) * dre))
                ex_p[f"S_{oname}"][ti] = float(np.sum(K[ti] * Osq))
        Nze = U.conj().T @ (Nzd[:, None] * U)
        Nzsq = np.abs(Nze)**2
        for ti in range(len(BETAS)):
            ex_p["S_Nz"][ti] = float(np.sum(K[ti] * Nzsq))
        if Hbp is not None:
            evp, Up = np.linalg.eigh(Hbp.toarray())
            Npsq = np.abs(Up.conj().T @ (Np @ U))**2
            Kp = kubo_kernel(evp, ev, BETAS, E_REF)
            for ti in range(len(BETAS)):
                ex_p["S_Nx"][ti] = float(np.sum(Kp[ti] * Npsq))
        return lbl, k, nd, "exact", None, ex_p

    _, U0, r_list = _W["basis"][(nd, k)]
    dim = sectors[nd]["k_data"][k]["dim"]
    dim_perp = dim - U0.shape[1]

    if kind == "low":
        acc = {key: np.zeros(len(T_LIST)) for key in KEYS}
        for c_idx in indices:
            s = eval_sample_fast(Hb, Hbp, Pe, Pf, Nzd, Np, U0[:, c_idx], M, BETAS, E_REF)
            for key in KEYS:
                acc[key] += s[key]
        return lbl, k, nd, "low", indices, acc
    else:
        res_list = []
        for r_idx in indices:
            s = eval_sample_fast(Hb, Hbp, Pe, Pf, Nzd, Np, r_list[r_idx], M, BETAS, E_REF)
            res_list.append((r_idx, {key: dim_perp * s[key] for key in KEYS}))
        return lbl, k, nd, "rand", indices, res_list


def ensure_basis(basis_path):
    if os.path.exists(basis_path):
        with open(basis_path, "rb") as f:
            return pickle.load(f)

    t0 = time.time()
    lat = vmod.build_ss_torus((4, 2), (-2, 4))
    perms, chars = vmod.build_translation_perms(lat)
    sectors = vmod.build_sz_momentum_bases(20, perms, chars, sz_max=None)
    terms = vmod.make_bond_terms(lat)
    H0 = vmod.combine_terms((1.0, terms["H_J"]), (JP, terms["H_Jp"]))

    pairs = {k: [j for j in range(5) if np.allclose(chars[j], np.conj(chars[k]))][0] for k in range(5)}
    assert pairs[1] != 2 and pairs[0] == 0

    rng = np.random.default_rng(SEED)
    n_low_cfg = {
        (10, 0): 8, (9, 0): 8, (8, 0): 4,
        (10, 1): 6, (9, 1): 6, (8, 1): 2,
        (10, 2): 6, (9, 2): 6, (8, 2): 2,
    }
    basis = {}
    for k in [0, 1, 2]:
        for nd in range(11):
            dim = sectors[nd]["k_data"][k]["dim"]
            if dim == 0:
                continue
            if nd <= 4:
                basis[(nd, k)] = ("exact", None, None)
            else:
                nl = n_low_cfg.get((nd, k), 0)
                if nl > 0:
                    H0_b = vmod.build_k_csr(sectors[nd], k, chars, *H0)
                    ev0, U0 = eigsh(H0_b, k=nl, which="SA", tol=1e-13)
                    U0 = U0[:, np.argsort(ev0)]
                else:
                    U0 = np.zeros((dim, 0), dtype=np.complex128 if k > 0 else np.float64)
                r_list = []
                for _ in range(R_SAMPLES):
                    v = rng.choice([-1.0, 1.0], size=dim) + 1j * rng.choice([-1.0, 1.0], size=dim)
                    if nl > 0:
                        v -= U0 @ (U0.conj().T @ v)
                        v -= U0 @ (U0.conj().T @ v)
                    v /= np.linalg.norm(v)
                    r_list.append(v)
                basis[(nd, k)] = ("ftlm", U0, r_list)
    with open(basis_path, "wb") as f:
        pickle.dump(basis, f)
    print(f"Built deterministic N=20 FTLM basis in {time.time()-t0:.1f}s -> {basis_path}", flush=True)
    return basis


def run_stage(stage, basis_path, out_path, max_workers=40):
    t0 = time.time()
    basis = ensure_basis(basis_path)
    lat = vmod.build_ss_torus((4, 2), (-2, 4))
    perms, chars = vmod.build_translation_perms(lat)
    sectors = vmod.build_sz_momentum_bases(20, perms, chars, sz_max=None)
    terms = vmod.make_bond_terms(lat)
    H0 = vmod.combine_terms((1.0, terms["H_J"]), (JP, terms["H_Jp"]))

    if stage == 1:
        perts = [
            ("H0",        H0,                                                       [0, 1, 2]),
            ("V_perp+",   vmod.combine_terms((1.0, H0), (+EPS2, terms["V_perp"])),  [0, 1]),
            ("V_perp-",   vmod.combine_terms((1.0, H0), (-EPS2, terms["V_perp"])),  [0, 1]),
            ("tVx_D+",    vmod.combine_terms((1.0, H0), (+EPS2, terms["tVx_D"])),   [0, 1, 2]),
            ("tVx_D-",    vmod.combine_terms((1.0, H0), (-EPS2, terms["tVx_D"])),   [0, 1, 2]),
            ("Q_dim+",    vmod.combine_terms((1.0, H0), (+EPS1, terms["Q_dim"])),   [0, 1]),
            ("Q_dim-",    vmod.combine_terms((1.0, H0), (-EPS1, terms["Q_dim"])),   [0, 1]),
            ("Q_sq+",     vmod.combine_terms((1.0, H0), (+EPS1, terms["Q_sq"])),    [0, 1]),
            ("Q_sq-",     vmod.combine_terms((1.0, H0), (-EPS1, terms["Q_sq"])),    [0, 1]),
            ("Q_dip+",    vmod.combine_terms((1.0, H0), (+EPS1, terms["Q_dip"])),   [0, 1]),
            ("Q_dip-",    vmod.combine_terms((1.0, H0), (-EPS1, terms["Q_dip"])),   [0, 1]),
            ("Vdip_iso+", vmod.combine_terms((1.0, H0), (+EPS1, terms["V_dip_iso"])), [0, 1]),
            ("Vdip_iso-", vmod.combine_terms((1.0, H0), (-EPS1, terms["V_dip_iso"])), [0, 1]),
        ]
    elif stage == 2:
        perts = [
            ("tVx_s+",    vmod.combine_terms((1.0, H0), (+EPS2, terms["tVx_s"])),   [0, 1, 2]),
            ("tVx_s-",    vmod.combine_terms((1.0, H0), (-EPS2, terms["tVx_s"])),   [0, 1, 2]),
            ("tVx_ns+",   vmod.combine_terms((1.0, H0), (+EPS2, terms["tVx_ns"])),  [0, 1, 2]),
            ("tVx_ns-",   vmod.combine_terms((1.0, H0), (-EPS2, terms["tVx_ns"])),  [0, 1, 2]),
            ("D+s+",      vmod.combine_terms((1.0, H0), (+EPS2, terms["tVx_D"]), (+EPS2, terms["tVx_s"])),  [0, 1, 2]),
            ("D+s-",      vmod.combine_terms((1.0, H0), (-EPS2, terms["tVx_D"]), (-EPS2, terms["tVx_s"])),  [0, 1, 2]),
            ("D+ns+",     vmod.combine_terms((1.0, H0), (+EPS2, terms["tVx_D"]), (+EPS2, terms["tVx_ns"])), [0, 1, 2]),
            ("D+ns-",     vmod.combine_terms((1.0, H0), (-EPS2, terms["tVx_D"]), (-EPS2, terms["tVx_ns"])), [0, 1, 2]),
            ("s+ns+",     vmod.combine_terms((1.0, H0), (+EPS2, terms["tVx_s"]), (+EPS2, terms["tVx_ns"])), [0, 1, 2]),
            ("s+ns-",     vmod.combine_terms((1.0, H0), (-EPS2, terms["tVx_s"]), (-EPS2, terms["tVx_ns"])), [0, 1, 2]),
        ]
    else:
        raise ValueError(stage)

    jobs = []
    for lbl, Ht, ks in perts:
        for k in ks:
            for nd in range(11):
                if sectors[nd]["k_data"][k]["dim"] == 0:
                    continue
                mode, U0, _ = basis[(nd, k)]
                if mode == "exact":
                    jobs.append((lbl, k, nd, Ht, "exact", None, 0))
                else:
                    M = M_HIGH if nd >= 8 else M_MID
                    nl = U0.shape[1]
                    if nl > 0:
                        for i in range(0, nl, 4):
                            jobs.append((lbl, k, nd, Ht, "low", list(range(i, min(i + 4, nl))), M))
                    bs = 4 if nd >= 8 else 8
                    for i in range(0, R_SAMPLES, bs):
                        jobs.append((lbl, k, nd, Ht, "rand", list(range(i, min(i + bs, R_SAMPLES))), M))

    print(f"Stage {stage}: launching {len(jobs)} tasks on {max_workers} workers...", flush=True)
    accum_ex, accum_sp = {}, {}
    ctx = mp.get_context("spawn")
    done = 0
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=ctx,
                             initializer=_init_w, initargs=(basis_path,)) as ex:
        futs = [ex.submit(_run_vec_batch, j) for j in jobs]
        for fut in as_completed(futs):
            lbl, k, nd, kind, _, payload = fut.result()
            key3 = (lbl, k, nd)
            if key3 not in accum_ex:
                accum_ex[key3] = {key: np.zeros(len(T_LIST)) for key in KEYS}
                accum_sp[key3] = [{key: np.zeros(len(T_LIST)) for key in KEYS} for _ in range(R_SAMPLES)]
            if kind in ("exact", "low"):
                for key in KEYS:
                    accum_ex[key3][key] += payload[key]
            else:
                for r_idx, d in payload:
                    for key in KEYS:
                        accum_sp[key3][r_idx][key] += d[key]
            done += 1
            if done % 100 == 0 or done == len(jobs):
                print(f"  Stage {stage}: {done}/{len(jobs)} ({time.time()-t0:.1f}s)", flush=True)

    result = {"T_LIST": T_LIST, "R_SAMPLES": R_SAMPLES, "EPS1": EPS1, "EPS2": EPS2,
              "accum_ex": accum_ex, "accum_sp": accum_sp}
    with open(out_path, "wb") as f:
        pickle.dump(result, f)
    print(f"Stage {stage} saved to {out_path} in {time.time()-t0:.1f}s.", flush=True)
    return result


# ==============================================================================
# 3. CORRELATED JACKKNIFE JSON ASSEMBLER
# ==============================================================================

def _jackknife(vals):
    """Leave-one-out jackknife (mean_full_sample_or_jk, se) over R samples; returns SE."""
    arr = np.asarray(vals, dtype=np.float64)
    R = arr.shape[0]
    m = np.mean(arr, axis=0)
    return np.sqrt((R - 1.0) / R * np.sum((arr - m)**2, axis=0))


def assemble_json(stage1_path, stage2_path, output_path):
    with open(stage1_path, "rb") as f:
        s1 = pickle.load(f)
    with open(stage2_path, "rb") as f:
        s2 = pickle.load(f)
    accum_ex = {**s1["accum_ex"], **s2["accum_ex"]}
    accum_sp = {**s1["accum_sp"], **s2["accum_sp"]}
    R = s1["R_SAMPLES"]
    e1, e2 = s1["EPS1"], s1["EPS2"]
    nT = len(T_LIST)

    def combine_traces(lbl, k_wts, subset):
        tot = {key: np.zeros(nT) for key in KEYS}
        inv_n = 1.0 / len(subset)
        for k, wk in k_wts.items():
            for nd in range(11):
                key3 = (lbl, k, nd)
                if key3 not in accum_ex:
                    continue
                wsz = 1.0 if nd == 10 else 2.0
                for key in KEYS:
                    w = wk * (1.0 if key == "S_Nx" else wsz)
                    v_sp = sum(accum_sp[key3][r][key] for r in subset) * inv_n
                    tot[key] += w * (accum_ex[key3][key] + v_sp)
        return tot

    def chi_from_tot(tot):
        Z = tot["Z"]
        return {
            "Pe": tot["S_Pe"] / Z - BETAS * (tot["mean_Pe"] / Z)**2,
            "Pf": tot["S_Pf"] / Z - BETAS * (tot["mean_Pf"] / Z)**2,
            "Nz": tot["S_Nz"] / Z,
            "Nx": tot["S_Nx"] / Z,
            "mean_Pe": tot["mean_Pe"] / Z,
        }

    def sym_chi(lbl_p, lbl_m, k_wts, subset):
        tp = combine_traces(lbl_p, k_wts, subset)
        tm = combine_traces(lbl_m, k_wts, subset)
        avg = {key: 0.5 * (tp[key] + tm[key]) for key in KEYS}
        return chi_from_tot(avg)

    kw_s4 = {0: 1.0, 1: 4.0}
    kw_ip = {0: 1.0, 1: 2.0, 2: 2.0}
    lin_map = [("Q_dim", "Q_dim"), ("Q_sq", "Q_sq"), ("Q_dip", "Q_dip"), ("V_dip_iso", "Vdip_iso")]
    dm_keys = ["perp*perp", "D*D", "s*s", "ns*ns", "D*s", "D*ns", "s*ns"]
    g_keys = [("perp", "perp"), ("D", "D"), ("Del", "Del"), ("D", "Del"), ("Sig", "Sig"), ("Del", "Sig"), ("D", "Sig")]
    mat_sets = [
        ("DM-1", (4.74, -0.25, -0.0973, +0.042, -0.057, "KSEA")),
        ("DM-2", (4.74, -0.25, -0.1800, +0.042, -0.057, "KSEA")),
        ("DM-3", (4.74, -0.35, -0.1000, +0.042, -0.057, "KSEA")),
        ("DM-5", (4.74,  0.00, -0.0973,  0.000,  0.000, "KSEA")),
    ]

    def eval_subset(subset):
        c0_s4 = chi_from_tot(combine_traces("H0", kw_s4, subset))
        c0_ip = chi_from_tot(combine_traces("H0", kw_ip, subset))
        lin = {}
        for out_k, pre in lin_map:
            cp = chi_from_tot(combine_traces(f"{pre}+", kw_s4, subset))
            cm = chi_from_tot(combine_traces(f"{pre}-", kw_s4, subset))
            lin[out_k] = {o: (cp[o] - cm[o]) / (2.0 * e1 * c0_s4[o]) for o in ("Pe", "Pf", "Nz", "Nx")}

        dm = {}
        c_vp = sym_chi("V_perp+", "V_perp-", kw_s4, subset)
        dm["perp*perp"] = {
            "Pe": (c_vp["Pe"] - c0_s4["Pe"]) / (e2**2 * c0_s4["Pe"]),
            "Pf": (c_vp["Pf"] - c0_s4["Pf"]) / (e2**2 * c0_s4["Pf"]),
            "Nxy": (c_vp["Nx"] - c0_s4["Nx"]) / (e2**2 * c0_s4["Nx"]),
            "Nz": (c_vp["Nz"] - c0_s4["Nz"]) / (e2**2 * c0_s4["Nz"]),
        }
        ip_single = {}
        for tag, pre in (("D", "tVx_D"), ("s", "tVx_s"), ("ns", "tVx_ns")):
            c_a = sym_chi(f"{pre}+", f"{pre}-", kw_ip, subset)
            ip_single[tag] = c_a
            da = {o: (c_a[o] - c0_ip[o]) / (e2**2 * c0_ip[o]) for o in ("Pe", "Pf", "Nz", "Nx")}
            dm[f"{tag}*{tag}"] = {
                "Pe": 2.0 * da["Pe"], "Pf": 2.0 * da["Pf"],
                "Nxy": da["Nz"] + da["Nx"], "Nz": 2.0 * da["Nx"],
            }
        for a, b, pre in (("D", "s", "D+s"), ("D", "ns", "D+ns"), ("s", "ns", "s+ns")):
            c_ab = sym_chi(f"{pre}+", f"{pre}-", kw_ip, subset)
            dab = {o: (c_ab[o] - ip_single[a][o] - ip_single[b][o] + c0_ip[o]) / (e2**2 * c0_ip[o])
                   for o in ("Pe", "Pf", "Nz", "Nx")}
            dm[f"{a}*{b}"] = {
                "Pe": 2.0 * dab["Pe"], "Pf": 2.0 * dab["Pf"],
                "Nxy": dab["Nz"] + dab["Nx"], "Nz": 2.0 * dab["Nx"],
            }
        return c0_s4, lin, dm

    full_sub = list(range(R))
    c0_full, lin_full, dm_full = eval_subset(full_sub)
    jk_res = [eval_subset([j for j in range(R) if j != r]) for r in range(R)]

    data_out = []
    for ti, T in enumerate(T_LIST):
        def mk_ds(lin_d, dm_d):
            return {
                "Jp": JP,
                "lin": {k: {o: float(lin_d[k][o][ti]) for o in ("Pe", "Pf", "Nz", "Nx")} for k in lin_d},
                "dm": {tuple(k.split("*")): {o: float(dm_d[k][o][ti]) for o in ("Pe", "Pf", "Nxy", "Nz")} for k in dm_d},
            }

        ds_full_t = mk_ds(lin_full, dm_full)
        ds_jk_t = [mk_ds(jr[1], jr[2]) for jr in jk_res]

        chi0_d = {o: float(c0_full[o][ti]) for o in ("Pe", "Pf", "Nz", "Nx")}
        chi0_se = {o: float(_jackknife([jr[0][o][ti] for jr in jk_res])) for o in ("Pe", "Pf", "Nz", "Nx")}
        mpe = float(c0_full["mean_Pe"][ti])
        mpe_se = float(_jackknife([jr[0]["mean_Pe"][ti] for jr in jk_res]))

        lin_d = {k: {o: float(lin_full[k][o][ti]) for o in ("Pe", "Pf", "Nz", "Nx")} for k in lin_full}
        lin_se = {k: {o: float(_jackknife([jr[1][k][o][ti] for jr in jk_res])) for o in ("Pe", "Pf", "Nz", "Nx")}
                  for k in lin_full}

        dm_d = {k: {o: float(dm_full[k][o][ti]) for o in ("Pe", "Pf", "Nxy", "Nz")} for k in dm_keys}
        dm_se = {k: {o: float(_jackknife([jr[2][k][o][ti] for jr in jk_res])) for o in ("Pe", "Pf", "Nxy", "Nz")}
                 for k in dm_keys}

        # Exact correlated jackknife SE on (D1, D2, D3) for all DM & gauge channels
        g_full = vmod.to_gauge_basis(ds_full_t["dm"])
        g_jks = [vmod.to_gauge_basis(d["dm"]) for d in ds_jk_t]
        gauge_d123_se = {}
        for gk in g_keys:
            kstr = f"{gk[0]}*{gk[1]}"
            arr = np.array([vmod.D123(gj[gk]) for gj in g_jks])
            se = _jackknife(arr)
            gauge_d123_se[kstr] = [float(se[0]), float(se[1]), float(se[2])]

        totals = {}
        for mname, margs in mat_sets:
            tot_f = vmod.eval_budget(ds_full_t, *margs)[3] * 1e3
            tot_j = np.array([vmod.eval_budget(dj, *margs)[3] * 1e3 for dj in ds_jk_t])
            se = _jackknife(tot_j)
            totals[mname] = {
                "D1": [float(tot_f[0]), float(se[0])],
                "D2": [float(tot_f[1]), float(se[1])],
                "D3": [float(tot_f[2]), float(se[2])],
            }

        data_out.append({
            "T": T,
            "chi0": chi0_d, "chi0_se": chi0_se,
            "mean_Pe": mpe, "mean_Pe_se": mpe_se,
            "lin": lin_d, "lin_se": lin_se,
            "dm": dm_d, "dm_se": dm_se,
            "gauge_D123_se": gauge_d123_se,
            "totals": totals,
        })

    payload = {
        "N": 20, "L1": [4, 2], "L2": [-2, 4], "Jp": JP,
        "R_samples": R, "seed": SEED, "M_high": M_HIGH, "M_mid": M_MID,
        "eps1": e1, "eps2": e2, "T_LIST": T_LIST, "data": data_out,
    }
    with open(output_path, "w") as f:
        json.dump(payload, f, indent=2)
    print(f"Assembled correlated jackknife N=20 FTLM JSON -> {output_path}", flush=True)


# ==============================================================================
# 4. FAST EXACT SELF-TEST ON N=8
# ==============================================================================

def self_test():
    """Verify lanczos_fast + eval_sample_fast reproduces exact dense N=8 trace to < 1e-12."""
    lat = vmod.build_ss_torus((2, 2), (-2, 2))
    perms, chars = vmod.build_translation_perms(lat)
    sectors = vmod.build_sz_momentum_bases(8, perms, chars, sz_max=None)
    terms = vmod.make_bond_terms(lat)
    H = vmod.combine_terms((1.0, terms["H_J"]), (0.79, terms["H_Jp"]), (0.05, terms["V_perp"]))
    H4 = vmod.build_k_csr(sectors[4], 0, chars, *H)
    H3 = vmod.build_k_csr(sectors[3], 0, chars, *H)
    Pe = vmod.build_k_csr(sectors[4], 0, chars, *terms["Pe"])
    Pf = vmod.build_k_csr(sectors[4], 0, chars, *terms["Pf"])
    Nzd = make_nz_diag(sectors[4], 0, lat["neel_signs"])
    Np = vmod.build_k_csr_Nplus(sectors[4], sectors[3], 0, chars, lat["neel_signs"])
    dim = H4.shape[0]

    # Exact dense trace
    ev, U = np.linalg.eigh(H4.toarray())
    ev3, U3 = np.linalg.eigh(H3.toarray())
    K4 = kubo_kernel(ev, ev, BETAS, -3.5)
    K34 = kubo_kernel(ev3, ev, BETAS, -3.5)
    ex = {
        "Z": np.array([float(np.sum(np.exp(-b * (ev + 3.5)))) for b in BETAS]),
        "S_Pe": np.einsum("tij,ij->t", K4, np.abs(U.conj().T @ (Pe @ U))**2),
        "S_Nz": np.einsum("tij,ij->t", K4, np.abs(U.conj().T @ (Nzd[:, None] * U))**2),
        "S_Nx": np.einsum("tij,ij->t", K34, np.abs(U3.conj().T @ (Np @ U))**2),
    }

    # Exact sum over full orthonormal basis using double-Krylov Lanczos (M = dim)
    acc = {k: np.zeros(len(BETAS)) for k in ex}
    for i in range(dim):
        e_i = np.zeros(dim, dtype=np.float64)
        e_i[i] = 1.0
        s = eval_sample_fast(H4, H3, Pe, Pf, Nzd, Np, e_i, dim, BETAS, -3.5)
        for k in ex:
            acc[k] += s[k]
    max_err = max(float(np.max(np.abs(acc[k] - ex[k]) / np.maximum(np.abs(ex[k]), 1.0))) for k in ex)
    print(f"Double-Krylov self-test on N=8 (nd=4, k=0, dim={dim}): max rel err = {max_err:.2e}")
    assert max_err < 1e-12
    print("SELF-TEST PASSED.")


def main():
    ap = argparse.ArgumentParser(description="Fixed-projector symmetric correlated FTLM on N=20.")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--stage", type=int, choices=[1, 2])
    ap.add_argument("--assemble-only", action="store_true")
    ap.add_argument("--workers", type=int, default=40)
    ap.add_argument("--workdir", type=str, default=SCRIPT_DIR)
    ap.add_argument("--stage1", type=str, default=None)
    ap.add_argument("--stage2", type=str, default=None)
    ap.add_argument("--output", type=str, default=os.path.join(SCRIPT_DIR, "finiteT_ftlm20_data.json"))
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return

    basis_path = os.path.join(args.workdir, "ftlm_N20_basis.pkl")
    s1_path = args.stage1 or os.path.join(args.workdir, "ftlm_N20_stage1.pkl")
    s2_path = args.stage2 or os.path.join(args.workdir, "ftlm_N20_stage2.pkl")

    if args.assemble_only:
        assemble_json(s1_path, s2_path, args.output)
        return
    if args.all:
        run_stage(1, basis_path, s1_path, args.workers)
        run_stage(2, basis_path, s2_path, args.workers)
        assemble_json(s1_path, s2_path, args.output)
        return
    if args.stage is not None:
        out_p = s1_path if args.stage == 1 else s2_path
        run_stage(args.stage, basis_path, out_p, args.workers)
        return
    ap.print_help()


if __name__ == "__main__":
    main()
