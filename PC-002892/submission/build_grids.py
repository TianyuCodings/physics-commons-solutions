#!/usr/bin/env python3
"""
Standalone grid-building script for Physics Commons PC-002892 (PC-2892):
  Flavor-separated helicity of the light antiquarks and strange sea in the proton.

Builds the compressed numerical payload embedded in verify.py directly from the
eight publicly released LHAPDF6 Monte Carlo grid sets, using ONLY Python 3
standard library, numpy, and scipy (no C++ LHAPDF installation required).

Official public LHAPDF6 download URLs (https://lhapdfsets.web.cern.ch/current/):
  1. https://lhapdfsets.web.cern.ch/current/JAMpol25-PPDF_proton_nlo.tar.gz
     (Cocuzza et al., JAMpol25, arXiv:2506.13616; 409 replicas + central)
  2. https://lhapdfsets.web.cern.ch/current/NNPDFpol20_nnlo_as_01180_mhou.tar.gz
     (Cruz-Martinez et al., NNPDFpol2.0 MHOU, arXiv:2503.11814; 100 replicas + central)
  3. https://lhapdfsets.web.cern.ch/current/NNPDFpol20_nnlo_as_01180.tar.gz
     (Cruz-Martinez et al., NNPDFpol2.0, arXiv:2503.11814; 100 replicas + central)
  4. https://lhapdfsets.web.cern.ch/current/BDSSV24-NNLO.tar.gz
     (Borsa et al., BDSSV24-NNLO, arXiv:2407.11635; 600 replicas + central)
  5. https://lhapdfsets.web.cern.ch/current/MAPPDFpol10NNLO.tar.gz
     (Bertone et al., MAPPDFpol1.0, arXiv:2404.04712; 150 replicas + central)
  6. https://lhapdfsets.web.cern.ch/current/NNPDF40_nnlo_pch_as_01180.tar.gz
     (Ball et al., NNPDF4.0, arXiv:2109.02653; 100 replicas + central)
  7. https://lhapdfsets.web.cern.ch/current/MAPFF10NNLOKAp.tar.gz
     (Abdul Khalek et al., MAPFF1.0 NNLO K+, arXiv:2204.10331; 200 replicas + central)
  8. https://lhapdfsets.web.cern.ch/current/MAPFF10NNLOKAm.tar.gz
     (Abdul Khalek et al., MAPFF1.0 NNLO K-, arXiv:2204.10331; 200 replicas + central)

Usage:
  python3 build_grids.py --grids-dir /path/to/unpacked/lhapdf/sets \
                         --output-npz payload.npz \
                         [--patch-verify verify.py] \
                         [--check-verify verify.py]
"""
import argparse
import base64
import glob
import io
import os
import re
import sys
import time
import zlib
import numpy as np
from scipy.interpolate import CubicSpline


# ==============================================================================
# PURE-PYTHON LHAPDF6 (.info and .dat) PARSER
# ==============================================================================
def parse_lha_info_alphas(info_path):
    """Extract AlphaS_Qs and AlphaS_Vals tables from an LHAPDF6 .info file."""
    with open(info_path, "r", encoding="utf-8") as fh:
        txt = fh.read()
    m_q = re.search(r"AlphaS_Qs:\s*\[([^\]]+)\]", txt, re.S)
    m_v = re.search(r"AlphaS_Vals:\s*\[([^\]]+)\]", txt, re.S)
    if not m_q or not m_v:
        raise ValueError(f"AlphaS_Qs / AlphaS_Vals not found in {info_path}")
    qs = np.array([float(x) for x in m_q.group(1).replace("\n", " ").split(",") if x.strip()], dtype=np.float64)
    vs = np.array([float(x) for x in m_v.group(1).replace("\n", " ").split(",") if x.strip()], dtype=np.float64)
    return qs, vs


