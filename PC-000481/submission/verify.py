#!/usr/bin/env python3
"""
Standalone, self-contained verification script for Physics Commons PC-000481 (PC-481):
"Time-reversal symmetry and charge order in kagome CsV3Sb5"

Uses ONLY Python standard library, numpy, and scipy (no network, no external modules).
Verifies EVERY theorem, group-theoretic classification, 16-digit 3D Ewald Biot-Savart
Cramer bound, finite-loop polarized neutron diffraction audit, piezomagnetic Maxwell
reciprocity bound, and layered Fresnel optical/photoemission calculation in SOLUTION.md.
Exits 0 iff every mathematical assertion passes.
"""

import time
from itertools import product
import numpy as np
from scipy.linalg import null_space
from scipy.special import erfc

# =============================================================================
# EXACT PHYSICAL CONSTANTS (CODATA 2018) & EXPERIMENTAL CsV3Sb5 GEOMETRY
# =============================================================================
MU0 = 4.0e-7 * np.pi            # T m / A
MU_B = 9.2740100783e-24         # J / T = A m^2
E_CHARGE = 1.602176634e-19      # C
HBAR = 1.054571817e-34          # J s
M_P = 1.67262192369e-27         # kg
M_N = 1.67492749804e-27         # kg
GAMMA_N = 1.91304273            # |mu_n| / mu_N
MU_N = E_CHARGE * HBAR / (2.0 * M_P)
P_NEUTRON = (M_N / (2.0 * np.pi * HBAR**2)) * (GAMMA_N * MU_N * MU0 * MU_B)  # m / mu_B
P2_MBARN = (P_NEUTRON**2) / 1.0e-31  # 72.8533 mbarn / mu_B^2
N_AVOGADRO = 6.02214076e23

# Experimental P6/mmm (#191) CsV3Sb5 lattice constants (Liege et al., PRB 110, 195109, 2024;
# Ortiz et al., PRL 125, 247002, 2020; Graham et al., Nat. Commun. 15, 8978, 2024 Table II)
# Origin setting: Cs 1a=(0,0,0), Sb1 1b=(0,0,1/2), V 3g=(1/2,0,1/2) etc.,
# Sb2 4h=(1/3,2/3,1/2 +/- DZ_SB2), DFT+mu muon site 2e=(0,0,1/2 +/- DZ_MU).
A_LAT = 5.495       # Angstroms
C_LAT = 9.309       # Angstroms
DZ_SB2 = 0.2422     # V-Sb2 distance = 2.7555 A (Ortiz 2020: 2.75-2.76 A)
DZ_MU = 0.2400      # dz_mu * c = 2.234 A, d_{mu-V} = 3.54 A (Graham 2024 Table II: 3.52-3.57 A)

SQRT3 = np.sqrt(3.0)
A_UNIT = np.array([
    [1.0, -0.5, 0.0],
    [0.0, 0.5 * SQRT3, 0.0],
    [0.0, 0.0, 1.0],
])
A_UNIT_INV = np.linalg.inv(A_UNIT)

A_MAT = np.array([
    [A_LAT, -0.5 * A_LAT, 0.0],
    [0.0, 0.5 * SQRT3 * A_LAT, 0.0],
    [0.0, 0.0, C_LAT],
])
B_MAT = 2.0 * np.pi * np.linalg.inv(A_MAT).T  # columns = b1, b2, b3 (A^-1)
S_MAT = 2.0 * A_MAT                           # 2x2x2 supercell matrix


def frac_to_cart(u):
    return A_MAT @ np.asarray(u, dtype=float)


def frac_to_cart_rot(R_frac):
    return A_UNIT @ R_frac @ A_UNIT_INV


# =============================================================================
# PART A: EXACT 384-ELEMENT FACTOR GROUP G384 = (P6/mmm x {1,T}) / T_{2x2x2}
# =============================================================================
def generate_D6h():
    R_6 = np.array([[1, -1, 0], [1, 0, 0], [0, 0, 1]], dtype=int)
    R_2y = np.array([[-1, 0, 0], [-1, 1, 0], [0, 0, -1]], dtype=int)
    R_inv = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, -1]], dtype=int)
    mats = [np.eye(3, dtype=int)]
    seen = {tuple(mats[0].flatten())}
    queue = [mats[0]]
    while queue:
        curr = queue.pop(0)
        for g in (R_6, R_2y, R_inv):
            prod_m = curr @ g
            key = tuple(prod_m.flatten())
            if key not in seen:
                seen.add(key)
                mats.append(prod_m)
                queue.append(prod_m)
    assert len(mats) == 24
    for R in mats:
        Rc = frac_to_cart_rot(R)
        assert np.allclose(Rc.T @ Rc, np.eye(3), atol=1e-12)
    return mats


def build_G384():
    D6h = generate_D6h()
    elems = []
    idx_map = {}
    for R in D6h:
        R_key = tuple(R.flatten())
        for tau in (1, -1):
            for t in product((0, 1), repeat=3):
                idx_map[(R_key, tau, t)] = len(elems)
                elems.append((R, tau, np.array(t, dtype=int)))
    assert len(elems) == 384
    mult = np.zeros((384, 384), dtype=int)
    inv_idx = np.zeros(384, dtype=int)
    for i, (R1, tau1, t1) in enumerate(elems):
        R1_inv = np.round(np.linalg.inv(R1)).astype(int)
        t1_inv = tuple((-R1_inv @ t1) % 2)
        inv_idx[i] = idx_map[(tuple(R1_inv.flatten()), tau1, t1_inv)]
        for j, (R2, tau2, t2) in enumerate(elems):
            R12 = R1 @ R2
            t12 = tuple((R1 @ t2 + t1) % 2)
            mult[i, j] = idx_map[(tuple(R12.flatten()), tau1 * tau2, t12)]
    id_i = idx_map[(tuple(np.eye(3, dtype=int).flatten()), 1, (0, 0, 0))]
    for i in range(384):
        assert mult[i, inv_idx[i]] == id_i and mult[inv_idx[i], i] == id_i
    return elems, idx_map, mult, inv_idx, id_i


def build_all_irreps(elems, idx_map, mult, inv_idx):
    """Frobenius induction of all 32 3D irreps: M/L_{1..4}^{+/-} & mM/mL_{1..4}^{+/-}."""
    R_2z = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1]], dtype=int)
    R_2y = np.array([[-1, 0, 0], [-1, 1, 0], [0, 0, -1]], dtype=int)
    R_inv = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, -1]], dtype=int)
    R_6 = np.array([[1, -1, 0], [1, 0, 0], [0, 0, 1]], dtype=int)
    R_3p = R_6 @ R_6
    R_3m = R_3p @ R_3p
    cosets = [
        idx_map[(tuple(np.eye(3, dtype=int).flatten()), 1, (0, 0, 0))],
        idx_map[(tuple(R_3m.flatten()), 1, (0, 0, 0))],
        idx_map[(tuple(R_3p.flatten()), 1, (0, 0, 0))],
    ]
    cdml = {
        '1+': (1, 1, 1),   '1-': (1, 1, -1),
        '2+': (1, -1, 1),  '2-': (1, -1, -1),
        '3+': (-1, 1, 1),  '3-': (-1, 1, -1),
        '4+': (-1, -1, 1), '4-': (-1, -1, -1),
    }
    irreps = {}
    for pt_name, Q1_twice in [('M', np.array([1, 0, 0])), ('L', np.array([1, 0, 1]))]:
        for is_mag, pref in [(False, ''), (True, 'm')]:
            for lbl, (c2z, c2y, cinv) in cdml.items():
                D2h_chars = {}
                for a, b, c in product((0, 1), repeat=3):
                    R = np.linalg.matrix_power(R_2z, a) @ np.linalg.matrix_power(R_2y, b) @ np.linalg.matrix_power(R_inv, c)
                    D2h_chars[tuple(R.flatten())] = (c2z**a) * (c2y**b) * (cinv**c)
                H_chars = {}
                for i, (R, tau, t) in enumerate(elems):
                    R_inv_T = np.round(np.linalg.inv(R)).astype(int).T
                    in_H = np.all(((R_inv_T @ Q1_twice) - Q1_twice) % 2 == 0)
                    Rk = tuple(R.flatten())
                    assert in_H == (Rk in D2h_chars)
                    if in_H:
                        ch_tr = -1 if (int(np.dot(Q1_twice, t)) % 2 == 1) else 1
                        H_chars[i] = D2h_chars[Rk] * ch_tr * (tau if is_mag else 1)
                assert len(H_chars) == 128
                D = np.zeros((384, 3, 3), dtype=int)
                for g in range(384):
                    for a in range(3):
                        for b in range(3):
                            h = mult[mult[inv_idx[cosets[a]], g], cosets[b]]
                            if h in H_chars:
                                D[g, a, b] = H_chars[h]
                assert sum(int(np.trace(D[g]))**2 for g in range(384)) == 384
                for g1 in range(384):
                    assert np.array_equal(D[mult[g1]], np.einsum('ij,njk->nik', D[g1], D))
                irreps[f"{pref}{pt_name}{lbl}"] = D
    assert len(irreps) == 32
    return irreps


def get_stabilizer(irreps, op_dict):
    stab = []
    for g in range(384):
        if all(np.allclose(irreps[nm][g] @ v, v, atol=1e-9) for nm, v in op_dict.items()):
            stab.append(g)
    return stab


STRAIN_BASIS = [
    np.array([[1, 0, 0], [0, 1, 0], [0, 0, 0]]) / np.sqrt(2),
    np.array([[1, 0, 0], [0, -1, 0], [0, 0, 0]]) / np.sqrt(2),
    np.array([[0, 0, 0], [0, 0, 0], [0, 0, 1]]),
    np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]]) / np.sqrt(2),
    np.array([[0, 0, 1], [0, 0, 0], [1, 0, 0]]) / np.sqrt(2),
    np.array([[0, 0, 0], [0, 0, 1], [0, 1, 0]]) / np.sqrt(2),
]
PIEZO_Z_LABELS = ['xx+yy', 'xx-yy', 'zz', 'xy', 'xz', 'yz']


