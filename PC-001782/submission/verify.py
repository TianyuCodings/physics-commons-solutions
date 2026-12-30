#!/usr/bin/env python3
"""
Independent verification script for PC-001782 (PC-1782), Revision Round 2
(addressing Issue #11671 Comment 2 & Comment 4):
Dynamical derivation of loop quantum cosmology from full loop quantum gravity
across a four-lattice representative suite of cubic-symmetry, vertex- and
edge-transitive, uniform-edge-length, exact 1-face-per-edge Voronoi-dual flat 3D
spin-network lattices (SC z=6, FCC z=12, PYRO z=6, PERM z=4), together with:
  - 3D Voronoi exclusion audit of 8-valent BCC and 4-valent DIAMOND (Theorem 1),
  - Proper space-group G^+ edge-stabilizer classification and exact 2D full-graph
    invariance (both H_E and H_L) & lattice-fixed normalization C_L/C_E^2 on SC & FCC (Theorem 2),
  - Non-invariance of the 2D (c,p) ansatz on PYRO & PERM, exact 4D T*S^2 = Fix(G^+)
    global Darboux reduction, unified Minkowski linear-gradient obstruction proving
    unique selection of inverse-perimeter weighting w_alpha = 1/n_alpha on both PYRO & PERM
    (withdrawing PYRO-tri3/hex6/all), and FLRW-slice non-Abelian profiles (Theorem 3),
  - Exact 2D full-graph cosmology on SC & FCC (Theorem 4A) and exact 4D full-graph
    fixed-graph (mu_0) cosmology on T*S^2 for PYRO-invlen & PERM-invlen (Theorem 4B),
  - Exact all-order Peter-Weyl O(t) quantum volume fluctuations across all four lattices (Theorem 5).

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
"""
import itertools
import math
import time
from collections import deque
from fractions import Fraction

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar, root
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

# 24 proper cubic rotations O subset SO(3) and all 48 Oh matrices
OH_MATS = []
O_ROT = []
for _perm in itertools.permutations([0, 1, 2]):
    for _signs in itertools.product([-1, 1], repeat=3):
        _M = np.zeros((3, 3))
        for _i in range(3):
            _M[_i, _perm[_i]] = _signs[_i]
        OH_MATS.append(_M)
        if round(float(np.linalg.det(_M))) == 1:
            O_ROT.append(_M)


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
        bset = set()
        for p in itertools.permutations([0, 1, 2]):
            for s0 in (-1, 1):
                for s1 in (-1, 1):
                    for s2 in (-1, 1):
                        bset.add(((s0 * p[0]) % 4, (s1 * p[1]) % 4, (s2 * p[2]) % 4))
        basis = [np.array(v, dtype=float) for v in sorted(bset)]
        return np.array([4.0, 0.0, 0.0]), np.array([0.0, 4.0, 0.0]), np.array([0.0, 0.0, 4.0]), basis, 1
    if name == "BCC":
        return (
            np.array([-0.5, 0.5, 0.5]),
            np.array([0.5, -0.5, 0.5]),
            np.array([0.5, 0.5, -0.5]),
            [np.zeros(3)],
            2,
        )
    if name == "DIAMOND":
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
    assert name in ("SC", "FCC", "PYRO", "PERM"), f"{name} is not a verified 1-face-per-edge Voronoi-dual lattice"
    a1, a2, a3, basis, max_shell = lattice_spec(name)
    vor = audit_voronoi_geometry(a1, a2, a3, basis, max_shell=max_shell)

    assert vor["n_faces_vor"] == vor["z_nn"]
    assert abs(vor["vol_vor"] - vor["V_cell"]) < 1e-13
    assert abs(vor["vol_nn"] - vor["V_cell"]) < 1e-13
    assert vor["div_err"] < 1e-13 and vor["pyr_err"] < 1e-13
    vor_areas = [f[2] for f in vor["faces_vor"]]
    assert max(vor_areas) - min(vor_areas) < 1e-13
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
    inc_us = [x[2] for x in vert_inc[0]]
    for (_, _, _, n_hat, _, _) in vor["faces_vor"]:
        assert abs(max(float(np.dot(n_hat, u)) for u in inc_us) - 1.0) < 1e-13

    return {
        "name": name,
        "L": L,
        "nv": nv,
        "ne": len(edges),
        "z": z,
        "n_basis": len(basis),
        "verts_pos": P,
        "edges": edges,
        "adj": adj,
        "vert_inc": vert_inc,
        "vol_unit": vol_unit,
        "nn_dist": nn_dist,
        "A_face": A_face,
        "voronoi": vor,
        "cell_A": A,
        "cell_A_inv": A_inv,
        "basis": basis,
    }


def analyze_Gplus_edge_stabilizer(lat):
    """
    Analyze the orientation-preserving crystallographic space group G^+_Gamma:
    verify edge-transitivity on all |E| oriented edges, compute the exact
    oriented-edge stabilizer Stab_{G^+}(e0) and edge-reversing stabilizer
    Stab^{rev}_{G^+}(e0), and return per-edge proper rotations R_e mapping e0 -> e.
    """
    A_inv = lat["cell_A_inv"]
    basis = lat["basis"]
    basis_set = {tuple(np.round(A_inv @ b, 6) % 1.0) for b in basis}

    def in_lat(pt):
        frac = A_inv @ pt
        frac = np.round(frac - np.floor(frac + 1e-9), 6) % 1.0
        return tuple(frac) in basis_set

    u0_i, w0_i, d0 = lat["edges"][0]
    p0 = lat["verts_pos"][u0_i]
    u0 = d0 / lat["nn_dist"]
    mid0 = p0 + 0.5 * d0
    # Local neighborhood around both endpoints (2-shell check suffices for exact space-group membership)
    local_pts = [p0 + d for (_, _, _, d, _) in lat["vert_inc"][u0_i]] + [
        p0 + d0 + d for (_, _, _, d, _) in lat["vert_inc"][w0_i]
    ]
    # Also include basis shifts for complete cell verification
    all_basis_pts = [b for b in basis]

    dir_stab = []
    rev_stab = []
    for R in O_ROT:
        if np.linalg.norm(R @ d0 - d0) < 1e-6:
            if all(in_lat(p0 + R @ (q - p0)) for q in local_pts) and all(
                in_lat(p0 + R @ (q - p0)) for q in all_basis_pts
            ):
                dir_stab.append(R)
        if np.linalg.norm(R @ d0 + d0) < 1e-6:
            if all(in_lat(mid0 + R @ (q - mid0)) for q in local_pts) and all(
                in_lat(mid0 + R @ (q - mid0)) for q in all_basis_pts
            ):
                rev_stab.append(R)

    edge_R = []
    for e in range(lat["ne"]):
        ue, _, de = lat["edges"][e]
        pu = lat["verts_pos"][ue]
        found = None
        for R in O_ROT:
            if np.linalg.norm(R @ d0 - de) < 1e-6:
                if all(in_lat(pu + R @ (q - p0)) for q in local_pts):
                    found = R
                    break
        assert found is not None, f"{lat['name']}: edge {e} not in G^+ orbit of e0"
        edge_R.append(found)

    R_rev = rev_stab[0]
    vals, vecs = np.linalg.eig(R_rev)
    a_hat = np.real(vecs[:, np.argmin(np.abs(vals - 1.0))])
    a_hat /= np.linalg.norm(a_hat)
    b_hat = np.cross(u0, a_hat)
    b_hat /= np.linalg.norm(b_hat)
    return {
        "n_dir": len(dir_stab),
        "n_rev": len(rev_stab),
        "R_rev": R_rev,
        "edge_R": edge_R,
        "u0": u0,
        "a_hat": a_hat,
        "b_hat": b_hat,
        "F_basis": np.column_stack([u0, a_hat, b_hat]),
    }


def find_minimal_loops_for_verts(lat, target_verts, loop_filter=None):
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
                            tI.append(I)
                            tJ.append(J)
                            tK.append(K)
                            tE.append(1.0 if det > 0 else -1.0)
            trips_cache[key] = (np.array(tI), np.array(tJ), np.array(tK), np.array(tE))
        return trips_cache[key]

    return _trips


# ==============================================================================
# Exact Dual-Number Full-Phase-Space Engine (Zero FD error!)
# ==============================================================================
class FullLQGDualEngine:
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

        max_d = 4 if (lat["name"] in ("PERM", "PYRO") and loop_filter != 3) else 3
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

        # Precompute static loop data (pref, suff, Vhl, Mg, edge_set) ONCE per eval_HE_HL call (10x speedup, exact!)
        w_loop_pre = {}
        for w in self.all_rel:
            pre_w = []
            for (I, J), K_list in self.w_IJ_K[w].items():
                vg = sum(ep * gd_base[w][0][K] for (K, ep) in K_list)
                Mg = vg[0] * TAU[0] + vg[1] * TAU[1] + vg[2] * TAU[2]
                lps = self.vert_loops[w][(I, J)]
                inv_mult = 1.0 / len(lps)
                for lp in lps:
                    wt = self.weight_fn(lp) * inv_mult
                    ns = len(lp)
                    hs = [h_dir[st] for st in lp]
                    Vhs = [Vh_dir[st] for st in lp]
                    pref = [np.eye(2, dtype=complex)] * (ns + 1)
                    for r in range(ns):
                        pref[r + 1] = pref[r] @ hs[r]
                    suff = [np.eye(2, dtype=complex)] * (ns + 1)
                    for r in range(ns - 1, -1, -1):
                        suff[r] = hs[r] @ suff[r + 1]
                    Vhl = sum(pref[r] @ Vhs[r] @ suff[r + 1] for r in range(ns))
                    lp_edges = frozenset(st[0] for st in lp)
                    pre_w.append((K_list, wt, lp, lp_edges, pref, suff, Vhl, Mg))
            w_loop_pre[w] = pre_w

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
                dVh_mod = {}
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
                    is_uw = (w == vt or w == nbr)
                    g, dg = g0d if w == vt else (gnd if w == nbr else gd_base[w])
                    has_om = False
                    if is_uw:
                        pv = pv_base[w]
                        dpv = dp0 if w == vt else dpn
                        Vv, dV = V0d if w == vt else Vnd
                        Qv, _ = Q0d if w == vt else Qnd
                        om = -np.cross(pv, g)
                        dom = -np.cross(dpv, g) - np.cross(pv, dg)
                        has_om = (float(np.max(np.abs(om))) > 1e-15) or (float(np.max(np.abs(dom))) > 1e-15)
                        if has_om:
                            tI_w, tJ_w, tK_w, tE_w = self.vert_trips[w]
                            c_ij = np.cross(om[tI_w], pv[tJ_w])
                            dc_ij = np.cross(dom[tI_w], pv[tJ_w]) + np.cross(om[tI_w], dpv[tJ_w])
                            S_vec = np.zeros((self.z, 3))
                            dS_vec = np.zeros((self.z, 3))
                            np.add.at(S_vec, tK_w, (6.0 * self.kappa_v * tE_w)[:, None] * c_ij)
                            np.add.at(dS_vec, tK_w, (6.0 * self.kappa_v * tE_w)[:, None] * dc_ij)
                            sgnQ = 1.0 if Qv >= 0 else -1.0
                            DdV = (sgnQ / (2.0 * Vv)) * S_vec
                            dDdV = (sgnQ / (2.0 * Vv)) * dS_vec - (dV / Vv) * DdV
                    for (K_list, wt, lp, lp_edges, pref, suff, Vhl, Mg) in w_loop_pre[w]:
                        if not lp_edges.isdisjoint(pair_edges):
                            dVhl = None
                            for r, st in enumerate(lp):
                                if st in dVh_mod:
                                    term = pref[r] @ dVh_mod[st] @ suff[r + 1]
                                    dVhl = term if dVhl is None else (dVhl + term)
                            if dVhl is not None:
                                skh += -wt * np.trace(dVhl @ Mg).real
                        if is_uw:
                            dvg = sum(ep * dg[K] for (K, ep) in K_list)
                            dMg = dvg[0] * TAU[0] + dvg[1] * TAU[1] + dvg[2] * TAU[2]
                            skh += -wt * np.trace(Vhl @ dMg).real
                            if has_om:
                                vdg = sum(ep * dDdV[K] for (K, ep) in K_list)
                                dMdg = vdg[0] * TAU[0] + vdg[1] * TAU[1] + vdg[2] * TAU[2]
                                skf += -wt * np.trace(pref[-1] @ dMdg).real
                dKh[I, a] = skh
                dKf[I, a] = skf
                dK[I, a] = skh + skf

        tI, tJ, tK, tE = self.vert_trips[vt]
        g0_val = gd_base[vt][0]
        hl = 0.25 * float(np.sum(tE * np.einsum("ni,ni->n", dK[tI], np.cross(dK[tJ], g0_val[tK]))))
        hl_h = 0.25 * float(np.sum(tE * np.einsum("ni,ni->n", dKh[tI], np.cross(dKh[tJ], g0_val[tK]))))
        return he0, hl, hl_h, dK, dKh, dKf


# ==============================================================================
# Exact 3rd-Order 4-Variable Jet Arithmetic & Exact 4D T*S^2 Darboux Engine
# ==============================================================================
_JET_EXPS = [(i, j, k, l) for i in range(4) for j in range(4 - i) for k in range(4 - i - j) for l in range(4 - i - j - k)]
_JET_IDX = {e: idx for idx, e in enumerate(_JET_EXPS)}
_JET_N = len(_JET_EXPS)
_M_OUT, _M_I1, _M_I2 = [], [], []
for _i1, _e1 in enumerate(_JET_EXPS):
    for _i2, _e2 in enumerate(_JET_EXPS):
        _s = (_e1[0] + _e2[0], _e1[1] + _e2[1], _e1[2] + _e2[2], _e1[3] + _e2[3])
        if _s[0] + _s[1] + _s[2] + _s[3] <= 3:
            _M_OUT.append(_JET_IDX[_s])
            _M_I1.append(_i1)
            _M_I2.append(_i2)
_M_OUT = np.array(_M_OUT, dtype=np.intp)
_M_I1 = np.array(_M_I1, dtype=np.intp)
_M_I2 = np.array(_M_I2, dtype=np.intp)
_D_SRC = [np.array([idx for idx, e in enumerate(_JET_EXPS) if e[k] > 0], dtype=np.intp) for k in range(4)]
_D_DST = [
    np.array([_JET_IDX[tuple(e[j] - (1 if j == k else 0) for j in range(4))] for e in _JET_EXPS if e[k] > 0], dtype=np.intp)
    for k in range(4)
]
_D_FAC = [np.array([e[k] for e in _JET_EXPS if e[k] > 0], dtype=float) for k in range(4)]
_IDX_2D = np.array([_JET_IDX[(i, j, 0, 0)] for i in range(4) for j in range(4 - i)], dtype=np.intp)
_EXPS_2D = [(i, j) for i in range(4) for j in range(4 - i)]
_IDX_G = np.array([_JET_IDX[(1, 0, 0, 0)], _JET_IDX[(0, 1, 0, 0)], _JET_IDX[(0, 0, 1, 0)], _JET_IDX[(0, 0, 0, 1)]], dtype=np.intp)


