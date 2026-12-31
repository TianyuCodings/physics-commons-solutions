#!/usr/bin/env python3
"""
Standalone Verification Script for Physics Commons Problem PC-005311 (Revision 2):
  "Pair Partial-Wave Convergence of Momentum-Dependent Chiral Three-Neutron Forces
   in Relativistic RFT Integral Equations and Finite-Volume Quantization Conditions
   (with Independent Confirmation of #11266, #8586, and #8481)"

Stdlib + numpy + scipy only; deterministic; zero network/file I/O; finishes in < 5 min.

Modules:
  1. Tree-level irreducible 3NF matching (N4LO contacts E_1..E_13 of 1102.4799,
     N2LO c_1 confirming #8481, N3LO RG-enhanced D_2/F_2 of 2411.00097) + static
     tree-level operator-norm convergence audit across E* in [3.0005, 3.140] M_N.
  2. Independent confirmation of #11266 (missing 1/L^3 factor in 2512.24508v2
     Eq. (2.2) & Fig. 5 via L=20,40,80 PT; antiunitary PT proof of F_1=F_2 for
     n_P^2=3,5) and reproduction of 2512.24508v2 Tables 15-16 benchmarks.
  3. Pair partial-wave convergence audit:
     (3a) Reviewer's free-shell {0, +-2pi/L} benchmark at M_pi L = 3 (l_max = 1..8
          vs exact untruncated, NR & relativistic M_pi/M_N = 0.15);
     (3b) Exact S^2 x S^2 Parseval L^2 truncation error at E* = 3.08, 3.14 M_N;
     (3c) Analytical quadratic rank-1 theorem (confirming #8586), exact pointwise
          Wigner-rotated dimer-axis projection validation (above & below threshold),
          and exact l_max = inf SO(3) equilateral Born convergence check.
  4. Coupled-channel relativistic 3n RFT integral equations (2303.10219 Sec. 4.2)
     extended to converged pair l_max = 5 (mixed-scaling basis): external NR STM
     validation (2109.11356), independent continuum on-shell 3-body unitarity,
     threshold binding onset, near-threshold subthreshold-loop discovery at l_max=5,
     explicit l_max = 1..5 convergence at E* = 3.08, 3.14 M_N, and elastic-window
     scan for both unsymmetrized [0,0] and physical antisymmetrized A[M_df]/A[D].
  5. Higher-pair-wave finite-volume QC3 (2512.24508v2 + 1/L^3):
     (5a) Generalized F^Q_{l'm',lm} validation & asymptotic divergence audit across
          M_pi L = 3, 4, 6 proving the exact barrier (4l/(e M_eff L))^{2l} with
          l_* = M_eff(q_k^{*2}) L / 4 (diverging for single-pion c_1, c_3 at
          M_pi L = 3, 4 while exhibiting a converged plateau on l <= 6 at M_pi L = 6
          and for two-pion-cut D_2, F_2 already at M_pi L = 3);
     (5b) Exact untruncated free-shell 1st-order shifts [MeV] at M_pi L = 3;
     (5c) Converged exact nonlinear FV QC3 shifts for D_2, F_2 (l_max = 1..5 at
          M_pi L = 3, l_max = 1..4 at M_pi L = 4, eps_H = 0 vs 1 cutoff check,
          plus sign-flipped F_2 = -1/(5 f_pi^4) comparison);
     (5d) Model-independent bare (c_{1/2-}, c_{3/2-}) FV-to-IV map & revised lattice
          precision benchmarks (withdrawing l<=1 c_1/c_3 QC3 targets at M_pi L=3,4).
"""
import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import time
from itertools import permutations
from math import factorial, sqrt
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.sparse import csr_matrix
from scipy.special import erf, erfi, sph_harm_y

# ============================================================================
# Global constants (M_N = 1 units for QC3 & integral equations)
# ============================================================================
M_N = 1.0
M_PI = 0.15  # canonical ratio in Schaaf & Sharpe (2512.24508v2)
SIGMA_TH = 4.0 * M_N**2
SIGMA_LHC = 4.0 * M_N**2 - M_PI**2

M_N_MEV = 939.5654205
M_PI_PHYS_MEV = 139.57039
F_PI_MEV = 92.4
G_A = 1.276
C1_MEV_INV = -0.81e-3
C3_MEV_INV = -3.20e-3
HBARC = 197.3269804

I2 = np.eye(2, dtype=complex)
SX = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
SY = np.array([[0.0, -1j], [1j, 0.0]], dtype=complex)
SZ = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)
SIG_CART = [SX, SY, SZ]
SIG_REAL = [SX, SZ, SY]
P_XZY = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 0.0]], dtype=float)

PERMS = []
for _p in permutations([0, 1, 2]):
    _inv = sum(1 for i in range(3) for j in range(i + 1, 3) if _p[i] > _p[j])
    PERMS.append((_p, (-1) ** _inv))

# ============================================================================
# Basic spin, Lorentz, phase-shift, & Clebsch-Gordan helpers
# ============================================================================
def sdot(v):
    return v[0] * SX + v[1] * SY + v[2] * SZ

def J_smooth(z):
    if z <= 0.0:
        return 0.0
    if z >= 1.0:
        return 1.0
    return float(np.exp(-np.exp(-1.0 / (1.0 - z)) / z))

def H_cutoff(sigma_k, eps_H=0.0):
    return J_smooth((1.0 + eps_H) * (sigma_k - SIGMA_LHC) / (SIGMA_TH - SIGMA_LHC))

def boost_vec(v4, beta):
    b2 = float(np.dot(beta, beta))
    if b2 < 1e-30:
        return v4.copy()
    g = 1.0 / np.sqrt(1.0 - b2)
    E, v = v4[0], v4[1:]
    bv = float(np.dot(beta, v))
    return np.array([g * (E + bv), *(v + ((g - 1.0) * bv / b2 + g * E) * beta)], dtype=float)

def wigner_D_half(beta_boost, beta_part):
    cross = np.cross(beta_boost, beta_part)
    cnorm = float(np.linalg.norm(cross))
    if cnorm < 1e-15:
        return I2.copy()
    nhat = cross / cnorm
    g1 = 1.0 / np.sqrt(1.0 - float(np.dot(beta_boost, beta_boost)))
    g2 = 1.0 / np.sqrt(1.0 - float(np.dot(beta_part, beta_part)))
    gp = g1 * g2 * (1.0 + float(np.dot(beta_boost, beta_part)))
    cth = float(np.clip((1.0 + g1 + g2 + gp)**2 / ((1.0 + g1) * (1.0 + g2) * (1.0 + gp)) - 1.0, -1.0, 1.0))
    return np.sqrt(0.5 * (1.0 + cth)) * I2 - 1j * np.sqrt(0.5 * (1.0 - cth)) * sdot(nhat)

def cY_real(r):
    s3 = np.sqrt(3.0)
    return np.array([1.0, s3 * r[0], s3 * r[2], s3 * r[1]], dtype=float)

def q2l1_cot_delta(j, l, s, q2):
    """Two-neutron phase shifts from Schaaf & Sharpe (2512.24508v2 Eqs. (5.1)-(5.4))."""
    if (j, l, s) == (0, 0, 0):
        return -0.63576 - 0.08711 / (q2 - 0.13201) + 0.46267 * q2
    elif (j, l, s) == (0, 1, 1):
        return -0.08878 - 0.00973 / (q2 - 0.10417) - 0.62487 * q2 + 1.40252 * q2**2
    elif (j, l, s) == (1, 1, 1):
        return -0.01107 - 0.46700 * q2 - 4.71890 * q2**2 + 20.14850 * q2**3
    elif (j, l, s) == (2, 1, 1):
        return 0.03137 + 0.23995 * q2 + 7.03364 * q2**2 - 10.26176 * q2**3
    raise ValueError((j, l, s))

