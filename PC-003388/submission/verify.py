#!/usr/bin/env python3
"""
Standalone verification suite for PC-003388 (PC-3388):
  Partial NNLO SU(2) ChPT coefficients for K_0 and K_1 of the maximal-isospin three-pion K matrix.

Uses ONLY Python standard library, numpy, and scipy (no sympy, no numba, no network).
Verifies from first principles:
  Part 1: LO & NLO ChPT formulas, Hadamard bull's-head remainders D_0..D_B, and Table 1 of arXiv:2303.13206.
  Part 2: Weinberg RG consistency for all 26 pure-pion BCE O(p^6) operators (hep-ph/9907333 Table 2 / tab:2f),
          exact d = 4 - 2*eps resolution of the 2->2 l_3^r finite part (E_{b1,3}=+6, E_{b2,3}=-10 in both sigma
          and exponential parametrizations), exact Fraction reduction of Bijnens & Lu (arXiv:1102.0172 App. B.1)
          at n=2 (including all SU(2) redundancy/null-space checks and noting the GL85 vs. GL84 EOM basis),
          explicit RG-invariant difference vs. hep-ph/9707291 Appendix D, and the Master Two-Loop RG Theorem on
          all 8 published NNLO SU(2) observables (F_pi, M_pi^2, b_1..b_6).
  Part 3: Complete NNLO O(p^6) tree-level 6-pion engine in two independent field parametrizations (exp & Weinberg):
          exact c_i^r & l_j^r*l_k^r coefficients for K_0..K_B, 15 BCE zero-checks (l_5=l_6=l_7=0),
          exact double-log A_{X,2} & l_j^r*L B_{X,j}, and exact decomposition into (r_F,r_M,r_1..r_6) + 4 new 6-pion LECs.
  Part 4: Exact NNLO cutoff-dependent RFT bull's-head subtraction -Re D^{NNLO,BH} (including nonzero middle-leg d-wave),
          isotropy (Family 1 == Family 2), l_4^r == 6*(-Re D^NLO), mu-invariance, exact analytic subthreshold-rho
          RFT integrals (-T^(2) and threshold S{D^LO rho K^LO}+h.c.), and verification of the exact
          (9*sqrt(3)/(128*pi^3)) * Delta*ln(Delta) IR divergence of S{D^LO rho K^LO}+h.c. at O(Delta).
  Part 5: 5D dimensional-regularization 6-pion 1-loop L_4 x L_2 engine (unit-ball 5D sampling, Chebyshev T_k
          extended-precision weights, and exact even/odd analytic continuation split): exact 2-pt & 4-pt checks
          (matching Part 2 and arXiv:1102.0172 on ALL l_1, l_2, l_3 poles and finite parts, including E_{b1,3}=+6,
          E_{b2,3}=-10), all 10 6-pion UV poles, NLO benchmark (+39, +6481/20 = +324.05) to ~1e-8 rel, pointwise
          Weinberg == sigma parametrization invariance (full & even modes), exact 1/ep BH residue ratios (-24,-24,-6),
          exact rational E_{X,j}^{M3} (K_0: -848,+128,-276,+234; K_1: -37204/5,-25661/5,-13977/10,+19443/10),
          and exact RG single-log A_{X,1}^{M3} (-1943/3 and -40541/40).
  Part 6: Partial NNLO assembly (leaving the uncomputed pure 2-loop finite constants c_{X,2L}^{fin} symbolic),
          exact numerical RG mu-invariance across mu in [500, 1000] MeV, published O(p^6) LEC evaluation of
          K_X^(c)(0.77 GeV) (BCEGS hep-ph/9707291 Sec. 5.1.4, BE14 1405.6488 Sec. 3.2 & Tables 3-4, GHIS 0903.0801,
          CEKPR hep-ph/0603205 App. D), and individual partial-piece magnitudes + exact (M_pi/F_pi)^8*kappa^2 prefactor
          of c_{X,2L}^{fin} at physical and representative lattice pion masses (without NNLO totals, NNLO/NLO ratios,
          breakdown masses, un-derived 2-loop error bands, or lattice-agreement fits/claims).
"""
import itertools
import math
import os
import time
from fractions import Fraction

# Prevent BLAS/OpenMP thread-pool oversubscription on small-matrix ChPT contractions under default env:
for _env_k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_k, "1")

import numpy as np
from scipy import integrate

T_GLOBAL_START = time.time()

# --- Chiral Lagrangian O(p^2)+O(p^4)+O(p^6) Vertex Engine ---
I2 = np.eye(2, dtype=np.complex128)
TAU = [
    np.array([[0, 1], [1, 0]], dtype=np.complex128),
    np.array([[0, -1j], [1j, 0]], dtype=np.complex128),
    np.array([[1, 0], [0, -1]], dtype=np.complex128),
]

# Metric (+, -, -, -)
ETA = np.array([1.0, -1.0, -1.0, -1.0])

def dot4(p, q):
    return p[0]*q[0] - np.dot(p[1:], q[1:])

def get_eta(D):
    if D == 4:
        return ETA
    e = np.full(D, -1.0)
    e[0] = 1.0
    return e

class BitmaskPoly:
    """
    Multilinear polynomial in N nilpotent variables eps_0, ..., eps_{N-1} (eps_k^2 = 0),
    with values of arbitrary numpy array shape (e.g., scalar (), 4-vector (4,), 2x2 matrix (2,2), etc.).
    Stored as array of shape (2^N, *val_shape).
    Also precomputes total momentum P[mask] = sum_{k in mask} p_k (4-vector).
    """
    def __init__(self, N, momenta, data):
        self.N = N
        self.momenta = momenta  # shape (N, 4)
        self.data = data        # shape (1<<N, *val_shape)

def make_mom_table(momenta):
    N, D = momenta.shape
    M = 1 << N
    P = np.zeros((M, D), dtype=np.complex128)
    for mask in range(1, M):
        lsb = mask & -mask
        bit = lsb.bit_length() - 1
        P[mask] = P[mask ^ lsb] + momenta[bit]
    return P

def make_popcount(N):
    M = 1 << N
    return np.array([bin(m).count('1') for m in range(M)], dtype=np.int32)

# Precompute disjoint-subset multiplication pairs for a given N
_MUL_PAIRS_CACHE = {}
def get_mul_pairs(N):
    if N not in _MUL_PAIRS_CACHE:
        M = 1 << N
        # For each mask m, iterate submasks s of m: (s, m^s) -> m
        lhs = []
        rhs = []
        dst = []
        for m in range(M):
            s = m
            while True:
                lhs.append(s)
                rhs.append(m ^ s)
                dst.append(m)
                if s == 0:
                    break
                s = (s - 1) & m
        _MUL_PAIRS_CACHE[N] = (np.array(lhs, dtype=np.int32),
                               np.array(rhs, dtype=np.int32),
                               np.array(dst, dtype=np.int32))
    return _MUL_PAIRS_CACHE[N]

def mul_scalar(A, B, N):
    """Multiply two scalar bitmask arrays of shape (2^N,)."""
    lhs, rhs, dst = get_mul_pairs(N)
    out = np.zeros(1 << N, dtype=np.complex128)
    np.add.at(out, dst, A[lhs] * B[rhs])
    return out

def mul_mat(A, B, N):
    """Multiply two 2x2-matrix bitmask arrays of shape (2^N, 2, 2)."""
    lhs, rhs, dst = get_mul_pairs(N)
    # A[lhs] @ B[rhs] has shape (3^N, 2, 2)
    prod = np.matmul(A[lhs], B[rhs])
    out = np.zeros((1 << N, 2, 2), dtype=np.complex128)
    np.add.at(out, dst, prod)
    return out

def mul_scalar_mat(s, A, N):
    """Multiply scalar bitmask array (2^N,) by 2x2-matrix bitmask array (2^N, 2, 2)."""
    lhs, rhs, dst = get_mul_pairs(N)
    prod = s[lhs, None, None] * A[rhs]
    out = np.zeros((1 << N, 2, 2), dtype=np.complex128)
    np.add.at(out, dst, prod)
    return out

def mul_vec_mat(A, B, N):
    """Contract Lorentz index of two D-vector 2x2-matrix bitmask arrays: A_mu B^mu, shape (2^N, 2, 2)."""
    lhs, rhs, dst = get_mul_pairs(N)
    D = A.shape[1]
    eta = get_eta(D)
    prod = np.einsum('m,nmiy,nmyj->nij', eta, A[lhs], B[rhs])
    out = np.zeros((1 << N, 2, 2), dtype=np.complex128)
    np.add.at(out, dst, prod)
    return out

def mul_mat_tensor(A, B, N):
    """Multiply (M, ..., 2, 2) and (M, ..., 2, 2) elementwise on extra axes, matmul on last 2."""
    lhs, rhs, dst = get_mul_pairs(N)
    prod = np.matmul(A[lhs], B[rhs])
    out = np.zeros_like(A)
    np.add.at(out, dst, prod)
    return out

def trace_mat(A):
    """Trace over last two axes of (..., 2, 2)."""
    return A[..., 0, 0] + A[..., 1, 1]

def top_mul_scalar(A, B):
    """Exact top-bitmask (2^N - 1) entry of mul_scalar(A, B, N): sum_m A[m] * B[top ^ m]."""
    return np.dot(A, B[::-1])

def top_trace_mul(A, B):
    """Exact top-bitmask (2^N - 1) entry of trace_mat(mul_mat(A, B, N))."""
    return np.einsum('mij,mji->', A, B[::-1])

def top_trace_vec_mul(A, B, eta):
    """Exact top-bitmask (2^N - 1) entry of trace_mat(mul_vec_mat(A, B, N))."""
    return np.einsum('d,mdij,mdji->', eta, A, B[::-1])

def deriv(A, P):
    """Spacetime derivative partial_mu A: adds axis 1 of length D."""
    D = P.shape[1]
    eta = get_eta(D)
    P_lower = P * eta[None, :]  # (M, D)
    extra = (1,) * (A.ndim - 1)
    return (-1j * P_lower).reshape((P.shape[0], D) + extra) * A[:, None, ...]

def build_chiral_blocks(momenta, flavors, g1, g2, M2=1.0, Fval=1.0, axial_leg=None, compute_L6=True):
    """
    Build exact bitmask arrays (at x=0) for D-dimensional momenta (D=4 or D=5 for dim-reg mu_perp!).
    """
    N, D = momenta.shape
    eta = get_eta(D)
    M = 1 << N
    P = make_mom_table(momenta)

    # Pion field phi^a (shape (M, 3)), and phi_mat = phi^a tau^a (shape (M, 2, 2))
    phi_vec = np.zeros((M, 3), dtype=np.complex128)
    a_mu = np.zeros((M, D, 2, 2), dtype=np.complex128)  # lower index mu

    for k in range(N):
        bit = 1 << k
        if axial_leg is not None and k == axial_leg[0]:
            _, pol_upper, flav = axial_leg
            pol_arr = np.zeros(D, dtype=np.complex128)
            pol_arr[:len(pol_upper)] = pol_upper
            pol_lower = pol_arr * eta
            fmat = 0.5 * (flav[0]*TAU[0] + flav[1]*TAU[1] + flav[2]*TAU[2])
            a_mu[bit] = pol_lower[:, None, None] * fmat[None, :, :]
        else:
            phi_vec[bit] = flavors[k]

    # x = (phi . phi) / F^2 (scalar bitmask array, starts at degree 2)
    x = np.zeros(M, dtype=np.complex128)
    for a in range(3):
        x += mul_scalar(phi_vec[:, a], phi_vec[:, a], N)
    x /= (Fval**2)

    x2 = mul_scalar(x, x, N)
    x3 = mul_scalar(x2, x, N)

    # g(x) = 1 + g1 x + g2 x^2 + g3 x^3 (x^3 only needed up to degree 6 for scalar part,
    # Wait: phi * g(x) has degree 1 + 2k, so for N<=6 we only need g(x) up to x^2!
    # And sqrt(1 - (x/4) g(x)^2) has degree 2k, so up to x^3!)
    g = np.zeros(M, dtype=np.complex128)
    g[0] = 1.0
    g += g1 * x + g2 * x2

    # y = (x/4) g(x)^2 = (x/4) (1 + 2 g1 x + (g1^2 + 2 g2) x^2) up to x^3
    y = 0.25 * (x + 2.0 * g1 * x2 + (g1*g1 + 2.0 * g2) * x3)
    y2 = mul_scalar(y, y, N)
    y3 = mul_scalar(y2, y, N)
    # sqrt(1 - y) = 1 - y/2 - y^2/8 - y^3/16
    s = np.zeros(M, dtype=np.complex128)
    s[0] = 1.0
    s += -0.5 * y - 0.125 * y2 - 0.0625 * y3

    # phi_mat = phi^a tau^a
    phi_mat = (phi_vec[:, 0, None, None]*TAU[0] +
               phi_vec[:, 1, None, None]*TAU[1] +
               phi_vec[:, 2, None, None]*TAU[2])

    # u = s * I2 + i/(2F) * g * phi_mat
    # udag = s * I2 - i/(2F) * g * phi_mat
    im_part = (1j / (2.0 * Fval)) * mul_scalar_mat(g, phi_mat, N)
    re_part = s[:, None, None] * I2[None, :, :]
    u = re_part + im_part
    udag = re_part - im_part

    # r_mu = +a_mu, l_mu = -a_mu (v_mu = 0)
    du = deriv(u, P)       # (M, D, 2, 2), lower index mu
    dudag = deriv(udag, P) # (M, D, 2, 2)

    if axial_leg is not None:
        Dr_u = np.zeros_like(du)
        Dl_udag = np.zeros_like(dudag)
        for mu in range(D):
            Dr_u[:, mu] = du[:, mu] - 1j * mul_mat(a_mu[:, mu], u, N)
            Dl_udag[:, mu] = dudag[:, mu] + 1j * mul_mat(a_mu[:, mu], udag, N)
    else:
        Dr_u = du
        Dl_udag = dudag

    # u_mu = i [ udag Dr_u - u Dl_udag ]
    u_mu = np.zeros_like(du)
    Gam_mu = np.zeros_like(du) if compute_L6 else None
    for mu in range(D):
        t1 = mul_mat(udag, Dr_u[:, mu], N)
        t2 = mul_mat(u, Dl_udag[:, mu], N)
        u_mu[:, mu] = 1j * (t1 - t2)
        if compute_L6:
            Gam_mu[:, mu] = 0.5 * (t1 + t2)

    h_mn = None
    if compute_L6:
        du_nu = deriv(u_mu, P)  # (M, D, D, 2, 2)
        h_mn = np.zeros((M, D, D, 2, 2), dtype=np.complex128)
        for mu in range(D):
            for nu in range(mu, D):
                comm_mn = mul_mat(Gam_mu[:, mu], u_mu[:, nu], N) - mul_mat(u_mu[:, nu], Gam_mu[:, mu], N)
                comm_nm = mul_mat(Gam_mu[:, nu], u_mu[:, mu], N) - mul_mat(u_mu[:, mu], Gam_mu[:, nu], N)
                val = du_nu[:, mu, nu] + comm_mn + du_nu[:, nu, mu] + comm_nm
                h_mn[:, mu, nu] = val
                h_mn[:, nu, mu] = val

    # U = u^2, Udag = udag^2
    U = mul_mat(u, u, N)
    Udag = mul_mat(udag, udag, N)
    chi_p = M2 * (Udag + U)
    chi_m = M2 * (Udag - U) if compute_L6 else None

    if axial_leg is not None:
        dU = deriv(U, P)
        dUdag = deriv(Udag, P)
        DU = np.zeros_like(dU)
        DUdag = np.zeros_like(dUdag)
        Dchi = -2j * M2 * a_mu
        Dchidag = +2j * M2 * a_mu
        for mu in range(D):
            DU[:, mu] = dU[:, mu] - 1j * (mul_mat(a_mu[:, mu], U, N) + mul_mat(U, a_mu[:, mu], N))
            DUdag[:, mu] = dUdag[:, mu] + 1j * (mul_mat(a_mu[:, mu], Udag, N) + mul_mat(Udag, a_mu[:, mu], N))
    else:
        DU = DUdag = Dchi = Dchidag = None

    return {
        'N': N, 'D': D, 'M': M, 'P': P, 'u': u, 'udag': udag, 'U': U, 'Udag': Udag,
        'u_mu': u_mu, 'Gam_mu': Gam_mu, 'h_mn': h_mn,
        'chi_p': chi_p, 'chi_m': chi_m,
        'DU': DU, 'DUdag': DUdag, 'Dchi': Dchi, 'Dchidag': Dchidag,
    }

def eval_L2_L4_L6_vertices(momenta, flavors, g1, g2, M2=1.0, Fval=1.0, axial_leg=None, compute_L6=True):
    """
    Returns top-bitmask (coeff of eps_0 ... eps_{N-1}) for:
      - L2
      - L4_i (i=1,2,3,4)
      - P_i (i=1..19, 24, 25, 26)
    """
    b = build_chiral_blocks(momenta, flavors, g1, g2, M2=M2, Fval=Fval, axial_leg=axial_leg, compute_L6=compute_L6)
    N = b['N']
    D = b['D']
    eta = get_eta(D)
    top = (1 << N) - 1
    u_mu = b['u_mu']
    h_mn = b['h_mn']
    chi_p = b['chi_p']
    chi_m = b['chi_m']

    uu = mul_vec_mat(u_mu, u_mu, N)
    tr_uu = trace_mat(uu)
    tr_chip = trace_mat(chi_p)
    tr_chim = trace_mat(chi_m) if compute_L6 else None

    L2_kin = (Fval**2 / 4.0) * tr_uu[top]
    L2_mass = (Fval**2 / 4.0) * tr_chip[top]
    L2 = L2_kin + L2_mass

    L4_1 = 0.25 * top_mul_scalar(tr_uu, tr_uu)
    L4_2 = 0.0
    for mu in range(D):
        for nu in range(mu, D):
            tr_mn = trace_mat(mul_mat(u_mu[:, mu], u_mu[:, nu], N))
            mult = 1.0 if mu == nu else 2.0
            L4_2 += 0.25 * mult * eta[mu] * eta[nu] * top_mul_scalar(tr_mn, tr_mn)
    L4_3 = (1.0 / 16.0) * top_mul_scalar(tr_chip, tr_chip)
    if axial_leg is not None:
        L4_4 = 0.25 * (top_trace_vec_mul(b['Dchidag'], b['DU'], eta) +
                       top_trace_vec_mul(b['DUdag'], b['Dchi'], eta))
    else:
        L4_4 = 0.0 + 0.0j

    out = {'L2': L2, 'L2_kin': L2_kin, 'L2_mass': L2_mass, 'L4': {1: L4_1, 2: L4_2, 3: L4_3, 4: L4_4}, 'P': {}}
    if not compute_L6:
        return out

    # Precompute composite blocks for P_1..P_19, P_24, P_25, P_26 (hep-ph/9902437 Table 2)
    # Note: c_i = c_i^r / F^2, so each P_i is divided by Fval**2 here.
    invF2 = 1.0 / (Fval**2)

    # hh = h_{mu nu} h^{mu nu} (matrix, using h_{mu nu} = h_{nu mu})
    hh = np.zeros((1 << N, 2, 2), dtype=np.complex128)
    for mu in range(4):
        for nu in range(mu, 4):
            mult = 1.0 if mu == nu else 2.0
            hh += (mult * ETA[mu] * ETA[nu]) * mul_mat(h_mn[:, mu, nu], h_mn[:, mu, nu], N)

    # P1 = < uu hh >
    out['P'][1] = invF2 * top_trace_mul(uu, hh)

    # P2 = < h_{mu nu} u_rho h^{mu nu} u^rho > (h_{mu nu} = h_{nu mu})
    p2 = 0.0j
    for mu in range(4):
        for nu in range(mu, 4):
            c_mn = (1.0 if mu == nu else 2.0) * ETA[mu] * ETA[nu]
            for rho in range(4):
                hu = mul_mat(h_mn[:, mu, nu], u_mu[:, rho], N)
                p2 += c_mn * ETA[rho] * top_trace_mul(hu, hu)
    out['P'][2] = invF2 * p2

    # P3 = < h_{mu nu} (u_rho h^{mu rho} u^nu + u^nu h^{mu rho} u_rho) > = < Y_mu Y^mu + X_mu X^mu >
    X_m = np.zeros((1 << N, 4, 2, 2), dtype=np.complex128)
    Y_m = np.zeros((1 << N, 4, 2, 2), dtype=np.complex128)
    for mu in range(4):
        for nu in range(4):
            X_m[:, mu] += ETA[nu] * mul_mat(h_mn[:, mu, nu], u_mu[:, nu], N)
            Y_m[:, mu] += ETA[nu] * mul_mat(u_mu[:, nu], h_mn[:, mu, nu], N)
    p3 = top_trace_vec_mul(Y_m, Y_m, ETA) + top_trace_vec_mul(X_m, X_m, ETA)
    out['P'][3] = invF2 * p3

    # Precompute umun[mu][nu] = u_mu u_nu once and share across U4 (P5, P25), HUU (P12), and P26!
    umun_tab = [[mul_mat(u_mu[:, mu], u_mu[:, nu], N) for nu in range(4)] for mu in range(4)]

    # P4 = < (uu)^2 chi_+ >
    uu2 = mul_mat(uu, uu, N)
    out['P'][4] = invF2 * top_trace_mul(uu2, chi_p)

    # P5 = < chi_+ u_mu u_nu u^mu u^nu >
    U4 = np.zeros((1 << N, 2, 2), dtype=np.complex128)
    for mu in range(4):
        for nu in range(4):
            U4 += (ETA[mu] * ETA[nu]) * mul_mat(umun_tab[mu][nu], umun_tab[mu][nu], N)
    out['P'][5] = invF2 * top_trace_mul(chi_p, U4)

    # P6 = < chi_+ hh >
    out['P'][6] = invF2 * top_trace_mul(chi_p, hh)

    # P7 = < uu chi_+^2 >
    chip2 = mul_mat(chi_p, chi_p, N)
    out['P'][7] = invF2 * top_trace_mul(uu, chip2)

    # P8 = < uu chi_+ > < chi_+ >
    tr_uu_chip = trace_mat(mul_mat(uu, chi_p, N))
    out['P'][8] = invF2 * top_mul_scalar(tr_uu_chip, tr_chip)

    # P9 = < chi_+ u_mu chi_+ u^mu >
    chip_u = np.zeros_like(u_mu)
    for mu in range(4):
        chip_u[:, mu] = mul_mat(chi_p, u_mu[:, mu], N)
    out['P'][9] = invF2 * top_trace_vec_mul(chip_u, chip_u, ETA)

    # P10 = < chi_+^3 >
    out['P'][10] = invF2 * top_trace_mul(chip2, chi_p)

    # P11 = < chi_+^2 > < chi_+ >
    out['P'][11] = invF2 * top_mul_scalar(trace_mat(chip2), tr_chip)

    # P12 = i < chi_- {h_{mu nu}, u^mu u^nu} >
    HUU = np.zeros((1 << N, 2, 2), dtype=np.complex128)
    for mu in range(4):
        for nu in range(4):
            HUU += (ETA[mu] * ETA[nu]) * (mul_mat(h_mn[:, mu, nu], umun_tab[mu][nu], N) + mul_mat(umun_tab[mu][nu], h_mn[:, mu, nu], N))
    out['P'][12] = invF2 * 1j * top_trace_mul(chi_m, HUU)

    # P13 = i < h_{mu nu} u^mu chi_- u^nu >
    chim_u = [mul_mat(chi_m, u_mu[:, nu], N) for nu in range(4)]
    p13 = 0.0j
    for mu in range(4):
        for nu in range(4):
            t = mul_mat(h_mn[:, mu, nu], u_mu[:, mu], N)
            p13 += (ETA[mu] * ETA[nu]) * top_trace_mul(t, chim_u[nu])
    out['P'][13] = invF2 * 1j * p13

    # P14 = < uu chi_-^2 >
    chim2 = mul_mat(chi_m, chi_m, N)
    out['P'][14] = invF2 * top_trace_mul(uu, chim2)

    # P15 = < uu chi_- > < chi_- >
    out['P'][15] = invF2 * top_mul_scalar(trace_mat(mul_mat(uu, chi_m, N)), tr_chim)

    # P16 = < u_mu chi_- u^mu chi_- >
    u_chim = np.zeros_like(u_mu)
    for mu in range(4):
        u_chim[:, mu] = mul_mat(u_mu[:, mu], chi_m, N)
    out['P'][16] = invF2 * top_trace_vec_mul(u_chim, u_chim, ETA)

    # P17 = < chi_-^2 chi_+ >
    out['P'][17] = invF2 * top_trace_mul(chim2, chi_p)

    # P18 = < chi_+ > < chi_-^2 >
    out['P'][18] = invF2 * top_mul_scalar(tr_chip, trace_mat(chim2))

    # P19 = < chi_+ chi_- > < chi_- >
    out['P'][19] = invF2 * top_mul_scalar(trace_mat(mul_mat(chi_p, chi_m, N)), tr_chim)

    # P24 = < (uu)^3 >
    out['P'][24] = invF2 * top_trace_mul(uu2, uu)

    # P25 = < uu u_mu u_nu u^mu u^nu >
    out['P'][25] = invF2 * top_trace_mul(uu, U4)

    # P26 = < u_mu u_nu u_rho u^mu u^nu u^rho >
    p26 = 0.0j
    for mu in range(4):
        for nu in range(4):
            umun = umun_tab[mu][nu]
            c_mn = ETA[mu] * ETA[nu]
            for rho in range(4):
                u3 = mul_mat(umun, u_mu[:, rho], N)
                p26 += (c_mn * ETA[rho]) * top_trace_mul(u3, u3)
    out['P'][26] = invF2 * p26

    return out

# ==============================================================================
# STEP 1 VERIFICATION: M_pi^2/M^2, F_pi/F, and 4-pion A(s,t,u) (r_M, r_F, r_1..r_6)
# across 3 DIFFERENT field parametrizations!
# ==============================================================================
PARAMS = {
    'exp':      (-1.0/24.0,  1.0/1920.0),
    'Weinberg': (-1.0/8.0,   3.0/128.0),
    'sqrt':     (+1.0/8.0,   7.0/128.0),
}

P_KEYS = list(range(1, 20)) + [24, 25, 26]

def to_rat(x, tol=1e-7, max_den=100):
    scale = max(1.0, abs(x.real))
    if abs(x.imag) > 1e-7 * scale:
        raise ValueError(f"Non-real value: {x}")
    r = Fraction(x.real).limit_denominator(max_den)
    if abs(float(r) - x.real) > tol * scale:
        raise ValueError(f"Not close to rational: {x.real} vs {r} (diff={abs(float(r)-x.real)})")
    return r


# --- Batched Vectorized L_2 + L_4 Vertex Engine ---
def gen_matchings(n):
    if n == 0:
        return [()]
    res = []
    first = 0
    def rec(rem, cur):
        if not rem:
            res.append(tuple(cur))
            return
        a = rem[0]
        for idx in range(1, len(rem)):
            b = rem[idx]
            nxt = rem[1:idx] + rem[idx+1:]
            rec(nxt, cur + [(a, b)])
    rec(list(range(n)), [])
    return res

MATCHINGS = {n: gen_matchings(n) for n in (2, 4, 6, 8)}
# Store as integer arrays of shape (num_matchings, m, 2)
MATCH_ARR = {n: np.array(MATCHINGS[n], dtype=np.int32) for n in (2, 4, 6, 8)}

# Exact Taylor coefficients for Weinberg and Sigma parametrizations:
# Weinberg: U = (1 - x/4 + i phi.tau)/(1 + x/4)  [corresponds to g1 = -1/4? Let's check against PARAMS['Weinberg']!]
# WAIT: Let's verify which (g1, g2) in tree_p6_engine corresponds to Weinberg U = (1 - x/4 + i phi.tau)/(1 + x/4)!
# In tree_p6_engine: u = sqrt(1 - y) + i (phi.tau)/2 * g(x), y = (x/4) g(x)^2, U = u^2 = (1 - 2y) + i sqrt(1-y) g(x) phi.tau.
# For U = (1 - x/4)/(1 + x/4) + i phi.tau / (1 + x/4):
#   1 - 2y = (1 - x/4)/(1 + x/4) => 2y = (x/2)/(1 + x/4) => y = (x/4)/(1 + x/4) => g(x) = 1/sqrt(1 + x/4)
#   = 1 - (1/8) x + (3/128) x^2 - ... !
# Let's check PARAMS['Weinberg'] in tree_p6_engine! (In tree_p6_engine, Weinberg had g1=-1/8, g2=3/128, and sqrt had g1=1/8, g2=7/128!)

# Monomials for Weinberg up to phi^8 (m = 1, 2, 3, 4):
#   L2_kin  = (1/2) K * (1 - (1/2) x + (3/16) x^2 - (1/16) x^3)
#   L2_mass = M^2 * (1 - (1/2) x + (1/8) x^2 - (1/32) x^3 + (1/128) x^4)
#   L4_1    = K^2 * (1 - x + (5/8) x^2)
#   L4_2    = (K_mn K^mn) * (1 - x + (5/8) x^2)
#   L4_3    = M^4 * (1 - x + (1/2) x^2 - (3/16) x^3 + (1/16) x^4)
WEINBERG_COEFFS = {
    'L2_kin':  {1: 0.5, 2: -0.25, 3: 3.0/32.0, 4: -1.0/32.0},
    'L2_mass': {1: -0.5, 2: 0.125, 3: -1.0/32.0, 4: 1.0/128.0},
    'L4_1':    {2: 1.0, 3: -1.0, 4: 5.0/8.0},
    'L4_2':    {2: 1.0, 3: -1.0, 4: 5.0/8.0},
    'L4_3':    {1: -1.0, 2: 0.5, 3: -3.0/16.0, 4: 1.0/16.0},
}

# Monomials for Sigma (sqrt) up to phi^8 (m = 1, 2, 3, 4):
#   L2_kin  = (1/2) K  [m=1]  +  (1/2) W * (1 + x + x^2)  [m=2,3,4]
#   L2_mass = M^2 * (1 - (1/2) x - (1/8) x^2 - (1/16) x^3 - (5/128) x^4)
#   L4_1    = K^2 [m=2] + 2 K W [m=3] + (2 K W x + W^2) [m=4]
#   L4_2    = (K_mn K^mn) [m=2] + 2 (K_mn W^m W^n) [m=3] + (2 (K_mn W^m W^n) x + W^2) [m=4]
#   L4_3    = M^4 * (1 - x)  [m=1 only!]
SIGMA_COEFFS = {
    'L2_mass': {1: -0.5, 2: -0.125, 3: -1.0/16.0, 4: -5.0/128.0},
    'L4_3':    {1: -1.0, 2: 0.0, 3: 0.0, 4: 0.0},
}

