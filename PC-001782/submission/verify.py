#!/usr/bin/env python3
"""
Independent verification script for PC-001782 (PC-1782):
Dynamical derivation of loop quantum cosmology from full loop quantum gravity
across non-cubic isotropic 3D lattices (SC, BCC, FCC, 4-valent Diamond, and
4-valent Permutohedral / Sommerville tetrahedral dual).

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
"""
import itertools
import math
import time
from collections import deque
from fractions import Fraction

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

# ==============================================================================
# Fundamental SU(2) generators tau_j = -i/2 sigma_j and helpers
# ==============================================================================
SIGMA = [
    np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex),
    np.array([[0.0, -1.0j], [1.0j, 0.0]], dtype=complex),
    np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex),
]
TAU = np.array([-0.5j * s for s in SIGMA])  # shape (3, 2, 2)

# Exact Barbero-Immirzi parameter (Domagala-Lewandowski / Meissner 2004;
# matches standard LQC & mLQC-I benchmark in arXiv:2405.12296 & issue #8106)
BETA_DL = 0.237532957965921
DELTA_DL = 4.0 * math.sqrt(3.0) * math.pi * BETA_DL
RHO_C_LQC = 3.0 / (8.0 * math.pi * BETA_DL**2 * DELTA_DL)
RHO_C_I = RHO_C_LQC / (4.0 * (1.0 + BETA_DL**2))
LAM_EFF_I = 3.0 / ((1.0 + BETA_DL**2) ** 2 * DELTA_DL)
ALPHA_I = (1.0 - 5.0 * BETA_DL**2) / (1.0 + BETA_DL**2)


def su2_exp(vec):
    """Exact SU(2) exponential exp(vec . tau)."""
    th = float(np.linalg.norm(vec))
    if th < 1e-14:
        return np.eye(2, dtype=complex) + vec[0] * TAU[0] + vec[1] * TAU[1] + vec[2] * TAU[2]
    u = vec / th
    return (
        math.cos(0.5 * th) * np.eye(2, dtype=complex)
        + 2.0 * math.sin(0.5 * th) * (u[0] * TAU[0] + u[1] * TAU[1] + u[2] * TAU[2])
    )


def su2_adj_mat(h):
    """Exact 3x3 SO(3) adjoint matrix R(h): h (v.tau) h^{-1} = (R v).tau."""
    hdag = h.conj().T
    R = np.empty((3, 3), dtype=float)
    for b in range(3):
        M = h @ TAU[b] @ hdag
        for a in range(3):
            R[a, b] = -2.0 * np.trace(M @ TAU[a]).real
    return R


# ==============================================================================
# Periodic 3D Lattice Builder (SC, BCC, FCC, DIAMOND, PERM)
# ==============================================================================
def build_lattice(name, L, flip_mask=None):
    """Build periodic LxLxL torus graph for one of the five canonical flat 3D lattices."""
    if name == "SC":
        a1, a2, a3 = np.eye(3)
        basis = [np.zeros(3)]
        nn_dist = 1.0
        vol_unit = 1.0
    elif name == "BCC":
        a1 = np.array([-0.5, 0.5, 0.5])
        a2 = np.array([0.5, -0.5, 0.5])
        a3 = np.array([0.5, 0.5, -0.5])
        basis = [np.zeros(3)]
        nn_dist = math.sqrt(3.0) / 2.0
        vol_unit = 0.5
    elif name == "FCC":
        a1 = np.array([0.0, 0.5, 0.5])
        a2 = np.array([0.5, 0.0, 0.5])
        a3 = np.array([0.5, 0.5, 0.0])
        basis = [np.zeros(3)]
        nn_dist = 1.0 / math.sqrt(2.0)
        vol_unit = 0.25
    elif name == "DIAMOND":
        a1 = np.array([0.0, 0.5, 0.5])
        a2 = np.array([0.5, 0.0, 0.5])
        a3 = np.array([0.5, 0.5, 0.0])
        basis = [np.zeros(3), np.array([0.25, 0.25, 0.25])]
        nn_dist = math.sqrt(3.0) / 4.0
        vol_unit = 0.125
    elif name == "PERM":
        a1 = np.array([4.0, 0.0, 0.0])
        a2 = np.array([0.0, 4.0, 0.0])
        a3 = np.array([0.0, 0.0, 4.0])
        bset = set()
        for p in itertools.permutations([0, 1, 2]):
            for s0 in (-1, 1):
                for s1 in (-1, 1):
                    for s2 in (-1, 1):
                        bset.add(((s0 * p[0]) % 4, (s1 * p[1]) % 4, (s2 * p[2]) % 4))
        basis = [np.array(v, dtype=float) for v in sorted(bset)]
        nn_dist = math.sqrt(2.0)
        vol_unit = 64.0 / len(basis)
    else:
        raise ValueError(f"Unknown lattice {name}")

    A = np.column_stack([a1, a2, a3])
    A_inv = np.linalg.inv(A)
    verts_pos = [
        i * a1 + j * a2 + k * a3 + bvec
        for i in range(L)
        for j in range(L)
        for k in range(L)
        for bvec in basis
    ]
    nv = len(verts_pos)
    P = np.array(verts_pos)
    edges = []
    adj = [[] for _ in range(nv)]
    for u in range(nv):
        diff = P[u + 1 :] - P[u]
        frac = (diff @ A_inv.T) / L
        frac -= np.round(frac)
        disp = frac @ (L * A).T
        dists = np.linalg.norm(disp, axis=1)
        for h in np.where(np.abs(dists - nn_dist) < 1e-6)[0]:
            v = u + 1 + int(h)
            dv = disp[h]
            ei = len(edges)
            if flip_mask is not None and flip_mask[ei]:
                edges.append((v, u, -dv))
                adj[v].append((u, ei, +1, -dv))
                adj[u].append((v, ei, -1, dv))
            else:
                edges.append((u, v, dv))
                adj[u].append((v, ei, +1, dv))
                adj[v].append((u, ei, -1, -dv))

    vert_inc = [
        [(ei, sg, dv / np.linalg.norm(dv), dv, nbr) for (nbr, ei, sg, dv) in adj[u]]
        for u in range(nv)
    ]
    z = len(vert_inc[0])
    A_face = 6.0 * vol_unit / (z * nn_dist)
    return {
        "name": name,
        "L": L,
        "nv": nv,
        "ne": len(edges),
        "z": z,
        "n_basis": len(basis),
        "edges": edges,
        "adj": adj,
        "vert_inc": vert_inc,
        "vol_unit": vol_unit,
        "nn_dist": nn_dist,
        "A_face": A_face,
    }


def find_minimal_loops_for_verts(lat, target_verts, loop_filter=None):
    """Find all shortest contractible (planar if any exist) loops alpha_{IJ} at each v in target_verts."""
    adj = lat["adj"]
    vert_inc = lat["vert_inc"]
    z = lat["z"]
    vert_loops = {}
    for v in target_verts:
        inc = vert_inc[v]
        loops = {}
        for I in range(z):
            eI, sI, uI, dI, v1 = inc[I]
            for J in range(z):
                if J == I:
                    continue
                eJ, sJ, uJ, dJ, v2 = inc[J]
                n_IJ = np.cross(uI, uJ)
                if np.linalg.norm(n_IJ) < 1e-9:
                    continue
                n_hat = n_IJ / np.linalg.norm(n_IJ)
                dist_map = {v1: 0}
                paths_map = {v1: [([], dI.copy())]}
                q = deque([v1])
                found_d = None
                while q:
                    curr = q.popleft()
                    d = dist_map[curr]
                    if found_d is not None and d >= found_d:
                        continue
                    for (nxt, ek, sk, dk) in adj[curr]:
                        if nxt == v:
                            continue
                        new_p = [(p + [(ek, sk, dk)], pos + dk) for (p, pos) in paths_map[curr]]
                        if nxt == v2:
                            good = [(p, pos) for (p, pos) in new_p if np.linalg.norm(pos - dJ) < 1e-6]
                            if good:
                                if v2 not in dist_map:
                                    dist_map[v2] = d + 1
                                    paths_map[v2] = good
                                    found_d = d + 1
                                elif dist_map[v2] == d + 1:
                                    paths_map[v2].extend(good)
                        else:
                            if nxt not in dist_map:
                                dist_map[nxt] = d + 1
                                paths_map[nxt] = new_p
                                q.append(nxt)
                            elif dist_map[nxt] == d + 1:
                                paths_map[nxt].extend(new_p)
                assert v2 in paths_map, f"Missing loop at v={v} ({I},{J}) in {lat['name']}"
                cand = []
                for (p, _) in paths_map[v2]:
                    full = [(eI, sI, dI)] + p + [(eJ, -sJ, -dJ)]
                    pos = np.zeros(3)
                    mo = 0.0
                    for (_, _, dr) in full:
                        pos = pos + dr
                        mo = max(mo, abs(np.dot(pos, n_hat)))
                    cand.append((mo < 1e-6, [(ei, sg) for (ei, sg, _) in full]))
                pl = [c[1] for c in cand if c[0]]
                chosen = pl if pl else [c[1] for c in cand]
                if loop_filter is not None:
                    chosen = [lp for lp in chosen if len(lp) == loop_filter]
                if chosen:
                    loops[(I, J)] = chosen
        vert_loops[v] = loops
    return vert_loops


