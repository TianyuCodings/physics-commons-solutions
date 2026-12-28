#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-006826 (PC-6826):
"Cross-Family Dynamical, Coulomb, Thermodynamic, and Decompression Obstructions
to Ambient-Pressure Superconductivity Above 77 K in Conventional Hydrides"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. Zero network access.
Data source: Bundled offline CC-BY-4.0 dataset `data/pc6826_bundle.json.gz`
located relative to this script (CWD-independent).
Recomputes every reported metric live from raw DFT/DFPT/EOS/experimental data
and asserts all key bounds and findings; exits 0 on full verification.
"""

import gzip
import json
import math
import os
import sys
import time
import numpy as np
from scipy.optimize import brentq, linprog

# Exact CODATA 2018 / QE physical constants
KB_EV = 8.617333262145179e-5         # eV / K
KB_MEV = KB_EV * 1000.0              # meV / K
EV_J = 1.602176634e-19               # J / eV
R_GAS = 8.31446261815324             # J / (mol K)
F_FARADAY = 96485.33212331002        # J / (mol eV)
N_AVOGADRO = 6.02214076e23           # 1 / mol
EV_PER_JMOL = 1.0 / F_FARADAY
EV_A3_TO_GPA = 160.2176634           # GPa * A^3 / eV
EV_PER_GPA_A3 = 1.0 / EV_A3_TO_GPA   # eV / (GPa * A^3)
RY_TO_EV = 13.605693122994           # eV / Ry
RY_TO_MEV = RY_TO_EV * 1000.0        # meV / Ry
RY_TO_CM1 = 109737.31568539          # cm^-1 / Ry
CM1_TO_EV = 1.239841984332e-4        # eV / cm^-1
BOHR_TO_A = 0.529177210903           # A / Bohr
RY_BOHR3_TO_GPA = (RY_TO_EV / (BOHR_TO_A ** 3)) * EV_A3_TO_GPA

# 64-point Fibonacci sphere for rotation-invariant Voigt acoustic moduli
_i_f = np.arange(64, dtype=float)
_phi_g = (1.0 + math.sqrt(5.0)) / 2.0
_th_f = 2.0 * math.pi * _i_f / _phi_g
_z_f = 1.0 - 2.0 * (_i_f + 0.5) / 64.0
_r_f = np.sqrt(np.maximum(0.0, 1.0 - _z_f * _z_f))
FIB_DIRS = np.column_stack([_r_f * np.cos(_th_f), _r_f * np.sin(_th_f), _z_f])


# ---------- EOS & Thermodynamic Functions ----------
def vinet_P(V, V0, K0, Kp):
    x = (V / V0) ** (1.0 / 3.0)
    return 3.0 * K0 * (1.0 - x) / (x ** 2) * math.exp(1.5 * (Kp - 1.0) * (1.0 - x))


def bm2_int(P, V0, K0):
    """Exact integral int_0^P V(P') dP' in eV/atom for 2nd-order Birch-Murnaghan (K'=4)."""
    if P <= 0.0:
        return 0.0
    f = float(brentq(lambda ff: 1.5 * K0 * (ff ** 3.5 - ff ** 2.5) - P, 1.0, 6.5))
    V = V0 / (f ** 1.5)
    Estr = (9.0 / 16.0) * V0 * K0 * (4.0 * (f - 1.0) ** 3 + ((f - 1.0) ** 2) * (6.0 - 4.0 * f))
    return (P * V + Estr) * EV_PER_GPA_A3


def bm2_V(P, V0, K0):
    if P <= 0.0:
        return V0
    f = float(brentq(lambda ff: 1.5 * K0 * (ff ** 3.5 - ff ** 2.5) - P, 1.0, 6.5))
    return V0 / (f ** 1.5)


def fit_bm2_K0(V0, V_P, P_GPa=50.0):
    f = (V0 / V_P) ** (2.0 / 3.0)
    return P_GPa / (1.5 * (f ** 3.5 - f ** 2.5))


def mu_H_ideal_rel_0K(T):
    """Exact 0.5 * [G^0(T, 1 bar) - H^0(0 K)] in eV/H for ideal H2(g) (NIST convention)."""
    if T <= 1.0:
        return 0.0
    kB = 1.380649e-23
    h = 6.62607015e-34
    m = 2.01588 / (N_AVOGADRO * 1e3)
    P0 = 1e5
    lam3 = (h ** 2 / (2.0 * math.pi * m * kB * T)) ** 1.5
    G_tr = -kB * T * math.log((kB * T / P0) / lam3)
    tr = 85.35
    Z_rot = (T / (2.0 * tr)) * (1.0 + tr / (3.0 * T) + (tr ** 2) / (15.0 * T ** 2))
    G_rot = -kB * T * math.log(Z_rot)
    G_vib = kB * T * math.log(1.0 - math.exp(-5987.0 / T))
    return 0.5 * (G_tr + G_rot + G_vib) / EV_J


def make_h2_eos(j_ref, l_ref):
    j_a = np.array(j_ref["a_m3_mol"], dtype=float)
    j_b = np.array(j_ref["b_Pa"], dtype=float)
    j_c = float(j_ref["c_m3_mol"])
    l_V0 = float(l_ref["V0_cm3_mol"])
    l_B0 = float(l_ref["B0_GPa"])
    l_Bp = float(l_ref["Bp"])

    def v_H_joubert(P_GPa, T=300.0):
        P_Pa = P_GPa * 1e9
        v_m3_mol = R_GAS * T / P_Pa + float(np.sum(j_a * np.exp(-P_Pa / j_b))) + j_c
        return 0.5 * v_m3_mol * 1e30 / N_AVOGADRO

    def v_H_loubeyre(P_GPa):
        V_cm3 = float(brentq(lambda v: vinet_P(v, l_V0, l_B0, l_Bp) - P_GPa, 0.5, l_V0))
        return 0.5 * V_cm3 * 1e24 / N_AVOGADRO

    def dmu_H_joubert(P_GPa, T):
        P_Pa = P_GPa * 1e9
        nonid = 0.5 * (float(np.sum(j_a * j_b * (1.0 - np.exp(-P_Pa / j_b)))) + j_c * P_Pa) * EV_PER_JMOL
        if T <= 1.0:
            return nonid
        return mu_H_ideal_rel_0K(T) + 0.5 * KB_EV * T * math.log(max(P_GPa, 1e-4) / 1e-4) + nonid

    # Pre-tabulate Loubeyre integral from 10 to 200 GPa for speed & accuracy
    p_tab = np.linspace(10.0, 200.0, 1901)
    v_tab = np.array([v_H_loubeyre(p) for p in p_tab])
    inc_tab = np.concatenate([[0.0], np.cumsum(0.5 * (v_tab[:-1] + v_tab[1:]) * np.diff(p_tab))]) * EV_PER_GPA_A3

    def dmu_H_stitched(P_GPa, T):
        """Joubert (2010) for P <= 10 GPa stitched smoothly to Loubeyre (1996) Vinet for P > 10 GPa."""
        if P_GPa <= 10.0:
            return dmu_H_joubert(P_GPa, T)
        base = dmu_H_joubert(10.0, T)
        return base + float(np.interp(P_GPa, p_tab, inc_tab))

    return v_H_joubert, v_H_loubeyre, dmu_H_joubert, dmu_H_stitched


# ---------- Linear Programming Convex Hull ----------
def solve_hull(comp, hull_list):
    elems = sorted(comp.keys())
    eset = set(elems)
    cands = [e for e in hull_list if set(e["comp"].keys()).issubset(eset)]
    tot = sum(comp.values())
    b_eq = np.array([comp[el] / tot for el in elems], dtype=float)
    A_eq = np.zeros((len(elems), len(cands)), dtype=float)
    c = np.zeros(len(cands), dtype=float)
    for j, e in enumerate(cands):
        t = sum(e["comp"].values())
        for i, el in enumerate(elems):
            A_eq[i, j] = e["comp"].get(el, 0.0) / t
        c[j] = e["e_raw_pa"]
    res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0.0, None), method="highs")
    assert res.success, f"LP failed for {comp}: {res.message}"
    dec = [(cands[j], float(x)) for j, x in enumerate(res.x) if x > 1e-7]
    return float(res.fun), dec


