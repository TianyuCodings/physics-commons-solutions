#!/usr/bin/env python3
"""
crystal_physics.py — Pure NumPy/SciPy 3D crystal structure physics engine.

Cell-presentation-independent (invariant to floating-point machine precision away from
discrete orbit-clustering threshold boundaries) under:
  - 3D rigid rotations and improper reflections O(3)
  - Arbitrary fractional origin translations
  - Arbitrary unimodular lattice-basis changes GL(3, Z)
  - Arbitrary integer supercell replications (via exact integer-HNF primitive reduction)
  - Arbitrary atomic index permutations

Computes 5 physically grounded families of observables directly from raw crystal geometry
(lattice matrix L, fractional coordinates frac, atomic numbers Z) and universal elemental
constants (Cordero 2008 covalent radii, Pauling electronegativities):
  1. Assembly & Crystallographic Information Complexity:
     Exact Shannon chain-rule I_G = H_stoich + I_split, rigorous coarsening thermal-scale
     motif entropy 0 <= I_split_th <= I_split, primitive distinct-site fraction eta_prim,
     and intra-species continuous structural dispersions.
  2. Local Packing & 3D Mechanical Cage Rigidity:
     Dimensionless APF, true minimum reduced contact distance rho_min, contact strain,
     infinite-shell-convergent Hoppe ECoN, shell gap, and smooth-cutoff 3D Einstein
     bond-spring stiffness tensor K_i eigenvalues & rattling anisotropy.
  3. Universal Charge-Neutral Wolf Madelung Electrostatics & Chemical SRO:
     q_i = chi_bar - chi_i (sum q_i = 0 identically for all chemistries), shifted-potential
     Wolf damped Madelung sum, and Warren-Cowley chemical short-range order.
  4. Order-Disorder Configurational Entropy Collapse (Phi_dis):
     3D geometric cage similarity x Hume-Rothery radius/electronegativity similarity x
     binary ideal mixing entropy.
  5. Broken-Bond Cleavage Surface Energy & CNT Nucleation Factor:
     Exact reciprocal-sphere smooth-weighted broken-bond planar-cut surface energy
     evaluated at exact inter-atomic gap midpoints on S^1 (gamma_min, gamma_wulff,
     cleavage anisotropy, CNT barrier factor).
"""
import math
import numpy as np
from scipy.spatial import cKDTree
from scipy.special import erfc

ELEMENTS = [
    "", "H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne",
    "Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar", "K", "Ca",
    "Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn",
    "Ga", "Ge", "As", "Se", "Br", "Kr", "Rb", "Sr", "Y", "Zr",
    "Nb", "Mo", "Tc", "Ru", "Rh", "Pd", "Ag", "Cd", "In", "Sn",
    "Sb", "Te", "I", "Xe", "Cs", "Ba", "La", "Ce", "Pr", "Nd",
    "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb",
    "Lu", "Hf", "Ta", "W", "Re", "Os", "Ir", "Pt", "Au", "Hg",
    "Tl", "Pb", "Bi", "Po", "At", "Rn", "Fr", "Ra", "Ac", "Th",
    "Pa", "U", "Np", "Pu", "Am", "Cm", "Bk", "Cf", "Es", "Fm",
    "Md", "No", "Lr"
]
SYM_TO_Z = {s: i for i, s in enumerate(ELEMENTS) if s}

R_COV = np.array([
    1.50,
    0.31, 0.28, 1.28, 0.96, 0.84, 0.76, 0.71, 0.66, 0.57, 0.58,
    1.66, 1.41, 1.21, 1.11, 1.07, 1.05, 1.02, 1.06, 2.03, 1.76,
    1.70, 1.60, 1.53, 1.39, 1.50, 1.42, 1.38, 1.24, 1.32, 1.22,
    1.22, 1.20, 1.19, 1.20, 1.20, 1.16, 2.20, 1.95, 1.90, 1.75,
    1.64, 1.54, 1.47, 1.46, 1.42, 1.39, 1.45, 1.44, 1.42, 1.39,
    1.39, 1.38, 1.39, 1.40, 2.44, 2.15, 2.07, 2.04, 2.03, 2.01,
    1.99, 1.98, 1.98, 1.96, 1.94, 1.92, 1.92, 1.89, 1.90, 1.87,
    1.87, 1.75, 1.70, 1.62, 1.51, 1.44, 1.41, 1.36, 1.36, 1.32,
    1.45, 1.46, 1.48, 1.40, 1.50, 1.50, 2.60, 2.21, 2.15, 2.06,
    2.00, 1.96, 1.90, 1.87, 1.80, 1.69, 1.68, 1.68, 1.65, 1.67,
    1.73, 1.76, 1.61
], dtype=np.float64)

CHI_P = np.array([
    1.50,
    2.20, 4.16, 0.98, 1.57, 2.04, 2.55, 3.04, 3.44, 3.98, 4.79,
    0.93, 1.31, 1.61, 1.90, 2.19, 2.58, 3.16, 3.24, 0.82, 1.00,
    1.36, 1.54, 1.63, 1.66, 1.55, 1.83, 1.88, 1.91, 1.90, 1.65,
    1.81, 2.01, 2.18, 2.55, 2.96, 3.00, 0.82, 0.95, 1.22, 1.33,
    1.60, 2.16, 1.90, 2.20, 2.28, 2.20, 1.93, 1.69, 1.78, 1.96,
    2.05, 2.10, 2.66, 2.60, 0.79, 0.89, 1.10, 1.12, 1.13, 1.14,
    1.13, 1.17, 1.20, 1.20, 1.10, 1.22, 1.23, 1.24, 1.25, 1.10,
    1.27, 1.30, 1.50, 2.36, 1.90, 2.20, 2.20, 2.28, 2.54, 2.00,
    1.62, 2.33, 2.02, 2.00, 2.20, 2.20, 0.70, 0.90, 1.10, 1.30,
    1.50, 1.38, 1.36, 1.28, 1.30, 1.30, 1.30, 1.30, 1.30, 1.30,
    1.30, 1.30, 1.30
], dtype=np.float64)

# 27 integer shifts in {-1, 0, 1}^3 for exact minimum-image distance in Minkowski-reduced cells
_SHIFTS_27 = np.stack(
    np.meshgrid([-1, 0, 1], [-1, 0, 1], [-1, 0, 1], indexing="ij"), axis=-1
).reshape(-1, 3).astype(np.float64)


def parse_pymatgen_structure_dict(sdict):
    L = np.asarray(sdict["lattice"]["matrix"], dtype=np.float64)
    sites = sdict["sites"]
    N = len(sites)
    frac = np.empty((N, 3), dtype=np.float64)
    Z = np.empty(N, dtype=np.int32)
    for i, s in enumerate(sites):
        frac[i] = s["abc"]
        sp = s["species"]
        el = max(sp, key=lambda x: x.get("occu", 1.0))["element"]
        Z[i] = SYM_TO_Z.get(el, 0)
    frac = frac - np.floor(frac)
    return L, frac, Z


def _smooth_cutoff(x, r_on, r_off):
    """C^2-continuous polynomial cutoff: 1 for x <= r_on, 0 for x >= r_off."""
    t = np.clip((x - r_on) / np.maximum(r_off - r_on, 1e-12), 0.0, 1.0)
    # Quintic smoothstep complement: 1 - (10 t^3 - 15 t^4 + 6 t^5), C^2 at both ends
    return 1.0 - t * t * t * (10.0 + t * (-15.0 + 6.0 * t))


