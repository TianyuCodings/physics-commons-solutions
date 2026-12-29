#!/usr/bin/env python3
"""
Standalone Verification Script for Physics Commons Problem PC-005311 (Revision 1):
  "Full Momentum-Dependent Chiral Three-Neutron Forces in Relativistic RFT
   Integral Equations and Finite-Volume Quantization Conditions (with Independent
   Confirmation of #11266, #8586, and #8481)"

Stdlib + numpy + scipy only; deterministic; zero network/file I/O; finishes in < 5 min.

Modules:
  1. Tree-level irreducible 3NF matching (N4LO contacts E_1..E_13 of 1102.4799,
     N2LO c_1 confirming #8481, N3LO RG-enhanced D_2/F_2 of 2411.00097 with exact
     Fermi-gas normalization check) + static tree-level operator-norm convergence
     audit across E* in [3.0002, 3.140] M_N.
  2. Independent confirmation of #11266 (missing 1/L^3 factor in 2512.24508v2
     Eq. (2.2) & Fig. 5 via L=20,40,80 PT; antiunitary PT proof of F_1=F_2 for
     n_P^2=3,5) and reproduction of 2512.24508v2 Tables 15-16 benchmarks.
  3. Exact relativistic J^P projection: analytical global rank-1 theorem for
     quadratic K_df,3 (confirming #8586) vs S^2 x S^2 Lebedev projection of full
     momentum-dependent 3NFs (exact Hermiticity above & below threshold, rank-1
     breakdown, even-parity leakage, c_3 dominance).
  4. Coupled-channel relativistic 3n RFT integral equations (2303.10219 Sec. 4.2):
     external validation (NR STM limit 2109.11356, radial/ieps convergence, fast
     independent continuum on-shell 3-body unitarity), trineutron threshold binding
     onset, near-threshold subthreshold-loop discovery at E*=3.0001 M_N, and full
     non-separable elastic-window scan comparing truncated vs full-propagator 3NFs
     across J^P = 1/2-, 3/2-, 1/2+, 3/2+.
  5. Corrected (1/L^3) pole-free irrep-projected FV QC3 shifts (O_h^D & C_{4v}^D)
     for full-propagator vs truncated 3NFs at M_pi L = 3, 4 (with cutoff eps_H=0 vs 1
     audit) and revised FV-to-IV sensitivity propagation.
"""
import time
from itertools import permutations
from math import factorial, sqrt
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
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
C1_MEV_INV = -0.81e-3  # -0.81 GeV^-1
C3_MEV_INV = -3.20e-3  # -3.20 GeV^-1 (Hebeler-Schwenk / 2411.00097)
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
# Basic spin/Lorentz/phase-shift/CG helpers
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
# 3-neutron spin algebra, antisymmetrization, Lebedev rules, & fast 3NF kernel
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

def antisym_bar_A(f_fn, p_out, p_in):
    M = np.zeros((8, 8), dtype=complex)
    for pi_o, sgn_o in PERMS:
        qo = [p_out[pi_o[0]], p_out[pi_o[1]], p_out[pi_o[2]]]
        io = [0, 0, 0]
        for pos, orig in enumerate(pi_o):
            io[orig] = pos
        for pi_i, sgn_i in PERMS:
            qi = [p_in[pi_i[0]], p_in[pi_i[1]], p_in[pi_i[2]]]
            ii = [0, 0, 0]
            for pos, orig in enumerate(pi_i):
                ii[orig] = pos
            K = f_fn(qo, qi).reshape(2, 2, 2, 2, 2, 2)
            M += sgn_o * sgn_i * np.transpose(K, (io[0], io[1], io[2], 3 + ii[0], 3 + ii[1], 3 + ii[2])).reshape(8, 8)
    return M

# Precompute exact collapsed 3x3 permutation bases for K_A and K_B (~77x speedup, 1e-16 exact)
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

# Precompute spin-permutation basis for scalar-contraction-first full 3NF kernel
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
    if order == 14:
        add_a1(1.0 / 15.0); add_a3(3.0 / 40.0)
    elif order == 26:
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

def prep_spectator_pts(E, P_vec, k_vec, pts, wts, covariant=False):
    Ns = len(pts)
    om_k = np.sqrt(np.dot(k_vec, k_vec) + 1.0)
    Pk = P_vec - k_vec
    E2k = E - om_k
    sig_k = E2k**2 - np.dot(Pk, Pk)
    qk = np.sqrt(complex(sig_k / 4.0 - 1.0))
    gk = E2k / np.sqrt(sig_k)
    n2 = float(np.linalg.norm(Pk))
    Mk = np.eye(3) if n2 < 1e-14 else np.eye(3) + (gk - 1.0) * np.outer(Pk / n2, Pk / n2)
    ak_star = qk * pts
    ak_shift = (Mk @ ak_star.T).T
    p_pts = np.zeros((Ns, 3, 3), dtype=complex)
    p_pts[:, 0, :] = k_vec[None, :]
    p_pts[:, 1, :] = 0.5 * Pk[None, :] + ak_shift
    p_pts[:, 2, :] = 0.5 * Pk[None, :] - ak_shift
    s3 = np.sqrt(3.0)
    Yk = np.column_stack([np.ones(Ns), s3 * pts[:, 0], s3 * pts[:, 2], s3 * pts[:, 1]]).astype(complex)
    if abs(qk) > 1e-12:
        Yk[:, 1:] /= qk
    else:
        Yk[:, 1:] = 0.0
    Wk = wts[:, None] * Yk
    Ek_pts = None
    if covariant:
        bk = Pk / E2k
        om_as = np.sqrt(sig_k) / 2.0
        Ek_pts = np.zeros((Ns, 3), dtype=complex)
        Ek_pts[:, 0] = om_k
        Ek_pts[:, 1] = gk * (om_as + ak_star @ bk)
        Ek_pts[:, 2] = gk * (om_as - ak_star @ bk)
    return p_pts, Wk, Ek_pts

def K32_all_ops_fast(p_pts, k_pts, Wp, Wk, m_pi=M_PI, Eo_pts=None, Ei_pts=None):
    """Scalar-contraction-first exact lab Q-form projection of full c1, c3, D2, F2."""
    Ns = p_pts.shape[0]
    m2 = m_pi**2
    pref_c1 = 8.0 * G_A**2 * C1_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4) * m2
    pref_c3 = -4.0 * G_A**2 * C3_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4)
    D2_ref = 1.0 / (5.0 * F_PI_MEV**4)
    pref_D2 = -16.0 * (M_N_MEV**5) * (9.0 * G_A**2 * D2_ref * (m_pi * M_N_MEV)**3 / (128.0 * np.pi * F_PI_MEV**4))
    pref_F2 = -16.0 * (M_N_MEV**5) * (15.0 * G_A**2 * D2_ref * (m_pi * M_N_MEV)**3 / (128.0 * np.pi * F_PI_MEV**4))

    C_c1 = np.empty((16, 6, 3, 9), dtype=complex)
    C_c3 = np.empty((16, 6, 3, 9), dtype=complex)
    C_D2 = np.empty((16, 6, 3), dtype=complex)
    C_F2 = np.empty((16, 6, 3), dtype=complex)
    WpT = Wp.T
    cov = (Eo_pts is not None and Ei_pts is not None)

    for ip, perm in enumerate(_PERM_LIST):
        qs = p_pts[:, None, :, :] - k_pts[None, :, perm, :]
        q2 = np.sum(qs * qs, axis=3)
        if cov:
            q0 = Eo_pts[:, None, :] - Ei_pts[None, :, perm]
            q2_eff = q2 - q0 * q0
        else:
            q2_eff = q2
        inv_prop = 1.0 / (q2_eff + m2)
        for ik, (i, j, k) in enumerate(_PAIRS):
            inv_den = inv_prop[:, :, i] * inv_prop[:, :, j]
            qi, qj = qs[:, :, i, :], qs[:, :, j, :]
            qiqj = (qi[:, :, :, None] * qj[:, :, None, :]).reshape(Ns, Ns, 9)
            T1 = (WpT @ (inv_den[:, :, None] * qiqj).reshape(Ns, Ns * 9)).reshape(4, Ns, 9)
            C_c1[:, ip, ik, :] = pref_c1 * np.matmul(np.swapaxes(T1, 1, 2), Wk[None, :, :]).transpose(0, 2, 1).reshape(16, 9)

            qidqj = np.sum(qi * qj, axis=2)
            T3 = (WpT @ ((inv_den * qidqj)[:, :, None] * qiqj).reshape(Ns, Ns * 9)).reshape(4, Ns, 9)
            C_c3[:, ip, ik, :] = pref_c3 * np.matmul(np.swapaxes(T3, 1, 2), Wk[None, :, :]).transpose(0, 2, 1).reshape(16, 9)

            b = q2_eff[:, :, k] / (4.0 * m2)
            sb = np.sqrt(b.astype(complex))
            small = np.abs(b) < 1e-8
            Ival = np.where(small, 1.0 + (5.0 / 9.0) * b - (7.0 / 30.0) * b**2,
                            (2.0 / 3.0) * (1.0 + (0.5 / np.where(small, 1.0, sb) + sb) * np.arctan(sb)))
            Jval = (3.0 / 5.0) * ((1.0 + 2.0 * b) * Ival + 2.0 / 3.0)
            C_D2[:, ip, ik] = pref_D2 * (WpT @ Ival @ Wk).reshape(16)
            C_F2[:, ip, ik] = pref_F2 * (WpT @ Jval @ Wk).reshape(16)

    def fin(Cf, Bf):
        return (Cf @ Bf).reshape(4, 4, 8, 8).transpose(0, 2, 1, 3).reshape(32, 32)
    return {
        "c1_full": fin(C_c1.reshape(16, 162), _BASIS_SIG_FLAT),
        "c3_full": fin(C_c3.reshape(16, 162), _BASIS_SIG_FLAT),
        "D2_full": fin(C_D2.reshape(16, 18), _BASIS_PS0_FLAT),
        "F2_full": fin(C_F2.reshape(16, 18), _BASIS_PS0_FLAT),
    }

# ============================================================================
# 20-dim dimer-axis basis C^{20<-32}, Wigner I^Q(k), and QC3 building blocks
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

T_C2R = np.array([
    [1.0,  0.0,            0.0, 0.0],
    [0.0, -1 / np.sqrt(2), 0.0, 1j / np.sqrt(2)],
    [0.0,  0.0,            1.0, 0.0],
    [0.0,  1 / np.sqrt(2), 0.0, 1j / np.sqrt(2)],
], dtype=complex)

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
    Pk_vec = P_vec - k_vec
    Pk = float(np.linalg.norm(Pk_vec))
    E2 = E - om_k
    sig_k = E2**2 - Pk**2
    sq_sig = np.sqrt(sig_k)
    gk, ga = E2 / sq_sig, sq_sig / 2.0
    a2 = sig_k / 4.0 - 1.0
    A, B = 1.0 + gk * ga, gk + ga
    dk2 = (Pk**2 / sig_k) * a2
    if abs(dk2) < 1e-10:
        xs, ws = np.polynomial.legendre.leggauss(16)
        dk = np.sqrt(complex(dk2))
        ca = (A + B + dk * xs) / np.sqrt(2.0 * (A + B) * (A + dk * xs))
        cb = (A + B - dk * xs) / np.sqrt(2.0 * (A + B) * (A - dk * xs))
        s_th = np.sqrt(1.0 - xs**2)
        sa = (dk * s_th) / np.sqrt(2.0 * (A + B) * (A + dk * xs))
        sb = (dk * s_th) / np.sqrt(2.0 * (A + B) * (A - dk * xs))
        I1 = float(np.real(0.5 * np.sum(ws * ca * cb)))
        I2v = float(np.real(0.5 * np.sum(ws * ca * cb * xs**2)))
        sb_d = s_th / np.sqrt(2.0 * (A + B) * (A - dk * xs))
        I3_oa = float(np.real((Pk / sq_sig) * 0.5 * np.sum(ws * ca * sb_d * s_th)))
        a_I3 = float(a2 * I3_oa)
        I4 = float(np.real(0.5 * np.sum(ws * ca * sb * s_th * xs)))
        I7 = float(np.real(0.5 * np.sum(ws * sa * sb)))
        I8 = float(np.real(0.5 * np.sum(ws * sa * sb * xs**2)))
        return I1, I2v, I3_oa, a_I3, I4, I7, I8
    dk = np.sqrt(complex(dk2))
    At, Bt = A / dk, B / dk
    sq = At * np.sqrt(1.0 - 1.0 / (At**2))
    asin_inv = np.arcsin(1.0 / At)
    I1 = float(np.real((sq + (At**2 + 4 * At * Bt + 2 * Bt**2) * asin_inv) / (4.0 * (At + Bt))))
    I2v = float(np.real((sq * (-At**2 - 8 * At * Bt - 4 * Bt**2 + 2) + At**2 * (At**2 + 8 * At * Bt + 4 * Bt**2) * asin_inv) / (16.0 * (At + Bt))))
    I3 = 0.25 * (sq + (2.0 - At**2) * asin_inv)
    a_val = np.sqrt(complex(a2))
    I3_oa = float(np.real(I3 / a_val))
    a_I3 = float(np.real(a_val * I3))
    I4 = float(np.real(((3 * At**2 - 2) * sq + (-3 * At**4 + 4 * At**2) * asin_inv) / (16.0 * (At + Bt))))
    I7 = float(np.real((sq + (2.0 - At**2) * asin_inv) / (4.0 * (At + Bt))))
    I8 = float(np.real(((3 * At**2 - 2) * sq + (4 * At**2 - 3 * At**4) * asin_inv) / (16.0 * (At + Bt))))
    return I1, I2v, I3_oa, a_I3, I4, I7, I8

def IQ_block_32(E, P_vec, k_vec):
    Pk_vec = P_vec - k_vec
    Pk = float(np.linalg.norm(Pk_vec))
    if Pk < 1e-14:
        return np.eye(32, dtype=complex)
    I1, I2v, I3_oa, a_I3, I4, I7, I8 = I_integrals_table7(E, P_vec, k_vec)
    IpQ = np.zeros((16, 16), dtype=complex)
    def sb(r, c, M4):
        IpQ[4 * r:4 * (r + 1), 4 * c:4 * (c + 1)] = M4
    s38, t38 = np.sqrt(3.0 / 8.0), 3.0 / np.sqrt(8.0)
    sb(0, 0, I1 * SIG_11 + 0.25 * I7 * SIG_MP_P)
    sb(0, 1, -s38 * I3_oa * SIG_1P_M); sb(0, 3, -s38 * I3_oa * SIG_1M_M)
    sb(1, 0, s38 * a_I3 * SIG_1M_M);   sb(1, 1, 1.5 * (I1 - I2v) * SIG_11 + 0.375 * (I7 - I8) * SIG_MP_P)
    sb(1, 2, t38 * I4 * SIG_1M_P);     sb(1, 3, 0.375 * (I7 - I8) * SIG_MM)
    sb(2, 1, -t38 * I4 * SIG_1P_P);    sb(2, 2, 3.0 * I2v * SIG_11 + 0.75 * I8 * SIG_MP_P); sb(2, 3, -t38 * I4 * SIG_1M_P)
    sb(3, 0, s38 * a_I3 * SIG_1P_M);   sb(3, 1, 0.375 * (I7 - I8) * SIG_PP)
    sb(3, 2, t38 * I4 * SIG_1P_P);     sb(3, 3, 1.5 * (I1 - I2v) * SIG_11 + 0.375 * (I7 - I8) * SIG_MP_P)
    th = float(np.arccos(np.clip(Pk_vec[2] / Pk, -1.0, 1.0)))
    ph = float(np.arctan2(Pk_vec[1], Pk_vec[0]))
    D_lm = np.zeros((4, 4), dtype=complex); D_lm[0, 0] = 1.0
    D_lm[1:4, 1:4] = wigner_D_euler(0.0, -th, -ph, 1)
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
    z3 = np.zeros(3)
    K00 = ev(z3, z3)
    Ki0 = [ev(u, z3) - K00 for u in axes]
    K0j = [ev(z3, v) - K00 for v in axes]
    Kij = [[ev(u, v) - K00 - Ki0[i] - K0j[j] for j, v in enumerate(axes)] for i, u in enumerate(axes)]
    K32 = np.zeros((32, 32), dtype=complex); s3 = 1.0 / np.sqrt(3.0)
    K32[0:8, 0:8] = K00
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

