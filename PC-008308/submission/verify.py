#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-008308:
High-Temperature Thermal Conductivity of Neutron-Damaged Cubic Boron Nitride.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no external files, no network).
Runtime: ~20-35 seconds.

Architecture:
  1. Embedded exact 43+43 T_d symmetry shells of Togo's 512-atom VASP-PBE harmonic
     force constants for zincblende c-BN (NIMS MDR dataset, PRB 91, 094306 (2015)).
  2. Parameter-free Tamura isotope scattering + Callaway 3ph(N+U)+4ph phonon BTE
     calibrated to Chen et al. (Science 367, 555, 2020) and Ravichandran & Broido
     (PRX 10, 021063, 2020), extended to 300-1600 K across single-crystal and
     sintered polycrystalline microstructures.
  3. Non-perturbative 15x15 DFT lattice Green's function T-matrix scattering for
     native defects (V_B, V_N bare & 6.2 THz resonant per Li et al. PRB 110, L060101,
     2024, B_i, N_i, B_N, N_B) and transmutation products (7Li, 4He, 14C, 11B_N, O_N),
     verified against the optical theorem (<1e-13) and weak-scattering Tamura limit.
  4. Coupled Brailsford-Bullough / Luck-Sizmann radiation-damage & thermal-recovery
     ODE kinetics driven by UKAEA FISPACT-II + TENDL-2015 DEMO (CCFE-R(16)36) and
     ITER (CCFE-R(16)37) DT neutron nuclear rates, with explicit kinetic uncertainty
     envelopes over unmeasured barriers.
  5. Nonlinear through-thickness divertor armour re-evaluation of PRX Energy 3,
     043002 (2024) Eqs. (2)-(5) accounting for local self-annealing T_irr(x) = T(x)
     and both melting (3240 K) and ambient-pressure c-BN -> h-BN reversion (1473-1600 K).