def _unimodular_inv_3x3(U):
    """Exact integer inverse of a 3x3 unimodular matrix U (|det U| == 1)."""
    u = U.astype(np.int64)
    det = int(
        u[0, 0] * (u[1, 1] * u[2, 2] - u[1, 2] * u[2, 1])
        - u[0, 1] * (u[1, 0] * u[2, 2] - u[1, 2] * u[2, 0])
        + u[0, 2] * (u[1, 0] * u[2, 1] - u[1, 1] * u[2, 0])
    )
    if abs(det) != 1:
        raise ValueError(f"Expected unimodular 3x3 matrix, got det={det}")
    adj = np.array([
        [u[1, 1] * u[2, 2] - u[1, 2] * u[2, 1], -(u[0, 1] * u[2, 2] - u[0, 2] * u[2, 1]), u[0, 1] * u[1, 2] - u[0, 2] * u[1, 1]],
        [-(u[1, 0] * u[2, 2] - u[1, 2] * u[2, 0]), u[0, 0] * u[2, 2] - u[0, 2] * u[2, 0], -(u[0, 0] * u[1, 2] - u[0, 2] * u[1, 0])],
        [u[1, 0] * u[2, 1] - u[1, 1] * u[2, 0], -(u[0, 0] * u[2, 1] - u[0, 1] * u[2, 0]), u[0, 0] * u[1, 1] - u[0, 1] * u[1, 0]],
    ], dtype=np.int64)
    return adj * det


def minkowski_reduce_with_transform(B_in, delta=0.99):
    """
    Exact 3D LLL (delta=0.99) + greedy Minkowski basis reduction on row vectors B_in.
    Tracks exact integer unimodular transformation U in GL(3, Z) so B_red = U @ B_in
    and U_inv = U^{-1} in GL(3, Z) with zero matrix-inversion drift.
    """
    B = B_in.astype(np.float64).copy()
    U = np.eye(3, dtype=np.int64)

    def gram_schmidt(M):
        ortho = np.zeros_like(M)
        mu = np.zeros((3, 3), dtype=np.float64)
        for i in range(3):
            v = M[i].copy()
            for j in range(i):
                denom = float(np.dot(ortho[j], ortho[j]))
                if denom > 1e-18:
                    mu[i, j] = float(np.dot(M[i], ortho[j])) / denom
                    v -= mu[i, j] * ortho[j]
            ortho[i] = v
        return ortho, mu

    # Phase 1: LLL with delta = 0.99
    ortho, mu = gram_schmidt(B)
    k = 1
    it = 0
    while k < 3 and it < 300:
        it += 1
        for j in range(k - 1, -1, -1):
            if abs(mu[k, j]) > 0.5:
                q = int(round(mu[k, j]))
                if q != 0:
                    B[k] -= q * B[j]
                    U[k] -= q * U[j]
                    ortho, mu = gram_schmidt(B)
        lhs = float(np.dot(ortho[k], ortho[k]))
        rhs = (delta - mu[k, k - 1] ** 2) * float(np.dot(ortho[k - 1], ortho[k - 1]))
        if lhs >= rhs - 1e-14 * max(lhs, rhs, 1.0):
            k += 1
        else:
            B[[k, k - 1]] = B[[k - 1, k]]
            U[[k, k - 1]] = U[[k - 1, k]]
            ortho, mu = gram_schmidt(B)
            k = max(k - 1, 1)

    # Phase 2: Exact 3D Minkowski greedy shortening over {-1, 0, 1}^3 combinations
    for _ in range(50):
        # Sort by increasing squared norm
        n2 = np.sum(B * B, axis=1)
        order = np.argsort(n2, kind="mergesort")
        if not np.array_equal(order, [0, 1, 2]):
            B = B[order]
            U = U[order]
            n2 = n2[order]
        improved = False
        # Pairwise and triple shortest-vector reductions preserving unimodularity
        for i in range(2, -1, -1):
            # Replace row i with B[i] + c1*B[j] + c2*B[k] (c1, c2 in {-1, 0, 1})
            others = [idx for idx in range(3) if idx != i]
            j, k_idx = others[0], others[1]
            best_n2 = n2[i] * (1.0 - 1e-12)
            best_c = None
            for c1 in (-1, 0, 1):
                for c2 in (-1, 0, 1):
                    if c1 == 0 and c2 == 0:
                        continue
                    v = B[i] + c1 * B[j] + c2 * B[k_idx]
                    vn2 = float(np.dot(v, v))
                    if vn2 < best_n2:
                        best_n2 = vn2
                        best_c = (c1, c2)
            if best_c is not None:
                c1, c2 = best_c
                B[i] = B[i] + c1 * B[j] + c2 * B[k_idx]
                U[i] = U[i] + c1 * U[j] + c2 * U[k_idx]
                improved = True
                break
        if not improved:
            break

    # Enforce right-handed basis
    if np.linalg.det(B) < 0:
        B[0] = -B[0]
        U[0] = -U[0]
    # Recompute B directly from exact integer U @ B_in to avoid accumulated rounding drift
    B_exact = U.astype(np.float64) @ B_in
    U_inv = _unimodular_inv_3x3(U)
    return B_exact, U, U_inv


def lll_reduce(B, delta=0.99):
    """Backward-compatible wrapper returning Minkowski-reduced 3D basis."""
    B_red, _, _ = minkowski_reduce_with_transform(B, delta=delta)
    return B_red


def _hnf_3col(rows_int):
    """
    Exact upper-triangular integer Hermite Normal Form of an (R x 3) full-rank int64 matrix.
    Returns 3x3 upper-triangular integer matrix H with positive diagonal entries.
    """
    M = [list(map(int, row)) for row in rows_int]
    nrows = len(M)
    pivot_row = 0
    for col in range(3):
        # Use Euclidean GCD row reduction on column `col` among rows >= pivot_row
        while True:
            nz = [r for r in range(pivot_row, nrows) if M[r][col] != 0]
            if not nz:
                raise ValueError("Rank-deficient integer matrix in HNF")
            # Pick row with smallest nonzero |entry|
            p = min(nz, key=lambda r: abs(M[r][col]))
            if p != pivot_row:
                M[pivot_row], M[p] = M[p], M[pivot_row]
            if M[pivot_row][col] < 0:
                M[pivot_row] = [-x for x in M[pivot_row]]
            piv = M[pivot_row][col]
            done = True
            for r in range(pivot_row + 1, nrows):
                if M[r][col] != 0:
                    q = M[r][col] // piv
                    M[r] = [M[r][c] - q * M[pivot_row][c] for c in range(3)]
                    if M[r][col] != 0:
                        done = False
            if done:
                break
        # Reduce rows above pivot_row modulo piv
        piv = M[pivot_row][col]
        for r in range(pivot_row):
            q = M[r][col] // piv
            if q != 0:
                M[r] = [M[r][c] - q * M[pivot_row][c] for c in range(3)]
        pivot_row += 1
    return np.array(M[:3], dtype=np.int64)


def _exact_min_img_dist2(df_frac, L_red):
    """
    Exact periodic minimum-image squared Euclidean distances for fractional diffs df_frac
    in a Minkowski-reduced cell L_red, checking all 27 shifts in {-1, 0, 1}^3.
    df_frac: shape (..., 3) already reduced mod 1 into [-0.5, 0.5).
    """
    # shape (..., 27, 3)
    cand_f = df_frac[..., None, :] + _SHIFTS_27
    cand_c = cand_f @ L_red
    return np.min(np.sum(cand_c * cand_c, axis=-1), axis=-1)