def analyze_subgroup(elems, stab, extra_sites=None):
    mpg_set = {}
    pure_t, anti_t = [], []
    has_inv = False
    I_key = tuple(np.eye(3, dtype=int).flatten())
    Inv_key = tuple((-np.eye(3, dtype=int)).flatten())
    for g in stab:
        R, tau, t = elems[g]
        Rk = tuple(R.flatten())
        mpg_set[(Rk, tau)] = (R, tau)
        if Rk == I_key:
            (pure_t if tau == 1 else anti_t).append(tuple(t))
        if Rk == Inv_key and tau == 1:
            has_inv = True
    mpg = list(mpg_set.values())

    P_M = np.zeros((3, 3))
    P_piezo = np.zeros((18, 18))
    for R, tau in mpg:
        Rc = frac_to_cart_rot(R)
        D_M = tau * np.linalg.det(Rc) * Rc
        P_M += D_M
        D_e = np.zeros((6, 6))
        for a, Ea in enumerate(STRAIN_BASIS):
            Ea_rot = Rc @ Ea @ Rc.T
            for b, Eb in enumerate(STRAIN_BASIS):
                D_e[b, a] = np.sum(Eb * Ea_rot)
        P_piezo += np.kron(D_M, D_e)
    P_M /= len(mpg)
    P_piezo /= len(mpg)

    M_z = abs(P_M[2, 2]) > 1e-6
    M_xy = np.linalg.norm(P_M[:2, :2]) > 1e-6
    P_pz = P_piezo[12:18, 12:18]
    piezo_z = [lbl for i, lbl in enumerate(PIEZO_Z_LABELS) if np.linalg.norm(P_pz[:, i]) > 1e-6]
    piezo_z_inplane = any(lbl in piezo_z for lbl in ('xx+yy', 'xx-yy', 'xy'))
    piezo_dim = int(round(np.trace(P_piezo)))

    def check_sites(coords):
        any_p = any_z = any_dp = False
        n_p = n_z = 0
        for r in coords:
            ra = np.asarray(r, dtype=float)
            PB = np.zeros((3, 3))
            Pd = np.zeros((3, 3))
            cnt = 0
            for g in stab:
                R, tau, t = elems[g]
                diff = (R @ ra + t - ra) / 2.0
                if np.all(np.abs(diff - np.round(diff)) < 1e-7):
                    Rc = frac_to_cart_rot(R)
                    PB += tau * np.linalg.det(Rc) * Rc
                    Pd += Rc
                    cnt += 1
            PB /= cnt
            Pd /= cnt
            bp = np.linalg.norm(PB[:2, :2]) > 1e-6
            bz = abs(PB[2, 2]) > 1e-6
            dp = np.linalg.norm(Pd[:2, :2]) > 1e-6
            any_p |= bp; any_z |= bz; any_dp |= dp
            n_p += int(bp); n_z += int(bz)
        return {'any_Bpar': any_p, 'any_Bz': any_z, 'all_Bpar_zero': not any_p,
                'all_Bz_zero': not any_z, 'any_disp_par': any_dp, 'n_Bpar': n_p, 'n_Bz': n_z}

    sites = {
        '2e_mu': [(m, n, l + 0.5 + s * DZ_MU) for m in (0, 1) for n in (0, 1) for l in (0, 1) for s in (1, -1)],
        '1b_Sb1': [(m, n, l + 0.5) for m in (0, 1) for n in (0, 1) for l in (0, 1)],
        '1a_Cs': [(m, n, l) for m in (0, 1) for n in (0, 1) for l in (0, 1)],
        '3g_V': [(m + u, n + v, l + 0.5) for m in (0, 1) for n in (0, 1) for l in (0, 1)
                 for (u, v) in [(0.5, 0.0), (0.0, 0.5), (0.5, 0.5)]],
    }
    if extra_sites:
        sites.update(extra_sites)
    res = {
        'inv': has_inv, 'M_z': M_z, 'M_xy': M_xy, 'piezo_z': piezo_z,
        'piezo_z_inplane': piezo_z_inplane, 'piezo_dim': piezo_dim,
        'anti_t': anti_t, 'is_typeIV': (len(anti_t) > 0 and (0, 0, 0) not in anti_t),
        'mpg_order': len(mpg),
    }
    for k, crds in sites.items():
        res[k] = check_sites(crds)
    return res


# =============================================================================
# PART B: EXACT 16-DIGIT 3D EWALD BIOT-SAVART & SUPERCELL CYCLE GRAPH
# =============================================================================
def build_supercell_graph(network="VV_1NN"):
    nodes = []
    for m in (0, 1):
        for n in (0, 1):
            for l in (0, 1):
                for s_i, (u, v) in enumerate([(0.5, 0.0), (0.0, 0.5), (0.5, 0.5)]):
                    nodes.append((f"V_{m}{n}{l}_{s_i}", np.array([m + u, n + v, l + 0.5])))
    if "Sb2" in network:
        for m in (0, 1):
            for n in (0, 1):
                for l in (0, 1):
                    for s_i, (u, v) in enumerate([(1 / 3, 2 / 3), (2 / 3, 1 / 3)]):
                        for pm, sgn in [("p", 1.0), ("m", -1.0)]:
                            nodes.append((f"Sb2_{m}{n}{l}_{s_i}{pm}",
                                          np.array([m + u, n + v, l + 0.5 + sgn * DZ_SB2])))
    if "Sb1" in network:
        for m in (0, 1):
            for n in (0, 1):
                for l in (0, 1):
                    nodes.append((f"Sb1_{m}{n}{l}", np.array([m, n, l + 0.5])))

    edges = []
    seen = set()
    N = len(nodes)
    for i in range(N):
        ti, ui = nodes[i][0].split("_")[0], nodes[i][1]
        ri = frac_to_cart(ui)
        for j in range(N):
            tj, uj = nodes[j][0].split("_")[0], nodes[j][1]
            for sx, sy, sz in product((-1, 0, 1), repeat=3):
                if i == j and sx == sy == sz == 0:
                    continue
                rj = frac_to_cart(uj + 2.0 * np.array([sx, sy, sz]))
                d = np.linalg.norm(rj - ri)
                keep = False
                if ti == "V" and tj == "V":
                    if abs(d - A_LAT / 2.0) < 0.05:
                        keep = True
                    elif "2NN" in network and abs(d - A_LAT * SQRT3 / 2.0) < 0.05:
                        keep = True
                elif {ti, tj} == {"V", "Sb2"} and "Sb2" in network and abs(d - 2.7555) < 0.05:
                    keep = True
                elif ti == "Sb2" and tj == "Sb2" and "Sb2Sb2" in network and abs(d - A_LAT / SQRT3) < 0.05:
                    keep = True
                elif {ti, tj} == {"V", "Sb1"} and "Sb1" in network and abs(d - A_LAT / 2.0) < 0.05:
                    keep = True
                if keep:
                    kf = (i, j, sx, sy, sz)
                    kr = (j, i, -sx, -sy, -sz)
                    if kf not in seen and kr not in seen:
                        seen.add(kf)
                        edges.append((i, j, np.array([sx, sy, sz], dtype=int), ri, rj))
    return nodes, edges


def compute_cycle_basis(nodes, edges):
    N, E = len(nodes), len(edges)
    B_inc = np.zeros((N, E))
    W_mat = np.zeros((3, E))
    for ei, (i, j, _, r1, r2) in enumerate(edges):
        B_inc[i, ei] -= 1.0
        B_inc[j, ei] += 1.0
        W_mat[:, ei] = r2 - r1
    basis = null_space(np.vstack([B_inc, W_mat]), rcond=1e-10)
    assert np.max(np.abs(B_inc @ basis)) < 1e-11 and np.max(np.abs(W_mat @ basis)) < 1e-11
    return basis


def precompute_cycle_actions(elems, nodes, edges, c_basis):
    dc = c_basis.shape[1]
    u_all = np.array([u for _, u in nodes])
    emap = {}
    for ei, (i, j, sh, _, _) in enumerate(edges):
        emap[(i, j, tuple(sh))] = (ei, 1.0)
        emap[(j, i, tuple(-sh))] = (ei, -1.0)
    Mc = np.zeros((384, dc, dc), dtype=float)
    for g in range(384):
        R, tau, t = elems[g]
        u_img = (u_all @ R.T) + t[None, :]
        n_img = np.empty(len(nodes), dtype=int)
        n_wr = np.empty((len(nodes), 3), dtype=int)
        for i in range(len(nodes)):
            diffs = (u_img[i][None, :] - u_all) / 2.0
            kr = np.round(diffs)
            jm = int(np.argmin(np.sum((diffs - kr)**2, axis=1)))
            n_img[i] = jm
            n_wr[i] = kr[jm].astype(int)
        C_img = np.zeros_like(c_basis)
        for ei, (i, j, sh, _, _) in enumerate(edges):
            sh_p = tuple((n_wr[j] - n_wr[i] + R @ sh).astype(int))
            ep, sgn = emap[(n_img[i], n_img[j], sh_p)]
            C_img[ep] += (tau * sgn) * c_basis[ei]
        Mc[g] = c_basis.T @ C_img
    return Mc


def project_cycle_to_irrep(Mc, c_basis, D_irrep, vec_dir):
    P = [np.tensordot(D_irrep[:, a, 0], Mc, axes=(0, 0)) * (3.0 / 384.0) for a in range(3)]
    evals, evecs = np.linalg.eigh(0.5 * (P[0] + P[0].T))
    mult_k = int(np.sum(evals > 0.5))
    assert np.all((evals < 1e-6) | (np.abs(evals - 1.0) < 1e-6))
    if mult_k == 0:
        return 0, np.zeros((c_basis.shape[0], 0))
    u0 = evecs[:, evals > 0.5]
    modes = np.column_stack([c_basis @ sum(vec_dir[a] * (P[a] @ u0[:, m]) for a in range(3)) for m in range(mult_k)])
    U, s, _ = np.linalg.svd(modes, full_matrices=False)
    return mult_k, U[:, s > 1e-8]