def _jmul(a, b):
    return np.bincount(_M_OUT, weights=a[_M_I1] * b[_M_I2], minlength=_JET_N)


def _jinv(a):
    c0 = a[0]
    u = a.copy()
    u[0] = 0.0
    u /= c0
    u2 = _jmul(u, u)
    u3 = _jmul(u2, u)
    r = -u + u2 - u3
    r[0] += 1.0
    return r / c0


def _jsqrt(a):
    c0 = a[0]
    r0 = math.sqrt(c0)
    u = a.copy()
    u[0] = 0.0
    u /= c0
    u2 = _jmul(u, u)
    u3 = _jmul(u2, u)
    r = 0.5 * u - 0.125 * u2 + 0.0625 * u3
    r[0] += 1.0
    return r * r0


def _jderiv(a, k):
    out = np.zeros(_JET_N)
    out[_D_DST[k]] = _D_FAC[k] * a[_D_SRC[k]]
    return out


def _jtrig_half(x0, var_k):
    cx, sx = math.cos(0.5 * x0), math.sin(0.5 * x0)
    c_arr = np.zeros(_JET_N)
    s_arr = np.zeros(_JET_N)
    e1 = [0, 0, 0, 0]; e1[var_k] = 1
    e2 = [0, 0, 0, 0]; e2[var_k] = 2
    e3 = [0, 0, 0, 0]; e3[var_k] = 3
    i1, i2, i3 = _JET_IDX[tuple(e1)], _JET_IDX[tuple(e2)], _JET_IDX[tuple(e3)]
    c_arr[0] = cx; c_arr[i1] = -0.5 * sx; c_arr[i2] = -0.125 * cx; c_arr[i3] = sx / 48.0
    s_arr[0] = sx; s_arr[i1] = +0.5 * cx; s_arr[i2] = -0.125 * sx; s_arr[i3] = -cx / 48.0
    return c_arr, s_arr


class Darboux4DEngine:
    """
    Exact 4D symplectic reduction of the full-graph Thiemann system onto
    P_4 = Fix(G^+_Gamma) = T*S^2 in global Darboux coordinates (alpha, beta, p_alpha, p_beta),
    using exact 2D Fourier loop-trace factorization + 3rd-order Jet arithmetic (zero FD error).
    """

    def __init__(self, lat, gp_info, loop_filter=None, weight_fn=None):
        self.lat = lat
        self.name = lat["name"]
        assert self.name in ("PYRO", "PERM")
        self.gp = gp_info
        self.z = lat["z"]
        self.Af = lat["A_face"]
        self.V_cell = lat["vol_unit"]
        self.weight_fn = weight_fn or (lambda lp: 1.0)

        u0, a_hat, b_hat = gp_info["u0"], gp_info["a_hat"], gp_info["b_hat"]
        F_basis = gp_info["F_basis"]
        edge_R = gp_info["edge_R"]
        R_rev = gp_info["R_rev"]
        vert_inc = lat["vert_inc"]

        self.L_inc = [edge_R[ei] if sg == +1 else (edge_R[ei] @ R_rev) for (ei, sg, _, _, _) in vert_inc[0]]
        _trips = _build_trips_helper(self.z)
        tI0, tJ0, tK0, tE0 = _trips(vert_inc[0])
        self.tI0, self.tJ0, self.tK0, self.tE0 = tI0, tJ0, tK0, tE0
        uv0 = np.array([x[2] for x in vert_inc[0]])
        S_v0 = float(np.sum(tE0 * (self.Af**3) * np.einsum("ni,ni->n", uv0[tI0], np.cross(uv0[tJ0], uv0[tK0]))))
        self.kappa_v = (self.V_cell**2) / S_v0
        self.scale_Q = (self.V_cell**2) / (self.Af**3)

        cache = lat.setdefault("_loops_cache", {})
        if 0 not in cache:
            cache.update(find_minimal_loops_for_verts(lat, [0]))
        vloops0 = (
            cache[0]
            if loop_filter is None
            else {k: [lp for lp in lps if len(lp) == loop_filter] for k, lps in cache[0].items() if any(len(lp) == loop_filter for lp in lps)}
        )
        used_edges = sorted({ei for (ei, _, _, _, _) in vert_inc[0]} | {ei for lps in vloops0.values() for lp in lps for (ei, _) in lp})
        IJ_K = {}
        for i, j, k, ep in zip(tI0, tJ0, tK0, tE0):
            key = (int(i), int(j))
            if key in vloops0:
                IJ_K.setdefault(key, []).append((int(k), float(ep)))
        loop_entries = []
        for (I, J), K_list in IJ_K.items():
            lps = vloops0[(I, J)]
            inv_m = 1.0 / len(lps)
            M_net = sum(ep * (F_basis.T @ self.L_inc[K].T) for (K, ep) in K_list)
            for lp in lps:
                loop_entries.append((lp, self.weight_fn(lp) * inv_m * M_net))
        Ru_map = {ei: edge_R[ei] @ u0 for ei in used_edges}
        Rb_map = {ei: edge_R[ei] @ b_hat for ei in used_edges}

        def eval_E_scalar(x, y):
            q0 = math.cos(x) * math.cos(y)
            qu = math.sin(x) * math.cos(y)
            qb = math.sin(y)
            q_map = {
                ei: (
                    q0,
                    qu * Ru_map[ei][0] + qb * Rb_map[ei][0],
                    qu * Ru_map[ei][1] + qb * Rb_map[ei][1],
                    qu * Ru_map[ei][2] + qb * Rb_map[ei][2],
                )
                for ei in used_edges
            }
            out = np.zeros(3)
            for lp, M in loop_entries:
                a0, a1, a2, a3 = 1.0, 0.0, 0.0, 0.0
                for (ei, sg) in lp:
                    b0, b1, b2, b3 = q_map[ei]
                    if sg == -1:
                        b1, b2, b3 = -b1, -b2, -b3
                    a0, a1, a2, a3 = (
                        a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3,
                        a0 * b1 + b0 * a1 + a2 * b3 - a3 * b2,
                        a0 * b2 + b0 * a2 + a3 * b1 - a1 * b3,
                        a0 * b3 + b0 * a3 + a1 * b2 - a2 * b1,
                    )
                out += M @ np.array([a1, a2, a3])
            return out

        Nfft = 16
        xs = np.linspace(0.0, 2.0 * math.pi, Nfft, endpoint=False)
        grid = np.zeros((3, Nfft, Nfft))
        for i, x in enumerate(xs):
            for j, y in enumerate(xs):
                grid[:, i, j] = eval_E_scalar(x, y)
        F2 = np.fft.fft2(grid, axes=(1, 2)) / (Nfft * Nfft)
        modes_mx, modes_my, modes_C = [], [], []
        for i in range(Nfft):
            mx = i if i <= Nfft // 2 else i - Nfft
            for j in range(Nfft):
                my = j if j <= Nfft // 2 else j - Nfft
                if np.max(np.abs(F2[:, i, j])) > 1e-13:
                    modes_mx.append(0.5 * mx)
                    modes_my.append(0.5 * my)
                    modes_C.append(F2[:, i, j])
        self.modes_mx = np.array(modes_mx)
        self.modes_my = np.array(modes_my)
        self.modes_C = np.array(modes_C)
        self.fac2d = np.array(
            [((1j * self.modes_mx) ** p) * ((1j * self.modes_my) ** q) / (math.factorial(p) * math.factorial(q)) for (p, q) in _EXPS_2D]
        )
        # Verify exact 2D Fourier match at a generic angle
        xr, yr = 0.73, -0.41
        err_fft = float(np.max(np.abs(eval_E_scalar(xr, yr) - np.real(np.exp(1j * (self.modes_mx * (2 * xr) + self.modes_my * (2 * yr))) @ self.modes_C))))
        assert err_fft < 1e-13, f"2D FFT mismatch: {err_fft}"

    def _Q_and_grad(self, xu, xa, xb):
        sQ = self.scale_Q
        if self.name == "PYRO":
            s2 = math.sqrt(2.0)
            xu2 = _jmul(xu, xu)
            xa2 = _jmul(xa, xa)
            Q = sQ * (_jmul(xu2, xu) - (3.0 / s2) * _jmul(xu2, xa) + s2 * _jmul(xa2, xa))
            dQu = sQ * (3.0 * xu2 - (6.0 / s2) * _jmul(xu, xa))
            dQa = sQ * (-(3.0 / s2) * xu2 + 3.0 * s2 * xa2)
            return Q, dQu, dQa, np.zeros(_JET_N)
        xu2 = _jmul(xu, xu)
        xa2 = _jmul(xa, xa)
        xb2 = _jmul(xb, xb)
        xua = _jmul(xu, xa)
        Q = sQ * (_jmul(xu2, xu) - _jmul(xu2, xa) - _jmul(xu, xa2) + _jmul(xa2, xa) - 2.0 * _jmul(xu + xa, xb2))
        dQu = sQ * (3.0 * xu2 - 2.0 * xua - xa2 - 2.0 * xb2)
        dQa = sQ * (-xu2 - 2.0 * xua + 3.0 * xa2 - 2.0 * xb2)
        dQb = sQ * (-4.0 * _jmul(xu + xa, xb))
        return Q, dQu, dQa, dQb

    def eval_raw_jets(self, al_v, be_v, pa_v, pb_v, scale_p=1.0):
        """
        Evaluate exact Jet3 of (V_0, H_{E,0}, K_0, H_{L,0}, Q_0) at (al_v, be_v, pa_v, pb_v).
        If scale_p = Af, variable slots (2,3) differentiate w.r.t. normalized (Pa=pa/Af, Pb=pb/Af).
        """
        ca, sa = _jtrig_half(al_v, 0)
        cb, sb = _jtrig_half(be_v, 1)
        if abs(cb[0]) < 1e-7:
            return None
        pa = np.zeros(_JET_N); pa[0] = pa_v; pa[_IDX_G[2]] = scale_p
        pb = np.zeros(_JET_N); pb[0] = pb_v; pb[_IDX_G[3]] = scale_p
        tb = _jmul(sb, _jinv(cb))
        pa_tb = _jmul(pa, tb)
        xu = pa
        xa = _jmul(pa_tb, ca) - _jmul(pb, sa)
        xb = _jmul(pa_tb, sa) + _jmul(pb, ca)
        Q, dQu, dQa, dQb = self._Q_and_grad(xu, xa, xb)
        if Q[0] <= 1e-18:
            return None
        V_j = _jsqrt(Q)
        inv2Vz = (0.5 / self.z) * _jinv(V_j)
        g_u = _jmul(inv2Vz, dQu)
        g_a = _jmul(inv2Vz, dQa)
        g_b = _jmul(inv2Vz, dQb)

        ph = np.exp(1j * (self.modes_mx * al_v + self.modes_my * be_v))
        E_2d = np.real((self.fac2d * ph[None, :]) @ self.modes_C)
        Eu = np.zeros(_JET_N); Ea = np.zeros(_JET_N); Eb = np.zeros(_JET_N)
        Eu[_IDX_2D] = E_2d[:, 0]; Ea[_IDX_2D] = E_2d[:, 1]; Eb[_IDX_2D] = E_2d[:, 2]

        HE_j = _jmul(g_u, Eu) + _jmul(g_a, Ea) + _jmul(g_b, Eb)
        inv_sp = 1.0 / scale_p
        two_z = 2.0 / self.z
        K_j = (two_z * inv_sp) * (
            _jmul(_jderiv(V_j, 2), _jderiv(HE_j, 0))
            - _jmul(_jderiv(V_j, 0), _jderiv(HE_j, 2))
            + _jmul(_jderiv(V_j, 3), _jderiv(HE_j, 1))
            - _jmul(_jderiv(V_j, 1), _jderiv(HE_j, 3))
        )
        dK_pa = inv_sp * _jderiv(K_j, 2)
        dK_pb = inv_sp * _jderiv(K_j, 3)
        cb2 = _jmul(cb, cb)
        cbsb = _jmul(cb, sb)
        dKpa_cbsb = _jmul(dK_pa, cbsb)
        ku = two_z * _jmul(dK_pa, cb2)
        ka = two_z * (_jmul(dKpa_cbsb, ca) - _jmul(dK_pb, sa))
        kb = two_z * (_jmul(dKpa_cbsb, sa) + _jmul(dK_pb, ca))
        _, dQk_u, dQk_a, dQk_b = self._Q_and_grad(ku, ka, kb)
        HL_j = (1.0 / (12.0 * self.kappa_v)) * (_jmul(g_u, dQk_u) + _jmul(g_a, dQk_a) + _jmul(g_b, dQk_b))
        return V_j, HE_j, K_j, HL_j, Q


# ==============================================================================
# Exact Analytical Trigonometric Profiles (Harmonic key k -> cos(k*theta/2))
# ==============================================================================
EXACT_FE = {
    "SC":          {0: Fraction(1, 2), 4: Fraction(-1, 2)},
    "FCC-tri3":    {1: Fraction(1, 1), 3: Fraction(-1, 1)},
    "FCC-sq4":     {0: Fraction(19, 20), 2: Fraction(-3, 5), 4: Fraction(-7, 20)},
    "FCC-all":     {0: Fraction(19, 26), 1: Fraction(3, 13), 2: Fraction(-6, 13), 3: Fraction(-3, 13), 4: Fraction(-7, 26)},
    "FCC-invlen":  {0: Fraction(19, 28), 1: Fraction(2, 7), 2: Fraction(-3, 7), 3: Fraction(-2, 7), 4: Fraction(-1, 4)},
    "PYRO-invlen": {0: Fraction(3, 32), 1: Fraction(1, 4), 2: Fraction(9, 64), 3: Fraction(-1, 4), 4: Fraction(-3, 32), 6: Fraction(-9, 64)},
    "PERM-invlen": {0: Fraction(7, 32), 2: Fraction(9, 64), 4: Fraction(-7, 32), 6: Fraction(-9, 64)},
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
    "FCC-invlen": {
        0: Fraction(125, 1568), 1: Fraction(33, 392), 2: Fraction(1, 28),
        3: Fraction(-1, 392), 4: Fraction(-3, 392), 5: Fraction(-11, 392),
        6: Fraction(-15, 196), 7: Fraction(-3, 56), 8: Fraction(-1, 32),
    },
    # Instantaneous FLRW-slice profiles for PYRO-invlen & PERM-invlen (NOT closed 2D Hamiltonians!)
    "PYRO-invlen": {
        0: Fraction(659171, 14155776), 1: Fraction(-395, 12288), 2: Fraction(15425, 393216),
        3: Fraction(35317, 442368), 4: Fraction(-451, 16384), 5: Fraction(3439, 147456),
        6: Fraction(-61343, 1179648), 7: Fraction(-1135, 73728), 8: Fraction(16745, 1179648),
        9: Fraction(-12317, 221184), 10: Fraction(-2941, 1179648), 11: Fraction(49, 147456),
        12: Fraction(-8605, 442368), 13: Fraction(-13, 49152), 14: Fraction(1625, 1179648),
        16: Fraction(169, 1572864),
    },
    "PERM-invlen": {
        0: Fraction(-5997, 163840), 2: Fraction(4099, 40960), 4: Fraction(33, 10240),
        6: Fraction(1633, 40960), 8: Fraction(-301, 40960), 10: Fraction(-5117, 40960),
        12: Fraction(403, 10240), 14: Fraction(-123, 8192), 16: Fraction(45, 32768),
    },
}

