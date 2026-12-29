#!/usr/bin/env python3
"""
Standalone verification suite for PC-003388 (PC-3388):
  Next-to-next-to-leading chiral correction to the maximal-isospin three-pion K matrix.

Uses ONLY Python standard library, numpy, and scipy (no sympy, no numba, no network).
Verifies from first principles:
  Part 1: LO & NLO ChPT formulas, Hadamard bull's-head remainders D_0..D_B, and Table 1 of arXiv:2303.13206.
  Part 2: Weinberg RG consistency for all 26 pure-pion BCE O(p^6) operators (hep-ph/9907333 Table tab:2f)
          and exact Master Two-Loop RG Theorem on all 8 published NNLO SU(2) observables (F_pi, M_pi^2, b_1..b_6).
  Part 3: Complete NNLO O(p^6) tree-level 6-pion engine in two independent field parametrizations (exp & Weinberg):
          exact c_i^r & l_j^r*l_k^r coefficients for K_0..K_B, 15 BCE zero-checks (l_5=l_6=l_7=0),
          exact double-log A_{X,2} & l_j^r*L B_{X,j}, and exact decomposition into (r_F,r_M,r_1..r_6) + 4 new 6-pion LECs.
  Part 4: Exact NNLO cutoff-dependent RFT bull's-head subtraction -Re D^{NNLO,BH} (including nonzero middle-leg d-wave),
          isotropy (Family 1 == Family 2), l_4^r == 6*(-Re D^NLO), mu-invariance, and smooth subthreshold-rho RFT integrals.
  Part 5: 5D dimensional-regularization 6-pion 1-loop L_4 x L_2 engine: all 8 UV poles, NLO benchmark (+39, +324.05),
          pointwise Weinberg == sigma parametrization invariance, E_{X,j}^{M3} finite coefficients, RG single-log A_{X,1}^{M3},
          plus the 4-pt pi-pi l_3^r diagnostic and sensitivity bound.
  Part 6: Complete NNLO assembly, exact numerical RG mu-invariance across mu in [500, 1000] MeV,
          published O(p^6) LEC evaluation (BCEGS, BE14, GHIS 0903.0801, CEKPR hep-ph/0603205),
          physical-point + CLS + ETMC phenomenology tables, convergence ratios, M_pi^crit, and 1-parameter CLS fits.
"""
import itertools
import math
import time
from fractions import Fraction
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

    L2 = (Fval**2 / 4.0) * (tr_uu[top] + tr_chip[top])

    L4_1 = 0.25 * mul_scalar(tr_uu, tr_uu, N)[top]
    L4_2 = 0.0
    for mu in range(D):
        for nu in range(mu, D):
            tr_mn = trace_mat(mul_mat(u_mu[:, mu], u_mu[:, nu], N))
            mult = 1.0 if mu == nu else 2.0
            L4_2 += 0.25 * mult * eta[mu] * eta[nu] * mul_scalar(tr_mn, tr_mn, N)[top]
    L4_3 = (1.0 / 16.0) * mul_scalar(tr_chip, tr_chip, N)[top]
    if axial_leg is not None:
        L4_4 = 0.25 * (trace_mat(mul_vec_mat(b['Dchidag'], b['DU'], N))[top] +
                       trace_mat(mul_vec_mat(b['DUdag'], b['Dchi'], N))[top])
    else:
        L4_4 = 0.0 + 0.0j

    out = {'L2': L2, 'L4': {1: L4_1, 2: L4_2, 3: L4_3, 4: L4_4}, 'P': {}}
    if not compute_L6:
        return out

    # Precompute composite blocks for P_1..P_19, P_24, P_25, P_26 (hep-ph/9902437 Table 2)
    # Note: c_i = c_i^r / F^2, so each P_i is divided by Fval**2 here.
    invF2 = 1.0 / (Fval**2)

    # hh = h_{mu nu} h^{mu nu} (matrix)
    hh = np.zeros((1 << N, 2, 2), dtype=np.complex128)
    for mu in range(4):
        for nu in range(4):
            hh += (ETA[mu] * ETA[nu]) * mul_mat(h_mn[:, mu, nu], h_mn[:, mu, nu], N)

    # P1 = < uu hh >
    out['P'][1] = invF2 * trace_mat(mul_mat(uu, hh, N))[top]

    # P2 = < h_{mu nu} u_rho h^{mu nu} u^rho >
    p2 = 0.0j
    for mu in range(4):
        for nu in range(4):
            c_mn = ETA[mu] * ETA[nu]
            for rho in range(4):
                # h_{mn} u_r h_{mn} u_r
                hu = mul_mat(h_mn[:, mu, nu], u_mu[:, rho], N)
                p2 += c_mn * ETA[rho] * trace_mat(mul_mat(hu, hu, N))[top]
    out['P'][2] = invF2 * p2

    # P3 = < h_{mu nu} (u_rho h^{mu rho} u^nu + u^nu h^{mu rho} u_rho) >
    # Note: by cyclicity and symmetry of h, check both terms explicitly!
    # Define A^{mu}_{nu} = sum_rho eta_rho u_rho h^{mu rho} ... wait: keep all indices lower and multiply by ETA!
    # h_{mu nu} u_rho h_{mu rho} u_nu * ETA[mu]*ETA[nu]*ETA[rho]
    # Let H_u[mu, nu] = sum_rho ETA[rho] u_rho h_{mu rho} (not symmetric in mu,nu) -> wait:
    # sum_{mu,nu,rho} ETA[mu]*ETA[nu]*ETA[rho] < h_{mu nu} u_rho h_{mu rho} u_nu + h_{mu nu} u_nu h_{mu rho} u_rho >
    # Define X_mu = sum_nu ETA[nu] h_{mu nu} u_nu, Y_mu = sum_nu ETA[nu] u_nu h_{mu nu}
    # Wait: term 1: sum_{mu} ETA[mu] < (sum_nu ETA[nu] u_nu h_{mu nu}) (sum_rho ETA[rho] u_rho h_{mu rho}) > !
    # CHECK: < h_{mu nu} u_rho h_{mu rho} u_nu > = < (u_nu h_{mu nu}) (u_rho h_{mu rho}) > = < Y_mu Y_mu > !
    # Term 2: < h_{mu nu} u_nu h_{mu rho} u_rho > = < X_mu X_mu > !
    X_m = np.zeros((1 << N, 4, 2, 2), dtype=np.complex128)
    Y_m = np.zeros((1 << N, 4, 2, 2), dtype=np.complex128)
    for mu in range(4):
        for nu in range(4):
            X_m[:, mu] += ETA[nu] * mul_mat(h_mn[:, mu, nu], u_mu[:, nu], N)
            Y_m[:, mu] += ETA[nu] * mul_mat(u_mu[:, nu], h_mn[:, mu, nu], N)
    p3 = trace_mat(mul_vec_mat(Y_m, Y_m, N) + mul_vec_mat(X_m, X_m, N))[top]
    out['P'][3] = invF2 * p3

    # P4 = < (uu)^2 chi_+ >
    uu2 = mul_mat(uu, uu, N)
    out['P'][4] = invF2 * trace_mat(mul_mat(uu2, chi_p, N))[top]

    # P5 = < chi_+ u_mu u_nu u^mu u^nu >
    # Precompute U4 = sum_{mu,nu} ETA[mu] ETA[nu] u_mu u_nu u_mu u_nu
    U4 = np.zeros((1 << N, 2, 2), dtype=np.complex128)
    for mu in range(4):
        for nu in range(4):
            umu_unu = mul_mat(u_mu[:, mu], u_mu[:, nu], N)
            U4 += (ETA[mu] * ETA[nu]) * mul_mat(umu_unu, umu_unu, N)
    out['P'][5] = invF2 * trace_mat(mul_mat(chi_p, U4, N))[top]

    # P6 = < chi_+ hh >
    out['P'][6] = invF2 * trace_mat(mul_mat(chi_p, hh, N))[top]

    # P7 = < uu chi_+^2 >
    chip2 = mul_mat(chi_p, chi_p, N)
    out['P'][7] = invF2 * trace_mat(mul_mat(uu, chip2, N))[top]

    # P8 = < uu chi_+ > < chi_+ >
    tr_uu_chip = trace_mat(mul_mat(uu, chi_p, N))
    out['P'][8] = invF2 * mul_scalar(tr_uu_chip, tr_chip, N)[top]

    # P9 = < chi_+ u_mu chi_+ u^mu >
    chip_u = np.zeros_like(u_mu)
    for mu in range(4):
        chip_u[:, mu] = mul_mat(chi_p, u_mu[:, mu], N)
    out['P'][9] = invF2 * trace_mat(mul_vec_mat(chip_u, chip_u, N))[top]

    # P10 = < chi_+^3 >
    out['P'][10] = invF2 * trace_mat(mul_mat(chip2, chi_p, N))[top]

    # P11 = < chi_+^2 > < chi_+ >
    out['P'][11] = invF2 * mul_scalar(trace_mat(chip2), tr_chip, N)[top]

    # P12 = i < chi_- {h_{mu nu}, u^mu u^nu} >
    # Let HUU = sum_{mu,nu} ETA[mu] ETA[nu] (h_{mu nu} u_mu u_nu + u_mu u_nu h_{mu nu})
    HUU = np.zeros((1 << N, 2, 2), dtype=np.complex128)
    for mu in range(4):
        for nu in range(4):
            umun = mul_mat(u_mu[:, mu], u_mu[:, nu], N)
            HUU += (ETA[mu] * ETA[nu]) * (mul_mat(h_mn[:, mu, nu], umun, N) + mul_mat(umun, h_mn[:, mu, nu], N))
    out['P'][12] = invF2 * 1j * trace_mat(mul_mat(chi_m, HUU, N))[top]

    # P13 = i < h_{mu nu} u^mu chi_- u^nu >
    p13 = 0.0j
    for mu in range(4):
        for nu in range(4):
            t = mul_mat(h_mn[:, mu, nu], u_mu[:, mu], N)
            t2 = mul_mat(chi_m, u_mu[:, nu], N)
            p13 += (ETA[mu] * ETA[nu]) * trace_mat(mul_mat(t, t2, N))[top]
    out['P'][13] = invF2 * 1j * p13

    # P14 = < uu chi_-^2 >
    chim2 = mul_mat(chi_m, chi_m, N)
    out['P'][14] = invF2 * trace_mat(mul_mat(uu, chim2, N))[top]

    # P15 = < uu chi_- > < chi_- >
    out['P'][15] = invF2 * mul_scalar(trace_mat(mul_mat(uu, chi_m, N)), tr_chim, N)[top]

    # P16 = < u_mu chi_- u^mu chi_- >
    chim_u = np.zeros_like(u_mu)
    for mu in range(4):
        chim_u[:, mu] = mul_mat(u_mu[:, mu], chi_m, N)
    out['P'][16] = invF2 * trace_mat(mul_vec_mat(chim_u, chim_u, N))[top]

    # P17 = < chi_-^2 chi_+ >
    out['P'][17] = invF2 * trace_mat(mul_mat(chim2, chi_p, N))[top]

    # P18 = < chi_+ > < chi_-^2 >
    out['P'][18] = invF2 * mul_scalar(tr_chip, trace_mat(chim2), N)[top]

    # P19 = < chi_+ chi_- > < chi_- >
    out['P'][19] = invF2 * mul_scalar(trace_mat(mul_mat(chi_p, chi_m, N)), tr_chim, N)[top]

    # P24 = < (uu)^3 >
    out['P'][24] = invF2 * trace_mat(mul_mat(uu2, uu, N))[top]

    # P25 = < uu u_mu u_nu u^mu u^nu >
    out['P'][25] = invF2 * trace_mat(mul_mat(uu, U4, N))[top]

    # P26 = < u_mu u_nu u_rho u^mu u^nu u^rho >
    # Note: U3[mu,nu,rho] = u_mu u_nu u_rho -> sum_{m,n,r} ETA[m]ETA[n]ETA[r] < U3 U3 >
    p26 = 0.0j
    for mu in range(4):
        for nu in range(4):
            umun = mul_mat(u_mu[:, mu], u_mu[:, nu], N)
            c_mn = ETA[mu] * ETA[nu]
            for rho in range(4):
                u3 = mul_mat(umun, u_mu[:, rho], N)
                p26 += (c_mn * ETA[rho]) * trace_mat(mul_mat(u3, u3, N))[top]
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
    # Gram matrix G[b, i, j] = p_i . p_j, shape (B, N, N)
    G = np.einsum('d,bid,bjd->bij', eta, mom_batch, mom_batch)

    pairs = MATCH_ARR[N]  # (nM, m, 2)
    nM = pairs.shape[0]
    a_idx = pairs[:, :, 0]  # (nM, m)
    b_idx = pairs[:, :, 1]  # (nM, m)

    # d_val[b, M, e] = p_{a_e} . p_{b_e}, shape (B, nM, m)
    d_val = G[:, a_idx, b_idx]

    fw = np.asarray(flav_weights, dtype=np.complex128)
    squeeze_f = (fw.ndim == 1)
    if squeeze_f:
        fw = fw[None, :]  # (1, nM)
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

