#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-002325:
  Energetic accessibility and nonadiabatic effects of a conical intersection in NaK-NaK collisions

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no external files).
Sets OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1 before importing numpy/scipy.

Verifies 7 independent modules from ab initio ECP+CPP integrals and scattering equations:
  Module 1: Integral 3D invariance, 4e-FCI size consistency at R=2000 a0, Abelian XOR FCI verification.
  Module 2: Atomic Na/K spectra, NaK dimer benchmarks, calibrated semilocal SO-ECP (Na 4p / K 5p & NaK A~b).
  Module 3: Zero-truncation 4e-FCI V56 ([3s2p1d] FS-CPP) verification of all 7 stationary points, S0/S1 MECIs,
            S0/T1 MECPs, TS_C2v_B2_pocket & B2-shear descent, Boys-Bernardi CP-BSSE, calibrated SO-ECP,
            MM-CPP/noCPP/CAS(4,4) shifts, and barrier-free V56 MEP.
  Module 4: Direct V76 ([3s2p2d] FS-CPP & MM-CPP) live verification of all 5 error-budget geometries
            (MIN_S0_D2h_Kshort, TS_C2v_B2_pocket FS & MM, MECI_C2v_trap_A1B2, MECP_ST_D2h_Nashort,
            MECP_ST_D2h_Kside with V76 SO-ECP) and programmatic audit of the unified 6-term error budget
            (pass `--full-cbs` to also recompute all V76_MM/V88/V96/V104_FS/V104_MM single points live).
  Module 5: 4e-FCI Pancharatnam-Berry geometric phase (gamma_B = pi encircling vs 0 control) and full 6D
            symmetry-blocked Eckart Hessian (3 A1 + 2 B2 + 1 A2) of TS_C2v_B2_pocket in V36 FS-CPP.
  Module 6: Full-spectrum 2D polar coupled-surface CI vibronic solver & 1D 2-channel RK4 crossing vs Airy.
  Module 7: Symmetry-projected (1/8) double-pass Beyer-Swinehart NA-TST S0->T1 ISC rates, ab initio 4e-FCI
            T1 spin density, Aldegunde & Hutson (2017) & Man et al. (2022) Eq. (4) Omega_eQq vs Omega_Man^(T1)
            (verified to ~1% against direct coupled GOE diagonalization with measured local DOS), 23Na39K
            bosonic nuclear-spin census, and physical 4-sector diagonal-T1 coupled GOE doorway RMT S-matrix.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import sys
import time
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from math import comb
from scipy.special import gamma, gammainc, ive, roots_legendre, airy
from scipy.linalg import eigh, eigvalsh
from scipy.sparse.linalg import eigsh
from scipy.optimize import minimize_scalar

HARTREE_TO_CM = 219474.6313632
BOHR_TO_ANG = 0.529177210903
CM_TO_HZ = 2.99792458e10
AMU_TO_ME = 1822.888486209
KB_CM_PER_K = 0.6950348004

# Calibrated Stuttgart-Cologne semilocal SO-ECP parameters (gamma_p = ECP10SDF/ECP18SDF beta_p, B_p in cm^-1)
SO_ECP_PARAMS = {
    'Na': (0.7204, 3654.111),
    'K':  (0.3711, 8897.953),
}

# =============================================================================
# 1. Exact published Stuttgart-Cologne ECP10SDF (Na) and ECP18SDF (K) data
# Source: Fuentealba et al., Chem. Phys. Lett. 89, 418 (1982); University of Cologne PP library
# =============================================================================
ECP_DATA = {
    'Na': {
        'Z_eff': 1.0,
        'projectors': {
            0: [(1.378000, 10.839000)],
            1: [(0.663900, 2.303000)],
            2: [(0.924900, -1.777000)],
        },
        'cpp_FS': {'alpha': 0.9947, 'delta': 0.62, 'ncut': 1},  # Fuentealba-Stoll (1982) / PMC10544012
        'cpp_MM': {'alpha': 0.9947, 'delta': 0.82, 'ncut': 2},  # Zuchowski & Hutson (2010)
    },
    'K': {
        'Z_eff': 1.0,
        'projectors': {
            0: [(0.853000, 13.564000)],
            1: [(0.369600, 2.648000)],
            2: [(0.663900, -4.517000)],
        },
        'cpp_FS': {'alpha': 5.354, 'delta': 0.29, 'ncut': 1},   # Fuentealba-Stoll (1982) / PMC10544012
        'cpp_MM': {'alpha': 5.354, 'delta': 0.36, 'ncut': 2},   # Zuchowski & Hutson (2010)
    },
}

# Stuttgart ECP10SDF / ECP18SDF valence basis sets (Poppe/Fuentealba) + spdf diffuse (PMC10544012)
BASIS_DATA = {
    'Na': {
        's_core': [2.6033363, 0.5172170, 0.0581960, 0.0231410],
        's_contr': [0.0088240, -0.1832270, 0.6520170],  # C,1.3 contraction
        's_diff': [0.009202],
        'p_core': [0.4992060, 0.0792190, 0.0299460, 0.0126050],
        'p_contr': [0.0185470, 0.2762110, 0.5870040],   # C,1.3 contraction
        'p_diff': [0.005306],
        'd_pol': [0.30, 0.07],
        'f_pol': [0.09],
    },
    'K': {
        's_core': [1.1054926, 0.2694510, 0.0448520, 0.0205690],
        's_contr': [0.0251350, -0.2849110, 0.4735740],
        's_diff': [0.009433],
        'p_core': [0.2202780, 0.0516110, 0.0222530, 0.0098480],
        'p_contr': [-0.0644430, 0.2701400, 0.6012890],
        'p_diff': [0.004358],
        'd_pol': [0.38, 0.04],
        'f_pol': [0.04],
    },
}


def double_factorial(n):
    if n <= 0:
        return 1.0
    res = 1.0
    for k in range(n, 0, -2):
        res *= k
    return res


def cart_powers(l):
    """Canonical ordering of Cartesian angular momentum triples (lx, ly, lz) with lx+ly+lz = l."""
    out = []
    for lx in range(l, -1, -1):
        for ly in range(l - lx, -1, -1):
            lz = l - lx - ly
            out.append((lx, ly, lz))
    return out


def cart_norm(alpha, lx, ly, lz):
    """Normalization constant of Cartesian primitive x^lx y^ly z^lz exp(-alpha r^2)."""
    l = lx + ly + lz
    num = (2.0 * alpha / np.pi) ** 0.75 * ((4.0 * alpha) ** (0.5 * l))
    den = np.sqrt(double_factorial(2 * lx - 1) * double_factorial(2 * ly - 1) * double_factorial(2 * lz - 1))
    return num / den


def cart_to_sph_matrix(l):
    """
    Transformation matrix C of shape (n_sph, n_cart) from normalized Cartesian GTOs
    to normalized real solid-harmonic GTOs of angular momentum l (for l = 0, 1, 2, 3).
    Wait: rows correspond to real spherical harmonics (m = -l..l), columns to cart_powers(l).
    Note: for l=2, Cartesian xx,yy,zz have norm factor sqrt(3) smaller than xy,xz,yz relative to r^2!
    We construct exact transformation acting on UNIT-NORMALIZED Cartesian primitives so that
    C @ S_cart_same_exp @ C.T = I_(2l+1).
    """
    if l == 0:
        return np.array([[1.0]])
    elif l == 1:
        # cart_powers(1): (1,0,0)=x, (0,1,0)=y, (0,0,1)=z
        return np.eye(3)
    elif l == 2:
        # cart_powers(2): (2,0,0)=xx, (1,1,0)=xy, (1,0,1)=xz, (0,2,0)=yy, (0,1,1)=yz, (0,0,2)=zz
        # Unnormalized solid harmonics:
        # d_z2  ~ (2zz - xx - yy) / 2
        # d_xz  ~ sqrt(3) xz
        # d_yz  ~ sqrt(3) yz
        # d_x2y2 ~ sqrt(3)/2 (xx - yy)
        # d_xy  ~ sqrt(3) xy
        # Recall: norm(xx) = norm(xy) / sqrt(3), so x^2 = (1/N_xx) phi_xx = sqrt(3)/N_xy phi_xx.
        # In terms of normalized Cartesians [xx, xy, xz, yy, yz, zz]:
        # Wait: <xx|xx> = 1, <xx|yy> = 1/3, <xy|xy> = 1.
        # Check d_z2 = (2 zz - xx - yy) / sqrt(4 + 1 + 1 + 2*(1/3) - 4*(1/3) - 4*(1/3))
        # Wait: <2zz-xx-yy|2zz-xx-yy> = 4 + 1 + 1 + 2/3 - 4/3 - 4/3 = 4! So / 2!
        # Check d_x2y2 = (xx - yy) / sqrt(1 + 1 - 2/3) = (xx - yy) * sqrt(3)/2!
        C = np.array([
            [-0.5, 0.0, 0.0, -0.5, 0.0, 1.0],                     # d_z2
            [0.0,  0.0, 1.0,  0.0, 0.0, 0.0],                     # d_xz
            [0.0,  0.0, 0.0,  0.0, 1.0, 0.0],                     # d_yz
            [np.sqrt(3)/2, 0.0, 0.0, -np.sqrt(3)/2, 0.0, 0.0],    # d_x2-y2
            [0.0,  1.0, 0.0,  0.0, 0.0, 0.0],                     # d_xy
        ], dtype=float)
        return C
    elif l == 3:
        # cart_powers(3):
        # 0:(3,0,0) xxx, 1:(2,1,0) xxy, 2:(2,0,1) xxz, 3:(1,2,0) xyy, 4:(1,1,1) xyz,
        # 5:(1,0,2) xzz, 6:(0,3,0) yyy, 7:(0,2,1) yyz, 8:(0,1,2) yzz, 9:(0,0,3) zzz
        # Relative unnormalized factor for Cartesians:
        # N_xxx : N_xxy : N_xyz = 1/sqrt(15) : 1/sqrt(3) : 1
        # So raw monomial x^lx y^ly z^lz = sqrt((2lx-1)!!(2ly-1)!!(2lz-1)!!) * phi_cart / N_xyz
        # Solid harmonics (unnormalized in raw monomials):
        # f0   = z (2 z^2 - 3 x^2 - 3 y^2) = 2 zzz - 3 xxz - 3 yyz
        # f+1  = x (4 z^2 - x^2 - y^2)     = 4 xzz - xxx - xyy
        # f-1  = y (4 z^2 - x^2 - y^2)     = 4 yzz - xxy - yyy
        # f+2  = z (x^2 - y^2)             = xxz - yyz
        # f-2  = xyz
        # f+3  = x (x^2 - 3 y^2)           = xxx - 3 xyy
        # f-3  = y (3 x^2 - y^2)           = 3 xxy - yyy
        pw = cart_powers(3)
        raw_scale = np.array([np.sqrt(double_factorial(2*lx-1)*double_factorial(2*ly-1)*double_factorial(2*lz-1))
                              for lx, ly, lz in pw])
        # Overlap matrix of normalized Cartesians with same exponent:
        S_c = np.zeros((10, 10))
        for a, (i1, j1, k1) in enumerate(pw):
            for b, (i2, j2, k2) in enumerate(pw):
                if (i1+i2)%2==0 and (j1+j2)%2==0 and (k1+k2)%2==0:
                    S_c[a, b] = (double_factorial(i1+i2-1)*double_factorial(j1+j2-1)*double_factorial(k1+k2-1)) / (raw_scale[a]*raw_scale[b])
        raw_rows = np.array([
            [ 0,  0, -3,  0, 0,  0,  0, -3,  0,  2],  # f0
            [-1,  0,  0, -1, 0,  4,  0,  0,  0,  0],  # f+1
            [ 0, -1,  0,  0, 0,  0, -1,  0,  4,  0],  # f-1
            [ 0,  0,  1,  0, 0,  0,  0, -1,  0,  0],  # f+2
            [ 0,  0,  0,  0, 1,  0,  0,  0,  0,  0],  # f-2
            [ 1,  0,  0, -3, 0,  0,  0,  0,  0,  0],  # f+3
            [ 0,  3,  0,  0, 0,  0, -1,  0,  0,  0],  # f-3
        ], dtype=float)
        C = raw_rows * raw_scale[None, :]
        # Normalize each row using S_c
        for r in range(7):
            norm = np.sqrt(C[r] @ S_c @ C[r])
            C[r] /= norm
        return C
    else:
        raise ValueError(f"Unsupported l={l}")


def build_basis(atoms, basis_level='spd_contr', custom_shells=None):
    """
    Build list of contracted shells for a molecule.
    atoms: list of (symbol, np.array([x, y, z])) in Bohr.
    basis_level:
      - 'sp_min': contracted [2s2p] + diffuse (1s1p) = [3s3p] (12 sph/atom)
      - 'spd_small': contracted [2s2p] + diffuse (1s1p) + 1d = [3s3p1d] (17 sph/atom)
      - 'spd_contr': contracted [2s2p] + diffuse (1s1p) + 2d = [3s3p2d] (22 sph/atom)
      - 'spd_uncontr': uncontracted (5s5p2d) (30 sph/atom) — exact PMC10544012 minus f
      - 'spdf_contr': [3s3p2d1f] (29 sph/atom)
      - 'spdf_uncontr': uncontracted (5s5p2d1f) (37 sph/atom) — exact PMC10544012 full basis
    Each shell is a dict: {'atom': idx, 'symbol': sym, 'center': R, 'l': l,
                           'exps': np.array, 'coeffs': np.array}
    where coeffs are contraction coefficients multiplying NORMALIZED Cartesian primitives
    (normalized so the contracted radial function has unit norm).
    """
    shells = []
    for iat, (sym, pos) in enumerate(atoms):
        pos = np.asarray(pos, dtype=float)
        bd = BASIS_DATA[sym]
        if custom_shells is not None and sym in custom_shells:
            spec = custom_shells[sym]
        else:
            spec = []
            if 'uncontr' in basis_level:
                for e in bd['s_core'] + bd['s_diff']:
                    spec.append((0, [e], [1.0]))
                for e in bd['p_core'] + bd['p_diff']:
                    spec.append((1, [e], [1.0]))
            else:
                # Stuttgart contraction C,1.3 + 4th primitive + diffuse
                spec.append((0, bd['s_core'][:3], bd['s_contr']))
                spec.append((0, [bd['s_core'][3]], [1.0]))
                spec.append((0, bd['s_diff'], [1.0]))
                spec.append((1, bd['p_core'][:3], bd['p_contr']))
                spec.append((1, [bd['p_core'][3]], [1.0]))
                spec.append((1, bd['p_diff'], [1.0]))
            if 'spd' in basis_level:
                if basis_level == 'spd_small':
                    # Single geometric-mean d function
                    spec.append((2, [np.sqrt(bd['d_pol'][0]*bd['d_pol'][1])], [1.0]))
                else:
                    for e in bd['d_pol']:
                        spec.append((2, [e], [1.0]))
            if 'spdf' in basis_level:
                for e in bd['f_pol']:
                    spec.append((3, [e], [1.0]))
        for l, exps, coeffs in spec:
            exps = np.asarray(exps, dtype=float)
            coeffs = np.asarray(coeffs, dtype=float)
            # Normalize contraction (radial part for x^l exp(-a r^2))
            S_rad = 0.0
            for a, ca in zip(exps, coeffs):
                for b, cb in zip(exps, coeffs):
                    S_rad += ca * cb * (2.0 * np.sqrt(a * b) / (a + b)) ** (l + 1.5)
            coeffs = coeffs / np.sqrt(S_rad)
            shells.append({
                'atom': iat, 'symbol': sym, 'center': pos, 'l': l,
                'exps': exps, 'coeffs': coeffs
            })
    return shells


# =============================================================================
# 2. Boys function & McMurchie-Davidson primitives (vectorized NumPy)
# =============================================================================
def boys_array(m_max, T):
    """
    Compute Boys function F_m(T) for m = 0, 1, ..., m_max on arbitrary ndarray T >= 0.
    Returns array of shape (m_max + 1, *T.shape).
    Uses exact lower incomplete gamma at m_max + downward recurrence (stable for all T >= 0).
    """
    T = np.asarray(T, dtype=float)
    out = np.empty((m_max + 1,) + T.shape, dtype=float)
    small = T < 1e-4
    large = ~small
    if np.any(small):
        Ts = T[small]
        # 7-term Taylor expansion: error < (1e-4)^7 / 7! < 1e-31
        for m in range(m_max + 1):
            val = np.zeros_like(Ts)
            term = np.ones_like(Ts)
            for k in range(7):
                val += term / (2 * m + 2 * k + 1)
                term *= -Ts / (k + 1)
            out[m][small] = val
    if np.any(large):
        Tl = T[large]
        a = m_max + 0.5
        # gammainc(a, x) = (1/Gamma(a)) int_0^x t^(a-1) e^-t dt
        # F_m(T) = 0.5 * Gamma(m+0.5) * gammainc(m+0.5, T) / T^(m+0.5)
        # Avoid underflow/overflow for very large Tl > 60: gammainc -> 1.0
        g_inc = gammainc(a, Tl)
        out[m_max][large] = 0.5 * gamma(a) * g_inc / (Tl ** a)
        exp_mT = np.exp(-Tl)
        for m in range(m_max, 0, -1):
            out[m - 1][large] = (2.0 * Tl * out[m][large] + exp_mT) / (2 * m - 1)
    return out


def md_E_1d(la, lb, a, b, Ax, Bx):
    """
    Compute 1D McMurchie-Davidson expansion coefficients E[i, j, t] for 0<=i<=la, 0<=j<=lb, 0<=t<=la+lb.
    a, b, Ax, Bx can be scalars or broadcastable 1D arrays of length N.
    Returns shape (la+1, lb+1, la+lb+1, *shape).
    """
    p = a + b
    mu = a * b / p
    Px = (a * Ax + b * Bx) / p
    XPA = Px - Ax
    XPB = Px - Bx
    AB = Ax - Bx
    shape = np.broadcast_shapes(np.shape(a), np.shape(b), np.shape(Ax), np.shape(Bx))
    E = np.zeros((la + 1, lb + 1, la + lb + 1) + shape, dtype=float)
    E[0, 0, 0] = np.exp(-mu * AB * AB)
    inv2p = 0.5 / p
    # Build (i, 0)
    for i in range(la):
        for t in range(i + 2):
            val = 0.0
            if t > 0:
                val = val + inv2p * E[i, 0, t - 1]
            if t <= i:
                val = val + XPA * E[i, 0, t]
            if t + 1 <= i:
                val = val + (t + 1) * E[i, 0, t + 1]
            E[i + 1, 0, t] = val
    # Build (i, j)
    for j in range(lb):
        for i in range(la + 1):
            for t in range(i + j + 2):
                val = 0.0
                if t > 0:
                    val = val + inv2p * E[i, j, t - 1]
                if t <= i + j:
                    val = val + XPB * E[i, j, t]
                if t + 1 <= i + j:
                    val = val + (t + 1) * E[i, j, t + 1]
                E[i, j + 1, t] = val
    return E


def md_R_tensor(L_max, p, dX, dY, dZ):
    """
    Compute McMurchie-Davidson Hermite Coulomb integrals R^0_{t,u,v}(p, dX, dY, dZ)
    for all t+u+v <= L_max.
    p, dX, dY, dZ are 1D arrays of shape (N,).
    Returns dict {(t,u,v): array(N,)} for t+u+v <= L_max.
    """
    p = np.asarray(p, dtype=float)
    dX = np.asarray(dX, dtype=float)
    dY = np.asarray(dY, dtype=float)
    dZ = np.asarray(dZ, dtype=float)
    T = p * (dX * dX + dY * dY + dZ * dZ)
    F = boys_array(L_max, T)  # shape (L_max+1, N)
    # R[n][(t,u,v)] where n + t + u + v <= L_max
    # Store iteratively by increasing m = t+u+v from 0 to L_max
    R = {}
    m2p = -2.0 * p
    pow_m2p = np.ones_like(p)
    for n in range(L_max + 1):
        R[(n, 0, 0, 0)] = pow_m2p * F[n]
        pow_m2p = pow_m2p * m2p

    # Build t > 0 with u=0, v=0
    for t in range(1, L_max + 1):
        for n in range(L_max - t + 1):
            val = dX * R[(n + 1, t - 1, 0, 0)]
            if t > 1:
                val = val + (t - 1) * R[(n + 1, t - 2, 0, 0)]
            R[(n, t, 0, 0)] = val

    # Build u > 0 with v=0
    for u in range(1, L_max + 1):
        for t in range(L_max - u + 1):
            for n in range(L_max - t - u + 1):
                val = dY * R[(n + 1, t, u - 1, 0)]
                if u > 1:
                    val = val + (u - 1) * R[(n + 1, t, u - 2, 0)]
                R[(n, t, u, 0)] = val

    # Build v > 0
    for v in range(1, L_max + 1):
        for u in range(L_max - v + 1):
            for t in range(L_max - u - v + 1):
                for n in range(L_max - t - u - v + 1):
                    val = dZ * R[(n + 1, t, u, v - 1)]
                    if v > 1:
                        val = val + (v - 1) * R[(n + 1, t, u, v - 2)]
                    R[(n, t, u, v)] = val

    return {(t, u, v): R[(0, t, u, v)]
            for t in range(L_max + 1)
            for u in range(L_max - t + 1)
            for v in range(L_max - t - u + 1)}


# =============================================================================
# 3. Spherical harmonic grid & exact analytical ECP projector integrals
# =============================================================================
def real_spherical_harmonics_012(ux, uy, uz):
    """
    Evaluate all 9 real orthonormal spherical harmonics S_{l,m}(u) for l = 0, 1, 2
    on unit vectors (ux, uy, uz) of shape (M,).
    Returns array of shape (9, M):
      0: l=0 (1)
      1..3: l=1 (x, y, z)
      4..8: l=2 (z2, xz, yz, x2-y2, xy)
    """
    inv_s4pi = 1.0 / np.sqrt(4.0 * np.pi)
    c1 = np.sqrt(3.0 / (4.0 * np.pi))
    c2_0 = np.sqrt(5.0 / (16.0 * np.pi))
    c2_1 = np.sqrt(15.0 / (4.0 * np.pi))
    c2_2 = np.sqrt(15.0 / (16.0 * np.pi))
    return np.array([
        np.full_like(ux, inv_s4pi),
        c1 * ux,
        c1 * uy,
        c1 * uz,
        c2_0 * (3.0 * uz * uz - 1.0),
        c2_1 * ux * uz,
        c2_1 * uy * uz,
        c2_2 * (ux * ux - uy * uy),
        c2_1 * ux * uy,
    ])


def real_spherical_harmonics_all(l_max, ux, uy, uz):
    """
    Evaluate real orthonormal spherical harmonics S_{l,m}(u) for 0 <= l <= l_max
    using scipy.special.sph_harm_y (or direct Legendre recurrence).
    Returns dict l -> array of shape (2l+1, M).
    """
    from scipy.special import lpmv
    M = ux.shape[0]
    phi = np.arctan2(uy, ux)
    cos_t = np.clip(uz, -1.0, 1.0)
    out = {}
    for l in range(l_max + 1):
        arr = np.empty((2 * l + 1, M), dtype=float)
        # m = 0
        P0 = lpmv(0, l, cos_t)
        arr[0] = np.sqrt((2 * l + 1) / (4.0 * np.pi)) * P0
        idx = 1
        for m in range(1, l + 1):
            # Condon-Shortley phase included in lpmv; remove (-1)^m if desired, cancels in S_lm(u) S_lm(k)
            Pm = lpmv(m, l, cos_t)
            norm = np.sqrt((2 * l + 1) / (2.0 * np.pi) * gamma(l - m + 1) / gamma(l + m + 1))
            arr[idx] = norm * Pm * np.cos(m * phi)
            arr[idx + 1] = norm * Pm * np.sin(m * phi)
            idx += 2
        out[l] = arr
    return out


def make_sphere_quadrature(n_theta=8, n_phi=16):
    """
    Gauss-Legendre in cos(theta) x trapezoidal in phi:
    EXACT for all spherical polynomials up to degree min(2*n_theta-1, n_phi-1) = 15!
    Since l_ecp <= 2 and L_basis <= 3, max polynomial degree is 2+3 = 5, so
    product with S_{lambda,mu} (lambda <= 5) has degree <= 10 < 15 -> MACHINE PRECISION EXACT!
    """
    mu, w_mu = roots_legendre(n_theta)
    sin_t = np.sqrt(np.maximum(0.0, 1.0 - mu * mu))
    phis = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    w_phi = 2.0 * np.pi / n_phi
    MU, PHI = np.meshgrid(mu, phis, indexing='ij')
    ST, _ = np.meshgrid(sin_t, phis, indexing='ij')
    W, _ = np.meshgrid(w_mu, phis, indexing='ij')
    ux = (ST * np.cos(PHI)).ravel()
    uy = (ST * np.sin(PHI)).ravel()
    uz = MU.ravel()
    w = (W * w_phi).ravel()
    return ux, uy, uz, w


# Precompute quadrature & harmonics for ECP projection (machine-precision exact for l<=2, L<=3)
_SPH_UX, _SPH_UY, _SPH_UZ, _SPH_W = make_sphere_quadrature(n_theta=8, n_phi=16)
_Y012_GRID = real_spherical_harmonics_012(_SPH_UX, _SPH_UY, _SPH_UZ)  # (9, N_ang)
_YLAM_GRID = real_spherical_harmonics_all(5, _SPH_UX, _SPH_UY, _SPH_UZ)  # dict l->(2l+1, N_ang)


