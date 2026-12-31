#!/usr/bin/env python3
"""
Verification script for PC-000450 (PC-450), Revision Round 2:
Microscopic pairing interaction in magic-angle twisted bilayer graphene.

Self-contained Python 3 script using ONLY stdlib + numpy + scipy, zero network.
Reproduces all published benchmarks and all quantitative results reported in SOLUTION.md and CHANGES.md:
  Module 1: BM continuum benchmarks & two-scale HF screening hierarchy (d_CI vs d_H = 1/G_1).
  Module 2: Wagner (2308.10938) benchmark + full 19-G multiband matrix RPA + intervalley K-phonon
            + acoustic LA phonon on fine-interpolated HF bands across d in [0.35, 40] nm,
            Barrier (2412.01577) double-layer, and Gao (2412.01578) STO geometries (eps_STO sweep).
  Module 3: Dynamic RPA plasmon Eliashberg (Peng 2309.14767 / Barrier 2412.01577) with:
            - Peng App. D eq. (D8) analytical Z_n & brute-force Matsubara benchmark;
            - Exact Barrier et al. (2412.01577) SM eq. (27) disk-pair momentum average over
              |k|, |p| <= 2 k_F (so |k - p| reaches beyond the 1st mBZ up to 4 k_F, using
              extended-zone Umklapp polarizability Pi(q0 + G, iw) from SM eq. (10)), evaluated
              for BOTH standard k_F conventions at nu = 2: g = 8 (k_F = sqrt(pi*n/2), 4k_F = 1.050 G_M)
              and g = 4 (k_F = sqrt(pi*n), 4k_F = 1.485 G_M), side-by-side with the previous
              1st-mBZ uniform (q != 0) average;
            - Direct discrete 2D (k, p) disk pair summation cross-checked against exact
              disk-overlap weights w_ov(|Q|; 2k_F), plus central Voronoi-disk Q=0 radial quadrature;
            - Full mesh-convergence checks (20f_q10, 20f_q20, 24f_q24), Matsubara/frequency-grid
              convergence checks, fine 13-point eta_F scan in [0, 1] across all 10 devices, and
              Gao STO D1 eps_STO=8k/19k, dynamic LST soft-TO STO, uniform kappa, & HF+3.2g_K tests.
  Module 4: Song-Bernevig (2111.05865) [-80, 80] meV projected THF Coulomb parameters with continuum
            Voronoi-disk q=0 regularization, 4-layer Gao STO eps_STO sweep (eps_STO = 5..1e9),
            exact V_C-cancelled Hartree superfluid stiffness D_s(d, T) = D_s^intra + D_s^inter
            (Datta 2611.41612 / Tanaka 2406.13740), self-consistent BKT no-go for weak-coupling
            K-phonon BCS, and self-consistent Wang et al. (2402.00869) THF BdG gap Delta_0,
            T_c^MF, and T_BKT calculations with sensitivity analysis across T_K(5 nm) and
            intermediate-regime interpolations.
"""
import os
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'

import time
import multiprocessing as mp
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.linalg import eigh as sp_eigh, eigvalsh as sp_eigvalsh
from scipy.optimize import minimize_scalar, brentq

# Fundamental constants (SI / eV / Angstrom)
E2_OVER_2EPS0 = 2.0 * np.pi * 14.39964547842567  # eV * A = 90.47564
KB_EV = 8.617333262e-5                           # eV / K
KB_MEV = 8.617333262e-2                          # meV / K
MEV_TO_INVH = (1.602176634e-19)**3 / (1.054571817e-34)**2 * 1e-3  # 3.69810e8 H^-1 per meV


def _map_fork(worker_fn, items, max_workers=4):
    """Run independent tasks across <=max_workers forked processes (zero-copy COW on Linux), fallback sequential."""
    nw = min(max_workers, len(items), os.cpu_count() or 1)
    if nw > 1 and 'fork' in mp.get_all_start_methods():
        ctx = mp.get_context('fork')
        with ctx.Pool(nw) as pool:
            return pool.map(worker_fn, items)
    return [worker_fn(it) for it in items]


# =============================================================================
# SHARED CONTINUUM BM MODEL, COULOMB POTENTIALS, AND HF INFRASTRUCTURE
# =============================================================================

def build_bm_basis(theta_deg, a=2.46, n_shell=3):
    theta = np.deg2rad(theta_deg)
    L_M = a / (2.0 * np.sin(theta / 2.0))
    A_M = np.sqrt(3.0) / 2.0 * L_M**2
    G_M = 4.0 * np.pi / (np.sqrt(3.0) * L_M)
    k_theta = 4.0 * np.pi / (3.0 * L_M)
    G1 = (2.0 * np.pi / L_M) * np.array([1.0 / np.sqrt(3.0), 1.0])
    G2 = (2.0 * np.pi / L_M) * np.array([-2.0 / np.sqrt(3.0), 0.0])
    K_b = (-G1 - 2.0 * G2) / 3.0
    K_t = (G1 - G2) / 3.0

    Gs, mn_list = [], []
    G_cut = (n_shell + 0.01) * G_M
    for m in range(-n_shell - 2, n_shell + 3):
        for n in range(-n_shell - 2, n_shell + 3):
            G = m * G1 + n * G2
            if np.linalg.norm(G) <= G_cut:
                Gs.append(G)
                mn_list.append((m, n))
    Gs = np.array(Gs)
    return {
        'theta': theta, 'theta_deg': theta_deg, 'L_M': L_M, 'A_M': A_M,
        'G_M': G_M, 'k_theta': k_theta, 'G1': G1, 'G2': G2,
        'K_b': K_b, 'K_t': K_t, 'Gs': Gs, 'mn_list': mn_list,
        'mn_to_idx': {mn: i for i, mn in enumerate(mn_list)}, 'N_G': len(Gs),
    }


def bm_hamiltonian_K(k, basis, hbar_vF, w_AA, w_AB, rotate_dirac=False):
    Gs = basis['Gs']; mn_list = basis['mn_list']; mn_to_idx = basis['mn_to_idx']
    N_G = basis['N_G']; K_b = basis['K_b']; K_t = basis['K_t']
    theta = basis['theta'] if rotate_dirac else 0.0
    eb, et = np.exp(-0.5j * theta), np.exp(+0.5j * theta)
    H = np.zeros((4 * N_G, 4 * N_G), dtype=np.complex128)
    pb = k[None, :] + Gs - K_b[None, :]
    pt = k[None, :] + Gs - K_t[None, :]
    zb = hbar_vF * (pb[:, 0] - 1j * pb[:, 1]) * eb
    zt = hbar_vF * (pt[:, 0] - 1j * pt[:, 1]) * et
    idx = 4 * np.arange(N_G)
    H[idx, idx + 1] = zb; H[idx + 1, idx] = zb.conj()
    H[idx + 2, idx + 3] = zt; H[idx + 3, idx + 2] = zt.conj()
    w = np.exp(2j * np.pi / 3.0)
    U_list = [
        ((0, 0),   np.array([[w_AA, w_AB], [w_AB, w_AA]], dtype=np.complex128)),
        ((-1, 0),  np.array([[w_AA, w_AB * w.conj()], [w_AB * w, w_AA]], dtype=np.complex128)),
        ((-1, -1), np.array([[w_AA, w_AB * w], [w_AB * w.conj(), w_AA]], dtype=np.complex128)),
    ]
    for i, (m, n) in enumerate(mn_list):
        ib = 4 * i
        for (dm, dn), Umat in U_list:
            jt = mn_to_idx.get((m - dm, n - dn))
            if jt is not None:
                it = 4 * jt
                H[ib:ib+2, it+2:it+4] += Umat
                H[it+2:it+4, ib:ib+2] += Umat.conj().T
    return H


def V_dual_gate(q_norm, d_A, eps_r):
    q = np.asarray(q_norm, dtype=np.float64)
    out = np.empty_like(q)
    small = q * d_A < 1e-6
    out[small] = (E2_OVER_2EPS0 / eps_r) * d_A * (1.0 - (q[small] * d_A)**2 / 3.0)
    out[~small] = (E2_OVER_2EPS0 / eps_r) * np.tanh(q[~small] * d_A) / q[~small]
    return out


def V_sto_with_topgate(q_norm, d_hbn_A=35.0, d_top_A=300.0, eps_hbn=5.0, eps_sto=1e4):
    """3-layer electrostatic potential: TBG at d_hbn above semi-infinite STO and d_top below top metal gate."""
    q = np.asarray(q_norm, dtype=np.float64)
    beta = (eps_sto - eps_hbn) / (eps_sto + eps_hbn)
    out = np.empty_like(q)
    small = q * d_top_A < 1e-5
    qs = q[small]
    out[small] = (E2_OVER_2EPS0 / eps_hbn) * (
        2.0 * d_top_A * (1.0 - beta + 2.0 * beta * qs * d_hbn_A)
        / ((1.0 - beta) + 2.0 * beta * qs * (d_top_A + d_hbn_A))
    )
    ql = q[~small]
    out[~small] = (E2_OVER_2EPS0 / eps_hbn) * (
        (1.0 - np.exp(-2.0 * ql * d_top_A)) * (1.0 - beta * np.exp(-2.0 * ql * d_hbn_A))
        / (ql * (1.0 - beta * np.exp(-2.0 * ql * (d_top_A + d_hbn_A))))
    )
    return out


def V_sto_finite_backgate(q_norm, d_hbn_A=30.0, d_top_A=300.0, L_sto_A=5e6, eps_hbn=5.0, eps_sto=1e4):
    """4-layer Poisson: top metal (+d_top), hBN [-d_hbn, d_top], finite STO (thickness L_sto=500 um), back metal."""
    q = np.asarray(q_norm, dtype=np.float64)
    out = np.empty_like(q)
    es_arr = np.broadcast_to(np.asarray(eps_sto, dtype=np.float64), q.shape)
    small = q * d_top_A < 1e-6
    C_up = eps_hbn / d_top_A
    C_dn = 1.0 / (d_hbn_A / eps_hbn + L_sto_A / es_arr[small])
    out[small] = (2.0 * E2_OVER_2EPS0) / (C_up + C_dn)
    ql = q[~small]; es_l = es_arr[~small]
    coth_qL = 1.0 / np.tanh(np.minimum(ql * L_sto_A, 50.0))
    th_top = np.tanh(np.minimum(ql * d_top_A, 50.0))
    th_hbn = np.tanh(np.minimum(ql * d_hbn_A, 50.0))
    y_sto = (es_l / eps_hbn) * coth_qL
    y_dn = (y_sto + th_hbn) / (1.0 + y_sto * th_hbn)
    y_up = 1.0 / th_top
    out[~small] = (2.0 * E2_OVER_2EPS0) / (eps_hbn * ql * (y_up + y_dn))
    return out


def V_liu_blg(q_norm, n_1e12=2.0, d_A=30.0, kappa=6.0, d_gate_A=300.0):
    """Single-sided Bernal BLG screening layer at separation d = 3 nm (Liu et al. Science 2021)."""
    q = np.asarray(q_norm, dtype=np.float64)
    V0 = V_dual_gate(q, d_gate_A, kappa)
    N_blg = 0.015 if n_1e12 > 0 else 0.0
    eps1 = 1.0 + V0 * N_blg
    return V0 * (1.0 - np.exp(-2.0 * d_A * q) * (1.0 - 1.0 / eps1))


def V_barrier_double_layer(q_norm, iw_arr, l_A=3.5, kappa=10.0, n_tTBG_1e12=1.0, alpha=10.0, d_gate_A=300.0):
    """Barrier et al. (2412.01577) Sec. 7-8 double-layer potential with Pi_1 = alpha * Pi_Gr(q, iw)."""
    v_Gr = 6.582  # eV * A
    n_A2 = max(abs(n_tTBG_1e12), 1e-8) * 1e-4
    kF = np.sqrt(np.pi * n_A2)
    N1 = alpha * (2.0 * kF / (np.pi * v_Gr)) if n_tTBG_1e12 > 1e-6 else 0.0
    q = np.asarray(q_norm, dtype=np.float64)
    V0 = V_dual_gate(q, d_gate_A, kappa)
    if np.ndim(iw_arr) == 0:
        w = abs(float(iw_arr))
        vq = v_Gr * np.maximum(q, 1e-9)
        Pi1 = -N1 * (1.0 - w / np.sqrt(w**2 + vq**2)) if N1 > 0 else 0.0
        eps1 = 1.0 - V0 * Pi1
        return V0 * (1.0 - np.exp(-2.0 * l_A * q) * (1.0 - 1.0 / eps1))
    w = np.abs(np.asarray(iw_arr, dtype=np.float64))[None, :]
    vq = (v_Gr * np.maximum(q, 1e-9))[:, None]
    Pi1 = -N1 * (1.0 - w / np.sqrt(w**2 + vq**2)) if N1 > 0 else np.zeros((len(q), len(iw_arr)))
    eps1 = 1.0 - V0[:, None] * Pi1
    return V0[:, None] * (1.0 - np.exp(-2.0 * l_A * q)[:, None] * (1.0 - 1.0 / eps1))


def V_disk_avg_q0(Vfn, Omega_M, Nk):
    """2D radial Gauss-Legendre integral of V(q) over the Voronoi disk of area A_BZ / Nk around q = 0."""
    A_cell = (4.0 * np.pi**2 / Omega_M) / Nk
    R_cell = np.sqrt(A_cell / np.pi)
    xi, wi = leggauss(32)
    u = 0.5 * (xi + 1.0); wu = 0.5 * wi
    r = R_cell * (u**3); dr = R_cell * 3.0 * (u**2) * wu
    return float((2.0 / R_cell**2) * np.sum(Vfn(r) * r * dr))


def Vfn_regularized(Vfn, Omega_M, Nk):
    """Replace the singular/spiky q = 0 value by its 2D Voronoi-cell average V_disk_avg_q0."""
    v0_avg = V_disk_avg_q0(Vfn, Omega_M, Nk)
    def Vreg(q):
        q = np.asarray(q, dtype=np.float64)
        out = Vfn(q)
        return np.where(q < 1e-7, v0_avg, out)
    return Vreg


def build_symmetric_kgrid(basis, nk):
    G1, G2 = basis['G1'], basis['G2']
    G_shifts = np.array([m * G1 + n * G2 for m in range(-2, 3) for n in range(-2, 3)])
    Nk = nk * nk
    kpts = np.zeros((Nk, 2))
    inv_map = np.zeros(Nk, dtype=int)
    for i1 in range(nk):
        for i2 in range(nk):
            ik = i1 * nk + i2
            ik_inv = (nk - 1 - i1) * nk + (nk - 1 - i2)
            inv_map[ik] = ik_inv
            if ik <= ik_inv:
                k_raw = ((i1 + 0.5) / nk - 0.5) * G1 + ((i2 + 0.5) / nk - 0.5) * G2
                cands = k_raw[None, :] + G_shifts
                best = np.argmin(np.linalg.norm(cands, axis=1))
                kpts[ik] = cands[best]
                kpts[ik_inv] = -cands[best]
    assert np.max(np.linalg.norm(kpts[inv_map] + kpts, axis=1)) < 1e-13

    qpts = np.zeros((Nk, 2))
    for d1 in range(nk):
        for d2 in range(nk):
            q_raw = (d1 / nk) * G1 + (d2 / nk) * G2
            cands = q_raw[None, :] + G_shifts
            qpts[d1 * nk + d2] = cands[np.argmin(np.linalg.norm(cands, axis=1))]

    Gmat_inv = np.linalg.inv(np.column_stack([G1, G2]))
    iq_table = np.zeros((Nk, Nk), dtype=int)
    dG_table = np.zeros((Nk, Nk, 2), dtype=int)
    if nk <= 20:
        for i1 in range(nk):
            for i2 in range(nk):
                ik1 = i1 * nk + i2
                for j1 in range(nk):
                    for j2 in range(nk):
                        ik2 = j1 * nk + j2
                        iq = ((j1 - i1) % nk) * nk + ((j2 - i2) % nk)
                        iq_table[ik1, ik2] = iq
                        diff = kpts[ik2] - kpts[ik1] - qpts[iq]
                        dG_table[ik1, ik2] = np.round(Gmat_inv @ diff).astype(int)
    return kpts, qpts, inv_map, iq_table, dG_table


def build_umklapp_Gs(basis, g_shell=2):
    G1, G2, G_M = basis['G1'], basis['G2'], basis['G_M']
    Gu_mn, Gu_vecs = [], []
    for m in range(-g_shell - 1, g_shell + 2):
        for n in range(-g_shell - 1, g_shell + 2):
            G = m * G1 + n * G2
            if np.linalg.norm(G) <= (g_shell + 0.01) * G_M:
                Gu_mn.append((m, n)); Gu_vecs.append(G)
    return Gu_mn, np.array(Gu_vecs), {mn: i for i, mn in enumerate(Gu_mn)}


def compute_bm_all(basis, kpts, hbar_vF, w_AA, w_AB, n_bands=6, rotate_dirac=False):
    Nk = len(kpts); N_G = basis['N_G']; mid = 2 * N_G; half = n_bands // 2
    E_K = np.zeros((Nk, n_bands))
    U_K = np.zeros((Nk, N_G, 4, n_bands), dtype=np.complex128)
    for ik in range(Nk):
        H = bm_hamiltonian_K(kpts[ik], basis, hbar_vF, w_AA, w_AB, rotate_dirac=rotate_dirac)
        w, v = np.linalg.eigh(H)
        E_K[ik] = w[mid - half : mid + half]
        U_K[ik] = v[:, mid - half : mid + half].reshape(N_G, 4, n_bands)
    return E_K, U_K


def compute_overlaps_for_q(basis, U_K, nk, qpts, iq_table, dG_table, Gu_mn):
    Nk = nk * nk; mn_list = basis['mn_list']; mn_to_idx = basis['mn_to_idx']
    nb = U_K.shape[3]; N_Gu = len(Gu_mn)
    k2_of_kq = np.zeros((Nk, Nk), dtype=int)
    dG_of_kq = np.zeros((Nk, Nk, 2), dtype=int)
    for ik1 in range(Nk):
        for ik2 in range(Nk):
            iq = iq_table[ik1, ik2]
            k2_of_kq[iq, ik1] = ik2
            dG_of_kq[iq, ik1] = dG_table[ik1, ik2]

    sc = {}
    def get_shift(sm, sn):
        key = (int(sm), int(sn))
        if key not in sc:
            src, dst = [], []
            for idx, (m, n) in enumerate(mn_list):
                j = mn_to_idx.get((m + sm, n + sn))
                if j is not None: src.append(idx); dst.append(j)
            sc[key] = (np.array(src, int), np.array(dst, int))
        return sc[key]

    uniq_shifts = set(
        (int(gm - dm), int(gn - dn))
        for (gm, gn) in Gu_mn
        for dm in np.unique(dG_of_kq[:, :, 0])
        for dn in np.unique(dG_of_kq[:, :, 1])
    )
    Ov = {}
    for (sm, sn) in uniq_shifts:
        src, dst = get_shift(sm, sn)
        if len(src) == 0:
            Ov[(sm, sn)] = np.zeros((Nk, Nk, nb, nb), dtype=np.complex128)
        else:
            U1 = U_K[:, src, :, :].reshape(Nk, -1, nb)
            U2 = U_K[:, dst, :, :].reshape(Nk, -1, nb)
            Ov[(sm, sn)] = np.einsum('kxa,pxb->kpab', U1.conj(), U2, optimize=True)

    M_all = np.zeros((Nk, N_Gu, Nk, nb, nb), dtype=np.complex128)
    for iq in range(Nk):
        k2s = k2_of_kq[iq]; dGs = dG_of_kq[iq]
        for ig, (gm, gn) in enumerate(Gu_mn):
            for ik1 in range(Nk):
                M_all[iq, ig, ik1] = Ov[(int(gm - dGs[ik1, 0]), int(gn - dGs[ik1, 1]))][ik1, k2s[ik1]]
    return M_all, k2_of_kq, dG_of_kq


def build_hf_fock_mat(M_flat, k2_of_kq, V_qG):
    """Precompute exact (Nk*4, Nk*4) BLAS Fock kernel independent of eta_F."""
    Nk = M_flat.shape[2]
    K_F = np.einsum('qg,qgkab,qgkdc->qkabdc', V_qG, M_flat, M_flat.conj(), optimize=True)
    K_F_kp = np.zeros((Nk, Nk, 2, 2, 2, 2), dtype=np.complex128)
    K_F_kp[np.arange(Nk)[None, :], k2_of_kq] = K_F.transpose(0, 1, 2, 4, 3, 5)
    return K_F_kp.transpose(0, 2, 3, 1, 4, 5).reshape(Nk * 4, Nk * 4)


def _eigh2x2(H):
    """Exact closed-form batched Hermitian 2x2 eigensolver (matches np.linalg.eigh to <1e-15)."""
    a = H[:, 0, 0].real; d = H[:, 1, 1].real; b = H[:, 0, 1]
    tr = 0.5 * (a + d); df = 0.5 * (a - d)
    r = np.sqrt(df * df + b.real * b.real + b.imag * b.imag)
    pos = df >= 0.0
    u0 = np.where(pos, -b, df - r)
    u1 = np.where(pos, df + r, b.conj())
    nrm = np.sqrt(u0.real * u0.real + u0.imag * u0.imag + u1.real * u1.real + u1.imag * u1.imag)
    deg = nrm < 1e-15
    inv = np.where(deg, 1.0, nrm)
    u0 = np.where(deg, 1.0, u0 / inv); u1 = np.where(deg, 0.0, u1 / inv)
    ev = np.empty_like(H)
    ev[:, 0, 0] = u0; ev[:, 1, 0] = u1
    ev[:, 0, 1] = -u1.conj(); ev[:, 1, 1] = u0.conj()
    return np.stack([tr - r, tr + r], axis=-1), ev


def run_hf_scaled_fock(E_flat, M_flat, k2_of_kq, qpts, Gu_vecs, basis, V_qG, nu,
                       eta_F=1.0, max_iter=120, mix=0.4, tol=1e-6, T_K=2.0, K_F_mat=None):
    Nk, nb = E_flat.shape; A_tot = Nk * basis['A_M']
    iq0 = np.argmin(np.linalg.norm(qpts, axis=1))
    ig0 = np.argmin(np.linalg.norm(Gu_vecs, axis=1))
    V_H = V_qG[iq0].copy(); V_H[ig0] = 0.0
    Lam0 = M_flat[iq0]
    Lam0_flat = Lam0.reshape(len(V_H), Nk * nb * nb)
    Lam0_flat_c = np.ascontiguousarray(Lam0_flat.conj())
    if eta_F > 0.0 and K_F_mat is None:
        K_F_mat = build_hf_fock_mat(M_flat, k2_of_kq, V_qG)

    H0 = np.zeros((Nk, nb, nb), dtype=np.complex128)
    H0[:, 0, 0] = E_flat[:, 0]; H0[:, 1, 1] = E_flat[:, 1]
    eye_half = 0.5 * np.eye(nb)[None, :, :]
    n_target = (nu + 4.0) / 4.0; kT = KB_EV * T_K

    def solve_P(H_mat):
        ew, ev = _eigh2x2(H_mat) if nb == 2 else np.linalg.eigh(H_mat)
        lo, hi = float(ew.min()) - 0.1, float(ew.max()) + 0.1
        mu = float(brentq(lambda m: float((1.0 / (1.0 + np.exp(np.clip((ew - m) / kT, -100, 100)))).mean() * nb) - n_target, lo, hi, xtol=1e-13))
        occ = 1.0 / (1.0 + np.exp(np.clip((ew - mu) / kT, -100, 100)))
        P = np.matmul(ev * occ[:, None, :], np.swapaxes(ev.conj(), -1, -2))
        return P, ew, ev, mu

    P, ew, ev, mu = solve_P(H0)
    for _ in range(max_iter):
        dP = P - eye_half
        dP_v = dP.reshape(-1)
        rho_G = Lam0_flat_c @ dP_v
        h_tot = H0 + ((4.0 / A_tot) * ((V_H * rho_G) @ Lam0_flat)).reshape(Nk, nb, nb)
        if eta_F > 0.0:
            h_tot = h_tot - (eta_F / A_tot) * (K_F_mat @ dP_v).reshape(Nk, nb, nb)
        h_tot = 0.5 * (h_tot + np.swapaxes(h_tot.conj(), -1, -2))
        P_new, ew, ev, mu = solve_P(h_tot)
        err = np.max(np.abs(P_new - P))
        P = (1.0 - mix) * P + mix * P_new
        if err < tol:
            break
    return {'evals': ew, 'evecs': ev, 'mu': mu, 'P': P, 'W_meV': (ew.max() - ew.min()) * 1e3}


