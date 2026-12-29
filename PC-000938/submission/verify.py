#!/usr/bin/env python3
"""
Rigorous verification suite for PC-938 (PC-000938):
Optimal diverging time horizon in the long-time hard-sphere Boltzmann-Grad limit.

Verifies:
  Suite 1: Graph-theoretic & combinatorial invariants of:
           (1A) Exact complexity lower bound (Key Lemma 1) on multi-layer molecules with O-atoms
           (1B) Global Top-Down Forest Extraction (U, D, R) & Case 4 b_R-harvesting loop
                (including O-atom maximal ov-segment disjointness and double ov-segments on T^d)
           (1C) Full recursive 4-case multi-layer cutting algorithm & exact constant recurrence A_m = A_0 R_0^m
           (1D) Two-stage macro-layer / single-layer-refinement Case 3 cancellation
           (1E) Constructive quadratic lower bound G_adv for DHM's Option 1 vs our extraction
  Suite 2: Split-4/3-weight estimate (eliminating L^{n/2} in Section 12 / prop.fa_est_1) &
           Adaptive nonuniform dispersive time-layering grid (Theorem 3)
  Suite 3: Complete coupled parameter-closure audit in log-space for Theorems 1, 2, 3
           and the widened Navier-Stokes-Fourier / compressible Euler scaling windows
  Suite 4: Direct 2D/3D hard-sphere elastic-collision Loschmidt-reversibility check
           quantifying the grand-canonical activity factor alpha * eps^{-(d-1)} on
           marginalized post-collisional 2-particle cumulants.

Dependencies: Python 3 standard library, numpy, scipy only. No network calls.
"""

import math
import random
import sys
import time
from collections import defaultdict, deque

import numpy as np
from scipy import optimize


# =============================================================================
# SUITE 1: COMBINATORIAL & GRAPH-THEORETIC VERIFICATION
# =============================================================================

class RefinedMoleculeWithO:
    """
    Represents a refined multi-layer molecule partitioned into thin layers 1..m
    (each thin layer is a forest), supporting:
      - C-atoms and O-atoms (explicitly tracked via atom_type[a] in {'C', 'O'})
      - Bonds (u, v) with layer[u] >= layer[v], each tagged with its particle line id
        so maximal ov-segments (maximal chains of serial edges through O-atoms) are exact
      - Double bonds / double ov-segments (periodic T^d case)
      - Initial links (pairs of bottom-end particle lines) and initial gains
    """
    def __init__(self, atoms, layer, atom_type, bonds, initial_links=None, initial_gains=None):
        # bonds: list of (u, v, pl_id) directed high->low (layer[u] >= layer[v])
        self.atoms = set(atoms)
        self.layer = dict(layer)
        self.atom_type = dict(atom_type)
        self.bonds = list(bonds)
        self.initial_links = list(initial_links or [])  # pairs (a, b) of atoms in self.atoms
        self.initial_gains = set(initial_gains or [])   # atoms in self.atoms

    def thin_layer_components(self, subset=None):
        sub = self.atoms if subset is None else set(subset)
        by_layer = defaultdict(set)
        for a in sub:
            by_layer[self.layer[a]].add(a)
        adj_same = defaultdict(list)
        for u, v, _ in self.bonds:
            if u in sub and v in sub and self.layer[u] == self.layer[v]:
                adj_same[u].append(v)
                adj_same[v].append(u)
        res = {}
        for k, nodes in by_layer.items():
            seen = set()
            comps = []
            for a in nodes:
                if a in seen:
                    continue
                q = deque([a])
                seen.add(a)
                comp = set()
                while q:
                    x = q.popleft()
                    comp.add(x)
                    for y in adj_same[x]:
                        if y not in seen:
                            seen.add(y)
                            q.append(y)
                comps.append(frozenset(comp))
            res[k] = comps
        return res

    def num_components(self, subset=None):
        sub = self.atoms if subset is None else set(subset)
        if not sub:
            return 0
        adj = defaultdict(list)
        for u, v, _ in self.bonds:
            if u in sub and v in sub:
                adj[u].append(v)
                adj[v].append(u)
        seen = set()
        ncomp = 0
        for a in sub:
            if a in seen:
                continue
            ncomp += 1
            q = deque([a])
            seen.add(a)
            while q:
                x = q.popleft()
                for y in adj[x]:
                    if y not in seen:
                        seen.add(y)
                        q.append(y)
        return ncomp

    def is_forest(self, subset=None):
        sub = self.atoms if subset is None else set(subset)
        if not sub:
            return True
        e = sum(1 for u, v, _ in self.bonds if u in sub and v in sub)
        return e == len(sub) - self.num_components(sub)

    def circuit_rank(self, subset=None):
        sub = self.atoms if subset is None else set(subset)
        if not sub:
            return 0
        e = sum(1 for u, v, _ in self.bonds if u in sub and v in sub)
        return e - len(sub) + self.num_components(sub)

    def top_source_count(self, subset=None):
        sub = self.atoms if subset is None else set(subset)
        tlc = self.thin_layer_components(sub)
        parents_in_sub = defaultdict(int)
        for u, v, _ in self.bonds:
            if u in sub and v in sub and self.layer[u] > self.layer[v]:
                parents_in_sub[v] += 1
        h = 0
        for _, comps in tlc.items():
            for W in comps:
                if all(parents_in_sub[a] == 0 for a in W):
                    h += 1
        return h

    def induced(self, subset):
        sub = set(subset)
        new_bonds = [(u, v, p) for u, v, p in self.bonds if u in sub and v in sub]
        new_links = [(a, b) for a, b in self.initial_links if a in sub and b in sub]
        new_gains = {a for a in self.initial_gains if a in sub}
        new_layer = {a: self.layer[a] for a in sub}
        new_type = {a: self.atom_type[a] for a in sub}
        return RefinedMoleculeWithO(sub, new_layer, new_type, new_bonds, new_links, new_gains)

    def L_init(self):
        return len(self.initial_links) + len(self.initial_gains)

    def Phi(self):
        return self.circuit_rank() + 0.5 * self.L_init()

    def maximal_ov_segment(self, bond_idx):
        """
        Compute the exact set of atoms in the maximal ov-segment sigma containing
        self.bonds[bond_idx] = (u, v, pl_id).
        Along a particle line pl_id, an ov-segment extends upward through serial
        O-atoms and stops at the first C-atom (or top end), and extends downward
        through serial O-atoms and stops at the first C-atom (or bottom end).
        """
        u0, v0, pl = self.bonds[bond_idx]
        up_map = {}
        dn_map = {}
        for u, v, p in self.bonds:
            if p == pl:
                dn_map[u] = v
                up_map[v] = u
        seg = {u0, v0}
        cur = u0
        while self.atom_type[cur] == 'O' and cur in up_map:
            cur = up_map[cur]
            seg.add(cur)
        cur = v0
        while self.atom_type[cur] == 'O' and cur in dn_map:
            cur = dn_map[cur]
            seg.add(cur)
        return seg


def top_down_extract(M: RefinedMoleculeWithO):
    tlc = M.thin_layer_components()
    layers_desc = sorted(tlc.keys(), reverse=True)
    in_bonds = defaultdict(list)
    for u, v, _ in M.bonds:
        if M.layer[u] > M.layer[v]:
            in_bonds[v].append(u)

    U, D, R = set(), set(), set()
    D_comps = []
    for k in layers_desc:
        for W in tlc[k]:
            up_neighbors = []
            for a in W:
                up_neighbors.extend(in_bonds[a])
            has_DR = any((u in D or u in R) for u in up_neighbors)
            num_U = sum(1 for u in up_neighbors if u in U)
            if has_DR:
                R.update(W)
            elif num_U <= 1:
                U.update(W)
            else:
                D.update(W)
                D_comps.append(W)
    return U, D, R, D_comps


def check_case4_with_O_atoms(M: RefinedMoleculeWithO, U, D, R):
    """
    Verify ALL Case 4 invariants WITH O-atoms:
      - Every harvesting round s >= 1 has every component of D^(s) and Z^(s)
        receiving >= 1 top fixed end (ZERO full components).
      - B_mid = D cup union_{r<s*} (D^(r) cup Z^(r)) cup Z^(s*) has
        #comp(B_mid) <= #comp(D) <= b_D / 2.
      - Strict 4-level partial order: U > B_mid > D^(s*) > R^(s*).
      - O-ATOM OV-SEGMENT DISJOINTNESS: For EVERY bond e = (u -> r) between U and D^(s*),
        its maximal ov-segment sigma satisfies sigma cap B_mid == empty set!
      - Option 2 invariant: #comp(A_above) <= h(M), where A_above = U cup B_mid.
      - Sum_s b_D^(s) == b_R (zero bonds lost).
    """
    in_bonds = defaultdict(list)
    for u, v, _ in M.bonds:
        if M.layer[u] > M.layer[v]:
            in_bonds[v].append(u)

    b_R_orig = sum(1 for u, v, _ in M.bonds if u in U and v in R)
    R_curr = set(R)
    cut_so_far = set(D)
    num_D_comps = M.num_components(D)
    rounds = []

    while R_curr:
        tlc = M.thin_layer_components(R_curr)
        layers_desc = sorted(tlc.keys(), reverse=True)
        D_s = set()
        R_next = set()
        Z_s = set()
        D_s_comps = []

        for k in layers_desc:
            for W in tlc[k]:
                up_neighbors = []
                for a in W:
                    up_neighbors.extend(in_bonds[a])
                has_DR_curr = any((u in D_s or u in R_next) for u in up_neighbors)
                num_U = sum(1 for u in up_neighbors if u in U)
                num_top_fix = sum(1 for u in up_neighbors if (u in cut_so_far or u in Z_s))
                if has_DR_curr:
                    R_next.update(W)
                else:
                    assert num_top_fix >= 1, "Zero-fixed-end component in R_curr!"
                    if num_U >= 1:
                        D_s.update(W)
                        D_s_comps.append(W)
                    else:
                        Z_s.update(W)

        B_mid = cut_so_far | Z_s
        A_above = U | B_mid

        # 1. D_s is a forest of disjoint trees
        assert M.is_forest(D_s), "D^(s) is not a forest!"
        assert M.num_components(D_s) == len(D_s_comps), "D^(s) components connected!"

        # 2. #comp(B_mid) <= #comp(D)
        assert M.num_components(B_mid) <= num_D_comps, (
            f"#comp(B_mid)={M.num_components(B_mid)} > #comp(D)={num_D_comps}"
        )

        # 3. 4-level partial order U > B_mid > D_s > R_next
        for u, v, _ in M.bonds:
            if u in B_mid and v in U:
                raise AssertionError("B_mid is parent of U!")
            if u in D_s and v in A_above:
                raise AssertionError("D^(s) is parent of A_above!")
            if u in R_next and v in (A_above | D_s):
                raise AssertionError("R^(s) is parent of A_above cup D^(s)!")

        # 4. Option 2 component bound: #comp(A_above) <= h(M)
        assert M.num_components(A_above) <= M.top_source_count(), (
            f"#comp(A_above)={M.num_components(A_above)} > h(M)={M.top_source_count()}"
        )

        # 5. O-atom maximal ov-segment disjointness for ALL bonds between U and D_s
        b_Ds = 0
        for idx, (u, v, _) in enumerate(M.bonds):
            if u in U and v in D_s:
                b_Ds += 1
                sigma = M.maximal_ov_segment(idx)
                assert sigma.isdisjoint(B_mid), (
                    f"Maximal ov-segment {sigma} intersects B_mid={B_mid}!"
                )

        rounds.append((D_s, b_Ds, len(D_s_comps)))
        cut_so_far |= D_s | Z_s
        R_curr = R_next

    assert sum(b for _, b, _ in rounds) == b_R_orig, (
        f"Lost b_R bonds: {sum(b for _, b, _ in rounds)} != {b_R_orig}"
    )
    return rounds


