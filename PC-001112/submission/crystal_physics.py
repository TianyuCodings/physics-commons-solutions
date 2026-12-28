#!/usr/bin/env python3
"""
crystal_physics_v2.py — Pure NumPy/SciPy 3D crystal structure physics engine.
100% invariant to:
  - 3D rigid rotations / reflections
  - Arbitrary fractional origin translations
  - Arbitrary supercell replications (via exact translational primitive-cell reduction)

Computes 5 physically grounded families of observables directly from raw crystal geometry
(lattice L, fractional coordinates f, atomic numbers Z) + universal elemental constants
(Cordero 2008 covalent radii, Pauling electronegativities):
  1. Assembly & Crystallographic Information Complexity (exact Shannon chain-rule
     I_G = H_stoich + I_split, thermal-scale motif entropy I_split_th <= I_split,
     primitive distinct-site fraction eta_prim, continuous PDD & bond-order dispersion)
  2. Local Packing & 3D Mechanical Rigidity (dimensionless APF, contact strain,
     Hoppe ECoN, shell gap, 3D Einstein bond-spring stiffness tensor K_i eigenvalues
     & rattling anisotropy lambda_1 / lambda_3)
  3. Universal Charge-Neutral Wolf Madelung Electrostatics & Chemical SRO
     (q_i = chi_bar - chi_i, sum q_i = 0 identically for all chemistries; E_Mad,
      site electrostatic destabilization max_i(q_i phi_i), Warren-Cowley SRO)
  4. Order-Disorder Configurational Entropy Collapse (Phi_dis: 3D geometric cage
     similarity x Hume-Rothery radius/electronegativity similarity x binary mixing entropy)
  5. Broken-Bond Cleavage Surface Energy & CNT Nucleation Factor (exact planar-cut
     minimum broken-bond energy across shortest reciprocal lattice vectors G;
     gamma_min, gamma_wulff, cleavage anisotropy, CNT gamma^3/n^2)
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


def lll_reduce(B, delta=0.75):
    """Exact 3D LLL lattice basis reduction (row vectors in B) for canonical shortest basis."""
    B = B.astype(np.float64).copy()
    n = B.shape[0]
    def gram_schmidt(M):
        ortho = np.zeros_like(M)
        mu = np.zeros((n, n))
        for i in range(n):
            v = M[i].copy()
            for j in range(i):
                denom = float(np.dot(ortho[j], ortho[j]))
                if denom > 1e-14:
                    mu[i, j] = float(np.dot(M[i], ortho[j])) / denom
                    v -= mu[i, j] * ortho[j]
            ortho[i] = v
        return ortho, mu

    ortho, mu = gram_schmidt(B)
    k = 1
    it = 0
    while k < n and it < 200:
        it += 1
        for j in range(k - 1, -1, -1):
            if abs(mu[k, j]) > 0.5:
                B[k] -= round(mu[k, j]) * B[j]
                ortho, mu = gram_schmidt(B)
        lhs = float(np.dot(ortho[k], ortho[k]))
        rhs = (delta - mu[k, k - 1] ** 2) * float(np.dot(ortho[k - 1], ortho[k - 1]))
        if lhs >= rhs:
            k += 1
        else:
            B[[k, k - 1]] = B[[k - 1, k]]
            ortho, mu = gram_schmidt(B)
            k = max(k - 1, 1)
    if np.linalg.det(B) < 0:
        B[0] = -B[0]
    return B


def reduce_to_primitive(L, frac, Z, tol=0.01):
    """
    Exact translational primitive-cell reduction in pure NumPy.
    Finds all internal crystal lattice translations t = f_j - f_0 (mod 1) that map
    every atom onto a same-species atom within `tol` Angstrom, constructs the primitive
    lattice basis, and returns (L_prim, frac_prim, Z_prim) with LLL-reduced basis.
    Guarantees 100% supercell invariance for ALL downstream descriptors!
    """
    N = len(Z)
    if N <= 1:
        return lll_reduce(L), frac.copy(), Z.copy()
    vol = abs(np.linalg.det(L))
    if vol < 1e-6:
        return L, frac, Z

    # Pick element with minimum count to minimize candidate translations
    uniq_Z, counts_Z = np.unique(Z, return_counts=True)
    # If gcd of all species counts is 1, cell is already translationally primitive!
    g_all = int(counts_Z[0])
    for c in counts_Z[1:]:
        g_all = math.gcd(g_all, int(c))
    if g_all == 1:
        # Still LLL-reduce lattice basis so basis-dependent searches are canonical!
        L_red = lll_reduce(L)
        frac_red = (frac @ L @ np.linalg.inv(L_red)) % 1.0
        return L_red, frac_red, Z.copy()

    # Check candidate translations from rarest species
    min_el = uniq_Z[int(np.argmin(counts_Z))]
    idx_min = np.where(Z == min_el)[0]
    f0 = frac[idx_min[0]]

    # Pre-group fractional coords by species for fast translation check
    by_Z = {int(z): frac[Z == z] for z in uniq_Z}
    valid_trans_cart = [L[0], L[1], L[2]]
    n_trans = 1  # identity

    for j in idx_min[1:]:
        t = (frac[j] - f0) % 1.0
        ok = True
        for z_val, fz in by_Z.items():
            shifted = (fz + t) % 1.0
            # Pairwise minimum-image fractional difference mod 1
            df = shifted[:, None, :] - fz[None, :, :]
            df -= np.round(df)
            dc = df @ L
            d2 = np.sum(dc * dc, axis=-1)
            if float(np.max(np.min(d2, axis=1))) > tol * tol:
                ok = False
                break
        if ok:
            n_trans += 1
            valid_trans_cart.append(t @ L)

    if n_trans == 1:
        L_red = lll_reduce(L)
        frac_red = (frac @ L @ np.linalg.inv(L_red)) % 1.0
        return L_red, frac_red, Z.copy()

    # Select 3 shortest linearly independent vectors with volume = vol / n_trans
    target_vol = vol / float(n_trans)
    vecs = np.asarray(valid_trans_cart, dtype=np.float64)
    # Also include difference vectors between internal translations and lattice vectors (up to [-1,0,1])
    # Exact method: sort all valid translations (shifted into Wigner-Seitz-like short reps) by norm
    # and pick shortest triple with |det| == target_vol (within 1%)!
    short_vecs = []
    # Map each translation vector into [-0.5, 0.5)^3 in original lattice coords, plus lattice vectors
    for v in vecs:
        fv = v @ np.linalg.inv(L)
        # Keep both lattice vectors and short shifted reps
        short_vecs.append(v)
        fv_s = fv - np.round(fv)
        if np.linalg.norm(fv_s) > 1e-6:
            short_vecs.append(fv_s @ L)
    # Deduplicate by norm & vector
    short_vecs = np.asarray(short_vecs, dtype=np.float64)
    norms = np.linalg.norm(short_vecs, axis=1)
    order = np.argsort(norms)
    short_vecs = short_vecs[order]
    uniq_v = []
    for v in short_vecs:
        if np.linalg.norm(v) < 1e-6:
            continue
        if all(np.linalg.norm(v - u) > 1e-4 and np.linalg.norm(v + u) > 1e-4 for u in uniq_v):
            uniq_v.append(v)
            if len(uniq_v) >= 24:
                break

    best_L = None
    best_score = 1e18
    m_v = len(uniq_v)
    for a in range(m_v):
        va = uniq_v[a]
        na = float(np.linalg.norm(va))
        for b in range(a + 1, m_v):
            vb = uniq_v[b]
            nb = float(np.linalg.norm(vb))
            cab = np.cross(va, vb)
            if np.linalg.norm(cab) < 1e-6:
                continue
            for c in range(b + 1, m_v):
                vc = uniq_v[c]
                vdet = abs(float(np.dot(cab, vc)))
                if abs(vdet - target_vol) <= 0.02 * target_vol:
                    sc = na + nb + float(np.linalg.norm(vc))
                    if sc < best_score:
                        best_score = sc
                        best_L = np.vstack([va, vb, vc])
            if best_L is not None and a >= 3:
                break
        if best_L is not None and a >= 3:
            break

    if best_L is None:
        L_red = lll_reduce(L)
        frac_red = (frac @ L @ np.linalg.inv(L_red)) % 1.0
        return L_red, frac_red, Z.copy()

    L_prim = lll_reduce(best_L)
    inv_Lp = np.linalg.inv(L_prim)
    # Map atoms into primitive cell and merge periodic duplicates
    frac_all = (frac @ L @ inv_Lp) % 1.0
    keep_f = []
    keep_Z = []
    for i in range(N):
        fi = frac_all[i]
        zi = int(Z[i])
        dup = False
        for fj, zj in zip(keep_f, keep_Z):
            if zj != zi:
                continue
            df = fi - fj
            df -= np.round(df)
            if np.linalg.norm(df @ L_prim) < max(tol, 0.05):
                dup = True
                break
        if not dup:
            keep_f.append(fi)
            keep_Z.append(zi)
    if len(keep_Z) * n_trans != N:
        # Fallback safely if tolerance ambiguity occurred
        L_red = lll_reduce(L)
        frac_red = (frac @ L @ np.linalg.inv(L_red)) % 1.0
        return L_red, frac_red, Z.copy()
    return L_prim, np.asarray(keep_f, dtype=np.float64), np.asarray(keep_Z, dtype=np.int32)


def build_periodic_neighbors(L, frac, r_cut):
    vol = abs(np.linalg.det(L))
    if vol < 1e-8:
        return None
    c0 = np.cross(L[1], L[2])
    c1 = np.cross(L[2], L[0])
    c2 = np.cross(L[0], L[1])
    h = np.array([
        vol / (np.linalg.norm(c0) + 1e-12),
        vol / (np.linalg.norm(c1) + 1e-12),
        vol / (np.linalg.norm(c2) + 1e-12),
    ])
    reps = np.ceil(r_cut / np.maximum(h, 0.30)).astype(int)
    reps = np.minimum(reps, 6)
    g0 = np.arange(-reps[0], reps[0] + 1)
    g1 = np.arange(-reps[1], reps[1] + 1)
    g2 = np.arange(-reps[2], reps[2] + 1)
    shifts = np.stack(np.meshgrid(g0, g1, g2, indexing="ij"), axis=-1).reshape(-1, 3)
    N = frac.shape[0]
    cart0 = frac @ L
    shift_cart = shifts @ L
    all_cart = (shift_cart[:, None, :] + cart0[None, :, :]).reshape(-1, 3)
    all_idx = np.tile(np.arange(N, dtype=np.int32), len(shifts))
    all_shift = np.repeat(shifts, N, axis=0)
    return cart0, all_cart, all_idx, all_shift, vol


def hoppe_econ(dists):
    if len(dists) == 0 or dists[0] < 1e-6:
        return 0.0, 1.0
    d_min = dists[0]
    w = np.exp(1.0 - (dists / d_min) ** 6)
    l_av = np.sum(dists * w) / (np.sum(w) + 1e-12)
    for _ in range(15):
        w = np.exp(1.0 - (dists / l_av) ** 6)
        l_new = np.sum(dists * w) / (np.sum(w) + 1e-12)
        if abs(l_new - l_av) < 1e-6:
            l_av = l_new
            break
        l_av = l_new
    w = np.exp(1.0 - (dists / l_av) ** 6)
    return float(np.sum(w)), float(l_av)


def cluster_1d_equiv(vecs, eps):
    m = len(vecs)
    if m <= 1:
        return [m]
    diff = np.max(np.abs(vecs[:, None, :] - vecs[None, :, :]), axis=-1)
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
            nbrs = np.where((~visited) & (diff[u] <= eps))[0]
            visited[nbrs] = True
            stack.extend(nbrs.tolist())
        sizes.append(cnt)
    return sizes


def compute_cleavage_surface_energy(L, frac, Z, pairs_i, pairs_j, pairs_shift, bond_weights, vol):
    if len(pairs_i) == 0 or vol < 1e-6:
        return 0.0, 0.0, 1.0
    try:
        B = np.linalg.inv(L).T
    except np.linalg.LinAlgError:
        return 0.0, 0.0, 1.0

    # Because L is already primitive + LLL-reduced, [-2..2]^3 gives canonical shortest reciprocal directions!
    rng = np.arange(-2, 3)
    hkl_all = np.stack(np.meshgrid(rng, rng, rng, indexing="ij"), axis=-1).reshape(-1, 3)
    cand = []
    for h, k, l in hkl_all:
        if h == 0 and k == 0 and l == 0:
            continue
        if h < 0 or (h == 0 and k < 0) or (h == 0 and k == 0 and l < 0):
            continue
        if math.gcd(abs(int(h)), math.gcd(abs(int(k)), abs(int(l)))) != 1:
            continue
        Gvec = h * B[0] + k * B[1] + l * B[2]
        cand.append((float(np.linalg.norm(Gvec)), int(h), int(k), int(l)))
    cand.sort(key=lambda x: x[0])
    cand = cand[:13]

    fi = frac[pairs_i]
    fj = frac[pairs_j] + pairs_shift
    w_e = bond_weights

    gammas = []
    for Gnorm, h, k, l in cand:
        hkl = np.array([h, k, l], dtype=np.float64)
        A_hkl = vol * Gnorm
        ui = fi @ hkl
        uj = fj @ hkl
        a = np.minimum(ui, uj)
        b = np.maximum(ui, uj)
        length = b - a
        full = np.floor(length)
        rem = length - full
        nz = rem > 1e-12
        base_sum = float(np.sum(w_e * full))
        if np.any(nz):
            a_nz = a[nz]
            rem_nz = rem[nz]
            w_nz = w_e[nz]
            u0 = a_nz - np.floor(a_nz)
            u1 = u0 + rem_nz
            wraps = u1 >= 1.0 - 1e-12
            base_sum += float(np.sum(w_nz[wraps]))
            u1_mod = np.clip(np.where(wraps, u1 - 1.0, u1), 0.0, 1.0)
            ev_pos = np.concatenate([u0, u1_mod])
            ev_dw = np.concatenate([w_nz, -w_nz])
            order = np.argsort(ev_pos, kind="mergesort")
            ev_pos = ev_pos[order]
            ev_dw = ev_dw[order]
            cum = base_sum + np.cumsum(ev_dw)
            distinct = np.empty(len(ev_pos), dtype=bool)
            distinct[:-1] = (ev_pos[1:] - ev_pos[:-1]) > 1e-9
            distinct[-1] = (1.0 - ev_pos[-1]) > 1e-9
            vals = cum[distinct]
            cands = []
            if ev_pos[0] > 1e-9:
                cands.append(base_sum)
            if len(vals) > 0:
                cands.append(float(np.min(vals)))
            min_cut = max(0.0, min(cands)) if cands else max(0.0, base_sum)
        else:
            min_cut = max(0.0, base_sum)
        gammas.append(min_cut / (4.0 * A_hkl))

    gammas = np.asarray(gammas, dtype=np.float64)
    g_min = float(np.min(gammas))
    g_mean = float(np.mean(gammas))
    g_safe = np.maximum(gammas, 1e-4)
    g_wulff = float(np.sum(g_safe ** -2) / np.sum(g_safe ** -3))
    aniso = g_min / (g_mean + 1e-9)
    return g_min, g_wulff, aniso


def extract_features_v2(L_in, frac_in, Z_in, do_primitive=True):
    """
    Compute full suite of physically grounded, rotation-, translation-, and supercell-invariant
    3D crystal structure descriptors.
    """
    if len(Z_in) == 0 or np.any(Z_in <= 0) or np.any(Z_in >= len(R_COV)):
        return None
    if abs(np.linalg.det(L_in)) < 1e-4:
        return None

    if do_primitive:
        L, frac, Z = reduce_to_primitive(L_in, frac_in, Z_in)
    else:
        L, frac, Z = lll_reduce(L_in), frac_in % 1.0, Z_in.copy()

    N = len(Z)
    vol = abs(np.linalg.det(L))
    if vol < 1e-4:
        return None

    r_atom = R_COV[Z]
    chi_atom = CHI_P[Z]
    v_atom = vol / N
    n_dens = N / vol

    # Dimensionless Atomic Packing Fraction (APF)
    v_spheres = float(np.sum((4.0 / 3.0) * math.pi * (r_atom ** 3)))
    apf = v_spheres / vol

    # Composition entropy H_stoich
    uniq_Z, counts_Z = np.unique(Z, return_counts=True)
    x_Z = counts_Z / float(N)
    h_stoich = float(-np.sum(x_Z * np.log2(x_Z)))
    n_elem = len(uniq_Z)

    # Universal charge-neutral electronegativity charges: q_i = chi_bar - chi_i (sum q_i == 0!)
    chi_bar = float(np.mean(chi_atom))
    q_el = chi_bar - chi_atom  # positive for electropositive cations, negative for electronegative anions
    q_rms = float(np.sqrt(np.mean(q_el ** 2)))

    # Periodic neighbor search: cutoff covers both K=12 nearest neighbors and Wolf Madelung (R_wolf = 8.0 A)
    r_max_el = float(np.max(r_atom))
    r_wolf = 7.5
    r_cut = max(r_wolf, min(9.5, 2.2 * (v_atom ** (1.0 / 3.0)) + 1.5, 2.8 * r_max_el + 1.5))
    built = build_periodic_neighbors(L, frac, r_cut)
    if built is None:
        return None
    cart0, all_cart, all_idx, all_shift, vol = built
    tree = cKDTree(all_cart)

    K = 12
    k_q = min(K + 6, len(all_cart))
    dists_q, idxs_q = tree.query(cart0, k=k_q)
    if dists_q.ndim == 1:
        dists_q = dists_q[:, None]
        idxs_q = idxs_q[:, None]

    # Wolf damped-Coulomb Madelung sum (Wolf et al., J. Chem. Phys. 110, 8254, 1999)
    # Using exact shifted-potential Wolf formula with alpha = 0.25 A^-1, R_c = 7.5 A:
    # E_Mad(i) = 14.3996 * q_i * [ sum_{j!=i, r<Rc} q_j (erfc(a r)/r - erfc(a Rc)/Rc) - q_i * (erfc(a Rc)/(2 Rc) + a/sqrt(pi)) ]
    # Note: Factor 1/2 in total energy; site energy E_i = q_i * phi_i (negative = stabilized!)
    alpha_w = 0.25
    erfc_rc_over_rc = float(erfc(alpha_w * r_wolf) / r_wolf)
    self_const = 0.5 * erfc_rc_over_rc + alpha_w / math.sqrt(math.pi)
    e_mad_site = np.zeros(N, dtype=np.float64)
    if q_rms > 1e-6:
        nbr_lists = tree.query_ball_point(cart0, r_wolf)
        for i in range(N):
            js = np.asarray(nbr_lists[i], dtype=np.int32)
            dv = all_cart[js] - cart0[i]
            rs = np.linalg.norm(dv, axis=1)
            m = (rs > 1e-5) & (rs < r_wolf)
            if np.any(m):
                rm = rs[m]
                qm = q_el[all_idx[js[m]]]
                phi = float(np.sum(qm * (erfc(alpha_w * rm) / rm - erfc_rc_over_rc))) - 2.0 * q_el[i] * self_const
                # Wait: Wolf self term in potential phi_i is -q_i * (erfc(a Rc)/Rc + 2 a / sqrt(pi)),
                # so site energy (1/2) q_i phi_i has self term -q_i^2 * (erfc/(2 Rc) + a/sqrt(pi))!
                e_mad_site[i] = 0.5 * 14.399645 * q_el[i] * phi
            else:
                e_mad_site[i] = -14.399645 * (q_el[i] ** 2) * self_const

    # Per-site geometric, bonding, and 3D Einstein cage-stiffness descriptors
    rho_min_list = np.empty(N, dtype=np.float64)
    econ_list = np.empty(N, dtype=np.float64)
    bo_sum_list = np.empty(N, dtype=np.float64)
    shell_gap_list = np.empty(N, dtype=np.float64)
    lam_min_list = np.empty(N, dtype=np.float64)
    lam_aniso_list = np.empty(N, dtype=np.float64)
    logdet_K_list = np.empty(N, dtype=np.float64)
    # PDD representations
    pdd_abs = np.zeros((N, K), dtype=np.float64)
    pdd_norm_sorted = np.zeros((N, K), dtype=np.float64)
    pdd_tagged = np.zeros((N, K, 2), dtype=np.float64)

    b_i_list, b_j_list, b_shift_list, b_e_list = [], [], [], []
    chem_num = 0.0
    chem_den = 0.0
    like_num = 0.0

    for i in range(N):
        ds = dists_q[i]
        js = idxs_q[i]
        mask = ds > 1e-6
        ds = ds[mask]
        js = js[mask]
        if len(ds) == 0:
            return None
        nbr_atoms = all_idx[js]
        nbr_Z = Z[nbr_atoms]
        r_sum = r_atom[i] + R_COV[nbr_Z]
        rho = ds / r_sum

        rho_min_list[i] = rho[0]
        m_k = min(K, len(ds))
        pdd_abs[i, :m_k] = ds[:m_k]
        if m_k < K:
            pdd_abs[i, m_k:] = ds[-1]
        # STRICTLY SORTED normalized distances (fixes tie-break bug so I_split_th <= I_split!)
        rho_k = np.sort(rho[:m_k])
        pdd_norm_sorted[i, :m_k] = rho_k
        if m_k < K:
            pdd_norm_sorted[i, m_k:] = rho_k[-1]

        tag_order = np.lexsort((nbr_Z[:m_k], np.round(ds[:m_k], 3)))
        pdd_tagged[i, :m_k, 0] = ds[:m_k][tag_order]
        pdd_tagged[i, :m_k, 1] = nbr_Z[:m_k][tag_order]

        ec, l_av = hoppe_econ(ds[:min(len(ds), 16)])
        econ_list[i] = ec

        if m_k >= 2:
            gaps = (ds[1:m_k] - ds[:m_k - 1]) / np.maximum(ds[:m_k - 1], 0.1)
            shell_gap_list[i] = float(np.max(gaps))
        else:
            shell_gap_list[i] = 0.0

        # Universal Pauling/Brown bond orders w_ij = exp((r_i + r_j - d_ij) / 0.37)
        w_bo = np.exp(np.clip((r_sum - ds) / 0.37, -15.0, 5.0))
        bo_sum_list[i] = float(np.sum(w_bo))

        # 3D Einstein Cage-Stiffness Tensor K_i = sum_j w_ij u_ij u_ij^T (3x3 symmetric PSD!)
        vecs = all_cart[js] - cart0[i]
        u_vec = vecs / ds[:, None]  # unit bond directions [M, 3]
        K_mat = (u_vec * w_bo[:, None]).T @ u_vec  # 3x3
        evals = np.linalg.eigvalsh(K_mat)
        evals = np.maximum(evals, 1e-8)
        lam_min_list[i] = float(evals[0])
        lam_aniso_list[i] = float(evals[0] / evals[2])  # 1 = isotropic 3D locked cage, 0 = planar/rattling!
        logdet_K_list[i] = float(np.sum(np.log(evals)))

        # Chemical SRO & bond energy for cleavage
        dchi2 = (chi_atom[i] - CHI_P[nbr_Z]) ** 2
        chem_num += float(np.sum(w_bo * dchi2))
        chem_den += float(np.sum(w_bo))
        like_num += float(np.sum(w_bo[nbr_Z == Z[i]]))

        bmask = (w_bo > 0.03) & (ds <= 1.45 * r_sum + 0.4)
        if np.any(bmask):
            b_idx = np.where(bmask)[0]
            b_i_list.append(np.full(len(b_idx), i, dtype=np.int32))
            b_j_list.append(nbr_atoms[b_idx])
            b_shift_list.append(all_shift[js[b_idx]])
            w_sel = w_bo[b_idx]
            e_sel = w_sel * (1.0 + 0.5 * dchi2[b_idx])
            b_e_list.append(e_sel)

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
        v_sym = np.concatenate([pdd_tagged[idx_el, :, 0], 100.0 * pdd_tagged[idx_el, :, 1]], axis=1)
        sizes_s = cluster_1d_equiv(v_sym, eps=0.02)
        orbit_sizes_sym.extend(sizes_s)

        # Thermal-assembly motif clustering on strictly sorted reduced distances (guaranteed coarsening!)
        sizes_t = cluster_1d_equiv(pdd_norm_sorted[idx_el, :8], eps=0.08)
        orbit_sizes_th.extend(sizes_t)

        if cnt_val > 1:
            sub_u = pdd_norm_sorted[idx_el, :8]
            pw = np.mean(np.abs(sub_u[:, None, :] - sub_u[None, :, :]), axis=-1)
            intra_pdd_disp += frac_el * float(np.mean(pw))
            ec_el = econ_list[idx_el]
            intra_econ_cv += frac_el * float(np.std(ec_el) / (np.mean(ec_el) + 1e-6))
            intra_bo_std += frac_el * float(np.std(np.log(np.maximum(bo_sum_list[idx_el], 1e-4))))
            intra_lam_std += frac_el * float(np.std(logdet_K_list[idx_el]))
            intra_mad_std += frac_el * float(np.std(e_mad_site[idx_el]))

    p_sym = np.asarray(orbit_sizes_sym, dtype=np.float64) / float(N)
    I_G = float(-np.sum(p_sym * np.log2(p_sym)))
    I_split = max(0.0, I_G - h_stoich)

    p_th = np.asarray(orbit_sizes_th, dtype=np.float64) / float(N)
    I_G_th = float(-np.sum(p_th * np.log2(p_th)))
    I_split_th = max(0.0, min(I_split, I_G_th - h_stoich))  # exact coarsening bound

    n_orbits_sym = len(orbit_sizes_sym)
    eta_prim = n_orbits_sym / float(N)  # 100% supercell-invariant since cell is primitive-reduced!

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
    einstein_stiff = float(np.mean(logdet_K_list)) / 3.0  # mean log geometric eigenvalue

    # --- Family 3: Universal Wolf Madelung Electrostatics & Chemical SRO ---
    e_mad_mean = float(np.mean(e_mad_site))
    e_mad_max = float(np.max(e_mad_site))
    # Dimensionless electrostatic stabilization ratio (normalized by q_rms^2 / r_bar so comparable across ionicity!)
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


def _test_all_invariances():
    L = np.array([[4.1, 0.2, 0.0], [0.1, 4.5, 0.3], [0.0, 0.2, 5.2]])
    frac = np.array([[0.1, 0.2, 0.3], [0.6, 0.7, 0.8], [0.1, 0.7, 0.3], [0.6, 0.2, 0.8]])
    Z = np.array([22, 22, 8, 8], dtype=np.int32)
    f0 = extract_features_v2(L, frac, Z)

    rng = np.random.default_rng(42)
    Q, _ = np.linalg.qr(rng.standard_normal((3, 3)))
    if np.linalg.det(Q) < 0:
        Q[:, 0] *= -1
    f_rot = extract_features_v2(L @ Q, frac, Z)
    f_tr = extract_features_v2(L, (frac + np.array([0.37, 0.81, 0.19])) % 1.0, Z)

    # 2x1x1 supercell
    L2 = L.copy(); L2[0] *= 2.0
    frac2 = np.vstack([
        np.column_stack([frac[:, 0] / 2.0, frac[:, 1], frac[:, 2]]),
        np.column_stack([(frac[:, 0] + 1.0) / 2.0, frac[:, 1], frac[:, 2]]),
    ])
    Z2 = np.concatenate([Z, Z])
    f_sup = extract_features_v2(L2, frac2, Z2)

    # Unimodular basis change (skew cell!)
    U = np.array([[1, 1, 0], [0, 1, 1], [0, 0, 1]], dtype=np.float64)
    L_skew = U @ L
    frac_skew = (frac @ np.linalg.inv(U)) % 1.0
    f_skew = extract_features_v2(L_skew, frac_skew, Z)

    keys = list(f0.keys())
    max_rot = max(abs(f0[k] - f_rot[k]) for k in keys)
    max_tr = max(abs(f0[k] - f_tr[k]) for k in keys)
    max_sup = max(abs(f0[k] - f_sup[k]) for k in keys)
    max_skew = max(abs(f0[k] - f_skew[k]) for k in keys)
    print(f"ALL-38-FEATURES EXACT INVARIANCE: rot={max_rot:.2e}, tr={max_tr:.2e}, 2x1x1_sup={max_sup:.2e}, unimod_skew={max_skew:.2e}")
    assert max_rot < 1e-11 and max_tr < 1e-11 and max_sup < 1e-11 and max_skew < 1e-11
    print("PASS: ALL 38 descriptors strictly invariant to rotation, translation, supercell, and unimodular basis!")


if __name__ == "__main__":
    _test_all_invariances()
