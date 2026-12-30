#!/usr/bin/env python3
"""
Standalone verification script for PC-003724:
Microscopic shear failure of crystalline color-superconducting (CCSC) quark matter (CubeX).

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external files).
Reproduces from scratch:
  1. Exact O(Delta^2) Voigt elastic tensor of CubeX, phonon speeds, two exact O(Delta^2)
     zero shear modes, and the factor-of-2 audit of Mannarelli-Rajagopal-Sharma (hep-ph/0702021).
  2. Exact Rajagopal-Sharma (hep-ph/0605316) Table II CubeX quartic GL coefficients,
     exact nonzero commensurate z-locking quartic integral J_32^comm, and exact analytical
     pairing-ring collision shear strains gamma_ring across all 6 crystallographic orientations.
  3. Generalized sextic GL finite-strain mechanics (neutrality-constrained ||Delta_2||=||Delta_3||):
     full 5x5 deviatoric Born matrix, residual tetragonal stress, tetragonal c/a instability,
     and finite-shear breaking strains across 5 orientations at alpha_0 = -0.419 and +0.050.
  4. Exact beyond-GL 3-flavor Matsubara-residue Bloch HDET (exact analytical Cauchy residue
     in quasiparticle momentum s, smooth UV counterterm, zero cutoff):
     1PW benchmark, rotational invariance, exact fixed-chemical-potential amplitude-stability
     window 0.27 < D_0 < 0.39, Born stiffness curvatures at D_0 = 0.30, and unconstrained
     finite-shear failure curves (spinodal, amplitude softening, sublattice collapse).
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
import warnings
import multiprocessing as mp
import numpy as np
from scipy.optimize import brentq, minimize, root
from scipy.integrate import quad, IntegrationWarning
from scipy.linalg import expm

warnings.filterwarnings("ignore", category=IntegrationWarning)

# =============================================================================
# Fundamental constants and CubeX wavevectors
# =============================================================================
ETA = brentq(lambda x: 1.0 + np.log((x - 1.0) / (x + 1.0)) / (2.0 * x), 1.01, 2.0)
C_UV_CONST = -np.log(2.0) - 0.5 * np.log(ETA**2 - 1.0)

# Orientation A (Mannarelli-Rajagopal-Sharma hep-ph/0702021 axes):
# Set 2 in x-z plane, Set 3 in y-z plane
Q2_A = ETA * np.array([[ np.sqrt(2), 0.0,  1.0],
                       [-np.sqrt(2), 0.0, -1.0],
                       [ np.sqrt(2), 0.0, -1.0],
                       [-np.sqrt(2), 0.0,  1.0]]) / np.sqrt(3.0)
Q3_A = ETA * np.array([[0.0,  np.sqrt(2),  1.0],
                       [0.0, -np.sqrt(2), -1.0],
                       [0.0,  np.sqrt(2), -1.0],
                       [0.0, -np.sqrt(2),  1.0]]) / np.sqrt(3.0)

# Orientation B (Cube-edge axes, 45 deg rotated around z from Orientation A)
Q2_B = ETA * np.array([[ 1.0,  1.0,  1.0],
                       [-1.0, -1.0, -1.0],
                       [-1.0, -1.0,  1.0],
                       [ 1.0,  1.0, -1.0]]) / np.sqrt(3.0)
Q3_B = ETA * np.array([[-1.0,  1.0,  1.0],
                       [ 1.0, -1.0, -1.0],
                       [ 1.0, -1.0,  1.0],
                       [-1.0,  1.0, -1.0]]) / np.sqrt(3.0)

# Orthonormal basis of 5 traceless symmetric 3x3 deviatoric strain generators
DEV_BASIS = [
    ("E1=(xx-yy)/sq2", np.diag([1.0, -1.0, 0.0]) / np.sqrt(2.0)),
    ("E2=(xx+yy-2zz)/sq6", np.diag([1.0, 1.0, -2.0]) / np.sqrt(6.0)),
    ("E3=(yz+zy)/sq2", np.array([[0, 0, 0], [0, 0, 1], [0, 1, 0]], dtype=float) / np.sqrt(2.0)),
    ("E4=(xz+zx)/sq2", np.array([[0, 0, 1], [0, 0, 0], [1, 0, 0]], dtype=float) / np.sqrt(2.0)),
    ("E5=(xy+yx)/sq2", np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], dtype=float) / np.sqrt(2.0)),
]


# =============================================================================
# PART 1: Exact O(Delta^2) Elasticity & MRS (hep-ph/0702021) Audit
# =============================================================================
def run_part1_O2_audit():
    print("=" * 78)
    print("PART 1: Exact O(Delta^2) CubeX Elasticity & MRS (hep-ph/0702021) Audit")
    print("=" * 78)
    assert abs(ETA - 1.1996786403) < 1e-9

    # Dimensionless kappa / [(2 mu^2 / pi^2) Delta^2] = eta^2 / (eta^2 - 1)
    kappa_dimless = ETA**2 / (ETA**2 - 1.0)
    kappa_coeff = (2.0 / np.pi**2) * kappa_dimless  # coefficient of mu^2 * Delta^2
    # Convert MeV^4 to MeV/fm^3 using hbar*c = 197.3269804 MeV*fm
    hbar_c = 197.3269804
    mu_ref = 400.0   # MeV
    D_ref = 10.0     # MeV
    kappa_phys = kappa_coeff * (mu_ref**2) * (D_ref**2) / (hbar_c**3)  # MeV/fm^3
    nu_exact = (8.0 / 9.0) * kappa_phys
    nu_mrs_pub = (16.0 / 9.0) * kappa_phys

    print(f"  eta = {ETA:.10f},  psi_ring = arccos(1/eta) = {np.degrees(np.arccos(1.0/ETA)):.4f} deg")
    print(f"  kappa / (mu^2 Delta^2) = 2*eta^2 / [pi^2 (eta^2-1)] = {kappa_coeff:.6f}")
    print(f"  At mu=400 MeV, Delta=10 MeV:")
    print(f"    Exact O(D^2) shear modulus (8/9)*kappa  = {nu_exact:.4f} MeV/fm^3")
    print(f"    MRS Eq.(41)/(53) published (16/9)*kappa = {nu_mrs_pub:.4f} MeV/fm^3 (MRS quotes 2.47)")

    # Build exact O(Delta^2) Voigt 6x6 stiffness matrix in MRS axes:
    # U^(2) = (1/2) * kappa * sum_{I=2,3} sum_{a=1}^4 (qhat_a^m qhat_a^n e_{mn})^2
    voigt_pairs = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]
    voigt_mult = [1.0, 1.0, 1.0, 2.0, 2.0, 2.0]  # strain vector (e_xx, e_yy, e_zz, 2e_yz, 2e_xz, 2e_xy)
    C_voigt = np.zeros((6, 6))
    for qhat in np.vstack([Q2_A, Q3_A]) / ETA:
        vec = np.array([qhat[i] * qhat[j] for (i, j) in voigt_pairs])
        C_voigt += np.outer(vec, vec)  # in units of kappa!
    # Check Voigt components (in units of kappa)
    # Note: U = (1/2) e_V^T C_V e_V where e_V = (e_xx, e_yy, e_zz, gamma_yz, gamma_xz, gamma_xy)
    # Since qhat.e.qhat = qx^2 exx + qy^2 eyy + qz^2 ezz + qy qz gamma_yz + qx qz gamma_xz + qx qy gamma_xy,
    # C_voigt IS the exact engineering-strain Voigt stiffness matrix in units of kappa!
    print("  Exact O(D^2) Voigt stiffness C_IJ / kappa (MRS axes):")
    print(f"    C_11=C_22={C_voigt[0,0]:.6f} (16/9), C_33={C_voigt[2,2]:.6f} (8/9), C_12={C_voigt[0,1]:.6f} (0)")
    print(f"    C_13=C_23={C_voigt[0,2]:.6f} (8/9), C_44=C_55={C_voigt[3,3]:.6f} (8/9), C_66={C_voigt[5,5]:.6f} (0)")

    # Project onto the 5 orthonormal deviatoric strain generators E_1..E_5:
    B_O2 = np.zeros((5, 5))
    for A, (_, EA) in enumerate(DEV_BASIS):
        for B, (_, EB) in enumerate(DEV_BASIS):
            val = 0.0
            for qhat in np.vstack([Q2_A, Q3_A]) / ETA:
                val += (qhat @ EA @ qhat) * (qhat @ EB @ qhat)
            B_O2[A, B] = val  # in units of kappa (note B_44 = 2 * C_55 = 16/9 kappa)
    ev_O2 = np.linalg.eigvalsh(B_O2)
    print(f"  5x5 Deviatoric Born eigenvalues at O(D^2) (in units of kappa): {np.round(ev_O2, 6)}")
    print("    -> TWO identically zero deviatoric shear modes at O(D^2):")
    print("       (i) basal shear E5 = MRS (010)[100] xy [C_66^(2) = 0, equiv. C'^(2) = 0 in Cube axes]")
    print("       (ii) tetragonal c/a volume-preserving stretch E2 = diag(1,1,-2)/sqrt(6)")

    # Phonon velocity consistency check (MRS Section IV):
    # Kinetic densities per sublattice: rho_2^x = 8/3 kappa, rho_2^z = 4/3 kappa (single-sublattice sum:
    # sum_{a in Set 2} qhat_x^2 = 8/3, sum qhat_z^2 = 4/3).
    # Single-sublattice stiffness for u_2^z(x): C_{xzxz}^{(Set 2)} = (8/9)*kappa -> v_T^2(x) = (8/9)/(4/3) = 2/3 < 1!
    # If one used MRS Eq.(41)'s doubled (16/9)*kappa with rho_2^z = (4/3)*kappa, v_T^2 = 4/3 > 1 (superluminal!).
    vT_x_exact = np.sqrt((8.0 / 9.0) / (4.0 / 3.0))
    vT_x_doubled = np.sqrt((16.0 / 9.0) / (4.0 / 3.0))
    print(f"  Phonon speed check: exact v_T(x)=sqrt(2/3)={vT_x_exact:.5f} < 1; doubled Eq.(41) gives sqrt(4/3)={vT_x_doubled:.5f} > 1!")

    assert abs(C_voigt[3, 3] - 8.0 / 9.0) < 1e-12
    assert abs(C_voigt[5, 5]) < 1e-12
    assert np.sum(np.abs(ev_O2) < 1e-12) == 2
    assert abs(nu_exact - 1.2294) < 0.001
    assert abs(nu_mrs_pub - 2.4588) < 0.001
    assert vT_x_exact < 1.0 < vT_x_doubled
    print("  [PASS] Part 1 assertions passed.\n")


# =============================================================================
# PART 2: Exact RS Table II Quartic GL, Commensurate z-Locking, Ring Collisions
# =============================================================================
def delta_alpha(q):
    q = np.asarray(q, dtype=float)
    out = np.empty_like(q)
    for idx, qi in np.ndenumerate(q):
        if abs(qi - 1.0) < 1e-12:
            out[idx] = -1.0 + np.log(2.0) - 0.5 * np.log(ETA**2 - 1.0)
        elif qi < 1e-12:
            out[idx] = -0.5 * np.log(ETA**2 - 1.0)
        else:
            out[idx] = (-1.0 + (0.5 / qi) * np.log(abs((qi + 1.0) / (qi - 1.0)))
                        + 0.5 * np.log(abs(qi * qi - 1.0)) - 0.5 * np.log(ETA**2 - 1.0))
    return out


def int_quad_01(A, B, C):
    if abs(A) < 1e-14:
        if abs(B) < 1e-14:
            return 1.0 / C
        r = -C / B
        return (np.log(1.0 - r) - np.log(-r)) / B
    disc = np.sqrt(B * B - 4.0 * A * C)
    r1 = (-B + disc) / (2.0 * A)
    r2 = (-B - disc) / (2.0 * A)
    return (np.log(1.0 - r1) - np.log(-r1) - (np.log(1.0 - r2) - np.log(-r2))) / disc


def J32_exact(q3, q2, eps=1e-11):
    dq = q3 - q2
    A = 4.0 - np.dot(dq, dq) + 0j
    B = 4.0 * (-1.0 + 1j * eps) - 2.0 * np.dot(q2, dq)
    C = (-1.0 + 1j * eps)**2 - np.dot(q2, q2)
    return -0.25 * np.real(int_quad_01(A, B, C))


def J_poly_fast(q1, q2, q3, q4, eps=1e-8):
    v1 = q1 - q2
    v2 = -(q3 - q2)
    z2 = (1.0 + 1j * eps)**2
    A2 = np.dot(v2, v2)
    A1 = np.dot(v1, v1)
    if A2 < 1e-14 and A1 < 1e-14:
        return 0.25 * np.real(1.0 / (np.dot(q1, q1) - z2))
    if A2 < 1e-14:
        return 0.25 * np.real(int_quad_01(A1, -2.0 * np.dot(q1, v1), np.dot(q1, q1) - z2))
    if A1 < 1e-14:
        return 0.25 * np.real(int_quad_01(A2, -2.0 * np.dot(q1, v2), np.dot(q1, q1) - z2))

    def f(x):
        P = -q1 + x * v1
        return np.real(int_quad_01(A2, 2.0 * np.dot(P, v2), np.dot(P, P) - z2))

    v2hat = v2 / np.sqrt(A2)
    v1p = v1 - np.dot(v1, v2hat) * v2hat
    q1p = -q1 - np.dot(-q1, v2hat) * v2hat
    pts = []
    for aa, bb, cc in [
        (np.dot(v1p, v1p), 2 * np.dot(q1p, v1p), np.dot(q1p, q1p) - 1.0),
        (np.dot(v1, v1), 2 * np.dot(-q1, v1), np.dot(q1, q1) - 1.0),
        (np.dot(v1, v1), 2 * np.dot(-q1 + v2, v1), np.dot(-q1 + v2, -q1 + v2) - 1.0),
    ]:
        if aa > 1e-14 and bb * bb - 4 * aa * cc >= 0:
            sd = np.sqrt(bb * bb - 4 * aa * cc)
            for xr in [(-bb - sd) / (2 * aa), (-bb + sd) / (2 * aa)]:
                if 0.0 < xr < 1.0:
                    pts.append(xr)
    val, _ = quad(f, 0.0, 1.0, points=sorted(pts), epsabs=1e-7, epsrel=1e-7, limit=120)
    return 0.25 * val


POLY4 = [(b, c, d, a) for b in range(4) for c in range(4) for d in range(4) for a in range(4)
         if np.linalg.norm(np.array([[1, 0], [-1, 0], [0, 1], [0, -1]])[b]
                           - np.array([[1, 0], [-1, 0], [0, 1], [0, -1]])[c]
                           + np.array([[1, 0], [-1, 0], [0, 1], [0, -1]])[d]
                           - np.array([[1, 0], [-1, 0], [0, 1], [0, -1]])[a]) < 1e-10]


def build_J_tensor_fast(q):
    qa, qb = q[0], q[2]
    j_sa = J_poly_fast(qa, qa, qa, qa)
    j_sb = J_poly_fast(qb, qb, qb, qb)
    j_aa = J_poly_fast(qa, qa, -qa, -qa)
    j_bb = J_poly_fast(qb, qb, -qb, -qb)
    j_ab = J_poly_fast(qa, qa, qb, qb)
    j_amb = J_poly_fast(qa, qa, -qb, -qb)
    j_rh1 = J_poly_fast(qa, qb, -qa, -qb)
    j_rh2 = J_poly_fast(qa, -qb, -qa, qb)
    T = np.zeros((4, 4, 4, 4))
    for (b, c, d, a) in POLY4:
        s = len({b, c, d, a})
        if s == 1:
            T[b, c, d, a] = j_sa if b in (0, 1) else j_sb
        elif s == 2:
            if {b, c, d, a} == {0, 1}:
                T[b, c, d, a] = j_aa
            elif {b, c, d, a} == {2, 3}:
                T[b, c, d, a] = j_bb
            else:
                i0 = b if b in (0, 1) else (c if c in (0, 1) else d)
                i2 = b if b in (2, 3) else (c if c in (2, 3) else d)
                same = ((i0 == 0 and i2 == 2) or (i0 == 1 and i2 == 3))
                T[b, c, d, a] = j_ab if same else j_amb
        else:
            same = ((b in (0, 2) and c in (0, 2)) or (b in (1, 3) and c in (1, 3)))
            T[b, c, d, a] = j_rh1 if same else j_rh2
    return T


def min_ring_clearance(q2, q3):
    min_gap = 1e9
    for q in (q2, q3):
        for (i, j) in [(0, 2), (0, 3)]:
            ni, nj = np.linalg.norm(q[i]), np.linalg.norm(q[j])
            if ni <= 1.0 or nj <= 1.0:
                return -999.0
            cos_th = np.clip(np.dot(q[i], q[j]) / (ni * nj), -1.0, 1.0)
            gap = np.degrees(np.arccos(cos_th) - (np.arccos(1.0 / ni) + np.arccos(1.0 / nj)))
            if gap < min_gap:
                min_gap = gap
    return min_gap


def run_part2_RS_and_rings():
    print("=" * 78)
    print("PART 2: RS Table II Benchmarks, Commensurate z-Locking & Ring Collisions")
    print("=" * 78)
    bar_beta_1pw = J_poly_fast(Q2_A[0], Q2_A[0], Q2_A[0], Q2_A[0])
    J2_0 = build_J_tensor_fast(Q2_A)
    bar_beta_2 = float(np.sum(J2_0))
    J32_0 = np.array([[J32_exact(Q3_A[b], Q2_A[a]) for a in range(4)] for b in range(4)])
    bar_beta_32 = float(np.sum(J32_0))
    bar_beta_eff = 2.0 * bar_beta_2 + bar_beta_32

    print(f"  1PW   bar_beta      = {bar_beta_1pw:+.6f}  (RS: +0.569)")
    print(f"  CubeX bar_beta_2    = {bar_beta_2:+.6f}  (RS Table II: -10.981)")
    print(f"  CubeX bar_beta_32   = {bar_beta_32:+.6f}  (RS Table II: +6.961)")
    print(f"  CubeX bar_beta_eff  = {bar_beta_eff:+.6f}  (RS Table II: -15.001)")
    print(f"  Fixed-mu D2-D3 curvature bar_beta_32 - 2*bar_beta_2 = {bar_beta_32 - 2*bar_beta_2:+.4f} > 0 (saddle in GL!)")

    # Commensurate z-locking quartic integral: q3[0] - q3[2] + q2[2] - q2[0] = 0!
    mom_err = np.linalg.norm(Q3_A[0] - Q3_A[2] + Q2_A[2] - Q2_A[0])
    ug, wug = np.polynomial.legendre.leggauss(48)
    st = np.sqrt(1.0 - ug**2)
    ph = (np.arange(96) + 0.5) * (2.0 * np.pi / 96)
    V = np.stack([(st[:, None] * np.cos(ph[None, :])).ravel(),
                  (st[:, None] * np.sin(ph[None, :])).ravel(),
                  np.broadcast_to(ug[:, None], (48, 96)).ravel()], axis=1)
    wv = (0.5 * wug[:, None] * np.ones((1, 96)) / 96).ravel()
    p3b = 2.0 * (V @ Q3_A[0]) - 2.0
    p3c = 2.0 * (V @ Q3_A[2]) - 2.0
    p2a = 2.0 * (V @ Q2_A[0]) + 2.0
    p2d = 2.0 * (V @ Q2_A[2]) + 2.0
    eps = 1e-3
    dqz = p3c - p3b
    denom = p2a - p3b
    I_comm = float(np.sum(wv * (np.real(-np.log((p3c + 1j * eps) / (p3b + 1j * eps)) / (dqz + 1j * 1e-12))
                                + np.real(+np.log((p2d + 1j * eps) / (p2a + 1j * eps)) / (dqz + 1j * 1e-12))) / denom))
    print(f"  Commensurate z-locking polygon |q3[0]-q3[2]+q2[2]-q2[0]| = {mom_err:.1e}, J_32^comm = {I_comm:+.4f} != 0")

    # Exact pairing-ring angular clearance and collision strains
    clearance0 = min_ring_clearance(Q2_A, Q3_A)
    print(f"  Undistorted CubeX pairing-ring clearance: {clearance0:.4f} deg (70.5288 - 67.0684)")
    ring_cases = [
        ("Cube (010)[100] xy", Q2_B, Q3_B, 0, 1, 0.041369),
        ("MRS  (010)[100] xy", Q2_A, Q3_A, 0, 1, 0.205487),
        ("MRS  (100)[001] zx", Q2_A, Q3_A, 2, 0, 0.372844),
        ("MRS  (001)[100] xz", Q2_A, Q3_A, 0, 2, 0.501620),
        ("Cube (001)[100] xz", Q2_B, Q3_B, 0, 2, 0.709398),
        ("Cube (100)[001] zx", Q2_B, Q3_B, 2, 0, 0.709398),
    ]
    for name, q20, q30, idir, jpl, ref_g in ring_cases:
        def gap_fn(g):
            Fti = np.eye(3)
            Fti[jpl, idir] = -g
            return min_ring_clearance(q20 @ Fti.T, q30 @ Fti.T)
        gs = np.linspace(0.0, 0.9, 181)
        g_ring = None
        for k in range(len(gs) - 1):
            if gap_fn(gs[k]) > 0 and gap_fn(gs[k + 1]) <= 0:
                g_ring = brentq(gap_fn, gs[k], gs[k + 1])
                break
        print(f"    {name:20s}: gamma_ring = {g_ring:.6f}")
        assert abs(g_ring - ref_g) < 2e-4

    assert abs(bar_beta_1pw - 0.569179) < 1e-4
    assert abs(bar_beta_2 - (-10.980672)) < 5e-4
    assert abs(bar_beta_32 - 6.960507) < 5e-4
    assert abs(bar_beta_eff - (-15.000838)) < 1e-3
    assert mom_err < 1e-14 and abs(I_comm) > 0.5
    print("  [PASS] Part 2 assertions passed.\n")


# =============================================================================
# PART 3: Generalized Sextic GL Finite-Strain Mechanics & 5x5 Born Matrix
# =============================================================================
RS_GAMMA = -1.018
RS_GAMMA322 = 19.90
K0_ETA = (ETA**2 + 3.0) / (32.0 * (ETA**2 - 1.0)**3)
C_INTRA_MULTI = (RS_GAMMA - 4.0 * K0_ETA) / 60.0
C_322_SELF = 10.12431 / 16.0
C_322_MULTI = (RS_GAMMA322 - 10.12431) / 48.0


class CleanCubeXGL:
    def __init__(self, q2, q3, alpha0):
        self.a2 = alpha0 + delta_alpha(np.linalg.norm(q2, axis=1))
        self.a3 = alpha0 + delta_alpha(np.linalg.norm(q3, axis=1))
        self.J2 = build_J_tensor_fast(q2)
        self.J3 = build_J_tensor_fast(q3)
        self.J32 = np.array([[J32_exact(q3[b], q2[a]) for a in range(4)] for b in range(4)])

    def omega(self, D8):
        d2, d3 = D8[:4], D8[4:]
        x2, x3 = d2 * d2, d3 * d3
        w2 = np.dot(self.a2, x2) + np.dot(self.a3, x3)
        w4 = (0.5 * np.einsum("bcda,b,c,d,a->", self.J2, d2, d2, d2, d2)
              + 0.5 * np.einsum("bcda,b,c,d,a->", self.J3, d3, d3, d3, d3)
              + 0.5 * (x3 @ self.J32 @ x2))
        s2, s3 = np.sum(x2), np.sum(x3)
        s2_2, s3_2 = np.sum(x2 * x2), np.sum(x3 * x3)
        s2_3, s3_3 = np.sum(x2**3), np.sum(x3**3)
        w6 = (1.0 / 3.0) * (
            K0_ETA * (s2_3 + s3_3)
            + C_INTRA_MULTI * ((s2**3 - s2_3) + (s3**3 - s3_3))
            + C_322_SELF * (s3 * s2_2 + s2 * s3_2)
            + C_322_MULTI * (s3 * (s2 * s2 - s2_2) + s2 * (s3 * s3 - s3_2))
        )
        return w2 + w4 + w6

    def grad_hess(self, D8, h=1e-5):
        f0 = self.omega(D8)
        g = np.zeros(8)
        H = np.zeros((8, 8))
        for i in range(8):
            e = np.zeros(8); e[i] = h
            fp, fm = self.omega(D8 + e), self.omega(D8 - e)
            g[i] = (fp - fm) / (2 * h)
            H[i, i] = (fp - 2 * f0 + fm) / (h * h)
        for i in range(8):
            for j in range(i + 1, 8):
                ei = np.zeros(8); ei[i] = h; ej = np.zeros(8); ej[j] = h
                H[i, j] = H[j, i] = (
                    self.omega(D8 + ei + ej) - self.omega(D8 + ei - ej)
                    - self.omega(D8 - ei + ej) + self.omega(D8 - ei - ej)
                ) / (4 * h * h)
        return g, H


def solve_gl_neutral(mod, D_init):
    def unpack(p):
        r, th2, th3 = p
        d2a = r * np.sqrt(2.0) * np.cos(th2)
        d2b = r * np.sqrt(2.0) * np.sin(th2)
        d3a = r * np.sqrt(2.0) * np.cos(th3)
        d3b = r * np.sqrt(2.0) * np.sin(th3)
        return np.array([d2a, d2a, d2b, d2b, d3a, d3a, d3b, d3b])
    r0 = 0.5 * np.sqrt(np.sum(D_init[:4]**2))
    res = minimize(lambda p: mod.omega(unpack(p)),
                   [max(r0, 0.1), np.arctan2(D_init[2], D_init[0]), np.arctan2(D_init[6], D_init[4])],
                   method="L-BFGS-B", bounds=[(1e-6, 3.0), (0.0, 0.5 * np.pi), (0.0, 0.5 * np.pi)],
                   options={"ftol": 1e-15, "gtol": 1e-12})
    D_opt = unpack(res.x)
    g8, H8 = mod.grad_hess(D_opt)
    n_vec = np.concatenate([D_opt[:4], -D_opt[4:]])
    n_norm = np.linalg.norm(n_vec)
    lam = np.dot(g8, n_vec) / (2.0 * n_norm**2)
    H_L = H8 - lam * np.diag([2, 2, 2, 2, -2, -2, -2, -2])
    U, _, _ = np.linalg.svd((n_vec / n_norm)[:, None], full_matrices=True)
    ev7 = np.linalg.eigvalsh(U[:, 1:].T @ H_L @ U[:, 1:])
    return D_opt, float(res.fun), ev7


def run_part3_gl():
    print("=" * 78)
    print("PART 3: Generalized Sextic GL Finite-Strain Mechanics & Born Matrix")
    print("=" * 78)
    alpha0 = -0.419
    m0 = CleanCubeXGL(Q2_A, Q3_A, alpha0)
    D0, om0, ev7_0 = solve_gl_neutral(m0, np.full(8, 0.7))
    mu_O2 = (8.0 / 9.0) * (ETA**2 / (ETA**2 - 1.0)) * D0[0]**2

    # Diagonal 5x5 deviatoric Born curvatures + residual stress at c/a=1 (diagonal by D4h symmetry)
    h = 2e-3
    def om_def(M, s):
        Fti = expm(-s * M.T)
        _, om, _ = solve_gl_neutral(CleanCubeXGL(Q2_A @ Fti.T, Q3_A @ Fti.T, alpha0), D0)
        return om

    sig_xx = (om_def(np.diag([1, 0, 0]), h) - om_def(np.diag([1, 0, 0]), -h)) / (2 * h)
    sig_zz = (om_def(np.diag([0, 0, 1]), h) - om_def(np.diag([0, 0, 1]), -h)) / (2 * h)
    B_diag = []
    for name, M in DEV_BASIS:
        Bii = (om_def(M, h) - 2 * om0 + om_def(M, -h)) / (h * h)
        B_diag.append(Bii)
    print(f"  At alpha0={alpha0:.3f}: D0={D0[0]:.4f}, Om0={om0:+.6f}, ev7_min={ev7_0[0]:+.4f}, (8/9)kappa={mu_O2:.4f}")
    print(f"  Residual stresses at c/a=1: sig_xx={sig_xx:+.4f}, sig_zz={sig_zz:+.4f} (sig_zz - sig_xx = {sig_zz-sig_xx:+.4f})")
    print(f"  5x5 Deviatoric Born eigenvalues (E1..E5): {np.round(B_diag, 4)}")
    print(f"    -> Shear moduli B_ii/2: C'={B_diag[0]/2:.4f}, mu_yz={B_diag[2]/2:.4f}, mu_xz={B_diag[3]/2:.4f}, mu_xy={B_diag[4]/2:.4f}")
    print(f"    -> Tetragonal c/a Born eigenvalue B_E2 = {B_diag[1]:+.4f} < 0 (driven toward ring tangency e_tet=+0.0414!)")

    # Verify exact stress-asymmetry identity: mu_{(001)[100]}(0) = C_xzxz + sig_zz, mu_{(100)[001]}(0) = C_xzxz + sig_xx!
    dg = 5e-3
    F_xz = np.eye(3); F_xz[2, 0] = -dg
    F_zx = np.eye(3); F_zx[0, 2] = -dg
    _, om_xz, _ = solve_gl_neutral(CleanCubeXGL(Q2_A @ F_xz.T, Q3_A @ F_xz.T, alpha0), D0)
    _, om_zx, _ = solve_gl_neutral(CleanCubeXGL(Q2_A @ F_zx.T, Q3_A @ F_zx.T, alpha0), D0)
    mu_xz_0 = 2.0 * (om_xz - om0) / dg**2
    mu_zx_0 = 2.0 * (om_zx - om0) / dg**2
    print(f"  Asymmetry check: mu_xz(0)={mu_xz_0:.4f}, mu_zx(0)={mu_zx_0:.4f}, avg={0.5*(mu_xz_0+mu_zx_0):.4f} vs B_E4/2={B_diag[3]/2:.4f}")
    print(f"    mu_xz(0) - mu_zx(0) = {mu_xz_0 - mu_zx_0:+.4f} vs sig_zz - sig_xx = {sig_zz - sig_xx:+.4f}")

    # Finite-shear breaking strains at alpha0 = -0.419 and +0.050
    for a0, alabel in [(-0.419, "deep CubeX, ~5.0 D0"), (0.050, "near melting")]:
        print(f"\n  Finite-shear sweep (sextic GL, alpha0={a0:+.3f}, {alabel}):")
        cases = [
            ("Cube (010)[100] xy", Q2_B, Q3_B, 0, 1, np.array([0.0, 0.01, 0.02, 0.03, 0.038, 0.040, 0.043, 0.050])),
            ("MRS  (010)[100] xy", Q2_A, Q3_A, 0, 1, np.array([0.0, 0.02, 0.06, 0.12, 0.18, 0.200, 0.208, 0.220])),
            ("MRS  (001)[100] xz", Q2_A, Q3_A, 0, 2, np.array([0.0, 0.02, 0.08, 0.16, 0.25, 0.34, 0.40, 0.43, 0.46])),
            ("MRS  (100)[001] zx", Q2_A, Q3_A, 2, 0, np.array([0.0, 0.02, 0.08, 0.16, 0.24, 0.30, 0.33, 0.35])),
        ]
        for label, q20, q30, idir, jpl, gs in cases:
            m_init = CleanCubeXGL(q20, q30, a0)
            D_cur, om_init, _ = solve_gl_neutral(m_init, np.full(8, 0.7))
            oms, evmins, dmins = [], [], []
            for g in gs:
                Fti = np.eye(3); Fti[jpl, idir] = -g
                q2, q3 = q20 @ Fti.T, q30 @ Fti.T
                if min(np.min(np.linalg.norm(q2, axis=1)), np.min(np.linalg.norm(q3, axis=1))) <= 1.005:
                    oms.append(np.nan); evmins.append(np.nan); dmins.append(np.nan); continue
                D_cur, om, ev7 = solve_gl_neutral(CleanCubeXGL(q2, q3, a0), D_cur)
                oms.append(om); evmins.append(ev7[0]); dmins.append(np.min(D_cur))
            oms = np.array(oms); evmins = np.array(evmins); dmins = np.array(dmins)
            mu0 = 2.0 * (oms[1] - oms[0]) / (gs[1]**2)
            g_spin = g_amp = g_melt = None
            for k in range(1, len(gs) - 1):
                if np.isnan(oms[k - 1]) or np.isnan(oms[k]) or np.isnan(oms[k + 1]):
                    continue
                gp, gm = gs[k + 1] - gs[k], gs[k] - gs[k - 1]
                mu_t = 2.0 * ((oms[k + 1] - oms[k]) / gp - (oms[k] - oms[k - 1]) / gm) / (gp + gm)
                if g_spin is None and mu_t <= 0: g_spin = float(gs[k])
                if g_amp is None and evmins[k] <= 0: g_amp = float(gs[k])
                if g_melt is None and oms[k] >= 0: g_melt = float(gs[k])
            print(f"    {label:20s}: mu(0)={mu0:+7.4f} | spin={g_spin}, amp={g_amp}, melt={g_melt}, minD_end={np.nanmin(dmins):.3f}")
            if a0 == -0.419 and "Cube (010)" in label:
                assert g_spin is not None and 0.039 <= g_spin <= 0.044
                assert g_amp is not None and 0.040 <= g_amp <= 0.045
            if a0 == -0.419 and "MRS  (010)" in label:
                assert g_spin is not None and 0.195 <= g_spin <= 0.212
                assert g_amp is not None and 0.200 <= g_amp <= 0.215
            if a0 == 0.050 and "MRS  (001)" in label:
                assert g_spin is not None and 0.35 <= g_spin <= 0.44
            if a0 == 0.050 and "MRS  (100)" in label:
                assert g_spin is not None and 0.29 <= g_spin <= 0.35

    assert B_diag[1] < -4.0 and B_diag[4] > 1.0
    assert abs((mu_xz_0 - mu_zx_0) - (sig_zz - sig_xx)) < 0.02
    assert abs(0.5 * (mu_xz_0 + mu_zx_0) - 0.5 * B_diag[3]) < 0.02
    print("  [PASS] Part 3 assertions passed.\n")


# =============================================================================
# PART 4: Exact Beyond-GL 3-Flavor Matsubara-Residue Bloch HDET
# =============================================================================
def build_basis_2f(Nmax):
    u_sites = [(m, n) for m in range(-Nmax, Nmax + 1) for n in range(-Nmax, Nmax + 1)
               if abs(m) + abs(n) <= Nmax and (m + n) % 2 == 0]
    h_sites = [(m, n) for m in range(-Nmax, Nmax + 1) for n in range(-Nmax, Nmax + 1)
               if abs(m) + abs(n) <= Nmax and (m + n) % 2 != 0]
    u_idx = {s: i for i, s in enumerate(u_sites)}
    h_idx = {s: i for i, s in enumerate(h_sites)}
    moves = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    edges = [(i, h_idx[(m + dm, n + dn)], a)
             for i, (m, n) in enumerate(u_sites)
             for a, (dm, dn) in enumerate(moves)
             if (m + dm, n + dn) in h_idx]
    return (np.array(u_sites, dtype=float), np.array(h_sites, dtype=float),
            u_idx[(0, 0)], [h_idx[mv] for mv in moves], edges)


def build_basis_3f(Nmax):
    u_sites, d_sites, s_sites = [], [], []
    for m3 in range(-Nmax, Nmax + 1):
        for n3 in range(-Nmax, Nmax + 1):
            r3 = abs(m3) + abs(n3)
            if r3 > Nmax:
                continue
            for m2 in range(-(Nmax - r3), Nmax - r3 + 1):
                for n2 in range(-(Nmax - r3 - abs(m2)), Nmax - r3 - abs(m2) + 1):
                    r2 = abs(m2) + abs(n2)
                    p3, p2 = r3 % 2, r2 % 2
                    if p3 == 0 and p2 == 0:
                        u_sites.append((m3, n3, m2, n2))
                    elif p3 == 1 and p2 == 0:
                        d_sites.append((m3, n3, m2, n2))
                    elif p3 == 0 and p2 == 1:
                        s_sites.append((m3, n3, m2, n2))
    u_idx = {s: i for i, s in enumerate(u_sites)}
    d_idx = {s: i for i, s in enumerate(d_sites)}
    s_idx = {s: i for i, s in enumerate(s_sites)}
    moves3 = [(1, 0, 0, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, -1, 0, 0)]
    moves2 = [(0, 0, 1, 0), (0, 0, -1, 0), (0, 0, 0, 1), (0, 0, 0, -1)]
    edges3 = [(i, d_idx[(m3 + dm3, n3 + dn3, m2, n2)], a)
              for i, (m3, n3, m2, n2) in enumerate(u_sites)
              for a, (dm3, dn3, _, _) in enumerate(moves3)
              if (m3 + dm3, n3 + dn3, m2, n2) in d_idx]
    edges2 = [(i, s_idx[(m3, n3, m2 + dm2, n2 + dn2)], a)
              for i, (m3, n3, m2, n2) in enumerate(u_sites)
              for a, (_, _, dm2, dn2) in enumerate(moves2)
              if (m3, n3, m2 + dm2, n2 + dn2) in s_idx]
    return (np.array(u_sites, dtype=float), np.array(d_sites, dtype=float), np.array(s_sites, dtype=float),
            u_idx[(0, 0, 0, 0)], [d_idx[mv] for mv in moves3], [s_idx[mv] for mv in moves2],
            edges3, edges2)


class MatsubaraCubeXHDET:
    def __init__(self, Nmax=2, T=0.05, N_sum=6, Nw_tail=7, Nth_hemi=8, Nph=16):
        ws_disc = (2 * np.arange(N_sum) + 1) * np.pi * T
        w_cut = 2 * N_sum * np.pi * T
        tg, wg = np.polynomial.legendre.leggauss(Nw_tail)
        t = 0.5 * (tg + 1.0); wt = 0.5 * wg; th = 0.5 * np.pi * t
        ws_tail = w_cut + 2.0 * np.tan(th)
        dws_tail = 2.0 * (0.5 * np.pi / np.cos(th)**2) * wt
        self.ws = np.concatenate([ws_disc, ws_tail])
        self.dws = np.concatenate([np.full(N_sum, 2.0 * np.pi * T), dws_tail])
        self.Nw = len(self.ws)
        self.uv_shift = float(np.sum(self.dws[:N_sum] / np.sqrt(ws_disc**2 + 1.0)) - np.arcsinh(w_cut))
        self.inv_sqrt_w = 1.0 / np.sqrt(self.ws**2 + 1.0)
        self.basis2 = build_basis_2f(Nmax)
        self.basis3 = build_basis_3f(Nmax)
        ug, wt_u = np.polynomial.legendre.leggauss(Nth_hemi)
        u = 0.5 * (ug + 1.0); wu = 0.5 * wt_u
        st = np.sqrt(1.0 - u**2)
        ph = (np.arange(Nph) + 0.5) * (2.0 * np.pi / Nph)
        vx = (st[:, None] * np.cos(ph[None, :])).ravel()
        vy = (st[:, None] * np.sin(ph[None, :])).ravel()
        vz = np.broadcast_to(u[:, None], (Nth_hemi, Nph)).ravel()
        self.wv = (wu[:, None] * np.ones((1, Nph)) / Nph).ravel()
        self.Vdir = np.stack([vx, vy, vz], axis=1)
        self.Nv = len(self.wv)

    @staticmethod
    def _matsubara_G_batch(M_batch, i_u0, h_indices):
        lam, V = np.linalg.eig(M_batch)
        sgn = np.where(np.imag(lam) > 0.0, 1.0, -1.0)
        row_vec = V[:, i_u0, :] * sgn
        z = np.linalg.solve(np.swapaxes(V, -1, -2), row_vec[..., None])[..., 0]
        return 1j * z[:, h_indices]

    def _eval_hemi(self, Vdir, q2, q3, D2, D3, batch_v=64):
        ws, dws, Nw, inv_sw = self.ws, self.dws, self.Nw, self.inv_sqrt_w
        k2a_v, k2b_v = 2.0 * (Vdir @ q2[0]), 2.0 * (Vdir @ q2[2])
        k3a_v, k3b_v = 2.0 * (Vdir @ q3[0]), 2.0 * (Vdir @ q3[2])
        u3, d3, s3, i_u0_3, d_mv, s_mv, edges3, edges2 = self.basis3
        nu3, nd3, ns3 = len(u3), len(d3), len(s3); M3 = nu3 + nd3 + ns3
        V3_mat = np.zeros((nu3, nd3)); V2_mat = np.zeros((nu3, ns3))
        for i, j, a in edges3: V3_mat[i, j] += D3[a]
        for i, j, a in edges2: V2_mat[i, j] += D2[a]
        h3_all = [nu3 + jd for jd in d_mv] + [nu3 + nd3 + js for js in s_mv]

        u2, h2, i_u0_2, h_mv, edges_2f = self.basis2
        nu2, nh2 = len(u2), len(h2); M2 = nu2 + nh2
        VB_mat = np.zeros((nu2, nh2)); VC_mat = np.zeros((nu2, nh2))
        for i, j, a in edges_2f:
            VB_mat[i, j] += D3[a]; VC_mat[i, j] += D2[a]
        h2_all = [nu2 + jh for jh in h_mv]

        idx_u3, idx_d3, idx_s3 = np.arange(nu3), nu3 + np.arange(nd3), nu3 + nd3 + np.arange(ns3)
        idx_u2, idx_h2 = np.arange(nu2), nu2 + np.arange(nh2)
        gA3 = np.zeros(4); gA2 = np.zeros(4); gB3 = np.zeros(4); gC2 = np.zeros(4)

        for v0 in range(0, self.Nv, batch_v):
            v1 = min(v0 + batch_v, self.Nv); nb = v1 - v0; wvb = self.wv[v0:v1]
            k2a, k2b = k2a_v[v0:v1], k2b_v[v0:v1]; k3a, k3b = k3a_v[v0:v1], k3b_v[v0:v1]

            ku = k3a[:, None]*u3[None, :, 0] + k3b[:, None]*u3[None, :, 1] + k2a[:, None]*u3[None, :, 2] + k2b[:, None]*u3[None, :, 3]
            kd = k3a[:, None]*d3[None, :, 0] + k3b[:, None]*d3[None, :, 1] + k2a[:, None]*d3[None, :, 2] + k2b[:, None]*d3[None, :, 3]
            ks = k3a[:, None]*s3[None, :, 0] + k3b[:, None]*s3[None, :, 1] + k2a[:, None]*s3[None, :, 2] + k2b[:, None]*s3[None, :, 3]
            MA = np.zeros((nb, Nw, M3, M3), dtype=complex)
            MA[:, :, idx_u3, idx_u3] = 1j * ws[None, :, None] - ku[:, None, :]
            MA[:, :, idx_d3, idx_d3] = -1j * ws[None, :, None] + (2.0 - kd[:, None, :])
            MA[:, :, idx_s3, idx_s3] = -1j * ws[None, :, None] + (-2.0 - ks[:, None, :])
            MA[:, :, :nu3, nu3:nu3 + nd3] = -V3_mat; MA[:, :, nu3:nu3 + nd3, :nu3] = +V3_mat.T
            MA[:, :, :nu3, nu3 + nd3:] = -V2_mat; MA[:, :, nu3 + nd3:, :nu3] = +V2_mat.T
            GA_re = np.real(self._matsubara_G_batch(MA.reshape(nb * Nw, M3, M3), i_u0_3, h3_all).reshape(nb, Nw, 8))
            gA3 += np.einsum("v,w,vwa->a", wvb, dws, D3[None, None, :] * inv_sw[None, :, None] + GA_re[:, :, :4])
            gA2 += np.einsum("v,w,vwa->a", wvb, dws, D2[None, None, :] * inv_sw[None, :, None] + GA_re[:, :, 4:])

            ku2 = k3a[:, None]*u2[None, :, 0] + k3b[:, None]*u2[None, :, 1]
            kh2 = k3a[:, None]*h2[None, :, 0] + k3b[:, None]*h2[None, :, 1]
            MB = np.zeros((nb, Nw, M2, M2), dtype=complex)
            MB[:, :, idx_u2, idx_u2] = 1j * ws[None, :, None] - ku2[:, None, :]
            MB[:, :, idx_h2, idx_h2] = -1j * ws[None, :, None] + (2.0 - kh2[:, None, :])
            MB[:, :, :nu2, nu2:] = -VB_mat; MB[:, :, nu2:, :nu2] = +VB_mat.T
            GB_re = np.real(self._matsubara_G_batch(MB.reshape(nb * Nw, M2, M2), i_u0_2, h2_all).reshape(nb, Nw, 4))
            gB3 += np.einsum("v,w,vwa->a", wvb, dws, D3[None, None, :] * inv_sw[None, :, None] + GB_re)

            ku2c = k2a[:, None]*u2[None, :, 0] + k2b[:, None]*u2[None, :, 1]
            kh2c = k2a[:, None]*h2[None, :, 0] + k2b[:, None]*h2[None, :, 1]
            MC = np.zeros((nb, Nw, M2, M2), dtype=complex)
            MC[:, :, idx_u2, idx_u2] = 1j * ws[None, :, None] - ku2c[:, None, :]
            MC[:, :, idx_h2, idx_h2] = -1j * ws[None, :, None] + (-2.0 - kh2c[:, None, :])
            MC[:, :, :nu2, nu2:] = -VC_mat; MC[:, :, nu2:, :nu2] = +VC_mat.T
            GC_re = np.real(self._matsubara_G_batch(MC.reshape(nb * Nw, M2, M2), i_u0_2, h2_all).reshape(nb, Nw, 4))
            gC2 += np.einsum("v,w,vwa->a", wvb, dws, D2[None, None, :] * inv_sw[None, :, None] + GC_re)

        c_eff = C_UV_CONST - self.uv_shift
        return 0.5 * (gA2 + gC2) + c_eff * D2, 0.5 * (gA3 + gB3) + c_eff * D3

    def grad_total_minus_alpha0(self, q2, q3, D2, D3):
        g2_p, g3_p = self._eval_hemi(self.Vdir, q2, q3, D2, D3)
        if (abs(D2[0] - D2[1]) < 1e-14 and abs(D2[2] - D2[3]) < 1e-14 and
                abs(D3[0] - D3[1]) < 1e-14 and abs(D3[2] - D3[3]) < 1e-14):
            g2 = np.array([0.5 * (g2_p[0] + g2_p[1]), 0.5 * (g2_p[0] + g2_p[1]),
                           0.5 * (g2_p[2] + g2_p[3]), 0.5 * (g2_p[2] + g2_p[3])])
            g3 = np.array([0.5 * (g3_p[0] + g3_p[1]), 0.5 * (g3_p[0] + g3_p[1]),
                           0.5 * (g3_p[2] + g3_p[3]), 0.5 * (g3_p[2] + g3_p[3])])
            return g2, g3
        g2_m, g3_m = self._eval_hemi(-self.Vdir, q2, q3, D2, D3)
        return 0.5 * (g2_p + g2_m), 0.5 * (g3_p + g3_m)

    def omega_total(self, q2, q3, D2, D3, alpha0, n_u=3):
        ug, wg = np.polynomial.legendre.leggauss(n_u)
        us = 0.5 * (ug + 1.0); ws_u = 0.5 * wg
        base = alpha0 * (np.dot(D2, D2) + np.dot(D3, D3))
        nl = 0.0
        for u, wu in zip(us, ws_u):
            lam = np.sqrt(u)
            g2, g3 = self.grad_total_minus_alpha0(q2, q3, lam * D2, lam * D3)
            nl += wu * (np.dot(D2, g2) + np.dot(D3, g3)) / lam
        return float(base + nl)


def _hdet_stability_worker(D):
    hdet = MatsubaraCubeXHDET()
    g2, _ = hdet.grad_total_minus_alpha0(Q2_A, Q3_A, np.full(4, D), np.full(4, D))
    a0 = -float(g2[0]) / D
    h = 1e-3
    g2p, _ = hdet.grad_total_minus_alpha0(Q2_A, Q3_A, np.array([D + h, D + h, D - h, D - h]), np.full(4, D))
    ev_intra = 4.0 * (a0 + (g2p[0] - g2p[2]) / (2.0 * h))
    g2q, g3q = hdet.grad_total_minus_alpha0(Q2_A, Q3_A, np.full(4, D + h), np.full(4, D - h))
    ev_inter = 4.0 * (a0 + (g2q[0] - g3q[0]) / (2.0 * h))
    return D, a0, float(ev_intra), float(ev_inter)


def _hdet_born_worker(args):
    name, M, D0, alpha0, om0 = args
    hdet = MatsubaraCubeXHDET()
    h = 0.015
    def relax4(q2, q3):
        def res(p):
            p = np.maximum(p, 0.0)
            D2 = np.array([p[0], p[0], p[1], p[1]])
            D3 = np.array([p[2], p[2], p[3], p[3]])
            g2, g3 = hdet.grad_total_minus_alpha0(q2, q3, D2, D3)
            return np.array([alpha0 * p[0] + g2[0], alpha0 * p[1] + g2[2],
                             alpha0 * p[2] + g3[0], alpha0 * p[3] + g3[2]])
        sol = root(res, np.full(4, D0), method="hybr", options={"xtol": 1e-5, "maxfev": 20})
        p = np.maximum(sol.x, 0.0)
        return hdet.omega_total(q2, q3, np.array([p[0], p[0], p[1], p[1]]),
                                np.array([p[2], p[2], p[3], p[3]]), alpha0, n_u=3)
    Ftp, Ftm = expm(-h * M.T), expm(+h * M.T)
    omp = relax4(Q2_A @ Ftp.T, Q3_A @ Ftp.T)
    omm = relax4(Q2_A @ Ftm.T, Q3_A @ Ftm.T)
    return name, (omp - 2.0 * om0 + omm) / (h * h)


def _hdet_shear_worker(args):
    label, q20, q30, idir, jpl, gammas, D0, alpha0 = args
    hdet = MatsubaraCubeXHDET()
    p_cur = np.full(4, D0)
    rows = []
    for g in gammas:
        Fti = np.eye(3); Fti[jpl, idir] = -g
        q2, q3 = q20 @ Fti.T, q30 @ Fti.T
        def res(p):
            p = np.maximum(p, 0.0)
            D2 = np.array([p[0], p[0], p[1], p[1]])
            D3 = np.array([p[2], p[2], p[3], p[3]])
            g2, g3 = hdet.grad_total_minus_alpha0(q2, q3, D2, D3)
            return np.array([alpha0 * p[0] + g2[0], alpha0 * p[1] + g2[2],
                             alpha0 * p[2] + g3[0], alpha0 * p[3] + g3[2]])
        if g == 0.0:
            p_cur = np.full(4, D0)
        else:
            sol = root(res, p_cur, method="hybr", options={"xtol": 1e-5, "maxfev": 25})
            p_cur = np.maximum(sol.x, 0.0)
        r0 = res(p_cur)
        h_fd = 1e-3
        J = np.zeros((4, 4))
        for j in range(4):
            dp = np.zeros(4); dp[j] = h_fd
            J[:, j] = (res(p_cur + dp) - r0) / h_fd
        ev4 = float(np.linalg.eigvalsh(2.0 * (J + J.T))[0])
        om = hdet.omega_total(q2, q3, np.array([p_cur[0], p_cur[0], p_cur[1], p_cur[1]]),
                              np.array([p_cur[2], p_cur[2], p_cur[3], p_cur[3]]), alpha0, n_u=3)
        rows.append((float(g), om, p_cur.copy(), ev4))
    return label, rows


def run_part4_hdet():
    print("=" * 78)
    print("PART 4: Exact Beyond-GL 3-Flavor Matsubara-Residue Bloch HDET")
    print("=" * 78)
    hdet = MatsubaraCubeXHDET()
    # 1. 1PW exact benchmark + rotational invariance (Orientation A vs B)
    g2_1pw, _ = hdet.grad_total_minus_alpha0(Q2_A, Q3_A, np.array([0.5, 0.0, 0.0, 0.0]), np.zeros(4))
    g2A, g3A = hdet.grad_total_minus_alpha0(Q2_A, Q3_A, np.full(4, 0.5), np.full(4, 0.5))
    g2B, g3B = hdet.grad_total_minus_alpha0(Q2_B, Q3_B, np.full(4, 0.5), np.full(4, 0.5))
    rot_err = max(float(np.max(np.abs(g2A - g2B))), float(np.max(np.abs(g3A - g3B))))
    print(f"  1PW benchmark (D=0.5): g2[0] = {g2_1pw[0]:.6f} (exact T=0: 0.056923)")
    print(f"  Rotational invariance (Orient A vs B, D=0.5): max|diff| = {rot_err:.2e}")
    assert abs(g2_1pw[0] - 0.056923) < 0.0025
    assert rot_err < 1e-13

    # 2. Fixed-chemical-potential amplitude-stability phase diagram vs D0
    n_workers = min(8, os.cpu_count() or 1)
    ctx = mp.get_context("spawn")
    D_scan = [0.15, 0.25, 0.30, 0.35, 0.45, 0.50]
    with ctx.Pool(processes=n_workers) as pool:
        stab_rows = pool.map(_hdet_stability_worker, D_scan)

    print("\n  Fixed-mu amplitude stability phase diagram vs D0 (unconstrained CubeX):")
    alpha0_D30 = None
    for D, a0, ev_in, ev_ex in stab_rows:
        tag = "STABLE LOCAL MIN" if (ev_in > 0 and ev_ex > 0) else ("inter-set D2-D3 unstable" if ev_ex < 0 else "intra-set 4PW->2PW unstable")
        print(f"    D0={D:.2f}: alpha0={a0:+.5f}, ev_intra(D2a-D2b)={ev_in:+.4f}, ev_inter(D2-D3)={ev_ex:+.4f}  [{tag}]")
        if abs(D - 0.30) < 1e-9:
            alpha0_D30 = a0
            assert ev_in > 0.20 and ev_ex > 0.15
        if abs(D - 0.15) < 1e-9:
            assert ev_in > 0.0 and ev_ex < 0.0
        if abs(D - 0.50) < 1e-9:
            assert ev_in < -0.4 and ev_ex > 1.5

    # 3. Born curvatures and unconstrained finite-shear curves at D0 = 0.30 (run ALL in parallel!)
    D0 = 0.30
    om0 = hdet.omega_total(Q2_A, Q3_A, np.full(4, D0), np.full(4, D0), alpha0_D30, n_u=3)
    mu_O2 = (8.0 / 9.0) * (ETA**2 / (ETA**2 - 1.0)) * D0**2
    print(f"\n  HDET unconstrained local minimum D0=0.30: alpha0={alpha0_D30:+.6f} (M_s^2/mu={7.60*np.exp(alpha0_D30):.2f} D0), Om0={om0:+.6f}, (8/9)kappa={mu_O2:.5f}")

    born_args = [(name, M, D0, alpha0_D30, om0) for name, M in DEV_BASIS]
    shear_args = [
        ("MRS  (010)[100] xy", Q2_A, Q3_A, 0, 1, np.array([0.0, 0.03, 0.10, 0.15, 0.20, 0.26, 0.50]), D0, alpha0_D30),
        ("MRS  (001)[100] xz", Q2_A, Q3_A, 0, 2, np.array([0.0, 0.03, 0.12, 0.24, 0.33, 0.50]), D0, alpha0_D30),
        ("Cube (010)[100] xy", Q2_B, Q3_B, 0, 1, np.array([0.0, 0.02, 0.06, 0.15]), D0, alpha0_D30),
    ]
    with ctx.Pool(processes=n_workers) as pool:
        f_born = pool.map_async(_hdet_born_worker, born_args)
        f_shear = pool.map_async(_hdet_shear_worker, shear_args)
        born_res = f_born.get()
        shear_res = f_shear.get()

    print("  Unconstrained 5x5 deviatoric Born curvatures at D0=0.30:")
    b_dict = {}
    for name, Bii in born_res:
        b_dict[name] = Bii
        print(f"    {name:20s}: B_ii = {Bii:+.5f}  (mu = B/2 = {0.5*Bii:+.5f}, ratio to (8/9)k = {0.5*Bii/mu_O2:+.3f})")
    assert b_dict["E1=(xx-yy)/sq2"] < -0.5      # fixed-mu amplitude-strain instability in C'
    assert b_dict["E2=(xx+yy-2zz)/sq6"] > 0.05  # tetragonal c/a stabilized beyond GL!
    assert b_dict["E4=(xz+zx)/sq2"] > 0.20      # positive xz shear modulus (softened to ~47% of (8/9)k)
    assert b_dict["E5=(xy+yx)/sq2"] > 0.10      # O(D^2)-flat mode stabilized beyond GL!

    print("  Unconstrained finite-shear failure curves at D0=0.30:")
    for label, rows in shear_res:
        gs = np.array([r[0] for r in rows])
        oms = np.array([r[1] for r in rows])
        mu0 = 2.0 * (oms[1] - oms[0]) / (gs[1]**2)
        g_spin = g_amp = None
        for k in range(1, len(gs) - 1):
            gp, gm = gs[k + 1] - gs[k], gs[k] - gs[k - 1]
            mu_t = 2.0 * ((oms[k + 1] - oms[k]) / gp - (oms[k] - oms[k - 1]) / gm) / (gp + gm)
            if g_spin is None and mu_t <= 0:
                g_spin = float(gs[k])
            if g_amp is None and rows[k][3] <= 0:
                g_amp = float(gs[k])
        print(f"    [{label}] mu(0)={mu0:+.4f} ({mu0/mu_O2:+.3f} x (8/9)k) | spin={g_spin}, amp={g_amp}")
        for g, om, p, ev4 in rows:
            print(f"      g={g:.2f}: dOm={om-om0:+.6f}, ev4={ev4:+.4f}, D2=({p[0]:.3f},{p[1]:.3f}), D3=({p[2]:.3f},{p[3]:.3f})")
        if "MRS  (010)" in label:
            assert mu0 > 0.05 and g_spin is not None and 0.15 <= g_spin <= 0.26
            assert rows[-1][2][0] < 0.05  # Set 2 collapses to 0 by g=0.50!
        if "MRS  (001)" in label:
            assert mu0 > 0.05 and g_amp is not None and 0.24 <= g_amp <= 0.35
            assert rows[-1][2][0] < 0.05  # Set 2 collapses to 0 by g=0.50!
        if "Cube (010)" in label:
            assert mu0 < -0.2  # linear coupled Born instability at fixed mu
            assert rows[-1][2][2] < 0.05  # Set 3 collapses to 0 by g=0.15!

    print("  [PASS] Part 4 assertions passed.\n")


if __name__ == "__main__":
    t_start = time.time()
    run_part1_O2_audit()
    run_part2_RS_and_rings()
    run_part3_gl()
    run_part4_hdet()
    print(f"ALL PC-003724 VERIFICATION CHECKS PASSED in {time.time() - t_start:.2f}s.")
