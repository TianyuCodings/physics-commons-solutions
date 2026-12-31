#!/usr/bin/env python3
"""
Self-contained verification script for PC-000563 (PC-563):
  Proposed Spectator-Flavor Magneto-Exciton Mechanism for the Alternating
  Pfaffian / Anti-Pfaffian Sequence in Half-Filled Bernal Bilayer Graphene.

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no numba, no network, no external data).
Reproduces every analytical identity, published benchmark, screening-approximation audit,
untruncated 3-body finite-size scaling up to N_e = 10 (N_phi = 20), m <= 3..9 truncation
audit, exact 2-body Haldane pseudopotential (V_1, V_3, V_5) and full-Brillouin-zone
neutral-gap / PH-tunneling / CFL-competition audit across N_e = 6, 8, 10, raw-Fock-space
sign proof, N_e = 4 (N_phi = 8) exact N_exc = 0..3 two-flavor ED convergence study, audit
of the original N_exc <= 1 submission (full-state vs conditional overlaps, exact C_4 / K_x
symmetry classification, restored Q_{1,alpha}<->Q_{1,beta} term), and full exact N_exc <= 2
two-flavor four-orbital ED (dim = 77,369 per sector) on N_e = 6 (N_phi = 12) reported in
SOLUTION.md, README.md, and CHANGES.md.
"""
import os
# Single-threaded BLAS ensures fork-safety and optimal speed for batched small-block ops
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
import multiprocessing as mp
from math import factorial, comb
from itertools import combinations
import numpy as np
from scipy.special import eval_genlaguerre, roots_laguerre, j0
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh, LinearOperator

# =============================================================================
# Physical Constants & Published Bernal BLG 4-Band SWM Parameters
#   Jung & MacDonald, PRB 89, 035405 (2014) [arXiv:1309.5429]
#   Hunt et al., Nature Communications 8, 948 (2017) [arXiv:1607.06461]
#   Zibrov et al., Nature 549, 360 (2017) [arXiv:1611.07113]
#   Assouline et al., PRL 132, 046603 (2024) [arXiv:2308.05729]
# =============================================================================
GAMMA0 = 2.61      # eV
GAMMA1 = 0.361     # eV
GAMMA4 = 0.138     # eV
DELTA_P = 0.015    # eV
A_LAT = 2.46e-10   # m
HBAR = 1.054571817e-34
E_CHG = 1.602176634e-19
EPS0 = 8.8541878128e-12
KB = 1.380649e-23
EPS_PERP = 3.15
EPS_PAR = 6.6
BETA_HBN = np.sqrt(EPS_PAR / EPS_PERP)


def blg_scales(B_tesla, eps_hbn=4.5):
    lB = np.sqrt(HBAR / (E_CHG * B_tesla))
    v0 = (np.sqrt(3.0) / 2.0) * A_LAT * GAMMA0 * E_CHG / HBAR
    hw0_eV = (HBAR * v0 * np.sqrt(2.0) / lB) / E_CHG
    hwc_eV = (hw0_eV**2) / GAMMA1
    Ec_eV = E_CHG / (4.0 * np.pi * EPS0 * eps_hbn * lB)
    return lB, hw0_eV, hwc_eV, Ec_eV


def solve_blg_4band(B_tesla, u_eV=0.0, valley=+1, n_max=10):
    lB, hw0, hwc, _ = blg_scales(B_tesla)
    u = u_eV * valley
    eta4 = -GAMMA4 / GAMMA0
    states = [{'M': 0, 'E': u / 2.0, 'tag': 'ZLL_0', 'comp': [(0, 0, 1.0)]}]
    H1 = np.array([
        [u / 2.0,      hw0,              eta4 * hw0],
        [hw0,          u / 2.0 + DELTA_P, GAMMA1],
        [eta4 * hw0,   GAMMA1,          -u / 2.0 + DELTA_P]
    ], dtype=float)
    evals, evecs = np.linalg.eigh(H1)
    idx_zll = int(np.argmin(np.abs(evals)))
    for k in range(3):
        v = evecs[:, k]
        if v[0] < 0:
            v = -v
        tag = 'ZLL_1' if k == idx_zll else ('DIMER_-' if evals[k] < 0 else 'DIMER_+')
        states.append({'M': 1, 'E': evals[k], 'tag': tag,
                       'comp': [(0, 1, v[0]), (2, 0, v[1]), (3, 0, v[2])]})
    for M in range(2, n_max + 1):
        sM, sMm1 = np.sqrt(M), np.sqrt(M - 1)
        HM = np.array([
            [u / 2.0,     0.0,              hw0 * sM,         eta4 * hw0 * sM],
            [0.0,        -u / 2.0,          eta4 * hw0 * sMm1, hw0 * sMm1],
            [hw0 * sM,    eta4 * hw0 * sMm1, u / 2.0 + DELTA_P, GAMMA1],
            [eta4*hw0*sM, hw0 * sMm1,       GAMMA1,          -u / 2.0 + DELTA_P]
        ], dtype=float)
        evals, evecs = np.linalg.eigh(HM)
        for k in range(4):
            v = evecs[:, k]
            states.append({'M': M, 'E': evals[k], 'tag': f'M{M}_{k}',
                           'comp': [(0, M, v[0]), (1, M - 2, v[1]), (2, M - 1, v[2]), (3, M - 1, v[3])]})
    return states


def F_osc(np_idx, n_idx, qx, qy):
    z = -1j * (qx - 1j * qy) / np.sqrt(2.0)
    x = 0.5 * (qx * qx + qy * qy)
    if np_idx >= n_idx:
        d = np_idx - n_idx
        return np.sqrt(factorial(n_idx) / factorial(np_idx)) * (z**d) * eval_genlaguerre(n_idx, d, x) * np.exp(-0.5 * x)
    d = n_idx - np_idx
    return np.sqrt(factorial(np_idx) / factorial(n_idx)) * ((-np.conj(z))**d) * eval_genlaguerre(np_idx, d, x) * np.exp(-0.5 * x)


def G_gc(np_idx, n_idx, qx, qy):
    w = -1j * (qx + 1j * qy) / np.sqrt(2.0)
    x = 0.5 * (qx * qx + qy * qy)
    if np_idx >= n_idx:
        d = np_idx - n_idx
        return np.sqrt(factorial(n_idx) / factorial(np_idx)) * (w**d) * eval_genlaguerre(n_idx, d, x) * np.exp(-0.5 * x)
    d = n_idx - np_idx
    return np.sqrt(factorial(np_idx) / factorial(n_idx)) * ((-np.conj(w))**d) * eval_genlaguerre(np_idx, d, x) * np.exp(-0.5 * x)


def F_blg(st_bra, st_ket, qx, qy):
    res = np.zeros_like(qx, dtype=complex)
    for (sub1, n1, c1) in st_bra['comp']:
        for (sub2, n2, c2) in st_ket['comp']:
            if sub1 == sub2:
                res += np.conj(c1) * c2 * F_osc(n1, n2, qx, qy)
    return res


def F_blg_zll(a, b, qx, qy, Theta):
    c, s = np.cos(Theta), np.sin(Theta)
    if a == 0 and b == 0:
        return F_osc(0, 0, qx, qy)
    if a == 1 and b == 1:
        return (c**2) * F_osc(1, 1, qx, qy) + (s**2) * F_osc(0, 0, qx, qy)
    if a == 0 and b == 1:
        return c * F_osc(0, 1, qx, qy)
    if a == 1 and b == 0:
        return c * F_osc(1, 0, qx, qy)
    raise ValueError


def V_blg_times_q(q, B_tesla, screened=True, d_gate_nm=50.0, a_scr_frac=0.38, eps_hbn=4.5):
    lB, hw0, hwc, Ec = blg_scales(B_tesla, eps_hbn=eps_hbn)
    if not screened:
        return 2.0 * np.pi * np.ones_like(q, dtype=float)
    d_over_lB = (d_gate_nm * 1e-9) / lB
    qV0 = 2.0 * np.pi * np.tanh(BETA_HBN * d_over_lB * q)
    a_scr = a_scr_frac * (Ec / hwc)
    q_safe = np.maximum(q, 1e-12)
    denom = 1.0 + a_scr * (qV0 / q_safe) * (4.0 * np.log(4.0) / (2.0 * np.pi)) * np.tanh(0.62 * q_safe**2)
    return qV0 / denom


