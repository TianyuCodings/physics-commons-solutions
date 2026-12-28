#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-006557 (PC-6557):
Existence of thermodynamically stable on-hull conventional hydride superconductors
with high Tc (> 39 K) at ambient pressure.

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network calls.
Data: ./data/pc6557_bundle.json.gz (CC BY 4.0 extracts from Alexandria PBE 2025.07.02,
      PBEsol 2023.12.29, SCAN 2023.12.29, and QE DFPT ph_3d 2025.08.11).
"""
import gzip
import json
import math
import os
import sys
import time
import numpy as np
from scipy.integrate import quad, simpson
from scipy.optimize import brentq, linprog

KB_EV = 8.617333262e-5
RY_TO_EV = 13.605693122994
RY_TO_K = RY_TO_EV / KB_EV
CM1_TO_EV = 1.239841984332e-4
CM1_TO_K = CM1_TO_EV / KB_EV
RY_TO_CM1 = 109737.31568539
BOHR_TO_A = 0.529177210903
GPA_A3_TO_MEV = 6.241509074


# ==============================================================================
# Core Exact Solvers (Convex Hull LP, Vinet EOS, QE WS-8 Phonons, Matsubara ME)
# ==============================================================================

def solve_hull_lp(entries, target_comp, energy_key='e_raw_pa', exclude_ids=None, filter_fn=None):
    """Exact zero-temperature convex hull LP in one homogeneous DFT energy scale."""
    els = sorted(target_comp.keys())
    tot = float(sum(target_comp.values()))
    b = np.array([target_comp[el] / tot for el in els], dtype=float)
    excl = set(exclude_ids or [])
    by_vec = {}
    for e in entries:
        eid = e.get('id') or e.get('mat_id')
        if eid in excl:
            continue
        if filter_fn is not None and not filter_fn(e):
            continue
        comp = e['comp']
        if not set(comp.keys()).issubset(set(els)):
            continue
        ctot = float(sum(comp.values()))
        vec = tuple(round(comp.get(el, 0.0) / ctot, 10) for el in els)
        ep = float(e[energy_key])
        if vec not in by_vec or ep < by_vec[vec][0]:
            by_vec[vec] = (ep, eid, e.get('formula', ''))
    vecs = list(by_vec.keys())
    A = np.array(vecs, dtype=float).T
    c = np.array([by_vec[v][0] for v in vecs], dtype=float)
    res = linprog(c, A_eq=A, b_eq=b, bounds=(0.0, None), method='highs')
    if not res.success:
        raise RuntimeError(f"LP failed: {res.message}")
    facet = [
        (float(w), by_vec[vecs[i]][2], by_vec[vecs[i]][1], by_vec[vecs[i]][0])
        for i, w in enumerate(res.x) if w > 1e-7
    ]
    return float(res.fun), facet


def vinet_integral_meV_per_H(P_GPa, V0_A3_per_H, K0_GPa, Kp):
    """Exact int_0^P V(P') dP' for Vinet EOS in meV per H atom."""
    def p_of_v(v):
        x = (v / V0_A3_per_H) ** (1.0 / 3.0)
        return 3.0 * K0_GPa * (1.0 - x) / (x * x) * math.exp(1.5 * (Kp - 1.0) * (1.0 - x))

    def v_of_p(p):
        if p <= 1e-12:
            return V0_A3_per_H
        return brentq(lambda v: p_of_v(v) - p, 0.5, V0_A3_per_H, xtol=1e-9)

    val, _ = quad(v_of_p, 0.0, P_GPa, epsabs=1e-7, epsrel=1e-7)
    return val * GPA_A3_TO_MEV, v_of_p(P_GPa)


def eval_qe_fc_ws(rec, dense_n=8):
    """
    Exact QE q2r.x Fortran-ordered force-constant evaluation:
      1) Verifies exact reproduction of DFPT frequencies at all ref_qpts.
      2) Enforces translational ASR and computes exact full commensurate-grid ZPE.
      3) Performs exact QE matdyn.x Wigner-Seitz minimum-image Fourier interpolation
         on a uniform dense_n^3 BZ mesh to obtain ZPE and check dense-BZ stability.
    """
    nat = int(rec['nat'])
    qgrid = [int(x) for x in rec['qgrid']]
    nq = int(np.prod(qgrid))
    fc = np.array(rec['force_constants'], dtype=float).reshape(nat, nat, nq, 3, 3)

    sp_mass = {s[0]: float(s[1]) for s in rec['species']}
    masses = np.array([sp_mass[el] for el in rec['sites_elem']], dtype=float)
    m_inv_sqrt = np.repeat(1.0 / np.sqrt(masses), 3)
    m_mat = np.outer(m_inv_sqrt, m_inv_sqrt)

    lat = np.array(rec['lattice'], dtype=float)
    alat_A = float(rec['celldm0']) * BOHR_TO_A
    lat_alat = lat / alat_A
    fracs = np.array(rec['fracs'], dtype=float)

    # Fortran q2r.x R ordering: i3 outer, i2 middle, i1 inner
    R_arr = np.array(
        [(i1, i2, i3) for i3 in range(qgrid[2]) for i2 in range(qgrid[1]) for i1 in range(qgrid[0])],
        dtype=float
    )

    # 1. Self-test against DFPT frequencies
    max_dfpt_err = 0.0
    for q_cart, f_ref in zip(rec['ref_qpts'], rec['ref_freqs']):
        q_frac = lat_alat @ np.array(q_cart, dtype=float)
        phase = np.exp(-2j * np.pi * (R_arr @ q_frac))
        D = np.einsum('ijrab,r->iajb', fc, phase).reshape(3 * nat, 3 * nat)
        w2 = np.linalg.eigvalsh(0.5 * (D + D.conj().T) * m_mat)
        f_calc = np.sort(np.sign(w2) * np.sqrt(np.abs(w2)) * RY_TO_CM1)
        err = float(np.max(np.abs(f_calc - np.sort(np.array(f_ref, dtype=float)))))
        if err > max_dfpt_err:
            max_dfpt_err = err

    # 2. Translational ASR
    fc_asr = fc.copy()
    asr_res = fc_asr.sum(axis=(1, 2))
    for i in range(nat):
        fc_asr[i, i, 0] -= asr_res[i]

    q_comm = np.array(
        [[i1 / qgrid[0], i2 / qgrid[1], i3 / qgrid[2]]
         for i1 in range(qgrid[0]) for i2 in range(qgrid[1]) for i3 in range(qgrid[2])],
        dtype=float
    )
    comm_f = []
    for q in q_comm:
        phase = np.exp(-2j * np.pi * (R_arr @ q))
        D = np.einsum('ijrab,r->iajb', fc_asr, phase).reshape(3 * nat, 3 * nat)
        w2 = np.linalg.eigvalsh(0.5 * (D + D.conj().T) * m_mat)
        comm_f.append(np.sign(w2) * np.sqrt(np.abs(w2)) * RY_TO_CM1)
    comm_arr = np.array(comm_f)
    zpe_comm = 0.5 * float(np.sum(np.maximum(comm_arr, 0.0))) / (len(q_comm) * nat) * CM1_TO_EV * 1000.0

    # 3. Exact Wigner-Seitz minimum-image mapping on dense_n^3 BZ mesh
    shifts = np.array(
        [[m1 * qgrid[0], m2 * qgrid[1], m3 * qgrid[2]]
         for m1 in (-2, -1, 0, 1, 2) for m2 in (-2, -1, 0, 1, 2) for m3 in (-2, -1, 0, 1, 2)],
        dtype=float
    )
    ws_map = {}
    ws_vecs = []
    triplets = []
    for i in range(nat):
        for j in range(nat):
            dtau = fracs[j] - fracs[i]
            for r in range(nq):
                cand_R = R_arr[r][None, :] + shifts
                dists = np.linalg.norm((cand_R + dtau[None, :]) @ lat, axis=1)
                dmin = float(np.min(dists))
                deg_idx = np.where(np.abs(dists - dmin) < 1e-4)[0]
                w = 1.0 / len(deg_idx)
                for idx in deg_idx:
                    rv = tuple(int(round(x)) for x in cand_R[idx])
                    if rv not in ws_map:
                        ws_map[rv] = len(ws_vecs)
                        ws_vecs.append(rv)
                    triplets.append((i, j, r, ws_map[rv], w))
    n_ws = len(ws_vecs)
    ws_R_arr = np.array(ws_vecs, dtype=float)
    fc_ws = np.zeros((nat, nat, n_ws, 3, 3), dtype=float)
    for i, j, r, k_ws, w in triplets:
        fc_ws[i, j, k_ws] += w * fc_asr[i, j, r]

    g1 = np.arange(dense_n, dtype=float) / dense_n
    q_dense = np.array([[a, b, c] for a in g1 for b in g1 for c in g1], dtype=float)
    phases = np.exp(-2j * np.pi * (q_dense @ ws_R_arr.T))
    fc_ws_mat = np.transpose(fc_ws, (2, 0, 3, 1, 4)).reshape(n_ws, 3 * nat, 3 * nat)
    fc_ws_mat *= m_mat[None, :, :]

    all_f_dense = []
    for s in range(0, len(q_dense), 64):
        D_c = np.tensordot(phases[s:s + 64], fc_ws_mat, axes=([1], [0]))
        D_c = 0.5 * (D_c + np.conj(np.transpose(D_c, (0, 2, 1))))
        w2_c = np.linalg.eigvalsh(D_c)
        all_f_dense.append(np.sign(w2_c) * np.sqrt(np.abs(w2_c)) * RY_TO_CM1)
    arr_d = np.vstack(all_f_dense)
    zpe_ws = 0.5 * float(np.sum(np.maximum(arr_d, 0.0))) / (len(q_dense) * nat) * CM1_TO_EV * 1000.0
    return {
        'max_dfpt_err_cm1': max_dfpt_err,
        'zpe_comm_meV': zpe_comm,
        'zpe_ws8_meV': zpe_ws,
        'fmin_comm_cm1': float(np.min(comm_arr)),
        'fmin_ws8_cm1': float(np.min(arr_d)),
        'fmax_comm_cm1': float(np.max(comm_arr)),
    }


def epc_moments(w_K, a2f, w_cut_K=10.0 * CM1_TO_K):
    mask = w_K > max(w_cut_K, 1e-6)
    w = w_K[mask]
    f = np.maximum(a2f[mask], 0.0)
    lam = float(2.0 * simpson(f / w, x=w))
    if lam <= 0.0:
        return 0.0, 0.0, 0.0
    wlog = float(np.exp((2.0 / lam) * simpson((f / w) * np.log(w), x=w)))
    w2 = float(np.sqrt(max(0.0, (2.0 / lam) * simpson(f * w, x=w))))
    return lam, wlog, w2


def tc_allen_dynes(lam, wlog, w2, mu_star=0.10):
    if lam <= mu_star * (1.0 + 0.62 * lam):
        return 0.0
    f1 = (1.0 + (lam / (2.46 * (1.0 + 3.8 * mu_star))) ** 1.5) ** (1.0 / 3.0)
    f2 = 1.0 + (lam * lam * (w2 / wlog - 1.0)) / (
        lam * lam + (1.82 * (1.0 + 6.3 * mu_star) * (w2 / wlog)) ** 2
    )
    tc_mcm = (wlog / 1.2) * math.exp(-1.04 * (1.0 + lam) / (lam - mu_star * (1.0 + 0.62 * lam)))
    return float(f1 * f2 * tc_mcm)


def max_eliashberg_eig(T, w_K, a2f, mu_star, w_c_K=5802.25, n_max_cap=450, mu_rescale_w0_K=None):
    """Exact full-unstrided linearized isotropic Matsubara Migdal-Eliashberg largest eigenvalue."""
    mask = w_K > 10.0 * CM1_TO_K
    w = w_K[mask]
    f = np.maximum(a2f[mask], 0.0)
    N = max(12, min(n_max_cap, int(math.ceil((w_c_K / (np.pi * T) - 1.0) / 2.0)) + 1))
    if mu_rescale_w0_K is not None and mu_star > 0.0:
        w_N = (2 * N - 1) * np.pi * T
        mu_eff = 1.0 / (1.0 / mu_star + math.log(mu_rescale_w0_K / w_N))
    else:
        mu_eff = mu_star
    m_vals = np.arange(0, 2 * N + 1, dtype=float)
    nu_m = 2.0 * np.pi * T * m_vals
    dw = np.zeros_like(w)
    dw[0] = 0.5 * (w[1] - w[0])
    dw[-1] = 0.5 * (w[-1] - w[-2])
    dw[1:-1] = 0.5 * (w[2:] - w[:-2])
    fw_dw = 2.0 * f * w * dw
    lam_m = np.sum(fw_dw[None, :] / (w[None, :] ** 2 + nu_m[:, None] ** 2), axis=1)
    n_idx = np.arange(N)
    twon1 = 2.0 * n_idx + 1.0
    Z = 1.0 + (2.0 * np.cumsum(lam_m[:N]) - lam_m[0]) / twon1
    K = lam_m[np.abs(n_idx[:, None] - n_idx[None, :])] + lam_m[n_idx[:, None] + n_idx[None, :] + 1] - 2.0 * mu_eff
    scale = 1.0 / np.sqrt(twon1 * Z)
    return float(np.linalg.eigvalsh(K * (scale[:, None] * scale[None, :]))[-1])


def solve_tc_eliashberg(w_K, a2f, mu_star=0.10, w_c_K=5802.25, mu_rescale_w0_K=None):
    lam, wlog, w2 = epc_moments(w_K, a2f)
    if lam <= 0.05:
        return 0.0
    tc_ad = tc_allen_dynes(lam, wlog, w2, min(mu_star, 0.25))
    t_lo = max(0.5, 0.35 * max(tc_ad, 2.0))
    t_hi = max(4.0, 2.0 * max(tc_ad, 8.0))
    if max_eliashberg_eig(t_lo, w_K, a2f, mu_star, w_c_K, mu_rescale_w0_K=mu_rescale_w0_K) <= 1.0:
        if t_lo <= 0.55:
            return 0.0
        t_lo = 0.5
        if max_eliashberg_eig(t_lo, w_K, a2f, mu_star, w_c_K, mu_rescale_w0_K=mu_rescale_w0_K) <= 1.0:
            return 0.0
    while max_eliashberg_eig(t_hi, w_K, a2f, mu_star, w_c_K, mu_rescale_w0_K=mu_rescale_w0_K) > 1.0 and t_hi < 1000.0:
        t_hi *= 2.0
    return float(brentq(
        lambda T: max_eliashberg_eig(T, w_K, a2f, mu_star, w_c_K, mu_rescale_w0_K=mu_rescale_w0_K) - 1.0,
        t_lo, t_hi, xtol=5e-3
    ))


def find_mu_crit(w_K, a2f, T_target=39.0, w_c_K=5802.25):
    if max_eliashberg_eig(T_target, w_K, a2f, 0.0, w_c_K=w_c_K) <= 1.0:
        return 0.0
    if max_eliashberg_eig(T_target, w_K, a2f, 0.60, w_c_K=w_c_K) >= 1.0:
        return 0.60
    return float(brentq(
        lambda m: max_eliashberg_eig(T_target, w_K, a2f, m, w_c_K=w_c_K) - 1.0,
        0.0, 0.60, xtol=1e-4
    ))


# ==============================================================================
# Verification Suites
# ==============================================================================

def main():
    t0 = time.time()
    here = os.path.dirname(os.path.abspath(__file__))
    bundle_path = os.path.join(here, 'data', 'pc6557_bundle.json.gz')
    with gzip.open(bundle_path, 'rt') as f:
        B = json.load(f)

    print("=" * 84)
    print("PC-006557 OFFLINE VERIFICATION SUITE (stdlib + numpy + scipy only, zero network)")
    print("=" * 84)

    # --------------------------------------------------------------------------
    # SUITE 1: Track 1 — All 8 Huang et al. (2025) Fluorite AXH8 Systems
    # --------------------------------------------------------------------------
    print("\n[SUITE 1] Track 1: Reference-Set, Single-Phase Overturn, Cross-Functional & P*dV Audit of AXH8")
    axh8_comps = {
        'BaRhH8': {'Ba': 1, 'Rh': 1, 'H': 8},
        'AcRhH8': {'Ac': 1, 'Rh': 1, 'H': 8},
        'BaIrH8': {'Ba': 1, 'Ir': 1, 'H': 8},
        'AcIrH8': {'Ac': 1, 'Ir': 1, 'H': 8},
        'LaRhH8': {'La': 1, 'Rh': 1, 'H': 8},
        'LaOsH8': {'La': 1, 'Os': 1, 'H': 8},
        'CeOsH8': {'Ce': 1, 'Os': 1, 'H': 8},
        'AcOsH8': {'Ac': 1, 'Os': 1, 'H': 8},
    }
    axh8_drops = {}
    for name, target in axh8_comps.items():
        rec = B['track1_axh8'][name]
        ents = list(rec['lowest_per_comp'].values())
        mp_set = set(rec['mp_comps'])
        # Raw PBE
        e_mp_r, f_mp_r = solve_hull_lp(ents, target, 'e_raw_pa', filter_fn=lambda x: x['formula'] in mp_set)
        e_bin_r, _ = solve_hull_lp(ents, target, 'e_raw_pa', filter_fn=lambda x: x['nelem'] <= 2)
        e_full_r, f_full_r = solve_hull_lp(ents, target, 'e_raw_pa')
        # Corrected PBE
        e_mp_c, _ = solve_hull_lp(ents, target, 'e_corr_pa', filter_fn=lambda x: x['formula'] in mp_set)
        e_bin_c, _ = solve_hull_lp(ents, target, 'e_corr_pa', filter_fn=lambda x: x['nelem'] <= 2)
        e_full_c, _ = solve_hull_lp(ents, target, 'e_corr_pa')

        drop_r_mp = (e_mp_r - e_full_r) * 1000.0
        drop_r_bin = (e_bin_r - e_full_r) * 1000.0
        drop_c_mp = (e_mp_c - e_full_c) * 1000.0
        drop_c_bin = (e_bin_c - e_full_c) * 1000.0

        # Remove-all-facet ternaries robustness (measured against all-binary baseline)
        fac_tern_ids = [fid for _, ff, fid, _ in f_full_r if rec['lowest_per_comp'][ff]['nelem'] == 3]
        e_no_fac, f_no_fac = solve_hull_lp(ents, target, 'e_raw_pa', exclude_ids=fac_tern_ids)
        drop_no_fac = (e_bin_r - e_no_fac) * 1000.0

        axh8_drops[name] = (drop_r_mp, drop_c_mp, drop_r_bin, drop_c_bin, drop_no_fac, f_full_r)
        fac_str = ' + '.join(f"{w:.3f} {ff}" for w, ff, _, _ in f_full_r)
        print(f"  {name:7s}: raw(vs AllBin)={drop_r_bin:6.2f} | raw(vs MP)={drop_r_mp:6.2f} | corr(vs AllBin)={drop_c_bin:6.2f} | rm_facet={drop_no_fac:6.2f} meV/at | facet: {fac_str}")

        # Single-phase add-one overturns for BaRhH8
        if name == 'BaRhH8':
            add_one = []
            for e in ents:
                if e['nelem'] == 3:
                    e1, _ = solve_hull_lp(ents, target, 'e_raw_pa', filter_fn=lambda x, f=e['formula']: x['formula'] in mp_set or x['formula'] == f)
                    add_one.append(((e_mp_r - e1) * 1000.0, e['formula'], e['id'], e['gap']))
            add_one.sort(reverse=True)
            print("    BaRhH8 top-6 single-phase add-one overturns (raw PBE vs MP):")
            for dr, ff, fid, gap in add_one[:6]:
                print(f"      +{ff:10s} ({fid}, gap={gap:.2f} eV) -> {dr:6.2f} meV/at")
            assert abs(add_one[0][0] - 126.89) < 0.05 and add_one[0][1] == 'Ba3H12Rh2'
            assert sum(1 for x in add_one if x[0] > 79.0) >= 6

    # Key assertions on Track 1 raw PBE drops
    assert abs(axh8_drops['BaRhH8'][0] - 133.02) < 0.05
    assert abs(axh8_drops['BaRhH8'][1] - 166.82) < 0.05
    assert abs(axh8_drops['BaRhH8'][4] - 103.14) < 0.05
    assert abs(axh8_drops['AcRhH8'][0] - 148.93) < 0.05
    assert abs(axh8_drops['AcRhH8'][1] - 190.35) < 0.05
    assert abs(axh8_drops['AcRhH8'][4] - 116.84) < 0.05
    assert abs(axh8_drops['BaIrH8'][2] - 161.99) < 0.05
    assert abs(axh8_drops['BaIrH8'][0] - 0.00) < 0.05  # Ba3Ir2H12 is already in MP!
    assert abs(axh8_drops['BaIrH8'][4] - 106.24) < 0.05  # Removing Ba3Ir2H12 still leaves +106.24 meV/at!
    assert abs(axh8_drops['AcIrH8'][0] - 201.41) < 0.05
    assert abs(axh8_drops['LaRhH8'][0] - 118.69) < 0.05
    assert abs(axh8_drops['LaOsH8'][0] - 68.89) < 0.05
    assert abs(axh8_drops['CeOsH8'][0] - 50.92) < 0.05
    assert abs(axh8_drops['AcOsH8'][0] - 45.42) < 0.05

    # Cross-functional PBEsol 2023 & SCAN 2023 check (both as-is and with molecular H2 shift -0.80 eV/H)
    print("\n  Cross-functional PBEsol 2023 & SCAN 2023 AXH8 drops (raw_db vs restored mol-H2 -0.80 eV/H):")
    for fname in ('pbesol_2023', 'scan_2023'):
        for name in ('BaRhH8', 'BaIrH8', 'LaRhH8'):
            ents = B['track1_xfunc'][name][fname]
            ents_mol = [
                {**e, 'e_raw_pa': e['e_raw_pa'] - 0.80} if set(e['comp'].keys()) == {'H'} else e
                for e in ents
            ]
            eb1, _ = solve_hull_lp(ents, axh8_comps[name], 'e_raw_pa', filter_fn=lambda x: x['nelem'] <= 2)
            ef1, _ = solve_hull_lp(ents, axh8_comps[name], 'e_raw_pa')
            eb2, fb2 = solve_hull_lp(ents_mol, axh8_comps[name], 'e_raw_pa', filter_fn=lambda x: x['nelem'] <= 2)
            ef2, ff2 = solve_hull_lp(ents_mol, axh8_comps[name], 'e_raw_pa')
            d1, d2 = (eb1 - ef1) * 1000.0, (eb2 - ef2) * 1000.0
            wH_bin = sum(w for w, ff, _, _ in fb2 if ff in ('H', 'H2'))
            wH_ful = sum(w for w, ff, _, _ in ff2 if ff in ('H', 'H2'))
            print(f"    {fname:11s} {name:7s}: raw_db={d1:6.2f} | molH2={d2:6.2f} meV/at | dw_H={wH_bin - wH_ful:+.3f} | facet={[(round(w,3), ff) for w, ff, _, _ in ff2]}")
            if fname == 'scan_2023' and name == 'BaRhH8':
                # Pure-H2-independent reaction (dw_H == 0 identically!)
                assert abs(wH_bin - wH_ful) < 1e-6
                assert abs(d2 - 122.80) < 0.05
            if fname == 'pbesol_2023' and name == 'BaRhH8':
                assert abs(d2 - 91.03) < 0.05
            if fname == 'scan_2023' and name == 'BaIrH8':
                assert abs(d2 - 202.74) < 0.05

    # Exact P*dV bounds using Loubeyre (1996) and Silvera (1980) solid-H2 Vinet EOS
    print("\n  Exact P*dV upper bounds (Loubeyre 1996 & Silvera 1980 solid-H2 Vinet EOS):")
    int_L_3, _ = vinet_integral_meV_per_H(3.0, 25.433 / (2 * 0.602214076), 0.162, 6.813)
    int_L_10, _ = vinet_integral_meV_per_H(10.0, 25.433 / (2 * 0.602214076), 0.162, 6.813)
    int_S_3, _ = vinet_integral_meV_per_H(3.0, 23.140 / (2 * 0.602214076), 0.186, 7.000)
    int_S_10, _ = vinet_integral_meV_per_H(10.0, 23.140 / (2 * 0.602214076), 0.186, 7.000)
    pv_BaIr_3 = 0.400 * int_L_3
    pv_AcIr_3 = 0.200 * int_L_3
    pv_AcRh_10 = 0.200 * int_L_10
    print(f"    int_0^3GPa  V_H dP = {int_S_3:.1f}–{int_L_3:.1f} meV/H -> max H2 PV gain: BaIrH8(3GPa)={pv_BaIr_3:.1f} << 162.0; AcIrH8(3GPa)={pv_AcIr_3:.1f} << 201.4 meV/at")
    print(f"    int_0^10GPa V_H dP = {int_S_10:.1f}–{int_L_10:.1f} meV/H -> max H2 PV gain: AcRhH8(10GPa)={pv_AcRh_10:.1f} << 148.9 (raw) / 206 (Pires) meV/at")
    assert pv_BaIr_3 < 78.0 and pv_BaIr_3 < axh8_drops['BaIrH8'][2]
    assert pv_AcIr_3 < 40.0 and pv_AcIr_3 < axh8_drops['AcIrH8'][2]
    assert pv_AcRh_10 < 96.0 and pv_AcRh_10 < axh8_drops['AcRhH8'][2]

    # --------------------------------------------------------------------------
    # SUITE 2: Track 1B — Pure-H Vertex Defects, Corner-Lifting Theorem & 389 Pareto Audit
    # --------------------------------------------------------------------------
    print("\n[SUITE 2] Track 1B: Pure-H Vertex Defects, Corner-Lifting Theorem & 389-Hydride Pareto Audit")
    ph = B['pure_H_audit']
    dE_met_H = (ph['pbe_2025_met_H_Fd3m']['e_raw_pa'] - ph['pbe_2025_mol_H2_P1']['e_raw_pa']) * 1000.0
    dE_mp_corr = ph['pbe_2025_mol_H2_P1']['correction_pa'] * 1000.0
    print(f"  Defect 1 (PBEsol/SCAN 2023): sole H entry is metallic Fd-3m agm003279035 (d_HH={ph['pbesol_2023_sole_H'][0]['d_HH_A']} A), +{dE_met_H:.2f} meV/H above molecular H2!")
    print(f"  Defect 2 (PBE 2025 energy_corrected): shifts pure H2 up by +{dE_mp_corr:.3f} meV/H (solid hydrides unshifted)!")
    assert abs(dE_met_H - 798.96) < 0.05
    assert abs(dE_mp_corr - 152.341) < 0.01
    assert len(ph['pbesol_2023_sole_H']) == 1 and ph['pbesol_2023_sole_H'][0]['mat_id'] == 'agm003279035'
    assert len(ph['scan_2023_sole_H']) == 1 and ph['scan_2023_sole_H'][0]['mat_id'] == 'agm003279035'

    # Recompute exact raw PBE E_hull, 2023-comp ablation, and verify convexity + corner-lifting derivative
    print("\n  Exact RAW PBE vs DB_corr E_hull & 2023-comp ablation (6 false positives + 4 on-hull + top near-hull):")
    raw_ehulls = {}
    for lbl, cr in B['cand_records'].items():
        sub = B['subsystems_pbe'][cr['subsys']]
        eh_hull_raw, fac_raw = solve_hull_lp(sub, cr['comp'], 'e_raw_pa', exclude_ids=[cr['mat_id']])
        diff_raw = (cr['e_raw_pa'] - eh_hull_raw) * 1000.0
        raw_ehulls[lbl] = (diff_raw, fac_raw)
        # Convexity theorem check: for every off-hull unshifted solid hydride, E_hull(raw) >= E_hull(corr)
        if cr['eh_db_corr_meV'] > 0.0:
            assert diff_raw >= cr['eh_db_corr_meV'] - 0.02, f"Convexity violated on {lbl}: {diff_raw} < {cr['eh_db_corr_meV']}"
        # Verify Corner-Lifting exact derivative dE_hull / dE_H = -w_H (for infinitesimal shift eps = +1 meV/H)
        w_H = sum(w for w, ff, _, _ in fac_raw if ff in ('H', 'H2'))
        sub_eps = [{**e, 'e_raw_pa': e['e_raw_pa'] + 0.001} if set(e['comp'].keys()) == {'H'} else e for e in sub]
        eh_eps, _ = solve_hull_lp(sub_eps, cr['comp'], 'e_raw_pa', exclude_ids=[cr['mat_id']])
        diff_eps = (cr['e_raw_pa'] - eh_eps) * 1000.0
        deriv = (diff_eps - diff_raw) / 1.0
        assert abs(deriv - (-w_H)) < 1e-4, f"Corner-lifting derivative mismatch on {lbl}: {deriv} vs {-w_H}"

        # 2023 PBEsol composition ablation for the 6 false positives + Li2PdH3
        abl_str = ""
        if cr['category'].startswith('fp_') or lbl == 'Li2PdH3_Immm':
            eh_23, _ = solve_hull_lp(sub, cr['comp'], 'e_raw_pa', exclude_ids=[cr['mat_id']], filter_fn=lambda x: x['in_pbesol2023'])
            diff_23 = (cr['e_raw_pa'] - eh_23) * 1000.0
            abl_str = f" | @2023_comps={diff_23:6.2f}"
        print(f"    {lbl:14s} ({cr['mat_id']}): DB_corr={cr['eh_db_corr_meV']:6.2f} | RAW_PBE={diff_raw:+7.2f}{abl_str} | w_H={w_H:.3f}")

    # Key assertions on Suite 2
    assert abs(raw_ehulls['LiPtH3'][0] - (-1.96)) < 0.05
    assert abs(raw_ehulls['LaGa2H2'][0] - (-9.58)) < 0.05
    assert abs(raw_ehulls['Nb2OsH2'][0] - (-1.58)) < 0.05
    assert abs(raw_ehulls['Rh3H8'][0] - (+11.59)) < 0.05  # Falsely on-hull ONLY due to +152 meV/H H2 shift!
    assert abs(raw_ehulls['Mg2PtH6'][0] - 207.58) < 0.05
    assert abs(raw_ehulls['Mg2RhH6'][0] - 50.27) < 0.05
    assert abs(raw_ehulls['RbCdH3'][0] - 109.22) < 0.05
    assert abs(raw_ehulls['Al2MnH6'][0] - 102.03) < 0.05
    assert abs(raw_ehulls['Al2ReH6'][0] - 133.14) < 0.05
    assert abs(raw_ehulls['KCdH3'][0] - 92.44) < 0.05
    assert abs(raw_ehulls['Li2PdH3_Immm'][0] - 26.78) < 0.05
    assert abs(raw_ehulls['LaPt2H8'][0] - 62.04) < 0.05
    assert abs(raw_ehulls['NaPt4H12'][0] - 68.00) < 0.05
    assert abs(raw_ehulls['PbPdPt2H7'][0] - 118.94) < 0.05
    assert abs(raw_ehulls['Mg2IrH6'][0] - 85.49) < 0.05

    # Full 389-hydride Pareto check
    p377 = B['pareto_377']
    m12 = B['missing_12_verified']
    assert len(p377) == 377 and len(m12) == 12
    min_eh_all = min(min(r[2] for r in p377), min(r[2] for r in m12))
    p16 = [r for r in p377 if (r[5] or 0.0) >= 39.0]
    min_eh_16 = min(r[2] for r in p16)
    min_id_16 = next(r for r in p16 if r[2] == min_eh_16)
    print(f"\n  Full 389/389 (>=39 K) Pareto Audit: 0 on-hull; min E_hull(mu*=0.10) = {min_eh_all:.2f} meV/at (Li2PdH3);")
    print(f"    min E_hull(Tc_El(0.16)>=39 K) = {min_eh_16:.2f} meV/at DB ({min_id_16[0]} {min_id_16[1]}, 50.27 meV/at raw PBE)!")
    assert abs(min_eh_all - 26.78) < 0.02
    assert abs(min_eh_16 - 49.74) < 0.02 and min_id_16[0] == 'agm002153628'

    # --------------------------------------------------------------------------
    # SUITE 3: Track 2 — Exact QE Force-Constants WS-8 Phonons & ZPE Balances
    # --------------------------------------------------------------------------
    print("\n[SUITE 3] Track 2: Exact QE Force-Constants Wigner-Seitz 8x8x8 BZ Interpolation & ZPE Audit")
    zpe_res = {}
    max_dfpt_err_global = 0.0
    for lbl, rec in B['track2_fc'].items():
        zr = eval_qe_fc_ws(rec, dense_n=8)
        zpe_res[lbl] = zr
        max_dfpt_err_global = max(max_dfpt_err_global, zr['max_dfpt_err_cm1'])
        flag = "  <-- HIDDEN WS8 IMAGINARY INSTABILITY!" if zr['fmin_ws8_cm1'] < -20.0 else ""
        print(f"  {lbl:14s} ({rec['mat_id']}): dfpt_err={zr['max_dfpt_err_cm1']:.4f} cm-1 | ZPE(comm={zr['zpe_comm_meV']:6.2f}, ws8={zr['zpe_ws8_meV']:6.2f}) meV/at | fmin_ws8={zr['fmin_ws8_cm1']:7.1f} cm-1{flag}")

    assert max_dfpt_err_global < 0.01, f"DFPT freq reproduction failed: {max_dfpt_err_global}"
    # Verify all 3 hidden dense-BZ dynamical instabilities
    assert zpe_res['LaPt2H8']['fmin_ws8_cm1'] < -400.0
    assert zpe_res['PbPdPt2H7']['fmin_ws8_cm1'] < -220.0
    assert zpe_res['RbCdH3']['fmin_ws8_cm1'] < -140.0

    # Key ZPE energy balances
    d_Li2PdH3_poly = (26.78 - 15.35) + (zpe_res['Li2PdH3_Immm']['zpe_ws8_meV'] - zpe_res['Li2PdH3_C2m']['zpe_ws8_meV'])
    zpe_LiH_needed = 3.0 * (zpe_res['Li2PdH3_Immm']['zpe_ws8_meV'] + 26.78) - 2.0 * zpe_res['LiPdH2_onhull']['zpe_ws8_meV']
    eh_Li2PdH3_zpe = 26.78 + zpe_res['Li2PdH3_Immm']['zpe_ws8_meV'] - (2.0 / 3.0 * zpe_res['LiPdH2_onhull']['zpe_ws8_meV'] + 1.0 / 3.0 * 125.0)
    eh_PdH_rs_zpe = 34.88 + (zpe_res['PdH_rs_Fm3m']['zpe_ws8_meV'] - zpe_res['PdH_zb_onhull']['zpe_ws8_meV'])
    eh_Mg2RhH6_zpe_lo = raw_ehulls['Mg2RhH6'][0] + zpe_res['Mg2RhH6']['zpe_ws8_meV'] - (8.0 / 9.0 * zpe_res['Mg2RhH5_onhull']['zpe_ws8_meV'] + 1.0 / 9.0 * 155.0)
    eh_Mg2RhH6_zpe_hi = raw_ehulls['Mg2RhH6'][0] + zpe_res['Mg2RhH6']['zpe_ws8_meV'] - (8.0 / 9.0 * zpe_res['Mg2RhH5_onhull']['zpe_ws8_meV'] + 1.0 / 9.0 * 135.0)
    zpe_Mg2IrH7_needed = (9.0 / 5.0) * (zpe_res['Mg2IrH6']['zpe_ws8_meV'] + raw_ehulls['Mg2IrH6'][0] - (4.0 / 9.0) * 135.0)

    print(f"\n  ZPE Balance Highlights (max DFPT self-test error across 29 crystals = {max_dfpt_err_global:.4f} cm^-1):")
    print(f"    1. Li2PdH3 (Immm vs C2/m polymorph): static +11.43 -> ZPE-incl +{d_Li2PdH3_poly:.2f} meV/at (still above C2/m!)")
    print(f"       Li2PdH3 (Immm vs LiH+LiPdH2): ZPE-incl +{eh_Li2PdH3_zpe:.2f} meV/at (closing hull would need ZPE(LiH) >= {zpe_LiH_needed:.1f} meV/at!)")
    print(f"    2. Rock-salt PdH vs zinc-blende PdH: static +34.88 + dZPE ({zpe_res['PdH_rs_Fm3m']['zpe_ws8_meV']-zpe_res['PdH_zb_onhull']['zpe_ws8_meV']:.2f}) = {eh_PdH_rs_zpe:.2f} meV/at (flips on-hull; anharmonicity kills Tc 41.6->9 K!)")
    print(f"    3. Mg2RhH6 vs 8/9 Mg2RhH5 + 1/9 H2(135-155 meV/H): static +50.27 -> ZPE-incl +{eh_Mg2RhH6_zpe_lo:.2f} to +{eh_Mg2RhH6_zpe_hi:.2f} meV/at")
    print(f"    4. Mg2IrH6 vs 4/9 Mg2IrH5 + 5/9 Mg2IrH7: closing +85.49 meV/at requires unphysical ZPE(Mg2IrH7) >= {zpe_Mg2IrH7_needed:.1f} meV/at!")
    assert d_Li2PdH3_poly > 6.5 and eh_Li2PdH3_zpe > 16.0 and zpe_LiH_needed > 175.0
    assert eh_PdH_rs_zpe < -20.0
    assert eh_Mg2RhH6_zpe_lo > 42.0 and zpe_Mg2IrH7_needed > 275.0

    # --------------------------------------------------------------------------
    # SUITE 4: Track 3 — Exact Unstrided Matsubara Migdal-Eliashberg & BaRhH8 Coulomb Bounds
    # --------------------------------------------------------------------------
    print("\n[SUITE 4] Track 3: Exact Unstrided Matsubara Migdal-Eliashberg Audit & BaRhH8 Coulomb Fragility")
    el_out = {}
    for lbl, rec in B['track3_a2f'].items():
        w_K = np.array(rec['freqs_Ry'], dtype=float) * RY_TO_K
        a2f = np.array(rec['a2f_dos6'], dtype=float)
        lam, wlog, w2 = epc_moments(w_K, a2f)
        tc10 = solve_tc_eliashberg(w_K, a2f, 0.10, w_c_K=5802.25)
        tc16 = solve_tc_eliashberg(w_K, a2f, 0.16, w_c_K=5802.25)
        tc20 = solve_tc_eliashberg(w_K, a2f, 0.20, w_c_K=5802.25)
        mc39 = find_mu_crit(w_K, a2f, 39.0, w_c_K=5802.25)
        tc10_wc10 = solve_tc_eliashberg(w_K, a2f, 0.10, w_c_K=10.0 * float(w_K[-1]), mu_rescale_w0_K=5802.25)
        el_out[lbl] = (lam, wlog, tc10, tc16, tc20, mc39, tc10_wc10)
        db10 = rec['db_TcEl_010']
        sm_str = ""
        if 'a2f_dos1' in rec:
            t_d1 = solve_tc_eliashberg(w_K, np.array(rec['a2f_dos1'], dtype=float), 0.10, w_c_K=5802.25)
            t_d10 = solve_tc_eliashberg(w_K, np.array(rec['a2f_dos10'], dtype=float), 0.10, w_c_K=5802.25)
            sm_str = f" | dos1..10={t_d1:.1f}..{t_d10:.1f} K"
        print(f"  {lbl:14s}: lam={lam:4.2f} wlog={wlog:5.0f} K | El(0.10)={tc10:5.2f} (db={str(db10):6s}, wc10={tc10_wc10:5.2f}) | El(0.16)={tc16:5.2f} | El(0.20)={tc20:5.2f} | mu*39={mc39:.4f}{sm_str}")

    # Key Track 3 assertions
    assert abs(el_out['LiPtH3'][2] - 17.55) < 0.15 and el_out['LiPtH3'][2] < 20.0
    assert abs(el_out['LaGa2H2'][2] - 14.51) < 0.15
    assert abs(el_out['Nb2OsH2'][2] - 13.92) < 0.15
    assert abs(el_out['Rh3H8'][2] - 9.12) < 0.15
    assert el_out['Ba2RhH6'][2] == 0.0 and el_out['Ba2IrH6'][2] == 0.0
    assert abs(el_out['Li2PdH3_Immm'][2] - 45.38) < 0.10 and el_out['Li2PdH3_Immm'][3] < 39.0 and abs(el_out['Li2PdH3_Immm'][5] - 0.1408) < 0.002
    assert abs(el_out['Mg2RhH6'][2] - 53.74) < 0.15 and el_out['Mg2RhH6'][3] > 39.0 and abs(el_out['Mg2RhH6'][5] - 0.1691) < 0.002
    assert abs(el_out['Mg2IrH6'][2] - 60.65) < 0.15 and abs(el_out['Mg2IrH6'][5] - 0.2114) < 0.002
    # Cutoff rescaling invariance check on Li2PdH3_Immm and LaGa2H2 (< 0.4 K)
    assert abs(el_out['Li2PdH3_Immm'][2] - el_out['Li2PdH3_Immm'][6]) < 0.35
    assert abs(el_out['LaGa2H2'][2] - el_out['LaGa2H2'][6]) < 0.10

    # Spectral-shape-independent BaRhH8 Coulomb fragility (lambda=0.80, Tc_El(0.10)=52 K / Tc_AD(0.10)=49.6 K)
    print("\n  BaRhH8 Independent Coulomb-Fragility Bounds (lambda=0.80, Huang Tc_El=52.0 K / Pires Tc_AD=49.6 K):")
    for ratio in (1.0, 1.3):
        wl_p = brentq(lambda x: tc_allen_dynes(0.80, x, ratio * x, 0.10) - 49.6, 200, 3000)
        mc_p = brentq(lambda m: tc_allen_dynes(0.80, wl_p, ratio * wl_p, m) - 39.0, 0.05, 0.30)
        wl_h = brentq(lambda x: tc_allen_dynes(0.80, x, ratio * x, 0.10) - 52.0, 200, 3000)
        mc_h = brentq(lambda m: tc_allen_dynes(0.80, wl_h, ratio * wl_h, m) - 39.0, 0.05, 0.30)
        print(f"    Allen-Dynes (w2/wlog={ratio:.1f}): mu*_crit(Pires 49.6K)={mc_p:.4f} | mu*_crit(Huang 52.0K)={mc_h:.4f}")
        assert 0.130 < mc_p < 0.135 and 0.136 < mc_h < 0.141

    w_syn = np.linspace(15.0, 2200.0, 800) * CM1_TO_K
    ba_shapes = [
        ('Extremal single Einstein', lambda w: np.exp(-0.5 * ((w / CM1_TO_K - 1000.0) / 35.0) ** 2)),
        ('Huang Fig.5e 3-band', lambda w: 0.08 * np.exp(-0.5 * ((w / CM1_TO_K - 170) / 40) ** 2)
                                        + 0.55 * np.exp(-0.5 * ((w / CM1_TO_K - 800) / 140) ** 2)
                                        + 0.90 * np.exp(-0.5 * ((w / CM1_TO_K - 1550) / 180) ** 2)),
        ('Broad flat 300-1900cm-1', lambda w: ((w / CM1_TO_K >= 300) & (w / CM1_TO_K <= 1900)).astype(float)),
    ]
    for sname, sfn in ba_shapes:
        f0 = sfn(w_syn)
        l0, _, _ = epc_moments(w_syn, f0)
        f0 = f0 * (0.80 / l0)
        sc = brentq(lambda s: solve_tc_eliashberg(w_syn * s, f0, 0.10, w_c_K=5802.25) - 52.0, 0.4, 2.5, xtol=1e-4)
        ws = w_syn * sc
        mc = find_mu_crit(ws, f0, 39.0, w_c_K=5802.25)
        t16 = solve_tc_eliashberg(ws, f0, 0.16, w_c_K=5802.25)
        t20 = solve_tc_eliashberg(ws, f0, 0.20, w_c_K=5802.25)
        print(f"    Matsubara ME [{sname:24s}]: mu*_crit(39K)={mc:.4f} | Tc(0.16)={t16:.2f} K | Tc(0.20)={t20:.2f} K")
        assert mc < 0.160 and t16 < 39.0

    # Morel-Anderson narrow-band renormalization for gapped/narrow-band hydrides (w_c = 0.23 eV)
    mu_ma_2eV = 0.30 / (1.0 + 0.30 * math.log(2.0 / 0.23))
    mu_ma_1p5eV = 0.30 / (1.0 + 0.30 * math.log(1.5 / 0.23))
    print(f"    Morel-Anderson (mu_bare=0.30, w_c=0.23 eV): E_eff=2.0 eV -> mu*={mu_ma_2eV:.3f}; E_eff=1.5 eV -> mu*={mu_ma_1p5eV:.3f} (> mu*_crit)")
    assert mu_ma_2eV > 0.16 and mu_ma_1p5eV > 0.18

    print("\n" + "=" * 84)
    print(f"ALL SUITES PASSED (0 assertion failures) in {time.time() - t0:.2f} s!")
    print("=" * 84)


if __name__ == '__main__':
    main()