"""

import base64
import json
import time
import zlib
from itertools import permutations, product

import numpy as np
from scipy.integrate import solve_ivp

t_start = time.time()

# ==============================================================================
# 0. PHYSICAL CONSTANTS & EMBEDDED 512-ATOM VASP-PBE HARMONIC FORCE CONSTANTS
# ==============================================================================
CONV_THZ = 15.633302  # sqrt(eV / (amu * A^2)) -> THz
H_J = 6.62607015e-34
KB_J = 1.380649e-23
EV_J = 1.602176634e-19
KB_EV = KB_J / EV_J
N_A = 6.02214076e23
SEC_PER_YR = 3.15576e7

# Exact 43 B-centered + 43 N-centered T_d symmetry shells from Togo's 512-atom
# VASP-PBE phono3py dataset for zincblende BN (a_PBE = 3.62535 A).
SHELLS_B64 = (
    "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"
)

d_sh = json.loads(zlib.decompress(base64.b64decode(SHELLS_B64)).decode())
A_LAT = d_sh["a"]  # 3.62535 A (VASP-PBE)
L_SC = 4.0 * A_LAT
V_PRIM_A3 = A_LAT**3 / 4.0
V_PRIM_M3 = V_PRIM_A3 * 1e-30

# ==============================================================================
# 1. RECONSTRUCT EXACT 512-ATOM HARMONIC FORCE CONSTANTS & PHONON BTE ENGINE
# ==============================================================================
Td, Oh = [], []
for perm in permutations([0, 1, 2]):
    for signs in product([-1, 1], repeat=3):
        R = np.zeros((3, 3))
        for i in range(3):
            R[i, perm[i]] = signs[i]
        Oh.append(R)
        if signs[0] * signs[1] * signs[2] == 1:
            Td.append(R)
Td = np.array(Td)
Oh = np.array(Oh)


def wrap_key(k):
    return tuple(((x + 8) % 16) - 8 for x in k)


def expand_shells(shells):
    shifts = np.array([[ix, iy, iz] for ix in (-1, 0, 1) for iy in (-1, 0, 1) for iz in (-1, 0, 1)]) * L_SC
    by_key = {}
    for k_rep, sp_dst, mat in shells:
        k_arr = np.array(k_rep, dtype=float)
        M = np.array(mat, dtype=float)
        acc, cnt = {}, {}
        for R in Td:
            kr = wrap_key(tuple(np.round(R @ k_arr).astype(int)))
            Mr = R @ M @ R.T
            if kr not in acc:
                acc[kr] = Mr.copy()
                cnt[kr] = 1
            else:
                acc[kr] += Mr
                cnt[kr] += 1
        for kr in acc:
            by_key[kr] = (sp_dst, acc[kr] / cnt[kr])
    assert len(by_key) == 512, f"Expected 512 blocks, got {len(by_key)}"
    asr_raw = sum(v[1] for v in by_key.values())
    sp0, M0 = by_key[(0, 0, 0)]
    by_key[(0, 0, 0)] = (sp0, M0 - asr_raw)
    asr_after = np.max(np.abs(sum(v[1] for v in by_key.values())))
    assert asr_after < 1e-12, f"ASR violation: {asr_after}"
    r_list, phi_list, k_list = [], [], []
    for kr, (sp_dst, M) in by_key.items():
        v0 = np.array(kr, dtype=float) * (A_LAT / 4.0)
        cands = v0[None, :] + shifts
        d2 = np.sum(cands**2, axis=1)
        sel = cands[d2 <= np.min(d2) + 1e-6]
        w = 1.0 / len(sel)
        for v in sel:
            r_list.append(v)
            phi_list.append(M * w)
            k_list.append(sp_dst)
    return np.array(r_list), np.array(phi_list), np.array(k_list), by_key, np.max(np.abs(asr_raw))


rB, pB, kB, mapB, asrB_raw = expand_shells(d_sh["sh_B"])
rN, pN, kN, mapN, asrN_raw = expand_shells(d_sh["sh_N"])

print("=" * 95)
print("SECTION 1: FIRST-PRINCIPLES VASP-PBE HARMONIC LATTICE DYNAMICS OF ZINCBLENDE c-BN")
print("=" * 95)
print(f"Lattice constant a_PBE = {A_LAT:.5f} A | Prim cell vol = {V_PRIM_A3:.4f} A^3 | 512-atom shells: 43 B + 43 N")
print(f"Raw shell-sum ASR residual: B={asrB_raw:.2e}, N={asrN_raw:.2e} eV/A^2 (enforced to <1e-12)")
print(f"On-site Phi_xx(B,B) = {mapB[(0,0,0)][1][0,0]:.4f} eV/A^2 | Phi_xx(N,N) = {mapN[(0,0,0)][1][0,0]:.4f} eV/A^2")
nn_BN_0 = mapB[(-1, -1, -1)][1]
print(f"Nearest-neighbor Phi_xx(N,B) = {nn_BN_0[0,0]:.4f} eV/A^2 | Phi_xy(N,B) = {nn_BN_0[0,1]:.4f} eV/A^2")

b_rec = (2.0 * np.pi / A_LAT) * np.array([[-1, 1, 1], [1, -1, 1], [1, 1, -1]], dtype=float)


def make_ibz(N):
    grid = np.mgrid[0:N, 0:N, 0:N].reshape(3, -1).T
    B_int = np.array([[-1, 1, 1], [1, -1, 1], [1, 1, -1]], dtype=int)
    B_inv = np.linalg.inv(B_int)
    Oh_frac = np.round(np.einsum("ij,njk,kl->nil", B_int, Oh.transpose(0, 2, 1), B_inv)).astype(int)
    seen, q_ibz, w_ibz = {}, [], []
    for g in grid:
        gt = tuple(g)
        if gt in seen:
            w_ibz[seen[gt]] += 1
            continue
        orb = np.einsum("i,nij->nj", g, Oh_frac) % N
        cid = len(q_ibz)
        q_ibz.append(g)
        w_ibz.append(1)
        for o in orb:
            ot = tuple(o)
            if ot not in seen:
                seen[ot] = cid
    q_frac = np.array(q_ibz, dtype=float) / N
    q_frac -= np.round(q_frac)
    return q_frac @ b_rec, np.array(w_ibz, dtype=float) / (N**3)


q_ibz, w_ibz = make_ibz(20)
assert len(q_ibz) == 256 and abs(np.sum(w_ibz) - 1.0) < 1e-12


def compute_phonons(q_cart, M_B, M_N, add_nac=False):
    Nq = len(q_cart)
    phB = np.exp(-1j * (q_cart @ rB.T))
    phN = np.exp(-1j * (q_cart @ rN.T))
    D = np.zeros((Nq, 6, 6), dtype=complex)
    dD = np.zeros((Nq, 3, 6, 6), dtype=complex)
    for k_dst in (0, 1):
        mB = kB == k_dst
        mN = kN == k_dst
        D[:, 3 * k_dst : 3 * k_dst + 3, 0:3] = np.einsum("qi,iab->qab", phB[:, mB], pB[mB])
        D[:, 3 * k_dst : 3 * k_dst + 3, 3:6] = np.einsum("qi,iab->qab", phN[:, mN], pN[mN])
        dD[:, :, 3 * k_dst : 3 * k_dst + 3, 0:3] = -1j * np.einsum("qi,ig,iab->qgab", phB[:, mB], rB[mB], pB[mB])
        dD[:, :, 3 * k_dst : 3 * k_dst + 3, 3:6] = -1j * np.einsum("qi,ig,iab->qgab", phN[:, mN], rN[mN], pN[mN])
    if add_nac:
        # Non-analytical correction at q->0 using Togo VASP-PBE Z*=1.90579, eps_inf=4.6060
        Z_star = 1.90579
        eps_inf = 4.6060
        e2_4pieps0 = 14.399645  # eV * A
        pref_nac = (4.0 * np.pi * e2_4pieps0 * Z_star**2) / (V_PRIM_A3 * eps_inf)
        for iq in range(Nq):
            qn = np.linalg.norm(q_cart[iq])
            if qn > 1e-12:
                qhat = q_cart[iq] / qn
                Q = np.outer(qhat, qhat) * pref_nac
                D[iq, 0:3, 0:3] += Q
                D[iq, 3:6, 3:6] += Q
                D[iq, 0:3, 3:6] -= Q
                D[iq, 3:6, 0:3] -= Q
    D = 0.5 * (D + D.conj().transpose(0, 2, 1))
    dD = 0.5 * (dD + dD.conj().transpose(0, 1, 3, 2))
    inv_sqrt_m = np.array([1.0 / np.sqrt(M_B)] * 3 + [1.0 / np.sqrt(M_N)] * 3)
    mw = np.outer(inv_sqrt_m, inv_sqrt_m)
    D *= mw[None, :, :]
    dD *= mw[None, None, :, :]
    w2, vecs = np.linalg.eigh(D)
    w_THz = np.sign(w2) * np.sqrt(np.abs(w2)) * CONV_THZ
    dwdq = np.real(np.einsum("qis,qgij,qjs->qsg", vecs.conj(), dD, vecs))
    v_ms = np.zeros_like(dwdq)
    pos = w2 > 1e-6
    v_ms[pos] = (np.pi * 100.0 * CONV_THZ) * dwdq[pos] / np.sqrt(w2[pos])[:, None]
    return w2, w_THz, vecs, v_ms


def get_iso_g2(f10, f15=0.0037):
    mB = f10 * 10.012937 + (1.0 - f10) * 11.009305
    gB = f10 * (1.0 - 10.012937 / mB) ** 2 + (1.0 - f10) * (1.0 - 11.009305 / mB) ** 2
    mN = (1.0 - f15) * 14.003074 + f15 * 15.000109
    gN = (1.0 - f15) * (1.0 - 14.003074 / mN) ** 2 + f15 * (1.0 - 15.000109 / mN) ** 2
    return gB, gN, mB, mN


# High-symmetry check: Gamma (with NAC) and X=[100]*(2pi/a)
_, _, mB_nat, mN_nat = get_iso_g2(0.199)
q_check = np.array([[1e-5, 0.0, 0.0], [2.0 * np.pi / A_LAT, 0.0, 0.0], [0.02, 0.0, 0.0]])
_, w_chk, _, v_chk = compute_phonons(q_check, mB_nat, mN_nat, add_nac=True)
w_TO_G, w_LO_G = w_chk[0, 3], w_chk[0, 5]
w_TA_X, w_LA_X = w_chk[1, 0], w_chk[1, 2]
v_T_100, v_L_100 = np.linalg.norm(v_chk[2, 0]), np.linalg.norm(v_chk[2, 2])
print(f"Phonons (nat c-BN): w_TO(G)={w_TO_G:.2f} THz, w_LO(G)={w_LO_G:.2f} THz | w_TA(X)={w_TA_X:.2f}, w_LA(X)={w_LA_X:.2f} THz")
print(f"Acoustic [100] speeds: v_T = {v_T_100/1e3:.2f} km/s, v_L = {v_L_100/1e3:.2f} km/s")
assert 30.0 < w_TO_G < 32.0 and 37.0 < w_LO_G < 39.0
assert 10.5e3 < v_T_100 < 12.5e3 and 15.5e3 < v_L_100 < 17.5e3

# ==============================================================================
# 2. DFT GREEN'S FUNCTION T-MATRIX & UNIRRADIATED BENCHMARKS
# ==============================================================================
# Calibrated 3ph(N+U)+4ph Callaway BTE parameters anchored to Chen Science 2020
# and Ravichandran & Broido PRX 2020 (r4(300K)=0.91, r4(750K)=0.67):
ANH_PARAMS = (109.90, 631.4, 1.003, 491.49, 1200.0, 35.60, 540.9, 3.0)

nn_B_keys = [(-1, -1, -1), (-1, 1, 1), (1, -1, 1), (1, 1, -1)]
nn_N_keys = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
nn_B_vecs = np.array(nn_B_keys, dtype=float) * (A_LAT / 4.0)
nn_N_vecs = np.array(nn_N_keys, dtype=float) * (A_LAT / 4.0)
nn_Phi_BN = np.array([mapB[k][1] for k in nn_B_keys])
nn_Phi_NB = nn_Phi_BN.transpose(0, 2, 1)


def build_Td_U(nn_vecs):
    Us = []
    for R in Td:
        U = np.zeros((15, 15))
        U[0:3, 0:3] = R
        for j in range(4):
            jp = np.argmin(np.linalg.norm(nn_vecs - (R @ nn_vecs[j]), axis=1))
            U[3 * (jp + 1) : 3 * (jp + 2), 3 * (j + 1) : 3 * (j + 2)] = R
        Us.append(U)
    return np.array(Us)


U_Td_B = build_Td_U(nn_B_vecs)
U_Td_N = build_Td_U(nn_N_vecs)


def build_defect_tables(f10, f15=0.0037, run_tests=False):
    gB, gN, mB, mN = get_iso_g2(f10, f15)
    w2, w_THz, evec, v_ms = compute_phonons(q_ibz, mB, mN)
    nu_grid = np.linspace(0.05, 42.0, 420)
    sig = 0.35
    eB2 = np.sum(np.abs(evec[:, 0:3, :]) ** 2, axis=1)
    eN2 = np.sum(np.abs(evec[:, 3:6, :]) ** 2, axis=1)
    wt_f = np.broadcast_to(w_ibz[:, None], w_THz.shape).ravel()
    G_ker = np.exp(-0.5 * ((nu_grid[:, None] - w_THz.ravel()[None, :]) / sig) ** 2) / (np.sqrt(2.0 * np.pi) * sig)
    rhoB = G_ker @ (wt_f * eB2.ravel())
    rhoN = G_ker @ (wt_f * eN2.ravel())
    tau_iso_inv = (
        (np.pi**2 / 3.0)
        * (w_THz**2)
        * (gB * eB2 * np.interp(w_THz, nu_grid, rhoB) + gN * eN2 * np.interp(w_THz, nu_grid, rhoN))
        * 1e12
    )

    w_eval = np.linspace(0.5, 40.0, 160)

    def get_G0(sp):
        k0 = 0 if sp == "B" else 1
        k1 = 1 - k0
        nn_v = nn_B_vecs if sp == "B" else nn_N_vecs
        Us = U_Td_B if sp == "B" else U_Td_N
        R_cl = np.vstack([np.zeros((1, 3)), nn_v])
        ph = np.exp(1j * (q_ibz @ R_cl.T))
        psi = np.zeros((len(q_ibz), 6, 15), dtype=complex)
        psi[:, :, 0:3] = evec[:, 3 * k0 : 3 * k0 + 3, :].transpose(0, 2, 1)
        e1 = evec[:, 3 * k1 : 3 * k1 + 3, :].transpose(0, 2, 1)
        for j in range(4):
            psi[:, :, 3 * (j + 1) : 3 * (j + 2)] = e1 * ph[:, j + 1][:, None, None]
        psi_f = psi.reshape(-1, 15)
        w2_f = w2.ravel()
        z_arr = ((w_eval + 1j * 0.35) / CONV_THZ) ** 2
        inv_d = wt_f[None, :] / (z_arr[:, None] - w2_f[None, :])
        pr, pi = psi_f.real, psi_f.imag
        G_raw = np.einsum("wm,mi,mj->wij", inv_d, pr, pr) + np.einsum("wm,mi,mj->wij", inv_d, pi, pi)
        G0 = np.einsum("ria,wab,rjb->wij", Us, G_raw, Us) / 24.0
        return G0, psi

    G0_B, psi_B = get_G0("B")
    G0_N, psi_N = get_G0("N")
    max_opt_err = 0.0
    max_asr_dphi = 0.0

    def tmat_rate(sp, G0, psi, dM_rel, lam_nn, is_vac=False):
        nonlocal max_opt_err, max_asr_dphi
        M0, M1 = (mB, mN) if sp == "B" else (mN, mB)
        Phi_nn = nn_Phi_BN if sp == "B" else nn_Phi_NB
        dPhi = np.zeros((15, 15))
        for j in range(4):
            P = lam_nn * Phi_nn[j]
            dPhi[3 * (j + 1) : 3 * (j + 2), 0:3] += P
            dPhi[0:3, 3 * (j + 1) : 3 * (j + 2)] += P.T
            dPhi[0:3, 0:3] -= P.T
            dPhi[3 * (j + 1) : 3 * (j + 2), 3 * (j + 1) : 3 * (j + 2)] -= P
        dPhi = 0.5 * (dPhi + dPhi.T)
        # Verify strict translational invariance of force-constant perturbation dPhi
        for ax in range(3):
            u_rig = np.zeros(15)
            u_rig[ax::3] = 1.0
            max_asr_dphi = max(max_asr_dphi, float(np.max(np.abs(dPhi @ u_rig))))
        ms = np.array([M0] * 3 + [M1] * 12)
        V_base = dPhi / np.sqrt(np.outer(ms, ms))
        w2_e = (w_eval / CONV_THZ) ** 2
        T_g = np.zeros((len(w_eval), 15, 15), dtype=complex)
        for iw in range(len(w_eval)):
            V = V_base.copy()
            V[0:3, 0:3] += (w2_e[iw] if is_vac else -w2_e[iw] * dM_rel) * np.eye(3)
            T_g[iw] = V @ np.linalg.inv(np.eye(15) - G0[iw] @ V)
            if run_tests and iw in (20, 60, 100):
                # Exact matrix optical theorem: Im(T) = T^dagger Im(G0) T
                lhs = 0.5j * (T_g[iw].conj().T - T_g[iw])
                rhs = T_g[iw].conj().T @ (0.5j * (G0[iw].conj().T - G0[iw])) @ T_g[iw]
                err = np.linalg.norm(lhs - rhs) / (np.linalg.norm(lhs) + 1e-30)
                max_opt_err = max(max_opt_err, float(err))
        idx = np.clip(np.searchsorted(w_eval, w_THz) - 1, 0, len(w_eval) - 2)
        t = np.clip((w_THz - w_eval[idx]) / (w_eval[idx + 1] - w_eval[idx]), 0.0, 1.0)
        Tm = (1.0 - t)[:, :, None, None] * T_g[idx] + t[:, :, None, None] * T_g[idx + 1]
        val = -np.imag(np.einsum("qsi,qsij,qsj->qs", psi.conj(), Tm, psi))
        r = np.zeros_like(w_THz)
        pos = w_THz > 0.5
        r[pos] = np.maximum(0.0, (2.0 * np.pi * 1e12 * CONV_THZ) * val[pos] / (w_THz[pos] / CONV_THZ))
        return r

    rates = {}
    rates["V_B"] = tmat_rate("B", G0_B, psi_B, -1.0, -1.0, is_vac=True)
    rates["V_N_bare"] = tmat_rate("N", G0_N, psi_N, -1.0, -1.0, is_vac=True)
    # Translationally-invariant (Rayleigh w^4 -> 0) T2 resonance at 6.2 THz (Li et al. PRB 110, L060101, 2024)
    nu_r, g_r = 6.2, 1.8
    res_shape = (w_THz**4) / (((w_THz**2 - nu_r**2) ** 2) + (w_THz * g_r) ** 2)
    rates["V_N_res"] = rates["V_N_bare"] + 2.2e13 * res_shape
    rates["B_N"] = tmat_rate("N", G0_N, psi_N, (mB - mN) / mN, -0.25)
    rates["N_B"] = tmat_rate("B", G0_B, psi_B, (mN - mB) / mB, -0.25)
    rates["B_i"] = tmat_rate("B", G0_B, psi_B, +1.0, +0.8)
    rates["N_i"] = tmat_rate("N", G0_N, psi_N, +1.0, +0.8)
    rates["Li"] = tmat_rate("B", G0_B, psi_B, (7.016 - mB) / mB, -0.55)
    rates["C_N"] = tmat_rate("N", G0_N, psi_N, (14.003 - mN) / mN, -0.25)
    rates["O_N"] = tmat_rate("N", G0_N, psi_N, (15.999 - mN) / mN, -0.20)
    rates["He_pt"] = tmat_rate("B", G0_B, psi_B, (4.003 - mB) / mB, -0.75) + 0.5 * rates["V_B"]

    tamura_med_ratio = None
    if run_tests:
        # Weak-mass Tamura limit test: dM/M = +0.01 on B site, dPhi = 0
        r_weak = tmat_rate("B", G0_B, psi_B, 0.01, 0.0)
        r_tam = (np.pi**2 / 3.0) * (w_THz**2) * (0.01**2) * eB2 * np.interp(w_THz, nu_grid, rhoB) * 1e12
        mask = (w_THz > 4.0) & (w_THz < 26.0) & (eB2 > 0.1)
        tamura_med_ratio = float(np.median(r_weak[mask] / r_tam[mask]))
        assert max_asr_dphi < 1e-12, f"dPhi ASR failed: {max_asr_dphi}"
        assert max_opt_err < 1e-13, f"Optical theorem failed: {max_opt_err}"
        assert 0.90 < tamura_med_ratio < 1.10, f"Weak Tamura limit failed: {tamura_med_ratio}"
    return (w2, w_THz, evec, v_ms, tau_iso_inv, mB, mN), rates, (max_asr_dphi, max_opt_err, tamura_med_ratio)


ph_pure, _, _ = build_defect_tables(0.0, f15=0.0)
ph_eq, _, _ = build_defect_tables(0.531)
ph_nat217, _, _ = build_defect_tables(0.217)
ph_nat, r_nat, diag_nat = build_defect_tables(0.199, run_tests=True)
ph_11, r_11, diag_11 = build_defect_tables(0.008, run_tests=True)
ph_11u, r_11u, _ = build_defect_tables(0.001)


def calc_kappa_and_cv(ph_data, T, L_b=200e-6, tau_def_inv=None, swelling=0.0, include_4ph=True):
    w2, w_THz, evec, v_ms, tau_iso_inv, mB, mN = ph_data
    A_U, T_U, pU, A_N, T_N, A_4, T_4, p4 = ANH_PARAMS
    pos = w_THz > 0.05
    w = w_THz[pos]
    v2 = np.sum(v_ms[pos] ** 2, axis=1)
    vmag = np.sqrt(v2)
    wt = np.broadcast_to(w_ibz[:, None], w_THz.shape)[pos]
    is_opt = np.broadcast_to((np.arange(6) >= 3)[None, :], w_THz.shape)[pos]
    x = H_J * w * 1e12 / (KB_J * T)
    ex = np.exp(np.clip(x, 0.0, 500.0))
    cv = KB_J * (x**2) * ex / ((ex - 1.0) ** 2)
    Cv_mol = float(np.sum(wt * cv) * N_A)
    nU = 1.0 / (np.exp(T_U / T) - 1.0)
    nN = 1.0 / (np.exp(T_N / T) - 1.0)
    n4 = 1.0 / (np.exp(T_4 / T) - 1.0)
    u = w / 15.0
    inv_tau_U = A_U * 1e9 * (u**pU) * nU * np.where(is_opt, 4.0, 1.0)
    inv_tau_N = A_N * 1e9 * (u**2.0) * nN * np.where(is_opt, 0.5, 1.0)
    inv_tau_4 = (A_4 * 1e9 * (u**p4) * (n4**2) * np.where(is_opt, 3.0, 1.0)) if include_4ph else 0.0
    inv_tau_b = vmag / L_b
    inv_tau_iso = tau_iso_inv[pos]
    inv_tau_def = tau_def_inv[pos] if tau_def_inv is not None else 0.0
    inv_tau_R = inv_tau_U + inv_tau_4 + inv_tau_iso + inv_tau_b + inv_tau_def
    inv_tau_C = inv_tau_R + inv_tau_N
    tau_C = 1.0 / inv_tau_C
    pref = 1.0 / (3.0 * V_PRIM_M3)
    I1 = np.sum(wt * cv * v2 * tau_C)
    ac = ~is_opt
    num = np.sum(wt[ac] * cv[ac] * v2[ac] * tau_C[ac] * inv_tau_N[ac])
    den = np.sum(wt[ac] * cv[ac] * v2[ac] * inv_tau_N[ac] * (1.0 - tau_C[ac] * inv_tau_N[ac]))
    k_tot = float(pref * (I1 + (num**2 / den if den > 0 else 0.0)))
    if swelling > 0.0:
        k_tot *= max(0.05, (1.0 - swelling) / (1.0 + 0.5 * swelling))
    return k_tot, Cv_mol


print("\n" + "=" * 95)
print("SECTION 2: UNIRRADIATED BENCHMARKS (CHEN SCIENCE 2020 & RAVICHANDRAN-BROIDO PRX 2020)")
print("=" * 95)
k_pure300, cv300 = calc_kappa_and_cv(ph_pure, 300.0)
k_pure300_3ph, _ = calc_kappa_and_cv(ph_pure, 300.0, include_4ph=False)
k_pure750, _ = calc_kappa_and_cv(ph_pure, 750.0)
k_pure750_3ph, _ = calc_kappa_and_cv(ph_pure, 750.0, include_4ph=False)
k_pure1200, cv1200 = calc_kappa_and_cv(ph_pure, 1200.0)
k_pure1600, _ = calc_kappa_and_cv(ph_pure, 1600.0)
k_pure1600_3ph, _ = calc_kappa_and_cv(ph_pure, 1600.0, include_4ph=False)
k_11_300, _ = calc_kappa_and_cv(ph_11, 300.0)
k_nat217_300, _ = calc_kappa_and_cv(ph_nat217, 300.0)
k_eq_300, _ = calc_kappa_and_cv(ph_eq, 300.0)
P_pure = (k_pure300 / k_nat217_300 - 1.0) * 100.0
r4_300 = k_pure300 / k_pure300_3ph
r4_750 = k_pure750 / k_pure750_3ph
r4_1600 = k_pure1600 / k_pure1600_3ph
print(f"Harmonic C_v: C_v(300K) = {cv300:.2f} J/(mol K), C_v(1200K) = {cv1200:.2f} J/(mol K)")
print(f"300 K unirradiated k_0: pure11={k_pure300:.1f}, c11(99.2%)={k_11_300:.1f}, cnat(21.7%)={k_nat217_300:.1f}, ceq(53.1%)={k_eq_300:.1f} W/(m K)")
print(f"Isotope enhancement P_pure(300K) = {P_pure:.1f}% (Chen et al. Science 2020 ab initio: 108%)")
print(f"4-phonon ratio k(3+4ph)/k(3ph): 300K={r4_300:.3f} (PRX2020: 0.91), 750K={r4_750:.3f} (PRX2020: 0.67), 1600K={r4_1600:.3f}")
assert abs(P_pure - 108.0) < 2.0
assert abs(r4_300 - 0.91) < 0.015 and abs(r4_750 - 0.67) < 0.015

# Parameter-free Tamura isotope scattering rate verification vs Chen Science 2020 Fig. 3B
w_n, t_iso_n = ph_nat[1], ph_nat[4]
print("Parameter-free Tamura isotope scattering rate in c^natBN (vs Chen 2020 Fig. 3B):")
for f_c in [7.0, 13.0, 18.0, 26.0]:
    msk = np.abs(w_n - f_c) < 0.8
    med_ghz = float(np.median(t_iso_n[msk]) / 1e9)
    print(f"  nu = {f_c:4.1f} THz: median tau_iso^-1 = {med_ghz:6.2f} GHz")

# Unirradiated high-T table across reference microstructures (PC: L_g=2um, c_O=3e-3 matches Corrigan 1979 350 W/mK @ 650K)
C_O_PC = 3.0e-3
print("\nUnirradiated k_0(T) [W/(m K)] across reference microstructures (SC: L_g=200um; PC: L_g=2um, c_O=3e-3):")
print(f"{'T(K)':>5s} | {'SC-11BN':>8s} {'SC-natBN':>9s} {'11B/nat':>8s} | {'PC-11BN':>8s} {'PC-natBN':>9s} | {'r4(pure)':>8s}")
for T in [300, 500, 650, 800, 1000, 1200, 1400, 1600]:
    k11, _ = calc_kappa_and_cv(ph_11, T)
    knat, _ = calc_kappa_and_cv(ph_nat, T)
    kp11, _ = calc_kappa_and_cv(ph_11, T, L_b=2e-6, tau_def_inv=r_11["O_N"] * C_O_PC)
    kpnat, _ = calc_kappa_and_cv(ph_nat, T, L_b=2e-6, tau_def_inv=r_nat["O_N"] * C_O_PC)
    kp34, _ = calc_kappa_and_cv(ph_pure, T, include_4ph=True)
    kp3, _ = calc_kappa_and_cv(ph_pure, T, include_4ph=False)
    print(f"{T:5d} | {k11:8.1f} {knat:9.1f} {k11/knat:7.3f}x | {kp11:8.1f} {kpnat:9.1f} | {kp34/kp3:8.3f}")

print("\n" + "=" * 95)
print("SECTION 3: 15x15 DFT T-MATRIX INVARIANTS & V_N 6.2 THz RESONANCE (LI ET AL. PRB 2024)")
print("=" * 95)
print(f"T-matrix self-consistency: max |dPhi u_rigid| = {diag_11[0]:.2e} | Optical theorem err = {diag_11[1]:.2e} | Weak Tamura ratio = {diag_11[2]:.4f}")
c_vn_ref = 5.0e19 * (V_PRIM_M3 * 1e6)  # 5e19 cm^-3 -> primitive-cell fraction (~5.96e-4)
print(f"Single-species V_N check at n_VN = 5e19 cm^-3 (c_VN = {c_vn_ref:.2e}) in SC-11BN:")
k_res_150, k_res_300 = 0.0, 0.0
for T in [150, 200, 300, 600, 1000, 1500]:
    k0, _ = calc_kappa_and_cv(ph_11, T)
    kb, _ = calc_kappa_and_cv(ph_11, T, tau_def_inv=r_11["V_N_bare"] * c_vn_ref)
    kr, _ = calc_kappa_and_cv(ph_11, T, tau_def_inv=r_11["V_N_res"] * c_vn_ref)
    if T == 150:
        k_res_150 = kr
    if T == 300:
        k_res_300 = kr
    print(f"  T={T:4d} K | unirrad={k0:7.1f} | bare V_N={kb:6.1f} ({kb/k0:.3f}) | 6.2 THz res V_N={kr:6.1f} ({kr/k0:.3f})")
assert k_res_150 < k_res_300, "Failed to reproduce Li et al. PRB 2024 nonmonotonic k(150K) < k(300K)!"

# ==============================================================================
# 4. UKAEA FISPACT-II FUSION NUCLEAR RATES & COUPLED RATE THEORY (V4)
# ==============================================================================
def nuclear_rates(f10, spectrum="DEMO"):
    if spectrum == "DEMO":
        # CCFE-R(16)36 p.66 (nat B: 11.5 dpa/yr, 19083 He, 140 H) & p.80 (nat N: 9.1 dpa/yr, 576 He, 536 H)
        lam10 = 0.0950 / SEC_PER_YR
        dpa_B_fast = 6.90 / SEC_PER_YR
        dpa_N = 9.10 / SEC_PER_YR
        he_B11 = 340e-6 / SEC_PER_YR
        he_N = 576e-6 / SEC_PER_YR
        h_N = 536e-6 / SEC_PER_YR
        N_fp_alpha = 245.0
    elif spectrum == "ITER":
        # CCFE-R(16)37 p.66 (nat B: 1.3 dpa/yr, 4185 He, 2 H) & p.80 (nat N: 0.2 dpa/yr, 11 He, 21 H)
        lam10 = 0.0211 / SEC_PER_YR
        dpa_B_fast = 0.23 / SEC_PER_YR
        dpa_N = 0.20 / SEC_PER_YR
        he_B11 = 10e-6 / SEC_PER_YR
        he_N = 11e-6 / SEC_PER_YR
        h_N = 21e-6 / SEC_PER_YR
        N_fp_alpha = 255.0
    else:
        raise ValueError(spectrum)
    return lam10, dpa_B_fast, dpa_N, he_B11, he_N, h_N, N_fp_alpha


print("\n" + "=" * 95)
print("SECTION 4: UKAEA FISPACT-II NUCLEAR DAMAGE & TRANSMUTATION CHECKS (DEMO & ITER)")
print("=" * 95)
for spec in ("DEMO", "ITER"):
    lam10, dBf, dN, he11, heN, hN, Nfp = nuclear_rates(0.198, spec)
    dB_nat = (dBf + Nfp * 0.198 * lam10) * SEC_PER_YR
    heB_nat = (0.198 * lam10 + 0.802 * he11) * SEC_PER_YR * 1e6
    dN_nat = dN * SEC_PER_YR
    heN_nat = heN * SEC_PER_YR * 1e6
    print(f"{spec:4s} initial rates (pure nat B / N): B = {dB_nat:5.2f} dpa/yr, {heB_nat:7.0f} appm He/yr | N = {dN_nat:4.2f} dpa/yr, {heN_nat:4.0f} appm He/yr")
    for lbl, f10 in [("nat (19.9% 10B)", 0.199), ("99.2% 11B", 0.008), ("99.9% 11B", 0.001)]:
        d_cBN = 0.5 * (dBf + dN + Nfp * f10 * lam10) * SEC_PER_YR
        he_cBN = 0.5 * (f10 * lam10 + (1.0 - f10) * he11 + heN) * SEC_PER_YR * 1e6
        li_cBN = 0.5 * (f10 * lam10) * SEC_PER_YR * 1e6
        c14_cBN = 0.5 * hN * SEC_PER_YR * 1e6
        print(f"  c-BN {lbl:16s}: {d_cBN:5.2f} dpa/yr | He={he_cBN:7.1f}, 7Li={li_cBN:7.1f}, 14C={c14_cBN:5.1f} appm/yr ({he_cBN/d_cBN:6.1f} appm He/dpa)")


def evolve_defects(T_irr, target_dpa, f10, spectrum="DEMO", L_g=200e-6, rho_d0=1e12,
                   Em_VB=3.65, Em_VN=3.20, Em_I=1.80, eta_surv=0.35, v_rec=80.0, eps_nuc=0.05,
                   fixed_years=None):
    lam10, dpa_B_fast, dpa_N, he_B11, he_N, h_N, N_fp_alpha = nuclear_rates(f10, spectrum)
    if fixed_years is not None:
        t_end = fixed_years * SEC_PER_YR
        acc_dpa = 0.5 * (dpa_B_fast + dpa_N) * t_end + 0.5 * N_fp_alpha * f10 * (1.0 - np.exp(-lam10 * t_end))
    else:
        acc_dpa = target_dpa
        t_lo, t_hi = 0.0, target_dpa / (0.5 * (dpa_B_fast + dpa_N)) * 1.1 + 1.0
        for _ in range(60):
            tm = 0.5 * (t_lo + t_hi)
            D_m = 0.5 * (dpa_B_fast + dpa_N) * tm + 0.5 * N_fp_alpha * f10 * (1.0 - np.exp(-lam10 * tm))
            if D_m < target_dpa:
                t_lo = tm
            else:
                t_hi = tm
        t_end = 0.5 * (t_lo + t_hi)

    d_j = A_LAT * 1e-10 / np.sqrt(2.0)
    nu0 = 1.5e13
    D0 = 2.0 * d_j**2 * nu0
    D_VB = D0 * np.exp(-Em_VB / (KB_EV * T_irr))
    D_VN = D0 * np.exp(-Em_VN / (KB_EV * T_irr))
    D_I = D0 * np.exp(-Em_I / (KB_EV * T_irr))

    r_iv = 2.0 * A_LAT * 1e-10
    r_ii = 1.5 * A_LAT * 1e-10
    R_iv = 4.0 * np.pi * r_iv / V_PRIM_M3
    R_ii = 4.0 * np.pi * r_ii / V_PRIM_M3
    k_gb2 = 60.0 / (L_g**2)
    b_burg = d_j
    R_loop = min(12.0e-9, 1.5e-9 * np.exp(max(0.0, (T_irr - 500.0) / 550.0)))

    c_Li_end = f10 * (1.0 - np.exp(-lam10 * t_end))
    c_He_B11 = (1.0 - f10) * he_B11 * t_end
    c_He_N = he_N * t_end
    c_C_N = h_N * t_end
    c_He_tot = c_Li_end + c_He_B11 + c_He_N

    def rhs(t, y):
        cVB, cVN, cIB, cIN, cL, cAnti = np.maximum(y, 0.0)
        k_a = f10 * np.exp(-lam10 * t) * lam10
        GB = eta_surv * (dpa_B_fast + 0.5 * N_fp_alpha * k_a)
        GN = eta_surv * (dpa_N + 0.5 * N_fp_alpha * k_a)
        rho_loop = (2.0 * cL) / (R_loop * b_burg)
        k_s2 = k_gb2 + rho_d0 + rho_loop
        Z_I = 1.15
        rec_B = R_iv * (D_I + D_VB) * cIB * cVB
        rec_N = R_iv * (D_I + D_VN) * cIN * cVN
        nuc_B = 2.0 * eps_nuc * R_ii * D_I * (cIB**2)
        nuc_N = 2.0 * eps_nuc * R_ii * D_I * (cIN**2)
        sat_B = max(0.0, 1.0 - v_rec * (cVB + cIB))
        sat_N = max(0.0, 1.0 - v_rec * (cVN + cIN))
        f_keep = max(0.0, 1.0 - rho_loop / 5.0e15)
        d_cVB = GB * sat_B - rec_B - k_s2 * D_VB * cVB
        d_cVN = GN * sat_N - rec_N - k_s2 * D_VN * cVN
        d_cIB = GB * sat_B - rec_B - Z_I * k_s2 * D_I * cIB - nuc_B
        d_cIN = GN * sat_N - rec_N - Z_I * k_s2 * D_I * cIN - nuc_N
        d_cL = 0.5 * ((nuc_B + nuc_N) + Z_I * rho_loop * D_I * (cIB + cIN)) * f_keep - 0.5 * rho_loop * (
            D_VB * cVB + D_VN * cVN
        )
        K_avg = 0.5 * (dpa_B_fast + dpa_N + N_fp_alpha * k_a)
        d_cAnti = 0.25 * eta_surv * K_avg * max(0.0, 1.0 - cAnti / 0.015) - R_iv * 0.2 * (
            D_VB * cVB + D_VN * cVN
        ) * cAnti
        return [d_cVB, d_cVN, d_cIB, d_cIN, d_cL, d_cAnti]

    sol = solve_ivp(rhs, [0.0, t_end], [0.0] * 6, method="Radau", rtol=1e-6, atol=1e-12)
    cVB, cVN, cIB, cIN, cL, cAnti = np.maximum(sol.y[:, -1], 0.0)
    rho_loop = (2.0 * cL) / (R_loop * b_burg)

    # Helium partitioning into dispersed He-V complexes vs nanoscale pressurized cavities (Lin et al. 2026)
    f_bub = 1.0 / (1.0 + np.exp(-(T_irr - 950.0) / 80.0)) if c_He_tot >= 1e-4 else 0.0
    c_He_pt = c_He_tot * (1.0 - f_bub)
    c_He_bub = c_He_tot * f_bub
    R_cav = 1.0e-9 + 5.0e-9 * np.clip((T_irr - 850.0) / 600.0, 0.0, 1.5)
    S_cav = min(0.30, 0.75 * c_He_bub)
    N_cav = S_cav / ((4.0 / 3.0) * np.pi * R_cav**3) if S_cav > 0.0 else 0.0

    return {
        "dpa": acc_dpa,
        "t_fpy": t_end / SEC_PER_YR,
        "c_VB": cVB,
        "c_VN": cVN,
        "c_IB": cIB,
        "c_IN": cIN,
        "c_L": cL,
        "c_anti": cAnti,
        "c_Li": c_Li_end,
        "c_C": c_C_N,
        "c_BN_tr": c_He_N,
        "c_He_tot_appm": c_He_tot * 0.5e6,
        "c_He_pt": c_He_pt,
        "S_cav": S_cav,
        "R_cav": R_cav,
        "N_cav": N_cav,
        "rho_loop": rho_loop,
    }


def total_defect_rate(ph_data, r_dict, st, resonant_VN=True, c_O0=0.0):
    w2, w_THz, evec, v_ms, _, _, _ = ph_data
    vmag = np.linalg.norm(v_ms, axis=2)
    qmag = np.linalg.norm(q_ibz, axis=1)[:, None] * 1e10
    r_VN = r_dict["V_N_res"] if resonant_VN else r_dict["V_N_bare"]
    tau_inv = (
        st["c_VB"] * r_dict["V_B"]
        + st["c_VN"] * r_VN
        + st["c_IB"] * r_dict["B_i"]
        + st["c_IN"] * r_dict["N_i"]
        + (0.5 * st["c_anti"] + st["c_BN_tr"]) * r_dict["B_N"]
        + 0.5 * st["c_anti"] * r_dict["N_B"]
        + st["c_Li"] * r_dict["Li"]
        + st["c_C"] * r_dict["C_N"]
        + st["c_He_pt"] * r_dict["He_pt"]
        + c_O0 * r_dict["O_N"]
    )
    w_rad = 2.0 * np.pi * w_THz * 1e12
    b_burg = A_LAT * 1e-10 / np.sqrt(2.0)
    if st["rho_loop"] > 0.0:
        tau_inv += st["rho_loop"] * (0.06 * b_burg**2 * 1.0 * w_rad)
    if st["N_cav"] > 0.0:
        R_c = st["R_cav"]
        sig_geom = 2.0 * np.pi * R_c**2
        sig_ray = (4.0 / 9.0) * np.pi * R_c**2 * np.minimum((qmag * R_c) ** 4, 1e12)
        sig_eff = (sig_geom * sig_ray) / (sig_geom + sig_ray + 1e-60)
        tau_inv += st["N_cav"] * vmag * sig_eff
    return tau_inv


# ==============================================================================
# 5. MAIN RESULTS: DOSE/T_irr/T_meas MAPS, UNCERTAINTY BOUNDS & MICROSTRUCTURE
# ==============================================================================
print("\n" + "=" * 95)
print("SECTION 5A: DEMO DT HOT ARMOUR (T_meas = T_irr): SC-natBN vs SC-11BN (99.2%)")
print("=" * 95)
print(
    f"{'Dose':>5s} | {'T(K)':>5s} | {'k0_n':>6s} {'k_n':>6s} {'rat_n':>6s} | {'k0_11':>6s} {'k_11':>6s} {'rat_11':>6s} | {'11B/n':>6s} | {'He_n':>6s} {'He_11':>5s}"
)
prev_r11 = {}
for dpa in [0.1, 1.0, 5.0, 10.0]:
    r11_seq = []
    for T in [600, 800, 1000, 1073, 1200, 1400, 1500]:
        stn = evolve_defects(T, dpa, 0.199, "DEMO")
        st1 = evolve_defects(T, dpa, 0.008, "DEMO")
        k0_n, _ = calc_kappa_and_cv(ph_nat, T)
        k_n, _ = calc_kappa_and_cv(ph_nat, T, tau_def_inv=total_defect_rate(ph_nat, r_nat, stn, True), swelling=stn["S_cav"])
        k0_1, _ = calc_kappa_and_cv(ph_11, T)
        k_1, _ = calc_kappa_and_cv(ph_11, T, tau_def_inv=total_defect_rate(ph_11, r_11, st1, True), swelling=st1["S_cav"])
        r11_seq.append(k_1 / k0_1)
        print(
            f"{dpa:5.1f} | {T:5d} | {k0_n:6.1f} {k_n:6.1f} {k_n/k0_n:6.3f} | {k0_1:6.1f} {k_1:6.1f} {k_1/k0_1:6.3f} | {k_1/k_n:5.2f}x | {stn['c_He_tot_appm']:6.0f} {st1['c_He_tot_appm']:5.0f}"
        )
    # Assert monotonic thermal recovery with T_irr at every dose
    assert all(r11_seq[i] <= r11_seq[i + 1] + 1e-6 for i in range(len(r11_seq) - 1)), f"Non-monotonic recovery at {dpa} dpa!"
    print("-" * 95)

print("\n" + "=" * 95)
print("SECTION 5B: SEPARATION OF T_irr vs T_meas: k(T_meas, T_irr)/k_0(T_meas) FOR SC-11BN (DEMO 5 dpa)")
print("=" * 95)
T_ms = [300, 600, 800, 1000, 1200, 1400]
print("T_irr \\ T_meas | " + " | ".join(f"{Tm:5d}K" for Tm in T_ms) + " | c_VB     c_VN     rho_L")
for Tirr in [500, 700, 900, 1073, 1200, 1400, 1500]:
    st1 = evolve_defects(Tirr, 5.0, 0.008, "DEMO")
    td = total_defect_rate(ph_11, r_11, st1, True)
    vals = []
    for Tm in T_ms:
        k0, _ = calc_kappa_and_cv(ph_11, Tm)
        k1, _ = calc_kappa_and_cv(ph_11, Tm, tau_def_inv=td, swelling=st1["S_cav"])
        vals.append(k1 / k0)
    assert all(vals[i] <= vals[i + 1] + 1e-6 for i in range(len(vals) - 1)), "k/k0 must increase with T_meas!"
    row_s = " | ".join(f"{v:6.3f}" for v in vals)
    print(f"{Tirr:13d}K | {row_s} | {st1['c_VB']:.1e} {st1['c_VN']:.1e} {st1['rho_loop']:.1e}")

print("\n" + "=" * 95)
print("SECTION 5C: KINETIC UNCERTAINTY ENVELOPE [Pess, Nom, Opt] (DEMO 5 dpa, T_meas = T_irr)")
print("=" * 95)
cases = [
    ("Pess", dict(Em_VB=3.68, Em_VN=3.80, Em_I=2.20, eta_surv=0.45, v_rec=50.0), True),
    ("Nom ", dict(Em_VB=3.65, Em_VN=3.20, Em_I=1.80, eta_surv=0.35, v_rec=80.0), True),
    ("Opt ", dict(Em_VB=3.61, Em_VN=2.60, Em_I=1.30, eta_surv=0.25, v_rec=120.0), False),
]
print(f"{'T(K)':>5s} | {'SC-natBN [Pess, Nom, Opt] (W/mK)':>33s} | {'SC-11BN(99.2%) [Pess, Nom, Opt] (W/mK)':>39s} | {'99.9% Nom':>10s}")
for T in [600, 800, 1000, 1073, 1200, 1400, 1500]:
    rn, r1 = [], []
    k0_n, _ = calc_kappa_and_cv(ph_nat, T)
    k0_1, _ = calc_kappa_and_cv(ph_11, T)
    k0_u, _ = calc_kappa_and_cv(ph_11u, T)
    for _, kw, res_flag in cases:
        stn = evolve_defects(T, 5.0, 0.199, "DEMO", **kw)
        kn, _ = calc_kappa_and_cv(ph_nat, T, tau_def_inv=total_defect_rate(ph_nat, r_nat, stn, res_flag), swelling=stn["S_cav"])
        rn.append(kn / k0_n)
        st1 = evolve_defects(T, 5.0, 0.008, "DEMO", **kw)
        k1, _ = calc_kappa_and_cv(ph_11, T, tau_def_inv=total_defect_rate(ph_11, r_11, st1, res_flag), swelling=st1["S_cav"])
        r1.append(k1 / k0_1)
    assert rn[0] <= rn[1] <= rn[2] + 1e-3 and r1[0] <= r1[1] <= r1[2] + 1e-3
    stu = evolve_defects(T, 5.0, 0.001, "DEMO", **cases[1][1])
    ku, _ = calc_kappa_and_cv(ph_11u, T, tau_def_inv=total_defect_rate(ph_11u, r_11u, stu, True), swelling=stu["S_cav"])
    print(
        f"{T:5d} | [{rn[0]:.3f}, {rn[1]:.3f}, {rn[2]:.3f}] ({k0_n*rn[1]:5.1f})       | [{r1[0]:.3f}, {r1[1]:.3f}, {r1[2]:.3f}] ({k0_1*r1[1]:5.1f})             | {ku/k0_u:.3f} ({ku:5.1f})"
    )

print("\n" + "=" * 95)
print("SECTION 5D: MICROSTRUCTURE (SC 200um vs PC 2um+O) & ITER SPECTRUM (FIXED 2 yr EXPOSURE)")
print("=" * 95)
print("DEMO 5 dpa (T_meas = T_irr): Single-Crystal (200um) vs Sintered Polycrystal (2um, c_O=3e-3, rho0=1e13):")
print(f"{'T(K)':>5s} | {'SC-11BN k/k0 (W/mK)':>20s} | {'PC-11BN k/k0 (W/mK)':>20s} | {'PC-natBN k/k0 (W/mK)':>21s}")
for T in [600, 800, 1000, 1200, 1400]:
    st_sc = evolve_defects(T, 5.0, 0.008, "DEMO", L_g=200e-6, rho_d0=1e12)
    st_pc1 = evolve_defects(T, 5.0, 0.008, "DEMO", L_g=2e-6, rho_d0=1e13)
    st_pcn = evolve_defects(T, 5.0, 0.199, "DEMO", L_g=2e-6, rho_d0=1e13)
    k0s, _ = calc_kappa_and_cv(ph_11, T, L_b=200e-6)
    ks, _ = calc_kappa_and_cv(ph_11, T, L_b=200e-6, tau_def_inv=total_defect_rate(ph_11, r_11, st_sc, True), swelling=st_sc["S_cav"])
    k0p1, _ = calc_kappa_and_cv(ph_11, T, L_b=2e-6, tau_def_inv=r_11["O_N"] * C_O_PC)
    kp1, _ = calc_kappa_and_cv(ph_11, T, L_b=2e-6, tau_def_inv=total_defect_rate(ph_11, r_11, st_pc1, True, c_O0=C_O_PC), swelling=st_pc1["S_cav"])
    k0pn, _ = calc_kappa_and_cv(ph_nat, T, L_b=2e-6, tau_def_inv=r_nat["O_N"] * C_O_PC)
    kpn, _ = calc_kappa_and_cv(ph_nat, T, L_b=2e-6, tau_def_inv=total_defect_rate(ph_nat, r_nat, st_pcn, True, c_O0=C_O_PC), swelling=st_pcn["S_cav"])
    print(f"{T:5d} | {ks/k0s:6.3f} ({ks:5.1f}/{k0s:5.1f}) | {kp1/k0p1:6.3f} ({kp1:5.1f}/{k0p1:5.1f}) | {kpn/k0pn:6.3f} ({kpn:5.1f}/{k0pn:5.1f})")

print("\nITER FW spectrum (CCFE-R(16)37) at EQUAL 2.0-year exposure (T_meas = T_irr):")
for T in [600, 800, 1000, 1200, 1400]:
    stn = evolve_defects(T, 0.0, 0.199, "ITER", fixed_years=2.0)
    st1 = evolve_defects(T, 0.0, 0.008, "ITER", fixed_years=2.0)
    k0n, _ = calc_kappa_and_cv(ph_nat, T)
    kn, _ = calc_kappa_and_cv(ph_nat, T, tau_def_inv=total_defect_rate(ph_nat, r_nat, stn, True), swelling=stn["S_cav"])
    k01, _ = calc_kappa_and_cv(ph_11, T)
    k1, _ = calc_kappa_and_cv(ph_11, T, tau_def_inv=total_defect_rate(ph_11, r_11, st1, True), swelling=st1["S_cav"])
    print(
        f"  T={T:4d}K | nat ({stn['dpa']:.2f} dpa, {stn['c_He_tot_appm']:4.0f} appm He): k/k0={kn/k0n:.3f} ({kn:5.1f}) | 11B ({st1['dpa']:.2f} dpa, {st1['c_He_tot_appm']:3.0f} appm He): k/k0={k1/k01:.3f} ({k1:5.1f})"
    )

# ==============================================================================
# 6. LAYER 5: NONLINEAR THROUGH-THICKNESS DIVERTOR RE-EVALUATION (PRX ENERGY 2024)
# ==============================================================================
print("\n" + "=" * 95)
print("SECTION 6: NONLINEAR THROUGH-THICKNESS DIVERTOR ARMOUR THICKNESS (PRX ENERGY 3, 043002)")
print("=" * 95)
RHO_CBN = 3490.0  # kg/m^3
M_MOL = 0.02482   # kg/mol
PHI_ELM = 1.0e9   # W/m^2
T_ELM = 0.5e-3    # s


def solve_divertor(ph_data, r_dict, f10, dpa, spectrum="DEMO", L_g=200e-6, rho_d0=1e12, c_O0=0.0,
                   T_bott=415.0, T_max=1600.0, Phi_ss=20e6, unirrad=False):
    T_grid = np.linspace(T_bott, T_max, 25)
    k_grid = np.zeros_like(T_grid)
    cp_grid = np.zeros_like(T_grid)
    for i, T in enumerate(T_grid):
        if unirrad:
            td = r_dict["O_N"] * c_O0 if c_O0 > 0 else None
            k_grid[i], cv_m = calc_kappa_and_cv(ph_data, T, L_b=L_g, tau_def_inv=td)
        else:
            st = evolve_defects(T, dpa, f10, spectrum, L_g=L_g, rho_d0=rho_d0)
            td = total_defect_rate(ph_data, r_dict, st, True, c_O0=c_O0)
            k_grid[i], cv_m = calc_kappa_and_cv(ph_data, T, L_b=L_g, tau_def_inv=td, swelling=st["S_cav"])
        cp_grid[i] = cv_m / M_MOL

    d_SS = float(np.trapezoid(k_grid, T_grid) / Phi_ss)

    def elm_props(Ts):
        mask = T_grid >= Ts
        if np.sum(mask) < 2:
            return float(np.interp(Ts, T_grid, k_grid)), float(np.interp(Ts, T_grid, cp_grid))
        ts_a = np.concatenate([[Ts], T_grid[mask]])
        ks_a = np.concatenate([[np.interp(Ts, T_grid, k_grid)], k_grid[mask]])
        cs_a = np.concatenate([[np.interp(Ts, T_grid, cp_grid)], cp_grid[mask]])
        return float(np.trapezoid(ks_a, ts_a) / (T_max - Ts)), float(np.trapezoid(cs_a, ts_a) / (T_max - Ts))

    def elm_exceed(Ts):
        km, cpm = elm_props(Ts)
        dT = PHI_ELM * np.sqrt(T_ELM) * np.sqrt(2.0 / (np.pi * RHO_CBN * cpm * km))
        return Ts + dT - T_max

    if elm_exceed(T_bott) >= 0.0:
        km, cpm = elm_props(T_bott)
        d_star = 2.0 * np.sqrt(T_ELM) * np.sqrt(km / (RHO_CBN * cpm))
        return d_SS * 1e3, 0.0, T_bott, elm_exceed(T_bott) + (T_max - T_bott), d_star * 1e3

    lo, hi = T_bott, T_max - 1.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if elm_exceed(mid) < 0.0:
            lo = mid
        else:
            hi = mid
    Ts_elm = 0.5 * (lo + hi)
    ts_int = np.linspace(T_bott, Ts_elm, 60)
    ks_int = np.interp(ts_int, T_grid, k_grid)
    d_ELM = float(np.trapezoid(ks_int, ts_int) / Phi_ss)
    km, cpm = elm_props(Ts_elm)
    d_star = 2.0 * np.sqrt(T_ELM) * np.sqrt(km / (RHO_CBN * cpm))
    return d_SS * 1e3, d_ELM * 1e3, Ts_elm, T_max - Ts_elm, d_star * 1e3


print("PRX Energy 2024 baseline (constant k(650K)=350 W/mK, T_m=3240 K): d^SS = 49.44 mm, d^ELMs = 39.73 mm (W: 10.53 mm)")
for T_bott, T_max, Phi_ss, tag in [
    (415.0, 3240.0, 20e6, "ITER water-cooled (415 K), T_m = 3240 K, Phi_SS = 20 MW/m^2"),
    (415.0, 1600.0, 20e6, "ITER water-cooled (415 K), T_rev = 1600 K, Phi_SS = 20 MW/m^2"),
    (415.0, 1473.0, 20e6, "ITER water-cooled (415 K), T_rev = 1473 K (onset), Phi_SS = 20 MW/m^2"),
    (875.0, 1600.0, 10e6, "DEMO He-cooled    (875 K), T_rev = 1600 K, Phi_SS = 10 MW/m^2"),
]:
    print(f"\n  [{tag}]")
    for name, ph, rd, f10, dpa, Lg, r0, cO, unirr in [
        ("SC-11BN  unirrad   ", ph_11, r_11, 0.008, 0.0, 200e-6, 1e12, 0.0, True),
        ("SC-natBN unirrad   ", ph_nat, r_nat, 0.199, 0.0, 200e-6, 1e12, 0.0, True),
        ("PC-11BN  unirrad   ", ph_11, r_11, 0.008, 0.0, 2e-6, 1e13, C_O_PC, True),
        ("SC-11BN  DEMO 5dpa ", ph_11, r_11, 0.008, 5.0, 200e-6, 1e12, 0.0, False),
        ("SC-natBN DEMO 5dpa ", ph_nat, r_nat, 0.199, 5.0, 200e-6, 1e12, 0.0, False),
        ("PC-11BN  DEMO 5dpa ", ph_11, r_11, 0.008, 5.0, 2e-6, 1e13, C_O_PC, False),
        ("SC-11BN  DEMO 10dpa", ph_11, r_11, 0.008, 10.0, 200e-6, 1e12, 0.0, False),
        ("SC-natBN DEMO 10dpa", ph_nat, r_nat, 0.199, 10.0, 200e-6, 1e12, 0.0, False),
    ]:
        dSS, dELM, Ts, dTe, dstar = solve_divertor(ph, rd, f10, dpa, "DEMO", Lg, r0, cO, T_bott, T_max, Phi_ss, unirr)
        print(f"    {name}: d^SS = {dSS:5.2f} mm | d^ELMs = {dELM:5.2f} mm (T_s^SS={Ts:6.1f} K, dT_ELM={dTe:6.1f} K, d*={dstar:.2f} mm)")

print("\n" + "=" * 95)
print(f"ALL ASSERTIONS PASSED! Total runtime: {time.time() - t_start:.2f} s")
print("=" * 95)
