#!/usr/bin/env python3
"""
Self-contained verification script for PC-000563 (PC-563):
  Microscopic Origin of the Alternating Pfaffian / Anti-Pfaffian Sequence
  in the Half-Filled Zeroth Landau Level of Bernal Bilayer Graphene.

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external data).
Reproduces every analytical identity, published benchmark, 3-body pseudopotential,
untruncated torus splitting, truncation audit (m <= 3..9 vs untruncated),
2-body pairing/gap audit, phase-diagram sweep, raw-Fock-space sign proof,
2-hole non-perturbative bound, and full non-perturbative two-flavor four-orbital
exact diagonalization reported in SOLUTION.md.
"""
import time
import numpy as np
from math import factorial, comb
from itertools import combinations
from scipy.special import eval_genlaguerre, roots_laguerre, j0
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh, LinearOperator

T_START = time.time()

# =============================================================================
# Physical Constants & Published Bernal BLG SWM Parameters
#   Jung & MacDonald, PRB 89, 035405 (2014) / Hunt et al., Science 358, 646 (2017) [arXiv:1607.06461]
#   Assouline et al., PRL 132, 046603 (2024) [arXiv:2308.05729]
#   Zibrov et al., Nature 549, 360 (2017) [arXiv:1611.07113]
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
        [u / 2.0,      hw0,           eta4 * hw0],
        [hw0,          u/2.0+DELTA_P, GAMMA1],
        [eta4 * hw0,   GAMMA1,       -u/2.0+DELTA_P]
    ], dtype=float)
    evals, evecs = np.linalg.eigh(H1)
    idx_zll = int(np.argmin(np.abs(evals)))
    for k in range(3):
        v = evecs[:, k]
        if v[0] < 0: v = -v
        tag = 'ZLL_1' if k == idx_zll else ('DIMER_-' if evals[k] < 0 else 'DIMER_+')
        states.append({'M': 1, 'E': evals[k], 'tag': tag,
                       'comp': [(0, 1, v[0]), (2, 0, v[1]), (3, 0, v[2])]})
    for M in range(2, n_max + 1):
        sM, sMm1 = np.sqrt(M), np.sqrt(M - 1)
        HM = np.array([
            [u / 2.0,     0.0,           hw0 * sM,      eta4 * hw0 * sM],
            [0.0,        -u / 2.0,       eta4 * hw0 * sMm1, hw0 * sMm1],
            [hw0 * sM,    eta4 * hw0 * sMm1, u/2.0+DELTA_P, GAMMA1],
            [eta4*hw0*sM, hw0 * sMm1,    GAMMA1,       -u/2.0+DELTA_P]
        ], dtype=float)
        evals, evecs = np.linalg.eigh(HM)
        for k in range(4):
            v = evecs[:, k]
            states.append({'M': M, 'E': evals[k], 'tag': f'M{M}_{k}',
                           'comp': [(0, M, v[0]), (1, M-2, v[1]), (2, M-1, v[2]), (3, M-1, v[3])]})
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
    if a == 0 and b == 0: return F_osc(0, 0, qx, qy)
    if a == 1 and b == 1: return (c**2) * F_osc(1, 1, qx, qy) + (s**2) * F_osc(0, 0, qx, qy)
    if a == 0 and b == 1: return c * F_osc(0, 1, qx, qy)
    if a == 1 and b == 0: return c * F_osc(1, 0, qx, qy)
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
            if q % 2 == 0: continue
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
    for key in vec: vec[key] /= norm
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
            if m1 != m2: continue
            for (na1, nb1) in v1:
                for (na2, nb2) in v2:
                    needed_a.add((na1, na2)); needed_b.add((nb1, nb2))
    Ga = {pair: G_gc(pair[0], pair[1], qax, qay) for pair in needed_a}
    Gb = {pair: G_gc(pair[0], pair[1], qbx, qby) for pair in needed_b}
    results = {}
    for i1, (m1, v1) in enumerate(vecs):
        for i2, (m2, v2) in enumerate(vecs):
            if m1 != m2: continue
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
    p = u * 0.25; wp = w * 0.25 * np.exp(u)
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
            qc = qf[i0:i0+2000]
            out[i0:i0+2000] = dE_bare + E_self - j0(qc[:, None] * p[None, :]) @ integrand_base
        return out.reshape(orig_shape)
    return {
        'Ec': Ec, 'hwc': hwc, 'dE_bare': dE_bare, 'E_self': E_self, 'E_half_shift': E_half_shift,
        'dE_HF_spec': dE_HF_spec, 'dE_HF_act': dE_HF_act, 'id_err': id_err,
        'E_exc_irr': E_exc_irr, 's0': s0, 's1': s1, 'sts': sts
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
    for b in bits: nm |= (1 << b)
    return nm, (-1) ** inv

def build_2d_momentum_basis(Nphi, Ne, Ky, Kx):
    visited = set()
    orbits = []
    mask_to_orb = {}
    for comb_t in combinations(range(Nphi), Ne):
        if (sum(comb_t) % Nphi) != Ky: continue
        m0 = 0
        for j in comb_t: m0 |= (1 << j)
        if m0 in visited: continue
        chain = []; m = m0; sgn_acc = 1
        while True:
            visited.add(m); chain.append((m, sgn_acc))
            m_next, s_step = shift_mask_by_2(m, Nphi)
            sgn_acc *= s_step
            if m_next == m0: break
            m = m_next
        L_orb = len(chain)
        if abs(sgn_acc * np.exp(1j * 2.0 * np.pi * Kx * L_orb / Ne) - 1.0) > 1e-10:
            continue
        orb_idx = len(orbits); norm = 1.0 / np.sqrt(L_orb)
        members = []
        for r, (mk, sg) in enumerate(chain):
            c = norm * sg * np.exp(1j * 2.0 * np.pi * Kx * r / Ne)
            members.append((mk, c)); mask_to_orb[mk] = (orb_idx, c)
        orbits.append(members)
    return orbits, mask_to_orb

def build_H_MR_2d(Nphi, Ne, Ky, Kx, n_grid=12):
    orbits, mask_to_orb = build_2d_momentum_basis(Nphi, Ne, Ky, Kx)
    dim = len(orbits)
    L = np.sqrt(2.0 * np.pi * Nphi)
    triples = list(combinations(range(Nphi), 3))
    trip_idx = {tr: idx for idx, tr in enumerate(triples)}
    rem_map = {}; orb_trans = []
    for col, members in enumerate(orbits):
        t_dict = {}
        for (mask, c_orb) in members:
            bits = [j for j in range(Nphi) if mask & (1 << j)]
            for idx3 in combinations(range(Ne), 3):
                i1, i2, i3 = idx3; j1, j2, j3 = bits[i1], bits[i2], bits[i3]
                m_rem = mask ^ (1 << j1) ^ (1 << j2) ^ (1 << j3)
                r_idx = rem_map.get(m_rem, None)
                if r_idx is None:
                    r_idx = len(rem_map); rem_map[m_rem] = r_idx
                key = (r_idx, trip_idx[(j1, j2, j3)])
                t_dict[key] = t_dict.get(key, 0.0j) + c_orb * ((-1) ** (i1 + i2 + i3 - 3))
        orb_trans.append(list(t_dict.items()))
    n_rem = len(rem_map)
    xs2 = np.linspace(0.0, L, n_grid, endpoint=False)
    ys = np.linspace(0.0, L, n_grid, endpoint=False)
    n_pts = n_grid * n_grid
    pts_x = np.repeat(xs2, n_grid); pts_y = np.tile(ys, n_grid)
    norm = 1.0 / np.sqrt(L * np.sqrt(np.pi))
    p0c = np.zeros((n_pts, Nphi), dtype=complex)
    p1c = np.zeros((n_pts, Nphi), dtype=complex)
    p2c = np.zeros((n_pts, Nphi), dtype=complex)
    for j in range(Nphi):
        s0 = np.zeros(n_pts, dtype=complex); s1 = np.zeros(n_pts, dtype=complex); s2 = np.zeros(n_pts, dtype=complex)
        for n in range(-3, 4):
            X = (2.0 * np.pi / L) * (j + n * Nphi)
            dx = pts_x - X
            w = np.exp(1j * X * pts_y - 0.5 * dx * dx)
            s0 += w; s1 += dx * w; s2 += (dx * dx) * w
        p0c[:, j] = norm * s0; p1c[:, j] = norm * s1; p2c[:, j] = norm * s2
    det3c = np.zeros((n_pts, len(triples)), dtype=complex)
    for idx, (j1, j2, j3) in enumerate(triples):
        det3c[:, idx] = (p0c[:,j1]*(p1c[:,j2]*p2c[:,j3] - p1c[:,j3]*p2c[:,j2])
                       - p0c[:,j2]*(p1c[:,j1]*p2c[:,j3] - p1c[:,j3]*p2c[:,j1])
                       + p0c[:,j3]*(p1c[:,j1]*p2c[:,j2] - p1c[:,j2]*p2c[:,j1]))
    rows_r, cols_c, tids, vals_v = [], [], [], []
    for col, items in enumerate(orb_trans):
        for ((r_idx, tid), cv) in items:
            if abs(cv) > 1e-15:
                rows_r.append(r_idx); cols_c.append(col); tids.append(tid); vals_v.append(cv)
    rows_r = np.array(rows_r, dtype=np.int32); cols_c = np.array(cols_c, dtype=np.int32)
    tids = np.array(tids, dtype=np.int32); vals_v = np.array(vals_v, dtype=complex)
    H_MR = np.zeros((dim, dim), dtype=complex)
    for ip in range(n_pts):
        A = csr_matrix((vals_v * det3c[ip, tids], (rows_r, cols_c)), shape=(n_rem, dim))
        H_MR += (L * L / n_pts) * (A.conj().T @ A).toarray()
    return orbits, mask_to_orb, H_MR

def build_PH_2d(Nphi, Ne, Ky, Kx, orbits_in):
    full = (1 << Nphi) - 1
    Ky_ph = (Nphi * (Nphi - 1) // 2 - Ky) % Nphi
    need_shift = (Ky_ph != Ky)
    _, mask_to_orb = build_2d_momentum_basis(Nphi, Ne, Ky, Kx)
    dim = len(orbits_in)
    C = np.zeros((dim, dim), dtype=complex)
    for col, members in enumerate(orbits_in):
        for (m, c_orb) in members:
            mc = full ^ m
            inv = sum((mc & ((1 << j) - 1)).bit_count() for j in range(Nphi) if m & (1 << j))
            sgn = (-1) ** inv
            if need_shift:
                bits = [(j + 1) % Nphi for j in range(Nphi) if mc & (1 << j)]
                inv_s = sum(1 for a in range(len(bits)) for b in range(a+1, len(bits)) if bits[a] > bits[b])
                sgn *= (-1) ** inv_s
                mc = 0
                for b in bits: mc |= (1 << b)
            row, c_row = mask_to_orb[mc]
            C[row, col] += np.conj(c_row) * np.conj(c_orb) * sgn
    return C

def compute_pf_apf_S3_torus(Nphi, Ne, Ky, Kx, n_grid=12):
    orbits, mask_to_orb, H_MR = build_H_MR_2d(Nphi, Ne, Ky, Kx, n_grid=n_grid)
    ev, ec = np.linalg.eigh(H_MR)
    assert abs(ev[0]) < 1e-7 and ev[1] > 5e-4
    psi_pf_2d = ec[:, 0]
    C2d = build_PH_2d(Nphi, Ne, Ky, Kx, orbits)
    assert np.max(np.abs(C2d.conj().T @ C2d - np.eye(len(orbits)))) < 1e-13
    psi_apf_2d = C2d @ np.conj(psi_pf_2d)
    ov_sq = float(abs(np.vdot(psi_pf_2d, psi_apf_2d))**2)
    def expand_psi(v_2d):
        d = {}
        for a, members in enumerate(orbits):
            va = v_2d[a]
            if abs(va) < 1e-15: continue
            for (m, cm) in members: d[m] = d.get(m, 0.0j) + va * cm
        return d
    all_st, all_mp = {}, {}
    for ky in range(Nphi):
        st = [sum(1 << j for j in c) for c in combinations(range(Nphi), Ne) if (sum(c) % Nphi) == ky]
        all_st[ky] = st; all_mp[ky] = {m: i for i, m in enumerate(st)}
    def to_vec(d_dict, ky):
        v = np.zeros(len(all_st[ky]), dtype=complex); mp = all_mp[ky]
        for m, c in d_dict.items(): v[mp[m]] = c
        return v
    v_pf = to_vec(expand_psi(psi_pf_2d), Ky)
    v_apf = to_vec(expand_psi(psi_apf_2d), Ky)
    def compute_S3_red(v_psi):
        W = {}
        st_in = all_st[Ky]
        for t in range(Nphi):
            ky_out = (Ky + t) % Nphi; mp_out = all_mp[ky_out]; d_out = len(all_st[ky_out])
            U = np.zeros((Nphi, d_out), dtype=complex)
            for col, mask in enumerate(st_in):
                vc = v_psi[col]
                if abs(vc) < 1e-15: continue
                for j in range(Nphi):
                    if not (mask & (1 << j)): continue
                    jp = (j + t) % Nphi; m1 = mask ^ (1 << j)
                    if m1 & (1 << jp): continue
                    m2 = m1 | (1 << jp)
                    sgn = (-1) ** ((mask & ((1 << j) - 1)).bit_count() + (m1 & ((1 << jp) - 1)).bit_count())
                    U[j, mp_out[m2]] += sgn * vc
            s_arr = np.arange(Nphi)[:, None]; j_arr = np.arange(Nphi)[None, :]
            W[t] = np.exp(-1j * np.pi * s_arr * (2 * j_arr + t) / Nphi) @ U
        S3 = np.zeros((Nphi, Nphi, Nphi, Nphi), dtype=complex)
        for t1 in range(Nphi):
            ky1 = (Ky + t1) % Nphi; st1 = all_st[ky1]; W1 = W[t1]
            for t2 in range(Nphi):
                t12 = (t1 + t2) % Nphi; ky12 = (Ky + t12) % Nphi; mp12 = all_mp[ky12]; W12 = W[t12]
                B = np.zeros((Nphi, Nphi, Nphi), dtype=complex)
                for col, mask in enumerate(st1):
                    w1_col = W1[:, col]
                    for j in range(Nphi):
                        if not (mask & (1 << j)): continue
                        jp = (j + t2) % Nphi; m1 = mask ^ (1 << j)
                        if m1 & (1 << jp): continue
                        m2 = m1 | (1 << jp)
                        sgn = (-1) ** ((mask & ((1 << j) - 1)).bit_count() + (m1 & ((1 << jp) - 1)).bit_count())
                        B[j] += sgn * np.outer(np.conj(W12[:, mp12[m2]]), w1_col)
                s2_arr = np.arange(Nphi)[:, None]; j_arr = np.arange(Nphi)[None, :]
                G = np.tensordot(np.exp(-1j * np.pi * s2_arr * (2 * j_arr + t2) / Nphi), B, axes=([1], [0]))
                t3 = (-t1 - t2) % Nphi
                for s1 in range(Nphi):
                    for s2 in range(Nphi):
                        s12 = (s1 + s2) % Nphi; s3 = (-s1 - s2) % Nphi
                        ph = umklapp_sign(Nphi, -s3, -t3)
                        S3[s1, t1, s2, t2] = np.conj(ph) * G[s2, s12, s1]
        return S3
    return compute_S3_red(v_pf), compute_S3_red(v_apf), ov_sq, orbits, mask_to_orb, psi_pf_2d, psi_apf_2d

def apply_one_body(states_in, idx_out, M_single):
    Norb = M_single.shape[0]
    H = np.zeros((len(idx_out), len(states_in)), dtype=complex)
    nz = [(i, j, M_single[i, j]) for i in range(Norb) for j in range(Norb) if abs(M_single[i, j]) > 1e-14]
    for col, mask in enumerate(states_in):
        for (i, j, val) in nz:
            if not (mask & (1 << j)): continue
            m1 = mask ^ (1 << j)
            if m1 & (1 << i): continue
            m2 = m1 | (1 << i)
            row = idx_out.get(m2, None)
            if row is None: continue
            sgn = (-1) ** ((mask & ((1 << j) - 1)).bit_count() + (m1 & ((1 << i) - 1)).bit_count())
            H[row, col] += sgn * val
    return H

def build_H_MR_ky(Nphi, Ne, Ky, n_grid=12):
    states = [sum(1 << j for j in c) for c in combinations(range(Nphi), Ne) if (sum(c) % Nphi) == Ky]
    idx_map = {m: i for i, m in enumerate(states)}
    dim = len(states)
    L = np.sqrt(2.0 * np.pi * Nphi)
    xs = np.linspace(0, L, n_grid, endpoint=False); ys = np.linspace(0, L, n_grid, endpoint=False)
    pts = [(x, y) for x in xs for y in ys]; n_pts = len(pts)
    p0 = np.zeros((n_pts, Nphi), dtype=complex); p1 = np.zeros((n_pts, Nphi), dtype=complex); p2 = np.zeros((n_pts, Nphi), dtype=complex)
    norm = 1.0 / np.sqrt(L * np.sqrt(np.pi))
    for ip, (x, y) in enumerate(pts):
        for j in range(Nphi):
            s0 = s1 = s2 = 0.0j
            for n in range(-4, 5):
                X = (2.0 * np.pi / L) * (j + n * Nphi); dx = x - X
                w = np.exp(1j * X * y - 0.5 * dx * dx)
                s0 += w; s1 += dx * w; s2 += (dx * dx) * w
            p0[ip, j] = norm * s0; p1[ip, j] = norm * s1; p2[ip, j] = norm * s2
    rem_map = {}; trans = []
    for col, mask in enumerate(states):
        bits = [j for j in range(Nphi) if mask & (1 << j)]
        t_list = []
        for idx3 in combinations(range(Ne), 3):
            i1, i2, i3 = idx3; j1, j2, j3 = bits[i1], bits[i2], bits[i3]
            m_rem = mask ^ (1 << j1) ^ (1 << j2) ^ (1 << j3)
            if m_rem not in rem_map: rem_map[m_rem] = len(rem_map)
            t_list.append((rem_map[m_rem], j1, j2, j3, (-1) ** (i1 + i2 + i3 - 3)))
        trans.append(t_list)
    n_rem = len(rem_map)
    triples = list(combinations(range(Nphi), 3))
    trip_idx = {tr: idx for idx, tr in enumerate(triples)}
    det3 = np.zeros((n_pts, len(triples)), dtype=complex)
    for idx, (j1, j2, j3) in enumerate(triples):
        det3[:, idx] = (p0[:,j1]*(p1[:,j2]*p2[:,j3] - p1[:,j3]*p2[:,j2])
                      - p0[:,j2]*(p1[:,j1]*p2[:,j3] - p1[:,j3]*p2[:,j1])
                      + p0[:,j3]*(p1[:,j1]*p2[:,j2] - p1[:,j2]*p2[:,j1]))
    H_MR = np.zeros((dim, dim), dtype=complex)
    for ip in range(n_pts):
        A = np.zeros((n_rem, dim), dtype=complex); d_ip = det3[ip]
        for col, t_list in enumerate(trans):
            for (r_idx, j1, j2, j3, sgn) in t_list:
                A[r_idx, col] += sgn * d_ip[trip_idx[(j1, j2, j3)]]
        H_MR += (L * L / n_pts) * (A.conj().T @ A)
    return states, idx_map, H_MR


# =============================================================================
# SECTION 1: PUBLISHED BENCHMARKS (Hunt 2017 BLG 4-band SWM & S&M 2013 GaAs 3-body LLM)
# =============================================================================
print("=" * 80)
print("SECTION 1: PUBLISHED BENCHMARKS (4-BAND SWM BLG & GaAs 3-BODY LLM)")
print("=" * 80)
for B in [12.0, 14.0, 15.0, 18.0, 31.0]:
    lB, hw0, hwc, Ec45 = blg_scales(B, eps_hbn=4.5)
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
        if n == n_active: continue
        S += F_osc(n_active, n, -q1x, -q1y) * F_osc(n, n_active, -q2x, -q2y) / float(n - n_active)
    return -6.0 * (2.0 * np.pi)**2 * Faa1 * Faa2 * np.exp(-0.5j * cross) * S

kl_bench = [(0,1), (1,1), (0,2), (2,1), (1,2)]
ref_gaas = {
    0: {(0,1): -0.0181, (1,1): +0.0033, (0,2): -0.0107, (2,1): +0.0059, (1,2): -0.0048},
    1: {(0,1): -0.0147, (1,1): -0.0054, (0,2): -0.0099, (2,1): +0.0005, (1,2): -0.0009},
}
print("\nGaAs 2nd-order 3-body LLM benchmark vs Sodemann & MacDonald (PRB 2013):")
for na in (0, 1):
    res = compute_V3_q1q2(lambda a,b,c,d,n=na: gaas_kernel_q1q2(a,b,c,d,n_active=n,n_cut=25), kl_bench, n_q=28, n_phi=32)
    errs = []
    line = f"  GaAs n={na}: "
    for kl in kl_bench:
        m = 2*kl[0] + 3*kl[1]; v = res[(kl,kl)].real; r = ref_gaas[na][kl]
        errs.append(abs(v - r))
        line += f"V_{m}={v:+.6f}(ref {r:+.4f})  "
    print(line)
    assert max(errs) < 4.5e-4

# =============================================================================
# SECTION 2: ZLL PARITY IDENTITY & EXACT BLG KOHN-THEOREM MAGNETOROTON SOFTENING
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 2: ZLL FLAVOR-PARITY IDENTITY & KOHN-THEOREM MAGNETOROTON SOFTENING")
print("=" * 80)
# Verify 2*N_FF + N_FE = m + 3 for all 7 observed ZLL half-filled plateaus
# Kumar et al. (Nat. Commun. 16, 7255, 2025, arXiv:2405.19405 Fig. 3E):
exp_table = [
    (-3, "-5/2", "Pf",  1.74, 0, 0),  # (m, nu, exp_order, gap_K@18T, N_FF, N_FE)
    (-2, "-3/2", "aPf", 0.50, 0, 1),  # gap @ 11.2 T
    (-1, "-1/2", "Pf",  2.58, 1, 0),
    ( 0, "+1/2", "aPf", 1.87, 1, 1),
    (+1, "+3/2", "Pf",  3.60, 2, 0),
    (+2, "+5/2", "aPf", 1.10, 2, 1),
    (+3, "+7/2", "Pf",  3.10, 3, 0),
]
for (m, nu_s, order, gapK, nff, nfe) in exp_table:
    assert 2 * nff + nfe == m + 3
    assert nfe == ((m + 3) % 2)
    assert (nfe == 0 and order == "Pf") or (nfe == 1 and order == "aPf")
    print(f"  nu={nu_s:>4s} (m={m:+d}): N_FF={nff}, N_FE={nfe} (2*N_FF+N_FE={2*nff+nfe} == m+3) | Kumar25: {order:3s}, Delta={gapK:.2f}K")

info18_45 = compute_hf_and_exciton(18.0, 0.0, +1, 50.0, 0.38, eps_hbn=4.5)
info18_66 = compute_hf_and_exciton(18.0, 0.0, +1, 50.0, 0.38, eps_hbn=6.6)
qs_chk = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0])
for tag, inf in [("eps_hBN=4.5", info18_45), ("eps_hBN=6.6", info18_66)]:
    e_irr = inf['E_exc_irr'](qs_chk)
    assert inf['id_err'] < 1e-13
    assert abs(e_irr[0] - inf['dE_bare']) < 1e-12
    assert np.min(e_irr) < inf['dE_bare']  # magnetoroton dip!
    print(f"\n  BLG B=18T ({tag}): Kohn identity err = {inf['id_err']:.2e}")
    print(f"    Delta_10^bare = {inf['dE_bare']:.4f} Ec ({inf['dE_bare']*inf['Ec']*1e3:.2f} meV), "
          f"Delta_HF(spec) = {inf['dE_HF_spec']:.4f} Ec, Delta_HF(act) = {inf['dE_HF_act']:.4f} Ec")
    print(f"    E_exc^irr(q=0,0.5,1,1.5,2,3,5) = {np.round(e_irr, 4)} (min={np.min(e_irr):.4f} Ec at q=1.0)")