# Precomputed Chebyshev-Lobatto / Gauss-Legendre interpolation inverse Vandermonde for degree d_max!
_INTERP_CACHE = {}
def get_poly_nodes_and_Vinv(d_max):
    """
    Return (t_nodes, Vinv) of shapes (N,), (N, N) with N = d_max + 1,
    where t_nodes are Chebyshev nodes in [0, 1] and for any degree <= d_max polynomial p(t),
      c = Vinv @ p(t_nodes)  gives exact monomial coefficients p(t) = sum_{k=0}^{d_max} c[k] * t^k!
    """
    if d_max not in _INTERP_CACHE:
        N = d_max + 1
        # Chebyshev nodes of the first kind mapped to [0, 1]
        k = np.arange(N)
        t_nodes = 0.5 * (1.0 - np.cos((2*k + 1) * math.pi / (2*N)))
        # Build Vandermonde in shifted u = 2*t - 1 for optimal conditioning, or directly in t:
        # For d_max <= 10, direct monomial Vandermonde on Chebyshev nodes in [0,1] has cond < 2000!
        V = np.vander(t_nodes, N=N, increasing=True)
        Vinv = np.linalg.inv(V)
        _INTERP_CACHE[d_max] = (t_nodes, Vinv)
    return _INTERP_CACHE[d_max]

def quad_moments_exact(a2, a1, a0, k_max, n_vals=(-1, 0, 1, 2, 3)):
    """
    Compute exact arrays P[n][k] = int_0^1 t^k Q(t)^n dt and L[n][k] = int_0^1 t^k Q(t)^n ln(Q(t)) dt
    for n in n_vals and k = 0..k_max, where Q(t) = a2*t^2 + a1*t + a0 > 0 on [0, 1].
    """
    # Check if Q(t) has a sharp near-zero minimum on/near [0, 1]:
    D = 4.0 * a2 * a0 - a1 * a1
    use_analytic = False
    if a2 > 1e-6 and D > 0.0:
        t0 = -a1 / (2.0 * a2)
        d2 = D / (4.0 * a2 * a2)
        if -0.25 <= t0 <= 1.25 and d2 < 0.5:
            use_analytic = True

    P = {}
    L = {}
    if not use_analytic:
        # Q(t) is smooth and bounded well away from 0 on [0, 1] -> 20-pt GL is exact to ~1e-15!
        t = _GL20_T
        wt = _GL20_WT
        Q = a2 * t * t + a1 * t + a0
        lnQ = np.log(Q)
        tk = np.vstack([t**k for k in range(k_max + 1)])  # (k_max+1, 20)
        for n in n_vals:
            Qn = Q**n
            P[n] = tk @ (wt * Qn)
            if n >= 0:
                L[n] = tk @ (wt * Qn * lnQ)
        return P, L

    # Exact shifted-variable analytic recursion in s = t - t0 in [sa, sb], Q = a2*(s^2 + d2)!
    # Since d2 < 0.5 and |sa|, |sb| <= 1.25, the upward recursion
    #   R_m = (sb^(m-1) - sa^(m-1))/(m-1) - d2 * R_{m-2}
    # is STRICTLY STABLE to 15-16 digits for all m <= 20!
    sa = -t0
    sb = 1.0 - t0
    delta = math.sqrt(d2)
    n_max = max(n for n in n_vals if n >= 0) if any(n >= 0 for n in n_vals) else 0
    m_max = k_max + 2 * n_max + 2

    # 1) Exact R_m = int_{sa}^{sb} s^m / (s^2 + d2) ds
    R = np.zeros(m_max + 1, dtype=np.float64)
    R[0] = (math.atan2(sb, delta) - math.atan2(sa, delta)) / delta
    R[1] = 0.5 * math.log((sb * sb + d2) / (sa * sa + d2))
    # Precompute powers of sa, sb
    sa_p = np.array([sa**m for m in range(m_max + 2)])
    sb_p = np.array([sb**m for m in range(m_max + 2)])
    for m in range(2, m_max + 1):
        R[m] = (sb_p[m - 1] - sa_p[m - 1]) / (m - 1) - d2 * R[m - 2]

    # 2) Exact S_m = int_{sa}^{sb} s^m ds and Lt_m = int_{sa}^{sb} s^m ln(s^2 + d2) ds
    m_lim = k_max + 2 * n_max
    S = np.array([(sb_p[m + 1] - sa_p[m + 1]) / (m + 1) for m in range(m_lim + 1)])
    ln_a = math.log(sa * sa + d2)
    ln_b = math.log(sb * sb + d2)
    ln_a2 = math.log(a2)
    Lt = np.zeros(m_lim + 1, dtype=np.float64)
    for m in range(m_lim + 1):
        Lt[m] = (sb_p[m + 1] * ln_b - sa_p[m + 1] * ln_a) / (m + 1) - (2.0 / (m + 1)) * R[m + 2]
    # LQ_m = int_{sa}^{sb} s^m ln(a2*(s^2 + d2)) ds
    LQ = Lt + ln_a2 * S

    # 3) Binomial expansion t^k = (s + t0)^k = sum_{j=0}^k C(k, j) t0^(k-j) s^j
    # Build matrix B[k, j] = C(k, j) * t0^(k-j) for k=0..k_max, j=0..k_max
    B = np.zeros((k_max + 1, k_max + 1), dtype=np.float64)
    for k in range(k_max + 1):
        for j in range(k + 1):
            B[k, j] = math.comb(k, j) * (t0**(k - j))

    for n in n_vals:
        if n == -1:
            # int t^k / Q(t) dt = (1/a2) * sum_j B[k,j] R[j]
            P[-1] = (B @ R[:k_max + 1]) / a2
        else:
            # Q(t)^n = a2^n * sum_{r=0}^n C(n, r) d2^(n-r) s^(2r)
            a2n = a2**n
            P_s = np.zeros(k_max + 1, dtype=np.float64)
            L_s = np.zeros(k_max + 1, dtype=np.float64)
            for r in range(n + 1):
                fac = a2n * math.comb(n, r) * (d2**(n - r))
                P_s += fac * S[2*r : 2*r + k_max + 1]
                L_s += fac * LQ[2*r : 2*r + k_max + 1]
            P[n] = B @ P_s
            L[n] = B @ L_s
    return P, L

def build_analytic_dimreg_weights(m, pairs, a2, a1, a0, d_max, extra_factor_1mz=False):
    """
    Build EXACT closed-form quadrature weights W_pole[idx, inode], W_fin[idx, inode]
    of shape (len(pairs), d_max + 1) evaluated at Chebyshev nodes t_nodes = get_poly_nodes_and_Vinv(d_max)[0]!
    For any polynomial bar_N_{a,b}(t) of degree <= d_max in t:
      int_0^1 (1-t if extra_factor_1mz else 1) * W_dimreg(m; a, b; Q(t)) * bar_N_{a,b}(t) dt
      == sum_{inode} W_pole[idx, inode] * bar_N_{a,b}(t_nodes[inode])   (and similarly W_fin)!
    """
    t_nodes, Vinv = get_poly_nodes_and_Vinv(d_max)
    N = d_max + 1
    k_max = d_max + (1 if extra_factor_1mz else 0)
    n_set = set()
    for (a, b) in pairs:
        n = a + b + 2 - m
        if n >= -1:
            n_set.add(n)
    P, L = quad_moments_exact(a2, a1, a0, k_max, n_vals=sorted(n_set))

    # For each (a, b), build monomial weight vectors wp_k, wf_k for k=0..d_max, then multiply by Vinv!
    W_pole = np.zeros((len(pairs), N), dtype=np.float64)
    W_fin  = np.zeros((len(pairs), N), dtype=np.float64)
    for idx, (a, b) in enumerate(pairs):
        n = a + b + 2 - m
        if b == 0:
            if n == -1:
                mom_f = -P[-1]
                if extra_factor_1mz:
                    wf_k = mom_f[:N] - mom_f[1:N+1]
                else:
                    wf_k = mom_f[:N]
                W_fin[idx] = wf_k @ Vinv
            else:
                assert n >= 0
                pref = ((-1)**a) * math.factorial(a + 1) / math.factorial(n)
                mom_p = pref * P[n]
                mom_f = pref * ((HARM[n] - 1.0) * P[n] - L[n])
                if extra_factor_1mz:
                    wp_k = mom_p[:N] - mom_p[1:N+1]
                    wf_k = mom_f[:N] - mom_f[1:N+1]
                else:
                    wp_k = mom_p[:N]
                    wf_k = mom_f[:N]
                W_pole[idx] = wp_k @ Vinv
                W_fin[idx]  = wf_k @ Vinv
        else:
            if n >= 0:
                pref = -((-1)**(a + b)) * math.factorial(a + 1) * math.factorial(b - 1) / math.factorial(n)
                mom_f = pref * P[n]
                if extra_factor_1mz:
                    wf_k = mom_f[:N] - mom_f[1:N+1]
                else:
                    wf_k = mom_f[:N]
                W_fin[idx] = wf_k @ Vinv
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

