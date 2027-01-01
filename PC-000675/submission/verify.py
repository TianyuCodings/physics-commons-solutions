#!/usr/bin/env python3
"""
Self-contained, 100% offline verification script for PC-000675 (revision):
  Specific-heat exponent discrepancy at the helium-4 lambda transition.

Requirements: Python 3 standard library + numpy + scipy only (no network calls).
Reads the deposited APS EPAPS flight table LPE_Cp_040803.TXT (E-PRBMDO-68-041341)
located in the same directory as this script (safe to run from /tmp or any cwd),
verifies its exact SHA-1 digest, reproduces every numerical result in SOLUTION.md
and CHANGES.md, and asserts all core quantitative findings.
"""
from concurrent.futures import ProcessPoolExecutor
import hashlib
import os
import time

# Prevent BLAS/OpenMP thread oversubscription inside worker processes
for _env_k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_k, "1")

import numpy as np
from scipy.optimize import least_squares, minimize_scalar

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "LPE_Cp_040803.TXT")
EXPECTED_SHA1 = "291cdb300dd08155a364b25d9b51dc1dd5fdece0"

TL = 2.1768  # K, reference lambda temperature of LPE_Cp_040803.TXT
# Published 3D O(2) theoretical benchmarks:
# Chester et al., JHEP 06 (2020) 142 (arXiv:1912.03324, Table 1):
#   Delta_s = 1.51136(22) => nu = 0.671754(99), alpha_CB_exact = -0.015262(298)
#   Rounded Liu (2026) convention: nu = 0.67175(10) => alpha_CB = -0.01525(30)
ALPHA_CB = 2.0 - 3.0 * 0.67175
ALPHA_CB_EXACT = 2.0 - 3.0 / (3.0 - 1.51136)
ALPHA_CB_ERR = 3.0 * 0.00010
# Hasenbusch, PRB 112, 184512 (2025) (arXiv:2507.19265):
#   y_t = 1/nu = 1.48872(5) => alpha_MC = -0.015154(68)
ALPHA_MC = 2.0 - 3.0 / 1.48872
ALPHA_MC_ERR = 3.0 * 0.00005 / (1.48872 ** 2)
# Isotropic next-to-leading O(2) scaling correction (Campostrini et al. 2006 / Liu 2026):
#   omega_2 = 1.8(2) => Delta_2 = omega_2 * nu = 1.21
DELTA_2_ISO = 1.21

# ==============================================================================
# FAST MODULE-LEVEL DATA LOAD & DETERMINISTIC PAIRING (safe for worker processes)
# ==============================================================================
assert os.path.isfile(DATA_PATH), f"Missing required raw data file: {DATA_PATH}"
with open(DATA_PATH, "rb") as _fh:
    _epaps_bytes = _fh.read()
SHA1 = hashlib.sha1(_epaps_bytes).hexdigest()
assert SHA1 == EXPECTED_SHA1, f"SHA-1 mismatch: {SHA1} != {EXPECTED_SHA1}"

raw = np.loadtxt(DATA_PATH, skiprows=1)
assert raw.shape == (1723, 3), f"Unexpected shape {raw.shape}"
dT_all, Cp_all, sig_all = raw.T
assert np.all(np.diff(dT_all) > 0), "dT column must be strictly increasing"

t_all = dT_all / TL
m_win = (np.abs(t_all) > 5e-10) & (np.abs(t_all) < 1e-2)
dT, Cp, sig, t = dT_all[m_win], Cp_all[m_win], sig_all[m_win], t_all[m_win]
N = len(t)
assert N == 1720 and int(np.sum(dT < 0)) == 1345 and int(np.sum(dT > 0)) == 375


def pair_exact_components(dT_in, Cp_in, sig_in):
    """
    Deterministic, sensor-ID-free dual-HRT pulse pairing via exact maximum-cardinality,
    minimum-cost matching on small connected proximity components.
    Returns pairs ordered as (iq, ino) with sig[iq]/Cp[iq] <= sig[ino]/Cp[ino],
    plus the list of unpaired singleton indices.
    """
    n = len(dT_in)
    used = set()
    pairs_out = []
    for side in (-1, +1):
        idxs = np.where(np.sign(dT_in) == side)[0]
        cands = []
        for a in range(len(idxs)):
            i = idxs[a]
            absT = abs(dT_in[i]) * 1e9
            dt_lim = (0.8 if absT < 92 else
                      6.6 if absT < 250 else
                      10.0 if absT < 15000 else
                      15.0 if absT < 800000 else 250.0)
            sr_lim = 4.0 if absT > 1e6 else (1.5 if absT < 92 else 1.8)
            for b in range(a + 1, min(len(idxs), a + 16)):
                j = idxs[b]
                ddt = abs(dT_in[j] - dT_in[i]) * 1e9
                if ddt > dt_lim:
                    break
                sr = max(sig_in[i] / Cp_in[i], sig_in[j] / Cp_in[j]) / min(
                    sig_in[i] / Cp_in[i], sig_in[j] / Cp_in[j]
                )
                if sr > sr_lim:
                    continue
                dt_sc = (0.2 if absT < 92 else
                         3.5 if absT < 15000 else
                         5.0 if absT < 800000 else 40.0)
                z_cp = abs(Cp_in[i] - Cp_in[j]) / np.hypot(sig_in[i], sig_in[j])
                score = (ddt / dt_sc) ** 2 + 0.5 * (np.log(sr) / 0.25) ** 2 + (
                    1.5 * z_cp ** 2 if 92 <= absT < 15000 else 0.0
                )
                cands.append((score, i, j))
        cands.sort()
        adj, edge_w = {}, {}
        for sc, i, j in cands:
            adj.setdefault(i, []).append(j)
            adj.setdefault(j, []).append(i)
            edge_w[(min(i, j), max(i, j))] = sc
        vis = set()
        for u in list(adj.keys()):
            if u in vis:
                continue
            comp, stack = [], [u]
            vis.add(u)
            while stack:
                x = stack.pop()
                comp.append(x)
                for y in adj[x]:
                    if y not in vis:
                        vis.add(y)
                        stack.append(y)
            if len(comp) == 2:
                i, j = comp[0], comp[1]
                used.add(i); used.add(j)
                pairs_out.append((i, j) if sig_in[i] / Cp_in[i] <= sig_in[j] / Cp_in[j] else (j, i))
            elif len(comp) <= 10:
                comp.sort()
                best_m = (0, 1e18, [])

                def bt(rem, cur_p, cur_w):
                    nonlocal best_m
                    if len(cur_p) > best_m[0] or (len(cur_p) == best_m[0] and cur_w < best_m[1]):
                        best_m = (len(cur_p), cur_w, list(cur_p))
                    if len(cur_p) + len(rem) // 2 < best_m[0] or not rem:
                        return
                    v0, rest = rem[0], rem[1:]
                    for k, v1 in enumerate(rest):
                        e = (min(v0, v1), max(v0, v1))
                        if e in edge_w:
                            bt(rest[:k] + rest[k + 1:], cur_p + [(v0, v1)], cur_w + edge_w[e])
                    bt(rest, cur_p, cur_w)

                bt(comp, [], 0.0)
                for i, j in best_m[2]:
                    used.add(i); used.add(j)
                    pairs_out.append((i, j) if sig_in[i] / Cp_in[i] <= sig_in[j] / Cp_in[j] else (j, i))
            else:
                ec = [(edge_w[(min(i, j), max(i, j))], i, j) for i in comp for j in adj[i] if i < j]
                ec.sort()
                for _, i, j in ec:
                    if i in used or j in used:
                        continue
                    used.add(i); used.add(j)
                    pairs_out.append((i, j) if sig_in[i] / Cp_in[i] <= sig_in[j] / Cp_in[j] else (j, i))
    pairs_out.sort(key=lambda p: dT_in[p[0]])
    return pairs_out, [i for i in range(n) if i not in used]


pairs, singles = pair_exact_components(dT, Cp, sig)
iq_arr = np.array([p[0] for p in pairs], dtype=int)
ino_arr = np.array([p[1] for p in pairs], dtype=int)
singles_arr = np.array(singles, dtype=int)
pair_to_k = {p: k for k, p in enumerate(pairs)}
assert len(pairs) == 793 and len(singles) == 134
assert 119 in singles and abs(dT[119] * 1e6 - (-11.53901)) < 1e-4

seg1 = [(iq, ino) for iq, ino in pairs if dT[iq] <= -709e-6]
seg2 = [(iq, ino) for iq, ino in pairs if -709e-6 < dT[iq] < -13e-6]
seg3 = [(121, 120), (123, 122), (125, 124), (127, 126), (129, 128), (131, 130)]
trackA = [(137, 136), (141, 140), (147, 146), (153, 152), (161, 160), (175, 173), (185, 184)]
trackB = [(132, 133), (134, 135), (138, 139), (145, 144), (151, 150), (159, 158), (169, 168), (181, 180), (191, 190)]
trackC = [(143, 142), (149, 148), (155, 154), (174, 172), (187, 186)]
trackD = [(157, 156), (163, 162), (165, 164), (167, 166), (171, 170), (177, 176), (179, 178), (183, 182), (189, 188), (193, 192)]

all4 = trackA + trackB + trackC + trackD
iq_4 = np.array([p[0] for p in all4], dtype=int)
in_4 = np.array([p[1] for p in all4], dtype=int)
tr_id = np.array([0] * len(trackA) + [1] * len(trackB) + [2] * len(trackC) + [3] * len(trackD))
x0_q = np.log(np.abs(dT[iq_4]) * 1e6)
x0_n = np.log(np.abs(dT[in_4]) * 1e6)
ta_idx = np.array(sorted([x for p in trackA for x in p]), dtype=int)
tb_idx = np.array(sorted([x for p in trackB for x in p]), dtype=int)
tc_idx = np.array(sorted([x for p in trackC for x in p]), dtype=int)
td_idx = np.array(sorted([x for p in trackD for x in p]), dtype=int)
t4_list = [ta_idx, tb_idx, tc_idx, td_idx]

dTl_lo = float(t[t < 0].max() * TL * 1e9 + 0.02)
dTl_hi = float(t[t > 0].min() * TL * 1e9 - 0.02)


def fit_tcol_quad(track_list):
    rows, y = [], []
    for gi, pl in enumerate(track_list):
        for iq, ino in pl:
            Tu = dT[iq] * 1e6
            tnq = (dT[ino] - dT[iq]) * 1e9
            r = [0.0] * len(track_list) + [Tu, 0.5 * Tu ** 2]
            r[gi] = 1.0
            rows.append(r); y.append(tnq)
    X, y = np.array(rows), np.array(y)
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    res = y - X @ beta
    s2 = float(res @ res) / (len(y) - X.shape[1])
    cov = s2 * np.linalg.inv(X.T @ X)
    return (-beta[-2] * 1e-3, -beta[-1] * 1e-3,
            np.sqrt(cov[-2, -2]) * 1e-3, np.sqrt(cov[-1, -1]) * 1e-3,
            float(np.sqrt(np.mean(res ** 2))))


d0_all, d1_all, se0_all, se1_all, rms_q = fit_tcol_quad([seg3, trackB, trackC, trackD])
d0_noC, d1_noC, se0_noC, se1_noC, _ = fit_tcol_quad([seg3, trackB, trackD])

s2_pairs = [(iq, ino) for iq, ino in pairs if -13e-6 < dT[iq] <= -92e-9]
s2_deltas = np.array([d0_all + d1_all * (dT[iq] * 1e6) for iq, _ in s2_pairs])


def data_logjac(lam):
    """Exact log|det d(Cp_corr)/d(Cp_obs)| for cross-lambda observed-data evidence."""
    return float(-np.sum(np.log(1.0 + lam * s2_deltas)) - np.sum(np.log(1.0 - (1.0 - lam) * s2_deltas)))


def apply_tcal(Cp_in, lam=1.0, d0=d0_all, d1=d1_all, include_pos=False):
    out = Cp_in.copy()
    for iq, ino in pairs:
        TuK = dT[iq] * 1e6
        if (-13.0 < TuK <= -0.092) or (include_pos and 0.092 <= TuK < 13.0):
            delta = d0 + d1 * TuK
            out[ino] /= (1.0 + lam * delta)
            out[iq] /= (1.0 - (1.0 - lam) * delta)
    return out


Cp_q1 = apply_tcal(Cp, 1.0)
Cp_q05 = apply_tcal(Cp, 0.5)
Cp_q0 = apply_tcal(Cp, 0.0)