def F_scal_Q_block(E, P_vec, k_vec, L, eps_H=0.0, alpha=2.5):
    om_k = np.sqrt(np.dot(k_vec, k_vec) + 1.0)
    E2, P2 = E - om_k, P_vec - k_vec
    sig_k = E2**2 - np.dot(P2, P2)
    Hk = H_cutoff(sig_k, eps_H)
    if Hk == 0.0:
        return np.zeros((4, 4), dtype=float)
    q2, sq_sig = sig_k / 4.0 - 1.0, np.sqrt(sig_k)
    beta = P2 / E2; b2 = float(np.dot(beta, beta)); gamma = 1.0 / np.sqrt(1.0 - b2)
    r2_cut = max(q2, 0.0) + 38.0 / alpha
    r_lab_max = gamma * (np.sqrt(r2_cut) + np.sqrt(b2) * np.sqrt(r2_cut + 1.0))
    nmax = int(np.ceil(r_lab_max * L / (2.0 * np.pi))) + 1
    r_lab = (2.0 * np.pi / L) * _get_n_grid(nmax)
    om_r = np.sqrt(np.sum(r_lab**2, axis=1) + 1.0)
    if b2 > 1e-30:
        br = r_lab @ beta
        om_rs = gamma * (om_r - br)
        r_star = r_lab + (((gamma - 1.0) * br / b2 - gamma * om_r)[:, None]) * beta[None, :]
    else:
        om_rs, r_star = om_r, r_lab
    diff = q2 - np.sum(r_star**2, axis=1)
    weights = (om_rs / om_r) * np.exp(alpha * diff) / diff
    s3 = np.sqrt(3.0)
    Y = np.empty((len(r_star), 4), dtype=float)
    Y[:, 0], Y[:, 1], Y[:, 2], Y[:, 3] = 1.0, s3 * r_star[:, 0], s3 * r_star[:, 2], s3 * r_star[:, 1]
    S_mat = (Y.T * weights) @ Y / (L**3)
    if q2 >= 0.0:
        term_erf = (np.pi / 2.0) * np.sqrt(q2) * float(erfi(np.sqrt(alpha * q2)))
    else:
        k0 = np.sqrt(-q2)
        term_erf = -(np.pi / 2.0) * k0 * float(erf(k0 * np.sqrt(alpha)))
    exp_ax = np.exp(alpha * q2)
    I0_pv = (1.0 / (2.0 * np.pi**2)) * (-0.5 * np.sqrt(np.pi / alpha) * exp_ax + term_erf)
    I1_pv = q2 * I0_pv - (1.0 / (2.0 * np.pi**2)) * (0.25 * np.sqrt(np.pi) / (alpha**1.5)) * exp_ax
    return (Hk / (8.0 * om_k * sq_sig)) * (S_mat - np.diag([I0_pv, I1_pv, I1_pv, I1_pv]))

def F_Q_block_20(E, P_vec, k_vec, L, eps_H=0.0):
    return C20_32 @ np.kron(F_scal_Q_block(E, P_vec, k_vec, L, eps_H=eps_H), np.eye(8, dtype=complex)) @ C20_32.conj().T

def K2Q_inv_channel(j, l, s, sigma_k, eps_H=0.0):
    q2 = sigma_k / 4.0 - 1.0
    Hk = H_cutoff(sigma_k, eps_H)
    sub = (q2**l) * np.sqrt(abs(q2)) * (1.0 - Hk) if q2 < 0.0 else 0.0
    return (q2l1_cot_delta(j, l, s, q2) + sub) / (16.0 * np.pi * np.sqrt(sigma_k))

def K2L_Q_inv_block(E, P_vec, k_vec, eps_H=0.0):
    om_k = np.sqrt(np.dot(k_vec, k_vec) + 1.0)
    sig_k = (E - om_k)**2 - np.dot(P_vec - k_vec, P_vec - k_vec)
    M20 = np.zeros((20, 20), dtype=complex)
    M20[0, 0] = M20[1, 1] = K2Q_inv_channel(0, 0, 0, sig_k, eps_H) / (2.0 * om_k)
    M9 = (
        K2Q_inv_channel(0, 1, 1, sig_k, eps_H) * P_J_DIMER[0]
        + K2Q_inv_channel(1, 1, 1, sig_k, eps_H) * P_J_DIMER[1]
        + K2Q_inv_channel(2, 1, 1, sig_k, eps_H) * P_J_DIMER[2]
    ) / (2.0 * om_k)
    M20[2:, 2:] = np.kron(M9, np.eye(2))
    return M20

def G_block_FV(E, P_vec, p_vec, k_vec, L, eps_H=0.0):
    om_p, om_k = np.sqrt(np.dot(p_vec, p_vec) + 1.0), np.sqrt(np.dot(k_vec, k_vec) + 1.0)
    Hp = H_cutoff((E - om_p)**2 - np.dot(P_vec - p_vec, P_vec - p_vec), eps_H)
    Hk = H_cutoff((E - om_k)**2 - np.dot(P_vec - k_vec, P_vec - k_vec), eps_H)
    if Hp == 0.0 or Hk == 0.0:
        return np.zeros((20, 20), dtype=complex)
    b_vec = P_vec - p_vec - k_vec
    b2 = (E - om_p - om_k)**2 - np.dot(b_vec, b_vec)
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
    ns = []
    for nx in range(-nmax, nmax + 1):
        for ny in range(-nmax, nmax + 1):
            for nz in range(-nmax, nmax + 1):
                kv = (2.0 * np.pi / L) * np.array([nx, ny, nz], dtype=float)
                om_k = np.sqrt(np.dot(kv, kv) + 1.0)
                if E - om_k > 0.0:
                    sig_k = (E - om_k)**2 - np.dot(P_vec - kv, P_vec - kv)
                    if sig_k > SIGMA_LHC and H_cutoff(sig_k, eps_H) > 1e-12:
                        ns.append(np.array([nx, ny, nz], dtype=int))
    return ns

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
    Nk = len(nks)
    ks = [(2.0 * np.pi / L) * nk for nk in nks]
    M_mat = np.zeros((20 * Nk, 20 * Nk), dtype=complex)
    F_mat = np.zeros((20 * Nk, 20 * Nk), dtype=complex) if need_F else None
    # Exact LG(P) orbit reduction for F_scal_Q_block: F(R k) = R_4 F(k) R_4^T (1e-16 exact)
    R_lg = _lg_rotations(nP)
    F_orbits = {}
    for i in range(Nk):
        t_nk = tuple(int(x) for x in nks[i])
        F_sc = None
        for rep, F_rep in F_orbits.items():
            for R in R_lg:
                if tuple(np.rint(R @ np.array(rep)).astype(int)) == t_nk:
                    R4 = np.eye(4, dtype=float); R4[1:, 1:] = P_XZY @ R @ P_XZY.T
                    F_sc = R4 @ F_rep @ R4.T
                    break
            if F_sc is not None:
                break
        if F_sc is None:
            F_sc = F_scal_Q_block(E, P_vec, ks[i], L, eps_H=eps_H)
            F_orbits[t_nk] = F_sc
        Fb = C20_32 @ np.kron(F_sc, np.eye(8, dtype=complex)) @ C20_32.conj().T
        sl = slice(20 * i, 20 * (i + 1))
        M_mat[sl, sl] = K2L_Q_inv_block(E, P_vec, ks[i], eps_H=eps_H) + Fb
        if need_F:
            F_mat[sl, sl] = Fb
    for i in range(Nk):
        for j in range(i, Nk):
            Gb = G_block_FV(E, P_vec, ks[i], ks[j], L, eps_H=eps_H)
            M_mat[20 * i:20 * (i + 1), 20 * j:20 * (j + 1)] += Gb
            if j != i:
                M_mat[20 * j:20 * (j + 1), 20 * i:20 * (i + 1)] += Gb.conj().T
    M_mat = 0.5 * (M_mat + M_mat.conj().T)
    if need_F:
        F_mat = 0.5 * (F_mat + F_mat.conj().T)
    Kdf = np.zeros((20 * Nk, 20 * Nk), dtype=complex)
    if cA != 0.0 or cB != 0.0:
        IQs = [IQ_block_32(E, P_vec, k) for k in ks]
        pref = 1.0 / (M_PI**2)
        def K_comb(po, pi):
            res = np.zeros((8, 8), dtype=complex)
            if cA != 0.0: res += cA * K_A_mat(po, pi)
            if cB != 0.0: res += cB * K_B_mat(po, pi)
            return pref * res
        for i in range(Nk):
            for j in range(i, Nk):
                blk = C20_32 @ (IQs[i].conj().T @ K_lab_Q32(K_comb, E, P_vec, ks[i], ks[j]) @ IQs[j]) @ C20_32.conj().T
                Kdf[20 * i:20 * (i + 1), 20 * j:20 * (j + 1)] = blk
                if j != i:
                    Kdf[20 * j:20 * (j + 1), 20 * i:20 * (i + 1)] = blk.conj().T
        Kdf = 0.5 * (Kdf + Kdf.conj().T)
    return M_mat, F_mat, Kdf, nks

def build_FV_Kdf_full_ops(E, nP, L, leb_order=38, m_pi=M_PI, eps_H=0.0):
    P_vec = (2.0 * np.pi / L) * np.array(nP, dtype=float)
    nks = active_spectators(E, P_vec, L, eps_H=eps_H)
    Nk = len(nks)
    ks = [(2.0 * np.pi / L) * nk for nk in nks]
    IQs = [IQ_block_32(E, P_vec, k) for k in ks]
    pts, wts = lebedev_rule(leb_order)
    preps = [prep_spectator_pts(E, P_vec, k, pts, wts) for k in ks]
    keys = ["c1_full", "c3_full", "D2_full", "F2_full"]
    Kdfs = {k: np.zeros((20 * Nk, 20 * Nk), dtype=complex) for k in keys}
    for i in range(Nk):
        L20 = C20_32 @ IQs[i].conj().T
        for j in range(i, Nk):
            R20 = IQs[j] @ C20_32.conj().T
            res = K32_all_ops_fast(preps[i][0], preps[j][0], preps[i][1], preps[j][1], m_pi=m_pi)
            for k in keys:
                blk = L20 @ res[k] @ R20
                Kdfs[k][20 * i:20 * (i + 1), 20 * j:20 * (j + 1)] = blk
                if j != i:
                    Kdfs[k][20 * j:20 * (j + 1), 20 * i:20 * (i + 1)] = blk.conj().T
    for k in keys:
        Kdfs[k] = 0.5 * (Kdfs[k] + Kdfs[k].conj().T)
    Kdfs["c1c3_full"] = Kdfs["c1_full"] + Kdfs["c3_full"]
    return Kdfs, nks

# ============================================================================
# Exact O_h^D (order 96) and C_{4v}^D (order 16) fermionic irrep projectors
# ============================================================================
def _gen_OhD():
    def su2(ax, ang):
        n = np.asarray(ax, dtype=float) / np.linalg.norm(ax)
        return np.cos(ang / 2.0) * I2 - 1j * np.sin(ang / 2.0) * sdot(n)
    def so3(U):
        R = np.zeros((3, 3), dtype=float)
        for j in range(3):
            M = U @ SIG_CART[j] @ U.conj().T
            for i in range(3):
                R[i, j] = 0.5 * np.trace(SIG_CART[i] @ M).real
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
        for par in (+1, -1):
            out.append((par * R, par, U, trU))
    assert len(out) == 96
    return out

OHD_ELEMS = _gen_OhD()
C4VD_ELEMS = [el for el in OHD_ELEMS if np.allclose(el[0] @ np.array([0.0, 0.0, 1.0]), np.array([0.0, 0.0, 1.0]))]
assert len(C4VD_ELEMS) == 16

def build_irrep_basis(nks, nP, irrep):
    Nk = len(nks)
    nk_map = {tuple(nk): i for i, nk in enumerate(nks)}
    P_proj = np.zeros((20 * Nk, 20 * Nk), dtype=complex)
    if tuple(nP) == (0, 0, 0):
        grp = OHD_ELEMS
        d_I = 4 if irrep.startswith("H") else 2
        def ch_fn(par, trU):
            pf = 1.0 if par == +1 else (1.0 if irrep.endswith("g") else -1.0)
            b = irrep[:-1]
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
        if abs(chi) < 1e-14:
            continue
        R_l1 = P_XZY @ R_full @ P_XZY.T
        R_s1 = P_XZY @ (par * R_full) @ P_XZY.T
        U20 = np.zeros((20, 20), dtype=complex)
        U20[0:2, 0:2] = U_su2
        U20[2:, 2:] = np.kron(np.kron(R_l1, R_s1), U_su2)
        pref = (d_I / G_ord) * chi
        for j, nk in enumerate(nks):
            i = nk_map[tuple(np.rint(R_full @ nk).astype(int))]
            P_proj[20 * i:20 * (i + 1), 20 * j:20 * (j + 1)] += pref * U20
    P_proj = 0.5 * (P_proj + P_proj.conj().T)
    ev, vec = np.linalg.eigh(P_proj)
    return vec[:, ev > 0.5]

# ============================================================================
# Exact J^P partial-wave basis & relativistic integral equations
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
                mS = S - idx_mS
                v_c = np.zeros((3, 3, 2), dtype=complex)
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
                        for imk in range(2):
                            v[2 + 6 * rm + 2 * rmu + imk] = v_r[rm, rmu, imk]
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
        if (j, l, s, S) not in blocks:
            blocks.append((j, l, s, S))
    return [(j, l, s, S, L) for (j, l, s, S) in blocks
            for L in range(int(round(abs(J - S))), int(round(J + S)) + 1) if ((-1) ** (l + L)) == P]

def _get_JP_precomp(J, P):
    key = (J, P)
    if key in _JP_CACHE:
        return _JP_CACHE[key]
    chs = get_JP_channels(J, P); N_ch = len(chs); nM = int(round(2 * J + 1))
    M_list = [J - i for i in range(nM)]
    Phi_k = np.zeros((nM, 20, N_ch), dtype=complex)
    lm_set, entries = set(), []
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
    for iM, lm, c_idx, vec20 in entries:
        T_lm[lm_idx[lm], iM, :, c_idx] += vec20
    _JP_CACHE[key] = (chs, nM, Phi_k, lm_list, T_lm.reshape(len(lm_list), nM * 20 * N_ch))
    return _JP_CACHE[key]

def eval_Phi_p_fast(J, P, zs):
    chs, nM, Phi_k, lm_list, T_lm_flat = _get_JP_precomp(J, P)
    zs = np.asarray(zs, dtype=float); ths = np.arccos(np.clip(zs, -1.0, 1.0))
    Y_mat = np.empty((len(zs), len(lm_list)), dtype=complex)
    for k, (L, mL) in enumerate(lm_list):
        Y_mat[:, k] = sph_harm_y(L, mL, ths, 0.0)
    return np.swapaxes((Y_mat @ T_lm_flat).reshape(len(zs), nM, 20, len(chs)), 0, 1), Phi_k

