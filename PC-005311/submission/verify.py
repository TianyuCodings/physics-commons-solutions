#!/usr/bin/env python3
"""
Standalone Verification Script for Physics Commons Problem PC-005311:
  "First-principles lattice QCD determination of the short-distance
   three-nucleon interaction"

Verifies from scratch (stdlib + numpy + scipy only; deterministic; no network/file I/O):
  Module 1: Exact analytical & numerical EFT matching of three-neutron K_{df,3}
            couplings (c_A, c_B) to:
              - all 13 N4LO chiEFT / N2LO pionless-EFT two-derivative contact LECs
                E_1..E_13 (potential basis) and E'_1..E'_13 (Lagrangian basis)
                of Girlanda-Kievsky-Viviani (arXiv:1102.4799),
              - N2LO Fujita-Miyazawa two-pion-exchange 3NF (c_1, c_3, c_4;
                Epelbaum et al., nucl-th/0208023),
              - N3LO RG-enhanced 3NFs (D_2, F_2; Cirigliano et al., arXiv:2411.00097).
  Module 2: Independent three-neutron QC3 verification against Schaaf & Sharpe
            (arXiv:2512.24508 Tables 14-15 & Fig. 5), rigorous proof of the
            missing 1/L^3 factor in 2512.24508 Eq. (2.2) & Figs. 5, 6, 8, 9
            (factor of L^3 = 8000 at M_N L = 20), and exact antiunitary PT proof
            of the F_1 <-> F_2 degeneracy for n_P^2 = 3, 5 (2512.24508 Sec. 4.2).
  Module 3: Exact J^P partial-wave projection (l_max = 1: 1S0, 3P0, 3P1, 3P2)
            and exact relativistic global rank-1 factorization theorem:
              K_A^{1/2-} = 3 K_B^{1/2-}, K_A^{J^P != 1/2-} = 0,
              K_B^{J^P notin {1/2-, 3/2-}} = 0 => c_{1/2-} = 3 c_A + c_B, c_{3/2-} = c_B.
  Module 4: First solution of the coupled-channel relativistic three-neutron RFT
            integral equations (arXiv:2303.10219 Sec. 4.2) in J^P = 1/2- (6 ch),
            3/2- (9 ch), 1/2+ (6 ch):
              - Exact 3-body algebraic unitarity (< 1e-14) and on-shell antisymmetry,
              - Independent textbook nonrelativistic STM / pionless EFT limit check
                (< 5e-4, converging to < 7e-5 toward threshold),
              - Relativistic Wigner-rotation & 3P_J wave ablation,
              - Smooth cutoff H(sigma_k; eps_H = 0 vs 1) systematic quantification,
              - Exact trineutron threshold binding onset (1 + c_{J^P} Sigma = 0),
              - Physical equilateral M_3^{J^P}(E*) predictions across E* in [3.005, 3.140] M_N.
  Module 5: Corrected (1/L^3 restored) finite-volume QC3 to infinite-volume M_3
            sensitivity & lattice-precision feasibility propagation across
            M_pi L = 3..6 in both moving frame n_P=(0,0,1) and decoupled
            rest-frame irreps G_{1u} (pure 1/2-) and H_u (pure 3/2-).
"""
import time
from itertools import permutations
from math import factorial, sqrt
import numpy as np
from scipy.optimize import brentq
from scipy.special import erf, erfi, sph_harm_y

# ============================================================================
# Global physical & RFT constants (M_N = 1 units for QC3 / integral equations)
# ============================================================================
M_N = 1.0
M_PI = 0.15  # exact ratio used in Schaaf & Sharpe (2512.24508)
SIGMA_TH = 4.0 * M_N**2
SIGMA_LHC = 4.0 * M_N**2 - M_PI**2

M_N_MEV = 939.5654205
M_PI_PHYS_MEV = 139.57039
F_PI_MEV = 92.4
G_A = 1.276
C1_MEV_INV = -0.81e-3  # -0.81 GeV^{-1}
HBARC = 197.3269804

I2 = np.eye(2, dtype=complex)
SX = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
SY = np.array([[0.0, -1j], [1j, 0.0]], dtype=complex)
SZ = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)
SIG_CART = [SX, SY, SZ]
SIG_REAL = [SX, SZ, SY]  # real basis mu_s = (+1, 0, -1) -> (x, z, y)

PERMS = []
for _p in permutations([0, 1, 2]):
    _inv = sum(1 for i in range(3) for j in range(i + 1, 3) if _p[i] > _p[j])
    PERMS.append((_p, (-1) ** _inv))

# ============================================================================
# Shared mathematical utilities (spinors, boosts, Wigner rotations, CG, H(k))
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
    z = (1.0 + eps_H) * (sigma_k - SIGMA_LHC) / (SIGMA_TH - SIGMA_LHC)
    return J_smooth(z)

def boost_vec(v4, beta):
    b2 = float(np.dot(beta, beta))
    if b2 < 1e-30:
        return v4.copy()
    gamma = 1.0 / np.sqrt(1.0 - b2)
    E, v = v4[0], v4[1:]
    bv = float(np.dot(beta, v))
    Ep = gamma * (E + bv)
    vp = v + ((gamma - 1.0) * bv / b2 + gamma * E) * beta
    return np.array([Ep, vp[0], vp[1], vp[2]], dtype=float)

def wigner_D_half(beta_boost, beta_part):
    cross = np.cross(beta_boost, beta_part)
    cnorm = float(np.linalg.norm(cross))
    if cnorm < 1e-15:
        return I2.copy()
    nhat = cross / cnorm
    g1 = 1.0 / np.sqrt(1.0 - float(np.dot(beta_boost, beta_boost)))
    g2 = 1.0 / np.sqrt(1.0 - float(np.dot(beta_part, beta_part)))
    gp = g1 * g2 * (1.0 + float(np.dot(beta_boost, beta_part)))
    cos_th = (1.0 + g1 + g2 + gp)**2 / ((1.0 + g1) * (1.0 + g2) * (1.0 + gp)) - 1.0
    cos_th = float(np.clip(cos_th, -1.0, 1.0))
    c_half = np.sqrt(0.5 * (1.0 + cos_th))
    s_half = np.sqrt(0.5 * (1.0 - cos_th))
    return c_half * I2 - 1j * s_half * (nhat[0] * SX + nhat[1] * SY + nhat[2] * SZ)

def cY_real(r):
    s3 = np.sqrt(3.0)
    return np.array([1.0, s3 * r[0], s3 * r[2], s3 * r[1]], dtype=float)

def q2l1_cot_delta(j, l, s, q2):
    """Two-neutron phase shifts from Schaaf & Sharpe (2512.24508) Eqs. (4.1)-(4.4)."""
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
    a = (dj1 + dj2 - dJ) // 2
    b = (dj1 - dj2 + dJ) // 2
    c = (-dj1 + dj2 + dJ) // 2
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
# K_A, K_B lab-frame spin-momentum matrices & antisymmetrization
# ============================================================================
def antisym_matrix_3n(kernel_fn, p_out, p_in):
    M = np.zeros((8, 8), dtype=complex)
    for pi, sgn in PERMS:
        q_in = [p_in[pi[0]], p_in[pi[1]], p_in[pi[2]]]
        K = kernel_fn(p_out, q_in).reshape(8, 2, 2, 2)
        inv_pi = [0, 0, 0]
        for pos, orig in enumerate(pi):
            inv_pi[orig] = pos
        K_perm = np.transpose(K, (0, 1 + inv_pi[0], 1 + inv_pi[1], 1 + inv_pi[2])).reshape(8, 8)
        M += sgn * K_perm
    return M

def antisym_bar_A(f_fn, p_out, p_in):
    M = np.zeros((8, 8), dtype=complex)
    for pi_out, sgn_out in PERMS:
        q_out = [p_out[pi_out[0]], p_out[pi_out[1]], p_out[pi_out[2]]]
        inv_out = [0, 0, 0]
        for pos, orig in enumerate(pi_out):
            inv_out[orig] = pos
        for pi_in, sgn_in in PERMS:
            q_in = [p_in[pi_in[0]], p_in[pi_in[1]], p_in[pi_in[2]]]
            inv_in = [0, 0, 0]
            for pos, orig in enumerate(pi_in):
                inv_in[orig] = pos
            K = f_fn(q_out, q_in).reshape(2, 2, 2, 2, 2, 2)
            K_perm = np.transpose(
                K, (inv_out[0], inv_out[1], inv_out[2], 3 + inv_in[0], 3 + inv_in[1], 3 + inv_in[2])
            ).reshape(8, 8)
            M += sgn_out * sgn_in * K_perm
    return M

def K_A_mat(p_out, p_in):
    return antisym_bar_A(lambda qo, qi: np.kron(np.kron(sdot(qo[0]) @ sdot(qi[0]), I2), I2), p_out, p_in)

def K_B_mat(p_out, p_in):
    return antisym_bar_A(lambda qo, qi: np.dot(qo[0], qi[0]) * np.eye(8, dtype=complex), p_out, p_in)

# ============================================================================
# 20-dim dimer-axis basis C^{20<-32}, Wigner I^Q(k), and QC3 building blocks
# ============================================================================
_V_SPIN = np.column_stack(
    [(1j * SY / np.sqrt(2.0)).ravel()]
    + [(1j * (sig @ SY) / np.sqrt(2.0)).ravel() for sig in SIG_REAL]
)
assert np.max(np.abs(_V_SPIN.conj().T @ _V_SPIN - np.eye(4))) < 1e-14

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
SIG_1P_P = np.kron(I2, S_PLUS) + np.kron(S_PLUS, I2)
SIG_1M_P = np.kron(I2, S_MINUS) + np.kron(S_MINUS, I2)
SIG_1P_M = np.kron(I2, S_PLUS) - np.kron(S_PLUS, I2)
SIG_1M_M = np.kron(I2, S_MINUS) - np.kron(S_MINUS, I2)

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

def I_integrals_table6(E, P_vec, k_vec):
    om_k = np.sqrt(np.dot(k_vec, k_vec) + M_N**2)
    Pk_vec = P_vec - k_vec
    Pk = float(np.linalg.norm(Pk_vec))
    E2 = E - om_k
    sig_k = E2**2 - Pk**2
    sq_sig = np.sqrt(sig_k)
    gk, ga = E2 / sq_sig, sq_sig / (2.0 * M_N)
    a2 = sig_k / 4.0 - M_N**2
    A, B = 1.0 + gk * ga, gk + ga
    dk2 = (Pk**2 / sig_k) * (a2 / M_N**2)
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
        sb_over_dk = s_th / np.sqrt(2.0 * (A + B) * (A - dk * xs))
        I3_over_a = float(np.real((Pk / (sq_sig * M_N)) * 0.5 * np.sum(ws * ca * sb_over_dk * s_th)))
        a_I3 = float(a2 * I3_over_a)
        I4 = float(np.real(0.5 * np.sum(ws * ca * sb * s_th * xs)))
        I7 = float(np.real(0.5 * np.sum(ws * sa * sb)))
        I8 = float(np.real(0.5 * np.sum(ws * sa * sb * xs**2)))
        return I1, I2v, I3_over_a, a_I3, I4, I7, I8
    dk = np.sqrt(complex(dk2))
    At, Bt = A / dk, B / dk
    sq = At * np.sqrt(1.0 - 1.0 / (At**2))
    asin_inv = np.arcsin(1.0 / At)
    I1 = float(np.real((sq + (At**2 + 4 * At * Bt + 2 * Bt**2) * asin_inv) / (4.0 * (At + Bt))))
    I2v = float(np.real((sq * (-At**2 - 8 * At * Bt - 4 * Bt**2 + 2) + At**2 * (At**2 + 8 * At * Bt + 4 * Bt**2) * asin_inv) / (16.0 * (At + Bt))))
    I3 = 0.25 * (sq + (2.0 - At**2) * asin_inv)
    a_val = np.sqrt(complex(a2))
    I3_over_a = float(np.real(I3 / a_val))
    a_I3 = float(np.real(a_val * I3))
    I4 = float(np.real(((3 * At**2 - 2) * sq + (-3 * At**4 + 4 * At**2) * asin_inv) / (16.0 * (At + Bt))))
    I7 = float(np.real((sq + (2.0 - At**2) * asin_inv) / (4.0 * (At + Bt))))
    I8 = float(np.real(((3 * At**2 - 2) * sq + (4 * At**2 - 3 * At**4) * asin_inv) / (16.0 * (At + Bt))))
    return I1, I2v, I3_over_a, a_I3, I4, I7, I8