def cg(j1, m1, j2, m2, J, M):
    dj1, dm1 = int(round(2 * j1)), int(round(2 * m1))
    dj2, dm2 = int(round(2 * j2)), int(round(2 * m2))
    dJ, dM = int(round(2 * J)), int(round(2 * M))
    if dm1 + dm2 != dM or abs(dm1) > dj1 or abs(dm2) > dj2 or abs(dM) > dJ:
        return 0.0
    if dJ < abs(dj1 - dj2) or dJ > dj1 + dj2 or (dj1 + dj2 - dJ) % 2 != 0:
        return 0.0
    a, b, c = (dj1 + dj2 - dJ) // 2, (dj1 - dj2 + dJ) // 2, (-dj1 + dj2 + dJ) // 2
    d = (dj1 + dj2 + dJ) // 2 + 1
    pref = sqrt((dJ + 1) * factorial(a) * factorial(b) * factorial(c) / factorial(d))
    pref *= sqrt(
        factorial((dj1 + dm1) // 2) * factorial((dj1 - dm1) // 2)
        * factorial((dj2 + dm2) // 2) * factorial((dj2 - dm2) // 2)
        * factorial((dJ + dM) // 2) * factorial((dJ - dM) // 2)
    )
    kmin = max(0, (dj2 - dJ - dm1) // 2, (dj1 - dJ + dm2) // 2)
    kmax = min(a, (dj1 - dm1) // 2, (dj2 + dm2) // 2)
    s = 0.0
    for k in range(kmin, kmax + 1):
        denom = (
            factorial(k) * factorial(a - k)
            * factorial((dj1 - dm1) // 2 - k) * factorial((dj2 + dm2) // 2 - k)
            * factorial((dJ - dj2 + dm1) // 2 + k) * factorial((dJ - dj1 - dm2) // 2 + k)
        )
        s += ((-1) ** k) / denom
    return pref * s

# ============================================================================
# 3-neutron spin algebra, antisymmetrization, quadrature, & basis builders
# ============================================================================
def op_on(d):
    return np.kron(np.kron(d.get(0, I2), d.get(1, I2)), d.get(2, I2))

def sig_dot_sig(i, j):
    return sum(op_on({i: SIG_CART[c], j: SIG_CART[c]}) for c in range(3))

def antisym_matrix_3n(kernel_fn, p_out, p_in):
    M = np.zeros((8, 8), dtype=complex)
    for pi, sgn in PERMS:
        q_in = [p_in[pi[0]], p_in[pi[1]], p_in[pi[2]]]
        K = kernel_fn(p_out, q_in).reshape(8, 2, 2, 2)
        inv_pi = [0, 0, 0]
        for pos, orig in enumerate(pi):
            inv_pi[orig] = pos
        M += sgn * np.transpose(K, (0, 1 + inv_pi[0], 1 + inv_pi[1], 1 + inv_pi[2])).reshape(8, 8)
    return M

_P6_SPIN = np.zeros((6, 8, 8), dtype=complex)
_S6_SGN = np.zeros(6, dtype=float)
_P6_0 = np.zeros(6, dtype=int)
for _ip, (_perm, _sgn) in enumerate(PERMS):
    _S6_SGN[_ip] = _sgn; _P6_0[_ip] = _perm[0]
    for j0 in range(2):
        for j1 in range(2):
            for j2 in range(2):
                js = [j0, j1, j2]
                _P6_SPIN[_ip, 4 * js[_perm[0]] + 2 * js[_perm[1]] + js[_perm[2]], 4 * j0 + 2 * j1 + j2] = 1.0
_KB_33 = np.zeros((3, 3, 8, 8), dtype=complex)
_KA_33 = np.zeros((3, 3, 3, 3, 8, 8), dtype=complex)
for _io in range(6):
    for _ii in range(6):
        _KB_33[_P6_0[_io], _P6_0[_ii]] += _S6_SGN[_io] * _S6_SGN[_ii] * (_P6_SPIN[_io].T @ _P6_SPIN[_ii])
        for _a in range(3):
            for _b in range(3):
                _M0 = np.kron(np.kron(SIG_CART[_a] @ SIG_CART[_b], I2), I2)
                _KA_33[_P6_0[_io], _P6_0[_ii], _a, _b] += _S6_SGN[_io] * _S6_SGN[_ii] * (_P6_SPIN[_io].T @ _M0 @ _P6_SPIN[_ii])
_KB_FLAT = _KB_33.reshape(9, 64)
_KA_FLAT = _KA_33.reshape(81, 64)

def K_A_mat(p_out, p_in):
    poa, pia = np.asarray(p_out, dtype=float), np.asarray(p_in, dtype=float)
    return (np.einsum("oa,ib->oiab", poa, pia).ravel() @ _KA_FLAT).reshape(8, 8)

def K_B_mat(p_out, p_in):
    poa, pia = np.asarray(p_out, dtype=float), np.asarray(p_in, dtype=float)
    return ((poa @ pia.T).ravel() @ _KB_FLAT).reshape(8, 8)

_PAIRS = ((0, 1, 2), (0, 2, 1), (1, 2, 0))
_SIG_N = np.zeros((3, 3, 8, 8), dtype=complex)
for _c, _sc in enumerate(SIG_CART):
    _SIG_N[0, _c] = np.kron(np.kron(_sc, I2), I2)
    _SIG_N[1, _c] = np.kron(np.kron(I2, _sc), I2)
    _SIG_N[2, _c] = np.kron(np.kron(I2, I2), _sc)
_SIG_IJ = {(i, j): np.array([[_SIG_N[i, a] @ _SIG_N[j, b] for b in range(3)] for a in range(3)])
           for i in range(3) for j in range(i + 1, 3)}
_PS0_MAT = {(i, j): 0.25 * (np.eye(8, dtype=complex) - sum(_SIG_N[i, c] @ _SIG_N[j, c] for c in range(3)))
            for i in range(3) for j in range(3) if i != j}
_BASIS_SIG = np.zeros((6, 3, 9, 8, 8), dtype=complex)
_BASIS_PS0 = np.zeros((6, 3, 8, 8), dtype=complex)
_PERM_LIST = []
for _ip, (_perm, _sgn) in enumerate(PERMS):
    _PERM_LIST.append(list(_perm))
    _Pc = np.zeros((8, 8), dtype=complex)
    for j0 in range(2):
        for j1 in range(2):
            for j2 in range(2):
                js = [j0, j1, j2]
                _Pc[4 * js[_perm[0]] + 2 * js[_perm[1]] + js[_perm[2]], 4 * j0 + 2 * j1 + j2] = 1.0
    for _ik, (i, j, k) in enumerate(_PAIRS):
        _BASIS_SIG[_ip, _ik] = _sgn * np.matmul(_SIG_IJ[(i, j)].reshape(9, 8, 8), _Pc[None, :, :])
        _BASIS_PS0[_ip, _ik] = _sgn * (_PS0_MAT[(i, j)] @ _Pc)
_BASIS_SIG_FLAT = _BASIS_SIG.reshape(162, 64)
_BASIS_PS0_FLAT = _BASIS_PS0.reshape(18, 64)
_BASIS_SIG_RE_T = csr_matrix(_BASIS_SIG_FLAT.real.T)
_BASIS_SIG_IM_T = csr_matrix(_BASIS_SIG_FLAT.imag.T)
_BASIS_SIG_C_T = csr_matrix(_BASIS_SIG_FLAT.T)
_BASIS_PS0_RE_T = csr_matrix(_BASIS_PS0_FLAT.real.T)
_BASIS_PS0_C_T = csr_matrix(_BASIS_PS0_FLAT.T)

def _spin_perm(perm):
    P = np.zeros((8, 8), dtype=complex)
    for s0 in range(2):
        for s1 in range(2):
            for s2 in range(2):
                ss = [s0, s1, s2]
                P[4 * ss[perm[0]] + 2 * ss[perm[1]] + ss[perm[2]], 4 * s0 + 2 * s1 + s2] = 1.0
    return P

P_CYC = [_spin_perm((0, 1, 2)), _spin_perm((1, 2, 0)), _spin_perm((2, 0, 1))]
P_SWAP12 = _spin_perm((0, 2, 1))

_LEB_CACHE = {}
def lebedev_rule(order):
    """Exact Lebedev quadrature on S^2 (weights sum to 1, i.e. dOmega / 4pi)."""
    if order in _LEB_CACHE:
        return _LEB_CACHE[order]
    pts, wts = [], []
    def add_a1(w):
        for s in (-1.0, 1.0):
            pts.extend([[s, 0.0, 0.0], [0.0, s, 0.0], [0.0, 0.0, s]]); wts.extend([w] * 3)
    def add_a2(w):
        a = 1.0 / np.sqrt(2.0)
        for s1 in (-a, a):
            for s2 in (-a, a):
                pts.extend([[s1, s2, 0.0], [s1, 0.0, s2], [0.0, s1, s2]]); wts.extend([w] * 3)
    def add_a3(w):
        a = 1.0 / np.sqrt(3.0)
        for s1 in (-a, a):
            for s2 in (-a, a):
                for s3 in (-a, a):
                    pts.append([s1, s2, s3]); wts.append(w)
    def add_b(l, w):
        m = np.sqrt(1.0 - 2.0 * l**2)
        for s1 in (-l, l):
            for s2 in (-l, l):
                for sm in (-m, m):
                    pts.extend([[s1, s2, sm], [s1, sm, s2], [sm, s1, s2]]); wts.extend([w] * 3)
    def add_c(q, w):
        r = np.sqrt(1.0 - q**2)
        for s1 in (-q, q):
            for s2 in (-r, r):
                pts.extend([[s1, s2, 0.0], [s2, s1, 0.0], [s1, 0.0, s2], [s2, 0.0, s1], [0.0, s1, s2], [0.0, s2, s1]])
                wts.extend([w] * 6)
    if order == 26:
        add_a1(1.0 / 21.0); add_a2(4.0 / 105.0); add_a3(9.0 / 280.0)
    elif order == 38:
        add_a1(0.009523809523809524); add_a3(0.03214285714285714); add_c(0.4597008433809831, 0.02857142857142857)
    elif order == 50:
        add_a1(0.012698412698412698); add_a2(0.022574955908289242); add_a3(0.02109375)
        add_b(0.30151134457776363, 0.02017333553791887)
    else:
        raise ValueError(order)
    pts, wts = np.array(pts, dtype=float), np.array(wts, dtype=float)
    assert abs(np.sum(wts) - 1.0) < 1e-13
    _LEB_CACHE[order] = (pts, wts)
    return pts, wts

def s2_quad(n_th, n_ph):
    """Exact Gauss-Legendre (theta) x trapezoidal (phi) quadrature on S^2."""
    z, wz = np.polynomial.legendre.leggauss(n_th)
    th = np.arccos(z); ph = np.linspace(0.0, 2.0 * np.pi, n_ph, endpoint=False)
    st, ct = np.sin(th)[:, None], z[:, None]
    cp, sp = np.cos(ph)[None, :], np.sin(ph)[None, :]
    pts = np.stack([(st * cp).ravel(), (st * sp).ravel(), np.broadcast_to(ct, (n_th, n_ph)).ravel()], axis=1)
    wts = (wz[:, None] * np.full((1, n_ph), 0.5 / n_ph)).ravel()
    return pts, wts

# ============================================================================
# General-l_max dimer-axis complex-spherical basis, Wigner D^{(l)}, & F^Q_lmax
# ============================================================================
_V_SPIN = np.column_stack(
    [(1j * SY / np.sqrt(2.0)).ravel()]
    + [(1j * (sig @ SY) / np.sqrt(2.0)).ravel() for sig in SIG_REAL]
)
C20_32 = np.zeros((20, 32), dtype=complex)
for _msk in range(2):
    for _ab in range(4):
        C20_32[_msk, _msk * 4 + _ab] = _V_SPIN[_ab, 0].conj()
for _m in range(3):
    for _mus in range(3):
        for _msk in range(2):
            _row = 2 + 6 * _m + 2 * _mus + _msk
            for _ab in range(4):
                C20_32[_row, (1 + _m) * 8 + _msk * 4 + _ab] = _V_SPIN[_ab, 1 + _mus].conj()
assert np.max(np.abs(C20_32 @ C20_32.conj().T - np.eye(20))) < 1e-14

V_SPIN_SPH = np.array([
    [0.0, 1.0, 0.0, 0.0],
    [1.0 / np.sqrt(2.0), 0.0, 1.0 / np.sqrt(2.0), 0.0],
    [-1.0 / np.sqrt(2.0), 0.0, 1.0 / np.sqrt(2.0), 0.0],
    [0.0, 0.0, 0.0, 1.0],
], dtype=complex)

T_C2R = np.array([
    [1.0,  0.0,            0.0, 0.0],
    [0.0, -1 / np.sqrt(2), 0.0, 1j / np.sqrt(2)],
    [0.0,  0.0,            1.0, 0.0],
    [0.0,  1 / np.sqrt(2), 0.0, 1j / np.sqrt(2)],
], dtype=complex)

_BASIS_LMAX_CACHE = {}
def build_basis_lmax(lmax):
    """Build antisymmetric (l+s=even) conversion matrix C_phys and forbidden C_forb up to pair lmax."""
    if lmax in _BASIS_LMAX_CACHE:
        return _BASIS_LMAX_CACHE[lmax]
    N_lm = (lmax + 1)**2
    rows_p, rows_f, info_sph = [], [], []
    slices_l = {}; idx_lm = 0
    for l in range(lmax + 1):
        st = len(rows_p)
        if l % 2 == 0:
            for im, m in enumerate(range(l, -l - 1, -1)):
                lm = idx_lm + im
                for msk_i, msk in enumerate((0.5, -0.5)):
                    r = np.zeros(8 * N_lm, dtype=complex)
                    r[8 * lm + 4 * msk_i:8 * lm + 4 * msk_i + 4] = V_SPIN_SPH[:, 0].conj()
                    rows_p.append(r); info_sph.append((l, m, 0, 0, msk))
                for mus_i in range(3):
                    for msk_i in range(2):
                        r = np.zeros(8 * N_lm, dtype=complex)
                        r[8 * lm + 4 * msk_i:8 * lm + 4 * msk_i + 4] = V_SPIN_SPH[:, 1 + mus_i].conj()
                        rows_f.append(r)
        else:
            for im, m in enumerate(range(l, -l - 1, -1)):
                lm = idx_lm + im
                for mus_i, mus in enumerate((1, 0, -1)):
                    for msk_i, msk in enumerate((0.5, -0.5)):
                        r = np.zeros(8 * N_lm, dtype=complex)
                        r[8 * lm + 4 * msk_i:8 * lm + 4 * msk_i + 4] = V_SPIN_SPH[:, 1 + mus_i].conj()
                        rows_p.append(r); info_sph.append((l, m, 1, mus, msk))
                for msk_i in range(2):
                    r = np.zeros(8 * N_lm, dtype=complex)
                    r[8 * lm + 4 * msk_i:8 * lm + 4 * msk_i + 4] = V_SPIN_SPH[:, 0].conj()
                    rows_f.append(r)
        slices_l[l] = (st, len(rows_p))
        idx_lm += 2 * l + 1
    C_p, C_f = np.array(rows_p, dtype=complex), np.array(rows_f, dtype=complex)
    assert np.max(np.abs(C_p @ C_p.conj().T - np.eye(len(rows_p)))) < 1e-14
    _BASIS_LMAX_CACHE[lmax] = (C_p, C_f, info_sph, slices_l)
    return _BASIS_LMAX_CACHE[lmax]

U_20_R2C = build_basis_lmax(1)[0] @ np.kron(T_C2R, np.eye(8, dtype=complex)) @ C20_32.conj().T
assert np.max(np.abs(U_20_R2C @ U_20_R2C.conj().T - np.eye(20))) < 1e-14

def _eval_Y_vec(u, l):
    th = np.arccos(np.clip(u[:, 2], -1.0, 1.0))
    ph = np.arctan2(u[:, 1], u[:, 0]) % (2.0 * np.pi)
    return np.column_stack([np.sqrt(4.0 * np.pi) * sph_harm_y(l, m, th, ph) for m in range(l, -l - 1, -1)])

def _eval_cY_vec(r_vec, lmax):
    """Exact regular solid harmonics sqrt(4pi) r^l Y_{lm}(r_hat) via 3-term polynomial recurrence."""
    N = r_vec.shape[0]
    x, y, z = r_vec[:, 0], r_vec[:, 1], r_vec[:, 2]
    r2 = x * x + y * y + z * z
    xy = x + 1j * y
    Y = {(0, 0): np.ones(N, dtype=complex)}
    for l in range(1, lmax + 1):
        Y[(l, l)] = -np.sqrt((2.0 * l + 1.0) / (2.0 * l)) * xy * Y[(l - 1, l - 1)]
        Y[(l, l - 1)] = np.sqrt(2.0 * l + 1.0) * z * Y[(l - 1, l - 1)]
        for m in range(l - 2, -1, -1):
            c1 = np.sqrt((2.0 * l + 1.0) * (2.0 * l - 1.0) / (l * l - m * m))
            c2 = np.sqrt((2.0 * l + 1.0) * ((l - 1.0)**2 - m * m) / ((2.0 * l - 3.0) * (l * l - m * m)))
            Y[(l, m)] = c1 * z * Y[(l - 1, m)] - c2 * r2 * Y[(l - 2, m)]
    out = np.empty((N, (lmax + 1)**2), dtype=complex)
    idx = 0
    for l in range(lmax + 1):
        for m in range(l, -l - 1, -1):
            out[:, idx] = Y[(l, m)] if m >= 0 else (((-1) ** (-m)) * Y[(l, -m)].conj())
            idx += 1
    return out

_DL_QPTS, _DL_QWTS = s2_quad(8, 16)
_DL_YQ = {l: _eval_Y_vec(_DL_QPTS, l) for l in range(7)}
_DL_CACHE = {}

def wigner_D_l_from_R(R_full, l):
    key = (tuple(np.rint(R_full.ravel()).astype(int)), l)
    if key not in _DL_CACHE:
        _DL_CACHE[key] = (_DL_YQ[l].conj().T * _DL_QWTS[None, :]) @ _eval_Y_vec(_DL_QPTS @ R_full, l)
    return _DL_CACHE[key]

def pointwise_D_ka_pair(E, P_vec, k_vec, pts):
    """Exact pointwise 8x8 dimer Wigner rotation (D_R, D_L) above & below pair threshold."""
    Ns = len(pts); om_k = np.sqrt(np.dot(k_vec, k_vec) + 1.0)
    Pk_vec = P_vec - k_vec; Pk = float(np.linalg.norm(Pk_vec))
    if Pk < 1e-14:
        eye8 = np.broadcast_to(np.eye(8, dtype=complex), (Ns, 8, 8)).copy()
        return eye8, eye8
    E2 = E - om_k; sig_k = E2**2 - Pk**2; sq_sig = np.sqrt(sig_k)
    gk, ga = E2 / sq_sig, sq_sig / 2.0
    a_val = np.sqrt(complex(sig_k / 4.0 - 1.0))
    A, B = 1.0 + gk * ga, gk + ga; dk = (Pk / sq_sig) * a_val
    Phat = Pk_vec / Pk; cth = pts @ Phat; v = np.cross(Phat[None, :], pts)
    den_a = np.sqrt(2.0 * (A + B) * (A + dk * cth)); den_b = np.sqrt(2.0 * (A + B) * (A - dk * cth))
    ca, cb = (A + B + dk * cth) / den_a, (A + B - dk * cth) / den_b
    fa, fb = -1j * (dk / den_a), +1j * (dk / den_b)
    def mk(sgn):
        Da = np.zeros((Ns, 2, 2), dtype=complex); Db = np.zeros((Ns, 2, 2), dtype=complex)
        Da[:, 0, 0] = ca + sgn * fa * v[:, 2]; Da[:, 1, 1] = ca - sgn * fa * v[:, 2]
        Da[:, 0, 1] = sgn * fa * (v[:, 0] - 1j * v[:, 1]); Da[:, 1, 0] = sgn * fa * (v[:, 0] + 1j * v[:, 1])
        Db[:, 0, 0] = cb + sgn * fb * v[:, 2]; Db[:, 1, 1] = cb - sgn * fb * v[:, 2]
        Db[:, 0, 1] = sgn * fb * (v[:, 0] - 1j * v[:, 1]); Db[:, 1, 0] = sgn * fb * (v[:, 0] + 1j * v[:, 1])
        P4 = (Da[:, :, None, :, None] * Db[:, None, :, None, :]).reshape(Ns, 4, 4)
        D8 = np.zeros((Ns, 8, 8), dtype=complex); D8[:, :4, :4] = P4; D8[:, 4:, 4:] = P4
        return D8
    return mk(+1.0), mk(-1.0)

def prep_spectator_fused(E, P_vec, k_vec, pts, wts, lmax, C_phys, q_form_upto=99, covariant=False):
    """Pre-bake fused BLAS ZGEMM projectors L_phys (N_phys, Ns*8) and R_phys (Ns*8, N_phys)."""
    Ns = len(pts); om_k = np.sqrt(np.dot(k_vec, k_vec) + 1.0)
    Pk = P_vec - k_vec; E2k = E - om_k; sig_k = E2k**2 - np.dot(Pk, Pk)
    q2 = sig_k / 4.0 - 1.0; qk = np.sqrt(complex(q2))
    gk = E2k / np.sqrt(sig_k); n2 = float(np.linalg.norm(Pk))
    Mk = np.eye(3) if n2 < 1e-14 else np.eye(3) + (gk - 1.0) * np.outer(Pk / n2, Pk / n2)
    ak_star = qk * pts; ak_shift = (Mk @ ak_star.T).T
    p_pts = np.zeros((Ns, 3, 3), dtype=complex)
    p_pts[:, 0, :] = k_vec[None, :]
    p_pts[:, 1, :] = 0.5 * Pk[None, :] + ak_shift
    p_pts[:, 2, :] = 0.5 * Pk[None, :] - ak_shift
    Ek_pts = None
    if covariant:
        bk = Pk / E2k; om_as = np.sqrt(sig_k) / 2.0
        Ek_pts = np.zeros((Ns, 3), dtype=complex)
        Ek_pts[:, 0] = om_k
        Ek_pts[:, 1] = gk * (om_as + ak_star @ bk)
        Ek_pts[:, 2] = gk * (om_as - ak_star @ bk)
    Nlm = (lmax + 1)**2
    Y_raw = _eval_cY_vec(pts, lmax)
    YR = np.empty((Ns, Nlm), dtype=complex); YL = np.empty((Ns, Nlm), dtype=complex)
    idx = 0
    for l in range(lmax + 1):
        if l <= q_form_upto:
            inv_sc = (1.0 / (qk**l)) if (l == 0 or abs(qk) > 1e-12) else 0.0
        else:
            # Even l >= 2 is smooth across q^2=0 with s_l=1; odd l >= 3 uses s_l=i^l below threshold for Hermiticity
            inv_sc = 1.0 if (q2 >= 0.0 or l % 2 == 0) else (1.0 / ((1j)**l))
        n_m = 2 * l + 1
        y_blk = Y_raw[:, idx:idx + n_m]
        YR[:, idx:idx + n_m] = y_blk * inv_sc
        YL[:, idx:idx + n_m] = y_blk.conj() * inv_sc
        idx += n_m
    WL = wts[:, None] * YL; WR = wts[:, None] * YR
    DR, DL = pointwise_D_ka_pair(E, P_vec, k_vec, pts)
    N_phys = C_phys.shape[0]; C3 = C_phys.reshape(N_phys, Nlm, 8)
    T_L = (C3.transpose(0, 2, 1).reshape(N_phys * 8, Nlm) @ WL.T).reshape(N_phys, 8, Ns).transpose(0, 2, 1)
    L_phys = np.einsum("aor,ors->aos", T_L, DL).reshape(N_phys, Ns * 8)
    T_R = (C3.conj().transpose(0, 2, 1).reshape(N_phys * 8, Nlm) @ WR.T).reshape(N_phys, 8, Ns).transpose(2, 1, 0)
    R_phys = np.matmul(DR, T_R).reshape(Ns * 8, N_phys)
    return p_pts, L_phys, R_phys, Ek_pts

def _mat_apply(K, R):
    """Exact matrix product K @ R using real-BLAS fast path when K is real float64."""
    if np.isrealobj(K) and np.iscomplexobj(R):
        return (K @ R.real) + 1j * (K @ R.imag)
    return K @ R

def eval_K_all_ops_2d(p_pts, k_pts, m_pi=M_PI, Eo_pts=None, Ei_pts=None, ops=("c1_full", "c3_full", "D2_full", "F2_full")):
    """Evaluate lab-frame full momentum-dependent 3NF kernels on S^2 x S^2 grid."""
    Ns = p_pts.shape[0]; m2 = m_pi**2; cov = (Eo_pts is not None and Ei_pts is not None)
    need_c1 = "c1_full" in ops; need_c3 = "c3_full" in ops
    need_D2 = "D2_full" in ops; need_F2 = "F2_full" in ops
    pref_c1 = 8.0 * G_A**2 * C1_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4) * m2
    pref_c3 = -4.0 * G_A**2 * C3_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4)
    D2_ref = 1.0 / (5.0 * F_PI_MEV**4)
    pref_D2 = -16.0 * (M_N_MEV**5) * (9.0 * G_A**2 * D2_ref * (m_pi * M_N_MEV)**3 / (128.0 * np.pi * F_PI_MEV**4))
    pref_F2 = -16.0 * (M_N_MEV**5) * (15.0 * G_A**2 * D2_ref * (m_pi * M_N_MEV)**3 / (128.0 * np.pi * F_PI_MEV**4))
    is_real = (np.max(np.abs(p_pts.imag)) == 0.0 and np.max(np.abs(k_pts.imag)) == 0.0
               and (not cov or (np.max(np.abs(Eo_pts.imag)) == 0.0 and np.max(np.abs(Ei_pts.imag)) == 0.0)))
    pr = p_pts.real if is_real else p_pts
    kr = k_pts.real if is_real else k_pts
    # Precompute all 3x3 = 9 unique pairwise differences q_{a,b} = p_a - k_b once
    Q = pr[:, None, :, None, :] - kr[None, :, None, :, :]
    Q2 = Q[..., 0] * Q[..., 0] + Q[..., 1] * Q[..., 1] + Q[..., 2] * Q[..., 2]
    if cov:
        Eor = Eo_pts.real if is_real else Eo_pts; Eir = Ei_pts.real if is_real else Ei_pts
        Q2 = Q2 - (Eor[:, None, :, None] - Eir[None, :, None, :])**2
    if need_c1 or need_c3:
        W = Q / (Q2 + m2)[..., None]
    if need_D2 or need_F2:
        B = Q2 / (4.0 * m2)
        if is_real and np.all(B >= 0.0):
            sb = np.sqrt(B); sm = B < 1e-8
            IV = np.where(sm, 1.0 + (5.0 / 9.0) * B - (7.0 / 30.0) * B * B,
                          (2.0 / 3.0) * (1.0 + (0.5 / np.where(sm, 1.0, sb) + sb) * np.arctan(sb)))
        else:
            sb = np.sqrt(B.astype(complex)); sm = np.abs(B) < 1e-8
            IV = np.where(sm, 1.0 + (5.0 / 9.0) * B - (7.0 / 30.0) * B * B,
                          (2.0 / 3.0) * (1.0 + (0.5 / np.where(sm, 1.0, sb) + sb) * np.arctan(sb)))
            if is_real: IV = IV.real
        if need_F2:
            JV = (3.0 / 5.0) * ((1.0 + 2.0 * B) * IV + 2.0 / 3.0)
    dt = float if is_real else complex
    # Allocate C-contiguous (6, 3, 9, Ns, Ns) so reshape(162, Ns*Ns) is C-contiguous for 3.7x faster CSR dot!
    C1 = np.empty((6, 3, 9, Ns, Ns), dtype=dt) if need_c1 else None
    C3 = np.empty((6, 3, 9, Ns, Ns), dtype=dt) if need_c3 else None
    CD = np.empty((6, 3, Ns, Ns), dtype=dt) if need_D2 else None
    CF = np.empty((6, 3, Ns, Ns), dtype=dt) if need_F2 else None
    for ip, perm in enumerate(_PERM_LIST):
        for ik, (i, j, k) in enumerate(_PAIRS):
            pi, pj, pk = perm[i], perm[j], perm[k]
            if need_c1 or need_c3:
                wi, wj = W[:, :, i, pi, :], W[:, :, j, pj, :]
                wiwj = (wi[:, :, :, None] * wj[:, :, None, :]).reshape(Ns, Ns, 9).transpose(2, 0, 1)
                if need_c1: C1[ip, ik] = pref_c1 * wiwj
                if need_c3:
                    qi, qj = Q[:, :, i, pi, :], Q[:, :, j, pj, :]
                    qdot = qi[..., 0] * qj[..., 0] + qi[..., 1] * qj[..., 1] + qi[..., 2] * qj[..., 2]
                    C3[ip, ik] = (pref_c3 * qdot)[None, :, :] * wiwj
            if need_D2: CD[ip, ik] = pref_D2 * IV[:, :, k, pk]
            if need_F2: CF[ip, ik] = pref_F2 * JV[:, :, k, pk]
    out = {}
    if is_real:
        if need_c1:
            Mt = C1.reshape(162, Ns * Ns)
            out["c1_full"] = (_BASIS_SIG_RE_T.dot(Mt) + 1j * _BASIS_SIG_IM_T.dot(Mt)).T.reshape(Ns, Ns, 8, 8).transpose(0, 2, 1, 3).reshape(Ns * 8, Ns * 8)
        if need_c3:
            Mt = C3.reshape(162, Ns * Ns)
            out["c3_full"] = (_BASIS_SIG_RE_T.dot(Mt) + 1j * _BASIS_SIG_IM_T.dot(Mt)).T.reshape(Ns, Ns, 8, 8).transpose(0, 2, 1, 3).reshape(Ns * 8, Ns * 8)
        if need_D2:
            out["D2_full"] = _BASIS_PS0_RE_T.dot(CD.reshape(18, Ns * Ns)).T.reshape(Ns, Ns, 8, 8).transpose(0, 2, 1, 3).reshape(Ns * 8, Ns * 8)
        if need_F2:
            out["F2_full"] = _BASIS_PS0_RE_T.dot(CF.reshape(18, Ns * Ns)).T.reshape(Ns, Ns, 8, 8).transpose(0, 2, 1, 3).reshape(Ns * 8, Ns * 8)
    else:
        if need_c1: out["c1_full"] = _BASIS_SIG_C_T.dot(C1.reshape(162, Ns * Ns)).T.reshape(Ns, Ns, 8, 8).transpose(0, 2, 1, 3).reshape(Ns * 8, Ns * 8)
        if need_c3: out["c3_full"] = _BASIS_SIG_C_T.dot(C3.reshape(162, Ns * Ns)).T.reshape(Ns, Ns, 8, 8).transpose(0, 2, 1, 3).reshape(Ns * 8, Ns * 8)
        if need_D2: out["D2_full"] = _BASIS_PS0_C_T.dot(CD.reshape(18, Ns * Ns)).T.reshape(Ns, Ns, 8, 8).transpose(0, 2, 1, 3).reshape(Ns * 8, Ns * 8)
        if need_F2: out["F2_full"] = _BASIS_PS0_C_T.dot(CF.reshape(18, Ns * Ns)).T.reshape(Ns, Ns, 8, 8).transpose(0, 2, 1, 3).reshape(Ns * 8, Ns * 8)
    return out

def K_dimer_fused_ops(prep_p, prep_k, m_pi=M_PI, ops=("c1_full", "c3_full", "D2_full", "F2_full")):
    p_pts, L_phys, _, Eo = prep_p; k_pts, _, R_phys, Ei = prep_k
    K2d = eval_K_all_ops_2d(p_pts, k_pts, m_pi=m_pi, Eo_pts=Eo, Ei_pts=Ei, ops=ops)
    out = {k: L_phys @ _mat_apply(K2d[k], R_phys) for k in K2d}
    if "c1_full" in out and "c3_full" in out:
        out["c1c3_full"] = out["c1_full"] + out["c3_full"]
    return out

# ============================================================================
# Canonical l <= 1 QC3 blocks (2512.24508v2) + general-l_max F^Q & irrep projectors
# ============================================================================
P_J_DIMER = {}
for _j in (0, 1, 2):
    _Pj = np.zeros((9, 9), dtype=float)
    for m1 in range(3):
        for s1 in range(3):
            r = 3 * m1 + s1
            for m2 in range(3):
                for s2 in range(3):
                    c = 3 * m2 + s2
                    if _j == 0:
                        _Pj[r, c] = (1.0 / 3.0) if (m1 == s1 and m2 == s2) else 0.0
                    elif _j == 1:
                        _Pj[r, c] = 0.5 * ((1.0 if m1 == m2 and s1 == s2 else 0.0) - (1.0 if m1 == s2 and s1 == m2 else 0.0))
                    else:
                        _Pj[r, c] = 0.5 * ((1.0 if m1 == m2 and s1 == s2 else 0.0) + (1.0 if m1 == s2 and s1 == m2 else 0.0)) - ((1.0 / 3.0) if (m1 == s1 and m2 == s2) else 0.0)
    P_J_DIMER[_j] = _Pj

G_SPIN_LAB = np.zeros((8, 8), dtype=complex)
for _msk in range(2):
    for _msa in range(2):
        for _msb in range(2):
            G_SPIN_LAB[4 * _msa + 2 * _msk + _msb, 4 * _msk + 2 * _msa + _msb] = -1.0

S_PLUS, S_MINUS = SX + 1j * SY, SX - 1j * SY
SIG_11 = np.kron(I2, I2)
SIG_PP, SIG_MM = np.kron(S_PLUS, S_PLUS), np.kron(S_MINUS, S_MINUS)
SIG_MP_P = np.kron(S_MINUS, S_PLUS) + np.kron(S_PLUS, S_MINUS)
SIG_1P_P, SIG_1M_P = np.kron(I2, S_PLUS) + np.kron(S_PLUS, I2), np.kron(I2, S_MINUS) + np.kron(S_MINUS, I2)
SIG_1P_M, SIG_1M_M = np.kron(I2, S_PLUS) - np.kron(S_PLUS, I2), np.kron(I2, S_MINUS) - np.kron(S_MINUS, I2)

def wigner_D_euler(alpha, beta, gamma, j):
    if j == 0:
        return np.array([[1.0]], dtype=complex)
    elif j == 0.5:
        cb, sb = np.cos(beta / 2.0), np.sin(beta / 2.0)
        d = np.array([[cb, -sb], [sb, cb]], dtype=complex)
        m = np.array([0.5, -0.5])
        return np.diag(np.exp(-1j * alpha * m)) @ d @ np.diag(np.exp(-1j * gamma * m))
    elif j == 1:
        cb, sb = np.cos(beta), np.sin(beta)
        d = np.array([
            [0.5 * (1 + cb), -sb / np.sqrt(2), 0.5 * (1 - cb)],
            [sb / np.sqrt(2), cb,              -sb / np.sqrt(2)],
            [0.5 * (1 - cb),  sb / np.sqrt(2),  0.5 * (1 + cb)],
        ], dtype=complex)
        m = np.array([1.0, 0.0, -1.0])
        return np.diag(np.exp(-1j * alpha * m)) @ d @ np.diag(np.exp(-1j * gamma * m))
    raise ValueError(j)

def I_integrals_table7(E, P_vec, k_vec):
    om_k = np.sqrt(np.dot(k_vec, k_vec) + 1.0)
    Pk_vec = P_vec - k_vec; Pk = float(np.linalg.norm(Pk_vec))
    E2 = E - om_k; sig_k = E2**2 - Pk**2; sq_sig = np.sqrt(sig_k)
    gk, ga = E2 / sq_sig, sq_sig / 2.0; a2 = sig_k / 4.0 - 1.0
    A, B = 1.0 + gk * ga, gk + ga; dk2 = (Pk**2 / sig_k) * a2
    if abs(dk2) < 1e-10:
        xs, ws = np.polynomial.legendre.leggauss(16); dk = np.sqrt(complex(dk2))
        ca = (A + B + dk * xs) / np.sqrt(2.0 * (A + B) * (A + dk * xs))
        cb = (A + B - dk * xs) / np.sqrt(2.0 * (A + B) * (A - dk * xs))
        s_th = np.sqrt(1.0 - xs**2)
        sa = (dk * s_th) / np.sqrt(2.0 * (A + B) * (A + dk * xs))
        sb = (dk * s_th) / np.sqrt(2.0 * (A + B) * (A - dk * xs))
        I1 = float(np.real(0.5 * np.sum(ws * ca * cb)))
        I2v = float(np.real(0.5 * np.sum(ws * ca * cb * xs**2)))
        sb_d = s_th / np.sqrt(2.0 * (A + B) * (A - dk * xs))
        I3_oa = float(np.real((Pk / sq_sig) * 0.5 * np.sum(ws * ca * sb_d * s_th)))
        return I1, I2v, I3_oa, float(a2 * I3_oa), float(np.real(0.5 * np.sum(ws * ca * sb * s_th * xs))), float(np.real(0.5 * np.sum(ws * sa * sb))), float(np.real(0.5 * np.sum(ws * sa * sb * xs**2)))
    dk = np.sqrt(complex(dk2)); At, Bt = A / dk, B / dk
    sq = At * np.sqrt(1.0 - 1.0 / (At**2)); asin_inv = np.arcsin(1.0 / At)
    I1 = float(np.real((sq + (At**2 + 4 * At * Bt + 2 * Bt**2) * asin_inv) / (4.0 * (At + Bt))))
    I2v = float(np.real((sq * (-At**2 - 8 * At * Bt - 4 * Bt**2 + 2) + At**2 * (At**2 + 8 * At * Bt + 4 * Bt**2) * asin_inv) / (16.0 * (At + Bt))))
    I3 = 0.25 * (sq + (2.0 - At**2) * asin_inv); a_val = np.sqrt(complex(a2))
    return (I1, I2v, float(np.real(I3 / a_val)), float(np.real(a_val * I3)),
            float(np.real(((3 * At**2 - 2) * sq + (-3 * At**4 + 4 * At**2) * asin_inv) / (16.0 * (At + Bt)))),
            float(np.real((sq + (2.0 - At**2) * asin_inv) / (4.0 * (At + Bt)))),
            float(np.real(((3 * At**2 - 2) * sq + (4 * At**2 - 3 * At**4) * asin_inv) / (16.0 * (At + Bt)))))

def IQ_block_32(E, P_vec, k_vec):
    Pk_vec = P_vec - k_vec; Pk = float(np.linalg.norm(Pk_vec))
    if Pk < 1e-14:
        return np.eye(32, dtype=complex)
    I1, I2v, I3_oa, a_I3, I4, I7, I8 = I_integrals_table7(E, P_vec, k_vec)
    IpQ = np.zeros((16, 16), dtype=complex)
    def sb(r, c, M4): IpQ[4 * r:4 * (r + 1), 4 * c:4 * (c + 1)] = M4
    s38, t38 = np.sqrt(3.0 / 8.0), 3.0 / np.sqrt(8.0)
    sb(0, 0, I1 * SIG_11 + 0.25 * I7 * SIG_MP_P)
    sb(0, 1, -s38 * I3_oa * SIG_1P_M); sb(0, 3, -s38 * I3_oa * SIG_1M_M)
    sb(1, 0, s38 * a_I3 * SIG_1M_M);   sb(1, 1, 1.5 * (I1 - I2v) * SIG_11 + 0.375 * (I7 - I8) * SIG_MP_P)
    sb(1, 2, t38 * I4 * SIG_1M_P);     sb(1, 3, 0.375 * (I7 - I8) * SIG_MM)
    sb(2, 1, -t38 * I4 * SIG_1P_P);    sb(2, 2, 3.0 * I2v * SIG_11 + 0.75 * I8 * SIG_MP_P); sb(2, 3, -t38 * I4 * SIG_1M_P)
    sb(3, 0, s38 * a_I3 * SIG_1P_M);   sb(3, 1, 0.375 * (I7 - I8) * SIG_PP)
    sb(3, 2, t38 * I4 * SIG_1P_P);     sb(3, 3, 1.5 * (I1 - I2v) * SIG_11 + 0.375 * (I7 - I8) * SIG_MP_P)
    th = float(np.arccos(np.clip(Pk_vec[2] / Pk, -1.0, 1.0))); ph = float(np.arctan2(Pk_vec[1], Pk_vec[0]))
    D_lm = np.zeros((4, 4), dtype=complex); D_lm[0, 0] = 1.0; D_lm[1:4, 1:4] = wigner_D_euler(0.0, -th, -ph, 1)
    D_half = wigner_D_euler(0.0, -th, -ph, 0.5)
    Dbar = np.kron(D_lm @ T_C2R, np.kron(D_half, D_half))
    I16 = Dbar.conj().T @ IpQ @ Dbar
    I32 = np.zeros((32, 32), dtype=complex)
    for lm1 in range(4):
        for lm2 in range(4):
            blk = I16[4 * lm1:4 * (lm1 + 1), 4 * lm2:4 * (lm2 + 1)]
            for msk in range(2):
                I32[8 * lm1 + 4 * msk:8 * lm1 + 4 * msk + 4, 8 * lm2 + 4 * msk:8 * lm2 + 4 * msk + 4] = blk
    return I32

def K_lab_Q32(K_fn, E, P_vec, p_vec, k_vec):
    om_p, om_k = np.sqrt(np.dot(p_vec, p_vec) + 1.0), np.sqrt(np.dot(k_vec, k_vec) + 1.0)
    Pp, Pk = P_vec - p_vec, P_vec - k_vec
    gp = (E - om_p) / np.sqrt((E - om_p)**2 - np.dot(Pp, Pp))
    gk = (E - om_k) / np.sqrt((E - om_k)**2 - np.dot(Pk, Pk))
    def bmat(P2, g2):
        n2 = float(np.linalg.norm(P2))
        return np.eye(3) if n2 < 1e-14 else np.eye(3) + (g2 - 1.0) * np.outer(P2 / n2, P2 / n2)
    Mp, Mk = bmat(Pp, gp), bmat(Pk, gk)
    axes = [np.array([1.0, 0.0, 0.0]), np.array([0.0, 0.0, 1.0]), np.array([0.0, 1.0, 0.0])]
    def ev(aps, ast):
        return K_fn([p_vec, 0.5 * Pp + Mp @ aps, 0.5 * Pp - Mp @ aps],
                    [k_vec, 0.5 * Pk + Mk @ ast, 0.5 * Pk - Mk @ ast])
    z3 = np.zeros(3); K00 = ev(z3, z3)
    Ki0 = [ev(u, z3) - K00 for u in axes]; K0j = [ev(z3, v) - K00 for v in axes]
    Kij = [[ev(u, v) - K00 - Ki0[i] - K0j[j] for j, v in enumerate(axes)] for i, u in enumerate(axes)]
    K32 = np.zeros((32, 32), dtype=complex); s3 = 1.0 / np.sqrt(3.0); K32[0:8, 0:8] = K00
    for i in range(3):
        K32[8 * (i + 1):8 * (i + 2), 0:8] = s3 * Ki0[i]
        K32[0:8, 8 * (i + 1):8 * (i + 2)] = s3 * K0j[i]
        for j in range(3):
            K32[8 * (i + 1):8 * (i + 2), 8 * (j + 1):8 * (j + 2)] = (1.0 / 3.0) * Kij[i][j]
    return K32

_N_GRID_CACHE = {}
def _get_n_grid(nmax):
    if nmax not in _N_GRID_CACHE:
        rng = np.arange(-nmax, nmax + 1)
        gx, gy, gz = np.meshgrid(rng, rng, rng, indexing="ij")
        pts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1).astype(float)
        _N_GRID_CACHE[nmax] = pts[np.sum(pts**2, axis=1) <= nmax**2 + 0.1]
    return _N_GRID_CACHE[nmax]

def _double_fact(n):
    res = 1.0
    for k in range(n, 0, -2): res *= k
    return res

def F_scal_Q_block(E, P_vec, k_vec, L, eps_H=0.0, alpha=2.5):
    om_k = np.sqrt(np.dot(k_vec, k_vec) + 1.0); E2, P2 = E - om_k, P_vec - k_vec
    sig_k = E2**2 - np.dot(P2, P2); Hk = H_cutoff(sig_k, eps_H)
    if Hk == 0.0: return np.zeros((4, 4), dtype=float)
    q2, sq_sig = sig_k / 4.0 - 1.0, np.sqrt(sig_k)
    beta = P2 / E2; b2 = float(np.dot(beta, beta)); gamma = 1.0 / np.sqrt(1.0 - b2)
    r2_cut = max(q2, 0.0) + 38.0 / alpha
    r_lab_max = gamma * (np.sqrt(r2_cut) + np.sqrt(b2) * np.sqrt(r2_cut + 1.0))
    nmax = int(np.ceil(r_lab_max * L / (2.0 * np.pi))) + 1
    r_lab = (2.0 * np.pi / L) * _get_n_grid(nmax); om_r = np.sqrt(np.sum(r_lab**2, axis=1) + 1.0)
    if b2 > 1e-30:
        br = r_lab @ beta; om_rs = gamma * (om_r - br)
        r_star = r_lab + (((gamma - 1.0) * br / b2 - gamma * om_r)[:, None]) * beta[None, :]
    else:
        om_rs, r_star = om_r, r_lab
    diff = q2 - np.sum(r_star**2, axis=1); weights = (om_rs / om_r) * np.exp(alpha * diff) / diff
    s3 = np.sqrt(3.0); Y = np.empty((len(r_star), 4), dtype=float)
    Y[:, 0], Y[:, 1], Y[:, 2], Y[:, 3] = 1.0, s3 * r_star[:, 0], s3 * r_star[:, 2], s3 * r_star[:, 1]
    S_mat = (Y.T * weights) @ Y / (L**3)
    term_erf = ((np.pi / 2.0) * np.sqrt(q2) * float(erfi(np.sqrt(alpha * q2)))) if q2 >= 0.0 else (-(np.pi / 2.0) * np.sqrt(-q2) * float(erf(np.sqrt(-q2 * alpha))))
    exp_ax = np.exp(alpha * q2)
    I0_pv = (1.0 / (2.0 * np.pi**2)) * (-0.5 * np.sqrt(np.pi / alpha) * exp_ax + term_erf)
    I1_pv = q2 * I0_pv - (1.0 / (2.0 * np.pi**2)) * (0.25 * np.sqrt(np.pi) / (alpha**1.5)) * exp_ax
    return (Hk / (8.0 * om_k * sq_sig)) * (S_mat - np.diag([I0_pv, I1_pv, I1_pv, I1_pv]))

def F_scal_Q_lmax(E, P_vec, k_vec, L, lmax, eps_H=0.0, alpha=1.8):
    """Generalized Luescher sum-minus-integral F^{scal,Q}_{l'm',lm} for arbitrary pair l <= lmax."""
    om_k = np.sqrt(np.dot(k_vec, k_vec) + 1.0); E2, P2 = E - om_k, P_vec - k_vec
    sig_k = E2**2 - np.dot(P2, P2); Hk = H_cutoff(sig_k, eps_H); Nlm = (lmax + 1)**2
    if Hk == 0.0: return np.zeros((Nlm, Nlm), dtype=complex)
    q2, sq_sig = sig_k / 4.0 - 1.0, np.sqrt(sig_k)
    beta = P2 / E2; b2 = float(np.dot(beta, beta)); gamma = 1.0 / np.sqrt(1.0 - b2)
    r2_cut = max(q2, 0.0) + (28.0 + 2.0 * lmax) / alpha
    r_lab_max = gamma * (np.sqrt(r2_cut) + np.sqrt(b2) * np.sqrt(r2_cut + 1.0))
    nmax = int(np.ceil(r_lab_max * L / (2.0 * np.pi))) + 1
    r_lab = (2.0 * np.pi / L) * _get_n_grid(nmax); om_r = np.sqrt(np.sum(r_lab**2, axis=1) + 1.0)
    if b2 > 1e-30:
        br = r_lab @ beta; om_rs = gamma * (om_r - br)
        r_star = r_lab + (((gamma - 1.0) * br / b2 - gamma * om_r)[:, None]) * beta[None, :]
    else:
        om_rs, r_star = om_r, r_lab
    diff = q2 - np.sum(r_star**2, axis=1); weights = (om_rs / om_r) * np.exp(alpha * diff) / diff
    Y = _eval_cY_vec(r_star, lmax)
    S_mat = (Y.conj().T * weights[None, :]) @ Y / (L**3)
    term_erf = ((np.pi / 2.0) * np.sqrt(q2) * float(erfi(np.sqrt(alpha * q2)))) if q2 >= 0.0 else (-(np.pi / 2.0) * np.sqrt(-q2) * float(erf(np.sqrt(-q2 * alpha))))
    exp_ax = np.exp(alpha * q2)
    I0_pv = (1.0 / (2.0 * np.pi**2)) * (-0.5 * np.sqrt(np.pi / alpha) * exp_ax + term_erf)
    diag_pv = []
    for l in range(lmax + 1):
        Il = (q2**l) * I0_pv
        if l > 0:
            s = sum((q2**(l - 1 - n)) * _double_fact(2 * n + 1) / (2.0**(n + 2)) * np.sqrt(np.pi / (alpha**(2 * n + 3))) for n in range(l))
            Il -= (exp_ax / (2.0 * np.pi**2)) * s
        diag_pv.extend([Il] * (2 * l + 1))
    return (Hk / (8.0 * om_k * sq_sig)) * (S_mat - np.diag(diag_pv))

def K2Q_inv_channel(j, l, s, sigma_k, eps_H=0.0):
    q2 = sigma_k / 4.0 - 1.0; Hk = H_cutoff(sigma_k, eps_H)
    sub = (q2**l) * np.sqrt(abs(q2)) * (1.0 - Hk) if q2 < 0.0 else 0.0
    return (q2l1_cot_delta(j, l, s, q2) + sub) / (16.0 * np.pi * np.sqrt(sigma_k))

def K2L_Q_inv_block(E, P_vec, k_vec, eps_H=0.0):
    om_k = np.sqrt(np.dot(k_vec, k_vec) + 1.0)
    sig_k = (E - om_k)**2 - np.dot(P_vec - k_vec, P_vec - k_vec)
    M20 = np.zeros((20, 20), dtype=complex)
    M20[0, 0] = M20[1, 1] = K2Q_inv_channel(0, 0, 0, sig_k, eps_H) / (2.0 * om_k)
    M9 = (K2Q_inv_channel(0, 1, 1, sig_k, eps_H) * P_J_DIMER[0]
          + K2Q_inv_channel(1, 1, 1, sig_k, eps_H) * P_J_DIMER[1]
          + K2Q_inv_channel(2, 1, 1, sig_k, eps_H) * P_J_DIMER[2]) / (2.0 * om_k)
    M20[2:, 2:] = np.kron(M9, np.eye(2))
    return M20

def G_block_FV(E, P_vec, p_vec, k_vec, L, eps_H=0.0):
    om_p, om_k = np.sqrt(np.dot(p_vec, p_vec) + 1.0), np.sqrt(np.dot(k_vec, k_vec) + 1.0)
    Hp = H_cutoff((E - om_p)**2 - np.dot(P_vec - p_vec, P_vec - p_vec), eps_H)
    Hk = H_cutoff((E - om_k)**2 - np.dot(P_vec - k_vec, P_vec - k_vec), eps_H)
    if Hp == 0.0 or Hk == 0.0: return np.zeros((20, 20), dtype=complex)
    b_vec = P_vec - p_vec - k_vec; b2 = (E - om_p - om_k)**2 - np.dot(b_vec, b_vec)
    om_b = np.sqrt(np.dot(b_vec, b_vec) + 1.0)
    bp, bk = (P_vec - p_vec) / (E - om_p), (P_vec - k_vec) / (E - om_k)
    ksp = boost_vec(np.array([om_k, *k_vec]), -bp)[1:]
    psk = boost_vec(np.array([om_p, *p_vec]), -bk)[1:]
    G_scal = (Hp * Hk / (4.0 * om_p * om_k * L**3 * (b2 - 1.0))) * np.outer(cY_real(ksp), cY_real(psk))
    Dkp = np.kron(np.kron(I2, wigner_D_half(-bk, p_vec / om_p).conj().T), wigner_D_half(-bk, b_vec / om_b).conj().T)
    Dpk = np.kron(np.kron(I2, wigner_D_half(-bp, k_vec / om_k).conj().T), wigner_D_half(-bp, b_vec / om_b).conj().T)
    return C20_32 @ np.kron(G_scal, Dpk.conj().T @ G_SPIN_LAB @ Dkp) @ C20_32.conj().T

def active_spectators(E, P_vec, L, eps_H=0.0):
    kmax = max(0.0, E - np.sqrt(SIGMA_LHC)) + float(np.linalg.norm(P_vec)) + 0.5
    nmax = int(np.ceil(kmax * L / (2.0 * np.pi))) + 1
    pts_int = _get_n_grid(nmax)
    kvs = (2.0 * np.pi / L) * pts_int
    om_k = np.sqrt(kvs[:, 0]**2 + kvs[:, 1]**2 + kvs[:, 2]**2 + 1.0)
    E2 = E - om_k; dP = P_vec[None, :] - kvs
    sig_k = E2 * E2 - (dP[:, 0]**2 + dP[:, 1]**2 + dP[:, 2]**2)
    cand = np.where((E2 > 0.0) & (sig_k > SIGMA_LHC))[0]
    return [pts_int[idx].astype(int) for idx in cand if H_cutoff(float(sig_k[idx]), eps_H) > 1e-12]

_OH_33 = []
for _p in permutations([0, 1, 2]):
    for _s0 in (-1.0, 1.0):
        for _s1 in (-1.0, 1.0):
            for _s2 in (-1.0, 1.0):
                _R = np.zeros((3, 3), dtype=float)
                _R[0, _p[0]], _R[1, _p[1]], _R[2, _p[2]] = _s0, _s1, _s2
                _OH_33.append(_R)
_LG_R_CACHE = {}

def _lg_rotations(nP):
    key = tuple(int(x) for x in nP)
    if key not in _LG_R_CACHE:
        nv = np.array(key, dtype=float)
        _LG_R_CACHE[key] = [R for R in _OH_33 if np.allclose(R @ nv, nv)]
    return _LG_R_CACHE[key]

def build_FV_matrices(E, nP, L, cA=0.0, cB=0.0, eps_H=0.0, need_F=True, nks_override=None):
    P_vec = (2.0 * np.pi / L) * np.array(nP, dtype=float)
    nks = active_spectators(E, P_vec, L, eps_H=eps_H) if nks_override is None else nks_override
    Nk = len(nks); ks = [(2.0 * np.pi / L) * nk for nk in nks]
    M_mat = np.zeros((20 * Nk, 20 * Nk), dtype=complex)
    F_mat = np.zeros((20 * Nk, 20 * Nk), dtype=complex) if need_F else None
    R_lg = _lg_rotations(nP); F_orbits = {}
    for i in range(Nk):
        t_nk = tuple(int(x) for x in nks[i]); F_sc = None
        for rep, F_rep in F_orbits.items():
            for R in R_lg:
                if tuple(np.rint(R @ np.array(rep)).astype(int)) == t_nk:
                    R4 = np.eye(4, dtype=float); R4[1:, 1:] = P_XZY @ R @ P_XZY.T
                    F_sc = R4 @ F_rep @ R4.T; break
            if F_sc is not None: break
        if F_sc is None:
            F_sc = F_scal_Q_block(E, P_vec, ks[i], L, eps_H=eps_H); F_orbits[t_nk] = F_sc
        Fb = C20_32 @ np.kron(F_sc, np.eye(8, dtype=complex)) @ C20_32.conj().T
        sl = slice(20 * i, 20 * (i + 1))
        M_mat[sl, sl] = K2L_Q_inv_block(E, P_vec, ks[i], eps_H=eps_H) + Fb
        if need_F: F_mat[sl, sl] = Fb
    for i in range(Nk):
        for j in range(i, Nk):
            Gb = G_block_FV(E, P_vec, ks[i], ks[j], L, eps_H=eps_H)
            M_mat[20 * i:20 * (i + 1), 20 * j:20 * (j + 1)] += Gb
            if j != i: M_mat[20 * j:20 * (j + 1), 20 * i:20 * (i + 1)] += Gb.conj().T
    M_mat = 0.5 * (M_mat + M_mat.conj().T)
    if need_F: F_mat = 0.5 * (F_mat + F_mat.conj().T)
    Kdf = np.zeros((20 * Nk, 20 * Nk), dtype=complex)
    if cA != 0.0 or cB != 0.0:
        IQs = [IQ_block_32(E, P_vec, k) for k in ks]; pref = 1.0 / (M_PI**2)
        def K_comb(po, pi):
            res = np.zeros((8, 8), dtype=complex)
            if cA != 0.0: res += cA * K_A_mat(po, pi)
            if cB != 0.0: res += cB * K_B_mat(po, pi)
            return pref * res
        for i in range(Nk):
            for j in range(i, Nk):
                blk = C20_32 @ (IQs[i].conj().T @ K_lab_Q32(K_comb, E, P_vec, ks[i], ks[j]) @ IQs[j]) @ C20_32.conj().T
                Kdf[20 * i:20 * (i + 1), 20 * j:20 * (j + 1)] = blk
                if j != i: Kdf[20 * j:20 * (j + 1), 20 * i:20 * (i + 1)] = blk.conj().T
        Kdf = 0.5 * (Kdf + Kdf.conj().T)
    return M_mat, F_mat, Kdf, nks

def build_FV_F_lmax(E, nP, L, nks, lmax, C_phys, eps_H=0.0, alpha=1.8):
    P_vec = (2.0 * np.pi / L) * np.array(nP, dtype=float)
    Nk = len(nks); dim_k = C_phys.shape[0]; Nlm = (lmax + 1)**2
    ks = [(2.0 * np.pi / L) * nk for nk in nks]
    R_lg = _lg_rotations(nP); F_orbits = {}
    F_mat = np.zeros((dim_k * Nk, dim_k * Nk), dtype=complex)
    for i in range(Nk):
        t_nk = tuple(int(x) for x in nks[i]); F_sc = None
        for rep, F_rep in F_orbits.items():
            for R in R_lg:
                if tuple(np.rint(R @ np.array(rep)).astype(int)) == t_nk:
                    D_full = np.zeros((Nlm, Nlm), dtype=complex); idx = 0
                    for l in range(lmax + 1):
                        D_full[idx:idx + 2 * l + 1, idx:idx + 2 * l + 1] = wigner_D_l_from_R(R, l); idx += 2 * l + 1
                    F_sc = D_full @ F_rep @ D_full.conj().T; break
            if F_sc is not None: break
        if F_sc is None:
            F_sc = F_scal_Q_lmax(E, P_vec, ks[i], L, lmax, eps_H=eps_H, alpha=alpha); F_orbits[t_nk] = F_sc
        F_mat[dim_k * i:dim_k * (i + 1), dim_k * i:dim_k * (i + 1)] = C_phys @ np.kron(F_sc, np.eye(8, dtype=complex)) @ C_phys.conj().T
    return 0.5 * (F_mat + F_mat.conj().T)

def _gen_OhD():
    def su2(ax, ang):
        n = np.asarray(ax, dtype=float) / np.linalg.norm(ax)
        return np.cos(ang / 2.0) * I2 - 1j * np.sin(ang / 2.0) * sdot(n)
    def so3(U):
        R = np.zeros((3, 3), dtype=float)
        for j in range(3):
            M = U @ SIG_CART[j] @ U.conj().T
            for i in range(3): R[i, j] = 0.5 * np.trace(SIG_CART[i] @ M).real
        return R
    g1, g2 = su2([0, 0, 1], np.pi / 2.0), su2([1, 0, 0], np.pi / 2.0)
    elems, q = [I2.copy()], [I2.copy()]
    while q:
        cur = q.pop(0)
        for g in (g1, g2):
            nxt = cur @ g
            if not any(np.max(np.abs(nxt - e)) < 1e-10 for e in elems):
                elems.append(nxt); q.append(nxt)
    out = []
    for U in elems:
        R = np.rint(so3(U)).astype(float); trU = np.trace(U).real
        for par in (+1, -1): out.append((par * R, par, U, trU))
    assert len(out) == 96
    return out

OHD_ELEMS = _gen_OhD()
C4VD_ELEMS = [el for el in OHD_ELEMS if np.allclose(el[0] @ np.array([0.0, 0.0, 1.0]), np.array([0.0, 0.0, 1.0]))]
assert len(C4VD_ELEMS) == 16

def build_irrep_basis(nks, nP, irrep):
    Nk = len(nks); nk_map = {tuple(nk): i for i, nk in enumerate(nks)}
    P_proj = np.zeros((20 * Nk, 20 * Nk), dtype=complex)
    if tuple(nP) == (0, 0, 0):
        grp = OHD_ELEMS; d_I = 4 if irrep.startswith("H") else 2
        def ch_fn(par, trU):
            pf = 1.0 if par == +1 else (1.0 if irrep.endswith("g") else -1.0); b = irrep[:-1]
            if b == "G1": return pf * trU
            if b == "G2": return pf * (-trU if abs(abs(trU) - np.sqrt(2.0)) < 1e-6 else trU)
            return pf * (trU**3 - 2.0 * trU)
    elif tuple(nP) == (0, 0, 1):
        grp = C4VD_ELEMS; d_I = 2
        ch_fn = lambda par, trU: trU if irrep == "G1" else (-trU if abs(abs(trU) - np.sqrt(2.0)) < 1e-6 else trU)
    else:
        raise ValueError(nP)
    G_ord = len(grp)
    for R_full, par, U_su2, trU in grp:
        chi = ch_fn(par, trU)
        if abs(chi) < 1e-14: continue
        R_l1 = P_XZY @ R_full @ P_XZY.T; R_s1 = P_XZY @ (par * R_full) @ P_XZY.T
        U20 = np.zeros((20, 20), dtype=complex); U20[0:2, 0:2] = U_su2
        U20[2:, 2:] = np.kron(np.kron(R_l1, R_s1), U_su2)
        pref = (d_I / G_ord) * chi
        for j, nk in enumerate(nks):
            i = nk_map[tuple(np.rint(R_full @ nk).astype(int))]
            P_proj[20 * i:20 * (i + 1), 20 * j:20 * (j + 1)] += pref * U20
    P_proj = 0.5 * (P_proj + P_proj.conj().T); ev, vec = np.linalg.eigh(P_proj)
    return vec[:, ev > 0.5]

_IRREP_LMAX_CACHE = {}
_IRREP_PER_L_CACHE = {}
def build_irrep_basis_lmax(nks, nP, irrep, lmax):
    nks_key = tuple(tuple(int(x) for x in nk) for nk in nks)
    nP_key = tuple(int(x) for x in nP)
    key = (nks_key, nP_key, irrep, lmax)
    if key in _IRREP_LMAX_CACHE:
        return _IRREP_LMAX_CACHE[key]
    C_p, _, _, slices_l = build_basis_lmax(lmax)
    dim_k = C_p.shape[0]; Nk = len(nks)
    nk_map = {tuple(int(x) for x in nk): i for i, nk in enumerate(nks)}
    if nP_key == (0, 0, 0):
        grp = OHD_ELEMS; d_I = 4 if irrep.startswith("H") else 2
        def ch_fn(par, trU):
            pf = 1.0 if par == +1 else (1.0 if irrep.endswith("g") else -1.0); b = irrep[:-1]
            if b == "G1": return pf * trU
            if b == "G2": return pf * (-trU if abs(abs(trU) - np.sqrt(2.0)) < 1e-6 else trU)
            return pf * (trU**3 - 2.0 * trU)
    elif nP_key == (0, 0, 1):
        grp = C4VD_ELEMS; d_I = 2
        ch_fn = lambda par, trU: trU if irrep == "G1" else (-trU if abs(abs(trU) - np.sqrt(2.0)) < 1e-6 else trU)
    else:
        raise ValueError(nP)
    G_ord = len(grp); cols_list = []
    # Exact O_h^D / C_{4v}^D block-diagonality in pair l: solve small per-l projectors once and reuse across all l_max!
    for l in range(lmax + 1):
        lkey = (nks_key, nP_key, irrep, l)
        if lkey not in _IRREP_PER_L_CACHE:
            st, en = slices_l[l]; dl = en - st
            Pl = np.zeros((dl * Nk, dl * Nk), dtype=complex)
            for R_full, par, U_su2, trU in grp:
                chi = ch_fn(par, trU)
                if abs(chi) < 1e-14: continue
                Dl = wigner_D_l_from_R(R_full, l)
                Ul = np.kron(Dl, U_su2) if l % 2 == 0 else np.kron(np.kron(Dl, wigner_D_l_from_R(par * R_full, 1)), U_su2)
                pref = (d_I / G_ord) * chi
                for j, nk in enumerate(nks):
                    i = nk_map[tuple(np.rint(R_full @ nk).astype(int))]
                    Pl[dl * i:dl * (i + 1), dl * j:dl * (j + 1)] += pref * Ul
            Pl = 0.5 * (Pl + Pl.conj().T); ev, vec = np.linalg.eigh(Pl)
            _IRREP_PER_L_CACHE[lkey] = vec[:, ev > 0.5]
        Bl = _IRREP_PER_L_CACHE[lkey]
        if Bl.shape[1] > 0:
            st, en = slices_l[l]; dl = en - st
            B_emb = np.zeros((dim_k * Nk, Bl.shape[1]), dtype=complex)
            for k_i in range(Nk):
                B_emb[dim_k * k_i + st:dim_k * k_i + en, :] = Bl[dl * k_i:dl * (k_i + 1), :]
            cols_list.append(B_emb)
    B = np.hstack(cols_list) if cols_list else np.zeros((dim_k * Nk, 0), dtype=complex)
    _IRREP_LMAX_CACHE[key] = B
    return B

# ============================================================================
# Infinite-volume J^P partial-wave basis (l <= 1 ladder + general l_max K_df,3)
# ============================================================================
def _build_U_20_to_jlsS():
    T3_dag = T_C2R[1:4, 1:4].conj().T
    info, cols = [], []
    for mS in (0.5, -0.5):
        v = np.zeros(20, dtype=complex); v[0 if mS > 0 else 1] = 1.0
        info.append((0, 0, 0, 0.5, mS)); cols.append(v)
    m_vals, msk_vals = [1, 0, -1], [0.5, -0.5]
    for j in (0, 1, 2):
        for S in ([0.5] if j == 0 else [j - 0.5, j + 0.5]):
            for idx_mS in range(int(round(2 * S + 1))):
                mS = S - idx_mS; v_c = np.zeros((3, 3, 2), dtype=complex)
                for im, mc in enumerate(m_vals):
                    for imu, muc in enumerate(m_vals):
                        muj = mc + muc
                        if abs(muj) > j: continue
                        c1 = cg(1, mc, 1, muc, j, muj)
                        if c1 == 0.0: continue
                        for imk, msk in enumerate(msk_vals):
                            c2 = cg(j, muj, 0.5, msk, S, mS)
                            if c2 != 0.0: v_c[im, imu, imk] += c1 * c2
                v_r = np.einsum("ai,bj,ijk->abk", T3_dag, T3_dag, v_c)
                v = np.zeros(20, dtype=complex)
                for rm in range(3):
                    for rmu in range(3):
                        for imk in range(2): v[2 + 6 * rm + 2 * rmu + imk] = v_r[rm, rmu, imk]
                info.append((j, 1, 1, S, mS)); cols.append(v)
    U = np.column_stack(cols)
    assert np.max(np.abs(U.conj().T @ U - np.eye(20))) < 1e-14
    return info, U

BASIS_INFO, U_REAL_TO_SPH = _build_U_20_to_jlsS()
_BASIS_IDX = {t: i for i, t in enumerate(BASIS_INFO)}
_JP_CACHE = {}

def get_JP_channels(J, P):
    blocks = []
    for (j, l, s, S, _) in BASIS_INFO:
        if (j, l, s, S) not in blocks: blocks.append((j, l, s, S))
    return [(j, l, s, S, L) for (j, l, s, S) in blocks
            for L in range(int(round(abs(J - S))), int(round(J + S)) + 1) if ((-1) ** (l + L)) == P]

def _get_JP_precomp(J, P):
    key = (J, P)
    if key in _JP_CACHE: return _JP_CACHE[key]
    chs = get_JP_channels(J, P); N_ch = len(chs); nM = int(round(2 * J + 1))
    M_list = [J - i for i in range(nM)]
    Phi_k = np.zeros((nM, 20, N_ch), dtype=complex); lm_set, entries = set(), []
    for iM, M in enumerate(M_list):
        for c_idx, (j, l, s, S, L) in enumerate(chs):
            for iS in range(int(round(2 * S + 1))):
                mS = S - iS; mL = int(round(M - mS))
                if abs(mL) > L: continue
                coef = cg(L, mL, S, mS, J, M)
                if coef != 0.0:
                    vec = coef * U_REAL_TO_SPH[:, _BASIS_IDX[(j, l, s, S, mS)]]
                    Phi_k[iM, :, c_idx] += sph_harm_y(L, mL, 0.0, 0.0) * vec
                    lm_set.add((L, mL)); entries.append((iM, (L, mL), c_idx, vec))
    lm_list = sorted(lm_set); lm_idx = {lm: k for k, lm in enumerate(lm_list)}
    T_lm = np.zeros((len(lm_list), nM, 20, N_ch), dtype=complex)
    for iM, lm, c_idx, vec20 in entries: T_lm[lm_idx[lm], iM, :, c_idx] += vec20
    _JP_CACHE[key] = (chs, nM, Phi_k, lm_list, T_lm.reshape(len(lm_list), nM * 20 * N_ch))
    return _JP_CACHE[key]

def eval_Phi_p_fast(J, P, zs):
    chs, nM, Phi_k, lm_list, T_lm_flat = _get_JP_precomp(J, P)
    zs = np.asarray(zs, dtype=float); ths = np.arccos(np.clip(zs, -1.0, 1.0))
    Y_mat = np.empty((len(zs), len(lm_list)), dtype=complex)
    for k, (L, mL) in enumerate(lm_list): Y_mat[:, k] = sph_harm_y(L, mL, ths, 0.0)
    return np.swapaxes((Y_mat @ T_lm_flat).reshape(len(zs), nM, 20, len(chs)), 0, 1), Phi_k

_JP_LMAX_CACHE = {}
def get_JP_precomp_lmax(J, P, lmax):
    key = (J, P, lmax)
    if key in _JP_LMAX_CACHE: return _JP_LMAX_CACHE[key]
    C_p, _, info_sph, slices_l = build_basis_lmax(lmax)
    dim = len(info_sph); sph_idx = {t: i for i, t in enumerate(info_sph)}
    jlsS_info, cols = [], []
    for l in range(lmax + 1):
        s = l % 2; j_vals = [l] if s == 0 else [l - 1, l, l + 1]
        for j in j_vals:
            S_vals = [0.5] if j == 0 else [j - 0.5, j + 0.5]
            for S in S_vals:
                for iS in range(int(round(2 * S + 1))):
                    mS = S - iS; v = np.zeros(dim, dtype=complex)
                    for m in range(l, -l - 1, -1):
                        for mus in ([0] if s == 0 else [1, 0, -1]):
                            muj = m + mus
                            if abs(muj) > j: continue
                            c1 = cg(l, m, s, mus, j, muj)
                            if c1 == 0.0: continue
                            for msk in (0.5, -0.5):
                                if abs(muj + msk - mS) > 1e-9: continue
                                c2 = cg(j, muj, 0.5, msk, S, mS)
                                if c2 != 0.0: v[sph_idx[(l, m, s, mus, msk)]] += c1 * c2
                    jlsS_info.append((j, l, s, S, mS)); cols.append(v)
    U = np.column_stack(cols)
    assert np.max(np.abs(U.conj().T @ U - np.eye(dim))) < 1e-13
    b_idx = {t: i for i, t in enumerate(jlsS_info)}; blocks = []
    for (j, l, s, S, _) in jlsS_info:
        if (j, l, s, S) not in blocks: blocks.append((j, l, s, S))
    chs = [(j, l, s, S, L) for (j, l, s, S) in blocks
           for L in range(int(round(abs(J - S))), int(round(J + S)) + 1) if ((-1)**(l + L)) == P]
    N_ch = len(chs); nM = int(round(2 * J + 1)); M_list = [J - i for i in range(nM)]
    Phi_k = np.zeros((nM, dim, N_ch), dtype=complex); lm_set, entries = set(), []
    for iM, M in enumerate(M_list):
        for c_idx, (j, l, s, S, L) in enumerate(chs):
            for iS in range(int(round(2 * S + 1))):
                mS = S - iS; mL = int(round(M - mS))
                if abs(mL) > L: continue
                coef = cg(L, mL, S, mS, J, M)
                if coef != 0.0:
                    vec = coef * U[:, b_idx[(j, l, s, S, mS)]]
                    Phi_k[iM, :, c_idx] += sph_harm_y(L, mL, 0.0, 0.0) * vec
                    lm_set.add((L, mL)); entries.append((iM, (L, mL), c_idx, vec))
    lm_list = sorted(lm_set); lm_idx = {lm: k for k, lm in enumerate(lm_list)}
    T_lm = np.zeros((len(lm_list), nM, dim, N_ch), dtype=complex)
    for iM, lm, c_idx, vec in entries: T_lm[lm_idx[lm], iM, :, c_idx] += vec
    _JP_LMAX_CACHE[key] = (chs, nM, Phi_k, lm_list, T_lm.reshape(len(lm_list), nM * dim * N_ch), C_p, slices_l)
    return _JP_LMAX_CACHE[key]

def eval_Phi_p_lmax(J, P, lmax, zs):
    chs, nM, Phi_k, lm_list, T_lm_flat, C_p, _ = get_JP_precomp_lmax(J, P, lmax)
    dim = C_p.shape[0]; zs = np.asarray(zs, dtype=float); ths = np.arccos(np.clip(zs, -1.0, 1.0))
    Y_mat = np.empty((len(zs), len(lm_list)), dtype=complex)
    for k, (L, mL) in enumerate(lm_list): Y_mat[:, k] = sph_harm_y(L, mL, ths, 0.0)
    return np.swapaxes((Y_mat @ T_lm_flat).reshape(len(zs), nM, dim, len(chs)), 0, 1), Phi_k

def build_equilateral_antisym_map(E, J, P, lmax, q_form_upto=1):
    """Map unsymmetrized J^P channels to 8-dim lab spinors at equilateral kinematics via cyclic spectator sum."""
    peq = np.sqrt(E**2 / 9.0 - 1.0); om = np.sqrt(peq**2 + 1.0)
    p_eq = [
        np.array([0.0, 0.0, peq]),
        np.array([0.5 * np.sqrt(3.0) * peq, 0.0, -0.5 * peq]),
        np.array([-0.5 * np.sqrt(3.0) * peq, 0.0, -0.5 * peq]),
    ]
    chs, nM, _, lm_list, T_lm_flat, C_p, _ = get_JP_precomp_lmax(J, P, lmax)
    dim = C_p.shape[0]; N_ch = len(chs); Nlm = (lmax + 1)**2
    E_eq = np.zeros((nM, 8, N_ch), dtype=complex)
    for c in range(3):
        k_vec = p_eq[c]; a_vec = p_eq[(c + 1) % 3]
        th_k = np.arccos(np.clip(k_vec[2] / peq, -1.0, 1.0))
        ph_k = np.arctan2(k_vec[1], k_vec[0]) % (2.0 * np.pi)
        Y_k = np.array([sph_harm_y(L, mL, th_k, ph_k) for (L, mL) in lm_list], dtype=complex)
        Phi_c = (Y_k @ T_lm_flat).reshape(nM, dim, N_ch)
        E2 = E - om; Pk = -k_vec; bk = Pk / E2; sig_k = E2**2 - peq**2
        q_star = np.sqrt(sig_k / 4.0 - 1.0)
        a_star = boost_vec(np.array([om, *a_vec]), -bk)[1:]
        a_hat = a_star / np.linalg.norm(a_star)
        th_a = np.arccos(np.clip(a_hat[2], -1.0, 1.0))
        ph_a = np.arctan2(a_hat[1], a_hat[0]) % (2.0 * np.pi)
        Y_a = np.empty(Nlm, dtype=complex); idx = 0
        for l in range(lmax + 1):
            sc = (q_star**l) if l <= q_form_upto else 1.0
            for m in range(l, -l - 1, -1):
                Y_a[idx] = np.sqrt(4.0 * np.pi) * sph_harm_y(l, m, th_a, ph_a) * sc; idx += 1
        DR_a, _ = pointwise_D_ka_pair(E, np.zeros(3), k_vec, a_hat[None, :])
        D_lab = P_CYC[c].T @ DR_a[0]
        YC = np.einsum("l,lsc->sc", Y_a, C_p.conj().T.reshape(Nlm, 8, dim))
        M_8_dim = D_lab @ YC
        for iM in range(nM): E_eq[iM] += M_8_dim @ Phi_c[iM]
    return E_eq, p_eq

def _wigner_D_half_vec(beta_boost, beta_part):
    N = beta_boost.shape[0]
    cx = beta_boost[:, 1] * beta_part[:, 2] - beta_boost[:, 2] * beta_part[:, 1]
    cy = beta_boost[:, 2] * beta_part[:, 0] - beta_boost[:, 0] * beta_part[:, 2]
    cz = beta_boost[:, 0] * beta_part[:, 1] - beta_boost[:, 1] * beta_part[:, 0]
    cnorm = np.sqrt(cx * cx + cy * cy + cz * cz)
    b1_2 = beta_boost[:, 0]**2 + beta_boost[:, 1]**2 + beta_boost[:, 2]**2
    b2_2 = beta_part[:, 0]**2 + beta_part[:, 1]**2 + beta_part[:, 2]**2
    b12 = beta_boost[:, 0] * beta_part[:, 0] + beta_boost[:, 1] * beta_part[:, 1] + beta_boost[:, 2] * beta_part[:, 2]
    g1 = 1.0 / np.sqrt(1.0 - b1_2); g2 = 1.0 / np.sqrt(1.0 - b2_2)
    gp = g1 * g2 * (1.0 + b12)
    cth = np.clip((1.0 + g1 + g2 + gp)**2 / ((1.0 + g1) * (1.0 + g2) * (1.0 + gp)) - 1.0, -1.0, 1.0)
    ch, sh = np.sqrt(0.5 * (1.0 + cth)), np.sqrt(0.5 * (1.0 - cth))
    mask = cnorm > 1e-15; inv_c = np.where(mask, 1.0 / np.where(mask, cnorm, 1.0), 0.0)
    nx, ny, nz = cx * inv_c, cy * inv_c, cz * inv_c
    sh = np.where(mask, sh, 0.0); ch = np.where(mask, ch, 1.0)
    D = np.empty((N, 2, 2), dtype=complex)
    D[:, 0, 0] = ch - 1j * sh * nz; D[:, 1, 1] = ch + 1j * sh * nz
    D[:, 0, 1] = -1j * sh * (nx - 1j * ny); D[:, 1, 0] = -1j * sh * (nx + 1j * ny)
    return D

def _boost_vec_spatial(E4, v3, beta):
    b2 = beta[:, 0]**2 + beta[:, 1]**2 + beta[:, 2]**2
    mask = b2 > 1e-30; res = v3.copy()
    if np.any(mask):
        bm, b2m = beta[mask], b2[mask]; gm = 1.0 / np.sqrt(1.0 - b2m)
        vm = v3[mask]
        bvm = bm[:, 0] * vm[:, 0] + bm[:, 1] * vm[:, 1] + bm[:, 2] * vm[:, 2]
        res[mask] = vm + (((gm - 1.0) * bvm / b2m + gm * E4[mask])[:, None]) * bm
    return res

def G_inf_Q_CM_num_vec(E, p_mag, k_mag, zs, eps_H=0.0, include_wigner=True):
    zs = np.asarray(zs, dtype=float); Nz = len(zs)
    om_p, om_k = np.sqrt(p_mag**2 + 1.0), np.sqrt(k_mag**2 + 1.0)
    Hp, Hk = H_cutoff((E - om_p)**2 - p_mag**2, eps_H), H_cutoff((E - om_k)**2 - k_mag**2, eps_H)
    if Hp == 0.0 or Hk == 0.0: return np.zeros((Nz, 20, 20), dtype=complex)
    st = np.sqrt(np.maximum(0.0, 1.0 - zs**2))
    p_vec = np.zeros((Nz, 3)); p_vec[:, 0], p_vec[:, 2] = p_mag * st, p_mag * zs
    k_vec = np.zeros((Nz, 3)); k_vec[:, 2] = k_mag
    b_vec = -(p_vec + k_vec); om_b = np.sqrt(np.sum(b_vec**2, axis=1) + 1.0)
    bp, bk = -p_vec / (E - om_p), -k_vec / (E - om_k)
    ksp = _boost_vec_spatial(np.full(Nz, om_k), k_vec, -bp)
    psk = _boost_vec_spatial(np.full(Nz, om_p), p_vec, -bk)
    s3 = np.sqrt(3.0)
    Yp = np.column_stack([np.ones(Nz), s3 * ksp[:, 0], s3 * ksp[:, 2], s3 * ksp[:, 1]])
    Yk = np.column_stack([np.ones(Nz), s3 * psk[:, 0], s3 * psk[:, 2], s3 * psk[:, 1]])
    G_scal = (Hp * Hk) * Yp[:, :, None] * Yk[:, None, :]
    if include_wigner:
        Dkp_d = np.conj(np.swapaxes(_wigner_D_half_vec(-bk, p_vec / om_p), 1, 2))
        Dkb_d = np.conj(np.swapaxes(_wigner_D_half_vec(-bk, b_vec / om_b[:, None]), 1, 2))
        Dpk_d = np.conj(np.swapaxes(_wigner_D_half_vec(-bp, k_vec / om_k), 1, 2))
        Dpb_d = np.conj(np.swapaxes(_wigner_D_half_vec(-bp, b_vec / om_b[:, None]), 1, 2))
        Pkp = (Dkp_d[:, :, None, :, None] * Dkb_d[:, None, :, None, :]).reshape(Nz, 4, 4)
        Ppk = (Dpk_d[:, :, None, :, None] * Dpb_d[:, None, :, None, :]).reshape(Nz, 4, 4)
        Dmat_kp = np.zeros((Nz, 8, 8), dtype=complex); Dmat_pk = np.zeros((Nz, 8, 8), dtype=complex)
        Dmat_kp[:, :4, :4] = Dmat_kp[:, 4:, 4:] = Pkp; Dmat_pk[:, :4, :4] = Dmat_pk[:, 4:, 4:] = Ppk
        G_spin = np.matmul(np.matmul(np.conj(np.swapaxes(Dmat_pk, 1, 2)), G_SPIN_LAB), Dmat_kp)
    else:
        G_spin = np.broadcast_to(G_SPIN_LAB, (Nz, 8, 8))
    return np.matmul(np.matmul(C20_32, (G_scal[:, :, None, :, None] * G_spin[:, None, :, None, :]).reshape(Nz, 32, 32)), C20_32.conj().T)

def eval_N_JP_vec(E, J, P, p_mag, k_mag, zs, Phi_p_all, Phi_k_all, eps_H=0.0, include_wigner=True):
    N20 = G_inf_Q_CM_num_vec(E, p_mag, k_mag, zs, eps_H=eps_H, include_wigner=include_wigner)
    nM = Phi_k_all.shape[0]; nh = nM // 2
    tmp = np.matmul(N20[None, :, :, :], Phi_k_all[:nh, None, :, :])
    return (16.0 * np.pi**2 / nM) * np.sum(np.matmul(np.swapaxes(Phi_p_all[:nh].conj(), -1, -2), tmp), axis=0).real

def G_inf_JP_exact(E, J, P, p_mag, k_mag, zs_gl, ws_gl, Phi_p_gl, Phi_k_gl, eps_H=0.0, ieps=0.0, include_wigner=True):
    N_ch = len(_get_JP_precomp(J, P)[0]); om_p, om_k = np.sqrt(p_mag**2 + 1.0), np.sqrt(k_mag**2 + 1.0)
    if H_cutoff((E - om_p)**2 - p_mag**2, eps_H) == 0.0 or H_cutoff((E - om_k)**2 - k_mag**2, eps_H) == 0.0:
        return np.zeros((N_ch, N_ch), dtype=complex)
    A = (E - om_p - om_k)**2 - p_mag**2 - k_mag**2 - 1.0
    if p_mag < 1e-12 or k_mag < 1e-12:
        N_gl = eval_N_JP_vec(E, J, P, p_mag, k_mag, zs_gl, Phi_p_gl, Phi_k_gl, eps_H=eps_H, include_wigner=include_wigner)
        return np.tensordot(ws_gl, N_gl, axes=([0], [0])) / (A + 1j * (0.0 if abs(A) > 1e-3 else ieps))
    two_pk = 2.0 * p_mag * k_mag; z0 = A / two_pk
    N_gl = eval_N_JP_vec(E, J, P, p_mag, k_mag, zs_gl, Phi_p_gl, Phi_k_gl, eps_H=eps_H, include_wigner=include_wigner)
    if abs(z0) >= 1.15:
        return np.tensordot(ws_gl / (-two_pk * (zs_gl - z0)), N_gl, axes=([0], [0]))
    zt_eps = ieps / two_pk; z_sub = float(np.clip(z0, -1.0, 1.0))
    Phi_p_sub, Phi_k_sub = eval_Phi_p_fast(J, P, np.array([z_sub]))
    N_sub = eval_N_JP_vec(E, J, P, p_mag, k_mag, np.array([z_sub]), Phi_p_sub, Phi_k_sub, eps_H=eps_H, include_wigner=include_wigner)[0]
    if zt_eps > 0.0: I0 = np.log((1.0 - z0 - 1j * zt_eps) / (-1.0 - z0 - 1j * zt_eps))
    elif -1.0 < z0 < 1.0: I0 = np.log((1.0 - z0) / (1.0 + z0)) + 1j * np.pi
    elif z0 > 1.0: I0 = np.log((z0 - 1.0) / (z0 + 1.0))
    else: I0 = np.log((1.0 - z0) / (-1.0 - z0))
    I_sub = np.tensordot(ws_gl / (zs_gl - z0 - 1j * zt_eps), N_gl - N_sub[None, :, :], axes=([0], [0]))
    return (-1.0 / two_pk) * (I_sub + I0 * N_sub)

def Im_G_inf_JP_exact(E, J, P, p_mag, k_mag, eps_H=0.0, include_wigner=True):
    chs = _get_JP_precomp(J, P)[0]
    if p_mag < 1e-14 or k_mag < 1e-14: return np.zeros((len(chs), len(chs)), dtype=float)
    om_p, om_k = np.sqrt(p_mag**2 + 1.0), np.sqrt(k_mag**2 + 1.0)
    if H_cutoff((E - om_p)**2 - p_mag**2, eps_H) == 0.0 or H_cutoff((E - om_k)**2 - k_mag**2, eps_H) == 0.0:
        return np.zeros((len(chs), len(chs)), dtype=float)
    two_pk = 2.0 * p_mag * k_mag; z0 = ((E - om_p - om_k)**2 - p_mag**2 - k_mag**2 - 1.0) / two_pk
    if not (-1.0 < z0 < 1.0): return np.zeros((len(chs), len(chs)), dtype=float)
    Phi_p0, Phi_k0 = eval_Phi_p_fast(J, P, np.array([z0]))
    return -(np.pi / two_pk) * eval_N_JP_vec(E, J, P, p_mag, k_mag, np.array([z0]), Phi_p0, Phi_k0, eps_H=eps_H, include_wigner=include_wigner)[0].real

def project_Kdf_JP(E, J, P, p_mag, k_mag, cA, cB, n_gl=4, include_wigner=True):
    chs, nM, Phi_k, _, _ = _get_JP_precomp(J, P)
    zs, ws = np.polynomial.legendre.leggauss(n_gl); Phi_p, _ = eval_Phi_p_fast(J, P, zs); ths = np.arccos(zs)
    P_vec, k_vec = np.zeros(3), np.array([0.0, 0.0, k_mag])
    I_k = IQ_block_32(E, P_vec, k_vec) if include_wigner else np.eye(32); pref = 1.0 / (M_PI**2)
    def K_fn(po, pi):
        res = np.zeros((8, 8), dtype=complex)
        if cA != 0.0: res += cA * K_A_mat(po, pi)
        if cB != 0.0: res += cB * K_B_mat(po, pi)
        return pref * res
    out = np.zeros((len(chs), len(chs)), dtype=complex)
    for iz in range(n_gl):
        p_vec = np.array([p_mag * np.sin(ths[iz]), 0.0, p_mag * zs[iz]])
        K32_lab = K_lab_Q32(K_fn, E, P_vec, p_vec, k_vec)
        K20 = C20_32 @ ((IQ_block_32(E, P_vec, p_vec).conj().T @ K32_lab @ I_k) if include_wigner else K32_lab) @ C20_32.conj().T
        for iM in range(nM): out += ws[iz] * (Phi_p[iM, iz].conj().T @ K20 @ Phi_k[iM])
    return (8.0 * np.pi**2 / nM) * out

def extract_Kdf_rank1_vectors(E, J, P, p_grid, n_gl=4, include_wigner=True):
    chs = _get_JP_precomp(J, P)[0]; p_ref = 0.12
    K_ref = project_Kdf_JP(E, J, P, p_ref, p_ref, 0.0, 1.0, n_gl=n_gl, include_wigner=include_wigner).real
    evals, evecs = np.linalg.eigh(K_ref); lam_ref = evals[-1]
    assert lam_ref > 0 and abs(evals[-2] / lam_ref) < 1e-10
    v_ref = np.sqrt(lam_ref) * evecs[:, -1]
    if v_ref[np.argmax(np.abs(v_ref))] < 0: v_ref = -v_ref
    norm2 = float(np.dot(v_ref, v_ref)); V = np.zeros((len(p_grid), len(chs)), dtype=float)
    for i, p in enumerate(p_grid):
        V[i] = (project_Kdf_JP(E, J, P, float(p), p_ref, 0.0, 1.0, n_gl=n_gl, include_wigner=include_wigner).real @ v_ref) / norm2
    return V

def M2_Q_diag(E, channels, k_mag, mode="full"):
    om_k = np.sqrt(k_mag**2 + 1.0); sig_k = (E - om_k)**2 - k_mag**2
    q2, sq_sig = sig_k / 4.0 - 1.0, np.sqrt(sig_k); res = np.zeros(len(channels), dtype=complex)
    a_nn_inv = 1.0 / (-18.9 * M_N_MEV / HBARC)
    for i, (j, l, s, _, _) in enumerate(channels):
        if l > 1 or (mode in ("1S0_only", "1S0_LO") and l > 0): continue
        qcot = -a_nn_inv if mode == "1S0_LO" else q2l1_cot_delta(j, l, s, q2)
        inv_M2 = ((qcot - 1j * (np.sqrt(q2) ** (2 * l + 1))) if q2 >= 0.0 else (qcot + (q2**l) * np.sqrt(-q2))) / (16.0 * np.pi * sq_sig)
        res[i] = 1.0 / inv_M2
    return res

def tilde_rho_mixed_diag(E, channels, k_mag, eps_H=0.0, q_form_upto=1):
    om_k = np.sqrt(k_mag**2 + 1.0); sig_k = (E - om_k)**2 - k_mag**2
    q2, sq_sig = sig_k / 4.0 - 1.0, np.sqrt(sig_k); res = np.zeros(len(channels), dtype=complex)
    if q2 >= 0.0:
        q = np.sqrt(q2)
        for i, (_, l, _, _, _) in enumerate(channels):
            res[i] = -1j * (q ** ((2 * l + 1) if l <= q_form_upto else 1)) / (16.0 * np.pi * sq_sig)
    else:
        H, kap = H_cutoff(sig_k, eps_H), np.sqrt(-q2)
        for i, (_, l, _, _, _) in enumerate(channels):
            res[i] = (((-1) ** l) * (kap ** ((2 * l + 1) if l <= q_form_upto else 1)) * H) / (16.0 * np.pi * sq_sig)
    return res

def rho_on_Q_diag(E, channels, k_mag):
    om_k = np.sqrt(k_mag**2 + 1.0); sig_k = (E - om_k)**2 - k_mag**2; q2 = sig_k / 4.0 - 1.0
    if q2 <= 0.0: return np.zeros(len(channels), dtype=float)
    q, sq_sig = np.sqrt(q2), np.sqrt(sig_k)
    return np.array([(q ** (2 * l + 1)) / (16.0 * np.pi * sq_sig) for (_, l, _, _, _) in channels])

def build_momentum_grid(E, n_above_low=8, n_above_high=24, n_below=8):
    ks_list, ws_list = [], []
    def add_q(qa, qb, n):
        u, wu = np.polynomial.legendre.leggauss(n)
        qs, wqs = 0.5 * (qb - qa) * u + 0.5 * (qb + qa), 0.5 * (qb - qa) * wu
        oms = (E**2 - 3.0 - 4.0 * qs**2) / (2.0 * E); ks = np.sqrt(np.maximum(0.0, oms**2 - 1.0))
        o = np.argsort(ks); ks_list.append(ks[o]); ws_list.append((wqs * (2.0 * ks * qs / E) / ((2.0 * np.pi)**3))[o])
    def add_k(ka, kb, n):
        u, wu = np.polynomial.legendre.leggauss(n)
        kaps, wkaps = 0.5 * (kb - ka) * u + 0.5 * (kb + ka), 0.5 * (kb - ka) * wu
        oms = (E**2 - 3.0 + 4.0 * kaps**2) / (2.0 * E); ks = np.sqrt(np.maximum(0.0, oms**2 - 1.0))
        ks_list.append(ks); ws_list.append(wkaps * (2.0 * ks * kaps / E) / ((2.0 * np.pi)**3))
    if E > 3.0:
        q_max = np.sqrt(((E - 1.0)**2 - 4.0) / 4.0); q_vs = min(0.035, 0.5 * q_max)
        add_q(q_vs, q_max, n_above_high); add_q(0.0, q_vs, n_above_low)
        idx_thr = sum(len(a) for a in ks_list); kap_min = 0.0
    else:
        idx_thr = 0; kap_min = np.sqrt(max(0.0, 1.0 - ((E - 1.0)**2) / 4.0))
    kap_max = 0.5 * M_PI
    if kap_min < 0.02 and n_below >= 8:
        add_k(kap_min, 0.025, n_below // 2); add_k(0.025, kap_max, n_below - n_below // 2)
    else:
        add_k(kap_min, kap_max, n_below)
    return np.concatenate(ks_list), np.concatenate(ws_list), idx_thr

def _cheb_nodes(a, b, n):
    j = np.arange(n)
    return np.sort(0.5 * (b - a) * np.cos((2 * j + 1) * np.pi / (2 * n)) + 0.5 * (b + a))

def _cheb_interp_mat(x_nodes, x_eval, a, b):
    t_n = (2.0 * x_nodes - (a + b)) / (b - a); t_e = (2.0 * x_eval - (a + b)) / (b - a)
    return np.linalg.solve(np.polynomial.chebyshev.chebvander(t_n, len(x_nodes) - 1).T,
                           np.polynomial.chebyshev.chebvander(t_e, len(x_nodes) - 1).T).T

def solve_inteq_JP(E, J, P, eps_H=0.0, ieps=2e-4, n_above_low=8, n_above_high=24,
                   n_below=8, n_gl_z=10, include_wigner=True, m2_mode="full", compute_kdf=True):
    chs = _get_JP_precomp(J, P)[0]; N_ch = len(chs)
    ks, w_meas, idx_thr = build_momentum_grid(E, n_above_low, n_above_high, n_below)
    Nk, Ntot = len(ks), len(ks) * N_ch; zs_gl, ws_gl = np.polynomial.legendre.leggauss(n_gl_z)
    Phi_p_gl, Phi_k_gl = eval_Phi_p_fast(J, P, zs_gl); G_mat = np.zeros((Ntot, Ntot), dtype=complex)
    for i in range(Nk):
        for j in range(i, Nk):
            blk = G_inf_JP_exact(E, J, P, ks[i], ks[j], zs_gl, ws_gl, Phi_p_gl, Phi_k_gl, eps_H=eps_H, ieps=ieps, include_wigner=include_wigner)
            G_mat[i * N_ch:(i + 1) * N_ch, j * N_ch:(j + 1) * N_ch] = blk
            if j != i: G_mat[j * N_ch:(j + 1) * N_ch, i * N_ch:(i + 1) * N_ch] = blk.T
    M2_vec = np.concatenate([M2_Q_diag(E, chs, float(k), mode=m2_mode) for k in ks])
    trho_vec = np.concatenate([tilde_rho_mixed_diag(E, chs, float(k), eps_H=eps_H, q_form_upto=1) for k in ks])
    rho_on_vec = np.concatenate([rho_on_Q_diag(E, chs, float(k)) for k in ks])
    W_vec = np.repeat(w_meas, N_ch)
    D_mat = np.linalg.solve(np.eye(Ntot, dtype=complex) + (M2_vec[:, None] * G_mat) * W_vec[None, :],
                            -(M2_vec[:, None] * G_mat) * M2_vec[None, :])
    Sigma, W_dress, v_vec = None, None, None
    if compute_kdf and ((J == 0.5 and P == -1) or (J == 1.5 and P == -1)):
        v_vec = extract_Kdf_rank1_vectors(E, J, P, ks, n_gl=4, include_wigner=include_wigner).reshape(Ntot)
        trho_v = trho_vec * v_vec
        W_dress = (1.0 / 3.0 - M2_vec * trho_vec) * v_vec - D_mat @ (W_vec * trho_v)
        Sigma = np.dot(W_vec * trho_v, W_dress)
    return {"E": E, "J": J, "P": P, "channels": chs, "N_ch": N_ch, "ks": ks, "idx_thr": idx_thr,
            "G_mat": G_mat, "D_mat": D_mat, "M2_vec": M2_vec, "trho_vec": trho_vec,
            "rho_on_vec": rho_on_vec, "W_vec": W_vec, "v_vec": v_vec, "W_dress": W_dress, "Sigma": Sigma,
            "zs_gl": zs_gl, "ws_gl": ws_gl, "Phi_p_gl": Phi_p_gl, "Phi_k_gl": Phi_k_gl,
            "eps_H": eps_H, "ieps": ieps, "include_wigner": include_wigner, "m2_mode": m2_mode}

def solve_inteq_multi_JP(E, jp_list, eps_H=0.0, ieps=2e-4, n_above_low=8, n_above_high=24,
                         n_below=8, n_gl_z=10, include_wigner=True, m2_mode="full"):
    ks, w_meas, idx_thr = build_momentum_grid(E, n_above_low, n_above_high, n_below)
    Nk = len(ks); zs_gl, ws_gl = np.polynomial.legendre.leggauss(n_gl_z); meta = {}
    for J, P, name in jp_list:
        chs = _get_JP_precomp(J, P)[0]; N_ch = len(chs); Ntot = Nk * N_ch
        Phi_p_gl, Phi_k_gl = eval_Phi_p_fast(J, P, zs_gl)
        meta[name] = (J, P, chs, N_ch, Ntot, Phi_p_gl, Phi_k_gl, np.zeros((Ntot, Ntot), dtype=complex))
    oms = np.sqrt(ks**2 + 1.0); Hs = np.array([H_cutoff((E - om)**2 - k**2, eps_H) for k, om in zip(ks, oms)])
    for i in range(Nk):
        if Hs[i] == 0.0: continue
        for j in range(i, Nk):
            if Hs[j] == 0.0: continue
            p_m, k_m = float(ks[i]), float(ks[j]); A = (E - oms[i] - oms[j])**2 - p_m**2 - k_m**2 - 1.0
            N20_gl = G_inf_Q_CM_num_vec(E, p_m, k_m, zs_gl, eps_H=eps_H, include_wigner=include_wigner)
            if p_m < 1e-12 or k_m < 1e-12:
                denom = A + 1j * (0.0 if abs(A) > 1e-3 else ieps)
                for name, (J, P, chs, N_ch, Ntot, Phi_p_gl, Phi_k_gl, G_mat) in meta.items():
                    nM = Phi_k_gl.shape[0]; nh = nM // 2
                    N_gl = (16.0 * np.pi**2 / nM) * np.sum(np.matmul(np.swapaxes(Phi_p_gl[:nh].conj(), -1, -2),
                           np.matmul(N20_gl[None, :, :, :], Phi_k_gl[:nh, None, :, :])), axis=0).real
                    blk = np.tensordot(ws_gl, N_gl, axes=([0], [0])) / denom
                    G_mat[i * N_ch:(i + 1) * N_ch, j * N_ch:(j + 1) * N_ch] = blk
                    if j != i: G_mat[j * N_ch:(j + 1) * N_ch, i * N_ch:(i + 1) * N_ch] = blk.T
                continue
            two_pk = 2.0 * p_m * k_m; z0 = A / two_pk
            if abs(z0) >= 1.15:
                w_eff = ws_gl / (-two_pk * (zs_gl - z0))
                for name, (J, P, chs, N_ch, Ntot, Phi_p_gl, Phi_k_gl, G_mat) in meta.items():
                    nM = Phi_k_gl.shape[0]; nh = nM // 2
                    N_gl = (16.0 * np.pi**2 / nM) * np.sum(np.matmul(np.swapaxes(Phi_p_gl[:nh].conj(), -1, -2),
                           np.matmul(N20_gl[None, :, :, :], Phi_k_gl[:nh, None, :, :])), axis=0).real
                    blk = np.tensordot(w_eff, N_gl, axes=([0], [0]))
                    G_mat[i * N_ch:(i + 1) * N_ch, j * N_ch:(j + 1) * N_ch] = blk
                    if j != i: G_mat[j * N_ch:(j + 1) * N_ch, i * N_ch:(i + 1) * N_ch] = blk.T
            else:
                zt_eps = ieps / two_pk; z_sub = float(np.clip(z0, -1.0, 1.0))
                N20_sub = G_inf_Q_CM_num_vec(E, p_m, k_m, np.array([z_sub]), eps_H=eps_H, include_wigner=include_wigner)
                if zt_eps > 0.0: I0 = np.log((1.0 - z0 - 1j * zt_eps) / (-1.0 - z0 - 1j * zt_eps))
                elif -1.0 < z0 < 1.0: I0 = np.log((1.0 - z0) / (1.0 + z0)) + 1j * np.pi
                elif z0 > 1.0: I0 = np.log((z0 - 1.0) / (z0 + 1.0))
                else: I0 = np.log((1.0 - z0) / (-1.0 - z0))
                w_sub = ws_gl / (zs_gl - z0 - 1j * zt_eps)
                for name, (J, P, chs, N_ch, Ntot, Phi_p_gl, Phi_k_gl, G_mat) in meta.items():
                    nM = Phi_k_gl.shape[0]; nh = nM // 2
                    N_gl = (16.0 * np.pi**2 / nM) * np.sum(np.matmul(np.swapaxes(Phi_p_gl[:nh].conj(), -1, -2),
                           np.matmul(N20_gl[None, :, :, :], Phi_k_gl[:nh, None, :, :])), axis=0).real
                    Phi_ps, Phi_ks = eval_Phi_p_fast(J, P, np.array([z_sub]))
                    N_sub = ((16.0 * np.pi**2 / nM) * np.sum(np.matmul(np.swapaxes(Phi_ps[:nh].conj(), -1, -2),
                             np.matmul(N20_sub[None, :, :, :], Phi_ks[:nh, None, :, :])), axis=0).real)[0]
                    blk = (-1.0 / two_pk) * (np.tensordot(w_sub, N_gl - N_sub[None, :, :], axes=([0], [0])) + I0 * N_sub)
                    G_mat[i * N_ch:(i + 1) * N_ch, j * N_ch:(j + 1) * N_ch] = blk
                    if j != i: G_mat[j * N_ch:(j + 1) * N_ch, i * N_ch:(i + 1) * N_ch] = blk.T
    sols = {}
    for name, (J, P, chs, N_ch, Ntot, Phi_p_gl, Phi_k_gl, G_mat) in meta.items():
        M2_vec = np.concatenate([M2_Q_diag(E, chs, float(k), mode=m2_mode) for k in ks])
        trho_vec = np.concatenate([tilde_rho_mixed_diag(E, chs, float(k), eps_H=eps_H, q_form_upto=1) for k in ks])
        rho_on_vec = np.concatenate([rho_on_Q_diag(E, chs, float(k)) for k in ks])
        W_vec = np.repeat(w_meas, N_ch)
        D_mat = np.linalg.solve(np.eye(Ntot, dtype=complex) + (M2_vec[:, None] * G_mat) * W_vec[None, :],
                                -(M2_vec[:, None] * G_mat) * M2_vec[None, :])
        Sigma, W_dress, v_vec = None, None, None
        if name in ("1/2-", "3/2-"):
            v_vec = extract_Kdf_rank1_vectors(E, J, P, ks, n_gl=4, include_wigner=include_wigner).reshape(Ntot)
            trho_v = trho_vec * v_vec
            W_dress = (1.0 / 3.0 - M2_vec * trho_vec) * v_vec - D_mat @ (W_vec * trho_v)
            Sigma = np.dot(W_vec * trho_v, W_dress)
        sols[name] = {"E": E, "J": J, "P": P, "channels": chs, "N_ch": N_ch, "ks": ks, "idx_thr": idx_thr,
                      "G_mat": G_mat, "D_mat": D_mat, "M2_vec": M2_vec, "trho_vec": trho_vec,
                      "rho_on_vec": rho_on_vec, "W_vec": W_vec, "v_vec": v_vec, "W_dress": W_dress, "Sigma": Sigma,
                      "zs_gl": zs_gl, "ws_gl": ws_gl, "Phi_p_gl": Phi_p_gl, "Phi_k_gl": Phi_k_gl,
                      "eps_H": eps_H, "ieps": ieps, "include_wigner": include_wigner, "m2_mode": m2_mode}
    return sols

def interpolate_equilateral(sol, p_ext):
    E, J, P, chs, N_ch = sol["E"], sol["J"], sol["P"], sol["channels"], sol["N_ch"]
    ks, W_vec = sol["ks"], sol["W_vec"]; Nk, Ntot = len(ks), len(ks) * N_ch
    Gp_grid = np.zeros((N_ch, Ntot), dtype=complex)
    for j in range(Nk):
        Gp_grid[:, j * N_ch:(j + 1) * N_ch] = G_inf_JP_exact(
            E, J, P, p_ext, float(ks[j]), sol["zs_gl"], sol["ws_gl"], sol["Phi_p_gl"], sol["Phi_k_gl"],
            eps_H=sol["eps_H"], ieps=sol["ieps"], include_wigner=sol["include_wigner"])
    Gpp = G_inf_JP_exact(E, J, P, p_ext, p_ext, sol["zs_gl"], sol["ws_gl"], sol["Phi_p_gl"], sol["Phi_k_gl"],
                         eps_H=sol["eps_H"], ieps=sol["ieps"], include_wigner=sol["include_wigner"])
    M2_p = M2_Q_diag(E, chs, p_ext, mode=sol["m2_mode"])
    D_grid_p = -((sol["M2_vec"][:, None] * Gp_grid.T) + sol["D_mat"] @ (W_vec[:, None] * Gp_grid.T)) * M2_p[None, :]
    D_pp = -(M2_p[:, None] * Gpp) * M2_p[None, :] - M2_p[:, None] * (Gp_grid @ (W_vec[:, None] * D_grid_p))
    W_p = None
    if sol["v_vec"] is not None:
        vp = extract_Kdf_rank1_vectors(E, J, P, [p_ext], n_gl=4, include_wigner=sol["include_wigner"])[0]
        trho_p = tilde_rho_mixed_diag(E, chs, p_ext, eps_H=sol["eps_H"], q_form_upto=1)
        W_p = (1.0 / 3.0 - M2_p * trho_p) * vp - D_grid_p.T @ (W_vec * sol["trho_vec"] * sol["v_vec"])
    return D_pp, W_p, D_grid_p

def solve_nonseparable_lmax_at_E(E, lmax_max=5, lmax_evals=(5,), n_above_low=6, n_above_high=18, n_below=6,
                                 n_cheb=8, n_gl_z=6, leb_order=50, m_pi=M_PI, eps_H=0.0, ieps=2e-4,
                                 covariant=False, zero_subthr_trho=False, jp_subset=None, sols_cache=None, K_ch_cache=None):
    """Solve non-separable RFT T-equation up to pair lmax_max using mixed-scaling exact pointwise Wigner rotations."""
    peq = np.sqrt(E**2 / 9.0 - 1.0)
    all_jp = [(0.5, -1, "1/2-"), (1.5, -1, "3/2-"), (0.5, +1, "1/2+"), (1.5, +1, "3/2+")]
    jp_list = [t for t in all_jp if (jp_subset is None or t[2] in jp_subset)]
    sols = ({nm: sols_cache[nm] for _, _, nm in jp_list} if sols_cache is not None
            else solve_inteq_multi_JP(E, jp_list, eps_H=eps_H, ieps=ieps,
                                      n_above_low=n_above_low, n_above_high=n_above_high,
                                      n_below=n_below, n_gl_z=10))
    ks = sols[jp_list[0][2]]["ks"]; Nk = len(ks); k_max = float(np.max(ks))
    k_ch = _cheb_nodes(0.0, k_max, n_cheb)
    P_fine = _cheb_interp_mat(k_ch, np.append(ks, peq), 0.0, k_max)
    Pg, Pe = P_fine[:Nk, :], P_fine[Nk, :]
    if K_ch_cache is not None:
        K_ch = {nm: K_ch_cache[nm] for _, _, nm in jp_list}
        chs_map = {nm: get_JP_precomp_lmax(J, P, lmax_max)[0] for J, P, nm in jp_list}
    else:
        zs_z, ws_z = np.polynomial.legendre.leggauss(n_gl_z); ths_z = np.arccos(zs_z)
        pts, wts = lebedev_rule(leb_order); P_vec = np.zeros(3)
        C_p, _, _, _ = build_basis_lmax(lmax_max)
        Phi_data = {nm: (*eval_Phi_p_lmax(J, P, lmax_max, zs_z), get_JP_precomp_lmax(J, P, lmax_max)[0])
                    for J, P, nm in jp_list}
        chs_map = {nm: Phi_data[nm][2] for _, _, nm in jp_list}
        k_prep = [prep_spectator_fused(E, P_vec, np.array([0.0, 0.0, float(k)]), pts, wts, lmax_max, C_p, q_form_upto=1, covariant=covariant)
                  for k in k_ch]
        p_prep = [[prep_spectator_fused(E, P_vec, np.array([float(k) * np.sin(th), 0.0, float(k) * z]), pts, wts, lmax_max, C_p, q_form_upto=1, covariant=covariant)
                   for th, z in zip(ths_z, zs_z)] for k in k_ch]
        # Exact rank reduction: k = k*zhat selects m_L=0 -> m_S=M>0 (<=41 nonzero dimer rows instead of 416 cols!)
        row_norm = np.zeros(C_p.shape[0])
        for _, _, nm in jp_list:
            Phi_k_z = Phi_data[nm][1]
            for iM in range(Phi_k_z.shape[0] // 2):
                row_norm += np.sum(np.abs(Phi_k_z[iM])**2, axis=1)
        nz_rows = np.where(row_norm > 1e-28)[0]
        Rk_nz = [np.ascontiguousarray(k_prep[j][2][:, nz_rows]) for j in range(n_cheb)]
        Phi_k_nz = {nm: [Phi_data[nm][1][iM][nz_rows, :] for iM in range(Phi_data[nm][1].shape[0] // 2)]
                    for _, _, nm in jp_list}
        L_phi_stack, meta_h = [], []
        for iz in range(n_gl_z):
            blocks = []; cur = 0
            for _, _, nm in jp_list:
                nM = Phi_data[nm][1].shape[0]; N_ch = len(Phi_data[nm][2])
                for iM in range(nM // 2):
                    blocks.append(Phi_data[nm][0][iM, iz].conj().T)
                    if iz == 0: meta_h.append((nm, iM, cur, cur + N_ch, 16.0 * np.pi**2 / nM))
                    cur += N_ch
            L_phi_stack.append(np.vstack(blocks))
        op_keys = ("c1_full", "c3_full", "D2_full", "F2_full")
        K_ch = {nm: {op: np.zeros((n_cheb, n_cheb, len(Phi_data[nm][2]), len(Phi_data[nm][2])), dtype=complex)
                     for op in op_keys} for _, _, nm in jp_list}
        for i in range(n_cheb):
            for j in range(i, n_cheb):
                Rk = Rk_nz[j]
                for iz in range(n_gl_z):
                    K2d = eval_K_all_ops_2d(p_prep[i][iz][0], k_prep[j][0], m_pi=m_pi,
                                            Eo_pts=p_prep[i][iz][3], Ei_pts=k_prep[j][3])
                    Lp_dim = p_prep[i][iz][1]; wz = ws_z[iz]; Lphi = L_phi_stack[iz]
                    for op in op_keys:
                        LK = Lphi @ (Lp_dim @ _mat_apply(K2d[op], Rk))
                        for nm, iM, st, en, fac in meta_h:
                            K_ch[nm][op][i, j] += (fac * wz) * (LK[st:en] @ Phi_k_nz[nm][iM]).real
                if j != i:
                    for _, _, nm in jp_list:
                        for op in op_keys: K_ch[nm][op][j, i] = K_ch[nm][op][i, j].T
        for _, _, nm in jp_list:
            K_ch[nm]["c1c3_full"] = K_ch[nm]["c1_full"] + K_ch[nm]["c3_full"]

    cA_c1 = 4.0 * G_A**2 * C1_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4)
    D2_ref = 1.0 / (5.0 * F_PI_MEV**4)
    cB_D2 = (5.0 / (32.0 * np.pi)) * G_A**2 * (M_N_MEV**5) * ((m_pi * M_N_MEV)**3) * D2_ref / (F_PI_MEV**4)
    cB_F2 = (23.0 / (32.0 * np.pi)) * G_A**2 * (M_N_MEV**5) * ((m_pi * M_N_MEV)**3) * D2_ref / (F_PI_MEV**4)

    out_all = {}
    for J, P, nm in jp_list:
        sol = sols[nm]; chs_all = chs_map[nm]; chs_1 = sol["channels"]; N_A = len(chs_1)
        D_pp_A, W_r1, D_grid_p_A = interpolate_equilateral(sol, peq)
        D_p_grid_A = D_grid_p_A.T; M2_p_A = M2_Q_diag(E, chs_1, peq)
        E_eq_all, _ = build_equilateral_antisym_map(E, J, P, lmax_max, q_form_upto=1)
        D_eq_A = sum(E_eq_all[iM, :, :N_A] @ D_pp_A @ E_eq_all[iM, :, :N_A].conj().T for iM in range(E_eq_all.shape[0]))
        norm_D_eq = np.linalg.norm(D_eq_A)

        # Truncated exact rank-1 amplitudes (live strictly in l <= 1!)
        trunc_d = {}
        if nm in ("1/2-", "3/2-"):
            if zero_subthr_trho:
                trho_A = sol["trho_vec"].copy(); trho_A[sol["idx_thr"] * N_A:] = 0.0
                W_trho_A = sol["W_vec"] * trho_A; v_v = sol["v_vec"]
                W_dr = (1.0 / 3.0 - sol["M2_vec"] * trho_A) * v_v - sol["D_mat"] @ (W_trho_A * v_v)
                Sig = np.dot(W_trho_A * v_v, W_dr)
                vp = extract_Kdf_rank1_vectors(E, J, P, [peq], n_gl=4)[0]
                trho_pA = tilde_rho_mixed_diag(E, chs_1, peq, eps_H=eps_H, q_form_upto=1)
                Wp_use = (1.0 / 3.0 - M2_p_A * trho_pA) * vp - D_p_grid_A @ (W_trho_A * v_v)
            else:
                Sig, Wp_use = sol["Sigma"], W_r1
            for tname, cval in [("c1_trunc", 3.0 * cA_c1 if nm == "1/2-" else 0.0),
                                ("D2_trunc", cB_D2), ("F2_trunc", cB_F2)]:
                if cval != 0.0:
                    Mtr = cval * np.outer(Wp_use, Wp_use) / (1.0 + cval * Sig)
                    Atr = sum(E_eq_all[iM, :, :N_A] @ Mtr @ E_eq_all[iM, :, :N_A].conj().T for iM in range(E_eq_all.shape[0]))
                    trunc_d[tname] = (Mtr[0, 0], 100.0 * abs(Mtr[0, 0]) / abs(D_pp_A[0, 0]), Atr, 100.0 * np.linalg.norm(Atr) / norm_D_eq)
                else:
                    trunc_d[tname] = (0.0, 0.0, np.zeros((8, 8), dtype=complex), 0.0)
        else:
            for tname in ("c1_trunc", "D2_trunc", "F2_trunc"):
                trunc_d[tname] = (0.0, 0.0, np.zeros((8, 8), dtype=complex), 0.0)

        P_A = np.kron(Pg, np.eye(N_A))
        by_lm = {}
        for lm in lmax_evals:
            c_idx = [idx for idx, c in enumerate(chs_all) if c[1] <= lm]
            chs_lm = [chs_all[idx] for idx in c_idx]; N_ch = len(chs_lm); N_c = n_cheb * N_ch
            A_idx = np.concatenate([np.arange(i * N_ch, i * N_ch + N_A) for i in range(Nk)])
            A_c_idx = np.concatenate([np.arange(i * N_ch, i * N_ch + N_A) for i in range(n_cheb)])
            trho_v = np.concatenate([tilde_rho_mixed_diag(E, chs_lm, float(k), eps_H=eps_H, q_form_upto=1) for k in ks])
            if zero_subthr_trho: trho_v[sol["idx_thr"] * N_ch:] = 0.0
            W_trho = np.repeat(sol["W_vec"][::N_A], N_ch) * trho_v
            # Exact Chebyshev-space Woodbury reduction (identical to full Ntot solve to ~1e-15!)
            S_ch = np.zeros((n_cheb, N_ch, n_cheb, N_ch), dtype=complex)
            S_diag = (1.0 / 3.0) * np.einsum("qi,qc,qj->ijc", Pg, W_trho.reshape(Nk, N_ch), Pg)
            idx_c = np.arange(N_ch)
            S_ch[:, idx_c, :, idx_c] = S_diag.transpose(2, 0, 1)
            S_ch = S_ch.reshape(N_c, N_c)
            L_A_corr = -np.diag(sol["M2_vec"] * trho_v[A_idx]) - sol["D_mat"] * W_trho[A_idx][None, :]
            S_ch[np.ix_(A_c_idx, A_c_idx)] += P_A.T @ ((W_trho[A_idx][:, None] * L_A_corr) @ P_A)
            trho_p = tilde_rho_mixed_diag(E, chs_lm, peq, eps_H=eps_H, q_form_upto=1)
            c_p = np.full(N_ch, 1.0 / 3.0, dtype=complex); c_p[:N_A] -= M2_p_A * trho_p[:N_A]
            V_L = c_p[:, None] * np.kron(Pe[None, :], np.eye(N_ch))
            V_L[:N_A, A_c_idx] -= (D_p_grid_A * W_trho[A_idx][None, :]) @ P_A
            V_R = np.kron(Pe[:, None], np.eye(N_ch)) * c_p[None, :]
            V_R[A_c_idx, :N_A] -= P_A.T @ (W_trho[A_idx][:, None] * D_grid_p_A)
            E_eq_lm = E_eq_all[:, :, c_idx]
            d_lm = {"N_ch": N_ch}
            for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full"):
                K_c = K_ch[nm][op][:, :, c_idx, :][:, :, :, c_idx].transpose(0, 2, 1, 3).reshape(N_c, N_c)
                T_c = np.linalg.solve(np.eye(N_c, dtype=complex) + K_c @ S_ch, K_c)
                Mdf_pp = V_L @ (T_c @ V_R)
                A_eq = sum(E_eq_lm[iM] @ Mdf_pp @ E_eq_lm[iM].conj().T for iM in range(E_eq_lm.shape[0]))
                d_lm[op] = (Mdf_pp[0, 0], 100.0 * abs(Mdf_pp[0, 0]) / abs(D_pp_A[0, 0]),
                            A_eq, 100.0 * np.linalg.norm(A_eq) / norm_D_eq)
            by_lm[lm] = d_lm
        out_all[nm] = {"D00": D_pp_A[0, 0], "norm_D_eq": norm_D_eq, "sol": sol, "W_r1": W_r1,
                       "K_ch": K_ch[nm], "trunc": trunc_d, "by_lm": by_lm}
    return out_all

# ============================================================================
# MODULE 1: Irreducible 3NF Matching + Static Operator-Norm Convergence Audit
# ============================================================================
def run_module_1():
    print("=" * 80)
    print("MODULE 1: TREE-LEVEL IRREDUCIBLE 3NF MATCHING & OPERATOR CONVERGENCE AUDIT")
    print("=" * 80)
    rng = np.random.default_rng(2026)
    def rand_cm():
        k1, k2 = rng.normal(size=3) * 0.1, rng.normal(size=3) * 0.1
        return [k1, k2, -(k1 + k2)]

    def girlanda_V(idx, qo, qi):
        ks = [qi[c] - qo[c] for c in range(3)]
        Qs = [qi[c] + qo[c] for c in range(3)]
        M = np.zeros((8, 8), dtype=complex)
        for i, j, k in permutations([0, 1, 2]):
            ki, kj, Qi, Qj = ks[i], ks[j], Qs[i], Qs[j]
            if idx in (1, 2): M += -np.dot(ki, ki) * np.eye(8)
            elif idx in (3, 4): M += -np.dot(ki, ki) * sig_dot_sig(i, j)
            elif idx in (5, 6): M += -(3.0 * op_on({i: sdot(ki), j: sdot(ki)}) - np.dot(ki, ki) * sig_dot_sig(i, j))
            elif idx in (7, 8):
                v = np.cross(ki, Qi - Qj)
                M += -(1j / 4.0) * (op_on({i: sdot(v)}) + op_on({j: sdot(v)}))
            elif idx in (9, 10): M += -op_on({i: sdot(ki), j: sdot(kj)})
            elif idx in (11, 12, 13): M += -op_on({i: sdot(kj), j: sdot(ki)})
        return M

    exp_E = {1: (0, 2), 2: (0, 2), 3: (0, 0), 4: (0, 0), 5: (0, 0), 6: (0, 0),
             7: (1, -1), 8: (1, -1), 9: (-1, 0), 10: (-1, 0), 11: (1, -2), 12: (1, -2), 13: (1, -2)}
    sA, sB, sG = [], [], {i: [] for i in range(1, 14)}
    for _ in range(6):
        po, pi = rand_cm(), rand_cm()
        sA.append(K_A_mat(po, pi).ravel()); sB.append(K_B_mat(po, pi).ravel())
        for idx in range(1, 14):
            sG[idx].append(antisym_matrix_3n(lambda qo, qi, k=idx: girlanda_V(k, qo, qi), po, pi).ravel())
    Design = np.column_stack([np.concatenate(sA), np.concatenate(sB)])
    max_gkv = 0.0
    for idx in range(1, 14):
        y = np.concatenate(sG[idx]); coef = np.linalg.lstsq(Design, y, rcond=None)[0]
        max_gkv = max(max_gkv, abs(coef[0] - exp_E[idx][0]), abs(coef[1] - exp_E[idx][1]),
                      np.max(np.abs(Design @ coef - y)) / max(1.0, np.max(np.abs(y))))
    assert max_gkv < 1e-13

    po0, pi0 = rand_cm(), rand_cm()
    D1 = np.column_stack([K_A_mat(po0, pi0).ravel(), K_B_mat(po0, pi0).ravel()])
    V_c1_op = lambda qo, qi: sum(op_on({i: sdot(qo[i] - qi[i]), j: sdot(qo[j] - qi[j])}) for i, j, _ in permutations([0, 1, 2]))
    V_D2_O0 = lambda qo, qi: sum(_PS0_MAT[(i, j)] for i, j, _ in permutations([0, 1, 2]))
    V_D2_O2 = lambda qo, qi: sum(_PS0_MAT[(i, j)] * np.dot(qo[k] - qi[k], qo[k] - qi[k]) for i, j, k in permutations([0, 1, 2]))
    cc1 = np.linalg.lstsq(D1, antisym_matrix_3n(V_c1_op, po0, pi0).ravel(), rcond=None)[0]
    cD2 = np.linalg.lstsq(D1, antisym_matrix_3n(V_D2_O2, po0, pi0).ravel(), rcond=None)[0]
    err_pauli = np.max(np.abs(antisym_matrix_3n(V_D2_O0, po0, pi0)))
    assert abs(cc1[0] - 1.0) < 1e-13 and abs(cc1[1]) < 1e-13 and abs(cD2[0]) < 1e-13 and abs(cD2[1] + 2.0) < 1e-13 and err_pauli < 1e-14

    u_chk = 0.05
    ED_u = -(4 * u_chk**5 * (7 + 3 * u_chk**2) * np.arctan(u_chk) + 2 * (3 + 7 * u_chk**2) * np.log(1 + u_chk**2)
             - u_chk**2 * (6 + 11 * u_chk**2 + 23 * u_chk**4)) / (8960.0 * np.pi**5)
    assert abs((ED_u / u_chk**8) / (-1.0 / (1536.0 * np.pi**5)) - 1.0) < 1e-3

    cA_c1 = 4.0 * G_A**2 * C1_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4)
    D2_ref = 1.0 / (5.0 * F_PI_MEV**4)
    cB_D2 = (5.0 / (32.0 * np.pi)) * G_A**2 * (M_N_MEV**5) * (M_PI_PHYS_MEV**3) * D2_ref / (F_PI_MEV**4)
    cB_F2 = (23.0 / (32.0 * np.pi)) * G_A**2 * (M_N_MEV**5) * (M_PI_PHYS_MEV**3) * D2_ref / (F_PI_MEV**4)
    print(f"  Girlanda et al. (1102.4799) E_1..E_13 exact integer map max err = {max_gkv:.2e}")
    print("    alpha_H = (E7+E8)-(E9+E10)+(E11+E12+E13), beta_H = 2(E1+E2)-(E7+E8)-2(E11+E12+E13)")
    print(f"  N2LO c1 (irreducible 3NF part only, confirming #8481): c_A^(c1) = {cA_c1:+.1f}, c_B^(c1) = 0")
    print(f"  N3LO D2/F2 (irreducible 3NF part only; Pauli O(p^0)={err_pauli:.1e}; Eq.28 u^8 exact=-1/(1536 pi^5)):")
    print(f"    |c_B^(D2)| = {cB_D2:.1f}, |c_B^(F2)| = {cB_F2:.1f} at |D2|,|F2| = 1/(5 f_pi^4) (c_A = 0)")
    print("  NOTE: Matches irreducible tree-level 3NF part ONLY; full K_df,3 receives dominant")
    print("        iterated 2N subtraction residuals (c_B ~ 10^5-10^9, 1-loop c_A ~ 10^6; see #8481).")

    print("\n  --- Static Tree-Level Operator-Norm Convergence Audit (M_pi = 139.57 MeV) ---")
    print(f"  {'E*/M_N':>7s} {'T(MeV)':>7s} {'p_eq/Mpi':>8s} {'k_thr/Mpi':>9s} | {'c1 err':>7s} {'c1+c3 err':>9s} {'D2 err':>7s} {'F2 err':>7s} | {'|c3|/|c1|':>9s}")
    rng_op = np.random.default_rng(42)
    def sample_cm(E_mn, ns=40):
        E = E_mn * M_N_MEV; om_max = (E**2 - 3 * M_N_MEV**2) / (2 * E)
        k_thr = np.sqrt(max(0.0, om_max**2 - M_N_MEV**2)); cfgs = []
        for _ in range(ns):
            km = rng_op.uniform(0.05, 0.95) * k_thr
            v = rng_op.normal(size=3); v /= np.linalg.norm(v); kv = km * v
            omk = np.sqrt(km**2 + M_N_MEV**2); E2 = E - omk; sig = E2**2 - km**2
            qs = np.sqrt(max(0.0, sig / 4.0 - M_N_MEV**2))
            u2 = rng_op.normal(size=3); u2 /= np.linalg.norm(u2); ast = qs * u2
            beta = -kv / E2; b2 = np.dot(beta, beta); gam = 1.0 / np.sqrt(1.0 - b2); oma = np.sqrt(sig) / 2.0
            def b3(w): return w if b2 < 1e-20 else w + ((gam - 1.0) * np.dot(beta, w) / b2 + gam * oma) * beta
            cfgs.append([kv, b3(ast), b3(-ast)])
        return cfgs

    def eval_op_static(po, pi, kind):
        qs = [po[c] - pi[c] for c in range(3)]; M = np.zeros((8, 8), dtype=complex); m2 = M_PI_PHYS_MEV**2
        for i, j, k in permutations([0, 1, 2]):
            if kind == "c1_f":
                M += (-G_A**2 * C1_MEV_INV * m2 / (2 * F_PI_MEV**4)) * op_on({i: sdot(qs[i]), j: sdot(qs[j])}) / ((np.dot(qs[i], qs[i]) + m2) * (np.dot(qs[j], qs[j]) + m2))
            elif kind == "c1_t":
                M += (-G_A**2 * C1_MEV_INV / (2 * F_PI_MEV**4 * m2)) * op_on({i: sdot(qs[i]), j: sdot(qs[j])})
            elif kind == "c3_f":
                M += (G_A**2 * C3_MEV_INV / (4 * F_PI_MEV**4)) * np.dot(qs[i], qs[j]) * op_on({i: sdot(qs[i]), j: sdot(qs[j])}) / ((np.dot(qs[i], qs[i]) + m2) * (np.dot(qs[j], qs[j]) + m2))
            elif kind in ("D2_f", "D2_t", "F2_f", "F2_t"):
                b = np.dot(qs[k], qs[k]) / (4.0 * m2)
                if kind == "D2_t": f = 1.0 + (5.0 / 9.0) * b
                elif kind == "F2_t": f = 1.0 + (23.0 / 15.0) * b
                else:
                    sb = np.sqrt(b)
                    Iv = (1.0 + (5.0 / 9.0) * b) if b < 1e-10 else (2.0 / 3.0) * (1.0 + (0.5 / sb + sb) * np.arctan(sb))
                    f = Iv if kind == "D2_f" else (3.0 / 5.0) * ((1.0 + 2.0 * b) * Iv + 2.0 / 3.0)
                M += _PS0_MAT[(i, j)] * f
        return M

    c1_err_308 = 0.0
    for E_mn in (3.0005, 3.001, 3.005, 3.010, 3.030, 3.050, 3.080, 3.110, 3.140):
        T = (E_mn - 3.0) * M_N_MEV
        peq_mp = np.sqrt(E_mn**2 / 9.0 - 1.0) * M_N_MEV / M_PI_PHYS_MEV
        kthr_mp = np.sqrt(((E_mn**2 - 3.0) / (2 * E_mn))**2 - 1.0) * M_N_MEV / M_PI_PHYS_MEV
        ci, co = sample_cm(E_mn, 40), sample_cm(E_mn, 40)
        acc = {k: 0.0 for k in ("dc1", "nc1", "dc13", "nc13", "nc3", "dD2", "nD2", "dF2", "nF2")}
        for po, pi in zip(co, ci):
            c1f = antisym_matrix_3n(lambda a, b: eval_op_static(a, b, "c1_f"), po, pi)
            c1t = antisym_matrix_3n(lambda a, b: eval_op_static(a, b, "c1_t"), po, pi)
            c3f = antisym_matrix_3n(lambda a, b: eval_op_static(a, b, "c3_f"), po, pi)
            D2f = antisym_matrix_3n(lambda a, b: eval_op_static(a, b, "D2_f"), po, pi)
            D2t = antisym_matrix_3n(lambda a, b: eval_op_static(a, b, "D2_t"), po, pi)
            F2f = antisym_matrix_3n(lambda a, b: eval_op_static(a, b, "F2_f"), po, pi)
            F2t = antisym_matrix_3n(lambda a, b: eval_op_static(a, b, "F2_t"), po, pi)
            acc["dc1"] += np.linalg.norm(c1t - c1f)**2; acc["nc1"] += np.linalg.norm(c1f)**2
            acc["dc13"] += np.linalg.norm(c1t - (c1f + c3f))**2; acc["nc13"] += np.linalg.norm(c1f + c3f)**2
            acc["nc3"] += np.linalg.norm(c3f)**2
            acc["dD2"] += np.linalg.norm(D2t - D2f)**2; acc["nD2"] += np.linalg.norm(D2f)**2
            acc["dF2"] += np.linalg.norm(F2t - F2f)**2; acc["nF2"] += np.linalg.norm(F2f)**2
        ec1 = np.sqrt(acc["dc1"] / acc["nc1"]); ec13 = np.sqrt(acc["dc13"] / acc["nc13"])
        eD2 = np.sqrt(acc["dD2"] / acc["nD2"]); eF2 = np.sqrt(acc["dF2"] / acc["nF2"])
        r31 = np.sqrt(acc["nc3"] / acc["nc1"])
        if E_mn == 3.080: c1_err_308 = ec1
        print(f"  {E_mn:7.4f} {T:7.2f} {peq_mp:8.3f} {kthr_mp:9.3f} | {ec1:7.3f} {ec13:9.3f} {eD2:7.3f} {eF2:7.3f} | {r31:9.2f}")
    assert 15.0 < c1_err_308 < 23.0
    return cA_c1, cB_D2, cB_F2

# ============================================================================
# MODULE 2: Independent Confirmation of #11266 (1/L^3 & PT) & 2512.24508v2
# ============================================================================
def run_module_2():
    print("\n" + "=" * 80)
    print("MODULE 2: INDEPENDENT CONFIRMATION OF #11266 (1/L^3 & PT) & 2512.24508v2")
    print("=" * 80)
    F_a1 = F_scal_Q_block(3.09, np.zeros(3), np.array([0.0, 0.0, 2 * np.pi / 20.0]), 20.0, alpha=1.0)
    F_a2 = F_scal_Q_block(3.09, np.zeros(3), np.array([0.0, 0.0, 2 * np.pi / 20.0]), 20.0, alpha=2.5)
    assert np.max(np.abs(F_a1 - F_a2)) < 1e-12

    def root_min_ev(nP, L, a, b):
        ea = np.linalg.eigvalsh(build_FV_matrices(a, nP, L, need_F=False)[0])
        eb = np.linalg.eigvalsh(build_FV_matrices(b, nP, L, need_F=False)[0])
        idx = min(int(np.sum(ea < 0)), int(np.sum(eb < 0)))
        return brentq(lambda E: np.linalg.eigvalsh(build_FV_matrices(E, nP, L, need_F=False)[0])[idx], a, b, xtol=1e-10)
    E0_p1 = root_min_ev([0, 0, 1], 20.0, 3.0427, 3.0435)
    E0_hu1 = root_min_ev([0, 0, 0], 20.0, 3.0825, 3.0840)
    E0_hu2 = root_min_ev([0, 0, 0], 20.0, 3.0842, 3.0858)
    E0_g1u = root_min_ev([0, 0, 0], 20.0, 3.0908, 3.0920)
    assert abs(E0_p1 - 3.0430) < 1e-4 and abs(E0_g1u - 3.0914) < 1e-4
    print(f"  2512.24508v2 Table 16 (n_P=001, G_1): E0 = {E0_p1:.6f} M_N (pub: 3.0430)")
    print(f"  2512.24508v2 Table 15 (n_P=000): H_u = {E0_hu1:.6f}, {E0_hu2:.6f}; G_1u = {E0_g1u:.6f} (pub: 3.0834, 3.0848, 3.0914)")

    print("\n  --- Independent Confirmation of #11266: Missing 1/L^3 Factor (L = 20, 40, 80 PT) ---")
    for L_val in (20.0, 40.0, 80.0):
        P_v = np.array([0.0, 0.0, 2.0 * np.pi / L_val]); omP = np.sqrt(np.dot(P_v, P_v) + 1.0); Ef = 2.0 + omP
        KA0 = K_A_mat([P_v, np.zeros(3), np.zeros(3)], [P_v, np.zeros(3), np.zeros(3)])[1, 1].real
        dE_PT = -(100.0 * KA0 / (M_PI**2)) / (8.0 * omP * (L_val**6))
        _, Fp, Kdf0, _ = build_FV_matrices(Ef + 1e-8, [0, 0, 1], L_val, cA=100.0, need_F=True)
        _, Fm, _, _ = build_FV_matrices(Ef - 1e-8, [0, 0, 1], L_val, need_F=True)
        dE_ex = -np.max(np.linalg.eigvals(Kdf0 @ ((1e-8 / 2.0) * ((Fp - Fm) / 3.0) / (L_val**3))).real)
        ratio = dE_ex / dE_PT
        assert abs(ratio - 1.0) < 3.0 / (L_val**2)
        print(f"    M_N L={L_val:4.1f}: QC3(exact 1/L^3)/PT = {ratio:.6f} | QC3(no 1/L^3)/PT = {ratio * L_val**3:.1f} (== L^3 = {L_val**3:.0f})")

    def shift_fig5(cA, scale_L3, E_lo, E_hi):
        def f_det(E):
            M, F, Kdf, _ = build_FV_matrices(E, [0, 0, 1], 20.0, cA=cA, need_F=True)
            F3 = scale_L3 * (F / 3.0 - F @ np.linalg.solve(M, F))
            evs = np.linalg.eigvals(np.eye(M.shape[0]) + Kdf @ F3).real
            return float(evs[np.argmax(np.abs(evs - 1.0))])
        return 1e3 * (brentq(f_det, E_lo, E_hi, xtol=1e-9) - E0_p1)
    sh_no_p, sh_no_m = shift_fig5(+55.0, 1.0, 3.0385, 3.0415), shift_fig5(-55.0, 1.0, 3.0432, 3.0445)
    sh_ex_p, sh_ex_m = shift_fig5(+55.0, 1.0 / 8000.0, E0_p1 - 1e-4, E0_p1 - 1e-8), shift_fig5(-55.0, 1.0 / 8000.0, E0_p1 + 1e-8, E0_p1 + 1e-4)
    assert abs(sh_no_p + 3.7105) < 1e-2 and abs(sh_no_m - 0.7027) < 1e-2 and abs(sh_ex_p) < 1e-3
    print(f"  2512.24508v2 Fig. 5 (c_A=+-55, M_N L=20): without 1/L^3 = {sh_no_p:+.4f}, {sh_no_m:+.4f}; exact 1/L^3 = {sh_ex_p:+.6f}, {sh_ex_m:+.6f}")

    print("\n  --- Independent Confirmation of #11266: Antiunitary PT Proof of F_1 = F_2 ---")
    T20 = np.zeros((20, 20), dtype=complex); m_isy = -1j * SY; T20[0:2, 0:2] = m_isy
    for blk in range(9): T20[2 + 2 * blk:4 + 2 * blk, 2 + 2 * blk:4 + 2 * blk] = -m_isy
    assert np.max(np.abs(T20 @ T20 + np.eye(20))) < 1e-15
    for label, nP, Ev, n_mir in [("n_P=(1,1,1) [C_{3v}^D]", [1, 1, 1], 3.120, [1, -1, 0]),
                                 ("n_P=(0,1,2) [C_s^D]",    [0, 1, 2], 3.130, [1, 0, 0])]:
        M_m, F_m, Kdf, nks = build_FV_matrices(Ev, nP, 20.0, cA=10000.0, cB=-5000.0, need_F=True)
        Nk = len(nks); T_full = np.kron(np.eye(Nk), T20)
        nh = np.array(n_mir, dtype=float) / np.linalg.norm(n_mir)
        R_c = np.eye(3) - 2.0 * np.outer(nh, nh); R_l1 = P_XZY @ R_c @ P_XZY.T
        Dh = -1j * sdot(nh); U20 = np.zeros((20, 20), dtype=complex)
        U20[0:2, 0:2] = Dh; U20[2:, 2:] = np.kron(np.kron(R_l1, -R_l1), Dh)
        nk_map = {tuple(nk): i for i, nk in enumerate(nks)}; U_s = np.zeros((20 * Nk, 20 * Nk), dtype=complex)
        for j, nk in enumerate(nks):
            i = nk_map[tuple(np.rint(R_c @ nk).astype(int))]
            U_s[20 * i:20 * (i + 1), 20 * j:20 * (j + 1)] = U20
        err_TM = np.max(np.abs(T_full @ M_m.conj() @ T_full.conj().T - M_m)) / np.max(np.abs(M_m))
        err_TK = np.max(np.abs(T_full @ Kdf.conj() @ T_full.conj().T - Kdf)) / np.max(np.abs(Kdf))
        Pp, Pm = 0.5 * (np.eye(20 * Nk) - 1j * U_s), 0.5 * (np.eye(20 * Nk) + 1j * U_s)
        err_sw = np.max(np.abs(T_full @ Pp.conj() @ T_full.conj().T - Pm))
        wp, vp = np.linalg.eigh(Pp); wm, vm = np.linalg.eigh(Pm)
        Bp, Bm = vp[:, wp > 0.5], vm[:, wm > 0.5]
        F3 = (F_m / 3.0 - F_m @ np.linalg.solve(M_m, F_m)) / 8000.0
        Hf = 0.5 * (np.linalg.inv(F3) + Kdf + (np.linalg.inv(F3) + Kdf).conj().T)
        ev_p, ev_m = np.linalg.eigvalsh(Bp.conj().T @ Hf @ Bp), np.linalg.eigvalsh(Bm.conj().T @ Hf @ Bm)
        err_sp = np.max(np.abs(ev_p - ev_m)) / np.max(np.abs(ev_p))
        assert err_TM < 1e-14 and err_TK < 1e-14 and err_sw < 1e-14 and err_sp < 1e-13
        print(f"    {label} (dim={20 * Nk}): [Theta,M]={err_TM:.2e}, [Theta,Kdf]={err_TK:.2e}, swap={err_sw:.1e}, |spec(F1)-spec(F2)|={err_sp:.2e}")

# ============================================================================
# MODULE 3: Pair Partial-Wave Convergence Audit & Free-Shell Benchmark
# ============================================================================
def _build_shell24_irrep(irrep):
    e_axes = [np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0]), np.array([0.0, 0.0, 1.0])]
    P_proj = np.zeros((24, 24), dtype=complex); d_I = 4 if irrep.startswith("H") else 2
    def ch(par, trU):
        pf = 1.0 if par == 1 else (1.0 if irrep.endswith("g") else -1.0); b = irrep[:-1]
        if b == "G1": return pf * trU
        if b == "G2": return pf * (-trU if abs(abs(trU) - np.sqrt(2.0)) < 1e-6 else trU)
        return pf * (trU**3 - 2.0 * trU)
    for Rf, par, U, trU in OHD_ELEMS:
        c = ch(par, trU)
        if abs(c) < 1e-14: continue
        U8 = np.kron(np.kron(U, U), U); Rep = np.zeros((24, 24), dtype=complex)
        for a in range(3):
            v = Rf @ e_axes[a]; b = int(np.argmax(np.abs(v)))
            Rep[8 * b:8 * (b + 1), 8 * a:8 * (a + 1)] = U8 if v[b] > 0 else (-P_SWAP12 @ U8)
        P_proj += (d_I / 96.0) * c * Rep
    ev, vec = np.linalg.eigh(0.5 * (P_proj + P_proj.conj().T))
    return vec[:, ev > 0.5]

def run_module_3():
    print("\n" + "=" * 80)
    print("MODULE 3: PAIR PARTIAL-WAVE AUDIT, FREE-SHELL BENCHMARK & EXACT BORN CHECK")
    print("=" * 80)

    # 3a. Exact reproduction of reviewer's free-shell {0, +-2pi/L} benchmark at M_pi L = 3 (M_pi = 1 units)
    print("\n  --- 3a. Free-Shell {0, +-2pi/L} Static c1+c3 Benchmark (M_pi L = 3, M_pi = 1 units) ---")
    q0 = 2.0 * np.pi / 3.0; e_axes = [np.array([1., 0., 0.]), np.array([0., 1., 0.]), np.array([0., 0., 1.])]
    irreps = ["G1g", "Hg", "G1u", "G2u", "Hu"]
    B_ir = {ir: _build_shell24_irrep(ir) for ir in irreps}
    assert sum(B.shape[1] for B in B_ir.values()) == 24

    def eval_V_raw_pt(po, pi, c1=-0.81, c3=-3.20):
        C = np.zeros((6, 3, 9), dtype=complex)
        for ip, perm in enumerate(_PERM_LIST):
            qs = po - pi[perm]; q2 = np.sum(qs * qs, axis=1); invp = 1.0 / (q2 + 1.0)
            for ik, (i, j, k) in enumerate(_PAIRS):
                qi, qj = qs[i], qs[j]
                C[ip, ik] = (2.0 * invp[i] * invp[j] * (-4.0 * c1 + 2.0 * c3 * np.dot(qi, qj))) * np.outer(qi, qj).ravel()
        return (C.ravel() @ _BASIS_SIG_FLAT).reshape(8, 8)

    M_ex = np.zeros((24, 24), dtype=complex)
    for a in range(3):
        pa = np.array([np.zeros(3), q0 * e_axes[a], -q0 * e_axes[a]])
        for b in range(3):
            pb = np.array([np.zeros(3), q0 * e_axes[b], -q0 * e_axes[b]])
            M_ex[8 * a:8 * (a + 1), 8 * b:8 * (b + 1)] = eval_V_raw_pt(pa, pb)

    # Use GL(10,20) = 200 pts on just 5 unique O_h pairs (symmetric to <2e-4 at l=8 AND 10x faster than 28 pairs!)
    LMAX_SH = 8
    pts_s, wts_s = s2_quad(10, 20)
    def _real_Y_mat(u_pts, lmax):
        Yc = _eval_cY_vec(u_pts, lmax); cols, ls = [], []
        idx_r = 0; sq2 = np.sqrt(2.0)
        for l in range(lmax + 1):
            blk = Yc[:, idx_r:idx_r + 2 * l + 1]; idx_r += 2 * l + 1
            cols.append(blk[:, l].real); ls.append(l)
            for m in range(1, l + 1):
                ym = blk[:, l - m]
                cols.append(sq2 * ym.real); ls.append(l)
                cols.append(sq2 * ym.imag); ls.append(l)
        return np.column_stack(cols), np.array(ls)
    Y_s, l_col = _real_Y_mat(pts_s, LMAX_SH); Nlm_s = Y_s.shape[1]
    WL_r = np.ascontiguousarray((wts_s[:, None] * Y_s).T)
    WR_r = np.ascontiguousarray(wts_s[:, None] * Y_s)

    spec_list = [np.zeros(3)] + [s * q0 * e for e in e_axes for s in (+1.0, -1.0)]
    spec_keys = [tuple(np.rint(kv / q0).astype(int)) for kv in spec_list]
    spec_map = {k: idx for idx, k in enumerate(spec_keys)}
    # Align the single-axis canonical pair along +z (index 5) so s2_quad azimuthal symmetry matches the axis!
    CANON_PAIRS = [(0, 0), (0, 5), (5, 5), (5, 6), (5, 1)]  # (0,0), (0,+z), (+z,+z), (+z,-z), (+z,+x)
    pair_oh_map = {}
    for so in range(7):
        for si in range(7):
            vo, vi = np.array(spec_keys[so], dtype=float), np.array(spec_keys[si], dtype=float)
            found = None
            for Rf, _, U, _ in OHD_ELEMS:
                ko = spec_map[tuple(np.rint(Rf.T @ vo).astype(int))]
                ki = spec_map[tuple(np.rint(Rf.T @ vi).astype(int))]
                if (ko, ki) in CANON_PAIRS:
                    found = ((ko, ki), False, Rf.T, np.kron(np.kron(U, U), U)); break
                if (ki, ko) in CANON_PAIRS:
                    found = ((ki, ko), True, Rf.T, np.kron(np.kron(U, U), U)); break
            assert found is not None
            pair_oh_map[(so, si)] = found

    def build_spec_grids(rel=False):
        grids = []; M_Nu = 1.0 / M_PI; Ef_u = M_Nu + 2.0 * np.sqrt(M_Nu**2 + q0**2)
        for kv in spec_list:
            p = np.zeros((len(pts_s), 3, 3))
            if not rel:
                qm = q0 if np.linalg.norm(kv) < 1e-10 else 0.5 * q0
                p[:, 0, :] = kv[None, :]; p[:, 1, :] = -0.5 * kv[None, :] + qm * pts_s; p[:, 2, :] = -0.5 * kv[None, :] - qm * pts_s
            else:
                omk = np.sqrt(np.dot(kv, kv) + M_Nu**2); Pk = -kv; E2k = Ef_u - omk; sigk = E2k**2 - np.dot(Pk, Pk)
                qm = np.sqrt(sigk / 4.0 - M_Nu**2); gk = E2k / np.sqrt(sigk); n2 = float(np.linalg.norm(Pk))
                Mk = np.eye(3) if n2 < 1e-14 else np.eye(3) + (gk - 1.0) * np.outer(Pk / n2, Pk / n2)
                ash = (Mk @ (qm * pts_s).T).T
                p[:, 0, :] = kv[None, :]; p[:, 1, :] = 0.5 * Pk[None, :] + ash; p[:, 2, :] = 0.5 * Pk[None, :] - ash
            grids.append(p)
        return grids

    def Klm_shell_pair(po_g, pi_g, c1=-0.81, c3=-3.20):
        No, Ni = len(po_g), len(pi_g); C_lm = np.empty((6, 3, 9, Nlm_s * Nlm_s), dtype=float)
        Q = po_g[:, None, :, None, :] - pi_g[None, :, None, :, :]
        Q2 = Q[..., 0] * Q[..., 0] + Q[..., 1] * Q[..., 1] + Q[..., 2] * Q[..., 2]
        W = Q / (Q2 + 1.0)[..., None]
        for ip, perm in enumerate(_PERM_LIST):
            for ik, (i, j, k) in enumerate(_PAIRS):
                pi, pj = perm[i], perm[j]
                wi, wj = W[:, :, i, pi, :], W[:, :, j, pj, :]
                qi, qj = Q[:, :, i, pi, :], Q[:, :, j, pj, :]
                qdot = qi[..., 0] * qj[..., 0] + qi[..., 1] * qj[..., 1] + qi[..., 2] * qj[..., 2]
                A_mat = (2.0 * (-4.0 * c1 + 2.0 * c3 * qdot)[:, :, None, None] * (wi[:, :, :, None] * wj[:, :, None, :])).reshape(No, Ni * 9)
                Tr = (WL_r @ A_mat).reshape(Nlm_s, Ni, 9).transpose(0, 2, 1).reshape(Nlm_s * 9, Ni)
                C_lm[ip, ik] = (Tr @ WR_r).reshape(Nlm_s, 9, Nlm_s).transpose(1, 0, 2).reshape(9, Nlm_s * Nlm_s)
        Mt = C_lm.reshape(162, Nlm_s * Nlm_s)
        return (_BASIS_SIG_RE_T.dot(Mt) + 1j * _BASIS_SIG_IM_T.dot(Mt)).T.reshape(Nlm_s, Nlm_s, 8, 8)

    dir_vecs = np.array([s * e for e in e_axes for s in (+1.0, -1.0)])
    Y_dir_mat, _ = _real_Y_mat(dir_vecs, LMAX_SH)
    Y_dir_map = {tuple(np.rint(dir_vecs[i]).astype(int)): Y_dir_mat[i] for i in range(6)}

    def ir_eigs(M):
        out = []
        for ir in irreps:
            B = B_ir[ir]; d = 4 if ir.startswith("H") else 2
            ev = np.linalg.eigvalsh(0.5 * (B.conj().T @ M @ B + (B.conj().T @ M @ B).conj().T))
            for k in range(len(ev) // d): out.append((f"{ir}{k + 1}", float(np.mean(ev[k * d:(k + 1) * d]))))
        return out

    def project_shell_from_Klm(K_canon, lmax):
        mask = l_col <= lmax; Mp = np.zeros((24, 24), dtype=complex)
        for a in range(3):
            for b in range(3):
                bs = np.zeros((8, 8), dtype=complex)
                for co in range(3):
                    so = 0 if co == 0 else (1 + 2 * a + (co - 1)); do_v = (+1 if co == 0 else -1) * e_axes[a]
                    for ci in range(3):
                        si = 0 if ci == 0 else (1 + 2 * b + (ci - 1)); di_v = (+1 if ci == 0 else -1) * e_axes[b]
                        cpair, is_tr, Rt, U8 = pair_oh_map[(so, si)]
                        Yo = Y_dir_map[tuple(np.rint(Rt @ do_v).astype(int))][mask]
                        Yi = Y_dir_map[tuple(np.rint(Rt @ di_v).astype(int))][mask]
                        Ksub = K_canon[cpair][np.ix_(mask, mask)]
                        if not is_tr:
                            Kv_r = np.einsum("m,n,mnpq->pq", Yo, Yi, Ksub)
                        else:
                            Kv_r = np.einsum("m,n,nmpq->pq", Yo, Yi, Ksub.conj()).T
                        Kv = U8 @ Kv_r @ U8.conj().T
                        bs += P_CYC[co].T @ Kv @ P_CYC[ci]
                Mp[8 * a:8 * (a + 1), 8 * b:8 * (b + 1)] = bs / 9.0
        return ir_eigs(Mp)

    ex_list = ir_eigs(M_ex)
    # Run NR kinematics (exact match to reviewer static benchmark!) + verify l=1 & l=8 relativistic M_pi/M_N = 0.15
    s_grids_nr = build_spec_grids(rel=False)
    K_canon_nr = {cp: Klm_shell_pair(s_grids_nr[cp[0]], s_grids_nr[cp[1]]) for cp in CANON_PAIRS}
    print("  lmax | " + " ".join(f"{lbl:>8s}" for lbl, _ in ex_list) + " | max_rel_err")
    err_l1, err_l8 = 0.0, 0.0
    nr_l1, nr_l8 = None, None
    for lmax in range(1, LMAX_SH + 1):
        pr_list = project_shell_from_Klm(K_canon_nr, lmax)
        merr = max(abs(p - e) / abs(e) for (_, p), (_, e) in zip(pr_list, ex_list))
        if lmax == 1:
            err_l1 = merr; nr_l1 = pr_list; d_l1 = dict(pr_list); d_ex = dict(ex_list)
            assert abs(d_ex["G2u1"] + 10.0069) < 0.01 and abs(d_l1["G2u1"] + 14.345) < 0.05
            assert abs(d_ex["Hu2"] + 10.0258) < 0.01 and abs(d_l1["Hu2"] + 5.645) < 0.05
            assert abs(d_ex["Hg1"] - 6.9576) < 0.01 and abs(d_l1["Hg1"] - 1.579) < 0.05
        if lmax == 8: err_l8 = merr; nr_l8 = pr_list
        print(f"  {lmax:4d} | " + " ".join(f"{v:+8.3f}" for _, v in pr_list) + f" | {merr:10.2e}")
    print("  EXCT | " + " ".join(f"{v:+8.3f}" for _, v in ex_list) + " |   0.00e+00")
    s_grids_rel = build_spec_grids(rel=True)
    K_canon_rel = {cp: Klm_shell_pair(s_grids_rel[cp[0]], s_grids_rel[cp[1]]) for cp in CANON_PAIRS}
    rel_l1, rel_l8 = project_shell_from_Klm(K_canon_rel, 1), project_shell_from_Klm(K_canon_rel, 8)
    diff_rel_1 = max(abs(r - n) / abs(e) for (_, r), (_, n), (_, e) in zip(rel_l1, nr_l1, ex_list))
    diff_rel_8 = max(abs(r - n) / abs(e) for (_, r), (_, n), (_, e) in zip(rel_l8, nr_l8, ex_list))
    print(f"  Relativistic (M_pi/M_N=0.15) vs NR shell check: max rel diff = {diff_rel_1:.2e} (l=1), {diff_rel_8:.2e} (l=8)")
    assert err_l1 > 0.70 and err_l8 < 0.012 and diff_rel_1 < 0.01 and diff_rel_8 < 1e-3

    # 3b. Exact S^2 x S^2 Parseval L^2 pair-wave truncation audit at E* = 3.08, 3.14 M_N
    print("\n  --- 3b. Exact S^2 x S^2 Parseval L^2 Truncation Error sqrt(1 - ||K_{l<=lmax}||^2 / ||K_exact||^2) ---")
    pts_p, wts_p = s2_quad(8, 16)  # 128 pts, exact up to l=7
    C_p6, C_f6, _, slices6 = build_basis_lmax(6)
    for Ev in (3.08, 3.14):
        peq = np.sqrt(Ev**2 / 9.0 - 1.0); kv = np.array([0.0, 0.0, peq])
        pk = prep_spectator_fused(Ev, np.zeros(3), kv, pts_p, wts_p, 6, C_p6, q_form_upto=-1)
        tot_sq = {op: 0.0 for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full")}
        l_sq = {op: np.zeros(7) for op in tot_sq}
        zs_a, ws_a = np.polynomial.legendre.leggauss(4)
        w2 = wts_p[:, None] * wts_p[None, :]
        for z, wz in zip(zs_a, ws_a):
            th = np.arccos(z); pv = np.array([peq * np.sin(th), 0.0, peq * z])
            pp = prep_spectator_fused(Ev, np.zeros(3), pv, pts_p, wts_p, 6, C_p6, q_form_upto=-1)
            K2d = eval_K_all_ops_2d(pp[0], pk[0]); K2d["c1c3_full"] = K2d["c1_full"] + K2d["c3_full"]
            for op in tot_sq:
                Kraw = K2d[op].reshape(len(pts_p), 8, len(pts_p), 8)
                tot_sq[op] += 0.5 * wz * float(np.sum(w2 * np.sum(np.abs(Kraw)**2, axis=(1, 3))))
                Kpr = pp[1] @ _mat_apply(K2d[op], pk[2])
                for lm in range(1, 7):
                    d = slices6[lm][1]; l_sq[op][lm] += 0.5 * wz * float(np.sum(np.abs(Kpr[:d, :d])**2))
        print(f"  E* = {Ev:.2f} M_N (p_eq/M_pi = {peq / M_PI:.2f}):")
        print(f"    {'lmax':>4s} | " + " ".join(f"{op:>10s}" for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full")))
        for lm in range(1, 7):
            errs = [np.sqrt(max(0.0, 1.0 - l_sq[op][lm] / tot_sq[op])) for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full")]
            print(f"    {lm:4d} | " + " ".join(f"{100 * e:9.2f}%" for e in errs))
            if Ev == 3.08 and lm == 1: assert errs[0] > 0.40 and errs[3] < 0.06
            if Ev == 3.08 and lm == 6: assert errs[0] < 0.03 and errs[4] < 1e-3

    # 3c. Quadratic rank-1 theorem, exact pointwise Wigner validation, & exact l_max=inf SO(3) Born convergence
    print("\n  --- 3c. Quadratic Rank-1 Theorem, Pointwise Wigner Check & Exact l_max=inf Born Check ---")
    E_b, pv, kv = 3.08, 0.12, 0.18
    KA12, KB12 = project_Kdf_JP(E_b, 0.5, -1, pv, kv, 1.0, 0.0, n_gl=6), project_Kdf_JP(E_b, 0.5, -1, pv, kv, 0.0, 1.0, n_gl=6)
    resid_3 = np.max(np.abs(KA12 - 3.0 * KB12)) / np.max(np.abs(KA12))
    assert resid_3 < 1e-11
    ps = [0.02, 0.08, 0.15, 0.25]; r21_quad = {}
    for J, P, name in [(0.5, -1, "1/2-"), (1.5, -1, "3/2-")]:
        N = len(get_JP_channels(J, P)); Kbig = np.zeros((4 * N, 4 * N))
        for i, p in enumerate(ps):
            for j, k in enumerate(ps): Kbig[i * N:(i + 1) * N, j * N:(j + 1) * N] = project_Kdf_JP(E_b, J, P, p, k, 0.0, 1.0, n_gl=4).real
        evs = np.sort(np.abs(np.linalg.eigvalsh(Kbig)))[::-1]; r21_quad[name] = evs[1] / evs[0]
        assert r21_quad[name] < 1e-11
    print(f"  Quadratic K_df,3 (confirming #8586 + Wigner-exact proof): K_A^(1/2-) = 3 K_B^(1/2-) (resid={resid_3:.2e})")
    print(f"    Global multi-momentum |e2/e1|: 1/2- = {r21_quad['1/2-']:.2e}, 3/2- = {r21_quad['3/2-']:.2e} (EXACT RANK 1)")

    # Verify pointwise Wigner rotation reproduces IQ_block_32 & IQ_block_32^dag above & GENUINELY below threshold + Hermiticity!
    C_p4, C_f4, _, _ = build_basis_lmax(4); pts_w, wts_w = s2_quad(7, 14)
    max_iq, max_herm = 0.0, 0.0
    # At E=3.09, k_thr=0.35025, k_lhc=0.36051; kt=[0,0,0.355] has q2=-0.00248 < 0, H=0.831 > 0 (genuinely active subthreshold!)
    for kt, expect_sub in ((np.array([0.10, -0.15, 0.20]), False), (np.array([0.0, 0.0, 0.355]), True)):
        omk = np.sqrt(np.dot(kt, kt) + 1.0); sigk = (3.09 - omk)**2 - np.dot(kt, kt); q2k = sigk / 4.0 - 1.0
        assert (q2k < 0.0) == expect_sub and H_cutoff(sigk) > 0.5
        qkc = np.sqrt(complex(q2k))
        DR, DL = pointwise_D_ka_pair(3.09, np.zeros(3), kt, pts_w)
        s3 = np.sqrt(3.0); Yr = np.column_stack([np.ones(len(pts_w)), s3 * pts_w[:, 0], s3 * pts_w[:, 2], s3 * pts_w[:, 1]])
        ql = np.array([1.0, qkc, qkc, qkc])
        I32_R = (ql[:, None, None, None] * np.einsum("n,na,npq,nb->apbq", wts_w, Yr, DR, Yr) / ql[None, None, :, None]).reshape(32, 32)
        I32_L = ((1.0 / ql)[:, None, None, None] * np.einsum("n,na,npq,nb->apbq", wts_w, Yr, DL, Yr) * ql[None, None, :, None]).reshape(32, 32)
        IQ = IQ_block_32(3.09, np.zeros(3), kt)
        max_iq = max(max_iq, float(np.max(np.abs(I32_R - IQ))), float(np.max(np.abs(I32_L - IQ.conj().T))))
    # At E=3.08, k_thr=0.32982, k_lhc=0.34071; k=0.335 (q2=-0.00252, H=0.824) and k=0.338 (q2=-0.00412, H=0.330) are genuinely subthreshold!
    for pv_t, kv_t in [(np.array([0.10, 0.0, 0.15]), np.array([0.0, 0.0, 0.18])),
                       (np.array([0.0, 0.0, 0.335]), np.array([0.0, 0.0, 0.18])),
                       (np.array([0.0, 0.0, 0.335]), np.array([0.0, 0.0, 0.338]))]:
        pp = prep_spectator_fused(3.08, np.zeros(3), pv_t, pts_w, wts_w, 4, C_p4, q_form_upto=1)
        pk = prep_spectator_fused(3.08, np.zeros(3), kv_t, pts_w, wts_w, 4, C_p4, q_form_upto=1)
        d1, d2 = K_dimer_fused_ops(pp, pk), K_dimer_fused_ops(pk, pp)
        for op in ("c1_full", "c3_full", "D2_full", "F2_full"):
            max_herm = max(max_herm, float(np.max(np.abs(d1[op] - d2[op].conj().T)) / np.max(np.abs(d1[op]))))
    assert max_iq < 1e-11 and max_herm < 1e-12
    print(f"  Pointwise Wigner (D_R, D_L) vs Table-7 (IQ, IQ^dag) (above & active subthr): max err = {max_iq:.2e}")
    print(f"  Mixed-scaling l_max=4 dimer-axis Hermiticity (above & active subthr):        max err = {max_herm:.2e}")

    # Independent boosted non-equilateral (P != 0, p != k) Cartesian plane-wave & forbidden-sector check (l_max = 8)
    E_ne, P_ne = 3.12, np.array([0.13, -0.07, 0.21])
    p_ne, k_ne = np.array([0.09, -0.04, 0.14]), np.array([-0.08, 0.11, -0.05])
    ap_h = np.array([0.3, -0.7, np.sqrt(1.0 - 0.58)]); ak_h = np.array([-0.5, 0.4, np.sqrt(1.0 - 0.41)])
    def _ne_kin(kv, ah):
        omk = np.sqrt(np.dot(kv, kv) + 1.0); P2 = P_ne - kv; E2 = E_ne - omk
        sig = E2**2 - np.dot(P2, P2); qs = np.sqrt(sig / 4.0 - 1.0); oma = np.sqrt(sig) / 2.0; bk = P2 / E2
        plab = [kv, boost_vec(np.array([oma, *(qs * ah)]), bk)[1:], boost_vec(np.array([oma, *(-qs * ah)]), bk)[1:]]
        Dw = np.kron(I2, np.kron(wigner_D_half(bk, qs * ah / oma), wigner_D_half(bk, -qs * ah / oma)))
        return plab, qs, Dw
    po_ne, qp_ne, Dp_ne = _ne_kin(p_ne, ap_h); pi_ne, qk_ne, Dk_ne = _ne_kin(k_ne, ak_h)
    pts_ne, wts_ne = s2_quad(9, 18); C_p8, C_f8, _, slices8 = build_basis_lmax(8)
    pp_ne = prep_spectator_fused(E_ne, P_ne, p_ne, pts_ne, wts_ne, 8, C_p8, q_form_upto=1)
    pk_ne = prep_spectator_fused(E_ne, P_ne, k_ne, pts_ne, wts_ne, 8, C_p8, q_form_upto=1)
    pp_ne_f = prep_spectator_fused(E_ne, P_ne, p_ne, pts_ne, wts_ne, 8, C_f8, q_form_upto=1)
    K2d_ne = eval_K_all_ops_2d(pp_ne[0], pk_ne[0], ops=("c1_full", "F2_full"))
    Kd_ne = {op: pp_ne[1] @ _mat_apply(K2d_ne[op], pk_ne[2]) for op in ("c1_full", "F2_full")}
    forb_err = max(np.linalg.norm(pp_ne_f[1] @ _mat_apply(K2d_ne[op], pk_ne[2])) / np.linalg.norm(Kd_ne[op]) for op in ("c1_full", "F2_full"))
    K_dir_ne = eval_K_all_ops_2d(np.array([po_ne], dtype=complex), np.array([pi_ne], dtype=complex), ops=("c1_full", "F2_full"))
    Yp_ne = _eval_cY_vec(ap_h[None, :], 8)[0]; Yk_ne = _eval_cY_vec(ak_h[None, :], 8)[0]
    Yp_ne[1:4] *= qp_ne; Yk_ne[1:4] *= qk_ne
    Mp_ne = np.einsum("l,lsd->sd", Yp_ne, C_p8.conj().T.reshape(81, 8, C_p8.shape[0]))
    Mk_ne = np.einsum("l,dls->ds", Yk_ne.conj(), C_p8.reshape(C_p8.shape[0], 81, 8))
    ne_c1 = np.linalg.norm(Mp_ne @ Kd_ne["c1_full"] @ Mk_ne - Dp_ne.conj().T @ K_dir_ne["c1_full"] @ Dk_ne) / np.linalg.norm(K_dir_ne["c1_full"])
    ne_F2 = np.linalg.norm(Mp_ne @ Kd_ne["F2_full"] @ Mk_ne - Dp_ne.conj().T @ K_dir_ne["F2_full"] @ Dk_ne) / np.linalg.norm(K_dir_ne["F2_full"])
    assert forb_err < 1e-13 and ne_c1 < 1e-2 and ne_F2 < 1e-5
    print(f"  Boosted non-equilateral (P!=0, p!=k) l_max=8 PW check: forb={forb_err:.2e}, c1_err={ne_c1:.2e}, F2_err={ne_F2:.2e}")

    # Direct SO(3) l_max = infinity Born benchmark at equilateral E* = 3.08 M_N (batched over all 1008 Euler rotations)!
    peq = np.sqrt(E_b**2 / 9.0 - 1.0)
    p_eq = np.array([[0.0, 0.0, peq], [0.5 * np.sqrt(3.0) * peq, 0.0, -0.5 * peq], [-0.5 * np.sqrt(3.0) * peq, 0.0, -0.5 * peq]])
    jp_list = [(0.5, -1, "1/2-"), (1.5, -1, "3/2-"), (0.5, +1, "1/2+"), (1.5, +1, "3/2+")]
    zb, wb = np.polynomial.legendre.leggauss(7); bs = np.arccos(zb)
    as_ = np.linspace(0.0, 2.0 * np.pi, 12, endpoint=False); gs_ = as_
    m2 = M_PI**2
    pref_c1 = 8.0 * G_A**2 * C1_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4) * m2
    pref_c3 = -4.0 * G_A**2 * C3_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4)
    D2_ref = 1.0 / (5.0 * F_PI_MEV**4)
    pref_D2 = -16.0 * (M_N_MEV**5) * (9.0 * G_A**2 * D2_ref * (M_PI * M_N_MEV)**3 / (128.0 * np.pi * F_PI_MEV**4))
    pref_F2 = -16.0 * (M_N_MEV**5) * (15.0 * G_A**2 * D2_ref * (M_PI * M_N_MEV)**3 / (128.0 * np.pi * F_PI_MEV**4))
    po_batch, U8d_batch, w_batch, hom_batch = [], [], [], []
    for ib, b in enumerate(bs):
        cb, sb = np.cos(b), np.sin(b); Ry = np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])
        for a in as_:
            ca, sa = np.cos(a), np.sin(a); Rza = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]])
            for g in gs_:
                cg_, sg_ = np.cos(g), np.sin(g); R = Rza @ Ry @ np.array([[cg_, -sg_, 0], [sg_, cg_, 0], [0, 0, 1]])
                U = wigner_D_euler(a, b, g, 0.5); half_om = np.arccos(np.clip(0.5 * np.trace(U).real, -1.0, 1.0))
                U8d_batch.append(np.kron(np.kron(U.conj().T, U.conj().T), U.conj().T))
                po_batch.append((R @ p_eq.T).T); w_batch.append(0.5 * wb[ib] / 144.0); hom_batch.append(half_om)
    po_arr = np.array(po_batch, dtype=float)  # (1008, 3, 3)
    U8d_arr = np.array(U8d_batch, dtype=complex); w_arr = np.array(w_batch, dtype=float); hom_arr = np.array(hom_batch, dtype=float)
    def eval_K_batch(po_a):
        N = po_a.shape[0]
        Q = po_a[:, :, None, :] - p_eq[None, None, :, :]
        Q2 = Q[..., 0] * Q[..., 0] + Q[..., 1] * Q[..., 1] + Q[..., 2] * Q[..., 2]
        W = Q / (Q2 + m2)[..., None]
        B = Q2 / (4.0 * m2); sb = np.sqrt(B); sm = B < 1e-8
        IV = np.where(sm, 1.0 + (5.0 / 9.0) * B - (7.0 / 30.0) * B * B,
                      (2.0 / 3.0) * (1.0 + (0.5 / np.where(sm, 1.0, sb) + sb) * np.arctan(sb)))
        JV = (3.0 / 5.0) * ((1.0 + 2.0 * B) * IV + 2.0 / 3.0)
        C1 = np.empty((N, 6, 3, 9), dtype=float); C3 = np.empty((N, 6, 3, 9), dtype=float)
        CD = np.empty((N, 6, 3), dtype=float); CF = np.empty((N, 6, 3), dtype=float)
        for ip, perm in enumerate(_PERM_LIST):
            for ik, (i, j, k) in enumerate(_PAIRS):
                pi, pj, pk_ = perm[i], perm[j], perm[k]
                wi, wj = W[:, i, pi, :], W[:, j, pj, :]
                wiwj = (wi[:, :, None] * wj[:, None, :]).reshape(N, 9)
                qi, qj = Q[:, i, pi, :], Q[:, j, pj, :]
                qdot = qi[:, 0] * qj[:, 0] + qi[:, 1] * qj[:, 1] + qi[:, 2] * qj[:, 2]
                C1[:, ip, ik, :] = pref_c1 * wiwj; C3[:, ip, ik, :] = (pref_c3 * qdot)[:, None] * wiwj
                CD[:, ip, ik] = pref_D2 * IV[:, k, pk_]; CF[:, ip, ik] = pref_F2 * JV[:, k, pk_]
        M1t, M3t = C1.reshape(N, 162).T, C3.reshape(N, 162).T
        d = {
            "c1_full": (_BASIS_SIG_RE_T.dot(M1t).T + 1j * _BASIS_SIG_IM_T.dot(M1t).T).reshape(N, 8, 8),
            "c3_full": (_BASIS_SIG_RE_T.dot(M3t).T + 1j * _BASIS_SIG_IM_T.dot(M3t).T).reshape(N, 8, 8),
            "D2_full": _BASIS_PS0_RE_T.dot(CD.reshape(N, 18).T).T.reshape(N, 8, 8),
            "F2_full": _BASIS_PS0_RE_T.dot(CF.reshape(N, 18).T).T.reshape(N, 8, 8),
        }
        d["c1c3_full"] = d["c1_full"] + d["c3_full"]
        return d
    Kp_b, Km_b = eval_K_batch(po_arr), eval_K_batch(-po_arr)
    sh_arr = np.sin(hom_arr)
    B_ex = {nm: {} for _, _, nm in jp_list}
    for J, P, nm in jp_list:
        chiJ = np.where(np.abs(sh_arr) < 1e-12, 2 * J + 1.0, np.sin((J + 0.5) * 2.0 * hom_arr) / np.where(np.abs(sh_arr) < 1e-12, 1.0, sh_arr))
        pf = w_arr * (2 * J + 1.0) * 0.5 * chiJ
        for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full"):
            B_ex[nm][op] = np.sum(np.matmul(pf[:, None, None] * U8d_arr, Kp_b[op] + P * Km_b[op]), axis=0)

    # Compare A[(1/9) K_df^{(l <= lmax)}]^{J^P} at lmax=1..6 against exact l_max = inf B_ex!
    zs_b, ws_b = np.polynomial.legendre.leggauss(8); ths_b = np.arccos(zs_b)
    kp_b = prep_spectator_fused(E_b, np.zeros(3), np.array([0.0, 0.0, peq]), pts_p, wts_p, 6, C_p6, q_form_upto=1)
    pps_b = [prep_spectator_fused(E_b, np.zeros(3), np.array([peq * np.sin(th), 0.0, peq * z]), pts_p, wts_p, 6, C_p6, q_form_upto=1)
             for th, z in zip(ths_b, zs_b)]
    # Precompute dimer-axis Kd once per angle (shared across all 4 J^P channels -> 4x faster!)
    Kds_b = [K_dimer_fused_ops(pps_b[iz], kp_b) for iz in range(len(zs_b))]
    print("  Equilateral A[(1/9) K_df^{(l<=lmax)}]^{J^P} vs exact l_max=inf Born at E*=3.08 (rel Frob err):")
    print(f"    {'J^P':>4s} {'lmax':>4s} | {'c1 err':>8s} {'c3 err':>8s} {'c1c3 err':>8s} {'D2 err':>8s} {'F2 err':>8s}")
    norm_fac = 9.0
    for J, P, nm in jp_list:
        Phi_p, Phi_k = eval_Phi_p_lmax(J, P, 6, zs_b); chs = get_JP_precomp_lmax(J, P, 6)[0]; nM = Phi_k.shape[0]
        E_eq, _ = build_equilateral_antisym_map(E_b, J, P, 6, q_form_upto=1)
        K_jp = {op: np.zeros((len(chs), len(chs)), dtype=complex) for op in ("c1_full", "c3_full", "D2_full", "F2_full")}
        for iz in range(len(zs_b)):
            for op in K_jp:
                Kd = Kds_b[iz][op]
                for iM in range(nM // 2):
                    K_jp[op] += (16.0 * np.pi**2 / nM) * ws_b[iz] * (Phi_p[iM, iz].conj().T @ Kd @ Phi_k[iM]).real
        K_jp["c1c3_full"] = K_jp["c1_full"] + K_jp["c3_full"]
        for lm in (1, 2, 3, 6):
            c_idx = [i for i, c in enumerate(chs) if c[1] <= lm]; E_lm = E_eq[:, :, c_idx]; row = []
            for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full"):
                nb = np.linalg.norm(B_ex[nm][op])
                if nb < 1.0:
                    row.append("     0* "); continue
                M_lm = sum(E_lm[iM] @ K_jp[op][np.ix_(c_idx, c_idx)] @ E_lm[iM].conj().T for iM in range(nM)) / norm_fac
                e = np.linalg.norm(M_lm - B_ex[nm][op]) / nb
                row.append(f"{100 * e:7.2f}%")
                if lm == 6: assert e < 0.005, f"Born {nm} {op} lmax=6 err={e:.3e}"
            print(f"    {nm:>4s} {lm:4d} | " + " ".join(row))

# ============================================================================
# MODULE 4: Relativistic 3n RFT Integral Equations to Converged Pair l_max = 5
# ============================================================================
def run_module_4():
    print("\n" + "=" * 80)
    print("MODULE 4: RELATIVISTIC 3n RFT INTEGRAL EQUATIONS (M_2 in l_2<=1; K_df,3 in l<=5)")
    print("=" * 80)

    # 4a. External Validation: Nonrelativistic STM limit (2109.11356)
    print("\n  --- 4a. External Validation: Nonrelativistic STM Limit (2109.11356) ---")
    a_nn_inv = 1.0 / (-18.9 * M_N_MEV / HBARC); p_nr = 0.015
    for E_sub in (2.9990, 2.9999):
        E_NR = E_sub - 3.0; kap_min, kap_max = np.sqrt(-E_NR), 0.5 * M_PI
        u, wu = np.polynomial.legendre.leggauss(20)
        kaps, wkaps = 0.5 * (kap_max - kap_min) * u + 0.5 * (kap_max + kap_min), 0.5 * (kap_max - kap_min) * wu
        ks = np.sqrt((4.0 / 3.0) * (E_NR + kaps**2)); ws = wkaps * (2.0 * ks * kaps / 3.0) / ((2.0 * np.pi)**3)
        Hnr = lambda k: H_cutoff(4.0 + 4.0 * E_NR - 3.0 * k**2, 0.0)
        M2nr = lambda k: (32.0 * np.pi) / (-a_nn_inv + np.sqrt(0.75 * k**2 - E_NR))
        for J, P, Lw, nm in [(0.5, +1, 0, "1/2+ (L=0)"), (0.5, -1, 1, "1/2- (L=1)"), (1.5, -1, 1, "3/2- (L=1)")]:
            s_rft = solve_inteq_JP(E_sub, J, P, eps_H=0.0, ieps=0.0, n_above_low=0, n_above_high=0,
                                   n_below=20, n_gl_z=10, include_wigner=False, m2_mode="1S0_LO", compute_kdf=False)
            D_rft = interpolate_equilateral(s_rft, p_nr)[0][0, 0].real
            def Gnr(p, k):
                w = (2.0 * E_NR - 2.0 * p**2 - 2.0 * k**2) / (2.0 * p * k); Q0 = 0.5 * np.log((w + 1.0) / (w - 1.0))
                return -(np.pi / (p * k)) * Hnr(p) * Hnr(k) * (Q0 if Lw == 0 else w * Q0 - 1.0)
            Nk = len(ks); Gm = np.array([[Gnr(ks[i], ks[j]) for j in range(Nk)] for i in range(Nk)])
            M2v = np.array([M2nr(k) for k in ks])
            Dm = np.linalg.solve(np.eye(Nk) + (M2v[:, None] * Gm) * ws[None, :], -(M2v[:, None] * Gm) * M2v[None, :])
            Gp = np.array([Gnr(p_nr, k) for k in ks]); M2p = M2nr(p_nr)
            D_nr = -M2p * Gnr(p_nr, p_nr) * M2p - M2p * np.dot(ws * Gp, -((M2v * Gp) + Dm @ (ws * Gp)) * M2p)
            rel = abs(D_rft - D_nr) / abs(D_nr)
            assert rel < (5e-4 if E_sub == 2.9990 else 1e-4)
            print(f"    E*={E_sub:.4f} {nm}: RFT={D_rft:+.6e} | NR_STM={D_nr:+.6e} | rel_diff={rel:.3e}")

    # 4b. Independent Continuum On-Shell 3-Body Unitarity & Radial Grid Convergence (E* = 3.08)
    print("\n  --- 4b. Independent Continuum On-Shell 3-Body Unitarity & Grid Convergence (E*=3.08) ---")
    E_u = 3.08; peq_u = np.sqrt(E_u**2 / 9.0 - 1.0)
    k_thr_u = np.sqrt(((E_u**2 - 3.0) / (2.0 * E_u))**2 - 1.0)
    def k_supp(E, p):
        om = np.sqrt(p**2 + 1.0); E2 = E - om; sig = E2**2 - p**2
        if sig <= 4.0: return 0.0, 0.0
        s = 0.5 * E2 * np.sqrt(1.0 - 4.0 / sig); return abs(s - 0.5 * p), s + 0.5 * p
    chs12 = _get_JP_precomp(0.5, -1)[0]; Nch12 = len(chs12); kla, khb = k_supp(E_u, peq_u)
    u1, w1 = np.polynomial.legendre.leggauss(16)
    q_s1 = 0.5 * (khb - kla) * u1 + 0.5 * (khb + kla)
    wm_s1 = 0.5 * (khb - kla) * w1 * (q_s1**2 / ((2 * np.pi)**3 * 2 * np.sqrt(q_s1**2 + 1.0)))
    ImG_p_s1 = np.array([Im_G_inf_JP_exact(E_u, 0.5, -1, peq_u, float(q)) for q in q_s1])
    ImG_pp = Im_G_inf_JP_exact(E_u, 0.5, -1, peq_u, peq_u)
    M2_p12, rho_p12 = M2_Q_diag(E_u, chs12, peq_u), rho_on_Q_diag(E_u, chs12, peq_u)
    segs = sorted(set([0.0, kla, khb, k_thr_u])); qs_a, ws_a = [], []
    for a, b in zip(segs[:-1], segs[1:]):
        if b - a < 1e-10: continue
        u, w = np.polynomial.legendre.leggauss(12); q = 0.5 * (b - a) * u + 0.5 * (b + a)
        qs_a.append(q); ws_a.append(0.5 * (b - a) * w * (q**2 / ((2 * np.pi)**3 * 2 * np.sqrt(q**2 + 1.0))))
    ks_ind = np.concatenate(qs_a); wm_ind = np.concatenate(ws_a)
    rho_ind = np.array([rho_on_Q_diag(E_u, chs12, float(q)) for q in ks_ind])
    u_o, w_o = np.polynomial.legendre.leggauss(14); q1_arr = 0.5 * k_thr_u * (u_o + 1.0)
    wm1_arr = 0.5 * k_thr_u * w_o * (q1_arr**2 / ((2 * np.pi)**3 * 2 * np.sqrt(q1_arr**2 + 1.0)))
    u_i, w_i = np.polynomial.legendre.leggauss(10); q2_list, wm2_list, ImG12_list = [], [], []
    for q1 in q1_arr:
        a2, b2 = k_supp(E_u, float(q1)); q2 = 0.5 * (b2 - a2) * u_i + 0.5 * (b2 + a2)
        q2_list.append(q2); wm2_list.append(0.5 * (b2 - a2) * w_i * (q2**2 / ((2 * np.pi)**3 * 2 * np.sqrt(q2**2 + 1.0))))
        ImG12_list.append(np.array([Im_G_inf_JP_exact(E_u, 0.5, -1, float(q1), float(qv)) for qv in q2]))
    ks_u, wm_u, idx_t_u = build_momentum_grid(E_u, 10, 32, 10); Nk_u, Ntot_u = len(ks_u), len(ks_u) * Nch12
    zs_u, ws_u = np.polynomial.legendre.leggauss(10); Phi_p_u, Phi_k_u = eval_Phi_p_fast(0.5, -1, zs_u)
    G_base_u = np.zeros((Ntot_u, Ntot_u), dtype=complex); G_near_u = []
    for i in range(Nk_u):
        om_i = np.sqrt(ks_u[i]**2 + 1.0)
        if H_cutoff((E_u - om_i)**2 - ks_u[i]**2, 0.0) == 0.0: continue
        for j in range(i, Nk_u):
            om_j = np.sqrt(ks_u[j]**2 + 1.0)
            if H_cutoff((E_u - om_j)**2 - ks_u[j]**2, 0.0) == 0.0: continue
            A = (E_u - om_i - om_j)**2 - ks_u[i]**2 - ks_u[j]**2 - 1.0
            N_gl = eval_N_JP_vec(E_u, 0.5, -1, ks_u[i], ks_u[j], zs_u, Phi_p_u, Phi_k_u)
            if ks_u[i] < 1e-12 or ks_u[j] < 1e-12:
                blk = np.tensordot(ws_u, N_gl, axes=([0], [0])) / A
                G_base_u[i * Nch12:(i + 1) * Nch12, j * Nch12:(j + 1) * Nch12] = blk
                if j != i: G_base_u[j * Nch12:(j + 1) * Nch12, i * Nch12:(i + 1) * Nch12] = blk.T
            else:
                two_pk = 2.0 * ks_u[i] * ks_u[j]; z0 = A / two_pk
                if abs(z0) >= 1.15:
                    blk = np.tensordot(ws_u / (-two_pk * (zs_u - z0)), N_gl, axes=([0], [0]))
                    G_base_u[i * Nch12:(i + 1) * Nch12, j * Nch12:(j + 1) * Nch12] = blk
                    if j != i: G_base_u[j * Nch12:(j + 1) * Nch12, i * Nch12:(i + 1) * Nch12] = blk.T
                else:
                    z_sub = float(np.clip(z0, -1.0, 1.0)); Pps, Pks = eval_Phi_p_fast(0.5, -1, np.array([z_sub]))
                    N_sub = eval_N_JP_vec(E_u, 0.5, -1, ks_u[i], ks_u[j], np.array([z_sub]), Pps, Pks)[0]
                    G_near_u.append((i, j, two_pk, z0, N_gl - N_sub[None, :, :], N_sub))
    M2_u = np.concatenate([M2_Q_diag(E_u, chs12, float(k)) for k in ks_u])
    trho_u = np.concatenate([tilde_rho_mixed_diag(E_u, chs12, float(k), q_form_upto=1) for k in ks_u])
    rho_u = np.concatenate([rho_on_Q_diag(E_u, chs12, float(k)) for k in ks_u]); W_u = np.repeat(wm_u, Nch12)
    def fast_sol_u(ieps_u):
        Gm = G_base_u.copy()
        for i, j, two_pk, z0, dN, N_sub in G_near_u:
            zt = ieps_u / two_pk; I0 = np.log((1.0 - z0 - 1j * zt) / (-1.0 - z0 - 1j * zt))
            blk = (-1.0 / two_pk) * (np.tensordot(ws_u / (zs_u - z0 - 1j * zt), dN, axes=([0], [0])) + I0 * N_sub)
            Gm[i * Nch12:(i + 1) * Nch12, j * Nch12:(j + 1) * Nch12] = blk
            if j != i: Gm[j * Nch12:(j + 1) * Nch12, i * Nch12:(i + 1) * Nch12] = blk.T
        Dm = np.linalg.solve(np.eye(Ntot_u, dtype=complex) + (M2_u[:, None] * Gm) * W_u[None, :], -(M2_u[:, None] * Gm) * M2_u[None, :])
        return {"E": E_u, "J": 0.5, "P": -1, "channels": chs12, "N_ch": Nch12, "ks": ks_u, "idx_thr": idx_t_u,
                "G_mat": Gm, "D_mat": Dm, "M2_vec": M2_u, "trho_vec": trho_u, "rho_on_vec": rho_u, "W_vec": W_u,
                "v_vec": None, "W_dress": None, "Sigma": None, "zs_gl": zs_u, "ws_gl": ws_u,
                "Phi_p_gl": Phi_p_u, "Phi_k_gl": Phi_k_u, "eps_H": 0.0, "ieps": ieps_u, "include_wigner": True, "m2_mode": "full"}
    u_frob_vals = []
    for ieps_u in (4e-3, 2e-3, 1e-3, 5e-4):
        sol_u = fast_sol_u(ieps_u); D_pp_u, _, D_grid_p_u = interpolate_equilateral(sol_u, peq_u)
        idx_t = sol_u["idx_thr"]; ks_a = sol_u["ks"][:idx_t]
        D_p_a = D_grid_p_u.T.reshape(Nch12, len(sol_u["ks"]), Nch12)[:, :idx_t, :].transpose(1, 0, 2)
        cs_re, cs_im = CubicSpline(ks_a, D_p_a.real, axis=0), CubicSpline(ks_a, D_p_a.imag, axis=0)
        evD = lambda qarr: cs_re(qarr) + 1j * cs_im(qarr)
        D_s1, D_ind, D_q1 = evD(q_s1), evD(ks_ind), evD(q1_arr)
        rhs = (-(M2_p12.conj()[:, None] * ImG_pp) * M2_p12[None, :] + (M2_p12.conj() * rho_p12)[:, None] * D_pp_u
               + D_pp_u.conj().T * (rho_p12 * M2_p12)[None, :]
               - M2_p12.conj()[:, None] * np.einsum("q,qac,qcb->ab", wm_s1, ImG_p_s1, np.swapaxes(D_s1, 1, 2))
               - np.einsum("q,qac,qcb->ab", wm_s1, D_s1.conj(), np.swapaxes(ImG_p_s1, 1, 2)) * M2_p12[None, :]
               + np.einsum("q,qac,qc,qcb->ab", wm_ind, D_ind.conj(), rho_ind, np.swapaxes(D_ind, 1, 2)))
        for iq1 in range(len(q1_arr)):
            D_q2 = evD(q2_list[iq1])
            rhs -= wm1_arr[iq1] * (D_q1[iq1].conj() @ np.einsum("q,qcd,qdb->cb", wm2_list[iq1], ImG12_list[iq1], np.swapaxes(D_q2, 1, 2)))
        u_frob = np.linalg.norm(D_pp_u.imag - rhs.real) / np.linalg.norm(D_pp_u.imag); u_frob_vals.append(u_frob)
        print(f"    1/2- independent continuum on-shell unitarity (eps={ieps_u:.0e}): Frob rel err = {u_frob:.3e}")
    assert u_frob_vals[0] > u_frob_vals[1] > u_frob_vals[2] > u_frob_vals[3] and u_frob_vals[-1] < 0.05
    D32 = interpolate_equilateral(fast_sol_u(2e-4), peq_u)[0]
    D48 = interpolate_equilateral(solve_inteq_JP(E_u, 0.5, -1, ieps=2e-4, n_above_low=10, n_above_high=48, n_below=10, compute_kdf=False), peq_u)[0]
    gdiff = abs(D32[0, 0] - D48[0, 0]) / abs(D48[0, 0]); assert gdiff < 0.02
    print(f"    1/2- radial grid convergence (n_hi=32 vs 48, ieps=2e-4): |dD00|/|D00| = {gdiff:.3e} (|D48|={abs(D48[0, 0]):.4e})")

    # 4c. Trineutron threshold binding onset
    print("\n  --- 4c. Trineutron Threshold Binding Onset (1 + c_{J^P} Sigma(E*) = 0) ---")
    for Ev in (2.998, 3.000):
        S12 = solve_inteq_JP(Ev, 0.5, -1, ieps=0.0, n_above_low=0, n_above_high=0, n_below=16, n_gl_z=10)["Sigma"].real
        S32 = solve_inteq_JP(Ev, 1.5, -1, ieps=0.0, n_above_low=0, n_above_high=0, n_below=16, n_gl_z=10)["Sigma"].real
        assert S12 < 0 and S32 < 0 and (-1.0 / S12) > 1e9
        print(f"    E*={Ev:.3f} (B_3n={(3.0 - Ev) * M_N_MEV:4.2f} MeV): Sigma_1/2-={S12:+.4e} (c_bind={-1 / S12:+.3e}) | Sigma_3/2-={S32:+.4e} (c_bind={-1 / S32:+.3e})")

    # 4d. Subthreshold-loop discovery at E* = 3.0001 M_N at converged pair l_max = 5
    print("\n  --- 4d. Near-Threshold Subthreshold-Loop Discovery at Converged l_max = 5 (E* = 3.0001 M_N) ---")
    r_sub_fu = solve_nonseparable_lmax_at_E(3.0001, lmax_max=5, lmax_evals=(5,), n_above_low=6, n_above_high=6, n_below=8,
                                            n_cheb=8, n_gl_z=6, leb_order=50, ieps=1e-6, zero_subthr_trho=False, jp_subset=("1/2-", "3/2-"))
    r_sub_ab = solve_nonseparable_lmax_at_E(3.0001, lmax_max=5, lmax_evals=(5,), n_above_low=6, n_above_high=6, n_below=8,
                                            n_cheb=8, n_gl_z=6, leb_order=50, ieps=1e-6, zero_subthr_trho=True, jp_subset=("1/2-", "3/2-"),
                                            sols_cache={k: v["sol"] for k, v in r_sub_fu.items()},
                                            K_ch_cache={k: v["K_ch"] for k, v in r_sub_fu.items()})
    for lbl, r in [("FULL (above + subthreshold loop)", r_sub_fu), ("ABOVE-THRESHOLD ONLY (subthr=0)", r_sub_ab)]:
        c1t, c1f = r["1/2-"]["trunc"]["c1_trunc"], r["1/2-"]["by_lm"][5]["c1_full"]
        D2t, D2f = r["3/2-"]["trunc"]["D2_trunc"], r["3/2-"]["by_lm"][5]["D2_full"]
        F2t, F2f = r["3/2-"]["trunc"]["F2_trunc"], r["3/2-"]["by_lm"][5]["F2_full"]
        e00_c1 = abs(c1t[0] - c1f[0]) / abs(c1f[0]); eA_c1 = np.linalg.norm(c1t[2] - c1f[2]) / np.linalg.norm(c1f[2])
        e00_D2 = abs(D2t[0] - D2f[0]) / abs(D2f[0]); eA_D2 = np.linalg.norm(D2t[2] - D2f[2]) / np.linalg.norm(D2f[2])
        e00_F2 = abs(F2t[0] - F2f[0]) / abs(F2f[0]); eA_F2 = np.linalg.norm(F2t[2] - F2f[2]) / np.linalg.norm(F2f[2])
        print(f"    {lbl:33s}: [0,0] err: c1={e00_c1:.4f}, D2={e00_D2:.4f}, F2={e00_F2:.4f} | A[Mdf] err: c1={eA_c1:.4f}, D2={eA_D2:.4f}, F2={eA_F2:.4f}")
    assert abs(r_sub_ab["1/2-"]["trunc"]["c1_trunc"][0] - r_sub_ab["1/2-"]["by_lm"][5]["c1_full"][0]) / abs(r_sub_ab["1/2-"]["by_lm"][5]["c1_full"][0]) < 0.03
    assert abs(r_sub_fu["1/2-"]["trunc"]["c1_trunc"][0] - r_sub_fu["1/2-"]["by_lm"][5]["c1_full"][0]) / abs(r_sub_fu["1/2-"]["by_lm"][5]["c1_full"][0]) > 0.20

    # 4e. Explicit pair-l_max = 1..5 convergence at E* = 3.08, 3.14 + converged elastic-window scan
    print("\n  --- 4e. Pair-l_max = 1..5 Convergence of Physical Antisymmetrized A[M_df]/A[D] & [0,0] ---")
    scan_res = {}
    for Ev in (3.005, 3.010, 3.030, 3.050, 3.080, 3.110, 3.140):
        hi_E = (Ev >= 3.080)
        lm_m = 5 if hi_E else 4
        lm_ev = (1, 2, 3, 4, 5) if Ev in (3.080, 3.140) else (lm_m,)
        scan_res[Ev] = solve_nonseparable_lmax_at_E(Ev, lmax_max=lm_m, lmax_evals=lm_ev,
                                                    n_above_low=6, n_above_high=18, n_below=6,
                                                    n_cheb=8, n_gl_z=6, leb_order=(50 if hi_E else 38), ieps=2e-4)

    for Ev in (3.080, 3.140):
        peq = np.sqrt(Ev**2 / 9.0 - 1.0)
        print(f"\n    Convergence table at E* = {Ev:.3f} M_N (p_eq/M_pi = {peq / M_PI:.2f}):")
        for nm in ("1/2-", "3/2-", "1/2+", "3/2+"):
            r = scan_res[Ev][nm]
            print(f"      J^P = {nm} (|D[0,0]|={abs(r['D00']):.3e}, ||A[D]_eq||={r['norm_D_eq']:.3e}):")
            print(f"        {'lmax':>4s} {'Nch':>3s} | {'c1[00]':>7s} {'c3[00]':>7s} {'c13[00]':>7s} {'F2[00]':>7s} | {'A[Mdf]/A[D]: c1':>15s} {'c3':>7s} {'c1+c3':>7s} {'D2':>7s} {'F2':>7s}")
            for lm in (1, 2, 3, 4, 5):
                d = r["by_lm"][lm]
                print(f"        {lm:4d} {d['N_ch']:3d} | {d['c1_full'][1]:6.2f}% {d['c3_full'][1]:6.2f}% {d['c1c3_full'][1]:6.2f}% {d['F2_full'][1]:6.2f}% | "
                      f"{d['c1_full'][3]:14.2f}% {d['c3_full'][3]:6.2f}% {d['c1c3_full'][3]:6.2f}% {d['D2_full'][3]:6.2f}% {d['F2_full'][3]:6.2f}%")
            # Assert lmax=4 -> 5 convergence < 0.25% absolute across all operators!
            for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full"):
                assert abs(r["by_lm"][5][op][3] - r["by_lm"][4][op][3]) < 0.25
    # Verify exact Pauli suppression of 1S0 (L=0) ladder in equilateral J^P = 1/2+ (explaining 24.49% c1+c3 ratio!)
    E_eq_12p, _ = build_equilateral_antisym_map(3.080, 0.5, +1, 5, q_form_upto=1)
    E_eq_12m, _ = build_equilateral_antisym_map(3.080, 0.5, -1, 5, q_form_upto=1)
    nE12p = float(np.sqrt(sum(np.linalg.norm(E_eq_12p[iM, :, 0])**2 for iM in range(2))))
    nE12m = float(np.sqrt(sum(np.linalg.norm(E_eq_12m[iM, :, 0])**2 for iM in range(2))))
    assert nE12p < 0.02 and nE12m > 0.8
    print(f"\n    Pauli 1S0(L=0) check at E*=3.080 M_N: ||E_1S0(1/2+)|| = {nE12p:.3e} vs ||E_1S0(1/2-)|| = {nE12m:.3e}")
    print("      (Exact NR Pauli cancellation kills dominant 1S0 ladder in A[D]^{1/2+}, leaving weaker 3P_J ladder)")

    print("\n  --- 4f. Converged Elastic-Window Scan: Physical Antisymmetrized ||A[M_df]|| / ||A[D]|| (%) ---")
    for nm in ("1/2-", "3/2-", "1/2+", "3/2+"):
        print(f"\n    J^P = {nm} (converged l_max = 4 for E*<=3.05, l_max = 5 for E*>=3.08):")
        print(f"    {'E*':>6s} {'T(MeV)':>6s} {'p/Mpi':>5s} {'||A[D]||':>9s} | {'c1_tr':>7s} {'c1_fu':>7s} {'c3_fu':>7s} {'c13_fu':>7s} {'D2_tr':>7s} {'D2_fu':>7s} {'F2_tr':>7s} {'F2_fu':>7s}")
        for Ev in (3.005, 3.010, 3.030, 3.050, 3.080, 3.110, 3.140):
            lm_u = 5 if Ev >= 3.080 else 4
            r = scan_res[Ev][nm]; d = r["by_lm"][lm_u]; tr = r["trunc"]
            peq = np.sqrt(Ev**2 / 9.0 - 1.0); T = (Ev - 3.0) * M_N_MEV
            print(f"    {Ev:6.4f} {T:6.2f} {peq / M_PI:5.2f} {r['norm_D_eq']:9.2e} | "
                  f"{tr['c1_trunc'][3]:6.2f}% {d['c1_full'][3]:6.2f}% {d['c3_full'][3]:6.2f}% {d['c1c3_full'][3]:6.2f}% "
                  f"{tr['D2_trunc'][3]:6.2f}% {d['D2_full'][3]:6.2f}% {tr['F2_trunc'][3]:6.2f}% {d['F2_full'][3]:6.2f}%")

    # Systematics at E* = 3.080 M_N (l_max = 5): static vs covariant & cutoff eps_H = 0 vs 1
    r_cov = solve_nonseparable_lmax_at_E(3.080, lmax_max=5, lmax_evals=(5,), n_above_low=6, n_above_high=18, n_below=6,
                                         n_cheb=8, n_gl_z=6, leb_order=50, covariant=True, jp_subset=("1/2-", "3/2-"),
                                         sols_cache={k: scan_res[3.080][k]["sol"] for k in ("1/2-", "3/2-")})
    r_ep1 = solve_nonseparable_lmax_at_E(3.080, lmax_max=5, lmax_evals=(5,), n_above_low=6, n_above_high=18, n_below=6,
                                         n_cheb=8, n_gl_z=6, leb_order=50, eps_H=1.0, jp_subset=("1/2-", "3/2-"),
                                         K_ch_cache={k: scan_res[3.080][k]["K_ch"] for k in ("1/2-", "3/2-")})
    print("\n    Systematics at E* = 3.080 M_N (converged l_max = 5, physical A[M_df]):")
    for nm in ("1/2-", "3/2-"):
        for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full"):
            A0 = scan_res[3.080][nm]["by_lm"][5][op][2]
            Ac = r_cov[nm]["by_lm"][5][op][2]; Ae = r_ep1[nm]["by_lm"][5][op][2]
            print(f"      {nm} {op:9s}: stat_vs_cov = {np.linalg.norm(A0 - Ac) / np.linalg.norm(A0):.2e}, eps_H(0->1) = {np.linalg.norm(A0 - Ae) / np.linalg.norm(A0):.2e}")
    return scan_res

_U_LG_L_CACHE = {}
def _get_U_lg_blocks(nP_key, g_idx, lm):
    grp = OHD_ELEMS if nP_key == (0, 0, 0) else C4VD_ELEMS
    R_full, par, U_su2, _ = grp[g_idx]
    blks = []
    for l in range(lm + 1):
        key = (nP_key, g_idx, l)
        if key not in _U_LG_L_CACHE:
            Dl = wigner_D_l_from_R(R_full, l)
            _U_LG_L_CACHE[key] = np.kron(Dl, U_su2) if l % 2 == 0 else np.kron(np.kron(Dl, wigner_D_l_from_R(par * R_full, 1)), U_su2)
        blks.append(_U_LG_L_CACHE[key])
    return blks

def build_FV_K_lmax_sym(E, nP, L, nks, lm, pts, wts, C_p, slices_l, ops=("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full")):
    """Build full FV K_df,3^{Q} matrix up to l_max using exact little-group orbit symmetry & blockwise l-rotation."""
    P_vec = (2.0 * np.pi / L) * np.array(nP, dtype=float)
    nP_key = tuple(int(x) for x in nP)
    Nk = len(nks); dim_k = C_p.shape[0]; ks = [(2.0 * np.pi / L) * nk for nk in nks]
    grp = OHD_ELEMS if nP_key == (0, 0, 0) else C4VD_ELEMS
    nk_map = {tuple(int(x) for x in nk): idx for idx, nk in enumerate(nks)}
    done = [[False] * Nk for _ in range(Nk)]
    base_ops = tuple(op for op in ops if op != "c1c3_full")
    K_out = {op: np.zeros((dim_k * Nk, dim_k * Nk), dtype=complex) for op in base_ops}
    preps = {}
    sl_list = [slices_l[l] for l in range(lm + 1)]
    for i in range(Nk):
        for j in range(i, Nk):
            if done[i][j]: continue
            if i not in preps: preps[i] = prep_spectator_fused(E, P_vec, ks[i], pts, wts, lm, C_p, q_form_upto=99)
            if j not in preps: preps[j] = prep_spectator_fused(E, P_vec, ks[j], pts, wts, lm, C_p, q_form_upto=99)
            r_rep = K_dimer_fused_ops(preps[i], preps[j], ops=base_ops)
            for g_idx, (R_full, _, _, _) in enumerate(grp):
                ii = nk_map[tuple(int(x) for x in np.rint(R_full @ nks[i]))]
                jj = nk_map[tuple(int(x) for x in np.rint(R_full @ nks[j]))]
                if not done[ii][jj]:
                    U_blks = _get_U_lg_blocks(nP_key, g_idx, lm)
                    U_blks_d = [u.conj().T for u in U_blks]
                    for op in base_ops:
                        src = r_rep[op]; blk = np.empty((dim_k, dim_k), dtype=complex)
                        for la, (sa, ea) in enumerate(sl_list):
                            Ua = U_blks[la]
                            for lb, (sb, eb) in enumerate(sl_list):
                                blk[sa:ea, sb:eb] = Ua @ src[sa:ea, sb:eb] @ U_blks_d[lb]
                        K_out[op][dim_k * ii:dim_k * (ii + 1), dim_k * jj:dim_k * (jj + 1)] = blk
                        if ii != jj and not done[jj][ii]:
                            K_out[op][dim_k * jj:dim_k * (jj + 1), dim_k * ii:dim_k * (ii + 1)] = blk.conj().T
                    done[ii][jj] = True; done[jj][ii] = True
    for op in base_ops: K_out[op] = 0.5 * (K_out[op] + K_out[op].conj().T)
    if "c1c3_full" in ops:
        K_out["c1c3_full"] = K_out["c1_full"] + K_out["c3_full"]
    return K_out

# ============================================================================
# MODULE 5: Higher-Pair-Wave FV QC3 — Asymptotic Barrier & Converged D2/F2
# ============================================================================
def run_module_5(scan_res):
    print("\n" + "=" * 80)
    print("MODULE 5: HIGHER-PAIR-WAVE FV QC3 (ASYMPTOTIC BARRIER & CONVERGED D2/F2)")
    print("=" * 80)

    # Validate generalized F_scal_Q_lmax: alpha-independence, exact match to l<=1, exact orbit covariance
    k_t = np.array([0.0, 0.0, 2.0 * np.pi / 20.0])
    F_a1 = F_scal_Q_lmax(3.09, np.zeros(3), k_t, 20.0, 6, alpha=1.2)
    F_a2 = F_scal_Q_lmax(3.09, np.zeros(3), k_t, 20.0, 6, alpha=1.8)
    F_old = F_scal_Q_block(3.09, np.zeros(3), k_t, 20.0)
    err_Fa = np.max(np.abs(F_a1 - F_a2)) / np.max(np.abs(F_a1))
    err_F1 = np.max(np.abs(F_a2[:4, :4] - T_C2R @ F_old @ T_C2R.conj().T))
    R_z2x = np.array([[0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0]])
    F_x = F_scal_Q_lmax(3.09, np.zeros(3), np.array([2.0 * np.pi / 20.0, 0.0, 0.0]), 20.0, 4, alpha=1.8)
    D_z2x = np.zeros((25, 25), dtype=complex); idx = 0
    for l in range(5): D_z2x[idx:idx + 2 * l + 1, idx:idx + 2 * l + 1] = wigner_D_l_from_R(R_z2x, l); idx += 2 * l + 1
    err_Forb = np.max(np.abs(D_z2x @ F_a2[:25, :25] @ D_z2x.conj().T - F_x))
    assert err_Fa < 1e-6 and err_F1 < 1e-11 and err_Forb < 1e-12
    print(f"  Generalized F_scal_Q_lmax (l_max=6): alpha-indep rel={err_Fa:.2e}, l<=1 match={err_F1:.2e}, orbit={err_Forb:.2e}")

    _ROOT_CACHE = {}
    def find_irrep_root_Kdf0(nP, L, irrep, a, b, eps_H=0.0):
        key = (tuple(int(x) for x in nP), round(L, 8), irrep, round(a, 6), round(b, 6), round(eps_H, 6))
        if key in _ROOT_CACHE:
            return _ROOT_CACHE[key]
        def evs(E):
            M, _, _, nks = build_FV_matrices(E, nP, L, eps_H=eps_H, need_F=False)
            B = build_irrep_basis(nks, nP, irrep)
            return np.linalg.eigvalsh(0.5 * (B.conj().T @ M @ B + (B.conj().T @ M @ B).conj().T))
        Es = np.linspace(a, b, 15); pe, pev = Es[0], evs(Es[0])
        for ce in Es[1:]:
            cev = evs(ce)
            if len(cev) == len(pev) and int(np.sum(pev < 0)) != int(np.sum(cev < 0)):
                root = brentq(lambda E: evs(E)[min(int(np.sum(pev < 0)), int(np.sum(cev < 0)))], pe, ce, xtol=1e-10)
                _ROOT_CACHE[key] = root
                return root
            pe, pev = ce, cev
        raise RuntimeError((nP, L, irrep, a, b))

    def solve_nl_batch(E0, nP, L, ir, lm_max, lm_list, nks0, K_dict, eps_H=0.0):
        """Solve exact nonlinear QC3 for multiple (op, l_max) on one level sharing a single F_{l_max} Chebyshev grid."""
        Nk = len(nks0); C_pmax, _, _, slices_m = build_basis_lmax(lm_max); dim_m = C_pmax.shape[0]
        U_big_A = np.kron(np.eye(Nk), U_20_R2C); B_A = build_irrep_basis_lmax(nks0, nP, ir, 1)
        alpha_L = 1.8 * (L / 20.0)**2
        def exact_M_ir(E):
            Mr, _, _, _ = build_FV_matrices(float(E), nP, L, eps_H=eps_H, need_F=False, nks_override=nks0)
            Mc = U_big_A @ Mr @ U_big_A.conj().T
            return 0.5 * (B_A.conj().T @ Mc @ B_A + (B_A.conj().T @ Mc @ B_A).conj().T)
        def exact_F_max(E):
            return build_FV_F_lmax(float(E), nP, L, nks0, lm_max, C_pmax, eps_H=eps_H, alpha=alpha_L)
        M0 = exact_M_ir(E0); Mp, Mm = exact_M_ir(E0 + 1e-6), exact_M_ir(E0 - 1e-6)
        ev0, U0 = np.linalg.eigh(M0); v0 = U0[:, int(np.argmin(np.abs(ev0)))]
        sl_M = float(np.real(v0.conj().T @ ((Mp - Mm) / 2e-6) @ v0))
        Fmax_0 = exact_F_max(E0)
        # Project Fmax_0, Fmax_n, and K_dict ONCE at lm_max into nested per-l irrep basis B_max -> all lm in lm_list are exact leading slices!
        B_max = build_irrep_basis_lmax(nks0, nP, ir, lm_max)
        n_ir_lm = {lm: build_irrep_basis_lmax(nks0, nP, ir, lm).shape[1] for lm in lm_list}
        A_in_max = np.concatenate([np.arange(dim_m * i, dim_m * i + 20) for i in range(Nk)])
        Fv0_max = (B_A.conj().T @ Fmax_0[A_in_max, :] @ B_max).conj().T @ v0
        K_ir_max = {}
        for op, Kfull in K_dict.items():
            Ki = B_max.conj().T @ Kfull @ B_max
            K_ir_max[op] = 0.5 * (Ki + Ki.conj().T)
        dE_lins = {}
        for lm in lm_list:
            nl = n_ir_lm[lm]; Fv0 = Fv0_max[:nl]
            for op in K_dict:
                K_ir = K_ir_max[op][:nl, :nl]
                dE_lins[(op, lm)] = float(np.real(Fv0.conj().T @ K_ir @ Fv0) / (L**3 * sl_M))
        dmin, dmax = min(dE_lins.values()), max(dE_lins.values())
        span = max(abs(dmin) * 1.8, abs(dmax) * 1.8, 2.5e-4)
        a_loc = min(E0 - 0.15 * span, E0 + 1.8 * dmin - 1e-4)
        b_loc = max(E0 + 0.15 * span, E0 + 1.8 * dmax + 1e-4)
        E_free = (1.0 + 2.0 * np.sqrt(1.0 + (2.0 * np.pi / L)**2)) if tuple(nP) == (0, 0, 0) else (2.0 + np.sqrt(1.0 + (2.0 * np.pi / L)**2))
        if E0 < E_free: b_loc = min(b_loc, E_free - 1.5e-4)
        En = _cheb_nodes(a_loc, b_loc, 5)
        Ms_n = np.array([exact_M_ir(e) for e in En])
        Fmax_n = [exact_F_max(e) for e in En]
        Fs_max_n = np.array([0.5 * (B_max.conj().T @ Fm @ B_max + (B_max.conj().T @ Fm @ B_max).conj().T) for Fm in Fmax_n])
        FAs_max_n = np.array([B_A.conj().T @ Fm[A_in_max, :] @ B_max for Fm in Fmax_n])
        res, max_sm = {}, 0.0
        for lm in lm_list:
            nl = n_ir_lm[lm]; C_plm, _, _, sl_lm = build_basis_lmax(lm); d_lm = sl_lm[lm][1]
            B_lm = build_irrep_basis_lmax(nks0, nP, ir, lm)
            A_in_lm = np.concatenate([np.arange(d_lm * i, d_lm * i + 20) for i in range(Nk)])
            Fs_n = Fs_max_n[:, :nl, :nl]; FAs_n = FAs_max_n[:, :, :nl]
            def exact_MF_lm(E, _lm=lm, _C=C_plm, _B=B_lm, _A=A_in_lm):
                m = exact_M_ir(E)
                fl = build_FV_F_lmax(float(E), nP, L, nks0, _lm, _C, eps_H=eps_H, alpha=alpha_L)
                fi = 0.5 * (_B.conj().T @ fl @ _B + (_B.conj().T @ fl @ _B).conj().T)
                fa = B_A.conj().T @ fl[_A, :] @ _B
                return m, fi, fa
            for op in K_dict:
                K_ir = K_ir_max[op][:nl, :nl]
                dE_lin = dE_lins[(op, lm)]
                if abs(dE_lin) < 1e-10:
                    res[(op, lm)] = 0.0; continue
                def eval_H(E, _K=K_ir):
                    w = _cheb_interp_mat(En, np.array([float(E)]), a_loc, b_loc)[0]
                    M_Air = np.tensordot(w, Ms_n, axes=([0], [0]))
                    F_ir = np.tensordot(w, Fs_n, axes=([0], [0]))
                    FA_lm = np.tensordot(w, FAs_n, axes=([0], [0]))
                    A_sys = np.eye(F_ir.shape[0], dtype=complex) + (_K @ F_ir) / (3.0 * L**3)
                    H = M_Air - (1.0 / L**3) * FA_lm @ np.linalg.solve(A_sys, _K @ FA_lm.conj().T)
                    return np.linalg.eigvalsh(0.5 * (H + H.conj().T))
                Es = np.linspace(a_loc, b_loc, 13); cands = []; pe, pev = Es[0], eval_H(Es[0])
                for ce in Es[1:]:
                    cev = eval_H(ce); n0, n1 = int(np.sum(pev < 0)), int(np.sum(cev < 0))
                    if n0 != n1:
                        idx = min(n0, n1); r = brentq(lambda E: eval_H(E)[idx], pe, ce, xtol=1e-11)
                        if ((eval_H(r + 1e-6)[idx] - eval_H(r - 1e-6)[idx]) / 2e-6) * np.sign(sl_M) > 0:
                            cands.append((abs(r - (E0 + dE_lin)), r, idx))
                    pe, pev = ce, cev
                assert len(cands) > 0, f"No root for {ir} {op} lmax={lm} E0={E0}"
                _, E_sol, idx_sol = min(cands, key=lambda x: x[0])
                def exact_Heig_mf(E, _K=K_ir):
                    m, f, fa = exact_MF_lm(E)
                    A_sys = np.eye(f.shape[0], dtype=complex) + (_K @ f) / (3.0 * L**3)
                    H = m - (1.0 / L**3) * fa @ np.linalg.solve(A_sys, _K @ fa.conj().T)
                    return float(np.linalg.eigvalsh(0.5 * (H + H.conj().T))[idx_sol]), m, f, fa
                f0, Ms, Fs, FAs = exact_Heig_mf(E_sol)
                if abs(f0) > 1e-10:
                    f1, _, _, _ = exact_Heig_mf(E_sol + 1e-7)
                    if abs(f1 - f0) > 1e-15:
                        E_sol -= f0 * 1e-7 / (f1 - f0)
                        Ms, Fs, FAs = exact_MF_lm(E_sol)
                F3s = (1.0 / L**3) * (Fs / 3.0 - FAs.conj().T @ np.linalg.solve(Ms, FAs))
                smin = float(np.min(np.linalg.svd(np.eye(F3s.shape[0]) + F3s @ K_ir, compute_uv=False)))
                assert smin < 1e-4, f"QC3 residual failed for {ir} {op} l={lm}: smin={smin:.2e}"
                res[(op, lm)] = (E_sol - E0) * M_N_MEV; max_sm = max(max_sm, smin)
        return res, max_sm

    # 5a. Asymptotic Divergence Barrier Audit for Single-Pion Exchange (M=M_pi) vs Two-Pion Cut (M=2 M_pi)
    print("\n  --- 5a. Q-Form QC3 Asymptotic Barrier Audit Across M_pi L = 3, 4, 6 (l_max = 1..6) ---")
    C_p6, _, _, slices6 = build_basis_lmax(6); dim6 = C_p6.shape[0]
    pts9, wts9 = s2_quad(9, 18)  # 162 pts, exact up to degree 17 (l <= 8)
    L3, L4, L6 = 20.0, 4.0 / M_PI, 6.0 / M_PI
    audit_cases = [
        ("G_1(001)  [MpiL=3]", [0, 0, 1], L3, "G1",  find_irrep_root_Kdf0([0, 0, 1], L3, "G1",  3.0427, 3.0435)),
        ("G_1g(000) [MpiL=3]", [0, 0, 0], L3, "G1g", find_irrep_root_Kdf0([0, 0, 0], L3, "G1g", 3.0895, 3.0908)),
        ("G_1u(000) [MpiL=3]", [0, 0, 0], L3, "G1u", find_irrep_root_Kdf0([0, 0, 0], L3, "G1u", 3.0908, 3.0920)),
        ("G_2u(000) [MpiL=3]", [0, 0, 0], L3, "G2u", find_irrep_root_Kdf0([0, 0, 0], L3, "G2u", 3.0925, 3.0940)),
        ("G_1u(000) [MpiL=4]", [0, 0, 0], L4, "G1u", find_irrep_root_Kdf0([0, 0, 0], L4, "G1u", 3.0470, 3.0492)),
        ("G_1u(000) [MpiL=6]", [0, 0, 0], L6, "G1u", find_irrep_root_Kdf0([0, 0, 0], L6, "G1u", 3.0210, 3.0240)),
    ]
    for lbl, nP, Lv, ir, E0 in audit_cases:
        P_vec = (2.0 * np.pi / Lv) * np.array(nP, dtype=float)
        nks0 = active_spectators(E0, P_vec, Lv); Nk = len(nks0)
        U_big_A = np.kron(np.eye(Nk), U_20_R2C)
        Mr0, _, _, _ = build_FV_matrices(E0, nP, Lv, need_F=False, nks_override=nks0)
        M0_A = 0.5 * (U_big_A @ Mr0 @ U_big_A.conj().T + (U_big_A @ Mr0 @ U_big_A.conj().T).conj().T)
        Mrp, _, _, _ = build_FV_matrices(E0 + 1e-6, nP, Lv, need_F=False, nks_override=nks0)
        Mrm, _, _, _ = build_FV_matrices(E0 - 1e-6, nP, Lv, need_F=False, nks_override=nks0)
        dM_A = U_big_A @ ((Mrp - Mrm) / 2e-6) @ U_big_A.conj().T
        F6_0 = build_FV_F_lmax(E0, nP, Lv, nks0, 6, C_p6, alpha=1.5 * (Lv / 20.0)**2)
        K6 = build_FV_K_lmax_sym(E0, nP, Lv, nks0, 6, pts9, wts9, C_p6, slices6)
        B_A = build_irrep_basis_lmax(nks0, nP, ir, 1)
        M0_Air = 0.5 * (B_A.conj().T @ M0_A @ B_A + (B_A.conj().T @ M0_A @ B_A).conj().T)
        ev0, U0 = np.linalg.eigh(M0_Air); v0 = U0[:, int(np.argmin(np.abs(ev0)))]
        sl_M = float(np.real(v0.conj().T @ (B_A.conj().T @ dM_A @ B_A) @ v0))
        # Controlling active spectator's exact M_eff(q_k^{*2}) L for single-pion (M=M_pi) & two-pion (M=2M_pi)
        q2_min = min(((E0 - np.sqrt(np.dot((2 * np.pi / Lv) * nk, (2 * np.pi / Lv) * nk) + 1.0))**2
                      - np.dot(P_vec - (2 * np.pi / Lv) * nk, P_vec - (2 * np.pi / Lv) * nk)) / 4.0 - 1.0 for nk in nks0)
        Meff1_L = abs(0.5 * (M_PI + np.sqrt(complex(M_PI**2 + 4.0 * q2_min)))) * Lv
        Meff2_L = abs(0.5 * (2.0 * M_PI + np.sqrt(complex((2.0 * M_PI)**2 + 4.0 * q2_min)))) * Lv
        print(f"\n    {lbl} (E0={E0:.5f}, Nk={Nk}, min M_eff*L: 1pi={Meff1_L:.2f}, 2pi={Meff2_L:.2f}):")
        print(f"      {'lmax':>4s} | {'dE1: c1':>8s} {'c3':>8s} {'c1+c3':>8s} {'D2':>8s} {'F2':>8s} | {'rho(KF/3L3): c1+c3':>18s} {'F2':>8s}")
        # Project F6_0 and K6 ONCE at l_max = 6 into nested per-l irrep basis B_6 -> all lm=1..6 are exact leading slices!
        B_6 = build_irrep_basis_lmax(nks0, nP, ir, 6)
        n_ir_lm = {lm: build_irrep_basis_lmax(nks0, nP, ir, lm).shape[1] for lm in range(1, 7)}
        A_in_6 = np.concatenate([np.arange(dim6 * i, dim6 * i + 20) for i in range(Nk)])
        F_ir6 = 0.5 * (B_6.conj().T @ F6_0 @ B_6 + (B_6.conj().T @ F6_0 @ B_6).conj().T)
        Fv0_6 = (B_A.conj().T @ F6_0[A_in_6, :] @ B_6).conj().T @ v0
        K_ir6 = {}
        for op in ("c1_full", "c3_full", "D2_full", "F2_full"):
            Ki = B_6.conj().T @ K6[op] @ B_6
            K_ir6[op] = 0.5 * (Ki + Ki.conj().T)
        K_ir6["c1c3_full"] = K_ir6["c1_full"] + K_ir6["c3_full"]
        rhos_c13, rhos_F2 = [], []
        for lm in range(1, 7):
            nl = n_ir_lm[lm]; F_ir0 = F_ir6[:nl, :nl]; Fv0 = Fv0_6[:nl]
            d1, rKF = {}, {}
            for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full"):
                K_ir = K_ir6[op][:nl, :nl]
                d1[op] = float(np.real(Fv0.conj().T @ K_ir @ Fv0) / (Lv**3 * sl_M)) * M_N_MEV
                if op in ("c1c3_full", "F2_full"):
                    rKF[op] = float(np.max(np.abs(np.linalg.eigvals(K_ir @ F_ir0 / (3.0 * Lv**3)))))
            rhos_c13.append(rKF["c1c3_full"]); rhos_F2.append(rKF["F2_full"])
            print(f"      {lm:4d} | {d1['c1_full']:+8.4f} {d1['c3_full']:+8.4f} {d1['c1c3_full']:+8.4f} {d1['D2_full']:+8.4f} {d1['F2_full']:+8.4f} | {rKF['c1c3_full']:18.3e} {rKF['F2_full']:8.3e}")
        if "MpiL=3" in lbl: assert rhos_c13[-1] > 10.0 and (rhos_F2[-1] < 0.02 or abs(rhos_F2[-1] - rhos_F2[2]) / rhos_F2[2] < 0.05)
        if "MpiL=6" in lbl: assert rhos_c13[-1] < 0.05

    # Direct certification of exact asymptotic law rho(K^Q_{ll} F^Q_{ll} / 3L^3) ~ c_0 * (4l / (e M_eff L))^{2l} up to l = 8
    C_p8_a, _, _, slices8_a = build_basis_lmax(8)
    print("\n    Exact single-spectator asymptotic law check: rho_l / (4l / (e M_eff L))^{2l} (l = 4..8):")
    for slbl, Ev_a, Pv_a, kv_a, Lv_a in [
        ("G_1(001)  k=(001) [MpiL=3]", audit_cases[0][4], np.array([0., 0., 2 * np.pi / L3]), np.array([0., 0., 2 * np.pi / L3]), L3),
        ("G_1u(000) k=(001) [MpiL=3]", audit_cases[2][4], np.zeros(3), np.array([0., 0., 2 * np.pi / L3]), L3),
        ("G_1u(000) k=(001) [MpiL=6]", audit_cases[5][4], np.zeros(3), np.array([0., 0., 2 * np.pi / L6]), L6),
    ]:
        omk_a = np.sqrt(np.dot(kv_a, kv_a) + 1.0); sig_a = (Ev_a - omk_a)**2 - np.dot(Pv_a - kv_a, Pv_a - kv_a); q2_a = sig_a / 4.0 - 1.0
        Meff_a = abs(0.5 * (M_PI + np.sqrt(complex(M_PI**2 + 4.0 * q2_a))))
        Fsc_a = F_scal_Q_lmax(Ev_a, Pv_a, kv_a, Lv_a, 8, alpha=1.2 * (Lv_a / 20.0)**2)
        Fbl_a = C_p8_a @ np.kron(Fsc_a, np.eye(8, dtype=complex)) @ C_p8_a.conj().T
        pk_a = prep_spectator_fused(Ev_a, Pv_a, kv_a, pts9, wts9, 8, C_p8_a, q_form_upto=99)
        Kd_a = K_dimer_fused_ops(pk_a, pk_a, ops=("c1_full", "c3_full"))["c1c3_full"]
        rats, rhos_hi = [], []
        for l_a in range(4, 9):
            st_a, en_a = slices8_a[l_a]
            rl = float(np.max(np.abs(np.linalg.eigvals(Kd_a[st_a:en_a, st_a:en_a] @ Fbl_a[st_a:en_a, st_a:en_a] / (3.0 * Lv_a**3)))))
            rhos_hi.append(rl); rats.append(rl / ((4.0 * l_a / (np.e * Meff_a * Lv_a))**(2 * l_a)))
        assert max(rats) / min(rats) < 8.0 and rhos_hi[-1] > 1.0
        print(f"      {slbl} (Meff*L={Meff_a * Lv_a:.2f}): rho(l=6,7,8)=[{rhos_hi[2]:.2e}, {rhos_hi[3]:.2e}, {rhos_hi[4]:.2e}], ratio_to_law=[{min(rats):.2e}..{max(rats):.2e}]")

    # 5b. Exact untruncated free-shell 1st-order shifts [MeV] at M_pi L = 3 (zero pair-l truncation)
    print("\n  --- 5b. Exact Untruncated Free-Shell 1st-Order Shifts [MeV] at M_pi L = 3 (Zero l-Truncation) ---")
    q_mn = 2.0 * np.pi / L3; om0, om1 = 1.0, np.sqrt(1.0 + q_mn**2); E_free3 = om0 + 2.0 * om1
    eps_f = 1e-8
    _, Ffp, Kf_cA, _ = build_FV_matrices(E_free3 + eps_f, [0, 0, 0], L3, cA=100.0, need_F=True)
    _, Ffm, _, _ = build_FV_matrices(E_free3 - eps_f, [0, 0, 0], L3, cA=100.0, need_F=True)
    ev_qc3_f = sorted([v for v in (-np.linalg.eigvals(Kf_cA @ ((eps_f / 2.0) * (Ffp - Ffm) / (3.0 * L3**3))).real) if abs(v) > 1e-12])
    e_axes = [np.array([1., 0., 0.]), np.array([0., 1., 0.]), np.array([0., 0., 1.])]
    K24_cA = np.zeros((24, 24), dtype=complex)
    for a in range(3):
        pa = [np.zeros(3), q_mn * e_axes[a], -q_mn * e_axes[a]]
        for b in range(3):
            pb = [np.zeros(3), q_mn * e_axes[b], -q_mn * e_axes[b]]
            K24_cA[8 * a:8 * (a + 1), 8 * b:8 * (b + 1)] = (100.0 / M_PI**2) * K_A_mat(pa, pb)
    norm_free = 8.0 * om0 * (om1**2) * (L3**6)
    ev_24_f = sorted([v for v in (-np.linalg.eigvalsh(0.5 * (K24_cA + K24_cA.conj().T)) / norm_free) if abs(v) > 1e-12])
    rat_f = ev_qc3_f[0] / ev_24_f[0]; assert abs(rat_f - 1.0) < 0.005
    print(f"    Free-pole normalization certified vs QC3 residue (c_A=100): ratio = {rat_f:.6f}")
    m2 = M_PI**2; pref_c1 = 8.0 * G_A**2 * C1_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4) * m2
    pref_c3 = -4.0 * G_A**2 * C3_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4); D2_ref = 1.0 / (5.0 * F_PI_MEV**4)
    pref_D2 = -16.0 * (M_N_MEV**5) * (9.0 * G_A**2 * D2_ref * (M_PI * M_N_MEV)**3 / (128.0 * np.pi * F_PI_MEV**4))
    pref_F2 = -16.0 * (M_N_MEV**5) * (15.0 * G_A**2 * D2_ref * (M_PI * M_N_MEV)**3 / (128.0 * np.pi * F_PI_MEV**4))
    K24 = {op: np.zeros((24, 24), dtype=complex) for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full")}
    for a in range(3):
        pa = np.array([np.zeros(3), q_mn * e_axes[a], -q_mn * e_axes[a]])
        for b in range(3):
            pb = np.array([np.zeros(3), q_mn * e_axes[b], -q_mn * e_axes[b]])
            C1 = np.zeros((6, 3, 9), dtype=complex); C3 = np.zeros((6, 3, 9), dtype=complex)
            CD = np.zeros((6, 3), dtype=complex); CF = np.zeros((6, 3), dtype=complex)
            for ip, perm in enumerate(_PERM_LIST):
                qs = pa - pb[perm]; q2 = np.sum(qs * qs, axis=1); invp = 1.0 / (q2 + m2)
                for ik, (i, j, k) in enumerate(_PAIRS):
                    invd = invp[i] * invp[j]; qi, qj = qs[i], qs[j]; qiqj = np.outer(qi, qj).ravel()
                    C1[ip, ik] = pref_c1 * invd * qiqj; C3[ip, ik] = pref_c3 * invd * np.dot(qi, qj) * qiqj
                    bv = q2[k] / (4.0 * m2)
                    Iv = 1.0 if bv < 1e-10 else (2.0 / 3.0) * (1.0 + (0.5 / np.sqrt(bv) + np.sqrt(bv)) * np.arctan(np.sqrt(bv)))
                    CD[ip, ik] = pref_D2 * Iv; CF[ip, ik] = pref_F2 * (3.0 / 5.0) * ((1.0 + 2.0 * bv) * Iv + 2.0 / 3.0)
            K24["c1_full"][8 * a:8 * (a + 1), 8 * b:8 * (b + 1)] = (C1.ravel() @ _BASIS_SIG_FLAT).reshape(8, 8)
            K24["c3_full"][8 * a:8 * (a + 1), 8 * b:8 * (b + 1)] = (C3.ravel() @ _BASIS_SIG_FLAT).reshape(8, 8)
            K24["D2_full"][8 * a:8 * (a + 1), 8 * b:8 * (b + 1)] = (CD.ravel() @ _BASIS_PS0_FLAT).reshape(8, 8)
            K24["F2_full"][8 * a:8 * (a + 1), 8 * b:8 * (b + 1)] = (CF.ravel() @ _BASIS_PS0_FLAT).reshape(8, 8)
    K24["c1c3_full"] = K24["c1_full"] + K24["c3_full"]
    for ir in ("G1g", "Hg", "G1u", "G2u", "Hu"):
        B = _build_shell24_irrep(ir); d = 4 if ir.startswith("H") else 2; row = f"    {ir:4s}:"
        for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full"):
            ev = np.linalg.eigvalsh(0.5 * (B.conj().T @ K24[op] @ B + (B.conj().T @ K24[op] @ B).conj().T))
            u = [-float(np.mean(ev[k * d:(k + 1) * d])) / norm_free * M_N_MEV for k in range(len(ev) // d)]
            row += f"  {op[:4]}=" + ",".join(f"{v:+.4f}" for v in u)
        print(row)

    # 5c. Converged Exact Nonlinear FV QC3 Shifts for Two-Pion-Cut N3LO D2 & F2 (M_pi L = 3 & 4)
    print("\n  --- 5c. Converged Exact Nonlinear FV QC3 Shifts for N3LO D2 & F2 (M_pi L = 3 & 4) [MeV] ---")
    pts50, wts50 = lebedev_rule(50); C_p5, _, _, slices5 = build_basis_lmax(5); dim5 = C_p5.shape[0]
    cases_3 = [
        ("G_1(001)",  [0, 0, 1], "G1",  find_irrep_root_Kdf0([0, 0, 1], L3, "G1",  3.0427, 3.0435)),
        ("H_u1(000)", [0, 0, 0], "Hu",  find_irrep_root_Kdf0([0, 0, 0], L3, "Hu",  3.0825, 3.0840)),
        ("H_u2(000)", [0, 0, 0], "Hu",  find_irrep_root_Kdf0([0, 0, 0], L3, "Hu",  3.0842, 3.0856)),
        ("H_g(000)",  [0, 0, 0], "Hg",  find_irrep_root_Kdf0([0, 0, 0], L3, "Hg",  3.0880, 3.0895)),
        ("G_1g(000)", [0, 0, 0], "G1g", find_irrep_root_Kdf0([0, 0, 0], L3, "G1g", 3.0895, 3.0908)),
        ("G_1u(000)", [0, 0, 0], "G1u", find_irrep_root_Kdf0([0, 0, 0], L3, "G1u", 3.0908, 3.0920)),
        ("G_2u(000)", [0, 0, 0], "G2u", find_irrep_root_Kdf0([0, 0, 0], L3, "G2u", 3.0925, 3.0940)),
    ]
    fv_conv_3, fv_neg_F2, fv_neg_sm = {}, {}, {}
    neg_labels = {"G_1(001)", "H_u2(000)", "G_1g(000)", "G_1u(000)"}
    print("    M_pi L = 3 (L = 20 M_N^-1): l_max = 1, 2, 4, 5 convergence:")
    print(f"    {'Level':10s} {'E0':>8s} | {'D2(l=1)':>8s} {'D2(l=2)':>8s} {'D2(l=4)':>8s} {'D2(l=5)':>8s} | {'F2(l=1)':>8s} {'F2(l=2)':>8s} {'F2(l=4)':>8s} {'F2(l=5)':>8s} | max_smin")
    for label, nP, ir, E0 in cases_3:
        P_vec = (2.0 * np.pi / L3) * np.array(nP, dtype=float)
        nks0 = active_spectators(E0, P_vec, L3)
        K5 = build_FV_K_lmax_sym(E0, nP, L3, nks0, 5, pts50, wts50, C_p5, slices5, ops=("D2_full", "F2_full"))
        res_lv, max_sm = solve_nl_batch(E0, nP, L3, ir, 5, (1, 2, 4, 5), nks0, K5)
        fv_conv_3[label] = res_lv
        assert abs(res_lv[("F2_full", 5)] - res_lv[("F2_full", 4)]) < 0.003
        print(f"    {label:10s} {E0:8.5f} | {res_lv[('D2_full', 1)]:+8.4f} {res_lv[('D2_full', 2)]:+8.4f} {res_lv[('D2_full', 4)]:+8.4f} {res_lv[('D2_full', 5)]:+8.4f} | "
              f"{res_lv[('F2_full', 1)]:+8.4f} {res_lv[('F2_full', 2)]:+8.4f} {res_lv[('F2_full', 4)]:+8.4f} {res_lv[('F2_full', 5)]:+8.4f} | {max_sm:.1e}")
        if label in neg_labels:
            d4 = build_basis_lmax(4)[0].shape[0]
            sl4 = np.concatenate([np.arange(dim5 * i, dim5 * i + d4) for i in range(len(nks0))])
            r_neg, sm_neg = solve_nl_batch(E0, nP, L3, ir, 4, (4,), nks0, {"F2_neg": -K5["F2_full"][np.ix_(sl4, sl4)]})
            fv_neg_F2[label], fv_neg_sm[label] = r_neg[("F2_neg", 4)], sm_neg

    # Opposite-sign F_2 = -1/(5 f_pi^4) nonlinear comparison (since 2411.00097 constrains |F_2| only)
    print("\n    Sign-flipped N3LO F_2 = -1/(5 f_pi^4) comparison at converged l_max = 4 (M_pi L = 3):")
    C_p4, _, _, slices4 = build_basis_lmax(4)
    for label in ("G_1(001)", "H_u2(000)", "G_1g(000)", "G_1u(000)"):
        d_pos, d_neg = fv_conv_3[label][("F2_full", 4)], fv_neg_F2[label]
        print(f"      {label:10s} lmax=4: F2=+max: {d_pos:+8.4f} MeV | F2=-max: {d_neg:+8.4f} MeV (smin={fv_neg_sm[label]:.1e})")

    # Cutoff sensitivity (eps_H = 0 vs 1) at converged l_max = 4 for F2 at M_pi L = 3
    print("\n    Cutoff sensitivity (eps_H = 0 vs 1) at converged l_max = 4 for F2 (M_pi L = 3):")
    for label, nP, ir, a, b in [("G_1(001)", [0, 0, 1], "G1", 3.0420, 3.0435),
                                ("G_1g(000)", [0, 0, 0], "G1g", 3.0895, 3.0908),
                                ("G_1u(000)", [0, 0, 0], "G1u", 3.0908, 3.0920)]:
        d0 = fv_conv_3[label][("F2_full", 4)]
        E0_1 = find_irrep_root_Kdf0(nP, L3, ir, a, b, eps_H=1.0)
        P_vec = (2.0 * np.pi / L3) * np.array(nP, dtype=float)
        nks1 = active_spectators(E0_1, P_vec, L3, eps_H=1.0)
        KF2_d = build_FV_K_lmax_sym(E0_1, nP, L3, nks1, 4, pts50, wts50, C_p4, slices4, ops=("F2_full",))
        r1, _ = solve_nl_batch(E0_1, nP, L3, ir, 4, (4,), nks1, KF2_d, eps_H=1.0)
        d1 = r1[("F2_full", 4)]
        print(f"      {label:10s} F2(lmax=4): eps_H=0: {d0:+8.4f} MeV | eps_H=1: {d1:+8.4f} MeV | diff = {abs(d1 - d0):.4f} MeV")
        if label != "G_1(001)": assert abs(d1 - d0) < 1e-4

    # M_pi L = 4 converged D2 & F2 (l_max = 1 -> 4)
    print(f"\n    M_pi L = 4 (L = {L4:.2f} M_N^-1): Exact Nonlinear D2 & F2 (l_max = 1 vs 4) [MeV]:")
    for label, nP, ir, a, b in [("G_1(001)", [0, 0, 1], "G1", 3.0215, 3.0240),
                                ("G_1g(000)", [0, 0, 0], "G1g", 3.0420, 3.0450),
                                ("G_1u(000)", [0, 0, 0], "G1u", 3.0470, 3.0492)]:
        E0 = find_irrep_root_Kdf0(nP, L4, ir, a, b); P_vec = (2.0 * np.pi / L4) * np.array(nP, dtype=float)
        nks0 = active_spectators(E0, P_vec, L4)
        K4 = build_FV_K_lmax_sym(E0, nP, L4, nks0, 4, pts50, wts50, C_p4, slices4, ops=("D2_full", "F2_full"))
        rv, _ = solve_nl_batch(E0, nP, L4, ir, 4, (1, 4), nks0, K4)
        print(f"      {label:10s} E0={E0:.5f} | D2: l=1 {rv[('D2_full', 1)]:+8.4f} -> l=4 {rv[('D2_full', 4)]:+8.4f} | F2: l=1 {rv[('F2_full', 1)]:+8.4f} -> l=4 {rv[('F2_full', 4)]:+8.4f}")

    # 5d. Model-Independent Bare (c_{1/2-}, c_{3/2-}) Linear FV-to-IV Map & Revised Precision Targets
    print("\n  --- 5d. Model-Independent Bare (c_{1/2-}, c_{3/2-}) FV-to-IV Map & Revised Precision Targets ---")
    E_g1u, E_hu2 = cases_3[5][3], cases_3[2][3]
    def lin_slope_quad(E0, ir, cA, cB):
        M0, F0, K0, nks = build_FV_matrices(E0, [0, 0, 0], L3, cA=cA, cB=cB, need_F=True)
        B = build_irrep_basis(nks, [0, 0, 0], ir)
        M0i = 0.5 * (B.conj().T @ M0 @ B + (B.conj().T @ M0 @ B).conj().T)
        F0i = 0.5 * (B.conj().T @ F0 @ B + (B.conj().T @ F0 @ B).conj().T)
        K0i = 0.5 * (B.conj().T @ K0 @ B + (B.conj().T @ K0 @ B).conj().T)
        ev, U = np.linalg.eigh(M0i); v0 = U[:, int(np.argmin(np.abs(ev)))]
        Mp, _, _, _ = build_FV_matrices(E0 + 1e-6, [0, 0, 0], L3, need_F=False, nks_override=nks)
        Mm, _, _, _ = build_FV_matrices(E0 - 1e-6, [0, 0, 0], L3, need_F=False, nks_override=nks)
        sl = float(np.real(v0.conj().T @ (B.conj().T @ ((Mp - Mm) / 2e-6) @ B) @ v0))
        Fv = F0i @ v0
        return float(np.real(Fv.conj().T @ K0i @ Fv) / (L3**3 * sl)) * M_N_MEV
    sA_g, sB_g = lin_slope_quad(E_g1u, "G1u", 1.0, 0.0), lin_slope_quad(E_g1u, "G1u", 0.0, 1.0)
    sA_h, sB_h = lin_slope_quad(E_hu2, "Hu",  1.0, 0.0), lin_slope_quad(E_hu2, "Hu",  0.0, 1.0)
    assert abs(sA_g / sB_g - 3.0) < 1e-6 and abs(sA_h) < 1e-10
    print(f"    G_1u(000) bare slopes (exact in l<=1): dE/dc_A = {sA_g:+.4e}, dE/dc_B = {sB_g:+.4e} MeV (ratio={sA_g / sB_g:.6f})")
    print(f"    H_u2(000) bare slopes (exact in l<=1): dE/dc_A = {sA_h:+.2e} (==0), dE/dc_B = {sB_h:+.4e} MeV")
    for Ev in (3.080, 3.110):
        D12, W12 = scan_res[Ev]["1/2-"]["D00"], scan_res[Ev]["1/2-"]["W_r1"][0]
        D32, W32 = scan_res[Ev]["3/2-"]["D00"], scan_res[Ev]["3/2-"]["W_r1"][0]
        sig_c12, sig_c32 = 0.5 / abs(sB_g), 0.5 / abs(sB_h)
        print(f"    At E*={Ev:.3f} M_N (per delta E = 0.5 MeV in G_1u & H_u2): sigma(c_1/2-)={sig_c12:7.0f} -> {100 * abs(W12)**2 * sig_c12 / abs(D12):5.1f}% | sigma(c_3/2-)={sig_c32:7.0f} -> {100 * abs(W32)**2 * sig_c32 / abs(D32):5.1f}%")
    print("\n    Revised Converged (l_max = 4-5) 3-Sigma Lattice Precision Targets at M_pi L = 3:")
    print("      N2LO single-pion c1, c3, c1+c3 (M=M_pi): WITHDRAWN in standard Q-form QC3 at M_pi L = 3-4")
    print("        (asymptotic barrier l_* = M_eff(q_k^{*2}) L / 4 prevents convergence; plateau opens at M_pi L = 6)")
    for lbl_t, note_t in [("G_1u(000)", ""), ("G_1g(000)", ""), ("H_u2(000)", ""), ("G_1(001)", " (30% cutoff shift)")]:
        dp, dn = fv_conv_3[lbl_t][("F2_full", 5)], fv_neg_F2[lbl_t]
        print(f"      N3LO F2 max ({lbl_t:8s}: +max={dp:+.4f}, -max={dn:+.4f} MeV): delta E <= {abs(dp) / 3:.3f} (+F2) / {abs(dn) / 3:.3f} (-F2) MeV{note_t}")

def main():
    t0 = time.time()
    run_module_1()
    t1 = time.time(); print(f"  [Module 1 elapsed: {t1 - t0:.1f} s]")
    run_module_2()
    t2 = time.time(); print(f"  [Module 2 elapsed: {t2 - t1:.1f} s]")
    run_module_3()
    t3 = time.time(); print(f"  [Module 3 elapsed: {t3 - t2:.1f} s]")
    scan_res = run_module_4()
    t4 = time.time(); print(f"  [Module 4 elapsed: {t4 - t3:.1f} s]")
    run_module_5(scan_res)
    t5 = time.time(); print(f"  [Module 5 elapsed: {t5 - t4:.1f} s]")
    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {t5 - t0:.2f} s.")
    print("=" * 80)

if __name__ == "__main__":
    main()