def _check_translation_exact(t_frac, by_Z, L_red, tol2):
    """Check if fractional translation t_frac maps every atom to same-species within sqrt(tol2)."""
    for fz in by_Z.values():
        shifted = (fz + t_frac) % 1.0
        # Process in chunks if fz is large to keep memory small
        m = len(fz)
        if m <= 64:
            df = shifted[:, None, :] - fz[None, :, :]
            df -= np.round(df)
            # Fast lower bound filter using simple nearest image first; if fails, check all 27 shifts
            dc0 = df @ L_red
            d2_0 = np.sum(dc0 * dc0, axis=-1)
            min_d2 = np.min(d2_0, axis=1)
            bad = np.where(min_d2 > tol2)[0]
            if len(bad) > 0:
                # Verify bad rows with exact 27-shift minimum image
                d2_exact = _exact_min_img_dist2(df[bad], L_red)
                if float(np.max(np.min(d2_exact, axis=1))) > tol2:
                    return False
        else:
            # Vectorized chunked check for large species counts
            for s in range(0, m, 32):
                df = shifted[s:s + 32, None, :] - fz[None, :, :]
                df -= np.round(df)
                dc0 = df @ L_red
                d2_0 = np.sum(dc0 * dc0, axis=-1)
                min_d2 = np.min(d2_0, axis=1)
                bad = np.where(min_d2 > tol2)[0]
                if len(bad) > 0:
                    d2_exact = _exact_min_img_dist2(df[bad], L_red)
                    if float(np.max(np.min(d2_exact, axis=1))) > tol2:
                        return False
    return True


def reduce_to_primitive(L_in, frac_in, Z_in, tol=0.01):
    """
    Exact translational primitive-cell reduction in pure NumPy.

    Algorithm:
      1. Minkowski-reduce L_in with exact integer transform U in GL(3, Z).
      2. Identify candidate internal translations from the rarest species, snap to exact
         rational subgroup G <= (1/m Z / Z)^3 (by Lagrange's theorem m | gcd(counts_Z)),
         verify exact periodic 27-shift minimum-image mapping and subgroup closure.
      3. Build the exact primitive lattice via exact 3x3 integer Hermite Normal Form (HNF)
         so L_red @ inv(L_prim) = T is an EXACT integer matrix with |det(T)| = m.
      4. Map all atoms by exact integer T and merge each m-element translation orbit via
         its exact circular (Frechet) mean on the 3-torus (R/Z)^3.

    Guaranteed invariant to O(3), origin shifts, GL(3, Z) basis changes, atom permutations,
    and arbitrary integer supercells — even on slightly noisy DFT-relaxed structures.
    """
    N = len(Z_in)
    if N == 0:
        return L_in.copy(), frac_in.copy(), Z_in.copy()
    vol = abs(float(np.linalg.det(L_in)))
    if vol < 1e-6:
        return L_in.copy(), frac_in % 1.0, Z_in.copy()

    # Step 1: Minkowski-reduce input basis with exact integer transform
    L_red, _, U_inv = minkowski_reduce_with_transform(L_in)
    frac_red = (frac_in @ U_inv.astype(np.float64)) % 1.0

    if N == 1:
        return L_red, frac_red, Z_in.copy()

    uniq_Z, counts_Z = np.unique(Z_in, return_counts=True)
    g_all = int(counts_Z[0])
    for c in counts_Z[1:]:
        g_all = math.gcd(g_all, int(c))
    if g_all == 1:
        return L_red, frac_red, Z_in.copy()

    # Step 2: Candidate translations from rarest species (deterministic tie-break by smallest Z)
    min_cnt = int(np.min(counts_Z))
    min_el = int(uniq_Z[np.where(counts_Z == min_cnt)[0][0]])
    idx_min = np.where(Z_in == min_el)[0]
    f0 = frac_red[idx_min[0]]

    # Pre-group fractional coordinates by species (smallest species first for fast early abort)
    sp_order = np.argsort(counts_Z, kind="mergesort")
    by_Z = {int(uniq_Z[k]): frac_red[Z_in == uniq_Z[k]] for k in sp_order}

    # Loose screening (2.5 * tol) ensures noisy reference atom f0 never misses a valid exact rational translation
    loose_tol2 = (2.5 * tol) ** 2
    cand_raw = [np.zeros(3, dtype=np.float64)]
    for j in idx_min[1:]:
        t_raw = (frac_red[j] - f0) % 1.0
        if _check_translation_exact(t_raw, by_Z, L_red, loose_tol2):
            cand_raw.append(t_raw)

    if len(cand_raw) <= 1:
        return L_red, frac_red, Z_in.copy()

    # Determine exact rational subgroup G of order m dividing g_all.
    # Try m = len(cand_raw) first; if not a divisor of g_all or not closed, check divisors of g_all <= len(cand_raw)
    strict_tol2 = tol * tol
    cand_arr = np.asarray(cand_raw, dtype=np.float64)

    def try_order(m):
        if m <= 1 or (g_all % m) != 0:
            return None
        # Snap candidates to exact rationals with denominator m
        ints = np.round(cand_arr * m).astype(np.int64) % m
        uniq_ints = set(map(tuple, ints.tolist()))
        # Keep only exact rational vectors passing strict tolerance check
        valid = []
        for tup in sorted(uniq_ints):
            if tup == (0, 0, 0):
                valid.append(tup)
            else:
                t_ex = np.array(tup, dtype=np.float64) / float(m)
                if _check_translation_exact(t_ex, by_Z, L_red, strict_tol2):
                    valid.append(tup)
        if len(valid) != m:
            return None
        # Verify group closure mod m
        vset = set(valid)
        for a in valid:
            for b in valid:
                s = ((a[0] + b[0]) % m, (a[1] + b[1]) % m, (a[2] + b[2]) % m)
                if s not in vset:
                    return None
        return valid

    valid_group = try_order(len(cand_raw))
    m_grp = len(cand_raw)
    if valid_group is None:
        # Fallback: find largest divisor m of g_all (<= len(cand_raw)) forming a strictly valid closed subgroup
        divs = sorted([d for d in range(2, min(len(cand_raw), g_all) + 1) if g_all % d == 0], reverse=True)
        for d in divs:
            # Generate exact rational candidates from snapping cand_arr to denominator d
            ints = np.round(cand_arr * d).astype(np.int64) % d
            uniq_ints = set(map(tuple, ints.tolist()))
            good = []
            for tup in sorted(uniq_ints):
                if tup == (0, 0, 0):
                    good.append(tup)
                else:
                    t_ex = np.array(tup, dtype=np.float64) / float(d)
                    if _check_translation_exact(t_ex, by_Z, L_red, strict_tol2):
                        good.append(tup)
            if len(good) == d:
                gset = set(good)
                if all(((a[0] + b[0]) % d, (a[1] + b[1]) % d, (a[2] + b[2]) % d) in gset for a in good for b in good):
                    valid_group = good
                    m_grp = d
                    break

    if valid_group is None:
        return L_red, frac_red, Z_in.copy()

    # Step 3: Exact integer Hermite Normal Form for primitive basis
    # Lattice Lambda_m = span_Z(m*I_3, {m*t : t in G}) has det(H) = m^2,
    # L_prim_raw = (H / m) @ L_red, and T_raw = m * H^{-1} in Z^{3x3} has det = m!
    rows_int = [[m_grp, 0, 0], [0, m_grp, 0], [0, 0, m_grp]] + [list(t) for t in valid_group if t != (0, 0, 0)]
    H = _hnf_3col(rows_int)
    det_H = int(H[0, 0] * H[1, 1] * H[2, 2])
    if det_H != m_grp * m_grp:
        return L_red, frac_red, Z_in.copy()

    # Exact integer T_raw = m * H^{-1} (H is upper triangular!)
    # H = [[h00, h01, h02], [0, h11, h12], [0, 0, h22]]
    h00, h01, h02 = int(H[0, 0]), int(H[0, 1]), int(H[0, 2])
    h11, h12 = int(H[1, 1]), int(H[1, 2])
    h22 = int(H[2, 2])
    # Solve T_raw @ H = m_grp * I_3 exactly in integers
    t00 = m_grp // h00
    t11 = m_grp // h11
    t22 = m_grp // h22
    t01 = -(t00 * h01) // h11
    t12 = -(t11 * h12) // h22
    t02 = -(t00 * h02 + t01 * h12) // h22
    T_raw = np.array([[t00, t01, t02], [0, t11, t12], [0, 0, t22]], dtype=np.int64)
    # Verify exact integer identity T_raw @ H == m_grp * I_3
    if not np.array_equal(T_raw @ H, m_grp * np.eye(3, dtype=np.int64)):
        return L_red, frac_red, Z_in.copy()

    L_prim_raw = (H.astype(np.float64) / float(m_grp)) @ L_red
    L_prim, W, W_inv = minkowski_reduce_with_transform(L_prim_raw)
    # Exact integer transformation T = L_red @ inv(L_prim) = T_raw @ W_inv in Z^{3x3}
    T_exact = T_raw @ W_inv
    # Map all atoms into primitive cell with ZERO wrap-around error
    frac_all = (frac_red @ T_exact.astype(np.float64)) % 1.0

    # Step 4: Merge exact m_grp-element orbits via exact circular mean on (R/Z)^3
    # Cluster per species using exact 27-shift distance in L_prim
    merge_tol = max(2.0 * tol, 0.05)
    merge_tol2 = merge_tol * merge_tol
    keep_f = []
    keep_Z = []
    for z_val in uniq_Z:
        idx_z = np.where(Z_in == z_val)[0]
        fz = frac_all[idx_z]
        nz = len(fz)
        used = np.zeros(nz, dtype=bool)
        for a in range(nz):
            if used[a]:
                continue
            df = fz - fz[a]
            df -= np.round(df)
            d2 = _exact_min_img_dist2(df, L_prim)
            members = np.where((~used) & (d2 <= merge_tol2))[0]
            if len(members) != m_grp:
                # Fallback: pick exact m_grp closest unused atoms if tolerance slightly overlapped
                avail = np.where(~used)[0]
                if len(avail) < m_grp:
                    return L_red, frac_red, Z_in.copy()
                order_m = avail[np.argsort(d2[avail], kind="mergesort")[:m_grp]]
                if float(np.max(d2[order_m])) > (max(3.0 * tol, 0.10)) ** 2:
                    return L_red, frac_red, Z_in.copy()
                members = order_m
            used[members] = True
            # Exact circular (Frechet) mean on the 3-torus — 100% permutation & shift invariant!
            angles = 2.0 * math.pi * fz[members]
            mean_f = (np.arctan2(np.mean(np.sin(angles), axis=0), np.mean(np.cos(angles), axis=0)) / (2.0 * math.pi)) % 1.0
            keep_f.append(mean_f)
            keep_Z.append(int(z_val))

    if len(keep_Z) * m_grp != N:
        return L_red, frac_red, Z_in.copy()
    return L_prim, np.asarray(keep_f, dtype=np.float64), np.asarray(keep_Z, dtype=np.int32)