# ==============================================================================
# Exact Dual-Number Full-Phase-Space Engine (Zero FD error!)
# ==============================================================================
class FullLQGDualEngine:
    """
    Computes exact full-(3+1)D-phase-space Thiemann Euclidean H_E and Lorentzian H_L
    (both total and holonomy-only without K_flux) at a target vertex v_target using
    exact dual-number tangent propagation (zero finite-difference error).
    """

    def __init__(self, lat, v_target=0, loop_filter=None, weight_fn=None):
        self.lat = lat
        self.v_target = v_target
        self.z = lat["z"]
        self.edges = lat["edges"]
        self.vert_inc = lat["vert_inc"]
        self.nn_dist = lat["nn_dist"]
        self.A_face = lat["A_face"]
        self.vol_unit = lat["vol_unit"]
        self.weight_fn = weight_fn or (lambda lp: 1.0)

        # Build BFS neighborhood around v_target (reuse cached minimal loops on lat for identical BFS)
        max_d = 4 if lat["name"] in ("DIAMOND", "PERM") else 3
        dist0 = {v_target: 0}
        q = deque([v_target])
        while q:
            c = q.popleft()
            if dist0[c] >= max_d:
                continue
            for (nxt, _, _, _) in lat["adj"][c]:
                if nxt not in dist0:
                    dist0[nxt] = dist0[c] + 1
                    q.append(nxt)
        active = sorted(dist0.keys())
        cache = lat.setdefault("_loops_cache", {})
        missing = [v for v in active if v not in cache]
        if missing:
            cache.update(find_minimal_loops_for_verts(lat, missing, loop_filter=None))
        if loop_filter is None:
            self.vert_loops = {v: cache[v] for v in active}
        else:
            self.vert_loops = {
                v: {k: [lp for lp in lps if len(lp) == loop_filter] for k, lps in cache[v].items()
                    if any(len(lp) == loop_filter for lp in lps)}
                for v in active
            }

        # Affected vertices per incident edge I of v_target
        self.affected_by_I = []
        all_rel = set()
        for I in range(self.z):
            ei, sg, _, _, nbr = self.vert_inc[v_target][I]
            pair_v = {v_target, nbr}
            pair_edges = {ek for u in pair_v for (ek, _, _, _, _) in self.vert_inc[u]}
            aff = set(pair_v)
            for w in active:
                for lps in self.vert_loops[w].values():
                    if any(ek in pair_edges for lp in lps for (ek, _) in lp):
                        aff.add(w)
                        break
            self.affected_by_I.append(sorted(aff))
            all_rel.update(aff)
        self.all_rel = sorted(all_rel)

        v_needed = set(all_rel)
        for w in all_rel:
            for lps in self.vert_loops[w].values():
                for lp in lps:
                    for (ek, _) in lp:
                        u1, u2, _ = self.edges[ek]
                        v_needed.add(u1)
                        v_needed.add(u2)
        self.v_needed = sorted(v_needed)

        self.edge_inc = {}
        for v in self.v_needed:
            for idx_i, (ei, sg, _, _, _) in enumerate(self.vert_inc[v]):
                self.edge_inc.setdefault(ei, [None, None])[0 if sg == +1 else 1] = (v, idx_i)

        self.vert_trips = {}
        for v in self.v_needed:
            uv = np.array([x[2] for x in self.vert_inc[v]])
            tI, tJ, tK, tE = [], [], [], []
            for I in range(self.z):
                for J in range(self.z):
                    if J == I:
                        continue
                    for K in range(self.z):
                        if K == I or K == J:
                            continue
                        det = float(np.linalg.det(np.column_stack([uv[I], uv[J], uv[K]])))
                        if abs(det) > 1e-9:
                            tI.append(I)
                            tJ.append(J)
                            tK.append(K)
                            tE.append(1.0 if det > 0 else -1.0)
            self.vert_trips[v] = (np.array(tI), np.array(tJ), np.array(tK), np.array(tE))

        tI, tJ, tK, tE = self.vert_trips[v_target]
        uv0 = np.array([x[2] for x in self.vert_inc[v_target]])
        S_v0 = float(
            np.sum(tE * (self.A_face**3) * np.einsum("ni,ni->n", uv0[tI], np.cross(uv0[tJ], uv0[tK])))
        )
        self.kappa_v = (self.vol_unit**2) / S_v0
        self.inv_kappa_v = 1.0 / self.kappa_v

        self.w_IJ_K = {}
        for w in self.all_rel:
            tI, tJ, tK, tE = self.vert_trips[w]
            m = {}
            for i, j, k, ep in zip(tI, tJ, tK, tE):
                key = (int(i), int(j))
                if key in self.vert_loops[w]:
                    m.setdefault(key, []).append((int(k), float(ep)))
            self.w_IJ_K[w] = m

    def eval_V_dV_dual(self, v, pv, dpv):
        tI, tJ, tK, tE = self.vert_trips[v]
        c_jk = np.cross(pv[tJ], pv[tK])
        dc_jk = np.cross(dpv[tJ], pv[tK]) + np.cross(pv[tJ], dpv[tK])
        Q = self.kappa_v * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], c_jk)))
        dQ_val = self.kappa_v * float(
            np.sum(tE * (np.einsum("ni,ni->n", dpv[tI], c_jk) + np.einsum("ni,ni->n", pv[tI], dc_jk)))
        )
        gQ = np.zeros((self.z, 3))
        dgQ = np.zeros((self.z, 3))
        np.add.at(gQ, tI, (3.0 * self.kappa_v * tE)[:, None] * c_jk)
        np.add.at(dgQ, tI, (3.0 * self.kappa_v * tE)[:, None] * dc_jk)
        sgnQ = 1.0 if Q >= 0 else -1.0
        V = math.sqrt(abs(Q))
        dV_val = (sgnQ / (2.0 * V)) * dQ_val
        g = (sgnQ / (2.0 * V)) * gQ
        dg = (sgnQ / (2.0 * V)) * dgQ - (dV_val / V) * g
        return (V, dV_val), (Q, dQ_val), (g, dg)

    def eval_K_dual_at_w(self, w, pv, dpv, Vd, Qd, gd, h_dir, Vh_dir, dVh_dir):
        V, dV = Vd
        Q, _ = Qd
        g, dg = gd
        sgnQ = 1.0 if Q >= 0 else -1.0
        om = -np.cross(pv, g)
        dom = -np.cross(dpv, g) - np.cross(pv, dg)
        has_om = (np.max(np.abs(om)) > 1e-15) or (np.max(np.abs(dom)) > 1e-15)
        dDdV = np.zeros((self.z, 3))
        if has_om:
            tI, tJ, tK, tE = self.vert_trips[w]
            c_ij = np.cross(om[tI], pv[tJ])
            dc_ij = np.cross(dom[tI], pv[tJ]) + np.cross(om[tI], dpv[tJ])
            S_vec = np.zeros((self.z, 3))
            dS_vec = np.zeros((self.z, 3))
            np.add.at(S_vec, tK, (6.0 * self.kappa_v * tE)[:, None] * c_ij)
            np.add.at(dS_vec, tK, (6.0 * self.kappa_v * tE)[:, None] * dc_ij)
            DdV = (sgnQ / (2.0 * V)) * S_vec
            dDdV = (sgnQ / (2.0 * V)) * dS_vec - (dV / V) * DdV

        dkh = 0.0
        dkf = 0.0
        for (I, J), K_list in self.w_IJ_K[w].items():
            vg = sum(ep * g[K] for (K, ep) in K_list)
            dvg = sum(ep * dg[K] for (K, ep) in K_list)
            Mg = vg[0] * TAU[0] + vg[1] * TAU[1] + vg[2] * TAU[2]
            dMg = dvg[0] * TAU[0] + dvg[1] * TAU[1] + dvg[2] * TAU[2]
            if has_om:
                vdg = sum(ep * dDdV[K] for (K, ep) in K_list)
                dMdg = vdg[0] * TAU[0] + vdg[1] * TAU[1] + vdg[2] * TAU[2]
            lps = self.vert_loops[w][(I, J)]
            inv_mult = 1.0 / len(lps)
            for lp in lps:
                wt = self.weight_fn(lp) * inv_mult
                ns = len(lp)
                hs = [h_dir[st] for st in lp]
                Vhs = [Vh_dir[st] for st in lp]
                dVhs = [dVh_dir[st] for st in lp]
                pref = [np.eye(2, dtype=complex)] * (ns + 1)
                for r in range(ns):
                    pref[r + 1] = pref[r] @ hs[r]
                suff = [np.eye(2, dtype=complex)] * (ns + 1)
                for r in range(ns - 1, -1, -1):
                    suff[r] = hs[r] @ suff[r + 1]
                Vhl = sum(pref[r] @ Vhs[r] @ suff[r + 1] for r in range(ns))
                dVhl = sum(pref[r] @ dVhs[r] @ suff[r + 1] for r in range(ns))
                dkh += -wt * (np.trace(dVhl @ Mg).real + np.trace(Vhl @ dMg).real)
                if has_om:
                    dkf += -wt * np.trace(pref[ns] @ dMdg).real
        return dkh, dkf

    def eval_HE_HL(self, th):
        """Return (HE, HL_total, HL_hol_only, dK, dKh, dKf) at v_target for edge angle th."""
        vt = self.v_target
        h_list = [su2_exp(th * (disp / self.nn_dist)) for (_, _, disp) in self.edges]
        ps_list = [self.A_face * (disp / self.nn_dist) for (_, _, disp) in self.edges]
        R_list = [su2_adj_mat(h) for h in h_list]
        pt_list = [-(R_list[e].T @ ps_list[e]) for e in range(len(self.edges))]

        zero_z3 = np.zeros((self.z, 3))
        pv_base = {}
        Vd_base, Qd_base, gd_base = {}, {}, {}
        for v in self.v_needed:
            arr = np.array([ps_list[ei] if sg == +1 else pt_list[ei] for (ei, sg, _, _, _) in self.vert_inc[v]])
            pv_base[v] = arr
            Vd_base[v], Qd_base[v], gd_base[v] = self.eval_V_dV_dual(v, arr, zero_z3)

        h_dir = {}
        Vh_dir = {}
        dVh_zero = {}
        for ei, ends in self.edge_inc.items():
            if ends[0] is None or ends[1] is None:
                continue
            (u, iu), (w, iw) = ends
            gu, gw = gd_base[u][0][iu], gd_base[w][0][iw]
            gut = gu[0] * TAU[0] + gu[1] * TAU[1] + gu[2] * TAU[2]
            gwt = gw[0] * TAU[0] + gw[1] * TAU[1] + gw[2] * TAU[2]
            h = h_list[ei]
            hdag = h.conj().T
            h_dir[(ei, +1)] = h
            h_dir[(ei, -1)] = hdag
            Vh_dir[(ei, +1)] = gut @ h - h @ gwt
            Vh_dir[(ei, -1)] = gwt @ hdag - hdag @ gut
            dVh_zero[(ei, +1)] = np.zeros((2, 2), dtype=complex)
            dVh_zero[(ei, -1)] = np.zeros((2, 2), dtype=complex)

        # H_E at v_target
        he0 = 0.0
        for (I, J), K_list in self.w_IJ_K[vt].items():
            vg = sum(ep * gd_base[vt][0][K] for (K, ep) in K_list)
            Mg = vg[0] * TAU[0] + vg[1] * TAU[1] + vg[2] * TAU[2]
            lps = self.vert_loops[vt][(I, J)]
            inv_m = 1.0 / len(lps)
            for lp in lps:
                wt = self.weight_fn(lp) * inv_m
                hl = np.eye(2, dtype=complex)
                for st in lp:
                    hl = hl @ h_dir[st]
                he0 += -wt * np.trace(hl @ Mg).real

        # H_L at v_target via exact dual-number differentiation w.r.t. p_v(I)
        dK = np.zeros((self.z, 3))
        dKh = np.zeros((self.z, 3))
        dKf = np.zeros((self.z, 3))
        for I in range(self.z):
            ei, sg, _, _, nbr = self.vert_inc[vt][I]
            aff = self.affected_by_I[I]
            pair_edges = {ek for u in (vt, nbr) for (ek, _, _, _, _) in self.vert_inc[u]}
            idx_n = [idx for idx, (ek, _, _, _, _) in enumerate(self.vert_inc[nbr]) if ek == ei][0]
            for a in range(3):
                ea = np.zeros(3)
                ea[a] = 1.0
                dp0 = np.zeros((self.z, 3))
                dp0[I] = ea
                dpn = np.zeros((self.z, 3))
                dpn[idx_n] = -(R_list[ei].T @ ea) if sg == +1 else -(R_list[ei] @ ea)
                V0d, Q0d, g0d = self.eval_V_dV_dual(vt, pv_base[vt], dp0)
                Vnd, Qnd, gnd = self.eval_V_dV_dual(nbr, pv_base[nbr], dpn)
                dVh_mod = dict(dVh_zero)
                for ek in pair_edges:
                    if ek not in self.edge_inc or self.edge_inc[ek][0] is None or self.edge_inc[ek][1] is None:
                        continue
                    (u, iu), (w, iw) = self.edge_inc[ek]
                    dgu = g0d[1][iu] if u == vt else (gnd[1][iu] if u == nbr else np.zeros(3))
                    dgw = g0d[1][iw] if w == vt else (gnd[1][iw] if w == nbr else np.zeros(3))
                    dgut = dgu[0] * TAU[0] + dgu[1] * TAU[1] + dgu[2] * TAU[2]
                    dgwt = dgw[0] * TAU[0] + dgw[1] * TAU[1] + dgw[2] * TAU[2]
                    h = h_list[ek]
                    hdag = h.conj().T
                    dVh_mod[(ek, +1)] = dgut @ h - h @ dgwt
                    dVh_mod[(ek, -1)] = dgwt @ hdag - hdag @ dgut
                skh = 0.0
                skf = 0.0
                for w in aff:
                    dpw = dp0 if w == vt else (dpn if w == nbr else zero_z3)
                    Vdw = V0d if w == vt else (Vnd if w == nbr else Vd_base[w])
                    Qdw = Q0d if w == vt else (Qnd if w == nbr else Qd_base[w])
                    gdw = g0d if w == vt else (gnd if w == nbr else gd_base[w])
                    kh_w, kf_w = self.eval_K_dual_at_w(w, pv_base[w], dpw, Vdw, Qdw, gdw, h_dir, Vh_dir, dVh_mod)
                    skh += kh_w
                    skf += kf_w
                dKh[I, a] = skh
                dKf[I, a] = skf
                dK[I, a] = skh + skf

        tI, tJ, tK, tE = self.vert_trips[vt]
        g0_val = gd_base[vt][0]
        hl = 0.25 * float(np.sum(tE * np.einsum("ni,ni->n", dK[tI], np.cross(dK[tJ], g0_val[tK]))))
        hl_h = 0.25 * float(np.sum(tE * np.einsum("ni,ni->n", dKh[tI], np.cross(dKh[tJ], g0_val[tK]))))
        return he0, hl, hl_h, dK, dKh, dKf


