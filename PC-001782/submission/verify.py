#!/usr/bin/env python3
"""
Independent verification script for PC-001782 (PC-1782), revised for Issue #11671:
Dynamical derivation of loop quantum cosmology from full loop quantum gravity
across a four-lattice representative suite of cubic-symmetry, vertex- and
edge-transitive, uniform-edge-length, exact 1-face-per-edge Voronoi-dual flat 3D
spin-network lattices (SC z=6, FCC z=12, PYRO z=6, PERM z=4), together with the
3D Voronoi exclusion audit of 8-valent BCC and 4-valent DIAMOND.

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
from scipy.spatial import ConvexHull, HalfspaceIntersection

# ==============================================================================
# Fundamental SU(2) generators tau_j = -i/2 sigma_j and LQC/mLQC-I benchmarks
# ==============================================================================
SIGMA = [
    np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex),
    np.array([[0.0, -1.0j], [1.0j, 0.0]], dtype=complex),
    np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex),
]
TAU = np.array([-0.5j * s for s in SIGMA])  # shape (3, 2, 2)

# Domagala-Lewandowski / Meissner Barbero-Immirzi parameter and standard LQC
# area gap Delta = 4*sqrt(3)*pi*beta*l_Pl^2 (matching Li-Singh-Wang arXiv:2105.14067)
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
# Exact 3D Polyhedron & Voronoi Cell Auditor (HalfspaceIntersection + ConvexHull)
# ==============================================================================
def polyhedron_from_bisectors(p0, neighbor_pts):
    """
    Construct the exact 3D convex polyhedron bounded by the perpendicular bisector
    planes of segments [p0, q] for q in neighbor_pts. Returns exact volume,
    vertex coordinates, and list of active polygonal faces:
      (neighbor_idx, n_sides, area, outward_normal, face_centroid, edge_len).
    """
    vecs = np.asarray(neighbor_pts, dtype=float) - p0
    lens = np.linalg.norm(vecs, axis=1)
    normals = vecs / lens[:, None]
    offsets = np.sum(normals * (p0 + 0.5 * vecs), axis=1)
    hs = np.hstack([normals, -offsets[:, None]])
    hsi = HalfspaceIntersection(hs, p0)
    verts = hsi.intersections
    vol = float(ConvexHull(verts).volume)

    faces = []
    for i in range(len(normals)):
        n = normals[i]
        d = offsets[i]
        on = np.where(np.abs(verts @ n - d) < 1e-9)[0]
        if len(on) < 3:
            continue
        fpts = verts[on]
        u = fpts[1] - fpts[0]
        u = u / np.linalg.norm(u)
        v = np.cross(n, u)
        c0 = fpts.mean(axis=0)
        rel = fpts - c0
        order = np.argsort(np.arctan2(rel @ v, rel @ u))
        fpts = fpts[order]
        area = 0.0
        centroid = np.zeros(3)
        for k in range(1, len(fpts) - 1):
            tri_a = 0.5 * float(np.linalg.norm(np.cross(fpts[k] - fpts[0], fpts[k + 1] - fpts[0])))
            tri_c = (fpts[0] + fpts[k] + fpts[k + 1]) / 3.0
            area += tri_a
            centroid += tri_a * tri_c
        if area > 1e-10:
            centroid /= area
            faces.append((i, len(fpts), area, n, centroid, float(lens[i])))
    return vol, verts, faces


def audit_voronoi_geometry(a1, a2, a3, basis, max_shell=2, n_shells_vor=4):
    """
    Independently compute BOTH the nearest-neighbor-only bisector polyhedron AND
    the true multi-shell 3D Voronoi cell around basis[0].
    """
    A = np.column_stack([a1, a2, a3])
    V_cell = abs(float(np.linalg.det(A))) / len(basis)
    p0 = np.asarray(basis[0], dtype=float)
    pts = []
    for i in range(-max_shell, max_shell + 1):
        for j in range(-max_shell, max_shell + 1):
            for k in range(-max_shell, max_shell + 1):
                for b in basis:
                    p = i * a1 + j * a2 + k * a3 + b
                    if np.linalg.norm(p - p0) > 1e-9:
                        pts.append(p)
    pts = np.asarray(pts, dtype=float)
    dists = np.linalg.norm(pts - p0, axis=1)
    ord_d = np.argsort(dists)
    pts, dists = pts[ord_d], dists[ord_d]

    shells = []
    for d, p in zip(dists, pts):
        if not shells or abs(d - shells[-1][0]) > 1e-6:
            shells.append((float(d), [p]))
        else:
            shells[-1][1].append(p)

    nn_dist, nn_pts = shells[0]
    vol_nn, verts_nn, faces_nn = polyhedron_from_bisectors(p0, np.asarray(nn_pts))

    vor_pts = np.vstack([np.asarray(s[1]) for s in shells[:n_shells_vor]])
    vol_vor, verts_vor, faces_vor = polyhedron_from_bisectors(p0, vor_pts)

    # Exact single-cell centroid divergence theorem: sum_f A_f (x_bar_f - p0) n_f^T == V_cell I_3
    # Exact pyramid volume sum: (1/6) sum_f l_f A_f == V_cell
    div_tensor = np.zeros((3, 3))
    pyr_vol = 0.0
    for (_, _, area, n, cent, lf) in faces_vor:
        div_tensor += area * np.outer(cent - p0, n)
        pyr_vol += (lf * area) / 6.0
    div_err = float(np.max(np.abs(div_tensor - V_cell * np.eye(3))))
    pyr_err = abs(pyr_vol - V_cell)

    return {
        "V_cell": V_cell,
        "nn_dist": nn_dist,
        "z_nn": len(nn_pts),
        "vol_nn": vol_nn,
        "n_faces_nn": len(faces_nn),
        "faces_nn": faces_nn,
        "vol_vor": vol_vor,
        "n_verts_vor": len(verts_vor),
        "n_faces_vor": len(faces_vor),
        "faces_vor": faces_vor,
        "div_err": div_err,
        "pyr_err": pyr_err,
    }


def lattice_spec(name):
    """Crystallographic Bravais vectors and basis sites for all audited lattices."""
    if name == "SC":
        return np.eye(3)[0], np.eye(3)[1], np.eye(3)[2], [np.zeros(3)], 2
    if name == "FCC":
        return (
            np.array([0.0, 0.5, 0.5]),
            np.array([0.5, 0.0, 0.5]),
            np.array([0.5, 0.5, 0.0]),
            [np.zeros(3)],
            2,
        )
    if name == "PYRO":
        # Pyrochlore graph (1-skeleton of the quarter cubic honeycomb), 4-site FCC basis
        return (
            np.array([0.0, 0.5, 0.5]),
            np.array([0.5, 0.0, 0.5]),
            np.array([0.5, 0.5, 0.0]),
            [
                np.array([0.0, 0.0, 0.0]),
                np.array([0.0, 0.25, 0.25]),
                np.array([0.25, 0.0, 0.25]),
                np.array([0.25, 0.25, 0.0]),
            ],
            2,
        )
    if name == "PERM":
        # Bitruncated-cubic (sodalite) 1-skeleton, conventional [0,4)^3 cell, 12 vertices
        bset = set()
        for p in itertools.permutations([0, 1, 2]):
            for s0 in (-1, 1):
                for s1 in (-1, 1):
                    for s2 in (-1, 1):
                        bset.add(((s0 * p[0]) % 4, (s1 * p[1]) % 4, (s2 * p[2]) % 4))
        basis = [np.array(v, dtype=float) for v in sorted(bset)]
        return np.array([4.0, 0.0, 0.0]), np.array([0.0, 4.0, 0.0]), np.array([0.0, 0.0, 4.0]), basis, 1
    if name == "BCC":
        # Excluded diagnostic only (14-face Voronoi cell, NOT 1-face-per-NN-edge)
        return (
            np.array([-0.5, 0.5, 0.5]),
            np.array([0.5, -0.5, 0.5]),
            np.array([0.5, 0.5, -0.5]),
            [np.zeros(3)],
            2,
        )
    if name == "DIAMOND":
        # Excluded diagnostic only (16-face Voronoi cell, NOT 1-face-per-NN-edge)
        return (
            np.array([0.0, 0.5, 0.5]),
            np.array([0.5, 0.0, 0.5]),
            np.array([0.5, 0.5, 0.0]),
            [np.zeros(3), np.array([0.25, 0.25, 0.25])],
            2,
        )
    raise ValueError(f"Unknown lattice {name}")


# ==============================================================================
# Periodic 3D Lattice Builder (ONLY verified 1-face-per-edge Voronoi-dual lattices)
# ==============================================================================
def build_lattice(name, L, flip_mask=None):
    """
    Build periodic LxLxL torus graph for one of the four verified 1-face-per-edge
    Voronoi-dual lattices (SC, FCC, PYRO, PERM). The dual face area A_face is
    computed DIRECTLY from the exact 3D Voronoi polyhedron (never assumed by formula).
    """
    assert name in ("SC", "FCC", "PYRO", "PERM"), f"{name} is not a verified 1-face-per-edge Voronoi-dual lattice"
    a1, a2, a3, basis, max_shell = lattice_spec(name)
    vor = audit_voronoi_geometry(a1, a2, a3, basis, max_shell=max_shell)

    # Strict 3D Voronoi duality assertions before accepting the lattice
    assert vor["n_faces_vor"] == vor["z_nn"], f"{name}: Voronoi face count {vor['n_faces_vor']} != z={vor['z_nn']}"
    assert abs(vor["vol_vor"] - vor["V_cell"]) < 1e-13, f"{name}: Voronoi vol mismatch"
    assert abs(vor["vol_nn"] - vor["V_cell"]) < 1e-13, f"{name}: NN-bisector vol mismatch"
    assert vor["div_err"] < 1e-13 and vor["pyr_err"] < 1e-13
    vor_areas = [f[2] for f in vor["faces_vor"]]
    assert max(vor_areas) - min(vor_areas) < 1e-13, f"{name}: non-uniform Voronoi face areas"
    A_face = float(np.mean(vor_areas))
    nn_dist = vor["nn_dist"]
    vol_unit = vor["V_cell"]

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
    assert z == vor["z_nn"]
    # Verify every Voronoi outward face normal coincides with an incident edge unit vector at v=0
    inc_us = [x[2] for x in vert_inc[0]]
    for (_, _, _, n_hat, _, _) in vor["faces_vor"]:
        best_dot = max(float(np.dot(n_hat, u)) for u in inc_us)
        assert abs(best_dot - 1.0) < 1e-13, f"{name}: Voronoi normal does not match edge"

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
        "voronoi": vor,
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

        # Build BFS neighborhood around v_target (large enough to contain every loop touching v_target or its neighbors)
        if lat["name"] in ("PERM", "PYRO") and loop_filter != 3:
            max_d = 4
        else:
            max_d = 3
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
                v: {
                    k: [lp for lp in lps if len(lp) == loop_filter]
                    for k, lps in cache[v].items()
                    if any(len(lp) == loop_filter for lp in lps)
                }
                for v in active
            }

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
# Exact Analytical Trigonometric Profiles (Harmonic key k -> cos(k*theta/2))
# ==============================================================================
EXACT_FE = {
    "SC":          {0: Fraction(1, 2), 4: Fraction(-1, 2)},
    "FCC-tri3":    {1: Fraction(1, 1), 3: Fraction(-1, 1)},
    "FCC-sq4":     {0: Fraction(19, 20), 2: Fraction(-3, 5), 4: Fraction(-7, 20)},
    "FCC-all":     {0: Fraction(19, 26), 1: Fraction(3, 13), 2: Fraction(-6, 13), 3: Fraction(-3, 13), 4: Fraction(-7, 26)},
    "PYRO-tri3":   {1: Fraction(1, 1), 3: Fraction(-1, 1)},
    "PYRO-hex6":   {0: Fraction(1, 8), 2: Fraction(3, 16), 4: Fraction(-1, 8), 6: Fraction(-3, 16)},
    "PYRO-all":    {0: Fraction(3, 28), 1: Fraction(1, 7), 2: Fraction(9, 56), 3: Fraction(-1, 7), 4: Fraction(-3, 28), 6: Fraction(-9, 56)},
    "PYRO-invlen": {0: Fraction(3, 32), 1: Fraction(1, 4), 2: Fraction(9, 64), 3: Fraction(-1, 4), 4: Fraction(-3, 32), 6: Fraction(-9, 64)},
    "PERM":        {0: Fraction(7, 32), 2: Fraction(9, 64), 4: Fraction(-7, 32), 6: Fraction(-9, 64)},
}

EXACT_FL = {
    "SC":       {0: Fraction(1, 8), 8: Fraction(-1, 8)},
    "FCC-tri3": {0: Fraction(5, 16), 2: Fraction(-7, 32), 4: Fraction(3, 16), 6: Fraction(-9, 32)},
    "FCC-sq4":  {0: Fraction(17, 160), 2: Fraction(21, 200), 4: Fraction(-9, 200), 6: Fraction(-21, 200), 8: Fraction(-49, 800)},
    "FCC-all": {
        0: Fraction(215, 2704), 1: Fraction(99, 1352), 2: Fraction(21, 416),
        3: Fraction(-3, 1352), 4: Fraction(-45, 2704), 5: Fraction(-33, 1352),
        6: Fraction(-417, 5408), 7: Fraction(-63, 1352), 8: Fraction(-49, 1352),
    },
    "PYRO-tri3": {
        0: Fraction(235, 2304), 2: Fraction(347, 2304), 4: Fraction(-7, 192),
        6: Fraction(-953, 4608), 8: Fraction(-23, 2304), 10: Fraction(1, 1536),
    },
    "PYRO-hex6": {
        0: Fraction(298211, 3538944), 2: Fraction(1859, 294912), 4: Fraction(-905, 12288),
        6: Fraction(-39, 32768), 8: Fraction(6563, 98304), 10: Fraction(-3133, 294912),
        12: Fraction(-8605, 110592), 14: Fraction(1625, 294912), 16: Fraction(169, 393216),
    },
    "PYRO-all": {
        0: Fraction(388451, 7962624), 1: Fraction(-395, 13824), 2: Fraction(4321, 221184),
        3: Fraction(35317, 497664), 4: Fraction(-113, 3072), 5: Fraction(3439, 165888),
        6: Fraction(-15599, 663552), 7: Fraction(-1135, 82944), 8: Fraction(18953, 663552),
        9: Fraction(-12317, 248832), 10: Fraction(-3085, 663552), 11: Fraction(49, 165888),
        12: Fraction(-8605, 248832), 13: Fraction(-13, 55296), 14: Fraction(1625, 663552),
        16: Fraction(169, 884736),
    },
    "PYRO-invlen": {
        0: Fraction(659171, 14155776), 1: Fraction(-395, 12288), 2: Fraction(15425, 393216),
        3: Fraction(35317, 442368), 4: Fraction(-451, 16384), 5: Fraction(3439, 147456),
        6: Fraction(-61343, 1179648), 7: Fraction(-1135, 73728), 8: Fraction(16745, 1179648),
        9: Fraction(-12317, 221184), 10: Fraction(-2941, 1179648), 11: Fraction(49, 147456),
        12: Fraction(-8605, 442368), 13: Fraction(-13, 49152), 14: Fraction(1625, 1179648),
        16: Fraction(169, 1572864),
    },
    "PERM": {
        0: Fraction(-5997, 163840), 2: Fraction(4099, 40960), 4: Fraction(33, 10240),
        6: Fraction(1633, 40960), 8: Fraction(-301, 40960), 10: Fraction(-5117, 40960),
        12: Fraction(403, 10240), 14: Fraction(-123, 8192), 16: Fraction(45, 32768),
    },
}

EXACT_FL_HOL = {
    "PYRO-tri3": {
        0: Fraction(203, 1728), 2: Fraction(85, 576), 4: Fraction(-1, 18),
        6: Fraction(-703, 3456), 8: Fraction(-11, 1728), 10: Fraction(1, 3456),
    },
    "PYRO-hex6": {
        0: Fraction(1139, 13824), 2: Fraction(1, 144), 4: Fraction(-9, 128),
        8: Fraction(25, 384), 10: Fraction(-1, 72), 12: Fraction(-269, 3456),
        14: Fraction(1, 144), 16: Fraction(1, 1536),
    },
    "PYRO-all": {
        0: Fraction(515, 10368), 1: Fraction(-101, 3888), 2: Fraction(101, 5184),
        3: Fraction(1099, 15552), 4: Fraction(-97, 2592), 5: Fraction(295, 15552),
        6: Fraction(-703, 31104), 7: Fraction(-119, 7776), 8: Fraction(439, 15552),
        9: Fraction(-383, 7776), 10: Fraction(-191, 31104), 11: Fraction(17, 15552),
        12: Fraction(-269, 7776), 13: Fraction(-1, 5184), 14: Fraction(1, 324),
        16: Fraction(1, 3456),
    },
    "PYRO-invlen": {
        0: Fraction(307, 6144), 1: Fraction(-101, 3456), 2: Fraction(89, 2304),
        3: Fraction(1099, 13824), 4: Fraction(-145, 4608), 5: Fraction(295, 13824),
        6: Fraction(-703, 13824), 7: Fraction(-119, 6912), 8: Fraction(203, 13824),
        9: Fraction(-383, 6912), 10: Fraction(-47, 13824), 11: Fraction(17, 13824),
        12: Fraction(-269, 13824), 13: Fraction(-1, 4608), 14: Fraction(1, 576),
        16: Fraction(1, 6144),
    },
    "PERM": {
        0: Fraction(-21469, 1474560), 2: Fraction(13171, 368640), 4: Fraction(1569, 20480),
        6: Fraction(2483, 122880), 8: Fraction(-7619, 122880), 10: Fraction(-18277, 368640),
        12: Fraction(-29, 36864), 14: Fraction(-781, 122880), 16: Fraction(121, 163840),
    },
}


def eval_trig(d, t):
    if isinstance(t, np.ndarray):
        out = np.zeros_like(t, dtype=float)
        for k, a in d.items():
            out += float(a) * np.cos(0.5 * k * t)
        return out
    return sum(float(a) * math.cos(0.5 * k * t) for k, a in d.items())


def eval_trig_d1(d, t):
    if isinstance(t, np.ndarray):
        out = np.zeros_like(t, dtype=float)
        for k, a in d.items():
            if k != 0:
                out += (-0.5 * k * float(a)) * np.sin(0.5 * k * t)
        return out
    return sum(-0.5 * k * float(a) * math.sin(0.5 * k * t) for k, a in d.items())


def eval_trig_d2(d, t):
    if isinstance(t, np.ndarray):
        out = np.zeros_like(t, dtype=float)
        for k, a in d.items():
            if k != 0:
                out += (-0.25 * k * k * float(a)) * np.cos(0.5 * k * t)
        return out
    return sum(-0.25 * k * k * float(a) * math.cos(0.5 * k * t) for k, a in d.items())


def trig_deriv_sq_exact(d_fE):
    """Exact rational coefficients of (1/2 * d/dt sum a_k cos(k t / 2))^2."""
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


def exact_c0_c2_c4(d):
    s0 = sum(d.values())
    c2 = -Fraction(1, 2) * sum(a * Fraction(k, 2) ** 2 for k, a in d.items())
    c4 = Fraction(1, 24) * sum(a * Fraction(k, 2) ** 4 for k, a in d.items())
    return s0, c2, c4


# ==============================================================================
# VERIFICATION SUITE
# ==============================================================================
def verify_theorem_1():
    print("=" * 84)
    print("THEOREM 1: 3D Voronoi Polyhedron Audit, AL Volume Normalization, & Local chi_perp")
    print("=" * 84)
    # Part 1A: Four verified exact 1-face-per-edge Voronoi-dual lattices (SC, FCC, PYRO, PERM)
    expected = {
        "SC":   (6,  1.0,              48,  1.0,                  0.0),
        "FCC":  (12, math.sqrt(2)/8.0, 48,  2.0 * math.sqrt(2.0), 0.0),
        "PYRO": (6,  math.sqrt(2)/8.0, 48,  1.0 / math.sqrt(2.0), 0.5),
        "PERM": (4,  4.0*math.sqrt(2), 108, math.sqrt(2.0) / 4.0, 1.0 / 9.0),
    }
    lats = {}
    for name, (z_exp, Af_exp, inv_k_exp, g_exp, chi_exp) in expected.items():
        L = 3 if name in ("SC", "PYRO") else (4 if name == "FCC" else 2)
        lat = build_lattice(name, L=L)
        lats[name] = lat
        assert lat["z"] == z_exp
        assert abs(lat["A_face"] - Af_exp) < 1e-13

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
        eng = FullLQGDualEngine(lat, v_target=0, loop_filter=3 if name == "PYRO" else None)
        assert abs(eng.inv_kappa_v - inv_k_exp) < 1e-11, f"{name}: 1/kappa={eng.inv_kappa_v}"
        g_gam = lat["nn_dist"] ** 2 / lat["A_face"]
        assert abs(g_gam - g_exp) < 1e-12

        pv0 = np.array([lat["A_face"] * x[2] for x in lat["vert_inc"][0]])
        _, _, (g0, _) = eng.eval_V_dV_dual(0, pv0, np.zeros((z_exp, 3)))
        us0 = np.array([x[2] for x in lat["vert_inc"][0]])
        g_par = np.array([float(np.dot(g0[I], us0[I])) for I in range(z_exp)])
        g_perp = np.array([float(np.linalg.norm(g0[I] - g_par[I] * us0[I])) for I in range(z_exp)])
        assert np.max(np.abs(g_par - 0.25 * lat["nn_dist"])) < 1e-13
        chi_vals = (g_perp / g_par) ** 2
        assert np.max(np.abs(chi_vals - chi_exp)) < 1e-13
        vor = lat["voronoi"]
        print(
            f"  [{name:4s}] z={z_exp:2d}, Vor_faces={vor['n_faces_vor']:2d} (verts={vor['n_verts_vor']:2d}), "
            f"V_err={abs(vor['vol_vor']-vor['V_cell']):.1e}, div_err={vor['div_err']:.1e}, "
            f"A_f={lat['A_face']:.6f}, 1/kap={eng.inv_kappa_v:5.1f}, g={g_gam:.6f}, chi={chi_vals[0]:.6f}  [PASS]"
        )

    # Analytical verification of PYRO trigonal rhombohedron parallelotope (b1,b2,b3) & g_0(I) = b_I / 4
    b1 = np.array([-1.0, 1.0, 1.0]) / 4.0
    b2 = np.array([1.0, -1.0, 1.0]) / 4.0
    b3 = np.array([1.0, 1.0, -1.0]) / 4.0
    assert abs(abs(float(np.linalg.det(np.column_stack([b1, b2, b3])))) - 1.0 / 16.0) < 1e-15
    assert abs(float(np.linalg.norm(np.cross(b2, b3))) - math.sqrt(2.0) / 8.0) < 1e-15
    assert abs(float(np.dot(b1, b2)) / (float(np.linalg.norm(b1)) * float(np.linalg.norm(b2))) - (-1.0 / 3.0)) < 1e-15
    # Verify exact g_0(I) = +- b_m / 4 at PYRO v=0
    eng_py = FullLQGDualEngine(lats["PYRO"], v_target=0, loop_filter=3)
    pv_py = np.array([lats["PYRO"]["A_face"] * x[2] for x in lats["PYRO"]["vert_inc"][0]])
    _, _, (g0_py, _) = eng_py.eval_V_dV_dual(0, pv_py, np.zeros((6, 3)))
    expected_g_set = [0.25 * v for v in (b1, b2, b3, -b1, -b2, -b3)]
    for I in range(6):
        assert min(float(np.linalg.norm(g0_py[I] - eg)) for eg in expected_g_set) < 1e-14
    print("  [PYRO rhombohedron dual] V=1/16, A_f=sqrt(2)/8, rhomb cos=-1/3, g_0(I)=b_I/4, chi_perp=tan^2(phi)=1/2  [PASS]")

    # Analytical verification of PERM tetragonal disphenoid (Sommerville #1) tetrahedron dual at (0,1,2)
    v0 = np.array([0.0, 1.0, 2.0])
    bcc_pts = [
        np.array([ix + s, iy + s, iz + s], dtype=float)
        for ix in (-4, 0, 4) for iy in (-4, 0, 4) for iz in (-4, 0, 4) for s in (0, 2)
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
    perm_u = [u / np.linalg.norm(u) for u in [np.array([0, 1, -1.]), np.array([0, 1, 1.]), np.array([1, -1, 0.]), np.array([-1, -1, 0.])]]
    for u in perm_u:
        assert abs(max(float(np.dot(u, fn)) for fn in f_norms) - 1.0) < 1e-14
    print("  [PERM disphenoid dual]   V=16/3, A_f=4*sqrt(2), normal_dot=1.0, chi_perp=1/9  [PASS]")

    # Part 1B: Explicit 3D Voronoi Exclusion Audit of 8-valent BCC and 4-valent DIAMOND (Request #1)
    print("  --- 3D Voronoi Exclusion Audit (reproducing Issue #11671 Request #1) ---")
    for ex_name, v_cell_exp, vol_nn_exp, n_vor_exp, A_hex_exp, n_nnn_exp, A_nnn_exp, inv_k_true_exp in [
        ("BCC",     0.5,   9.0 / 16.0, 14, 3.0 * math.sqrt(3.0) / 16.0, 6,  1.0 / 8.0,            381.0 / 8.0),
        ("DIAMOND", 0.125, 9.0 / 64.0, 16, 3.0 * math.sqrt(3.0) / 16.0, 12, math.sqrt(2.0) / 64.0, 78.0),
    ]:
        a1, a2, a3, basis, ms = lattice_spec(ex_name)
        vor = audit_voronoi_geometry(a1, a2, a3, basis, max_shell=ms)
        assert abs(vor["V_cell"] - v_cell_exp) < 1e-14
        assert abs(vor["vol_nn"] - vol_nn_exp) < 1e-13
        assert abs(vor["vol_vor"] - v_cell_exp) < 1e-13
        assert vor["n_faces_vor"] == n_vor_exp
        assert vor["div_err"] < 1e-13 and vor["pyr_err"] < 1e-13
        nn_faces = [f for f in vor["faces_vor"] if abs(f[5] - vor["nn_dist"]) < 1e-6]
        nnn_faces = [f for f in vor["faces_vor"] if abs(f[5] - vor["nn_dist"]) >= 1e-6]
        assert len(nn_faces) == vor["z_nn"] and len(nnn_faces) == n_nnn_exp
        assert max(abs(f[2] - A_hex_exp) for f in nn_faces) < 1e-13
        assert max(abs(f[2] - A_nnn_exp) for f in nnn_faces) < 1e-13
        # Compute true multi-face AL volume normalization 1/kappa_v = S_v / V_cell^2
        U_v = np.array([f[3] for f in vor["faces_vor"]])
        A_v = np.array([f[2] for f in vor["faces_vor"]])
        pv_v = A_v[:, None] * U_v
        zf = len(U_v)
        S_true = 0.0
        for I in range(zf):
            for J in range(zf):
                if J == I:
                    continue
                for K in range(zf):
                    if K == I or K == J:
                        continue
                    det = float(np.linalg.det(np.column_stack([U_v[I], U_v[J], U_v[K]])))
                    if abs(det) > 1e-9:
                        S_true += (1.0 if det > 0 else -1.0) * float(np.dot(pv_v[I], np.cross(pv_v[J], pv_v[K])))
        inv_k_true = S_true / (v_cell_exp**2)
        assert abs(inv_k_true - inv_k_true_exp) < 1e-11
        old_Af = 6.0 * v_cell_exp / (vor["z_nn"] * vor["nn_dist"])
        print(
            f"  [EXCLUDED {ex_name:7s}] NN-bisector V={vor['vol_nn']:.6f} vs V_cell={v_cell_exp:.6f} (9/8 excess); "
            f"true Voronoi={n_vor_exp} faces (A_hex={A_hex_exp:.6f} vs old {old_Af:.6f}, +{n_nnn_exp} NNN area={A_nnn_exp:.6f}); "
            f"true 1/kap={inv_k_true:.3f}  [AUDIT PASS]"
        )
    print()
    return lats


def verify_theorem_2(lats):
    print("=" * 84)
    print("THEOREM 2: Axial-Stabilizer Lorentzian Derivative Theorem on SC & FCC (chi_perp = 0)")
    print("=" * 84)
    for key in ("SC", "FCC-tri3", "FCC-sq4", "FCC-all"):
        pred = trig_deriv_sq_exact(EXACT_FE[key])
        assert pred == EXACT_FL[key], f"Algebraic mismatch on {key}: {pred} vs {EXACT_FL[key]}"

    test_thetas = [0.75, math.pi / 2.0]
    configs = [
        ("SC",       lats["SC"],  None, 6.0,   12.0),
        ("FCC-tri3", lats["FCC"], 3,    9.0,   864.0),
        ("FCC-sq4",  lats["FCC"], 4,    30.0,  9600.0),
        ("FCC-all",  lats["FCC"], None, 39.0,  16224.0),
    ]
    for lbl, lat, lf, CE_ex, CL_ex in configs:
        eng = FullLQGDualEngine(lat, v_target=0, loop_filter=lf)
        t_s = 1e-5
        he_s, hl_s, _, _, _, _ = eng.eval_HE_HL(t_s)
        assert abs(he_s / t_s**2 - CE_ex) < 1e-7 * CE_ex
        assert abs(hl_s / t_s**2 - CL_ex) < 1e-7 * CL_ex
        max_e_err = max_l_err = max_kf = 0.0
        for th in test_thetas:
            he, hl, hlh, _, _, dKf = eng.eval_HE_HL(th)
            max_e_err = max(max_e_err, abs(he / CE_ex - eval_trig(EXACT_FE[lbl], th)))
            max_l_err = max(max_l_err, abs(hl / CL_ex - eval_trig(EXACT_FL[lbl], th)))
            max_kf = max(max_kf, float(np.max(np.abs(dKf))), abs(hl - hlh))
        assert max_e_err < 1e-13 and max_l_err < 1e-12 and max_kf < 1e-13
        print(
            f"  [{lbl:8s}] C_E={CE_ex:5.1f}, C_L={CL_ex:7.1f}, "
            f"max|fE-exact|={max_e_err:.2e}, max|fL-(fE'/2)^2|={max_l_err:.2e}, max|K_flux|={max_kf:.2e}  [PASS]"
        )
    print()


def _build_trips_helper(z):
    trips_cache = {}
    def _trips(inc_v):
        key = id(inc_v)
        if key not in trips_cache:
            uv = np.array([x[2] for x in inc_v])
            tI, tJ, tK, tE = [], [], [], []
            for I in range(z):
                for J in range(z):
                    if J == I:
                        continue
                    for K in range(z):
                        if K == I or K == J:
                            continue
                        det = float(np.linalg.det(np.column_stack([uv[I], uv[J], uv[K]])))
                        if abs(det) > 1e-9:
                            tI.append(I); tJ.append(J); tK.append(K); tE.append(1.0 if det > 0 else -1.0)
            trips_cache[key] = (np.array(tI), np.array(tJ), np.array(tK), np.array(tE))
        return trips_cache[key]
    return _trips


def _raw_canonical_pb_check(lat, vert_loops_all, kappa_v, weight_fn, pert_edges, th_t=math.pi / 2.0):
    """Independent raw canonical T*SU(2)^|E| Poisson bracket {V, H_E} vs analytical K_hol + K_flux."""
    nv, ne, z = lat["nv"], lat["ne"], lat["z"]
    vert_inc = lat["vert_inc"]
    _trips = _build_trips_helper(z)
    edge_inc = [[None, None] for _ in range(ne)]
    for v in range(nv):
        for idx_i, (ei, sg, _, _, _) in enumerate(vert_inc[v]):
            edge_inc[ei][0 if sg == +1 else 1] = (v, idx_i)

    h_base = [su2_exp(th_t * (disp / lat["nn_dist"])) for (_, _, disp) in lat["edges"]]
    ps_pert = [lat["A_face"] * (disp / lat["nn_dist"]) for (_, _, disp) in lat["edges"]]
    for ei, delta_v in pert_edges:
        ps_pert[ei] = ps_pert[ei] + np.asarray(delta_v, dtype=float)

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
        pv = np.array([ps_l[ei] if sg == +1 else -(su2_adj_mat(h_l[ei]).T @ ps_l[ei]) for (ei, sg, _, _, _) in vert_inc[v]])
        tI, tJ, tK, tE = _trips(vert_inc[v])
        Q = kappa_v * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], np.cross(pv[tJ], pv[tK]))))
        return math.sqrt(abs(Q))

    def eval_HE_at_v(v, h_l, ps_l):
        pv = np.array([ps_l[ei] if sg == +1 else -(su2_adj_mat(h_l[ei]).T @ ps_l[ei]) for (ei, sg, _, _, _) in vert_inc[v]])
        tI, tJ, tK, tE = _trips(vert_inc[v])
        c_jk = np.cross(pv[tJ], pv[tK])
        Q = kappa_v * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], c_jk)))
        dQ = np.zeros((z, 3))
        np.add.at(dQ, tI, (3.0 * kappa_v * tE)[:, None] * c_jk)
        g = ((1.0 if Q >= 0 else -1.0) / (2.0 * math.sqrt(abs(Q)))) * dQ
        gIJ = {}
        for i, j, k, ep in zip(tI, tJ, tK, tE):
            key = (int(i), int(j))
            if key in vert_loops_all[v]:
                gIJ[key] = gIJ.get(key, np.zeros(3)) + ep * g[k]
        he = 0.0
        for (I, J), vg in gIJ.items():
            Mg = vg[0] * TAU[0] + vg[1] * TAU[1] + vg[2] * TAU[2]
            lps = vert_loops_all[v][(I, J)]
            inv_m = 1.0 / len(lps)
            for lp in lps:
                wt = weight_fn(lp) * inv_m
                hl = np.eye(2, dtype=complex)
                for (ei, sg) in lp:
                    hl = hl @ (h_l[ei] if sg == +1 else h_l[ei].conj().T)
                he += -wt * np.trace(hl @ Mg).real
        return he

    K_raw = 0.0
    eps_pb = 1e-6
    for e in range(ne):
        u_e, w_e, _ = lat["edges"][e]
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

    R_l = [su2_adj_mat(h) for h in h_base]
    pt_l = [-(R_l[e].T @ ps_pert[e]) for e in range(ne)]
    pv_a, V_a, Q_a, g_a = [], [], [], []
    for v in range(nv):
        pv = np.array([ps_pert[ei] if sg == +1 else pt_l[ei] for (ei, sg, _, _, _) in vert_inc[v]])
        tI, tJ, tK, tE = _trips(vert_inc[v])
        c_jk = np.cross(pv[tJ], pv[tK])
        Q = kappa_v * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], c_jk)))
        dQ = np.zeros((z, 3)); np.add.at(dQ, tI, (3.0 * kappa_v * tE)[:, None] * c_jk)
        V = math.sqrt(abs(Q))
        pv_a.append(pv); V_a.append(V); Q_a.append(Q); g_a.append(((1.0 if Q >= 0 else -1.0) / (2.0 * V)) * dQ)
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
        tI, tJ, tK, tE = _trips(vert_inc[w])
        DdV = np.zeros((z, 3))
        np.add.at(DdV, tK, (6.0 * kappa_v * tE)[:, None] * np.cross(om[tI], pv[tJ]))
        DdV *= (1.0 if Qw >= 0 else -1.0) / (2.0 * Vw)
        gIJ, dgIJ = {}, {}
        for i, j, k, ep in zip(tI, tJ, tK, tE):
            key = (int(i), int(j))
            if key in vert_loops_all[w]:
                gIJ[key] = gIJ.get(key, np.zeros(3)) + ep * gw[k]
                dgIJ[key] = dgIJ.get(key, np.zeros(3)) + ep * DdV[k]
        for (I, J), vg in gIJ.items():
            Mg = vg[0] * TAU[0] + vg[1] * TAU[1] + vg[2] * TAU[2]
            vgd = dgIJ[(I, J)]; Mgd = vgd[0] * TAU[0] + vgd[1] * TAU[1] + vgd[2] * TAU[2]
            lps = vert_loops_all[w][(I, J)]
            inv_m = 1.0 / len(lps)
            for lp in lps:
                wt = weight_fn(lp) * inv_m
                ns = len(lp)
                hs = [h_d[st] for st in lp]; Vhs = [Vh_d[st] for st in lp]
                pref = [np.eye(2, dtype=complex)] * (ns + 1)
                for r in range(ns): pref[r + 1] = pref[r] @ hs[r]
                suff = [np.eye(2, dtype=complex)] * (ns + 1)
                for r in range(ns - 1, -1, -1): suff[r] = hs[r] @ suff[r + 1]
                Vhl = sum(pref[r] @ Vhs[r] @ suff[r + 1] for r in range(ns))
                Kh_ana += -wt * np.trace(Vhl @ Mg).real
                Kf_ana += -wt * np.trace(pref[ns] @ Mgd).real
    return K_raw, Kh_ana + Kf_ana, Kh_ana, Kf_ana


def verify_theorem_3(lats):
    print("=" * 84)
    print("THEOREM 3: Parity Separation & Non-Abelian SU(2) Breaking on PYRO (z=6) & PERM (z=4)")
    print("=" * 84)

    # ------------------------------------------------------------------
    # 3A. Centrosymmetric PYRO (chi_perp = 1/2): ZERO Minkowski anomaly,
    #     yet full non-Abelian K_flux breaking and negative f_L < 0!
    # ------------------------------------------------------------------
    pyro_lat = lats["PYRO"]
    pyro_configs = [
        ("PYRO-tri3",   3,    lambda lp: 1.0,            Fraction(9, 16),  Fraction(81, 128), Fraction(-5, 24),   Fraction(-29, 36),  Fraction(-7, 9)),
        ("PYRO-hex6",   6,    lambda lp: 1.0,            Fraction(27, 8),  Fraction(81, 32),  Fraction(-17, 24),  Fraction(-115, 36), Fraction(-28, 9)),
        ("PYRO-all",    None, lambda lp: 1.0,            Fraction(63, 16), Fraction(729, 128),Fraction(-107, 168),Fraction(-259, 108),Fraction(-7, 3)),
        ("PYRO-invlen", None, lambda lp: 1.0 / len(lp),  Fraction(3, 4),   Fraction(9, 32),   Fraction(-7, 12),   Fraction(-2, 1),    Fraction(-35, 18)),
    ]
    dense4 = np.linspace(0.0, 4.0 * math.pi, 12000)
    for lbl, lf, wfn, CE, CL, c4E_exp, c4L_exp, c4Lh_exp in pyro_configs:
        assert exact_c0_c2_c4(EXACT_FE[lbl]) == (0, 1, c4E_exp)
        assert exact_c0_c2_c4(EXACT_FL[lbl]) == (0, 1, c4L_exp)
        assert exact_c0_c2_c4(EXACT_FL_HOL[lbl]) == (0, 1, c4Lh_exp)
        eng = FullLQGDualEngine(pyro_lat, v_target=0, loop_filter=lf, weight_fn=wfn)
        # 1. Exact zero Minkowski anomaly at theta=0
        he0, hl0, hlh0, dK0, _, _ = eng.eval_HE_HL(0.0)
        assert abs(he0) < 1e-15 and abs(hl0) < 1e-15 and float(np.max(np.abs(dK0))) < 1e-14
        # 2. Exact Fourier verification (full 12-angle Nyquist for PYRO-tri3; 4 generic angles for hex6/all/invlen)
        ths = np.linspace(0.0, 4.0 * math.pi, 12, endpoint=False) if lbl == "PYRO-tri3" else [0.37, 1.13, math.pi / 2.0, 2.41]
        me = ml = mlh = 0.0
        for th in ths:
            he, hl, hlh, _, _, _ = eng.eval_HE_HL(th)
            me = max(me, abs(he / float(CE) - eval_trig(EXACT_FE[lbl], th)))
            ml = max(ml, abs(hl / float(CL) - eval_trig(EXACT_FL[lbl], th)))
            mlh = max(mlh, abs(hlh / float(CL) - eval_trig(EXACT_FL_HOL[lbl], th)))
        assert me < 1e-14 and ml < 1e-13 and mlh < 1e-13
        # 3. Breaking norms & negativity
        deriv_d = trig_deriv_sq_exact(EXACT_FE[lbl])
        vL = eval_trig(EXACT_FL[lbl], dense4)
        vLh = eval_trig(EXACT_FL_HOL[lbl], dense4)
        vLd = eval_trig(deriv_d, dense4)
        print(
            f"  [{lbl:11s}] H_L(0)=0, C_E={str(CE):5s}, C_L={str(CL):7s}, err(E/L/Lh)={me:.1e}/{ml:.1e}/{mlh:.1e} | "
            f"brk_d={np.max(np.abs(vL-vLd)):.6f}, brk_f={np.max(np.abs(vL-vLh)):.6f}, min(fL)={np.min(vL):+.6f}  [PASS]"
        )

    # Exact PYRO-tri3 closed-form highlights: fL(pi)=1/9 vs (fE'/2)^2(pi)=1 (diff=8/9), pi/2 shift = 11/37 = 29.73%
    fL_p3_pi = sum(a * ((-1) ** (m // 2)) for m, a in EXACT_FL["PYRO-tri3"].items())
    assert fL_p3_pi == Fraction(1, 9)
    fL_p3_pi2 = eval_trig(EXACT_FL["PYRO-tri3"], math.pi / 2.0)
    fLh_p3_pi2 = eval_trig(EXACT_FL_HOL["PYRO-tri3"], math.pi / 2.0)
    rel_p3_pi2 = abs(fLh_p3_pi2 - fL_p3_pi2) / abs(fL_p3_pi2)
    assert abs(rel_p3_pi2 - 11.0 / 37.0) < 1e-14
    print(f"  [PYRO-tri3 exact] fL(pi)=1/9 vs FCC-tri3 fL(pi)=1 (diff=8/9); K_flux shift at pi/2 = 11/37 = {100*rel_p3_pi2:.2f}%  [PASS]")

    # PYRO edge-orientation-flip invariance & 4-basis-vertex transitivity (on PYRO-tri3 for speed)
    rng_p = np.random.default_rng(54321)
    pyro_flip = build_lattice("PYRO", L=3, flip_mask=(rng_p.random(pyro_lat["ne"]) < 0.5))
    he_po, hl_po = FullLQGDualEngine(pyro_lat, v_target=0, loop_filter=3).eval_HE_HL(0.7)[:2]
    he_pf, hl_pf = FullLQGDualEngine(pyro_flip, v_target=0, loop_filter=3).eval_HE_HL(0.7)[:2]
    assert abs(he_po - he_pf) < 1e-14 and abs(hl_po - hl_pf) < 1e-14
    py_vvals = [FullLQGDualEngine(pyro_lat, v_target=b, loop_filter=3).eval_HE_HL(0.7)[:2] for b in range(4)]
    py_he_sp = max(x[0] for x in py_vvals) - min(x[0] for x in py_vvals)
    py_hl_sp = max(x[1] for x in py_vvals) - min(x[1] for x in py_vvals)
    assert py_he_sp < 1e-14 and py_hl_sp < 1e-14
    print(f"  [PYRO invariances] flip dHE={abs(he_po-he_pf):.1e}, dHL={abs(hl_po-hl_pf):.1e}; 4-basis spread HE={py_he_sp:.1e}, HL={py_hl_sp:.1e}  [PASS]")

    # PYRO Liegener-Rudnicki V_tot Minkowski-anomaly check at h=I (parity-protected zero!)
    nv_p, ne_p = pyro_lat["nv"], pyro_lat["ne"]
    vinc_p = pyro_lat["vert_inc"]
    p_cache = pyro_lat.setdefault("_loops_cache", {})
    p_missing = [v for v in range(nv_p) if v not in p_cache]
    if p_missing:
        p_cache.update(find_minimal_loops_for_verts(pyro_lat, p_missing))
    vloops_p_all = {v: p_cache[v] for v in range(nv_p)}
    eng_p0 = FullLQGDualEngine(pyro_lat, v_target=0, loop_filter=3)
    kap_p = eng_p0.kappa_v
    _trips6 = _build_trips_helper(6)
    einc_p = [[None, None] for _ in range(ne_p)]
    for v in range(nv_p):
        for idx_i, (ei, sg, _, _, _) in enumerate(vinc_p[v]):
            einc_p[ei][0 if sg == +1 else 1] = (v, idx_i)

    def eval_K_vtot_pyro_hI(ps_list, w3, w6):
        g_all = np.zeros((nv_p, 6, 3))
        for v in range(nv_p):
            pv = np.array([ps_list[ei] if sg == +1 else -ps_list[ei] for (ei, sg, _, _, _) in vinc_p[v]])
            tI, tJ, tK, tE = _trips6(vinc_p[v])
            c_jk = np.cross(pv[tJ], pv[tK])
            Q = kap_p * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], c_jk)))
            dQ = np.zeros((6, 3)); np.add.at(dQ, tI, (3.0 * kap_p * tE)[:, None] * c_jk)
            g_all[v] = ((1.0 if Q >= 0 else -1.0) / (2.0 * math.sqrt(abs(Q)))) * dQ
        dg_dir = {}
        for ei in range(ne_p):
            (u, iu), (w, iw) = einc_p[ei]
            dg_dir[(ei, +1)] = g_all[u, iu] - g_all[w, iw]
            dg_dir[(ei, -1)] = g_all[w, iw] - g_all[u, iu]
        K = 0.0
        for v in range(nv_p):
            tI, tJ, tK, tE = _trips6(vinc_p[v])
            G_v = np.array([dg_dir[(ei, sg)] for (ei, sg, _, _, _) in vinc_p[v]])
            gIJ = {}
            for i, j, k, ep in zip(tI, tJ, tK, tE):
                key = (int(i), int(j))
                gIJ[key] = gIJ.get(key, np.zeros(3)) + ep * G_v[k]
            for (I, J), vg in gIJ.items():
                for lp in vloops_p_all[v][(I, J)]:
                    wt = w3 if len(lp) == 3 else w6
                    if wt != 0.0:
                        K += 0.5 * wt * float(np.dot(vg, sum(dg_dir[st] for st in lp)))
        return K

    ps0_p = [pyro_lat["A_face"] * (disp / pyro_lat["nn_dist"]) for (_, _, disp) in pyro_lat["edges"]]
    eps_fd = 1e-6
    ei0_p, sg0_p, _, _, _ = vinc_p[0][0]
    for lbl_v, w3, w6 in [("tri3", 1.0, 0.0), ("hex6", 0.0, 1.0), ("all", 1.0, 1.0)]:
        dk = np.zeros(3)
        for a in range(3):
            ea = np.zeros(3); ea[a] = 1.0
            dp = eps_fd * ea if sg0_p == +1 else -eps_fd * ea
            ps_p = [p.copy() for p in ps0_p]; ps_p[ei0_p] += dp
            ps_m = [p.copy() for p in ps0_p]; ps_m[ei0_p] -= dp
            dk[a] = (eval_K_vtot_pyro_hI(ps_p, w3, w6) - eval_K_vtot_pyro_hI(ps_m, w3, w6)) / (2.0 * eps_fd)
        assert float(np.max(np.abs(dk))) < 1e-8
    print("  [PYRO V_tot h=I] tri3, hex6, all: max|dK_0(0)| < 1e-8 (parity-protected zero anomaly)  [PASS]")

    # PYRO raw canonical T*SU(2)^324 Poisson-bracket cross-check
    vloops_p3 = {
        v: {k: [lp for lp in lps if len(lp) == 3] for k, lps in vloops_p_all[v].items() if any(len(lp) == 3 for lp in lps)}
        for v in range(nv_p)
    }
    K_raw_p, K_ana_p, Kh_p, Kf_p = _raw_canonical_pb_check(
        pyro_lat, vloops_p3, kap_p, lambda lp: 1.0,
        [(0, [0.04, -0.07, 0.05]), (5, [-0.03, 0.02, 0.06])],
    )
    assert abs(K_raw_p - K_ana_p) < 1e-6
    print(
        f"  [PYRO-tri3 Raw T*SU(2)^324 PB] K_raw={K_raw_p:.10f}, K_ana={K_ana_p:.10f} "
        f"(K_hol={Kh_p:.6f}, K_flux={Kf_p:+.6f}), err={abs(K_raw_p-K_ana_p):.2e}  [PASS]"
    )

    # ------------------------------------------------------------------
    # 3B. Non-centrosymmetric PERM (chi_perp = 1/9): Minkowski anomaly,
    #     unique perimeter cancellation w=1/n, & 9-harmonic non-Abelian f_L
    # ------------------------------------------------------------------
    perm_lat = lats["PERM"]
    anom_cases = [
        ("uniform",   None, lambda lp: 1.0,                                 -8.0 / 243.0,  2.0 / 9.0),
        ("sq4-only",  4,    lambda lp: 1.0,                                 -32.0 / 243.0, 4.0 / 9.0),
        ("hex6-only", 6,    lambda lp: 1.0,                                 -8.0 / 27.0,   2.0 / 3.0),
        ("inv_area",  None, lambda lp: 1.0 if len(lp) == 4 else 2.0 / (3.0 * math.sqrt(3.0)), -(64.0 / 729.0) * (2.0 - math.sqrt(3.0)), (4.0 / 9.0) * (1.0 - 1.0 / math.sqrt(3.0))),
        ("inv_len",   None, lambda lp: 1.0 / len(lp),                        0.0,          0.0),
    ]
    for lbl, lf, wfn, hl0_exp, dk0_exp in anom_cases:
        eng = FullLQGDualEngine(perm_lat, v_target=0, loop_filter=lf, weight_fn=wfn)
        he0, hl0, _, dK0, _, _ = eng.eval_HE_HL(0.0)
        assert abs(he0) < 1e-15 and abs(hl0 - hl0_exp) < 1e-12
        assert abs(float(np.max(np.abs(dK0))) - dk0_exp) < 1e-13
        print(f"  [PERM V_v, {lbl:9s}] th=0: H_L(0)={hl0:+.12f} (exact={hl0_exp:+.12f}), max|dK|={np.max(np.abs(dK0)):.8f}  [PASS]")

    # Liegener-Rudnicki total-volume V_tot flat-space anomaly on PERM
    nv, ne = perm_lat["nv"], perm_lat["ne"]
    vert_inc = perm_lat["vert_inc"]
    pm_cache = perm_lat.setdefault("_loops_cache", {})
    pm_missing = [v for v in range(nv) if v not in pm_cache]
    if pm_missing:
        pm_cache.update(find_minimal_loops_for_verts(perm_lat, pm_missing))
    vert_loops_all = {v: pm_cache[v] for v in range(nv)}
    eng0 = FullLQGDualEngine(perm_lat, v_target=0)
    kappa_v = eng0.kappa_v
    _trips4 = _build_trips_helper(4)
    edge_inc = [[None, None] for _ in range(ne)]
    for v in range(nv):
        for idx_i, (ei, sg, _, _, _) in enumerate(vert_inc[v]):
            edge_inc[ei][0 if sg == +1 else 1] = (v, idx_i)

    def eval_K_vtot_perm_hI(ps_list, w4, w6):
        g_all = np.zeros((nv, 4, 3))
        for v in range(nv):
            pv = np.array([ps_list[ei] if sg == +1 else -ps_list[ei] for (ei, sg, _, _, _) in vert_inc[v]])
            tI, tJ, tK, tE = _trips4(vert_inc[v])
            c_jk = np.cross(pv[tJ], pv[tK])
            Q = kappa_v * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], c_jk)))
            dQ = np.zeros((4, 3)); np.add.at(dQ, tI, (3.0 * kappa_v * tE)[:, None] * c_jk)
            g_all[v] = ((1.0 if Q >= 0 else -1.0) / (2.0 * math.sqrt(abs(Q)))) * dQ
        dg_dir = {}
        for ei in range(ne):
            (u, iu), (w, iw) = edge_inc[ei]
            dg_dir[(ei, +1)] = g_all[u, iu] - g_all[w, iw]
            dg_dir[(ei, -1)] = g_all[w, iw] - g_all[u, iu]
        K = 0.0
        for v in range(nv):
            tI, tJ, tK, tE = _trips4(vert_inc[v])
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

    ps0 = [perm_lat["A_face"] * (disp / perm_lat["nn_dist"]) for (_, _, disp) in perm_lat["edges"]]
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
        dkx = (eval_K_vtot_perm_hI(ps_p, w4, w6) - eval_K_vtot_perm_hI(ps_m, w4, w6)) / (2.0 * eps_fd)
        assert abs(dkx - dk0_exp) < 1e-8
        print(f"  [PERM V_tot, {lbl:13s}] dK_0^x(0) = {dkx:+.10f} (exact={dk0_exp:+.10f})  [PASS]")
    dK_vt = np.zeros((4, 3))
    for I_v in range(4):
        ei_v, sg_v, _, _, _ = vert_inc[0][I_v]
        for a_v in range(3):
            ea_v = np.zeros(3); ea_v[a_v] = 1.0
            dp_v = eps_fd * ea_v if sg_v == +1 else -eps_fd * ea_v
            ps_p = [p.copy() for p in ps0]; ps_p[ei_v] += dp_v
            ps_m = [p.copy() for p in ps0]; ps_m[ei_v] -= dp_v
            dK_vt[I_v, a_v] = (eval_K_vtot_perm_hI(ps_p, 1.0, 1.0) - eval_K_vtot_perm_hI(ps_m, 1.0, 1.0)) / (2.0 * eps_fd)
    G0_vt = np.array([(1.0 / math.sqrt(2.0)) * x[2] for x in vert_inc[0]])
    tI0, tJ0, tK0, tE0 = _trips4(vert_inc[0])
    HL_vt_unif = 0.25 * float(np.sum(tE0 * np.einsum("ni,ni->n", dK_vt[tI0], np.cross(dK_vt[tJ0], G0_vt[tK0]))))
    assert abs(HL_vt_unif - (-8.0 / 9.0)) < 1e-7
    print(f"  [PERM V_tot, uniform H_L(0)] H_L(0) = {HL_vt_unif:+.10f} (exact=-8/9={-8.0/9.0:+.10f})  [PASS]")

    # PERM(1/n) full 20-angle Nyquist exact Fourier check
    eng_p = FullLQGDualEngine(perm_lat, v_target=0, weight_fn=lambda lp: 1.0 / len(lp))
    N = 20
    ths = np.linspace(0.0, 2.0 * math.pi, N, endpoint=False)
    CE_p, CL_p = 4.0 / 3.0, 5.0 / 108.0
    max_fE_err = max_fL_err = max_fLh_err = 0.0
    for th in ths:
        he, hl, hlh, _, _, _ = eng_p.eval_HE_HL(th)
        max_fE_err = max(max_fE_err, abs(he / CE_p - eval_trig(EXACT_FE["PERM"], th)))
        max_fL_err = max(max_fL_err, abs(hl / CL_p - eval_trig(EXACT_FL["PERM"], th)))
        max_fLh_err = max(max_fLh_err, abs(hlh / CL_p - eval_trig(EXACT_FL_HOL["PERM"], th)))
    assert max_fE_err < 1e-14 and max_fL_err < 1e-14 and max_fLh_err < 1e-14
    assert exact_c0_c2_c4(EXACT_FE["PERM"]) == (0, 1, Fraction(-59, 96))
    assert exact_c0_c2_c4(EXACT_FL["PERM"]) == (0, 1, Fraction(-7, 3))
    assert exact_c0_c2_c4(EXACT_FL_HOL["PERM"]) == (0, 1, Fraction(-3433, 1440))

    dense2 = np.linspace(0.0, 2.0 * math.pi, 4000)
    deriv_p = trig_deriv_sq_exact(EXACT_FE["PERM"])
    fL_d = eval_trig(EXACT_FL["PERM"], dense2)
    fLh_d = eval_trig(EXACT_FL_HOL["PERM"], dense2)
    fLd_d = eval_trig(deriv_p, dense2)
    fL_pi2 = eval_trig(EXACT_FL["PERM"], math.pi / 2.0)
    fLh_pi2 = eval_trig(EXACT_FL_HOL["PERM"], math.pi / 2.0)
    rel_shift_pi2 = abs(fLh_pi2 - fL_pi2) / abs(fL_pi2)
    print(f"  [PERM(1/n) 9-harmonic exact] max|fE-ex|={max_fE_err:.2e}, max|fL-ex|={max_fL_err:.2e}, max|fL_hol-ex|={max_fLh_err:.2e}")
    print(f"  [PERM(1/n) breaking] max|fL-(fE'/2)^2|={np.max(np.abs(fL_d-fLd_d)):.6f}, max|fL-fL_hol|={np.max(np.abs(fL_d-fLh_d)):.6f}, min(fL)={np.min(fL_d):+.6f}, K_flux shift at pi/2={100*rel_shift_pi2:.2f}%")

    # PERM edge-orientation-flip invariance & 12-vertex transitivity
    rng = np.random.default_rng(12345)
    perm_flip = build_lattice("PERM", L=2, flip_mask=(rng.random(ne) < 0.5))
    he_o, hl_o = eng_p.eval_HE_HL(0.7)[:2]
    he_f, hl_f = FullLQGDualEngine(perm_flip, v_target=0, weight_fn=lambda lp: 1.0 / len(lp)).eval_HE_HL(0.7)[:2]
    assert abs(he_o - he_f) < 1e-14 and abs(hl_o - hl_f) < 1e-14
    v_vals = [FullLQGDualEngine(perm_lat, v_target=v, weight_fn=lambda lp: 1.0 / len(lp)).eval_HE_HL(0.7)[:2] for v in range(12)]
    he_sp = max(x[0] for x in v_vals) - min(x[0] for x in v_vals)
    hl_sp = max(x[1] for x in v_vals) - min(x[1] for x in v_vals)
    assert he_sp < 1e-14 and hl_sp < 1e-14
    print(f"  [PERM invariances] flip dHE={abs(he_o-he_f):.1e}, dHL={abs(hl_o-hl_f):.1e}; 12-vert spread HE={he_sp:.1e}, HL={hl_sp:.1e}  [PASS]")

    # PERM raw canonical T*SU(2)^192 Poisson-bracket cross-check
    K_raw, K_ana, Kh_ana, Kf_ana = _raw_canonical_pb_check(
        perm_lat, vert_loops_all, kappa_v, lambda lp: 1.0 / len(lp),
        [(0, [0.13, -0.27, 0.19]), (5, [-0.11, 0.08, 0.22])],
    )
    assert abs(K_raw - K_ana) < 1e-6
    print(
        f"  [PERM Raw T*SU(2)^192 PB] K_raw={K_raw:.10f}, K_ana={K_ana:.10f} "
        f"(K_hol={Kh_ana:.6f}, K_flux={Kf_ana:+.6f}), err={abs(K_raw-K_ana):.2e}  [PASS]\n"
    )


def verify_theorem_4():
    print("=" * 84)
    print("THEOREM 4: Cosmological Dynamics Across All 4 Verified Voronoi-Dual Lattices")
    print("=" * 84)
    print(
        f"  Benchmarks (beta_DL={BETA_DL:.15f}): Delta={DELTA_DL:.8f} l_Pl^2, "
        f"rho_c={RHO_C_LQC:.8f}, rho_c^I={RHO_C_I:.8f} rho_Pl, Lambda_eff^I={LAM_EFF_I:.8f} l_Pl^-2, alpha^I={ALPHA_I:.8f}"
    )

    models = [
        ("SC (mLQC-I)",  1.0,                  EXACT_FE["SC"],          EXACT_FL["SC"],          math.pi),
        ("FCC-tri3",     2.0 * math.sqrt(2.0), EXACT_FE["FCC-tri3"],    EXACT_FL["FCC-tri3"],    4.0 * math.pi),
        ("FCC-sq4",      2.0 * math.sqrt(2.0), EXACT_FE["FCC-sq4"],     EXACT_FL["FCC-sq4"],     2.0 * math.pi),
        ("FCC-all",      2.0 * math.sqrt(2.0), EXACT_FE["FCC-all"],     EXACT_FL["FCC-all"],     4.0 * math.pi),
        ("PYRO-tri3",    1.0 / math.sqrt(2.0), EXACT_FE["PYRO-tri3"],   EXACT_FL["PYRO-tri3"],   4.0 * math.pi),
        ("PYRO-hex6",    1.0 / math.sqrt(2.0), EXACT_FE["PYRO-hex6"],   EXACT_FL["PYRO-hex6"],   2.0 * math.pi),
        ("PYRO-all",     1.0 / math.sqrt(2.0), EXACT_FE["PYRO-all"],    EXACT_FL["PYRO-all"],    4.0 * math.pi),
        ("PYRO-invlen",  1.0 / math.sqrt(2.0), EXACT_FE["PYRO-invlen"], EXACT_FL["PYRO-invlen"], 4.0 * math.pi),
        ("PERM(1/n)",    math.sqrt(2.0) / 4.0, EXACT_FE["PERM"],        EXACT_FL["PERM"],        2.0 * math.pi),
        ("PERM(hol)",    math.sqrt(2.0) / 4.0, EXACT_FE["PERM"],        EXACT_FL_HOL["PERM"],    2.0 * math.pi),
        ("PERM-deriv*",  math.sqrt(2.0) / 4.0, EXACT_FE["PERM"],        trig_deriv_sq_exact(EXACT_FE["PERM"]), 2.0 * math.pi),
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
        vals = G(grid)
        sc = np.where((vals[:-1] > 0) & (vals[1:] <= 0))[0]
        th_Lam = brentq(G, grid[sc[0]], grid[sc[0] + 1], xtol=1e-15)
        res_b = minimize_scalar(lambda x: -G(x), bounds=(0.0, th_Lam), method="bounded", options={"xatol": 1e-14})
        th_b = float(res_b.x)
        G_b = float(-res_b.fun)
        Gp_Lam = dG(th_Lam)
        Gpp_Lam = d2G(th_Lam)

        rho_ratio_shape = 4.0 * (1.0 + BETA_DL**2) * G_b
        rho_ratio_area = rho_ratio_shape / g_gam
        Lam_eff = 3.0 * Gp_Lam**2 / (4.0 * BETA_DL**2 * g_gam * DELTA_DL)
        Lam_ratio_area = Lam_eff / LAM_EFF_I
        G_alp = 0.5 * Gpp_Lam

        c4E = float(Fraction(1, 24) * sum(a * Fraction(k, 2) ** 4 for k, a in fE_d.items()))
        c4L = float(Fraction(1, 24) * sum(a * Fraction(k, 2) ** 4 for k, a in fL_d.items()))
        c_rho = 3.0 * ((1.0 + BETA_DL**2) * c4L - (BETA_DL**2) * c4E) * g_gam

        pos = vals > 0
        n_sect = int(np.sum((~pos[:-1]) & pos[1:]) + (1 if pos[0] else 0))

        g2 = np.linspace(0.0, min(period, 3.0), 3000)
        fL_g2 = eval_trig(fL_d, g2)
        fE_g2 = eval_trig(fE_d, g2)
        def ga_of_b(b):
            Gb = lambda t: (1.0 + b**2) * eval_trig(fL_d, t) - (b**2) * eval_trig(fE_d, t)
            d2Gb = lambda t: (1.0 + b**2) * eval_trig_d2(fL_d, t) - (b**2) * eval_trig_d2(fE_d, t)
            v2 = (1.0 + b**2) * fL_g2 - (b**2) * fE_g2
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

    # Verify beta -> 0+ simple-zero scaling Lambda_eff/Lambda_eff^I ~ ([f_L'(th_0)]^2 / (4*g)) * beta^-2
    # on PYRO and PERM vs finite O(beta^0) limit on axial-stabilizer SC & FCC!
    print("  [beta -> 0+ asymptotic scaling: Lambda_eff/Lambda_eff^I ~ ([f_L'(th_0)]^2 / (4 g)) * beta^-2]")
    g_scan = np.linspace(0.0, 2.5, 5000)
    b_small = 1e-5
    for lbl, g_gam, fE_d, fL_d, th0_dbl in [
        ("SC",          1.0,                  EXACT_FE["SC"],          EXACT_FL["SC"],          math.pi / 2.0),
        ("FCC-tri3",    2.0 * math.sqrt(2.0), EXACT_FE["FCC-tri3"],    EXACT_FL["FCC-tri3"],    math.acos(-1.0 / 3.0)),
    ]:
        Gb = lambda t, _e=fE_d, _l=fL_d: (1.0 + b_small**2) * eval_trig(_l, t) - (b_small**2) * eval_trig(_e, t)
        dGb = lambda t, _e=fE_d, _l=fL_d: (1.0 + b_small**2) * eval_trig_d1(_l, t) - (b_small**2) * eval_trig_d1(_e, t)
        th_L = brentq(Gb, 0.5 * th0_dbl, th0_dbl, xtol=1e-15)
        lam_ratio_0 = ((1.0 + b_small**2) ** 2 * dGb(th_L) ** 2) / (4.0 * b_small**2 * g_gam)
        # Double zero f_L(th_0)=f_L'(th_0)=0 -> finite O(beta^0) limit: Lam/LamI -> f_E(th_0)*f_L''(th_0) / (2*g)
        pred_0 = eval_trig(fE_d, th0_dbl) * eval_trig_d2(fL_d, th0_dbl) / (2.0 * g_gam)
        assert abs(lam_ratio_0 - pred_0) / pred_0 < 1e-5
        print(f"    [{lbl:11s}] double zero th_0={th0_dbl:.8f} -> finite O(beta^0) limit: Lam/LamI={lam_ratio_0:.8f} (exact {pred_0:.8f})  [PASS]")
    for lbl, g_gam, fE_d, fL_d in [
        ("PYRO-tri3",   1.0 / math.sqrt(2.0), EXACT_FE["PYRO-tri3"],   EXACT_FL["PYRO-tri3"]),
        ("PYRO-hex6",   1.0 / math.sqrt(2.0), EXACT_FE["PYRO-hex6"],   EXACT_FL["PYRO-hex6"]),
        ("PYRO-all",    1.0 / math.sqrt(2.0), EXACT_FE["PYRO-all"],    EXACT_FL["PYRO-all"]),
        ("PYRO-invlen", 1.0 / math.sqrt(2.0), EXACT_FE["PYRO-invlen"], EXACT_FL["PYRO-invlen"]),
        ("PERM(1/n)",   math.sqrt(2.0) / 4.0, EXACT_FE["PERM"],        EXACT_FL["PERM"]),
    ]:
        v_sc = eval_trig(fL_d, g_scan)
        idx_z = int(np.where((v_sc[:-1] > 0) & (v_sc[1:] <= 0))[0][0])
        th0 = brentq(lambda t: eval_trig(fL_d, t), g_scan[idx_z], g_scan[idx_z + 1], xtol=1e-15)
        fLp0 = eval_trig_d1(fL_d, th0)
        fLpp0 = eval_trig_d2(fL_d, th0)
        assert fLp0 < 0
        Gb = lambda t: (1.0 + b_small**2) * eval_trig(fL_d, t) - (b_small**2) * eval_trig(fE_d, t)
        dGb = lambda t: (1.0 + b_small**2) * eval_trig_d1(fL_d, t) - (b_small**2) * eval_trig_d1(fE_d, t)
        th_L = brentq(Gb, 0.5 * th0, th0, xtol=1e-15)
        lam_ratio_b2 = ((1.0 + b_small**2) ** 2 * dGb(th_L) ** 2) / (4.0 * g_gam)
        pred_b2 = (fLp0**2) / (4.0 * g_gam)
        assert abs(lam_ratio_b2 - pred_b2) / pred_b2 < 1e-5
        print(
            f"    [{lbl:11s}] th_0={th0:.10f}, f_L'(th_0)={fLp0:+.10f}, f_L''(th_0)={fLpp0:+.10f}, "
            f"lim(b->0) G_a/G={0.5*fLpp0:+.10f}, beta^2*Lam/LamI->{pred_b2:.8f}  [PASS]"
        )

    # Verify strict negativity G_alpha^{PERM}(beta)/G in (-5, -0.07886533) across beta in [1e-4, 1e4]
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
    assert abs(ga_lim0 - (-0.078865328251)) < 1e-10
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
        assert -5.0 < ga_b < -0.078865328
    print(f"  [PERM universal anti-gravity] G_alpha/G in [{ga_min_seen:.8f}, {ga_max_seen:.8f}] subset (-5, {ga_lim0:.8f}) < 0 for beta in [1e-4,1e4]  [PASS]")

    # Massless-scalar ODE bounce verification across all 4 lattices (SC, FCC-tri3, PYRO-tri3, PERM(1/n))
    print("  [Massless-scalar ODE bounce verification]")
    for nm, g_gam, fE_d, fL_d in [
        ("SC",        1.0,                  EXACT_FE["SC"],        EXACT_FL["SC"]),
        ("FCC-tri3",  2.0 * math.sqrt(2.0), EXACT_FE["FCC-tri3"],  EXACT_FL["FCC-tri3"]),
        ("PYRO-tri3", 1.0 / math.sqrt(2.0), EXACT_FE["PYRO-tri3"], EXACT_FL["PYRO-tri3"]),
        ("PERM(1/n)", math.sqrt(2.0) / 4.0, EXACT_FE["PERM"],      EXACT_FL["PERM"]),
    ]:
        G = lambda t, _e=fE_d, _l=fL_d: (1.0 + BETA_DL**2) * eval_trig(_l, t) - (BETA_DL**2) * eval_trig(_e, t)
        dG = lambda t, _e=fE_d, _l=fL_d: (1.0 + BETA_DL**2) * eval_trig_d1(_l, t) - (BETA_DL**2) * eval_trig_d1(_e, t)
        d2G = lambda t, _e=fE_d, _l=fL_d: (1.0 + BETA_DL**2) * eval_trig_d2(_l, t) - (BETA_DL**2) * eval_trig_d2(_e, t)
        grid = np.linspace(0.0, 2.5, 2500)
        vs = [G(x) for x in grid]
        iz = [i for i in range(len(vs) - 1) if vs[i] > 0 and vs[i + 1] <= 0][0]
        th_Lam = brentq(G, grid[iz], grid[iz + 1], xtol=1e-15)
        th_b = float(minimize_scalar(lambda x: -G(x), bounds=(0.0, th_Lam), method="bounded", options={"xatol": 1e-14}).x)
        scale = BETA_DL * math.sqrt(g_gam * DELTA_DL)

        sol_fwd = solve_ivp(lambda t, y: [-3.0 * G(y[0]) / scale, 1.5 * dG(y[0]) / scale], [0.0, 25.0], [th_b, 0.0], rtol=1e-12, atol=1e-14)
        inv_fwd = float(np.max(np.abs(np.exp(2.0 * sol_fwd.y[1]) * np.array([G(x) for x in sol_fwd.y[0]]) / G(th_b) - 1.0)))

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

        sol_bwd = solve_ivp(rhs_bwd, [0.0, -25.0], [math.log(th_Lam - th_b), 0.0], rtol=1e-13, atol=1e-15)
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
    print("=" * 84)
    print("THEOREM 5: Exact All-Order Peter-Weyl Volume Fluctuations Across SC, FCC, PYRO, PERM")
    print("=" * 84)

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
            return np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], dtype=float)
        if name == "FCC":
            ds = []
            for s1 in (-1, 1):
                for s2 in (-1, 1):
                    ds.extend([[s1, s2, 0], [s1, 0, s2], [0, s1, s2]])
            return np.array(ds, dtype=float) / math.sqrt(2.0)
        if name == "PYRO":
            return np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0], [0, -1, -1], [-1, 0, -1], [-1, -1, 0]], dtype=float) / math.sqrt(2.0)
        if name == "PERM":
            return np.array([[0, 1, -1], [0, 1, 1], [1, -1, 0], [-1, -1, 0]], dtype=float) / math.sqrt(2.0)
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
    assert abs((m2[0] - P) / t2 - (-0.5 * (1.0 / math.tanh(P) - 1.0 / P))) < 1e-11
    for name, z, chi, c_coth_exp, c_p2_exp in [
        ("SC",   6,  Fraction(0, 1), Fraction(-3, 4),   Fraction(21, 32)),
        ("FCC",  12, Fraction(0, 1), Fraction(-3, 4),   Fraction(45, 64)),
        ("PYRO", 6,  Fraction(1, 2), Fraction(-51, 64), Fraction(21, 32)),
        ("PERM", 4,  Fraction(1, 9), Fraction(-49, 64), Fraction(39, 64)),
    ]:
        EQ_1, EQ2_1 = exact_Q_var(name, P, t1, *m1)
        EQ_2, EQ2_2 = exact_Q_var(name, P, t2, *m2)
        v1 = (EQ2_1 / EQ_1**2 - 1.0) / t1
        v2 = (EQ2_2 / EQ_2**2 - 1.0) / t2
        v_rich = (t1 * v2 - t2 * v1) / (t1 - t2)
        pred = (9.0 / (2.0 * z)) * (1.0 / P**2) * (1.0 + float(chi) * P / math.tanh(P))
        assert abs(v_rich - pred) < 1e-6, f"{name}: v_rich={v_rich} vs pred={pred}"
        c_coth = Fraction(-3, 4) - Fraction(9, 16 * z) * chi
        c_p2 = Fraction(3, 4) * (1 - Fraction(3, 4 * z))
        assert c_coth == c_coth_exp and c_p2 == c_p2_exp
        print(
            f"  [{name:4s}] z={z:2d}, chi={float(chi):.4f}: Rich_var/t={v_rich:.10f} (exact={pred:.10f}, err={abs(v_rich-pred):.1e}) | "
            f"dV/V = ({c_coth})*t*coth(P)/P + ({c_p2})*t/P^2  [PASS]"
        )

    # Large-volume P=12 scaling check: controlled same-valence PYRO (z=6, chi=1/2) vs SC (z=6, chi=0), plus PERM (z=4, chi=1/9)
    P_hi = 12.0
    mh1, mh2 = single_edge_moments(P_hi, t1), single_edge_moments(P_hi, t2)
    vr_hi = {}
    for name, z, chi in [("SC", 6, 0.0), ("PYRO", 6, 0.5), ("PERM", 4, 1.0 / 9.0)]:
        eq1, eq2_1 = exact_Q_var(name, P_hi, t1, *mh1)
        eq2, eq2_2 = exact_Q_var(name, P_hi, t2, *mh2)
        vr = (t1 * ((eq2_2 / eq2**2 - 1.0) / t2) - t2 * ((eq2_1 / eq1**2 - 1.0) / t1)) / (t1 - t2)
        pr = (9.0 / (2.0 * z)) * (1.0 / P_hi**2) * (1.0 + chi * P_hi / math.tanh(P_hi))
        assert abs(vr - pr) < 1e-6, f"P=12 {name}: {vr} vs {pr}"
        vr_hi[name] = vr
    ratio_pyro_sc = vr_hi["PYRO"] / vr_hi["SC"]
    ratio_perm_sc = vr_hi["PERM"] / vr_hi["SC"]
    assert abs(ratio_pyro_sc - (1.0 + 0.5 * P_hi / math.tanh(P_hi))) < 1e-4
    assert abs(ratio_perm_sc - 1.5 * (1.0 + P_hi / (9.0 * math.tanh(P_hi)))) < 1e-4
    print(
        f"  [Large-volume P=12 scaling] PYRO/SC (same z=6) = {ratio_pyro_sc:.4f}x (exact 7.0000x); "
        f"PERM/SC = {ratio_perm_sc:.4f}x (exact 3.5000x; PERM transverse factor 2.3333x)  [PASS]\n"
    )


def main():
    t0 = time.perf_counter()
    lats = verify_theorem_1()
    t1 = time.perf_counter()
    verify_theorem_2(lats)
    t2 = time.perf_counter()
    verify_theorem_3(lats)
    t3 = time.perf_counter()
    verify_theorem_4()
    t4 = time.perf_counter()
    verify_theorem_5()
    t5 = time.perf_counter()
    print("=" * 84)
    print(
        f"ALL 5 THEOREMS, 3D VORONOI AUDIT, & RAW PB CHECKS PASSED IN {t5 - t0:.2f} s "
        f"(T1:{t1-t0:.1f}s T2:{t2-t1:.1f}s T3:{t3-t2:.1f}s T4:{t4-t3:.1f}s T5:{t5-t4:.1f}s; exit 0)"
    )
    print("=" * 84)


if __name__ == "__main__":
    main()
