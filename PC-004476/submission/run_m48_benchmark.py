#!/usr/bin/env python3
"""
Production M=48 (N=144..192) & Finite-Size / Equilibration-Invariance Benchmark Generator
for PC-004476 (PC-4476).

Generates `m48_benchmark_data.json` (in the same directory by default, or at `--out`), containing raw per-replica
trajectories' summary observables and full correlator curves for:
  Part A: M=48 supercooled dynamics & #7575 bond-rescaling ablations across all 4 models (R=8 replicas).
  Part B: Explicit 1x vs 4x equilibration-length stationarity verification at the deepest claimed
          equilibrated temperature of every model (R=8), PLUS negative-control replication of
          under-equilibrated M=20 (450 vs 1800 blocks) and M=20 vs M=48 finite-size Q6 ordering check.
  Part C: M=48 independent hot-start (T=3.5) vs cold-start (T=0.85..0.90) replica convergence
          (8+8 independent replicas, t_run=360 MD units) across all 4 models.

Uses Numba JIT neighbor-list acceleration when available (falling back automatically to pure Python
if Numba is absent); forces, potential energies, and pressures agree with the pure-NumPy
`BatchedMolecularSim` engine in `verify.py` to <1e-11 across all four models.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import json
import math
import multiprocessing
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.special import sph_harm_y

try:
    from numba import njit
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False
    def njit(*args, **kwargs):
        def deco(fn): return fn
        return deco

WCA_RC2 = 2.0 ** (1.0 / 3.0)

MODEL_SPECS = {
    'otp_open': dict(
        id=0, n=3, M_std=24, M_prod=48, dt=0.003, md_blk=12,
        bonds=[[0,1],[1,2]], angles=[[0,1,2]],
        sig=[0.90, 1.00, 1.10], k_th=10.0, th0_deg=75.0, chiral=False, uses_db=True,
        q_atom=7.4, q_cm=5.1, best_algo=4, best_name='LiftS3', n_sw=3,
    ),
    'hetero_4mer': dict(
        id=1, n=4, M_std=20, M_prod=48, dt=0.003, md_blk=12,
        bonds=[[0,1],[1,2],[2,3]], angles=[[0,1,2],[1,2,3]],
        sig=[0.90, 0.967, 1.033, 1.10], k_th=5.0, th0_deg=90.0, chiral=False, uses_db=True,
        q_atom=7.4, q_cm=4.8, best_algo=3, best_name='Kink+DB', n_sw=2,
    ),
    'chiral_k4': dict(
        id=2, n=4, M_std=20, M_prod=48, dt=0.002, md_blk=18,
        bonds=[[0,1],[0,2],[0,3],[1,2],[1,3],[2,3]], angles=[],
        sig=[0.90, 0.967, 1.033, 1.10], k_th=0.0, th0_deg=0.0, chiral=True, uses_db=False,
        q_atom=7.4, q_cm=4.5, best_algo=1, best_name='A4', n_sw=3,
    ),
    'ring_c4': dict(
        id=3, n=4, M_std=20, M_prod=48, dt=0.003, md_blk=12,
        bonds=[[0,1],[1,2],[2,3],[3,0]], angles=[[3,0,1],[0,1,2],[1,2,3],[2,3,0]],
        sig=[0.88, 0.96, 1.12, 1.04], k_th=10.0, th0_deg=90.0, chiral=False, uses_db=False,
        q_atom=7.4, q_cm=4.8, best_algo=4, best_name='LiftD4', n_sw=2,
    ),
}

def min_img_np(dr, L):
    return dr - L * np.rint(dr * (1.0 / L))

def compute_Q6_single(pos, L, r_cut=1.35):
    diff = min_img_np(pos[:, None, :] - pos[None, :, :], L)
    dist = np.linalg.norm(diff, axis=2)
    ii, jj = np.nonzero((dist > 1e-6) & (dist < r_cut))
    if len(ii) == 0:
        return 0.0
    v = diff[ii, jj] / dist[ii, jj, None]
    th = np.arccos(np.clip(v[:, 2], -1.0, 1.0))
    ph = np.arctan2(v[:, 1], v[:, 0])
    q6m = np.array([np.mean(sph_harm_y(6, m, th, ph)) for m in range(-6, 7)])
    return float(math.sqrt(4.0 * math.pi / 13.0 * float(np.sum(np.abs(q6m) ** 2))))

def chirality_single(pos, mol_atoms, L, chiral):
    if not chiral:
        return 1.0
    pm = pos[mol_atoms]
    d1 = min_img_np(pm[:, 1] - pm[:, 0], L)
    d2 = min_img_np(pm[:, 2] - pm[:, 0], L)
    d3 = min_img_np(pm[:, 3] - pm[:, 0], L)
    vol = np.einsum('mj,mj->m', d1, np.cross(d2, d3))
    return float(np.mean(vol > 0.0))

def tau_from_curve(t_lags, C):
    idx = np.where(C <= math.exp(-1.0))[0]
    if len(idx) == 0:
        return None
    i = int(idx[0])
    if i == 0:
        return float(t_lags[0])
    frac = (C[i - 1] - math.exp(-1.0)) / max(1e-12, C[i - 1] - C[i])
    return float(math.exp(math.log(t_lags[i - 1]) + frac * (math.log(t_lags[i]) - math.log(t_lags[i - 1]))))

# =============================================================================
# NEIGHBOR-LIST NUMBA KERNELS
# =============================================================================
@njit
def min_img_s(dx, L, invL):
    return dx - L * math.floor(dx * invL + 0.5)

@njit
def build_nl_nb(pos, L, r_list):
    N = pos.shape[0]; invL = 1.0 / L; rl2 = r_list * r_list
    max_nb = 72
    nb_idx = np.empty((N, max_nb), dtype=np.int32)
    nb_cnt = np.zeros(N, dtype=np.int32)
    pair_i = np.empty(N * max_nb // 2 + N, dtype=np.int32)
    pair_j = np.empty(N * max_nb // 2 + N, dtype=np.int32)
    npairs = 0
    for i in range(N - 1):
        xi = pos[i, 0]; yi = pos[i, 1]; zi = pos[i, 2]
        for j in range(i + 1, N):
            dx = min_img_s(xi - pos[j, 0], L, invL)
            dy = min_img_s(yi - pos[j, 1], L, invL)
            dz = min_img_s(zi - pos[j, 2], L, invL)
            if dx*dx + dy*dy + dz*dz < rl2:
                ci = nb_cnt[i]; cj = nb_cnt[j]
                if ci < max_nb:
                    nb_idx[i, ci] = j; nb_cnt[i] = ci + 1
                if cj < max_nb:
                    nb_idx[j, cj] = i; nb_cnt[j] = cj + 1
                pair_i[npairs] = i; pair_j[npairs] = j
                npairs += 1
    return pair_i[:npairs], pair_j[:npairs], nb_idx, nb_cnt, pos.copy()

@njit
def need_rebuild(pos, nl_ref, L, half_skin2):
    N = pos.shape[0]; invL = 1.0 / L
    for i in range(N):
        dx = min_img_s(pos[i, 0] - nl_ref[i, 0], L, invL)
        dy = min_img_s(pos[i, 1] - nl_ref[i, 1], L, invL)
        dz = min_img_s(pos[i, 2] - nl_ref[i, 2], L, invL)
        if dx*dx + dy*dy + dz*dz > half_skin2:
            return True
    return False

@njit
def forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L, pair_i, pair_j, forces):
    N = pos.shape[0]; M = mol_atoms.shape[0]; invL = 1.0 / L
    for i in range(N):
        forces[i, 0] = 0.0; forces[i, 1] = 0.0; forces[i, 2] = 0.0
    E = 0.0; W = 0.0
    for p in range(pair_i.shape[0]):
        i = pair_i[p]; j = pair_j[p]
        dx = min_img_s(pos[i, 0] - pos[j, 0], L, invL)
        dy = min_img_s(pos[i, 1] - pos[j, 1], L, invL)
        dz = min_img_s(pos[i, 2] - pos[j, 2], L, invL)
        r2 = dx*dx + dy*dy + dz*dz
        sij = 0.5 * (sig[i] + sig[j]); s2 = sij * sij
        if r2 < WCA_RC2 * s2:
            inv2 = s2 / r2; inv6 = inv2 * inv2 * inv2
            E += 4.0 * (inv6 * inv6 - inv6 + 0.25)
            fm = 24.0 * (2.0 * inv6 * inv6 - inv6) / r2
            W += fm * r2
            fx = fm * dx; fy = fm * dy; fz = fm * dz
            forces[i, 0] += fx; forces[i, 1] += fy; forces[i, 2] += fz
            forces[j, 0] -= fx; forces[j, 1] -= fy; forces[j, 2] -= fz
    nb = bonds.shape[0]
    for m in range(M):
        for bi in range(nb):
            a = mol_atoms[m, bonds[bi, 0]]; b = mol_atoms[m, bonds[bi, 1]]
            dx = min_img_s(pos[a, 0] - pos[b, 0], L, invL)
            dy = min_img_s(pos[a, 1] - pos[b, 1], L, invL)
            dz = min_img_s(pos[a, 2] - pos[b, 2], L, invL)
            r2 = dx*dx + dy*dy + dz*dz
            sij = 0.5 * (sig[a] + sig[b]); R02 = 2.25 * sij * sij
            frac = r2 / R02
            if frac >= 0.999999: frac = 0.999999
            E += -33.75 * math.log(1.0 - frac)
            fm = -(67.5 / R02) / (1.0 - frac)
            W += fm * r2
            fx = fm * dx; fy = fm * dy; fz = fm * dz
            forces[a, 0] += fx; forces[a, 1] += fy; forces[a, 2] += fz
            forces[b, 0] -= fx; forces[b, 1] -= fy; forces[b, 2] -= fz
    if k_th > 0.0 and angles.shape[0] > 0:
        for m in range(M):
            for ai in range(angles.shape[0]):
                ia = mol_atoms[m, angles[ai, 0]]; ib = mol_atoms[m, angles[ai, 1]]; ic = mol_atoms[m, angles[ai, 2]]
                ux = min_img_s(pos[ia, 0] - pos[ib, 0], L, invL)
                uy = min_img_s(pos[ia, 1] - pos[ib, 1], L, invL)
                uz = min_img_s(pos[ia, 2] - pos[ib, 2], L, invL)
                vx = min_img_s(pos[ic, 0] - pos[ib, 0], L, invL)
                vy = min_img_s(pos[ic, 1] - pos[ib, 1], L, invL)
                vz = min_img_s(pos[ic, 2] - pos[ib, 2], L, invL)
                ru2 = ux*ux + uy*uy + uz*uz; rv2 = vx*vx + vy*vy + vz*vz
                ru = math.sqrt(ru2); rv = math.sqrt(rv2)
                c = (ux*vx + uy*vy + uz*vz) / (ru * rv)
                if c > 0.9999999: c = 0.9999999
                elif c < -0.9999999: c = -0.9999999
                s = math.sqrt(1.0 - c*c); th = math.acos(c)
                E += 0.5 * k_th * (th - th0) * (th - th0)
                coeff = k_th * (th - th0) / s; irv = 1.0 / (ru * rv)
                c_ru2 = c / ru2; c_rv2 = c / rv2
                fix = coeff * (vx * irv - c_ru2 * ux); fiy = coeff * (vy * irv - c_ru2 * uy); fiz = coeff * (vz * irv - c_ru2 * uz)
                fkx = coeff * (ux * irv - c_rv2 * vx); fky = coeff * (uy * irv - c_rv2 * vy); fkz = coeff * (uz * irv - c_rv2 * vz)
                forces[ia, 0] += fix; forces[ia, 1] += fiy; forces[ia, 2] += fiz
                forces[ic, 0] += fkx; forces[ic, 1] += fky; forces[ic, 2] += fkz
                forces[ib, 0] -= (fix + fkx); forces[ib, 1] -= (fiy + fky); forces[ib, 2] -= (fiz + fkz)
    return E, W

@njit
def mol_intra_nb(pos, sig_tpl, ma, bonds, angles, k_th, th0, L):
    invL = 1.0 / L; E = 0.0
    for bi in range(bonds.shape[0]):
        u = bonds[bi, 0]; v = bonds[bi, 1]
        a = ma[u]; b = ma[v]
        dx = min_img_s(pos[a, 0] - pos[b, 0], L, invL)
        dy = min_img_s(pos[a, 1] - pos[b, 1], L, invL)
        dz = min_img_s(pos[a, 2] - pos[b, 2], L, invL)
        r2 = dx*dx + dy*dy + dz*dz
        sij = 0.5 * (sig_tpl[u] + sig_tpl[v]); R02 = 2.25 * sij * sij
        if r2 >= 0.999999 * R02: return 1e30
        E += -33.75 * math.log(1.0 - r2 / R02)
    if k_th > 0.0 and angles.shape[0] > 0:
        for ai in range(angles.shape[0]):
            ia = ma[angles[ai, 0]]; ib = ma[angles[ai, 1]]; ic = ma[angles[ai, 2]]
            ux = min_img_s(pos[ia, 0] - pos[ib, 0], L, invL)
            uy = min_img_s(pos[ia, 1] - pos[ib, 1], L, invL)
            uz = min_img_s(pos[ia, 2] - pos[ib, 2], L, invL)
            vx = min_img_s(pos[ic, 0] - pos[ib, 0], L, invL)
            vy = min_img_s(pos[ic, 1] - pos[ib, 1], L, invL)
            vz = min_img_s(pos[ic, 2] - pos[ib, 2], L, invL)
            ru = math.sqrt(ux*ux + uy*uy + uz*uz); rv = math.sqrt(vx*vx + vy*vy + vz*vz)
            c = (ux*vx + uy*vy + uz*vz) / (ru * rv)
            if c > 0.9999999: c = 0.9999999
            elif c < -0.9999999: c = -0.9999999
            E += 0.5 * k_th * (math.acos(c) - th0) ** 2
    return E

@njit
def try_perm_nl(pos, sig, mol_atoms, atom_mol, atom_slot, m, perm, sig_tpl, bonds, angles, k_th, th0, L, beta, nb_idx, nb_cnt):
    n = mol_atoms.shape[1]; invL = 1.0 / L
    ma_old = mol_atoms[m].copy()
    ma_new = np.empty(n, dtype=np.int32)
    for k in range(n): ma_new[k] = ma_old[perm[k]]
    ei_n = mol_intra_nb(pos, sig_tpl, ma_new, bonds, angles, k_th, th0, L)
    if ei_n >= 1e20: return False
    ei_o = mol_intra_nb(pos, sig_tpl, ma_old, bonds, angles, k_th, th0, L)
    sig_new_at = np.empty(n, dtype=np.float64)
    for k in range(n): sig_new_at[perm[k]] = sig_tpl[k]
    ew_o = 0.0; ew_n = 0.0
    for k in range(n):
        ak = ma_old[k]; so = sig[ak]; sn = sig_new_at[k]
        if so == sn: continue
        xk = pos[ak, 0]; yk = pos[ak, 1]; zk = pos[ak, 2]
        cnt = nb_cnt[ak]
        for ni in range(cnt):
            j = nb_idx[ak, ni]
            if atom_mol[j] == m: continue
            dx = min_img_s(xk - pos[j, 0], L, invL)
            dy = min_img_s(yk - pos[j, 1], L, invL)
            dz = min_img_s(zk - pos[j, 2], L, invL)
            r2 = dx*dx + dy*dy + dz*dz
            s2o = (0.5 * (so + sig[j])) ** 2
            if r2 < WCA_RC2 * s2o:
                i2 = s2o / r2; i6 = i2*i2*i2; ew_o += 4.0 * (i6*i6 - i6 + 0.25)
            s2n = (0.5 * (sn + sig[j])) ** 2
            if r2 < WCA_RC2 * s2n:
                i2 = s2n / r2; i6 = i2*i2*i2; ew_n += 4.0 * (i6*i6 - i6 + 0.25)
    for i in range(n - 1):
        ai = ma_old[i]
        for j in range(i + 1, n):
            aj = ma_old[j]
            dx = min_img_s(pos[ai, 0] - pos[aj, 0], L, invL)
            dy = min_img_s(pos[ai, 1] - pos[aj, 1], L, invL)
            dz = min_img_s(pos[ai, 2] - pos[aj, 2], L, invL)
            r2 = dx*dx + dy*dy + dz*dz
            s2o = (0.5 * (sig[ai] + sig[aj])) ** 2
            if r2 < WCA_RC2 * s2o:
                i2 = s2o / r2; i6 = i2*i2*i2; ew_o += 4.0 * (i6*i6 - i6 + 0.25)
            s2n = (0.5 * (sig_new_at[i] + sig_new_at[j])) ** 2
            if r2 < WCA_RC2 * s2n:
                i2 = s2n / r2; i6 = i2*i2*i2; ew_n += 4.0 * (i6*i6 - i6 + 0.25)
    dE = (ei_n + ew_n) - (ei_o + ew_o)
    if dE <= 0.0 or np.random.random() < math.exp(-beta * dE):
        for k in range(n):
            a = ma_new[k]; mol_atoms[m, k] = a; sig[a] = sig_tpl[k]; atom_slot[a] = k
        return True
    return False

@njit
def try_7575_rescale_exact(pos, unwrap, sig, mol_atoms, atom_slot, m, sig_tpl, bonds, L, beta, track_unwrap):
    """Exact #7575 Theorem 2 bond-rescaling involution for WCA+FENE open chains (n=3 or n=4).
    Applies r0' = (s_last/s01)*r0, r2' = (s01/s_last)*r2 (which is identical to the harmonic-matched
    affine map l2^0 + sqrt(k0/k2)*(r0 - l0^0) for FENE+WCA bonds) with fixed CM & bond unit vectors
    and exact Jacobian J = ((r0' r2')/(r0 r2))^2 * |dr0'/dr0 * dr2'/dr2| = 1."""
    N = pos.shape[0]; n = mol_atoms.shape[1]; invL = 1.0 / L
    ma = mol_atoms[m].copy()
    pm = np.empty((n, 3))
    pm[0, 0] = pos[ma[0], 0]; pm[0, 1] = pos[ma[0], 1]; pm[0, 2] = pos[ma[0], 2]
    for k in range(1, n):
        pm[k, 0] = pm[k-1, 0] + min_img_s(pos[ma[k], 0] - pos[ma[k-1], 0], L, invL)
        pm[k, 1] = pm[k-1, 1] + min_img_s(pos[ma[k], 1] - pos[ma[k-1], 1], L, invL)
        pm[k, 2] = pm[k-1, 2] + min_img_s(pos[ma[k], 2] - pos[ma[k-1], 2], L, invL)
    cm0 = 0.0; cm1 = 0.0; cm2 = 0.0
    for k in range(n): cm0 += pm[k, 0]; cm1 += pm[k, 1]; cm2 += pm[k, 2]
    cm0 /= n; cm1 /= n; cm2 /= n
    s01 = 0.5 * (sig_tpl[0] + sig_tpl[1]); s_last = 0.5 * (sig_tpl[n-2] + sig_tpl[n-1])
    sc_0 = s_last / s01; sc_last = s01 / s_last
    pm_n = np.empty((n, 3))
    pm_n[0, 0] = 0.0; pm_n[0, 1] = 0.0; pm_n[0, 2] = 0.0
    for k in range(n - 1):
        sc = sc_0 if k == 0 else (sc_last if k == n - 2 else 1.0)
        pm_n[k+1, 0] = pm_n[k, 0] + sc * (pm[k+1, 0] - pm[k, 0])
        pm_n[k+1, 1] = pm_n[k, 1] + sc * (pm[k+1, 1] - pm[k, 1])
        pm_n[k+1, 2] = pm_n[k, 2] + sc * (pm[k+1, 2] - pm[k, 2])
    cn0 = 0.0; cn1 = 0.0; cn2 = 0.0
    for k in range(n): cn0 += pm_n[k, 0]; cn1 += pm_n[k, 1]; cn2 += pm_n[k, 2]
    cn0 /= n; cn1 /= n; cn2 /= n
    for k in range(n):
        pm_n[k, 0] += (cm0 - cn0); pm_n[k, 1] += (cm1 - cn1); pm_n[k, 2] += (cm2 - cn2)

    # Note: FENE + bonded WCA + angles are identically preserved; evaluate non-bonded intra WCA & all external WCA
    e_old_i = 0.0; e_new_i = 0.0
    for i in range(n - 1):
        for j in range(i + 1, n):
            dx = pm[i,0]-pm[j,0]; dy = pm[i,1]-pm[j,1]; dz = pm[i,2]-pm[j,2]
            r2o = dx*dx + dy*dy + dz*dz
            s2o = (0.5 * (sig_tpl[i] + sig_tpl[j])) ** 2
            if r2o < WCA_RC2 * s2o:
                i2 = s2o / r2o; i6 = i2*i2*i2; e_old_i += 4.0 * (i6*i6 - i6 + 0.25)
            dx = pm_n[i,0]-pm_n[j,0]; dy = pm_n[i,1]-pm_n[j,1]; dz = pm_n[i,2]-pm_n[j,2]
            r2n = dx*dx + dy*dy + dz*dz
            s2n = (0.5 * (sig_tpl[n-1-i] + sig_tpl[n-1-j])) ** 2
            if r2n < WCA_RC2 * s2n:
                if r2n < 1e-10: return False
                i2 = s2n / r2n; i6 = i2*i2*i2; e_new_i += 4.0 * (i6*i6 - i6 + 0.25)

    ew_o = 0.0; ew_n = 0.0
    pm_nw = np.empty((n, 3))
    for k in range(n):
        pm_nw[k, 0] = pm_n[k, 0] % L; pm_nw[k, 1] = pm_n[k, 1] % L; pm_nw[k, 2] = pm_n[k, 2] % L
    for k in range(n):
        ak = ma[k]; so = sig_tpl[k]; sn = sig_tpl[n - 1 - k]
        xo = pos[ak, 0]; yo = pos[ak, 1]; zo = pos[ak, 2]
        xn = pm_nw[k, 0]; yn = pm_nw[k, 1]; zn = pm_nw[k, 2]
        for j in range(N):
            in_m = False
            for kk in range(n):
                if j == ma[kk]: in_m = True; break
            if in_m: continue
            sj = sig[j]
            dx = min_img_s(xo - pos[j, 0], L, invL); dy = min_img_s(yo - pos[j, 1], L, invL); dz = min_img_s(zo - pos[j, 2], L, invL)
            r2o = dx*dx + dy*dy + dz*dz; s2o = (0.5 * (so + sj)) ** 2
            if r2o < WCA_RC2 * s2o:
                i2 = s2o / r2o; i6 = i2*i2*i2; ew_o += 4.0 * (i6*i6 - i6 + 0.25)
            dx = min_img_s(xn - pos[j, 0], L, invL); dy = min_img_s(yn - pos[j, 1], L, invL); dz = min_img_s(zn - pos[j, 2], L, invL)
            r2n = dx*dx + dy*dy + dz*dz; s2n = (0.5 * (sn + sj)) ** 2
            if r2n < WCA_RC2 * s2n:
                if r2n < 1e-10: return False
                i2 = s2n / r2n; i6 = i2*i2*i2; ew_n += 4.0 * (i6*i6 - i6 + 0.25)
    dE = (e_new_i + ew_n) - (e_old_i + ew_o)
    if dE <= 0.0 or np.random.random() < math.exp(-beta * dE):
        for k in range(n):
            ak = ma[k]
            if track_unwrap:
                unwrap[ak, 0] += (pm_n[k, 0] - pm[k, 0])
                unwrap[ak, 1] += (pm_n[k, 1] - pm[k, 1])
                unwrap[ak, 2] += (pm_n[k, 2] - pm[k, 2])
            pos[ak, 0] = pm_nw[k, 0]; pos[ak, 1] = pm_nw[k, 1]; pos[ak, 2] = pm_nw[k, 2]
        for k in range(n):
            a_new = ma[n - 1 - k]
            mol_atoms[m, k] = a_new; sig[a_new] = sig_tpl[k]; atom_slot[a_new] = k
        return True
    return False

@njit
def try_db_nl(pos, mol_atoms, atom_mol, atom_slot, sig_tpl, bonds, angles, k_th, th0, L, beta, Rc, nb_idx, nb_cnt):
    M = mol_atoms.shape[0]; n = mol_atoms.shape[1]; invL = 1.0 / L; Rc2 = Rc * Rc
    m1 = np.random.randint(0, M); s = np.random.randint(0, n - 1)
    a1 = mol_atoms[m1, s]; b1 = mol_atoms[m1, s + 1]
    dx = min_img_s(pos[a1, 0] - pos[b1, 0], L, invL)
    dy = min_img_s(pos[a1, 1] - pos[b1, 1], L, invL)
    dz = min_img_s(pos[a1, 2] - pos[b1, 2], L, invL)
    if dx*dx + dy*dy + dz*dz >= Rc2: return False
    cands = np.empty(72, dtype=np.int32); nc = 0
    cnt = nb_cnt[a1]
    for ni in range(cnt):
        b2 = nb_idx[a1, ni]
        if b2 == b1 or atom_slot[b2] != s + 1: continue
        m2 = atom_mol[b2]
        if m2 == m1: continue
        dx = min_img_s(pos[a1, 0] - pos[b2, 0], L, invL)
        dy = min_img_s(pos[a1, 1] - pos[b2, 1], L, invL)
        dz = min_img_s(pos[a1, 2] - pos[b2, 2], L, invL)
        if dx*dx + dy*dy + dz*dz < Rc2:
            cands[nc] = m2; nc += 1
    if nc == 0: return False
    m2 = cands[np.random.randint(0, nc)]
    ma1_o = mol_atoms[m1].copy(); ma2_o = mol_atoms[m2].copy()
    ma1_n = ma1_o.copy(); ma2_n = ma2_o.copy()
    for k in range(s + 1, n):
        ma1_n[k] = ma2_o[k]; ma2_n[k] = ma1_o[k]
    en1 = mol_intra_nb(pos, sig_tpl, ma1_n, bonds, angles, k_th, th0, L)
    if en1 >= 1e20: return False
    en2 = mol_intra_nb(pos, sig_tpl, ma2_n, bonds, angles, k_th, th0, L)
    if en2 >= 1e20: return False
    eo1 = mol_intra_nb(pos, sig_tpl, ma1_o, bonds, angles, k_th, th0, L)
    eo2 = mol_intra_nb(pos, sig_tpl, ma2_o, bonds, angles, k_th, th0, L)
    dE = (en1 + en2) - (eo1 + eo2)
    if dE <= 0.0 or np.random.random() < math.exp(-beta * dE):
        for k in range(n):
            mol_atoms[m1, k] = ma1_n[k]; atom_mol[ma1_n[k]] = m1
            mol_atoms[m2, k] = ma2_n[k]; atom_mol[ma2_n[k]] = m2
        return True
    return False

@njit
def run_eq_prod_nl(pos, vel, sig, mol_atoms, atom_mol, atom_slot, sig_tpl, bonds, angles, k_th, th0, L,
                   T, dt, gamma, md_blk, model_id, algo_id, eq_aid, n_sw, n_db, eq_blks, prod_blks, samp_every, seed):
    np.random.seed(seed)
    N = pos.shape[0]; M = mol_atoms.shape[0]; n = mol_atoms.shape[1]
    r_cut_nl = max((2.0 ** (1.0/6.0)) * float(np.max(sig_tpl)), 1.32)
    skin = 0.34; r_list = r_cut_nl + skin; half_skin2 = (0.48 * skin) ** 2
    pair_i, pair_j, nb_idx, nb_cnt, nl_ref = build_nl_nb(pos, L, r_list)
    forces = np.zeros((N, 3)); unwrap = np.zeros((N, 3))
    A4 = np.array([[1,0,3,2],[2,3,0,1],[3,2,1,0],[1,2,0,3],[2,0,1,3],[1,3,2,0],[3,0,2,1],[2,1,3,0],[3,1,0,2],[0,2,3,1],[0,3,1,2]], dtype=np.int32)
    D4 = np.array([[1,2,3,0],[2,3,0,1],[3,0,1,2],[0,3,2,1],[2,1,0,3],[1,0,3,2],[3,2,1,0]], dtype=np.int32)
    D4_T0 = np.array([0,3,2,1], dtype=np.int32); D4_T1 = np.array([1,0,3,2], dtype=np.int32)
    S3_01 = np.array([1,0,2], dtype=np.int32); S3_12 = np.array([0,2,1], dtype=np.int32)
    P4_01 = np.array([1,0,2,3], dtype=np.int32); P4_12 = np.array([0,2,1,3], dtype=np.int32); P4_23 = np.array([0,1,3,2], dtype=np.int32)
    lift_ph = np.zeros(M, dtype=np.int32); lift_dr = np.ones(M, dtype=np.int32)
    E, W = forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L, pair_i, pair_j, forces)
    beta = 1.0 / T
    c1 = math.exp(-gamma * dt); c2 = math.sqrt(T * (1.0 - c1 * c1)); hdt = 0.5 * dt

    def do_md(track):
        nonlocal pair_i, pair_j, nb_idx, nb_cnt, nl_ref, E, W
        for step in range(md_blk):
            for i in range(N):
                for k in range(3):
                    vel[i, k] += hdt * forces[i, k]
                    dx1 = hdt * vel[i, k]; pos[i, k] = (pos[i, k] + dx1) % L
                    vel[i, k] = c1 * vel[i, k] + c2 * np.random.normal()
                    dx2 = hdt * vel[i, k]; pos[i, k] = (pos[i, k] + dx2) % L
                    if track: unwrap[i, k] += dx1 + dx2
            if (step & 7) == 7 and need_rebuild(pos, nl_ref, L, half_skin2):
                pair_i, pair_j, nb_idx, nb_cnt, nl_ref = build_nl_nb(pos, L, r_list)
            E, W = forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L, pair_i, pair_j, forces)
            for i in range(N):
                for k in range(3): vel[i, k] += hdt * forces[i, k]
        if need_rebuild(pos, nl_ref, L, half_skin2):
            pair_i, pair_j, nb_idx, nb_cnt, nl_ref = build_nl_nb(pos, L, r_list)

    def do_nl(aid, track):
        nonlocal pair_i, pair_j, nb_idx, nb_cnt, nl_ref
        ac = 0; at = 0; moved = False
        for _ in range(n_sw):
            for m in range(M):
                if model_id == 0: # otp_open: 1=AutAC_7575, 2=PivS3, 4=LiftS3
                    if aid == 1:
                        ok = try_7575_rescale_exact(pos, unwrap, sig, mol_atoms, atom_slot, m, sig_tpl, bonds, L, beta, track)
                        if ok: moved = True
                    elif aid == 4:
                        if np.random.random() < 0.05: lift_dr[m] = 1 if np.random.random() < 0.5 else -1
                        u01 = (lift_ph[m] == 0 and lift_dr[m] == 1) or (lift_ph[m] == 1 and lift_dr[m] == -1)
                        ok = try_perm_nl(pos, sig, mol_atoms, atom_mol, atom_slot, m, S3_01 if u01 else S3_12, sig_tpl, bonds, angles, k_th, th0, L, beta, nb_idx, nb_cnt)
                        if ok: lift_ph[m] = 1 - lift_ph[m]
                        else: lift_dr[m] = -lift_dr[m]
                    else:
                        ok = try_perm_nl(pos, sig, mol_atoms, atom_mol, atom_slot, m, S3_01 if np.random.random() < 0.5 else S3_12, sig_tpl, bonds, angles, k_th, th0, L, beta, nb_idx, nb_cnt)
                    ac += 1 if ok else 0; at += 1
                elif model_id == 1: # hetero_4mer: 1=Rev4_7575, 2=KinkPiv, 3=Kink+DB
                    if aid == 1:
                        ok = try_7575_rescale_exact(pos, unwrap, sig, mol_atoms, atom_slot, m, sig_tpl, bonds, L, beta, track)
                        if ok: moved = True
                    else:
                        r = np.random.randint(0, 3)
                        p = P4_01 if r == 0 else (P4_12 if r == 1 else P4_23)
                        ok = try_perm_nl(pos, sig, mol_atoms, atom_mol, atom_slot, m, p, sig_tpl, bonds, angles, k_th, th0, L, beta, nb_idx, nb_cnt)
                    ac += 1 if ok else 0; at += 1
                elif model_id == 2:
                    ok = try_perm_nl(pos, sig, mol_atoms, atom_mol, atom_slot, m, A4[np.random.randint(0, 11)], sig_tpl, bonds, angles, k_th, th0, L, beta, nb_idx, nb_cnt)
                    ac += 1 if ok else 0; at += 1
                elif model_id == 3:  # ring_c4: 1=D4 (all 7 non-id), 2=RevGenD4 (rev. {tau0,tau1}), 4=LiftD4 (lifted {tau0,tau1})
                    if aid == 4:
                        if np.random.random() < 0.05: lift_dr[m] = 1 if np.random.random() < 0.5 else -1
                        ut0 = (lift_ph[m] == 0 and lift_dr[m] == 1) or (lift_ph[m] == 1 and lift_dr[m] == -1)
                        ok = try_perm_nl(pos, sig, mol_atoms, atom_mol, atom_slot, m, D4_T0 if ut0 else D4_T1, sig_tpl, bonds, angles, k_th, th0, L, beta, nb_idx, nb_cnt)
                        if ok: lift_ph[m] = 1 - lift_ph[m]
                        else: lift_dr[m] = -lift_dr[m]
                    elif aid == 2:
                        ok = try_perm_nl(pos, sig, mol_atoms, atom_mol, atom_slot, m, D4_T0 if np.random.random() < 0.5 else D4_T1, sig_tpl, bonds, angles, k_th, th0, L, beta, nb_idx, nb_cnt)
                    else:
                        ok = try_perm_nl(pos, sig, mol_atoms, atom_mol, atom_slot, m, D4[np.random.randint(0, 7)], sig_tpl, bonds, angles, k_th, th0, L, beta, nb_idx, nb_cnt)
                    ac += 1 if ok else 0; at += 1
        if aid == 3:
            for _ in range(n_db):
                ok = try_db_nl(pos, mol_atoms, atom_mol, atom_slot, sig_tpl, bonds, angles, k_th, th0, L, beta, 1.32, nb_idx, nb_cnt)
                ac += 1 if ok else 0; at += 1
        if moved and need_rebuild(pos, nl_ref, L, half_skin2):
            pair_i, pair_j, nb_idx, nb_cnt, nl_ref = build_nl_nb(pos, L, r_list)
        return ac, at

    for _ in range(eq_blks):
        do_md(False)
        do_nl(eq_aid, False)
        E, W = forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L, pair_i, pair_j, forces)

    invL = 1.0 / L
    for m in range(M):
        a0 = mol_atoms[m, 0]
        unwrap[a0, 0] = pos[a0, 0]; unwrap[a0, 1] = pos[a0, 1]; unwrap[a0, 2] = pos[a0, 2]
        for k in range(1, n):
            ap = mol_atoms[m, k - 1]; ak = mol_atoms[m, k]
            unwrap[ak, 0] = unwrap[ap, 0] + min_img_s(pos[ak, 0] - pos[ap, 0], L, invL)
            unwrap[ak, 1] = unwrap[ap, 1] + min_img_s(pos[ak, 1] - pos[ap, 1], L, invL)
            unwrap[ak, 2] = unwrap[ap, 2] + min_img_s(pos[ak, 2] - pos[ap, 2], L, invL)

    n_samp = prod_blks // samp_every + 1
    trajs = np.zeros((n_samp, N, 3)); mols_hist = np.zeros((n_samp, M, n), dtype=np.int32)
    trajs[0] = unwrap.copy(); mols_hist[0] = mol_atoms.copy()
    u_sum = 0.0; n_u = 0; ac_tot = 0; at_tot = 0; s_idx = 1
    for blk in range(1, prod_blks + 1):
        do_md(True)
        if algo_id > 0:
            ac, at = do_nl(algo_id, True)
            ac_tot += ac; at_tot += at
            E, W = forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L, pair_i, pair_j, forces)
        if blk % samp_every == 0:
            trajs[s_idx] = unwrap.copy(); mols_hist[s_idx] = mol_atoms.copy()
            u_sum += E / N; n_u += 1; s_idx += 1
    return trajs, mols_hist, u_sum / max(1, n_u), ac_tot / max(1, at_tot), pos.copy(), mol_atoms.copy()

@njit
def run_hvc_nl(pos, vel, sig, mol_atoms, atom_mol, atom_slot, sig_tpl, bonds, angles, k_th, th0, L,
               T_target, T_cold, is_cold, use_nl, dt, gamma, md_blk, model_id, best_aid, n_sw, n_db,
               run_blks, samp_every, seed):
    np.random.seed(seed)
    N = pos.shape[0]; M = mol_atoms.shape[0]; n = mol_atoms.shape[1]
    r_cut_nl = max((2.0 ** (1.0/6.0)) * float(np.max(sig_tpl)), 1.32)
    skin = 0.34; r_list = r_cut_nl + skin; half_skin2 = (0.48 * skin) ** 2
    pair_i, pair_j, nb_idx, nb_cnt, nl_ref = build_nl_nb(pos, L, r_list)
    forces = np.zeros((N, 3)); unwrap = np.zeros((N, 3))
    A4 = np.array([[1,0,3,2],[2,3,0,1],[3,2,1,0],[1,2,0,3],[2,0,1,3],[1,3,2,0],[3,0,2,1],[2,1,3,0],[3,1,0,2],[0,2,3,1],[0,3,1,2]], dtype=np.int32)
    D4_T0 = np.array([0,3,2,1], dtype=np.int32); D4_T1 = np.array([1,0,3,2], dtype=np.int32)
    S3_01 = np.array([1,0,2], dtype=np.int32); S3_12 = np.array([0,2,1], dtype=np.int32)
    P4_01 = np.array([1,0,2,3], dtype=np.int32); P4_12 = np.array([0,2,1,3], dtype=np.int32); P4_23 = np.array([0,1,3,2], dtype=np.int32)
    lift_ph = np.zeros(M, dtype=np.int32); lift_dr = np.ones(M, dtype=np.int32)
    E, W = forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L, pair_i, pair_j, forces)

    def do_md(T_cur, track):
        nonlocal pair_i, pair_j, nb_idx, nb_cnt, nl_ref, E, W
        c1 = math.exp(-gamma * dt); c2 = math.sqrt(T_cur * (1.0 - c1 * c1)); hdt = 0.5 * dt
        for step in range(md_blk):
            for i in range(N):
                for k in range(3):
                    vel[i, k] += hdt * forces[i, k]
                    dx1 = hdt * vel[i, k]; pos[i, k] = (pos[i, k] + dx1) % L
                    vel[i, k] = c1 * vel[i, k] + c2 * np.random.normal()
                    dx2 = hdt * vel[i, k]; pos[i, k] = (pos[i, k] + dx2) % L
                    if track: unwrap[i, k] += dx1 + dx2
            if (step & 7) == 7 and need_rebuild(pos, nl_ref, L, half_skin2):
                pair_i, pair_j, nb_idx, nb_cnt, nl_ref = build_nl_nb(pos, L, r_list)
            E, W = forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L, pair_i, pair_j, forces)
            for i in range(N):
                for k in range(3): vel[i, k] += hdt * forces[i, k]
        if need_rebuild(pos, nl_ref, L, half_skin2):
            pair_i, pair_j, nb_idx, nb_cnt, nl_ref = build_nl_nb(pos, L, r_list)

    def do_nl(T_cur):
        beta = 1.0 / T_cur; ac = 0; at = 0
        for _ in range(n_sw):
            for m in range(M):
                if model_id == 0:
                    if np.random.random() < 0.05: lift_dr[m] = 1 if np.random.random() < 0.5 else -1
                    u01 = (lift_ph[m] == 0 and lift_dr[m] == 1) or (lift_ph[m] == 1 and lift_dr[m] == -1)
                    ok = try_perm_nl(pos, sig, mol_atoms, atom_mol, atom_slot, m, S3_01 if u01 else S3_12, sig_tpl, bonds, angles, k_th, th0, L, beta, nb_idx, nb_cnt)
                    if ok: lift_ph[m] = 1 - lift_ph[m]
                    else: lift_dr[m] = -lift_dr[m]
                    ac += 1 if ok else 0; at += 1
                elif model_id == 1:
                    r = np.random.randint(0, 3)
                    p = P4_01 if r == 0 else (P4_12 if r == 1 else P4_23)
                    ok = try_perm_nl(pos, sig, mol_atoms, atom_mol, atom_slot, m, p, sig_tpl, bonds, angles, k_th, th0, L, beta, nb_idx, nb_cnt)
                    ac += 1 if ok else 0; at += 1
                elif model_id == 2:
                    ok = try_perm_nl(pos, sig, mol_atoms, atom_mol, atom_slot, m, A4[np.random.randint(0, 11)], sig_tpl, bonds, angles, k_th, th0, L, beta, nb_idx, nb_cnt)
                    ac += 1 if ok else 0; at += 1
                elif model_id == 3:
                    if np.random.random() < 0.05: lift_dr[m] = 1 if np.random.random() < 0.5 else -1
                    ut0 = (lift_ph[m] == 0 and lift_dr[m] == 1) or (lift_ph[m] == 1 and lift_dr[m] == -1)
                    ok = try_perm_nl(pos, sig, mol_atoms, atom_mol, atom_slot, m, D4_T0 if ut0 else D4_T1, sig_tpl, bonds, angles, k_th, th0, L, beta, nb_idx, nb_cnt)
                    if ok: lift_ph[m] = 1 - lift_ph[m]
                    else: lift_dr[m] = -lift_dr[m]
                    ac += 1 if ok else 0; at += 1
        if best_aid == 3:
            for _ in range(n_db):
                ok = try_db_nl(pos, mol_atoms, atom_mol, atom_slot, sig_tpl, bonds, angles, k_th, th0, L, beta, 1.32, nb_idx, nb_cnt)
                ac += 1 if ok else 0; at += 1
        return ac, at

    if is_cold:
        stages_T = np.array([1.50, 1.15, T_cold]); stages_b = np.array([400, 600, 1000])
    else:
        stages_T = np.array([3.50, 3.50, 3.50]); stages_b = np.array([400, 400, 400])
    for si in range(3):
        Ts = stages_T[si]; sb = stages_b[si]
        for _ in range(sb):
            do_md(Ts, False); do_nl(Ts)
            E, W = forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L, pair_i, pair_j, forces)

    sd = math.sqrt(T_target)
    for i in range(N):
        for k in range(3): vel[i, k] = sd * np.random.normal()
    invL = 1.0 / L
    for m in range(M):
        a0 = mol_atoms[m, 0]
        unwrap[a0, 0] = pos[a0, 0]; unwrap[a0, 1] = pos[a0, 1]; unwrap[a0, 2] = pos[a0, 2]
        for k in range(1, n):
            ap = mol_atoms[m, k - 1]; ak = mol_atoms[m, k]
            unwrap[ak, 0] = unwrap[ap, 0] + min_img_s(pos[ak, 0] - pos[ap, 0], L, invL)
            unwrap[ak, 1] = unwrap[ap, 1] + min_img_s(pos[ak, 1] - pos[ap, 1], L, invL)
            unwrap[ak, 2] = unwrap[ap, 2] + min_img_s(pos[ak, 2] - pos[ap, 2], L, invL)

    n_samp = run_blks // samp_every + 1
    trajs = np.zeros((n_samp, N, 3)); mols_hist = np.zeros((n_samp, M, n), dtype=np.int32)
    u_hist = np.zeros(n_samp); P_hist = np.zeros(n_samp)
    E, W = forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L, pair_i, pair_j, forces)
    rho = N / (L * L * L)
    trajs[0] = unwrap.copy(); mols_hist[0] = mol_atoms.copy(); u_hist[0] = E / N; P_hist[0] = rho * T_target + W / (3.0 * L**3)
    ac_tot = 0; at_tot = 0; s_idx = 1
    for blk in range(1, run_blks + 1):
        do_md(T_target, True)
        if use_nl:
            ac, at = do_nl(T_target); ac_tot += ac; at_tot += at
            E, W = forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L, pair_i, pair_j, forces)
        if blk % samp_every == 0:
            trajs[s_idx] = unwrap.copy(); mols_hist[s_idx] = mol_atoms.copy()
            u_hist[s_idx] = E / N; P_hist[s_idx] = rho * T_target + W / (3.0 * L**3)
            s_idx += 1
    return trajs, mols_hist, u_hist, P_hist, ac_tot / max(1, at_tot), pos.copy(), mol_atoms.copy()

# =============================================================================
# INITIALIZATION & CORRELATOR HELPERS
# =============================================================================
def init_single_box(model_name, M, T, seed, rho=1.2):
    spec = MODEL_SPECS[model_name]
    n = spec['n']; N = M * n; L_tgt = (N / rho) ** (1.0 / 3.0)
    bonds = np.array(spec['bonds'], dtype=np.int32)
    angles = np.array(spec['angles'], dtype=np.int32) if spec['angles'] else np.zeros((0, 3), dtype=np.int32)
    sig_tpl = np.array(spec['sig'], dtype=np.float64)
    k_th = float(spec['k_th']); th0 = math.radians(spec['th0_deg']); chiral = spec['chiral']
    rng = np.random.default_rng(seed)

    d = 0.98 if chiral else 0.96
    tpl = np.zeros((n, 3))
    if model_name == 'otp_open':
        tpl = np.array([[d,0,0],[0,0,0],[d*math.cos(th0), d*math.sin(th0), 0]], float)
    elif model_name == 'hetero_4mer':
        tpl[0]=[0,0,0]; tpl[1]=[d,0,0]
        tpl[2]=[d*(1-math.cos(th0)), d*math.sin(th0), 0]
        u = tpl[1] - tpl[2]; u /= np.linalg.norm(u)
        tpl[3] = tpl[2] + d*(math.cos(th0)*u + math.sin(th0)*np.array([0.,0.,1.]))
    elif model_name == 'chiral_k4':
        s = d / (2.0 * math.sqrt(2.0))
        tpl = np.array([[s,s,s],[s,-s,-s],[-s,s,-s],[-s,-s,s]], float)
        if np.dot(tpl[1]-tpl[0], np.cross(tpl[2]-tpl[0], tpl[3]-tpl[0])) < 0: tpl[[2,3]] = tpl[[3,2]]
    elif model_name == 'ring_c4':
        tpl = np.array([[0,0,0],[d,0,0],[d,d,0],[0,d,0]], float)
    tpl -= tpl.mean(axis=0)

    ng = int(math.ceil(M ** (1.0 / 3.0)))
    min_step = 3.1 if model_name == 'hetero_4mer' else 2.4
    L_init = max((N / 0.22) ** (1.0 / 3.0), ng * min_step)
    step = L_init / ng
    pos = np.zeros((N, 3))
    sig = np.tile(sig_tpl, M).copy()
    mol_atoms = np.arange(N, dtype=np.int32).reshape(M, n).copy()
    atom_mol = np.repeat(np.arange(M, dtype=np.int32), n).copy()
    atom_slot = np.tile(np.arange(n, dtype=np.int32), M).copy()
    for m in range(M):
        c = np.array([(m % ng) + 0.5, ((m // ng) % ng) + 0.5, (m // (ng * ng)) + 0.5]) * step
        Q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        if np.linalg.det(Q) < 0: Q[:, 0] *= -1.0
        pos[mol_atoms[m]] = (c + (Q @ tpl.T).T) % L_init

    vel = rng.normal(0.0, 0.8, (N, 3))
    forces = np.zeros((N, 3))
    r_list = max((2.0 ** (1.0/6.0)) * float(sig_tpl.max()), 1.32) + 0.34
    L_cur = L_init
    n_stages = 36
    for st in range(1, n_stages + 1):
        L_new = L_init * ((L_tgt / L_init) ** (st / n_stages))
        ratio = L_new / L_cur
        p_mol = pos.reshape(M, n, 3)
        pm_u = np.zeros_like(p_mol); pm_u[:, 0] = p_mol[:, 0]
        for k in range(1, n): pm_u[:, k] = pm_u[:, k-1] + min_img_np(p_mol[:, k] - p_mol[:, k-1], L_cur)
        cm = pm_u.mean(axis=1, keepdims=True)
        pos = ((cm % L_cur) * ratio + (pm_u - cm)).reshape(N, 3) % L_new
        L_cur = L_new
        pi, pj, _, _, _ = build_nl_nb(pos, L_cur, r_list)
        forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L_cur, pi, pj, forces)
        # 16 damped BAOAB steps
        dt_i = 0.0004; gam = 10.0; c1 = math.exp(-gam * dt_i); c2 = math.sqrt(1.5 * (1.0 - c1*c1)); hdt = 0.5 * dt_i
        for _ in range(16):
            vel += hdt * forces; pos = (pos + hdt * vel) % L_cur
            vel = c1 * vel + c2 * rng.normal(size=(N, 3)); pos = (pos + hdt * vel) % L_cur
            forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L_cur, pi, pj, forces)
            vel += hdt * forces

    pi, pj, _, _, _ = build_nl_nb(pos, L_tgt, r_list)
    forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L_tgt, pi, pj, forces)
    dt_i = 0.0006; gam = 8.0; c1 = math.exp(-gam * dt_i); c2 = math.sqrt(1.5 * (1.0 - c1*c1)); hdt = 0.5 * dt_i
    for _ in range(60):
        vel += hdt * forces; pos = (pos + hdt * vel) % L_tgt
        vel = c1 * vel + c2 * rng.normal(size=(N, 3)); pos = (pos + hdt * vel) % L_tgt
        forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L_tgt, pi, pj, forces)
        vel += hdt * forces

    if chiral:
        for _ in range(4):
            pm = pos[mol_atoms]
            d1 = min_img_np(pm[:, 1] - pm[:, 0], L_tgt)
            d2 = min_img_np(pm[:, 2] - pm[:, 0], L_tgt)
            d3 = min_img_np(pm[:, 3] - pm[:, 0], L_tgt)
            invs = np.nonzero(np.einsum('mj,mj->m', d1, np.cross(d2, d3)) <= 0.0)[0]
            if len(invs) == 0: break
            for mi in invs:
                a2, a3 = mol_atoms[mi, 2], mol_atoms[mi, 3]
                tmp = pos[a2].copy(); pos[a2] = pos[a3]; pos[a3] = tmp
            vel[:] = 0.0
            pi, pj, _, _, _ = build_nl_nb(pos, L_tgt, r_list)
            forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L_tgt, pi, pj, forces)
            dt_i = 0.0004; gam = 15.0; c1 = math.exp(-gam * dt_i); c2 = math.sqrt(0.8 * (1.0 - c1*c1)); hdt = 0.5 * dt_i
            for _ in range(30):
                vel += hdt * forces; pos = (pos + hdt * vel) % L_tgt
                vel = c1 * vel + c2 * rng.normal(size=(N, 3)); pos = (pos + hdt * vel) % L_tgt
                forces_energy_virial_nl(pos, sig, mol_atoms, bonds, angles, k_th, th0, L_tgt, pi, pj, forces)
                vel += hdt * forces
        assert chirality_single(pos, mol_atoms, L_tgt, True) == 1.0
    vel = rng.normal(0.0, math.sqrt(T), (N, 3))
    return pos, vel, sig, mol_atoms, atom_mol, atom_slot, sig_tpl, bonds, angles, k_th, th0, L_tgt

def compute_correlators_stationary(tr, mols_hist, dt_samp, q_atom, q_cm, L):
    ns, N, _ = tr.shape; max_lag = ns - 1
    lags = np.unique(np.concatenate([np.arange(1, min(18, max_lag + 1)), np.geomspace(1, max_lag, 38).astype(int)]))
    lags = lags[lags <= max_lag]
    t_lags = lags * dt_samp
    tr_rel = tr - tr.mean(axis=1, keepdims=True)
    Fs = np.zeros(len(lags)); Fcm = np.zeros(len(lags)); C2 = np.zeros(len(lags))
    for k, lag in enumerate(lags):
        dr = np.linalg.norm(tr_rel[lag:] - tr_rel[:-lag], axis=2)
        Fs[k] = float(np.mean(np.sinc(q_atom * dr / math.pi)))
        T0 = ns - lag
        t0_idx = np.arange(T0)[:, None, None]
        m0 = mols_hist[:T0]
        p0 = tr_rel[t0_idx, m0]; p1 = tr_rel[t0_idx + lag, m0]
        disp = p1 - p0
        Fcm[k] = float(np.mean(np.sinc(q_cm * np.linalg.norm(disp.mean(axis=2), axis=2) / math.pi)))
        b0 = p0[:, :, 1:, :] - p0[:, :, :-1, :]; b0 = b0 - L * np.rint(b0 / L)
        u0 = b0.sum(axis=2); u1 = u0 + (disp[:, :, -1, :] - disp[:, :, 0, :])
        u0 /= np.maximum(1e-12, np.linalg.norm(u0, axis=2, keepdims=True))
        u1 /= np.maximum(1e-12, np.linalg.norm(u1, axis=2, keepdims=True))
        dots = np.sum(u0 * u1, axis=2)
        C2[k] = float(np.mean(0.5 * (3.0 * dots * dots - 1.0)))
    return t_lags, Fs, Fcm, C2

def worker_eq_prod(args):
    group, mname, M, tag, aid, eq_aid, T, eq_blks, prod_blks, se, seed = args
    spec = MODEL_SPECS[mname]
    pos, vel, sig, ma, am, asl, sig_tpl, bonds, angles, k_th, th0, L = init_single_box(mname, M, T, seed)
    tr, mh, um, acc, pf, maf = run_eq_prod_nl(
        pos, vel, sig, ma, am, asl, sig_tpl, bonds, angles, k_th, th0, L,
        T, spec['dt'], 0.25, spec['md_blk'], spec['id'], aid, eq_aid,
        spec['n_sw'], max(1, M // 3), eq_blks, prod_blks, se, seed + 100000
    )
    tl, Fs, Fcm, C2 = compute_correlators_stationary(tr, mh, spec['md_blk'] * spec['dt'] * se, spec['q_atom'], spec['q_cm'], L)
    q6 = compute_Q6_single(pf, L); fR = chirality_single(pf, maf, L, spec['chiral'])
    return dict(
        group=group, model=mname, M=M, tag=tag, T=T, eq_blks=eq_blks, prod_blks=prod_blks,
        t_eq=round(eq_blks * 0.036, 3), t_prod=round(prod_blks * 0.036, 3),
        u=float(um), acc=float(acc), Q6=q6, fR=fR,
        t_lags=[round(float(x), 5) for x in tl],
        Fs=[round(float(x), 6) for x in Fs],
        Fcm=[round(float(x), 6) for x in Fcm],
        C2=[round(float(x), 6) for x in C2],
    )

def worker_hvc(args):
    mname, M, T_tgt, T_cold, is_cold, use_nl, run_blks, se, seed = args
    spec = MODEL_SPECS[mname]
    pos, vel, sig, ma, am, asl, sig_tpl, bonds, angles, k_th, th0, L = init_single_box(mname, M, T_tgt, seed)
    tr, mh, uh, Ph, acc, pf, maf = run_hvc_nl(
        pos, vel, sig, ma, am, asl, sig_tpl, bonds, angles, k_th, th0, L,
        T_tgt, T_cold, is_cold, use_nl, spec['dt'], 0.25, spec['md_blk'],
        spec['id'], spec['best_algo'], spec['n_sw'], max(1, M // 3),
        run_blks, se, seed + 200000
    )
    tr_rel = tr - tr.mean(axis=1, keepdims=True)
    m0 = mh[0]; p0 = tr_rel[0, m0]; p_end = tr_rel[-1, m0]
    Fs_e = float(np.mean(np.sinc(spec['q_atom'] * np.linalg.norm(tr_rel[-1] - tr_rel[0], axis=1) / math.pi)))
    disp = p_end - p0
    Fcm_e = float(np.mean(np.sinc(spec['q_cm'] * np.linalg.norm(disp.mean(axis=1), axis=1) / math.pi)))
    b0 = p0[:, 1:, :] - p0[:, :-1, :]; b0 = b0 - L * np.rint(b0 / L)
    u0 = b0.sum(axis=1); u1 = u0 + (disp[:, -1, :] - disp[:, 0, :])
    u0 /= np.linalg.norm(u0, axis=1, keepdims=True); u1 /= np.linalg.norm(u1, axis=1, keepdims=True)
    dots = np.sum(u0 * u1, axis=1)
    C2_e = float(np.mean(0.5 * (3.0 * dots * dots - 1.0)))
    q6 = compute_Q6_single(pf, L); fR = chirality_single(pf, maf, L, spec['chiral'])
    n_late = max(5, len(uh) * 3 // 10)
    return dict(
        model=mname, M=M, T=T_tgt, T_cold=T_cold, cold=bool(is_cold), nl=bool(use_nl),
        t_run=round(run_blks * 0.036, 3),
        u_early=float(uh[:4].mean()), u_late=float(uh[-n_late:].mean()),
        P_late=float(Ph[-n_late:].mean()), acc=float(acc),
        Fs_e=Fs_e, Fcm_e=Fcm_e, C2_e=C2_e, Q6=q6, fR=fR,
    )

def warmup_jit():
    # Compile ALL Numba kernels in parent process BEFORE forking workers!
    _ = worker_eq_prod(('warm', 'otp_open', 24, 'LiftS3', 4, 4, 2.2, 4, 8, 4, 1))
    _ = worker_eq_prod(('warm', 'otp_open', 24, 'AutAC_7575', 1, 4, 2.2, 4, 8, 4, 2))
    _ = worker_eq_prod(('warm', 'hetero_4mer', 20, 'Kink+DB', 3, 3, 2.6, 4, 8, 4, 3))
    _ = worker_eq_prod(('warm', 'ring_c4', 20, 'RevGenD4', 2, 4, 2.2, 4, 8, 4, 5))
    _ = worker_hvc(('otp_open', 24, 1.4, 0.9, True, True, 8, 4, 4))

def main():
    ap = argparse.ArgumentParser()
    default_out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "m48_benchmark_data.json")
    ap.add_argument("--out", default=default_out)
    ap.add_argument("--workers", type=int, default=min(10, os.cpu_count() or 1))
    ap.add_argument("--merge-base", default=None,
                    help="Optional base JSON to merge missing jobs into without recomputing identical deterministic seeds.")
    args = ap.parse_args()

    t_all = time.time()
    print(f"HAS_NUMBA={HAS_NUMBA}, workers={args.workers}; warming up JIT in parent process...")
    warmup_jit()
    print(f"JIT ready in {time.time()-t_all:.1f}s.")

    eq_jobs = []
    s = 10000
    # -------------------------------------------------------------------------
    # PART A: M=48 Supercooled Dynamics & #7575 Bond-Rescaling Ablations (R=8)
    # -------------------------------------------------------------------------
    # otp_open (M=48, N=144)
    for T, eqb, prb, se, tags in [
        (2.20, 1000,  3000, 10, [('MD',0), ('LiftS3',4)]),
        (1.80, 1500,  4500, 15, [('MD',0), ('LiftS3',4)]),
        (1.55, 2000,  6000, 20, [('MD',0), ('LiftS3',4)]),
        (1.40, 2500,  9000, 25, [('MD',0), ('AutAC_7575',1), ('PivS3',2), ('LiftS3',4)]),
        (1.25, 4500, 14000, 35, [('MD',0), ('AutAC_7575',1), ('PivS3',2), ('LiftS3',4)]),
        (1.15, 6500, 20000, 50, [('AutAC_7575',1), ('PivS3',2), ('LiftS3',4)]),
    ]:
        for tag, aid in tags:
            for _ in range(8):
                eq_jobs.append(('partA_m48', 'otp_open', 48, tag, aid, 4, T, eqb, prb, se, s)); s += 1

    # hetero_4mer (M=48, N=192)
    for T, eqb, prb, se, tags in [
        (2.60, 1000,  3000, 10, [('MD',0), ('Kink+DB',3)]),
        (2.10, 1500,  4500, 15, [('MD',0), ('Kink+DB',3)]),
        (1.75, 2000,  6000, 20, [('MD',0), ('Kink+DB',3)]),
        (1.54, 2500,  8000, 25, [('MD',0), ('Rev4_7575',1), ('KinkPiv',2), ('Kink+DB',3)]),
        (1.35, 4500, 14000, 35, [('MD',0), ('Rev4_7575',1), ('KinkPiv',2), ('Kink+DB',3)]),
        (1.20, 6500, 18000, 45, [('Rev4_7575',1), ('KinkPiv',2), ('Kink+DB',3)]),
    ]:
        for tag, aid in tags:
            for _ in range(8):
                eq_jobs.append(('partA_m48', 'hetero_4mer', 48, tag, aid, 3, T, eqb, prb, se, s)); s += 1

    # chiral_k4 (M=48, N=192)
    for T, eqb, prb, se, tags in [
        (3.50, 1000,  3000, 10, [('MD',0), ('A4',1)]),
        (2.80, 1500,  4500, 15, [('MD',0), ('A4',1)]),
        (2.25, 2000,  6000, 20, [('MD',0), ('A4',1)]),
        (1.88, 2500,  8000, 25, [('MD',0), ('A4',1)]),
        (1.55, 4500, 14000, 35, [('MD',0), ('A4',1)]),
        (1.35, 6000, 16000, 40, [('A4',1)]),
        (1.25, 7000, 20000, 50, [('A4',1)]),
    ]:
        for tag, aid in tags:
            for _ in range(8):
                eq_jobs.append(('partA_m48', 'chiral_k4', 48, tag, aid, 1, T, eqb, prb, se, s)); s += 1

    # ring_c4 (M=48, N=192)
    for T, eqb, prb, se, tags in [
        (2.60, 1000,  3000, 10, [('MD',0), ('LiftD4',4)]),
        (2.10, 1500,  4500, 15, [('MD',0), ('LiftD4',4)]),
        (1.80, 2000,  6000, 20, [('MD',0), ('LiftD4',4)]),
        (1.58, 2500,  8000, 25, [('MD',0), ('D4',1), ('LiftD4',4)]),
        (1.35, 4500, 14000, 35, [('MD',0), ('D4',1), ('LiftD4',4)]),
        (1.20, 6000, 18000, 45, [('D4',1), ('LiftD4',4)]),
        (1.12, 7000, 20000, 50, [('D4',1), ('LiftD4',4)]),
    ]:
        for tag, aid in tags:
            for _ in range(8):
                eq_jobs.append(('partA_m48', 'ring_c4', 48, tag, aid, 4, T, eqb, prb, se, s)); s += 1

    # -------------------------------------------------------------------------
    # PART B1: Explicit 1x vs 4x Equilibration-Length Stationarity Check (M=48, R=8)
    # -------------------------------------------------------------------------
    for mname, tag, aid, T, eq1, eq4, prb, se in [
        ('otp_open',    'LiftS3',  4, 1.25, 2000,  8000, 14000, 35),
        ('hetero_4mer', 'Kink+DB', 3, 1.20, 2500, 10000, 18000, 45),
        ('chiral_k4',   'A4',      1, 1.25, 2500, 10000, 20000, 50),
        ('ring_c4',     'LiftD4',  4, 1.12, 2500, 10000, 20000, 50),
    ]:
        for eqb, lbl in [(eq1, 'eq_1x'), (eq4, 'eq_4x')]:
            for _ in range(8):
                eq_jobs.append(('partB_4xeq', mname, 48, f"{tag}_{lbl}", aid, aid, T, eqb, prb, se, s)); s += 1

    # Additional strictly amorphous 1x vs 4x eq checks for otp_open (T=1.40) and hetero_4mer (T=1.35)
    s_extra = 90000
    for mname, tag, aid, T, eq1, eq4, prb, se in [
        ('otp_open',    'LiftS3',  4, 1.40, 2000,  8000,  9000, 25),
        ('hetero_4mer', 'Kink+DB', 3, 1.35, 2500, 10000, 14000, 35),
    ]:
        for eqb, lbl in [(eq1, 'eq_1x'), (eq4, 'eq_4x')]:
            for _ in range(8):
                eq_jobs.append(('partB_4xeq_amorph', mname, 48, f"{tag}_{lbl}", aid, aid, T, eqb, prb, se, s_extra)); s_extra += 1

    # Reversible 2-generator D4 control on ring_c4 (RevGenD4: uniform over exact same {tau0, tau1} as LiftD4)
    # Uses dedicated seed block so all existing deterministic seeds stay bit-for-bit identical.
    s_revgen = 95000
    for T, eqb, prb, se in [
        (1.58, 2500,  8000, 25),
        (1.35, 4500, 14000, 35),
        (1.20, 6000, 18000, 45),
        (1.12, 7000, 20000, 50),
    ]:
        for _ in range(8):
            eq_jobs.append(('partA_m48', 'ring_c4', 48, 'RevGenD4', 2, 4, T, eqb, prb, se, s_revgen)); s_revgen += 1

    # -------------------------------------------------------------------------
    # PART B2: Negative-control audit of old M=20 under-equilibrated runs (450 vs 1800)
    #          and M=20 vs M=48 finite-size ordering check on hetero_4mer (T=1.40)
    # -------------------------------------------------------------------------
    for mname, tag, aid, T in [('hetero_4mer', 'Kink+DB', 3, 0.97), ('ring_c4', 'LiftD4', 4, 0.98)]:
        for eqb in (450, 1800):
            for _ in range(8):
                eq_jobs.append(('partB_old_aging', mname, 20, f"{tag}_eq{eqb}", aid, aid, T, eqb, 2150, 35, s)); s += 1
    for M_fs in (20, 48):
        for _ in range(8):
            eq_jobs.append(('partB_fs_q6', 'hetero_4mer', M_fs, f"Kink+DB_M{M_fs}", 3, 3, 1.40, 6000, 10000, 40, s)); s += 1

    # -------------------------------------------------------------------------
    # PART C: M=48 Independent Hot-Start (T=3.5) vs Cold-Start Convergence (8+8 reps)
    # -------------------------------------------------------------------------
    hvc_jobs = []
    for mname, Tt, Tc in [('otp_open', 1.25, 0.85), ('hetero_4mer', 1.30, 0.85),
                          ('chiral_k4', 1.45, 0.90), ('ring_c4', 1.25, 0.85)]:
        for use_nl in (False, True):
            for is_cold in (False, True):
                for _ in range(8):
                    hvc_jobs.append((mname, 48, Tt, Tc, is_cold, use_nl, 10000, 50, s)); s += 1

    base_eq_res = []
    base_hvc_res = []
    base_meta = {}
    if args.merge_base:
        with open(args.merge_base) as fp:
            bdata = json.load(fp)
        base_eq_res = bdata['eq_records']
        base_hvc_res = bdata['hvc_records']
        base_meta = bdata.get('meta', {})
        have_eq = {}
        for r in base_eq_res:
            key = (r['group'], r['model'], r['M'], r['tag'], round(float(r['T']), 6), r['eq_blks'], r['prod_blks'])
            have_eq[key] = have_eq.get(key, 0) + 1
        needed_eq = []
        used = {}
        for j in eq_jobs:
            key = (j[0], j[1], j[2], j[3], round(float(j[6]), 6), j[7], j[8])
            cnt = used.get(key, 0)
            if cnt < have_eq.get(key, 0):
                used[key] = cnt + 1
            else:
                needed_eq.append(j)
        eq_jobs = needed_eq
        if len(base_hvc_res) == len(hvc_jobs):
            hvc_jobs = []
        print(f"Merge mode from {args.merge_base}: keeping {len(base_eq_res)} eq + {len(base_hvc_res)} hvc records; running {len(eq_jobs)} new eq + {len(hvc_jobs)} new hvc jobs.")

    # Sort eq_jobs longest-first (LPT) for optimal load balance
    eq_jobs.sort(key=lambda j: -(j[2] * (j[7] + j[8])))

    ctx = multiprocessing.get_context("fork")
    t_eq = float(base_meta.get('wall_seconds_partAB', 0.0))
    eq_res = list(base_eq_res)
    if eq_jobs:
        print(f"Launching {len(eq_jobs)} Part A+B jobs on {args.workers} workers...")
        t0 = time.time()
        with ProcessPoolExecutor(max_workers=args.workers, mp_context=ctx) as ex:
            new_eq = list(ex.map(worker_eq_prod, eq_jobs))
        dt_eq = time.time() - t0
        t_eq = dt_eq if not args.merge_base else round(t_eq + dt_eq, 2)
        eq_res.extend(new_eq)
        print(f"Part A+B finished in {dt_eq:.1f}s.")

    t_hvc = float(base_meta.get('wall_seconds_partC', 0.0))
    hvc_res = list(base_hvc_res)
    if hvc_jobs:
        print(f"Launching {len(hvc_jobs)} Part C (8+8 hot-vs-cold) jobs on {args.workers} workers...")
        t1 = time.time()
        with ProcessPoolExecutor(max_workers=args.workers, mp_context=ctx) as ex:
            new_hvc = list(ex.map(worker_hvc, hvc_jobs))
        dt_hvc = time.time() - t1
        t_hvc = dt_hvc if not args.merge_base else round(t_hvc + dt_hvc, 2)
        hvc_res.extend(new_hvc)
        print(f"Part C finished in {dt_hvc:.1f}s.")

    payload = dict(
        meta=dict(
            generator="run_m48_benchmark.py",
            wall_seconds_partAB=round(t_eq, 2),
            wall_seconds_partC=round(t_hvc, 2),
            n_eq_records=len(eq_res),
            n_hvc_records=len(hvc_res),
        ),
        eq_records=eq_res,
        hvc_records=hvc_res,
    )
    with open(args.out, "w") as fp:
        json.dump(payload, fp)
    print(f"Saved {args.out} ({os.path.getsize(args.out)/1e6:.2f} MB) in {time.time()-t_all:.1f}s total!")

if __name__ == '__main__':
    main()