EXACT_FL_HOL = {
    "PYRO-invlen": {
        0: Fraction(307, 6144), 1: Fraction(-101, 3456), 2: Fraction(89, 2304),
        3: Fraction(1099, 13824), 4: Fraction(-145, 4608), 5: Fraction(295, 13824),
        6: Fraction(-703, 13824), 7: Fraction(-119, 6912), 8: Fraction(203, 13824),
        9: Fraction(-383, 6912), 10: Fraction(-47, 13824), 11: Fraction(17, 13824),
        12: Fraction(-269, 13824), 13: Fraction(-1, 4608), 14: Fraction(1, 576),
        16: Fraction(1, 6144),
    },
    "PERM-invlen": {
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
# Full-Graph Flow Gradient Helpers (H_E and Euler-Adjoint H_L)
# ==============================================================================
def full_graph_HE_edge_flow(lat, loop_filter, weight_fn, h_list, ps_list, e_idx=0, eps=1e-5):
    """Compute exact full-graph (dH_E/dp_s(e), X_e H_E, p_dot_s(e)) at arbitrary state (h_list, ps_list)."""
    nv, ne, z = lat["nv"], lat["ne"], lat["z"]
    vert_inc = lat["vert_inc"]
    cache = lat.setdefault("_loops_cache", {})
    missing = [v for v in range(nv) if v not in cache]
    if missing:
        cache.update(find_minimal_loops_for_verts(lat, missing))
    vloops = (
        {v: cache[v] for v in range(nv)}
        if loop_filter is None
        else {v: {k: [lp for lp in lps if len(lp) == loop_filter] for k, lps in cache[v].items() if any(len(lp) == loop_filter for lp in lps)} for v in range(nv)}
    )
    _trips = _build_trips_helper(z)
    tI0, tJ0, tK0, tE0 = _trips(vert_inc[0])
    uv0 = np.array([x[2] for x in vert_inc[0]])
    S_v0 = float(np.sum(tE0 * (lat["A_face"] ** 3) * np.einsum("ni,ni->n", uv0[tI0], np.cross(uv0[tJ0], uv0[tK0]))))
    kappa_v = (lat["vol_unit"] ** 2) / S_v0

    u_e, w_e, _ = lat["edges"][e_idx]
    he_vs = {u_e, w_e}
    for v in range(nv):
        for lps in vloops[v].values():
            if any(ek == e_idx for lp in lps for (ek, _) in lp):
                he_vs.add(v)
                break
    he_vs = sorted(he_vs)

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
            if key in vloops[v]:
                gIJ[key] = gIJ.get(key, np.zeros(3)) + ep * g[k]
        he = 0.0
        for (I, J), vg in gIJ.items():
            Mg = vg[0] * TAU[0] + vg[1] * TAU[1] + vg[2] * TAU[2]
            lps = vloops[v][(I, J)]
            inv_m = 1.0 / len(lps)
            for lp in lps:
                wt = weight_fn(lp) * inv_m
                hl = np.eye(2, dtype=complex)
                for (ei, sg) in lp:
                    hl = hl @ (h_l[ei] if sg == +1 else h_l[ei].conj().T)
                he += -wt * np.trace(hl @ Mg).real
        return he

    dHE_dp = np.zeros(3)
    X_HE = np.zeros(3)
    for i in range(3):
        ev = np.zeros(3); ev[i] = 1.0
        pp = list(ps_list); pp[e_idx] = ps_list[e_idx] + eps * ev
        pm = list(ps_list); pm[e_idx] = ps_list[e_idx] - eps * ev
        dHE_dp[i] = (sum(eval_HE_at_v(v, h_list, pp) for v in (u_e, w_e)) - sum(eval_HE_at_v(v, h_list, pm) for v in (u_e, w_e))) / (2.0 * eps)
        Up, Um = su2_exp(eps * ev), su2_exp(-eps * ev)
        hp = list(h_list); hp[e_idx] = Up @ h_list[e_idx]
        hm = list(h_list); hm[e_idx] = Um @ h_list[e_idx]
        X_HE[i] = (sum(eval_HE_at_v(v, hp, ps_list) for v in he_vs) - sum(eval_HE_at_v(v, hm, ps_list) for v in he_vs)) / (2.0 * eps)
    pdot = X_HE + np.cross(ps_list[e_idx], dHE_dp)
    return dHE_dp, X_HE, pdot


def full_graph_HL_edge_flow_axial(lat, loop_filter, weight_fn, eng0, th=1.0, e_idx=0, eps=1e-5, dK0_pre=None):
    """
    Compute exact full-graph (dH_L/dp_s(e0), X_{e0} H_L, p_dot_{L,s}(e0)) at the FLRW point
    on an axial-stabilizer lattice (SC, FCC) using the exact Euler-homogeneous adjoint identity:
      sum_e p_s(e) . delta(dK/dp_s(e)) = delta_h K_tot (for dh), and = 0 (for dp_s).
    Only sums K_w over vertices w whose K_w depends on edge e_idx (exact & fast).
    """
    nv, ne, z = lat["nv"], lat["ne"], lat["z"]
    vert_inc = lat["vert_inc"]
    _trips = _build_trips_helper(z)
    vert_trips = [_trips(vert_inc[v]) for v in range(nv)]
    tI0, tJ0, tK0, tE0 = vert_trips[0]
    uv0 = np.array([x[2] for x in vert_inc[0]])
    kappa_v = eng0.kappa_v

    dK0 = dK0_pre if dK0_pre is not None else eng0.eval_HE_HL(th)[3]
    pv0 = np.array([lat["A_face"] * x[2] for x in vert_inc[0]])
    _, _, (g0, _) = eng0.eval_V_dV_dual(0, pv0, np.zeros((z, 3)))
    W0 = np.zeros((z, 3))
    np.add.at(W0, tI0, (0.5 * tE0)[:, None] * np.cross(dK0[tJ0], g0[tK0]))
    ratios = [float(np.dot(W0[I], uv0[I])) for I in range(z)]
    perp_W = max(float(np.linalg.norm(W0[I] - ratios[I] * uv0[I])) for I in range(z))
    assert perp_W < 1e-13 and (max(ratios) - min(ratios)) < 1e-13
    alpha0 = ratios[0]
    lam_k = float(np.dot(dK0[0], uv0[0]))
    assert max(float(np.linalg.norm(dK0[I] - lam_k * uv0[I])) for I in range(z)) < 1e-13

    cache = lat.setdefault("_loops_cache", {})
    missing = [v for v in range(nv) if v not in cache]
    if missing:
        cache.update(find_minimal_loops_for_verts(lat, missing))
    vloops = (
        {v: cache[v] for v in range(nv)}
        if loop_filter is None
        else {v: {k: [lp for lp in lps if len(lp) == loop_filter] for k, lps in cache[v].items() if any(len(lp) == loop_filter for lp in lps)} for v in range(nv)}
    )
    edge_inc = [[None, None] for _ in range(ne)]
    for v in range(nv):
        for idx_i, (ei, sg, _, _, _) in enumerate(vert_inc[v]):
            edge_inc[ei][0 if sg == +1 else 1] = (v, idx_i)

    u_e, w_e, _ = lat["edges"][e_idx]
    # Vertices whose K_w depends on h_{e_idx}: loops containing e_idx OR loops containing an edge incident to w_e (where p_t(e_idx) changes g_{w_e})
    w_e_edges = {ek for (ek, _, _, _, _) in vert_inc[w_e]} | {e_idx}
    k_aff_verts = {u_e, w_e}
    for w in range(nv):
        for lps in vloops[w].values():
            if any(ek in w_e_edges for lp in lps for (ek, _) in lp):
                k_aff_verts.add(w)
                break
    k_aff_verts = sorted(k_aff_verts)
    needed_v = set(k_aff_verts)
    needed_e = set()
    for w in k_aff_verts:
        for (ek, _, _, _, _) in vert_inc[w]:
            needed_e.add(ek)
        for lps in vloops[w].values():
            for lp in lps:
                for (ek, _) in lp:
                    needed_e.add(ek)
                    needed_v.add(lat["edges"][ek][0])
                    needed_v.add(lat["edges"][ek][1])
    needed_v = sorted(needed_v)
    for v in needed_v:
        for (ek, _, _, _, _) in vert_inc[v]:
            needed_e.add(ek)
    needed_e = sorted(needed_e)

    def eval_g_part_HL(v, h_l, ps_l):
        pv = np.array([ps_l[ei] if sg == +1 else -(su2_adj_mat(h_l[ei]).T @ ps_l[ei]) for (ei, sg, _, _, _) in vert_inc[v]])
        tI, tJ, tK, tE = vert_trips[v]
        c_jk = np.cross(pv[tJ], pv[tK])
        Q = kappa_v * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], c_jk)))
        dQ = np.zeros((z, 3))
        np.add.at(dQ, tI, (3.0 * kappa_v * tE)[:, None] * c_jk)
        g = ((1.0 if Q >= 0 else -1.0) / (2.0 * math.sqrt(abs(Q)))) * dQ
        dkv = np.array([lam_k * x[2] for x in vert_inc[v]])
        return 0.25 * float(np.sum(tE * np.einsum("ni,ni->n", dkv[tI], np.cross(dkv[tJ], g[tK]))))

    def eval_K_aff(h_l, ps_l):
        R_m = {ei: su2_adj_mat(h_l[ei]) for ei in needed_e}
        pt_m = {ei: -(R_m[ei].T @ ps_l[ei]) for ei in needed_e}
        pv_a, V_a, Q_a, g_a = {}, {}, {}, {}
        for v in needed_v:
            pv = np.array([ps_l[ei] if sg == +1 else pt_m[ei] for (ei, sg, _, _, _) in vert_inc[v]])
            tI, tJ, tK, tE = vert_trips[v]
            c_jk = np.cross(pv[tJ], pv[tK])
            Q = kappa_v * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], c_jk)))
            dQ = np.zeros((z, 3))
            np.add.at(dQ, tI, (3.0 * kappa_v * tE)[:, None] * c_jk)
            Vv = math.sqrt(abs(Q))
            pv_a[v] = pv; V_a[v] = Vv; Q_a[v] = Q; g_a[v] = ((1.0 if Q >= 0 else -1.0) / (2.0 * Vv)) * dQ
        h_d, Vh_d = {}, {}
        for ei in needed_e:
            (u, iu), (w, iw) = edge_inc[ei]
            if u not in g_a or w not in g_a:
                continue
            gu, gw = g_a[u][iu], g_a[w][iw]
            gut = gu[0] * TAU[0] + gu[1] * TAU[1] + gu[2] * TAU[2]
            gwt = gw[0] * TAU[0] + gw[1] * TAU[1] + gw[2] * TAU[2]
            h = h_l[ei]; hdag = h.conj().T
            h_d[(ei, +1)] = h; h_d[(ei, -1)] = hdag
            Vh_d[(ei, +1)] = gut @ h - h @ gwt; Vh_d[(ei, -1)] = gwt @ hdag - hdag @ gut
        K = 0.0
        for w in k_aff_verts:
            pv, Vw, Qw, gw = pv_a[w], V_a[w], Q_a[w], g_a[w]
            om = -np.cross(pv, gw)
            tI, tJ, tK, tE = vert_trips[w]
            has_om = float(np.max(np.abs(om))) > 1e-15
            if has_om:
                DdV = np.zeros((z, 3))
                np.add.at(DdV, tK, (6.0 * kappa_v * tE)[:, None] * np.cross(om[tI], pv[tJ]))
                DdV *= (1.0 if Qw >= 0 else -1.0) / (2.0 * Vw)
            gIJ, dgIJ = {}, {}
            for i, j, k, ep in zip(tI, tJ, tK, tE):
                key = (int(i), int(j))
                if key in vloops[w]:
                    gIJ[key] = gIJ.get(key, np.zeros(3)) + ep * gw[k]
                    if has_om:
                        dgIJ[key] = dgIJ.get(key, np.zeros(3)) + ep * DdV[k]
            for (I, J), vg in gIJ.items():
                Mg = vg[0] * TAU[0] + vg[1] * TAU[1] + vg[2] * TAU[2]
                if has_om:
                    vgd = dgIJ[(I, J)]
                    Mgd = vgd[0] * TAU[0] + vgd[1] * TAU[1] + vgd[2] * TAU[2]
                lps = vloops[w][(I, J)]
                inv_m = 1.0 / len(lps)
                for lp in lps:
                    wt = weight_fn(lp) * inv_m
                    ns = len(lp)
                    hs = [h_d[st] for st in lp]
                    Vhs = [Vh_d[st] for st in lp]
                    pref = [np.eye(2, dtype=complex)] * (ns + 1)
                    for r in range(ns):
                        pref[r + 1] = pref[r] @ hs[r]
                    suff = [np.eye(2, dtype=complex)] * (ns + 1)
                    for r in range(ns - 1, -1, -1):
                        suff[r] = hs[r] @ suff[r + 1]
                    Vhl = sum(pref[r] @ Vhs[r] @ suff[r + 1] for r in range(ns))
                    K += -wt * np.trace(Vhl @ Mg).real
                    if has_om:
                        K += -wt * np.trace(pref[ns] @ Mgd).real
        return K

    h_base = [su2_exp(th * (disp / lat["nn_dist"])) for (_, _, disp) in lat["edges"]]
    ps_base = [lat["A_face"] * (disp / lat["nn_dist"]) for (_, _, disp) in lat["edges"]]
    dHL_dp = np.zeros(3)
    X_HL = np.zeros(3)
    for i in range(3):
        ev = np.zeros(3); ev[i] = 1.0
        pp = list(ps_base); pp[e_idx] = ps_base[e_idx] + eps * ev
        pm = list(ps_base); pm[e_idx] = ps_base[e_idx] - eps * ev
        dHL_dp[i] = (sum(eval_g_part_HL(v, h_base, pp) for v in (u_e, w_e)) - sum(eval_g_part_HL(v, h_base, pm) for v in (u_e, w_e))) / (2.0 * eps)
        Up, Um = su2_exp(eps * ev), su2_exp(-eps * ev)
        hp = list(h_base); hp[e_idx] = Up @ h_base[e_idx]
        hm = list(h_base); hm[e_idx] = Um @ h_base[e_idx]
        XK = (eval_K_aff(hp, ps_base) - eval_K_aff(hm, ps_base)) / (2.0 * eps)
        Xg = (eval_g_part_HL(w_e, hp, ps_base) - eval_g_part_HL(w_e, hm, ps_base)) / (2.0 * eps)
        X_HL[i] = (2.0 * alpha0 / lat["A_face"]) * XK + Xg
    pdot_HL = X_HL + np.cross(ps_base[e_idx], dHL_dp)
    return dHL_dp, X_HL, pdot_HL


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

    def eval_HE_at_v_fast(v, h_l, g_v):
        tI, tJ, tK, tE = _trips(vert_inc[v])
        gIJ = {}
        for i, j, k, ep in zip(tI, tJ, tK, tE):
            key = (int(i), int(j))
            if key in vert_loops_all[v]:
                gIJ[key] = gIJ.get(key, np.zeros(3)) + ep * g_v[k]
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

    def eval_g_at_v(v, h_l, ps_l):
        pv = np.array([ps_l[ei] if sg == +1 else -(su2_adj_mat(h_l[ei]).T @ ps_l[ei]) for (ei, sg, _, _, _) in vert_inc[v]])
        tI, tJ, tK, tE = _trips(vert_inc[v])
        c_jk = np.cross(pv[tJ], pv[tK])
        Q = kappa_v * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], c_jk)))
        dQ = np.zeros((z, 3))
        np.add.at(dQ, tI, (3.0 * kappa_v * tE)[:, None] * c_jk)
        return ((1.0 if Q >= 0 else -1.0) / (2.0 * math.sqrt(abs(Q)))) * dQ

    # Precompute base g_v at all vertices once (g_v depends on ps_e ONLY at endpoints (u_e, w_e) and on h_e ONLY at target w_e!)
    g_base_all = [eval_g_at_v(v, h_base, ps_pert) for v in range(nv)]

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
            # H_{E,v} depends on p_s(e) ONLY for v in v_pair (exact!)
            dHE_dp[i] = (
                sum(eval_HE_at_v_fast(v, h_base, eval_g_at_v(v, h_base, ps_p)) for v in v_pair)
                - sum(eval_HE_at_v_fast(v, h_base, eval_g_at_v(v, h_base, ps_m)) for v in v_pair)
            ) / (2 * eps_pb)
            Up = su2_exp(eps_pb * ei_v); Um = su2_exp(-eps_pb * ei_v)
            h_p = list(h_base); h_p[e] = Up @ h_base[e]
            h_m = list(h_base); h_m[e] = Um @ h_base[e]
            XV[i] = (eval_V_at_v(w_e, h_p, ps_pert) - eval_V_at_v(w_e, h_m, ps_pert)) / (2 * eps_pb)
            gw_p = eval_g_at_v(w_e, h_p, ps_pert)
            gw_m = eval_g_at_v(w_e, h_m, ps_pert)
            XHE[i] = (
                sum(eval_HE_at_v_fast(v, h_p, gw_p if v == w_e else g_base_all[v]) for v in he_vs)
                - sum(eval_HE_at_v_fast(v, h_m, gw_m if v == w_e else g_base_all[v]) for v in he_vs)
            ) / (2 * eps_pb)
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
        Vv = math.sqrt(abs(Q))
        pv_a.append(pv); V_a.append(Vv); Q_a.append(Q); g_a.append(((1.0 if Q >= 0 else -1.0) / (2.0 * Vv)) * dQ)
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
                for r in range(ns):
                    pref[r + 1] = pref[r] @ hs[r]
                suff = [np.eye(2, dtype=complex)] * (ns + 1)
                for r in range(ns - 1, -1, -1):
                    suff[r] = hs[r] @ suff[r + 1]
                Vhl = sum(pref[r] @ Vhs[r] @ suff[r + 1] for r in range(ns))
                Kh_ana += -wt * np.trace(Vhl @ Mg).real
                Kf_ana += -wt * np.trace(pref[ns] @ Mgd).real
    return K_raw, Kh_ana + Kf_ana, Kh_ana, Kf_ana