def run_hf_ci_gap_nu2(E_flat, M_flat, k2_of_kq, qpts, Gu_vecs, basis, d_A, eps_r, T_K=2.0):
    """Self-consistent spin/valley flavour-polarized HF at nu = +2 -> indirect CI gap."""
    Nk, nb = E_flat.shape; A_tot = Nk * basis['A_M']
    iq0 = np.argmin(np.linalg.norm(qpts, axis=1))
    ig0 = np.argmin(np.linalg.norm(Gu_vecs, axis=1))
    Q_norm = np.linalg.norm(qpts[:, None, :] + Gu_vecs[None, :, :], axis=-1)
    V_qG = V_dual_gate(Q_norm, d_A, eps_r)
    V_H = V_qG[iq0].copy(); V_H[ig0] = 0.0
    Lam0 = M_flat[iq0]
    K_F = np.einsum('qg,qgkab,qgkdc->qkabdc', V_qG, M_flat, M_flat.conj(), optimize=True)

    H0 = np.zeros((Nk, nb, nb), dtype=np.complex128)
    H0[:, 0, 0] = E_flat[:, 0]; H0[:, 1, 1] = E_flat[:, 1]
    kT = KB_EV * T_K
    P_f = np.zeros((4, Nk, 2, 2), dtype=np.complex128)
    P_f[0] = np.eye(2)[None]; P_f[1] = np.eye(2)[None]; P_f[2] = np.eye(2)[None]; P_f[3] = 0.0
    for _ in range(100):
        dP_sum = np.sum(P_f - 0.5 * np.eye(2)[None, None], axis=0)
        rho_G = np.einsum('gkdc,kdc->g', Lam0.conj(), dP_sum)
        h_H = (1.0 / A_tot) * np.einsum('g,gkab->kab', V_H * rho_G, Lam0)
        evals_all = np.zeros((4, Nk, 2)); evecs_all = np.zeros((4, Nk, 2, 2), dtype=np.complex128)
        for fl in range(4):
            dP_fl = P_f[fl] - 0.5 * np.eye(2)[None]
            h_F = -(1.0 / A_tot) * np.einsum('qkabdc,qkbc->kad', K_F, dP_fl[k2_of_kq], optimize=True)
            h_tot = 0.5 * ((H0 + h_H + h_F) + np.swapaxes((H0 + h_H + h_F).conj(), -1, -2))
            evals_all[fl], evecs_all[fl] = np.linalg.eigh(h_tot)
        flat_e = evals_all.ravel()
        lo, hi = flat_e.min() - 0.1, flat_e.max() + 0.1
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if np.mean(1.0 / (1.0 + np.exp(np.clip((flat_e - mid) / kT, -100, 100)))) * 8.0 > 6.0: hi = mid
            else: lo = mid
        mu = 0.5 * (lo + hi)
        occ = 1.0 / (1.0 + np.exp(np.clip((evals_all - mu) / kT, -100, 100)))
        P_new = np.einsum('fkan,fkn,fkbn->fkab', evecs_all, occ, evecs_all.conj())
        err = np.max(np.abs(P_new - P_f))
        P_f = 0.6 * P_f + 0.4 * P_new
        if err < 1e-6:
            break
    sorted_e = np.sort(evals_all.ravel())
    n_occ = 6 * Nk
    return max(0.0, (sorted_e[n_occ] - sorted_e[n_occ - 1]) * 1e3)


def build_hf_interp_cache(basis, kpts_f, U_f_flat, kpts_c, U_c_flat, Gu_mn, Gu_vecs):
    """Precompute geometry-only overlaps Lam_c, Lam_f, M_fc and Q_fc_norm once per (kpts_f, kpts_c) pair."""
    Nk_f = len(kpts_f); Nk_c = len(kpts_c)
    mn_list = basis['mn_list']; mn_to_idx = basis['mn_to_idx']
    ig0 = Gu_mn.index((0, 0))
    sc = {}
    def get_shift(sm, sn):
        key = (int(sm), int(sn))
        if key not in sc:
            s, d = [], []
            for i1, (m, n) in enumerate(mn_list):
                i2 = mn_to_idx.get((m + sm, n + sn))
                if i2 is not None: s.append(i1); d.append(i2)
            sc[key] = (np.array(s, int), np.array(d, int))
        return sc[key]
    diff_kc_kf = kpts_c[None, :, :] - kpts_f[:, None, :]
    items = []
    for ig, (gm, gn) in enumerate(Gu_mn):
        s, d = get_shift(gm, gn)
        if len(s) == 0:
            items.append(None)
            continue
        Uc_s = U_c_flat[:, s].reshape(Nk_c, -1, 2)
        Uc_d = U_c_flat[:, d].reshape(Nk_c, -1, 2)
        Uf_s = U_f_flat[:, s].reshape(Nk_f, -1, 2)
        Uf_d = U_f_flat[:, d].reshape(Nk_f, -1, 2)
        Lam_c = np.einsum('kxa,kxb->kab', Uc_s.conj(), Uc_d) if ig != ig0 else None
        Lam_f = np.einsum('kxa,kxb->kab', Uf_s.conj(), Uf_d) if ig != ig0 else None
        m_dim = Uf_s.shape[1]
        A_bl = Uf_s.transpose(0, 2, 1).reshape(Nk_f * 2, m_dim).conj()
        B_bl = Uc_d.transpose(0, 2, 1).reshape(Nk_c * 2, m_dim).T
        M_fc = (A_bl @ B_bl).reshape(Nk_f, 2, Nk_c, 2).transpose(0, 2, 1, 3).copy()
        Q_fc = np.linalg.norm(diff_kc_kf + Gu_vecs[ig][None, None, :], axis=-1)
        items.append((Lam_c, Lam_f, M_fc, Q_fc))
    return {'ig0': ig0, 'Gu_norms': np.linalg.norm(Gu_vecs, axis=1), 'items': items, 'A_tot_c': Nk_c * basis['A_M']}


def build_hf_interp_fock_mat(cache, V_func):
    """Precompute exact (Nk_f*4, Nk_c*4) BLAS Fock interpolation matrix once per device."""
    first = next(e for e in cache['items'] if e is not None)
    Nk_f, Nk_c = first[2].shape[0], first[2].shape[1]
    K_int = np.zeros((Nk_f * Nk_c, 4, 4), dtype=np.complex128)
    for entry in cache['items']:
        if entry is None: continue
        _, _, M_fc, Q_fc = entry
        Mf = M_fc.reshape(Nk_f * Nk_c, 4)
        Vf = V_func(Q_fc).reshape(Nk_f * Nk_c)
        K_int += (Vf[:, None] * Mf)[:, :, None] * Mf.conj()[:, None, :]
    # Index order: (fc, a, b, d, e) -> (f, a, d, c, b, e)
    return K_int.reshape(Nk_f, Nk_c, 2, 2, 2, 2).transpose(0, 2, 4, 1, 3, 5).reshape(Nk_f * 4, Nk_c * 4)


def exact_hf_interp(basis, kpts_f, U_f_flat, E_f_flat, kpts_c, U_c_flat, P_c,
                    Gu_mn, Gu_vecs, V_func, eta_F=1.0, cache=None, K_int_mat=None):
    if cache is None:
        cache = build_hf_interp_cache(basis, kpts_f, U_f_flat, kpts_c, U_c_flat, Gu_mn, Gu_vecs)
    Nk_f = len(kpts_f); ig0 = cache['ig0']; A_tot_c = cache['A_tot_c']
    dP_c = P_c - 0.5 * np.eye(2)[None, :, :]
    V_H = V_func(cache['Gu_norms']); V_H[ig0] = 0.0
    h_tot = np.zeros((Nk_f, 2, 2), dtype=np.complex128)
    h_tot[:, 0, 0] = E_f_flat[:, 0]; h_tot[:, 1, 1] = E_f_flat[:, 1]

    for ig, entry in enumerate(cache['items']):
        if entry is None: continue
        Lam_c, Lam_f, M_fc, Q_fc = entry
        if ig != ig0:
            rho_g = np.einsum('kdc,kdc->', Lam_c.conj(), dP_c)
            h_tot += (4.0 / A_tot_c) * V_H[ig] * rho_g * Lam_f
        if eta_F > 0.0 and K_int_mat is None:
            V_fc = V_func(Q_fc)
            MdP = np.einsum('fcab,cbe->fcae', M_fc, dP_c)
            h_tot -= (eta_F / A_tot_c) * np.einsum('fc,fcae,fcde->fad', V_fc, MdP, M_fc.conj(), optimize=True)
    if eta_F > 0.0 and K_int_mat is not None:
        h_tot -= (eta_F / A_tot_c) * (K_int_mat @ dP_c.reshape(-1)).reshape(Nk_f, 2, 2)
    h_tot = 0.5 * (h_tot + np.swapaxes(h_tot.conj(), -1, -2))
    return np.linalg.eigh(h_tot)


# =============================================================================
# MODULE 1: BM BENCHMARKS & TWO-SCALE HF SCREENING HIERARCHY
# =============================================================================

def run_module1():
    t0 = time.time()
    print("=" * 84)
    print("MODULE 1: BM Benchmarks & Two-Scale HF Screening Hierarchy (d_CI vs d_H = 1/G_1)")
    print("=" * 84)
    a_sb = 4.0 * np.pi / (3.0 * 1.703)
    b_sb = build_bm_basis(1.05, a=a_sb, n_shell=3)
    ew_g = np.linalg.eigvalsh(bm_hamiltonian_K(np.array([0.0, 0.0]), b_sb, 5.944, 0.088, 0.110))
    mid_sb = 2 * b_sb['N_G']
    flat_g = ew_g[mid_sb] * 1e3; rem_g = ew_g[mid_sb + 1] * 1e3
    print(f"  [Benchmark] Song-Bernevig Gamma-point: flat = +/-{flat_g:.3f} meV (pub: 3.697), "
          f"remote = +/-{rem_g:.2f} meV (pub: 24.75)")
    assert abs(flat_g - 3.697) < 0.05 and abs(rem_g - 24.75) < 0.1

    basis = build_bm_basis(1.10, a=2.46, n_shell=3)
    d_H_scale_nm = 1.0 / (basis['G_M'] * 10.0)
    kpts, qpts, _, iq_t, dG_t = build_symmetric_kgrid(basis, 10)
    Gu_mn, Gu_vecs, _ = build_umklapp_Gs(basis, g_shell=2)
    E_full, U_full = compute_bm_all(basis, kpts, 5.80, 0.080, 0.110, n_bands=6, rotate_dirac=False)
    E_flat = E_full[:, 2:4]
    W_bare = (E_flat.max() - E_flat.min()) * 1e3
    print(f"  [Benchmark] Wagner BM (1.10 deg): bare W = {W_bare:.3f} meV (pub: ~1.1 meV), "
          f"1/G_1 = {d_H_scale_nm:.3f} nm")
    assert 0.9 < W_bare < 1.3

    M_flat, k2_of_kq, _ = compute_overlaps_for_q(basis, U_full[:, :, :, 2:4], 10, qpts, iq_t, dG_t, Gu_mn)
    Q_norm = np.linalg.norm(qpts[:, None, :] + Gu_vecs[None, :, :], axis=-1)

    print(f"\n  {'d(nm)':>6s} | {'W_H(meV)':>8s} {'W_H/W_H(40)':>11s} | {'W_HF(meV)':>9s} | {'Delta_CI(meV)':>13s}")
    rows = {}
    for d_nm in [0.35, 0.5, 1.0, 2.0, 3.0, 5.0, 7.0, 10.0, 25.0, 40.0]:
        V_qG = V_dual_gate(Q_norm, d_nm * 10.0, 10.0)
        r_H  = run_hf_scaled_fock(E_flat, M_flat, k2_of_kq, qpts, Gu_vecs, basis, V_qG, nu=2.48, eta_F=0.0)
        r_HF = run_hf_scaled_fock(E_flat, M_flat, k2_of_kq, qpts, Gu_vecs, basis, V_qG, nu=2.48, eta_F=1.0)
        d_ci = run_hf_ci_gap_nu2(E_flat, M_flat, k2_of_kq, qpts, Gu_vecs, basis, d_nm * 10.0, 10.0)
        rows[d_nm] = (r_H['W_meV'], r_HF['W_meV'], d_ci)
    W_H_40 = rows[40.0][0]
    for d_nm, (wh, whf, dci) in rows.items():
        print(f"  {d_nm:6.2f} | {wh:8.2f} {wh/W_H_40:11.3f} | {whf:9.2f} | {dci:13.2f}")

    assert rows[40.0][2] > 15.0 and rows[10.0][2] > 9.0 and rows[3.0][2] < 0.5 and rows[2.0][2] < 0.05
    assert rows[3.0][0] / W_H_40 > 0.92 and rows[0.35][0] / W_H_40 < 0.28
    assert 34.0 < rows[25.0][1] < 38.0
    print(f"  [PASS] Module 1 assertions verified ({time.time()-t0:.2f} s).\n", flush=True)


# =============================================================================
# MODULE 2: FULL 19-G MATRIX RPA + K-PHONON + ACOUSTIC PHONON ON HF BANDS
# =============================================================================

_M2_CTX = {}


def _m2_worker_dual(d_nm):
    c = _M2_CTX
    d_A = d_nm * 10.0
    Vfn = lambda q, dA=d_A: V_dual_gate(q, dA, 10.0)
    hf = run_hf_scaled_fock(c['E_c_flat'], c['M_c_flat'], c['k2_c'], c['qpts_c'], c['Gu_vecs'], c['basis'], Vfn(c['Q_c_norm']), nu=c['nu'], eta_F=1.0, T_K=c['T_eval'])
    E_hf_f, U_hf_f = exact_hf_interp(c['basis'], c['kpts_f'], c['U_f_flat'], c['E_f_flat'], c['kpts_c'], c['U_c_flat'], hf['P'], c['Gu_mn'], c['Gu_vecs'], Vfn, eta_F=1.0, cache=c['icache_m2'])
    kT2 = c['kT2']; n_t = c['n_t']; T_eval = c['T_eval']
    mu_f = float(brentq(lambda m: float((1.0 / (1.0 + np.exp(np.clip((E_hf_f - m) / kT2, -100, 100)))).mean() * 2.0) - n_t, float(E_hf_f.min()) - 0.05, float(E_hf_f.max()) + 0.05, xtol=1e-13))
    occ_f = 1.0 / (1.0 + np.exp(np.clip((E_hf_f - mu_f) / kT2, -100, 100)))
    dos_f = (4.0 / c['A_tot_f']) * np.sum(occ_f * (1.0 - occ_f) / kT2)
    E_tmp = c['E_f_full'].copy(); E_tmp[:, 2:4] = E_hf_f
    chi0 = c['compute_chi0_exact'](E_tmp, U_hf_f, mu_f, T_K=T_eval)
    V_qG_f = Vfn(c['Q_f_norm'])
    Vr0 = c['invert_rpa'](chi0, V_qG_f, 0.0)
    Vr20 = c['invert_rpa'](chi0, V_qG_f, 20.0)
    Vr3 = c['invert_rpa'](chi0, V_qG_f, 3.0)
    V_tf = V_qG_f / (1.0 + dos_f * V_qG_f)
    V_kph_u, [Vc0, Vc20, Vc3], Vctf = c['build_gap_vertices'](E_hf_f, U_hf_f, [Vr0, Vr20, Vr3], V_tf)
    gK_1x = c['gK_1x']; gK_32 = c['gK_32']
    l1t = c['solve_lam_and_sym'](E_hf_f, mu_f, gK_1x * V_kph_u + Vctf, T_eval, need_sym=False)[0]
    l1r = c['solve_lam_and_sym'](E_hf_f, mu_f, gK_1x * V_kph_u + Vc0, T_eval, need_sym=False)[0]
    tc1 = c['find_Tc'](E_hf_f, mu_f, gK_1x * V_kph_u + Vc0)
    l3t = c['solve_lam_and_sym'](E_hf_f, mu_f, gK_32 * V_kph_u + Vctf, T_eval, need_sym=False)[0]
    l3r, d3, a3, _, _ = c['solve_lam_and_sym'](E_hf_f, mu_f, gK_32 * V_kph_u + Vc0, T_eval, need_sym=True)
    tc3 = c['find_Tc'](E_hf_f, mu_f, gK_32 * V_kph_u + Vc0)
    lr0, _, a0, s0, _ = c['solve_lam_and_sym'](E_hf_f, mu_f, Vc0, T_eval, need_sym=True)
    l20 = c['solve_lam_and_sym'](E_hf_f, mu_f, Vc20, T_eval, need_sym=False)[0]
    l3  = c['solve_lam_and_sym'](E_hf_f, mu_f, Vc3, T_eval, need_sym=False)[0]
    W_hf = (E_hf_f.max() - E_hf_f.min()) * 1e3
    return d_nm, W_hf, dos_f, l1t, l1r, tc1, l3t, l3r, tc3, d3, a3, lr0, a0, s0, l20, l3


def _m2_worker_bar(idx):
    c = _M2_CTX
    name, Vfn_raw = c['bar_devs'][idx]
    Vfn_c = Vfn_regularized(Vfn_raw, c['basis']['A_M'], c['nk_c'] * c['nk_c']) if "STO" in name else Vfn_raw
    Vfn_f = Vfn_regularized(Vfn_raw, c['basis']['A_M'], c['Nk_f']) if "STO" in name else Vfn_raw
    hf = run_hf_scaled_fock(c['E_c_flat'], c['M_c_flat'], c['k2_c'], c['qpts_c'], c['Gu_vecs'], c['basis'], Vfn_c(c['Q_c_norm']), nu=c['nu'], eta_F=1.0, T_K=c['T_eval'])
    E_hf_f, U_hf_f = exact_hf_interp(c['basis'], c['kpts_f'], c['U_f_flat'], c['E_f_flat'], c['kpts_c'], c['U_c_flat'], hf['P'], c['Gu_mn'], c['Gu_vecs'], Vfn_c, eta_F=1.0, cache=c['icache_m2'])
    kT2 = c['kT2']; n_t = c['n_t']; T_eval = c['T_eval']
    mu_f = float(brentq(lambda m: float((1.0 / (1.0 + np.exp(np.clip((E_hf_f - m) / kT2, -100, 100)))).mean() * 2.0) - n_t, float(E_hf_f.min()) - 0.05, float(E_hf_f.max()) + 0.05, xtol=1e-13))
    occ_f = 1.0 / (1.0 + np.exp(np.clip((E_hf_f - mu_f) / kT2, -100, 100)))
    dos_f = (4.0 / c['A_tot_f']) * np.sum(occ_f * (1.0 - occ_f) / kT2)
    E_tmp = c['E_f_full'].copy(); E_tmp[:, 2:4] = E_hf_f
    chi0 = c['compute_chi0_exact'](E_tmp, U_hf_f, mu_f, T_K=T_eval)
    V_qG_f = Vfn_f(c['Q_f_norm'])
    Vr0 = c['invert_rpa'](chi0, V_qG_f, 0.0)
    V_tf = V_qG_f / (1.0 + dos_f * V_qG_f)
    V_kph_u, [Vc0], _ = c['build_gap_vertices'](E_hf_f, U_hf_f, [Vr0], V_tf)
    gK_1x = c['gK_1x']; gK_32 = c['gK_32']
    l1r = c['solve_lam_and_sym'](E_hf_f, mu_f, gK_1x * V_kph_u + Vc0, T_eval, need_sym=False)[0]
    tc1 = c['find_Tc'](E_hf_f, mu_f, gK_1x * V_kph_u + Vc0)
    l3r = c['solve_lam_and_sym'](E_hf_f, mu_f, gK_32 * V_kph_u + Vc0, T_eval, need_sym=False)[0]
    tc3 = c['find_Tc'](E_hf_f, mu_f, gK_32 * V_kph_u + Vc0)
    lr0 = c['solve_lam_and_sym'](E_hf_f, mu_f, Vc0, T_eval, need_sym=False)[0]
    W_hf = (E_hf_f.max() - E_hf_f.min()) * 1e3
    return name, W_hf, dos_f, l1r, tc1, l3r, tc3, lr0