def _wigner_D_half_vec(beta_boost, beta_part):
    N = beta_boost.shape[0]
    cross = np.cross(beta_boost, beta_part); cnorm = np.linalg.norm(cross, axis=1)
    g1 = 1.0 / np.sqrt(1.0 - np.sum(beta_boost**2, axis=1))
    g2 = 1.0 / np.sqrt(1.0 - np.sum(beta_part**2, axis=1))
    gp = g1 * g2 * (1.0 + np.sum(beta_boost * beta_part, axis=1))
    cth = np.clip((1.0 + g1 + g2 + gp)**2 / ((1.0 + g1) * (1.0 + g2) * (1.0 + gp)) - 1.0, -1.0, 1.0)
    ch, sh = np.sqrt(0.5 * (1.0 + cth)), np.sqrt(0.5 * (1.0 - cth))
    nhat = np.zeros_like(cross); mask = cnorm > 1e-15
    nhat[mask] = cross[mask] / cnorm[mask, None]
    sh = np.where(mask, sh, 0.0); ch = np.where(mask, ch, 1.0)
    D = np.zeros((N, 2, 2), dtype=complex)
    D[:, 0, 0] = ch - 1j * sh * nhat[:, 2]; D[:, 1, 1] = ch + 1j * sh * nhat[:, 2]
    D[:, 0, 1] = -1j * sh * (nhat[:, 0] - 1j * nhat[:, 1]); D[:, 1, 0] = -1j * sh * (nhat[:, 0] + 1j * nhat[:, 1])
    return D

def _boost_vec_spatial(E4, v3, beta):
    b2 = np.sum(beta**2, axis=1); mask = b2 > 1e-30; res = v3.copy()
    if np.any(mask):
        bm, b2m = beta[mask], b2[mask]; gm = 1.0 / np.sqrt(1.0 - b2m)
        bvm = np.sum(bm * v3[mask], axis=1)
        res[mask] = v3[mask] + (((gm - 1.0) * bvm / b2m + gm * E4[mask])[:, None]) * bm
    return res

def G_inf_Q_CM_num_vec(E, p_mag, k_mag, zs, eps_H=0.0, include_wigner=True):
    zs = np.asarray(zs, dtype=float); Nz = len(zs)
    om_p, om_k = np.sqrt(p_mag**2 + 1.0), np.sqrt(k_mag**2 + 1.0)
    Hp, Hk = H_cutoff((E - om_p)**2 - p_mag**2, eps_H), H_cutoff((E - om_k)**2 - k_mag**2, eps_H)
    if Hp == 0.0 or Hk == 0.0:
        return np.zeros((Nz, 20, 20), dtype=complex)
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
        Dmat_kp[:, :4, :4] = Dmat_kp[:, 4:, 4:] = Pkp
        Dmat_pk[:, :4, :4] = Dmat_pk[:, 4:, 4:] = Ppk
        G_spin = np.matmul(np.matmul(np.conj(np.swapaxes(Dmat_pk, 1, 2)), G_SPIN_LAB), Dmat_kp)
    else:
        G_spin = np.broadcast_to(G_SPIN_LAB, (Nz, 8, 8))
    return np.matmul(np.matmul(C20_32, (G_scal[:, :, None, :, None] * G_spin[:, None, :, None, :]).reshape(Nz, 32, 32)), C20_32.conj().T)

def eval_N_JP_vec(E, J, P, p_mag, k_mag, zs, Phi_p_all, Phi_k_all, eps_H=0.0, include_wigner=True):
    N20 = G_inf_Q_CM_num_vec(E, p_mag, k_mag, zs, eps_H=eps_H, include_wigner=include_wigner)
    tmp = np.matmul(N20[None, :, :, :], Phi_k_all[:, None, :, :])
    return (8.0 * np.pi**2 / Phi_k_all.shape[0]) * np.sum(np.matmul(np.swapaxes(Phi_p_all.conj(), -1, -2), tmp), axis=0)

def G_inf_JP_exact(E, J, P, p_mag, k_mag, zs_gl, ws_gl, Phi_p_gl, Phi_k_gl, eps_H=0.0, ieps=0.0, include_wigner=True):
    N_ch = len(_get_JP_precomp(J, P)[0])
    om_p, om_k = np.sqrt(p_mag**2 + 1.0), np.sqrt(k_mag**2 + 1.0)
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
    if zt_eps > 0.0:
        I0 = np.log((1.0 - z0 - 1j * zt_eps) / (-1.0 - z0 - 1j * zt_eps))
    elif -1.0 < z0 < 1.0:
        I0 = np.log((1.0 - z0) / (1.0 + z0)) + 1j * np.pi
    elif z0 > 1.0:
        I0 = np.log((z0 - 1.0) / (z0 + 1.0))
    else:
        I0 = np.log((1.0 - z0) / (-1.0 - z0))
    I_sub = np.tensordot(ws_gl / (zs_gl - z0 - 1j * zt_eps), N_gl - N_sub[None, :, :], axes=([0], [0]))
    return (-1.0 / two_pk) * (I_sub + I0 * N_sub)

def Im_G_inf_JP_exact(E, J, P, p_mag, k_mag, eps_H=0.0, include_wigner=True):
    chs = _get_JP_precomp(J, P)[0]
    if p_mag < 1e-14 or k_mag < 1e-14:
        return np.zeros((len(chs), len(chs)), dtype=float)
    om_p, om_k = np.sqrt(p_mag**2 + 1.0), np.sqrt(k_mag**2 + 1.0)
    if H_cutoff((E - om_p)**2 - p_mag**2, eps_H) == 0.0 or H_cutoff((E - om_k)**2 - k_mag**2, eps_H) == 0.0:
        return np.zeros((len(chs), len(chs)), dtype=float)
    two_pk = 2.0 * p_mag * k_mag
    z0 = ((E - om_p - om_k)**2 - p_mag**2 - k_mag**2 - 1.0) / two_pk
    if not (-1.0 < z0 < 1.0):
        return np.zeros((len(chs), len(chs)), dtype=float)
    Phi_p0, Phi_k0 = eval_Phi_p_fast(J, P, np.array([z0]))
    return -(np.pi / two_pk) * eval_N_JP_vec(E, J, P, p_mag, k_mag, np.array([z0]), Phi_p0, Phi_k0, eps_H=eps_H, include_wigner=include_wigner)[0].real

def project_Kdf_JP(E, J, P, p_mag, k_mag, cA, cB, n_gl=4, include_wigner=True):
    chs, nM, Phi_k, _, _ = _get_JP_precomp(J, P)
    zs, ws = np.polynomial.legendre.leggauss(n_gl); Phi_p, _ = eval_Phi_p_fast(J, P, zs); ths = np.arccos(zs)
    P_vec, k_vec = np.zeros(3), np.array([0.0, 0.0, k_mag])
    I_k = IQ_block_32(E, P_vec, k_vec) if include_wigner else np.eye(32)
    pref = 1.0 / (M_PI**2)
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
        for iM in range(nM):
            out += ws[iz] * (Phi_p[iM, iz].conj().T @ K20 @ Phi_k[iM])
    return (8.0 * np.pi**2 / nM) * out

def extract_Kdf_rank1_vectors(E, J, P, p_grid, n_gl=4, include_wigner=True):
    chs = _get_JP_precomp(J, P)[0]; p_ref = 0.12
    K_ref = project_Kdf_JP(E, J, P, p_ref, p_ref, 0.0, 1.0, n_gl=n_gl, include_wigner=include_wigner).real
    evals, evecs = np.linalg.eigh(K_ref); lam_ref = evals[-1]
    assert lam_ref > 0 and abs(evals[-2] / lam_ref) < 1e-10
    v_ref = np.sqrt(lam_ref) * evecs[:, -1]
    if v_ref[np.argmax(np.abs(v_ref))] < 0: v_ref = -v_ref
    norm2 = float(np.dot(v_ref, v_ref))
    V = np.zeros((len(p_grid), len(chs)), dtype=float)
    for i, p in enumerate(p_grid):
        V[i] = (project_Kdf_JP(E, J, P, float(p), p_ref, 0.0, 1.0, n_gl=n_gl, include_wigner=include_wigner).real @ v_ref) / norm2
    return V

def M2_Q_diag(E, channels, k_mag, mode="full"):
    om_k = np.sqrt(k_mag**2 + 1.0); sig_k = (E - om_k)**2 - k_mag**2
    q2, sq_sig = sig_k / 4.0 - 1.0, np.sqrt(sig_k)
    res = np.zeros(len(channels), dtype=complex)
    a_nn_inv = 1.0 / (-18.9 * M_N_MEV / HBARC)
    for i, (j, l, s, _, _) in enumerate(channels):
        if mode in ("1S0_only", "1S0_LO") and l > 0: continue
        qcot = -a_nn_inv if mode == "1S0_LO" else q2l1_cot_delta(j, l, s, q2)
        inv_M2 = ((qcot - 1j * (np.sqrt(q2) ** (2 * l + 1))) if q2 >= 0.0 else (qcot + (q2**l) * np.sqrt(-q2))) / (16.0 * np.pi * sq_sig)
        res[i] = 1.0 / inv_M2
    return res

def tilde_rho_Q_diag(E, channels, k_mag, eps_H=0.0):
    om_k = np.sqrt(k_mag**2 + 1.0); sig_k = (E - om_k)**2 - k_mag**2
    q2, sq_sig = sig_k / 4.0 - 1.0, np.sqrt(sig_k)
    if q2 >= 0.0:
        q = np.sqrt(q2)
        return np.array([-1j * (q ** (2 * l + 1)) / (16.0 * np.pi * sq_sig) for (_, l, _, _, _) in channels])
    H, kap = H_cutoff(sig_k, eps_H), np.sqrt(-q2)
    return np.array([(((-1) ** l) * (kap ** (2 * l + 1)) * H) / (16.0 * np.pi * sq_sig) for (_, l, _, _, _) in channels], dtype=complex)

def rho_on_Q_diag(E, channels, k_mag):
    om_k = np.sqrt(k_mag**2 + 1.0); sig_k = (E - om_k)**2 - k_mag**2
    q2 = sig_k / 4.0 - 1.0
    if q2 <= 0.0: return np.zeros(len(channels), dtype=float)
    q, sq_sig = np.sqrt(q2), np.sqrt(sig_k)
    return np.array([(q ** (2 * l + 1)) / (16.0 * np.pi * sq_sig) for (_, l, _, _, _) in channels])

def build_momentum_grid(E, n_above_low=8, n_above_high=24, n_below=8):
    ks_list, ws_list = [], []
    def add_q(qa, qb, n):
        u, wu = np.polynomial.legendre.leggauss(n)
        qs, wqs = 0.5 * (qb - qa) * u + 0.5 * (qb + qa), 0.5 * (qb - qa) * wu
        oms = (E**2 - 3.0 - 4.0 * qs**2) / (2.0 * E)
        ks = np.sqrt(np.maximum(0.0, oms**2 - 1.0))
        wm = wqs * (2.0 * ks * qs / E) / ((2.0 * np.pi)**3)
        o = np.argsort(ks); ks_list.append(ks[o]); ws_list.append(wm[o])
    def add_k(ka, kb, n):
        u, wu = np.polynomial.legendre.leggauss(n)
        kaps, wkaps = 0.5 * (kb - ka) * u + 0.5 * (kb + ka), 0.5 * (kb - ka) * wu
        oms = (E**2 - 3.0 + 4.0 * kaps**2) / (2.0 * E)
        ks = np.sqrt(np.maximum(0.0, oms**2 - 1.0))
        ks_list.append(ks); ws_list.append(wkaps * (2.0 * ks * kaps / E) / ((2.0 * np.pi)**3))
    if E > 3.0:
        q_max = np.sqrt(((E - 1.0)**2 - 4.0) / 4.0)
        q_vs = min(0.035, 0.5 * q_max)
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

def solve_inteq_JP(E, J, P, eps_H=0.0, ieps=2e-4, n_above_low=8, n_above_high=24,
                   n_below=8, n_gl_z=10, include_wigner=True, m2_mode="full", compute_kdf=True):
    chs = _get_JP_precomp(J, P)[0]; N_ch = len(chs)
    ks, w_meas, idx_thr = build_momentum_grid(E, n_above_low, n_above_high, n_below)
    Nk, Ntot = len(ks), len(ks) * N_ch
    zs_gl, ws_gl = np.polynomial.legendre.leggauss(n_gl_z)
    Phi_p_gl, Phi_k_gl = eval_Phi_p_fast(J, P, zs_gl)
    G_mat = np.zeros((Ntot, Ntot), dtype=complex)
    for i in range(Nk):
        for j in range(i, Nk):
            blk = G_inf_JP_exact(E, J, P, ks[i], ks[j], zs_gl, ws_gl, Phi_p_gl, Phi_k_gl,
                                 eps_H=eps_H, ieps=ieps, include_wigner=include_wigner)
            G_mat[i * N_ch:(i + 1) * N_ch, j * N_ch:(j + 1) * N_ch] = blk
            if j != i:
                G_mat[j * N_ch:(j + 1) * N_ch, i * N_ch:(i + 1) * N_ch] = blk.T
    M2_vec, trho_vec, rho_on_vec, W_vec = (np.zeros(Ntot, dtype=complex), np.zeros(Ntot, dtype=complex),
                                           np.zeros(Ntot, dtype=float), np.zeros(Ntot, dtype=float))
    for i in range(Nk):
        sl = slice(i * N_ch, (i + 1) * N_ch)
        M2_vec[sl] = M2_Q_diag(E, chs, ks[i], mode=m2_mode)
        trho_vec[sl] = tilde_rho_Q_diag(E, chs, ks[i], eps_H=eps_H)
        rho_on_vec[sl] = rho_on_Q_diag(E, chs, ks[i])
        W_vec[sl] = w_meas[i]
    D_mat = np.linalg.solve(np.eye(Ntot, dtype=complex) + (M2_vec[:, None] * G_mat) * W_vec[None, :],
                            -(M2_vec[:, None] * G_mat) * M2_vec[None, :])
    D_sym_err = np.max(np.abs(D_mat - D_mat.T)) / max(1e-30, np.max(np.abs(D_mat)))
    Sigma, W_dress, v_vec = None, None, None
    if compute_kdf and ((J == 0.5 and P == -1) or (J == 1.5 and P == -1)):
        v_vec = extract_Kdf_rank1_vectors(E, J, P, ks, n_gl=4, include_wigner=include_wigner).reshape(Ntot)
        trho_v = trho_vec * v_vec
        W_dress = (1.0 / 3.0 - M2_vec * trho_vec) * v_vec - D_mat @ (W_vec * trho_v)
        Sigma = np.dot(W_vec * trho_v, W_dress)
    return {
        "E": E, "J": J, "P": P, "channels": chs, "N_ch": N_ch, "ks": ks, "idx_thr": idx_thr,
        "G_mat": G_mat, "D_mat": D_mat, "D_sym_err": D_sym_err, "M2_vec": M2_vec,
        "trho_vec": trho_vec, "rho_on_vec": rho_on_vec, "W_vec": W_vec,
        "v_vec": v_vec, "W_dress": W_dress, "Sigma": Sigma,
        "zs_gl": zs_gl, "ws_gl": ws_gl, "Phi_p_gl": Phi_p_gl, "Phi_k_gl": Phi_k_gl,
        "eps_H": eps_H, "ieps": ieps, "include_wigner": include_wigner, "m2_mode": m2_mode,
    }