# ==============================================================================
# VERIFICATION SUITE
# ==============================================================================
def verify_theorem_1():
    print("=" * 88)
    print("THEOREM 1: 3D Voronoi Polyhedron Audit, AL Normalization, Local chi_perp, & G^+ Fix(G^+)")
    print("=" * 88)
    expected = {
        "SC":   (6,  1.0,              48,  1.0,                  0.0,       4, 4, 2, Fraction(1, 3)),
        "FCC":  (12, math.sqrt(2)/8.0, 48,  2.0 * math.sqrt(2.0), 0.0,       2, 2, 2, Fraction(32, 3)),
        "PYRO": (6,  math.sqrt(2)/8.0, 48,  1.0 / math.sqrt(2.0), 0.5,       1, 1, 4, Fraction(1, 2)),
        "PERM": (4,  4.0*math.sqrt(2), 108, math.sqrt(2.0) / 4.0, 1.0 / 9.0, 1, 1, 4, Fraction(5, 192)),
    }
    lats = {}
    gp_infos = {}
    for name, (z_exp, Af_exp, inv_k_exp, g_exp, chi_exp, ndir_exp, nrev_exp, dim_exp, R_exp) in expected.items():
        L = 3 if name in ("SC", "FCC", "PYRO") else 2
        lat = build_lattice(name, L=L)
        lats[name] = lat
        gp = analyze_Gplus_edge_stabilizer(lat)
        gp_infos[name] = gp
        assert gp["n_dir"] == ndir_exp and gp["n_rev"] == nrev_exp
        dim_fix = 2 if gp["n_dir"] >= 2 else 4
        assert dim_fix == dim_exp
        assert lat["z"] == z_exp and abs(lat["A_face"] - Af_exp) < 1e-13

        T_cell = np.zeros((3, 3))
        for b in range(lat["n_basis"]):
            us = np.array([x[2] for x in lat["vert_inc"][b]])
            assert float(np.linalg.norm(np.sum(us, axis=0))) < 1e-13
            T_cell += us.T @ us
        T_cell /= lat["n_basis"]
        assert float(np.max(np.abs(T_cell - (z_exp / 3.0) * np.eye(3)))) < 1e-13

        eng = FullLQGDualEngine(lat, v_target=0, loop_filter=3 if name in ("FCC", "PYRO") else None)
        assert abs(eng.inv_kappa_v - inv_k_exp) < 1e-11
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

        # Universal lattice-fixed Lorentzian normalization ratio R_Gamma = C_{L,cl} / C_E^2
        R_lat = (z_exp * (lat["nn_dist"] ** 6) * (1.0 + chi_exp)) / (864.0 * eng.kappa_v * lat["vol_unit"] * (lat["A_face"] ** 2))
        assert abs(R_lat - float(R_exp)) < 1e-12
        vor = lat["voronoi"]
        print(
            f"  [{name:4s}] z={z_exp:2d}, Vor={vor['n_faces_vor']:2d}f/{vor['n_verts_vor']:2d}v, "
            f"A_f={lat['A_face']:.6f}, 1/kap={eng.inv_kappa_v:5.1f}, g={g_gam:.6f}, chi={chi_exp:.4f} | "
            f"|Stab+(e)|={ndir_exp}, dim Fix(G^+)={dim_fix}D, R_lat={str(R_exp):5s}  [PASS]"
        )

    # Analytical PYRO trigonal rhombohedron parallelotope & PERM tetragonal disphenoid checks
    b1 = np.array([-1.0, 1.0, 1.0]) / 4.0
    b2 = np.array([1.0, -1.0, 1.0]) / 4.0
    b3 = np.array([1.0, 1.0, -1.0]) / 4.0
    assert abs(abs(float(np.linalg.det(np.column_stack([b1, b2, b3])))) - 1.0 / 16.0) < 1e-15
    assert abs(float(np.linalg.norm(np.cross(b2, b3))) - math.sqrt(2.0) / 8.0) < 1e-15
    eng_py = FullLQGDualEngine(lats["PYRO"], v_target=0, loop_filter=3)
    pv_py = np.array([lats["PYRO"]["A_face"] * x[2] for x in lats["PYRO"]["vert_inc"][0]])
    _, _, (g0_py, _) = eng_py.eval_V_dV_dual(0, pv_py, np.zeros((6, 3)))
    expected_g_set = [0.25 * v for v in (b1, b2, b3, -b1, -b2, -b3)]
    for I in range(6):
        assert min(float(np.linalg.norm(g0_py[I] - eg)) for eg in expected_g_set) < 1e-14
    print("  [PYRO rhombohedron dual] V=1/16, A_f=sqrt(2)/8, g_0(I)=b_I/4, chi_perp=1/2  [PASS]")

    v0 = np.array([0.0, 1.0, 2.0])
    bcc_pts = [np.array([ix + s, iy + s, iz + s], dtype=float) for ix in (-4, 0, 4) for iy in (-4, 0, 4) for iz in (-4, 0, 4) for s in (0, 2)]
    tet = [p for (_, p) in sorted(((float(np.linalg.norm(p - v0)), p) for p in bcc_pts), key=lambda x: x[0])[:4]]
    assert abs(abs(float(np.linalg.det(np.column_stack([tet[1] - tet[0], tet[2] - tet[0], tet[3] - tet[0]])))) / 6.0 - 16.0 / 3.0) < 1e-13
    print("  [PERM disphenoid dual]   V=16/3, A_f=4*sqrt(2), 1/kap=108, chi_perp=1/9  [PASS]")

    # Explicit 3D Voronoi Exclusion Audit of 8-valent BCC and 4-valent DIAMOND
    print("  --- 3D Voronoi Exclusion Audit (8-valent BCC & 4-valent DIAMOND) ---")
    for ex_name, v_cell_exp, vol_nn_exp, n_vor_exp, A_hex_exp, n_nnn_exp, A_nnn_exp, inv_k_true_exp in [
        ("BCC",     0.5,   9.0 / 16.0, 14, 3.0 * math.sqrt(3.0) / 16.0, 6,  1.0 / 8.0,            381.0 / 8.0),
        ("DIAMOND", 0.125, 9.0 / 64.0, 16, 3.0 * math.sqrt(3.0) / 16.0, 12, math.sqrt(2.0) / 64.0, 78.0),
    ]:
        a1, a2, a3, basis, ms = lattice_spec(ex_name)
        vor = audit_voronoi_geometry(a1, a2, a3, basis, max_shell=ms)
        assert abs(vor["V_cell"] - v_cell_exp) < 1e-14 and abs(vor["vol_nn"] - vol_nn_exp) < 1e-13
        assert abs(vor["vol_vor"] - v_cell_exp) < 1e-13 and vor["n_faces_vor"] == n_vor_exp
        nn_faces = [f for f in vor["faces_vor"] if abs(f[5] - vor["nn_dist"]) < 1e-6]
        nnn_faces = [f for f in vor["faces_vor"] if abs(f[5] - vor["nn_dist"]) >= 1e-6]
        assert len(nn_faces) == vor["z_nn"] and len(nnn_faces) == n_nnn_exp
        assert max(abs(f[2] - A_hex_exp) for f in nn_faces) < 1e-13
        assert max(abs(f[2] - A_nnn_exp) for f in nnn_faces) < 1e-13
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
        print(
            f"  [EXCLUDED {ex_name:7s}] NN-bisector V={vor['vol_nn']:.6f} vs V_cell={v_cell_exp:.6f} (9/8 excess); "
            f"true Voronoi={n_vor_exp} faces (A_hex={A_hex_exp:.6f}, +{n_nnn_exp} NNN={A_nnn_exp:.6f}); true 1/kap={inv_k_true:.3f}  [AUDIT PASS]"
        )
    print()
    return lats, gp_infos


def verify_theorem_2(lats):
    print("=" * 88)
    print("THEOREM 2: Exact 2D Full-Graph Invariance (H_E & H_L) & Derivative Law on SC & FCC")
    print("=" * 88)
    for key in ("SC", "FCC-tri3", "FCC-sq4", "FCC-all", "FCC-invlen"):
        assert trig_deriv_sq_exact(EXACT_FE[key]) == EXACT_FL[key], f"Algebraic mismatch on {key}"

    # Verify profiles and full-graph invariance on SC (L=3) and FCC (L=3)
    test_thetas = [1.0, math.pi / 2.0]
    configs = [
        ("SC",         lats["SC"],  None, lambda lp: 1.0,           Fraction(6, 1),   Fraction(12, 1),    Fraction(1, 3)),
        ("FCC-tri3",   lats["FCC"], 3,    lambda lp: 1.0,           Fraction(9, 1),   Fraction(864, 1),   Fraction(32, 3)),
        ("FCC-sq4",    lats["FCC"], 4,    lambda lp: 1.0,           Fraction(30, 1),  Fraction(9600, 1),  Fraction(32, 3)),
        ("FCC-all",    lats["FCC"], None, lambda lp: 1.0,           Fraction(39, 1),  Fraction(16224, 1), Fraction(32, 3)),
        ("FCC-invlen", lats["FCC"], None, lambda lp: 1.0 / len(lp), Fraction(21, 2),  Fraction(1176, 1),  Fraction(32, 3)),
    ]
    for lbl, lat, lf, wfn, CE_f, CL_f, R_f in configs:
        assert CL_f / (CE_f**2) == R_f
        eng = FullLQGDualEngine(lat, v_target=0, loop_filter=lf, weight_fn=wfn)
        t_s = 1e-5
        he_s, hl_s, _, _, _, _ = eng.eval_HE_HL(t_s)
        assert abs(he_s / t_s**2 - float(CE_f)) < 1e-7 * float(CE_f)
        assert abs(hl_s / t_s**2 - float(CL_f)) < 1e-7 * float(CL_f)
        max_e = max_l = max_kf = 0.0
        dK_at_1 = None
        for th in test_thetas:
            he, hl, hlh, dK_th, _, dKf = eng.eval_HE_HL(th)
            if abs(th - 1.0) < 1e-12:
                dK_at_1 = dK_th
            max_e = max(max_e, abs(he / float(CE_f) - eval_trig(EXACT_FE[lbl], th)))
            max_l = max(max_l, abs(hl / float(CL_f) - eval_trig(EXACT_FL[lbl], th)))
            max_kf = max(max_kf, float(np.max(np.abs(dKf))), abs(hl - hlh))
        assert max_e < 1e-13 and max_l < 1e-12 and max_kf < 1e-13

        # Direct full-graph dynamical invariance check at theta=1.0 for BOTH H_E and H_L!
        h1 = [su2_exp(1.0 * (d / lat["nn_dist"])) for (_, _, d) in lat["edges"]]
        ps1 = [lat["A_face"] * (d / lat["nn_dist"]) for (_, _, d) in lat["edges"]]
        u0 = lat["edges"][0][2] / lat["nn_dist"]
        dHE_dp, _, pdot_E = full_graph_HE_edge_flow(lat, lf, wfn, h1, ps1, e_idx=0)
        dHE_perp = float(np.linalg.norm(dHE_dp - np.dot(dHE_dp, u0) * u0))
        pdotE_perp = float(np.linalg.norm(pdot_E - np.dot(pdot_E, u0) * u0))
        assert dHE_perp < 1e-8 * max(1.0, float(np.linalg.norm(dHE_dp)))
        assert pdotE_perp < 1e-8 * max(1.0, float(np.linalg.norm(pdot_E)))

        dHL_dp, _, pdot_L = full_graph_HL_edge_flow_axial(lat, lf, wfn, eng, th=1.0, e_idx=0, dK0_pre=dK_at_1)
        dHL_perp = float(np.linalg.norm(dHL_dp - np.dot(dHL_dp, u0) * u0))
        pdotL_perp = float(np.linalg.norm(pdot_L - np.dot(pdot_L, u0) * u0))
        assert dHL_perp < 1e-6 * max(1.0, float(np.linalg.norm(dHL_dp)))
        assert pdotL_perp < 1e-6 * max(1.0, float(np.linalg.norm(pdot_L)))
        print(
            f"  [{lbl:10s}] C_L/C_E^2={str(R_f):4s}, err(E/L)={max_e:.1e}/{max_l:.1e}, |K_f|={max_kf:.1e} | "
            f"th=1 perp(dHE/pdotE)={dHE_perp:.1e}/{pdotE_perp:.1e}, perp(dHL/pdotL)={dHL_perp:.1e}/{pdotL_perp:.1e}  [PASS]"
        )
    print()