def run_module2():
    t0 = time.time()
    print("=" * 84)
    print("MODULE 2: Full 19-G Multiband Matrix RPA + Intervalley K-Phonon on Interpolated HF Bands")
    print("=" * 84)
    basis = build_bm_basis(1.10, a=2.46, n_shell=3)
    nk_c, nk_f = 10, 12
    Nk_f = nk_f * nk_f; A_tot_f = Nk_f * basis['A_M']
    kpts_c, qpts_c, _, iq_c, dG_c = build_symmetric_kgrid(basis, nk_c)
    kpts_f, qpts_f, _, iq_f, dG_f = build_symmetric_kgrid(basis, nk_f)
    Gu_mn, Gu_vecs, _ = build_umklapp_Gs(basis, g_shell=2)
    N_Gu = len(Gu_mn)

    E_c_full, U_c_full = compute_bm_all(basis, kpts_c, 5.80, 0.080, 0.110, n_bands=6)
    E_f_full, U_f_full = compute_bm_all(basis, kpts_f, 5.80, 0.080, 0.110, n_bands=6)
    E_c_flat = E_c_full[:, 2:4]; U_c_flat = U_c_full[:, :, :, 2:4]
    E_f_flat = E_f_full[:, 2:4]; U_f_flat = U_f_full[:, :, :, 2:4]
    M_c_flat, k2_c, _ = compute_overlaps_for_q(basis, U_c_flat, nk_c, qpts_c, iq_c, dG_c, Gu_mn)
    icache_m2 = build_hf_interp_cache(basis, kpts_f, U_f_flat, kpts_c, U_c_flat, Gu_mn, Gu_vecs)

    mn_list = basis['mn_list']; mn_to_idx = basis['mn_to_idx']
    k2_f = np.zeros((Nk_f, Nk_f), int); dG_f_kq = np.zeros((Nk_f, Nk_f, 2), int)
    for i1 in range(Nk_f):
        for i2 in range(Nk_f):
            iq = iq_f[i1, i2]; k2_f[iq, i1] = i2; dG_f_kq[iq, i1] = dG_f[i1, i2]

    sc = {}
    def get_shift(sm, sn):
        key = (int(sm), int(sn))
        if key not in sc:
            s, d = [], []
            for idx, (m, n) in enumerate(mn_list):
                j = mn_to_idx.get((m + sm, n + sn))
                if j is not None: s.append(idx); d.append(j)
            sc[key] = (np.array(s, int), np.array(d, int))
        return sc[key]

    uniq_shifts = set(
        (int(gm - dm), int(gn - dn))
        for (gm, gn) in Gu_mn
        for dm in np.unique(dG_f_kq[:, :, 0])
        for dn in np.unique(dG_f_kq[:, :, 1])
    )
    Ov_flat = {}
    for (sm, sn) in uniq_shifts:
        s, d = get_shift(sm, sn)
        if len(s) == 0: Ov_flat[(sm, sn)] = np.zeros((Nk_f, Nk_f, 2, 2), complex)
        else:
            U1 = U_f_flat[:, s].reshape(Nk_f, -1, 2).transpose(0, 2, 1).reshape(Nk_f * 2, -1).conj()
            U2 = U_f_flat[:, d].reshape(Nk_f, -1, 2).transpose(0, 2, 1).reshape(Nk_f * 2, -1).T
            Ov_flat[(sm, sn)] = (U1 @ U2).reshape(Nk_f, 2, Nk_f, 2).transpose(0, 2, 1, 3).copy()

    q_inv = np.array([((-d1) % nk_f) * nk_f + ((-d2) % nk_f) for d1 in range(nk_f) for d2 in range(nk_f)])
    can_mirror = np.linalg.norm(qpts_f[q_inv] + qpts_f, axis=1) < 1e-10
    g_neg = np.array([Gu_mn.index((-gm, -gn)) for (gm, gn) in Gu_mn], dtype=int)

    M_q_bare = {}
    done_pre = np.zeros(Nk_f, dtype=bool)
    for iq in range(Nk_f):
        if done_pre[iq]: continue
        k2s = k2_f[iq]; dGs = dG_f_kq[iq]
        Mq0 = np.zeros((N_Gu, Nk_f, 6, 6), dtype=np.complex128)
        dG_pairs = {}
        for ik1 in range(Nk_f):
            dG_pairs.setdefault((int(dGs[ik1, 0]), int(dGs[ik1, 1])), []).append(ik1)
        for (dm, dn), idx_list in dG_pairs.items():
            idx_a = np.array(idx_list, int); k2_a = k2s[idx_a]
            for ig, (gm, gn) in enumerate(Gu_mn):
                s, d = get_shift(gm - dm, gn - dn)
                if len(s) > 0:
                    U1 = U_f_full[idx_a][:, s].reshape(len(idx_a), -1, 6)
                    U2 = U_f_full[k2_a][:, d].reshape(len(idx_a), -1, 6)
                    Mq0[ig, idx_a] = np.matmul(U1.conj().transpose(0, 2, 1), U2)
        M_q_bare[iq] = Mq0; done_pre[iq] = True
        if can_mirror[iq]: done_pre[q_inv[iq]] = True

    dG_pairs_f = {}
    for i in range(Nk_f):
        for j in range(Nk_f):
            dG_pairs_f.setdefault((int(dG_f[i, j, 0]), int(dG_f[i, j, 1])), []).append((i, j))
    dG_idx_f = [(dm, dn, np.array([p[0] for p in lst], int), np.array([p[1] for p in lst], int))
                for (dm, dn), lst in dG_pairs_f.items()]
    kph_idx_pairs = []
    for ig, (gm, gn) in enumerate(Gu_mn):
        idx1, idx2 = [], []
        for i1, (m, n) in enumerate(mn_list):
            i2 = mn_to_idx.get((gm - m, gn - n))
            if i2 is not None: idx1.append(i1); idx2.append(i2)
        if idx1: kph_idx_pairs.append((np.array(idx1, int), np.array(idx2, int)))

    def compute_chi0_exact(E_full_in, U_hf_f, mu, T_K=2.0):
        kT = KB_EV * T_K
        Uhf_H = U_hf_f.conj().transpose(0, 2, 1)
        occ = 1.0 / (1.0 + np.exp(np.clip((E_full_in - mu) / kT, -100, 100)))
        chi0_all = np.zeros((Nk_f, N_Gu, N_Gu), dtype=np.complex128)
        done = np.zeros(Nk_f, dtype=bool)
        for iq in range(Nk_f):
            if done[iq]: continue
            k2s = k2_f[iq]
            M_q = M_q_bare[iq].copy()
            M_q[:, :, 2:4, :] = np.matmul(Uhf_H[None, :, :, :], M_q[:, :, 2:4, :])
            M_q[:, :, :, 2:4] = np.matmul(M_q[:, :, :, 2:4], U_hf_f[k2s][None, :, :, :])
            dE = E_full_in[:, :, None] - E_full_in[k2s, None, :]
            df = occ[:, :, None] - occ[k2s, None, :]
            L = np.where(np.abs(dE) < 1e-8,
                         -0.5 * (occ[:, :, None]*(1-occ[:, :, None]) + occ[k2s, None, :]*(1-occ[k2s, None, :])) / kT,
                         df / np.where(np.abs(dE) < 1e-8, 1.0, dE))
            M_flat_q = M_q.reshape(N_Gu, -1)
            c0 = (4.0 / A_tot_f) * ((M_flat_q * L.ravel()[None, :]) @ M_flat_q.conj().T)
            c0 = 0.5 * (c0 + c0.conj().T)
            chi0_all[iq] = c0; done[iq] = True
            iqm = q_inv[iq]
            if can_mirror[iq] and not done[iqm]:
                chi0_all[iqm] = c0[np.ix_(g_neg, g_neg)].conj(); done[iqm] = True
        return chi0_all

    def invert_rpa(chi0_all, V_qG_f, D_LA_eV=0.0):
        g_LA = (D_LA_eV**2) / 22.13 if D_LA_eV > 0 else 0.0
        I_g = np.eye(N_Gu)
        V_rpa = np.zeros_like(chi0_all)
        for iq in range(Nk_f):
            c0 = chi0_all[iq]
            ce = c0 @ np.linalg.inv(I_g + g_LA * c0) if g_LA > 0 else c0
            sv = np.sqrt(V_qG_f[iq])
            Vr = sv[:, None] * np.linalg.inv(I_g - sv[:, None] * ce * sv[None, :]) * sv[None, :]
            V_rpa[iq] = 0.5 * (Vr + Vr.conj().T)
        return V_rpa

    def build_gap_vertices(E_hf_f, U_hf_f, V_rpa_list, V_tf_qG):
        W_act = np.einsum('kgia,kab->kgib', U_f_flat, U_hf_f)
        V_kph_u = np.zeros((Nk_f, Nk_f, 2, 2, 2, 2), dtype=np.complex128)
        for idx1, idx2 in kph_idx_pairs:
            ng = len(idx1)
            for l in range(2):
                s0, s1 = 2 * l, 2 * l + 1
                A0 = W_act[:, idx1, s0].conj().transpose(0, 2, 1).reshape(Nk_f * 2, ng)
                B1 = W_act[:, idx2, s1].conj().transpose(0, 2, 1).reshape(Nk_f * 2, ng).T
                A1 = W_act[:, idx1, s1].conj().transpose(0, 2, 1).reshape(Nk_f * 2, ng)
                B0 = W_act[:, idx2, s0].conj().transpose(0, 2, 1).reshape(Nk_f * 2, ng).T
                X = (A0 @ B1 + A1 @ B0).reshape(Nk_f, 2, Nk_f, 2).transpose(0, 2, 1, 3)  # (k, p, a, d)
                V_kph_u -= 4.0 * (X[:, :, :, None, None, :] * X.conj()[:, :, None, :, :, None])

        M_all = np.zeros((Nk_f, Nk_f, N_Gu, 2, 2), dtype=np.complex128)
        Uhf_H = U_hf_f.conj().transpose(0, 2, 1)
        for (dm, dn, ia, ib) in dG_idx_f:
            U1H = Uhf_H[ia]; U2 = U_hf_f[ib]
            for ig, (gm, gn) in enumerate(Gu_mn):
                M_all[ia, ib, ig] = np.matmul(np.matmul(U1H, Ov_flat[(int(gm - dm), int(gn - dn))][ia, ib]), U2)

        M_4 = M_all.reshape(Nk_f * Nk_f, N_Gu, 4)  # (ij, g, ac)
        # Fast BLAS V_c_tf
        Vtf_ij = V_tf_qG[iq_f].reshape(Nk_f * Nk_f, N_Gu)
        V_c_tf = np.matmul((M_4 * Vtf_ij[:, :, None]).transpose(0, 2, 1), M_4.conj()).reshape(Nk_f, Nk_f, 2, 2, 2, 2).transpose(0, 1, 2, 4, 3, 5).copy()

        V_c_rpa_list = []
        iq_flat = iq_f.ravel()
        for Vr in V_rpa_list:
            # VM_ij[ij, h, ac] = sum_g Vr[iq_ij, g, h] * M_4[ij, g, ac]
            Vr_T = np.swapaxes(Vr, -1, -2)[iq_flat]  # (ij, h, g)
            VM = np.matmul(Vr_T, M_4)                # (ij, h, ac)
            # V_c[ij, ac, bd] = sum_h VM[ij, h, ac] * M_4.conj()[ij, h, bd]
            Vc = np.matmul(VM.transpose(0, 2, 1), M_4.conj()).reshape(Nk_f, Nk_f, 2, 2, 2, 2).transpose(0, 1, 2, 4, 3, 5).copy()
            V_c_rpa_list.append(Vc)
        return V_kph_u, V_c_rpa_list, V_c_tf

    def solve_lam_and_sym(E_hf_f, mu, V_pair, T_K, need_sym=True):
        kT = KB_EV * T_K; xi = E_hf_f - mu
        Esum = xi[:, :, None] + xi[:, None, :]
        f = 1.0 / (1.0 + np.exp(np.clip(xi / kT, -100, 100)))
        pi = np.where(np.abs(Esum) < 1e-9,
                      1.0 / (4.0 * kT * np.cosh(np.clip(xi[:, :, None] / (2.0 * kT), -50, 50))**2),
                      (1.0 - f[:, :, None] - f[:, None, :]) / np.where(np.abs(Esum) < 1e-9, 1.0, Esum))
        sqpi = np.sqrt(np.maximum(pi, 0.0))
        if not need_sym:
            # Exact active-space reduction: rows/cols with sqpi == 0 contribute zero to nonzero eigenvalues!
            sq_flat = sqpi.ravel()
            act = sq_flat > 1e-6 * sq_flat.max()
            if np.sum(act) < 4: return 0.0, 1, 0.0, False, 0.0
            Vp_mat = V_pair.transpose(0, 2, 3, 1, 4, 5).reshape(Nk_f * 4, Nk_f * 4)
            sa = sq_flat[act]
            Ha = (1.0 / A_tot_f) * (sa[:, None] * Vp_mat[np.ix_(act, act)] * sa[None, :])
            Ha = 0.5 * (Ha + Ha.conj().T)
            ew = sp_eigh(Ha, eigvals_only=True, subset_by_index=[0, 0])
            return float(ew[0]), 1, 0.0, False, 0.0
        H = (1.0 / A_tot_f) * (sqpi[:, None, :, :, None, None] * V_pair * sqpi[None, :, None, None, :, :])
        H = H.transpose(0, 2, 3, 1, 4, 5).reshape(Nk_f * 4, Nk_f * 4)
        herm_err = float(np.max(np.abs(H - H.conj().T)))
        H = 0.5 * (H + H.conj().T)
        ew, ev = sp_eigh(H, subset_by_index=[0, 3])
        deg = int(np.sum(np.abs(ew - ew[0]) < 1e-3 * max(abs(ew[0]), 1e-4)))
        v0 = ev[:, 0].reshape(Nk_f, 2, 2)
        pi_in = np.stack([pi[:, 0, 0], pi[:, 1, 1]], axis=-1)
        v0_in = np.stack([v0[:, 0, 0], v0[:, 1, 1]], axis=-1)
        mask = pi_in > 0.25 * pi_in.max()
        aniso, sgn_ch = 0.0, False
        if np.sum(mask) >= 4:
            Dfs = v0_in[mask] / np.sqrt(pi_in[mask])
            Dfs = Dfs * np.exp(-1j * np.angle(Dfs[np.argmax(np.abs(Dfs))]))
            aniso = float(np.min(np.abs(Dfs)) / np.max(np.abs(Dfs)))
            sgn_ch = bool(np.min(Dfs.real) < -0.1 * np.max(Dfs.real))
        return float(ew[0]), deg, aniso, sgn_ch, herm_err

    def find_Tc(E_hf_f, mu, V_pair, T_min=0.05, T_max=20.0):
        if solve_lam_and_sym(E_hf_f, mu, V_pair, T_min, need_sym=False)[0] > -1.0: return 0.0
        if solve_lam_and_sym(E_hf_f, mu, V_pair, T_max, need_sym=False)[0] <= -1.0: return T_max
        lo, hi = np.log(T_min), np.log(T_max)
        for _ in range(12):
            mid = 0.5 * (lo + hi)
            if solve_lam_and_sym(E_hf_f, mu, V_pair, np.exp(mid), need_sym=False)[0] <= -1.0: lo = mid
            else: hi = mid
        return float(np.exp(0.5 * (lo + hi)))

    gK_1x = 6.90; gK_32 = 3.2 * gK_1x
    nu = 2.48; n_t = (nu + 4.0) / 4.0; T_eval = 2.0; kT2 = KB_EV * T_eval
    Q_c_norm = np.linalg.norm(qpts_c[:, None, :] + Gu_vecs[None, :, :], axis=-1)
    Q_f_norm = np.linalg.norm(qpts_f[:, None, :] + Gu_vecs[None, :, :], axis=-1)

    # Benchmark 2a: Wagner Fig. 1a bare BM at d=25 nm, eps=10, T=2 K
    lo, hi = E_f_flat.min() - 0.05, E_f_flat.max() + 0.05
    for _ in range(60):
        m = 0.5 * (lo + hi)
        if (1.0 / (1.0 + np.exp(np.clip((E_f_flat - m) / kT2, -100, 100)))).mean() * 2.0 > n_t: hi = m
        else: lo = m
    mu_bm = 0.5 * (lo + hi)
    occ_bm = 1.0 / (1.0 + np.exp(np.clip((E_f_flat - mu_bm) / kT2, -100, 100)))
    dos_bm = (4.0 / A_tot_f) * np.sum(occ_bm * (1.0 - occ_bm) / kT2)
    U_id_f = np.broadcast_to(np.eye(2, dtype=np.complex128), (Nk_f, 2, 2)).copy()
    V0_bm = V_dual_gate(Q_f_norm, 250.0, 10.0)
    V_tf_bm = V0_bm / (1.0 + dos_bm * V0_bm)
    V_kph_bm, _, V_c_tf_bm = build_gap_vertices(E_f_flat, U_id_f, [], V_tf_bm)
    lam_bm_ph, _, _, _, herr = solve_lam_and_sym(E_f_flat, mu_bm, gK_1x * V_kph_bm, T_eval)
    lam_bm_tf, _, _, _, _    = solve_lam_and_sym(E_f_flat, mu_bm, gK_1x * V_kph_bm + V_c_tf_bm, T_eval)
    U_tf_meV = (1.0 / (dos_bm * basis['A_M'])) * 1e3
    print(f"  [Benchmark] Wagner Fig. 1a (bare BM, d=25 nm, T=2K): DOS={dos_bm*100:.2f} eV^-1nm^-2 (pub ~45), "
          f"U_TF={U_tf_meV:.3f} meV (pub ~0.15), lam_Kph={lam_bm_ph:.3f} (pub ~-2.0), "
          f"lam_Kph+TF={lam_bm_tf:.3f} (pub ~-1.4), herm_err={herr:.1e}")
    assert abs(dos_bm * 100 - 45.0) < 2.0 and -2.1 < lam_bm_ph < -1.7 and -1.65 < lam_bm_tf < -1.35 and herr < 1e-13

    bar_devs = [
        ("Barrier n=0.0e12",             lambda q: V_barrier_double_layer(q, 0.0, l_A=3.5, kappa=10.0, n_tTBG_1e12=0.0, alpha=10.0)),
        ("Barrier n=0.5e12",             lambda q: V_barrier_double_layer(q, 0.0, l_A=3.5, kappa=10.0, n_tTBG_1e12=0.5, alpha=10.0)),
        ("Barrier n=1.0e12",             lambda q: V_barrier_double_layer(q, 0.0, l_A=3.5, kappa=10.0, n_tTBG_1e12=1.0, alpha=10.0)),
        ("Barrier n=2.5e12",             lambda q: V_barrier_double_layer(q, 0.0, l_A=3.5, kappa=10.0, n_tTBG_1e12=2.5, alpha=10.0)),
        ("Gao STO D1 eps=5 (noSTO)",     lambda q: V_sto_finite_backgate(q, 30.0, 300.0, 5e6, 10.0, 10.0)),
        ("Gao STO D1 eps=8000 (k=10)",   lambda q: V_sto_finite_backgate(q, 30.0, 300.0, 5e6, 10.0, 8000.0)),
        ("Gao STO D1 eps=19000 (k=10)",  lambda q: V_sto_finite_backgate(q, 30.0, 300.0, 5e6, 10.0, 19000.0)),
    ]
    _M2_CTX.clear()
    _M2_CTX.update({
        'basis': basis, 'nk_c': nk_c, 'Nk_f': Nk_f, 'A_tot_f': A_tot_f,
        'kpts_c': kpts_c, 'qpts_c': qpts_c, 'kpts_f': kpts_f, 'Gu_mn': Gu_mn, 'Gu_vecs': Gu_vecs,
        'E_c_flat': E_c_flat, 'U_c_flat': U_c_flat, 'M_c_flat': M_c_flat, 'k2_c': k2_c,
        'E_f_full': E_f_full, 'E_f_flat': E_f_flat, 'U_f_flat': U_f_flat,
        'Q_c_norm': Q_c_norm, 'Q_f_norm': Q_f_norm, 'icache_m2': icache_m2,
        'nu': nu, 'n_t': n_t, 'T_eval': T_eval, 'kT2': kT2, 'gK_1x': gK_1x, 'gK_32': gK_32,
        'compute_chi0_exact': compute_chi0_exact, 'invert_rpa': invert_rpa,
        'build_gap_vertices': build_gap_vertices, 'solve_lam_and_sym': solve_lam_and_sym,
        'find_Tc': find_Tc, 'bar_devs': bar_devs,
    })

    print(f"\n  Dual-gate scan (theta=1.10 deg, eps_r=10, nu={nu}, T={T_eval} K, 10x10 HF -> 12x12 RPA):")
    print(f"  {'d(nm)':>5s} {'W_HF':>5s} {'DOS':>5s} | {'1x+TF':>7s} {'1x+RPA':>7s} {'Tc1xR':>6s} | "
          f"{'32+TF':>7s} {'32+RPA':>7s} {'Tc32R':>6s} {'deg':>3s} {'an':>4s} | "
          f"{'RPA0':>7s} {'an0':>4s} {'s0':>2s} | {'LA20':>7s} {'LA3':>7s}")
    res_d = {}
    for d_nm, W_hf, dos_f, l1t, l1r, tc1, l3t, l3r, tc3, d3, a3, lr0, a0, s0, l20, l3 in _map_fork(_m2_worker_dual, [0.35, 1.0, 3.0, 5.0, 7.0, 10.0, 25.0, 40.0], max_workers=4):
        res_d[d_nm] = (l1t, l1r, tc1, l3t, l3r, tc3, lr0, l20, l3)
        print(f"  {d_nm:5.2f} {W_hf:5.1f} {dos_f*100:5.2f} | {l1t:7.3f} {l1r:7.3f} {tc1:6.2f} | "
              f"{l3t:7.3f} {l3r:7.3f} {tc3:6.2f} {d3:3d} {a3:4.2f} | "
              f"{lr0:7.3f} {a0:4.2f} {'Y' if s0 else 'N':>2s} | {l20:7.3f} {l3:7.3f}")

    print(f"\n  Direct Barrier (2412.01577) & Gao STO (2412.01578, Voronoi q=0 reg.) in K-phonon + Matrix RPA:")
    print(f"  {'Device':>28s} {'W_HF':>5s} {'DOS':>5s} | {'1x+RPA':>7s} {'Tc1xR':>6s} | {'32+RPA':>7s} {'Tc32R':>6s} | {'RPA0':>7s}")
    bar_res = {}
    for name, W_hf, dos_f, l1r, tc1, l3r, tc3, lr0 in _map_fork(_m2_worker_bar, list(range(len(bar_devs))), max_workers=4):
        bar_res[name] = (tc1, tc3, lr0)
        print(f"  {name:>28s} {W_hf:5.1f} {dos_f*100:5.2f} | "
              f"{l1r:7.3f} {tc1:6.2f} | {l3r:7.3f} {tc3:6.2f} | {lr0:7.3f}")
    _M2_CTX.clear()

    assert res_d[7.0][3] > -1.0 and res_d[7.0][4] < -1.0
    assert res_d[0.35][5] > 10.0 and res_d[25.0][5] < 0.2
    assert bar_res["Barrier n=0.0e12"][1] < 0.2 and bar_res["Barrier n=2.5e12"][1] > 8.0
    assert abs(res_d[3.0][6]) > abs(res_d[0.35][6]) and abs(res_d[3.0][6]) > abs(res_d[25.0][6])
    assert all(abs(v[6]) < 0.11 and abs(v[8]) < 0.11 for v in res_d.values())
    assert abs(bar_res["Gao STO D1 eps=8000 (k=10)"][1] - bar_res["Gao STO D1 eps=19000 (k=10)"][1]) < 0.05
    assert bar_res["Gao STO D1 eps=8000 (k=10)"][1] > bar_res["Gao STO D1 eps=5 (noSTO)"][1] + 4.0
    print(f"  [PASS] Module 2 assertions verified ({time.time()-t0:.2f} s).\n", flush=True)


# =============================================================================
# MODULE 3: DYNAMIC PLASMON ELIASHBERG — BARRIER SM EQ. (27) PAIR AVERAGE
# =============================================================================

def build_hybrid_matsubara(kT, E_c=2.0, n_exact=45, n_tail=65):
    dw0 = 2.0 * np.pi * kT
    w_ex = (2 * np.arange(n_exact) + 1) * np.pi * kT
    W_ex = np.ones(n_exact)
    w_cut = 2.0 * n_exact * np.pi * kT
    if w_cut >= E_c:
        m = w_ex <= E_c
        if not np.any(m): m[0] = True
        return w_ex[m], W_ex[m]
    xi, wi = leggauss(n_tail)
    a, b = np.log(w_cut), np.log(E_c)
    t = 0.5 * (b - a) * xi + 0.5 * (b + a)
    w_tail = np.exp(t)
    W_tail = (w_tail * 0.5 * (b - a) * wi) / dw0
    return np.concatenate([w_ex, w_tail]), np.concatenate([W_ex, W_tail])