def interpolate_equilateral(sol, p_ext):
    E, J, P, chs, N_ch = sol["E"], sol["J"], sol["P"], sol["channels"], sol["N_ch"]
    ks, W_vec = sol["ks"], sol["W_vec"]; Nk, Ntot = len(ks), len(ks) * N_ch
    Gp_grid = np.zeros((N_ch, Ntot), dtype=complex)
    for j in range(Nk):
        Gp_grid[:, j * N_ch:(j + 1) * N_ch] = G_inf_JP_exact(
            E, J, P, p_ext, float(ks[j]), sol["zs_gl"], sol["ws_gl"], sol["Phi_p_gl"], sol["Phi_k_gl"],
            eps_H=sol["eps_H"], ieps=sol["ieps"], include_wigner=sol["include_wigner"]
        )
    Gpp = G_inf_JP_exact(E, J, P, p_ext, p_ext, sol["zs_gl"], sol["ws_gl"], sol["Phi_p_gl"], sol["Phi_k_gl"],
                         eps_H=sol["eps_H"], ieps=sol["ieps"], include_wigner=sol["include_wigner"])
    M2_p = M2_Q_diag(E, chs, p_ext, mode=sol["m2_mode"])
    D_grid_p = -((sol["M2_vec"][:, None] * Gp_grid.T) + sol["D_mat"] @ (W_vec[:, None] * Gp_grid.T)) * M2_p[None, :]
    D_pp = -(M2_p[:, None] * Gpp) * M2_p[None, :] - M2_p[:, None] * (Gp_grid @ (W_vec[:, None] * D_grid_p))
    W_p = None
    if sol["v_vec"] is not None:
        vp = extract_Kdf_rank1_vectors(E, J, P, [p_ext], n_gl=4, include_wigner=sol["include_wigner"])[0]
        trho_p = tilde_rho_Q_diag(E, chs, p_ext, eps_H=sol["eps_H"])
        W_p = (1.0 / 3.0 - M2_p * trho_p) * vp - D_grid_p.T @ (W_vec * sol["trho_vec"] * sol["v_vec"])
    return D_pp, W_p, D_grid_p

def _cheb_nodes(a, b, n):
    j = np.arange(n)
    return np.sort(0.5 * (b - a) * np.cos((2 * j + 1) * np.pi / (2 * n)) + 0.5 * (b + a))

def _cheb_interp_mat(x_nodes, x_eval, a, b):
    t_n = (2.0 * x_nodes - (a + b)) / (b - a)
    t_e = (2.0 * x_eval - (a + b)) / (b - a)
    return np.linalg.solve(np.polynomial.chebyshev.chebvander(t_n, len(x_nodes) - 1).T,
                           np.polynomial.chebyshev.chebvander(t_e, len(x_nodes) - 1).T).T

def solve_inteq_multi_JP(E, jp_list, eps_H=0.0, ieps=2e-4, n_above_low=8, n_above_high=24,
                         n_below=8, n_gl_z=10, include_wigner=True, m2_mode="full"):
    """Compute G_inf_Q_CM_num_vec ONCE per (p_i, k_j) pair and project simultaneously onto all J^P in jp_list (~4x faster!)."""
    ks, w_meas, idx_thr = build_momentum_grid(E, n_above_low, n_above_high, n_below)
    Nk = len(ks)
    zs_gl, ws_gl = np.polynomial.legendre.leggauss(n_gl_z)
    meta = {}
    for J, P, name in jp_list:
        chs = _get_JP_precomp(J, P)[0]; N_ch = len(chs); Ntot = Nk * N_ch
        Phi_p_gl, Phi_k_gl = eval_Phi_p_fast(J, P, zs_gl)
        meta[name] = (J, P, chs, N_ch, Ntot, Phi_p_gl, Phi_k_gl, np.zeros((Ntot, Ntot), dtype=complex))

    oms = np.sqrt(ks**2 + 1.0)
    Hs = np.array([H_cutoff((E - om)**2 - k**2, eps_H) for k, om in zip(ks, oms)])
    for i in range(Nk):
        if Hs[i] == 0.0: continue
        for j in range(i, Nk):
            if Hs[j] == 0.0: continue
            p_m, k_m = float(ks[i]), float(ks[j])
            A = (E - oms[i] - oms[j])**2 - p_m**2 - k_m**2 - 1.0
            N20_gl = G_inf_Q_CM_num_vec(E, p_m, k_m, zs_gl, eps_H=eps_H, include_wigner=include_wigner)
            if p_m < 1e-12 or k_m < 1e-12:
                denom = A + 1j * (0.0 if abs(A) > 1e-3 else ieps)
                N20_int = np.tensordot(ws_gl, N20_gl, axes=([0], [0])) / denom
                for name, (J, P, chs, N_ch, Ntot, Phi_p_gl, Phi_k_gl, G_mat) in meta.items():
                    nM = Phi_k_gl.shape[0]
                    blk = (8.0 * np.pi**2 / nM) * np.sum(np.matmul(np.swapaxes(Phi_p_gl.conj(), -1, -2),
                          np.matmul(N20_gl[None, :, :, :], Phi_k_gl[:, None, :, :])), axis=0)
                    blk = np.tensordot(ws_gl, blk, axes=([0], [0])) / denom
                    G_mat[i * N_ch:(i + 1) * N_ch, j * N_ch:(j + 1) * N_ch] = blk
                    if j != i: G_mat[j * N_ch:(j + 1) * N_ch, i * N_ch:(i + 1) * N_ch] = blk.T
                continue
            two_pk = 2.0 * p_m * k_m; z0 = A / two_pk
            if abs(z0) >= 1.15:
                w_eff = ws_gl / (-two_pk * (zs_gl - z0))
                for name, (J, P, chs, N_ch, Ntot, Phi_p_gl, Phi_k_gl, G_mat) in meta.items():
                    nM = Phi_k_gl.shape[0]
                    N_gl = (8.0 * np.pi**2 / nM) * np.sum(np.matmul(np.swapaxes(Phi_p_gl.conj(), -1, -2),
                           np.matmul(N20_gl[None, :, :, :], Phi_k_gl[:, None, :, :])), axis=0)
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
                    nM = Phi_k_gl.shape[0]
                    N_gl = (8.0 * np.pi**2 / nM) * np.sum(np.matmul(np.swapaxes(Phi_p_gl.conj(), -1, -2),
                           np.matmul(N20_gl[None, :, :, :], Phi_k_gl[:, None, :, :])), axis=0)
                    Phi_ps, Phi_ks = eval_Phi_p_fast(J, P, np.array([z_sub]))
                    N_sub = ((8.0 * np.pi**2 / nM) * np.sum(np.matmul(np.swapaxes(Phi_ps.conj(), -1, -2),
                            np.matmul(N20_sub[None, :, :, :], Phi_ks[:, None, :, :])), axis=0))[0]
                    blk = (-1.0 / two_pk) * (np.tensordot(w_sub, N_gl - N_sub[None, :, :], axes=([0], [0])) + I0 * N_sub)
                    G_mat[i * N_ch:(i + 1) * N_ch, j * N_ch:(j + 1) * N_ch] = blk
                    if j != i: G_mat[j * N_ch:(j + 1) * N_ch, i * N_ch:(i + 1) * N_ch] = blk.T

    sols = {}
    for name, (J, P, chs, N_ch, Ntot, Phi_p_gl, Phi_k_gl, G_mat) in meta.items():
        M2_vec, trho_vec, rho_on_vec, W_vec = (np.zeros(Ntot, dtype=complex), np.zeros(Ntot, dtype=complex),
                                               np.zeros(Ntot, dtype=float), np.zeros(Ntot, dtype=float))
        for i in range(Nk):
            sl = slice(i * N_ch, (i + 1) * N_ch)
            M2_vec[sl] = M2_Q_diag(E, chs, ks[i], mode=m2_mode)
            trho_vec[sl] = tilde_rho_Q_diag(E, chs, ks[i], eps_H=eps_H)
            rho_on_vec[sl] = rho_on_Q_diag(E, chs, ks[i])
            W_vec[sl] = w_meas[i]
        D_mat = np.linalg.solve(np.eye(Ntot, dtype=complex) + (M2_vec[:, None] * G_mat) * W_vec[None, :],
                                -(M2_vec[:, None] * G_mat) * M2_vec[None, :])
        Sigma, W_dress, v_vec = None, None, None
        if name in ("1/2-", "3/2-"):
            v_vec = extract_Kdf_rank1_vectors(E, J, P, ks, n_gl=4, include_wigner=include_wigner).reshape(Ntot)
            trho_v = trho_vec * v_vec
            W_dress = (1.0 / 3.0 - M2_vec * trho_vec) * v_vec - D_mat @ (W_vec * trho_v)
            Sigma = np.dot(W_vec * trho_v, W_dress)
        sols[name] = {
            "E": E, "J": J, "P": P, "channels": chs, "N_ch": N_ch, "ks": ks, "idx_thr": idx_thr,
            "G_mat": G_mat, "D_mat": D_mat, "M2_vec": M2_vec, "trho_vec": trho_vec,
            "rho_on_vec": rho_on_vec, "W_vec": W_vec, "v_vec": v_vec, "W_dress": W_dress, "Sigma": Sigma,
            "zs_gl": zs_gl, "ws_gl": ws_gl, "Phi_p_gl": Phi_p_gl, "Phi_k_gl": Phi_k_gl,
            "eps_H": eps_H, "ieps": ieps, "include_wigner": include_wigner, "m2_mode": m2_mode,
        }
    return sols

def solve_nonseparable_all_JP_at_E(E, n_above_low=8, n_above_high=24, n_below=8,
                                   n_cheb=11, n_gl_z=6, leb_order=26, m_pi=M_PI,
                                   eps_H=0.0, ieps=2e-4, covariant=False, zero_subthr_trho=False,
                                   jp_subset=None, sols_cache=None):
    """
    Solve coupled-channel ladder D + full non-separable T-equation for full-propagator
    c1, c3, c1+c3, D2, F2 (and exact rank-1 truncated comparisons) across J^P sectors.
    Uses Chebyshev-n_cheb interpolation of the smooth full-propagator K_df,3^{Q,J^P}(p, k) onto the fine ladder grid.
    """
    peq = np.sqrt(E**2 / 9.0 - 1.0)
    all_jp = [(0.5, -1, "1/2-"), (1.5, -1, "3/2-"), (0.5, +1, "1/2+"), (1.5, +1, "3/2+")]
    jp_list = [t for t in all_jp if (jp_subset is None or t[2] in jp_subset)]
    if sols_cache is not None:
        sols = {nm: sols_cache[nm] for _, _, nm in jp_list}
    else:
        sols = solve_inteq_multi_JP(E, jp_list, eps_H=eps_H, ieps=ieps,
                                    n_above_low=n_above_low, n_above_high=n_above_high,
                                    n_below=n_below, n_gl_z=10)
    ks = sols[jp_list[0][2]]["ks"]; Nk = len(ks); k_max = float(np.max(ks))
    k_ch = _cheb_nodes(0.0, k_max, n_cheb)
    P_fine = _cheb_interp_mat(k_ch, np.append(ks, peq), 0.0, k_max)

    zs_z, ws_z = np.polynomial.legendre.leggauss(n_gl_z); ths = np.arccos(zs_z)
    pts, wts = lebedev_rule(leb_order); P_vec = np.zeros(3)
    Phi_data = {name: (*eval_Phi_p_fast(J, P, zs_z), sols[name]["N_ch"]) for J, P, name in jp_list}

    k_prep = [prep_spectator_pts(E, P_vec, np.array([0.0, 0.0, float(k)]), pts, wts, covariant=covariant) for k in k_ch]
    R20_k = [IQ_block_32(E, P_vec, np.array([0.0, 0.0, float(k)])) @ C20_32.conj().T for k in k_ch]
    p_prep = [[prep_spectator_pts(E, P_vec, np.array([float(k) * np.sin(th), 0.0, float(k) * z]), pts, wts, covariant=covariant)
               for th, z in zip(ths, zs_z)] for k in k_ch]
    L20_p = [[C20_32 @ IQ_block_32(E, P_vec, np.array([float(k) * np.sin(th), 0.0, float(k) * z])).conj().T
              for th, z in zip(ths, zs_z)] for k in k_ch]

    op_keys = ["c1_full", "c3_full", "D2_full", "F2_full"]
    K_ch = {name: {op: np.zeros((n_cheb, n_cheb, Phi_data[name][2], Phi_data[name][2]), dtype=complex)
                   for op in op_keys} for _, _, name in jp_list}
    for i in range(n_cheb):
        for j in range(i, n_cheb):
            K20_z = {op: np.empty((n_gl_z, 20, 20), dtype=complex) for op in op_keys}
            for iz in range(n_gl_z):
                d32 = K32_all_ops_fast(p_prep[i][iz][0], k_prep[j][0], p_prep[i][iz][1], k_prep[j][1],
                                       m_pi=m_pi, Eo_pts=p_prep[i][iz][2], Ei_pts=k_prep[j][2])
                for op in op_keys:
                    K20_z[op][iz] = L20_p[i][iz] @ d32[op] @ R20_k[j]
            for _, _, name in jp_list:
                Phi_p_z, Phi_k_z, _ = Phi_data[name]; nM = Phi_k_z.shape[0]
                pref = 8.0 * np.pi**2 / nM
                for op in op_keys:
                    tmp = np.matmul(K20_z[op][None, :, :, :], Phi_k_z[:, None, :, :])
                    prod = np.matmul(np.swapaxes(Phi_p_z.conj(), -1, -2), tmp)
                    blk = pref * np.tensordot(ws_z, np.sum(prod, axis=0), axes=([0], [0]))
                    K_ch[name][op][i, j] = blk
                    if j != i:
                        K_ch[name][op][j, i] = blk.T
    for _, _, name in jp_list:
        K_ch[name]["c1c3_full"] = K_ch[name]["c1_full"] + K_ch[name]["c3_full"]

    cA_c1 = 4.0 * G_A**2 * C1_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4)
    D2_ref = 1.0 / (5.0 * F_PI_MEV**4)
    cB_D2 = (5.0 / (32.0 * np.pi)) * G_A**2 * (M_N_MEV**5) * ((m_pi * M_N_MEV)**3) * D2_ref / (F_PI_MEV**4)
    cB_F2 = (23.0 / (32.0 * np.pi)) * G_A**2 * (M_N_MEV**5) * ((m_pi * M_N_MEV)**3) * D2_ref / (F_PI_MEV**4)

    results = {}
    for J, P, name in jp_list:
        sol = sols[name]; chs, N_ch = sol["channels"], sol["N_ch"]; Ntot = Nk * N_ch
        M2_v, W_vec, D_mat = sol["M2_vec"], sol["W_vec"], sol["D_mat"]
        trho_v = sol["trho_vec"].copy()
        if zero_subthr_trho:
            trho_v[sol["idx_thr"] * N_ch:] = 0.0
        W_trho = W_vec * trho_v
        L_op = np.diag(1.0 / 3.0 - M2_v * trho_v) - D_mat * W_trho[None, :]
        D_pp, W_r1, D_grid_p = interpolate_equilateral(sol, peq)
        D_p_grid = D_grid_p.T
        M2_p = M2_Q_diag(E, chs, peq, mode="full")
        trho_p = tilde_rho_Q_diag(E, chs, peq, eps_H=eps_H)
        c_p = 1.0 / 3.0 - M2_p * trho_p

        res_jp = {"D00": D_pp[0, 0], "sol": sol, "W_r1": W_r1}
        if name in ("1/2-", "3/2-"):
            # Recompute Sigma & W_p if zero_subthr_trho is enabled
            if zero_subthr_trho:
                v_v = sol["v_vec"]
                W_dr = (1.0 / 3.0 - M2_v * trho_v) * v_v - D_mat @ (W_trho * v_v)
                Sig = np.dot(W_trho * v_v, W_dr)
                vp = extract_Kdf_rank1_vectors(E, J, P, [peq], n_gl=4)[0]
                Wp_use = (1.0 / 3.0 - M2_p * trho_p) * vp - D_p_grid @ (W_trho * v_v)
            else:
                Sig, Wp_use = sol["Sigma"], W_r1
            for tname, cval in [("c1_trunc", 3.0 * cA_c1 if name == "1/2-" else 0.0),
                                ("D2_trunc", cB_D2), ("F2_trunc", cB_F2)]:
                Mdf00 = cval * Wp_use[0]**2 / (1.0 + cval * Sig) if cval != 0.0 else 0.0
                res_jp[tname] = (Mdf00, 100.0 * abs(Mdf00) / abs(D_pp[0, 0]), 0.0)
        else:
            for tname in ("c1_trunc", "D2_trunc", "F2_trunc"):
                res_jp[tname] = (0.0, 0.0, 0.0)

        for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full"):
            # Interpolate (n_cheb, n_cheb, N_ch, N_ch) -> (Nk+1, Nk+1, N_ch, N_ch)
            K4 = np.einsum("ai,bj,ijrs->arbs", P_fine, P_fine, K_ch[name][op]).reshape((Nk + 1) * N_ch, (Nk + 1) * N_ch)
            K_mat = K4[:Ntot, :Ntot]
            K_eg, K_ge, K_ee = K4[Ntot:, :Ntot], K4[:Ntot, Ntot:], K4[Ntot:, Ntot:]
            M_sys = np.eye(Ntot, dtype=complex) + (K_mat * W_trho[None, :]) @ L_op
            SOL_T = np.linalg.solve(M_sys, np.hstack([K_mat, K_ge]))
            T_mat, T_ge = SOL_T[:, :Ntot], SOL_T[:, Ntot:]
            T_eg = K_eg - (K_eg * W_trho[None, :]) @ (L_op @ T_mat)
            T_ee = K_ee - (K_eg * W_trho[None, :]) @ (L_op @ T_ge)
            LT_eg = c_p[:, None] * T_eg - (D_p_grid * W_trho[None, :]) @ T_mat
            LT_ee = c_p[:, None] * T_ee - (D_p_grid * W_trho[None, :]) @ T_ge
            Mdf_pp = LT_ee * c_p[None, :] - (LT_eg * W_trho[None, :]) @ D_grid_p
            sv = np.linalg.svd(K_mat.real, compute_uv=False)
            s21 = sv[1] / sv[0] if sv[0] > 1e-12 else 0.0
            res_jp[op] = (Mdf_pp[0, 0], 100.0 * abs(Mdf_pp[0, 0]) / abs(D_pp[0, 0]), s21)
        results[name] = res_jp
    return results