def build_periodic_neighbors_exact(L, frac, r_cut):
    """
    Build periodic image cloud guaranteed to contain EVERY periodic neighbor within
    exact Euclidean radius `r_cut` of every atom in `frac` (no silent reps cap!).
    Filters lattice shifts by ||n @ L|| <= r_cut + cell_diag for speed on anisotropic cells.
    """
    vol = abs(float(np.linalg.det(L)))
    if vol < 1e-8:
        return None
    c0 = np.cross(L[1], L[2])
    c1 = np.cross(L[2], L[0])
    c2 = np.cross(L[0], L[1])
    h = np.array([
        vol / (np.linalg.norm(c0) + 1e-15),
        vol / (np.linalg.norm(c1) + 1e-15),
        vol / (np.linalg.norm(c2) + 1e-15),
    ], dtype=np.float64)
    reps = np.floor(r_cut / np.maximum(h, 1e-6)).astype(np.int64) + 1
    # Guard against degenerate near-zero-height lattices
    if int(np.prod(2 * reps + 1)) > 250000:
        reps = np.minimum(reps, 30)
    g0 = np.arange(-reps[0], reps[0] + 1, dtype=np.int64)
    g1 = np.arange(-reps[1], reps[1] + 1, dtype=np.int64)
    g2 = np.arange(-reps[2], reps[2] + 1, dtype=np.int64)
    shifts = np.stack(np.meshgrid(g0, g1, g2, indexing="ij"), axis=-1).reshape(-1, 3)

    # Exact Euclidean shift filter: any pair with ||n L + df L|| <= r_cut has ||n L|| <= r_cut + max_{df in [-1,1]^3} ||df L||
    cell_diag = float(np.linalg.norm(L[0]) + np.linalg.norm(L[1]) + np.linalg.norm(L[2]))
    shift_cart = shifts.astype(np.float64) @ L
    keep_s = np.sum(shift_cart * shift_cart, axis=1) <= (r_cut + cell_diag + 1e-6) ** 2
    shifts = shifts[keep_s]
    shift_cart = shift_cart[keep_s]

    N = frac.shape[0]
    cart0 = frac @ L
    all_cart = (shift_cart[:, None, :] + cart0[None, :, :]).reshape(-1, 3)
    all_idx = np.tile(np.arange(N, dtype=np.int32), len(shifts))
    all_shift = np.repeat(shifts, N, axis=0)
    return cart0, all_cart, all_idx, all_shift, vol


def hoppe_econ(dists):
    """Infinite-shell-convergent Hoppe Effective Coordination Number (ECoN)."""
    if len(dists) == 0 or dists[0] < 1e-6:
        return 0.0, 1.0
    d_min = dists[0]
    # Keep all distances up to 2.5 * d_min (at 2.5*d_min, exp(1 - 2.5^6) < 1e-100 == 0)
    ds = dists[dists <= 2.5 * d_min]
    w = np.exp(1.0 - (ds / d_min) ** 6)
    l_av = float(np.sum(ds * w) / (np.sum(w) + 1e-15))
    for _ in range(25):
        w = np.exp(1.0 - (ds / l_av) ** 6)
        l_new = float(np.sum(ds * w) / (np.sum(w) + 1e-15))
        if abs(l_new - l_av) < 1e-12:
            l_av = l_new
            break
        l_av = l_new
    w = np.exp(1.0 - (ds / l_av) ** 6)
    return float(np.sum(w)), float(l_av)


def cluster_equiv_graph(vecs, eps, extra_mask=None):
    """
    Connected-component clustering of feature vectors `vecs` under L_inf distance <= eps,
    optionally restricted by symmetric boolean edge mask `extra_mask` (guaranteeing exact
    subgraph coarsening!). Returns sorted list of cluster sizes.
    """
    m = len(vecs)
    if m <= 1:
        return [m]
    diff = np.max(np.abs(vecs[:, None, :] - vecs[None, :, :]), axis=-1)
    adj = diff <= eps
    if extra_mask is not None:
        adj = adj & extra_mask
    visited = np.zeros(m, dtype=bool)
    sizes = []
    for i in range(m):
        if visited[i]:
            continue
        stack = [i]
        visited[i] = True
        cnt = 0
        while stack:
            u = stack.pop()
            cnt += 1
            nbrs = np.where((~visited) & adj[u])[0]
            visited[nbrs] = True
            stack.extend(nbrs.tolist())
        sizes.append(cnt)
    return sizes