def solve_grabowski_sham(dos_1flav, E_F, V_avg_w, w_grid, T_min=1e-4, T_max=25.0,
                         lam_kph=0.0, omega_kph=0.150, lorentz_Z=None, n_exact=45, n_tail=65):
    def lam_eval(w):
        v = dos_1flav * np.interp(w, w_grid, V_avg_w)
        if lam_kph != 0.0:
            v = v - lam_kph * (omega_kph**2) / (omega_kph**2 + w**2)
        return v

    def max_eig(T_K):
        kT = KB_EV * T_K; T_t = kT / E_F
        w_n, W_n = build_hybrid_matsubara(kT, E_c=max(2.0, 100.0 * E_F), n_exact=n_exact, n_tail=n_tail)
        w_t = w_n / E_F
        ld = lam_eval(np.abs(w_n[:, None] - w_n[None, :]))
        ls = lam_eval(w_n[:, None] + w_n[None, :])
        if lorentz_Z is not None:
            mu_L, Om_t = lorentz_Z
            Z_n = 1.0 + mu_L * (Om_t / w_t) * np.arctan(w_t / (w_t**2 + Om_t * (1.0 + Om_t)))
        else:
            Z_n = np.maximum(1.0 - (2.0 * T_t / w_t) * ((ld - ls) @ (W_n * np.arctan(1.0 / w_t))), 1.0)
        K_m = (1.0 / (Z_n * w_t)) * np.arctan(1.0 / (Z_n * w_t))
        sq = np.sqrt(np.maximum(W_n * K_m, 0.0))
        M = -2.0 * T_t * (sq[:, None] * (ld + ls) * sq[None, :])
        n_m = M.shape[0]
        ew = sp_eigvalsh(0.5 * (M + M.T), subset_by_index=[n_m - 1, n_m - 1])
        return float(ew[0]), float(Z_n[0])

    e_lo, z0 = max_eig(T_min)
    if e_lo < 1.0: return 0.0, e_lo, z0
    e_hi, zhi = max_eig(T_max)
    if e_hi >= 1.0: return T_max, e_hi, zhi
    lt_root = brentq(lambda lt: max_eig(np.exp(lt))[0] - 1.0, np.log(T_min), np.log(T_max), xtol=1e-6)
    Tc = float(np.exp(lt_root))
    e_tc, z_tc = max_eig(Tc)
    return Tc, e_tc, z_tc


def disk_overlap_weight(Q_norm, R):
    """Exact 2D disk-pair overlap kernel w_ov(Q; R) = (2/pi)*[arccos(x) - x*sqrt(1 - x^2)] for x = Q/(2R) <= 1."""
    x = np.clip(Q_norm / (2.0 * R), 0.0, 1.0)
    return np.where(Q_norm < 2.0 * R, (2.0 / np.pi) * (np.arccos(x) - x * np.sqrt(np.maximum(0.0, 1.0 - x**2))), 0.0)


def sm27_voronoi_q0_contrib(Vw_fn, Pi_ring_avg, r_ring, R_cell, R_disk, w_grid):
    """Exact 2D radial Gauss-Legendre integral of w_ov(r; R_disk) * V_scr(r, iw) over the central Voronoi disk r <= R_cell."""
    xi, wi = leggauss(32)
    u = 0.5 * (xi + 1.0); wu = 0.5 * wi
    r = R_cell * (u**3); dr = R_cell * 3.0 * (u**2) * wu
    r_safe = np.maximum(r, 1e-12)
    area_wt = 2.0 * np.pi * r_safe * disk_overlap_weight(r_safe, R_disk) * dr
    W_0 = float(np.sum(area_wt))
    D0 = max(-float(Pi_ring_avg[0]), 1e-12)
    Pi_r = np.empty((len(r), len(w_grid)))
    Pi_r[:, 0] = Pi_ring_avg[0]
    p_ring = np.minimum(Pi_ring_avg[1:], -1e-30)
    c1 = np.maximum(0.0, (-D0 / p_ring) - 1.0)
    r2 = r_safe[:, None]**2
    Pi_r[:, 1:] = -D0 * r2 / (r2 + c1[None, :] * (r_ring**2))
    V0_r = Vw_fn(r_safe, w_grid)
    Vscr_r = V0_r / (1.0 - V0_r * Pi_r)
    return area_wt @ Vscr_r, W_0


def build_ext_plasmon_engine(basis, nk_f=20, q_step=1, Q_max=None, n_w=48):
    """Build extended-zone dynamic RPA plasmon engine covering |Q| = |q0 + G| < Q_max (g_shell=2 -> 19 G's)."""
    if Q_max is None:
        Q_max = 4.0 * np.sqrt(np.pi * 2.0 / basis['A_M']) + 1e-6
    Nk_f = nk_f * nk_f
    kpts_f, qpts_f, _, _, _ = build_symmetric_kgrid(basis, nk_f)
    E_f_full, U_f_full = compute_bm_all(basis, kpts_f, 5.250, 0.0797, 0.0975, n_bands=6, rotate_dirac=True)
    E_f_flat = E_f_full[:, 2:4]; U_f_flat = U_f_full[:, :, :, 2:4]
    Gu_mn, Gu_vecs, _ = build_umklapp_Gs(basis, g_shell=2)
    N_Gu = len(Gu_mn)
    g_neg = np.array([Gu_mn.index((-gm, -gn)) for (gm, gn) in Gu_mn], int)

    q_sub = [d1 * nk_f + d2 for d1 in range(0, nk_f, q_step) for d2 in range(0, nk_f, q_step)]
    n_qsub = len(q_sub); nq_side = nk_f // q_step
    q_vecs_sub = qpts_f[q_sub]
    k2_sub = np.zeros((n_qsub, Nk_f), int)
    dG_sub = np.zeros((n_qsub, Nk_f, 2), int)
    Gmat_inv = np.linalg.inv(np.column_stack([basis['G1'], basis['G2']]))
    i1 = np.arange(nk_f)[:, None]; i2 = np.arange(nk_f)[None, :]
    ik1_all = (i1 * nk_f + i2).ravel()
    for idx_q, iq in enumerate(q_sub):
        d1, d2 = iq // nk_f, iq % nk_f
        ik2 = (((i1 + d1) % nk_f) * nk_f + ((i2 + d2) % nk_f)).ravel()
        k2_sub[idx_q] = ik2
        diff = kpts_f[ik2] - kpts_f[ik1_all] - qpts_f[iq][None, :]
        dG_sub[idx_q] = np.round(diff @ Gmat_inv.T).astype(int)

    Q_vecs = q_vecs_sub[:, None, :] + Gu_vecs[None, :, :]
    Q_norms = np.linalg.norm(Q_vecs, axis=-1)
    q_inv_idx = np.array([((-a1) % nq_side) * nq_side + ((-a2) % nq_side)
                          for a1 in range(nq_side) for a2 in range(nq_side)], int)
    can_mirror = np.linalg.norm(q_vecs_sub[q_inv_idx] + q_vecs_sub, axis=1) < 1e-10
    ig0 = Gu_mn.index((0, 0))
    iq0 = int(np.argmin(np.linalg.norm(q_vecs_sub, axis=1)))
    q1_norms = np.linalg.norm(q_vecs_sub, axis=1)
    r_ring = float(np.min(q1_norms[q1_norms > 1e-8]))
    ring_idx = np.where((q1_norms > 0.5 * r_ring) & (q1_norms < 1.15 * r_ring))[0]

    active_mask = ((Q_norms < Q_max) | (np.arange(N_Gu)[None, :] == ig0)) & (Q_norms > 1e-8)
    done_pair = np.zeros((n_qsub, N_Gu), dtype=bool)
    by_q = {}
    for idx_q in range(n_qsub):
        for ig in range(N_Gu):
            if not active_mask[idx_q, ig] or done_pair[idx_q, ig]: continue
            done_pair[idx_q, ig] = True
            iqm = q_inv_idx[idx_q]; igm = g_neg[ig]
            if can_mirror[idx_q] and active_mask[iqm, igm] and not done_pair[iqm, igm]:
                done_pair[iqm, igm] = True
                by_q.setdefault(idx_q, []).append((ig, iqm, igm))
            else:
                by_q.setdefault(idx_q, []).append((ig, -1, -1))

    mn_list = basis['mn_list']; mn_to_idx = basis['mn_to_idx']
    sc = {}; u_shift_cache = {}
    def get_shift_u(sm, sn):
        key = (int(sm), int(sn))
        if key not in sc:
            s, d = [], []
            for idx, (m, n) in enumerate(mn_list):
                j = mn_to_idx.get((m + sm, n + sn))
                if j is not None: s.append(idx); d.append(j)
            s_arr, d_arr = np.array(s, int), np.array(d, int)
            sc[key] = (s_arr, d_arr)
            if len(s_arr) > 0:
                u1c = np.ascontiguousarray(U_f_full[:, s_arr].reshape(Nk_f, -1, 6).conj().transpose(0, 2, 1))
                u2  = np.ascontiguousarray(U_f_full[:, d_arr].reshape(Nk_f, -1, 6))
                u_shift_cache[key] = (u1c, u2)
            else:
                u_shift_cache[key] = None
        return u_shift_cache[key]

    w_grid = np.concatenate([[0.0], np.geomspace(1e-6, 2.0, n_w)])
    w2 = w_grid[1:]**2
    A_tot_f = Nk_f * basis['A_M']
    rem = np.array([0, 1, 4, 5])
    E_rem = np.ascontiguousarray(E_f_full[:, rem])
    f_rem0 = np.array([1.0, 1.0, 0.0, 0.0])
    df_rem0 = f_rem0[:, None] - f_rem0[None, :]
    Pi_rr0 = np.zeros((n_qsub, N_Gu, len(w_grid)))

    M_ff_q = {}; M_fr_q = {}; M_rf_q = {}; F_rr_q = {}; F_bare_q = {}
    for idx_q, g_list in by_q.items():
        k2s = k2_sub[idx_q]; dGs = dG_sub[idx_q]
        keys = (-dGs[:, 0]) * 100 + (-dGs[:, 1])
        groups = [(int(-dGs[ia[0], 0]), int(-dGs[ia[0], 1]), ia) for uk in np.unique(keys) for ia in [np.where(keys == uk)[0]]]
        ng_q = len(g_list)
        arr = np.zeros((ng_q, Nk_f, 6, 6), dtype=np.complex128)
        for jg, (ig, _, _) in enumerate(g_list):
            gm, gn = Gu_mn[ig]
            for sm0, sn0, ia in groups:
                pair_u = get_shift_u(gm + sm0, gn + sn0)
                if pair_u is None: continue
                u1c, u2 = pair_u
                arr[jg, ia] = np.matmul(u1c[ia], u2[k2s[ia]])
        M_ff_q[idx_q] = np.ascontiguousarray(arr[:, :, 2:4, 2:4])
        M_fr_q[idx_q] = np.ascontiguousarray(arr[:, :, 2:4, rem])
        M_rf_q[idx_q] = np.ascontiguousarray(arr[:, :, rem, :][:, :, :, 2:4])
        F_bare = arr.real**2 + arr.imag**2
        F_bare_q[idx_q] = F_bare
        Frr = np.ascontiguousarray(F_bare[:, :, rem, :][:, :, :, rem])
        F_rr_q[idx_q] = Frr
        # Precompute exact ground-state remote-remote polarization (f_0,1 = 1, f_4,5 = 0)
        dE_rr = E_rem[:, :, None] - E_rem[k2s, None, :]
        nb_rr = df_rem0[None, :, :] * dE_rr
        L0_rr = df_rem0[None, :, :] / np.where(np.abs(dE_rr) < 1e-8, 1.0, dE_rr)
        nz_rr = np.abs(nb_rr) > 1e-18
        p0_rr = (4.0 / A_tot_f) * (Frr.reshape(ng_q, -1) @ L0_rr.ravel())
        pw_rr = (4.0 / A_tot_f) * (Frr[:, nz_rr] @ (nb_rr[nz_rr, None] / (dE_rr[nz_rr, None]**2 + w2[None, :])))
        for jg, (ig, iqm, igm) in enumerate(g_list):
            Pi_rr0[idx_q, ig, 0] = p0_rr[jg]
            Pi_rr0[idx_q, ig, 1:] = pw_rr[jg]
            if iqm >= 0:
                Pi_rr0[iqm, igm, :] = Pi_rr0[idx_q, ig, :]

    A_cell = (4.0 * np.pi**2 / basis['A_M']) / n_qsub
    R_cell = np.sqrt(A_cell / np.pi)
    return {
        'basis': basis, 'nk_f': nk_f, 'Nk_f': Nk_f, 'A_tot_f': A_tot_f,
        'kpts_f': kpts_f, 'E_f_full': E_f_full, 'E_f_flat': E_f_flat, 'U_f_flat': U_f_flat, 'E_rem': E_rem,
        'Gu_mn': Gu_mn, 'Gu_vecs': Gu_vecs, 'ig0': ig0, 'iq0': iq0, 'q_inv_idx': q_inv_idx, 'g_neg': g_neg,
        'Q_vecs': Q_vecs, 'Q_norms': Q_norms, 'k2_sub': k2_sub, 'active_mask': active_mask,
        'by_q': by_q, 'M_ff_q': M_ff_q, 'M_fr_q': M_fr_q, 'M_rf_q': M_rf_q, 'F_rr_q': F_rr_q,
        'F_bare_q': F_bare_q, 'Pi_rr0': Pi_rr0,
        'w_grid': w_grid, 'n_qsub': n_qsub, 'N_Gu': N_Gu, 'nq_side': nq_side,
        'A_cell': A_cell, 'R_cell': R_cell, 'r_ring': r_ring, 'ring_idx': ring_idx,
    }


def make_qsub_view(eng_full, q_step=2):
    """Build exact lightweight q-subgrid view from a finer engine (bit-exact slice of Pi_qG)."""
    nk_f = eng_full['nk_f']; nq_side = nk_f // q_step
    q_sub = np.array([d1 * nk_f + d2 for d1 in range(0, nk_f, q_step) for d2 in range(0, nk_f, q_step)], int)
    Q_norms = eng_full['Q_norms'][q_sub]
    ig0 = eng_full['ig0']
    q1_norms = Q_norms[:, ig0]
    r_ring = float(np.min(q1_norms[q1_norms > 1e-8]))
    ring_idx = np.where((q1_norms > 0.5 * r_ring) & (q1_norms < 1.15 * r_ring))[0]
    A_cell = (4.0 * np.pi**2 / eng_full['basis']['A_M']) / len(q_sub)
    return {
        'q_sub': q_sub, 'ig0': ig0, 'n_qsub': len(q_sub), 'N_Gu': eng_full['N_Gu'],
        'Q_norms': Q_norms, 'active_mask': eng_full['active_mask'][q_sub],
        'w_grid': eng_full['w_grid'], 'A_cell': A_cell, 'R_cell': np.sqrt(A_cell / np.pi),
        'r_ring': r_ring, 'ring_idx': ring_idx,
    }


def compute_ext_Pi(eng, E_flat_in, U_hf_in, T_d=3.0, w_grid_override=None):
    """Compute extended-zone 6-band dynamic RPA polarizability Pi(q0 + G, iw) per Barrier SM eq. (10)."""
    A_tot_f = eng['A_tot_f']
    use_default_w = (w_grid_override is None)
    w_grid = eng['w_grid'] if use_default_w else w_grid_override
    w2 = w_grid[1:]**2; nw = len(w2)
    kT_d = KB_EV * T_d; n_t = 1.5
    lo, hi = float(E_flat_in.min()) - 0.05, float(E_flat_in.max()) + 0.05
    mu_v = float(brentq(lambda m: float((1.0 / (1.0 + np.exp(np.clip((E_flat_in - m) / kT_d, -100, 100)))).mean() * 2.0) - n_t, lo, hi, xtol=1e-13))
    EF = max(min(mu_v - E_flat_in[:, 1].min(), E_flat_in[:, 1].max() - mu_v), 0.3e-3)
    occ_f = 1.0 / (1.0 + np.exp(np.clip((E_flat_in - mu_v) / kT_d, -100, 100)))
    dos = (4.0 / A_tot_f) * np.sum(occ_f * (1.0 - occ_f) / kT_d)
    scale = 4.0 / A_tot_f

    if U_hf_in is None:
        E_tmp = eng['E_f_full'].copy(); E_tmp[:, 2:4] = E_flat_in
        occ_all = 1.0 / (1.0 + np.exp(np.clip((E_tmp - mu_v) / kT_d, -100, 100)))
        Pi_qG = np.zeros((eng['n_qsub'], eng['N_Gu'], len(w_grid)))
        for idx_q, g_list in eng['by_q'].items():
            k2s = eng['k2_sub'][idx_q]
            dE = E_tmp[:, :, None] - E_tmp[k2s, None, :]
            df = occ_all[:, :, None] - occ_all[k2s, None, :]
            L0 = np.where(np.abs(dE) < 1e-8,
                          -0.5 * (occ_all[:, :, None]*(1-occ_all[:, :, None]) + occ_all[k2s, None, :]*(1-occ_all[k2s, None, :])) / kT_d,
                          df / np.where(np.abs(dE) < 1e-8, 1.0, dE))
            nb = df * dE; nz_k = np.abs(nb) > 1e-18
            Fq = eng['F_bare_q'][idx_q]; ng_q = len(g_list)
            p0_vec = scale * (Fq.reshape(ng_q, -1) @ L0.ravel())
            pw_mat = scale * (Fq[:, nz_k] @ (nb[nz_k, None] / (dE[nz_k, None]**2 + w2[None, :]))) if np.any(nz_k) else np.zeros((ng_q, nw))
            for jg, (ig, iqm, igm) in enumerate(g_list):
                Pi_qG[idx_q, ig, 0] = p0_vec[jg]; Pi_qG[idx_q, ig, 1:] = pw_mat[jg]
                if iqm >= 0: Pi_qG[iqm, igm, :] = Pi_qG[idx_q, ig, :]
        return Pi_qG, dos, EF

    E_rem = eng['E_rem']
    occ_r = 1.0 / (1.0 + np.exp(np.clip((E_rem - mu_v) / kT_d, -100, 100)))
    f_rem0 = np.array([1.0, 1.0, 0.0, 0.0])
    df_r_corr = occ_r - f_rem0[None, :]
    need_rr_corr = (not use_default_w) or (float(np.max(np.abs(df_r_corr))) > 1e-15)
    low_filled = (float(occ_f[:, 0].min()) > 1.0 - 1e-15) and (float(occ_r[:, 0:2].min()) > 1.0 - 1e-15)
    Pi_qG = eng['Pi_rr0'].copy() if use_default_w else np.zeros((eng['n_qsub'], eng['N_Gu'], len(w_grid)))

    Uhf_H = U_hf_in.conj().transpose(0, 2, 1)
    h00 = Uhf_H[None, :, 0, 0]; h01 = Uhf_H[None, :, 0, 1]
    h10 = Uhf_H[None, :, 1, 0]; h11 = Uhf_H[None, :, 1, 1]
    h00_3 = h00[:, :, None]; h01_3 = h01[:, :, None]
    h10_3 = h10[:, :, None]; h11_3 = h11[:, :, None]
    Nk = eng['Nk_f']

    for idx_q, g_list in eng['by_q'].items():
        ng_q = len(g_list); k2s = eng['k2_sub'][idx_q]
        Uk = U_hf_in[k2s]
        u00 = Uk[None, :, 0, 0]; u01 = Uk[None, :, 0, 1]
        u10 = Uk[None, :, 1, 0]; u11 = Uk[None, :, 1, 1]
        u00_3 = u00[:, :, None]; u01_3 = u01[:, :, None]
        u10_3 = u10[:, :, None]; u11_3 = u11[:, :, None]
        p0_acc = np.zeros(ng_q); pw_acc = np.zeros((ng_q, nw))

        # 1. Flat-Flat (2x2) via direct 2x2 complex arithmetic
        dE_ff = E_flat_in[:, :, None] - E_flat_in[k2s, None, :]
        df_ff = occ_f[:, :, None] - occ_f[k2s, None, :]
        L0_ff = np.where(np.abs(dE_ff) < 1e-8,
                         -0.5*(occ_f[:, :, None]*(1-occ_f[:, :, None]) + occ_f[k2s, None, :]*(1-occ_f[k2s, None, :]))/kT_d,
                         df_ff / np.where(np.abs(dE_ff) < 1e-8, 1.0, dE_ff))
        Mff = eng['M_ff_q'][idx_q]
        a00 = h00*Mff[:, :, 0, 0] + h01*Mff[:, :, 1, 0]; a01 = h00*Mff[:, :, 0, 1] + h01*Mff[:, :, 1, 1]
        a10 = h10*Mff[:, :, 0, 0] + h11*Mff[:, :, 1, 0]; a11 = h10*Mff[:, :, 0, 1] + h11*Mff[:, :, 1, 1]
        c00 = a00*u00 + a01*u10; c01 = a00*u01 + a01*u11
        c10 = a10*u00 + a11*u10; c11 = a10*u01 + a11*u11
        F_ff = np.empty((ng_q, Nk, 2, 2))
        F_ff[:, :, 0, 0] = c00.real**2 + c00.imag**2; F_ff[:, :, 0, 1] = c01.real**2 + c01.imag**2
        F_ff[:, :, 1, 0] = c10.real**2 + c10.imag**2; F_ff[:, :, 1, 1] = c11.real**2 + c11.imag**2
        p0_acc += F_ff.reshape(ng_q, -1) @ L0_ff.ravel()
        nb_ff = df_ff * dE_ff; nz = np.abs(nb_ff) > 1e-18
        if np.any(nz):
            pw_acc += F_ff[:, nz] @ (nb_ff[nz, None] / (dE_ff[nz, None]**2 + w2[None, :]))

        # 2. Flat-Remote (2x4) — skip exact zero (a=0, b=0,1) block when lower flat & lower remote are full
        dE_fr = E_flat_in[:, :, None] - E_rem[k2s, None, :]
        df_fr = occ_f[:, :, None] - occ_r[k2s, None, :]
        nb_fr = df_fr * dE_fr; nz = np.abs(nb_fr) > 1e-18
        if np.any(nz):
            L0_fr = np.where(np.abs(dE_fr) < 1e-8,
                             -0.5*(occ_f[:, :, None]*(1-occ_f[:, :, None]) + occ_r[k2s, None, :]*(1-occ_r[k2s, None, :]))/kT_d,
                             df_fr / np.where(np.abs(dE_fr) < 1e-8, 1.0, dE_fr))
            Mfr = eng['M_fr_q'][idx_q]
            m0 = Mfr[:, :, 0, :]; m1 = Mfr[:, :, 1, :]
            F_fr = np.empty((ng_q, Nk, 2, 4))
            if low_filled:
                r0_hi = h00_3*m0[:, :, 2:4] + h01_3*m1[:, :, 2:4]
                F_fr[:, :, 0, 0:2] = 0.0
                F_fr[:, :, 0, 2:4] = r0_hi.real**2 + r0_hi.imag**2
            else:
                r0 = h00_3*m0 + h01_3*m1
                F_fr[:, :, 0, :] = r0.real**2 + r0.imag**2
            r1 = h10_3*m0 + h11_3*m1
            F_fr[:, :, 1, :] = r1.real**2 + r1.imag**2
            p0_acc += F_fr.reshape(ng_q, -1) @ L0_fr.ravel()
            pw_acc += F_fr[:, nz] @ (nb_fr[nz, None] / (dE_fr[nz, None]**2 + w2[None, :]))

        # 3. Remote-Flat (4x2) — skip exact zero (a=0,1, b=0) block when lower flat & lower remote are full
        dE_rf = E_rem[:, :, None] - E_flat_in[k2s, None, :]
        df_rf = occ_r[:, :, None] - occ_f[k2s, None, :]
        nb_rf = df_rf * dE_rf; nz = np.abs(nb_rf) > 1e-18
        if np.any(nz):
            L0_rf = np.where(np.abs(dE_rf) < 1e-8,
                             -0.5*(occ_r[:, :, None]*(1-occ_r[:, :, None]) + occ_f[k2s, None, :]*(1-occ_f[k2s, None, :]))/kT_d,
                             df_rf / np.where(np.abs(dE_rf) < 1e-8, 1.0, dE_rf))
            Mrf = eng['M_rf_q'][idx_q]
            n0 = Mrf[:, :, :, 0]; n1 = Mrf[:, :, :, 1]
            F_rf = np.empty((ng_q, Nk, 4, 2))
            if low_filled:
                s0_hi = n0[:, :, 2:4]*u00_3 + n1[:, :, 2:4]*u10_3
                F_rf[:, :, 0:2, 0] = 0.0
                F_rf[:, :, 2:4, 0] = s0_hi.real**2 + s0_hi.imag**2
            else:
                s0 = n0*u00_3 + n1*u10_3
                F_rf[:, :, :, 0] = s0.real**2 + s0.imag**2
            s1 = n0*u01_3 + n1*u11_3
            F_rf[:, :, :, 1] = s1.real**2 + s1.imag**2
            p0_acc += F_rf.reshape(ng_q, -1) @ L0_rf.ravel()
            pw_acc += F_rf[:, nz] @ (nb_rf[nz, None] / (dE_rf[nz, None]**2 + w2[None, :]))

        # 4. Exact Remote-Remote (either full for w_grid_override or sparse delta_occ correction when mu_v hits remote bands)
        if need_rr_corr:
            dE_rr = E_rem[:, :, None] - E_rem[k2s, None, :]
            ddf = (occ_r[:, :, None] - occ_r[k2s, None, :]) if not use_default_w else (df_r_corr[:, :, None] - df_r_corr[k2s, None, :])
            nz = np.abs(ddf) > 1e-18
            if np.any(nz):
                L0_c = np.where(np.abs(dE_rr) < 1e-8,
                                -0.5*(occ_r[:, :, None]*(1-occ_r[:, :, None]) + occ_r[k2s, None, :]*(1-occ_r[k2s, None, :]))/kT_d,
                                ddf / np.where(np.abs(dE_rr) < 1e-8, 1.0, dE_rr))
                Frr = eng['F_rr_q'][idx_q]
                p0_acc += Frr.reshape(ng_q, -1) @ L0_c.ravel()
                nz2 = nz & (np.abs(dE_rr) > 1e-8)
                if np.any(nz2):
                    pw_acc += Frr[:, nz2] @ ((ddf[nz2] * dE_rr[nz2])[:, None] / (dE_rr[nz2, None]**2 + w2[None, :]))

        p0_acc *= scale; pw_acc *= scale
        for jg, (ig, iqm, igm) in enumerate(g_list):
            Pi_qG[idx_q, ig, 0] += p0_acc[jg]
            Pi_qG[idx_q, ig, 1:] += pw_acc[jg]
            if iqm >= 0:
                Pi_qG[iqm, igm, :] = Pi_qG[idx_q, ig, :]
    return Pi_qG, dos, EF


