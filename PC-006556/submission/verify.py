#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons problem PC-006556 (PC-6556):
  "Ambient-pressure synthesis and superconductivity of predicted metastable multinary hydrides"

Requirements: Python 3 stdlib + numpy + scipy ONLY. Zero network access. CWD-independent.
Loads raw CC-BY-4.0 primary DFT/DFPT datasets bundled in ./data/pc6556_bundle.json.gz and
live-recomputes from scratch:
  1. Stage-0 Baseline: Raw vs corrected Alexandria PBE 2025 LP convex hulls across all 53/53
     Cerqueira et al. (2024) metastable multinary hydrides (+ 6 binaries), molecular-H2 adduct
     elimination (40/40 -> 0/40), independent correction-free MatPES 0 GPa cross-validation,
     and 53/53 same-composition lower-energy / insulating polymorph audit.
  2. Track 2 Exact QE DFPT Audit (all 62 raw force-constant crystals): coarse DFPT eigenvalue
     reproduction error (< 0.01 cm^-1), dense 8x8x8 Wigner-Seitz off-grid phonon instability
     audit (6/53 multinaries + ZrH3), harmonic ZPE balances, exact finite-difference Voigt
     bulk moduli K_V^DFPT on 64-point Fibonacci sphere, and exact unstrided linearized
     Matsubara Migdal-Eliashberg Tc(mu*) + Morel-Anderson cutoff invariance + smearing audit.
  3. Track 1 Finite-Compressibility Volume-Turnover No-Go Theorem & 50 GPa Cross-Calibration:
     BM2 enthalpy calibration across 12 persistent hydrides + 4 exact MatPES 50 GPa targets,
     empirical 84-hydride MatPES 50 GPa Zen volume floor, rigid vs nominal BM2 vs adversarial
     soft-candidate No-Go counts (0-150 GPa, Joubert 2010 / Loubeyre Vinet H2 EOS), and
     complete 53/53 MatPES 50 GPa hull screening.
  4. Track 3 Intermediate-Pressure Phase Diagrams (0-50 GPa, 300 K & 1000 K), Group-7 vs
     Group-9 Topotactic Curvature Law, Explicit Verdicts on Named Examples (Mg2IrH6, Mg2PtH6,
     KInH3), Zero-Excess-H2 Solid-State Route (2 AlH3 + M -> Al2MH6), and Ambient-Pressure
     Decompression Survival Ranking (300 K vs 77 K, 1 bar) of the 3 Non-Radioactive Survivors
     (Al2ReH6, Mg2RhH6, Al2MnH6).