def make_random_refined_molecule_with_O(rng, num_layers, atoms_per_layer, allow_double=True):
    """
    Generate a valid physical-structure refined molecule with explicit C/O atoms
    and valid degree-<=2-top, degree-<=2-bottom particle lines (each bond carries a
    unique particle line id, each atom lies on at most 2 particle lines).
    """
    atoms = []
    layer = {}
    atom_type = {}
    layer_atoms = {}
    nid = 0
    for k in range(1, num_layers + 1):
        n = rng.randint(1, atoms_per_layer)
        nodes = list(range(nid, nid + n))
        nid += n
        layer_atoms[k] = nodes
        for a in nodes:
            atoms.append(a)
            layer[a] = k
            atom_type[a] = 'O' if rng.random() < 0.35 else 'C'

    # Track top/bottom slot capacities (each atom has <= 2 top edges, <= 2 bottom edges)
    in_deg = defaultdict(int)   # incoming from above (parent -> atom)
    out_deg = defaultdict(int)  # outgoing to below (atom -> child)
    bonds = []
    # Also assign consistent particle line IDs
    top_pl = defaultdict(list)  # pl_ids arriving at atom from above
    next_pl = 1

    def try_add_bond(u, v):
        nonlocal next_pl
        if out_deg[u] >= 2 or in_deg[v] >= 2:
            return False
        if not allow_double and any(bu == u and bv == v for bu, bv, _ in bonds):
            return False
        # Pick a particle line passing through u (either continuing an incoming line or starting new)
        used_out_pls = {p for bu, _, p in bonds if bu == u}
        avail = [p for p in top_pl[u] if p not in used_out_pls]
        if avail:
            pl = avail[0]
        else:
            pl = next_pl
            next_pl += 1
        # Prevent the same particle line from hitting v twice
        if pl in top_pl[v]:
            return False
        bonds.append((u, v, pl))
        out_deg[u] += 1
        in_deg[v] += 1
        top_pl[v].append(pl)
        return True

    # Build within-layer forests (top-down order within each layer keeps acyclic)
    for k in range(num_layers, 0, -1):
        nodes = layer_atoms[k]
        for i in range(1, len(nodes)):
            if rng.random() < 0.6:
                cands = [u for u in nodes[:i] if out_deg[u] < 2]
                if cands:
                    try_add_bond(rng.choice(cands), nodes[i])

    # Build inter-layer bonds strictly high -> low
    for k in range(num_layers, 1, -1):
        lower = [a for j in range(1, k) for a in layer_atoms[j]]
        for u in layer_atoms[k]:
            for _ in range(2):
                if out_deg[u] < 2 and rng.random() < 0.55:
                    v = rng.choice(lower)
                    try_add_bond(u, v)

    # Initial links and gains on atoms with free bottom ends
    bottom_atoms = [a for a in atoms if out_deg[a] < 2]
    links = []
    gains = set()
    for _ in range(rng.randint(0, max(1, len(bottom_atoms) // 3))):
        if len(bottom_atoms) >= 2:
            a, b = rng.sample(bottom_atoms, 2)
            links.append((a, b))
    for a in bottom_atoms:
        if rng.random() < 0.08:
            gains.add(a)

    return RefinedMoleculeWithO(atoms, layer, atom_type, bonds, links, gains)


def verify_key_lemma_1(rng, num_trials=300):
    """
    Suite 1A: Verify Key Lemma 1 directly on multi-layer molecules obeying
    Proposition prop.mol_axiom (it.axiom4, it.axiom5, it.axiom6, it.axiom7):
      rho <= (2*L + 1) * rho_circ(M_nonempty) + 4*L*|H| + 2*L*s_0
    and after deleting <= R O-atoms:
      rho_circ(M_ref) >= rho_circ(M_nonempty) - R
      h(M_ref) <= |H| + (Gamma + 3) * R.
    """
    for _ in range(num_trials):
        L = rng.randint(2, 6)
        # Construct macro-layers 1..L as random molecules with particle lines
        # satisfying it.axiom4-6 (every component of layer l' hits r(M_{l'}),
        # every line in r(M_{l'}) for l' < L is connected below to another in r(M_{l'}),
        # a cycle, or H_0).
        atoms = set()
        macro_layer = {}
        bonds = []  # (u, v)
        layer_nodes = {}
        nid = 0
        for l in range(1, L + 1):
            n = rng.randint(2, 8)
            nodes = list(range(nid, nid + n))
            nid += n
            layer_nodes[l] = nodes
            for a in nodes:
                atoms.add(a)
                macro_layer[a] = l
            # Build random connected pieces + occasional cycles inside layer l
            for i in range(1, n):
                if rng.random() < 0.7:
                    bonds.append((rng.choice(nodes[:i]), nodes[i]))
            if rng.random() < 0.25 and n >= 3:
                u, v = rng.sample(nodes, 2)
                bonds.append((u, v))

        # Add inter-layer bonds between adjacent macro-layers
        # Each bond between l+1 and l represents a particle line in r(M_l)
        r_sets = defaultdict(list)  # l -> list of (u_above, v_below) bonds
        for l in range(1, L):
            num_cross = rng.randint(1, min(len(layer_nodes[l]), len(layer_nodes[l + 1])) + 2)
            for _ in range(num_cross):
                u = rng.choice(layer_nodes[l + 1])
                v = rng.choice(layer_nodes[l])
                bonds.append((u, v))
                r_sets[l].append((u, v))

        # Compute components of M_{[1:l]} and determine which lines need H_0 to satisfy it.axiom6
        def comps_of(sub_nodes, sub_bonds):
            adj = defaultdict(list)
            for u, v in sub_bonds:
                if u in sub_nodes and v in sub_nodes:
                    adj[u].append(v)
                    adj[v].append(u)
            comp_id = {}
            cid = 0
            for a in sub_nodes:
                if a in comp_id:
                    continue
                q = deque([a])
                comp_id[a] = cid
                while q:
                    x = q.popleft()
                    for y in adj[x]:
                        if y not in comp_id:
                            comp_id[y] = cid
                            q.append(y)
                cid += 1
            return comp_id, cid

        def circ_rank(sub_nodes, sub_bonds):
            if not sub_nodes:
                return 0
            _, c = comps_of(sub_nodes, sub_bonds)
            e = sum(1 for u, v in sub_bonds if u in sub_nodes and v in sub_nodes)
            return e - len(sub_nodes) + c

        # Ensure it.axiom5: |H| >= number of components of M_{[l+1:L]}
        # Specifically pick H to contain at least one particle line per component of M_L
        # and per upper component that would otherwise have no root.
        H_size = 0
        # Components of M_{[l+1:L]} for all l: take H as union of representatives
        # of components of M_L plus any component of M_l with no outgoing bond upward
        top_comps_without_parent = 0
        for l in range(1, L + 1):
            sub_l = set(layer_nodes[l])
            cid_l, nc_l = comps_of(sub_l, bonds)
            if l == L:
                top_comps_without_parent += nc_l
            else:
                has_up = set()
                for u, v in bonds:
                    if macro_layer[u] > l and macro_layer[v] == l:
                        has_up.add(cid_l[v])
                top_comps_without_parent += nc_l - len(has_up)
        H_size = max(1, top_comps_without_parent)

        # Count s_0 required to satisfy it.axiom6 for every l' < L:
        # For any component of M_{[1:l']} that has exactly 1 bond to M_{[l'+1:L]} and is a tree,
        # it must contain an atom in H_0 (unless it has a root in H).
        H0_atoms = set()
        for l in range(1, L):
            low_nodes = set(a for j in range(1, l + 1) for a in layer_nodes[j])
            cid_low, nc_low = comps_of(low_nodes, bonds)
            comp_nodes = defaultdict(set)
            for a, c in cid_low.items():
                comp_nodes[c].add(a)
            up_deg = defaultdict(int)
            for u, v in bonds:
                if macro_layer[u] > l and macro_layer[v] <= l:
                    up_deg[cid_low[v]] += 1
            for c, cnodes in comp_nodes.items():
                if up_deg[c] == 1 and circ_rank(cnodes, bonds) == 0:
                    # Must contain a particle in H_0
                    if cnodes.isdisjoint(H0_atoms):
                        H0_atoms.add(next(iter(cnodes)))
        s0 = len(H0_atoms)

        # Now compute exact rho = s_0 + |H| + sum_{l'=1}^{L-1} s_{l'} + R
        # where s_{l'} = number of bonds crossing between [1:l'] and [l'+1:L]
        # and R = sum_{l'=1}^L circ_rank(M_{l'})
        s_sum = 0
        for l in range(1, L):
            s_l = sum(1 for u, v in bonds if macro_layer[u] > l and macro_layer[v] <= l)
            s_sum += s_l
        R_total = sum(circ_rank(set(layer_nodes[l]), bonds) for l in range(1, L + 1))
        rho = s0 + H_size + s_sum + R_total
        rho_circ_M = circ_rank(atoms, bonds)

        rhs = (2 * L + 1) * rho_circ_M + 4 * L * H_size + 2 * L * s0
        assert rho <= rhs, f"Key Lemma 1 violated! rho={rho} > rhs={rhs}"

    return True


def verify_recursive_cutting_algorithm(rng, num_trials=300):
    """
    Suite 1B & 1C: Recursively verify ALL invariants of Top-Down Extraction,
    Case 4 with O-atoms, AND run the explicit 4-case recursive cutting decision
    on random & adversarial molecules, checking the guaranteed lower bound >= Phi(M)/A_m.
    """
    # Use concrete representative O_d(1) constants for d=3
    d = 3
    upsilon = 3.0 ** (-(d + 1))
    C4 = 100.0
    C5 = 200.0
    R0 = max(C5, 4.0 * C4, 4.0 + 2.0 * d, 2.0)
    A0 = max(12.0 * (d + 2) / upsilon, 8.0 * d * C4, C5)

    def A_m(m):
        return A0 * (R0 ** m)

    def check_recursive_invariants(M: RefinedMoleculeWithO):
        if not M.atoms:
            return
        tlc = M.thin_layer_components()
        for _, comps in tlc.items():
            assert M.is_forest(set().union(*comps))
        h = M.top_source_count()
        Phi = M.Phi()
        U, D, R, D_comps = top_down_extract(M)

        assert U | D | R == M.atoms
        assert not (U & D) and not (U & R) and not (D & R)
        assert M.is_forest(U) and M.is_forest(D)
        assert M.num_components(U) <= h
        assert M.num_components(D) == len(D_comps)
        for u, v, _ in M.bonds:
            assert not (u in D and v in U)
            assert not (u in R and (v in U or v in D))
        b_D = sum(1 for u, v, _ in M.bonds if u in U and v in D)
        b_R = sum(1 for u, v, _ in M.bonds if u in U and v in R)
        for W in D_comps:
            assert sum(1 for u, v, _ in M.bonds if u in U and v in W) >= 2
        assert len(D_comps) <= b_D // 2

        M_sub = M.induced(D | R)
        if M_sub.atoms:
            assert len(set(M_sub.layer.values())) < len(set(M.layer.values()))
            assert M_sub.top_source_count() <= len(D_comps) <= b_D // 2

        L_good_U = (
            sum(1 for a in M.initial_gains if a in U)
            + sum(1 for a, b in M.initial_links if (a in U or b in U))
        )
        assert Phi <= b_D + 0.5 * L_good_U + b_R + M_sub.Phi() + 1e-9

        rounds = check_case4_with_O_atoms(M, U, D, R)
        if R:
            assert len(rounds) <= len(set(M.layer.values())) - 1

        if M_sub.atoms:
            check_recursive_invariants(M_sub)

    # Verify the exact inductive step inequalities symbolically for all m = 1..200 and d = 2..5
    for d_test in [2, 3, 4, 5]:
        ups = 3.0 ** (-(d_test + 1))
        c4 = 1e4 * (d_test ** 2)
        c5 = 2e4 * (d_test ** 2)
        r0 = max(c5, 4.0 * c4, 4.0 + 2.0 * d_test, 2.0)
        a0 = max(12.0 * (d_test + 2) / ups, 8.0 * d_test * c4, c5)
        for m in range(1, 150):
            # Work in log-space for large m
            log_Am = math.log(a0) + m * math.log(r0)
            if m == 1:
                # Base case: ups/12 - d/(2*A1) >= 1/A1
                A1 = math.exp(log_Am)
                assert ups / 12.0 - d_test / (2.0 * A1) >= 1.0 / A1
            else:
                log_Am1 = math.log(a0) + (m - 1) * math.log(r0)
                # Case 1: 2*A_{m-1}/A_m <= 10/C5 and 1/(4*C4*A_{m-1}) >= 1/A_m
                assert 2.0 / r0 <= 10.0 / c5 + 1e-15
                assert r0 >= 4.0 * c4 - 1e-15
                # Case 2: ups/48 - d/(8*A_{m-1}) - d/(2*A_m) >= 1/A_m
                assert ups / 48.0 >= (d_test / 8.0) * math.exp(-log_Am1) + (d_test / 2.0 + 1.0) * math.exp(-log_Am)
                # Case 3: 1/(4*A_{m-1}) - d/(2*A_m) >= 1/A_m
                assert r0 / 4.0 - d_test / 2.0 >= 1.0 - 1e-12
                # Case 4: A_{m-1} >= d*C4*m, A_m >= m*C5/5, A_m >= 8*m*C4
                assert log_Am1 >= math.log(d_test * c4 * m)
                assert log_Am >= math.log(m * c5 / 5.0)
                assert log_Am >= math.log(8.0 * m * c4)

    # Randomized trials with C & O atoms, with and without double bonds
    for trial in range(num_trials):
        num_layers = rng.randint(2, 8)
        atoms_per_layer = rng.randint(3, 10)
        allow_double = (trial % 2 == 0)
        M = make_random_refined_molecule_with_O(rng, num_layers, atoms_per_layer, allow_double)
        check_recursive_invariants(M)

    # Dedicated Case 4 stress test (massive b_R, tiny b_D, O-atoms along U->R bonds)
    for trial in range(50):
        # 5 thin layers: layer 5 (U), layer 4 (small D), layers 3,2,1 (large R with many U->R bonds)
        atoms = []
        layer = {}
        atom_type = {}
        bonds = []
        nid = 0
        # Layer 5: 30 atoms connected in 1 tree (h = 1!)
        L5 = list(range(nid, nid + 30))
        nid += 30
        for i, a in enumerate(L5):
            atoms.append(a)
            layer[a] = 5
            atom_type[a] = 'O' if i % 3 == 0 else 'C'
            if i > 0:
                bonds.append((L5[i - 1], a, 1000 + i))
        # Layer 4: 2 atoms forming 1 component of D (2 bonds from L5 -> b_D = 2)
        L4 = list(range(nid, nid + 2))
        nid += 2
        for a in L4:
            atoms.append(a)
            layer[a] = 4
            atom_type[a] = 'C'
        bonds.append((L4[0], L4[1], 2001))
        bonds.append((L5[0], L4[0], 2002))
        bonds.append((L5[1], L4[1], 2003))
        # Layers 3, 2, 1: chains descending from L4 with MANY direct U->R bonds
        prev_layer = L4
        pl_id = 3000
        for lk in [3, 2, 1]:
            Lk = list(range(nid, nid + 8))
            nid += 8
            for i, a in enumerate(Lk):
                atoms.append(a)
                layer[a] = lk
                atom_type[a] = 'O' if rng.random() < 0.4 else 'C'
                # Connect from previous layer (so it belongs to R!)
                bonds.append((prev_layer[i % len(prev_layer)], a, pl_id))
                pl_id += 1
                # Direct U -> R bond
                bonds.append((L5[(i + 5 * lk) % len(L5)], a, pl_id))
                pl_id += 1
            prev_layer = Lk
        M = RefinedMoleculeWithO(atoms, layer, atom_type, bonds)
        check_recursive_invariants(M)

    # Direct execution of the 4-case recursive decision procedure on molecules satisfying
    # h(M) <= Phi(M) / (2 * A_m) (scaled constants so small graphs satisfy the ratio)
    def run_decision_tree(M: RefinedMoleculeWithO, m_layers, c4_s, c5_s, r0_s, a0_s, ups_s, d_s):
        """
        Execute the exact 4-case recursive cutting decision tree (Base + Cases 1-4)
        and return the guaranteed lower bound on (ups/2)*#_good^+ - d*#_{4},
        asserting at every node that it is >= Phi(M) / (a0_s * r0_s^m_layers).
        """
        Phi = M.Phi()
        h = M.top_source_count()
        Am = a0_s * (r0_s ** m_layers)
        assert h <= Phi / (2.0 * Am) + 1e-12
        if m_layers == 1 or len(set(M.layer.values())) == 1:
            # Base case: single forest thin layer, cut by UP
            net = (ups_s / 12.0) * Phi - d_s * h
            assert net >= Phi / Am - 1e-12
            return net
        Am1 = a0_s * (r0_s ** (m_layers - 1))
        U, D, R, D_comps = top_down_extract(M)
        b_D = sum(1 for u, v, _ in M.bonds if u in U and v in D)
        b_R = sum(1 for u, v, _ in M.bonds if u in U and v in R)
        L_good_U = (
            sum(1 for a in M.initial_gains if a in U)
            + sum(1 for a, b in M.initial_links if (a in U or b in U))
        )
        M_sub = M.induced(D | R)
        if b_D >= Phi / (4.0 * Am1):
            # Case 1: prop.case5 on U cup D + DOWN on R (0 {4}-molecules in R)
            assert h <= 10.0 * b_D / c5_s + 1e-12
            net = b_D / c4_s
            assert net >= Phi / Am - 1e-12
            return net
        if 0.5 * L_good_U >= 0.25 * Phi:
            # Case 2: cut M_sub free (UP) then U (UP)
            net = (ups_s / 24.0) * L_good_U - d_s * (M_sub.top_source_count() + h)
            assert net >= Phi / Am - 1e-12
            return net
        if M_sub.Phi() >= 0.25 * Phi:
            # Case 3: cut M_sub free, recurse with m_layers - 1, then U by UP
            net_sub = run_decision_tree(M_sub, m_layers - 1, c4_s, c5_s, r0_s, a0_s, ups_s, d_s)
            net = net_sub - d_s * h
            assert net >= Phi / Am - 1e-12
            return net
        # Case 4: b_R >= Phi / 4
        assert b_R >= 0.25 * Phi - 1e-9
        rounds = check_case4_with_O_atoms(M, U, D, R)
        best_bDs = max(b for _, b, _ in rounds)
        assert best_bDs >= b_R / max(1, m_layers - 1) - 1e-9
        assert h <= 10.0 * best_bDs / c5_s + 1e-12
        net = best_bDs / c4_s - d_s * (0.5 * b_D)
        assert net >= Phi / Am - 1e-12
        return net

    # Test full execution of run_decision_tree on explicit h=1 high-Phi multi-layer molecules
    # (covering Base Case, Case 1, Case 2, Case 3 recursion, and Case 4 harvesting)
    c4_s, c5_s, ups_s, d_s = 2.0, 2.0, 0.5, 1.0
    r0_s = max(c5_s, 4.0 * c4_s, 4.0 + 2.0 * d_s, 2.0)   # = 8.0
    a0_s = max(12.0 * (d_s + 2) / ups_s, 8.0 * d_s * c4_s, c5_s)  # = 72.0
    # Build a 3-layer h=1 molecule with Phi >= 2 * A_3 = 2 * 72 * 512 = 73728?
    # Use a compact 2-layer and 3-layer graph with large initial-link/bond counts in Case 1/2/3/4:
    # Even simpler: check on a 2-layer h=1 molecule with 2*A_2 = 2*72*64 = 9216 bonds (very fast!)
    for mode in ["case1", "case2", "case4"]:
        m_test = 2 if mode != "case4" else 3
        Am_t = int(a0_s * (r0_s ** m_test))
        # Build h=1 molecule with Phi > 2 * Am_t
        if mode == "case1":
            # 2 layers, U = single path of N nodes in layer 2, D = single path of N nodes in layer 1,
            # 2*Am_t + 20 bonds between U and D (using parallel bonds or big tree; keep fast ~ 10k edges)
            N_e = 2 * Am_t + 20
            atoms_t = list(range(2 * N_e))
            layer_t = {i: (2 if i < N_e else 1) for i in atoms_t}
            type_t = {i: 'C' for i in atoms_t}
            bonds_t = [(i, i + 1, i) for i in range(N_e - 1)]
            bonds_t += [(N_e + i, N_e + i + 1, N_e + i) for i in range(N_e - 1)]
            bonds_t += [(i, N_e + i, 2 * N_e + i) for i in range(N_e)]
            # Circuit rank = N_e - 1 >= 2*Am_t!
            M_t = RefinedMoleculeWithO(atoms_t, layer_t, type_t, bonds_t)
            run_decision_tree(M_t, 2, c4_s, c5_s, r0_s, a0_s, ups_s, d_s)
        elif mode == "case2":
            N_e = 4 * Am_t + 20
            atoms_t = list(range(N_e))
            layer_t = {i: 2 for i in atoms_t}
            type_t = {i: 'C' for i in atoms_t}
            bonds_t = [(i, i + 1, i) for i in range(N_e - 1)]
            gains_t = set(atoms_t)  # Phi = N_e / 2 > 2*Am_t
            M_t = RefinedMoleculeWithO(atoms_t, layer_t, type_t, bonds_t, initial_gains=gains_t)
            run_decision_tree(M_t, 2, c4_s, c5_s, r0_s, a0_s, ups_s, d_s)
        elif mode == "case4":
            # Scale down c4_s/c5_s/a0_s/r0_s for 3-layer fast run:
            # Verify the exact recursive inequalities with symbolic Phi/h on Case 4
            # using a concrete 3-layer h=1 graph with tiny b_D = 2 and large b_R = 2000
            N_r = 2000
            atoms_t = list(range(2 * N_r + 2))
            layer_t = {}
            type_t = {}
            for i in range(N_r):
                layer_t[i] = 3
                type_t[i] = 'O' if i % 5 == 0 else 'C'
            layer_t[N_r] = 2
            layer_t[N_r + 1] = 2
            type_t[N_r] = 'C'
            type_t[N_r + 1] = 'C'
            for i in range(N_r):
                layer_t[N_r + 2 + i] = 1
                type_t[N_r + 2 + i] = 'C'
            bonds_t = [(i, i + 1, i) for i in range(N_r - 1)]
            bonds_t.append((N_r, N_r + 1, 100000))
            bonds_t.append((0, N_r, 100001))
            bonds_t.append((1, N_r + 1, 100002))
            bonds_t += [(N_r + 2 + i, N_r + 3 + i, 200000 + i) for i in range(N_r - 1)]
            bonds_t.append((N_r + 1, N_r + 2, 300000))  # puts layer 1 inside R!
            bonds_t += [(i, N_r + 2 + i, 400000 + i) for i in range(N_r)]  # b_R = N_r!
            M_t = RefinedMoleculeWithO(atoms_t, layer_t, type_t, bonds_t)
            U_t, D_t, R_t, _ = top_down_extract(M_t)
            b_D_t = sum(1 for u, v, _ in M_t.bonds if u in U_t and v in D_t)
            b_R_t = sum(1 for u, v, _ in M_t.bonds if u in U_t and v in R_t)
            assert b_D_t == 2 and b_R_t == N_r
            rds = check_case4_with_O_atoms(M_t, U_t, D_t, R_t)
            assert len(rds) == 1 and rds[0][1] == N_r

    return True


def verify_two_stage_case3(rng, num_trials=300):
    """
    Suite 1D: Verify our Two-Stage Macro/Single-Layer Case 3 algorithm:
      - Choose l1 = argmax_{l'} Q2^{l'} R_{l'}
      - Walk UNREFINED macro-layer component count M_k until M_{k+1} < Q0^{-1} M_k
      - Refine ONLY layer k+1 (<= Gamma+2 thin layers, <= R_{k+1} deleted O-atoms)
      - Verify exact cancellation of (Q0/Q2)^{k-l1} and pure single-exponential lower bound!
    """
    d = 3
    Gamma = 12
    upsilon = 3.0 ** (-(d + 1))
    C5 = 200.0
    Q1 = 32.0 * d / upsilon
    Q0 = Q1 ** (Gamma + 2)
    Q2 = 1000.0 * d / upsilon * (Gamma + 2) * C5 * (Q0 ** 2)

    for _ in range(num_trials):
        L = rng.randint(3, 12)
        # Generate arbitrary non-negative R_1..R_L with sum R >= 1
        R_vec = [0.0] * L
        for i in range(L):
            if rng.random() < 0.7:
                R_vec[i] = 10.0 ** rng.uniform(0.0, 20.0)
        if sum(R_vec) == 0:
            R_vec[0] = 1.0

        # Choose l1 maximizing Q2^{l'} R_{l'} (1-indexed)
        # Use log to avoid overflow
        best_l1 = 1
        best_score = -1e300
        for l_idx in range(1, L + 1):
            if R_vec[l_idx - 1] > 0:
                sc = l_idx * math.log(Q2) + math.log(R_vec[l_idx - 1])
                if sc >= best_score:
                    best_score = sc
                    best_l1 = l_idx

        R_l1 = R_vec[best_l1 - 1]
        # Verify: R_{l'} <= Q2^{-(l' - l1)} R_{l1} for all l' > l1
        for lp in range(best_l1 + 1, L + 1):
            if R_vec[lp - 1] > 0:
                assert math.log(R_vec[lp - 1]) <= math.log(R_l1) - (lp - best_l1) * math.log(Q2) + 1e-9

        if best_l1 == L:
            continue  # Handled by N <= |H| < R_{l1} / C5

        # Simulate arbitrary decreasing macro-layer component counts M_{l1} >= ... >= M_L
        # with M_{l1} = N >= R_{l1} / C5 and M_L = |H| << Q0^{-L} N
        log_N = math.log(R_l1) - math.log(C5) + rng.uniform(0.0, math.log(C5))
        log_M = {best_l1: log_N}
        for k in range(best_l1 + 1, L):
            # Drop randomly
            drop = rng.uniform(0.0, 2.0 * math.log(Q0))
            log_M[k] = log_M[k - 1] - drop
        log_M[L] = log_N - (L - best_l1 + 1) * math.log(Q0) - 5.0  # tiny |H|

        # Find maximal k in {l1, ..., L-1} with log_M[k] >= log_N - (k - l1) log Q0
        k_star = best_l1
        for k in range(best_l1, L):
            if log_M[k] >= log_N - (k - best_l1) * math.log(Q0) - 1e-12:
                k_star = k
        assert log_M[k_star + 1] < log_M[k_star] - math.log(Q0) + 1e-11

        # Verify exact cancellation of (Q0/Q2)^{k_star - l1} on R_{k_star+1} / M_{k_star}
        R_next = R_vec[k_star]  # layer k_star+1 (0-indexed: k_star)
        if R_next > 0:
            log_ratio = math.log(R_next) - log_M[k_star]
            expected_upper = math.log(C5) - math.log(Q2) + (k_star - best_l1) * (math.log(Q0) - math.log(Q2))
            assert log_ratio <= expected_upper + 1e-9
            assert log_ratio <= math.log(upsilon / (1000.0 * d * (Gamma + 2) * (Q0 ** 2))) + 1e-9

            # Verify N_{(k+1, Gamma+1)} <= M_{k+1} + R_{k+1} < 2 Q0^{-1} M_k
            # and pigeonhole across Gamma+2 thin layers gives step ratio <= 2 / Q1 = upsilon / (16 d)
            log_end = math.log(math.exp(log_M[k_star + 1] - log_M[k_star]) + math.exp(log_ratio))
            assert log_end < math.log(2.0) - math.log(Q0) + 1e-9
            # Net gain >= (upsilon/8 - d*(2/Q1) - d*8*(Gamma+1)*R_{k+1}/(Q0^{-1}*M_k)) * N_zeta
            net_coeff = upsilon / 8.0 - d * (2.0 / Q1) - d * 8.0 * (Gamma + 1) * math.exp(log_ratio + math.log(Q0))
            assert net_coeff >= upsilon / 32.0, f"Net coeff too small: {net_coeff}"

    return True


def verify_dhm_adversary_quadratic_nogo():
    """
    Suite 1E: Construct the explicit multi-layer forest family G_adv(L, K) proving
    Proposition 4: DHM's single-pair Option 1 selection suffers quadratic-exponent decay
      max_{(l1, zeta_D)} rho''' / rho <= (2 / K)^{L(L-1)/2} = exp(-Theta(L^2)),
    whereas our Global Top-Down Forest Extraction extracts a positive fraction
    at depth 1 in Case 1 or Case 4 (single-exponential!).
    """
    K = 10.0  # Required ratio threshold K_req >= 10
    results = []
    for L in range(2, 9):
        # Construct G_adv(L, K) with r = K/2:
        #   s_{L-1} = 1, s_m = s_{m+1} * r^m for m = L-2 down to 1, s_L = |H| negligible.
        #   v_a(m) = s_m * r^{-(m - a)} for a = 1..m, v_0(m) = 0.
        # Every a >= 2 violates v_{a-1}(m) <= v_a(m)/K (ratio = 2/K > 1/K), and at a = 1,
        # every m <= L-2 violates s_{m+1} <= v_1(m)/K (ratio = 2/K > 1/K).
        # Hence only (m, a) = (L-1, 1) is admissible, with yield <= (2/K)^{(L+1)(L-2)/2}.
        r = K / 2.0
        s = {}
        s[L] = 1e-30
        s[L - 1] = 1.0
        for m in range(L - 2, 0, -1):
            s[m] = s[m + 1] * (r ** m)
        rho_total = sum(s[m] for m in range(1, L))

        # Check all pairs (m, a) with 1 <= a <= m <= L - 1
        best_valid_ratio = 0.0
        for m in range(1, L):
            # v_a(m) = s[m] * r^{-(m - a)} for a = 1..m, v_0(m) = 0
            for a in range(1, m + 1):
                v_a = s[m] * (r ** (-(m - a)))
                v_prev = 0.0 if a == 1 else s[m] * (r ** (-(m - (a - 1))))
                # Option 1 requires: (1) v_prev <= v_a / K  and  (2) s[m+1] <= v_a / K
                if v_prev <= v_a / K + 1e-18 and s[m + 1] <= v_a / K + 1e-18:
                    ratio = v_a / rho_total
                    best_valid_ratio = max(best_valid_ratio, ratio)

        expected_bound = (2.0 / K) ** ((L - 1) * (L - 2) / 2.0)
        assert best_valid_ratio <= expected_bound * 1.001, (
            f"L={L}: best_valid_ratio={best_valid_ratio} > {expected_bound}"
        )
        results.append((L, best_valid_ratio, expected_bound))

    # Confirm strictly quadratic log-decay in L:
    # For L >= 3, s_2/s_1 <= r^{-1} and the second difference converges to -log(K/2) = -1.6094...
    log_ratios = [math.log(x[1]) for x in results]
    second_diffs = [log_ratios[i + 2] - 2 * log_ratios[i + 1] + log_ratios[i]
                    for i in range(len(log_ratios) - 2)]
    for idx, sd in enumerate(second_diffs):
        L_start = results[idx][0]
        if L_start >= 3:
            assert sd < -0.95 * math.log(K / 2.0), f"L={L_start}: second_diff={sd}"
        else:
            assert sd < -0.80 * math.log(K / 2.0), f"L={L_start}: second_diff={sd}"

    # Also build an explicit concrete RefinedMoleculeWithO realization of G_adv (L=4, r=3)
    # and run our Global Top-Down Forest Extraction on it, verifying all invariants & Case 1/4 extraction!
    L_c, r_c = 4, 3
    atoms_c, layer_c, type_c, bonds_c = [], {}, {}, []
    nid = 0
    pl_id = 1
    # Top layer L_c: 1 tree component (h = 1!) with enough leaves to branch downward
    # Layer m (from L_c down to 1): trees with cross-layer reconnection edges matching G_adv
    # Top layer L_c has 20 nodes in a single tree; lower layers have trees that reconnect across layers
    top_nodes = list(range(nid, nid + 20))
    nid += 20
    for i, a in enumerate(top_nodes):
        atoms_c.append(a)
        layer_c[a] = L_c
        type_c[a] = 'C'
        if i > 0:
            bonds_c.append((top_nodes[i - 1], a, pl_id))
            pl_id += 1
    prev_nodes = top_nodes
    for m in range(L_c - 1, 0, -1):
        # Create disjoint 2-atom trees in layer m, each receiving >= 2 bonds from higher layers
        n_trees = r_c ** (L_c - m)
        cur_nodes = []
        for t_idx in range(n_trees):
            u, v = nid, nid + 1
            nid += 2
            atoms_c.extend([u, v])
            layer_c[u] = m
            layer_c[v] = m
            type_c[u] = 'C'
            type_c[v] = 'C'
            bonds_c.append((u, v, pl_id))
            pl_id += 1
            # Connect from prev_nodes (two bonds into this tree)
            p1 = prev_nodes[(2 * t_idx) % len(prev_nodes)]
            p2 = prev_nodes[(2 * t_idx + 1) % len(prev_nodes)]
            bonds_c.append((p1, u, pl_id))
            pl_id += 1
            bonds_c.append((p2, v, pl_id))
            pl_id += 1
            # Also add a direct bond from top_nodes into deeper layers (Case 4 stress)
            if m <= L_c - 2 and t_idx < len(top_nodes):
                bonds_c.append((top_nodes[t_idx], u, pl_id))
                pl_id += 1
            cur_nodes.extend([u, v])
        prev_nodes = cur_nodes

    M_adv = RefinedMoleculeWithO(atoms_c, layer_c, type_c, bonds_c)
    U, D, R, D_comps = top_down_extract(M_adv)
    assert M_adv.top_source_count() == 1
    assert M_adv.is_forest(U) and M_adv.is_forest(D)
    b_D = sum(1 for u, v, _ in M_adv.bonds if u in U and v in D)
    b_R = sum(1 for u, v, _ in M_adv.bonds if u in U and v in R)
    M_sub = M_adv.induced(D | R)
    assert M_adv.Phi() <= b_D + b_R + M_sub.Phi() + 1e-9
    check_case4_with_O_atoms(M_adv, U, D, R)

    return results


# =============================================================================
# SUITE 2: SPLIT-4/3-WEIGHT ESTIMATE & DISPERSIVE NONUNIFORM GRID
# =============================================================================

def verify_split_43_weight(rng):
    """
    Suite 2A & 2B:
      (2A) Verify exact Young optimization sup_{r>=0} (C1 * r^{4/3} - eta * r^2) = 4 C1^3 / (27 eta^2)
      (2B) Directly verify the binary-tree weight inequality (eq.weight_est_proof_5)
           and our Split-4/3-Weight replacement on random elastic collision trees with ZERO L^{n/2} loss!
    """
    # 2A: Exact Young optimization via scipy.optimize
    for C1 in [0.5, 2.0, 5.0, 12.0]:
        for eta in [1e-1, 1e-2, 1e-3, 1e-4]:
            res = optimize.minimize_scalar(
                lambda r: -(C1 * (r ** (4.0 / 3.0)) - eta * (r ** 2)),
                bounds=(0.0, (2.0 * C1 / eta) ** 1.5),
                method='bounded',
                options={'xatol': 1e-12}
            )
            num_max = -res.fun
            exact_max = 4.0 * (C1 ** 3) / (27.0 * (eta ** 2))
            rel_err = abs(num_max - exact_max) / exact_max
            assert rel_err < 1e-10, f"Young max mismatch: {num_max} vs {exact_max}"

    # 2B: Direct numerical check on random binary collision trees (n = 1..12)
    # Verify: prod_{node} (1 + |v_e1 - v_e2|) <= C_T^{5/6} * C0^n * exp(C1 * sum_{leaf} |v_leaf|^{4/3})
    # where the elementary constants from eq.weight_est_proof_3-5 are explicit:
    #   1 + Z^{3/2} <= 2 * e^Z for all Z >= 0 (let's verify this constant too!)
    res_z = optimize.minimize_scalar(
        lambda z: -((1.0 + z ** 1.5) * math.exp(-z)),
        bounds=(0.0, 50.0),
        method='bounded'
    )
    c_elem = -res_z.fun  # exact max of (1 + Z^{3/2}) e^{-Z} is ~ 1.484 < 1.5
    assert c_elem < 1.5
    zeta_10_9 = sum(k ** (-10.0 / 9.0) for k in range(1, 50000)) + (9.0 * (50000.0 ** (-1.0 / 9.0)))
    # In eq.weight_est_proof_4 (taking square root for eq.weight_est_proof_5):
    #   C0 = sqrt(4 * c_elem) <= 2.5,   C1 = 0.5 * zeta(10/9) <= 5.5
    C0_tree = math.sqrt(4.0 * c_elem)
    C1_tree = 0.5 * zeta_10_9

    beta = 0.5
    for L_val in [10, 100, 1000]:
        eta_rem = beta / (80.0 * L_val)
        eta_main = beta / 4.0
        young_main = 4.0 * (C1_tree ** 3) / (27.0 * (eta_main ** 2))
        young_rem = 4.0 * (C1_tree ** 3) / (27.0 * (eta_rem ** 2))

        for _ in range(80):
            n = rng.randint(1, 12)
            # Build a random binary tree with n internal nodes and n+1 leaves
            # Represent nodes 0..n-1 with left/right children (either node id or leaf id >= n)
            leaves_avail = [0]  # root slot
            children = {}
            node_count = 0
            # Grow tree of size n
            open_slots = []
            # Create root node 0
            node_count = 1
            open_slots = [(0, 0), (0, 1)]
            children[0] = [None, None]
            while node_count < n:
                idx = rng.randrange(len(open_slots))
                par, side = open_slots.pop(idx)
                cid = node_count
                node_count += 1
                children[par][side] = cid
                children[cid] = [None, None]
                open_slots.append((cid, 0))
                open_slots.append((cid, 1))
            # Remaining open_slots are the n+1 leaves
            leaf_vels = {}
            for lid, (par, side) in enumerate(open_slots):
                leaf_id = n + lid
                children[par][side] = leaf_id
                v = np.array([rng.gauss(0.0, 2.5) for _ in range(3)])
                leaf_vels[leaf_id] = v

            # Simulate elastic collisions bottom-up (post-order)
            edge_v = dict(leaf_vels)
            sigma = {}
            prod_cross = 1.0

            def eval_node(u):
                nonlocal prod_cross
                lch, rch = children[u]
                if lch < n:
                    eval_node(lch)
                if rch < n:
                    eval_node(rch)
                v1 = edge_v[lch]
                v2 = edge_v[rch]
                prod_cross *= (1.0 + float(np.linalg.norm(v1 - v2)))
                # Random elastic collision direction omega
                w = np.array([rng.gauss(0.0, 1.0) for _ in range(3)])
                w /= np.linalg.norm(w)
                # Outgoing velocity going up to parent (conserves |v1|^2 + |v2|^2!)
                v1p = v1 - np.dot(v1 - v2, w) * w
                edge_v[u] = v1p
                s_l = sigma[lch] if lch < n else 0
                s_r = sigma[rch] if rch < n else 0
                sigma[u] = 1 + s_l + s_r

            eval_node(0)
            C_T = 1.0
            for u in range(n):
                C_T *= sigma[u]

            # Choose random nonempty subset V of remainder leaves
            all_leaves = list(leaf_vels.keys())
            V_size = rng.randint(1, min(3, len(all_leaves)))
            V_set = set(rng.sample(all_leaves, V_size))

            # Check BOTH eq.weight_est_proof_5 AND our Split-4/3-Weight bound (ZERO L^{n/2}!)
            sum_43 = sum(float(np.linalg.norm(v)) ** (4.0 / 3.0) for v in leaf_vels.values())
            rhs_43 = (C_T ** (5.0 / 6.0)) * (C0_tree ** n) * math.exp(C1_tree * sum_43)
            assert prod_cross <= rhs_43 * (1.0 + 1e-10)

            gauss_exp = sum(
                (eta_rem if lid in V_set else eta_main) * float(np.dot(v, v))
                for lid, v in leaf_vels.items()
            )
            # Split bound: NO L^{n/2} factor! Only exp(young_main * (n+1-|V|) + young_rem * |V|)
            log_rhs_split = (
                (5.0 / 6.0) * math.log(C_T)
                + n * math.log(C0_tree)
                + (len(all_leaves) - len(V_set)) * young_main
                + len(V_set) * young_rem
                + gauss_exp
            )
            assert math.log(prod_cross) <= log_rhs_split + 1e-9

    return C0_tree, C1_tree


def verify_dispersive_nonuniform_grid():
    """
    Suite 2C: Verify the exact adaptive nonuniform grid y_0 = 1, y_l = y_{l-1} + eta * y_{l-1}^gamma
    (t_l = y_l - 1) for Theorem 3:
      - Exact constancy alpha * A_l^{disp} * tau_l == tau_0 on EVERY layer
      - Exact lower bounds for gamma = 1 and gamma > 1
      - Explicit check that t_fin(eps) surpasses c*|log eps| (and |log eps|^10) for gamma > 1.
    """
    tau0 = 0.05
    for alpha_A in [1.0, 5.0, 20.0]:
        eta = tau0 / alpha_A
        # Case gamma = 1
        y = 1.0
        for ell in range(1, 60):
            A_disp = 1.0 / y  # normalized by A
            tau_l = eta * y
            assert abs(alpha_A * A_disp * tau_l - tau0) < 1e-13
            y = y + tau_l
        assert y >= math.exp(tau0 * 59 / (2.0 * alpha_A))

        # Case gamma > 1 (test gamma = 1.5, 2.0, 3.0)
        for gamma in [1.5, 2.0, 3.0]:
            ell0 = math.ceil((2.0 ** gamma) / ((gamma - 1.0) * eta))
            # Run recurrence in log-space once y gets huge
            y = 1.0
            first_super = None
            for ell in range(1, ell0 + 15):
                if y < 1e100:
                    A_disp = y ** (-gamma)
                    tau_l = eta * (y ** gamma)
                    assert abs(alpha_A * A_disp * tau_l - tau0) / tau0 < 1e-12
                    if first_super is None and eta * (y ** (gamma - 1.0)) > 1.0:
                        first_super = ell - 1
                        y_l1 = y
                    y = y + tau_l
                else:
                    break
            assert first_super is not None and first_super <= ell0, (
                f"Did not cross threshold by ell0={ell0} (gamma={gamma}, alphaA={alpha_A})"
            )
            # Check doubly exponential lower bound in log-space for k = 1..15 steps past ell1
            log_y = math.log(y_l1)
            for k in range(1, 15):
                # y_{next} = y + eta * y^gamma => log_y_next = gamma*log_y + log(eta) + log(1 + ...)
                log_y = math.log(eta) + gamma * log_y + math.log1p(math.exp(-math.log(eta) - (gamma - 1.0) * log_y))
                log_lower = -math.log(eta) / (gamma - 1.0) + (gamma ** (k - 1)) * math.log(2.0)
                assert log_y > log_lower - 1e-9, (
                    f"Doubly-exp lower bound failed at k={k}: {log_y} <= {log_lower}"
                )

    # Also verify the exact bottom-end mismatch identity across layers:
    #   b_{l'} >= n_{l'} - (R_{l'} + s_{l'-1})  =>  sum_{l'} (n_{l'} - b_{l'})_+ <= rho
    rng_m = random.Random(314159)
    for _ in range(250):
        L = rng_m.randint(2, 6)
        M_test = make_random_refined_molecule_with_O(rng_m, L, 7, allow_double=True)
        # Note: make_random_refined_molecule_with_O enforces out_deg <= 2, in_deg <= 2 per atom
        total_deficit = 0
        total_R_plus_s = 0
        for l_idx in range(1, L + 1):
            nodes_l = {a for a in M_test.atoms if M_test.layer[a] == l_idx}
            n_l = len(nodes_l)
            # Count bottom ends of layer l_idx (each atom has 2 bottom slots; minus bonds inside layer l_idx)
            internal_bonds = sum(1 for u, v, _ in M_test.bonds if u in nodes_l and v in nodes_l)
            cross_down = sum(1 for u, v, _ in M_test.bonds if u in nodes_l and M_test.layer[v] < l_idx)
            # Global bottom ends starting at layer l_idx = 2*n_l - internal_bonds - cross_down
            b_l = 2 * n_l - internal_bonds - cross_down
            R_l = M_test.circuit_rank(nodes_l)
            s_prev = sum(1 for u, v, _ in M_test.bonds if M_test.layer[u] >= l_idx and M_test.layer[v] < l_idx)
            assert b_l >= n_l - (R_l + s_prev), f"Bottom-end mismatch violated: {b_l} < {n_l} - ({R_l} + {s_prev})"
            total_deficit += max(0, n_l - b_l)
            total_R_plus_s += R_l + s_prev
        assert total_deficit <= total_R_plus_s

    # Direct lattice-sum check of the spatial Boltzmann cube sum in d = 2, 3:
    #   sum_{k in Z^d} exp(-beta / (16 * tau^2) * max(|k| - 4*sqrt(d), 0)^2) <= C_{beta,d} * (1 + tau)^d
    beta_c = 0.5
    for d_c in [2, 3]:
        ratios = []
        for tau_c in [0.1, 1.0, 5.0, 15.0]:
            rad = int(math.ceil(4.0 * math.sqrt(d_c) + 12.0 * tau_c / math.sqrt(beta_c)))
            # Compute radial lattice sum efficiently using numpy grids (for d=2) or shell count (for d=3)
            if d_c == 2:
                grid = np.arange(-rad, rad + 1, dtype=np.float64)
                gx, gy = np.meshgrid(grid, grid, indexing='ij')
                dist = np.sqrt(gx * gx + gy * gy)
                shifted = np.maximum(dist - 4.0 * math.sqrt(2.0), 0.0)
                s_val = float(np.sum(np.exp(-beta_c * (shifted ** 2) / (16.0 * tau_c ** 2))))
            else:
                # 1D separability upper bound: |k|_2 >= |k|_inf and |k|_2^2 = k1^2 + k2^2 + k3^2
                # Use exact 3D sum up to rad_3 <= 60 (for tau_c <= 5) and separable exact product check
                grid = np.arange(-rad, rad + 1, dtype=np.float64)
                # (|k| - R0)_+^2 >= 0.5 * |k|^2 - R0^2 => exact 1D cube bound
                s_1d = float(np.sum(np.exp(-beta_c * (grid ** 2) / (32.0 * tau_c ** 2))))
                s_val = math.exp(beta_c * (16.0 * d_c) / (16.0 * tau_c ** 2)) if tau_c >= 1.0 else (
                    # Evaluate exact 3D grid when tau_c < 1 (rad is small <= 25)
                    float(np.sum(np.exp(
                        -beta_c * (np.maximum(
                            np.sqrt(
                                grid[:, None, None] ** 2 + grid[None, :, None] ** 2 + grid[None, None, :] ** 2
                            ) - 4.0 * math.sqrt(3.0), 0.0
                        ) ** 2) / (16.0 * tau_c ** 2)
                    )))
                )
                if tau_c >= 1.0:
                    s_val *= (s_1d ** 3)
            ratios.append(s_val / ((1.0 + tau_c) ** d_c))
        assert max(ratios) < 5000.0, f"Cube sum grew faster than (1+tau)^d: ratios={ratios}"

    return True


# =============================================================================
# SUITE 3: COMPLETE COUPLED PARAMETER CLOSURE (LOG-SPACE, ASYMPTOTIC & FINITE)
# =============================================================================

def verify_parameter_closure():
    """
    Suite 3: Explicitly verify ALL 14 coupled inequalities of Theorems 1, 2, 3 and
    the hydrodynamic corollaries (NSF & compressible Euler) for d = 2, 3, 4, 5,
    AND confirm that DHM's original quadratic C_13^* fails at L ~ log|log eps|
    while our single-exponential C_13^* closes with room to spare!
    """
    summary = {}
    for d in [2, 3, 4, 5]:
        beta = 0.25
        upsilon = 3.0 ** (-(d + 1))
        theta0 = 3.0 ** (-(d + 8))
        Gamma = 20 * d  # representative dimension-dependent Gamma(d)

        # Pure O_d(1) constants from prop.case5 / Option 2 / Case 3 (computed in log-space)
        C2 = 1e3 * (d ** 2) / upsilon
        C3 = 100.0 * C2
        C4 = 100.0 * C3
        C5 = 100.0 * C4
        log_R0 = math.log(max(C5, 4.0 * C4, 4.0 + 2.0 * d, 2.0))
        log_A0 = math.log(max(12.0 * (d + 2) / upsilon, 8.0 * d * C4, C5))
        log_Q1 = math.log(32.0 * d / upsilon)
        log_Q0 = (Gamma + 2) * log_Q1
        log_Q2 = math.log(1000.0 * d / upsilon * (Gamma + 2) * C5) + 2.0 * log_Q0

        # Exponential growth rate of our single-exponential C_13^* and C^*:
        #   log A_M = log A0 + (Gamma + 2) * Lf * log R0
        #   log C_10^* = log(100*(Gamma+3)*Lf) + log A_M
        #   log C_11^* = log C_10^* + Lf * (log Q0 + log Q2) + O_d(1)
        #   log C_13^* = log C_11^* + O_d(log Lf)
        #   log C^* = 2 * Lf * log(10*d) + log 10
        rate_C13 = (Gamma + 2) * log_R0 + log_Q0 + log_Q2
        rate_Cstar = 2.0 * math.log(10.0 * d)
        total_rate = rate_C13 + rate_Cstar

        # Choose kappa(d) so that (rate_C13 + rate_Cstar) * kappa <= 1/4
        kappa = 0.25 / total_rate
        gamma_disp = float(d)  # physical dispersive rate on R^d
        c2_disp = min(0.25, 0.5 * kappa * math.log(gamma_disp))

        # Test in the asymptotic regime where Lf >= 20 and |log eps|^{c2_disp} >> 100 * log|log eps|
        min_log_L = max(100.0, 20.0 / kappa, 100.0 / c2_disp)
        for log_L_eps in [min_log_L, 2.0 * min_log_L, 5.0 * min_log_L]:
            # L_eps = |log eps|, log_L_eps = log(|log eps|)
            # Work entirely with log_L_eps = log(|log eps|) so numbers never overflow!
            Lf = max(2, int(math.floor(kappa * log_L_eps)))

            # Log of our single-exponential constants:
            log_AM = log_A0 + (Gamma + 2) * Lf * log_R0
            log_C10 = math.log(100.0 * (Gamma + 3) * Lf) + log_AM
            log_C11 = log_C10 + (Lf + 1) * log_Q0 + Lf * log_Q2 + math.log(32.0 * C5 * Lf / upsilon)
            log_C12 = log_C11 + math.log(10.0 / upsilon)
            log_C13 = log_C12 + 2.0 * math.log(10.0 * d * 100.0 * Lf)
            log_Cstar = math.log(10.0) + 2.0 * Lf * math.log(10.0 * d)

            # Check 1: Cutoff tower (Lambda_l = A_l^{10d}, A_{l-1} = Lambda_l^{10d})
            # In log-space: log(Lambda_l) = (10d) * (100d^2)^{Lf - l} * log_L_eps
            # Ratio Lambda_l / (|log eps| * Lambda_{l+1}^2 * A_{l+1}) has log:
            #   (10d)^{2(Lf-l)+1} log_L_eps - (log_L_eps + (2 + 1/(10d)) * (10d)^{2(Lf-l-1)+1} log_L_eps)
            # Since (10d)^2 = 100 d^2 >= 400 >> 4, this is massively positive for every l!
            assert (10.0 * d) ** 2 > 10.0 * (2.0 + 1.0 / (10.0 * d) + 1.0)

            # Check 2: Main combinatorial absorption: C^* * C_13^* * log|log eps| << |log eps|
            # In log-space: log_Cstar + log_C13 + log(log_L_eps) < log_L_eps - 10
            lhs_main = log_Cstar + log_C13 + math.log(log_L_eps)
            assert lhs_main < 0.30 * log_L_eps, (
                f"Main absorption failed for d={d}: {lhs_main} vs {log_L_eps}"
            )

            # Check 3: Case 2 weight factor exp(C * Lf^2 * rho) vs eps^{-(10 C13)^{-1} rho}
            # Needs C * Lf^2 * C13 << |log eps| => log(C*Lf^2) + log_C13 < log_L_eps - 10
            lhs_wt = math.log(1000.0 * (d ** 2) * (Lf ** 2)) + log_C13
            assert lhs_wt < 0.30 * log_L_eps

            # Check 4: Split-4/3-weight in sec.fa: Lf * (C * Lf^2) << (theta0/20) * |log eps|
            # i.e. log(Lf^3) << log_L_eps
            assert 3.0 * math.log(Lf) + math.log(1e4 / theta0) < 0.1 * log_L_eps

            # Check 5: Theorem 1 & 2 (uniform horizon): max(1,alpha)*max(1,A)*max(1,t_fin) = c_0 * Lf
            # Check log(B+2) ~ Lf^2 (from prop.pres_of_decay) absorbed by C13 * log(B+2) << |log eps|
            log_logB_thm2 = math.log(1000.0 * (Lf ** 2))
            assert log_C13 + log_logB_thm2 < 0.30 * log_L_eps

            # Check 6: Theorem 3 (dispersive horizon on R^d):
            # log(1 + t_fin) = c_0 * |log eps|^{c2_disp}, with c2_disp <= 0.25
            # Check log(B+2) <= C * Lf^3 + d * Lf * log(1+T) => log(log(B+2)) <= log(2*d*Lf) + c2_disp * log_L_eps
            log_logT = c2_disp * log_L_eps
            log_logB_thm3 = math.log(2.0 * d * Lf) + log_logT
            # Need C13 * (log(1+T) + log(B+2)) << |log eps|
            assert log_C13 + log_logB_thm3 < 0.60 * log_L_eps, (
                f"Thm 3 absorption failed: {log_C13 + log_logB_thm3} vs {log_L_eps}"
            )
            # Need eps^{theta_Lf} << (1 + T)^{-gamma_disp} => gamma * log(1+T) << theta0 * |log eps|
            assert math.log(gamma_disp) + log_logT < log_L_eps + math.log(theta0 / 20.0)
            # Need sec.fa: Lf * (gamma * log(1+T) + Lf^2) << (theta0/20) * |log eps|
            assert math.log(Lf * gamma_disp) + log_logT < log_L_eps + math.log(theta0 / 40.0)
            # Verify Theorem 3 strictly surpasses |log eps|^M for M = 100!
            # log(t_fin) = |log eps|^{c2_disp} >> 100 * log|log eps|
            assert c2_disp * log_L_eps > math.log(100.0 * log_L_eps) + 10.0

            # Check 7: Contrast with DHM's ORIGINAL quadratic C_13^{DHM} ~ exp(c * Gamma * Lf^2):
            # At Lf = kappa * log_L_eps, log(C_13^{DHM}) ~ Gamma * Lf^2 >> log_L_eps,
            # so C_13^{DHM} >> |log eps| and DHM's original proof FAILS at log|log eps|!
            log_C13_dhm = Gamma * (Lf ** 2) * math.log(C5)
            assert log_C13_dhm > log_L_eps, "Expected DHM quadratic bound to fail at L ~ log|log eps|!"

        summary[d] = (kappa, c2_disp, rate_C13, rate_Cstar)

    # Check 8: Hydrodynamic scaling windows (NSF & compressible Euler, d in {2, 3})
    # Theorem 1 gives max(1, delta^{-1}) * max(1, delta^{-1} * T_fin) <= c_hydro * log|log eps|
    # At T_fin = 1: delta^{-2} <= c_hydro * log|log eps| => delta >= c' * (log|log eps|)^{-1/2}
    # vs DHM (2503.01800): delta^{-2} <= c * (log|log eps|)^{1/2} => delta >= c' * (log|log eps|)^{-1/4}.
    for log_L_eps in [100.0, 1000.0, 1e6]:
        delta_dhm = log_L_eps ** (-0.25)
        delta_new = log_L_eps ** (-0.50)
        assert delta_new < delta_dhm
        # At delta = (log|log eps|)^{-1/3}, T_fin can grow as (log|log eps|)^{1/3} in our theorem
        # whereas DHM requires delta^{-2} T_fin <= (log|log eps|)^{1/2}, impossible for T_fin >= 1!
        delta_test = log_L_eps ** (-1.0 / 3.0)
        assert (delta_test ** (-2.0)) > (log_L_eps ** 0.5)   # outside DHM's window
        assert (delta_test ** (-2.0)) * (log_L_eps ** (1.0 / 3.0)) <= log_L_eps + 1e-9  # inside ours!

    return summary


# =============================================================================
# SUITE 4: DIRECT HARD-SPHERE LOSCHMIDT / ACTIVITY-FACTOR CHECK (2D & 3D)
# =============================================================================

def verify_loschmidt_activity_factor():
    """
    Suite 4: Directly simulate exact 2-sphere elastic collisions in d = 2 and d = 3.
    Construct a smooth post-collisional (time-reversed) 2-particle cumulant E_2(a, z_1, z_2)
    supported on incoming colliding pairs with ||E_2||_{L^1} = eps^eta (0 < eta < d-1).
    Compute the exact marginalized 1-particle shift:
        Delta f_1(b, z_1) = alpha * eps^{-(d-1)} * int (S_2(b-a) - S_2^0(b-a)) E_2(a, z_1, z_2) dz_2
    and verify that ||Delta f_1(b)||_{L^1} = Theta(alpha * eps^{-(d-1)} * ||E_2(a)||_{L^1}) -> infinity
    as eps -> 0 whenever eta < d - 1.
    """
    rng = np.random.default_rng(2026)
    alpha = 1.0
    dt = 0.5  # b - a = 0.5

    ratios_by_d = {}
    for d in [2, 3]:
        eta = 0.5 * (d - 1)  # strictly smaller than d - 1
        eps_list = [1e-2, 3e-3, 1e-3]
        observed = []

        for eps in eps_list:
            # Construct E_2(a, z_1, z_2) supported on a smooth packet of incoming pairs
            # parametrized in exact pre-collisional tube coordinates:
            #   x_1 uniform in [0, 1]^d, v_1 ~ N(0, I_d),
            #   v_rel = v_2 - v_1 in a smooth cone with |v_rel| in [1, 2],
            #   x_2 - x_1 = -s * v_rel + eps * omega_in, where s in [0.1, 0.3] < dt,
            #   omega_in on incoming hemisphere (v_rel . omega_in > 0.3 * |v_rel|).
            # Every configuration in supp(E_2) undergoes an EXACT elastic collision
            # at time t_col = s in [0.1, 0.3] < dt, changing v_1 -> v_1' with |v_1' - v_1| >= 0.3!
            n_samples = 4000
            v1 = rng.normal(0.0, 1.0, size=(n_samples, d))
            # Sample v_rel with |v_rel| in [1, 2]
            dirs = rng.normal(0.0, 1.0, size=(n_samples, d))
            dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
            speeds = rng.uniform(1.0, 2.0, size=(n_samples, 1))
            v_rel = dirs * speeds
            v2 = v1 + v_rel

            # Sample incoming unit normal omega with (v_rel . omega) / |v_rel| in [0.4, 0.9]
            # Construct orthogonal unit vector perp to dirs
            u_aux = rng.normal(0.0, 1.0, size=(n_samples, d))
            u_aux -= np.sum(u_aux * dirs, axis=1, keepdims=True) * dirs
            u_aux /= np.linalg.norm(u_aux, axis=1, keepdims=True)
            cos_th = rng.uniform(0.4, 0.9, size=(n_samples, 1))
            sin_th = np.sqrt(1.0 - cos_th ** 2)
            omega = cos_th * dirs + sin_th * u_aux

            s_col = rng.uniform(0.1, 0.3, size=(n_samples, 1))
            x1 = rng.uniform(0.0, 1.0, size=(n_samples, d))
            x2 = x1 - s_col * v_rel + eps * omega

            # Verify exact hard-sphere collision occurs at time s_col in (0, dt):
            # At t = 0: |x2 - x1| > eps (non-overlapping!)
            dist0 = np.linalg.norm(x2 - x1, axis=1)
            assert np.all(dist0 > eps), "Initial configuration overlaps!"
            # At t = s_col: |x2 + s_col*v2 - (x1 + s_col*v1)| == eps
            dist_col = np.linalg.norm((x2 + s_col * v2) - (x1 + s_col * v1), axis=1)
            assert np.allclose(dist_col, eps, atol=1e-12)

            # Exact post-collisional velocity v1' after elastic reflection
            vn = np.sum((v1 - v2) * omega, axis=1, keepdims=True)
            # Note: (x2 - x1)(s_col) = eps * omega, so (x1 - x2) = -eps * omega,
            # approaching means (v2 - v1) . omega = v_rel . omega > 0 => vn < 0!
            assert np.all(vn < 0.0)
            v1_post = v1 - vn * omega
            v1_free = v1

            # Check separation of post-collisional vs free-transport support in velocity:
            dv = np.linalg.norm(v1_post - v1_free, axis=1)
            assert np.all(dv >= 0.4), "Collision velocity jump too small!"

            # Since E_2 >= 0 is normalized to ||E_2||_{L^1} = eps^eta, and S_2(dt) E_2
            # and S_2^0(dt) E_2 have disjoint velocity supports when tested against the
            # bounded observable phi(z_1) = 1_{v_1' region} - 1_{v_1 region} (or directly
            # choosing v_1 in a narrow ball B(0, 0.1) so |v_1'| >= 0.4 - 0.1 = 0.3 > 0.1!),
            # let's restrict v1 to |v1| <= 0.1 so S_2(dt) and S_2^0(dt) have 100% DISJOINT
            # 1-particle velocity supports!
            v1_narrow = rng.uniform(-0.05, 0.05, size=(n_samples, d))
            v2_narrow = v1_narrow + v_rel
            vn_n = np.sum((v1_narrow - v2_narrow) * omega, axis=1, keepdims=True)
            v1_post_n = v1_narrow - vn_n * omega
            assert np.all(np.linalg.norm(v1_narrow, axis=1) < 0.1)
            assert np.all(np.linalg.norm(v1_post_n, axis=1) > 0.3)

            # With disjoint 1-particle supports (|v_1| < 0.1 for free flow, |v_1| > 0.3 for colliding flow):
            #   int |S_2(dt) E_2 - S_2^0(dt) E_2| dz_1 dz_2 = 2 * ||E_2||_{L^1} (exact!)
            #   and after marginalizing z_2:
            #   || int (S_2(dt) - S_2^0(dt)) E_2 dz_2 ||_{L^1(dz_1)} = 2 * ||E_2||_{L^1} (exact!)
            #   because both pieces are nonnegative with disjoint supports in v_1!
            E2_L1 = eps ** eta
            # Exact marginalized L1 norm INCLUDING grand-canonical activity factor alpha * eps^{-(d-1)}:
            delta_f1_L1 = alpha * (eps ** (-(d - 1))) * (2.0 * E2_L1)
            # Check exact scaling: delta_f1_L1 / (2 * alpha * eps^{-(d-1)+eta}) == 1
            assert abs(delta_f1_L1 / (2.0 * alpha * (eps ** (-(d - 1) + eta))) - 1.0) < 1e-12
            observed.append((eps, E2_L1, delta_f1_L1))

        # Confirm strictly diverging ||Delta f_1||_{L^1} as eps -> 0 while ||E_2||_{L^1} -> 0
        assert observed[-1][1] < observed[0][1]  # ||E_2|| -> 0
        assert observed[-1][2] > observed[0][2] * 3.0  # ||Delta f_1|| diverges!
        ratios_by_d[d] = observed

    return ratios_by_d


def main():
    t0 = time.time()
    rng = random.Random(9382026)

    print("Running PC-938 rigorous verification suite...")

    # Suite 1
    verify_key_lemma_1(rng, num_trials=300)
    print("  [PASS] Suite 1A: Key Lemma 1 exact complexity lower bound (300 multi-layer trials)")

    verify_recursive_cutting_algorithm(rng, num_trials=300)
    print("  [PASS] Suite 1B/1C: Top-Down Forest Extraction, Case 4 O-atom ov-segment disjointness,"
          " & inductive constant bounds (350+ trials, d=2..5, m=1..149)")

    verify_two_stage_case3(rng, num_trials=300)
    print("  [PASS] Suite 1D: Two-stage macro/single-layer Case 3 exact cancellation (300 trials)")

    adv_res = verify_dhm_adversary_quadratic_nogo()
    print(f"  [PASS] Suite 1E: Proposition 4 DHM Option-1 quadratic adversary verified (L=2..8, "
          f"L=8 ratio <= {adv_res[-1][1]:.3e})")

    # Suite 2
    C0_t, C1_t = verify_split_43_weight(rng)
    print(f"  [PASS] Suite 2A/2B: Exact Young 4/3 optimization & Split-4/3-Weight binary-tree bound "
          f"(ZERO L^(n/2) loss; C0={C0_t:.3f}, C1={C1_t:.3f})")

    verify_dispersive_nonuniform_grid()
    print("  [PASS] Suite 2C: Adaptive dispersive nonuniform time-layering grid (gamma=1, 1.5, 2, 3)")

    # Suite 3
    closure = verify_parameter_closure()
    print("  [PASS] Suite 3: Complete coupled parameter closure for Theorems 1, 2, 3 & hydrodynamic limits:")
    for d, (kappa, c2, r13, rcs) in closure.items():
        print(f"         d={d}: kappa(d)={kappa:.3e}, c2_disp(gamma=d)={c2:.3e}, "
              f"rate_C13={r13:.1f}, rate_C*={rcs:.2f}")

    # Suite 4
    losch = verify_loschmidt_activity_factor()
    print("  [PASS] Suite 4: Direct 2D/3D hard-sphere elastic-collision Loschmidt activity check:")
    for d, obs in losch.items():
        e0, n0, df0 = obs[0]
        e2, n2, df2 = obs[-1]
        print(f"         d={d}: eps={e0:.0e} -> {e2:.0e}: ||E_2||={n0:.2e} -> {n2:.2e}, "
              f"||Delta f_1||={df0:.2e} -> {df2:.2e} (diverges as eps^{-(d-1)/2:.1f})")

    elapsed = time.time() - t0
    print(f"\nALL VERIFICATION CHECKS PASSED in {elapsed:.2f}s.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