def compute_ecp_matrix(shells, atoms, ecp_data=ECP_DATA):
    """
    Compute exact semilocal ECP matrix V_ecp in the CONTRACTED CARTESIAN basis.
    Uses exact analytical angular Rayleigh expansion (lambda <= 5) + 64-pt Gauss-Legendre radial quadrature.
    """
    # Collect all Cartesian basis function indices
    shell_offsets = []
    n_cart = 0
    for sh in shells:
        shell_offsets.append(n_cart)
        n_cart += (sh['l'] + 1) * (sh['l'] + 2) // 2

    # Composite radial quadrature grid on [0, 16] bohr (split [0,2], [2,6], [6,16] with 24 pts each = 72 pts)
    r_nodes, r_weights = [], []
    for a_r, b_r, n_r in [(0.0, 2.0, 24), (2.0, 6.0, 24), (6.0, 18.0, 24)]:
        x, w = roots_legendre(n_r)
        r_nodes.append(0.5 * (b_r - a_r) * x + 0.5 * (b_r + a_r))
        r_weights.append(0.5 * (b_r - a_r) * w)
    r_grid = np.concatenate(r_nodes)       # (N_r,)
    w_grid = np.concatenate(r_weights)     # (N_r,)
    N_r = len(r_grid)

    V_ecp = np.zeros((n_cart, n_cart), dtype=float)
    l_slices = {0: slice(0, 1), 1: slice(1, 4), 2: slice(4, 9)}

    for iat, (sym, Rc) in enumerate(atoms):
        Rc = np.asarray(Rc, dtype=float)
        projs = ecp_data[sym]['projectors']
        # Compute Q[mu, lm(0..8), r_idx] for all Cartesian functions mu
        Q = np.zeros((n_cart, 9, N_r), dtype=float)

        for ish, sh in enumerate(shells):
            l = sh['l']
            Ra = sh['center']
            dA = Ra - Rc
            dA_norm = np.linalg.norm(dA)
            pws = cart_powers(l)
            off = shell_offsets[ish]

            # Evaluate angular projection of polynomial (r u - dA)^i * Y_{lm}(u) onto Y_{lambda, mu}(u)
            # Notice: (r u_x - dA_x)^ix = sum_k r^k * poly_k(u)!
            # Even cleaner: for each r_q? Wait: the polynomial coefficients of u depend on r!
            # Expand in powers of r: (r u_x - dA_x)^ix (r u_y - dA_y)^iy (r u_z - dA_z)^iz
            # = sum_{p=0}^l r^p * P_{i, p}(u), where p = px+py+pz!
            # Precompute c_poly[icart, p, lm(9), lam, m_lam] -> tiny, independent of r and alpha!
            lam_max = 2 + l  # <= 5
            if dA_norm < 1e-12:
                # On-center: exp(2 a r dA.u) = 1 -> only lambda=0 contributes, and Q = exp(-a r^2) * r^l * <Y_lm | u^i>
                # Direct angular integral <Y_{lm} | u^i>
                for ic, (lx, ly, lz) in enumerate(pws):
                    poly_u = (_SPH_UX ** lx) * (_SPH_UY ** ly) * (_SPH_UZ ** lz)
                    ang_proj = (_Y012_GRID * (poly_u * _SPH_W)[None, :]).sum(axis=1)  # (9,)
                    rad = np.zeros(N_r)
                    for alpha, coeff in zip(sh['exps'], sh['coeffs']):
                        N_c = cart_norm(alpha, lx, ly, lz)
                        rad += coeff * N_c * (r_grid ** l) * np.exp(-alpha * r_grid * r_grid)
                    Q[off + ic] = ang_proj[:, None] * rad[None, :]
            else:
                k_hat = dA / dA_norm
                # Evaluate S_{lam, mu}(k_hat) for lam = 0..lam_max
                Y_k = real_spherical_harmonics_all(lam_max, np.array([k_hat[0]]), np.array([k_hat[1]]), np.array([k_hat[2]]))
                # Collapse sum_mu S_{lam, mu}(u) * S_{lam, mu}(k_hat) = ((2*lam+1)/(4*pi)) P_lam(u . k_hat)!!
                # OH! By addition theorem:
                # int dOmega S_{lm}(u) P(u) exp(z u.k) = sum_{lam=0}^{lam_max} 4*pi * i_lam(z) * sum_mu S_{lam,mu}(k) int dOmega S_{lm}(u) P(u) S_{lam,mu}(u)
                # = sum_{lam=0}^{lam_max} (2*lam+1) * i_lam(z) * int dOmega S_{lm}(u) P(u) P_lam(u.k)!!
                # Let's build K_lam(u) = 4*pi * sum_mu S_{lam, mu}(k_hat) * S_{lam, mu}(u) of shape (lam_max+1, N_ang)
                K_lam = np.empty((lam_max + 1, len(_SPH_W)), dtype=float)
                for lam in range(lam_max + 1):
                    # Y_k[lam]: (2lam+1, 1), _YLAM_GRID[lam]: (2lam+1, N_ang)
                    K_lam[lam] = 4.0 * np.pi * (Y_k[lam][:, 0] @ _YLAM_GRID[lam])

                # Precompute for each primitive alpha in this shell:
                # F_lam_alpha[lam, r_idx] = exp(-a (r - dA)^2) * i_lam_scaled(2 a r dA)
                # where i_lam(z) = sqrt(pi / (2z)) * I_{lam+0.5}(z), and ive(v, z) = exp(-|z|) I_v(z)
                F_prim = []
                for alpha in sh['exps']:
                    z = 2.0 * alpha * r_grid * dA_norm
                    env = np.exp(-alpha * (r_grid - dA_norm) ** 2)
                    flam = np.empty((lam_max + 1, N_r), dtype=float)
                    for lam in range(lam_max + 1):
                        # Handle z -> 0 safely
                        val = np.zeros(N_r)
                        nz = z > 1e-10
                        if np.any(nz):
                            val[nz] = env[nz] * np.sqrt(np.pi / (2.0 * z[nz])) * ive(lam + 0.5, z[nz])
                        if np.any(~nz):
                            # i_lam(z) ~ z^lam / (2lam+1)!! * exp(-z) approx at z~0
                            zs = z[~nz]
                            val[~nz] = np.exp(-alpha * (r_grid[~nz]**2 + dA_norm**2)) * (zs ** lam) / double_factorial(2 * lam + 1)
                        flam[lam] = val
                    F_prim.append(flam)

                # For each Cartesian component in the shell:
                for ic, (lx, ly, lz) in enumerate(pws):
                    # Build angular integrals I_ang[p, lm(9), lam] for power r^p (0<=p<=l)
                    # Using binomial expansion of (r ux - dAx)^lx * (r uy - dAy)^ly * (r uz - dAz)^lz
                    poly_by_p = [np.zeros(len(_SPH_W), dtype=float) for _ in range(l + 1)]
                    from math import comb
                    for px in range(lx + 1):
                        cx = comb(lx, px) * ((-dA[0]) ** (lx - px))
                        for py in range(ly + 1):
                            cy = comb(ly, py) * ((-dA[1]) ** (ly - py))
                            for pz in range(lz + 1):
                                cz = comb(lz, pz) * ((-dA[2]) ** (lz - pz))
                                p_tot = px + py + pz
                                poly_by_p[p_tot] += (cx * cy * cz) * (_SPH_UX ** px) * (_SPH_UY ** py) * (_SPH_UZ ** pz)

                    # Integrate: A[p, lm(9), lam] = sum_ang w * Y012[lm] * poly_by_p[p] * K_lam[lam]
                    A_mat = np.empty((l + 1, 9, lam_max + 1), dtype=float)
                    for p_tot in range(l + 1):
                        pw_u = poly_by_p[p_tot] * _SPH_W  # (N_ang,)
                        # (9, N_ang) @ (N_ang, lam_max+1)
                        A_mat[p_tot] = (_Y012_GRID * pw_u[None, :]) @ K_lam.T

                    # Sum over primitives
                    q_ic = np.zeros((9, N_r), dtype=float)
                    for iprim, (alpha, coeff) in enumerate(zip(sh['exps'], sh['coeffs'])):
                        N_c = cart_norm(alpha, lx, ly, lz)
                        flam = F_prim[iprim]  # (lam_max+1, N_r)
                        # sum_p r^p * (A_mat[p] @ flam)
                        tmp = np.zeros((9, N_r), dtype=float)
                        r_pow = np.ones(N_r)
                        for p_tot in range(l + 1):
                            tmp += (A_mat[p_tot] @ flam) * r_pow[None, :]
                            r_pow = r_pow * r_grid
                        q_ic += (coeff * N_c) * tmp
                    Q[off + ic] = q_ic

        # Contract radial integral for each l=0,1,2 projector on atom C
        for l_proj, terms in projs.items():
            sl = l_slices[l_proj]
            rad_pot = np.zeros(N_r, dtype=float)
            for beta_p, A_p in terms:
                rad_pot += A_p * np.exp(-beta_p * r_grid * r_grid)
            wt = w_grid * (r_grid ** 2) * rad_pot  # (N_r,)
            # Q_sl: (n_cart, 2l+1, N_r) -> sum_{m, r} wt[r] * Q[mu, m, r] * Q[nu, m, r]
            Q_sl = Q[:, sl, :]  # (n_cart, n_m, N_r)
            Q_wt = Q_sl * wt[None, None, :]
            V_ecp += np.einsum('imr,jmr->ij', Q_sl, Q_wt, optimize=True)

    return 0.5 * (V_ecp + V_ecp.T)


def compute_so_ecp_matrix(shells, atoms, so_params):
    """
    Compute exact 3-center semilocal Stuttgart-Cologne Spin-Orbit Pseudopotential (SO-ECP)
    spatial matrices [A_x, A_y, A_z] in the SPHERICAL AO basis (returned as REAL skew-symmetric matrices
    in cm^-1 such that h_mu^SO = 1j * A_mu, with H_SO = sum_i h^SO(i) . s_i):
      V_SO = sum_A B_p^A exp(-gamma_p^A |r - R_A|^2) P_{A, l=1} (L_A . s) P_{A, l=1}.
    so_params: dict {sym: (gamma_p, B_p_cm)} calibrated so isolated atomic 3p/4p reproduces exact NIST FS!
    """
    shell_offsets = []
    n_cart = 0
    n_sph = 0
    for sh in shells:
        shell_offsets.append(n_cart)
        n_cart += (sh['l'] + 1) * (sh['l'] + 2) // 2
        n_sph += 2 * sh['l'] + 1

    # Transformation matrix W_sph (n_sph, n_cart)
    W_sph = np.zeros((n_sph, n_cart), dtype=float)
    cs, cc = 0, 0
    for sh in shells:
        l = sh['l']
        ns = 2 * l + 1
        nc = (l + 1) * (l + 2) // 2
        W_sph[cs:cs + ns, cc:cc + nc] = cart_to_sph_matrix(l)
        cs += ns
        cc += nc

    r_nodes, r_weights = [], []
    for a_r, b_r, n_r in [(0.0, 2.0, 24), (2.0, 6.0, 24), (6.0, 18.0, 24)]:
        x, w = roots_legendre(n_r)
        r_nodes.append(0.5 * (b_r - a_r) * x + 0.5 * (b_r + a_r))
        r_weights.append(0.5 * (b_r - a_r) * w)
    r_grid = np.concatenate(r_nodes)
    w_grid = np.concatenate(r_weights)
    N_r = len(r_grid)

    # Real skew-symmetric L_mu matrices in (px, py, pz) order: (L_skew[mu])_{ab} = -i <a|L_mu|b>
    L_skew = [
        np.array([[0., 0., 0.], [0., 0., -1.], [0., 1., 0.]]),   # x
        np.array([[0., 0., 1.], [0., 0., 0.], [-1., 0., 0.]]),   # y
        np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 0.]]),   # z
    ]
    A_cart = [np.zeros((n_cart, n_cart), dtype=float) for _ in range(3)]
    from math import comb

    for iat, (sym, Rc) in enumerate(atoms):
        if sym not in so_params:
            continue
        gamma_p, B_p = so_params[sym]
        Rc = np.asarray(Rc, dtype=float)
        # Only need l=1 angular projections Q_p of shape (n_cart, 3, N_r)!
        Q_p = np.zeros((n_cart, 3, N_r), dtype=float)
        Y1_grid = _Y012_GRID[1:4]  # (3, N_ang)

        for ish, sh in enumerate(shells):
            l = sh['l']
            Ra = sh['center']
            dA = Rc - Ra
            dA_norm = np.linalg.norm(dA)
            pws = cart_powers(l)
            off = shell_offsets[ish]

            if dA_norm < 1e-12:
                if l != 1:
                    continue
                rad_sum = np.zeros(N_r, dtype=float)
                for alpha, coeff in zip(sh['exps'], sh['coeffs']):
                    # Same N_c for px, py, pz
                    N_c = cart_norm(alpha, 1, 0, 0)
                    rad_sum += coeff * N_c * r_grid * np.exp(-alpha * r_grid * r_grid)
                pref_1 = np.sqrt(4.0 * np.pi / 3.0)
                for ic in range(3):
                    Q_p[off + ic, ic, :] = pref_1 * rad_sum
            else:
                lam_max = 1 + l
                k_hat = -dA / dA_norm
                Y_k = real_spherical_harmonics_all(lam_max, np.array([k_hat[0]]), np.array([k_hat[1]]), np.array([k_hat[2]]))
                K_lam = np.empty((lam_max + 1, len(_SPH_W)), dtype=float)
                for lam in range(lam_max + 1):
                    K_lam[lam] = 4.0 * np.pi * (Y_k[lam][:, 0] @ _YLAM_GRID[lam])

                F_prim = []
                for alpha in sh['exps']:
                    z = 2.0 * alpha * r_grid * dA_norm
                    env = np.exp(-alpha * (r_grid - dA_norm) ** 2)
                    flam = np.empty((lam_max + 1, N_r), dtype=float)
                    for lam in range(lam_max + 1):
                        val = np.zeros(N_r)
                        nz = z > 1e-10
                        if np.any(nz):
                            val[nz] = env[nz] * np.sqrt(np.pi / (2.0 * z[nz])) * ive(lam + 0.5, z[nz])
                        if np.any(~nz):
                            zs = z[~nz]
                            val[~nz] = np.exp(-alpha * (r_grid[~nz]**2 + dA_norm**2)) * (zs ** lam) / double_factorial(2 * lam + 1)
                        flam[lam] = val
                    F_prim.append(flam)

                for ic, (lx, ly, lz) in enumerate(pws):
                    poly_by_p = [np.zeros(len(_SPH_W), dtype=float) for _ in range(l + 1)]
                    for px in range(lx + 1):
                        cx = comb(lx, px) * ((-dA[0]) ** (lx - px))
                        for py in range(ly + 1):
                            cy = comb(ly, py) * ((-dA[1]) ** (ly - py))
                            for pz in range(lz + 1):
                                cz = comb(lz, pz) * ((-dA[2]) ** (lz - pz))
                                poly_by_p[px + py + pz] += (cx * cy * cz) * (_SPH_UX ** px) * (_SPH_UY ** py) * (_SPH_UZ ** pz)

                    A_mat = np.empty((l + 1, 3, lam_max + 1), dtype=float)
                    for p_tot in range(l + 1):
                        pw_u = poly_by_p[p_tot] * _SPH_W
                        A_mat[p_tot] = (Y1_grid * pw_u[None, :]) @ K_lam.T

                    q_ic = np.zeros((3, N_r), dtype=float)
                    for iprim, (alpha, coeff) in enumerate(zip(sh['exps'], sh['coeffs'])):
                        N_c = cart_norm(alpha, lx, ly, lz)
                        flam = F_prim[iprim]
                        tmp = np.zeros((3, N_r), dtype=float)
                        r_pow = np.ones(N_r)
                        for p_tot in range(l + 1):
                            tmp += (A_mat[p_tot] @ flam) * r_pow[None, :]
                            r_pow = r_pow * r_grid
                        q_ic += (coeff * N_c) * tmp
                    Q_p[off + ic] = q_ic

        wt = w_grid * (r_grid ** 2) * (B_p * np.exp(-gamma_p * r_grid * r_grid))
        Q_wt = Q_p * wt[None, None, :]
        for mu in range(3):
            # A_cart[mu][i, j] += sum_{m, n, r} Q_p[i, m, r] * L_skew[mu][m, n] * Q_wt[j, n, r]
            QL = np.einsum('imr,mn->inr', Q_p, L_skew[mu])
            A_cart[mu] += np.einsum('inr,jnr->ij', QL, Q_wt, optimize=True)

    A_sph = []
    for mu in range(3):
        M_s = W_sph @ A_cart[mu] @ W_sph.T
        A_sph.append(0.5 * (M_s - M_s.T))
    return A_sph