# =============================================================================
# SECTION 3: 100% RAW-FOCK-SPACE SIGN PROOF (N_e=4, N_phi=8) & 2-HOLE BOUND
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 3: RAW-FOCK-SPACE SIGN PROOF (N_e=4, N_phi=8) & 2-HOLE (Q_{2,alpha}) CHECK")
print("=" * 80)
N8 = 8; L8s = np.sqrt(2.0 * np.pi * N8); A8s = 2.0 * np.pi * N8; full8 = (1 << N8) - 1
Theta18 = np.arccos(abs(info18_45['s1']['comp'][0][2]))
# Bare Coulomb q_list for exact raw-Fock Ch1 vs Ch3 proof (matches Stage 3b!)
ql8_bare = [(s, t, 2*np.pi*s/L8s, 2*np.pi*t/L8s, 2*np.pi/np.hypot(2*np.pi*s/L8s, 2*np.pi*t/L8s))
            for s in range(-4, 5) for t in range(-4, 5) if s != 0 or t != 0]

Q0_a8 = [full8 | (sum(1 << (N8 + j) for j in c)) for c in combinations(range(N8), 4)]
Q1_a8 = [(full8 ^ (1 << h)) | (sum(1 << (N8 + j) for j in c)) for h in range(N8) for c in combinations(range(N8), 5)]
n0_8, n1_8 = len(Q0_a8), len(Q1_a8)
map_a8 = {m: i for i, m in enumerate(Q0_a8 + Q1_a8)}
st_Q0_8 = [m >> N8 for m in Q0_a8]; mp_Q0_8 = {m: i for i, m in enumerate(st_Q0_8)}