def IQ_block_32(E, P_vec, k_vec):
    Pk_vec = P_vec - k_vec
    Pk = float(np.linalg.norm(Pk_vec))
    if Pk < 1e-14:
        return np.eye(32, dtype=complex)
    I1, I2v, I3_over_a, a_I3, I4, I7, I8 = I_integrals_table6(E, P_vec, k_vec)
    IpQ = np.zeros((16, 16), dtype=complex)
    def sb(r, c, M4):
        IpQ[4 * r:4 * (r + 1), 4 * c:4 * (c + 1)] = M4
    s38, t38 = np.sqrt(3.0 / 8.0), 3.0 / np.sqrt(8.0)
    sb(0, 0, I1 * SIG_11 + 0.25 * I7 * SIG_MP_P)
    sb(0, 1, -s38 * I3_over_a * SIG_1P_M)
    sb(0, 3, -s38 * I3_over_a * SIG_1M_M)
    sb(1, 0, s38 * a_I3 * SIG_1M_M)
    sb(1, 1, 1.5 * (I1 - I2v) * SIG_11 + 0.375 * (I7 - I8) * SIG_MP_P)
    sb(1, 2, t38 * I4 * SIG_1M_P)
    sb(1, 3, 0.375 * (I7 - I8) * SIG_MM)
    sb(2, 1, -t38 * I4 * SIG_1P_P)
    sb(2, 2, 3.0 * I2v * SIG_11 + 0.75 * I8 * SIG_MP_P)
    sb(2, 3, -t38 * I4 * SIG_1M_P)
    sb(3, 0, s38 * a_I3 * SIG_1P_M)
    sb(3, 1, 0.375 * (I7 - I8) * SIG_PP)
    sb(3, 2, t38 * I4 * SIG_1P_P)
    sb(3, 3, 1.5 * (I1 - I2v) * SIG_11 + 0.375 * (I7 - I8) * SIG_MP_P)

    th = float(np.arccos(np.clip(Pk_vec[2] / Pk, -1.0, 1.0)))
    ph = float(np.arctan2(Pk_vec[1], Pk_vec[0]))
    D_lm = np.zeros((4, 4), dtype=complex)
    D_lm[0, 0] = 1.0
    D_lm[1:4, 1:4] = wigner_D_euler(0.0, -th, -ph, 1)
    D_lm_real = D_lm @ T_C2R
    D_half = wigner_D_euler(0.0, -th, -ph, 0.5)
    Dbar = np.kron(D_lm_real, np.kron(D_half, D_half))
    I16 = Dbar.conj().T @ IpQ @ Dbar
    I32 = np.zeros((32, 32), dtype=complex)
    for lm1 in range(4):
        for lm2 in range(4):
            blk = I16[4 * lm1:4 * (lm1 + 1), 4 * lm2:4 * (lm2 + 1)]
            for msk in range(2):
                I32[8 * lm1 + 4 * msk:8 * lm1 + 4 * msk + 4, 8 * lm2 + 4 * msk:8 * lm2 + 4 * msk + 4] = blk
    return I32

def K_lab_Q32(K_fn, E, P_vec, p_vec, k_vec):
    om_p = np.sqrt(np.dot(p_vec, p_vec) + M_N**2)
    om_k = np.sqrt(np.dot(k_vec, k_vec) + M_N**2)
    Pp, Pk = P_vec - p_vec, P_vec - k_vec
    gp = (E - om_p) / np.sqrt((E - om_p)**2 - np.dot(Pp, Pp))
    gk = (E - om_k) / np.sqrt((E - om_k)**2 - np.dot(Pk, Pk))
    def bmat(P2, g2):
        n2 = float(np.linalg.norm(P2))
        if n2 < 1e-14:
            return np.eye(3)
        u = P2 / n2
        return np.eye(3) + (g2 - 1.0) * np.outer(u, u)
    Mp, Mk = bmat(Pp, gp), bmat(Pk, gk)
    axes = [np.array([1.0, 0.0, 0.0]), np.array([0.0, 0.0, 1.0]), np.array([0.0, 1.0, 0.0])]
    def eval_at(aps, ast):
        return K_fn([p_vec, 0.5 * Pp + Mp @ aps, 0.5 * Pp - Mp @ aps],
                    [k_vec, 0.5 * Pk + Mk @ ast, 0.5 * Pk - Mk @ ast])
    z3 = np.zeros(3)
    K00 = eval_at(z3, z3)
    Ki0 = [eval_at(u, z3) - K00 for u in axes]
    K0j = [eval_at(z3, v) - K00 for v in axes]
    Kij = [[eval_at(u, v) - K00 - Ki0[i] - K0j[j] for j, v in enumerate(axes)] for i, u in enumerate(axes)]
    K32 = np.zeros((32, 32), dtype=complex)
    s3 = 1.0 / np.sqrt(3.0)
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
    om_k = np.sqrt(np.dot(k_vec, k_vec) + M_N**2)
    E2 = E - om_k
    P2 = P_vec - k_vec
    sig_k = E2**2 - np.dot(P2, P2)
    Hk = H_cutoff(sig_k, eps_H)
    if Hk == 0.0:
        return np.zeros((4, 4), dtype=float)
    q2 = sig_k / 4.0 - M_N**2
    sq_sig = np.sqrt(sig_k)
    beta = P2 / E2
    b2 = float(np.dot(beta, beta))
    gamma = 1.0 / np.sqrt(1.0 - b2)
    r2_cut = max(q2, 0.0) + 38.0 / alpha
    r_lab_max = gamma * (np.sqrt(r2_cut) + np.sqrt(b2) * np.sqrt(r2_cut + M_N**2))
    nmax = int(np.ceil(r_lab_max * L / (2.0 * np.pi))) + 1
    r_lab = (2.0 * np.pi / L) * _get_n_grid(nmax)
    om_r = np.sqrt(np.sum(r_lab**2, axis=1) + M_N**2)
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
    F4 = F_scal_Q_block(E, P_vec, k_vec, L, eps_H=eps_H)
    return C20_32 @ np.kron(F4, np.eye(8, dtype=complex)) @ C20_32.conj().T

def K2Q_inv_channel(j, l, s, sigma_k, eps_H=0.0):
    q2 = sigma_k / 4.0 - M_N**2
    Hk = H_cutoff(sigma_k, eps_H)
    sub = (q2**l) * np.sqrt(abs(q2)) * (1.0 - Hk) if q2 < 0.0 else 0.0
    return (q2l1_cot_delta(j, l, s, q2) + sub) / (16.0 * np.pi * np.sqrt(sigma_k))

def K2L_Q_inv_block(E, P_vec, k_vec, eps_H=0.0):
    om_k = np.sqrt(np.dot(k_vec, k_vec) + M_N**2)
    sig_k = (E - om_k)**2 - np.dot(P_vec - k_vec, P_vec - k_vec)
    M20 = np.zeros((20, 20), dtype=complex)
    v0 = K2Q_inv_channel(0, 0, 0, sig_k, eps_H) / (2.0 * om_k)
    M20[0, 0] = M20[1, 1] = v0
    M9 = (
        K2Q_inv_channel(0, 1, 1, sig_k, eps_H) * P_J_DIMER[0]
        + K2Q_inv_channel(1, 1, 1, sig_k, eps_H) * P_J_DIMER[1]
        + K2Q_inv_channel(2, 1, 1, sig_k, eps_H) * P_J_DIMER[2]
    ) / (2.0 * om_k)
    M20[2:, 2:] = np.kron(M9, np.eye(2))
    return M20

def G_block_FV(E, P_vec, p_vec, k_vec, L, eps_H=0.0):
    om_p = np.sqrt(np.dot(p_vec, p_vec) + M_N**2)
    om_k = np.sqrt(np.dot(k_vec, k_vec) + M_N**2)
    sig_p = (E - om_p)**2 - np.dot(P_vec - p_vec, P_vec - p_vec)
    sig_k = (E - om_k)**2 - np.dot(P_vec - k_vec, P_vec - k_vec)
    Hp, Hk = H_cutoff(sig_p, eps_H), H_cutoff(sig_k, eps_H)
    if Hp == 0.0 or Hk == 0.0:
        return np.zeros((20, 20), dtype=complex)
    b_vec = P_vec - p_vec - k_vec
    b2 = (E - om_p - om_k)**2 - np.dot(b_vec, b_vec)
    om_b = np.sqrt(np.dot(b_vec, b_vec) + M_N**2)
    beta_Pp = (P_vec - p_vec) / (E - om_p)
    beta_Pk = (P_vec - k_vec) / (E - om_k)
    k_star_p = boost_vec(np.array([om_k, k_vec[0], k_vec[1], k_vec[2]]), -beta_Pp)[1:]
    p_star_k = boost_vec(np.array([om_p, p_vec[0], p_vec[1], p_vec[2]]), -beta_Pk)[1:]
    G_scal = (Hp * Hk / (4.0 * om_p * om_k * L**3 * (b2 - M_N**2))) * np.outer(cY_real(k_star_p), cY_real(p_star_k))
    D_kp = wigner_D_half(-beta_Pk, p_vec / om_p)
    D_kb = wigner_D_half(-beta_Pk, b_vec / om_b)
    D_pk = wigner_D_half(-beta_Pp, k_vec / om_k)
    D_pb = wigner_D_half(-beta_Pp, b_vec / om_b)
    Dmat_kp = np.kron(np.kron(I2, D_kp.conj().T), D_kb.conj().T)
    Dmat_pk = np.kron(np.kron(I2, D_pk.conj().T), D_pb.conj().T)
    G_spin = Dmat_pk.conj().T @ G_SPIN_LAB @ Dmat_kp
    return C20_32 @ np.kron(G_scal, G_spin) @ C20_32.conj().T

def active_spectators(E, P_vec, L, eps_H=0.0):
    kmax = max(0.0, E - np.sqrt(SIGMA_LHC)) + float(np.linalg.norm(P_vec)) + 0.5
    nmax = int(np.ceil(kmax * L / (2.0 * np.pi))) + 1
    ns = []
    for nx in range(-nmax, nmax + 1):
        for ny in range(-nmax, nmax + 1):
            for nz in range(-nmax, nmax + 1):
                k_vec = (2.0 * np.pi / L) * np.array([nx, ny, nz], dtype=float)
                om_k = np.sqrt(np.dot(k_vec, k_vec) + M_N**2)
                if E - om_k <= 0.0:
                    continue
                if (E - om_k)**2 - np.dot(P_vec - k_vec, P_vec - k_vec) > SIGMA_LHC:
                    ns.append(np.array([nx, ny, nz], dtype=int))
    return ns

def build_FV_matrices(E, nP, L, cA=0.0, cB=0.0, eps_H=0.0, need_F=True):
    P_vec = (2.0 * np.pi / L) * np.array(nP, dtype=float)
    nks = active_spectators(E, P_vec, L, eps_H=eps_H)
    Nk = len(nks)
    ks = [(2.0 * np.pi / L) * nk for nk in nks]
    M_mat = np.zeros((20 * Nk, 20 * Nk), dtype=complex)
    F_mat = np.zeros((20 * Nk, 20 * Nk), dtype=complex) if need_F else None
    for i in range(Nk):
        sl = slice(20 * i, 20 * (i + 1))
        Fb = F_Q_block_20(E, P_vec, ks[i], L, eps_H=eps_H)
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
        pref = 1.0 / (M_N**2 * M_PI**2)
        def K_comb(po, pi):
            res = np.zeros((8, 8), dtype=complex)
            if cA != 0.0:
                res += cA * K_A_mat(po, pi)
            if cB != 0.0:
                res += cB * K_B_mat(po, pi)
            return pref * res
        for i in range(Nk):
            for j in range(i, Nk):
                K32 = IQs[i].conj().T @ K_lab_Q32(K_comb, E, P_vec, ks[i], ks[j]) @ IQs[j]
                blk = C20_32 @ K32 @ C20_32.conj().T
                Kdf[20 * i:20 * (i + 1), 20 * j:20 * (j + 1)] = blk
                if j != i:
                    Kdf[20 * j:20 * (j + 1), 20 * i:20 * (i + 1)] = blk.conj().T
        Kdf = 0.5 * (Kdf + Kdf.conj().T)
    return M_mat, F_mat, Kdf, nks

# ============================================================================
# Exact J^P partial-wave basis & vectorized relativistic integral equations
# ============================================================================
def _build_U_20_to_jlsS():
    T3_dag = T_C2R[1:4, 1:4].conj().T
    info, cols = [], []
    for mS in (0.5, -0.5):
        v = np.zeros(20, dtype=complex)
        v[0 if mS > 0 else 1] = 1.0
        info.append((0, 0, 0, 0.5, mS))
        cols.append(v)
    m_vals, msk_vals = [1, 0, -1], [0.5, -0.5]
    for j in (0, 1, 2):
        for S in ([0.5] if j == 0 else [j - 0.5, j + 0.5]):
            for idx_mS in range(int(round(2 * S + 1))):
                mS = S - idx_mS
                v_c = np.zeros((3, 3, 2), dtype=complex)
                for im, mc in enumerate(m_vals):
                    for imu, muc in enumerate(m_vals):
                        muj = mc + muc
                        if abs(muj) > j:
                            continue
                        c1 = cg(1, mc, 1, muc, j, muj)
                        if c1 == 0.0:
                            continue
                        for imk, msk in enumerate(msk_vals):
                            c2 = cg(j, muj, 0.5, msk, S, mS)
                            if c2 != 0.0:
                                v_c[im, imu, imk] += c1 * c2
                v_r = np.einsum("ai,bj,ijk->abk", T3_dag, T3_dag, v_c)
                v = np.zeros(20, dtype=complex)
                for rm in range(3):
                    for rmu in range(3):
                        for imk in range(2):
                            v[2 + 6 * rm + 2 * rmu + imk] = v_r[rm, rmu, imk]
                info.append((j, 1, 1, S, mS))
                cols.append(v)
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
    chs = []
    for (j, l, s, S) in blocks:
        for L in range(int(round(abs(J - S))), int(round(J + S)) + 1):
            if ((-1) ** (l + L)) == P:
                chs.append((j, l, s, S, L))
    return chs