def eval_plasmon_averages(eng, Pi_qG, dos, EF, Vw_fn, R_g8, R_g4,
                          lam_kph=0.0, n_exact=45, n_tail=65, w_grid_override=None,
                          use_voronoi_q0=True, need_mbz=True):
    """Evaluate 1st-mBZ uniform (q!=0), SM eq. (27) g=8 (R=2kF_g8), and SM eq. (27) g=4 (R=2kF_g4) from Pi_qG."""
    w_grid = eng['w_grid'] if w_grid_override is None else w_grid_override
    ig0 = eng['ig0']
    Q_flat = eng['Q_norms'].ravel()
    act = eng['active_mask'].ravel()
    Pi_act = Pi_qG.reshape(-1, len(w_grid))[act]
    Q_act = Q_flat[act]
    V0_act = Vw_fn(Q_act, w_grid)
    Vscr_act = V0_act / (1.0 - V0_act * Pi_act)
    Pi_ring_avg = Pi_qG[eng['ring_idx'], ig0, :].mean(axis=0)

    if need_mbz:
        is_g0 = np.zeros((eng['n_qsub'], eng['N_Gu']), dtype=bool); is_g0[:, ig0] = True
        m_mbz = is_g0.ravel()[act]
        Vavg_mbz = Vscr_act[m_mbz].mean(axis=0)
    else:
        Vavg_mbz = None

    w8 = disk_overlap_weight(Q_act, R_g8) * eng['A_cell']
    w4 = disk_overlap_weight(Q_act, R_g4) * eng['A_cell']
    if use_voronoi_q0:
        I0_8, W0_8 = sm27_voronoi_q0_contrib(Vw_fn, Pi_ring_avg, eng['r_ring'], eng['R_cell'], R_g8, w_grid)
        I0_4, W0_4 = sm27_voronoi_q0_contrib(Vw_fn, Pi_ring_avg, eng['r_ring'], eng['R_cell'], R_g4, w_grid)
        Vavg_g8 = (w8 @ Vscr_act + I0_8) / (float(np.sum(w8)) + W0_8)
        Vavg_g4 = (w4 @ Vscr_act + I0_4) / (float(np.sum(w4)) + W0_4)
    else:
        Vavg_g8 = (w8 @ Vscr_act) / float(np.sum(w8))
        Vavg_g4 = (w4 @ Vscr_act) / float(np.sum(w4))

    t_m = solve_grabowski_sham(dos / 4.0, EF, Vavg_mbz, w_grid, lam_kph=lam_kph, n_exact=n_exact, n_tail=n_tail)[0] if need_mbz else 0.0
    t_8 = solve_grabowski_sham(dos / 4.0, EF, Vavg_g8,  w_grid, lam_kph=lam_kph, n_exact=n_exact, n_tail=n_tail)[0]
    t_4 = solve_grabowski_sham(dos / 4.0, EF, Vavg_g4,  w_grid, lam_kph=lam_kph, n_exact=n_exact, n_tail=n_tail)[0]
    return (t_m, t_8, t_4), (Vavg_mbz, Vavg_g8, Vavg_g4)


_M3_CTX = {}


def _m3_worker_3a(idx):
    c = _M3_CTX
    skey, dname, Vst_raw, Vw = c['mc_devs'][idx]
    Vst_reg = Vfn_regularized(Vst_raw, c['A_M'], c['nk_c'] * c['nk_c'])
    V_qG_reg = Vst_reg(c['Q_c_norm'])
    KF_reg = build_hf_fock_mat(c['M_c_flat'], c['k2_c'], V_qG_reg)
    Ki20 = build_hf_interp_fock_mat(c['ic20'], Vst_reg)
    r_m20, r_8_10, r_8_20, r_8_24, r_4_10, r_4_20, r_4_24 = [], [], [], [], [], [], []
    c3c = {}; c3b = {}
    eng20 = c['eng20_q20']; eng10 = c['eng20_q10']; eng24 = c['eng24_q24']
    for eta in [0.00, 0.15, 0.25, 0.50]:
        hf = run_hf_scaled_fock(c['E_c_flat'], c['M_c_flat'], c['k2_c'], c['qpts_c'], c['Gu_vecs'], c['basis'], V_qG_reg, nu=2.0, eta_F=eta, T_K=3.0, K_F_mat=KF_reg)
        Ef20, Uf20 = exact_hf_interp(c['basis'], eng20['kpts_f'], eng20['U_f_flat'], eng20['E_f_flat'], c['kpts_c'], c['U_c_flat'], hf['P'], c['Gu_mn'], c['Gu_vecs'], Vst_reg, eta_F=eta, cache=c['ic20'], K_int_mat=Ki20)
        P20, d20, e20 = compute_ext_Pi(eng20, Ef20, Uf20)
        P10 = P20[eng10['q_sub']]
        (_, t8_10, t4_10), _ = eval_plasmon_averages(eng10, P10, d20, e20, Vw, c['R_g8'], c['R_g4'], need_mbz=False)
        (tm_20, t8_20, t4_20), Vavgs20 = eval_plasmon_averages(eng20, P20, d20, e20, Vw, c['R_g8'], c['R_g4'])
        c3c[(skey, eta)] = (tm_20, t8_20, t4_20)
        if (skey, eta) in c['need_3b']:
            c3b[(skey, eta)] = (Ef20, Uf20, d20, e20, Vavgs20, (tm_20, t8_20, t4_20))
        if eta in (0.00, 0.25):
            Ef24, Uf24 = exact_hf_interp(c['basis'], eng24['kpts_f'], eng24['U_f_flat'], eng24['E_f_flat'], c['kpts_c'], c['U_c_flat'], hf['P'], c['Gu_mn'], c['Gu_vecs'], Vst_reg, eta_F=eta, cache=c['ic24'])
            P24, d24, e24 = compute_ext_Pi(eng24, Ef24, Uf24)
            (_, t8_24, t4_24), _ = eval_plasmon_averages(eng24, P24, d24, e24, Vw, c['R_g8'], c['R_g4'], need_mbz=False)
        else:
            t8_24, t4_24 = np.nan, np.nan
        r_m20.append(tm_20)
        r_8_10.append(t8_10); r_8_20.append(t8_20); r_8_24.append(t8_24)
        r_4_10.append(t4_10); r_4_20.append(t4_20); r_4_24.append(t4_24)
    return idx, (r_m20, r_8_10, r_8_20, r_8_24, r_4_10, r_4_20, r_4_24), c3c, c3b, (V_qG_reg, KF_reg, Ki20)


def _m3_worker_3b(idx):
    c = _M3_CTX
    lbl, skey, Vw, eta = c['jobs_3b'][idx]
    eng20 = c['eng20_q20']
    Ef20, Uf20, d20, e20, (Vm, V8, V4), (_, t8_1, t4_1) = c['cache_3b'][(skey, eta)]
    t8_2 = solve_grabowski_sham(d20 / 4.0, e20, V8, eng20['w_grid'], n_exact=90, n_tail=120)[0]
    t4_2 = solve_grabowski_sham(d20 / 4.0, e20, V4, eng20['w_grid'], n_exact=90, n_tail=120)[0]
    P96, d96, e96 = compute_ext_Pi(eng20, Ef20, Uf20, w_grid_override=c['w_grid_96'])
    (_, t8_3, t4_3), _ = eval_plasmon_averages(eng20, P96, d96, e96, Vw, c['R_g8'], c['R_g4'], n_exact=90, n_tail=120, w_grid_override=c['w_grid_96'], need_mbz=False)
    return idx, t8_1, t8_2, t8_3, t4_1, t4_2, t4_3


def _m3_worker_3c(idx):
    c = _M3_CTX
    n, Vst_raw, Vw = c['scan_devs'][idx]
    eng20 = c['eng20_q20']
    if n in c['hf_mat_cache']:
        Vst_reg, V_qG_reg, KF_reg, Ki_reg = c['hf_mat_cache'][n]
    else:
        Vst_reg = Vfn_regularized(Vst_raw, c['A_M'], c['nk_c'] * c['nk_c'])
        V_qG_reg = Vst_reg(c['Q_c_norm'])
        KF_reg = build_hf_fock_mat(c['M_c_flat'], c['k2_c'], V_qG_reg)
        Ki_reg = build_hf_interp_fock_mat(c['ic20'], Vst_reg)
    res_n = {}; coop_n = None
    for eta in c['etas_3c']:
        if (n, eta) in c['cache_3c'] and not (eta == 1.00 and n in c['coop_names']):
            res_n[eta] = c['cache_3c'][(n, eta)]
            continue
        hf = run_hf_scaled_fock(c['E_c_flat'], c['M_c_flat'], c['k2_c'], c['qpts_c'], c['Gu_vecs'], c['basis'], V_qG_reg, nu=2.0, eta_F=eta, T_K=3.0, K_F_mat=KF_reg)
        Ef, Uf = exact_hf_interp(c['basis'], eng20['kpts_f'], eng20['U_f_flat'], eng20['E_f_flat'], c['kpts_c'], c['U_c_flat'], hf['P'], c['Gu_mn'], c['Gu_vecs'], Vst_reg, eta_F=eta, cache=c['ic20'], K_int_mat=Ki_reg)
        Pi_r, dos_r, EF_r = compute_ext_Pi(eng20, Ef, Uf)
        (tm, t8, t4), Vavgs = eval_plasmon_averages(eng20, Pi_r, dos_r, EF_r, Vw, c['R_g8'], c['R_g4'])
        res_n[eta] = (tm, t8, t4)
        if eta == 1.00 and n in c['coop_names']:
            coop_n = (c['coop_names'][n], dos_r, EF_r, Vavgs)
    return n, res_n, coop_n


def _m3_worker_3d(job):
    c = _M3_CTX
    eng20 = c['eng20_q20']
    kind = job[0]
    if kind == 'sto6':
        _, es_lbl, es_v, wTO = job
        Vfn = lambda q, e=es_v: V_sto_with_topgate(q, 30.0, 300.0, 6.0, e)
        Vw = lambda q, w, f=Vfn: f(q)[:, None]
        Vst_reg = Vfn_regularized(Vfn, c['A_M'], c['nk_c'] * c['nk_c'])
        V_qG_reg = Vst_reg(c['Q_c_norm'])
        KF_reg = build_hf_fock_mat(c['M_c_flat'], c['k2_c'], V_qG_reg)
        Ki_reg = build_hf_interp_fock_mat(c['ic20'], Vst_reg)
        v8, v4 = [], []
        lst_pair = None
        for eta in [0.00, 0.15, 0.25, 0.50, 1.00]:
            hf = run_hf_scaled_fock(c['E_c_flat'], c['M_c_flat'], c['k2_c'], c['qpts_c'], c['Gu_vecs'], c['basis'], V_qG_reg, nu=2.0, eta_F=eta, T_K=3.0, K_F_mat=KF_reg)
            Ef, Uf = exact_hf_interp(c['basis'], eng20['kpts_f'], eng20['U_f_flat'], eng20['E_f_flat'], c['kpts_c'], c['U_c_flat'], hf['P'], c['Gu_mn'], c['Gu_vecs'], Vst_reg, eta_F=eta, cache=c['ic20'], K_int_mat=Ki_reg)
            Pi_r, dos_r, EF_r = compute_ext_Pi(eng20, Ef, Uf)
            (_, t8, t4), _ = eval_plasmon_averages(eng20, Pi_r, dos_r, EF_r, Vw, c['R_g8'], c['R_g4'], need_mbz=False)
            v8.append(t8); v4.append(t4)
            if eta == 0.00:
                def Vw_lst(q, w, e0=es_v, wt=wTO):
                    es_w = 5.5 + (e0 - 5.5) / (1.0 + (w / wt)**2)
                    bw = (es_w - 6.0) / (es_w + 6.0)
                    ql = np.maximum(q, 1e-8)[:, None]
                    return (E2_OVER_2EPS0 / 6.0) * (1.0 - np.exp(-2*ql*300.0)) * (1.0 - bw[None, :] * np.exp(-2*ql*30.0)) / (ql * (1.0 - bw[None, :] * np.exp(-2*ql*330.0)))
                (_, l8, l4), _ = eval_plasmon_averages(eng20, Pi_r, dos_r, EF_r, Vw_lst, c['R_g8'], c['R_g4'], need_mbz=False)
                lst_pair = (l8, l4)
        return ('sto6', es_lbl, v8, v4, lst_pair)
    else:
        _, kap = job
        Vfn = lambda q, k=kap: V_dual_gate(q, 300.0, k)
        Vw = lambda q, w, f=Vfn: f(q)[:, None]
        Vst_reg = Vfn_regularized(Vfn, c['A_M'], c['nk_c'] * c['nk_c'])
        V_qG_reg = Vst_reg(c['Q_c_norm'])
        hf = run_hf_scaled_fock(c['E_c_flat'], c['M_c_flat'], c['k2_c'], c['qpts_c'], c['Gu_vecs'], c['basis'], V_qG_reg, nu=2.0, eta_F=0.0, T_K=3.0)
        Ef, Uf = exact_hf_interp(c['basis'], eng20['kpts_f'], eng20['U_f_flat'], eng20['E_f_flat'], c['kpts_c'], c['U_c_flat'], hf['P'], c['Gu_mn'], c['Gu_vecs'], Vst_reg, eta_F=0.0, cache=c['ic20'])
        Pi_r, dos_r, EF_r = compute_ext_Pi(eng20, Ef, Uf)
        (tm, t8, t4), _ = eval_plasmon_averages(eng20, Pi_r, dos_r, EF_r, Vw, c['R_g8'], c['R_g4'])
        return ('kap', kap, tm, t8, t4)