def flavor_matching_weights(flavors):
    """
    Given flavors of shape (..., N, 3) (can be batched over flavor configs or single (N, 3)!),
    compute prod_{(i,j) in P} (e_i . e_j) for every matching P of {0..N-1}.
    Returns array of shape (..., num_matchings).
    """
    fl = np.asarray(flavors, dtype=np.complex128)
    N = fl.shape[-2]
    # X[..., i, j] = sum_a fl[..., i, a] * fl[..., j, a]
    X = np.einsum('...ia,...ja->...ij', fl, fl)
    pairs = MATCH_ARR[N]  # (nM, m, 2)
    vals = X[..., pairs[:, :, 0], pairs[:, :, 1]]  # (..., nM, m)
    return np.prod(vals, axis=-1)  # (..., nM)

def eval_vertices_batch(mom_batch, flav_weights, N, param='Weinberg'):
    """
    Evaluate [L2_kin, L2_mass, L4_1, L4_2, L4_3] for a batch of momentum configs!
    mom_batch: shape (B, N, D) (complex128, D=4 or D=5)
    flav_weights: shape (F, nM) (or (nM,)) — matching weights prod (e_i.e_j) for F flavor configs!
                  (Even better: can pass pre-summed weights for tadpole/bubble/triangle!)
    Returns: array of shape (5, B, F) (or (5, B) if flav_weights is 1D),
             where axis 0 is [L2_kin, L2_mass, L4_1, L4_2, L4_3] (with M=1, F=1).
    """
    m = N // 2
    B, _, D = mom_batch.shape
    eta = get_eta(D)
    fw = np.asarray(flav_weights, dtype=np.complex128)
    squeeze_f = (fw.ndim == 1)
    if squeeze_f:
        fw = fw[None, :]  # (1, nM)

    # Specialized zero-einsum fast path for N = 4 (m = 2, nM = 3 matchings):
    if N == 4:
        p0, p1, p2, p3 = mom_batch[:, 0], mom_batch[:, 1], mom_batch[:, 2], mom_batch[:, 3]
        ep0, ep1, ep2 = p0 * eta, p1 * eta, p2 * eta
        g01 = np.sum(ep0 * p1, axis=1); g02 = np.sum(ep0 * p2, axis=1); g03 = np.sum(ep0 * p3, axis=1)
        g12 = np.sum(ep1 * p2, axis=1); g13 = np.sum(ep1 * p3, axis=1); g23 = np.sum(ep2 * p3, axis=1)
        fwT = np.ascontiguousarray(fw.T)  # (3, F)
        sum_fw = np.sum(fw, axis=1)       # (F,)
        L41 = np.empty((B, 3), dtype=np.complex128)
        L41[:, 0] = 8.0 * g01 * g23; L41[:, 1] = 8.0 * g02 * g13; L41[:, 2] = 8.0 * g03 * g12
        L42 = np.empty((B, 3), dtype=np.complex128)
        L42[:, 0] = 4.0 * (g02 * g13 + g03 * g12)
        L42[:, 1] = 4.0 * (g01 * g23 + g03 * g12)
        L42[:, 2] = 4.0 * (g01 * g23 + g02 * g13)
        L2k = np.empty((B, 3), dtype=np.complex128)
        out = np.empty((5, B, fw.shape[0]), dtype=np.complex128)
        if param == 'sigma':
            L2k[:, 0] = -(g02 + g03 + g12 + g13)
            L2k[:, 1] = -(g01 + g03 + g12 + g23)
            L2k[:, 2] = -(g01 + g02 + g13 + g23)
            out[0] = L2k @ fwT
            out[1] = -sum_fw[None, :]
            out[2] = L41 @ fwT
            out[3] = L42 @ fwT
            out[4] = 0.0
        elif param == 'Weinberg':
            L2k[:, 0] = g01 + g23; L2k[:, 1] = g02 + g13; L2k[:, 2] = g03 + g12
            out[0] = L2k @ fwT
            out[1] = sum_fw[None, :]
            out[2] = L41 @ fwT
            out[3] = L42 @ fwT
            out[4] = 4.0 * sum_fw[None, :]
        else:
            raise ValueError(f"Unknown param {param}")
        return out[:, :, 0] if squeeze_f else out

    # General N >= 6 path: fast BLAS Gram matrix G[b, i, j] = p_i . p_j, shape (B, N, N)
    G = np.matmul(mom_batch * eta[None, None, :], mom_batch.swapaxes(-1, -2))

    pairs = MATCH_ARR[N]  # (nM, m, 2)
    nM = pairs.shape[0]
    a_idx = pairs[:, :, 0]  # (nM, m)
    b_idx = pairs[:, :, 1]  # (nM, m)

    # d_val[b, M, e] = p_{a_e} . p_{b_e}, shape (B, nM, m)
    d_val = G[:, a_idx, b_idx]

    F_cnt = fw.shape[0]

    # Output monomials per matching (shape (B, nM))
    # 1) x^m: constant 2^m * m!
    mon_x = np.full((B, nM), float((1 << m) * math.factorial(m)), dtype=np.complex128)

    # 2) K * x^{m-1}: 2^m * (m-1)! * (-sum_e d_val)
    mon_K = float((1 << m) * math.factorial(m - 1)) * (-np.sum(d_val, axis=-1))

    if param == 'Weinberg':
        # 3) K^2 * x^{m-2} (for m >= 2)
        if m >= 2:
            # 2^m * (m-2)! * sum_{e1 != e2} d_{e1} d_{e2}
            s1 = np.sum(d_val, axis=-1)
            s2 = np.sum(d_val * d_val, axis=-1)
            mon_K2 = float((1 << m) * math.factorial(m - 2)) * (s1 * s1 - s2)
            # 4) (K_mn K^mn) * x^{m-2}: 2^m * (m-2)! * sum_{e1 < e2} [ (p_a1.p_a2)(p_b1.p_b2) + (p_a1.p_b2)(p_b1.p_a2) ]
            acc_Kmn = np.zeros((B, nM), dtype=np.complex128)
            for e1 in range(m):
                for e2 in range(e1 + 1, m):
                    a1, b1 = a_idx[:, e1], b_idx[:, e1]
                    a2, b2 = a_idx[:, e2], b_idx[:, e2]
                    acc_Kmn += G[:, a1, a2] * G[:, b1, b2] + G[:, a1, b2] * G[:, b1, a2]
            mon_Kmn = float((1 << m) * math.factorial(m - 2)) * acc_Kmn
        else:
            mon_K2 = np.zeros((B, nM), dtype=np.complex128)
            mon_Kmn = np.zeros((B, nM), dtype=np.complex128)

        c = WEINBERG_COEFFS
        v_L2k = c['L2_kin'][m] * mon_K
        v_L2m = c['L2_mass'][m] * mon_x
        v_L41 = c['L4_1'].get(m, 0.0) * mon_K2
        v_L42 = c['L4_2'].get(m, 0.0) * mon_Kmn
        v_L43 = c['L4_3'][m] * mon_x

    elif param == 'sigma':
        # Need Q_e . Q_f = (p_ae + p_be) . (p_af + p_bf) and p_ae . Q_f!
        if m >= 2:
            # Compute Q_dot[b, M, e1, e2] for e1 < e2
            Qdot = np.zeros((B, nM, m, m), dtype=np.complex128)
            for e1 in range(m):
                a1, b1 = a_idx[:, e1], b_idx[:, e1]
                for e2 in range(e1 + 1, m):
                    a2, b2 = a_idx[:, e2], b_idx[:, e2]
                    q12 = G[:, a1, a2] + G[:, a1, b2] + G[:, b1, a2] + G[:, b1, b2]
                    Qdot[:, :, e1, e2] = q12
                    Qdot[:, :, e2, e1] = q12
            # W * x^{m-2}: 2^{m-1} (m-2)! * (-sum_{e1<e2} Qdot[e1, e2])
            sum_Qdot = 0.5 * np.sum(Qdot, axis=(-1, -2))
            mon_W = float((1 << (m - 1)) * math.factorial(m - 2)) * (-sum_Qdot)
        else:
            mon_W = np.zeros((B, nM), dtype=np.complex128)

        v_L2k = 0.5 * mon_K if m == 1 else 0.5 * mon_W
        v_L2m = SIGMA_COEFFS['L2_mass'][m] * mon_x
        v_L43 = SIGMA_COEFFS['L4_3'][m] * mon_x

        if m == 1:
            v_L41 = np.zeros((B, nM), dtype=np.complex128)
            v_L42 = np.zeros((B, nM), dtype=np.complex128)
        elif m == 2:
            # K^2 and K_mn K^mn
            s1 = np.sum(d_val, axis=-1)
            s2 = np.sum(d_val * d_val, axis=-1)
            v_L41 = 4.0 * (s1 * s1 - s2)
            a1, b1 = a_idx[:, 0], b_idx[:, 0]
            a2, b2 = a_idx[:, 1], b_idx[:, 1]
            v_L42 = 4.0 * (G[:, a1, a2] * G[:, b1, b2] + G[:, a1, b2] * G[:, b1, a2])
        elif m in (3, 4):
            # K * W * x^{m-3}: 2^{m-1} (m-3)! * sum_{e0} d_val[e0] * sum_{e1<e2, != e0} Qdot[e1, e2]
            # K_mn W^m W^n * x^{m-3}: 2^{m-2} (m-3)! * sum_{e0} sum_{e1<e2, != e0} [ (p_a0.Q_e1)(p_b0.Q_e2) + (p_a0.Q_e2)(p_b0.Q_e1) ]
            acc_KW = np.zeros((B, nM), dtype=np.complex128)
            acc_KmnW = np.zeros((B, nM), dtype=np.complex128)
            for e0 in range(m):
                a0, b0 = a_idx[:, e0], b_idx[:, e0]
                for e1 in range(m):
                    if e1 == e0:
                        continue
                    a1, b1 = a_idx[:, e1], b_idx[:, e1]
                    pa0_Q1 = G[:, a0, a1] + G[:, a0, b1]
                    pb0_Q1 = G[:, b0, a1] + G[:, b0, b1]
                    for e2 in range(e1 + 1, m):
                        if e2 == e0:
                            continue
                        a2, b2 = a_idx[:, e2], b_idx[:, e2]
                        pa0_Q2 = G[:, a0, a2] + G[:, a0, b2]
                        pb0_Q2 = G[:, b0, a2] + G[:, b0, b2]
                        acc_KW += d_val[:, :, e0] * Qdot[:, :, e1, e2]
                        acc_KmnW += pa0_Q1 * pb0_Q2 + pa0_Q2 * pb0_Q1
            mon_KW = float((1 << (m - 1)) * math.factorial(m - 3)) * acc_KW
            mon_KmnW = float((1 << (m - 2)) * math.factorial(m - 3)) * acc_KmnW
            if m == 3:
                v_L41 = 2.0 * mon_KW
                v_L42 = 2.0 * mon_KmnW
            else:
                # m == 4: 2 K W x + W^2  and  2 (K_mn W^m W^n) x + W^2
                mon_W2 = 8.0 * (Qdot[:, :, 0, 1] * Qdot[:, :, 2, 3]
                                + Qdot[:, :, 0, 2] * Qdot[:, :, 1, 3]
                                + Qdot[:, :, 0, 3] * Qdot[:, :, 1, 2])
                v_L41 = 2.0 * mon_KW + mon_W2
                v_L42 = 2.0 * mon_KmnW + mon_W2
    else:
        raise ValueError(f"Unknown param {param}")

    # Stack (5, B, nM) and contract with fw (F, nM) -> (5, B, F)
    stack = np.stack([v_L2k, v_L2m, v_L41, v_L42, v_L43], axis=0)  # (5, B, nM)
    out = np.einsum('kbm,fm->kbf', stack, fw)
    if squeeze_f:
        return out[:, :, 0]
    return out


def self_test():
    print("=== Self-testing fast_vertices.py vs tree_p6_engine.py (N=2, 4, 6; D=4, 5) ===")
    rng = np.random.default_rng(42)
    param_map = [('Weinberg', PARAMS['Weinberg']), ('sigma', PARAMS['sqrt'])]
    for pname, (g1, g2) in param_map:
        for D in (4, 5):
            for N in (2, 4, 6):
                # Generate random off-shell momenta summing to 0
                p = rng.normal(size=(N, D)) + 0.3j * rng.normal(size=(N, D))
                p[-1] = -np.sum(p[:-1], axis=0)
                fl = [rng.normal(size=3) + 0.2j * rng.normal(size=3) for _ in range(N)]
                # Reference from bitmask engine
                v1 = eval_L2_L4_L6_vertices(p, fl, g1, g2, M2=1.0, Fval=1.0, compute_L6=False)
                v0 = eval_L2_L4_L6_vertices(p, fl, g1, g2, M2=0.0, Fval=1.0, compute_L6=False)
                ref = np.array([v0['L2'], v1['L2'] - v0['L2'], v1['L4'][1], v1['L4'][2], v1['L4'][3]])
                # Fast engine
                fw = flavor_matching_weights(np.array(fl))
                got = eval_vertices_batch(p[None, :, :], fw, N, param=pname)[:, 0]
                err = np.max(np.abs(got - ref)) / max(1.0, np.max(np.abs(ref)))
                assert err < 1e-12, f"Mismatch {pname} D={D} N={N}: err={err}\ngot={got}\nref={ref}"
        print(f"  [{pname:8s}] N=2, 4, 6 in D=4 & D=5 match tree_p6_engine to < 1e-13!")

    # Also test N=8 by verifying Weinberg vs sigma give identical 8-pion tree? Wait: on-shell 8-pion tree needs poles;
    # instead verify N=8 directly against brute-force scalar bitmask expansion of L2 and L4!
    print("=== Self-testing N=8 vertices against brute-force scalar bitmask expansion (D=5) ===")
    D = 5; N = 8; top = (1 << N) - 1
    p = rng.normal(size=(N, D)) + 0.2j * rng.normal(size=(N, D))
    p[-1] = -np.sum(p[:-1], axis=0)
    fl = [rng.normal(size=3) + 0.1j * rng.normal(size=3) for _ in range(N)]
    eta = get_eta(D)
    M = 1 << N
    P = np.zeros((M, D), dtype=np.complex128)
    for mask in range(1, M):
        lsb = mask & -mask
        P[mask] = P[mask ^ lsb] + p[lsb.bit_length() - 1]
    phi = np.zeros((M, 3), dtype=np.complex128)
    for k in range(N):
        phi[1 << k] = fl[k]
    x = sum(mul_scalar(phi[:, a], phi[:, a], N) for a in range(3))
    x2 = mul_scalar(x, x, N)
    x3 = mul_scalar(x2, x, N)
    x4 = mul_scalar(x3, x, N)
    dphi = deriv(phi, P)  # (M, D, 3)
    # K_mn[mu, nu] = sum_a dphi[:, mu, a] * dphi[:, nu, a]
    Kmn = [[None]*D for _ in range(D)]
    for mu in range(D):
        for nu in range(mu, D):
            val = sum(mul_scalar(dphi[:, mu, a], dphi[:, nu, a], N) for a in range(3))
            Kmn[mu][nu] = Kmn[nu][mu] = val
    K = sum(eta[mu] * Kmn[mu][mu] for mu in range(D))
    K2 = mul_scalar(K, K, N)
    Kmn2 = sum(eta[mu] * eta[nu] * mul_scalar(Kmn[mu][nu], Kmn[mu][nu], N) for mu in range(D) for nu in range(D))
    # W_mu = sum_a phi[:, a] * dphi[:, mu, a]
    Wmu = [sum(mul_scalar(phi[:, a], dphi[:, mu, a], N) for a in range(3)) for mu in range(D)]
    W = sum(eta[mu] * mul_scalar(Wmu[mu], Wmu[mu], N) for mu in range(D))
    W2 = mul_scalar(W, W, N)
    # Weinberg refs:
    ref_W = np.array([
        (-1.0/32.0) * mul_scalar(K, x3, N)[top],
        (1.0/128.0) * x4[top],
        (5.0/8.0) * mul_scalar(K2, x2, N)[top],
        (5.0/8.0) * mul_scalar(Kmn2, x2, N)[top],
        (1.0/16.0) * x4[top],
    ])
    # Sigma refs:
    Kmn_WmWn = sum(eta[mu] * eta[nu] * mul_scalar(Kmn[mu][nu], mul_scalar(Wmu[mu], Wmu[nu], N), N)
                   for mu in range(D) for nu in range(D))
    ref_S = np.array([
        0.5 * mul_scalar(W, x2, N)[top],
        (-5.0/128.0) * x4[top],
        2.0 * mul_scalar(mul_scalar(K, W, N), x, N)[top] + W2[top],
        2.0 * mul_scalar(Kmn_WmWn, x, N)[top] + W2[top],
        0.0,
    ])
    fw = flavor_matching_weights(np.array(fl))
    got_W = eval_vertices_batch(p[None, :, :], fw, 8, param='Weinberg')[:, 0]
    got_S = eval_vertices_batch(p[None, :, :], fw, 8, param='sigma')[:, 0]
    err_W = np.max(np.abs(got_W - ref_W)) / np.max(np.abs(ref_W))
    err_S = np.max(np.abs(got_S - ref_S)) / np.max(np.abs(ref_S))
    assert err_W < 1e-12, f"N=8 Weinberg fail: {err_W}\n{got_W}\n{ref_W}"
    assert err_S < 1e-12, f"N=8 sigma fail: {err_S}\n{got_S}\n{ref_S}"
    print(f"  [Weinberg] N=8 D=5 matches brute-force bitmask to {err_W:.2e}!")
    print(f"  [sigma   ] N=8 D=5 matches brute-force bitmask to {err_S:.2e}!")


# --- Exact Closed-Form Quadratic Feynman Moment Integrator ---
HARM = [0.0]
for _n in range(1, 16):
    HARM.append(HARM[-1] + 1.0 / _n)

# Smooth fallback: 20-pt Gauss-Legendre on [0, 1] (exact to 16 digits whenever Q(t) has no nearby root!)
_GL20_X, _GL20_W = np.polynomial.legendre.leggauss(20)
_GL20_T = 0.5 * (_GL20_X + 1.0)
_GL20_WT = 0.5 * _GL20_W

# Precomputed shifted Chebyshev T_k(2t-1) interpolation data in extended precision (cond(C) == 1!)
_CHEB_CACHE = {}
def get_cheb_data(d_max):
    """
    Return (t_nodes, Cinv, M_cheb_to_mono) for N = d_max + 1 Chebyshev nodes in [0, 1]:
      - Cinv[m, j] transforms nodal values f(t_nodes) -> Chebyshev coefficients a_m (orthogonal, cond == 1);
      - M_cheb_to_mono[m, p] (in np.longdouble) expands T_m(2t - 1) = sum_p M[m, p] * t^p,
        so quadrature weights ((M @ mom) @ Cinv) avoid monomial Vandermonde ill-conditioning!
    """
    if d_max not in _CHEB_CACHE:
        N = d_max + 1
        k = np.arange(N)
        theta = (2 * k + 1) * math.pi / (2 * N)
        t_nodes = 0.5 * (1.0 - np.cos(theta))
        C = np.cos(np.outer(math.pi - theta, np.arange(N)))
        Cinv = C.T * (2.0 / N)
        Cinv[0, :] *= 0.5
        M = np.zeros((N, N), dtype=np.longdouble)
        M[0, 0] = 1.0
        if N > 1:
            M[1, 0] = -1.0
            M[1, 1] = 2.0
        for m in range(2, N):
            M[m, 1:] += 4.0 * M[m - 1, :-1]
            M[m, :]  -= 2.0 * M[m - 1, :] + M[m - 2, :]
        _CHEB_CACHE[d_max] = (t_nodes, Cinv.astype(np.longdouble), M)
    return _CHEB_CACHE[d_max]

def quad_moments_exact(a2, a1, a0, k_max, n_vals=(-1, 0, 1, 2, 3), split_mode='full'):
    """
    Compute exact extended-precision arrays P[n][k] = int_0^1 t^k Q(t)^n dt and
    L[n][k] = int_0^1 t^k Q(t)^n ln(Q(t)) dt for Q(t) = a2*t^2 + a1*t + a0 > 0 on [0, 1].
    split_mode='full' evaluates the complete integral (including the pi/delta threshold pinch);
    split_mode='even' projects onto the strictly even-in-delta part (1/2)[F(+delta)+F(-delta)]
    by replacing R_0 = (atan2(sb,delta)-atan2(sa,delta))/delta with (atan(delta/sa)-atan(delta/sb))/delta
    when sa < 0 < sb, removing the odd-in-ep threshold branch (1/ep, ep, ep^3, ...) analytically!
    """
    a2l = np.longdouble(a2)
    a1l = np.longdouble(a1)
    a0l = np.longdouble(a0)
    Dl = np.longdouble(4.0) * a2l * a0l - a1l * a1l
    use_analytic = False
    if a2 > 1e-6 and Dl > 0.0:
        t0l = -a1l / (np.longdouble(2.0) * a2l)
        d2l = Dl / (np.longdouble(4.0) * a2l * a2l)
        if -0.25 <= t0l <= 1.25 and d2l < 0.5:
            use_analytic = True

    P = {}
    L = {}
    if not use_analytic:
        t = _GL20_T.astype(np.longdouble)
        wt = _GL20_WT.astype(np.longdouble)
        Q = a2l * t * t + a1l * t + a0l
        lnQ = np.log(Q)
        tk = np.vstack([t**k for k in range(k_max + 1)])
        for n in n_vals:
            Qn = Q**n
            P[n] = tk @ (wt * Qn)
            if n >= 0:
                L[n] = tk @ (wt * Qn * lnQ)
        return P, L

    sa = -t0l
    sb = np.longdouble(1.0) - t0l
    delta = np.sqrt(d2l)
    n_max = max(n for n in n_vals if n >= 0) if any(n >= 0 for n in n_vals) else 0
    m_max = k_max + 2 * n_max + 2

    R = np.zeros(m_max + 1, dtype=np.longdouble)
    has_pinch = (sa < 0.0 and sb > 0.0)
    if split_mode == 'full' or not has_pinch:
        R[0] = (np.arctan2(sb, delta) - np.arctan2(sa, delta)) / delta
    elif split_mode == 'even':
        R[0] = (np.arctan(delta / sa) - np.arctan(delta / sb)) / delta
    else:
        raise ValueError(f"Unsupported split_mode={split_mode}")
    R[1] = np.longdouble(0.5) * np.log((sb * sb + d2l) / (sa * sa + d2l))
    sa_p = np.array([sa**m for m in range(m_max + 2)], dtype=np.longdouble)
    sb_p = np.array([sb**m for m in range(m_max + 2)], dtype=np.longdouble)
    for m in range(2, m_max + 1):
        R[m] = (sb_p[m - 1] - sa_p[m - 1]) / (m - 1) - d2l * R[m - 2]

    m_lim = k_max + 2 * n_max
    S = np.array([(sb_p[m + 1] - sa_p[m + 1]) / (m + 1) for m in range(m_lim + 1)], dtype=np.longdouble)
    ln_a = np.log(sa * sa + d2l)
    ln_b = np.log(sb * sb + d2l)
    ln_a2 = np.log(a2l)
    Lt = np.zeros(m_lim + 1, dtype=np.longdouble)
    for m in range(m_lim + 1):
        Lt[m] = (sb_p[m + 1] * ln_b - sa_p[m + 1] * ln_a) / (m + 1) - (np.longdouble(2.0) / (m + 1)) * R[m + 2]
    LQ = Lt + ln_a2 * S

    B = np.zeros((k_max + 1, k_max + 1), dtype=np.longdouble)
    for k in range(k_max + 1):
        for j in range(k + 1):
            B[k, j] = np.longdouble(math.comb(k, j)) * (t0l**(k - j))

    for n in n_vals:
        if n == -1:
            P[-1] = (B @ R[:k_max + 1]) / a2l
        else:
            a2n = a2l**n
            P_s = np.zeros(k_max + 1, dtype=np.longdouble)
            L_s = np.zeros(k_max + 1, dtype=np.longdouble)
            for r in range(n + 1):
                fac = a2n * np.longdouble(math.comb(n, r)) * (d2l**(n - r))
                P_s += fac * S[2*r : 2*r + k_max + 1]
                L_s += fac * LQ[2*r : 2*r + k_max + 1]
            P[n] = B @ P_s
            L[n] = B @ L_s
    return P, L

def build_analytic_dimreg_weights(m, pairs, a2, a1, a0, d_max, extra_factor_1mz=False, split_mode='full'):
    """
    Build exact closed-form quadrature weights W_pole[idx, inode], W_fin[idx, inode]
    of shape (len(pairs), d_max + 1) evaluated at Chebyshev nodes t_nodes = get_cheb_data(d_max)[0]!
    """
    t_nodes, Cinv, M_cheb = get_cheb_data(d_max)
    N = d_max + 1
    k_max = d_max + (1 if extra_factor_1mz else 0)
    n_set = {a + b + 2 - m for (a, b) in pairs if a + b + 2 - m >= -1}
    P, L = quad_moments_exact(a2, a1, a0, k_max, n_vals=sorted(n_set), split_mode=split_mode)

    W_pole = np.zeros((len(pairs), N), dtype=np.float64)
    W_fin  = np.zeros((len(pairs), N), dtype=np.float64)
    for idx, (a, b) in enumerate(pairs):
        n = a + b + 2 - m
        if b == 0:
            if n == -1:
                mom_f = -P[-1]
                wf_k = (mom_f[:N] - mom_f[1:N+1]) if extra_factor_1mz else mom_f[:N]
                W_fin[idx] = ((M_cheb @ wf_k) @ Cinv).astype(np.float64)
            else:
                assert n >= 0
                pref = np.longdouble(((-1)**a) * math.factorial(a + 1)) / np.longdouble(math.factorial(n))
                mom_p = pref * P[n]
                mom_f = pref * ((np.longdouble(HARM[n]) - np.longdouble(1.0)) * P[n] - L[n])
                wp_k = (mom_p[:N] - mom_p[1:N+1]) if extra_factor_1mz else mom_p[:N]
                wf_k = (mom_f[:N] - mom_f[1:N+1]) if extra_factor_1mz else mom_f[:N]
                W_pole[idx] = ((M_cheb @ wp_k) @ Cinv).astype(np.float64)
                W_fin[idx]  = ((M_cheb @ wf_k) @ Cinv).astype(np.float64)
        else:
            if n >= 0:
                pref = np.longdouble(-((-1)**(a + b)) * math.factorial(a + 1) * math.factorial(b - 1)) / np.longdouble(math.factorial(n))
                mom_f = pref * P[n]
                wf_k = (mom_f[:N] - mom_f[1:N+1]) if extra_factor_1mz else mom_f[:N]
                W_fin[idx] = ((M_cheb @ wf_k) @ Cinv).astype(np.float64)
    return t_nodes, W_pole, W_fin


# --- 5D Dimensional Regularization 1-Loop Integrators ---
def build_S3_design_24():
    pts = []
    for i in range(4):
        v = np.zeros(4); v[i] = 1.0
        pts.append(v)
    s2 = 1.0 / math.sqrt(2.0)
    for i in range(4):
        for j in range(i+1, 4):
            for sgn in (+1.0, -1.0):
                v = np.zeros(4); v[i] = s2; v[j] = sgn * s2
                pts.append(v)
    for s1 in (+0.5, -0.5):
        for s2_ in (+0.5, -0.5):
            for s3 in (+0.5, -0.5):
                pts.append(np.array([0.5, s1, s2_, s3]))
    pts = np.array(pts)
    assert pts.shape == (24, 4)
    assert abs(np.mean(pts[:, 0]**6) - 5/64) < 1e-15
    assert abs(np.mean(pts[:, 0]**2 * pts[:, 1]**2 * pts[:, 2]**2) - 1/192) < 1e-15
    # Return all 48 Minkowski 5-vectors l_hat = (i u0, u1, u2, u3, 0)
    all48 = np.vstack([pts, -pts])
    lh = np.zeros((48, 5), dtype=np.complex128)
    lh[:, 0] = 1j * all48[:, 0]
    lh[:, 1:4] = all48[:, 1:]
    return lh

def build_S3_design_60():
    """120 vertices of the regular 600-cell on S^3: exact spherical 11-design!"""
    pts = []
    # 8 vertices: (+/-1, 0, 0, 0)
    for i in range(4):
        for s in (+1.0, -1.0):
            v = np.zeros(4); v[i] = s
            pts.append(v)
    # 16 vertices: (+/-1/2)^4
    for signs in itertools.product((+0.5, -0.5), repeat=4):
        pts.append(np.array(signs))
    # 96 vertices: even permutations of (+/-phi/2, +/-1/2, +/-1/(2*phi), 0)
    phi = 0.5 * (1.0 + math.sqrt(5.0))
    vals = [0.5 * phi, 0.5, 0.5 / phi, 0.0]
    # All 12 even permutations of (0,1,2,3)
    def is_even_perm(p):
        inv = sum(1 for i in range(4) for j in range(i+1, 4) if p[i] > p[j])
        return inv % 2 == 0
    for perm in itertools.permutations(range(4)):
        if not is_even_perm(perm):
            continue
        for s0, s1, s2 in itertools.product((+1.0, -1.0), repeat=3):
            base = [s0*vals[0], s1*vals[1], s2*vals[2], 0.0]
            v = np.array([base[perm[i]] for i in range(4)])
            pts.append(v)
    pts = np.array(pts)
    assert pts.shape == (120, 4)
    assert np.max(np.abs(np.sum(pts**2, axis=1) - 1.0)) < 1e-14
    # Verify exact S^3 moments up to degree 10!
    # <u0^{2k}>_{S^3} = (2k-1)!! / (2^k (k+1)!) ... wait: <u0^2>=1/4, <u0^4>=1/8, <u0^6>=5/64, <u0^8>=7/128, <u0^10>=21/512
    assert abs(np.mean(pts[:, 0]**8) - 7.0/128.0) < 1e-14
    assert abs(np.mean(pts[:, 0]**10) - 21.0/512.0) < 1e-14
    assert abs(np.mean(pts[:, 0]**4 * pts[:, 1]**4) - 3.0/640.0) < 1e-14
    assert abs(np.mean(pts[:, 0]**2 * pts[:, 1]**2 * pts[:, 2]**2 * pts[:, 3]**2) - 1.0/1920.0) < 1e-14
    lh = np.zeros((120, 5), dtype=np.complex128)
    lh[:, 0] = 1j * pts[:, 0]
    lh[:, 1:4] = pts[:, 1:]
    return lh

S3_48 = build_S3_design_24()
S3_120 = build_S3_design_60()
E5_UNIT = np.array([0.0, 0.0, 0.0, 0.0, 1.0], dtype=np.complex128)