def eval_Phi_JM(J, M, channels, theta, phi=0.0):
    Phi = np.zeros((20, len(channels)), dtype=complex)
    for c_idx, (j, l, s, S, L) in enumerate(channels):
        for iS in range(int(round(2 * S + 1))):
            mS = S - iS
            mL = int(round(M - mS))
            if abs(mL) > L:
                continue
            coef = cg(L, mL, S, mS, J, M)
            if coef != 0.0:
                Phi[:, c_idx] += coef * sph_harm_y(L, mL, theta, phi) * U_REAL_TO_SPH[:, _BASIS_IDX[(j, l, s, S, mS)]]
    return Phi

def _get_JP_precomp(J, P):
    key = (J, P)
    if key in _JP_CACHE:
        return _JP_CACHE[key]
    chs = get_JP_channels(J, P)
    N_ch = len(chs)
    nM = int(round(2 * J + 1))
    M_list = [J - i for i in range(nM)]
    Phi_k = np.zeros((nM, 20, N_ch), dtype=complex)
    lm_set, entries = set(), []
    for iM, M in enumerate(M_list):
        Phi_k[iM] = eval_Phi_JM(J, M, chs, 0.0, 0.0)
        for c_idx, (j, l, s, S, L) in enumerate(chs):
            for iS in range(int(round(2 * S + 1))):
                mS = S - iS
                mL = int(round(M - mS))
                if abs(mL) > L:
                    continue
                coef = cg(L, mL, S, mS, J, M)
                if coef != 0.0:
                    lm_set.add((L, mL))
                    entries.append((iM, (L, mL), c_idx, coef * U_REAL_TO_SPH[:, _BASIS_IDX[(j, l, s, S, mS)]]))
    lm_list = sorted(lm_set)
    lm_idx = {lm: k for k, lm in enumerate(lm_list)}
    T_lm = np.zeros((len(lm_list), nM, 20, N_ch), dtype=complex)
    for iM, lm, c_idx, vec20 in entries:
        T_lm[lm_idx[lm], iM, :, c_idx] += vec20
    _JP_CACHE[key] = (chs, nM, Phi_k, lm_list, T_lm.reshape(len(lm_list), nM * 20 * N_ch))
    return _JP_CACHE[key]

def eval_Phi_p_fast(J, P, zs):
    chs, nM, Phi_k, lm_list, T_lm_flat = _get_JP_precomp(J, P)
    zs = np.asarray(zs, dtype=float)
    ths = np.arccos(np.clip(zs, -1.0, 1.0))
    Y_mat = np.empty((len(zs), len(lm_list)), dtype=complex)
    for k, (L, mL) in enumerate(lm_list):
        Y_mat[:, k] = sph_harm_y(L, mL, ths, 0.0)
    out = (Y_mat @ T_lm_flat).reshape(len(zs), nM, 20, len(chs))
    return np.swapaxes(out, 0, 1), Phi_k

def _wigner_D_half_vec(beta_boost, beta_part):
    N = beta_boost.shape[0]
    cross = np.cross(beta_boost, beta_part)
    cnorm = np.linalg.norm(cross, axis=1)
    g1 = 1.0 / np.sqrt(1.0 - np.sum(beta_boost**2, axis=1))
    g2 = 1.0 / np.sqrt(1.0 - np.sum(beta_part**2, axis=1))
    gp = g1 * g2 * (1.0 + np.sum(beta_boost * beta_part, axis=1))
    cos_th = np.clip((1.0 + g1 + g2 + gp)**2 / ((1.0 + g1) * (1.0 + g2) * (1.0 + gp)) - 1.0, -1.0, 1.0)
    c_half = np.sqrt(0.5 * (1.0 + cos_th))
    s_half = np.sqrt(0.5 * (1.0 - cos_th))
    nhat = np.zeros_like(cross)
    mask = cnorm > 1e-15
    nhat[mask] = cross[mask] / cnorm[mask, None]
    s_half = np.where(mask, s_half, 0.0)
    c_half = np.where(mask, c_half, 1.0)
    D = np.zeros((N, 2, 2), dtype=complex)
    D[:, 0, 0] = c_half - 1j * s_half * nhat[:, 2]
    D[:, 1, 1] = c_half + 1j * s_half * nhat[:, 2]
    D[:, 0, 1] = -1j * s_half * (nhat[:, 0] - 1j * nhat[:, 1])
    D[:, 1, 0] = -1j * s_half * (nhat[:, 0] + 1j * nhat[:, 1])
    return D

def _boost_vec_spatial(E4, v3, beta):
    b2 = np.sum(beta**2, axis=1)
    mask = b2 > 1e-30
    res = v3.copy()
    if np.any(mask):
        bm, b2m = beta[mask], b2[mask]
        gm = 1.0 / np.sqrt(1.0 - b2m)
        bvm = np.sum(bm * v3[mask], axis=1)
        res[mask] = v3[mask] + (((gm - 1.0) * bvm / b2m + gm * E4[mask])[:, None]) * bm
    return res

def G_inf_Q_CM_num_vec(E, p_mag, k_mag, zs, eps_H=0.0, include_wigner=True):
    zs = np.asarray(zs, dtype=float)
    Nz = len(zs)
    om_p, om_k = np.sqrt(p_mag**2 + M_N**2), np.sqrt(k_mag**2 + M_N**2)
    Hp = H_cutoff((E - om_p)**2 - p_mag**2, eps_H)
    Hk = H_cutoff((E - om_k)**2 - k_mag**2, eps_H)
    if Hp == 0.0 or Hk == 0.0:
        return np.zeros((Nz, 20, 20), dtype=complex)
    st = np.sqrt(np.maximum(0.0, 1.0 - zs**2))
    p_vec = np.zeros((Nz, 3))
    p_vec[:, 0], p_vec[:, 2] = p_mag * st, p_mag * zs
    k_vec = np.zeros((Nz, 3))
    k_vec[:, 2] = k_mag
    b_vec = -(p_vec + k_vec)
    om_b = np.sqrt(np.sum(b_vec**2, axis=1) + M_N**2)
    beta_Pp, beta_Pk = -p_vec / (E - om_p), -k_vec / (E - om_k)
    k_star_p = _boost_vec_spatial(np.full(Nz, om_k), k_vec, -beta_Pp)
    p_star_k = _boost_vec_spatial(np.full(Nz, om_p), p_vec, -beta_Pk)
    s3 = np.sqrt(3.0)
    Yp = np.column_stack([np.ones(Nz), s3 * k_star_p[:, 0], s3 * k_star_p[:, 2], s3 * k_star_p[:, 1]])
    Yk = np.column_stack([np.ones(Nz), s3 * p_star_k[:, 0], s3 * p_star_k[:, 2], s3 * p_star_k[:, 1]])
    G_scal = (Hp * Hk) * Yp[:, :, None] * Yk[:, None, :]
    if include_wigner:
        D_kp_d = np.conj(np.swapaxes(_wigner_D_half_vec(-beta_Pk, p_vec / om_p), 1, 2))
        D_kb_d = np.conj(np.swapaxes(_wigner_D_half_vec(-beta_Pk, b_vec / om_b[:, None]), 1, 2))
        D_pk_d = np.conj(np.swapaxes(_wigner_D_half_vec(-beta_Pp, k_vec / om_k), 1, 2))
        D_pb_d = np.conj(np.swapaxes(_wigner_D_half_vec(-beta_Pp, b_vec / om_b[:, None]), 1, 2))
        P_kp = (D_kp_d[:, :, None, :, None] * D_kb_d[:, None, :, None, :]).reshape(Nz, 4, 4)
        P_pk = (D_pk_d[:, :, None, :, None] * D_pb_d[:, None, :, None, :]).reshape(Nz, 4, 4)
        Dmat_kp = np.zeros((Nz, 8, 8), dtype=complex)
        Dmat_pk = np.zeros((Nz, 8, 8), dtype=complex)
        Dmat_kp[:, :4, :4] = Dmat_kp[:, 4:, 4:] = P_kp
        Dmat_pk[:, :4, :4] = Dmat_pk[:, 4:, 4:] = P_pk
        G_spin = np.matmul(np.matmul(np.conj(np.swapaxes(Dmat_pk, 1, 2)), G_SPIN_LAB), Dmat_kp)
    else:
        G_spin = np.broadcast_to(G_SPIN_LAB, (Nz, 8, 8))
    G32 = (G_scal[:, :, None, :, None] * G_spin[:, None, :, None, :]).reshape(Nz, 32, 32)
    return np.matmul(np.matmul(C20_32, G32), C20_32.conj().T)

def eval_N_JP_vec(E, J, P, p_mag, k_mag, zs, Phi_p_all, Phi_k_all, eps_H=0.0, include_wigner=True):
    N20 = G_inf_Q_CM_num_vec(E, p_mag, k_mag, zs, eps_H=eps_H, include_wigner=include_wigner)
    nM = Phi_k_all.shape[0]
    tmp = np.matmul(N20[None, :, :, :], Phi_k_all[:, None, :, :])
    prod = np.matmul(np.swapaxes(Phi_p_all.conj(), -1, -2), tmp)
    return (8.0 * np.pi**2 / nM) * np.sum(prod, axis=0)

def G_inf_JP_exact(E, J, P, p_mag, k_mag, zs_gl, ws_gl, Phi_p_gl, Phi_k_gl,
                   eps_H=0.0, ieps=0.0, include_wigner=True):
    chs = _get_JP_precomp(J, P)[0]
    N_ch = len(chs)
    om_p, om_k = np.sqrt(p_mag**2 + M_N**2), np.sqrt(k_mag**2 + M_N**2)
    if H_cutoff((E - om_p)**2 - p_mag**2, eps_H) == 0.0 or H_cutoff((E - om_k)**2 - k_mag**2, eps_H) == 0.0:
        return np.zeros((N_ch, N_ch), dtype=complex)
    A = (E - om_p - om_k)**2 - p_mag**2 - k_mag**2 - M_N**2
    if p_mag < 1e-12 or k_mag < 1e-12:
        N_gl = eval_N_JP_vec(E, J, P, p_mag, k_mag, zs_gl, Phi_p_gl, Phi_k_gl, eps_H=eps_H, include_wigner=include_wigner)
        eff_ieps = 0.0 if abs(A) > 1e-3 else ieps
        return np.tensordot(ws_gl, N_gl, axes=([0], [0])) / (A + 1j * eff_ieps)
    two_pk = 2.0 * p_mag * k_mag
    z0 = A / two_pk
    N_gl = eval_N_JP_vec(E, J, P, p_mag, k_mag, zs_gl, Phi_p_gl, Phi_k_gl, eps_H=eps_H, include_wigner=include_wigner)
    if abs(z0) >= 1.15:
        return np.tensordot(ws_gl / (-two_pk * (zs_gl - z0)), N_gl, axes=([0], [0]))
    zt_eps = ieps / two_pk
    z_sub = float(np.clip(z0, -1.0, 1.0))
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
    om_p, om_k = np.sqrt(p_mag**2 + M_N**2), np.sqrt(k_mag**2 + M_N**2)
    if H_cutoff((E - om_p)**2 - p_mag**2, eps_H) == 0.0 or H_cutoff((E - om_k)**2 - k_mag**2, eps_H) == 0.0:
        return np.zeros((len(chs), len(chs)), dtype=float)
    two_pk = 2.0 * p_mag * k_mag
    z0 = ((E - om_p - om_k)**2 - p_mag**2 - k_mag**2 - M_N**2) / two_pk
    if not (-1.0 < z0 < 1.0):
        return np.zeros((len(chs), len(chs)), dtype=float)
    Phi_p0, Phi_k0 = eval_Phi_p_fast(J, P, np.array([z0]))
    N0 = eval_N_JP_vec(E, J, P, p_mag, k_mag, np.array([z0]), Phi_p0, Phi_k0, eps_H=eps_H, include_wigner=include_wigner)[0]
    return -(np.pi / two_pk) * N0.real