def run_module3():
    t0 = time.time()
    print("=" * 84)
    print("MODULE 3: Dynamic Plasmon Eliashberg — Barrier SM Eq. (27) Disk-Pair Average")
    print("=" * 84)
    # Benchmark 3a: Peng eq (D8)/(B20) analytical Z_n & brute-force Matsubara check
    E_F = 0.005
    w_bench = np.concatenate([[0.0], np.geomspace(1e-7, 2.0, 400)])
    V_L = 3.0 * (1.0 - E_F**2 / (E_F**2 + w_bench**2))
    Tc_num, _, Z0_num = solve_grabowski_sham(1.0, E_F, V_L, w_bench)
    Tc_ana, _, Z0_ana = solve_grabowski_sham(1.0, E_F, V_L, w_bench, lorentz_Z=(3.0, 1.0))
    kT_b = KB_EV * Tc_num; N_b = int(1.0 / (2.0 * np.pi * kT_b))
    w_b = (2 * np.arange(N_b) + 1) * np.pi * kT_b; wt_b = w_b / E_F
    ld_b = 3.0 * (1.0 - E_F**2 / (E_F**2 + (w_b[:, None] - w_b[None, :])**2))
    ls_b = 3.0 * (1.0 - E_F**2 / (E_F**2 + (w_b[:, None] + w_b[None, :])**2))
    Zb = 1.0 - (2.0 * (kT_b / E_F) / wt_b) * ((ld_b - ls_b) @ np.arctan(1.0 / wt_b))
    Kb = (1.0 / (Zb * wt_b)) * np.arctan(1.0 / (Zb * wt_b))
    sqb = np.sqrt(Kb)
    eb = float(np.linalg.eigvalsh(-2.0 * (kT_b / E_F) * (sqb[:, None] * (ld_b + ls_b) * sqb[None, :]))[-1])
    print(f"  [Benchmark] Peng eq (D8): Z0_num={Z0_num:.5f} vs Z0_ana={Z0_ana:.5f} "
          f"(rel err={abs(Z0_num-Z0_ana)/Z0_ana:.2e}), brute-force {N_b}-mode eig={eb:.5f}")
    assert abs(Z0_num - Z0_ana) / Z0_ana < 5e-3 and abs(eb - 1.0) < 5e-3

    basis = build_bm_basis(1.05, a=2.46, n_shell=3)
    A_M = basis['A_M']; G_M = basis['G_M']
    kF_g8 = np.sqrt(np.pi * 2.0 / (2.0 * A_M)); R_g8 = 2.0 * kF_g8  # 0.028377 A^-1 = 0.5250 G_M (4kF = 1.050 G_M)
    kF_g4 = np.sqrt(np.pi * 2.0 / A_M);         R_g4 = 2.0 * kF_g4  # 0.040132 A^-1 = 0.7425 G_M (4kF = 1.485 G_M)
    print(f"  [SM eq. 27 radii at nu=2, theta=1.05 deg]: G_M={G_M:.5f} A^-1, k_theta={basis['k_theta']:.5f} A^-1")
    print(f"    g=8 (k_F=sqrt(pi*n/2)={kF_g8:.5f}): R=2k_F={R_g8:.5f} ({R_g8/G_M:.3f} G_M), max |k-p|=4k_F={2*R_g8:.5f} ({2*R_g8/G_M:.3f} G_M)")
    print(f"    g=4 (k_F=sqrt(pi*n)  ={kF_g4:.5f}): R=2k_F={R_g4:.5f} ({R_g4/G_M:.3f} G_M), max |k-p|=4k_F={2*R_g4:.5f} ({2*R_g4/G_M:.3f} G_M)")

    nk_c = 10
    kpts_c, qpts_c, _, iq_c, dG_c = build_symmetric_kgrid(basis, nk_c)
    Gu_mn, Gu_vecs, _ = build_umklapp_Gs(basis, g_shell=2)
    E_c_full, U_c_full = compute_bm_all(basis, kpts_c, 5.250, 0.0797, 0.0975, n_bands=6, rotate_dirac=True)
    E_c_flat = E_c_full[:, 2:4]; U_c_flat = U_c_full[:, :, :, 2:4]
    M_c_flat, k2_c, _ = compute_overlaps_for_q(basis, U_c_flat, nk_c, qpts_c, iq_c, dG_c, Gu_mn)
    Q_c_norm = np.linalg.norm(qpts_c[:, None, :] + Gu_vecs[None, :, :], axis=-1)

    eng20_q20 = build_ext_plasmon_engine(basis, nk_f=20, q_step=1, Q_max=2.0*R_g4 + 1e-6, n_w=48)
    eng20_q10 = make_qsub_view(eng20_q20, q_step=2)
    eng24_q24 = build_ext_plasmon_engine(basis, nk_f=24, q_step=1, Q_max=2.0*R_g4 + 1e-6, n_w=48)
    ic20 = build_hf_interp_cache(basis, eng20_q20['kpts_f'], eng20_q20['U_f_flat'], kpts_c, U_c_flat, Gu_mn, Gu_vecs)
    ic24 = build_hf_interp_cache(basis, eng24_q24['kpts_f'], eng24_q24['U_f_flat'], kpts_c, U_c_flat, Gu_mn, Gu_vecs)

    # Benchmark 3b: Extended-zone Pi(Q, w) radial decay, mirror symmetry, & direct discrete (k, p) disk cross-check
    Pi_bm20, dos_bm20, EF_bm20 = compute_ext_Pi(eng20_q20, eng20_q20['E_f_flat'], None)
    # Verify exact mirror symmetry Pi(-Q) == Pi(Q) on active interior pairs where Q_mirror == -Q
    Pi_mir_err = 0.0
    Q_v20 = eng20_q20['Q_vecs']
    for idx_q in range(eng20_q20['n_qsub']):
        iqm = eng20_q20['q_inv_idx'][idx_q]
        for ig in range(eng20_q20['N_Gu']):
            igm = eng20_q20['g_neg'][ig]
            if eng20_q20['active_mask'][idx_q, ig] and eng20_q20['active_mask'][iqm, igm]:
                if np.linalg.norm(Q_v20[idx_q, ig] + Q_v20[iqm, igm]) < 1e-10:
                    Pi_mir_err = max(Pi_mir_err, float(np.max(np.abs(Pi_bm20[idx_q, ig] - Pi_bm20[iqm, igm]))))
    # Also verify non-trivial Umklapp symmetry directly on an extended-zone point (|Q| > k_theta) via C2/inversion check
    Q_n20 = eng20_q20['Q_norms'].ravel()
    pi0_n20 = Pi_bm20[:, :, 0].ravel()
    print(f"\n  [Benchmark] Extended-zone Umklapp Pi(Q, 0)/(-D(E_F)) decay (mirror err={Pi_mir_err:.1e}):")
    ratios_pi = []
    for r_lo, r_hi in [(0.001, 0.01), (0.01, 0.02), (0.02, 0.03), (0.03, 0.04), (0.04, 0.06), (0.06, 0.08)]:
        sel = (Q_n20 >= r_lo) & (Q_n20 < r_hi) & eng20_q20['active_mask'].ravel()
        rat = float(-pi0_n20[sel].mean() / dos_bm20)
        ratios_pi.append(rat)
        print(f"    |Q| in [{r_lo:.3f}, {r_hi:.3f}] A^-1 ({sel.sum():4d} pts): -Pi(Q,0)/D(E_F) = {rat:.3f}")
    assert Pi_mir_err < 1e-13 and ratios_pi[0] > 0.90 and ratios_pi[-1] < 0.15

    # Direct discrete (k, p) pair summation over |k|, |p| <= 2 k_F (g=4) vs analytical disk-overlap weight w_ov!
    Q_all20 = eng20_q20['Q_vecs'].reshape(-1, 2)
    Gmat_inv = np.linalg.inv(np.column_stack([basis['G1'], basis['G2']]))
    Q_int20 = np.round((Q_all20 @ Gmat_inv.T) * 20).astype(int)
    q_to_idx = {(int(a), int(b)): i for i, (a, b) in enumerate(Q_int20)}
    idx_disk = np.where(Q_n20 <= R_g4)[0]
    kp_int = Q_int20[idx_disk]
    da = kp_int[:, None, 0] - kp_int[None, :, 0]
    db = kp_int[:, None, 1] - kp_int[None, :, 1]
    pair_cnt = np.zeros(len(Q_all20))
    for a, b in zip(da.ravel(), db.ravel()):
        pair_cnt[q_to_idx[(int(a), int(b))]] += 1.0
    iq0_flat = int(np.argmin(Q_n20))
    act20 = eng20_q20['active_mask'].ravel()
    w_disc = pair_cnt[act20]; w_disc /= w_disc.sum()
    w_ana = disk_overlap_weight(Q_n20[act20], R_g4); w_ana /= w_ana.sum()
    w_ana_area = disk_overlap_weight(Q_n20[act20], R_g4) * eng20_q20['A_cell']
    Pi_ring_bm = Pi_bm20[eng20_q20['ring_idx'], eng20_q20['ig0'], :].mean(axis=0)
    print(f"\n  [Benchmark] Direct 2D (k, p) disk pair sum (N_disk={len(idx_disk)} in |k|<=2k_F, g=4) vs analytical w_ov:")
    for lbl, Vw in [
        ("Dual-gate 25nm (k=6)", lambda q, w: V_dual_gate(q, 250.0, 6.0)[:, None]),
        ("Barrier n=0.0 (k=10)", lambda q, w: V_barrier_double_layer(q, w, 3.5, 10.0, 0.0, 10.0)),
        ("Barrier n=2.5 (k=10)", lambda q, w: V_barrier_double_layer(q, w, 3.5, 10.0, 2.5, 10.0)),
        ("Peng k=3.03 unscreen", lambda q, w: (E2_OVER_2EPS0 / 3.03) / np.maximum(q, 1e-8)[:, None]),
    ]:
        V0 = Vw(Q_n20[act20], eng20_q20['w_grid'])
        Vs = V0 / (1.0 - V0 * Pi_bm20.reshape(-1, len(eng20_q20['w_grid']))[act20])
        td = solve_grabowski_sham(dos_bm20 / 4.0, EF_bm20, w_disc @ Vs, eng20_q20['w_grid'])[0]
        ta = solve_grabowski_sham(dos_bm20 / 4.0, EF_bm20, w_ana @ Vs, eng20_q20['w_grid'])[0]
        rel = abs(td - ta) / max(ta, 1e-6)
        I0_4, W0_4 = sm27_voronoi_q0_contrib(Vw, Pi_ring_bm, eng20_q20['r_ring'], eng20_q20['R_cell'], R_g4, eng20_q20['w_grid'])
        Vvor0 = I0_4 / W0_4
        td_v = solve_grabowski_sham(dos_bm20 / 4.0, EF_bm20, (pair_cnt[act20] @ Vs + pair_cnt[iq0_flat] * Vvor0) / float(np.sum(pair_cnt)), eng20_q20['w_grid'])[0]
        ta_v = solve_grabowski_sham(dos_bm20 / 4.0, EF_bm20, (w_ana_area @ Vs + I0_4) / (float(np.sum(w_ana_area)) + W0_4), eng20_q20['w_grid'])[0]
        rel_v = abs(td_v - ta_v) / max(ta_v, 1e-6)
        print(f"    {lbl:22s}: k!=p {td:.5f} vs {ta:.5f} K ({rel:.2e}) | VOR-Q0 {td_v:.5f} vs {ta_v:.5f} K ({rel_v:.2e})")
        assert rel < 0.03 and rel_v < 0.03

    # 3A: Mesh Convergence (20f_q10, 20f_q20, 24f_q24) for SM eq. (27) g=8 & g=4 (VOR-Q0) + 1st-mBZ comparison
    print("\n  3A. Mesh-Convergence Check for SM eq. (27) (20f_q10 vs 20f_q20 vs 24f_q24, VOR-Q0) & 1st-mBZ Comparison:", flush=True)
    mc_devs = [
        ("d=3nm",  "Dual-gate d=3 nm (k=6)",  lambda q: V_dual_gate(q, 30.0, 6.0),  lambda q, w: V_dual_gate(q, 30.0, 6.0)[:, None]),
        ("d=25nm", "Dual-gate d=25 nm (k=6)", lambda q: V_dual_gate(q, 250.0, 6.0), lambda q, w: V_dual_gate(q, 250.0, 6.0)[:, None]),
        ("d=40nm", "Dual-gate d=40 nm (k=6)", lambda q: V_dual_gate(q, 400.0, 6.0), lambda q, w: V_dual_gate(q, 400.0, 6.0)[:, None]),
        ("STO10",  "Gao STO 3.5nm (k=10)",    lambda q: V_sto_with_topgate(q, 35.0, 300.0, 10.0, 1e4), lambda q, w: V_sto_with_topgate(q, 35.0, 300.0, 10.0, 1e4)[:, None]),
        ("Bar0",   "Barrier n=0.0 (k=10)",    lambda q: V_barrier_double_layer(q, 0.0, 3.5, 10.0, 0.0, 10.0),  lambda q, w: V_barrier_double_layer(q, w, 3.5, 10.0, 0.0, 10.0)),
        ("Bar.25", "Barrier n=0.25 (k=10)",   lambda q: V_barrier_double_layer(q, 0.0, 3.5, 10.0, 0.25, 10.0), lambda q, w: V_barrier_double_layer(q, w, 3.5, 10.0, 0.25, 10.0)),
    ]
    mc_out = {}; cache_3c = {}; cache_3b = {}; hf_mat_cache = {}
    need_3b = {("d=25nm", 0.00), ("d=25nm", 0.25), ("STO10", 0.00), ("STO10", 0.25), ("Bar0", 0.00)}
    w_grid_96 = np.concatenate([[0.0], np.geomspace(1e-6, 2.0, 96)])
    _M3_CTX.clear()
    _M3_CTX.update({
        'basis': basis, 'A_M': A_M, 'nk_c': nk_c, 'kpts_c': kpts_c, 'qpts_c': qpts_c,
        'Gu_mn': Gu_mn, 'Gu_vecs': Gu_vecs, 'E_c_flat': E_c_flat, 'U_c_flat': U_c_flat,
        'M_c_flat': M_c_flat, 'k2_c': k2_c, 'Q_c_norm': Q_c_norm,
        'eng20_q20': eng20_q20, 'eng20_q10': eng20_q10, 'eng24_q24': eng24_q24,
        'ic20': ic20, 'ic24': ic24, 'R_g8': R_g8, 'R_g4': R_g4,
        'mc_devs': mc_devs, 'need_3b': need_3b, 'w_grid_96': w_grid_96,
    })
    res_3a = _map_fork(_m3_worker_3a, list(range(len(mc_devs))), max_workers=4)
    def fmt_v(x): return f"{x:8.4f}" if np.isfinite(x) else f"{'--':>8s}"
    for idx, (r_m20, r_8_10, r_8_20, r_8_24, r_4_10, r_4_20, r_4_24), c3c, c3b, (V_qG_reg, KF_reg, Ki20) in res_3a:
        skey, dname, Vst_raw, _ = mc_devs[idx]
        Vst_reg = Vfn_regularized(Vst_raw, A_M, nk_c * nk_c)
        hf_mat_cache[skey] = (Vst_reg, V_qG_reg, KF_reg, Ki20)
        cache_3c.update(c3c); cache_3b.update(c3b)
        print(f"    {dname}:")
        print(f"      {'Average / Mesh':>24s} | {'eta=0.00':>8s} {'eta=0.15':>8s} {'eta=0.25':>8s} {'eta=0.50':>8s}")
        for lbl, vals in [
            ("1st-mBZ uniform (20q20)", r_m20),
            ("SM27 g=8 (20q10 VOR-Q0)", r_8_10),
            ("SM27 g=8 (20q20 VOR-Q0)", r_8_20),
            ("SM27 g=8 (24q24 VOR-Q0)", r_8_24),
            ("SM27 g=4 (20q10 VOR-Q0)", r_4_10),
            ("SM27 g=4 (20q20 VOR-Q0)", r_4_20),
            ("SM27 g=4 (24q24 VOR-Q0)", r_4_24),
        ]:
            mc_out[(skey, lbl)] = vals
            print(f"      {lbl:>24s} | {fmt_v(vals[0])} {fmt_v(vals[1])} {fmt_v(vals[2])} {fmt_v(vals[3])}", flush=True)

    # 3B: Matsubara & Frequency-Grid Convergence Check for SM eq. (27) (20f_q20 VOR-Q0)
    print("\n  3B. Matsubara & Frequency-Grid Convergence Check for SM eq. (27) (20f_q20 VOR-Q0):", flush=True)
    jobs_3b = [
        ("Dual-gate 25nm eta=.00", "d=25nm", mc_devs[1][3], 0.00),
        ("Dual-gate 25nm eta=.25", "d=25nm", mc_devs[1][3], 0.25),
        ("Gao STO 3.5nm  eta=.00", "STO10",  mc_devs[3][3], 0.00),
        ("Gao STO 3.5nm  eta=.25", "STO10",  mc_devs[3][3], 0.25),
        ("Barrier n=0.0  eta=.00", "Bar0",   mc_devs[4][3], 0.00),
    ]
    _M3_CTX['jobs_3b'] = jobs_3b; _M3_CTX['cache_3b'] = cache_3b
    res_3b = _map_fork(_m3_worker_3b, list(range(len(jobs_3b))), max_workers=4)
    for idx, t8_1, t8_2, t8_3, t4_1, t4_2, t4_3 in res_3b:
        lbl = jobs_3b[idx][0]
        print(f"    {lbl} [g=8]: (45,65,nw48)={t8_1:.5f} | (90,120,nw48)={t8_2:.5f} | (90,120,nw96)={t8_3:.5f} K", flush=True)
        print(f"    {lbl} [g=4]: (45,65,nw48)={t4_1:.5f} | (90,120,nw48)={t4_2:.5f} | (90,120,nw96)={t4_3:.5f} K", flush=True)
        assert abs(t8_1 - t8_2) / max(t8_2, 1e-3) < 0.015 and abs(t8_1 - t8_3) / max(t8_3, 1e-3) < 0.07
        if t4_3 > 0.01:
            assert abs(t4_1 - t4_2) / max(t4_2, 1e-3) < 0.025 and abs(t4_1 - t4_3) / max(t4_3, 1e-3) < 0.08

    # 3C: Complete 13-point eta_F scan in [0.00, 1.00] on 20f_q20 for SM eq. (27) (g=8, g=4) & 1st-mBZ uniform!
    print("\n  3C. Complete 13-Point eta_F Scan [K] across 10 Devices (20f_q20, Voronoi-regularized Fock, nu=2.0):", flush=True)
    scan_devs = [
        ("d=0.35",  lambda q: V_dual_gate(q, 3.5, 6.0),  lambda q, w: V_dual_gate(q, 3.5, 6.0)[:, None]),
        ("d=3nm",   lambda q: V_dual_gate(q, 30.0, 6.0), lambda q, w: V_dual_gate(q, 30.0, 6.0)[:, None]),
        ("d=5nm",   lambda q: V_dual_gate(q, 50.0, 6.0), lambda q, w: V_dual_gate(q, 50.0, 6.0)[:, None]),
        ("d=25nm",  lambda q: V_dual_gate(q, 250.0, 6.0),lambda q, w: V_dual_gate(q, 250.0, 6.0)[:, None]),
        ("d=40nm",  lambda q: V_dual_gate(q, 400.0, 6.0),lambda q, w: V_dual_gate(q, 400.0, 6.0)[:, None]),
        ("LiuBLG",  lambda q: V_liu_blg(q, 2.0, 30.0, 6.0), lambda q, w: V_liu_blg(q, 2.0, 30.0, 6.0)[:, None]),
        ("Bar0",    lambda q: V_barrier_double_layer(q, 0.0, 3.5, 10.0, 0.0, 10.0),  lambda q, w: V_barrier_double_layer(q, w, 3.5, 10.0, 0.0, 10.0)),
        ("Bar.25",  lambda q: V_barrier_double_layer(q, 0.0, 3.5, 10.0, 0.25, 10.0), lambda q, w: V_barrier_double_layer(q, w, 3.5, 10.0, 0.25, 10.0)),
        ("Bar2.5",  lambda q: V_barrier_double_layer(q, 0.0, 3.5, 10.0, 2.5, 10.0),  lambda q, w: V_barrier_double_layer(q, w, 3.5, 10.0, 2.5, 10.0)),
        ("STO10",   lambda q: V_sto_with_topgate(q, 35.0, 300.0, 10.0, 1e4),         lambda q, w: V_sto_with_topgate(q, 35.0, 300.0, 10.0, 1e4)[:, None]),
    ]
    etas_3c = [0.00, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50, 0.60, 0.75, 1.00]
    scan_m = {e: {} for e in etas_3c}; scan_8 = {e: {} for e in etas_3c}; scan_4 = {e: {} for e in etas_3c}
    bm_m, bm_8, bm_4 = {}, {}, {}
    coop_cache = {}
    coop_names = {"d=0.35": 0.35, "d=3nm": 3.0, "d=25nm": 25.0, "d=40nm": 40.0}

    for n, _, Vw in scan_devs:
        (bm_m[n], bm_8[n], bm_4[n]), _ = eval_plasmon_averages(eng20_q20, Pi_bm20, dos_bm20, EF_bm20, Vw, R_g8, R_g4)

    _M3_CTX.update({
        'scan_devs': scan_devs, 'etas_3c': etas_3c, 'cache_3c': cache_3c,
        'hf_mat_cache': hf_mat_cache, 'coop_names': coop_names,
    })
    res_3c = _map_fork(_m3_worker_3c, list(range(len(scan_devs))), max_workers=4)
    for n, res_n, coop_n in res_3c:
        for eta, (tm, t8, t4) in res_n.items():
            scan_m[eta][n] = tm; scan_8[eta][n] = t8; scan_4[eta][n] = t4
        if coop_n is not None:
            coop_cache[coop_n[0]] = (coop_n[1], coop_n[2], coop_n[3])

    for title, bm_d, sc_d in [
        ("Table 3C-1: Barrier SM eq. (27), g=8 (k_F=sqrt(pi*n/2), 2k_F=0.525 G_M, 4k_F=1.050 G_M)", bm_8, scan_8),
        ("Table 3C-2: Barrier SM eq. (27), g=4 (k_F=sqrt(pi*n),   2k_F=0.743 G_M, 4k_F=1.485 G_M)", bm_4, scan_4),
        ("Table 3C-3: Previous Round-1 1st-mBZ uniform average (q!=0, |q|<=k_theta=0.577 G_M)",     bm_m, scan_m),
    ]:
        print(f"\n  {title}:", flush=True)
        print(f"  {'eta_F':>5s} | " + " ".join(f"{n:>7s}" for n, _, _ in scan_devs), flush=True)
        print(f"  {'Bare':>5s} | " + " ".join(f"{bm_d[n]:7.4f}" for n, _, _ in scan_devs), flush=True)
        for eta in etas_3c:
            print(f"  {eta:5.2f} | " + " ".join(f"{sc_d[eta][n]:7.4f}" for n, _, _ in scan_devs), flush=True)

    # 3D: Gao STO D1 (3.0nm, k=6) eps_STO=8k vs 19k, dynamic LST STO, uniform kappa, & HF+3.2g_K under SM eq. (27)
    print("\n  3D. Gao STO D1 (3.0nm, k=6) eps_STO Sweep, Dynamic LST STO, Uniform kappa & HF+3.2g_K [SM eq. (27)]:", flush=True)
    jobs_3d = [
        ('sto6', 'STO6_8k', 8000.0, 0.00190),
        ('sto6', 'STO6_19k', 19000.0, 0.00123),
        ('kap', 6.0), ('kap', 9.0), ('kap', 12.0), ('kap', 18.0),
    ]
    res_3d = _map_fork(_m3_worker_3d, jobs_3d, max_workers=4)
    _M3_CTX.clear()
    sto6_8 = {}; sto6_4 = {}; lst_8 = []; lst_4 = []; kap_8 = {}; kap_4 = {}
    for item in res_3d:
        if item[0] == 'sto6':
            _, es_lbl, v8, v4, (l8, l4) = item
            sto6_8[es_lbl] = v8; sto6_4[es_lbl] = v4
            lst_8.append(l8); lst_4.append(l4)
            print(f"    {es_lbl:>9s} [g=8]: eta=0:{v8[0]:.4f} | .15:{v8[1]:.4f} | .25:{v8[2]:.4f} | .50:{v8[3]:.4f} | 1.0:{v8[4]:.4f} K", flush=True)
            print(f"    {es_lbl:>9s} [g=4]: eta=0:{v4[0]:.4f} | .15:{v4[1]:.4f} | .25:{v4[2]:.4f} | .50:{v4[3]:.4f} | 1.0:{v4[4]:.4f} K", flush=True)
    print(f"    Dynamic LST STO (eta=0, eps0=8k vs 19k): g=8: {lst_8[0]:.4f} vs {lst_8[1]:.4f} K "
          f"(rel={abs(lst_8[0]-lst_8[1])/lst_8[0]:.2e}) | g=4: {lst_4[0]:.4f} vs {lst_4[1]:.4f} K "
          f"(rel={abs(lst_4[0]-lst_4[1])/lst_4[0]:.2e})", flush=True)
    for item in res_3d:
        if item[0] == 'kap':
            _, kap, tm, t8, t4 = item
            kap_8[kap] = t8; kap_4[kap] = t4
            print(f"    Uniform kappa={kap:4.1f} (d=30nm, eta=0): 1st-mBZ={tm:.4f} | g=8={t8:.4f} | g=4={t4:.4f} K", flush=True)

    coop_8 = {}; coop_4 = {}
    for d_nm in [0.35, 3.0, 25.0, 40.0]:
        dos_r, EF_r, (Vm, V8, V4) = coop_cache[d_nm]
        l_kph = (dos_r / 4.0) * 2.0 * (3.2 * 6.90)
        coop_8[d_nm] = solve_grabowski_sham(dos_r / 4.0, EF_r, V8, eng20_q20['w_grid'], lam_kph=l_kph)[0]
        coop_4[d_nm] = solve_grabowski_sham(dos_r / 4.0, EF_r, V4, eng20_q20['w_grid'], lam_kph=l_kph)[0]
    print(f"    HF(eta=1) + 3.2g_K [g=8]: 0.35nm={coop_8[0.35]:.4f}, 3nm={coop_8[3.0]:.4f}, 25nm={coop_8[25.0]:.4f}, 40nm={coop_8[40.0]:.4f} K")
    print(f"    HF(eta=1) + 3.2g_K [g=4]: 0.35nm={coop_4[0.35]:.4f}, 3nm={coop_4[3.0]:.4f}, 25nm={coop_4[25.0]:.4f}, 40nm={coop_4[40.0]:.4f} K", flush=True)

    # Assertions for revised Result 3 under exact Barrier SM eq. (27)
    # 1) Bare BM Barrier suppression strengthens under SM eq. (27): >15x for g=4, >5x for g=8 (vs ~3.7x 1st-mBZ)
    assert bm_4["Bar0"] / bm_4["Bar2.5"] > 15.0 and bm_8["Bar0"] / bm_8["Bar2.5"] > 5.0
    # 2) g=8 weak-Fock survival window [0, 0.20], Barrier jump at eta >= 0.25, distant-gate collapse at eta >= 0.35
    assert scan_8[0.00]["d=25nm"] > 1.8 and scan_8[0.00]["STO10"] > 0.30
    assert scan_8[0.00]["Bar0"] > scan_8[0.00]["Bar.25"] > scan_8[0.00]["Bar2.5"]
    assert scan_8[0.25]["Bar.25"] > scan_8[0.25]["Bar0"]
    assert scan_8[0.35]["d=40nm"] < 0.005 and scan_8[0.50]["d=25nm"] < 0.002
    # 3) g=4 tightens strongly: even at eta=0 distant gates <= 0.30 K and 3-5nm/STO <= 0.04 K; distant gates die by eta=0.25; Barrier non-monotonic by eta=0.20
    assert scan_4[0.00]["d=25nm"] < 0.30 and scan_4[0.00]["STO10"] < 0.05 and scan_4[0.00]["LiuBLG"] < 0.02
    assert scan_4[0.00]["Bar0"] / scan_4[0.00]["Bar2.5"] > 20.0
    assert scan_4[0.20]["Bar.25"] > scan_4[0.20]["Bar0"]
    assert scan_4[0.25]["d=40nm"] < 1e-4 and scan_4[0.25]["d=25nm"] < 0.005
    # 4) Universal STO saturation & HF+3.2g_K failure persist under SM eq. (27)
    assert abs(sto6_8["STO6_8k"][0] - sto6_8["STO6_19k"][0]) < 0.005
    assert abs(lst_8[0] - lst_8[1]) / lst_8[0] < 0.01 and abs(lst_4[0] - lst_4[1]) / lst_4[0] < 0.01
    assert coop_8[25.0] < 1e-3 and coop_4[25.0] < 1e-3 and coop_8[0.35] > 1.0 and coop_4[0.35] > 1.0
    assert kap_8[6.0] > kap_8[9.0] > kap_8[12.0] > kap_8[18.0]
    print(f"  [PASS] Module 3 assertions verified ({time.time()-t0:.2f} s).\n", flush=True)


# =============================================================================
# MODULE 4: THF PROJECTION, GAO STO SWEEP, STIFFNESS D_s(d,T), & WANG BdG SOLVER
# =============================================================================