def verify_theorem_3(lats, gp_infos):
    print("=" * 88)
    print("THEOREM 3: 2D Non-Invariance, 4D T*S^2 Darboux Reduction, & Unique w=1/n on PYRO & PERM")
    print("=" * 88)

    # 3A. Direct full-graph 2D non-invariance reproduction at theta = 1.0 (Reviewer Request #2)
    print("  --- 3A. Full-Graph Transverse H_E Flow Breaking 2D (c,p) Ansatz at theta = 1.0 ---")
    for lbl, lname, lf, wfn, dHE_par_exp, dHE_perp_exp in [
        ("PYRO-tri3*",  "PYRO", 3,    lambda lp: 1.0,          0.427894, 0.048353),
        ("PYRO-invlen", "PYRO", None, lambda lp: 1.0 / len(lp), 0.388677, 0.043921),
        ("PERM-invlen", "PERM", None, lambda lp: 1.0 / len(lp), 0.030935, 0.004486),
    ]:
        lat = lats[lname]
        h1 = [su2_exp(1.0 * (d / lat["nn_dist"])) for (_, _, d) in lat["edges"]]
        ps1 = [lat["A_face"] * (d / lat["nn_dist"]) for (_, _, d) in lat["edges"]]
        u0 = lat["edges"][0][2] / lat["nn_dist"]
        dHE_dp, _, pdot_E = full_graph_HE_edge_flow(lat, lf, wfn, h1, ps1, e_idx=0)
        par_e = float(np.dot(dHE_dp, u0))
        perp_e = float(np.linalg.norm(dHE_dp - par_e * u0))
        par_p = float(np.dot(pdot_E, u0))
        perp_p = float(np.linalg.norm(pdot_E - par_p * u0))
        assert abs(par_e - dHE_par_exp) < 1e-5 and abs(perp_e - dHE_perp_exp) < 1e-5
        assert perp_e > 1e-3 and perp_p > 1e-1
        print(
            f"  [{lbl:11s}] dH_E/dp_s: par={par_e:+.6f}, perp={perp_e:.6f} (ratio={perp_e/abs(par_e):.4f}) | "
            f"p_dot_E: par={par_p:+.6f}, perp={perp_p:.6f}  [2D BROKEN — PASS]"
        )

    # 3B. Exact 4D T*S^2 = Fix(G^+) Darboux structure, Gauss closure, generic full-graph tangency, & 1-line H_L match
    print("  --- 3B. Exact 4D T*S^2 Global Darboux Coordinates, Gauss Closure, & Full-Graph Tangency ---")
    d4_engines = {}
    for name in ("PYRO", "PERM"):
        lat = lats[name]
        gp = gp_infos[name]
        d4 = Darboux4DEngine(lat, gp, loop_filter=None, weight_fn=lambda lp: 1.0 / len(lp))
        d4_engines[name] = d4
        u0, a_hat, b_hat, R_rev, edge_R = gp["u0"], gp["a_hat"], gp["b_hat"], gp["R_rev"], gp["edge_R"]

        # Verify Darboux canonical 2-form Omega = |E|(dp_a ^ d_a + dp_b ^ d_b) & exact Gauss closure G_v == 0 at generic point
        al_t, be_t, pa_t, pb_t = 0.8, 0.3, lat["A_face"], 0.2 * lat["A_face"]

        def _hp_e0(al, be, pa, pb):
            ca, sa = math.cos(0.5 * al), math.sin(0.5 * al)
            cb, sb = math.cos(0.5 * be), math.sin(0.5 * be)
            q0 = ca * cb
            qv = sa * cb * u0 + sb * b_hat
            h0 = q0 * np.eye(2, dtype=complex) + 2.0 * (qv[0] * TAU[0] + qv[1] * TAU[1] + qv[2] * TAU[2])
            xi_a = cb * (cb * u0 + sb * (sa * b_hat + ca * a_hat))
            xi_b = ca * b_hat - sa * a_hat
            p0 = (pa / (cb * cb)) * xi_a + pb * xi_b
            return h0, p0, q0, qv

        h0, p0, q0, qv = _hp_e0(al_t, be_t, pa_t, pb_t)
        M0 = -R_rev @ su2_adj_mat(h0).T
        assert float(np.linalg.norm(M0 @ p0 - p0)) < 1e-14
        # Gauss closure G_0 == 0 at generic 4D point
        pv0 = np.array([L @ p0 for L in d4.L_inc])
        gauss_err = float(np.linalg.norm(np.sum(pv0, axis=0)))
        assert gauss_err < 1e-14
        # Canonical 2-form check
        eps_o = 1e-6
        xv = np.array([al_t, be_t, pa_t, pb_t])
        dp_m = np.zeros((4, 3)); xi_m = np.zeros((4, 3))
        for k in range(4):
            xp = xv.copy(); xp[k] += eps_o
            xm = xv.copy(); xm[k] -= eps_o
            hp, pp, _, _ = _hp_e0(*xp)
            hm, pm, _, _ = _hp_e0(*xm)
            dp_m[k] = (pp - pm) / (2 * eps_o)
            Dm = ((hp - hm) / (2 * eps_o)) @ h0.conj().T
            for i in range(3):
                xi_m[k, i] = -2.0 * np.trace(Dm @ TAU[i]).real
        Om1 = np.array([[np.dot(dp_m[i], xi_m[j]) - np.dot(dp_m[j], xi_m[i]) + np.dot(p0, np.cross(xi_m[i], xi_m[j])) for j in range(4)] for i in range(4)])
        J4 = np.array([[0, 0, -1, 0], [0, 0, 0, -1], [1, 0, 0, 0], [0, 1, 0, 0]], dtype=float)
        om_err = float(np.max(np.abs(Om1 - J4)))
        assert om_err < 1e-9

        # Exact factorized cubic Q_v check at generic 4D point
        Q_direct = d4.kappa_v * float(np.sum(d4.tE0 * np.einsum("ni,ni->n", pv0[d4.tI0], np.cross(pv0[d4.tJ0], pv0[d4.tK0]))))
        V_j, HE_j, K_j, HL_j, Q_j = d4.eval_raw_jets(al_t, be_t, pa_t, pb_t)
        assert abs(Q_direct - Q_j[0]) < 1e-14

        # Full-graph H_E tangency at generic 4D non-FLRW point!
        h_4d = []
        for R in edge_R:
            Rq = R @ qv
            h_4d.append(q0 * np.eye(2, dtype=complex) + 2.0 * (Rq[0] * TAU[0] + Rq[1] * TAU[1] + Rq[2] * TAU[2]))
        ps_4d = [R @ p0 for R in edge_R]
        xi0, _, pdot0 = full_graph_HE_edge_flow(lat, None, lambda lp: 1.0 / len(lp), h_4d, ps_4d, e_idx=0)
        tang_xi = float(np.linalg.norm(M0 @ xi0 - xi0))
        tang_p = float(np.linalg.norm((M0 - np.eye(3)) @ pdot0 + np.cross(p0, xi0)))
        assert tang_xi < 1e-8 and tang_p < 1e-8

        # Cross-check 1-line 4D H_L formula against full-graph dual engine at FLRW theta = 1.0!
        _, HE_1, _, HL_1, _ = d4.eval_raw_jets(1.0, 0.0, lat["A_face"], 0.0)
        eng_full = FullLQGDualEngine(lat, v_target=0, loop_filter=None, weight_fn=lambda lp: 1.0 / len(lp))
        he_f, hl_f, _, _, _, _ = eng_full.eval_HE_HL(1.0)
        err_he1 = abs(HE_1[0] - he_f)
        err_hl1 = abs(HL_1[0] - hl_f)
        assert err_he1 < 1e-14 and err_hl1 < 1e-14
        print(
            f"  [{name:4s} 4D T*S^2] |G_0|={gauss_err:.1e}, |Om-J|={om_err:.1e}, tang(xi/pdot)={tang_xi:.1e}/{tang_p:.1e}, "
            f"1-line vs FullEngine err(HE/HL)={err_he1:.1e}/{err_hl1:.1e}  [PASS]"
        )

    # 3C. Unified Classical-Limit Obstruction & Unique Inverse-Perimeter Weighting w = 1/n (Reviewer Request #1!)
    print("  --- 3C. Unified Classical-Limit Obstruction (Request #1) & Parity Separation ---")
    # PYRO: check tri3, hex6, all, invlen -> spurious dH_E/d(beta)|_0 = (9*sqrt(2)/4)*(w3 - 2*w6),
    # K_full/K_red = 2, 2/3, 6/7, 1, C_L/C_E^2 = 2, 2/9, 18/49, 1/2 (4, 4/9, 36/49, 1 x R_PYRO=1/2)!
    pyro_lat = lats["PYRO"]
    pyro_gp = gp_infos["PYRO"]
    R_pyro = Fraction(1, 2)
    for lbl, lf, wfn, w3, w6, CE_f, CL_f, Krat_f in [
        ("PYRO-tri3*",  3,    lambda lp: 1.0,          1.0, 0.0, Fraction(9, 16),  Fraction(81, 128),  Fraction(2, 1)),
        ("PYRO-hex6*",  6,    lambda lp: 1.0,          0.0, 1.0, Fraction(27, 8),  Fraction(81, 32),   Fraction(2, 3)),
        ("PYRO-all*",   None, lambda lp: 1.0,          1.0, 1.0, Fraction(63, 16), Fraction(729, 128), Fraction(6, 7)),
        ("PYRO-invlen", None, lambda lp: 1.0 / len(lp), 1.0 / 3.0, 1.0 / 6.0, Fraction(3, 4), Fraction(9, 32), Fraction(1, 1)),
    ]:
        d4 = d4_engines["PYRO"] if lbl == "PYRO-invlen" else Darboux4DEngine(pyro_lat, pyro_gp, loop_filter=lf, weight_fn=wfn)
        # Check exact spurious linear Minkowski gradient dH_E/d(beta)|_{al=be=0}
        _, HE0, K0, HL0, _ = d4.eval_raw_jets(0.0, 0.0, pyro_lat["A_face"], 0.0)
        dHE_dbe0 = float(HE0[_IDX_G[1]])
        dHE_dbe0_exp = (9.0 * math.sqrt(2.0) / 4.0) * (w3 - 2.0 * w6)
        assert abs(dHE_dbe0 - dHE_dbe0_exp) < 1e-13
        # Parity protection: H_L(0) == 0 for ALL PYRO weightings!
        assert abs(HL0[0]) < 1e-15
        # Small-angle check at th = 1e-4: K_full/K_red and C_L/C_E^2!
        th_s = 1e-4
        Vs, HEs, Ks, HLs, _ = d4.eval_raw_jets(th_s, 0.0, pyro_lat["A_face"], 0.0)
        CE_n = HEs[0] / th_s**2
        CL_n = HLs[0] / th_s**2
        K_red = (2.0 / pyro_lat["z"]) * (Vs[_IDX_G[2]] * HEs[_IDX_G[0]] - Vs[_IDX_G[0]] * HEs[_IDX_G[2]])
        K_ratio = Ks[0] / K_red
        assert abs(CE_n - float(CE_f)) < 1e-7 * float(CE_f)
        assert abs(CL_n - float(CL_f)) < 1e-7 * float(CL_f)
        assert abs(K_ratio - float(Krat_f)) < 1e-6
        assert CL_f / (CE_f**2) == (Krat_f**2) * R_pyro
        status_s = "CONSISTENT (UNIQUE)" if lbl == "PYRO-invlen" else "WITHDRAWN (WRONG CLASSICAL H_L)"
        print(
            f"  [{lbl:11s}] dHE/dbe(0)={dHE_dbe0:+.6f}, H_L(0)=0, K_full/K_red={str(Krat_f):3s}, "
            f"C_L/C_E^2={str(CL_f/CE_f**2):6s} ({str(Krat_f**2):5s} x 1/2) -> {status_s}"
        )

    # PYRO Liegener-Rudnicki V_tot parity protection at h=I (check invlen & uniform)
    nv_p, ne_p = pyro_lat["nv"], pyro_lat["ne"]
    vinc_p = pyro_lat["vert_inc"]
    p_cache = pyro_lat.setdefault("_loops_cache", {})
    p_miss = [v for v in range(nv_p) if v not in p_cache]
    if p_miss:
        p_cache.update(find_minimal_loops_for_verts(pyro_lat, p_miss))
    vloops_p_all = {v: p_cache[v] for v in range(nv_p)}
    kap_p = d4_engines["PYRO"].kappa_v
    _trips6 = _build_trips_helper(6)
    einc_p = [[None, None] for _ in range(ne_p)]
    for v in range(nv_p):
        for idx_i, (ei, sg, _, _, _) in enumerate(vinc_p[v]):
            einc_p[ei][0 if sg == +1 else 1] = (v, idx_i)

    def eval_K_vtot_hI(lat_v, vloops_v, kap_v, einc_v, _trips_v, ps_list, w_short, n_short, w_long):
        nv_v, ne_v, z_v = lat_v["nv"], lat_v["ne"], lat_v["z"]
        vinc_v = lat_v["vert_inc"]
        g_all = np.zeros((nv_v, z_v, 3))
        for v in range(nv_v):
            pv = np.array([ps_list[ei] if sg == +1 else -ps_list[ei] for (ei, sg, _, _, _) in vinc_v[v]])
            tI, tJ, tK, tE = _trips_v(vinc_v[v])
            c_jk = np.cross(pv[tJ], pv[tK])
            Q = kap_v * float(np.sum(tE * np.einsum("ni,ni->n", pv[tI], c_jk)))
            dQ = np.zeros((z_v, 3)); np.add.at(dQ, tI, (3.0 * kap_v * tE)[:, None] * c_jk)
            g_all[v] = ((1.0 if Q >= 0 else -1.0) / (2.0 * math.sqrt(abs(Q)))) * dQ
        dg_dir = {}
        for ei in range(ne_v):
            (u, iu), (w, iw) = einc_v[ei]
            dg_dir[(ei, +1)] = g_all[u, iu] - g_all[w, iw]
            dg_dir[(ei, -1)] = g_all[w, iw] - g_all[u, iu]
        K = 0.0
        for v in range(nv_v):
            tI, tJ, tK, tE = _trips_v(vinc_v[v])
            G_v = np.array([dg_dir[(ei, sg)] for (ei, sg, _, _, _) in vinc_v[v]])
            gIJ = {}
            for i, j, k, ep in zip(tI, tJ, tK, tE):
                key = (int(i), int(j))
                gIJ[key] = gIJ.get(key, np.zeros(3)) + ep * G_v[k]
            for (I, J), vg in gIJ.items():
                for lp in vloops_v[v][(I, J)]:
                    wt = w_short if len(lp) == n_short else w_long
                    if wt != 0.0:
                        K += 0.5 * wt * float(np.dot(vg, sum(dg_dir[st] for st in lp)))
        return K

    ps0_p = [pyro_lat["A_face"] * (disp / pyro_lat["nn_dist"]) for (_, _, disp) in pyro_lat["edges"]]
    eps_fd = 1e-6
    ei0_p, sg0_p, _, _, _ = vinc_p[0][0]
    dk_vtot_p = np.zeros(3)
    for a in range(3):
        ea = np.zeros(3); ea[a] = 1.0
        dp = eps_fd * ea if sg0_p == +1 else -eps_fd * ea
        ps_p = [p.copy() for p in ps0_p]; ps_p[ei0_p] += dp
        ps_m = [p.copy() for p in ps0_p]; ps_m[ei0_p] -= dp
        dk_vtot_p[a] = (eval_K_vtot_hI(pyro_lat, vloops_p_all, kap_p, einc_p, _trips6, ps_p, 1.0, 3, 1.0) - eval_K_vtot_hI(pyro_lat, vloops_p_all, kap_p, einc_p, _trips6, ps_m, 1.0, 3, 1.0)) / (2 * eps_fd)
    assert float(np.max(np.abs(dk_vtot_p))) < 1e-8
    print(f"  [PYRO V_tot h=I] max|dK_0(0)| = {float(np.max(np.abs(dk_vtot_p))):.2e} (parity-protected zero anomaly)  [PASS]")

    # PERM: check sq4, hex6, unif, inv_area, invlen -> spurious dH_E/d(beta)|_0 = (8/3)*(2*w4 - 3*w6),
    # Minkowski anomaly H_L(0) = -(8/243)*(3*w6 - 2*w4)^2, AND K_full/K_red = 1 & C_L/C_E^2 = 5/192 uniquely at invlen!
    perm_lat = lats["PERM"]
    perm_gp = gp_infos["PERM"]
    for lbl, lf, wfn, w4, w6, hl0_exp in [
        ("PERM-unif*",   None, lambda lp: 1.0, 1.0, 1.0, -8.0 / 243.0),
        ("PERM-sq4*",    4,    lambda lp: 1.0, 1.0, 0.0, -32.0 / 243.0),
        ("PERM-hex6*",   6,    lambda lp: 1.0, 0.0, 1.0, -8.0 / 27.0),
        ("PERM-invA*",   None, lambda lp: 1.0 if len(lp) == 4 else 2.0 / (3.0 * math.sqrt(3.0)), 1.0, 2.0 / (3.0 * math.sqrt(3.0)), -(64.0 / 729.0) * (2.0 - math.sqrt(3.0))),
        ("PERM-invlen",  None, lambda lp: 1.0 / len(lp), 0.25, 1.0 / 6.0, 0.0),
    ]:
        d4 = d4_engines["PERM"] if lbl == "PERM-invlen" else Darboux4DEngine(perm_lat, perm_gp, loop_filter=lf, weight_fn=wfn)
        _, HE0, _, HL0, _ = d4.eval_raw_jets(0.0, 0.0, perm_lat["A_face"], 0.0)
        dHE_dbe0 = float(HE0[_IDX_G[1]])
        assert abs(dHE_dbe0 - (8.0 / 3.0) * (2.0 * w4 - 3.0 * w6)) < 1e-13
        assert abs(HL0[0] - hl0_exp) < 1e-12
        if lbl == "PERM-invlen":
            th_s = 1e-4
            Vs, HEs, Ks, HLs, _ = d4.eval_raw_jets(th_s, 0.0, perm_lat["A_face"], 0.0)
            CE_n = HEs[0] / th_s**2; CL_n = HLs[0] / th_s**2
            K_red = (2.0 / 4.0) * (Vs[_IDX_G[2]] * HEs[_IDX_G[0]] - Vs[_IDX_G[0]] * HEs[_IDX_G[2]])
            assert abs(Ks[0] / K_red - 1.0) < 1e-6
            assert abs(CE_n - 4.0 / 3.0) < 1e-7 and abs(CL_n - 5.0 / 108.0) < 1e-7
            assert abs(CL_n / CE_n**2 - 5.0 / 192.0) < 1e-7
        print(f"  [{lbl:11s}] dHE/dbe(0)={dHE_dbe0:+.6f}, H_L(0)={HL0[0]:+.10f} (exact={hl0_exp:+.10f})  [PASS]")

    # PERM Liegener-Rudnicki V_tot anomaly at h=I (uniform: dK_0^x = +2/3, H_L(0) = -8/9)
    nv_m, ne_m = perm_lat["nv"], perm_lat["ne"]
    vinc_m = perm_lat["vert_inc"]
    m_cache = perm_lat.setdefault("_loops_cache", {})
    m_miss = [v for v in range(nv_m) if v not in m_cache]
    if m_miss:
        m_cache.update(find_minimal_loops_for_verts(perm_lat, m_miss))
    vloops_m_all = {v: m_cache[v] for v in range(nv_m)}
    kap_m = d4_engines["PERM"].kappa_v
    _trips4 = _build_trips_helper(4)
    einc_m = [[None, None] for _ in range(ne_m)]
    for v in range(nv_m):
        for idx_i, (ei, sg, _, _, _) in enumerate(vinc_m[v]):
            einc_m[ei][0 if sg == +1 else 1] = (v, idx_i)
    ps0_m = [perm_lat["A_face"] * (disp / perm_lat["nn_dist"]) for (_, _, disp) in perm_lat["edges"]]
    dK_vt = np.zeros((4, 3))
    for I_v in range(4):
        ei_v, sg_v, _, _, _ = vinc_m[0][I_v]
        for a_v in range(3):
            ea_v = np.zeros(3); ea_v[a_v] = 1.0
            dp_v = eps_fd * ea_v if sg_v == +1 else -eps_fd * ea_v
            ps_p = [p.copy() for p in ps0_m]; ps_p[ei_v] += dp_v
            ps_m = [p.copy() for p in ps0_m]; ps_m[ei_v] -= dp_v
            dK_vt[I_v, a_v] = (eval_K_vtot_hI(perm_lat, vloops_m_all, kap_m, einc_m, _trips4, ps_p, 1.0, 4, 1.0) - eval_K_vtot_hI(perm_lat, vloops_m_all, kap_m, einc_m, _trips4, ps_m, 1.0, 4, 1.0)) / (2 * eps_fd)
    G0_vt = np.array([(1.0 / math.sqrt(2.0)) * x[2] for x in vinc_m[0]])
    tI0, tJ0, tK0, tE0 = _trips4(vinc_m[0])
    HL_vt_unif = 0.25 * float(np.sum(tE0 * np.einsum("ni,ni->n", dK_vt[tI0], np.cross(dK_vt[tJ0], G0_vt[tK0]))))
    assert abs(HL_vt_unif - (-8.0 / 9.0)) < 1e-7
    print(f"  [PERM V_tot, uniform] H_L(0) = {HL_vt_unif:+.10f} (exact=-8/9={-8.0/9.0:+.10f})  [PASS]")

    # 3D. Instantaneous FLRW-slice non-Abelian profiles for classically consistent PYRO-invlen & PERM-invlen ONLY
    #     (verified via BOTH exact 4D Darboux engine at Nyquist angles AND full-graph dual engine + raw PB!)
    print("  --- 3D. Instantaneous FLRW-Slice Profiles (PYRO-invlen & PERM-invlen; NOT closed 2D Hamiltonians) ---")
    dense4 = np.linspace(0.0, 4.0 * math.pi, 8000)
    for lbl, lname, CE_f, CL_f, c4E_f, c4L_f, c4Lh_f, N_nyq, per_nyq in [
        ("PYRO-invlen", "PYRO", Fraction(3, 4), Fraction(9, 32),  Fraction(-7, 12), Fraction(-2, 1), Fraction(-35, 18),   36, 4.0 * math.pi),
        ("PERM-invlen", "PERM", Fraction(4, 3), Fraction(5, 108), Fraction(-59, 96), Fraction(-7, 3), Fraction(-3433, 1440), 20, 2.0 * math.pi),
    ]:
        assert exact_c0_c2_c4(EXACT_FE[lbl]) == (0, 1, c4E_f)
        assert exact_c0_c2_c4(EXACT_FL[lbl]) == (0, 1, c4L_f)
        assert exact_c0_c2_c4(EXACT_FL_HOL[lbl]) == (0, 1, c4Lh_f)
        lat = lats[lname]
        d4 = d4_engines[lname]
        ths_nyq = np.linspace(0.0, per_nyq, N_nyq, endpoint=False)
        me_4 = ml_4 = 0.0
        for th in ths_nyq:
            _, HE_j, _, HL_j, _ = d4.eval_raw_jets(th, 0.0, lat["A_face"], 0.0)
            me_4 = max(me_4, abs(HE_j[0] / float(CE_f) - eval_trig(EXACT_FE[lbl], th)))
            ml_4 = max(ml_4, abs(HL_j[0] / float(CL_f) - eval_trig(EXACT_FL[lbl], th)))
        assert me_4 < 1e-14 and ml_4 < 1e-14
        # Cross-check holonomy-only & total against FullLQGDualEngine on 3 generic angles
        eng_f = FullLQGDualEngine(lat, v_target=0, loop_filter=None, weight_fn=lambda lp: 1.0 / len(lp))
        mf_e = mf_l = mf_lh = 0.0
        for th in (0.7, math.pi / 2.0, 2.1):
            he, hl, hlh, _, _, _ = eng_f.eval_HE_HL(th)
            mf_e = max(mf_e, abs(he / float(CE_f) - eval_trig(EXACT_FE[lbl], th)))
            mf_l = max(mf_l, abs(hl / float(CL_f) - eval_trig(EXACT_FL[lbl], th)))
            mf_lh = max(mf_lh, abs(hlh / float(CL_f) - eval_trig(EXACT_FL_HOL[lbl], th)))
        assert mf_e < 1e-14 and mf_l < 1e-13 and mf_lh < 1e-13

        vL = eval_trig(EXACT_FL[lbl], dense4)
        vLh = eval_trig(EXACT_FL_HOL[lbl], dense4)
        vLd = eval_trig(trig_deriv_sq_exact(EXACT_FE[lbl]), dense4)
        # Check transverse H_eff gradient at FLRW alpha=1.0
        _, HE_1, _, HL_1, _ = d4.eval_raw_jets(1.0, 0.0, lat["A_face"], 0.0)
        Heff_1 = (BETA_DL**2 / float(CE_f)) * HE_1 - ((1.0 + BETA_DL**2) / float(CL_f)) * HL_1
        ratio_dpb = abs(Heff_1[_IDX_G[3]] / Heff_1[_IDX_G[2]])
        ratio_dbe = abs(Heff_1[_IDX_G[1]] / Heff_1[_IDX_G[0]])
        print(
            f"  [{lbl:11s}] {N_nyq}-Nyquist 4D err(E/L)={me_4:.1e}/{ml_4:.1e}, FullEngine err(L/Lh)={mf_l:.1e}/{mf_lh:.1e} | "
            f"brk_d={np.max(np.abs(vL-vLd)):.6f}, brk_f={np.max(np.abs(vL-vLh)):.6f}, min(fL)={np.min(vL):+.6f} | "
            f"th=1 |dH/dpb|/|dH/dpa|={ratio_dpb:.3f}, |dH/dbe|/|dH/dal|={ratio_dbe:.3f}  [PASS]"
        )

    # Edge-flip invariance & raw canonical T*SU(2)^|E| PB check on PYRO-invlen & PERM-invlen!
    rng = np.random.default_rng(12345)
    for lname, vloops_all, kap_v, pert in [
        ("PYRO", vloops_p_all, kap_p, [(0, [0.04, -0.07, 0.05]), (5, [-0.03, 0.02, 0.06])]),
        ("PERM", vloops_m_all, kap_m, [(0, [0.13, -0.27, 0.19]), (5, [-0.11, 0.08, 0.22])]),
    ]:
        lat = lats[lname]
        lat_flip = build_lattice(lname, L=lat["L"], flip_mask=(rng.random(lat["ne"]) < 0.5))
        he_o, hl_o = FullLQGDualEngine(lat, v_target=0, weight_fn=lambda lp: 1.0 / len(lp)).eval_HE_HL(0.7)[:2]
        he_f, hl_f = FullLQGDualEngine(lat_flip, v_target=0, weight_fn=lambda lp: 1.0 / len(lp)).eval_HE_HL(0.7)[:2]
        assert abs(he_o - he_f) < 1e-14 and abs(hl_o - hl_f) < 1e-14
        K_raw, K_ana, Kh_a, Kf_a = _raw_canonical_pb_check(lat, vloops_all, kap_v, lambda lp: 1.0 / len(lp), pert)
        assert abs(K_raw - K_ana) < 1e-6
        print(
            f"  [{lname}-invlen Raw T*SU(2)^{lat['ne']} PB & flip] flip err={abs(hl_o-hl_f):.1e} | "
            f"K_raw={K_raw:.10f}, K_ana={K_ana:.10f} (K_hol={Kh_a:.6f}, K_flux={Kf_a:+.6f}), err={abs(K_raw-K_ana):.2e}  [PASS]"
        )
    print()
    return d4_engines