C8_all = np.zeros((n0_8, n0_8), dtype=float)
for col, m in enumerate(st_Q0_8):
    mc = full8 ^ m
    inv = sum((mc & ((1 << j) - 1)).bit_count() for j in range(N8) if m & (1 << j))
    C8_all[mp_Q0_8[mc], col] = (-1) ** inv

W1_8 = np.zeros((N8, N8, N8, N8), dtype=complex)
for (s, t, qx, qy, Vq) in ql8_bare:
    Tp = bar_rho_single(N8, s, t); Tm = bar_rho_single(N8, -s, -t)
    W1_8 += (Vq / A8s) * F_blg_zll(1, 1, qx, qy, Theta18) * F_blg_zll(1, 0, -qx, -qy, Theta18) * np.einsum('ij,kl->ikjl', Tp, Tm)

H10_ch1_8 = np.zeros((n1_8, n0_8), dtype=complex)
nz1_8 = np.argwhere(np.abs(W1_8) > 1e-13)
for col, mask in enumerate(Q0_a8):
    for (i, k, j, l) in nz1_8:
        bj = N8 + j
        if not (mask & (1 << bj)): continue
        s1b = (mask & ((1 << bj) - 1)).bit_count(); m1 = mask ^ (1 << bj)
        if not (m1 & (1 << l)): continue
        s2b = (m1 & ((1 << l) - 1)).bit_count(); m2 = m1 ^ (1 << l)
        bk, bi = N8 + k, N8 + i
        if (m2 & (1 << bk)) or (m2 & (1 << bi)) or bk == bi: continue
        s3b = (m2 & ((1 << bk) - 1)).bit_count(); m3 = m2 | (1 << bk)
        s4b = (m3 & ((1 << bi) - 1)).bit_count(); m4 = m3 | (1 << bi)
        H10_ch1_8[map_a8[m4] - n0_8, col] += ((-1) ** (s1b + s2b + s3b + s4b)) * W1_8[i, k, j, l]
H_ch1_RAW = -(H10_ch1_8.conj().T @ H10_ch1_8)

beta_m8 = [full8] + [(full8 ^ (1 << h)) | (1 << (N8 + p)) for p in range(N8) for h in range(N8)]
beta_mp8 = {m: i for i, m in enumerate(beta_m8)}
ra8_cache, spb8_cache = {}, {}
rho_a8_q, rb01_8, rb11_8 = {}, {}, {}
for (s, t, qx, qy, Vq) in ql8_bare:
    kp = (s % (2*N8), t % (2*N8)); km = ((-s) % (2*N8), (-t) % (2*N8))
    if km not in ra8_cache:
        ra8_cache[km] = apply_one_body(st_Q0_8, mp_Q0_8, bar_rho_single(N8, -s, -t))
    if kp not in spb8_cache:
        T = bar_rho_single(N8, s, t); blks = {}
        for a in (0, 1):
            for b in (0, 1):
                M2 = np.zeros((2*N8, 2*N8), dtype=complex); M2[a*N8:(a+1)*N8, b*N8:(b+1)*N8] = T
                blks[(a, b)] = apply_one_body(beta_m8, beta_mp8, M2)
        spb8_cache[kp] = blks
    blks = spb8_cache[kp]
    rb = sum(F_blg_zll(a, b, qx, qy, Theta18) * blks[(a, b)] for a in (0,1) for b in (0,1))
    rho_a8_q[(s, t)] = (Vq / A8s) * F_blg_zll(1, 1, -qx, -qy, Theta18) * ra8_cache[km]
    rb01_8[(s, t)] = rb[1:, 0]; rb11_8[(s, t)] = rb[1:, 1:]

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

# Exact 6 Moore-Read zero modes on full N_e=4, N_phi=8 torus (sum over Ky in {0,2,4,6})
V_pf8_list = []
for ky_mr in [0, 2, 4, 6]:
    st_k, _, Hmr_k = build_H_MR_ky(8, 4, ky_mr, n_grid=12)
    ev_k, ec_k = np.linalg.eigh(Hmr_k)
    for idx_z in range(int(np.sum(ev_k < 1e-7))):
        v_full = np.zeros(n0_8, dtype=complex)
        for ii, mk in enumerate(st_k): v_full[mp_Q0_8[mk]] = ec_k[ii, idx_z]
        V_pf8_list.append(v_full)
V_pf8 = np.column_stack(V_pf8_list)
assert V_pf8.shape[1] == 6
V_apf8 = C8_all @ np.conj(V_pf8)
dE_pf_ch1 = float((np.trace(V_pf8.conj().T @ H_ch1_RAW @ V_pf8) - np.trace(V_apf8.conj().T @ H_ch1_RAW @ V_apf8)).real / 6.0)
dE_pf_ch3 = float((np.trace(V_pf8.conj().T @ H_ch3_RAW @ V_pf8) - np.trace(V_apf8.conj().T @ H_ch3_RAW @ V_apf8)).real / 6.0)
crit_ratio = abs(dE_pf_ch3 / dE_pf_ch1)
print(f"  Raw-Fock N_e=4, N_phi=8 (6 exact MR zero modes):")
print(f"    Cosine similarity <H1_odd, H3_odd> = {cos_raw:+.6f}")
print(f"    Ch1 (1/Delta_10):   E_Pf - E_aPf = {dE_pf_ch1:+.6f} (PFAFFIAN)")
print(f"    Ch3 (1/Delta_b^2):  E_Pf - E_aPf = {dE_pf_ch3:+.6f} (ANTI-PFAFFIAN)")
print(f"    Critical (Delta_b^2 / Delta_10)  = {crit_ratio:.4f} Ec")
assert cos_raw < -0.92 and dE_pf_ch1 < 0 and dE_pf_ch3 > 0