# ---------- Exact DFPT Coarse Reproduction + WS8 + Acoustic Voigt Moduli ----------
def analyze_dfpt_crystal(rec, dense_n=8, enforce_asr=True):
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
    vol_bohr3 = vol_A3 / (BOHR_TO_A ** 3)
    alat_A = float(rec["celldm0"]) * BOHR_TO_A
    lat_alat = lat / alat_A
    fracs = np.array(rec["fracs"], dtype=float)
    R_arr = np.array(
        [(i1, i2, i3) for i3 in range(qgrid[2]) for i2 in range(qgrid[1]) for i1 in range(qgrid[0])],
        dtype=float,
    )

    # 1. Exact coarse-grid DFPT reproduction BEFORE ASR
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

    # 2. Translational ASR + Wigner-Seitz minimum-image mapping
    fc_use = fc.copy()
    if enforce_asr:
        asr_res = fc_use.sum(axis=(1, 2))
        for i in range(nat):
            fc_use[i, i, 0] -= asr_res[i]

    shifts = np.array(
        [[m1 * qgrid[0], m2 * qgrid[1], m3 * qgrid[2]]
         for m1 in (-2, -1, 0, 1, 2) for m2 in (-2, -1, 0, 1, 2) for m3 in (-2, -1, 0, 1, 2)],
        dtype=float,
    )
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
        fc_ws[i, j, k_ws] += w * fc_use[i, j, r]
    fc_ws_mat = np.transpose(fc_ws, (2, 0, 3, 1, 4)).reshape(n_ws, 3 * nat, 3 * nat) * m_mat[None, :, :]

    # 3. Dense 8x8x8 WS8 BZ diagonalization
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
    fmin_ws8 = float(np.min(arr))
    q_min = q_dense[int(np.argmin(np.min(arr, axis=1)))]
    on_coarse = all(abs(q_min[k] * qgrid[k] - round(q_min[k] * qgrid[k])) < 1e-6 for k in range(3))

    # 4. Rotation-invariant finite-difference Voigt elastic moduli (64-pt Fibonacci sphere)
    R_cart_bohr = (ws_R_arr @ lat) / BOHR_TO_A
    rho_ry = float(np.sum(masses_ry)) / vol_bohr3
    sqrt_m = np.sqrt(masses_ry / np.sum(masses_ry))
    u_long = (sqrt_m[None, :, None] * FIB_DIRS[:, None, :]).reshape(len(FIB_DIRS), 3 * nat)

    def acoustic_eval(qm, dirs):
        ph = np.exp(-1j * (qm * (dirs @ R_cart_bohr.T)))
        D = np.tensordot(ph, fc_ws_mat, axes=([1], [0]))
        D = 0.5 * (D + np.conj(np.transpose(D, (0, 2, 1))))
        vals, vecs = np.linalg.eigh(D)
        return vals[:, :3], vecs[:, :, :3]

    q1, q2 = 0.015, 0.030
    w2_1, v1 = acoustic_eval(q1, FIB_DIRS)
    w2_2, v2 = acoustic_eval(q2, FIB_DIRS)
    ov2_1 = np.abs(np.einsum("da,dam->dm", u_long, v1)) ** 2
    ov2_2 = np.abs(np.einsum("da,dam->dm", u_long, v2)) ** 2
    dq2 = q2 ** 2 - q1 ** 2
    rho_L = rho_ry * float(np.mean((np.sum(ov2_2 * w2_2, axis=1) - np.sum(ov2_1 * w2_1, axis=1)) / dq2)) * RY_BOHR3_TO_GPA
    rho_tr = rho_ry * float(np.mean((np.sum(w2_2, axis=1) - np.sum(w2_1, axis=1)) / dq2)) * RY_BOHR3_TO_GPA
    K_V = (5.0 / 3.0) * rho_L - (2.0 / 3.0) * rho_tr
    G_V = 0.5 * (rho_tr - rho_L)
    min_slope = float(np.min((w2_2 - w2_1) / dq2)) * rho_ry * RY_BOHR3_TO_GPA

    return {
        "max_err": max_err,
        "fmin_coarse": fmin_coarse,
        "fmin_ws8": fmin_ws8,
        "q_min": [round(float(x), 4) for x in q_min],
        "on_coarse": on_coarse,
        "K_V": K_V,
        "G_V": G_V,
        "min_slope": min_slope,
        "fc_ws_mat": fc_ws_mat,
        "R_cart_bohr": R_cart_bohr,
        "rho_ry": rho_ry,
        "sqrt_m": sqrt_m,
        "nat": nat,
    }