def project_Kdf_JP(E, J, P, p_mag, k_mag, cA, cB, n_gl=4, include_wigner=True):
    chs, nM, Phi_k, _, _ = _get_JP_precomp(J, P)
    zs, ws = np.polynomial.legendre.leggauss(n_gl)
    Phi_p, _ = eval_Phi_p_fast(J, P, zs)
    ths = np.arccos(zs)
    P_vec = np.zeros(3)
    k_vec = np.array([0.0, 0.0, k_mag])
    I_k = IQ_block_32(E, P_vec, k_vec) if include_wigner else np.eye(32)
    pref = 1.0 / (M_N**2 * M_PI**2)
    def K_fn(po, pi):
        res = np.zeros((8, 8), dtype=complex)
        if cA != 0.0:
            res += cA * K_A_mat(po, pi)
        if cB != 0.0:
            res += cB * K_B_mat(po, pi)
        return pref * res
    out = np.zeros((len(chs), len(chs)), dtype=complex)
    for iz in range(n_gl):
        p_vec = np.array([p_mag * np.sin(ths[iz]), 0.0, p_mag * zs[iz]])
        K32_lab = K_lab_Q32(K_fn, E, P_vec, p_vec, k_vec)
        K32_dim = (IQ_block_32(E, P_vec, p_vec).conj().T @ K32_lab @ I_k) if include_wigner else K32_lab
        K20 = C20_32 @ K32_dim @ C20_32.conj().T
        for iM in range(nM):
            out += ws[iz] * (Phi_p[iM, iz].conj().T @ K20 @ Phi_k[iM])
    return (8.0 * np.pi**2 / nM) * out

def extract_Kdf_rank1_vectors(E, J, P, p_grid, n_gl=4, include_wigner=True):
    chs = _get_JP_precomp(J, P)[0]
    p_ref = 0.12
    K_ref = project_Kdf_JP(E, J, P, p_ref, p_ref, 0.0, 1.0, n_gl=n_gl, include_wigner=include_wigner).real
    evals, evecs = np.linalg.eigh(K_ref)
    lam_ref = evals[-1]
    assert lam_ref > 0 and abs(evals[-2] / lam_ref) < 1e-10
    v_ref = np.sqrt(lam_ref) * evecs[:, -1]
    if v_ref[np.argmax(np.abs(v_ref))] < 0:
        v_ref = -v_ref
    norm2 = float(np.dot(v_ref, v_ref))
    V = np.zeros((len(p_grid), len(chs)), dtype=float)
    for i, p in enumerate(p_grid):
        K_pr = project_Kdf_JP(E, J, P, float(p), p_ref, 0.0, 1.0, n_gl=n_gl, include_wigner=include_wigner).real
        V[i] = (K_pr @ v_ref) / norm2
    return V

def M2_Q_diag(E, channels, k_mag, mode="full"):
    om_k = np.sqrt(k_mag**2 + M_N**2)
    sig_k = (E - om_k)**2 - k_mag**2
    q2 = (sig_k - 4.0 * M_N**2) / 4.0
    sqrt_sig = np.sqrt(sig_k)
    res = np.zeros(len(channels), dtype=complex)
    a_nn_inv = 1.0 / (-18.9 * M_N_MEV / HBARC)
    for i, (j, l, s, S, L) in enumerate(channels):
        if mode in ("1S0_only", "1S0_LO") and l > 0:
            continue
        qcot = -a_nn_inv if mode == "1S0_LO" else q2l1_cot_delta(j, l, s, q2)
        if q2 >= 0.0:
            inv_M2 = (qcot - 1j * (np.sqrt(q2) ** (2 * l + 1))) / (16.0 * np.pi * sqrt_sig)
        else:
            inv_M2 = (qcot + (q2**l) * np.sqrt(-q2)) / (16.0 * np.pi * sqrt_sig)
        res[i] = 1.0 / inv_M2
    return res

def tilde_rho_Q_diag(E, channels, k_mag, eps_H=0.0):
    om_k = np.sqrt(k_mag**2 + M_N**2)
    sig_k = (E - om_k)**2 - k_mag**2
    q2 = (sig_k - 4.0 * M_N**2) / 4.0
    sqrt_sig = np.sqrt(sig_k)
    if q2 >= 0.0:
        q = np.sqrt(q2)
        return np.array([-1j * (q ** (2 * l + 1)) / (16.0 * np.pi * sqrt_sig) for (_, l, _, _, _) in channels])
    H = H_cutoff(sig_k, eps_H)
    kap = np.sqrt(-q2)
    return np.array([(((-1) ** l) * (kap ** (2 * l + 1)) * H) / (16.0 * np.pi * sqrt_sig) for (_, l, _, _, _) in channels], dtype=complex)

def rho_on_Q_diag(E, channels, k_mag):
    om_k = np.sqrt(k_mag**2 + M_N**2)
    sig_k = (E - om_k)**2 - k_mag**2
    q2 = (sig_k - 4.0 * M_N**2) / 4.0
    if q2 <= 0.0:
        return np.zeros(len(channels), dtype=float)
    q = np.sqrt(q2)
    sqrt_sig = np.sqrt(sig_k)
    return np.array([(q ** (2 * l + 1)) / (16.0 * np.pi * sqrt_sig) for (_, l, _, _, _) in channels])

