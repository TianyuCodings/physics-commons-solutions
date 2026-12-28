#!/usr/bin/env python3
"""
Self-contained verification script for PC-004476 (PC-4476):
Non-local topological rewiring, distance-shell bond-rebridging, and irreversible
lifted dihedral-Cayley-cycle flip Monte Carlo algorithms for off-lattice molecular
glass formers.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Reproduces every theorem check, pure-MC Boltzmann invariance test, supercooled T_g
equilibration/speedup curve, head-to-head baseline ablation, and independent
hot-vs-cold replica convergence test reported in SOLUTION.md.
"""

import os
# Prevent BLAS thread oversubscription inside worker processes
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import itertools
import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.optimize import curve_fit
from scipy.special import sph_harm_y

WCA_RC2_FAC = 2.0 ** (1.0 / 3.0)
INTRA4_I = np.array([0, 0, 0, 1, 1, 2], dtype=np.int32)
INTRA4_J = np.array([1, 2, 3, 2, 3, 3], dtype=np.int32)

# Proper chiral tetrahedral subgroup A4 subset SO(3) (11 non-identity elements)
A4_PERMS = np.array([
    [1,0,3,2], [2,3,0,1], [3,2,1,0],
    [1,2,0,3], [2,0,1,3], [1,3,2,0], [3,0,2,1],
    [2,1,3,0], [3,1,0,2], [0,2,3,1], [0,3,1,2],
], dtype=np.int32)
# Full dihedral group D4 of the 4-ring C4 (7 non-identity elements)
D4_PERMS = np.array([
    [1,2,3,0], [2,3,0,1], [3,0,1,2],
    [0,3,2,1], [2,1,0,3], [1,0,3,2], [3,2,1,0],
], dtype=np.int32)
# Minimal low-barrier Coxeter involution generators of D4 (max |Delta sigma| = 0.08):
# tau_0 = (1,3), tau_1 = (0,1)(2,3); (tau_1 o tau_0) = [1,2,3,0] has order 4 => <tau_0, tau_1> = D4 (8-cycle).
D4_T0 = np.array([0,3,2,1], dtype=np.int32)
D4_T1 = np.array([1,0,3,2], dtype=np.int32)
# Improper reflections/rotoreflections S4 \ A4 (used only as chiral negative control in Suite 2)
S4_IMPROPER = np.array([
    [1,0,2,3], [2,1,0,3], [3,1,2,0], [0,2,1,3], [0,3,2,1], [0,1,3,2],
], dtype=np.int32)
S4_ALL = np.vstack([A4_PERMS, S4_IMPROPER])
# Prior-art #7575 end-to-end chain reversal on 4-mer
REV4 = np.array([[3,2,1,0]], dtype=np.int32)

# All four models anchored strictly to Simon-Barrat-Berthier (PRX 16, 011035 (2026), arXiv:2506.21290)
# WCA + FENE parameters (epsilon=1, U_FENE = -33.75 ln(1 - (r/(1.5 sig_ij))^2), rho = N/V = 1.2).
# System sizes: M=24 (N=72, L=3.915) for 3-mers, M=20 (N=80, L=4.055) for 4-mers (L > 3.1 r_WCA, > 2.9 R_c).
MODEL_SPECS = {
    'otp_open': dict(
        n=3, M_std=24, dt=0.003, md_blk=12,
        bonds=[[0,1],[1,2]], angles=[[0,1,2]],
        sig=[0.90, 1.00, 1.10], k_th=10.0, th0_deg=75.0, chiral=False, uses_db=True,
        q_atom=7.4, q_cm=5.1, best_algo=4, best_name='LiftS3',
    ),
    'hetero_4mer': dict(
        n=4, M_std=20, dt=0.003, md_blk=12,
        bonds=[[0,1],[1,2],[2,3]], angles=[[0,1,2],[1,2,3]],
        sig=[0.90, 0.967, 1.033, 1.10], k_th=5.0, th0_deg=90.0, chiral=False, uses_db=True,
        q_atom=7.4, q_cm=4.8, best_algo=3, best_name='Kink+DB',
    ),
    'chiral_k4': dict(
        n=4, M_std=20, dt=0.002, md_blk=18,
        bonds=[[0,1],[0,2],[0,3],[1,2],[1,3],[2,3]], angles=[],
        sig=[0.90, 0.967, 1.033, 1.10], k_th=0.0, th0_deg=0.0, chiral=True, uses_db=False,
        q_atom=7.4, q_cm=4.5, best_algo=1, best_name='A4',
    ),
    'ring_c4': dict(
        n=4, M_std=20, dt=0.003, md_blk=12,
        bonds=[[0,1],[1,2],[2,3],[3,0]], angles=[[3,0,1],[0,1,2],[1,2,3],[2,3,0]],
        sig=[0.88, 0.96, 1.12, 1.04], k_th=10.0, th0_deg=90.0, chiral=False, uses_db=False,
        q_atom=7.4, q_cm=4.8, best_algo=4, best_name='LiftD4',
    ),
}

def min_img(dr, L):
    return dr - L * np.rint(dr * (1.0 / L))