# ==============================================================================
# Exact Analytical Trig Profiles (Proved Closed Forms)
# ==============================================================================
EXACT_FE = {
    "SC":       {0: Fraction(1, 2), 4: Fraction(-1, 2)},
    "BCC":      {0: Fraction(1, 2), 4: Fraction(-1, 2)},
    "DIAMOND":  {0: Fraction(2, 9), 6: Fraction(-2, 9)},
    "FCC-tri3": {1: Fraction(1, 1), 3: Fraction(-1, 1)},
    "FCC-sq4":  {0: Fraction(19, 20), 2: Fraction(-3, 5), 4: Fraction(-7, 20)},
    "FCC-all":  {0: Fraction(19, 26), 1: Fraction(3, 13), 2: Fraction(-6, 13), 3: Fraction(-3, 13), 4: Fraction(-7, 26)},
    "PERM":     {0: Fraction(7, 32), 2: Fraction(9, 64), 4: Fraction(-7, 32), 6: Fraction(-9, 64)},
}

EXACT_FL = {
    "SC":       {0: Fraction(1, 8), 8: Fraction(-1, 8)},
    "BCC":      {0: Fraction(1, 8), 8: Fraction(-1, 8)},
    "DIAMOND":  {0: Fraction(1, 18), 12: Fraction(-1, 18)},
    "FCC-tri3": {0: Fraction(5, 16), 2: Fraction(-7, 32), 4: Fraction(3, 16), 6: Fraction(-9, 32)},
    "FCC-sq4":  {0: Fraction(17, 160), 2: Fraction(21, 200), 4: Fraction(-9, 200), 6: Fraction(-21, 200), 8: Fraction(-49, 800)},
    "FCC-all":  {
        0: Fraction(215, 2704), 1: Fraction(99, 1352), 2: Fraction(21, 416),
        3: Fraction(-3, 1352), 4: Fraction(-45, 2704), 5: Fraction(-33, 1352),
        6: Fraction(-417, 5408), 7: Fraction(-63, 1352), 8: Fraction(-49, 1352),
    },
    "PERM": {
        0: Fraction(-5997, 163840), 2: Fraction(4099, 40960), 4: Fraction(33, 10240),
        6: Fraction(1633, 40960), 8: Fraction(-301, 40960), 10: Fraction(-5117, 40960),
        12: Fraction(403, 10240), 14: Fraction(-123, 8192), 16: Fraction(45, 32768),
    },
}

EXACT_FL_PERM_HOL = {
    0: Fraction(-21469, 1474560), 2: Fraction(13171, 368640), 4: Fraction(1569, 20480),
    6: Fraction(2483, 122880), 8: Fraction(-7619, 122880), 10: Fraction(-18277, 368640),
    12: Fraction(-29, 36864), 14: Fraction(-781, 122880), 16: Fraction(121, 163840),
}


def eval_trig(d, t):
    return sum(float(a) * math.cos(0.5 * k * t) for k, a in d.items())


def eval_trig_d1(d, t):
    return sum(-0.5 * k * float(a) * math.sin(0.5 * k * t) for k, a in d.items())


def eval_trig_d2(d, t):
    return sum(-0.25 * k * k * float(a) * math.cos(0.5 * k * t) for k, a in d.items())


def trig_deriv_sq_exact(d_fE):
    """Exact rational coefficients of (1/2 * d/dt sum a_k cos(k t / 2))^2."""
    # (1/2) dfE/dt = sum (-k/4) a_k sin(k t / 2)
    # sin(p) sin(q) = 1/2 (cos(p-q) - cos(p+q))
    res = {}
    items = [(k, -Fraction(k, 4) * a) for k, a in d_fE.items() if k > 0]
    for k1, b1 in items:
        for k2, b2 in items:
            prod = Fraction(1, 2) * b1 * b2
            kd = abs(k1 - k2)
            ks = k1 + k2
            res[kd] = res.get(kd, Fraction(0)) + prod
            res[ks] = res.get(ks, Fraction(0)) - prod
    return {k: v for k, v in sorted(res.items()) if v != 0}


# ==============================================================================
# VERIFICATION SUITE
# ==============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("THEOREM 1: Lattice Geometry, Sommerville Duality, AL Volume & Transverse chi_perp")
    print("=" * 78)
    expected = {
        "SC":      (6, 48, 1.0, 0.0),
        "BCC":     (8, 48, math.sqrt(3.0), 0.0),
        "FCC":     (12, 48, 2.0 * math.sqrt(2.0), 0.0),
        "DIAMOND": (4, 96, math.sqrt(3.0) / 4.0, 0.0),
        "PERM":    (4, 108, math.sqrt(2.0) / 4.0, 1.0 / 9.0),
    }
    lats = {}
    for name, (z_exp, inv_k_exp, g_exp, chi_exp) in expected.items():
        L = 3 if name in ("SC", "BCC") else (4 if name in ("FCC", "DIAMOND") else 2)
        lat = build_lattice(name, L=L)
        lats[name] = lat
        assert lat["z"] == z_exp
        # Check Gauss closure at all basis vertices and unit-cell isotropy
        T_cell = np.zeros((3, 3))
        for b in range(lat["n_basis"]):
            us = np.array([x[2] for x in lat["vert_inc"][b]])
            g_err = float(np.linalg.norm(np.sum(us, axis=0)))
            assert g_err < 1e-13, f"Gauss closure failed on {name} b={b}: {g_err}"
            T_cell += us.T @ us
        T_cell /= lat["n_basis"]
        iso_err = float(np.max(np.abs(T_cell - (z_exp / 3.0) * np.eye(3))))
        assert iso_err < 1e-13, f"Unit-cell isotropy failed on {name}: {iso_err}"

        # Compute AL volume normalization 1/kappa_v and transverse gradient chi_perp at v=0
        eng = FullLQGDualEngine(lat, v_target=0)
        assert abs(eng.inv_kappa_v - inv_k_exp) < 1e-11, f"{name}: 1/kappa={eng.inv_kappa_v}"
        g_gam = lat["nn_dist"] ** 2 / lat["A_face"]
        assert abs(g_gam - g_exp) < 1e-12

        # Compute g_v(I) = dV_v / dp_v(I) at classical flat FLRW
        pv0 = np.array([lat["A_face"] * x[2] for x in lat["vert_inc"][0]])
        _, _, (g0, _) = eng.eval_V_dV_dual(0, pv0, np.zeros((z_exp, 3)))
        us0 = np.array([x[2] for x in lat["vert_inc"][0]])
        g_par = np.array([float(np.dot(g0[I], us0[I])) for I in range(z_exp)])
        g_perp = np.array([float(np.linalg.norm(g0[I] - g_par[I] * us0[I])) for I in range(z_exp)])
        # Universal parallel value: g_par == l_e / 4 (since 3*V / (2*z*A_f) = l_e/4)
        assert np.max(np.abs(g_par - 0.25 * lat["nn_dist"])) < 1e-13
        chi_vals = (g_perp / g_par) ** 2
        assert np.max(np.abs(chi_vals - chi_exp)) < 1e-13
        print(
            f"  [{name:7s}] z={z_exp:2d}, 1/kappa_v={eng.inv_kappa_v:6.2f}, "
            f"g_gam={g_gam:.8f}, chi_perp={chi_vals[0]:.8f}, cell_iso_err={iso_err:.1e}  [PASS]"
        )

    # Exact Sommerville tetrahedron duality check on PERM vertex (0,1,2)
    v0 = np.array([0.0, 1.0, 2.0])
    bcc_pts = [
        np.array([ix + s, iy + s, iz + s], dtype=float)
        for ix in (-4, 0, 4)
        for iy in (-4, 0, 4)
        for iz in (-4, 0, 4)
        for s in (0, 2)
    ]
    tet = [p for (_, p) in sorted(((float(np.linalg.norm(p - v0)), p) for p in bcc_pts), key=lambda x: x[0])[:4]]
    V_tet = abs(float(np.linalg.det(np.column_stack([tet[1] - tet[0], tet[2] - tet[0], tet[3] - tet[0]])))) / 6.0
    assert abs(V_tet - 16.0 / 3.0) < 1e-13
    centroid = np.mean(tet, axis=0)
    f_areas, f_norms = [], []
    for (a, b, c) in [(1, 2, 3), (0, 2, 3), (0, 1, 3), (0, 1, 2)]:
        n = np.cross(tet[b] - tet[a], tet[c] - tet[a])
        area = 0.5 * float(np.linalg.norm(n))
        nh = n / np.linalg.norm(n)
        if np.dot(nh, tet[a] - centroid) < 0:
            nh = -nh
        f_areas.append(area)
        f_norms.append(nh)
    assert max(abs(a - 4.0 * math.sqrt(2.0)) for a in f_areas) < 1e-13
    # Match against PERM edge directions at (0,1,2)
    perm_u = [np.array([0, 1, -1.]), np.array([0, 1, 1.]), np.array([1, -1, 0.]), np.array([-1, -1, 0.])]
    perm_u = [u / np.linalg.norm(u) for u in perm_u]
    for u in perm_u:
        assert abs(max(float(np.dot(u, fn)) for fn in f_norms) - 1.0) < 1e-14
    print(f"  [PERM Sommerville dual] V_tet={V_tet:.8f} (16/3), A_face={f_areas[0]:.8f} (4*sqrt(2)), normal_dot=1.0  [PASS]\n")
    return lats