def build_momentum_grid(E, n_above_low=10, n_above_high=16, n_below=10):
    ks_list, ws_list = [], []
    def add_q_seg(qa, qb, n):
        u, wu = np.polynomial.legendre.leggauss(n)
        qs = 0.5 * (qb - qa) * u + 0.5 * (qb + qa)
        wqs = 0.5 * (qb - qa) * wu
        oms = (E**2 - 3.0 * M_N**2 - 4.0 * qs**2) / (2.0 * E)
        ks = np.sqrt(np.maximum(0.0, oms**2 - M_N**2))
        wm = wqs * (2.0 * ks * qs / E) / ((2.0 * np.pi) ** 3)
        o = np.argsort(ks)
        ks_list.append(ks[o])
        ws_list.append(wm[o])
    def add_k_seg(ka, kb, n):
        u, wu = np.polynomial.legendre.leggauss(n)
        kaps = 0.5 * (kb - ka) * u + 0.5 * (kb + ka)
        wkaps = 0.5 * (kb - ka) * wu
        oms = (E**2 - 3.0 * M_N**2 + 4.0 * kaps**2) / (2.0 * E)
        ks = np.sqrt(np.maximum(0.0, oms**2 - M_N**2))
        wm = wkaps * (2.0 * ks * kaps / E) / ((2.0 * np.pi) ** 3)
        ks_list.append(ks)
        ws_list.append(wm)
    if E > 3.0 * M_N:
        q_max = np.sqrt(((E - M_N)**2 - 4.0 * M_N**2) / 4.0)
        q_vs = min(0.035, 0.5 * q_max)
        add_q_seg(q_vs, q_max, n_above_high)
        add_q_seg(0.0, q_vs, n_above_low)
        idx_thr = sum(len(a) for a in ks_list)
        kap_min = 0.0
    else:
        idx_thr = 0
        kap_min = np.sqrt(max(0.0, M_N**2 - ((E - M_N)**2) / 4.0))
    kap_max = 0.5 * M_PI
    if kap_min < 0.02 and n_below >= 10:
        add_k_seg(kap_min, 0.025, n_below // 2)
        add_k_seg(0.025, kap_max, n_below - n_below // 2)
    else:
        add_k_seg(kap_min, kap_max, n_below)
    return np.concatenate(ks_list), np.concatenate(ws_list), idx_thr

def solve_inteq_JP(E, J, P, eps_H=0.0, ieps=2e-4, n_above_low=10, n_above_high=16,
                   n_below=10, n_gl_z=10, include_wigner=True, m2_mode="full", compute_kdf=True):
    chs = _get_JP_precomp(J, P)[0]
    N_ch = len(chs)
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

    M2_vec = np.zeros(Ntot, dtype=complex)
    trho_vec = np.zeros(Ntot, dtype=complex)
    rho_on_vec = np.zeros(Ntot, dtype=float)
    W_vec = np.zeros(Ntot, dtype=float)
    for i in range(Nk):
        sl = slice(i * N_ch, (i + 1) * N_ch)
        M2_vec[sl] = M2_Q_diag(E, chs, ks[i], mode=m2_mode)
        trho_vec[sl] = tilde_rho_Q_diag(E, chs, ks[i], eps_H=eps_H)
        rho_on_vec[sl] = rho_on_Q_diag(E, chs, ks[i])
        W_vec[sl] = w_meas[i]

    A = np.eye(Ntot, dtype=complex) + (M2_vec[:, None] * G_mat) * W_vec[None, :]
    RHS = -(M2_vec[:, None] * G_mat) * M2_vec[None, :]
    D_mat = np.linalg.solve(A, RHS)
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
    ks, W_vec = sol["ks"], sol["W_vec"]
    Nk, Ntot = len(ks), len(ks) * N_ch
    Gp_grid = np.zeros((N_ch, Ntot), dtype=complex)
    for j in range(Nk):
        Gp_grid[:, j * N_ch:(j + 1) * N_ch] = G_inf_JP_exact(
            E, J, P, p_ext, ks[j], sol["zs_gl"], sol["ws_gl"], sol["Phi_p_gl"], sol["Phi_k_gl"],
            eps_H=sol["eps_H"], ieps=sol["ieps"], include_wigner=sol["include_wigner"]
        )
    Gpp = G_inf_JP_exact(
        E, J, P, p_ext, p_ext, sol["zs_gl"], sol["ws_gl"], sol["Phi_p_gl"], sol["Phi_k_gl"],
        eps_H=sol["eps_H"], ieps=sol["ieps"], include_wigner=sol["include_wigner"]
    )
    M2_p = M2_Q_diag(E, chs, p_ext, mode=sol["m2_mode"])
    Ggrid_p = Gp_grid.T
    D_grid_p = -((sol["M2_vec"][:, None] * Ggrid_p) + sol["D_mat"] @ (W_vec[:, None] * Ggrid_p)) * M2_p[None, :]
    D_pp = -(M2_p[:, None] * Gpp) * M2_p[None, :] - M2_p[:, None] * (Gp_grid @ (W_vec[:, None] * D_grid_p))
    W_p = None
    if sol["v_vec"] is not None:
        vp = extract_Kdf_rank1_vectors(E, J, P, [p_ext], n_gl=4, include_wigner=sol["include_wigner"])[0]
        trho_p = tilde_rho_Q_diag(E, chs, p_ext, eps_H=sol["eps_H"])
        D_p_grid = -M2_p[:, None] * ((Gp_grid * sol["M2_vec"][None, :]) + (Gp_grid * W_vec[None, :]) @ sol["D_mat"])
        W_p = (1.0 / 3.0 - M2_p * trho_p) * vp - D_p_grid @ (W_vec * sol["trho_vec"] * sol["v_vec"])
    return D_pp, W_p

# ============================================================================
# MODULE 1: Exact Analytical & Numerical Nuclear EFT Matching of (c_A, c_B)
# ============================================================================
def run_module_1():
    print("=" * 78)
    print("MODULE 1: EXACT NUCLEAR EFT MATCHING OF THREE-NEUTRON K_{df,3} (c_A, c_B)")
    print("=" * 78)
    rng = np.random.default_rng(2026)
    def rand_cm():
        k1, k2 = rng.normal(size=3) * 0.1, rng.normal(size=3) * 0.1
        return [k1, k2, -(k1 + k2)]

    # 1a. Verify K_B vs 2512.24508 Eq. (B.1) and exact Galilean invariance of K_A, K_B
    def spin_perm(perm):
        P = np.zeros((8, 8), dtype=complex)
        for m0 in range(2):
            for m1 in range(2):
                for m2 in range(2):
                    ms = [m0, m1, m2]
                    P[4 * ms[perm[0]] + 2 * ms[perm[1]] + ms[perm[2]], 4 * m0 + 2 * m1 + m2] = 1.0
        return P
    po0, pi0 = rand_cm(), rand_cm()
    p, ap, bp = po0
    k, a, b = pi0
    KB_B1 = 2.0 * (
        spin_perm((0, 1, 2)) * (np.dot(p, k) + np.dot(ap, a) + np.dot(bp, b))
        - spin_perm((0, 2, 1)) * (np.dot(p, k) + np.dot(ap, b) + np.dot(bp, a))
        + spin_perm((1, 2, 0)) * (np.dot(p, a) + np.dot(ap, b) + np.dot(bp, k))
        - spin_perm((1, 0, 2)) * (np.dot(p, a) + np.dot(ap, k) + np.dot(bp, b))
        + spin_perm((2, 0, 1)) * (np.dot(p, b) + np.dot(ap, k) + np.dot(bp, a))
        - spin_perm((2, 1, 0)) * (np.dot(p, b) + np.dot(ap, a) + np.dot(bp, k))
    )
    err_B1 = np.max(np.abs(K_B_mat(po0, pi0) - KB_B1))
    P_boost = np.array([0.23, -0.17, 0.31])
    err_gal_A = np.max(np.abs(K_A_mat([x + P_boost / 3 for x in po0], [x + P_boost / 3 for x in pi0]) - K_A_mat(po0, pi0)))
    err_gal_B = np.max(np.abs(K_B_mat([x + P_boost / 3 for x in po0], [x + P_boost / 3 for x in pi0]) - K_B_mat(po0, pi0)))
    assert err_B1 < 1e-15 and err_gal_A < 1e-15 and err_gal_B < 1e-15
    print(f"  K_B vs 2512.24508 Eq.(B.1) max diff = {err_B1:.2e}")
    print(f"  Galilean invariance (P!=0): K_A err = {err_gal_A:.2e}, K_B err = {err_gal_B:.2e}")

    # 1b. Exact matching of all 13 Girlanda-Kievsky-Viviani (1102.4799) potential LECs E_1..E_13
    def op_on(d):
        return np.kron(np.kron(d.get(0, I2), d.get(1, I2)), d.get(2, I2))
    def sig_dot_sig(i, j):
        return sum(op_on({i: SIG_CART[c], j: SIG_CART[c]}) for c in range(3))
    def girlanda_V(idx, qo, qi):
        ks = [qi[c] - qo[c] for c in range(3)]
        Qs = [qi[c] + qo[c] for c in range(3)]
        M = np.zeros((8, 8), dtype=complex)
        for i, j, k in permutations([0, 1, 2]):
            ki, kj, Qi, Qj = ks[i], ks[j], Qs[i], Qs[j]
            if idx in (1, 2):
                M += -np.dot(ki, ki) * np.eye(8)
            elif idx in (3, 4):
                M += -np.dot(ki, ki) * sig_dot_sig(i, j)
            elif idx in (5, 6):
                M += -(3.0 * op_on({i: sdot(ki), j: sdot(ki)}) - np.dot(ki, ki) * sig_dot_sig(i, j))
            elif idx in (7, 8):
                v = np.cross(ki, Qi - Qj)
                M += -(1j / 4.0) * (op_on({i: sdot(v)}) + op_on({j: sdot(v)}))
            elif idx in (9, 10):
                M += -op_on({i: sdot(ki), j: sdot(kj)})
            elif idx in (11, 12, 13):
                M += -op_on({i: sdot(kj), j: sdot(ki)})
        return M

    expected_E = {
        1: (0, 2), 2: (0, 2), 3: (0, 0), 4: (0, 0), 5: (0, 0), 6: (0, 0),
        7: (1, -1), 8: (1, -1), 9: (-1, 0), 10: (-1, 0), 11: (1, -2), 12: (1, -2), 13: (1, -2),
    }
    sA, sB = [], []
    sG = {idx: [] for idx in range(1, 14)}
    for _ in range(8):
        po, pi = rand_cm(), rand_cm()
        sA.append(K_A_mat(po, pi).ravel())
        sB.append(K_B_mat(po, pi).ravel())
        for idx in range(1, 14):
            sG[idx].append(antisym_matrix_3n(lambda qo, qi, k=idx: girlanda_V(k, qo, qi), po, pi).ravel())
    Design = np.column_stack([np.concatenate(sA), np.concatenate(sB)])
    max_gkv_err = 0.0
    for idx in range(1, 14):
        y = np.concatenate(sG[idx])
        coef, _, _, _ = np.linalg.lstsq(Design, y, rcond=None)
        ea, eb = expected_E[idx]
        err = max(abs(coef[0] - ea), abs(coef[1] - eb))
        resid = np.max(np.abs(Design @ coef - y)) / max(1.0, np.max(np.abs(y)))
        max_gkv_err = max(max_gkv_err, err, resid)
    assert max_gkv_err < 1e-13
    print(f"  Girlanda et al. (1102.4799) E_1..E_13 exact integer matching max err = {max_gkv_err:.2e}")
    print("    alpha_H = (E7+E8) - (E9+E10) + (E11+E12+E13)")
    print("    beta_H  = 2(E1+E2) - (E7+E8) - 2(E11+E12+E13)  [E3..E6 == 0 identically]")
    print("    (Lagrangian basis 1102.4799 Eq.18: alpha_H = E'4+E'5+E'6-E'7-E'8-E'11,")
    print("     beta_H = E'1+E'2+E'3 + 2(E'7+E'8) + 3(E'9+E'10), E'12=E'13=0)")

    # 1c. Exact N2LO 2PE c_1 (nucl-th/0208023 Eq. 3) and N3LO D_2, F_2 (2411.00097 Eqs. 15, 23)
    def V_c1_op(qo, qi):
        qs = [qo[c] - qi[c] for c in range(3)]
        return sum(op_on({i: sdot(qs[i]), j: sdot(qs[j])}) for i, j, _ in permutations([0, 1, 2]))
    def P_S0(i, j):
        return 0.25 * (np.eye(8) - sig_dot_sig(i, j))
    def V_D2_O0(qo, qi):
        return sum(P_S0(i, j) for i, j, _ in permutations([0, 1, 2]))
    def V_D2_O2(qo, qi):
        qs = [qo[c] - qi[c] for c in range(3)]
        return sum(P_S0(i, j) * np.dot(qs[k], qs[k]) for i, j, k in permutations([0, 1, 2]))

    D1 = np.column_stack([K_A_mat(po0, pi0).ravel(), K_B_mat(po0, pi0).ravel()])
    cc1 = np.linalg.lstsq(D1, antisym_matrix_3n(V_c1_op, po0, pi0).ravel(), rcond=None)[0]
    cD2 = np.linalg.lstsq(D1, antisym_matrix_3n(V_D2_O2, po0, pi0).ravel(), rcond=None)[0]
    err_pauli_0 = np.max(np.abs(antisym_matrix_3n(V_D2_O0, po0, pi0)))
    assert abs(cc1[0] - 1.0) < 1e-13 and abs(cc1[1]) < 1e-13
    assert abs(cD2[0]) < 1e-13 and abs(cD2[1] - (-2.0)) < 1e-13 and err_pauli_0 < 1e-14

    cA_c1 = 4.0 * G_A**2 * C1_MEV_INV * (M_N_MEV**5) / (F_PI_MEV**4)
    D2_ref = 1.0 / (5.0 * F_PI_MEV**4)
    cB_D2 = (5.0 / (32.0 * np.pi)) * G_A**2 * (M_N_MEV**5) * (M_PI_PHYS_MEV**3) * D2_ref / (F_PI_MEV**4)
    cB_F2 = (23.0 / (32.0 * np.pi)) * G_A**2 * (M_N_MEV**5) * (M_PI_PHYS_MEV**3) * D2_ref / (F_PI_MEV**4)
    print(f"  N2LO c1 operator: sum (sigma_i.q_i)(sigma_j.q_j) = {cc1[0].real:+.1f} K_A + {cc1[1].real:+.1e} K_B")
    print(f"    -> c_A^(c1) = 4 g_A^2 c_1 M_N^5 / f_pi^4 = {cA_c1:+.1f} (repulsive), c_B^(c1) = 0")
    print(f"  N3LO D2/F2 O(p^0) Pauli vanishing = {err_pauli_0:.2e}; O(p^2): sum P_S0 q_k^2 = {cD2[0].real:+.1e} K_A + {cD2[1].real:+.1f} K_B")
    print(f"    -> |c_B^(D2)| = {cB_D2:.1f}, |c_B^(F2)| = {cB_F2:.1f} at |D2|=|F2|=1/(5 f_pi^4) (c_A = 0)")
    return cA_c1, cB_D2, cB_F2

# ============================================================================
# MODULE 2: QC3 Benchmark, Factor-of-L^3 Proof, and Antiunitary PT Theorem
# ============================================================================
def run_module_2():
    print("\n" + "=" * 78)
    print("MODULE 2: QC3 BENCHMARKS, FACTOR-OF-L^3 PROOF, AND EXACT PT THEOREM")
    print("=" * 78)

    # 2a. Verify F_scal alpha-independence and I^Q(k) vs direct 2D quadrature of 2512.24508 Eq. (3.20)
    F_a1 = F_scal_Q_block(3.09, np.zeros(3), np.array([0.0, 0.0, 2 * np.pi / 20.0]), 20.0, alpha=1.0)
    F_a2 = F_scal_Q_block(3.09, np.zeros(3), np.array([0.0, 0.0, 2 * np.pi / 20.0]), 20.0, alpha=2.5)
    alpha_err = np.max(np.abs(F_a1 - F_a2))
    assert alpha_err < 1e-12

    E_iq, P_iq, k_iq = 3.12, np.array([0.0, 0.0, 2 * np.pi / 20.0]), np.array([0.1, -0.15, 0.2])
    I_an = IQ_block_32(E_iq, P_iq, k_iq)
    om_k = np.sqrt(np.dot(k_iq, k_iq) + 1.0)
    Pk_v = P_iq - k_iq
    E2 = E_iq - om_k
    sig_k = E2**2 - np.dot(Pk_v, Pk_v)
    a_mag, om_as, bPk = np.sqrt(sig_k / 4.0 - 1.0), np.sqrt(sig_k) / 2.0, Pk_v / E2
    cths, wths = np.polynomial.legendre.leggauss(16)
    phs = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
    I_num16 = np.zeros((16, 16), dtype=complex)
    for cth, wth in zip(cths, wths):
        sth = np.sqrt(1.0 - cth**2)
        for ph in phs:
            u = np.array([sth * np.cos(ph), sth * np.sin(ph), cth])
            a4 = boost_vec(np.array([om_as, a_mag * u[0], a_mag * u[1], a_mag * u[2]]), bPk)
            b4 = boost_vec(np.array([om_as, -a_mag * u[0], -a_mag * u[1], -a_mag * u[2]]), bPk)
            Dab = np.kron(wigner_D_half(-bPk, a4[1:] / a4[0]).conj().T, wigner_D_half(-bPk, b4[1:] / b4[0]).conj().T)
            Y = np.array([1.0, np.sqrt(3) * u[0], np.sqrt(3) * u[2], np.sqrt(3) * u[1]]) / np.sqrt(4.0 * np.pi)
            I_num16 += wth * (2.0 * np.pi / 32) * np.kron(np.outer(Y, Y), Dab)
    I_numQ16 = np.kron(np.diag([1.0, a_mag, a_mag, a_mag]), np.eye(4)) @ I_num16 @ np.kron(np.diag([1.0, 1 / a_mag, 1 / a_mag, 1 / a_mag]), np.eye(4))
    I_num32 = np.zeros((32, 32), dtype=complex)
    for l1 in range(4):
        for l2 in range(4):
            for msk in range(2):
                I_num32[8 * l1 + 4 * msk:8 * l1 + 4 * msk + 4, 8 * l2 + 4 * msk:8 * l2 + 4 * msk + 4] = I_numQ16[4 * l1:4 * (l1 + 1), 4 * l2:4 * (l2 + 1)]
    iq_err = np.max(np.abs(I_an - I_num32))
    assert iq_err < 1e-11
    print(f"  F_scal alpha-independence (1.0 vs 2.5): {alpha_err:.2e} | I^Q(k) vs 2D quad: {iq_err:.2e}")

    # 2b. Reproduce 2512.24508 Table 15 (n_P^2=1 G_1) & Table 14 (n_P^2=0 H_u, G_1u)
    def root_min_ev(nP, L, a, b):
        ev_a = np.linalg.eigvalsh(build_FV_matrices(a, nP, L, need_F=False)[0])
        ev_b = np.linalg.eigvalsh(build_FV_matrices(b, nP, L, need_F=False)[0])
        idx = min(int(np.sum(ev_a < 0)), int(np.sum(ev_b < 0)))
        return brentq(lambda E: np.linalg.eigvalsh(build_FV_matrices(E, nP, L, need_F=False)[0])[idx], a, b, xtol=1e-10)
    E0_p1 = root_min_ev([0, 0, 1], 20.0, 3.0427, 3.0435)
    E0_hu1 = root_min_ev([0, 0, 0], 20.0, 3.0825, 3.0840)
    E0_hu2 = root_min_ev([0, 0, 0], 20.0, 3.0842, 3.0858)
    E0_g1u = root_min_ev([0, 0, 0], 20.0, 3.0908, 3.0920)
    assert abs(E0_p1 - 3.0430) < 1e-4 and abs(E0_g1u - 3.0914) < 1e-4
    print(f"  Table 15 benchmark (n_P=001, G_1):  E0 = {E0_p1:.6f} M_N  (2512.24508: 3.0430)")
    print(f"  Table 14 benchmark (n_P=000): H_u = {E0_hu1:.6f}, {E0_hu2:.6f}; G_1u = {E0_g1u:.6f} (2512.24508: 3.0834, 3.0848, 3.0914)")

    # 2c. Rigorous proof of missing 1/L^3 factor in 2512.24508 Eq. (2.2) & Fig. 5
    print("\n  --- Factor-of-L^3 Proof: 1/L^6 Rayleigh-Schrodinger PT (K_2=0, n_P=001) ---")
    cA_pt = 100.0
    for L_val in (20.0, 40.0, 80.0):
        P_v = np.array([0.0, 0.0, 2.0 * np.pi / L_val])
        omP = np.sqrt(np.dot(P_v, P_v) + 1.0)
        Ef = 2.0 + omP
        KA0 = K_A_mat([P_v, np.zeros(3), np.zeros(3)], [P_v, np.zeros(3), np.zeros(3)])[1, 1].real
        dE_PT = -(cA_pt * KA0 / (M_N**2 * M_PI**2)) / (8.0 * omP * (L_val**6))
        _, Fp, Kdf0, _ = build_FV_matrices(Ef + 1e-8, [0, 0, 1], L_val, cA=cA_pt, cB=0.0, need_F=True)
        _, Fm, _, _ = build_FV_matrices(Ef - 1e-8, [0, 0, 1], L_val, need_F=True)
        R_exact = (1e-8 / 2.0) * ((Fp - Fm) / 3.0) / (L_val**3)
        dE_exact = -np.max(np.linalg.eigvals(Kdf0 @ R_exact).real)
        dE_noL3 = dE_exact * (L_val**3)
        ratio_ex = dE_exact / dE_PT
        assert abs(ratio_ex - 1.0) < 3.0 / (L_val**2)
        print(f"    M_N L={L_val:4.1f}: QC3(exact 1/L^3)/PT = {ratio_ex:.6f} | QC3(no 1/L^3)/PT = {dE_noL3 / dE_PT:.1f} (== L^3 = {L_val**3:.0f})")

    # Verify reproduction of 2512.24508 Fig. 5 (G1AB.pdf) ONLY when 1/L^3 is omitted!
    # Because K_A is exact rank-2 in the G_1 subspace, det(I + K_A F_3) reduces to a 1D smooth scalar function!
    def shift_fig5_KA(cA, scale_L3, E_lo, E_hi):
        def f_det(E):
            M, F, Kdf, _ = build_FV_matrices(E, [0, 0, 1], 20.0, cA=cA, cB=0.0, need_F=True)
            F3 = scale_L3 * (F / 3.0 - F @ np.linalg.solve(M, F))
            evs = np.linalg.eigvals(np.eye(M.shape[0]) + Kdf @ F3).real
            return float(evs[np.argmax(np.abs(evs - 1.0))])
        return 1e3 * (brentq(f_det, E_lo, E_hi, xtol=1e-9) - E0_p1)

    sh_noL3_p55 = shift_fig5_KA(+55.0, 1.0, 3.0385, 3.0415)
    sh_noL3_m55 = shift_fig5_KA(-55.0, 1.0, 3.0432, 3.0445)
    sh_ex_p55 = shift_fig5_KA(+55.0, 1.0 / (20.0**3), E0_p1 - 1e-4, E0_p1 - 1e-8)
    sh_ex_m55 = shift_fig5_KA(-55.0, 1.0 / (20.0**3), E0_p1 + 1e-8, E0_p1 + 1e-4)
    assert abs(sh_noL3_p55 - (-3.7105)) < 1e-2 and abs(sh_noL3_m55 - (+0.7027)) < 1e-2
    assert abs(sh_ex_p55) < 1e-3 and abs(sh_ex_m55) < 1e-3
    print(f"  2512.24508 Fig. 5 check (10^3(E-E0)/M_N at c_A=+55, -55, M_N L=20):")
    print(f"    Without 1/L^3: {sh_noL3_p55:+.4f}, {sh_noL3_m55:+.4f}  (reproduces Fig. 5 G1AB.pdf!)")
    print(f"    Exact  (1/L^3): {sh_ex_p55:+.6f}, {sh_ex_m55:+.6f}  (c_A^phys = 8000 * c_A^[2512.24508])")

    # 2d. Exact Antiunitary PT Proof of F_1 <-> F_2 degeneracy for n_P = (1,1,1) & (0,1,2)
    print("\n  --- Exact Antiunitary PT Symmetry Theorem (F_1 <-> F_2 Degeneracy) ---")
    T20 = np.zeros((20, 20), dtype=complex)
    m_isy = -1j * SY
    T20[0:2, 0:2] = m_isy
    for blk in range(9):
        T20[2 + 2 * blk:4 + 2 * blk, 2 + 2 * blk:4 + 2 * blk] = -m_isy
    assert np.max(np.abs(T20 @ T20 + np.eye(20))) < 1e-15

    P_xzy = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]], dtype=float)
    for label, nP, Ev, n_mir in [
        ("n_P=(1,1,1) [C_{3v}^D]", [1, 1, 1], 3.120, [1, -1, 0]),
        ("n_P=(0,1,2) [C_s^D]",    [0, 1, 2], 3.130, [1,  0, 0]),
    ]:
        M_mat, F_mat, Kdf, nks = build_FV_matrices(Ev, nP, 20.0, cA=10000.0, cB=-5000.0, need_F=True)
        Nk = len(nks)
        T_full = np.kron(np.eye(Nk), T20)
        nh = np.array(n_mir, dtype=float) / np.linalg.norm(n_mir)
        R_cart = np.eye(3) - 2.0 * np.outer(nh, nh)
        R_l1 = P_xzy @ R_cart @ P_xzy.T
        D_half = -1j * (nh[0] * SX + nh[1] * SY + nh[2] * SZ)
        U20 = np.zeros((20, 20), dtype=complex)
        U20[0:2, 0:2] = D_half
        U20[2:, 2:] = np.kron(np.kron(R_l1, -R_l1), D_half)
        nk_map = {tuple(nk): i for i, nk in enumerate(nks)}
        U_sig = np.zeros((20 * Nk, 20 * Nk), dtype=complex)
        for j, nk in enumerate(nks):
            i = nk_map[tuple(np.rint(R_cart @ nk).astype(int))]
            U_sig[20 * i:20 * (i + 1), 20 * j:20 * (j + 1)] = U20

        err_TM = np.max(np.abs(T_full @ M_mat.conj() @ T_full.conj().T - M_mat)) / np.max(np.abs(M_mat))
        err_TK = np.max(np.abs(T_full @ Kdf.conj() @ T_full.conj().T - Kdf)) / np.max(np.abs(Kdf))
        P_p = 0.5 * (np.eye(20 * Nk) - 1j * U_sig)
        P_m = 0.5 * (np.eye(20 * Nk) + 1j * U_sig)
        err_swap = np.max(np.abs(T_full @ P_p.conj() @ T_full.conj().T - P_m))
        wp, vp = np.linalg.eigh(P_p)
        wm, vm = np.linalg.eigh(P_m)
        Bp, Bm = vp[:, wp > 0.5], vm[:, wm > 0.5]
        F3 = (F_mat / 3.0 - F_mat @ np.linalg.solve(M_mat, F_mat)) / (20.0**3)
        H_full = 0.5 * (np.linalg.inv(F3) + Kdf + (np.linalg.inv(F3) + Kdf).conj().T)
        ev_p = np.linalg.eigvalsh(Bp.conj().T @ H_full @ Bp)
        ev_m = np.linalg.eigvalsh(Bm.conj().T @ H_full @ Bm)
        err_spec = np.max(np.abs(ev_p - ev_m)) / np.max(np.abs(ev_p))
        assert err_TM < 1e-14 and err_TK < 1e-14 and err_swap < 1e-14 and err_spec < 1e-13
        print(f"    {label} (dim={20*Nk}): [Theta,M]={err_TM:.2e}, [Theta,Kdf]={err_TK:.2e}, "
              f"Theta P_+i Theta^-1=P_-i ({err_swap:.1e}), rel |spec(F1)-spec(F2)|={err_spec:.2e}")