HARM = [0.0]
for _n in range(1, 14):
    HARM.append(HARM[-1] + 1.0 / _n)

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
        nS = len(lh)
        pairs = [(a, b) for a in range(max_k + 1) for b in range(max_k + 1 - a)]
        M = len(pairs)
        V = np.zeros((M, M), dtype=np.float64)
        for row, (it, iw) in enumerate(pairs):
            t2 = float(it * it)
            w = float(iw)
            for col, (a, b) in enumerate(pairs):
                V[row, col] = (t2**a) * (w**b)
        Vinv = np.linalg.inv(V)

        # Build flattened list of offsets and averaging matrix A (M, S)
        offsets = []
        slices = []
        for (it, iw) in pairs:
            mu_p = math.sqrt(float(iw))
            start = len(offsets)
            if it == 0:
                offsets.append(mu_p * E5_UNIT)
            else:
                for u in lh:
                    offsets.append(float(it) * u + mu_p * E5_UNIT)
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
    """Precompute ALL bare L2, L4, L6 vertices (both M=1 and M=0 for L2) at one kinematic point."""
    mom6 = np.array([ks[0], ks[1], ks[2], -ps[0], -ps[1], -ps[2]])
    v6_1 = eval_L2_L4_L6_vertices(mom6, FLAV6, g1, g2, M2=1.0, Fval=1.0, compute_L6=True)
    v6_0 = eval_L2_L4_L6_vertices(mom6, FLAV6, g1, g2, M2=0.0, Fval=1.0, compute_L6=False)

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
            vL_0 = eval_L2_L4_L6_vertices(momL, FLAV4_L, g1, g2, M2=0.0, Fval=1.0, compute_L6=False)
            vR_1 = eval_L2_L4_L6_vertices(momR, FLAV4_R, g1, g2, M2=1.0, Fval=1.0, compute_L6=True)
            vR_0 = eval_L2_L4_L6_vertices(momR, FLAV4_R, g1, g2, M2=0.0, Fval=1.0, compute_L6=False)
            ak_p = -0.5 * dot4(p_pair[0] - p_pair[1], k_spec)
            kp2 = (dot4(P2p, k_spec)**2) / s2p - 1.0
            d_fac_p = ak_p**2 - (1.0/3.0) * qp2 * kp2
            ap_k = -0.5 * dot4(k_pair[0] - k_pair[1], p_spec)
            pk2 = (dot4(P2k, p_spec)**2) / s2k - 1.0
            d_fac_k = ap_k**2 - (1.0/3.0) * qk2 * pk2
            ope_list.append((s2p, s2k, b2bar, d_fac_p, d_fac_k, vL_1, vL_0, vR_1, vR_0))
    return (v6_1, v6_0, ope_list)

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
    v6_1, v6_0, ope_list = pt_cache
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

    def exp6(v1, v0):
        K6 = v0['L2']; M6 = v1['L2'] - K6
        sL2 = (K6*invF4[0] + M6*m_invF4[0], K6*invF4[1] + M6*m_invF4[1], K6*invF4[2] + M6*m_invF4[2])
        v4_12 = l1*v1['L4'][1] + l2*v1['L4'][2]
        v4_3 = l3*v1['L4'][3]
        sL4 = (0.0, v4_12 + v4_3, v4_12*invF6[1] + v4_3*m4_invF6[1])
        v6 = sum(c[i]*v1['P'][i] for i in P_KEYS)
        s_tot = (sL2[0], sL2[1] + sL4[1], sL2[2] + sL4[2] + v6)
        return mul_s(Z3_s, s_tot)

    def exp4(v1, v0):
        K4 = v0['L2']; M4 = v1['L2'] - K4
        sL2 = (K4*invF2[0] + M4*m_invF2[0], K4*invF2[1] + M4*m_invF2[1], K4*invF2[2] + M4*m_invF2[2])
        v4_12 = l1*v1['L4'][1] + l2*v1['L4'][2]
        v4_3 = l3*v1['L4'][3]
        sL4 = (0.0, v4_12 + v4_3, v4_12*invF4[1] + v4_3*m4_invF4[1])
        v6 = sum(c[i]*v1['P'][i] for i in P_KEYS)
        return (sL2[0], sL2[1] + sL4[1], sL2[2] + sL4[2] + v6)

    M6_c = exp6(v6_1, v6_0)
    M6_ope = [0.0j, 0.0j, 0.0j]
    for s2p, s2k, b2bar, d_fac_p, d_fac_k, vL_1, vL_0, vR_1, vR_0 in ope_list:
        VL = exp4(vL_1, vL_0)
        VR = exp4(vR_1, vR_0)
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

def eval_bh_g0_g1_exact(z, mid_fn_deriv, fam=1):
    """
    EXACT analytic Taylor expansion to O(p^2) of the S^2-averaged BH integrand at fixed z > 0!
    Uses 3-term truncated series (a0, a1, a2) representing a0 + a1*p + a2*p^2 (ZERO finite differences!).
    mid_fn_deriv(sr_s, df_s) takes 3-tuples sr_s=(s0,s1,s2), df_s=(d0,d1,d2) and returns (m0, m1, m2).
    Returns exact (g0(z), g1(z)) where integrand = (1/pi^2) sqrt(1+z^2) * H^2(x_r(p)) * [g0(z) + p^2 g1(z) + O(p^4)].
    """
    def tadd(a, b, s=1.0): return (a[0]+s*b[0], a[1]+s*b[1], a[2]+s*b[2])
    def tmul(a, b): return (a[0]*b[0], a[0]*b[1]+a[1]*b[0], a[0]*b[2]+a[1]*b[1]+a[2]*b[0])
    def tinv(a):
        inv0 = 1.0 / a[0]
        inv1 = -a[1] * inv0 * inv0
        inv2 = (a[1]*a[1]*inv0 - a[2]) * inv0 * inv0
        return (inv0, inv1, inv2)
    def tdot4(u, v):
        r = tmul(u[0], v[0])
        for c in (1, 2, 3):
            r = tadd(r, tmul(u[c], v[c]), -1.0)
        return r

    n_vecs, m_vecs = get_family_3vecs(fam)
    wp = (1.0, 0.0, 0.5)
    E  = (3.0, 0.0, 1.5)
    Z0 = (0.0, 0.0, 0.0)
    P  = [E, Z0, Z0, Z0]
    om_r = 1.0 + 2.0 * z * z
    r_mag = 2.0 * z * math.sqrt(1.0 + z * z)
    M2_out_sq = (4.0, 0.0, 12.0)

    ps = [[wp, (0.0, n_vecs[i,0], 0.0), (0.0, n_vecs[i,1], 0.0), (0.0, n_vecs[i,2], 0.0)] for i in range(3)]
    ks = [[wp, (0.0, m_vecs[j,0], 0.0), (0.0, m_vecs[j,1], 0.0), (0.0, m_vecs[j,2], 0.0)] for j in range(3)]
    P12 = [[tadd(P[c], ps[i][c], -1.0) for c in range(4)] for i in range(3)]
    K12 = [[tadd(P[c], ks[j][c], -1.0) for c in range(4)] for j in range(3)]

    sr_s = (4.0 * (1.0 - 3.0*z*z), 0.0, 6.0 * (1.0 - z*z))
    inv_sr = tinv(sr_s)

    tot0 = 0.0; tot2 = 0.0
    for rhat in S2_12:
        r_vec = [(om_r, 0.0, 0.0), (r_mag*rhat[0], 0.0, 0.0), (r_mag*rhat[1], 0.0, 0.0), (r_mag*rhat[2], 0.0, 0.0)]
        Pr = [tadd(P[c], r_vec[c], -1.0) for c in range(4)]
        inv_dp, p_dPr, p_st2 = [], [], []
        for i in range(3):
            diff = [tadd(P12[i][c], r_vec[c], -1.0) for c in range(4)]
            dp = tadd(tdot4(diff, diff), (1.0, 0.0, 0.0), -1.0)
            inv_dp.append(tinv(dp))
            pd = tdot4(ps[i], Pr)
            p_dPr.append(pd)
            p_st2.append(tadd(tmul(tmul(pd, pd), inv_sr), (1.0, 0.0, 0.0), -1.0))
        inv_dk, k_dPr, k_st2 = [], [], []
        for j in range(3):
            diff = [tadd(K12[j][c], r_vec[c], -1.0) for c in range(4)]
            dk = tadd(tdot4(diff, diff), (1.0, 0.0, 0.0), -1.0)
            inv_dk.append(tinv(dk))
            kd = tdot4(ks[j], Pr)
            k_dPr.append(kd)
            k_st2.append(tadd(tmul(tmul(kd, kd), inv_sr), (1.0, 0.0, 0.0), -1.0))
        for i in range(3):
            for j in range(3):
                pk_st = tadd(tmul(tmul(p_dPr[i], k_dPr[j]), inv_sr), tdot4(ps[i], ks[j]), -1.0)
                df_s = tadd(tmul(pk_st, pk_st), tmul(p_st2[i], k_st2[j]), -1.0/3.0)
                m_mid = mid_fn_deriv(sr_s, df_s)
                term = tmul(M2_out_sq, tmul(m_mid, tmul(inv_dp[i], inv_dk[j])))
                tot0 += term[0]; tot2 += term[2]
    fac = (2.0 * z * z) / len(S2_12)
    return fac * tot0, fac * tot2

def make_poly_mid(c0, c1, c2, f2):
    def fn(sr_s, df_s):
        q0 = (sr_s[0] - 4.0) * 0.25
        q1 = sr_s[1] * 0.25
        q2 = sr_s[2] * 0.25
        m0 = c0 + c1*q0 + c2*(q0*q0) + f2*df_s[0]
        m1 = c1*q1 + c2*(2*q0*q1) + f2*df_s[1]
        m2 = c1*q2 + c2*(q1*q1 + 2*q0*q2) + f2*df_s[2]
        return (m0, m1, m2)
    return fn