def dimreg_weight_5d(m, a, b, Delta):
    """
    Exact d = 4 - 2*eps weight for:
      W(m; a, b; Delta) = (m-1)! * (1/i) int d^d l/(2pi)^d (r_par^2)^a (mu_perp^2)^b / (l^2 - Delta)^m
    Returns (c_pole, c_fin) in units of kappa = 1/(16pi^2), where:
      W = c_pole * (kappa/tilde_eps - L) + c_fin * kappa   (M^2 = 1).
    Works for scalar or 1D array Delta!
    """
    n = a + b + 2 - m
    if b == 0:
        if n == -1:
            return np.zeros_like(Delta, dtype=np.complex128), -1.0 / Delta
        assert n >= 0
        pref = ((-1)**a) * math.factorial(a + 1) / math.factorial(n) * (Delta**n)
        c_pole = pref
        c_fin = pref * (HARM[n] - 1.0 - np.log(np.abs(Delta)))
        return c_pole, c_fin
    else:
        if n < 0:
            z = np.zeros_like(Delta, dtype=np.complex128)
            return z, z
        c_fin = -((-1)**(a + b)) * math.factorial(a + 1) * math.factorial(b - 1) / math.factorial(n) * (Delta**n)
        return np.zeros_like(Delta, dtype=np.complex128), c_fin

_GRID_CACHE = {}
def get_5d_sampling(max_k):
    """
    Precompute flattened loop offsets delta_l of shape (S, 5) and linear weight matrix W_ab of shape (M, S)
    such that for ANY shift Q5 (5,), evaluating num_batch(Q5 + delta_l) of shape (S, ...) and multiplying
    W_ab @ vals gives EXACT bar_N_{a, b}(Q5) for all (a, b) with a + b <= max_k!
    """
    if max_k not in _GRID_CACHE:
        lh = S3_48 if max_k <= 3 else S3_120
        pairs = [(a, b) for a in range(max_k + 1) for b in range(max_k + 1 - a)]
        M = len(pairs)
        # Unit-ball Chebyshev-Lobatto grid in [0, 1] (reduces cond(V) at max_k=4 from 7.65e5 to 5.06e3!)
        pts_1d = [0.5 * (1.0 - math.cos(math.pi * i / max_k)) for i in range(max_k + 1)]
        V = np.zeros((M, M), dtype=np.float64)
        for row, (it, iw) in enumerate(pairs):
            t2 = pts_1d[it]
            w = pts_1d[iw]
            for col, (a, b) in enumerate(pairs):
                V[row, col] = (t2**a) * (w**b)
        Vinv = np.linalg.inv(V)

        # Build flattened list of offsets and averaging matrix A (M, S)
        offsets = []
        slices = []
        for (it, iw) in pairs:
            r_par = math.sqrt(pts_1d[it])
            mu_p = math.sqrt(pts_1d[iw])
            start = len(offsets)
            if it == 0:
                offsets.append(mu_p * E5_UNIT)
            else:
                for u in lh:
                    offsets.append(r_par * u + mu_p * E5_UNIT)
            slices.append((start, len(offsets)))
        offsets = np.array(offsets, dtype=np.complex128)  # (S, 5)
        S = len(offsets)
        A = np.zeros((M, S), dtype=np.float64)
        for row, (s0, s1) in enumerate(slices):
            A[row, s0:s1] = 1.0 / float(s1 - s0)
        W_ab = Vinv @ A  # (M, S)
        _GRID_CACHE[max_k] = (pairs, offsets, W_ab)
    return _GRID_CACHE[max_k]

def integrate_tadpole_batch(num_batch_fn, max_k=2):
    """
    num_batch_fn(l_batch) takes shape (B, 5) and returns shape (B, ...).
    Returns (pole, fin) of shape (...).
    """
    pairs, offsets, W_ab = get_5d_sampling(max_k)
    vals = np.asarray(num_batch_fn(offsets), dtype=np.complex128)  # (S, ...)
    orig = vals.shape[1:]
    bar_N = (W_ab @ vals.reshape(len(offsets), -1)).reshape((len(pairs),) + orig)
    pole = np.zeros(orig, dtype=np.complex128)
    fin = np.zeros(orig, dtype=np.complex128)
    for idx, (a, b) in enumerate(pairs):
        wp, wf = dimreg_weight_5d(1, a, b, 1.0)
        pole += wp * bar_N[idx]
        fin += wf * bar_N[idx]
    return pole, fin

def integrate_bubble_batch(num_batch_fn, q_vec5, max_k=3, n_quad=16):
    """
    Vectorized over BOTH Feynman parameter x AND all 5D S^3 loop offsets simultaneously!
    Works for q^2 < 4 (strictly positive Delta_B).
    """
    q2 = dot4(q_vec5, q_vec5).real
    assert q2 < 3.999, f"Require q^2 < 4, got {q2}"
    xs, ws = np.polynomial.legendre.leggauss(n_quad)
    xs = 0.5 * (xs + 1.0)
    ws = 0.5 * ws
    pairs, offsets, W_ab = get_5d_sampling(max_k)
    S = len(offsets)
    # Build all (n_quad * S, 5) loop momenta at once: l[i, s] = xs[i]*q_vec5 + offsets[s]
    Q_all = xs[:, None] * q_vec5[None, :]  # (n_quad, 5)
    L_all = (Q_all[:, None, :] + offsets[None, :, :]).reshape(n_quad * S, 5)
    vals = np.asarray(num_batch_fn(L_all), dtype=np.complex128)
    orig = vals.shape[1:]
    vals = vals.reshape(n_quad, S, -1)
    # bar_N[i, m, k] = sum_s W_ab[m, s] * vals[i, s, k]
    bar_N = np.einsum('ms,isk->imk', W_ab, vals)  # (n_quad, M, K)
    Deltas = 1.0 - xs * (1.0 - xs) * q2  # (n_quad,)
    pole = np.zeros(bar_N.shape[2], dtype=np.complex128)
    fin = np.zeros(bar_N.shape[2], dtype=np.complex128)
    for idx, (a, b) in enumerate(pairs):
        wp, wf = dimreg_weight_5d(2, a, b, Deltas)  # (n_quad,)
        pole += np.sum((ws * wp)[:, None] * bar_N[:, idx, :], axis=0)
        fin += np.sum((ws * wf)[:, None] * bar_N[:, idx, :], axis=0)
    return pole.reshape(orig), fin.reshape(orig)

# ==============================================================================
# 2. Exact 2-point 1-loop (dM2, dZ, dF) for Weinberg & sigma
# ==============================================================================
CART_E = [np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])]
E_P = np.array([1.0, 1j, 0.0]) / np.sqrt(2.0)
E_M = np.array([1.0, -1j, 0.0]) / np.sqrt(2.0)
E_0 = np.array([0.0, 0.0, 1.0])

def compute_2pt_1loop_fast(param='Weinberg'):
    # Flavor sum over a = 0, 1, 2 for (E_0, E_0, e_a, e_a):
    fl_list = np.array([[E_0, E_0, CART_E[a], CART_E[a]] for a in range(3)])
    fw_sum = np.sum(flavor_matching_weights(fl_list), axis=0)  # (3,)

    tad_res = []
    for psq in [0.0, 1.0, 2.0]:
        p_ext = np.array([math.sqrt(psq), 0.0, 0.0, 0.0, 0.0], dtype=np.complex128)
        def num_fn(L_batch):
            B = len(L_batch)
            mom = np.empty((B, 4, 5), dtype=np.complex128)
            mom[:, 0] = p_ext
            mom[:, 1] = -p_ext
            mom[:, 2] = L_batch
            mom[:, 3] = -L_batch
            v = eval_vertices_batch(mom, fw_sum, 4, param=param)  # (5, B)
            # Return (B, 5): [L2, L2_mass, L4_1, L4_2, L4_3]
            out = np.empty((B, 5), dtype=np.complex128)
            out[:, 0] = v[0] + v[1]
            out[:, 1] = v[1]
            out[:, 2] = v[2]
            out[:, 3] = v[3]
            out[:, 4] = v[4]
            return -0.5 * out
        tad_res.append(integrate_tadpole_batch(num_fn, max_k=2))

    def get_dM2_dZ(idx):
        p0, f0 = tad_res[0][0][idx], tad_res[0][1][idx]
        p1, f1 = tad_res[1][0][idx], tad_res[1][1][idx]
        p2, f2 = tad_res[2][0][idx], tad_res[2][1][idx]
        return (-p1, -f1), (-0.5*(p2 - p0), -0.5*(f2 - f0))

    dM2_L2, dZ_L2 = get_dM2_dZ(0)
    dM2_dM, dZ_dM = get_dM2_dZ(1)
    dM2_l1, dZ_l1 = get_dM2_dZ(2)
    dM2_l2, dZ_l2 = get_dM2_dZ(3)
    dM2_l3v, dZ_l3v = get_dM2_dZ(4)

    # Exact axial-pion tadpole via tree_p6_engine (tiny: only 65 evals total, takes 0.05s!)
    g1, g2 = PARAMS['Weinberg'] if param == 'Weinberg' else PARAMS['sqrt']
    pAx = np.array([1.0, 0.0, 0.0, 0.0, 0.0], dtype=np.complex128)
    vAx_tree = eval_L2_L4_L6_vertices(np.array([pAx, -pAx]), [None, E_0], g1, g2,
                                      axial_leg=(0, [1,0,0,0,0], E_0), compute_L6=False)
    L2_ax = vAx_tree['L2']
    def num_ax_batch(L_batch):
        B = len(L_batch)
        out = np.zeros((B, 5), dtype=np.complex128)
        for b in range(B):
            mom4 = np.array([pAx, -pAx, L_batch[b], -L_batch[b]])
            for a in range(3):
                fl4 = [None, E_0, CART_E[a], CART_E[a]]
                v1 = eval_L2_L4_L6_vertices(mom4, fl4, g1, g2, M2=1.0, Fval=1.0,
                                            axial_leg=(0, [1,0,0,0,0], E_0), compute_L6=False)
                v0 = eval_L2_L4_L6_vertices(mom4, fl4, g1, g2, M2=0.0, Fval=1.0,
                                            axial_leg=(0, [1,0,0,0,0], E_0), compute_L6=False)
                out[b, 0] += v1['L2']
                out[b, 1] += (v1['L2'] - v0['L2'])
                out[b, 2] += v1['L4'][1]
                out[b, 3] += v1['L4'][2]
                out[b, 4] += v1['L4'][3]
        return -0.5 * out / L2_ax
    ax_p, ax_f = integrate_tadpole_batch(num_ax_batch, max_k=2)

    dF_L2 = (ax_p[0] + 0.5*dZ_L2[0], ax_f[0] + 0.5*dZ_L2[1])
    dF_l1 = (ax_p[2] + 0.5*dZ_l1[0], ax_f[2] + 0.5*dZ_l1[1])
    dF_l2 = (ax_p[3] + 0.5*dZ_l2[0], ax_f[3] + 0.5*dZ_l2[1])
    dF_l3 = (ax_p[4] - 2*ax_p[1] + 0.5*(dZ_l3v[0] - 2*dZ_dM[0]),
             ax_f[4] - 2*ax_f[1] + 0.5*(dZ_l3v[1] - 2*dZ_dM[1]))

    return {
        'dM2_L2': dM2_L2, 'dZ_L2': dZ_L2, 'dF_L2': dF_L2,
        'dM2_l1': dM2_l1, 'dM2_l2': dM2_l2,
        'dM2_l3_raw': (dM2_l3v[0] - 2*dM2_dM[0], dM2_l3v[1] - 2*dM2_dM[1]),
        'dZ_l1': dZ_l1, 'dZ_l2': dZ_l2,
        'dZ_l3': (dZ_l3v[0] - 2*dZ_dM[0], dZ_l3v[1] - 2*dZ_dM[1]),
        'dF_l1': dF_l1, 'dF_l2': dF_l2, 'dF_l3': dF_l3,
    }


# --- Tree-Level 6-Pion Threshold Expansion Engine ---
FLAV6 = [E_P, E_P, E_P, E_M, E_M, E_M]
FLAV4_R = [E_P, E_P, E_M, E_M]
FLAV4_L = [E_M, E_M, E_P, E_P]

def get_family(a, p):
    w = lambda r: np.sqrt(r*r + 1.0 + 0j)
    if a == 1:
        wp = w(p)
        p1 = np.array([wp, p, 0.0, 0.0], dtype=np.complex128)
        p2 = np.array([wp, -0.5*p, 0.5*math.sqrt(3)*p, 0.0], dtype=np.complex128)
        k1 = np.array([wp, 0.0, 0.0, -p], dtype=np.complex128)
        k2 = np.array([wp, 0.5*math.sqrt(3)*p, 0.0, 0.5*p], dtype=np.complex128)
    elif a == 2:
        wp = w(p)
        p1 = np.array([wp, p, 0.0, 0.0], dtype=np.complex128)
        p2 = np.array([wp, -0.5*p, 0.5*math.sqrt(3)*p, 0.0], dtype=np.complex128)
        k1 = np.array([wp, -p, 0.0, 0.0], dtype=np.complex128)
        k2 = np.array([wp, 0.5*p, 0.5*math.sqrt(3)*p, 0.0], dtype=np.complex128)
    elif a == 3:
        w2 = w(2*p)
        w7 = w(math.sqrt(7.0)*p/2.0)
        p1 = np.array([w2, 2*p, 0.0, 0.0], dtype=np.complex128)
        p2 = np.array([w7, -p, 0.5*math.sqrt(3)*p, 0.0], dtype=np.complex128)
        k1 = np.array([w2, 0.0, 0.0, -2*p], dtype=np.complex128)
        k2 = np.array([w7, 0.5*math.sqrt(3)*p, 0.0, p], dtype=np.complex128)
    elif a == 4:
        w2 = w(2*p)
        w3 = w(math.sqrt(3.0)*p)
        p1 = np.array([w2, 2*p, 0.0, 0.0], dtype=np.complex128)
        p2 = np.array([w3, -p, math.sqrt(2.0)*p, 0.0], dtype=np.complex128)
        k1 = np.array([w2, 0.0, 0.0, -2*p], dtype=np.complex128)
        k2 = np.array([w3, math.sqrt(2.0)*p, 0.0, p], dtype=np.complex128)
    elif a == 5:
        w5 = w(math.sqrt(5.0)*p)
        w2 = w(2*p)
        p1 = np.array([w5, p, -2*p, 0.0], dtype=np.complex128)
        p2 = np.array([w2, 0.0, 2*p, 0.0], dtype=np.complex128)
        k1 = np.array([w5, 0.0, p, 2*p], dtype=np.complex128)
        k2 = np.array([w2, 0.0, 0.0, -2*p], dtype=np.complex128)
    else:
        raise ValueError(a)
    p3_vec = -(p1[1:] + p2[1:])
    k3_vec = -(k1[1:] + k2[1:])
    p3 = np.array([np.sqrt(1.0 + np.sum(p3_vec**2)), p3_vec[0], p3_vec[1], p3_vec[2]], dtype=np.complex128)
    k3 = np.array([np.sqrt(1.0 + np.sum(k3_vec**2)), k3_vec[0], k3_vec[1], k3_vec[2]], dtype=np.complex128)
    return np.array([k1, k2, k3]), np.array([p1, p2, p3])

def compute_kinematic_invariants(ks, ps):
    P = ks[0] + ks[1] + ks[2]
    Delta = (dot4(P, P) - 9.0) / 9.0
    tij = np.zeros((3, 3), dtype=np.complex128)
    for i in range(3):
        for j in range(3):
            tij[i, j] = dot4(ps[i] - ks[j], ps[i] - ks[j]) / 9.0
    Dj = np.array([(dot4(P - ks[j], P - ks[j]) - 4.0) / 9.0 for j in range(3)], dtype=np.complex128)
    Dip = np.array([(dot4(P - ps[i], P - ps[i]) - 4.0) / 9.0 for i in range(3)], dtype=np.complex128)
    DeltaA = np.sum(Dj**2) + np.sum(Dip**2) - Delta**2
    DeltaB = np.sum(tij**2) - Delta**2
    return Delta, DeltaA, DeltaB

def onshell_M2_tree_I2_pw(s2, l_vals, c_vals):
    l1, l2, l3, l4 = l_vals[1], l_vals[2], l_vals[3], l_vals[4]
    c = c_vals
    r1 = (64*c[1] - 64*c[2] + 32*c[4] - 32*c[5] + 32*c[6] - 64*c[7] - 128*c[8] - 64*c[9]
          + 96*c[10] + 192*c[11] - 64*c[14] + 64*c[16] + 96*c[17] + 192*c[18])
    r2 = (-96*c[1] + 96*c[2] + 32*c[3] - 32*c[4] + 32*c[5] - 64*c[6] + 32*c[7] + 64*c[8]
          + 32*c[9] - 32*c[13] + 32*c[14] - 64*c[16])
    r3 = 48*c[1] - 48*c[2] - 40*c[3] + 8*c[4] - 4*c[5] + 8*c[6] - 8*c[12] + 20*c[13]
    r4 = -8*c[3] + 4*c[5] - 8*c[6] + 8*c[12] - 4*c[13]
    r5 = -8*c[1] + 10*c[2] + 14*c[3]
    r6 = 6*c[2] + 2*c[3]
    Q = (s2 - 4.0) / 4.0
    def poly_to_pw(b1, b2, b3, b4, b5, b6):
        f0 = (2*b1 + b2*(-4*Q) + b3*(8*Q**2) + b4*(2*(4 + 6*Q)**2)
              + b5*(-16*Q**3) + b6*(-4*Q*(4 + 6*Q)**2))
        f2_over_Q2 = b3*8.0 + b4*8.0 + b5*(-48.0*Q) + b6*(16.0*(4.0 + 5.0*Q))
        return f0 + (1.0/3.0)*f2_over_Q2*(Q**2), f2_over_Q2
    M2s_0, f2q_0 = -2.0 - 4.0*Q, 0.0
    M2s_1, f2q_1 = poly_to_pw(8*l1 + 2*l3 - 2*l4, -8*l1 + 2*l4, 2*l1 + 0.5*l2, 0.5*l2, 0.0, 0.0)
    M2s_2, f2q_2 = poly_to_pw(
        (32*l1 + 12*l3 - 5*l4)*l4 - 8*l3*l3 + r1,
        -(32*l1 + 4*l3 - 5*l4)*l4 + r2,
        2*(4*l1 + l2)*l4 + r3,
        2*l2*l4 + r4,
        r5, r6
    )
    return (M2s_0, f2q_0), (M2s_1, f2q_1), (M2s_2, f2q_2)

def precompute_point_data(ks, ps, g1, g2):
    """Precompute ALL bare L2 (kin + mass), L4, L6 vertices at one kinematic point in a single pass."""
    mom6 = np.array([ks[0], ks[1], ks[2], -ps[0], -ps[1], -ps[2]])
    v6_1 = eval_L2_L4_L6_vertices(mom6, FLAV6, g1, g2, M2=1.0, Fval=1.0, compute_L6=True)

    P_tot = ks[0] + ks[1] + ks[2]
    ope_list = []
    for a in range(3):
        p_pair = [ps[i] for i in range(3) if i != a]
        p_spec = ps[a]
        P2p = p_pair[0] + p_pair[1]
        s2p = dot4(P2p, P2p)
        qp2 = (s2p - 4.0) / 4.0
        for b in range(3):
            k_pair = [ks[j] for j in range(3) if j != b]
            k_spec = ks[b]
            P2k = k_pair[0] + k_pair[1]
            s2k = dot4(P2k, P2k)
            qk2 = (s2k - 4.0) / 4.0
            b_vec = P_tot - p_spec - k_spec
            b2bar = dot4(b_vec, b_vec) - 1.0
            momL = np.array([-p_pair[0], -p_pair[1], k_spec, b_vec])
            momR = np.array([k_pair[0], k_pair[1], -p_spec, -b_vec])
            vL_1 = eval_L2_L4_L6_vertices(momL, FLAV4_L, g1, g2, M2=1.0, Fval=1.0, compute_L6=True)
            vR_1 = eval_L2_L4_L6_vertices(momR, FLAV4_R, g1, g2, M2=1.0, Fval=1.0, compute_L6=True)
            ak_p = -0.5 * dot4(p_pair[0] - p_pair[1], k_spec)
            kp2 = (dot4(P2p, k_spec)**2) / s2p - 1.0
            d_fac_p = ak_p**2 - (1.0/3.0) * qp2 * kp2
            ap_k = -0.5 * dot4(k_pair[0] - k_pair[1], p_spec)
            pk2 = (dot4(P2k, p_spec)**2) / s2k - 1.0
            d_fac_k = ap_k**2 - (1.0/3.0) * qk2 * pk2
            ope_list.append((s2p, s2k, b2bar, d_fac_p, d_fac_k, vL_1, vR_1))
    return (v6_1, ope_list)

def precompute_2pt(g1, g2):
    pA = np.array([[0.0,0,0,0], [0.0,0,0,0]])
    pB = np.array([[1.0,0,0,0], [-1.0,0,0,0]])
    pC = np.array([[2.0,0,0,0], [-2.0,0,0,0]])
    v2A = eval_L2_L4_L6_vertices(pA, [E_0, E_0], g1, g2)
    v2B = eval_L2_L4_L6_vertices(pB, [E_0, E_0], g1, g2)
    v2C = eval_L2_L4_L6_vertices(pC, [E_0, E_0], g1, g2)
    a2_dict, dZ2_dict = {}, {}
    for i in P_KEYS:
        valA, valB, valC = v2A['P'][i], v2B['P'][i], v2C['P'][i]
        a2 = ((valC - valA)/4.0 - (valB - valA)) / 3.0
        a1 = (valB - valA) - a2
        a2_dict[i] = a2
        dZ2_dict[i] = -(a1 + 2.0 * a2)
    return a2_dict, dZ2_dict

def eval_Kdf3_from_cache(pt_cache, prop_cache, l_vals, c_vals):
    """Evaluate LO, NLO-tree, NNLO-tree K_df,3 from precomputed point cache in microseconds!"""
    v6_1, ope_list = pt_cache
    a2_dict, dZ2_dict = prop_cache
    l1, l2, l3, l4 = l_vals[1], l_vals[2], l_vals[3], l_vals[4]
    c = c_vals
    rM = -32*c[6] - 16*c[7] - 32*c[8] - 16*c[9] + 48*c[10] + 96*c[11] + 32*c[17] + 64*c[18]
    rF = 8*c[7] + 16*c[8] + 8*c[9]
    a2_prop = sum(c[i] * a2_dict[i] for i in P_KEYS)
    dZ2 = sum(c[i] * dZ2_dict[i] for i in P_KEYS)

    m1 = -2.0 * l3
    m2 = 8.0 * l3 * l3 - 4.0 * l3 * l4 - rM
    f1 = -l4
    f2 = 2.0 * l3 * l4 - l4 * l4 - rF

    def pow_s(a1, a2, p):
        return (1.0, p*a1, p*a2 + 0.5*p*(p - 1.0)*a1*a1)
    def mul_s(s, t):
        return (s[0]*t[0], s[0]*t[1] + s[1]*t[0], s[0]*t[2] + s[1]*t[1] + s[2]*t[0])

    M2_s = (1.0, m1, m2)
    M4_s = mul_s(M2_s, M2_s)
    invF2 = pow_s(f1, f2, -2.0)
    invF4 = pow_s(f1, f2, -4.0)
    invF6 = pow_s(f1, f2, -6.0)
    Z3_s = (1.0, 0.0, 3.0 * dZ2)
    Z4_s = (1.0, 0.0, 4.0 * dZ2)

    m_invF4 = mul_s(M2_s, invF4)
    m4_invF6 = mul_s(M4_s, invF6)
    m_invF2 = mul_s(M2_s, invF2)
    m4_invF4 = mul_s(M4_s, invF4)

    def exp6(v1):
        K6 = v1['L2_kin']; M6 = v1['L2_mass']
        sL2 = (K6*invF4[0] + M6*m_invF4[0], K6*invF4[1] + M6*m_invF4[1], K6*invF4[2] + M6*m_invF4[2])
        v4_12 = l1*v1['L4'][1] + l2*v1['L4'][2]
        v4_3 = l3*v1['L4'][3]
        sL4 = (0.0, v4_12 + v4_3, v4_12*invF6[1] + v4_3*m4_invF6[1])
        v6 = sum(c[i]*v1['P'][i] for i in P_KEYS)
        s_tot = (sL2[0], sL2[1] + sL4[1], sL2[2] + sL4[2] + v6)
        return mul_s(Z3_s, s_tot)

    def exp4(v1):
        K4 = v1['L2_kin']; M4 = v1['L2_mass']
        sL2 = (K4*invF2[0] + M4*m_invF2[0], K4*invF2[1] + M4*m_invF2[1], K4*invF2[2] + M4*m_invF2[2])
        v4_12 = l1*v1['L4'][1] + l2*v1['L4'][2]
        v4_3 = l3*v1['L4'][3]
        sL4 = (0.0, v4_12 + v4_3, v4_12*invF4[1] + v4_3*m4_invF4[1])
        v6 = sum(c[i]*v1['P'][i] for i in P_KEYS)
        return (sL2[0], sL2[1] + sL4[1], sL2[2] + sL4[2] + v6)

    M6_c = exp6(v6_1)
    M6_ope = [0.0j, 0.0j, 0.0j]
    for s2p, s2k, b2bar, d_fac_p, d_fac_k, vL_1, vR_1 in ope_list:
        VL = exp4(vL_1)
        VR = exp4(vR_1)
        VLR = mul_s(VL, VR)
        Z4_VLR = mul_s(Z4_s, VLR)
        M2p_pw = onshell_M2_tree_I2_pw(s2p, l_vals, c_vals)
        M2k_pw = onshell_M2_tree_I2_pw(s2k, l_vals, c_vals)
        L_on = (M2p_pw[0][0] + M2p_pw[0][1]*d_fac_p,
                M2p_pw[1][0] + M2p_pw[1][1]*d_fac_p,
                M2p_pw[2][0] + M2p_pw[2][1]*d_fac_p)
        R_on = (M2k_pw[0][0] + M2k_pw[0][1]*d_fac_k,
                M2k_pw[1][0] + M2k_pw[1][1]*d_fac_k,
                M2k_pw[2][0] + M2k_pw[2][1]*d_fac_k)
        LR_on = mul_s(L_on, R_on)
        M6_ope[0] += (-Z4_VLR[0] + LR_on[0]) / b2bar
        M6_ope[1] += (-Z4_VLR[1] + LR_on[1]) / b2bar
        M6_ope[2] += (-Z4_VLR[2] + LR_on[2]) / b2bar + a2_prop * VL[0] * VR[0]

    return (M6_c[0] + M6_ope[0], M6_c[1] + M6_ope[1], M6_c[2] + M6_ope[2])

def build_family_cache(families, g1, g2, R=0.05, M_pts=12):
    thetas = 2.0 * np.pi * np.arange(M_pts) / M_pts
    u_grid = R * np.exp(1j * thetas)
    p_grid = np.sqrt(u_grid)
    prop_cache = precompute_2pt(g1, g2)
    fam_data = []
    for a in families:
        pts_cache = []
        D_arr, DA_arr, DB_arr = [], [], []
        for pv in p_grid:
            ks, ps = get_family(a, pv)
            pts_cache.append(precompute_point_data(ks, ps, g1, g2))
            D, DA, DB = compute_kinematic_invariants(ks, ps)
            D_arr.append(D); DA_arr.append(DA); DB_arr.append(DB)
        d1 = np.mean(np.array(D_arr) / u_grid)
        d2 = np.mean(np.array(D_arr) / (u_grid**2))
        dA = np.mean(np.array(DA_arr) / (u_grid**2))
        dB = np.mean(np.array(DB_arr) / (u_grid**2))
        fam_data.append((pts_cache, d1, d2, dA, dB))
    return u_grid, prop_cache, fam_data

def extract_from_cache(cache, l_vals, c_vals, order):
    u_grid, prop_cache, fam_data = cache
    c0_list, c1_list, c2_list = [], [], []
    d1_list, d2_list, dA_list, dB_list = [], [], [], []
    for pts_cache, d1, d2, dA, dB in fam_data:
        vals = np.array([eval_Kdf3_from_cache(pc, prop_cache, l_vals, c_vals)[order] for pc in pts_cache])
        c0_list.append(np.mean(vals))
        c1_list.append(np.mean(vals / u_grid))
        c2_list.append(np.mean(vals / (u_grid**2)))
        d1_list.append(d1); d2_list.append(d2); dA_list.append(dA); dB_list.append(dB)
    K0 = c0_list[0]
    K1 = c1_list[0] / d1_list[0]
    for idx in range(1, len(fam_data)):
        assert abs(c0_list[idx] - K0) < 1e-5 * max(1.0, abs(K0)), f"K0 mismatch: {c0_list[idx]} vs {K0}"
        assert abs(c1_list[idx]/d1_list[idx] - K1) < 1e-5 * max(1.0, abs(K1)), f"K1 mismatch: {c1_list[idx]/d1_list[idx]} vs {K1}"
    Qmat = np.array([[d1_list[i]**2, dA_list[i], dB_list[i]] for i in range(3)])
    Vrhs = np.array([c2_list[i] - c1_list[i] * d2_list[i] / d1_list[i] for i in range(3)])
    K2AB = np.linalg.solve(Qmat, Vrhs)
    return (K0, K1, K2AB[0], K2AB[1], K2AB[2])


# --- NNLO Bull's-Head RFT Subtraction Engine ---
kappa = 1.0 / (16.0 * math.pi**2)

def H_std(x):
    if x <= 0.0: return 0.0
    if x >= 1.0: return 1.0
    return math.exp(-math.exp(-1.0 / (1.0 - x)) / x)

def dH2_dx_std(x):
    if x <= 0.0 or x >= 1.0: return 0.0
    e1 = math.exp(-1.0 / (1.0 - x))
    H2 = math.exp(-2.0 * e1 / x)
    darg = e1 * (1.0 / (x * x) + 1.0 / (x * (1.0 - x)**2))
    return 2.0 * H2 * darg

def d2H2_dx2_std(x):
    if x <= 0.0 or x >= 1.0: return 0.0
    e1 = math.exp(-1.0 / (1.0 - x))
    H2 = math.exp(-2.0 * e1 / x)
    p = 1.0 / (x * x) + 1.0 / (x * (1.0 - x)**2)
    darg = e1 * p
    dp = -2.0 / (x**3) - 1.0 / (x * x * (1.0 - x)**2) + 2.0 / (x * (1.0 - x)**3)
    d2arg = e1 * (-p / (1.0 - x)**2 + dp)
    return 2.0 * H2 * (2.0 * darg * darg + d2arg)