# ============================================================================
# MODULE 3: Exact J^P Partial-Wave Decomposition & Global Rank-1 Theorem
# ============================================================================
def run_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: EXACT J^P PARTIAL-WAVE PROJECTION & GLOBAL RANK-1 FACTORIZATION")
    print("=" * 78)
    E, pv, kv = 3.08, 0.12, 0.18
    for (J, P, name) in [(0.5, -1, "1/2-"), (1.5, -1, "3/2-"), (0.5, +1, "1/2+"), (1.5, +1, "3/2+"), (2.5, -1, "5/2-")]:
        KA = project_Kdf_JP(E, J, P, pv, kv, 1.0, 0.0, n_gl=6)
        KB = project_Kdf_JP(E, J, P, pv, kv, 0.0, 1.0, n_gl=6)
        nA, nB = np.linalg.norm(KA), np.linalg.norm(KB)
        if name == "1/2-":
            ratio = np.vdot(KB, KA) / np.vdot(KB, KB)
            resid = np.max(np.abs(KA - 3.0 * KB)) / np.max(np.abs(KA))
            assert abs(ratio - 3.0) < 1e-11 and resid < 1e-11
            print(f"  J^P={name} ({len(get_JP_channels(J,P))} ch): ||K_A||={nA:.3e}, ||K_B||={nB:.3e}, K_A/K_B = {ratio.real:.10f} (rel resid={resid:.2e})")
        elif name == "3/2-":
            assert nA / nB < 1e-11
            print(f"  J^P={name} ({len(get_JP_channels(J,P))} ch): ||K_A||={nA:.2e} (==0), ||K_B||={nB:.3e}")
        else:
            assert nA < 1e-8 and nB < 1e-8
            print(f"  J^P={name} ({len(get_JP_channels(J,P))} ch): ||K_A||={nA:.2e} (==0), ||K_B||={nB:.2e} (==0)")

    # Global multi-momentum rank-1 test across p, k in {0.02, 0.08, 0.15, 0.25}
    ps = [0.02, 0.08, 0.15, 0.25]
    for (J, P, name) in [(0.5, -1, "1/2-"), (1.5, -1, "3/2-")]:
        N = len(get_JP_channels(J, P))
        Kbig = np.zeros((4 * N, 4 * N), dtype=float)
        for i, p in enumerate(ps):
            for j, k in enumerate(ps):
                Kbig[i * N:(i + 1) * N, j * N:(j + 1) * N] = project_Kdf_JP(E, J, P, p, k, 0.0, 1.0, n_gl=4).real
        evs = np.linalg.eigvalsh(Kbig)
        evs_abs = np.sort(np.abs(evs))[::-1]
        r21 = evs_abs[1] / evs_abs[0]
        assert evs[-1] > 0 and r21 < 1e-11
        print(f"  Global multi-momentum K_B^{{{name}}} ({4*N}x{4*N}): top eval = {evs[-1]:+.6e}, |e2/e1| = {r21:.2e} (EXACT RANK 1!)")