def _ewald_real_part(edges, probes, S_mat, eta, n_gl=12):
    """Short-range real-space Ewald Biot-Savart term B_real(r; eta) in G / A."""
    N_p, E = len(probes), len(edges)
    r1_all = np.array([e[3] for e in edges], dtype=float)
    r2_all = np.array([e[4] for e in edges], dtype=float)
    rmid_all = 0.5 * (r1_all + r2_all)
    L_all = r2_all - r1_all
    R_cut = 6.2 / eta
    S_inv = np.linalg.inv(S_mat)
    G_mat = 2.0 * np.pi * S_inv.T
    g_norms = np.linalg.norm(G_mat, axis=0)
    t_max = np.ceil((R_cut + 20.0) * g_norms / (2.0 * np.pi)).astype(int) + 1
    TX, TY, TZ = np.meshgrid(np.arange(-t_max[0], t_max[0] + 1),
                             np.arange(-t_max[1], t_max[1] + 1),
                             np.arange(-t_max[2], t_max[2] + 1), indexing='ij')
    T_sh = np.stack([TX.ravel(), TY.ravel(), TZ.ravel()], axis=1) @ S_mat.T
    T_sh = T_sh[np.linalg.norm(T_sh, axis=1) <= R_cut + 18.0]
    gl_x, gl_w = np.polynomial.legendre.leggauss(n_gl)
    s_nodes, w_nodes = 0.5 * (gl_x + 1.0), 0.5 * gl_w
    inv_sqrt_pi = 1.0 / np.sqrt(np.pi)
    half_L = 0.5 * np.max(np.linalg.norm(L_all, axis=1))
    T_real = np.zeros((N_p, 3, E), dtype=float)
    for pi, rp in enumerate(probes):
        sh_near = np.round((rmid_all - rp[None, :]) @ S_inv.T) @ S_mat.T
        r1_c = r1_all - sh_near
        rmid_c = rmid_all - sh_near
        rp_sh = rp[None, :] - T_sh
        dist_mid = np.linalg.norm(rp_sh[:, None, :] - rmid_c[None, :, :], axis=-1)
        ii, ee = np.where(dist_mid <= R_cut + half_L)
        if len(ii) == 0:
            continue
        d0 = rp_sh[ii] - r1_c[ee]
        Le = L_all[ee]
        LcR = np.cross(Le, d0)
        nz = np.sum(LcR**2, axis=1) > 1e-18
        if not np.any(nz):
            continue
        ee_nz, d0_nz, Le_nz, LcR_nz = ee[nz], d0[nz], Le[nz], LcR[nz]
        R = np.linalg.norm(d0_nz[:, None, :] - s_nodes[None, :, None] * Le_nz[:, None, :], axis=-1)
        etaR = eta * R
        kern = (erfc(etaR) + (2.0 * inv_sqrt_pi) * etaR * np.exp(-etaR * etaR)) / (R**3)
        contrib = (1e7 * (kern @ w_nodes)[:, None]) * LcR_nz
        for ax in range(3):
            np.add.at(T_real[pi, ax], ee_nz, contrib[:, ax])
    return T_real


def _ewald_rec_part(edges, probes, S_mat, eta):
    """Long-range reciprocal-space Ewald Biot-Savart term B_rec(r; eta) in G / A."""
    N_p, E = len(probes), len(edges)
    r1_all = np.array([e[3] for e in edges], dtype=float)
    r2_all = np.array([e[4] for e in edges], dtype=float)
    rmid_all = 0.5 * (r1_all + r2_all)
    L_all = r2_all - r1_all
    V_sc = abs(np.linalg.det(S_mat))
    G_mat = 2.0 * np.pi * np.linalg.inv(S_mat).T
    G_cut = 12.0 * eta
    n_max = np.ceil(G_cut * np.linalg.norm(S_mat, axis=0) / (2.0 * np.pi)).astype(int) + 1
    N1, N2, N3 = np.meshgrid(np.arange(-n_max[0], n_max[0] + 1),
                             np.arange(-n_max[1], n_max[1] + 1),
                             np.arange(-n_max[2], n_max[2] + 1), indexing='ij')
    G_all = np.stack([N1.ravel(), N2.ravel(), N3.ravel()], axis=1) @ G_mat.T
    G2_all = np.sum(G_all**2, axis=1)
    mask = (G2_all > 1e-12) & (G2_all <= G_cut**2)
    G_vecs, G2 = G_all[mask], G2_all[mask]
    T_rec = np.zeros((N_p, 3, E), dtype=float)
    pref = (4e7 * np.pi) / V_sc
    for s in range(0, len(G_vecs), 2000):
        Gc, G2c = G_vecs[s:s + 2000], G2[s:s + 2000]
        decay = np.exp(-G2c / (4.0 * eta * eta)) / G2c
        W_p = np.exp(1j * (probes @ Gc.T)) * (1j * pref * decay)[None, :]
        efac = np.exp(-1j * (Gc @ rmid_all.T)) * np.sinc((Gc @ L_all.T) / (2.0 * np.pi))
        Mx = (W_p * Gc[:, 0][None, :]) @ efac
        My = (W_p * Gc[:, 1][None, :]) @ efac
        Mz = (W_p * Gc[:, 2][None, :]) @ efac
        T_rec[:, 0, :] += np.real(My * L_all[:, 2][None, :] - Mz * L_all[:, 1][None, :])
        T_rec[:, 1, :] += np.real(Mz * L_all[:, 0][None, :] - Mx * L_all[:, 2][None, :])
        T_rec[:, 2, :] += np.real(Mx * L_all[:, 1][None, :] - My * L_all[:, 0][None, :])
    return T_rec


def ewald_biot_savart(edges, probe_coords, S_mat=S_MAT, eta=0.35):
    probes = np.asarray(probe_coords, dtype=float)
    return _ewald_real_part(edges, probes, S_mat, eta) + _ewald_rec_part(edges, probes, S_mat, eta)


def exact_pnd_vector(edges, I_vec, Q_hkl):
    """Exact finite-segment orbital neutron interaction vector B_orb(Q) in mu_B per 2x2x2 cell."""
    Q = B_MAT @ np.asarray(Q_hkl, dtype=float)
    Q2 = float(np.dot(Q, Q))
    B_Q = np.zeros(3, dtype=complex)
    for ei, (_, _, _, r1, r2) in enumerate(edges):
        Ie = I_vec[ei]
        if abs(Ie) < 1e-16:
            continue
        rmid = 0.5 * (r1 + r2)
        L = r2 - r1
        B_Q += Ie * np.exp(-1j * np.dot(Q, rmid)) * np.sinc(np.dot(Q, L) / (2.0 * np.pi)) * np.cross(Q, L)
    return (1j * 1e-20 / (MU_B * Q2)) * B_Q


def signed_rank1_g(T, modes, ref_idx=0):
    M = np.einsum('pce,ed->pcd', T, modes)[:, 2, :]
    M = M - np.mean(M, axis=0, keepdims=True)
    U, s, Vt = np.linalg.svd(M, full_matrices=False)
    assert s[1] < 1e-10 * s[0], f"Expected rank-1, got s={s}"
    sgn = 1.0 if U[ref_idx, 0] >= 0 else -1.0
    return sgn * (s[0] / np.sqrt(M.shape[0])) * Vt[0], M