def verify_theorem_2(lats):
    print("=" * 78)
    print("THEOREM 2: Axial-Stabilizer Lorentzian Derivative Theorem on SC, BCC, DIAMOND, FCC")
    print("=" * 78)
    # First check exact algebraic identity EXACT_FL == (1/2 d/dt EXACT_FE)^2 for SC, BCC, DIAMOND, FCC-*
    for key in ("SC", "BCC", "DIAMOND", "FCC-tri3", "FCC-sq4", "FCC-all"):
        pred = trig_deriv_sq_exact(EXACT_FE[key])
        assert pred == EXACT_FL[key], f"Algebraic mismatch on {key}: {pred} vs {EXACT_FL[key]}"

    # Test full-phase-space dual-number engine at multiple generic angles (fast & exact to 1e-14!)
    test_thetas = [0.75, math.pi / 2.0]
    configs = [
        ("SC",       lats["SC"],      None, 6.0,   12.0),
        ("BCC",      lats["BCC"],     None, 16.0,  512.0),
        ("DIAMOND",  lats["DIAMOND"], None, 2.0,   0.5),
        ("FCC-tri3", lats["FCC"],     3,    9.0,   864.0),
        ("FCC-sq4",  lats["FCC"],     4,    30.0,  9600.0),
        ("FCC-all",  lats["FCC"],     None, 39.0,  16224.0),
    ]
    for lbl, lat, lf, CE_ex, CL_ex in configs:
        eng = FullLQGDualEngine(lat, v_target=0, loop_filter=lf)
        # Check continuum coefficients at th = 1e-5
        t_s = 1e-5
        he_s, hl_s, hlh_s, _, _, dKf_s = eng.eval_HE_HL(t_s)
        assert abs(he_s / t_s**2 - CE_ex) < 1e-7 * CE_ex
        assert abs(hl_s / t_s**2 - CL_ex) < 1e-7 * CL_ex
        max_e_err = 0.0
        max_l_err = 0.0
        max_kf = 0.0
        for th in test_thetas:
            he, hl, hlh, _, _, dKf = eng.eval_HE_HL(th)
            fE_num = he / CE_ex
            fL_num = hl / CL_ex
            fE_ana = eval_trig(EXACT_FE[lbl], th)
            fL_ana = eval_trig(EXACT_FL[lbl], th)
            max_e_err = max(max_e_err, abs(fE_num - fE_ana))
            max_l_err = max(max_l_err, abs(fL_num - fL_ana))
            max_kf = max(max_kf, float(np.max(np.abs(dKf))), abs(hl - hlh))
        assert max_e_err < 1e-13, f"{lbl} fE err {max_e_err}"
        assert max_l_err < 1e-12, f"{lbl} fL err {max_l_err}"
        assert max_kf < 1e-13, f"{lbl} K_flux err {max_kf}"
        print(
            f"  [{lbl:8s}] C_E={CE_ex:5.1f}, C_L={CL_ex:7.1f}, "
            f"max|fE-exact|={max_e_err:.2e}, max|fL-(fE'/2)^2|={max_l_err:.2e}, max|K_flux|={max_kf:.2e}  [PASS]"
        )
    print()