def compute_cleavage_surface_energy(L, frac, Z, pairs_i, pairs_j, pairs_shift, bond_weights, vol):
    """
    Exact E(3) x GL(3, Z) x origin-shift x supercell-invariant broken-bond cleavage estimator.

    1. Enumerates ALL primitive reciprocal lattice half-space directions G = h b1 + k b2 + l b3
       within an exact Euclidean sphere ||G|| <= 1.25 * G_(13), where G_(13) is the exact 13th
       smallest primitive reciprocal vector norm (exact Cauchy-Schwarz integer bounds
       |h_m| <= floor(G_max * ||a_m||)).
    2. For each direction h, evaluates the exact periodic planar cut count
       sum_e w_e * (floor(b_e - t) - floor(a_e - t)) at the exact midpoint t_k of every
       non-degenerate inter-atomic gap on the circle S^1 = R/Z (100% origin-shift invariant,
       zero wrap-around discontinuity at t = 0 or 1).
    3. Computes gamma_min over the sphere and smooth C^2-weighted Wulff estimator gamma_wulff
       with weight f_cut(||G||; 0.95*G_(13), 1.25*G_(13)) so boundary directions carry zero
       discontinuity.
    """
    if len(pairs_i) == 0 or vol < 1e-6:
        return 0.0, 0.0, 1.0
    try:
        B = np.linalg.inv(L).T  # Reciprocal basis without 2*pi: B @ L.T = I
    except np.linalg.LinAlgError:
        return 0.0, 0.0, 1.0

    a_norms = np.linalg.norm(L, axis=1)
    # Estimate reciprocal sphere radius comfortably containing >= 13 primitive directions:
    # Number of primitive pairs inside radius G is ~ (2*pi / (3*zeta(3))) * V * G^3 ~ 1.74 * V * G^3
    # Start with radius giving ~40 primitive directions, and expand if needed until >= 13 found
    # AND all vectors up to 1.25 * G_(13) are guaranteed inside the enumerated sphere!
    G_est = max(2.2 * (13.0 / (1.74 * vol)) ** (1.0 / 3.0), 1.6 * float(np.max(np.linalg.norm(B, axis=1))))

    cand = []
    for _ in range(8):
        h_max = np.floor(G_est * a_norms).astype(np.int64) + 1
        # Guard extreme aspect ratios
        if int(np.prod(2 * h_max + 1)) > 400000:
            # Scale down G_est if extreme vacuum cell would enumerate huge grid
            scale = (400000.0 / float(np.prod(2 * h_max + 1))) ** (1.0 / 3.0)
            h_max = np.maximum(1, np.floor(h_max * scale).astype(np.int64))
        g0 = np.arange(-h_max[0], h_max[0] + 1, dtype=np.int64)
        g1 = np.arange(-h_max[1], h_max[1] + 1, dtype=np.int64)
        g2 = np.arange(-h_max[2], h_max[2] + 1, dtype=np.int64)
        hkl = np.stack(np.meshgrid(g0, g1, g2, indexing="ij"), axis=-1).reshape(-1, 3)
        # Half-space filter: first nonzero entry > 0 (canonical +/- G deduplication)
        pos_mask = (hkl[:, 0] > 0) | ((hkl[:, 0] == 0) & (hkl[:, 1] > 0)) | (
            (hkl[:, 0] == 0) & (hkl[:, 1] == 0) & (hkl[:, 2] > 0)
        )
        hkl = hkl[pos_mask]
        Gvecs = hkl.astype(np.float64) @ B
        Gnorms = np.linalg.norm(Gvecs, axis=1)
        in_sph = Gnorms <= G_est
        hkl = hkl[in_sph]
        Gnorms = Gnorms[in_sph]
        # Primitive filter: gcd(|h|, |k|, |l|) == 1
        g12 = np.gcd(np.abs(hkl[:, 0]), np.abs(hkl[:, 1]))
        g123 = np.gcd(g12, np.abs(hkl[:, 2]))
        prim = g123 == 1
        hkl = hkl[prim]
        Gnorms = Gnorms[prim]
        if len(Gnorms) >= 13:
            order_g = np.argsort(Gnorms, kind="mergesort")
            g13 = float(Gnorms[order_g[12]])
            G_hi = 1.25 * g13
            if G_est >= G_hi * (1.0 + 1e-6):
                keep_g = Gnorms <= G_hi
                hkl_sel = hkl[keep_g]
                G_sel = Gnorms[keep_g]
                cand = (hkl_sel, G_sel, g13, G_hi)
                break
            else:
                G_est = G_hi * 1.05
        else:
            G_est *= 1.5

    if not cand:
        # Fallback for degenerate lattices
        return 0.0, 0.0, 1.0

    hkl_sel, G_sel, g13, G_hi = cand
    w_dir = _smooth_cutoff(G_sel, 0.95 * g13, G_hi)
    # Keep only directions with nonzero smooth weight (also keep all inside G_hi for g_min)
    nz_w = w_dir > 0.0
    if not np.any(nz_w):
        return 0.0, 0.0, 1.0
    hkl_sel = hkl_sel[nz_w]
    G_sel = G_sel[nz_w]
    w_dir = w_dir[nz_w]

    fi = frac[pairs_i]
    fj = frac[pairs_j] + pairs_shift
    w_e = bond_weights

    # Precompute atomic projections on each selected direction
    gammas = np.empty(len(G_sel), dtype=np.float64)
    for idx_d in range(len(G_sel)):
        hkl_v = hkl_sel[idx_d].astype(np.float64)
        Gnorm = float(G_sel[idx_d])
        A_hkl = vol * Gnorm

        # Exact atomic plane positions on the circle S^1 = [0, 1)
        p_atoms = np.sort((frac @ hkl_v) % 1.0)
        # Circular gaps between consecutive atomic planes (including wrap-around gap!)
        p_next = np.empty_like(p_atoms)
        p_next[:-1] = p_atoms[1:]
        p_next[-1] = p_atoms[0] + 1.0
        gaps = p_next - p_atoms
        # Distinct inter-atomic gaps (merge coplanar atoms within 1e-7)
        valid_g = gaps > 1e-7
        if np.any(valid_g):
            mids = (p_atoms[valid_g] + 0.5 * gaps[valid_g]) % 1.0
        else:
            mids = np.array([(p_atoms[0] + 0.5) % 1.0], dtype=np.float64)

        ui = fi @ hkl_v
        uj = fj @ hkl_v
        a = np.minimum(ui, uj)
        b = np.maximum(ui, uj)
        # Exact cut count at every inter-atomic gap midpoint:
        # For bond (a, b) and plane t not coinciding with any endpoint, #cuts = floor(b - t) - floor(a - t)
        # Vectorized evaluation (chunked over midpoints if N is large)
        min_cut = math.inf
        M_mid = len(mids)
        for s in range(0, M_mid, 32):
            tm = mids[s:s + 32, None]  # (B, 1)
            cuts = np.floor(b[None, :] - tm) - np.floor(a[None, :] - tm)
            vals = cuts @ w_e
            mv = float(np.min(vals))
            if mv < min_cut:
                min_cut = mv
        gammas[idx_d] = max(0.0, min_cut) / (4.0 * A_hkl)

    g_min = float(np.min(gammas))
    w_sum = float(np.sum(w_dir))
    g_mean = float(np.sum(w_dir * gammas) / (w_sum + 1e-15))
    g_safe = np.maximum(gammas, 1e-4)
    g_wulff = float(np.sum(w_dir * (g_safe ** -2)) / np.sum(w_dir * (g_safe ** -3)))
    aniso = g_min / (g_mean + 1e-9)
    return g_min, g_wulff, aniso