def blind_4track_np_test(Cp_u, rval=0.695, sep_qn=False, need_3track=True):
    """
    Exact simultaneous 4-track quadratic LRT via 1D variable projection over each
    track's temperature offset dt in [-60, 60] nK (exact linear projection for the
    polynomial coefficients; 13-point global scan + Brent refinement).
    Supports scalar or per-pair vector rval of length 31.
    """
    rvec = np.broadcast_to(np.asarray(rval, dtype=float), (len(all4),))
    inv_s = 1.0 / np.sqrt(1.0 - rvec ** 2)
    sq, sn = sig[iq_4], sig[in_4]
    bq = Cp_u[iq_4] / sq
    bn = Cp_u[in_4] / sn
    b_w = np.concatenate([bq, (bn - rvec * bq) * inv_s])
    ones = np.ones(len(all4))

    def c2_at(xq, xn):
        Aq = np.column_stack([ones, xq, xq * xq]) / sq[:, None]
        An = np.column_stack([ones, xn, xn * xn]) / sn[:, None]
        if sep_qn:
            Z0 = np.zeros_like(Aq)
            A_w = np.vstack([np.hstack([Aq, Z0]),
                             np.hstack([-rvec[:, None] * Aq * inv_s[:, None], An * inv_s[:, None]])])
        else:
            A_w = np.vstack([Aq, (An - rvec[:, None] * Aq) * inv_s[:, None]])
        p = np.linalg.solve(A_w.T @ A_w, A_w.T @ b_w)
        r = b_w - A_w @ p
        return float(r @ r), p

    c_null, p0_poly = c2_at(x0_q, x0_n)
    Zs = np.empty(4)
    dTs = np.empty(4)
    grid = np.linspace(-60.0, 60.0, 13)
    for j in range(4):
        mj = (tr_id == j)
        dTq_j = dT[iq_4[mj]]
        dTn_j = dT[in_4[mj]]

        def obj(dt):
            xq = x0_q.copy(); xn = x0_n.copy()
            xq[mj] = np.log(np.abs(dTq_j - dt * 1e-9) * 1e6)
            xn[mj] = np.log(np.abs(dTn_j - dt * 1e-9) * 1e6)
            return c2_at(xq, xn)[0]

        vals = [obj(g) for g in grid]
        k0 = int(np.argmin(vals))
        lo = grid[max(0, k0 - 1)]
        hi = grid[min(12, k0 + 1)]
        res = minimize_scalar(obj, bounds=(lo, hi), method="bounded", options={"xatol": 1e-9})
        Zs[j] = np.sqrt(max(0.0, c_null - float(res.fun)))
        dTs[j] = float(res.x)

    c3 = np.nan
    if need_3track:
        def res3(p):
            dts = p[-3:]
            dt_arr = np.zeros(len(all4))
            for m, tid in enumerate((0, 2, 3)):
                dt_arr[tr_id == tid] = dts[m]
            xq = np.log(np.abs(dT[iq_4] - dt_arr * 1e-9) * 1e6)
            xn = np.log(np.abs(dT[in_4] - dt_arr * 1e-9) * 1e6)
            pq, pn = (p[:3], p[3:6]) if sep_qn else (p[:3], p[:3])
            zq = (Cp_u[iq_4] - (pq[0] + pq[1] * xq + pq[2] * xq ** 2)) / sq
            zn = (Cp_u[in_4] - (pn[0] + pn[1] * xn + pn[2] * xn ** 2)) / sn
            return np.concatenate([zq, (zn - rvec * zq) * inv_s])

        r3 = least_squares(res3, np.concatenate([p0_poly, [0.0, -15.0, 0.0]]),
                           xtol=1e-11, ftol=1e-11, gtol=1e-11)
        c3 = float(np.sum(r3.fun ** 2))
    return c_null, Zs, dTs, c3


def whiten(M, sig_u, p_iq, p_ino, rv):
    is1d = (M.ndim == 1)
    A = M[:, None] if is1d else M.copy()
    W = A / sig_u[:, None]
    if len(p_iq) > 0 and np.any(rv != 0):
        inv_s = 1.0 / np.sqrt(1.0 - rv ** 2)
        W[p_ino] = (W[p_ino] - rv[:, None] * W[p_iq]) * inv_s[:, None]
    return W[:, 0] if is1d else W


def fit_m0(t_u, Cp_u, sig_u, alpha_fixed=None, Delta=0.529):
    names = ([] if alpha_fixed is not None else ["alpha"]) + ["Pm", "Pp", "B", "am", "bm"]

    def res(p):
        q = dict(zip(names, p))
        a = alpha_fixed if alpha_fixed is not None else q["alpha"]
        lo = np.real(t_u) < 0
        x = np.where(lo, -t_u, t_u)
        xa = x ** (-a)
        Wm = 1.0 + q["am"] * x ** Delta + q["bm"] * x ** (2.0 * Delta)
        pred = np.where(lo, q["Pm"] * xa * Wm, q["Pp"] * xa) + q["B"]
        return (pred - Cp_u) / sig_u

    def jac(p):
        h = 1e-30
        out = np.empty((len(t_u), len(p)))
        for k in range(len(p)):
            pc = p.astype(complex); pc[k] += 1j * h
            out[:, k] = np.imag(res(pc)) / h
        return out

    a0 = -0.0127 if alpha_fixed is None else alpha_fixed
    P0 = 5.65 / a0
    init = dict(alpha=a0, Pm=P0, Pp=P0 * 1.053, B=-P0 + 15.0, am=-0.016, bm=0.33)
    p0 = np.array([init[n] for n in names])
    r = least_squares(res, p0, jac=jac, method="lm", x_scale="jac",
                      xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=30000)
    J = r.jac; nrm = np.linalg.norm(J, axis=0); Jn = J / nrm
    cov = np.linalg.inv(Jn.T @ Jn) / np.outer(nrm, nrm)
    err = dict(zip(names, np.sqrt(np.clip(np.diag(cov), 0, None))))
    return dict(p=dict(zip(names, r.x)), err=err, chi2=float(np.sum(r.fun ** 2)), dof=len(t_u) - len(names))