def parse_lha_member(dat_path):
    """
    Parse a single LHAPDF6 lhagrid1 .dat file into a list of Q-subgrid blocks:
      [(xs, qs, flav_ids, data), ...]
    where data has shape (len(xs), len(qs), len(flav_ids)) storing x*f(x, Q).
    """
    with open(dat_path, "r", encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    blocks = []
    i = 0
    n = len(lines)
    while i < n and lines[i].strip() != "---":
        i += 1
    i += 1
    while i < n:
        while i < n and not lines[i].strip():
            i += 1
        if i >= n:
            break
        xs = np.fromstring(lines[i], sep=" ", dtype=np.float64)
        qs = np.fromstring(lines[i + 1], sep=" ", dtype=np.float64)
        fl = [int(v) for v in lines[i + 2].split()]
        i += 3
        start = i
        while i < n and lines[i].strip() != "---":
            i += 1
        chunk = " ".join(lines[start:i])
        arr = np.fromstring(chunk, sep=" ", dtype=np.float64)
        arr = arr.reshape(len(xs), len(qs), len(fl))
        blocks.append((xs, qs, fl, arr))
        i += 1
    return blocks


def eval_blocks_at_Q(blocks, Q_val, upper_branch=True):
    """
    Evaluate LHAPDF6 blocks at scale Q_val using cubic spline interpolation in ln(Q)
    within the matching heavy-flavor subgrid (upper_branch selects above threshold when Q == m_q).
    """
    chosen = None
    for xs, qs, fl, arr in blocks:
        if qs[0] - 1e-9 <= Q_val <= qs[-1] + 1e-9:
            chosen = (xs, qs, fl, arr)
            if not upper_branch:
                break
    if chosen is None:
        raise ValueError(f"Q={Q_val} outside grid range")
    xs, qs, fl, arr = chosen
    # Exact grid node check
    idx_exact = np.where(np.abs(qs - Q_val) < 1e-9)[0]
    if len(idx_exact) > 0:
        return xs, fl, arr[:, idx_exact[0], :]
    cs = CubicSpline(np.log(qs), arr, axis=1)
    return xs, fl, cs(np.log(Q_val))


def load_set_at_Qs(grids_dir, set_name, Q_list, include_central=False, upper_branch=True):
    """
    Load all Monte Carlo replicas (members 1..N_rep, plus member 0 if include_central=True)
    evaluated at every Q in Q_list.
    Returns: xs, flav_map, dict {Q: array of shape (N_members, len(xs), len(flavs))}
    """
    sdir = os.path.join(grids_dir, set_name)
    files = sorted(glob.glob(os.path.join(sdir, f"{set_name}_*.dat")))
    if not files:
        raise FileNotFoundError(f"No .dat files found in {sdir}")
    sel_files = files if include_central else files[1:]
    out = {Q: [] for Q in Q_list}
    xs_ref = None
    fl_ref = None
    for fpath in sel_files:
        blocks = parse_lha_member(fpath)
        for Q in Q_list:
            xs, fl, arr = eval_blocks_at_Q(blocks, Q, upper_branch=upper_branch)
            if xs_ref is None:
                xs_ref, fl_ref = xs, fl
            out[Q].append(arr)
    fmap = {pid: j for j, pid in enumerate(fl_ref)}
    return xs_ref, fmap, {Q: np.asarray(out[Q], dtype=np.float64) for Q in Q_list}


# ==============================================================================
# MOMENT INTEGRATION, SMALL-x TAIL AUDIT, AND SVD COMPRESSION HELPERS
# ==============================================================================
def extract_pol_7cols(arr, fmap):
    """
    From (N, nx, nflav) array of x*Delta f, return (N, nx, 7) for:
      [u+, d+, s+, ub, db, g, s-sb]
    where q+ = q + qbar.
    """
    u = arr[:, :, fmap[2]]
    d = arr[:, :, fmap[1]]
    s = arr[:, :, fmap[3]]
    ub = arr[:, :, fmap[-2]]
    db = arr[:, :, fmap[-1]]
    sb = arr[:, :, fmap[-3]]
    g = arr[:, :, fmap[21]]
    return np.stack([u + ub, d + db, s + sb, ub, db, g, s - sb], axis=-1)


def integrate_moments(arr_7, xs, xmin, n_grid=2000):
    """
    Compute first moment integral_{xmin}^{1} Delta f(x) dx = integral_{ln xmin}^{0} [x Delta f(x)] d(ln x)
    using cubic spline interpolation in ln(x) and dense trapezoidal quadrature.
    """
    lx = np.log(xs)
    cs = CubicSpline(lx, arr_7, axis=1)
    grid = np.linspace(np.log(xmin), 0.0, n_grid)
    vals = cs(grid)
    return np.trapezoid(vals, grid, axis=1).astype(np.float32)


def compute_smallx_tails(arr_7, xs, x_hi_mult=5.0, n_fit=12):
    """
    Fit small-x asymptotic power law x*Delta f(x) = A * x^gamma on [x_min, x_hi_mult * x_min]
    for the 5 quark combinations [u+, d+, s+, ub, db].
    Returns:
      tail_pos  : (N, 5) float32 analytic tail y(x_min)/gamma for all same-sign gamma > 1e-4, else 0
      gam       : (N, 5) float32 log-log slope gamma (NaN if sign change/node in [x_min, 5*x_min])
      xmin_val  : (N, 5) float32 values x_min * Delta f(x_min)
      prev_tail : (N, 5) float32 legacy tail (y(x_min)/gamma only if same-sign & gamma > 0.02, else 0)
      prev_int  : (N, 5) uint8 legacy integrability flag (1 if node or gamma > 0.02, else 0)
    """
    lx = np.log(xs)
    xmin = float(xs[0])
    cs = CubicSpline(lx, arr_7[:, :, :5], axis=1)
    x_fit = np.geomspace(xmin, x_hi_mult * xmin, n_fit)
    lx_fit = np.log(x_fit)
    y_fit = cs(lx_fit)  # (N, n_fit, 5)
    N = arr_7.shape[0]
    tail_pos = np.zeros((N, 5), dtype=np.float32)
    prev_tail = np.zeros((N, 5), dtype=np.float32)
    gam = np.full((N, 5), np.nan, dtype=np.float32)
    prev_int = np.zeros((N, 5), dtype=np.uint8)
    xmin_val = arr_7[:, 0, :5].astype(np.float32)

    for k in range(N):
        for j in range(5):
            yk = y_fit[k, :, j]
            if np.all(yk > 0.0) or np.all(yk < 0.0):
                sl = float(np.polyfit(lx_fit, np.log(np.abs(yk)), 1)[0])
                gam[k, j] = sl
                if sl > 1e-4:
                    tail_pos[k, j] = float(yk[0] / sl)
                if sl > 0.02:
                    prev_tail[k, j] = float(yk[0] / sl)
                    prev_int[k, j] = 1
            else:
                # Node (zero-crossing) in [x_min, 5*x_min]: legacy rule marked integrable with 0 tail
                prev_int[k, j] = 1
    return tail_pos, gam, xmin_val, prev_tail, prev_int


def svd_compress(mat, rank, standardize=False):
    """
    Compress (N_rep, D) matrix via mean + rank-k SVD.
    When standardize=True, columns are scaled by their standard deviation prior to
    SVD and rescaled back into Vt so small-amplitude flavors (e.g. unpolarized s, sbar)
    retain full accuracy without changing the reconstruction formula mean + US @ Vt.
    """
    mean = mat.mean(axis=0)
    centered = mat - mean
    if standardize:
        scale = centered.std(axis=0)
        scale = np.where(scale > 1e-12, scale, 1.0)
        U, S, Vt = np.linalg.svd(centered / scale, full_matrices=False)
        r = min(rank, len(S))
        US = U[:, :r] * S[:r]
        Vt_out = Vt[:r, :] * scale
    else:
        U, S, Vt = np.linalg.svd(centered, full_matrices=False)
        r = min(rank, len(S))
        US = U[:, :r] * S[:r]
        Vt_out = Vt[:r, :]
    return mean.astype(np.float32), US.astype(np.float32), Vt_out.astype(np.float32)


# ==============================================================================
# MAIN PAYLOAD BUILDER
# ==============================================================================
def build_payload(grids_dir):
    t0 = time.time()
    payload = {}

    # 1. Alpha_s tables from LHAPDF6 .info files
    as_nn_qs, as_nn_vs = parse_lha_info_alphas(
        os.path.join(grids_dir, "NNPDFpol20_nnlo_as_01180", "NNPDFpol20_nnlo_as_01180.info")
    )
    as_bd_qs, as_bd_vs = parse_lha_info_alphas(
        os.path.join(grids_dir, "BDSSV24-NNLO", "BDSSV24-NNLO.info")
    )
    payload["as_nn_qs"] = as_nn_qs
    payload["as_nn_vs"] = as_nn_vs
    payload["as_bd_qs"] = as_bd_qs
    payload["as_bd_vs"] = as_bd_vs

    # 2. Polarized PDF sets: moments for Section 0 & Pillar A
    print("[1/6] Loading NNPDFpol20_nnlo_as_01180_mhou (100 replicas)...")
    xs, fm, d_nn20m = load_set_at_Qs(grids_dir, "NNPDFpol20_nnlo_as_01180_mhou", [2.0, 10.0])
    a2, a10 = extract_pol_7cols(d_nn20m[2.0], fm), extract_pol_7cols(d_nn20m[10.0], fm)
    for tag, xm in [("1e2", 1e-2), ("5e3", 5e-3), ("1e3", 1e-3), ("1e5", 1e-5), ("1e7", 1e-7)]:
        payload[f"nn20m_Q2_{tag}"] = integrate_moments(a2, xs, xm)
    payload["nn20m_Q10_1e3"] = integrate_moments(a10, xs, 1e-3)

    print("[2/6] Loading NNPDFpol20_nnlo_as_01180 (central + 100 replicas)...")
    Q_pb = [1.0, 1.28, 1.40, 2.0, np.sqrt(10.0), 10.0, 91.2]
    xs_nn, fm_nn, d_nn20_all = load_set_at_Qs(grids_dir, "NNPDFpol20_nnlo_as_01180", Q_pb, include_central=True)
    a2_nn = extract_pol_7cols(d_nn20_all[2.0][1:], fm_nn)
    a10_nn = extract_pol_7cols(d_nn20_all[10.0][1:], fm_nn)
    for tag, xm in [("1e2", 1e-2), ("5e3", 5e-3), ("1e3", 1e-3), ("1e5", 1e-5), ("1e7", 1e-7)]:
        payload[f"nn20_Q2_{tag}"] = integrate_moments(a2_nn, xs_nn, xm)
    payload["nn20_Q10_1e3"] = integrate_moments(a10_nn, xs_nn, 1e-3)

    # Pillar B: NNPDFpol2.0 valence inputs on u-grid (M=250, U_max=11.513) & EKO reference
    U_max, M = 11.513, 250
    u_pb = np.linspace(0.0, U_max, M + 1)
    x_pb = np.exp(-u_pb)
    lx_pb = np.log(x_pb)
    lx_nn = np.log(xs_nn)

    def val_on_pb(arr_Q, fm_, lx_):
        qv = ((arr_Q[:, :, fm_[2]] - arr_Q[:, :, fm_[-2]])
              + (arr_Q[:, :, fm_[1]] - arr_Q[:, :, fm_[-1]])
              + (arr_Q[:, :, fm_[3]] - arr_Q[:, :, fm_[-3]]))
        return CubicSpline(lx_, qv, axis=1)(lx_pb)

    nn_v1_all = val_on_pb(d_nn20_all[1.0], fm_nn, lx_nn)
    payload["pb_nn_c1"] = nn_v1_all[0].astype(np.float32)
    payload["pb_nn_c128"] = val_on_pb(d_nn20_all[1.28][:1], fm_nn, lx_nn)[0].astype(np.float32)
    payload["pb_nn_c140"] = val_on_pb(d_nn20_all[1.40][:1], fm_nn, lx_nn)[0].astype(np.float32)
    m_nn, US_nn, Vt_nn = svd_compress(nn_v1_all[1:], rank=10)
    payload["pb_nn_r_m"], payload["pb_nn_r_US"], payload["pb_nn_r_Vt"] = m_nn, US_nn, Vt_nn

    x_probe = np.array([1e-4, 1e-3, 3e-3, 1e-2, 3e-2, 0.1, 0.2, 0.3, 0.5], dtype=np.float64)
    Q_eko = [2.0, np.sqrt(10.0), 10.0, 91.2]
    eko_ref = np.zeros((4, len(x_probe)), dtype=np.float64)
    eko_m3 = np.zeros(4, dtype=np.float64)
    eko_m5 = np.zeros(4, dtype=np.float64)
    grid_m3 = np.linspace(np.log(1e-3), 0.0, 2000)
    grid_m5 = np.linspace(np.log(1e-5), 0.0, 2500)
    for iq, Qt in enumerate(Q_eko):
        c_sm = d_nn20_all[Qt][0, :, fm_nn[3]] - d_nn20_all[Qt][0, :, fm_nn[-3]]
        cs_sm = CubicSpline(lx_nn, c_sm)
        eko_ref[iq] = cs_sm(np.log(x_probe))
        eko_m3[iq] = float(np.trapezoid(cs_sm(grid_m3), grid_m3))
        eko_m5[iq] = float(np.trapezoid(cs_sm(grid_m5), grid_m5))
    payload["pb_eko_ref"] = eko_ref
    payload["pb_eko_mom3"] = eko_m3
    payload["pb_eko_mom5"] = eko_m5

    print("[3/6] Loading MAPPDFpol10NNLO (150 replicas)...")
    xs_mp, fm_mp, d_mp = load_set_at_Qs(grids_dir, "MAPPDFpol10NNLO", [2.0, 10.0])
    a2_mp, a10_mp = extract_pol_7cols(d_mp[2.0], fm_mp), extract_pol_7cols(d_mp[10.0], fm_mp)
    for tag, xm in [("1e2", 1e-2), ("5e3", 5e-3), ("1e3", 1e-3), ("1e5", 1e-5)]:
        payload[f"mappol_Q2_{tag}"] = integrate_moments(a2_mp, xs_mp, xm)
    payload["mappol_Q10_1e3"] = integrate_moments(a10_mp, xs_mp, 1e-3)

    print("[4/6] Loading BDSSV24-NNLO (central + 600 replicas)...")
    Q_bd = [1.0001, 2.0, np.sqrt(10.0), 10.0, 91.2]
    xs_bd, fm_bd, d_bd_all = load_set_at_Qs(grids_dir, "BDSSV24-NNLO", Q_bd, include_central=True)
    lx_bd = np.log(xs_bd)
    a2_bd = extract_pol_7cols(d_bd_all[2.0][1:], fm_bd)
    a10_bd = extract_pol_7cols(d_bd_all[10.0][1:], fm_bd)
    for tag, xm in [("1e2", 1e-2), ("5e3", 5e-3), ("1e3", 1e-3), ("1e5", 1e-5)]:
        payload[f"bdssv_Q2_{tag}"] = integrate_moments(a2_bd, xs_bd, xm)
    payload["bdssv_Q10_5e3"] = integrate_moments(a10_bd, xs_bd, 5e-3)
    payload["bdssv_Q10_1e3"] = integrate_moments(a10_bd, xs_bd, 1e-3)
    payload["bdssv_Q2_fg"] = integrate_moments(a2_bd, xs_bd, float(xs_bd[0]))
    payload["bdssv_Q10_fg"] = integrate_moments(a10_bd, xs_bd, float(xs_bd[0]))
    bt2, bg2, bx2, bpt2, bpi2 = compute_smallx_tails(a2_bd, xs_bd)
    bt10, bg10, _, bpt10, bpi10 = compute_smallx_tails(a10_bd, xs_bd)
    payload["bdssv_Q2_tail"] = bpt2
    payload["bdssv_Q2_gam"] = bg2
    payload["bdssv_Q2_int"] = bpi2
    payload["bdssv_Q2_tail_pos"] = bt2
    payload["bdssv_Q10_tail"] = bpt10
    payload["bdssv_Q10_gam"] = bg10
    payload["bdssv_Q10_int"] = bpi10

    # Pillar B: BDSSV24 omission audit & valence initial condition at Q0=1.0001
    bd_audit = np.zeros((4, 2), dtype=np.float64)
    for iq, Qt in enumerate(Q_eko):
        arrQ = d_bd_all[Qt][1:]
        bd_audit[iq, 0] = float(np.max(np.abs(arrQ[:, :, fm_bd[3]] - arrQ[:, :, fm_bd[-3]])))
        bd_audit[iq, 1] = float(np.max(np.abs(arrQ[:, :, fm_bd[4]] - arrQ[:, :, fm_bd[-4]])))
    payload["pb_bd_audit"] = bd_audit
    bd_v1_all = val_on_pb(d_bd_all[1.0001], fm_bd, lx_bd)
    payload["pb_bd_c1"] = bd_v1_all[0].astype(np.float32)
    m_bd, US_bd, Vt_bd = svd_compress(bd_v1_all[1:], rank=10)
    payload["pb_bd_r_m"], payload["pb_bd_r_US"], payload["pb_bd_r_Vt"] = m_bd, US_bd, Vt_bd

    print("[5/6] Loading JAMpol25-PPDF_proton_nlo (409 replicas)...")
    xs_jm, fm_jm, d_jm = load_set_at_Qs(grids_dir, "JAMpol25-PPDF_proton_nlo", [2.0, 10.0])
    lx_jm = np.log(xs_jm)
    a2_jm = extract_pol_7cols(d_jm[2.0], fm_jm)
    a10_jm = extract_pol_7cols(d_jm[10.0], fm_jm)
    for tag, xm in [("1e2", 1e-2), ("5e3", 5e-3), ("1e3", 1e-3), ("1e5", 1e-5)]:
        payload[f"jampol_Q2_{tag}"] = integrate_moments(a2_jm, xs_jm, xm)
    payload["jampol_Q10_5e3"] = integrate_moments(a10_jm, xs_jm, 5e-3)
    payload["jampol_Q10_1e3"] = integrate_moments(a10_jm, xs_jm, 1e-3)
    payload["jampol_Q2_fg"] = integrate_moments(a2_jm, xs_jm, float(xs_jm[0]))
    payload["jampol_Q10_fg"] = integrate_moments(a10_jm, xs_jm, float(xs_jm[0]))
    jt2, jg2, jx2, jpt2, jpi2 = compute_smallx_tails(a2_jm, xs_jm)
    jt10, jg10, jx10, jpt10, jpi10 = compute_smallx_tails(a10_jm, xs_jm)
    payload["jampol_Q2_tail_pos"] = jt2
    payload["jampol_Q2_gam"] = jg2
    payload["jampol_Q2_xmin_val"] = jx2
    payload["jampol_Q2_prev_tail"] = jpt2
    payload["jampol_Q2_prev_int"] = jpi2
    payload["jampol_Q10_tail_pos"] = jt10
    payload["jampol_Q10_gam"] = jg10
    payload["jampol_Q10_prev_tail"] = jpt10
    payload["jampol_Q10_prev_int"] = jpi10
    # Verify Eq. (44e): Delta s == Delta sbar across all 409 replicas
    payload["jampol_s_eq44e_diff"] = np.array([
        float(np.max(np.abs(a2_jm[:, :, 6]))),
        float(np.max(np.abs(a10_jm[:, :, 6]))),
    ], dtype=np.float64)

    # 9-point x-profile at Q=2 GeV including exact data lower bound x = 0.005
    x_prof = np.array([1e-3, 3e-3, 5e-3, 1e-2, 3e-2, 0.05, 0.1, 0.2, 0.3], dtype=np.float64)
    j_prof = np.stack([
        CubicSpline(lx_jm, a2_jm[:, :, 2], axis=1)(np.log(x_prof)),  # s+
        CubicSpline(lx_jm, a2_jm[:, :, 3], axis=1)(np.log(x_prof)),  # ub
        CubicSpline(lx_jm, a2_jm[:, :, 4], axis=1)(np.log(x_prof)),  # db
    ], axis=1).astype(np.float32)  # (409, 3, 9)
    payload["jampol_xprof_x"] = x_prof
    payload["jampol_xprof_Q2"] = j_prof

    # 3. Pillar C: Unpolarized PDFs (NNPDF4.0) & Kaon FFs (MAPFF10NNLOKAp/m)
    print("[6/6] Loading NNPDF40_nnlo_pch_as_01180 & MAPFF10NNLOKAp/m...")
    x_pc = np.unique(np.concatenate([
        np.geomspace(1e-3, 0.3, 21),
        np.array([0.003, 0.01, 0.03, 0.05, 0.1, 0.2, 0.3]),
    ]))
    lx_pc = np.log(x_pc)
    payload["pc_x"] = x_pc

    xs_unp, fm_unp, d_unp_all = load_set_at_Qs(grids_dir, "NNPDF40_nnlo_pch_as_01180", [2.0, 10.0], include_central=True)
    lx_unp = np.log(xs_unp)
    zs_ff, fm_ffp, d_ffp = load_set_at_Qs(grids_dir, "MAPFF10NNLOKAp", [2.0, 10.0])
    _,     fm_ffm, d_ffm = load_set_at_Qs(grids_dir, "MAPFF10NNLOKAm", [2.0, 10.0])
    lz_ff = np.log(zs_ff)
    z02_grid = np.linspace(np.log(0.2), np.log(0.8), 600)
    z05_grid = np.linspace(np.log(0.5), np.log(0.8), 400)
    flav6 = [2, -2, 1, -1, 3, -3]   # [u, ub, d, db, s, sb]
    flav4 = [2, -2, 1, -1]          # [u, ub, d, db]

    for Q_tag, Qv in [("Q2", 2.0), ("Q10", 10.0)]:
        # Kaon FFs: z*D_q^{K+}(z) -> integral_{zmin}^{zmax} D(z) dz = integral [z*D(z)] d(ln z)
        ffp_6 = np.stack([d_ffp[Qv][:, :, fm_ffp[p]] for p in flav6], axis=1)  # (200, 6, nz)
        ffm_6 = np.stack([d_ffm[Qv][:, :, fm_ffm[p]] for p in flav6], axis=1)
        cs_p = CubicSpline(lz_ff, ffp_6, axis=2)
        cs_m = CubicSpline(lz_ff, ffm_6, axis=2)
        ff02_p = np.trapezoid(cs_p(z02_grid), z02_grid, axis=2)  # (200, 6)
        ff05_p = np.trapezoid(cs_p(z05_grid), z05_grid, axis=2)
        ff02_m = np.trapezoid(cs_m(z02_grid), z02_grid, axis=2)
        # Charge conjugation check: D_q^{K-} == D_{qbar}^{K+}
        cc_idx = [1, 0, 3, 2, 5, 4]
        cc_max_02 = float(np.max(np.abs(ff02_m - ff02_p[:, cc_idx])))
        cc_max_pts = float(np.max(np.abs(ffm_6 - ffp_6[:, cc_idx, :])))
        payload[f"pc_ff02_{Q_tag}"] = ff02_p.astype(np.float32)
        payload[f"pc_ff05_{Q_tag}"] = ff05_p.astype(np.float32)
        payload[f"pc_ffcc_{Q_tag}"] = np.array([cc_max_02, cc_max_pts], dtype=np.float64)

        # Unpolarized NNPDF4.0 (central + 100 replicas column-standardized SVD rank 30)
        unp6 = np.stack([d_unp_all[Qv][:, :, fm_unp[p]] for p in flav6], axis=1)  # (101, 6, nx)
        unp6_pc = CubicSpline(lx_unp, unp6, axis=2)(lx_pc)
        payload[f"pc_unp_c_{Q_tag}"] = unp6_pc[0].astype(np.float32)
        m_u, US_u, Vt_u = svd_compress(unp6_pc[1:].reshape(100, -1), rank=30, standardize=True)
        payload[f"pc_unp_m_{Q_tag}"] = m_u
        payload[f"pc_unp_US_{Q_tag}"] = US_u
        payload[f"pc_unp_Vt_{Q_tag}"] = Vt_u

        # Polarized BDSSV24 (central 6 flavs + 600 replicas light 4 flavs standardized SVD rank 24)
        bd6_c = np.stack([d_bd_all[Qv][0, :, fm_bd[p]] for p in flav6], axis=0)
        payload[f"pc_bd_c_{Q_tag}"] = CubicSpline(lx_bd, bd6_c, axis=1)(lx_pc).astype(np.float32)
        bd4_r = np.stack([d_bd_all[Qv][1:, :, fm_bd[p]] for p in flav4], axis=1)
        bd4_pc = CubicSpline(lx_bd, bd4_r, axis=2)(lx_pc)
        m_b, US_b, Vt_b = svd_compress(bd4_pc.reshape(600, -1), rank=24, standardize=True)
        payload[f"pc_bd_m_{Q_tag}"] = m_b
        payload[f"pc_bd_US_{Q_tag}"] = US_b
        payload[f"pc_bd_Vt_{Q_tag}"] = Vt_b

        # Polarized JAMpol25 (409 replicas light 4 flavs standardized SVD rank 24)
        jm4_r = np.stack([d_jm[Qv][:, :, fm_jm[p]] for p in flav4], axis=1)
        jm4_pc = CubicSpline(lx_jm, jm4_r, axis=2)(lx_pc)
        m_j, US_j, Vt_j = svd_compress(jm4_pc.reshape(409, -1), rank=24, standardize=True)
        payload[f"pc_jm_m_{Q_tag}"] = m_j
        payload[f"pc_jm_US_{Q_tag}"] = US_j
        payload[f"pc_jm_Vt_{Q_tag}"] = Vt_j

    print(f"Built {len(payload)} arrays from 8 public LHAPDF6 sets in {time.time() - t0:.2f}s.")
    return payload


def encode_payload_b64(payload, line_width=100):
    buf = io.BytesIO()
    np.savez(buf, **payload)
    comp = zlib.compress(buf.getvalue(), level=9)
    b64 = base64.b64encode(comp).decode("ascii")
    return "\n".join(b64[i:i + line_width] for i in range(0, len(b64), line_width))


def decode_verify_payload(verify_path):
    with open(verify_path, "r", encoding="utf-8") as fh:
        txt = fh.read()
    m = re.search(r'PAYLOAD_B64\s*=\s*"""\n?(.*?)\n?"""', txt, re.S)
    if not m:
        raise ValueError(f"PAYLOAD_B64 block not found in {verify_path}")
    raw = zlib.decompress(base64.b64decode("".join(m.group(1).split())))
    with np.load(io.BytesIO(raw)) as npz:
        return {k: npz[k] for k in npz.files}


def patch_verify_payload(verify_path, b64_text):
    with open(verify_path, "r", encoding="utf-8") as fh:
        txt = fh.read()
    new_block = f'PAYLOAD_B64 = """\n{b64_text}\n"""'
    new_txt, n_sub = re.subn(r'PAYLOAD_B64\s*=\s*"""\n?.*?\n?"""', lambda _: new_block, txt, count=1, flags=re.S)
    if n_sub != 1:
        raise RuntimeError(f"Failed to patch PAYLOAD_B64 in {verify_path}")
    with open(verify_path, "w", encoding="utf-8") as fh:
        fh.write(new_txt)
    print(f"Patched PAYLOAD_B64 in {verify_path} ({len(b64_text)} base64 chars).")


def main():
    ap = argparse.ArgumentParser(description="Build verify.py embedded arrays from public LHAPDF6 grids.")
    ap.add_argument("--grids-dir", required=True, help="Directory containing the 8 unpacked LHAPDF6 set folders.")
    ap.add_argument("--output-npz", help="Optional path to save uncompressed .npz archive.")
    ap.add_argument("--output-b64", help="Optional path to save zlib+base64 payload text.")
    ap.add_argument("--patch-verify", help="Optional path to verify.py whose PAYLOAD_B64 will be updated in place.")
    ap.add_argument("--check-verify", help="Optional path to verify.py to verify exact reproduction of every array.")
    args = ap.parse_args()

    payload = build_payload(args.grids_dir)
    if args.output_npz:
        np.savez(args.output_npz, **payload)
        print(f"Saved {args.output_npz}.")
    if args.output_b64 or args.patch_verify:
        b64_text = encode_payload_b64(payload)
        if args.output_b64:
            with open(args.output_b64, "w", encoding="utf-8") as fh:
                fh.write(b64_text + "\n")
            print(f"Saved {args.output_b64} ({len(b64_text)} chars).")
        if args.patch_verify:
            patch_verify_payload(args.patch_verify, b64_text)

    if args.check_verify:
        emb = decode_verify_payload(args.check_verify)
        missing = [k for k in emb if k not in payload]
        extra = [k for k in payload if k not in emb]
        if missing or extra:
            raise AssertionError(f"Key mismatch! missing={missing}, extra={extra}")
        max_rel = 0.0
        for k in emb:
            a, b = np.asarray(payload[k], dtype=np.float64), np.asarray(emb[k], dtype=np.float64)
            assert a.shape == b.shape, f"Shape mismatch on {k}: {a.shape} vs {b.shape}"
            # Handle NaN entries identically (e.g. gamma on node replicas)
            nan_a, nan_b = np.isnan(a), np.isnan(b)
            assert np.array_equal(nan_a, nan_b), f"NaN mask mismatch on {k}"
            fin = ~nan_a
            if np.any(fin):
                diff = float(np.max(np.abs(a[fin] - b[fin])))
                denom = max(1.0, float(np.max(np.abs(b[fin]))))
                rel = diff / denom
                max_rel = max(max_rel, rel)
                assert rel < 1e-5, f"Mismatch on {k}: max_abs={diff}, rel={rel}"
        print(f"[PASS] All {len(emb)} arrays in {args.check_verify} reproduced from public grids (max rel diff = {max_rel:.2e}).")


if __name__ == "__main__":
    main()