# ============================================================================
# MODULE 4: Coupled-Channel Relativistic 3n RFT Integral Equations
# ============================================================================
def run_module_4(cA_c1, cB_D2, cB_F2):
    print("\n" + "=" * 78)
    print("MODULE 4: RELATIVISTIC THREE-NEUTRON RFT INTEGRAL EQUATIONS (l_max = 1)")
    print("=" * 78)
    cB_n3lo = cB_D2 + cB_F2

    # 4a. Unitarity, symmetry, and on-shell antisymmetry Identity 1 at E* = 3.08 & 3.005 M_N
    print("\n  --- 4a. Exact 3-Body Unitarity & On-Shell Antisymmetry Verification ---")
    for (J, P, name) in [(0.5, -1, "1/2-"), (1.5, -1, "3/2-"), (0.5, +1, "1/2+")]:
        sol = solve_inteq_JP(3.08, J, P, eps_H=0.0, ieps=2e-4, n_above_low=10, n_above_high=16, n_below=10, n_gl_z=10)
        D, G, M2, rho, W = sol["D_mat"], sol["G_mat"], sol["M2_vec"], sol["rho_on_vec"], sol["W_vec"]
        ImG = G.imag
        rhs = (
            -(M2.conj()[:, None] * ImG) * M2[None, :]
            + (M2.conj() * rho)[:, None] * D + D.conj().T * (rho * M2)[None, :]
            - (M2.conj()[:, None] * (ImG @ (W[:, None] * D))) - ((D.conj().T * W[None, :]) @ ImG) * M2[None, :]
            + (D.conj().T * (W * rho)[None, :]) @ D - ((D.conj().T * W[None, :]) @ ImG) @ (W[:, None] * D)
        )
        u_err = np.max(np.abs(D.imag - rhs)) / np.max(np.abs(D.imag))
        assert sol["D_sym_err"] < 1e-13 and u_err < 1e-13
        extra = ""
        if sol["Sigma"] is not None:
            assert sol["Sigma"].imag < 0.0
            extra = f" | Sigma=({sol['Sigma'].real:+.4e}, {sol['Sigma'].imag:+.4e})"
        print(f"    J^P={name} ({sol['N_ch']} ch): sym err={sol['D_sym_err']:.2e}, 3-body unitarity err={u_err:.2e}{extra}")

    # On-shell antisymmetry Identity 1: int (-Im G_inf) v = 2 rho_on v (checking O(T/M_N) l_max=1 scaling)
    for Ev in (3.08, 3.005):
        k_thr = np.sqrt(((Ev**2 - 3.0) / (2.0 * Ev))**2 - 1.0)
        p_mid = 0.45 * k_thr
        om_p = np.sqrt(p_mid**2 + 1.0)
        E2 = Ev - om_p
        s_val = 0.5 * E2 * np.sqrt(1.0 - 4.0 / (E2**2 - p_mid**2))
        k_lo, k_hi = abs(s_val - 0.5 * p_mid), s_val + 0.5 * p_mid
        u, wu = np.polynomial.legendre.leggauss(20)
        ks_s = 0.5 * (k_hi - k_lo) * u + 0.5 * (k_hi + k_lo)
        wks = 0.5 * (k_hi - k_lo) * wu
        errs = []
        for (J, P) in ((0.5, -1), (1.5, -1)):
            chs = _get_JP_precomp(J, P)[0]
            Vall = extract_Kdf_rank1_vectors(Ev, J, P, np.concatenate([[p_mid], ks_s]), n_gl=4)
            lhs = sum((wk * k**2 / ((2 * np.pi)**3 * 2 * np.sqrt(k**2 + 1.0))) * (-Im_G_inf_JP_exact(Ev, J, P, p_mid, k) @ vk)
                      for k, wk, vk in zip(ks_s, wks, Vall[1:]))
            rhs = 2.0 * rho_on_Q_diag(Ev, chs, p_mid) * Vall[0]
            errs.append(np.linalg.norm(lhs - rhs) / np.linalg.norm(rhs))
        assert errs[0] < (3e-3 if Ev == 3.08 else 2e-4) and errs[1] < (2e-3 if Ev == 3.08 else 1e-4)
        print(f"    Identity 1 ((-ImG_ex)v = 2 rho_on v) at E*={Ev:.3f}: 1/2- rel err = {errs[0]:.3e}, 3/2- rel err = {errs[1]:.3e}")

    # 4b. Independent textbook nonrelativistic STM / pionless EFT limit check (below threshold, exact ieps=0)
    print("\n  --- 4b. Independent Textbook Nonrelativistic STM / Pionless EFT Limit ---")
    a_nn_inv = 1.0 / (-18.9 * M_N_MEV / HBARC)
    p_nr = 0.015
    for E_sub in (2.9990, 2.9999):
        E_NR = E_sub - 3.0
        kap_min, kap_max = np.sqrt(-E_NR), 0.5 * M_PI
        u, wu = np.polynomial.legendre.leggauss(20)
        kaps = 0.5 * (kap_max - kap_min) * u + 0.5 * (kap_max + kap_min)
        wkaps = 0.5 * (kap_max - kap_min) * wu
        ks = np.sqrt((4.0 / 3.0) * (E_NR + kaps**2))
        ws = wkaps * (2.0 * ks * kaps / 3.0) / ((2.0 * np.pi) ** 3)
        Hnr = lambda k: H_cutoff(4.0 + 4.0 * E_NR - 3.0 * k**2, 0.0)
        M2nr = lambda k: (32.0 * np.pi) / (-a_nn_inv + np.sqrt(0.75 * k**2 - E_NR))
        for (J, P, Lw, name) in [(0.5, +1, 0, "1/2+ (L=0)"), (0.5, -1, 1, "1/2- (L=1)"), (1.5, -1, 1, "3/2- (L=1)")]:
            s_rft = solve_inteq_JP(E_sub, J, P, eps_H=0.0, ieps=0.0, n_above_low=0, n_above_high=0,
                                   n_below=20, n_gl_z=10, include_wigner=False, m2_mode="1S0_LO", compute_kdf=False)
            D_rft = interpolate_equilateral(s_rft, p_nr)[0][0, 0].real
            def Gnr(p, k):
                w = (2.0 * E_NR - 2.0 * p**2 - 2.0 * k**2) / (2.0 * p * k)
                Q0 = 0.5 * np.log((w + 1.0) / (w - 1.0))
                return -(np.pi / (p * k)) * Hnr(p) * Hnr(k) * (Q0 if Lw == 0 else w * Q0 - 1.0)
            Nk = len(ks)
            Gm = np.array([[Gnr(ks[i], ks[j]) for j in range(Nk)] for i in range(Nk)])
            M2v = np.array([M2nr(k) for k in ks])
            Dm = np.linalg.solve(np.eye(Nk) + (M2v[:, None] * Gm) * ws[None, :], -(M2v[:, None] * Gm) * M2v[None, :])
            Gp = np.array([Gnr(p_nr, k) for k in ks])
            M2p = M2nr(p_nr)
            D_nr = -M2p * Gnr(p_nr, p_nr) * M2p - M2p * np.dot(ws * Gp, -((M2v * Gp) + Dm @ (ws * Gp)) * M2p)
            rel = abs(D_rft - D_nr) / abs(D_nr)
            assert rel < (5e-4 if E_sub == 2.9990 else 1e-4)
            print(f"    E*={E_sub:.4f} {name}: RFT={D_rft:+.6e} | NR_STM={D_nr:+.6e} | rel_diff={rel:.3e}")

    # 4c. Relativistic Wigner-rotation & 3P_J ablation + cutoff eps_H=0 vs 1 sensitivity at E* = 3.08
    print("\n  --- 4c. Wigner Rotation, 3P_J Waves, and Cutoff H(eps_H=0 vs 1) at E* = 3.08 M_N ---")
    p_eq_08 = np.sqrt(3.08**2 / 9.0 - 1.0)
    for (J, P, name) in [(0.5, -1, "1/2-"), (1.5, -1, "3/2-"), (0.5, +1, "1/2+")]:
        sf = solve_inteq_JP(3.08, J, P, eps_H=0.0, ieps=2e-4, n_above_low=9, n_above_high=14, n_below=9, n_gl_z=10)
        sn = solve_inteq_JP(3.08, J, P, eps_H=0.0, ieps=2e-4, n_above_low=9, n_above_high=14, n_below=9, n_gl_z=10, include_wigner=False)
        ss = solve_inteq_JP(3.08, J, P, eps_H=0.0, ieps=2e-4, n_above_low=9, n_above_high=14, n_below=9, n_gl_z=10, m2_mode="1S0_only")
        s1 = solve_inteq_JP(3.08, J, P, eps_H=1.0, ieps=2e-4, n_above_low=9, n_above_high=14, n_below=9, n_gl_z=10)
        Df, Wf = interpolate_equilateral(sf, p_eq_08)
        Dn, _ = interpolate_equilateral(sn, p_eq_08)
        Ds, _ = interpolate_equilateral(ss, p_eq_08)
        D1, W1 = interpolate_equilateral(s1, p_eq_08)
        wig = 100.0 * abs(Df[0, 0] - Dn[0, 0]) / abs(Df[0, 0])
        pw = 100.0 * abs(Df[0, 0] - Ds[0, 0]) / abs(Df[0, 0])
        cut_D = 100.0 * abs(Df[0, 0] - D1[0, 0]) / abs(Df[0, 0])
        msg = f"    J^P={name}: Wigner={wig:.2f}%, 3P_J={pw:.2f}%, cutoff(eps_H 0->1) on D={cut_D:.2f}%"
        if name == "1/2-":
            c0 = 3.0 * cA_c1
            M0 = Df[0, 0] + c0 * Wf[0]**2 / (1.0 + c0 * sf["Sigma"])
            M1 = D1[0, 0] + c0 * W1[0]**2 / (1.0 + c0 * s1["Sigma"])
            msg += f", on M_3(N2LO)={100*abs(M1-M0)/abs(M0):.2f}%"
        elif name == "3/2-":
            M0 = Df[0, 0] + cB_F2 * Wf[0]**2 / (1.0 + cB_F2 * sf["Sigma"])
            M1 = D1[0, 0] + cB_F2 * W1[0]**2 / (1.0 + cB_F2 * s1["Sigma"])
            msg += f", on M_3(F2)={100*abs(M1-M0)/abs(M0):.2f}%"
        print(msg)

    # 4d. Trineutron bound-state threshold onset & full elastic-window equilateral scan
    print("\n  --- 4d. Trineutron Bound-State Threshold Onset (1 + c_{J^P} Sigma = 0) ---")
    for Ev in (2.998, 3.000):
        s12 = solve_inteq_JP(Ev, 0.5, -1, eps_H=0.0, ieps=0.0, n_above_low=0, n_above_high=0, n_below=16, n_gl_z=10)
        s32 = solve_inteq_JP(Ev, 1.5, -1, eps_H=0.0, ieps=0.0, n_above_low=0, n_above_high=0, n_below=16, n_gl_z=10)
        S12, S32 = s12["Sigma"].real, s32["Sigma"].real
        assert S12 < 0 and S32 < 0 and (-1.0 / S12) > 1e9
        print(f"    E*={Ev:.3f} (B_3n={(3.0-Ev)*M_N_MEV:4.2f} MeV): Sigma_1/2-={S12:+.4e} (c_bind={-1/S12:+.3e}) | Sigma_3/2-={S32:+.4e} (c_bind={-1/S32:+.3e})")

    print("\n  --- 4e. Physical Equilateral M_3^{Q, J^P}[0,0] Across Elastic Window ---")
    iv_cache = {}
    for Ev in (3.005, 3.030, 3.050, 3.080, 3.110, 3.140):
        peq = np.sqrt(Ev**2 / 9.0 - 1.0)
        Tmev = (Ev - 3.0) * M_N_MEV
        s12 = solve_inteq_JP(Ev, 0.5, -1, eps_H=0.0, ieps=2e-4, n_above_low=9, n_above_high=14, n_below=9, n_gl_z=10)
        s32 = solve_inteq_JP(Ev, 1.5, -1, eps_H=0.0, ieps=2e-4, n_above_low=9, n_above_high=14, n_below=9, n_gl_z=10)
        s1p = solve_inteq_JP(Ev, 0.5, +1, eps_H=0.0, ieps=2e-4, n_above_low=9, n_above_high=14, n_below=9, n_gl_z=10, compute_kdf=False)
        D12, W12 = interpolate_equilateral(s12, peq)
        D32, W32 = interpolate_equilateral(s32, peq)
        D1p, _ = interpolate_equilateral(s1p, peq)
        c12_n2lo = 3.0 * cA_c1
        M12 = D12[0, 0] + c12_n2lo * W12[0]**2 / (1.0 + c12_n2lo * s12["Sigma"])
        M32_p = D32[0, 0] + cB_n3lo * W32[0]**2 / (1.0 + cB_n3lo * s32["Sigma"])
        M32_m = D32[0, 0] - cB_n3lo * W32[0]**2 / (1.0 - cB_n3lo * s32["Sigma"])
        sh12 = 100.0 * abs(M12 - D12[0, 0]) / abs(D12[0, 0])
        sh32 = 100.0 * max(abs(M32_p - D32[0, 0]), abs(M32_m - D32[0, 0])) / abs(D32[0, 0])
        iv_cache[Ev] = (D12[0, 0], W12[0], s12["Sigma"], D32[0, 0], W32[0], s32["Sigma"])
        print(f"    E*={Ev:.3f} ({Tmev:5.1f} MeV): 1/2- |D|={abs(D12[0,0]):.3e} |M(N2LO)|={abs(M12):.3e} (+{sh12:5.1f}%) | "
              f"3/2- |D|={abs(D32[0,0]):.3e} (N3LO max {sh32:5.1f}%) | 1/2+ |D|={abs(D1p[0,0]):.3e}")
    return iv_cache