def fit_m1_dual(t_u, Cp_u, sig_u, p_iq, p_ino, rv, alpha_fixed=None, birge=1.0,
                priors="liu_nat", sL=None, sA2=None, Delta=0.530,
                track_idx_list=None, track_tau=None, trackC_scale_idx=None, add_omega2=False,
                dTl_prior=True, tol=1e-13, warm_starts=None):
    nu = len(t_u)
    has_r = (len(p_iq) > 0) and np.any(rv != 0)
    inv_s = (1.0 / np.sqrt(1.0 - rv ** 2)) if has_r else None
    sb = sig_u * np.sqrt(birge)
    yw = whiten(Cp_u, sb, p_iq, p_ino, rv)

    tmasks, tnames = [], []
    if track_idx_list is not None:
        for k, idx_arr in enumerate(track_idx_list):
            m = np.zeros(nu); m[idx_arr] = 1.0
            tmasks.append(m); tnames.append(f"dT_tr{k}")
    has_sc = (trackC_scale_idx is not None)
    sc_mask = np.zeros(nu)
    if has_sc:
        sc_mask[trackC_scale_idx] = 1.0

    def vp_seed(al, ev, dv):
        tt = t_u - dv * 1e-9 / TL
        lo = tt < 0; x = np.abs(tt); xa = x ** (-al); z = np.zeros_like(t_u)
        g = xa * (1.0 + ev * tt)
        A = np.column_stack([
            np.where(lo, g, z), np.where(lo, g * x ** Delta, z), np.where(lo, g * x ** (2 * Delta), z),
            np.where(lo, z, g), np.where(lo, z, g * x ** Delta), np.where(lo, z, g * x ** (2 * Delta)),
            np.ones_like(t_u), tt
        ])
        Aw = whiten(A, sb, p_iq, p_ino, rv)
        rows_p, y_p = [], []
        P_est = 5.65 / al; B_est = -P_est + 15.0
        if priors == "liu_nat":
            for ci, sc in [(1, 3 * abs(P_est)), (2, 3 * abs(P_est)), (4, 3 * abs(P_est)),
                           (5, 3 * abs(P_est)), (7, abs(B_est))]:
                rr = np.zeros(8); rr[ci] = 1.0 / sc; rows_p.append(rr); y_p.append(0.0)
        elif priors == "pole_free":
            sc2 = sA2 if sA2 is not None else 200.0
            for ci, sc in [(1, 60.0), (2, sc2), (4, 60.0), (5, sc2), (7, abs(B_est))]:
                rr = np.zeros(8); rr[ci] = 1.0 / sc; rows_p.append(rr); y_p.append(0.0)
        if sL is not None:
            rr = np.zeros(8); rr[0] = ev / sL; rr[7] = 1.0 / sL; rows_p.append(rr); y_p.append(0.0)
        Ap, yp = (np.vstack([Aw] + rows_p), np.concatenate([yw, y_p])) if rows_p else (Aw, yw)
        nrm = np.linalg.norm(Ap, axis=0); nrm[nrm == 0] = 1.0
        c = np.linalg.lstsq(Ap / nrm, yp, rcond=None)[0] / nrm
        r = Ap @ c - yp
        c2 = (float(r @ r) + ((dv / 1.0) ** 2 if dTl_prior else 0.0)
              + ((ev / 3.0) ** 2 if priors in ("liu_nat", "pole_free") else 0.0))
        return c2, c

    names = (([] if alpha_fixed is not None else ["alpha"])
             + ["Pm", "Pp", "B", "am", "bm", "ap", "bp", "e", "E", "dTl"]
             + tnames + (["epsC"] if has_sc else []) + (["cm2"] if add_omega2 else []))
    idx_map = {nm: k for k, nm in enumerate(names)}
    n_p = len(names)

    def res_exact(p):
        q = dict(zip(names, p))
        a = alpha_fixed if alpha_fixed is not None else q["alpha"]
        tt = t_u - q["dTl"] * 1e-9 / TL
        for k, tn in enumerate(tnames):
            tt = tt - q[tn] * 1e-9 / TL * tmasks[k]
        lo = np.real(tt) < 0; x = np.where(lo, -tt, tt); xa = x ** (-a)
        Wm = (1.0 + q["am"] * x ** Delta + q["bm"] * x ** (2 * Delta)
              + (q["cm2"] * x ** DELTA_2_ISO if add_omega2 else 0.0))
        Wp = 1.0 + q["ap"] * x ** Delta + q["bp"] * x ** (2 * Delta)
        pred = np.where(lo, q["Pm"] * xa * Wm * (1.0 + q["e"] * tt),
                            q["Pp"] * xa * Wp * (1.0 + q["e"] * tt)) + q["B"] + q["E"] * tt
        if has_sc:
            pred = pred * (1.0 + q["epsC"] * sc_mask)
        w = (pred - Cp_u) / sb
        if has_r:
            w = w.copy()
            w[p_ino] = (w[p_ino] - rv * w[p_iq]) * inv_s
        pr = [q["dTl"] / 1.0] if dTl_prior else []
        if priors == "liu_nat":
            pr += [q["am"] / 3.0, q["bm"] / 3.0, q["ap"] / 3.0, q["bp"] / 3.0, q["e"] / 3.0, q["E"] / q["B"]]
            if add_omega2:
                pr.append(q["cm2"] / 3.0)
        elif priors == "pole_free":
            sc2 = sA2 if sA2 is not None else 200.0
            pr += [(q["am"] * q["Pm"]) / 60.0, (q["bm"] * q["Pm"]) / sc2,
                   (q["ap"] * q["Pp"]) / 60.0, (q["bp"] * q["Pp"]) / sc2, q["e"] / 3.0, q["E"] / q["B"]]
            if add_omega2:
                pr.append((q["cm2"] * q["Pm"]) / sc2)
        if sL is not None:
            pr.append((q["E"] + q["e"] * q["Pm"]) / sL)
        if track_tau is not None:
            for tn in tnames:
                pr.append(q[tn] / track_tau)
        return np.concatenate([w, np.array(pr)]) if pr else w

    def jac_cs(p):
        h = 1e-30
        out = np.empty((len(res_exact(p)), n_p))
        for k in range(n_p):
            pc = p.astype(complex); pc[k] += 1j * h
            out[:, k] = np.imag(res_exact(pc)) / h
        return out

    def jac_analytic(p):
        q = dict(zip(names, p))
        a = alpha_fixed if alpha_fixed is not None else q["alpha"]
        tt = t_u - q["dTl"] * 1e-9 / TL
        for k, tn in enumerate(tnames):
            tt = tt - q[tn] * 1e-9 / TL * tmasks[k]
        lo = tt < 0; sgn = np.where(lo, -1.0, 1.0); x = np.where(lo, -tt, tt)
        xa = x ** (-a); xD = x ** Delta; x2D = xD * xD
        xD2 = (x ** DELTA_2_ISO) if add_omega2 else None
        Wm = 1.0 + q["am"] * xD + q["bm"] * x2D + (q["cm2"] * xD2 if add_omega2 else 0.0)
        Wp = 1.0 + q["ap"] * xD + q["bp"] * x2D
        Pside = np.where(lo, q["Pm"], q["Pp"]); Wside = np.where(lo, Wm, Wp)
        g = 1.0 + q["e"] * tt; S = Pside * xa * Wside * g
        f0 = S + q["B"] + q["E"] * tt
        Msc = (1.0 + q["epsC"] * sc_mask) if has_sc else 1.0

        dWm_dx = (Delta * q["am"] * xD + 2.0 * Delta * q["bm"] * x2D
                  + (DELTA_2_ISO * q["cm2"] * xD2 if add_omega2 else 0.0)) / x
        dWp_dx = (Delta * q["ap"] * xD + 2.0 * Delta * q["bp"] * x2D) / x
        df0_dtt = sgn * Pside * xa * g * (-a * Wside / x + np.where(lo, dWm_dx, dWp_dx)) + q["e"] * Pside * xa * Wside + q["E"]
        dt_fac = -1e-9 / TL

        Jd = np.zeros((nu, n_p))
        if alpha_fixed is None:
            Jd[:, idx_map["alpha"]] = -S * np.log(x)
        Jd[:, idx_map["Pm"]] = np.where(lo, xa * Wm * g, 0.0)
        Jd[:, idx_map["Pp"]] = np.where(lo, 0.0, xa * Wp * g)
        Jd[:, idx_map["B"]] = 1.0
        Jd[:, idx_map["am"]] = np.where(lo, q["Pm"] * xa * xD * g, 0.0)
        Jd[:, idx_map["bm"]] = np.where(lo, q["Pm"] * xa * x2D * g, 0.0)
        Jd[:, idx_map["ap"]] = np.where(lo, 0.0, q["Pp"] * xa * xD * g)
        Jd[:, idx_map["bp"]] = np.where(lo, 0.0, q["Pp"] * xa * x2D * g)
        Jd[:, idx_map["e"]] = Pside * xa * Wside * tt
        Jd[:, idx_map["E"]] = tt
        Jd[:, idx_map["dTl"]] = df0_dtt * dt_fac
        for k, tn in enumerate(tnames):
            Jd[:, idx_map[tn]] = df0_dtt * dt_fac * tmasks[k]
        if add_omega2:
            Jd[:, idx_map["cm2"]] = np.where(lo, q["Pm"] * xa * xD2 * g, 0.0)
        if has_sc:
            Jd *= Msc[:, None]
            Jd[:, idx_map["epsC"]] = f0 * sc_mask

        Jw = Jd / sb[:, None]
        if has_r:
            Jw[p_ino] = (Jw[p_ino] - rv[:, None] * Jw[p_iq]) * inv_s[:, None]

        pr_rows = []
        if dTl_prior:
            r0 = np.zeros(n_p); r0[idx_map["dTl"]] = 1.0; pr_rows.append(r0)
        if priors == "liu_nat":
            for nm in ("am", "bm", "ap", "bp", "e"):
                rr = np.zeros(n_p); rr[idx_map[nm]] = 1.0 / 3.0; pr_rows.append(rr)
            rr = np.zeros(n_p); rr[idx_map["E"]] = 1.0 / q["B"]; rr[idx_map["B"]] = -q["E"] / (q["B"] ** 2); pr_rows.append(rr)
            if add_omega2:
                rr = np.zeros(n_p); rr[idx_map["cm2"]] = 1.0 / 3.0; pr_rows.append(rr)
        elif priors == "pole_free":
            sc2 = sA2 if sA2 is not None else 200.0
            for c_nm, p_nm, sc in (("am", "Pm", 60.0), ("bm", "Pm", sc2), ("ap", "Pp", 60.0), ("bp", "Pp", sc2)):
                rr = np.zeros(n_p); rr[idx_map[c_nm]] = q[p_nm] / sc; rr[idx_map[p_nm]] = q[c_nm] / sc; pr_rows.append(rr)
            rr = np.zeros(n_p); rr[idx_map["e"]] = 1.0 / 3.0; pr_rows.append(rr)
            rr = np.zeros(n_p); rr[idx_map["E"]] = 1.0 / q["B"]; rr[idx_map["B"]] = -q["E"] / (q["B"] ** 2); pr_rows.append(rr)
            if add_omega2:
                rr = np.zeros(n_p); rr[idx_map["cm2"]] = q["Pm"] / sc2; rr[idx_map["Pm"]] = q["cm2"] / sc2; pr_rows.append(rr)
        if sL is not None:
            rr = np.zeros(n_p); rr[idx_map["E"]] = 1.0 / sL; rr[idx_map["e"]] = q["Pm"] / sL; rr[idx_map["Pm"]] = q["e"] / sL; pr_rows.append(rr)
        if track_tau is not None:
            for tn in tnames:
                rr = np.zeros(n_p); rr[idx_map[tn]] = 1.0 / track_tau; pr_rows.append(rr)
        return np.vstack([Jw, np.array(pr_rows)]) if pr_rows else Jw

    lb = np.full(n_p, -np.inf); ub = np.full(n_p, np.inf)
    kd = idx_map["dTl"]; lb[kd], ub[kd] = dTl_lo, dTl_hi
    if "alpha" in idx_map:
        ka = idx_map["alpha"]; lb[ka], ub[ka] = -0.030, -0.002
    for tn in tnames:
        lb[idx_map[tn]], ub[idx_map[tn]] = -60.0, 60.0

    p0_list = []
    if warm_starts is not None:
        for sd_w in warm_starts:
            p0_list.append(np.clip(np.array([sd_w[n] for n in names]), lb + 1e-9, ub - 1e-9))
    else:
        a_starts = [alpha_fixed] if alpha_fixed is not None else [-0.0150, -0.0135, -0.0118]
        e_branches = ([-15.0, -3.0, -0.5], [1.5, 3.5, 8.0]) if priors == "none" else ([-2.5, -0.7], [1.5, 3.0])
        starts = []
        for branch_es in e_branches:
            best_b = None
            for av in a_starts:
                for ev in branch_es:
                    c2, lin = vp_seed(av, ev, -0.2)
                    if best_b is None or c2 < best_b[0]:
                        best_b = (c2, av, ev, -0.2, lin)
            starts.append(best_b)
            if alpha_fixed is None:
                av2 = -0.0148 if branch_es[0] < 0 else -0.0122
                ev2 = -0.8 if branch_es[0] < 0 else 2.5
                c2, lin = vp_seed(av2, ev2, -0.2)
                starts.append((c2, av2, ev2, -0.2, lin))
            elif priors == "none":
                for ev2 in (-15.0, 2.5):
                    c2, lin = vp_seed(alpha_fixed, ev2, -0.2)
                    starts.append((c2, alpha_fixed, ev2, -0.2, lin))
        for _, av, ev, dv, lin in starts:
            Pm, Qam, Qbm, Pp, Qap, Qbp, Bv, Ev = lin
            sd = dict(alpha=av, Pm=Pm, Pp=Pp, B=Bv, am=Qam / Pm, bm=Qbm / Pm,
                      ap=Qap / Pp, bp=Qbp / Pp, e=ev, E=Ev, dTl=dv, epsC=0.0015, cm2=0.0)
            for tn in tnames:
                sd[tn] = 0.0
            if len(tnames) == 1:
                sd[tnames[0]] = -14.0
            p0_list.append(np.clip(np.array([sd[n] for n in names]), lb + 1e-9, ub - 1e-9))

    if not getattr(fit_m1_dual, "_jac_checked", False) and len(p0_list) > 0:
        assert np.allclose(jac_analytic(p0_list[0]), jac_cs(p0_list[0]), rtol=1e-10, atol=1e-10), "Analytic Jacobian mismatch!"
        fit_m1_dual._jac_checked = True

    best = None; branch_sols = {}
    for p0 in p0_list:
        r = least_squares(res_exact, p0, jac=jac_analytic, bounds=(lb, ub), x_scale="jac",
                          xtol=tol, ftol=tol, gtol=tol, max_nfev=15000)
        if best is None or r.cost < best.cost:
            best = r
        br = "neg" if r.x[idx_map["e"]] < 0.5 else "pos"
        if br not in branch_sols or r.cost < branch_sols[br].cost:
            branch_sols[br] = r

    def pack(r):
        q = dict(zip(names, r.x))
        J = r.jac; nrm = np.linalg.norm(J, axis=0); nrm[nrm == 0] = 1.0
        Jn = J / nrm
        cov = np.linalg.inv(Jn.T @ Jn) / np.outer(nrm, nrm)
        err = dict(zip(names, np.sqrt(np.clip(np.diag(cov), 0, None))))
        sign, logdet = np.linalg.slogdet(J.T @ J)
        return dict(p=q, err=err, chi2_tot=float(np.sum(r.fun ** 2)), chi2_dat=float(np.sum(r.fun[:nu] ** 2)),
                    dof=nu - len(names), logdet=float(logdet) if sign > 0 else np.nan, wres=r.fun[:nu])

    out = pack(best)
    out["branches"] = {k: pack(v) for k, v in branch_sols.items()}
    return out


def prior_lognorm(q, priors="liu_nat", sL=None):
    """
    Exact parameter-dependent log prior normalization 0.5 * ln det(Lambda_prior)
    for Laplace evidence in (Pm, Pp, B, am, bm, ap, bp, e, E, dTl) coordinates:
      - liu_nat (no sL): E|B ~ N(0, B^2) => -ln|B|
      - liu_nat + sL:    bivariate Gaussian on (e, E) => 0.5 ln(1/(9B^2) + 1/(9 sL^2) + Pm^2/(B^2 sL^2))
      - pole_free + sL:  A1=a*P, A2=b*P Jacobian +2 ln|Pm| + 2 ln|Pp| plus bivariate (e, E) norm
    """
    B = abs(q["B"]); Pm = abs(q["Pm"]); Pp = abs(q["Pp"])
    if priors == "liu_nat":
        if sL is None:
            return float(-np.log(B))
        det_eE = 1.0 / (9.0 * B * B) + 1.0 / (9.0 * sL * sL) + (Pm * Pm) / (B * B * sL * sL)
        return float(0.5 * np.log(det_eE))
    if priors == "pole_free":
        det_eE = (1.0 / (9.0 * B * B) if sL is None
                  else 1.0 / (9.0 * B * B) + 1.0 / (9.0 * sL * sL) + (Pm * Pm) / (B * B * sL * sL))
        return float(2.0 * np.log(Pm) + 2.0 * np.log(Pp) + 0.5 * np.log(det_eE))
    return 0.0


def exact_lnB(Cp_u, rv, tlist=None, use_birge=True, birge_in=None, priors="liu_nat",
              sL=None, sA2=None, lam_for_jac=None):
    """
    Exact bimodal-safe 1D profile-integrated Bayes factor across the full width-0.020
    uniform prior domain [-0.022, -0.002] (26 grid points, zero boundary truncation),
    including exact parameter-dependent prior normalization and (for unscaled cross-lambda
    comparisons) the exact observed-data transformation Jacobian.
    """
    if use_birge:
        if birge_in is not None:
            b = birge_in
        else:
            fb = fit_m1_dual(t, Cp_u, sig, iq_arr, ino_arr, rv, birge=1.0, priors=priors,
                             sL=None, sA2=sA2, track_idx_list=tlist)
            b = max(1.0, fb["chi2_dat"] / fb["dof"])
    else:
        b = 1.0
    a_grid = np.linspace(-0.022, -0.002, 26)
    prev_ws = [None]
    grid_ws = {}
    dj = data_logjac(lam_for_jac) if (lam_for_jac is not None and not use_birge) else 0.0

    def log_Z_at(ath, use_ws=False, ws_override=None):
        ws = (ws_override if ws_override is not None
              else (prev_ws[0] if (use_ws and prev_ws[0] is not None and len(prev_ws[0]) >= 2) else None))
        fa = fit_m1_dual(t, Cp_u, sig, iq_arr, ino_arr, rv, alpha_fixed=ath, birge=b,
                         priors=priors, sL=sL, sA2=sA2, track_idx_list=tlist, tol=1e-11, warm_starts=ws)
        if use_ws and len(fa["branches"]) >= 2:
            prev_ws[0] = [sol["p"] for sol in fa["branches"].values()]
            grid_ws[ath] = prev_ws[0]
        uniq = []
        for sol in sorted(fa["branches"].values(), key=lambda x: x["chi2_tot"]):
            if all(abs(sol["p"]["e"] - u["p"]["e"]) > 1.0 for u in uniq):
                uniq.append(sol)
        lterms = np.array([
            -0.5 * u["chi2_tot"] - 0.5 * u["logdet"] + prior_lognorm(u["p"], priors, sL)
            for u in uniq
        ])
        m = float(np.max(lterms))
        return m + float(np.log(np.sum(np.exp(lterms - m)))) + dj

    log_w = np.array([log_Z_at(av, use_ws=True) for av in a_grid])
    m0 = float(np.max(log_w))
    log_Z_free = m0 + float(np.log(np.trapezoid(np.exp(log_w - m0), a_grid))) - np.log(0.02)

    def nearest_ws(target_a):
        if not grid_ws:
            return None
        ak = min(grid_ws.keys(), key=lambda av: abs(av - target_a))
        return grid_ws[ak]

    log_Z_cb = log_Z_at(ALPHA_CB, ws_override=nearest_ws(ALPHA_CB))
    log_Z_mc = log_Z_at(ALPHA_MC, ws_override=nearest_ws(ALPHA_MC))
    p_a = np.exp(log_w - m0)
    p_a /= np.trapezoid(p_a, a_grid)
    amean = float(np.trapezoid(a_grid * p_a, a_grid))
    astd = float(np.sqrt(np.trapezoid((a_grid - amean) ** 2 * p_a, a_grid)))
    ltail = float(p_a[0] / np.max(p_a))
    rtail = float(p_a[-1] / np.max(p_a))
    assert ltail < 1e-3 and rtail < 1e-3, f"Posterior truncated at grid boundary: ({ltail:.4f}, {rtail:.4f})"
    return dict(b=b, log_Z_free=log_Z_free, log_Z_cb=log_Z_cb, log_Z_mc=log_Z_mc,
                lnB_cb=log_Z_cb - log_Z_free, lnB_mc=log_Z_mc - log_Z_free,
                amean=amean, astd=astd, ltail=ltail, rtail=rtail)