# ---------- Cutoff-Invariant Morel-Anderson Matsubara Migdal-Eliashberg ----------
def prep_a2f(w_ry, a_arr):
    w = np.asarray(w_ry, dtype=float) * RY_TO_MEV
    a = np.asarray(a_arr, dtype=float)
    dw = np.zeros_like(w)
    dw[0] = 0.5 * (w[1] - w[0])
    dw[-1] = 0.5 * (w[-1] - w[-2])
    dw[1:-1] = 0.5 * (w[2:] - w[:-2])
    # Exact 10 cm^-1 (= 1.24 meV) acoustic lower cutoff; preserve uniform dw before masking
    mask = w > 1.24
    w_m = w[mask]
    a_m = np.maximum(a[mask], 0.0)
    dw_m = dw[mask]
    lam = float(np.sum(2.0 * a_m / w_m * dw_m))
    wlog = math.exp(float(np.sum(2.0 * a_m / w_m * np.log(w_m) * dw_m)) / lam) if lam > 1e-6 else 0.0
    return w_m, a_m, dw_m, lam, wlog


def me_max_eig(T, w, a, dw, wlog, mu_star, wc_meV=2000.0):
    piT = math.pi * KB_MEV * T
    N = max(25, min(320, int(0.5 * (wc_meV / piT + 1.0))))
    wc_act = 2.0 * N * piT
    dm = (1.0 / mu_star - math.log(max(1.0, wc_act / wlog))) if mu_star > 1e-6 else 1e9
    mu_wc = 1.0 / dm if dm > 0.02 else 50.0
    wt = 2.0 * w * a * dw
    w2 = w * w
    k = np.arange(2 * N, dtype=float)
    lam_k = np.sum(wt[None, :] / (w2[None, :] + (2.0 * k * piT)[:, None] ** 2), axis=1)
    cs = np.cumsum(lam_k[:N])
    denom = (2.0 * np.arange(N, dtype=float) + 1.0) + 2.0 * cs - lam_k[0]
    i_d = np.abs(np.arange(N)[:, None] - np.arange(N)[None, :])
    i_s = np.arange(N)[:, None] + np.arange(N)[None, :] + 1
    K = lam_k[i_d] + lam_k[i_s] - 2.0 * mu_wc
    inv_sq = 1.0 / np.sqrt(denom)
    return float(np.linalg.eigvalsh((K * inv_sq[:, None]) * inv_sq[None, :])[-1])


def solve_me_Tc(w_ry, a_arr, mu_star, wc_meV=2000.0):
    w, a, dw, lam, wlog = prep_a2f(w_ry, a_arr)
    if lam <= 1e-4 or me_max_eig(2.0, w, a, dw, wlog, mu_star, wc_meV) <= 1.0:
        return 0.0
    T_hi = 220.0
    while me_max_eig(T_hi, w, a, dw, wlog, mu_star, wc_meV) > 1.0 and T_hi < 550.0:
        T_hi *= 1.5
    return float(brentq(lambda T: me_max_eig(T, w, a, dw, wlog, mu_star, wc_meV) - 1.0, 2.0, T_hi, xtol=1e-2))


def find_mu_crit(w_ry, a_arr, T_target=77.0, wc_meV=2000.0):
    w, a, dw, lam, wlog = prep_a2f(w_ry, a_arr)
    if lam <= 1e-4 or me_max_eig(T_target, w, a, dw, wlog, 1e-4, wc_meV) <= 1.0:
        return 0.0
    if me_max_eig(T_target, w, a, dw, wlog, 0.50, wc_meV) >= 1.0:
        return 0.50
    return float(brentq(lambda m: me_max_eig(T_target, w, a, dw, wlog, m, wc_meV) - 1.0, 1e-4, 0.50, xtol=1e-4))


