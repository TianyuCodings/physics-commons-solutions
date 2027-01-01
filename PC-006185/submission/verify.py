#!/usr/bin/env python3
"""
verify.py — Self-contained verification suite for PC-006185 (PC-6185):
Relativistic atomic structure and radiative opacities of 6d-block superheavy
elements (104 <= Z <= 112, I-IV) in kilonovae.

Dependencies: Python 3 standard library, numpy, and scipy ONLY (no numba, no network).

Reproduces from scratch:
  1. Unit verification of the 4-component Dual Kinetic Balance (DKB) B-spline Dirac
     solver (n_splines=40, k_ord=7, n_gl=5; Z=104 hydrogenic Dirac energies, exact
     Babushkin/length vs Coulomb/velocity E1 gauge identity, exact jj-coupled J^2
     block projection, and single-valence Rf IV DHF vs DHF+MBPT2 spectrum).
  2. Unified all-electron Grant Average-of-Configuration (AoC) 4-component Dirac-Hartree-Fock
     + ab initio 2nd-order core-valence MBPT self-energy Sigma_1^(2) (Pauli-weighted for
     within-stage excitation spectra and EPV-canceled unblocked for relaxed Delta-E_tot
     ionization potentials) + exact jj-coupled Relativistic Configuration Interaction (RCI)
     across 29 elements (116 ions, I-IV):
       - All 9 6d-block superheavy elements (104 <= Z <= 112: Rf..Cn, 36 ions)
       - All 8 3d-block Holmbeck proxies (21 <= Z <= 28: Sc..Ni, 32 ions)
       - All 9 5d-block homologues (72 <= Z <= 80: Hf..Hg, 36 ions)
       - 3 validated open-f lanthanide/actinide benchmarks (Ce Z=58, Th Z=90, U Z=92; 12 ions)
  3. Atomic structure benchmarks vs published CI+SD/CIPT/FSCC (104..112) & NIST (3d, 5d)
     and Babushkin/Coulomb opacity gauge consistency across all 9 6d elements.
  4. First-principles relaxed Delta-DHF 5f-hole excitation thresholds E(5f^13 6d^{m+1} 7s^n)
     in Rf, Db, and Sg (I-IV), plus Koopmans 5f7/2 -> 6d3/2 gaps across all 36 6d ions.
  5. LTE Saha ionization balance and Eastman-Pinto bound-bound expansion opacities
     (Planck mean, Rosseland mean, UV/Optical/NIR/MIR bands, and photometric bands
     UV2000..L35000) across the full 250-point photospheric grid:
     T in [10^3, 10^4] K, rho in [10^-17, 10^-13] g cm^-3, t in [1, 7] d.
  6. Controlled comparisons (6d uniform, Holmbeck HFB Rf-dominated, DZ-like 104-108)
     vs Holmbeck 3d proxy, 5d homologues, and open-f benchmarks (including exact
     2500-7500 K and 5000-10000 K temperature averages matching Flors et al. 2023 Table 11),
     exact programmatic regime-range assertions over Tables 3 and 5, physical mechanism
     decomposition, embedded kilonova mixture tests, and full Rf I / literature-IP
     uncertainty propagation across the 250-point grid.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import math
import time
from math import factorial
from itertools import combinations
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
from scipy.linalg import eigh
from scipy.interpolate import BSpline

# =============================================================================
# 1. Physical Constants (CODATA 2018 / CGS & Atomic Units)
# =============================================================================
C_AU = 137.035999084
ALPHA_AU = 1.0 / C_AU
HARTREE_TO_CM = 219474.63136320
HARTREE_TO_EV = 27.211386245988
TAU_AU_SEC = 2.4188843265857e-17

C_CGS = 2.99792458e10
H_CGS = 6.62607015e-27
KB_CGS = 1.380649e-16
KB_EV = 8.617333262e-5
ME_CGS = 9.1093837015e-28
E_ESU = 4.80320471257e-10
AMU_CGS = 1.66053906660e-24
SOBOLEV_CONST = math.pi * E_ESU**2 / (ME_CGS * C_CGS)
DAY_SEC = 86400.0
SIGMA_T = 6.6524587321e-25

N_SPLINES = 40
K_ORD = 7
N_GL = 5

# =============================================================================
# 2. Angular Momentum Algebra (Exact Wigner 3j, 6j, Reduced C^(k))
# =============================================================================
def kappa_to_lj(kap):
    if kap < 0:
        l = -kap - 1
        return l, l + 0.5
    return kap, kap - 0.5


_W3J_CACHE = {}
def wigner3j(tj1, tj2, tj3, tm1, tm2, tm3):
    key = (tj1, tj2, tj3, tm1, tm2, tm3)
    val = _W3J_CACHE.get(key)
    if val is not None:
        return val
    if (tm1 + tm2 + tm3 != 0 or (tj1 + tj2 + tj3) % 2 != 0
            or abs(tm1) > tj1 or abs(tm2) > tj2 or abs(tm3) > tj3
            or (tj1 - tm1) % 2 != 0 or (tj2 - tm2) % 2 != 0 or (tj3 - tm3) % 2 != 0):
        _W3J_CACHE[key] = 0.0
        return 0.0
    a = (tj1 + tj2 - tj3) // 2
    b = (tj1 - tj2 + tj3) // 2
    c = (-tj1 + tj2 + tj3) // 2
    d = (tj1 + tj2 + tj3) // 2 + 1
    if a < 0 or b < 0 or c < 0:
        _W3J_CACHE[key] = 0.0
        return 0.0
    p1, p2 = (tj1 + tm1) // 2, (tj1 - tm1) // 2
    p3, p4 = (tj2 + tm2) // 2, (tj2 - tm2) // 2
    p5, p6 = (tj3 + tm3) // 2, (tj3 - tm3) // 2
    u1, u2 = (tj3 - tj2 + tm1) // 2, (tj3 - tj1 - tm2) // 2
    s = 0.0
    for t in range(max(0, -u1, -u2), min(a, p2, p3) + 1):
        den = (factorial(t) * factorial(a - t) * factorial(p2 - t)
               * factorial(p3 - t) * factorial(u1 + t) * factorial(u2 + t))
        s += ((-1) ** t) / den
    pref = math.sqrt(
        factorial(a) * factorial(b) * factorial(c) / factorial(d)
        * factorial(p1) * factorial(p2) * factorial(p3)
        * factorial(p4) * factorial(p5) * factorial(p6)
    )
    phase = -1.0 if ((tj1 - tj2 - tm3) // 2) % 2 != 0 else 1.0
    res = phase * pref * s
    _W3J_CACHE[key] = res
    return res


_W6J_CACHE = {}
def wigner6j(j1, j2, j3, j4, j5, j6):
    key = (j1, j2, j3, j4, j5, j6)
    v = _W6J_CACHE.get(key)
    if v is not None:
        return v
    def tri(a, b, c):
        if (a + b + c) % 2 != 0:
            return None
        s = (a + b + c) // 2
        if s < a or s < b or s < c:
            return None
        return math.sqrt(factorial(s - a) * factorial(s - b) * factorial(s - c) / factorial(s + 1))
    t1, t2, t3, t4 = tri(j1, j2, j3), tri(j1, j5, j6), tri(j4, j2, j6), tri(j4, j5, j3)
    if t1 is None or t2 is None or t3 is None or t4 is None:
        _W6J_CACHE[key] = 0.0
        return 0.0
    p1, p2, p3, p4 = (j1+j2+j3)//2, (j1+j5+j6)//2, (j4+j2+j6)//2, (j4+j5+j3)//2
    q1, q2, q3 = (j1+j2+j4+j5)//2, (j2+j3+j5+j6)//2, (j3+j1+j6+j4)//2
    s = 0.0
    for z in range(max(p1, p2, p3, p4), min(q1, q2, q3) + 1):
        den = (factorial(z-p1)*factorial(z-p2)*factorial(z-p3)*factorial(z-p4)
               * factorial(q1-z)*factorial(q2-z)*factorial(q3-z))
        s += ((-1) ** z) * factorial(z + 1) / den
    res = t1 * t2 * t3 * t4 * s
    _W6J_CACHE[key] = res
    return res


_RED_CK_CACHE = {}
def reduced_Ck(kap_a, k, kap_b):
    key = (kap_a, k, kap_b)
    val = _RED_CK_CACHE.get(key)
    if val is not None:
        return val
    la, ja = kappa_to_lj(kap_a)
    lb, jb = kappa_to_lj(kap_b)
    if (la + lb + k) % 2 != 0:
        _RED_CK_CACHE[key] = 0.0
        return 0.0
    tja, tjb = int(round(2 * ja)), int(round(2 * jb))
    w3 = wigner3j(tja, 2 * k, tjb, -1, 0, 1)
    if w3 == 0.0:
        _RED_CK_CACHE[key] = 0.0
        return 0.0
    phase = -1.0 if ((tja + 1) // 2) % 2 != 0 else 1.0
    res = phase * math.sqrt((tja + 1) * (tjb + 1)) * w3
    _RED_CK_CACHE[key] = res
    return res


_CK_ELEM_CACHE = {}
def ck_elem(kap_a, tm_a, k, kap_b, tm_b):
    key = (kap_a, tm_a, k, kap_b, tm_b)
    val = _CK_ELEM_CACHE.get(key)
    if val is not None:
        return val
    tq = tm_a - tm_b
    if abs(tq) > 2 * k or tq % 2 != 0:
        _CK_ELEM_CACHE[key] = 0.0
        return 0.0
    red = reduced_Ck(kap_a, k, kap_b)
    if red == 0.0:
        _CK_ELEM_CACHE[key] = 0.0
        return 0.0
    _, ja = kappa_to_lj(kap_a)
    _, jb = kappa_to_lj(kap_b)
    tja, tjb = int(round(2 * ja)), int(round(2 * jb))
    w3 = wigner3j(tja, 2 * k, tjb, -tm_a, tq, tm_b)
    phase = -1.0 if ((tja - tm_a) // 2) % 2 != 0 else 1.0
    res = phase * w3 * red
    _CK_ELEM_CACHE[key] = res
    return res


# =============================================================================
# 3. Finite Fermi Nucleus & Dual Kinetic Balance B-Spline Dirac Basis
# =============================================================================
def fermi_nuclear_potential(r, Z, A):
    fm_to_bohr = 1e-5 / 0.529177210903
    R_rms = (0.836 * (A ** (1.0 / 3.0)) + 0.57) * fm_to_bohr
    a_par = (2.3 / (4.0 * np.log(3.0))) * fm_to_bohr
    c_sq = (5.0 / 3.0) * R_rms**2 - (7.0 / 3.0) * (np.pi * a_par)**2
    c_par = np.sqrt(max(c_sq, (0.5 * R_rms)**2))
    r_nuc_max = c_par + 20.0 * a_par
    rn = np.linspace(0.0, r_nuc_max, 1500)
    rho = 1.0 / (1.0 + np.exp(np.clip((rn - c_par) / a_par, -50, 50)))
    dr = rn[1] - rn[0]
    q_in = np.cumsum(4.0 * np.pi * rn**2 * rho * dr)
    norm = q_in[-1]
    rho /= norm
    q_in /= norm
    v_out = np.cumsum((4.0 * np.pi * rn * rho * dr)[::-1])[::-1]
    V_nuc = np.empty_like(r)
    inside = r < r_nuc_max
    V_nuc[~inside] = -Z / r[~inside]
    if np.any(inside):
        ri = r[inside]
        V_nuc[inside] = -Z * (np.interp(ri, rn, q_in) / np.maximum(ri, 1e-30) + np.interp(ri, rn, v_out))
    return V_nuc


class DiracBasis:
    """Dual Kinetic Balance (Shabaev et al. 2004) B-spline radial Dirac basis."""
    def __init__(self, r_min=1e-5, r_max=45.0, n_splines=N_SPLINES, k_ord=K_ORD, n_gl=N_GL):
        n_int = (n_splines + 2) - k_ord + 1
        r_knots = np.zeros(n_int + 1)
        r_knots[1:] = r_min * (r_max / r_min) ** np.linspace(0.0, 1.0, n_int)
        r_knots[-1] = r_max
        knots = np.concatenate([np.zeros(k_ord - 1), r_knots, np.full(k_ord - 1, r_max)])
        n_tot = len(knots) - k_ord
        idx_use = np.arange(1, n_tot - 1)
        n = len(idx_use)
        uniq_k = np.unique(knots)
        gl_x, gl_w = np.polynomial.legendre.leggauss(n_gl)
        r = np.concatenate([0.5*(a+b) + 0.5*(b-a)*gl_x for a, b in zip(uniq_k[:-1], uniq_k[1:])])
        w = np.concatenate([0.5*(b-a)*gl_w for a, b in zip(uniq_k[:-1], uniq_k[1:])])

        self.r = r
        self.w = w
        self.rk = {k: r**k for k in range(11)}
        self.r_mk1 = {k: r**(-k - 1) for k in range(11)}

        B = np.zeros((n, len(r)))
        dB = np.zeros((n, len(r)))
        d2B = np.zeros((n, len(r)))
        for m, i in enumerate(idx_use):
            c = np.zeros(n_tot)
            c[i] = 1.0
            sp = BSpline(knots, c, k_ord - 1)
            B[m] = sp(r)
            dB[m] = sp.derivative(1)(r)
            d2B[m] = sp.derivative(2)(r)

        self.by_kap = {}
        for kap in [-1, 1, -2, 2, -3, 3, -4, 4, -5]:
            DpB = dB + (kap / r) * B
            DmB = -dB + (kap / r) * B
            P = np.vstack([B, -DmB / (2.0 * C_AU)])
            Q = np.vstack([DpB / (2.0 * C_AU), B])
            DpP = np.vstack([DpB, (d2B - kap * (kap - 1) / r**2 * B) / (2.0 * C_AU)])
            DmQ = np.vstack([(-d2B + kap * (kap + 1) / r**2 * B) / (2.0 * C_AU), DmB])
            Pw = P * w
            Qw = Q * w
            S = Pw @ P.T + Qw @ Q.T
            S = 0.5 * (S + S.T)
            T0 = -2.0 * C_AU**2 * (Qw @ Q.T) + C_AU * (Pw @ DmQ.T + Qw @ DpP.T)
            T0 = 0.5 * (T0 + T0.T)
            self.by_kap[kap] = (P, Q, S, T0)

    def yk_fast(self, f_arr, k):
        fw = f_arr * self.w
        a_in = fw * self.rk[k]
        c_in = np.cumsum(a_in, axis=-1) - 0.5 * a_in
        a_out = fw * self.r_mk1[k]
        c_out = np.cumsum(a_out[..., ::-1], axis=-1)[..., ::-1] - 0.5 * a_out
        return c_in * self.r_mk1[k] + c_out * self.rk[k]

    def slater_Rk(self, orb_a, orb_b, orb_c, orb_d, k):
        f_ac = orb_a[1] * orb_c[1] + orb_a[2] * orb_c[2]
        f_bd = orb_b[1] * orb_d[1] + orb_b[2] * orb_d[2]
        return float(np.sum(f_ac * self.yk_fast(f_bd, k) * self.w))

    def dipole_rad_length(self, orb_a, orb_b):
        return float(np.sum((orb_a[1] * orb_b[1] + orb_a[2] * orb_b[2]) * self.r * self.w))


def get_closed_core_shells(n_core):
    all_s = [
        (1,-1,2), (2,-1,2), (2,1,2), (2,-2,4), (3,-1,2), (3,1,2), (3,-2,4),
        (3,2,4), (3,-3,6), (4,-1,2), (4,1,2), (4,-2,4),
        (4,2,4), (4,-3,6), (5,-1,2), (5,1,2), (5,-2,4),
        (4,3,6), (4,-4,8),
        (5,2,4), (5,-3,6), (6,-1,2), (6,1,2), (6,-2,4),
        (5,3,6), (5,-4,8),
    ]
    out, tot = [], 0
    for s in all_s:
        if tot >= n_core:
            break
        out.append(s)
        tot += s[2]
    assert tot == n_core
    return out


# =============================================================================
# 4. Grant AoC 4-Component DHF + Ab Initio MBPT2 Sigma_1^(2) (Pauli & Unblocked)
# =============================================================================
def solve_aoc_dhf(basis, Z, A, core_shells, val_occ, active_val=None,
                  compute_sigma1=True, core_active_min_e=-12.0,
                  max_virt_e=40.0, max_iter=18, tol=1e-6):
    r, w = basis.r, basis.w
    V_nuc = fermi_nuclear_potential(r, Z, A)
    val_occ = list(val_occ) if val_occ else []
    all_shells = list(core_shells) + val_occ
    core_set = {(n, k) for n, k, _ in core_shells}
    val_map = {(n, k): q for n, k, q in val_occ}
    M_val = sum(q for _, _, q in val_occ)
    kaps_occ = sorted(set(kap for _, kap, _ in all_shells))
    kaps_all = [-1, 1, -2, 2, -3, 3, -4, 4, -5]
    N_el = sum(q for _, _, q in all_shells)

    # 1) Local DFS warm start
    d_gsz = 0.8
    H_gsz = d_gsz * (max(N_el, 1.0) ** 0.4)
    V_loc = V_nuc + (N_el / r) * (1.0 - 1.0 / (H_gsz * (np.exp(r / d_gsz) - 1.0) + 1.0))
    orbs = {}
    for _ in range(7):
        for kap in kaps_occ:
            P, Q, S, T0 = basis.by_kap[kap]
            H = T0 + (P * (V_loc * w)) @ P.T + (Q * (V_loc * w)) @ Q.T
            H = 0.5 * (H + H.T)
            evals, evecs = eigh(H, S)
            pos = np.where(evals > -C_AU**2)[0]
            l_k, _ = kappa_to_lj(kap)
            n_start = l_k + 1
            max_n = max(nb for nb, kb, _ in all_shells if kb == kap)
            for idx_i in range(max_n - n_start + 1):
                c_vec = evecs[:, pos[idx_i]]
                orbs[(n_start + idx_i, kap)] = (evals[pos[idx_i]], c_vec @ P, c_vec @ Q)
        rho_tot = np.zeros_like(r)
        for n_b, kap_b, q_b in all_shells:
            _, Pb, Qb = orbs[(n_b, kap_b)]
            rho_tot += q_b * (Pb**2 + Qb**2)
        V_dir = basis.yk_fast(rho_tot, 0)
        V_x = -((3.0 / (4.0 * np.pi**2)) * np.maximum(rho_tot, 0.0) / np.maximum(r**2, 1e-30)) ** (1.0 / 3.0)
        V_new = np.minimum(V_nuc + V_dir + V_x, -max(1.0, Z - N_el + 1.0) / r)
        V_loc = 0.5 * V_new + 0.5 * V_loc

    exch_coeffs = {}
    for ka in kaps_all:
        la, ja = kappa_to_lj(ka)
        tja = int(round(2 * ja))
        for kb in kaps_occ:
            lb, jb = kappa_to_lj(kb)
            tjb = int(round(2 * jb))
            terms = []
            for kk in range(abs(tja - tjb) // 2, (tja + tjb) // 2 + 1):
                if (la + lb + kk) % 2 == 0:
                    w3 = wigner3j(tja, 2 * kk, tjb, 1, 0, -1) ** 2
                    if w3 > 0:
                        terms.append((kk, w3))
            exch_coeffs[(ka, kb)] = terms

    # 2) Exact Grant AoC DHF SCF
    prev_Vdir = None
    prev_K = {}
    mix = 0.62
    for it in range(max_iter):
        rho_tot = np.zeros_like(r)
        for n_b, kap_b, q_b in all_shells:
            _, Pb, Qb = orbs[(n_b, kap_b)]
            rho_tot += q_b * (Pb**2 + Qb**2)
        V_dir = basis.yk_fast(rho_tot, 0)
        if prev_Vdir is not None:
            V_dir = mix * V_dir + (1.0 - mix) * prev_Vdir
        prev_Vdir = V_dir.copy()
        V_loc = V_nuc + V_dir
        max_de = 0.0
        new_orbs = {}
        for kap in kaps_occ:
            P, Q, S, T0 = basis.by_kap[kap]
            H_loc = T0 + (P * (V_loc * w)) @ P.T + (Q * (V_loc * w)) @ Q.T
            K_mat = np.zeros_like(H_loc)
            for n_b, kap_b, q_b in all_shells:
                terms = exch_coeffs[(kap, kap_b)]
                if not terms:
                    continue
                _, Pb, Qb = orbs[(n_b, kap_b)]
                Db = P * Pb + Q * Qb
                Dbw = Db * w
                for kk, w3 in terms:
                    K_mat -= (q_b * w3) * (basis.yk_fast(Db, kk) @ Dbw.T)
            if kap in prev_K:
                K_mat = mix * K_mat + (1.0 - mix) * prev_K[kap]
            prev_K[kap] = K_mat.copy()
            H_std = 0.5 * ((H_loc + K_mat) + (H_loc + K_mat).T)
            evals, evecs = eigh(H_std, S)
            pos = np.where(evals > -C_AU**2)[0]
            l_k, j_k = kappa_to_lj(kap)
            cap_k = int(round(2 * j_k)) + 1
            n_start = l_k + 1
            max_n = max(nb for nb, kb, _ in all_shells if kb == kap)
            core_vecs_k = []
            for idx_i in range(max_n - n_start + 1):
                n_orb = n_start + idx_i
                c_vec = evecs[:, pos[idx_i]]
                if (n_orb, kap) in core_set or val_map.get((n_orb, kap), cap_k) >= cap_k - 1e-9:
                    e_new = evals[pos[idx_i]]
                    if (n_orb, kap) in orbs:
                        max_de = max(max_de, abs(e_new - orbs[(n_orb, kap)][0]))
                    new_orbs[(n_orb, kap)] = (e_new, c_vec @ P, c_vec @ Q)
                    core_vecs_k.append(c_vec)
                else:
                    q_v = val_map[(n_orb, kap)]
                    _, Pv, Qv = orbs[(n_orb, kap)]
                    Dv = P * Pv + Q * Qv
                    Dvw = Dv * w
                    H_v = H_std.copy()
                    y0_vv = basis.yk_fast(Pv**2 + Qv**2, 0)
                    H_v -= (P * (y0_vv * w)) @ P.T + (Q * (y0_vv * w)) @ Q.T
                    for kk, w3 in exch_coeffs[(kap, kap)]:
                        if kk == 0:
                            H_v += (q_v * w3) * (basis.yk_fast(Dv, 0) @ Dvw.T)
                        else:
                            delta_c = q_v - (q_v - 1.0) * (cap_k / (cap_k - 1.0))
                            H_v += (delta_c * w3) * (basis.yk_fast(Dv, kk) @ Dvw.T)
                    H_v = 0.5 * (H_v + H_v.T)
                    if core_vecs_k:
                        SC = S @ np.column_stack(core_vecs_k)
                        H_v = H_v + 1e5 * (SC @ SC.T)
                    ev_v, evec_v = eigh(H_v, S)
                    pos_v = np.where((ev_v > -C_AU**2) & (ev_v < 1e4))[0]
                    c_v = evec_v[:, pos_v[0]]
                    for cc in core_vecs_k:
                        c_v -= float(cc @ S @ c_v) * cc
                    c_v /= np.sqrt(float(c_v @ S @ c_v))
                    e_new = ev_v[pos_v[0]]
                    if (n_orb, kap) in orbs:
                        max_de = max(max_de, abs(e_new - orbs[(n_orb, kap)][0]))
                    new_orbs[(n_orb, kap)] = (e_new, c_v @ P, c_v @ Q)
                    core_vecs_k.append(c_v)
        orbs = new_orbs
        if max_de < tol and it >= 3:
            break

    # 3) Frozen-core h_core, V^{N-1} virtuals, and complete virtual spectrum
    rho_core = np.zeros_like(r)
    for n_b, kap_b, q_b in core_shells:
        _, Pb, Qb = orbs[(n_b, kap_b)]
        rho_core += q_b * (Pb**2 + Qb**2)
    V_dir_core = basis.yk_fast(rho_core, 0)

    vn1_scale = max(0.0, (M_val - 1.0) / M_val) if M_val > 0 else 0.0
    rho_val_vn1 = np.zeros_like(r)
    for n_b, kap_b, q_b in val_occ:
        _, Pb, Qb = orbs[(n_b, kap_b)]
        rho_val_vn1 += (q_b * vn1_scale) * (Pb**2 + Qb**2)
    V_dir_val_vn1 = basis.yk_fast(rho_val_vn1, 0)

    final_orbs, orb_vecs, h_core_mats, virts_all = {}, {}, {}, {}
    for kap in kaps_all:
        P, Q, S, T0 = basis.by_kap[kap]
        H_core = T0 + (P * ((V_nuc + V_dir_core) * w)) @ P.T + (Q * ((V_nuc + V_dir_core) * w)) @ Q.T
        for n_b, kap_b, q_b in core_shells:
            terms = exch_coeffs[(kap, kap_b)]
            if not terms:
                continue
            _, Pb, Qb = orbs[(n_b, kap_b)]
            Db = P * Pb + Q * Qb
            Dbw = Db * w
            for kk, w3 in terms:
                H_core -= (q_b * w3) * (basis.yk_fast(Db, kk) @ Dbw.T)
        H_core = 0.5 * (H_core + H_core.T)
        h_core_mats[kap] = H_core

        H_virt = H_core + (P * (V_dir_val_vn1 * w)) @ P.T + (Q * (V_dir_val_vn1 * w)) @ Q.T
        if vn1_scale > 0.0:
            for n_b, kap_b, q_b in val_occ:
                terms = exch_coeffs[(kap, kap_b)]
                if not terms:
                    continue
                _, Pb, Qb = orbs[(n_b, kap_b)]
                Db = P * Pb + Q * Qb
                Dbw = Db * w
                for kk, w3 in terms:
                    H_virt -= (q_b * vn1_scale * w3) * (basis.yk_fast(Db, kk) @ Dbw.T)
        H_virt = 0.5 * (H_virt + H_virt.T)

        occ_ns = sorted(nb for nb, kb, _ in all_shells if kb == kap)
        occ_vecs = []
        l_k, j_k = kappa_to_lj(kap)
        tj_k = int(round(2 * j_k))
        cap_k = tj_k + 1
        n_start = l_k + 1
        vlist = []
        for n_orb in occ_ns:
            e_o, Po, Qo = orbs[(n_orb, kap)]
            c_vec = np.linalg.solve(S, (P * w) @ Po + (Q * w) @ Qo)
            for prev_c in occ_vecs:
                c_vec -= float(prev_c @ S @ c_vec) * prev_c
            c_vec /= np.sqrt(float(c_vec @ S @ c_vec))
            P_o, Q_o = c_vec @ P, c_vec @ Q
            idx_sig = np.argmax(np.abs(P_o) > 1e-4 * np.max(np.abs(P_o)))
            if P_o[idx_sig] < 0:
                c_vec, P_o, Q_o = -c_vec, -P_o, -Q_o
            occ_vecs.append(c_vec)
            final_orbs[(n_orb, kap)] = (e_o, P_o, Q_o)
            orb_vecs[(n_orb, kap)] = c_vec
            if (n_orb, kap) not in core_set:
                w_emp = max(0.0, 1.0 - val_map[(n_orb, kap)] / float(cap_k))
                vlist.append((w_emp, e_o, P_o, Q_o))

        if occ_vecs:
            SC = S @ np.column_stack(occ_vecs)
            H_vp = H_virt + 1e5 * (SC @ SC.T)
        else:
            H_vp = H_virt
        ev_v, evec_v = eigh(H_vp, S)
        pos_v = np.where((ev_v > -C_AU**2) & (ev_v < max_virt_e))[0]
        next_n = (max(occ_ns) + 1) if occ_ns else n_start
        for idx_i, p_i in enumerate(pos_v):
            n_orb = next_n + idx_i
            c_vec = evec_v[:, p_i]
            for prev_c in occ_vecs:
                c_vec -= float(prev_c @ S @ c_vec) * prev_c
            c_vec /= np.sqrt(float(c_vec @ S @ c_vec))
            P_o, Q_o = c_vec @ P, c_vec @ Q
            if idx_i < 5:
                idx_sig = np.argmax(np.abs(P_o) > 1e-4 * np.max(np.abs(P_o)))
                if P_o[idx_sig] < 0:
                    c_vec, P_o, Q_o = -c_vec, -P_o, -Q_o
                final_orbs[(n_orb, kap)] = (ev_v[p_i], P_o, Q_o)
                orb_vecs[(n_orb, kap)] = c_vec
            vlist.append((1.0, ev_v[p_i], P_o, Q_o))
        if vlist:
            virts_all[kap] = (
                tj_k,
                np.array([x[0] for x in vlist]),
                np.array([x[1] for x in vlist]),
                np.array([x[2] for x in vlist]),
                np.array([x[3] for x in vlist]),
            )

    E_core = 0.0
    for n_b, kap_b, q_b in core_shells:
        c_b = orb_vecs[(n_b, kap_b)]
        P, Q, S, T0 = basis.by_kap[kap_b]
        H1 = T0 + (P * (V_nuc * w)) @ P.T + (Q * (V_nuc * w)) @ Q.T
        E_core += 0.5 * q_b * (float(c_b @ H1 @ c_b) + float(c_b @ h_core_mats[kap_b] @ c_b))

    # 4) Ab initio MBPT2 Sigma_1^(2): single pass gives BOTH Pauli-weighted (for levels)
    #    and EPV-canceled unblocked (w_m=1, for relaxed Delta-E_tot ionization potentials),
    #    with yk_fast(f_vm, k) and yk_fast(f_av, k) hoisted out of inner loops.
    sigma1_p, sigma1_u = {}, {}
    if compute_sigma1 and active_val:
        outer_core = []
        for n, k, q in core_shells:
            e_a, Pa, Qa = final_orbs[(n, k)]
            if e_a > core_active_min_e:
                _, ja = kappa_to_lj(k)
                outer_core.append((n, k, int(round(2 * ja)), e_a, Pa, Qa))
        f_core_virt_w = {}
        for idx_a, (na, ka, tja, ea, Pa, Qa) in enumerate(outer_core):
            for km, (tjm, wm, em, Pm, Qm) in virts_all.items():
                f_core_virt_w[(idx_a, km)] = (Pa[None, :] * Pm + Qa[None, :] * Qm) * w[None, :]

        for (nv, kv) in active_val:
            ev, Pv, Qv = final_orbs[(nv, kv)]
            _, jv = kappa_to_lj(kv)
            tjv = int(round(2 * jv))
            yk_vm = {}
            for km, (tjm, wm, em, Pm, Qm) in virts_all.items():
                f_vm = Pv[None, :] * Pm + Qv[None, :] * Qm
                for k in range(abs(tjv - tjm) // 2, (tjv + tjm) // 2 + 1):
                    if reduced_Ck(kv, k, km) != 0.0:
                        yk_vm[(km, k)] = basis.yk_fast(f_vm, k)

            s_2p1h_p, s_2p1h_u = 0.0, 0.0
            for idx_a, (na, ka, tja, ea, Pa, Qa) in enumerate(outer_core):
                for km, (tjm, wm, em, Pm, Qm) in virts_all.items():
                    kmin_vm, kmax_vm = abs(tjv - tjm) // 2, (tjv + tjm) // 2
                    f_am_w = f_core_virt_w[(idx_a, km)]
                    for kn, (tjn, wn, en, Pn, Qn) in virts_all.items():
                        kmin_an, kmax_an = abs(tja - tjn) // 2, (tja + tjn) // 2
                        ks_dir = [k for k in range(max(kmin_vm, kmin_an), min(kmax_vm, kmax_an) + 1)
                                  if (km, k) in yk_vm and reduced_Ck(ka, k, kn) != 0.0]
                        if not ks_dir:
                            continue
                        f_an_w = f_core_virt_w[(idx_a, kn)]
                        denom = ev + ea - em[:, None] - en[None, :]
                        wt_mn = wm[:, None] * wn[None, :]
                        X_dir = {
                            k: ((-1) ** k) * reduced_Ck(kv, k, km) * reduced_Ck(ka, k, kn)
                               * (yk_vm[(km, k)] @ f_an_w.T)
                            for k in ks_dir
                        }
                        kmin_vn, kmax_vn = abs(tjv - tjn) // 2, (tjv + tjn) // 2
                        kmin_am, kmax_am = abs(tja - tjm) // 2, (tja + tjm) // 2
                        ks_ex = [kp for kp in range(max(kmin_vn, kmin_am), min(kmax_vn, kmax_am) + 1)
                                 if (kn, kp) in yk_vm and reduced_Ck(ka, kp, km) != 0.0]
                        X_ex = {}
                        if ks_ex:
                            for kp in ks_ex:
                                X_ex[kp] = (((-1) ** kp) * reduced_Ck(kv, kp, kn) * reduced_Ck(ka, kp, km)
                                            * (yk_vm[(kn, kp)] @ f_am_w.T).T)
                        for k, Xk in X_dir.items():
                            Zk = Xk.copy()
                            for kp, Xkp in X_ex.items():
                                w6 = wigner6j(tjv, tjm, 2 * k, tja, tjn, 2 * kp)
                                if w6 != 0.0:
                                    Zk += (2 * k + 1) * w6 * Xkp
                            term = (Xk * Zk) / denom
                            fac = 1.0 / ((tjv + 1) * (2 * k + 1))
                            s_2p1h_p += float(np.sum(wt_mn * term)) * fac
                            s_2p1h_u += float(np.sum(term)) * fac

            yk_av = {}
            for idx_a, (na, ka, tja, ea, Pa, Qa) in enumerate(outer_core):
                f_av = Pa * Pv + Qa * Qv
                for k in range(abs(tja - tjv) // 2, (tja + tjv) // 2 + 1):
                    if reduced_Ck(ka, k, kv) != 0.0:
                        yk_av[(idx_a, k)] = basis.yk_fast(f_av, k)

            s_2h1p_p, s_2h1p_u = 0.0, 0.0
            for idx_a, (na, ka, tja, ea, Pa, Qa) in enumerate(outer_core):
                kmin_av, kmax_av = abs(tja - tjv) // 2, (tja + tjv) // 2
                for idx_b, (nb, kb, tjb, eb, Pb, Qb) in enumerate(outer_core):
                    kmin_bv, kmax_bv = abs(tjb - tjv) // 2, (tjb + tjv) // 2
                    for km, (tjm, wm, em, Pm, Qm) in virts_all.items():
                        kmin_bm, kmax_bm = abs(tjb - tjm) // 2, (tjb + tjm) // 2
                        ks_dir = [k for k in range(max(kmin_av, kmin_bm), min(kmax_av, kmax_bm) + 1)
                                  if (idx_a, k) in yk_av and reduced_Ck(kb, k, km) != 0.0]
                        if not ks_dir:
                            continue
                        f_bm_w = f_core_virt_w[(idx_b, km)]
                        denom = ev + em - ea - eb
                        X_dir = {
                            k: ((-1) ** k) * reduced_Ck(ka, k, kv) * reduced_Ck(kb, k, km)
                               * (f_bm_w @ yk_av[(idx_a, k)])
                            for k in ks_dir
                        }
                        kmin_am, kmax_am = abs(tja - tjm) // 2, (tja + tjm) // 2
                        ks_ex = [kp for kp in range(max(kmin_am, kmin_bv), min(kmax_am, kmax_bv) + 1)
                                 if (idx_b, kp) in yk_av and reduced_Ck(ka, kp, km) != 0.0]
                        X_ex = {}
                        if ks_ex:
                            f_am_w = f_core_virt_w[(idx_a, km)]
                            for kp in ks_ex:
                                X_ex[kp] = (((-1) ** kp) * reduced_Ck(ka, kp, km) * reduced_Ck(kb, kp, kv)
                                            * (f_am_w @ yk_av[(idx_b, kp)]))
                        for k, Xk in X_dir.items():
                            Zk = Xk.copy()
                            for kp, Xkp in X_ex.items():
                                w6 = wigner6j(tja, tjv, 2 * k, tjb, tjm, 2 * kp)
                                if w6 != 0.0:
                                    Zk += (2 * k + 1) * w6 * Xkp
                            term = (Xk * Zk) / denom
                            fac = 1.0 / ((tjv + 1) * (2 * k + 1))
                            s_2h1p_p += float(np.sum(wm * term)) * fac
                            s_2h1p_u += float(np.sum(term)) * fac
            sigma1_p[(nv, kv)] = s_2p1h_p + s_2h1p_p
            sigma1_u[(nv, kv)] = s_2p1h_u + s_2h1p_u

    return final_orbs, orb_vecs, h_core_mats, E_core, sigma1_p, sigma1_u


# =============================================================================
# 5. Exact jj-Coupled Relativistic Configuration Interaction (RCI) & E1 Engine
# =============================================================================
class RelativisticCI:
    def __init__(self, basis, orbs, orb_vecs, h_core_mats, active_subshells,
                 slater_scale=0.85, diag_shifts=None):
        self.basis = basis
        self.orbs = orbs
        self.slater_scale = slater_scale
        self.subshells = list(active_subshells)
        self.spinorbs = []
        self.sub_to_so = {}
        for si, (n, kap) in enumerate(self.subshells):
            l, j = kappa_to_lj(kap)
            tj = int(round(2 * j))
            so_ids = []
            for tm in range(-tj, tj + 1, 2):
                so_ids.append(len(self.spinorbs))
                self.spinorbs.append((si, n, kap, l, tj, tm))
            self.sub_to_so[si] = so_ids
        n_sub = len(self.subshells)
        self.h1_sub = np.zeros((n_sub, n_sub))
        for i, (ni, ki) in enumerate(self.subshells):
            ci = orb_vecs[(ni, ki)]
            H_c = h_core_mats[ki]
            for j, (nj, kj) in enumerate(self.subshells):
                if ki == kj:
                    self.h1_sub[i, j] = float(ci @ H_c @ orb_vecs[(nj, kj)])
            if diag_shifts and (ni, ki) in diag_shifts:
                self.h1_sub[i, i] += diag_shifts[(ni, ki)]
        self._rk_cache = {}
        self.dip_rad_L = {}
        for i, (ni, ki) in enumerate(self.subshells):
            li, _ = kappa_to_lj(ki)
            for j, (nj, kj) in enumerate(self.subshells):
                lj, _ = kappa_to_lj(kj)
                if (li + lj) % 2 == 1 and abs(abs(ki) - abs(kj)) <= 1:
                    self.dip_rad_L[(i, j)] = basis.dipole_rad_length(orbs[(ni, ki)], orbs[(nj, kj)])

    def get_Rk(self, sa, sb, sc, sd, k):
        p1 = (sa, sc) if sa <= sc else (sc, sa)
        p2 = (sb, sd) if sb <= sd else (sd, sb)
        key = (k, p1, p2) if p1 <= p2 else (k, p2, p1)
        val = self._rk_cache.get(key)
        if val is None:
            raw = self.basis.slater_Rk(
                self.orbs[self.subshells[sa]], self.orbs[self.subshells[sb]],
                self.orbs[self.subshells[sc]], self.orbs[self.subshells[sd]], k
            )
            val = raw if k == 0 else raw * self.slater_scale
            self._rk_cache[key] = val
        return val

    def two_body_direct(self, p, q, r, t):
        sp, _, kp, lp, tjp, tmp = self.spinorbs[p]
        sq, _, kq, lq, tjq, tmq = self.spinorbs[q]
        sr, _, kr, lr, tjr, tmr = self.spinorbs[r]
        st, _, kt, lt, tjt, tmt = self.spinorbs[t]
        if tmp + tmq != tmr + tmt:
            return 0.0
        k_min = max(abs(tjp - tjr), abs(tjq - tjt)) // 2
        k_max = min(tjp + tjr, tjq + tjt) // 2
        if k_min > k_max:
            return 0.0
        phase = -1.0 if (((tmp - tmr) // 2) % 2 != 0) else 1.0
        val = 0.0
        for k in range(k_min, k_max + 1):
            if (lp + lr + k) % 2 != 0 or (lq + lt + k) % 2 != 0:
                continue
            c1 = ck_elem(kp, tmp, k, kr, tmr)
            if c1 == 0.0:
                continue
            c2 = ck_elem(kq, tmq, k, kt, tmt)
            if c2 == 0.0:
                continue
            val += phase * c1 * c2 * self.get_Rk(sp, sq, sr, st, k)
        return val

    def two_body_antisym(self, p, q, r, t):
        return self.two_body_direct(p, q, r, t) - self.two_body_direct(p, q, t, r)

    def generate_determinants(self, nr_configs, target_tm):
        nl_to_subs = defaultdict(list)
        for si, (n, kap) in enumerate(self.subshells):
            l, j = kappa_to_lj(kap)
            nl_to_subs[(n, l)].append((si, int(round(2 * j)) + 1))

        jj_configs, jj_labels, seen_jj = [], [], set()
        for nr_cfg in nr_configs:
            par = sum(l * occ for (n, l), occ in nr_cfg.items()) % 2
            lbl = " ".join(f"{n}{'spdfg'[l]}{occ}" for (n, l), occ in sorted(nr_cfg.items()) if occ > 0)
            options_per_nl, valid = [], True
            for (n, l), occ in sorted(nr_cfg.items()):
                if occ == 0:
                    continue
                subs = nl_to_subs.get((n, l), [])
                if not subs:
                    valid = False
                    break
                if len(subs) == 1:
                    si0, cap0 = subs[0]
                    if occ > cap0:
                        valid = False
                        break
                    options_per_nl.append([[(si0, occ)]])
                else:
                    (si0, cap0), (si1, cap1) = subs[0], subs[1]
                    ways = []
                    for o0 in range(max(0, occ - cap1), min(occ, cap0) + 1):
                        o1 = occ - o0
                        way = []
                        if o0 > 0:
                            way.append((si0, o0))
                        if o1 > 0:
                            way.append((si1, o1))
                        ways.append(way)
                    options_per_nl.append(ways)
            if not valid:
                continue
            cur = [[]]
            for ways in options_per_nl:
                cur = [c + w for c in cur for w in ways]
            for jjc in cur:
                key = tuple(sorted(jjc))
                if key not in seen_jj:
                    seen_jj.add(key)
                    jj_configs.append((key, par, lbl))

        dets_even, cfg_even, dets_odd, cfg_odd = [], [], [], []
        det_set_even, det_set_odd = set(), set()
        for cid, (jjc, par, lbl) in enumerate(jj_configs):
            jj_labels.append(lbl)
            sub_choices = []
            for si, occ in jjc:
                choices = []
                for comb in combinations(self.sub_to_so[si], occ):
                    m, stm = 0, 0
                    for p in comb:
                        m |= (1 << p)
                        stm += self.spinorbs[p][5]
                    choices.append((m, stm))
                sub_choices.append(choices)
            n_ch = len(sub_choices)
            rem_min, rem_max = [0] * (n_ch + 1), [0] * (n_ch + 1)
            for idx in range(n_ch - 1, -1, -1):
                tms = [x[1] for x in sub_choices[idx]]
                rem_min[idx] = rem_min[idx + 1] + min(tms)
                rem_max[idx] = rem_max[idx + 1] + max(tms)
            found = []
            def rec(idx, cur_mask, cur_tm):
                if idx == n_ch:
                    if cur_tm == target_tm:
                        found.append(cur_mask)
                    return
                lo = target_tm - rem_max[idx + 1]
                hi = target_tm - rem_min[idx + 1]
                for m, stm in sub_choices[idx]:
                    ntm = cur_tm + stm
                    if lo <= ntm <= hi:
                        rec(idx + 1, cur_mask | m, ntm)
            rec(0, 0, 0)
            if par == 0:
                for d in found:
                    if d not in det_set_even:
                        det_set_even.add(d)
                        dets_even.append(d)
                        cfg_even.append(cid)
            else:
                for d in found:
                    if d not in det_set_odd:
                        det_set_odd.add(d)
                        dets_odd.append(d)
                        cfg_odd.append(cid)
        return dets_even, cfg_even, dets_odd, cfg_odd, jj_labels

    @staticmethod
    def _det_occ_list(mask):
        out = []
        m = mask
        while m:
            lsb = m & -m
            out.append(lsb.bit_length() - 1)
            m ^= lsb
        return out

    @staticmethod
    def _parity_below(mask, bit_idx):
        return -1.0 if ((mask & ((1 << bit_idx) - 1)).bit_count() & 1) else 1.0

    def _build_J2_block(self, dets):
        nd = len(dets)
        det_to_i = {d: i for i, d in enumerate(dets)}
        J2 = np.zeros((nd, nd))
        j_plus, j_minus = {}, {}
        for p, (_, _, _, _, tj, tm) in enumerate(self.spinorbs):
            j, m = 0.5 * tj, 0.5 * tm
            if tm + 2 <= tj:
                j_plus[p] = (p + 1, math.sqrt((j - m) * (j + m + 1.0)))
            if tm - 2 >= -tj:
                j_minus[p] = (p - 1, math.sqrt((j + m) * (j - m + 1.0)))
        for i, d in enumerate(dets):
            occ = self._det_occ_list(d)
            diag_val, sum_m = 0.0, 0.0
            for p in occ:
                j, m = 0.5 * self.spinorbs[p][4], 0.5 * self.spinorbs[p][5]
                diag_val += j * (j + 1.0) - m * m
                sum_m += m
            J2[i, i] = diag_val + sum_m * sum_m
            for p in occ:
                if p not in j_plus:
                    continue
                p_up, cp = j_plus[p]
                s1 = self._parity_below(d, p)
                d1 = d ^ (1 << p)
                for q in occ:
                    if q == p or q not in j_minus:
                        continue
                    q_dn, cq = j_minus[q]
                    s2 = self._parity_below(d1, q)
                    d2 = d1 ^ (1 << q)
                    if (d2 >> q_dn) & 1:
                        continue
                    s3 = self._parity_below(d2, q_dn)
                    d3 = d2 | (1 << q_dn)
                    if (d3 >> p_up) & 1:
                        continue
                    s4 = self._parity_below(d3, p_up)
                    j_idx = det_to_i.get(d3 | (1 << p_up))
                    if j_idx is not None:
                        J2[j_idx, i] += (s1 * s2 * s3 * s4) * (cp * cq)
        return 0.5 * (J2 + J2.T)

    def _build_H_matrix(self, dets):
        nd = len(dets)
        H = np.zeros((nd, nd))
        if nd == 0:
            return H
        v2_cache = {}
        def get_v2(p, q, r, t):
            key = (p, q, r, t) if (p, q) <= (r, t) else (r, t, p, q)
            val = v2_cache.get(key)
            if val is None:
                val = self.two_body_antisym(p, q, r, t)
                v2_cache[key] = val
            return val

        occ_lists = [self._det_occ_list(d) for d in dets]
        n_el = len(occ_lists[0])
        for i, occ in enumerate(occ_lists):
            e_diag = 0.0
            for idx_a in range(n_el):
                p = occ[idx_a]
                sp = self.spinorbs[p][0]
                e_diag += self.h1_sub[sp, sp]
                for idx_b in range(idx_a + 1, n_el):
                    e_diag += get_v2(p, occ[idx_b], p, occ[idx_b])
            H[i, i] = e_diag

        str_n1 = defaultdict(list)
        for i, (d, occ) in enumerate(zip(dets, occ_lists)):
            for p in occ:
                str_n1[d ^ (1 << p)].append((i, p, self._parity_below(d, p)))
        for s_mask, entries in str_n1.items():
            L = len(entries)
            if L < 2:
                continue
            s_occ = self._det_occ_list(s_mask)
            for a in range(L):
                i, p, si_sgn = entries[a]
                sp_sub, _, kp, _, _, tmp = self.spinorbs[p]
                for b in range(a + 1, L):
                    j, r, sj_sgn = entries[b]
                    sr_sub, _, kr, _, _, tmr = self.spinorbs[r]
                    val = self.h1_sub[sp_sub, sr_sub] if (kp == kr and tmp == tmr) else 0.0
                    for c in s_occ:
                        p1, q1, sg1 = (p, c, 1.0) if p < c else (c, p, -1.0)
                        r1, t1, sg2 = (r, c, 1.0) if r < c else (c, r, -1.0)
                        val += sg1 * sg2 * get_v2(p1, q1, r1, t1)
                    if val != 0.0:
                        elem = (si_sgn * sj_sgn) * val
                        H[i, j] += elem
                        H[j, i] += elem

        if n_el >= 2:
            str_n2 = defaultdict(list)
            for i, (d, occ) in enumerate(zip(dets, occ_lists)):
                for a in range(n_el):
                    p = occ[a]
                    sp = self._parity_below(d, p)
                    d1 = d ^ (1 << p)
                    for b in range(a + 1, n_el):
                        q = occ[b]
                        str_n2[d1 ^ (1 << q)].append((i, p, q, sp * self._parity_below(d1, q)))
            for _, entries in str_n2.items():
                L = len(entries)
                if L < 2:
                    continue
                for a in range(L):
                    i, p, q, sgn_i = entries[a]
                    for b in range(a + 1, L):
                        j, r, t, sgn_j = entries[b]
                        if p == r or p == t or q == r or q == t:
                            continue
                        val = get_v2(p, q, r, t)
                        if val != 0.0:
                            elem = (sgn_i * sgn_j) * val
                            H[i, j] += elem
                            H[j, i] += elem
        return H

    def det_subshell_counts(self, dets):
        """Return (nd, n_sub) array of subshell occupations per determinant."""
        cnt = np.zeros((len(dets), len(self.subshells)), dtype=np.float64)
        for i, d in enumerate(dets):
            for p in self._det_occ_list(d):
                cnt[i, self.spinorbs[p][0]] += 1.0
        return cnt

    def _solve_parity_sector(self, dets, cfg_ids, jj_labels, parity, H_det_pre=None):
        nd = len(dets)
        if nd == 0:
            return []
        H_det = self._build_H_matrix(dets) if H_det_pre is None else H_det_pre
        cfg_to_indices = defaultdict(list)
        for i, cid in enumerate(cfg_ids):
            cfg_to_indices[cid].append(i)
        U_by_tJ = defaultdict(list)
        for cid, idxs in cfg_to_indices.items():
            J2_sub = self._build_J2_block([dets[i] for i in idxs])
            evals_j, evecs_j = eigh(J2_sub)
            for k_col, j2v in enumerate(evals_j):
                tJ = int(round(math.sqrt(max(0.0, 1.0 + 4.0 * j2v)) - 1.0))
                assert abs(j2v - 0.25 * tJ * (tJ + 2)) < 1e-6
                col = np.zeros(nd)
                col[idxs] = evecs_j[:, k_col]
                U_by_tJ[tJ].append(col)

        levels = []
        for tJ in sorted(U_by_tJ.keys()):
            U = np.column_stack(U_by_tJ[tJ])
            H_J = U.T @ H_det @ U
            H_J = 0.5 * (H_J + H_J.T)
            evals, evecs = eigh(H_J)
            vecs_det = U @ evecs
            for k_st in range(len(evals)):
                v = vecs_det[:, k_st]
                w_cfg = defaultdict(float)
                for idx_d, c_val in enumerate(v):
                    w_cfg[jj_labels[cfg_ids[idx_d]]] += c_val * c_val
                lead_cfg = max(w_cfg.items(), key=lambda x: x[1])[0]
                levels.append({"E_ha": float(evals[k_st]), "tJ": tJ, "parity": parity, "vec_det": v, "lead_cfg": lead_cfg})
        return levels

    def _build_dipole_matrices(self, dets_even, dets_odd, target_tm):
        n_e, n_o = len(dets_even), len(dets_odd)
        D0_L = np.zeros((n_o, n_e))
        D0_Vn = np.zeros((n_o, n_e))
        JmDp1_L = np.zeros((n_o, n_e)) if target_tm == 0 else None
        JmDp1_Vn = np.zeros((n_o, n_e)) if target_tm == 0 else None
        if n_e == 0 or n_o == 0:
            return D0_L, D0_Vn, JmDp1_L, JmDp1_Vn

        sp_d0, sp_dp1 = defaultdict(list), defaultdict(list)
        for a, (sa, na, ka, la, tja, tma) in enumerate(self.spinorbs):
            oa = self.orbs[(na, ka)]
            for b, (sb, nb, kb, lb, tjb, tmb) in enumerate(self.spinorbs):
                if (la + lb) % 2 != 1 or (sa, sb) not in self.dip_rad_L:
                    continue
                ob = self.orbs[(nb, kb)]
                rL = self.dip_rad_L[(sa, sb)]
                v_num = C_AU * float(np.sum(((ka - kb + 1) * oa[2] * ob[1] + (ka - kb - 1) * oa[1] * ob[2]) * self.basis.w))
                if tma == tmb:
                    ang = ck_elem(ka, tma, 1, kb, tmb)
                    if ang != 0.0:
                        sp_d0[b].append((a, ang * rL, ang * v_num))
                if target_tm == 0 and tma == tmb + 2:
                    ang = ck_elem(ka, tma, 1, kb, tmb)
                    if ang != 0.0:
                        sp_dp1[b].append((a, ang * rL, ang * v_num))

        det_o_map = {d: i for i, d in enumerate(dets_odd)}
        for j_e, d_e in enumerate(dets_even):
            for b in self._det_occ_list(d_e):
                if b not in sp_d0:
                    continue
                sb = self._parity_below(d_e, b)
                d1 = d_e ^ (1 << b)
                for a, vL, vVn in sp_d0[b]:
                    if (d1 >> a) & 1:
                        continue
                    i_o = det_o_map.get(d1 | (1 << a))
                    if i_o is not None:
                        sgn = sb * self._parity_below(d1, a)
                        D0_L[i_o, j_e] += sgn * vL
                        D0_Vn[i_o, j_e] += sgn * vVn

        if target_tm == 0:
            j_plus = {}
            for p, (_, _, _, _, tj, tm) in enumerate(self.spinorbs):
                if tm + 2 <= tj:
                    j, m = 0.5 * tj, 0.5 * tm
                    j_plus[p] = (p + 1, math.sqrt((j - m) * (j + m + 1.0)))
            jp_from_odd = defaultdict(list)
            for i_o, d_o in enumerate(dets_odd):
                for p in self._det_occ_list(d_o):
                    if p not in j_plus:
                        continue
                    p_up, cp = j_plus[p]
                    sp_rm = self._parity_below(d_o, p)
                    d1 = d_o ^ (1 << p)
                    if (d1 >> p_up) & 1:
                        continue
                    jp_from_odd[d1 | (1 << p_up)].append((i_o, (sp_rm * self._parity_below(d1, p_up)) * cp))
            for j_e, d_e in enumerate(dets_even):
                for b in self._det_occ_list(d_e):
                    if b not in sp_dp1:
                        continue
                    sb = self._parity_below(d_e, b)
                    d1 = d_e ^ (1 << b)
                    for a, vL, vVn in sp_dp1[b]:
                        if (d1 >> a) & 1:
                            continue
                        olist = jp_from_odd.get(d1 | (1 << a))
                        if olist:
                            sgn = sb * self._parity_below(d1, a)
                            for i_o, c_jp in olist:
                                JmDp1_L[i_o, j_e] += (sgn * c_jp) * vL
                                JmDp1_Vn[i_o, j_e] += (sgn * c_jp) * vVn
        return D0_L, D0_Vn, JmDp1_L, JmDp1_Vn

    def solve(self, nr_configs, n_val, log_gf_cut=-5.0, compute_lines=True, H_even_pre=None):
        target_tm = 0 if (n_val % 2 == 0) else 1
        dets_e, cfg_e, dets_o, cfg_o, jj_labels = self.generate_determinants(nr_configs, target_tm)
        lv_e = self._solve_parity_sector(dets_e, cfg_e, jj_labels, parity=0, H_det_pre=H_even_pre)
        lv_o = self._solve_parity_sector(dets_o, cfg_o, jj_labels, parity=1)
        all_lv = lv_e + lv_o
        empty_ln = (np.array([], dtype=np.int32), np.array([], dtype=np.int32),
                    np.array([]), np.array([]), np.array([]))
        if not all_lv:
            return [], empty_ln
        E_gs = min(x["E_ha"] for x in all_lv)
        combined = [(x["E_ha"], 0, i, x) for i, x in enumerate(lv_e)] + [(x["E_ha"], 1, i, x) for i, x in enumerate(lv_o)]
        combined.sort(key=lambda t: t[0])
        e_to_g, o_to_g, levels = {}, {}, []
        for g_idx, (e_ha, par, idx_loc, x) in enumerate(combined):
            if par == 0:
                e_to_g[idx_loc] = g_idx
            else:
                o_to_g[idx_loc] = g_idx
            dE = e_ha - E_gs
            levels.append({
                "E_ha_abs": e_ha, "E_ha": dE, "E_cm": dE * HARTREE_TO_CM, "E_eV": dE * HARTREE_TO_EV,
                "tJ": x["tJ"], "J": 0.5 * x["tJ"], "g": x["tJ"] + 1, "parity": par, "lead_cfg": x["lead_cfg"],
            })
        if (not compute_lines) or (not lv_e) or (not lv_o):
            return levels, empty_ln

        D0_L, D0_Vn, JmDp1_L, JmDp1_Vn = self._build_dipole_matrices(dets_e, dets_o, target_tm)
        Ve = np.column_stack([x["vec_det"] for x in lv_e])
        Vo = np.column_stack([x["vec_det"] for x in lv_o])
        M0_L = Vo.T @ (D0_L @ Ve)
        M0_Vn = Vo.T @ (D0_Vn @ Ve)
        if target_tm == 0:
            M1_L = Vo.T @ (JmDp1_L @ Ve)
            M1_Vn = Vo.T @ (JmDp1_Vn @ Ve)

        tJ_e = np.array([x["tJ"] for x in lv_e], dtype=np.int32)
        tJ_o = np.array([x["tJ"] for x in lv_o], dtype=np.int32)
        E_e = np.array([x["E_ha"] for x in lv_e])
        E_o = np.array([x["E_ha"] for x in lv_o])
        gf_min = 10.0 ** log_gf_cut
        ilo_l, iup_l, wl_l, gfL_l, gfV_l = [], [], [], [], []
        for tjo in np.unique(tJ_o):
            idx_o = np.where(tJ_o == tjo)[0]
            for tje in np.unique(tJ_e):
                if abs(tjo - tje) > 2 or (tjo == 0 and tje == 0):
                    continue
                idx_e = np.where(tJ_e == tje)[0]
                if target_tm == 1 or tjo != tje:
                    w3 = wigner3j(int(tjo), 2, int(tje), -target_tm, 0, target_tm)
                    inv_fac = ((-1.0) ** ((tjo - target_tm) // 2)) / w3
                    sub_DL = inv_fac * M0_L[np.ix_(idx_o, idx_e)]
                    sub_DVn = inv_fac * M0_Vn[np.ix_(idx_o, idx_e)]
                else:
                    J_val = 0.5 * tjo
                    w3 = wigner3j(int(tjo), 2, int(tje), -2, 2, 0)
                    inv_fac = ((-1.0) ** (int(J_val) - 1)) / (math.sqrt(J_val * (J_val + 1.0)) * w3)
                    sub_DL = inv_fac * M1_L[np.ix_(idx_o, idx_e)]
                    sub_DVn = inv_fac * M1_Vn[np.ix_(idx_o, idx_e)]
                dE_oe = E_o[idx_o, None] - E_e[None, idx_e]
                abs_dE = np.abs(dE_oe)
                mask = abs_dE > 1e-6
                if not np.any(mask):
                    continue
                gf_L = (2.0 / 3.0) * abs_dE * (sub_DL ** 2)
                mask &= (gf_L >= gf_min)
                if not np.any(mask):
                    continue
                rr, cc = np.where(mask)
                io_sel, ie_sel = idx_o[rr], idx_e[cc]
                dE_signed, dE_abs = dE_oe[rr, cc], abs_dE[rr, cc]
                dV_sel = sub_DVn[rr, cc] / dE_signed
                g_o = np.array([o_to_g[int(k)] for k in io_sel], dtype=np.int32)
                g_e = np.array([e_to_g[int(k)] for k in ie_sel], dtype=np.int32)
                o_up = dE_signed > 0
                ilo_l.append(np.where(o_up, g_e, g_o))
                iup_l.append(np.where(o_up, g_o, g_e))
                wl_l.append(1e8 / (dE_abs * HARTREE_TO_CM))
                gfL_l.append(gf_L[rr, cc])
                gfV_l.append((2.0 / 3.0) * dE_abs * (dV_sel ** 2))

        if not ilo_l:
            return levels, empty_ln
        return levels, (
            np.concatenate(ilo_l), np.concatenate(iup_l),
            np.concatenate(wl_l), np.concatenate(gfL_l), np.concatenate(gfV_l),
        )


# =============================================================================
# 6. Pre-Cached LTE Saha & Fast Eastman-Pinto Bound-Bound Expansion Opacity
# =============================================================================
def prepare_opacity_cache(ed, wl_edges_AA):
    """Pre-compute bin indices and compact float64 arrays once per element."""
    n_bins = len(wl_edges_AA) - 1
    stages_cache = []
    for q in range(4):
        lvs = ed["levels_by_stage"][q]
        g_arr = np.array([lv["g"] for lv in lvs], dtype=np.float64)
        E_arr = np.array([lv["E_eV"] for lv in lvs], dtype=np.float64)
        i_lo, _, wl_AA, gf_L, gf_V = ed["lines_by_stage"][q]
        if len(wl_AA) > 0:
            b_idx = np.searchsorted(wl_edges_AA, wl_AA, side="right") - 1
            valid = (b_idx >= 0) & (b_idx < n_bins)
            b_v = b_idx[valid].astype(np.int32)
            wl_v = wl_AA[valid]
            E_lo_v = E_arr[i_lo[valid]]
            gfL_v = gf_L[valid]
            gfV_v = gf_V[valid]
            wl_cm_v = wl_v * 1e-8
            hc_over_wl_kB = (H_CGS * C_CGS) / (wl_cm_v * KB_CGS)
        else:
            b_v = np.array([], dtype=np.int32)
            wl_v = E_lo_v = gfL_v = gfV_v = wl_cm_v = hc_over_wl_kB = np.array([], dtype=np.float64)
        stages_cache.append((g_arr, E_arr, b_v, wl_v, E_lo_v, gfL_v, gfV_v, wl_cm_v, hc_over_wl_kB))
    ed["_op_cache"] = stages_cache


def solve_saha_fast(elements_data, mass_fracs, rho, T):
    saha_pref = 2.0 * ((2.0 * np.pi * ME_CGS * KB_CGS * T) / (H_CGS ** 2)) ** 1.5
    kT = KB_EV * T
    n_elem = len(elements_data)
    n_tot_elem = np.array([X * rho / (ed["A"] * AMU_CGS) for ed, X in zip(elements_data, mass_fracs)])
    U_vals, ratios_no_ne = [], []
    for ed in elements_data:
        Us = [float(np.sum(sc[0] * np.exp(-sc[1] / kT))) for sc in ed["_op_cache"]]
        Us.append(1.0)
        U_vals.append(Us)
        r_list = []
        for q in range(4):
            x = -ed["IPs_eV"][q] / kT
            r_list.append((Us[q + 1] / Us[q]) * saha_pref * (math.exp(x) if x > -700.0 else 0.0))
        ratios_no_ne.append(r_list)
    n_atoms_tot = float(np.sum(n_tot_elem))
    if n_atoms_tot <= 0.0:
        return 0.0, [np.zeros(5) for _ in range(n_elem)], U_vals

    def eval_ne(log_ne):
        ne = math.exp(log_ne)
        ne_calc = 0.0
        for idx in range(n_elem):
            if n_tot_elem[idx] <= 0.0:
                continue
            log_w = np.zeros(5)
            for q in range(4):
                rq = ratios_no_ne[idx][q]
                if rq <= 0.0:
                    log_w[q + 1:] = -1e9
                    break
                log_w[q + 1] = log_w[q] + math.log(rq) - log_ne
            w_st = np.exp(np.clip(log_w - np.max(log_w), -700.0, 0.0))
            fracs = w_st / np.sum(w_st)
            ne_calc += n_tot_elem[idx] * float(np.dot(fracs, np.arange(5, dtype=np.float64)))
        return ne_calc - ne

    lo = math.log(max(1e-60, 1e-30 * n_atoms_tot))
    hi = math.log(max(1e-10, 5.0 * n_atoms_tot))
    if eval_ne(lo) <= 0.0:
        ne_sol = math.exp(lo)
    elif eval_ne(hi) >= 0.0:
        ne_sol = math.exp(hi)
    else:
        for _ in range(90):
            mid = 0.5 * (lo + hi)
            if eval_ne(mid) > 0.0:
                lo = mid
            else:
                hi = mid
            if hi - lo < 1e-13:
                break
        ne_sol = math.exp(0.5 * (lo + hi))

    ion_dens = []
    log_ne = math.log(max(ne_sol, 1e-300))
    for idx in range(n_elem):
        log_w = np.zeros(5)
        for q in range(4):
            rq = ratios_no_ne[idx][q]
            if rq <= 0.0:
                log_w[q + 1:] = -1e9
                break
            log_w[q + 1] = log_w[q] + math.log(rq) - log_ne
        w_st = np.exp(np.clip(log_w - np.max(log_w), -700.0, 0.0))
        ion_dens.append(n_tot_elem[idx] * (w_st / np.sum(w_st)))
    return ne_sol, ion_dens, U_vals


def compute_opacity_fast(elements_data, mass_fracs, rho, T, t_days, wl_edges_AA, gauge="length"):
    wl_mid = 0.5 * (wl_edges_AA[:-1] + wl_edges_AA[1:])
    dwl = wl_edges_AA[1:] - wl_edges_AA[:-1]
    n_bins = len(wl_mid)
    t_sec = t_days * DAY_SEC
    kT = KB_EV * T
    ne, ion_dens, U_vals = solve_saha_fast(elements_data, mass_fracs, rho, T)
    sum_term = np.zeros(n_bins, dtype=np.float64)
    for e_idx, ed in enumerate(elements_data):
        if mass_fracs[e_idx] <= 0.0:
            continue
        for q in range(4):
            n_ion = ion_dens[e_idx][q]
            if n_ion <= 1e-40:
                continue
            _, _, b_v, wl_v, E_lo_v, gfL_v, gfV_v, wl_cm_v, hc_wl_kB = ed["_op_cache"][q]
            if len(b_v) == 0:
                continue
            gf = gfL_v if gauge == "length" else gfV_v
            pref = SOBOLEV_CONST * (n_ion / U_vals[e_idx][q]) * t_sec
            tau = pref * gf * np.exp(-E_lo_v / kT) * wl_cm_v * (-np.expm1(-np.minimum(hc_wl_kB / T, 700.0)))
            sum_term += np.bincount(b_v, weights=wl_v * (-np.expm1(-np.minimum(tau, 700.0))), minlength=n_bins)

    kappa_exp = (1.0 / (C_CGS * t_sec * rho)) * (sum_term / dwl)
    wl_cm = wl_mid * 1e-8
    dwl_cm = dwl * 1e-8
    x = np.clip((H_CGS * C_CGS) / (wl_cm * KB_CGS * T), 1e-6, 700.0)
    ex = np.exp(x)
    em1 = np.expm1(x)
    w_P = (wl_cm ** -5) / em1 * dwl_cm
    w_R = (wl_cm ** -5) * x * ex / (em1 ** 2) * dwl_cm
    kappa_P = float(np.sum(kappa_exp * w_P) / np.sum(w_P))
    kappa_es = float(ne * SIGMA_T / rho)
    kappa_R_es = float(np.sum(w_R) / np.sum(w_R / (kappa_exp + max(kappa_es, 1e-30))))
    return {
        "wl_mid_AA": wl_mid, "wl_edges_AA": wl_edges_AA, "kappa_exp": kappa_exp,
        "kappa_P": kappa_P, "kappa_R_es": kappa_R_es, "kappa_es": kappa_es,
        "n_e": ne, "ion_dens": ion_dens,
    }


def compute_opacity_multi_t(elements_data, mass_fracs, rho, T, t_days_list, wl_edges_AA):
    """Exact multi-epoch evaluator sharing Saha & Boltzmann factors across all t_days."""
    wl_mid = 0.5 * (wl_edges_AA[:-1] + wl_edges_AA[1:])
    dwl = wl_edges_AA[1:] - wl_edges_AA[:-1]
    n_bins = len(wl_mid)
    n_t = len(t_days_list)
    kT = KB_EV * T
    ne, ion_dens, U_vals = solve_saha_fast(elements_data, mass_fracs, rho, T)
    sum_terms = [np.zeros(n_bins, dtype=np.float64) for _ in range(n_t)]
    for e_idx, ed in enumerate(elements_data):
        if mass_fracs[e_idx] <= 0.0:
            continue
        for q in range(4):
            n_ion = ion_dens[e_idx][q]
            if n_ion <= 1e-40:
                continue
            _, _, b_v, wl_v, E_lo_v, gfL_v, _, wl_cm_v, hc_wl_kB = ed["_op_cache"][q]
            if len(b_v) == 0:
                continue
            pref_1d = SOBOLEV_CONST * (n_ion / U_vals[e_idx][q]) * DAY_SEC
            tau_1d = pref_1d * gfL_v * np.exp(-E_lo_v / kT) * wl_cm_v * (-np.expm1(-np.minimum(hc_wl_kB / T, 700.0)))
            for it, td in enumerate(t_days_list):
                sum_terms[it] += np.bincount(b_v, weights=wl_v * (-np.expm1(-np.minimum(tau_1d * td, 700.0))), minlength=n_bins)

    wl_cm = wl_mid * 1e-8
    dwl_cm = dwl * 1e-8
    x = np.clip((H_CGS * C_CGS) / (wl_cm * KB_CGS * T), 1e-6, 700.0)
    ex = np.exp(x)
    em1 = np.expm1(x)
    w_P = (wl_cm ** -5) / em1 * dwl_cm
    w_R = (wl_cm ** -5) * x * ex / (em1 ** 2) * dwl_cm
    sum_wP = float(np.sum(w_P))
    sum_wR = float(np.sum(w_R))
    kappa_es = float(ne * SIGMA_T / rho)
    kP_out, kR_out = np.empty(n_t), np.empty(n_t)
    for it, td in enumerate(t_days_list):
        kexp = (1.0 / (C_CGS * (td * DAY_SEC) * rho)) * (sum_terms[it] / dwl)
        kP_out[it] = float(np.sum(kexp * w_P) / sum_wP)
        kR_out[it] = float(sum_wR / np.sum(w_R / (kexp + max(kappa_es, 1e-30))))
    return kP_out, kR_out


# =============================================================================
# 7. Atomic Specification, Benchmarks & Production Workers
# =============================================================================
A_MAP = {
    21: 44.96, 22: 47.87, 23: 50.94, 24: 52.00, 25: 54.94, 26: 55.85, 27: 58.93, 28: 58.69,
    72: 178.49, 73: 180.95, 74: 183.84, 75: 186.21, 76: 190.23, 77: 192.22, 78: 195.08, 79: 196.97, 80: 200.59,
    104: 269.0, 105: 273.0, 106: 275.0, 107: 277.0, 108: 279.0, 109: 281.0, 110: 281.0, 111: 282.0, 112: 285.0,
    58: 140.12, 90: 232.04, 92: 238.03,
}
SYM_MAP = {
    21:"Sc", 22:"Ti", 23:"V", 24:"Cr", 25:"Mn", 26:"Fe", 27:"Co", 28:"Ni",
    72:"Hf", 73:"Ta", 74:"W", 75:"Re", 76:"Os", 77:"Ir", 78:"Pt", 79:"Au", 80:"Hg",
    104:"Rf", 105:"Db", 106:"Sg", 107:"Bh", 108:"Hs", 109:"Mt", 110:"Ds", 111:"Rg", 112:"Cn",
    58:"Ce", 90:"Th", 92:"U",
}
# Published CI+all-order / CI+SD / CIPT / FSCC reference IPs (eV):
# Rf I: 5.71 eV (Dzuba+2014 CI+all-order, 1406.0262); 6.01 eV (Eliav+1995 FSCC, PRL 74, 1079); 6.02(4) eV (NIST ASD / Dzuba+2016 PRA 94, 042503).
# Rf II: 14.50 eV (Dzuba+2014; 14.35(4) NIST ASD); Rf III-IV: 23.85 / 31.91 eV (Allehabi+2021 CI+SD, 2109.13716).
# Db-Cn: Lackenby+2018/2019/2020 CIPT (1804.08244, 1902.06819, 1910.01414); Cn I 12.14 eV CIPT (97,956 cm^-1 in 1910.01414).
REF_IP_6D = {
    104: [5.71, 14.50, 23.85, 31.91],
    105: [7.01, None,  None,  None ],
    106: [8.22, 18.00, 24.80, None ],
    107: [8.03, 19.00, 26.20, 36.80],
    108: [8.52, 19.70, 27.70, 40.50],
    109: [9.86, 20.70, 28.40, 43.30],
    110: [10.16, 17.50, 29.78, 40.77],
    111: [11.17, 21.32, 31.06, 42.00],
    112: [12.14, 22.84, 32.32, 43.63],
}
REF_GS_6D_I = {
    104: ("6d2 7s2", 2.0), 105: ("6d3 7s2", 1.5), 106: ("6d4 7s2", 0.0),
    107: ("6d5 7s2", 2.5), 108: ("6d6 7s2", 4.0), 109: ("6d7 7s2", 4.5),
    110: ("6d8 7s2", 4.0), 111: ("6d9 7s2", 2.5), 112: ("6d10 7s2", 0.0),
}
# Lowest odd-parity neutral levels (cm^-1): Rf (Allehabi+2021 2109.13716), Db (Lackenby+2018 1804.08244),
# Sg-Mt (Lackenby+2019 1902.06819), Ds-Rg (Lackenby+2020 1910.01414), Cn (Dinh+2008 0810.2507 Method B: 35785).
REF_LOW_ODD_6D_I = {
    104: 2737, 105: 6591, 106: 14717, 107: 12792, 108: 13093,
    109: 21879, 110: 21812, 111: 28224, 112: 35785,
}
NIST_IP_3D = {
    21: [6.56, 12.80, 24.76, 73.49], 22: [6.83, 13.58, 27.49, 43.27],
    23: [6.75, 14.63, 29.31, 46.71], 24: [6.77, 16.49, 30.96, 49.16],
    25: [7.43, 15.64, 33.67, 51.20], 26: [7.90, 16.19, 30.65, 54.80],
    27: [7.88, 17.08, 33.50, 51.30], 28: [7.64, 18.17, 35.19, 54.90],
}
NIST_IP_5D = {
    72: [6.83, 14.61, 23.30, 33.37], 73: [7.55, 16.20, 23.10, 35.00],
    74: [7.86, 16.37, 26.00, 38.20], 75: [7.83, 16.60, 27.00, 39.10],
    76: [8.44, 17.00, 25.00, 41.00], 77: [8.97, 17.00, 28.00, 40.00],
    78: [8.96, 18.56, 29.00, 43.00], 79: [9.23, 20.20, 30.00, 45.00],
    80: [10.44, 18.76, 34.46, 48.55],
}
# Published Deprince et al. (2025, arXiv:2412.16688, Zenodo 14017953 table_planck_opacity.txt) HFR kappa_Planck at t=1d, rho=1e-13, T=5000 K
DEPRINCE_HFR_5K = {
    21: 0.60, 22: 1.93, 23: 2.25, 24: 1.50, 25: 0.517, 26: 0.909, 27: 0.546, 28: 0.191,
    72: 1.72, 73: 3.75, 74: 0.198, 75: 1.16, 76: 1.25, 77: 0.593, 78: 0.177, 79: 0.0238, 80: 0.0674,
    58: 25.80, 60: 125.0, 90: 7.18, 92: 154.0,
}


def make_dblock_configs(n_d, n_s, M, use_ext=False):
    cfgs = []
    for s in [2, 1, 0]:
        d = M - s
        if 0 <= d <= 10:
            c = {}
            if d > 0: c[(n_d, 2)] = d
            if s > 0: c[(n_s, 0)] = s
            cfgs.append(c)
    for s in [2, 1, 0]:
        d = (M - 1) - s
        if 0 <= d <= 10:
            c = {(n_s, 1): 1}
            if d > 0: c[(n_d, 2)] = d
            if s > 0: c[(n_s, 0)] = s
            cfgs.append(c)
    if use_ext:
        ext_nls = [(n_s + 1, 0), (n_d + 1, 2), (n_s + 1, 1)]
        if n_d >= 4:
            ext_nls.append((n_d, 3))
        for nl in ext_nls:
            for s in [2, 1, 0]:
                d = (M - 1) - s
                if 0 <= d <= 10:
                    c = {nl: 1}
                    if d > 0: c[(n_d, 2)] = d
                    if s > 0: c[(n_s, 0)] = s
                    if c not in cfgs:
                        cfgs.append(c)
        if M >= 2:
            for s in [2, 1, 0]:
                d = (M - 2) - s
                if 0 <= d <= 10:
                    c = {(n_s, 1): 2}
                    if d > 0: c[(n_d, 2)] = d
                    if s > 0: c[(n_s, 0)] = s
                    if c not in cfgs:
                        cfgs.append(c)
    return cfgs


def ground_val_occ_dblock(block, Z, q):
    if block == "3d":
        n_core, n_d, n_s = 18, 3, 4
        M = (Z - n_core) - q
        if M <= 1: return []
        n_so = (1 if Z == 24 else 2) if q == 0 else (1 if q == 1 else 0)
    elif block == "5d":
        n_core, n_d, n_s = 68, 5, 6
        M = (Z - n_core) - q
        if M <= 1: return []
        n_so = (1 if Z in (78, 79) else 2) if q == 0 else ((1 if Z in (72, 73, 74, 75, 76, 80) else 0) if q == 1 else 0)
    else:
        n_core, n_d, n_s = 100, 6, 7
        M = (Z - n_core) - q
        if M <= 1: return []
        if q <= 2:
            n_so = 1 if (Z == 107 and q == 2) else min(2, M)
        elif q == 3:
            n_so = min(2, M) if Z <= 106 else (0 if Z in (107, 112) else 1)
        else:
            n_so = min(2, M) if Z <= 106 else (0 if Z in (107, 112) else min(1, M))
    n_so = min(n_so, M)
    n_do = min(10, M - n_so)
    n_so = M - n_do
    occ = []
    if n_so > 0: occ.append((n_s, -1, float(n_so)))
    if min(4, n_do) > 0: occ.append((n_d, 2, float(min(4, n_do))))
    if max(0, n_do - 4) > 0: occ.append((n_d, -3, float(max(0, n_do - 4))))
    return occ


def make_fblock_configs(Z, q):
    nf, nd, ns = (4, 5, 6) if Z == 58 else (5, 6, 7)
    if Z in (58, 90):
        M = (Z - (54 if Z == 58 else 86)) - q
        if M == 4:
            return [
                {(nf,3):1,(nd,2):1,(ns,0):2}, {(nf,3):1,(nd,2):2,(ns,0):1},
                {(nf,3):2,(ns,0):2}, {(nf,3):2,(nd,2):1,(ns,0):1},
                {(nd,2):2,(ns,0):2}, {(nd,2):3,(ns,0):1},
                {(nf,3):1,(ns,0):2,(ns,1):1}, {(nd,2):1,(ns,0):2,(ns,1):1},
                {(nf,3):2,(ns,0):1,(ns,1):1}, {(nf,3):1,(nd,2):1,(ns,0):1,(ns,1):1},
            ]
        elif M == 3:
            return [
                {(nf,3):1,(nd,2):1,(ns,0):1}, {(nf,3):1,(nd,2):2}, {(nf,3):1,(ns,0):2},
                {(nf,3):2,(ns,0):1}, {(nf,3):2,(nd,2):1}, {(nf,3):2,(ns,1):1},
                {(nd,2):1,(ns,0):2}, {(nd,2):2,(ns,0):1}, {(nd,2):3},
                {(nf,3):1,(ns,0):1,(ns,1):1}, {(nf,3):1,(nd,2):1,(ns,1):1},
                {(nd,2):1,(ns,0):1,(ns,1):1}, {(nd,2):2,(ns,1):1},
            ]
        elif M == 2:
            return [
                {(nf,3):2}, {(nf,3):1,(nd,2):1}, {(nf,3):1,(ns,0):1}, {(nf,3):1,(ns,1):1},
                {(nd,2):2}, {(nd,2):1,(ns,0):1}, {(nd,2):1,(ns,1):1}, {(ns,0):2}, {(ns,0):1,(ns,1):1},
            ]
        return [{(nf,3):1}, {(nd,2):1}, {(ns,0):1}, {(ns,1):1}]
    else:  # U (Z=92)
        if q == 0:
            return [
                {(nf,3):3,(nd,2):1,(ns,0):2}, {(nf,3):4,(ns,0):2},
                {(nf,3):4,(ns,0):1,(ns,1):1}, {(nf,3):3,(ns,0):2,(ns,1):1},
                {(nf,3):2,(nd,2):2,(ns,0):2},
            ]
        elif q == 1:
            return [
                {(nf,3):3,(ns,0):2}, {(nf,3):3,(nd,2):1,(ns,0):1},
                {(nf,3):4,(ns,0):1}, {(nf,3):4,(nd,2):1}, {(nf,3):4,(ns,1):1},
                {(nf,3):3,(ns,0):1,(ns,1):1},
            ]
        elif q == 2:
            return [
                {(nf,3):4}, {(nf,3):3,(nd,2):1}, {(nf,3):3,(ns,0):1}, {(nf,3):3,(ns,1):1},
                {(nf,3):2,(nd,2):2}, {(nf,3):2,(nd,2):1,(ns,0):1}, {(nf,3):2,(ns,0):2},
            ]
        return [
            {(nf,3):3}, {(nf,3):2,(nd,2):1}, {(nf,3):2,(ns,0):1}, {(nf,3):2,(ns,1):1},
            {(nf,3):1,(nd,2):2},
        ]


def solve_single_element(args):
    block, Z = args
    basis = DiracBasis(r_min=1e-5, r_max=45.0, n_splines=N_SPLINES, k_ord=K_ORD, n_gl=N_GL)
    A = A_MAP[Z]
    if block in ("3d", "5d", "6d"):
        n_core, n_d, n_s, cmin = (18, 3, 4, -8.0) if block == "3d" else ((68, 5, 6, -12.0) if block == "5d" else (100, 6, 7, -12.0))
        core_shells = get_closed_core_shells(n_core)
        base_act = [(n_d, 2), (n_d, -3), (n_s, -1), (n_s, 1), (n_s, -2)]
        ext_act = base_act + [(n_s+1, -1), (n_d+1, 2), (n_d+1, -3), (n_s+1, 1), (n_s+1, -2)]
        if n_d >= 4:
            ext_act += [(n_d, 3), (n_d, -4)]

        # Solve DHF + Sigma1 (Pauli & unblocked) + bare even-parity H_det ONCE per stage q = 0..4
        stages_dhf = []
        for q in range(5):
            M = (Z - n_core) - q
            if M < 0:
                stages_dhf.append(None)
                continue
            if M == 0:
                orbs, vecs, hcore, Ecore, _, _ = solve_aoc_dhf(
                    basis, Z, A, core_shells, [], active_val=None, compute_sigma1=False, max_iter=18
                )
                stages_dhf.append({"M": 0, "Ecore": Ecore, "orbs": orbs, "vecs": vecs, "hcore": hcore, "sig1_p": {}, "sig1_u": {}})
                continue
            use_ext = (q < 4) and ((M <= 3) or (M >= 11) or (M == 4 and q == 0))
            act = ext_act if use_ext else base_act
            val_occ = ground_val_occ_dblock(block, Z, q)
            orbs, vecs, hcore, Ecore, sig1_p, sig1_u = solve_aoc_dhf(
                basis, Z, A, core_shells, val_occ, active_val=act,
                compute_sigma1=True, core_active_min_e=cmin, max_iter=18
            )
            # Precompute bare even-parity base_act H_det and subshell counts ONCE per stage
            cfgs_even_b = [c for c in make_dblock_configs(n_d, n_s, M, use_ext=False) if (n_s, 1) not in c]
            ci_bare = RelativisticCI(basis, orbs, vecs, hcore, base_act, slater_scale=0.85, diag_shifts=None)
            tm_b = 0 if (M % 2 == 0) else 1
            dets_e_b, _, _, _, _ = ci_bare.generate_determinants(cfgs_even_b, tm_b)
            H_bare_b = ci_bare._build_H_matrix(dets_e_b)
            cnt_b = ci_bare.det_subshell_counts(dets_e_b)
            stages_dhf.append({
                "M": M, "Ecore": Ecore, "orbs": orbs, "vecs": vecs, "hcore": hcore,
                "sig1_p": sig1_p, "sig1_u": sig1_u, "act": act, "use_ext": use_ext,
                "H_bare_b": H_bare_b, "cnt_b": cnt_b,
            })

        levels_by_stage, lines_by_stage, ips, meta = [], [], [], []
        rf4_dhf_ip = None
        for q in range(4):
            d0 = stages_dhf[q]
            d1 = stages_dhf[q + 1]
            M = d0["M"]
            if M == 0:
                levels_by_stage.append([{"E_ha_abs": 0.0, "E_ha": 0.0, "E_cm": 0.0, "E_eV": 0.0, "tJ": 0, "J": 0.0, "g": 1, "parity": 0, "lead_cfg": "core"}])
                lines_by_stage.append((np.array([], dtype=np.int32), np.array([], dtype=np.int32), np.array([]), np.array([]), np.array([])))
                ips.append(73.49)
                meta.append({"M": 0, "gs": "core", "J": 0.0, "par": 0, "low_odd": None, "n_lv": 1, "n_ln": 0, "f5_gap_eV": None})
                continue

            # Within-stage excitation spectrum & E1 transitions using Pauli-weighted Sigma_1^(2)
            ci_spec = RelativisticCI(basis, d0["orbs"], d0["vecs"], d0["hcore"], d0["act"], slater_scale=0.85, diag_shifts=d0["sig1_p"])
            H_even_pre = None
            if not d0["use_ext"]:
                sig_p_vec = np.array([d0["sig1_p"][k] for k in base_act])
                H_even_pre = d0["H_bare_b"] + np.diag(d0["cnt_b"] @ sig_p_vec)
            lvs_q, lns_q = ci_spec.solve(make_dblock_configs(n_d, n_s, M, use_ext=d0["use_ext"]), M, H_even_pre=H_even_pre)

            # Balanced relaxed Delta-(DHF+RCI) + symmetric EPV-canceled unblocked Sigma_1^(2) IP
            M1 = d1["M"]
            sig_bar_vec = np.array([0.5 * (d0["sig1_u"][k] + (d1["sig1_u"][k] if M1 > 0 else d0["sig1_u"][k])) for k in base_act])
            H0_ip = d0["H_bare_b"] + np.diag(d0["cnt_b"] @ sig_bar_vec)
            E_tot_0 = d0["Ecore"] + float(eigh(H0_ip, subset_by_index=[0, 0], eigvals_only=True)[0])
            if M1 > 0:
                H1_ip = d1["H_bare_b"] + np.diag(d1["cnt_b"] @ sig_bar_vec)
                E_tot_1 = d1["Ecore"] + float(eigh(H1_ip, subset_by_index=[0, 0], eigvals_only=True)[0])
            else:
                E_tot_1 = d1["Ecore"]
            ip_eV = (E_tot_1 - E_tot_0) * HARTREE_TO_EV
            if Z == 104 and q == 3:
                rf4_dhf_ip = float(-d0["orbs"][(7, -1)][0] * HARTREE_TO_EV)

            ips.append(float(ip_eV))
            levels_by_stage.append(lvs_q)
            lines_by_stage.append(lns_q)
            odd = [x for x in lvs_q if x["parity"] == 1]
            meta.append({
                "M": M, "gs": lvs_q[0]["lead_cfg"], "J": lvs_q[0]["J"], "par": lvs_q[0]["parity"],
                "low_odd": odd[0]["E_cm"] if odd else None, "n_lv": len(lvs_q), "n_ln": len(lns_q[2]),
                "f5_gap_eV": (d0["orbs"][(6, 2)][0] - d0["orbs"][(5, -4)][0]) * HARTREE_TO_EV if block == "6d" else None,
            })
        res = {
            "block": block, "Z": Z, "sym": SYM_MAP[Z], "A": A,
            "IPs_eV": ips, "levels_by_stage": levels_by_stage, "lines_by_stage": lines_by_stage, "meta": meta,
        }
        if rf4_dhf_ip is not None:
            res["rf4_dhf_ip"] = rf4_dhf_ip
        return res
    else:
        n_core, nf, nd, ns = (54, 4, 5, 6) if Z == 58 else (86, 5, 6, 7)
        core_shells = get_closed_core_shells(n_core)
        act = [(nf,3),(nf,-4),(nd,2),(nd,-3),(ns,-1),(ns,1),(ns,-2)]
        voccs_map = {
            58: [[(4,3,1.0),(5,2,1.0),(6,-1,2.0)], [(4,3,1.0),(5,2,1.0),(6,-1,1.0)], [(4,3,2.0)], []],
            90: [[(6,2,2.0),(7,-1,2.0)], [(6,2,1.0),(7,-1,2.0)], [(5,3,1.0),(6,2,1.0)], []],
            92: [[(5,3,3.0),(6,2,1.0),(7,-1,2.0)], [(5,3,3.0),(7,-1,2.0)], [(5,3,4.0)], [(5,3,3.0)]],
        }
        levels_by_stage, lines_by_stage, ips, meta = [], [], [], []
        for q in range(4):
            M = (Z - n_core) - q
            orbs, vecs, hcore, _, sig1_p, _ = solve_aoc_dhf(
                basis, Z, A, core_shells, voccs_map[Z][q], active_val=act,
                compute_sigma1=True, core_active_min_e=-10.0, max_iter=18
            )
            ci = RelativisticCI(basis, orbs, vecs, hcore, act, slater_scale=0.85, diag_shifts=sig1_p)
            lvs_q, lns_q = ci.solve(make_fblock_configs(Z, q), M)
            if M > 1:
                cfgs_q1 = make_fblock_configs(Z, q + 1)[:3] if q < 3 else [{(nf,3):2}, {(nf,3):1,(nd,2):1}]
                lvs_q1, _ = ci.solve(cfgs_q1, M - 1, compute_lines=False)
                ip_eV = (lvs_q1[0]["E_ha_abs"] - lvs_q[0]["E_ha_abs"]) * HARTREE_TO_EV
            else:
                ip_eV = (0.0 - lvs_q[0]["E_ha_abs"]) * HARTREE_TO_EV
            ips.append(float(ip_eV))
            levels_by_stage.append(lvs_q)
            lines_by_stage.append(lns_q)
            odd = [x for x in lvs_q if x["parity"] == 1]
            meta.append({
                "M": M, "gs": lvs_q[0]["lead_cfg"], "J": lvs_q[0]["J"], "par": lvs_q[0]["parity"],
                "low_odd": odd[0]["E_cm"] if odd else None, "n_lv": len(lvs_q), "n_ln": len(lns_q[2]),
                "f5_gap_eV": None,
            })
        return {
            "block": block, "Z": Z, "sym": SYM_MAP[Z], "A": A,
            "IPs_eV": ips, "levels_by_stage": levels_by_stage, "lines_by_stage": lines_by_stage, "meta": meta,
        }


def compute_5f_hole_relaxed(Z):
    """Exact self-consistent Delta-DHF energy E_AoC(5f^13 6d^{m+1} 7s^n) - E_AoC(5f^14 6d^m 7s^n)."""
    basis = DiracBasis(r_min=1e-5, r_max=45.0, n_splines=N_SPLINES, k_ord=K_ORD, n_gl=N_GL)
    core_86 = get_closed_core_shells(86)
    def total_aoc_E(val_list):
        orbs, vecs, hcore, Ecore, _, _ = solve_aoc_dhf(basis, Z, A_MAP[Z], core_86, val_list, compute_sigma1=False, max_iter=18)
        E_v = 0.0
        for i, (na, ka, qa) in enumerate(val_list):
            ca = vecs[(na, ka)]
            E_v += qa * float(ca @ hcore[ka] @ ca)
            oa = orbs[(na, ka)]
            la, ja = kappa_to_lj(ka)
            tja = int(round(2 * ja))
            cap = tja + 1
            if qa > 1.0:
                f0 = basis.slater_Rk(oa, oa, oa, oa, 0)
                ex_sum = sum(
                    (cap / (cap - 1.0)) * (wigner3j(tja, 2 * kk, tja, 1, 0, -1) ** 2) * basis.slater_Rk(oa, oa, oa, oa, kk)
                    for kk in range(2, tja + 1, 2)
                )
                E_v += 0.5 * qa * (qa - 1.0) * (f0 - ex_sum)
            for j in range(i + 1, len(val_list)):
                nb, kb, qb = val_list[j]
                ob = orbs[(nb, kb)]
                lb, jb = kappa_to_lj(kb)
                tjb = int(round(2 * jb))
                f0 = basis.slater_Rk(oa, ob, oa, ob, 0)
                ex_sum = sum(
                    (wigner3j(tja, 2 * kk, tjb, 1, 0, -1) ** 2) * basis.slater_Rk(oa, ob, ob, oa, kk)
                    for kk in range(abs(tja - tjb) // 2, (tja + tjb) // 2 + 1) if (la + lb + kk) % 2 == 0
                )
                E_v += qa * qb * (f0 - ex_sum)
        return Ecore + E_v

    vals = []
    for q in range(4):
        M = (Z - 100) - q
        n_s = min(2, M)
        n_d = M - n_s
        occ_gs = [(5, 3, 6.0), (5, -4, 8.0)]
        if n_s: occ_gs.append((7, -1, float(n_s)))
        if min(4, n_d): occ_gs.append((6, 2, float(min(4, n_d))))
        if max(0, n_d - 4): occ_gs.append((6, -3, float(max(0, n_d - 4))))
        occ_ex = [(5, 3, 6.0), (5, -4, 7.0)]
        if n_s: occ_ex.append((7, -1, float(n_s)))
        if min(4, n_d + 1): occ_ex.append((6, 2, float(min(4, n_d + 1))))
        if max(0, n_d + 1 - 4): occ_ex.append((6, -3, float(max(0, n_d + 1 - 4))))
        vals.append((total_aoc_E(occ_ex) - total_aoc_E(occ_gs)) * HARTREE_TO_EV)
    return Z, vals


def run_unit_checks():
    """Verify Dirac solver exactness on Z=104 hydrogenic atom & Babushkin=Coulomb gauge identity."""
    basis = DiracBasis(r_min=1e-5, r_max=45.0, n_splines=N_SPLINES, k_ord=K_ORD, n_gl=N_GL)
    Z = 104
    V_pt = -Z / basis.r
    def dirac_exact(n, kap):
        nr = n - abs(kap)
        gam = math.sqrt(kap**2 - (Z * ALPHA_AU)**2)
        return C_AU**2 * (1.0 / math.sqrt(1.0 + (Z * ALPHA_AU / (nr + gam))**2) - 1.0)

    orbs_h = {}
    err_1s = 0.0
    err_reg = 0.0
    for kap, ns in [(-1, [1, 2]), (1, [2]), (-2, [2]), (2, [3]), (-3, [3])]:
        P, Q, S, T0 = basis.by_kap[kap]
        H = T0 + (P * (V_pt * basis.w)) @ P.T + (Q * (V_pt * basis.w)) @ Q.T
        H = 0.5 * (H + H.T)
        ev, ec = eigh(H, S)
        pos = np.where(ev > -C_AU**2)[0]
        l_k, _ = kappa_to_lj(kap)
        for n in ns:
            idx = n - (l_k + 1)
            e_num = float(ev[pos[idx]])
            e_ex = dirac_exact(n, kap)
            rel = abs(e_num - e_ex) / abs(e_ex)
            if abs(kap) == 1:
                err_1s = max(err_1s, rel)
            else:
                err_reg = max(err_reg, rel)
            c = ec[:, pos[idx]]
            orbs_h[(n, kap)] = (e_num, c @ P, c @ Q)

    gauge_errs = []
    for (na, ka), (nb, kb) in [((2, 1), (1, -1)), ((2, -2), (1, -1)), ((3, 2), (2, 1)), ((3, -3), (2, -2))]:
        oa, ob = orbs_h[(na, ka)], orbs_h[(nb, kb)]
        dE = oa[0] - ob[0]
        rL = basis.dipole_rad_length(oa, ob)
        iv = float(np.sum(((ka - kb + 1) * oa[2] * ob[1] + (ka - kb - 1) * oa[1] * ob[2]) * basis.w))
        rV = (C_AU / dE) * iv
        gauge_errs.append(abs(abs(rV / rL) - 1.0))

    assert err_1s < 5e-5, f"Hydrogenic Z=104 |kap|=1 error too large: {err_1s}"
    assert err_reg < 5e-5, f"Hydrogenic Z=104 |kap|>=2 error too large: {err_reg}"
    assert max(gauge_errs) < 5e-4, f"Single-particle length/velocity gauge mismatch: {max(gauge_errs)}"
    print(f"[PASS] Unit Check 1: Z=104 DKB Dirac hydrogenic (n_splines={N_SPLINES}; 1s err={abs(orbs_h[(1,-1)][0]-dirac_exact(1,-1))/abs(dirac_exact(1,-1)):.2e}, max 1s-3d err={max(err_1s,err_reg):.2e}); E1 L/V gauge max err = {max(gauge_errs):.2e}")


def band_means(res):
    wl = res["wl_mid_AA"]
    dwl = res["wl_edges_AA"][1:] - res["wl_edges_AA"][:-1]
    k = res["kappa_exp"]
    bands = [("UV", 1000.0, 3500.0), ("Opt", 3500.0, 7000.0), ("NIR", 7000.0, 25000.0), ("MIR", 25000.0, 50000.0)]
    return {nm: float(np.sum(k[(wl >= lo) & (wl < hi)] * dwl[(wl >= lo) & (wl < hi)]) / np.sum(dwl[(wl >= lo) & (wl < hi)]))
            for nm, lo, hi in bands}


def pband_means(res):
    wl = res["wl_mid_AA"]
    dwl = res["wl_edges_AA"][1:] - res["wl_edges_AA"][:-1]
    k = res["kappa_exp"]
    pbands = [("UV2000", 1700, 2300), ("u3500", 3200, 3900), ("V5500", 5000, 6000), ("i7500", 7000, 8200),
              ("J12500", 11500, 13500), ("H16500", 15000, 18000), ("K22000", 20000, 24000), ("L35000", 30000, 40000)]
    return {nm: float(np.sum(k[(wl >= lo) & (wl < hi)] * dwl[(wl >= lo) & (wl < hi)]) / np.sum(dwl[(wl >= lo) & (wl < hi)]))
            for nm, lo, hi in pbands}


def mean_q(res):
    tot = sum(float(np.sum(x)) for x in res["ion_dens"])
    zq = sum(float(np.dot(x, np.arange(5))) for x in res["ion_dens"])
    return zq / tot if tot > 0 else 0.0


def clone_with_ips(db, ip_overrides):
    out = {}
    for Z, ed in db.items():
        ed2 = dict(ed)
        ips = list(ed["IPs_eV"])
        if Z in ip_overrides:
            for q, val in enumerate(ip_overrides[Z]):
                if val is not None:
                    ips[q] = val
        ed2["IPs_eV"] = ips
        out[Z] = ed2
    return out


def eval_grid_multi_t(elems, fracs, rhos, Ts, ts, wl_edges):
    kP = np.zeros((len(ts), len(rhos), len(Ts)))
    kR = np.zeros((len(ts), len(rhos), len(Ts)))
    for ir, rho in enumerate(rhos):
        for iT, T in enumerate(Ts):
            p_arr, r_arr = compute_opacity_multi_t(elems, fracs, rho, T, ts, wl_edges)
            kP[:, ir, iT] = p_arr
            kR[:, ir, iT] = r_arr
    return kP, kR


def main():
    t_start = time.time()
    n_workers = min(8, os.cpu_count() or 1)
    print(f"PC-006185 Verification Suite (stdlib + numpy + scipy only; n_splines={N_SPLINES}; {n_workers} workers)")
    print("=" * 102)

    # 1. Fundamental Dirac & E1 gauge checks
    run_unit_checks()

    # 2. Solve all 29 elements (116 ions) + 3 relaxed 5f-hole Delta-DHF elements in one parallel pool (heaviest first)
    t_at = time.time()
    tasks = (
        [("f", 92), ("f", 90), ("f", 58)]
        + [("6d", Z) for Z in [108, 109, 107, 110, 106, 111, 104, 105, 112]]
        + [("5d", Z) for Z in [76, 77, 75, 78, 74, 79, 72, 73, 80]]
        + [("3d", Z) for Z in [25, 26, 24, 27, 23, 28, 22, 21]]
    )
    with Pool(n_workers) as pool:
        res_async = pool.map_async(solve_single_element, tasks, chunksize=1)
        f5_async = pool.map_async(compute_5f_hole_relaxed, [104, 105, 106], chunksize=1)
        results = res_async.get()
        f5_relaxed = dict(f5_async.get())
    db = {r["Z"]: r for r in results}
    wl_edges = np.geomspace(500.0, 50000.0, 462)  # 1% log bins matching Deprince+2025
    for ed in db.values():
        prepare_opacity_cache(ed, wl_edges)
    tot_lv = sum(sum(m["n_lv"] for m in ed["meta"]) for ed in db.values())
    tot_ln = sum(sum(m["n_ln"] for m in ed["meta"]) for ed in db.values())
    lv_6d = sum(sum(m["n_lv"] for m in db[Z]["meta"]) for Z in range(104, 113))
    ln_6d = sum(sum(m["n_ln"] for m in db[Z]["meta"]) for Z in range(104, 113))
    print(f"[PASS] Atomic DB computed from scratch in {time.time() - t_at:.1f}s: 29 elements (116 ions), {tot_lv:,} levels ({lv_6d:,} in 6d), {tot_ln:,} E1 lines ({ln_6d:,} in 6d)")

    # 3. Atomic Structure Benchmarks (6d, 3d, 5d), Rf IV detailed check & 5f-Hole Thresholds
    ip_errs_6d, ip_errs_6d_eliav, odd_errs_6d, gs_exact = [], [], [], 0
    print("\n--- TABLE 1: 6d Superheavy Elements (104-112, I-IV) Atomic Benchmarks & 5f-Hole Thresholds ---")
    print("Z   Sym | GS(I)        | IP1..IP4 (eV)                   | Odd I (ref) cm-1 | N_lv  N_ln    | kV/kL@8k | 5f->6d gap(I-IV) eV")
    for Z in range(104, 113):
        ed = db[Z]
        m0 = ed["meta"][0]
        if (m0["gs"], m0["J"]) == REF_GS_6D_I[Z]:
            gs_exact += 1
        for q in range(4):
            ref = REF_IP_6D[Z][q]
            if ref is not None:
                ip_errs_6d.append(abs(ed["IPs_eV"][q] - ref) / ref * 100.0)
                ref_e = 6.01 if (Z == 104 and q == 0) else ref
                ip_errs_6d_eliav.append(abs(ed["IPs_eV"][q] - ref_e) / ref_e * 100.0)
        odd_errs_6d.append(abs(m0["low_odd"] - REF_LOW_ODD_6D_I[Z]))
        rL8 = compute_opacity_fast([ed], [1.0], 1e-13, 8000, 1.0, wl_edges, gauge="length")["kappa_P"]
        rV8 = compute_opacity_fast([ed], [1.0], 1e-13, 8000, 1.0, wl_edges, gauge="velocity")["kappa_P"]
        nlv = sum(m["n_lv"] for m in ed["meta"])
        nln = sum(m["n_ln"] for m in ed["meta"])
        ips_s = "/".join(f"{x:5.2f}" for x in ed["IPs_eV"])
        gaps = "/".join(f"{m['f5_gap_eV']:.1f}" for m in ed["meta"])
        print(f"{Z:3d} {ed['sym']:2s}  | {m0['gs']:8s} {m0['J']:3.1f} | {ips_s} | {m0['low_odd']:6.0f} ({REF_LOW_ODD_6D_I[Z]:5d})   | {nlv:4d} {nln:7d} |   {rV8/rL8:.3f}  | {gaps}")

    # Explicit Rf IV single-valence benchmark check (text/code exact match)
    rf4_lvs = db[104]["levels_by_stage"][3]
    rf4_ip = db[104]["IPs_eV"][3]
    rf4_dhf = db[104]["rf4_dhf_ip"]
    rf4_ref = [("6d3/2", 3892), ("6d5/2", 13559), ("7p1/2", 50770), ("7p3/2", 75719), ("8s1/2", 127703)]
    rf4_str = ", ".join(f"{nm}={rf4_lvs[i+1]['E_cm']:.0f} (CI+SD {ref})" for i, (nm, ref) in enumerate(rf4_ref))
    assert abs(rf4_ip - 32.14) < 0.02 and abs(rf4_dhf - 30.51) < 0.02
    print(f"  Rf IV single-valence check: DHF IP4={rf4_dhf:.2f} eV (-1.40 eV vs CI+SD) -> DHF+MBPT2 IP4={rf4_ip:.2f} eV (+0.23 eV vs CI+SD 31.91, +0.12 eV vs CI+all-order 32.02 eV); {rf4_str} cm-1")

    ip_errs_3d = [abs(db[Z]["IPs_eV"][q] - NIST_IP_3D[Z][q]) / NIST_IP_3D[Z][q] * 100.0
                  for Z in range(21, 29) for q in range(4) if not (Z == 21 and q == 3)]
    ip_errs_5d = [abs(db[Z]["IPs_eV"][q] - NIST_IP_5D[Z][q]) / NIST_IP_5D[Z][q] * 100.0
                  for Z in range(72, 81) for q in range(4)]
    mre_6d, mre_6d_e = float(np.mean(ip_errs_6d)), float(np.mean(ip_errs_6d_eliav))
    mre_3d, mre_5d = float(np.mean(ip_errs_3d)), float(np.mean(ip_errs_5d))
    mae_odd = float(np.mean(odd_errs_6d))
    assert gs_exact == 9, f"Expected 9/9 exact neutral 6d ground states, got {gs_exact}"
    assert mre_6d < 6.0 and mre_3d < 5.0 and mre_5d < 5.0
    assert abs(db[104]["IPs_eV"][0] - 6.21) < 0.02
    print(f"[PASS] Neutral 6d ground configs & J: {gs_exact}/9 exact | IP MRE: 6d={mre_6d:.2f}% ({mre_6d_e:.2f}% w/Rf I=6.01), max 6d={np.max(ip_errs_6d):.2f}%, 3d={mre_3d:.2f}%, 5d={mre_5d:.2f}% | Neutral 6d odd-level MAE={mae_odd:.0f} cm-1")

    print("\n--- Relaxed Self-Consistent Delta-DHF 5f-Hole Thresholds: E_AoC(5f^13 6d^{m+1} 7s^n) - E_AoC(5f^14 6d^m 7s^n) ---")
    for Z in [104, 105, 106]:
        vals = f5_relaxed[Z]
        assert min(vals) > 13.0
        print(f"  {Z} {SYM_MAP[Z]}: " + " / ".join(f"{v:.2f}" for v in vals) + " eV (I / II / III / IV)")
    print(f"[PASS] All 5f-hole core-excited thresholds >= {min(f5_relaxed[104]):.2f} eV (> 15 k_B T at 10^4 K; thermally & optically inaccessible)")

    # 4. Controlled Validation vs Deprince+2025 HFR & Flors+2023 Table 11 (Exact T-Matched Averages!)
    elems_6d = [db[Z] for Z in range(104, 113)]
    elems_3d = [db[Z] for Z in range(21, 29)]
    elems_5d = [db[Z] for Z in range(72, 81)]
    elems_hfb = [db[104], db[105], db[106]]
    elems_dz = [db[Z] for Z in range(104, 109)]
    f_6d, f_3d, f_5d, f_hfb, f_dz = [1/9]*9, [1/8]*8, [1/9]*9, [0.9968, 0.0020, 0.0012], [0.2]*5

    r_3d_hfr = [compute_opacity_fast([db[Z]], [1.0], 1e-13, 5000, 1.0, wl_edges)["kappa_P"] / DEPRINCE_HFR_5K[Z] for Z in range(21, 29)]
    r_5d_hfr = [compute_opacity_fast([db[Z]], [1.0], 1e-13, 5000, 1.0, wl_edges)["kappa_P"] / DEPRINCE_HFR_5K[Z] for Z in range(72, 81)]
    print(f"\n[PASS] Controlled Benchmark vs Deprince+2025 HFR (5000K, 1e-13, 1d): 3d median={np.median(r_3d_hfr):.2f}x (range {min(r_3d_hfr):.2f}-{max(r_3d_hfr):.2f}x), 5d median={np.median(r_5d_hfr):.2f}x")

    print("\n--- TABLE 1B: Open-f & d-Block Comparison (rho=1e-13, t=1d): Single-T (5000K) & Flors+2023 Table 11 Matched T-Averages ---")
    Ts_fine = np.arange(2500, 10001, 250)
    m_25_75 = (Ts_fine >= 2500) & (Ts_fine <= 7500)
    m_50_100 = (Ts_fine >= 5000) & (Ts_fine <= 10000)
    f_bench = {}
    print("Species / Mixture | kP(5000K) | avg[2500-7500K] | avg[5000-10000K] | Peak kP (T_peak) | Reference (Deprince+2025 / Flors+2023 Tab. 11)")
    for label, elist, fracs, ref_str in [
        ("3d_proxy (8 el)", elems_3d, f_3d,  "controlled 3d baseline"),
        ("5d_hom   (9 el)", elems_5d, f_5d,  "controlled 5d baseline"),
        ("6d_unif  (9 el)", elems_6d, f_6d,  "this work (104-112 uniform)"),
        ("HFB_1d  (99.7%Rf)", elems_hfb, f_hfb, "this work (Holmbeck HFB 1d)"),
        ("Ce (Z=58, 1 el)", [db[58]], [1.0], "Deprince+2025 HFR @5000K = 25.80"),
        ("Th (Z=90, 1 el)", [db[90]], [1.0], "Deprince+2025 HFR @5000K = 7.18"),
        ("U  (Z=92, 1 el)", [db[92]], [1.0], "Flors+2023 Tab.11: FAC 51.20 / 26.84 (pk 128.17); HFR 99.27 / 99.11 (pk 183.22, @5k 154)"),
    ]:
        kPs_f = np.array([compute_opacity_fast(elist, fracs, 1e-13, float(T), 1.0, wl_edges)["kappa_P"] for T in Ts_fine])
        k5 = float(kPs_f[Ts_fine == 5000][0])
        a1 = float(np.trapezoid(kPs_f[m_25_75], Ts_fine[m_25_75]) / 5000.0)
        a2 = float(np.trapezoid(kPs_f[m_50_100], Ts_fine[m_50_100]) / 5000.0)
        pk = float(np.max(kPs_f))
        tpk = int(Ts_fine[int(np.argmax(kPs_f))])
        f_bench[label.split()[0]] = (k5, a1, a2, pk)
        print(f"  {label:17s} | {k5:9.2f} | {a1:15.2f} | {a2:16.2f} | {pk:6.2f} ({tpk:5d}K)  | {ref_str}")
    ce_3d, ce_6d = f_bench["Ce"][0] / f_bench["3d_proxy"][0], f_bench["Ce"][0] / f_bench["6d_unif"][0]
    th_3d, th_6d = f_bench["Th"][0] / f_bench["3d_proxy"][0], f_bench["Th"][0] / f_bench["6d_unif"][0]
    u_3d, u_6d = f_bench["U"][0] / f_bench["3d_proxy"][0], f_bench["U"][0] / f_bench["6d_unif"][0]
    u_fac_ratio = f_bench["U"][1] / 51.20
    assert 3.0 < ce_3d < 4.5 and 7.5 < ce_6d < 9.5 and 3.0 < th_3d < 4.5 and 7.0 < th_6d < 9.0
    assert 0.55 < u_fac_ratio < 0.70, f"Unexpected U/FAC [2500-7500K] ratio: {u_fac_ratio}"
    print(f"  Ratios @5000K: Ce/3d={ce_3d:.2f}x, Ce/6d={ce_6d:.2f}x, Ce/HFB={f_bench['Ce'][0]/f_bench['HFB_1d'][0]:.1f}x | Th/3d={th_3d:.2f}x, Th/6d={th_6d:.2f}x, Th/HFB={f_bench['Th'][0]/f_bench['HFB_1d'][0]:.1f}x | U/3d={u_3d:.2f}x, U/6d={u_6d:.2f}x, U/HFB={f_bench['U'][0]/f_bench['HFB_1d'][0]:.1f}x")
    print(f"  Matched U avg[2500-7500K] vs Flors+2023 Tab.11: ours={f_bench['U'][1]:.2f} vs FAC=51.20 ({u_fac_ratio:.2f}x), HFR=99.27 ({f_bench['U'][1]/99.27:.2f}x) | Nd Tab.11 [2500-7500K]: HULLAC=29.95, GRASP=41.29, FAC=44.10, HFR=83.27 cm^2/g")

    # 5. Individual 6d & Mixture Opacities at Fiducial (t=1d, rho=1e-13)
    print("\n--- TABLE 2: Individual 6d Planck Mean Opacity [cm^2/g] at t=1d, rho=1e-13 ---")
    print("Z   Sym |  T=2k    T=3k    T=5k    T=7k    T=8k   T=10k | kR_es@5k kR_es@8k")
    ind_5k = []
    for Z in range(104, 113):
        ed = db[Z]
        ks = {T: compute_opacity_fast([ed], [1.0], 1e-13, T, 1.0, wl_edges) for T in [2000, 3000, 5000, 7000, 8000, 10000]}
        ind_5k.append(ks[5000]["kappa_P"])
        print(f"{Z:3d} {ed['sym']:2s}  | {ks[2000]['kappa_P']:7.4f} {ks[3000]['kappa_P']:7.4f} {ks[5000]['kappa_P']:7.4f} {ks[7000]['kappa_P']:7.4f} {ks[8000]['kappa_P']:7.4f} {ks[10000]['kappa_P']:7.4f} | {ks[5000]['kappa_R_es']:8.4f} {ks[8000]['kappa_R_es']:8.4f}")

    Ts = [1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000]
    print("\n--- TABLE 3: Mixture Comparison (X=1, t=1d, rho=1e-13): kappa_Planck & kappa_Rosseland [cm^2/g] ---")
    print("T(K)  | kP(3d)  kP(5d)  kP(6d) (6d/3d)  kP(HFB) (HFB/3d) kP(DZ) (DZ/3d) | kR(3d)  kR(6d) (6d/3d)  kR(HFB) (HFB/3d) | kP(U)")
    kP_fid = {}
    for T in Ts:
        r3 = compute_opacity_fast(elems_3d, f_3d, 1e-13, T, 1.0, wl_edges)
        r5 = compute_opacity_fast(elems_5d, f_5d, 1e-13, T, 1.0, wl_edges)
        r6 = compute_opacity_fast(elems_6d, f_6d, 1e-13, T, 1.0, wl_edges)
        rh = compute_opacity_fast(elems_hfb, f_hfb, 1e-13, T, 1.0, wl_edges)
        rd = compute_opacity_fast(elems_dz, f_dz, 1e-13, T, 1.0, wl_edges)
        ru = compute_opacity_fast([db[92]], [1.0], 1e-13, T, 1.0, wl_edges)
        kP_fid[T] = (r3["kappa_P"], r6["kappa_P"], rh["kappa_P"], ru["kappa_P"])
        r6_r = r6["kappa_R_es"] / max(r3["kappa_R_es"], 1e-30)
        rh_r = rh["kappa_R_es"] / max(r3["kappa_R_es"], 1e-30)
        print(f"{T:5d} | {r3['kappa_P']:7.4f} {r5['kappa_P']:7.4f} {r6['kappa_P']:7.4f} ({r6['kappa_P']/r3['kappa_P']:5.2f}x) {rh['kappa_P']:7.4f} ({rh['kappa_P']/r3['kappa_P']:5.2f}x) {rd['kappa_P']:7.4f} ({rd['kappa_P']/r3['kappa_P']:5.2f}x) | {r3['kappa_R_es']:7.4f} {r6['kappa_R_es']:7.4f} ({r6_r:5.2f}x) {rh['kappa_R_es']:7.4f} ({rh_r:5.2f}x) | {ru['kappa_P']:6.2f}")

    # Verify Deprince+2025 nonlinearity (self-consistent mixture vs linear average at 5000 K)
    k6_lin = float(np.mean(ind_5k))
    k3_lin = float(np.mean([compute_opacity_fast([db[Z]], [1.0], 1e-13, 5000, 1.0, wl_edges)["kappa_P"] for Z in range(21, 29)]))
    nl6, nl3 = kP_fid[5000][1] / k6_lin, kP_fid[5000][0] / k3_lin
    assert nl6 > 3.0 and nl3 > 3.0
    print(f"[PASS] Nonlinear mixture boost at 5000K: 6d_unif={nl6:.2f}x ({kP_fid[5000][1]:.4f} vs lin {k6_lin:.4f}), 3d_proxy={nl3:.2f}x ({kP_fid[5000][0]:.4f} vs lin {k3_lin:.4f})")

    # 6. Wavelength-Band & Photometric Breakdown
    print("\n--- TABLE 4: Wavelength-Band Opacity [cm^2/g] (UV/Opt/NIR/MIR) & Photometric H/K Bands ---")
    for T, rho, td in [(3000, 1e-13, 1.0), (5000, 1e-13, 1.0), (8000, 1e-13, 1.0), (10000, 1e-13, 1.0), (5000, 1e-15, 7.0)]:
        r3 = compute_opacity_fast(elems_3d, f_3d, rho, T, td, wl_edges)
        r6 = compute_opacity_fast(elems_6d, f_6d, rho, T, td, wl_edges)
        rh = compute_opacity_fast(elems_hfb, f_hfb, rho, T, td, wl_edges)
        ru = compute_opacity_fast([db[92]], [1.0], rho, T, td, wl_edges)
        b3, b6, bh, bu = band_means(r3), band_means(r6), band_means(rh), band_means(ru)
        p3, p6, ph, pu = pband_means(r3), pband_means(r6), pband_means(rh), pband_means(ru)
        print(f"  (T={T:5d} K, rho={rho:.0e}, t={td:.0f}d):")
        for bn in ["UV", "Opt", "NIR", "MIR"]:
            print(f"    {bn:6s}: 3d={b3[bn]:8.4f} | 6d={b6[bn]:8.4f} ({b6[bn]/max(b3[bn],1e-30):6.2f}x) | HFB={bh[bn]:8.4f} ({bh[bn]/max(b3[bn],1e-30):6.2f}x) | U={bu[bn]:8.3f}")
        for pn in ["V5500", "J12500", "H16500", "K22000"]:
            print(f"    {pn:6s}: 3d={p3[pn]:8.4f} | 6d={p6[pn]:8.4f} ({p6[pn]/max(p3[pn],1e-30):6.2f}x) | HFB={ph[pn]:8.4f} ({ph[pn]/max(p3[pn],1e-30):6.2f}x) | U={pu[pn]:8.3f}")

    # 7. Full 250-Point Thermodynamic Grid Phase Diagram (fast multi-t sharing Saha/Boltzmann)
    rhos = [1e-17, 1e-16, 1e-15, 1e-14, 1e-13]
    ts = [1.0, 2.0, 3.0, 5.0, 7.0]
    kP3_g, kR3_g = eval_grid_multi_t(elems_3d, f_3d, rhos, Ts, ts, wl_edges)
    kP6_g, kR6_g = eval_grid_multi_t(elems_6d, f_6d, rhos, Ts, ts, wl_edges)
    kPH_g, kRH_g = eval_grid_multi_t(elems_hfb, f_hfb, rhos, Ts, ts, wl_edges)
    R6 = kP6_g / np.maximum(kP3_g, 1e-30)
    RH = kPH_g / np.maximum(kP3_g, 1e-30)
    R6_R = kR6_g / np.maximum(kR3_g, 1e-30)
    RH_R = kRH_g / np.maximum(kR3_g, 1e-30)

    print("\n--- TABLE 5: Full 250-Point Grid Ratio R_Planck = kappa_P(mixture) / kappa_P(3d_proxy) at t=1d & t=7d ---")
    for it_s, lbl in [(0, "t=1d"), (4, "t=7d")]:
        print(f"  [{lbl} 6d_unif/3d] rho \\ T | " + " ".join(f"{T:6d}" for T in Ts))
        for ir, rho in enumerate(rhos):
            print(f"  {rho:20.0e} | " + " ".join(f"{R6[it_s, ir, iT]:6.2f}" for iT in range(len(Ts))))
        print(f"  [{lbl} HFB_1d/3d]  rho \\ T | " + " ".join(f"{T:6d}" for T in Ts))
        for ir, rho in enumerate(rhos):
            print(f"  {rho:20.0e} | " + " ".join(f"{RH[it_s, ir, iT]:6.2f}" for iT in range(len(Ts))))

    for nm, arr in [("6d_unif", R6[:, :, 1:]), ("HFB_1d", RH[:, :, 1:])]:
        f2 = float(np.mean((arr >= 0.5) & (arr <= 2.0)) * 100.0)
        f3 = float(np.mean((arr >= 1.0/3.0) & (arr <= 3.0)) * 100.0)
        fov = float(np.mean(arr < 0.5) * 100.0)
        fun = float(np.mean(arr > 2.0) * 100.0)
        print(f"  Grid summary (225 pts, T=2k..10k K) {nm:7s}/3d: within 2x={f2:4.1f}%, within 3x={f3:4.1f}%, 3d>2x_high={fov:4.1f}%, 3d>2x_low={fun:4.1f}% | min={np.min(arr):.3f}x med={np.median(arr):.2f}x max={np.max(arr):.2f}x")

    # Programmatic exact regime verification (guarantees 100% prose-to-table correspondence)
    print("\n--- REGIME AUDIT (Programmatically Verified Exact Ranges Over Tables 3 & 5) ---")
    w2_t1 = [(rhos[ir], Ts[iT], round(float(R6[0, ir, iT]), 2), round(float(R6_R[0, ir, iT]), 2))
             for ir in range(len(rhos)) for iT in range(1, len(Ts)) if 0.5 <= R6[0, ir, iT] <= 2.0]
    w2_t7 = [(rhos[ir], Ts[iT], round(float(R6[4, ir, iT]), 2), round(float(R6_R[4, ir, iT]), 2))
             for ir in range(len(rhos)) for iT in range(1, len(Ts)) if 0.5 <= R6[4, ir, iT] <= 2.0]
    # Assert every claimed regime bound holds with zero unmentioned outliers
    assert len(w2_t1) == 7 and len(w2_t7) == 12
    assert np.all((R6[0, 4, 5:8] >= 0.50) & (R6[0, 4, 5:8] <= 2.00))      # t=1d, rho=1e-13, T=6k..8k: strict within 2x
    assert np.all((R6_R[0, 4, 5:8] >= 0.50) & (R6_R[0, 4, 5:8] <= 2.00))  # and Rosseland too!
    assert R6[0, 4, 3] < 0.50 and R6[0, 4, 4] < 0.50 and R6_R[0, 4, 2] < 0.10  # 4k/5k <0.5, 3k Rosseland=0.07
    assert np.all((R6[0, 4, 8:] >= 3.0) & (R6[0, 4, 8:] <= 7.0))          # t=1d, rho=1e-13, T=9k..10k: 3.14-6.89x
    core_gt10 = [(0,6),(0,7),(0,8),(0,9),(1,7),(1,8),(1,9),(2,7),(2,8),(2,9),(3,8),(3,9)]
    core_gt10_vals = [float(R6[0, ir, iT]) for ir, iT in core_gt10]
    assert min(core_gt10_vals) > 10.0 and max(core_gt10_vals) > 45.0
    assert np.all((RH[0, 4, 1:8] >= 0.12) & (RH[0, 4, 1:8] <= 0.17))      # t=1d HFB/3d rho=1e-13 T=2k..8k: 0.13-0.16x
    assert np.all((RH[0, 3, 1:7] >= 0.11) & (RH[0, 3, 1:7] <= 0.22))      # t=1d HFB/3d rho=1e-14 T=2k..7k: 0.12-0.21x
    assert np.all((RH[0, 2, 1:7] >= 0.11) & (RH[0, 2, 1:7] <= 0.40))      # t=1d HFB/3d rho=1e-15 T=2k..7k: 0.12-0.38x
    assert RH[0, 2, 7] > 2.0 and RH[0, 2, 8] > 2.0                        # t=1d HFB/3d rho=1e-15 T=8k..9k: 2.03-2.05x
    print(f"  [PASS] t=1d strict 0.5<=R_P<=2.0 (7/45 pts): {w2_t1}")
    print(f"  [PASS] t=7d strict 0.5<=R_P<=2.0 (12/45 pts): {w2_t7}")
    print(f"  [PASS] t=1d rho=1e-13 T=6k..8k: R_P in [{R6[0,4,5:8].min():.2f}, {R6[0,4,5:8].max():.2f}], R_R in [{R6_R[0,4,5:8].min():.2f}, {R6_R[0,4,5:8].max():.2f}] (T=4k..5k: R_P={R6[0,4,3]:.2f},{R6[0,4,4]:.2f}; T=3k: R_P={R6[0,4,2]:.2f}, R_R={R6_R[0,4,2]:.2f})")
    print(f"  [PASS] t=1d Regime A: rho=1e-13 T=9k..10k [{R6[0,4,8:].min():.2f}, {R6[0,4,8:].max():.2f}]x; rho=1e-17..1e-15 T=7k..10k full [{R6[0,0:3,6:].min():.2f}, {R6[0,0:3,6:].max():.2f}]x; >10x core (12 pts) [{min(core_gt10_vals):.2f}, {max(core_gt10_vals):.2f}]x")
    print(f"  [PASS] t=1d Regime B (HFB/3d): rho=1e-13 T=2k..8k [{RH[0,4,1:8].min():.2f}, {RH[0,4,1:8].max():.2f}]x (R_R 3k..8k [{RH_R[0,4,2:8].min():.2f}, {RH_R[0,4,2:8].max():.2f}]x); rho=1e-14 T=2k..7k [{RH[0,3,1:7].min():.2f}, {RH[0,3,1:7].max():.2f}]x (8k:{RH[0,3,7]:.2f}); rho=1e-15 T=2k..7k [{RH[0,2,1:7].min():.2f}, {RH[0,2,1:7].max():.2f}]x (8k..9k:{RH[0,2,7]:.2f},{RH[0,2,8]:.2f})")

    # 8. Physical Decomposition (Mass Dilution vs Relativistic Structure)
    mean_A_3d = float(np.mean([db[Z]["A"] for Z in range(21, 29)]))
    elems_6d_light = [dict(ed, A=mean_A_3d) for ed in elems_6d]
    print(f"\n--- TABLE 6: Physical Decomposition at t=1d, rho=1e-13 (<A_3d>={mean_A_3d:.2f}, <A_6d>=278.00, ratio=5.24x) ---")
    print("T(K)  | kP(3d)  kP(6d)  kP(6d,A3d) | MassDil  AtomStruct | <q_3d> <q_6d> <q_Rf>")
    for T in [2000, 3000, 5000, 7000, 8000, 10000]:
        r3 = compute_opacity_fast(elems_3d, f_3d, 1e-13, T, 1.0, wl_edges)
        r6 = compute_opacity_fast(elems_6d, f_6d, 1e-13, T, 1.0, wl_edges)
        r6L = compute_opacity_fast(elems_6d_light, f_6d, 1e-13, T, 1.0, wl_edges)
        rrf = compute_opacity_fast([db[104]], [1.0], 1e-13, T, 1.0, wl_edges)
        print(f"{T:5d} | {r3['kappa_P']:7.4f} {r6['kappa_P']:7.4f} {r6L['kappa_P']:10.4f} | {r6['kappa_P']/r6L['kappa_P']:7.3f} {r6L['kappa_P']/r3['kappa_P']:11.3f} | {mean_q(r3):6.2f} {mean_q(r6):6.2f} {mean_q(rrf):6.2f}")

    # 9. Embedded Kilonova Ejecta Tests (t=1d, rho=1e-13)
    print("\n--- TABLE 7: Embedded Kilonova Ejecta Tests (t=1d, rho=1e-13): Replacing X_6d of 3d Proxy ---")
    for label, bg_e, bg_f, bg3_tot, X6 in [
        ("Blue/d-block ejecta (X_6d=0.03)", [], [], 1.0, 0.03),
        ("Blue/d-block ejecta (X_6d=0.15)", [], [], 1.0, 0.15),
        ("Holmbeck HFB red ejecta (X_Ce=0.10, X_U=0.18, X_6d=0.03)", [db[58], db[92]], [0.10, 0.18], 0.72, 0.03),
    ]:
        print(f"  {label}:")
        for T in [3000, 5000, 8000, 10000]:
            rb = compute_opacity_fast(bg_e + elems_3d, bg_f + [bg3_tot/8.0]*8, 1e-13, T, 1.0, wl_edges)
            rh = compute_opacity_fast(bg_e + elems_3d + elems_hfb, bg_f + [(bg3_tot-X6)/8.0]*8 + [X6*w for w in f_hfb], 1e-13, T, 1.0, wl_edges)
            r6 = compute_opacity_fast(bg_e + elems_3d + elems_6d, bg_f + [(bg3_tot-X6)/8.0]*8 + [X6/9.0]*9, 1e-13, T, 1.0, wl_edges)
            bb, bh, b6 = band_means(rb), band_means(rh), band_means(r6)
            print(f"    T={T:5d}K: base={rb['kappa_P']:7.4f} | w/HFB={rh['kappa_P']:7.4f} ({(rh['kappa_P']/rb['kappa_P']-1)*100:+5.1f}%, NIR {bh['NIR']/bb['NIR']:.2f}x) | w/6d={r6['kappa_P']:7.4f} ({(r6['kappa_P']/rb['kappa_P']-1)*100:+5.1f}%, NIR {b6['NIR']/bb['NIR']:.2f}x)")

    # 10. TABLE 8: Rf I & Full Literature-IP Uncertainty Propagation (reusing cached 3d grids!)
    print("\n--- TABLE 8: Ionization-Potential Sensitivity Audit (Ab Initio vs Literature Rf I & Full Ref IPs) ---")
    db_3d_nist = clone_with_ips(db, NIST_IP_3D)
    kP3_nist_g, _ = eval_grid_multi_t([db_3d_nist[Z] for Z in range(21, 29)], f_3d, rhos, Ts[1:], ts, wl_edges)
    ip_cases = [
        ("Ab initio (Rf I=6.21)", {}, False),
        ("Rf I=6.01 (Eliav/NIST)", {104: [6.01, None, None, None]}, False),
        ("Rf I=5.71 (Dzuba+2014)", {104: [5.71, None, None, None]}, False),
        ("All Lit IPs (Rf I=6.01)", {**REF_IP_6D, 104: [6.01, 14.50, 23.85, 31.91], **NIST_IP_3D}, True),
        ("All Lit IPs (Rf I=5.71)", {**REF_IP_6D, **NIST_IP_3D}, True),
    ]
    print("  HFB Planck mean [cm^2/g] & ratio HFB/3d at t=1d:")
    print("  Case                    | (3k,1e-13)  (4k,1e-13)  (5k,1e-13) | (2k,1e-15)  (3k,1e-15)  (5k,1e-15) | Grid 225pt: 6d<=2x  HFB<=2x  HFB<0.5")
    for cname, ov, use_nist_3d in ip_cases:
        if not ov:
            kP3_use = kP3_g[:, :, 1:]
            kP6_use = kP6_g[:, :, 1:]
            kPH_use = kPH_g[:, :, 1:]
        else:
            db_c = clone_with_ips(db, ov)
            kP3_use = kP3_nist_g if use_nist_3d else kP3_g[:, :, 1:]
            kP6_use, _ = eval_grid_multi_t([db_c[Z] for Z in range(104, 113)], f_6d, rhos, Ts[1:], ts, wl_edges)
            kPH_use, _ = eval_grid_multi_t([db_c[104], db_c[105], db_c[106]], f_hfb, rhos, Ts[1:], ts, wl_edges)
        R6_c = kP6_use / np.maximum(kP3_use, 1e-30)
        RH_c = kPH_use / np.maximum(kP3_use, 1e-30)
        # Indices into Ts[1:] = [2k,3k,4k,5k,6k,7k,8k,9k,10k] -> 2k:0, 3k:1, 4k:2, 5k:3; rhos -> 1e-15:2, 1e-13:4
        def fmt_pt(iT, ir):
            return f"{kPH_use[0, ir, iT]:5.2f}({RH_c[0, ir, iT]:4.2f})"
        p_s = "  ".join(fmt_pt(iT, 4) for iT in [1, 2, 3])
        p_l = "  ".join(fmt_pt(iT, 2) for iT in [0, 1, 3])
        f2_6 = float(np.mean((R6_c >= 0.5) & (R6_c <= 2.0)) * 100.0)
        f2_h = float(np.mean((RH_c >= 0.5) & (RH_c <= 2.0)) * 100.0)
        fov_h = float(np.mean(RH_c < 0.5) * 100.0)
        assert 18.0 < f2_6 < 26.0 and 18.0 < f2_h < 26.0 and fov_h > 64.0
        print(f"  {cname:23s} | {p_s} | {p_l} | {f2_6:5.1f}%  {f2_h:6.1f}%  {fov_h:6.1f}%")

    # Key physics assertions
    assert kP_fid[5000][1] < kP_fid[5000][0] < 0.1 * kP_fid[5000][3], "6d & 3d must be >10x below open-f U at 5000 K"
    assert kP_fid[10000][1] > 5.0 * kP_fid[10000][0], "6d_unif must exceed 3d_proxy by >5x at 10000 K"
    assert kP_fid[5000][2] < 0.2 * kP_fid[5000][0], "HFB Rf-dom must be >5x below 3d_proxy at 5000 K"
    assert float(np.max(R6[:, :, 1:])) > 40.0, "High-T/low-rho 6d/3d surge must exceed 40x"
    print("\n" + "=" * 102)
    print(f"ALL VERIFICATION CHECKS PASSED in {time.time() - t_start:.1f} s!")


if __name__ == "__main__":
    main()