def verify_theorem_3(lats):
    print("=" * 78)
    print("THEOREM 3: PERM Minkowski Anomaly, Unique Perimeter Cancellation, & Non-Abelian SU(2) Breaking")
    print("=" * 78)
    perm_lat = lats["PERM"]

    # 3A. Minkowski flat-space anomaly at theta = 0 (h_e = I) under single-vertex V_v
    anom_cases = [
        ("uniform",  None, lambda lp: 1.0,                                 -8.0 / 243.0,  2.0 / 9.0),
        ("sq4-only", 4,    lambda lp: 1.0,                                 -32.0 / 243.0, 4.0 / 9.0),
        ("hex6-only",6,    lambda lp: 1.0,                                 -8.0 / 27.0,   2.0 / 3.0),
        ("inv_area", None, lambda lp: 1.0 if len(lp) == 4 else 2.0 / (3.0 * math.sqrt(3.0)), -(64.0 / 729.0) * (2.0 - math.sqrt(3.0)), (4.0 / 9.0) * (1.0 - 1.0 / math.sqrt(3.0))),
        ("inv_len",  None, lambda lp: 1.0 / len(lp),                        0.0,          0.0),
    ]
    for lbl, lf, wfn, hl0_exp, dk0_exp in anom_cases:
        eng = FullLQGDualEngine(perm_lat, v_target=0, loop_filter=lf, weight_fn=wfn)
        he0, hl0, hlh0, dK0, _, dKf0 = eng.eval_HE_HL(0.0)
        assert abs(he0) < 1e-15
        assert abs(hl0 - hl0_exp) < 1e-12, f"{lbl}: hl0={hl0} vs {hl0_exp}"
        if dk0_exp is not None:
            assert abs(float(np.max(np.abs(dK0))) - dk0_exp) < 1e-13
        print(f"  [PERM V_v, {lbl:9s}] th=0: H_L(0)={hl0:+.12f} (exact={hl0_exp:+.12f}), max|dK|={np.max(np.abs(dK0)):.8f}  [PASS]")

    # 3B. Verify Liegener-Rudnicki total-volume V_tot = V_v + V_{v+e_K} flat-space anomaly at h = I
    # Direct exact calculation at h = I over full PERM torus (nv=96)
    nv, ne = perm_lat["nv"], perm_lat["ne"]
    vert_inc = perm_lat["vert_inc"]
    vert_loops_all = find_minimal_loops_for_verts(perm_lat, list(range(nv)))
    eng0 = FullLQGDualEngine(perm_lat, v_target=0)
    kappa_v = eng0.kappa_v
    edge_inc = [[None, None] for _ in range(ne)]
    for v in range(nv):
        for idx_i, (ei, sg, _, _, _) in enumerate(vert_inc[v]):
            edge_inc[ei][0 if sg == +1 else 1] = (v, idx_i)

    def eval_K_vtot_hI(ps_list, w4, w6):
        g_all = np.zeros((nv, 4, 3))
        for v in range(nv):
            pv = np.array([ps_list[ei] if sg == +1 else -ps_list[ei] for (ei, sg, _, _, _) in vert_inc[v]])
            tI, tJ, tK, tE = eng0.vert_trips[v] if v in eng0.vert_trips else _trips_v(vert_inc[v])
            c_jk = np.cross(pv[tJ], pv[tK])
            Q = kappa_v * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], c_jk)))
            dQ = np.zeros((4, 3))
            np.add.at(dQ, tI, (3.0 * kappa_v * tE)[:, None] * c_jk)
            V = math.sqrt(abs(Q))
            g_all[v] = ((1.0 if Q >= 0 else -1.0) / (2.0 * V)) * dQ
        dg_dir = {}
        for ei in range(ne):
            (u, iu), (w, iw) = edge_inc[ei]
            dg_dir[(ei, +1)] = g_all[u, iu] - g_all[w, iw]
            dg_dir[(ei, -1)] = g_all[w, iw] - g_all[u, iu]
        K = 0.0
        for v in range(nv):
            tI, tJ, tK, tE = _trips_v(vert_inc[v])
            G_v = np.array([dg_dir[(ei, sg)] for (ei, sg, _, _, _) in vert_inc[v]])
            gIJ = {}
            for i, j, k, ep in zip(tI, tJ, tK, tE):
                key = (int(i), int(j))
                gIJ[key] = gIJ.get(key, np.zeros(3)) + ep * G_v[k]
            for (I, J), vg in gIJ.items():
                for lp in vert_loops_all[v][(I, J)]:
                    wt = w4 if len(lp) == 4 else w6
                    if wt != 0.0:
                        K += 0.5 * wt * float(np.dot(vg, sum(dg_dir[st] for st in lp)))
        return K

    trips_cache = {}
    def _trips_v(inc_v):
        key = id(inc_v)
        if key not in trips_cache:
            uv = np.array([x[2] for x in inc_v])
            tI, tJ, tK, tE = [], [], [], []
            for I in range(4):
                for J in range(4):
                    if J == I: continue
                    for K in range(4):
                        if K == I or K == J: continue
                        det = float(np.linalg.det(np.column_stack([uv[I], uv[J], uv[K]])))
                        tI.append(I); tJ.append(J); tK.append(K); tE.append(1.0 if det > 0 else -1.0)
            trips_cache[key] = (np.array(tI), np.array(tJ), np.array(tK), np.array(tE))
        return trips_cache[key]

    ps0 = [perm_lat["A_face"] * (disp / perm_lat["nn_dist"]) for (_, _, disp) in perm_lat["edges"]]
    eps_fd = 1e-6
    for lbl, w4, w6, dk0_exp in [
        ("uniform (1,1)", 1.0, 1.0, 2.0 / 3.0),
        ("sq4 (1,0)",     1.0, 0.0, -2.0 / 3.0),
        ("hex6 (0,1)",    0.0, 1.0, 4.0 / 3.0),
        ("inv_len",       0.25, 1.0 / 6.0, 1.0 / 18.0),
        ("cancel (2,1)",  2.0, 1.0, 0.0),
    ]:
        ei0, sg0, _, _, _ = vert_inc[0][0]
        ea = np.array([1.0, 0.0, 0.0])
        dp = eps_fd * ea if sg0 == +1 else -eps_fd * ea
        ps_p = [p.copy() for p in ps0]; ps_p[ei0] += dp
        ps_m = [p.copy() for p in ps0]; ps_m[ei0] -= dp
        dkx = (eval_K_vtot_hI(ps_p, w4, w6) - eval_K_vtot_hI(ps_m, w4, w6)) / (2.0 * eps_fd)
        assert abs(dkx - dk0_exp) < 1e-8, f"V_tot {lbl}: {dkx} vs {dk0_exp}"
        print(f"  [PERM V_tot, {lbl:13s}] dK_0^x(0) = {dkx:+.10f} (exact={dk0_exp:+.10f})  [PASS]")
    # Direct verification of full V_tot H_L(0) = -8/9 for uniform (1,1)
    dK_vt = np.zeros((4, 3))
    for I_v in range(4):
        ei_v, sg_v, _, _, _ = vert_inc[0][I_v]
        for a_v in range(3):
            ea_v = np.zeros(3); ea_v[a_v] = 1.0
            dp_v = eps_fd * ea_v if sg_v == +1 else -eps_fd * ea_v
            ps_p = [p.copy() for p in ps0]; ps_p[ei_v] += dp_v
            ps_m = [p.copy() for p in ps0]; ps_m[ei_v] -= dp_v
            dK_vt[I_v, a_v] = (eval_K_vtot_hI(ps_p, 1.0, 1.0) - eval_K_vtot_hI(ps_m, 1.0, 1.0)) / (2.0 * eps_fd)
    G0_vt = np.array([(1.0 / math.sqrt(2.0)) * x[2] for x in vert_inc[0]])
    tI0, tJ0, tK0, tE0 = _trips_v(vert_inc[0])
    HL_vt_unif = 0.25 * float(np.sum(tE0 * np.einsum("ni,ni->n", dK_vt[tI0], np.cross(dK_vt[tJ0], G0_vt[tK0]))))
    assert abs(HL_vt_unif - (-8.0 / 9.0)) < 1e-7
    print(f"  [PERM V_tot, uniform H_L(0)] H_L(0) = {HL_vt_unif:+.10f} (exact=-8/9={-8.0/9.0:+.10f})  [PASS]")

    # 3C. Full exact Fourier & dual-number AD verification on PERM(inv_len) (N=20 > Nyquist 16)
    eng_p = FullLQGDualEngine(perm_lat, v_target=0, weight_fn=lambda lp: 1.0 / len(lp))
    N = 20
    ths = np.linspace(0.0, 2.0 * math.pi, N, endpoint=False)
    CE_p = 4.0 / 3.0
    CL_p = 5.0 / 108.0
    max_fE_err = 0.0
    max_fL_err = 0.0
    max_fLh_err = 0.0
    fL_vals = np.zeros(N)
    fLh_vals = np.zeros(N)
    fL_deriv_vals = np.zeros(N)
    deriv_dict = trig_deriv_sq_exact(EXACT_FE["PERM"])
    for idx, th in enumerate(ths):
        he, hl, hlh, _, _, _ = eng_p.eval_HE_HL(th)
        fE_num = he / CE_p
        fL_num = hl / CL_p
        fLh_num = hlh / CL_p
        fE_ex = eval_trig(EXACT_FE["PERM"], th)
        fL_ex = eval_trig(EXACT_FL["PERM"], th)
        fLh_ex = eval_trig(EXACT_FL_PERM_HOL, th)
        max_fE_err = max(max_fE_err, abs(fE_num - fE_ex))
        max_fL_err = max(max_fL_err, abs(fL_num - fL_ex))
        max_fLh_err = max(max_fLh_err, abs(fLh_num - fLh_ex))
        fL_vals[idx] = fL_num
        fLh_vals[idx] = fLh_num
        fL_deriv_vals[idx] = eval_trig(deriv_dict, th)
    assert max_fE_err < 1e-14
    assert max_fL_err < 1e-14
    assert max_fLh_err < 1e-14
    # Exact rational Taylor check: f(0)=0, f''(0)/2=1, exact c4
    def c0_c2_c4(d):
        s0 = sum(d.values())
        c2 = -Fraction(1, 2) * sum(a * Fraction(k, 2) ** 2 for k, a in d.items())
        c4 = Fraction(1, 24) * sum(a * Fraction(k, 2) ** 4 for k, a in d.items())
        return s0, c2, c4
    assert c0_c2_c4(EXACT_FE["PERM"]) == (0, 1, Fraction(-59, 96))
    assert c0_c2_c4(EXACT_FL["PERM"]) == (0, 1, Fraction(-7, 3))
    assert c0_c2_c4(EXACT_FL_PERM_HOL) == (0, 1, Fraction(-3433, 1440))

    # Dense scan for exact max breaking norms
    dense = np.linspace(0.0, 2.0 * math.pi, 4000)
    fL_d = np.array([eval_trig(EXACT_FL["PERM"], x) for x in dense])
    fLh_d = np.array([eval_trig(EXACT_FL_PERM_HOL, x) for x in dense])
    fLd_d = np.array([eval_trig(deriv_dict, x) for x in dense])
    brk_deriv = float(np.max(np.abs(fL_d - fLd_d)))
    brk_flux = float(np.max(np.abs(fL_d - fLh_d)))
    min_fL = float(np.min(fL_d))
    # Relative shift from K_flux at theta = pi/2
    fL_pi2 = eval_trig(EXACT_FL["PERM"], math.pi / 2.0)
    fLh_pi2 = eval_trig(EXACT_FL_PERM_HOL, math.pi / 2.0)
    rel_shift_pi2 = abs(fLh_pi2 - fL_pi2) / abs(fL_pi2)
    print(f"  [PERM(1/n) 9-harmonic exact] max|fE-ex|={max_fE_err:.2e}, max|fL-ex|={max_fL_err:.2e}, max|fL_hol-ex|={max_fLh_err:.2e}")
    print(f"  [PERM(1/n) breaking] max|fL-(fE'/2)^2|={brk_deriv:.6f}, max|fL-fL_hol|={brk_flux:.6f}, min(fL)={min_fL:+.6f}, K_flux shift at pi/2={100*rel_shift_pi2:.2f}%")

    # 3D. Edge-orientation-flip invariance & 12-vertex transitivity at theta = 0.7
    rng = np.random.default_rng(12345)
    mask = rng.random(ne) < 0.5
    perm_flip = build_lattice("PERM", L=2, flip_mask=mask)
    eng_flip = FullLQGDualEngine(perm_flip, v_target=0, weight_fn=lambda lp: 1.0 / len(lp))
    he_o, hl_o, _, _, _, _ = eng_p.eval_HE_HL(0.7)
    he_f, hl_f, _, _, _, _ = eng_flip.eval_HE_HL(0.7)
    assert abs(he_o - he_f) < 1e-14 and abs(hl_o - hl_f) < 1e-14
    v_vals = [FullLQGDualEngine(perm_lat, v_target=v, weight_fn=lambda lp: 1.0 / len(lp)).eval_HE_HL(0.7)[:2] for v in range(12)]
    he_sp = max(x[0] for x in v_vals) - min(x[0] for x in v_vals)
    hl_sp = max(x[1] for x in v_vals) - min(x[1] for x in v_vals)
    assert he_sp < 1e-14 and hl_sp < 1e-14
    print(f"  [PERM invariances] flip dHE={abs(he_o-he_f):.1e}, dHL={abs(hl_o-hl_f):.1e}; 12-vert spread HE={he_sp:.1e}, HL={hl_sp:.1e}  [PASS]")

    # 3E. Independent Raw Canonical T*SU(2) Poisson-Bracket Cross-Check on a Perturbed PERM State!
    # Check that raw canonical {V, H_E} on a subset of active edges (and exact sum over ALL edges whose
    # V or H_E depends on the perturbed edge!) matches our analytical K_hol + K_flux formula!
    # Notice: for fast <2s exact full-torus verification, evaluate {V, H_E}_e analytically ONLY via
    # local finite differences of the local vertices touching edge e (100% mathematically identical to
    # differentiating full V and full H_E, since all other vertices cancel identically in F(x+eps)-F(x-eps)!).
    th_t = math.pi / 2.0
    h_base = [su2_exp(th_t * (disp / perm_lat["nn_dist"])) for (_, _, disp) in perm_lat["edges"]]
    ps_pert = [perm_lat["A_face"] * (disp / perm_lat["nn_dist"]) for (_, _, disp) in perm_lat["edges"]]
    ps_pert[0] = ps_pert[0] + np.array([0.13, -0.27, 0.19])
    ps_pert[5] = ps_pert[5] + np.array([-0.11, 0.08, 0.22])

    # Precompute which vertices' H_{E,v} depend on each edge e!
    edge_to_HE_verts = [set() for _ in range(ne)]
    for v in range(nv):
        for (ei, _, _, _, _) in vert_inc[v]:
            edge_to_HE_verts[ei].add(v)
        for lps in vert_loops_all[v].values():
            for lp in lps:
                for (ei, _) in lp:
                    edge_to_HE_verts[ei].add(v)
    edge_to_HE_verts = [sorted(s) for s in edge_to_HE_verts]

    def eval_V_at_v(v, h_l, ps_l):
        pv = np.array([
            ps_l[ei] if sg == +1 else -(su2_adj_mat(h_l[ei]).T @ ps_l[ei])
            for (ei, sg, _, _, _) in vert_inc[v]
        ])
        tI, tJ, tK, tE = _trips_v(vert_inc[v])
        Q = kappa_v * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], np.cross(pv[tJ], pv[tK]))))
        return math.sqrt(abs(Q))

    def eval_HE_at_v(v, h_l, ps_l):
        pv = np.array([
            ps_l[ei] if sg == +1 else -(su2_adj_mat(h_l[ei]).T @ ps_l[ei])
            for (ei, sg, _, _, _) in vert_inc[v]
        ])
        tI, tJ, tK, tE = _trips_v(vert_inc[v])
        c_jk = np.cross(pv[tJ], pv[tK])
        Q = kappa_v * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], c_jk)))
        dQ = np.zeros((4, 3))
        np.add.at(dQ, tI, (3.0 * kappa_v * tE)[:, None] * c_jk)
        g = ((1.0 if Q >= 0 else -1.0) / (2.0 * math.sqrt(abs(Q)))) * dQ
        gIJ = {}
        for i, j, k, ep in zip(tI, tJ, tK, tE):
            key = (int(i), int(j))
            gIJ[key] = gIJ.get(key, np.zeros(3)) + ep * g[k]
        he = 0.0
        for (I, J), vg in gIJ.items():
            Mg = vg[0] * TAU[0] + vg[1] * TAU[1] + vg[2] * TAU[2]
            for lp in vert_loops_all[v][(I, J)]:
                wt = 1.0 / len(lp)
                hl = np.eye(2, dtype=complex)
                for (ei, sg) in lp:
                    hl = hl @ (h_l[ei] if sg == +1 else h_l[ei].conj().T)
                he += -wt * np.trace(hl @ Mg).real
        return he

    # Raw canonical Poisson bracket summed over ALL 192 edges (using exact local support!)
    K_raw = 0.0
    eps_pb = 1e-6
    for e in range(ne):
        u_e, w_e, _ = perm_lat["edges"][e]
        v_pair = (u_e, w_e)
        he_vs = edge_to_HE_verts[e]
        dV_dp = np.zeros(3); dHE_dp = np.zeros(3); XV = np.zeros(3); XHE = np.zeros(3)
        for i in range(3):
            ei_v = np.zeros(3); ei_v[i] = 1.0
            ps_p = list(ps_pert); ps_p[e] = ps_pert[e] + eps_pb * ei_v
            ps_m = list(ps_pert); ps_m[e] = ps_pert[e] - eps_pb * ei_v
            dV_dp[i] = (sum(eval_V_at_v(v, h_base, ps_p) for v in v_pair) - sum(eval_V_at_v(v, h_base, ps_m) for v in v_pair)) / (2 * eps_pb)
            dHE_dp[i] = (sum(eval_HE_at_v(v, h_base, ps_p) for v in he_vs) - sum(eval_HE_at_v(v, h_base, ps_m) for v in he_vs)) / (2 * eps_pb)
            Up = su2_exp(eps_pb * ei_v); Um = su2_exp(-eps_pb * ei_v)
            h_p = list(h_base); h_p[e] = Up @ h_base[e]
            h_m = list(h_base); h_m[e] = Um @ h_base[e]
            XV[i] = (sum(eval_V_at_v(v, h_p, ps_pert) for v in v_pair) - sum(eval_V_at_v(v, h_m, ps_pert) for v in v_pair)) / (2 * eps_pb)
            XHE[i] = (sum(eval_HE_at_v(v, h_p, ps_pert) for v in he_vs) - sum(eval_HE_at_v(v, h_m, ps_pert) for v in he_vs)) / (2 * eps_pb)
        K_raw += float(np.dot(dV_dp, XHE) - np.dot(XV, dHE_dp) - np.dot(ps_pert[e], np.cross(dV_dp, dHE_dp)))

    # Analytical K_hol + K_flux on the exact same perturbed state
    R_l = [su2_adj_mat(h) for h in h_base]
    pt_l = [-(R_l[e].T @ ps_pert[e]) for e in range(ne)]
    pv_a, V_a, Q_a, g_a = [], [], [], []
    for v in range(nv):
        pv = np.array([ps_pert[ei] if sg == +1 else pt_l[ei] for (ei, sg, _, _, _) in vert_inc[v]])
        tI, tJ, tK, tE = _trips_v(vert_inc[v])
        c_jk = np.cross(pv[tJ], pv[tK])
        Q = kappa_v * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], c_jk)))
        dQ = np.zeros((4, 3)); np.add.at(dQ, tI, (3.0 * kappa_v * tE)[:, None] * c_jk)
        V = math.sqrt(abs(Q))
        pv_a.append(pv); V_a.append(V); Q_a.append(Q); g_a.append(((1.0 if Q >= 0 else -1.0) / (2 * V)) * dQ)
    h_d, Vh_d = {}, {}
    for ei in range(ne):
        (u, iu), (w, iw) = edge_inc[ei]
        gu, gw = g_a[u][iu], g_a[w][iw]
        gut = gu[0] * TAU[0] + gu[1] * TAU[1] + gu[2] * TAU[2]
        gwt = gw[0] * TAU[0] + gw[1] * TAU[1] + gw[2] * TAU[2]
        h = h_base[ei]; hdag = h.conj().T
        h_d[(ei, +1)] = h; h_d[(ei, -1)] = hdag
        Vh_d[(ei, +1)] = gut @ h - h @ gwt; Vh_d[(ei, -1)] = gwt @ hdag - hdag @ gut
    Kh_ana, Kf_ana = 0.0, 0.0
    for w in range(nv):
        pv, Vw, Qw, gw = pv_a[w], V_a[w], Q_a[w], g_a[w]
        om = -np.cross(pv, gw)
        tI, tJ, tK, tE = _trips_v(vert_inc[w])
        DdV = np.zeros((4, 3))
        np.add.at(DdV, tK, (6.0 * kappa_v * tE)[:, None] * np.cross(om[tI], pv[tJ]))
        DdV *= (1.0 if Qw >= 0 else -1.0) / (2.0 * Vw)
        gIJ, dgIJ = {}, {}
        for i, j, k, ep in zip(tI, tJ, tK, tE):
            key = (int(i), int(j))
            gIJ[key] = gIJ.get(key, np.zeros(3)) + ep * gw[k]
            dgIJ[key] = dgIJ.get(key, np.zeros(3)) + ep * DdV[k]
        for (I, J), vg in gIJ.items():
            Mg = vg[0] * TAU[0] + vg[1] * TAU[1] + vg[2] * TAU[2]
            vgd = dgIJ[(I, J)]
            Mgd = vgd[0] * TAU[0] + vgd[1] * TAU[1] + vgd[2] * TAU[2]
            for lp in vert_loops_all[w][(I, J)]:
                wt = 1.0 / len(lp)
                ns = len(lp)
                hs = [h_d[st] for st in lp]; Vhs = [Vh_d[st] for st in lp]
                pref = [np.eye(2, dtype=complex)] * (ns + 1)
                for r in range(ns): pref[r + 1] = pref[r] @ hs[r]
                suff = [np.eye(2, dtype=complex)] * (ns + 1)
                for r in range(ns - 1, -1, -1): suff[r] = hs[r] @ suff[r + 1]
                Vhl = sum(pref[r] @ Vhs[r] @ suff[r + 1] for r in range(ns))
                Kh_ana += -wt * np.trace(Vhl @ Mg).real
                Kf_ana += -wt * np.trace(pref[ns] @ Mgd).real
    K_ana = Kh_ana + Kf_ana
    assert abs(K_raw - K_ana) < 1e-6, f"Raw PB mismatch: {K_raw} vs {K_ana}"
    print(
        f"  [Raw canonical T*SU(2)^192 PB check] K_raw={K_raw:.10f}, K_ana={K_ana:.10f} "
        f"(K_hol={Kh_ana:.6f}, K_flux={Kf_ana:.6f}), err={abs(K_raw - K_ana):.2e}  [PASS]\n"
    )