def laughlin_3fermion_state(k, l):
    m = 2 * k + 3 * l
    coeffs = {}
    for p in range(k + 1):
        for q in range(3 * l + 1):
            if q % 2 == 0:
                continue
            sgn = 1.0 if ((q - 1) // 2) % 2 == 0 else -1.0
            f = comb(k, p) * comb(3 * l, q) * sgn
            nb = q + 2 * p
            na = m - nb
            coeffs[(na, nb)] = coeffs.get((na, nb), 0.0) + f
    vec = {}
    norm2 = 0.0
    for (na, nb), f in coeffs.items():
        if abs(f) > 1e-14:
            c = f * np.sqrt(float(factorial(na) * factorial(nb)))
            vec[(na, nb)] = c
            norm2 += c * c
    norm = np.sqrt(norm2)
    for key in vec:
        vec[key] /= norm
    return m, vec


def compute_V3_q1q2(kernel_times_q1q2_fn, states_kl, n_q=26, n_phi=32, scale_q=0.45):
    u, w = roots_laguerre(n_q)
    q_1d = u * scale_q
    wq_1d = w * scale_q * np.exp(u)
    phi_1d = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    dphi = 2.0 * np.pi / n_phi
    Q1 = q_1d[:, None, None]
    Q2 = q_1d[None, :, None]
    PHI = phi_1d[None, None, :]
    q1x, q1y, q2x, q2y = np.broadcast_arrays(Q1, np.zeros_like(Q1), Q2 * np.cos(PHI), Q2 * np.sin(PHI))
    qax = np.sqrt(1.5) * (q1x + q2x)
    qay = np.sqrt(1.5) * (q1y + q2y)
    qbx = (q1x - q2x) / np.sqrt(2.0)
    qby = (q1y - q2y) / np.sqrt(2.0)
    K_grid = kernel_times_q1q2_fn(q1x, q1y, q2x, q2y)
    meas = (wq_1d[:, None, None] * wq_1d[None, :, None] * dphi) / (8.0 * np.pi**3)
    KW = K_grid * meas
    vecs = [laughlin_3fermion_state(k, l) for (k, l) in states_kl]
    needed_a, needed_b = set(), set()
    for i1, (m1, v1) in enumerate(vecs):
        for i2, (m2, v2) in enumerate(vecs):
            if m1 != m2:
                continue
            for (na1, nb1) in v1:
                for (na2, nb2) in v2:
                    needed_a.add((na1, na2))
                    needed_b.add((nb1, nb2))
    Ga = {pair: G_gc(pair[0], pair[1], qax, qay) for pair in needed_a}
    Gb = {pair: G_gc(pair[0], pair[1], qbx, qby) for pair in needed_b}
    results = {}
    for i1, (m1, v1) in enumerate(vecs):
        for i2, (m2, v2) in enumerate(vecs):
            if m1 != m2:
                continue
            M_grid = np.zeros_like(q1x, dtype=complex)
            for (na1, nb1), c1 in v1.items():
                for (na2, nb2), c2 in v2.items():
                    M_grid += (c1 * c2) * Ga[(na1, na2)] * Gb[(nb1, nb2)]
            results[(states_kl[i1], states_kl[i2])] = np.sum(KW * M_grid)
    return results


def compute_hf_and_exciton(B_tesla, u_eV=0.0, valley=+1, d_gate_nm=50.0, a_scr_frac=0.38, eps_hbn=4.5, n_q_int=100):
    lB, hw0, hwc, Ec = blg_scales(B_tesla, eps_hbn=eps_hbn)
    sts = solve_blg_4band(B_tesla, u_eV=u_eV, valley=valley, n_max=10)
    s0 = [s for s in sts if s['tag'] == 'ZLL_0'][0]
    s1 = [s for s in sts if s['tag'] == 'ZLL_1'][0]
    dE_bare = (s1['E'] - s0['E']) / Ec
    u, w = roots_laguerre(n_q_int)
    p = u * 0.25
    wp = w * 0.25 * np.exp(u)
    pV = V_blg_times_q(p, B_tesla, screened=True, d_gate_nm=d_gate_nm, a_scr_frac=a_scr_frac, eps_hbn=eps_hbn)
    F00 = np.real(F_blg(s0, s0, p, np.zeros_like(p)))
    F11 = np.real(F_blg(s1, s1, p, np.zeros_like(p)))
    F10_sq = np.abs(F_blg(s1, s0, p, np.zeros_like(p)))**2
    id_err = float(np.max(np.abs((F00**2 - F10_sq) - F11 * F00)))
    meas = (pV / (2.0 * np.pi)) * wp
    E_self = float(np.sum(meas * (F00**2 - F10_sq)))
    E_half_shift = float(0.5 * np.sum(meas * (F10_sq - F11**2)))
    dE_HF_spec = dE_bare + E_self
    dE_HF_act = dE_HF_spec + E_half_shift
    integrand_base = meas * F11 * F00

    def E_exc_irr(q_arr):
        q_flat = np.asarray(q_arr, dtype=float)
        orig_shape = q_flat.shape
        qf = q_flat.ravel()
        out = np.empty_like(qf)
        for i0 in range(0, len(qf), 2000):
            qc = qf[i0:i0 + 2000]
            out[i0:i0 + 2000] = dE_bare + E_self - j0(qc[:, None] * p[None, :]) @ integrand_base
        return out.reshape(orig_shape)

    # Self-consistent static omega=0 BSE-0 (SC-BSE-0)
    V0_p = pV / np.maximum(p, 1e-12)
    V_sc_p = V0_p.copy()
    for _ in range(50):
        mg_sc = (p * V_sc_p / (2.0 * np.pi)) * wp
        E_sc_p = dE_bare + np.sum(mg_sc * (F00**2 - F10_sq)) - j0(p[:, None] * p[None, :]) @ (mg_sc * F11 * F00)
        V_new = V0_p / (1.0 + V0_p * (1.0 / np.pi) * F10_sq / E_sc_p)
        V_sc_p = 0.5 * V_sc_p + 0.5 * V_new
    mg_sc = (p * V_sc_p / (2.0 * np.pi)) * wp
    E_self_sc = float(np.sum(mg_sc * (F00**2 - F10_sq)))
    base_sc = mg_sc * F11 * F00

    def E_exc_sc(q_arr):
        q_flat = np.asarray(q_arr, dtype=float)
        orig_shape = q_flat.shape
        qf = q_flat.ravel()
        out = np.empty_like(qf)
        for i0 in range(0, len(qf), 2000):
            qc = qf[i0:i0 + 2000]
            out[i0:i0 + 2000] = dE_bare + E_self_sc - j0(qc[:, None] * p[None, :]) @ base_sc
        return out.reshape(orig_shape)

    return {
        'Ec': Ec, 'hwc': hwc, 'dE_bare': dE_bare, 'E_self': E_self, 'E_half_shift': E_half_shift,
        'dE_HF_spec': dE_HF_spec, 'dE_HF_act': dE_HF_act, 'id_err': id_err,
        'E_exc_irr': E_exc_irr, 'E_exc_sc': E_exc_sc, 's0': s0, 's1': s1, 'sts': sts
    }


def bar_rho_single(Nphi, s, t):
    M = np.zeros((Nphi, Nphi), dtype=complex)
    for j in range(Nphi):
        M[(j + t) % Nphi, j] = np.exp(-1j * np.pi * s * (2 * j + t) / Nphi)
    return M


def umklapp_sign(N, s, t):
    sr, tr = s % N, t % N
    ms, mt = (s - sr) // N, (t - tr) // N
    return np.exp(-1j * np.pi * (sr * mt + ms * tr + ms * mt * N))


def shift_mask_by_2(mask, Nphi):
    bits = [(j + 2) % Nphi for j in range(Nphi) if mask & (1 << j)]
    inv = sum(1 for a in range(len(bits)) for b in range(a + 1, len(bits)) if bits[a] > bits[b])
    nm = 0
    for b in bits:
        nm |= (1 << b)
    return nm, (-1) ** inv


def shift_2orb_by_2(mask, Nphi):
    bits = []
    for orb in (0, 1):
        base = orb * Nphi
        for j in range(Nphi):
            if mask & (1 << (base + j)):
                bits.append(base + ((j + 2) % Nphi))
    inv = sum(1 for a in range(len(bits)) for b in range(a + 1, len(bits)) if bits[a] > bits[b])
    nm = 0
    for b in bits:
        nm |= (1 << b)
    return nm, (-1) ** inv


def build_2d_momentum_basis(Nphi, Ne, Ky, Kx):
    visited = set()
    orbits = []
    mask_to_orb = {}
    for comb_t in combinations(range(Nphi), Ne):
        if (sum(comb_t) % Nphi) != Ky:
            continue
        m0 = 0
        for j in comb_t:
            m0 |= (1 << j)
        if m0 in visited:
            continue
        chain = []
        m = m0
        sgn_acc = 1
        while True:
            visited.add(m)
            chain.append((m, sgn_acc))
            m_next, s_step = shift_mask_by_2(m, Nphi)
            sgn_acc *= s_step
            if m_next == m0:
                break
            m = m_next
        L_orb = len(chain)
        if abs(sgn_acc * np.exp(1j * 2.0 * np.pi * Kx * L_orb / Ne) - 1.0) > 1e-10:
            continue
        orb_idx = len(orbits)
        norm = 1.0 / np.sqrt(L_orb)
        members = []
        for r, (mk, sg) in enumerate(chain):
            c = norm * sg * np.exp(1j * 2.0 * np.pi * Kx * r / Ne)
            members.append((mk, c))
            mask_to_orb[mk] = (orb_idx, c)
        orbits.append(members)
    return orbits, mask_to_orb


def build_pf_apf_2d(Nphi, Ne, Ky, Kx, n_grid=12):
    orbits, mask_to_orb = build_2d_momentum_basis(Nphi, Ne, Ky, Kx)
    dim = len(orbits)
    L = np.sqrt(2.0 * np.pi * Nphi)
    triples = list(combinations(range(Nphi), 3))
    trip_idx = {tr: idx for idx, tr in enumerate(triples)}
    rem_map = {}
    orb_trans = []
    for col, members in enumerate(orbits):
        t_dict = {}
        for (mask, c_orb) in members:
            bits = [j for j in range(Nphi) if mask & (1 << j)]
            for idx3 in combinations(range(Ne), 3):
                i1, i2, i3 = idx3
                j1, j2, j3 = bits[i1], bits[i2], bits[i3]
                m_rem = mask ^ (1 << j1) ^ (1 << j2) ^ (1 << j3)
                r_idx = rem_map.get(m_rem, None)
                if r_idx is None:
                    r_idx = len(rem_map)
                    rem_map[m_rem] = r_idx
                key = (r_idx, trip_idx[(j1, j2, j3)])
                t_dict[key] = t_dict.get(key, 0.0j) + c_orb * ((-1) ** (i1 + i2 + i3 - 3))
        orb_trans.append(list(t_dict.items()))
    n_rem = len(rem_map)
    xs2 = np.linspace(0.0, L, n_grid, endpoint=False)
    ys = np.linspace(0.0, L, n_grid, endpoint=False)
    n_pts = n_grid * n_grid
    pts_x = np.repeat(xs2, n_grid)
    pts_y = np.tile(ys, n_grid)
    norm = 1.0 / np.sqrt(L * np.sqrt(np.pi))
    p0c = np.zeros((n_pts, Nphi), dtype=complex)
    p1c = np.zeros((n_pts, Nphi), dtype=complex)
    p2c = np.zeros((n_pts, Nphi), dtype=complex)
    for j in range(Nphi):
        s0 = np.zeros(n_pts, dtype=complex)
        s1 = np.zeros(n_pts, dtype=complex)
        s2 = np.zeros(n_pts, dtype=complex)
        for n in range(-3, 4):
            X = (2.0 * np.pi / L) * (j + n * Nphi)
            dx = pts_x - X
            w = np.exp(1j * X * pts_y - 0.5 * dx * dx)
            s0 += w
            s1 += dx * w
            s2 += (dx * dx) * w
        p0c[:, j] = norm * s0
        p1c[:, j] = norm * s1
        p2c[:, j] = norm * s2
    det3c = np.zeros((n_pts, len(triples)), dtype=complex)
    for idx, (j1, j2, j3) in enumerate(triples):
        det3c[:, idx] = (p0c[:, j1] * (p1c[:, j2] * p2c[:, j3] - p1c[:, j3] * p2c[:, j2])
                         - p0c[:, j2] * (p1c[:, j1] * p2c[:, j3] - p1c[:, j3] * p2c[:, j1])
                         + p0c[:, j3] * (p1c[:, j1] * p2c[:, j2] - p1c[:, j2] * p2c[:, j1]))
    rows_r, cols_c, tids, vals_v = [], [], [], []
    for col, items in enumerate(orb_trans):
        for ((r_idx, tid), cv) in items:
            if abs(cv) > 1e-15:
                rows_r.append(r_idx)
                cols_c.append(col)
                tids.append(tid)
                vals_v.append(cv)
    rows_r = np.array(rows_r, dtype=np.int32)
    cols_c = np.array(cols_c, dtype=np.int32)
    tids = np.array(tids, dtype=np.int32)
    vals_v = np.array(vals_v, dtype=complex)
    H_MR = np.zeros((dim, dim), dtype=complex)
    for ip in range(n_pts):
        A = csr_matrix((vals_v * det3c[ip, tids], (rows_r, cols_c)), shape=(n_rem, dim))
        H_MR += (L * L / n_pts) * (A.conj().T @ A).toarray()
    ev, ec = np.linalg.eigh(H_MR)
    assert abs(ev[0]) < 1e-6 and ev[1] > 1e-4, f"MR E0={ev[0]}, E1={ev[1]}"
    psi_pf = ec[:, 0]
    full = (1 << Nphi) - 1
    Ky_ph = (Nphi * (Nphi - 1) // 2 - Ky) % Nphi
    need_shift = (Ky_ph != Ky)
    C = np.zeros((dim, dim), dtype=complex)
    for col, members in enumerate(orbits):
        for (m, c_orb) in members:
            mc = full ^ m
            inv = sum((mc & ((1 << j) - 1)).bit_count() for j in range(Nphi) if m & (1 << j))
            sgn = (-1) ** inv
            if need_shift:
                bits = [(j + 1) % Nphi for j in range(Nphi) if mc & (1 << j)]
                inv_s = sum(1 for a in range(len(bits)) for b in range(a + 1, len(bits)) if bits[a] > bits[b])
                sgn *= (-1) ** inv_s
                mc = 0
                for b in bits:
                    mc |= (1 << b)
            row, c_row = mask_to_orb[mc]
            C[row, col] += np.conj(c_row) * np.conj(c_orb) * sgn
    assert np.max(np.abs(C.conj().T @ C - np.eye(dim))) < 1e-12
    psi_apf = C @ np.conj(psi_pf)
    ov_sq = float(abs(np.vdot(psi_pf, psi_apf))**2)
    return orbits, mask_to_orb, H_MR, psi_pf, psi_apf, ov_sq


def compute_dS3_fast(Nphi, Ne, Ky, orbits, pf_2d, apf_2d):
    """Exact S3(Pf) - S3(aPf) via pure-numpy vectorized transitions & BLAS GEMM."""
    all_st = {}
    for ky in range(Nphi):
        st = [sum(1 << j for j in c) for c in combinations(range(Nphi), Ne) if (sum(c) % Nphi) == ky]
        st.sort()
        all_st[ky] = np.array(st, dtype=np.int32)

    def expand_vec(v_2d):
        arr = all_st[Ky]
        v = np.zeros(len(arr), dtype=complex)
        for a, mems in enumerate(orbits):
            va = v_2d[a]
            if abs(va) < 1e-15:
                continue
            for (m, cm) in mems:
                v[np.searchsorted(arr, m)] += va * cm
        return v

    pop10 = np.array([bin(x).count('1') for x in range(1024)], dtype=np.int8)

    def popcount_vec(arr):
        return pop10[arr & 1023] + pop10[(arr >> 10) & 1023]

    def get_trans(st_in, st_out, t, j):
        jp = (j + t) % Nphi
        has_j = (st_in & (1 << j)) != 0
        m1 = st_in[has_j] ^ (1 << j)
        no_jp = (m1 & (1 << jp)) == 0
        cols = np.nonzero(has_j)[0][no_jp]
        m1_ok = m1[no_jp]
        m2 = m1_ok | (1 << jp)
        rows = np.searchsorted(st_out, m2)
        p1 = popcount_vec(st_in[cols] & ((1 << j) - 1))
        p2 = popcount_vec(m1_ok & ((1 << jp) - 1))
        sgns = np.where(((p1 + p2) & 1) == 0, 1.0, -1.0)
        return cols, rows, sgns

    trans = {}
    for ky in range(Nphi):
        st_in = all_st[ky]
        for t in range(Nphi):
            st_out = all_st[(ky + t) % Nphi]
            for j in range(Nphi):
                trans[(ky, t, j)] = get_trans(st_in, st_out, t, j)

    s_arr = np.arange(Nphi)[:, None]
    j_arr = np.arange(Nphi)[None, :]
    exp_tab = {t: np.exp(-1j * np.pi * s_arr * (2 * j_arr + t) / Nphi) for t in range(Nphi)}

    def calc_S3(v_psi):
        W = {}
        for t in range(Nphi):
            ky_out = (Ky + t) % Nphi
            d_out = len(all_st[ky_out])
            U = np.zeros((Nphi, d_out), dtype=complex)
            for j in range(Nphi):
                cols, rows, sgns = trans[(Ky, t, j)]
                U[j, rows] = sgns * v_psi[cols]
            W[t] = exp_tab[t] @ U
        S3 = np.zeros((Nphi, Nphi, Nphi, Nphi), dtype=complex)
        for t1 in range(Nphi):
            ky1 = (Ky + t1) % Nphi
            W1 = W[t1]
            for t2 in range(Nphi):
                t12 = (t1 + t2) % Nphi
                W12c = np.conj(W[t12])
                B = np.empty((Nphi, Nphi, Nphi), dtype=complex)
                for j in range(Nphi):
                    cols, rows, sgns = trans[(ky1, t2, j)]
                    B[j] = (W12c[:, rows] * sgns[None, :]) @ W1[:, cols].T
                G = np.tensordot(exp_tab[t2], B, axes=([1], [0]))
                t3 = (-t1 - t2) % Nphi
                for s1 in range(Nphi):
                    for s2 in range(Nphi):
                        s12 = (s1 + s2) % Nphi
                        s3 = (-s1 - s2) % Nphi
                        ph = umklapp_sign(Nphi, -s3, -t3)
                        S3[s1, t1, s2, t2] = np.conj(ph) * G[s2, s12, s1]
        return S3

    return calc_S3(expand_vec(pf_2d)) - calc_S3(expand_vec(apf_2d))


def build_torus_triples(Nphi, dS3, q_cut=6):
    L = np.sqrt(2.0 * np.pi * Nphi)
    A = 2.0 * np.pi * Nphi
    qs = [(s, t, 2 * np.pi * s / L, 2 * np.pi * t / L, np.hypot(2 * np.pi * s / L, 2 * np.pi * t / L))
          for s in range(-q_cut, q_cut + 1) for t in range(-q_cut, q_cut + 1)
          if (s != 0 or t != 0) and np.hypot(2 * np.pi * s / L, 2 * np.pi * t / L) <= 5.5]
    q_idx = {(s, t): i for i, (s, t, _, _, _) in enumerate(qs)}
    sv = np.array([x[0] for x in qs])
    tv = np.array([x[1] for x in qs])
    qxv = np.array([x[2] for x in qs])
    qyv = np.array([x[3] for x in qs])
    qv = np.array([x[4] for x in qs])
    uv = np.array([umklapp_sign(Nphi, s, t) for s, t in zip(sv, tv)])
    sr, tr = sv % Nphi, tv % Nphi
    i1l, i2l, i3l = [], [], []
    for a in range(len(qs)):
        for b in range(len(qs)):
            c = q_idx.get((-sv[a] - sv[b], -tv[a] - tv[b]), -1)
            if c >= 0:
                i1l.append(a)
                i2l.append(b)
                i3l.append(c)
    i1, i2, i3 = np.array(i1l), np.array(i2l), np.array(i3l)
    ds3v = (uv[i1] * uv[i2] * uv[i3]) * dS3[sr[i1], tr[i1], sr[i2], tr[i2]]
    cross = qxv[i1] * qyv[i2] - qyv[i1] * qxv[i2]
    return A, qxv, qyv, qv, i1, i2, i3, ds3v, cross


def build_H2b_2d(Nphi, Ne, V_tens, orbits, mask_to_orb):
    dim = len(orbits)
    H = np.zeros((dim, dim), dtype=complex)
    for col, members in enumerate(orbits):
        m0, c0 = members[0]
        L_orb = len(members)
        bits = [j for j in range(Nphi) if m0 & (1 << j)]
        for ia in range(Ne):
            j3 = bits[ia]
            for ib in range(ia + 1, Ne):
                j4 = bits[ib]
                sr = (-1) ** (ia + ib - 1)
                mr = m0 ^ (1 << j3) ^ (1 << j4)
                for dt in range(Nphi):
                    j1, j2 = (j3 + dt) % Nphi, (j4 - dt) % Nphi
                    if j1 == j2 or (mr & (1 << j1)) or (mr & (1 << j2)):
                        continue
                    val = 0.5 * (V_tens[j3, j4, dt] - V_tens[j4, j3, (j1 - j4) % Nphi])
                    if abs(val) < 1e-14:
                        continue
                    s2 = (mr & ((1 << j2) - 1)).bit_count()
                    m1 = mr | (1 << j2)
                    s1 = (m1 & ((1 << j1) - 1)).bit_count()
                    m2 = m1 | (1 << j1)
                    hit = mask_to_orb.get(m2, None)
                    if hit is None:
                        continue
                    row, cr = hit
                    H[row, col] += L_orb * np.conj(cr) * c0 * sr * ((-1) ** (s1 + s2)) * val
    return H


def subspace_ov(psi, v1, v2):
    Q, _ = np.linalg.qr(np.column_stack([v1, v2]))
    return float(np.linalg.norm(Q.conj().T @ psi)**2)


def apply_one_body(states_in, idx_out, M_single):
    Norb = M_single.shape[0]
    H = np.zeros((len(idx_out), len(states_in)), dtype=complex)
    nz = [(i, j, M_single[i, j]) for i in range(Norb) for j in range(Norb) if abs(M_single[i, j]) > 1e-14]
    for col, mask in enumerate(states_in):
        for (i, j, val) in nz:
            if not (mask & (1 << j)):
                continue
            m1 = mask ^ (1 << j)
            if m1 & (1 << i):
                continue
            m2 = m1 | (1 << i)
            row = idx_out.get(m2, None)
            if row is None:
                continue
            sgn = (-1) ** ((mask & ((1 << j) - 1)).bit_count() + (m1 & ((1 << i) - 1)).bit_count())
            H[row, col] += sgn * val
    return H


def build_H_MR_ky(Nphi, Ne, Ky, n_grid=12):
    states = [sum(1 << j for j in c) for c in combinations(range(Nphi), Ne) if (sum(c) % Nphi) == Ky]
    idx_map = {m: i for i, m in enumerate(states)}
    dim = len(states)
    L = np.sqrt(2.0 * np.pi * Nphi)
    xs = np.linspace(0, L, n_grid, endpoint=False)
    ys = np.linspace(0, L, n_grid, endpoint=False)
    pts = [(x, y) for x in xs for y in ys]
    n_pts = len(pts)
    p0 = np.zeros((n_pts, Nphi), dtype=complex)
    p1 = np.zeros((n_pts, Nphi), dtype=complex)
    p2 = np.zeros((n_pts, Nphi), dtype=complex)
    norm = 1.0 / np.sqrt(L * np.sqrt(np.pi))
    for ip, (x, y) in enumerate(pts):
        for j in range(Nphi):
            s0 = s1 = s2 = 0.0j
            for n in range(-4, 5):
                X = (2.0 * np.pi / L) * (j + n * Nphi)
                dx = x - X
                w = np.exp(1j * X * y - 0.5 * dx * dx)
                s0 += w
                s1 += dx * w
                s2 += (dx * dx) * w
            p0[ip, j] = norm * s0
            p1[ip, j] = norm * s1
            p2[ip, j] = norm * s2
    rem_map = {}
    trans = []
    for col, mask in enumerate(states):
        bits = [j for j in range(Nphi) if mask & (1 << j)]
        t_list = []
        for idx3 in combinations(range(Ne), 3):
            i1, i2, i3 = idx3
            j1, j2, j3 = bits[i1], bits[i2], bits[i3]
            m_rem = mask ^ (1 << j1) ^ (1 << j2) ^ (1 << j3)
            if m_rem not in rem_map:
                rem_map[m_rem] = len(rem_map)
            t_list.append((rem_map[m_rem], j1, j2, j3, (-1) ** (i1 + i2 + i3 - 3)))
        trans.append(t_list)
    n_rem = len(rem_map)
    triples = list(combinations(range(Nphi), 3))
    trip_idx = {tr: idx for idx, tr in enumerate(triples)}
    det3 = np.zeros((n_pts, len(triples)), dtype=complex)
    for idx, (j1, j2, j3) in enumerate(triples):
        det3[:, idx] = (p0[:, j1] * (p1[:, j2] * p2[:, j3] - p1[:, j3] * p2[:, j2])
                        - p0[:, j2] * (p1[:, j1] * p2[:, j3] - p1[:, j3] * p2[:, j1])
                        + p0[:, j3] * (p1[:, j1] * p2[:, j2] - p1[:, j2] * p2[:, j1]))
    H_MR = np.zeros((dim, dim), dtype=complex)
    for ip in range(n_pts):
        A = np.zeros((n_rem, dim), dtype=complex)
        d_ip = det3[ip]
        for col, t_list in enumerate(trans):
            for (r_idx, j1, j2, j3, sgn) in t_list:
                A[r_idx, col] += sgn * d_ip[trip_idx[(j1, j2, j3)]]
        H_MR += (L * L / n_pts) * (A.conj().T @ A)
    return states, idx_map, H_MR


# =============================================================================
# PURE NUMPY+SCIPY EXACT 2D-MOMENTUM MULTI-EXCITATION TWO-FLAVOR ED ENGINE
# =============================================================================
def build_orbits_selective(Nphi, Ne_half, Ne_base, n_max, target_n2_sectors=None):
    full = (1 << Nphi) - 1
    orbits = {}
    mask_map = {}
    need_ky_n2 = {ky for (_, ky) in target_n2_sectors} if target_n2_sectors is not None else None
    for n in range(n_max + 1):
        for kx in range(Ne_half):
            for ky in range(Nphi):
                orbits[(n, kx, ky)] = []
                mask_map[(n, kx, ky)] = {}
        by_ky = [[] for _ in range(Nphi)]
        for hc in combinations(range(Nphi), n):
            m0 = full
            for h in hc:
                m0 ^= (1 << h)
            sh = sum(hc)
            for ec in combinations(range(Nphi), Ne_base + n):
                ky = (sum(ec) - sh) % Nphi
                if n == 2 and need_ky_n2 is not None and ky not in need_ky_n2:
                    continue
                m1 = 0
                for j in ec:
                    m1 |= (1 << j)
                by_ky[ky].append(m0 | (m1 << Nphi))
        for ky in range(Nphi):
            if not by_ky[ky]:
                continue
            visited = set()
            chains = []
            for m0 in by_ky[ky]:
                if m0 in visited:
                    continue
                chain = []
                m = m0
                sgn_acc = 1
                while True:
                    visited.add(m)
                    chain.append((m, sgn_acc))
                    mn, ss = shift_2orb_by_2(m, Nphi)
                    sgn_acc *= ss
                    if mn == m0:
                        break
                    m = mn
                chains.append((chain, sgn_acc))
            for kx in range(Ne_half):
                if n == 2 and target_n2_sectors is not None and (kx, ky) not in target_n2_sectors:
                    continue
                orb_list = []
                mp_o = {}
                for chain, sgn_cyc in chains:
                    L_orb = len(chain)
                    if abs(sgn_cyc * np.exp(1j * 2.0 * np.pi * kx * L_orb / Ne_half) - 1.0) > 1e-10:
                        continue
                    oidx = len(orb_list)
                    norm = 1.0 / np.sqrt(L_orb)
                    mems = []
                    for r, (mk, sg) in enumerate(chain):
                        c = norm * sg * np.exp(1j * 2.0 * np.pi * kx * r / Ne_half)
                        mems.append((mk, c))
                        mp_o[mk] = (oidx, c)
                    orb_list.append(mems)
                orbits[(n, kx, ky)] = orb_list
                mask_map[(n, kx, ky)] = mp_o
    return orbits, mask_map


def build_rho_ab_superfast(Nphi, Ne_half, orbs_dict, mp_dict, n_max, skip_n2_diag_nonzero_q=True):
    R = {}
    sr_v = np.arange(Nphi)[:, None]
    j_v = np.arange(Nphi)[None, :]
    exp_tab = [np.exp(-1j * np.pi * sr_v * (2 * j_v + tr) / Nphi) for tr in range(Nphi)]

    def do_ab(a, b):
        for tr in range(Nphi):
            et = exp_tab[tr]
            for kx_in in range(Ne_half):
                for ky_in in range(Nphi):
                    ky_out = (ky_in + tr) % Nphi
                    for n_in in range(n_max + 1):
                        n_out = n_in + (a - b)
                        if n_out < 0 or n_out > n_max:
                            continue
                        orbs_in = orbs_dict[(n_in, kx_in, ky_in)]
                        d_in = len(orbs_in)
                        if d_in == 0:
                            continue
                        trans_list = []
                        for col, mems in enumerate(orbs_in):
                            m0, c0 = mems[0]
                            L_orb = len(mems)
                            for j in range(Nphi):
                                bj = b * Nphi + j
                                if not (m0 & (1 << bj)):
                                    continue
                                m1 = m0 ^ (1 << bj)
                                jp = (j + tr) % Nphi
                                bi = a * Nphi + jp
                                if m1 & (1 << bi):
                                    continue
                                m2 = m1 | (1 << bi)
                                sgn = (-1) ** ((m0 & ((1 << bj) - 1)).bit_count() + (m1 & ((1 << bi) - 1)).bit_count())
                                trans_list.append((col, j, m2, L_orb * c0 * sgn))
                        if not trans_list:
                            continue
                        for kx_out in range(Ne_half):
                            mp_o = mp_dict[(n_out, kx_out, ky_out)]
                            if not mp_o:
                                continue
                            d_out = len(orbs_dict[(n_out, kx_out, ky_out)])
                            sr0 = (kx_in - kx_out) % Ne_half
                            srs = [sr0 + k * Ne_half for k in range(Nphi // Ne_half)]
                            valid_srs = []
                            for sr in srs:
                                if a == 0 and b == 0 and n_in == 0 and (sr != 0 or tr != 0):
                                    continue
                                if skip_n2_diag_nonzero_q and n_in == 2 and n_out == 2 and (sr != 0 or tr != 0):
                                    continue
                                valid_srs.append(sr)
                            if not valid_srs:
                                continue
                            hits = []
                            for (col, j, m2, ba) in trans_list:
                                h = mp_o.get(m2, None)
                                if h is not None:
                                    hits.append((h[0], col, j, np.conj(h[1]) * ba))
                            if not hits:
                                continue
                            for sr in valid_srs:
                                ph_row = et[sr]
                                dct = {}
                                for (row, col, j, amp) in hits:
                                    dct[(row, col)] = dct.get((row, col), 0.0j) + amp * ph_row[j]
                                rows, cols, vals = [], [], []
                                for (r, c), v in dct.items():
                                    if abs(v) > 1e-13:
                                        rows.append(r)
                                        cols.append(c)
                                        vals.append(v)
                                if vals:
                                    R[(a, b, sr, tr, kx_in, ky_in, n_in)] = csr_matrix(
                                        (vals, (rows, cols)), shape=(d_out, d_in), dtype=np.complex128
                                    )

    do_ab(1, 0)
    do_ab(0, 0)
    do_ab(1, 1)
    for sr in range(Nphi):
        for tr in range(Nphi):
            sr_m, tr_m = (-sr) % Nphi, (-tr) % Nphi
            ms = (sr_m + sr) // Nphi
            mt = (tr_m + tr) // Nphi
            adj_ph = np.exp(-1j * np.pi * (sr * mt - ms * tr - ms * mt * Nphi))
            for kx_in in range(Ne_half):
                kx_out = (kx_in - sr) % Ne_half
                for ky_in in range(Nphi):
                    ky_out = (ky_in + tr) % Nphi
                    for n_in in range(n_max):
                        m = R.get((1, 0, sr, tr, kx_in, ky_in, n_in), None)
                        if m is not None:
                            R[(0, 1, sr_m, tr_m, kx_out, ky_out, n_in + 1)] = (adj_ph * m.conj().T).tocsr()
    return R


def build_intra_H_csr_fast(Nphi, Ne_half, orbs_dict, mp_dict, V2, n_max, dE_bare, E_mad=0.0):
    V_pairs = {}
    for b3 in range(2 * Nphi):
        co, j3 = b3 // Nphi, b3 % Nphi
        for b4 in range(b3 + 1, 2 * Nphi):
            do, j4 = b4 // Nphi, b4 % Nphi
            lst = []
            for ao in (0, 1):
                for bo in (0, 1):
                    dn = (ao + bo) - (co + do)
                    if dn < 0:
                        continue
                    for dt in range(Nphi):
                        j1 = (j3 + dt) % Nphi
                        j2 = (j4 - dt) % Nphi
                        b1 = ao * Nphi + j1
                        b2 = bo * Nphi + j2
                        if b1 >= b2:
                            continue
                        v1 = V2[ao, bo, co, do, j3, j4, (j1 - j3) % Nphi]
                        v2 = V2[bo, ao, co, do, j3, j4, (j2 - j3) % Nphi]
                        v3 = V2[ao, bo, do, co, j4, j3, (j1 - j4) % Nphi]
                        v4 = V2[bo, ao, do, co, j4, j3, (j2 - j4) % Nphi]
                        val = 0.5 * (v1 - v2 - v3 + v4)
                        if abs(val) > 1e-13:
                            lst.append((b1, b2, dn, val))
            if lst:
                V_pairs[(b3, b4)] = lst

    H_blk = {}
    for kx in range(Ne_half):
        for ky in range(Nphi):
            for n_in in range(n_max + 1):
                orbs_in = orbs_dict[(n_in, kx, ky)]
                d_in = len(orbs_in)
                if d_in == 0:
                    continue
                acc = {n_out: {} for n_out in range(n_in, min(n_max, n_in + 2) + 1)}
                for col, mems in enumerate(orbs_in):
                    m0, c0 = mems[0]
                    L_orb = len(mems)
                    if n_in > 0:
                        acc[n_in][(col, col)] = acc[n_in].get((col, col), 0.0j) + (dE_bare + E_mad) * n_in
                    bits = [b for b in range(2 * Nphi) if m0 & (1 << b)]
                    nb = len(bits)
                    for ia in range(nb):
                        b3 = bits[ia]
                        for ib in range(ia + 1, nb):
                            b4 = bits[ib]
                            lst = V_pairs.get((b3, b4), None)
                            if lst is None:
                                continue
                            sr = (-1) ** (ia + ib - 1)
                            mr = m0 ^ (1 << b3) ^ (1 << b4)
                            for (b1, b2, dn, val) in lst:
                                n_out = n_in + dn
                                if n_out > n_max:
                                    continue
                                if (mr & (1 << b1)) or (mr & (1 << b2)):
                                    continue
                                m2 = mr | (1 << b1) | (1 << b2)
                                hit = mp_dict[(n_out, kx, ky)].get(m2, None)
                                if hit is None:
                                    continue
                                row, cr = hit
                                s2 = (mr & ((1 << b2) - 1)).bit_count()
                                s1 = (mr & ((1 << b1) - 1)).bit_count()
                                amp = L_orb * np.conj(cr) * c0 * sr * ((-1) ** (s1 + s2)) * val
                                acc[n_out][(row, col)] = acc[n_out].get((row, col), 0.0j) + amp
                for n_out, dct in acc.items():
                    if not dct:
                        continue
                    d_out = len(orbs_dict[(n_out, kx, ky)])
                    rows, cols, vals = [], [], []
                    for (r, c), v in dct.items():
                        if abs(v) > 1e-14:
                            rows.append(r)
                            cols.append(c)
                            vals.append(v)
                    if vals:
                        M = csr_matrix((vals, (rows, cols)), shape=(d_out, d_in), dtype=np.complex128)
                        H_blk[(kx, ky, n_out, n_in)] = M
                        if n_out > n_in:
                            H_blk[(kx, ky, n_in, n_out)] = M.conj().T.tocsr()
    return H_blk


def shift_Ha_diagonal(Ha_blk, delta_E_per_n, const_shift=0.0):
    out = {}
    for (kx, ky, n1, n2), m in Ha_blk.items():
        if n1 == n2:
            sh = const_shift + delta_E_per_n * n1
            if abs(sh) > 1e-15:
                out[(kx, ky, n1, n2)] = (m + sh * csr_matrix(np.eye(m.shape[0]))).tocsr()
            else:
                out[(kx, ky, n1, n2)] = m
        else:
            out[(kx, ky, n1, n2)] = m
    return out


def solve_isolated_spectator(orbs_b, Hb_blk, n_max):
    spec_gs = {}
    for nb_m in range(n_max + 1):
        dims_b = [len(orbs_b[(n, 0, 0)]) for n in range(nb_m + 1)]
        offs_b = np.cumsum([0] + dims_b)
        H_spec = np.zeros((offs_b[-1], offs_b[-1]), dtype=complex)
        for n1 in range(nb_m + 1):
            for n2 in range(nb_m + 1):
                sub = Hb_blk.get((0, 0, n1, n2), None)
                if sub is not None:
                    H_spec[offs_b[n1]:offs_b[n1 + 1], offs_b[n2]:offs_b[n2 + 1]] = sub.toarray()
        ev_s, ec_s = np.linalg.eigh(H_spec)
        v_s = ec_s[:, 0]
        if v_s[0].real < 0:
            v_s = -v_s
        ws = [float(np.linalg.norm(v_s[offs_b[n]:offs_b[n + 1]])**2) for n in range(nb_m + 1)]
        spec_gs[nb_m] = (float(ev_s[0]), v_s, offs_b, ws)
    return spec_gs


def solve_batched_2flavor(Nphi, Ne, Kx_tot, Ky_tot, orbs_a, orbs_b, Ha_blk, Hb_blk, Ra_raw, Rb_raw, M_ab,
                          na_max, nb_max, ntot_max, k_eigs=4, tol=1e-5, include_1a1b=True):
    """Exact 2D-momentum two-flavor solver (100% pure numpy+scipy, batched super-blocks)."""
    sec_list = [(na, nb) for na in range(na_max + 1) for nb in range(nb_max + 1) if na + nb <= ntot_max]
    sec_info = {}
    cur = 0
    for (na, nb) in sec_list:
        k_list = [(0, 0)] if nb == 0 else [(kxb, kyb) for kxb in range(Ne) for kyb in range(Nphi)]
        M_s = len(k_list)
        max_da = max(len(orbs_a[(na, (Kx_tot - kxb) % Ne, (Ky_tot - kyb) % Nphi)]) for (kxb, kyb) in k_list)
        max_db = max(len(orbs_b[(nb, kxb, kyb)]) for (kxb, kyb) in k_list)
        valid_flat = []
        loc = 0
        for kid, (kxb, kyb) in enumerate(k_list):
            da = len(orbs_a[(na, (Kx_tot - kxb) % Ne, (Ky_tot - kyb) % Nphi)])
            db = len(orbs_b[(nb, kxb, kyb)])
            loc += da * db
            for i in range(da):
                base = (kid * max_da + i) * max_db
                valid_flat.extend(range(base, base + db))
        sec_info[(na, nb)] = (cur, loc, M_s, max_da, max_db, k_list, np.array(valid_flat, dtype=np.int32))
        cur += loc
    dim_tot = cur

    def stack_csr_blocks(mat_list, perm_dst, max_r, max_c, M_dst):
        rows_l, cols_l, vals_l = [], [], []
        for kid, m in enumerate(mat_list):
            if m is None or m.nnz == 0:
                continue
            coo = m.tocoo()
            dst_k = perm_dst[kid]
            rows_l.append(coo.row + dst_k * max_r)
            cols_l.append(coo.col + kid * max_c)
            vals_l.append(coo.data)
        if not vals_l:
            return None
        return csr_matrix(
            (np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))),
            shape=(M_dst * max_r, len(mat_list) * max_c), dtype=np.complex128
        )

    def stack_dense_3d(mat_list, max_r, max_c):
        arr = np.zeros((len(mat_list), max_r, max_c), dtype=np.complex128)
        nz = False
        for kid, m in enumerate(mat_list):
            if m is not None and m.nnz > 0:
                r, c = m.shape
                arr[kid, :r, :c] = m.toarray()
                nz = True
        return arr if nz else None

    aa_super, bb_super = [], []
    for (na, nb) in sec_list:
        _, _, M_s, max_da, max_db, k_list, _ = sec_info[(na, nb)]
        id_perm = list(range(M_s))
        for na_o in range(max(0, na - 2), min(na_max, na + 2) + 1):
            if (na_o, nb) not in sec_info:
                continue
            _, _, M_o, max_da_o, _, _, _ = sec_info[(na_o, nb)]
            ml = [Ha_blk.get(((Kx_tot - kxb) % Ne, (Ky_tot - kyb) % Nphi, na_o, na), None) for (kxb, kyb) in k_list]
            if max_da <= 20 and max_da_o <= 20:
                A = stack_dense_3d(ml, max_da_o, max_da)
                if A is not None:
                    aa_super.append(((na, nb), (na_o, nb), True, A))
            else:
                A = stack_csr_blocks(ml, id_perm, max_da_o, max_da, M_o)
                if A is not None:
                    aa_super.append(((na, nb), (na_o, nb), False, A))
        for nb_o in range(max(0, nb - 2), min(nb_max, nb + 2) + 1):
            if (na, nb_o) not in sec_info:
                continue
            _, _, M_o, _, max_db_o, _, _ = sec_info[(na, nb_o)]
            if M_s != M_o:
                B0 = Hb_blk.get((0, 0, nb_o, nb), None)
                if B0 is not None and B0.nnz > 0:
                    da0 = len(orbs_a[(na, Kx_tot, Ky_tot)])
                    bb_super.append(((na, nb), (na, nb_o), True, B0.toarray(), da0))
            else:
                ml = [Hb_blk.get((kxb, kyb, nb_o, nb), None) for (kxb, kyb) in k_list]
                B = stack_csr_blocks(ml, id_perm, max_db_o, max_db, M_o)
                if B is not None:
                    bb_super.append(((na, nb), (na, nb_o), False, B, 0))

    ab_super = []
    if nb_max > 0:
        for (na, nb) in sec_list:
            _, _, M_s, max_da, max_db, k_list_s, _ = sec_info[(na, nb)]
            for (na_o, nb_o) in sec_list:
                dna, dnb = na_o - na, nb_o - nb
                if abs(dna) > 1 or abs(dnb) > 1:
                    continue
                if not include_1a1b and (((na, nb) == (1, 0) and (na_o, nb_o) == (0, 1))
                                         or ((na, nb) == (0, 1) and (na_o, nb_o) == (1, 0))):
                    continue
                _, _, M_o, max_da_o, max_db_o, k_list_o, _ = sec_info[(na_o, nb_o)]
                ko_map = {kk: idx for idx, kk in enumerate(k_list_o)}
                for (sr, tr), T4 in M_ab.items():
                    if nb == 0 and nb_o == 0 and (sr != 0 or tr != 0):
                        continue
                    if na == 0 and na_o == 0 and (sr != 0 or tr != 0):
                        pa = [(1, 1)]
                    else:
                        pa = {-1: [(0, 1)], +1: [(1, 0)], 0: [(0, 0), (1, 1)]}[dna]
                    if nb == 0 and nb_o == 0:
                        pb = [(0, 0)]
                    else:
                        pb = {-1: [(0, 1)], +1: [(1, 0)], 0: [(0, 0), (1, 1)]}[dnb]
                    sub = np.array([[T4[a1, b1, a2, b2] for (a2, b2) in pb] for (a1, b1) in pa], dtype=complex)
                    if np.max(np.abs(sub)) < 1e-13:
                        continue
                    U, S, Vh = np.linalg.svd(sub)
                    sa, ta = (-sr) % Nphi, (-tr) % Nphi
                    for r in range(len(S)):
                        if S[r] < 1e-13:
                            continue
                        ua, vb = U[:, r], S[r] * Vh[r, :]
                        ra_list, rb_list, perm_dst = [], [], []
                        any_nz = False
                        for kid, (kxb, kyb) in enumerate(k_list_s):
                            kxb_o = (kxb - sr) % Ne
                            kyb_o = (kyb + tr) % Nphi
                            dst_k = ko_map.get((kxb_o, kyb_o), -1)
                            if dst_k < 0:
                                ra_list.append(None)
                                rb_list.append(None)
                                perm_dst.append(0)
                                continue
                            kxa = (Kx_tot - kxb) % Ne
                            kya = (Ky_tot - kyb) % Nphi
                            ra_m = None
                            for coeff, (a1, b1) in zip(ua, pa):
                                if abs(coeff) < 1e-14:
                                    continue
                                m = Ra_raw.get((a1, b1, sa, ta, kxa, kya, na), None)
                                if m is not None:
                                    ra_m = (coeff * m) if ra_m is None else (ra_m + coeff * m)
                            rb_m = None
                            for coeff, (a2, b2) in zip(vb, pb):
                                if abs(coeff) < 1e-14:
                                    continue
                                m = Rb_raw.get((a2, b2, sr, tr, kxb, kyb, nb), None)
                                if m is not None:
                                    rb_m = (coeff * m) if rb_m is None else (rb_m + coeff * m)
                            if ra_m is not None and ra_m.nnz > 0 and rb_m is not None and rb_m.nnz > 0:
                                ra_list.append(ra_m)
                                rb_list.append(rb_m)
                                perm_dst.append(dst_k)
                                any_nz = True
                            else:
                                ra_list.append(None)
                                rb_list.append(None)
                                perm_dst.append(dst_k)
                        if not any_nz:
                            continue
                        id_perm = list(range(M_s))
                        if max_da_o * max_db <= max_da * max_db_o:
                            Ra_op = (True, stack_dense_3d(ra_list, max_da_o, max_da)) if (max_da <= 20 and max_da_o <= 20) else (False, stack_csr_blocks(ra_list, id_perm, max_da_o, max_da, M_s))
                            if max_db <= 4 and max_db_o <= 4 and M_s == M_o and len(set(perm_dst)) == M_o:
                                Rb_op = (True, np.ascontiguousarray(stack_dense_3d(rb_list, max_db_o, max_db).transpose(0, 2, 1)), np.array(perm_dst, dtype=np.int32))
                            else:
                                Rb_op = (False, stack_csr_blocks(rb_list, perm_dst, max_db_o, max_db, M_o), None)
                            ab_super.append(((na, nb), (na_o, nb_o), True, Ra_op, Rb_op))
                        else:
                            Rb_op = (True, np.ascontiguousarray(stack_dense_3d(rb_list, max_db_o, max_db).transpose(0, 2, 1)), None) if (max_db <= 4 and max_db_o <= 4) else (False, stack_csr_blocks(rb_list, id_perm, max_db_o, max_db, M_s), None)
                            Ra_op = (False, stack_csr_blocks(ra_list, perm_dst, max_da_o, max_da, M_o))
                            ab_super.append(((na, nb), (na_o, nb_o), False, Ra_op, Rb_op))

    def matvec(x):
        X_pad, Y_pad = {}, {}
        for sec, (pos, loc, M_s, max_da, max_db, _, vidx) in sec_info.items():
            buf = np.zeros(M_s * max_da * max_db, dtype=np.complex128)
            buf[vidx] = x[pos:pos + loc]
            X_pad[sec] = buf.reshape(M_s, max_da, max_db)
            Y_pad[sec] = np.zeros((M_s, max_da, max_db), dtype=np.complex128)
        for (s_in, s_out, is_dense, A) in aa_super:
            X = X_pad[s_in]
            M_s, da_s, db_s = X.shape
            M_o, da_o, db_o = Y_pad[s_out].shape
            Y_pad[s_out] += (A @ X) if is_dense else (A @ X.reshape(M_s * da_s, db_s)).reshape(M_o, da_o, db_o)
        for (s_in, s_out, is_k0, B, da0) in bb_super:
            X = X_pad[s_in]
            M_s, da_s, db_s = X.shape
            M_o, da_o, db_o = Y_pad[s_out].shape
            if is_k0:
                rb, cb = B.shape
                Y_pad[s_out][0, :da0, :rb] += X[0, :da0, :cb] @ B.T
            else:
                Xt = np.ascontiguousarray(X.transpose(0, 2, 1)).reshape(M_s * db_s, da_s)
                Y_pad[s_out] += (B @ Xt).reshape(M_o, db_o, da_o).transpose(0, 2, 1)
        for (s_in, s_out, ra_first, Ra_op, Rb_op) in ab_super:
            X = X_pad[s_in]
            M_s, da_s, db_s = X.shape
            M_o, da_o, db_o = Y_pad[s_out].shape
            if ra_first:
                T = (Ra_op[1] @ X) if Ra_op[0] else (Ra_op[1] @ X.reshape(M_s * da_s, db_s)).reshape(M_s, da_o, db_s)
                if Rb_op[0]:
                    Y_pad[s_out][Rb_op[2]] += T @ Rb_op[1]
                else:
                    Tt = np.ascontiguousarray(T.transpose(0, 2, 1)).reshape(M_s * db_s, da_o)
                    Y_pad[s_out] += (Rb_op[1] @ Tt).reshape(M_o, db_o, da_o).transpose(0, 2, 1)
            else:
                if Rb_op[0]:
                    U = X @ Rb_op[1]
                else:
                    Xt = np.ascontiguousarray(X.transpose(0, 2, 1)).reshape(M_s * db_s, da_s)
                    U = (Rb_op[1] @ Xt).reshape(M_s, db_o, da_s).transpose(0, 2, 1)
                Y_pad[s_out] += (Ra_op[1] @ np.ascontiguousarray(U).reshape(M_s * da_s, db_o)).reshape(M_o, da_o, db_o)
        y = np.empty(dim_tot, dtype=np.complex128)
        for sec, (pos, loc, _, _, _, _, vidx) in sec_info.items():
            y[pos:pos + loc] = Y_pad[sec].ravel()[vidx]
        return y

    op = LinearOperator((dim_tot, dim_tot), matvec=matvec, dtype=np.complex128)
    rng = np.random.default_rng(19)
    u1 = rng.standard_normal(dim_tot) + 1j * rng.standard_normal(dim_tot)
    u2 = rng.standard_normal(dim_tot) + 1j * rng.standard_normal(dim_tot)
    h_err = abs(np.vdot(u1, op @ u2) - np.vdot(op @ u1, u2)) / (np.linalg.norm(u1) * np.linalg.norm(u2))
    assert h_err < 1e-11, f"Hermiticity error {h_err}"

    if dim_tot <= 180:
        H_d = np.column_stack([matvec(np.eye(dim_tot)[:, i]) for i in range(dim_tot)])
        ev, ec = np.linalg.eigh(H_d)
        k_out = min(k_eigs, dim_tot)
        ev, ec = ev[:k_out], ec[:, :k_out]
    else:
        v0_det = rng.standard_normal(dim_tot) + 1j * rng.standard_normal(dim_tot)
        ev, ec = eigsh(op, k=min(k_eigs, dim_tot - 2), which='SA', tol=tol, v0=v0_det, maxiter=1200)
        idx = np.argsort(ev)
        ev, ec = ev[idx], ec[:, idx]
    return ev, ec, sec_info, dim_tot, h_err


def analyze_2flavor_states(ev, ec, sec_info, orbs_a, orbs_b, Kx, Ky, nb_max, ntot_max,
                           spec_gs=None, pf_2d=None, apf_2d=None, C4_q0=None):
    pos0, d0 = sec_info[(0, 0)][0], sec_info[(0, 0)][1]
    da0 = len(orbs_a[(0, Kx, Ky)])
    results = []
    v_pf_dr = v_apf_dr = None
    if pf_2d is not None and spec_gs is not None:
        _, v_spec, offs_s, _ = spec_gs[nb_max]
        dim_tot = ec.shape[0]
        def make_prod(psi_a):
            v = np.zeros(dim_tot, dtype=complex)
            for nb in range(nb_max + 1):
                if (0, nb) not in sec_info:
                    continue
                db0 = len(orbs_b[(nb, 0, 0)])
                p_b = sec_info[(0, nb)][0]
                v[p_b:p_b + da0 * db0] = np.outer(psi_a, v_spec[offs_s[nb]:offs_s[nb + 1]]).ravel()
            return v / np.linalg.norm(v)
        v_pf_dr = make_prod(pf_2d)
        v_apf_dr = make_prod(apf_2d)

    for k in range(len(ev)):
        v = ec[:, k]
        wn = {}
        w_sec = {}
        for (na, nb), (pos, loc, *_) in sec_info.items():
            ww = float(np.linalg.norm(v[pos:pos + loc])**2)
            wn[na + nb] = wn.get(na + nb, 0.0) + ww
            w_sec[(na, nb)] = ww
        p0 = v[pos0:pos0 + d0]
        w0 = wn.get(0, 0.0)
        p0n = p0 / np.sqrt(max(w0, 1e-16))
        c4_val = complex(np.vdot(p0n, C4_q0 @ p0n)) if C4_q0 is not None else None
        ov_info = None
        if pf_2d is not None:
            bp = float(abs(np.vdot(pf_2d, p0))**2)
            ba = float(abs(np.vdot(apf_2d, p0))**2)
            cp = float(abs(np.vdot(pf_2d, p0n))**2)
            ca = float(abs(np.vdot(apf_2d, p0n))**2)
            dp = float(abs(np.vdot(v_pf_dr, v))**2) if v_pf_dr is not None else bp
            da_v = float(abs(np.vdot(v_apf_dr, v))**2) if v_apf_dr is not None else ba
            rho_pf = rho_apf = 0.0
            for nb in range(nb_max + 1):
                if (0, nb) not in sec_info:
                    continue
                db0 = len(orbs_b[(nb, 0, 0)])
                p_b = sec_info[(0, nb)][0]
                X = v[p_b:p_b + da0 * db0].reshape(da0, db0)
                rho_pf += float(np.linalg.norm(pf_2d.conj() @ X)**2)
                rho_apf += float(np.linalg.norm(apf_2d.conj() @ X)**2)
            ov_info = {'bare': (bp, ba), 'dressed': (dp, da_v), 'rdm': (rho_pf, rho_apf), 'cond': (cp, ca)}
        results.append({'E': float(ev[k]), 'wn': wn, 'w_sec': w_sec, 'c4': c4_val, 'ov': ov_info})
    return results


def align_vec_to_2orb_orbits(vec_1orb, orbs_1orb, mp_2orb_n0, Nphi):
    """Map a 1-orbital 2D-momentum vector onto the exact n=0 basis of 2-orbital orbs_a."""
    full = (1 << Nphi) - 1
    out = np.zeros(len(vec_1orb), dtype=complex)
    for a, mems in enumerate(orbs_1orb):
        va = vec_1orb[a]
        if abs(va) < 1e-16:
            continue
        for (m1, c1) in mems:
            m2 = full | (m1 << Nphi)
            row, c2 = mp_2orb_n0[m2]
            out[row] += np.conj(c2) * c1 * va
    assert abs(np.linalg.norm(out) - 1.0) < 1e-12
    return out


def build_C4_on_33(orbs_2orb_33):
    """Exact unitary relative C4 operator on N_phi=12, N_e=6, (Kx=3, Ky=3) in n=0 2-orb basis."""
    st6_3 = [sum(1 << j for j in c) for c in combinations(range(12), 6) if sum(c) % 12 == 3]
    mp6_3 = {m: i for i, m in enumerate(st6_3)}
    bits_3 = [[j for j in range(12) if m & (1 << j)] for m in st6_3]
    k_i = np.arange(12)[:, None]
    j_i = np.arange(12)[None, :]
    F1 = np.exp(-1j * 2.0 * np.pi * k_i * j_i / 12.0) / np.sqrt(12.0)
    C4_80 = np.zeros((len(st6_3), len(st6_3)), dtype=complex)
    for r, br in enumerate(bits_3):
        for c, bc in enumerate(bits_3):
            C4_80[r, c] = np.linalg.det(F1[np.ix_(br, bc)])
    B33 = np.zeros((len(st6_3), len(orbs_2orb_33)), dtype=complex)
    for a, mems in enumerate(orbs_2orb_33):
        for (mk, cm) in mems:
            B33[mp6_3[mk >> 12], a] += cm
    C4_q0 = np.sqrt(2.0) * (B33.conj().T @ C4_80 @ B33)
    assert np.max(np.abs(C4_q0.conj().T @ C4_q0 - np.eye(len(orbs_2orb_33)))) < 1e-12
    assert np.max(np.abs(np.linalg.matrix_power(C4_q0, 4) + np.eye(len(orbs_2orb_33)))) < 1e-12
    return C4_q0


def prepare_torus_interaction_2orb(Nphi, Ne, B_tesla, eps_hbn, orbs_a, mp_a, orbs_b, mp_b, n_max_a, n_max_b, q_cut=8):
    L = np.sqrt(2.0 * np.pi * Nphi)
    A = 2.0 * np.pi * Nphi
    _, _, _, Ec = blg_scales(B_tesla, eps_hbn)
    sts = solve_blg_4band(B_tesla, 0.0, +1, n_max=2)
    s0 = [s for s in sts if s['tag'] == 'ZLL_0'][0]
    s1 = [s for s in sts if s['tag'] == 'ZLL_1'][0]
    Theta = np.arccos(abs(s1['comp'][0][2]))
    dE_bare = (s1['E'] - s0['E']) / Ec
    q_list = [(s, t, 2 * np.pi * s / L, 2 * np.pi * t / L,
               V_blg_times_q(np.array([np.hypot(2 * np.pi * s / L, 2 * np.pi * t / L)]), B_tesla, True, 50.0, 0.38, eps_hbn)[0]
               / np.hypot(2 * np.pi * s / L, 2 * np.pi * t / L))
              for s in range(-q_cut, q_cut + 1) for t in range(-q_cut, q_cut + 1)
              if (s != 0 or t != 0) and np.hypot(2 * np.pi * s / L, 2 * np.pi * t / L) <= 6.5]
    u, w = roots_laguerre(100)
    p = u * 0.25
    wp = w * 0.25 * np.exp(u)
    pV = V_blg_times_q(p, B_tesla, True, 50.0, 0.38, eps_hbn)
    F00_p = np.exp(-0.25 * p**2)
    F11_p = (np.cos(Theta)**2 * (1.0 - 0.5 * p**2) + np.sin(Theta)**2) * np.exp(-0.25 * p**2)
    F10sq_p = (np.cos(Theta)**2) * (0.5 * p**2) * np.exp(-0.5 * p**2)
    E_self_inf = float(np.sum((pV / (2 * np.pi)) * wp * (F00_p**2 - F10sq_p)))
    E_self_tor = float(sum((Vq / A) * (abs(F_blg_zll(0, 0, qx, qy, Theta))**2 - abs(F_blg_zll(1, 0, qx, qy, Theta))**2) for (_, _, qx, qy, Vq) in q_list))
    dE_HF_inf = float(np.sum((pV / (2 * np.pi)) * wp * (F00_p**2 - 0.5 * F10sq_p - 0.5 * F11_p**2)))
    dE_HF_tor = float(sum((Vq / A) * (abs(F_blg_zll(0, 0, qx, qy, Theta))**2 - 0.5 * abs(F_blg_zll(1, 0, qx, qy, Theta))**2 - 0.5 * abs(F_blg_zll(1, 1, qx, qy, Theta))**2) for (_, _, qx, qy, Vq) in q_list))
    E_mad = dE_HF_inf - dE_HF_tor
    V2 = np.zeros((2, 2, 2, 2, Nphi, Nphi, Nphi), dtype=complex)
    j3a = np.arange(Nphi)[:, None]
    j4a = np.arange(Nphi)[None, :]
    for (s, t, qx, qy, Vq) in q_list:
        dt = t % Nphi
        ph = np.exp(1j * 2.0 * np.pi * s * (j4a - j3a - t) / Nphi)
        Fp = [[F_blg_zll(a, c, qx, qy, Theta) for c in (0, 1)] for a in (0, 1)]
        Fm = [[F_blg_zll(b, d, -qx, -qy, Theta) for d in (0, 1)] for b in (0, 1)]
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    for d in (0, 1):
                        fac = (Vq / A) * Fp[a][c] * Fm[b][d]
                        if abs(fac) > 1e-16:
                            V2[a, b, c, d, :, :, dt] += fac * ph
    Ha_nomad = build_intra_H_csr_fast(Nphi, Ne, orbs_a, mp_a, V2, n_max_a, dE_bare, 0.0)
    Ha_mad = shift_Ha_diagonal(Ha_nomad, E_mad, 0.0)
    Hb = build_intra_H_csr_fast(Nphi, Ne, orbs_b, mp_b, V2, n_max_b, dE_bare, 0.0)
    E_vac_b = Hb[(0, 0, 0, 0)][0, 0].real
    Hb = shift_Ha_diagonal(Hb, 0.0, -E_vac_b)
    # Exact constant energy of filled N=0 sea + N=0-N=1 Fock on Q_0 (for reproducing previous verify.py energy zero)
    E_const_0 = E_vac_b - Ne * float(sum((Vq / A) * abs(F_blg_zll(1, 0, qx, qy, Theta))**2 for (_, _, qx, qy, Vq) in q_list))
    M_ab = {(sr, tr): np.zeros((2, 2, 2, 2), dtype=complex) for sr in range(Nphi) for tr in range(Nphi)}
    for (s, t, qx, qy, Vq) in q_list:
        sr, tr = s % Nphi, t % Nphi
        um_fac = umklapp_sign(Nphi, -s, -t) * umklapp_sign(Nphi, s, t)
        for a1 in (0, 1):
            for b1 in (0, 1):
                fa = F_blg_zll(a1, b1, -qx, -qy, Theta)
                for a2 in (0, 1):
                    for b2 in (0, 1):
                        M_ab[(sr, tr)][a1, b1, a2, b2] += (Vq / A) * um_fac * fa * F_blg_zll(a2, b2, qx, qy, Theta)
    return {
        'dE_bare': dE_bare, 'E_mad': E_mad, 'E_self_inf': E_self_inf, 'E_self_tor': E_self_tor,
        'E_vac_b': E_vac_b, 'E_const_0': E_const_0, 'Ha_mad': Ha_mad, 'Ha_nomad': Ha_nomad,
        'Hb': Hb, 'M_ab': M_ab, 'Theta': Theta, 'q_list': q_list
    }


def _fork_map(fn, items, max_workers):
    n_w = min(max_workers, len(items), max(1, os.cpu_count() or 1))
    if n_w > 1 and "fork" in mp.get_all_start_methods():
        ctx = mp.get_context("fork")
        with ctx.Pool(processes=n_w) as pool:
            return pool.map(fn, items)
    return [fn(x) for x in items]


# Shared state containers populated before fork calls (read-only inside children)
_S5_STATE = {}
_S6_STATE = {}
_S3B_STATE = {}
_S8B_STATE = {}


def build_all_2d_bases_fast(Nphi, Ne):
    """Build all irreducible (Kx, Ky) with 0 <= Kx <= Ky <= Ne//2 in one pass over combinations."""
    h = Ne // 2
    by_ky = [[] for _ in range(h + 1)]
    for comb_t in combinations(range(Nphi), Ne):
        ky = sum(comb_t) % Nphi
        if ky <= h:
            m0 = 0
            for j in comb_t:
                m0 |= (1 << j)
            by_ky[ky].append(m0)
    bases = {}
    for ky in range(h + 1):
        visited = set()
        chains = []
        for m0 in by_ky[ky]:
            if m0 in visited:
                continue
            chain = []
            m = m0
            sgn_acc = 1
            while True:
                visited.add(m)
                chain.append((m, sgn_acc))
                mn, ss = shift_mask_by_2(m, Nphi)
                sgn_acc *= ss
                if mn == m0:
                    break
                m = mn
            chains.append((chain, sgn_acc))
        for kx in range(ky + 1):
            orbits = []
            mask_to_orb = {}
            for chain, sgn_cyc in chains:
                L_orb = len(chain)
                if abs(sgn_cyc * np.exp(1j * 2.0 * np.pi * kx * L_orb / Ne) - 1.0) > 1e-10:
                    continue
                oidx = len(orbits)
                norm = 1.0 / np.sqrt(L_orb)
                mems = []
                for r, (mk, sg) in enumerate(chain):
                    c = norm * sg * np.exp(1j * 2.0 * np.pi * kx * r / Ne)
                    mems.append((mk, c))
                    mask_to_orb[mk] = (oidx, c)
                orbits.append(mems)
            bases[(kx, ky)] = (orbits, mask_to_orb)
    return bases


def make_Vt_2b(Nphi, V_eff_q_fn):
    """Build 2-body torus interaction tensor V_tens[j3, j4, dt] for effective potential V_eff(q) = V(q)|F(q)|^2."""
    L = np.sqrt(2.0 * np.pi * Nphi)
    A = 2.0 * np.pi * Nphi
    j3 = np.arange(Nphi)[:, None]
    j4 = np.arange(Nphi)[None, :]
    Vt = np.zeros((Nphi, Nphi, Nphi), dtype=complex)
    for s in range(-9, 10):
        for t in range(-9, 10):
            if s == 0 and t == 0:
                continue
            qx, qy = 2 * np.pi * s / L, 2 * np.pi * t / L
            q = np.hypot(qx, qy)
            if q > 6.5:
                continue
            fac = float(V_eff_q_fn(qx, qy, q)) / A
            if abs(fac) > 1e-16:
                Vt[:, :, t % Nphi] += fac * np.exp(1j * 2.0 * np.pi * s * (j4 - j3 - t) / Nphi)
    return Vt


def build_H2b_2d_multi(Nphi, Ne, Vt_stack, orbits, mask_to_orb):
    """Build multiple 2-body Hamiltonians simultaneously in one combinatorics pass over orbits."""
    n_m = Vt_stack.shape[0]
    dim = len(orbits)
    H_all = np.zeros((n_m, dim, dim), dtype=np.complex128)
    for col, members in enumerate(orbits):
        m0, c0 = members[0]
        L_orb = len(members)
        bits = [j for j in range(Nphi) if m0 & (1 << j)]
        for ia in range(Ne):
            j3 = bits[ia]
            for ib in range(ia + 1, Ne):
                j4 = bits[ib]
                sr = (-1) ** (ia + ib - 1)
                mr = m0 ^ (1 << j3) ^ (1 << j4)
                for dt in range(Nphi):
                    j1, j2 = (j3 + dt) % Nphi, (j4 - dt) % Nphi
                    if j1 == j2 or (mr & (1 << j1)) or (mr & (1 << j2)):
                        continue
                    s2 = (mr & ((1 << j2) - 1)).bit_count()
                    m1 = mr | (1 << j2)
                    s1 = (m1 & ((1 << j1) - 1)).bit_count()
                    m2 = m1 | (1 << j1)
                    hit = mask_to_orb.get(m2, None)
                    if hit is None:
                        continue
                    row, cr = hit
                    pref = 0.5 * L_orb * np.conj(cr) * c0 * sr * ((-1) ** (s1 + s2))
                    H_all[:, row, col] += pref * (Vt_stack[:, j3, j4, dt] - Vt_stack[:, j4, j3, (j1 - j4) % Nphi])
    return H_all


def _worker_s6_sector(args):
    """Build and diagonalize all 16 (eps, scheme) + 0LL-CFL Hamiltonians for ONE (Ne, Kx, Ky) sector."""
    Ne, kx, ky = args
    Nphi = 2 * Ne
    h = Ne // 2
    orbs, mp_o = _S6_STATE['bases'][Ne][(kx, ky)]
    Vt_stack = _S6_STATE['Vt_stack'][Ne]  # shape (n_tot, Nphi, Nphi, Nphi), last index is 0LL CFL!
    H_all = build_H2b_2d_multi(Nphi, Ne, Vt_stack, orbs, mp_o)
    k_need = 4 if (kx, ky) in [(0, h), (h, h)] else 2
    n_tot = Vt_stack.shape[0]
    dim = len(orbs)
    out = []
    rng = np.random.default_rng(7)
    v0 = rng.standard_normal(dim) + 1j * rng.standard_normal(dim)
    for m in range(n_tot):
        Hm = H_all[m]
        if dim <= 150:
            ev, ec = np.linalg.eigh(Hm)
            out.append((ev[:k_need], ec[:, :k_need]))
        else:
            ev, ec = eigsh(Hm, k=k_need, which='SA', v0=v0)
            idx = np.argsort(ev)
            out.append((ev[idx], ec[:, idx]))
    return (Ne, kx, ky, out)


def _worker_s5_pf_ds3(args):
    Nphi, Ne, Ky, Kx, ng, qc = args
    orbs, mp_o, _, pf, apf, ov = build_pf_apf_2d(Nphi, Ne, Ky, Kx, n_grid=ng)
    dS3 = compute_dS3_fast(Nphi, Ne, Ky, orbs, pf, apf)
    trip = build_torus_triples(Nphi, dS3, q_cut=qc)
    return (Nphi, Ne, Ky, Kx, orbs, mp_o, pf, apf, ov, trip)


def _worker_s3b(args):
    key, na_m, nb_m, ntot_m, k_req, tol = args
    st = _S3B_STATE[key]
    ev, ec, s_info, dim, herr = solve_batched_2flavor(
        8, 4, 0, 2, _S3B_STATE['orbs_a'], _S3B_STATE['orbs_b'],
        st['Ha'], st['Hb'], _S3B_STATE['Ra'], _S3B_STATE['Rb'], st['M_ab'],
        na_m, nb_m, ntot_m, k_eigs=k_req, tol=tol
    )
    res = analyze_2flavor_states(
        ev, ec, s_info, _S3B_STATE['orbs_a'], _S3B_STATE['orbs_b'], 0, 2,
        nb_m, ntot_m, st['spec_gs'], _S3B_STATE['pf'], _S3B_STATE['apf'], None
    )
    return (key, ntot_m, dim, herr, res)


def _worker_s8b(args):
    eps, use_mad, Kx, Ky, k_req = args
    st = _S8B_STATE['eps'][eps]
    Ha = st['Ha_mad'] if use_mad else st['Ha_nomad']
    ev, ec, s_info, dim, herr = solve_batched_2flavor(
        12, 6, Kx, Ky, _S8B_STATE['orbs_a'], _S8B_STATE['orbs_b'],
        Ha, st['Hb'], _S8B_STATE['Ra'], _S8B_STATE['Rb'], st['M_ab'],
        2, 2, 2, k_eigs=k_req, tol=1e-5
    )
    pf = _S8B_STATE['pf'].get((Kx, Ky), None)
    apf = _S8B_STATE['apf'].get((Kx, Ky), None)
    c4 = _S8B_STATE['c4'] if (Kx, Ky) == (3, 3) else None
    res = analyze_2flavor_states(
        ev, ec, s_info, _S8B_STATE['orbs_a'], _S8B_STATE['orbs_b'], Kx, Ky,
        2, 2, st['spec_gs'], pf, apf, c4
    )
    return (eps, use_mad, Kx, Ky, dim, herr, res)


def main():
    T_START = time.time()

    # =========================================================================
    # SECTION 1: PUBLISHED BENCHMARKS (4-BAND SWM BLG & GaAs 3-BODY LLM)
    # =========================================================================
    print("=" * 84)
    print("SECTION 1: PUBLISHED BENCHMARKS (4-BAND SWM BLG & GaAs 3-BODY LLM)")
    print("=" * 84)
    for B in [12.0, 14.0, 15.0, 18.0, 31.0]:
        _, _, _, Ec45 = blg_scales(B, eps_hbn=4.5)
        _, _, _, Ec66 = blg_scales(B, eps_hbn=6.6)
        sts = solve_blg_4band(B, u_eV=0.0, valley=+1, n_max=5)
        s0 = [s for s in sts if s['tag'] == 'ZLL_0'][0]
        s1 = [s for s in sts if s['tag'] == 'ZLL_1'][0]
        cA, cB, cAp = [c[2] for c in s1['comp']]
        alpha1 = cA**2 + cB**2 - cAp**2
        Theta = np.arccos(abs(cA))
        d10_meV = (s1['E'] - s0['E']) * 1e3
        print(f"  B={B:4.1f}T: Delta_10={d10_meV:5.2f}meV, alpha1={alpha1:.4f}, Theta={Theta/np.pi:.4f}pi "
              f"(pi/2-Theta={0.5-Theta/np.pi:.4f}pi), Ec(4.5)={Ec45*1e3:.2f}meV, Ec(6.6)={Ec66*1e3:.2f}meV")
        if B == 31.0:
            assert abs(d10_meV - 9.72) < 0.05 and abs(alpha1 - 0.6344) < 0.005
        if B == 15.0:
            assert abs(alpha1 - 0.8042) < 0.005

    def gaas_kernel_q1q2(q1x, q1y, q2x, q2y, n_active=0, n_cut=25):
        Faa1 = F_osc(n_active, n_active, q1x, q1y)
        Faa2 = F_osc(n_active, n_active, q2x, q2y)
        cross = q1x * q2y - q1y * q2x
        S = np.zeros_like(q1x, dtype=complex)
        for n in range(0, n_cut + 1):
            if n == n_active:
                continue
            S += F_osc(n_active, n, -q1x, -q1y) * F_osc(n, n_active, -q2x, -q2y) / float(n - n_active)
        return -6.0 * (2.0 * np.pi)**2 * Faa1 * Faa2 * np.exp(-0.5j * cross) * S

    kl_bench = [(0, 1), (1, 1), (0, 2), (2, 1), (1, 2)]
    ref_gaas = {
        0: {(0, 1): -0.0181, (1, 1): +0.0033, (0, 2): -0.0107, (2, 1): +0.0059, (1, 2): -0.0048},
        1: {(0, 1): -0.0147, (1, 1): -0.0054, (0, 2): -0.0099, (2, 1): +0.0005, (1, 2): -0.0009},
    }
    print("\nGaAs 2nd-order 3-body LLM benchmark vs Sodemann & MacDonald (PRB 2013):")
    for na in (0, 1):
        res = compute_V3_q1q2(lambda a, b, c, d, n=na: gaas_kernel_q1q2(a, b, c, d, n_active=n, n_cut=25), kl_bench, n_q=28, n_phi=32)
        errs = []
        line = f"  GaAs n={na}: "
        for kl in kl_bench:
            m = 2 * kl[0] + 3 * kl[1]
            v = res[(kl, kl)].real
            r = ref_gaas[na][kl]
            errs.append(abs(v - r))
            line += f"V_{m}={v:+.6f}(ref {r:+.4f})  "
        print(line)
        assert max(errs) < 4.5e-4

    # =========================================================================
    # SECTION 2: ZLL PARITY IDENTITY, KOHN MAGNETOROTON & 1-EXC x(q) OVER-SCREENING
    # =========================================================================
    print("\n" + "=" * 84)
    print("SECTION 2: ZLL FLAVOR-PARITY IDENTITY, KOHN SOFTENING & 1-EXC TDA x(q) DIAGNOSTIC")
    print("=" * 84)
    exp_table = [
        (-3, "-5/2", "Pf",  1.74, 0, 0),
        (-2, "-3/2", "aPf", 0.50, 0, 1),
        (-1, "-1/2", "Pf",  2.58, 1, 0),
        ( 0, "+1/2", "aPf", 1.87, 1, 1),
        (+1, "+3/2", "Pf",  3.60, 2, 0),
        (+2, "+5/2", "aPf", 1.10, 2, 1),
        (+3, "+7/2", "Pf",  3.10, 3, 0),
    ]
    for (m, nu_s, order, gapK, nff, nfe) in exp_table:
        assert 2 * nff + nfe == m + 3 and nfe == ((m + 3) % 2)
        assert (nfe == 0 and order == "Pf") or (nfe == 1 and order == "aPf")
        print(f"  nu={nu_s:>4s} (m={m:+d}): N_FF={nff}, N_FE={nfe} (2*N_FF+N_FE={2*nff+nfe}==m+3) | Kumar25: {order:3s}, Delta={gapK:.2f}K")

    odd_gaps = [g for (m, _, _, g, _, _) in exp_table if m % 2 != 0]
    even_gaps_all = [g for (m, _, _, g, _, _) in exp_table if m % 2 == 0]
    even_gaps_18T = [g for (m, _, _, g, _, _) in exp_table if m % 2 == 0 and m != -2]
    print(f"  Kumar et al. (Nat. Commun. 16, 7255, 2025, Fig. 3D) experimental activation gaps [background only]:")
    print(f"    Odd-m mean (4 states, 18T) = {np.mean(odd_gaps):.2f} K | Even-m mean (all 3, incl. -3/2 @ 11.2T) = {np.mean(even_gaps_all):.2f} K (ratio {np.mean(odd_gaps)/np.mean(even_gaps_all):.2f}x)")
    print(f"    Even-m mean (2 states @ 18T only) = {np.mean(even_gaps_18T):.2f} K (ratio {np.mean(odd_gaps)/np.mean(even_gaps_18T):.2f}x)")

    info18_45 = compute_hf_and_exciton(18.0, 0.0, +1, 50.0, 0.38, eps_hbn=4.5)
    info18_66 = compute_hf_and_exciton(18.0, 0.0, +1, 50.0, 0.38, eps_hbn=6.6)
    qs_chk = np.array([0.0, 0.5, 0.8, 1.0, 1.2, 1.5, 2.0, 3.0, 5.0])
    for eps, inf in [(6.6, info18_66), (4.5, info18_45)]:
        e_irr = inf['E_exc_irr'](qs_chk)
        assert inf['id_err'] < 1e-13 and abs(e_irr[0] - inf['dE_bare']) < 1e-12 and np.min(e_irr) < inf['dE_bare']
        print(f"\n  BLG B=18T (eps_hBN={eps}): Kohn identity err={inf['id_err']:.2e}, "
              f"dE_bare={inf['dE_bare']:.4f}Ec, dE_HF(spec)={inf['dE_HF_spec']:.4f}Ec, dE_HF(act)={inf['dE_HF_act']:.4f}Ec")
        print(f"    E_exc^irr(q=1.0)={inf['E_exc_irr'](np.array([1.0]))[0]:.4f}Ec | "
              f"E_exc^SC(q=1.0)={inf['E_exc_sc'](np.array([1.0]))[0]:.4f}Ec")
        # 1-excitation TDA dimensionless screening parameter x(q) = V0|F10|^2 / (2pi E_exc^irr)
        qs_x = np.array([0.5, 0.8, 1.0, 1.2, 1.5, 2.0])
        V0_x = V_blg_times_q(qs_x, 18.0, True, 50.0, 0.38, eps) / qs_x
        F10_x = np.abs(F_blg(inf['s1'], inf['s0'], qs_x, np.zeros_like(qs_x)))**2
        Ei_x = inf['E_exc_irr'](qs_x)
        x_q = V0_x * F10_x / (2.0 * np.pi * Ei_x)
        v_1exc_ratio = (1.0 - x_q) / (1.0 + x_q)
        assert np.max(x_q) > 1.0 and np.min(v_1exc_ratio) < 0.0  # Proves 1-exc TDA overscreens to V_eff < 0!
        print(f"    1-exc TDA x(q=0.5,0.8,1.0,1.2,1.5,2.0) = {np.round(x_q, 3)} -> V_eff^1exc/V0 = (1-x)/(1+x) = {np.round(v_1exc_ratio, 3)}")

    # =========================================================================
    # SECTION 3: RAW-FOCK SIGN PROOF & N_e=4 EXACT N_exc=0..3 CONVERGENCE STUDY
    # =========================================================================
    print("\n" + "=" * 84)
    print("SECTION 3A: RAW-FOCK-SPACE SIGN PROOF (N_e=4, N_phi=8)")
    print("=" * 84)
    N8 = 8
    L8s = np.sqrt(2.0 * np.pi * N8)
    A8s = 2.0 * np.pi * N8
    full8 = (1 << N8) - 1
    Theta18 = np.arccos(abs(info18_45['s1']['comp'][0][2]))
    ql8_bare = [(s, t, 2 * np.pi * s / L8s, 2 * np.pi * t / L8s, 2 * np.pi / np.hypot(2 * np.pi * s / L8s, 2 * np.pi * t / L8s))
                for s in range(-4, 5) for t in range(-4, 5) if s != 0 or t != 0]
    Q0_a8 = [full8 | sum(1 << (N8 + j) for j in c) for c in combinations(range(N8), 4)]
    Q1_a8 = [(full8 ^ (1 << h)) | sum(1 << (N8 + j) for j in c) for h in range(N8) for c in combinations(range(N8), 5)]
    n0_8, n1_8 = len(Q0_a8), len(Q1_a8)
    map_a8 = {m: i for i, m in enumerate(Q0_a8 + Q1_a8)}
    st_Q0_8 = [m >> N8 for m in Q0_a8]
    mp_Q0_8 = {m: i for i, m in enumerate(st_Q0_8)}
    C8_all = np.zeros((n0_8, n0_8), dtype=float)
    for col, m in enumerate(st_Q0_8):
        mc = full8 ^ m
        inv = sum((mc & ((1 << j) - 1)).bit_count() for j in range(N8) if m & (1 << j))
        C8_all[mp_Q0_8[mc], col] = (-1) ** inv
    W1_8 = np.zeros((N8, N8, N8, N8), dtype=complex)
    for (s, t, qx, qy, Vq) in ql8_bare:
        Tp = bar_rho_single(N8, s, t)
        Tm = bar_rho_single(N8, -s, -t)
        W1_8 += (Vq / A8s) * F_blg_zll(1, 1, qx, qy, Theta18) * F_blg_zll(1, 0, -qx, -qy, Theta18) * np.einsum('ij,kl->ikjl', Tp, Tm)
    H10_ch1_8 = np.zeros((n1_8, n0_8), dtype=complex)
    nz1_8 = np.argwhere(np.abs(W1_8) > 1e-13)
    for col, mask in enumerate(Q0_a8):
        for (i, k, j, l) in nz1_8:
            bj = N8 + j
            if not (mask & (1 << bj)):
                continue
            s1b = (mask & ((1 << bj) - 1)).bit_count()
            m1 = mask ^ (1 << bj)
            if not (m1 & (1 << l)):
                continue
            s2b = (m1 & ((1 << l) - 1)).bit_count()
            m2 = m1 ^ (1 << l)
            bk, bi = N8 + k, N8 + i
            if (m2 & (1 << bk)) or (m2 & (1 << bi)) or bk == bi:
                continue
            s3b = (m2 & ((1 << bk) - 1)).bit_count()
            m3 = m2 | (1 << bk)
            s4b = (m3 & ((1 << bi) - 1)).bit_count()
            m4 = m3 | (1 << bi)
            H10_ch1_8[map_a8[m4] - n0_8, col] += ((-1) ** (s1b + s2b + s3b + s4b)) * W1_8[i, k, j, l]
    H_ch1_RAW = -(H10_ch1_8.conj().T @ H10_ch1_8)

    beta_m8 = [full8] + [(full8 ^ (1 << h)) | (1 << (N8 + p)) for p in range(N8) for h in range(N8)]
    beta_mp8 = {m: i for i, m in enumerate(beta_m8)}
    ra8_cache, spb8_cache = {}, {}
    rho_a8_q, rb01_8, rb11_8 = {}, {}, {}
    for (s, t, qx, qy, Vq) in ql8_bare:
        kp = (s % (2 * N8), t % (2 * N8))
        km = ((-s) % (2 * N8), (-t) % (2 * N8))
        if km not in ra8_cache:
            ra8_cache[km] = apply_one_body(st_Q0_8, mp_Q0_8, bar_rho_single(N8, -s, -t))
        if kp not in spb8_cache:
            T = bar_rho_single(N8, s, t)
            blks = {}
            for a in (0, 1):
                for b in (0, 1):
                    M2 = np.zeros((2 * N8, 2 * N8), dtype=complex)
                    M2[a * N8:(a + 1) * N8, b * N8:(b + 1) * N8] = T
                    blks[(a, b)] = apply_one_body(beta_m8, beta_mp8, M2)
            spb8_cache[kp] = blks
        blks = spb8_cache[kp]
        rb = sum(F_blg_zll(a, b, qx, qy, Theta18) * blks[(a, b)] for a in (0, 1) for b in (0, 1))
        rho_a8_q[(s, t)] = (Vq / A8s) * F_blg_zll(1, 1, -qx, -qy, Theta18) * ra8_cache[km]
        rb01_8[(s, t)] = rb[1:, 0]
        rb11_8[(s, t)] = rb[1:, 1:]
    V10_sp = np.zeros((64, n0_8, n0_8), dtype=complex)
    for key in rho_a8_q:
        V10_sp += np.einsum('b,ij->bij', rb01_8[key], rho_a8_q[key])
    W10_sp = np.zeros_like(V10_sp)
    for key in rho_a8_q:
        W10_sp += np.einsum('ij,bjk->bik', rho_a8_q[key], np.tensordot(rb11_8[key], V10_sp, axes=([1], [0])))
    H_ch3_RAW = np.einsum('bji,bjk->ik', np.conj(V10_sp), W10_sp)
    H1_odd = 0.5 * (H_ch1_RAW - C8_all @ H_ch1_RAW.conj() @ C8_all.T)
    H3_odd = 0.5 * (H_ch3_RAW - C8_all @ H_ch3_RAW.conj() @ C8_all.T)
    cos_raw = float(np.vdot(H1_odd, H3_odd).real / (np.linalg.norm(H1_odd) * np.linalg.norm(H3_odd)))
    V_pf8_list = []
    for ky_mr in [0, 2, 4, 6]:
        st_k, _, Hmr_k = build_H_MR_ky(8, 4, ky_mr, n_grid=12)
        ev_k, ec_k = np.linalg.eigh(Hmr_k)
        for idx_z in range(int(np.sum(ev_k < 1e-7))):
            v_full = np.zeros(n0_8, dtype=complex)
            for ii, mk in enumerate(st_k):
                v_full[mp_Q0_8[mk]] = ec_k[ii, idx_z]
            V_pf8_list.append(v_full)
    V_pf8 = np.column_stack(V_pf8_list)
    assert V_pf8.shape[1] == 6
    V_apf8 = C8_all @ np.conj(V_pf8)
    dE_pf_ch1 = float((np.trace(V_pf8.conj().T @ H_ch1_RAW @ V_pf8) - np.trace(V_apf8.conj().T @ H_ch1_RAW @ V_apf8)).real / 6.0)
    dE_pf_ch3 = float((np.trace(V_pf8.conj().T @ H_ch3_RAW @ V_pf8) - np.trace(V_apf8.conj().T @ H_ch3_RAW @ V_apf8)).real / 6.0)
    print(f"  Raw-Fock N_e=4, N_phi=8 (6 MR zero modes): cos<H1_odd,H3_odd>={cos_raw:+.6f}")
    print(f"    Ch1 (1/Delta_10):  E_Pf - E_aPf = {dE_pf_ch1:+.6f} (Pf) | Ch3 (1/Delta_b^2): {dE_pf_ch3:+.6f} (aPf) | ratio={abs(dE_pf_ch3/dE_pf_ch1):.4f} Ec")
    assert cos_raw < -0.92 and dE_pf_ch1 < 0 and dE_pf_ch3 > 0

    print("\n" + "=" * 84)
    print("SECTION 3B: EXACT N_exc = 0 -> 1 -> 2 -> 3 CONVERGENCE ON N_e=4, N_phi=8 (0,2)")
    print("=" * 84)
    t3b = time.time()
    orbs4_02, _, _, pf4_1o, apf4_1o, ov4_02 = build_pf_apf_2d(8, 4, 2, 0, n_grid=12)
    orbs4_a, mp4_a = build_orbits_selective(8, 4, 4, 2, target_n2_sectors=None)
    orbs4_b, mp4_b = build_orbits_selective(8, 4, 0, 3, target_n2_sectors=None)
    Ra4 = build_rho_ab_superfast(8, 4, orbs4_a, mp4_a, 2, skip_n2_diag_nonzero_q=False)
    Rb4 = build_rho_ab_superfast(8, 4, orbs4_b, mp4_b, 3, skip_n2_diag_nonzero_q=False)
    pf4_a = align_vec_to_2orb_orbits(pf4_1o, orbs4_02, mp4_a[(0, 0, 2)], 8)
    apf4_a = align_vec_to_2orb_orbits(apf4_1o, orbs4_02, mp4_a[(0, 0, 2)], 8)
    print(f"  N_e=4, N_phi=8 (0,2): |<Pf|aPf>|^2 = {ov4_02:.4f} (setup {time.time()-t3b:.1f}s)")

    p4_66 = prepare_torus_interaction_2orb(8, 4, 18.0, 6.6, orbs4_a, mp4_a, orbs4_b, mp4_b, 2, 3, q_cut=6)
    p4_45 = prepare_torus_interaction_2orb(8, 4, 18.0, 4.5, orbs4_a, mp4_a, orbs4_b, mp4_b, 2, 3, q_cut=6)
    spec4_66 = solve_isolated_spectator(orbs4_b, p4_66['Hb'], 3)
    spec4_45 = solve_isolated_spectator(orbs4_b, p4_45['Hb'], 3)
    for eps, sp in [(6.6, spec4_66), (4.5, spec4_45)]:
        e2, _, _, w2 = sp[2]
        e3, _, _, w3 = sp[3]
        print(f"  Isolated spectator GS (eps={eps}): nb<=2 E={e2:+.6f} w={[round(x,4) for x in w2]} | nb<=3 E={e3:+.6f} w={[round(x,4) for x in w3]}")
        assert w3[3] < 0.001

    _S3B_STATE.clear()
    _S3B_STATE.update({
        'orbs_a': orbs4_a, 'orbs_b': orbs4_b, 'Ra': Ra4, 'Rb': Rb4, 'pf': pf4_a, 'apf': apf4_a,
        '6.6_mad':   {'Ha': p4_66['Ha_mad'],   'Hb': p4_66['Hb'], 'M_ab': p4_66['M_ab'], 'spec_gs': spec4_66, 'lbl': f"eps=6.6 (Madelung E_mad={p4_66['E_mad']:+.4f})"},
        '6.6_nomad': {'Ha': p4_66['Ha_nomad'], 'Hb': p4_66['Hb'], 'M_ab': p4_66['M_ab'], 'spec_gs': spec4_66, 'lbl': "eps=6.6 (Unmodified torus E_mad=0)"},
        '4.5_mad':   {'Ha': p4_45['Ha_mad'],   'Hb': p4_45['Hb'], 'M_ab': p4_45['M_ab'], 'spec_gs': spec4_45, 'lbl': f"eps=4.5 (Madelung E_mad={p4_45['E_mad']:+.4f})"},
    })

    # N_FE=0 (N_exc<=2) sequential (<0.2s) + N_FE=1 (N_exc<=1, 2, 3) in parallel via fork Pool!
    s3b_jobs = []
    for key in ['6.6_mad', '6.6_nomad', '4.5_mad']:
        s3b_jobs.append((key, 1, 1, 1, 3, 1e-6))
        s3b_jobs.append((key, 2, 2, 2, 3, 1e-6))
        s3b_jobs.append((key, 2, 3, 3, 3, 1e-5))
    s3b_out = _fork_map(_worker_s3b, s3b_jobs, max_workers=6)
    s3b_by = {(k, n): (dim, herr, res) for (k, n, dim, herr, res) in s3b_out}

    for key in ['6.6_mad', '6.6_nomad', '4.5_mad']:
        st = _S3B_STATE[key]
        print(f"\n  [{st['lbl']}]:")
        ev0, ec0, si0, d0, h0 = solve_batched_2flavor(8, 4, 0, 2, orbs4_a, orbs4_b, st['Ha'], st['Hb'], Ra4, Rb4, st['M_ab'], 2, 0, 2, k_eigs=2)
        r0 = analyze_2flavor_states(ev0, ec0, si0, orbs4_a, orbs4_b, 0, 2, 0, 2, st['spec_gs'], pf4_a, apf4_a, None)
        print(f"    N_FE=0, N_exc<=2 (dim={d0:5d}): E0={r0[0]['E']:+.6f} w0={r0[0]['wn'][0]:.3f} w2={r0[0]['wn'][2]:.3f} | "
              f"BARE=({r0[0]['ov']['bare'][0]:.4f},{r0[0]['ov']['bare'][1]:.4f}) -> PFAFFIAN")
        assert r0[0]['ov']['bare'][0] > r0[0]['ov']['bare'][1]
        for ntot in [1, 2, 3]:
            dim, herr, res = s3b_by[(key, ntot)]
            s0, s1 = res[0], res[1]
            dE = s1['E'] - s0['E']
            ws = " ".join(f"w{n}={s0['wn'].get(n,0):.3f}" for n in range(ntot + 1))
            print(f"    N_FE=1, N_exc<={ntot} (dim={dim:5d}, Herm={herr:.1e}): E0={s0['E']:+.6f}, dE={dE:.5f} | {ws} | "
                  f"BARE=({s0['ov']['bare'][0]:.4f},{s0['ov']['bare'][1]:.4f}) DRESSED=({s0['ov']['dressed'][0]:.4f},{s0['ov']['dressed'][1]:.4f}) "
                  f"RDM=({s0['ov']['rdm'][0]:.4f},{s0['ov']['rdm'][1]:.4f}) COND=({s0['ov']['cond'][0]:.4f},{s0['ov']['cond'][1]:.4f})")
            assert s0['ov']['bare'][1] > s0['ov']['bare'][0]
            assert s0['ov']['rdm'][1] > s0['ov']['rdm'][0]
            if ntot == 3:
                assert s0['wn'][3] < 0.03
    print(f"  (Section 3B complete in {time.time()-t3b:.1f}s)")

    # =========================================================================
    # SECTION 4: PLANAR 3-BODY HALDANE PSEUDOPOTENTIALS (m=3..9; B=18T)
    # =========================================================================
    print("\n" + "=" * 84)
    print("SECTION 4: BLG PLANAR 3-BODY HALDANE PSEUDOPOTENTIALS (m=3,5,6,7,8,9; B=18T)")
    print("=" * 84)
    s0_45, s1_45 = info18_45['s0'], info18_45['s1']
    rem_45 = [s for s in info18_45['sts'] if s['tag'] not in ('ZLL_0', 'ZLL_1')]
    u_g, w_g = roots_laguerre(80)
    pg = u_g * 0.25
    wpg = w_g * 0.25 * np.exp(u_g)

    def V_tq_scheme(q, B_t, nfe, inf, mode='tda_bse', dg=50.0, eps=4.5, om=0.0):
        qV0 = V_blg_times_q(q, B_t, True, dg, 0.38, eps)
        if nfe == 0 or mode == 'none':
            return qV0
        V0 = qV0 / np.maximum(q, 1e-12)
        F10sq = np.abs(F_blg(inf['s1'], inf['s0'], q, np.zeros_like(q)))**2
        if mode == 'bse_rpa':
            Pi = (1.0 / np.pi) * F10sq / inf['E_exc_irr'](q)
        elif mode == 'sc_bse0':
            Pi = (1.0 / np.pi) * F10sq / inf['E_exc_sc'](q)
        elif mode == 'dyn_bse':
            ei = inf['E_exc_irr'](q)
            Pi = (1.0 / np.pi) * F10sq * (ei / (ei**2 + om**2))
        elif mode == 'tda_bse':
            Pi = (0.5 / np.pi) * F10sq / inf['E_exc_irr'](q)
        elif mode == 'hf_rpa':
            Pi = (1.0 / np.pi) * F10sq / inf['dE_HF_spec']
        else:
            raise ValueError(mode)
        return qV0 / (1.0 + nfe * V0 * Pi)

    kl_all = [(0, 1), (1, 1), (0, 2), (2, 1), (1, 2), (0, 3), (3, 1)]

    def k_ch2_45(q1x, q1y, q2x, q2y):
        q1, q2 = np.hypot(q1x, q1y), np.hypot(q2x, q2y)
        qV1 = V_blg_times_q(q1, 18.0, True, 50.0, 0.38, 4.5)
        qV2 = V_blg_times_q(q2, 18.0, True, 50.0, 0.38, 4.5)
        F11_1 = F_blg(s1_45, s1_45, q1x, q1y)
        F11_2 = F_blg(s1_45, s1_45, q2x, q2y)
        cross = q1x * q2y - q1y * q2x
        S = np.zeros_like(q1x, dtype=complex)
        for sr in rem_45:
            S += F_blg(s1_45, sr, -q1x, -q1y) * F_blg(sr, s1_45, -q2x, -q2y) / ((sr['E'] - s1_45['E']) / info18_45['Ec'])
        return -6.0 * qV1 * qV2 * F11_1 * F11_2 * np.exp(-0.5j * cross) * S

    V_ch2 = compute_V3_q1q2(k_ch2_45, kl_all[:5], n_q=22, n_phi=28)

    def make_ch1_ch3_V3(inf, eps, mode, om=0.0):
        s0, s1 = inf['s0'], inf['s1']
        F00_p = np.real(F_blg(s0, s0, pg, np.zeros_like(pg)))
        F11_p = np.real(F_blg(s1, s1, pg, np.zeros_like(pg)))
        F102_p = np.abs(F_blg(s1, s0, pg, np.zeros_like(pg)))**2
        dE1_0 = inf['dE_HF_act']
        mg1 = (V_tq_scheme(pg, 18.0, 1, inf, mode, 50.0, eps, om) / (2.0 * np.pi)) * wpg
        dE1_1 = inf['dE_bare'] + np.sum(mg1 * (F00_p**2 - F102_p)) + 0.5 * np.sum(mg1 * (F102_p - F11_p**2))

        def k1(q1x, q1y, q2x, q2y, nfe, dEv):
            q1, q2 = np.hypot(q1x, q1y), np.hypot(q2x, q2y)
            qV1 = V_tq_scheme(q1, 18.0, nfe, inf, mode, 50.0, eps, om)
            qV2 = V_tq_scheme(q2, 18.0, nfe, inf, mode, 50.0, eps, om)
            cross = q1x * q2y - q1y * q2x
            return -6.0 * qV1 * qV2 * F_blg(s1, s1, q1x, q1y) * F_blg(s1, s1, q2x, q2y) * np.exp(-0.5j * cross) * (F_blg(s1, s0, -q1x, -q1y) * F_blg(s0, s1, -q2x, -q2y) / (-dEv))

        def k3(q1x, q1y, q2x, q2y):
            q3x, q3y = -q1x - q2x, -q1y - q2y
            q1, q2, q3 = np.hypot(q1x, q1y), np.hypot(q2x, q2y), np.hypot(q3x, q3y)
            qV1 = V_tq_scheme(q1, 18.0, 1, inf, mode, 50.0, eps, om)
            qV2 = V_tq_scheme(q2, 18.0, 1, inf, mode, 50.0, eps, om)
            qV3 = V_tq_scheme(q3, 18.0, 1, inf, mode, 50.0, eps, om)
            V3 = qV3 / np.maximum(q3, 1e-12)
            cross = q1x * q2y - q1y * q2x
            br = F_blg(s1, s1, -q2x, -q2y) * np.exp(+0.5j * cross) - F_blg(s0, s0, -q2x, -q2y) * np.exp(-0.5j * cross)
            e1 = np.sqrt(inf['E_exc_irr'](q1)**2 + om**2) if mode == 'dyn_bse' else inf['E_exc_irr'](q1)
            e3 = np.sqrt(inf['E_exc_irr'](q3)**2 + om**2) if mode == 'dyn_bse' else inf['E_exc_irr'](q3)
            return +6.0 / (2 * np.pi) / (e1 * e3) * (qV1 * qV2 * V3) * F_blg(s1, s1, q1x, q1y) * F_blg(s1, s1, q2x, q2y) * F_blg(s1, s1, q3x, q3y) * F_blg(s0, s1, -q3x, -q3y) * F_blg(s1, s0, -q1x, -q1y) * br

        Vo = compute_V3_q1q2(lambda a, b, c, d: k1(a, b, c, d, 0, dE1_0), kl_all, n_q=22, n_phi=28)
        Ve1 = compute_V3_q1q2(lambda a, b, c, d: k1(a, b, c, d, 1, dE1_1), kl_all, n_q=22, n_phi=28)
        Ve3 = compute_V3_q1q2(k3, kl_all, n_q=22, n_phi=28)
        return Vo, Ve1, Ve3

    Vo_C, Ve1_C, Ve3_C = make_ch1_ch3_V3(info18_45, 4.5, 'bse_rpa')
    Vo_T, Ve1_T, Ve3_T = make_ch1_ch3_V3(info18_66, 6.6, 'tda_bse')
    print(f"  Channel 2 (remote 4-band |M|>=2, B=18T, eps=4.5): V_3 = {V_ch2[((0,1),(0,1))].real:+.6f} Ec "
          f"(ratio |Ch1_odd/Ch2| = {abs(Vo_C[((0,1),(0,1))].real/V_ch2[((0,1),(0,1))].real):.1f}x)")
    assert abs(V_ch2[((0, 1), (0, 1))].real) < 5e-4
    for title, Vo, Ve1, Ve3 in [("Full-BSE-0 (eps=4.5)", Vo_C, Ve1_C, Ve3_C), ("TDA-BSE (eps=6.6)", Vo_T, Ve1_T, Ve3_T)]:
        print(f"\n  {title}:")
        print(f"    {'m':>6s} | {'Odd Ch1':>11s} | {'Even Ch1':>11s} | {'Even Ch3':>11s} | {'Even NET':>11s}")
        for p1, p2, tag in [((0, 1), (0, 1), '3'), ((1, 1), (1, 1), '5'), ((0, 2), (0, 2), '6'), ((2, 1), (2, 1), '7'),
                            ((1, 2), (1, 2), '8'), ((0, 3), (0, 3), '9(03)'), ((0, 3), (3, 1), '9(off)'), ((3, 1), (3, 1), '9(31)')]:
            print(f"    {tag:>6s} | {Vo[(p1,p2)].real:+11.6f} | {Ve1[(p1,p2)].real:+11.6f} | {Ve3[(p1,p2)].real:+11.6f} | {(Ve1[(p1,p2)]+Ve3[(p1,p2)]).real:+11.6f}")
        assert Vo[((0, 1), (0, 1))].real > 0 and (Ve1[((0, 1), (0, 1))] + Ve3[((0, 1), (0, 1))]).real < 0

    # =========================================================================
    # SECTION 5: FINITE-SIZE SCALING (N_e = 6, 8, 10) & m <= 3..9 TRUNCATION AUDIT
    # =========================================================================
    print("\n" + "=" * 84)
    print("SECTION 5: UNTRUNCATED 3-BODY FINITE-SIZE SCALING (N_e = 6, 8, 10) & TRUNCATION AUDIT")
    print("=" * 84)
    t5 = time.time()
    s5_jobs = [
        (12, 6, 3, 3, 12, 6),
        (16, 8, 4, 0, 14, 6),
        (20, 10, 5, 0, 10, 7),
        (20, 10, 5, 5, 10, 7),
    ]
    s5_res = _fork_map(_worker_s5_pf_ds3, s5_jobs, max_workers=4)
    orbs8_44, mp8_44, _, pf8_44, apf8_44, ov8_44 = build_pf_apf_2d(16, 8, 4, 4, n_grid=14)
    (_, _, _, _, _, _, _, _, ov6_33, trip6_33) = s5_res[0]
    (_, _, _, _, orbs8_04, mp8_04, pf8_04, apf8_04, ov8_04, trip8_04) = s5_res[1]
    (_, _, _, _, orbs10_05, mp10_05, pf10_05, apf10_05, ov10_05, trip10_05) = s5_res[2]
    (_, _, _, _, orbs10_55, mp10_55, pf10_55, apf10_55, ov10_55, trip10_55) = s5_res[3]
    print(f"  Exact Pf/aPf overlaps ({time.time()-t5:.1f}s): Ne=6(3,3)={ov6_33:.4f}, Ne=8(0,4)={ov8_04:.4f}, "
          f"Ne=8(4,4)={ov8_44:.4f}, Ne=10(0,5)={ov10_05:.4f}, Ne=10(5,5)={ov10_55:.4f}")
    assert ov10_55 < 0.01

    A8, qx8, qy8, q8, i1_8, i2_8, i3_8, ds3_8v, cross8 = trip8_04
    qax8 = np.sqrt(1.5) * (qx8[i1_8] + qx8[i2_8])
    qay8 = np.sqrt(1.5) * (qy8[i1_8] + qy8[i2_8])
    qbx8 = (qx8[i1_8] - qx8[i2_8]) / np.sqrt(2.0)
    qby8 = (qy8[i1_8] - qy8[i2_8]) / np.sqrt(2.0)
    kl_pairs = [((0, 1), (0, 1), '3', 1), ((1, 1), (1, 1), '5', 1), ((0, 2), (0, 2), '6', 1), ((2, 1), (2, 1), '7', 1),
                ((1, 2), (1, 2), '8', 1), ((0, 3), (0, 3), '9(03)', 1), ((0, 3), (3, 1), '9(off)', 2), ((3, 1), (3, 1), '9(31)', 1)]
    dP_map = {}
    for k1, k2, tag, _ in kl_pairs:
        _, v1 = laughlin_3fermion_state(*k1)
        _, v2 = laughlin_3fermion_state(*k2)
        M = np.zeros(len(i1_8), dtype=complex)
        for (na2, nb2), c2 in v2.items():
            for (na1, nb1), c1 in v1.items():
                M += (c2 * c1) * G_gc(na2, na1, -qax8, -qay8) * G_gc(nb2, nb1, -qbx8, -qby8)
        dp = np.sum((2.0 * np.pi**2 / A8**2) * M * ds3_8v) / 8.0
        assert abs(dp.imag) < 1e-13
        dP_map[(k1, k2)] = dp.real

    def eval_untrunc(Nphi, Ne, trip, B_t, u_eV=0.0, dg=50.0, eps=4.5, mode='bse_rpa', va=+1, vb=-1, om=0.0):
        A, qxv, qyv, qv, i1, i2, i3, ds3v, cross = trip
        _, _, _, Ec = blg_scales(B_t, eps_hbn=eps)
        stsa = solve_blg_4band(B_t, u_eV, va, 5)
        stsb = solve_blg_4band(B_t, u_eV, vb, 5)
        s0a = [s for s in stsa if s['tag'] == 'ZLL_0'][0]
        s1a = [s for s in stsa if s['tag'] == 'ZLL_1'][0]
        s0b = [s for s in stsb if s['tag'] == 'ZLL_0'][0]
        s1b = [s for s in stsb if s['tag'] == 'ZLL_1'][0]
        dEa = (s1a['E'] - s0a['E']) / Ec
        dEb = (s1b['E'] - s0b['E']) / Ec
        pV0 = V_blg_times_q(pg, B_t, True, dg, 0.38, eps)
        mg0 = (pV0 / (2 * np.pi)) * wpg
        F00a = np.real(F_blg(s0a, s0a, pg, np.zeros_like(pg)))
        F11a = np.real(F_blg(s1a, s1a, pg, np.zeros_like(pg)))
        F10a2 = np.abs(F_blg(s1a, s0a, pg, np.zeros_like(pg)))**2
        F00b = np.real(F_blg(s0b, s0b, pg, np.zeros_like(pg)))
        F11b = np.real(F_blg(s1b, s1b, pg, np.zeros_like(pg)))
        F10b2 = np.abs(F_blg(s1b, s0b, pg, np.zeros_like(pg)))**2
        E_self_b = float(np.sum(mg0 * (F00b**2 - F10b2)))
        base_b = mg0 * F11b * F00b
        dE_HF_b = dEb + E_self_b

        def E_irr_b(qa):
            return np.maximum(dE_HF_b - j0(qa[:, None] * pg[None, :]) @ base_b, 0.02)

        if mode == 'sc_bse0':
            V0_p = pV0 / np.maximum(pg, 1e-12)
            V_sc_p = V0_p.copy()
            for _ in range(50):
                mgs = (pg * V_sc_p / (2 * np.pi)) * wpg
                Esp = dEb + np.sum(mgs * (F00b**2 - F10b2)) - j0(pg[:, None] * pg[None, :]) @ (mgs * F11b * F00b)
                V_sc_p = 0.5 * V_sc_p + 0.5 * (V0_p / (1.0 + V0_p * (1.0 / np.pi) * F10b2 / Esp))
            mgs = (pg * V_sc_p / (2 * np.pi)) * wpg
            Es_sc = float(np.sum(mgs * (F00b**2 - F10b2)))
            base_sc = mgs * F11b * F00b
            def E_sc_b(qa):
                return np.maximum(dEb + Es_sc - j0(qa[:, None] * pg[None, :]) @ base_sc, 0.02)

        def Vfn(qa, nfe):
            V0 = V_blg_times_q(qa, B_t, True, dg, 0.38, eps) / np.maximum(qa, 1e-12)
            if nfe == 0:
                return V0
            F10sq = np.abs(F_blg(s1b, s0b, qa, np.zeros_like(qa)))**2
            if mode == 'hf_rpa':
                Pi = (1.0 / np.pi) * F10sq / dE_HF_b
            elif mode == 'tda_bse':
                Pi = (0.5 / np.pi) * F10sq / E_irr_b(qa)
            elif mode == 'bse_rpa':
                Pi = (1.0 / np.pi) * F10sq / E_irr_b(qa)
            elif mode == 'sc_bse0':
                Pi = (1.0 / np.pi) * F10sq / E_sc_b(qa)
            elif mode == 'dyn_bse':
                ei = E_irr_b(qa)
                Pi = (1.0 / np.pi) * F10sq * (ei / (ei**2 + om**2))
            else:
                raise ValueError(mode)
            return V0 / (1.0 + V0 * Pi)

        dE1_0 = dEa + np.sum(mg0 * (F00a**2 - F10a2)) + 0.5 * np.sum(mg0 * (F10a2 - F11a**2))
        mg1 = (pg * Vfn(pg, 1) / (2 * np.pi)) * wpg
        dE1_1 = dEa + np.sum(mg1 * (F00a**2 - F10a2)) + 0.5 * np.sum(mg1 * (F10a2 - F11a**2))
        V0v = Vfn(qv, 0)
        V1v = Vfn(qv, 1)
        if mode == 'hf_rpa':
            Ebv = dE_HF_b * np.ones_like(qv)
        elif mode == 'sc_bse0':
            Ebv = E_sc_b(qv)
        elif mode == 'dyn_bse':
            Ebv = np.sqrt(E_irr_b(qv)**2 + om**2)
        else:
            Ebv = E_irr_b(qv)
        Fa11 = F_blg(s1a, s1a, qxv, qyv)
        Fa10m = F_blg(s1a, s0a, -qxv, -qyv)
        Fa01m = F_blg(s0a, s1a, -qxv, -qyv)
        Fb10m = F_blg(s1b, s0b, -qxv, -qyv)
        Fb01m = F_blg(s0b, s1b, -qxv, -qyv)
        Fb11m = F_blg(s1b, s1b, -qxv, -qyv)
        Fb00m = F_blg(s0b, s0b, -qxv, -qyv)
        b1 = (1.0 / A**2) * Fa11[i1] * Fa11[i2] * Fa10m[i1] * Fa01m[i2] * np.exp(-0.5j * cross) * ds3v
        c1_0 = np.sum((V0v[i1] * V0v[i2] / dE1_0) * b1) / Ne
        c1_1 = np.sum((V1v[i1] * V1v[i2] / dE1_1) * b1) / Ne
        br = Fb11m[i2] * np.exp(+0.5j * cross) - Fb00m[i2] * np.exp(-0.5j * cross)
        c3 = np.sum((Nphi / A**3) * (V1v[i1] * V1v[i2] * V1v[i3] / (Ebv[i1] * Ebv[i3])) * Fa11[i1] * Fa11[i2] * Fa11[i3] * Fb01m[i3] * Fb10m[i1] * br * ds3v) / Ne
        assert max(abs(c1_0.imag), abs(c3.imag)) < 1e-13
        return c1_0.real, c1_1.real, c3.real

    u_C8 = eval_untrunc(16, 8, trip8_04, 18.0, 0.0, 50.0, 4.5, 'bse_rpa')
    print("\n  Truncation convergence sum_{m<=M_max} V_m^(3)*Delta P_m vs UNTRUNCATED (B=18T, Full-BSE-0, eps=4.5, Ne=8 (0,4)):")
    print(f"    {'M_max':>8s} | {'Odd Ch1':>11s} | {'Even Ch1':>11s} | {'Even Ch3':>11s} | {'Even NET':>11s}")
    for m_cut, lbl in [(1, 'm <= 3'), (2, 'm <= 5'), (3, 'm <= 6'), (4, 'm <= 7'), (5, 'm <= 8'), (8, 'm <= 9')]:
        sub = kl_pairs[:m_cut]
        so = sum(mult * Vo_C[(k1, k2)].real * dP_map[(k1, k2)] for (k1, k2, _, mult) in sub)
        se1 = sum(mult * Ve1_C[(k1, k2)].real * dP_map[(k1, k2)] for (k1, k2, _, mult) in sub)
        se3 = sum(mult * Ve3_C[(k1, k2)].real * dP_map[(k1, k2)] for (k1, k2, _, mult) in sub)
        print(f"    {lbl:>8s} | {so:+11.6f} | {se1:+11.6f} | {se3:+11.6f} | {se1+se3:+11.6f}")
        assert (se1 + se3) > 0
        if lbl == 'm <= 8':
            assert so > 0 and se3 < 0
        if lbl == 'm <= 9':
            assert so < 0 and se3 > 0
    print(f"    {'UNTRUNC':>8s} | {u_C8[0]:+11.6f} | {u_C8[1]:+11.6f} | {u_C8[2]:+11.6f} | {u_C8[1]+u_C8[2]:+11.6f}")
    assert u_C8[0] < 0 and (u_C8[1] + u_C8[2]) > 0

    fs_sets = [(12, 6, trip6_33, "Ne=6(3,3)"), (16, 8, trip8_04, "Ne=8(0,4)"),
               (20, 10, trip10_05, "Ne=10(0,5)"), (20, 10, trip10_55, "Ne=10(5,5)")]
    for eps in [6.6, 4.5]:
        print(f"\n  Finite-size scaling (E_Pf - E_aPf)/N_e [E_C] across N_e=6,8,10 (B=18T, eps_hBN={eps}):")
        print(f"    {'Scheme':<20s} | {'Ne=6(3,3)':>12s} | {'Ne=8(0,4)':>12s} | {'Ne=10(0,5)':>12s} | {'Ne=10(5,5)':>12s}")
        for tag, nfe, mode, om in [
            ("N_FE=0 (V_RPA^0)",    0, 'tda_bse', 0.0),
            ("HF-RPA (no exc)",     1, 'hf_rpa',  0.0),
            ("Full-BSE-0 (w=0)",    1, 'bse_rpa', 0.0),
            ("Dyn-BSE (w=0.15Ec)",  1, 'dyn_bse', 0.15),
            ("Dyn-BSE (w=0.20Ec)",  1, 'dyn_bse', 0.20),
            ("TDA-BSE (Pi/2)",      1, 'tda_bse', 0.0),
        ]:
            vals = []
            for (Nphi_f, Ne_f, trip_f, _) in fs_sets:
                c10, c11, c3 = eval_untrunc(Nphi_f, Ne_f, trip_f, 18.0, 0.0, 50.0, eps, mode, +1, -1, om)
                net = c10 if nfe == 0 else (c11 + c3)
                vals.append(net)
            row = f"    {tag:<20s} |" + "".join(f" {v:+.5f}({'Pf' if v<0 else 'aP'}) |" for v in vals)
            print(row)
            if nfe == 0 or mode == 'hf_rpa':
                assert all(v < 0 for v in vals)
            else:
                assert all(v > 0 for v in vals)

    # =========================================================================
    # SECTION 6: HALDANE V_m, PH-TUNNELING VS. TRUE NON-PAIRED GAPS & FULL-TORUS
    #            CFL COMPETITION AUDIT ACROSS N_e = 6, 8, 10 (ALL (Kx, Ky))
    # =========================================================================
    print("\n" + "=" * 84)
    print("SECTION 6: HALDANE V_m, PH-SPLITTING VS. NON-PAIRED GAPS & FULL-TORUS CFL AUDIT")
    print("=" * 84)
    t6 = time.time()

    # 6A: Exact 2-body Haldane pseudopotentials V_m = int (q dq / 2pi) V(q)|F(q)|^2 L_m(q^2) e^{-q^2/2}
    u_h, w_h = roots_laguerre(120)
    qh = u_h * 0.25
    wqh = w_h * 0.25 * np.exp(u_h)

    def haldane_Vm_from_qVe(qVe):
        return {m: float(np.sum((qVe / (2.0 * np.pi)) * eval_genlaguerre(m, 0, qh**2) * np.exp(-0.5 * qh**2) * wqh))
                for m in (0, 1, 3, 5)}

    v_gaas0 = haldane_Vm_from_qVe(2.0 * np.pi * np.exp(-0.5 * qh**2))
    v_gaas1 = haldane_Vm_from_qVe(2.0 * np.pi * ((1.0 - 0.5 * qh**2)**2) * np.exp(-0.5 * qh**2))
    assert abs(v_gaas0[0] - np.sqrt(np.pi) / 2.0) < 1e-5
    assert abs(v_gaas0[1] - np.sqrt(np.pi) / 4.0) < 1e-5
    assert abs(v_gaas0[1] / v_gaas0[3] - 1.6) < 1e-4
    print("  [6A] Exact 2-body Haldane pseudopotentials (GaAs benchmarks & BLG B=18T):")
    print(f"    GaAs 0LL (CFL): V1={v_gaas0[1]:.5f}, V3={v_gaas0[3]:.5f}, V5={v_gaas0[5]:.5f} | V1/V3={v_gaas0[1]/v_gaas0[3]:.4f}, V3/V5={v_gaas0[3]/v_gaas0[5]:.4f}")
    print(f"    GaAs 1LL (MR) : V1={v_gaas1[1]:.5f}, V3={v_gaas1[3]:.5f}, V5={v_gaas1[5]:.5f} | V1/V3={v_gaas1[1]/v_gaas1[3]:.4f}, V3/V5={v_gaas1[3]/v_gaas1[5]:.4f}")

    schemes_s6 = [
        ("N_FE=0 (V_RPA^0)    ", 0, 'none',    0.0),
        ("HF-RPA (no excitons)", 1, 'hf_rpa',  0.0),
        ("Full-BSE-0 (w=0)    ", 1, 'bse_rpa', 0.0),
        ("SC-BSE-0 (self-cons)", 1, 'sc_bse0', 0.0),
        ("Dyn-BSE (w=0.10 Ec) ", 1, 'dyn_bse', 0.10),
        ("Dyn-BSE (w=0.15 Ec) ", 1, 'dyn_bse', 0.15),
        ("Dyn-BSE (w=0.20 Ec) ", 1, 'dyn_bse', 0.20),
        ("TDA-BSE (Pi/2)      ", 1, 'tda_bse', 0.0),
    ]
    for eps, inf in [(6.6, info18_66), (4.5, info18_45)]:
        print(f"    BLG B=18T, eps_hBN={eps}:")
        F11sq_h = np.abs(F_blg(inf['s1'], inf['s1'], qh, np.zeros_like(qh)))**2
        for tag, nfe, mode, om in schemes_s6:
            qVe = V_tq_scheme(qh, 18.0, nfe, inf, mode, 50.0, eps, om) * F11sq_h
            vm = haldane_Vm_from_qVe(qVe)
            print(f"      {tag} | V1={vm[1]:.5f}, V3={vm[3]:.5f}, V5={vm[5]:.5f} | V1/V3={vm[1]/vm[3]:.4f}, V3/V5={vm[3]/vm[5]:.4f}")

    # 6B: Build all irreducible 2D bases for N_e=6, 8, 10 + 0LL CFL reference ground states
    bases_s6 = {Ne: build_all_2d_bases_fast(2 * Ne, Ne) for Ne in (6, 8, 10)}
    orbs6_03_s6, mp6_03_s6, _, pf6_03_s6, apf6_03_s6, _ = build_pf_apf_2d(12, 6, 3, 0, n_grid=12)
    orbs6_33_s6, mp6_33_s6, _, pf6_33_s6, apf6_33_s6, _ = build_pf_apf_2d(12, 6, 3, 3, n_grid=12)
    bases_s6[6][(0, 3)] = (orbs6_03_s6, mp6_03_s6)
    bases_s6[6][(3, 3)] = (orbs6_33_s6, mp6_33_s6)
    bases_s6[8][(0, 4)] = (orbs8_04, mp8_04)
    bases_s6[8][(4, 4)] = (orbs8_44, mp8_44)
    bases_s6[10][(0, 5)] = (orbs10_05, mp10_05)
    bases_s6[10][(5, 5)] = (orbs10_55, mp10_55)

    def make_ph_pair(pf, apf):
        ov_c = np.vdot(pf, apf)
        apf_al = apf * np.exp(-1j * np.angle(ov_c)) if abs(ov_c) > 1e-12 else apf
        pp = (pf + apf_al) / np.linalg.norm(pf + apf_al)
        pm = (pf - apf_al) / np.linalg.norm(pf - apf_al)
        return (pf, apf, pp, pm)

    pf_apf_s6 = {
        6:  {(0, 3): make_ph_pair(pf6_03_s6, apf6_03_s6), (3, 3): make_ph_pair(pf6_33_s6, apf6_33_s6)},
        8:  {(0, 4): make_ph_pair(pf8_04, apf8_04),       (4, 4): make_ph_pair(pf8_44, apf8_44)},
        10: {(0, 5): make_ph_pair(pf10_05, apf10_05),     (5, 5): make_ph_pair(pf10_55, apf10_55)},
    }

    # Build stacked interaction tensors (16 BLG schemes + 1 exact 0LL-CFL reference) for N_e=6, 8, 10
    s6_models = [(eps, tag, nfe, mode, om) for eps in (6.6, 4.5) for (tag, nfe, mode, om) in schemes_s6]
    inf_by_eps = {6.6: info18_66, 4.5: info18_45}
    Vt_stack_s6 = {}
    for Ne in (6, 8, 10):
        Nphi = 2 * Ne
        vts = []
        for (eps, _, nfe, mode, om) in s6_models:
            inf_m = inf_by_eps[eps]
            s1_m = inf_m['s1']
            def _vfn(qx, qy, q, nf=nfe, md=mode, o=om, ep=eps, im=inf_m, s1c=s1_m):
                qa = np.array([q])
                V0 = V_tq_scheme(qa, 18.0, nf, im, md, 50.0, ep, o)[0] / q
                F11 = F_blg(s1c, s1c, np.array([qx]), np.array([qy]))[0]
                return V0 * (abs(F11)**2)
            vts.append(make_Vt_2b(Nphi, _vfn))
        vts.append(make_Vt_2b(Nphi, lambda qx, qy, q: (2.0 * np.pi / q) * np.exp(-0.5 * q**2)))  # index -1: 0LL CFL
        Vt_stack_s6[Ne] = np.array(vts, dtype=np.complex128)

    _S6_STATE.clear()
    _S6_STATE.update({'bases': bases_s6, 'Vt_stack': Vt_stack_s6})
    sec_jobs = [(Ne, kx, ky) for Ne in (6, 8, 10) for (kx, ky) in sorted(bases_s6[Ne].keys())]
    sec_out = _fork_map(_worker_s6_sector, sec_jobs, max_workers=24)
    spec_by = {(Ne, kx, ky): out_m for (Ne, kx, ky, out_m) in sec_out}

    s6_map = {}
    for m_idx, (eps, tag, nfe, mode, om) in enumerate(s6_models):
        Ec_K = inf_by_eps[eps]['Ec'] * E_CHG / KB
        out_ne = {}
        for Ne in (6, 8, 10):
            h = Ne // 2
            pf0h, apf0h, _, _ = pf_apf_s6[Ne][(0, h)]
            pfhh, apfhh, p_plus, p_minus = pf_apf_s6[Ne][(h, h)]
            ev0h, ec0h = spec_by[(Ne, 0, h)][m_idx]
            evhh, echh = spec_by[(Ne, h, h)][m_idx]
            ov0h = subspace_ov(ec0h[:, 0], pf0h, apf0h)
            ovhh = subspace_ov(echh[:, 0], pfhh, apfhh)
            old_g = min(ev0h[1] - ev0h[0], evhh[1] - evhh[0]) * Ec_K

            ov_sub_hh = [subspace_ov(echh[:, k], pfhh, apfhh) for k in range(4)]
            ov_p_hh = [float(abs(np.vdot(p_plus, echh[:, k]))**2) for k in range(4)]
            ov_m_hh = [float(abs(np.vdot(p_minus, echh[:, k]))**2) for k in range(4)]
            ip = int(np.argmax(ov_p_hh)) if max(ov_p_hh) > 0.35 else -1
            im = int(np.argmax(ov_m_hh)) if max(ov_m_hh) > 0.35 else -1
            dE_ph = (evhh[im] - evhh[ip]) * Ec_K if (ip >= 0 and im >= 0) else float('nan')

            p_idxs = [k for k in range(4) if ov_sub_hh[k] > 0.35]
            np_idxs = [k for k in range(4) if ov_sub_hh[k] <= 0.35]
            if p_idxs and np_idxs:
                gap_np_hh = (evhh[np_idxs[0]] - evhh[p_idxs[0]]) * Ec_K
                idx_np_hh = np_idxs[0]
            else:
                gap_np_hh = float('nan')
                idx_np_hh = -1

            other = sorted(
                [(spec_by[(Ne, kx, ky)][m_idx][0][0], (kx, ky), spec_by[(Ne, kx, ky)][m_idx][1][:, 0])
                 for (kx, ky) in bases_s6[Ne].keys() if (kx, ky) not in [(0, h), (h, h)]],
                key=lambda x: x[0]
            )
            E_oth, sec_oth, v_oth = other[0]
            gap_glob = (E_oth - ev0h[0]) * Ec_K
            gs_spread = abs(evhh[0] - ev0h[0]) * Ec_K

            v_cfl_oth = spec_by[(Ne, sec_oth[0], sec_oth[1])][-1][1][:, 0]
            v_cfl_hh = spec_by[(Ne, h, h)][-1][1][:, 0]
            ov_cfl_oth = float(abs(np.vdot(v_cfl_oth, v_oth))**2)
            ov_cfl_hh_np = float(abs(np.vdot(v_cfl_hh, echh[:, idx_np_hh]))**2) if idx_np_hh >= 0 else float('nan')

            out_ne[Ne] = {
                'ov0h': ov0h, 'ovhh': ovhh, 'old_g': old_g, 'dE_ph': dE_ph,
                'gap_np_hh': gap_np_hh, 'gap_glob': gap_glob, 'sec_oth': sec_oth,
                'gs_spread': gs_spread, 'ov_cfl_oth': ov_cfl_oth, 'ov_cfl_hh_np': ov_cfl_hh_np,
            }
        s6_map[(eps, mode, om)] = out_ne

    print("\n  [6B] Full-Brillouin-zone pairing stability, PH-tunneling dE_PH = E_- - E_+ in (5,5),")
    print("       true intra-sector non-paired gap dE_np(h,h), and global gap dE_glob to lowest CFL sector:")
    for eps, inf in [(6.6, info18_66), (4.5, info18_45)]:
        Ec_K = inf['Ec'] * E_CHG / KB
        print(f"\n  B=18.0T, eps_hBN={eps} (Ec={inf['Ec']*1e3:.2f}meV = {Ec_K:.1f}K):")
        for tag, nfe, mode, om in schemes_s6:
            d6 = s6_map[(eps, mode, om)][6]
            d8 = s6_map[(eps, mode, om)][8]
            d10 = s6_map[(eps, mode, om)][10]
            if nfe == 0:
                c10, _, _ = eval_untrunc(16, 8, trip8_04, 18.0, 0.0, 50.0, eps, 'tda_bse')
                c1, c3, net = c10, 0.0, c10
            else:
                _, c1, c3 = eval_untrunc(16, 8, trip8_04, 18.0, 0.0, 50.0, eps, mode, +1, -1, om)
                net = c1 + c3
            win = 'Pf ' if net < 0 else 'aPf'
            print(f"    {tag} | N8:ov=({d8['ov0h']:.3f},{d8['ovhh']:.3f}) dEnp={d8['gap_np_hh']:+5.2f}K dEgl={d8['gap_glob']:+5.2f}K{d8['sec_oth']}(CFL={d8['ov_cfl_oth']:.3f})"
                  f" | N10:ov=({d10['ov0h']:.3f},{d10['ovhh']:.3f}) dE_PH={d10['dE_ph']:+5.2f}K dEnp={d10['gap_np_hh']:+5.2f}K(CFL={d10['ov_cfl_hh_np']:.3f}) dEgl={d10['gap_glob']:+5.2f}K{d10['sec_oth']}(CFL={d10['ov_cfl_oth']:.3f})"
                  f" | N6:dEnp={d6['gap_np_hh']:+5.2f}K | N8:NET={net:+.5f}({win})")
            if mode == 'none':
                assert d8['ov0h'] > 0.96 and d10['ov0h'] > 0.94 and net < 0
                assert d10['gap_glob'] > 2.0 and d10['gap_np_hh'] > 9.0
            elif mode == 'hf_rpa':
                assert net < 0
            elif mode in ('bse_rpa', 'sc_bse0'):
                assert net > 0 and d8['ovhh'] < 0.10 and d10['ovhh'] < 0.01  # Static w=0 BSE overscreening
                assert d10['gap_np_hh'] < 0.0 and d10['gap_glob'] < -1.0     # CFL invades below paired states
                assert d10['ov_cfl_hh_np'] > 0.93 and d10['ov_cfl_oth'] > 0.95
            elif mode == 'dyn_bse' and om == 0.20:
                assert net > 0 and d8['ov0h'] > 0.80 and d10['ov0h'] > 0.90 and d10['ovhh'] > 0.93
                assert d10['gap_glob'] > 0.0
            elif mode == 'tda_bse':
                assert net > 0 and d8['ovhh'] > 0.85
        # Verify exact Round-2 diagnosis of the Round-1 "1.57 K vs 0.04 K" entry at N_e=10, eps=6.6:
        if eps == 6.6:
            d10_0 = s6_map[(6.6, 'none', 0.0)][10]
            d10_tda = s6_map[(6.6, 'tda_bse', 0.0)][10]
            d10_d15 = s6_map[(6.6, 'dyn_bse', 0.15)][10]
            assert abs(d10_0['old_g'] - 1.57) < 0.02 and abs(d10_0['dE_ph'] - 1.57) < 0.02
            assert abs(d10_tda['old_g'] - 0.04) < 0.02 and abs(d10_tda['dE_ph'] - (+0.04)) < 0.02
            assert abs(d10_d15['old_g'] - 0.04) < 0.02 and abs(d10_d15['dE_ph'] - (-0.04)) < 0.02  # Exact zero crossing!
            assert d10_tda['gap_np_hh'] > 2.0 and d10_tda['ov_cfl_hh_np'] > 0.98 and d10_tda['ov_cfl_oth'] > 0.98
            assert d10_d15['gap_glob'] < 0.0  # CFL (0,2) overtakes paired (0,5) at Dyn-BSE w=0.15Ec!
        if eps == 4.5:
            assert s6_map[(4.5, 'tda_bse', 0.0)][10]['gap_glob'] < 0.0  # CFL (0,2) overtakes paired (0,5) in TDA-BSE at eps=4.5!
        # Print explicit non-convergence diagnostic (withdrawing any odd/even gap-ratio claim)
        r_np_6 = s6_map[(eps, 'none', 0.0)][6]['gap_np_hh'] / s6_map[(eps, 'dyn_bse', 0.15)][6]['gap_np_hh']
        r_np_8 = s6_map[(eps, 'none', 0.0)][8]['gap_np_hh'] / s6_map[(eps, 'dyn_bse', 0.15)][8]['gap_np_hh']
        r_np_10 = s6_map[(eps, 'none', 0.0)][10]['gap_np_hh'] / s6_map[(eps, 'dyn_bse', 0.15)][10]['gap_np_hh']
        print(f"    -> Non-convergence check [odd/even intra-sector dE_np(h,h) ratio, Dyn-BSE(0.15)]: "
              f"N6={r_np_6:.1f}x, N8={r_np_8:.1f}x, N10={r_np_10:.1f}x (NOT size-converged; gap-ratio claim withdrawn)")
    print(f"  (Section 6 complete in {time.time()-t6:.1f}s)")

    # =========================================================================
    # SECTION 7: (B, d_gate, u, eps_eff) PHASE SWEEPS (TDA-BSE & Dyn-BSE)
    # =========================================================================
    print("\n" + "=" * 84)
    print("SECTION 7: PHASE SWEEPS ACROSS B, d_gate, u, AND eps_eff (TDA-BSE & Dyn-BSE)")
    print("=" * 84)
    print("  [B sweep, eps_hBN=6.6, d_gate=50nm, u=0, Ne=8 (0,4)]:")
    for B in [6.0, 10.0, 11.2, 14.0, 18.0, 24.0, 30.0]:
        c10, c11, c3 = eval_untrunc(16, 8, trip8_04, B, 0.0, 50.0, 6.6, 'tda_bse')
        _, d11, d3 = eval_untrunc(16, 8, trip8_04, B, 0.0, 50.0, 6.6, 'dyn_bse', +1, -1, 0.15)
        print(f"    B={B:4.1f}T: Odd={c10:+.5f}(Pf) | Even TDA-BSE={c11+c3:+.5f}(aPf) | Even Dyn-BSE(0.15Ec)={d11+d3:+.5f}(aPf)")
        assert c10 < 0 and (c11 + c3) > 0 and (d11 + d3) > 0

    print("  [d_gate sweep, B=18T, eps_hBN=6.6, u=0, Ne=8 (0,4)]:")
    for dg in [3.0, 5.0, 12.0, 50.0, 100.0]:
        c10, c11, c3 = eval_untrunc(16, 8, trip8_04, 18.0, 0.0, dg, 6.6, 'tda_bse')
        _, d11, d3 = eval_untrunc(16, 8, trip8_04, 18.0, 0.0, dg, 6.6, 'dyn_bse', +1, -1, 0.15)
        print(f"    d_gate={dg:5.1f}nm: Odd={c10:+.5f}(Pf) | Even TDA-BSE={c11+c3:+.5f}(aPf) | Even Dyn-BSE(0.15Ec)={d11+d3:+.5f}(aPf)")
        assert c10 < 0 and (c11 + c3) > 0 and (d11 + d3) > 0

    print("  [u sweep, B=18T, eps_hBN=6.6, d_gate=50nm, valley_a=+1, valley_b=-1, Ne=8 (0,4)]:")
    u_nets = {}
    for u_meV in [-25.0, -15.0, 0.0, +15.0, +25.0]:
        _, c11, c3 = eval_untrunc(16, 8, trip8_04, 18.0, u_meV * 1e-3, 50.0, 6.6, 'tda_bse', +1, -1)
        _, d11, d3 = eval_untrunc(16, 8, trip8_04, 18.0, u_meV * 1e-3, 50.0, 6.6, 'dyn_bse', +1, -1, 0.15)
        u_nets[u_meV] = c11 + c3
        print(f"    u={u_meV:+5.1f}meV: TDA-BSE={c11+c3:+.5f}(aPf) | Dyn-BSE(0.15Ec)={d11+d3:+.5f}(aPf)")
        assert (c11 + c3) > 0 and (d11 + d3) > 0
    assert u_nets[-15.0] > u_nets[+25.0] * 2.0

    print("  [Dielectric screening sweep eps_eff=4.5..30, B=18T, Ne=6 (3,3) — Scheme-dependent crossover]:")
    eps_vals = [4.5, 6.6, 10.0, 14.0, 18.0, 22.0, 26.0, 30.0]
    tda_nets, dyn_nets = [], []
    for eps in eps_vals:
        c10, c11, c3 = eval_untrunc(12, 6, trip6_33, 18.0, 0.0, 50.0, eps, 'tda_bse')
        _, d11, d3 = eval_untrunc(12, 6, trip6_33, 18.0, 0.0, 50.0, eps, 'dyn_bse', +1, -1, 0.15)
        tda_nets.append(c11 + c3)
        dyn_nets.append(d11 + d3)
        print(f"    eps_eff={eps:4.1f}: Odd={c10:+.5f}(Pf) | TDA-BSE={c11+c3:+.5f}({'Pf ' if c11+c3<0 else 'aPf'}) | Dyn-BSE(0.15Ec)={d11+d3:+.5f}({'Pf ' if d11+d3<0 else 'aPf'})")
    for lbl_c, arr in [("TDA-BSE", tda_nets), ("Dyn-BSE(0.15Ec)", dyn_nets)]:
        flips = [i for i in range(len(eps_vals) - 1) if arr[i] > 0 and arr[i + 1] < 0]
        if flips:
            i_f = flips[0]
            ec_val = eps_vals[i_f] + (eps_vals[i_f + 1] - eps_vals[i_f]) * arr[i_f] / (arr[i_f] - arr[i_f + 1])
            print(f"    -> Predicted aPf -> Pf crossover ({lbl_c}) at B=18T: eps_eff^c = {ec_val:.2f}")

    # =========================================================================
    # SECTION 8: TWO-FLAVOR, FOUR-ORBITAL ED ON N_e = 6, N_phi = 12
    #   8A: Exact audit of previous N_exc<=1 submission (Reviewer Points 1 & 2)
    #   8B: Full exact N_exc <= 2 (dim = 77,369 per sector), Madelung & Unmodified
    # =========================================================================
    print("\n" + "=" * 84)
    print("SECTION 8: TWO-FLAVOR, FOUR-ORBITAL ED ON N_e = 6, N_phi = 12 (8A: AUDIT; 8B: FULL N_exc<=2)")
    print("=" * 84)
    t8 = time.time()
    target_secs = [(3, 3), (0, 3), (2, 3)]
    orbs6_a, mp6_a = build_orbits_selective(12, 6, 6, 2, target_n2_sectors=set(target_secs))
    orbs6_b, mp6_b = build_orbits_selective(12, 6, 0, 2, target_n2_sectors=None)
    Ra6 = build_rho_ab_superfast(12, 6, orbs6_a, mp6_a, 2, skip_n2_diag_nonzero_q=True)
    Rb6 = build_rho_ab_superfast(12, 6, orbs6_b, mp6_b, 2, skip_n2_diag_nonzero_q=False)

    orbs6_03_1o, _, _, pf6_03_1o, apf6_03_1o, _ = build_pf_apf_2d(12, 6, 3, 0, n_grid=12)
    orbs6_33_1o, _, Hmr6_33, pf6_33_1o, apf6_33_1o, _ = build_pf_apf_2d(12, 6, 3, 3, n_grid=12)
    pf6_03 = align_vec_to_2orb_orbits(pf6_03_1o, orbs6_03_1o, mp6_a[(0, 0, 3)], 12)
    apf6_03 = align_vec_to_2orb_orbits(apf6_03_1o, orbs6_03_1o, mp6_a[(0, 0, 3)], 12)
    pf6_33 = align_vec_to_2orb_orbits(pf6_33_1o, orbs6_33_1o, mp6_a[(0, 3, 3)], 12)
    apf6_33 = align_vec_to_2orb_orbits(apf6_33_1o, orbs6_33_1o, mp6_a[(0, 3, 3)], 12)
    C4_33 = build_C4_on_33(orbs6_a[(0, 3, 3)])
    c4_pf = np.vdot(pf6_33, C4_33 @ pf6_33)
    c4_apf = np.vdot(apf6_33, C4_33 @ apf6_33)
    assert abs(c4_pf - np.exp(1j * np.pi / 4)) < 1e-12 and abs(c4_apf - np.exp(1j * np.pi / 4)) < 1e-12
    print(f"  Setup N_e=6 Ra({len(Ra6)})+Rb({len(Rb6)}) in {time.time()-t8:.1f}s | Exact C4 on (3,3): Pf={c4_pf.real:+.4f}{c4_pf.imag:+.4f}i, aPf={c4_apf.real:+.4f}{c4_apf.imag:+.4f}i")

    t8p = time.time()
    p6_66 = prepare_torus_interaction_2orb(12, 6, 18.0, 6.6, orbs6_a, mp6_a, orbs6_b, mp6_b, 2, 2, q_cut=8)
    p6_45 = prepare_torus_interaction_2orb(12, 6, 18.0, 4.5, orbs6_a, mp6_a, orbs6_b, mp6_b, 2, 2, q_cut=8)
    p6_66['spec_gs'] = solve_isolated_spectator(orbs6_b, p6_66['Hb'], 2)
    p6_45['spec_gs'] = solve_isolated_spectator(orbs6_b, p6_45['Hb'], 2)
    print(f"  Prepared Ha+Hb+M_ab for eps=6.6 & 4.5 in {time.time()-t8p:.1f}s")
    for eps, p6 in [(6.6, p6_66), (4.5, p6_45)]:
        e2, _, _, w2 = p6['spec_gs'][2]
        print(f"    eps={eps}: E_mad={p6['E_mad']:+.4f}, Isolated spectator GS (nb<=2): E={e2:+.6f}, w={[round(x,4) for x in w2]}")

    # --- SECTION 8A: EXACT REPRODUCTION & AUDIT OF PREVIOUS N_exc <= 1 SUBMISSION ---
    print("\n  --- SECTION 8A: AUDIT OF PREVIOUS N_exc <= 1 SUBMISSION (REVIEWER POINTS 1 & 2) ---")
    for eps, p6 in [(6.6, p6_66), (4.5, p6_45)]:
        # Exact Hamiltonian of previous verify.py: shift Q0 energy zero by -E_const_0 and Q1a by (E_self_inf - E_self_tor)
        Ha_prev = shift_Ha_diagonal(p6['Ha_nomad'], p6['E_self_inf'] - p6['E_self_tor'], -p6['E_const_0'])
        for inc_1a1b, tag_a in [(False, "PREVIOUS (no Q1a<->Q1b)"), (True, "RESTORED Q1a<->Q1b (N_exc<=1)")]:
            all_st = []
            for (Kx, Ky, k_req) in [(0, 3, 2), (3, 3, 4), (2, 3, 2)]:
                ev, ec, si, dim, herr = solve_batched_2flavor(
                    12, 6, Kx, Ky, orbs6_a, orbs6_b, Ha_prev, p6['Hb'], Ra6, Rb6, p6['M_ab'],
                    1, 1, 1, k_eigs=k_req, tol=1e-7, include_1a1b=inc_1a1b
                )
                pf = pf6_33 if Kx == 3 else (pf6_03 if Kx == 0 else None)
                apf = apf6_33 if Kx == 3 else (apf6_03 if Kx == 0 else None)
                c4 = C4_33 if Kx == 3 else None
                res = analyze_2flavor_states(ev, ec, si, orbs6_a, orbs6_b, Kx, Ky, 1, 1, p6['spec_gs'], pf, apf, c4)
                for r in res:
                    all_st.append((r['E'], Kx, r))
                    if Kx == 2:
                        all_st.append((r['E'], 4, r))  # Exact C2-degenerate Kx=4 partner!
            all_st.sort(key=lambda x: x[0])
            print(f"\n    [eps={eps} | {tag_a}] Lowest states in Ky=3 (all Kx in {{0,2,3,4}}):")
            for idx_s, (E_s, Kx_s, r) in enumerate(all_st[:7]):
                c4s = f"C4={r['c4'].real:+.2f}{r['c4'].imag:+.2f}i" if r['c4'] is not None else "C4=    n/a   "
                if r['ov'] is not None:
                    ovs = f"FULL=({r['ov']['bare'][0]:.4f},{r['ov']['bare'][1]:.4f}) COND=({r['ov']['cond'][0]:.4f},{r['ov']['cond'][1]:.4f})"
                else:
                    ovs = "FULL=(0.0000,0.0000) COND=(0.0000,0.0000)"
                print(f"      st[{idx_s}]: Kx={Kx_s} E={E_s:+.6f} | w0={r['wn'][0]:.4f} w1a={r['w_sec'][(1,0)]:.3f} w1b={r['w_sec'][(0,1)]:.3f} | {c4s} | {ovs}")
            # Assert exact reproduction of Reviewer Point 1 & 2 numbers on PREVIOUS (no Q1a<->Q1b)!
            if not inc_1a1b and eps == 6.6:
                assert abs(all_st[0][0] - (-0.619749)) < 1e-5
                assert abs(all_st[0][2]['ov']['bare'][0] - 0.6134) < 5e-4 and abs(all_st[0][2]['ov']['bare'][1] - 0.6341) < 5e-4
                assert all_st[1][1] == 3 and all_st[1][2]['c4'].real < -0.70  # C4 = -e^{i pi/4} below aPf
                assert all_st[2][1] in (2, 4) and all_st[3][1] in (2, 4)     # (Kx=2,4) doublet below aPf
                assert abs(all_st[4][2]['ov']['bare'][1] - 0.6976) < 5e-4 and abs(all_st[4][2]['ov']['cond'][1] - 0.9277) < 5e-4
                assert abs(all_st[5][2]['ov']['bare'][0] - 0.7582) < 5e-4 and abs(all_st[5][2]['ov']['cond'][0] - 0.9740) < 5e-4
            if not inc_1a1b and eps == 4.5:
                assert abs(all_st[0][0] - (-0.527460)) < 1e-5
                assert abs(all_st[4][2]['ov']['bare'][1] - 0.5354) < 5e-4 and abs(all_st[4][2]['ov']['cond'][1] - 0.7479) < 5e-4
                assert abs(all_st[6][2]['ov']['bare'][0] - 0.7205) < 5e-4 and abs(all_st[6][2]['ov']['cond'][0] - 0.9629) < 5e-4
            if inc_1a1b:
                # Restoring Q1a<->Q1b lifts (Kx=2,4) ABOVE (3,3) aPf!
                e_aPf_33 = [x[0] for x in all_st if x[1] == 3 and x[2]['ov']['bare'][1] > 0.60][0]
                e_kx2 = [x[0] for x in all_st if x[1] == 2][0]
                assert e_aPf_33 < e_kx2

    # --- SECTION 8B: FULL EXACT N_exc <= 2 (dim = 77,369) ON N_e = 6, N_phi = 12 ---
    print("\n  --- SECTION 8B: FULL EXACT N_exc <= 2 ON N_e=6, N_phi=12 (dim = 77,369 per sector) ---")
    _S8B_STATE.clear()
    _S8B_STATE.update({
        'orbs_a': orbs6_a, 'orbs_b': orbs6_b, 'Ra': Ra6, 'Rb': Rb6,
        'eps': {6.6: p6_66, 4.5: p6_45},
        'pf': {(3, 3): pf6_33, (0, 3): pf6_03},
        'apf': {(3, 3): apf6_33, (0, 3): apf6_03},
        'c4': C4_33,
    })

    # Run all 10 dim=77,369 diagonalizations in parallel via fork Pool:
    # Madelung-corrected: (3,3), (0,3), (2,3) for eps=6.6 & 4.5
    # Pure unmodified torus (E_mad=0): (3,3), (0,3) for eps=6.6 & 4.5
    t8b = time.time()
    s8b_jobs = [
        (6.6, True,  3, 3, 3), (6.6, True,  0, 3, 2), (6.6, True,  2, 3, 2),
        (4.5, True,  3, 3, 3), (4.5, True,  0, 3, 2), (4.5, True,  2, 3, 2),
        (6.6, False, 3, 3, 3), (6.6, False, 0, 3, 2),
        (4.5, False, 3, 3, 3), (4.5, False, 0, 3, 2),
    ]
    s8b_out = _fork_map(_worker_s8b, s8b_jobs, max_workers=10)
    s8b_map = {(eps, mad, Kx, Ky): (dim, herr, res) for (eps, mad, Kx, Ky, dim, herr, res) in s8b_out}
    print(f"  All 10 dim=77,369 exact N_exc<=2 diagonalizations completed in {time.time()-t8b:.1f}s!")

    for use_mad, m_lbl in [(True, "MADELUNG-CORRECTED"), (False, "PURE UNMODIFIED TORUS (E_mad=0)")]:
        for eps, p6 in [(6.6, p6_66), (4.5, p6_45)]:
            Ha = p6['Ha_mad'] if use_mad else p6['Ha_nomad']
            print(f"\n  [{m_lbl} | B=18T, eps_hBN={eps}]:")
            # N_FE=0 (N_exc<=2) in (3,3) and (0,3)
            for (Kx, Ky) in [(3, 3), (0, 3)]:
                ev0, ec0, si0, d0, h0 = solve_batched_2flavor(12, 6, Kx, Ky, orbs6_a, orbs6_b, Ha, p6['Hb'], Ra6, Rb6, p6['M_ab'], 2, 0, 2, k_eigs=2)
                pf = pf6_33 if Kx == 3 else pf6_03
                apf = apf6_33 if Kx == 3 else apf6_03
                c4 = C4_33 if Kx == 3 else None
                r0 = analyze_2flavor_states(ev0, ec0, si0, orbs6_a, orbs6_b, Kx, Ky, 0, 2, p6['spec_gs'], pf, apf, c4)
                s0 = r0[0]
                print(f"    N_FE=0 ({Kx},{Ky}) N_exc<=2 (dim={d0:3d}): st[0] E={s0['E']:+.6f} w0={s0['wn'][0]:.3f} w2={s0['wn'][2]:.3f} | "
                      f"BARE=({s0['ov']['bare'][0]:.4f},{s0['ov']['bare'][1]:.4f}) COND=({s0['ov']['cond'][0]:.4f},{s0['ov']['cond'][1]:.4f}) -> PFAFFIAN")
                assert s0['ov']['bare'][0] > s0['ov']['bare'][1]

            # N_FE=1 (exact N_exc<=1, dim=1994) for direct N_exc=1 -> 2 progression in (3,3)
            ev1, ec1, si1, d1, h1 = solve_batched_2flavor(12, 6, 3, 3, orbs6_a, orbs6_b, Ha, p6['Hb'], Ra6, Rb6, p6['M_ab'], 1, 1, 1, k_eigs=3, tol=1e-7)
            r1_33 = analyze_2flavor_states(ev1, ec1, si1, orbs6_a, orbs6_b, 3, 3, 1, 1, p6['spec_gs'], pf6_33, apf6_33, C4_33)
            print(f"    N_FE=1 (3,3) EXACT N_exc<=1 (dim={d1}, Herm={h1:.1e}):")
            for k, r in enumerate(r1_33):
                c4s = f" C4={r['c4'].real:+.2f}{r['c4'].imag:+.2f}i"
                print(f"      st[{k}]: E={r['E']:+.6f}{c4s} | w0={r['wn'][0]:.3f} w1={r['wn'][1]:.3f} | BARE({r['ov']['bare'][0]:.4f},{r['ov']['bare'][1]:.4f}) COND({r['ov']['cond'][0]:.4f},{r['ov']['cond'][1]:.4f})")

            # N_FE=1 (FULL N_exc<=2) in (3,3), (0,3), and (2,3)
            secs_show = [(3, 3), (0, 3), (2, 3)] if use_mad else [(3, 3), (0, 3)]
            for (Kx, Ky) in secs_show:
                dim, herr, res = s8b_map[(eps, use_mad, Kx, Ky)]
                print(f"    N_FE=1 ({Kx},{Ky}) FULL N_exc<=2 (dim={dim}, Herm={herr:.1e}):")
                for k, r in enumerate(res):
                    c4s = f" C4={r['c4'].real:+.2f}{r['c4'].imag:+.2f}i" if r['c4'] is not None else ""
                    ws = f"w0={r['wn'][0]:.3f} w1={r['wn'][1]:.3f} w2={r['wn'][2]:.3f}"
                    if r['ov'] is not None:
                        print(f"      st[{k}]: E={r['E']:+.6f}{c4s} | {ws} | BARE({r['ov']['bare'][0]:.4f},{r['ov']['bare'][1]:.4f}) "
                              f"DRESSED({r['ov']['dressed'][0]:.4f},{r['ov']['dressed'][1]:.4f}) RDM({r['ov']['rdm'][0]:.4f},{r['ov']['rdm'][1]:.4f}) "
                              f"COND({r['ov']['cond'][0]:.4f},{r['ov']['cond'][1]:.4f})")
                    else:
                        print(f"      st[{k}]: E={r['E']:+.6f} | {ws}")
            # Critical assertions at FULL N_exc<=2:
            # 1) In (3,3), st[0] is the C4=+e^{i pi/4} anti-Pfaffian (BELOW C4=-e^{i pi/4} AND BELOW Pfaffian!)
            r33 = s8b_map[(eps, use_mad, 3, 3)][2]
            assert r33[0]['c4'].real > +0.70 and r33[0]['ov']['bare'][1] > 0.60 and r33[0]['ov']['bare'][1] > r33[0]['ov']['bare'][0]
            assert r33[0]['ov']['rdm'][1] > r33[0]['ov']['rdm'][0]
            c4_minus_E = [r['E'] for r in r33 if r['c4'].real < -0.70][0]
            pf_33_E = [r['E'] for r in r33[1:] if r['c4'].real > +0.70][0]
            assert r33[0]['E'] < c4_minus_E and r33[0]['E'] < pf_33_E
            # 2) In (0,3), GS is anti-Pfaffian across all 4 overlap metrics
            r03 = s8b_map[(eps, use_mad, 0, 3)][2]
            assert r03[0]['ov']['bare'][1] > r03[0]['ov']['bare'][0] and r03[0]['ov']['rdm'][1] > r03[0]['ov']['rdm'][0]
            # 3) When (2,3) evaluated, (3,3) aPf is strictly below (2,3) GS!
            if use_mad:
                r23 = s8b_map[(eps, use_mad, 2, 3)][2]
                assert r33[0]['E'] < r23[0]['E']

    print("\n" + "=" * 84)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total wall-clock runtime: {time.time() - T_START:.1f}s")
    print("=" * 84)


if __name__ == "__main__":
    main()