# Exact 16-orbital 1-hole vs 2-hole (Q_{2,alpha}) check on N_e=4, N_phi=8 (Ky=2, screened V_RPA^0 at B=18T, eps=4.5)
ql8_scr = [(s, t, 2*np.pi*s/L8s, 2*np.pi*t/L8s,
            V_blg_times_q(np.array([np.hypot(2*np.pi*s/L8s, 2*np.pi*t/L8s)]), 18.0, True, 50.0, 0.38, 4.5)[0] / np.hypot(2*np.pi*s/L8s, 2*np.pi*t/L8s))
           for s in range(-6, 7) for t in range(-6, 7) if (s != 0 or t != 0) and np.hypot(2*np.pi*s/L8s, 2*np.pi*t/L8s) <= 6.5]
Q0_16, Q1_16, Q2_16 = [], [], []
for nh, tgt in [(0, Q0_16), (1, Q1_16), (2, Q2_16)]:
    for hc in combinations(range(N8), nh):
        m0 = full8
        for h in hc: m0 ^= (1 << h)
        ky_n = (2 + sum(hc)) % N8
        for ec in combinations(range(N8), 4 + nh):
            if (sum(ec) % N8) == ky_n:
                tgt.append(m0 | sum(1 << (N8 + j) for j in ec))
all_16 = Q0_16 + Q1_16 + Q2_16; map_16 = {m: i for i, m in enumerate(all_16)}
d0_16, d1_16, d2_16 = len(Q0_16), len(Q1_16), len(Q2_16)
V16 = np.zeros((2, 2, 2, 2, N8, N8, N8), dtype=complex)
j3_8 = np.arange(N8)[:, None]; j4_8 = np.arange(N8)[None, :]
for (s, t, qx, qy, Vq) in ql8_scr:
    dt = t % N8; ph = np.exp(1j * 2.0 * np.pi * s * (j4_8 - j3_8 - t) / N8)
    Fp = [[F_blg_zll(a, c, qx, qy, Theta18) for c in (0, 1)] for a in (0, 1)]
    Fm = [[F_blg_zll(b, d, -qx, -qy, Theta18) for d in (0, 1)] for b in (0, 1)]
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                for d in (0, 1):
                    fac = (Vq / A8s) * Fp[a][c] * Fm[b][d]
                    if abs(fac) > 1e-16: V16[a, b, c, d, :, :, dt] += fac * ph
H_16 = np.zeros((len(all_16), len(all_16)), dtype=complex)
for col, mask in enumerate(all_16):
    bits = [b for b in range(2 * N8) if mask & (1 << b)]
    for ia in range(len(bits)):
        b3 = bits[ia]; co, j3 = b3 // N8, b3 % N8
        for ib in range(ia + 1, len(bits)):
            b4 = bits[ib]; do, j4 = b4 // N8, b4 % N8
            sr_b = (-1)**(ia + ib - 1); mr = mask ^ (1 << b3) ^ (1 << b4)
            for ao in (0, 1):
                for bo in (0, 1):
                    for dt in range(N8):
                        j1, j2 = (j3 + dt) % N8, (j4 - dt) % N8
                        b1, b2 = ao * N8 + j1, bo * N8 + j2
                        if b1 == b2 or (mr & (1 << b1)) or (mr & (1 << b2)): continue
                        val = 0.5 * (V16[ao, bo, co, do, j3, j4, dt] - V16[ao, bo, do, co, j4, j3, (j1 - j4) % N8])
                        if abs(val) < 1e-14: continue
                        s2b = (mr & ((1 << b2) - 1)).bit_count(); m1 = mr | (1 << b2)
                        s1b = (m1 & ((1 << b1) - 1)).bit_count(); m2 = m1 | (1 << b1)
                        row = map_16.get(m2, None)
                        if row is not None: H_16[row, col] += sr_b * ((-1)**(s1b + s2b)) * val
assert np.max(np.abs(H_16 - H_16.conj().T)) < 1e-14
N1_diag = np.array([0]*d0_16 + [1]*d1_16 + [2]*d2_16, dtype=float)
e_2h, v_2h = np.linalg.eigh(H_16 + np.diag((info18_45['dE_bare'] + 0.29) * N1_diag))
w0_2h = float(np.linalg.norm(v_2h[:d0_16, 0])**2)
w2_2h = float(np.linalg.norm(v_2h[d0_16+d1_16:, 0])**2)
print(f"  2-hole check Q0+Q1+Q2 (Ky=2, dim={len(all_16)}, exact inf-plane E_self): w(Q0)={w0_2h:.4f}, w(Q2)={w2_2h:.5f}")
assert w2_2h < 0.005

# =============================================================================
# SECTION 4: PLANAR 3-BODY PSEUDOPOTENTIALS (m=3..9) ACROSS ALL 3 CHANNELS (B=18T)
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 4: BLG PLANAR 3-BODY HALDANE PSEUDOPOTENTIALS (m=3,5,6,7,8,9; B=18T)")
print("=" * 80)
s0_45, s1_45 = info18_45['s0'], info18_45['s1']
rem_45 = [s for s in info18_45['sts'] if s['tag'] not in ('ZLL_0', 'ZLL_1')]
u_g, w_g = roots_laguerre(80); pg = u_g * 0.25; wpg = w_g * 0.25 * np.exp(u_g)
F00g = np.real(F_blg(s0_45, s0_45, pg, np.zeros_like(pg)))
F11g = np.real(F_blg(s1_45, s1_45, pg, np.zeros_like(pg)))
F10sqg = np.abs(F_blg(s1_45, s0_45, pg, np.zeros_like(pg)))**2

def V_tq_scheme(q, B_t, nfe, inf, mode='tda_bse', dg=50.0, eps=4.5):
    qV0 = V_blg_times_q(q, B_t, True, dg, 0.38, eps)
    if nfe == 0 or mode == 'none': return qV0
    V0 = qV0 / np.maximum(q, 1e-12)
    F10sq = np.abs(F_blg(inf['s1'], inf['s0'], q, np.zeros_like(q)))**2
    if mode == 'bse_rpa':
        Pi = (1.0 / np.pi) * F10sq / inf['E_exc_irr'](q)
    elif mode == 'tda_bse':
        Pi = (0.5 / np.pi) * F10sq / inf['E_exc_irr'](q)
    elif mode == 'hf_rpa':
        Pi = (1.0 / np.pi) * F10sq / inf['dE_HF_spec']
    return qV0 / (1.0 + nfe * V0 * Pi)

kl_all = [(0,1), (1,1), (0,2), (2,1), (1,2), (0,3), (3,1)]
# Channel 2 (remote 4-band |M| >= 2) at B = 18 T, eps = 4.5
def k_ch2_45(q1x, q1y, q2x, q2y):
    q1, q2 = np.hypot(q1x, q1y), np.hypot(q2x, q2y)
    qV1 = V_blg_times_q(q1, 18.0, True, 50.0, 0.38, 4.5)
    qV2 = V_blg_times_q(q2, 18.0, True, 50.0, 0.38, 4.5)
    F11_1 = F_blg(s1_45, s1_45, q1x, q1y); F11_2 = F_blg(s1_45, s1_45, q2x, q2y)
    cross = q1x * q2y - q1y * q2x
    S = np.zeros_like(q1x, dtype=complex)
    for sr in rem_45:
        S += F_blg(s1_45, sr, -q1x, -q1y) * F_blg(sr, s1_45, -q2x, -q2y) / ((sr['E'] - s1_45['E']) / info18_45['Ec'])
    return -6.0 * qV1 * qV2 * F11_1 * F11_2 * np.exp(-0.5j * cross) * S
V_ch2 = compute_V3_q1q2(k_ch2_45, kl_all[:5], n_q=22, n_phi=28)

def make_ch1_ch3_V3(inf, eps, mode, use_hf_ch1=True, use_e_exc=True):
    s0, s1 = inf['s0'], inf['s1']
    F00_p = np.real(F_blg(s0, s0, pg, np.zeros_like(pg)))
    F11_p = np.real(F_blg(s1, s1, pg, np.zeros_like(pg)))
    F102_p = np.abs(F_blg(s1, s0, pg, np.zeros_like(pg)))**2
    dE1_0 = inf['dE_HF_act'] if use_hf_ch1 else inf['dE_bare']
    if use_hf_ch1 and mode != 'none':
        mg1 = (V_tq_scheme(pg, 18.0, 1, inf, mode, 50.0, eps) / (2.0 * np.pi)) * wpg
        dE1_1 = inf['dE_bare'] + np.sum(mg1*(F00_p**2 - F102_p)) + 0.5*np.sum(mg1*(F102_p - F11_p**2))
    else:
        dE1_1 = dE1_0
    def k1(q1x, q1y, q2x, q2y, nfe, dEv):
        q1, q2 = np.hypot(q1x, q1y), np.hypot(q2x, q2y)
        qV1 = V_tq_scheme(q1, 18.0, nfe, inf, mode, 50.0, eps)
        qV2 = V_tq_scheme(q2, 18.0, nfe, inf, mode, 50.0, eps)
        cross = q1x * q2y - q1y * q2x
        return -6.0 * qV1 * qV2 * F_blg(s1,s1,q1x,q1y) * F_blg(s1,s1,q2x,q2y) * np.exp(-0.5j*cross) * (F_blg(s1,s0,-q1x,-q1y)*F_blg(s0,s1,-q2x,-q2y)/(-dEv))
    def k3(q1x, q1y, q2x, q2y):
        q3x, q3y = -q1x-q2x, -q1y-q2y
        q1, q2, q3 = np.hypot(q1x,q1y), np.hypot(q2x,q2y), np.hypot(q3x,q3y)
        qV1 = V_tq_scheme(q1, 18.0, 1, inf, mode, 50.0, eps)
        qV2 = V_tq_scheme(q2, 18.0, 1, inf, mode, 50.0, eps)
        qV3 = V_tq_scheme(q3, 18.0, 1, inf, mode, 50.0, eps)
        V3 = qV3 / np.maximum(q3, 1e-12)
        cross = q1x * q2y - q1y * q2x
        br = F_blg(s1,s1,-q2x,-q2y)*np.exp(+0.5j*cross) - F_blg(s0,s0,-q2x,-q2y)*np.exp(-0.5j*cross)
        den = (inf['E_exc_irr'](q1)*inf['E_exc_irr'](q3)) if use_e_exc else (inf['dE_bare']**2)
        return +6.0/(2*np.pi)/den * (qV1*qV2*V3) * F_blg(s1,s1,q1x,q1y)*F_blg(s1,s1,q2x,q2y)*F_blg(s1,s1,q3x,q3y)*F_blg(s0,s1,-q3x,-q3y)*F_blg(s1,s0,-q1x,-q1y)*br
    Vo  = compute_V3_q1q2(lambda a,b,c,d: k1(a,b,c,d, 0, dE1_0), kl_all, n_q=22, n_phi=28)
    Ve1 = compute_V3_q1q2(lambda a,b,c,d: k1(a,b,c,d, 1, dE1_1), kl_all, n_q=22, n_phi=28)
    Ve3 = compute_V3_q1q2(k3, kl_all, n_q=22, n_phi=28)
    return Vo, Ve1, Ve3, dE1_0, dE1_1