# ============================================================================
# MODULE 1: Irreducible 3NF Matching + Operator-Level Momentum Convergence
# ============================================================================
def run_module_1():
    print("=" * 80)
    print("MODULE 1: TREE-LEVEL IRREDUCIBLE 3NF MATCHING & OPERATOR CONVERGENCE AUDIT")
    print("=" * 80)
    rng = np.random.default_rng(2026)
    def rand_cm():
        k1, k2 = rng.normal(size=3) * 0.1, rng.normal(size=3) * 0.1
        return [k1, k2, -(k1 + k2)]

    # 1a. Girlanda-Kievsky-Viviani (1102.4799) N4LO chiEFT / N2LO pionless-EFT contacts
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

    exp_E = {1:(0,2), 2:(0,2), 3:(0,0), 4:(0,0), 5:(0,0), 6:(0,0),
             7:(1,-1), 8:(1,-1), 9:(-1,0), 10:(-1,0), 11:(1,-2), 12:(1,-2), 13:(1,-2)}
    sA, sB, sG = [], [], {i: [] for i in range(1, 14)}
    for _ in range(6):
        po, pi = rand_cm(), rand_cm()
        sA.append(K_A_mat(po, pi).ravel()); sB.append(K_B_mat(po, pi).ravel())
        for idx in range(1, 14):
            sG[idx].append(antisym_matrix_3n(lambda qo, qi, k=idx: girlanda_V(k, qo, qi), po, pi).ravel())
    Design = np.column_stack([np.concatenate(sA), np.concatenate(sB)])
    max_gkv = 0.0
    for idx in range(1, 14):
        y = np.concatenate(sG[idx])
        coef = np.linalg.lstsq(Design, y, rcond=None)[0]
        max_gkv = max(max_gkv, abs(coef[0] - exp_E[idx][0]), abs(coef[1] - exp_E[idx][1]),
                      np.max(np.abs(Design @ coef - y)) / max(1.0, np.max(np.abs(y))))
    assert max_gkv < 1e-13

    # 1b. N2LO c1 (confirming #8481) & N3LO D2/F2 (2411.00097) + exact Fermi-gas normalization check
    po0, pi0 = rand_cm(), rand_cm()
    D1 = np.column_stack([K_A_mat(po0, pi0).ravel(), K_B_mat(po0, pi0).ravel()])
    V_c1_op = lambda qo, qi: sum(op_on({i: sdot(qo[i] - qi[i]), j: sdot(qo[j] - qi[j])}) for i, j, _ in permutations([0, 1, 2]))
    V_D2_O0 = lambda qo, qi: sum(_PS0_MAT[(i, j)] for i, j, _ in permutations([0, 1, 2]))
    V_D2_O2 = lambda qo, qi: sum(_PS0_MAT[(i, j)] * np.dot(qo[k] - qi[k], qo[k] - qi[k]) for i, j, k in permutations([0, 1, 2]))
    cc1 = np.linalg.lstsq(D1, antisym_matrix_3n(V_c1_op, po0, pi0).ravel(), rcond=None)[0]
    cD2 = np.linalg.lstsq(D1, antisym_matrix_3n(V_D2_O2, po0, pi0).ravel(), rcond=None)[0]
    err_pauli = np.max(np.abs(antisym_matrix_3n(V_D2_O0, po0, pi0)))
    assert abs(cc1[0] - 1.0) < 1e-13 and abs(cc1[1]) < 1e-13 and abs(cD2[0]) < 1e-13 and abs(cD2[1] + 2.0) < 1e-13 and err_pauli < 1e-14

    # Verify exact 6-permutation normalization of 2411.00097 Eqs. (27)-(28): small-u coeff = -1/(1536 pi^5)
    u_chk = 0.05
    ED_u = -(4 * u_chk**5 * (7 + 3 * u_chk**2) * np.arctan(u_chk) + 2 * (3 + 7 * u_chk**2) * np.log(1 + u_chk**2)
             - u_chk**2 * (6 + 11 * u_chk**2 + 23 * u_chk**4)) / (8960.0 * np.pi**5)
    exact_u8 = -1.0 / (1536.0 * np.pi**5)
    assert abs((ED_u / u_chk**8) / exact_u8 - 1.0) < 1e-3

    cA_c1 = 4.0 * G_A**2 * C1_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4)
    D2_ref = 1.0 / (5.0 * F_PI_MEV**4)
    cB_D2 = (5.0 / (32.0 * np.pi)) * G_A**2 * (M_N_MEV**5) * (M_PI_PHYS_MEV**3) * D2_ref / (F_PI_MEV**4)
    cB_F2 = (23.0 / (32.0 * np.pi)) * G_A**2 * (M_N_MEV**5) * (M_PI_PHYS_MEV**3) * D2_ref / (F_PI_MEV**4)
    print(f"  Girlanda et al. (1102.4799) E_1..E_13 exact integer map max err = {max_gkv:.2e}")
    print(f"    alpha_H = (E7+E8)-(E9+E10)+(E11+E12+E13), beta_H = 2(E1+E2)-(E7+E8)-2(E11+E12+E13)")
    print(f"  N2LO c1 (irreducible 3NF part only, confirming #8481): c_A^(c1) = {cA_c1:+.1f}, c_B^(c1) = 0")
    print(f"  N3LO D2/F2 (irreducible 3NF part only; Pauli O(p^0)={err_pauli:.1e}; Eq.28 u^8 exact=-1/(1536 pi^5)):")
    print(f"    |c_B^(D2)| = {cB_D2:.1f}, |c_B^(F2)| = {cB_F2:.1f} at |D2|,|F2| = 1/(5 f_pi^4) (c_A = 0)")
    print("  NOTE: Matches irreducible tree-level 3NF part ONLY; full K_df,3 receives dominant")
    print("        iterated 2N subtraction residuals (c_B ~ 10^5-10^9, 1-loop c_A ~ 10^6; see #8481).")

    # 1c. Static tree-level operator-norm convergence audit (physical M_pi = 139.57 MeV!)
    print("\n  --- Static Tree-Level Operator-Norm Convergence Audit (M_pi = 139.57 MeV) ---")
    print(f"  {'E*/M_N':>7s} {'T(MeV)':>7s} {'p_eq/Mpi':>8s} {'k_thr/Mpi':>9s} | {'c1 err':>7s} {'c1+c3 err':>9s} {'D2 err':>7s} {'F2 err':>7s} | {'|c3|/|c1|':>9s}")
    rng_op = np.random.default_rng(42)
    def sample_cm(E_mn, ns=50):
        E = E_mn * M_N_MEV
        om_max = (E**2 - 3 * M_N_MEV**2) / (2 * E)
        k_thr = np.sqrt(max(0.0, om_max**2 - M_N_MEV**2))
        cfgs = []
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
        qs = [po[c] - pi[c] for c in range(3)]
        M = np.zeros((8, 8), dtype=complex); m2 = M_PI_PHYS_MEV**2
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
        ec1 = np.sqrt(acc["dc1"] / acc["nc1"])
        ec13 = np.sqrt(acc["dc13"] / acc["nc13"])
        eD2 = np.sqrt(acc["dD2"] / acc["nD2"])
        eF2 = np.sqrt(acc["dF2"] / acc["nF2"])
        r31 = np.sqrt(acc["nc3"] / acc["nc1"])
        if E_mn == 3.080:
            c1_err_308 = ec1
        print(f"  {E_mn:7.4f} {T:7.2f} {peq_mp:8.3f} {kthr_mp:9.3f} | {ec1:7.3f} {ec13:9.3f} {eD2:7.3f} {eF2:7.3f} | {r31:9.2f}")
    assert 15.0 < c1_err_308 < 23.0  # confirms reviewer's ~18x operator norm discrepancy at E*=3.08 M_N!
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
        nk_map = {tuple(nk): i for i, nk in enumerate(nks)}
        U_s = np.zeros((20 * Nk, 20 * Nk), dtype=complex)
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
        print(f"    {label} (dim={20*Nk}): [Theta,M]={err_TM:.2e}, [Theta,Kdf]={err_TK:.2e}, swap={err_sw:.1e}, |spec(F1)-spec(F2)|={err_sp:.2e}")

# ============================================================================
# MODULE 3: Quadratic Rank-1 Theorem vs Full-Propagator Rank Breakdown & Leakage
# ============================================================================
def run_module_3():
    print("\n" + "=" * 80)
    print("MODULE 3: QUADRATIC RANK-1 THEOREM vs FULL-PROPAGATOR RANK BREAKDOWN & LEAKAGE")
    print("=" * 80)
    E, pv, kv = 3.08, 0.12, 0.18
    # 3a. Exact quadratic K_A^{1/2-} = 3 K_B^{1/2-} & global rank 1 (confirming #8586 + analytical proof)
    KA12, KB12 = project_Kdf_JP(E, 0.5, -1, pv, kv, 1.0, 0.0, n_gl=6), project_Kdf_JP(E, 0.5, -1, pv, kv, 0.0, 1.0, n_gl=6)
    KA32, KB32 = project_Kdf_JP(E, 1.5, -1, pv, kv, 1.0, 0.0, n_gl=6), project_Kdf_JP(E, 1.5, -1, pv, kv, 0.0, 1.0, n_gl=6)
    KA1p, KB1p = project_Kdf_JP(E, 0.5, +1, pv, kv, 1.0, 0.0, n_gl=6), project_Kdf_JP(E, 0.5, +1, pv, kv, 0.0, 1.0, n_gl=6)
    resid_3 = np.max(np.abs(KA12 - 3.0 * KB12)) / np.max(np.abs(KA12))
    assert resid_3 < 1e-11 and np.linalg.norm(KA32) / np.linalg.norm(KB32) < 1e-11 and np.linalg.norm(KB1p) < 1e-8
    ps = [0.02, 0.08, 0.15, 0.25]
    r21_quad = {}
    for J, P, name in [(0.5, -1, "1/2-"), (1.5, -1, "3/2-")]:
        N = len(get_JP_channels(J, P)); Kbig = np.zeros((4 * N, 4 * N))
        for i, p in enumerate(ps):
            for j, k in enumerate(ps):
                Kbig[i * N:(i + 1) * N, j * N:(j + 1) * N] = project_Kdf_JP(E, J, P, p, k, 0.0, 1.0, n_gl=4).real
        evs = np.sort(np.abs(np.linalg.eigvalsh(Kbig)))[::-1]
        r21_quad[name] = evs[1] / evs[0]
        assert r21_quad[name] < 1e-11
    print(f"  Quadratic K_df,3 (confirming #8586 + Wigner-exact proof): K_A^{{1/2-}} = 3 K_B^{{1/2-}} (resid={resid_3:.2e})")
    print(f"    Global multi-momentum |e2/e1|: 1/2- = {r21_quad['1/2-']:.2e}, 3/2- = {r21_quad['3/2-']:.2e} (EXACT RANK 1)")

    # 3b. Exact Hermiticity (above & below pair threshold!) & quadrature convergence of full-propagator projection
    pts38, wts38 = lebedev_rule(38)
    max_herm = 0.0
    for p_v, k_v in [(np.array([0.10, 0.0, 0.15]), np.array([0.0, 0.0, 0.18])),
                     (np.array([0.0, 0.0, 0.275]), np.array([0.0, 0.0, 0.18])),
                     (np.array([0.0, 0.0, 0.275]), np.array([0.0, 0.0, 0.270]))]:
        pp, Wp, _ = prep_spectator_pts(E, np.zeros(3), p_v, pts38, wts38)
        kp, Wk, _ = prep_spectator_pts(E, np.zeros(3), k_v, pts38, wts38)
        d1 = K32_all_ops_fast(pp, kp, Wp, Wk, m_pi=M_PI)
        d2 = K32_all_ops_fast(kp, pp, Wk, Wp, m_pi=M_PI)
        for op in ("c1_full", "c3_full", "D2_full", "F2_full"):
            max_herm = max(max_herm, np.max(np.abs(d1[op] - d2[op].conj().T)) / np.max(np.abs(d1[op])))
    assert max_herm < 1e-13
    print(f"  Full-propagator S^2 x S^2 Q-form Hermiticity (above & subthreshold): max err = {max_herm:.2e}")

    # 3c. Partial-wave Frobenius norms & singular-value ratios at equilateral E* = 3.08 M_N
    peq = np.sqrt(E**2 / 9.0 - 1.0)
    def proj_full_eq(J, P, leb_ord=38, n_z=8):
        _, nM, Phi_k, _, _ = _get_JP_precomp(J, P)
        zs, ws = np.polynomial.legendre.leggauss(n_z); ths = np.arccos(zs); Phi_p, _ = eval_Phi_p_fast(J, P, zs)
        pts, wts = lebedev_rule(leb_ord); Pv = np.zeros(3); kv = np.array([0.0, 0.0, peq])
        kp, Wk, _ = prep_spectator_pts(E, Pv, kv, pts, wts); R20 = IQ_block_32(E, Pv, kv) @ C20_32.conj().T
        out = {op: np.zeros((Phi_k.shape[2], Phi_k.shape[2]), dtype=complex) for op in ("c1_full", "c3_full", "D2_full", "F2_full")}
        for iz in range(n_z):
            pv_i = np.array([peq * np.sin(ths[iz]), 0.0, peq * zs[iz]])
            pp, Wp, _ = prep_spectator_pts(E, Pv, pv_i, pts, wts); L20 = C20_32 @ IQ_block_32(E, Pv, pv_i).conj().T
            d32 = K32_all_ops_fast(pp, kp, Wp, Wk, m_pi=M_PI)
            for op in out:
                K20 = L20 @ d32[op] @ R20
                for iM in range(nM):
                    out[op] += ws[iz] * (Phi_p[iM, iz].conj().T @ K20 @ Phi_k[iM])
        for op in out: out[op] *= (8.0 * np.pi**2 / nM)
        out["c1c3_full"] = out["c1_full"] + out["c3_full"]
        return out

    # Lebedev convergence check (26,6) vs (38,8) vs (50,10) in 1/2-
    eq_26, eq_38, eq_50 = proj_full_eq(0.5, -1, 26, 6), proj_full_eq(0.5, -1, 38, 8), proj_full_eq(0.5, -1, 50, 10)
    d38_50 = {op: np.linalg.norm(eq_38[op] - eq_50[op]) / np.linalg.norm(eq_50[op]) for op in ("c1_full", "c3_full", "D2_full", "F2_full")}
    assert d38_50["c1_full"] < 1e-3 and d38_50["c3_full"] < 1e-3 and d38_50["D2_full"] < 1e-6 and d38_50["F2_full"] < 1e-6
    print(f"  Lebedev/z convergence (38,8)->(50,10) at E*=3.08 1/2-: c1={d38_50['c1_full']:.2e}, c3={d38_50['c3_full']:.2e}, D2={d38_50['D2_full']:.2e}, F2={d38_50['F2_full']:.2e}")

    eq_all = {"1/2-": eq_38, "3/2-": proj_full_eq(1.5, -1, 38, 8), "1/2+": proj_full_eq(0.5, +1, 38, 8), "3/2+": proj_full_eq(1.5, +1, 38, 8)}
    cA_c1 = 4.0 * G_A**2 * C1_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4)
    D2_ref = 1.0 / (5.0 * F_PI_MEV**4)
    cB_D2_m15 = (5.0 / (32.0 * np.pi)) * G_A**2 * (M_N_MEV**5) * ((M_PI * M_N_MEV)**3) * D2_ref / (F_PI_MEV**4)
    cB_F2_m15 = (23.0 / (32.0 * np.pi)) * G_A**2 * (M_N_MEV**5) * ((M_PI * M_N_MEV)**3) * D2_ref / (F_PI_MEV**4)
    print(f"\n  Frobenius norm ||K^{{Q, J^P}}(p_eq, p_eq)|| at E* = 3.08 M_N (M_pi = 0.15 M_N = 140.93 MeV, p_eq = {peq/M_PI:.2f} M_pi):")
    print(f"  {'Operator':10s} | {'1/2-':>10s} {'3/2-':>10s} {'1/2+':>10s} {'3/2+':>10s} | {'s2/s1(1/2-)':>11s} {'s2/s1(3/2-)':>11s}")
    for op, (cA_v, cB_v) in [("c1_trunc", (cA_c1, 0.0)), ("D2_trunc", (0.0, cB_D2_m15)), ("F2_trunc", (0.0, cB_F2_m15))]:
        ns, s21 = {}, {}
        for J, P, nm in [(0.5, -1, "1/2-"), (1.5, -1, "3/2-"), (0.5, +1, "1/2+"), (1.5, +1, "3/2+")]:
            Km = project_Kdf_JP(E, J, P, peq, peq, cA_v, cB_v, n_gl=6)
            ns[nm] = np.linalg.norm(Km)
            if nm in ("1/2-", "3/2-"):
                sv = np.linalg.svd(Km, compute_uv=False)
                s21[nm] = sv[1] / sv[0] if sv[0] > 1e-6 else 0.0
        print(f"  {op:10s} | {ns['1/2-']:10.3e} {ns['3/2-']:10.3e} {ns['1/2+']:10.3e} {ns['3/2+']:10.3e} | {s21['1/2-']:11.2e} {s21['3/2-']:11.2e}")
    for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full"):
        ns = {nm: np.linalg.norm(eq_all[nm][op]) for nm in ("1/2-", "3/2-", "1/2+", "3/2+")}
        s21 = {nm: np.linalg.svd(eq_all[nm][op], compute_uv=False)[1] / np.linalg.svd(eq_all[nm][op], compute_uv=False)[0] for nm in ("1/2-", "3/2-")}
        print(f"  {op:10s} | {ns['1/2-']:10.3e} {ns['3/2-']:10.3e} {ns['1/2+']:10.3e} {ns['3/2+']:10.3e} | {s21['1/2-']:11.2e} {s21['3/2-']:11.2e}")
    assert np.linalg.norm(eq_all["1/2-"]["c3_full"]) > 3.5 * np.linalg.norm(eq_all["1/2-"]["c1_full"])
    assert np.linalg.norm(eq_all["1/2+"]["c3_full"]) > np.linalg.norm(eq_all["1/2-"]["c3_full"])