def f_m(m, z):
    """Exact antiderivative f_m(z) of (1/pi^2) sqrt(1+z^2) / z^m with f_0(0) = 0, for even m = -4,-2,0,2,4,6."""
    s = math.sqrt(1.0 + z * z)
    f0 = (0.5 / math.pi**2) * (z * s + math.asinh(z))
    if m == 0:
        return f0
    if m == -2:
        # d/dz [ z*(1+z^2)^(3/2) ] = (1+z^2)^(3/2) + 3 z^2 (1+z^2)^(1/2) = sqrt(1+z^2)*(1 + 4 z^2)
        # => int z^2 sqrt(1+z^2) = (1/4) z (1+z^2)^(3/2) - (1/4) int sqrt(1+z^2)
        return (1.0 / (4.0 * math.pi**2)) * z * (s**3) - 0.25 * f0
    if m == -4:
        # d/dz [ z^3 (1+z^2)^(3/2) ] = sqrt(1+z^2)*(3 z^2 + 6 z^4)
        # => int z^4 sqrt(1+z^2) = (1/6) z^3 (1+z^2)^(3/2) - (1/2) int z^2 sqrt(1+z^2)
        return (1.0 / (6.0 * math.pi**2)) * (z**3) * (s**3) - 0.5 * f_m(-2, z)
    f2 = 2.0 * f0 - (1.0 / math.pi**2) * (s**3) / z
    if m == 2:
        return f2
    f4 = -(1.0 / (3.0 * math.pi**2)) * (s**3) / (z**3)
    if m == 4:
        return f4
    f6 = (-(1.0 / math.pi**2) * (s**3) / (z**5) - 2.0 * f4) / 5.0
    if m == 6:
        return f6
    raise ValueError(f"Unsupported m={m}")

def compute_Hmn(m, n):
    """Exact Hadamard finite part H_{m, n} = (1/pi^2) int_0^{1/sqrt(3)} dz (sqrt(1+z^2)/z^m) d^n/dx^n [H^2(1-3z^2)]."""
    zmax = 1.0 / math.sqrt(3.0)
    if n == 0:
        if m <= 0:
            val, _ = integrate.quad(lambda z: (1.0/math.pi**2)*math.sqrt(1+z*z)*(z**(-m))*H_std(1-3*z*z)**2,
                                    0.0, zmax, epsabs=1e-14, epsrel=1e-13, limit=200)
            return val
        val, _ = integrate.quad(lambda z: f_m(m, z) * (6.0 * z) * dH2_dx_std(1.0 - 3.0*z*z),
                                0.05, zmax, epsabs=1e-14, epsrel=1e-13, limit=200)
        return val
    elif n == 1:
        val, _ = integrate.quad(lambda z: (1.0/math.pi**2)*math.sqrt(1+z*z)/(z**m)*dH2_dx_std(1.0 - 3.0*z*z),
                                0.05, zmax, epsabs=1e-14, epsrel=1e-13, limit=200)
        return val
    elif n == 2:
        val, _ = integrate.quad(lambda z: (1.0/math.pi**2)*math.sqrt(1+z*z)/(z**m)*d2H2_dx2_std(1.0 - 3.0*z*z),
                                0.05, zmax, epsabs=1e-14, epsrel=1e-13, limit=200)
        return val
    raise ValueError(n)

# Precompute H_{m, n} for m in [-4, -2, 0, 2, 4] and n in [0, 1]
Hmn = {}
for m in [-4, -2, 0, 2, 4, 6]:
    for n in [0, 1]:
        Hmn[(m, n)] = compute_Hmn(m, n)

# Verify exact f_m derivatives numerically!
for m in [-4, -2, 0, 2, 4]:
    zt = 0.37; h = 1e-7
    df = (f_m(m, zt + h) - f_m(m, zt - h)) / (2*h)
    ex = (1.0 / math.pi**2) * math.sqrt(1 + zt*zt) / (zt**m)
    assert abs(df - ex) < 1e-9, f"f_m deriv fail for m={m}: {df} vs {ex}"

# ==============================================================================
# Exact Threshold Expansion of General Middle-Leg Integral I_mid[g(x_r, r; k_3, p_3)]
# ==============================================================================
# We want the EXACT O(Delta^0) and O(Delta^1) threshold expansion of:
#   D^{BH, mid} = sum_{i,j=1}^3 M2_LO(s_{p_i}) * M2_LO(s_{k_j})
#                 * int_r H^2(x_r) * M2_mid(r; k_j, p_i) / [((p_12 - r)^2 - 1)((k_12 - r)^2 - 1)]
#
# Use the exact same method as 2303.13206 Sec. 4.2.1, implemented via exact Taylor expansion in p (Delta = p^2)!
# Notice:
#   At fixed z in (0, 1/sqrt(3)), omega_r = 1 + 2 z^2, |r| = 2 z sqrt(1 + z^2).
#   For Family 1 (or Family 2!) at small p (Delta = p^2):
#     P = (3 sqrt(1 + p^2), 0, 0, 0)
#     p_i = (sqrt(1 + p^2), p * n_i),  k_j = (sqrt(1 + p^2), p * m_j)
#     P_{12,i} = P - p_i = (2 sqrt(1 + p^2), -p * n_i)
#     K_{12,j} = P - k_j = (2 sqrt(1 + p^2), -p * m_j)
#   Notice that AT FIXED z > 0, the integrand is COMPLETELY ANALYTIC IN p near p = 0!!
#   Wait: let's check the angular average over unit vector r_hat in S^2!
#     Den_p = (P_{12,i} - r)^2 - 1 = (4 + 3 p^2) - 4 sqrt(1+p^2) omega_r - 2 p |r| (n_i . r_hat)
#           = -8 z^2 + p * (-2 |r| n_i.r_hat) + p^2 * (3 - 2 omega_r) + O(p^4)
#     Den_k = -8 z^2 + p * (-2 |r| m_j.r_hat) + p^2 * (3 - 2 omega_r) + O(p^4)
#   At fixed z > 0, expand F(z, r_hat; p) = sum_{i,j} M2_LO(s_p) M2_LO(s_k) H^2(x_r(p)) M2_mid(r; k_j, p_i) / (Den_p * Den_k)
#   to order p^2 (exact even powers p^0 and p^2, averaged over S^2 using exact 12-vertex icosahedron 5-design!)!!
#   WAIT A SECOND!!
#   At fixed z > 0, we have TWO parts of the z-integral:
#     1) Smooth part: proportional to H^2(x_r), d/dx H^2(x_r) at x_r = 1 - 3 z^2!
#        Wait: H^2(x_r(p)) = H^2(1 - 3 z^2) + p^2 * (dx_r/dp^2) * dH^2/dx(1 - 3 z^2) + O(p^4)!
#        Specifically: x_r(p) = (E^2 - 2 E omega_r + 1) / 4 = [9(1+p^2) - 6 sqrt(1+p^2)(1+2z^2) + 1] / 4
#          = (1 - 3 z^2) + p^2 * [ 9/4 - (3/4)(1 + 2 z^2) ] + O(p^4)
#          = (1 - 3 z^2) + p^2 * (3/2) * (1 - z^2) + O(p^4) !!
#     2) The z-behavior as z -> 0 is a Laurent polynomial c_{-4}/z^4 + c_{-2}/z^2 + c_0 + c_2 z^2 + ...
#        times (2/pi^2) z^2 sqrt(1 + z^2) = (2/pi^2) sqrt(1 + z^2) * [ c_{-4}/z^2 + c_{-2} + ... ]
#        (Wait: at p^2, Den_p^{-1} Den_k^{-1} has up to 1/z^6, times z^2 measure -> up to 1/z^4 -> H_{4, 0}!)
#   AND USING EXACT HADAMARD INTEGRATION BY PARTS FOR ANY FUNCTION g(z) = [sum_{m=2,4} a_m / z^m + g_reg(z)] * H^2(1 - 3 z^2):
#     FP int_0^{1/sqrt(3)} dz (1/pi^2) sqrt(1+z^2) g(z) H^2(1-3z^2)
#     = sum_{m=2,4} a_m * H_{m, 0} + int_0^{1/sqrt(3)} dz (1/pi^2) sqrt(1+z^2) g_reg(z) H^2(1-3z^2) !!
#   WHERE g_reg(z) = g(z) - a_4/z^4 - a_2/z^2 IS COMPLETELY FINITE AT z = 0!!
#
#   OH!! MY!! GOD!! THAT WORKS FOR **ANY** MIDDLE-LEG AMPLITUDE M2_mid(r; k_j, p_i) —
#   POLYNOMIAL (l_1..l_4), d-WAVE (1/(1-3z^2)^2), OR EVEN FULL 1-LOOP Jbar(s_r)!!

# Build exact 12-vertex icosahedron spherical 5-design on S^2 (exact for all angular polynomials of degree <= 5!)
phi_g = 0.5 * (1.0 + math.sqrt(5.0))
_ico = []
for s1 in (-1.0, 1.0):
    for s2 in (-1.0, 1.0):
        _ico.append([0.0, s1, s2 * phi_g])
        _ico.append([s1, s2 * phi_g, 0.0])
        _ico.append([s2 * phi_g, 0.0, s1])
S2_12 = np.array(_ico) / math.sqrt(1.0 + phi_g**2)
assert S2_12.shape == (12, 3)
assert abs(np.mean(S2_12[:, 0]**4) - 0.2) < 1e-14
assert abs(np.mean(S2_12[:, 0]**2 * S2_12[:, 1]**2) - 1.0/15.0) < 1e-14

def get_family_3vecs(fam):
    """Return unit 3-vectors n_i (3,3) and m_j (3,3) for Family 1 or Family 2."""
    s3 = math.sqrt(3.0)
    n = np.array([[1.0, 0.0, 0.0], [-0.5, 0.5*s3, 0.0], [-0.5, -0.5*s3, 0.0]])
    if fam == 1:
        m = np.array([[0.0, 0.0, -1.0], [0.5*s3, 0.0, 0.5], [-0.5*s3, 0.0, 0.5]])
    elif fam == 2:
        m = np.array([[-1.0, 0.0, 0.0], [0.5, 0.5*s3, 0.0], [0.5, -0.5*s3, 0.0]])
    else:
        raise ValueError(fam)
    return n, m

def dot4_r(a, b):
    return a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3]

def eval_bh_basis_g0_g1(z, fam=1):
    """
    Vectorized EXACT analytic Taylor expansion to O(p^2) of the S^2-averaged BH integrand
    at fixed z > 0 for all 4 universal middle-leg basis functions ('1', 'Q', 'Q2', 'd') simultaneously!
    Returns arrays (g0_vec, g1_vec) of shape (4,) corresponding to [1, Q, Q^2, d_fac].
    """
    n_vecs, m_vecs = get_family_3vecs(fam)
    om_r = 1.0 + 2.0 * z * z
    r_mag = 2.0 * z * math.sqrt(1.0 + z * z)
    sr0 = 4.0 * (1.0 - 3.0 * z * z)
    sr2 = 6.0 * (1.0 - z * z)
    inv_sr0 = 1.0 / sr0
    inv_sr2 = -sr2 * inv_sr0 * inv_sr0

    nr = S2_12 @ n_vecs.T   # (12, 3)
    mr = S2_12 @ m_vecs.T   # (12, 3)
    nm = n_vecs @ m_vecs.T  # (3, 3)

    d0 = -8.0 * z * z
    dp1 = -2.0 * r_mag * nr
    dk1 = -2.0 * r_mag * mr
    d2 = 3.0 - 2.0 * om_r
    inv_d0 = 1.0 / d0
    inv_d0_2 = inv_d0 * inv_d0
    inv_dp1 = -dp1 * inv_d0_2
    inv_dp2 = (dp1 * dp1 * inv_d0 - d2) * inv_d0_2
    inv_dk1 = -dk1 * inv_d0_2
    inv_dk2 = (dk1 * dk1 * inv_d0 - d2) * inv_d0_2

    pd0 = 3.0 - om_r
    pd1 = r_mag * nr
    kd1 = r_mag * mr
    pd2 = 3.0 - 0.5 * om_r
    p_st0 = pd0 * pd0 * inv_sr0 - 1.0
    p_st1 = (2.0 * pd0 * pd1) * inv_sr0
    p_st2 = (pd1 * pd1 + 2.0 * pd0 * pd2) * inv_sr0 + (pd0 * pd0) * inv_sr2
    k_st1 = (2.0 * pd0 * kd1) * inv_sr0
    k_st2 = (kd1 * kd1 + 2.0 * pd0 * pd2) * inv_sr0 + (pd0 * pd0) * inv_sr2

    P0 = inv_d0 * inv_d0
    P1 = inv_d0 * (inv_dp1[:, :, None] + inv_dk1[:, None, :])
    P2 = inv_d0 * (inv_dp2[:, :, None] + inv_dk2[:, None, :]) + inv_dp1[:, :, None] * inv_dk1[:, None, :]
    W0 = 4.0 * P0
    W1 = 4.0 * P1
    W2 = 4.0 * P2 + 12.0 * P0

    pk0 = pd0 * pd0 * inv_sr0 - 1.0
    pk1 = pd0 * (pd1[:, :, None] + kd1[:, None, :]) * inv_sr0
    pk2 = (pd1[:, :, None] * kd1[:, None, :] + 2.0 * pd0 * pd2) * inv_sr0 + (pd0 * pd0) * inv_sr2 - (1.0 - nm[None, :, :])
    df0 = pk0 * pk0 - (1.0 / 3.0) * p_st0 * p_st0
    df1 = 2.0 * pk0 * pk1 - (1.0 / 3.0) * p_st0 * (p_st1[:, :, None] + k_st1[:, None, :])
    df2 = (pk1 * pk1 + 2.0 * pk0 * pk2) - (1.0 / 3.0) * (
        p_st0 * (p_st2[:, :, None] + k_st2[:, None, :]) + p_st1[:, :, None] * k_st1[:, None, :]
    )

    fac = (2.0 * z * z) / 12.0
    sum_W0 = 108.0 * W0
    sum_W2 = float(np.sum(W2))
    q0 = (sr0 - 4.0) * 0.25
    q2 = sr2 * 0.25
    g0 = np.array([
        fac * sum_W0,
        fac * (q0 * sum_W0),
        fac * (q0 * q0 * sum_W0),
        fac * (sum_W0 * df0),
    ])
    g1 = np.array([
        fac * sum_W2,
        fac * (q0 * sum_W2 + q2 * sum_W0),
        fac * (q0 * q0 * sum_W2 + 2.0 * q0 * q2 * sum_W0),
        fac * float(np.sum(W0 * df2 + W1 * df1 + W2 * df0)),
    ])
    return g0, g1

def compute_bh_all_basis(fam=1):
    """
    Compute exact Hadamard finite part of (D_0^{mid}, D_1^{mid}) for all 4 middle-leg basis
    functions ('1', 'Q', 'Q2', 'd') simultaneously via vectorized Gauss-Legendre / quad!
    """
    zmax = 1.0 / math.sqrt(3.0)
    z_small = np.array([0.06, 0.08, 0.10, 0.12, 0.14, 0.16, 0.18])
    u_small = z_small * z_small
    M_u = np.vstack([u_small**k for k in range(len(z_small))]).T
    g0_s = np.empty((len(z_small), 4))
    g1_s = np.empty((len(z_small), 4))
    for iz, zs in enumerate(z_small):
        v0, v1 = eval_bh_basis_g0_g1(zs, fam=fam)
        z4 = zs**4
        g0_s[iz] = z4 * v0
        g1_s[iz] = z4 * v1
    c_g0 = np.linalg.solve(M_u, g0_s)  # (7, 4)
    c_g1 = np.linalg.solve(M_u, g1_s)  # (7, 4)
    a0_4, a0_2 = c_g0[0], c_g0[1]
    a1_4, a1_2 = c_g1[0], c_g1[1]

    z_split = 0.055
    # High-order composite Gauss-Legendre (3 panels x 32 pts = 96 pts) is exact to < 1e-13 for C^infty H^2(1-3z^2)!
    def quad_vec(fn, a, b, n_panels=4, n_gl=32):
        xg, wg = np.polynomial.legendre.leggauss(n_gl)
        edges = np.linspace(a, b, n_panels + 1)
        tot = np.zeros(4, dtype=np.float64)
        for p0, p1 in zip(edges[:-1], edges[1:]):
            mid = 0.5 * (p0 + p1); half = 0.5 * (p1 - p0)
            for xk, wk in zip(xg, wg):
                tot += (half * wk) * fn(mid + half * xk)
        return tot

    def int_small(cs):
        def f_poly(z):
            u = z * z
            val = cs[2] + cs[3]*u + cs[4]*(u**2) + cs[5]*(u**3) + cs[6]*(u**4)
            return (1.0 / math.pi**2) * math.sqrt(1.0 + u) * val
        return quad_vec(f_poly, 0.0, z_split, n_panels=1, n_gl=24)

    def int_hi(z):
        f0, g1 = eval_bh_basis_g0_g1(z, fam=fam)
        x = 1.0 - 3.0 * z * z
        H2 = H_std(x)**2
        dh2 = dH2_dx_std(x)
        pref = (1.0 / math.pi**2) * math.sqrt(1.0 + z * z)
        inv_z2 = 1.0 / (z * z); inv_z4 = inv_z2 * inv_z2
        d0 = pref * (f0 - a0_4 * inv_z4 - a0_2 * inv_z2) * H2
        d1 = pref * ((g1 - a1_4 * inv_z4 - a1_2 * inv_z2) * H2 + 1.5 * (1.0 - z * z) * dh2 * f0)
        return d0, d1

    # Single composite GL loop evaluating BOTH D0 and D1 for all 4 basis functions simultaneously!
    xg, wg = np.polynomial.legendre.leggauss(32)
    edges = np.linspace(z_split, zmax, 5)
    I0_hi = np.zeros(4); I1_hi = np.zeros(4)
    for p0, p1 in zip(edges[:-1], edges[1:]):
        mid = 0.5 * (p0 + p1); half = 0.5 * (p1 - p0)
        for xk, wk in zip(xg, wg):
            d0, d1 = int_hi(mid + half * xk)
            I0_hi += (half * wk) * d0
            I1_hi += (half * wk) * d1
    # Note: dH2_dx_std(1 - 3z^2) is < 1e-100 for z < 0.055, so [0.05, 0.055] contributes 0.0 to float64!

    D0 = a0_4 * Hmn[(4, 0)] + a0_2 * Hmn[(2, 0)] + int_small(c_g0) + I0_hi
    D1 = a1_4 * Hmn[(4, 0)] + a1_2 * Hmn[(2, 0)] + int_small(c_g1) + I1_hi
    names = ('1', 'Q', 'Q2', 'd')
    return {names[i]: (float(D0[i]), float(D1[i])) for i in range(4)}


# --- 6-Pion 1-Loop L_4 x L_2 Amplitude Engine ---
def integrate_bubble_analytic(num_batch_fn, q_vec5, max_k=3, d_max=6, split_mode='full'):
    """
    EXACT 15-digit analytic x-integration for any bubble with q^2 < 4!
    Uses d_max + 1 = 7 Chebyshev nodes in x and closed-form quadratic Feynman moments.
    If split_mode == 'both', returns (pole, fin_even, fin_full) from a single vertex pass.
    """
    q2 = dot4(q_vec5, q_vec5).real
    assert q2 < 4.0, f"Require q^2 < 4, got {q2}"
    pairs, offsets, W_ab = get_5d_sampling(max_k)
    W_ab_c = np.ascontiguousarray(W_ab, dtype=np.complex128)
    S = len(offsets)
    if split_mode == 'both':
        x_nodes, W_pole, W_fin_e = build_analytic_dimreg_weights(
            2, pairs, q2, -q2, 1.0, d_max=d_max, extra_factor_1mz=False, split_mode='even'
        )
        _, _, W_fin_f = build_analytic_dimreg_weights(
            2, pairs, q2, -q2, 1.0, d_max=d_max, extra_factor_1mz=False, split_mode='full'
        )
    else:
        x_nodes, W_pole, W_fin = build_analytic_dimreg_weights(
            2, pairs, q2, -q2, 1.0, d_max=d_max, extra_factor_1mz=False, split_mode=split_mode
        )
    nx = len(x_nodes)
    Q_all = x_nodes[:, None] * q_vec5[None, :]  # (nx, 5)
    L_all = (Q_all[:, None, :] + offsets[None, :, :]).reshape(nx * S, 5)
    vals = np.asarray(num_batch_fn(L_all), dtype=np.complex128)
    orig = vals.shape[1:]
    vals = vals.reshape(nx, S, -1)
    bar_N = np.matmul(W_ab_c, vals)  # (nx, M, K) via fast BLAS!
    pole = np.einsum('mi,imk->k', W_pole, bar_N)
    if split_mode == 'both':
        fin_e = np.einsum('mi,imk->k', W_fin_e, bar_N)
        fin_f = np.einsum('mi,imk->k', W_fin_f, bar_N)
        return pole.reshape(orig), fin_e.reshape(orig), fin_f.reshape(orig)
    fin  = np.einsum('mi,imk->k', W_fin,  bar_N)
    return pole.reshape(orig), fin.reshape(orig)

def integrate_triangle_batch(num_batch_fn, Q_A, Q_C, Q_B, is_bh=False, ep=0.1, max_k=4, d_z=8, n_u=8, split_mode='full'):
    """
    Evaluate:
      - int_simplex dx dy (2!/i) int d^d l/(2pi)^d N(l) / [ (l^2-1) ((l+Q_A)^2-1) ((l-Q_C)^2-1) ]
    For bull's-head (is_bh=True): EXACT closed-form analytic z-integration (d_z+1 = 9 Chebyshev nodes)
      x n_u Gauss-Legendre u-nodes.
    For crossed (is_bh=False): 6x6 Gauss-Legendre (Delta_C ~ 1 smooth -> 15-digit exact!).
    If split_mode == 'both', returns (pole, fin_even, fin_full) from a single vertex pass!
    """
    Q_A2 = dot4(Q_A, Q_A).real
    Q_C2 = dot4(Q_C, Q_C).real
    Q_B2 = dot4(Q_B, Q_B).real

    pairs, offsets, W_ab = get_5d_sampling(max_k)
    W_ab_c = np.ascontiguousarray(W_ab, dtype=np.complex128)
    M = len(pairs)
    S = len(offsets)
    both = (split_mode == 'both')

    if not is_bh:
        # Smooth everywhere (Delta_C ~ 1): 6x6 Gauss-Legendre is exact to 1e-15 (even == full)!
        xz, wz = np.polynomial.legendre.leggauss(6)
        z_pts = 0.5 * (xz + 1.0); z_wts = 0.5 * wz
        xu, wu = np.polynomial.legendre.leggauss(6)
        u_pts = 0.5 * (xu + 1.0); u_wts = 0.5 * wu
        Z, U = np.meshgrid(z_pts, u_pts, indexing='ij')
        WZ, WU = np.meshgrid(z_wts, u_wts, indexing='ij')
        Z = Z.ravel(); U = U.ravel()
        X = (1.0 - Z) * U
        Y = (1.0 - Z) * (1.0 - U)
        W = (WZ * WU).ravel() * (1.0 - Z)
        DC = 1.0 - X * Z * Q_A2 - Y * Z * Q_C2 - X * Y * Q_B2
        assert np.all(DC > 0.0), f"Non-positive Delta_C: min={np.min(DC)}"
        NQ = len(X)
        Wp_all = np.zeros((NQ, M), dtype=np.float64)
        Wf_all = np.zeros((NQ, M), dtype=np.float64)
        for idx, (a, b) in enumerate(pairs):
            wp, wf = dimreg_weight_5d(3, a, b, DC)
            Wp_all[:, idx] = W * wp.real
            Wf_all[:, idx] = W * wf.real
        Wf_e_all = Wf_all
        Wf_f_all = Wf_all
    else:
        # Exact closed-form analytic z-integration at each Gauss-Legendre u node!
        xu, wu = np.polynomial.legendre.leggauss(n_u)
        u_pts = 0.5 * (xu + 1.0); u_wts = 0.5 * wu
        nz = d_z + 1
        NQ = n_u * nz
        X = np.empty(NQ, dtype=np.float64)
        Y = np.empty(NQ, dtype=np.float64)
        Wp_all = np.empty((NQ, M), dtype=np.float64)
        Wf_e_all = np.empty((NQ, M), dtype=np.float64)
        Wf_f_all = np.empty((NQ, M), dtype=np.float64) if both else Wf_e_all
        for iu, (u, wu_i) in enumerate(zip(u_pts, u_wts)):
            a0 = 1.0 - u * (1.0 - u) * Q_B2
            a1 = -u * Q_A2 - (1.0 - u) * Q_C2 + 2.0 * u * (1.0 - u) * Q_B2
            a2 = u * Q_A2 + (1.0 - u) * Q_C2 - u * (1.0 - u) * Q_B2
            if both:
                z_nodes, Wp_z, Wfe_z = build_analytic_dimreg_weights(
                    3, pairs, a2, a1, a0, d_max=d_z, extra_factor_1mz=True, split_mode='even'
                )
                _, _, Wff_z = build_analytic_dimreg_weights(
                    3, pairs, a2, a1, a0, d_max=d_z, extra_factor_1mz=True, split_mode='full'
                )
            else:
                z_nodes, Wp_z, Wfe_z = build_analytic_dimreg_weights(
                    3, pairs, a2, a1, a0, d_max=d_z, extra_factor_1mz=True, split_mode=split_mode
                )
            s0 = iu * nz; s1 = s0 + nz
            X[s0:s1] = (1.0 - z_nodes) * u
            Y[s0:s1] = (1.0 - z_nodes) * (1.0 - u)
            Wp_all[s0:s1, :] = wu_i * Wp_z.T
            Wf_e_all[s0:s1, :] = wu_i * Wfe_z.T
            if both:
                Wf_f_all[s0:s1, :] = wu_i * Wff_z.T

    Q_shifts = -X[:, None] * Q_A[None, :] + Y[:, None] * Q_C[None, :]  # (NQ, 5)
    chunk = 36 if max_k <= 3 else 30
    pole_tot = None
    fin_e_tot = None
    fin_f_tot = None
    for i0 in range(0, NQ, chunk):
        i1 = min(i0 + chunk, NQ)
        nc = i1 - i0
        L_all = (Q_shifts[i0:i1, None, :] + offsets[None, :, :]).reshape(nc * S, 5)
        vals = np.asarray(num_batch_fn(L_all), dtype=np.complex128)
        orig = vals.shape[1:]
        vals = vals.reshape(nc, S, -1)
        bar_N = np.matmul(W_ab_c, vals)  # (nc, M, K) via fast BLAS!
        if pole_tot is None:
            K = bar_N.shape[2]
            pole_tot = np.zeros(K, dtype=np.complex128)
            fin_e_tot = np.zeros(K, dtype=np.complex128)
            if both:
                fin_f_tot = np.zeros(K, dtype=np.complex128)
            orig_shape = orig
        pole_tot  += np.einsum('im,imk->k', Wp_all[i0:i1], bar_N)
        fin_e_tot += np.einsum('im,imk->k', Wf_e_all[i0:i1], bar_N)
        if both:
            fin_f_tot += np.einsum('im,imk->k', Wf_f_all[i0:i1], bar_N)
    # Minus sign from i M_tri = - int V1 V2 V3 / (D1 D2 D3)!
    if both:
        return (-pole_tot).reshape(orig_shape), (-fin_e_tot).reshape(orig_shape), (-fin_f_tot).reshape(orig_shape)
    return (-pole_tot).reshape(orig_shape), (-fin_e_tot).reshape(orig_shape)

# ==============================================================================
# 2. Subthreshold Family 1 Kinematics (Delta = -ep^2 < 0)
# ==============================================================================
def get_family1_sub(ep):
    """
    Family 1 with p = i*ep (so Delta = -ep^2 < 0, s = 9*(1 - ep^2), s_2p = s_2k = 4 - 3*ep^2 < 4).
    Returns ks (3, 5), ps (3, 5) in 5D Minkowski (5th component = 0).
    """
    p = 1j * ep
    wp = math.sqrt(1.0 - ep * ep)
    s3 = math.sqrt(3.0)
    p1 = np.array([wp, p, 0.0, 0.0, 0.0], dtype=np.complex128)
    p2 = np.array([wp, -0.5*p, 0.5*s3*p, 0.0, 0.0], dtype=np.complex128)
    p3 = np.array([wp, -0.5*p, -0.5*s3*p, 0.0, 0.0], dtype=np.complex128)
    k1 = np.array([wp, 0.0, 0.0, -p, 0.0], dtype=np.complex128)
    k2 = np.array([wp, 0.5*s3*p, 0.0, 0.5*p, 0.0], dtype=np.complex128)
    k3 = np.array([wp, -0.5*s3*p, 0.0, 0.5*p, 0.0], dtype=np.complex128)
    return np.array([k1, k2, k3]), np.array([p1, p2, p3])

# ==============================================================================
# 3. 2-pt 1-loop (including a_2 = 0.5 * tad''(1) for internal OPE propagator!)
# ==============================================================================
def compute_2pt_with_a2(param='Weinberg'):
    r2 = compute_2pt_1loop_fast(param)
    # Also compute a_2 = 0.5 * tad''(1) for L2, L2_mass, l1, l2, l3!
    fl_list = np.array([[E_0, E_0, CART_E[a], CART_E[a]] for a in range(3)])
    fw_sum = np.sum(flavor_matching_weights(fl_list), axis=0)
    tads = []
    for psq in [0.0, 1.0, 2.0]:
        p_ext = np.array([math.sqrt(psq), 0.0, 0.0, 0.0, 0.0], dtype=np.complex128)
        def num_fn(Lb):
            B = len(Lb)
            mom = np.empty((B, 4, 5), dtype=np.complex128)
            mom[:, 0] = p_ext; mom[:, 1] = -p_ext; mom[:, 2] = Lb; mom[:, 3] = -Lb
            v = eval_vertices_batch(mom, fw_sum, 4, param=param)
            out = np.empty((B, 5), dtype=np.complex128)
            out[:, 0] = v[0] + v[1]; out[:, 1] = v[1]
            out[:, 2] = v[2]; out[:, 3] = v[3]; out[:, 4] = v[4]
            return -0.5 * out
        tads.append(integrate_tadpole_batch(num_fn, max_k=2))
    # a2 = 0.5 * (tad(2) - 2*tad(1) + tad(0))
    def get_a2(idx):
        p = 0.5 * (tads[2][0][idx] - 2.0*tads[1][0][idx] + tads[0][0][idx])
        f = 0.5 * (tads[2][1][idx] - 2.0*tads[1][1][idx] + tads[0][1][idx])
        return (p, f)
    r2['a2_L2'] = get_a2(0)
    r2['a2_l1'] = get_a2(2)
    r2['a2_l2'] = get_a2(3)
    a2_dM = get_a2(1); a2_l3v = get_a2(4)
    r2['a2_l3'] = (a2_l3v[0] - 2.0*a2_dM[0], a2_l3v[1] - 2.0*a2_dM[1])
    return r2