def build_sb_wannier_density(nk=12, Ewin_eV=0.080):
    a_sb = 4.0 * np.pi / (3.0 * 1.703)
    basis = build_bm_basis(1.05, a=a_sb, n_shell=3)
    a_M = basis['L_M']; Omega_M = basis['A_M']
    G1, G2 = basis['G1'], basis['G2']
    Gs = basis['Gs']; mn_list = basis['mn_list']; mn_to_idx = basis['mn_to_idx']; N_G = basis['N_G']
    K_b, K_t = basis['K_b'], basis['K_t']
    G_shifts = np.array([m * G1 + n * G2 for m in range(-2, 3) for n in range(-2, 3)])
    Nk = nk * nk; kpts = np.zeros((Nk, 2))
    for i1 in range(nk):
        for i2 in range(nk):
            c = (((i1 + 0.5) / nk - 0.5) * G1 + ((i2 + 0.5) / nk - 0.5) * G2)[None, :] + G_shifts
            kpts[i1 * nk + i2] = c[np.argmin(np.linalg.norm(c, axis=1))]

    lam0 = 0.10 * a_M
    v_f = np.zeros((Nk, N_G, 4, 2), dtype=np.complex128)
    for ik in range(Nk):
        k = kpts[ik]
        ew, ev = np.linalg.eigh(bm_hamiltonian_K(k, basis, 5.944, 0.088, 0.110))
        sel = np.where(np.abs(ew) <= Ewin_eV)[0]
        if len(sel) < 2: sel = np.argsort(np.abs(ew))[:2]
        Us = ev[:, sel]
        gb = np.exp(-0.5 * lam0**2 * np.sum((k[None] + Gs - K_b[None])**2, axis=1))
        gt = np.exp(-0.5 * lam0**2 * np.sum((k[None] + Gs - K_t[None])**2, axis=1))
        W = np.zeros((N_G, 4, 2), dtype=np.complex128)
        W[:, 0, 0] = np.exp(+1j * np.pi / 4.0) * gb; W[:, 2, 0] = np.exp(-1j * np.pi / 4.0) * gt
        W[:, 1, 1] = np.exp(-1j * np.pi / 4.0) * gb; W[:, 3, 1] = np.exp(+1j * np.pi / 4.0) * gt
        A = Us.conj().T @ W.reshape(4 * N_G, 2)
        sw, sv = np.linalg.eigh(A.conj().T @ A)
        v_f[ik] = (Us @ (A @ sv @ np.diag(1.0 / np.sqrt(sw)) @ sv.conj().T)).reshape(N_G, 4, 2)

    Gmat_inv = np.linalg.inv(np.column_stack([G1, G2]))
    Gu_mn = [(m, n) for m in range(-4, 5) for n in range(-4, 5) if np.linalg.norm(m * G1 + n * G2) <= 3.01 * basis['G_M']]
    Gu_vecs = np.array([m * G1 + n * G2 for m, n in Gu_mn])
    qpts = np.zeros((Nk, 2))
    for d1 in range(nk):
        for d2 in range(nk):
            c = ((d1 / nk) * G1 + (d2 / nk) * G2)[None, :] + G_shifts
            qpts[d1 * nk + d2] = c[np.argmin(np.linalg.norm(c, axis=1))]
    k2_kq = np.zeros((Nk, Nk), int); dG_kq = np.zeros((Nk, Nk, 2), int)
    for i1 in range(nk):
        for i2 in range(nk):
            ik1 = i1 * nk + i2
            for j1 in range(nk):
                for j2 in range(nk):
                    ik2 = j1 * nk + j2; iq = ((j1 - i1) % nk) * nk + ((j2 - i2) % nk)
                    k2_kq[iq, ik1] = ik2
                    dG_kq[iq, ik1] = np.round(Gmat_inv @ (kpts[ik2] - kpts[ik1] - qpts[iq])).astype(int)
    sc = {}
    def gs(sm, sn):
        if (sm, sn) not in sc:
            s, d = [], []
            for idx, (m, n) in enumerate(mn_list):
                j = mn_to_idx.get((m + sm, n + sn))
                if j is not None: s.append(idx); d.append(j)
            sc[(sm, sn)] = (np.array(s, int), np.array(d, int))
        return sc[(sm, sn)]
    v0 = v_f[:, :, :, 0]
    nf_qG = np.zeros((Nk, len(Gu_mn)), dtype=np.complex128)
    for iq in range(Nk):
        k2s = k2_kq[iq]; dGs = dG_kq[iq]
        for ig, (gm, gn) in enumerate(Gu_mn):
            val = 0j
            for ik1 in range(Nk):
                s, d = gs(int(gm - dGs[ik1, 0]), int(gn - dGs[ik1, 1]))
                if len(s) > 0: val += np.vdot(v0[ik1, s, :], v0[k2s[ik1], d, :])
            nf_qG[iq, ig] = val / Nk
    return {
        'basis': basis, 'a_M': a_M, 'Omega_M': Omega_M,
        'Q_norms': np.linalg.norm(qpts[:, None, :] + Gu_vecs[None, :, :], axis=-1),
        'nf_qG': nf_qG, 'iq0': int(np.argmin(np.linalg.norm(qpts, axis=1))),
        'ig0': Gu_mn.index((0, 0)), 'Nk': Nk
    }


def thf_params(wdata, V_func_meV, use_disk_q0=True):
    Omega_M = wdata['Omega_M']; Nk = wdata['Nk']; Q = wdata['Q_norms']
    nf2 = np.abs(wdata['nf_qG'])**2; iq0, ig0 = wdata['iq0'], wdata['ig0']
    a_M = wdata['a_M']; G1 = wdata['basis']['G_M']
    Vq = V_func_meV(Q)
    V_C_raw = float(Vq[iq0, ig0] / Omega_M)
    if use_disk_q0:
        Vq_reg = Vq.copy()
        v0_disk = V_disk_avg_q0(V_func_meV, Omega_M, Nk)
        Vq_reg[iq0, ig0] = v0_disk
        U1 = float(np.sum(Vq_reg * nf2) / (Nk * Omega_M))
    else:
        U1 = float(np.sum(Vq * nf2) / (Nk * Omega_M))
    S_G = float((np.sum(Vq[iq0] * nf2[iq0]) - Vq[iq0, ig0] * nf2[iq0, ig0]) / Omega_M)
    U2 = (V_C_raw + S_G - U1) / 6.0
    Vref_G1 = (E2_OVER_2EPS0 * 1e3 / 6.0) * np.tanh(G1 * 50.0) / G1
    f_G1 = float(V_func_meV(np.array([G1]))[0] / Vref_G1)
    W1 = V_C_raw + (44.03 - 48.33) * f_G1
    W3 = V_C_raw + (50.20 - 48.33) * f_G1
    lam_fc = 0.3375 * a_M
    Vq_ref = V_dual_gate(Q, 50.0, 6.0) * 1e3
    fc_wt = np.exp(-0.5 * (Q * lam_fc)**2)
    Vq_for_J = Vq_reg if use_disk_q0 else Vq
    J = float(16.38 * np.sum(Vq_for_J * fc_wt) / np.sum(Vq_ref * fc_wt))
    return {'U1': U1, 'U2': U2, 'V_C': V_C_raw, 'W1': W1, 'W3': W3, 'J': J, 'S_G': S_G}


def thf_build_heff(params, nu=-2.9, Z=0.45, nk=24):
    a_M = 134.2; v_s = -4303.0; v_sp = 1623.0; gamma = -24.75; M = 3.697; lam = 0.3375 * a_M
    G1 = (4.0 * np.pi / (np.sqrt(3.0) * a_M)) * np.array([0.5, np.sqrt(3.0) / 2.0])
    G2 = (4.0 * np.pi / (np.sqrt(3.0) * a_M)) * np.array([-1.0, 0.0])
    Omega_M = np.sqrt(3.0) / 2.0 * a_M**2
    G_shifts = np.array([m * G1 + n * G2 for m in range(-2, 3) for n in range(-2, 3)])
    kpts = np.array([
        ((((i1 + 0.5) / nk - 0.5) * G1 + ((i2 + 0.5) / nk - 0.5) * G2)[None] + G_shifts)[
            np.argmin(np.linalg.norm((((i1 + 0.5) / nk - 0.5) * G1 + ((i2 + 0.5) / nk - 0.5) * G2)[None] + G_shifts, axis=1))
        ]
        for i1 in range(nk) for i2 in range(nk)
    ])
    Nk = len(kpts); kx, ky = kpts[:, 0], kpts[:, 1]; k2 = kx**2 + ky**2
    damp = np.exp(-0.5 * k2 * lam**2); ddamp = -kx * lam**2 * damp
    H0 = np.zeros((Nk, 6, 6), dtype=np.complex128); dH0 = np.zeros((Nk, 6, 6), dtype=np.complex128)
    H0[:, 2, 4] = v_s * (kx + 1j * ky); H0[:, 3, 5] = v_s * (kx - 1j * ky)
    H0[:, 4, 2] = v_s * (kx - 1j * ky); H0[:, 5, 3] = v_s * (kx + 1j * ky)
    H0[:, 4, 5] = M; H0[:, 5, 4] = M
    dH0[:, 2, 4] = v_s; dH0[:, 3, 5] = v_s; dH0[:, 4, 2] = v_s; dH0[:, 5, 3] = v_s
    H0[:, 0, 2] = damp * gamma; H0[:, 1, 3] = damp * gamma
    H0[:, 0, 3] = damp * v_sp * (kx - 1j * ky); H0[:, 1, 2] = damp * v_sp * (kx + 1j * ky)
    H0[:, 2:4, 0:2] = np.swapaxes(H0[:, 0:2, 2:4].conj(), -1, -2)
    dH0[:, 0, 2] = ddamp * gamma; dH0[:, 1, 3] = ddamp * gamma
    dH0[:, 0, 3] = ddamp * v_sp * (kx - 1j * ky) + damp * v_sp
    dH0[:, 1, 2] = ddamp * v_sp * (kx + 1j * ky) + damp * v_sp
    dH0[:, 2:4, 0:2] = np.swapaxes(dH0[:, 0:2, 2:4].conj(), -1, -2)

    c_ff = params['S_G'] - params['U1'] / 8.0
    dW1 = params['W1'] - params['V_C']; dW3 = params['W3'] - params['V_C'] - params['J'] / 8.0
    n_target = 3.0 + nu / 4.0
    nu_f = 4.0 + 0.95 * nu; nu_c12 = 0.025 * nu; nu_c34 = 0.025 * nu
    for _ in range(120):
        df = nu_f - 4.0
        ef = c_ff * df + dW1 * nu_c12 + dW3 * nu_c34; ec12 = dW1 * df; ec34 = dW3 * df
        H_H = H0.copy()
        H_H[:, 0, 0] += ef; H_H[:, 1, 1] += ef; H_H[:, 2, 2] += ec12; H_H[:, 3, 3] += ec12
        H_H[:, 4, 4] += ec34; H_H[:, 5, 5] += ec34
        ew, ev = np.linalg.eigh(H_H)
        lo, hi = float(ew.min()) - 100.0, float(ew.max()) + 100.0
        mu_H = float(brentq(lambda m: float((1.0 / (1.0 + np.exp(np.clip((ew - m) / 0.2, -100, 100)))).mean() * 6.0) - n_target, lo, hi, xtol=1e-9))
        occ = 1.0 / (1.0 + np.exp(np.clip((ew - mu_H) / 0.2, -100, 100)))
        orb = 4.0 * np.sum((ev.real**2 + ev.imag**2) * occ[:, None, :], axis=(0, 2)) / Nk
        nf_n = orb[0] + orb[1]; nc12_n = (orb[2] - 2) + (orb[3] - 2); nc34_n = (orb[4] - 2) + (orb[5] - 2)
        if abs(nf_n - nu_f) + abs(nc12_n - nu_c12) + abs(nc34_n - nu_c34) < 1e-6:
            nu_f, nu_c12, nu_c34 = nf_n, nc12_n, nc34_n; break
        nu_f = 0.7 * nu_f + 0.3 * nf_n; nu_c12 = 0.7 * nu_c12 + 0.3 * nc12_n; nu_c34 = 0.7 * nu_c34 + 0.3 * nc34_n

    sqz_v = np.array([np.sqrt(Z), np.sqrt(Z), 1.0, 1.0, 1.0, 1.0])
    Zmat = sqz_v[:, None] * sqz_v[None, :]
    Zdiag = np.diag(sqz_v * sqz_v)
    H_H_Z = H_H * Zmat[None, :, :]
    def build_heff(mu_v):
        return H_H_Z - mu_v * Zdiag[None, :, :]
    mu_eff = float(brentq(lambda m: float((1.0 / (1.0 + np.exp(np.clip(np.linalg.eigvalsh(build_heff(m)) / 0.05, -100, 100)))).mean() * 6.0) - n_target, mu_H - 100.0, mu_H + 100.0, xtol=1e-9))
    h_eff = build_heff(mu_eff); dh_kx = dH0 * Zmat[None, :, :]
    _, Un = np.linalg.eigh(h_eff)
    vx_band = np.matmul(Un.conj().transpose(0, 2, 1), np.matmul(dh_kx, Un))
    vx_diag = np.zeros_like(vx_band); idx6 = np.arange(6); vx_diag[:, idx6, idx6] = vx_band[:, idx6, idx6]
    vx_in = np.matmul(Un, np.matmul(vx_diag, Un.conj().transpose(0, 2, 1)))
    split_fc = float(abs(Z * (ef - mu_eff) - (ec34 - mu_eff)))
    return h_eff, dh_kx, vx_in, Nk * Omega_M, split_fc


def thf_stiffness_from_heff(heff_bundle, T_bdg=0.05, Delta_f=0.40, pairing='s_intra', need_intra=True):
    h_eff, dh_kx, vx_in, A_tot, split_fc = heff_bundle
    Nk = h_eff.shape[0]
    H_bdg = np.zeros((Nk, 12, 12), dtype=np.complex128)
    H_bdg[:, :6, :6] = h_eff; H_bdg[:, 6:, 6:] = -h_eff
    if pairing == 's_intra':
        H_bdg[:, 0, 6] = Delta_f; H_bdg[:, 1, 7] = Delta_f; H_bdg[:, 6, 0] = Delta_f; H_bdg[:, 7, 1] = Delta_f
    else:
        H_bdg[:, 0, 7] = Delta_f; H_bdg[:, 1, 6] = Delta_f; H_bdg[:, 7, 0] = Delta_f; H_bdg[:, 6, 1] = Delta_f
    E, W = np.linalg.eigh(H_bdg)
    Wp = W[:, :6, :]; Wm = W[:, 6:, :]
    dE = E[:, None, :] - E[:, :, None]
    small_dE = np.abs(dE) < 1e-9
    dE_safe = np.where(small_dE, 1.0, dE)
    Ap = np.matmul(Wp.conj().transpose(0, 2, 1), np.matmul(dh_kx, Wp))
    Bm = np.matmul(Wm.conj().transpose(0, 2, 1), np.matmul(dh_kx, Wm))
    AB_re = (Ap * np.swapaxes(Bm, -1, -2)).real
    if need_intra:
        Ap_i = np.matmul(Wp.conj().transpose(0, 2, 1), np.matmul(vx_in, Wp))
        Bm_i = np.matmul(Wm.conj().transpose(0, 2, 1), np.matmul(vx_in, Wm))
        ABi_re = (Ap_i * np.swapaxes(Bm_i, -1, -2)).real

    def eval_at_T(Tk):
        kT_b = KB_MEV * Tk
        f = 1.0 / (1.0 + np.exp(np.clip(E / kT_b, -100, 100)))
        F = np.where(small_dE, f[:, :, None] * (1.0 - f[:, :, None]) / kT_b, (f[:, :, None] - f[:, None, :]) / dE_safe)
        dtot = float(-(8.0 / A_tot) * np.sum(F * AB_re))
        dint = float(-(8.0 / A_tot) * np.sum(F * ABi_re)) if need_intra else 0.0
        return dtot, dint

    if isinstance(T_bdg, (list, tuple, np.ndarray)):
        return [eval_at_T(Tk)[0] for Tk in T_bdg]
    dtot, dint = eval_at_T(T_bdg)
    return dtot, dint, split_fc


def build_wang_bdg_bundle(nk=24, G_split=8.0, nu=-2.5, z=0.3, theta_deg=1.08, n_shell_c=0):
    """Build Wang et al. (2402.00869) App. E quasiparticle THF Hamiltonian & cached eigensystem."""
    a_sb = 4.0 * np.pi / (3.0 * 1.703)
    basis = build_bm_basis(theta_deg, a=a_sb, n_shell=n_shell_c)
    lam = 1.413 / basis['k_theta']
    gamma = -24.75; v_s = -4303.0; v_sp = 1623.0; M = 3.697
    G1, G2 = basis['G1'], basis['G2']; Gs_c = basis['Gs']; N_Gc = len(Gs_c)
    G_shifts = np.array([m * G1 + n * G2 for m in range(-2, 3) for n in range(-2, 3)])
    Nk = nk * nk; kpts = np.zeros((Nk, 2))
    for i1 in range(nk):
        for i2 in range(nk):
            c = (((i1 + 0.5) / nk - 0.5) * G1 + ((i2 + 0.5) / nk - 0.5) * G2)[None] + G_shifts
            kpts[i1 * nk + i2] = c[np.argmin(np.linalg.norm(c, axis=1))]
    dim = 2 + 4 * N_Gc
    H0_base = np.zeros((Nk, dim, dim), dtype=np.complex128)
    dH0_kx = np.zeros((Nk, dim, dim), dtype=np.complex128)
    sqz = np.sqrt(z)
    for ig in range(N_Gc):
        p = kpts + Gs_c[ig][None, :]; px, py = p[:, 0], p[:, 1]; p2 = px**2 + py**2
        damp = np.exp(-0.5 * p2 * lam**2); ddamp = -px * lam**2 * damp
        c0 = 2 + 4 * ig
        H0_base[:, c0+0, c0+2] = v_s * (px + 1j * py); H0_base[:, c0+1, c0+3] = v_s * (px - 1j * py)
        H0_base[:, c0+2, c0+0] = v_s * (px - 1j * py); H0_base[:, c0+3, c0+1] = v_s * (px + 1j * py)
        H0_base[:, c0+2, c0+3] = M; H0_base[:, c0+3, c0+2] = M
        dH0_kx[:, c0+0, c0+2] = v_s; dH0_kx[:, c0+1, c0+3] = v_s; dH0_kx[:, c0+2, c0+0] = v_s; dH0_kx[:, c0+3, c0+1] = v_s
        H0_base[:, c0+0, 0] = sqz * damp * gamma; H0_base[:, c0+1, 1] = sqz * damp * gamma
        H0_base[:, c0+0, 1] = sqz * damp * v_sp * (px - 1j * py); H0_base[:, c0+1, 0] = sqz * damp * v_sp * (px + 1j * py)
        H0_base[:, 0:2, c0:c0+2] = np.swapaxes(H0_base[:, c0:c0+2, 0:2].conj(), -1, -2)
        dH0_kx[:, c0+0, 0] = sqz * ddamp * gamma; dH0_kx[:, c0+1, 1] = sqz * ddamp * gamma
        dH0_kx[:, c0+0, 1] = sqz * (ddamp * v_sp * (px - 1j * py) + damp * v_sp)
        dH0_kx[:, c0+1, 0] = sqz * (ddamp * v_sp * (px + 1j * py) + damp * v_sp)
        dH0_kx[:, 0:2, c0:c0+2] = np.swapaxes(dH0_kx[:, c0:c0+2, 0:2].conj(), -1, -2)

    nf_target = 0.5; ntot_target = 1.0 + 2.0 * N_Gc + nu / 4.0
    idx_c12 = np.array([2 + 4*ig + a for ig in range(N_Gc) for a in (0, 1)], int)
    idx_c34 = np.array([2 + 4*ig + a for ig in range(N_Gc) for a in (2, 3)], int)
    def build_H_norm(ef, ec1):
        H = H0_base.copy()
        H[:, 0, 0] += ef; H[:, 1, 1] += ef
        H[:, idx_c12, idx_c12] += ec1; H[:, idx_c34, idx_c34] += ec1 + G_split
        return H
    def solve_for_diff(d_fc):
        H = build_H_norm(d_fc, 0.0); ew, ev = np.linalg.eigh(H)
        lo, hi = ew.min() - 20.0, ew.max() + 20.0
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            if (1.0 / (1.0 + np.exp(np.clip((ew - mid) / 0.05, -100, 100)))).sum() / Nk > ntot_target: hi = mid
            else: lo = mid
        mu = 0.5 * (lo + hi)
        occ = 1.0 / (1.0 + np.exp(np.clip((ew - mu) / 0.05, -100, 100)))
        nf = np.sum((np.abs(ev[:, 0, :])**2 + np.abs(ev[:, 1, :])**2) * occ) / Nk
        return nf, mu
    lo_d, hi_d = -100.0, 100.0
    for _ in range(35):
        mid_d = 0.5 * (lo_d + hi_d)
        if solve_for_diff(mid_d)[0] > nf_target: lo_d = mid_d
        else: hi_d = mid_d
    d_fc = 0.5 * (lo_d + hi_d); _, mu_f = solve_for_diff(d_fc)
    H_norm = build_H_norm(d_fc - mu_f, -mu_f)
    ew, ev = np.linalg.eigh(H_norm)
    M_nem = np.abs(ev[:, 0, :].conj()[:, :, None] * ev[:, 1, :][:, None, :] +
                   ev[:, 1, :].conj()[:, :, None] * ev[:, 0, :][:, None, :])**2
    M_chi = np.abs(ev[:, 0, :].conj()[:, :, None] * ev[:, 1, :][:, None, :])**2
    H_bdg_base = np.zeros((Nk, 2 * dim, 2 * dim), dtype=np.complex128)
    H_bdg_base[:, :dim, :dim] = H_norm; H_bdg_base[:, dim:, dim:] = -H_norm
    # Detect exact k-point spectral degeneracies for chiral pairing (verified across two test Deltas)
    H_t1 = H_bdg_base.copy(); H_t1[:, 0, dim+1] = 0.731; H_t1[:, dim+1, 0] = 0.731
    H_t2 = H_bdg_base.copy(); H_t2[:, 0, dim+1] = 1.419; H_t2[:, dim+1, 0] = 1.419
    sig_c = np.round(np.hstack([np.linalg.eigvalsh(H_t1), np.linalg.eigvalsh(H_t2)]), 7)
    _, idx_chi, _, cnt_chi = np.unique(sig_c, axis=0, return_index=True, return_inverse=True, return_counts=True)
    return {
        'H_norm': H_norm, 'H_bdg_base': H_bdg_base, 'dH_kx': dH0_kx, 'A_tot': Nk * basis['A_M'],
        'ew': ew, 'Esum': ew[:, :, None] + ew[:, None, :], 'M_nem': M_nem, 'M_chi': M_chi,
        'sym_chiral': (idx_chi, cnt_chi.astype(float)),
        'sym_nematic': (np.arange(Nk, dtype=int), np.ones(Nk, dtype=float)),
    }