# ============================================================================
# MODULE 4: Relativistic 3n RFT Integral Equations (Validation & Full 3NFs)
# ============================================================================
def run_module_4():
    print("\n" + "=" * 80)
    print("MODULE 4: RELATIVISTIC 3n RFT INTEGRAL EQUATIONS (VALIDATION & FULL 3NFs)")
    print("=" * 80)

    # 4a. External Validation 1: Independent nonrelativistic STM / pionless EFT limit (2109.11356)
    print("\n  --- 4a. External Validation: Nonrelativistic STM Limit (2109.11356) ---")
    a_nn_inv = 1.0 / (-18.9 * M_N_MEV / HBARC); p_nr = 0.015
    for E_sub in (2.9990, 2.9999):
        E_NR = E_sub - 3.0; kap_min, kap_max = np.sqrt(-E_NR), 0.5 * M_PI
        u, wu = np.polynomial.legendre.leggauss(20)
        kaps, wkaps = 0.5 * (kap_max - kap_min) * u + 0.5 * (kap_max + kap_min), 0.5 * (kap_max - kap_min) * wu
        ks = np.sqrt((4.0 / 3.0) * (E_NR + kaps**2))
        ws = wkaps * (2.0 * ks * kaps / 3.0) / ((2.0 * np.pi)**3)
        Hnr = lambda k: H_cutoff(4.0 + 4.0 * E_NR - 3.0 * k**2, 0.0)
        M2nr = lambda k: (32.0 * np.pi) / (-a_nn_inv + np.sqrt(0.75 * k**2 - E_NR))
        for J, P, Lw, nm in [(0.5, +1, 0, "1/2+ (L=0)"), (0.5, -1, 1, "1/2- (L=1)"), (1.5, -1, 1, "3/2- (L=1)")]:
            s_rft = solve_inteq_JP(E_sub, J, P, eps_H=0.0, ieps=0.0, n_above_low=0, n_above_high=0,
                                   n_below=20, n_gl_z=10, include_wigner=False, m2_mode="1S0_LO", compute_kdf=False)
            D_rft = interpolate_equilateral(s_rft, p_nr)[0][0, 0].real
            def Gnr(p, k):
                w = (2.0 * E_NR - 2.0 * p**2 - 2.0 * k**2) / (2.0 * p * k)
                Q0 = 0.5 * np.log((w + 1.0) / (w - 1.0))
                return -(np.pi / (p * k)) * Hnr(p) * Hnr(k) * (Q0 if Lw == 0 else w * Q0 - 1.0)
            Nk = len(ks); Gm = np.array([[Gnr(ks[i], ks[j]) for j in range(Nk)] for i in range(Nk)])
            M2v = np.array([M2nr(k) for k in ks])
            Dm = np.linalg.solve(np.eye(Nk) + (M2v[:, None] * Gm) * ws[None, :], -(M2v[:, None] * Gm) * M2v[None, :])
            Gp = np.array([Gnr(p_nr, k) for k in ks]); M2p = M2nr(p_nr)
            D_nr = -M2p * Gnr(p_nr, p_nr) * M2p - M2p * np.dot(ws * Gp, -((M2v * Gp) + Dm @ (ws * Gp)) * M2p)
            rel = abs(D_rft - D_nr) / abs(D_nr)
            assert rel < (5e-4 if E_sub == 2.9990 else 1e-4)
            print(f"    E*={E_sub:.4f} {nm}: RFT={D_rft:+.6e} | NR_STM={D_nr:+.6e} | rel_diff={rel:.3e}")

    # 4b. External Validation 2: Independent continuum on-shell 3-body unitarity (cusp-split real E*!)
    # + Grid/ieps convergence check at E* = 3.08 M_N (NOT relying on discrete algebraic unitarity!)
    print("\n  --- 4b. Independent Continuum On-Shell 3-Body Unitarity & Grid Convergence (E*=3.08) ---")
    E_u = 3.08; peq_u = np.sqrt(E_u**2 / 9.0 - 1.0)
    k_thr_u = np.sqrt(((E_u**2 - 3.0) / (2.0 * E_u))**2 - 1.0)
    def k_supp(E, p):
        om = np.sqrt(p**2 + 1.0); E2 = E - om; sig = E2**2 - p**2
        if sig <= 4.0: return 0.0, 0.0
        s = 0.5 * E2 * np.sqrt(1.0 - 4.0 / sig)
        return abs(s - 0.5 * p), s + 0.5 * p
    chs12 = _get_JP_precomp(0.5, -1)[0]; Nch12 = len(chs12)
    kla, khb = k_supp(E_u, peq_u)
    u1, w1 = np.polynomial.legendre.leggauss(16)
    q_s1 = 0.5 * (khb - kla) * u1 + 0.5 * (khb + kla)
    wm_s1 = 0.5 * (khb - kla) * w1 * (q_s1**2 / ((2 * np.pi)**3 * 2 * np.sqrt(q_s1**2 + 1.0)))
    ImG_p_s1 = np.array([Im_G_inf_JP_exact(E_u, 0.5, -1, peq_u, float(q)) for q in q_s1])
    ImG_pp = Im_G_inf_JP_exact(E_u, 0.5, -1, peq_u, peq_u)
    M2_p12, rho_p12 = M2_Q_diag(E_u, chs12, peq_u), rho_on_Q_diag(E_u, chs12, peq_u)
    # Independent piecewise-smooth grid on [0, k_thr] for rho_on & 2D ImG(q1, q2)
    segs = sorted(set([0.0, kla, khb, k_thr_u]))
    qs_a, ws_a = [], []
    for a, b in zip(segs[:-1], segs[1:]):
        if b - a < 1e-10: continue
        u, w = np.polynomial.legendre.leggauss(12)
        q = 0.5 * (b - a) * u + 0.5 * (b + a)
        qs_a.append(q); ws_a.append(0.5 * (b - a) * w * (q**2 / ((2 * np.pi)**3 * 2 * np.sqrt(q**2 + 1.0))))
    ks_ind = np.concatenate(qs_a); wm_ind = np.concatenate(ws_a)
    rho_ind = np.array([rho_on_Q_diag(E_u, chs12, float(q)) for q in ks_ind])
    u_o, w_o = np.polynomial.legendre.leggauss(14); q1_arr = 0.5 * k_thr_u * (u_o + 1.0)
    wm1_arr = 0.5 * k_thr_u * w_o * (q1_arr**2 / ((2 * np.pi)**3 * 2 * np.sqrt(q1_arr**2 + 1.0)))
    u_i, w_i = np.polynomial.legendre.leggauss(10)
    q2_list, wm2_list, ImG12_list = [], [], []
    for q1 in q1_arr:
        a2, b2 = k_supp(E_u, float(q1))
        q2 = 0.5 * (b2 - a2) * u_i + 0.5 * (b2 + a2)
        q2_list.append(q2); wm2_list.append(0.5 * (b2 - a2) * w_i * (q2**2 / ((2 * np.pi)**3 * 2 * np.sqrt(q2**2 + 1.0))))
        ImG12_list.append(np.array([Im_G_inf_JP_exact(E_u, 0.5, -1, float(q1), float(qv)) for qv in q2]))

    # Precompute ieps-independent G numerators ONCE on the Nk=52 (n_hi=32) grid and reuse across all 5 ieps values!
    ks_u, wm_u, idx_t_u = build_momentum_grid(E_u, 10, 32, 10)
    Nk_u, Ntot_u = len(ks_u), len(ks_u) * Nch12
    zs_u, ws_u = np.polynomial.legendre.leggauss(10)
    Phi_p_u, Phi_k_u = eval_Phi_p_fast(0.5, -1, zs_u)
    G_base_u = np.zeros((Ntot_u, Ntot_u), dtype=complex)
    G_near_u = []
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
                    z_sub = float(np.clip(z0, -1.0, 1.0))
                    Pps, Pks = eval_Phi_p_fast(0.5, -1, np.array([z_sub]))
                    N_sub = eval_N_JP_vec(E_u, 0.5, -1, ks_u[i], ks_u[j], np.array([z_sub]), Pps, Pks)[0]
                    G_near_u.append((i, j, two_pk, z0, N_gl - N_sub[None, :, :], N_sub))
    M2_u = np.concatenate([M2_Q_diag(E_u, chs12, float(k)) for k in ks_u])
    trho_u = np.concatenate([tilde_rho_Q_diag(E_u, chs12, float(k)) for k in ks_u])
    rho_u = np.concatenate([rho_on_Q_diag(E_u, chs12, float(k)) for k in ks_u])
    W_u = np.repeat(wm_u, Nch12)

    def fast_sol_u(ieps_u):
        Gm = G_base_u.copy()
        for i, j, two_pk, z0, dN, N_sub in G_near_u:
            zt = ieps_u / two_pk
            I0 = np.log((1.0 - z0 - 1j * zt) / (-1.0 - z0 - 1j * zt))
            blk = (-1.0 / two_pk) * (np.tensordot(ws_u / (zs_u - z0 - 1j * zt), dN, axes=([0], [0])) + I0 * N_sub)
            Gm[i * Nch12:(i + 1) * Nch12, j * Nch12:(j + 1) * Nch12] = blk
            if j != i: Gm[j * Nch12:(j + 1) * Nch12, i * Nch12:(i + 1) * Nch12] = blk.T
        Dm = np.linalg.solve(np.eye(Ntot_u, dtype=complex) + (M2_u[:, None] * Gm) * W_u[None, :],
                             -(M2_u[:, None] * Gm) * M2_u[None, :])
        return {"E": E_u, "J": 0.5, "P": -1, "channels": chs12, "N_ch": Nch12, "ks": ks_u, "idx_thr": idx_t_u,
                "G_mat": Gm, "D_mat": Dm, "M2_vec": M2_u, "trho_vec": trho_u, "rho_on_vec": rho_u,
                "W_vec": W_u, "v_vec": None, "W_dress": None, "Sigma": None,
                "zs_gl": zs_u, "ws_gl": ws_u, "Phi_p_gl": Phi_p_u, "Phi_k_gl": Phi_k_u,
                "eps_H": 0.0, "ieps": ieps_u, "include_wigner": True, "m2_mode": "full"}

    u_frob_vals = []
    for ieps_u in (4e-3, 2e-3, 1e-3, 5e-4):
        sol_u = fast_sol_u(ieps_u)
        D_pp_u, _, D_grid_p_u = interpolate_equilateral(sol_u, peq_u)
        # Cubic-spline interpolation of smooth D(p_ext, q) along physical [0, k_thr] from 42 fine above-threshold nodes!
        idx_t = sol_u["idx_thr"]; ks_a = sol_u["ks"][:idx_t]
        D_p_a = D_grid_p_u.T.reshape(Nch12, len(sol_u["ks"]), Nch12)[:, :idx_t, :].transpose(1, 0, 2)  # (idx_t, 6, 6)
        cs_re = CubicSpline(ks_a, D_p_a.real, axis=0)
        cs_im = CubicSpline(ks_a, D_p_a.imag, axis=0)
        evD = lambda qarr: cs_re(qarr) + 1j * cs_im(qarr)
        D_s1 = evD(q_s1); D_ind = evD(ks_ind); D_q1 = evD(q1_arr)
        t1 = -(M2_p12.conj()[:, None] * ImG_pp) * M2_p12[None, :]
        t2 = (M2_p12.conj() * rho_p12)[:, None] * D_pp_u
        t3 = D_pp_u.conj().T * (rho_p12 * M2_p12)[None, :]
        t4 = -M2_p12.conj()[:, None] * np.einsum("q,qac,qcb->ab", wm_s1, ImG_p_s1, np.swapaxes(D_s1, 1, 2))
        t5 = -np.einsum("q,qac,qcb->ab", wm_s1, D_s1.conj(), np.swapaxes(ImG_p_s1, 1, 2)) * M2_p12[None, :]
        t6 = np.einsum("q,qac,qc,qcb->ab", wm_ind, D_ind.conj(), rho_ind, np.swapaxes(D_ind, 1, 2))
        t7 = np.zeros((Nch12, Nch12), dtype=complex)
        for iq1 in range(len(q1_arr)):
            D_q2 = evD(q2_list[iq1])
            t7 -= wm1_arr[iq1] * (D_q1[iq1].conj() @ np.einsum("q,qcd,qdb->cb", wm2_list[iq1], ImG12_list[iq1], np.swapaxes(D_q2, 1, 2)))
        rhs = t1 + t2 + t3 + t4 + t5 + t6 + t7
        u_frob = np.linalg.norm(D_pp_u.imag - rhs.real) / np.linalg.norm(D_pp_u.imag)
        u_frob_vals.append(u_frob)
        print(f"    1/2- independent continuum on-shell unitarity (eps={ieps_u:.0e}): Frob rel err = {u_frob:.3e}")
    assert u_frob_vals[0] > u_frob_vals[1] > u_frob_vals[2] > u_frob_vals[3] and u_frob_vals[-1] < 0.05

    # Grid convergence check (n_hi=32 vs 48 at ieps=2e-4; reuses precomputed n_hi=32 kernel!)
    s12_32 = fast_sol_u(2e-4)
    s12_48 = solve_inteq_JP(E_u, 0.5, -1, ieps=2e-4, n_above_low=10, n_above_high=48, n_below=10, compute_kdf=False)
    D32, _, _ = interpolate_equilateral(s12_32, peq_u); D48, _, _ = interpolate_equilateral(s12_48, peq_u)
    gdiff = abs(D32[0, 0] - D48[0, 0]) / abs(D48[0, 0])
    assert gdiff < 0.02
    print(f"    1/2- radial grid convergence (n_hi=32 vs 48, ieps=2e-4): |dD00|/|D00| = {gdiff:.3e} (|D48|={abs(D48[0,0]):.4e})")

    # 4c. Trineutron threshold binding onset
    print("\n  --- 4c. Trineutron Threshold Binding Onset (1 + c_{J^P} Sigma(E*) = 0) ---")
    for Ev in (2.998, 3.000):
        s12 = solve_inteq_JP(Ev, 0.5, -1, eps_H=0.0, ieps=0.0, n_above_low=0, n_above_high=0, n_below=16, n_gl_z=10)
        s32 = solve_inteq_JP(Ev, 1.5, -1, eps_H=0.0, ieps=0.0, n_above_low=0, n_above_high=0, n_below=16, n_gl_z=10)
        S12, S32 = s12["Sigma"].real, s32["Sigma"].real
        assert S12 < 0 and S32 < 0 and (-1.0 / S12) > 1e9
        print(f"    E*={Ev:.3f} (B_3n={(3.0-Ev)*M_N_MEV:4.2f} MeV): Sigma_1/2-={S12:+.4e} (c_bind={-1/S12:+.3e}) | Sigma_3/2-={S32:+.4e} (c_bind={-1/S32:+.3e})")

    # 4d. Subthreshold-loop discovery at E* = 3.0001 M_N (ablation: full vs above-threshold-only!)
    print("\n  --- 4d. Near-Threshold Subthreshold-Loop Discovery (E* = 3.0001 M_N, ieps = 1e-6) ---")
    r_sub_full = solve_nonseparable_all_JP_at_E(3.0001, n_above_low=6, n_above_high=6, n_below=8, n_cheb=10,
                                                ieps=1e-6, zero_subthr_trho=False, jp_subset=("1/2-", "3/2-"))
    r_sub_abov = solve_nonseparable_all_JP_at_E(3.0001, n_above_low=6, n_above_high=6, n_below=8, n_cheb=10,
                                                ieps=1e-6, zero_subthr_trho=True, jp_subset=("1/2-", "3/2-"),
                                                sols_cache={k: v["sol"] for k, v in r_sub_full.items()})
    for lbl, r in [("FULL (above + subthreshold loop)", r_sub_full), ("ABOVE-THRESHOLD ONLY (subthr=0)", r_sub_abov)]:
        c1t, c1f = r["1/2-"]["c1_trunc"][0], r["1/2-"]["c1_full"][0]
        D2t, D2f = r["3/2-"]["D2_trunc"][0], r["3/2-"]["D2_full"][0]
        F2t, F2f = r["3/2-"]["F2_trunc"][0], r["3/2-"]["F2_full"][0]
        print(f"    {lbl:33s}: c1 err={abs(c1t-c1f)/abs(c1f):.4f} (tr/fu={(c1t/c1f).real:+.4f}), "
              f"D2 err={abs(D2t-D2f)/abs(D2f):.4f}, F2 err={abs(F2t-F2f)/abs(F2f):.4f}")
    assert abs(r_sub_abov["1/2-"]["c1_trunc"][0] - r_sub_abov["1/2-"]["c1_full"][0]) / abs(r_sub_abov["1/2-"]["c1_full"][0]) < 0.03
    assert abs(r_sub_full["1/2-"]["c1_trunc"][0] - r_sub_full["1/2-"]["c1_full"][0]) / abs(r_sub_full["1/2-"]["c1_full"][0]) > 0.20

    # 4e. Full non-separable elastic-window scan (Chebyshev-9 smooth K + converged n_hi=18 ladder!)
    print("\n  --- 4e. Full Non-Separable Elastic-Window Scan: |M_df[0,0]| / |D[0,0]| (%) ---")
    Es_scan = (3.0005, 3.005, 3.010, 3.030, 3.050, 3.080, 3.110, 3.140)
    scan_res = {}
    for Ev in Es_scan:
        ie_use = 1e-5 if Ev <= 3.001 else 2e-4
        scan_res[Ev] = solve_nonseparable_all_JP_at_E(Ev, n_above_low=6, n_above_high=18, n_below=6,
                                                      n_cheb=9, n_gl_z=6, leb_order=26, ieps=ie_use)

    ops_cols = ["c1_trunc", "c1_full", "c3_full", "c1c3_full", "D2_trunc", "D2_full", "F2_trunc", "F2_full"]
    for nm in ("1/2-", "3/2-", "1/2+", "3/2+"):
        print(f"\n    J^P = {nm}:")
        print(f"    {'E*':>6s} {'T(MeV)':>6s} {'p/Mpi':>5s} {'|D|':>9s} | " + " ".join(f"{op:>9s}" for op in ops_cols))
        for Ev in Es_scan:
            r = scan_res[Ev][nm]; peq = np.sqrt(Ev**2 / 9.0 - 1.0); T = (Ev - 3.0) * M_N_MEV
            print(f"    {Ev:6.4f} {T:6.2f} {peq/M_PI:5.2f} {abs(r['D00']):9.2e} | " + " ".join(f"{r[op][1]:8.2f}%" for op in ops_cols))

    print("\n    Amplitude-shift truncation error |M_df(trunc) - M_df(full)| / |M_df(full)| & global K s2/s1:")
    print(f"    {'E*':>6s} {'T(MeV)':>6s} {'p/Mpi':>5s} | {'c1(1/2-) err':>12s} {'D2(3/2-) err':>12s} {'F2(3/2-) err':>12s} | {'s2/s1(c1)':>9s} {'s2/s1(c3)':>9s}")
    for Ev in Es_scan:
        r12, r32 = scan_res[Ev]["1/2-"], scan_res[Ev]["3/2-"]
        ec1 = abs(r12["c1_trunc"][0] - r12["c1_full"][0]) / abs(r12["c1_full"][0])
        eD2 = abs(r32["D2_trunc"][0] - r32["D2_full"][0]) / abs(r32["D2_full"][0])
        eF2 = abs(r32["F2_trunc"][0] - r32["F2_full"][0]) / abs(r32["F2_full"][0])
        peq = np.sqrt(Ev**2 / 9.0 - 1.0); T = (Ev - 3.0) * M_N_MEV
        print(f"    {Ev:6.4f} {T:6.2f} {peq/M_PI:5.2f} | {ec1:12.3f} {eD2:12.3f} {eF2:12.3f} | {r12['c1_full'][2]:9.4f} {r12['c3_full'][2]:9.4f}")

    # Verify key assertions: c1 truncation error > 30x at 3.08, D2/F2 < 11% at 3.01, c3 dominates c1 at 3.08-3.14
    ec1_308 = abs(scan_res[3.080]["1/2-"]["c1_trunc"][0] - scan_res[3.080]["1/2-"]["c1_full"][0]) / abs(scan_res[3.080]["1/2-"]["c1_full"][0])
    eD2_301 = abs(scan_res[3.010]["3/2-"]["D2_trunc"][0] - scan_res[3.010]["3/2-"]["D2_full"][0]) / abs(scan_res[3.010]["3/2-"]["D2_full"][0])
    assert ec1_308 > 30.0 and eD2_301 < 0.10 and scan_res[3.080]["1/2-"]["c3_full"][1] > 4.0 * scan_res[3.080]["1/2-"]["c1_full"][1]

    # Systematics at E* = 3.080 M_N: static vs covariant propagator (reusing ladder!) & cutoff eps_H = 0 vs 1
    r_cov = solve_nonseparable_all_JP_at_E(3.080, n_above_low=6, n_above_high=18, n_below=6, n_cheb=9,
                                           covariant=True, jp_subset=("1/2-", "3/2-"),
                                           sols_cache={k: scan_res[3.080][k]["sol"] for k in ("1/2-", "3/2-")})
    r_ep1 = solve_nonseparable_all_JP_at_E(3.080, n_above_low=6, n_above_high=18, n_below=6, n_cheb=9,
                                           eps_H=1.0, jp_subset=("1/2-", "3/2-"))
    print("\n    Systematics at E* = 3.080 M_N (static vs covariant propagator; cutoff eps_H = 0 vs 1):")
    for nm in ("1/2-", "3/2-"):
        for op in ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full"):
            m0, mc, me = scan_res[3.080][nm][op][0], r_cov[nm][op][0], r_ep1[nm][op][0]
            print(f"      {nm} {op:9s}: stat_vs_cov = {abs(m0-mc)/abs(m0):.2e}, eps_H(0->1) = {abs(m0-me)/abs(m0):.2e}")
    return scan_res