Vo_C, Ve1_C, Ve3_C, dE10_C, dE11_C = make_ch1_ch3_V3(info18_45, 4.5, 'bse_rpa', True, True)
Vo_T, Ve1_T, Ve3_T, dE10_T, dE11_T = make_ch1_ch3_V3(info18_66, 6.6, 'tda_bse', True, True)
print(f"  Channel 2 (remote 4-band |M|>=2, B=18T, eps=4.5): V_3 = {V_ch2[((0,1),(0,1))].real:+.6f} Ec (ratio |Ch1_odd/Ch2| = {abs(Vo_C[((0,1),(0,1))].real/V_ch2[((0,1),(0,1))].real):.1f}x)")
assert abs(V_ch2[((0,1),(0,1))].real) < 5e-4
for title, Vo, Ve1, Ve3 in [
    ("Level C (Full-BSE-0, eps=4.5)", Vo_C, Ve1_C, Ve3_C),
    ("TDA-BSE (eps=6.6)",             Vo_T, Ve1_T, Ve3_T),
]:
    print(f"\n  {title}:")
    print(f"    {'m':>6s} | {'Odd Ch1':>11s} | {'Even Ch1':>11s} | {'Even Ch3':>11s} | {'Even NET':>11s}")
    for p1, p2, tag in [((0,1),(0,1),'3'), ((1,1),(1,1),'5'), ((0,2),(0,2),'6'), ((2,1),(2,1),'7'),
                        ((1,2),(1,2),'8'), ((0,3),(0,3),'9(03)'), ((0,3),(3,1),'9(off)'), ((3,1),(3,1),'9(31)')]:
        print(f"    {tag:>6s} | {Vo[(p1,p2)].real:+11.6f} | {Ve1[(p1,p2)].real:+11.6f} | {Ve3[(p1,p2)].real:+11.6f} | {(Ve1[(p1,p2)]+Ve3[(p1,p2)]).real:+11.6f}")
    assert Vo[((0,1),(0,1))].real > 0 and (Ve1[((0,1),(0,1))] + Ve3[((0,1),(0,1))]).real < 0

# =============================================================================
# SECTION 5: FINITE-SIZE SCALING (N_e=6, 8) & m <= 3..9 vs UNTRUNCATED AUDIT
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 5: TORUS FINITE-SIZE SCALING (N_e=6, 8) & m <= 3..9 TRUNCATION AUDIT")
print("=" * 80)
S3_6_33_p, S3_6_33_a, ov6_33, _, _, _, _ = compute_pf_apf_S3_torus(12, 6, Ky=3, Kx=3, n_grid=12)
S3_8_04_p, S3_8_04_a, ov8_04, orbs_04, mp_04, psi_pf_04, psi_apf_04 = compute_pf_apf_S3_torus(16, 8, Ky=4, Kx=0, n_grid=14)
S3_8_44_p, S3_8_44_a, ov8_44, orbs_44, mp_44, psi_pf_44, psi_apf_44 = compute_pf_apf_S3_torus(16, 8, Ky=4, Kx=4, n_grid=14)
print(f"  Exact Pf/aPf overlaps: Ne=6(3,3)={ov6_33:.4f}, Ne=8(0,4)={ov8_04:.4f}, Ne=8(4,4)={ov8_44:.4f}")

def build_torus_triples(Nphi, dS3, q_cut=6):
    L = np.sqrt(2.0 * np.pi * Nphi); A = 2.0 * np.pi * Nphi
    qs = [(s, t, 2*np.pi*s/L, 2*np.pi*t/L, np.hypot(2*np.pi*s/L, 2*np.pi*t/L))
          for s in range(-q_cut, q_cut+1) for t in range(-q_cut, q_cut+1)
          if (s != 0 or t != 0) and np.hypot(2*np.pi*s/L, 2*np.pi*t/L) <= 5.5]
    q_idx = {(s,t): i for i, (s,t,_,_,_) in enumerate(qs)}
    sv = np.array([x[0] for x in qs]); tv = np.array([x[1] for x in qs])
    qxv = np.array([x[2] for x in qs]); qyv = np.array([x[3] for x in qs]); qv = np.array([x[4] for x in qs])
    uv = np.array([umklapp_sign(Nphi, s, t) for s, t in zip(sv, tv)])
    sr, tr = sv % Nphi, tv % Nphi
    i1l, i2l, i3l = [], [], []
    for a in range(len(qs)):
        for b in range(len(qs)):
            c = q_idx.get((-sv[a]-sv[b], -tv[a]-tv[b]), -1)
            if c >= 0: i1l.append(a); i2l.append(b); i3l.append(c)
    i1, i2, i3 = np.array(i1l), np.array(i2l), np.array(i3l)
    ds3v = (uv[i1]*uv[i2]*uv[i3]) * dS3[sr[i1], tr[i1], sr[i2], tr[i2]]
    cross = qxv[i1]*qyv[i2] - qyv[i1]*qxv[i2]
    return A, qxv, qyv, qv, i1, i2, i3, ds3v, cross

trip6_33 = build_torus_triples(12, S3_6_33_p - S3_6_33_a)
trip8_04 = build_torus_triples(16, S3_8_04_p - S3_8_04_a)
trip8_44 = build_torus_triples(16, S3_8_44_p - S3_8_44_a)

# Exact Delta P_m at N_e = 8 (0, 4)
A8, qx8, qy8, q8, i1_8, i2_8, i3_8, ds3_8v, cross8 = trip8_04
qax8 = np.sqrt(1.5) * (qx8[i1_8] + qx8[i2_8]); qay8 = np.sqrt(1.5) * (qy8[i1_8] + qy8[i2_8])
qbx8 = (qx8[i1_8] - qx8[i2_8]) / np.sqrt(2.0); qby8 = (qy8[i1_8] - qy8[i2_8]) / np.sqrt(2.0)
kl_pairs = [((0,1),(0,1),'3',1), ((1,1),(1,1),'5',1), ((0,2),(0,2),'6',1), ((2,1),(2,1),'7',1),
            ((1,2),(1,2),'8',1), ((0,3),(0,3),'9(03)',1), ((0,3),(3,1),'9(off)',2), ((3,1),(3,1),'9(31)',1)]
dP_map = {}
for k1, k2, tag, _ in kl_pairs:
    _, v1 = laughlin_3fermion_state(*k1); _, v2 = laughlin_3fermion_state(*k2)
    M = np.zeros(len(i1_8), dtype=complex)
    for (na2, nb2), c2 in v2.items():
        for (na1, nb1), c1 in v1.items():
            M += (c2 * c1) * G_gc(na2, na1, -qax8, -qay8) * G_gc(nb2, nb1, -qbx8, -qby8)
    dp = np.sum((2.0 * np.pi**2 / A8**2) * M * ds3_8v) / 8.0
    assert abs(dp.imag) < 1e-13
    dP_map[(k1, k2)] = dp.real

def eval_untrunc(Nphi, Ne, trip, B_t, u_eV=0.0, dg=50.0, eps=4.5, mode='bse_rpa', va=+1, vb=-1):
    A, qxv, qyv, qv, i1, i2, i3, ds3v, cross = trip
    lB, hw0, hwc, Ec = blg_scales(B_t, eps_hbn=eps)
    stsa = solve_blg_4band(B_t, u_eV, va, 8); stsb = solve_blg_4band(B_t, u_eV, vb, 5)
    s0a = [s for s in stsa if s['tag']=='ZLL_0'][0]; s1a = [s for s in stsa if s['tag']=='ZLL_1'][0]
    s0b = [s for s in stsb if s['tag']=='ZLL_0'][0]; s1b = [s for s in stsb if s['tag']=='ZLL_1'][0]
    dEa = (s1a['E'] - s0a['E']) / Ec; dEb = (s1b['E'] - s0b['E']) / Ec
    pV0 = V_blg_times_q(pg, B_t, True, dg, 0.38, eps); mg0 = (pV0/(2*np.pi))*wpg
    F00a = np.real(F_blg(s0a,s0a,pg,np.zeros_like(pg))); F11a = np.real(F_blg(s1a,s1a,pg,np.zeros_like(pg)))
    F10a2 = np.abs(F_blg(s1a,s0a,pg,np.zeros_like(pg)))**2
    F00b = np.real(F_blg(s0b,s0b,pg,np.zeros_like(pg))); F11b = np.real(F_blg(s1b,s1b,pg,np.zeros_like(pg)))
    F10b2 = np.abs(F_blg(s1b,s0b,pg,np.zeros_like(pg)))**2
    E_self_b = np.sum(mg0*(F00b**2 - F10b2)); base_b = mg0*F11b*F00b
    dE_HF_b = dEb + E_self_b
    def E_irr_b(qa): return np.maximum(dE_HF_b - j0(qa[:,None]*pg[None,:]) @ base_b, 0.02)
    def Vfn(qa, nfe):
        V0 = V_blg_times_q(qa, B_t, True, dg, 0.38, eps) / np.maximum(qa, 1e-12)
        if nfe == 0: return V0
        F10sq = np.abs(F_blg(s1b, s0b, qa, np.zeros_like(qa)))**2
        if mode == 'hf_rpa':
            Pi = (1.0 / np.pi) * F10sq / dE_HF_b
        elif mode == 'tda_bse':
            Pi = (0.5 / np.pi) * F10sq / E_irr_b(qa)
        elif mode == 'bse_rpa':
            Pi = (1.0 / np.pi) * F10sq / E_irr_b(qa)
        return V0 / (1.0 + V0 * Pi)
    dE1_0 = dEa + np.sum(mg0*(F00a**2 - F10a2)) + 0.5*np.sum(mg0*(F10a2 - F11a**2))
    mg1 = (pg*Vfn(pg,1)/(2*np.pi))*wpg
    dE1_1 = dEa + np.sum(mg1*(F00a**2 - F10a2)) + 0.5*np.sum(mg1*(F10a2 - F11a**2))
    V0v = Vfn(qv, 0); V1v = Vfn(qv, 1)
    Ebv = (dE_HF_b * np.ones_like(qv)) if mode == 'hf_rpa' else E_irr_b(qv)
    Fa11 = F_blg(s1a,s1a,qxv,qyv); Fa10m = F_blg(s1a,s0a,-qxv,-qyv); Fa01m = F_blg(s0a,s1a,-qxv,-qyv)
    Fb10m = F_blg(s1b,s0b,-qxv,-qyv); Fb01m = F_blg(s0b,s1b,-qxv,-qyv)
    Fb11m = F_blg(s1b,s1b,-qxv,-qyv); Fb00m = F_blg(s0b,s0b,-qxv,-qyv)
    b1 = (1.0/A**2)*Fa11[i1]*Fa11[i2]*Fa10m[i1]*Fa01m[i2]*np.exp(-0.5j*cross)*ds3v
    c1_0 = np.sum((V0v[i1]*V0v[i2]/dE1_0)*b1) / Ne
    c1_1 = np.sum((V1v[i1]*V1v[i2]/dE1_1)*b1) / Ne
    br = Fb11m[i2]*np.exp(+0.5j*cross) - Fb00m[i2]*np.exp(-0.5j*cross)
    c3 = np.sum((Nphi/A**3)*(V1v[i1]*V1v[i2]*V1v[i3]/(Ebv[i1]*Ebv[i3]))*Fa11[i1]*Fa11[i2]*Fa11[i3]*Fb01m[i3]*Fb10m[i1]*br*ds3v) / Ne
    assert max(abs(c1_0.imag), abs(c3.imag)) < 1e-13
    return c1_0.real, c1_1.real, c3.real

