#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons problem PC-006556 (PC-6556):
  "Ambient-pressure synthesis and superconductivity of predicted metastable multinary hydrides"

Requirements: Python 3 stdlib + numpy + scipy ONLY. Zero network access. CWD-independent.
Loads raw CC-BY-4.0 primary DFT/DFPT datasets bundled in ./data/pc6556_bundle.json.gz via
Path(__file__).resolve().parent and live-recomputes from scratch:
  1. Stage-0 Baseline: Raw vs corrected Alexandria PBE 2025 LP convex hulls across all 53/53
     Cerqueira et al. (2024) metastable multinary hydrides (+ 6 binaries), molecular-H2 adduct
     elimination (40/40 -> 0/40), independent correction-free MatPES 0 GPa cross-validation,
     and 53/53 same-composition lower-energy / insulating polymorph audit.
  2. Track 2 Exact QE DFPT Audit (all 62 raw force-constant crystals):
     - Exact coarse-grid DFPT eigenvalue reproduction (< 0.01 cm^-1); verifies 0/50 tested
       multinaries (and 0/5 binaries) have any imaginary frequency on non-Gamma coarse q-points,
       and verifies none of TiHMg3, Cs2NaSnH6, Rb2AlHgH6, Pb2CuRuH6 is below -20 cm^-1 on the
       computed 3x3x3 grid.
     - Both simple-ASR and symmetric crystal-ASR 8x8x8 Wigner-Seitz (WS8) interpolation audit;
       all off-grid dips are labeled strictly as unconfirmed Fourier-interpolation flags and are
       NOT used to eliminate any phase.
     - Rotation-invariant finite-difference Voigt bulk moduli K_V^DFPT (simple & crystal ASR)
       and exact harmonic ZPE balances.
     - Exact unstrided linearized Matsubara Migdal-Eliashberg Tc(mu*=0.10, 0.16) and mu*_crit(20 K)
       across ALL THREE a2F broadenings (a2F.dos2, a2F.dos6, a2F.dos10), explicitly separating
       the 3/11 broadening-robust dropouts (<20 K at all three broadenings) from the 8/11
       broadening-sensitive dos6 dropouts, and enforcing exact catalog agm_id separation between
       DFPT-untested catalog NaPdH3 (agm003068400, SG 227) and auxiliary Pm-3m NaPdH3 (agm002496294).
  3. Track 1 EOS Calibration & Single-Crossing Volume-Turnover No-Go Criterion Audit:
     - In-sample BM2 calibration (12 persistent MatPES hydrides, MAE = 6.7 meV/at) and
       out-of-sample DFPT-K_V -> 50 GPa benchmark (5 hydrides, MAE = 50.0 meV/at).
     - 84-hydride MatPES 50 GPa Zen volume bounds (global & cation-class).
     - Exact analytical single-crossing & monotonicity audit of dV_rxn(P, 300 K) across all 53
       multinaries on [0, 150 GPa] (including the Na2AuH4 multi-crossing counterexample).
     - Unmasked 0 K MatPES-50 table for ALL 27/53 non-No-Go multinaries (zero phases excluded by
       unconfirmed WS8 interpolation or broadening-sensitive dos6 Eliashberg cutoffs).
  4. Track 3 Full-Hull 0-50 GPa Audit (300 K & 1000 K), Bulk-Modulus Sensitivity of Named Examples
     AND Al2ReH6 (explicitly marking Al2ReH6 pressure windows UNRESOLVED inside the 50 meV/at
     out-of-sample EOS error), R-3m vs Fm-3m X2MH7 comparison, exact MatPES 50 GPa pseudo-hull
     depths, and complete full-hull 0-50 GPa audit of all 20 remaining non-No-Go phases (plus
     confirmation that the 3 WS8-flagged No-Go phases are also full-hull closed).