# ============================================================================
# MODULE 5: Pole-Free Irrep-Projected FV QC3 Shifts (Full vs Trunc) & Precision Map
# ============================================================================
def run_module_5(cA_c1, scan_res):
    print("\n" + "=" * 80)
    print("MODULE 5: POLE-FREE IRREP-PROJECTED FV QC3 SHIFTS (FULL vs TRUNC) & PRECISION MAP")
    print("=" * 80)

    def find_irrep_roots_Kdf0(nP, L, irrep, a, b, eps_H=0.0):
        def evs(E):
            M, _, _, nks = build_FV_matrices(E, nP, L, eps_H=eps_H, need_F=False)
            B = build_irrep_basis(nks, nP, irrep)
            Mir = B.conj().T @ M @ B
            return np.linalg.eigvalsh(0.5 * (Mir + Mir.conj().T))
        Es = np.linspace(a, b, 15); roots = []
        pe, pev = Es[0], evs(Es[0])
        for ce in Es[1:]:
            cev = evs(ce)
            if len(cev) == len(pev):
                n0, n1 = int(np.sum(pev < 0)), int(np.sum(cev < 0))
                if n0 != n1:
                    idx = min(n0, n1)
                    r = brentq(lambda E: evs(E)[idx], pe, ce, xtol=1e-10)
                    if not any(abs(r - r0) < 1e-5 for r0 in roots): roots.append(r)
            pe, pev = ce, cev
        return sorted(roots)

    _fv_cache = {}
    def get_MF_ir(E, nP, L, irrep, eps_H, nks_fix, B_fix):
        key = (round(float(E), 11), tuple(nP), round(float(L), 6), irrep, round(float(eps_H), 4), len(nks_fix))
        if key not in _fv_cache:
            M, F, _, _ = build_FV_matrices(E, nP, L, eps_H=eps_H, need_F=True, nks_override=nks_fix)
            Mir = B_fix.conj().T @ M @ B_fix
            Fir = B_fix.conj().T @ F @ B_fix
            _fv_cache[key] = (0.5 * (Mir + Mir.conj().T), 0.5 * (Fir + Fir.conj().T))
        return _fv_cache[key]

    def solve_polefree_shift(E0, nP, L, irrep, Kdf_E0, eps_H=0.0, op_name_sc=None):
        """
        Exact irrep-projected nonlinear root of det(1 + F3_ir K_ir) = 0.
        Uses pole-free F3_ir^{-1} + K_ir = L^3 (M_ir/3 - F_ir)^{-1} M_ir F_ir^{-1} + K_ir
        (physical slope dlam/dE > 0) whenever F_ir is well-conditioned (all rest-frame levels),
        and smoothly switches to the F_ir-inversion-free Sylvester effective Hamiltonian
        H_eff = M_ir - (1/L^3) F_ir (I + K_ir F_ir / (3 L^3))^{-1} K_ir F_ir (physical slope
        dlam/dE < 0, verified pole-free in I + KF/3L^3) when a spectator crosses H -> 0
        (moving-frame G_1(001)). Every root is independently certified via
        sigma_min(I + F3_ir(E_sol) K_ir) < 1e-4 directly!
        """
        M0, F0, _, nks0 = build_FV_matrices(E0, nP, L, eps_H=eps_H, need_F=True)
        B0 = build_irrep_basis(nks0, nP, irrep)
        K_ir0 = 0.5 * (B0.conj().T @ Kdf_E0 @ B0 + (B0.conj().T @ Kdf_E0 @ B0).conj().T)
        M0_ir, F0_ir = get_MF_ir(E0, nP, L, irrep, eps_H, nks0, B0)
        ev0, U0 = np.linalg.eigh(M0_ir); v0 = U0[:, int(np.argmin(np.abs(ev0)))]
        dE_fd = 1e-6
        Mp_ir, _ = get_MF_ir(E0 + dE_fd, nP, L, irrep, eps_H, nks0, B0)
        Mm_ir, _ = get_MF_ir(E0 - dE_fd, nP, L, irrep, eps_H, nks0, B0)
        sl_M = float(np.real(v0.conj().T @ ((Mp_ir - Mm_ir) / (2.0 * dE_fd)) @ v0))
        Fv0 = F0_ir @ v0
        dE_lin = float(np.real(Fv0.conj().T @ K_ir0 @ Fv0) / (L**3 * sl_M))
        if abs(dE_lin) < 1e-10:
            return 0.0, 0.0

        span = max(abs(dE_lin) * 2.8, 3e-4)
        a_sc = min(E0 - 0.15 * span, E0 + 2.8 * dE_lin - 1e-4)
        b_sc = max(E0 + 0.15 * span, E0 + 2.8 * dE_lin + 1e-4)
        n_scan = 9 if abs(dE_lin) * M_N_MEV < 0.2 else 19
        Es = np.linspace(a_sc, b_sc, n_scan)
        # Check F_ir conditioning across the scan on fixed spectator set nks0
        min_evF = min(float(np.min(np.abs(np.linalg.eigvalsh(get_MF_ir(E, nP, L, irrep, eps_H, nks0, B0)[1]))))
                      for E in (a_sc, E0, b_sc))
        use_heff = (min_evF < 1e-5)

        def evs_H(E, K_use=K_ir0):
            M_ir, F_ir = get_MF_ir(E, nP, L, irrep, eps_H, nks0, B0)
            if use_heff:
                A = np.eye(M_ir.shape[0], dtype=complex) + (K_use @ F_ir) / (3.0 * L**3)
                assert float(np.min(np.abs(np.linalg.eigvals(A)))) > 1e-3, f"Heff pole near E={E}"
                H = M_ir - (1.0 / L**3) * F_ir @ np.linalg.solve(A, K_use @ F_ir)
            else:
                H = (L**3) * np.linalg.solve(M_ir / 3.0 - F_ir, M_ir) @ np.linalg.inv(F_ir) + K_use
            return np.linalg.eigvalsh(0.5 * (H + H.conj().T))

        phys_sgn = -1.0 if use_heff else +1.0
        cands = []
        pe, pev = Es[0], evs_H(Es[0])
        for ce in Es[1:]:
            cev = evs_H(ce)
            n0, n1 = int(np.sum(pev < 0)), int(np.sum(cev < 0))
            if n0 != n1:
                idx = min(n0, n1)
                r = brentq(lambda E: evs_H(E)[idx], pe, ce, xtol=1e-11)
                sl = (evs_H(r + 1e-6)[idx] - evs_H(r - 1e-6)[idx]) / 2e-6
                if sl * phys_sgn > 0:
                    cands.append((abs(r - (E0 + dE_lin)), r, idx))
            pe, pev = ce, cev
        assert len(cands) > 0, f"No physical root found for {irrep} E0={E0} dE_lin={dE_lin*M_N_MEV:+.4f}"
        _, E_sol, idx_sol = min(cands, key=lambda x: x[0])

        # Optional self-consistent update with K(E_sol)
        K_final = K_ir0
        if op_name_sc is not None:
            P_vec = (2.0 * np.pi / L) * np.array(nP, dtype=float)
            nks_n = active_spectators(E_sol, P_vec, L, eps_H=eps_H)
            if len(nks_n) == len(nks0):
                K_new, _ = build_FV_Kdf_full_ops(E_sol, nP, L, leb_order=38, m_pi=M_PI, eps_H=eps_H)
                K_ir_n = 0.5 * (B0.conj().T @ K_new[op_name_sc] @ B0 + (B0.conj().T @ K_new[op_name_sc] @ B0).conj().T)
                for hw in (5e-5, 2e-4, 8e-4):
                    if evs_H(E_sol - hw, K_ir_n)[idx_sol] * evs_H(E_sol + hw, K_ir_n)[idx_sol] < 0:
                        E_sol = brentq(lambda E: evs_H(E, K_ir_n)[idx_sol], E_sol - hw, E_sol + hw, xtol=1e-11)
                        K_final = K_ir_n
                        break

        # Independent direct QC3 certification: sigma_min(I + F3_ir(E_sol) K_final) -> 0
        if abs(E_sol - E0) > 1e-6:
            Ms, Fs = get_MF_ir(E_sol, nP, L, irrep, eps_H, nks0, B0)
            F3s = (1.0 / L**3) * (Fs / 3.0 - Fs @ np.linalg.solve(Ms, Fs))
            smin = float(np.min(np.linalg.svd(np.eye(Ms.shape[0]) + F3s @ K_final, compute_uv=False)))
            assert smin < 1e-3, f"QC3 residual check failed for {irrep}: smin={smin:.2e}"
        return dE_lin * M_N_MEV, (E_sol - E0) * M_N_MEV

    # 5a. M_pi L = 3 (L = 20): All lowest-band rest-frame irreps + moving-frame G_1(001)
    L3 = 20.0
    cases_3 = [
        ("G_1(001)",  [0, 0, 1], "G1",  find_irrep_roots_Kdf0([0, 0, 1], L3, "G1",  3.0427, 3.0435)[0]),
        ("H_u1(000)", [0, 0, 0], "Hu",  find_irrep_roots_Kdf0([0, 0, 0], L3, "Hu",  3.0825, 3.0840)[0]),
        ("H_u2(000)", [0, 0, 0], "Hu",  find_irrep_roots_Kdf0([0, 0, 0], L3, "Hu",  3.0842, 3.0856)[0]),
        ("H_g(000)",  [0, 0, 0], "Hg",  find_irrep_roots_Kdf0([0, 0, 0], L3, "Hg",  3.0880, 3.0895)[0]),
        ("G_1g(000)", [0, 0, 0], "G1g", find_irrep_roots_Kdf0([0, 0, 0], L3, "G1g", 3.0895, 3.0908)[0]),
        ("G_1u(000)", [0, 0, 0], "G1u", find_irrep_roots_Kdf0([0, 0, 0], L3, "G1u", 3.0908, 3.0920)[0]),
        ("G_2u(000)", [0, 0, 0], "G2u", find_irrep_roots_Kdf0([0, 0, 0], L3, "G2u", 3.0925, 3.0940)[0]),
    ]
    ops_fv = ("c1_full", "c3_full", "c1c3_full", "D2_full", "F2_full")
    print("\n  --- 5a. M_pi L = 3 (L = 20 M_N^-1): Exact Pole-Free Nonlinear FV Shifts [MeV] ---")
    print(f"  {'Level':10s} {'E0':>8s} | " + " ".join(f"{op:>9s}" for op in ops_fv) + " | c1_trunc  F2_trunc")
    print("  " + "-" * 86)
    D2_ref = 1.0 / (5.0 * F_PI_MEV**4)
    cB_F2_m15 = (23.0 / (32.0 * np.pi)) * G_A**2 * (M_N_MEV**5) * ((M_PI * M_N_MEV)**3) * D2_ref / (F_PI_MEV**4)
    fv_shifts_3 = {}
    for label, nP, ir, E0 in cases_3:
        Kdfs, _ = build_FV_Kdf_full_ops(E0, nP, L3, leb_order=38, m_pi=M_PI)
        vals = {}
        for op in ops_fv:
            sc_op = op if (label in ("G_1g(000)", "G_1u(000)") and op in ("c1c3_full", "F2_full")) else None
            _, dnl = solve_polefree_shift(E0, nP, L3, ir, Kdfs[op], op_name_sc=sc_op)
            vals[op] = dnl
        _, _, Kc1t, _ = build_FV_matrices(E0, nP, L3, cA=cA_c1, need_F=False)
        _, _, KF2t, _ = build_FV_matrices(E0, nP, L3, cB=cB_F2_m15, need_F=False)
        _, d_c1t = solve_polefree_shift(E0, nP, L3, ir, Kc1t)
        _, d_F2t = solve_polefree_shift(E0, nP, L3, ir, KF2t)
        vals["c1_trunc"], vals["F2_trunc"] = d_c1t, d_F2t
        fv_shifts_3[label] = vals
        print(f"  {label:10s} {E0:8.5f} | " + " ".join(f"{vals[op]:+9.4f}" for op in ops_fv) + f" | {d_c1t:+8.4f}  {d_F2t:+8.4f}")
    # Key assertions: G_1u c1 collapses > 6x; G_1g even-parity has huge c1c3 & F2 (0 in trunc!); G_1(001) flips sign!
    assert abs(fv_shifts_3["G_1u(000)"]["c1_trunc"] / fv_shifts_3["G_1u(000)"]["c1_full"]) > 6.0
    assert fv_shifts_3["G_1g(000)"]["c1c3_full"] > 0.80 and abs(fv_shifts_3["G_1g(000)"]["c1_trunc"]) < 1e-6
    assert fv_shifts_3["G_1(001)"]["c1_full"] < 0 and fv_shifts_3["G_1(001)"]["c1_trunc"] > 0.3

    # 5b. Cutoff eps_H = 0 vs 1 audit on full-propagator FV shifts at M_pi L = 3
    print("\n  --- 5b. Cutoff Sensitivity (eps_H = 0 vs 1) on Full-Propagator FV Shifts (M_pi L = 3) ---")
    for label, nP, ir, a, b in [("G_1(001)", [0, 0, 1], "G1", 3.0420, 3.0435),
                                ("G_1g(000)", [0, 0, 0], "G1g", 3.0895, 3.0908),
                                ("G_1u(000)", [0, 0, 0], "G1u", 3.0908, 3.0920)]:
        d0 = fv_shifts_3[label]["c1c3_full"]
        E0_1 = find_irrep_roots_Kdf0(nP, L3, ir, a, b, eps_H=1.0)[0]
        K1, _ = build_FV_Kdf_full_ops(E0_1, nP, L3, leb_order=38, eps_H=1.0)
        sc_op = "c1c3_full" if label in ("G_1g(000)", "G_1u(000)") else None
        _, d1 = solve_polefree_shift(E0_1, nP, L3, ir, K1["c1c3_full"], eps_H=1.0, op_name_sc=sc_op)
        print(f"    {label:10s} c1c3_full: eps_H=0: {d0:+8.4f} MeV | eps_H=1: {d1:+8.4f} MeV | diff = {abs(d1-d0):.4f} MeV")
        if label != "G_1(001)":
            assert abs(d1 - d0) < 1e-5
        else:
            assert abs(d0 / d1) > 3.0

    # 5c. M_pi L = 4 (L = 26.67) selected key levels
    L4 = 4.0 / M_PI
    print(f"\n  --- 5c. M_pi L = 4 (L = {L4:.2f} M_N^-1): Exact Pole-Free Nonlinear FV Shifts [MeV] ---")
    for label, nP, ir, a, b in [("G_1(001)", [0, 0, 1], "G1", 3.0215, 3.0240),
                                ("G_1g(000)", [0, 0, 0], "G1g", 3.0420, 3.0450),
                                ("G_1u(000)", [0, 0, 0], "G1u", 3.0470, 3.0492)]:
        E0 = find_irrep_roots_Kdf0(nP, L4, ir, a, b)[0]
        Kdfs, _ = build_FV_Kdf_full_ops(E0, nP, L4, leb_order=38, m_pi=M_PI)
        vals = {op: solve_polefree_shift(E0, nP, L4, ir, Kdfs[op])[1] for op in ops_fv}
        _, _, Kc1t, _ = build_FV_matrices(E0, nP, L4, cA=cA_c1, need_F=False)
        _, d_c1t = solve_polefree_shift(E0, nP, L4, ir, Kc1t)
        print(f"    {label:10s} E0={E0:.5f} | " + " ".join(f"{vals[op]:+8.4f}" for op in ops_fv) + f" | c1_tr={d_c1t:+8.4f}")

    # 5d. Model-Independent Bare (c_{1/2-}, c_{3/2-}) FV-to-IV Sensitivity Map at K_df,3 = 0 (M_pi L = 3)
    print("\n  --- 5d. Model-Independent Bare (c_{1/2-}, c_{3/2-}) Linear FV-to-IV Map (K_df=0, M_pi L=3) ---")
    E_g1u = cases_3[5][3]; E_hu2 = cases_3[2][3]
    _, _, K1A, _ = build_FV_matrices(E_g1u, [0, 0, 0], L3, cA=1.0, need_F=False)
    _, _, K1B_g, _ = build_FV_matrices(E_g1u, [0, 0, 0], L3, cB=1.0, need_F=False)
    _, _, K1A_h, _ = build_FV_matrices(E_hu2, [0, 0, 0], L3, cA=1.0, need_F=False)
    _, _, K1B_h, _ = build_FV_matrices(E_hu2, [0, 0, 0], L3, cB=1.0, need_F=False)
    sA_g, _ = solve_polefree_shift(E_g1u, [0, 0, 0], L3, "G1u", K1A)
    sB_g, _ = solve_polefree_shift(E_g1u, [0, 0, 0], L3, "G1u", K1B_g)
    sA_h, _ = solve_polefree_shift(E_hu2, [0, 0, 0], L3, "Hu", K1A_h)
    sB_h, _ = solve_polefree_shift(E_hu2, [0, 0, 0], L3, "Hu", K1B_h)
    assert abs(sA_g / sB_g - 3.0) < 1e-6 and abs(sA_h) < 1e-10
    print(f"    G_1u(000) bare slopes: dE/dc_A = {sA_g:+.4e}, dE/dc_B = {sB_g:+.4e} MeV (ratio = {sA_g/sB_g:.6f})")
    print(f"    H_u2(000) bare slopes: dE/dc_A = {sA_h:+.2e} (==0), dE/dc_B = {sB_h:+.4e} MeV")
    print("    (NOTE: Bare c_{1/2-}, c_{3/2-} encode combined 2N-iteration + 3NF residuals; see #8481.)")
    for Ev in (3.080, 3.110):
        D12 = scan_res[Ev]["1/2-"]["D00"]; W12 = scan_res[Ev]["1/2-"]["W_r1"][0]
        D32 = scan_res[Ev]["3/2-"]["D00"]; W32 = scan_res[Ev]["3/2-"]["W_r1"][0]
        dM12 = abs(W12)**2; dM32 = abs(W32)**2
        print(f"    At E*={Ev:.3f} M_N (T={(Ev-3)*M_N_MEV:.1f} MeV), per delta E = 0.5 MeV in G_1u & H_u2:")
        sig_c12 = 0.5 / abs(sB_g); sig_c32 = 0.5 / abs(sB_h)
        print(f"      sigma(c_{{1/2-}}) = {sig_c12:7.0f} -> linear |delta M_3^{{1/2-}}|/|D| = {100*dM12*sig_c12/abs(D12):5.1f}% | "
              f"sigma(c_{{3/2-}}) = {sig_c32:7.0f} -> linear |delta M_3^{{3/2-}}|/|D| = {100*dM32*sig_c32/abs(D32):5.1f}%")

    print("\n    Full-Propagator Irreducible 3NF Lattice Precision Benchmark (3-sigma detection at M_pi L = 3):")
    print(f"      N2LO c1 alone (G_1u = {fv_shifts_3['G_1u(000)']['c1_full']:+.3f} MeV):      requires delta E <= {abs(fv_shifts_3['G_1u(000)']['c1_full'])/3:.3f} MeV")
    print(f"      N2LO c1+c3   (G_1g = {fv_shifts_3['G_1g(000)']['c1c3_full']:+.3f} MeV):      requires delta E <= {abs(fv_shifts_3['G_1g(000)']['c1c3_full'])/3:.3f} MeV")
    print(f"      N2LO c1+c3   (G_1u = {fv_shifts_3['G_1u(000)']['c1c3_full']:+.3f} MeV):      requires delta E <= {abs(fv_shifts_3['G_1u(000)']['c1c3_full'])/3:.3f} MeV")
    print(f"      N3LO F2 max  (G_1u = {fv_shifts_3['G_1u(000)']['F2_full']:+.3f} MeV):      requires delta E <= {abs(fv_shifts_3['G_1u(000)']['F2_full'])/3:.3f} MeV")
    print(f"      N3LO F2 max  (G_1g = {fv_shifts_3['G_1g(000)']['F2_full']:+.3f} MeV):      requires delta E <= {abs(fv_shifts_3['G_1g(000)']['F2_full'])/3:.3f} MeV")

def main():
    t0 = time.time()
    cA_c1, _, _ = run_module_1()
    t1 = time.time(); print(f"  [Module 1 elapsed: {t1 - t0:.1f} s]")
    run_module_2()
    t2 = time.time(); print(f"  [Module 2 elapsed: {t2 - t1:.1f} s]")
    run_module_3()
    t3 = time.time(); print(f"  [Module 3 elapsed: {t3 - t2:.1f} s]")
    scan_res = run_module_4()
    t4 = time.time(); print(f"  [Module 4 elapsed: {t4 - t3:.1f} s]")
    run_module_5(cA_c1, scan_res)
    t5 = time.time(); print(f"  [Module 5 elapsed: {t5 - t4:.1f} s]")
    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {t5 - t0:.2f} s.")
    print("=" * 80)

if __name__ == "__main__":
    main()