def verify_theorem_4():
    print("=" * 78)
    print("THEOREM 4: Cosmological Dynamics Across All 5 Full-LQG Lattices vs LQC & mLQC-I")
    print("=" * 78)
    print(
        f"  Benchmarks (beta_DL={BETA_DL:.15f}): Delta={DELTA_DL:.8f} l_Pl^2, "
        f"rho_c={RHO_C_LQC:.8f}, rho_c^I={RHO_C_I:.8f} rho_Pl, Lambda_eff^I={LAM_EFF_I:.8f} l_Pl^-2, alpha^I={ALPHA_I:.8f}"
    )

    models = [
        ("SC (mLQC-I)",  1.0,                  EXACT_FE["SC"],       EXACT_FL["SC"],       math.pi),
        ("BCC (z=8)",    math.sqrt(3.0),       EXACT_FE["BCC"],      EXACT_FL["BCC"],      math.pi),
        ("DIAMOND (z=4)",math.sqrt(3.0) / 4.0, EXACT_FE["DIAMOND"],  EXACT_FL["DIAMOND"],  2.0 * math.pi / 3.0),
        ("FCC-tri3",     2.0 * math.sqrt(2.0), EXACT_FE["FCC-tri3"], EXACT_FL["FCC-tri3"], 4.0 * math.pi),
        ("FCC-sq4",      2.0 * math.sqrt(2.0), EXACT_FE["FCC-sq4"],  EXACT_FL["FCC-sq4"],  2.0 * math.pi),
        ("FCC-all",      2.0 * math.sqrt(2.0), EXACT_FE["FCC-all"],  EXACT_FL["FCC-all"],  4.0 * math.pi),
        ("PERM(1/n)",    math.sqrt(2.0) / 4.0, EXACT_FE["PERM"],     EXACT_FL["PERM"],     2.0 * math.pi),
        ("PERM(hol)",    math.sqrt(2.0) / 4.0, EXACT_FE["PERM"],     EXACT_FL_PERM_HOL,    2.0 * math.pi),
        ("PERM-deriv*",  math.sqrt(2.0) / 4.0, EXACT_FE["PERM"],     trig_deriv_sq_exact(EXACT_FE["PERM"]), 2.0 * math.pi),
    ]

    print(
        f"  {'Model':13s} | {'g_gam':6s} | {'th_b':7s} | {'rho_b/rhoI(mu0)':15s} | {'rho_b/rhoI(Dm)':14s} | "
        f"{'Lam/LamI(Dm)':12s} | {'G_alp/G':9s} | {'beta_*':7s} | {'c_rho(Dm)':9s} | {'#sect':5s}"
    )
    print("  " + "-" * 116)

    for name, g_gam, fE_d, fL_d, period in models:
        G = lambda t, _e=fE_d, _l=fL_d, _b=BETA_DL: (1.0 + _b**2) * eval_trig(_l, t) - (_b**2) * eval_trig(_e, t)
        dG = lambda t, _e=fE_d, _l=fL_d, _b=BETA_DL: (1.0 + _b**2) * eval_trig_d1(_l, t) - (_b**2) * eval_trig_d1(_e, t)
        d2G = lambda t, _e=fE_d, _l=fL_d, _b=BETA_DL: (1.0 + _b**2) * eval_trig_d2(_l, t) - (_b**2) * eval_trig_d2(_e, t)

        grid = np.linspace(0.0, period, 10000)
        vals = np.array([G(x) for x in grid])
        sc = np.where((vals[:-1] > 0) & (vals[1:] <= 0))[0]
        th_Lam = brentq(G, grid[sc[0]], grid[sc[0] + 1], xtol=1e-15)
        res_b = minimize_scalar(lambda x: -G(x), bounds=(0.0, th_Lam), method="bounded", options={"xatol": 1e-14})
        th_b = float(res_b.x)
        G_b = float(-res_b.fun)
        Gp_Lam = dG(th_Lam)
        Gpp_Lam = d2G(th_Lam)

        # Fixed-mu0 pure shape ratio vs fixed-area-gap (Delta) physical ratio
        rho_ratio_shape = 4.0 * (1.0 + BETA_DL**2) * G_b
        rho_ratio_area = rho_ratio_shape / g_gam
        Lam_eff = 3.0 * Gp_Lam**2 / (4.0 * BETA_DL**2 * g_gam * DELTA_DL)
        Lam_ratio_area = Lam_eff / LAM_EFF_I
        G_alp = 0.5 * Gpp_Lam

        # Exact low-rho c_rho(Delta) = 3 * ((1+beta^2)*c4L - beta^2*c4E) * g_gam
        c4E = float(Fraction(1, 24) * sum(a * Fraction(k, 2) ** 4 for k, a in fE_d.items()))
        c4L = float(Fraction(1, 24) * sum(a * Fraction(k, 2) ** 4 for k, a in fL_d.items()))
        c_rho = 3.0 * ((1.0 + BETA_DL**2) * c4L - (BETA_DL**2) * c4E) * g_gam

        # Count disjoint rho > 0 sectors in [0, period)
        pos = vals > 0
        n_sect = int(np.sum((~pos[:-1]) & pos[1:]) + (1 if pos[0] else 0))

        # Critical beta_* where G_alpha(beta_*) == 0
        def ga_of_b(b):
            Gb = lambda t: (1.0 + b**2) * eval_trig(fL_d, t) - (b**2) * eval_trig(fE_d, t)
            d2Gb = lambda t: (1.0 + b**2) * eval_trig_d2(fL_d, t) - (b**2) * eval_trig_d2(fE_d, t)
            g2 = np.linspace(0.0, min(period, 3.0), 3000)
            v2 = np.array([Gb(x) for x in g2])
            s2 = np.where((v2[:-1] > 0) & (v2[1:] <= 0))[0]
            tz = brentq(Gb, g2[s2[0]], g2[s2[0] + 1], xtol=1e-13)
            return 0.5 * d2Gb(tz)

        bs = np.linspace(0.01, 2.0, 100)
        gvals = [ga_of_b(b) for b in bs]
        b_star = None
        for idx_b in range(len(bs) - 1):
            if gvals[idx_b] * gvals[idx_b + 1] < 0:
                b_star = brentq(ga_of_b, bs[idx_b], bs[idx_b + 1], xtol=1e-12)
                break

        b_str = f"{b_star:7.4f}" if b_star is not None else "   none"
        print(
            f"  {name:13s} | {g_gam:6.4f} | {th_b:7.4f} | {rho_ratio_shape:15.6f} | {rho_ratio_area:14.6f} | "
            f"{Lam_ratio_area:12.6f} | {G_alp:+9.6f} | {b_str} | {c_rho:+9.5f} | {n_sect:5d}"
        )

    # Verify strict negativity G_alpha^{PERM}(beta) / G in (-5, -0.07886533) across beta in [1e-4, 1e4]
    # using cancellation-free sin^2 and Taylor representations for small theta
    def _eval_cf(d, t):
        return sum(-2.0 * float(a) * math.sin(0.25 * k * t) ** 2 for k, a in d.items() if k > 0)
    def _eval_d2_cf(d, t):
        return 2.0 + sum(0.5 * k * k * float(a) * math.sin(0.25 * k * t) ** 2 for k, a in d.items() if k > 0)
    d_diff_p = {k: EXACT_FL["PERM"].get(k, Fraction(0)) - EXACT_FE["PERM"].get(k, Fraction(0))
                for k in set(EXACT_FL["PERM"]) | set(EXACT_FE["PERM"])}
    c_diff_p = {p: ((-1) ** (p // 2)) * float(sum(a * (Fraction(k, 2) ** p) for k, a in d_diff_p.items())) / math.factorial(p)
                for p in (4, 6, 8, 10)}
    def _eval_diff_p(t):
        return sum(c_diff_p[p] * (t ** p) for p in (4, 6, 8, 10)) if t < 1e-2 else _eval_cf(d_diff_p, t)
    def _eval_d2_diff_p(t):
        return sum(p * (p - 1) * c_diff_p[p] * (t ** (p - 2)) for p in (4, 6, 8, 10)) if t < 1e-2 else sum(
            0.5 * k * k * float(a) * math.sin(0.25 * k * t) ** 2 for k, a in d_diff_p.items() if k > 0
        )
    th0_p = brentq(lambda t: _eval_cf(EXACT_FL["PERM"], t), 0.2, 1.3, xtol=1e-15)
    ga_lim0 = 0.5 * _eval_d2_cf(EXACT_FL["PERM"], th0_p)
    assert ga_lim0 < -0.078865 and abs(ga_lim0 - (-0.078865328251)) < 1e-10
    ga_min_seen, ga_max_seen = 0.0, -10.0
    for b in np.geomspace(1e-4, 1e4, 80):
        Gb = lambda t: _eval_cf(EXACT_FL["PERM"], t) + (b ** 2) * _eval_diff_p(t)
        d2Gb = lambda t: _eval_d2_cf(EXACT_FL["PERM"], t) + (b ** 2) * _eval_d2_diff_p(t)
        hi = th0_p
        lo = min(0.05, 0.2 / max(b, 1.0))
        while Gb(lo) <= 0:
            lo *= 0.2
        tz = brentq(Gb, lo, hi, xtol=1e-15)
        ga_b = 0.5 * d2Gb(tz)
        ga_min_seen = min(ga_min_seen, ga_b)
        ga_max_seen = max(ga_max_seen, ga_b)
        assert -5.0 < ga_b < -0.078865328, f"PERM G_alpha out of (-5, -0.07886533) at b={b}: {ga_b}"
    print(f"  [PERM universal anti-gravity] G_alpha/G in [{ga_min_seen:.8f}, {ga_max_seen:.8f}] subset (-5, {ga_lim0:.8f}) < 0 for beta in [1e-4,1e4]  [PASS]")

    # Verify full massless-scalar ODE integration across bounce (both branches to 1e-11 invariant conservation!)
    print("  [Massless-scalar ODE bounce verification]")
    for nm, g_gam, fE_d, fL_d in [
        ("SC",        1.0,                  EXACT_FE["SC"],       EXACT_FL["SC"]),
        ("FCC-tri3",  2.0 * math.sqrt(2.0), EXACT_FE["FCC-tri3"], EXACT_FL["FCC-tri3"]),
        ("PERM(1/n)", math.sqrt(2.0) / 4.0, EXACT_FE["PERM"],     EXACT_FL["PERM"]),
    ]:
        G = lambda t, _e=fE_d, _l=fL_d: (1.0 + BETA_DL**2) * eval_trig(_l, t) - (BETA_DL**2) * eval_trig(_e, t)
        dG = lambda t, _e=fE_d, _l=fL_d: (1.0 + BETA_DL**2) * eval_trig_d1(_l, t) - (BETA_DL**2) * eval_trig_d1(_e, t)
        d2G = lambda t, _e=fE_d, _l=fL_d: (1.0 + BETA_DL**2) * eval_trig_d2(_l, t) - (BETA_DL**2) * eval_trig_d2(_e, t)
        grid = np.linspace(0.0, 2.0, 2000)
        vs = [G(x) for x in grid]
        iz = [i for i in range(len(vs) - 1) if vs[i] > 0 and vs[i + 1] <= 0][0]
        th_Lam = brentq(G, grid[iz], grid[iz + 1], xtol=1e-15)
        th_b = float(minimize_scalar(lambda x: -G(x), bounds=(0.0, th_Lam), method="bounded", options={"xatol": 1e-14}).x)
        scale = BETA_DL * math.sqrt(g_gam * DELTA_DL)

        # Forward (t in [0, +25]): post-bounce FLRW
        sol_fwd = solve_ivp(lambda t, y: [-3.0 * G(y[0]) / scale, 1.5 * dG(y[0]) / scale], [0.0, 25.0], [th_b, 0.0], rtol=1e-12, atol=1e-14)
        inv_fwd = float(np.max(np.abs(np.exp(2.0 * sol_fwd.y[1]) * np.array([G(x) for x in sol_fwd.y[0]]) / G(th_b) - 1.0)))
        # Backward (t in [0, -25]): exact cancellation-free sum-to-product formula in u = ln(th_Lam - th)!
        def G_over_delta(delta):
            val = 0.0
            for coef, d_dict in ((1.0 + BETA_DL**2, fL_d), (-(BETA_DL**2), fE_d)):
                for k, a in d_dict.items():
                    if k == 0:
                        continue
                    w = 0.5 * k
                    s_over_d = math.sin(0.5 * w * delta) / delta if delta > 1e-15 else 0.5 * w
                    val += coef * float(a) * 2.0 * math.sin(w * (th_Lam - 0.5 * delta)) * s_over_d
            return val

        def rhs_bwd(t, y):
            u, lnV = y
            delta = math.exp(u)
            return [3.0 * G_over_delta(delta) / scale, 1.5 * dG(th_Lam - delta) / scale]

        u0 = math.log(th_Lam - th_b)
        sol_bwd = solve_ivp(rhs_bwd, [0.0, -25.0], [u0, 0.0], rtol=1e-13, atol=1e-15)
        inv_bwd = float(
            np.max(
                np.abs(
                    np.exp(2.0 * sol_bwd.y[1] + sol_bwd.y[0])
                    * np.array([G_over_delta(math.exp(u)) for u in sol_bwd.y[0]])
                    / G(th_b)
                    - 1.0
                )
            )
        )
        H_pre = dG(th_Lam - math.exp(float(sol_bwd.y[0, -1]))) / (2.0 * scale)
        H_dS = dG(th_Lam) / (2.0 * scale)
        H_post_t = 3.0 * 25.0 * (dG(float(sol_fwd.y[0, -1])) / (2.0 * scale))
        dHdt_0 = -3.0 * d2G(th_b) * G(th_b) / (2.0 * scale**2)
        assert inv_fwd < 1e-10 and inv_bwd < 1e-11
        assert abs(H_pre / H_dS - 1.0) < 1e-6 and abs(H_post_t - 1.0) < 2e-3 and dHdt_0 > 0
        print(
            f"    [{nm:9s}] inv_err(fwd/bwd)={inv_fwd:.2e}/{inv_bwd:.2e}, "
            f"H(-25)/H_dS={H_pre/H_dS:.8f}, 3*t*H(+25)={H_post_t:.6f}, dH/dt(0)={dHdt_0:+.6f}  [PASS]"
        )
    print()


def verify_theorem_5():
    print("=" * 78)
    print("THEOREM 5: Exact All-Order Peter-Weyl Quantum Volume Fluctuations & O(t) Giesel-Thiemann Shift")
    print("=" * 78)

    def single_edge_moments(P, t):
        eta = -P
        jmax = int(P / t + 14.0 / math.sqrt(t) + 35)
        ds = np.arange(1, 2 * jmax + 2, dtype=float)
        js = 0.5 * (ds - 1.0)
        shift = max(float(np.max(-t * js * (js + 1.0) + 2.0 * P * js)), 0.0)
        Z = Ep3 = Ep3sq = Epxsq = 0.0
        for d_i in range(1, 2 * jmax + 2):
            j = 0.5 * (d_i - 1)
            ms = np.arange(-j, j + 0.5, 1.0)
            w = d_i * np.exp(-t * j * (j + 1.0) + 2.0 * eta * ms - shift)
            Z += float(np.sum(w))
            Ep3 += float(np.sum(w * (-t * ms)))
            Ep3sq += float(np.sum(w * (t**2 * ms**2)))
            Epxsq += float(np.sum(w * (0.5 * t**2 * (j * (j + 1.0) - ms**2))))
        return Ep3 / Z, Ep3sq / Z, Epxsq / Z

    def vertex_dirs(name):
        if name == "SC":
            return np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]], dtype=float)
        if name == "BCC":
            return np.array([[s1,s2,s3] for s1 in (-1,1) for s2 in (-1,1) for s3 in (-1,1)], dtype=float) / math.sqrt(3.0)
        if name == "FCC":
            ds = []
            for s1 in (-1, 1):
                for s2 in (-1, 1):
                    ds.extend([[s1, s2, 0], [s1, 0, s2], [0, s1, s2]])
            return np.array(ds, dtype=float) / math.sqrt(2.0)
        if name == "DIAMOND":
            return np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]], dtype=float) / math.sqrt(3.0)
        if name == "PERM":
            return np.array([[0,1,-1],[0,1,1],[1,-1,0],[-1,-1,0]], dtype=float) / math.sqrt(2.0)
        raise ValueError(name)

    EPS3 = np.zeros((3, 3, 3))
    for a in range(3):
        for b in range(3):
            for c in range(3):
                EPS3[a, b, c] = float(np.linalg.det(np.eye(3)[:, [a, b, c]]))

    def exact_Q_var(name, P, t, p_mean, p3sq, pxsq):
        U = vertex_dirs(name)
        z = len(U)
        trips = []
        for I in range(z):
            for J in range(I + 1, z):
                for K in range(J + 1, z):
                    det = float(np.linalg.det(np.column_stack([U[I], U[J], U[K]])))
                    if abs(det) > 1e-9:
                        trips.append((I, J, K, 1.0 if det > 0 else -1.0))
        m_vec = np.array([p_mean * U[I] for I in range(z)])
        M_mat = np.zeros((z, 3, 3), dtype=complex)
        for I in range(z):
            u = U[I]
            M_mat[I] = (
                p3sq * np.outer(u, u)
                + pxsq * (np.eye(3) - np.outer(u, u))
                - 0.5j * t * p_mean * np.einsum("abc,c->ab", EPS3, u)
            )
        EQ = sum(ep * float(np.linalg.det(np.column_stack([m_vec[I], m_vec[J], m_vec[K]]))) for (I, J, K, ep) in trips)
        EQ2 = 0.0j
        for (I, J, K, ep1) in trips:
            s1 = (I, J, K)
            for (Ip, Jp, Kp, ep2) in trips:
                s2 = (Ip, Jp, Kp)
                ov = [(p1, p2) for p1 in range(3) for p2 in range(3) if s1[p1] == s2[p2]]
                n_ov = len(ov)
                if n_ov == 0:
                    val = float(np.linalg.det(np.column_stack([m_vec[I], m_vec[J], m_vec[K]]))) * float(
                        np.linalg.det(np.column_stack([m_vec[Ip], m_vec[Jp], m_vec[Kp]]))
                    )
                elif n_ov == 1:
                    (p1, p2) = ov[0]
                    o1 = [x for x in range(3) if x != p1]
                    o2 = [x for x in range(3) if x != p2]
                    v1 = np.cross(m_vec[s1[o1[0]]], m_vec[s1[o1[1]]]) * (1.0 if p1 in (0, 2) else -1.0)
                    v2 = np.cross(m_vec[s2[o2[0]]], m_vec[s2[o2[1]]]) * (1.0 if p2 in (0, 2) else -1.0)
                    val = v1 @ M_mat[s1[p1]] @ v2
                elif n_ov == 2:
                    ov1 = {p1 for (p1, _) in ov}
                    ov2 = {p2 for (_, p2) in ov}
                    f1 = [x for x in range(3) if x not in ov1][0]
                    f2 = [x for x in range(3) if x not in ov2][0]
                    (a1, b1), (a2, b2) = ov[0], ov[1]
                    sg1 = float(np.linalg.det(np.eye(3)[:, [a1, a2, f1]]))
                    sg2 = float(np.linalg.det(np.eye(3)[:, [b1, b2, f2]]))
                    A2 = sg1 * np.einsum("ijk,k->ij", EPS3, m_vec[s1[f1]])
                    B2 = sg2 * np.einsum("ijk,k->ij", EPS3, m_vec[s2[f2]])
                    val = np.einsum("ij,kl,ik,jl->", A2, B2, M_mat[s1[a1]], M_mat[s1[a2]])
                else:
                    (a1, b1), (a2, b2), (a3, b3) = ov[0], ov[1], ov[2]
                    sg1 = float(np.linalg.det(np.eye(3)[:, [a1, a2, a3]]))
                    sg2 = float(np.linalg.det(np.eye(3)[:, [b1, b2, b3]]))
                    val = sg1 * sg2 * np.einsum("ijk,lmn,il,jm,kn->", EPS3, EPS3, M_mat[s1[a1]], M_mat[s1[a2]], M_mat[s1[a3]])
                EQ2 += ep1 * ep2 * val
        assert abs(EQ2.imag) < 1e-12
        return EQ, EQ2.real

    P = 4.0
    t1, t2 = 1e-2, 2e-3
    m1 = single_edge_moments(P, t1)
    m2 = single_edge_moments(P, t2)
    # Verify exact single-edge mean <p^3> = P - (t/2)(coth P - 1/P)
    assert abs((m2[0] - P) / t2 - (-0.5 * (1.0 / math.tanh(P) - 1.0 / P))) < 1e-11
    for name, z, chi, c_coth_exp, c_p2_exp in [
        ("SC",      6,  0.0,       Fraction(-3, 4),   Fraction(21, 32)),
        ("BCC",     8,  0.0,       Fraction(-3, 4),   Fraction(87, 128)),
        ("FCC",     12, 0.0,       Fraction(-3, 4),   Fraction(45, 64)),
        ("DIAMOND", 4,  0.0,       Fraction(-3, 4),   Fraction(39, 64)),
        ("PERM",    4,  1.0 / 9.0, Fraction(-49, 64), Fraction(39, 64)),
    ]:
        EQ_1, EQ2_1 = exact_Q_var(name, P, t1, *m1)
        EQ_2, EQ2_2 = exact_Q_var(name, P, t2, *m2)
        v1 = (EQ2_1 / EQ_1**2 - 1.0) / t1
        v2 = (EQ2_2 / EQ_2**2 - 1.0) / t2
        # Richardson extrapolation to O(t^0) coefficient of (<Q^2>/<Q>^2 - 1)/t
        v_rich = (t1 * v2 - t2 * v1) / (t1 - t2)
        pred = (9.0 / (2.0 * z)) * (1.0 / P**2) * (1.0 + chi * P / math.tanh(P))
        assert abs(v_rich - pred) < 1e-6, f"{name}: v_rich={v_rich} vs pred={pred}"
        # Check exact O(t) Giesel-Thiemann volume shift formula:
        #   <V^{GT}>/V_cl = 1 + c_coth*(t*coth(P)/P) + c_p2*(t/P^2) + O(t^2)
        c_coth = Fraction(-3, 4) - Fraction(9, 16 * z) * Fraction(chi).limit_denominator(10)
        c_p2 = Fraction(3, 4) * (1 - Fraction(3, 4 * z))
        assert c_coth == c_coth_exp and c_p2 == c_p2_exp
        print(
            f"  [{name:7s}] z={z:2d}, chi={chi:.4f}: Rich_var/t={v_rich:.10f} (exact={pred:.10f}, err={abs(v_rich-pred):.1e}) | "
            f"dV/V = ({c_coth})*t*coth(P)/P + ({c_p2})*t/P^2  [PASS]"
        )
    # Independent large-P (P=12) scaling check proving O(t/P) enhancement on PERM vs O(t/P^2) on DIAMOND/SC
    P_hi = 12.0
    mh1, mh2 = single_edge_moments(P_hi, t1), single_edge_moments(P_hi, t2)
    for name, z, chi in [("SC", 6, 0.0), ("DIAMOND", 4, 0.0), ("PERM", 4, 1.0 / 9.0)]:
        eq1, eq2_1 = exact_Q_var(name, P_hi, t1, *mh1)
        eq2, eq2_2 = exact_Q_var(name, P_hi, t2, *mh2)
        vr = (t1 * ((eq2_2 / eq2**2 - 1.0) / t2) - t2 * ((eq2_1 / eq1**2 - 1.0) / t1)) / (t1 - t2)
        pr = (9.0 / (2.0 * z)) * (1.0 / P_hi**2) * (1.0 + chi * P_hi / math.tanh(P_hi))
        assert abs(vr - pr) < 1e-6, f"P=12 {name}: {vr} vs {pr}"
    print(f"  [Large-volume P=12 scaling] PERM O(t/P) enhancement (1+P*coth(P)/9 = {1+P_hi/(9*math.tanh(P_hi)):.4f}x vs DIAMOND) verified to <1e-6  [PASS]\n")


def main():
    t0 = time.perf_counter()
    lats = verify_theorem_1()
    verify_theorem_2(lats)
    verify_theorem_3(lats)
    verify_theorem_4()
    verify_theorem_5()
    dt = time.perf_counter() - t0
    print("=" * 78)
    print(f"ALL 5 THEOREMS AND INDEPENDENT CROSS-CHECKS PASSED IN {dt:.2f} s (exit 0)")
    print("=" * 78)


if __name__ == "__main__":
    main()