"""
import gzip
import json
import math
import os
import re
import time
from pathlib import Path
for _env_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")
import numpy as np
from scipy.integrate import simpson
from scipy.optimize import brentq, linprog

# ---------- Physical Constants (CODATA 2018 / exact SI) ----------
KB_EV = 8.617333262e-5
RY_TO_EV = 13.605693122994
RY_TO_K = RY_TO_EV / KB_EV
CM1_TO_EV = 1.239841984332e-4
CM1_TO_K = CM1_TO_EV / KB_EV
RY_TO_CM1 = 109737.31568539
BOHR_TO_A = 0.529177210903
EV_A3_TO_GPA = 160.2176634
RY_BOHR3_TO_GPA = (RY_TO_EV / (BOHR_TO_A**3)) * EV_A3_TO_GPA
NA = 6.02214076e23
R_J = 8.31451  # Joubert (2010) / Hagelstein (2015) Table 4
E_CHARGE = 1.602176634e-19

# Joubert (2010) H2 EOS parameters (verbatim from Hagelstein 2015, Table 4, Eqs. 5 & 19)
JOUBERT_A = [4.29e-6, 6.35e-6, 4.25e-6, -1.50e-6, -1.63e-6]
JOUBERT_B = [5.35e8, 4.21e9, 3.99e10, 2.90e7, 8.02e7]
JOUBERT_C = 2.479e-6

# Single-phase ambient K0 floors (GPa) preventing cross-transition spg0!=spg50 softening artifacts
SINGLE_PHASE_K0_FLOOR = {
    "Li": 12.0, "Na": 7.5, "K": 3.7, "Rb": 2.9, "Cs": 2.1,
    "Ca": 17.5, "Sr": 12.0, "Ba": 9.6, "Mg": 35.0, "Al": 76.0,
    "LiH": 32.0, "NaH": 22.0, "KH": 15.6, "RbH": 12.0, "CsH": 9.5,
    "MgH2": 50.0, "CaH2": 42.0, "SrH2": 32.0, "BaH2": 26.0,
    "AlH3": 42.0, "BeH2": 28.0,
}

# Known cross-ID same-polymorph twins between PBE 2025 (cerqueira_59) and MatPES 50 GPa (m50)
MATPES50_SAME_PHASE_TWINS = {
    "agm002153625": "agm082052020",  # Fm-3m Mg2NiH6 (SG 225)
}


def fibonacci_sphere(n=64):
    idx = np.arange(n, dtype=float) + 0.5
    phi = np.arccos(1.0 - 2.0 * idx / n)
    theta = np.pi * (1.0 + 5.0**0.5) * idx
    return np.stack([np.sin(phi) * np.cos(theta), np.sin(phi) * np.sin(theta), np.cos(phi)], axis=1)


FIB_DIRS = fibonacci_sphere(64)


def parse_formula(fstr):
    out = {}
    for el, cnt in re.findall(r"([A-Z][a-z]?)(\d*)", fstr):
        out[el] = out.get(el, 0) + (int(cnt) if cnt else 1)
    return out


# ---------- Equations of State ----------
def ideal_h2_dmu_H_1bar_eV(T):
    if T <= 1e-6:
        return 0.0
    kB = 1.380649e-23
    h = 6.62607015e-34
    m = 2.0 * 1.00784 * 1.66053906660e-27
    P0 = 1e5
    lam_th = h / math.sqrt(2.0 * math.pi * m * kB * T)
    q_tr = kB * T / (P0 * lam_th**3)
    Z_rot = sum((2 * J + 1) * math.exp(-J * (J + 1) * 85.32 / T) for J in range(60)) / 2.0
    Z_vib = 1.0 / (1.0 - math.exp(-6332.0 / T))
    return 0.5 * (-kB * T * math.log(q_tr * Z_rot * Z_vib)) / E_CHARGE


def vinet_h2_dH_eV(P_GPa, V0_cm3=25.43, K0=0.162, Kp=6.813):
    V0_A3_H = V0_cm3 * 1e24 / (2.0 * NA)
    eta = 1.5 * (Kp - 1.0)
    if P_GPa <= 1e-12:
        return 0.0, V0_A3_H

    def f(y):
        return 3.0 * K0 * ((1.0 - y) / (y * y)) * math.exp(eta * (1.0 - y)) - P_GPa

    y = brentq(f, 0.1, 1.0, xtol=1e-12)
    V_A3_H = V0_A3_H * (y**3)
    dE = (9.0 * K0 * V0_A3_H / (eta * eta)) * (1.0 - (1.0 - eta * (1.0 - y)) * math.exp(eta * (1.0 - y)))
    return (P_GPa * V_A3_H + dE) / EV_A3_TO_GPA, V_A3_H


def joubert_dmu_H_eV(P_GPa, T):
    if T <= 1e-6:
        return vinet_h2_dH_eV(P_GPa)[0]
    if P_GPa <= 1e-4:
        return ideal_h2_dmu_H_1bar_eV(T)
    P0 = 1e5
    P_Pa = P_GPa * 1e9

    def int_ni(P):
        return sum(a * b * (1.0 - math.exp(-P / b)) for a, b in zip(JOUBERT_A, JOUBERT_B)) + JOUBERT_C * P

    dG_Jmol = R_J * T * math.log(P_Pa / P0) + (int_ni(P_Pa) - int_ni(P0))
    return ideal_h2_dmu_H_1bar_eV(T) + 0.5 * dG_Jmol / (NA * E_CHARGE)


def joubert_vH_A3(P_GPa, T):
    """Exact analytical molar volume per H atom v_H(P,T) = d(mu_H)/dP in A^3/H."""
    if T <= 1e-6:
        return vinet_h2_dH_eV(P_GPa)[1]
    P_Pa = max(P_GPa, 1e-4) * 1e9
    Vm_H2 = R_J * T / P_Pa + sum(a * math.exp(-P_Pa / b) for a, b in zip(JOUBERT_A, JOUBERT_B)) + JOUBERT_C
    return 0.5 * Vm_H2 * 1e30 / NA


def bm2_int_VdP_eV(P_GPa, V0, K0):
    if P_GPa <= 1e-12:
        return 0.0, V0
    if K0 is None or K0 > 1e8:
        return P_GPa * V0 / EV_A3_TO_GPA, V0

    def f(x):
        return 1.5 * K0 * (x**(7.0 / 3.0) - x**(5.0 / 3.0)) - P_GPa

    x_hi = 2.0
    while f(x_hi) < 0:
        x_hi *= 2.0
    x = brentq(f, 1.0, x_hi, xtol=1e-11)
    V = V0 / x
    dE = (9.0 / 8.0) * K0 * V0 * ((x**(2.0 / 3.0) - 1.0)**2)
    return (P_GPa * V + dE) / EV_A3_TO_GPA, V


def K0_from_V0_V50(V0, V50):
    if V50 >= V0 * 0.999:
        return 1e6
    x = V0 / V50
    return 50.0 / (1.5 * (x**(7.0 / 3.0) - x**(5.0 / 3.0)))


def bm2_back_from_50(P_GPa, H50, V50, K0):
    def f50(x):
        return 1.5 * K0 * (x**(7.0 / 3.0) - x**(5.0 / 3.0)) - 50.0

    x_hi = 2.0
    while f50(x_hi) < 0:
        x_hi *= 2.0
    x50 = brentq(f50, 1.0, x_hi, xtol=1e-11)
    V0 = V50 * x50
    i50, _ = bm2_int_VdP_eV(50.0, V0, K0)
    iP, _ = bm2_int_VdP_eV(P_GPa, V0, K0)
    return H50 - (i50 - iP)


# ---------- Convex Hull Linear Programming ----------
def solve_lp_hull(entries, target_comp, energy_key="e_raw_pa"):
    els = sorted(target_comp.keys())
    tot = sum(target_comp.values())
    b_eq = np.array([target_comp[el] / tot for el in els])
    sub = [e for e in entries if set(e["comp"].keys()) <= set(els)]
    A = np.zeros((len(els), len(sub)))
    c = np.zeros(len(sub))
    for j, e in enumerate(sub):
        nt = sum(e["comp"].values())
        for i, el in enumerate(els):
            A[i, j] = e["comp"].get(el, 0.0) / nt
        c[j] = e[energy_key]
    res = linprog(c, A_eq=A, b_eq=b_eq, bounds=(0, None), method="highs")
    assert res.success, f"LP failed for {target_comp}"
    facet = [(sub[j], float(res.x[j])) for j in range(len(sub)) if res.x[j] > 1e-7]
    return float(res.fun), facet


# ---------- Exact Unstrided Linearized Matsubara Migdal-Eliashberg ----------
def epc_moments(w_K, a2f, w_cut_K=10.0 * CM1_TO_K):
    mask = w_K > max(w_cut_K, 1e-6)
    w = w_K[mask]
    f = np.maximum(a2f[mask], 0.0)
    lam = float(2.0 * simpson(f / w, x=w))
    if lam <= 1e-6:
        return 0.0, 0.0, 0.0
    wlog = float(np.exp((2.0 / lam) * simpson((f / w) * np.log(w), x=w)))
    w2 = float(np.sqrt(max(0.0, (2.0 / lam) * simpson(f * w, x=w))))
    return lam, wlog, w2


def build_eliashberg_kernel_ph(T, w_K, a2f, w_c_K=5802.25, n_max_cap=None):
    mask = w_K > 10.0 * CM1_TO_K
    w = w_K[mask]
    f = np.maximum(a2f[mask], 0.0)
    if n_max_cap is None:
        n_max_cap = 450 if T < 10.0 else 260
    N = int(math.ceil((w_c_K / (np.pi * T) - 1.0) / 2.0)) + 1
    N = max(12, min(N, n_max_cap))
    m_vals = np.arange(0, 2 * N + 1, dtype=float)
    nu_m = 2.0 * np.pi * T * m_vals
    w2 = w * w
    dw = np.zeros_like(w)
    dw[0] = 0.5 * (w[1] - w[0])
    dw[-1] = 0.5 * (w[-1] - w[-2])
    dw[1:-1] = 0.5 * (w[2:] - w[:-2])
    fw_dw = 2.0 * f * w * dw
    lam_m = np.sum(fw_dw[None, :] / (w2[None, :] + nu_m[:, None]**2), axis=1)
    n_idx = np.arange(N)
    twon1 = 2.0 * n_idx + 1.0
    csum = np.cumsum(lam_m[:N])
    Z = 1.0 + (2.0 * csum - lam_m[0]) / twon1
    idx_diff = np.abs(n_idx[:, None] - n_idx[None, :])
    idx_sum = n_idx[:, None] + n_idx[None, :] + 1
    K_ph = lam_m[idx_diff] + lam_m[idx_sum]
    scale = 1.0 / np.sqrt(twon1 * Z)
    K_ph_sym = K_ph * (scale[:, None] * scale[None, :])
    return K_ph_sym, scale, N


def max_eliashberg_eig(T, w_K, a2f, mu_star, w_c_K=5802.25, n_max_cap=None, mu_rescale_w0_K=None):
    K_ph_sym, scale, N = build_eliashberg_kernel_ph(T, w_K, a2f, w_c_K, n_max_cap)
    if mu_rescale_w0_K is not None and mu_star > 0:
        w_N = (2 * N - 1) * np.pi * T
        mu_eff = 1.0 / (1.0 / mu_star + math.log(mu_rescale_w0_K / w_N))
    else:
        mu_eff = mu_star
    K_sym = K_ph_sym - 2.0 * mu_eff * np.outer(scale, scale)
    return float(np.linalg.eigvalsh(K_sym)[-1])


def solve_tc(w_K, a2f, mu_star, w_c_K=5802.25, mu_rescale_w0_K=None, t_hi_hint=None):
    if max_eliashberg_eig(2.0, w_K, a2f, mu_star, w_c_K, mu_rescale_w0_K=mu_rescale_w0_K) <= 1.0:
        return 0.0
    t_hi = t_hi_hint if (t_hi_hint is not None and t_hi_hint > 2.5) else 40.0
    while max_eliashberg_eig(t_hi, w_K, a2f, mu_star, w_c_K, mu_rescale_w0_K=mu_rescale_w0_K) > 1.0 and t_hi < 500.0:
        t_hi *= 2.0
    if t_hi >= 500.0:
        return t_hi
    return float(brentq(lambda T: max_eliashberg_eig(T, w_K, a2f, mu_star, w_c_K, mu_rescale_w0_K=mu_rescale_w0_K) - 1.0, 2.0, t_hi, xtol=5e-3))


def find_mu_crit(w_K, a2f, T_target=20.0, w_c_K=5802.25):
    """Exact critical mu* solving max_eig(K_ph_sym - 2*mu*s*s^T) = 1 via exact rank-1 secular identity."""
    K_ph_sym, scale, _ = build_eliashberg_kernel_ph(T_target, w_K, a2f, w_c_K)
    vals, vecs = np.linalg.eigh(K_ph_sym)
    if vals[-1] <= 1.0:
        return 0.0
    if vals[-2] >= 1.0:
        return 0.60
    proj2 = (vecs.T @ scale)**2
    # Secular equation: 1 / (2*mu*) = sum_k proj2[k] / (vals[k] - 1.0)
    denom = 2.0 * float(np.sum(proj2 / (vals - 1.0)))
    if denom <= 0.0:
        return 0.60
    return float(min(0.60, max(0.0, 1.0 / denom)))


# ---------- Exact WS8 Phonon Audit (Raw Coarse + Simple-ASR + Crystal-ASR + Voigt K_V) ----------
def analyze_dfpt_crystal(rec, dense_n=8):
    nat = len(rec["sites"])
    qgrid = rec["qgrid"]
    nq = int(np.prod(qgrid))
    fc = np.array(rec["fc"], dtype=float).reshape(nat, nat, nq, 3, 3)
    sp_mass = {s[0]: float(s[1]) for s in rec["species"]}
    masses_ry = np.array([sp_mass[s] for s in rec["sites"]], dtype=float)
    m_inv_sqrt = np.repeat(1.0 / np.sqrt(masses_ry), 3)
    m_mat = np.outer(m_inv_sqrt, m_inv_sqrt)

    lat = np.array(rec["lat"], dtype=float)
    vol_A3 = abs(float(np.linalg.det(lat)))
    vol_bohr3 = vol_A3 / (BOHR_TO_A**3)
    alat_A = float(rec["celldm0"]) * BOHR_TO_A
    lat_alat = lat / alat_A
    fracs = np.array(rec["fracs"], dtype=float)
    R_arr = np.array([(i1, i2, i3) for i3 in range(qgrid[2]) for i2 in range(qgrid[1]) for i1 in range(qgrid[0])], dtype=float)

    # 1. Exact coarse-grid DFPT reproduction check (before ASR), separating Gamma vs non-Gamma
    max_err = 0.0
    fmin_coarse_all = 1e9
    fmin_coarse_gamma = 1e9
    fmin_coarse_nongamma = 1e9
    for d in rec["dyn"]:
        q_vec = np.array(d["q"], dtype=float)
        q_frac = lat_alat @ q_vec
        phase = np.exp(-2j * np.pi * (R_arr @ q_frac))
        D = np.einsum("ijrab,r->iajb", fc, phase).reshape(3 * nat, 3 * nat)
        w2 = np.linalg.eigvalsh(0.5 * (D + D.conj().T) * m_mat)
        f_calc = np.sort(np.sign(w2) * np.sqrt(np.abs(w2)) * RY_TO_CM1)
        f_ref = np.sort(np.array(d["f"], dtype=float))
        max_err = max(max_err, float(np.max(np.abs(f_calc - f_ref))))
        fm = float(np.min(f_ref))
        fmin_coarse_all = min(fmin_coarse_all, fm)
        if np.linalg.norm(q_vec) < 1e-8:
            fmin_coarse_gamma = min(fmin_coarse_gamma, fm)
        else:
            fmin_coarse_nongamma = min(fmin_coarse_nongamma, fm)

    # 2. Both translational ASR schemes:
    #    (a) QE simple ASR: subtract sum_{j,R} C(i,j,R) from on-site C(i,i,0)
    fc_simp = fc.copy()
    asr_res = fc_simp.sum(axis=(1, 2))
    for i in range(nat):
        fc_simp[i, i, 0] -= asr_res[i]

    #    (b) Symmetric crystal ASR: iterative projection preserving C(i,j,R,a,b)=C(j,i,-R,b,a)
    r_idx_map = {(int(R_arr[r, 0]), int(R_arr[r, 1]), int(R_arr[r, 2])): r for r in range(nq)}
    neg_r = np.array([r_idx_map[((-int(R_arr[r, 0])) % qgrid[0],
                                 (-int(R_arr[r, 1])) % qgrid[1],
                                 (-int(R_arr[r, 2])) % qgrid[2])] for r in range(nq)])
    fc_crys = 0.5 * (fc + np.transpose(fc[:, :, neg_r], (1, 0, 2, 4, 3)))
    for _ in range(500):
        res = fc_crys.sum(axis=(1, 2))
        if np.max(np.abs(res)) < 1e-11:
            break
        fc_crys -= res[:, None, None, :, :] / (nat * nq)
        fc_crys = 0.5 * (fc_crys + np.transpose(fc_crys[:, :, neg_r], (1, 0, 2, 4, 3)))

    # Exact Wigner-Seitz minimum-image mapping with boundary degeneracy weights
    shifts = np.array([[m1 * qgrid[0], m2 * qgrid[1], m3 * qgrid[2]]
                       for m1 in (-2, -1, 0, 1, 2) for m2 in (-2, -1, 0, 1, 2) for m3 in (-2, -1, 0, 1, 2)], dtype=float)
    ws_map, ws_vecs, triplets = {}, [], []
    for i in range(nat):
        for j in range(nat):
            dtau = fracs[j] - fracs[i]
            for r in range(nq):
                cand_R = R_arr[r][None, :] + shifts
                cand_cart = (cand_R + dtau[None, :]) @ lat
                dists = np.linalg.norm(cand_cart, axis=1)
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

    # 3. Dense 8x8x8 WS8 BZ diagonalization (time-reversal paired for exact 2x speedup) + ZPE + Voigt K_V
    g1 = np.arange(dense_n, dtype=float) / dense_n
    q_dense = np.array([[a, b, c] for a in g1 for b in g1 for c in g1], dtype=float)
    # Pair q and (-q mod 1) since D(-q) = D(q)* has identical eigenvalues
    q_idx_map = {(int(round(q[0] * dense_n)) % dense_n,
                  int(round(q[1] * dense_n)) % dense_n,
                  int(round(q[2] * dense_n)) % dense_n): idx for idx, q in enumerate(q_dense)}
    uniq_idx, uniq_w = [], []
    seen = set()
    for idx, q in enumerate(q_dense):
        key = (int(round(q[0] * dense_n)) % dense_n,
               int(round(q[1] * dense_n)) % dense_n,
               int(round(q[2] * dense_n)) % dense_n)
        if key in seen:
            continue
        neg_key = ((-key[0]) % dense_n, (-key[1]) % dense_n, (-key[2]) % dense_n)
        seen.add(key)
        if neg_key == key:
            uniq_idx.append(idx)
            uniq_w.append(1.0)
        else:
            seen.add(neg_key)
            uniq_idx.append(idx)
            uniq_w.append(2.0)
    q_uniq = q_dense[uniq_idx]
    w_uniq = np.array(uniq_w, dtype=float)
    phases = np.exp(-2j * np.pi * (q_uniq @ ws_R_arr.T))

    R_cart_bohr = (ws_R_arr @ lat) / BOHR_TO_A
    rho_ry = float(np.sum(masses_ry)) / vol_bohr3
    sqrt_m = np.sqrt(masses_ry / np.sum(masses_ry))
    u_long = (sqrt_m[None, :, None] * FIB_DIRS[:, None, :]).reshape(len(FIB_DIRS), 3 * nat)
    ph_q1 = np.exp(-1j * (0.015 * (FIB_DIRS @ R_cart_bohr.T)))
    ph_q2 = np.exp(-1j * (0.030 * (FIB_DIRS @ R_cart_bohr.T)))
    dq2 = 0.030**2 - 0.015**2

    def eval_fc(fci):
        fc_ws = np.zeros((nat, nat, n_ws, 3, 3), dtype=float)
        for i, j, r, k_ws, w in triplets:
            fc_ws[i, j, k_ws] += w * fci[i, j, r]
        fc_ws_mat = np.transpose(fc_ws, (2, 0, 3, 1, 4)).reshape(n_ws, 3 * nat, 3 * nat) * m_mat[None, :, :]
        all_f = []
        for s in range(0, len(q_uniq), 64):
            D_c = np.tensordot(phases[s:s + 64], fc_ws_mat, axes=([1], [0]))
            D_c = 0.5 * (D_c + np.conj(np.transpose(D_c, (0, 2, 1))))
            w2_c = np.linalg.eigvalsh(D_c)
            all_f.append(np.sign(w2_c) * np.sqrt(np.abs(w2_c)) * RY_TO_CM1)
        arr = np.vstack(all_f)
        zpe_meV = 0.5 * float(np.sum(w_uniq[:, None] * np.maximum(arr, 0.0))) / (len(q_dense) * nat) * CM1_TO_EV * 1000.0
        qmin_i = int(np.argmin(np.min(arr, axis=1)))
        fmin_ws8 = float(np.min(arr[qmin_i]))
        q_min = q_uniq[qmin_i]
        on_coarse = all(abs(q_min[k] * qgrid[k] - round(q_min[k] * qgrid[k])) < 1e-6 for k in range(3))

        def acoustic_proj(ph):
            D = np.tensordot(ph, fc_ws_mat, axes=([1], [0]))
            D = 0.5 * (D + np.conj(np.transpose(D, (0, 2, 1))))
            vals, vecs = np.linalg.eigh(D)
            w2 = vals[:, :3]
            ov2 = np.abs(np.einsum("da,dam->dm", u_long, vecs[:, :, :3]))**2
            return np.sum(ov2 * w2, axis=1), np.sum(w2, axis=1)

        w2L1, w2tr1 = acoustic_proj(ph_q1)
        w2L2, w2tr2 = acoustic_proj(ph_q2)
        rho_L = rho_ry * float(np.mean((w2L2 - w2L1) / dq2)) * RY_BOHR3_TO_GPA
        rho_tr = rho_ry * float(np.mean((w2tr2 - w2tr1) / dq2)) * RY_BOHR3_TO_GPA
        K_V = (5.0 / 3.0) * rho_L - (2.0 / 3.0) * rho_tr
        return fmin_ws8, q_min, on_coarse, zpe_meV, K_V

    fmin_s, qmin_s, onc_s, zpe_s, kv_s = eval_fc(fc_simp)
    fmin_c, qmin_c, onc_c, zpe_c, kv_c = eval_fc(fc_crys)

    return {
        "max_err": max_err,
        "fmin_coarse": fmin_coarse_all,
        "fmin_coarse_gamma": fmin_coarse_gamma,
        "fmin_coarse_nongamma": fmin_coarse_nongamma,
        "fmin_ws8": fmin_s, "q_min": [round(float(x), 4) for x in qmin_s], "on_coarse": onc_s,
        "fmin_ws8_crys": fmin_c, "q_min_crys": [round(float(x), 4) for x in qmin_c],
        "zpe_meV": zpe_s, "K_V_GPa": kv_s, "K_V_crys_GPa": kv_c,
        "qgrid": qgrid, "v_pa_dfpt": vol_A3 / nat,
    }


def cation_class(comp):
    els = set(comp.keys())
    if els & {"K", "Rb", "Cs"}:
        return "K/Rb/Cs"
    if "Na" in els:
        return "Na"
    if "Li" in els:
        return "Li"
    if els & {"Mg", "Ca", "Sr", "Ba"}:
        return "Mg/Ca/Sr/Ba"
    return "Other"


def sign_changes(arr):
    s = np.sign(arr)
    s = s[s != 0]
    return [(int(s[i]), int(s[i + 1])) for i in range(len(s) - 1) if s[i] != s[i + 1]]


def main():
    t0 = time.time()
    bundle_path = Path(__file__).resolve().parent / "data" / "pc6556_bundle.json.gz"
    with gzip.open(bundle_path, "rt") as f:
        B = json.load(f)

    cerq = B["cerqueira_59"]
    cand_pbe = B["cand_pbe"]
    poly_audit = B["poly_audit"]
    k0_matpes = B["k0_matpes"]
    p25 = B["hull_pbe25"]
    m0 = B["hull_matpes_p000"]
    m50 = B["hull_matpes_p050"]
    extra_pbe = B["extra_pbe25_phases"]
    dfpt_raw = B["dfpt_raw"]

    multinaries = [c for c in cerq if len(parse_formula(c["formula"])) >= 3]
    binaries = [c for c in cerq if len(parse_formula(c["formula"])) == 2]
    assert len(multinaries) == 53 and len(binaries) == 6, "Expected 53 multinaries + 6 binaries"

    # Point 2 exact catalog ID assertions for NaPdH3:
    multi_ids = {c["agm_id"] for c in multinaries}
    assert "agm003068400" in multi_ids and "agm003068400" not in dfpt_raw, "Catalog NaPdH3 (agm003068400) has no DFPT"
    assert "agm002496294" not in multi_ids and "agm002496294" in dfpt_raw, "Pm-3m NaPdH3 (agm002496294) is auxiliary only"

    # Verify analytical joubert_vH_A3 against finite-difference derivative of joubert_dmu_H_eV
    for P_t in (1.0, 10.0, 50.0, 100.0):
        eps = 1e-3
        num_v = (joubert_dmu_H_eV(P_t + eps, 300.0) - joubert_dmu_H_eV(P_t - eps, 300.0)) / (2.0 * eps) * EV_A3_TO_GPA
        assert abs(num_v - joubert_vH_A3(P_t, 300.0)) < 1e-5

    print("================================================================================")
    print("PC-006556 OFFLINE VERIFICATION: 53 CERQUEIRA ET AL. (2024) MULTINARY HYDRIDES")
    print("================================================================================")

    # =========================================================================
    # SECTION 1: STAGE-0 BASELINE — PURE-H2 DISTORTION, ADDUCTS & MATPES 0 GPa
    # =========================================================================
    el_p25 = {list(e["comp"].keys())[0]: e for e in p25 if len(e["comp"]) == 1}
    el_m0 = {list(e["comp"].keys())[0]: e for e in m0 if len(e["comp"]) == 1}
    el_m50 = {list(e["comp"].keys())[0]: e for e in m50 if len(e["comp"]) == 1}
    dH_el_m50 = {el: el_m50[el]["e_raw_pa"] - el_m0[el]["e_raw_pa"] for el in el_m50 if el in el_m0}
    E_H_RAW = el_p25["H"]["e_raw_pa"]
    E_H_CORR = el_p25["H"]["e_corr_pa"]
    h2_shift_meV = (E_H_CORR - E_H_RAW) * 1000.0

    adducts = [e for e in p25 if len(e["comp"]) > 1 and (e.get("dhh_min", 99.0) or 99.0) < 0.90]
    adducts_on_raw = 0
    for ad in adducts:
        eh_r, _ = solve_lp_hull(p25, ad["comp"], "e_raw_pa")
        if (ad["e_raw_pa"] - eh_r) * 1000.0 < 0.05:
            adducts_on_raw += 1
    m0_adducts = [e for e in m0 if len(e["comp"]) > 1 and (e.get("dhh_min", 99.0) or 99.0) < 0.90]
    assert abs(h2_shift_meV - 152.341) < 0.01
    assert len(adducts) == 40 and adducts_on_raw == 0 and len(m0_adducts) == 0

    print("\n[1] Stage-0 Convex Hull Baseline & Molecular-H2 Distortion Audit:")
    print(f"    Alexandria PBE 2025 pure-H2 shift: +{h2_shift_meV:.3f} meV/H (E_raw={E_H_RAW:.6f}, E_corr={E_H_CORR:.6f} eV/H)")
    print(f"    Physisorbed molecular-H2 adducts (d_HH < 0.90 A): {len(adducts)}/40 on corrected hull -> {adducts_on_raw}/40 on raw hull (MatPES 0 GPa: {len(m0_adducts)}/{len(m0)})")

    m0_dHf = []
    for e in m0:
        ne = sum(e["comp"].values())
        ec = dict(e)
        ec["dHf"] = e["e_raw_pa"] - sum((v / ne) * el_m0[el]["e_raw_pa"] for el, v in e["comp"].items())
        m0_dHf.append(ec)

    stage0 = {}
    for c in multinaries:
        mid = c["agm_id"]
        comp = parse_formula(c["formula"])
        cp = cand_pbe[mid]
        eh_raw, fac_raw = solve_lp_hull(p25, comp, "e_raw_pa")
        eh_corr, _ = solve_lp_hull(p25, comp, "e_corr_pa")
        h2_frac = sum(w for e, w in fac_raw if list(e["comp"].keys()) == ["H"])
        v_sol_fac = sum(w * e["v_pa"] for e, w in fac_raw if list(e["comp"].keys()) != ["H"])
        pa = poly_audit[mid]
        stage0[mid] = {
            "formula": c["formula"], "comp": comp, "e_raw_pa": cp["e_raw_pa"], "v_pa": cp["v_pa"],
            "mag": cp["mag"], "note_id": cp["note_id"],
            "eh_raw_meV": (cp["e_raw_pa"] - eh_raw) * 1000.0,
            "eh_corr_meV": (cp["e_raw_pa"] - eh_corr) * 1000.0,
            "artifact_meV": ((cp["e_raw_pa"] - eh_raw) - (cp["e_raw_pa"] - eh_corr)) * 1000.0,
            "h2_frac": h2_frac, "dv_sol_pa": cp["v_pa"] - v_sol_fac,
            "fac_raw": fac_raw, "poly": pa,
        }

    n_h2_distorted = sum(1 for r in stage0.values() if r["h2_frac"] > 1e-6)
    max_art = max(r["artifact_meV"] for r in stage0.values())
    n_poly_any = sum(1 for r in stage0.values() if r["poly"]["dE_poly_meV"] > 1.0 and r["note_id"] == "exact")
    n_poly_ins = sum(1 for r in stage0.values() if r["poly"]["dE_poly_meV"] > 1.0 and r["note_id"] == "exact" and r["poly"]["lowest_gap"] > 0.1)
    assert n_h2_distorted == 43 and n_poly_any == 22 and n_poly_ins == 9
    print(f"    53/53 Multinaries: {n_h2_distorted}/53 H2-distorted (max +{max_art:.1f} meV/at); {n_poly_any}/53 above same-comp polymorph ({n_poly_ins}/53 insulating)")

    headline_check = ["Al2MnH6", "Al2ReH6", "Al2TcH6", "Mg2RhH6", "Mg2IrH6", "Mg2PtH6", "KInH3", "Mg2NiH6"]
    by_form = {r["formula"]: (mid, r) for mid, r in stage0.items()}
    print("    Cross-validation Raw PBE 2025 vs correction-free MatPES 0 GPa:")
    for form in headline_check:
        mid, r = by_form[form]
        comp = r["comp"]
        nt = sum(comp.values())
        dHf_p25 = r["e_raw_pa"] - sum((v / nt) * el_p25[el]["e_raw_pa"] for el, v in comp.items())
        dHf_m0_hull, _ = solve_lp_hull(m0_dHf, comp, "dHf")
        eh_m0 = (dHf_p25 - dHf_m0_hull) * 1000.0
        assert abs(r["eh_raw_meV"] - eh_m0) < 8.0, f"MatPES0 mismatch for {form}"
        print(f"      {form:8s}: PBE25_corr={r['eh_corr_meV']:5.1f} -> PBE25_raw={r['eh_raw_meV']:5.1f} vs MatPES_0={eh_m0:5.1f} meV/at (diff={eh_m0-r['eh_raw_meV']:+4.1f})")
    pt6_fac_str = " + ".join(f"{w:.3f} {e['formula']}" for e, w in stage0["agm002154264"]["fac_raw"])
    print(f"    Exact PBE 2025 raw 0 GPa facet of Mg2PtH6: {pt6_fac_str} (note Mg4(HPt)3 = Mg4Pt3H3, SG 10)")

    # =========================================================================
    # SECTION 2: TRACK 2 EXACT QE DFPT AUDIT (ALL 62 RAW CRYSTALS)
    # =========================================================================
    print(f"\n[2] Track 2 Exact QE DFPT Audit (live-recomputed across all {len(dfpt_raw)} raw crystals):")
    t_dfpt = time.time()
    ph_res = {}
    me_res = {}
    for mid, rec in dfpt_raw.items():
        ph_res[mid] = analyze_dfpt_crystal(rec, dense_n=8)
        me_dict = {}
        for dk in ["a2F.dos2", "a2F.dos6", "a2F.dos10"]:
            if dk in rec["a2f"]:
                w_K = np.array(rec["a2f"][dk]["f"], dtype=float) * RY_TO_K
                f_a2f = np.array(rec["a2f"][dk]["t"], dtype=float)
                lam, wlog, w2 = epc_moments(w_K, f_a2f)
                tc10 = solve_tc(w_K, f_a2f, 0.10)
                tc16 = solve_tc(w_K, f_a2f, 0.16, t_hi_hint=max(tc10 + 1.0, 4.0))
                mc = find_mu_crit(w_K, f_a2f, 20.0)
                drec = {"lam": lam, "wlog_K": wlog, "w2_K": w2, "Tc10": tc10, "Tc16": tc16, "mu_crit_20K": mc}
                if dk == "a2F.dos6":
                    drec["Tc10_rescaled"] = solve_tc(w_K, f_a2f, 0.10, w_c_K=10.0 * float(w_K[-1]), mu_rescale_w0_K=5802.25, t_hi_hint=max(tc10 + 10.0, 20.0))
                me_dict[dk] = drec
        me_res[mid] = me_dict

    max_dfpt_err = max(v["max_err"] for v in ph_res.values())
    assert max_dfpt_err < 0.01, f"DFPT reproduction error too large: {max_dfpt_err}"
    print(f"    Completed {len(dfpt_raw)} crystals in {time.time()-t_dfpt:.1f}s | Max coarse DFPT error = {max_dfpt_err:.5f} cm^-1")

    no_dfpt_multi = [(c["formula"], c["agm_id"]) for c in multinaries if c["agm_id"] not in ph_res]
    assert len(no_dfpt_multi) == 3
    print(f"    DFPT coverage: 50/53 multinaries present; UNTESTED (no DFPT, 3/53): {no_dfpt_multi}")

    # Point 1: Explicit coarse-grid vs WS8 Fourier-interpolation check (simple & crystal ASR)
    min_nongamma_all_multi = min(ph_res[c["agm_id"]]["fmin_coarse_nongamma"] for c in multinaries if c["agm_id"] in ph_res)
    min_nongamma_all_bin = min(ph_res[c["agm_id"]]["fmin_coarse_nongamma"] for c in binaries if c["agm_id"] in ph_res)
    assert min_nongamma_all_multi > 8.0 and min_nongamma_all_bin > 25.0
    # Verify explicitly that none of the 4 named phases is below -20 cm^-1 on the computed 3x3x3 grid
    for f4 in ("TiHMg3", "Cs2NaSnH6", "Rb2AlHgH6", "Pb2CuRuH6"):
        m4 = by_form[f4][0]
        assert ph_res[m4]["fmin_coarse"] > -20.0 and ph_res[m4]["fmin_coarse_nongamma"] > 15.0

    ws8_flag_multi = [c for c in multinaries if c["agm_id"] in ph_res and (ph_res[c["agm_id"]]["fmin_ws8"] < -20.0 or ph_res[c["agm_id"]]["fmin_ws8_crys"] < -20.0)]
    ws8_flag_bin = [c for c in binaries if c["agm_id"] in ph_res and (ph_res[c["agm_id"]]["fmin_ws8"] < -20.0 or ph_res[c["agm_id"]]["fmin_ws8_crys"] < -20.0)]
    ws8_simp_multi = [c for c in multinaries if c["agm_id"] in ph_res and ph_res[c["agm_id"]]["fmin_ws8"] < -20.0]
    ws8_crys_multi = [c for c in multinaries if c["agm_id"] in ph_res and ph_res[c["agm_id"]]["fmin_ws8_crys"] < -20.0]
    assert len(ws8_simp_multi) == 6 and len(ws8_crys_multi) == 4 and len(ws8_flag_multi) == 7 and len(ws8_flag_bin) == 1
    assert all(not ph_res[c["agm_id"]]["on_coarse"] for c in ws8_simp_multi)

    print(f"    Computed coarse-grid DFPT stability: 0/50 tested multinaries (and 0/5 binaries) have any non-Gamma imaginary mode")
    print(f"      (lowest non-Gamma coarse frequency across all 50 multinaries = +{min_nongamma_all_multi:.1f} cm^-1 on Ga2RuH6; binaries = +{min_nongamma_all_bin:.1f} cm^-1)")
    print(f"    Unconfirmed WS8 Fourier-interpolation flags (<-20 cm^-1 under simple OR crystal ASR; NOT used to eliminate phases):")
    print(f"      {'Phase':11s} {'agm_id':13s} {'qgrid':9s} | {'raw_G':>6s} {'raw_nG':>7s} | {'WS8_simp':>8s} {'WS8_crys':>8s} | q_min(simp)")
    for c in sorted(ws8_flag_multi + ws8_flag_bin, key=lambda x: ph_res[x["agm_id"]]["fmin_ws8"]):
        p = ph_res[c["agm_id"]]
        tag = " [binary]" if c in binaries else ""
        print(f"      {c['formula']:11s} {c['agm_id']:13s} {str(p['qgrid']):9s} | {p['fmin_coarse_gamma']:+6.1f} {p['fmin_coarse_nongamma']:+7.1f} | {p['fmin_ws8']:+8.1f} {p['fmin_ws8_crys']:+8.1f} | {p['q_min']}{tag}")
    print("      Note: None of TiHMg3 (+2.5/+22.5), Cs2NaSnH6 (+18.0/+32.0), Rb2AlHgH6 (+10.9/+19.5), Pb2CuRuH6 (-17.7/+27.6)")
    print("            is below -20 cm^-1 on the computed 3x3x3 grid; K2InCuH6 (-23.3/+61.8) and Na2MgCuH6 (-38.0/+62.7) have")
    print("            negative raw values ONLY in pre-ASR Gamma translation modes, and Na2MgCuH6 & Rb2AlHgH6 vanish (0.0 cm^-1)")
    print("            under symmetric crystal ASR. Zero phases are eliminated by WS8 interpolation.")

    neg_kv_simp = [(c["formula"], ph_res[c["agm_id"]]["K_V_GPa"], ph_res[c["agm_id"]]["K_V_crys_GPa"])
                   for c in multinaries if c["agm_id"] in ph_res and (ph_res[c["agm_id"]]["K_V_GPa"] <= 0.0 or ph_res[c["agm_id"]]["K_V_crys_GPa"] <= 0.0)]
    assert len(neg_kv_simp) == 2
    print("    Interpolated DFPT acoustic bulk-modulus flags K_V <= 0 (simple / crystal ASR; NOT used to suppress Stage-3 audit):")
    for f, ks, kc in neg_kv_simp:
        print(f"      {f:10s}: K_V(simple) = {ks:+6.1f} GPa, K_V(crystal) = {kc:+6.1f} GPa")

    # Point 2: Complete all-three-broadening (dos2, dos6, dos10) Matsubara Eliashberg audit
    d2_fail = [c for c in multinaries if c["agm_id"] in me_res and me_res[c["agm_id"]]["a2F.dos2"]["Tc16"] < 20.0]
    d6_fail = [c for c in multinaries if c["agm_id"] in me_res and me_res[c["agm_id"]]["a2F.dos6"]["Tc16"] < 20.0]
    d10_fail = [c for c in multinaries if c["agm_id"] in me_res and me_res[c["agm_id"]]["a2F.dos10"]["Tc16"] < 20.0]
    all3_fail = [c for c in d6_fail if c in d2_fail and c in d10_fail]
    sens_d6_fail = [c for c in d6_fail if c not in all3_fail]
    d10_only_fail = [c for c in d10_fail if c not in d6_fail]
    assert len(d2_fail) == 4 and len(d6_fail) == 11 and len(d10_fail) == 19
    assert len(all3_fail) == 3 and len(sens_d6_fail) == 8 and len(d10_only_fail) == 9
    assert sorted(c["formula"] for c in all3_fail) == ["AlHgH3", "Li2AuH2", "Na3Pd2H9"]

    max_ma_drift = max(abs(me_res[c["agm_id"]]["a2F.dos6"]["Tc10"] - me_res[c["agm_id"]]["a2F.dos6"]["Tc10_rescaled"])
                       for c in multinaries if c["agm_id"] in me_res and "a2F.dos6" in me_res[c["agm_id"]])
    max_ma_rel = max(abs(me_res[c["agm_id"]]["a2F.dos6"]["Tc10"] - me_res[c["agm_id"]]["a2F.dos6"]["Tc10_rescaled"]) / max(me_res[c["agm_id"]]["a2F.dos6"]["Tc10"], 1.0)
                     for c in multinaries if c["agm_id"] in me_res and "a2F.dos6" in me_res[c["agm_id"]])
    assert max_ma_drift < 1.5 and max_ma_rel < 0.02

    print(f"    Matsubara Migdal-Eliashberg audit across ALL THREE a2F broadenings (mu*=0.16; Morel-Anderson drift <= {max_ma_drift:.2f} K / {max_ma_rel*100:.2f}%):")
    print(f"      Counts < 20 K among 50/53 DFPT-tested multinaries: dos2={len(d2_fail)}/50, dos6={len(d6_fail)}/50, dos10={len(d10_fail)}/50")
    print(f"      Of the 11 dos6 dropouts, ONLY {len(all3_fail)}/11 stay < 20 K at ALL THREE broadenings (dos2, dos6, dos10); {len(sens_d6_fail)}/11 are broadening-sensitive:")
    print(f"      {'Phase':12s} {'agm_id':13s} | {'dos2 Tc10/16 (mc)':18s} | {'dos6 Tc10/16 (mc)':18s} | {'dos10 Tc10/16 (mc)':18s} | Class")
    for c in sorted(d6_fail, key=lambda x: me_res[x["agm_id"]]["a2F.dos6"]["Tc16"]):
        mid = c["agm_id"]
        d2, d6, d10 = me_res[mid]["a2F.dos2"], me_res[mid]["a2F.dos6"], me_res[mid]["a2F.dos10"]
        cls_s = "ALL-3 < 20 K" if c in all3_fail else "BROADENING-SENSITIVE"
        print(f"      {c['formula']:12s} {mid:13s} | {d2['Tc10']:5.1f}/{d2['Tc16']:5.1f} ({d2['mu_crit_20K']:.3f}) | {d6['Tc10']:5.1f}/{d6['Tc16']:5.1f} ({d6['mu_crit_20K']:.3f}) | {d10['Tc10']:5.1f}/{d10['Tc16']:5.1f} ({d10['mu_crit_20K']:.3f}) | {cls_s}")
    print(f"    Additional {len(d10_only_fail)}/50 multinaries with Tc(0.16) >= 20 K at dos2 & dos6 but < 20 K at dos10:")
    for c in sorted(d10_only_fail, key=lambda x: me_res[x["agm_id"]]["a2F.dos10"]["Tc16"]):
        mid = c["agm_id"]
        d2, d6, d10 = me_res[mid]["a2F.dos2"], me_res[mid]["a2F.dos6"], me_res[mid]["a2F.dos10"]
        print(f"      {c['formula']:12s} {mid:13s} | {d2['Tc10']:5.1f}/{d2['Tc16']:5.1f} ({d2['mu_crit_20K']:.3f}) | {d6['Tc10']:5.1f}/{d6['Tc16']:5.1f} ({d6['mu_crit_20K']:.3f}) | {d10['Tc10']:5.1f}/{d10['Tc16']:5.1f} ({d10['mu_crit_20K']:.3f}) | dos10-only < 20 K")
    # Explicitly report auxiliary Pm-3m NaPdH3 separately from catalog NaPdH3 (agm003068400)
    m_napd = me_res["agm002496294"]
    d2, d6, d10 = m_napd["a2F.dos2"], m_napd["a2F.dos6"], m_napd["a2F.dos10"]
    print(f"    Auxiliary competing polymorph (NOT in 53-entry catalog; catalog NaPdH3 agm003068400 SG 227 has NO DFPT):")
    print(f"      {'NaPdH3(221)':12s} {'agm002496294':13s} | {d2['Tc10']:5.1f}/{d2['Tc16']:5.1f} ({d2['mu_crit_20K']:.3f}) | {d6['Tc10']:5.1f}/{d6['Tc16']:5.1f} ({d6['mu_crit_20K']:.3f}) | {d10['Tc10']:5.1f}/{d10['Tc16']:5.1f} ({d10['mu_crit_20K']:.3f}) | AUXILIARY (on-hull SG 221)")

    print("    Flagship & Group-7/9 X2MH6 DFPT summary (K_V simple/crystal, ZPE, Tc(0.10) & Tc(0.16) across dos2/dos6/dos10):")
    for mid, lbl in [("agm002153628", "Mg2RhH6"), ("agm002374192", "Al2MnH6"), ("agm002374193", "Al2ReH6"),
                     ("agm005682975", "Al2TcH6"), ("agm002153623", "Mg2IrH6"), ("agm002154264", "Mg2PtH6"),
                     ("agm002490653", "KInH3"), ("agm002153625", "Mg2NiH6")]:
        d2, d6, d10 = me_res[mid]["a2F.dos2"], me_res[mid]["a2F.dos6"], me_res[mid]["a2F.dos10"]
        p = ph_res[mid]
        print(f"      {lbl:10s}: K_V={p['K_V_GPa']:5.1f}/{p['K_V_crys_GPa']:5.1f} GPa, ZPE={p['zpe_meV']:5.1f} meV/at | "
              f"Tc10={d2['Tc10']:5.1f}/{d6['Tc10']:5.1f}/{d10['Tc10']:5.1f} | Tc16={d2['Tc16']:5.1f}/{d6['Tc16']:5.1f}/{d10['Tc16']:5.1f} K")
    print(f"    Auxiliary competing DFPT K_V: Mg2RhH5(agm005941475)={ph_res['agm005941475']['K_V_GPa']:.1f}, "
          f"Mg2IrH5(agm006138393, v_pa={ph_res['agm006138393']['v_pa_dfpt']:.2f})={ph_res['agm006138393']['K_V_GPa']:.1f}, "
          f"Mg2PtH4(agm006408195)={ph_res['agm006408195']['K_V_GPa']:.1f} GPa")

    ZPE_H2_H = 0.25 * 4401.21 * CM1_TO_EV * 1000.0  # 136.42 meV/H
    dzpe_rh = 9 * ph_res["agm002153628"]["zpe_meV"] - 8 * ph_res["agm005941475"]["zpe_meV"] - ZPE_H2_H
    dzpe_ir = 9 * ph_res["agm002153623"]["zpe_meV"] - 8 * ph_res["agm006138393"]["zpe_meV"] - ZPE_H2_H
    assert dzpe_rh < -40.0 and dzpe_ir > 90.0
    print(f"    Exact harmonic ZPE reaction balance: Mg2RhH5->6 = {dzpe_rh:+.1f} meV/H (favorable), Mg2IrH5->6 = {dzpe_ir:+.1f} meV/H (unfavorable)")

    # =========================================================================
    # SECTION 3: TRACK 1 EOS CALIBRATION & VOLUME-TURNOVER NO-GO THEOREM AUDIT
    # =========================================================================
    print("\n[3] Track 1 EOS Calibration, Zen Volume Bounds & Volume-Turnover No-Go Audit:")
    m0_id = {e["mat_id"]: e for e in m0}
    m50_id = {e["mat_id"]: e for e in m50}
    ex_by_lbl = {e["label"]: e for e in extra_pbe}

    # 3a. In-sample BM2 calibration across 12 persistent hydrides
    cal_errs = []
    for mid, e50 in m50_id.items():
        if "H" in e50["comp"] and len(e50["comp"]) >= 2 and mid in m0_id:
            e0 = m0_id[mid]
            nt50 = sum(e50["comp"].values())
            nt0 = sum(e0["comp"].values())
            dHf50_ex = e50["e_raw_pa"] - sum((v / nt50) * el_m50[el]["e_raw_pa"] for el, v in e50["comp"].items())
            dHf0_ex = e0["e_raw_pa"] - sum((v / nt0) * el_m0[el]["e_raw_pa"] for el, v in e0["comp"].items())
            k_fit = K0_from_V0_V50(e0["v_pa"], e50["v_pa"])
            dHf50_bm = dHf0_ex + bm2_int_VdP_eV(50.0, e0["v_pa"], k_fit)[0] - sum((v / nt50) * dH_el_m50[el] for el, v in e50["comp"].items())
            cal_errs.append((e50["formula"], (dHf50_bm - dHf50_ex) * 1000.0))
    cal_mae = float(np.mean([abs(e) for _, e in cal_errs]))
    cal_rmse = float(np.sqrt(np.mean([e**2 for _, e in cal_errs])))
    cal_max = float(max(abs(e) for _, e in cal_errs))
    assert len(cal_errs) == 12 and abs(cal_mae - 6.67) < 0.15 and abs(cal_rmse - 9.95) < 0.15
    print(f"    In-sample MatPES 0->50 GPa BM2 calibration (12 persistent hydrides, known V50): MAE = {cal_mae:.1f}, RMSE = {cal_rmse:.1f}, max = {cal_max:.1f} meV/at")

    # 3b. Out-of-sample DFPT-K_V -> 50 GPa benchmark across 5 hydrides
    oos_specs = [
        ("Mg2IrH6",    "agm002153623", "agm002153623", "pbe25"),
        ("Mg2NiH6",    "agm002153625", "agm082052020", "pbe25"),
        ("Mg2PtH4",    "agm006408195", "agm006408195", "extra"),
        ("Al2MnH6",    "agm002374192", "agm002374192", "pbe25"),
        ("NaPdH3(221)","agm002496294", "agm002496294", "m0"),
    ]
    oos_fit_errs, oos_dfpt_errs = [], []
    print("    Out-of-sample 0->50 GPa DFPT-K_V vs in-sample K_fit benchmark (5 hydrides on MatPES 50 GPa):")
    for lbl, mid0, mid50, src in oos_specs:
        e50 = m50_id[mid50]
        comp = e50["comp"]
        nt = sum(comp.values())
        dHf50_ex = e50["e_raw_pa"] - sum((v / nt) * el_m50[el]["e_raw_pa"] for el, v in comp.items())
        if src == "m0":
            e0 = m0_id[mid0]
            nt0 = sum(e0["comp"].values())
            dHf0 = e0["e_raw_pa"] - sum((v / nt0) * el_m0[el]["e_raw_pa"] for el, v in e0["comp"].items())
        elif src == "extra":
            e0 = ex_by_lbl["Mg2PtH4(139)"]
            dHf0 = e0["e_raw_pa"] - sum((v / nt) * el_p25[el]["e_raw_pa"] for el, v in comp.items())
        else:
            e0 = cand_pbe[mid0]
            dHf0 = e0["e_raw_pa"] - sum((v / nt) * el_p25[el]["e_raw_pa"] for el, v in comp.items())
        dH_el = sum((v / nt) * dH_el_m50[el] for el, v in comp.items())
        k_fit = K0_from_V0_V50(e0["v_pa"], e50["v_pa"])
        k_dfpt = ph_res[mid0]["K_V_GPa"]
        e_fit = ((dHf0 + bm2_int_VdP_eV(50.0, e0["v_pa"], k_fit)[0] - dH_el) - dHf50_ex) * 1000.0
        e_dfpt = ((dHf0 + bm2_int_VdP_eV(50.0, e0["v_pa"], k_dfpt)[0] - dH_el) - dHf50_ex) * 1000.0
        oos_fit_errs.append(abs(e_fit))
        oos_dfpt_errs.append(abs(e_dfpt))
        print(f"      {lbl:11s}: K_fit={k_fit:5.1f} vs K_DFPT={k_dfpt:5.1f} GPa -> err(K_fit)={e_fit:+6.1f}, err(K_DFPT)={e_dfpt:+6.1f} meV/at")
    oos_fit_mae = float(np.mean(oos_fit_errs))
    oos_dfpt_mae = float(np.mean(oos_dfpt_errs))
    assert abs(oos_fit_mae - 14.1) < 0.5 and abs(oos_dfpt_mae - 50.0) < 0.5
    print(f"    5-hydride cross-DB summary: MAE(K_fit) = {oos_fit_mae:.1f} meV/at | MAE(K_DFPT) = {oos_dfpt_mae:.1f} meV/at (max {max(oos_dfpt_errs):.1f} meV/at)")

    # 3c. Empirical 84-hydride Zen volume floor (global & cation-class)
    zen_ratios = []
    class_zen = {}
    for e in m50:
        if "H" in e["comp"] and len(e["comp"]) >= 3:
            nt = sum(e["comp"].values())
            v_zen = sum((v / nt) * el_m50[el]["v_pa"] for el, v in e["comp"].items())
            r = e["v_pa"] / v_zen
            zen_ratios.append(r)
            class_zen.setdefault(cation_class(e["comp"]), []).append(r)
    zen_min = float(min(zen_ratios))
    zen_med = float(np.median(zen_ratios))
    class_zen_stats = {k: (float(min(v)), float(np.median(v)), float(max(v)), len(v)) for k, v in class_zen.items()}
    assert len(zen_ratios) == 84 and abs(zen_min - 0.836) < 0.002
    print(f"    84 MatPES 50 GPa multinary hydrides: global V50/V50_Zen in [{zen_min:.3f}, {max(zen_ratios):.3f}] (median {zen_med:.3f})")
    for cls in ["K/Rb/Cs", "Na", "Li", "Mg/Ca/Sr/Ba", "Other"]:
        mn, md, mx, cnt = class_zen_stats[cls]
        print(f"      Cation class {cls:11s} (n={cnt:2d}): [{mn:.3f}, {mx:.3f}], median = {md:.3f}")

    el_K0_clean = {}
    for el in el_m0:
        if el == "H":
            continue
        if el in SINGLE_PHASE_K0_FLOOR:
            el_K0_clean[el] = SINGLE_PHASE_K0_FLOOR[el]
        elif el in k0_matpes and k0_matpes[el]["spg0"] == k0_matpes[el]["spg50"]:
            el_K0_clean[el] = k0_matpes[el]["K0_BM2_GPa"]
        elif el in k0_matpes:
            el_K0_clean[el] = max(k0_matpes[el]["K0_BM2_GPa"], 15.0)
        else:
            el_K0_clean[el] = 60.0

    def get_clean_K0(mid, formula, comp):
        if mid in ph_res:
            return max(ph_res[mid]["K_V_GPa"], 10.0)
        if formula in SINGLE_PHASE_K0_FLOOR:
            return SINGLE_PHASE_K0_FLOOR[formula]
        if formula in k0_matpes and k0_matpes[formula]["spg0"] == k0_matpes[formula]["spg50"]:
            return k0_matpes[formula]["K0_BM2_GPa"]
        w_s, kv_s, kr_i = 0.0, 0.0, 0.0
        for el, cnt in comp.items():
            k = 50.0 if el == "H" else el_K0_clean.get(el, 60.0)
            v = 3.0 if el == "H" else (el_m0[el]["v_pa"] if el in el_m0 else 15.0)
            w_s += cnt * v
            kv_s += cnt * v * k
            kr_i += (cnt * v) / max(k, 2.0)
        k_vrh = 0.5 * (kv_s / w_s + w_s / kr_i)
        if formula in k0_matpes:
            return max(k0_matpes[formula]["K0_BM2_GPa"], k_vrh)
        return k_vrh

    def zen_floor_K0(v0, comp, ratio=zen_min):
        nt = sum(comp.values())
        v50_zen = sum((v / nt) * el_m50[el]["v_pa"] for el, v in comp.items())
        return K0_from_V0_V50(v0, ratio * v50_zen)

    # 3d. Single-Crossing Volume-Turnover No-Go Criterion across all 53 multinaries
    P_FINE = np.concatenate([[0.05, 0.1, 0.25, 0.5], np.linspace(1.0, 150.0, 300)])
    VH_300 = np.array([joubert_vH_A3(P, 300.0) for P in P_FINE])
    DMU_300 = np.array([joubert_dmu_H_eV(P, 300.0) for P in P_FINE])

    m50_dHf = []
    for e in m50:
        nt = sum(e["comp"].values())
        ec = dict(e)
        ec["dHf50"] = e["e_raw_pa"] - sum((v / nt) * el_m50[el]["e_raw_pa"] for el, v in e["comp"].items())
        m50_dHf.append(ec)

    vt_counts = {}
    non_nogo_27 = []
    eh50_map = {}
    adv_nogo_names = []
    nom_nogo_names = []
    for mode in ("rigid", "nom", "adv"):
        n_nogo = n_nonmono = n_sc_nogo = 0
        violators = []
        for c in multinaries:
            mid = c["agm_id"]
            r = stage0[mid]
            comp = r["comp"]
            nt = sum(comp.values())
            k_cand = get_clean_K0(mid, c["formula"], comp)
            k_phys = max(k_cand, zen_floor_K0(r["v_pa"], comp, zen_min))
            fac_sols = [(e, w, get_clean_K0(e["mat_id"], e["formula"], e["comp"])) for e, w in r["fac_raw"] if list(e["comp"].keys()) != ["H"]]

            kc = 1e9 if mode == "rigid" else (k_phys if mode == "nom" else 0.70 * k_cand)
            sfac = 1.0 if mode != "adv" else 1.30
            dG_arr = np.zeros_like(P_FINE)
            dV_rxn = np.zeros_like(P_FINE)
            for idx_p, P in enumerate(P_FINE):
                if mode == "rigid":
                    ic, vc = P * r["v_pa"] / EV_A3_TO_GPA, r["v_pa"]
                    ifac = sum(w * (P * e["v_pa"] / EV_A3_TO_GPA) for e, w, _ in fac_sols)
                    vfac = sum(w * e["v_pa"] for e, w, _ in fac_sols)
                else:
                    ic, vc = bm2_int_VdP_eV(P, r["v_pa"], kc)
                    res_f = [(w, bm2_int_VdP_eV(P, e["v_pa"], k0 * sfac)) for e, w, k0 in fac_sols]
                    ifac = sum(w * rf[0] for w, rf in res_f)
                    vfac = sum(w * rf[1] for w, rf in res_f)
                dG_arr[idx_p] = (r["eh_raw_meV"] / 1000.0) + ic - ifac - r["h2_frac"] * DMU_300[idx_p]
                dV_rxn[idx_p] = (vc - vfac) - r["h2_frac"] * VH_300[idx_p]

            is_nogo = bool(np.min(dG_arr) > 0.0)
            ch = sign_changes(dV_rxn)
            sc_ok = (len(ch) == 0) or (ch == [(-1, 1)])
            if np.any(np.diff(dV_rxn) < -1e-9):
                n_nonmono += 1
            if is_nogo:
                n_nogo += 1
                if sc_ok:
                    n_sc_nogo += 1
                else:
                    violators.append((c["formula"], ch, round(float(np.min(dG_arr) * 1000.0), 1)))
                if mode == "adv":
                    adv_nogo_names.append(c["formula"])
                if mode == "nom":
                    nom_nogo_names.append(c["formula"])

            if mode == "nom":
                twin_id = MATPES50_SAME_PHASE_TWINS.get(mid, mid)
                dHf50_hull, fac50 = solve_lp_hull(m50_dHf, comp, "dHf50")
                on_50 = any(e["mat_id"] == twin_id for e, _ in fac50)
                dHf0 = r["e_raw_pa"] - sum((v / nt) * el_p25[el]["e_raw_pa"] for el, v in comp.items())
                dH_el = sum((v / nt) * dH_el_m50[el] for el, v in comp.items())
                eh50 = 0.0 if on_50 else ((dHf0 + bm2_int_VdP_eV(50.0, r["v_pa"], k_phys)[0] - dH_el) - dHf50_hull) * 1000.0
                eh50_map[c["formula"]] = (eh50, on_50, k_cand, k_phys, [(e["formula"], round(w, 3)) for e, w in fac50])
                if not is_nogo:
                    non_nogo_27.append(c)
        vt_counts[mode] = (n_nogo, n_sc_nogo, n_nonmono, violators)

    assert vt_counts["rigid"][0] == 18 and vt_counts["rigid"][1] == 18 and vt_counts["rigid"][2] == 0
    assert vt_counts["nom"][0] == 26 and vt_counts["nom"][1] == 25 and len(vt_counts["nom"][3]) == 1
    assert vt_counts["nom"][3][0][0] == "Na2AuH4"
    assert vt_counts["adv"][0] == 3 and vt_counts["adv"][1] == 3
    assert sorted(adv_nogo_names) == ["K2AlCdH6", "Li2CuGaH6", "Na2MgCuH6"]
    assert len(non_nogo_27) == 27

    # Concrete Na2AuH4 multi-crossing counterexample
    mid_na = by_form["Na2AuH4"][0]
    r_na = stage0[mid_na]
    k_na = max(get_clean_K0(mid_na, "Na2AuH4", r_na["comp"]), zen_floor_K0(r_na["v_pa"], r_na["comp"], zen_min))
    fac_na = [(e, w, get_clean_K0(e["mat_id"], e["formula"], e["comp"])) for e, w in r_na["fac_raw"] if list(e["comp"].keys()) != ["H"]]

    def dg_na(P):
        ic, _ = bm2_int_VdP_eV(P, r_na["v_pa"], k_na)
        ifac = sum(w * bm2_int_VdP_eV(P, e["v_pa"], k0)[0] for e, w, k0 in fac_na)
        return ((r_na["eh_raw_meV"] / 1000.0) + ic - ifac - r_na["h2_frac"] * joubert_dmu_H_eV(P, 300.0)) * 1000.0

    p_na_zero = brentq(dg_na, 150.0, 300.0)
    assert 200.0 < p_na_zero < 250.0
    p_na_scan = np.linspace(1.0, 50.0, 200)
    dg_na_scan = np.array([dg_na(P) for P in p_na_scan])
    i_lmin = int(np.argmin(dg_na_scan[:80]))
    i_lmax = i_lmin + int(np.argmax(dg_na_scan[i_lmin:]))
    na_lmin, na_pmin = float(dg_na_scan[i_lmin]), float(p_na_scan[i_lmin])
    na_lmax, na_pmax = float(dg_na_scan[i_lmax]), float(p_na_scan[i_lmax])
    na_150 = float(dg_na(150.0))
    assert na_150 < na_lmin < na_lmax

    print("    Volume-Turnover No-Go & Single-Crossing Audit (300 K, P in [0, 150 GPa]):")
    print(f"      Rigid solids       : {vt_counts['rigid'][0]:2d}/53 No-Go | single-crossing={vt_counts['rigid'][1]}/{vt_counts['rigid'][0]} | non-monotonic dV_rxn={vt_counts['rigid'][2]}/53 (global [0,inf) No-Go)")
    print(f"      Nominal BM2 (Zen)  : {vt_counts['nom'][0]:2d}/53 No-Go | single-crossing={vt_counts['nom'][1]}/{vt_counts['nom'][0]} | non-monotonic dV_rxn={vt_counts['nom'][2]}/53")
    print(f"        -> Concrete multi-crossing counterexample: Na2AuH4 (dV_rxn crossings {vt_counts['nom'][3][0][1]}: local min {na_lmin:+.1f} @{na_pmin:.1f} GPa, local max {na_lmax:+.1f} @{na_pmax:.1f} GPa, {na_150:+.1f} @150 GPa, crosses 0 @ {p_na_zero:.1f} GPa!)")
    print(f"      Adversarial (0.7/1.3): {vt_counts['adv'][0]:2d}/53 No-Go ({sorted(adv_nogo_names)}) | single-crossing={vt_counts['adv'][1]}/{vt_counts['adv'][0]}")
    print(f"    All {len(non_nogo_27)}/53 non-No-Go multinaries advanced to Stage 3 (ZERO excluded by unconfirmed WS8 flags or broadening-sensitive dos6 cutoffs):")
    for c in sorted(non_nogo_27, key=lambda x: eh50_map[x["formula"]][0]):
        f = c["formula"]
        mid = c["agm_id"]
        eh50, on50, kc, kp, fac50 = eh50_map[f]
        tags = []
        if mid not in ph_res:
            tags.append("DFPT UNTESTED")
        else:
            if ph_res[mid]["fmin_ws8"] < -20.0 or ph_res[mid]["fmin_ws8_crys"] < -20.0:
                tags.append("WS8-interp-flag")
            if ph_res[mid]["K_V_GPa"] <= 0.0:
                tags.append(f"KV={ph_res[mid]['K_V_GPa']:.1f}")
            if c in all3_fail:
                tags.append("Tc16<20K(all3)")
            elif c in sens_d6_fail:
                tags.append("Tc16<20K(d6-sens)")
        tag_s = (" [" + "; ".join(tags) + "]") if tags else ""
        print(f"      {f:11s}: K_cand={kc:5.1f}, K_phys={kp:5.1f} GPa | Eh50(0K)={eh50:+7.1f} meV/at (on50={str(on50):5s}) | fac50={fac50}{tag_s}")

    # Exact MatPES 50 GPa pseudo-hull depths for the 3 catalog phases directly on m50
    print("    Exact MatPES 50 GPa DFT pseudo-hull depths (depth below competing 50 GPa hull excluding self):")
    for form_chk, mid50 in [("Mg2IrH6", "agm002153623"), ("Al2MnH6", "agm002374192"), ("Mg2NiH6", "agm082052020")]:
        comp = parse_formula(form_chk)
        e50 = [e for e in m50_dHf if e["mat_id"] == mid50][0]
        m50_wo = [e for e in m50_dHf if e["mat_id"] != mid50]
        dh_wo, fac_wo = solve_lp_hull(m50_wo, comp, "dHf50")
        depth = (e50["dHf50"] - dh_wo) * 1000.0
        print(f"      {form_chk:8s} ({mid50}): exact 50 GPa E_hull = 0.0, pseudo-hull = {depth:+6.1f} meV/at vs {[(e['formula'], round(w, 3)) for e, w in fac_wo]}")

    # =========================================================================
    # SECTION 4: TRACK 3 FULL-HULL 0-50 GPa AUDIT, NAMED EXAMPLES, Al2ReH6
    #            EOS SENSITIVITY & ALL 20 REMAINING NON-NO-GO PHASES
    # =========================================================================
    print("\n[4] Track 3 Full-Hull 0-50 GPa Audit, Named Examples, Al2ReH6 Sensitivity & Remaining Phases:")

    def h50_al(e50):
        c = e50["comp"]
        nt = sum(c.values())
        dHf = e50["e_raw_pa"] - sum((v / nt) * el_m50[el]["e_raw_pa"] for el, v in c.items())
        return dHf + sum((v / nt) * (el_p25[el]["e_raw_pa"] + dH_el_m50[el]) for el, v in c.items())

    def get_k0_back50(e50):
        mid = e50["mat_id"]
        if mid in ph_res:
            return max(ph_res[mid]["K_V_GPa"], 10.0)
        if mid in m0_id:
            kfit = K0_from_V0_V50(m0_id[mid]["v_pa"], e50["v_pa"])
            if 5.0 < kfit < 600.0:
                return kfit
        return get_clean_K0(mid, e50["formula"], e50["comp"])

    p25_clean = [e for e in p25 if len(e["comp"]) == 1 or (e.get("dhh_min", 99.0) or 99.0) >= 0.90]
    P_FULL = np.linspace(0.5, 50.0, 100)
    by_cerq_form = {c["formula"]: c for c in multinaries}

    def full_hull_window(form, k_cand, extra_k_overrides=None, back_mode="bm2"):
        c = by_cerq_form[form]
        mid = c["agm_id"]
        twin_id = MATPES50_SAME_PHASE_TWINS.get(mid, mid)
        comp = parse_formula(form)
        els = set(comp.keys())
        cp = cand_pbe[mid]
        extra_k_overrides = extra_k_overrides or {}

        comp_p25 = []
        for e in p25_clean:
            if set(e["comp"].keys()) <= els and list(e["comp"].keys()) != ["H"] and e["mat_id"] != mid:
                k0 = get_clean_K0(e["mat_id"], e["formula"], e["comp"])
                if len(e["comp"]) >= 2:
                    fl_r = zen_min if "H" in e["comp"] else 0.90
                    k0 = max(k0, zen_floor_K0(e["v_pa"], e["comp"], fl_r))
                comp_p25.append((e["formula"], e["comp"], e["e_raw_pa"], e["v_pa"], k0))
        comp_ex = []
        for e in extra_pbe:
            if set(e["comp"].keys()) <= els and e["mat_id"] != mid:
                k0 = extra_k_overrides.get(e["label"], e["K0"])
                comp_ex.append((e["label"], e["comp"], e["e_raw_pa"], e["v_pa"], k0))
        comp_m50 = []
        for e in m50:
            if set(e["comp"].keys()) <= els and list(e["comp"].keys()) != ["H"] and e["mat_id"] not in (mid, twin_id):
                comp_m50.append((e["formula"] + "@50", e["comp"], h50_al(e), e["v_pa"], get_k0_back50(e)))

        out = {}
        for T in (300.0, 1000.0):
            best_dg, best_P, best_fac = 1e9, 0.0, None
            win_Ps = []
            for P in P_FULL:
                entries = [{"formula": "H2", "comp": {"H": 1.0}, "g": E_H_RAW + joubert_dmu_H_eV(P, T)}]
                for lbl, ec, e0, v0, k0 in comp_p25:
                    entries.append({"formula": lbl, "comp": ec, "g": e0 + bm2_int_VdP_eV(P, v0, k0)[0]})
                for lbl, ec, e0, v0, k0 in comp_ex:
                    entries.append({"formula": lbl, "comp": ec, "g": e0 + bm2_int_VdP_eV(P, v0, k0)[0]})
                for lbl, ec, h50, v50, k0 in comp_m50:
                    g50 = (h50 - (50.0 - P) * v50 / EV_A3_TO_GPA) if back_mode == "linear" else bm2_back_from_50(P, h50, v50, k0)
                    entries.append({"formula": lbl, "comp": ec, "g": g50})
                g_hull, fac = solve_lp_hull(entries, comp, "g")
                g_cand = cp["e_raw_pa"] + bm2_int_VdP_eV(P, cp["v_pa"], k_cand)[0]
                dg = (g_cand - g_hull) * 1000.0
                if dg < best_dg:
                    best_dg, best_P, best_fac = dg, float(P), [(e["formula"], round(w, 3)) for e, w in fac]
                if dg <= 0.0:
                    win_Ps.append(float(P))
            out[int(T)] = {
                "min_dg": best_dg, "best_P": best_P, "best_fac": best_fac,
                "win": (min(win_Ps), max(win_Ps)) if win_Ps else None,
            }
        return out

    # --- 4a. Named Example #1: Mg2IrH6 Bulk-Modulus Sensitivity ---
    print("\n    [4a] Named Example #1 — Mg2IrH6 Bulk-Modulus Sensitivity (0-50 GPa):")
    p5_ir, c6_ir, p7f_ir, p7r_ir = ex_by_lbl["Mg2IrH5(107)"], cand_pbe["agm002153623"], ex_by_lbl["Mg2IrH7(225)"], ex_by_lbl["Mg2IrH7(166)"]
    E5_ir, V5_ir = 8 * p5_ir["e_raw_pa"], 8 * p5_ir["v_pa"]
    E6_ir, V6_ir = 9 * c6_ir["e_raw_pa"], 9 * c6_ir["v_pa"]
    E7f_ir, V7f_ir = 10 * p7f_ir["e_raw_pa"], 10 * p7f_ir["v_pa"]
    E7r_ir, V7r_ir = 10 * p7r_ir["e_raw_pa"], 10 * p7r_ir["v_pa"]
    kv_ir5, kv_ir6 = ph_res["agm006138393"]["K_V_GPa"], ph_res["agm002153623"]["K_V_GPa"]
    U_ir = ((E7f_ir - E6_ir) - (E6_ir - E5_ir))
    print(f"      EOS-independent P=0 curvature: U_eff^FCC = {U_ir:+.4f} eV/H (0 GPa disproportionation margin = {-U_ir/18.0*1000:+.1f} meV/at)")
    ir_cases = [
        ("Prev script (K5=65, K6=83.9 MatPES, K7f=84)",      65.0,   83.87, 84.0),
        ("DFPT H5/H6 + MatPES H7 (53.7, 62.8, 84.0)",        kv_ir5, kv_ir6, 84.0),
        ("Consistent DFPT-scale (K5=53.7, K6=K7f=62.8)",     kv_ir5, kv_ir6, kv_ir6),
        ("DFPT + stiffer H7 (53.7, 62.8, 70.0)",             kv_ir5, kv_ir6, 70.0),
        ("Equal stiffness (K5=K6=K7f=83.9)",                 83.87,  83.87, 83.87),
        ("Rigid solids (K=inf)",                             1e9,    1e9,   1e9),
    ]
    P_IR = np.linspace(0.5, 50.0, 200)
    for desc, k5, k6, k7f in ir_cases:
        topo = {}
        for T in (300.0, 1000.0):
            best_t, win_t = 1e9, []
            for P in P_IR:
                muH = E_H_RAW + joubert_dmu_H_eV(P, T)
                g5 = E5_ir + bm2_int_VdP_eV(P, V5_ir, k5)[0]
                g6 = E6_ir + bm2_int_VdP_eV(P, V6_ir, k6)[0]
                g7f = E7f_ir + bm2_int_VdP_eV(P, V7f_ir, k7f)[0]
                g7r = E7r_ir + bm2_int_VdP_eV(P, V7r_ir, 55.0 if k7f < 1e8 else 1e9)[0]
                dg = ((g6 - 6 * muH) - min(g5 - 5 * muH, g7f - 7 * muH, g7r - 7 * muH)) / 9.0 * 1000.0
                best_t = min(best_t, dg)
                if dg <= 0.0:
                    win_t.append(float(P))
            topo[int(T)] = (best_t, (min(win_t), max(win_t)) if win_t else None)
        w1 = f"[{topo[1000][1][0]:.1f},{topo[1000][1][1]:.1f}]" if topo[1000][1] else "NONE"
        fh_s = ""
        if k6 < 1e8:
            rfh = full_hull_window("Mg2IrH6", k6, {"Mg2IrH5(107)": k5, "Mg2IrH7(225)": k7f})
            wfh = f"[{rfh[1000]['win'][0]:.1f},{rfh[1000]['win'][1]:.1f}]" if rfh[1000]["win"] else "CLOSED"
            fh_s = f" | full-hull@1000K: {rfh[1000]['min_dg']:+5.1f} ({wfh})"
        print(f"      {desc:46s} | topo 300/1000K: {topo[300][0]:+5.1f}/{topo[1000][0]:+5.1f} (1000K win={w1}){fh_s}")
        if "DFPT H5/H6 + MatPES H7" in desc:
            assert topo[1000][0] < -5.0 and topo[1000][1] is not None and 28.0 <= topo[1000][1][0] <= 32.0

    # --- 4b. Named Example #2: Mg2PtH6 Bulk-Modulus Sensitivity ---
    print("\n    [4b] Named Example #2 — Mg2PtH6 Bulk-Modulus Sensitivity (0-50 GPa):")
    h_pt4 = h50_al(m50_id["agm006408195"])
    v_pt4 = m50_id["agm006408195"]["v_pa"]
    c_pt6 = cand_pbe["agm002154264"]
    r_pt6 = stage0["agm002154264"]
    p_pt4_139 = ex_by_lbl["Mg2PtH4(139)"]
    p_pt6_ins = ex_by_lbl["Mg2PtH6_ins"]
    kv_pt6 = ph_res["agm002154264"]["K_V_GPa"]
    kv_pt4 = ph_res["agm006408195"]["K_V_GPa"]
    kfit_pt4 = K0_from_V0_V50(p_pt4_139["v_pa"], v_pt4)
    kzen_pt6 = zen_floor_K0(c_pt6["v_pa"], r_pt6["comp"], zen_min)
    pt6_fac_sols = [(e, w, get_clean_K0(e["mat_id"], e["formula"], e["comp"])) for e, w in r_pt6["fac_raw"] if list(e["comp"].keys()) != ["H"]]
    pt_cases = [
        ("Prev DFPT+hardcoded (K6=56.8, K4=101.8)", kv_pt6,   101.8,   False),
        ("DFPT+MatPES-fit     (K6=56.8, K4=87.9) ", kv_pt6,   kfit_pt4, True),
        ("Consistent DFPT     (K6=56.8, K4=79.8) ", kv_pt6,   kv_pt4,   True),
        ("Global-Zen+MatPES   (K6=60.6, K4=87.9) ", kzen_pt6, kfit_pt4, True),
        ("Moderate stiff      (K6=65.0, K4=87.9) ", 65.0,     kfit_pt4, True),
        ("Group-9/10 analogy  (K6=80.0, K4=87.9) ", 80.0,     kfit_pt4, True),
        ("Prev Group-9/10     (K6=80.0, K4=101.8)", 80.0,     101.8,    False),
    ]
    for desc, k6, k4, inc_ins in pt_cases:
        mins_pt = {}
        wins_pt = {}
        for T in (300.0, 1000.0):
            best, wps = 1e9, []
            for P in np.linspace(0.5, 50.0, 100):
                gc = c_pt6["e_raw_pa"] + bm2_int_VdP_eV(P, c_pt6["v_pa"], k6)[0]
                g_h2 = E_H_RAW + joubert_dmu_H_eV(P, T)
                g_low = sum(w * (e["e_raw_pa"] + bm2_int_VdP_eV(P, e["v_pa"], k0)[0]) for e, w, k0 in pt6_fac_sols) + r_pt6["h2_frac"] * g_h2
                g_pt4_0 = (7.0 / 9.0) * (p_pt4_139["e_raw_pa"] + bm2_int_VdP_eV(P, p_pt4_139["v_pa"], k4)[0]) + (2.0 / 9.0) * g_h2
                g_pt4_50 = (7.0 / 9.0) * (h_pt4 - (50.0 - P) * v_pt4 / EV_A3_TO_GPA) + (2.0 / 9.0) * g_h2
                cands = [g_low, g_pt4_0, g_pt4_50]
                if inc_ins:
                    cands.append(p_pt6_ins["e_raw_pa"] + bm2_int_VdP_eV(P, p_pt6_ins["v_pa"], 45.0)[0])
                dg = (gc - min(cands)) * 1000.0
                best = min(best, dg)
                if dg <= 0.0:
                    wps.append(float(P))
            mins_pt[int(T)] = best
            wins_pt[int(T)] = (min(wps), max(wps)) if wps else None
        w3s = f"[{wins_pt[300][0]:.1f},{wins_pt[300][1]:.1f}]" if wins_pt[300] else "CLOSED"
        print(f"      {desc}: min dG = {mins_pt[300]:+6.1f} (300K, {w3s:11s}) / {mins_pt[1000]:+6.1f} meV/at (1000K)")
        if "Prev DFPT+hardcoded" in desc:
            assert -26.0 < mins_pt[300] < -23.5 and 8.0 < mins_pt[1000] < 11.0
    p_poly_56 = brentq(lambda P: (c_pt6["e_raw_pa"] + bm2_int_VdP_eV(P, c_pt6["v_pa"], kv_pt6)[0])
                       - (p_pt6_ins["e_raw_pa"] + bm2_int_VdP_eV(P, p_pt6_ins["v_pa"], 45.0)[0]), 0.0, 50.0)
    p_poly_80 = brentq(lambda P: (c_pt6["e_raw_pa"] + bm2_int_VdP_eV(P, c_pt6["v_pa"], 80.0)[0])
                       - (p_pt6_ins["e_raw_pa"] + bm2_int_VdP_eV(P, p_pt6_ins["v_pa"], 45.0)[0]), 0.0, 50.0)
    print(f"      Cubic vs insulating P2_1/c crossover (K_ins=45 GPa): P_poly = {p_poly_56:.1f} GPa (at K6=56.8) to {p_poly_80:.1f} GPa (at K6=80.0)")

    # --- 4c. Named Example #3: KInH3 Bulk-Modulus Sensitivity ---
    print("\n    [4c] Named Example #3 — KInH3 Bulk-Modulus Sensitivity (0-50 GPa):")
    h_KH5, v_KH5 = h50_al(m50_id["agm170057703"]), m50_id["agm170057703"]["v_pa"]
    h_KH2, v_KH2 = h50_al(m50_id["agm081087927"]), m50_id["agm081087927"]["v_pa"]
    h_In50, v_In50 = h50_al(el_m50["In"]), el_m50["In"]["v_pa"]
    e_KH_0 = [e for e in p25 if e["formula"] == "KH"][0]
    e_KIn_0 = [e for e in p25 if e["formula"] == "K17In41"][0]
    c_kinh3 = cand_pbe["agm002490653"]
    v50_zen_kin = (el_m50["K"]["v_pa"] + el_m50["In"]["v_pa"] + 3.0 * el_m50["H"]["v_pa"]) / 5.0
    for k_c_kin in (20.0, 25.0, 30.0, 35.0):
        v50_c = bm2_int_VdP_eV(50.0, c_kinh3["v_pa"], k_c_kin)[1]
        b_res = []
        for k_kh5, k_b2, k_kin, btag in [(15.0, 18.0, 20.0, "soft"), (18.0, 20.0, 25.0, "real"), (25.0, 25.0, 35.0, "stiff")]:
            mins = {}
            for T in (300.0, 1000.0):
                best = 1e9
                for P in np.linspace(0.5, 50.0, 150):
                    gc = c_kinh3["e_raw_pa"] + bm2_int_VdP_eV(P, c_kinh3["v_pa"], k_c_kin)[0]
                    g_kh = min(e_KH_0["e_raw_pa"] + bm2_int_VdP_eV(P, e_KH_0["v_pa"], 15.6)[0],
                               bm2_back_from_50(P, h_KH2, v_KH2, k_b2))
                    g_in = bm2_back_from_50(P, h_In50, v_In50, 41.0)
                    g_kh5 = bm2_back_from_50(P, h_KH5, v_KH5, k_kh5)
                    g_low = 0.2341463 * g_kh + 0.2829268 * (e_KIn_0["e_raw_pa"] + bm2_int_VdP_eV(P, e_KIn_0["v_pa"], k_kin)[0]) + 0.4829268 * (E_H_RAW + joubert_dmu_H_eV(P, T))
                    g_hi = 0.6 * g_kh5 + 0.2 * g_kh + 0.2 * g_in
                    g_el = 0.4 * g_kh + 0.2 * g_in + 0.4 * (E_H_RAW + joubert_dmu_H_eV(P, T))
                    best = min(best, (gc - min(g_low, g_hi, g_el)) * 1000.0)
                mins[int(T)] = best
            b_res.append(f"{btag}={mins[300]:+.1f}/{mins[1000]:+.1f}")
            if k_c_kin == 30.0:
                assert mins[300] > 30.0 and mins[1000] > 95.0
        print(f"      K(KInH3)={k_c_kin:4.1f} GPa (V50/Vzen={v50_c/v50_zen_kin:.3f}): 300K/1000K min dG -> " + " | ".join(b_res))
    rfh_kin_bm = full_hull_window("KInH3", 30.0, back_mode="bm2")
    rfh_kin_ln = full_hull_window("KInH3", 30.0, back_mode="linear")
    print(f"      KInH3 full-hull (K=30.0 DFPT): BM2={rfh_kin_bm[300]['min_dg']:+.1f}/{rfh_kin_bm[1000]['min_dg']:+.1f} | Exact concavity bound={rfh_kin_ln[300]['min_dg']:+.1f}/{rfh_kin_ln[1000]['min_dg']:+.1f} meV/at")

    # --- 4d. Group-7 vs Group-9 X2MH6 Topotactic Curvature, R-3m X2MH7, Al2ReH6 EOS Sensitivity (Point 3) ---
    print("\n    [4d] Group-7 vs Group-9 X2MH6 Topotactic Curvature, R-3m X2MH7 & Full-Hull 0-50 GPa Windows:")
    dmu_300_1bar = ideal_h2_dmu_H_1bar_eV(300.0)
    dmu_77_1bar = ideal_h2_dmu_H_1bar_eV(77.0)
    assert abs((dmu_77_1bar - dmu_300_1bar) * 1000.0 - 133.18) < 0.2
    print(f"      H2 1-bar gas-entropy shift: 300 K = {dmu_300_1bar*1000:.2f} meV/H, 77 K = {dmu_77_1bar*1000:.2f} meV/H (77 K cryogenic gain = +{(dmu_77_1bar-dmu_300_1bar)*1000:.2f} meV/H)")

    kv_re6 = ph_res["agm002374193"]["K_V_GPa"]
    x2mh_defs = [
        ("Mg2RhH6", "Mg2RhH5(107)", "agm002153628", "Mg2RhH7(225)", "Mg2RhH7(166)", 80.0,
         [("Matched DFPT 65.6",   65.56, {"Mg2RhH5(107)": 65.87, "Mg2RhH7(225)": 65.56}),
          ("Group-9 K=80",        80.0,  {"Mg2RhH5(107)": 65.87, "Mg2RhH7(225)": 80.0}),
          ("Wu exp 96.1/83.5",    96.13, {"Mg2RhH5(107)": 83.50, "Mg2RhH7(225)": 96.13})]),
        ("Al2MnH6", "Al2MnH5(107)", "agm002374192", "Al2MnH7(225)", "Al2MnH7(166)", 126.66,
         [("MatPES-fit 126.7",   126.66, {}),
          ("Matched DFPT 144.6", 144.56, {"Al2MnH5(107)": 144.56, "Al2MnH7(225)": 144.56})]),
        ("Al2ReH6", "Al2ReH5(107)", "agm002374193", "Al2ReH7(225)", "Al2ReH7(166)", kv_re6,
         [("Matched DFPT 128.6", kv_re6,       {"Al2ReH5(107)": kv_re6, "Al2ReH7(225)": kv_re6}),
          ("Tabulated extra K",  kv_re6,       {}),
          ("Soft H6 (-20%)",     0.8 * kv_re6, {"Al2ReH5(107)": kv_re6, "Al2ReH7(225)": kv_re6}),
          ("Stiff H6 (+20%)",    1.2 * kv_re6, {"Al2ReH5(107)": kv_re6, "Al2ReH7(225)": kv_re6}),
          ("Stiff 150 vs 110",   150.0,        {"Al2ReH5(107)": 110.0,  "Al2ReH7(225)": 110.0})]),
        ("Al2TcH6", "Al2TcH5(107)", "agm005682975", "Al2TcH7(225)", "Al2TcH7(166)", ph_res["agm005682975"]["K_V_GPa"],
         [("Matched DFPT 134.1", 134.06, {"Al2TcH5(107)": 134.06, "Al2TcH7(225)": 134.06}),
          ("Tabulated extra K",  134.06, {})]),
        ("Mg2IrH6", "Mg2IrH5(107)", "agm002153623", "Mg2IrH7(225)", "Mg2IrH7(166)", 83.87,
         []),
    ]
    for lbl6, l5, mid6, l7f, l7r, k6_nom, fh_brackets in x2mh_defs:
        p5, p7f, p7r = ex_by_lbl[l5], ex_by_lbl[l7f], ex_by_lbl[l7r]
        c6 = cand_pbe[mid6]
        E5, V5 = 8 * p5["e_raw_pa"], 8 * p5["v_pa"]
        E6, V6 = 9 * c6["e_raw_pa"], 9 * c6["v_pa"]
        E7f, V7f = 10 * p7f["e_raw_pa"], 10 * p7f["v_pa"]
        E7r, V7r = 10 * p7r["e_raw_pa"], 10 * p7r["v_pa"]
        dE56 = (E6 - E5) - E_H_RAW
        dE67f = (E7f - E6) - E_H_RAW
        U_fcc = dE67f - dE56
        dg_300 = (-dE56 + dmu_300_1bar) * 1000.0
        dg_77 = (-dE56 + dmu_77_1bar) * 1000.0

        def cross_P(dE, Va, Ka, Vb, Kb, T):
            return brentq(lambda P: dE + bm2_int_VdP_eV(P, Vb, Kb)[0] - bm2_int_VdP_eV(P, Va, Ka)[0] - joubert_dmu_H_eV(P, T), 0.1, 100.0)

        p56_300 = cross_P(dE56, V5, p5["K0"], V6, k6_nom, 300.0)
        p67_300 = cross_P(dE67f, V6, k6_nom, V7f, p7f["K0"], 300.0)
        p56_1000 = cross_P(dE56, V5, p5["K0"], V6, k6_nom, 1000.0)
        p67_1000 = cross_P(dE67f, V6, k6_nom, V7f, p7f["K0"], 1000.0)

        dV_67r = V7r - V6
        p_r3m_to_fcc = brentq(lambda P: (E7f + bm2_int_VdP_eV(P, V7f, p7f["K0"])[0]) - (E7r + bm2_int_VdP_eV(P, V7r, p7r["K0"])[0]), 0.0, 50.0)
        p_r3m_destab = {}
        p_probe = np.linspace(0.05, 5.0, 100)
        for T in (300.0, 1000.0):
            def f_r3m(P):
                return (E7r + bm2_int_VdP_eV(P, V7r, p7r["K0"])[0]) - (E6 + bm2_int_VdP_eV(P, V6, k6_nom)[0] + E_H_RAW + joubert_dmu_H_eV(P, T))
            vals_p = [f_r3m(P) for P in p_probe]
            p_lo = float(p_probe[int(np.argmin(vals_p))])
            assert f_r3m(p_lo) < 0.0 and f_r3m(50.0) > 0.0
            p_r3m_destab[int(T)] = brentq(f_r3m, p_lo, 50.0)
        assert dV_67r > 15.0 and 5.0 < p_r3m_to_fcc < 25.0
        print(f"      {lbl6:8s}: U_eff^FCC={U_fcc:+.4f} eV/H | topo [P56,P67] @300K=[{p56_300:4.1f},{p67_300:4.1f}], @1000K=[{p56_1000:4.1f},{p67_1000:4.1f}] GPa | dG_out(77/300K)={dg_77:+.1f}/{dg_300:+.1f} meV/H")
        print(f"                R-3m(166) X2MH7: dV(6->7r)={dV_67r:+5.2f} A^3/H | P(R-3m->FCC)={p_r3m_to_fcc:4.1f} GPa | R-3m destab vs H6+H > {p_r3m_destab[300]:4.1f} (300K) / {p_r3m_destab[1000]:4.1f} GPa (1000K)")
        for bdesc, bk6, bov in fh_brackets:
            rfh = full_hull_window(lbl6, bk6, bov)
            w3 = f"[{rfh[300]['win'][0]:4.1f},{rfh[300]['win'][1]:4.1f}]" if rfh[300]["win"] else "CLOSED"
            w1 = f"[{rfh[1000]['win'][0]:4.1f},{rfh[1000]['win'][1]:4.1f}]" if rfh[1000]["win"] else "CLOSED"
            print(f"                Full-hull [{bdesc:18s}]: 300K={rfh[300]['min_dg']:+5.1f} {w3:11s} | 1000K={rfh[1000]['min_dg']:+5.1f} {w1:11s}")
            if lbl6 == "Al2ReH6" and bdesc == "Matched DFPT 128.6":
                assert abs(rfh[300]["min_dg"]) < oos_dfpt_mae and abs(rfh[1000]["min_dg"]) < oos_dfpt_mae
            if lbl6 == "Al2ReH6" and bdesc == "Stiff H6 (+20%)":
                assert rfh[1000]["min_dg"] > 0.0  # Closes at 1000 K within +/-20% stiffness spread!
        if lbl6 == "Al2ReH6":
            print(f"                -> EOS VERDICT (Point 3): UNRESOLVED pending direct finite-P DFT! All nominal margins (8.0-20.7 meV/at)")
            print(f"                   lie well inside the {oos_dfpt_mae:.1f} meV/at out-of-sample EOS MAE, and +20% stiffening closes the 1000 K window.")

    # Zero-excess-H2 solid-state route: 2 AlH3 + M -> Al2MH6
    e_AlH3_50 = m50_id["agm086353834"]
    e_Al2MnH6_50 = m50_id["agm002374192"]
    dH_ss_Mn_50 = (9 * e_Al2MnH6_50["e_raw_pa"] - 8 * e_AlH3_50["e_raw_pa"] - el_m50["Mn"]["e_raw_pa"]) * 1000.0 / 9.0
    dV_ss_Mn_50 = (9 * e_Al2MnH6_50["v_pa"] - 8 * e_AlH3_50["v_pa"] - el_m50["Mn"]["v_pa"])
    assert dH_ss_Mn_50 < -300.0 and dV_ss_Mn_50 < -3.0
    print(f"      EXACT MatPES 50 GPa solid-state 2 AlH3(62) + Mn -> Al2MnH6: dH = {dH_ss_Mn_50:+.1f} meV/at, dV = {dV_ss_Mn_50:+.2f} A^3/f.u.")
    p_AlH3_r = ex_by_lbl["AlH3(167)"]
    for M, kM, mid6, k6 in [("Mn", 130.0, "agm002374192", 126.66), ("Re", 360.0, "agm002374193", kv_re6)]:
        c6 = cand_pbe[mid6]

        def dg_ss(P):
            return (9 * (c6["e_raw_pa"] + bm2_int_VdP_eV(P, c6["v_pa"], k6)[0])
                    - 8 * (p_AlH3_r["e_raw_pa"] + bm2_int_VdP_eV(P, p_AlH3_r["v_pa"], 50.0)[0])
                    - (el_p25[M]["e_raw_pa"] + bm2_int_VdP_eV(P, el_p25[M]["v_pa"], kM)[0])) / 9.0

        p_cr = brentq(dg_ss, 0.0, 50.0)
        print(f"      PBE25 solid-state 2 AlH3(R-3c) + {M} -> Al2{M}H6: exothermic > {p_cr:.2f} GPa, dH(25 GPa) = {dg_ss(25.0)*1000:+.1f} meV/at")

    # --- 4e. Complete Full-Hull 0-50 GPa Audit of ALL 20 Remaining Non-No-Go Phases (+ 3 WS8-flagged No-Go Phases) ---
    print("\n    [4e] Complete 0-50 GPa Full-Hull Audit of All 20 Remaining Non-No-Go Phases (300 K & 1000 K):")
    print("         (Zero phases skipped for unconfirmed WS8 flags or broadening-sensitive dos6 dropouts!)")
    skip_7 = {"Al2ReH6", "Mg2RhH6", "Al2MnH6", "Al2TcH6", "Mg2IrH6", "Mg2PtH6", "KInH3"}
    rem20 = [c["formula"] for c in sorted(non_nogo_27, key=lambda x: eh50_map[x["formula"]][0]) if c["formula"] not in skip_7]
    assert len(rem20) == 20
    n_closed_all = n_1000_closed_glob = n_eos_open_1000 = n_m50_onhull = 0
    for form in rem20:
        c = by_cerq_form[form]
        mid = c["agm_id"]
        comp = parse_formula(form)
        cp = cand_pbe[mid]
        cls = cation_class(comp)
        k_dfpt = get_clean_K0(mid, form, comp)
        k_glob = max(k_dfpt, zen_floor_K0(cp["v_pa"], comp, zen_min))
        k_cmed = max(k_dfpt, zen_floor_K0(cp["v_pa"], comp, class_zen_stats[cls][1]))
        # Use MatPES-fit K for Mg2NiH6 (since its exact 50 GPa structure agm082052020 is in m50!)
        k_eval_glob = K0_from_V0_V50(cp["v_pa"], m50_id["agm082052020"]["v_pa"]) if form == "Mg2NiH6" else k_glob
        rg_bm = full_hull_window(form, k_eval_glob, back_mode="bm2")
        rg_ln = full_hull_window(form, k_eval_glob, back_mode="linear")
        rm_bm = full_hull_window(form, k_cmed, back_mode="bm2")
        if form == "Mg2NiH6":
            n_m50_onhull += 1
            verdict = "ON MATPES-50 HULL (pseudo -12.0); Tc16 d2/d6/d10=15.8/15.9/22.0 K"
        elif rg_bm[300]["min_dg"] > 0 and rg_bm[1000]["min_dg"] > 0 and rg_ln[1000]["min_dg"] > 0 and rm_bm[1000]["min_dg"] > 0:
            n_closed_all += 1
            verdict = "CLOSED (all brackets)"
        elif rg_bm[1000]["min_dg"] > 0 and rm_bm[1000]["min_dg"] > 0:
            n_1000_closed_glob += 1
            verdict = "CLOSED@1000K / EOS-sens@300K"
        else:
            n_eos_open_1000 += 1
            verdict = "EOS-SENSITIVE (UNRESOLVED)"
        flags = []
        if mid not in ph_res:
            flags.append("DFPT=UNTESTED")
        else:
            if ph_res[mid]["fmin_ws8"] < -20.0 or ph_res[mid]["fmin_ws8_crys"] < -20.0:
                flags.append("WS8-flag")
            if ph_res[mid]["K_V_GPa"] <= 0.0:
                flags.append(f"KV={ph_res[mid]['K_V_GPa']:.1f}/{ph_res[mid]['K_V_crys_GPa']:.1f}")
            if c in all3_fail:
                flags.append("Tc16<20K(all3)")
            elif c in sens_d6_fail:
                flags.append("Tc16<20K(d6-sens)")
        flag_s = (" [" + "; ".join(flags) + "]") if flags else ""
        w1g = f"[{rg_bm[1000]['win'][0]:.1f},{rg_bm[1000]['win'][1]:.1f}]" if rg_bm[1000]["win"] else "CLOSED"
        print(f"      {form:10s} (Eh50_0K={eh50_map[form][0]:+6.1f}): "
              f"Glob(K={k_eval_glob:4.1f}) 300/1000K={rg_bm[300]['min_dg']:+6.1f}/{rg_bm[1000]['min_dg']:+6.1f} ({w1g:11s}) | "
              f"Lin1000K={rg_ln[1000]['min_dg']:+6.1f} | "
              f"ClsMed(K={k_cmed:4.1f}) 1000K={rm_bm[1000]['min_dg']:+6.1f} -> {verdict}{flag_s}")
    assert n_closed_all == 12 and n_1000_closed_glob == 2 and n_eos_open_1000 == 5 and n_m50_onhull == 1
    print(f"      Summary of 20 remaining non-No-Go phases: {n_closed_all}/20 closed across all brackets (incl. Cs2NaSnH6, Pb2CuRuH6, Li2AuH2, Na3Pd2H9, AlHgH3),")
    print(f"        {n_1000_closed_glob}/20 closed at 1000 K / EOS-sens at 0-300 K (Ga2RuH6, Mg2PdH6), {n_m50_onhull}/20 on exact MatPES-50 hull with marginal Tc (Mg2NiH6),")
    print(f"        {n_eos_open_1000}/20 EOS-sensitive / unresolved at 1000 K without direct 50 GPa DFT (K2HgAuH6, Na2AuH6, K2LiCuH6, K2InCuH6, Ga2OsH6).")

    print("    Cross-check of the 3 relabeled WS8-flagged phases that already failed Nominal BM2 No-Go (full-hull 0-50 GPa):")
    for form in ("TiHMg3", "Rb2AlHgH6", "Na2MgCuH6"):
        c = by_cerq_form[form]
        mid = c["agm_id"]
        comp = parse_formula(form)
        cp = cand_pbe[mid]
        cls = cation_class(comp)
        k_glob = max(get_clean_K0(mid, form, comp), zen_floor_K0(cp["v_pa"], comp, zen_min))
        k_cmed = max(get_clean_K0(mid, form, comp), zen_floor_K0(cp["v_pa"], comp, class_zen_stats[cls][1]))
        rg_bm = full_hull_window(form, k_glob, back_mode="bm2")
        rm_bm = full_hull_window(form, k_cmed, back_mode="bm2")
        assert rg_bm[300]["min_dg"] > 100.0 and rg_bm[1000]["min_dg"] > 100.0 and rm_bm[1000]["min_dg"] > 100.0
        print(f"      {form:10s}: Glob(K={k_glob:4.1f}) 300/1000K={rg_bm[300]['min_dg']:+6.1f}/{rg_bm[1000]['min_dg']:+6.1f} | ClsMed(K={k_cmed:4.1f}) 1000K={rm_bm[1000]['min_dg']:+6.1f} -> CLOSED (all brackets)")

    print("\n================================================================================")
    print(f"ALL ASSERTIONS PASSED (exit 0) in {time.time()-t0:.2f}s.")
    print("================================================================================")


if __name__ == "__main__":
    main()