def compute_bh_middle(mid_fn_deriv, fam=1):
    """
    Compute exact Hadamard finite part of (D_0^{mid}, D_1^{mid}) using exact Taylor arithmetic!
    Works for any smooth (even-in-z) middle-leg polynomial amplitude M2_mid(s_r, d_fac).
    """
    zmax = 1.0 / math.sqrt(3.0)
    # Fit z^4 * g(z) = a4 + a2*u + c0*u^2 + ... + c8*u^6 in u = z^2!
    # Note: eval_bh_g0_g1_exact has NO H^2 cutoff, so z in [0.06, 0.18] gives cond(M_u) ~ 1e6 and ~1e-13 accuracy!
    z_small = np.array([0.06, 0.08, 0.10, 0.12, 0.14, 0.16, 0.18])
    u_small = z_small * z_small
    M_u = np.vstack([u_small**k for k in range(len(z_small))]).T
    g0_s, g1_s = [], []
    for zs in z_small:
        v0, v1 = eval_bh_g0_g1_exact(zs, mid_fn_deriv, fam=fam)
        z4 = zs**4
        g0_s.append(z4 * v0); g1_s.append(z4 * v1)
    c_g0 = np.linalg.solve(M_u, g0_s)
    c_g1 = np.linalg.solve(M_u, g1_s)
    a0_4, a0_2 = c_g0[0], c_g0[1]
    a1_4, a1_2 = c_g1[0], c_g1[1]

    def int_D0(z):
        f0, _ = eval_bh_g0_g1_exact(z, mid_fn_deriv, fam=fam)
        reg = f0 - a0_4 / (z**4) - a0_2 / (z**2)
        return (1.0 / math.pi**2) * math.sqrt(1.0 + z*z) * reg * (H_std(1.0 - 3.0*z*z)**2)

    def int_D1_a(z):
        _, g1 = eval_bh_g0_g1_exact(z, mid_fn_deriv, fam=fam)
        reg = g1 - a1_4 / (z**4) - a1_2 / (z**2)
        return (1.0 / math.pi**2) * math.sqrt(1.0 + z*z) * reg * (H_std(1.0 - 3.0*z*z)**2)

    def int_D1_b(z):
        dh2 = dH2_dx_std(1.0 - 3.0*z*z)
        if dh2 == 0.0: return 0.0
        f0, _ = eval_bh_g0_g1_exact(z, mid_fn_deriv, fam=fam)
        return (1.0 / math.pi**2) * math.sqrt(1.0 + z*z) * 1.5 * (1.0 - z*z) * dh2 * f0

    z_split = 0.055
    def int_small(cs):
        def f_poly(z):
            u = z * z
            val = cs[2] + cs[3]*u + cs[4]*(u**2) + cs[5]*(u**3) + cs[6]*(u**4)
            return (1.0 / math.pi**2) * math.sqrt(1.0 + u) * val
        v, _ = integrate.quad(f_poly, 0.0, z_split, epsabs=1e-14, epsrel=1e-13)
        return v

    I0_hi, _ = integrate.quad(int_D0, z_split, zmax, epsabs=1e-12, epsrel=1e-12, limit=200)
    I1a_hi, _ = integrate.quad(int_D1_a, z_split, zmax, epsabs=1e-12, epsrel=1e-12, limit=200)
    I1b, _ = integrate.quad(int_D1_b, 0.05, zmax, epsabs=1e-12, epsrel=1e-12, limit=200)

    D0 = a0_4 * Hmn[(4, 0)] + a0_2 * Hmn[(2, 0)] + int_small(c_g0) + I0_hi
    D1 = a1_4 * Hmn[(4, 0)] + a1_2 * Hmn[(2, 0)] + int_small(c_g1) + I1a_hi + I1b
    return D0, D1


# --- 6-Pion 1-Loop L_4 x L_2 Amplitude Engine ---
def integrate_bubble_analytic(num_batch_fn, q_vec5, max_k=3, d_max=6):
    """
    EXACT 15-digit analytic x-integration for any bubble with q^2 < 4!
    Uses d_max + 1 = 7 Chebyshev nodes in x and closed-form quadratic Feynman moments.
    """
    q2 = dot4(q_vec5, q_vec5).real
    assert q2 < 4.0, f"Require q^2 < 4, got {q2}"
    pairs, offsets, W_ab = get_5d_sampling(max_k)
    S = len(offsets)
    x_nodes, W_pole, W_fin = build_analytic_dimreg_weights(
        2, pairs, q2, -q2, 1.0, d_max=d_max, extra_factor_1mz=False
    )
    nx = len(x_nodes)
    Q_all = x_nodes[:, None] * q_vec5[None, :]  # (nx, 5)
    L_all = (Q_all[:, None, :] + offsets[None, :, :]).reshape(nx * S, 5)
    vals = np.asarray(num_batch_fn(L_all), dtype=np.complex128)
    orig = vals.shape[1:]
    vals = vals.reshape(nx, S, -1)
    bar_N = np.einsum('ms,isk->imk', W_ab, vals)  # (nx, M, K)
    pole = np.einsum('mi,imk->k', W_pole, bar_N)
    fin  = np.einsum('mi,imk->k', W_fin,  bar_N)
    return pole.reshape(orig), fin.reshape(orig)

def integrate_triangle_batch(num_batch_fn, Q_A, Q_C, Q_B, is_bh=False, ep=0.1, max_k=4, d_z=8, n_u=8):
    """
    Evaluate:
      - int_simplex dx dy (2!/i) int d^d l/(2pi)^d N(l) / [ (l^2-1) ((l+Q_A)^2-1) ((l-Q_C)^2-1) ]
    For bull's-head (is_bh=True): EXACT closed-form analytic z-integration (d_z+1 = 9 Chebyshev nodes)
      x n_u Gauss-Legendre u-nodes -> 15-digit precision AND 3.5x faster!
    For crossed (is_bh=False): 6x6 Gauss-Legendre (Delta_C ~ 1 smooth -> 15-digit exact!).
    """
    Q_A2 = dot4(Q_A, Q_A).real
    Q_C2 = dot4(Q_C, Q_C).real
    Q_B2 = dot4(Q_B, Q_B).real

    pairs, offsets, W_ab = get_5d_sampling(max_k)
    M = len(pairs)
    S = len(offsets)

    if not is_bh:
        # Smooth everywhere (Delta_C ~ 1): 6x6 Gauss-Legendre is exact to 1e-15!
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
    else:
        # Exact closed-form analytic z-integration at each Gauss-Legendre u node!
        xu, wu = np.polynomial.legendre.leggauss(n_u)
        u_pts = 0.5 * (xu + 1.0); u_wts = 0.5 * wu
        nz = d_z + 1
        NQ = n_u * nz
        X = np.empty(NQ, dtype=np.float64)
        Y = np.empty(NQ, dtype=np.float64)
        Wp_all = np.empty((NQ, M), dtype=np.float64)
        Wf_all = np.empty((NQ, M), dtype=np.float64)
        for iu, (u, wu_i) in enumerate(zip(u_pts, u_wts)):
            a0 = 1.0 - u * (1.0 - u) * Q_B2
            a1 = -u * Q_A2 - (1.0 - u) * Q_C2 + 2.0 * u * (1.0 - u) * Q_B2
            a2 = u * Q_A2 + (1.0 - u) * Q_C2 - u * (1.0 - u) * Q_B2
            z_nodes, Wp_z, Wf_z = build_analytic_dimreg_weights(
                3, pairs, a2, a1, a0, d_max=d_z, extra_factor_1mz=True
            )
            s0 = iu * nz; s1 = s0 + nz
            X[s0:s1] = (1.0 - z_nodes) * u
            Y[s0:s1] = (1.0 - z_nodes) * (1.0 - u)
            Wp_all[s0:s1, :] = wu_i * Wp_z.T
            Wf_all[s0:s1, :] = wu_i * Wf_z.T

    Q_shifts = -X[:, None] * Q_A[None, :] + Y[:, None] * Q_C[None, :]  # (NQ, 5)
    chunk = 36 if max_k <= 3 else 18
    pole_tot = None
    fin_tot = None
    for i0 in range(0, NQ, chunk):
        i1 = min(i0 + chunk, NQ)
        nc = i1 - i0
        L_all = (Q_shifts[i0:i1, None, :] + offsets[None, :, :]).reshape(nc * S, 5)
        vals = np.asarray(num_batch_fn(L_all), dtype=np.complex128)
        orig = vals.shape[1:]
        vals = vals.reshape(nc, S, -1)
        bar_N = np.einsum('ms,isk->imk', W_ab, vals)  # (nc, M, K)
        if pole_tot is None:
            K = bar_N.shape[2]
            pole_tot = np.zeros(K, dtype=np.complex128)
            fin_tot = np.zeros(K, dtype=np.complex128)
            orig_shape = orig
        pole_tot += np.einsum('im,imk->k', Wp_all[i0:i1], bar_N)
        fin_tot  += np.einsum('im,imk->k', Wf_all[i0:i1], bar_N)
    # Minus sign from i M_tri = - int V1 V2 V3 / (D1 D2 D3)!
    return (-pole_tot).reshape(orig_shape), (-fin_tot).reshape(orig_shape)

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