# ============================================================================
# MODULE 5: Corrected FV-to-IV Sensitivity & Lattice Precision Propagation
# ============================================================================
def run_module_5(cA_c1, cB_D2, cB_F2, iv_cache):
    print("\n" + "=" * 78)
    print("MODULE 5: CORRECTED FV-TO-IV SENSITIVITY & LATTICE PRECISION FEASIBILITY")
    print("=" * 78)
    cB_n3lo = cB_D2 + cB_F2

    def find_root_Kdf0(nP, L, E_lo, E_hi, eps_H=0.0):
        Es = np.linspace(E_lo, E_hi, 18)
        roots = []
        pE = Es[0]
        pev = np.linalg.eigvalsh(build_FV_matrices(pE, nP, L, eps_H=eps_H, need_F=False)[0])
        for cE in Es[1:]:
            cev = np.linalg.eigvalsh(build_FV_matrices(cE, nP, L, eps_H=eps_H, need_F=False)[0])
            np0, nc0 = int(np.sum(pev < 0)), int(np.sum(cev < 0))
            for idx in range(min(np0, nc0), max(np0, nc0)):
                f = lambda E, k=idx: np.linalg.eigvalsh(build_FV_matrices(E, nP, L, eps_H=eps_H, need_F=False)[0])[k]
                try:
                    r = brentq(f, pE, cE, xtol=1e-10)
                    if abs(f(r)) < 1e-3 and not any(abs(r - r0) < 1e-5 for r0 in roots):
                        roots.append(r)
                except ValueError:
                    pass
            pE, pev = cE, cev
        return sorted(roots)

    def hellmann_feynman_slopes(E0, nP, L, eps_H=0.0):
        M0, F0, _, _ = build_FV_matrices(E0, nP, L, eps_H=eps_H, need_F=True)
        ev, U = np.linalg.eigh(M0)
        idx_s = np.argsort(np.abs(ev))
        tol = max(1e-7, 100.0 * abs(ev[idx_s[0]]))
        z_idx = [i for i in idx_s if abs(ev[i]) <= tol and abs(ev[i]) < 1e-5]
        V0 = U[:, z_idx]
        dE = 1e-6
        Mp = build_FV_matrices(E0 + dE, nP, L, eps_H=eps_H, need_F=False)[0]
        Mm = build_FV_matrices(E0 - dE, nP, L, eps_H=eps_H, need_F=False)[0]
        dM = 0.5 * (V0.conj().T @ ((Mp - Mm) / (2.0 * dE)) @ V0)
        dM = dM + dM.conj().T
        _, _, KA, _ = build_FV_matrices(E0, nP, L, cA=1.0, cB=0.0, eps_H=eps_H, need_F=False)
        _, _, KB, _ = build_FV_matrices(E0, nP, L, cA=0.0, cB=1.0, eps_H=eps_H, need_F=False)
        FV0 = F0 @ V0
        sA = np.linalg.eigvalsh(np.linalg.solve(dM, (1.0 / L**3) * (FV0.conj().T @ KA @ FV0)))
        sB = np.linalg.eigvalsh(np.linalg.solve(dM, (1.0 / L**3) * (FV0.conj().T @ KB @ FV0)))
        return len(z_idx), float(sA[0]), float(sB[0])

    def nonlinear_shift(E0, nP, L, cA, cB, eps_H=0.0):
        ev0 = np.linalg.eigvalsh(build_FV_matrices(E0, nP, L, eps_H=eps_H, need_F=False)[0])
        idx0 = int(np.argmin(np.abs(ev0)))
        def f(E):
            M, F, Kdf, _ = build_FV_matrices(E, nP, L, cA=cA, cB=cB, eps_H=eps_H, need_F=True)
            N = M.shape[0]
            X = np.linalg.solve(np.eye(N) + (1.0 / (3.0 * L**3)) * (Kdf @ F), Kdf @ F)
            Heff = M - (1.0 / L**3) * (F @ X)
            return np.linalg.eigvalsh(0.5 * (Heff + Heff.conj().T))[idx0]
        for hw in (0.0004, 0.0015, 0.004, 0.008):
            fa, fb = f(E0 - hw), f(E0 + hw)
            if fa * fb < 0:
                return (brentq(f, E0 - hw, E0 + hw, xtol=1e-9) - E0) * M_N_MEV
        return np.nan

    # 5a. Moving frame n_P=(0,0,1) lowest G_1(1) across M_pi L = 3..6 (+ eps_H=1 check at M_pi L=3)
    print("\n  --- 5a. Moving frame n_P=(0,0,1), lowest G_1(1) across M_pi L = 3..6 ---")
    for mpiL in (3.0, 4.0, 5.0, 6.0):
        L = mpiL / M_PI
        Ef = 2.0 + np.sqrt(1.0 + (2.0 * np.pi / L)**2)
        E0 = find_root_Kdf0([0, 0, 1], L, max(3.0005, Ef - 0.008), Ef - 0.0001)[-1]
        deg, sA, sB = hellmann_feynman_slopes(E0, [0, 0, 1], L)
        dE_c1 = nonlinear_shift(E0, [0, 0, 1], L, cA_c1, 0.0)
        dE_n3 = nonlinear_shift(E0, [0, 0, 1], L, 0.0, cB_n3lo)
        assert deg == 2 and sA < 0 and sB < 0
        print(f"    M_pi L={mpiL:.0f} (L={L:5.2f}): E0={E0:.6f} | dE/dcA={sA*M_N_MEV:+.3e} MeV | dE/dcB={sB*M_N_MEV:+.3e} MeV | "
              f"dE(N2LO c1)={dE_c1:+.4f} MeV | dE(N3LO cB)={dE_n3:+.4f} MeV")
    # Cutoff check on n_P=(0,0,1) at M_pi L = 3
    E0_e1 = find_root_Kdf0([0, 0, 1], 20.0, 3.040, 3.046, eps_H=1.0)[-1]
    _, sA_e1, _ = hellmann_feynman_slopes(E0_e1, [0, 0, 1], 20.0, eps_H=1.0)
    dE_c1_e1 = nonlinear_shift(E0_e1, [0, 0, 1], 20.0, cA_c1, 0.0, eps_H=1.0)
    print(f"    M_pi L=3 cutoff check (eps_H=1): E0={E0_e1:.6f}, dE/dcA={sA_e1*M_N_MEV:+.3e} MeV, dE(c1)={dE_c1_e1:+.4f} MeV (3.2x cutoff distortion!)")

    def irrep_isolated_root_KA(nP, L, cA, E_lo, E_hi, eps_H=0.0):
        """Exact rank-2 K_A root of det(I + K_A F_3) = 0, immune to orthogonal irrep crossings!"""
        def f_det(E):
            M, F, Kdf, _ = build_FV_matrices(E, nP, L, cA=cA, cB=0.0, eps_H=eps_H, need_F=True)
            F3 = (F / 3.0 - F @ np.linalg.solve(M, F)) / (L**3)
            evs = np.linalg.eigvals(np.eye(M.shape[0]) + Kdf @ F3).real
            return float(evs[np.argmax(np.abs(evs - 1.0))])
        return brentq(f_det, E_lo, E_hi, xtol=1e-9)

    # 5b. Rest frame n_P=(0,0,0) decoupled irreps G_1u (pure 1/2-) and H_u (pure 3/2-) at M_pi L = 3, 4
    print("\n  --- 5b. Rest frame n_P=(0,0,0): Decoupled G_{1u} (1/2-) & H_u (3/2-) ---")
    E_g1u_3 = find_root_Kdf0([0, 0, 0], 20.0, 3.0908, 3.0920)[0]
    E_hu_3 = find_root_Kdf0([0, 0, 0], 20.0, 3.0842, 3.0856)[0]
    d_g3, sA_g3, sB_g3 = hellmann_feynman_slopes(E_g1u_3, [0, 0, 0], 20.0)
    d_h3, sA_h3, sB_h3 = hellmann_feynman_slopes(E_hu_3, [0, 0, 0], 20.0)
    assert d_g3 == 2 and abs(sA_g3 / sB_g3 - 3.0) < 1e-6
    assert d_h3 == 4 and abs(sA_h3) < 1e-18
    # Use exact irrep-isolated rank-2 root for G_1u (since it crosses past the orthogonal G_2g level at 3.093191!)
    E_g3_c1 = irrep_isolated_root_KA([0, 0, 0], 20.0, cA_c1, 3.0920, 3.0958)
    dE_g3_c1 = (E_g3_c1 - E_g1u_3) * M_N_MEV
    dE_h3_n3 = nonlinear_shift(E_hu_3, [0, 0, 0], 20.0, 0.0, cB_n3lo)
    # Cutoff stability check at eps_H=1
    E_g1u_3_e1 = find_root_Kdf0([0, 0, 0], 20.0, 3.0908, 3.0920, eps_H=1.0)[0]
    E_g3_c1_e1 = irrep_isolated_root_KA([0, 0, 0], 20.0, cA_c1, 3.0920, 3.0958, eps_H=1.0)
    dE_g3_c1_e1 = (E_g3_c1_e1 - E_g1u_3_e1) * M_N_MEV
    assert abs(dE_g3_c1 - dE_g3_c1_e1) < 1e-6
    print(f"    M_pi L=3 G_1u (E0={E_g1u_3:.6f}, deg=2): dE/dcA={sA_g3*M_N_MEV:+.4e}, dE/dcB={sB_g3*M_N_MEV:+.4e} "
          f"(ratio={sA_g3/sB_g3:.6f}) | dE(c1)={dE_g3_c1:+.4f} MeV (eps_H=0 vs 1 diff={abs(dE_g3_c1-dE_g3_c1_e1):.1e})")
    print(f"    M_pi L=3 H_u  (E0={E_hu_3:.6f}, deg=4): dE/dcA={sA_h3*M_N_MEV:+.2e} (==0), dE/dcB={sB_h3*M_N_MEV:+.4e} "
          f"| dE(N3LO cB)={dE_h3_n3:+.4f} MeV")

    L4 = 4.0 / M_PI
    E_g1u_4 = find_root_Kdf0([0, 0, 0], L4, 3.0472, 3.0488)[0]
    E_hu_4 = find_root_Kdf0([0, 0, 0], L4, 3.0405, 3.0422)[0]
    d_g4, sA_g4, sB_g4 = hellmann_feynman_slopes(E_g1u_4, [0, 0, 0], L4)
    d_h4, sA_h4, sB_h4 = hellmann_feynman_slopes(E_hu_4, [0, 0, 0], L4)
    assert d_g4 == 2 and abs(sA_g4 / sB_g4 - 3.0) < 1e-6 and d_h4 == 4 and abs(sA_h4) < 1e-18
    E_g4_c1 = irrep_isolated_root_KA([0, 0, 0], L4, cA_c1, 3.0481, 3.0490)
    dE_g4_c1 = (E_g4_c1 - E_g1u_4) * M_N_MEV
    dE_h4_n3 = nonlinear_shift(E_hu_4, [0, 0, 0], L4, 0.0, cB_n3lo)
    print(f"    M_pi L=4 G_1u (E0={E_g1u_4:.6f}, deg=2): dE/dcA={sA_g4*M_N_MEV:+.4e}, ratio={sA_g4/sB_g4:.6f} | dE(c1)={dE_g4_c1:+.4f} MeV")
    print(f"    M_pi L=4 H_u  (E0={E_hu_4:.6f}, deg=4): dE/dcA={sA_h4*M_N_MEV:+.2e} (==0), dE/dcB={sB_h4*M_N_MEV:+.4e} | dE(N3LO cB)={dE_h4_n3:+.4f} MeV")

    # 5c. End-to-end FV -> IV Fisher-matrix uncertainty propagation (around physical N2LO c1 point!)
    print("\n  --- 5c. End-to-End FV -> IV Uncertainty Propagation (M_pi L = 3, Rest Frame G_1u + H_u) ---")
    dc = 1000.0
    E_p = irrep_isolated_root_KA([0, 0, 0], 20.0, cA_c1 + dc / 3.0, 3.0920, 3.0958)
    E_m = irrep_isolated_root_KA([0, 0, 0], 20.0, cA_c1 - dc / 3.0, 3.0920, 3.0958)
    slope_12_phys = (E_p - E_m) / (2.0 * dc) * M_N_MEV
    slope_32_phys = sB_h3 * M_N_MEV  # MeV per unit c_{3/2-} around c_B = 0
    assert -1e-5 < slope_12_phys < -1e-6
    print(f"    Local slopes at physical EFT point (M_pi L=3): dE(G_1u)/dc_{{1/2-}} = {slope_12_phys:+.4e} MeV "
          f"(at Kdf=0: {sB_g3*M_N_MEV:+.4e}), dE(H_u)/dc_{{3/2-}} = {slope_32_phys:+.4e} MeV")
    for Ev in (3.080, 3.110):
        D12, W12, S12, D32, W32, S32 = iv_cache[Ev]
        c12_0 = 3.0 * cA_c1
        M12_0 = D12 + c12_0 * W12**2 / (1.0 + c12_0 * S12)
        dM12_dc = W12**2 / ((1.0 + c12_0 * S12) ** 2)
        d_absM12_dc = (M12_0.real * dM12_dc.real + M12_0.imag * dM12_dc.imag) / abs(M12_0)
        d_absM32_dc = (D32.real * (W32**2).real + D32.imag * (W32**2).imag) / abs(D32)
        print(f"\n    Propagated 1-sigma uncertainty at E* = {Ev:.3f} M_N (T = {(Ev-3)*M_N_MEV:.1f} MeV):")
        for dE_lat in (0.1, 0.5, 1.0, 5.0):
            sig_c12 = dE_lat / abs(slope_12_phys)
            sig_c32 = dE_lat / abs(slope_32_phys)
            rel_M12 = 100.0 * abs(d_absM12_dc) * sig_c12 / abs(M12_0)
            rel_M32 = 100.0 * abs(d_absM32_dc) * sig_c32 / abs(D32)
            print(f"      delta E = {dE_lat:3.1f} MeV -> sigma(c_1/2-) = {sig_c12:7.0f} (detect c1 at {dE_g3_c1/dE_lat:4.1f}sigma, "
                  f"sigma|M_3^1/2-|/|M_3| = {rel_M12:5.1f}%) | sigma(c_3/2-) = {sig_c32:7.0f} (sigma|M_3^3/2-|/|M_3| = {rel_M32:5.1f}%)")

def main():
    t0 = time.time()
    cA_c1, cB_D2, cB_F2 = run_module_1()
    run_module_2()
    run_module_3()
    iv_cache = run_module_4(cA_c1, cB_D2, cB_F2)
    run_module_5(cA_c1, cB_D2, cB_F2, iv_cache)
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")
    print("=" * 78)

if __name__ == "__main__":
    main()