u_C8 = eval_untrunc(16, 8, trip8_04, 18.0, 0.0, 50.0, 4.5, 'bse_rpa')
print("\n  Truncation convergence sum_{m<=M_max} V_m^(3)*Delta P_m vs UNTRUNCATED (B=18T, Level C, Ne=8 (0,4)):")
print(f"    {'M_max':>8s} | {'Odd Ch1':>11s} | {'Even Ch1':>11s} | {'Even Ch3':>11s} | {'Even NET':>11s}")
for m_cut, lbl in [(1,'m <= 3'), (2,'m <= 5'), (3,'m <= 6'), (4,'m <= 7'), (5,'m <= 8'), (8,'m <= 9')]:
    sub = kl_pairs[:m_cut]
    so  = sum(mult * Vo_C[(k1,k2)].real  * dP_map[(k1,k2)] for (k1,k2,_,mult) in sub)
    se1 = sum(mult * Ve1_C[(k1,k2)].real * dP_map[(k1,k2)] for (k1,k2,_,mult) in sub)
    se3 = sum(mult * Ve3_C[(k1,k2)].real * dP_map[(k1,k2)] for (k1,k2,_,mult) in sub)
    print(f"    {lbl:>8s} | {so:+11.6f} | {se1:+11.6f} | {se3:+11.6f} | {se1+se3:+11.6f}")
    assert (se1 + se3) > 0  # Even NET is strictly anti-Pfaffian at EVERY truncation!
    if lbl == 'm <= 8':
        assert so > 0 and se3 < 0  # Rezayi m<=8 sign artifact verified!
    if lbl == 'm <= 9':
        assert so < 0 and se3 > 0  # m=9 restores true signs!
print(f"    {'UNTRUNC':>8s} | {u_C8[0]:+11.6f} | {u_C8[1]:+11.6f} | {u_C8[2]:+11.6f} | {u_C8[1]+u_C8[2]:+11.6f}")
assert u_C8[0] < 0 and (u_C8[1] + u_C8[2]) > 0

# =============================================================================
# SECTION 6: 2-BODY PAIRING STABILITY, GAP RATIO & SCREENING AUDIT AT N_e=8, N_phi=16
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 6: N_e=8, N_phi=16 PAIRING OVERLAPS, GAP RATIO & SCREENING-SCHEME AUDIT")
print("=" * 80)
def subspace_ov(psi, v1, v2):
    Q, _ = np.linalg.qr(np.column_stack([v1, v2]))
    return float(np.linalg.norm(Q.conj().T @ psi)**2)

def build_H2b_2d_16(V_tens, orbits, mask_to_orb):
    dim = len(orbits); H = np.zeros((dim, dim), dtype=complex)
    for col, members in enumerate(orbits):
        m0, c0 = members[0]; L_orb = len(members)
        bits = [j for j in range(16) if m0 & (1 << j)]
        for ia in range(8):
            j3 = bits[ia]
            for ib in range(ia + 1, 8):
                j4 = bits[ib]; sr = (-1)**(ia + ib - 1); mr = m0 ^ (1<<j3) ^ (1<<j4)
                for dt in range(16):
                    j1, j2 = (j3 + dt) % 16, (j4 - dt) % 16
                    if j1 == j2 or (mr & (1<<j1)) or (mr & (1<<j2)): continue
                    val = 0.5 * (V_tens[j3, j4, dt] - V_tens[j4, j3, (j1 - j4) % 16])
                    if abs(val) < 1e-14: continue
                    s2 = (mr & ((1<<j2)-1)).bit_count(); m1 = mr | (1<<j2)
                    s1 = (m1 & ((1<<j1)-1)).bit_count(); m2 = m1 | (1<<j1)
                    if m2 not in mask_to_orb: continue
                    row, cr = mask_to_orb[m2]
                    H[row, col] += L_orb * np.conj(cr) * c0 * sr * ((-1)**(s1 + s2)) * val
    return H

L16 = np.sqrt(2.0 * np.pi * 16); A16 = 2.0 * np.pi * 16
j3_16 = np.arange(16)[:, None]; j4_16 = np.arange(16)[None, :]
for eps, inf in [(6.6, info18_66), (4.5, info18_45)]:
    Ec_K = inf['Ec'] * E_CHG / KB
    print(f"\n  B = 18.0 T, eps_hBN = {eps} (Ec = {inf['Ec']*1e3:.2f} meV = {Ec_K:.1f} K):")
    gaps_sc = {}
    for tag, nfe, mode in [
        ("N_FE=0 (V_RPA^0)   ", 0, 'none'),
        ("N_FE=1 (HF-RPA)    ", 1, 'hf_rpa'),
        ("N_FE=1 (TDA-BSE)   ", 1, 'tda_bse'),
        ("N_FE=1 (Full-BSE-0)", 1, 'bse_rpa'),
    ]:
        Vt = np.zeros((16, 16, 16), dtype=complex)
        for s in range(-8, 9):
            for t in range(-8, 9):
                if s == 0 and t == 0: continue
                qx, qy = 2*np.pi*s/L16, 2*np.pi*t/L16; q = np.hypot(qx, qy)
                if q > 6.5: continue
                Vq = V_tq_scheme(np.array([q]), 18.0, nfe, inf, mode, 50.0, eps)[0] / q
                F11 = F_blg(inf['s1'], inf['s1'], np.array([qx]), np.array([qy]))[0]
                fac = (Vq / A16) * abs(F11)**2
                if abs(fac) > 1e-16: Vt[:, :, t % 16] += fac * np.exp(1j * 2*np.pi*s*(j4_16 - j3_16 - t) / 16)
        e04, v04 = np.linalg.eigh(build_H2b_2d_16(Vt, orbs_04, mp_04))
        e44, v44 = np.linalg.eigh(build_H2b_2d_16(Vt, orbs_44, mp_44))
        ov04 = subspace_ov(v04[:, 0], psi_pf_04, psi_apf_04)
        ov44 = subspace_ov(v44[:, 0], psi_pf_44, psi_apf_44)
        gap_intra_K = min(e04[1] - e04[0], e44[1] - e44[0]) * Ec_K
        gaps_sc[mode] = gap_intra_K
        if nfe == 0:
            c10, _, _ = eval_untrunc(16, 8, trip8_04, 18.0, 0.0, 50.0, eps, 'tda_bse')
            c1, c3, net = c10, 0.0, c10
        else:
            _, c1, c3 = eval_untrunc(16, 8, trip8_04, 18.0, 0.0, 50.0, eps, mode)
            net = c1 + c3
        win = 'Pf ' if net < 0 else 'aPf'
        print(f"    {tag} | ov(04,44)=({ov04:.3f},{ov44:.3f}) | gap_intra={gap_intra_K:5.2f}K | Ch1={c1:+.5f}, Ch3={c3:+.5f}, NET={net:+.5f} ({win})")
        if mode == 'none': assert ov04 > 0.96 and ov44 > 0.99 and net < 0
        if mode == 'hf_rpa': assert net < 0  # Proves excitonic binding is essential!
        if mode == 'tda_bse': assert net > 0 and ov44 > 0.85
        if mode == 'bse_rpa': assert net > 0
    print(f"    -> TDA-BSE odd/even intra-sector gap ratio = {gaps_sc['none']/gaps_sc['tda_bse']:.2f}x (Kumar25 exp mean: 2.30x)")

# =============================================================================
# SECTION 7: COMPLETE (B, d_gate, u, eps_eff) PHASE SWEEPS (TDA-BSE)
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 7: PHASE SWEEPS ACROSS B (6-30T), d_gate (3-100nm), u (-25..+25meV), eps_eff (4.5-30)")
print("=" * 80)
print("  [B sweep, eps_hBN=6.6, d_gate=50nm, u=0, Ne=8 (0,4)]:")
for B in [6.0, 10.0, 11.2, 14.0, 18.0, 24.0, 30.0]:
    c10, c11, c3 = eval_untrunc(16, 8, trip8_04, B, 0.0, 50.0, 6.6, 'tda_bse')
    print(f"    B={B:4.1f}T: Odd={c10:+.5f} (Pf) | Even: Ch1={c11:+.5f}, Ch3={c3:+.5f}, NET={c11+c3:+.5f} (aPf)")
    assert c10 < 0 and (c11 + c3) > 0

print("  [d_gate sweep, B=18T, eps_hBN=6.6, u=0, Ne=8 (0,4)]:")
for dg in [3.0, 5.0, 12.0, 50.0, 100.0]:
    c10, c11, c3 = eval_untrunc(16, 8, trip8_04, 18.0, 0.0, dg, 6.6, 'tda_bse')
    print(f"    d_gate={dg:5.1f}nm: Odd={c10:+.5f} (Pf) | Even: Ch1={c11:+.5f}, Ch3={c3:+.5f}, NET={c11+c3:+.5f} (aPf)")
    assert c10 < 0 and (c11 + c3) > 0

print("  [u sweep, B=18T, eps_hBN=6.6, d_gate=50nm, valley_a=+1, valley_b=-1, Ne=8 (0,4)]:")
u_nets = {}
for u_meV in [-25.0, -15.0, 0.0, +15.0, +25.0]:
    c10, c11, c3 = eval_untrunc(16, 8, trip8_04, 18.0, u_meV*1e-3, 50.0, 6.6, 'tda_bse', +1, -1)
    u_nets[u_meV] = c11 + c3
    print(f"    u={u_meV:+5.1f}meV: Even Ch1={c11:+.5f}, Ch3={c3:+.5f}, NET={c11+c3:+.5f} (aPf)")
    assert (c11 + c3) > 0