# =============================================================================
# BATCHED PURE-NUMPY ENGINE (MD + Pure MC + Exact Colored Nonlocal Sweeps)
# =============================================================================
class BatchedMolecularSim:
    def __init__(self, model_name, M, B, T_arr, rho=1.2, seed=42):
        spec = MODEL_SPECS[model_name]
        self.model_name = model_name
        self.spec = spec
        self.M = M; self.n = spec['n']; self.N = M * self.n; self.B = B
        self.rho = rho; self.L = (self.N / rho) ** (1.0 / 3.0)
        self.bonds = np.array(spec['bonds'], dtype=np.int32)
        self.angles = np.array(spec['angles'], dtype=np.int32) if spec['angles'] else np.zeros((0, 3), dtype=np.int32)
        self.sig_tpl = np.array(spec['sig'], dtype=np.float64)
        self.k_th = float(spec['k_th']); self.th0 = math.radians(spec['th0_deg'])
        self.chiral = spec['chiral']
        self.uses_db = spec['uses_db']
        self.rc_db = 1.32
        self.r_wca_max = (2.0 ** (1.0 / 6.0)) * float(self.sig_tpl.max())
        self.r_cut_nl = max(self.r_wca_max, self.rc_db) if self.uses_db else self.r_wca_max
        self.skin = min(0.34, max(0.24, 0.48 * self.L - self.r_cut_nl))
        self.T = np.asarray(T_arr, dtype=np.float64).reshape(B)
        self.beta = 1.0 / self.T
        self.rng = np.random.default_rng(seed)
        self.b_idx = np.arange(B, dtype=np.int32)
        self.b_off = (self.b_idx * self.N)[:, None]
        self.BN = B * self.N
        self.iu, self.ju = np.triu_indices(self.N, k=1)
        # Per-molecule lifted Cayley-cycle state (phase p_m in {0,1}, direction eps_m in {-1,+1})
        self.lift_phase = np.zeros((B, M), dtype=np.int32)
        self.lift_dir = np.ones((B, M), dtype=np.int32)
        self.color_cols = -np.ones((B, M), dtype=np.int32)
        self.dirty_b = np.ones(B, dtype=bool)
        self.color_groups = []
        self._init_batch_clean()

    def _make_template(self):
        d = 0.98 if self.chiral else 0.96
        n = self.n; th0 = self.th0
        tpl = np.zeros((n, 3))
        if self.model_name == 'otp_open':
            tpl = np.array([[d,0,0],[0,0,0],[d*math.cos(th0), d*math.sin(th0), 0]], float)
        elif self.model_name == 'hetero_4mer':
            tpl[0]=[0,0,0]; tpl[1]=[d,0,0]
            tpl[2]=[d*(1-math.cos(th0)), d*math.sin(th0), 0]
            u = tpl[1] - tpl[2]; u /= np.linalg.norm(u)
            tpl[3] = tpl[2] + d*(math.cos(th0)*u + math.sin(th0)*np.array([0.,0.,1.]))
        elif self.model_name == 'chiral_k4':
            s = d / (2.0 * math.sqrt(2.0))
            tpl = np.array([[s,s,s],[s,-s,-s],[-s,s,-s],[-s,-s,s]], float)
            if np.dot(tpl[1]-tpl[0], np.cross(tpl[2]-tpl[0], tpl[3]-tpl[0])) < 0:
                tpl[[2,3]] = tpl[[3,2]]
        elif self.model_name == 'ring_c4':
            tpl = np.array([[0,0,0],[d,0,0],[d,d,0],[0,d,0]], float)
        tpl -= tpl.mean(axis=0)
        return tpl

    def _init_batch_clean(self):
        L_tgt = self.L
        ng = int(math.ceil(self.M ** (1.0 / 3.0)))
        min_step = 3.1 if self.model_name == 'hetero_4mer' else 2.4
        L_init = max((self.N / 0.22) ** (1.0 / 3.0), ng * min_step)
        step = L_init / ng
        tpl = self._make_template()
        self.pos = np.zeros((self.B, self.N, 3))
        self.sig = np.broadcast_to(np.tile(self.sig_tpl, self.M), (self.B, self.N)).copy()
        self.mol_atoms = np.broadcast_to(np.arange(self.N, dtype=np.int32).reshape(self.M, self.n), (self.B, self.M, self.n)).copy()
        self.atom_mol = np.broadcast_to(np.repeat(np.arange(self.M, dtype=np.int32), self.n), (self.B, self.N)).copy()
        self.atom_slot = np.broadcast_to(np.tile(np.arange(self.n, dtype=np.int32), self.M), (self.B, self.N)).copy()
        for b in range(self.B):
            for m in range(self.M):
                c = np.array([(m%ng)+0.5, ((m//ng)%ng)+0.5, (m//(ng*ng))+0.5]) * step
                Q, _ = np.linalg.qr(self.rng.normal(size=(3,3)))
                if np.linalg.det(Q) < 0: Q[:,0] *= -1.0
                self.pos[b, self.mol_atoms[b, m]] = (c + (Q @ tpl.T).T) % L_init
        L_cur = L_init
        self.vel = self.rng.normal(0.0, 0.8, (self.B, self.N, 3))
        T_save = self.T.copy()
        self.T = np.full(self.B, 1.5); self.beta = 1.0 / self.T
        n_stages = 36
        for st in range(1, n_stages + 1):
            L_new = L_init * ((L_tgt / L_init) ** (st / n_stages))
            ratio = L_new / L_cur
            p_mol = self.pos.reshape(self.B, self.M, self.n, 3)
            a0 = p_mol[:, :, 0:1, :]
            rel = min_img(p_mol - a0, L_cur)
            cm_rel = rel.mean(axis=2, keepdims=True)
            cm = (a0 + cm_rel) % L_cur
            self.pos = (cm * ratio + (rel - cm_rel)).reshape(self.B, self.N, 3) % L_new
            L_cur = L_new; self.L = L_cur
            self.build_nl()
            f = self.forces()
            self.md_steps_with_f(f, n_steps=16, dt=0.0004, gamma=10.0, track_unwrap=False)
        self.L = L_tgt
        self.build_nl()
        f = self.forces()
        self.md_steps_with_f(f, n_steps=60, dt=0.0006, gamma=8.0, track_unwrap=False)
        if self.chiral:
            self.T = np.full(self.B, 0.8); self.beta = 1.0 / self.T
            for _ in range(4):
                pm = self.pos[self.b_idx[:, None, None], self.mol_atoms]
                d1 = min_img(pm[:, :, 1] - pm[:, :, 0], self.L)
                d2 = min_img(pm[:, :, 2] - pm[:, :, 0], self.L)
                d3 = min_img(pm[:, :, 3] - pm[:, :, 0], self.L)
                inv_b, inv_m = np.nonzero(np.einsum('bmj,bmj->bm', d1, np.cross(d2, d3)) <= 0.0)
                if len(inv_b) == 0:
                    break
                for bi, mi in zip(inv_b, inv_m):
                    a2, a3 = self.mol_atoms[bi, mi, 2], self.mol_atoms[bi, mi, 3]
                    tmp = self.pos[bi, a2].copy(); self.pos[bi, a2] = self.pos[bi, a3]; self.pos[bi, a3] = tmp
                self.vel[inv_b] = 0.0
                self.build_nl()
                f = self.forces()
                self.md_steps_with_f(f, n_steps=30, dt=0.0004, gamma=15.0, track_unwrap=False)
        self.T = T_save; self.beta = 1.0 / self.T
        self.vel = self.rng.normal(0.0, 1.0, (self.B, self.N, 3)) * np.sqrt(self.T)[:, None, None]
        self.unwrap = self.unwrap_molecules_initial()
        self.build_nl()
        _, Eb = self.forces_and_observables(True, False)
        assert np.all(np.isfinite(Eb)) and float(np.max(Eb / self.N)) < 85.0, f"Bad init E/N={Eb/self.N}"
        if self.chiral:
            assert float(self.chirality_fraction().min()) == 1.0, "Chirality broken during init!"

    def unwrap_molecules_initial(self):
        u = self.pos.copy()
        a0 = self.mol_atoms[:, :, 0]
        r0 = self.pos[self.b_idx[:, None], a0]
        for k in range(1, self.n):
            ak = self.mol_atoms[:, :, k]
            rk = self.pos[self.b_idx[:, None], ak]
            u[self.b_idx[:, None], ak] = r0 + min_img(rk - r0, self.L)
        return u

    def build_nl(self):
        self.half_skin2 = (0.48 * self.skin) ** 2
        self.nl_ref = self.pos.copy()
        r_list = self.r_cut_nl + self.skin
        rl2 = r_list * r_list
        dr = min_img(self.pos[:, self.iu, :] - self.pos[:, self.ju, :], self.L)
        r2 = np.einsum('bij,bij->bi', dr, dr)
        b_m, p_m = np.nonzero(r2 < rl2)
        ii = self.iu[p_m].astype(np.int32)
        jj = self.ju[p_m].astype(np.int32)
        self.nl_b = b_m.astype(np.int32)
        self.nl_ii = ii
        self.nl_jj = jj
        self.nl_i_flat = (b_m * self.N + ii).astype(np.int32)
        self.nl_j_flat = (b_m * self.N + jj).astype(np.int32)
        # Strict conflict cutoff guaranteed valid across all MD steps until next NL rebuild
        r_conf = self.r_wca_max + 2.0 * 0.48 * self.skin + 1e-6
        self.nl_in_conf = r2[b_m, p_m] < (r_conf * r_conf)
        adj = np.zeros((self.B, self.N, self.N), dtype=bool)
        adj[b_m, ii, jj] = True
        adj[b_m, jj, ii] = True
        K_max = int(adj.sum(axis=2).max()) + 1
        order = np.argsort(~adj, axis=2)[:, :, :K_max]
        valid = np.take_along_axis(adj, order, axis=2)
        self.nb_idx = np.where(valid, order.astype(np.int32), 0)
        self.nb_valid = valid
        self.dirty_b[:] = True

    def ensure_colors(self):
        """Partition molecules into strictly WCA-conflict-free independent sets from fixed positions.
        Updates only replicas whose neighbor list or bond partition changed."""
        if not np.any(self.dirty_b):
            return
        dirty_list = np.nonzero(self.dirty_b)[0]
        sel = self.dirty_b[self.nl_b] & self.nl_in_conf
        nb_d = self.nl_b[sel]; ii_d = self.nl_ii[sel]; jj_d = self.nl_jj[sel]
        mi = self.atom_mol[nb_d, ii_d]; mj = self.atom_mol[nb_d, jj_d]
        madj = np.zeros((self.B, self.M, self.M), dtype=bool)
        madj[nb_d, mi, mj] = True
        madj[nb_d, mj, mi] = True
        for b in dirty_list:
            adj_b = madj[b]
            col_b = -np.ones(self.M, dtype=np.int32)
            for m in range(self.M):
                used = col_b[adj_b[m]]
                c = 0
                while c in used:
                    c += 1
                col_b[m] = c
            self.color_cols[b] = col_b
            self.dirty_b[b] = False
        max_c = int(self.color_cols.max())
        groups = []
        for c in range(max_c + 1):
            gb, gm = np.nonzero(self.color_cols == c)
            if len(gb) > 0:
                groups.append((gb.astype(np.int32), gm.astype(np.int32)))
        self.color_groups = groups

    def maybe_rebuild_nl(self):
        dr = min_img(self.pos - self.nl_ref, self.L)
        if np.max(np.einsum('bij,bij->bi', dr, dr)) > self.half_skin2:
            self.build_nl()

    def forces_and_observables(self, need_energy=False, need_virial=False):
        p_flat = self.pos.reshape(self.BN, 3)
        s_flat = self.sig.ravel()
        ii = self.nl_i_flat; jj = self.nl_j_flat
        dr = min_img(p_flat[ii] - p_flat[jj], self.L)
        r2 = np.einsum('ij,ij->i', dr, dr)
        sij = 0.5 * (s_flat[ii] + s_flat[jj]); s2 = sij * sij
        mask = r2 < WCA_RC2_FAC * s2
        E_b = np.zeros(self.B) if need_energy else None
        W_b = np.zeros(self.B) if need_virial else None
        mi = ii[mask]; mj = jj[mask]
        dm = dr[mask]; r2m = r2[mask]; s2m = s2[mask]
        inv2 = s2m / r2m; inv6 = inv2 * inv2 * inv2
        fmag_w = 24.0 * (2.0 * inv6 * inv6 - inv6) / r2m
        fm_w = fmag_w[:, None] * dm
        if need_energy:
            E_b += np.bincount(self.nl_b[mask], weights=4.0 * (inv6 * inv6 - inv6 + 0.25), minlength=self.B)
        if need_virial:
            W_b += np.bincount(self.nl_b[mask], weights=fmag_w * r2m, minlength=self.B)
        bi = (self.mol_atoms[:, :, self.bonds[:, 0]] + self.b_off[:, :, None]).ravel()
        bj = (self.mol_atoms[:, :, self.bonds[:, 1]] + self.b_off[:, :, None]).ravel()
        drb = min_img(p_flat[bi] - p_flat[bj], self.L)
        r2b = np.einsum('ij,ij->i', drb, drb)
        R02 = 2.25 * (0.5 * (s_flat[bi] + s_flat[bj])) ** 2
        frac = np.minimum(r2b / R02, 0.999999)
        fmag_b = -(67.5 / R02) / (1.0 - frac)
        fm_b = fmag_b[:, None] * drb
        if need_energy:
            E_b += (-33.75 * np.log(1.0 - frac)).reshape(self.B, -1).sum(axis=1)
        if need_virial:
            W_b += (fmag_b * r2b).reshape(self.B, -1).sum(axis=1)
        all_i = np.concatenate((mi, bi))
        all_j = np.concatenate((mj, bj))
        all_f = np.concatenate((fm_w, fm_b), axis=0)
        fx = np.bincount(all_i, weights=all_f[:,0], minlength=self.BN) - np.bincount(all_j, weights=all_f[:,0], minlength=self.BN)
        fy = np.bincount(all_i, weights=all_f[:,1], minlength=self.BN) - np.bincount(all_j, weights=all_f[:,1], minlength=self.BN)
        fz = np.bincount(all_i, weights=all_f[:,2], minlength=self.BN) - np.bincount(all_j, weights=all_f[:,2], minlength=self.BN)
        if self.k_th > 0.0 and len(self.angles) > 0:
            ai = (self.mol_atoms[:, :, self.angles[:, 0]] + self.b_off[:, :, None]).ravel()
            aj = (self.mol_atoms[:, :, self.angles[:, 1]] + self.b_off[:, :, None]).ravel()
            ak = (self.mol_atoms[:, :, self.angles[:, 2]] + self.b_off[:, :, None]).ravel()
            u = min_img(p_flat[ai] - p_flat[aj], self.L)
            v = min_img(p_flat[ak] - p_flat[aj], self.L)
            ru2 = np.einsum('ij,ij->i', u, u); rv2 = np.einsum('ij,ij->i', v, v)
            ru = np.sqrt(ru2); rv = np.sqrt(rv2)
            c = np.clip(np.einsum('ij,ij->i', u, v) / (ru * rv), -0.9999999, 0.9999999)
            s = np.sqrt(1.0 - c * c); th = np.arccos(c)
            coeff = self.k_th * (th - self.th0) / s
            irv = 1.0 / (ru * rv)
            fi = coeff[:, None] * (v * irv[:, None] - (c / ru2)[:, None] * u)
            fk = coeff[:, None] * (u * irv[:, None] - (c / rv2)[:, None] * v)
            fj = -(fi + fk)
            ang_idx = np.concatenate((ai, ak, aj))
            ang_f = np.concatenate((fi, fk, fj), axis=0)
            fx += np.bincount(ang_idx, weights=ang_f[:,0], minlength=self.BN)
            fy += np.bincount(ang_idx, weights=ang_f[:,1], minlength=self.BN)
            fz += np.bincount(ang_idx, weights=ang_f[:,2], minlength=self.BN)
            if need_energy:
                E_b += (0.5 * self.k_th * (th - self.th0) ** 2).reshape(self.B, -1).sum(axis=1)
        f = np.stack((fx, fy, fz), axis=1).reshape(self.B, self.N, 3)
        if need_energy and need_virial:
            P_b = self.rho * self.T + W_b / (3.0 * self.L ** 3)
            return f, E_b, P_b
        if need_energy:
            return f, E_b
        return f

    def forces(self):
        return self.forces_and_observables(False, False)

    def md_steps_with_f(self, f, n_steps, dt, gamma, track_unwrap=True):
        c1 = math.exp(-gamma * dt)
        c2 = np.sqrt(self.T * (1.0 - c1 * c1))[:, None, None]
        hdt = 0.5 * dt
        for step in range(n_steps):
            self.vel += hdt * f
            dx1 = hdt * self.vel
            self.pos = (self.pos + dx1) % self.L
            self.vel = c1 * self.vel + c2 * self.rng.normal(size=(self.B, self.N, 3))
            dx2 = hdt * self.vel
            self.pos = (self.pos + dx2) % self.L
            if track_unwrap:
                self.unwrap += (dx1 + dx2)
            if (step & 7) == 7:
                self.maybe_rebuild_nl()
            f = self.forces()
            self.vel += hdt * f
        self.maybe_rebuild_nl()
        return f

    def _intra_group(self, pm, sig_g):
        b0, b1 = self.bonds[:, 0], self.bonds[:, 1]
        dr = min_img(pm[:, b0, :] - pm[:, b1, :], self.L)
        r2 = np.einsum('gkj,gkj->gk', dr, dr)
        R02 = 2.25 * (0.5 * (sig_g[:, b0] + sig_g[:, b1])) ** 2
        frac = r2 / R02
        bad = np.any(frac >= 0.999999, axis=1)
        fs = np.where(frac < 0.999999, frac, 0.5)
        e = np.sum(-33.75 * np.log(1.0 - fs), axis=1)
        if self.k_th > 0.0 and len(self.angles) > 0:
            a0, a1, a2 = self.angles[:, 0], self.angles[:, 1], self.angles[:, 2]
            u = min_img(pm[:, a0, :] - pm[:, a1, :], self.L)
            v = min_img(pm[:, a2, :] - pm[:, a1, :], self.L)
            ru = np.sqrt(np.einsum('gkj,gkj->gk', u, u))
            rv = np.sqrt(np.einsum('gkj,gkj->gk', v, v))
            c = np.clip(np.einsum('gkj,gkj->gk', u, v) / (ru * rv), -0.9999999, 0.9999999)
            e += np.sum(0.5 * self.k_th * (np.arccos(c) - self.th0) ** 2, axis=1)
        return np.where(bad, 1e30, e)

    def _atoms_wca_batch(self, atoms_b, pos_override=None):
        b = self.b_idx
        p0 = self.pos[b, atoms_b] if pos_override is None else pos_override
        s0 = self.sig[b, atoms_b]
        nbs = self.nb_idx[b, atoms_b]
        val = self.nb_valid[b, atoms_b]
        pnb = self.pos[b[:, None], nbs]
        snb = self.sig[b[:, None], nbs]
        dr = min_img(p0[:, None, :] - pnb, self.L)
        r2 = np.einsum('bkj,bkj->bk', dr, dr)
        s2 = (0.5 * (s0[:, None] + snb)) ** 2
        m = val & (r2 < WCA_RC2_FAC * s2)
        r2s = np.where(m, np.maximum(r2, 1e-12), 1.0)
        inv2 = np.where(m, s2 / r2s, 0.0)
        inv6 = inv2 * inv2 * inv2
        return np.sum(np.where(m, 4.0 * (inv6 * inv6 - inv6 + 0.25), 0.0), axis=1)

    def mc_local_step_batch(self, disp=0.09):
        b = self.b_idx
        a = self.rng.integers(0, self.N, size=self.B)
        m = self.atom_mol[b, a]; sl = self.atom_slot[b, a]
        ma = self.mol_atoms[b, m]; sig_m = self.sig[b[:, None], ma]
        p_old = self.pos[b, a].copy()
        p_new = (p_old + self.rng.uniform(-disp, disp, size=(self.B, 3))) % self.L
        pm_old = self.pos[b[:, None], ma]
        e_old = self._atoms_wca_batch(a, p_old) + self._intra_group(pm_old, sig_m)
        pm_new = pm_old.copy(); pm_new[b, sl] = p_new
        ok_ch = np.ones(self.B, dtype=bool)
        if self.chiral:
            d1 = min_img(pm_new[:, 1] - pm_new[:, 0], self.L)
            d2 = min_img(pm_new[:, 2] - pm_new[:, 0], self.L)
            d3 = min_img(pm_new[:, 3] - pm_new[:, 0], self.L)
            ok_ch = np.einsum('ij,ij->i', d1, np.cross(d2, d3)) > 0.0
        ei_new = self._intra_group(pm_new, sig_m)
        e_new = self._atoms_wca_batch(a, p_new) + ei_new
        dE = e_new - e_old
        acc = ok_ch & (ei_new < 1e20) & ((dE <= 0.0) | (self.rng.random(self.B) < np.exp(-self.beta * np.clip(dE, 0.0, 500.0))))
        ba = b[acc]
        if len(ba) > 0:
            self.pos[ba, a[acc]] = p_new[acc]
        return acc

    def mc_slot_swap_group(self, b_g, m_g, s1_g, s2_g, return_dE=False):
        G = len(b_g); g_idx = np.arange(G)
        ma_old = self.mol_atoms[b_g, m_g]
        a1 = ma_old[g_idx, s1_g]; a2 = ma_old[g_idx, s2_g]
        s1 = self.sig[b_g, a1]; s2 = self.sig[b_g, a2]
        sig_m = self.sig[b_g[:, None], ma_old]
        a12 = np.stack((a1, a2), axis=1)
        other12 = np.stack((a2, a1), axis=1)[:, :, None]
        nbs = self.nb_idx[b_g[:, None], a12]
        val = self.nb_valid[b_g[:, None], a12] & (nbs != other12)
        p0 = self.pos[b_g[:, None], a12]
        pnb = self.pos[b_g[:, None, None], nbs]
        snb = self.sig[b_g[:, None, None], nbs]
        dr = min_img(p0[:, :, None, :] - pnb, self.L)
        r2 = np.einsum('gakj,gakj->gak', dr, dr)
        s_old = np.stack((s1, s2), axis=1)[:, :, None]
        s_new = np.stack((s2, s1), axis=1)[:, :, None]
        s2_o = (0.5 * (s_old + snb)) ** 2
        mo = val & (r2 < WCA_RC2_FAC * s2_o)
        i2o = np.where(mo, s2_o / np.where(mo, r2, 1.0), 0.0); i6o = i2o * i2o * i2o
        ew_o = np.sum(np.where(mo, 4.0 * (i6o * i6o - i6o + 0.25), 0.0), axis=(1, 2))
        s2_n = (0.5 * (s_new + snb)) ** 2
        mn = val & (r2 < WCA_RC2_FAC * s2_n)
        i2n = np.where(mn, s2_n / np.where(mn, r2, 1.0), 0.0); i6n = i2n * i2n * i2n
        ew_n = np.sum(np.where(mn, 4.0 * (i6n * i6n - i6n + 0.25), 0.0), axis=(1, 2))
        pm_old = self.pos[b_g[:, None], ma_old]
        pm_new = pm_old.copy()
        pm_new[g_idx, s1_g] = pm_old[g_idx, s2_g]
        pm_new[g_idx, s2_g] = pm_old[g_idx, s1_g]
        ei_o = self._intra_group(pm_old, sig_m)
        ei_n = self._intra_group(pm_new, sig_m)
        dE = (ew_n + ei_n) - (ew_o + ei_o)
        acc = (ei_n < 1e20) & ((dE <= 0.0) | (self.rng.random(G) < np.exp(-self.beta[b_g] * np.clip(dE, 0.0, 500.0))))
        if np.any(acc):
            ba = b_g[acc]; a1a = a1[acc]; a2a = a2[acc]
            ma_new = ma_old[acc].copy()
            ma_new[np.arange(len(ba)), s1_g[acc]] = a2a
            ma_new[np.arange(len(ba)), s2_g[acc]] = a1a
            self.mol_atoms[ba, m_g[acc]] = ma_new
            self.sig[ba, a1a] = s2[acc]; self.sig[ba, a2a] = s1[acc]
            self.atom_slot[ba, a1a] = s2_g[acc]; self.atom_slot[ba, a2a] = s1_g[acc]
        return (acc, dE) if return_dE else acc

    def mc_perm4_group(self, b_g, m_g, perm_g, return_dE=False):
        G = len(b_g); g_idx = np.arange(G)
        ma_old = self.mol_atoms[b_g, m_g]
        sig_old = self.sig[b_g[:, None], ma_old]
        nbs = self.nb_idx[b_g[:, None], ma_old]
        val = self.nb_valid[b_g[:, None], ma_old]
        ext = val & (self.atom_mol[b_g[:, None, None], nbs] != m_g[:, None, None])
        p0 = self.pos[b_g[:, None], ma_old]
        pnb = self.pos[b_g[:, None, None], nbs]
        snb = self.sig[b_g[:, None, None], nbs]
        dr = min_img(p0[:, :, None, :] - pnb, self.L)
        r2 = np.einsum('gakj,gakj->gak', dr, dr)
        s2_o = (0.5 * (sig_old[:, :, None] + snb)) ** 2
        mo = ext & (r2 < WCA_RC2_FAC * s2_o)
        i2o = np.where(mo, s2_o / np.where(mo, r2, 1.0), 0.0); i6o = i2o * i2o * i2o
        ew_o = np.sum(np.where(mo, 4.0 * (i6o * i6o - i6o + 0.25), 0.0), axis=(1, 2))
        sig_at_old = np.empty_like(sig_old)
        sig_at_old[g_idx[:, None], perm_g] = sig_old
        s2_n = (0.5 * (sig_at_old[:, :, None] + snb)) ** 2
        mn = ext & (r2 < WCA_RC2_FAC * s2_n)
        i2n = np.where(mn, s2_n / np.where(mn, r2, 1.0), 0.0); i6n = i2n * i2n * i2n
        ew_n = np.sum(np.where(mn, 4.0 * (i6n * i6n - i6n + 0.25), 0.0), axis=(1, 2))
        dr6 = min_img(p0[:, INTRA4_I] - p0[:, INTRA4_J], self.L)
        r2_6 = np.einsum('gpj,gpj->gp', dr6, dr6)
        s6_o = (0.5 * (sig_old[:, INTRA4_I] + sig_old[:, INTRA4_J])) ** 2
        m6o = r2_6 < WCA_RC2_FAC * s6_o
        i2 = np.where(m6o, s6_o / np.where(m6o, r2_6, 1.0), 0.0); ii6 = i2 * i2 * i2
        eiw_o = np.sum(np.where(m6o, 4.0 * (ii6 * ii6 - ii6 + 0.25), 0.0), axis=1)
        s6_n = (0.5 * (sig_at_old[:, INTRA4_I] + sig_at_old[:, INTRA4_J])) ** 2
        m6n = r2_6 < WCA_RC2_FAC * s6_n
        i2 = np.where(m6n, s6_n / np.where(m6n, r2_6, 1.0), 0.0); ii6 = i2 * i2 * i2
        eiw_n = np.sum(np.where(m6n, 4.0 * (ii6 * ii6 - ii6 + 0.25), 0.0), axis=1)
        ei_o = self._intra_group(p0, sig_old)
        ei_n = self._intra_group(p0[g_idx[:, None], perm_g], sig_old)
        dE = (ew_n + eiw_n + ei_n) - (ew_o + eiw_o + ei_o)
        acc = (ei_n < 1e20) & ((dE <= 0.0) | (self.rng.random(G) < np.exp(-self.beta[b_g] * np.clip(dE, 0.0, 500.0))))
        if np.any(acc):
            ba = b_g[acc]; ma_new = ma_old[g_idx[acc][:, None], perm_g[acc]]
            self.mol_atoms[ba, m_g[acc]] = ma_new
            sig_a = sig_old[acc]
            for k in range(4):
                self.sig[ba, ma_new[:, k]] = sig_a[:, k]
                self.atom_slot[ba, ma_new[:, k]] = k
        return (acc, dE) if return_dE else acc

    def mc_double_bridging_step(self, Rc=None, active_mask=None, return_dE=False):
        if Rc is None:
            Rc = self.rc_db
        b = self.b_idx
        m1 = self.rng.integers(0, self.M, size=self.B)
        s = self.rng.integers(0, self.n - 1, size=self.B)
        a1 = self.mol_atoms[b, m1, s]; b1 = self.mol_atoms[b, m1, s + 1]
        dr_old = min_img(self.pos[b, a1] - self.pos[b, b1], self.L)
        ok = np.einsum('ij,ij->i', dr_old, dr_old) < Rc * Rc
        if active_mask is not None:
            ok &= active_mask
        nbs = self.nb_idx[b, a1]; val = self.nb_valid[b, a1]
        slots_nb = self.atom_slot[b[:, None], nbs]
        dr_nb = min_img(self.pos[b, a1][:, None, :] - self.pos[b[:, None], nbs], self.L)
        r2_nb = np.einsum('bkj,bkj->bk', dr_nb, dr_nb)
        cand = val & (slots_nb == (s[:, None] + 1)) & (nbs != b1[:, None]) & (r2_nb < Rc * Rc)
        ok &= (cand.sum(axis=1) > 0)
        dE_full = np.zeros(self.B)
        if not np.any(ok):
            res = np.zeros(self.B, dtype=bool)
            return (res, dE_full) if return_dE else res
        pick_k = np.argmax(np.where(cand, self.rng.random(cand.shape), -1.0), axis=1)
        b2 = nbs[b, pick_k]; m2 = self.atom_mol[b, b2]
        ok &= (m2 != m1)
        if not np.any(ok):
            res = np.zeros(self.B, dtype=bool)
            return (res, dE_full) if return_dE else res
        bo = b[ok]; m1o = m1[ok]; m2o = m2[ok]; so = s[ok]
        ma1_old = self.mol_atoms[bo, m1o]; ma2_old = self.mol_atoms[bo, m2o]
        stpl = np.broadcast_to(self.sig_tpl, (len(bo), self.n))
        pm1_o = self.pos[bo[:, None], ma1_old]; pm2_o = self.pos[bo[:, None], ma2_old]
        e_old = self._intra_group(pm1_o, stpl) + self._intra_group(pm2_o, stpl)
        sw = np.arange(self.n)[None, :] > so[:, None]
        ma1_new = np.where(sw, ma2_old, ma1_old)
        ma2_new = np.where(sw, ma1_old, ma2_old)
        pm1_n = self.pos[bo[:, None], ma1_new]; pm2_n = self.pos[bo[:, None], ma2_new]
        e_new = self._intra_group(pm1_n, stpl) + self._intra_group(pm2_n, stpl)
        dE = e_new - e_old
        acc_o = (e_new < 1e20) & ((dE <= 0.0) | (self.rng.random(len(bo)) < np.exp(-self.beta[bo] * np.clip(dE, 0.0, 500.0))))
        acc = np.zeros(self.B, dtype=bool)
        if np.any(acc_o):
            ba = bo[acc_o]
            acc[ba] = True
            dE_full[ba] = dE[acc_o]
            self.mol_atoms[ba, m1o[acc_o]] = ma1_new[acc_o]
            self.mol_atoms[ba, m2o[acc_o]] = ma2_new[acc_o]
            for k in range(self.n):
                self.atom_mol[ba, ma1_new[acc_o, k]] = m1o[acc_o]
                self.atom_mol[ba, ma2_new[acc_o, k]] = m2o[acc_o]
            self.dirty_b[ba] = True
        return (acc, dE_full) if return_dE else acc

    def run_nonlocal_sweep(self, algo_arr, n_sweeps=2, n_db_trials=None):
        acc_cnt = np.zeros(self.B, dtype=np.int64)
        att_cnt = np.zeros(self.B, dtype=np.int64)
        has_any = algo_arr > 0
        if not np.any(has_any):
            return acc_cnt, att_cnt
        if n_db_trials is None:
            n_db_trials = max(1, self.M // 3)

        self.ensure_colors()
        for _ in range(n_sweeps):
            order = self.rng.permutation(len(self.color_groups))
            for ci in order:
                gb_all, gm_all = self.color_groups[ci]
                a_all = algo_arr[gb_all]
                act = a_all > 0
                if not np.any(act):
                    continue
                gb = gb_all[act]; gm = gm_all[act]; ag = a_all[act]
                G = len(gb)
                if self.model_name == 'otp_open':
                    # algo 1=AutAC (#7575), 2=PivS3 (Thm 1 adj), 3=Piv+DB (Thm 1+2A), 4=LiftS3 (Thm 1+3)
                    r = self.rng.integers(0, 2, size=G)
                    s1 = r; s2 = r + 1
                    is_aut = (ag == 1)
                    s1 = np.where(is_aut, 0, s1); s2 = np.where(is_aut, 2, s2)
                    is_lift = (ag == 4)
                    if np.any(is_lift):
                        res = is_lift & (self.rng.random(G) < 0.05)
                        if np.any(res):
                            self.lift_dir[gb[res], gm[res]] = self.rng.choice([-1, 1], size=int(res.sum()))
                        ph = self.lift_phase[gb, gm]; dr = self.lift_dir[gb, gm]
                        use_01 = ((ph == 0) & (dr == 1)) | ((ph == 1) & (dr == -1))
                        s1 = np.where(is_lift, np.where(use_01, 0, 1), s1)
                        s2 = np.where(is_lift, np.where(use_01, 1, 2), s2)
                    acc = self.mc_slot_swap_group(gb, gm, s1, s2)
                    acc_cnt += np.bincount(gb, weights=acc, minlength=self.B).astype(np.int64)
                    att_cnt += np.bincount(gb, minlength=self.B).astype(np.int64)
                    if np.any(is_lift):
                        bl = gb[is_lift]; ml = gm[is_lift]; al = acc[is_lift]
                        self.lift_phase[bl[al], ml[al]] = 1 - self.lift_phase[bl[al], ml[al]]
                        self.lift_dir[bl[~al], ml[~al]] = -self.lift_dir[bl[~al], ml[~al]]
                elif self.model_name == 'hetero_4mer':
                    # algo 1=Rev4 (#7575), 2=KinkPiv (Thm 1), 3=Kink+DB (Thm 1+2A)
                    is_rev = (ag == 1)
                    is_kink = ~is_rev
                    if np.any(is_rev):
                        g_r = np.where(is_rev)[0]
                        acc_r = self.mc_perm4_group(gb[g_r], gm[g_r], np.broadcast_to(REV4, (len(g_r), 4)))
                        acc_cnt += np.bincount(gb[g_r], weights=acc_r, minlength=self.B).astype(np.int64)
                        att_cnt += np.bincount(gb[g_r], minlength=self.B).astype(np.int64)
                    if np.any(is_kink):
                        g_k = np.where(is_kink)[0]
                        r = self.rng.integers(0, 3, size=len(g_k))
                        acc_k = self.mc_slot_swap_group(gb[g_k], gm[g_k], r, r + 1)
                        acc_cnt += np.bincount(gb[g_k], weights=acc_k, minlength=self.B).astype(np.int64)
                        att_cnt += np.bincount(gb[g_k], minlength=self.B).astype(np.int64)
                elif self.model_name == 'chiral_k4':
                    # algo 1=A4 (proper chiral SO(3)), 9=S4_imp (improper racemizing negative control)
                    is_s4 = (ag == 9)
                    p_a4 = A4_PERMS[self.rng.integers(0, len(A4_PERMS), size=G)]
                    p_s4 = S4_ALL[self.rng.integers(0, len(S4_ALL), size=G)]
                    perm_g = np.where(is_s4[:, None], p_s4, p_a4)
                    acc = self.mc_perm4_group(gb, gm, perm_g)
                    acc_cnt += np.bincount(gb, weights=acc, minlength=self.B).astype(np.int64)
                    att_cnt += np.bincount(gb, minlength=self.B).astype(np.int64)
                elif self.model_name == 'ring_c4':
                    # algo 1=D4 (uniform 7-elem), 4=LiftD4 (Thm 3 Coxeter lifted 8-cycle on {D4_T0, D4_T1})
                    is_lift = (ag == 4)
                    p_d4 = D4_PERMS[self.rng.integers(0, len(D4_PERMS), size=G)]
                    if np.any(is_lift):
                        res = is_lift & (self.rng.random(G) < 0.05)
                        if np.any(res):
                            self.lift_dir[gb[res], gm[res]] = self.rng.choice([-1, 1], size=int(res.sum()))
                        ph = self.lift_phase[gb, gm]; dr = self.lift_dir[gb, gm]
                        use_t0 = ((ph == 0) & (dr == 1)) | ((ph == 1) & (dr == -1))
                        p_lift = np.where(use_t0[:, None], D4_T0[None, :], D4_T1[None, :])
                        perm_g = np.where(is_lift[:, None], p_lift, p_d4)
                    else:
                        perm_g = p_d4
                    acc = self.mc_perm4_group(gb, gm, perm_g)
                    acc_cnt += np.bincount(gb, weights=acc, minlength=self.B).astype(np.int64)
                    att_cnt += np.bincount(gb, minlength=self.B).astype(np.int64)
                    if np.any(is_lift):
                        bl = gb[is_lift]; ml = gm[is_lift]; al = acc[is_lift]
                        self.lift_phase[bl[al], ml[al]] = 1 - self.lift_phase[bl[al], ml[al]]
                        self.lift_dir[bl[~al], ml[~al]] = -self.lift_dir[bl[~al], ml[~al]]

        if self.uses_db:
            do_db = (algo_arr == 3)
            if np.any(do_db):
                for _ in range(n_db_trials):
                    acc = self.mc_double_bridging_step(Rc=self.rc_db, active_mask=do_db)
                    acc_cnt += acc; att_cnt += do_db
        return acc_cnt, att_cnt

    def chirality_fraction(self):
        if not self.chiral:
            return np.ones(self.B)
        pm = self.pos[self.b_idx[:, None, None], self.mol_atoms]
        d1 = min_img(pm[:, :, 1] - pm[:, :, 0], self.L)
        d2 = min_img(pm[:, :, 2] - pm[:, :, 0], self.L)
        d3 = min_img(pm[:, :, 3] - pm[:, :, 0], self.L)
        vol = np.einsum('bmj,bmj->bm', d1, np.cross(d2, d3))
        return np.mean(vol > 0.0, axis=1)

    def bond_and_angle_means(self):
        pm = self.pos[self.b_idx[:, None, None], self.mol_atoms]
        dr = min_img(pm[:, :, self.bonds[:, 0]] - pm[:, :, self.bonds[:, 1]], self.L)
        rb = np.mean(np.linalg.norm(dr, axis=3), axis=(1, 2))
        if self.k_th > 0.0 and len(self.angles) > 0:
            u = min_img(pm[:, :, self.angles[:, 0]] - pm[:, :, self.angles[:, 1]], self.L)
            v = min_img(pm[:, :, self.angles[:, 2]] - pm[:, :, self.angles[:, 1]], self.L)
            c = np.clip(np.einsum('bmaj,bmaj->bma', u, v) / (np.linalg.norm(u, axis=3) * np.linalg.norm(v, axis=3)), -1.0, 1.0)
            th = np.degrees(np.mean(np.arccos(c), axis=(1, 2)))
        else:
            th = np.zeros(self.B)
        return rb, th

    def gr_hist(self, nbins=30, rmax=None):
        if rmax is None:
            rmax = min(2.4, 0.48 * self.L)
        dr = min_img(self.pos[:, self.iu, :] - self.pos[:, self.ju, :], self.L)
        r = np.linalg.norm(dr, axis=2)
        edges = np.linspace(0.5, rmax, nbins + 1)
        vol_shell = (4.0 / 3.0) * math.pi * (edges[1:]**3 - edges[:-1]**3)
        out = np.zeros((self.B, nbins))
        for b in range(self.B):
            h, _ = np.histogram(r[b], bins=edges)
            out[b] = (2.0 * h) / (self.N * self.rho * vol_shell)
        return out

    def compute_Q6(self, r_cut=1.35):
        out = np.zeros(self.B)
        for b in range(self.B):
            p = self.pos[b]
            diff = min_img(p[:, None, :] - p[None, :, :], self.L)
            dist = np.linalg.norm(diff, axis=2)
            ii, jj = np.nonzero((dist > 1e-6) & (dist < r_cut))
            if len(ii) == 0: continue
            v = diff[ii, jj] / dist[ii, jj, None]
            th = np.arccos(np.clip(v[:, 2], -1.0, 1.0))
            ph = np.arctan2(v[:, 1], v[:, 0])
            q6m = np.array([np.mean(sph_harm_y(6, m, th, ph)) for m in range(-6, 7)])
            out[b] = math.sqrt(4.0 * math.pi / 13.0 * float(np.sum(np.abs(q6m)**2)))
        return out


# =============================================================================
# SUITE 1: Exact Machine-Precision Verification of Theorems 1, 2A, 2B, 3 & 3D Engine
# =============================================================================
def _group_order(gens, n):
    S = {tuple(range(n))}
    while True:
        nxt = set(S)
        for a in S:
            for g in gens:
                nxt.add(tuple(a[i] for i in g))
        if len(nxt) == len(S):
            return len(S)
        S = nxt

def _check_lifted_cycle(E_cyc, beta, p_r=0.05):
    L = len(E_cyc)
    pi_c = np.exp(-beta * (E_cyc - E_cyc.min())); pi_c /= pi_c.sum()
    f_c = np.cos(2.0 * np.pi * np.arange(L) / L)
    f_c -= np.dot(pi_c, f_c); var_f = float(np.dot(pi_c, f_c ** 2))
    P_rev = np.zeros((L, L))
    for i in range(L):
        for d in (-1, 1):
            j = (i + d) % L; a = min(1.0, math.exp(-beta * (E_cyc[j] - E_cyc[i])))
            P_rev[i, j] += 0.5 * a; P_rev[i, i] += 0.5 * (1.0 - a)
    Z_rev = np.linalg.inv(np.eye(L) - P_rev + np.outer(np.ones(L), pi_c))
    tau_rev = -0.5 + float((pi_c * f_c) @ (Z_rev @ f_c)) / var_f
    P_lift = np.zeros((2 * L, 2 * L))
    for k in range(L):
        for ei, ev in enumerate((-1, +1)):
            row = 2 * k + ei
            for ej, eu in enumerate((-1, +1)):
                w = ((1.0 - p_r) if ej == ei else 0.0) + 0.5 * p_r
                kn = (k + eu) % L; a = min(1.0, math.exp(-beta * (E_cyc[kn] - E_cyc[k])))
                P_lift[row, 2 * kn + ej] += w * a
                P_lift[row, 2 * k + (1 - ej)] += w * (1.0 - a)
    pi_l = np.repeat(0.5 * pi_c, 2); f_l = np.repeat(f_c, 2)
    gb = float(np.max(np.abs(pi_l @ P_lift - pi_l)))
    dbv = float(np.max(np.abs(pi_l[:, None] * P_lift - (pi_l[:, None] * P_lift).T)))
    Z_l = np.linalg.inv(np.eye(2 * L) - P_lift + np.outer(np.ones(2 * L), pi_l))
    tau_lift = -0.5 + float((pi_l * f_l) @ (Z_l @ f_l)) / var_f
    return gb, dbv, tau_rev, tau_lift

def run_suite1_theorems():
    print("=" * 78)
    print("SUITE 1: EXACT TRANSITION-MATRIX, JACOBIAN & 3D ENGINE dE VERIFICATION")
    print("=" * 78)
    rng = np.random.default_rng(2026)
    beta = 1.2
    out = {}

    # Algebraic closure checks of minimal low-barrier generating sets
    ord_s3 = _group_order([[1,0,2], [0,2,1]], 3)
    ord_d4 = _group_order([D4_T0, D4_T1], 4)
    ord_a4 = _group_order(A4_PERMS, 4)
    assert ord_s3 == 6 and ord_d4 == 8 and ord_a4 == 12
    print(f"  [Groups] |<tau0,tau1>_S3|={ord_s3}, |<tau0,tau1>_D4|={ord_d4}, |A4|={ord_a4} (all exact)")

    # Theorem 1: 24-state A-B-C-D End-Pivot & Interior Kink-Swap
    pts = rng.uniform(0.0, 2.0, size=(4, 3))
    sigs = np.array([0.85, 0.95, 1.05, 1.15])
    l0 = np.array([0.90, 1.02, 0.88]); kb = np.array([80.0, 110.0, 95.0])
    k_th = 12.0; th0 = math.radians(95.0); k_dih = 2.5

    def e_4mer(perm):
        r = pts[list(perm)]; E = 0.0
        for k in range(3): E += 0.5 * kb[k] * (np.linalg.norm(r[k+1] - r[k]) - l0[k]) ** 2
        for k in range(2):
            u = r[k] - r[k+1]; v = r[k+2] - r[k+1]
            c = np.clip(np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v)), -1.0, 1.0)
            E += 0.5 * k_th * (math.acos(c) - th0) ** 2
        b1, b2, b3 = r[1]-r[0], r[2]-r[1], r[3]-r[2]
        n1, n2 = np.cross(b1, b2), np.cross(b2, b3)
        phi = math.atan2(float(np.dot(np.cross(n1, n2), b2 / np.linalg.norm(b2))), float(np.dot(n1, n2)))
        E += k_dih * (1.0 - math.cos(phi - 0.4))
        for k in range(4): E += sigs[k] * (0.7 * r[k,0] - 0.5 * r[k,1]**2 + 0.3 * r[k,2])
        return E

    perms = list(itertools.permutations(range(4)))
    p2i = {p: i for i, p in enumerate(perms)}
    E1 = np.array([e_4mer(p) for p in perms]); E1 -= E1.min()
    pi1 = np.exp(-beta * E1); pi1 /= pi1.sum()
    P1 = np.zeros((24, 24))
    for i, p in enumerate(perms):
        for s in range(3):
            q = list(p); q[s], q[s+1] = q[s+1], q[s]; j = p2i[tuple(q)]
            acc = min(1.0, math.exp(-beta * (E1[j] - E1[i])))
            P1[i, j] += acc / 3.0; P1[i, i] += (1.0 - acc) / 3.0
    db1 = float(np.max(np.abs(pi1[:, None] * P1 - (pi1[:, None] * P1).T)))
    st1 = float(np.max(np.abs(pi1 @ P1 - pi1)))
    x0 = pts.reshape(-1)
    def phi_kink(x):
        r = x.reshape(4, 3).copy(); r[[1, 2]] = r[[2, 1]]; return r.reshape(-1)
    eps = 1e-7; J = np.zeros((12, 12))
    for d in range(12):
        xp = x0.copy(); xp[d] += eps; xm = x0.copy(); xm[d] -= eps
        J[:, d] = (phi_kink(xp) - phi_kink(xm)) / (2.0 * eps)
    jac1 = float(abs(abs(np.linalg.det(J)) - 1.0))
    inv1 = float(np.max(np.abs(phi_kink(phi_kink(x0)) - x0)))
    assert db1 < 1e-15 and st1 < 1e-15 and jac1 < 1e-7 and inv1 == 0.0
    out['thm1'] = dict(db=db1, stat=st1, jac_err=jac1, inv_err=inv1)
    print(f"  [Thm 1]  24-state A-B-C-D End-Pivot/Kink-Swap: DB={db1:.2e}, stat={st1:.2e}, |det J|-1={jac1:.2e}, inv={inv1:.1e}")

    # Theorem 2A: 36-state Distance-Shell Symmetric Double-Bridging (+ negative control)
    pos9 = rng.uniform(0.0, 2.2, size=(9, 3))
    states2 = [(bp, cp) for bp in itertools.permutations([3,4,5]) for cp in itertools.permutations([6,7,8])]
    s2i = {st: i for i, st in enumerate(states2)}
    def d9(a, b): return float(np.linalg.norm(pos9[a] - pos9[b]))
    def e_3mol(st):
        bp, cp = st; E = 0.0
        for m in range(3):
            a, b, c = m, bp[m], cp[m]
            E += 1.5 * (d9(a, b) - 1.0)**2 + 2.0 * (d9(b, c) - 0.9)**2
            u = pos9[a] - pos9[b]; v = pos9[c] - pos9[b]
            E += 3.0 * (math.acos(np.clip(np.dot(u, v)/(np.linalg.norm(u)*np.linalg.norm(v)), -1.0, 1.0)) - 1.3)**2
        return E
    E2 = np.array([e_3mol(st) for st in states2]); E2 -= E2.min()
    pi2 = np.exp(-beta * E2); pi2 /= pi2.sum()
    Rc = 1.45

    def build_db(check_old):
        T = np.zeros((36, 36)); P = np.zeros((36, 36))
        for idx, (bp, cp) in enumerate(states2):
            for m1 in range(3):
                for s in range(2):
                    w = 1.0 / 6.0
                    if s == 0:
                        a1, b1 = m1, bp[m1]
                        if check_old and d9(a1, b1) >= Rc: P[idx, idx] += w; continue
                        cands = [m2 for m2 in range(3) if m2 != m1 and d9(a1, bp[m2]) < Rc]
                        if not cands: P[idx, idx] += w; continue
                        for m2 in cands:
                            nbp, ncp = list(bp), list(cp)
                            nbp[m1], nbp[m2] = nbp[m2], nbp[m1]; ncp[m1], ncp[m2] = ncp[m2], ncp[m1]
                            j = s2i[(tuple(nbp), tuple(ncp))]
                            pp = w / len(cands); T[idx, j] += pp
                            acc = min(1.0, math.exp(-beta * (E2[j] - E2[idx])))
                            P[idx, j] += pp * acc; P[idx, idx] += pp * (1.0 - acc)
                    else:
                        a1, b1 = bp[m1], cp[m1]
                        if check_old and d9(a1, b1) >= Rc: P[idx, idx] += w; continue
                        cands = [m2 for m2 in range(3) if m2 != m1 and d9(a1, cp[m2]) < Rc]
                        if not cands: P[idx, idx] += w; continue
                        for m2 in cands:
                            ncp = list(cp); ncp[m1], ncp[m2] = ncp[m2], ncp[m1]
                            j = s2i[(bp, tuple(ncp))]
                            pp = w / len(cands); T[idx, j] += pp
                            acc = min(1.0, math.exp(-beta * (E2[j] - E2[idx])))
                            P[idx, j] += pp * acc; P[idx, idx] += pp * (1.0 - acc)
        return T, P

    T_ok, P_ok = build_db(True); T_bad, P_bad = build_db(False)
    tsym2a = float(np.max(np.abs(T_ok - T_ok.T)))
    db2a = float(np.max(np.abs(pi2[:, None] * P_ok - (pi2[:, None] * P_ok).T)))
    st2a = float(np.max(np.abs(pi2 @ P_ok - pi2)))
    tsym_bad = float(np.max(np.abs(T_bad - T_bad.T)))
    db_bad = float(np.max(np.abs(pi2[:, None] * P_bad - (pi2[:, None] * P_bad).T)))
    assert tsym2a < 1e-15 and db2a < 1e-15 and st2a < 1e-15 and db_bad > 1e-3
    out['thm2a'] = dict(tsym=tsym2a, db=db2a, stat=st2a, bad_tsym=tsym_bad, bad_db=db_bad)
    print(f"  [Thm 2A] 36-state Double-Bridging (with shell check):    |T-T^T|={tsym2a:.2e}, DB={db2a:.2e}, stat={st2a:.2e}")
    print(f"           Negative control (omitting old-bond check):     |T-T^T|={tsym_bad:.2e}, DB_viol={db_bad:.2e}")

    # Theorem 2B: 720-state Cross-Species End-Swap-Rebridging
    p_pos = rng.uniform(0.0, 2.0, size=(3, 3))
    q_pos = rng.uniform(0.0, 2.0, size=(3, 3))
    e_pos = rng.uniform(0.0, 2.0, size=(6, 3))
    states_cs = list(itertools.permutations(range(6)))
    cs2i = {st: i for i, st in enumerate(states_cs)}
    E_cs = np.zeros(720)
    for idx, st in enumerate(states_cs):
        E = 0.0
        for m in range(3):
            h, t = st[m], st[3+m]
            E += 2.0 * (np.linalg.norm(e_pos[h] - p_pos[m]) - 0.9)**2
            E += 2.0 * (np.linalg.norm(e_pos[t] - q_pos[m]) - 1.0)**2
            E += 0.85 * e_pos[h, 0] + 1.15 * e_pos[t, 0]
        E_cs[idx] = E
    E_cs -= E_cs.min(); pi_cs = np.exp(-beta * E_cs); pi_cs /= pi_cs.sum()
    T_cs = np.zeros((720, 720)); P_cs = np.zeros((720, 720))
    for idx, st in enumerate(states_cs):
        for m1 in range(3):
            w = 1.0 / 6.0
            h1 = st[m1]
            if np.linalg.norm(e_pos[h1] - p_pos[m1]) < Rc:
                cands = [m2 for m2 in range(3) if m2 != m1 and np.linalg.norm(e_pos[st[3+m2]] - p_pos[m1]) < Rc]
                if cands:
                    for m2 in cands:
                        nst = list(st); nst[m1], nst[3+m2] = nst[3+m2], nst[m1]
                        j = cs2i[tuple(nst)]; pp = w / len(cands); T_cs[idx, j] += pp
                        acc = min(1.0, math.exp(-beta * (E_cs[j] - E_cs[idx])))
                        P_cs[idx, j] += pp * acc; P_cs[idx, idx] += pp * (1.0 - acc)
                else: P_cs[idx, idx] += w
            else: P_cs[idx, idx] += w
            t1 = st[3+m1]
            if np.linalg.norm(e_pos[t1] - q_pos[m1]) < Rc:
                cands = [m2 for m2 in range(3) if m2 != m1 and np.linalg.norm(e_pos[st[m2]] - q_pos[m1]) < Rc]
                if cands:
                    for m2 in cands:
                        nst = list(st); nst[3+m1], nst[m2] = nst[m2], nst[3+m1]
                        j = cs2i[tuple(nst)]; pp = w / len(cands); T_cs[idx, j] += pp
                        acc = min(1.0, math.exp(-beta * (E_cs[j] - E_cs[idx])))
                        P_cs[idx, j] += pp * acc; P_cs[idx, idx] += pp * (1.0 - acc)
                else: P_cs[idx, idx] += w
            else: P_cs[idx, idx] += w
    tsym2b = float(np.max(np.abs(T_cs - T_cs.T)))
    db2b = float(np.max(np.abs(pi_cs[:, None] * P_cs - (pi_cs[:, None] * P_cs).T)))
    st2b = float(np.max(np.abs(pi_cs @ P_cs - pi_cs)))
    assert tsym2b < 1e-15 and db2b < 1e-15 and st2b < 1e-15
    out['thm2b'] = dict(tsym=tsym2b, db=db2b, stat=st2b)
    print(f"  [Thm 2B] 720-state Cross-Species End-Swap-Rebridging:    |T-T^T|={tsym2b:.2e}, DB={db2b:.2e}, stat={st2b:.2e}")

    # Theorem 3: Irreversible Lifted Dihedral-Cayley-Cycle Flips (S3 6-cycle & D4 8-cycle)
    gb_s3, dbv_s3, tr_s3, tl_s3 = _check_lifted_cycle(np.array([0.0, 0.8, 0.3, 1.4, 0.5, 1.1]), beta, 0.05)
    gb_d4, dbv_d4, tr_d4, tl_d4 = _check_lifted_cycle(np.array([0.0, 0.7, 0.2, 1.2, 0.4, 1.0, 0.3, 0.9]), beta, 0.05)
    assert gb_s3 < 1e-15 and dbv_s3 > 0.01 and tl_s3 < tr_s3
    assert gb_d4 < 1e-15 and dbv_d4 > 0.01 and tl_d4 < tr_d4
    out['thm3_s3'] = dict(gb=gb_s3, db_viol=dbv_s3, tau_rev=tr_s3, tau_lift=tl_s3, speedup=tr_s3/tl_s3)
    out['thm3_d4'] = dict(gb=gb_d4, db_viol=dbv_d4, tau_rev=tr_d4, tau_lift=tl_d4, speedup=tr_d4/tl_d4)
    print(f"  [Thm 3]  12-state Lifted S3 6-Cycle (p_r=0.05):          GB={gb_s3:.2e}, DB_viol={dbv_s3:.3f}, tau_int: {tr_s3:.3f} -> {tl_s3:.3f} ({tr_s3/tl_s3:.2f}x faster)")
    print(f"  [Thm 3]  16-state Lifted D4 8-Cycle (p_r=0.05):          GB={gb_d4:.2e}, DB_viol={dbv_d4:.3f}, tau_int: {tr_d4:.3f} -> {tl_d4:.3f} ({tr_d4/tl_d4:.2f}x faster)")

    # 3D Engine Exactness: simultaneous colored-group sum(dE) AND 3D double-bridging dE vs full Hamiltonian
    max_col_err = 0.0
    max_db_err = 0.0
    for mname in ('otp_open', 'hetero_4mer', 'chiral_k4', 'ring_c4'):
        sim = BatchedMolecularSim(mname, M=20, B=4, T_arr=np.full(4, 3.0), rho=1.2, seed=101 + len(mname))
        sim.ensure_colors()
        for gb, gm in sim.color_groups[:3]:
            _, E0 = sim.forces_and_observables(True, False)
            if mname in ('otp_open', 'hetero_4mer'):
                s1 = sim.rng.integers(0, sim.n - 1, size=len(gb))
                acc, dE = sim.mc_slot_swap_group(gb, gm, s1, s1 + 1, return_dE=True)
            else:
                tbl = A4_PERMS if mname == 'chiral_k4' else D4_PERMS
                perm_g = tbl[sim.rng.integers(0, len(tbl), size=len(gb))]
                acc, dE = sim.mc_perm4_group(gb, gm, perm_g, return_dE=True)
            _, E1 = sim.forces_and_observables(True, False)
            dE_sum = np.bincount(gb[acc], weights=dE[acc], minlength=sim.B)
            max_col_err = max(max_col_err, float(np.max(np.abs((E1 - E0) - dE_sum))))
        if sim.uses_db:
            for _ in range(30):
                _, E0 = sim.forces_and_observables(True, False)
                acc_db, dE_db = sim.mc_double_bridging_step(return_dE=True)
                if np.any(acc_db):
                    _, E1 = sim.forces_and_observables(True, False)
                    max_db_err = max(max_db_err, float(np.max(np.abs((E1[acc_db] - E0[acc_db]) - dE_db[acc_db]))))
    assert max_col_err < 1e-10 and max_db_err < 1e-10
    out['engine_dE_err'] = max_col_err; out['engine_db_err'] = max_db_err
    print(f"  [Engine] 3D colored-group sum(dE) vs full H (4 models):  max_err={max_col_err:.2e}; 3D DB dE max_err={max_db_err:.2e}\n")
    return out


# =============================================================================
# SUITE 2: Zero-dt Pure Metropolis MC Boltzmann Invariance & Chirality Check
# =============================================================================
def _suite2_worker(model_name):
    M = 20 if model_name == 'otp_open' else 16
    T = 3.0; n_rep = 8
    if model_name == 'otp_open':
        algos = [(0, 'local'), (2, 'PivS3'), (3, 'Piv+DB'), (4, 'LiftS3')]
    elif model_name == 'hetero_4mer':
        algos = [(0, 'local'), (2, 'KinkPiv'), (3, 'Kink+DB')]
    elif model_name == 'ring_c4':
        algos = [(0, 'local'), (1, 'D4'), (4, 'LiftD4')]
    elif model_name == 'chiral_k4':
        algos = [(0, 'local'), (1, 'A4'), (9, 'S4_imp')]
    B = len(algos) * n_rep
    algo_arr = np.repeat([a[0] for a in algos], n_rep).astype(np.int32)
    sim = BatchedMolecularSim(model_name, M, B, np.full(B, T), rho=1.2, seed=700 + len(model_name))
    f = sim.forces()
    if model_name == 'chiral_k4':
        sim.md_steps_with_f(f, n_steps=2000, dt=0.0015, gamma=3.0, track_unwrap=False)
        pm = sim.pos[sim.b_idx[:, None, None], sim.mol_atoms]
        d1 = min_img(pm[:, :, 1] - pm[:, :, 0], sim.L)
        d2 = min_img(pm[:, :, 2] - pm[:, :, 0], sim.L)
        d3 = min_img(pm[:, :, 3] - pm[:, :, 0], sim.L)
        inv_b, inv_m = np.nonzero(np.einsum('bmj,bmj->bm', d1, np.cross(d2, d3)) <= 0.0)
        for bi, mi in zip(inv_b, inv_m):
            a2, a3 = sim.mol_atoms[bi, mi, 2], sim.mol_atoms[bi, mi, 3]
            tmp = sim.pos[bi, a2].copy(); sim.pos[bi, a2] = sim.pos[bi, a3]; sim.pos[bi, a3] = tmp
        sim.build_nl()
        n_burn, n_prod = 110, 220
    else:
        sim.md_steps_with_f(f, n_steps=1800, dt=0.002, gamma=2.0, track_unwrap=False)
        n_burn, n_prod = 55, 200
    disp = 0.09
    for _ in range(n_burn):
        for _ in range(sim.N):
            sim.mc_local_step_batch(disp)
        sim.maybe_rebuild_nl()
        sim.run_nonlocal_sweep(algo_arr, n_sweeps=1, n_db_trials=M // 2)
    u_acc = np.zeros(B); P_acc = np.zeros(B); rb_acc = np.zeros(B); th_acc = np.zeros(B)
    gr_acc = np.zeros((B, 30)); n_meas = 0
    nl_acc = np.zeros(B); nl_att = np.zeros(B)
    for sw in range(1, n_prod + 1):
        for _ in range(sim.N):
            sim.mc_local_step_batch(disp)
        sim.maybe_rebuild_nl()
        ac, at = sim.run_nonlocal_sweep(algo_arr, n_sweeps=1, n_db_trials=M // 2)
        nl_acc += ac; nl_att += at
        if sw % 10 == 0:
            _, E_b, P_b = sim.forces_and_observables(True, True)
            rb, th = sim.bond_and_angle_means()
            u_acc += E_b / sim.N; P_acc += P_b; rb_acc += rb; th_acc += th
            gr_acc += sim.gr_hist()
            n_meas += 1
    u_m = u_acc / n_meas; P_m = P_acc / n_meas; rb_m = rb_acc / n_meas; th_m = th_acc / n_meas
    gr_m = gr_acc / n_meas; fR_m = sim.chirality_fraction()
    p_acc = np.where(nl_att > 0, nl_acc / np.maximum(1, nl_att), 0.0)
    rows = []
    u0, P0, gr0 = u_m[:n_rep], P_m[:n_rep], gr_m[:n_rep].mean(axis=0)
    for k, (aid, aname) in enumerate(algos):
        sl = slice(k * n_rep, (k + 1) * n_rep)
        uk, Pk, rbk, thk = u_m[sl], P_m[sl], rb_m[sl], th_m[sl]
        def welch_t(x, y):
            se = math.sqrt(np.var(x, ddof=1)/len(x) + np.var(y, ddof=1)/len(y))
            return float((np.mean(x) - np.mean(y)) / max(se, 1e-12))
        rows.append(dict(
            model=model_name, algo=aname,
            u=float(uk.mean()), u_se=float(uk.std(ddof=1)/math.sqrt(n_rep)), t_u=welch_t(uk, u0) if k>0 else 0.0,
            P=float(Pk.mean()), P_se=float(Pk.std(ddof=1)/math.sqrt(n_rep)), t_P=welch_t(Pk, P0) if k>0 else 0.0,
            rb=float(rbk.mean()), th=float(thk.mean()),
            rms_gr=float(np.sqrt(np.mean((gr_m[sl].mean(axis=0) - gr0)**2))) if k>0 else 0.0,
            fR=float(fR_m[sl].mean()), acc=float(p_acc[sl].mean()),
        ))
    return rows

def run_suite2_pure_mc():
    print("=" * 78)
    print("SUITE 2: ZERO-dt PURE METROPOLIS MC BOLTZMANN INVARIANCE & CHIRALITY (T=3.0)")
    print("=" * 78)
    t0 = time.time()
    models = ['otp_open', 'hetero_4mer', 'ring_c4', 'chiral_k4']
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as ex:
        all_rows = [r for sub in ex.map(_suite2_worker, models) for r in sub]
    print(f"Completed in {time.time()-t0:.1f}s\n")
    print(f"{'Model':<12} {'Algo':<8} {'<u> +/- se':>17} {'t_u':>6} {'P +/- se':>15} {'t_P':>6} {'<rb>':>6} {'<th>':>6} {'RMS_g':>6} {'fR':>6} {'acc':>6}")
    print("-" * 102)
    for r in all_rows:
        print(f"{r['model']:<12} {r['algo']:<8} {r['u']:8.4f}+/-{r['u_se']:6.4f} {r['t_u']:+6.2f} "
              f"{r['P']:7.3f}+/-{r['P_se']:5.3f} {r['t_P']:+6.2f} {r['rb']:6.4f} {r['th']:6.2f} "
              f"{r['rms_gr']:6.4f} {r['fR']:6.4f} {r['acc']:6.3f}")
    for r in all_rows:
        if r['algo'] != 'S4_imp':
            assert abs(r['t_u']) < 3.5 and abs(r['t_P']) < 3.5, f"Bias in {r}"
            assert r['rms_gr'] < 0.05, f"g(r) mismatch in {r}"
            if r['model'] == 'chiral_k4':
                assert abs(r['fR'] - 1.0) < 1e-12, f"Chirality violated by {r['algo']}!"
        else:
            assert 0.35 < r['fR'] < 0.65, f"S4_imp did not racemize: {r['fR']}"
    print()
    return all_rows


# =============================================================================
# ENSEMBLE-AVERAGED CORRELATOR ANALYSIS (Strictly fixed initial atom indices!)
# =============================================================================
def compute_raw_correlators(trajs, init_mols, dt_samp, q_atom, q_cm):
    ns, B, N, _ = trajs.shape
    max_lag = ns - 1
    lags = np.unique(np.concatenate([np.arange(1, min(15, max_lag + 1)), np.geomspace(1, max_lag, 30).astype(int)]))
    lags = lags[lags <= max_lag]
    t_lags = lags * dt_samp
    Fs_b = np.zeros((B, len(lags))); Fcm_b = np.zeros((B, len(lags))); C2_b = np.zeros((B, len(lags)))
    for b in range(B):
        tr = trajs[:, b, :, :]
        tr_rel = tr - tr.mean(axis=1, keepdims=True)
        im = init_mols[b]
        cm = tr_rel[:, im, :].mean(axis=2)
        u = tr_rel[:, im[:, -1], :] - tr_rel[:, im[:, 0], :]
        u /= np.linalg.norm(u, axis=2, keepdims=True)
        for k, lag in enumerate(lags):
            dr = np.linalg.norm(tr_rel[lag:] - tr_rel[:-lag], axis=2)
            Fs_b[b, k] = float(np.mean(np.sinc(q_atom * dr / math.pi)))
            drcm = np.linalg.norm(cm[lag:] - cm[:-lag], axis=2)
            Fcm_b[b, k] = float(np.mean(np.sinc(q_cm * drcm / math.pi)))
            dots = np.sum(u[lag:] * u[:-lag], axis=2)
            C2_b[b, k] = float(np.mean(0.5 * (3.0 * dots * dots - 1.0)))
    return t_lags, Fs_b, Fcm_b, C2_b

def tau_from_curve(t_lags, C):
    idx = np.where(C <= math.exp(-1.0))[0]
    if len(idx) == 0: return None
    i = int(idx[0])
    if i == 0: return float(t_lags[0])
    frac = (C[i-1] - math.exp(-1.0)) / max(1e-12, C[i-1] - C[i])
    return float(math.exp(math.log(t_lags[i-1]) + frac * (math.log(t_lags[i]) - math.log(t_lags[i-1]))))


# =============================================================================
# SUITE 3: Supercooled T_g Speedup Curves + Head-to-Head vs #7575 Baselines
# =============================================================================
def _suite3_chunk_worker(args):
    model_name, entries, eq_blks, prod_blks, samp_every, seed_off = args
    spec = MODEL_SPECS[model_name]
    M = spec['M_std']; best_a = spec['best_algo']
    dt = spec['dt']; md_blk = spec['md_blk']; gamma = 0.25  # 0.036 MD time per block
    n_sw = 3 if model_name in ('otp_open', 'chiral_k4') else 2
    n_db = max(1, M // 3)
    B = len(entries)
    T_arr = np.array([e[1] for e in entries], dtype=np.float64)
    algo_arr = np.array([e[2] for e in entries], dtype=np.int32)
    eq_arr = np.full(B, best_a, dtype=np.int32)

    sim = BatchedMolecularSim(model_name, M, B, T_arr, rho=1.2, seed=2000 + seed_off)
    f = sim.forces()
    for _ in range(eq_blks):
        f = sim.md_steps_with_f(f, md_blk, dt, gamma, track_unwrap=False)
        sim.run_nonlocal_sweep(eq_arr, n_sweeps=n_sw, n_db_trials=n_db)
        f = sim.forces()

    n_samp = prod_blks // samp_every + 1
    init_mols = sim.mol_atoms.copy()
    sim.unwrap = sim.unwrap_molecules_initial()
    trajs = np.zeros((n_samp, B, sim.N, 3))
    u_sum = np.zeros(B); n_u = 0
    acc_tot = np.zeros(B); att_tot = np.zeros(B)
    trajs[0] = sim.unwrap
    s_idx = 1
    has_nl = bool(np.any(algo_arr > 0))
    for blk in range(1, prod_blks + 1):
        f = sim.md_steps_with_f(f, md_blk, dt, gamma, track_unwrap=True)
        if has_nl:
            ac, at = sim.run_nonlocal_sweep(algo_arr, n_sweeps=n_sw, n_db_trials=n_db)
            acc_tot += ac; att_tot += at
            f = sim.forces()
        if blk % samp_every == 0:
            trajs[s_idx] = sim.unwrap
            _, E_b = sim.forces_and_observables(True, False)
            u_sum += E_b / sim.N; n_u += 1
            s_idx += 1

    t_lags, Fs_b, Fcm_b, C2_b = compute_raw_correlators(trajs, init_mols, md_blk * dt * samp_every, spec['q_atom'], spec['q_cm'])
    q6 = sim.compute_Q6(); fR = sim.chirality_fraction()
    u_mean = u_sum / max(1, n_u)
    p_acc = np.where(att_tot > 0, acc_tot / np.maximum(1, att_tot), 0.0)
    by_key = {}
    for b, (tag, T, aid) in enumerate(entries):
        by_key.setdefault((tag, T), []).append(b)
    recs = []
    for (tag, T), bs in by_key.items():
        Fs = Fs_b[bs].mean(axis=0); Fcm = Fcm_b[bs].mean(axis=0); C2 = C2_b[bs].mean(axis=0)
        recs.append(dict(
            model=model_name, tag=tag, T=T, t_prod=float(prod_blks * md_blk * dt),
            u=float(u_mean[bs].mean()), acc=float(p_acc[bs].mean()),
            tau_a=tau_from_curve(t_lags, Fs), tau_cm=tau_from_curve(t_lags, Fcm), tau_2=tau_from_curve(t_lags, C2),
            Fs_e=float(Fs[-1]), Fcm_e=float(Fcm[-1]), C2_e=float(C2[-1]),
            Q6=float(q6[bs].mean()), fR=float(fR[bs].mean()),
        ))
    return recs

def run_suite3_Tg_curves():
    print("=" * 78)
    print("SUITE 3: SUPERCOOLED T_g EQUILIBRATION, SPEEDUPS & #7575 BASELINE ABLATION")
    print("=" * 78)
    t0 = time.time()
    # Balanced high-statistics chunks (0.036 MD time/blk, gamma=0.25):
    # - md_hi:   3 T, R=8 reps, 100 eq + 450 prod (t_prod=16.2)
    # - md_lo:   2 T, R=14 reps (~1000-1120 atoms total!), 350 eq + 1500 prod (t_prod=54.0)
    # - nl_hi:   2 T, R=4 reps, 140 eq + 460 prod (t_prod=16.6)
    # - nl_sup:  deepest MD temperature (direct zero-extrapolation comparison of Fs, Fcm, C2!), R=6 reps, 300 eq + 1750 prod (t_prod=63.0)
    # - nl_mid:  deep supercooled T (ablation anchor), R=6 reps, 350 eq + 1450 prod (t_prod=52.2)
    # - nl_deep: deepest T ~ T_g, R=6 reps, 450 eq + 2150 prod (t_prod=77.4)
    # - abl:     head-to-head ablations at T_mid, R=6 reps, 350 eq + 1450 prod (t_prod=52.2)
    model_cfgs = [
        ('otp_open',    [3.0, 2.2, 1.80], [1.55, 1.40], [2.2, 1.55], 1.40, 1.04, 0.93, 2.2,
         [('AutAC', 1.04, 1), ('PivS3', 1.04, 2)]),
        ('hetero_4mer', [3.5, 2.6, 2.10], [1.75, 1.54], [2.6, 1.75], 1.54, 1.12, 0.97, 2.6,
         [('Rev4', 1.12, 1), ('KinkPiv', 1.12, 2)]),
        ('chiral_k4',   [4.5, 3.5, 2.80], [2.25, 1.88], [3.5, 2.25], 1.88, 1.25, 1.12, 3.5, []),
        ('ring_c4',     [3.5, 2.6, 2.10], [1.80, 1.58], [2.6, 1.80], 1.58, 1.12, 0.98, 2.6,
         [('D4', 1.12, 1)]),
    ]
    chunks = []
    seed_i = 0
    for mname, md_hi, md_lo, nl_hi, T_sup, T_mid, T_deep, _, abl in model_cfgs:
        spec = MODEL_SPECS[mname]
        best_a = spec['best_algo']; best_lbl = spec['best_name']
        chunks.append((mname, [('MD', T, 0) for T in md_hi for _ in range(8)], 100, 450, 8, seed_i)); seed_i += 100
        chunks.append((mname, [(best_lbl, T, best_a) for T in nl_hi for _ in range(4)], 140, 460, 8, seed_i)); seed_i += 100
        for T_m in md_lo:
            chunks.append((mname, [('MD', T_m, 0) for _ in range(14)], 350, 1500, 25, seed_i)); seed_i += 100
        chunks.append((mname, [(best_lbl, T_sup, best_a) for _ in range(6)], 300, 1750, 25, seed_i)); seed_i += 100
        chunks.append((mname, [(best_lbl, T_mid, best_a) for _ in range(6)], 350, 1450, 25, seed_i)); seed_i += 100
        chunks.append((mname, [(best_lbl, T_deep, best_a) for _ in range(6)], 450, 2150, 35, seed_i)); seed_i += 100
        if abl:
            chunks.append((mname, [e for e in abl for _ in range(6)], 350, 1450, 25, seed_i)); seed_i += 100

    chunks_ordered = sorted(chunks, key=lambda c: -(len(c[1]) * (c[2] + c[3]) * (2 if c[1][0][2] > 0 else 1)))
    with ProcessPoolExecutor(max_workers=min(10, os.cpu_count() or 1)) as ex:
        raw = [rec for sub in ex.map(_suite3_chunk_worker, chunks_ordered) for rec in sub]
    print(f"Completed all 4 models ({len(chunks)} LPT-balanced chunks) in {time.time()-t0:.1f}s!\n")

    results = []
    for mname, _, _, _, _, _, _, T_o_ref, _ in model_cfgs:
        spec = MODEL_SPECS[mname]; best_lbl = spec['best_name']
        summary = [r for r in raw if r['model'] == mname]
        md_pts = sorted([(r['T'], r['tau_a']) for r in summary if r['tag'] == 'MD' and r['tau_a'] is not None], reverse=True)
        md_T = np.array([x[0] for x in md_pts]); md_ta = np.array([x[1] for x in md_pts])
        tau_o = float(md_ta[np.argmin(np.abs(md_T - T_o_ref))])
        mask = md_T <= T_o_ref * 1.05
        def parab(invT, J, invTp):
            return (J * np.maximum(0.0, invT - invTp)) ** 2
        popt_p, _ = curve_fit(parab, 1.0/md_T[mask], np.log(md_ta[mask]/tau_o),
                              p0=[5.5, 1.0/T_o_ref], bounds=([1.5, 0.12], [20.0, 0.9]))
        Jp, invTp = float(popt_p[0]), float(popt_p[1])
        Tgp = 1.0 / (invTp + math.sqrt(math.log(1e12)) / Jp)

        def vft(T, ln_ti, Bv, T0):
            return ln_ti + Bv / (T - T0)
        popt_v, _ = curve_fit(vft, md_T, np.log(md_ta),
                              p0=[math.log(tau_o)-2.5, 5.0, float(md_T.min())*0.45],
                              bounds=([-10.0, 0.5, 0.15], [3.0, 40.0, float(md_T.min())*0.85]))
        ln_ti, Bv, T0v = float(popt_v[0]), float(popt_v[1]), float(popt_v[2])
        Tgv = T0v + Bv / (math.log(1e12 * tau_o) - ln_ti)

        nl_pts = sorted([(r['T'], r['tau_a']) for r in summary if r['tag'] == best_lbl and r['tau_a'] is not None])
        T_low, tau_nl_low = nl_pts[0]
        tau_md_p = tau_o * math.exp((Jp * max(0.0, 1.0/T_low - invTp))**2)
        tau_md_v = math.exp(ln_ti + Bv / (T_low - T0v)) if T_low > T0v else float('inf')

        res = dict(
            model=mname, M=spec['M_std'], N=spec['M_std']*spec['n'], best_lbl=best_lbl, rows=summary,
            T_o_ref=T_o_ref, tau_o=tau_o, Jp=Jp, Tp=1.0/invTp, Tg_parab=Tgp, T0_vft=T0v, B_vft=Bv, Tg_vft=Tgv,
            T_low=T_low, tau_nl_low=tau_nl_low,
            speedup_parab=tau_md_p / tau_nl_low, speedup_vft=tau_md_v / tau_nl_low,
        )
        results.append(res)
        print(f"--- {mname} (M={spec['M_std']}, N={spec['M_std']*spec['n']}, best={best_lbl}) ---")
        print(f"{'Algo':<9} {'T':>5} {'<u>':>7} {'acc':>6} {'tau_a':>7} {'tau_cm':>7} {'tau_2':>7} {'Fs_e':>6} {'Fcm_e':>6} {'C2_e':>6} {'Q6':>5} {'fR':>5}")
        order_tags = ['MD', 'AutAC', 'Rev4', 'PivS3', 'KinkPiv', 'D4', best_lbl]
        for r in sorted(summary, key=lambda r: (order_tags.index(r['tag']) if r['tag'] in order_tags else 99, -r['T'])):
            tp = r['t_prod']
            def fm(x): return f"{x:7.2f}" if x is not None else f"  >{tp:4.0f}"
            print(f"{r['tag']:<9} {r['T']:5.2f} {r['u']:7.3f} {r['acc']:6.3f} {fm(r['tau_a'])} {fm(r['tau_cm'])} {fm(r['tau_2'])} "
                  f"{r['Fs_e']:6.3f} {r['Fcm_e']:6.3f} {r['C2_e']:6.3f} {r['Q6']:5.3f} {r['fR']:5.2f}")
        print(f"  Parabolic: J={Jp:.2f}, Tp={1.0/invTp:.2f}, tau_o={tau_o:.2f} => T_g(parab)={Tgp:.3f}")
        print(f"  VFT:       T0={T0v:.3f}, B={Bv:.2f} => T_g(VFT)={Tgv:.3f}")
        print(f"  Lowest equilibrated T={T_low:.2f} (T/T_g_p={T_low/Tgp:.2f}): "
              f"tau_NL={tau_nl_low:.1f} => Speedup={res['speedup_parab']:.2e}x (parab), {res['speedup_vft']:.2e}x (VFT)\n")
    for res in results:
        for r in res['rows']:
            assert r['Q6'] < 0.22, f"Crystallization detected in {res['model']}: Q6={r['Q6']}"
            if res['model'] == 'chiral_k4' and r['tag'] == 'A4' and r['T'] <= 2.5:
                assert r['fR'] > 0.96, f"Chirality drift in A4: {r['fR']}"
        assert res['speedup_parab'] > 1e3, f"Expected >1e3x speedup for {res['model']}, got {res['speedup_parab']}"
        md_vals = [r['tau_a'] for r in sorted([x for x in res['rows'] if x['tag']=='MD'], key=lambda x: -x['T'])]
        assert all(v is not None for v in md_vals) and all(md_vals[i] < md_vals[i+1] for i in range(len(md_vals)-1)), \
            f"Non-monotonic MD curve for {res['model']}: {md_vals}"
    return results


# =============================================================================
# SUITE 4: Independent Hot-Start vs. Cold-Start Replica Convergence (4+4 reps)
# =============================================================================
def _suite4_half_worker(args):
    model_name, T_target, T_cold, use_nl, seed_off = args
    spec = MODEL_SPECS[model_name]
    M = spec['M_std']; best_a = spec['best_algo']
    dt = spec['dt']; md_blk = spec['md_blk']; gamma = 0.25  # 0.036 MD time / block
    n_sw = 3 if model_name in ('otp_open', 'chiral_k4') else 2; n_db = max(1, M // 3)
    n_half = 4
    B = 2 * n_half  # [hot_1..4, cold_1..4]
    T_prep = np.array([3.5]*n_half + [1.30]*n_half)
    algo_run = np.full(B, best_a if use_nl else 0, dtype=np.int32)
    eq_arr = np.full(B, best_a, dtype=np.int32)
    sim = BatchedMolecularSim(model_name, M, B, T_prep, rho=1.2, seed=4000 + seed_off)
    f = sim.forces()
    # 3-stage stepwise nonlocal annealing for cold replicas (1.30 -> 0.96 -> T_cold) while hot stay at T=3.5
    for T_c_stage, n_st_blks in [(1.30, 120), (0.96, 160), (T_cold, 220)]:
        sim.T[n_half:] = T_c_stage; sim.beta[n_half:] = 1.0 / T_c_stage
        for _ in range(n_st_blks):
            f = sim.md_steps_with_f(f, md_blk, dt, gamma, track_unwrap=False)
            sim.run_nonlocal_sweep(eq_arr, n_sweeps=n_sw, n_db_trials=n_db)
            f = sim.forces()
    sim.T = np.full(B, T_target); sim.beta = 1.0 / sim.T
    sim.vel = sim.rng.normal(0.0, math.sqrt(T_target), (B, sim.N, 3))
    init_mols = sim.mol_atoms.copy()
    sim.unwrap = sim.unwrap_molecules_initial()
    run_blks = 1300; samp_every = 20  # t_run = 46.8 MD units, 66 frames
    n_samp = run_blks // samp_every + 1
    trajs = np.zeros((n_samp, B, sim.N, 3))
    u_hist = np.zeros((n_samp, B)); P_hist = np.zeros((n_samp, B))
    acc_tot = np.zeros(B); att_tot = np.zeros(B)
    f, E0, P0 = sim.forces_and_observables(True, True)
    trajs[0] = sim.unwrap; u_hist[0] = E0 / sim.N; P_hist[0] = P0
    s_idx = 1
    for blk in range(1, run_blks + 1):
        f = sim.md_steps_with_f(f, md_blk, dt, gamma, track_unwrap=True)
        if use_nl:
            ac, at = sim.run_nonlocal_sweep(algo_run, n_sweeps=n_sw, n_db_trials=n_db)
            acc_tot += ac; att_tot += at
            f = sim.forces()
        if blk % samp_every == 0:
            trajs[s_idx] = sim.unwrap
            _, Eb, Pb = sim.forces_and_observables(True, True)
            u_hist[s_idx] = Eb / sim.N; P_hist[s_idx] = Pb
            s_idx += 1
    t_lags, Fs_b, Fcm_b, C2_b = compute_raw_correlators(trajs, init_mols, md_blk * dt * samp_every, spec['q_atom'], spec['q_cm'])
    q6 = sim.compute_Q6(); fR = sim.chirality_fraction()
    p_acc = np.where(att_tot > 0, acc_tot / np.maximum(1, att_tot), 0.0)
    def summarize_grp(idxs):
        u_early = float(np.mean(u_hist[:6, idxs]))
        # Late-time average per INDEPENDENT replica (last 35% = 20 frames), SE strictly across 4 independent replicas!
        u_rep = u_hist[-20:, idxs].mean(axis=0)
        P_rep = P_hist[-20:, idxs].mean(axis=0)
        return dict(
            u_early=u_early,
            u_late=float(u_rep.mean()), u_se=float(u_rep.std(ddof=1) / math.sqrt(len(idxs))),
            P_late=float(P_rep.mean()), P_se=float(P_rep.std(ddof=1) / math.sqrt(len(idxs))),
            acc=float(np.mean(p_acc[idxs])),
            Fs_e=float(Fs_b[idxs, -1].mean()),
            Fcm_e=float(Fcm_b[idxs, -1].mean()),
            C2_e=float(C2_b[idxs, -1].mean()),
            Q6=float(np.mean(q6[idxs])), fR=float(np.mean(fR[idxs])),
        )
    return (model_name, T_target, use_nl, summarize_grp(list(range(n_half))), summarize_grp(list(range(n_half, B))))

def run_suite4_hot_cold():
    print("=" * 78)
    print("SUITE 4: INDEPENDENT HOT-START vs COLD-START REPLICA CONVERGENCE (4+4 reps)")
    print("=" * 78)
    t0 = time.time()
    models_T = [('otp_open', 1.05, 0.65), ('hetero_4mer', 1.10, 0.72), ('chiral_k4', 1.20, 0.70), ('ring_c4', 1.12, 0.70)]
    jobs = []
    for idx, (m, T, Tc) in enumerate(models_T):
        jobs.append((m, T, Tc, False, idx * 20 + 1))
        jobs.append((m, T, Tc, True,  idx * 20 + 11))
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as ex:
        raw = list(ex.map(_suite4_half_worker, jobs))
    print(f"Completed all 4 hot-vs-cold studies (8 parallel workers) in {time.time()-t0:.1f}s!\n")
    by_m = {}
    for m, T, unl, h, c in raw:
        by_m.setdefault(m, {})[unl] = (T, h, c)
    results = []
    for m, T, _ in models_T:
        best_lbl = MODEL_SPECS[m]['best_name']
        _, hm, cm = by_m[m][False]
        _, hn, cn = by_m[m][True]
        gap_md = hm['u_late'] - cm['u_late']
        gap_nl = hn['u_late'] - cn['u_late']
        se_nl = math.sqrt(hn['u_se']**2 + cn['u_se']**2)
        t_nl = gap_nl / max(se_nl, 1e-12)
        u_eq_nl = 0.5 * (hn['u_late'] + cn['u_late'])
        r = dict(model=m, best_lbl=best_lbl, T=T,
                 hot_MD=hm, cold_MD=cm, hot_NL=hn, cold_NL=cn,
                 gap_u_MD=gap_md, gap_u_NL=gap_nl, t_nl=t_nl, u_eq_nl=u_eq_nl,
                 gap_P_MD=hm['P_late']-cm['P_late'], gap_P_NL=hn['P_late']-cn['P_late'])
        results.append(r)
        print(f"--- {m} at T={T:.2f} (MD vs {best_lbl}) ---")
        for k in ('hot_MD', 'cold_MD', 'hot_NL', 'cold_NL'):
            d = r[k]
            print(f"  {k:<8} | u_early={d['u_early']:7.4f} | u_late={d['u_late']:7.4f}+/-{d['u_se']:6.4f} | "
                  f"P={d['P_late']:6.2f} | acc={d['acc']:5.3f} | Fs={d['Fs_e']:5.3f} Fcm={d['Fcm_e']:5.3f} C2={d['C2_e']:5.3f} | Q6={d['Q6']:5.3f} fR={d['fR']:4.2f}")
        ratio = abs(gap_md) / max(abs(gap_nl), 1e-6)
        print(f"  --> Energy gap: MD={gap_md:+.4f} vs {best_lbl}={gap_nl:+.4f} (t_NL={t_nl:+.2f}, {ratio:.1f}x collapse); "
              f"hot_MD - u_eq_NL={hm['u_late']-u_eq_nl:+.4f}; Pressure gap: MD={r['gap_P_MD']:+.2f} vs {best_lbl}={r['gap_P_NL']:+.2f}\n")
    for r in results:
        for k in ('hot_MD', 'cold_MD', 'hot_NL', 'cold_NL'):
            assert r[k]['Q6'] < 0.22, f"Ordering detected in Suite 4 {r['model']} {k}: Q6={r[k]['Q6']}"
        assert abs(r['t_nl']) < 2.5, f"Hot vs cold NL did not converge for {r['model']}: t={r['t_nl']:.2f}"
        assert abs(r['gap_u_NL']) < 0.5 * abs(r['gap_u_MD']), f"Hysteresis did not collapse for {r['model']}"
        assert r['hot_MD']['u_late'] - r['u_eq_nl'] > 0.05, f"hot_MD not trapped above NL equilibrium for {r['model']}"
        assert r['cold_NL']['Fs_e'] < r['cold_MD']['Fs_e'] - 0.10, f"Cold NL Fs did not decorrelate for {r['model']}"
        assert r['cold_NL']['C2_e'] < r['cold_MD']['C2_e'] - 0.05, f"Cold NL C2 did not decorrelate for {r['model']}"
    return results


if __name__ == '__main__':
    T_START = time.time()
    s1 = run_suite1_theorems()
    s2 = run_suite2_pure_mc()
    s3 = run_suite3_Tg_curves()
    s4 = run_suite4_hot_cold()
    total_s = time.time() - T_START
    print("=" * 78)
    print(f"ALL 4 VERIFICATION SUITES PASSED CLEANLY IN {total_s:.1f}s ({total_s/60.0:.2f} min)!")
    print("=" * 78)