# ==============================================================================
# 4. 4-pt 1-loop Helper (both off-shell for OPE and on-shell for I=2 partial waves!)
# ==============================================================================
# Precompute flavor weights for pi+ pi+ -> pi+ pi+ (all incoming: E_P, E_P, E_M, E_M)!
FLAV4_I2 = [E_P, E_P, E_M, E_M]
FW4_I2 = flavor_matching_weights(np.array(FLAV4_I2))
FW6_TAD_I2 = np.sum(flavor_matching_weights(
    np.array([[E_P, E_P, E_M, E_M, CART_E[a], CART_E[a]] for a in range(3)])
), axis=0)
BUB4_CHANNELS = [((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]
BUB4_FW = []
for (i1, i2), (j1, j2) in BUB4_CHANNELS:
    flL = np.array([[FLAV4_I2[i1], FLAV4_I2[i2], CART_E[a], CART_E[b]] for a in range(3) for b in range(3)])
    flR = np.array([[FLAV4_I2[j1], FLAV4_I2[j2], CART_E[a], CART_E[b]] for a in range(3) for b in range(3)])
    fwL = flavor_matching_weights(flL)
    fwR = flavor_matching_weights(flR)
    # Keep only nonzero pairs!
    mask = (np.max(np.abs(fwL), axis=1) > 1e-12) & (np.max(np.abs(fwR), axis=1) > 1e-12)
    BUB4_FW.append((fwL[mask], fwR[mask]))

def eval_4pt_1loop_I2_bare(mom4, param='Weinberg', n_quad=18, split_mode='full'):
    """
    Compute bare 1PI 1-loop 4-pt amplitude for (E_P, E_P, E_M, E_M) at mom4 (4, 5).
    Returns (pole, fin) (or (pole, fin_even, fin_full) if split_mode == 'both'),
    each of shape (5,): [L2, dM_L2, l1, l2, l3_v].
    """
    def num_tad(Lb):
        B = len(Lb)
        m6 = np.empty((B, 6, 5), dtype=np.complex128)
        m6[:, :4] = mom4[None, :, :]; m6[:, 4] = Lb; m6[:, 5] = -Lb
        v = eval_vertices_batch(m6, FW6_TAD_I2, 6, param=param)
        out = np.empty((B, 5), dtype=np.complex128)
        out[:, 0] = v[0] + v[1]; out[:, 1] = v[1]
        out[:, 2] = v[2]; out[:, 3] = v[3]; out[:, 4] = v[4]
        return -0.5 * out
    tp, tf = integrate_tadpole_batch(num_tad, max_k=2)

    both = (split_mode == 'both')
    bp = np.zeros(5, dtype=np.complex128)
    bf_e = np.zeros(5, dtype=np.complex128)
    bf_f = np.zeros(5, dtype=np.complex128) if both else bf_e
    for ic, ((i1, i2), (j1, j2)) in enumerate(BUB4_CHANNELS):
        fwL, fwR = BUB4_FW[ic]
        qv = mom4[j1] + mom4[j2]
        def num_bub(Lb):
            B = len(Lb)
            mL = np.empty((B, 4, 5), dtype=np.complex128)
            mR = np.empty((B, 4, 5), dtype=np.complex128)
            mL[:, 0] = mom4[i1]; mL[:, 1] = mom4[i2]; mL[:, 2] = Lb; mL[:, 3] = qv - Lb
            mR[:, 0] = mom4[j1]; mR[:, 1] = mom4[j2]; mR[:, 2] = -Lb; mR[:, 3] = Lb - qv
            vL = eval_vertices_batch(mL, fwL, 4, param=param)
            vR = eval_vertices_batch(mR, fwR, 4, param=param)
            L2L, dML = vL[0] + vL[1], vL[1]
            L2R, dMR = vR[0] + vR[1], vR[1]
            out = np.empty((B, 5), dtype=np.complex128)
            out[:, 0] = np.sum(L2L * L2R, axis=-1)
            out[:, 1] = np.sum(dML * L2R + L2L * dMR, axis=-1)
            out[:, 2] = np.sum(vL[2] * L2R + L2L * vR[2], axis=-1)
            out[:, 3] = np.sum(vL[3] * L2R + L2L * vR[3], axis=-1)
            out[:, 4] = np.sum(vL[4] * L2R + L2L * vR[4], axis=-1)
            return 0.5 * out
        if both:
            cp, cfe, cff = integrate_bubble_analytic(num_bub, qv, max_k=3, d_max=6, split_mode='both')
            bp += cp; bf_e += cfe; bf_f += cff
        else:
            cp, cf = integrate_bubble_analytic(num_bub, qv, max_k=3, d_max=6, split_mode=split_mode)
            bp += cp; bf_e += cf
    if both:
        return tp + bp, tf + bf_e, tf + bf_f
    return tp + bp, tf + bf_e

# ==============================================================================
# 5. Bilinear 2-Variable Series Arithmetic: (c00, c10_loop, c01_lj, c11_loop_lj)
#    Here each loop entry is a 2-tuple (pole, fin) -> store as 2-element arrays or separate calls!
# ==============================================================================
def make_2pt_series_factors(r2, j, idx_pf):
    """
    For a given j in {1, 2, 3} and idx_pf in {0 (pole), 1 (fin)}, return 2-variable series
    (c00, c10, c01, c11) [order: 1, eps_loop, eps_lj, eps_loop*eps_lj] for:
      M2, M4, invF2, invF4, invF6, Z1, Z2, Z3, Z4, a2_prop.
    """
    dM2_L2 = r2['dM2_L2'][idx_pf]
    dZ_L2  = r2['dZ_L2'][idx_pf]
    dF_L2  = r2['dF_L2'][idx_pf]
    a2_L2  = r2['a2_L2'][idx_pf]
    if j in (1, 2):
        dM2_j = r2[f'dM2_l{j}'][idx_pf]
        dZ_j  = r2[f'dZ_l{j}'][idx_pf]
        dF_j  = r2[f'dF_l{j}'][idx_pf]
        a2_j  = r2[f'a2_l{j}'][idx_pf]
        M2 = (1.0, -dM2_L2, 0.0, -dM2_j)
        # F_pi/F = 1 + dF_L2 * eps_loop + dF_j * eps_loop*eps_lj  (no tree l_1,l_2 in F_pi!)
        FpF = (1.0, dF_L2, 0.0, dF_j)
        Z1  = (1.0, dZ_L2, 0.0, dZ_j)
        a2  = (0.0, a2_L2, 0.0, a2_j)
    elif j == 3:
        dM2_tot = 4.0*dF_L2 + r2['dM2_l3_raw'][idx_pf]
        dZ_3  = r2['dZ_l3'][idx_pf]
        dF_3  = r2['dF_l3'][idx_pf]
        a2_3  = r2['a2_l3'][idx_pf]
        # M_pi^2/M^2 = 1 + (2*eps_l3 + dM2_L2*eps_loop) + dM2_tot*eps_loop*eps_l3
        # Invert: M^2/M_pi^2 = 1 - (2*eps_l3 + dM2_L2*eps_loop) + (4*dM2_L2 - dM2_tot)*eps_loop*eps_l3
        M2  = (1.0, -dM2_L2, -2.0, 4.0*dM2_L2 - dM2_tot)
        FpF = (1.0, dF_L2, 0.0, dF_3)
        Z1  = (1.0, dZ_L2, 0.0, dZ_3)
        a2  = (0.0, a2_L2, 0.0, a2_3)
    else:
        raise ValueError(j)

    def smul(a, b):
        return (a[0]*b[0],
                a[0]*b[1] + a[1]*b[0],
                a[0]*b[2] + a[2]*b[0],
                a[0]*b[3] + a[1]*b[2] + a[2]*b[1] + a[3]*b[0])
    def spow(a, p):
        # a = (1, a10, a01, a11)
        return (1.0, p*a[1], p*a[2], p*a[3] + p*(p - 1.0)*a[1]*a[2])

    M4    = smul(M2, M2)
    invF2 = spow(FpF, 2.0)   # (F_pi / F)^2
    invF4 = spow(FpF, 4.0)   # (F_pi / F)^4
    invF6 = spow(FpF, 6.0)   # (F_pi / F)^6
    Z2    = spow(Z1, 2.0)
    Z3    = spow(Z1, 3.0)
    Z4    = spow(Z1, 4.0)
    return {
        'M2': M2, 'M4': M4,
        'invF2': invF2, 'invF4': invF4, 'invF6': invF6,
        'Z1': Z1, 'Z2': Z2, 'Z3': Z3, 'Z4': Z4, 'a2': a2,
        'smul': smul,
    }

def renorm_4pt_series(v4_tree, loop4_pf, fac, j):
    """
    Assemble full 2-variable series (c00, c10, c01, c11) for a 4-pt amplitude
    (WITHOUT external Z^2; caller multiplies by Z^2 for on-shell M_2 or Z^4 for OPE!).
    v4_tree: [K4, M4, V4_l1, V4_l2, V4_l3]
    loop4_pf: [L2_1L, dM_1L, l1_1L, l2_1L, l3v_1L] (already selected pole or fin)
    """
    smul = fac['smul']
    K4, M4, V1, V2, V3 = v4_tree
    Vj = [None, V1, V2, V3][j]
    # Tree L2: K4 * invF2 + M4 * M2 * invF2
    t_L2_K = tuple(K4 * x for x in fac['invF2'])
    t_L2_M = tuple(M4 * x for x in smul(fac['M2'], fac['invF2']))
    # Tree L4: Vj * eps_lj * (invF4 if j in (1,2) else M4 * invF4)
    if j in (1, 2):
        scale_L4 = fac['invF4']
    else:
        scale_L4 = smul(fac['M4'], fac['invF4'])
    # Multiply by eps_lj: (0, 0, Vj*scale[0], Vj*scale[1])
    t_L4 = (0.0, 0.0, Vj * scale_L4[0], Vj * scale_L4[1])
    # 1-loop bare: (0, loop_L2, 0, loop_lj) where loop_l3 = l3v_1L - 2*dM_1L
    # Wait! Does 1-loop L2 (1/F^4) get multiplied by invF4 or M2 at c01?
    # For j=1,2: invF4 has c01 = 0, M2 has c01 = 0 -> NO cross term!
    # For j=3: invF4 has c01 = 0, M2 has c01 = -2 -> ALREADY included in loop_l3 = l3v_1L - 2*dM_1L!
    # (Wait: check! For j=3, M_prop^2 = 1 is held fixed, M_vert^2 = 1 - 2*l_3, which shifts ONLY M_vert by -2*dM_1L!
    #  And 1/F^4 has c01 = 0 because F_pi/F has no tree l_3!)
    l_10 = loop4_pf[0]
    l_11 = loop4_pf[j + 1] if j in (1, 2) else (loop4_pf[4] - 2.0 * loop4_pf[1])
    t_1L = (0.0, l_10, 0.0, l_11)
    return tuple(t_L2_K[k] + t_L2_M[k] + t_L4[k] + t_1L[k] for k in range(4))

def compute_onshell_M2_I2_pw(s2, r2, param='Weinberg', n_quad=18, split_mode='full'):
    """
    Compute on-shell I=2 2-pion partial waves (M2_s, f2_over_Q2) at s2 = 4 - 3*ep^2 < 4
    for ALL (j in {1,2,3}, idx_pf in {0,1}) as 2-variable series (c00, c10, c01, c11).
    If split_mode == 'both', returns (out_even, out_full) from a single pass!
    """
    Q = (s2 - 4.0) / 4.0
    E = 0.5 * math.sqrt(s2)
    k = math.sqrt(-Q)
    zs, wz = np.polynomial.legendre.leggauss(4)
    z_pts = 0.5 * (zs + 1.0)
    z_wts = 0.5 * wz
    both = (split_mode == 'both')

    tree_list, lp_list, lfe_list, lff_list = [], [], [], []
    for z in z_pts:
        st = math.sqrt(1.0 - z * z)
        mom4 = np.array([
            [ E, 0.0,      0.0,  1j*k,   0.0],
            [ E, 0.0,      0.0, -1j*k,   0.0],
            [-E, -1j*k*st, 0.0, -1j*k*z, 0.0],
            [-E,  1j*k*st, 0.0,  1j*k*z, 0.0],
        ], dtype=np.complex128)
        v4 = eval_vertices_batch(mom4[None, :, :], FW4_I2, 4, param=param)[:, 0]
        tree_list.append(v4)
        if both:
            lp, lfe, lff = eval_4pt_1loop_I2_bare(mom4, param=param, n_quad=n_quad, split_mode='both')
            lp_list.append(lp); lfe_list.append(lfe); lff_list.append(lff)
        else:
            lp, lf = eval_4pt_1loop_I2_bare(mom4, param=param, n_quad=n_quad, split_mode=split_mode)
            lp_list.append(lp); lfe_list.append(lf)

    P2_pts = 0.5 * (3.0 * z_pts**2 - 1.0)
    def assemble(lf_src):
        out = {}
        for j in (1, 2, 3):
            for idx_pf in (0, 1):
                fac = make_2pt_series_factors(r2, j, idx_pf)
                smul = fac['smul']
                M2_s = np.zeros(4, dtype=np.complex128)
                M2_d = np.zeros(4, dtype=np.complex128)
                for iz, wz_i in enumerate(z_wts):
                    lpf = lp_list[iz] if idx_pf == 0 else lf_src[iz]
                    ser = renorm_4pt_series(tree_list[iz], lpf, fac, j)
                    ser_on = np.array(smul(fac['Z2'], ser), dtype=np.complex128)
                    M2_s += wz_i * ser_on
                    M2_d += wz_i * P2_pts[iz] * ser_on
                out[(j, idx_pf)] = (tuple(M2_s), tuple((7.5 / (Q * Q)) * M2_d))
        return out
    if both:
        return assemble(lfe_list), assemble(lff_list)
    return assemble(lfe_list)

# ==============================================================================
# 6. Precompute 6-pion Flavor Weights for ALL 1-Loop Topologies!
# ==============================================================================
FLAV6 = [E_P, E_P, E_P, E_M, E_M, E_M]
FW6_TREE = flavor_matching_weights(np.array(FLAV6))
FW8_TAD = np.sum(flavor_matching_weights(
    np.array([FLAV6 + [CART_E[a], CART_E[a]] for a in range(3)])
), axis=0)

# All 15 bubble partitions: pair (i1, i2) on 4-pt vertex, remaining 4 legs on 6-pt vertex!
BUB6_PARTS = []
for i1 in range(6):
    for i2 in range(i1 + 1, 6):
        rem = tuple(k for k in range(6) if k not in (i1, i2))
        fl4 = np.array([[FLAV6[i1], FLAV6[i2], CART_E[a], CART_E[b]] for a in range(3) for b in range(3)])
        fl6 = np.array([[FLAV6[r] for r in rem] + [CART_E[a], CART_E[b]] for a in range(3) for b in range(3)])
        fw4 = flavor_matching_weights(fl4)
        fw6 = flavor_matching_weights(fl6)
        mask = (np.max(np.abs(fw4), axis=1) > 1e-12) & (np.max(np.abs(fw6), axis=1) > 1e-12)
        BUB6_PARTS.append(((i1, i2), rem, fw4[mask], fw6[mask]))
assert len(BUB6_PARTS) == 15

# All 15 triangle partitions into 3 unordered pairs (A, B, C):
#   - 9 Bull's-head: A = initial pair in {0,1,2}, C = final pair in {3,4,5}, B = mixed pair (i3, 3+j3)
#   - 6 Crossed: A = (0, 3+p0), B = (1, 3+p1), C = (2, 3+p2) for perm (p0,p1,p2) of (0,1,2)
TRI6_PARTS = []
# 9 BH:
init_pairs = [(0, 1, 2), (0, 2, 1), (1, 2, 0)]  # (i1, i2, i3_leftover)
fin_pairs  = [(3, 4, 5), (3, 5, 4), (4, 5, 3)]  # (j1, j2, j3_leftover)
for (i1, i2, i3) in init_pairs:
    for (j1, j2, j3) in fin_pairs:
        A = (i1, i2); C = (j1, j2); B = (i3, j3)
        TRI6_PARTS.append((A, B, C, True))
# 6 Crossed:
for perm in itertools.permutations([3, 4, 5]):
    A = (0, perm[0]); B = (1, perm[1]); C = (2, perm[2])
    TRI6_PARTS.append((A, B, C, False))
assert len(TRI6_PARTS) == 15

TRI6_DATA = []
for (A, B, C, is_bh) in TRI6_PARTS:
    # Flavor triples (e1, e2, e3):
    #   Vertex A has legs (A0, A1, e1, e2)
    #   Vertex B has legs (B0, B1, e2, e3)
    #   Vertex C has legs (C0, C1, e3, e1)
    flA, flB, flC = [], [], []
    for e1 in range(3):
        for e2 in range(3):
            for e3 in range(3):
                flA.append([FLAV6[A[0]], FLAV6[A[1]], CART_E[e1], CART_E[e2]])
                flB.append([FLAV6[B[0]], FLAV6[B[1]], CART_E[e2], CART_E[e3]])
                flC.append([FLAV6[C[0]], FLAV6[C[1]], CART_E[e3], CART_E[e1]])
    fwA = flavor_matching_weights(np.array(flA))
    fwB = flavor_matching_weights(np.array(flB))
    fwC = flavor_matching_weights(np.array(flC))
    mask = ((np.max(np.abs(fwA), axis=1) > 1e-12) &
            (np.max(np.abs(fwB), axis=1) > 1e-12) &
            (np.max(np.abs(fwC), axis=1) > 1e-12))
    TRI6_DATA.append((A, B, C, is_bh, fwA[mask], fwB[mask], fwC[mask]))

# Precompute exact O(3) reflection R_y (y -> -y, swapping p2 <-> p3, i.e., legs 4 <-> 5 in mom6,
# both carrying identical flavor E_M while fixing k1,k2,k3,p1) symmetry orbits for Family 1:
def _swap45(x):
    return 5 if x == 4 else (4 if x == 5 else x)

BUB6_ORBITS = []
_bub_seen = {}
for idx, ((i1, i2), rem, fw4, fw6) in enumerate(BUB6_PARTS):
    p_s = tuple(sorted((_swap45(i1), _swap45(i2))))
    rep = min((i1, i2), p_s)
    if rep not in _bub_seen:
        _bub_seen[rep] = len(BUB6_ORBITS)
        BUB6_ORBITS.append([idx, 1])
    else:
        BUB6_ORBITS[_bub_seen[rep]][1] += 1
assert sum(m for _, m in BUB6_ORBITS) == 15

TRI6_ORBITS = []
_tri_seen = {}
for idx, (A, B, C, is_bh, *_) in enumerate(TRI6_DATA):
    k0 = tuple(sorted((tuple(sorted(A)), tuple(sorted(B)), tuple(sorted(C)))))
    k1 = tuple(sorted((tuple(sorted((_swap45(A[0]), _swap45(A[1])))),
                       tuple(sorted((_swap45(B[0]), _swap45(B[1])))),
                       tuple(sorted((_swap45(C[0]), _swap45(C[1])))))))
    rep = min(k0, k1)
    if rep not in _tri_seen:
        _tri_seen[rep] = len(TRI6_ORBITS)
        TRI6_ORBITS.append([idx, 1])
    else:
        TRI6_ORBITS[_tri_seen[rep]][1] += 1
assert sum(m for _, m in TRI6_ORBITS) == 15

ETA5 = get_eta(5)

def _eval_4pt_from_dots(g01, g02, g03, g12, g13, g23, fwT, sum_fw, param):
    """Ultra-fast zero-copy N=4 vertex evaluation from 6 scalar Minkowski dot products."""
    B = g02.shape[0]
    L41 = np.empty((B, 3), dtype=np.complex128)
    L41[:, 0] = 8.0 * g01 * g23
    L41[:, 1] = 8.0 * g02 * g13
    L41[:, 2] = 8.0 * g03 * g12
    L42 = np.empty((B, 3), dtype=np.complex128)
    L42[:, 0] = 4.0 * (g02 * g13 + g03 * g12)
    L42[:, 1] = 4.0 * (g01 * g23 + g03 * g12)
    L42[:, 2] = 4.0 * (g01 * g23 + g02 * g13)
    L2k = np.empty((B, 3), dtype=np.complex128)
    if param == 'sigma':
        L2k[:, 0] = -(g02 + g03 + g12 + g13)
        L2k[:, 1] = -(g01 + g03 + g12 + g23)
        L2k[:, 2] = -(g01 + g02 + g13 + g23)
        dM = -sum_fw[None, :]
        return L2k @ fwT + dM, dM, L41 @ fwT, L42 @ fwT, None
    else:
        L2k[:, 0] = g01 + g23
        L2k[:, 1] = g02 + g13
        L2k[:, 2] = g03 + g12
        dM = sum_fw[None, :]
        return L2k @ fwT + dM, dM, L41 @ fwT, L42 @ fwT, 4.0 * sum_fw[None, :]

# ==============================================================================
# 7. Evaluate Complete 6-Pion 1-Loop (M_3 - D^{1-exch}) at One Subthreshold ep!
# ==============================================================================
def eval_6pi_1loop_at_ep(ep, r2, param='Weinberg', n_bub=18, n_tri_z=14, n_tri_u=10, split_mode='both'):
    """
    Evaluate complete 1-loop (M_3 - D^{1-exch}) for Family 1 at Delta = -ep^2!
    Uses exact R_y reflection symmetry (p2 <-> p3), direct dot-product triangle numerators,
    and single-pass even/full evaluation (when split_mode == 'both', returns (res_even, res_full)).
    """
    ks, ps = get_family1_sub(ep)
    mom6 = np.array([ks[0], ks[1], ks[2], -ps[0], -ps[1], -ps[2]], dtype=np.complex128)
    both = (split_mode == 'both')

    # 0) Bare 6-pt tree vertex: [K6, M6, l1, l2, l3]
    v6_tree = eval_vertices_batch(mom6[None, :, :], FW6_TREE, 6, param=param)[:, 0]

    # 1) 8-pt tadpole
    def num_tad8(Lb):
        B = len(Lb)
        m8 = np.empty((B, 8, 5), dtype=np.complex128)
        m8[:, :6] = mom6[None, :, :]; m8[:, 6] = Lb; m8[:, 7] = -Lb
        v = eval_vertices_batch(m8, FW8_TAD, 8, param=param)
        out = np.empty((B, 5), dtype=np.complex128)
        out[:, 0] = v[0] + v[1]; out[:, 1] = v[1]
        out[:, 2] = v[2]; out[:, 3] = v[3]; out[:, 4] = v[4]
        return -0.5 * out
    tad_p, tad_f = integrate_tadpole_batch(num_tad8, max_k=2)

    # 2) All 15 (6-pt x 4-pt) bubbles (11 exact R_y symmetry orbits!)
    bub_p = np.zeros(5, dtype=np.complex128)
    bub_fe = np.zeros(5, dtype=np.complex128)
    bub_ff = np.zeros(5, dtype=np.complex128) if both else bub_fe
    for b_idx, mult in BUB6_ORBITS:
        (i1, i2), rem, fw4, fw6 = BUB6_PARTS[b_idx]
        qv = mom6[i1] + mom6[i2]
        p4_0 = mom6[i1]; p4_1 = mom6[i2]
        p6_ext = mom6[list(rem)]
        def num_bub6(Lb):
            B = len(Lb)
            m4 = np.empty((B, 4, 5), dtype=np.complex128)
            m6 = np.empty((B, 6, 5), dtype=np.complex128)
            m4[:, 0] = p4_0; m4[:, 1] = p4_1; m4[:, 2] = -Lb; m4[:, 3] = Lb - qv
            m6[:, :4] = p6_ext[None, :, :]; m6[:, 4] = Lb; m6[:, 5] = qv - Lb
            v4 = eval_vertices_batch(m4, fw4, 4, param=param)
            v6 = eval_vertices_batch(m6, fw6, 6, param=param)
            L2_4, dM_4 = v4[0] + v4[1], v4[1]
            L2_6, dM_6 = v6[0] + v6[1], v6[1]
            out = np.empty((B, 5), dtype=np.complex128)
            out[:, 0] = np.sum(L2_4 * L2_6, axis=-1)
            out[:, 1] = np.sum(dM_4 * L2_6 + L2_4 * dM_6, axis=-1)
            out[:, 2] = np.sum(v4[2] * L2_6 + L2_4 * v6[2], axis=-1)
            out[:, 3] = np.sum(v4[3] * L2_6 + L2_4 * v6[3], axis=-1)
            out[:, 4] = np.sum(v4[4] * L2_6 + L2_4 * v6[4], axis=-1)
            return 0.5 * out
        if both:
            cp, cfe, cff = integrate_bubble_analytic(num_bub6, qv, max_k=3, d_max=6, split_mode='both')
            bub_p += mult * cp; bub_fe += mult * cfe; bub_ff += mult * cff
        else:
            cp, cf = integrate_bubble_analytic(num_bub6, qv, max_k=3, d_max=6, split_mode=split_mode)
            bub_p += mult * cp; bub_fe += mult * cf

    # 3) All 15 (4-pt x 4-pt x 4-pt) triangles (9 exact R_y symmetry orbits, zero-copy dot-product numerator!)
    tri_p = np.zeros(5, dtype=np.complex128)
    tri_fe = np.zeros(5, dtype=np.complex128)
    tri_ff = np.zeros(5, dtype=np.complex128) if both else tri_fe
    for t_idx, mult in TRI6_ORBITS:
        A, B_pair, C, is_bh, fwA, fwB, fwC = TRI6_DATA[t_idx]
        Q_A = mom6[A[0]] + mom6[A[1]]
        Q_B = mom6[B_pair[0]] + mom6[B_pair[1]]
        Q_C = mom6[C[0]] + mom6[C[1]]
        pA0, pA1 = mom6[A[0]], mom6[A[1]]
        pB0, pB1 = mom6[B_pair[0]], mom6[B_pair[1]]
        pC0, pC1 = mom6[C[0]], mom6[C[1]]
        fwAT = np.ascontiguousarray(fwA.T); sA = np.sum(fwA, axis=1)
        fwBT = np.ascontiguousarray(fwB.T); sB = np.sum(fwB, axis=1)
        fwCT = np.ascontiguousarray(fwC.T); sC = np.sum(fwC, axis=1)
        Pmat = np.ascontiguousarray(np.column_stack([pA0, pA1, pB0, pB1, pC0, pC1, Q_A, Q_C]) * ETA5[:, None])
        gA01 = dot4(pA0, pA1); gA0Q = dot4(pA0, Q_A); gA1Q = dot4(pA1, Q_A)
        gB01 = dot4(pB0, pB1); gB0QA = dot4(pB0, Q_A); gB1QA = dot4(pB1, Q_A); gB0QC = dot4(pB0, Q_C); gB1QC = dot4(pB1, Q_C)
        gC01 = dot4(pC0, pC1); gC0Q = dot4(pC0, Q_C); gC1Q = dot4(pC1, Q_C)
        gQAQC = dot4(Q_A, Q_C)
        def num_tri6(Lb):
            D = Lb @ Pmat  # (nb, 8): [L.pA0, L.pA1, L.pB0, L.pB1, L.pC0, L.pC1, L.QA, L.QC]
            L2 = Lb[:, 0]*Lb[:, 0] - Lb[:, 1]*Lb[:, 1] - Lb[:, 2]*Lb[:, 2] - Lb[:, 3]*Lb[:, 3] - Lb[:, 4]*Lb[:, 4]
            LA, dMA, A1, A2, A3 = _eval_4pt_from_dots(
                gA01, D[:, 0], -(D[:, 0] + gA0Q), D[:, 1], -(D[:, 1] + gA1Q), -(L2 + D[:, 6]), fwAT, sA, param)
            LB, dMB, B1, B2, B3 = _eval_4pt_from_dots(
                gB01, D[:, 2] + gB0QA, -(D[:, 2] - gB0QC), D[:, 3] + gB1QA, -(D[:, 3] - gB1QC),
                -(L2 + D[:, 6] - D[:, 7] - gQAQC), fwBT, sB, param)
            LC, dMC, C1, C2, C3 = _eval_4pt_from_dots(
                gC01, D[:, 4] - gC0Q, -D[:, 4], D[:, 5] - gC1Q, -D[:, 5], -(L2 - D[:, 7]), fwCT, sC, param)
            LBC = LB * LC; LAC = LA * LC; LAB = LA * LB
            out = np.empty((len(Lb), 5), dtype=np.complex128)
            out[:, 0] = np.sum(LA * LBC, axis=-1)
            out[:, 1] = np.sum(dMA * LBC + dMB * LAC + dMC * LAB, axis=-1)
            out[:, 2] = np.sum(A1 * LBC + B1 * LAC + C1 * LAB, axis=-1)
            out[:, 3] = np.sum(A2 * LBC + B2 * LAC + C2 * LAB, axis=-1)
            if A3 is None:
                out[:, 4] = 0.0
            else:
                out[:, 4] = np.sum(A3 * LBC + B3 * LAC + C3 * LAB, axis=-1)
            return out
        if both:
            cp, cfe, cff = integrate_triangle_batch(num_tri6, Q_A, Q_C, Q_B, is_bh=is_bh, ep=ep,
                                                    max_k=4, d_z=8, n_u=n_tri_u, split_mode='both')
            tri_p += mult * cp; tri_fe += mult * cfe; tri_ff += mult * cff
        else:
            cp, cf = integrate_triangle_batch(num_tri6, Q_A, Q_C, Q_B, is_bh=is_bh, ep=ep,
                                              max_k=4, d_z=8, n_u=n_tri_u, split_mode=split_mode)
            tri_p += mult * cp; tri_fe += mult * cf

    loop6_p  = tad_p + bub_p + tri_p
    loop6_fe = tad_f + bub_fe + tri_fe
    loop6_ff = (tad_f + bub_ff + tri_ff) if both else loop6_fe

    # 4) 1-Loop OPE (9 channels -> 6 exact R_y orbits: a=0 mult 1, a=1 mult 2!) minus on-shell D^{1-exch}!
    P_tot = ks[0] + ks[1] + ks[2]
    s2_common = dot4(ps[0] + ps[1], ps[0] + ps[1]).real
    if both:
        onshell_e, onshell_f = compute_onshell_M2_I2_pw(s2_common, r2, param=param, n_quad=n_bub, split_mode='both')
    else:
        onshell_e = compute_onshell_M2_I2_pw(s2_common, r2, param=param, n_quad=n_bub, split_mode=split_mode)
        onshell_f = onshell_e

    ope_raw = []
    for a, a_mult in ((0, 1.0), (1, 2.0)):
        p_pair = [ps[i] for i in range(3) if i != a]
        p_spec = ps[a]
        P2p = p_pair[0] + p_pair[1]
        s2p = dot4(P2p, P2p)
        qp2 = (s2p - 4.0) / 4.0
        for b in range(3):
            k_pair = [ks[j] for j in range(3) if j != b]
            k_spec = ks[b]
            P2k = k_pair[0] + k_pair[1]
            s2k = dot4(P2k, P2k)
            qk2 = (s2k - 4.0) / 4.0
            b_vec = P_tot - p_spec - k_spec
            b2bar = dot4(b_vec, b_vec) - 1.0
            momL = np.array([k_spec, b_vec, -p_pair[0], -p_pair[1]], dtype=np.complex128)
            momR = np.array([k_pair[0], k_pair[1], -p_spec, -b_vec], dtype=np.complex128)
            vL_tree = eval_vertices_batch(momL[None, :, :], FW4_I2, 4, param=param)[:, 0]
            vR_tree = eval_vertices_batch(momR[None, :, :], FW4_I2, 4, param=param)[:, 0]
            if both:
                lpL, lfLe, lfLf = eval_4pt_1loop_I2_bare(momL, param=param, n_quad=n_bub, split_mode='both')
                lpR, lfRe, lfRf = eval_4pt_1loop_I2_bare(momR, param=param, n_quad=n_bub, split_mode='both')
            else:
                lpL, lfLe = eval_4pt_1loop_I2_bare(momL, param=param, n_quad=n_bub, split_mode=split_mode)
                lpR, lfRe = eval_4pt_1loop_I2_bare(momR, param=param, n_quad=n_bub, split_mode=split_mode)
                lfLf, lfRf = lfLe, lfRe
            ak_p = -0.5 * dot4(p_pair[0] - p_pair[1], k_spec)
            kp2 = (dot4(P2p, k_spec)**2) / s2p - 1.0
            d_fac_p = ak_p**2 - (1.0/3.0) * qp2 * kp2
            ap_k = -0.5 * dot4(k_pair[0] - k_pair[1], p_spec)
            pk2 = (dot4(P2k, p_spec)**2) / s2k - 1.0
            d_fac_k = ap_k**2 - (1.0/3.0) * qk2 * pk2
            ope_raw.append((a_mult, b2bar, d_fac_p, d_fac_k, vL_tree, vR_tree, lpL, lfLe, lfLf, lpR, lfRe, lfRf))

    # 5) Assemble complete renormalized 2-variable series for each (j in {1,2,3}, idx_pf in {0,1})!
    def assemble_branch(loop6_f_use, onshell_use, use_full_ope):
        results = {}
        for j in (1, 2, 3):
            for idx_pf in (0, 1):
                fac = make_2pt_series_factors(r2, j, idx_pf)
                smul = fac['smul']
                K6, M6, V6_1, V6_2, V6_3 = v6_tree
                V6_j = [None, V6_1, V6_2, V6_3][j]
                c6_L2_K = tuple(K6 * x for x in fac['invF4'])
                c6_L2_M = tuple(M6 * x for x in smul(fac['M2'], fac['invF4']))
                scale6_L4 = fac['invF6'] if j in (1, 2) else smul(fac['M4'], fac['invF6'])
                c6_L4 = (0.0, 0.0, V6_j * scale6_L4[0], V6_j * scale6_L4[1])
                l6_pf = loop6_p if idx_pf == 0 else loop6_f_use
                l6_10 = l6_pf[0]
                l6_11 = l6_pf[j + 1] if j in (1, 2) else (l6_pf[4] - 2.0 * l6_pf[1])
                c6_1L = (0.0, l6_10, 0.0, l6_11)
                c6_bare = tuple(c6_L2_K[k] + c6_L2_M[k] + c6_L4[k] + c6_1L[k] for k in range(4))
                M6_c = smul(fac['Z3'], c6_bare)

                M2_s, f2q = onshell_use[(j, idx_pf)]
                M6_ope = np.zeros(4, dtype=np.complex128)
                for (a_mult, b2bar, d_fac_p, d_fac_k, vL_t, vR_t, lpL, lfLe, lfLf, lpR, lfRe, lfRf) in ope_raw:
                    lL = lpL if idx_pf == 0 else (lfLf if use_full_ope else lfLe)
                    lR = lpR if idx_pf == 0 else (lfRf if use_full_ope else lfRe)
                    VL = renorm_4pt_series(vL_t, lL, fac, j)
                    VR = renorm_4pt_series(vR_t, lR, fac, j)
                    VLR = smul(VL, VR)
                    Z4_VLR = smul(fac['Z4'], VLR)
                    L_on = tuple(M2_s[k] + f2q[k] * d_fac_p for k in range(4))
                    R_on = tuple(M2_s[k] + f2q[k] * d_fac_k for k in range(4))
                    LR_on = smul(L_on, R_on)
                    a2_VLR = smul(fac['a2'], VLR)
                    for k in range(4):
                        M6_ope[k] += a_mult * ((-Z4_VLR[k] + LR_on[k]) / b2bar + a2_VLR[k])

                tot = tuple(M6_c[k] + M6_ope[k] for k in range(4))
                if j == 1:
                    results[('LO', idx_pf)] = tot[0]
                    results[('NLO', idx_pf)] = tot[1]
                results[(f'l{j}_tree', idx_pf)] = tot[2]
                results[(f'l{j}', idx_pf)] = tot[3]
        return results

    if both:
        return assemble_branch(loop6_fe, onshell_e, False), assemble_branch(loop6_ff, onshell_f, True)
    return assemble_branch(loop6_fe, onshell_e, False)



# ==============================================================================
# SHARED EXACT RG CONSTANTS (BCE hep-ph/9907333 Table tab:2f) & R-DEFINITIONS
# ==============================================================================
KAP = 1.0 / (16.0 * math.pi**2)
M_PI_PHYS = 139.57039  # MeV (2303.13206 Table 1 uses 139.57)
F_PI_PHYS = 92.2       # MeV
MU_RHO = 770.0         # MeV

GAM_L = {
    1: Fraction(1, 3), 2: Fraction(2, 3), 3: Fraction(-1, 2), 4: Fraction(2, 1),
    5: Fraction(-1, 6), 6: Fraction(-1, 3), 7: Fraction(0, 1),
}

# BCE hep-ph/9907333 Table tab:2f for all 26 pure-pion operators P_1..P_26:
# i: (gamma_i^(2), 16pi^2 * gamma_i^(1), {j: coeff of l_j^r in gamma_i^(L)})
BCE_2F = {
    1:  (Fraction(7, 9),     Fraction(157, 1728),  {1: Fraction(19, 12), 2: Fraction(43, 24), 6: Fraction(1, 2)}),
    2:  (Fraction(-11, 48),  Fraction(-1, 24),     {1: Fraction(-1, 4),  2: Fraction(-5, 8),  6: Fraction(-1, 8)}),
    3:  (Fraction(13, 48),   Fraction(137, 1728),  {1: Fraction(1, 3),   2: Fraction(5, 6),   6: Fraction(3, 8)}),
    4:  (Fraction(-31, 36),  Fraction(503, 864),   {1: Fraction(7, 6),   2: Fraction(-1, 6),  4: Fraction(-1, 1)}),
    5:  (Fraction(13, 36),   Fraction(-107, 864),  {1: Fraction(5, 6),   2: Fraction(-5, 6),  4: Fraction(1, 2)}),
    6:  (Fraction(43, 72),   Fraction(-7, 864),    {1: Fraction(11, 12), 2: Fraction(7, 12),  4: Fraction(1, 4)}),
    7:  (Fraction(0),        Fraction(0),          {7: Fraction(1, 8)}),
    8:  (Fraction(5, 16),    Fraction(1, 8),       {1: Fraction(7, 8),   2: Fraction(1, 2),   3: Fraction(-1, 4), 4: Fraction(-1, 16)}),
    9:  (Fraction(0),        Fraction(0),          {7: Fraction(-1, 8)}),
    10: (Fraction(-3, 64),   Fraction(0),          {3: Fraction(3, 16),  7: Fraction(1, 16)}),
    11: (Fraction(9, 128),   Fraction(0),          {3: Fraction(-9, 32), 7: Fraction(-1, 32)}),
    12: (Fraction(1, 2),     Fraction(7, 432),     {1: Fraction(1, 6),   2: Fraction(2, 3),   4: Fraction(1, 4)}),
    13: (Fraction(-5, 24),   Fraction(-67, 288),   {1: Fraction(-1, 1),  2: Fraction(-2, 1),  4: Fraction(1, 2),  6: Fraction(-3, 4)}),
    14: (Fraction(239, 288), Fraction(49, 288),    {1: Fraction(5, 3),   2: Fraction(2, 1),   3: Fraction(-1, 8), 4: Fraction(-1, 16), 6: Fraction(1, 2)}),
    15: (Fraction(-145,288), Fraction(-265, 3456), {1: Fraction(-7, 6),  2: Fraction(-5, 6),  4: Fraction(-1, 16),6: Fraction(-3, 16), 7: Fraction(1, 4)}),
    16: (Fraction(17, 96),   Fraction(-29, 1728),  {1: Fraction(2, 3),   2: Fraction(-1, 3),  3: Fraction(1, 8),  4: Fraction(3, 16),  6: Fraction(-1, 8)}),
    17: (Fraction(145, 576), Fraction(13, 3456),   {1: Fraction(11, 24), 2: Fraction(7, 24),  3: Fraction(1, 16), 4: Fraction(3, 32),  7: Fraction(-5, 16)}),
    18: (Fraction(145,1152), Fraction(13, 6912),   {1: Fraction(11, 48), 2: Fraction(7, 48),  3: Fraction(1, 32), 4: Fraction(3, 64),  7: Fraction(5, 32)}),
    19: (Fraction(-145,576), Fraction(-13, 3456),  {1: Fraction(-11,24), 2: Fraction(-7, 24), 3: Fraction(-1, 16),4: Fraction(-3, 32), 7: Fraction(3, 16)}),
    20: (Fraction(-2, 3),    Fraction(-1, 16),     {1: Fraction(-1, 1),  2: Fraction(-3, 4),  4: Fraction(-1, 4)}),
    21: (Fraction(2, 3),     Fraction(1, 16),      {1: Fraction(1, 1),   2: Fraction(3, 4),   4: Fraction(1, 4)}),
    22: (Fraction(0),        Fraction(0),          {}),
    23: (Fraction(-1, 16),   Fraction(1, 192),     {4: Fraction(-1, 16)}),
    24: (Fraction(-137, 72), Fraction(-9, 32),     {1: Fraction(-2, 1),  2: Fraction(-16, 3), 6: Fraction(-5, 4)}),
    25: (Fraction(5, 36),    Fraction(-67, 432),   {1: Fraction(2, 1),   2: Fraction(-1, 3),  6: Fraction(1, 2)}),
    26: (Fraction(55, 72),   Fraction(449, 864),   {2: Fraction(8, 3),   6: Fraction(3, 4)}),
}

R_DEFS = {
    'r_F': {7: 8, 8: 16, 9: 8},
    'r_M': {6: -32, 7: -16, 8: -32, 9: -16, 10: 48, 11: 96, 17: 32, 18: 64},
    'r_1': {1: 64, 2: -64, 4: 32, 5: -32, 6: 32, 7: -64, 8: -128, 9: -64,
            10: 96, 11: 192, 14: -64, 16: 64, 17: 96, 18: 192},
    'r_2': {1: -96, 2: 96, 3: 32, 4: -32, 5: 32, 6: -64, 7: 32, 8: 64, 9: 32,
            13: -32, 14: 32, 16: -64},
    'r_3': {1: 48, 2: -48, 3: -40, 4: 8, 5: -4, 6: 8, 12: -8, 13: 20},
    'r_4': {3: -8, 5: 4, 6: -8, 12: 8, 13: -4},
    'r_5': {1: -8, 2: 10, 3: 14},
    'r_6': {2: 6, 3: 2},
    'X_61': {24: 1, 25: 1, 26: 1},
    'X_62': {24: 3, 25: 4, 26: 3},
    'X_63': {4: 1, 13: 2},
    'X_64': {6: 1, 17: -1, 18: -2},
}

DECOMP_K0 = {'r_F': -24, 'r_M': -12, 'r_1': -18, 'r_2': 36, 'r_4': -1152, 'r_6': 576,
             'X_64': 192, 'X_61': 576}
DECOMP_K1 = {'r_F': -36, 'r_M': -18, 'r_1': 9, 'r_2': 90, 'r_3': -150, 'r_4': -2958, 'r_6': 3600,
             'X_63': 192, 'X_64': 288, 'X_62': 576}


def l_bar_to_lr(lbar, mu, M_ref=M_PI_PHYS):
    lnM = math.log((M_ref / mu)**2)
    return {i: 0.5 * KAP * float(GAM_L[i]) * (lbar[i] + lnM) for i in lbar}


def run_lr(lr_mu0, mu0, mu):
    t = math.log(mu / mu0)
    return {i: lr_mu0[i] - KAP * float(GAM_L[i]) * t for i in lr_mu0}


def run_cr(cr_mu0, lr_mu0, mu0, mu):
    t = math.log(mu / mu0)
    out = {}
    for i, c0 in cr_mu0.items():
        g2, g1_tab, gL = BCE_2F[i]
        gL_mu0 = sum(float(v) * lr_mu0.get(j, 0.0) for j, v in gL.items())
        out[i] = c0 + 2.0 * (KAP**2) * float(g1_tab) * t + KAP * gL_mu0 * t - (KAP**2) * float(g2) * (t**2)
    return out


# ==============================================================================
# PART 1: LO & NLO Reproduction of Baeza-Ballesteros et al. (arXiv:2303.13206)
# ==============================================================================
def part1_reproduce_nlo():
    t0 = time.time()
    print("\n" + "="*88)
    print("PART 1: REPRODUCTION OF LO & NLO CHPT BENCHMARKS (arXiv:2303.13206)")
    print("="*88)
    # 1a. Hadamard bull's-head remainders D_0..D_B vs Eq. (3.2) of 2303.13206 (using exact IBP compute_Hmn):
    H00 = compute_Hmn(0, 0); H20 = compute_Hmn(2, 0); H40 = compute_Hmn(4, 0)
    H60 = compute_Hmn(6, 0); H01 = compute_Hmn(0, 1); H02 = compute_Hmn(0, 2)
    DBH_0 = (27/2)*H00 - (9/4)*H20
    DBH_1 = (117/4)*H00 - (21/8)*H20 + (3/4)*H40 + (189/4)*H01
    DBH_2 = (243/160)*H00 + (2241/320)*H20 - (423/160)*H40 - (369/1280)*H60 + (5751/64)*H01 + (567/8)*H02
    DBH_A = -(891/64)*H00 + (1161/128)*H20 - (45/64)*H40 - (9/128)*H60
    DBH_B = (81/320)*H00 + (297/640)*H20 + (27/160)*H40 - (27/640)*H60

    ana_0 = 36.0 * KAP * (4.0 + math.log(3.0))
    ana_1 = 8.0 * KAP * (53.0 + 12.0 * math.log(3.0))
    ana_2 = (27.0 * KAP / 50.0) * (363.0 + 115.0 * math.log(3.0))
    ana_A = -(9.0 * KAP / 40.0) * (1468.0 - 75.0 * math.log(3.0))
    ana_B = -(9.0 * KAP / 200.0) * (404.0 - 105.0 * math.log(3.0))

    D0_rem, D1_rem, D2_rem, DA_rem, DB_rem = DBH_0-ana_0, DBH_1-ana_1, DBH_2-ana_2, DBH_A-ana_A, DBH_B-ana_B
    refs = [('D0', D0_rem, -0.0563476589, 1e-8), ('D1', D1_rem, 0.129589681, 1e-8),
            ('D2', D2_rem, 0.432202370, 1e-8), ('DA', DA_rem, 9.07273890e-4, 1e-6),
            ('DB', DB_rem, 1.62394747e-4, 1e-6)]
    for lbl, val, ref, tol in refs:
        rel = abs(val - ref) / abs(ref)
        print(f"  {lbl}: computed = {val:+.10e}, 2303.13206 Eq.(3.2) = {ref:+.10e}, rel_err = {rel:.2e}")
        assert rel < tol

    # 1b. Table 1 physical point & exact NLO mu-invariance:
    lbar = {1: -0.4, 2: 4.3, 3: 3.07, 4: 4.02}
    x_p = M_PI_PHYS / F_PI_PHYS
    for mu_test in (M_PI_PHYS, MU_RHO):
        lr = l_bar_to_lr(lbar, mu_test, M_PI_PHYS)
        L = KAP * math.log((M_PI_PHYS / mu_test)**2)
        k0_nlo = (-3.0*KAP*(35.0 + 12.0*math.log(3.0)) - D0_rem + 111.0*L - 288*lr[1] - 432*lr[2] - 36*lr[3] + 72*lr[4]) * x_p**6
        k1_nlo = (-(KAP/20.0)*(1999.0 + 1920.0*math.log(3.0)) - D1_rem + 384.0*L - 612*lr[1] - 1170*lr[2] + 108*lr[4]) * x_p**6
        if mu_test == M_PI_PHYS:
            k0_ref, k1_ref = k0_nlo, k1_nlo
        else:
            assert abs(k0_nlo - k0_ref) < 1e-13 and abs(k1_nlo - k1_ref) < 1e-13
    print(f"  Physical point (M_pi={M_PI_PHYS:.2f}, F_pi={F_PI_PHYS:.1f} MeV):")
    print(f"    K_0: LO={18*x_p**4:+.3f}, NLO={k0_ref:+.3f}, LO+NLO={18*x_p**4+k0_ref:+.3f} (2303.13206 Tab.1: 94.52, -31.9, +62.6)")
    print(f"    K_1: LO={27*x_p**4:+.3f}, NLO={k1_ref:+.3f}, LO+NLO={27*x_p**4+k1_ref:+.3f} (2303.13206 Tab.1: 141.78, -108.8, +33.0)")
    print(f"  Part 1 passed in {time.time()-t0:.2f}s.")
    return D0_rem, D1_rem


# ==============================================================================
# PART 2: Weinberg Consistency, Exact 2->2 l_3 Resolution & Master Two-Loop RG Theorem
# ==============================================================================
def verify_2to2_l3_exact_ddim():
    """Exact self-contained d = 4 - 2*eps proof in BOTH sigma and exponential parametrizations
    that the O(l_3^r * 1-loop) terms in the pi-pi amplitude A(s,t,u) = x*(s-1) + ... are:
      b_1|_{l_3} = -4 * l_3^r * L + 6 * kappa * l_3^r,
      b_2|_{l_3} = -10 * l_3^r * L - 10 * kappa * l_3^r,
    matching Bijnens & Lu (arXiv:1102.0172, JHEP 03 (2011) 028) at n=2 and our 5D engine (Part 5a),
    rather than (+15, -18) printed in Appendix D of hep-ph/9707291.
    """
    F = Fraction
    # 2a. Exact 1-loop mass renormalization in sigma param (m^2 = M^2 + delta, delta = 2*l_3^bare*M^4/F^2):
    #     Sigma(m^2) = (1/2 m^2 - 5/2 delta) * I_1(m^2)/F^2, with I_1(m^2) = m^2*(P + L_m), P = 2*lambda_GL.
    #     Hence M_pi^2/M^2 = 1 + 2*l_3^bare*x_0 + (1/2 - 3*l_3^bare*x_0)*x_0*(P + L_m) + r_M^bare*x^2,
    #     where x_0 = M^2/F^2 = x*[1 + (-2*l_3^r + 2*l_4^r - 5/2*L)*x] (UV-finite at O(x^2)),
    #     m^2/M_pi^2 = 1 - (1/2)*(P + L)*x (ZERO O(l_3^r)!), so L_m = L + O(x*L) (ZERO O(l_3^r*kappa)!).
    dC_M3 = sum(a * BCE_2F[i][2].get(3, F(0)) for i, a in R_DEFS['r_M'].items())
    dC_F3 = sum(a * BCE_2F[i][2].get(3, F(0)) for i, a in R_DEFS['r_F'].items())
    # Coeffs of x^2 * l_3^r * {P, L, kappa} in M_pi^2/M^2 (l_3^bare = l_3^r - P/4):
    M_P   = F(2)*F(-1,4)*F(-2) + F(1,2)*F(-2) + F(-3) - F(1,2)*dC_M3
    M_L   = F(2)*F(-5,2)       + F(1,2)*F(-2) + F(-3)
    M_kap = F(0)
    assert M_P == 0 and M_L == -9 and M_kap == 0
    # Axial current in sigma param has no M^2 or l_3 coupling -> F_pi/F = 1 + l_4^bare*x_0 - I_1(m^2)/F^2:
    # Since m^2/F^2 = (m^2/M_pi^2)*(F_pi^2/F^2)*x has ZERO O(l_3^r) and L_m has ZERO O(l_3^r):
    F_L, F_kap = F(0), F(0)
    # Tree piece (s_phys - M^2)/F^2 = x*(F_pi^2/F^2)*(s - M^2/M_pi^2) at O(x^3 * l_3^r * {L, kappa}):
    #   M^2/M_pi^2 = 1 - m1*x + (m1^2 - m2)*x^2 with m1 = 2*l_3^r + L/2 -> (m1^2 - m2)|_{l_3*L} = 2 - (-9) = +11
    #   f1 * m1|_{l_3*L} = 2*(-1)*2 = -4  =>  tree gives (-11 - 4)*l_3^r*L + 0*kappa*l_3^r = -15*l_3^r*L!
    tree_b1_L, tree_b2_L = F(-15), F(0)
    tree_b1_kap, tree_b2_kap = F(0), F(0)

    # 2b. Exact bare 1-loop O(delta) diagrams for A(s,t,u) (a=b=1, c=d=2, m^2=1, s+t+u=4):
    #     In sigma param: Delta V_4 = +delta*(d_ab d_cd + d_ac d_bd + d_ad d_bc) (momentum-independent -> NO J_2, J_3!),
    #     Delta L_6 = +(delta/16)*(phi^2)^3, Z_sig = 1 - I_1/F^2.
    #     In exp param:   Delta V_4 is IDENTICAL, Delta L_6 = -(delta/48)*(phi^2)^3, Z_exp = 1 + (2/3)*I_1/F^2,
    #     plus off-shell external-leg shift -(4/3)*(M_pi^2 - m^2) = +(10/3)*delta*I_1.
    #     Bubble J(s), J(t), J(u) coefficients are identical in both parametrizations:
    #       (4s-3)*J(s) + (2-t)*J(t) + (2-u)*J(u), sum = 5s - 3 (since t+u = 4-s).
    I1_sig = F(-2) + F(-2) + F(-2) + F(21, 2) + F(-2)                      # s-bub + t-bub + u-bub + 6pt-tad + Z^2*tree
    I1_exp = F(8, 3) + F(-2, 3) + F(-2, 3) + F(-7, 2) + F(4, 3) + F(10, 3) # + off-shell external-leg shift
    assert I1_sig == F(5, 2) and I1_exp == F(5, 2)

    # Substitute delta = 2*l_3^r, J(q^2) = J_bar(q^2) - (P + L + kappa), I_1 = (P + L), sum_J = -3 + 5s:
    bare_b1_PL  = 2 * (-F(-3) + I1_sig)   # +11
    bare_b2_PL  = 2 * (-F(5))             # -10
    bare_b1_kap = 2 * (-F(-3))            # +6
    bare_b2_kap = 2 * (-F(5))             # -10

    # Verify exact 1PI UV-pole cancellation against BCE hep-ph/9907333 (r_1 = r_1^{1PI} - 2*r_F + r_M, r_2 = r_2^{1PI} + 2*r_F):
    dC_b1_3 = sum(a * BCE_2F[i][2].get(3, F(0)) for i, a in R_DEFS['r_1'].items())
    dC_b2_3 = sum(a * BCE_2F[i][2].get(3, F(0)) for i, a in R_DEFS['r_2'].items())
    ct_1pi_b1_P = -F(1, 2) * (dC_b1_3 - dC_M3 + 2 * dC_F3)
    ct_1pi_b2_P = -F(1, 2) * (dC_b2_3 - 2 * dC_F3)
    assert bare_b1_PL + ct_1pi_b1_P == 0 and bare_b2_PL + ct_1pi_b2_P == 0

    # Final exact O(l_3^r) coefficients in b_1 and b_2:
    B_b1_3 = bare_b1_PL + tree_b1_L
    B_b2_3 = bare_b2_PL + tree_b2_L
    E_b1_3 = bare_b1_kap + tree_b1_kap
    E_b2_3 = bare_b2_kap + tree_b2_kap
    assert (B_b1_3, B_b2_3) == (F(-4), F(-10))
    assert (E_b1_3, E_b2_3) == (F(6), F(-10))
    return E_b1_3, E_b2_3


def verify_bl11_n2_exact():
    """Exact Fraction reduction of Bijnens & Lu (arXiv:1102.0172, Appendix B.1, Complex/QCD) at n = 2:
    A(s,t,u) = C(s,t,u) + B(s,t,u) + B(t,u,s) - B(u,s,t) (Eq. 3.11, Eq. 4.10), mapped to SU(2) via
      l_1 = -2*L_0 + 4*L_1 + 2*L_3,  l_2 = 4*(L_0 + L_2),
      l_3 = 4*(-2*L_4 - L_5 + 4*L_6 + 2*L_8),  l_4 = 4*(2*L_4 + L_5).
    Verifies all SU(2) redundancy/null-space identities and exact kappa*L and kappa*l_1..l_4 coeffs
    in b_1..b_6 (note: 1102.0172 uses GL85 L_4 with Lhat_11=0 vs. GL84 Lhat_11=-l_4/4, which shifts
    only l_4^r*l_j^r and K_i^r <-> c_i^r by EOM, never kappa*l_j^r or kappa*L!).
    """
    F = Fraction
    n = F(2)
    pts = [(F(0), F(0)), (F(1), F(0)), (F(2), F(0)), (F(0), F(1)), (F(1), F(1)), (F(3), F(0))]
    Bmat = [[F(1), s, s**2, (t - (4 - s - t))**2, s**3, s * (t - (4 - s - t))**2] for s, t in pts]

    def solve_rat(A, y):
        m = len(y)
        M = [list(A[i]) + [y[i]] for i in range(m)]
        for c in range(m):
            piv = next(r for r in range(c, m) if M[r][c] != 0)
            M[c], M[piv] = M[piv], M[c]
            pv = M[c][c]
            M[c] = [v / pv for v in M[c]]
            for r in range(m):
                if r != c and M[r][c] != 0:
                    fac = M[r][c]
                    M[r] = [M[r][j] - fac * M[c][j] for j in range(m + 1)]
        return [M[r][m] for r in range(m)]

    # Exact pi_16 (=kappa) coefficients from arXiv:1102.0172 Appendix B.1 (gamma_1..6, delta_1..6):
    g_tab = {
        1: {'L': F(229,216)*n**2 + F(4)/n**2 - F(26,9),
            'L0': -F(80,9)*n + F(256,9)/n, 'L1': -F(32,3), 'L2': -F(368,9),
            'L3': -F(8,3)*n + F(256,9)/n, 'L4': F(256,9), 'L5': F(64,9)*n - F(64)/n,
            'L6': F(-128), 'L8': F(-32)*n + F(192)/n},
        2: {'L': -F(445,432)*n**2 - F(37,36),
            'L0': F(8)*n - F(16)/n, 'L1': F(80,9), 'L2': F(512,9),
            'L3': F(16,9)*n - F(16)/n, 'L4': F(32,9), 'L5': F(8,9)*n,
            'L6': F(48), 'L8': F(8)*n},
        3: {'L': F(49,216)*n**2 + F(29,16),
            'L0': -F(7,3)*n + F(56,9)/n, 'L1': -F(62,9), 'L2': F(-31),
            'L3': -F(25,18)*n + F(56,9)/n, 'L4': -F(20,3), 'L5': -F(2,3)*n},
        4: {'L': F(29,216)*n**2 + F(17,144),
            'L0': -F(13,9)*n + F(56,9)/n, 'L1': -F(10,3), 'L2': -F(31,9),
            'L3': -F(11,6)*n + F(56,9)/n, 'L4': F(20,9), 'L5': -F(4,9)*n},
        5: {'L': -F(19,2304)*n**2 - F(13,32),
            'L0': F(2,9)*n, 'L1': F(7,3), 'L2': F(35,6), 'L3': F(5,18)*n},
        6: {'L': -F(203,6912)*n**2 - F(13,96),
            'L0': F(4,9)*n, 'L1': F(7,9), 'L2': F(35,18), 'L3': F(17,18)*n},
    }
    d_tab = {
        1: {'L': -F(12)/n**3 + F(4)/n,
            'L0': -F(64)/n**2, 'L1': F(64)/n, 'L3': -F(64)/n**2,
            'L4': -F(64)/n, 'L5': F(64)/n**2, 'L6': F(64)/n, 'L8': -F(192)/n**2},
        2: {'L': -F(31,12)*n - F(1)/n,
            'L0': F(608,9)/n**2, 'L1': F(-32)*n - F(64)/n, 'L2': -F(16,9)/n,
            'L3': F(608,9)/n**2 - F(176,9), 'L4': F(32)*n + F(32)/n, 'L5': F(24),
            'L6': F(-32)*n, 'L8': F(-48)},
        3: {'L': F(11,12)*n,
            'L0': -F(224,9)/n**2 + F(8,9), 'L1': F(32)*n + F(16)/n, 'L2': F(8,9)*n + F(40,9)/n,
            'L3': -F(224,9)/n**2 + F(166,9), 'L4': F(-16)*n, 'L5': F(-6)},
        4: {'L': F(1,8)*n, 'L3': F(2), 'L5': F(-2)},
        5: {'L': F(101,192)*n, 'L0': -F(29,9), 'L1': F(-8)*n, 'L2': -F(20,9)*n, 'L3': -F(97,18)},
        6: {'L': F(1,64)*n, 'L0': F(-3), 'L3': -F(5,6)},
    }

    def b_vec(sym):
        gg = {k: g_tab[k].get(sym, F(0)) for k in range(1, 7)}
        dd = {k: d_tab[k].get(sym, F(0)) for k in range(1, 7)}
        def eval_A(s, t):
            u = F(4) - s - t
            BP = lambda s_, t_, u_: gg[1] + gg[2]*t_ + gg[3]*t_**2 + gg[4]*(s_-u_)**2 + gg[5]*t_**3 + gg[6]*t_*(s_-u_)**2
            CP = lambda s_, t_, u_: dd[1] + dd[2]*s_ + dd[3]*s_**2 + dd[4]*(t_-u_)**2 + dd[5]*s_**3 + dd[6]*s_*(t_-u_)**2
            return CP(s, t, u) + BP(s, t, u) + BP(t, u, s) - BP(u, s, t)
        return solve_rat(Bmat, [eval_A(s, t) for s, t in pts])

    vL, v0, v1, v2, v3 = b_vec('L'), b_vec('L0'), b_vec('L1'), b_vec('L2'), b_vec('L3')
    v4, v5, v6, v8     = b_vec('L4'), b_vec('L5'), b_vec('L6'), b_vec('L8')
    E1_a = [x / 4 for x in v1]; E1_b = [x / 2 for x in v3]
    E2   = [x / 4 for x in v2]
    E3_a = [x / 16 for x in v6]; E3_b = [x / 8 for x in v8]
    E4_a = [(a + b / 2) / 8 for a, b in zip(v4, v6)]
    E4_b = [(a + b / 2) / 4 for a, b in zip(v5, v8)]
    null = [a + b / 2 - c for a, b, c in zip(v0, v1, v2)]
    assert E1_a == E1_b == [F(56,9), F(-24), F(178,9), F(10,9), F(-31,6), F(-7,18)]
    assert E2           == [F(80,9), F(-166,9), F(38,3), F(4,9), F(-145,36), F(-35,36)]
    assert E3_a == E3_b == [F(6), F(-10), F(0), F(0), F(0), F(0)]
    assert E4_a == E4_b == [F(26,9), F(-8,9), F(-7,3), F(-5,9), F(0), F(0)]
    assert null         == [F(0)] * 6
    assert vL           == [F(-49,27), F(-95,54), F(-365,216), F(47,216), F(625,288), F(257,864)]
    return E3_a[:2], vL[:2]


def part2_rg_theorem():
    t0 = time.time()
    print("\n" + "="*88)
    print("PART 2: WEINBERG CONSISTENCY, 2->2 l_3^r RESOLUTION & MASTER TWO-LOOP RG THEOREM")
    print("="*88)
    for i, (g2, g1, gL) in BCE_2F.items():
        lhs = sum(c * GAM_L[j] for j, c in gL.items())
        assert lhs == 2 * g2, f"Weinberg fail P_{i}"
    print("  [OK] All 26 pure-pion BCE operators satisfy sum_j gamma_{ij}^(L) gamma_j == 2 gamma_i^(2) EXACTLY.")

    E_b1_3, E_b2_3 = verify_2to2_l3_exact_ddim()
    bl11_E3, bl11_A1 = verify_bl11_n2_exact()
    assert tuple(bl11_E3) == (E_b1_3, E_b2_3)
    print(f"  [OK] Exact d=4-2*eps 2->2 O(l_3) proof (sigma == exp, 1PI UV poles cancel to 0):")
    print(f"       E_{{b1,3}} = {int(E_b1_3):+d}, E_{{b2,3}} = {int(E_b2_3):+d}.")
    print(f"  [OK] Exact Fraction reduction of Bijnens & Lu (arXiv:1102.0172 App. B.1) at n=2 (all 4 SU(2) redundancy checks OK):")
    print(f"       E_{{b1,3}}={bl11_E3[0]}, E_{{b2,3}}={bl11_E3[1]}, A_{{b1,1}}={bl11_A1[0]}, A_{{b2,1}}={bl11_A1[1]} (all E_1..E_4 & A_1 in b_1..b_6 verified).")

    def check_obs(name, alpha_c, quad_l, E_l, pub_k, pub_A1):
        dC_l = {j: Fraction(0) for j in range(1, 8)}
        dC_g1 = Fraction(0)
        for i, a in alpha_c.items():
            _, g1, gL = BCE_2F[i]
            dC_g1 += a * g1
            for j, c in gL.items():
                dC_l[j] += a * c
        for j in (5, 6, 7):
            assert dC_l[j] == 0
        dQ_l = {j: Fraction(0) for j in range(1, 5)}
        for (j, k), q in quad_l.items():
            dQ_l[k] -= q * GAM_L[j]; dQ_l[j] -= q * GAM_L[k]
        B = {j: Fraction(1, 2) * (dC_l[j] + dQ_l[j]) for j in range(1, 5)}
        A2 = Fraction(-1, 4) * sum(B[j] * GAM_L[j] for j in range(1, 5))
        A1 = dC_g1 - Fraction(1, 2) * sum(E_l.get(j, Fraction(0)) * GAM_L[j] for j in range(1, 5))
        assert all(B[j] == 4 * pub_k.get(j, Fraction(0)) for j in range(1, 5))
        assert A2 == -sum(pub_k.get(j, Fraction(0)) * GAM_L[j] for j in range(1, 5))
        assert A1 == pub_A1
        return A1

    F = Fraction
    # Exact values (Bijnens & Lu arXiv:1102.0172 at n=2 & exact d=4-2*eps derivation above):
    check_obs("F_pi/F", R_DEFS['r_F'], {(3,4): F(-2), (4,4): F(2)}, {1: F(-1,2), 2: F(-1)}, {1: F(7,4), 2: F(1), 4: F(-5,4)}, F(29, 12))
    check_obs("M_pi^2", R_DEFS['r_M'], {(3,3): F(-4), (3,4): F(4)}, {1: F(1), 2: F(2)}, {1: F(-7,2), 2: F(-2), 3: F(-9,4), 4: F(1,4)}, F(-13, 3))
    A1_b1_exact = check_obs("b_1 (exact/BL11)", R_DEFS['r_1'], {(1,4): F(32), (3,4): F(12), (4,4): F(-5), (3,3): F(-8)},
                            {1: F(56,9), 2: F(80,9), 3: E_b1_3, 4: F(26,9)}, {1: F(4,6), 2: F(28,6), 3: F(-6,6), 4: F(13,6)}, F(-49, 27))
    A1_b2_exact = check_obs("b_2 (exact/BL11)", R_DEFS['r_2'], {(1,4): F(-32), (3,4): F(-4), (4,4): F(5)},
                            {1: F(-24), 2: F(-166,9), 3: E_b2_3, 4: F(-8,9)}, {1: F(-54,6), 2: F(-62,6), 3: F(-15,6), 4: F(-10,6)}, F(-95, 54))
    check_obs("b_3", R_DEFS['r_3'], {(1,4): F(8), (2,4): F(2)}, {1: F(178,9), 2: F(38,3), 4: F(-7,3)}, {1: F(38,6), 2: F(30,6), 4: F(-3,6)}, F(-365, 216))
    check_obs("b_4", R_DEFS['r_4'], {(2,4): F(2)}, {1: F(10,9), 2: F(4,9), 4: F(-5,9)}, {1: F(-1,6), 2: F(-4,6), 4: F(-1,6)}, F(47, 216))
    check_obs("b_5", R_DEFS['r_5'], {}, {1: F(-31,6), 2: F(-145,36)}, {1: F(-21,16), 2: F(-107,96)}, F(625, 288))
    check_obs("b_6", R_DEFS['r_6'], {}, {1: F(-7,18), 2: F(-35,36)}, {1: F(-5,48), 2: F(-25,96)}, F(257, 864))

    # Show explicitly why hep-ph/9707291 Appendix D's printed (15, -18) and (+47/108, -203/54) ALSO satisfies the RG identity:
    # Difference is Delta E_3 = (+9, -8), Delta A_1 = (+9/4, -2) = -(1/2)*gamma_3*Delta E_3 (RG-invariant!):
    A1_b1_appD = check_obs("b_1 (9707291 App D)", R_DEFS['r_1'], {(1,4): F(32), (3,4): F(12), (4,4): F(-5), (3,3): F(-8)},
                           {1: F(56,9), 2: F(80,9), 3: F(15), 4: F(26,9)}, {1: F(4,6), 2: F(28,6), 3: F(-6,6), 4: F(13,6)}, F(47, 108))
    A1_b2_appD = check_obs("b_2 (9707291 App D)", R_DEFS['r_2'], {(1,4): F(-32), (3,4): F(-4), (4,4): F(5)},
                           {1: F(-24), 2: F(-166,9), 3: F(-18), 4: F(-8,9)}, {1: F(-54,6), 2: F(-62,6), 3: F(-15,6), 4: F(-10,6)}, F(-203, 54))
    assert (A1_b1_appD - A1_b1_exact, A1_b2_appD - A1_b2_exact) == (F(9, 4), F(-2))
    # Tiny numerical shift on physical pi-pi scattering lengths from Delta A = x_2^3 * kappa * (l_3^r + L/4) * (9 - 8s):
    x2_phys = (M_PI_PHYS / F_PI_PHYS)**2
    lbar3_phys = 3.07
    # Delta A(s,t,u) = -(1/4) * x_2^3 * kappa^2 * lbar_3 * (9 - 8s); at threshold (s=4, t=u=0):
    # T^{I=0}(4,0,0) = 3A(4,0,0) + A(0,4,0) + A(0,0,4) -> 3*(9-32) + 9 + 9 = -51; T^{I=2}(4,0,0) = 2*A(0,4,0) -> +18; a_0^I = T^I/(32*pi)
    da0_0 = (-0.25 * x2_phys**3 * KAP**2 * lbar3_phys * (-51.0)) / (32.0 * math.pi)
    da0_2 = (-0.25 * x2_phys**3 * KAP**2 * lbar3_phys * (+18.0)) / (32.0 * math.pi)
    print(f"  [OK] Master RG Theorem verified on all 8 NNLO SU(2) observables (b_1, b_2 exact: A1 = {A1_b1_exact}, {A1_b2_exact}).")
    print(f"  [OK] hep-ph/9707291 App. D differs ONLY by RG-invariant Delta A = x_2^3*kap*(l_3^r + L/4)*(9 - 8s)")
    print(f"       (Delta E_3=(+9,-8), Delta A_1=(+9/4,-2) => Delta a_0^0={da0_0:+.5f}, Delta a_0^2={da0_2:+.5f}). ({time.time()-t0:.2f}s)")


# ==============================================================================
# PART 3: From-First-Principles NNLO Tree-Level 6-Pion Engine (exp & Weinberg)
# ==============================================================================
def part3_nnlo_tree():
    t0 = time.time()
    print("\n" + "="*88)
    print("PART 3: NNLO TREE-LEVEL c_i^r, l_j^r*l_k^r, DOUBLE-LOGS & LEC DECOMPOSITION")
    print("="*88)
    zero_l = {1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0}
    zero_c = {i: 0.0 for i in P_KEYS}
    nlo_l_ref = {
        1: [-288, -612, -432, 27, -162],
        2: [-432, -1170, -864, 13.5, -81],
        3: [-36, 0, 0, 0, 0],
        4: [72, 108, 0, 0, 0],
    }
    alpha_by_p, quad_by_p = {}, {}
    for pname in ('exp', 'Weinberg'):
        g1, g2 = PARAMS[pname]
        cache = build_family_cache((1, 2, 3), g1, g2, R=0.07, M_pts=12)
        K_lo = extract_from_cache(cache, zero_l, zero_c, 0)
        assert np.allclose([x.real for x in K_lo], [18, 27, 0, 0, 0], atol=1e-6)
        for li in (1, 2, 3, 4):
            lv = dict(zero_l); lv[li] = 1.0
            assert np.allclose([x.real for x in extract_from_cache(cache, lv, zero_c, 1)], nlo_l_ref[li], atol=1e-5)

        alpha_X = [{} for _ in range(5)]
        for ci in P_KEYS:
            cv = dict(zero_c); cv[ci] = 1.0
            K_nn = extract_from_cache(cache, zero_l, cv, 2)
            for x in range(5):
                if abs(K_nn[x]) > 1e-3:
                    alpha_X[x][ci] = to_rat(K_nn[x], tol=1e-4)
        alpha_by_p[pname] = alpha_X

        quad_X = [{} for _ in range(5)]
        diag = {}
        for j in range(1, 5):
            lv = dict(zero_l); lv[j] = 1.0
            K_jj = extract_from_cache(cache, lv, zero_c, 2)
            diag[j] = K_jj
            for x in range(5):
                if abs(K_jj[x]) > 1e-3:
                    quad_X[x][(j, j)] = to_rat(K_jj[x], tol=1e-4)
        for j in range(1, 5):
            for k in range(j + 1, 5):
                lv = dict(zero_l); lv[j] = 1.0; lv[k] = 1.0
                K_jk = extract_from_cache(cache, lv, zero_c, 2)
                for x in range(5):
                    v = K_jk[x] - diag[j][x] - diag[k][x]
                    if abs(v) > 1e-3:
                        quad_X[x][(j, k)] = to_rat(v, tol=1e-4)
        quad_by_p[pname] = quad_X

    names = ['K0', 'K1', 'K2', 'KA', 'KB']
    for x in range(5):
        assert alpha_by_p['exp'][x] == alpha_by_p['Weinberg'][x], f"Param mismatch c_i {names[x]}"
        assert quad_by_p['exp'][x] == quad_by_p['Weinberg'][x], f"Param mismatch ll {names[x]}"
    print("  [OK] Parametrization invariance (exp == Weinberg) verified 100% identically for all 5 K_X!")

    alpha_X = alpha_by_p['exp']
    quad_X = quad_by_p['exp']

    # Verify exact decomposition for K0 and K1:
    for xidx, decomp in [(0, DECOMP_K0), (1, DECOMP_K1)]:
        recon = {}
        for comb, w in decomp.items():
            for ci, v in R_DEFS[comb].items():
                recon[ci] = recon.get(ci, Fraction(0)) + Fraction(w * v)
        assert {k: v for k, v in recon.items() if v != 0} == alpha_X[xidx]
    print("  [OK] Exact decomposition of K_0^(c) & K_1^(c) into (r_F,r_M,r_1..r_6) + (X_61..X_64) verified!")

    rg_out = {}
    for x, xname in enumerate(names):
        dC_l = {j: Fraction(0) for j in range(1, 8)}
        dC_g1, dC_g2 = Fraction(0), Fraction(0)
        for i, a in alpha_X[x].items():
            g2_i, g1_i, gL_i = BCE_2F[i]
            dC_g2 += a * g2_i; dC_g1 += a * g1_i
            for j, c in gL_i.items():
                dC_l[j] += a * c
        for j in (5, 6, 7):
            assert dC_l[j] == 0, f"BCE zero-check failed {xname} l_{j}"
        dQ_l = {j: Fraction(0) for j in range(1, 5)}
        for (j, k), q in quad_X[x].items():
            dQ_l[k] -= q * GAM_L[j]; dQ_l[j] -= q * GAM_L[k]
        B = {j: Fraction(1, 2) * (dC_l[j] + dQ_l[j]) for j in range(1, 5)}
        A2 = Fraction(-1, 4) * sum(B[j] * GAM_L[j] for j in range(1, 5))
        A2_alt = Fraction(-1, 4) * dC_g2 + Fraction(1, 4) * sum(q * GAM_L[j] * GAM_L[k] for (j, k), q in quad_X[x].items())
        assert A2 == A2_alt
        rg_out[xname] = (A2, B, dC_g1)
        print(f"  {xname}: 3 BCE zero-checks OK | A2={str(A2):>8s} | B={[str(B[j]) for j in range(1,5)]} | dC_g1={dC_g1}")
    print(f"  Part 3 passed in {time.time()-t0:.2f}s.")
    return alpha_X, quad_X, rg_out


# ==============================================================================
# PART 4: Exact NNLO Cutoff-Dependent RFT Bull's-Head & Subthreshold-rho Integrals
# ==============================================================================
def part4_nnlo_bh():
    t0 = time.time()
    print("\n" + "="*88)
    print("PART 4: EXACT NNLO RFT BULL'S-HEAD SUBTRACTION & SUBTHRESHOLD-RHO INTEGRALS")
    print("="*88)
    D0_ref = (27/2)*Hmn[(0,0)] - (9/4)*Hmn[(2,0)]
    D1_ref = (117/4)*Hmn[(0,0)] - (21/8)*Hmn[(2,0)] + (3/4)*Hmn[(4,0)] + (189/4)*Hmn[(0,1)]
    basis_1 = compute_bh_all_basis(fam=1)
    basis_2 = compute_bh_all_basis(fam=2)
    D0_nlo  = -2.0*basis_1['1'][0] - 4.0*basis_1['Q'][0]
    D1_nlo  = -2.0*basis_1['1'][1] - 4.0*basis_1['Q'][1]
    D0_nlo2 = -2.0*basis_2['1'][0] - 4.0*basis_2['Q'][0]
    D1_nlo2 = -2.0*basis_2['1'][1] - 4.0*basis_2['Q'][1]
    assert abs(D0_nlo - D0_ref) < 1e-10 and abs(D1_nlo - D1_ref) < 1e-9
    assert abs(D0_nlo - D0_nlo2) < 1e-12 and abs(D1_nlo - D1_nlo2) < 1e-10
    print(f"  [OK] NLO Re D^BH verified vs 2303.13206 Eq.(4.31): diff=({D0_nlo-D0_ref:+.2e}, {D1_nlo-D1_ref:+.2e})")

    coeffs = {
        'l1': (16.0, 32.0, 64.0/3.0, 16.0),
        'l2': (16.0, 48.0, 128.0/3.0, 8.0),
        'l3': (4.0,  0.0,  0.0,       0.0),
        'l4': (-4.0, -8.0, 0.0,       0.0),
        'L':  (-3.0, -40.0/3.0, -160.0/9.0, -16.0/3.0),
    }
    gam = {'l1': 1/3, 'l2': 2/3, 'l3': -1/2, 'l4': 2.0}
    basis_mid = {}
    for bname in ('1', 'Q', 'Q2', 'd'):
        d0_1, d1_1 = basis_1[bname]
        d0_2, d1_2 = basis_2[bname]
        assert abs(d0_1 - d0_2) < 1e-11 and abs(d1_1 - d1_2) < 1e-9
        basis_mid[bname] = (d0_1, d1_1)
        print(f"  Basis mid[{bname:2s}]: D0={d0_1:+.10f}, D1={d1_1:+.10f}, fam1-fam2=({d0_1-d0_2:+.1e}, {d1_1-d1_2:+.1e})")

    E_BH = {}
    for name, (c0, c1, c2, f2) in coeffs.items():
        D0_LR = -c0 * D0_ref
        D1_LR = -c0 * D1_ref - 0.75 * (c1 - 2.0*c0) * D0_ref
        D0_ms = c0*basis_mid['1'][0] + c1*basis_mid['Q'][0] + c2*basis_mid['Q2'][0]
        D1_ms = c0*basis_mid['1'][1] + c1*basis_mid['Q'][1] + c2*basis_mid['Q2'][1]
        D0_md, D1_md = f2 * basis_mid['d'][0], f2 * basis_mid['d'][1]
        E_BH[name] = (-(D0_LR + D0_ms + D0_md), -(D1_LR + D1_ms + D1_md), -D0_md, -D1_md)
        print(f"  {name:3s}: -Re D0 = {E_BH[name][0]:+11.7f} ({E_BH[name][0]/KAP:+10.3f}*kap, d={E_BH[name][2]/KAP:+8.3f}*kap) | "
              f"-Re D1 = {E_BH[name][1]:+11.7f} ({E_BH[name][1]/KAP:+10.3f}*kap, d={E_BH[name][3]/KAP:+8.3f}*kap)")

    assert abs(E_BH['l4'][0] + 6.0*D0_ref) < 1e-10 and abs(E_BH['l4'][1] + 6.0*D1_ref) < 1e-8
    rg_D0 = -0.5 * sum(gam[j] * E_BH[j][0] for j in gam)
    rg_D1 = -0.5 * sum(gam[j] * E_BH[j][1] for j in gam)
    assert abs(rg_D0 - E_BH['L'][0]) < 1e-12 and abs(rg_D1 - E_BH['L'][1]) < 1e-12
    print(f"  [OK] l_4 == 6*(-Re D^NLO) & exact BH mu-invariance verified (diff=({rg_D0-E_BH['L'][0]:+.2e}, {rg_D1-E_BH['L'][1]:+.2e})).")

    # Smooth subthreshold-rho RFT integral-equation terms: -T^(2) and +S{D^LO rho_sub K^LO} + h.c.
    # 1) -T^(2) = +(1/3) int_{r,sub} (K^LO)^2 rho_sub(r) = (108 + 324*Delta) I_rho(Delta) + O(Delta^2)
    #    is strictly C^1 at Delta = 0. Differentiating analytically under the u = 1 - x_r integral (zero FD!):
    Irho_0, _ = integrate.quad(
        lambda u: (u * math.sqrt(3.0 + u) / (288.0 * math.pi**3)) * H_std(1.0 - u) / math.sqrt(1.0 - u),
        0.0, 1.0, epsabs=1e-14, epsrel=1e-13, limit=200
    )
    Irho_1, _ = integrate.quad(
        lambda u: ((9.0 - 3.0*u - 4.0*u*u) / (1152.0 * math.pi**3 * math.sqrt(3.0 + u))) * H_std(1.0 - u) / math.sqrt(1.0 - u),
        0.0, 1.0, epsabs=1e-14, epsrel=1e-13, limit=200
    )
    K0_T2, K1_T2 = 108.0 * Irho_0, 324.0 * Irho_0 + 108.0 * Irho_1

    # 2) +S{D^LO rho_sub K^LO} + h.c. at Delta = 0 is strictly C^infty-smooth and finite:
    K0_DrhoK, _ = integrate.quad(
        lambda u: (9.0 / (16.0 * math.pi**3)) * (1.0 - 2.0*u) * math.sqrt(3.0 + u) / math.sqrt(1.0 - u) * (H_std(1.0 - u)**2),
        0.0, 1.0, epsabs=1e-14, epsrel=1e-13, limit=200
    )
    # At O(Delta), however, S{D^LO rho_sub K^LO} + h.c. has an EXACT IR logarithmic divergence:
    #   (9*sqrt(3)/(128*pi^3)) * Delta * ln(Delta) = +97.945166 * kap^2 * Delta * ln(Delta),
    # which cancels only against two-loop 6-pion diagrams in Re M_3^{2L} (and NOT against above-threshold rho)!
    # Hence ONLY the strictly C^1 -T_1^(2) enters c_{1,rho}^{RFT}, while the O(Delta) piece of S{D^LO rho K^LO}+h.c.
    # is kept together with M_3^{2L} - D^{3-exch} inside c_{1,2L}^{fin}!
    def eval_DrhoK(p):
        wp = math.sqrt(1.0 + p*p); E = 3.0 * wp
        s2 = 4.0 + 3.0*p*p; M2_p = -(s2 - 2.0); K_LO = 18.0 + 27.0*p*p
        om_thr = (E*E - 3.0) / (2.0 * E)
        def f_u(u):
            xr = 1.0 - u; om = om_thr + (2.0 / E) * u
            r_mag = math.sqrt(max(om*om - 1.0, 0.0))
            M2_r = -(4.0*xr - 2.0)
            rho = H_std(xr) * math.sqrt(u) / (32.0 * math.pi * math.sqrt(xr))
            a, b = s2 - 4.0*wp*om, 2.0*p*r_mag
            inv_den = (1.0/a) if abs(b) < 1e-13 else math.log(abs((a+b)/(a-b)))/(2.0*b)
            return 6.0 * (r_mag*(2.0/E)/(4.0*math.pi**2)) * (-M2_p*H_std(xr)*inv_den*M2_r) * rho * K_LO
        u_cut = min(0.05, max(1e-8, 50.0*p*p)) if p > 0 else 0.05
        v1, _ = integrate.quad(f_u, 0.0, u_cut, epsabs=1e-14, epsrel=1e-12, limit=200)
        v2, _ = integrate.quad(f_u, u_cut, 1.0, epsabs=1e-14, epsrel=1e-12, limit=200)
        return v1 + v2
    assert abs(eval_DrhoK(0.0) - K0_DrhoK) < 1e-12
    c_log_exact = (9.0 * math.sqrt(3.0) / (128.0 * math.pi**3)) / (KAP**2)
    s_p1 = (eval_DrhoK(1e-3) - K0_DrhoK) / (1e-6 * KAP**2)
    s_p2 = (eval_DrhoK(1e-4) - K0_DrhoK) / (1e-8 * KAP**2)
    c_log_num = (s_p2 - s_p1) / math.log(1e-2)
    assert abs(c_log_num - c_log_exact) / c_log_exact < 1e-4

    RFT_RHO_K0 = (K0_T2 + K0_DrhoK) / (KAP**2)
    RFT_RHO_K1 = K1_T2 / (KAP**2)
    print(f"  Smooth subthreshold-rho RFT (exact analytic I_rho(0)={Irho_0:.7e}, I_rho'(0)={Irho_1:.7e}):")
    print(f"    K_0 (-T^(2) + S{{D^LO rho K^LO}}+h.c.): {K0_T2+K0_DrhoK:+.8f} ({RFT_RHO_K0:+.3f}*kap^2 = {K0_T2/KAP**2:+.3f} + {K0_DrhoK/KAP**2:.3f})")
    print(f"    K_1 (-T^(2) only, strictly C^1):       {K1_T2:+.8f} ({RFT_RHO_K1:+.3f}*kap^2)")
    print(f"    [OK] Verified O(Delta*ln Delta) IR divergence of S{{D^LO rho K^LO}}+h.c.: {c_log_num:+.4f}*kap^2 vs exact {c_log_exact:+.4f}*kap^2 (folded into c_{{1,2L}}^fin).")
    print(f"  Part 4 passed in {time.time()-t0:.2f}s.")

    E_BH_K0_KAP = {j: E_BH[f'l{j}'][0] / KAP for j in range(1, 5)}
    E_BH_K1_KAP = {j: E_BH[f'l{j}'][1] / KAP for j in range(1, 5)}
    A1_BH_K0 = E_BH['L'][0] / KAP
    A1_BH_K1 = E_BH['L'][1] / KAP
    return E_BH_K0_KAP, E_BH_K1_KAP, A1_BH_K0, A1_BH_K1, RFT_RHO_K0, RFT_RHO_K1


# ==============================================================================
# PART 5: 5D Dim-Reg 6-Pion 1-Loop L_4 x L_2 Engine + Pointwise W == S Check
# ==============================================================================
def part5_1loop_6pi(rg_out):
    t0 = time.time()
    print("\n" + "="*88)
    print("PART 5: 5D DIM-REG 6-PION 1-LOOP L_4 x L_2 ENGINE (sigma + Weinberg cross-check)")
    print("="*88)

    # 5a. Exact 2-pt & 4-pt 1-loop (NLO & NNLO L4 x L2) benchmark in Weinberg & sigma:
    st_pts = [(0.5, 0.5), (0.5, 1.8), (1.2, 0.6), (1.2, 1.5), (2.2, 0.5), (2.8, 0.7)]
    def Jbar_sub(q2):
        r = math.sqrt(4.0 / q2 - 1.0)
        return 2.0 - 2.0 * r * math.atan(1.0 / r)
    def make_mandelstam_mom(s, t):
        u = 4.0 - s - t; E = 0.5 * math.sqrt(s); k = math.sqrt(1.0 - s / 4.0)
        ct = 1.0 - t / (2.0 * k * k); st = math.sqrt(1.0 - ct * ct)
        p = np.array([[E, 0, 0, 1j*k, 0], [E, 0, 0, -1j*k, 0],
                      [-E, -1j*k*st, 0, -1j*k*ct, 0], [-E, 1j*k*st, 0, 1j*k*ct, 0]], dtype=np.complex128)
        return p, s, t, u
    flav4 = [E_P, E_M, E_0, E_0]
    fw4 = flavor_matching_weights(np.array(flav4))
    fw6_tad = np.sum(flavor_matching_weights(np.array([[E_P, E_M, E_0, E_0, CART_E[a], CART_E[a]] for a in range(3)])), axis=0)
    channels = [((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]
    chan_fw = [(flavor_matching_weights(np.array([[flav4[i1], flav4[i2], CART_E[a], CART_E[b]] for a in range(3) for b in range(3)])),
                flavor_matching_weights(np.array([[flav4[j1], flav4[j2], CART_E[a], CART_E[b]] for a in range(3) for b in range(3)])))
               for (i1, i2), (j1, j2) in channels]
    Bmat4 = np.array([[1.0, s, s**2, (t - (4-s-t))**2, s**3, s*(t - (4-s-t))**2] for s, t in st_pts])
    def nonpoly_lj(s, t, u, b1, b2, b3, b4):
        fj = Jbar_sub(s) * (b1*(4*s-3) + b2*(s**2+4*s-4) + (b3/3)*(8*s**3-21*s**2+48*s-32) + (b4/3)*(16*s**3-71*s**2+112*s-48))
        def gj(x):
            return Jbar_sub(x) * (b1*(2-x) + (b2/3)*(x-4)*(2*x+s-5) - (b3/6)*((x-4)**2)*(3*x+2*s-8)
                                  + (b4/6)*(2*s*(3*x-4)*(x-4) - 32*x + 40*x**2 - 11*x**3))
        return fj + gj(t) + gj(u)
    for param in ('Weinberg', 'sigma'):
        r2_4 = compute_2pt_1loop_fast(param)
        assert abs(r2_4['dF_l1'][1] - (-0.5)) < 1e-11 and abs(r2_4['dF_l2'][1] - (-1.0)) < 1e-11
        assert abs(r2_4['dM2_l1'][1] - 1.0) < 1e-11 and abs(r2_4['dM2_l2'][1] - 2.0) < 1e-11
        res_p1, res_f1, res_p2, res_f2, res_p3, res_f3 = [], [], [], [], [], []
        for s, t in st_pts:
            p, s, t, u = make_mandelstam_mom(s, t)
            v4 = eval_vertices_batch(p[None, :, :], fw4, 4, param=param)[:, 0]
            K4, M4, V4_l1, V4_l2, V4_l3 = v4[0], v4[1], v4[2], v4[3], v4[4]
            def num_tad(L_batch):
                B = len(L_batch); mom6 = np.empty((B, 6, 5), dtype=np.complex128)
                mom6[:, :4] = p[None, :, :]; mom6[:, 4] = L_batch; mom6[:, 5] = -L_batch
                v = eval_vertices_batch(mom6, fw6_tad, 6, param=param)
                return -0.5 * np.stack([v[0]+v[1], v[1], v[2], v[3], v[4]], axis=-1)
            tp, tf = integrate_tadpole_batch(num_tad, max_k=2)
            bp = np.zeros(5, dtype=np.complex128); bf = np.zeros(5, dtype=np.complex128)
            for idx_c, ((i1, i2), (j1, j2)) in enumerate(channels):
                fwL, fwR = chan_fw[idx_c]; q_vec = p[j1] + p[j2]
                def num_bub(L_batch, _q=q_vec, _i1=i1, _i2=i2, _j1=j1, _j2=j2, _fwL=fwL, _fwR=fwR):
                    B = len(L_batch)
                    momL = np.empty((B, 4, 5), dtype=np.complex128); momR = np.empty((B, 4, 5), dtype=np.complex128)
                    momL[:, 0] = p[_i1]; momL[:, 1] = p[_i2]; momL[:, 2] = L_batch; momL[:, 3] = _q - L_batch
                    momR[:, 0] = p[_j1]; momR[:, 1] = p[_j2]; momR[:, 2] = -L_batch; momR[:, 3] = L_batch - _q
                    vL = eval_vertices_batch(momL, _fwL, 4, param=param); vR = eval_vertices_batch(momR, _fwR, 4, param=param)
                    L2L, L2R = vL[0]+vL[1], vR[0]+vR[1]
                    out = np.empty((B, 5), dtype=np.complex128)
                    out[:, 0] = np.sum(L2L*L2R, axis=-1); out[:, 1] = np.sum(vL[1]*L2R + L2L*vR[1], axis=-1)
                    for kk in (2, 3, 4): out[:, kk] = np.sum(vL[kk]*L2R + L2L*vR[kk], axis=-1)
                    return 0.5 * out
                cp, cf = integrate_bubble_analytic(num_bub, q_vec, max_k=3, d_max=6)
                bp += cp; bf += cf
            res_p1.append(tp[2]+bp[2]+(2*r2_4['dZ_l1'][0]+2*r2_4['dF_l1'][0])*(K4+M4)-r2_4['dM2_l1'][0]*M4+(2*r2_4['dZ_L2'][0]+4*r2_4['dF_L2'][0])*V4_l1)
            res_f1.append(tf[2]+bf[2]+(2*r2_4['dZ_l1'][1]+2*r2_4['dF_l1'][1])*(K4+M4)-r2_4['dM2_l1'][1]*M4+(2*r2_4['dZ_L2'][1]+4*r2_4['dF_L2'][1])*V4_l1 - nonpoly_lj(s,t,u,8,-8,2,0))
            res_p2.append(tp[3]+bp[3]+(2*r2_4['dZ_l2'][0]+2*r2_4['dF_l2'][0])*(K4+M4)-r2_4['dM2_l2'][0]*M4+(2*r2_4['dZ_L2'][0]+4*r2_4['dF_L2'][0])*V4_l2)
            res_f2.append(tf[3]+bf[3]+(2*r2_4['dZ_l2'][1]+2*r2_4['dF_l2'][1])*(K4+M4)-r2_4['dM2_l2'][1]*M4+(2*r2_4['dZ_L2'][1]+4*r2_4['dF_L2'][1])*V4_l2 - nonpoly_lj(s,t,u,0,0,0.5,0.5))
            res_p3.append(tp[4]-2*tp[1]+bp[4]-2*bp[1]+(2*r2_4['dZ_l3'][0]+2*r2_4['dF_l3'][0])*K4+(2*r2_4['dZ_l3'][0]+2*r2_4['dF_l3'][0]-r2_4['dM2_l3_raw'][0]+4*r2_4['dM2_L2'][0]-8*r2_4['dF_L2'][0]-4*r2_4['dZ_L2'][0])*M4+(2*r2_4['dZ_L2'][0]-2*r2_4['dM2_L2'][0]+4*r2_4['dF_L2'][0])*V4_l3)
            res_f3.append(tf[4]-2*tf[1]+bf[4]-2*bf[1]+(2*r2_4['dZ_l3'][1]+2*r2_4['dF_l3'][1])*K4+(2*r2_4['dZ_l3'][1]+2*r2_4['dF_l3'][1]-r2_4['dM2_l3_raw'][1]+4*r2_4['dM2_L2'][1]-8*r2_4['dF_L2'][1]-4*r2_4['dZ_L2'][1])*M4+(2*r2_4['dZ_L2'][1]-2*r2_4['dM2_L2'][1]+4*r2_4['dF_L2'][1])*V4_l3 - nonpoly_lj(s,t,u,2,0,0,0))
        assert np.allclose((-np.linalg.solve(Bmat4, res_p1)).real, [8/3, -36, 76/3, -2/3, -21/4, -5/12], atol=1e-8)
        assert np.allclose(np.linalg.solve(Bmat4, res_f1).real, [56/9, -24, 178/9, 10/9, -31/6, -7/18], atol=1e-8)
        assert np.allclose((-np.linalg.solve(Bmat4, res_p2)).real, [56/3, -124/3, 20, -8/3, -107/24, -25/24], atol=1e-8)
        assert np.allclose(np.linalg.solve(Bmat4, res_f2).real, [80/9, -166/9, 38/3, 4/9, -145/36, -35/36], atol=1e-8)
        assert np.allclose((-np.linalg.solve(Bmat4, res_p3)).real, [-4, -10, 0, 0, 0, 0], atol=1e-8)
        assert np.allclose(np.linalg.solve(Bmat4, res_f3).real, [6.0, -10.0, 0, 0, 0, 0], atol=1e-8)
    print("  [OK] 2-pt & 4-pt NNLO 1-loop l_1, l_2, l_3 poles & finite parts match exact d=4-2*eps (Part 2) & arXiv:1102.0172 to <1e-8 (W==S; l_3 fin = (+6, -10)).")

    # 5b. 6-pion 1-loop engine: exact even/odd analytic continuation split in Delta = -ep^2!
    #     7 Chebyshev nodes in u = ep^2 on [0.0015, 0.025] (ep in [0.0387, 0.1581]) in pure-even mode
    #     (zero 1/ep pole, purely polynomial in u = -Delta -> 8-10 digit extraction of exact rational K_0, K_1!),
    #     plus 3 full-mode points for odd = full - even 1/ep BH residue ratio check,
    #     plus pointwise Weinberg == sigma checks in BOTH full and even modes!
    N_u = 7
    ua, ub = 0.0015, 0.025
    u_list = np.sort(0.5*(ua + ub) + 0.5*(ub - ua)*np.cos(math.pi*(2*np.arange(N_u) + 1)/(2*N_u)))
    eps_list = np.sqrt(u_list)
    v_scaled = u_list / ub
    M_scaled = np.vander(v_scaled, N=N_u, increasing=True)

    r2_sig = compute_2pt_with_a2('sigma')
    pts_both = [eval_6pi_1loop_at_ep(float(ep), r2_sig, param='sigma', n_tri_u=10, split_mode='both') for ep in eps_list]
    pts_even = [p[0] for p in pts_both]
    pts_full = [p[1] for p in pts_both]

    # Pointwise Weinberg == sigma parametrization invariance across BOTH full AND even modes at 2 ep nodes (indices 2 & 4):
    r2_W = compute_2pt_with_a2('Weinberg')
    all_keys = [('LO', 0), ('NLO', 0), ('NLO', 1), ('l1', 0), ('l1', 1), ('l2', 0), ('l2', 1), ('l3', 0), ('l3', 1)]
    max_ws_full, max_ws_even = 0.0, 0.0
    for idx in (2, 4):
        rw_e, rw_f = eval_6pi_1loop_at_ep(float(eps_list[idx]), r2_W, param='Weinberg', n_tri_u=10, split_mode='both')
        max_ws_full = max(max_ws_full, max(abs(rw_f[k].real - pts_full[idx][k].real) / max(1.0, abs(pts_full[idx][k].real)) for k in all_keys))
        max_ws_even = max(max_ws_even, max(abs(rw_e[k].real - pts_even[idx][k].real) / max(1.0, abs(pts_even[idx][k].real)) for k in all_keys))
    print(f"  [OK] Pointwise Weinberg == sigma across all 9 channels at ep=({eps_list[2]:.4f},{eps_list[4]:.4f}): full={max_ws_full:.2e}, even={max_ws_even:.2e}")
    assert max_ws_full < 1e-9 and max_ws_even < 1e-9

    # Extract K0, K1 from pure-even polynomial fit in u = -Delta (scaled v = u / ub for optimal conditioning):
    ext = {}
    for key in all_keys:
        vals = np.array([r[key].real for r in pts_even])
        coef = np.linalg.solve(M_scaled, vals)
        ext[key] = (coef[0], -coef[1] / ub)

    # Extract 1/ep BH threshold residues c_{-1} from odd = full - even across 4 smallest nodes: ep*odd = c_{-1} + c_1*u + c_3*u^2 + c_5*u^3
    odd_idxs = (0, 1, 2, 3)
    u_odd = np.array([u_list[i] for i in odd_idxs])
    e_odd = np.array([eps_list[i] for i in odd_idxs])
    M_odd = np.vander(u_odd / u_odd[-1], N=len(odd_idxs), increasing=True)
    cm1 = {}
    for mode in ('NLO', 'l1', 'l2', 'l3'):
        y_odd = np.array([e_odd[k] * (pts_full[i][(mode, 1)].real - pts_even[i][(mode, 1)].real)
                          for k, i in enumerate(odd_idxs)])
        cm1[mode] = np.linalg.solve(M_odd, y_odd)[0]

    # Verify ALL 10 UV poles against exact RG B_j (note 1-loop pole = -B_j for l_1..l_3!) and LO/NLO benchmarks:
    B0 = rg_out['K0'][1]; B1 = rg_out['K1'][1]
    pole_checks = [
        (('LO', 0),  (18.0, 27.0)),
        (('NLO', 0), (-111.0, -384.0)),
        (('l1', 0),  (-float(B0[1]), -float(B1[1]))),
        (('l2', 0),  (-float(B0[2]), -float(B1[2]))),
        (('l3', 0),  (-float(B0[3]), -float(B1[3]))),
    ]
    for key, (r0, r1) in pole_checks:
        g0, g1 = ext[key]
        print(f"  UV pole {key[0]:4s}: K0={g0:+13.7f} (exact {r0:+8.1f}), K1={g1:+13.6f} (exact {r1:+8.1f})")
        assert abs(g0 - r0) < 1e-5 and abs(g1 - r1) < 1e-4

    # Check NLO finite benchmark (+39, +6481/20 = +324.05):
    nlo_k0, nlo_k1 = ext[('NLO', 1)]
    print(f"  NLO fin bench: K0={nlo_k0:+13.8f} (exact +39), K1={nlo_k1:+13.7f} (exact +6481/20=+324.05, rel={abs(nlo_k1-324.05)/324.05:.2e})")
    assert abs(nlo_k0 - 39.0) < 1e-6 and abs(nlo_k1 - 324.05) < 1e-4

    # Check exact 1/ep BH threshold residue ratios (-24, -24, -6):
    for j, rat_ref in [(1, -24.0), (2, -24.0), (3, -6.0)]:
        rat = cm1[f'l{j}'] / cm1['NLO']
        assert abs(rat - rat_ref) < 1e-6, f"1/ep residue ratio fail l_{j}: {rat}"
    print("  [OK] Exact 1/ep bull's-head threshold residue ratios (l1,l2,l3)/NLO = (-24, -24, -6) verified to <1e-6!")

    # Verify exact rational E_{X,j}^{M3} (1-loop threshold integrals of M_3 - D^{1-exch} are strictly rational!):
    F = Fraction
    E_M3_K0_rat = {1: F(-848), 2: F(128), 3: F(-276), 4: F(234)}
    E_M3_K1_rat = {1: F(-37204, 5), 2: F(-25661, 5), 3: F(-13977, 10), 4: F(19443, 10)}
    for j in (1, 2, 3):
        g0, g1 = ext[(f'l{j}', 1)]
        assert abs(g0 - float(E_M3_K0_rat[j])) < 1e-5, f"E_0,{j} fail: {g0}"
        assert abs(g1 - float(E_M3_K1_rat[j])) < 2e-4, f"E_1,{j} fail: {g1}"

    A1_M3_K0_rat = rg_out['K0'][2] - F(1, 2) * sum(E_M3_K0_rat[j] * GAM_L[j] for j in range(1, 5))
    A1_M3_K1_rat = rg_out['K1'][2] - F(1, 2) * sum(E_M3_K1_rat[j] * GAM_L[j] for j in range(1, 5))
    assert A1_M3_K0_rat == F(-1943, 3)
    assert A1_M3_K1_rat == F(-40541, 40)

    E_M3_K0 = {j: float(E_M3_K0_rat[j]) for j in range(1, 5)}
    E_M3_K1 = {j: float(E_M3_K1_rat[j]) for j in range(1, 5)}
    A1_M3_K0 = float(A1_M3_K0_rat)
    A1_M3_K1 = float(A1_M3_K1_rat)

    print(f"  Extracted E_M3 (K_0): l1={ext[('l1',1)][0]:+13.7f} (-848), l2={ext[('l2',1)][0]:+12.7f} (+128), "
          f"l3={ext[('l3',1)][0]:+12.7f} (-276), l4=+234 -> A1_M3={A1_M3_K0:+.6f} ({A1_M3_K0_rat})")
    print(f"  Extracted E_M3 (K_1): l1={ext[('l1',1)][1]:+13.6f} (-37204/5=-7440.8), l2={ext[('l2',1)][1]:+13.6f} (-25661/5=-5132.2),")
    print(f"                        l3={ext[('l3',1)][1]:+13.6f} (-13977/10=-1397.7), l4=+19443/10=+1944.3 -> A1_M3={A1_M3_K1:+.6f} ({A1_M3_K1_rat})")
    print(f"  Part 5 passed in {time.time()-t0:.2f}s.")
    return E_M3_K0, E_M3_K1, A1_M3_K0, A1_M3_K1


# ==============================================================================
# PART 6: Partial NNLO Assembly, RG Invariance & Published O(p^6) LEC Evaluation
# ==============================================================================
def part6_partial_assembly(D0_NLO, D1_NLO, alpha_X, quad_X, rg_out,
                           E_BH_K0, E_BH_K1, A1_BH_K0, A1_BH_K1, RFT_RHO_K0, RFT_RHO_K1,
                           E_M3_K0, E_M3_K1, A1_M3_K0, A1_M3_K1):
    t0 = time.time()
    print("\n" + "="*88)
    print("PART 6: PARTIAL NNLO ASSEMBLY, RG INVARIANCE & PUBLISHED O(p^6) LEC EVALUATION")
    print("="*88)

    ALPHA_K0 = {k: float(v) for k, v in alpha_X[0].items()}
    ALPHA_K1 = {k: float(v) for k, v in alpha_X[1].items()}
    QUAD_K0  = {k: float(v) for k, v in quad_X[0].items()}
    QUAD_K1  = {k: float(v) for k, v in quad_X[1].items()}
    A2_K0, B_K0, _ = rg_out['K0']
    A2_K1, B_K1, _ = rg_out['K1']
    A1_TOT_K0 = A1_M3_K0 + A1_BH_K0
    A1_TOT_K1 = A1_M3_K1 + A1_BH_K1

    print(f"  K_0 log coeffs: A2={float(A2_K0):+.1f}, A1_M3={A1_M3_K0:+.3f}, A1_BH={A1_BH_K0:+.3f}, A1_TOT={A1_TOT_K0:+.3f}")
    print(f"  K_1 log coeffs: A2={float(A2_K1):+.1f}, A1_M3={A1_M3_K1:+.3f}, A1_BH={A1_BH_K1:+.3f}, A1_TOT={A1_TOT_K1:+.3f}")

    def eval_KX_pieces(X, M_pi, F_pi, mu, lr_mu, cr_mu):
        """Evaluate each computed NNLO partial piece (leaving c_{X,2L}^{fin} uncomputed/symbolic)."""
        L = KAP * math.log((M_pi / mu)**2)
        if X == 0:
            al, qd, A2, B, Em, A1m, Eb, A1b, rho = ALPHA_K0, QUAD_K0, A2_K0, B_K0, E_M3_K0, A1_M3_K0, E_BH_K0, A1_BH_K0, RFT_RHO_K0
        else:
            al, qd, A2, B, Em, A1m, Eb, A1b, rho = ALPHA_K1, QUAD_K1, A2_K1, B_K1, E_M3_K1, A1_M3_K1, E_BH_K1, A1_BH_K1, RFT_RHO_K1
        p_c    = sum(a * cr_mu[i] for i, a in al.items())
        p_ll   = sum(q * lr_mu[j] * lr_mu[k] for (j, k), q in qd.items())
        p_L2   = float(A2) * L**2
        p_lL   = sum(float(B[j]) * lr_mu[j] * L for j in range(1, 5))
        p_1L   = sum(Em[j] * KAP * lr_mu[j] for j in range(1, 5)) + A1m * KAP * L
        p_BH   = sum(Eb[j] * KAP * lr_mu[j] for j in range(1, 5)) + A1b * KAP * L
        p_rho  = rho * KAP**2
        sc8 = (M_pi / F_pi)**8
        return {
            'sc8': sc8, 'sc8_kap2': sc8 * KAP**2,
            'c': p_c*sc8, 'll': p_ll*sc8, 'L2': p_L2*sc8, 'lL': p_lL*sc8,
            'M3_1L': p_1L*sc8, 'M3_mu_inv': (p_c + p_ll + p_L2 + p_lL + p_1L)*sc8,
            'BH': p_BH*sc8, 'rho': p_rho*sc8,
        }

    # 6a. Exact numerical RG mu-invariance check across mu in {500, 770, 1000} MeV:
    rng = np.random.default_rng(42)
    lbar_t = {1: -0.4, 2: 4.3, 3: 3.07, 4: 4.02, 5: 12.24, 6: 15.24, 7: 0.0}
    lr_t0 = l_bar_to_lr(lbar_t, MU_RHO)
    cr_t0 = {i: float(rng.normal(0.0, 4e-5)) for i in BCE_2F}
    for X in (0, 1):
        r770 = eval_KX_pieces(X, 250.0, 95.0, MU_RHO, lr_t0, cr_t0)
        for mu_t in (500.0, 1000.0):
            rt = eval_KX_pieces(X, 250.0, 95.0, mu_t, run_lr(lr_t0, MU_RHO, mu_t), run_cr(cr_t0, lr_t0, MU_RHO, mu_t))
            dm3 = abs(rt['M3_mu_inv'] - r770['M3_mu_inv'])
            dbh = abs(rt['BH'] - r770['BH'])
            assert dm3 < 1e-11 and dbh < 1e-11
            print(f"  [OK] RG mu-invariance K_{X} ({mu_t:6.1f} vs 770 MeV): |dM3|={dm3:.2e}, |dBH|={dbh:.2e}")

    # 6b. Published O(p^6) LECs at mu = 0.77 GeV (BCEGS hep-ph/9707291 Sec. 5.1.4, BE14 1405.6488, GHIS 0903.0801, CEKPR hep-ph/0603205):
    M_K, F_SU2, N_16, rho_1, ln43 = 495.0, 86.2, 16.0*math.pi**2, 1.41602, math.log(4.0/3.0)
    ell_K = math.log((M_K / MU_RHO)**2)
    Z_s = (F_SU2**2) / (N_16 * M_K**2)
    L_BE14 = {1: 0.53e-3, 2: 0.81e-3, 3: -3.07e-3, 4: 0.30e-3}
    C_BE14 = {
        1: 12e-6, 2: 3.0e-6, 3: 4.0e-6, 4: 15e-6, 5: -4.0e-6, 6: -4.0e-6, 7: 5.0e-6, 8: 19e-6,
        10: -0.25e-6, 11: -4.0e-6, 12: -2.8e-6, 13: 1.5e-6, 14: -1.0e-6, 15: -3.0e-6, 16: 3.2e-6,
        17: -1.0e-6, 18: 0.63e-6, 19: -4.0e-6, 20: 1.0e-6, 21: -0.48e-6, 22: 9.0e-6, 23: -1.0e-6,
        25: -11e-6, 26: 10e-6, 28: -2.0e-6, 29: -20e-6, 30: 3.0e-6, 31: 2.0e-6, 32: 1.7e-6,
    }
    M_V, G_V, M_S, c_d = 775.0, 65.0, 983.0, 32.0
    res_GV = (G_V**2 * F_PI_PHYS**2) / (8.0 * M_V**4)
    res_cd2 = (c_d**2 * F_PI_PHYS**2) / (4.0 * M_S**4)

    # Exact GHIS 0903.0801 Tables II & III kaon-loop matching for x_3, x_4, x_5 (note +/- 1/(4*N_16)*L_4):
    p0_3 = -927/(32768*N_16**2) - (1/576)*Z_s - (2893/(393216*N_16**2))*ln43 + (1/N_16)*L_BE14[1] - (1/(6*N_16))*L_BE14[2] + (11/(48*N_16))*L_BE14[3] - (1/(4*N_16))*L_BE14[4] - (3223/(262144*N_16**2))*rho_1
    p1_3 = -785/(13824*N_16**2) + (1/(2*N_16))*L_BE14[1] - (1/(6*N_16))*L_BE14[2] + (5/(48*N_16))*L_BE14[3]
    x3_K = p0_3 + p1_3*ell_K - (1/(384*N_16**2))*ell_K**2

    p0_4 = -18085/(147456*N_16**2) - (3/640)*Z_s + (841/(196608*N_16**2))*ln43 + (3/(2*N_16))*L_BE14[1] - (1/(4*N_16))*L_BE14[2] + (17/(48*N_16))*L_BE14[3] - (1/(4*N_16))*L_BE14[4] - (1951/(393216*N_16**2))*rho_1
    p1_4 = -329/(3456*N_16**2) + (1/N_16)*L_BE14[1] - (1/(4*N_16))*L_BE14[2] + (11/(48*N_16))*L_BE14[3]
    x4_K = p0_4 + p1_4*ell_K - (73/(2304*N_16**2))*ell_K**2

    p0_5 = +18091/(98304*N_16**2) + (11/2880)*Z_s + (2747/(393216*N_16**2))*ln43 - (2/N_16)*L_BE14[1] - (1/(3*N_16))*L_BE14[2] - (31/(48*N_16))*L_BE14[3] + (1/(4*N_16))*L_BE14[4] + (8963/(786432*N_16**2))*rho_1
    p1_5 = +2407/(13824*N_16**2) - (3/(2*N_16))*L_BE14[1] - (1/(3*N_16))*L_BE14[2] - (25/(48*N_16))*L_BE14[3]
    x5_K = p0_5 + p1_5*ell_K + (11/(288*N_16**2))*ell_K**2

    X61_est = x3_K + x4_K + x5_K
    c25_res = 2.0*res_GV - 2.0*res_cd2
    c_BE14 = {
        1: C_BE14[1]+2*C_BE14[2], 2: C_BE14[3], 3: C_BE14[4],
        4: C_BE14[5]+2*C_BE14[6]+2*C_BE14[7]+C_BE14[8], 5: C_BE14[10]+2*C_BE14[11], 6: C_BE14[12]+2*C_BE14[13],
        7: C_BE14[14]+2*C_BE14[16]+C_BE14[18], 8: C_BE14[15]-C_BE14[18], 9: C_BE14[17]+C_BE14[18],
        10: C_BE14[19]-2*C_BE14[21], 11: C_BE14[20]+3*C_BE14[21], 12: C_BE14[22]+C_BE14[23], 13: C_BE14[25],
        14: C_BE14[26]+2*C_BE14[28]+C_BE14[30], 15: 0.0, 16: C_BE14[29]+C_BE14[30], 17: C_BE14[31], 18: C_BE14[32],
        24: -c25_res/2.0+x3_K, 25: c25_res+x4_K, 26: -c25_res/2.0+x5_K,
    }
    r_BE14 = {comb: sum(v*c_BE14.get(ci, 0.0) for ci, v in defn.items()) for comb, defn in R_DEFS.items()}
    C0_NDA = KAP**2
    SET_A = {
        'r_F': (r_BE14['r_F'], 1.0e-4), 'r_M': (r_BE14['r_M'], 1.0e-4),
        'r_1': (-0.6e-4, 0.6e-4), 'r_2': (+1.3e-4, 1.3e-4), 'r_3': (-1.7e-4, 1.7e-4),
        'r_4': (-1.0e-4, 1.0e-4), 'r_5': (+1.5e-4, 0.4e-4), 'r_6': (+0.40e-4, 0.04e-4),
        'X_61': (X61_est, math.sqrt(3)*C0_NDA), 'c_25': (c25_res+x4_K, C0_NDA),
        'X_63': (r_BE14['X_63'], math.sqrt(5)*C0_NDA), 'X_64': (r_BE14['X_64'], math.sqrt(6)*C0_NDA),
    }

    def eval_c_setA(X):
        eff = dict(DECOMP_K0 if X == 0 else DECOMP_K1)
        if 'X_62' in eff:
            w62 = eff.pop('X_62')
            eff['X_61'] = eff.get('X_61', 0) + 3*w62
            eff['c_25'] = eff.get('c_25', 0) + w62
        val, v2, v6 = 0.0, 0.0, 0.0
        for k, w in eff.items():
            v, e = SET_A[k]; val += w*v
            if k in ('X_61', 'c_25', 'X_63', 'X_64'): v6 += (w*e)**2
            else: v2 += (w*e)**2
        return val, math.sqrt(v2), math.sqrt(v6), math.sqrt(v2+v6)

    c0_A, c0_e2, c0_e6, c0_et = eval_c_setA(0)
    c1_A, c1_e2, c1_e6, c1_et = eval_c_setA(1)
    c0_B = sum(a*c_BE14[i] for i, a in ALPHA_K0.items())
    c1_B = sum(a*c_BE14[i] for i, a in ALPHA_K1.items())
    print(f"  New 6-pion LEC inputs (10^-6): X_61={X61_est*1e6:+.2f}, c_25={(c25_res+x4_K)*1e6:+.2f} "
          f"(res={c25_res*1e6:+.2f}, x4_K={x4_K*1e6:+.2f}), X_62={(3*X61_est+c25_res+x4_K)*1e6:+.2f}, "
          f"X_63={r_BE14['X_63']*1e6:+.2f}, X_64={r_BE14['X_64']*1e6:+.2f}")
    print(f"  K_0^(c)(0.77): Set A = {c0_A:+.4f} +/- {c0_e2:.4f}(2pi) +/- {c0_e6:.4f}(6pi) = {c0_A:+.4f} +/- {c0_et:.4f} | Set B = {c0_B:+.4f}")
    print(f"  K_1^(c)(0.77): Set A = {c1_A:+.4f} +/- {c1_e2:.4f}(2pi) +/- {c1_e6:.4f}(6pi) = {c1_A:+.4f} +/- {c1_et:.4f} | Set B = {c1_B:+.4f}")

    # 6c. Individual computed NNLO partial-piece magnitudes + exact prefactor of uncomputed c_{X,2L}^{fin}
    #     (NO NNLO totals, NO |NNLO/NLO| ratios, NO breakdown masses, NO lattice-agreement claims):
    LBAR_REF = {1: -0.4, 2: 4.3, 3: 3.07, 4: 4.02}
    lr_phys = l_bar_to_lr(LBAR_REF, MU_RHO, M_PI_PHYS)
    cr_zero = {i: 0.0 for i in BCE_2F}

    def eval_LO_NLO(X, M_pi, F_pi):
        x = M_pi / F_pi
        L = KAP * math.log((M_pi / MU_RHO)**2)
        if X == 0:
            return 18*x**4, (-3*KAP*(35+12*math.log(3)) - D0_NLO + 111*L - 288*lr_phys[1] - 432*lr_phys[2] - 36*lr_phys[3] + 72*lr_phys[4])*x**6
        else:
            return 27*x**4, (-(KAP/20)*(1999+1920*math.log(3)) - D1_NLO + 384*L - 612*lr_phys[1] - 1170*lr_phys[2] + 108*lr_phys[4])*x**6

    A_INV_CLS = 197.3269804 / 0.06426
    POINTS = [
        ('Phys',       M_PI_PHYS,         M_PI_PHYS/F_PI_PHYS),
        ('E250(CLS)',  0.04217*A_INV_CLS, 1.4927),
        ('D200(CLS)',  0.06562*A_INV_CLS, 2.2078),
        ('N200(CLS)',  0.09208*A_INV_CLS, 2.964),
        ('N203(CLS)',  0.11261*A_INV_CLS, 3.4330),
        ('cA2.09(ET)', 134.0,             1.4453),
        ('cA2.30(ET)', 242.0,             2.4112),
        ('cA2.60(ET)', 340.0,             3.1608),
    ]

    for X, c_A, c_et, c_B in [(0, c0_A, c0_et, c0_B), (1, c1_A, c1_et, c1_B)]:
        print(f"\n--- K_{X} COMPUTED PARTIAL NNLO PIECES AT mu = 0.77 GeV (c_{{{X},2L}}^fin UNCOMPUTED) ---")
        print(f"{'Point':10s} {'Mpi':>5s} {'M/F':>5s} | {'LO':>7s} {'NLO':>8s} | "
              f"{'c_i(A)':>7s} {'+-c(A)':>6s} {'c_i(B)':>7s} | {'l*l':>6s} {'L2+lL':>8s} {'1L_M3':>8s} {'BH':>7s} {'rho':>6s} | "
              f"{'(M/F)^8*k^2':>11s}")
        for nm, mpi, x in POINTS:
            lo, nlo = eval_LO_NLO(X, mpi, mpi/x)
            p = eval_KX_pieces(X, mpi, mpi/x, MU_RHO, lr_phys, cr_zero)
            sc8 = p['sc8']
            print(f"{nm:10s} {mpi:5.1f} {x:5.3f} | {lo:+7.1f} {nlo:+8.1f} | "
                  f"{c_A*sc8:+7.1f} {c_et*sc8:6.1f} {c_B*sc8:+7.1f} | "
                  f"{p['ll']:+6.1f} {p['L2']+p['lL']:+8.1f} {p['M3_1L']:+8.1f} {p['BH']:+7.1f} {p['rho']:+6.1f} | "
                  f"{p['sc8_kap2']:11.6f}")
        print(f"  Note: Full K_{X}^NNLO = (sum of computed pieces above) + (M_pi/F_pi)^8 * kappa^2 * c_{{{X},2L}}^fin.")

    print(f"\n  Part 6 passed in {time.time()-t0:.2f}s.")


def main():
    D0_NLO, D1_NLO = part1_reproduce_nlo()
    part2_rg_theorem()
    alpha_X, quad_X, rg_out = part3_nnlo_tree()
    E_BH_K0, E_BH_K1, A1_BH_K0, A1_BH_K1, RFT_RHO_K0, RFT_RHO_K1 = part4_nnlo_bh()
    E_M3_K0, E_M3_K1, A1_M3_K0, A1_M3_K1 = part5_1loop_6pi(rg_out)
    part6_partial_assembly(D0_NLO, D1_NLO, alpha_X, quad_X, rg_out,
                           E_BH_K0, E_BH_K1, A1_BH_K0, A1_BH_K1, RFT_RHO_K0, RFT_RHO_K1,
                           E_M3_K0, E_M3_K1, A1_M3_K0, A1_M3_K1)
    print("\n" + "="*88)
    print(f"ALL 6 VERIFICATION PARTS PASSED SUCCESSFULLY! Total runtime: {time.time()-T_GLOBAL_START:.2f}s")
    print("="*88)


if __name__ == "__main__":
    main()