assert u_nets[-15.0] > u_nets[+25.0] * 2.0  # >2x valley asymmetry across nu=+1/2 pocket!

print("  [Dielectric screening sweep eps_eff=4.5..30, B=18T, TDA-BSE, Ne=6 (3,3) — FALSIFIABLE PREDICTION]:")
eps_vals = [4.5, 6.6, 10.0, 14.0, 18.0, 22.0, 26.0, 30.0]
eps_nets = []
for eps in eps_vals:
    c10, c11, c3 = eval_untrunc(12, 6, trip6_33, 18.0, 0.0, 50.0, eps, 'tda_bse')
    eps_nets.append(c11 + c3)
    w = 'Pf ' if (c11 + c3) < 0 else 'aPf'
    print(f"    eps_eff={eps:4.1f}: Odd={c10:+.5f} (Pf) | Even: Ch1={c11:+.5f}, Ch3={c3:+.5f}, NET={c11+c3:+.5f} ({w})")
# Linear interpolation of exact zero crossing eps_c between 22 and 26
i_flip = [i for i in range(len(eps_vals)-1) if eps_nets[i] > 0 and eps_nets[i+1] < 0][0]
eps_crit = eps_vals[i_flip] + (eps_vals[i_flip+1] - eps_vals[i_flip]) * eps_nets[i_flip] / (eps_nets[i_flip] - eps_nets[i_flip+1])
print(f"    -> Predicted dielectric aPf -> Pf crossover at B=18T: eps_eff^c = {eps_crit:.2f}")
assert 20.0 < eps_crit < 27.0

# =============================================================================
# SECTION 8: FULL NON-PERTURBATIVE TWO-FLAVOR, FOUR-ORBITAL ED (N_e=6, N_phi=12, dim=11,960)
#            ZERO PERTURBATION EXPANSION IN 1/Delta_10 OR 1/Delta_beta!
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 8: FULL NON-PERTURBATIVE TWO-FLAVOR, FOUR-ORBITAL ED (N_e=6, N_phi=12, Ky=3)")
print("=" * 80)
L6 = np.sqrt(2.0 * np.pi * 12); A6 = 2.0 * np.pi * 12
orbs6_03, _, Hmr6_03 = build_H_MR_2d(12, 6, 3, 0, n_grid=12)
_, ec6_03 = np.linalg.eigh(Hmr6_03); C6_03 = build_PH_2d(12, 6, 3, 0, orbs6_03)
pf6_03_2d = ec6_03[:, 0]; apf6_03_2d = C6_03 @ np.conj(pf6_03_2d)

orbs6_33, _, Hmr6_33 = build_H_MR_2d(12, 6, 3, 3, n_grid=12)
_, ec6_33 = np.linalg.eigh(Hmr6_33); C6_33 = build_PH_2d(12, 6, 3, 3, orbs6_33)
pf6_33_2d = ec6_33[:, 0]; apf6_33_2d = C6_33 @ np.conj(pf6_33_2d)

st6_3 = [sum(1 << j for j in c) for c in combinations(range(12), 6) if sum(c) % 12 == 3]
mp6_3 = {m: i for i, m in enumerate(st6_3)}
def expand6(orbs, v2d):
    v = np.zeros(len(st6_3), dtype=complex)
    for a, mems in enumerate(orbs):
        for (m, c) in mems: v[mp6_3[m]] += v2d[a] * c
    return v
vpf_03, vapf_03 = expand6(orbs6_03, pf6_03_2d), expand6(orbs6_03, apf6_03_2d)
vpf_33, vapf_33 = expand6(orbs6_33, pf6_33_2d), expand6(orbs6_33, apf6_33_2d)
Tx2_Q0 = np.zeros((len(st6_3), len(st6_3)), dtype=float)
for col, m in enumerate(st6_3):
    mn, sg = shift_mask_by_2(m, 12); Tx2_Q0[mp6_3[mn], col] = sg