"""
import gzip
import json
import math
import os
import re
import sys
import time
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

def max_eliashberg_eig(T, w_K, a2f, mu_star, w_c_K=5802.25, n_max_cap=None, mu_rescale_w0_K=None):
    mask = w_K > 10.0 * CM1_TO_K
    w = w_K[mask]
    f = np.maximum(a2f[mask], 0.0)
    if n_max_cap is None:
        n_max_cap = 450 if T < 10.0 else 260
    N = int(math.ceil((w_c_K / (np.pi * T) - 1.0) / 2.0)) + 1
    N = max(12, min(N, n_max_cap))
    if mu_rescale_w0_K is not None and mu_star > 0:
        w_N = (2 * N - 1) * np.pi * T
        mu_eff = 1.0 / (1.0 / mu_star + math.log(mu_rescale_w0_K / w_N))
    else:
        mu_eff = mu_star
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
    K = lam_m[idx_diff] + lam_m[idx_sum] - 2.0 * mu_eff
    scale = 1.0 / np.sqrt(twon1 * Z)
    K_sym = K * (scale[:, None] * scale[None, :])
    return float(np.linalg.eigvalsh(K_sym)[-1])

def solve_tc(w_K, a2f, mu_star, w_c_K=5802.25, mu_rescale_w0_K=None):
    if max_eliashberg_eig(2.0, w_K, a2f, mu_star, w_c_K, mu_rescale_w0_K=mu_rescale_w0_K) <= 1.0:
        return 0.0
    t_hi = 40.0
    while max_eliashberg_eig(t_hi, w_K, a2f, mu_star, w_c_K, mu_rescale_w0_K=mu_rescale_w0_K) > 1.0 and t_hi < 500.0:
        t_hi *= 2.0
    if t_hi >= 500.0:
        return t_hi
    return float(brentq(lambda T: max_eliashberg_eig(T, w_K, a2f, mu_star, w_c_K, mu_rescale_w0_K=mu_rescale_w0_K) - 1.0, 2.0, t_hi, xtol=5e-3))

def find_mu_crit(w_K, a2f, T_target=20.0):
    if max_eliashberg_eig(T_target, w_K, a2f, 0.0) <= 1.0:
        return 0.0
    if max_eliashberg_eig(T_target, w_K, a2f, 0.60) >= 1.0:
        return 0.60
    return float(brentq(lambda m: max_eliashberg_eig(T_target, w_K, a2f, m) - 1.0, 0.0, 0.60, xtol=1e-4))

# ---------- Exact WS8 Phonon Stability + Coarse DFPT Check + Voigt K_V^DFPT ----------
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

    # 1. Exact coarse-grid DFPT reproduction check (before ASR)
    max_err = 0.0
    fmin_coarse = 1e9
    for d in rec["dyn"]:
        q_frac = lat_alat @ np.array(d["q"], dtype=float)
        phase = np.exp(-2j * np.pi * (R_arr @ q_frac))
        D = np.einsum("ijrab,r->iajb", fc, phase).reshape(3 * nat, 3 * nat)
        w2 = np.linalg.eigvalsh(0.5 * (D + D.conj().T) * m_mat)
        f_calc = np.sort(np.sign(w2) * np.sqrt(np.abs(w2)) * RY_TO_CM1)
        f_ref = np.sort(np.array(d["f"], dtype=float))
        max_err = max(max_err, float(np.max(np.abs(f_calc - f_ref))))
        fmin_coarse = min(fmin_coarse, float(np.min(f_ref)))

    # 2. Translational ASR + Exact Wigner-Seitz minimum-image mapping
    fc_asr = fc.copy()
    asr_res = fc_asr.sum(axis=(1, 2))
    for i in range(nat):
        fc_asr[i, i, 0] -= asr_res[i]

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
    fc_ws = np.zeros((nat, nat, n_ws, 3, 3), dtype=float)
    for i, j, r, k_ws, w in triplets:
        fc_ws[i, j, k_ws] += w * fc_asr[i, j, r]
    fc_ws_mat = np.transpose(fc_ws, (2, 0, 3, 1, 4)).reshape(n_ws, 3 * nat, 3 * nat) * m_mat[None, :, :]

    # 3. Dense 8x8x8 WS8 BZ diagonalization + ZPE
    g1 = np.arange(dense_n, dtype=float) / dense_n
    q_dense = np.array([[a, b, c] for a in g1 for b in g1 for c in g1], dtype=float)
    phases = np.exp(-2j * np.pi * (q_dense @ ws_R_arr.T))
    all_f = []
    for s in range(0, len(q_dense), 64):
        D_c = np.tensordot(phases[s:s + 64], fc_ws_mat, axes=([1], [0]))
        D_c = 0.5 * (D_c + np.conj(np.transpose(D_c, (0, 2, 1))))
        w2_c = np.linalg.eigvalsh(D_c)
        all_f.append(np.sign(w2_c) * np.sqrt(np.abs(w2_c)) * RY_TO_CM1)
    arr = np.vstack(all_f)
    zpe_meV = 0.5 * float(np.sum(np.maximum(arr, 0.0))) / (len(q_dense) * nat) * CM1_TO_EV * 1000.0
    fmin_ws8 = float(np.min(arr))
    q_min = q_dense[int(np.argmin(np.min(arr, axis=1)))]
    on_coarse = all(abs(q_min[k] * qgrid[k] - round(q_min[k] * qgrid[k])) < 1e-6 for k in range(3))

    # 4. Rotation-invariant exact Voigt finite-difference bulk modulus K_V^DFPT (64-pt Fibonacci sphere)
    R_cart_bohr = (ws_R_arr @ lat) / BOHR_TO_A
    rho_ry = float(np.sum(masses_ry)) / vol_bohr3
    sqrt_m = np.sqrt(masses_ry / np.sum(masses_ry))
    u_long = (sqrt_m[None, :, None] * FIB_DIRS[:, None, :]).reshape(len(FIB_DIRS), 3 * nat)
    def acoustic_proj(qm):
        ph = np.exp(-1j * (qm * (FIB_DIRS @ R_cart_bohr.T)))
        D = np.tensordot(ph, fc_ws_mat, axes=([1], [0]))
        D = 0.5 * (D + np.conj(np.transpose(D, (0, 2, 1))))
        vals, vecs = np.linalg.eigh(D)
        w2 = vals[:, :3]
        ov2 = np.abs(np.einsum("da,dam->dm", u_long, vecs[:, :, :3]))**2
        return np.sum(ov2 * w2, axis=1), np.sum(w2, axis=1)

    q1, q2 = 0.015, 0.030
    w2L1, w2tr1 = acoustic_proj(q1)
    w2L2, w2tr2 = acoustic_proj(q2)
    dq2 = q2**2 - q1**2
    rho_L = rho_ry * float(np.mean((w2L2 - w2L1) / dq2)) * RY_BOHR3_TO_GPA
    rho_tr = rho_ry * float(np.mean((w2tr2 - w2tr1) / dq2)) * RY_BOHR3_TO_GPA
    K_V = (5.0 / 3.0) * rho_L - (2.0 / 3.0) * rho_tr

    return {
        "max_err": max_err, "fmin_coarse": fmin_coarse, "fmin_ws8": fmin_ws8,
        "q_min": [round(float(x), 4) for x in q_min], "on_coarse": on_coarse,
        "zpe_meV": zpe_meV, "K_V_GPa": K_V, "qgrid": qgrid,
    }

def main():
    t0 = time.time()
    here = os.path.dirname(os.path.abspath(__file__))
    bundle_path = os.path.join(here, "data", "pc6556_bundle.json.gz")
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

    # Verify molecular-H2 adduct elimination: 40/40 on corrected hull -> 0/40 on raw hull
    adducts = [e for e in p25 if len(e["comp"]) > 1 and (e.get("dhh_min", 99.0) or 99.0) < 0.90]
    adducts_on_raw = 0
    for ad in adducts:
        eh_r, _ = solve_lp_hull(p25, ad["comp"], "e_raw_pa")
        if (ad["e_raw_pa"] - eh_r) * 1000.0 < 0.05:
            adducts_on_raw += 1
    m0_adducts = [e for e in m0 if len(e["comp"]) > 1 and (e.get("dhh_min", 99.0) or 99.0) < 0.90]
    assert abs(h2_shift_meV - 152.341) < 0.01
    assert len(adducts) == 40 and adducts_on_raw == 0 and len(m0_adducts) == 0

    print(f"\n[1] Stage-0 Convex Hull Baseline & Molecular-H2 Distortion Audit:")
    print(f"    Alexandria PBE 2025 pure-H2 shift: +{h2_shift_meV:.3f} meV/H (E_raw={E_H_RAW:.6f}, E_corr={E_H_CORR:.6f} eV/H)")
    print(f"    Physisorbed molecular-H2 adducts (d_HH < 0.90 A): {len(adducts)}/40 on corrected hull -> {adducts_on_raw}/40 on raw hull (MatPES 0 GPa: {len(m0_adducts)}/{len(m0)})")

    # Cross-validate Raw PBE 2025 vs correction-free MatPES 0 GPa on headline systems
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
    print(f"    53/53 Multinaries: {n_h2_distorted}/53 H2-distorted (max +{max_art:.1f} meV/at); {n_poly_any}/53 below same-comp polymorph ({n_poly_ins}/53 insulating)")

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
                drec = {"lam": lam, "wlog_K": wlog, "w2_K": w2}
                if dk == "a2F.dos6":
                    drec["Tc10"] = solve_tc(w_K, f_a2f, 0.10)
                    drec["Tc16"] = solve_tc(w_K, f_a2f, 0.16)
                    drec["mu_crit_20K"] = find_mu_crit(w_K, f_a2f, 20.0)
                    # Morel-Anderson cutoff-invariance check at 10*w_max
                    drec["Tc10_rescaled"] = solve_tc(w_K, f_a2f, 0.10, w_c_K=10.0 * float(w_K[-1]), mu_rescale_w0_K=5802.25)
                else:
                    drec["Tc10"] = solve_tc(w_K, f_a2f, 0.10)
                me_dict[dk] = drec
        me_res[mid] = me_dict

    max_dfpt_err = max(v["max_err"] for v in ph_res.values())
    assert max_dfpt_err < 0.01, f"DFPT reproduction error too large: {max_dfpt_err}"
    print(f"    Completed {len(dfpt_raw)} crystals in {time.time()-t_dfpt:.1f}s | Max coarse DFPT error = {max_dfpt_err:.5f} cm^-1")

    ws8_fail_multi = [c for c in multinaries if c["agm_id"] in ph_res and ph_res[c["agm_id"]]["fmin_ws8"] < -20.0]
    ws8_fail_bin = [c for c in binaries if c["agm_id"] in ph_res and ph_res[c["agm_id"]]["fmin_ws8"] < -20.0]
    assert len(ws8_fail_multi) == 6 and len(ws8_fail_bin) == 1
    assert all(not ph_res[c["agm_id"]]["on_coarse"] for c in ws8_fail_multi), "All 6 WS8 instabilities must be off-grid!"
    print(f"    WS8 off-grid phonon instabilities (<-20 cm^-1): {len(ws8_fail_multi)}/53 multinaries (+ {len(ws8_fail_bin)}/6 binary ZrH3):")
    for c in ws8_fail_multi + ws8_fail_bin:
        p = ph_res[c["agm_id"]]
        print(f"      {c['formula']:10s} ({c['agm_id']}): coarse={p['fmin_coarse']:+6.1f} -> WS8={p['fmin_ws8']:+7.1f} cm^-1 @ q={p['q_min']} (on_coarse={p['on_coarse']})")

    mu16_fail = [c for c in multinaries if c["agm_id"] in me_res and "a2F.dos6" in me_res[c["agm_id"]] and me_res[c["agm_id"]]["a2F.dos6"]["Tc16"] < 20.0]
    assert len(mu16_fail) == 11
    max_ma_drift = max(abs(me_res[c["agm_id"]]["a2F.dos6"]["Tc10"] - me_res[c["agm_id"]]["a2F.dos6"]["Tc10_rescaled"])
                       for c in multinaries if c["agm_id"] in me_res and "a2F.dos6" in me_res[c["agm_id"]])
    max_ma_rel = max(abs(me_res[c["agm_id"]]["a2F.dos6"]["Tc10"] - me_res[c["agm_id"]]["a2F.dos6"]["Tc10_rescaled"]) / max(me_res[c["agm_id"]]["a2F.dos6"]["Tc10"], 1.0)
                     for c in multinaries if c["agm_id"] in me_res and "a2F.dos6" in me_res[c["agm_id"]])
    assert max_ma_drift < 1.5 and max_ma_rel < 0.02, f"Morel-Anderson drift too large: {max_ma_drift:.2f} K ({max_ma_rel*100:.2f}%)"
    print(f"    Matsubara Eliashberg audit: {len(mu16_fail)}/53 multinaries drop below 20 K at mu*=0.16 (max Morel-Anderson cutoff drift = {max_ma_drift:.2f} K / {max_ma_rel*100:.2f}%)")
    for mid, lbl in [("agm002374193", "Al2ReH6"), ("agm002153628", "Mg2RhH6"), ("agm002374192", "Al2MnH6"),
                     ("agm005682975", "Al2TcH6"), ("agm002153623", "Mg2IrH6"), ("agm002154264", "Mg2PtH6"),
                     ("agm002490653", "KInH3"), ("agm002153625", "Mg2NiH6"), ("agm002496294", "NaPdH3(221)")]:
        d6 = me_res[mid]["a2F.dos6"]
        d2 = me_res[mid]["a2F.dos2"]["Tc10"]
        d10 = me_res[mid]["a2F.dos10"]["Tc10"]
        p = ph_res[mid]
        print(f"      {lbl:11s}: K_V={p['K_V_GPa']:5.1f} GPa, ZPE={p['zpe_meV']:5.1f} meV/at | Tc(0.10/0.16)={d6['Tc10']:5.1f}/{d6['Tc16']:5.1f} K (mu_crit={d6['mu_crit_20K']:.3f}; d2/d6/d10={d2:.1f}/{d6['Tc10']:.1f}/{d10:.1f})")

    # Exact ZPE balance check for Mg2RhH5 -> Mg2RhH6 and Mg2IrH5 -> Mg2IrH6
    ZPE_H2_H = 0.25 * 4401.21 * CM1_TO_EV * 1000.0  # 136.42 meV/H
    dzpe_rh = 9 * ph_res["agm002153628"]["zpe_meV"] - 8 * ph_res["agm005941475"]["zpe_meV"] - ZPE_H2_H
    dzpe_ir = 9 * ph_res["agm002153623"]["zpe_meV"] - 8 * ph_res["agm006138393"]["zpe_meV"] - ZPE_H2_H
    assert dzpe_rh < -40.0 and dzpe_ir > 90.0
    print(f"    Exact harmonic ZPE reaction balance: Mg2RhH5->6 = {dzpe_rh:+.1f} meV/H (favorable), Mg2IrH5->6 = {dzpe_ir:+.1f} meV/H (unfavorable)")

    # =========================================================================
    # SECTION 3: TRACK 1 FINITE-COMPRESSIBILITY VOLUME-TURNOVER & 50 GPa CALIBRATION
    # =========================================================================
    print(f"\n[3] Track 1 Finite-Compressibility Volume-Turnover No-Go & MatPES 50 GPa Calibration:")
    # 3a. Validate BM2 formation enthalpy across all 12 persistent hydrides in MatPES 0->50 GPa
    m0_id = {e["mat_id"]: e for e in m0}
    m50_id = {e["mat_id"]: e for e in m50}
    cal_errs = []
    for mid, e50 in m50_id.items():
        if "H" in e50["comp"] and len(e50["comp"]) >= 2 and mid in m0_id:
            e0 = m0_id[mid]
            nt = sum(e50["comp"].values())
            dHf50_ex = e50["e_raw_pa"] - sum((v / nt) * el_m50[el]["e_raw_pa"] for el, v in e50["comp"].items())
            dHf0_ex = e0["e_raw_pa"] - sum((v / nt) * el_m0[el]["e_raw_pa"] for el, v in e0["comp"].items())
            k_fit = K0_from_V0_V50(e0["v_pa"], e50["v_pa"])
            dHf50_bm = dHf0_ex + bm2_int_VdP_eV(50.0, e0["v_pa"], k_fit)[0] - sum((v / nt) * dH_el_m50[el] for el, v in e0["comp"].items())
            cal_errs.append(abs((dHf50_bm - dHf50_ex) * 1000.0))
    assert len(cal_errs) == 12 and np.mean(cal_errs) < 15.0

    # 3b. Empirical Zen volume floor across all 84 MatPES 50 GPa multinary hydrides
    zen_ratios = []
    for e in m50:
        if "H" in e["comp"] and len(e["comp"]) >= 3:
            nt = sum(e["comp"].values())
            v_zen = sum((v / nt) * el_m50[el]["v_pa"] for el, v in e["comp"].items())
            zen_ratios.append(e["v_pa"] / v_zen)
    zen_min = float(min(zen_ratios))
    zen_med = float(np.median(zen_ratios))
    assert len(zen_ratios) == 84 and abs(zen_min - 0.836) < 0.002
    print(f"    MatPES 0->50 GPa BM2 calibration ({len(cal_errs)} persistent hydrides): mean |err| = {np.mean(cal_errs):.1f} meV/at")
    print(f"    84 MatPES 50 GPa multinary hydrides: V50/V50_Zen in [{zen_min:.3f}, {max(zen_ratios):.3f}] (median {zen_med:.3f})")

    # Build clean single-phase K0 accessor (using live-computed K_V^DFPT!)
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

    P_GRID = np.array([0.0, 0.1, 0.5] + list(range(1, 101)) + [125.0, 150.0], dtype=float)
    DMU_300 = np.array([joubert_dmu_H_eV(P, 300.0) for P in P_GRID])

    # Precompute MatPES 50 GPa formation enthalpy table
    m50_dHf = []
    for e in m50:
        nt = sum(e["comp"].values())
        ec = dict(e)
        ec["dHf50"] = e["e_raw_pa"] - sum((v / nt) * el_m50[el]["e_raw_pa"] for el, v in e["comp"].items())
        m50_dHf.append(ec)

    n_nogo_rig = n_nogo_nom = n_nogo_adv = 0
    survivors_stage12 = []
    eh50_map = {}
    for c in multinaries:
        mid = c["agm_id"]
        r = stage0[mid]
        comp = r["comp"]
        nt = sum(comp.values())
        k_cand = get_clean_K0(mid, c["formula"], comp)
        v50_zen = sum((v / nt) * el_m50[el]["v_pa"] for el, v in comp.items())
        k_phys = max(k_cand, K0_from_V0_V50(r["v_pa"], zen_min * v50_zen))
        fac_sols = [(e, w, get_clean_K0(e["mat_id"], e["formula"], e["comp"])) for e, w in r["fac_raw"] if list(e["comp"].keys()) != ["H"]]

        def has_stab(kc, sfac, rigid=False):
            for idx_p, P in enumerate(P_GRID):
                if rigid:
                    ic = P * r["v_pa"] / EV_A3_TO_GPA
                    ifac = sum(w * (P * e["v_pa"] / EV_A3_TO_GPA) for e, w, _ in fac_sols)
                else:
                    ic, _ = bm2_int_VdP_eV(P, r["v_pa"], kc)
                    ifac = sum(w * bm2_int_VdP_eV(P, e["v_pa"], k0 * sfac)[0] for e, w, k0 in fac_sols)
                if (r["eh_raw_meV"] / 1000.0) + ic - ifac - r["h2_frac"] * DMU_300[idx_p] <= 0.0:
                    return True
            return False

        ok_rig = has_stab(1e9, 1.0, rigid=True)
        ok_nom = has_stab(k_phys, 1.0, rigid=False)
        ok_adv = has_stab(0.70 * k_cand, 1.30, rigid=False)
        if not ok_rig: n_nogo_rig += 1
        if not ok_nom: n_nogo_nom += 1
        if not ok_adv: n_nogo_adv += 1

        # 50 GPa MatPES hull distance (exact if on MatPES 50, else calibrated BM2 with k_phys)
        dHf50_hull, fac50 = solve_lp_hull(m50_dHf, comp, "dHf50")
        on_50 = any(e["mat_id"] == mid for e, _ in fac50)
        dHf0 = r["e_raw_pa"] - sum((v / nt) * el_p25[el]["e_raw_pa"] for el, v in comp.items())
        dH_el = sum((v / nt) * dH_el_m50[el] for el, v in comp.items())
        eh50 = 0.0 if on_50 else ((dHf0 + bm2_int_VdP_eV(50.0, r["v_pa"], k_phys)[0] - dH_el) - dHf50_hull) * 1000.0
        eh50_map[c["formula"]] = (eh50, on_50, [(e["formula"], round(w, 3)) for e, w in fac50])

        ws_ok = (mid not in ph_res) or (ph_res[mid]["fmin_ws8"] >= -20.0)
        tc_ok = (mid not in me_res) or ("a2F.dos6" not in me_res[mid]) or (me_res[mid]["a2F.dos6"]["Tc16"] >= 20.0)
        if ws_ok and tc_ok and ok_nom:
            survivors_stage12.append(c["formula"])

    assert n_nogo_rig == 18 and 24 <= n_nogo_nom <= 28 and 3 <= n_nogo_adv <= 6
    assert 18 <= len(survivors_stage12) <= 21
    print(f"    Volume-Turnover / dV>0 NO-GO (300 K, <=150 GPa): Rigid={n_nogo_rig}/53, Nominal BM2(Zen-floored)={n_nogo_nom}/53, Adversarial(0.70/1.30)={n_nogo_adv}/53")
    print(f"    Combined Stages 1+2 survivors (WS8 OK & Tc(0.16)>=20 K & Nominal BM2 OK): {len(survivors_stage12)}/53")
    print(f"    Exact MatPES 50 GPa on-hull Cerqueira multinaries: Al2MnH6 (on50={eh50_map['Al2MnH6'][1]}), Mg2IrH6 (on50={eh50_map['Mg2IrH6'][1]}, missing Mg2IrH7!), Mg2NiH6 (Tc16=15.9 K), NaPdH3 Pm-3m (Tc16=2.5 K)")
    assert eh50_map["Al2MnH6"][1] and eh50_map["Mg2IrH6"][1]
    assert eh50_map["KInH3"][0] > 110.0 and eh50_map["Al2ReH6"][0] < -60.0 and eh50_map["Mg2RhH6"][0] < -150.0

    # =========================================================================
    # SECTION 4: TRACK 3 TOPOTACTIC CURVATURE, NAMED EXAMPLES & FINAL SURVIVORS
    # =========================================================================
    print(f"\n[4] Track 3 Group-7 vs Group-9 Topotactic Curvature, Named Examples & Decompression:")
    ex_by_lbl = {e["label"]: e for e in extra_pbe}
    x2mh_defs = [
        ("Al2ReH6", "Al2ReH5(107)", "agm002374193", "Al2ReH7(225)", "Al2ReH7(166)", ph_res["agm002374193"]["K_V_GPa"]),
        ("Mg2RhH6", "Mg2RhH5(107)", "agm002153628", "Mg2RhH7(225)", "Mg2RhH7(166)",  80.0),
        ("Al2MnH6", "Al2MnH5(107)", "agm002374192", "Al2MnH7(225)", "Al2MnH7(166)", 126.7),
        ("Al2TcH6", "Al2TcH5(107)", "agm005682975", "Al2TcH7(225)", "Al2TcH7(166)", ph_res["agm005682975"]["K_V_GPa"]),
        ("Mg2IrH6", "Mg2IrH5(107)", "agm002153623", "Mg2IrH7(225)", "Mg2IrH7(166)",  83.9),
    ]
    dmu_300_1bar = ideal_h2_dmu_H_1bar_eV(300.0)
    dmu_77_1bar = ideal_h2_dmu_H_1bar_eV(77.0)
    assert abs((dmu_77_1bar - dmu_300_1bar) * 1000.0 - 133.18) < 0.2
    print(f"    H2 1-bar gas-entropy shift: 300 K = {dmu_300_1bar*1000:.2f} meV/H, 77 K = {dmu_77_1bar*1000:.2f} meV/H (77 K cryogenic gain = +{(dmu_77_1bar-dmu_300_1bar)*1000:.2f} meV/H)")

    for lbl6, l5, mid6, l7f, l7r, k6 in x2mh_defs:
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
            def f(P): return dE + bm2_int_VdP_eV(P, Vb, Kb)[0] - bm2_int_VdP_eV(P, Va, Ka)[0] - joubert_dmu_H_eV(P, T)
            return brentq(f, 0.1, 100.0)
        p56_300 = cross_P(dE56, V5, p5["K0"], V6, k6, 300.0)
        p67_300 = cross_P(dE67f, V6, k6, V7f, p7f["K0"], 300.0)
        p56_1000 = cross_P(dE56, V5, p5["K0"], V6, k6, 1000.0)
        p67_1000 = cross_P(dE67f, V6, k6, V7f, p7f["K0"], 1000.0)
        if lbl6 == "Mg2IrH6":
            assert U_fcc < -0.20 and p56_300 > p67_300
        else:
            assert U_fcc > 0.17 and p56_300 < p67_300
        print(f"    {lbl6:8s}: U_eff^FCC={U_fcc:+.4f} eV/H | topotactic [P56,P67] @300K=[{p56_300:4.1f},{p67_300:4.1f}], @1000K=[{p56_1000:4.1f},{p67_1000:4.1f}] GPa | dG_out(77/300K)={dg_77:+.1f}/{dg_300:+.1f} meV/H")

    # Zero-excess-H2 solid-state route: 2 AlH3 + M -> Al2MH6 (Exact MatPES 50 GPa + PBE25 BM2)
    e_AlH3_50 = m50_id["agm086353834"]
    e_Al2MnH6_50 = m50_id["agm002374192"]
    dH_ss_Mn_50 = (9 * e_Al2MnH6_50["e_raw_pa"] - 8 * e_AlH3_50["e_raw_pa"] - el_m50["Mn"]["e_raw_pa"]) * 1000.0 / 9.0
    dV_ss_Mn_50 = (9 * e_Al2MnH6_50["v_pa"] - 8 * e_AlH3_50["v_pa"] - el_m50["Mn"]["v_pa"])
    assert dH_ss_Mn_50 < -300.0 and dV_ss_Mn_50 < -3.0
    print(f"    EXACT MatPES 50 GPa solid-state 2 AlH3(62) + Mn -> Al2MnH6: dH = {dH_ss_Mn_50:+.1f} meV/at, dV = {dV_ss_Mn_50:+.2f} A^3/f.u.")
    p_AlH3_r = ex_by_lbl["AlH3(167)"]
    for M, kM, mid6, k6 in [("Mn", 130.0, "agm002374192", 126.7), ("Re", 360.0, "agm002374193", ph_res["agm002374193"]["K_V_GPa"])]:
        c6 = cand_pbe[mid6]
        def dg_ss(P):
            return (9 * (c6["e_raw_pa"] + bm2_int_VdP_eV(P, c6["v_pa"], k6)[0])
                    - 8 * (p_AlH3_r["e_raw_pa"] + bm2_int_VdP_eV(P, p_AlH3_r["v_pa"], 50.0)[0])
                    - (el_p25[M]["e_raw_pa"] + bm2_int_VdP_eV(P, el_p25[M]["v_pa"], kM)[0])) / 9.0
        p_cr = brentq(dg_ss, 0.0, 50.0)
        print(f"    PBE25 solid-state 2 AlH3(R-3c) + {M} -> Al2{M}H6: exothermic > {p_cr:.2f} GPa, dH(25 GPa) = {dg_ss(25.0)*1000:+.1f} meV/at")

    # Explicit Named Example #2 (Mg2PtH6) & Named Example #3 (KInH3) window-closure verification
    def h50_al(mid50):
        e50 = m50_id[mid50]
        c = e50["comp"]
        nt = sum(c.values())
        dHf = e50["e_raw_pa"] - sum((v / nt) * el_m50[el]["e_raw_pa"] for el, v in c.items())
        return dHf + sum((v / nt) * (el_p25[el]["e_raw_pa"] + dH_el_m50[el]) for el, v in c.items()), e50["v_pa"]

    # Named Example #2: Mg2PtH6 vs 0 GPa raw facet (Mg4Pt3H6+MgH2+H2), Mg2PtH4(139) PBE25, and MatPES-50 Mg2PtH4(139)+H2
    h_pt4, v_pt4 = h50_al("agm006408195")
    c_pt6 = cand_pbe["agm002154264"]
    r_pt6 = stage0["agm002154264"]
    p_pt4_139 = ex_by_lbl["Mg2PtH4(139)"]
    pt6_fac_sols = [(e, w, get_clean_K0(e["mat_id"], e["formula"], e["comp"])) for e, w in r_pt6["fac_raw"] if list(e["comp"].keys()) != ["H"]]
    for k_pt, lbl_k in [(80.0, "Group-9/10 K0=80 GPa"), (round(ph_res["agm002154264"]["K_V_GPa"], 1), "Unfloored DFPT K_V=56.8 GPa")]:
        mins_pt = {}
        for T in (300.0, 1000.0):
            best = 1e9
            for P in np.linspace(0.5, 50.0, 100):
                gc = c_pt6["e_raw_pa"] + bm2_int_VdP_eV(P, c_pt6["v_pa"], k_pt)[0]
                g_h2 = E_H_RAW + joubert_dmu_H_eV(P, T)
                g_low = sum(w * (e["e_raw_pa"] + bm2_int_VdP_eV(P, e["v_pa"], k0)[0]) for e, w, k0 in pt6_fac_sols) + r_pt6["h2_frac"] * g_h2
                g_pt4_0 = (7.0 / 9.0) * (p_pt4_139["e_raw_pa"] + bm2_int_VdP_eV(P, p_pt4_139["v_pa"], 101.8)[0]) + (2.0 / 9.0) * g_h2
                g_pt4_50 = (7.0 / 9.0) * (h_pt4 - (50.0 - P) * v_pt4 / EV_A3_TO_GPA) + (2.0 / 9.0) * g_h2
                best = min(best, (gc - min(g_low, g_pt4_0, g_pt4_50)) * 1000.0)
            mins_pt[int(T)] = best
        if k_pt == 80.0:
            assert mins_pt[300] > 60.0 and mins_pt[1000] > 95.0
        else:
            assert mins_pt[1000] > 5.0
        print(f"    Named Example Mg2PtH6 ({lbl_k}): min dG = {mins_pt[300]:+.1f} (300 K) / {mins_pt[1000]:+.1f} meV/at (1000 K)")

    # Named Example #3: KInH3 vs KH(B1/B2)+K17In41+H2, KH(B1/B2)+In+H2, and KH5(Cmcm)+KH(B2)+In across 3 stiffness brackets!
    h_KH5, v_KH5 = h50_al("agm170057703")
    h_KH2, v_KH2 = h50_al("agm081087927")
    h_In50, v_In50 = h50_al(el_m50["In"]["mat_id"])
    e_KH_0 = [e for e in p25 if e["formula"] == "KH"][0]
    e_KIn_0 = [e for e in p25 if e["formula"] == "K17In41"][0]
    c_kinh3 = cand_pbe["agm002490653"]
    for k_kh5, k_b2, k_kin, btag in [(15.0, 18.0, 20.0, "soft_comp"), (18.0, 20.0, 25.0, "realistic"), (25.0, 25.0, 35.0, "stiff_comp")]:
        mins = {}
        for T in (300.0, 1000.0):
            best = 1e9
            for P in np.linspace(0.5, 50.0, 150):
                gc = c_kinh3["e_raw_pa"] + bm2_int_VdP_eV(P, c_kinh3["v_pa"], 30.0)[0]
                g_kh = min(e_KH_0["e_raw_pa"] + bm2_int_VdP_eV(P, e_KH_0["v_pa"], 15.6)[0],
                           bm2_back_from_50(P, h_KH2, v_KH2, k_b2))
                g_in = bm2_back_from_50(P, h_In50, v_In50, 41.0)
                g_kh5 = bm2_back_from_50(P, h_KH5, v_KH5, k_kh5)
                g_low = 0.2341463 * g_kh + 0.2829268 * (e_KIn_0["e_raw_pa"] + bm2_int_VdP_eV(P, e_KIn_0["v_pa"], k_kin)[0]) + 0.4829268 * (E_H_RAW + joubert_dmu_H_eV(P, T))
                g_hi = 0.6 * g_kh5 + 0.2 * g_kh + 0.2 * g_in
                g_el = 0.4 * g_kh + 0.2 * g_in + 0.4 * (E_H_RAW + joubert_dmu_H_eV(P, T))
                best = min(best, (gc - min(g_low, g_hi, g_el)) * 1000.0)
            mins[int(T)] = best
        assert mins[300] > 30.0 and mins[1000] > 95.0
        print(f"    Named Example KInH3 [{btag:10s}]: min dG = {mins[300]:+.1f} (300 K) / {mins[1000]:+.1f} meV/at (1000 K) -> WINDOW CLOSED")

    # Full multi-phase 0-50 GPa check for Al2ReH6 vs MatPES 50 GPa AlH3+AlRe+AlReH5
    h_AlH3, v_AlH3 = h50_al("agm086353834")
    h_AlRe, v_AlRe = h50_al("agm001418523")
    h_AlReH5, v_AlReH5 = h50_al("agm106208404")
    c_re6 = cand_pbe["agm002374193"]
    dg_re_20 = (c_re6["e_raw_pa"] + bm2_int_VdP_eV(20.0, c_re6["v_pa"], ph_res["agm002374193"]["K_V_GPa"])[0]
                - (0.444444 * bm2_back_from_50(20.0, h_AlH3, v_AlH3, 50.0)
                   + 0.088889 * bm2_back_from_50(20.0, h_AlRe, v_AlRe, 200.0)
                   + 0.466667 * bm2_back_from_50(20.0, h_AlReH5, v_AlReH5, 140.0))) * 1000.0
    assert dg_re_20 < -70.0
    print(f"    Rank #1 Al2ReH6 vs MatPES-50 [AlH3+AlRe+AlReH5] @ 20 GPa: dG = {dg_re_20:+.1f} meV/at (strongly stabilized!)")

    print("\n================================================================================")
    print(f"ALL ASSERTIONS PASSED (exit 0) in {time.time()-t0:.2f}s.")
    print("================================================================================")

if __name__ == "__main__":
    main()