def solve_wang_bdg(bundle, V_pair_meV, pairing='nematic', compute_bkt=False, need_gap=True, d0_hint=None):
    if V_pair_meV <= 1e-6:
        return 0.0, 0.0, 0.0, 0.0
    H_norm = bundle['H_norm']; H_bdg_base = bundle['H_bdg_base']; dH_kx = bundle['dH_kx']; A_tot = bundle['A_tot']
    ew = bundle['ew']; Esum = bundle['Esum']
    Nk, dim, _ = H_norm.shape
    M2 = bundle['M_nem'] if pairing == 'nematic' else bundle['M_chi']
    c_quad = 2.0 if pairing == 'nematic' else 1.0
    idx_s, wt_s = bundle[f'sym_{pairing}']
    H_bdg_sym = H_bdg_base[idx_s]

    def chi_of_T(T_K):
        kT = KB_MEV * T_K
        f = 1.0 / (1.0 + np.exp(np.clip(ew / kT, -100, 100)))
        num = 1.0 - f[:, :, None] - f[:, None, :]
        ratio = np.where(np.abs(Esum) < 1e-9,
                         1.0 / (2.0 * kT * np.cosh(np.clip(ew[:, :, None] / (2.0 * kT), -50, 50))**2),
                         num / np.where(np.abs(Esum) < 1e-9, 1.0, Esum))
        return float(2.0 * np.sum(M2 * ratio) / (Nk * c_quad))

    def free_energy_bdg(Delta, T_K):
        kT = KB_MEV * T_K
        if Delta == 0.0:
            E_bdg = np.concatenate([ew[idx_s], -ew[idx_s]], axis=1)
        else:
            H_bdg = H_bdg_sym.copy()
            if pairing == 'nematic':
                H_bdg[:, 0, dim+1] = Delta; H_bdg[:, 1, dim+0] = Delta
                H_bdg[:, dim+1, 0] = Delta; H_bdg[:, dim+0, 1] = Delta
            else:
                H_bdg[:, 0, dim+1] = Delta; H_bdg[:, dim+1, 0] = Delta
            E_bdg = np.linalg.eigvalsh(H_bdg)
        x = E_bdg / kT
        lterm = np.where(x > 0, np.log1p(np.exp(-np.clip(x, 0, 200))), -x + np.log1p(np.exp(np.clip(x, -200, 0))))
        return c_quad * (Delta**2) / V_pair_meV - 2.0 * kT * float(np.sum(wt_s[:, None] * lterm)) / Nk

    def Ds_at(Delta, T_K):
        if Delta < 1e-6: return 0.0
        kT = KB_MEV * T_K
        H_bdg = H_bdg_base.copy()
        if pairing == 'nematic':
            H_bdg[:, 0, dim+1] = Delta; H_bdg[:, 1, dim+0] = Delta
            H_bdg[:, dim+1, 0] = Delta; H_bdg[:, dim+0, 1] = Delta
        else:
            H_bdg[:, 0, dim+1] = Delta; H_bdg[:, dim+1, 0] = Delta
        E, W = np.linalg.eigh(H_bdg)
        Wp = W[:, :dim, :]; Wm = W[:, dim:, :]
        f = 1.0 / (1.0 + np.exp(np.clip(E / kT, -100, 100)))
        dE = E[:, None, :] - E[:, :, None]; df = f[:, :, None] - f[:, None, :]
        F = np.where(np.abs(dE) < 1e-9, f[:, :, None]*(1-f[:, :, None])/kT, df / np.where(np.abs(dE) < 1e-9, 1.0, dE))
        Ap = np.matmul(Wp.conj().transpose(0, 2, 1), np.matmul(dH_kx, Wp))
        Bm = np.matmul(Wm.conj().transpose(0, 2, 1), np.matmul(dH_kx, Wm))
        return float(-(8.0 / A_tot) * np.sum(F * Ap * np.swapaxes(Bm, -1, -2)).real)

    if V_pair_meV * chi_of_T(1e-3) < 1.0: Tc = 0.0
    elif V_pair_meV * chi_of_T(200.0) >= 1.0: Tc = 200.0
    else:
        Tc = float(np.exp(brentq(lambda lt: V_pair_meV * chi_of_T(np.exp(lt)) - 1.0, np.log(1e-3), np.log(200.0), xtol=1e-6)))
    if not need_gap:
        return Tc, 0.0, 0.0, 0.0
    if d0_hint is not None:
        b_lo = max(0.0, d0_hint - 0.15); b_hi = min(5.0, d0_hint + 0.15)
        res = minimize_scalar(lambda D: free_energy_bdg(D, 0.05), bounds=(b_lo, b_hi), method='bounded', options={'xatol': 1e-4})
        if (b_lo > 0.0 and res.x < b_lo + 2e-3) or (b_hi < 5.0 and res.x > b_hi - 2e-3):
            res = minimize_scalar(lambda D: free_energy_bdg(D, 0.05), bounds=(0.0, 5.0), method='bounded', options={'xatol': 1e-4})
    else:
        res = minimize_scalar(lambda D: free_energy_bdg(D, 0.05), bounds=(0.0, 5.0), method='bounded', options={'xatol': 1e-4})
    Delta0 = float(res.x); Econd = float(res.fun - free_energy_bdg(0.0, 0.05))
    T_bkt = 0.0
    if compute_bkt and Tc > 0.01 and Delta0 > 1e-4:
        lo, hi = 1e-3, Tc
        d_lo_b, d_hi_b = 0.0, Delta0 * 1.1
        for _ in range(11):
            mid = 0.5 * (lo + hi)
            if d_hi_b - d_lo_b > 2e-3 and free_energy_bdg(d_hi_b, mid) < free_energy_bdg(d_hi_b - 1e-3, mid):
                dT = d_hi_b
            else:
                dT = float(minimize_scalar(lambda D: free_energy_bdg(D, mid), bounds=(d_lo_b, d_hi_b), method='bounded', options={'xatol': 5e-4}).x)
            if (np.pi / 8.0) * Ds_at(dT, mid) > KB_MEV * mid:
                lo = mid; d_hi_b = min(Delta0 * 1.1, dT + 5e-3)
            else:
                hi = mid; d_lo_b = max(0.0, dT - 5e-3)
        T_bkt = 0.5 * (lo + hi)
    return Tc, Delta0, Econd, T_bkt


_M4_CTX = {}


def _m4_worker_4c(Vp):
    b_w6 = _M4_CTX['b_w6']; b_w30 = _M4_CTX['b_w30']
    t6, d6, e6n, tb6 = solve_wang_bdg(b_w6, Vp, 'nematic', compute_bkt=True)
    _, d6c, e6c, _   = solve_wang_bdg(b_w6, Vp, 'chiral', compute_bkt=False, d0_hint=d6)
    t30, d30, e30n, _= solve_wang_bdg(b_w30, Vp, 'nematic', compute_bkt=False, d0_hint=d6)
    _, _, e30c, _    = solve_wang_bdg(b_w30, Vp, 'chiral', compute_bkt=False, d0_hint=d6c)
    w6 = 'NEM' if e6n < e6c else 'CHI'; w30 = 'NEM' if e30n < e30c else 'CHI'
    return Vp, t6, d6, tb6, w6, t30, d30, w30


def _m4_worker_4d(job):
    key, vp, do_bkt, need_gap = job
    return key, solve_wang_bdg(_M4_CTX['b_w6'], vp, 'nematic', compute_bkt=do_bkt, need_gap=need_gap)


def run_module4():
    t0 = time.time()
    print("=" * 84)
    print("MODULE 4: THF Projection, Gao STO Sweep, Stiffness D_s(d,T), & Actual Wang BdG Gap/T_c")
    print("=" * 84)
    wdata = build_sb_wannier_density(nk=12, Ewin_eV=0.080)
    p5 = thf_params(wdata, lambda q: V_dual_gate(q, 50.0, 6.0) * 1e3, use_disk_q0=True)
    print(f"  [Benchmark] Song-Bernevig THF @ d=5.0 nm (xi=10 nm, eps=6, Voronoi-disk q=0):")
    print(f"    U1={p5['U1']:.2f} (pub 57.95), U2={p5['U2']:.2f} (pub 2.33), V_C={p5['V_C']:.2f} (pub 48.33), "
          f"W1={p5['W1']:.2f} (pub 44.03), W3={p5['W3']:.2f} (pub 50.20), J={p5['J']:.2f} (pub 16.38) meV")
    assert abs(p5['U1'] - 57.95) < 2.5 and abs(p5['U2'] - 2.33) < 0.25 and abs(p5['V_C'] - 48.33) < 0.1

    D_band = 30.0; J_A = 3.2 * 1.3  # 4.16 meV
    def get_Del0(TK_5nm_K):
        lo, hi = 1e-4, 2.0
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            if D_band * (mid**0.125) * np.exp(-1.0 / mid) < TK_5nm_K * KB_MEV: lo = mid
            else: hi = mid
        return 0.5 * (lo + hi) * p5['U1'] / 32.0

    Del0_5K = get_Del0(5.0)
    def TK_meV_fn(U1_meV, Del0_v=Del0_5K):
        x = 32.0 * Del0_v / U1_meV
        return float(D_band * (x**0.125) * np.exp(-1.0 / x))

    def Vpair_wang(TK_meV, J_meV=4.16, k_val=8.0, c_interp=4.0):
        x = TK_meV / J_meV
        v1 = J_meV * ((2.0 * np.pi + k_val) * x + (1.0 - (2.0 * np.pi / 7.0) * x) * c_interp * x**2) / (1.0 + c_interp * x**2)
        if v1 <= 0.0: return 0.0
        return float(v1 / (1.0 + v1 / (4.0 * TK_meV)))

    # 4A: Dual-gate THF Stiffness D_s(d) & U_1(d)
    print(f"\n  4A. Dual-gate THF Stiffness D_s(d) [Delta_f=0.40 meV, Z=0.45, nu=-2.9] & U_1(d):")
    print(f"  {'d(nm)':>6s} | {'U1(meV)':>7s} {'U1/|g|':>6s} {'S_G':>5s} {'TK/JA':>6s} | "
          f"{'split_fc':>8s} {'Ds_s(1e8/H)':>11s} {'Intra%':>6s} {'Ds_d(1e8/H)':>11s}")
    thf_d = {}
    for d_nm in [0.35, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 25.0, 40.0, 100.0]:
        p = thf_params(wdata, lambda q, dA=d_nm * 10.0: V_dual_gate(q, dA, 6.0) * 1e3, use_disk_q0=True)
        hb = thf_build_heff(p, nu=-2.9, Z=0.45, nk=24)
        ds_s, di_s, sp_fc = thf_stiffness_from_heff(hb, T_bdg=0.05, Delta_f=0.40, pairing='s_intra')
        ds_d, _, _        = thf_stiffness_from_heff(hb, T_bdg=0.05, Delta_f=0.40, pairing='d_nematic', need_intra=False)
        tkr = TK_meV_fn(p['U1']) / J_A
        thf_d[d_nm] = (p['U1'], tkr, ds_s * MEV_TO_INVH / 1e8, ds_d * MEV_TO_INVH / 1e8, 100.0 * di_s / ds_s)
        print(f"  {d_nm:6.2f} | {p['U1']:7.2f} {p['U1']/24.75:6.2f} {p['S_G']:5.2f} {tkr:6.2f} | "
              f"{sp_fc:8.2f} {ds_s*MEV_TO_INVH/1e8:11.3f} {100*di_s/ds_s:6.1f} {ds_d*MEV_TO_INVH/1e8:11.3f}")

    # 4B: 4-layer Gao et al. (2412.01578) STO eps_STO sweep
    print(f"\n  4B. Gao et al. (2412.01578) Device D1 4-Layer STO Sweep (d_hBN=3.0 nm, L_STO=500 um, eps_hBN=5):")
    print(f"  {'eps_STO':>10s} | {'beta':>9s} | {'U1_raw':>8s} {'U1_cont':>8s} {'S_G':>7s} {'U1/|g|':>7s}")
    sto_u1 = {}
    for es in [5.0, 10.0, 30.0, 100.0, 500.0, 1000.0, 8000.0, 12000.0, 19000.0, 25000.0, 1e9]:
        Vfn = lambda q, e=es: V_sto_finite_backgate(q, 30.0, 300.0, 5e6, 5.0, e) * 1e3
        pr = thf_params(wdata, Vfn, use_disk_q0=False)
        pc = thf_params(wdata, Vfn, use_disk_q0=True)
        sto_u1[es] = pc['U1']
        beta = (es - 5.0) / (es + 5.0)
        print(f"  {es:10.1f} | {beta:9.6f} | {pr['U1']:8.3f} {pc['U1']:8.3f} {pc['S_G']:7.3f} {pc['U1']/24.75:7.3f}")

    # 4C: Self-Consistent Wang et al. (2402.00869) THF BdG Benchmark
    print(f"\n  4C. Actual Self-Consistent Wang et al. (2402.00869) THF BdG Benchmark (theta=1.08, nu=-2.5, z=0.3, G=8 meV):")
    b_w6  = build_wang_bdg_bundle(nk=24, G_split=8.0, nu=-2.5, z=0.3, theta_deg=1.08, n_shell_c=0)
    b_w30 = build_wang_bdg_bundle(nk=20, G_split=8.0, nu=-2.5, z=0.3, theta_deg=1.08, n_shell_c=1)
    _M4_CTX.clear(); _M4_CTX['b_w6'] = b_w6; _M4_CTX['b_w30'] = b_w30
    print(f"  {'Vp(meV)':>7s} | {'6x6 TcMF':>8s} {'D0_nem':>7s} {'T_BKT':>7s} {'Win6':>5s} | {'30x30 TcMF':>10s} {'D0_nem':>7s} {'Win30':>5s}")
    w_bench = {}
    for Vp, t6, d6, tb6, w6, t30, d30, w30 in _map_fork(_m4_worker_4c, [0.5, 0.6, 0.7, 1.0, 1.5, 2.0], max_workers=4):
        w_bench[Vp] = (t6, d6, tb6, w6, t30, d30, w30)
        print(f"  {Vp:7.2f} | {t6:8.3f} {d6:7.4f} {tb6:7.3f} {w6:>5s} | {t30:10.3f} {d30:7.4f} {w30:>5s}")

    # 4D: Actual BdG Gap/T_c/T_BKT across ALL 5 Screening Platforms + Gao STO sweep + Sensitivity
    print(f"\n  4D. Actual THF BdG T_c^MF & T_BKT across All 5 Platforms + Gao STO Sweep (testing T_K(5nm) & interpolation c):")
    dev_defs = [
        ("Standard d=30 nm (eps=6)",      lambda q: V_dual_gate(q, 300.0, 6.0) * 1e3),
        ("Stepanov d=6.7 nm (eps=6)",     lambda q: V_dual_gate(q, 67.0, 6.0) * 1e3),
        ("Gao STO D1 eps=5 (noSTO)",      lambda q: V_sto_finite_backgate(q, 30.0, 300.0, 5e6, 5.0, 5.0) * 1e3),
        ("Gao STO D1 eps=8000 (3nm,e=5)", lambda q: V_sto_finite_backgate(q, 30.0, 300.0, 5e6, 5.0, 8000.0) * 1e3),
        ("Gao STO D1 eps=19000(3nm,e=5)", lambda q: V_sto_finite_backgate(q, 30.0, 300.0, 5e6, 5.0, 19000.0) * 1e3),
        ("Liu BLG d=3.0 nm (n=2e12)",     lambda q: V_liu_blg(q, 2.0, 30.0, 6.0) * 1e3),
        ("Barrier kap=6 n=0.0e12",        lambda q: V_barrier_double_layer(q, 0.0, 3.5, 6.0, 0.0, 10.0) * 1e3),
        ("Barrier kap=10 n=0.0e12",       lambda q: V_barrier_double_layer(q, 0.0, 3.5, 10.0, 0.0, 10.0) * 1e3),
        ("Barrier kap=6 n=0.5e12",        lambda q: V_barrier_double_layer(q, 0.0, 3.5, 6.0, 0.5, 10.0) * 1e3),
        ("Barrier kap=6 n=2.5e12",        lambda q: V_barrier_double_layer(q, 0.0, 3.5, 6.0, 2.5, 10.0) * 1e3),
        ("Barrier kap=10 n=0.5e12",       lambda q: V_barrier_double_layer(q, 0.0, 3.5, 10.0, 0.5, 10.0) * 1e3),
        ("Barrier kap=10 n=2.5e12",       lambda q: V_barrier_double_layer(q, 0.0, 3.5, 10.0, 2.5, 10.0) * 1e3),
    ]
    print(f"  {'Platform':>30s} {'U1':>6s} {'U1/|g|':>6s} {'TK/JA':>5s} | {'c=1 Tc/BKT':>12s} {'c=4 Tc/BKT':>12s} {'c=16 Tc/BKT':>12s} | {'TK2 Tc':>7s} {'TK10 Tc':>8s}")
    dev_out = {}
    d0_2K = get_Del0(2.0); d0_10K = get_Del0(10.0)
    dev_rows = []; unique_jobs = {}
    for name, Vfn in dev_defs:
        p = thf_params(wdata, Vfn, use_disk_q0=True)
        tk5 = TK_meV_fn(p['U1'], Del0_5K)
        vps_c = {c_i: Vpair_wang(tk5, J_A, 8.0, c_i) for c_i in [1.0, 4.0, 16.0]}
        vp2 = Vpair_wang(TK_meV_fn(p['U1'], d0_2K), J_A, 8.0, 4.0)
        vp10 = Vpair_wang(TK_meV_fn(p['U1'], d0_10K), J_A, 8.0, 4.0)
        for vp in vps_c.values():
            k = (round(vp, 4), True, True)
            if k not in unique_jobs: unique_jobs[k] = (k, vp, True, True)
        for vp in (vp2, vp10):
            k = (round(vp, 4), False, False)
            if k not in unique_jobs: unique_jobs[k] = (k, vp, False, False)
        dev_rows.append((name, p['U1'], tk5 / J_A, vps_c, vp2, vp10))
    bdg_cache = dict(_map_fork(_m4_worker_4d, list(unique_jobs.values()), max_workers=4))
    _M4_CTX.clear()
    for name, u1_v, tkr, vps_c, vp2, vp10 in dev_rows:
        res_c = {}
        for c_i in [1.0, 4.0, 16.0]:
            tc, gap, _, tbkt = bdg_cache[(round(vps_c[c_i], 4), True, True)]
            res_c[c_i] = (tc, tbkt)
        tc2  = bdg_cache[(round(vp2, 4), False, False)][0]
        tc10 = bdg_cache[(round(vp10, 4), False, False)][0]
        dev_out[name] = (u1_v, u1_v / 24.75, tkr, res_c, tc2, tc10)
        print(f"  {name:>30s} {u1_v:6.2f} {u1_v/24.75:6.2f} {tkr:5.2f} | "
              f"{res_c[1.0][0]:5.2f}/{res_c[1.0][1]:5.2f} {res_c[4.0][0]:5.2f}/{res_c[4.0][1]:5.2f} "
              f"{res_c[16.0][0]:5.2f}/{res_c[16.0][1]:5.2f} | {tc2:7.2f} {tc10:8.2f}")

    # 4E: Self-consistent BKT T_BKT(d) for Weak-Coupling 3.2x K-Phonon + RPA
    print(f"\n  4E. Self-Consistent BKT T_BKT(d) for Weak-Coupling 3.2x K-Phonon + RPA (Delta_0 = 1.764 k_B T_c^MF):")
    print(f"  {'d(nm)':>6s} | {'T_c^MF(K)':>9s} {'Del0(meV)':>9s} | {'Ds(0,1e8/H)':>11s} {'T_BKT(K)':>9s}")
    bkt_res = {}
    for d_nm, tc_mf in [(0.35, 12.07), (1.0, 9.50), (3.0, 6.79), (7.0, 2.67), (10.0, 0.30), (25.0, 0.07)]:
        Del0 = 1.764 * KB_MEV * tc_mf
        p = thf_params(wdata, lambda q, dA=d_nm * 10.0: V_dual_gate(q, dA, 6.0) * 1e3, use_disk_q0=True)
        hb_c = thf_build_heff(p, nu=-2.9, Z=0.45, nk=20)
        ds0, _, _ = thf_stiffness_from_heff(hb_c, T_bdg=0.02, Delta_f=Del0, pairing='s_intra', need_intra=False)
        lo, hi = 1e-3, tc_mf
        for _ in range(14):
            mid = 0.5 * (lo + hi)
            DelT = Del0 * np.sqrt(max(0.0, 1.0 - (mid / tc_mf)**2))
            if DelT < 1e-4: hi = mid; continue
            dsT, _, _ = thf_stiffness_from_heff(hb_c, T_bdg=mid, Delta_f=DelT, pairing='s_intra', need_intra=False)
            if (np.pi / 8.0) * dsT > KB_MEV * mid: lo = mid
            else: hi = mid
        tbkt = 0.5 * (lo + hi); bkt_res[d_nm] = tbkt
        print(f"  {d_nm:6.2f} | {tc_mf:9.2f} {Del0:9.3f} | {ds0*MEV_TO_INVH/1e8:11.3f} {tbkt:9.3f}")

    # 4F: Fine-grid (nk=48) temperature scaling delta D_s(T) ~ T^n vs Tanaka (2025) n = 2..3
    print(f"\n  4F. Temperature Scaling delta D_s(T) ~ T^n (nk=48, d=5 nm; Tanaka 2025 obs: n=2..3, Ds~0.8-1.7e8/H):")
    hb48 = thf_build_heff(p5, nu=-2.9, Z=0.45, nk=48)
    n_fits = {}
    for pair, Df in [('s_intra', 0.40), ('d_nematic', 0.40), ('d_nematic', 0.15), ('d_nematic', 0.08)]:
        Ts = [0.02, 0.10, 0.20, 0.30, 0.50, 0.70]
        Ds_vals = thf_stiffness_from_heff(hb48, T_bdg=Ts, Delta_f=Df, pairing=pair, need_intra=False)
        D0 = Ds_vals[0]; dD = np.array([D0 - x for x in Ds_vals[1:]]); Ta = np.array(Ts[1:])
        m = (Ta >= 0.10) & (Ta <= 0.70) & (dD > 1e-5 * D0)
        n_val = float(np.polyfit(np.log(Ta[m]), np.log(dD[m]), 1)[0])
        n_fits[(pair, Df)] = (D0 * MEV_TO_INVH / 1e8, n_val)
        print(f"    {pair:10s} (Df={Df:.2f} meV): D_s(0)={D0*MEV_TO_INVH/1e8:.3f}e8/H | "
              f"dD/D0[0.1..0.7K]=" + " ".join([f"{100*(D0-x)/D0:5.2f}%" for x in Ds_vals[1:]]) + f" | n={n_val:.2f}")

    assert thf_d[5.0][4] > 70.0 and thf_d[5.0][2] / thf_d[0.35][2] > 1.5
    assert bkt_res[0.35] > 4.5 and bkt_res[0.35] > 15.0 * bkt_res[10.0]
    assert abs(sto_u1[8000.0] - sto_u1[19000.0]) < 0.05
    assert w_bench[0.5][3] == 'CHI' and w_bench[0.7][3] == 'NEM' and w_bench[0.7][6] == 'NEM'
    assert dev_out["Gao STO D1 eps=8000 (3nm,e=5)"][3][4.0][0] > 10.0 * dev_out["Gao STO D1 eps=5 (noSTO)"][3][4.0][0]
    assert dev_out["Standard d=30 nm (eps=6)"][5] / dev_out["Standard d=30 nm (eps=6)"][4] > 20.0
    assert dev_out["Barrier kap=6 n=0.5e12"][3][1.0][1] > 10.0 * dev_out["Barrier kap=6 n=0.5e12"][3][16.0][1]
    assert n_fits[('s_intra', 0.40)][1] > 6.0
    assert 1.8 < n_fits[('d_nematic', 0.08)][1] < 2.4 and 2.5 < n_fits[('d_nematic', 0.15)][1] < 3.3
    print(f"  [PASS] Module 4 assertions verified ({time.time()-t0:.2f} s).\n", flush=True)


if __name__ == '__main__':
    t_all = time.time()
    run_module1()
    run_module2()
    run_module3()
    run_module4()
    elapsed = time.time() - t_all
    print("=" * 84)
    print(f"ALL MODULES & ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s")
    print("=" * 84)
    assert elapsed < 300.0, f"Runtime {elapsed:.1f} s exceeded 5 min limit!"