def _lnB_worker(args):
    Cp_u, rv, tlist, ub, b_in, priors, sL, sA2, lam_jac = args
    return exact_lnB(Cp_u, rv, tlist=tlist, use_birge=ub, birge_in=b_in,
                     priors=priors, sL=sL, sA2=sA2, lam_for_jac=lam_jac)


def draw_noise_vec(rng, b_scale, r_vec):
    eps = np.zeros(N)
    sb = np.sqrt(b_scale)
    z1 = rng.standard_normal(len(pairs))
    z2 = rng.standard_normal(len(pairs))
    eps[iq_arr] = sig[iq_arr] * sb * z1
    eps[ino_arr] = sig[ino_arr] * sb * (r_vec * z1 + np.sqrt(1.0 - r_vec ** 2) * z2)
    eps[singles_arr] = sig[singles_arr] * sb * rng.standard_normal(len(singles_arr))
    return eps


def _np_mc_chunk(args):
    seed_base, count, Cp_base, b_noise, r_vec, r_all4 = args
    out = np.empty(count)
    for k in range(count):
        rng = np.random.default_rng(seed_base + k)
        Cp_sim = Cp_base + draw_noise_vec(rng, b_noise, r_vec)
        _, zs_s, _, _ = blind_4track_np_test(Cp_sim, rval=r_all4, sep_qn=False, need_3track=False)
        out[k] = float(np.max(zs_s))
    return out


def _eval_fast(Cp_u, rv, tlist, ws_pair):
    fb = fit_m1_dual(t, Cp_u, sig, iq_arr, ino_arr, rv, birge=1.0,
                     track_idx_list=tlist, tol=1e-10, warm_starts=ws_pair[0])
    b = max(1.0, fb["chi2_dat"] / fb["dof"])
    # Include both fb branch optima and both reference branches to guarantee global optimum
    ws_ff = [s["p"] for s in fb["branches"].values()] + list(ws_pair[0])
    ff = fit_m1_dual(t, Cp_u, sig, iq_arr, ino_arr, rv, birge=b,
                     track_idx_list=tlist, tol=1e-10, warm_starts=ws_ff)
    fc = fit_m1_dual(t, Cp_u, sig, iq_arr, ino_arr, rv, alpha_fixed=ALPHA_CB, birge=b,
                     track_idx_list=tlist, tol=1e-10, warm_starts=ws_pair[1])
    return ff["p"]["alpha"], float(np.sqrt(max(0.0, fc["chi2_tot"] - ff["chi2_tot"])))


def _m2_trial(args):
    seed, Cp_base_127_0, b_ref, r_clean, r_all4, ws_0, ws_sing, ws_4 = args
    rng = np.random.default_rng(seed)
    Cp_sim = Cp_base_127_0 + draw_noise_vec(rng, b_ref, r_clean)
    a0, z0 = _eval_fast(Cp_sim, r_clean, None, ws_0)
    _, zs_np, _, _ = blind_4track_np_test(Cp_sim, rval=r_all4, sep_qn=False, need_3track=False)
    jmax = int(np.argmax(zs_np)); zmax = float(zs_np[jmax])
    z_all4 = [_eval_fast(Cp_sim, r_clean, [t4_list[j]], ws_sing[j])[1] for j in range(4)]
    z_min4 = min(z_all4)
    trig = int(zmax > 3.0)
    z_rule = z_all4[jmax] if trig else z0
    _, z4 = _eval_fast(Cp_sim, r_clean, t4_list, ws_4)
    return a0, z0, z_rule, z_min4, z4, trig, jmax


def _m3_trial(args):
    seed, Cp_base_cb_C_raw, b_ref, r_zero, r_clean, r_all4, ws_raw, ws_0, ws_sing, ws_4 = args
    rng = np.random.default_rng(seed)
    Cp_sim_raw = Cp_base_cb_C_raw + draw_noise_vec(rng, b_ref, r_clean)
    Cp_sim_cln = apply_tcal(Cp_sim_raw, 1.0)
    ar, zr = _eval_fast(Cp_sim_raw, r_zero, None, ws_raw)
    a0, z0 = _eval_fast(Cp_sim_cln, r_clean, None, ws_0)
    aC, zC = _eval_fast(Cp_sim_cln, r_clean, [tc_idx], ws_sing[2])
    a4, z4 = _eval_fast(Cp_sim_cln, r_clean, t4_list, ws_4)
    _, zs_np, _, _ = blind_4track_np_test(Cp_sim_cln, rval=r_all4, sep_qn=False, need_3track=False)
    jmax = int(np.argmax(zs_np)); zmax = float(zs_np[jmax])
    trig = int(zmax > 3.0)
    if trig:
        if jmax == 2:
            arule, zrule = aC, zC
        else:
            arule, zrule = _eval_fast(Cp_sim_cln, r_clean, [t4_list[jmax]], ws_sing[jmax])
    else:
        arule, zrule = a0, z0
    return ar, zr, a0, z0, arule, zrule, aC, zC, a4, z4, trig, jmax


def make_blue(Cp_u, rv):
    tb, cb, sb = [], [], []
    for k, (iq, ino) in enumerate(pairs):
        r = rv[k]; sq, sn = sig[iq], sig[ino]
        det = (1.0 - r ** 2) * sq ** 2 * sn ** 2
        w0 = (sn ** 2 - r * sq * sn) / det
        w1 = (sq ** 2 - r * sq * sn) / det
        ws = w0 + w1
        tb.append((w0 * t[iq] + w1 * t[ino]) / ws)
        cb.append((w0 * Cp_u[iq] + w1 * Cp_u[ino]) / ws)
        sb.append(1.0 / np.sqrt(ws))
    for i in singles:
        tb.append(t[i]); cb.append(Cp_u[i]); sb.append(sig[i])
    return np.array(tb), np.array(cb), np.array(sb)


def _run_model_worker(args):
    (key, lbl, Cp_u, rv, priors, sL, sA2, tlist, track_tau, sc_idx,
     Delta, add_w2, blue, mask, dTl_prior) = args
    if mask is not None:
        o2n = np.full(N, -1, dtype=int); o2n[mask] = np.arange(int(np.sum(mask)))
        pk = [(o2n[a], o2n[b]) for a, b in pairs if mask[a] and mask[b]]
        ruse = np.array([rv[k] for k, (a, b) in enumerate(pairs) if mask[a] and mask[b]])
        piq = np.array([p[0] for p in pk], int); pino = np.array([p[1] for p in pk], int)
        tu, cu, su = t[mask], Cp_u[mask], sig[mask]
        tl_use = [o2n[arr] for arr in tlist] if tlist is not None else None
    elif blue:
        tu, cu, su = make_blue(Cp_u, rv)
        piq, pino, ruse, tl_use = np.array([], int), np.array([], int), np.array([]), None
    else:
        tu, cu, su, piq, pino, ruse, tl_use = t, Cp_u, sig, iq_arr, ino_arr, rv, tlist

    if priors == "none":
        ff = fit_m1_dual(tu, cu, su, piq, pino, ruse, birge=1.0, priors="none",
                         Delta=Delta, track_idx_list=tl_use, dTl_prior=dTl_prior)
        fc = fit_m1_dual(tu, cu, su, piq, pino, ruse, alpha_fixed=ALPHA_CB, birge=1.0, priors="none",
                         Delta=Delta, track_idx_list=tl_use, dTl_prior=dTl_prior)
        ws_mc = [sol["p"] for sol in fc["branches"].values()] if len(fc["branches"]) >= 2 else None
        fm = fit_m1_dual(tu, cu, su, piq, pino, ruse, alpha_fixed=ALPHA_MC, birge=1.0, priors="none",
                         Delta=Delta, track_idx_list=tl_use, dTl_prior=dTl_prior, warm_starts=ws_mc)
        b = max(1.0, ff["chi2_dat"] / ff["dof"])
        z_cb = np.sqrt(max(0.0, fc["chi2_tot"] - ff["chi2_tot"]) / b)
        z_mc = np.sqrt(max(0.0, fm["chi2_tot"] - ff["chi2_tot"]) / b)
        ea = ff["err"]["alpha"] * np.sqrt(b)
        c2_b1 = ff["chi2_tot"]
    else:
        fb = fit_m1_dual(tu, cu, su, piq, pino, ruse, birge=1.0, priors=priors, sL=None, sA2=sA2,
                         Delta=Delta, track_idx_list=tl_use, track_tau=track_tau,
                         trackC_scale_idx=sc_idx, add_omega2=add_w2, dTl_prior=dTl_prior)
        b = max(1.0, fb["chi2_dat"] / fb["dof"])
        ff = fit_m1_dual(tu, cu, su, piq, pino, ruse, birge=b, priors=priors, sL=sL, sA2=sA2,
                         Delta=Delta, track_idx_list=tl_use, track_tau=track_tau,
                         trackC_scale_idx=sc_idx, add_omega2=add_w2, dTl_prior=dTl_prior)
        fc = fit_m1_dual(tu, cu, su, piq, pino, ruse, alpha_fixed=ALPHA_CB, birge=b, priors=priors, sL=sL, sA2=sA2,
                         Delta=Delta, track_idx_list=tl_use, track_tau=track_tau,
                         trackC_scale_idx=sc_idx, add_omega2=add_w2, dTl_prior=dTl_prior)
        ws_mc = [sol["p"] for sol in fc["branches"].values()] if len(fc["branches"]) >= 2 else None
        fm = fit_m1_dual(tu, cu, su, piq, pino, ruse, alpha_fixed=ALPHA_MC, birge=b, priors=priors, sL=sL, sA2=sA2,
                         Delta=Delta, track_idx_list=tl_use, track_tau=track_tau,
                         trackC_scale_idx=sc_idx, add_omega2=add_w2, dTl_prior=dTl_prior, warm_starts=ws_mc)
        z_cb = np.sqrt(max(0.0, fc["chi2_tot"] - ff["chi2_tot"]))
        z_mc = np.sqrt(max(0.0, fm["chi2_tot"] - ff["chi2_tot"]))
        ea = ff["err"]["alpha"]
        c2_b1 = fb["chi2_tot"]
    d_cb = abs(ff["p"]["alpha"] - ALPHA_CB)
    z_cb_c = (d_cb / np.hypot(d_cb / z_cb, ALPHA_CB_ERR)) if z_cb > 1e-6 else 0.0
    a_rat = ff["p"]["Pp"] / ff["p"]["Pm"]
    Pval = (1.0 - a_rat) / ff["p"]["alpha"]
    Lf = ff["p"]["E"] + ff["p"]["e"] * ff["p"]["Pm"]
    return key, lbl, dict(b=b, a=ff["p"]["alpha"], ea=ea, z_cb=z_cb, z_cb_c=z_cb_c, z_mc=z_mc,
                          a_rat=a_rat, P=Pval, Lf=Lf, ff=ff, fc=fc, c2_b1=c2_b1)