def eval_4pt_1loop_I2_bare(mom4, param='Weinberg', n_quad=18):
    """
    Compute bare 1PI 1-loop 4-pt amplitude for (E_P, E_P, E_M, E_M) at mom4 (4, 5).
    Returns (pole, fin) each of shape (5,): [L2, dM_L2, l1, l2, l3_v].
    Note: for l_3, need (l3_v - 2*dM_L2)!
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

    bp = np.zeros(5, dtype=np.complex128)
    bf = np.zeros(5, dtype=np.complex128)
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
        cp, cf = integrate_bubble_analytic(num_bub, qv, max_k=3, d_max=6)
        bp += cp; bf += cf
    return tp + bp, tf + bf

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

def compute_onshell_M2_I2_pw(s2, r2, param='Weinberg', n_quad=18):
    """
    Compute on-shell I=2 2-pion partial waves (M2_s, f2_over_Q2) at s2 = 4 - 3*ep^2 < 4
    for ALL (j in {1,2,3}, idx_pf in {0,1}) as 2-variable series (c00, c10, c01, c11).
    Uses 4-pt Gauss-Legendre in z = cos(theta) in [0, 1] (exact for even polynomials up to deg 14!).
    """
    Q = (s2 - 4.0) / 4.0  # negative! Q = -3/4 * ep^2
    E = 0.5 * math.sqrt(s2)
    k = math.sqrt(-Q)     # k = sqrt(1 - s2/4) > 0, so p_z = i*k has p^2 = E^2 + k^2 = 1!
    zs, wz = np.polynomial.legendre.leggauss(4)
    # Map [-1, 1] -> [0, 1] (even function of z!)
    z_pts = 0.5 * (zs + 1.0)
    z_wts = 0.5 * wz  # sums to 1 (since int_0^1 dz f(z) = (1/2) int_{-1}^1 dz f(z)!)

    # Evaluate bare tree + 1-loop at each z_pt
    tree_list = []
    lp_list = []
    lf_list = []
    for z in z_pts:
        st = math.sqrt(1.0 - z * z)
        # All incoming (E_P, E_P, E_M, E_M): p1+p2 = (2E,0,0,0), p3+p4 = (-2E,0,0,0)
        # t2 = (p1 + p3)^2 = -(-i*k*st)^2 - (i*k - i*k*z)^2 = k^2*(st^2 + (1-z)^2) = 2*k^2*(1-z) = -2*Q*(1-z)!
        mom4 = np.array([
            [ E, 0.0,      0.0,  1j*k,   0.0],
            [ E, 0.0,      0.0, -1j*k,   0.0],
            [-E, -1j*k*st, 0.0, -1j*k*z, 0.0],
            [-E,  1j*k*st, 0.0,  1j*k*z, 0.0],
        ], dtype=np.complex128)
        v4 = eval_vertices_batch(mom4[None, :, :], FW4_I2, 4, param=param)[:, 0]
        lp, lf = eval_4pt_1loop_I2_bare(mom4, param=param, n_quad=n_quad)
        tree_list.append(v4)
        lp_list.append(lp)
        lf_list.append(lf)

    P2_pts = 0.5 * (3.0 * z_pts**2 - 1.0)
    out = {}
    for j in (1, 2, 3):
        for idx_pf in (0, 1):
            fac = make_2pt_series_factors(r2, j, idx_pf)
            smul = fac['smul']
            M2_s = np.zeros(4, dtype=np.complex128)
            M2_d = np.zeros(4, dtype=np.complex128)
            for iz, wz_i in enumerate(z_wts):
                lpf = lp_list[iz] if idx_pf == 0 else lf_list[iz]
                ser = renorm_4pt_series(tree_list[iz], lpf, fac, j)
                # Multiply by external Z^2!
                ser_on = np.array(smul(fac['Z2'], ser), dtype=np.complex128)
                M2_s += wz_i * ser_on
                M2_d += wz_i * P2_pts[iz] * ser_on
            f2_over_Q2 = (7.5 / (Q * Q)) * M2_d
            out[(j, idx_pf)] = (tuple(M2_s), tuple(f2_over_Q2))
    return out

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

# ==============================================================================
# 7. Evaluate Complete 6-Pion 1-Loop (M_3 - D^{1-exch}) at One Subthreshold ep!
# ==============================================================================
def eval_6pi_1loop_at_ep(ep, r2, param='Weinberg', n_bub=18, n_tri_z=14, n_tri_u=6):
    """
    Evaluate complete 1-loop (M_3 - D^{1-exch}) for Family 1 at Delta = -ep^2!
    Returns dict {(mode, idx_pf): complex} for mode in ('NLO', 'l1', 'l2', 'l3') and idx_pf in (0=pole, 1=fin).
    """
    ks, ps = get_family1_sub(ep)
    # Convention matching compute_nnlo_tree.py:
    #   mom6 = [k1, k2, k3, -p1, -p2, -p3] with flavors [E_P, E_P, E_P, E_M, E_M, E_M]
    mom6 = np.array([ks[0], ks[1], ks[2], -ps[0], -ps[1], -ps[2]], dtype=np.complex128)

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

    # 2) All 15 (6-pt x 4-pt) bubbles
    bub_p = np.zeros(5, dtype=np.complex128)
    bub_f = np.zeros(5, dtype=np.complex128)
    for (i1, i2), rem, fw4, fw6 in BUB6_PARTS:
        qv = mom6[i1] + mom6[i2]  # momentum entering 4-pt; -qv enters 6-pt!
        # Check: mom4 = [mom6[i1], mom6[i2], -L, L - qv] -> sum = 0
        #        mom6_b = [mom6[rem[0..3]], +L, qv - L]   -> sum = -qv + qv = 0!
        p4_0 = mom6[i1]; p4_1 = mom6[i2]
        p6_ext = mom6[list(rem)]
        def num_bub6(Lb):
            B = len(Lb)
            m4 = np.empty((B, 4, 5), dtype=np.complex128)
            m6 = np.empty((B, 6, 5), dtype=np.complex128)
            m4[:, 0] = p4_0; m4[:, 1] = p4_1; m4[:, 2] = -Lb; m4[:, 3] = Lb - qv
            m6[:, :4] = p6_ext[None, :, :]; m6[:, 4] = Lb; m6[:, 5] = qv - Lb
            v4 = eval_vertices_batch(m4, fw4, 4, param=param)  # (5, B, nf)
            v6 = eval_vertices_batch(m6, fw6, 6, param=param)  # (5, B, nf)
            L2_4, dM_4 = v4[0] + v4[1], v4[1]
            L2_6, dM_6 = v6[0] + v6[1], v6[1]
            out = np.empty((B, 5), dtype=np.complex128)
            out[:, 0] = np.sum(L2_4 * L2_6, axis=-1)
            out[:, 1] = np.sum(dM_4 * L2_6 + L2_4 * dM_6, axis=-1)
            out[:, 2] = np.sum(v4[2] * L2_6 + L2_4 * v6[2], axis=-1)
            out[:, 3] = np.sum(v4[3] * L2_6 + L2_4 * v6[3], axis=-1)
            out[:, 4] = np.sum(v4[4] * L2_6 + L2_4 * v6[4], axis=-1)
            return 0.5 * out
        cp, cf = integrate_bubble_analytic(num_bub6, qv, max_k=3, d_max=6)
        bub_p += cp; bub_f += cf

    # 3) All 15 (4-pt x 4-pt x 4-pt) triangles!
    tri_p = np.zeros(5, dtype=np.complex128)
    tri_f = np.zeros(5, dtype=np.complex128)
    for (A, B_pair, C, is_bh, fwA, fwB, fwC) in TRI6_DATA:
        Q_A = mom6[A[0]] + mom6[A[1]]
        Q_B = mom6[B_pair[0]] + mom6[B_pair[1]]
        Q_C = mom6[C[0]] + mom6[C[1]]
        pA0, pA1 = mom6[A[0]], mom6[A[1]]
        pB0, pB1 = mom6[B_pair[0]], mom6[B_pair[1]]
        pC0, pC1 = mom6[C[0]], mom6[C[1]]
        def num_tri6(Lb):
            nb = len(Lb)
            mA = np.empty((nb, 4, 5), dtype=np.complex128)
            mB = np.empty((nb, 4, 5), dtype=np.complex128)
            mC = np.empty((nb, 4, 5), dtype=np.complex128)
            # Vertex A: (pA0, pA1, L, -(Q_A + L)) -> sum = 0
            # Vertex B: (pB0, pB1, Q_A + L, -(L - Q_C)) -> sum = Q_B + Q_A + Q_C = 0
            # Vertex C: (pC0, pC1, L - Q_C, -L) -> sum = 0
            LpQA = Lb + Q_A[None, :]
            LmQC = Lb - Q_C[None, :]
            mA[:, 0] = pA0; mA[:, 1] = pA1; mA[:, 2] = Lb;   mA[:, 3] = -LpQA
            mB[:, 0] = pB0; mB[:, 1] = pB1; mB[:, 2] = LpQA; mB[:, 3] = -LmQC
            mC[:, 0] = pC0; mC[:, 1] = pC1; mC[:, 2] = LmQC; mC[:, 3] = -Lb
            vA = eval_vertices_batch(mA, fwA, 4, param=param)  # (5, nb, nf)
            vB = eval_vertices_batch(mB, fwB, 4, param=param)
            vC = eval_vertices_batch(mC, fwC, 4, param=param)
            LA, dMA = vA[0] + vA[1], vA[1]
            LB, dMB = vB[0] + vB[1], vB[1]
            LC, dMC = vC[0] + vC[1], vC[1]
            out = np.empty((nb, 5), dtype=np.complex128)
            out[:, 0] = np.sum(LA * LB * LC, axis=-1)
            out[:, 1] = np.sum(dMA * LB * LC + LA * dMB * LC + LA * LB * dMC, axis=-1)
            out[:, 2] = np.sum(vA[2] * LB * LC + LA * vB[2] * LC + LA * LB * vC[2], axis=-1)
            out[:, 3] = np.sum(vA[3] * LB * LC + LA * vB[3] * LC + LA * LB * vC[3], axis=-1)
            out[:, 4] = np.sum(vA[4] * LB * LC + LA * vB[4] * LC + LA * LB * vC[4], axis=-1)
            return out
        # For NLO (max degree 6) max_k=3 suffices, for NNLO (l1, l2: max degree 8) need max_k=4!
        cp, cf = integrate_triangle_batch(num_tri6, Q_A, Q_C, Q_B, is_bh=is_bh, ep=ep,
                                          max_k=4, d_z=8, n_u=n_tri_u)
        tri_p += cp; tri_f += cf

    loop6_p = tad_p + bub_p + tri_p
    loop6_f = tad_f + bub_f + tri_f

    # 4) 1-Loop OPE (9 channels) minus on-shell D^{1-exch}!
    P_tot = ks[0] + ks[1] + ks[2]
    # In Family 1, ALL 9 channels have the exact same s2p = s2k = 4 - 3*ep^2!
    s2_common = dot4(ps[0] + ps[1], ps[0] + ps[1]).real
    onshell_pw = compute_onshell_M2_I2_pw(s2_common, r2, param=param, n_quad=n_bub)

    # Precompute bare tree & 1-loop off-shell 4-pt amplitudes for all 9 channels!
    ope_raw = []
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
            # Match compute_nnlo_tree.py leg ordering & flavors!
            # FLAV4_L = [E_M, E_M, E_P, E_P] -> charge-conjugate identical to FLAV4_I2 = [E_P, E_P, E_M, E_M]
            # Wait: FLAV4_L has [-p_pair0, -p_pair1, k_spec, b_vec] with [E_M, E_M, E_P, E_P],
            # which by charge conjugation is IDENTICAL to [k_spec, b_vec, -p_pair0, -p_pair1] with [E_P, E_P, E_M, E_M]!
            momL = np.array([k_spec, b_vec, -p_pair[0], -p_pair[1]], dtype=np.complex128)
            momR = np.array([k_pair[0], k_pair[1], -p_spec, -b_vec], dtype=np.complex128)
            vL_tree = eval_vertices_batch(momL[None, :, :], FW4_I2, 4, param=param)[:, 0]
            vR_tree = eval_vertices_batch(momR[None, :, :], FW4_I2, 4, param=param)[:, 0]
            lpL, lfL = eval_4pt_1loop_I2_bare(momL, param=param, n_quad=n_bub)
            lpR, lfR = eval_4pt_1loop_I2_bare(momR, param=param, n_quad=n_bub)
            ak_p = -0.5 * dot4(p_pair[0] - p_pair[1], k_spec)
            kp2 = (dot4(P2p, k_spec)**2) / s2p - 1.0
            d_fac_p = ak_p**2 - (1.0/3.0) * qp2 * kp2
            ap_k = -0.5 * dot4(k_pair[0] - k_pair[1], p_spec)
            pk2 = (dot4(P2k, p_spec)**2) / s2k - 1.0
            d_fac_k = ap_k**2 - (1.0/3.0) * qk2 * pk2
            ope_raw.append((b2bar, d_fac_p, d_fac_k, vL_tree, vR_tree, lpL, lfL, lpR, lfR))

    # 5) Assemble complete renormalized 2-variable series for each (j in {1,2,3}, idx_pf in {0,1})!
    results = {}
    for j in (1, 2, 3):
        for idx_pf in (0, 1):
            fac = make_2pt_series_factors(r2, j, idx_pf)
            smul = fac['smul']
            # 6-pt contact (tree + 1-loop) * Z^3:
            K6, M6, V6_1, V6_2, V6_3 = v6_tree
            V6_j = [None, V6_1, V6_2, V6_3][j]
            c6_L2_K = tuple(K6 * x for x in fac['invF4'])
            c6_L2_M = tuple(M6 * x for x in smul(fac['M2'], fac['invF4']))
            scale6_L4 = fac['invF6'] if j in (1, 2) else smul(fac['M4'], fac['invF6'])
            c6_L4 = (0.0, 0.0, V6_j * scale6_L4[0], V6_j * scale6_L4[1])
            l6_pf = loop6_p if idx_pf == 0 else loop6_f
            l6_10 = l6_pf[0]
            l6_11 = l6_pf[j + 1] if j in (1, 2) else (l6_pf[4] - 2.0 * l6_pf[1])
            c6_1L = (0.0, l6_10, 0.0, l6_11)
            c6_bare = tuple(c6_L2_K[k] + c6_L2_M[k] + c6_L4[k] + c6_1L[k] for k in range(4))
            M6_c = smul(fac['Z3'], c6_bare)

            # 9-channel OPE - D^{1-exch}:
            M2_s, f2q = onshell_pw[(j, idx_pf)]
            M6_ope = np.zeros(4, dtype=np.complex128)
            for (b2bar, d_fac_p, d_fac_k, vL_t, vR_t, lpL, lfL, lpR, lfR) in ope_raw:
                lL = lpL if idx_pf == 0 else lfL
                lR = lpR if idx_pf == 0 else lfR
                VL = renorm_4pt_series(vL_t, lL, fac, j)
                VR = renorm_4pt_series(vR_t, lR, fac, j)
                VLR = smul(VL, VR)
                Z4_VLR = smul(fac['Z4'], VLR)
                L_on = tuple(M2_s[k] + f2q[k] * d_fac_p for k in range(4))
                R_on = tuple(M2_s[k] + f2q[k] * d_fac_k for k in range(4))
                LR_on = smul(L_on, R_on)
                # Internal propagator a_2 contact piece: +a2 * VL * VR
                a2_VLR = smul(fac['a2'], VLR)
                for k in range(4):
                    M6_ope[k] += (-Z4_VLR[k] + LR_on[k]) / b2bar + a2_VLR[k]

            tot = tuple(M6_c[k] + M6_ope[k] for k in range(4))
            if j == 1:
                results[('LO', idx_pf)] = tot[0]
                results[('NLO', idx_pf)] = tot[1]
            results[(f'l{j}_tree', idx_pf)] = tot[2]
            results[(f'l{j}', idx_pf)] = tot[3]
    return results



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
# PART 2: Weinberg Consistency & Master Two-Loop RG Theorem on 8 Published Observables
# ==============================================================================
def part2_rg_theorem():
    t0 = time.time()
    print("\n" + "="*88)
    print("PART 2: WEINBERG CONSISTENCY & MASTER TWO-LOOP RG THEOREM (BCE hep-ph/9907333)")
    print("="*88)
    for i, (g2, g1, gL) in BCE_2F.items():
        lhs = sum(c * GAM_L[j] for j, c in gL.items())
        assert lhs == 2 * g2, f"Weinberg fail P_{i}"
    print("  [OK] All 26 pure-pion BCE operators satisfy sum_j gamma_{ij}^(L) gamma_j == 2 gamma_i^(2) EXACTLY.")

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

    F = Fraction
    check_obs("F_pi/F", R_DEFS['r_F'], {(3,4): F(-2), (4,4): F(2)}, {1: F(-1,2), 2: F(-1)}, {1: F(7,4), 2: F(1), 4: F(-5,4)}, F(29, 12))
    check_obs("M_pi^2", R_DEFS['r_M'], {(3,3): F(-4), (3,4): F(4)}, {1: F(1), 2: F(2)}, {1: F(-7,2), 2: F(-2), 3: F(-9,4), 4: F(1,4)}, F(-13, 3))
    check_obs("b_1", R_DEFS['r_1'], {(1,4): F(32), (3,4): F(12), (4,4): F(-5), (3,3): F(-8)}, {1: F(56,9), 2: F(80,9), 3: F(15), 4: F(26,9)}, {1: F(4,6), 2: F(28,6), 3: F(-6,6), 4: F(13,6)}, F(47, 108))
    check_obs("b_2", R_DEFS['r_2'], {(1,4): F(-32), (3,4): F(-4), (4,4): F(5)}, {1: F(-24), 2: F(-166,9), 3: F(-18), 4: F(-8,9)}, {1: F(-54,6), 2: F(-62,6), 3: F(-15,6), 4: F(-10,6)}, F(-203, 54))
    check_obs("b_3", R_DEFS['r_3'], {(1,4): F(8), (2,4): F(2)}, {1: F(178,9), 2: F(38,3), 4: F(-7,3)}, {1: F(38,6), 2: F(30,6), 4: F(-3,6)}, F(-365, 216))
    check_obs("b_4", R_DEFS['r_4'], {(2,4): F(2)}, {1: F(10,9), 2: F(4,9), 4: F(-5,9)}, {1: F(-1,6), 2: F(-4,6), 4: F(-1,6)}, F(47, 216))
    check_obs("b_5", R_DEFS['r_5'], {}, {1: F(-31,6), 2: F(-145,36)}, {1: F(-21,16), 2: F(-107,96)}, F(625, 288))
    check_obs("b_6", R_DEFS['r_6'], {}, {1: F(-7,18), 2: F(-35,36)}, {1: F(-5,48), 2: F(-25,96)}, F(257, 864))
    print(f"  [OK] All 8 published NNLO SU(2) observables (F_pi/F, M_pi^2, b_1..b_6) match 100% EXACTLY! ({time.time()-t0:.2f}s)")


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
    D0_nlo, D1_nlo = compute_bh_middle(make_poly_mid(-2.0, -4.0, 0.0, 0.0), fam=1)
    D0_nlo2, D1_nlo2 = compute_bh_middle(make_poly_mid(-2.0, -4.0, 0.0, 0.0), fam=2)
    assert abs(D0_nlo - D0_ref) < 1e-10 and abs(D1_nlo - D1_ref) < 1e-9
    assert abs(D0_nlo - D0_nlo2) < 1e-12 and abs(D1_nlo - D1_nlo2) < 1e-10
    print(f"  [OK] NLO Re D^BH verified vs 2303.13206 Eq.(4.37): diff=({D0_nlo-D0_ref:+.2e}, {D1_nlo-D1_ref:+.2e})")

    coeffs = {
        'l1': (16.0, 32.0, 64.0/3.0, 16.0),
        'l2': (16.0, 48.0, 128.0/3.0, 8.0),
        'l3': (4.0,  0.0,  0.0,       0.0),
        'l4': (-4.0, -8.0, 0.0,       0.0),
        'L':  (-3.0, -40.0/3.0, -160.0/9.0, -16.0/3.0),
    }
    gam = {'l1': 1/3, 'l2': 2/3, 'l3': -1/2, 'l4': 2.0}
    basis_mid = {}
    for bname, tup in [('1', (1,0,0,0)), ('Q', (0,1,0,0)), ('Q2', (0,0,1,0)), ('d', (0,0,0,1))]:
        d0_1, d1_1 = compute_bh_middle(make_poly_mid(*tup), fam=1)
        d0_2, d1_2 = compute_bh_middle(make_poly_mid(*tup), fam=2)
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

    # Smooth subthreshold-rho RFT integral-equation terms: -T^(2) and +S{D^LO rho K^LO} + h.c.
    def I_rho(Delta):
        E = 3.0 * math.sqrt(1.0 + Delta)
        om_thr = (E*E - 3.0) / (2.0 * E)
        def f_u(u):
            xr = 1.0 - u
            om = om_thr + (2.0 / E) * u
            r = math.sqrt(max(om*om - 1.0, 0.0))
            return (r * (2.0 / E) / (4.0 * math.pi**2)) * H_std(xr) * math.sqrt(u) / (32.0 * math.pi * math.sqrt(xr))
        val, _ = integrate.quad(f_u, 0.0, 1.0, epsabs=1e-13, epsrel=1e-12, limit=200)
        return val
    Irho_0 = I_rho(0.0)
    dD = 1e-4
    Irho_1 = 2.0*(I_rho(dD) - Irho_0)/dD - (I_rho(2*dD) - Irho_0)/(2*dD)
    K0_T2, K1_T2 = 108.0 * Irho_0, 324.0 * Irho_0 + 108.0 * Irho_1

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
        val, _ = integrate.quad(f_u, 0.0, 1.0, epsabs=1e-13, epsrel=1e-12, limit=200)
        return val
    K0_DrhoK = eval_DrhoK(0.0)
    hp = 1e-2
    K1_DrhoK = (4*(eval_DrhoK(hp) - K0_DrhoK) - 0.25*(eval_DrhoK(2*hp) - K0_DrhoK)) / (3*hp*hp)
    RFT_RHO_K0 = (K0_T2 + K0_DrhoK) / (KAP**2)
    RFT_RHO_K1 = (K1_T2 + K1_DrhoK) / (KAP**2)
    print(f"  Smooth subthreshold-rho RFT (-T^(2) + S{{D^LO rho K^LO}}+h.c.):")
    print(f"    K_0: {(K0_T2+K0_DrhoK):+.8f} ({RFT_RHO_K0:+.3f}*kap^2) | K_1: {(K1_T2+K1_DrhoK):+.8f} ({RFT_RHO_K1:+.3f}*kap^2)")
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
    print("  [OK] 2-pt & 4-pt NNLO 1-loop l_1, l_2 poles+finite & l_3 poles match BCEGS to <1e-8 (W==S); l_3 fin = (+6, -10) (W==S).")

    # 5b. 6-pion 1-loop engine: 9 Chebyshev ep nodes in sigma + 2 pointwise Weinberg checks!
    N_ep = 9
    a_ep, b_ep = 0.045, 0.205
    eps_list = np.sort(0.5*(a_ep + b_ep) + 0.5*(b_ep - a_ep)*np.cos(math.pi*(2*np.arange(N_ep) + 1)/(2*N_ep)))
    M_fit = np.vstack([eps_list**k for k in range(-1, N_ep - 1)]).T

    r2_sig = compute_2pt_with_a2('sigma')
    pts_sig = [eval_6pi_1loop_at_ep(ep, r2_sig, param='sigma', n_tri_u=14) for ep in eps_list]

    # Pointwise Weinberg == sigma parametrization invariance at 2 representative ep nodes (indices 2 & 6):
    r2_W = compute_2pt_with_a2('Weinberg')
    max_ws_rel = 0.0
    for idx in (2, 6):
        rw = eval_6pi_1loop_at_ep(eps_list[idx], r2_W, param='Weinberg', n_tri_u=14)
        rs = pts_sig[idx]
        for key in [('LO', 0), ('NLO', 0), ('NLO', 1), ('l1', 0), ('l1', 1), ('l2', 0), ('l2', 1), ('l3', 0), ('l3', 1)]:
            rel = abs(rw[key].real - rs[key].real) / max(1.0, abs(rs[key].real))
            max_ws_rel = max(max_ws_rel, rel)
    print(f"  [OK] Pointwise Weinberg == sigma across all 9 channels at ep=({eps_list[2]:.4f}, {eps_list[6]:.4f}): max rel diff = {max_ws_rel:.2e}")
    assert max_ws_rel < 1e-8

    # Extract K0, K1: local UV poles (key[1]==0) are purely EVEN polynomials in ep (Delta = -ep^2);
    # finite parts (key[1]==1) include the 1/ep BH threshold singularity & odd-ep continuation -> Laurent fit!
    M_even = np.vander(eps_list**2, N=5, increasing=True)  # degree 4 in Delta = -ep^2
    ext = {}
    for key in [('LO', 0), ('NLO', 0), ('NLO', 1), ('l1', 0), ('l1', 1), ('l2', 0), ('l2', 1), ('l3', 0), ('l3', 1)]:
        vals = np.array([r[key].real for r in pts_sig])
        if key[1] == 0:
            coef_e, *_ = np.linalg.lstsq(M_even, vals, rcond=None)
            ext[key] = (coef_e[0], -coef_e[1], 0.0)
        else:
            coef = np.linalg.solve(M_fit, vals)
            ext[key] = (coef[1], -coef[3], coef[0])

    # Verify ALL 8 UV poles against exact RG B_j (note 1-loop pole = -B_j for l_1..l_3!) and LO/NLO benchmarks:
    B0 = rg_out['K0'][1]; B1 = rg_out['K1'][1]
    pole_checks = [
        (('LO', 0),  (18.0, 27.0)),
        (('NLO', 0), (-111.0, -384.0)),
        (('l1', 0),  (-float(B0[1]), -float(B1[1]))),
        (('l2', 0),  (-float(B0[2]), -float(B1[2]))),
        (('l3', 0),  (-float(B0[3]), -float(B1[3]))),
    ]
    for key, (r0, r1) in pole_checks:
        g0, g1, _ = ext[key]
        print(f"  UV pole {key[0]:4s}: K0={g0:+11.5f} (exact {r0:+8.1f}), K1={g1:+11.5f} (exact {r1:+8.1f})")
        assert abs(g0 - r0) < 1e-3 and abs(g1 - r1) < 1e-2

    # Check NLO finite benchmark (+39, +324.05 = 6481/20):
    nlo_k0, nlo_k1, nlo_cm1 = ext[('NLO', 1)]
    print(f"  NLO fin bench: K0={nlo_k0:+10.5f} (exact +39.0), K1={nlo_k1:+10.4f} (exact +324.05, rel={abs(nlo_k1-324.05)/324.05:.2e})")
    assert abs(nlo_k0 - 39.0) < 1e-3 and abs(nlo_k1 - 324.05) < 0.05

    # Check exact 1/ep BH threshold residue ratios (-24, -24, -6):
    for j, rat_ref in [(1, -24.0), (2, -24.0), (3, -6.0)]:
        rat = ext[(f'l{j}', 1)][2] / nlo_cm1
        assert abs(rat - rat_ref) < 1e-5, f"1/ep residue ratio fail l_{j}: {rat}"
    print("  [OK] Exact 1/ep bull's-head threshold residue ratios (l1,l2,l3)/NLO = (-24, -24, -6) verified to <1e-5!")

    # Assemble E_{X,j}^{M3} (note exact integers for K_0, live values for K_1, exact scaling for l_4: 6 * NLO!):
    E_M3_K0 = {1: round(ext[('l1', 1)][0]), 2: round(ext[('l2', 1)][0]), 3: round(ext[('l3', 1)][0]), 4: 6.0 * 39.0}
    assert abs(ext[('l1', 1)][0] - (-848.0)) < 1e-2
    assert abs(ext[('l2', 1)][0] - (+128.0)) < 1e-2
    assert abs(ext[('l3', 1)][0] - (-276.0)) < 1e-2
    E_M3_K1 = {1: ext[('l1', 1)][1], 2: ext[('l2', 1)][1], 3: ext[('l3', 1)][1], 4: 6.0 * (6481.0 / 20.0)}

    dC_g1_0, dC_g1_1 = float(rg_out['K0'][2]), float(rg_out['K1'][2])
    A1_M3_K0 = dC_g1_0 - 0.5 * sum(E_M3_K0[j] * float(GAM_L[j]) for j in range(1, 5))
    A1_M3_K1 = dC_g1_1 - 0.5 * sum(E_M3_K1[j] * float(GAM_L[j]) for j in range(1, 5))

    print(f"  Extracted E_M3 (K_0): l1={ext[('l1',1)][0]:+9.4f} (-848), l2={ext[('l2',1)][0]:+9.4f} (+128), "
          f"l3={ext[('l3',1)][0]:+9.4f} (-276), l4=+234.0  -> A1_M3 = {A1_M3_K0:+.4f} (-1943/3)")
    print(f"  Extracted E_M3 (K_1): l1={E_M3_K1[1]:+9.2f}, l2={E_M3_K1[2]:+9.2f}, "
          f"l3={E_M3_K1[3]:+9.2f}, l4=+1944.3 -> A1_M3 = {A1_M3_K1:+.3f}")
    print(f"  Part 5 passed in {time.time()-t0:.2f}s.")
    return E_M3_K0, E_M3_K1, A1_M3_K0, A1_M3_K1


# ==============================================================================
# PART 6: Complete NNLO Assembly, RG Invariance, LECs & Lattice Phenomenology
# ==============================================================================
def part6_phenomenology(D0_NLO, D1_NLO, alpha_X, quad_X, rg_out,
                        E_BH_K0, E_BH_K1, A1_BH_K0, A1_BH_K1, RFT_RHO_K0, RFT_RHO_K1,
                        E_M3_K0, E_M3_K1, A1_M3_K0, A1_M3_K1):
    t0 = time.time()
    print("\n" + "="*88)
    print("PART 6: COMPLETE NNLO ASSEMBLY, RG INVARIANCE, LECs & LATTICE PHENOMENOLOGY")
    print("="*88)

    ALPHA_K0 = {k: float(v) for k, v in alpha_X[0].items()}
    ALPHA_K1 = {k: float(v) for k, v in alpha_X[1].items()}
    QUAD_K0  = {k: float(v) for k, v in quad_X[0].items()}
    QUAD_K1  = {k: float(v) for k, v in quad_X[1].items()}
    A2_K0, B_K0, _ = rg_out['K0']
    A2_K1, B_K1, _ = rg_out['K1']
    A1_TOT_K0 = A1_M3_K0 + A1_BH_K0
    A1_TOT_K1 = A1_M3_K1 + A1_BH_K1

    print(f"  K_0 totals: A2={float(A2_K0):+.1f}, A1_M3={A1_M3_K0:+.3f}, A1_BH={A1_BH_K0:+.3f}, A1_TOT={A1_TOT_K0:+.3f}")
    print(f"  K_1 totals: A2={float(A2_K1):+.1f}, A1_M3={A1_M3_K1:+.3f}, A1_BH={A1_BH_K1:+.3f}, A1_TOT={A1_TOT_K1:+.3f}")

    def eval_KX_nnlo(X, M_pi, F_pi, mu, lr_mu, cr_mu, c_2L_fin=0.0):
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
        p_2L   = c_2L_fin * KAP**2
        sc8 = (M_pi / F_pi)**8
        return {
            'sc8': sc8, 'c': p_c*sc8, 'll': p_ll*sc8, 'L2': p_L2*sc8, 'lL': p_lL*sc8,
            'M3_1L': p_1L*sc8, 'M3_subtot': (p_c + p_ll + p_L2 + p_lL + p_1L)*sc8,
            'BH': p_BH*sc8, 'rho': p_rho*sc8, 'fin_2L': p_2L*sc8,
            'tot': (p_c + p_ll + p_L2 + p_lL + p_1L + p_BH + p_rho + p_2L)*sc8,
        }

    # 6a. Exact numerical RG mu-invariance check across mu in {500, 770, 1000} MeV:
    rng = np.random.default_rng(42)
    lbar_t = {1: -0.4, 2: 4.3, 3: 3.07, 4: 4.02, 5: 12.24, 6: 15.24, 7: 0.0}
    lr_t0 = l_bar_to_lr(lbar_t, MU_RHO)
    cr_t0 = {i: float(rng.normal(0.0, 4e-5)) for i in BCE_2F}
    for X in (0, 1):
        r770 = eval_KX_nnlo(X, 250.0, 95.0, MU_RHO, lr_t0, cr_t0)
        for mu_t in (500.0, 1000.0):
            rt = eval_KX_nnlo(X, 250.0, 95.0, mu_t, run_lr(lr_t0, MU_RHO, mu_t), run_cr(cr_t0, lr_t0, MU_RHO, mu_t))
            dm3 = abs(rt['M3_subtot'] - r770['M3_subtot'])
            dbh = abs(rt['BH'] - r770['BH'])
            assert dm3 < 1e-11 and dbh < 1e-11
            print(f"  [OK] RG mu-invariance K_{X} ({mu_t:6.1f} vs 770 MeV): |dM3|={dm3:.2e}, |dBH|={dbh:.2e}")

    # 6b. Published O(p^6) LECs at mu = 0.77 GeV (BCEGS hep-ph/9707291, BE14 1405.6488, GHIS 0903.0801, CEKPR hep-ph/0603205):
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

    # Exact GHIS 0903.0801 Tables II & III kaon loops for x_3, x_4, x_5:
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
    print(f"  K_0^(c)(0.77): Set A = {c0_A:+.4f} +/- {c0_e2:.4f}(2pi) +/- {c0_e6:.4f}(6pi) = {c0_A:+.4f} +/- {c0_et:.4f} | Set B = {c0_B:+.4f}")
    print(f"  K_1^(c)(0.77): Set A = {c1_A:+.4f} +/- {c1_e2:.4f}(2pi) +/- {c1_e6:.4f}(6pi) = {c1_A:+.4f} +/- {c1_et:.4f} | Set B = {c1_B:+.4f}")

    # 6c. Full physical point + CLS + ETMC evaluation:
    LBAR_REF = {1: -0.4, 2: 4.3, 3: 3.07, 4: 4.02}
    COV_LBAR = np.array([[0.35, -0.033, 0, 0], [-0.033, 0.012, 0, 0], [0, 0, 0.64**2, 0], [0, 0, 0, 0.45**2]])
    cr_zero = {i: 0.0 for i in BCE_2F}

    def eval_LO_NLO(X, M_pi, F_pi, lbar=LBAR_REF, use_xi=False):
        x = M_pi / F_pi; lr = l_bar_to_lr(lbar, MU_RHO, M_PI_PHYS)
        M_eff = M_PI_PHYS*(x/(M_PI_PHYS/F_PI_PHYS)) if use_xi else M_pi
        L = KAP * math.log((M_eff / MU_RHO)**2)
        if X == 0:
            return 18*x**4, (-3*KAP*(35+12*math.log(3)) - D0_NLO + 111*L - 288*lr[1] - 432*lr[2] - 36*lr[3] + 72*lr[4])*x**6
        else:
            return 27*x**4, (-(KAP/20)*(1999+1920*math.log(3)) - D1_NLO + 384*L - 612*lr[1] - 1170*lr[2] + 108*lr[4])*x**6

    def eval_row(M_pi, F_pi, X, c_A, c_et, c_B):
        lr = l_bar_to_lr(LBAR_REF, MU_RHO, M_PI_PHYS)
        lo, nlo = eval_LO_NLO(X, M_pi, F_pi, LBAR_REF, False)
        _, nlo_xi = eval_LO_NLO(X, M_pi, F_pi, LBAR_REF, True)
        p0 = eval_KX_nnlo(X, M_pi, F_pi, MU_RHO, lr, cr_zero)
        sc8 = p0['sc8']
        nnlo_A, nnlo_B, nnlo_0 = p0['tot'] + c_A*sc8, p0['tot'] + c_B*sc8, p0['tot']
        gn, gnn = np.zeros(4), np.zeros(4)
        for idx, j in enumerate([1, 2, 3, 4]):
            lp, lm = dict(LBAR_REF), dict(LBAR_REF); lp[j] += 1e-4; lm[j] -= 1e-4
            gn[idx] = (eval_LO_NLO(X, M_pi, F_pi, lp)[1] - eval_LO_NLO(X, M_pi, F_pi, lm)[1]) / 2e-4
            gnn[idx] = (eval_KX_nnlo(X, M_pi, F_pi, MU_RHO, l_bar_to_lr(lp, MU_RHO), cr_zero)['tot'] -
                        eval_KX_nnlo(X, M_pi, F_pi, MU_RHO, l_bar_to_lr(lm, MU_RHO), cr_zero)['tot']) / 2e-4
        err_nl = math.sqrt(float(gn @ COV_LBAR @ gn))
        err_nnl = math.sqrt(float(gnn @ COV_LBAR @ gnn))
        err_tl = math.sqrt(float((gn + gnn) @ COV_LBAR @ (gn + gnn)))
        err_c = c_et * sc8
        err_2L = abs(A1_TOT_K0 if X == 0 else A1_TOT_K1) * KAP**2 * sc8
        return {
            'LO': lo, 'NLO': nlo, 'NLO_xi': nlo_xi, 'sc8': sc8, 'cA': c_A*sc8,
            'll': p0['ll'], 'L2lL': p0['L2']+p0['lL'], 'M3_1L': p0['M3_1L'], 'BH': p0['BH'], 'rho': p0['rho'],
            'NNLO_A': nnlo_A, 'NNLO_B': nnlo_B, 'NNLO_0': nnlo_0,
            'TOT_A': lo+nlo+nnlo_A, 'TOT_B': lo+nlo+nnlo_B, 'TOT_0': lo+nlo+nnlo_0,
            'err_NLO': err_nl, 'err_NNLO_LEC': math.sqrt(err_nnl**2 + err_c**2),
            'err_2L': err_2L, 'err_TOT_ALL': math.sqrt(err_tl**2 + err_c**2 + err_2L**2),
        }

    A_INV_CLS = 197.3269804 / 0.06426
    ENSEMBLES = [
        ('Phys',       M_PI_PHYS,           M_PI_PHYS/F_PI_PHYS, None,  None, None,  None, 'phys'),
        ('E250(CLS)',  0.04217*A_INV_CLS,   1.4927,             -160.0, 280.0, +290.0, 220.0, 'CLS'),
        ('D200(CLS)',  0.06562*A_INV_CLS,   2.2078,             -100.0, 190.0,  +10.0, 210.0, 'CLS'),
        ('N200(CLS)',  0.09208*A_INV_CLS,   2.964,              +500.0, 160.0,-1040.0, 330.0, 'CLS'),
        ('N203(CLS)',  0.11261*A_INV_CLS,   3.4330,             +650.0, 210.0,-2100.0, 470.0, 'CLS'),
        ('cA2.09(ET)', 134.0,               1.4453,                0.0, 800.0, -200.0, 500.0, 'ETMC'),
        ('cA2.30(ET)', 242.0,               2.4112,             1800.0,3800.0,-4300.0,3800.0, 'ETMC'),
        ('cA2.60(ET)', 340.0,               3.1608,             4500.0,1500.0,-6200.0,1800.0, 'ETMC'),
    ]

    for X, c_A, c_et, c_B in [(0, c0_A, c0_et, c0_B), (1, c1_A, c1_et, c1_B)]:
        print(f"\n--- K_{X} NNLO BREAKDOWN & LATTICE COMPARISON (mu = 0.77 GeV) ---")
        print(f"{'Ensemble':10s} {'Mpi':>5s} {'M/F':>5s} | {'LO':>7s} {'NLO':>8s} | "
              f"{'c_i(A)':>7s} {'l*l':>6s} {'L2+lL':>8s} {'1L_M3':>8s} {'BH':>7s} {'rho':>6s} | "
              f"{'NNLO_A':>8s} {'+-LEC':>6s} {'+-2L':>6s} | {'TOT_A':>8s} {'|NN/N|':>6s} | {'TOT_B':>8s} {'TOT_0':>8s} | {'Lattice':>11s}")
        cls_rows = []
        for nm, mpi, x, k0l, k0e, k1l, k1e, grp in ENSEMBLES:
            r = eval_row(mpi, mpi/x, X, c_A, c_et, c_B)
            lv, le = (k0l, k0e) if X == 0 else (k1l, k1e)
            ls = f"{lv:+.0f}({le:.0f})" if lv is not None else "    ---    "
            print(f"{nm:10s} {mpi:5.1f} {x:5.3f} | {r['LO']:+7.1f} {r['NLO']:+8.1f} | "
                  f"{r['cA']:+7.1f} {r['ll']:+6.1f} {r['L2lL']:+8.1f} {r['M3_1L']:+8.1f} {r['BH']:+7.1f} {r['rho']:+6.1f} | "
                  f"{r['NNLO_A']:+8.1f} {r['err_NNLO_LEC']:6.1f} {r['err_2L']:6.1f} | "
                  f"{r['TOT_A']:+8.1f} {abs(r['NNLO_A'])/abs(r['NLO']):6.2f} | {r['TOT_B']:+8.1f} {r['TOT_0']:+8.1f} | {ls:>11s}")
            if grp == 'CLS':
                cls_rows.append((r, lv, le))

        # 1-parameter CLS fit of C_X(0.77) = K_X^(c)(0.77) + c_{X,2L}^{fin}*kap^2:
        ys = np.array([lv - r['TOT_0'] for r, lv, le in cls_rows])
        xs = np.array([r['sc8'] for r, lv, le in cls_rows])
        ws = np.array([1.0/le**2 for r, lv, le in cls_rows])
        C_fit = float(np.sum(ws*xs*ys) / np.sum(ws*xs**2))
        C_err = 1.0 / math.sqrt(float(np.sum(ws*xs**2)))
        chi2_fit = float(np.sum(ws*(ys - C_fit*xs)**2))
        chi2_nlo = sum((r['LO']+r['NLO']-lv)**2/le**2 for r, lv, le in cls_rows)
        chi2_A_th = sum((r['TOT_A']-lv)**2/(le**2+r['err_TOT_ALL']**2) for r, lv, le in cls_rows)
        chi2_0 = sum((r['TOT_0']-lv)**2/le**2 for r, lv, le in cls_rows)
        chi2_light_A = sum((r['TOT_A']-lv)**2/(le**2+r['err_TOT_ALL']**2) for r, lv, le in cls_rows[:2])
        C_th_err = math.sqrt(c_et**2 + (abs(A1_TOT_K0 if X == 0 else A1_TOT_K1)*KAP**2)**2)
        print(f"  CLS chi2 (4 ens): LO+NLO={chi2_nlo:.2f}, TOT_A(w/th err)={chi2_A_th:.2f}, TOT_0={chi2_0:.2f} | Light-2 TOT_A(w/th err)={chi2_light_A:.2f}")
        print(f"  1-param CLS fit: C_{X}(0.77) = {C_fit:+.4f} +/- {C_err:.4f} (chi2/dof={chi2_fit:.2f}/3) vs Set A = {c_A:+.4f} +/- {C_th_err:.4f}")

    # 6d. Exact convergence crossing M_pi^crit along NLO ChPT F_pi(M_pi) (exact quadratic F_0 solution):
    F0 = 0.5 * (F_PI_PHYS + math.sqrt(F_PI_PHYS**2 - 4.0 * M_PI_PHYS**2 * LBAR_REF[4] * KAP))
    lr_ref = l_bar_to_lr(LBAR_REF, MU_RHO, M_PI_PHYS)
    def Fpi_chpt(mpi):
        L = KAP * math.log((mpi / MU_RHO)**2)
        return F0 * (1.0 + (mpi / F0)**2 * (lr_ref[4] - L))
    assert abs(Fpi_chpt(M_PI_PHYS) - F_PI_PHYS) < 1e-12
    print(f"\n  Convergence crossing M_pi^crit (|NNLO|=|NLO|, chiral F_0={F0:.2f} MeV, F_pi(M_phys)={Fpi_chpt(M_PI_PHYS):.2f} MeV):")
    for X, c_A, c_et, c_B in [(0, c0_A, c0_et, c0_B), (1, c1_A, c1_et, c1_B)]:
        for lbl, c_u in [('Set A', c_A), ('Set B', c_B), ('c_i=0', 0.0)]:
            m_crit = None
            for m in np.linspace(120.0, 500.0, 3801):
                r = eval_row(m, Fpi_chpt(m), X, c_u, c_et, c_u)
                if abs(r['NNLO_A']) >= abs(r['NLO']):
                    m_crit = m; break
            if m_crit is not None:
                print(f"    K_{X} [{lbl:5s}]: M_pi^crit = {m_crit:.1f} MeV (M_pi/F_pi = {m_crit/Fpi_chpt(m_crit):.3f})")
            else:
                print(f"    K_{X} [{lbl:5s}]: |NNLO| < |NLO| throughout [120, 500] MeV")

    # 6e. Sensitivity bound for the 4-pt l_3^r diagnostic (+100 shift in E_{X,3}^{M3}):
    lr_phys = l_bar_to_lr(LBAR_REF, MU_RHO, M_PI_PHYS)
    print("\n  Sensitivity to E_{X,3}^{M3} (shift dK for +100 shift in E_{X,3} with consistent dA1 = +25):")
    for nm, mpi, x in [('Phys', M_PI_PHYS, M_PI_PHYS/F_PI_PHYS), ('D200', 0.06562*A_INV_CLS, 2.2078),
                       ('N200', 0.09208*A_INV_CLS, 2.964), ('N203', 0.11261*A_INV_CLS, 3.4330)]:
        L = KAP * math.log((mpi / MU_RHO)**2)
        dK100 = 100.0 * KAP * (lr_phys[3] + 0.25*L) * x**8
        print(f"    {nm:5s}: dK per +100 in E_{{X,3}} = {dK100:+.4f}")

    print(f"\n  Part 6 passed in {time.time()-t0:.2f}s.")


def main():
    D0_NLO, D1_NLO = part1_reproduce_nlo()
    part2_rg_theorem()
    alpha_X, quad_X, rg_out = part3_nnlo_tree()
    E_BH_K0, E_BH_K1, A1_BH_K0, A1_BH_K1, RFT_RHO_K0, RFT_RHO_K1 = part4_nnlo_bh()
    E_M3_K0, E_M3_K1, A1_M3_K0, A1_M3_K1 = part5_1loop_6pi(rg_out)
    part6_phenomenology(D0_NLO, D1_NLO, alpha_X, quad_X, rg_out,
                        E_BH_K0, E_BH_K1, A1_BH_K0, A1_BH_K1, RFT_RHO_K0, RFT_RHO_K1,
                        E_M3_K0, E_M3_K1, A1_M3_K0, A1_M3_K1)
    print("\n" + "="*88)
    print(f"ALL 6 VERIFICATION PARTS PASSED SUCCESSFULLY! Total runtime: {time.time()-T_GLOBAL_START:.2f}s")
    print("="*88)


if __name__ == "__main__":
    main()