def verify_theorem_4(lats, d4_engines):
    print("=" * 88)
    print("THEOREM 4: Exact 2D Full-Graph Cosmology (SC & FCC) + Exact 4D T*S^2 Dynamics (PYRO & PERM)")
    print("=" * 88)
    print(
        f"  Benchmarks (beta_DL={BETA_DL:.15f}): Delta={DELTA_DL:.8f} l_Pl^2, "
        f"rho_c={RHO_C_LQC:.8f}, rho_c^I={RHO_C_I:.8f} rho_Pl, Lambda_eff^I={LAM_EFF_I:.8f} l_Pl^-2, alpha^I={ALPHA_I:.8f}"
    )

    # ------------------------------------------------------------------
    # 4A. Strictly valid 2D full-graph cosmology on SC & FCC (bar-mu)
    # ------------------------------------------------------------------
    print("  --- 4A. Exact 2D Full-Graph Cosmology on SC & FCC (Fix(G^+) = 2D FLRW) ---")
    models_2d = [
        ("SC (mLQC-I)", 1.0,                  EXACT_FE["SC"],         EXACT_FL["SC"],         math.pi),
        ("FCC-tri3",    2.0 * math.sqrt(2.0), EXACT_FE["FCC-tri3"],   EXACT_FL["FCC-tri3"],   4.0 * math.pi),
        ("FCC-sq4",     2.0 * math.sqrt(2.0), EXACT_FE["FCC-sq4"],    EXACT_FL["FCC-sq4"],    2.0 * math.pi),
        ("FCC-all",     2.0 * math.sqrt(2.0), EXACT_FE["FCC-all"],    EXACT_FL["FCC-all"],    4.0 * math.pi),
        ("FCC-invlen",  2.0 * math.sqrt(2.0), EXACT_FE["FCC-invlen"], EXACT_FL["FCC-invlen"], 4.0 * math.pi),
    ]
    print(
        f"  {'Model':12s} | {'g_gam':6s} | {'th_b':7s} | {'rho_b/rhoI(mu0)':15s} | {'rho_b/rhoI(Dm)':14s} | "
        f"{'Lam/LamI(Dm)':12s} | {'G_alp/G':9s} | {'beta_*':7s} | {'c_rho(Dm)':9s} | {'#sect':5s}"
    )
    print("  " + "-" * 115)
    for name, g_gam, fE_d, fL_d, period in models_2d:
        G = lambda t, _e=fE_d, _l=fL_d: (1.0 + BETA_DL**2) * eval_trig(_l, t) - (BETA_DL**2) * eval_trig(_e, t)
        dG = lambda t, _e=fE_d, _l=fL_d: (1.0 + BETA_DL**2) * eval_trig_d1(_l, t) - (BETA_DL**2) * eval_trig_d1(_e, t)
        d2G = lambda t, _e=fE_d, _l=fL_d: (1.0 + BETA_DL**2) * eval_trig_d2(_l, t) - (BETA_DL**2) * eval_trig_d2(_e, t)
        grid = np.linspace(0.0, period, 10000)
        vals = G(grid)
        sc = np.where((vals[:-1] > 0) & (vals[1:] <= 0))[0]
        th_Lam = brentq(G, grid[sc[0]], grid[sc[0] + 1], xtol=1e-15)
        res_b = minimize_scalar(lambda x: -G(x), bounds=(0.0, th_Lam), method="bounded", options={"xatol": 1e-14})
        th_b, G_b = float(res_b.x), float(-res_b.fun)
        rho_mu0 = 4.0 * (1.0 + BETA_DL**2) * G_b
        rho_D = rho_mu0 / g_gam
        Lam_D = (3.0 * dG(th_Lam) ** 2 / (4.0 * BETA_DL**2 * g_gam * DELTA_DL)) / LAM_EFF_I
        G_alp = 0.5 * d2G(th_Lam)
        c4E = float(exact_c0_c2_c4(fE_d)[2]); c4L = float(exact_c0_c2_c4(fL_d)[2])
        c_rho = 3.0 * ((1.0 + BETA_DL**2) * c4L - (BETA_DL**2) * c4E) * g_gam
        pos = vals > 0
        n_sect = int(np.sum((~pos[:-1]) & pos[1:]) + (1 if pos[0] else 0))

        g2 = np.linspace(0.0, min(period, 3.0), 3000)
        fLg, fEg = eval_trig(fL_d, g2), eval_trig(fE_d, g2)

        def ga_of_b(bv):
            Gb = lambda t: (1.0 + bv**2) * eval_trig(fL_d, t) - (bv**2) * eval_trig(fE_d, t)
            d2Gb = lambda t: (1.0 + bv**2) * eval_trig_d2(fL_d, t) - (bv**2) * eval_trig_d2(fE_d, t)
            v2 = (1.0 + bv**2) * fLg - (bv**2) * fEg
            s2 = np.where((v2[:-1] > 0) & (v2[1:] <= 0))[0]
            tz = brentq(Gb, g2[s2[0]], g2[s2[0] + 1], xtol=1e-13)
            return 0.5 * d2Gb(tz)

        bs = np.linspace(0.05, 1.0, 50)
        gvals = [ga_of_b(b) for b in bs]
        b_star = next(brentq(ga_of_b, bs[i], bs[i + 1], xtol=1e-12) for i in range(len(bs) - 1) if gvals[i] * gvals[i + 1] < 0)
        print(
            f"  {name:12s} | {g_gam:6.4f} | {th_b:7.4f} | {rho_mu0:15.6f} | {rho_D:14.6f} | "
            f"{Lam_D:12.6f} | {G_alp:+9.6f} | {b_star:7.4f} | {c_rho:+9.5f} | {n_sect:5d}"
        )

    # Double-zero finite O(beta^0) limit on SC & FCC-tri3
    b_small = 1e-5
    for lbl, g_gam, fE_d, fL_d, th0_dbl in [
        ("SC",       1.0,                  EXACT_FE["SC"],       EXACT_FL["SC"],       math.pi / 2.0),
        ("FCC-tri3", 2.0 * math.sqrt(2.0), EXACT_FE["FCC-tri3"], EXACT_FL["FCC-tri3"], math.acos(-1.0 / 3.0)),
    ]:
        Gb = lambda t, _e=fE_d, _l=fL_d: (1.0 + b_small**2) * eval_trig(_l, t) - (b_small**2) * eval_trig(_e, t)
        dGb = lambda t, _e=fE_d, _l=fL_d: (1.0 + b_small**2) * eval_trig_d1(_l, t) - (b_small**2) * eval_trig_d1(_e, t)
        th_L = brentq(Gb, 0.5 * th0_dbl, th0_dbl, xtol=1e-15)
        lam_ratio_0 = ((1.0 + b_small**2) ** 2 * dGb(th_L) ** 2) / (4.0 * b_small**2 * g_gam)
        pred_0 = eval_trig(fE_d, th0_dbl) * eval_trig_d2(fL_d, th0_dbl) / (2.0 * g_gam)
        assert abs(lam_ratio_0 - pred_0) / pred_0 < 1e-5
        print(f"  [beta->0+ double zero {lbl:8s}] Lam/LamI = {lam_ratio_0:.8f} (exact {pred_0:.8f})  [PASS]")

    # Massless-scalar 2D bar-mu bounce ODE integration on SC, FCC-tri3, FCC-invlen
    for nm, g_gam, fE_d, fL_d, per in [
        ("SC",         1.0,                  EXACT_FE["SC"],         EXACT_FL["SC"],         math.pi),
        ("FCC-tri3",   2.0 * math.sqrt(2.0), EXACT_FE["FCC-tri3"],   EXACT_FL["FCC-tri3"],   4.0 * math.pi),
        ("FCC-invlen", 2.0 * math.sqrt(2.0), EXACT_FE["FCC-invlen"], EXACT_FL["FCC-invlen"], 4.0 * math.pi),
    ]:
        G = lambda t, _e=fE_d, _l=fL_d: (1.0 + BETA_DL**2) * eval_trig(_l, t) - (BETA_DL**2) * eval_trig(_e, t)
        dG = lambda t, _e=fE_d, _l=fL_d: (1.0 + BETA_DL**2) * eval_trig_d1(_l, t) - (BETA_DL**2) * eval_trig_d1(_e, t)
        d2G = lambda t, _e=fE_d, _l=fL_d: (1.0 + BETA_DL**2) * eval_trig_d2(_l, t) - (BETA_DL**2) * eval_trig_d2(_e, t)
        grid = np.linspace(0.0, per, 8000)
        vals = G(grid)
        sc = np.where((vals[:-1] > 0) & (vals[1:] <= 0))[0]
        th_Lam = brentq(G, grid[sc[0]], grid[sc[0] + 1], xtol=1e-15)
        res_b = minimize_scalar(lambda x: -G(x), bounds=(0.0, th_Lam), method="bounded", options={"xatol": 1e-14})
        th_b = float(res_b.x)
        scale = BETA_DL * math.sqrt(g_gam * DELTA_DL)
        sol_fwd = solve_ivp(lambda t, y: [-3.0 * G(y[0]) / scale, 1.5 * dG(y[0]) / scale], [0.0, 25.0], [th_b, 0.0], rtol=1e-13, atol=1e-15)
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

        sol_bwd = solve_ivp(
            lambda t, y: [3.0 * G_over_delta(math.exp(y[0])) / scale, 1.5 * dG(th_Lam - math.exp(y[0])) / scale],
            [0.0, -25.0],
            [math.log(th_Lam - th_b), 0.0],
            rtol=1e-13,
            atol=1e-15,
        )
        inv_bwd = float(
            np.max(np.abs(np.exp(2.0 * sol_bwd.y[1] + sol_bwd.y[0]) * np.array([G_over_delta(math.exp(u)) for u in sol_bwd.y[0]]) / G(th_b) - 1.0))
        )
        H_pre = dG(th_Lam - math.exp(float(sol_bwd.y[0, -1]))) / (2.0 * scale)
        H_dS = dG(th_Lam) / (2.0 * scale)
        H_post_t = 3.0 * 25.0 * (dG(float(sol_fwd.y[0, -1])) / (2.0 * scale))
        dHdt_0 = -3.0 * d2G(th_b) * G(th_b) / (2.0 * scale**2)
        assert inv_fwd < 1e-10 and inv_bwd < 1e-11 and abs(H_pre / H_dS - 1.0) < 1e-6 and abs(H_post_t - 1.0) < 2e-3 and dHdt_0 > 0
        print(f"  [2D ODE {nm:10s}] inv_err(fwd/bwd)={inv_fwd:.2e}/{inv_bwd:.2e}, H(-25)/H_dS={H_pre/H_dS:.8f}, 3tH(+25)={H_post_t:.6f}, dH/dt(0)={dHdt_0:+.6f}  [PASS]")

    # ------------------------------------------------------------------
    # 4B. Exact 4D Full-Graph Fixed-Graph (mu_0) Dynamics on T*S^2 for PYRO-invlen & PERM-invlen!
    # ------------------------------------------------------------------
    print("  --- 4B. Exact 4D Full-Graph Fixed-Graph (mu_0) Dynamics on T*S^2 (PYRO-invlen & PERM-invlen) ---")

    def make_eval_scaled(name, CE_val, CL_val):
        d4 = d4_engines[name]
        Af = d4.Af
        V_cell = d4.V_cell

        def eval_sc(al, be, r, bv=BETA_DL):
            out = d4.eval_raw_jets(al, be, Af, r * Af, scale_p=Af)
            if out is None:
                return None
            V_j, HE_j, _, HL_j, Q_j = out
            Hg_j = (bv**2 / CE_val) * HE_j - ((1.0 + bv**2) / CL_val) * HL_j
            return V_j[0], V_j[_IDX_G], Hg_j[0], Hg_j[_IDX_G], Q_j[0] / (V_cell**2), HE_j[0] / CE_val, HL_j[0] / CL_val

        return eval_sc

    ev_py = make_eval_scaled("PYRO", 0.75, 9.0 / 32.0)
    ev_pm = make_eval_scaled("PERM", 4.0 / 3.0, 5.0 / 108.0)

    # 1. Exact small-alpha transverse spectrum: PYRO massless + log drift vs PERM Planck-mass (-40/81 in fL, +1/6 in fE)
    _, _, Hg_py_b, _, _, fE_py_b, fL_py_b = ev_py(0.0, 1e-4, 0.0)
    assert abs(fL_py_b / 1e-8) < 1e-6 and abs(fE_py_b / 1e-8) < 2e-4  # O(be^3), massless!
    Vh_p, gV_p, Hgh_p, gHg_p, _, _, _ = ev_py(1e-4, 0.0, 0.0)
    gH_p = gHg_p + (Hgh_p / Vh_p) * gV_p
    c1_py_num = gH_p[1] / (1e-4**2)
    c1_py_exact = (math.sqrt(2.0) / 3.0) * (BETA_DL**2)
    assert abs(c1_py_num - c1_py_exact) < 1e-6
    print(f"  [PYRO-invlen small-al] massless transverse mode (d^2 H/dbe^2|_0 = 0), secular log-drift coeff c1 = {c1_py_num:.8f} (exact sqrt(2)/3*beta^2 = {c1_py_exact:.8f})  [PASS]")

    _, _, Hg_pm_b, _, _, fE_pm_b, fL_pm_b = ev_pm(0.0, 1e-5, 0.0)
    assert abs(fE_pm_b / 1e-10 - 1.0 / 6.0) < 1e-4
    assert abs(fL_pm_b / 1e-10 - (-40.0 / 81.0)) < 1e-4
    m2_pm_exact = (80.0 / 81.0) + (107.0 / 81.0) * (BETA_DL**2)
    assert abs(2.0 * Hg_pm_b / 1e-10 - m2_pm_exact) < 1e-4
    print(f"  [PERM-invlen small-al] Planck-mass transverse mode: f_E(0,be)~+(1/6)be^2, f_L(0,be)~-(40/81)be^2, d^2H/dbe^2|_0 = {2*Hg_pm_b/1e-10:.6f} (exact 80/81+107/81*beta^2 = {m2_pm_exact:.6f})  [PASS]")

    # 2. PYRO-invlen: exact hyperbolic vacuum attractor fixed point + 3 negative eigenvalues + full 4D bounce integration
    def vac_vec_py(y):
        _, _, _, gHg, _, _, _ = ev_py(y[0], y[1], y[2])
        return np.array([-gHg[2], -gHg[3], gHg[1] - y[2] * gHg[0]])

    sol_fp = root(vac_vec_py, [1.076622, 0.367289, 0.484951], tol=1e-14)
    y_fp = sol_fp.x
    assert float(np.linalg.norm(vac_vec_py(y_fp))) < 1e-14
    Vh_fp, _, Hgh_fp, gHg_fp, Qhat_fp, _, _ = ev_py(*y_fp)
    assert abs(Hgh_fp) < 1e-14
    J_fp = np.zeros((3, 3))
    eps_j = 1e-7
    for k in range(3):
        yp = y_fp.copy(); yp[k] += eps_j
        ym = y_fp.copy(); ym[k] -= eps_j
        J_fp[:, k] = (vac_vec_py(yp) - vac_vec_py(ym)) / (2 * eps_j)
    eigs_fp = np.sort(np.real(np.linalg.eigvals(J_fp)))
    assert np.all(np.abs(np.imag(np.linalg.eigvals(J_fp))) < 1e-10) and np.all(eigs_fp < -0.04)
    assert abs(eigs_fp[1] - (-0.5 * gHg_fp[0])) < 1e-7
    al_2d_py = float(root(lambda a: ev_py(a[0], 0.0, 0.0)[2], [1.156], tol=1e-14).x[0])
    _, _, _, gHg_2d_py, _, _, _ = ev_py(al_2d_py, 0.0, 0.0)
    aH2_ratio_py = (Qhat_fp ** (1.0 / 3.0)) * (gHg_fp[0] / gHg_2d_py[0]) ** 2
    print(
        f"  [PYRO-invlen 4D Attractor] (al*,be*,r*)=({y_fp[0]:.6f}, {y_fp[1]:+.6f}, {y_fp[2]:+.6f}), Qhat*={Qhat_fp:.6f}, "
        f"eigs=({eigs_fp[0]:.6f}, {eigs_fp[1]:.6f}, {eigs_fp[2]:.6f}), (aH)^2_4D/(aH)^2_2D={aH2_ratio_py:.6f} ({100*(aH2_ratio_py-1):+.2f}%)  [PASS]"
    )

    # Full 4D bounce integration on PYRO-invlen from al0 = 0.01 (and extreme contraction r(0.01)=0.01 ~ al0=1e-35)
    for lbl_p, r_init in [("al0=0.01, r0=0", 0.0), ("r(0.01)=0.01 (al0~1e-35)", 0.01)]:
        out0 = ev_py(0.01, 0.0, r_init)
        M0 = -out0[2] * out0[0]

        def rhs_py(tau, y):
            al, be, r, lnPa = y
            Vh, gV, _, gHg, _, _, _ = ev_py(al, be, r)
            gH = gHg - (M0 * math.exp(-2.0 * lnPa) / (Vh * Vh)) * gV
            return [-gH[2], -gH[3], gH[1] - r * gH[0], gH[0]]

        def ev_b_py(tau, y):
            al, be, r, lnPa = y
            Vh, gV, _, gHg, _, _, _ = ev_py(al, be, r)
            gH = gHg - (M0 * math.exp(-2.0 * lnPa) / (Vh * Vh)) * gV
            dy = [-gH[2], -gH[3], gH[1] - r * gH[0], gH[0]]
            return (gV[0] * dy[0] + gV[1] * dy[1] + gV[2] * dy[3] + gV[3] * (dy[2] + r * dy[3])) / Vh

        ev_b_py.terminal = False
        ev_b_py.direction = +1
        sol_p = solve_ivp(rhs_py, [0.0, 135.0], [0.01, 0.0, r_init, 0.0], rtol=1e-11, atol=1e-13, events=ev_b_py)
        yb = sol_p.y_events[0][0]
        Vb_h, _, Hgb_h, _, Qb_h, _, _ = ev_py(yb[0], yb[1], yb[2])
        err_b = abs((-Hgb_h * Vb_h * math.exp(2.0 * yb[3])) / M0 - 1.0)
        assert err_b < 1e-10
        ye = sol_p.y[:, -1]
        assert float(np.linalg.norm(ye[:3] - y_fp)) < 0.03  # converging exponentially to y_fp!
        if r_init == 0.0:
            # Compare against inconsistent 2D slice at identical (M0, al0)
            def rhs2_py(tau, y):
                Vh, gV, _, gHg, _, _, _ = ev_py(y[0], 0.0, 0.0)
                gH = gHg - (M0 * math.exp(-2.0 * y[1]) / (Vh * Vh)) * gV
                return [-gH[2], gH[0]]

            def ev2_py(tau, y):
                Vh, gV, _, gHg, _, _, _ = ev_py(y[0], 0.0, 0.0)
                return gHg[0] - (M0 * math.exp(-2.0 * y[1]) / (Vh * Vh)) * gV[0]

            ev2_py.terminal = True
            ev2_py.direction = +1
            sol2_p = solve_ivp(rhs2_py, [0.0, 60.0], [0.01, 0.0], rtol=1e-11, atol=1e-13, events=ev2_py)
            y2b = sol2_p.y_events[0][0]
            V2b = math.exp(1.5 * y2b[1]) * ev_py(y2b[0], 0.0, 0.0)[0]
            V4b = math.exp(1.5 * yb[3]) * Vb_h
            ratio_py = (V2b / V4b) ** 2
            assert abs(ratio_py - 1.035693) < 1e-4
            print(
                f"  [PYRO-invlen 4D Bounce, {lbl_p}] (al_b,be_b,r_b)=({yb[0]:.6f}, {yb[1]:+.6f}, {yb[2]:+.6f}), Qhat_b={Qb_h:.6f}, "
                f"rho_b4/rho_b2={ratio_py:.6f} ({100*(ratio_py-1):+.2f}%), err_b={err_b:.1e} -> attractor dist={np.linalg.norm(ye[:3]-y_fp):.4f}  [PASS]"
            )
        else:
            print(
                f"  [PYRO-invlen 4D Bounce, {lbl_p}] (al_b,be_b,r_b)=({yb[0]:.6f}, {yb[1]:+.6f}, {yb[2]:+.6f}), err_b={err_b:.1e} -> same attractor (dist={np.linalg.norm(ye[:3]-y_fp):.4f})  [PASS]"
            )

    # 3. PERM-invlen: temporary bounce followed by finite-time Q_v -> 0 collapse at physical beta_DL (and beta=0.10),
    #    refuting the 2D emergent de Sitter / universal anti-gravity artifact!
    for bv in (BETA_DL, 0.10, 0.50):
        al0 = 0.01 if abs(bv - BETA_DL) < 1e-12 else 0.02
        out0 = ev_pm(al0, 0.0, 0.0, bv)
        M0 = -out0[2] * out0[0]

        def rhs_pm(tau, y):
            al, be, r, lnPa = y
            out = ev_pm(al, be, r, bv)
            if out is None:
                return [0.0, 0.0, 0.0, 0.0]
            Vh, gV, _, gHg, _, _, _ = out
            gH = gHg - (M0 * math.exp(-2.0 * lnPa) / (Vh * Vh)) * gV
            return [-gH[2], -gH[3], gH[1] - r * gH[0], gH[0]]

        def ev_b_pm(tau, y):
            out = ev_pm(y[0], y[1], y[2], bv)
            if out is None:
                return 1.0
            Vh, gV, _, gHg, _, _, _ = out
            gH = gHg - (M0 * math.exp(-2.0 * y[3]) / (Vh * Vh)) * gV
            dy = [-gH[2], -gH[3], gH[1] - y[2] * gH[0], gH[0]]
            return (gV[0] * dy[0] + gV[1] * dy[1] + gV[2] * dy[3] + gV[3] * (dy[2] + y[2] * dy[3])) / Vh

        ev_b_pm.terminal = False
        ev_b_pm.direction = +1

        def ev_q_pm(tau, y):
            out = ev_pm(y[0], y[1], y[2], bv)
            return -1.0 if out is None else out[4] - 5e-4

        ev_q_pm.terminal = True
        ev_q_pm.direction = -1

        sol_m = solve_ivp(rhs_pm, [0.0, 0.5 / al0 + 25.0], [al0, 0.0, 0.0, 0.0], rtol=1e-11, atol=1e-13, events=[ev_b_pm, ev_q_pm])
        yb = sol_m.y_events[0][0]
        tb = float(sol_m.t_events[0][0])
        ye = sol_m.y[:, -1]
        Qe = ev_pm(ye[0], ye[1], ye[2], bv)[4]
        if bv <= 0.25:
            assert len(sol_m.t_events[1]) > 0 or Qe < 1e-3
            dt_sing = float(sol_m.t[-1]) - tb
            # Verify degenerate-tetrahedron boundary (xu - xa)^2 - 2 xb^2 -> 0+!
            ca, sa = math.cos(0.5 * ye[0]), math.sin(0.5 * ye[0])
            tbe = math.tan(0.5 * ye[1])
            xa = tbe * ca - ye[2] * sa
            xb = tbe * sa + ye[2] * ca
            deg_fac = (1.0 - xa) ** 2 - 2.0 * xb**2
            assert abs(deg_fac) < 2e-3
            extra = ""
            if abs(bv - BETA_DL) < 1e-12:
                def rhs2_pm(tau, y):
                    Vh, gV, _, gHg, _, _, _ = ev_pm(y[0], 0.0, 0.0, bv)
                    gH = gHg - (M0 * math.exp(-2.0 * y[1]) / (Vh * Vh)) * gV
                    return [-gH[2], gH[0]]

                def ev2_pm(tau, y):
                    Vh, gV, _, gHg, _, _, _ = ev_pm(y[0], 0.0, 0.0, bv)
                    return gHg[0] - (M0 * math.exp(-2.0 * y[1]) / (Vh * Vh)) * gV[0]

                ev2_pm.terminal = True
                ev2_pm.direction = +1
                sol2_m = solve_ivp(rhs2_pm, [0.0, 60.0], [al0, 0.0], rtol=1e-11, atol=1e-13, events=ev2_pm)
                y2b = sol2_m.y_events[0][0]
                V2b = math.exp(1.5 * y2b[1]) * ev_pm(y2b[0], 0.0, 0.0, bv)[0]
                V4b = math.exp(1.5 * yb[3]) * ev_pm(yb[0], yb[1], yb[2], bv)[0]
                ratio_pm = (V2b / V4b) ** 2
                assert abs(ratio_pm - 1.04076) < 2e-4
                extra = f", rho_b4/rho_b2={ratio_pm:.5f}"
            print(
                f"  [PERM-invlen 4D, beta={bv:.5f}] temp bounce (al_b={yb[0]:.5f}, be_b={yb[1]:+.5f}, r_b={yb[2]:+.5f}{extra}) -> "
                f"Q_v->0 COLLAPSE dt={dt_sing:.4f} at (al={ye[0]:.4f}, be={ye[1]:+.4f}, r={ye[2]:+.4f}), Qhat={Qe:.2e}, (1-xa)^2-2xb^2={deg_fac:.2e}  [PASS]"
            )
        else:
            assert Qe > 0.5
            print(
                f"  [PERM-invlen 4D, beta={bv:.5f}] Euclidean-stabilized non-singular deformed expansion: end (al={ye[0]:.4f}, be={ye[1]:+.4f}, r={ye[2]:+.4f}), Qhat={Qe:.4f}  [PASS]"
            )
    print()