def main():
    t_start = time.perf_counter()
    n_workers = min(16, os.cpu_count() or 1)

    # ==========================================================================
    # 1. PROVENANCE CHECK & EXACT-COMPONENT DUAL-HRT PAIRING
    # ==========================================================================
    print("=========================================================================")
    print("1. DATA PROVENANCE & EXACT-COMPONENT DUAL-HRT PAIRING")
    print("=========================================================================")
    print(f"File: LPE_Cp_040803.TXT | SHA-1={SHA1} [OK]")
    print(f"Rows: total=1723, Lipa window 5e-10<|t|<1e-2: N={N} (T<Tl: 1345, T>Tl: 375)")
    print(f"Paired pulses: {len(pairs)} ({2*len(pairs)}/{N} = {200*len(pairs)/N:.1f}%), singletons: {len(singles)}")
    print(f"Singleton near -13 uK nulling: 0-based row 119 at dT = {dT[119]*1e6:.5f} uK (sig/Cp = {100*sig[119]/Cp[119]:.5f}%)")

    # Segment 1 & Segment 2 direct diagnostics
    tnq_s1 = np.array([(dT[ino] - dT[iq]) * 1e9 for iq, ino in seg1])
    Tq_s1 = np.array([dT[iq] * 1e6 for iq, _ in seg1])
    sl_s1_ppm = np.polyfit(Tq_s1, tnq_s1, 1)[0] * 1e3
    s1_in30 = np.sum((tnq_s1 >= -29.0) & (tnq_s1 <= 30.1))
    s2_lp = [(iq, ino) for iq, ino in seg2 if sig[iq] / Cp[iq] > 1.5e-4]
    sl_s2_lp = np.polyfit([dT[iq] * 1e6 for iq, _ in s2_lp],
                          [(dT[ino] - dT[iq]) * 1e9 for iq, ino in s2_lp], 1)[0] * 1e3
    assert s1_in30 == 29 and len(seg1) == 30 and abs(sl_s1_ppm) < 1.0
    print(f"Segment 1 (30 pairs): 29/30 in [-28.9, +30.0] nK (1 outlier pair (60,61) at +216.3 nK), slope={sl_s1_ppm:+.2f} ppm")
    print(f"Segment 2 (22 pairs): LP unambiguous slope={sl_s2_lp:+.1f} ppm, end pair (118,117) at -15.54 uK: Tn-Tq={(dT[117]-dT[118])*1e9:+.3f} nK")

    # ==========================================================================
    # 2. SEGMENT-3 TEMPERATURE-COLUMN PROOF (50.6 SIGMA) & 4 RECONSTRUCTED SWEEPS
    # ==========================================================================
    print("\n=========================================================================")
    print("2. TEMPERATURE-COLUMN CALIBRATION PROOF & 4 RECONSTRUCTED SWEEPS (A-D)")
    print("=========================================================================")
    pair_set = set(pairs)
    for pl in (seg3, trackA, trackB, trackC, trackD):
        for p in pl:
            assert p in pair_set, f"Track pair {p} missing from automated pairing!"

    srA = [(sig[ino] / Cp[ino]) / (sig[iq] / Cp[iq]) for iq, ino in trackA]
    srB = [(sig[ino] / Cp[ino]) / (sig[iq] / Cp[iq]) for iq, ino in trackB]
    srC = [(sig[ino] / Cp[ino]) / (sig[iq] / Cp[iq]) for iq, ino in trackC]
    srD = [(sig[ino] / Cp[ino]) / (sig[iq] / Cp[iq]) for iq, ino in trackD]
    assert max(srA + srB) < min(srC), "Track C noise ratio must be disjoint from A & B!"
    assert min(srD[:4]) > 1.25 and max(srD[4:]) < 1.13
    print("Non-Cp noise-ratio telemetry (rel sig_n/sig_q):")
    print(f"  Track A (7) : [{min(srA):.3f}, {max(srA):.3f}], med={np.median(srA):.3f}")
    print(f"  Track B (9) : [{min(srB):.3f}, {max(srB):.3f}], med={np.median(srB):.3f}")
    print(f"  Track C (5) : [{min(srC):.3f}, {max(srC):.3f}], med={np.median(srC):.3f} (100% disjoint from A & B)")
    print(f"  Track D (10): [{min(srD):.3f}, {max(srD):.3f}], med={np.median(srD):.3f} "
          f"(first 4 pairs [{min(srD[:4]):.3f}, {max(srD[:4]):.3f}], last 6 [{min(srD[4:]):.3f}, {max(srD[4:]):.3f}])")

    rows_T, rows_k, rows_Tk, y_bcd = [], [], [], []
    for gi, pl in enumerate([trackB, trackC, trackD]):
        for k, (iq, ino) in enumerate(pl):
            Tu = dT[iq] * 1e6
            tnq = (dT[ino] - dT[iq]) * 1e9
            rT = [0.0, 0.0, 0.0, Tu]; rT[gi] = 1.0
            rk = [0.0] * 6; rk[gi] = 1.0; rk[3 + gi] = float(k)
            rTk = [0.0, 0.0, 0.0, Tu, float(k)]; rTk[gi] = 1.0
            rows_T.append(rT); rows_k.append(rk); rows_Tk.append(rTk); y_bcd.append(tnq)
    XT, Xk, XTk, y_bcd = map(np.array, (rows_T, rows_k, rows_Tk, y_bcd))
    beta_T = np.linalg.lstsq(XT, y_bcd, rcond=None)[0]
    rss_T = float(np.sum((y_bcd - XT @ beta_T) ** 2))
    s2_T = rss_T / (len(y_bcd) - XT.shape[1])
    se_slope_bcd = np.sqrt(s2_T * np.linalg.inv(XT.T @ XT)[3, 3])
    slope_bcd_pct = beta_T[3] * 0.1
    se_bcd_pct = se_slope_bcd * 0.1
    t_bcd = slope_bcd_pct / se_bcd_pct
    rms_bcd = np.sqrt(rss_T / len(y_bcd))

    beta_k = np.linalg.lstsq(Xk, y_bcd, rcond=None)[0]
    rss_k = float(np.sum((y_bcd - Xk @ beta_k) ** 2))
    dBIC_T_vs_k = len(y_bcd) * np.log(rss_T / rss_k) - 2.0 * np.log(len(y_bcd))
    beta_Tk = np.linalg.lstsq(XTk, y_bcd, rcond=None)[0]
    rss_Tk = float(np.sum((y_bcd - XTk @ beta_Tk) ** 2))
    F_k_given_T = ((rss_T - rss_Tk) / 1.0) / (rss_Tk / (len(y_bcd) - 5))

    assert abs(slope_bcd_pct - (-0.09051)) < 0.0002
    assert t_bcd < -50.0 and dBIC_T_vs_k < -80.0
    print(f"Joint B+C+D (N=24): d(Tn-Tq)/dT = {slope_bcd_pct:+.5f}% +/- {se_bcd_pct:.5f}% "
          f"(t = {t_bcd:.1f} sigma, rms = {rms_bcd*1e3:.1f} pK)")
    print(f"Time-drift rejection (B+C+D): rss_T={rss_T:.5f} vs rss_k={rss_k:.5f} nK^2, "
          f"dBIC(T vs k) = {dBIC_T_vs_k:.1f}, F(k|T) = {F_k_given_T:.2f}")

    print("Per-track joint (T + pulse-index k) decomposition:")
    for name, pl in [("Track A (7) ", trackA), ("Track B (9) ", trackB),
                     ("Track C (5) ", trackC), ("Track D (10)", trackD)]:
        Tq = np.array([dT[iq] * 1e6 for iq, _ in pl])
        Tnq = np.array([(dT[ino] - dT[iq]) * 1e9 for iq, ino in pl])
        dcp = np.array([(Cp[ino] - Cp[iq]) / Cp[iq] * 100 for iq, ino in pl])
        sd = np.array([np.hypot(sig[iq] / Cp[iq], sig[ino] / Cp[ino]) * 100 for iq, ino in pl])
        w = 1.0 / sd ** 2
        wm, wse = float(np.sum(w * dcp) / np.sum(w)), float(1.0 / np.sqrt(np.sum(w)))
        k_arr = np.arange(len(pl), dtype=float)
        X = np.column_stack([np.ones_like(Tq), Tq, k_arr])
        b = np.linalg.lstsq(X, Tnq, rcond=None)[0]
        res = Tnq - X @ b
        se = np.sqrt((float(res @ res) / (len(pl) - 3)) * np.diag(np.linalg.inv(X.T @ X)))
        ratios = Tq[:-1] / Tq[1:]
        print(f"  {name}: slope_T={b[1]*0.1:+.4f}+/-{se[1]*0.1:.4f}%, drift_k={b[2]:+.4f}+/-{se[2]:.4f} nK/pulse "
              f"(rms={np.sqrt(np.mean(res**2))*1e3:4.1f} pK) | step_rat={np.mean(ratios):.2f} | wt dCp/Cp={wm:+.4f}+/-{wse:.4f}%")

    assert abs(d0_all - d0_noC) < 2e-6 and abs(d1_all - d1_noC) < 2e-7
    print(f"Seg-3 T-column quadratic (Seg3+B+C+D, 30 pairs): delta(T) = "
          f"({d0_all*100:+.5f}+/-{se0_all*100:.5f})% + ({d1_all*100:+.5f}+/-{se1_all*100:.5f})%/uK * T (rms={rms_q:.4f} nK)")
    print(f"Seg-3 T-column quadratic (Seg3+B+D,   25 pairs): delta(T) = "
          f"({d0_noC*100:+.5f}+/-{se0_noC*100:.5f})% + ({d1_noC*100:+.5f}+/-{se1_noC*100:.5f})%/uK * T [excl Track C]")

    # ==========================================================================
    # 3. THEORY-INDEPENDENT SENSOR-IDENTIFICATION FORENSICS (lambda = 0 vs 1)
    # ==========================================================================
    print("\n=========================================================================")
    print("3. THEORY-INDEPENDENT SENSOR-ID AUDIT (NEGATIVE RESULT: lambda UNIDENTIFIED)")
    print("=========================================================================")
    dt_119_next = (dT[121] - dT[119]) * 1e9
    st_119 = (sig[119] / Cp[119]) * dt_119_next
    st_q_hp, st_n_hp = [], []
    for (iq, ino), prev_iq in [((123, 122), 121), ((127, 126), 125), ((131, 130), 129)]:
        dt_step = (dT[iq] - dT[prev_iq]) * 1e9
        st_q_hp.append((sig[iq] / Cp[iq]) * dt_step)
        st_n_hp.append((sig[ino] / Cp[ino]) * dt_step)
    print(f"Row 119 (-11.539 uK) eff sigma_T = {st_119:.3f} nK vs Seg-3 HP pairs: "
          f"HRT-q [{min(st_q_hp):.3f}, {max(st_q_hp):.3f}] nK, HRT-n [{min(st_n_hp):.3f}, {max(st_n_hp):.3f}] nK (indecisive)")
    assert min(st_n_hp) <= st_119 <= max(st_n_hp) * 1.05

    def local_poly_lam_test(plist, rval, degs=(2, 3, 4)):
        iqs = np.array([p[0] for p in plist])
        ins = np.array([p[1] for p in plist])
        xq = np.log(np.abs(dT[iqs]) * 1e6)
        xn = np.log(np.abs(dT[ins]) * 1e6)
        inv_s = 1.0 / np.sqrt(1.0 - rval ** 2)
        res_map = {}
        for deg in degs:
            Xq = np.column_stack([xq ** m for m in range(deg + 1)])
            Xn = np.column_stack([xn ** m for m in range(deg + 1)])
            A1 = Xq / sig[iqs][:, None]
            A2 = (Xn / sig[ins][:, None] - rval * A1) * inv_s
            A = np.vstack([A1, A2])
            c2_l = {}
            for lam in (0.0, 0.5, 1.0):
                yq = Cp[iqs].copy(); yn = Cp[ins].copy()
                for k in range(len(plist)):
                    Tu = dT[iqs[k]] * 1e6
                    if Tu > -13.0:
                        dv = d0_all + d1_all * Tu
                        yq[k] /= (1.0 - (1.0 - lam) * dv)
                        yn[k] /= (1.0 + lam * dv)
                b1 = yq / sig[iqs]
                b2 = (yn / sig[ins] - rval * b1) * inv_s
                b_vec = np.concatenate([b1, b2])
                beta = np.linalg.lstsq(A, b_vec, rcond=None)[0]
                c2_l[lam] = float(np.sum((b_vec - A @ beta) ** 2))
            res_map[deg] = c2_l
        return res_map

    for w_lbl, plist, rv_loc in [
        ("[-100, -3.5] uK (Seg2+Seg3, Np=18, r=0.80)", [p for p in seg2 if dT[p[0]] >= -100e-6] + seg3, 0.80),
        ("[-100, -0.1] uK (Seg2+Seg3+A+B, Np=34, r=0.75)", [p for p in seg2 if dT[p[0]] >= -100e-6] + seg3 + trackA + trackB, 0.75),
        ("[-709, -0.1] uK (Seg2+Seg3+A-D, Np=59, r=0.75)", seg2 + seg3 + trackA + trackB + trackC + trackD, 0.75),
    ]:
        rm = local_poly_lam_test(plist, rv_loc)
        print(f"Local continuity {w_lbl}:")
        for deg in (2, 3, 4):
            c = rm[deg]
            print(f"  deg={deg}: chi2(lam=0.0)={c[0.0]:6.2f}, lam=0.5={c[0.5]:6.2f}, lam=1.0={c[1.0]:6.2f} "
                  f"(dchi2[0-1]={c[0.0]-c[1.0]:+.2f})")
        assert abs(rm[4][0.0] - rm[4][1.0]) < 2.6

    pos_pairs = [(iq, ino) for iq, ino in pairs if 0.092e-6 <= dT[iq] < 13e-6]
    print(f"Above-Tl [+92 nK, +13 uK) pairs: Np={len(pos_pairs)}, min sig_q/Cp={min(100*sig[iq]/Cp[iq] for iq,_ in pos_pairs):.3f}% "
          f"(~7-40x larger than 0.095% slope; cannot separate lambda=0 vs 1)")

    # ==========================================================================
    # 4. ZERO-PARAMETER Cp VALIDATION & SCALE-DEPENDENT CORRELATION r_MLE(t)
    # ==========================================================================
    print("\n=========================================================================")
    print("4. ZERO-PARAMETER Cp VALIDATION & SCALE-DEPENDENT CORRELATION r_MLE(t)")
    print("=========================================================================")
    r_zero = np.zeros(len(pairs))
    f_ref_raw = fit_m1_dual(t, Cp, sig, iq_arr, ino_arr, r_zero, birge=1.0, priors="liu_nat")
    f_ref_cln = fit_m1_dual(t, Cp_q1, sig, iq_arr, ino_arr, r_zero, birge=1.0, priors="liu_nat")
    f_ref_l05 = fit_m1_dual(t, Cp_q05, sig, iq_arr, ino_arr, r_zero, birge=1.0, priors="liu_nat")
    f_ref_l00 = fit_m1_dual(t, Cp_q0, sig, iq_arr, ino_arr, r_zero, birge=1.0, priors="liu_nat")

    rbands = [(0, 10), (10, 40), (40, 218), (218, 2177), (2177, 13000), (13000, 709000), (709000, 1e9)]
    r_raw_map, r_cln_map, r_l05_seq, r_l00_seq = [], [], [], []
    vv_ratios = {}
    for lo, hi in rbands:
        sel = [k for k, (iq, _) in enumerate(pairs) if lo <= abs(dT[iq]) * 1e9 < hi]

        def calc_r(z):
            zq, zn = z[iq_arr[sel]], z[ino_arr[sel]]
            vu = float(np.mean(0.5 * (zq + zn) ** 2))
            vv = float(np.mean(0.5 * (zq - zn) ** 2))
            rmle = float(np.clip((vu - vv) / (vu + vv), 0.0, 0.95))
            return vu, vv, rmle

        vu0, vv0, r0 = calc_r(f_ref_raw["wres"])
        vu1, vv1, r1 = calc_r(f_ref_cln["wres"])
        _, _, r05 = calc_r(f_ref_l05["wres"])
        _, _, r00 = calc_r(f_ref_l00["wres"])
        r_raw_map.append((lo, hi, r0)); r_cln_map.append((lo, hi, r1))
        r_l05_seq.append(r05); r_l00_seq.append(r00)
        vv_ratios[(lo, hi)] = vv0 / vv1
        print(f"  [{lo:7.0f}, {hi:9.0f}) nK (Np={len(sel):3d}): RAW vu={vu0:.3f} vv={vv0:.3f} r={r0:.3f} | "
              f"T-QUAD(1) vu={vu1:.3f} vv={vv1:.3f} r={r1:.3f} (Var(v) drop={vv0/vv1:.2f}x)")
    print(f"  r_MLE sensitivity across lambda: lam=0.0 {[round(x,3) for x in r_l00_seq]} | "
          f"lam=0.5 {[round(x,3) for x in r_l05_seq]}")

    assert vv_ratios[(218, 2177)] > 3.5 and vv_ratios[(2177, 13000)] > 2.2
    r_seq = [x[2] for x in r_cln_map[:6]]
    assert all(r_seq[k] < r_seq[k + 1] for k in range(5)), f"r_clean(lam=1) not monotonic: {r_seq}"

    def make_r(rmap):
        rv = np.zeros(len(pairs))
        for k, (iq, _) in enumerate(pairs):
            aT = abs(dT[iq]) * 1e9
            for lo, hi, val in rmap:
                if lo <= aT < hi:
                    rv[k] = val; break
        return rv

    r_raw = make_r(r_raw_map)
    r_clean = make_r(r_cln_map)
    r_all4 = np.array([r_clean[pair_to_k[p]] for p in all4])

    # ==========================================================================
    # 5. NONPARAMETRIC 4-TRACK INTER-RUN DISCREPANCY (S3)
    # ==========================================================================
    print("\n=========================================================================")
    print("5. NONPARAMETRIC 4-TRACK INTER-RUN TEST (S3)")
    print("=========================================================================")
    iqA = np.array([p[0] for p in trackA]); inA = np.array([p[1] for p in trackA])
    iqB = np.array([p[0] for p in trackB]); inB = np.array([p[1] for p in trackB])
    iqC = np.array([p[0] for p in trackC]); inC = np.array([p[1] for p in trackC])
    iqAB = np.concatenate([iqA, iqB]); inAB = np.concatenate([inA, inB])

    pAB_q = np.polyfit(np.log(np.abs(dT[iqAB]) * 1e6), Cp[iqAB], 2, w=1.0 / sig[iqAB])
    pAB_n = np.polyfit(np.log(np.abs(dT[inAB]) * 1e6), Cp[inAB], 2, w=1.0 / sig[inAB])
    c2_AB_q = float(np.sum(((Cp[iqAB] - np.polyval(pAB_q, np.log(np.abs(dT[iqAB]) * 1e6))) / sig[iqAB]) ** 2))
    c2_AB_n = float(np.sum(((Cp[inAB] - np.polyval(pAB_n, np.log(np.abs(dT[inAB]) * 1e6))) / sig[inAB]) ** 2))
    fC_q = np.polyval(pAB_q, np.log(np.abs(dT[iqC]) * 1e6))
    fC_n = np.polyval(pAB_n, np.log(np.abs(dT[inC]) * 1e6))
    rCq = (Cp[iqC] - fC_q) / fC_q * 100; wCq = 1.0 / (sig[iqC] / Cp[iqC] * 100) ** 2
    rCn = (Cp[inC] - fC_n) / fC_n * 100; wCn = 1.0 / (sig[inC] / Cp[inC] * 100) ** 2
    mCq, sCq = float(np.sum(wCq * rCq) / np.sum(wCq)), float(1.0 / np.sqrt(np.sum(wCq)))
    mCn, sCn = float(np.sum(wCn * rCn) / np.sum(wCn)), float(1.0 / np.sqrt(np.sum(wCn)))

    def tc_pair_chi2(dT_off_nK=0.0, scale_off=0.0, r=0.695):
        fq = np.polyval(pAB_q, np.log(np.abs(dT[iqC] - dT_off_nK * 1e-9) * 1e6)) * (1.0 + scale_off)
        fn = np.polyval(pAB_n, np.log(np.abs(dT[inC] - dT_off_nK * 1e-9) * 1e6)) * (1.0 + scale_off)
        zq = (Cp[iqC] - fq) / sig[iqC]; zn = (Cp[inC] - fn) / sig[inC]
        return float(np.sum((zq ** 2 + zn ** 2 - 2.0 * r * zq * zn) / (1.0 - r ** 2)))

    c2_0_r0 = tc_pair_chi2(0.0, 0.0, r=0.0)
    c2_0_rc = tc_pair_chi2(0.0, 0.0, r=0.695)
    opt_dt0 = minimize_scalar(lambda d: tc_pair_chi2(d, 0.0, r=0.0), bounds=(-40, 20), method="bounded")
    opt_dtc = minimize_scalar(lambda d: tc_pair_chi2(d, 0.0, r=0.695), bounds=(-40, 20), method="bounded")
    opt_scc = minimize_scalar(lambda s: tc_pair_chi2(0.0, s, r=0.695), bounds=(-0.01, 0.01), method="bounded")
    Z_tc_r0 = np.sqrt(c2_0_r0 - opt_dt0.fun)
    Z_tc_rc = np.sqrt(c2_0_rc - opt_dtc.fun)
    assert Z_tc_r0 > 5.9 and Z_tc_rc > 4.5
    print(f"Conditional Track C vs fixed A+B poly (16 pts, 13 dof: q={c2_AB_q:.2f}, n={c2_AB_n:.2f}):")
    print(f"  HRT-q = {mCq:+.4f}+/-{sCq:.4f}% ({mCq/sCq:+.2f}s), HRT-n = {mCn:+.4f}+/-{sCn:.4f}% ({mCn/sCn:+.2f}s)")
    print(f"  r=0.000: chi2 {c2_0_r0:.2f} -> {opt_dt0.fun:.2f} at dT_C={opt_dt0.x:+.2f} nK (Z={Z_tc_r0:.2f}s)")
    print(f"  r=0.695: chi2 {c2_0_rc:.2f} -> {opt_dtc.fun:.2f} at dT_C={opt_dtc.x:+.2f} nK (Z={Z_tc_rc:.2f}s) | scale {opt_scc.x*100:+.4f}%: {opt_scc.fun:.2f}")

    c0_raw_np, Zs_raw_np, dTs_raw_np, c3_raw_np = blind_4track_np_test(Cp, rval=r_all4, sep_qn=True)
    c0_s2_np, Zs_s2_np, dTs_s2_np, c3_s2_np = blind_4track_np_test(Cp_q1, rval=r_all4, sep_qn=False)
    c0_s2_c, Zs_s2_c, _, _ = blind_4track_np_test(Cp_q1, rval=0.695, sep_qn=False, need_3track=False)
    assert int(np.argmax(Zs_raw_np)) == 2 and Zs_raw_np[2] > 3.65
    assert int(np.argmax(Zs_s2_np)) == 2 and Zs_s2_np[2] > 3.55
    print("Simultaneous 4-track joint quadratic (exact per-pair r_clean, full poly covariance):")
    print(f"  RAW (sep q/n, 56 dof): null={c0_raw_np:.2f} | Z=(A:{Zs_raw_np[0]:.2f}, B:{Zs_raw_np[1]:.2f}, C:{Zs_raw_np[2]:.2f}, D:{Zs_raw_np[3]:.2f})s "
          f"| dT_C={dTs_raw_np[2]:+.2f} nK | +A,D on C: dchi2={c0_raw_np - Zs_raw_np[2]**2 - c3_raw_np:.2f} (2 dof)")
    print(f"  S2  (shared,  59 dof): null={c0_s2_np:.2f} | Z=(A:{Zs_s2_np[0]:.2f}, B:{Zs_s2_np[1]:.2f}, C:{Zs_s2_np[2]:.2f}, D:{Zs_s2_np[3]:.2f})s "
          f"| dT_C={dTs_s2_np[2]:+.2f} nK | +A,D on C: dchi2={c0_s2_np - Zs_s2_np[2]**2 - c3_s2_np:.2f} (2 dof)")
    print(f"  [Check scalar r=0.695: null={c0_s2_c:.2f}, Z_C={Zs_s2_c[2]:.2f}s]")

    # ==========================================================================
    # 6. BENCHMARKS + COMPLETE SIDE-BY-SIDE ATTRIBUTION (lambda) x TRACK-OFFSET MATRIX
    # ==========================================================================
    print("\n=========================================================================")
    print("6. BENCHMARKS + FULL SIDE-BY-SIDE lambda x TRACK-OFFSET MATRIX")
    print("=========================================================================")
    m0_f = fit_m0(t, Cp, sig, None)
    m0_cb = fit_m0(t, Cp, sig, ALPHA_CB)
    m0_mc = fit_m0(t, Cp, sig, ALPHA_MC)
    b_m0 = m0_f["chi2"] / m0_f["dof"]
    z_m0_cb = np.sqrt((m0_cb["chi2"] - m0_f["chi2"]) / b_m0)
    z_m0_mc = np.sqrt((m0_mc["chi2"] - m0_f["chi2"]) / b_m0)
    assert abs(m0_f["p"]["alpha"] - (-0.01263)) < 0.0001 and abs(z_m0_cb - 11.0) < 0.2
    print(f"  Lipa M0 baseline (r=0)                       | b={b_m0:.3f} | "
          f"a={m0_f['p']['alpha']:+.5f}({m0_f['err']['alpha']*np.sqrt(b_m0)*1e5:02.0f}) | "
          f"Z_CB={z_m0_cb:5.2f} Z_MC={z_m0_mc:5.2f}")

    f_raw_cb_b1 = fit_m1_dual(t, Cp, sig, iq_arr, ino_arr, r_zero, alpha_fixed=ALPHA_CB, birge=1.0, priors="liu_nat")
    dc2_raw_all = float(np.sum(f_raw_cb_b1["wres"] ** 2 - f_ref_raw["wres"] ** 2))
    dc2_raw_tc = float(np.sum(f_raw_cb_b1["wres"][tc_idx] ** 2 - f_ref_raw["wres"][tc_idx] ** 2))
    dc2_raw_ab_q = float(np.sum(f_raw_cb_b1["wres"][iqAB] ** 2 - f_ref_raw["wres"][iqAB] ** 2))
    assert dc2_raw_tc / dc2_raw_all > 0.60 and dc2_raw_ab_q < -15.0
    print(f"  Raw M1 dchi2(CB-free, b=1): total={dc2_raw_all:+.2f} | Track C (10 rows)={dc2_raw_tc:+.2f} "
          f"({100*dc2_raw_tc/dc2_raw_all:.1f}%) | Tracks A+B HRT-q={dc2_raw_ab_q:+.2f} (favors XY)")

    keep_noC = np.ones(N, dtype=bool); keep_noC[tc_idx] = False
    m_no2076 = ~((dT > -76e-9) & (dT <= -20e-9))
    m_noHP = ~((sig / Cp < 5e-5) & (dT < -250e-6))

    def job(key, lbl, Cp_u, rv, priors="liu_nat", sL=None, sA2=None,
            tlist=None, track_tau=None, sc_idx=None, Delta=0.530, add_w2=False,
            blue=False, mask=None, dTl_prior=True):
        return (key, lbl, Cp_u, rv, priors, sL, sA2, tlist, track_tau, sc_idx,
                Delta, add_w2, blue, mask, dTl_prior)

    model_jobs = [
        job("liu_ls",    "0a. Liu M1 LS (raw, r=0, dTl~1nK)",          Cp, r_zero, priors="none"),
        job("liu_ls0",   "0a'. Pure zero-prior LS (raw, r=0, no dTl)", Cp, r_zero, priors="none", dTl_prior=False),
        job("liu_nat",   "0b. Liu M1 MAP nat (raw, r=0)",              Cp, r_zero),
        job("liu_L50",   "0c. Liu M1 MAP L~50 (raw, r=0)",             Cp, r_zero, sL=50.0),
        job("s1",        "1a. S1 only: Raw + r_raw (MAP nat)",         Cp, r_raw),
        job("s1_blue",   "1b. S1 only: 927-pulse BLUE raw (MAP nat)",  Cp, r_raw, blue=True),
        job("s1_s3",     "2a. S1+S3: Raw + r_raw + dT_C (MAP nat)",    Cp, r_raw, tlist=[tc_idx]),
    ]
    for lam, Cp_l, tag in [(0.0, Cp_q0, "00"), (0.5, Cp_q05, "05"), (1.0, Cp_q1, "10")]:
        model_jobs += [
            job(f"m_{tag}_0off", f"M({lam:.1f}) 0-offset (S1+S2 only)",          Cp_l, r_clean),
            job(f"m_{tag}_dTC",  f"M({lam:.1f}) Track-C-only (dT_C)",            Cp_l, r_clean, tlist=[tc_idx]),
            job(f"m_{tag}_dTCD", f"M({lam:.1f}) Track-C+D (dT_C, dT_D)",         Cp_l, r_clean, tlist=[tc_idx, td_idx]),
            job(f"m_{tag}_4tr",  f"M({lam:.1f}) Symmetric 4-track (A,B,C,D)",    Cp_l, r_clean, tlist=t4_list),
            job(f"m_{tag}_eb8",  f"M({lam:.1f}) Symmetric 4-track EB (tau=8nK)", Cp_l, r_clean, tlist=t4_list, track_tau=8.0),
        ]
    model_jobs += [
        job("m_10_dTA",  "S(1.0) dT_A alone (MAP nat)",                Cp_q1, r_clean, tlist=[ta_idx]),
        job("m_10_dTB",  "S(1.0) dT_B alone (MAP nat)",                Cp_q1, r_clean, tlist=[tb_idx]),
        job("m_10_dTD",  "S(1.0) dT_D alone (MAP nat)",                Cp_q1, r_clean, tlist=[td_idx]),
        job("s12_bl",    "S(1.0) 0-offset 927-pulse BLUE (MAP nat)",   Cp_q1, r_clean, blue=True),
        job("all_10r0",  "S(1.0) dT_C at r=0 (MAP nat)",               Cp_q1, r_zero, tlist=[tc_idx]),
        job("all_drop",  "S(1.0) drop 10 Track-C rows (MAP nat)",      Cp_q1, r_clean, mask=keep_noC),
        job("all_sc",    "S(1.0) Track-C scale epsC (MAP nat)",        Cp_q1, r_clean, sc_idx=tc_idx),
        job("cal_noC",   "S(1.0) Cal Seg3+B+D (excl C) + dT_C",        apply_tcal(Cp, 1.0, d0_noC, d1_noC), r_clean, tlist=[tc_idx]),
        job("cal_lo",    "S(1.0) Cal -1 sigma + dT_C",                 apply_tcal(Cp, 1.0, d0_all - se0_all, d1_all - se1_all), r_clean, tlist=[tc_idx]),
        job("cal_hi",    "S(1.0) Cal +1 sigma + dT_C",                 apply_tcal(Cp, 1.0, d0_all + se0_all, d1_all + se1_all), r_clean, tlist=[tc_idx]),
        job("cal_pos",   "S(1.0) +T>0 S2 applied + dT_C",              apply_tcal(Cp, 1.0, include_pos=True), r_clean, tlist=[tc_idx]),
    ]
    for lam, Cp_l, tag in [(0.0, Cp_q0, "00"), (0.5, Cp_q05, "05"), (1.0, Cp_q1, "10")]:
        model_jobs += [
            job(f"pf_{tag}_0",  f"PF200({lam:.1f}) 0-offset",           Cp_l, r_clean, priors="pole_free", sL=200.0, sA2=200.0),
            job(f"pf_{tag}_C",  f"PF200({lam:.1f}) dT_C alone",         Cp_l, r_clean, priors="pole_free", sL=200.0, sA2=200.0, tlist=[tc_idx]),
            job(f"pf_{tag}_4",  f"PF200({lam:.1f}) Symmetric 4-track",  Cp_l, r_clean, priors="pole_free", sL=200.0, sA2=200.0, tlist=t4_list),
        ]
    for lam, Cp_l, tag in [(0.0, Cp_q0, "00"), (0.5, Cp_q05, "05"), (1.0, Cp_q1, "10")]:
        model_jobs += [
            job(f"ls_{tag}_0",  f"LS({lam:.1f}) 0-offset (no RG priors)",   Cp_l, r_clean, priors="none"),
            job(f"ls_{tag}_C",  f"LS({lam:.1f}) dT_C alone (no RG priors)", Cp_l, r_clean, priors="none", tlist=[tc_idx]),
            job(f"ls_{tag}_4",  f"LS({lam:.1f}) 4-track (no RG priors)",    Cp_l, r_clean, priors="none", tlist=t4_list),
        ]
    model_jobs += [
        job("all_ls_drp", "LS(1.0) drop Track C (no RG priors)",        Cp_q1, r_clean, priors="none", mask=keep_noC),
        job("L50_all",    "5b. S1+S2(1.0)+S3(dT_C), Liu L~50",          Cp_q1, r_clean, sL=50.0, tlist=[tc_idx]),
        job("L50_w2",     "5c. S1+S2(1.0)+S3(dT_C)+omega_2(1.21), L~50",Cp_q1, r_clean, sL=50.0, tlist=[tc_idx], add_w2=True),
        job("L50_no20",   "5d. Drop [20,76) nK + S1+S2(1)+S3, L~50",    Cp_q1, r_clean, sL=50.0, tlist=[tc_idx], mask=m_no2076),
        job("L50_noHP",   "5e. Drop 27 HP pulses + S1+S2(1)+S3, L~50",  Cp_q1, r_clean, sL=50.0, tlist=[tc_idx], mask=m_noHP),
        job("raw_r07",    "6a. Pathology check: Raw uniform r=0.7",     Cp, np.full(len(pairs), 0.7)),
    ]

    results = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for key, lbl, res in ex.map(_run_model_worker, model_jobs):
            results[key] = res
            print(f"  {lbl:44s} | b={res['b']:.3f} | a={res['a']:+.5f}({res['ea']*1e5:03.0f}) | "
                  f"Z_CB={res['z_cb']:4.2f}({res['z_cb_c']:4.2f}) Z_MC={res['z_mc']:4.2f} | "
                  f"A+/A-={res['a_rat']:.4f} P={res['P']:.3f} Lf={res['Lf']:+5.0f}")

    assert abs(results["liu_ls"]["z_cb"] - 4.58) < 0.05
    assert abs(results["liu_ls0"]["z_cb"] - results["liu_ls"]["z_cb"]) < 0.04
    assert abs(results["liu_nat"]["z_cb"] - 4.94) < 0.05
    assert abs(results["liu_L50"]["z_cb"] - 6.20) < 0.05
    assert abs(results["m_10_0off"]["z_cb"] - 2.10) < 0.05
    assert abs(results["m_10_dTC"]["z_cb"] - 0.71) < 0.05
    assert abs(results["m_10_4tr"]["z_cb"] - 2.00) < 0.05
    assert abs(results["m_05_dTC"]["z_cb"] - 2.70) < 0.05
    assert abs(results["m_00_dTC"]["z_cb"] - 4.45) < 0.05
    assert abs(results["m_10_dTC"]["a"] - results["cal_pos"]["a"]) < 2e-5
    assert results["raw_r07"]["b"] > 2.10

    f4_fr = results["m_10_4tr"]["ff"]
    f4_neg = f4_fr["branches"]["neg"]
    f4_cb = results["m_10_4tr"]["fc"]
    print("  4-track offsets at lam=1.0:")
    for lbl_s, sol in [("free pos-branch", f4_fr), ("free neg-branch", f4_neg), ("fixed alpha_CB", f4_cb)]:
        dts = ", ".join([f"{nm}={sol['p'][f'dT_tr{k}']:+.1f}+/-{sol['err'][f'dT_tr{k}']:.1f}" for k, nm in enumerate(["A", "B", "C", "D"])])
        print(f"    {lbl_s:16s} (a={sol['p'].get('alpha', ALPHA_CB):+.5f}, chi2={sol['chi2_tot']:.2f}): {dts} nK")

    for lbl_e, key_e, tlist_e in [("0-offset", "m_10_0off", None), ("dT_C", "m_10_dTC", [tc_idx]), ("4-track", "m_10_4tr", t4_list)]:
        b_e = results[key_e]["b"]
        fc_ex = fit_m1_dual(t, Cp_q1, sig, iq_arr, ino_arr, r_clean, alpha_fixed=ALPHA_CB_EXACT, birge=b_e, track_idx_list=tlist_e)
        z_ex = np.sqrt(max(0.0, fc_ex["chi2_tot"] - results[key_e]["ff"]["chi2_tot"]))
        assert abs(z_ex - results[key_e]["z_cb"]) < 0.03
        print(f"  Exact CB (-0.015262) vs rounded (-0.01525) [{lbl_e:8s}]: {z_ex:.3f}s vs {results[key_e]['z_cb']:.3f}s (diff={z_ex-results[key_e]['z_cb']:+.3f}s)")

    fL_fr, fL_cb = results["L50_all"]["ff"], results["L50_all"]["fc"]
    dchi2_L50_dat = float(np.sum(fL_cb["wres"] ** 2 - fL_fr["wres"] ** 2))
    dchi2_L50_pri = (fL_cb["chi2_tot"] - fL_cb["chi2_dat"]) - (fL_fr["chi2_tot"] - fL_fr["chi2_dat"])
    assert dchi2_L50_dat < 2.0 and dchi2_L50_pri > 5.5
    print(f"  L~50 breakdown: data dchi2_eff={dchi2_L50_dat:+.2f} vs prior penalty={dchi2_L50_pri:+.2f}")
    print("  Free-alpha chi2_tot(lambda, b=1):")
    for t_lbl, k_suf in [("0-offset", "0off"), ("dT_C    ", "dTC"), ("4-track ", "4tr")]:
        c0, c5, c1 = results[f"m_00_{k_suf}"]["c2_b1"], results[f"m_05_{k_suf}"]["c2_b1"], results[f"m_10_{k_suf}"]["c2_b1"]
        print(f"    {t_lbl}: lam=0.0:{c0:.2f}, lam=0.5:{c5:.2f}, lam=1.0:{c1:.2f} (diff 1-0={c1-c0:+.2f})")

    # ==========================================================================
    # 7. EXACT 1D BIMODAL-SAFE PROFILE-INTEGRATED BAYES FACTORS & LAMBDA MIXTURES
    # ==========================================================================
    print("\n=========================================================================")
    print("7. EXACT 1D BIMODAL-SAFE BAYES FACTORS (26-pt [-0.022,-0.002], EXACT NORM)")
    print("=========================================================================")
    lnB_specs = [
        ("raw", Cp, r_zero, None, True, results["liu_nat"]["b"], "liu_nat", None, None, None),
    ]
    for ub, stag in [(True, "birge"), (False, "unsc")]:
        for t_lbl, tlist, ksuf in [("0-offset", None, "0off"), ("dT_C alone", [tc_idx], "dTC"), ("4-track", t4_list, "4tr")]:
            for lam, Cp_l, ltag in [(0.0, Cp_q0, "00"), (0.5, Cp_q05, "05"), (1.0, Cp_q1, "10")]:
                b_in = results[f"m_{ltag}_{ksuf}"]["b"] if ub else 1.0
                lnB_specs.append((f"{stag}_{ksuf}_{ltag}", Cp_l, r_clean, tlist, ub, b_in, "liu_nat", None, None, lam))
    # Also Pole-free 200 unscaled cross-lambda mixtures (0-offset, dT_C, 4-track) + Birge PF200 & L50
    for t_lbl, tlist, ksuf in [("0-offset", None, "0"), ("dT_C alone", [tc_idx], "C"), ("4-track", t4_list, "4")]:
        for lam, Cp_l, ltag in [(0.0, Cp_q0, "00"), (1.0, Cp_q1, "10")]:
            lnB_specs.append((f"pf_unsc_{ksuf}_{ltag}", Cp_l, r_clean, tlist, False, 1.0, "pole_free", 200.0, 200.0, lam))
    lnB_specs.append(("pf_birge_C", Cp_q1, r_clean, [tc_idx], True, results["pf_10_C"]["b"], "pole_free", 200.0, 200.0, 1.0))
    lnB_specs.append(("L50_birge_C", Cp_q1, r_clean, [tc_idx], True, results["L50_all"]["b"], "liu_nat", 50.0, None, 1.0))

    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        lnB_outs = list(ex.map(_lnB_worker, [s[1:] for s in lnB_specs]))
    lnB_map = {s[0]: r for s, r in zip(lnB_specs, lnB_outs)}

    lnB_raw = lnB_map["raw"]
    print(f"  Liu raw (r=0, Birge MAP nat)      | post_a={lnB_raw['amean']:+.5f}+/-{lnB_raw['astd']:.5f} | "
          f"lnB_CB={lnB_raw['lnB_cb']:+6.2f} | lnB_MC={lnB_raw['lnB_mc']:+6.2f}")
    assert lnB_raw["lnB_cb"] < -8.5

    def print_mix(r0, r1, label):
        mf = max(r0["log_Z_free"], r1["log_Z_free"])
        w0 = np.exp(r0["log_Z_free"] - mf); w1 = np.exp(r1["log_Z_free"] - mf)
        w0, w1 = w0 / (w0 + w1), w1 / (w0 + w1)
        logZ_f_mix = mf + np.log(0.5 * (np.exp(r0["log_Z_free"] - mf) + np.exp(r1["log_Z_free"] - mf)))
        mcb = max(r0["log_Z_cb"], r1["log_Z_cb"])
        logZ_cb_mix = mcb + np.log(0.5 * (np.exp(r0["log_Z_cb"] - mcb) + np.exp(r1["log_Z_cb"] - mcb)))
        mmc = max(r0["log_Z_mc"], r1["log_Z_mc"])
        logZ_mc_mix = mmc + np.log(0.5 * (np.exp(r0["log_Z_mc"] - mmc) + np.exp(r1["log_Z_mc"] - mmc)))
        amix = w0 * r0["amean"] + w1 * r1["amean"]
        var_w = w0 * r0["astd"] ** 2 + w1 * r1["astd"] ** 2
        var_b = w0 * (r0["amean"] - amix) ** 2 + w1 * (r1["amean"] - amix) ** 2
        sd_mix = np.sqrt(var_w + var_b)
        f_arch = 100.0 * var_b / (var_w + var_b)
        print(f"    >>> MIX(0,1) {label:12s}: w=({w0:.3f},{w1:.3f}) | a={amix:+.5f}+/-{sd_mix:.5f} "
              f"(lam-var={f_arch:.1f}%) | lnB_CB={logZ_cb_mix-logZ_f_mix:+6.2f} | lnB_MC={logZ_mc_mix-logZ_f_mix:+6.2f}")
        return f_arch

    for scale_lbl, stag in [("BIRGE-SCALED (within-lambda)", "birge"),
                            ("UNSCALED b=1 (self-consistent cross-lambda, incl. data Jacobian)", "unsc")]:
        print(f"  --- {scale_lbl} ---")
        for t_lbl, ksuf in [("0-offset", "0off"), ("dT_C alone", "dTC"), ("4-track", "4tr")]:
            for lam, ltag in [(0.0, "00"), (0.5, "05"), (1.0, "10")]:
                r = lnB_map[f"{stag}_{ksuf}_{ltag}"]
                print(f"    {t_lbl:11s} lam={lam:.1f} | post_a={r['amean']:+.5f}+/-{r['astd']:.5f} | "
                      f"lnB_CB={r['lnB_cb']:+6.2f} | lnB_MC={r['lnB_mc']:+6.2f}")
            if stag == "unsc":
                f_arch = print_mix(lnB_map[f"unsc_{ksuf}_00"], lnB_map[f"unsc_{ksuf}_10"], t_lbl)
                assert 40.0 < f_arch < 85.0

    print("  --- POLE-FREE 200 UNSCALED b=1 MIXTURES (exact A1/A2 Jacobian) ---")
    for t_lbl, ksuf in [("0-offset", "0"), ("dT_C alone", "C"), ("4-track", "4")]:
        r0, r1 = lnB_map[f"pf_unsc_{ksuf}_00"], lnB_map[f"pf_unsc_{ksuf}_10"]
        print(f"    PF {t_lbl:10s}: lam=0 lnB_CB={r0['lnB_cb']:+6.2f}, lam=1 lnB_CB={r1['lnB_cb']:+6.2f}")
        print_mix(r0, r1, f"PF {t_lbl}")

    lnB_pf = lnB_map["pf_birge_C"]
    lnB_L50 = lnB_map["L50_birge_C"]
    print(f"  Pole-free 200 (lam=1, dT_C, Birge)| post_a={lnB_pf['amean']:+.5f}+/-{lnB_pf['astd']:.5f} | "
          f"lnB_CB={lnB_pf['lnB_cb']:+6.2f} | lnB_MC={lnB_pf['lnB_mc']:+6.2f}")
    print(f"  Liu L~50      (lam=1, dT_C, Birge)| post_a={lnB_L50['amean']:+.5f}+/-{lnB_L50['astd']:.5f} | "
          f"lnB_CB={lnB_L50['lnB_cb']:+6.2f} | lnB_MC={lnB_L50['lnB_mc']:+6.2f}")

    # ==========================================================================
    # 8. POST-SELECTION CALIBRATION & INJECTION-RECOVERY MONTE CARLO
    # ==========================================================================
    print("\n=========================================================================")
    print("8. POST-SELECTION CALIBRATION & INJECTION-RECOVERY MONTE CARLO")
    print("=========================================================================")
    b_ref = results["m_10_dTC"]["b"]
    qt_cb = results["m_10_dTC"]["fc"]["p"]

    def eval_m1_synth(q, alpha_val, dTC_val=0.0):
        tt = t - q["dTl"] * 1e-9 / TL
        if dTC_val != 0.0:
            tt = tt.copy(); tt[tc_idx] -= dTC_val * 1e-9 / TL
        lo = tt < 0; x = np.abs(tt); xa = x ** (-alpha_val)
        return np.where(
            lo,
            q["Pm"] * xa * (1 + q["am"] * x ** 0.53 + q["bm"] * x ** 1.06) * (1 + q["e"] * tt),
            q["Pp"] * xa * (1 + q["ap"] * x ** 0.53 + q["bp"] * x ** 1.06) * (1 + q["e"] * tt),
        ) + q["B"] + q["E"] * tt

    Cp_base_cb_0 = eval_m1_synth(qt_cb, ALPHA_CB, dTC_val=0.0)
    f_127 = fit_m1_dual(t, Cp_q1, sig, iq_arr, ino_arr, r_clean, alpha_fixed=-0.01270, birge=b_ref)
    Cp_base_127_0 = eval_m1_synth(f_127["p"], -0.01270, dTC_val=0.0)
    Cp_base_cb_C_cln = eval_m1_synth(qt_cb, ALPHA_CB, dTC_val=-14.3)
    Cp_base_cb_C_raw = Cp_base_cb_C_cln.copy()
    for iq, ino in s2_pairs:
        Cp_base_cb_C_raw[ino] *= (1.0 + d0_all + d1_all * (dT[iq] * 1e6))

    # 8a. 2000-trial exact covariance-matched look-elsewhere calibration (per-pair r_clean)
    N_NP_MC = 2000
    obs_maxZ = float(np.max(Zs_s2_np))
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for b_idx, b_noise in enumerate((1.0, b_ref)):
            chunk = N_NP_MC // n_workers
            rem = N_NP_MC - chunk * n_workers
            counts = [chunk + (1 if k < rem else 0) for k in range(n_workers)]
            offsets = np.cumsum([0] + counts[:-1])
            base_s = 2026067510 + b_idx * 100000
            tasks = [(int(base_s + offsets[k]), int(counts[k]), Cp_base_cb_0, b_noise, r_clean, r_all4)
                     for k in range(n_workers)]
            maxZs = np.concatenate(list(ex.map(_np_mc_chunk, tasks)))
            p_obs = float(np.mean(maxZs >= obs_maxZ))
            p_3 = float(np.mean(maxZs >= 3.0))
            print(f"  Blind 4-track NP MC (N={N_NP_MC}, noise b={b_noise:.3f}): P(maxZ>=3.0)={p_3:.4f}, "
                  f"P(maxZ>=obs {obs_maxZ:.2f})={p_obs:.4f}, 95th={np.percentile(maxZs,95):.2f}, 99th={np.percentile(maxZs,99):.2f}")
            assert p_obs < 0.025

    # 8b. End-to-end post-selection & injection-recovery MC (N_MC = 60 trials each, deterministic per-trial seeds)
    ws_raw = ([s["p"] for s in results["liu_nat"]["ff"]["branches"].values()],
              [s["p"] for s in results["liu_nat"]["fc"]["branches"].values()])
    ws_0 = ([s["p"] for s in results["m_10_0off"]["ff"]["branches"].values()],
            [s["p"] for s in results["m_10_0off"]["fc"]["branches"].values()])
    ws_sing = [
        ([s["p"] for s in results[k]["ff"]["branches"].values()],
         [s["p"] for s in results[k]["fc"]["branches"].values()])
        for k in ("m_10_dTA", "m_10_dTB", "m_10_dTC", "m_10_dTD")
    ]
    ws_4 = ([s["p"] for s in results["m_10_4tr"]["ff"]["branches"].values()],
            [s["p"] for s in results["m_10_4tr"]["fc"]["branches"].values()])

    N_MC = 60
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        m2_args = [(2026067530 + k, Cp_base_127_0, b_ref, r_clean, r_all4, ws_0, ws_sing, ws_4)
                   for k in range(N_MC)]
        m2_res = list(ex.map(_m2_trial, m2_args))
        m3_args = [(2026067630 + k, Cp_base_cb_C_raw, b_ref, r_zero, r_clean, r_all4, ws_raw, ws_0, ws_sing, ws_4)
                   for k in range(N_MC)]
        m3_res = list(ex.map(_m3_trial, m3_args))

    a2_0 = np.array([x[0] for x in m2_res])
    z2_0 = np.array([x[1] for x in m2_res])
    z2_rule = np.array([x[2] for x in m2_res])
    z2_min4 = np.array([x[3] for x in m2_res])
    z2_4tr = np.array([x[4] for x in m2_res])
    trig2 = int(sum(x[5] for x in m2_res))
    dz_cherry = z2_0 - z2_min4
    dz_rule = z2_0 - z2_rule
    print(f"  Adversarial null (true a=-0.01270, 0 offsets, N={N_MC}):")
    print(f"    0-offset: mean a={np.mean(a2_0):+.5f}+/-{np.std(a2_0):.5f}, mean Z_CB={np.mean(z2_0):.2f}s | "
          f"4-track: mean Z_CB={np.mean(z2_4tr):.2f}s")
    print(f"    Blind rule R(Z>3.0): trig={trig2}/{N_MC} ({100*trig2/N_MC:.1f}%), "
          f"mean Z_CB={np.mean(z2_rule):.2f}s (mean shift={np.mean(dz_rule):+.2f}s)")
    print(f"    Worst-case cherry-pick min_j Z_CB: mean={np.mean(z2_min4):.2f}s "
          f"(mean drop={np.mean(dz_cherry):.2f}s, 95th={np.percentile(dz_cherry,95):.2f}s, max drop={np.max(dz_cherry):.2f}s)")
    assert np.mean(dz_cherry) < 1.0

    a3_raw = np.array([x[0] for x in m3_res]); z3_raw = np.array([x[1] for x in m3_res])
    a3_0 = np.array([x[2] for x in m3_res]); z3_0 = np.array([x[3] for x in m3_res])
    a3_rule = np.array([x[4] for x in m3_res]); z3_rule = np.array([x[5] for x in m3_res])
    a3_C = np.array([x[6] for x in m3_res]); z3_C = np.array([x[7] for x in m3_res])
    a3_4 = np.array([x[8] for x in m3_res]); z3_4 = np.array([x[9] for x in m3_res])
    trig3 = int(sum(x[10] for x in m3_res))
    picks3 = [sum(1 for x in m3_res if x[10] and x[11] == j) for j in range(4)]
    print(f"  Injection-recovery (true a=-0.01525 + S1+S2(1)+S3, N={N_MC}):")
    print(f"    Naive Liu M1 (r=0, raw):   mean a={np.mean(a3_raw):+.5f}+/-{np.std(a3_raw):.5f} (bias={np.mean(a3_raw)-ALPHA_CB:+.5f}), mean Z_CB={np.mean(z3_raw):.2f}s")
    print(f"    S1+S2(1) 0-offset:         mean a={np.mean(a3_0):+.5f}+/-{np.std(a3_0):.5f} (bias={np.mean(a3_0)-ALPHA_CB:+.5f}), mean Z_CB={np.mean(z3_0):.2f}s")
    print(f"    S1+S2(1) Blind R(Z>3.0):   trig={trig3}/{N_MC} (A/B/C/D={picks3}), mean a={np.mean(a3_rule):+.5f}+/-{np.std(a3_rule):.5f}, mean Z_CB={np.mean(z3_rule):.2f}s")
    print(f"    S1+S2(1)+dT_C (oracle):    mean a={np.mean(a3_C):+.5f}+/-{np.std(a3_C):.5f} (bias={np.mean(a3_C)-ALPHA_CB:+.5f}), mean Z_CB={np.mean(z3_C):.2f}s")
    print(f"    S1+S2(1)+4-track (symm):   mean a={np.mean(a3_4):+.5f}+/-{np.std(a3_4):.5f} (bias={np.mean(a3_4)-ALPHA_CB:+.5f}), mean Z_CB={np.mean(z3_4):.2f}s")
    assert np.mean(a3_raw) - ALPHA_CB > 0.0015 and np.mean(z3_raw) > 3.0
    assert abs(np.mean(a3_C) - ALPHA_CB) < 0.0006 and np.mean(z3_C) < 1.3
    assert abs(np.mean(a3_4) - ALPHA_CB) < 0.0008 and np.mean(z3_4) < 1.3

    elapsed = time.perf_counter() - t_start
    print(f"\nALL ASSERTIONS PASSED in {elapsed:.1f} s.")


if __name__ == "__main__":
    main()
