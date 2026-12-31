#!/usr/bin/env python3
"""
Verification & Reproducibility Suite for Physics Commons Problem PC-007312 (Revision 1):
"Largest pressure a real graphene or h-BN nanocapsule can hold"

Dependencies: Python 3 standard library + numpy + scipy only (no network, < 300 s wall time).
Reproduces every calculation, table, knockdown factor, error bar, and cross-check in SOLUTION.md:
  1. Exact diagnosis of Xu et al. (2025, arXiv:2511.17868) 4x sphere / ~6.5x tube errors
     & finite-strain nonlinear elasticity + K-point Kekule phonon instability (1311.1497, 1107.1453).
  2. Live 3D atomistic hydrostatic enthalpy minimization (H = E - P*V) with verified analytical
     gradients (< 1e-7 vs central FD) on:
       - Icosahedral carbon fullerenes (C60..C960) across Tersoff-LB2010, Tersoff-1988, Brenner-1990
       - Octahedral stoichiometric h-BN cages (B12N12..B300N300) with Kinaci-Tersoff (1208.3607)
       - Stone-Wales (5-7-7-5) defect embedded on a C540 facet
       - Concentric 3D multi-shell carbon onions C240@C540 & C240@C540@C960 (+ continuum cross-check)
       - Pressurized armchair & zigzag SWCNTs under exact 2:1 capped-cylinder loading
       - Direct 3D concentric-shell registry & incommensurate AA open-channel fraction (C240@C540, C540@C960)
  3. Vectorized coupled N-shell (N = 1..10, r1 = 1..10 nm) nonlinear solver with Monte Carlo
     uncertainty propagation (M = 500 draws) across graphene & h-BN, spheres & tubes, seamless &
     5-7 seamed capsules, cleanly separating three physical regimes (addressing Reviewer Request 1):
       - Regime A: Reversible sp2 vdW ceiling P_rev (p_gap1 <= p_sp3_crit; 1009.4035, 0603223)
       - Regime B: Modeled post-cross-linking initially-sp2 wall bracket [P_xlk_deg, P_xlk_stiff]
         combining two-phase sp2->sp3 volume-collapse EOS (1109.1158, 1204.2188, 1902.01570) and
         partial-sp3 notch weakening (2512.15805), audited directly against the old vdW extrapolation
       - Regime C: Pre-compacted monolithic thick-walled sp3 diamond/w-BN Lame ceilings (Rankine
         cleavage & von Mises ideal shear; Telling 2000, Roundy & Cohen 2001, He 2012) including
         all Xu et al. (2511.17868) Table II geometries
       - Plus layer-number-dependent sp2->sp3 onset sensitivity (Ke et al. 1902.01570), inner-wall
         H2 hydrogenation check, and Sun 2008 / Sun 2006 / Zeng 2022 experimental benchmarks.
  4. High-pressure guest EOS (He: 1509.04401; H2: 0210378 + 1010.3392), He thermal+WKB tunneling
     impermeability, exact closed-form thermal ripple RMS slope (corrected 1/(4*pi*kappa) prefactor
     + vdW elastic foundation Kw = m_k * C33 / d0), monolayer (N = 1) H2 holding-time crossover, AND
     quantitative N >= 2 incommensurate concentric-shell H2 holding times tau_50% & retained
     pressures P(r1, N, t_hold) via the exact site-blocking Langmuir-gallery series-resistance
     master equation anchored to Tong et al. (2603.29342), Sun et al. (2303.08001), and Xiong et al.
     (2305.03628) (addressing Reviewer Request 2).
  5. Master programmatic assertions verifying every revised headline number and narrowed claim.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import time
import numpy as np
from scipy.optimize import minimize, minimize_scalar, brentq
from scipy.integrate import cumulative_trapezoid, quad

# Physical constants (CODATA 2018)
EV_A2_TO_NM = 16.02176634          # 1 eV/A^2 = 16.02176634 N/m = 16.02176634 GPa*nm
EV_A3_TO_GPA = 160.2176634         # 1 eV/A^3 = 160.2176634 GPa
GPA_TO_EV_A3 = 1.0 / EV_A3_TO_GPA
KB_EV = 8.617333262e-5             # eV / K
KB_J = 1.380649e-23                # J / K
HBAR_J_S = 1.054571817e-34         # J * s
EV_TO_J = 1.602176634e-19
AMU_TO_KG = 1.6605390666e-27
A0_ANG = 0.5291772109              # Bohr radius (A)
NA_AVOG = 6.02214076e23
T_ROOM = 300.0                     # K
SEC_PER_HR = 3600.0
SEC_PER_DAY = 86400.0
SEC_PER_YR = 365.25 * 86400.0      # 3.15576e7 s


# =====================================================================
# SECTION 1: Continuum Finite-Strain Elasticity & Xu et al. Diagnosis
# =====================================================================
def fit_biax_quartic(k1, eps_K, sig_K, eps_el, sig_el):
    """Unique 4th-order PK2 (= equibiaxial Cauchy) polynomial
    sigma(eta) = k1*eta + k2*eta^2 + k3*eta^3 + k4*eta^4 (eta = eps + 0.5*eps^2)
    anchored to linear modulus k1, K-soft point (eps_K, sig_K), and elastic peak (eps_el, sig_el)."""
    eta_K = eps_K + 0.5 * eps_K**2
    eta_el = eps_el + 0.5 * eps_el**2
    A = np.array([
        [eta_K**2,  eta_K**3,  eta_K**4],
        [eta_el**2, eta_el**3, eta_el**4],
        [2.0 * eta_el, 3.0 * eta_el**2, 4.0 * eta_el**3],
    ])
    b = np.array([sig_K - k1 * eta_K, sig_el - k1 * eta_el, -k1])
    k2, k3, k4 = np.linalg.solve(A, b)
    return np.array([k1, k2, k3, k4])


# Published DFT & experimental constitutive parameters
MAT_GRAPHENE = dict(
    name="Graphene",
    d0=0.3354,                        # nm (Lebedeva 1708.01504 Table 2, 300 K)
    d_sp3=0.215,                      # nm (Z-carbon/diamond collapse ~35.6%, Amsler 1109.1158)
    C33=37.3,                         # GPa (37.3 +/- 2.0, Lebedeva 1708.01504 Table 2)
    C33_sp3=900.0,                    # GPa (diamane/Z-carbon/diamond C11~1076, 1109.1158, 2512.15805)
    K2_LD=130.0,                      # Zaiser & Chartier 1009.4035 (Lynch-Drickamer 1966)
    p_sp3_crit=14.0,                  # GPa (12-16 GPa, Guo 2004 in 1009.4035)
    sig_TS_mono=95.0,                 # GPa (diamond ideal <111> cleavage, Telling 2000 / Roundy 2001)
    tau_id_mono=93.0,                 # GPa (diamond ideal {111}<112> shear, Roundy & Cohen 2001)
    Y2D=345.0,                        # N/m (Peng 1107.1448 / Lebedeva 1902.04855)
    nu=0.17,
    k1_biax=413.3,                    # N/m (Y2D/(1-nu), Peng 1107.1448)
    eps_K=0.206 / np.sqrt(2.0),       # 0.14566 (Isaacs & Marianetti 1311.1497)
    sig_K=(125.9 / np.sqrt(2.0)) * 0.335,   # 29.824 N/m (1311.1497, d0=3.35 A Footnote [20])
    eps_el=0.297 / np.sqrt(2.0),      # 0.21001
    sig_el=(135.0 / np.sqrt(2.0)) * 0.335,  # 31.979 N/m
    sig_tube_pk=34.0,                 # N/m (2:1 capped cylinder armchair-limited, 1006.0594/1107.1448)
    eps_tube_pk=0.180,
)
MAT_GRAPHENE["k_biax"] = fit_biax_quartic(
    MAT_GRAPHENE["k1_biax"], MAT_GRAPHENE["eps_K"], MAT_GRAPHENE["sig_K"],
    MAT_GRAPHENE["eps_el"], MAT_GRAPHENE["sig_el"],
)

MAT_HBN = dict(
    name="h-BN",
    d0=0.3330,                        # nm (Lebedeva 1708.01504 Table 6, 300 K)
    d_sp3=0.211,                      # nm (w-BN c/2 = 2.113 A, He et al. 1204.2188 Table I)
    C33=29.5,                         # GPa (29.5 +/- 2.5, Lebedeva 1708.01504 Table 6)
    C33_sp3=780.0,                    # GPa (c-BN/w-BN C11 = 780-820 GPa, He et al. 1204.2188)
    K2_LD=130.0,
    p_sp3_crit=12.5,                  # GPa (12 GPa BN-MWNT / 13 GPa h-BN->w-BN, Saha 0603223)
    sig_TS_mono=66.0,                 # GPa (c-BN/w-BN ideal cleavage, Roundy & Cohen 2001)
    tau_id_mono=62.0,                 # GPa (c-BN/w-BN ideal shear, Roundy & Cohen 2001)
    Y2D=279.2,                        # N/m (Peng 1107.1453 Table I)
    nu=0.2176,
    k1_biax=293.1 + 63.76,            # 356.86 N/m (Peng 1107.1453 Table I)
    eps_K=0.231 / np.sqrt(2.0),       # 0.16334 (Isaacs & Marianetti 1311.1497)
    sig_K=(114.1 / np.sqrt(2.0)) * 0.333,   # 26.867 N/m (1311.1497, d0=3.33 A Footnote [20])
    eps_el=0.311 / np.sqrt(2.0),      # 0.21991
    sig_el=(118.2 / np.sqrt(2.0)) * 0.333,  # 27.832 N/m
    sig_tube_pk=28.0,                 # N/m (Peng 1107.1453 armchair-limited 2:1)
    eps_tube_pk=0.180,
)
MAT_HBN["k_biax"] = fit_biax_quartic(
    MAT_HBN["k1_biax"], MAT_HBN["eps_K"], MAT_HBN["sig_K"],
    MAT_HBN["eps_el"], MAT_HBN["sig_el"],
)

# Fully hydrogenated graphene (graphane, Isaacs 1311.1497 Fig. 1c & Footnote [20], d0 = 3.35 A)
MAT_GRAPHANE_SIG_EL = (88.0 / np.sqrt(2.0)) * 0.335   # 20.845 N/m
MAT_GRAPHANE_EPS_EL = 0.297 / np.sqrt(2.0)            # 0.21001
MAT_GRAPHANE_K1 = 262.0                               # N/m


def sigma_biax(eps, mat):
    eta = eps + 0.5 * eps * eps
    k = mat["k_biax"]
    return eta * (k[0] + eta * (k[1] + eta * (k[2] + eta * k[3])))


def sigma_hoop_tube(eps_th, mat):
    E21 = mat["Y2D"] / (1.0 - 0.5 * mat["nu"])
    ep, sp = mat["eps_tube_pk"], mat["sig_tube_pk"]
    a2 = (3.0 * sp - 2.0 * E21 * ep) / (ep * ep)
    a3 = (E21 * ep - 2.0 * sp) / (ep * ep * ep)
    return eps_th * (E21 + eps_th * (a2 + eps_th * a3))


def run_section1_continuum():
    print("=" * 88)
    print("SECTION 1: Xu et al. (2511.17868) Error Diagnosis & Perfect-Shell Finite-Strain Limits")
    print("=" * 88)
    out = {}
    for name, a0, b0, dE_da_tot, dE_db_tot in [
        ("Graphene", 2.46, 4.25, 20.95, 12.09),
        ("h-BN",     2.51, 4.35, 18.93, 10.97),
    ]:
        P_xu_r0 = 2.0 * (dE_da_tot / b0 + dE_db_tot / a0) * EV_A2_TO_NM
        sig_imp = 0.5 * (0.5 * dE_da_tot / b0 + 0.5 * dE_db_tot / a0) * EV_A2_TO_NM
        P_corr_r0 = 2.0 * sig_imp
        k1 = (2.0 * np.pi * b0 + a0) / (2.0 * np.pi * b0 * b0)
        k2 = (2.0 * np.pi * b0 + a0) / (np.pi * a0 * b0)
        P_xu_tube = (k1 * dE_da_tot + k2 * dE_db_tot) * EV_A2_TO_NM
        print(f"  {name:8s} sphere: Xu Eq.(16) = {P_xu_r0:6.2f}/r0 | Exact 1/4 = {P_corr_r0:6.2f}/r0 "
              f"(implied sig = {sig_imp:5.2f} N/m) | Xu Eq.(11) tube = {P_xu_tube:6.2f}/r0")
        out[f"xu_sph_{name}"] = P_xu_r0
        out[f"corr_sph_{name}"] = P_corr_r0
        out[f"xu_tube_{name}"] = P_xu_tube

    print("\n  Exact Perfect-Shell Monolayer (N=1) Limits (GPa*nm, r0 = undeformed radius):")
    for mat, P_naive_sph, P_naive_tube in [
        (MAT_GRAPHENE, 80.0, 40.0),
        (MAT_HBN,      70.0, 35.0),
    ]:
        res_b = minimize_scalar(lambda e: -2.0 * sigma_biax(e, mat) / (1.0 + e),
                                bounds=(0.05, mat["eps_el"]), method="bounded")
        eps_bal, P_bal_r0 = res_b.x, -res_b.fun
        P_K_r0 = 2.0 * sigma_biax(mat["eps_K"], mat) / (1.0 + mat["eps_K"])
        res_t = minimize_scalar(lambda e: -sigma_hoop_tube(e, mat) / (1.0 + e),
                                bounds=(0.02, mat["eps_tube_pk"]), method="bounded")
        eps_tbal, P_tbal_r0 = res_t.x, -res_t.fun
        print(f"  {mat['name']:8s} sphere: K-soft eps={mat['eps_K']:.4f}, P_K*r0={P_K_r0:5.2f} "
              f"({P_K_r0/P_naive_sph:.3f} of {P_naive_sph:.0f}/r0) < Balloon eps={eps_bal:.4f}, P_bal*r0={P_bal_r0:5.2f}")
        print(f"  {mat['name']:8s} tube  : 2:1 balloon eps={eps_tbal:.4f}, P_bal*r0={P_tbal_r0:5.2f} "
              f"({P_tbal_r0/P_naive_tube:.3f} of {P_naive_tube:.0f}/r0)")
        out[f"P_perf_sph_{mat['name']}"] = P_K_r0
        out[f"P_bal_sph_{mat['name']}"] = P_bal_r0
        out[f"eps_bal_sph_{mat['name']}"] = eps_bal
        out[f"P_perf_tube_{mat['name']}"] = P_tbal_r0

    eta_el_gh = MAT_GRAPHANE_EPS_EL + 0.5 * MAT_GRAPHANE_EPS_EL**2
    a2_gh = (3.0 * MAT_GRAPHANE_SIG_EL - 2.0 * MAT_GRAPHANE_K1 * eta_el_gh) / (eta_el_gh**2)
    a3_gh = (MAT_GRAPHANE_K1 * eta_el_gh - 2.0 * MAT_GRAPHANE_SIG_EL) / (eta_el_gh**3)
    def sig_gh(e):
        eta = e + 0.5 * e * e
        return eta * (MAT_GRAPHANE_K1 + eta * (a2_gh + eta * a3_gh))
    res_gh = minimize_scalar(lambda e: -2.0 * sig_gh(e) / (1.0 + e),
                             bounds=(0.05, MAT_GRAPHANE_EPS_EL), method="bounded")
    P_gh_r0 = -res_gh.fun
    print(f"  Graphane sphere: balloon eps={res_gh.x:.4f}, P_bal*r0={P_gh_r0:5.2f} "
          f"(sig_max={MAT_GRAPHANE_SIG_EL:.2f} N/m, {P_gh_r0/out['P_perf_sph_Graphene']:.3f}x of graphene)")
    out["P_perf_sph_Graphane"] = P_gh_r0
    return out


# =====================================================================
# SECTION 2: Direct 3D Atomistic Enthalpy Minimization & Concentric Registry
# =====================================================================
def _icosahedron():
    phi = (1.0 + np.sqrt(5.0)) / 2.0
    verts = np.array([
        [-1,  phi, 0], [ 1,  phi, 0], [-1, -phi, 0], [ 1, -phi, 0],
        [ 0, -1,  phi], [ 0,  1,  phi], [ 0, -1, -phi], [ 0,  1, -phi],
        [ phi, 0, -1], [ phi, 0,  1], [-phi, 0, -1], [-phi, 0,  1],
    ], dtype=float)
    verts /= np.linalg.norm(verts, axis=1, keepdims=True)
    faces = [
        (0,11,5), (0,5,1), (0,1,7), (0,7,10), (0,10,11),
        (1,5,9), (5,11,4), (11,10,2), (10,7,6), (7,1,8),
        (3,9,4), (3,4,2), (3,2,6), (3,6,8), (3,8,9),
        (4,9,5), (2,4,11), (6,2,10), (8,6,7), (9,8,1),
    ]
    out_faces = []
    for a, b, c in faces:
        n = np.cross(verts[b] - verts[a], verts[c] - verts[a])
        out_faces.append((a, c, b) if np.dot(n, verts[a] + verts[b] + verts[c]) < 0 else (a, b, c))
    return verts, out_faces


def _octahedron():
    verts = np.array([
        [ 1, 0, 0], [-1, 0, 0], [0,  1, 0], [0, -1, 0], [0, 0,  1], [0, 0, -1]
    ], dtype=float)
    faces = [
        (0,2,4), (2,1,4), (1,3,4), (3,0,4),
        (2,0,5), (1,2,5), (3,1,5), (0,3,5),
    ]
    out_faces = []
    for a, b, c in faces:
        n = np.cross(verts[b] - verts[a], verts[c] - verts[a])
        out_faces.append((a, c, b) if np.dot(n, verts[a] + verts[b] + verts[c]) < 0 else (a, b, c))
    return verts, out_faces


def build_goldberg_cage(base, m, n=0, bond_len=1.42):
    assert n == 0 or n == m
    base_verts, base_faces = _icosahedron() if base == "ico" else _octahedron()

    def make_tri_m0(M):
        vlist, vmap = [], {}
        def get_v(p):
            p = p / np.linalg.norm(p)
            key = tuple(np.round(p * 1e6).astype(int))
            if key in vmap:
                return vmap[key]
            idx = len(vlist)
            vlist.append(p)
            vmap[key] = idx
            return idx
        tris = []
        for a, b, c in base_faces:
            va, vb, vc = base_verts[a], base_verts[b], base_verts[c]
            grid = {}
            for i in range(M + 1):
                for j in range(M + 1 - i):
                    k = M - i - j
                    grid[(i, j)] = get_v((i * va + j * vb + k * vc) / M)
            for i in range(M):
                for j in range(M - i):
                    v00, v10, v01 = grid[(i, j)], grid[(i + 1, j)], grid[(i, j + 1)]
                    p0, p1, p2 = vlist[v00], vlist[v10], vlist[v01]
                    tris.append((v00, v01, v10) if np.dot(np.cross(p1 - p0, p2 - p0), p0 + p1 + p2) < 0 else (v00, v10, v01))
                    if i + j < M - 1:
                        v11 = grid[(i + 1, j + 1)]
                        p0, p1, p2 = vlist[v10], vlist[v11], vlist[v01]
                        tris.append((v10, v01, v11) if np.dot(np.cross(p1 - p0, p2 - p0), p0 + p1 + p2) < 0 else (v10, v11, v01))
        return np.array(vlist), tris

    if n == 0:
        t_verts, tris = make_tri_m0(m)
    else:
        v0, t0 = make_tri_m0(m)
        V0 = len(v0)
        cents = np.array([v0[list(f)].mean(axis=0) for f in t0])
        cents /= np.linalg.norm(cents, axis=1, keepdims=True)
        t_verts = np.vstack([v0, cents])
        edge_to_face = {}
        for fi, (a, b, c) in enumerate(t0):
            for u, v in [(a, b), (b, c), (c, a)]:
                edge_to_face[(u, v)] = fi
        tris, seen = [], set()
        for (u, v), f1 in edge_to_face.items():
            if (v, u) in seen:
                continue
            seen.add((u, v))
            f2 = edge_to_face[(v, u)]
            c1, c2 = V0 + f1, V0 + f2
            for tri in [(u, c2, c1), (v, c1, c2)]:
                p0, p1, p2 = t_verts[tri[0]], t_verts[tri[1]], t_verts[tri[2]]
                tris.append((tri[0], tri[2], tri[1]) if np.dot(np.cross(p1 - p0, p2 - p0), p0 + p1 + p2) < 0 else tri)

    N_atoms = len(tris)
    pos = np.array([t_verts[list(f)].mean(axis=0) for f in tris])
    pos /= np.linalg.norm(pos, axis=1, keepdims=True)
    dir_edge_to_tri = {}
    vert_to_tris = [[] for _ in range(len(t_verts))]
    for fi, (a, b, c) in enumerate(tris):
        for u, v in [(a, b), (b, c), (c, a)]:
            dir_edge_to_tri[(u, v)] = fi
        vert_to_tris[a].append(fi)
        vert_to_tris[b].append(fi)
        vert_to_tris[c].append(fi)
    nbrs = np.zeros((N_atoms, 3), dtype=int)
    for fi, (a, b, c) in enumerate(tris):
        nbrs[fi, 0] = dir_edge_to_tri[(b, a)]
        nbrs[fi, 1] = dir_edge_to_tri[(c, b)]
        nbrs[fi, 2] = dir_edge_to_tri[(a, c)]
    rings = []
    for vi, flist in enumerate(vert_to_tris):
        nvec = t_verts[vi]
        ref = np.array([1.0, 0.0, 0.0]) if abs(nvec[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        e1 = np.cross(nvec, ref); e1 /= np.linalg.norm(e1)
        e2 = np.cross(nvec, e1)
        angs = [np.arctan2(np.dot(pos[fi] - nvec, e2), np.dot(pos[fi] - nvec, e1)) for fi in flist]
        rings.append([flist[k] for k in np.argsort(angs)])
    i_idx = np.repeat(np.arange(N_atoms), 3)
    mean_b = np.linalg.norm(pos[nbrs.ravel()] - pos[i_idx], axis=1).mean()
    pos *= (bond_len / mean_b)
    ring_sizes = {}
    for r in rings:
        ring_sizes[len(r)] = ring_sizes.get(len(r), 0) + 1
    bipartite = all(s % 2 == 0 for s in ring_sizes)
    return pos, nbrs, rings, ring_sizes, bipartite


def precompile_rings(rings):
    by_len = {}
    for r in rings:
        by_len.setdefault(len(r), []).append(r)
    return {k: np.array(v, dtype=int) for k, v in by_len.items()}


def cage_volume_and_grad_fast(pos, rings_by_len):
    V = 0.0
    grad = np.zeros_like(pos)
    for k, idx in rings_by_len.items():
        P = pos[idx]
        c = P.mean(axis=1, keepdims=True)
        P_next = np.roll(P, -1, axis=1)
        P_prev = np.roll(P,  1, axis=1)
        cross_p = np.cross(P, P_next)
        sum_cross = cross_p.sum(axis=1, keepdims=True)
        V += float(np.sum(c * sum_cross)) / 6.0
        dP = (np.cross(P_next - P_prev, c) + sum_cross / k) / 6.0
        np.add.at(grad, idx, dP)
    return V, grad


# Exact published interatomic potentials
PARAMS_TERSOFF_1988 = dict(   # Lindsay & Broido 2010 (1003.2236 Table I)
    kind="tersoff", A=1393.6, B=346.74, lam1=3.4879, lam2=2.2119,
    beta=1.5724e-7, n=0.72751, c=38049.0, d=4.3484, h=-0.57058, R=1.8, S=2.1,
)
PARAMS_TERSOFF_LB2010 = dict( # Lindsay & Broido 2010 (1003.2236 Table I)
    kind="tersoff", A=1393.6, B=430.0, lam1=3.4879, lam2=2.2119,
    beta=1.5724e-7, n=0.72751, c=38049.0, d=4.3484, h=-0.930, R=1.8, S=2.1,
)
PARAMS_BRENNER_1990 = dict(   # Jiang, Wang, Li 2010 (1001.4112 Table I, Brenner set II)
    kind="brenner", De=6.0, S_br=1.22, beta_br=2.1, Re=1.39,
    delta=0.5, a0=0.00020813, c0=330.0, d0=3.5, R=1.70, S=2.00,
)
PARAMS_TERSOFF_BN_KINACI = dict( # Kinaci et al. 2012 (1208.3607 Table IV)
    kind="tersoff", A=1380.0, B=340.0, lam1=3.568, lam2=2.199,
    beta=1.25724e-7, n=0.72751, c=25000.0, d=4.3484, h=-0.89, R=1.90, S=2.00,
)
LJ_EPS = 0.0028437  # eV (Koziol et al. 2018, 1803.05162 Table III)
LJ_SIG = 3.40       # A

_OTHER_IDX = np.array([[1, 2], [0, 2], [0, 1]])


def bond_order_energy_and_grad(pos, nbrs, params):
    r_vec = pos[nbrs] - pos[:, None, :]
    r = np.linalg.norm(r_vec, axis=2)
    u = r_vec / r[:, :, None]
    if params["kind"] == "tersoff":
        fR = params["A"] * np.exp(-params["lam1"] * r)
        dfR = -params["lam1"] * fR
        fA = -params["B"] * np.exp(-params["lam2"] * r)
        dfA = -params["lam2"] * fA
    else:
        De, Sb, bb, Re = params["De"], params["S_br"], params["beta_br"], params["Re"]
        aR = np.sqrt(2.0 * Sb) * bb
        aA = np.sqrt(2.0 / Sb) * bb
        fR = (De / (Sb - 1.0)) * np.exp(-aR * (r - Re))
        dfR = -aR * fR
        fA = -(De * Sb / (Sb - 1.0)) * np.exp(-aA * (r - Re))
        dfA = -aA * fA

    u_a = u[:, :, None, :]
    u_k = u[:, _OTHER_IDX, :]
    r_k = r[:, _OTHER_IDX]
    cos_t = np.sum(u_a * u_k, axis=3)

    if params["kind"] == "tersoff":
        c, d, h = params["c"], params["d"], params["h"]
        denom = d * d + (h - cos_t)**2
        g = 1.0 + (c * c / (d * d)) - (c * c / denom)
        dg_dcos = -2.0 * (c * c) * (h - cos_t) / (denom * denom)
        zeta = np.sum(g, axis=2)
        bn = params["beta"] * zeta
        n_p = params["n"]
        bn_n = np.power(np.maximum(bn, 0.0), n_p)
        b = np.power(1.0 + bn_n, -0.5 / n_p)
        db_dzeta = np.where(
            bn > 0.0,
            -0.5 * params["beta"] * np.power(np.maximum(bn, 1e-300), n_p - 1.0)
            * np.power(1.0 + bn_n, -0.5 / n_p - 1.0),
            0.0,
        )
    else:
        a0, c0, d0, delta = params["a0"], params["c0"], params["d0"], params["delta"]
        denom = d0 * d0 + (1.0 + cos_t)**2
        g = a0 * (1.0 + (c0 * c0 / (d0 * d0)) - (c0 * c0 / denom))
        dg_dcos = 2.0 * a0 * (c0 * c0) * (1.0 + cos_t) / (denom * denom)
        zeta = np.sum(g, axis=2)
        b = np.power(1.0 + zeta, -delta)
        db_dzeta = -delta * np.power(1.0 + zeta, -delta - 1.0)

    E = 0.5 * float(np.sum(fR + b * fA))
    dE_dr_direct = 0.5 * (dfR + b * dfA)
    w = 0.5 * fA * db_dzeta
    dE_drvec = dE_dr_direct[:, :, None] * u
    coeff_ang = w[:, :, None] * dg_dcos
    dE_drvec += np.sum(coeff_ang[:, :, :, None] * (u_k - cos_t[:, :, :, None] * u_a), axis=2) / r[:, :, None]
    d_rk_ang = coeff_ang[:, :, :, None] * (u_a - cos_t[:, :, :, None] * u_k) / r_k[:, :, :, None]
    for a in range(3):
        for m in range(2):
            dE_drvec[:, _OTHER_IDX[a, m], :] += d_rk_ang[:, a, m, :]
    grad = np.zeros_like(pos)
    grad -= np.sum(dE_drvec, axis=1)
    np.add.at(grad, nbrs, dE_drvec)
    return E, grad


def flat_sheet_biaxial_ref(params):
    def E_atom(r):
        cos_t = -0.5
        if params["kind"] == "tersoff":
            fR = params["A"] * np.exp(-params["lam1"] * r)
            fA = -params["B"] * np.exp(-params["lam2"] * r)
            c, d, h = params["c"], params["d"], params["h"]
            g = 1.0 + c * c / (d * d) - c * c / (d * d + (h - cos_t)**2)
            b = (1.0 + (params["beta"] * 2.0 * g)**params["n"])**(-0.5 / params["n"])
        else:
            De, Sb, bb, Re = params["De"], params["S_br"], params["beta_br"], params["Re"]
            fR = (De / (Sb - 1.0)) * np.exp(-np.sqrt(2.0 * Sb) * bb * (r - Re))
            fA = -(De * Sb / (Sb - 1.0)) * np.exp(-np.sqrt(2.0 / Sb) * bb * (r - Re))
            a0, c0, d0, delta = params["a0"], params["c0"], params["d0"], params["delta"]
            g = a0 * (1.0 + c0 * c0 / (d0 * d0) - c0 * c0 / (d0 * d0 + (1.0 + cos_t)**2))
            b = (1.0 + 2.0 * g)**(-delta)
        return 1.5 * (fR + b * fA)

    res0 = minimize_scalar(E_atom, bounds=(1.2, 1.7), method="bounded")
    l0, E0 = res0.x, res0.fun

    def sigma_and_Pr0(eps):
        r = l0 * (1.0 + eps)
        dr = 1e-6
        dE_dr = (E_atom(r + dr) - E_atom(r - dr)) / (2.0 * dr)
        sig_NM = (dE_dr / (1.5 * np.sqrt(3.0) * r)) * EV_A2_TO_NM
        return sig_NM, 2.0 * sig_NM / (1.0 + eps)

    eps_grid = np.linspace(0.01, 0.35, 341)
    Pr0_vals = np.array([sigma_and_Pr0(e)[1] for e in eps_grid])
    sig_vals = np.array([sigma_and_Pr0(e)[0] for e in eps_grid])
    i_bal = int(np.argmax(Pr0_vals))
    i_sig = int(np.argmax(sig_vals))
    return dict(l0=l0, E0=E0, eps_bal=eps_grid[i_bal], P_bal_r0=Pr0_vals[i_bal],
                eps_sig=eps_grid[i_sig], sig_max=sig_vals[i_sig], sigma_and_Pr0=sigma_and_Pr0)


def relax_at_P(R_init, nbrs, rings_by_len, params, P_gpa, max_bond=2.6, maxiter=600):
    P_ev = P_gpa * GPA_TO_EV_A3
    N = R_init.shape[0]
    def obj(x):
        R = x.reshape(N, 3)
        r_vec = R[nbrs] - R[:, None, :]
        r_max = float(np.sqrt(np.max(np.sum(r_vec * r_vec, axis=2))))
        if r_max > 4.0 or not np.isfinite(r_max):
            return 1e12, np.zeros_like(x)
        E, gE = bond_order_energy_and_grad(R, nbrs, params)
        V, gV = cage_volume_and_grad_fast(R, rings_by_len)
        val = E - P_ev * V
        if not np.isfinite(val):
            return 1e12, np.zeros_like(x)
        return val, (gE - P_ev * gV).ravel()
    res = minimize(obj, R_init.ravel(), jac=True, method="L-BFGS-B",
                   options={"gtol": 1e-5, "ftol": 1e-12, "maxiter": maxiter})
    R = res.x.reshape(N, 3)
    R -= R.mean(axis=0)
    bl = np.linalg.norm(R[nbrs] - R[:, None, :], axis=2)
    gmax = float(np.max(np.abs(res.jac))) if res.jac is not None else 1e9
    ok = (bl.max() < max_bond) and (bl.min() > 0.9) and (gmax < 5e-3)
    V, _ = cage_volume_and_grad_fast(R, rings_by_len)
    return ok, R, bl, V, gmax


def pressurize_cage(base, m, n, params, eps_K_dft, ref):
    l0 = ref["l0"]
    pos0, nbrs, rings, _, _ = build_goldberg_cage(base, m, n, bond_len=l0)
    rbl = precompile_rings(rings)
    in_def = np.zeros(len(pos0), dtype=bool)
    for r in rings:
        if len(r) != 6:
            in_def[r] = True
    ok0, R0, bl0, V0, _ = relax_at_P(pos0, nbrs, rbl, params, 0.0, maxiter=1200)
    assert ok0
    r0_V = (3.0 * V0 / (4.0 * np.pi))**(1.0 / 3.0) / 10.0
    rads0 = np.linalg.norm(R0, axis=1)
    asph0 = float(np.mean((rads0 - rads0.mean())**2) / (rads0.mean()**2))
    eps0_max = bl0.max() / l0 - 1.0
    _, P_flat_K_r0 = ref["sigma_and_Pr0"](eps_K_dft)
    P_flat_K = P_flat_K_r0 / r0_V
    P_flat_bal = ref["P_bal_r0"] / r0_V

    dP = 0.08 * P_flat_bal
    P_cur, R_cur, bl_cur, V_cur = 0.0, R0.copy(), bl0.copy(), V0
    P_prev, eps_prev = 0.0, eps0_max
    P_K_cross, defect_loc, asph_K = None, None, None
    while True:
        P_try = P_cur + dP
        scale = 1.0 + 0.01 * (dP / P_flat_bal)
        ok, Rn, bln, Vn, _ = relax_at_P(R_cur * scale, nbrs, rbl, params, P_try, maxiter=700)
        if not ok:
            lo, hi, R_lo = P_cur, P_try, R_cur
            for _ in range(4):
                mid = 0.5 * (lo + hi)
                ok_m, Rm, blm, Vm, _ = relax_at_P(R_lo, nbrs, rbl, params, mid, maxiter=700)
                if ok_m:
                    lo, R_lo, bl_cur, V_cur = mid, Rm, blm, Vm
                    if P_K_cross is None and (blm.max() / l0 - 1.0) >= eps_K_dft:
                        em = blm.max() / l0 - 1.0
                        P_K_cross = P_prev + (mid - P_prev) * (eps_K_dft - eps_prev) / max(em - eps_prev, 1e-12)
                        im, am = np.unravel_index(np.argmax(blm), blm.shape)
                        defect_loc = (bool(in_def[im]), bool(in_def[nbrs[im, am]]))
                        rm = np.linalg.norm(Rm, axis=1)
                        asph_K = float(np.mean((rm - rm.mean())**2) / (rm.mean()**2))
                else:
                    hi = mid
            P_burst = lo
            break
        en = bln.max() / l0 - 1.0
        if P_K_cross is None and en >= eps_K_dft:
            P_K_cross = P_prev + (P_try - P_prev) * (eps_K_dft - eps_prev) / max(en - eps_prev, 1e-12)
            im, am = np.unravel_index(np.argmax(bln), bln.shape)
            defect_loc = (bool(in_def[im]), bool(in_def[nbrs[im, am]]))
            rn = np.linalg.norm(Rn, axis=1)
            asph_K = float(np.mean((rn - rn.mean())**2) / (rn.mean()**2))
        P_prev, eps_prev = P_try, en
        P_cur, R_cur, bl_cur, V_cur = P_try, Rn, bln, Vn
        if P_cur > 1.5 * P_flat_bal:
            P_burst = P_cur
            break
    if P_K_cross is None:
        P_K_cross = P_burst
        im, am = np.unravel_index(np.argmax(bl_cur), bl_cur.shape)
        defect_loc = (bool(in_def[im]), bool(in_def[nbrs[im, am]]))
        rc = np.linalg.norm(R_cur, axis=1)
        asph_K = float(np.mean((rc - rc.mean())**2) / (rc.mean()**2))
    return dict(
        N=len(pos0), r0_V=r0_V, asph0=asph0, asph_K=asph_K, eps0_max=eps0_max,
        P_K=P_K_cross, eta_K=P_K_cross / P_flat_K,
        P_burst=P_burst, eta_burst=P_burst / P_flat_bal, defect_loc=defect_loc,
    )


def apply_stone_wales_on_facet(pos, nbrs, rings):
    N = len(pos)
    in_pent = np.zeros(N, dtype=bool)
    for r in rings:
        if len(r) != 6:
            in_pent[r] = True
    dist = np.full(N, 999)
    dist[in_pent] = 0
    for step in range(1, 20):
        front = np.where(dist == step - 1)[0]
        if len(front) == 0:
            break
        for u in front:
            for v in nbrs[u]:
                if dist[v] == 999:
                    dist[v] = step
    best_pair, best_score = None, -1
    for u in range(N):
        for v in nbrs[u]:
            if u < v and dist[u] + dist[v] > best_score:
                best_score, best_pair = dist[u] + dist[v], (u, v)
    u, v = best_pair
    shared = [ri for ri, r in enumerate(rings) if u in r and v in r]
    assert len(shared) == 2
    u_other = [x for x in nbrs[u] if x != v]
    v_other = [x for x in nbrs[v] if x != u]
    r0_set = set(rings[shared[0]])
    a1 = u_other[0] if u_other[0] in r0_set else u_other[1]
    a2 = u_other[1] if a1 == u_other[0] else u_other[0]
    b1 = v_other[0] if v_other[0] in r0_set else v_other[1]
    b2 = v_other[1] if b1 == v_other[0] else v_other[0]
    nbrs_sw = nbrs.copy()
    def repl(arr, node, old, new):
        for k in range(3):
            if arr[node, k] == old:
                arr[node, k] = new
                return
        raise RuntimeError("Neighbor missing")
    repl(nbrs_sw, u, a1, b2); repl(nbrs_sw, a1, u, v)
    repl(nbrs_sw, v, b2, a1); repl(nbrs_sw, b2, v, u)
    pos_sw = pos.copy()
    mid = 0.5 * (pos[u] + pos[v])
    n_hat = mid / np.linalg.norm(mid)
    dv_rot = np.cross(n_hat, pos[v] - pos[u])
    cand_u1 = mid - 0.5 * dv_rot
    if np.linalg.norm(cand_u1 - pos[b2]) < np.linalg.norm(mid + 0.5 * dv_rot - pos[b2]):
        pos_sw[u], pos_sw[v] = cand_u1, mid + 0.5 * dv_rot
    else:
        pos_sw[u], pos_sw[v] = mid + 0.5 * dv_rot, cand_u1
    new_rings = []
    for ri, r in enumerate(rings):
        rl = list(r)
        if ri == shared[0]:
            rl.remove(u); new_rings.append(rl)
        elif ri == shared[1]:
            rl.remove(v); new_rings.append(rl)
        elif u in rl and a1 in rl and a2 in rl:
            iu, ia1 = rl.index(u), rl.index(a1)
            rl.insert(iu if (ia1 + 1) % len(rl) == iu else iu + 1, v)
            new_rings.append(rl)
        elif v in rl and b1 in rl and b2 in rl:
            iv, ib2 = rl.index(v), rl.index(b2)
            rl.insert(ib2 if (iv + 1) % len(rl) == ib2 else iv, u)
            new_rings.append(rl)
        else:
            new_rings.append(rl)
    return pos_sw, nbrs_sw, new_rings, (u, v)


def run_atomistic_onion(shells_mn, params=PARAMS_TERSOFF_LB2010, r_cut=13.0):
    """Direct 3D multi-shell carbon onion enthalpy minimization with pair-list LJ (r_cut=13 A,
    verified < 0.03% vs all-pairs sum). Also returns zero-pressure relaxed shell coordinates."""
    ref = flat_sheet_biaxial_ref(params)
    l0 = ref["l0"]
    shells = []
    for m, n in shells_mn:
        pos0, nbrs, rings, _, _ = build_goldberg_cage("ico", m, n, bond_len=l0)
        shells.append((pos0, nbrs, precompile_rings(rings), rings))
    Ns = [s[0].shape[0] for s in shells]
    offsets = np.cumsum([0] + Ns)

    def unpack(x):
        return [x[3 * offsets[k]:3 * offsets[k + 1]].reshape(Ns[k], 3) for k in range(len(shells))]

    def build_pairs(Rs):
        plist = []
        rc2 = r_cut * r_cut
        for k in range(len(shells) - 1):
            d = Rs[k][:, None, :] - Rs[k + 1][None, :, :]
            r2 = np.sum(d * d, axis=2)
            ii, jj = np.where(r2 < rc2)
            plist.append((ii, jj))
        return plist

    sig2 = LJ_SIG * LJ_SIG
    eps4 = 4.0 * LJ_EPS

    def relax_onion(x_init, P_gpa, maxiter=450):
        P_ev = P_gpa * GPA_TO_EV_A3
        plist = build_pairs(unpack(x_init))
        def obj(x):
            Rs = unpack(x)
            E_tot, gs = 0.0, []
            for R, (_, nbrs, _, _) in zip(Rs, shells):
                rv = R[nbrs] - R[:, None, :]
                if float(np.max(np.sum(rv * rv, axis=2))) > 16.0:
                    return 1e12, np.zeros_like(x)
                Ek, gk = bond_order_energy_and_grad(R, nbrs, params)
                E_tot += Ek; gs.append(gk)
            for k, (ii, jj) in enumerate(plist):
                diff = Rs[k][ii] - Rs[k + 1][jj]
                r2 = np.sum(diff * diff, axis=1)
                inv_r2 = 1.0 / r2
                sr2 = sig2 * inv_r2
                sr6 = sr2 * sr2 * sr2
                sr12 = sr6 * sr6
                E_tot += eps4 * float(np.sum(sr12 - sr6))
                fac = (eps4 * (-12.0 * sr12 + 6.0 * sr6) * inv_r2)[:, None] * diff
                np.add.at(gs[k], ii, fac)
                np.add.at(gs[k + 1], jj, -fac)
            V0, gV0 = cage_volume_and_grad_fast(Rs[0], shells[0][2])
            E_tot -= P_ev * V0; gs[0] -= P_ev * gV0
            return E_tot, np.concatenate([g.ravel() for g in gs])
        res = minimize(obj, x_init, jac=True, method="L-BFGS-B",
                       options={"gtol": 1e-4, "ftol": 1e-11, "maxiter": maxiter})
        Rs = unpack(res.x)
        rVs, bl_maxs = [], []
        for R, (_, nbrs, rbl, _) in zip(Rs, shells):
            Vk, _ = cage_volume_and_grad_fast(R, rbl)
            rVs.append((3.0 * Vk / (4.0 * np.pi))**(1.0 / 3.0) / 10.0)
            bl_maxs.append(np.linalg.norm(R[nbrs] - R[:, None, :], axis=2).max())
        ok = (max(bl_maxs) < 2.4) and (float(np.max(np.abs(res.jac))) < 3e-2)
        return ok, res.x, np.array(rVs), np.array(bl_maxs)

    x0 = np.concatenate([s[0].ravel() for s in shells])
    ok0, x_eq, rV0, blm0 = relax_onion(x0, 0.0, maxiter=550)
    assert ok0
    Rs_eq = unpack(x_eq)
    rings_list = [s[3] for s in shells]
    x_cur = x_eq
    P_prev, eps1_prev = 0.0, blm0[0] / l0 - 1.0
    P_K, eps_r_at_K = None, None
    dP = 12.0 if len(shells) >= 2 else 10.0
    for step in range(1, 15):
        P_try = step * dP
        ok, x_new, rV_new, blm_new = relax_onion(x_cur, P_try, maxiter=450)
        if not ok:
            break
        eps_r = rV_new / rV0 - 1.0
        eps_b = blm_new / l0 - 1.0
        if eps_b[0] >= 0.1457:
            frac = (0.1457 - eps1_prev) / (eps_b[0] - eps1_prev)
            P_K = P_prev + frac * (P_try - P_prev)
            eps_r_at_K = eps_r
            break
        P_prev, eps1_prev, x_cur = P_try, eps_b[0], x_new
    return rV0, P_K, eps_r_at_K, Rs_eq, rings_list, l0


def analyze_3d_concentric_registry(R_in, rings_in, R_out, rings_out, l0, n_rot=200, seed=7312):
    """Direct 3D atomistic measurement of interlayer registry between two concentric fullerene shells:
    projects every inner 6-ring center radially onto the outer shell and measures tangent arc
    distances d_H (nearest outer 6-ring center) and d_C (nearest outer C atom) in both symmetry-
    aligned (Ih) orientation and n_rot uniform SO(3) relative rotations."""
    h_in = np.array([R_in[r].mean(axis=0) for r in rings_in if len(r) == 6])
    h_out = np.array([R_out[r].mean(axis=0) for r in rings_out if len(r) == 6])
    u_in = h_in / np.linalg.norm(h_in, axis=1, keepdims=True)
    u_h_out = h_out / np.linalg.norm(h_out, axis=1, keepdims=True)
    u_c_out = R_out / np.linalg.norm(R_out, axis=1, keepdims=True)
    r_out_mean = float(np.mean(np.linalg.norm(R_out, axis=1)))

    def eval_orient(Q):
        U = u_in @ Q.T
        # Tangent arc distance on sphere of radius r_out_mean: r_out * arccos(dot)
        cos_H = np.clip(U @ u_h_out.T, -1.0, 1.0)
        cos_C = np.clip(U @ u_c_out.T, -1.0, 1.0)
        dH = r_out_mean * np.arccos(np.max(cos_H, axis=1))
        dC = r_out_mean * np.arccos(np.max(cos_C, axis=1))
        f_vor = float(np.mean(dH < dC))                # Voronoi near-AA (exact 2D honeycomb = 1/3)
        f_open = float(np.mean(dC >= 0.70 * l0))       # strict open-core channel (no C atom within 0.70*l0)
        return f_vor, f_open

    f_vor_al, f_open_al = eval_orient(np.eye(3))
    rng = np.random.default_rng(seed)
    f_vors, f_opens = [], []
    for _ in range(n_rot):
        # Uniform Haar SO(3) rotation via QR decomposition of standard Gaussian matrix
        Z = rng.normal(size=(3, 3))
        Q, R = np.linalg.qr(Z)
        Q *= np.sign(np.diag(R))
        if np.linalg.det(Q) < 0:
            Q[:, 0] *= -1.0
        fv, fo = eval_orient(Q)
        f_vors.append(fv); f_opens.append(fo)
    return dict(
        N_hex_in=len(h_in), N_hex_out=len(h_out),
        f_vor_aligned=f_vor_al, f_open_aligned=f_open_al,
        f_vor_mean=float(np.mean(f_vors)), f_vor_std=float(np.std(f_vors)),
        f_open_mean=float(np.mean(f_opens)), f_open_std=float(np.std(f_opens)),
    )


def swcnt_21_pressure_test(chiral_type, m, params):
    """Exact symmetry-reduced pressurized SWCNT under 2:1 capped-cylinder loading."""
    ref = flat_sheet_biaxial_ref(params)
    l0 = ref["l0"]

    def eval_atom(R, Lz, u_int):
        if chiral_type == "armchair":
            phi_b = u_int
            dphi = (np.pi / m) - phi_b
            nbr_pos = np.array([
                [R * np.cos(phi_b), R * np.sin(phi_b), 0.0],
                [R * np.cos(-dphi), R * np.sin(-dphi),  0.5 * Lz],
                [R * np.cos(-dphi), R * np.sin(-dphi), -0.5 * Lz],
            ])
        else:
            z_b = u_int
            dz_ob = 0.5 * Lz - z_b
            dphi = np.pi / m
            nbr_pos = np.array([
                [R, 0.0, z_b],
                [R * np.cos(dphi),  R * np.sin(dphi), -dz_ob],
                [R * np.cos(-dphi), R * np.sin(-dphi), -dz_ob],
            ])
        vecs = nbr_pos - np.array([[R, 0.0, 0.0]])
        rs = np.linalg.norm(vecs, axis=1)
        uv = vecs / rs[:, None]
        E_at = 0.0
        for a in range(3):
            r_ij = rs[a]
            fR = params["A"] * np.exp(-params["lam1"] * r_ij)
            fA = params["B"] * np.exp(-params["lam2"] * r_ij)
            zeta = 0.0
            for b in range(3):
                if b == a:
                    continue
                ct = float(np.dot(uv[a], uv[b]))
                c2, d2 = params["c"]**2, params["d"]**2
                zeta += 1.0 + c2 / d2 - c2 / (d2 + (params["h"] - ct)**2)
            b_ij = (1.0 + (params["beta"] * zeta)**params["n"])**(-0.5 / params["n"])
            E_at += 0.5 * (fR - b_ij * fA)
        return E_at, rs

    R_init = (3.0 * m * l0 / (2.0 * np.pi)) if chiral_type == "armchair" else (m * np.sqrt(3.0) * l0 / (2.0 * np.pi))
    Lz_init = (np.sqrt(3.0) * l0) if chiral_type == "armchair" else (3.0 * l0)
    u_init = (l0 / R_init) if chiral_type == "armchair" else l0

    def relax_P(P_gpa, x0):
        P_ev = P_gpa * GPA_TO_EV_A3
        def obj(x):
            R, Lz, u = x
            if R <= 0.5 or Lz <= 0.5 or u <= 1e-6:
                return 1e9
            Ea, rs = eval_atom(R, Lz, u)
            if np.max(rs) > 2.4:
                return 1e9
            return Ea - P_ev * (np.pi * R * R * Lz / (4.0 * m))
        res = minimize(obj, x0, method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-10, "maxiter": 6000})
        return res.x, eval_atom(*res.x)

    x_eq, (E0, _) = relax_P(0.0, [R_init, Lz_init, u_init])
    R0_nm = x_eq[0] / 10.0
    x_cur, PR_max, x_max = x_eq.copy(), 0.0, x_eq
    for PR_try in np.arange(10.0, 40.0, 0.5):
        xn, (_, rsn) = relax_P(PR_try / R0_nm, x_cur)
        if xn[0] > 1.42 * x_eq[0] or np.max(rsn) > 2.2:
            break
        PR_max, x_max, x_cur = PR_try, xn, xn
    return R0_nm, E0, PR_max, x_max[0] / x_eq[0] - 1.0, x_max[1] / x_eq[1] - 1.0


def run_section2_atomistic():
    print("\n" + "=" * 88)
    print("SECTION 2: Direct 3D Atomistic Enthalpy Minimization & Concentric Shell Registry")
    print("=" * 88)
    out = {}

    # 2.1 Analytical gradient finite-difference verification (< 1e-7)
    pos, nbrs, rings, _, _ = build_goldberg_cage("ico", 1, 1, bond_len=1.44)
    rng = np.random.default_rng(42)
    pos_p = pos + rng.normal(0, 0.05, size=pos.shape)
    rbl = precompile_rings(rings)
    _, gV = cage_volume_and_grad_fast(pos_p, rbl)
    h = 1e-6
    fd_gV = np.zeros((5, 3))
    for i in range(5):
        for d in range(3):
            p1, p2 = pos_p.copy(), pos_p.copy()
            p1[i, d] += h; p2[i, d] -= h
            fd_gV[i, d] = (cage_volume_and_grad_fast(p1, rbl)[0] - cage_volume_and_grad_fast(p2, rbl)[0]) / (2 * h)
    err_V = float(np.max(np.abs(gV[:5] - fd_gV)))
    assert err_V < 1e-7, f"Volume grad error {err_V}"

    grad_errs = {"Volume": err_V}
    for pname, params in [
        ("Tersoff-LB2010", PARAMS_TERSOFF_LB2010),
        ("Brenner-1990",   PARAMS_BRENNER_1990),
        ("Kinaci-hBN",     PARAMS_TERSOFF_BN_KINACI),
    ]:
        _, gE = bond_order_energy_and_grad(pos_p, nbrs, params)
        fd_gE = np.zeros((5, 3))
        for i in range(5):
            for d in range(3):
                p1, p2 = pos_p.copy(), pos_p.copy()
                p1[i, d] += h; p2[i, d] -= h
                fd_gE[i, d] = (bond_order_energy_and_grad(p1, nbrs, params)[0] -
                               bond_order_energy_and_grad(p2, nbrs, params)[0]) / (2 * h)
        err = float(np.max(np.abs(gE[:5] - fd_gE)))
        assert err < 1e-6, f"{pname} grad error {err}"
        grad_errs[pname] = err
    print("  Gradient FD checks (max abs err): " + ", ".join(f"{k}={v:.2e}" for k, v in grad_errs.items()))
    out["grad_errs"] = grad_errs

    # 2.2 Carbon icosahedral fullerenes
    print("\n  [2a] Seamless Icosahedral Carbon Fullerenes (12 pentagons):")
    eta_gr_all = []
    for pname, params, cages in [
        ("Tersoff-LB2010", PARAMS_TERSOFF_LB2010, [(1, 1), (2, 2), (3, 3), (4, 4), (3, 0)]),
        ("Brenner-1990",   PARAMS_BRENNER_1990,   [(1, 1), (2, 2), (3, 3)]),
        ("Tersoff-1988",   PARAMS_TERSOFF_1988,   [(2, 2), (3, 3)]),
    ]:
        ref = flat_sheet_biaxial_ref(params)
        for m, n in cages:
            res = pressurize_cage("ico", m, n, params, 0.1457, ref)
            print(f"    {pname:14s} C{res['N']:<3d}({m},{n}) r0={res['r0_V']:.3f} nm | "
                  f"P_K={res['P_K']:6.2f} GPa (eta_K={res['eta_K']:.4f}) | "
                  f"P_bst={res['P_burst']:6.2f} (eta_bst={res['eta_burst']:.4f}) | pent@K={res['defect_loc']}")
            if res["N"] >= 240:
                eta_gr_all.append(res["eta_K"])
                assert res["defect_loc"] == (False, False), "Expected flat-facet failure away from pentagons!"
            if res["N"] == 60 and pname == "Tersoff-LB2010":
                out["C60_LB_Pbst"] = res["P_burst"]
                out["C60_LB_PK"] = res["P_K"]
            if res["N"] == 60 and pname == "Brenner-1990":
                out["C60_brenner_Pbst"] = res["P_burst"]
            if res["N"] == 240 and pname == "Tersoff-LB2010":
                out["C240_LB_PK"] = res["P_K"]
            if res["N"] == 540 and pname == "Tersoff-LB2010":
                out["C540_LB_etaK"] = res["eta_K"]
    out["eta_topo_Gr_mean"] = float(np.mean(eta_gr_all))
    out["eta_topo_Gr_std"] = float(np.std(eta_gr_all))
    print(f"    --> Seamless graphene (N>=240) mean eta_K = {out['eta_topo_Gr_mean']:.4f} +/- {out['eta_topo_Gr_std']:.4f}")

    # 2.3 Octahedral bipartite h-BN cages
    print("\n  [2b] Seamless Octahedral Bipartite h-BN Cages (6 squares, Kinaci-Tersoff 1208.3607):")
    ref_bn = flat_sheet_biaxial_ref(PARAMS_TERSOFF_BN_KINACI)
    eta_bn_all = []
    for m, n in [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5)]:
        res = pressurize_cage("oct", m, n, PARAMS_TERSOFF_BN_KINACI, 0.1633, ref_bn)
        half = res["N"] // 2
        print(f"    Kinaci-hBN B{half:<3d}N{half:<3d}({m},{n}) r0={res['r0_V']:.3f} nm | "
              f"P_K={res['P_K']:6.2f} GPa (eta_K={res['eta_K']:.4f}) | "
              f"P_bst={res['P_burst']:6.2f} (eta_bst={res['eta_burst']:.4f}) | sq@K={res['defect_loc']}")
        if res["N"] >= 96:
            eta_bn_all.append(res["eta_K"])
            assert res["defect_loc"] == (False, False), "Expected facet/ridge failure away from squares!"
    out["eta_topo_hBN_mean"] = float(np.mean(eta_bn_all))
    out["eta_topo_hBN_std"] = float(np.std(eta_bn_all))
    print(f"    --> Seamless h-BN (N>=96) mean eta_K = {out['eta_topo_hBN_mean']:.4f} +/- {out['eta_topo_hBN_std']:.4f}")

    # 2.4 Stone-Wales (5-7-7-5) defect on C540 facet
    print("\n  [2c] Direct Atomistic Stone-Wales (5-7-7-5) Defect on C540 Facet:")
    for pname, params in [("Tersoff-LB2010", PARAMS_TERSOFF_LB2010), ("Brenner-1990", PARAMS_BRENNER_1990)]:
        ref = flat_sheet_biaxial_ref(params)
        l0 = ref["l0"]
        pos0, nbrs, rings, _, _ = build_goldberg_cage("ico", 3, 3, bond_len=l0)
        pos_sw, nbrs_sw, rings_sw, _ = apply_stone_wales_on_facet(pos0, nbrs, rings)
        sw_core = set()
        for r in rings_sw:
            if len(r) == 7:
                sw_core.update(r)
        rbl_sw, rbl0 = precompile_rings(rings_sw), precompile_rings(rings)
        ok0, R0, bl0, V0, _ = relax_at_P(pos_sw, nbrs_sw, rbl_sw, params, 0.0, maxiter=1200)
        _, R_pr, _, _, _ = relax_at_P(pos0, nbrs, rbl0, params, 0.0, maxiter=1000)
        E_sw = bond_order_energy_and_grad(R0, nbrs_sw, params)[0] - bond_order_energy_and_grad(R_pr, nbrs, params)[0]
        r0_V = (3.0 * V0 / (4.0 * np.pi))**(1.0 / 3.0) / 10.0
        P_flat_K = ref["sigma_and_Pr0"](0.1457)[1] / r0_V
        R_cur, P_prev, e_prev, P_K_sw, at_sw = R0.copy(), 0.0, bl0.max() / l0 - 1.0, None, False
        for P_try in np.arange(4.0, 46.0, 2.0):
            ok, Rn, bln, _, _ = relax_at_P(R_cur * 1.01, nbrs_sw, rbl_sw, params, P_try, maxiter=700)
            if not ok:
                break
            en = bln.max() / l0 - 1.0
            if en >= 0.1457:
                P_K_sw = P_prev + 2.0 * (0.1457 - e_prev) / (en - e_prev)
                im, am = np.unravel_index(np.argmax(bln), bln.shape)
                at_sw = (im in sw_core) or (nbrs_sw[im, am] in sw_core)
                break
            P_prev, e_prev, R_cur = P_try, en, Rn
        eta_sw = P_K_sw / P_flat_K
        print(f"    {pname:14s}: E_SW={E_sw:5.2f} eV | P_K_SW={P_K_sw:5.2f} GPa (eta_K_SW={eta_sw:.4f}, in_SW_7ring={at_sw})")
        assert at_sw, "Expected failure right in the Stone-Wales 5-7-7-5 core!"
        out[f"SW_etaK_{pname}"] = eta_sw
        out[f"SW_E_{pname}"] = E_sw

    # 2.5 Direct 3D Atomistic Multi-Shell Carbon Onions C240@C540 & C240@C540@C960
    print("\n  [2d] Direct 3D Atomistic Multi-Shell Carbon Onions (Tersoff-LB2010 + LJ 1803.05162):")
    rV2, PK2, er2, Rs2_eq, rings2, l0_lb = run_atomistic_onion([(2, 2), (3, 3)], PARAMS_TERSOFF_LB2010)
    rV3, PK3, er3, Rs3_eq, rings3, _ = run_atomistic_onion([(2, 2), (3, 3), (4, 4)], PARAMS_TERSOFF_LB2010)
    PK1 = out["C240_LB_PK"]
    print(f"    N=1 (C240):             P_K = {PK1:5.2f} GPa (1.000x)")
    print(f"    N=2 (C240@C540):        P_K = {PK2:5.2f} GPa ({PK2/PK1:.3f}x) | eps_r/eps_1 = {np.round(er2/er2[0], 3)}")
    print(f"    N=3 (C240@C540@C960):   P_K = {PK3:5.2f} GPa ({PK3/PK1:.3f}x) | eps_r/eps_1 = {np.round(er3/er3[0], 3)}")
    out["onion_rV3"] = rV3
    out["onion_PK"] = (PK1, PK2, PK3)
    out["onion_er3_ratio"] = er3 / er3[0]

    # 2.6 Direct 3D Concentric Shell Registry & Incommensurate AA Open-Channel Fraction (Request 2)
    print("\n  [2e] Direct 3D Concentric Shell Registry & Open AA-Channel Fraction (Request 2):")
    print("    Exact 2D incommensurate honeycomb Voronoi AA fraction = 1/3 = 0.3333 (cf. ~0.30 in 2603.29342)")
    reg12 = analyze_3d_concentric_registry(Rs3_eq[0], rings3[0], Rs3_eq[1], rings3[1], l0_lb, n_rot=200, seed=7312)
    reg23 = analyze_3d_concentric_registry(Rs3_eq[1], rings3[1], Rs3_eq[2], rings3[2], l0_lb, n_rot=200, seed=7313)
    for lbl, reg in [("C240@C540 (gap 1)", reg12), ("C540@C960 (gap 2)", reg23)]:
        print(f"    {lbl:18s}: N_hex={reg['N_hex_in']:3d}->{reg['N_hex_out']:3d} | "
              f"SO(3) Voronoi AA={reg['f_vor_mean']:.3f}+/-{reg['f_vor_std']:.3f} (aligned={reg['f_vor_aligned']:.3f}) | "
              f"Strict open (dC>=0.70*l0)={reg['f_open_mean']:.3f}+/-{reg['f_open_std']:.3f} (aligned={reg['f_open_aligned']:.3f})")
    out["reg12"] = reg12
    out["reg23"] = reg23

    # 2.7 Direct Atomistic Pressurized SWCNTs
    print("\n  [2f] Direct Atomistic Pressurized SWCNTs (Exact 2:1 Capped-Cylinder, Tersoff-LB2010):")
    for ctype, m_list in [("armchair", [8, 10, 15, 25]), ("zigzag", [14, 17, 26, 44])]:
        _, _, PR_inf, _, _ = swcnt_21_pressure_test(ctype, 500, PARAMS_TERSOFF_LB2010)
        for m in m_list:
            R0, _, PR_m, eR, ez = swcnt_21_pressure_test(ctype, m, PARAMS_TERSOFF_LB2010)
            eta_c = PR_m / PR_inf
            print(f"    {ctype:8s} ({m:2d}) r0={R0:.3f} nm: P_bst*r0={PR_m:5.2f} (eta_curv={eta_c:.4f}) | eps_R={eR:.3f}, eps_z={ez:.3f}")
            if R0 >= 1.0:
                assert eta_c >= 0.97, f"Unexpected SWCNT curvature knockdown {eta_c}"
                out[f"swcnt_eta_{ctype}_1nm"] = eta_c
    return out


# =====================================================================
# SECTION 3: Coupled Multi-Shell Solver (Regimes A, B, C) & MC Synthesis
# =====================================================================
def inner_failure_strain_sphere(eta, mat):
    eps_K = mat["eps_K"]
    P1_K = 2.0 * sigma_biax(eps_K, mat) / (1.0 + eps_K)
    if eta >= 1.0:
        return eps_K
    target = eta * P1_K
    return brentq(lambda e: 2.0 * sigma_biax(e, mat) / (1.0 + e) - target, 1e-6, eps_K, rtol=1e-9)


def inner_failure_strain_tube(eta, mat):
    res = minimize_scalar(lambda e: -sigma_hoop_tube(e, mat) / (1.0 + e),
                          bounds=(0.01, mat["eps_tube_pk"]), method="bounded")
    eps_bal, P1_bal = res.x, -res.fun
    if eta >= 1.0:
        return eps_bal
    target = eta * P1_bal
    return brentq(lambda e: sigma_hoop_tube(e, mat) / (1.0 + e) - target, 1e-6, eps_bal, rtol=1e-9)


def _p_vdw_vec(d, d0, C33, K2_LD, vdw_code):
    """Vectorized pure-vdW interlayer radial stress p(d) and dp/dd across M draws."""
    p = np.empty_like(d)
    dp = np.empty_like(d)

    m0 = (vdw_code == 0)
    if np.any(m0):
        x = d0[m0] / d[m0]
        x5 = x**5
        x11 = x5 * x5 * x
        p[m0] = (C33[m0] / 6.0) * (x11 - x5)
        dp[m0] = -(C33[m0] / (6.0 * d[m0])) * (11.0 * x11 - 5.0 * x5)

    m1 = (vdw_code == 1)
    if np.any(m1):
        ec = (d0[m1] - d[m1]) / d0[m1]
        pos = ec >= 0.0
        p1 = np.empty_like(ec)
        dp1 = np.empty_like(ec)
        if np.any(pos):
            ecp = ec[pos]
            p1[pos] = C33[m1][pos] * (ecp + K2_LD[m1][pos] * ecp**3)
            dp1[pos] = -(C33[m1][pos] / d0[m1][pos]) * (1.0 + 3.0 * K2_LD[m1][pos] * ecp**2)
        if np.any(~pos):
            x = d0[m1][~pos] / d[m1][~pos]
            x5 = x**5; x11 = x5 * x5 * x
            p1[~pos] = (C33[m1][~pos] / 6.0) * (x11 - x5)
            dp1[~pos] = -(C33[m1][~pos] / (6.0 * d[m1][~pos])) * (11.0 * x11 - 5.0 * x5)
        p[m1] = p1; dp[m1] = dp1

    m2 = (vdw_code == 2)
    if np.any(m2):
        Kp = 12.3
        xK = (d0[m2] / d[m2])**Kp
        p[m2] = (C33[m2] / Kp) * (xK - 1.0)
        dp[m2] = -(C33[m2] / d[m2]) * xK
    return p, dp


def _compute_d_onset_vec(d0, C33, K2_LD, vdw_code, p_onset):
    """Exact spacing d_onset where pure-vdW stress reaches p_onset for each draw."""
    d_lo = 0.55 * d0
    d_hi = d0.copy()
    d = 0.88 * d0
    for _ in range(18):
        p, dp = _p_vdw_vec(d, d0, C33, K2_LD, vdw_code)
        f = p - p_onset
        d_lo = np.where(f > 0.0, d, d_lo)
        d_hi = np.where(f <= 0.0, d, d_hi)
        d_new = d - f / dp
        in_b = (d_new > d_lo) & (d_new < d_hi)
        d_next = np.where(in_b, d_new, 0.5 * (d_lo + d_hi))
        if float(np.max(np.abs(d_next - d))) < 1e-11:
            d = d_next
            break
        d = d_next
    return d


def _p_inter_mode_vec(d, ens, mode):
    """Interlayer radial EOS for three modes:
      - 'vdw':        pure van der Waals (exact below p_onset; audit extrapolation above p_onset)
      - 'phase_coll': three-branch sp2->sp3 phase-converting EOS:
                        d >= d_onset: pure vdW
                        d_sp3 <= d < d_onset: two-phase coexistence volume-collapse ramp [p_onset, p_comp]
                        d < d_sp3: stiff sp3 Murnaghan (C33_sp3, K'=4.0)
      - 'stiff_lock': optimistic zero-collapse upper bound (instant lock at d_onset with C33_sp3)."""
    d0 = ens["d0"]
    C33 = ens["C33"]
    K2_LD = ens["K2_LD"]
    vdw_code = ens["vdw_code"]
    p, dp = _p_vdw_vec(d, d0, C33, K2_LD, vdw_code)
    if mode == "vdw":
        return p, dp

    d_on = ens["d_onset"]
    p_on = ens["p_sp3_crit"]
    C_sp3 = ens["C33_sp3"]
    Kp_sp3 = 4.0

    if mode == "stiff_lock":
        below = d < d_on
        if np.any(below):
            db = d[below]; don_b = d_on[below]
            xK = (don_b / db)**Kp_sp3
            p[below] = p_on[below] + (C_sp3[below] / Kp_sp3) * (xK - 1.0)
            dp[below] = -(C_sp3[below] / db) * xK
        return p, dp

    # mode == 'phase_coll'
    d_sp3 = ens["d_sp3"]
    p_comp = ens["p_sp3_comp"]
    mid = (d < d_on) & (d >= d_sp3)
    if np.any(mid):
        slope = (p_comp[mid] - p_on[mid]) / (d_on[mid] - d_sp3[mid])
        p[mid] = p_on[mid] + slope * (d_on[mid] - d[mid])
        dp[mid] = -slope
    below = d < d_sp3
    if np.any(below):
        db = d[below]; ds_b = d_sp3[below]
        xK = (ds_b / db)**Kp_sp3
        p[below] = p_comp[below] + (C_sp3[below] / Kp_sp3) * (xK - 1.0)
        dp[below] = -(C_sp3[below] / db) * xK
    return p, dp


def _subset_ens(ens, idx):
    """Extract subset of Monte Carlo draws specified by boolean mask or integer indices."""
    sub = {"M": int(np.sum(idx)) if np.asarray(idx).dtype == bool else len(idx)}
    for k, v in ens.items():
        if k == "M":
            continue
        sub[k] = v[idx]
    return sub


def solve_multishell_mode_vec(r1_0, N, ens, geom, mode="vdw", eps1_override=None,
                              sig1_scale=1.0, return_rev=False):
    """Fast vectorized coupled N-shell nonlinear equilibrium across M draws.
    Uses early-exit bracketed Newton (tol 1e-9) and 26-step bisection (< 2e-8 strain error).
    When return_rev=True (mode='vdw'), returns BOTH uncapped vdW and p_gap1<=p_crit capped results
    in one pass: (P_sol, P_rev, pg1_sol, eps_rev)."""
    M = ens["M"]
    d0 = ens["d0"]
    eps1_target = ens["eps1_max"] if eps1_override is None else eps1_override
    p_crit = ens["p_sp3_crit"]
    is_sph = (geom == "sphere")

    if is_sph:
        k0, k1, k2, k3 = ens["k0"], ens["k1"], ens["k2"], ens["k3"]
        def sig_vec(e):
            eta = e + 0.5 * e * e
            return eta * (k0 + eta * (k1 + eta * (k2 + eta * k3)))
    else:
        E21, a2, a3 = ens["E21"], ens["a2"], ens["a3"]
        def sig_vec(e):
            return e * (E21 + e * (a2 + e * a3))

    if N == 1:
        r1 = (1.0 + eps1_target) * r1_0
        s1 = sig1_scale * sig_vec(eps1_target)
        P = (2.0 * s1 / r1) if is_sph else (s1 / r1)
        if return_rev:
            return P, P.copy(), np.zeros(M), eps1_target[None, :]
        return P, np.zeros(M), eps1_target[None, :]

    r0 = r1_0 + np.arange(N)[:, None] * d0[None, :]

    def shoot_vec(eps_N):
        r = np.empty((N, M))
        eps = np.empty((N, M))
        pg = np.empty((N - 1, M))
        r[N - 1] = (1.0 + eps_N) * r0[N - 1]
        eps[N - 1] = eps_N
        F_ab = np.zeros(M)
        for k in range(N - 1, 0, -1):
            rk = r[k]
            sk = sig_vec(eps[k])
            F_in = F_ab + (2.0 * rk * sk if is_sph else sk)
            d_lo = np.full(M, 0.25) * d0
            d_hi = d0.copy()
            d = 0.85 * d0
            for _ in range(16):
                rp = np.maximum(rk - d, 0.05)
                p, dp = _p_inter_mode_vec(d, ens, mode)
                if is_sph:
                    f = rp * rk * p - F_in
                    df = rk * (rp * dp - p)
                else:
                    f = 0.5 * (rp + rk) * p - F_in
                    df = 0.5 * (rp + rk) * dp - 0.5 * p
                d_lo = np.where(f > 0.0, d, d_lo)
                d_hi = np.where(f <= 0.0, d, d_hi)
                d_new = np.where(df != 0.0, d - f / df, 0.5 * (d_lo + d_hi))
                in_b = (d_new > d_lo) & (d_new < d_hi)
                d_next = np.where(in_b, d_new, 0.5 * (d_lo + d_hi))
                if float(np.max(np.abs(d_next - d))) < 1e-9:
                    d = d_next
                    break
                d = d_next
            p_fin, _ = _p_inter_mode_vec(d, ens, mode)
            r[k - 1] = rk - d
            eps[k - 1] = r[k - 1] / r0[k - 1] - 1.0
            pg[k - 1] = p_fin
            F_ab = F_in
        s0 = sig1_scale * sig_vec(eps[0])
        P = (F_ab + 2.0 * r[0] * s0) / (r[0] * r[0]) if is_sph else (F_ab + s0) / r[0]
        return eps[0], P, eps, pg

    lo = np.full(M, 1e-14)
    hi = np.minimum(eps1_target * 1.15, 0.24)
    for _ in range(26):
        mid = 0.5 * (lo + hi)
        e0_m, _, _, _ = shoot_vec(mid)
        lo = np.where(e0_m < eps1_target, mid, lo)
        hi = np.where(e0_m >= eps1_target, mid, hi)
    epsN_sol = 0.5 * (lo + hi)
    _, P_sol, eps_sol, pg_sol = shoot_vec(epsN_sol)

    if not return_rev:
        return P_sol, pg_sol[0], eps_sol

    need_cap = pg_sol[0] > p_crit
    if not np.any(need_cap):
        return P_sol, P_sol.copy(), pg_sol[0], eps_sol

    lo_r = np.full(M, 1e-14)
    hi_r = epsN_sol.copy()
    for _ in range(26):
        mid = 0.5 * (lo_r + hi_r)
        _, _, _, pg_m = shoot_vec(mid)
        lo_r = np.where(pg_m[0] < p_crit, mid, lo_r)
        hi_r = np.where(pg_m[0] >= p_crit, mid, hi_r)
    _, P_cap, eps_cap, _ = shoot_vec(0.5 * (lo_r + hi_r))
    P_rev = np.where(need_cap, P_cap, P_sol)
    eps_rev = np.where(need_cap[None, :], eps_cap, eps_sol)
    return P_sol, P_rev, pg_sol[0], eps_rev


def solve_all_regimes_vec(r1_0, N, ens, geom, sig1_scale=1.0):
    """Compute P_rev, P_xlk_deg, P_xlk_int, P_xlk_stiff, P_vdw, pg1_vdw, eps_rev in one fast pass,
    running post-cross-linking modes ONLY on the subset of draws that actually exceed p_sp3_crit."""
    P_vdw, P_rev, pg1_vdw, eps_rev = solve_multishell_mode_vec(
        r1_0, N, ens, geom, mode="vdw", sig1_scale=sig1_scale, return_rev=True
    )
    if N == 1:
        return P_rev, P_rev.copy(), P_rev.copy(), P_rev.copy(), P_vdw, pg1_vdw, eps_rev

    mask = pg1_vdw > ens["p_sp3_crit"]
    P_deg = P_rev.copy()
    P_int = P_rev.copy()
    P_stf = P_rev.copy()
    if np.any(mask):
        sub = _subset_ens(ens, mask)
        Pd_raw, _, _ = solve_multishell_mode_vec(
            r1_0, N, sub, geom, mode="phase_coll",
            eps1_override=sub["eps1_max"] * sub["eta_xlk"], sig1_scale=sig1_scale
        )
        Pi_raw, _, _ = solve_multishell_mode_vec(
            r1_0, N, sub, geom, mode="phase_coll", sig1_scale=sig1_scale
        )
        Ps_raw, _, _ = solve_multishell_mode_vec(
            r1_0, N, sub, geom, mode="stiff_lock", sig1_scale=sig1_scale
        )
        P_deg[mask] = np.maximum(P_rev[mask], Pd_raw)
        P_int[mask] = Pi_raw
        P_stf[mask] = Ps_raw
    return P_rev, P_deg, P_int, P_stf, P_vdw, pg1_vdw, eps_rev


def build_mc_ensemble(base_mat, geom, quality, M=500, seed=7312, p_crit_override=None):
    rng = np.random.default_rng(seed)
    is_gr = (base_mat["name"] == "Graphene")
    d0 = np.full(M, base_mat["d0"])
    K2_LD = np.full(M, base_mat["K2_LD"])
    vdw_code = np.arange(M) % 3
    C33 = np.clip(rng.normal(37.3 if is_gr else 29.5, 2.0 if is_gr else 2.5, size=M), 22.0, 44.0)
    p_sp3 = np.clip(rng.normal(14.0 if is_gr else 12.5, 2.0 if is_gr else 1.5, size=M), 8.5, 19.0)
    if p_crit_override is not None:
        p_sp3 = np.full(M, float(p_crit_override))

    k0, k1, k2, k3 = np.empty(M), np.empty(M), np.empty(M), np.empty(M)
    E21, a2, a3 = np.empty(M), np.empty(M), np.empty(M)
    eps1_max = np.empty(M)
    for i in range(M):
        m = dict(base_mat)
        s_sc = float(np.clip(rng.normal(1.0, 0.05), 0.85, 1.15))
        y_sc = float(np.clip(rng.normal(1.0, 0.04), 0.88, 1.12))
        m["Y2D"] = base_mat["Y2D"] * y_sc
        m["k1_biax"] = base_mat["k1_biax"] * y_sc
        m["sig_K"] = base_mat["sig_K"] * s_sc
        m["sig_el"] = base_mat["sig_el"] * s_sc
        m["sig_tube_pk"] = base_mat["sig_tube_pk"] * float(np.clip(rng.normal(1.0, 0.06), 0.82, 1.18))
        kb = fit_biax_quartic(m["k1_biax"], m["eps_K"], m["sig_K"], m["eps_el"], m["sig_el"])
        m["k_biax"] = kb
        k0[i], k1[i], k2[i], k3[i] = kb
        e21 = m["Y2D"] / (1.0 - 0.5 * m["nu"])
        ep, sp = m["eps_tube_pk"], m["sig_tube_pk"]
        E21[i] = e21
        a2[i] = (3.0 * sp - 2.0 * e21 * ep) / (ep * ep)
        a3[i] = (e21 * ep - 2.0 * sp) / (ep * ep * ep)
        if quality == "seamless":
            eta = float(np.clip(rng.normal(0.86 if is_gr else 0.84, 0.05), 0.72, 0.98)) if geom == "sphere" \
                  else float(np.clip(rng.normal(0.98, 0.02), 0.92, 1.00))
        else:
            eta = float(np.clip(rng.normal(0.55, 0.10), 0.35, 0.80))
        eps1_max[i] = inner_failure_strain_sphere(eta, m) if geom == "sphere" else inner_failure_strain_tube(eta, m)

    # Independent RNG stream for post-cross-linking parameters (preserves exact continuity of P_rev/vdW_old)
    rng_xlk = np.random.default_rng(seed + 1000)
    d_sp3 = np.clip(rng_xlk.normal(base_mat["d_sp3"], 0.006, size=M), 0.198, 0.232)
    dp_ramp = rng_xlk.uniform(12.0, 24.0, size=M)         # two-phase coexistence ramp (Ke 1902.01570)
    p_sp3_comp = p_sp3 + dp_ramp
    C33_sp3 = np.clip(rng_xlk.normal(base_mat["C33_sp3"], 100.0 if is_gr else 60.0, size=M), 600.0, 1150.0)
    eta_xlk = rng_xlk.uniform(0.75, 0.90, size=M)         # Wang 2512.15805: 0.78 (rows) to 0.92 (point clusters)

    d_onset = _compute_d_onset_vec(d0, C33, K2_LD, vdw_code, p_sp3)
    return dict(
        M=M, d0=d0, d_sp3=d_sp3, d_onset=d_onset, C33=C33, C33_sp3=C33_sp3,
        K2_LD=K2_LD, vdw_code=vdw_code, p_sp3_crit=p_sp3, p_sp3_comp=p_sp3_comp,
        eta_xlk=eta_xlk, k0=k0, k1=k1, k2=k2, k3=k3, E21=E21, a2=a2, a3=a3, eps1_max=eps1_max,
    )


def monolithic_sp3_lame_ceilings(r1_nm, N, mat, geom="sphere"):
    """Exact thick-walled Lame continuum ceilings for a pre-compacted monolithic sp3 shell
    (zero initial vdW slack, a = r1, b = r1 + N*d_sp3, k = b/a):
      - Rankine ideal cleavage: sigma_theta(a) <= sig_TS_mono
      - von Mises ideal elastic shear: sigma_eq(a) <= sqrt(3) * tau_id_mono."""
    k = 1.0 + N * mat["d_sp3"] / r1_nm
    sig_ts = mat["sig_TS_mono"]
    tau_id = mat["tau_id_mono"]
    if geom == "sphere":
        k3 = k**3
        P_rank = sig_ts * 2.0 * (k3 - 1.0) / (k3 + 2.0)
        P_vm = (np.sqrt(3.0) * tau_id) * 2.0 * (k3 - 1.0) / (3.0 * k3)
    else:
        k2 = k**2
        P_rank = sig_ts * (k2 - 1.0) / (k2 + 1.0)
        P_vm = tau_id * (k2 - 1.0) / k2
    return k, P_rank, P_vm


def run_section3_multishell(atom_out):
    print("\n" + "=" * 88)
    print("SECTION 3: Coupled Multi-Shell Regimes A (Rev), B (Post-Cross-Link) & C (Monolithic sp3)")
    print("=" * 88)

    # 3.1 Cross-check continuum Lame-LJ10-4 directly against 3D atomistic C240@C540@C960
    ref_lb = flat_sheet_biaxial_ref(PARAMS_TERSOFF_LB2010)
    l0_lb = ref_lb["l0"]
    n_s_lb = 4.0 / (np.sqrt(3.0) * (np.sqrt(3.0) * l0_lb)**2)
    C33_LJ = 48.0 * np.pi * n_s_lb**2 * LJ_EPS * LJ_SIG * EV_A3_TO_GPA
    k1_lb = ref_lb["sigma_and_Pr0"](0.001)[0] / 0.001
    sigK_lb = ref_lb["sigma_and_Pr0"](0.1457)[0]
    eg = np.linspace(0.01, 0.35, 300)
    sg = np.array([ref_lb["sigma_and_Pr0"](e)[0] for e in eg])
    ipk = int(np.argmax(sg))
    kb_lb = fit_biax_quartic(k1_lb, 0.1457, sigK_lb, eg[ipk], sg[ipk])
    r0_on = atom_out["onion_rV3"]

    def cont_onion_P(N_sh):
        if N_sh == 1:
            r1 = 1.110 * r0_on[0]
            eta = 0.110 + 0.5 * 0.110**2
            s1 = eta * (kb_lb[0] + eta * (kb_lb[1] + eta * (kb_lb[2] + eta * kb_lb[3])))
            return 2.0 * s1 / r1
        def shoot1(eN):
            r = np.zeros(N_sh); ep = np.zeros(N_sh)
            r[-1] = (1.0 + eN) * r0_on[N_sh - 1]; ep[-1] = eN
            Fab = 0.0
            for k in range(N_sh - 1, 0, -1):
                et = ep[k] + 0.5 * ep[k]**2
                sk = et * (kb_lb[0] + et * (kb_lb[1] + et * (kb_lb[2] + et * kb_lb[3])))
                Fin = Fab + 2.0 * r[k] * sk
                def res(d):
                    x = 0.340 / d
                    return (r[k] - d) * r[k] * (C33_LJ / 6.0) * (x**11 - x**5) - Fin
                d_sol = brentq(res, 0.08, 0.340, rtol=1e-10)
                r[k - 1] = r[k] - d_sol
                ep[k - 1] = r[k - 1] / r0_on[k - 1] - 1.0
                Fab = Fin
            et0 = ep[0] + 0.5 * ep[0]**2
            s0 = et0 * (kb_lb[0] + et0 * (kb_lb[1] + et0 * (kb_lb[2] + et0 * kb_lb[3])))
            return ep[0], (Fab + 2.0 * r[0] * s0) / (r[0]**2)
        eN_sol = brentq(lambda e: shoot1(e)[0] - 0.110, 1e-7, 0.110, rtol=1e-9)
        return shoot1(eN_sol)[1]

    Pc1, Pc2, Pc3 = cont_onion_P(1), cont_onion_P(2), cont_onion_P(3)
    Pa1, Pa2, Pa3 = atom_out["onion_PK"]
    rel_err_2 = abs((Pc2 / Pc1) - (Pa2 / Pa1)) / (Pa2 / Pa1)
    rel_err_3 = abs((Pc3 / Pc1) - (Pa3 / Pa1)) / (Pa3 / Pa1)
    print(f"  [3a] Continuum-vs-3D-Atomistic Onion Check (C33_LJ={C33_LJ:.2f} GPa):")
    print(f"    N=2/N=1 gain: Atomistic={Pa2/Pa1:.3f} vs Continuum={Pc2/Pc1:.3f} (diff={rel_err_2*100:.2f}%)")
    print(f"    N=3/N=1 gain: Atomistic={Pa3/Pa1:.3f} vs Continuum={Pc3/Pc1:.3f} (diff={rel_err_3*100:.2f}%)")
    assert rel_err_2 < 0.05 and rel_err_3 < 0.05, "Continuum vs 3D atomistic onion mismatch > 5%!"

    # 3.2 Full 8 Monte Carlo Tables (M = 500): Regime A (P_rev) + Regime B (P_xlk_deg, P_xlk_int, P_xlk_stiff) + Old vdW Audit
    r_list = [1.0, 2.0, 5.0, 10.0]
    N_list = [1, 2, 3, 5, 10]
    all_tables = {}
    all_ens = {}
    outer_eps_rev = {}
    for mat in [MAT_GRAPHENE, MAT_HBN]:
        is_gr = (mat["name"] == "Graphene")
        for geom in ["sphere", "tube"]:
            P_unit = (80.0 if geom == "sphere" else 40.0) if is_gr else (70.0 if geom == "sphere" else 35.0)
            for qual in ["seamless", "seamed"]:
                ens = build_mc_ensemble(mat, geom, qual, M=500, seed=7312)
                all_ens[(mat["name"], geom, qual)] = ens
                print(f"\n  === {mat['name'].upper()} {geom.upper()} ({qual.upper()}, inert He/Ar, M=500) ===")
                print(f"  {'r1':>4s} {'N':>2s} | {'P_id':>5s} | {'P_rev (GPa)':>12s} {'rev/id':>6s} | "
                      f"{'P_xlk_deg':>12s} | {'P_xlk_int':>12s} | {'P_xlk_stiff':>12s} | {'vdW_old':>7s} {'pg1':>5s}")
                tbl = {}
                for r1 in r_list:
                    for N in N_list:
                        P_id = P_unit * N / r1
                        P_rev, P_deg, P_int, P_stf, P_vdw, pg1_vdw, eps_rev = solve_all_regimes_vec(r1, N, ens, geom)

                        def stat(arr):
                            q16, q50, q84 = np.percentile(arr, [16, 50, 84])
                            return float(q50), float(0.5 * (q84 - q16))

                        rm, re = stat(P_rev)
                        dm, de = stat(P_deg)
                        im, ie = stat(P_int)
                        sm, se = stat(P_stf)
                        vm, ve = stat(P_vdw)
                        pg1_m = float(np.median(pg1_vdw))
                        tbl[(r1, N)] = dict(
                            P_id=P_id, Pr=rm, Pr_e=re, fr=rm / P_id, fr_e=re / P_id,
                            Pdeg=dm, Pdeg_e=de, fdeg=dm / P_id,
                            Pint=im, Pint_e=ie, fint=im / P_id,
                            Pstf=sm, Pstf_e=se, fstf=sm / P_id,
                            Pvdw=vm, Pvdw_e=ve, pg1_vdw=pg1_m,
                        )
                        if mat["name"] == "Graphene" and geom == "sphere" and qual == "seamless":
                            outer_eps_rev[(r1, N)] = np.median(eps_rev, axis=1)
                        print(f"  {r1:4.1f} {N:2d} | {P_id:5.1f} | {rm:5.2f}+/-{re:4.2f} {rm/P_id:6.3f} | "
                              f"{dm:5.2f}+/-{de:4.2f} | {im:5.2f}+/-{ie:4.2f} | {sm:5.2f}+/-{se:4.2f} | "
                              f"{vm:7.2f} {pg1_m:5.1f}")
                all_tables[(mat["name"], geom, qual)] = tbl

    # 3.3 Regime C: Pre-Compacted Monolithic Thick-Walled sp3 Lame Ceilings + Xu Table II geometries
    print("\n  [3c] Regime C: Pre-Compacted Monolithic Thick-Walled sp3 Lame Ceilings (Zero vdW Slack):")
    print("       (Ideal bulk diamond: sig_TS=95 GPa, tau_id=93 GPa, d=0.215 nm; w-BN/c-BN: 66, 62 GPa, 0.211 nm)")
    mono_out = {}
    for mat in [MAT_GRAPHENE, MAT_HBN]:
        lbl = "Diamond (sp3-C)" if mat["name"] == "Graphene" else "w-BN/c-BN (sp3-BN)"
        print(f"    {lbl} Spheres:")
        for r1, N in [(1.0, 2), (1.0, 5), (1.0, 10), (2.0, 10), (5.0, 10), (10.0, 10)]:
            k, Prk, Pvm = monolithic_sp3_lame_ceilings(r1, N, mat, "sphere")
            mono_out[(mat["name"], "sphere", r1, N)] = (k, Prk, Pvm)
            print(f"      r1={r1:4.1f} nm, N={N:2d} (k=b/a={k:5.3f}): P_Rankine={Prk:6.1f} GPa | P_vonMises={Pvm:6.1f} GPa")
        print(f"    {lbl} Closed-End Tubes:")
        for r1, N in [(1.0, 10), (2.0, 10), (5.0, 10), (10.0, 10)]:
            k, Prk, Pvm = monolithic_sp3_lame_ceilings(r1, N, mat, "tube")
            mono_out[(mat["name"], "tube", r1, N)] = (k, Prk, Pvm)
            print(f"      r1={r1:4.1f} nm, N={N:2d} (k=b/a={k:5.3f}): P_Rankine={Prk:6.1f} GPa | P_vonMises={Pvm:6.1f} GPa")

    print("\n    Explicit Audit of Xu et al. (2511.17868) Table II Target Geometries (Graphene Sphere):")
    xu_tbl2 = {}
    ens_gsl = all_ens[("Graphene", "sphere", "seamless")]
    for tag, r1, N, P_claim in [
        ("LaH10 (170 GPa)",        1.85, 1, 170.0),
        ("Mol-H (250 GPa, 3L)",    3.46, 3, 250.0),
        ("Target (250 GPa, 5L)",   4.00, 5, 250.0),
        ("Target (500 GPa, 8L)",   4.00, 8, 500.0),
    ]:
        Pr_a, Pd_a, _, Ps_a, _, _, _ = solve_all_regimes_vec(r1, N, ens_gsl, "sphere")
        Pr_m, Pd_m, Ps_m = float(np.median(Pr_a)), float(np.median(Pd_a)), float(np.median(Ps_a))
        k, Prk, Pvm = monolithic_sp3_lame_ceilings(r1, N, MAT_GRAPHENE, "sphere")
        xu_tbl2[tag] = dict(P_claim=P_claim, P_rev=Pr_m, P_deg=Pd_m, P_stf=Ps_m,
                            P_mono_Rank=Prk, P_mono_vM=Pvm)
        print(f"      {tag:22s} r1={r1:4.2f}, N={N}: P_rev={Pr_m:5.1f} | "
              f"P_xlk=[{Pd_m:5.1f},{Ps_m:5.1f}] | Mono-Dia Rank={Prk:5.1f}, vM={Pvm:5.1f} GPa (vs {P_claim:.0f} GPa)")

    # 3.4 Ke et al. (1902.01570) Layer-Number-Dependent sp2->sp3 Onset Sensitivity (exact same M=500 ensemble)
    print("\n  [3d] Ke et al. (1902.01570) Layer-Number-Dependent sp2->sp3 Onset Sensitivity (Graphene Seamless Sphere):")
    for r1 in [1.0, 5.0]:
        for N, p_ke in [(2, 60.0), (3, 33.0), (5, 24.0), (10, 19.6)]:
            e_ke = dict(ens_gsl)
            e_ke["p_sp3_crit"] = np.full(ens_gsl["M"], p_ke)
            _, Pr_ke, _, _ = solve_multishell_mode_vec(r1, N, e_ke, "sphere", mode="vdw", return_rev=True)
            Pr_14 = all_tables[("Graphene", "sphere", "seamless")][(r1, N)]["Pr"]
            print(f"    r1={r1:3.1f} nm, N={N:2d}: p_onset(Ke)={p_ke:4.1f} GPa -> P_rev={float(np.median(Pr_ke)):5.2f} GPa "
                  f"(vs bulk 14 GPa P_rev={Pr_14:5.2f} GPa)")

    # 3.5 Hydrogenated inner-shell degradation check (exact same M=500 seamless sphere ensemble, shell 1 x 0.70)
    print("\n  [3e] H2 Inner-Wall Hydrogenation Check (Seamless Graphene Sphere, Shell-1 x 0.70, M=500):")
    for r1 in [1.0, 2.0, 5.0]:
        for N in [1, 2, 5, 10]:
            Pr_c, Pd_c, _, _, _, _, _ = solve_all_regimes_vec(r1, N, ens_gsl, "sphere", sig1_scale=1.0)
            Pr_h, Pd_h, _, _, _, _, _ = solve_all_regimes_vec(r1, N, ens_gsl, "sphere", sig1_scale=0.70)
            print(f"    r1={r1:3.1f} nm, N={N:2d}: P_rev {np.median(Pr_c):5.2f} -> {np.median(Pr_h):5.2f} GPa ({np.median(Pr_h)/np.median(Pr_c):.3f}x) | "
                  f"P_xlk_deg {np.median(Pd_c):5.2f} -> {np.median(Pd_h):5.2f} GPa ({np.median(Pd_h)/np.median(Pd_c):.3f}x)")

    # 3.6 Experimental Benchmarks: Sun 2008 (Au/onions), Sun 2006 (Fe3C/MWCNTs), Zeng 2022 (NDCs)
    print("\n  [3f] Experimental Benchmarks (Sun 2008 Onions, Sun 2006 MWCNTs, Zeng 2022 NDCs=22 GPa):")
    bench = {}
    for label, geom, r1, N in [
        ("Sun2008_r2_N10",  "sphere", 2.0, 10),
        ("Sun2008_r35_N10", "sphere", 3.5, 10),
        ("Sun2008_r5_N10",  "sphere", 5.0, 10),
        ("Sun2006_r2_N9",   "tube",   2.0,  9),
        ("Sun2006_r3_N9",   "tube",   3.0,  9),
    ]:
        e_sl = all_ens[("Graphene", geom, "seamless")]
        e_sm = all_ens[("Graphene", geom, "seamed")]
        Pr_sl, Pd_sl, _, _, _, _, _ = solve_all_regimes_vec(r1, N, e_sl, geom)
        Pr_sm, Pd_sm, _, _, _, _, _ = solve_all_regimes_vec(r1, N, e_sm, geom)
        bench[label] = (float(np.median(Pr_sl)), float(np.median(Pd_sl)),
                        float(np.median(Pr_sm)), float(np.median(Pd_sm)))
        print(f"    {label:16s}: Seamless P_rev={bench[label][0]:5.1f}, P_xlk_deg={bench[label][1]:5.1f} GPa | "
              f"Irrad/Seamed P_rev={bench[label][2]:5.1f}, P_xlk_deg={bench[label][3]:5.1f} GPa")
    return all_tables, bench, mono_out, xu_tbl2, outer_eps_rev


# =====================================================================
# SECTION 4: Guest EOS, Exact Multilayer Ripples & N=1 / N>=2 H2 Holding Times
# =====================================================================
HE_V0, HE_B0, HE_BP = 15.84, 0.0165 * EV_A3_TO_GPA, 4.1854  # Cazorla & Boronat (1509.04401 Table II)
H2_A = np.array([1.0683, 19.1824, -36.3776, 28.5165, -10.6068, 1.5224])  # Geng et al. (1010.3392 Eq. 5)


def v_He_of_P(P_gpa, T=T_ROOM):
    kT_gA3 = (KB_J * T) * 1e21
    def P_tot(v):
        if v < HE_V0:
            x = HE_V0 / v
            p_bm = 1.5 * HE_B0 * (x**(7.0/3.0) - x**(5.0/3.0)) * (1.0 + 0.75 * (HE_BP - 4.0) * (x**(2.0/3.0) - 1.0))
        else:
            p_bm = 0.0
        return p_bm + kT_gA3 / v
    return brentq(lambda v: P_tot(v) - P_gpa, 1.5, max(kT_gA3 / P_gpa * 2.0, 20.0), rtol=1e-10)


def _v_H2_Geng(P_gpa):
    rs = brentq(lambda r: 10.0**(np.polyval(H2_A[::-1], r)) - P_gpa, 0.75, 2.15, rtol=1e-11)
    return 2.0 * (4.0 / 3.0) * np.pi * (rs * A0_ANG)**3


_V_DW_35 = 1e24 / (((0.95 + 0.1144 * (350.0**0.3368)) - 0.953) / 3.53 * NA_AVOG)
_H2_THERM_SCALE = _V_DW_35 / _v_H2_Geng(35.0)
_V_DW_03 = 1e24 / (((0.949 + 0.06829 * (1.0 + 11.8 * 3.0)**0.2853) - 0.994) / 3.26 * NA_AVOG)
_B_EFF_H2 = _V_DW_03 - (KB_J * T_ROOM * 1e21) / 0.3


def v_H2_of_P(P_gpa, T=T_ROOM):
    """Experimental 300 K H2 EOS: virial gas (<=0.3 GPa) + Dewaele 0210378 (0.3-35 GPa) + Geng 1010.3392 (>35 GPa)."""
    kT_gA3 = (KB_J * T) * 1e21
    if P_gpa <= 0.3:
        return kT_gA3 / P_gpa + _B_EFF_H2
    elif P_gpa < 5.3:
        n = 0.949 + 0.06829 * (1.0 + 11.8 * 10.0 * P_gpa)**0.2853
        return 1e24 / (((n - 0.994) / 3.26) * NA_AVOG)
    elif P_gpa <= 35.0:
        n = 0.95 + 0.1144 * ((10.0 * P_gpa)**0.3368)
        return 1e24 / (((n - 0.953) / 3.53) * NA_AVOG)
    else:
        return _H2_THERM_SCALE * _v_H2_Geng(P_gpa)


def thermal_ripple_rms_slope(sigma_Nm, r_nm, Kw_Jm4=0.0, T=T_ROOM, kappa_ev=1.44):
    """Exact closed-form harmonic thermal ripple RMS slope:
      <|grad h|^2> = (k_B T / 2*pi) * int_{q_min}^{q_max} q^3 dq / (kappa*q^4 + sigma*q^2 + K_w)
                   = (k_B T / 4*pi) * int_{q_min^2}^{q_max^2} u du / (kappa*u^2 + sigma*u + K_w).
    Fixes the factor-of-2 prefactor bug (4*pi*kappa instead of 2*pi*kappa) and includes
    multilayer vdW elastic-foundation pinning K_w = m_k * C33 / d0 (m_k = 0, 1, 2)."""
    kappa_J = kappa_ev * EV_TO_J
    q_max, q_min = 16.0e9, np.pi / (2.0 * r_nm * 1e-9)
    u1, u2 = q_min**2, q_max**2
    def F(u):
        if Kw_Jm4 == 0.0:
            return np.log(kappa_J * u + sigma_Nm) / kappa_J
        disc = sigma_Nm**2 - 4.0 * kappa_J * Kw_Jm4
        log_part = np.log(kappa_J * u * u + sigma_Nm * u + Kw_Jm4) / (2.0 * kappa_J)
        if disc > 0.0:
            sq = np.sqrt(disc)
            return log_part - (sigma_Nm / (2.0 * kappa_J * sq)) * np.log(
                abs((2.0 * kappa_J * u + sigma_Nm - sq) / (2.0 * kappa_J * u + sigma_Nm + sq))
            )
        elif disc < 0.0:
            sq = np.sqrt(-disc)
            return log_part - (sigma_Nm / (kappa_J * sq)) * np.arctan((2.0 * kappa_J * u + sigma_Nm) / sq)
        else:
            return log_part + sigma_Nm / (kappa_J * (2.0 * kappa_J * u + sigma_Nm))
    val = (KB_J * T / (4.0 * np.pi)) * (F(u2) - F(u1))
    return float(np.sqrt(max(val, 0.0)))


def _fmt_time(s):
    if s < 60.0:
        return f"{s:6.2f} s"
    if s < 3600.0:
        return f"{s/60.0:6.1f} min"
    if s < 86400.0:
        return f"{s/3600.0:6.2f} hr"
    if s < SEC_PER_YR:
        return f"{s/86400.0:6.1f} d"
    return f"{s/SEC_PER_YR:8.2e} yr"


def run_section4_guests(tables, outer_eps_rev):
    print("\n" + "=" * 88)
    print("SECTION 4: Guest EOS, He Tunneling, Exact Multilayer Ripples & N=1 / N>=2 H2 Holding Times")
    print("=" * 88)
    out = {}

    # 4.1 He Arrhenius + parabolic WKB tunneling check
    print("  [4a] Helium Thermal (Arrhenius) & Quantum (WKB) Permeation Lifetimes (r=1 nm, 300 K):")
    m_He = 4.0026 * AMU_TO_KG
    kT_ev = KB_EV * T_ROOM
    for label, Eb_ev, Lb_A in [
        ("Pristine 6-ring (eps=0%)",       10.70, 2.0),
        ("Strained 6-ring (eps=14.6%)",     5.80, 1.8),
        ("Unstrained 7-ring (SW/5-7)",      5.75, 1.8),
        ("Strained 7-ring (eps=14.6%)",     2.80, 1.5),
        ("Tetravacancy pore (Leenaerts08)", 1.04, 1.2),
    ]:
        l_arr = -Eb_ev / (kT_ev * np.log(10.0))
        S_wkb = (np.pi / 2.0) * (Lb_A * 1e-10) * np.sqrt(2.0 * m_He * Eb_ev * EV_TO_J) / HBAR_J_S
        l_wkb = -S_wkb / np.log(10.0)
        l_tau_yr = np.log10(400.0) - (np.log10(4.8e15) + max(l_arr, l_wkb)) - np.log10(SEC_PER_YR)
        print(f"    {label:32s}: Eb={Eb_ev:5.2f} eV | log10(Arrh)={l_arr:6.1f} | log10(WKB)={l_wkb:6.1f} | log10(tau/yr)={l_tau_yr:+6.1f}")
        out[label] = l_tau_yr
    assert out["Strained 7-ring (eps=14.6%)"] > 20.0

    # 4.2 Dense H2 & He EOS + exact excess chemical potential dmu(P) relative to 1 bar
    P_grid = np.geomspace(1e-6, 100.0, 900)
    v_grid = np.array([v_H2_of_P(p) for p in P_grid])
    n_grid = 1.0 / (v_grid * 1e-30)
    dmu_raw = cumulative_trapezoid(v_grid * P_grid, np.log(P_grid), initial=0.0) / EV_A3_TO_GPA
    dmu_grid = dmu_raw - float(np.interp(1e-4, P_grid, dmu_raw))

    print("\n  [4b] Dense H2 & He EOS and Excess Chemical Potential dmu_H2(P) (relative to 1 bar, 300 K):")
    for p in [0.0001, 0.1, 1.0, 5.0, 10.0, 20.0, 40.0]:
        vh = v_He_of_P(p)
        vh2 = v_H2_of_P(p)
        dm = float(np.interp(p, P_grid, dmu_grid))
        print(f"    P={p:7.4f} GPa: v_He={vh:9.3f} A^3 | v_H2={vh2:9.3f} A^3 | dmu_H2={dm:6.3f} eV/H2")

    # 4.3 Exact thermal ripple RMS slope (corrected 1/(4*pi*kappa) + vdW elastic foundation Kw)
    print("\n  [4c] Exact Thermal Ripple RMS Slope (Corrected 1/(4*pi*kappa) + Multilayer vdW Foundation):")
    Kw_1 = (MAT_GRAPHENE["C33"] * 1e9) / (MAT_GRAPHENE["d0"] * 1e-9)  # 1-sided vdW (surface shell of N>=2)
    Kw_2 = 2.0 * Kw_1                                                 # 2-sided vdW (interior shell of N>=3)
    # Cross-check exact closed-form integral against scipy.integrate.quad to < 1e-10
    kappa_J = 1.44 * EV_TO_J
    for Kw_chk in [0.0, Kw_1, Kw_2]:
        for sig_chk in [0.01, 25.0]:
            ex = thermal_ripple_rms_slope(sig_chk, 5.0, Kw_chk)
            q_max, q_min = 16.0e9, np.pi / (2.0 * 5.0e-9)
            num, _ = quad(lambda q: q**3 / (kappa_J * q**4 + sig_chk * q**2 + Kw_chk), q_min, q_max, epsrel=1e-12)
            ref_q = float(np.sqrt(KB_J * T_ROOM / (2.0 * np.pi) * num))
            assert abs(ex - ref_q) / ref_q < 1e-10
    print(f"    (Closed-form integral verified vs scipy.integrate.quad to < 1e-10; K_w1 = C33/d0 = {Kw_1:.2e} J/m^4)")
    for r1 in [1.0, 2.0, 5.0, 10.0]:
        m0_0 = thermal_ripple_rms_slope(0.01, r1, 0.0) * 100.0
        m0_25 = thermal_ripple_rms_slope(25.0, r1, 0.0) * 100.0
        m1_0 = thermal_ripple_rms_slope(0.01, r1, Kw_1) * 100.0
        m2_0 = thermal_ripple_rms_slope(0.01, r1, Kw_2) * 100.0
        m1_25 = thermal_ripple_rms_slope(25.0, r1, Kw_1) * 100.0
        print(f"    r={r1:4.1f} nm: Free N=1 (0.01/25 N/m)={m0_0:5.2f}%/{m0_25:5.2f}% | "
              f"1-sided vdW (0.01/25)={m1_0:5.2f}%/{m1_25:5.2f}% | 2-sided interior (0.01)={m2_0:5.2f}%")

    # 4.4 Monolayer (N=1) H2 Holding-Time Retention P(r, t_hold) (M = 500 MC)
    rho_C = 3.82e19
    nu_0 = 1.0e13
    d0_gr = MAT_GRAPHENE["d0"]

    def decay_monolayer(r_nm, P_init, t_s, ef_eff, mode, g_scale):
        AoV = 3.0 / (r_nm * 1e-9)
        idx = np.searchsorted(P_grid, P_init)
        Pt = np.append(P_grid[:idx], P_init)
        nt = np.append(n_grid[:idx], np.interp(P_init, P_grid, n_grid))
        dmt = np.append(dmu_grid[:idx], np.interp(P_init, P_grid, dmu_grid))
        Gam0 = g_scale * 2.0e10 * np.exp(-(1.0 / KB_EV) * (1.0 / T_ROOM - 1.0 / 295.0))
        if mode == "sieverts":
            gam = Gam0 * np.sqrt(Pt / 1e-4)
        else:
            Gsat = 0.5 * rho_C * nu_0 * np.exp(-ef_eff / kT_ev)
            x = np.exp(np.clip(np.log(Gam0 / Gsat) + 0.5 * dmt / kT_ev, -60.0, 60.0))
            gam = Gsat * (x / (1.0 + x))
        dt_cum = cumulative_trapezoid(1.0 / np.maximum(gam[::-1], 1e-300), -nt[::-1], initial=0.0) / AoV
        return float(Pt[0]) if t_s >= dt_cum[-1] else float(np.interp(t_s, dt_cum, Pt[::-1]))

    print("\n  [4d] Monolayer (N=1) Seamless Sphere Holding H2 at 300 K: Graphene vs h-BN (M=500 MC):")
    rng = np.random.default_rng(7312)
    h2_mono = {}
    for r1 in [1.0, 2.0, 5.0, 10.0]:
        P_gr0 = tables[("Graphene", "sphere", "seamless")][(r1, 1)]["Pr"]
        P_bn0 = tables[("h-BN",     "sphere", "seamless")][(r1, 1)]["Pr"]
        s1h, s1y, lf1s, lf1h, lf1y = [], [], [], [], []
        for _ in range(500):
            gs = float(10.0**rng.uniform(-0.3, 0.3))
            ef = float(np.clip(rng.normal(1.0, 0.1), 0.78, 1.25))
            f_act = float(10.0**rng.uniform(-2.0, 0.0))
            ef_eff = ef + kT_ev * np.log(1.0 / f_act)
            s1h.append(decay_monolayer(r1, P_gr0, SEC_PER_HR, ef_eff, "sieverts", gs))
            s1y.append(decay_monolayer(r1, P_gr0, SEC_PER_YR, ef_eff, "sieverts", gs))
            lf1s.append(decay_monolayer(r1, P_gr0, 1.0,       ef_eff, "langmuir", gs))
            lf1h.append(decay_monolayer(r1, P_gr0, SEC_PER_HR, ef_eff, "langmuir", gs))
            lf1y.append(decay_monolayer(r1, P_gr0, SEC_PER_YR, ef_eff, "langmuir", gs))
        h2_mono[r1] = dict(
            P_gr0=P_gr0, P_bn0=P_bn0,
            siev_1h=np.percentile(s1h, [16, 50, 84]),
            siev_1y=np.percentile(s1y, [16, 50, 84]),
            lf_1s=np.percentile(lf1s, [16, 50, 84]),
            lf_1h=np.percentile(lf1h, [16, 50, 84]),
            lf_1y=np.percentile(lf1y, [16, 50, 84]),
        )
        d = h2_mono[r1]
        print(f"    r={r1:4.1f} nm | h-BN (all t): {P_bn0:5.2f} GPa | Gr (t=0): {P_gr0:5.2f} GPa")
        print(f"      Gr Sieverts (min-leak): 1 hr = {d['siev_1h'][1]:6.3f} [{d['siev_1h'][0]:.3f},{d['siev_1h'][2]:.3f}] | "
              f"1 yr = {d['siev_1y'][1]:6.3f} [{d['siev_1y'][0]:.3f},{d['siev_1y'][2]:.3f}] GPa")
        print(f"      Gr Lang-Fug (nom/corr): 1 s  = {d['lf_1s'][1]:6.3f} | "
              f"1 hr = {d['lf_1h'][1]:6.3f} [{d['lf_1h'][0]:.3f},{d['lf_1h'][2]:.3f}] | "
              f"1 yr = {d['lf_1y'][1]:6.4f} [{d['lf_1y'][0]:.4f},{d['lf_1y'][2]:.4f}] GPa")
    out["h2_mono"] = h2_mono

    # 4.5 NEW: Multilayer (N >= 2) Concentric Incommensurate Graphene H2 Holding Times (Request 2)
    print("\n  [4e] Multilayer (N>=2) Concentric Incommensurate Graphene H2 Holding Times at 300 K (M=500 MC):")
    print("       Exact site-blocking Langmuir-gallery series-resistance master equation across N concentric shells")
    print("       (h-BN N>=2 remains kinetically airtight: E_b ~ 2.9 eV [2303.08001], tau_50% >> 10^20 yr)")

    def eval_multi_h2(r1_nm, N, P_init, E1, dE_flat, dE_well, f_AA, f_act, s_cat, g_scale, mode="master"):
        idx = np.searchsorted(P_grid, P_init)
        Pt = np.append(P_grid[:idx], P_init)
        nt = np.append(n_grid[:idx], np.interp(P_init, P_grid, n_grid))
        dmt = np.append(dmu_grid[:idx], np.interp(P_init, P_grid, dmu_grid))
        AoV = 3.0 / (r1_nm * 1e-9)
        Gam0 = g_scale * 2.0e10 * np.exp(-(1.0 / KB_EV) * (1.0 / T_ROOM - 1.0 / 295.0))
        SA = sum((r1_nm / (r1_nm + (k - 1) * d0_gr))**2 for k in range(2, N + 1))

        if mode == "tbg_100x":
            # Empirical Tong et al. (2603.29342): twisted bilayer = 1/100x monolayer, scaled by radial SA
            SA2 = (r1_nm / (r1_nm + d0_gr))**2
            supp = 100.0 * (SA / SA2)
            Gsat1 = 0.5 * f_act * rho_C * nu_0 * np.exp(-E1 / kT_ev)
            x = np.exp(np.clip(np.log(Gam0 / Gsat1) + 0.5 * dmt / kT_ev, -60.0, 60.0))
            gam = (Gsat1 * x / (1.0 + x)) / supp
        else:
            Gsat_full = 0.5 * rho_C * nu_0 * np.exp(-E1 / kT_ev)
            G1 = s_cat * f_act * Gsat_full
            x = np.exp(np.clip(np.log(Gam0 / (f_act * Gsat_full)) + 0.5 * dmt / kT_ev, -60.0, 60.0))
            theta0 = x / (1.0 + x)
            K_flat = (s_cat * f_act / f_AA) * np.exp(dE_flat / kT_ev)
            ew = np.exp(dE_well / kT_ev)
            gam = (G1 * theta0) / (1.0 + K_flat * SA * ((1.0 - theta0) + ew * theta0))

        dt_cum = cumulative_trapezoid(1.0 / np.maximum(gam[::-1], 1e-300), -nt[::-1], initial=0.0) / AoV
        p1h = float(Pt[0]) if SEC_PER_HR >= dt_cum[-1] else float(np.interp(SEC_PER_HR, dt_cum, Pt[::-1]))
        p1y = float(Pt[0]) if SEC_PER_YR >= dt_cum[-1] else float(np.interp(SEC_PER_YR, dt_cum, Pt[::-1]))
        tau50 = float(np.interp(0.5 * P_init, Pt, dt_cum[::-1]))
        return tau50, p1h, p1y

    rng_m = np.random.default_rng(7312)
    M_h2 = 500
    gs_a = 10.0**rng_m.uniform(-0.3, 0.3, size=M_h2)
    E1_a = np.clip(rng_m.normal(1.0, 0.1, size=M_h2), 0.78, 1.25)
    fact_a = 10.0**rng_m.uniform(-2.0, 0.0, size=M_h2)
    fAA_a = np.clip(rng_m.normal(0.30, 0.04, size=M_h2), 0.18, 0.42)
    dEw_a = np.clip(rng_m.normal(0.30, 0.06, size=M_h2), 0.15, 0.45)        # 2603.29342 Supp Fig 4a (0.30 eV)
    dEf_a = rng_m.uniform(0.0, 0.45, size=M_h2)                             # 2305.03628 (0 rippled -> 0.45 eV flat)
    scat_a = 10.0**rng_m.uniform(np.log10(1.0 / 30.0), 0.0, size=M_h2)      # 2303.08001 (1/30 10L powder -> 1)

    h2_multi = {}
    configs = [(1.0, 2), (1.0, 5), (1.0, 10), (2.0, 2), (2.0, 10), (5.0, 3), (5.0, 10), (10.0, 2), (10.0, 10)]
    for r1, N in configs:
        P0_gr = tables[("Graphene", "sphere", "seamless")][(r1, N)]["Pr"]
        P0_bn = tables[("h-BN",     "sphere", "seamless")][(r1, N)]["Pr"]
        SA_val = sum((r1 / (r1 + (k - 1) * d0_gr))**2 for k in range(2, N + 1))
        eps_s = outer_eps_rev[(r1, N)]
        eps2 = float(eps_s[1])
        eps3 = float(eps_s[2]) if N >= 3 else 0.0

        res_cfg = {}
        for rname, kw in [
            ("zero_well", dict(use_dEw=False, use_dEf=False, use_scat=False, mode="master")),
            ("tbg_100x",  dict(use_dEw=False, use_dEf=False, use_scat=False, mode="tbg_100x")),
            ("well_only", dict(use_dEw=True,  use_dEf=False, use_scat=False, mode="master")),
            ("full_phys", dict(use_dEw=True,  use_dEf=True,  use_scat=True,  mode="master")),
        ]:
            ts, p1hs, p1ys = [], [], []
            for i in range(M_h2):
                dw = dEw_a[i] if kw["use_dEw"] else 0.0
                df = dEf_a[i] if kw["use_dEf"] else 0.0
                sc = scat_a[i] if kw["use_scat"] else 1.0
                t50, p1h, p1y = eval_multi_h2(r1, N, P0_gr, E1_a[i], df, dw, fAA_a[i], fact_a[i], sc, gs_a[i], mode=kw["mode"])
                ts.append(t50); p1hs.append(p1h); p1ys.append(p1y)
            res_cfg[rname] = dict(
                tau50=np.percentile(ts, [16, 50, 84]),
                p1h=np.percentile(p1hs, [16, 50, 84]),
                p1y=np.percentile(p1ys, [16, 50, 84]),
            )
        h2_multi[(r1, N)] = dict(P0_gr=P0_gr, P0_bn=P0_bn, SA=SA_val, eps2=eps2, eps3=eps3, regimes=res_cfg)
        print(f"    r1={r1:4.1f} nm, N={N:2d} | P_rev(Gr/hBN)={P0_gr:5.2f}/{P0_bn:5.2f} GPa | SA={SA_val:4.2f} | eps2={eps2*100:4.2f}%, eps3={eps3*100:4.2f}%")
        for rname, lbl in [
            ("zero_well", "Zero-well ridge (min tau)"),
            ("tbg_100x",  "Emp. 100x TBG (2603.29342)"),
            ("well_only", "Gallery-well (0.30 eV)"),
            ("full_phys", "Full phys (well+vdW flat)"),
        ]:
            rq = res_cfg[rname]
            print(f"      {lbl:27s}: tau50={_fmt_time(rq['tau50'][1]):>10s} [{_fmt_time(rq['tau50'][0]):>10s}, {_fmt_time(rq['tau50'][2]):>10s}] | "
                  f"P(1hr)={rq['p1h'][1]:5.2f} | P(1yr)={rq['p1y'][1]:5.2f} [{rq['p1y'][0]:5.2f},{rq['p1y'][2]:5.2f}] GPa")
    out["h2_multi"] = h2_multi
    return out


# =====================================================================
# SECTION 5: Master Assertions & Self-Verification
# =====================================================================
def main():
    t0 = time.time()
    s1 = run_section1_continuum()
    s2 = run_section2_atomistic()
    tables, bench, mono_out, xu_tbl2, outer_eps_rev = run_section3_multishell(s2)
    s4 = run_section4_guests(tables, outer_eps_rev)

    # 1. Exact 4x error in Xu et al. (2511.17868)
    assert abs(s1["xu_sph_Graphene"] / s1["corr_sph_Graphene"] - 4.0) < 1e-12
    assert abs(s1["xu_sph_h-BN"] / s1["corr_sph_h-BN"] - 4.0) < 1e-12
    assert 315.0 < s1["xu_sph_Graphene"] < 316.0
    assert 279.0 < s1["xu_sph_h-BN"] < 280.0

    # 2. K-point soft mode precedes spherical balloon instability
    assert MAT_GRAPHENE["eps_K"] < s1["eps_bal_sph_Graphene"]
    assert MAT_HBN["eps_K"] < s1["eps_bal_sph_h-BN"]
    assert 51.5 < s1["P_perf_sph_Graphene"] < 52.5
    assert 45.8 < s1["P_perf_sph_h-BN"] < 46.6

    # 3. C60 Kaur benchmark & seamless FvK plateau & Stone-Wales defect localization
    assert 115.0 < s2["C60_LB_Pbst"] < 140.0
    assert 115.0 < s2["C60_brenner_Pbst"] < 150.0
    assert 0.80 < s2["eta_topo_Gr_mean"] < 0.92
    assert 0.78 < s2["eta_topo_hBN_mean"] < 0.90
    assert s2["SW_etaK_Tersoff-LB2010"] < s2["C540_LB_etaK"] - 0.15

    # 4. Request 2 atomistic proof: concentric closed shells have ~1/3 incommensurate AA fraction
    assert 0.25 <= s2["reg12"]["f_vor_mean"] <= 0.42
    assert 0.25 <= s2["reg23"]["f_vor_mean"] <= 0.42
    assert s2["reg12"]["f_open_mean"] > 0.12 and s2["reg23"]["f_open_mean"] > 0.12
    assert s2["reg12"]["f_open_aligned"] > 0.05 and s2["reg23"]["f_open_aligned"] > 0.05

    # 5. Request 1 audit & post-cross-linking hierarchy
    g_sph_sl = tables[("Graphene", "sphere", "seamless")]
    # Reproduce reviewer's audit diagnostics: p_g1 ~ 27 GPa at r1=1, N=10; old vdW / P_rev ~ 2.8x at r1=5, N=10
    assert 24.0 < g_sph_sl[(1.0, 10)]["pg1_vdw"] < 31.0
    assert 2.5 < g_sph_sl[(5.0, 10)]["Pvdw"] / g_sph_sl[(5.0, 10)]["Pr"] < 3.1
    # Realistic phase-collapse + notch weakening stays BELOW the old unphysical vdW extrapolation
    assert g_sph_sl[(1.0, 10)]["Pdeg"] < g_sph_sl[(1.0, 10)]["Pvdw"]
    assert g_sph_sl[(5.0, 10)]["Pdeg"] < g_sph_sl[(5.0, 10)]["Pvdw"]
    # Even optimistic zero-collapse stiff-lock stays < 100 GPa for passively pressurized initially-sp2 walls
    assert g_sph_sl[(1.0, 10)]["Pstf"] < 100.0
    # Non-monotonic reversible sp2 optimum at r1=5 nm (N=3 > N=10)
    assert g_sph_sl[(5.0, 3)]["Pr"] > g_sph_sl[(5.0, 10)]["Pr"]
    # Regime C monolithic sp3 Lame: ideal diamond at r1=1, N=10 exceeds 150 GPa (Rankine), justifying claim narrowing!
    _, Prk_1_10, Pvm_1_10 = mono_out[("Graphene", "sphere", 1.0, 10)]
    assert Prk_1_10 > 150.0 and 95.0 < Pvm_1_10 < 115.0
    # Yet ALL four Xu et al. Table II geometries fail by > 4.5x EVEN as ideal monolithic diamond!
    for tag, d in xu_tbl2.items():
        assert max(d["P_mono_Rank"], d["P_mono_vM"]) < 0.25 * d["P_claim"], f"Unexpected Xu Table II pass: {tag}"

    # 6. Experimental benchmark: Sun 2008 Au/carbon-onion (15-25 GPa)
    assert 15.0 <= bench["Sun2008_r35_N10"][0] <= 30.0
    assert 15.0 <= bench["Sun2008_r5_N10"][0] <= 26.0

    # 7. Monolayer (N=1) H2 1-year material crossover: h-BN beats rippled monolayer graphene by > 10x
    for r1 in [1.0, 2.0, 5.0, 10.0]:
        assert s4["h2_mono"][r1]["P_bn0"] > 10.0 * s4["h2_mono"][r1]["siev_1y"][1]

    # 8. Request 2: N>=2 incommensurate graphene H2 holding-time hierarchy (finite & ordered!)
    hm_1_2 = s4["h2_multi"][(1.0, 2)]["regimes"]
    assert hm_1_2["zero_well"]["tau50"][1] < hm_1_2["tbg_100x"]["tau50"][1]
    assert hm_1_2["tbg_100x"]["tau50"][1] < hm_1_2["well_only"]["tau50"][1]
    assert hm_1_2["well_only"]["tau50"][1] < hm_1_2["full_phys"]["tau50"][1]
    # Zero-well ridge-active N=2 loses most pressure within 1 year, disproving all-timescale impermeability
    assert hm_1_2["zero_well"]["p1y"][1] < 1.0
    # Gallery-trapped / full-phys retains > 90% at 1 year while remaining finite (<< 10^20 yr of h-BN/He)
    assert hm_1_2["well_only"]["p1y"][1] > 0.90 * s4["h2_multi"][(1.0, 2)]["P0_gr"]
    assert hm_1_2["full_phys"]["tau50"][1] < 1e12 * SEC_PER_YR

    elapsed = time.time() - t0
    assert elapsed < 300.0, f"Exceeded 300 s runtime limit: {elapsed:.1f} s"
    print("\n" + "=" * 88)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total wall time: {elapsed:.1f} s (< 300 s limit).")
    print("=" * 88)


if __name__ == "__main__":
    main()