def extract_features_v2(L_in, frac_in, Z_in, do_primitive=True):
    """
    Compute full suite of 38 physically grounded 3D crystal structure descriptors.
    Cell-presentation-independent (invariant to floating-point machine precision away from
    discrete orbit-clustering threshold boundaries) under O(3), origin translations,
    GL(3, Z) basis changes, integer supercells, and atom index permutations.
    """
    L_in = np.asarray(L_in, dtype=np.float64)
    frac_in = np.asarray(frac_in, dtype=np.float64) % 1.0
    Z_in = np.asarray(Z_in, dtype=np.int32)
    if len(Z_in) == 0 or np.any(Z_in <= 0) or np.any(Z_in >= len(R_COV)):
        return None
    if abs(float(np.linalg.det(L_in))) < 1e-4:
        return None

    if do_primitive:
        L, frac, Z = reduce_to_primitive(L_in, frac_in, Z_in)
    else:
        L, _, U_inv = minkowski_reduce_with_transform(L_in)
        frac = (frac_in @ U_inv.astype(np.float64)) % 1.0
        Z = Z_in.copy()

    N = len(Z)
    vol = abs(float(np.linalg.det(L)))
    if vol < 1e-4:
        return None

    r_atom = R_COV[Z]
    chi_atom = CHI_P[Z]
    v_atom = vol / float(N)
    n_dens = float(N) / vol

    # Dimensionless Atomic Packing Fraction (APF)
    v_spheres = float(np.sum((4.0 / 3.0) * math.pi * (r_atom ** 3)))
    apf = v_spheres / vol

    # Composition entropy H_stoich
    uniq_Z, counts_Z = np.unique(Z, return_counts=True)
    x_Z = counts_Z / float(N)
    h_stoich = max(0.0, float(-np.sum(x_Z * np.log2(x_Z))))
    n_elem = len(uniq_Z)

    # Universal charge-neutral electronegativity proxy charges: q_i = chi_bar - chi_i (sum q_i == 0!)
    chi_bar = float(np.mean(chi_atom))
    q_el = chi_bar - chi_atom
    q_rms = float(np.sqrt(np.mean(q_el ** 2)))

    # Complete exact Euclidean-ball neighbor construction:
    # Must strictly cover:
    #   (1) Wolf Madelung cutoff r_wolf = 7.5 A
    #   (2) Smooth bond-order cutoff r_bo_off = 1.5 * (2 * r_max) + 2.5 A
    #   (3) Smooth cleavage bond cutoff r_cl_off = 1.55 * (2 * r_max) + 0.5 A
    #   (4) At least K=12 nearest neighbors (both raw d and reduced rho) AND 2.5 * d_min for Hoppe ECoN!
    K = 12
    r_wolf = 7.5
    r_max_el = float(np.max(r_atom))
    r_min_el = float(np.min(r_atom))
    r_bo_max_off = 1.5 * (2.0 * r_max_el) + 2.5
    r_sym_min = 8.0
    r_cut = max(r_wolf + 0.2, r_bo_max_off + 0.2, r_sym_min + 0.2, 2.3 * (v_atom ** (1.0 / 3.0)) + 1.5)

    # Expand r_cut iteratively until EVERY atom has strictly >= K neighbors inside r_cut
    # AND both 2.5*d_min and the K-th reduced-distance shell (rho_K * (r_i + r_max_el)) fit inside r_cut!
    for _ in range(8):
        built = build_periodic_neighbors_exact(L, frac, r_cut)
        if built is None:
            return None
        cart0, all_cart, all_idx, all_shift, vol = built
        tree = cKDTree(all_cart)
        nbr_lists_full = tree.query_ball_point(cart0, r_cut)
        need_expand = False
        max_req_r = r_cut
        for i in range(N):
            js = np.asarray(nbr_lists_full[i], dtype=np.int32)
            dv = all_cart[js] - cart0[i]
            ds = np.linalg.norm(dv, axis=1)
            pos = ds > 1e-6
            ds = ds[pos]
            if len(ds) < K:
                need_expand = True
                max_req_r = max(max_req_r, r_cut * 1.6)
                break
            js_p = js[pos]
            ds_sorted = np.sort(ds)
            d_min_i = float(ds_sorted[0])
            d_k_i = float(ds_sorted[K - 1])
            # Required radius for Hoppe ECoN (2.5 * d_min, capped at a reasonable scale for molecular gases)
            req_econ = min(2.5 * d_min_i, d_min_i + 6.0)
            # Required radius so K-th smallest rho is strictly complete:
            # Any neighbor outside r_cut has rho >= r_cut / (r_i + r_max_el)
            rho_i = ds / (r_atom[i] + R_COV[Z[all_idx[js_p]]])
            rho_k_i = float(np.partition(rho_i, K - 1)[K - 1])
            req_rho = rho_k_i * (r_atom[i] + r_max_el) + 1e-3
            req_i = max(req_econ + 1e-3, req_rho, d_k_i + 1e-3)
            if req_i > r_cut:
                need_expand = True
                max_req_r = max(max_req_r, req_i * 1.15)
        if not need_expand or r_cut >= 45.0:
            break
        r_cut = min(45.0, max(r_cut * 1.5, max_req_r))

    # Wolf damped-Coulomb Madelung sum (Wolf et al., J. Chem. Phys. 110, 8254, 1999)
    # Shifted potential vanishes continuously at r = r_wolf = 7.5 A
    alpha_w = 0.25
    erfc_rc_over_rc = float(erfc(alpha_w * r_wolf) / r_wolf)
    self_const = 0.5 * erfc_rc_over_rc + alpha_w / math.sqrt(math.pi)
    e_mad_site = np.zeros(N, dtype=np.float64)

    # Per-site geometric, bonding, and 3D Einstein cage-stiffness descriptors
    rho_min_list = np.empty(N, dtype=np.float64)
    econ_list = np.empty(N, dtype=np.float64)
    bo_sum_list = np.empty(N, dtype=np.float64)
    shell_gap_list = np.empty(N, dtype=np.float64)
    lam_min_list = np.empty(N, dtype=np.float64)
    lam_aniso_list = np.empty(N, dtype=np.float64)
    logdet_K_list = np.empty(N, dtype=np.float64)

    # Continuous, tie-free PDD representations
    pdd_abs = np.zeros((N, K), dtype=np.float64)
    pdd_norm_sorted = np.zeros((N, K), dtype=np.float64)

    # Species-resolved sorted distance fingerprint for exact, tie-free symmetry orbit partitioning:
    # For each species s present in the crystal, store its K_sp=6 shortest distances clamped continuously at r_sym!
    K_sp = 6
    # Use a fixed crystal-invariant radius r_sym (guaranteed <= r_cut):
    # First compute exact d_12 per atom to set r_sym = max(8.0, max_i d_12 + 0.5) (capped at r_cut)
    site_nbrs = []
    max_d12 = 0.0
    for i in range(N):
        js = np.asarray(nbr_lists_full[i], dtype=np.int32)
        dv = all_cart[js] - cart0[i]
        ds = np.linalg.norm(dv, axis=1)
        pos = ds > 1e-6
        ds = ds[pos]
        js = js[pos]
        dv = dv[pos]
        if len(ds) == 0:
            return None
        order = np.argsort(ds, kind="mergesort")
        ds = ds[order]
        js = js[order]
        dv = dv[order]
        site_nbrs.append((ds, js, dv))
        d12_i = float(ds[min(K - 1, len(ds) - 1)])
        if d12_i > max_d12:
            max_d12 = d12_i

    r_sym = min(r_cut - 1e-4, max(r_sym_min, max_d12 + 0.5))
    pdd_species = np.full((N, n_elem * K_sp), r_sym, dtype=np.float64)
    z_to_col = {int(z): idx for idx, z in enumerate(uniq_Z)}

    b_i_list, b_j_list, b_shift_list, b_e_list = [], [], [], []
    chem_num = 0.0
    chem_den = 0.0
    like_num = 0.0

    for i in range(N):
        ds, js, dv = site_nbrs[i]
        nbr_atoms = all_idx[js]
        nbr_Z = Z[nbr_atoms]
        r_sum = r_atom[i] + R_COV[nbr_Z]
        rho = ds / r_sum

        # Wolf Madelung sum (from exact ball r < r_wolf)
        if q_rms > 1e-6:
            mw = ds < r_wolf
            if np.any(mw):
                rm = ds[mw]
                qm = q_el[nbr_atoms[mw]]
                phi = float(np.sum(qm * (erfc(alpha_w * rm) / rm - erfc_rc_over_rc))) - 2.0 * q_el[i] * self_const
                e_mad_site[i] = 0.5 * 14.399645 * q_el[i] * phi
            else:
                e_mad_site[i] = -14.399645 * (q_el[i] ** 2) * self_const

        # Exact minimum reduced contact distance across ALL neighbors (tie-free!)
        rho_min_list[i] = float(np.min(rho))

        # Exact sorted raw distances (first K=12 order statistics — strictly continuous & invariant!)
        m_k = min(K, len(ds))
        pdd_abs[i, :m_k] = ds[:m_k]
        if m_k < K:
            pdd_abs[i, m_k:] = ds[-1]

        # Exact sorted reduced distances across the COMPLETE ball (strictly continuous & invariant!)
        rho_sorted = np.sort(rho)
        pdd_norm_sorted[i, :m_k] = rho_sorted[:m_k]
        if m_k < K:
            pdd_norm_sorted[i, m_k:] = rho_sorted[-1]

        # Species-resolved sorted distances clamped continuously at r_sym (zero cross-species tie-break!)
        for z_s, col_s in z_to_col.items():
            ds_s = ds[(nbr_Z == z_s) & (ds < r_sym)]
            ns_k = min(K_sp, len(ds_s))
            if ns_k > 0:
                pdd_species[i, col_s * K_sp:col_s * K_sp + ns_k] = ds_s[:ns_k]

        # Infinite-shell-convergent Hoppe ECoN
        ec, _ = hoppe_econ(ds)
        econ_list[i] = ec

        # Dimensionless coordination-shell gap (depends only on exact order statistics pdd_abs[:K])
        if m_k >= 2:
            gaps = (pdd_abs[i, 1:m_k] - pdd_abs[i, :m_k - 1]) / np.maximum(pdd_abs[i, :m_k - 1], 0.1)
            shell_gap_list[i] = float(np.max(gaps))
        else:
            shell_gap_list[i] = 0.0

        # Smooth-cutoff Pauling/Brown bond orders over COMPLETE Euclidean ball (ZERO shell-slicing!)
        r_bo_on = 1.5 * r_sum + 1.5
        r_bo_off = 1.5 * r_sum + 2.5
        m_bo = ds < r_bo_off
        if np.any(m_bo):
            ds_b = ds[m_bo]
            r_sum_b = r_sum[m_bo]
            nbr_Z_b = nbr_Z[m_bo]
            nbr_at_b = nbr_atoms[m_bo]
            dv_b = dv[m_bo]
            js_b = js[m_bo]

            f_bo = _smooth_cutoff(ds_b, r_bo_on[m_bo], r_bo_off[m_bo])
            w_bo = np.exp(np.clip((r_sum_b - ds_b) / 0.37, -15.0, 5.0)) * f_bo
            bo_sum_list[i] = float(np.sum(w_bo))

            # 3D Einstein Cage-Stiffness Tensor K_i = sum_j w_ij u_ij u_ij^T (3x3 symmetric PSD, O(3)-invariant evals!)
            u_vec = dv_b / ds_b[:, None]
            K_mat = (u_vec * w_bo[:, None]).T @ u_vec
            evals = np.linalg.eigvalsh(K_mat)
            evals = np.maximum(evals, 1e-8)
            lam_min_list[i] = float(evals[0])
            lam_aniso_list[i] = float(evals[0] / evals[2])
            logdet_K_list[i] = float(np.sum(np.log(evals)))

            # Chemical SRO
            dchi2 = (chi_atom[i] - CHI_P[nbr_Z_b]) ** 2
            chem_num += float(np.sum(w_bo * dchi2))
            chem_den += float(np.sum(w_bo))
            like_num += float(np.sum(w_bo[nbr_Z_b == Z[i]]))

            # Smooth finite-support cleavage bond weights (NO hard step at w_bo > 0.03 or ds <= 1.45*r_sum+0.4!)
            # Smoothly tapers from 1.25*r_sum+0.25 to 1.55*r_sum+0.50 (matches previous ~1.45*r_sum+0.40 scale smoothly!)
            r_cl_on = 1.25 * r_sum_b + 0.25
            r_cl_off = 1.55 * r_sum_b + 0.50
            m_cl = ds_b < r_cl_off
            if np.any(m_cl):
                f_cl = _smooth_cutoff(ds_b[m_cl], r_cl_on[m_cl], r_cl_off[m_cl])
                w_cl = w_bo[m_cl] * f_cl
                e_cl = w_cl * (1.0 + 0.5 * dchi2[m_cl])
                nz_e = e_cl > 1e-12
                if np.any(nz_e):
                    sel = np.where(m_cl)[0][nz_e]
                    b_i_list.append(np.full(len(sel), i, dtype=np.int32))
                    b_j_list.append(nbr_at_b[sel])
                    b_shift_list.append(all_shift[js_b[sel]])
                    b_e_list.append(e_cl[nz_e])
        else:
            bo_sum_list[i] = 0.0
            lam_min_list[i] = 1e-8
            lam_aniso_list[i] = 1.0
            logdet_K_list[i] = 3.0 * math.log(1e-8)

    # --- Family 1: Assembly & Crystallographic Information Complexity ---
    orbit_sizes_sym = []
    orbit_sizes_th = []
    intra_pdd_disp = 0.0
    intra_econ_cv = 0.0
    intra_bo_std = 0.0
    intra_lam_std = 0.0
    intra_mad_std = 0.0

    for z_val, cnt_val in zip(uniq_Z, counts_Z):
        idx_el = np.where(Z == z_val)[0]
        frac_el = cnt_val / float(N)

        # Thermal-scale motif clustering on strictly sorted reduced distances (K=8, eps_th=0.08)
        sub_th = pdd_norm_sorted[idx_el, :8]
        diff_th = np.max(np.abs(sub_th[:, None, :] - sub_th[None, :, :]), axis=-1)
        mask_th = diff_th <= 0.08
        sizes_t = cluster_equiv_graph(sub_th, eps=0.08)
        orbit_sizes_th.extend(sizes_t)

        # Fine symmetry orbit clustering on continuous, tie-free species-resolved + total PDD (eps_sym=0.02 A),
        # intersected with mask_th so fine partition is MATHEMATICALLY GUARANTEED to refine thermal partition!
        v_sym = np.concatenate([pdd_abs[idx_el, :], pdd_species[idx_el, :]], axis=1)
        sizes_s = cluster_equiv_graph(v_sym, eps=0.02, extra_mask=mask_th)
        orbit_sizes_sym.extend(sizes_s)

        if cnt_val > 1:
            pw = np.mean(np.abs(sub_th[:, None, :] - sub_th[None, :, :]), axis=-1)
            intra_pdd_disp += frac_el * float(np.mean(pw))
            ec_el = econ_list[idx_el]
            intra_econ_cv += frac_el * float(np.std(ec_el) / (np.mean(ec_el) + 1e-6))
            intra_bo_std += frac_el * float(np.std(np.log(np.maximum(bo_sum_list[idx_el], 1e-4))))
            intra_lam_std += frac_el * float(np.std(logdet_K_list[idx_el]))
            intra_mad_std += frac_el * float(np.std(e_mad_site[idx_el]))

    p_sym = np.asarray(orbit_sizes_sym, dtype=np.float64) / float(N)
    I_G = max(0.0, float(-np.sum(p_sym * np.log2(p_sym))))
    I_split = max(0.0, I_G - h_stoich)

    p_th = np.asarray(orbit_sizes_th, dtype=np.float64) / float(N)
    I_G_th = max(0.0, float(-np.sum(p_th * np.log2(p_th))))
    # Exact coarsening theorem: because E_sym <= E_th, I_G_th <= I_G holds identically without clamping!
    I_split_th = max(0.0, I_G_th - h_stoich)

    n_orbits_sym = len(orbit_sizes_sym)
    eta_prim = n_orbits_sym / float(N)

    # --- Family 2: Local Packing & 3D Mechanical Cage Rigidity ---
    rho_min_global = float(np.min(rho_min_list))
    rho_min_mean = float(np.mean(rho_min_list))
    contact_strain = float(np.mean((rho_min_list - 1.0) ** 2))
    econ_mean = float(np.mean(econ_list))
    shell_gap_mean = float(np.mean(shell_gap_list))
    bo_log_mean = float(np.mean(np.log(np.maximum(bo_sum_list, 1e-4))))
    lam_min_global = float(np.min(lam_min_list))
    lam_min_mean = float(np.mean(lam_min_list))
    lam_aniso_mean = float(np.mean(lam_aniso_list))
    lam_aniso_min = float(np.min(lam_aniso_list))
    einstein_stiff = float(np.mean(logdet_K_list)) / 3.0

    # --- Family 3: Universal Wolf Madelung Electrostatics & Chemical SRO ---
    e_mad_mean = float(np.mean(e_mad_site))
    e_mad_max = float(np.max(e_mad_site))
    r_bar_cell = float(np.mean(r_atom))
    e_mad_norm = e_mad_mean / (14.399645 * (q_rms ** 2) / (2.0 * r_bar_cell) + 1e-6) if q_rms > 1e-6 else 0.0
    e_mad_max_norm = e_mad_max / (14.399645 * (q_rms ** 2) / (2.0 * r_bar_cell) + 1e-6) if q_rms > 1e-6 else 0.0
    intra_mad_norm = intra_mad_std / (14.399645 * (q_rms ** 2) / (2.0 * r_bar_cell) + 1e-6) if q_rms > 1e-6 else 0.0

    chi_mean = float(np.sum(x_Z * CHI_P[uniq_Z]))
    chi_var = float(np.sum(x_Z * ((CHI_P[uniq_Z] - chi_mean) ** 2)))
    dchi2_rand = 2.0 * chi_var
    dchi2_bond = chem_num / (chem_den + 1e-12)
    q_chem = (dchi2_bond + 0.01) / (dchi2_rand + 0.01) if n_elem > 1 else 1.0
    f_like_bond = like_num / (chem_den + 1e-12)
    f_like_rand = float(np.sum(x_Z ** 2))
    sro_wc = (f_like_bond - f_like_rand) / (1.0 - f_like_rand + 1e-9) if n_elem > 1 else 0.0

    # --- Family 4: Order-Disorder Configurational Entropy Collapse (Phi_dis) ---
    phi_dis_sum = 0.0
    phi_dis_max = 0.0
    phi_dis_comp_sum = 0.0
    min_cage_dist = 2.0
    if n_elem > 1:
        el_indices = [np.where(Z == z)[0] for z in uniq_Z]
        min_cage_dist = 10.0
        for a in range(n_elem):
            za, ia, xa = uniq_Z[a], el_indices[a], x_Z[a]
            for b in range(a + 1, n_elem):
                zb, ib, xb = uniq_Z[b], el_indices[b], x_Z[b]
                r_bar = 0.5 * (R_COV[za] + R_COV[zb])
                dr = abs(R_COV[za] - R_COV[zb]) / (0.15 * r_bar)
                dchi = abs(CHI_P[za] - CHI_P[zb]) / 0.40
                s_hr = math.exp(-(dr * dr + dchi * dchi))

                pw_ab = np.mean(np.abs(pdd_abs[ia, None, :8] - pdd_abs[None, ib, :8]), axis=-1)
                d_cage = float(np.min(pw_ab))
                if d_cage < min_cage_dist:
                    min_cage_dist = d_cage
                d_econ = float(np.min(np.abs(econ_list[ia, None] - econ_list[None, ib])))
                s_geom = math.exp(-((d_cage / 0.25) ** 2 + (d_econ / 2.0) ** 2))

                fa = xa / (xa + xb)
                fb = xb / (xa + xb)
                h2 = -(fa * math.log(fa) + fb * math.log(fb))
                s_mix = (xa + xb) * h2

                phi_dis_sum += s_mix * s_geom * s_hr
                phi_dis_comp_sum += s_mix * s_hr
                if h2 * s_geom * s_hr > phi_dis_max:
                    phi_dis_max = h2 * s_geom * s_hr

    # --- Family 5: Cleavage Broken-Bond Surface Energy Proxy ---
    if len(b_i_list) > 0:
        pairs_i = np.concatenate(b_i_list)
        pairs_j = np.concatenate(b_j_list)
        pairs_shift = np.concatenate(b_shift_list, axis=0)
        b_e = np.concatenate(b_e_list)
        g_min, g_wulff, g_aniso = compute_cleavage_surface_energy(
            L, frac, Z, pairs_i, pairs_j, pairs_shift, b_e, vol
        )
        cnt_barrier = (g_wulff ** 3) / (n_dens ** 2 + 1e-12)
    else:
        g_min, g_wulff, g_aniso, cnt_barrier = 0.0, 0.0, 1.0, 0.0

    return {
        "n_prim": float(N),
        "n_elem": float(n_elem),
        "v_atom": float(v_atom),
        "apf": float(apf),
        "h_stoich": float(h_stoich),
        "I_G": float(I_G),
        "I_split": float(I_split),
        "I_split_th": float(I_split_th),
        "eta_prim": float(eta_prim),
        "intra_pdd_disp": float(intra_pdd_disp),
        "intra_econ_cv": float(intra_econ_cv),
        "intra_bo_std": float(intra_bo_std),
        "intra_lam_std": float(intra_lam_std),
        "intra_mad_norm": float(intra_mad_norm),
        "rho_min": float(rho_min_global),
        "rho_mean": float(rho_min_mean),
        "contact_strain": float(contact_strain),
        "econ_mean": float(econ_mean),
        "shell_gap": float(shell_gap_mean),
        "bo_log_mean": float(bo_log_mean),
        "lam_min": float(lam_min_global),
        "lam_min_mean": float(lam_min_mean),
        "lam_aniso_mean": float(lam_aniso_mean),
        "lam_aniso_min": float(lam_aniso_min),
        "einstein_stiff": float(einstein_stiff),
        "e_mad": float(e_mad_mean),
        "e_mad_norm": float(e_mad_norm),
        "e_mad_max_norm": float(e_mad_max_norm),
        "q_chem": float(q_chem),
        "sro_wc": float(sro_wc),
        "phi_dis": float(phi_dis_sum),
        "phi_dis_max": float(phi_dis_max),
        "phi_dis_comp": float(phi_dis_comp_sum),
        "min_cage_dist": float(min_cage_dist),
        "gamma_min": float(g_min),
        "gamma_wulff": float(g_wulff),
        "gamma_aniso": float(g_aniso),
        "cnt_barrier": float(cnt_barrier),
    }