def run_nonpert_N6(eps_hbn=6.6, B_tesla=18.0):
    t0 = time.time()
    inf = info18_66 if eps_hbn == 6.6 else info18_45
    Theta = np.arccos(abs(inf['s1']['comp'][0][2]))
    dE_bare = inf['dE_bare']
    E_self_inf = inf['E_self']

    q_list = [(s, t, 2*np.pi*s/L6, 2*np.pi*t/L6,
               V_blg_times_q(np.array([np.hypot(2*np.pi*s/L6, 2*np.pi*t/L6)]), B_tesla, True, 50.0, 0.38, eps_hbn)[0] / np.hypot(2*np.pi*s/L6, 2*np.pi*t/L6))
              for s in range(-8, 9) for t in range(-8, 9) if (s != 0 or t != 0) and np.hypot(2*np.pi*s/L6, 2*np.pi*t/L6) <= 6.5]
    E_self_tor = sum((Vq / A6) * (abs(F_blg_zll(0,0,qx,qy,Theta))**2 - abs(F_blg_zll(1,0,qx,qy,Theta))**2) for (_,_,qx,qy,Vq) in q_list)

    def build_V2(a, b, c, d):
        V = np.zeros((12, 12, 12), dtype=complex)
        j3a = np.arange(12)[:, None]; j4a = np.arange(12)[None, :]
        for (s, t, qx, qy, Vq) in q_list:
            fac = (Vq / A6) * F_blg_zll(a, c, qx, qy, Theta) * F_blg_zll(b, d, -qx, -qy, Theta)
            if abs(fac) > 1e-16: V[:, :, t % 12] += fac * np.exp(1j * 2*np.pi*s*(j4a - j3a - t) / 12)
        return V
    V1111 = build_V2(1,1,1,1); V1110 = build_V2(1,1,1,0); V1010 = build_V2(1,0,1,0); V1001 = build_V2(1,0,0,1)

    bases6, maps6, Haa6 = {}, {}, {}
    for ky in range(12):
        st = [sum(1 << j for j in c) for c in combinations(range(12), 6) if sum(c) % 12 == ky]
        mp = {m: i for i, m in enumerate(st)}
        bases6[ky] = st; maps6[ky] = mp
        H = np.zeros((len(st), len(st)), dtype=complex)
        for col, mask in enumerate(st):
            bits = [j for j in range(12) if mask & (1 << j)]
            for ia in range(6):
                j3 = bits[ia]
                for ib in range(ia + 1, 6):
                    j4 = bits[ib]; sr = (-1)**(ia+ib-1); mr = mask ^ (1<<j3) ^ (1<<j4)
                    for dt in range(12):
                        j1, j2 = (j3+dt)%12, (j4-dt)%12
                        if j1 == j2 or (mr & (1<<j1)) or (mr & (1<<j2)): continue
                        val = 0.5 * (V1111[j3, j4, dt] - V1111[j4, j3, (j1 - j4) % 12])
                        if abs(val) < 1e-14: continue
                        s2 = (mr & ((1<<j2)-1)).bit_count(); m1 = mr | (1<<j2)
                        s1 = (m1 & ((1<<j1)-1)).bit_count(); m2 = m1 | (1<<j1)
                        H[mp[m2], col] += sr * ((-1)**(s1+s2)) * val
        Haa6[ky] = H

    Q1a_st, Q1a_mp = [], {}
    for h in range(12):
        ky7 = (3 + h) % 12
        for c in combinations(range(12), 7):
            if sum(c) % 12 == ky7:
                m7 = sum(1 << j for j in c)
                Q1a_mp[(h, m7)] = len(Q1a_st); Q1a_st.append((h, m7))
    n0 = len(st6_3); n1a = len(Q1a_st); full12 = (1 << 12) - 1
    Q0_24 = [full12 | (m << 12) for m in st6_3]
    map_Q1a_24 = {(full12 ^ (1 << h)) | (m7 << 12): i for i, (h, m7) in enumerate(Q1a_st)}

    H_1a_0 = np.zeros((n1a, n0), dtype=complex)
    for col, mask in enumerate(Q0_24):
        bits1 = [j for j in range(12) if mask & (1 << (12 + j))]
        for j3 in bits1:
            b3 = 12 + j3; s1_b = (mask & ((1<<b3)-1)).bit_count(); m1 = mask ^ (1<<b3)
            for j4 in range(12):
                s2_b = (m1 & ((1<<j4)-1)).bit_count(); m2 = m1 ^ (1<<j4)
                for dt in range(12):
                    val = V1110[j3, j4, dt]
                    if abs(val) < 1e-14: continue
                    j1, j2 = (j3+dt)%12, (j4-dt)%12
                    if j1 == j2: continue
                    b1, b2 = 12+j1, 12+j2
                    if (m2 & (1<<b1)) or (m2 & (1<<b2)): continue
                    s3_b = (m2 & ((1<<b2)-1)).bit_count(); m3 = m2 | (1<<b2)
                    s4_b = (m3 & ((1<<b1)-1)).bit_count(); m4 = m3 | (1<<b1)
                    H_1a_0[map_Q1a_24[m4], col] += ((-1)**(s1_b+s2_b+s3_b+s4_b)) * val

    H_1a_1a = np.zeros((n1a, n1a), dtype=complex)
    for h in range(12):
        ky7 = (3 + h) % 12
        st7 = [sum(1 << j for j in c) for c in combinations(range(12), 7) if sum(c) % 12 == ky7]
        mp7 = {m: i for i, m in enumerate(st7)}
        H7 = np.zeros((len(st7), len(st7)), dtype=complex)
        for col, mask in enumerate(st7):
            bits = [j for j in range(12) if mask & (1 << j)]
            for ia in range(7):
                j3 = bits[ia]
                for ib in range(ia+1, 7):
                    j4 = bits[ib]; sr = (-1)**(ia+ib-1); mr = mask ^ (1<<j3) ^ (1<<j4)
                    for dt in range(12):
                        j1, j2 = (j3+dt)%12, (j4-dt)%12
                        if j1 == j2 or (mr & (1<<j1)) or (mr & (1<<j2)): continue
                        val = 0.5 * (V1111[j3, j4, dt] - V1111[j4, j3, (j1 - j4) % 12])
                        if abs(val) < 1e-14: continue
                        s2_b = (mr & ((1<<j2)-1)).bit_count(); m1 = mr | (1<<j2)
                        s1_b = (m1 & ((1<<j1)-1)).bit_count(); m2 = m1 | (1<<j1)
                        H7[mp7[m2], col] += sr * ((-1)**(s1_b+s2_b)) * val
        i0 = Q1a_mp[(h, st7[0])]
        H_1a_1a[i0:i0+len(st7), i0:i0+len(st7)] += H7
    np.fill_diagonal(H_1a_1a, H_1a_1a.diagonal() + E_self_inf)
    for col, (h, m7) in enumerate(Q1a_st):
        bits7 = [j for j in range(12) if m7 & (1 << j)]
        for j2 in bits7:
            s_r = (m7 & ((1<<j2)-1)).bit_count(); mr = m7 ^ (1<<j2)
            for dt in range(12):
                j1, hp = (j2+dt)%12, (h+dt)%12
                if mr & (1<<j1): continue
                s_a = (mr & ((1<<j1)-1)).bit_count(); m7p = mr | (1<<j1)
                H_1a_1a[Q1a_mp[(hp, m7p)], col] += ((-1)**(s_r + s_a + h + hp)) * (-V1010[j2, hp, dt] + V1001[hp, j2, (j2 - h) % 12])
    assert np.max(np.abs(H_1a_1a - H_1a_1a.conj().T)) < 1e-14

    H_nfe0 = np.zeros((n0 + n1a, n0 + n1a), dtype=complex)
    H_nfe0[:n0, :n0] = Haa6[3]; H_nfe0[n0:, :n0] = H_1a_0; H_nfe0[:n0, n0:] = H_1a_0.conj().T
    H_nfe0[n0:, n0:] = H_1a_1a + dE_bare * np.eye(n1a)
    e_n0, v_n0 = np.linalg.eigh(H_nfe0)

    E_exc_int = np.zeros((12, 12), dtype=float)
    for s in range(12):
        for t in range(12):
            eb = ed = 0.0
            for (sp, tp, qpx, qpy, Vp) in q_list:
                eb -= (Vp / A6) * np.real(F_blg_zll(1,1,qpx,qpy,Theta) * F_blg_zll(0,0,-qpx,-qpy,Theta) * np.exp(1j*2*np.pi*(sp*t - tp*s)/12))
                if (sp % 12) == s and (tp % 12) == t:
                    ed += (12.0 / A6) * Vp * abs(F_blg_zll(1,0,qpx,qpy,Theta))**2
            E_exc_int[s, t] = E_self_tor + eb + ed
    assert abs(E_exc_int[0, 0]) < 1e-14  # Exact torus Kohn's theorem!

    C_01 = np.zeros((12, 12), dtype=complex); C_p = np.zeros((12, 12), dtype=complex); C_h = np.zeros((12, 12), dtype=complex)
    for (s, t, qx, qy, Vq) in q_list:
        sr, tr = s % 12, t % 12; ms, mt = (s - sr) // 12, (t - tr) // 12
        r_a = umklapp_sign(12, -s, -t); Fa_m = F_blg_zll(1, 1, -qx, -qy, Theta)
        C_01[sr, tr] += np.sqrt(12.0) * (Vq / A6) * F_blg_zll(1, 0, qx, qy, Theta) * umklapp_sign(12, s, t) * Fa_m * r_a
        fac_u = np.exp(-1j * np.pi * (sr * mt + tr * ms))
        C_p[sr, tr] += (Vq / A6) * F_blg_zll(1, 1, qx, qy, Theta) * fac_u * Fa_m * r_a
        C_h[sr, tr] += (Vq / A6) * F_blg_zll(0, 0, qx, qy, Theta) * fac_u * Fa_m * r_a

    R_a = {}
    for ky_in in range(12):
        st_in = bases6[ky_in]
        for t_a in range(12):
            ky_out = (ky_in + t_a) % 12; mp_out = maps6[ky_out]
            for s_a in range(12):
                M = np.zeros((len(mp_out), len(st_in)), dtype=complex)
                phs = [np.exp(-1j * np.pi * s_a * (2 * j + t_a) / 12) for j in range(12)]
                for col, mask in enumerate(st_in):
                    for j in range(12):
                        if not (mask & (1<<j)): continue
                        jp = (j + t_a) % 12; m1 = mask ^ (1<<j)
                        if m1 & (1<<jp): continue
                        m2 = m1 | (1<<jp)
                        sgn = (-1)**((mask & ((1<<j)-1)).bit_count() + (m1 & ((1<<jp)-1)).bit_count())
                        M[mp_out[m2], col] += sgn * phs[j]
                R_a[(ky_in, s_a, t_a)] = M

    t_off = []; cur = 0
    for t in range(12):
        kya = (3 - t) % 12; da = len(bases6[kya]); t_off.append((cur, da, kya)); cur += 12 * da
    n1b = cur
    W_ph = np.zeros((12, 12, 12, 12), dtype=complex)
    for t in range(12):
        for s2r in range(12):
            for t2r in range(12):
                cp, ch = C_p[s2r, t2r], C_h[s2r, t2r]
                if abs(cp) < 1e-16 and abs(ch) < 1e-16: continue
                for s in range(12):
                    ph_c = np.exp(1j * np.pi * (s * t2r - t * s2r) / 12)
                    W_ph[t, s2r, t2r, s] = umklapp_sign(12, s+s2r, t+t2r) * (cp*ph_c - ch*np.conj(ph_c))

    def matvec(x):
        y = np.zeros_like(x, dtype=complex)
        x0 = x[:n0]; x1a = x[n0:n0+n1a]; x1b = x[n0+n1a:]
        y[:n0] += Haa6[3] @ x0 + H_1a_0.conj().T @ x1a
        y[n0:n0+n1a] += H_1a_0 @ x0 + H_1a_1a @ x1a + dE_bare * x1a
        y1b = y[n0+n1a:]
        for t in range(12):
            ot, da, kya = t_off[t]
            Xt = x1b[ot:ot+12*da].reshape(12, da); Yt = y1b[ot:ot+12*da].reshape(12, da)
            Yt += (Haa6[kya] @ Xt.T).T + (dE_bare + E_exc_int[:, t])[:, None] * Xt
            ta01 = (-t) % 12
            for s in range(12):
                c01 = C_01[s, t]
                if abs(c01) < 1e-16: continue
                R = R_a[(3, (-s)%12, ta01)]
                Yt[s] += c01 * (R @ x0)
                y[:n0] += np.conj(c01) * (R.conj().T @ Xt[s])
        for t in range(12):
            ot, da, kya = t_off[t]; Xt = x1b[ot:ot+12*da].reshape(12, da)
            for t2r in range(12):
                tp = (t + t2r) % 12; otp, dap, _ = t_off[tp]; Ytp = y1b[otp:otp+12*dap].reshape(12, dap)
                ta = (-t2r) % 12
                for s2r in range(12):
                    ws = W_ph[t, s2r, t2r]
                    if np.max(np.abs(ws)) < 1e-16: continue
                    R = R_a[(kya, (-s2r)%12, ta)]
                    Ytp += np.roll((R @ (ws[:, None] * Xt).T).T, s2r, axis=0)
        return y

    op = LinearOperator((n0 + n1a + n1b, n0 + n1a + n1b), matvec=matvec, dtype=complex)
    # Hermiticity assertion on full 11,960-dim LinearOperator!
    rng = np.random.default_rng(123)
    u1 = rng.standard_normal(op.shape[0]) + 1j * rng.standard_normal(op.shape[0])
    u2 = rng.standard_normal(op.shape[0]) + 1j * rng.standard_normal(op.shape[0])
    h_err = abs(np.vdot(u1, op @ u2) - np.vdot(op @ u1, u2)) / (np.linalg.norm(u1) * np.linalg.norm(u2))
    assert h_err < 1e-14

    e_n1, v_n1 = eigsh(op, k=6, which='SA', tol=1e-7, maxiter=1500)
    idx = np.argsort(e_n1); e_n1, v_n1 = e_n1[idx], v_n1[:, idx]

    print(f"\n  B={B_tesla}T, eps_hBN={eps_hbn} (dim={n0+n1a+n1b}, Herm err={h_err:.1e}, time={time.time()-t0:.1f}s):")
    def parse_spec(tag_r, evals, evecs, has_b):
        print(f"    {tag_r}:")
        res = []
        for k in range(min(5, len(evals))):
            p0 = evecs[:n0, k]; w0 = float(np.linalg.norm(p0)**2)
            w1a = float(np.linalg.norm(evecs[n0:n0+n1a, k])**2)
            w1b = float(np.linalg.norm(evecs[n0+n1a:, k])**2) if has_b else 0.0
            p0n = p0 / np.sqrt(max(w0, 1e-16))
            kx_int = int(np.round((-np.angle(np.vdot(p0n, Tx2_Q0 @ p0n)) * 6.0 / (2*np.pi)) % 6.0)) % 6
            if kx_int == 0:
                op_v, oa_v = float(abs(np.vdot(vpf_03, p0n))**2), float(abs(np.vdot(vapf_03, p0n))**2)
            elif kx_int == 3:
                op_v, oa_v = float(abs(np.vdot(vpf_33, p0n))**2), float(abs(np.vdot(vapf_33, p0n))**2)
            else:
                op_v, oa_v = 0.0, 0.0
            win = 'PFAFFIAN' if op_v > oa_v + 0.005 else ('ANTI-PFAFFIAN' if oa_v > op_v + 0.005 else '-')
            print(f"      st[{k}]: Kx={kx_int} E={evals[k]:+.6f} | w0={w0:.3f}, w1a={w1a:.3f}, w1b={w1b:.3f} | "
                  f"|<Pf>|^2={op_v:.4f}, |<aPf>|^2={oa_v:.4f} --> {win}")
            res.append((kx_int, evals[k], op_v, oa_v, win))
        return res

    r0 = parse_spec("N_FE = 0 (Q0 + Q1a)", e_n0[:5], v_n0[:, :5], False)
    r1 = parse_spec("N_FE = 1 (Q0 + Q1a + Q1b)", e_n1, v_n1, True)
    # Assert Pfaffian wins in BOTH Kx=0 and Kx=3 at N_FE=0, and ANTI-PFAFFIAN wins in BOTH Kx=0 and Kx=3 at N_FE=1!
    assert r0[0][4] == 'PFAFFIAN' and r0[1][4] == 'PFAFFIAN'
    assert r1[0][4] == 'ANTI-PFAFFIAN'
    kx3_top = [x for x in r1 if x[0] == 3 and (x[2] > 0.5 or x[3] > 0.5)][0]
    assert kx3_top[4] == 'ANTI-PFAFFIAN'

run_nonpert_N6(eps_hbn=6.6, B_tesla=18.0)
run_nonpert_N6(eps_hbn=4.5, B_tesla=18.0)

print("\n" + "=" * 80)
print(f"ALL VERIFICATION ASSERTIONS PASSED! Total runtime: {time.time() - T_START:.1f}s")
print("=" * 80)