def main():
    t0 = time.time()
    print("=" * 84)
    print("VERIFICATION SUITE FOR PHYSICS COMMONS PC-000481 (CsV3Sb5 TRSB & CHARGE ORDER)")
    print("=" * 84)

    # =========================================================================
    # SECTION A: EXACT 3D 2x2x2 MAGNETIC SPACE GROUPS & THEOREM 1 (880 PHASES)
    # =========================================================================
    print("\n[SECTION A] Exact 384-element factor group G384, Xing 2024 Table 1, & Theorem 1")
    elems, idx_map, mult, inv_idx, id_i = build_G384()
    irreps = build_all_irreps(elems, idx_map, mult, inv_idx)
    print("  Verified |G384| = 384, all 32 3D irreps irreducible & exact homomorphisms on 384^2 pairs.")

    # A1. Verify Landau trilinear and quartic invariants (Christensen 2021/2022, Xing 2024)
    for lbl, irA, irB, mode in [
        ("L2- x L2- x M1+", "L2-", "M1+", "tri"),
        ("mM2+ x mM2+ x M1+", "mM2+", "M1+", "tri"),
        ("L2- x L2- x mM2+ x mM2+", "L2-", "mM2+", "quart"),
        ("H_z x Phi1 x Phi2 x Phi3 (mM2+)", "mM2+", "mM2+", "hz_cubic"),
    ]:
        v = np.array([1.3, 2.1, 3.7])
        w = np.array([0.5, 0.8, 1.2])
        for g in range(384):
            R, tau, _ = elems[g]
            vp = irreps[irA][g] @ v
            wp = irreps[irB][g] @ w
            if mode == "tri":
                i0 = v[0]*v[1]*w[2] + v[0]*v[2]*w[1] + v[1]*v[2]*w[0]
                i1 = vp[0]*vp[1]*wp[2] + vp[0]*vp[2]*wp[1] + vp[1]*vp[2]*wp[0]
            elif mode == "quart":
                i0 = v[0]*v[1]*w[0]*w[1] + v[0]*v[2]*w[0]*w[2] + v[1]*v[2]*w[1]*w[2]
                i1 = vp[0]*vp[1]*wp[0]*wp[1] + vp[0]*vp[2]*wp[0]*wp[2] + vp[1]*vp[2]*wp[1]*wp[2]
            else:
                Rc = frac_to_cart_rot(R)
                hz_sgn = tau * np.linalg.det(Rc) * Rc[2, 2]
                i0 = v[0] * v[1] * v[2]
                i1 = hz_sgn * vp[0] * vp[1] * vp[2]
            assert abs(i0 - i1) < 1e-9, f"Invariant failed: {lbl}"
    print("  Verified exact G384 invariants: L2-^2 M1+, mM2+^2 M1+, L2-^2 mM2+^2, and H_z Phi1 Phi2 Phi3.")

    # A2. Reproduce ALL 5 rows of Xing et al., Nature 631, 60 (2024) Extended Data Table 1
    xing_cases = [
        ("Cmmm (#65.481)  [L=(L0,L0',L0), Phi=(P,0,-P)]",
         {'L2-': np.array([1.0, 1.7, 1.0]), 'mM2+': np.array([1.0, 0.0, -1.0])}, False, 3, ['xy']),
        ("C_A mmm (#65.490)[L=(L,-L,0), Phi=(P,P,0)]",
         {'L2-': np.array([1.0, -1.0, 0.0]), 'mM2+': np.array([1.0, 1.0, 0.0])}, False, 0, []),
        ("C_A ccm (#66.500)[L=(L,-L,0), Phi=(P,-P,0)]",
         {'L2-': np.array([1.0, -1.0, 0.0]), 'mM2+': np.array([1.0, -1.0, 0.0])}, False, 0, []),
        ("Cm'm'm (#65.485) [L=(L0,L0',L0), Phi=(P,0,+P)]",
         {'L2-': np.array([1.0, 1.7, 1.0]), 'mM2+': np.array([1.0, 0.0, 1.0])}, True, 5, ['xx+yy', 'xx-yy', 'zz']),
        ("P2/m (#10.42)    [L=(L1,L2,L3), Phi=(P1,P2,P3)]",
         {'L2-': np.array([1.0, 1.7, 2.3]), 'mM2+': np.array([0.4, 0.9, -1.3])}, True, 8, ['xx+yy', 'xx-yy', 'zz', 'xy']),
    ]
    print("  Exact reproduction of Xing et al. (Nature 631, 60, 2024) Extended Data Table 1:")
    for lbl, ops, exp_Mz, exp_pdim, exp_pz in xing_cases:
        r = analyze_subgroup(elems, get_stabilizer(irreps, ops))
        assert r['M_z'] == exp_Mz and r['piezo_dim'] == exp_pdim and r['piezo_z'] == exp_pz
        assert r['2e_mu']['all_Bpar_zero'] and r['2e_mu']['any_Bz']  # Class I locking!
        print(f"    {lbl:<48}: M_z={str(r['M_z']):<5} piezo_dim={r['piezo_dim']} piezo_z={r['piezo_z']} | B_mu(2e)=C-AXIS")

    # A3. Exhaustive proof of Theorem 1 across ALL 880 3D magnetic phases (16 irreps x 5 rCDW x 11 dirs)
    trsb_irreps = [f"m{pt}{n}{p}" for pt in ('M', 'L') for n in ('1', '2', '3', '4') for p in ('+', '-')]
    rcdw_bgs = [
        ("None", {}),
        ("P6mmm_3Q", {'M1+': np.array([1., 1., 1.]), 'L2-': np.array([1., 1., 1.])}),
        ("Fmmm_M00+0LL", {'M1+': np.array([1., 0., 0.]), 'L2-': np.array([0., 1., 1.])}),
        ("Cmmm_L0L'L0", {'M1+': np.array([0.8, 1.3, 0.8]), 'L2-': np.array([1.0, 1.7, 1.0])}),
        ("Cccm_M1-M1M2", {'M1+': np.array([1.0, -1.0, 0.6]), 'L2-': np.array([1.0, 1.0, 0.0])}),
    ]
    trsb_dirs = [
        ("1Q(1,0,0)", np.array([1., 0., 0.])), ("1Q(0,1,0)", np.array([0., 1., 0.])),
        ("2Q(1,0,+1)", np.array([1., 0., 1.])), ("2Q(1,0,-1)", np.array([1., 0., -1.])),
        ("2Q(0,1,+1)", np.array([0., 1., 1.])), ("2Q(0,1,-1)", np.array([0., 1., -1.])),
        ("3Q(1,1,1)", np.array([1., 1., 1.])), ("3Q(1,-1,1)", np.array([1., -1., 1.])),
        ("3Q(a,b,a)", np.array([1.0, 1.7, 1.0])), ("3Q(a,b,-a)", np.array([1.0, 1.7, -1.0])),
        ("3Q(a,b,c)", np.array([0.4, 1.1, -1.7])),
    ]
    n_checked = 0
    int_irreps = set()
    for bg_name, bg_ops in rcdw_bgs:
        for ir in trsb_irreps:
            chi2z = +1 if ir[2] in ('1', '2') else -1
            for _, dvec in trsb_dirs:
                ops = dict(bg_ops); ops[ir] = dvec
                r = analyze_subgroup(elems, get_stabilizer(irreps, ops))
                n_checked += 1
                if chi2z == +1:
                    assert r['2e_mu']['all_Bpar_zero'] and (not r['2e_mu']['any_disp_par'])
                    assert r['1b_Sb1']['all_Bpar_zero'] and r['1a_Cs']['all_Bpar_zero']
                else:
                    assert r['2e_mu']['all_Bz_zero'] and (not r['2e_mu']['any_disp_par'])
                    assert (not r['M_z']) and (not r['piezo_z_inplane']) and r['1b_Sb1']['all_Bz_zero']
                if ((not r['M_z']) and r['inv'] and (not r['piezo_z_inplane'])
                        and r['2e_mu']['any_Bpar'] and r['2e_mu']['all_Bz_zero'] and r['3g_V']['all_Bz_zero']):
                    int_irreps.add(ir)
    assert n_checked == 880
    assert int_irreps == {'mM3+', 'mM4+', 'mL3-', 'mL4-'}
    print(f"  [PASS] Theorem 1 verified across ALL {n_checked} 3D phases (0 exceptions).")
    print(f"  [PASS] Exclusive intermediate-T (30-95 K) irreps matching all 5 constraints: {sorted(int_irreps)}")

    # A4. Verify Type-IV Two-Stage Fmmm Reconciliation Family & Graham 2024 Fmmm 8i/16j sites + 9 Wyckoff sites
    # Graham 2024 Table II Fmmm sites (Sb1 origin): A(0,0,0.121), B(0,0,0.380), C(0.25,0.25,0.119) ->
    # in Cs-origin hexagonal 2x2x2 coords, (0.25,0.25) in C-centered Fmmm = (1,1) -> ALL lie on (m,n,z) 2e axes!
    tau_star_idx = idx_map[(tuple(np.eye(3, dtype=int).flatten()), -1, (0, 1, 1))]
    stage1_ops = {'M1+': np.array([1., 0., 0.]), 'L2-': np.array([0., 1., 1.]), 'mM3+': np.array([0., 1., 1.])}
    stage2_ops = {'M1+': np.array([1., 0., 0.]), 'L2-': np.array([0., 1., 1.]),
                  'mM3+': np.array([0., 1., 1.]), 'mM2+': np.array([0., 1., 1.])}
    st1 = get_stabilizer(irreps, stage1_ops)
    st2 = get_stabilizer(irreps, stage2_ops)
    assert tau_star_idx in st1 and tau_star_idx in st2
    r1 = analyze_subgroup(elems, st1)
    r2 = analyze_subgroup(elems, st2)
    assert r1['is_typeIV'] and (not r1['M_z']) and (not r1['M_xy']) and r1['piezo_dim'] == 0 and r1['inv']
    assert r1['2e_mu']['any_Bpar'] and r1['2e_mu']['all_Bz_zero'] and r1['3g_V']['all_Bz_zero']
    assert r2['is_typeIV'] and (not r2['M_z']) and (not r2['M_xy']) and r2['piezo_dim'] == 0 and r2['inv']
    assert r2['2e_mu']['any_Bpar'] and r2['2e_mu']['any_Bz'] and r2['3g_V']['any_Bz']
    print("  [PASS] Type-IV Two-Stage Fmmm family verified: tau*={1'|a2+c} gives M=0, Lambda=0, inv=True in Stage 1 & 2.")

    # Complete 9-Wyckoff-site audit table
    wyckoff_9 = {
        '1a(Cs)':    [(m, n, l) for m in (0, 1) for n in (0, 1) for l in (0, 1)],
        '1b(Sb1)':   [(m, n, l + 0.5) for m in (0, 1) for n in (0, 1) for l in (0, 1)],
        '2e(mu)':    [(m, n, l + 0.5 + s * DZ_MU) for m in (0, 1) for n in (0, 1) for l in (0, 1) for s in (1, -1)],
        '2c(CsTri)': [(m + u, n + v, l) for m in (0, 1) for n in (0, 1) for l in (0, 1) for (u, v) in [(1/3, 2/3), (2/3, 1/3)]],
        '2d(VTri)':  [(m + u, n + v, l + 0.5) for m in (0, 1) for n in (0, 1) for l in (0, 1) for (u, v) in [(1/3, 2/3), (2/3, 1/3)]],
        '3f(CsV)':   [(m + u, n + v, l) for m in (0, 1) for n in (0, 1) for l in (0, 1) for (u, v) in [(0.5, 0), (0, 0.5), (0.5, 0.5)]],
        '3g(V)':     [(m + u, n + v, l + 0.5) for m in (0, 1) for n in (0, 1) for l in (0, 1) for (u, v) in [(0.5, 0), (0, 0.5), (0.5, 0.5)]],
        '4h(Sb2)':   [(m + u, n + v, l + 0.5 + s * DZ_SB2) for m in (0, 1) for n in (0, 1) for l in (0, 1) for (u, v) in [(1/3, 2/3), (2/3, 1/3)] for s in (1, -1)],
        '6i(abV)':   [(m + u, n + v, l + 0.5 + s * DZ_MU) for m in (0, 1) for n in (0, 1) for l in (0, 1) for (u, v) in [(0.5, 0), (0, 0.5), (0.5, 0.5)] for s in (1, -1)],
    }
    print("\n  Complete 9-Wyckoff-site magnetic field selection rules (all 2x2x2 copies):")
    print("  " + f"{'Phase':<34} | " + " ".join(f"{k:<9}" for k in wyckoff_9))
    for plbl, pops in [
        ("2D CFP P6/mm'm' (M1+3Q+mM2+3Q)",  {'M1+': np.ones(3), 'mM2+': np.ones(3)}),
        ("AFM-c P_c6/mmm (M1+3Q+mL1-3Q)",   {'M1+': np.ones(3), 'mL1-': np.ones(3)}),
        ("Xing Cmmm #65.481 (L2-+mM2+)",    {'L2-': np.array([1., 1.7, 1.]), 'mM2+': np.array([1., 0., -1.])}),
        ("Stage1 TypeIV Fmmm+mM3+(0,1,1)",  stage1_ops),
        ("Stage1 TypeIV Fmmm+mL3-(1,0,0)",  {'M1+': np.array([1., 0., 0.]), 'L2-': np.array([0., 1., 1.]), 'mL3-': np.array([1., 0., 0.])}),
        ("Stage2 TypeIV Fmmm+mM3++mM2+",    stage2_ops),
    ]:
        rw = analyze_subgroup(elems, get_stabilizer(irreps, pops), extra_sites=wyckoff_9)
        row = []
        for wk in wyckoff_9:
            d = rw[wk]
            tag = "par+z" if (d['any_Bpar'] and d['any_Bz']) else ("IN-PLANE" if d['any_Bpar'] else ("C-AXIS" if d['any_Bz'] else "ZERO"))
            row.append(f"{tag:<9}")
        print(f"  {plbl:<34} | " + " ".join(row))

    # =========================================================================
    # SECTION B: 16-DIGIT 3D EWALD BIOT-SAVART & 2D CRAMER NO-GO (SUETSUGU 2026)
    # =========================================================================
    print("\n\n[SECTION B] Exact 16-Digit 3D Ewald Biot-Savart & 2D Cramer Inequality (Suetsugu 2026)")
    probes_2e  = [frac_to_cart([m, n, l + 0.5 + s * DZ_MU]) for m in (0, 1) for n in (0, 1) for l in (0, 1) for s in (1, -1)]
    probes_Sb2 = [frac_to_cart([m + u, n + v, l + 0.5 + s * DZ_SB2]) for m in (0, 1) for n in (0, 1) for l in (0, 1)
                  for (u, v) in [(1/3, 2/3), (2/3, 1/3)] for s in (1, -1)]
    probes_Sb1 = [frac_to_cart([m, n, l + 0.5]) for m in (0, 1) for n in (0, 1) for l in (0, 1)]
    probes_V   = [frac_to_cart([m + u, n + v, l + 0.5]) for m in (0, 1) for n in (0, 1) for l in (0, 1)
                  for (u, v) in [(0.5, 0.0), (0.0, 0.5), (0.5, 0.5)]]

    nodes1, edges1 = build_supercell_graph("VV_1NN")
    cb1 = compute_cycle_basis(nodes1, edges1)
    Mc1 = precompute_cycle_actions(elems, nodes1, edges1, cb1)
    _, modes_3Q = project_cycle_to_irrep(Mc1, cb1, irreps['mM2+'], np.ones(3))
    assert modes_3Q.shape == (48, 2)

    Tm  = ewald_biot_savart(edges1, probes_2e,  S_MAT, eta=0.35)
    Ts2 = ewald_biot_savart(edges1, probes_Sb2, S_MAT, eta=0.35)
    Ts1 = ewald_biot_savart(edges1, probes_Sb1, S_MAT, eta=0.35)
    Tv  = ewald_biot_savart(edges1, probes_V,   S_MAT, eta=0.35)

    # Verify Ewald eta-independence to < 1e-14!
    Tm_chk = ewald_biot_savart(edges1, probes_2e, S_MAT, eta=0.25)
    rel_eta = np.max(np.abs(np.einsum('pce,ed->pcd', Tm - Tm_chk, modes_3Q))) / np.max(np.abs(np.einsum('pce,ed->pcd', Tm, modes_3Q)))
    assert rel_eta < 1e-14
    print(f"  Ewald eta=0.35 vs 0.25 relative precision: {rel_eta:.3e} (< 1e-14 PASS)")

    g_s2, M_s2 = signed_rank1_g(Ts2, modes_3Q, 0)
    g_s1, M_s1 = signed_rank1_g(Ts1, modes_3Q, 0)
    g_mu, M_mu = signed_rank1_g(Tm,  modes_3Q, 0)
    g_v,  M_v  = signed_rank1_g(Tv,  modes_3Q, 0)

    # Verify exact splitting ratios: Sb2/Sb1/mu = 1:3 (h_loc = sqrt(3)*std), V = 1:1 (p2p = 2*std)!
    w_t = np.array([1.0, 0.3])
    v_t = M_v @ w_t
    assert abs((np.max(v_t) - np.min(v_t)) / np.std(v_t) - 2.0) < 1e-10
    s2_t = M_s2 @ w_t
    assert abs(np.max(np.abs(s2_t)) / np.std(s2_t) - SQRT3) < 1e-10

    c_cramer = np.linalg.solve(np.column_stack([g_mu, g_v]), SQRT3 * g_s2)
    alpha_mu, alpha_v = abs(c_cramer[0]), abs(c_cramer[1])
    h_cons = alpha_mu * 0.1 + alpha_v * 0.5
    h_p2p  = alpha_mu * 0.1 + alpha_v * 0.25
    assert abs(alpha_mu - 0.670683) < 1e-5 and abs(alpha_v - 1.294806) < 1e-5
    print(f"  EXACT 2D CRAMER INEQUALITY (dz_mu*c = {DZ_MU*C_LAT:.3f} A):")
    print(f"    h_loc^BS(Sb2) <= {alpha_mu:.6f} * std_z(mu_2e) + {alpha_v:.6f} * |B_z(V_3g)|")
    print(f"    @ (std_mu<0.1, |B_V|<0.5 Oe)  : h_loc^BS(Sb2) <= {h_cons:.4f} Oe  (>= {8.0/h_cons:.2f}x below Suetsugu 8 Oe)")
    print(f"    @ (std_mu<0.1, 2|B_V|<0.5 Oe) : h_loc^BS(Sb2) <= {h_p2p:.4f} Oe  (>= {8.0/h_p2p:.2f}x below Suetsugu 8 Oe)")

    # Construct exact canonical 1NN V-V 3Q mM2+ patterns
    idx_s2_1 = int(np.argmax(np.abs(s2_t)))
    idx_s1_1 = int(np.argmax(np.abs(M_s1 @ w_t)))
    edge_idx = {}
    adj = {i: set() for i in range(len(nodes1))}
    for ei, (u, v, _, _, _) in enumerate(edges1):
        edge_idx[(u, v)] = (ei, 1.0); edge_idx[(v, u)] = (ei, -1.0)
        adj[u].add(v); adj[v].add(u)
    def seg1(u, v):
        for u0, v0, _, r1, r2 in edges1:
            if u0 == u and v0 == v: return r2 - r1
            if u0 == v and v0 == u: return r1 - r2

    hex_vecs = []
    for l in (0, 1):
        for m in (0, 1):
            for n in (0, 1):
                ring_f = [[m+0.5,n,l+0.5], [m+0.5,n+0.5,l+0.5], [m,n+0.5,l+0.5],
                          [m-0.5,n,l+0.5], [m-0.5,n-0.5,l+0.5], [m,n-0.5,l+0.5]]
                ridx = []
                for rf in ring_f:
                    rfm = np.mod(rf, 2.0)
                    for ni, (_, nf) in enumerate(nodes1):
                        if np.all(np.abs(np.mod(nf - rfm + 1.0, 2.0) - 1.0) < 1e-6):
                            ridx.append(ni); break
                Iv = np.zeros(len(edges1))
                for k in range(6):
                    ei, sgn = edge_idx[(ridx[k], ridx[(k + 1) % 6])]
                    Iv[ei] += sgn
                hex_vecs.append(((m, n, l), Iv))
    I_hex = sum((1.0 if (m == 0 and n == 0) else -1.0 / 3.0) * v for (m, n, l), v in hex_vecs)
    tris = []
    seen_t = set()
    for a in range(len(nodes1)):
        for b in adj[a]:
            for c in adj[b]:
                if c in adj[a]:
                    key = tuple(sorted([a, b, c]))
                    if key not in seen_t:
                        seen_t.add(key)
                        if np.cross(seg1(a, b), seg1(b, c))[2] < 0:
                            b, c = c, b
                        Iv = np.zeros(len(edges1))
                        for u, v in [(a, b), (b, c), (c, a)]:
                            ei, sgn = edge_idx[(u, v)]; Iv[ei] += sgn
                        fcen = np.linalg.solve(A_MAT, frac_to_cart(nodes1[a][1]) + (seg1(a, b) + seg1(a, c)) / 3.0)
                        tris.append((fcen, Iv))
    I_tri = modes_3Q @ (modes_3Q.T @ tris[0][1])
    # Exact Feng 2021 equal-bond CFP: normalize hexagon/triangle weights so 24/48 edges = 0, 24/48 edges = +/-1
    I_feng = I_hex / np.max(np.abs(I_hex)) + I_tri / np.max(np.abs(I_tri))
    if np.sum(np.abs(I_feng) < 1e-6) != 24:
        I_feng = I_hex / np.max(np.abs(I_hex)) - I_tri / np.max(np.abs(I_tri))
    assert np.sum(np.abs(I_feng) < 1e-6) == 24
    # Exact Cramer minimax, Suetsugu -2.5, zero-mu, zero-V vectors in 2D space:
    # Saturates Cramer bound when sign(c0 * g_mu.w) == sign(c1 * g_v.w) AND |g_mu.w|/0.1 == |g_v.w|/0.5!
    w_minimax = np.linalg.solve(np.vstack([g_mu, g_v]), np.array([np.sign(c_cramer[0]) * 0.1, np.sign(c_cramer[1]) * 0.5]))
    w_suetsugu = np.linalg.solve(np.vstack([M_s2[idx_s2_1], M_s1[idx_s1_1]]), np.array([8.0, -20.0]))
    w_zmu = np.linalg.solve(np.vstack([M_s2[idx_s2_1], g_mu]), np.array([8.0, 0.0]))
    w_zv  = np.linalg.solve(np.vstack([M_s2[idx_s2_1], g_v]),  np.array([8.0, 0.0]))

    print("\n  Canonical 1NN V-V 3Q mM2+ patterns calibrated to h_loc(Sb2) = +8.0 Oe:")
    for nm, Iv_raw in [
        ("Cramer minimax optimum",                    modes_3Q @ w_minimax),
        ("Suetsugu ratio (Sb1/Sb2 = -2.5)",           modes_3Q @ w_suetsugu),
        ("Zero-muon fine-tuned (B_mu = 0)",           modes_3Q @ w_zmu),
        ("Zero-V fine-tuned (B_V = 0)",               modes_3Q @ w_zv),
        ("Feng 2021 equal-bond CFP (12 active bonds)",I_feng),
        ("Pure hexagon-loop (+1, -1/3, -1/3, -1/3)",  I_hex),
        ("Pure triangle-loop (Liege Fig. 11a)",       I_tri),
    ]:
        bs2 = np.einsum('pce,e->pc', Ts2, Iv_raw)[:, 2]
        sc = 8.0 / bs2[idx_s2_1]
        Iv = Iv_raw * sc
        h_s1 = np.einsum('pce,e->pc', Ts1, Iv)[idx_s1_1, 2]
        smu  = np.std(np.einsum('pce,e->pc', Tm, Iv)[:, 2])
        bv   = np.std(np.einsum('pce,e->pc', Tv, Iv)[:, 2])
        im1  = P2_MBARN * 0.95 * (np.linalg.norm(exact_pnd_vector(edges1, Iv, [0.5, 0, 0]))**2) / 64.0
        im2  = P2_MBARN * 0.85 * (np.linalg.norm(exact_pnd_vector(edges1, Iv, [0.5, 0.5, 0]))**2) / 64.0
        print(f"    {nm:<44}: Sb1={h_s1:+7.2f} Oe, std(mu)={smu:5.2f} Oe, |B_V|={bv:5.2f} Oe, I_max={np.max(np.abs(Iv))*1e6:5.2f} uA, M1={im1:.5f}, M2={im2:.5f} mbarn")

    # Finite Wannier tube width sensitivity via EXACT Ewald subtraction:
    # B_smeared(r; sigma_w) == B_rec(r; eta = 1/(sqrt(2)*sigma_w)) == B_exact(r) - B_real(r; eta = 1/(sqrt(2)*sigma_w))!
    # Cross-check exact identity directly against reciprocal sum at sigma_w = 0.50 A!
    p2e_arr, ps2_arr, pv_arr = np.asarray(probes_2e), np.asarray(probes_Sb2), np.asarray(probes_V)
    eta_chk = 1.0 / (np.sqrt(2.0) * 0.50)
    T_rec_direct = _ewald_rec_part(edges1, p2e_arr, S_MAT, eta_chk)
    T_sub_check  = Tm - _ewald_real_part(edges1, p2e_arr, S_MAT, eta_chk)
    err_sub = np.max(np.abs(np.einsum('pce,ed->pcd', T_rec_direct - T_sub_check, modes_3Q))) / np.max(np.abs(np.einsum('pce,ed->pcd', Tm, modes_3Q)))
    assert err_sub < 1e-13
    print(f"\n  Finite Wannier Current-Tube Width Sensitivity (Ewald subtraction verified vs direct Fourier to {err_sub:.2e}):")
    for sw in (0.25, 0.35, 0.50, 0.70):
        eta_sw = 1.0 / (np.sqrt(2.0) * sw)
        gm_sw, _ = signed_rank1_g(Tm  - _ewald_real_part(edges1, p2e_arr, S_MAT, eta_sw), modes_3Q, 0)
        gs_sw, _ = signed_rank1_g(Ts2 - _ewald_real_part(edges1, ps2_arr, S_MAT, eta_sw), modes_3Q, 0)
        gv_sw, _ = signed_rank1_g(Tv  - _ewald_real_part(edges1, pv_arr,  S_MAT, eta_sw), modes_3Q, 0)
        c_sw = np.linalg.solve(np.column_stack([gm_sw, gv_sw]), SQRT3 * gs_sw)
        hb_sw = abs(c_sw[0]) * 0.1 + abs(c_sw[1]) * 0.5
        print(f"    sigma_w = {sw:.2f} A: alpha_mu={abs(c_sw[0]):.6f}, alpha_V={abs(c_sw[1]):.6f} -> h_loc^BS(Sb2) <= {hb_sw:.4f} Oe (tension >= {8.0/hb_sw:.2f}x)")

    # Muon stopping-site height scan dz_mu * c in [1.70, 2.50] A
    print("\n  Muon Stopping-Site Height Scan (16-digit Ewald, dz_mu*c in [1.70, 2.50] A):")
    for dz_A in (1.70, 1.90, 2.10, 2.234, 2.35, 2.50):
        p_s = [frac_to_cart([m, n, l + 0.5 + s * (dz_A / C_LAT)]) for m in (0, 1) for n in (0, 1) for l in (0, 1) for s in (1, -1)]
        gm_s, _ = signed_rank1_g(ewald_biot_savart(edges1, p_s, S_MAT, eta=0.35), modes_3Q, 0)
        c_s = np.linalg.solve(np.column_stack([gm_s, g_v]), SQRT3 * g_s2)
        hb_s = abs(c_s[0]) * 0.1 + abs(c_s[1]) * 0.5
        print(f"    dz_mu*c = {dz_A:5.3f} A (d_{{mu-V}}={np.sqrt((A_LAT/2)**2 + dz_A**2):.2f} A): "
              f"alpha_mu={abs(c_s[0]):.4f}, alpha_V={abs(c_s[1]):.4f} -> h_loc^BS <= {hb_s:.4f} Oe (tension >= {8.0/hb_s:.2f}x)")

    # Extended-bond 4D/5D codimension-2 loophole & muon ZPM fragility audit
    print("\n  Extended-Bond 4D/5D Codimension-2 Loophole & Muon ZPM Fragility Audit (z0 +/- 0.20 A):")
    for net_key in ("VV_1NN_Sb2_Sb2Sb2", "VV_1NN_2NN_Sb1"):
        nx, ex = build_supercell_graph(net_key)
        cbx = compute_cycle_basis(nx, ex)
        Mcx = precompute_cycle_actions(elems, nx, ex, cbx)
        _, m3x = project_cycle_to_irrep(Mcx, cbx, irreps['mM2+'], np.ones(3))
        Ts2_x = ewald_biot_savart(ex, probes_Sb2, S_MAT, eta=0.35)
        Ts1_x = ewald_biot_savart(ex, probes_Sb1, S_MAT, eta=0.35)
        Tv_x  = ewald_biot_savart(ex, probes_V,   S_MAT, eta=0.35)
        gmu_z = []
        for dz_A in (2.034, 2.234, 2.434):
            p_s = [frac_to_cart([m, n, l + 0.5 + s * (dz_A / C_LAT)]) for m in (0, 1) for n in (0, 1) for l in (0, 1) for s in (1, -1)]
            gmu_z.append(signed_rank1_g(ewald_biot_savart(ex, p_s, S_MAT, eta=0.35), m3x, 0)[0])
        _, Ms2_x = signed_rank1_g(Ts2_x, m3x, 0)
        _, Ms1_x = signed_rank1_g(Ts1_x, m3x, 0)
        gv_x, _  = signed_rank1_g(Tv_x,  m3x, 0)
        is2 = int(np.argmax(np.abs(Ms2_x @ np.ones(m3x.shape[1]))))
        is1 = int(np.argmax(np.abs(Ms1_x @ np.ones(m3x.shape[1]))))
        w_null, _, _, _ = np.linalg.lstsq(np.vstack([Ms2_x[is2], gmu_z[1], gv_x]), np.array([8.0, 0.0, 0.0]), rcond=1e-12)
        hs1 = Ms1_x[is1] @ w_null
        print(f"    {net_key} (dim={m3x.shape[1]}): codim-2 null point (B_mu(z0)=0, B_V=0, h_Sb2=8 Oe) -> "
              f"h_loc(Sb1)={hs1:+.2f} Oe (Sb1/Sb2={hs1/8.0:+.2f}), ZPM std(mu) @ z0-0.2/+0.2 A = {abs(gmu_z[0]@w_null):.2f} / {abs(gmu_z[2]@w_null):.2f} Oe")
        if net_key == "VV_1NN_Sb2_Sb2Sb2":
            # Reuse edges/cycle space for Section C!
            nodes3, edges3, cb3, Mc3 = nx, ex, cbx, Mcx
            T3_Sb2, T3_Sb1, T3_V = Ts2_x, Ts1_x, Tv_x

    # =========================================================================
    # SECTION C: CLASS II (30-95 K) 3D V-Sb2 LOOP CURRENTS (16-DIGIT EWALD)
    # =========================================================================
    print("\n\n[SECTION C] Class II (30-95 K) 3D V-Sb2 Loop-Current Fields (16-Digit Ewald)")
    T3_mu = ewald_biot_savart(edges3, probes_2e, S_MAT, eta=0.35)
    q_all = [
        ([0.5, 0, 0], 0.95), ([0, 0.5, 0], 0.95), ([0.5, -0.5, 0], 0.95),
        ([0.5, 0.5, 0], 0.85), ([1, -0.5, 0], 0.85), ([0.5, -1, 0], 0.85),
        ([0.5, 0, 0.5], 0.94), ([0, 0.5, 0.5], 0.94), ([0.5, -0.5, 0.5], 0.94),
        ([0.5, 0.5, 0.5], 0.84), ([1, -0.5, 0.5], 0.84), ([0.5, -1, 0.5], 0.84),
    ]
    for ir, dlbl, dvec in [
        ("mM3+", "2Q(0,1,1)", np.array([0., 1., 1.])),
        ("mM3+", "3Q(1,1,1)", np.array([1., 1., 1.])),
        ("mM4+", "2Q(0,1,1)", np.array([0., 1., 1.])),
        ("mL3-", "1Q(1,0,0)", np.array([1., 0., 0.])),
        ("mL4-", "1Q(1,0,0)", np.array([1., 0., 0.])),
    ]:
        _, modes = project_cycle_to_irrep(Mc3, cb3, irreps[ir], dvec)
        Tm_s = np.einsum('pce,ed->pcd', T3_mu, modes)
        Tv_s = np.einsum('pce,ed->pcd', T3_V, modes)
        Ts1_s = np.einsum('pce,ed->pcd', T3_Sb1, modes)
        assert np.max(np.abs(Tm_s[:, 2, :])) < 1e-7
        assert np.max(np.abs(Tv_s[:, 2, :])) < 1e-7
        assert np.max(np.abs(Ts1_s[:, 2, :])) < 1e-7
        Gmp = np.einsum('pcd,pce->de', Tm_s[:, :2, :], Tm_s[:, :2, :]) / len(probes_2e)
        _, ev = np.linalg.eigh(Gmp)
        Iv = modes @ ev[:, -1]
        Bm = np.einsum('pce,e->pc', T3_mu, Iv)
        sc = 0.5 / np.sqrt(np.mean(np.sum(Bm[:, :2]**2, axis=1)))
        I_sc = Iv * sc
        Bv = np.einsum('pce,e->pc', T3_V, I_sc)
        Bs1 = np.einsum('pce,e->pc', T3_Sb1, I_sc)
        Bs2 = np.einsum('pce,e->pc', T3_Sb2, I_sc)
        rms_vp = np.sqrt(np.mean(np.sum(Bv[:, :2]**2, axis=1)))
        rms_s1p = np.sqrt(np.mean(np.sum(Bs1[:, :2]**2, axis=1)))
        rms_s2z = np.sqrt(np.mean(Bs2[:, 2]**2))
        rms_s2p = np.sqrt(np.mean(np.sum(Bs2[:, :2]**2, axis=1)))
        dB_6T = rms_vp**2 / (2.0 * 60000.0)
        max_IM = max(P2_MBARN * f2 * (np.linalg.norm(exact_pnd_vector(edges3, I_sc, q))**2) / 64.0 for q, f2 in q_all)
        print(f"  {ir} {dlbl} (dim={modes.shape[1]}) @ B_par(mu)=0.50 Oe [I_max={np.max(np.abs(I_sc))*1e6:.3f} uA]: "
              f"B_z(mu,V,Sb1)=0 | B_par(V)={rms_vp:.2f} Oe (2nd-ord @6T={dB_6T:.1e} Oe) | B_par(Sb1)={rms_s1p:.2f} Oe | "
              f"Sb2(Bz={rms_s2z:.2f},Bpar={rms_s2p:.2f}) Oe | PND<={max_IM:.2e} mbarn")

    # =========================================================================
    # SECTION D: EXACT LIEGE 2024 PND AUDIT & ALL-IRREP 2D CRAMER PND NO-GO
    # =========================================================================
    print("\n\n[SECTION D] Exact Liege 2024 PND Cross-Section Audit & All-Irrep 2D Cramer PND Theorem")
    print(f"  Exact magnetic scattering length p = {P_NEUTRON*1e15:.4f} fm -> p^2 = {P2_MBARN:.3f} mbarn/mu_B^2 (vs Liege r_0^2 = 290 mbarn -> 4x)")
    print(f"  Exact 2x2x1 supercell prefactor p^2/16 = {P2_MBARN/16.0:.4f} mbarn (vs Liege Eq.12 r_0^2/4 = 72.5 mbarn -> 15.92x ~ 16x!)")

    # D1. Nuclear Bragg peak audit per 1 primitive formula unit
    b_Cs, b_V, b_Sb = 5.42, -0.3824, 5.57  # fm (Sears 1992)
    prim_atoms = [
        (b_Cs, [0, 0, 0]), (b_Sb, [0, 0, 0.5]),
        (b_V, [0.5, 0, 0.5]), (b_V, [0, 0.5, 0.5]), (b_V, [0.5, 0.5, 0.5]),
        (b_Sb, [1/3, 2/3, 0.5 + DZ_SB2]), (b_Sb, [2/3, 1/3, 0.5 + DZ_SB2]),
        (b_Sb, [1/3, 2/3, 0.5 - DZ_SB2]), (b_Sb, [2/3, 1/3, 0.5 - DZ_SB2]),
    ]
    for hkl, lv in [((0, 0, 4), 10.1), ((3, 0, 0), 11.3), ((1, 1, 0), 11.3)]:
        FN2 = abs(sum(b * np.exp(-2j * np.pi * np.dot(hkl, u)) for b, u in prim_atoms))**2 / 100.0
        assert abs(FN2 - lv) < 0.06
        print(f"  |F_N{hkl}|^2 per 1 prim. f.u. = {FN2:.2f} barns (Liege Table II/III: {lv} barns)")

    # D2. Exact finite-loop Q->0 check and form factors for isolated V-hexagon & V-triangle
    hv_c = [frac_to_cart(v) for v in [[0.5,0,0.5],[0.5,0.5,0.5],[0,0.5,0.5],[-0.5,0,0.5],[-0.5,-0.5,0.5],[0,-0.5,0.5]]]
    eh = [(i, (i + 1) % 6, np.zeros(3), hv_c[i], hv_c[(i + 1) % 6]) for i in range(6)]
    m_hex_1A = (1.5 * SQRT3 * (A_LAT / 2.0)**2 * 1e-20) / MU_B
    assert np.isclose(abs(exact_pnd_vector(eh, np.ones(6), [1e-5, 0, 0])[2]), m_hex_1A, rtol=1e-6)
    f_hex_M1 = np.linalg.norm(exact_pnd_vector(eh, np.ones(6), [0.5, 0, 0])) / m_hex_1A
    f_hex_M2 = np.linalg.norm(exact_pnd_vector(eh, np.ones(6), [0.5, 0.5, 0])) / m_hex_1A
    tv_c = [frac_to_cart(v) for v in [[0.5,0,0.5],[0.5,0.5,0.5],[0,0.5,0.5]]]
    et = [(i, (i + 1) % 3, np.zeros(3), tv_c[i], tv_c[(i + 1) % 3]) for i in range(3)]
    m_tri_1A = ((SQRT3 / 4.0) * (A_LAT / 2.0)**2 * 1e-20) / MU_B
    assert np.isclose(abs(exact_pnd_vector(et, np.ones(3), [1e-5, 0, 0])[2]), m_tri_1A, rtol=1e-6)
    f_tri_M1 = np.linalg.norm(exact_pnd_vector(et, np.ones(3), [0.5, 0, 0])) / m_tri_1A
    f_tri_M2 = np.linalg.norm(exact_pnd_vector(et, np.ones(3), [0.5, 0.5, 0])) / m_tri_1A
    print(f"  Finite-loop form factors: Hexagon |B(M1)|/m={f_hex_M1:.4f}, |B(M2)|/m={f_hex_M2:.4f} | Triangle |B(M1)|/m={f_tri_M1:.4f}, |B(M2)|/m={f_tri_M2:.4f}")

    # D3. Exact reproduction of Liege Eq. (12) moment extractions & 4x corrected values
    r0_2 = 290.0
    for nm, I_val, f2, B_sq_eff, l_quote, fl_ff in [
        ("Feng 2021 (Fig.4)   @ M1 <0.10 mbarn", 0.10, 0.95, 1.5**2,    "<0.020 (0.075->0.022)", f_hex_M1),
        ("Hex AFM (Fig.2,1/3) @ M1 <0.10 mbarn", 0.10, 0.95, 16.0/3.0,  "<0.016",                f_hex_M1),
        ("Tri AFM (Fig.10a,1/3)@ M2=0.25 mbarn", 0.25, 0.85, 64.0/3.0,  "0.014",                 f_tri_M2),
        ("Tri 3Q (Fig.11a)    @ M2 =0.25 mbarn", 0.25, 0.85, (8.0/3)**2,"0.024",                 f_tri_M2),
    ]:
        m_liege = np.sqrt(I_val / (r0_2 * f2 * B_sq_eff / 4.0))
        m_exact_pt = np.sqrt(I_val / (P2_MBARN * f2 * B_sq_eff / 16.0))
        m_exact_fl = m_exact_pt / fl_ff
        print(f"    {nm}: Liege Eq.12={m_liege:.4f} (text {l_quote}) -> Exact pt-dip={m_exact_pt:.4f}, finite-loop={m_exact_fl:.4f} mu_B")

    # D4. Classify ALL 16 TRSB irreps on 1NN V-V and prove exact 2D Cramer PND No-Go Theorem!
    active_1nn = {}
    for ir in trsb_irreps:
        _, m3_i = project_cycle_to_irrep(Mc1, cb1, irreps[ir], np.ones(3))
        if m3_i.shape[1] > 0:
            active_1nn[ir] = m3_i.shape[1]
    assert active_1nn == {'mM2+': 2, 'mL1-': 2, 'mM3-': 1, 'mL4+': 1}
    print(f"  ALL 16 TRSB irreps on 1NN V-V cycle space: ONLY {active_1nn} are nonzero!")

    M1_qs = [[0.5, 0, 0], [0, 0.5, 0], [0.5, -0.5, 0]]
    M2_qs = [[0.5, 0.5, 0], [1, -0.5, 0], [0.5, -1, 0]]
    L1_qs = [[0.5, 0, 0.5], [0, 0.5, 0.5], [0.5, -0.5, 0.5]]
    L2_qs = [[0.5, 0.5, 0.5], [1, -0.5, 0.5], [0.5, -1, 0.5]]

    # Verify inversion-odd 1D irreps mM3- & mL4+ have IDENTICALLY ZERO scattering at M2 / L2!
    for ir, qs2 in [('mM3-', M2_qs), ('mL4+', L2_qs)]:
        for dvec in ([1., 0., 0.], [0., 1., 1.], [1., 1., 1.]):
            _, ms = project_cycle_to_irrep(Mc1, cb1, irreps[ir], np.array(dvec))
            im2_odd = max(np.linalg.norm(exact_pnd_vector(edges1, ms[:, 0], q))**2 for q in qs2)
            assert im2_odd < 1e-20
    print("  [PASS] Inversion-odd 1NN V-V irreps (mM3-, mL4+) have I_M(M2) == I_M(L2) == 0 identically!")

    # Verify Liege Fig. 10 (same up/down triangle moments, M2/M1 > 1) is 100% pure 1Q mM2+!
    Iv_tri_10 = np.zeros(len(edges1))
    for fcen, tvec in tris:
        m = int(np.floor(fcen[0] + 1e-6)) % 2
        n = int(np.floor(fcen[1] + 1e-6)) % 2
        Iv_tri_10 += ((-1)**(m + n)) * tvec
    c10 = cb1.T @ Iv_tri_10
    P_mM2p = sum(np.trace(irreps['mM2+'][g]) * Mc1[g] for g in range(384)) * (3.0 / 384.0)
    assert np.isclose(np.linalg.norm(P_mM2p @ c10) / np.linalg.norm(c10), 1.0, atol=1e-10)
    print("  [PASS] Liege Fig. 10 M2-dominant triangle model is 100.00% pure 1Q mM2+.")

    print("\n  EXACT 2D CRAMER PND INEQUALITIES (1NN V-V, ALL mM2+ & mL1- 1Q/2Q/3Q phases):")
    print("  (Evaluated at bulk low-T muSR std(mu)<=1.0 Oe AND Feng Dec 2026 51V NMR p2p(V)<=3.6 Oe)")
    for lbl, ir, dvec, q_list in [
        ("1Q mM2+ (1,0,0) [Liege Fig2/10]", "mM2+", np.array([1., 0., 0.]), [("M1", M1_qs, 0.95), ("M2", M2_qs, 0.85)]),
        ("2Q mM2+ (0,1,1) [TypeIV/Cmmm]  ", "mM2+", np.array([0., 1., 1.]), [("M1", M1_qs, 0.95), ("M2", M2_qs, 0.85)]),
        ("3Q mM2+ (1,1,1) [CFP/Fig3/11a] ", "mM2+", np.array([1., 1., 1.]), [("M1", M1_qs, 0.95), ("M2", M2_qs, 0.85)]),
        ("1Q mL1- (1,0,0) [AFM c-stack]  ", "mL1-", np.array([1., 0., 0.]), [("L1", L1_qs, 0.94), ("L2", L2_qs, 0.84)]),
        ("2Q mL1- (0,1,1) [AFM c-stack]  ", "mL1-", np.array([0., 1., 1.]), [("L1", L1_qs, 0.94), ("L2", L2_qs, 0.84)]),
        ("3Q mL1- (1,1,1) [AFM c-stack]  ", "mL1-", np.array([1., 1., 1.]), [("L1", L1_qs, 0.94), ("L2", L2_qs, 0.84)]),
    ]:
        _, msub = project_cycle_to_irrep(Mc1, cb1, irreps[ir], dvec)
        gm, _ = signed_rank1_g(Tm, msub, 0)
        gv, Mv = signed_rank1_g(Tv, msub, 0)
        v_s = Mv @ np.array([1.0, 0.3])
        p2p_r = (np.max(v_s) - np.min(v_s)) / np.std(v_s)
        g_vp2p = p2p_r * gv
        parts = []
        for qnm, qs, f2 in q_list:
            Qmat = np.zeros((2, 2))
            for q in qs:
                Bmat = np.column_stack([exact_pnd_vector(edges1, msub[:, 0], q), exact_pnd_vector(edges1, msub[:, 1], q)])
                Qmat += np.real(Bmat.conj().T @ Bmat) * (P2_MBARN * f2 / 64.0) / len(qs)
            ev, evec = np.linalg.eigh(Qmat)
            assert abs(ev[0]) < 1e-10 * ev[1]
            gq = np.sqrt(ev[1]) * evec[:, 1]
            cq = np.linalg.solve(np.column_stack([gm, g_vp2p]), gq)
            bm, bv = abs(cq[0]), abs(cq[1])
            im_max = (bm * 1.0 + bv * 3.6)**2
            parts.append(f"{qnm}: beta=({bm:.5f},{bv:.5f}) -> I_M<={im_max:.6f} mbarn ({0.25/im_max:.0f}x < 0.25)")
            assert im_max < 2.5e-4
        print(f"    {lbl} | " + " | ".join(parts))

    # =========================================================================
    # SECTION E: PIEZOMAGNETIC MAXWELL BOUND & LAYERED FRESNEL SURFACE KERR
    # =========================================================================
    print("\n\n[SECTION E] Piezomagnetic Maxwell Reciprocity Bound & Layered Fresnel Surface Kerr")
    # Opened experimental/DFT constants:
    # - V0 from A_LAT=5.495 A, C_LAT=9.309 A
    # - chi_mol = 3.0e-4 emu/mol below T_CDW (Ortiz et al., PRL 125, 247002, 2020, arXiv:2011.06745 Fig. 2a;
    #   normal state ~3.7e-4, DFT Pauli ~2.0e-4 emu/mol)
    # - C_66 = 37.445 GPa (Naher et al., arXiv:2304.07669 Table 2, P=0 GPa; sensitivity at 28 GPa also checked)
    # - Saykin 2023/2025 (2209.10570 Fig. S3, 2510.26010 Fig. 5): |d theta_K/dB| = 24 urad/T, |theta_K|<50 nrad,
    #   applied uniaxial a-axis strains +0.14% and -0.10% (guaranteed min |eps| = 0.10% in Domains 2 & 3!)
    V0 = abs(np.linalg.det(A_MAT)) * 1e-30
    V_mol_cm3 = N_AVOGADRO * V0 * 1e6
    chi_mol_emu = 3.0e-4
    chi_SI = 4.0 * np.pi * chi_mol_emu / V_mol_cm3
    B_eff_max = 50e-9 / 24e-6  # 2.083 mT
    M_max = (chi_SI / MU0) * B_eff_max
    muB_fu_max = M_max * V0 / MU_B
    print(f"  Calibrated magnetization bound (Saykin 50 nrad / 24 urad/T, Ortiz chi={chi_mol_emu:.1e} emu/mol):")
    print(f"    B_eff_max = {B_eff_max*1e3:.3f} mT, M_max = {M_max:.4e} A/m ({muB_fu_max:.3e} mu_B/f.u. at eta_orb=1)")

    # Verify exact 3-domain uniaxial-to-shear projection: R(phi) diag(eps, -nu*eps) R(phi)^T
    for phi_deg, exp_fac in [(0.0, 0.0), (120.0, -SQRT3 / 2.0), (240.0, +SQRT3 / 2.0)]:
        ph = np.deg2rad(phi_deg)
        R2 = np.array([[np.cos(ph), -np.sin(ph)], [np.sin(ph), np.cos(ph)]])
        E_loc = R2 @ np.diag([1.0, -0.33]) @ R2.T
        gamma6_loc = 2.0 * E_loc[0, 1]
        assert np.isclose(gamma6_loc, exp_fac * (1.0 + 0.33), atol=1e-12)
    print("  Verified 3-domain engineering shear projection: Domain 1 -> 0, Domains 2&3 -> +/- (sqrt(3)/2)(1+nu)*eps.")

    eps_min = 0.0010  # 0.10% compressive strain in Saykin 2025 Fig. 5 (tensile is 0.14%)
    for C66_GPa, C66_lbl in [(37.445, "Naher 2023 DFT (37.445 GPa)"), (28.0, "Sensitivity (28.0 GPa)     ")]:
        C66 = C66_GPa * 1e9
        for nu in (0.209, 0.330, 0.432):  # Naher 2023 Table 3 (VRH 0.33) & Table 7 (nu_min=0.209, nu_max=0.432)
            gamma6 = (SQRT3 / 2.0) * (1.0 + nu) * eps_min
            Lam_z6 = M_max / gamma6
            chi_63 = Lam_z6 / C66
            dQr_2T = (SQRT3 / 2.0) * (2.0 * chi_63 * 2.0)  # Delta Q_r between +2 T and -2 T
            print(f"    {C66_lbl} nu={nu:.3f}: |Lambda_z6|<{Lam_z6:5.2f} A/m, |chi_63|<{chi_63:.2e} T^-1 -> |Delta Q_r(+/-2T)|<{dQr_2T:.2e} (eta_orb=1; x100 if 0.01)")

    # Exact 400-layer Fresnel transfer matrix for semi-infinite AFM c-stack vs FM
    def fresnel_stack(n_list, d_nm, lam_nm):
        k0 = 2.0 * np.pi / lam_nm
        r_b = 0.0j
        for j in range(len(n_list) - 1, 0, -1):
            r_int = (n_list[j - 1] - n_list[j]) / (n_list[j - 1] + n_list[j])
            phi = np.exp(2j * k0 * n_list[j] * d_nm)
            r_b = (r_int + r_b * phi) / (1.0 + r_int * r_b * phi)
        n0 = n_list[0]
        r01 = (1.0 - n0) / (1.0 + n0)
        phi0 = np.exp(2j * k0 * n0 * d_nm)
        return (r01 + r_b * phi0) / (1.0 + r01 * r_b * phi0)

    c_nm = C_LAT * 0.1
    dn = 1e-6 * (1.0 + 0.5j)
    print("\n  Exact 400-Layer Fresnel Transfer Matrix (AFM c-stack vs FM) vs Analytic |tanh(-ikc)|:")
    for lam_nm, nr, kap in [(1550.0, 3.5, 6.17), (1550.0, 2.0, 4.50), (830.0, 2.5, 4.00)]:
        n0 = nr + 1j * kap
        delta_nm = lam_nm / (4.0 * np.pi * kap)
        r_fmp = fresnel_stack([n0 + dn] * 400, c_nm, lam_nm)
        r_fmm = fresnel_stack([n0 - dn] * 400, c_nm, lam_nm)
        th_fm = 0.5 * np.angle(r_fmp / r_fmm)
        sgns = [(-1)**j for j in range(400)]
        r_afp = fresnel_stack([n0 + s * dn for s in sgns], c_nm, lam_nm)
        r_afm = fresnel_stack([n0 - s * dn for s in sgns], c_nm, lam_nm)
        th_afm = 0.5 * np.angle(r_afp / r_afm)
        rat_num = abs((r_afp - r_afm) / (r_fmp - r_fmm))
        rat_ana = abs(np.tanh(-1j * (2.0 * np.pi / lam_nm) * n0 * c_nm))
        assert abs(rat_num - rat_ana) < 1e-4
        print(f"    lam={lam_nm:6.1f} nm (delta={delta_nm:4.1f} nm): |dr_AFM/dr_FM|={rat_num:.5f} (analytic {rat_ana:.5f}), |th_AFM/th_FM|={abs(th_afm/th_fm):.5f}")

    print("  Photoemission escape-depth survival factors (Cha 2026 @ 78 eV, lambda_IMFP ~ 4-7 A):")
    for lam_A in (4.0, 5.0, 6.0, 7.0):
        print(f"    lambda_IMFP = {lam_A:.1f} A: AFM-c tanh(c/2lam) = {np.tanh(C_LAT / (2.0 * lam_A)):.3f}, "
              f"Sb2-sublayer tanh(dz_Sb2/lam) = {np.tanh(DZ_SB2 * C_LAT / lam_A):.3f}")

    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED IN {time.time() - t0:.2f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