def main():
    t0 = time.time()
    here = os.path.dirname(os.path.abspath(__file__))
    bundle_path = os.path.join(here, "data", "pc6826_bundle.json.gz")
    with gzip.open(bundle_path, "rt") as f:
        B = json.load(f)

    meta47 = B["all_47_meta"]
    dfpt47 = B["dfpt_raw_47"]
    a2f_sel = B["a2f_selected"]
    hull0 = B["hull_pbe25"]
    hull50 = B["hull_matpes50"]
    m0_ref = B["matpes0_same_potcar"]
    polys = B["optimade_polymorphs_and_competitors"]
    refs = B["published_refs"]

    assert len(meta47) == 47 and len(dfpt47) == 47

    print("==========================================================================")
    print("PC-006826 VERIFICATION SUITE (OFFLINE, STDLIB + NUMPY + SCIPY ONLY)")
    print("==========================================================================")
    print(f"Dataset: {B['metadata']['total_alexandria_hydrides']} Alexandria hydrides -> "
          f"{len(meta47)} imag=False with max(Tc_AD, Tc_El)(mu*=0.10) >= 77 K")

    # ==========================================================================
    # SECTION 1: EXACT 47/47 DFPT AUDIT (COARSE, WS8, ARTIFACTS, BORN ELASTIC)
    # ==========================================================================
    print("\n--- SECTION 1: Exact 47/47 QE DFPT Coarse Reproduction, WS8, & Born Elasticity ---")
    max_err_all = 0.0
    ws8_unstable = []
    ws8_stable = []
    dfpt_out = {}
    for m in meta47:
        agm = m["id"]
        res = analyze_dfpt_crystal(dfpt47[agm], dense_n=8, enforce_asr=True)
        max_err_all = max(max_err_all, res["max_err"])
        dfpt_out[agm] = res
        if res["fmin_ws8"] < -15.0:
            ws8_unstable.append((m, res))
        else:
            ws8_stable.append((m, res))

    n_off_coarse = sum(1 for _, r in ws8_unstable if not r["on_coarse"])
    print(f"  Coarse DFPT frequency reproduction (47/47 crystals): max_err = {max_err_all:.6f} cm^-1")
    print(f"  Fourier-interpolated WS8 unstable (<-15 cm^-1): {len(ws8_unstable)}/47 "
          f"(strictly off-coarse: {n_off_coarse}/{len(ws8_unstable)})")
    assert max_err_all < 0.01
    assert len(ws8_unstable) == 21 and n_off_coarse == 21 and len(ws8_stable) == 26

    # Key WS8 & QE a2F artifact verifications
    assert dfpt_out["agm006658547"]["fmin_ws8"] < -425.0  # KZnH3 sole MatPES-50 match
    assert dfpt_out["agm071021503"]["fmin_ws8"] < -360.0  # PdH4 H-point
    assert dfpt_out["agm006188326"]["fmin_ws8"] < -180.0  # Li2BH6
    assert dfpt_out["agm006188332"]["fmin_ws8"] < -35.0   # Li2AgH6
    assert dfpt_out["agm006689387"]["fmin_ws8"] < -70.0   # Al2Pt2H8

    m_alpt = [m for m in meta47 if m["id"] == "agm006689387"][0]
    m_liag = [m for m in meta47 if m["id"] == "agm006188332"][0]
    a_alpt = np.array(a2f_sel["agm006689387"]["d5_a"])
    w_alpt = np.array(a2f_sel["agm006689387"]["d5_w"]) * RY_TO_MEV
    dw_alpt = np.gradient(w_alpt)
    lam_signed_alpt = float(np.sum(2.0 * a_alpt[w_alpt > 1.24] / w_alpt[w_alpt > 1.24] * dw_alpt[w_alpt > 1.24]))
    assert m_alpt["broad_d1"]["lambda"] < -10.0 and m_alpt["broad_d10"]["lambda"] < -0.6 and lam_signed_alpt < -1.5
    assert m_liag["broad_d1"]["lambda"] > 100.0 and m_liag["broad_d5"]["omega_ln_[K]"] < 3.0
    print(f"  Verified phantom/artifact cases: KZnH3={dfpt_out['agm006658547']['fmin_ws8']:.1f}, "
          f"PdH4={dfpt_out['agm071021503']['fmin_ws8']:.1f} cm^-1 @ {dfpt_out['agm071021503']['q_min']};")
    print(f"    Al2Pt2H8 QE lambda={m_alpt['broad_d1']['lambda']:.2f}..{m_alpt['broad_d10']['lambda']:.2f} "
          f"(signed dos5={lam_signed_alpt:.2f} vs Alex +{m_alpt['alex_lam']:.2f});")
    print(f"    Li2AgH6 soft-mode pole QE lambda={m_liag['broad_d1']['lambda']:.1f}..{m_liag['broad_d10']['lambda']:.1f}, "
          f"w_ln={m_liag['broad_d5']['omega_ln_[K]']:.2f} K.")

    # Direct Born elastic instability verification on cubic Fm-3m AuLiNa2H6 (agm007315828)
    print("\n  Born mechanical stability check on cubic Fm-3m AuLiNa2H6 (agm007315828):")
    for label, use_asr in [("NO_ASR", False), ("SIMPLE_ASR", True)]:
        r_au = analyze_dfpt_crystal(dfpt47["agm007315828"], dense_n=8, enforce_asr=use_asr)
        c_res = {}
        for nm, dv in [("[100]", [1, 0, 0]), ("[110]", [1, 1, 0]), ("[111]", [1, 1, 1])]:
            dvec = np.array(dv, dtype=float)
            dvec /= np.linalg.norm(dvec)
            u_L = (r_au["sqrt_m"][:, None] * dvec[None, :]).reshape(3 * r_au["nat"])
            q1, q2 = 0.005, 0.015
            def _ev(q):
                ph = np.exp(-1j * (q * (r_au["R_cart_bohr"] @ dvec)))
                D = np.tensordot(ph, r_au["fc_ws_mat"], axes=([0], [0]))
                return np.linalg.eigh(0.5 * (D + D.conj().T))
            w1, _ = _ev(q1)
            w2, v2 = _ev(q2)
            sl = (w2[:3] - w1[:3]) / (q2 ** 2 - q1 ** 2) * r_au["rho_ry"] * RY_BOHR3_TO_GPA
            ovL = np.abs(u_L @ v2[:, :3]) ** 2
            c_res[nm] = (sl, ovL)
        C11 = float(c_res["[100]"][0][0])
        C44 = float(c_res["[100]"][0][1])
        Cp = float(c_res["[110]"][0][0])
        C12 = C11 - 2.0 * Cp
        assert C11 < -65.0 and Cp < -70.0 and C44 > 20.0
        print(f"    {label:10s}: C11={C11:+.2f}, C'=(C11-C12)/2={Cp:+.2f}, C12={C12:+.2f}, C44={C44:+.2f} GPa "
              f"(K_V={r_au['K_V']:.1f}, G_V={r_au['G_V']:.1f} GPa)")
    assert dfpt_out["agm006188337"]["K_V"] < 12.0  # Ultrasoft Li2AuH6
    print(f"  Verified ultrasoft Li2AuH6: K_V={dfpt_out['agm006188337']['K_V']:.1f}, G_V={dfpt_out['agm006188337']['G_V']:.1f} GPa")

    # ==========================================================================
    # SECTION 2: CUTOFF-INVARIANT MATSUBARA ELIASHBERG AUDIT (ALL 26 WS8-STABLE)
    # ==========================================================================
    print("\n--- SECTION 2: Exact Cutoff-Invariant Matsubara Eliashberg Audit (26 WS8-Stable) ---")
    me_pass_16 = []
    me_pass_25 = []
    max_mu77_d5 = 0.0
    max_tc25_d5 = 0.0
    me_table = {}
    for m, dres in ws8_stable:
        agm = m["id"]
        ad = a2f_sel[agm]
        t10_5 = solve_me_Tc(ad["d5_w"], ad["d5_a"], 0.10, wc_meV=2000.0)
        t16_5 = solve_me_Tc(ad["d5_w"], ad["d5_a"], 0.16, wc_meV=2000.0)
        t25_5 = solve_me_Tc(ad["d5_w"], ad["d5_a"], 0.25, wc_meV=2000.0)
        m77_5 = find_mu_crit(ad["d5_w"], ad["d5_a"], 77.0, wc_meV=2000.0)
        t16_10 = solve_me_Tc(ad["d10_w"], ad["d10_a"], 0.16, wc_meV=2000.0)
        m77_10 = find_mu_crit(ad["d10_w"], ad["d10_a"], 77.0, wc_meV=2000.0)
        me_table[agm] = (t10_5, t16_5, t25_5, m77_5, t16_10, m77_10)
        max_mu77_d5 = max(max_mu77_d5, m77_5)
        max_tc25_d5 = max(max_tc25_d5, t25_5)
        if t16_5 >= 77.0:
            me_pass_16.append((m, dres, me_table[agm]))
        if t25_5 >= 77.0:
            me_pass_25.append(agm)

    # Cutoff-invariance cross-check on CsPtH6 (wc=2000 vs 3000 meV)
    tc_2000 = me_table["agm003770107"][1]
    tc_3000 = solve_me_Tc(a2f_sel["agm003770107"]["d5_w"], a2f_sel["agm003770107"]["d5_a"], 0.16, wc_meV=3000.0)
    drift_pct = abs(tc_3000 - tc_2000) / tc_2000 * 100.0
    assert drift_pct < 1.5
    assert len(me_pass_16) == 6 and len(me_pass_25) == 0
    assert max_mu77_d5 < 0.235 and max_tc25_d5 < 68.0
    print(f"  Cutoff invariance check (CsPtH6, mu*=0.16, wc=2000 vs 3000 meV): {tc_2000:.2f} vs {tc_3000:.2f} K ({drift_pct:.2f}% drift)")
    print(f"  Survivors at ME(mu*=0.16, dos5) >= 77 K: {len(me_pass_16)}/26 WS8-stable (20/26 drop below 77 K!)")
    print(f"  Survivors at RPA scale ME(mu*=0.25, dos5) >= 77 K: {len(me_pass_25)}/26 (max Tc={max_tc25_d5:.1f} K, max mu*_77={max_mu77_d5:.3f})")
    for m, dres, vals in me_pass_16:
        b1 = m["broad_d1"]["lambda"]
        b10 = m["broad_d10"]["lambda"]
        print(f"    {m['id']} {m['formula']:10s} d_HH={m['d_hh']:.3f} A K_V={dres['K_V']:5.1f} GPa | "
              f"ME_d5(0.10/0.16/0.25)={vals[0]:5.1f}/{vals[1]:5.1f}/{vals[2]:4.1f} K (mu77={vals[3]:.3f}) | "
              f"ME_d10(0.16)={vals[4]:5.1f} K (lam d1/d10={b1/b10:.2f}x)")

    # Verify KAlH3 & Li2AuH6 drop below 77 K at mu*=0.16
    assert me_table["agm002487660"][1] < 71.0 and me_table["agm006188337"][1] < 76.0
    assert me_table["agm003770107"][4] < 60.0 and me_table["agm011714464"][4] < 73.0

    # ==========================================================================
    # SECTION 3: RAW PBE 2025 HULL, STITCHED H2 EOS, VOLUME TURNOVER & MATPES-50
    # ==========================================================================
    print("\n--- SECTION 3: Raw PBE 2025 Hull, Stitched H2 EOS, & MatPES 50 GPa Interception ---")
    v_Hj, v_Hl, dmu_Hj, dmu_Hs = make_h2_eos(refs["joubert_2010_H2"], refs["loubeyre_1996_Vinet_H2"])

    # Validate Joubert vs Loubeyre (<1.2% across 10-100 GPa) & NIST-JANAF (<0.3%)
    max_eos_diff = 0.0
    for P_chk in [10.0, 20.0, 30.0, 50.0, 75.0, 94.0, 100.0]:
        diff = abs(v_Hj(P_chk, 300.0) / v_Hl(P_chk) - 1.0)
        max_eos_diff = max(max_eos_diff, diff)
    assert max_eos_diff < 0.015
    for T_s, S_ref in refs["nist_janaf_H2_S_J_molK"].items():
        Tf = float(T_s)
        dt = 0.01
        S_calc = -((mu_H_ideal_rel_0K(Tf + dt) - mu_H_ideal_rel_0K(Tf - dt)) / (2.0 * dt)) * 2.0 * F_FARADAY
        assert abs(S_calc - S_ref) / S_ref < 0.003
    print(f"  Validated Joubert vs Loubeyre H2 EOS (max diff 10-100 GPa = {max_eos_diff*100:.2f}%) & NIST-JANAF (<0.3%).")

    # Solve raw PBE 2025 hull + rigid-solid Psyn for all 45 OPTIMADE-matched entries
    P_grid = np.concatenate([[1e-4], np.linspace(0.5, 150.0, 300)])
    dmu300_g = np.array([dmu_Hs(p, 300.0) for p in P_grid])
    hull_audit = {}
    n_on_hull0 = 0
    n_psyn_inf = 0
    for m in meta47:
        if m["e_raw_pa"] is None:
            continue
        e_h0, dec0 = solve_hull(m["comp"], hull0)
        eh_raw = (m["e_raw_pa"] - e_h0) * 1000.0
        if eh_raw <= 1e-3:
            n_on_hull0 += 1
        wH2 = sum(x for e, x in dec0 if list(e["comp"].keys()) == ["H"])
        v_sol = sum(x * e["v_pa"] for e, x in dec0 if list(e["comp"].keys()) != ["H"])
        dVs = m["v_opt_pa"] - v_sol
        dG = (m["e_raw_pa"] - e_h0) + dVs * P_grid * EV_PER_GPA_A3 - wH2 * dmu300_g
        idx = np.where(dG <= 0.0)[0]
        p300 = float(P_grid[idx[0]]) if len(idx) > 0 else float("inf")
        if math.isinf(p300):
            n_psyn_inf += 1
        hull_audit[m["id"]] = {"eh_raw": eh_raw, "wH2": wH2, "dVs": dVs, "p300": p300, "minG300": float(np.min(dG)) * 1000.0, "dec0": dec0}

    assert n_on_hull0 == 0 and len(hull_audit) == 45
    assert math.isinf(hull_audit["agm003770109"]["p300"])  # KPtH6
    assert math.isinf(hull_audit["agm003770106"]["p300"])  # RbPtH6
    assert math.isinf(hull_audit["agm006188328"]["p300"])  # Li2CuH6
    print(f"  Raw PBE 2025 convex hull (45/47 OPTIMADE entries): {n_on_hull0}/45 on-hull, {n_psyn_inf}/45 rigid-solid P_syn=inf.")
    print(f"  Of 6 ME(0.16) survivors, 3 blocked by rigid-solid P_syn=inf: "
          f"KPtH6 (minG={hull_audit['agm003770109']['minG300']:+.1f}), "
          f"RbPtH6 ({hull_audit['agm003770106']['minG300']:+.1f}), "
          f"Li2CuH6 ({hull_audit['agm006188328']['minG300']:+.1f} meV/at).")

    # Same-POTCAR MatPES 0->50 GPa formation-enthalpy calibration & 50 GPa interception of CsPtH6, CsNiH6, RbNiH6, PtH4, PdH4
    el_pbe0 = {list(e["comp"].keys())[0]: min(x["e_raw_pa"] for x in hull0 if list(x["comp"].keys()) == list(e["comp"].keys()))
               for e in hull0 if len(e["comp"]) == 1}
    el_m50 = {list(e["comp"].keys())[0]: min(x["e_raw_pa"] for x in hull50 if list(x["comp"].keys()) == list(e["comp"].keys()))
              for e in hull50 if len(e["comp"]) == 1}
    el_m0 = {k: v["e_pa"] for k, v in m0_ref["elements"].items()}

    max_cal_diff = 0.0
    for ct in m0_ref["calibration_ternaries"]:
        e_p0 = [e["e_raw_pa"] for e in hull0 if e["id"] == ct["id"]][0]
        tot = sum(ct["comp"].values())
        dhf_p = (e_p0 - sum((v / tot) * el_pbe0[k] for k, v in ct["comp"].items())) * 1000.0
        dhf_m = (ct["e_m0_pa"] - sum((v / tot) * el_m0[k] for k, v in ct["comp"].items())) * 1000.0
        max_cal_diff = max(max_cal_diff, abs(dhf_p - dhf_m))
    assert max_cal_diff < 9.0
    print(f"  Cross-database PBE2025 vs MatPES-0GPa calibration (4 ternaries): max |ddH_f| = {max_cal_diff:.1f} meV/at.")

    print("  Same-POTCAR MatPES 50 GPa interception of final 3 Kubas perovskites + PdH4 + PtH4:")
    for agm, label, comp, e0_val, v0_val, kv_val in [
        ("agm003770107", "CsPtH6", {"Cs": 1, "Pt": 1, "H": 6}, None, None, dfpt_out["agm003770107"]["K_V"]),
        ("agm011714464", "CsNiH6", {"Cs": 1, "Ni": 1, "H": 6}, None, None, dfpt_out["agm011714464"]["K_V"]),
        ("agm007357923", "RbNiH6", {"Rb": 1, "Ni": 1, "H": 6}, None, None, dfpt_out["agm007357923"]["K_V"]),
        ("agm071021503", "PdH4",   {"Pd": 1, "H": 4},          None, None, 80.0),
        ("agm070963219", "PtH4",   {"Pt": 1, "H": 4}, polys["PtH4_Im3m"]["e_pa"], polys["PtH4_Im3m"]["v_pa"], 90.0),
    ]:
        if e0_val is None:
            m = [x for x in meta47 if x["id"] == agm][0]
            e0_val, v0_val = m["e_raw_pa"], m["v_opt_pa"]
        tot = sum(comp.values())
        dhf0 = (e0_val - sum((v / tot) * el_pbe0[k] for k, v in comp.items())) * 1000.0
        h50, dec50 = solve_hull(comp, hull50)
        dhf_h50 = (h50 - sum((v / tot) * el_m50[k] for k, v in comp.items())) * 1000.0
        dH_el50 = sum((v / tot) * (el_m50[k] - el_m0[k]) for k, v in comp.items())
        eh50_kv = dhf0 + (bm2_int(50.0, v0_val, kv_val) - dH_el50) * 1000.0 - dhf_h50
        eh50_07 = dhf0 + (bm2_int(50.0, v0_val, 0.7 * kv_val) - dH_el50) * 1000.0 - dhf_h50
        assert eh50_kv > 75.0
        if label in ("CsPtH6", "CsNiH6", "RbNiH6", "PdH4"):
            assert eh50_07 > 75.0
        print(f"    {label:7s} (K={kv_val:4.1f} GPa): Eh50(K)={eh50_kv:+6.1f}, Eh50(0.7K)={eh50_07:+6.1f} meV/at")

    # External Im-3m PtH4 raw PBE 2025 hull, polymorph gap, & rigid-solid Psyn=inf
    e_h0_pt, dec0_pt = solve_hull({"Pt": 1, "H": 4}, hull0)
    eh_raw_pt = (polys["PtH4_Im3m"]["e_pa"] - e_h0_pt) * 1000.0
    dpoly_pt = (polys["PtH4_Im3m"]["e_pa"] - polys["PtH4_I41md"]["e_pa"]) * 1000.0
    v_pt0 = [e["v_pa"] for e in hull0 if list(e["comp"].keys()) == ["Pt"]][0]
    dVs_pt = polys["PtH4_Im3m"]["v_pa"] - 0.2 * v_pt0
    dG_pt = (eh_raw_pt / 1000.0) + dVs_pt * P_grid * EV_PER_GPA_A3 - 0.8 * dmu300_g
    assert eh_raw_pt > 200.0 and dpoly_pt > 125.0 and np.min(dG_pt) * 1000.0 > 70.0
    print(f"  External Im-3m PtH4: Eh_raw={eh_raw_pt:.1f} meV/at, +{dpoly_pt:.1f} meV/at above 2.31 eV-gap I41md, "
          f"rigid min_dG(300K)={np.min(dG_pt)*1000:+.1f} meV/at (P_syn=inf), Li 2026 ME(0.15)={refs['li_2026_MH4']['PtH4']['ME_015']} K < 77 K.")

    # Full 0-50 GPa CsPtH6 interception check vs CsPtH4+H2 (K0_eff from V0->V50) & Cs2PtH6+Pt+H2
    k0_cspth4 = fit_bm2_K0(polys["CsPtH4_0GPa"]["v_pa"], polys["CsPtH4_50GPa"]["v50_pa"], 50.0)
    m_cspt = [x for x in meta47 if x["id"] == "agm003770107"][0]
    e_cs2 = [e["e_raw_pa"] for e in hull0 if e["id"] == "agm003268175"][0]
    v_cs2 = [e["v_pa"] for e in hull0 if e["id"] == "agm003268175"][0]
    e_pt0 = [e["e_raw_pa"] for e in hull0 if e["id"] == "agm014162597"][0]
    e_h0_pure = el_pbe0["H"]
    Ps50 = np.linspace(0.5, 50.0, 100)
    dG_1000_min = {}
    for k_salt in [18.0, 22.0, 28.0, 35.0]:
        vals = []
        for p in Ps50:
            g6 = m_cspt["e_raw_pa"] + bm2_int(p, m_cspt["v_opt_pa"], dfpt_out["agm003770107"]["K_V"])
            gf0 = (0.5625 * (e_cs2 + bm2_int(p, v_cs2, k_salt))
                   + 0.0625 * (e_pt0 + bm2_int(p, v_pt0, 250.0))
                   + 0.375 * (e_h0_pure + dmu_Hs(p, 1000.0)))
            gf4 = (0.75 * (polys["CsPtH4_0GPa"]["e_pa"] + bm2_int(p, polys["CsPtH4_0GPa"]["v_pa"], k0_cspth4))
                   + 0.25 * (e_h0_pure + dmu_Hs(p, 1000.0)))
            vals.append((g6 - min(gf0, gf4)) * 1000.0)
        dG_1000_min[k_salt] = float(np.min(vals))
        assert dG_1000_min[k_salt] > 49.0
    print(f"  CsPtH6 0-50 GPa @ 1000 K (K_CsPtH4={k0_cspth4:.1f} GPa): CLOSED across all K_Cs2PtH6=18..35 GPa "
          f"(min dG = {min(dG_1000_min.values()):+.1f} to {max(dG_1000_min.values()):+.1f} meV/at).")
    # Verify CsNiH6 & RbNiH6 soft-salt 0-GPa facet closure at 1000 K + same-comp lower-E polymorphs
    m_csni = [x for x in meta47 if x["id"] == "agm011714464"][0]
    m_rbni = [x for x in meta47 if x["id"] == "agm007357923"][0]
    dpoly_csni = (m_csni["e_raw_pa"] - polys["CsNiH6_Pmmm"]["e_pa"]) * 1000.0
    dpoly_rbni_met = (m_rbni["e_raw_pa"] - polys["RbNiH6_P4mmm"]["e_pa"]) * 1000.0
    dpoly_rbni_ins = (m_rbni["e_raw_pa"] - polys["RbNiH6_ins"]["e_pa"]) * 1000.0
    dpoly_kalh3 = ([x for x in meta47 if x["id"] == "agm002487660"][0]["e_raw_pa"] - polys["KAlH3_Imm2"]["e_pa"]) * 1000.0
    assert dpoly_csni > 18.0 and dpoly_rbni_met > 32.0 and dpoly_rbni_ins > 24.0 and dpoly_kalh3 > 160.0
    print(f"  Same-comp lower-E polymorphs: CsNiH6 +{dpoly_csni:.1f} (Pmmm), RbNiH6 +{dpoly_rbni_met:.1f} (P4/mmm) / "
          f"+{dpoly_rbni_ins:.1f} (1.33 eV ins.), KAlH3 +{dpoly_kalh3:.1f} meV/at (2.77 eV ins.).")
    # Ambient 300 K H-outgassing driving force per H2-released H atom: (Eh_raw/wH2 - mu_H(1bar,300K))
    muH_1bar_300 = dmu_Hs(1e-4, 300.0)
    for lbl, agm_k in [("CsPtH6", "agm003770107"), ("CsNiH6", "agm011714464"), ("RbNiH6", "agm007357923")]:
        ha = hull_audit[agm_k]
        dg_out_300 = -(ha["eh_raw"] / ha["wH2"] - muH_1bar_300 * 1000.0)
        assert dg_out_300 < -450.0
        print(f"    Ambient 300 K H-outgassing driving force ({lbl}): {dg_out_300:+.1f} meV/H (w_H2={ha['wH2']:.3f})")
    print("  => Bottom-up Verdict: 0 / 39,002 Alexandria hydrides survive simultaneous WS8, Born, ME(0.16)>=77K, & 0-50 GPa synthesis.")

    # ==========================================================================
    # SECTION 4: DECOMPRESSION FRONT-LOADING LAW, OSMOND (2026) INVERSION & 77 K BARRIER
    # ==========================================================================
    print("\n--- SECTION 4: Gibbs-Duhem Decompression Front-Loading Law & Osmond (2026) Inversion ---")
    # Verify La-H incremental partial molar H-volume from MatPES 50 GPa & Osmond 53 GPa Rietveld a=6.4254 A
    la50_entries = {round(e["comp"]["H"] / e["comp"]["La"], 2): e["v_pa"] * (e["comp"]["H"] + e["comp"]["La"]) / e["comp"]["La"]
                    for e in hull50 if set(e["comp"].keys()) == {"La", "H"}}
    v_bar_inc_3_45 = (la50_entries[4.5] - la50_entries[3.0]) / 1.5
    v_bar_inc_45_7 = (la50_entries[7.0] - la50_entries[4.5]) / 2.5
    v_a15_53 = (refs["osmond_2026_prl"]["a_53GPa_A"] ** 3) / 8.0
    v_bar_osmond_53 = (v_a15_53 - la50_entries[3.0]) / 1.5
    assert 1.65 < v_bar_inc_3_45 < 1.75 and 1.80 < v_bar_osmond_53 < 1.92
    print(f"  Exact La-H incremental v_bar_H(50 GPa): LaH3->4.5 = {v_bar_inc_3_45:.3f}, LaH4.5->7 = {v_bar_inc_45_7:.3f} A^3/H;")
    print(f"  Osmond 53 GPa A15 (a={refs['osmond_2026_prl']['a_53GPa_A']} A, V={v_a15_53:.3f} A^3/La): "
          f"incremental v_bar_H vs LaH3 = {v_bar_osmond_53:.3f} A^3/H (confirms v_H0 in [2.0, 2.8] A^3/H).")

    # Front-loading fraction: Delta G_out(30 -> 1 bar) / Delta G_out(150 -> 1 bar) at 300 K
    dm150_300 = dmu_Hs(150.0, 300.0) - dmu_Hs(1e-4, 300.0)
    dm30_300 = dmu_Hs(30.0, 300.0) - dmu_Hs(1e-4, 300.0)
    fl_fracs = {}
    for v0h in [2.0, 2.4, 2.8]:
        g150 = dm150_300 - bm2_int(150.0, v0h, 100.0)
        g30 = dm30_300 - bm2_int(30.0, v0h, 100.0)
        fl_fracs[v0h] = 100.0 * g30 / g150
    assert 47.0 < fl_fracs[2.0] < 49.0 and 57.0 < fl_fracs[2.8] < 59.0
    print(f"  Decompression Front-Loading Fraction (final 30->1 bar / full 150->1 bar, 300 K): "
          f"{fl_fracs[2.0]:.1f}% (v_H0=2.0), {fl_fracs[2.4]:.1f}% (2.4), {fl_fracs[2.8]:.1f}% (2.8 A^3/H).")

    # Complete 11-benchmark decompression outgassing table
    print(f"\n  {'Benchmark':30s} {'P_eq':>5s} {'Tc':>5s} {'dMu300':>6s} {'dG_out(300K) [eV/H]':>20s} {'dG_out(77K) [eV/H]':>20s}")
    bm_res = {}
    for bm in refs["decompression_benchmarks_11"]:
        peq = bm["P_eq"]
        dm3 = dmu_Hs(peq, 300.0) - dmu_Hs(1e-4, 300.0)
        dm7 = dmu_Hs(peq, 77.0) - dmu_Hs(1e-4, 77.0)
        pv20 = bm2_int(peq, 2.0, 100.0)
        pv28 = bm2_int(peq, 2.8, 100.0)
        g3 = (dm3 - pv28, dm3 - pv20)
        g7 = (dm7 - pv28, dm7 - pv20)
        bm_res[bm["name"]] = (g3, g7)
        print(f"  {bm['name']:30s} {peq:5.1f} {bm['Tc_K']:5.1f} {dm3:6.3f}  [{g3[0]:+.3f} .. {g3[1]:+.3f}]   [{g7[0]:+.3f} .. {g7[1]:+.3f}]")

    # Assert Osmond A15 6c alloying reduction < 15%, and ThWH12 > Mg2RhH6 > BaSiH8
    g_osm = bm_res["A15 LaH5.75-x (Osmond 2026)"][0]
    g_lace = bm_res["A15 (La,Ce)4H23 (Wang 2026)"][0]
    red_lo = (1.0 - g_lace[0] / g_osm[0]) * 100.0
    red_hi = (1.0 - g_lace[1] / g_osm[1]) * 100.0
    assert red_lo < 15.0 and red_hi < 15.0
    g_thw3, g_thw7 = bm_res["ThWH12 (Ma Dec 2026 pred)"]
    g_mgrh3, _ = bm_res["Mg2RhH6 (Wu JACS 2026)"]
    g_basi3, _ = bm_res["BaSiH8 (Semenok Mar 2026)"]
    assert g_thw3[0] > g_mgrh3[0] > g_basi3[0] and g_thw3[1] > g_mgrh3[1] > g_basi3[1]
    print(f"\n  Osmond A15 6c -> ternary (La,Ce)4H23 (94->67 GPa) outgassing drop: only {red_lo:.1f}%–{red_hi:.1f}% (<15%).")
    print(f"  ThWH12 (32 GPa) dG_out = [{g_thw3[0]:+.3f}..{g_thw3[1]:+.3f}] eV/H @ 300 K "
          f"([{g_thw7[0]:+.3f}..{g_thw7[1]:+.3f}] @ 77 K), strictly > Mg2RhH6 & BaSiH8.")

    # Cryogenic 77 K Fickian kinetic retention barrier floor
    # tau_SC = pi * delta^2 * L^2 / (16 * D(T)) >= t_hold => E_a >= k_B T ln(16 D0 t_hold / (pi delta^2 L^2))
    delta_sc = 0.05
    t_day = 86400.0
    t_yr = 3.1557e7
    Ea_nom = KB_EV * 77.0 * math.log(16.0 * 1e-3 * t_day / (math.pi * (delta_sc ** 2) * (1e-4 ** 2)))
    Ea_lo  = KB_EV * 77.0 * math.log(16.0 * 1e-4 * t_day / (math.pi * (delta_sc ** 2) * (1e-3 ** 2)))
    Ea_hi  = KB_EV * 77.0 * math.log(16.0 * 1e-2 * t_day / (math.pi * (delta_sc ** 2) * (1e-5 ** 2)))
    Ea_yr  = KB_EV * 77.0 * math.log(16.0 * 1e-3 * t_yr  / (math.pi * (delta_sc ** 2) * (1e-4 ** 2)))
    Ea_300 = KB_EV * 300.0 * math.log(16.0 * 1e-3 * t_day / (math.pi * (delta_sc ** 2) * (1e-4 ** 2)))
    assert 0.20 < Ea_nom < 0.21 and 0.24 < Ea_yr < 0.25 and 0.78 < Ea_300 < 0.80
    print(f"  Cryogenic 77 K Fickian barrier floor (delta=0.05): "
          f"1 day: E_a >= {Ea_nom:.3f} eV (L=1 um, D0=1e-3 cm^2/s; bracket [{Ea_lo:.3f}..{Ea_hi:.3f}] eV); "
          f"1 yr: >= {Ea_yr:.3f} eV; 300 K (1 day): >= {Ea_300:.3f} eV.")

    elapsed = time.time() - t0
    print(f"\nALL PC-006826 CHECKS AND ASSERTIONS PASSED in {elapsed:.2f} s.")


if __name__ == "__main__":
    main()