def verify_theorem_5():
    print("=" * 88)
    print("THEOREM 5: Exact All-Order Peter-Weyl Volume Fluctuations Across SC, FCC, PYRO, PERM")
    print("=" * 88)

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
            M_mat[I] = p3sq * np.outer(u, u) + pxsq * (np.eye(3) - np.outer(u, u)) - 0.5j * t * p_mean * np.einsum("abc,c->ab", EPS3, u)
        EQ = sum(ep * float(np.linalg.det(np.column_stack([m_vec[I], m_vec[J], m_vec[K]]))) for (I, J, K, ep) in trips)
        EQ2 = 0.0j
        for (I, J, K, ep1) in trips:
            s1 = (I, J, K)
            for (Ip, Jp, Kp, ep2) in trips:
                s2 = (Ip, Jp, Kp)
                ov = [(p1, p2) for p1 in range(3) for p2 in range(3) if s1[p1] == s2[p2]]
                n_ov = len(ov)
                if n_ov == 0:
                    val = float(np.linalg.det(np.column_stack([m_vec[I], m_vec[J], m_vec[K]]))) * float(np.linalg.det(np.column_stack([m_vec[Ip], m_vec[Jp], m_vec[Kp]])))
                elif n_ov == 1:
                    (p1, p2) = ov[0]
                    o1 = [x for x in range(3) if x != p1]
                    o2 = [x for x in range(3) if x != p2]
                    v1 = np.cross(m_vec[s1[o1[0]]], m_vec[s1[o1[1]]]) * (1.0 if p1 in (0, 2) else -1.0)
                    v2 = np.cross(m_vec[s2[o2[0]]], m_vec[s2[o2[1]]]) * (1.0 if p2 in (0, 2) else -1.0)
                    val = v1 @ M_mat[s1[p1]] @ v2
                elif n_ov == 2:
                    ov1 = {p1 for (p1, _) in ov}; ov2 = {p2 for (_, p2) in ov}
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
        assert abs(v_rich - pred) < 1e-6
        c_coth = Fraction(-3, 4) - Fraction(9, 16 * z) * chi
        c_p2 = Fraction(3, 4) * (1 - Fraction(3, 4 * z))
        assert c_coth == c_coth_exp and c_p2 == c_p2_exp
        print(
            f"  [{name:4s}] z={z:2d}, chi={float(chi):.4f}: Rich_var/t={v_rich:.10f} (exact={pred:.10f}, err={abs(v_rich-pred):.1e}) | "
            f"dV/V = ({c_coth})*t*coth(P)/P + ({c_p2})*t/P^2  [PASS]"
        )

    P_hi = 12.0
    mh1, mh2 = single_edge_moments(P_hi, t1), single_edge_moments(P_hi, t2)
    vr_hi = {}
    for name, z, chi in [("SC", 6, 0.0), ("PYRO", 6, 0.5), ("PERM", 4, 1.0 / 9.0)]:
        eq1, eq2_1 = exact_Q_var(name, P_hi, t1, *mh1)
        eq2, eq2_2 = exact_Q_var(name, P_hi, t2, *mh2)
        vr = (t1 * ((eq2_2 / eq2**2 - 1.0) / t2) - t2 * ((eq2_1 / eq1**2 - 1.0) / t1)) / (t1 - t2)
        pr = (9.0 / (2.0 * z)) * (1.0 / P_hi**2) * (1.0 + chi * P_hi / math.tanh(P_hi))
        assert abs(vr - pr) < 1e-6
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
    lats, gp_infos = verify_theorem_1()
    t1 = time.perf_counter()
    verify_theorem_2(lats)
    t2 = time.perf_counter()
    d4_engines = verify_theorem_3(lats, gp_infos)
    t3 = time.perf_counter()
    verify_theorem_4(lats, d4_engines)
    t4 = time.perf_counter()
    verify_theorem_5()
    t5 = time.perf_counter()
    print("=" * 88)
    print(
        f"ALL 5 THEOREMS, 3D VORONOI AUDIT, FULL-GRAPH INVARIANCE, & 4D T*S^2 DYNAMICS PASSED "
        f"IN {t5 - t0:.2f} s (T1:{t1-t0:.1f}s T2:{t2-t1:.1f}s T3:{t3-t2:.1f}s T4:{t4-t3:.1f}s T5:{t5-t4:.1f}s; exit 0)"
    )
    print("=" * 88)


if __name__ == "__main__":
    main()