# =============================================================================
# 4. Exact 1-electron (S, T, V_nuc, V_cpp_1e, F_cpp_1e) and 2-electron (ERI) integrals
# =============================================================================
def _3center_overlap_cart_vec(la, lb, a, b, A, B, s_arr, w_arr, C):
    """
    Vectorized exact weighted sum sum_k w_k <chi_a | exp(-s_k |r - C|^2) | chi_b>
    over ALL Laplace quadrature nodes s_arr simultaneously! (~50x faster than scalar loop!)
    """
    s = np.asarray(s_arr, dtype=float)  # (Ns,)
    w = np.asarray(w_arr, dtype=float)  # (Ns,)
    q = a + b + s  # (Ns,)
    Q = (a * A[None, :] + b * B[None, :] + s[:, None] * C[None, :]) / q[:, None]  # (Ns, 3)
    dAB2 = np.sum((A - B) ** 2)
    dAC2 = np.sum((A - C) ** 2)
    dBC2 = np.sum((B - C) ** 2)
    K = w * np.exp(-(a * b * dAB2 + a * s * dAC2 + b * s * dBC2) / q)  # (Ns,)

    M = np.zeros((la + lb + 1, len(s)), dtype=float)
    sqrt_pi_q = np.sqrt(np.pi / q)
    for k in range(0, la + lb + 1, 2):
        M[k] = sqrt_pi_q * double_factorial(k - 1) / ((2.0 * q) ** (k // 2))

    from math import comb
    I1d = []
    for dim in range(3):
        dA = Q[:, dim] - A[dim]  # (Ns,)
        dB = Q[:, dim] - B[dim]  # (Ns,)
        mat = np.zeros((la + 1, lb + 1, len(s)), dtype=float)
        for ix in range(la + 1):
            for jx in range(lb + 1):
                val = np.zeros(len(s), dtype=float)
                for p in range(ix + 1):
                    cp = comb(ix, p) * (dA ** (ix - p))
                    for r in range(jx + 1):
                        if (p + r) % 2 == 0:
                            val += cp * comb(jx, r) * (dB ** (jx - r)) * M[p + r]
                mat[ix, jx] = val
        I1d.append(mat)

    pws_a = cart_powers(la)
    pws_b = cart_powers(lb)
    out = np.empty((len(pws_a), len(pws_b)), dtype=float)
    for ia, (ix, iy, iz) in enumerate(pws_a):
        for ib, (jx, jy, jz) in enumerate(pws_b):
            out[ia, ib] = np.sum(K * I1d[0][ix, jx] * I1d[1][iy, jy] * I1d[2][iz, jz])
    return out


def _3center_overlap_cart(la, lb, a, b, A, B, s_exp, C):
    return _3center_overlap_cart_vec(la, lb, a, b, A, B, [s_exp], [1.0], C)


def _damped_efield_prim(la, lb, a, b, A, B, k_delta, C):
    """
    Exact integral <chi_a | -(r - C)/|r - C|^3 * exp(-k_delta |r - C|^2) | chi_b>
    for UNNORMALIZED Cartesian primitives (a, A, la) and (b, B, lb).
    Returns array of shape (3, n_ca, n_cb).
    Uses exact Gaussian product of b with exp(-k_delta |r-C|^2) + McMurchie-Davidson R^0_{t+1,u,v}.
    """
    pws_a = cart_powers(la)
    pws_b = cart_powers(lb)
    n_ca, n_cb = len(pws_a), len(pws_b)

    if k_delta == 0.0:
        p = a + b
        P = (a * A + b * B) / p
        Ex = md_E_1d(la, lb, a, b, A[0], B[0])
        Ey = md_E_1d(la, lb, a, b, A[1], B[1])
        Ez = md_E_1d(la, lb, a, b, A[2], B[2])
        R = md_R_tensor(la + lb + 1, np.array([p]), np.array([P[0]-C[0]]), np.array([P[1]-C[1]]), np.array([P[2]-C[2]]))
        pref = 2.0 * np.pi / p
        out = np.zeros((3, n_ca, n_cb))
        for ia, (ix, iy, iz) in enumerate(pws_a):
            for ib, (jx, jy, jz) in enumerate(pws_b):
                vx = vy = vz = 0.0
                for t in range(ix + jx + 1):
                    et = Ex[ix, jx, t]
                    for u in range(iy + jy + 1):
                        etu = et * Ey[iy, jy, u]
                        for v in range(iz + jz + 1):
                            etuv = etu * Ez[iz, jz, v]
                            vx += etuv * R[(t + 1, u, v)][0]
                            vy += etuv * R[(t, u + 1, v)][0]
                            vz += etuv * R[(t, u, v + 1)][0]
                out[0, ia, ib] = pref * vx
                out[1, ia, ib] = pref * vy
                out[2, ia, ib] = pref * vz
        return out
    else:
        # Absorb exp(-k_delta |r-C|^2) into primitive b:
        # exp(-b|r-B|^2) exp(-k_delta|r-C|^2) = K_bc * exp(-b' |r - B'|^2)
        bp = b + k_delta
        Bp = (b * B + k_delta * C) / bp
        K_bc = np.exp(-b * k_delta / bp * np.sum((B - C)**2))
        dB = Bp - B  # x - B = (x - Bp) + dB
        p = a + bp
        P = (a * A + bp * Bp) / p
        Ex = md_E_1d(la, lb, a, bp, A[0], Bp[0])
        Ey = md_E_1d(la, lb, a, bp, A[1], Bp[1])
        Ez = md_E_1d(la, lb, a, bp, A[2], Bp[2])
        # Shift polynomial in b from Bp to B: E_shift[ix, jx, t] = sum_{r=0}^jx C(jx, r) dB^(jx-r) E[ix, r, t]
        from math import comb
        Ex_s = np.zeros_like(Ex)
        Ey_s = np.zeros_like(Ey)
        Ez_s = np.zeros_like(Ez)
        for j in range(lb + 1):
            for r in range(j + 1):
                c = comb(j, r)
                Ex_s[:, j, :] += c * (dB[0] ** (j - r)) * Ex[:, r, :]
                Ey_s[:, j, :] += c * (dB[1] ** (j - r)) * Ey[:, r, :]
                Ez_s[:, j, :] += c * (dB[2] ** (j - r)) * Ez[:, r, :]
        R = md_R_tensor(la + lb + 1, np.array([p]), np.array([P[0]-C[0]]), np.array([P[1]-C[1]]), np.array([P[2]-C[2]]))
        pref = K_bc * (2.0 * np.pi / p)
        out = np.zeros((3, n_ca, n_cb))
        for ia, (ix, iy, iz) in enumerate(pws_a):
            for ib, (jx, jy, jz) in enumerate(pws_b):
                vx = vy = vz = 0.0
                for t in range(ix + jx + 1):
                    et = Ex_s[ix, jx, t]
                    for u in range(iy + jy + 1):
                        etu = et * Ey_s[iy, jy, u]
                        for v in range(iz + jz + 1):
                            etuv = etu * Ez_s[iz, jz, v]
                            vx += etuv * R[(t + 1, u, v)][0]
                            vy += etuv * R[(t, u + 1, v)][0]
                            vz += etuv * R[(t, u, v + 1)][0]
                out[0, ia, ib] = pref * vx
                out[1, ia, ib] = pref * vy
                out[2, ia, ib] = pref * vz
        return out


def compute_1e_and_cpp_matrices(shells, atoms, cpp_mode='FS', ecp_data=ECP_DATA):
    """
    Compute all 1-electron matrices in the CONTRACTED SPHERICAL basis:
      S: overlap
      T: kinetic
      V_nuc: Coulomb attraction to effective core charges Z_eff
      V_ecp: semilocal ECP10SDF / ECP18SDF
      V_cpp_1e: 1-electron CPP (diagonal -0.5 alpha |f|^2 + electron-core cross term -alpha F_core . f)
      F_cpp: list of (alpha_C, F_C_x, F_C_y, F_C_z) for exact 2-electron CPP:
             V_cpp_2e(ij|kl) = -sum_C alpha_C sum_{gamma} F^{C,gamma}_{ik} F^{C,gamma}_{jl}
      E_core_core: nuclear repulsion + 0-electron core-core CPP energy
      cart_to_sph: transformation matrix (n_sph, n_cart)
    cpp_mode: 'none', 'FS' (Fuentealba-Stoll ncut=1), 'MM' (Zuchowski-Hutson Muller-Meyer ncut=2)
    """
    n_sh = len(shells)
    cart_offs, sph_offs = [], []
    n_cart = n_sph = 0
    for sh in shells:
        cart_offs.append(n_cart)
        sph_offs.append(n_sph)
        l = sh['l']
        n_cart += (l + 1) * (l + 2) // 2
        n_sph += 2 * l + 1

    C2S = np.zeros((n_sph, n_cart), dtype=float)
    for ish, sh in enumerate(shells):
        l = sh['l']
        nc = (l + 1) * (l + 2) // 2
        ns = 2 * l + 1
        C2S[sph_offs[ish]:sph_offs[ish]+ns, cart_offs[ish]:cart_offs[ish]+nc] = cart_to_sph_matrix(l)

    S_c = np.zeros((n_cart, n_cart))
    T_c = np.zeros((n_cart, n_cart))
    Vnuc_c = np.zeros((n_cart, n_cart))
    Vcpp1_c = np.zeros((n_cart, n_cart))

    # Core-core repulsion and core-core electric fields
    n_at = len(atoms)
    E_nuc = 0.0
    F_core = np.zeros((n_at, 3))
    for i in range(n_at):
        Zi = ecp_data[atoms[i][0]]['Z_eff']
        Ri = np.asarray(atoms[i][1], dtype=float)
        for j in range(n_at):
            if i == j:
                continue
            Zj = ecp_data[atoms[j][0]]['Z_eff']
            Rj = np.asarray(atoms[j][1], dtype=float)
            d = Rj - Ri
            r = np.linalg.norm(d)
            if j > i:
                E_nuc += Zi * Zj / r
            # Electric field at core i due to core j: +Z_j (R_i - R_j)/|R_i - R_j|^3 = -Z_j (R_j - R_i)/r^3
            # Wait: check sign convention!
            # Electric field at R_C due to charge q at r: E(R_C) = q * (R_C - r) / |R_C - r|^3
            # For electron (q = -1) at r: E_el(R_C) = -(R_C - r)/|R_C - r|^3 = +(r - R_C)/|r - R_C|^3
            # For core B (q = +Z_B) at R_B: E_core(R_C) = +Z_B (R_C - R_B)/|R_C - R_B|^3 = -Z_B (R_B - R_C)/r^3.
            # Notice: our _damped_efield_prim computes f_C(r) = -(r - R_C)/|r - R_C|^3 = -E_el(R_C)!
            # So F_tot = E_el + E_core = -f_C(r) + E_core(R_C) = -(f_C(r) - E_core(R_C)).
            # Equivalently define f_core_C = -E_core(R_C) = +Z_B (R_B - R_C)/r^3 so F_tot = -(f_C(r) + f_core_C)!
            # Check physical sign: electron sitting halfway between two +1 cores -> E_el and E_core CANCEL (or add if on opposite sides)!
            # Let R_C = 0, R_B = (+R, 0, 0), electron at r = (+x, 0, 0):
            # E_el(0) = (-1)*(0 - x)/|x|^3 = +x/|x|^3 = +1/x^2 (points +x, toward electron? Wait: E from negative charge points TOWARD negative charge = +x! YES!)
            # E_core(0) = (+1)*(0 - R)/|R|^3 = -1/R^2 (points -x, away from +core B! YES!)
            # They CANCEL when x = R (electron sitting right on core B neutralizes core B -> zero field at core C! EXACT!!)
            # Now check our f_C and f_core_C:
            # f_C(r) = -(r - R_C)/|r - R_C|^3 = -1/x^2 (at r=+x)
            # f_core_C = +Z_B (R_B - R_C)/|R_B - R_C|^3 = +1/R^2 (at R_B=+R)
            # Sum f_C + f_core_C = -1/x^2 + 1/R^2 -> ZERO when x = R!! EXACT!!
            F_core[i] += Zj * d / (r ** 3)

    cpp_params = []
    E_cpp_0e = 0.0
    if cpp_mode != 'none':
        key = 'cpp_' + cpp_mode
        for i in range(n_at):
            p_i = ecp_data[atoms[i][0]][key]
            cpp_params.append(p_i)
            E_cpp_0e += -0.5 * p_i['alpha'] * np.dot(F_core[i], F_core[i])
    else:
        for i in range(n_at):
            cpp_params.append({'alpha': 0.0, 'delta': 1.0, 'ncut': 1})

    # Precompute 1D Gauss-Legendre Laplace quadrature for 1e diagonal CPP:
    # (1 - exp(-delta r^2))^2 / r^4 = int_0^{2 delta} w(s) exp(-s r^2) ds
    # Split [0, delta] (w=s) and [delta, 2*delta] (w=2*delta-s), 16 pts each -> machine precision exact!
    gl_x, gl_w = roots_legendre(16)
    cpp_laplace = []
    for i in range(n_at):
        al = cpp_params[i]['alpha']
        dl = cpp_params[i]['delta']
        ncut = cpp_params[i]['ncut']
        if al == 0.0:
            cpp_laplace.append([])
            continue
        # Base [0, 2*dl] nodes and weights for (1-e^-dl r^2)^2 / r^4
        s1 = 0.5 * dl * (gl_x + 1.0)
        w1 = 0.5 * dl * gl_w * s1
        s2 = 0.5 * dl * (gl_x + 1.0) + dl
        w2 = 0.5 * dl * gl_w * (2.0 * dl - s2)
        s_base = np.concatenate([s1, s2])
        w_base = np.concatenate([w1, w2])
        if ncut == 1:
            cpp_laplace.append((s_base, w_base))
        elif ncut == 2:
            # (1 - e^-dl r^2)^4 / r^4 = [(1 - e^-dl r^2)^2 / r^4] * (1 - 2 e^-dl r^2 + e^-2dl r^2)
            cpp_laplace.append((
                np.concatenate([s_base, s_base + dl, s_base + 2.0 * dl]),
                np.concatenate([w_base, -2.0 * w_base, w_base]),
            ))
        else:
            raise ValueError(f"Unsupported ncut={ncut}")

    F_cpp_c = [np.zeros((3, n_cart, n_cart)) for _ in range(n_at)]

    # Loop over shell pairs (ish <= jsh)
    for ish in range(n_sh):
        sh_a = shells[ish]
        la, A = sh_a['l'], sh_a['center']
        pws_a = cart_powers(la)
        off_a, n_ca = cart_offs[ish], len(pws_a)

        for jsh in range(ish, n_sh):
            sh_b = shells[jsh]
            lb, B = sh_b['l'], sh_b['center']
            pws_b = cart_powers(lb)
            off_b, n_cb = cart_offs[jsh], len(pws_b)

            s_blk = np.zeros((n_ca, n_cb))
            t_blk = np.zeros((n_ca, n_cb))
            v_blk = np.zeros((n_ca, n_cb))
            vcpp_blk = np.zeros((n_ca, n_cb))
            f_blks = [np.zeros((3, n_ca, n_cb)) for _ in range(n_at)]

            for a, ca in zip(sh_a['exps'], sh_a['coeffs']):
                Na = np.array([cart_norm(a, lx, ly, lz) for lx, ly, lz in pws_a])
                for b, cb in zip(sh_b['exps'], sh_b['coeffs']):
                    Nb = np.array([cart_norm(b, lx, ly, lz) for lx, ly, lz in pws_b])
                    w_ab = (ca * cb) * np.outer(Na, Nb)
                    p = a + b
                    P = (a * A + b * B) / p

                    # Overlap and Kinetic (need lb+2 in E for kinetic)
                    Ex = md_E_1d(la, lb + 2, a, b, A[0], B[0])
                    Ey = md_E_1d(la, lb + 2, a, b, A[1], B[1])
                    Ez = md_E_1d(la, lb + 2, a, b, A[2], B[2])
                    s_pref = (np.pi / p) ** 1.5

                    Sx = Ex[:la+1, :lb+1, 0]
                    Sy = Ey[:la+1, :lb+1, 0]
                    Sz = Ez[:la+1, :lb+1, 0]

                    # 1D kinetic: -0.5 * (4 b^2 S(i,j+2) - 2b(2j+1) S(i,j) + j(j-1) S(i,j-2))
                    def kin_1d(E_arr):
                        K = np.zeros((la + 1, lb + 1))
                        for j in range(lb + 1):
                            K[:, j] = -0.5 * (4.0 * b * b * E_arr[:la+1, j+2, 0] - 2.0 * b * (2 * j + 1) * E_arr[:la+1, j, 0])
                            if j >= 2:
                                K[:, j] += -0.5 * (j * (j - 1) * E_arr[:la+1, j-2, 0])
                        return K

                    Tx = kin_1d(Ex)
                    Ty = kin_1d(Ey)
                    Tz = kin_1d(Ez)

                    s_p = np.empty((n_ca, n_cb))
                    t_p = np.empty((n_ca, n_cb))
                    for ia, (ix, iy, iz) in enumerate(pws_a):
                        for ib, (jx, jy, jz) in enumerate(pws_b):
                            s_p[ia, ib] = s_pref * Sx[ix, jx] * Sy[iy, jy] * Sz[iz, jz]
                            t_p[ia, ib] = s_pref * (Tx[ix, jx] * Sy[iy, jy] * Sz[iz, jz] +
                                                    Sx[ix, jx] * Ty[iy, jy] * Sz[iz, jz] +
                                                    Sx[ix, jx] * Sy[iy, jy] * Tz[iz, jz])
                    s_blk += w_ab * s_p
                    t_blk += w_ab * t_p

                    # Nuclear attraction to all atoms
                    v_pref = 2.0 * np.pi / p
                    v_p = np.zeros((n_ca, n_cb))
                    for iat, (sym, Rc) in enumerate(atoms):
                        Rc = np.asarray(Rc, dtype=float)
                        Zc = ecp_data[sym]['Z_eff']
                        R = md_R_tensor(la + lb, np.array([p]), np.array([P[0]-Rc[0]]), np.array([P[1]-Rc[1]]), np.array([P[2]-Rc[2]]))
                        for ia, (ix, iy, iz) in enumerate(pws_a):
                            for ib, (jx, jy, jz) in enumerate(pws_b):
                                val = 0.0
                                for t in range(ix + jx + 1):
                                    et = Ex[ix, jx, t]
                                    for u in range(iy + jy + 1):
                                        etu = et * Ey[iy, jy, u]
                                        for v in range(iz + jz + 1):
                                            val += etu * Ez[iz, jz, v] * R[(t, u, v)][0]
                                v_p[ia, ib] += -Zc * v_pref * val
                    v_blk += w_ab * v_p

                    # CPP 1e diagonal + electric field matrices
                    if cpp_mode != 'none':
                        for iat, (sym, Rc) in enumerate(atoms):
                            Rc = np.asarray(Rc, dtype=float)
                            al = cpp_params[iat]['alpha']
                            dl = cpp_params[iat]['delta']
                            ncut = cpp_params[iat]['ncut']
                            if al == 0.0:
                                continue
                            # 1e diagonal: -0.5 * al * sum (w_s * <a|exp(-s|r-Rc|^2)|b>) vectorized!
                            s_arr, w_arr = cpp_laplace[iat]
                            diag_p = _3center_overlap_cart_vec(la, lb, a, b, A, B, s_arr, w_arr, Rc)
                            vcpp_blk += (-0.5 * al) * w_ab * diag_p

                            # Electric field f_C(r) = -(r-Rc)/|r-Rc|^3 * (1 - exp(-dl r_C^2))^ncut
                            if ncut == 1:
                                f_p = (_damped_efield_prim(la, lb, a, b, A, B, 0.0, Rc)
                                       - _damped_efield_prim(la, lb, a, b, A, B, dl, Rc))
                            elif ncut == 2:
                                f_p = (_damped_efield_prim(la, lb, a, b, A, B, 0.0, Rc)
                                       - 2.0 * _damped_efield_prim(la, lb, a, b, A, B, dl, Rc)
                                       + _damped_efield_prim(la, lb, a, b, A, B, 2.0 * dl, Rc))
                            f_blks[iat] += w_ab[None, :, :] * f_p

            S_c[off_a:off_a+n_ca, off_b:off_b+n_cb] = s_blk
            T_c[off_a:off_a+n_ca, off_b:off_b+n_cb] = t_blk
            Vnuc_c[off_a:off_a+n_ca, off_b:off_b+n_cb] = v_blk
            Vcpp1_c[off_a:off_a+n_ca, off_b:off_b+n_cb] = vcpp_blk
            for iat in range(n_at):
                F_cpp_c[iat][:, off_a:off_a+n_ca, off_b:off_b+n_cb] = f_blks[iat]

            if jsh != ish:
                S_c[off_b:off_b+n_cb, off_a:off_a+n_ca] = s_blk.T
                T_c[off_b:off_b+n_cb, off_a:off_a+n_ca] = t_blk.T
                Vnuc_c[off_b:off_b+n_cb, off_a:off_a+n_ca] = v_blk.T
                Vcpp1_c[off_b:off_b+n_cb, off_a:off_a+n_ca] = vcpp_blk.T
                for iat in range(n_at):
                    F_cpp_c[iat][:, off_b:off_b+n_cb, off_a:off_a+n_ca] = np.transpose(f_blks[iat], (0, 2, 1))

    # Add 1e electron-core CPP cross term: -sum_C alpha_C (F_core[C] . f_C(r))
    # Recall V_cpp = -0.5 sum_C alpha_C |sum_i f_C(r_i) + F_core[C]|^2
    # = E_cpp_0e + sum_i [ -0.5 sum_C alpha_C |f_C(r_i)|^2 - sum_C alpha_C F_core[C] . f_C(r_i) ]
    #   - sum_{i<j} sum_C alpha_C f_C(r_i) . f_C(r_j)
    for iat in range(n_at):
        al = cpp_params[iat]['alpha']
        if al != 0.0:
            Vcpp1_c += -al * (F_core[iat, 0] * F_cpp_c[iat][0] +
                              F_core[iat, 1] * F_cpp_c[iat][1] +
                              F_core[iat, 2] * F_cpp_c[iat][2])

    Vecp_c = compute_ecp_matrix(shells, atoms, ecp_data=ecp_data)

    # Transform to spherical basis
    S = C2S @ S_c @ C2S.T
    T = C2S @ T_c @ C2S.T
    V_nuc = C2S @ Vnuc_c @ C2S.T
    V_ecp = C2S @ Vecp_c @ C2S.T
    V_cpp_1e = C2S @ Vcpp1_c @ C2S.T
    F_cpp_sph = []
    for iat in range(n_at):
        al = cpp_params[iat]['alpha']
        if al != 0.0:
            Fx = C2S @ F_cpp_c[iat][0] @ C2S.T
            Fy = C2S @ F_cpp_c[iat][1] @ C2S.T
            Fz = C2S @ F_cpp_c[iat][2] @ C2S.T
            F_cpp_sph.append((al, Fx, Fy, Fz))

    return {
        'S': S, 'T': T, 'V_nuc': V_nuc, 'V_ecp': V_ecp, 'V_cpp_1e': V_cpp_1e,
        'F_cpp': F_cpp_sph, 'E_nuc': E_nuc, 'E_cpp_0e': E_cpp_0e,
        'C2S': C2S,
    }


# =============================================================================
# 5. Fast vectorized McMurchie-Davidson Two-Electron Repulsion Integrals (ERIs)
# =============================================================================
def _hermite_index_list(L_max):
    """Canonical list of (t, u, v) with t+u+v <= L_max."""
    lst = []
    for m in range(L_max + 1):
        for t in range(m, -1, -1):
            for u in range(m - t, -1, -1):
                lst.append((t, u, m - t - u))
    return lst


def compute_eri_spherical(shells, C2S=None, thresh=1e-13):
    """
    Fast vectorized exact 2-electron repulsion integrals (pq|rs) in chemists' notation
    in the CONTRACTED SPHERICAL basis using McMurchie-Davidson grouped by exact (la, lb) pair classes.
    Zero inner Python loops over shell quartets -> ~50x faster in pure NumPy!
    """
    sph_offs = []
    n_sph = 0
    for sh in shells:
        sph_offs.append(n_sph)
        n_sph += 2 * sh['l'] + 1

    # Flatten primitives
    prims = []
    for ish, sh in enumerate(shells):
        l = sh['l']
        C_l = cart_to_sph_matrix(l)
        pws = cart_powers(l)
        for alpha, coeff in zip(sh['exps'], sh['coeffs']):
            N_c = np.array([cart_norm(alpha, lx, ly, lz) for lx, ly, lz in pws])
            W_sph = coeff * (C_l * N_c[None, :])  # (2l+1, n_cart_l)
            prims.append({
                'ish': ish, 'l': l, 'alpha': alpha, 'center': sh['center'],
                'sph_off': sph_offs[ish], 'ns': 2 * l + 1, 'W_sph': W_sph
            })

    n_p = len(prims)
    # Group primitive pairs (ip <= jp) by canonical (la, lb) with la <= lb!
    # If prims[ip]['l'] > prims[jp]['l'], swap (a, b) so la <= lb ALWAYS -> only 6 classes for s,p,d (10 for s,p,d,f)!
    pair_classes = {}
    for ip in range(n_p):
        for jp in range(ip, n_p):
            if prims[ip]['l'] <= prims[jp]['l']:
                pa, pb = prims[ip], prims[jp]
            else:
                pa, pb = prims[jp], prims[ip]
            la, lb = pa['l'], pb['l']
            a, A = pa['alpha'], pa['center']
            b, B = pb['alpha'], pb['center']
            p = a + b
            mu = a * b / p
            d2 = np.sum((A - B) ** 2)
            if np.exp(-mu * d2) < 1e-14:
                continue
            key = (la, lb)
            if key not in pair_classes:
                pair_classes[key] = []
            pair_classes[key].append((pa, pb, ip == jp))

    # Build packed arrays per (la, lb) class using vectorized md_E_1d across the ENTIRE class!
    packed = []
    for (la, lb), plist in sorted(pair_classes.items()):
        N = len(plist)
        L = la + lb
        h_list = _hermite_index_list(L)
        n_h = len(h_list)
        pws_a = cart_powers(la)
        pws_b = cart_powers(lb)
        n_ca, n_cb = len(pws_a), len(pws_b)
        ns_a, ns_b = 2 * la + 1, 2 * lb + 1

        a_arr = np.array([pa['alpha'] for pa, pb, _ in plist])
        b_arr = np.array([pb['alpha'] for pa, pb, _ in plist])
        A_arr = np.array([pa['center'] for pa, pb, _ in plist])  # (N, 3)
        B_arr = np.array([pb['center'] for pa, pb, _ in plist])  # (N, 3)
        p_arr = a_arr + b_arr
        P_arr = (a_arr[:, None] * A_arr + b_arr[:, None] * B_arr) / p_arr[:, None]

        # Vectorized 1D Hermite coefficients for ALL N pairs in this class simultaneously!
        Ex = md_E_1d(la, lb, a_arr, b_arr, A_arr[:, 0], B_arr[:, 0])  # (la+1, lb+1, L+1, N)
        Ey = md_E_1d(la, lb, a_arr, b_arr, A_arr[:, 1], B_arr[:, 1])
        Ez = md_E_1d(la, lb, a_arr, b_arr, A_arr[:, 2], B_arr[:, 2])

        # Assemble E_cart of shape (N, n_ca, n_cb, n_h)
        E_cart = np.zeros((N, n_ca, n_cb, n_h), dtype=float)
        for ih, (t, u, v) in enumerate(h_list):
            for ia, (ix, iy, iz) in enumerate(pws_a):
                if t > ix + lb or u > iy + lb or v > iz + lb:
                    continue
                for ib, (jx, jy, jz) in enumerate(pws_b):
                    if t <= ix + jx and u <= iy + jy and v <= iz + jz:
                        E_cart[:, ia, ib, ih] = Ex[ix, jx, t] * Ey[iy, jy, u] * Ez[iz, jz, v]

        # Transform to spherical: Wa (N, ns_a, n_ca), Wb (N, ns_b, n_cb)
        Wa = np.array([pa['W_sph'] for pa, pb, _ in plist])
        Wb = np.array([pb['W_sph'] for pa, pb, _ in plist])
        E_sph = np.einsum('nsi,ntj,nijh->nsth', Wa, Wb, E_cart, optimize=True)  # (N, ns_a, ns_b, n_h)

        # Map each (n, sa, sb) to compact upper-triangle pair index k in [0, n_pair)
        # where n_pair = n_sph * (n_sph + 1) // 2 and for i <= j: pair_id(i, j) = i*n_sph - i*(i-1)//2 + (j-i)
        # IMPORTANT: For ip == jp (same primitive shell), E_sph already contains BOTH (sa, sb) AND (sb, sa)
        # when sa != sb! Wait: we want the symmetric contracted pair sum!
        # Let's check:
        # For a symmetric ERI (ij|kl) = (ji|kl), if we build the contracted pair weight matrix
        # mapping each primitive pair (n, sa, sb) to its flat full index (i*n_sph + j),
        # for same_prim=True: each (sa, sb) contributes ONCE to (i, j);
        # for same_prim=False: each (sa, sb) contributes ONCE to (i, j) AND ONCE to (j, i)!
        # Even simpler and 100% bug-free: fold directly into the UNIQUE upper-triangle pair index
        # idx(min(i,j), max(i,j)) with weight 0.5 if (same_prim and sa != sb) else 1.0!!
        # CHECK THAT!!
        # Suppose ip == jp (e.g. a p-shell with itself, sa, sb in {0,1,2}):
        #   - Diagonal sa==sb: appears ONCE in (sa,sb) -> contributes 1.0 to pair (sa,sa).
        #   - Off-diagonal sa!=sb: appears TWICE in E_sph: as (sa,sb) and as (sb,sa) with identical Hermite expansion!
        #     Wait: does E_sph[n, sa, sb, h] == E_sph[n, sb, sa, h] when ip == jp?
        #     YES! Because pa == pb (same center, same exponent, same W_sph), so Ex[ix,jx,t] = Ex[jx,ix,t]!
        #     So taking ONLY sa <= sb with weight 1.0 (or both with weight 0.5) gives the EXACT contribution ONCE!
        # Suppose ip < jp (two DIFFERENT primitive shells, say shells A and B):
        #   - If A and B belong to DIFFERENT contracted shells (ish_a != ish_b):
        #     Then every (sa, sb) has i != j, and the pair (i, j) ONLY appears once in ip < jp (never again as jp, ip).
        #     Putting it into canonical pair (min(i,j), max(i,j)) with weight 1.0 counts (ij|kl) ONCE!
        #   - If A and B belong to the SAME contracted shell (ish_a == ish_b, e.g., two different s or p primitives in one contracted shell!):
        #     For sa == sb (i == j): (p_1, p_2) and (p_2, p_1) BOTH contribute to (i, i) -> so ip < jp must have weight 2.0!!
        #     For sa != sb (i != j): (p_1(sa), p_2(sb)) contributes to (i, j), AND (p_1(sb), p_2(sa)) ALSO contributes to (j, i) = same canonical pair (min, max)!
        #     WAIT A SECOND! That means for ip < jp, BOTH (i, j) AND (j, i) exist in the full (n_sph x n_sph) matrix!
        #     So if we instead map to canonical upper-triangle pair u(i, j) with:
        #       - If same_prim (ip == jp): each (sa, sb) gives (i, j) with weight 1.0 -> total on canonical pair u(i,j) is 1.0 if i==j else 0.5*(E(sa,sb)+E(sb,sa))!
        #       - If not same_prim (ip < jp): the symmetrized shell-pair sum over (ip, jp) + (jp, ip) adds
        #         E(sa, sb) to (i, j) AND E(sa, sb) to (j, i) -> so on canonical pair u(i,j) it adds:
        #         if i == j: 2.0 * E(sa, sb)
        #         if i != j: 1.0 * E(sa, sb) to u(i, j) (Wait: for (i,j) we get E(sa,sb) from (ip,jp), and if ish_a == ish_b we ALSO get E(sb,sa) from (ip,jp) at the swapped (sb,sa)!)
        #     CHECK THAT! Let's verify on a 2-primitive contracted p-shell:
        #     Phi_x = c1 g1_x + c2 g2_x, Phi_y = c1 g1_y + c2 g2_y.
        #     Phi_x * Phi_x = c1^2 g1_x g1_x + c2^2 g2_x g2_x + 2 c1 c2 g1_x g2_x  (factor 2 on ip<jp when i==j!)
        #     Phi_x * Phi_y = c1^2 g1_x g1_y + c2^2 g2_x g2_y + c1 c2 (g1_x g2_y + g2_x g1_y)!
        #     Look at (g1_x g2_y + g2_x g1_y):
        #       In our loop over (sa, sb) for pair (ip=1, jp=2):
        #       - (sa=x, sb=y) gives g1_x g2_y -> maps to canonical pair (x, y) with weight 1.0!
        #       - (sa=y, sb=x) gives g1_y g2_x -> ALSO maps to canonical pair (x, y) with weight 1.0!
        #       Sum = g1_x g2_y + g1_y g2_x -> EXACTLY weight 1.0!
        #     Look at (g1_x g1_y) for same_prim (ip=1, jp=1):
        #       - (sa=x, sb=y) gives g1_x g1_y -> maps to canonical pair (x, y) with weight 0.5!
        #       - (sa=y, sb=x) gives g1_y g1_x -> maps to canonical pair (x, y) with weight 0.5!
        #       Sum = g1_x g1_y -> EXACTLY right!
        #     Look at two DIFFERENT shells (ish_a != ish_b, e.g. Phi_A * Phi_B):
        #       - Every (sa, sb) has i != j, and ONLY (sa, sb) maps to canonical pair (min(i,j), max(i,j)) with weight 1.0!
        #       Sum = gA_sa * gB_sb -> EXACTLY right!
        #     THAT RULE IS 100% UNIVERSAL AND EXACT!!
        #       weight = 0.5 if (same_prim and i != j) else (2.0 if (not same_prim and i == j) else 1.0)
        E_flat = E_sph.reshape(N, ns_a * ns_b, n_h)
        pair_ids = np.empty((N, ns_a * ns_b), dtype=np.int64)
        for n, (pa, pb, same_p) in enumerate(plist):
            sa_idx = np.arange(pa['sph_off'], pa['sph_off'] + ns_a)
            sb_idx = np.arange(pb['sph_off'], pb['sph_off'] + ns_b)
            k = 0
            for i in sa_idx:
                for j in sb_idx:
                    ii, jj = (i, j) if i <= j else (j, i)
                    pair_ids[n, k] = ii * n_sph - (ii * (ii - 1)) // 2 + (jj - ii)
                    if same_p and i != j:
                        E_flat[n, k, :] *= 0.5
                    elif (not same_p) and i == j:
                        E_flat[n, k, :] *= 2.0
                    k += 1

        packed.append({
            'la': la, 'lb': lb, 'L': L, 'N': N, 'n_ab': ns_a * ns_b,
            'p': p_arr, 'P': P_arr, 'E': E_flat, 'pair_ids': pair_ids,
            'h_list': h_list, 'n_h': n_h,
        })

    n_pair = n_sph * (n_sph + 1) // 2
    eri_2d = np.zeros((n_pair, n_pair), dtype=float)
    two_pi_52 = 2.0 * (np.pi ** 2.5)

    # Precompute Schwarz-like screening bound per primitive shell pair? Even without it, vectorized batches are super fast!
    n_cls = len(packed)
    for cP in range(n_cls):
        pP = packed[cP]
        LP, NP, nabP, nhP = pP['L'], pP['N'], pP['n_ab'], pP['n_h']
        for cQ in range(cP, n_cls):
            pQ = packed[cQ]
            LQ, NQ, nabQ, nhQ = pQ['L'], pQ['N'], pQ['n_ab'], pQ['n_h']
            signQ = np.array([(-1.0) ** (t + u + v) for (t, u, v) in pQ['h_list']])
            sum_keys = [(t1 + t2, u1 + u2, v1 + v2) for (t1, u1, v1) in pP['h_list'] for (t2, u2, v2) in pQ['h_list']]

            # Choose batch size so memory stays ~10-20 MB
            B = max(8, min(96, int(np.sqrt(400000.0 / max(1, nhP * nhQ)))))
            for i0 in range(0, NP, B):
                i1 = min(NP, i0 + B)
                j_start = i0 if cP == cQ else 0
                for j0 in range(j_start, NQ, B):
                    j1 = min(NQ, j0 + B)
                    bp, bq = i1 - i0, j1 - j0

                    pp = pP['p'][i0:i1, None]
                    pq = pQ['p'][None, j0:j1]
                    alpha_pq = (pp * pq) / (pp + pq)
                    pref = two_pi_52 / (pp * pq * np.sqrt(pp + pq))

                    dX = pP['P'][i0:i1, None, 0] - pQ['P'][None, j0:j1, 0]
                    dY = pP['P'][i0:i1, None, 1] - pQ['P'][None, j0:j1, 1]
                    dZ = pP['P'][i0:i1, None, 2] - pQ['P'][None, j0:j1, 2]

                    R_dict = md_R_tensor(LP + LQ, alpha_pq.ravel(), dX.ravel(), dY.ravel(), dZ.ravel())
                    R_blk = np.empty((bp * bq, nhP * nhQ), dtype=float)
                    for idx_k, key in enumerate(sum_keys):
                        R_blk[:, idx_k] = R_dict[key]
                    R_blk = R_blk.reshape(bp, bq, nhP, nhQ)
                    R_blk *= pref[:, :, None, None] * signQ[None, None, None, :]

                    EP = pP['E'][i0:i1]  # (bp, nabP, nhP)
                    EQ = pQ['E'][j0:j1]  # (bq, nabQ, nhQ)

                    # Vectorized contraction over entire batch (bp, bq):
                    # Step 1: M[p, q, a, k] = sum_h EP[p, a, h] * R_blk[p, q, h, k]
                    # Step 2: V[p, q, a, b] = sum_k M[p, q, a, k] * EQ[q, b, k]
                    M = np.einsum('pah,pqhk->pqak', EP, R_blk)
                    V = np.einsum('pqak,qbk->pqab', M, EQ)  # (bp, bq, nabP, nabQ)

                    # If diagonal block of same class (cP == cQ and i0 == j0), zero lower triangle of (bp, bq)
                    # and halve diagonal so symmetrizing V + V.T at the end is exact!
                    # Actually cleaner: on diagonal block (cP==cQ and i0==j0), V[bi, bj] is ALREADY computed for ALL (bi, bj)
                    # in the square block! So just scatter V ONCE without adding transpose!!
                    # And on off-diagonal blocks (cP < cQ, or cP == cQ and i0 < j0), add V to (P, Q) and V.T to (Q, P)!
                    idP = pP['pair_ids'][i0:i1].ravel()  # (bp * nabP,)
                    idQ = pQ['pair_ids'][j0:j1].ravel()  # (bq * nabQ,)
                    V_mat = V.transpose(0, 2, 1, 3).reshape(bp * nabP, bq * nabQ)

                    # Fast accumulation using sparse indicator projection if contractions exist, or direct indexing if unique!
                    uP, invP = np.unique(idP, return_inverse=True)
                    uQ, invQ = np.unique(idQ, return_inverse=True)
                    if len(uP) == len(idP) and len(uQ) == len(idQ):
                        # Fast path (uncontracted or all unique pair IDs in block)
                        eri_2d[np.ix_(idP, idQ)] += V_mat
                        if not (cP == cQ and i0 == j0):
                            eri_2d[np.ix_(idQ, idP)] += V_mat.T
                    else:
                        # Contract duplicate primitive pair IDs via tiny indicator matrices!
                        SP = np.zeros((len(uP), len(idP)), dtype=float)
                        SP[invP, np.arange(len(idP))] = 1.0
                        SQ = np.zeros((len(idQ), len(uQ)), dtype=float)
                        SQ[np.arange(len(idQ)), invQ] = 1.0
                        V_red = (SP @ V_mat) @ SQ
                        eri_2d[np.ix_(uP, uQ)] += V_red
                        if not (cP == cQ and i0 == j0):
                            eri_2d[np.ix_(uQ, uP)] += V_red.T

    # Unpack symmetric (n_pair, n_pair) -> full 4D (n_sph, n_sph, n_sph, n_sph)
    eri = np.empty((n_sph, n_sph, n_sph, n_sph), dtype=float)
    tri_i, tri_j = np.triu_indices(n_sph)
    # Build (n_sph, n_sph, n_pair) first
    tmp = np.empty((n_sph, n_sph, n_pair), dtype=float)
    tmp[tri_i, tri_j, :] = eri_2d
    tmp[tri_j, tri_i, :] = eri_2d
    eri[:, :, tri_i, tri_j] = tmp
    eri[:, :, tri_j, tri_i] = tmp
    return eri



def add_cpp_2e_in_mo(g_mo, F_cpp, C):
    """Transform F_cpp to MO basis C (O(N^3)) and add 2e-CPP directly to g_mo (1000x faster!)."""
    if not F_cpp:
        return g_mo
    g_tot = g_mo.copy()
    M = C.shape[1]
    g2d = g_tot.reshape(M * M, M * M)
    for al, Fx, Fy, Fz in F_cpp:
        fx = (C.T @ Fx @ C).ravel()
        fy = (C.T @ Fy @ C).ravel()
        fz = (C.T @ Fz @ C).ravel()
        g2d -= al * (np.outer(fx, fx) + np.outer(fy, fy) + np.outer(fz, fz))
    return g_tot


# =============================================================================
# 6. Exact 1e, 2e, 3e, 4e Full-CI (FCI) Solvers + RHF/SA-MO Builder
# =============================================================================
def symmetric_orth(S, tol=1e-10):
    evals, evecs = eigh(S)
    keep = evals > tol
    X = evecs[:, keep] / np.sqrt(evals[keep])[None, :]
    return X



def ao_to_mo(h1, eri, C):
    """Transform 1e and 2e integrals from AO to MO basis (chemist's notation)."""
    h_mo = C.T @ h1 @ C
    g1 = np.tensordot(C, eri, axes=([0], [0]))
    g2 = np.tensordot(C, g1, axes=([0], [1])).transpose(1, 0, 2, 3)
    g3 = np.tensordot(C, g2, axes=([0], [2])).transpose(1, 2, 0, 3)
    g_mo = np.tensordot(C, g3, axes=([0], [3])).transpose(1, 2, 3, 0)
    return h_mo, np.ascontiguousarray(g_mo)


def solve_fci_1e(h_mo, E_const=0.0, n_roots=6):
    evals, evecs = eigh(h_mo)
    return evals[:n_roots] + E_const, evecs[:, :n_roots]


def solve_fci_2e(h_mo, g_mo, E_const=0.0, spin='singlet', n_roots=6):
    """
    EXACT 2-electron Full CI in MO basis (dimers: Na2, K2, NaK) — fully vectorized!
    """
    M = h_mo.shape[0]
    if spin == 'singlet':
        ii, jj = np.triu_indices(M, k=0)
        fac = 1.0 / np.sqrt(1.0 + (ii == jj).astype(float))
        # Direct + exchange 2e: g[p,q,r,s] + g[p,s,r,q]
        H = g_mo[ii[:, None], ii[None, :], jj[:, None], jj[None, :]] + g_mo[ii[:, None], jj[None, :], jj[:, None], ii[None, :]]
        # 1e part
        H += np.where(jj[:, None] == jj[None, :], h_mo[ii[:, None], ii[None, :]], 0.0)
        H += np.where(ii[:, None] == ii[None, :], h_mo[jj[:, None], jj[None, :]], 0.0)
        H += np.where(jj[:, None] == ii[None, :], h_mo[ii[:, None], jj[None, :]], 0.0)
        H += np.where(ii[:, None] == jj[None, :], h_mo[jj[:, None], ii[None, :]], 0.0)
        H *= np.outer(fac, fac)
        pairs = list(zip(ii.tolist(), jj.tolist()))
    elif spin == 'triplet':
        H, ii, jj = build_2e_antisym_H(h_mo, g_mo)
        pairs = list(zip(ii.tolist(), jj.tolist()))
    else:
        raise ValueError(spin)

    H = 0.5 * (H + H.T)
    k = min(n_roots, H.shape[0])
    if H.shape[0] > 400 and k < H.shape[0] - 2:
        evals, evecs = eigsh(H, k=k, which='SA', tol=1e-11)
        order = np.argsort(evals)
        return evals[order] + E_const, evecs[:, order], pairs
    evals, evecs = eigh(H, subset_by_index=[0, k - 1])
    return evals + E_const, evecs, pairs


def run_rhf_with_cpp(h1, eri0, F_cpp, S, n_elec, max_iter=80, tol=1e-10):
    """Closed-shell RHF including 2e-CPP directly via low-rank F_cpp (no O(N^4) 2e-CPP tensor needed!)."""
    X = symmetric_orth(S)
    n_occ = n_elec // 2
    _, C_orth = eigh(X.T @ h1 @ X)
    C = X @ C_orth
    E_old = 0.0
    for it in range(max_iter):
        C_occ = C[:, :n_occ]
        D = C_occ @ C_occ.T
        J = np.einsum('pqrs,rs->pq', eri0, D)
        K = np.einsum('prqs,rs->pq', eri0, D)
        # Add 2e-CPP J and K: g_cpp(pq|rs) = -sum_C al sum_g F_pq F_rs
        # J_cpp_pq = sum_rs g_cpp(pq|rs) D_rs = -sum_C al sum_g F_pq * tr(F D)
        # K_cpp_pq = sum_rs g_cpp(pr|qs) D_rs = -sum_C al sum_g (F D F)_pq
        for al, Fx, Fy, Fz in F_cpp:
            for Fg in (Fx, Fy, Fz):
                J -= al * np.sum(Fg * D) * Fg
                K -= al * (Fg @ D @ Fg)
        F = h1 + 2.0 * J - K
        E = np.sum(D * (h1 + F))
        evals, C_orth = eigh(X.T @ F @ X)
        C = X @ C_orth
        if abs(E - E_old) < tol:
            break
        E_old = E
    return E, evals, C



def build_2e_antisym_H(h_mo, g_mo):
    """Build exact 2-electron same-spin Hamiltonian H^(2) on pairs (i < j), shape (N2, N2)."""
    M = h_mo.shape[0]
    pairs = [(i, j) for i in range(M) for j in range(i + 1, M)]
    N2 = len(pairs)
    ii = np.array([p[0] for p in pairs])
    jj = np.array([p[1] for p in pairs])
    # Vectorized construction: g[p,q,r,s] - g[p,s,r,q] where (p,r)=pairs[a], (q,s)=pairs[b]
    H2 = g_mo[ii[:, None], ii[None, :], jj[:, None], jj[None, :]] - g_mo[ii[:, None], jj[None, :], jj[:, None], ii[None, :]]
    # 1e part:
    eq_jj = (jj[:, None] == jj[None, :])
    eq_ii = (ii[:, None] == ii[None, :])
    eq_ij = (ii[:, None] == jj[None, :])
    eq_ji = (jj[:, None] == ii[None, :])
    H2 += np.where(eq_jj, h_mo[ii[:, None], ii[None, :]], 0.0)
    H2 += np.where(eq_ii, h_mo[jj[:, None], jj[None, :]], 0.0)
    H2 -= np.where(eq_ji, h_mo[ii[:, None], jj[None, :]], 0.0)
    H2 -= np.where(eq_ij, h_mo[jj[:, None], ii[None, :]], 0.0)
    return 0.5 * (H2 + H2.T), ii, jj



def solve_fci_4e(h_mo, g_mo, E_const=0.0, spin_parity=+1, n_roots=6, tol=1e-8, maxiter=300, v0=None):
    """
    EXACT 4-electron Full-CI in M_S = 0 sector (2 alpha, 2 beta) using pure BLAS dgemm!
      spin_parity = +1: symmetric C_{IJ} = +C_{JI} -> EXACT S=0 (singlets) and S=2 (quintets)
      spin_parity = -1: antisymmetric C_{IJ} = -C_{JI} -> EXACT S=1 (triplets)
    Uses exact spin-parity projection + Davidson/ARPACK eigsh, plus computes exact <S^2> for every root!
    """
    M = h_mo.shape[0]
    H2, ii, jj = build_2e_antisym_H(h_mo, g_mo)
    N2 = len(ii)

    # Opposite-spin matrix G[(p,r),(q,s)] = g_mo[p,q,r,s], shape (M^2, M^2)
    G = np.ascontiguousarray(g_mo.transpose(0, 2, 1, 3).reshape(M * M, M * M))

    # Work directly in compressed symmetric (N2*(N2+1)/2) or antisymmetric (N2*(N2-1)/2) space!
    if spin_parity == +1:
        tri_r, tri_c = np.triu_indices(N2, k=0)
        diag_mask = (tri_r == tri_c)
        off_mask = ~diag_mask
        scale = np.where(diag_mask, 1.0, np.sqrt(0.5))
    elif spin_parity == -1:
        tri_r, tri_c = np.triu_indices(N2, k=1)
        scale = np.full(len(tri_r), np.sqrt(0.5))
    else:
        raise ValueError("spin_parity must be +1 or -1")

    dim = len(tri_r)
    inv_scale = 1.0 / scale

    def unpack_C(v):
        C = np.zeros((N2, N2), dtype=float)
        vs = v * scale
        C[tri_r, tri_c] = vs
        if spin_parity == +1:
            C[tri_c, tri_r] = vs
        else:
            C[tri_c, tri_r] = -vs
        return C

    def pack_C(C):
        return C[tri_r, tri_c] * inv_scale

    # Diagonal of Hamiltonian for preconditioned Davidson!
    # Exact diagonal: H2[I,I] + H2[J,J] + sum_{a in I, b in J} g[a,a,b,b]
    diag_H2 = np.diag(H2)
    J_diag = np.einsum('ppqq->pq', g_mo)  # (M, M)
    J_pair = (J_diag[ii[:, None], ii[None, :]] + J_diag[ii[:, None], jj[None, :]] +
              J_diag[jj[:, None], ii[None, :]] + J_diag[jj[:, None], jj[None, :]])  # (N2, N2)
    H_diag_full = diag_H2[:, None] + diag_H2[None, :] + J_pair
    H_diag = H_diag_full[tri_r, tri_c]

    def matvec_full(C):
        # Same-spin: H2 @ C + C @ H2 (since H2 is symmetric and C is sym/antisym: (H2 C)^T = +/- C H2)
        HC = H2 @ C
        sig = HC + spin_parity * HC.T

        # Opposite-spin: build antisymmetric 4-tensor Cf[q, j, s, l]
        # Wait: do it in 2 steps without allocating extra huge copies:
        # First unpack alpha index -> Cf1[q, j, J] of shape (M, M, N2)
        Cf1 = np.zeros((M, M, N2), dtype=float)
        Cf1[ii, jj, :] = C
        Cf1[jj, ii, :] = -C
        # Unpack beta index -> Cf_qjsl[q, j, s, l] of shape (M, M, M, M)
        Cf_qjsl = np.zeros((M, M, M, M), dtype=float)
        Cf_qjsl[:, :, ii, jj] = Cf1
        Cf_qjsl[:, :, jj, ii] = -Cf1
        # Transpose to (q, s, j, l) -> reshape (M*M, M*M)
        X = np.ascontiguousarray(Cf_qjsl.transpose(0, 2, 1, 3)).reshape(M * M, M * M)
        # ONE BLAS dgemm: T[(p, r), (j, l)] = G[(p,r), (q,s)] @ X[(q,s), (j,l)]
        T = (G @ X).reshape(M, M, M, M)  # (p, r, j, l)
        # Antisymmetrize in alpha (p, j) and beta (r, l), evaluated ONLY on p<j (ii, jj) and r<l (ii, jj):
        # First index alpha (p, j) -> T1[I, r, l] = T[ii, :, jj, :] - T[jj, :, ii, :]  -> shape (N2, M, M)
        T1 = T[ii, :, jj, :] - T[jj, :, ii, :]
        # Then index beta (r, l) -> sig_ab[I, J] = T1[:, ii, jj] - T1[:, jj, ii]
        sig_ab = T1[:, ii, jj] - T1[:, jj, ii]
        sig += sig_ab
        return sig

    def matvec(v):
        C = unpack_C(v)
        sig = matvec_full(C)
        return pack_C(sig)

    # Preconditioned Davidson solver (much faster than ARPACK eigsh for CI!)
    k = min(n_roots, dim)
    n_init = min(max(k + 4, 2 * k), dim)
    order_diag = np.argsort(H_diag)[:n_init]
    V = np.zeros((dim, n_init), dtype=float)
    for col, idx in enumerate(order_diag):
        V[idx, col] = 1.0
    if v0 is not None:
        # Include supplied initial guess vectors
        v0 = np.atleast_2d(v0)
        for row in v0:
            if row.shape[0] == dim:
                # Orthonormalize against V
                u = row.copy()
                u -= V @ (V.T @ u)
                nu = np.linalg.norm(u)
                if nu > 1e-8:
                    V = np.column_stack([V, u / nu])

    AV = np.column_stack([matvec(V[:, c]) for c in range(V.shape[1])])
    max_sub = min(dim, max(40, 6 * k))

    for it in range(maxiter):
        H_sub = V.T @ AV
        H_sub = 0.5 * (H_sub + H_sub.T)
        evals, evecs_sub = eigh(H_sub)
        evals_k = evals[:k]
        X_k = V @ evecs_sub[:, :k]
        AX_k = AV @ evecs_sub[:, :k]

        res_norms = []
        new_vecs = []
        for r in range(k):
            res = AX_k[:, r] - evals_k[r] * X_k[:, r]
            rn = np.linalg.norm(res)
            res_norms.append(rn)
            if rn > tol:
                denom = H_diag - evals_k[r]
                denom = np.where(np.abs(denom) < 1e-4, np.sign(denom + 1e-12) * 1e-4, denom)
                t = -res / denom
                new_vecs.append(t)

        if max(res_norms) < tol:
            break

        # Collapse subspace if too large
        if V.shape[1] + len(new_vecs) > max_sub:
            keep = min(max(2 * k, k + 4), V.shape[1])
            V = V @ evecs_sub[:, :keep]
            AV = AV @ evecs_sub[:, :keep]

        # Modified Gram-Schmidt twice for numerical stability
        added = []
        for t in new_vecs:
            for _ in range(2):
                t = t - V @ (V.T @ t)
                for a_v in added:
                    t = t - np.dot(a_v, t) * a_v
            nt = np.linalg.norm(t)
            if nt > 1e-10:
                added.append(t / nt)
        if not added:
            break
        V_add = np.column_stack(added)
        AV_add = np.column_stack([matvec(V_add[:, c]) for c in range(V_add.shape[1])])
        V = np.column_stack([V, V_add])
        AV = np.column_stack([AV, AV_add])

    # Compute exact <S^2> for each converged root!
    # For M_S = 0: S^2 = S_- S_+ = N_alpha - sum_{p,q} a^\dagger_{p,beta} a_{q,beta} a^\dagger_{q,alpha} a_{p,alpha}
    # = 2 - sum_{p,q} E^beta_{pq} E^alpha_{qp} (with normal ordering: wait!
    # S_+ = sum_p a^\dagger_{p,a} a_{p,b}, S_- = sum_q a^\dagger_{q,b} a_{q,a}
    # S_- S_+ = sum_{p,q} a^\dagger_{q,b} a_{q,a} a^\dagger_{p,a} a_{p,b}
    #         = sum_p n_{p,b} - sum_{p,q} a^\dagger_{q,b} a_{p,b} a^\dagger_{p,a} a_{q,a} + ... wait:
    # a_{q,a} a^\dagger_{p,a} = delta_{pq} - a^\dagger_{p,a} a_{q,a}
    # => S_- S_+ = sum_p a^\dagger_{p,b} a_{p,b} - sum_{p,q} (a^\dagger_{p,a} a_{q,a}) (a^\dagger_{q,b} a_{p,b})
    # = N_beta - sum_{p,q} E^alpha_{pq} E^beta_{qp}!!
    # Notice: that has the EXACT SAME structure as opposite-spin 2e operator with g_{pq, rs} = -delta_{ps} delta_{qr}!
    # So <S^2> = 2 - sum_{p,j,q,l} C_{p,j,q,l} * (something) -> even simpler:
    # <Psi| sum_{p,q} E^a_{pq} E^b_{qp} |Psi> = sum_{I,J} C_{IJ} (sig_S2)_{IJ}
    # where (sig_S2)_{IJ} uses G_S2[(p,r),(q,s)] = delta_{ps} delta_{qr}, i.e. T_{p,r,j,l} = Cf_{r, j, p, l}!!
    s2_vals = []
    for r in range(k):
        C = unpack_C(X_k[:, r])
        Cf1 = np.zeros((M, M, N2), dtype=float)
        Cf1[ii, jj, :] = C
        Cf1[jj, ii, :] = -C
        Cf = np.zeros((M, M, M, M), dtype=float)
        Cf[:, :, ii, jj] = Cf1
        Cf[:, :, jj, ii] = -Cf1
        # T[p, r, j, l] = sum_{q,s} delta_{ps} delta_{qr} Cf[q, j, s, l] = Cf[r, j, p, l]
        T = Cf.transpose(2, 0, 1, 3)  # (p, r, j, l) where original axes were (r, j, p, l) -> transpose(2,0,1,3)!
        T1 = T[ii, :, jj, :] - T[jj, :, ii, :]
        sig_ex = T1[:, ii, jj] - T1[:, jj, ii]
        s2 = 2.0 - np.sum(C * sig_ex)
        s2_vals.append(s2)

    return evals_k + E_const, X_k, np.array(s2_vals)



def make_val_basis_spec(mode='V36', cpp_mode='FS'):
    """
    Valence-uncontracted Stuttgart-Cologne atomic bases (leaving outer bonding primitives FREE):
      - V20: [2s1p] = 5 AO/atom (M=20)
      - V36: [3s2p] = 9 AO/atom (M=36) — contracts ONLY tightest 2 core-orth s & p primitives
      - V48: [3s3p] = 12 AO/atom (M=48) — adds 4th p primitive free
      - V56: [3s2p1d] = 14 AO/atom (M=56) — V36 + geometric-mean d polarization
      - V68: [3s3p1d] = 17 AO/atom (M=68) — V48 + 1d polarization
      - V76: [3s2p2d] = 19 AO/atom (M=76) — V36 + full 2d polarization (PMC10544012 exponents)
      - V80: [4s3p1d] = 20 AO/atom (M=80) — full diffuse s + 3p + 1d
    """
    spec = {}
    for sym in ['Na', 'K']:
        bd = BASIS_DATA[sym]
        s_core = bd['s_core']  # 4 primitives: [tight1, tight2, val1, val2]
        p_core = bd['p_core']  # 4 primitives
        s_diff = bd['s_diff']  # 1 diffuse primitive (PMC10544012)
        p_diff = bd['p_diff']  # 1 diffuse primitive
        at = [(sym, [0., 0., 0.])]
        cu = {sym: [(0, [e], [1.]) for e in s_core] + [(1, [e], [1.]) for e in p_core]}
        sh = build_basis(at, custom_shells=cu)
        m = compute_1e_and_cpp_matrices(sh, at, cpp_mode=cpp_mode)
        h = m['T'] + m['V_nuc'] + m['V_ecp'] + m['V_cpp_1e']
        _, vs = eigh(h[:4, :4], m['S'][:4, :4])
        px = [4 + 3 * k for k in range(4)]
        _, vp = eigh(h[np.ix_(px, px)], m['S'][np.ix_(px, px)])
        cs, cp = vs[:, 0], vp[:, 0]
        d_opt = float(np.sqrt(bd['d_pol'][0] * bd['d_pol'][1]))

        if mode == 'V20':
            sh_list = [
                (0, s_core[:2], cs[:2].tolist()),
                (0, [s_core[2]], [1.0]),
                (1, p_core[:3], cp[:3].tolist()),
            ]
        elif mode == 'V36':
            sh_list = [
                (0, s_core[:2], cs[:2].tolist()),
                (0, [s_core[2]], [1.0]),
                (0, [s_core[3]], [1.0]),
                (1, p_core[:2], cp[:2].tolist()),
                (1, [p_core[2]], [1.0]),
            ]
        elif mode == 'V48':
            sh_list = [
                (0, s_core[:2], cs[:2].tolist()),
                (0, [s_core[2]], [1.0]),
                (0, [s_core[3]], [1.0]),
                (1, p_core[:2], cp[:2].tolist()),
                (1, [p_core[2]], [1.0]),
                (1, [p_core[3]], [1.0]),
            ]
        elif mode == 'V56':
            sh_list = [
                (0, s_core[:2], cs[:2].tolist()),
                (0, [s_core[2]], [1.0]),
                (0, [s_core[3]], [1.0]),
                (1, p_core[:2], cp[:2].tolist()),
                (1, [p_core[2]], [1.0]),
                (2, [d_opt], [1.0]),
            ]
        elif mode == 'V68':
            sh_list = [
                (0, s_core[:2], cs[:2].tolist()),
                (0, [s_core[2]], [1.0]),
                (0, [s_core[3]], [1.0]),
                (1, p_core[:2], cp[:2].tolist()),
                (1, [p_core[2]], [1.0]),
                (1, [p_core[3]], [1.0]),
                (2, [d_opt], [1.0]),
            ]
        elif mode == 'V76':
            sh_list = [
                (0, s_core[:2], cs[:2].tolist()),
                (0, [s_core[2]], [1.0]),
                (0, [s_core[3]], [1.0]),
                (1, p_core[:2], cp[:2].tolist()),
                (1, [p_core[2]], [1.0]),
                (2, [bd['d_pol'][0]], [1.0]),
                (2, [bd['d_pol'][1]], [1.0]),
            ]
        elif mode == 'V80':
            sh_list = [
                (0, s_core[:2], cs[:2].tolist()),
                (0, [s_core[2]], [1.0]),
                (0, [s_core[3]], [1.0]),
                (0, s_diff, [1.0]),
                (1, p_core[:2], cp[:2].tolist()),
                (1, [p_core[2]], [1.0]),
                (1, [p_core[3]], [1.0]),
                (2, [d_opt], [1.0]),
            ]
        elif mode == 'V88':
            sh_list = [
                (0, s_core[:2], cs[:2].tolist()),
                (0, [s_core[2]], [1.0]),
                (0, [s_core[3]], [1.0]),
                (1, p_core[:2], cp[:2].tolist()),
                (1, [p_core[2]], [1.0]),
                (1, [p_core[3]], [1.0]),
                (2, [bd['d_pol'][0]], [1.0]),
                (2, [bd['d_pol'][1]], [1.0]),
            ]
        elif mode == 'V96':
            sh_list = [
                (0, s_core[:2], cs[:2].tolist()),
                (0, [s_core[2]], [1.0]),
                (0, [s_core[3]], [1.0]),
                (0, s_diff, [1.0]),
                (1, p_core[:2], cp[:2].tolist()),
                (1, [p_core[2]], [1.0]),
                (1, [p_core[3]], [1.0]),
                (2, [bd['d_pol'][0]], [1.0]),
                (2, [bd['d_pol'][1]], [1.0]),
            ]
        elif mode == 'V104':
            sh_list = [
                (0, s_core[:2], cs[:2].tolist()),
                (0, [s_core[2]], [1.0]),
                (0, [s_core[3]], [1.0]),
                (1, p_core[:2], cp[:2].tolist()),
                (1, [p_core[2]], [1.0]),
                (2, [bd['d_pol'][0]], [1.0]),
                (2, [bd['d_pol'][1]], [1.0]),
                (3, [bd['f_pol'][0]], [1.0]),
            ]
        else:
            raise ValueError(f"Unknown mode {mode}")
        spec[sym] = sh_list
    return spec


# =============================================================================
# 7. Exact Abelian Point-Group Symmetry (C1, Cs, C2, Ci, C2v, C2h, D2, D2h)
#    for Symmetry-Blocked RHF & 10x-100x Faster ZERO-APPROXIMATION 4e-FCI
# =============================================================================
def _sph_sign_under_diag_op(l, sx, sy, sz):
    """Exact parity (+1 or -1) of every spherical harmonic (in sph_transform order) under (x,y,z)->(sx*x,sy*y,sz*z)."""
    if l == 0:
        return [1.0]
    elif l == 1:
        return [float(sx), float(sy), float(sz)]
    elif l == 2:
        # d_z2, d_xz, d_yz, d_x2-y2, d_xy
        return [1.0, float(sx * sz), float(sy * sz), 1.0, float(sx * sy)]
    elif l == 3:
        # f0, f+1, f-1, f+2, f-2, f+3, f-3
        return [float(sz), float(sx), float(sy), float(sz), float(sx * sy * sz), float(sx), float(sy)]
    raise ValueError(f"Unsupported l={l}")


def detect_abelian_symmetry(atoms, shells, tol=1e-7):
    """
    Automatically detect maximal Abelian subgroup of D2h (generated by diagonal reflections/C2/inversion)
    preserving `atoms`. Returns:
      - gens: list of k generator tuples (sx, sy, sz) in {+1,-1}^3 (k in 0..3, n_irreps = 2^k)
      - P_gens: list of k exact signed-permutation AO representation matrices (N_ao x N_ao)
      - U_irreps: list of 2^k orthonormal AO-to-SALC projection matrices U_ir (N_ao x n_ir)
      - irrep_names: list of human-readable character strings for each irrep 0..(2^k-1)
    Note: bit b of irrep index `ir` is 0 for character +1 and 1 for character -1 under gens[b],
    so irrep multiplication is exact bitwise XOR (`ir1 ^ ir2`) and ir=0 is totally symmetric!
    """
    n_at = len(atoms)
    coords = np.array([np.asarray(pos, dtype=float) for _, pos in atoms])
    syms = [sym for sym, _ in atoms]

    # Candidate non-identity D2h operations (prefer reflections first for clean C_s / C_2v / D_2h generators)
    candidates = [
        ((-1,  1,  1), 'sig_x'),
        (( 1, -1,  1), 'sig_y'),
        (( 1,  1, -1), 'sig_z'),
        ((-1, -1,  1), 'C2z'),
        ((-1,  1, -1), 'C2y'),
        (( 1, -1, -1), 'C2x'),
        ((-1, -1, -1), 'inv'),
    ]

    valid_ops = []
    for s_op, name in candidates:
        s_vec = np.array(s_op, dtype=float)
        perm = []
        ok = True
        for i in range(n_at):
            r_img = s_vec * coords[i]
            found = -1
            for j in range(n_at):
                if syms[j] == syms[i] and np.linalg.norm(r_img - coords[j]) < tol:
                    found = j
                    break
            if found < 0:
                ok = False
                break
            perm.append(found)
        if ok:
            valid_ops.append((s_op, name, perm))

    # Pick maximal F2-independent generators
    gens = []
    gen_names = []
    gen_perms = []
    generated = {(1, 1, 1)}
    for s_op, name, perm in valid_ops:
        if s_op not in generated:
            gens.append(s_op)
            gen_names.append(name)
            gen_perms.append(perm)
            new_els = {(g[0] * s_op[0], g[1] * s_op[1], g[2] * s_op[2]) for g in generated}
            generated |= new_els

    # Map shells per atom and AO offsets
    ao_offsets = []
    atom_shells = [[] for _ in range(n_at)]
    off = 0
    for idx_sh, sh in enumerate(shells):
        ns = 2 * sh['l'] + 1
        ao_offsets.append(off)
        atom_shells[sh['atom']].append((idx_sh, off, sh['l']))
        off += ns
    n_ao = off

    # Build signed permutation AO matrices P(g) for each generator
    P_gens = []
    for (sx, sy, sz), perm in zip(gens, gen_perms):
        P = np.zeros((n_ao, n_ao), dtype=float)
        for a in range(n_at):
            b = perm[a]
            sh_a = atom_shells[a]
            sh_b = atom_shells[b]
            assert len(sh_a) == len(sh_b), "Symmetry-equivalent atoms must have identical shells!"
            for (_, off_a, l_a), (_, off_b, l_b) in zip(sh_a, sh_b):
                assert l_a == l_b
                signs = _sph_sign_under_diag_op(l_a, sx, sy, sz)
                for m, sg in enumerate(signs):
                    P[off_b + m, off_a + m] = sg
        P_gens.append(P)

    k = len(gens)
    n_irreps = 1 << k
    U_irreps = []
    irrep_names = []
    I_ao = np.eye(n_ao)
    for ir in range(n_irreps):
        Q = I_ao.copy()
        chars = []
        for b in range(k):
            chi = -1.0 if ((ir >> b) & 1) else +1.0
            chars.append('+' if chi > 0 else '-')
            Q = Q @ (0.5 * (I_ao + chi * P_gens[b]))
        # Symmetric orthogonal projector -> eigenvalues strictly 0 or 1
        Q = 0.5 * (Q + Q.T)
        evals, evecs = eigh(Q)
        U_ir = evecs[:, evals > 0.5]
        U_irreps.append(U_ir)
        irrep_names.append(f"ir{ir}(" + ",".join(f"{nm}:{ch}" for nm, ch in zip(gen_names, chars)) + ")" if k > 0 else "A")

    return {
        'gens': gens,
        'gen_names': gen_names,
        'P_gens': P_gens,
        'U_irreps': U_irreps,
        'irrep_names': irrep_names,
        'n_irreps': n_irreps,
    }


def run_rhf_abelian(h1, eri0, F_cpp, S, sym_info, n_elec=4, max_iter=80, tol=1e-10):
    """Closed-shell RHF strictly preserving exact Abelian irreps detected by detect_abelian_symmetry."""
    U_irreps = sym_info['U_irreps']
    P_gens = sym_info['P_gens']
    n_irreps = sym_info['n_irreps']
    n_ao = S.shape[0]

    # Build orthonormalization X_ir inside each irrep subspace
    X_irreps = []
    for U in U_irreps:
        if U.shape[1] == 0:
            X_irreps.append(np.zeros((n_ao, 0)))
        else:
            S_sub = U.T @ S @ U
            X_sub = symmetric_orth(S_sub)
            X_irreps.append(U @ X_sub)

    def diag_in_irreps(M_ao):
        C_list, eps_list, ir_list = [], [], []
        for ir, X in enumerate(X_irreps):
            if X.shape[1] == 0:
                continue
            M_sub = X.T @ M_ao @ X
            M_sub = 0.5 * (M_sub + M_sub.T)
            ev, evc = eigh(M_sub)
            C_list.append(X @ evc)
            eps_list.append(ev)
            ir_list.append(np.full(len(ev), ir, dtype=int))
        C_all = np.hstack(C_list)
        eps_all = np.concatenate(eps_list)
        ir_all = np.concatenate(ir_list)
        order = np.argsort(eps_all)
        return eps_all[order], C_all[:, order], ir_all[order]

    def symmetrize_ao(M_ao):
        Ms = M_ao.copy()
        for P in P_gens:
            Ms = 0.5 * (Ms + P.T @ Ms @ P)
        return 0.5 * (Ms + Ms.T)

    eps, C, mo_irrep = diag_in_irreps(symmetrize_ao(h1))
    n_occ = n_elec // 2
    E_old = 0.0
    for it in range(max_iter):
        C_occ = C[:, :n_occ]
        D = C_occ @ C_occ.T
        J = np.einsum('pqrs,rs->pq', eri0, D)
        K = np.einsum('prqs,rs->pq', eri0, D)
        for al, Fx, Fy, Fz in F_cpp:
            for Fg in (Fx, Fy, Fz):
                J -= al * np.sum(Fg * D) * Fg
                K -= al * (Fg @ D @ Fg)
        F = symmetrize_ao(h1 + 2.0 * J - K)
        E = np.sum(D * (h1 + F))
        eps, C, mo_irrep = diag_in_irreps(F)
        if abs(E - E_old) < tol:
            break
        E_old = E
    return E, eps, C, mo_irrep


def solve_fci_4e_abelian(h_mo, g_mo, mo_irrep, n_irreps, E_const=0.0,
                         spin_parity=+1, target_irrep=0, n_roots=3, tol=1e-7, maxiter=300):
    """
    EXACT ZERO-APPROXIMATION 4-electron Full-CI in M_S = 0 exploiting ANY Abelian point group
    (C1, Cs, C2, Ci, C2v, C2h, D2, D2h) via XOR irrep blocking (10x-100x speedup!).
    Returns (energies, eigenvectors_packed, s2_vals, meta_dict).
    """
    M = h_mo.shape[0]
    mo_irrep = np.asarray(mo_irrep, dtype=int)
    H2, ii, jj = build_2e_antisym_H(h_mo, g_mo)
    N2 = len(ii)
    pair_ir = mo_irrep[ii] ^ mo_irrep[jj]

    if spin_parity == +1:
        r_all, c_all = np.triu_indices(N2, k=0)
    elif spin_parity == -1:
        r_all, c_all = np.triu_indices(N2, k=1)
    else:
        raise ValueError("spin_parity must be +1 or -1")

    valid = (pair_ir[r_all] ^ pair_ir[c_all]) == target_irrep
    tri_r = r_all[valid]
    tri_c = c_all[valid]
    dim = len(tri_r)
    if dim == 0:
        return np.array([]), np.zeros((0, 0)), np.array([]), {'tri_r': tri_r, 'tri_c': tri_c, 'N2': N2, 'ii': ii, 'jj': jj, 'scale': np.array([])}

    if spin_parity == +1:
        scale = np.where(tri_r == tri_c, 1.0, np.sqrt(0.5))
    else:
        scale = np.full(dim, np.sqrt(0.5))
    inv_scale = 1.0 / scale

    # Group 2e strings I by irrep
    I_by_ir = [np.where(pair_ir == ir)[0] for ir in range(n_irreps)]
    H2_by_ir = [np.ascontiguousarray(H2[np.ix_(I_ir, I_ir)]) if len(I_ir) > 0 else np.zeros((0, 0))
                for I_ir in I_by_ir]

    # Group opposite-spin index pairs (p, r) by ir(p) ^ ir(r)
    pr_ir_mat = (mo_irrep[:, None] ^ mo_irrep[None, :]).ravel()
    pr_by_ir = [np.where(pr_ir_mat == ir)[0] for ir in range(n_irreps)]

    G_full = g_mo.transpose(0, 2, 1, 3).reshape(M * M, M * M)
    G_by_ir = [np.ascontiguousarray(G_full[np.ix_(idx, idx)]) if len(idx) > 0 else np.zeros((0, 0))
               for idx in pr_by_ir]
    del G_full

    # Precompute symmetry-compressed scatter/gather indices for opposite-spin operator (ZERO M^4 allocations!)
    # pair_id_mat[p, q] in 0..N2-1 (or -1 if p==q), pair_sgn_mat[p, q] in {-1, 0, +1}
    pair_id_mat = np.full((M, M), -1, dtype=np.int32)
    pair_sgn_mat = np.zeros((M, M), dtype=np.int8)
    pair_id_mat[ii, jj] = np.arange(N2, dtype=np.int32)
    pair_id_mat[jj, ii] = np.arange(N2, dtype=np.int32)
    pair_sgn_mat[ii, jj] = 1
    pair_sgn_mat[jj, ii] = -1

    # Map active (I, J) in full (N2, N2) to compact index 0..dim-1 (plus sign for lower triangle!)
    # For each (I, J) with (pair_ir[I]^pair_ir[J]) == target_irrep:
    #   C_full[I, J] = c_sgn[I, J] * v_scaled[c_idx[I, J]]
    # Even simpler: keep a flat array C_full of length N2*N2 (only ~1-2 MB even at M=120!) and map (I*N2+J)!
    # Wait: for M=120, N2 = 7140 -> N2^2 * 8 = 407 MB! Even better: map ONLY to compact index 0..dim-1!
    # Check: dim for M=120 in D2h is only ~3.2M (25 MB)!
    # How to map (I, J) -> (compact_idx in 0..dim-1, spin_sign in {+1, -1}) without an N2xN2 table?
    # Inside each irrep block (I_a, I_b), we can build a tiny lookup OR for M<=120 an int32 (N2, N2) table is only
    # 7140^2 * 4 = 200 MB (tiny!) and for M=56 is 1540^2 * 4 = 9 MB! Let's check:
    ij_to_pack = np.full((N2, N2), -1, dtype=np.int32)
    ij_to_ssgn = np.zeros((N2, N2), dtype=np.int8)
    pack_arange = np.arange(dim, dtype=np.int32)
    ij_to_pack[tri_r, tri_c] = pack_arange
    ij_to_ssgn[tri_r, tri_c] = 1
    ij_to_pack[tri_c, tri_r] = pack_arange
    ij_to_ssgn[tri_c, tri_r] = int(spin_parity)

    opp_blocks = []
    for ir in range(n_irreps):
        jl_ir = ir ^ target_irrep
        idx_qs = pr_by_ir[ir]
        idx_jl = pr_by_ir[jl_ir]
        na, nb = len(idx_qs), len(idx_jl)
        if na == 0 or nb == 0:
            continue
        q_a, s_a = np.divmod(idx_qs, M)
        j_b, l_b = np.divmod(idx_jl, M)
        I_mat = pair_id_mat[q_a[:, None], j_b[None, :]]
        J_mat = pair_id_mat[s_a[:, None], l_b[None, :]]
        sgn_mat = pair_sgn_mat[q_a[:, None], j_b[None, :]] * pair_sgn_mat[s_a[:, None], l_b[None, :]]
        nz_mask = (sgn_mat != 0)
        nz_r, nz_c = np.nonzero(nz_mask)
        if len(nz_r) == 0:
            continue
        I_nz = I_mat[nz_r, nz_c]
        J_nz = J_mat[nz_r, nz_c]
        pk = ij_to_pack[I_nz, J_nz]
        # Keep only valid active (pk >= 0) — should be ALL of them by irrep conservation!
        ok = pk >= 0
        nz_r = nz_r[ok].astype(np.int32)
        nz_c = nz_c[ok].astype(np.int32)
        pk = pk[ok]
        tot_sgn = (sgn_mat[nz_r, nz_c] * ij_to_ssgn[I_nz[ok], J_nz[ok]]).astype(np.float64)
        flat_rc = (nz_r * nb + nz_c).astype(np.int32)
        opp_blocks.append((na, nb, G_by_ir[ir], flat_rc, pk, tot_sgn))
    del ij_to_pack, ij_to_ssgn

    # Precompute same-spin block scatter/gather indices directly on packed vector too!
    # Wait: N2xN2 for same-spin is small for M<=80, OR use compact (I_a, I_b) slices directly!
    same_blocks = []
    if target_irrep == 0:
        for ir in range(n_irreps):
            I_ir = I_by_ir[ir]
            n_b = len(I_ir)
            if n_b == 0:
                continue
            # Build local lookup from tri_r, tri_c in I_ir
            loc_map = np.full(N2, -1, dtype=np.int32)
            loc_map[I_ir] = np.arange(n_b, dtype=np.int32)
            lr = loc_map[tri_r]
            lc = loc_map[tri_c]
            in_b = (lr >= 0) & (lc >= 0)
            p_idx = np.where(in_b)[0].astype(np.int32)
            same_blocks.append(('diag', n_b, H2_by_ir[ir], lr[in_b], lc[in_b], p_idx))
    else:
        for ir in range(n_irreps):
            irp = ir ^ target_irrep
            if ir > irp:
                continue
            I_a, I_b = I_by_ir[ir], I_by_ir[irp]
            na_s, nb_s = len(I_a), len(I_b)
            if na_s == 0 or nb_s == 0:
                continue
            map_a = np.full(N2, -1, dtype=np.int32); map_a[I_a] = np.arange(na_s, dtype=np.int32)
            map_b = np.full(N2, -1, dtype=np.int32); map_b[I_b] = np.arange(nb_s, dtype=np.int32)
            # Some (tri_r, tri_c) have r in A, c in B; others have r in B, c in A!
            la1, lb1 = map_a[tri_r], map_b[tri_c]
            m1 = (la1 >= 0) & (lb1 >= 0)
            la2, lb2 = map_a[tri_c], map_b[tri_r]
            m2 = (la2 >= 0) & (lb2 >= 0)
            same_blocks.append((
                'off', na_s, nb_s, H2_by_ir[ir], H2_by_ir[irp],
                la1[m1], lb1[m1], np.where(m1)[0].astype(np.int32),
                la2[m2], lb2[m2], np.where(m2)[0].astype(np.int32),
            ))

    # Diagonal preconditioner
    diag_H2 = np.diag(H2)
    J_diag = np.einsum('ppqq->pq', g_mo)
    J_pair = (J_diag[ii[:, None], ii[None, :]] + J_diag[ii[:, None], jj[None, :]] +
              J_diag[jj[:, None], ii[None, :]] + J_diag[jj[:, None], jj[None, :]])
    H_diag = (diag_H2[:, None] + diag_H2[None, :] + J_pair)[tri_r, tri_c]

    def unpack_C(v):
        C = np.zeros((N2, N2), dtype=float)
        vs = v * scale
        C[tri_r, tri_c] = vs
        C[tri_c, tri_r] = spin_parity * vs
        return C

    def matvec(v):
        vs = v * scale
        sig_out = np.zeros(dim, dtype=float)

        # Same-spin H2 blocks (tiny local matrices, zero full N2xN2 allocation!)
        for blk in same_blocks:
            if blk[0] == 'diag':
                _, n_b, H_b, lr, lc, p_idx = blk
                C_b = np.zeros((n_b, n_b), dtype=float)
                C_b[lr, lc] = vs[p_idx]
                C_b[lc, lr] = spin_parity * vs[p_idx]
                HC = H_b @ C_b
                S_b = HC + spin_parity * HC.T
                sig_out[p_idx] += S_b[lr, lc]
            else:
                _, na_s, nb_s, Ha, Hb, la1, lb1, p1, la2, lb2, p2 = blk
                C_ab = np.zeros((na_s, nb_s), dtype=float)
                if len(p1) > 0:
                    C_ab[la1, lb1] = vs[p1]
                if len(p2) > 0:
                    C_ab[la2, lb2] = spin_parity * vs[p2]
                S_ab = Ha @ C_ab + C_ab @ Hb
                if len(p1) > 0:
                    sig_out[p1] += S_ab[la1, lb1]
                if len(p2) > 0:
                    sig_out[p2] += spin_parity * S_ab[la2, lb2]

        # Opposite-spin blocks via exact adjoint scatter-GEMM-gather (ZERO M^4 arrays!)
        # Note: sum_{p,r,j,l} A^T G A sums over BOTH (I, J) and (J, I) for off-diagonal tri_r < tri_c,
        # so off-diagonal packed entries receive TWICE the coefficient (from (I,J) and spin_parity*(J,I))!
        # Let's check exact normalization:
        #   <v | V_ab | v> = sum_{I, J} C[I, J] * sig_ab[I, J]
        #   For I == J: C[I, I] = v[k] (scale = 1) -> d/d(v[k]) gives 1 * sig_ab[I, I].
        #   For I < J: C[I, J] = v[k]/sqrt(2), C[J, I] = spin_parity * v[k]/sqrt(2)
        #     -> d/d(v[k]) = (1/sqrt(2)) * (sig_ab[I, J] + spin_parity * sig_ab[J, I]) = sqrt(2) * sig_ab[I, J]!
        #   Look! In bincount on pk using weights = tot_sgn * T_b[flat_rc],
        #   BOTH (I, J) (with tot_sgn = +sgn) AND (J, I) (with tot_sgn = spin_parity*sgn) accumulate into pk!
        #   So bincount returns:
        #     for I == J: 1 * sig_ab[I, I] -> multiply by 1 = scale[k] -> wait: scale[k]=1 -> gives sig_ab[I, I]!
        #     for I < J:  sig_ab[I, J] + spin_parity * sig_ab[J, I] = 2 * sig_ab[I, J]!
        #     And what does the normalized packed matvec want? sig_ab[I, J] * inv_scale[k] = sqrt(2) * sig_ab[I, J]
        #     = scale[k] * (2 * sig_ab[I, J])!!
        #   CHECK THAT! For I==J: scale=1 -> 1 * sig_ab[I,I] = inv_scale * sig_ab[I,I]!
        #               For I<J : scale=1/sqrt(2) -> (1/sqrt(2)) * (2 * sig_ab[I,J]) = sqrt(2) * sig_ab[I,J] = inv_scale * sig_ab[I,J]!
        #   THAT'S JUST `scale * bincount` — 100% EXACT BY VARIATIONAL ADJOINTNESS!!
        sig_opp = np.zeros(dim, dtype=float)
        for na, nb, G_b, flat_rc, pk, tot_sgn in opp_blocks:
            X_b = np.zeros(na * nb, dtype=float)
            X_b[flat_rc] = tot_sgn * vs[pk]
            T_b = (G_b @ X_b.reshape(na, nb)).ravel()
            sig_opp += np.bincount(pk, weights=tot_sgn * T_b[flat_rc], minlength=dim)

        return sig_out * inv_scale + sig_opp * scale

    k = min(n_roots, dim)
    n_init = min(max(k + 2, 3), dim)
    order_diag = np.argsort(H_diag)[:n_init]
    V = np.zeros((dim, n_init), dtype=float)
    for col, idx in enumerate(order_diag):
        V[idx, col] = 1.0
    AV = np.column_stack([matvec(V[:, c]) for c in range(V.shape[1])])
    max_sub = min(dim, max(40, 6 * k))

    for it in range(maxiter):
        H_sub = V.T @ AV
        H_sub = 0.5 * (H_sub + H_sub.T)
        evals, evecs_sub = eigh(H_sub)
        evals_k = evals[:k]
        X_k = V @ evecs_sub[:, :k]
        AX_k = AV @ evecs_sub[:, :k]
        res_norms, new_vecs = [], []
        for r in range(k):
            res = AX_k[:, r] - evals_k[r] * X_k[:, r]
            rn = np.linalg.norm(res)
            res_norms.append(rn)
            if rn > tol:
                denom = H_diag - evals_k[r]
                denom = np.where(np.abs(denom) < 1e-4, np.sign(denom + 1e-12) * 1e-4, denom)
                new_vecs.append(-res / denom)
        if max(res_norms) < tol:
            break
        if V.shape[1] + len(new_vecs) > max_sub:
            keep = min(max(2 * k, k + 4), V.shape[1])
            V = V @ evecs_sub[:, :keep]
            AV = AV @ evecs_sub[:, :keep]
        added = []
        for t in new_vecs:
            for _ in range(2):
                t = t - V @ (V.T @ t)
                for a_v in added:
                    t = t - np.dot(a_v, t) * a_v
            nt = np.linalg.norm(t)
            if nt > 1e-10:
                added.append(t / nt)
        if not added:
            break
        V_add = np.column_stack(added)
        AV_add = np.column_stack([matvec(V_add[:, c]) for c in range(V_add.shape[1])])
        V = np.column_stack([V, V_add])
        AV = np.column_stack([AV, AV_add])

    # Exact <S^2>
    s2_vals = []
    for r in range(k):
        C = unpack_C(X_k[:, r])
        Cf1 = np.zeros((M, M, N2), dtype=float)
        Cf1[ii, jj, :] = C
        Cf1[jj, ii, :] = -C
        Cf = np.zeros((M, M, M, M), dtype=float)
        Cf[:, :, ii, jj] = Cf1
        Cf[:, :, jj, ii] = -Cf1
        T = Cf.transpose(2, 0, 1, 3)
        T1 = T[ii, :, jj, :] - T[jj, :, ii, :]
        sig_ex = T1[:, ii, jj] - T1[:, jj, ii]
        s2_vals.append(2.0 - np.sum(C * sig_ex))

    meta = {'tri_r': tri_r, 'tri_c': tri_c, 'N2': N2, 'ii': ii, 'jj': jj, 'scale': scale, 'spin_parity': spin_parity}
    return evals_k + E_const, X_k, np.array(s2_vals), meta


def unpack_fci_4e_meta(v, meta):
    """Unpack packed eigenvector v into full (N2, N2) determinant coefficient matrix C[I_alpha, J_beta]."""
    N2 = meta['N2']
    C = np.zeros((N2, N2), dtype=float)
    vs = v * meta['scale']
    C[meta['tri_r'], meta['tri_c']] = vs
    C[meta['tri_c'], meta['tri_r']] = meta['spin_parity'] * vs
    return C




# =============================================================================
# 8. High-Level Ab Initio Helpers: Monomer Ref, CP-BSSE, Abelian FCI, SO-ECP, Overlaps
# =============================================================================
def compute_monomer_ref(custom_shells=None, basis_level='spd_contr', cpp_mode='FS', optimize_r=True, compute_freq=True):
    def eval_r(r):
        at = [('Na', [0.0, 0.0, 0.0]), ('K', [0.0, 0.0, float(r)])]
        sh = build_basis(at, basis_level=basis_level, custom_shells=custom_shells)
        m = compute_1e_and_cpp_matrices(sh, at, cpp_mode=cpp_mode)
        eri = compute_eri_spherical(sh)
        h = m['T'] + m['V_nuc'] + m['V_ecp'] + m['V_cpp_1e']
        X = symmetric_orth(m['S'])
        hm, gm = ao_to_mo(h, eri, X)
        gm = add_cpp_2e_in_mo(gm, m['F_cpp'], X)
        Es, _, _ = solve_fci_2e(hm, gm, m['E_nuc'] + m['E_cpp_0e'], 'singlet', n_roots=1)
        return float(Es[0])

    if optimize_r:
        bnds = (6.52, 6.74) if cpp_mode != 'none' else (6.75, 7.30)
        res = minimize_scalar(eval_r, bounds=bnds, method='bounded', options={'xatol': 5e-4})
        r_e, E_e = float(res.x), float(res.fun)
    else:
        r_e = 6.61 if cpp_mode != 'none' else 6.90
        E_e = eval_r(r_e)

    if not compute_freq:
        return {'E_mon': E_e, 'r_e': r_e, 'omega_e_cm': 0.0}
    dr = 0.02
    k_au = (eval_r(r_e + dr) - 2.0 * E_e + eval_r(r_e - dr)) / (dr * dr)
    m_Na = 22.98976928 * AMU_TO_ME
    m_K  = 38.96370649 * AMU_TO_ME
    mu_NaK = (m_Na * m_K) / (m_Na + m_K)
    omega_e_cm = float(np.sqrt(max(0.0, k_au) / mu_NaK) * HARTREE_TO_CM)
    return {'E_mon': E_e, 'r_e': r_e, 'omega_e_cm': omega_e_cm}


def compute_monomer_cas_ref(custom_shells, cpp_mode, n_act_mo=2):
    def eval_r(r):
        at = [('Na', [0., 0., 0.]), ('K', [0., 0., float(r)])]
        sh = build_basis(at, custom_shells=custom_shells)
        m = compute_1e_and_cpp_matrices(sh, at, cpp_mode=cpp_mode)
        eri = compute_eri_spherical(sh)
        h = m['T'] + m['V_nuc'] + m['V_ecp'] + m['V_cpp_1e']
        _, _, C = run_rhf_with_cpp(h, eri, m['F_cpp'], m['S'], 2)
        Ca = C[:, :n_act_mo]
        hm, gm = ao_to_mo(h, eri, Ca)
        gm = add_cpp_2e_in_mo(gm, m['F_cpp'], Ca)
        Es, _, _ = solve_fci_2e(hm, gm, m['E_nuc'] + m['E_cpp_0e'], 'singlet', n_roots=1)
        return float(Es[0])
    res = minimize_scalar(eval_r, bounds=(6.80, 7.50), method='bounded', options={'xatol': 5e-4})
    return float(res.fun)


def compute_cp_bsse_dimer(atoms, custom_shells=None, basis_level='spd_contr', cpp_mode='FS', eri_full=None):
    na_idx = [i for i, (s, _) in enumerate(atoms) if s == 'Na']
    k_idx  = [i for i, (s, _) in enumerate(atoms) if s == 'K']
    pts = [np.asarray(p, dtype=float) for _, p in atoms]
    d1 = np.linalg.norm(pts[na_idx[0]] - pts[k_idx[0]]) + np.linalg.norm(pts[na_idx[1]] - pts[k_idx[1]])
    d2 = np.linalg.norm(pts[na_idx[0]] - pts[k_idx[1]]) + np.linalg.norm(pts[na_idx[1]] - pts[k_idx[0]])
    if d1 <= d2:
        fragA, fragB = [atoms[na_idx[0]], atoms[k_idx[0]]], [atoms[na_idx[1]], atoms[k_idx[1]]]
    else:
        fragA, fragB = [atoms[na_idx[0]], atoms[k_idx[1]]], [atoms[na_idx[1]], atoms[k_idx[0]]]

    sh_full = build_basis(atoms, basis_level=basis_level, custom_shells=custom_shells)
    if eri_full is None:
        eri_full = compute_eri_spherical(sh_full)

    def eval_frag(frag, sh, eri_pre=None):
        m = compute_1e_and_cpp_matrices(sh, frag, cpp_mode=cpp_mode)
        eri = eri_pre if eri_pre is not None else compute_eri_spherical(sh)
        h = m['T'] + m['V_nuc'] + m['V_ecp'] + m['V_cpp_1e']
        X = symmetric_orth(m['S'])
        hm, gm = ao_to_mo(h, eri, X)
        gm = add_cpp_2e_in_mo(gm, m['F_cpp'], X)
        Es, _, _ = solve_fci_2e(hm, gm, m['E_nuc'] + m['E_cpp_0e'], 'singlet', n_roots=1)
        return float(Es[0])

    sh_A = build_basis(fragA, basis_level=basis_level, custom_shells=custom_shells)
    sh_B = build_basis(fragB, basis_level=basis_level, custom_shells=custom_shells)
    bsse_A = (eval_frag(fragA, sh_full, eri_full) - eval_frag(fragA, sh_A)) * HARTREE_TO_CM
    bsse_B = (eval_frag(fragB, sh_full, eri_full) - eval_frag(fragB, sh_B)) * HARTREE_TO_CM
    return float(bsse_A + bsse_B)


def eval_tetramer_abelian(atoms, custom_shells=None, basis_level='spd_contr', cpp_mode='FS',
                          n_s_per_ir=2, n_t_per_ir=1, irrep_filter=None, tol=1e-7,
                          return_vecs=False, active_mos=None):
    sh = build_basis(atoms, basis_level=basis_level, custom_shells=custom_shells)
    m = compute_1e_and_cpp_matrices(sh, atoms, cpp_mode=cpp_mode)
    eri = compute_eri_spherical(sh)
    h = m['T'] + m['V_nuc'] + m['V_ecp'] + m['V_cpp_1e']
    sym = detect_abelian_symmetry(atoms, sh)
    _, _, C, mo_ir = run_rhf_abelian(h, eri, m['F_cpp'], m['S'], sym, 4)
    C_use = C[:, :active_mos] if active_mos is not None else C
    mo_ir_use = mo_ir[:active_mos] if active_mos is not None else mo_ir
    hm, gm = ao_to_mo(h, eri, C_use)
    gm = add_cpp_2e_in_mo(gm, m['F_cpp'], C_use)
    E_c = m['E_nuc'] + m['E_cpp_0e']

    if irrep_filter is None:
        irs = list(range(sym['n_irreps']))
    elif callable(irrep_filter):
        irs = [ir for ir in range(sym['n_irreps']) if irrep_filter(sym['irrep_names'][ir])]
    else:
        irs = list(irrep_filter)

    singlets, triplets = [], []
    for ir in irs:
        if n_s_per_ir > 0:
            es, vs, s2s, meta_s = solve_fci_4e_abelian(hm, gm, mo_ir_use, sym['n_irreps'], E_c, +1, ir, n_roots=n_s_per_ir, tol=tol)
            for idx_r, (e, s2) in enumerate(zip(es, s2s)):
                if s2 < 0.5:
                    ent = {'E': float(e), 's2': float(s2), 'ir': ir, 'ir_name': sym['irrep_names'][ir]}
                    if return_vecs:
                        ent['C_fci'] = unpack_fci_4e_meta(vs[:, idx_r], meta_s)
                    singlets.append(ent)
        if n_t_per_ir > 0:
            et, vt, s2t, meta_t = solve_fci_4e_abelian(hm, gm, mo_ir_use, sym['n_irreps'], E_c, -1, ir, n_roots=n_t_per_ir, tol=tol)
            for idx_r, (e, s2) in enumerate(zip(et, s2t)):
                if abs(s2 - 2.0) < 0.5:
                    ent = {'E': float(e), 's2': float(s2), 'ir': ir, 'ir_name': sym['irrep_names'][ir]}
                    if return_vecs:
                        ent['C_fci'] = unpack_fci_4e_meta(vt[:, idx_r], meta_t)
                    triplets.append(ent)

    singlets.sort(key=lambda d: d['E'])
    triplets.sort(key=lambda d: d['E'])
    out = {'singlets': singlets, 'triplets': triplets, 'sym': sym, 'eri': eri}
    if return_vecs:
        out['C_mo'] = C_use
        out['shells'] = sh
        out['S_ao'] = m['S']
    return out


def compute_soc_4e(C_S, C_T, C_mo, A_ao):
    M = C_mo.shape[1]
    ii, jj = np.triu_indices(M, k=1)
    N2 = len(ii)
    Cf1_S = np.zeros((M, M, N2), dtype=float)
    Cf1_S[ii, jj, :] = C_S
    Cf1_S[jj, ii, :] = -C_S
    Cf1_T = np.zeros((M, M, N2), dtype=float)
    Cf1_T[ii, jj, :] = C_T
    Cf1_T[jj, ii, :] = -C_T
    gamma_a = np.einsum('pjJ,qjJ->pq', Cf1_S, Cf1_T)
    Vs = [float(np.sum((C_mo.T @ A_ao[mu] @ C_mo) * gamma_a)) for mu in range(3)]
    return float(np.sqrt(sum(v * v for v in Vs))), Vs


def compute_ao_overlap_between(shells_A, shells_B):
    def shell_info(shells):
        n_c = sum(len(cart_powers(sh['l'])) for sh in shells)
        n_s = sum(2 * sh['l'] + 1 for sh in shells)
        offs, o = [], 0
        for sh in shells:
            offs.append(o)
            o += len(cart_powers(sh['l']))
        W = np.zeros((n_s, n_c))
        cs, cc = 0, 0
        for sh in shells:
            l = sh['l']; ns = 2 * l + 1; nc = len(cart_powers(l))
            W[cs:cs + ns, cc:cc + nc] = cart_to_sph_matrix(l)
            cs += ns; cc += nc
        return n_c, offs, W

    ncA, offA, WA = shell_info(shells_A)
    ncB, offB, WB = shell_info(shells_B)
    S_cart = np.zeros((ncA, ncB), dtype=float)
    for i, sha in enumerate(shells_A):
        la, A = sha['l'], sha['center']
        pws_a = cart_powers(la); oa, na = offA[i], len(pws_a)
        for j, shb in enumerate(shells_B):
            lb, B = shb['l'], shb['center']
            pws_b = cart_powers(lb); ob, nb = offB[j], len(pws_b)
            blk = np.zeros((na, nb), dtype=float)
            for a, ca in zip(sha['exps'], sha['coeffs']):
                na_c = np.array([cart_norm(a, ix, iy, iz) for ix, iy, iz in pws_a])
                for b, cb in zip(shb['exps'], shb['coeffs']):
                    p = a + b; mu = a * b / p
                    if np.exp(-mu * np.sum((A - B) ** 2)) < 1e-16:
                        continue
                    nb_c = np.array([cart_norm(b, jx, jy, jz) for jx, jy, jz in pws_b])
                    Ex = md_E_1d(la, lb, a, b, A[0], B[0])
                    Ey = md_E_1d(la, lb, a, b, A[1], B[1])
                    Ez = md_E_1d(la, lb, a, b, A[2], B[2])
                    pref = ca * cb * ((np.pi / p) ** 1.5)
                    for ia_k, (ix, iy, iz) in enumerate(pws_a):
                        for ib_k, (jx, jy, jz) in enumerate(pws_b):
                            blk[ia_k, ib_k] += pref * na_c[ia_k] * nb_c[ib_k] * Ex[ix, jx, 0] * Ey[iy, jy, 0] * Ez[iz, jz, 0]
            S_cart[oa:oa + na, ob:ob + nb] = blk
    return WA @ S_cart @ WB.T


def compute_4e_wavefunction_overlap(C_fci_A, C_mo_A, sh_A, C_fci_B, C_mo_B, sh_B):
    S_AB = compute_ao_overlap_between(sh_A, sh_B)
    O = C_mo_A.T @ S_AB @ C_mo_B
    M = O.shape[0]
    ii, jj = np.triu_indices(M, k=1)
    W = O[ii[:, None], ii[None, :]] * O[jj[:, None], jj[None, :]] - O[ii[:, None], jj[None, :]] * O[jj[:, None], ii[None, :]]
    return float(np.sum(C_fci_A * (W @ C_fci_B @ W.T)))


# =============================================================================
# 9. Coupled-Surface Scattering, 1D Quantum Crossing, NA-TST ISC, & Doorway RMT
# =============================================================================
def solve_2d_ci_at_E0(E_ci_cm, g_au, h_au, K_au, mu_au=1.0, rho_max=1400.0, n_rho=30, m_max=7):
    E_ci = E_ci_cm / HARTREE_TO_CM
    dr = rho_max / (n_rho + 1)
    rho = np.arange(1, n_rho + 1) * dr
    idx = np.arange(1, n_rho + 1)
    S_mat = np.sqrt(2.0 / (n_rho + 1)) * np.sin(np.outer(idx, idx) * np.pi / (n_rho + 1))
    k_eig = (idx * np.pi / rho_max) ** 2 / (2.0 * mu_au)
    T_rad = (S_mat * k_eig[None, :]) @ S_mat.T

    ms = np.arange(-m_max, m_max + 1)
    n_m = len(ms)
    dim = 2 * n_m * n_rho
    H = np.zeros((dim, dim), dtype=float)
    def blk(st, im):
        off = (st * n_m + im) * n_rho
        return slice(off, off + n_rho)

    inv_2mu_r2 = 1.0 / (2.0 * mu_au * rho * rho)
    V_iso = E_ci + 0.5 * K_au * rho * rho
    for im, m in enumerate(ms):
        cent = (m * m - 0.25) * inv_2mu_r2
        for st in (0, 1):
            H[blk(st, im), blk(st, im)] = T_rad + np.diag(cent + V_iso)
        if im + 1 < n_m:
            dg = 0.5 * g_au * rho; dh = 0.5 * h_au * rho
            H[blk(0, im), blk(0, im+1)] += np.diag(dg); H[blk(0, im+1), blk(0, im)] += np.diag(dg)
            H[blk(1, im), blk(1, im+1)] -= np.diag(dg); H[blk(1, im+1), blk(1, im)] -= np.diag(dg)
            H[blk(0, im), blk(1, im+1)] -= np.diag(dh); H[blk(1, im+1), blk(0, im)] -= np.diag(dh)
            H[blk(0, im+1), blk(1, im)] += np.diag(dh); H[blk(1, im), blk(0, im+1)] += np.diag(dh)

    evals, evecs = eigh(H)
    E_cm = evals * HARTREE_TO_CM
    n_phi = 2 * m_max + 4
    phis = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    F_ang = np.exp(1j * np.outer(phis, ms)) / np.sqrt(n_phi)
    u_S1 = np.zeros((n_phi, 2), dtype=complex)
    for ip, ph in enumerate(phis):
        gx, hy = g_au * np.cos(ph), h_au * np.sin(ph)
        _, v2 = np.linalg.eigh(np.array([[gx, 1j * hy], [-1j * hy, -gx]], dtype=complex))
        u_S1[ip] = v2[:, 1]

    near_idx = np.argsort(np.abs(E_cm))[:10]
    p_s1_list = []
    for k in near_idx:
        vec = evecs[:, k].reshape(2, n_m, n_rho)
        psi0, psi1 = F_ang @ vec[0], F_ang @ vec[1]
        amp_S1 = np.conj(u_S1[:, 0])[:, None] * psi0 + np.conj(u_S1[:, 1])[:, None] * psi1
        p_s1_list.append(float(np.sum(np.abs(amp_S1) ** 2)))
    return float(np.mean(p_s1_list)), float(np.max(p_s1_list)), E_cm[:6]


def solve_1d_two_channel_crossing(E_rel_cm, F1_au, F2_au, V_so_cm, mu_au, x_min=-1.5, x_max=2.5, n_pts=4000):
    V_so = V_so_cm / HARTREE_TO_CM
    E_rel = E_rel_cm / HARTREE_TO_CM
    dF = abs(F1_au - F2_au)
    F_bar = np.sqrt(abs(F1_au * F2_au))
    E_0 = (F_bar ** 4 / (2.0 * mu_au * dF * dF)) ** (1.0 / 3.0)
    C_0 = 4.0 * (np.pi ** 2) * ((2.0 * mu_au) ** (2.0 / 3.0)) * (V_so ** 2) / ((F_bar * dF) ** (2.0 / 3.0))
    p_airy = float(C_0 * (airy(-E_rel / E_0)[0] ** 2))

    xs = np.linspace(x_min, x_max, n_pts)
    hs = xs[1] - xs[0]
    x_tap = 0.7 * x_max
    def get_W(x):
        vc = V_so * 0.5 * (1.0 + np.cos(np.pi * min(1.0, (x - x_tap) / (x_max - x_tap)))) if x > x_tap else V_so
        return 2.0 * mu_au * np.array([[E_rel + F1_au * x, -vc], [-vc, E_rel + F2_au * x]], dtype=float)

    k0 = np.sqrt(np.maximum(1e-6, -np.diag(get_W(x_min))))
    Psi, dPsi = np.eye(2), np.diag(k0)
    for step in range(n_pts - 1):
        x = xs[step]; xm = x + 0.5 * hs; x1 = x + hs
        Q0, Qm, Q1 = -get_W(x), -get_W(xm), -get_W(x1)
        k1_p, k1_d = dPsi, Q0 @ Psi
        k2_p, k2_d = dPsi + 0.5*hs*k1_d, Qm @ (Psi + 0.5*hs*k1_p)
        k3_p, k3_d = dPsi + 0.5*hs*k2_d, Qm @ (Psi + 0.5*hs*k2_p)
        k4_p, k4_d = dPsi + hs*k3_d, Q1 @ (Psi + hs*k3_p)
        Psi  = Psi  + (hs / 6.0) * (k1_p + 2*k2_p + 2*k3_p + k4_p)
        dPsi = dPsi + (hs / 6.0) * (k1_d + 2*k2_d + 2*k3_d + k4_d)
        if step % 25 == 0:
            Qo, Rm = np.linalg.qr(Psi)
            Psi = Qo; dPsi = dPsi @ np.linalg.inv(Rm)

    Y_end = dPsi @ np.linalg.inv(Psi)
    k_end = np.sqrt(np.maximum(1e-12, np.diag(get_W(x_max))))
    ks_inv = np.diag(1.0 / np.sqrt(k_end))
    Y_hat = ks_inv @ Y_end @ ks_inv
    I2 = np.eye(2)
    S_mat = np.linalg.solve(Y_hat - 1j * I2, Y_hat + 1j * I2)
    return float(np.abs(S_mat[0, 1]) ** 2), p_airy, float(np.max(np.abs(S_mat.conj().T @ S_mat - I2)))


def compute_isc_rate_natst(E_st_cm, V_so_rms_cm, F1_au, F2_au, seam_freqs_cm, rho_S0_per_cm, sym_factor=1.0 / 8.0):
    """
    Microcanonical Beyer-Swinehart NA-TST cumulative hopping number N_eff^ddagger(E) = kappa_ST
    projected onto the single bosonic (J=0, p=+1, symmetric under P_Na, P_K) symmetry block via
    sym_factor = g_{NJp} / prod(N_i!) = (1/2) / (2! 2!) = 1/8 (matching Christianen et al. 2019
    and the 3/8 factor in rho_{T1}).
    Returns (kappa_1p_LZ, kappa_2p_LZ, kappa_2p_Airy), where 2p_LZ uses P_2p = 2 P_LZ (1 - P_LZ)
    and 2p_Airy uses P_Airy = C_0 Ai^2(-E_perp/E_0) (both double-pass across the crossing seam).
    """
    dF = abs(F1_au - F2_au)
    F_bar = np.sqrt(abs(F1_au * F2_au))
    V_so = V_so_rms_cm / HARTREE_TO_CM
    E_0_cm = ((F_bar ** 4 / (2.0 * dF * dF)) ** (1.0 / 3.0)) * HARTREE_TO_CM
    C_0 = 4.0 * (np.pi ** 2) * (2.0 ** (2.0 / 3.0)) * (V_so ** 2) / ((F_bar * dF) ** (2.0 / 3.0))
    zpe_seam = 0.5 * sum(seam_freqs_cm)
    E_avail = max(0.0, -E_st_cm - zpe_seam)
    n_bins = int(max(50, E_avail + 400))
    rho_vib = np.zeros(n_bins + 1)
    rho_vib[0] = 1.0
    for w in seam_freqs_cm:
        iw = max(1, int(round(w)))
        for k in range(iw, n_bins + 1):
            rho_vib[k] += rho_vib[k - iw]
    N_1p, N_2p, N_airy = 0.0, 0.0, 0.0
    for k in range(n_bins + 1):
        if rho_vib[k] == 0.0:
            continue
        E_perp = -E_st_cm - zpe_seam - k
        if E_perp < -40.0 * E_0_cm:
            continue
        ai_v = airy(-E_perp / E_0_cm)[0]
        N_airy += rho_vib[k] * min(1.0, float(C_0 * ai_v * ai_v))
        if E_perp > 0.0:
            v_au = np.sqrt(2.0 * (E_perp / HARTREE_TO_CM))
            p_lz = 1.0 - np.exp(-2.0 * np.pi * (V_so ** 2) / (v_au * dF))
            N_1p += rho_vib[k] * p_lz
            N_2p += rho_vib[k] * (2.0 * p_lz * (1.0 - p_lz))
    return float(sym_factor * N_1p), float(sym_factor * N_2p), float(sym_factor * N_airy)


# =============================================================================
# 10. Additional Helpers: Targeted Abelian Eval, T1 Spin Density, 6D Hessian,
#     Man et al. Eq. (4) Doorway GOE Diagonalization, & Physical Doorway RMT
# =============================================================================
def eval_tetramer_targets(atoms, custom_shells, cpp_mode, targets, tol=1e-6, return_vecs=False):
    """
    Evaluate exact zero-truncation 4e-FCI for a specified list of (spin_parity, irrep, n_roots) targets,
    avoiding redundant Davidson solves in unneeded irreps while reusing AO integrals and ERIs.
    """
    sh = build_basis(atoms, custom_shells=custom_shells)
    m = compute_1e_and_cpp_matrices(sh, atoms, cpp_mode=cpp_mode)
    eri = compute_eri_spherical(sh)
    h = m['T'] + m['V_nuc'] + m['V_ecp'] + m['V_cpp_1e']
    sym = detect_abelian_symmetry(atoms, sh)
    _, _, C, mo_ir = run_rhf_abelian(h, eri, m['F_cpp'], m['S'], sym, 4)
    hm, gm = ao_to_mo(h, eri, C)
    gm = add_cpp_2e_in_mo(gm, m['F_cpp'], C)
    Ec = m['E_nuc'] + m['E_cpp_0e']
    res = {}
    for sp, ir, nr in targets:
        ev, vecs, s2s, meta = solve_fci_4e_abelian(hm, gm, mo_ir, sym['n_irreps'], Ec, sp, ir, n_roots=nr, tol=tol)
        entries = []
        for r_i in range(len(ev)):
            ent = {'E': float(ev[r_i]), 's2': float(s2s[r_i]), 'ir': ir, 'ir_name': sym['irrep_names'][ir]}
            if return_vecs:
                ent['C_fci'] = unpack_fci_4e_meta(vecs[:, r_i], meta)
            entries.append(ent)
        res[(sp, ir)] = entries
    out = {'res': res, 'eri': eri, 'sym': sym}
    if return_vecs:
        out['C_mo'] = C
        out['shells'] = sh
        out['S_ao'] = m['S']
    return out


def compute_triplet_spin_density(C_T_ms0, C_mo, S_ao, shells, atoms):
    """
    Compute exact 4e-FCI unpaired spin density of |T1, M_S=+1> = (1/sqrt(2)) S_+ |T1, M_S=0>
    (retaining all determinants with |C| > 1e-4, >99.98% of norm), returning Mulliken atomic s-spin
    populations and spin densities at each nucleus for ab initio Fermi-contact constants a_eff.
    """
    M = C_mo.shape[1]
    ii, jj = np.triu_indices(M, k=1)
    mask = np.abs(C_T_ms0) > 1e-4
    r_idx, c_idx = np.nonzero(mask)
    vals = C_T_ms0[r_idx, c_idx]
    psi_p1 = {}
    inv_s2 = 1.0 / np.sqrt(2.0)
    for I, J, amp in zip(r_idx, c_idx, vals):
        a1, a2 = int(ii[I]), int(jj[I])
        b1, b2 = int(ii[J]), int(jj[J])
        for ib, (b_move, b_stay) in enumerate([(b1, b2), (b2, b1)]):
            if b_move == a1 or b_move == a2:
                continue
            sgn = 1.0 if ib == 0 else -1.0
            if b_move < a1:
                tri = (b_move, a1, a2); sgn_ins = 1.0
            elif b_move < a2:
                tri = (a1, b_move, a2); sgn_ins = -1.0
            else:
                tri = (a1, a2, b_move); sgn_ins = 1.0
            key = (tri, b_stay)
            psi_p1[key] = psi_p1.get(key, 0.0) + amp * sgn * sgn_ins * inv_s2

    Da = np.zeros((M, M))
    Db = np.zeros((M, M))
    by_tri, by_2ab = {}, {}
    for (tri, b), amp in psi_p1.items():
        if abs(amp) < 1e-8:
            continue
        by_tri.setdefault(tri, []).append((b, amp))
        for pos, a_rem in enumerate(tri):
            pair = tuple(x for k, x in enumerate(tri) if k != pos)
            by_2ab.setdefault((pair, b), []).append((a_rem, amp * (1.0 if pos % 2 == 0 else -1.0)))
    for lst in by_tri.values():
        for b1, c1 in lst:
            for b2, c2 in lst:
                Db[b1, b2] += c1 * c2
    for lst in by_2ab.values():
        for a1, c1 in lst:
            for a2, c2 in lst:
                Da[a1, a2] += c1 * c2

    D_spin_mo = Da - Db
    D_spin_ao = C_mo @ D_spin_mo @ C_mo.T
    PS = D_spin_ao @ S_ao
    atom_s_spin = [0.0] * len(atoms)
    off = 0
    for sh in shells:
        ns = 2 * sh['l'] + 1
        if sh['l'] == 0:
            atom_s_spin[sh['atom']] += float(np.sum(np.diag(PS)[off:off + ns]))
        off += ns

    rho_nuc = []
    for _, Rc in atoms:
        Rc = np.asarray(Rc, dtype=float)
        phi_at_R = []
        for sh in shells:
            l = sh['l']
            d = Rc - sh['center']
            r2 = float(np.dot(d, d))
            pws = cart_powers(l)
            C_l = cart_to_sph_matrix(l)
            cv = np.zeros(len(pws))
            for ic, (lx, ly, lz) in enumerate(pws):
                poly = (d[0] ** lx) * (d[1] ** ly) * (d[2] ** lz)
                rad = sum(c * cart_norm(a, lx, ly, lz) * np.exp(-a * r2) for a, c in zip(sh['exps'], sh['coeffs']))
                cv[ic] = poly * rad
            phi_at_R.extend((C_l @ cv).tolist())
        phi_at_R = np.array(phi_at_R)
        rho_nuc.append(float(phi_at_R @ D_spin_ao @ phi_at_R))
    return float(np.trace(D_spin_mo)), atom_s_spin, rho_nuc


def compute_pocket_6d_hessian_v36(x_v36, spec36):
    """
    Compute exact 6D symmetry-blocked Eckart Hessian (3 A1 + 2 B2 + 1 A2 internal modes)
    of the planar C2v trapezoid 1B2 pocket stationary point in V36 FS-CPP.
    """
    rNa, rK, yK = x_v36
    at0 = [('Na', [0.5*rNa, 0, 0]), ('Na', [-0.5*rNa, 0, 0]),
           ('K',  [0.5*rK, yK, 0]), ('K',  [-0.5*rK, yK, 0])]
    coords0 = np.array([p for _, p in at0], dtype=float)
    syms = [s for s, _ in at0]
    masses_au = np.array([(22.98976928 if s == 'Na' else 38.96370649) * AMU_TO_ME for s in syms])
    mw = np.sqrt(masses_au)
    com = np.sum(masses_au[:, None] * coords0, axis=0) / np.sum(masses_au)
    rc = coords0 - com[None, :]
    ext = []
    for axis in range(3):
        v = np.zeros((4, 3)); v[:, axis] = mw; ext.append(v.ravel())
    for axis in range(3):
        e_ax = np.zeros(3); e_ax[axis] = 1.0
        ext.append(np.array([mw[i] * np.cross(e_ax, rc[i]) for i in range(4)]).ravel())
    Q_ext, _ = np.linalg.qr(np.column_stack(ext))

    raw_cands = {
        'A1': [
            np.array([[1,0,0],[-1,0,0],[0,0,0],[0,0,0]], float),
            np.array([[0,0,0],[0,0,0],[1,0,0],[-1,0,0]], float),
            np.array([[0,-1,0],[0,-1,0],[0,1,0],[0,1,0]], float),
        ],
        'B2': [
            np.array([[-1,0,0],[-1,0,0],[1,0,0],[1,0,0]], float),
            np.array([[0,1,0],[0,-1,0],[0,-1,0],[0,1,0]], float),
        ],
        'A2': [
            np.array([[0,0,1],[0,0,-1],[0,0,-1],[0,0,1]], float),
        ],
    }

    def eval_s0(coords, ir_mode):
        at = [(syms[i], coords[i].tolist()) for i in range(4)]
        if ir_mode == 'A1':   # preserves C2v: 1B2 is ir=1 (sig_x:-, sig_z:+)
            filt = [1]
        elif ir_mode == 'B2': # preserves Cs(sig_z): 1A' is ir=0 (sig_z:+)
            filt = [0]
        else:                 # A2 preserves C2y: 1B is ir=1 (C2y:-)
            filt = [1]
        r = eval_tetramer_abelian(at, custom_shells=spec36, cpp_mode='FS', n_s_per_ir=1, n_t_per_ir=0, irrep_filter=filt, tol=1e-7)
        return float(r['singlets'][0]['E'])

    E0 = eval_s0(coords0, 'A1')
    freqs_by_ir = {}
    all_f = []
    for ir_name, cands in raw_cands.items():
        U_mw = [(c * mw[:, None]).ravel() for c in cands]
        U_mw = [u - Q_ext @ (Q_ext.T @ u) for u in U_mw]
        B_mw, _ = np.linalg.qr(np.column_stack(U_mw))
        nb = B_mw.shape[1]
        B_cart = np.array([(B_mw[:, k].reshape(4, 3) / mw[:, None]) for k in range(nb)])
        dq = 0.02 / np.max(np.abs(B_cart))
        H_blk = np.zeros((nb, nb))
        for i in range(nb):
            ep = eval_s0(coords0 + dq * B_cart[i], ir_name)
            em = eval_s0(coords0 - dq * B_cart[i], ir_name)
            H_blk[i, i] = (ep - 2.0 * E0 + em) / (dq * dq)
            for j in range(i + 1, nb):
                epp = eval_s0(coords0 + dq * B_cart[i] + dq * B_cart[j], ir_name)
                epm = eval_s0(coords0 + dq * B_cart[i] - dq * B_cart[j], ir_name)
                emp = eval_s0(coords0 - dq * B_cart[i] + dq * B_cart[j], ir_name)
                emm = eval_s0(coords0 - dq * B_cart[i] - dq * B_cart[j], ir_name)
                H_blk[i, j] = H_blk[j, i] = (epp - epm - emp + emm) / (4.0 * dq * dq)
        evals = np.linalg.eigvalsh(H_blk)
        fs = [float(np.sign(ev) * np.sqrt(abs(ev)) * HARTREE_TO_CM) for ev in evals]
        freqs_by_ir[ir_name] = fs
        all_f.extend(fs)
    all_f.sort()
    return freqs_by_ir, all_f


def verify_man_doorway_goe(N_s0=80, N_t0=16, g_B=3, kappa_st=25.0, x_hf=0.08, n_trials=12, seed=123):
    """
    Directly diagonalize coupled (S0 + T1) GOE blocks for J=0 (DOS rho_A) and J'=1 (DOS rho_B = 3*rho_A)
    and compute Man et al. (2022) Eq. (4) Omega_Man^(T1) = (rho_A_eff + rho_B_eff) * rms(<alpha_A | H_FC | beta_B>)
    numerically using the measured central-window coupled densities of states (eliminating finite-bandwidth
    semicircle stretching), comparing against the analytical Breit-Wigner doorway identity.
    """
    rng = np.random.default_rng(seed)
    N_s1, N_t1 = g_B * N_s0, g_B * N_t0
    R = 2.0 * N_s0 / np.pi
    def make_goe(N):
        v = R / (2.0 * np.sqrt(N))
        A = rng.standard_normal((N, N))
        return (A + A.T) * (v / np.sqrt(2.0))
    rho_s0, rho_t0 = 1.0, N_t0 / float(N_s0)
    rho_s1 = g_B * rho_s0
    Gamma_1 = 1.0 / (2.0 * np.pi * rho_s0)
    v_so0 = np.sqrt(kappa_st * Gamma_1 / (2.0 * np.pi * rho_t0))
    Gamma_TS = 2.0 * np.pi * (v_so0 ** 2) * rho_s0
    v_so1 = np.sqrt(Gamma_TS / (2.0 * np.pi * rho_s1))
    h_hf = x_hf * Gamma_TS
    win = 0.15 * R
    v2_list, rA_list, rB_list = [], [], []
    for _ in range(n_trials):
        Ht_N1 = make_goe(N_t0)
        HA = np.zeros((N_s0 + N_t0, N_s0 + N_t0))
        HA[:N_s0, :N_s0] = make_goe(N_s0); HA[N_s0:, N_s0:] = Ht_N1
        VA = rng.standard_normal((N_s0, N_t0)) * v_so0
        HA[:N_s0, N_s0:] = VA; HA[N_s0:, :N_s0] = VA.T
        eA, uA = eigh(HA)

        HB = np.zeros((N_s1 + N_t1, N_s1 + N_t1))
        HB[:N_s1, :N_s1] = make_goe(N_s1)
        HB[N_s1:N_s1 + N_t0, N_s1:N_s1 + N_t0] = Ht_N1
        HB[N_s1 + N_t0:, N_s1 + N_t0:] = make_goe(N_t1 - N_t0)
        VB = rng.standard_normal((N_s1, N_t1)) * v_so1
        HB[:N_s1, N_s1:] = VB; HB[N_s1:, :N_s1] = VB.T
        eB, uB = eigh(HB)

        mA = np.abs(eA) < win
        mB = np.abs(eB) < win
        rA_list.append(float(np.sum(mA)) / (2.0 * win))
        rB_list.append(float(np.sum(mB)) / (2.0 * win))
        M_AB = h_hf * (uA[N_s0:, mA].T @ uB[N_s1:N_s1 + N_t0, mB])
        near = np.abs(eA[mA][:, None] - eB[mB][None, :]) < 0.15 * Gamma_TS
        v2_list.append(float(np.mean(M_AB[near] ** 2)))
    om_num = (float(np.mean(rA_list)) + float(np.mean(rB_list))) * np.sqrt(float(np.mean(v2_list)))
    om_anal = np.sqrt(((1.0 + g_B) ** 2 / (2.0 * (np.pi ** 2) * g_B)) * kappa_st) * x_hf
    return float(om_num), float(om_anal)


def sim_doorway_rmt_physical(N_s=24, N_t=6, m_out=4, kappa_st=80.0, omega_man_1ch=0.50, n_ens=80, seed=2026):
    """
    4-sector coupled GOE doorway S-matrix with physical diagonal-in-spatial-T1 hyperfine coupling
    parameterized directly by Man et al. Eq. (4) per-channel rms coupling Omega_Man (equal-DOS blocks).
    Returns (mean_P_ret, se_P_ret) over n_ens disorder realizations.
    """
    rng = np.random.default_rng(seed)
    R = 2.0 * N_s / np.pi
    def make_goe(N):
        v = R / (2.0 * np.sqrt(N))
        A = rng.standard_normal((N, N))
        return (A + A.T) * (v / np.sqrt(2.0))
    rho_s, rho_t = 1.0, N_t / float(N_s)
    Gamma_1 = 1.0 / (2.0 * np.pi * rho_s)
    v_so = np.sqrt(kappa_st * Gamma_1 / (2.0 * np.pi * rho_t))
    Gamma_TS = 2.0 * np.pi * (v_so ** 2) * rho_s
    x_hf = omega_man_1ch * np.pi / np.sqrt(2.0 * kappa_st)
    h_hf = x_hf * Gamma_TS
    norm_ws = np.sqrt(2.0 * N_s / (np.pi * rho_s))
    N_tot = N_s + N_t + m_out * (N_t + N_s)
    o0, o1, o2, o3 = 0, N_s, N_s + N_t, N_s + N_t + m_out * N_t
    N_ch = 1 + m_out
    I_ch = np.eye(N_ch, dtype=complex)
    Es = np.linspace(-2.0, 2.0, 9)
    real_means = []
    for _ in range(n_ens):
        H = np.zeros((N_tot, N_tot))
        Ht = make_goe(N_t)
        H[o0:o1, o0:o1] = make_goe(N_s)
        H[o1:o2, o1:o2] = Ht
        V0 = rng.standard_normal((N_s, N_t)) * v_so
        H[o0:o1, o1:o2] = V0; H[o1:o2, o0:o1] = V0.T
        for k in range(m_out):
            ts = slice(o2 + k * N_t, o2 + (k + 1) * N_t)
            ss = slice(o3 + k * N_s, o3 + (k + 1) * N_s)
            H[ts, ts] = Ht; H[ss, ss] = make_goe(N_s)
            V = rng.standard_normal((N_t, N_s)) * v_so
            H[ts, ss] = V; H[ss, ts] = V.T
            Vh_k = h_hf * np.eye(N_t)
            H[o1:o2, ts] = Vh_k; H[ts, o1:o2] = Vh_k.T
        W = np.zeros((N_tot, N_ch))
        q0 = rng.standard_normal(N_s); W[o0:o1, 0] = (q0 / np.linalg.norm(q0)) * norm_ws
        for k in range(m_out):
            qk = rng.standard_normal(N_s)
            W[o3 + k * N_s:o3 + (k + 1) * N_s, 1 + k] = (qk / np.linalg.norm(qk)) * norm_ws
        Heff = H - 0.5j * (W @ W.T)
        p_e = []
        for E0 in Es:
            G0 = np.linalg.solve(E0 * np.eye(N_tot) - Heff, W)
            S0 = I_ch - 1j * (W.T @ G0)
            p_e.append(float(np.abs(S0[0, 0]) ** 2))
        real_means.append(float(np.mean(p_e)))
    arr = np.array(real_means)
    se = float(np.std(arr, ddof=1) / np.sqrt(len(arr))) if len(arr) > 1 else 0.0
    return float(np.mean(arr)), se


# =============================================================================
# 11. Top-Level Picklable Workers for ProcessPoolExecutor (spawn-safe)
# =============================================================================
def _d2h(rNa, rK):
    return [('Na', [0.5 * rNa, 0.0, 0.0]), ('Na', [-0.5 * rNa, 0.0, 0.0]),
            ('K',  [0.0, 0.5 * rK, 0.0]),  ('K',  [0.0, -0.5 * rK, 0.0])]


def _trap(rNa, rK, yK):
    return [('Na', [0.5 * rNa, 0.0, 0.0]), ('Na', [-0.5 * rNa, 0.0, 0.0]),
            ('K',  [0.5 * rK,  yK,  0.0]), ('K',  [-0.5 * rK,  yK,  0.0])]


def _worker_monomer(args):
    mode, cpp, comp_freq = args
    spec = make_val_basis_spec(mode, cpp)
    mr = compute_monomer_ref(custom_shells=spec, cpp_mode=cpp, optimize_r=True, compute_freq=comp_freq)
    return (mode, cpp), spec, mr


def _worker_monomer_cas(args):
    mode, cpp = args
    spec = make_val_basis_spec(mode, cpp)
    return compute_monomer_cas_ref(spec, cpp, n_act_mo=2)


def _worker_v56_point(args):
    name, at, tgts, ks0, ks1, kt1, need_soc, need_spin, spec56_fs = args
    need_v = need_soc or need_spin
    r = eval_tetramer_targets(at, spec56_fs, 'FS', tgts, tol=1e-7, return_vecs=need_v)
    bsse = compute_cp_bsse_dimer(at, custom_shells=spec56_fs, cpp_mode='FS', eri_full=r['eri'])
    e_s0 = r['res'][ks0][0]['E']
    e_s1 = r['res'][ks1][0]['E'] if ks1 is not None else np.nan
    e_t1 = r['res'][kt1][0]['E']
    soc_val = None
    if need_soc:
        soc_val, _ = compute_soc_4e(r['res'][ks0][0]['C_fci'], r['res'][kt1][0]['C_fci'], r['C_mo'],
                                    compute_so_ecp_matrix(r['shells'], at, SO_ECP_PARAMS))
    spin_res = None
    if need_spin:
        spin_res = compute_triplet_spin_density(r['res'][kt1][0]['C_fci'], r['C_mo'], r['S_ao'], r['shells'], at)
    return name, e_s0, e_s1, e_t1, bsse, soc_val, spin_res


def _worker_v56_diag(args):
    tag, at, cpp, spec, tgts, active_mos = args
    if active_mos is not None:
        r = eval_tetramer_abelian(at, custom_shells=spec, cpp_mode=cpp, n_s_per_ir=1, n_t_per_ir=0,
                                  irrep_filter=[0, 1], tol=1e-7, active_mos=active_mos)
        return tag, [s['E'] for s in r['singlets']]
    r = eval_tetramer_targets(at, spec, cpp, tgts, tol=1e-6)
    return tag, [r['res'][(sp, ir)][0]['E'] for sp, ir, _ in tgts]


def _worker_v76_task(args):
    tag, at, cpp, spec, tgts, do_bsse, do_soc = args
    r = eval_tetramer_targets(at, spec, cpp, tgts, tol=1e-6, return_vecs=do_soc)
    bsse = compute_cp_bsse_dimer(at, custom_shells=spec, cpp_mode=cpp, eri_full=r['eri']) if do_bsse else 0.0
    es = { (sp, ir): r['res'][(sp, ir)][0]['E'] for sp, ir, _ in tgts }
    soc = None
    if do_soc:
        ks0, kt1 = (tgts[0][0], tgts[0][1]), (tgts[1][0], tgts[1][1])
        soc, _ = compute_soc_4e(r['res'][ks0][0]['C_fci'], r['res'][kt1][0]['C_fci'], r['C_mo'],
                                compute_so_ecp_matrix(r['shells'], at, SO_ECP_PARAMS))
    return tag, es, bsse, soc


def _worker_berry_pt(args):
    loop_tag, k, n_pts, radius, shift_g, spec36 = args
    rNa, rK, yK = 6.8600, 8.9050, 6.8753
    phi = 2.0 * np.pi * k / n_pts
    qg = shift_g + radius * np.cos(phi)
    qh = radius * np.sin(phi)
    at = [('Na', [0.5 * rNa, 0, 0]), ('Na', [-0.5 * rNa, 0, 0]),
          ('K',  [0.5 * (rK + qg) + qh, yK, 0]), ('K', [-0.5 * (rK + qg) + qh, yK, 0])]
    r = eval_tetramer_abelian(at, custom_shells=spec36, cpp_mode='FS', n_s_per_ir=1, n_t_per_ir=0,
                              irrep_filter=lambda nm: 'sig_z:-' not in nm, tol=1e-6, return_vecs=True)
    return loop_tag, k, r['singlets'][0]['C_fci'], r['C_mo'], r['shells']


def _worker_hess_pt(args):
    key, coords, syms, ir_mode, spec36 = args
    at = [(syms[i], coords[i].tolist()) for i in range(4)]
    filt = [1] if ir_mode in ('A1', 'A2') else [0]
    r = eval_tetramer_abelian(at, custom_shells=spec36, cpp_mode='FS', n_s_per_ir=1, n_t_per_ir=0,
                              irrep_filter=filt, tol=1e-7)
    return key, float(r['singlets'][0]['E'])


def _worker_cbs_singlepoint(args):
    """On-demand large-basis (V76_MM / V96_FS / V104_FS / V104_MM) single-point worker for --full-cbs."""
    tag, mode, cpp, at, tgts = args
    spec = make_val_basis_spec(mode, cpp)
    ref = 2.0 * compute_monomer_ref(custom_shells=spec, cpp_mode=cpp, optimize_r=True, compute_freq=False)['E_mon']
    r = eval_tetramer_targets(at, spec, cpp, tgts, tol=1e-7, return_vecs=False)
    bsse = compute_cp_bsse_dimer(at, custom_shells=spec, cpp_mode=cpp, eri_full=r['eri'])
    raws = [(r['res'][(sp, ir)][0]['E'] - ref) * HARTREE_TO_CM for sp, ir, _ in tgts]
    avg = float(np.mean(raws))
    return tag, raws, avg, bsse, avg - bsse


# =============================================================================
# 12. Main 7-Module Independent Verification Suite (Parallelized with stdlib)
# =============================================================================
def run_verification(full_cbs=False):
    t_start = time.time()
    n_workers = min(12, os.cpu_count() or 1)
    print(f"=== PC-002325 Independent Verification Suite (Revised, {n_workers} workers) ===", flush=True)

    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp.get_context('spawn')) as ex:
        # Launch all monomer reference optimizations asynchronously right away!
        fut_mons = [ex.submit(_worker_monomer, a) for a in [
            ('V36', 'FS', True),
            ('V56', 'FS', True),
            ('V56', 'MM', False),
            ('V56', 'none', False),
            ('V76', 'FS', False),
            ('V76', 'MM', False),
        ]]
        fut_cas_mon = ex.submit(_worker_monomer_cas, ('V56', 'none'))

        # --- MODULE 1: Exactness, 3D Invariance, Size Consistency, & Abelian FCI ---
        t0 = time.time()
        spec20 = make_val_basis_spec('V20', 'FS')
        at_mon = [('Na', [0., 0., 0.]), ('K', [0., 0., 6.61])]
        sh_m = build_basis(at_mon, custom_shells=spec20)
        mm = compute_1e_and_cpp_matrices(sh_m, at_mon, cpp_mode='FS')
        erim = compute_eri_spherical(sh_m)
        Xm = symmetric_orth(mm['S'])
        hmm, gmm = ao_to_mo(mm['T'] + mm['V_nuc'] + mm['V_ecp'] + mm['V_cpp_1e'], erim, Xm)
        gmm = add_cpp_2e_in_mo(gmm, mm['F_cpp'], Xm)
        E_mon20, _, _ = solve_fci_2e(hmm, gmm, mm['E_nuc'] + mm['E_cpp_0e'], 'singlet', n_roots=1)

        at_far = [('Na', [0., 0., 0.]), ('K', [0., 0., 6.61]), ('Na', [2000., 0., 0.]), ('K', [2000., 0., 6.61])]
        r_far = eval_tetramer_abelian(at_far, custom_shells=spec20, cpp_mode='FS', n_s_per_ir=1, n_t_per_ir=0, irrep_filter=[0], tol=1e-10)
        sc_err_cm = abs((r_far['singlets'][0]['E'] - 2.0 * E_mon20[0]) * HARTREE_TO_CM)
        assert sc_err_cm < 1e-4, f"Size consistency error too large: {sc_err_cm}"

        at_d2h = [('Na', [4.75, 0, 0]), ('Na', [-4.75, 0, 0]), ('K', [0, 6.5, 0]), ('K', [0, -6.5, 0])]
        sh20 = build_basis(at_d2h, custom_shells=spec20)
        m20 = compute_1e_and_cpp_matrices(sh20, at_d2h, cpp_mode='FS')
        eri20 = compute_eri_spherical(sh20)
        h20 = m20['T'] + m20['V_nuc'] + m20['V_ecp'] + m20['V_cpp_1e']
        sym20 = detect_abelian_symmetry(at_d2h, sh20)
        _, _, C20, ir20 = run_rhf_abelian(h20, eri20, m20['F_cpp'], m20['S'], sym20, 4)
        hm20, gm20 = ao_to_mo(h20, eri20, C20)
        gm20 = add_cpp_2e_in_mo(gm20, m20['F_cpp'], C20)
        Ec20 = m20['E_nuc'] + m20['E_cpp_0e']
        Es_unb, _, _ = solve_fci_4e(hm20, gm20, Ec20, +1, n_roots=3, tol=1e-10)
        all_ab = []
        for ir in range(4):
            ev, _, _, _ = solve_fci_4e_abelian(hm20, gm20, ir20, sym20['n_irreps'], Ec20, +1, ir, n_roots=2, tol=1e-10)
            all_ab.extend(ev.tolist())
        abel_err = float(np.max(np.abs(Es_unb - np.sort(all_ab)[:3])))
        assert abel_err < 1e-12, f"Abelian FCI mismatch: {abel_err}"

        at_rot0 = [('Na', [4.0, 0, 0]), ('Na', [-4.0, 0, 0]), ('K', [0, 6.0, 0]), ('K', [0, -6.0, 0])]
        th1, th2 = 0.73, 1.19
        Rx = np.array([[1, 0, 0], [0, np.cos(th1), -np.sin(th1)], [0, np.sin(th1), np.cos(th1)]])
        Rz = np.array([[np.cos(th2), -np.sin(th2), 0], [np.sin(th2), np.cos(th2), 0], [0, 0, 1]])
        R3 = Rz @ Rx
        at_r = [(s, (R3 @ np.array(p)).tolist()) for s, p in at_rot0]
        r_o = eval_tetramer_abelian(at_rot0, custom_shells=spec20, cpp_mode='FS', n_s_per_ir=2, n_t_per_ir=1, irrep_filter=[0, 3], return_vecs=True, tol=1e-9)
        r_r = eval_tetramer_abelian(at_r,    custom_shells=spec20, cpp_mode='FS', n_s_per_ir=2, n_t_per_ir=1, irrep_filter=[0, 3], return_vecs=True, tol=1e-9)
        so_o, _ = compute_soc_4e(r_o['singlets'][0]['C_fci'], r_o['triplets'][0]['C_fci'], r_o['C_mo'], compute_so_ecp_matrix(r_o['shells'], at_rot0, SO_ECP_PARAMS))
        so_r, _ = compute_soc_4e(r_r['singlets'][0]['C_fci'], r_r['triplets'][0]['C_fci'], r_r['C_mo'], compute_so_ecp_matrix(r_r['shells'], at_r, SO_ECP_PARAMS))
        so_rot_err = abs(so_o - so_r)
        assert so_rot_err < 1e-6, f"SO-ECP rotational invariance failed: {so_rot_err}"
        print(f"[PASS] Module 1 ({time.time()-t0:.1f}s): size-consistency err={sc_err_cm:.2e} cm^-1, Abelian FCI err={abel_err:.2e} Eh, 4e SO-ECP 3D-rot err={so_rot_err:.2e} cm^-1", flush=True)

        # --- MODULE 2: Atomic, Dimer, & Semilocal SO-ECP Benchmarks ---
        t0 = time.time()
        for sym, exp_ip, exp_sp, fs_g, fs_e in [('Na', 41449.5, 16968.0, 17.196, 5.630), ('K', 35009.8, 13024.0, 57.710, 18.760)]:
            at_a = [(sym, [0., 0., 0.])]
            sh_a = build_basis(at_a, basis_level='spdf_uncontr')
            ma = compute_1e_and_cpp_matrices(sh_a, at_a, cpp_mode='FS')
            ev_a, C_a = eigh(ma['T'] + ma['V_nuc'] + ma['V_ecp'] + ma['V_cpp_1e'], ma['S'])
            ip_cm = -ev_a[0] * HARTREE_TO_CM
            sp_cm = (ev_a[1] - ev_a[0]) * HARTREE_TO_CM
            assert abs(ip_cm - exp_ip) < 70.0 and abs(sp_cm - exp_sp) < 70.0
            ao_l = [sh_i['l'] for sh_i in sh_a for _ in range(2 * sh_i['l'] + 1)]
            p_ao = [i for i, l in enumerate(ao_l) if l == 1]
            p_ks, k = [], 0
            while k < len(ev_a):
                v = C_a[:, k]
                if float(v[p_ao] @ ma['S'][np.ix_(p_ao, p_ao)] @ v[p_ao]) > 0.99:
                    p_ks.append(k); k += 3
                else:
                    k += 1
            A_so_a = compute_so_ecp_matrix(sh_a, at_a, SO_ECP_PARAMS)
            sx = np.array([[0, 1], [1, 0]], dtype=complex)
            sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
            sz = np.array([[1, 0], [0, -1]], dtype=complex)
            def fs_split(k0):
                Cp = C_a[:, k0:k0 + 3]
                Hs = sum(np.kron(1j * (Cp.T @ A_so_a[mu] @ Cp), 0.5 * sm) for mu, sm in enumerate([sx, sy, sz]))
                e = np.linalg.eigvalsh(Hs)
                return float(e[-1] - e[0])
            g_spl, e_spl = fs_split(p_ks[0]), fs_split(p_ks[1])
            assert abs(g_spl - fs_g) < 0.05 and abs(e_spl - fs_e) / fs_e < 0.07

        at_nk = [('Na', [0, 0, 0]), ('K', [0, 0, 7.80])]
        sh_nk = build_basis(at_nk, basis_level='spd_uncontr')
        mnk = compute_1e_and_cpp_matrices(sh_nk, at_nk, cpp_mode='FS')
        erink = compute_eri_spherical(sh_nk)
        Xnk = symmetric_orth(mnk['S'])
        hmk, gmk = ao_to_mo(mnk['T'] + mnk['V_nuc'] + mnk['V_ecp'] + mnk['V_cpp_1e'], erink, Xnk)
        gmk = add_cpp_2e_in_mo(gmk, mnk['F_cpp'], Xnk)
        Es_nk, vs_nk, _ = solve_fci_2e(hmk, gmk, mnk['E_nuc'] + mnk['E_cpp_0e'], 'singlet', n_roots=2)
        Et_nk, vt_nk, _ = solve_fci_2e(hmk, gmk, mnk['E_nuc'] + mnk['E_cpp_0e'], 'triplet', n_roots=3)
        Mnk = hmk.shape[0]
        i0, j0 = np.triu_indices(Mnk, k=0); i1, j1 = np.triu_indices(Mnk, k=1)
        CS_A = np.zeros((Mnk, Mnk)); f0 = np.where(i0 == j0, 1.0, np.sqrt(0.5))
        CS_A[i0, j0] = vs_nk[:, 1] * f0; CS_A[j0, i0] = vs_nk[:, 1] * f0
        A_nk_mo = [Xnk.T @ A @ Xnk for A in compute_so_ecp_matrix(sh_nk, at_nk, SO_ECP_PARAMS)]
        h_Ab_sq = 0.0
        for r_pi in (1, 2):
            CT = np.zeros((Mnk, Mnk))
            CT[i1, j1] = vt_nk[:, r_pi] * np.sqrt(0.5); CT[j1, i1] = -vt_nk[:, r_pi] * np.sqrt(0.5)
            ga = CS_A @ CT.T
            h_Ab_sq += sum(float(np.sum(A_nk_mo[mu] * ga)) ** 2 for mu in range(3))
        h_Ab = float(np.sqrt(h_Ab_sq))
        assert 15.0 < h_Ab < 21.0, f"NaK A~b SOC out of range: {h_Ab}"
        print(f"[PASS] Module 2 ({time.time()-t0:.1f}s): Na/K atomic IPs, 4p/5p FS within 6% of NIST, NaK <A^1Sig+|H_SO|b^3Pi_0+> = {h_Ab:.2f} cm^-1", flush=True)

        # Collect monomer references (already completed in parallel during Modules 1 & 2!)
        specs, mrefs = {}, {}
        for fut in fut_mons:
            key, sp_d, mr = fut.result()
            specs[key] = sp_d
            mrefs[key] = mr
        ref56_cas = 2.0 * fut_cas_mon.result()
        spec36 = specs[('V36', 'FS')]
        spec56_fs, spec56_mm, spec56_nc = specs[('V56', 'FS')], specs[('V56', 'MM')], specs[('V56', 'none')]
        spec76_fs, spec76_mm = specs[('V76', 'FS')], specs[('V76', 'MM')]
        ref56_fs, ref56_mm, ref56_nc = 2.0 * mrefs[('V56', 'FS')]['E_mon'], 2.0 * mrefs[('V56', 'MM')]['E_mon'], 2.0 * mrefs[('V56', 'none')]['E_mon']
        ref76_fs, ref76_mm = 2.0 * mrefs[('V76', 'FS')]['E_mon'], 2.0 * mrefs[('V76', 'MM')]['E_mon']
        assert abs(mrefs[('V56', 'FS')]['r_e'] - 6.5978) < 0.01 and abs(mrefs[('V56', 'FS')]['omega_e_cm'] - 123.6) < 1.0
        assert abs(mrefs[('V36', 'FS')]['omega_e_cm'] - 117.08) < 0.2

        # Submit ALL independent heavy jobs (V76, V56, Berry phase, 6D pocket Hessian) into the SAME pool
        # largest jobs first (LPT scheduling) so all 8 workers stay 100% utilized!
        t_par = time.time()
        at_pock76 = _trap(6.40368, 7.96404, 7.14147)
        at_meci76 = _trap(6.82129, 8.82428, 6.80419)
        at_trap56 = _trap(6.8307, 8.7982, 6.7858)

        # Split V76 MECI into two 1-irrep parallel tasks (~25s each instead of 50s sequential!)
        futs_v76 = [
            ex.submit(_worker_v76_task, ('MIN_S0_FS',  _d2h(12.5823, 7.6356), 'FS', spec76_fs, [(+1, 0, 1)], True, False)),
            ex.submit(_worker_v76_task, ('POCKET_FS',  at_pock76, 'FS', spec76_fs, [(+1, 1, 1)], True,  False)),
            ex.submit(_worker_v76_task, ('POCKET_MM',  at_pock76, 'MM', spec76_mm, [(+1, 1, 1)], True,  False)),
            ex.submit(_worker_v76_task, ('MECI_A1',    at_meci76, 'FS', spec76_fs, [(+1, 0, 1)], True,  False)),
            ex.submit(_worker_v76_task, ('MECI_B2',    at_meci76, 'FS', spec76_fs, [(+1, 1, 1)], False, False)),
            ex.submit(_worker_v76_task, ('MECP_NA',    _d2h(6.81936, 13.01976), 'FS', spec76_fs, [(+1, 0, 1), (-1, 3, 1)], True, True)),
            ex.submit(_worker_v76_task, ('MECP_K',     _d2h(9.50967, 10.85836), 'FS', spec76_fs, [(+1, 0, 1), (-1, 3, 1)], True, True)),
        ]

        v56_specs = [
            ('MIN_S0_D2h_Kshort',   _d2h(12.5823,  7.6356), [(+1,0,1), (+1,3,1), (-1,3,1)], (+1,0), (+1,3), (-1,3), -4345.2, -4208.2,  +520.1, False, False),
            ('MIN_T1_D2h',          _d2h( 7.3529, 12.4804), [(+1,0,1), (-1,3,1)],           (+1,0), None,   (-1,3),  -447.6,  -295.9, -1205.1, False, True),
            ('MECP_ST_D2h_Nashort', _d2h( 6.8352, 12.9133), [(+1,0,1), (-1,3,1)],           (+1,0), None,   (-1,3), -1117.8,  -956.2, -1117.4, True,  False),
            ('MECP_ST_D2h_Kside',   _d2h( 9.4502, 10.8168), [(+1,0,1), (-1,3,1)],           (+1,0), None,   (-1,3),  -772.8,  -677.2,  -772.9, True,  False),
            ('MECI_D2h_AgB1g',      _d2h( 9.3634, 13.7219), [(+1,0,1), (+1,3,1), (-1,3,1)], (+1,0), (+1,3), (-1,3), +2467.8, +2584.1,  +727.8, False, False),
            ('MECI_C2v_trap_A1B2',  at_trap56,              [(+1,0,1), (+1,1,1), (-1,1,1)], (+1,0), (+1,1), (-1,1),  +738.3,  +807.8,  -460.4, False, False),
            ('TS_C2v_B2_pocket',    _trap(6.36415, 7.90123, 7.11108), [(+1,1,1), (+1,0,1), (-1,1,1)], (+1,1), (+1,0), (-1,1), +116.4, +202.9, -988.9, False, False),
        ]
        futs_v56 = [ex.submit(_worker_v56_point, (nm, at, tgts, ks0, ks1, kt1, nsoc, nsp, spec56_fs))
                    for nm, at, tgts, ks0, ks1, kt1, _, _, _, nsoc, nsp in v56_specs]

        futs_diag = [
            ex.submit(_worker_v56_diag, ('V56_MM',    at_trap56, 'MM',   spec56_mm, [(+1,0,1), (+1,1,1)], None)),
            ex.submit(_worker_v56_diag, ('V56_noCPP', at_trap56, 'none', spec56_nc, [(+1,0,1), (+1,1,1)], None)),
            ex.submit(_worker_v56_diag, ('CAS44',     at_trap56, 'none', spec56_nc, None, 4)),
            ex.submit(_worker_v56_diag, ('Entr_R11',  [('Na', [-5.5, 3.3, 0]), ('K', [-5.5, -3.3, 0]), ('Na', [5.5, -3.3, 0]), ('K', [5.5, 3.3, 0])], 'FS', spec56_fs, [(+1,0,1)], None)),
            ex.submit(_worker_v56_diag, ('K_to_ST1',  _d2h(11.0, 9.2), 'FS', spec56_fs, [(+1,0,1)], None)),
            ex.submit(_worker_v56_diag, ('Shear_0.8', [('Na',[3.18208,0,0]),('Na',[-3.18208,0,0]),('K',[4.75062,7.11108,0]),('K',[-3.15062,7.11108,0])], 'FS', spec56_fs, [(+1,0,1)], None)),
        ]

        # Berry phase 8-pt encircling + 8-pt control
        futs_berry = []
        for loop_tag, shift_g in [('enc', 0.0), ('ctl', 0.80)]:
            for k_pt in range(8):
                futs_berry.append(ex.submit(_worker_berry_pt, (loop_tag, k_pt, 8, 0.20, shift_g, spec36)))

        # 6D symmetry-blocked Eckart Hessian of TS_C2v_B2_pocket in V36 FS-CPP (3 A1 + 2 B2 + 1 A2)
        at0_h = _trap(6.40518, 7.98274, 7.16805)
        coords0_h = np.array([p for _, p in at0_h], dtype=float)
        syms_h = [s for s, _ in at0_h]
        masses_h = np.array([(22.98976928 if s == 'Na' else 38.96370649) * AMU_TO_ME for s in syms_h])
        mw_h = np.sqrt(masses_h)
        com_h = np.sum(masses_h[:, None] * coords0_h, axis=0) / np.sum(masses_h)
        rc_h = coords0_h - com_h[None, :]
        ext_h = []
        for ax in range(3):
            v = np.zeros((4, 3)); v[:, ax] = mw_h; ext_h.append(v.ravel())
        for ax in range(3):
            e_ax = np.zeros(3); e_ax[ax] = 1.0
            ext_h.append(np.array([mw_h[i] * np.cross(e_ax, rc_h[i]) for i in range(4)]).ravel())
        Q_ext_h, _ = np.linalg.qr(np.column_stack(ext_h))
        raw_cands = {
            'A1': [np.array([[1,0,0],[-1,0,0],[0,0,0],[0,0,0]], float),
                   np.array([[0,0,0],[0,0,0],[1,0,0],[-1,0,0]], float),
                   np.array([[0,-1,0],[0,-1,0],[0,1,0],[0,1,0]], float)],
            'B2': [np.array([[-1,0,0],[-1,0,0],[1,0,0],[1,0,0]], float),
                   np.array([[0,1,0],[0,-1,0],[0,-1,0],[0,1,0]], float)],
            'A2': [np.array([[0,0,1],[0,0,-1],[0,0,-1],[0,0,1]], float)],
        }
        futs_hess = [ex.submit(_worker_hess_pt, ('E0', coords0_h, syms_h, 'A1', spec36))]
        blk_meta = {}
        for ir_name, cands in raw_cands.items():
            U_mw = [(c * mw_h[:, None]).ravel() for c in cands]
            U_mw = [u - Q_ext_h @ (Q_ext_h.T @ u) for u in U_mw]
            B_mw, _ = np.linalg.qr(np.column_stack(U_mw))
            nb = B_mw.shape[1]
            B_cart = np.array([(B_mw[:, k].reshape(4, 3) / mw_h[:, None]) for k in range(nb)])
            dq = 0.02 / np.max(np.abs(B_cart))
            blk_meta[ir_name] = (nb, dq)
            for i in range(nb):
                futs_hess.append(ex.submit(_worker_hess_pt, (f"{ir_name}_p_{i}", coords0_h + dq * B_cart[i], syms_h, ir_name, spec36)))
                futs_hess.append(ex.submit(_worker_hess_pt, (f"{ir_name}_m_{i}", coords0_h - dq * B_cart[i], syms_h, ir_name, spec36)))
                for j in range(i + 1, nb):
                    futs_hess.append(ex.submit(_worker_hess_pt, (f"{ir_name}_pp_{i}_{j}", coords0_h + dq * B_cart[i] + dq * B_cart[j], syms_h, ir_name, spec36)))
                    futs_hess.append(ex.submit(_worker_hess_pt, (f"{ir_name}_pm_{i}_{j}", coords0_h + dq * B_cart[i] - dq * B_cart[j], syms_h, ir_name, spec36)))
                    futs_hess.append(ex.submit(_worker_hess_pt, (f"{ir_name}_mp_{i}_{j}", coords0_h - dq * B_cart[i] + dq * B_cart[j], syms_h, ir_name, spec36)))
                    futs_hess.append(ex.submit(_worker_hess_pt, (f"{ir_name}_mm_{i}_{j}", coords0_h - dq * B_cart[i] - dq * B_cart[j], syms_h, ir_name, spec36)))

        # Wait and verify MODULE 3 (V56)
        v56_soc = {}
        t1_spin_res = None
        for fut, spec_row in zip(futs_v56, v56_specs):
            name, e_s0, e_s1, e_t1, bsse, soc_val, spin_res = fut.result()
            exp_s0, exp_s0cp, exp_t1 = spec_row[6], spec_row[7], spec_row[8]
            s0 = (e_s0 - ref56_fs) * HARTREE_TO_CM
            s1 = (e_s1 - ref56_fs) * HARTREE_TO_CM if not np.isnan(e_s1) else np.nan
            t1 = (e_t1 - ref56_fs) * HARTREE_TO_CM
            assert abs(s0 - exp_s0) < 2.0, f"{name} S0 mismatch: {s0} vs {exp_s0}"
            assert abs((s0 - bsse) - exp_s0cp) < 2.0, f"{name} S0_CP mismatch: {s0-bsse} vs {exp_s0cp}"
            assert abs(t1 - exp_t1) < 2.0, f"{name} T1 mismatch: {t1} vs {exp_t1}"
            if name.startswith('MECI'):
                assert abs(s1 - s0) < 1.5
            if name.startswith('MECP'):
                assert abs(t1 - s0) < 1.5
                v56_soc[name] = soc_val
            if name == 'MIN_T1_D2h':
                t1_spin_res = spin_res
            s1_str = f"{s1:+7.1f}" if not np.isnan(s1) else "    ---"
            print(f"    V56_FS {name:20s}: RAW S0={s0:+7.1f} S1={s1_str} T1={t1:+7.1f} | CP S0={s0-bsse:+7.1f} T1={t1-bsse:+7.1f}", flush=True)
        assert abs(v56_soc['MECP_ST_D2h_Nashort'] - 9.202) < 0.05
        assert abs(v56_soc['MECP_ST_D2h_Kside'] - 4.633) < 0.05

        diag_map = dict(f.result() for f in futs_diag)
        mm_avg = 0.5 * (diag_map['V56_MM'][0] + diag_map['V56_MM'][1] - 2.0 * ref56_mm) * HARTREE_TO_CM
        nc_gap = abs(diag_map['V56_noCPP'][1] - diag_map['V56_noCPP'][0]) * HARTREE_TO_CM
        cas_s0 = (diag_map['CAS44'][0] - ref56_cas) * HARTREE_TO_CM
        assert abs(mm_avg - 692.7) < 3.0 and nc_gap > 950.0 and cas_s0 > 2500.0
        for lbl, hi in [('Entr_R11', -400.0), ('K_to_ST1', -2900.0), ('Shear_0.8', -150.0)]:
            ep = (diag_map[lbl][0] - ref56_fs) * HARTREE_TO_CM
            assert ep < hi, f"{lbl} unexpected: {ep} vs < {hi}"
        print(f"    MECI_C2v_trap diagnostics: V56_MM avg={mm_avg:+.1f} cm^-1 | V56_noCPP split={nc_gap:.1f} cm^-1 | CAS(4,4) noCPP S0={cas_s0:+.1f} cm^-1", flush=True)
        print(f"[PASS] Module 3 ({time.time()-t_par:.1f}s elapsed): All 7 V56 geometries (incl. TS_C2v_B2_pocket & shear descent), SO-ECP ({v56_soc['MECP_ST_D2h_Nashort']:.2f}/{v56_soc['MECP_ST_D2h_Kside']:.2f} cm^-1), CPP/CAS shifts & MEP verified", flush=True)

        # Wait and verify MODULE 4 (V76 + Unified 6-term Error Budget)
        v76_map = {tag: (es, bsse, soc) for tag, es, bsse, soc in (f.result() for f in futs_v76)}
        e_min76_fs = (v76_map['MIN_S0_FS'][0][(+1, 0)] - ref76_fs) * HARTREE_TO_CM
        b_min76_fs = v76_map['MIN_S0_FS'][1]
        e_min76_cp = e_min76_fs - b_min76_fs
        assert abs(e_min76_fs - (-4357.74)) < 1.5 and abs(e_min76_cp - (-4304.30)) < 1.5

        e_p76_fs = (v76_map['POCKET_FS'][0][(+1, 1)] - ref76_fs) * HARTREE_TO_CM
        b_p76_fs = v76_map['POCKET_FS'][1]
        e_p76_fs_cp = e_p76_fs - b_p76_fs
        assert abs(e_p76_fs - 74.66) < 1.5 and abs(e_p76_fs_cp - 121.80) < 1.5

        e_p76_mm = (v76_map['POCKET_MM'][0][(+1, 1)] - ref76_mm) * HARTREE_TO_CM
        b_p76_mm = v76_map['POCKET_MM'][1]
        e_p76_mm_cp = e_p76_mm - b_p76_mm
        assert abs(e_p76_mm - 4.82) < 1.5 and abs(e_p76_mm_cp - 50.69) < 1.5

        e_m76_a1 = (v76_map['MECI_A1'][0][(+1, 0)] - ref76_fs) * HARTREE_TO_CM
        e_m76_b2 = (v76_map['MECI_B2'][0][(+1, 1)] - ref76_fs) * HARTREE_TO_CM
        b_m76 = v76_map['MECI_A1'][1]
        e_m76_avg = 0.5 * (e_m76_a1 + e_m76_b2)
        e_m76_cp = e_m76_avg - b_m76
        assert abs(e_m76_a1 - e_m76_b2) < 1.0 and abs(e_m76_avg - 628.27) < 1.5 and abs(e_m76_cp - 670.21) < 1.5

        print(f"    V76_FS MIN_S0_D2h_Kshort: RAW 1Ag={e_min76_fs:+7.2f}, BSSE={b_min76_fs:+6.2f}, CP={e_min76_cp:+7.2f} cm^-1", flush=True)
        print(f"    V76_FS TS_C2v_B2_pocket : RAW 1B2={e_p76_fs:+7.2f}, BSSE={b_p76_fs:+6.2f}, CP={e_p76_fs_cp:+7.2f} cm^-1", flush=True)
        print(f"    V76_MM TS_C2v_B2_pocket : RAW 1B2={e_p76_mm:+7.2f}, BSSE={b_p76_mm:+6.2f}, CP={e_p76_mm_cp:+7.2f} cm^-1", flush=True)
        print(f"    V76_FS MECI_C2v_trap    : 1A1={e_m76_a1:+7.2f}, 1B2={e_m76_b2:+7.2f}, gap={abs(e_m76_a1-e_m76_b2):.2f}, BSSE={b_m76:+6.2f}, CP={e_m76_cp:+7.2f} cm^-1", flush=True)

        v76_mecp_out = {}
        for tag, name, exp_raw, exp_cp, exp_soc in [
            ('MECP_NA', 'MECP_ST_D2h_Nashort', -1122.66, -1055.59, 6.192),
            ('MECP_K',  'MECP_ST_D2h_Kside',    -864.90,  -816.12, 5.107),
        ]:
            es_m, bm, socm = v76_map[tag]
            s0m = (es_m[(+1, 0)] - ref76_fs) * HARTREE_TO_CM
            t1m = (es_m[(-1, 3)] - ref76_fs) * HARTREE_TO_CM
            avgm = 0.5 * (s0m + t1m)
            cpm = avgm - bm
            assert abs(s0m - t1m) < 1.0 and abs(avgm - exp_raw) < 1.5 and abs(cpm - exp_cp) < 1.5 and abs(socm - exp_soc) < 0.08
            v76_mecp_out[name] = (cpm, socm)
            print(f"    V76_FS {name:18s}: S0={s0m:+7.2f}, T1={t1m:+7.2f}, gap={abs(s0m-t1m):.2f}, BSSE={bm:+6.2f}, CP={cpm:+7.2f}, H_SO={socm:.2f} cm^-1", flush=True)

        # Wait for Module 5 Hessian early? No, Module 5 completes in ~4s after Module 4; use live V36 monomer omega_e!
        w_mon_v36 = float(mrefs[('V36', 'FS')]['omega_e_cm'])

        # Transparent accounting of unified 6-term error budget inputs:
        #   - LIVE in default <120 s run: ALL FIVE V76_FS CP baselines (e_min76_cp, e_m76_cp,
        #     e_p76_fs_cp, v76_mecp_out), V76_MM TS_C2v_B2_pocket, V36 monomer omega_e, and V36 6D Hessian ZPE of TS_C2v_B2_pocket (Module 5).
        #   - PRECOMPUTED offline with this same script's make_val_basis_spec('V96'/'V104') + eval_tetramer_targets
        #     engine (reproducible live on demand via `python3 verify.py --full-cbs`, ~7-8 min):
        #       v104_cp (V104_FS [3s2p2d1f] CP), b104 (V104_FS BSSE), d_sp (V96_FS - V76_FS CP),
        #       d_mm (MM - FS CP: V104 for MECI/TS_B2, V76 for D2h points), and V36 seam ZPEs for the 4 non-pocket points.
        cbs_table = {
            'MIN_S0_D2h_Kshort':   {'v104_cp': -4450.23, 'd_sp': -11.94, 'b104': -49.06, 'd_mm': -65.65},
            'MECI_C2v_trap_A1B2':  {'v104_cp':  +604.18, 'd_sp':  -8.94, 'b104': -43.34, 'd_mm': -44.22},
            'TS_C2v_B2_pocket':    {'v104_cp':   +83.67, 'd_sp':  -4.88, 'b104': -47.65, 'd_mm': -73.42},
            'MECP_ST_D2h_Nashort': {'v104_cp': -1221.26, 'd_sp':  -8.82, 'b104': -50.56, 'd_mm': -17.59},
            'MECP_ST_D2h_Kside':   {'v104_cp':  -895.78, 'd_sp':  -4.17, 'b104': -39.38, 'd_mm': -64.84},
        }
        if full_cbs:
            print("    [--full-cbs] Recomputing V76_MM, V96_FS, V104_FS, and V104_MM single points live...", flush=True)
            t_cbs = time.time()
            cbs_jobs = [
                ('MIN_V104_FS',  'V104', 'FS', _d2h(12.5823, 7.6356),       [(+1, 0, 1)]),
                ('MIN_V96_FS',   'V96',  'FS', _d2h(12.5823, 7.6356),       [(+1, 0, 1)]),
                ('MIN_V76_MM',   'V76',  'MM', _d2h(12.5823, 7.6356),       [(+1, 0, 1)]),
                ('MECI_V104_FS', 'V104', 'FS', at_meci76,                   [(+1, 0, 1), (+1, 1, 1)]),
                ('MECI_V104_MM', 'V104', 'MM', at_meci76,                   [(+1, 0, 1), (+1, 1, 1)]),
                ('MECI_V96_FS56','V96',  'FS', at_trap56,                   [(+1, 0, 1), (+1, 1, 1)]),
                ('POCK_V104_FS', 'V104', 'FS', at_pock76,                   [(+1, 1, 1)]),
                ('POCK_V104_MM', 'V104', 'MM', at_pock76,                   [(+1, 1, 1)]),
                ('POCK_V96_FS',  'V96',  'FS', at_pock76,                   [(+1, 1, 1)]),
                ('NA_V104_FS',   'V104', 'FS', _d2h(6.81936, 13.01976),     [(+1, 0, 1), (-1, 3, 1)]),
                ('NA_V76_MM',    'V76',  'MM', _d2h(6.81936, 13.01976),     [(+1, 0, 1), (-1, 3, 1)]),
                ('NA_V96_FS56',  'V96',  'FS', _d2h(6.8352,  12.9133),      [(+1, 0, 1), (-1, 3, 1)]),
                ('K_V104_FS',    'V104', 'FS', _d2h(9.50967, 10.85836),     [(+1, 0, 1), (-1, 3, 1)]),
                ('K_V76_MM',     'V76',  'MM', _d2h(9.50967, 10.85836),     [(+1, 0, 1), (-1, 3, 1)]),
                ('K_V96_FS56',   'V96',  'FS', _d2h(9.4502,  10.8168),      [(+1, 0, 1), (-1, 3, 1)]),
            ]
            cbs_futs = [ex.submit(_worker_cbs_singlepoint, j) for j in cbs_jobs]
            cbs_res = {tag: (raws, avg, bsse, cp) for tag, raws, avg, bsse, cp in (f.result() for f in cbs_futs)}
            assert abs(cbs_res['MIN_V104_FS'][3] - (-4450.23)) < 1.5
            assert abs(cbs_res['MECI_V104_FS'][3] - (+604.18)) < 1.5 and abs(cbs_res['MECI_V104_MM'][3] - (+559.96)) < 1.5
            assert abs(cbs_res['POCK_V104_FS'][3] - (+83.67)) < 1.5 and abs(cbs_res['POCK_V104_MM'][3] - (+10.25)) < 1.5
            assert abs(cbs_res['NA_V104_FS'][3] - (-1221.26)) < 1.5 and abs(cbs_res['K_V104_FS'][3] - (-895.78)) < 1.5
            cbs_table['MIN_S0_D2h_Kshort']   = {'v104_cp': cbs_res['MIN_V104_FS'][3],  'd_sp': cbs_res['MIN_V96_FS'][3] - e_min76_cp,
                                                'b104': cbs_res['MIN_V104_FS'][2],     'd_mm': cbs_res['MIN_V76_MM'][3] - e_min76_cp}
            cbs_table['MECI_C2v_trap_A1B2']  = {'v104_cp': cbs_res['MECI_V104_FS'][3], 'd_sp': cbs_res['MECI_V96_FS56'][3] - 671.70,
                                                'b104': cbs_res['MECI_V104_FS'][2],    'd_mm': cbs_res['MECI_V104_MM'][3] - cbs_res['MECI_V104_FS'][3]}
            cbs_table['TS_C2v_B2_pocket']    = {'v104_cp': cbs_res['POCK_V104_FS'][3], 'd_sp': cbs_res['POCK_V96_FS'][3] - e_p76_fs_cp,
                                                'b104': cbs_res['POCK_V104_FS'][2],    'd_mm': cbs_res['POCK_V104_MM'][3] - cbs_res['POCK_V104_FS'][3]}
            cbs_table['MECP_ST_D2h_Nashort'] = {'v104_cp': cbs_res['NA_V104_FS'][3],   'd_sp': cbs_res['NA_V96_FS56'][3] - (-1031.98),
                                                'b104': cbs_res['NA_V104_FS'][2],      'd_mm': cbs_res['NA_V76_MM'][3] - v76_mecp_out['MECP_ST_D2h_Nashort'][0]}
            cbs_table['MECP_ST_D2h_Kside']   = {'v104_cp': cbs_res['K_V104_FS'][3],    'd_sp': cbs_res['K_V96_FS56'][3] - (-809.61),
                                                'b104': cbs_res['K_V104_FS'][2],       'd_mm': cbs_res['K_V76_MM'][3] - v76_mecp_out['MECP_ST_D2h_Kside'][0]}
            print(f"    [--full-cbs] All 15 large-basis V76_MM/V96/V104 single points verified live in {time.time()-t_cbs:.1f}s!", flush=True)

        budget_rows = [
            ('MIN_S0_D2h_Kshort',   e_min76_cp,                               -70.0, 80.0, 223.01, -4589.5, -4483.6, 126.6),
            ('MECI_C2v_trap_A1B2',  e_m76_cp,                                 -70.0, 80.0, 127.24,  +481.5,  +491.6, 106.5),
            ('TS_C2v_B2_pocket',    e_p76_fs_cp,                              -70.0, 80.0, 199.87,   -51.7,   +31.0, 122.0),
            ('MECP_ST_D2h_Nashort', v76_mecp_out['MECP_ST_D2h_Nashort'][0],   -20.0, 60.0, 165.63, -1284.2, -1235.6, 101.2),
            ('MECP_ST_D2h_Kside',   v76_mecp_out['MECP_ST_D2h_Kside'][0],     -20.0, 60.0, 175.22,  -972.1,  -913.9, 103.5),
        ]
        for name, v76_cp, d_core, u_core, zpe_v36, exp_el, exp_e0, exp_u0 in budget_rows:
            ct = cbs_table[name]
            v104_cp, d_sp, b104, d_mm = ct['v104_cp'], ct['d_sp'], ct['b104'], ct['d_mm']
            d_f = v104_cp - v76_cp
            u_f = max(35.0, 0.40 * abs(d_f))
            u_sp = 30.0
            d_bsse, u_bsse = 0.5 * b104, 0.5 * abs(b104)
            d_cpp, u_cpp = 0.5 * d_mm, abs(d_mm)
            d_zpe, u_zpe = zpe_v36 - w_mon_v36, 20.0
            E_el = v76_cp + d_f + d_sp + d_bsse + d_cpp + d_core
            E_0 = E_el + d_zpe
            U_0 = float(np.sqrt(u_f**2 + u_sp**2 + u_bsse**2 + u_cpp**2 + u_core**2 + u_zpe**2))
            assert abs(E_el - exp_el) < 1.0 and abs(E_0 - exp_e0) < 1.0 and abs(U_0 - exp_u0) < 1.0
            if name == 'MECI_C2v_trap_A1B2':
                lin_lo = E_0 - (u_f + u_sp + u_bsse + u_cpp + u_core + u_zpe)
                assert lin_lo > 250.0, f"MECI linear worst-case bound unexpectedly low: {lin_lo}"
            print(f"    Budget {name:20s}: E_el={E_el:+7.1f}, dZPE={d_zpe:+5.1f} -> E_0={E_0:+7.1f} +/- {U_0:5.1f} cm^-1  95% CI=[{E_0-U_0:+7.1f}, {E_0+U_0:+7.1f}]", flush=True)
        assert (491.6 - 106.5) > 350.0 and (31.0 - 122.0) < 0.0 < (31.0 + 122.0)
        print(f"[PASS] Module 4 ({time.time()-t_par:.1f}s elapsed): All 5 V76_FS (+ V76_MM pocket) live checks + unified 6-term error budget verified", flush=True)

        # Wait and verify MODULE 5 (Berry phase & 6D pocket Hessian)
        berry_loops = {'enc': [None] * 8, 'ctl': [None] * 8}
        for fut in futs_berry:
            ltag, k_pt, cfci, cmo, sh_b = fut.result()
            berry_loops[ltag][k_pt] = (cfci, cmo, sh_b)
        def eval_loop_prod(states):
            prod, min_ov = 1.0, 1.0
            for k in range(len(states)):
                a, b = states[k], states[(k + 1) % len(states)]
                ov = compute_4e_wavefunction_overlap(a[0], a[1], a[2], b[0], b[1], b[2])
                prod *= ov
                min_ov = min(min_ov, abs(ov))
            return prod, min_ov
        prod_enc, min_enc = eval_loop_prod(berry_loops['enc'])
        prod_ctl, min_ctl = eval_loop_prod(berry_loops['ctl'])
        assert prod_enc < -0.4 and min_enc > 0.85 and prod_ctl > +0.9 and min_ctl > 0.98

        h_res = dict(f.result() for f in futs_hess)
        E0_h = h_res['E0']
        pock_freqs = []
        for ir_name, (nb, dq) in blk_meta.items():
            H_blk = np.zeros((nb, nb))
            for i in range(nb):
                H_blk[i, i] = (h_res[f"{ir_name}_p_{i}"] - 2.0 * E0_h + h_res[f"{ir_name}_m_{i}"]) / (dq * dq)
                for j in range(i + 1, nb):
                    H_blk[i, j] = H_blk[j, i] = (h_res[f"{ir_name}_pp_{i}_{j}"] - h_res[f"{ir_name}_pm_{i}_{j}"]
                                                 - h_res[f"{ir_name}_mp_{i}_{j}"] + h_res[f"{ir_name}_mm_{i}_{j}"]) / (4.0 * dq * dq)
            for ev in np.linalg.eigvalsh(H_blk):
                pock_freqs.append(float(np.sign(ev) * np.sqrt(abs(ev)) * HARTREE_TO_CM))
        pock_freqs.sort()
        n_imag = sum(1 for f in pock_freqs if f < 0.0)
        zpe_pock = 0.5 * sum(f for f in pock_freqs if f > 0.0)
        assert n_imag == 1 and abs(pock_freqs[0] - (-95.84)) < 2.0 and abs(zpe_pock - 199.87) < 2.0
        print(f"[PASS] Module 5 ({time.time()-t_par:.1f}s elapsed): Berry phase encircling={prod_enc:+.4f} (gamma_B=pi) vs control={prod_ctl:+.4f} (0); 6D pocket Hessian index-1 saddle w_B2={pock_freqs[0]:.1f} cm^-1, ZPE={zpe_pock:.2f} cm^-1", flush=True)

    # --- MODULE 6: 2D Polar Coupled-Surface CI & 1D Two-Channel Quantum Crossing ---
    t0 = time.time()
    g_mw, h_mw = 1.8893e-5, 2.7948e-5
    K_mw = (45.0 / HARTREE_TO_CM) ** 2
    rho_0 = h_mw / K_mw
    p_s1_m500, _, _ = solve_2d_ci_at_E0(-500.0, g_mw, h_mw, K_mw, mu_au=1.0, rho_max=2.3 * rho_0)
    p_s1_p492, _, _ = solve_2d_ci_at_E0(+492.0, g_mw, h_mw, K_mw, mu_au=1.0, rho_max=2.3 * rho_0)
    p_s1_p670, _, _ = solve_2d_ci_at_E0(+670.0, g_mw, h_mw, K_mw, mu_au=1.0, rho_max=2.3 * rho_0)
    assert p_s1_m500 > 0.15 and p_s1_p492 < 1.5e-3 and p_s1_p670 < 1.5e-3

    mu_dimer = 0.5 * (22.98976928 + 38.96370649) * AMU_TO_ME
    for E_test in (-30.0, 0.0, 100.0):
        p_ex, p_ai, u_err = solve_1d_two_channel_crossing(E_test, 0.015, 0.005, 3.0, mu_dimer)
        assert u_err < 1e-6 and abs(p_ex - p_ai) / p_ai < 0.01
    print(f"[PASS] Module 6 ({time.time()-t0:.1f}s): 2D CI <P_S1(E=0)>={p_s1_p492:.2e} at +492 ({p_s1_p670:.2e} at +670) vs {p_s1_m500:.2f} at -500 cm^-1; 1D RK4 matches Airy <1%", flush=True)

    # --- MODULE 7: Symmetry-Projected NA-TST ISC, Ab Initio T1 Spin Density, Man et al. Eq. (4) Omega, & Physical Doorway RMT ---
    t0 = time.time()
    rho_S0_per_cm = 0.124 * (1.0e6 / KB_CM_PER_K)
    tau_rrkm_s = rho_S0_per_cm / CM_TO_HZ
    freqs_na = [20.56, 51.59, 77.46, 81.99, 99.66]
    freqs_k  = [ 9.40, 76.00, 86.66, 87.71, 90.67]
    # Consistent symmetry-projected (g_{NJp}/prod(N_i!) = 1/8) double-pass NA-TST
    k1_na76, k2_na76, kai_na76 = compute_isc_rate_natst(-1055.6 - w_mon_v36, 6.192, +2.431e-5, -1.265e-5, freqs_na, rho_S0_per_cm, sym_factor=1.0 / 8.0)
    k1_k76,  k2_k76,  kai_k76  = compute_isc_rate_natst( -816.1 - w_mon_v36, 5.107, +2.612e-5, -4.384e-6, freqs_k,  rho_S0_per_cm, sym_factor=1.0 / 8.0)
    kappa_v76_1p = k1_na76 + k1_k76
    kappa_v76_2p = k2_na76 + k2_k76
    kappa_v76_ai = kai_na76 + kai_k76
    assert 24.0 < kappa_v76_1p < 28.0 and 48.0 < kappa_v76_2p < 54.0 and 47.0 < kappa_v76_ai < 54.0
    assert abs(kappa_v76_2p - kappa_v76_ai) / kappa_v76_ai < 0.02

    _, k2_na104, kai_na104 = compute_isc_rate_natst(-1221.3 - w_mon_v36, 6.192, +2.431e-5, -1.265e-5, freqs_na, rho_S0_per_cm, sym_factor=1.0 / 8.0)
    _, k2_k104,  kai_k104  = compute_isc_rate_natst( -895.8 - w_mon_v36, 5.107, +2.612e-5, -4.384e-6, freqs_k,  rho_S0_per_cm, sym_factor=1.0 / 8.0)
    kappa_v104_2p = k2_na104 + k2_k104
    kappa_v104_ai = kai_na104 + kai_k104
    assert 78.0 < kappa_v104_2p < 85.0 and 82.0 < kappa_v104_ai < 90.0

    tr_spin, atom_s_spin, rho_nuc = t1_spin_res
    assert abs(tr_spin - 2.0) < 0.01
    atom_ref_rho = {}
    for sym in ('Na', 'K'):
        at_a = [(sym, [0., 0., 0.])]
        sh_a = build_basis(at_a, custom_shells=spec56_fs)
        ma = compute_1e_and_cpp_matrices(sh_a, at_a, cpp_mode='FS')
        _, Ca = eigh(ma['T'] + ma['V_nuc'] + ma['V_ecp'] + ma['V_cpp_1e'], ma['S'])
        phi0 = np.array([sum(c * cart_norm(a, 0, 0, 0) for a, c in zip(sh['exps'], sh['coeffs'])) if sh['l'] == 0 else 0.0
                         for sh in sh_a for _ in range(2 * sh['l'] + 1)])
        atom_ref_rho[sym] = float((phi0 @ Ca[:, 0]) ** 2)
    a_eff_Na_mull = 0.5 * 885.813 * atom_s_spin[0]
    a_eff_Na_nuc  = 0.5 * 885.813 * (rho_nuc[0] / atom_ref_rho['Na'])
    a_eff_K_mull  = 0.5 * 230.860 * atom_s_spin[2]
    assert 135.0 < a_eff_Na_mull < 150.0 and 145.0 < a_eff_Na_nuc < 165.0 and 45.0 < a_eff_K_mull < 55.0

    # Man et al. (2022) Eq. (4) & Supplement Eq. (28) + Aldegunde & Hutson (2017, arXiv:1708.05734) Tables I & II
    EH_TO_HZ = HARTREE_TO_CM * CM_TO_HZ
    HBAR_AU_S = 1.0 / (2.0 * np.pi * EH_TO_HZ)
    rho0_man_dim = 18.5e-6 / (2.0 * np.pi * HBAR_AU_S)
    rho0_chr     = tau_rrkm_s / (2.0 * np.pi * HBAR_AU_S)
    S_Y21 = 1153.0
    # 23Na40K: 40K i=4, exp eQq = +899 kHz (Will et al. 2016 / Aldegunde & Hutson Table II)
    om_man_dim_40K = (899e3 * np.sqrt(3.0 * np.pi / 80.0) / EH_TO_HZ) * np.sqrt(216.0 / 10.0) * np.sqrt(rho0_man_dim * S_Y21)
    om_chr_40K     = (899e3 * np.sqrt(3.0 * np.pi / 80.0) / EH_TO_HZ) * np.sqrt(216.0 / 10.0) * np.sqrt(rho0_chr * S_Y21)
    # 23Na39K: dominant 39K i=3/2, DFT eQq = -613 kHz (Table I) -> exp-scaled -613/765 * 899 = -720.4 kHz; 23Na i=3/2 exp eQq = -187 kHz
    eQq_39K_exp_hz = (613.0 / 765.0) * 899e3
    om_chr_39K_K   = (eQq_39K_exp_hz * np.sqrt(np.pi / 10.0) / EH_TO_HZ) * np.sqrt(216.0 / 10.0) * np.sqrt(rho0_chr * S_Y21)
    om_chr_39K_Kdft= (613e3          * np.sqrt(np.pi / 10.0) / EH_TO_HZ) * np.sqrt(216.0 / 10.0) * np.sqrt(rho0_chr * S_Y21)
    om_chr_39K_Na  = (187e3          * np.sqrt(np.pi / 10.0) / EH_TO_HZ) * np.sqrt(216.0 / 10.0) * np.sqrt(rho0_chr * S_Y21)
    assert abs(om_man_dim_40K - 0.00258) < 1e-4 and abs(om_chr_39K_K - 0.00191) < 3e-5 and abs(om_chr_39K_Na - 0.00050) < 2e-5

    f_t1_freqs = [14.60, 46.76, 56.43, 90.52, 95.50, 99.25]
    def calc_f_t1(E_t1_cp, mult_2w=1.5):
        e_av = -E_t1_cp + w_mon_v36 - 0.5 * sum(f_t1_freqs)
        n_t = int(round(e_av))
        rv = np.zeros(n_t + 1); rv[0] = 1.0
        for w in f_t1_freqs:
            iw = max(1, int(round(w)))
            for k in range(iw, n_t + 1):
                rv[k] += rv[k - iw]
        rt = mult_2w * (3.0 / 8.0) * float(np.mean(rv[max(0, n_t - 10):n_t + 1]))
        return rt / (rho_S0_per_cm + rt)

    f_t1_76_1w = calc_f_t1(-1169.1, 1.0)
    f_t1_76_2w = calc_f_t1(-1169.1, 1.5)
    f_t1_104_2w = calc_f_t1(-1287.7, 1.5)
    # Consistent double-pass Airy kappa_ST, linear Man Eq. (4) Omega_Man^(T1), and exact Rabi-dwell N_flip^(T1)
    tau_dw_76_2w = f_t1_76_2w * tau_rrkm_s / kappa_v76_ai
    x_hf_76_2w = (2.0 * np.pi * a_eff_Na_mull * 1e6) * tau_dw_76_2w
    om_man_t1_76_2w = (4.0 / (np.sqrt(6.0) * np.pi)) * np.sqrt(kappa_v76_ai) * x_hf_76_2w
    n_flip_0_76_2w = 2.0 * kappa_v76_ai * (x_hf_76_2w ** 2)
    n_flip_sat_76_2w = kappa_v76_ai * (2.0 * (x_hf_76_2w ** 2) / (1.0 + 4.0 * (x_hf_76_2w ** 2)))
    assert abs(om_man_t1_76_2w - (2.0 / (np.pi * np.sqrt(3.0))) * np.sqrt(n_flip_0_76_2w)) < 1e-12
    assert 0.95 < om_man_t1_76_2w < 1.10 and 5.5 < n_flip_sat_76_2w < 6.5

    tau_dw_104_2w = f_t1_104_2w * tau_rrkm_s / kappa_v104_ai
    x_hf_104_2w = (2.0 * np.pi * a_eff_Na_nuc * 1e6) * tau_dw_104_2w
    om_man_t1_104_max = (4.0 / (np.sqrt(6.0) * np.pi)) * np.sqrt(kappa_v104_ai) * x_hf_104_2w
    assert 1.25 < om_man_t1_104_max < 1.40

    om_goe_num, om_goe_anal = verify_man_doorway_goe()
    assert abs(om_goe_num / om_goe_anal - 1.0) < 0.03, f"Doorway GOE mismatch: {om_goe_num} vs {om_goe_anal}"

    gamma_Na, gamma_K = 1.1262, 0.1987
    m_vals = [-1.5, -0.5, 0.5, 1.5]
    mol_st = [(mn, mk) for mn in m_vals for mk in m_vals]
    pairs = [(mol_st[i], mol_st[j]) for i in range(len(mol_st)) for j in range(i, len(mol_st))]
    assert len(pairs) == 136
    ez_in = -(gamma_Na * (-3.0) + gamma_K * (-1.0))
    exo_same_mi = [p for p in pairs if abs(sum(p[0]) + sum(p[1]) - (-4.0)) < 1e-9
                   and -(gamma_Na * (p[0][0] + p[1][0]) + gamma_K * (p[0][1] + p[1][1])) < ez_in - 1e-6]
    exo_all_mi = [p for p in pairs if -(gamma_Na * (p[0][0] + p[1][0]) + gamma_K * (p[0][1] + p[1][1])) < ez_in - 1e-6]
    assert len(exo_same_mi) == 4 and len(exo_all_mi) == 132

    p_ret_0, _    = sim_doorway_rmt_physical(kappa_st=50.3, omega_man_1ch=0.00, n_ens=25)
    p_ret_1, se_1 = sim_doorway_rmt_physical(kappa_st=50.3, omega_man_1ch=0.56, n_ens=80)
    p_ret_2, se_2 = sim_doorway_rmt_physical(kappa_st=50.3, omega_man_1ch=0.68, n_ens=80)
    p_ret_3, se_3 = sim_doorway_rmt_physical(kappa_st=50.3, omega_man_1ch=1.02, n_ens=80)
    p_ret_4, se_4 = sim_doorway_rmt_physical(kappa_st=50.3, omega_man_1ch=1.32, n_ens=80)
    assert abs(p_ret_0 - 1.0) < 1e-10 and 0.45 < p_ret_1 < 0.60 and 0.43 < p_ret_2 < 0.58 and 0.43 < p_ret_3 < 0.58 and 0.43 < p_ret_4 < 0.58
    print(f"[PASS] Module 7 ({time.time()-t0:.1f}s): Sym-proj(1/8) V76 kappa_ST={kappa_v76_2p:.1f} (2p-LZ) / {kappa_v76_ai:.1f} (Airy; V104 {kappa_v104_ai:.1f}), a_eff(23Na)={a_eff_Na_mull:.1f}/{a_eff_Na_nuc:.1f} MHz, Man Eq.4 Omega_eQq={om_man_dim_40K:.5f} (39K dom {om_chr_39K_K:.5f}, Na {om_chr_39K_Na:.5f}) vs Omega_Man^(T1)={om_man_t1_76_2w:.3f}..{om_man_t1_104_max:.3f} ({om_man_t1_76_2w/0.003:.0f}-{om_man_t1_104_max/0.003:.0f}x pub, {om_man_t1_76_2w/om_chr_39K_K:.0f}-{om_man_t1_104_max/om_chr_39K_K:.0f}x 39K; GOE check {om_goe_num:.4f} vs {om_goe_anal:.4f}), RMT P_ret={p_ret_0:.3f}->{p_ret_1:.3f}({se_1:.3f})->{p_ret_2:.3f}({se_2:.3f})->{p_ret_3:.3f}({se_3:.3f})->{p_ret_4:.3f}({se_4:.3f})", flush=True)

    print(f"\nALL 7 VERIFICATION MODULES PASSED in {time.time()-t_start:.1f}s!", flush=True)


if __name__ == '__main__':
    run_verification(full_cbs='--full-cbs' in sys.argv)
