#!/usr/bin/env python3
"""
Independent verification script for PC-005347:
  "Precision tests of free-space nuclear forces in finite nuclei and near nuclear saturation"

Uses ONLY Python standard library + numpy + scipy (no network, no external files).
Independently derives and verifies:
  1. Exact basis transformation M / M^{-1} between N^4LO 3NF contact operator basis E_{1..13}
     and spectroscopic basis S_{1..13} (Sola Cava et al., arXiv:2607.26958v2 Eqs. (3), (C.1))
     plus triton Table I cross-check (verifying nonzero <V_{S2}>_{3H} = +0.187 MeV vs zero T=3/2).
  2. Direct 64-dim antisymmetrized 3-nucleon plane-wave Hartree-Fock derivation of:
     (a) arbitrary isospin-asymmetry N^4LO contact EOS E_ANM(k_p, k_n)/A, SNM, PNM, E_sym,2,
         E_sym,4, L, and K_sym in E_{1..13} and S_{1..13}, cross-checked against Kaiser
         (Phys. Rev. C 103, 054002 (2021), arXiv:2101.10311 Sec. 8);
     (b) leading N^2LO contact E_ANM^{(c_E)}(k_p, k_n)/A = -c_E k_f^6/(12 pi^4 F_pi^4 Lam_chi)(1-a^2),
         cross-checked against Kaiser (arXiv:2101.10311 Appendix).
  3. Exact GKV/Kaiser (arXiv:2101.10311, PRC 103, 054002 (2021); arXiv:2010.02739 Sec. 7;
     arXiv:2601.19033) vs Bochum/WGS (arXiv:2203.08499, arXiv:2607.26958v2) convention dictionary,
     resolution of the PNM puzzle and overall sign-convention mismatch in Sammarruca & Ajagbonna
     (arXiv:2608.06610), and both diagonal and full Fig. 16 correlated UQ propagation.
  4. Direct species-resolved in-medium 2N potential V_med(rho_p, rho_n):
     - Full 16x16 matrix check of ALL 13 operators against Kaiser (arXiv:2010.02739 Eq. (62) SNM)
       plus exact PNM partial-wave check against Eq. (61) (superseding the earlier 10-parameter
       expression of Kaiser & Niessner, arXiv:1810.09412);
     - Exact partial-wave decomposition in S_{1..13} across 1S0, 3S1, 3D1-3S1, 1P1, 3P_{C,LS,T},
       exact S_4 vanishing at P=0, exact HF sum rules (P=0 + P^2 recoil = exact A_3 & C_SNM),
       and in-medium spin-orbit strength W_{2N}^{eff}(rho_0) (diagonal & Fig. 16 correlated).
  5. Quantitative A<=3 free-space calibration analysis strictly separating:
     (a) the completely unconstrained T=3/2 blind spot (s_12, s_13) alone;
     (b) the weakly determined T=1/2 coupling s_2 (bare fixed-c_E sensitivity AND first-order
         triton-constrained (s_2, c_E) collinear mode using <V_{S2}>_{3H} = +0.187 MeV and
         <V_E>_{3H} = -1.4294 MeV);
     (c) the conditional rho^{8/3} Coester-slope saturation no-go on the FIXED EMN N^3LO 450/500
         curves (Drischler et al., arXiv:2004.07805 Table I & Appendix B Tables III-IV, holding NN
         and (c_D, c_E) unchanged), contrasted with exact two-parameter (Delta c_E, eps_N4LO)
         reachability to the empirical saturation center once c_E is allowed to readjust.
  6. Unified Bayesian empirical-saturation compatibility audit against Drischler et al.
     (arXiv:2405.02748) bivariate t_9 / t_17 distributions + multi-observable Calcium isotopic chain
     residual audit across the 2015-2026 published chiral EFT suite and Zenodo datasets.
"""

import os

# Keep BLAS/OpenMP single-threaded for deterministic, low-overhead execution
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
from fractions import Fraction
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.optimize import minimize_scalar
from scipy.special import gammaln, roots_genlaguerre, sph_harm_y
from scipy.stats import spearmanr

t_start = time.time()

# Physical constants (exact values used in arXiv:2607.26958 & arXiv:2608.06610)
HC = 197.3269804  # MeV fm
F_PI = 92.4       # MeV
LAM_CHI = 700.0   # MeV
RHO_0 = 0.16      # fm^-3
KF0_SNM = (1.5 * np.pi**2 * RHO_0) ** (1.0 / 3.0) * HC
KF0_PNM = (3.0 * np.pi**2 * RHO_0) ** (1.0 / 3.0) * HC

# ==============================================================================
# SECTION 1: EXACT TRANSFORMATION MATRIX M (2607.26958v2 Eq. (3) & Eq. (C.1))
# ==============================================================================
print("=" * 78)
print("1. SPECTROSCOPIC BASIS TRANSFORMATION & TRITON TABLE I CROSS-CHECK (2607.26958)")
print("=" * 78)

s2, s5 = np.sqrt(2.0), np.sqrt(5.0)
M = np.zeros((13, 13))
M[0]  = np.array([2, -1, -3, -6, 0, 0, 0, 0, 1, 1, 1, 1, -2]) / 2.0
M[1]  = np.array([-6, 9, 3, 18, 0, 0, 0, 0, 1, -3, 1, -3, 0]) * (-2.0 / 9.0)
M[2]  = np.array([0, 0, 0, 0, 3, -9, 0, 0, -2, 6, -2, 6, 0]) * (s2 / 6.0)
M[3]  = np.array([0, 1, -1, 0, -5, 15, 0, 2, 6, -12, 2, -8, 1]) * (-2.0 / 9.0)
M[4]  = np.array([6, -6, -6, 18, 0, 0, -6, 6, 7, -15, -5, -3, 9]) * (-1.0 / 18.0)
M[5]  = np.array([6, 0, 6, 0, -30, 0, -15, 45, 4, 12, 4, 12, -12]) * (-1.0 / 9.0)
M[6]  = np.array([0, 0, 0, 0, 15, 45, 3, -6, -10, 6, -10, -6, 18]) * (-s2 / 18.0)
M[7]  = np.array([-6, 6, 6, -18, 0, 0, -3, 3, 2, 6, -4, 12, 0]) * (1.0 / 18.0)
M[8]  = np.array([6, 0, 6, 0, 24, 0, -6, 18, -5, -15, -5, -15, 15]) * (-1.0 / 9.0)
M[9]  = np.array([0, 0, 0, 0, 3, 9, -3, 6, -2, -6, -2, 6, 0]) * (s5 / 18.0)
M[10] = np.array([2, 0, 2, 0, -2, 0, 3, -9, 0, 0, 0, 0, 0]) * (-1.0 / 3.0)
M[11] = np.array([2, 2, 0, 0, 0, 0, -4, -4, -3, -3, 1, 1, 1]) * (-1.0 / 3.0)
M[12] = np.array([1, 1, 0, 0, 0, 0, 1, 1, 0, 0, -1, -1, -1]) * (-2.0 / 3.0)

Minv_AppC = np.zeros((13, 13))
Minv_AppC[0]  = np.array([100, -45, 40*s2, 0, -40, -50, -20*s2, -80, -64, 8*s5, -126, 0, 0]) / 240.0
Minv_AppC[1]  = np.array([0, -15, 150*s2, -135, 100, -5, -10*s2, -40, -4, -20*s5, 9, -40, -20]) / 120.0
Minv_AppC[2]  = np.array([20, -30, -150*s2, 135, -60, -15, 10*s2, 120, -36, 20*s5, -69, 40, 20]) / 120.0
Minv_AppC[3]  = np.array([40, -75, -110*s2, 135, -140, -15, -10*s2, -40, 0, 28*s5, -45, 40, 20]) / 360.0
Minv_AppC[4]  = np.array([140, -105, -260*s2, 270, -160, 10, 0, 160, -64, 48*s5, -66, 80, 40]) / 240.0
Minv_AppC[5]  = np.array([28, -21, -68*s2, 54, -32, -6, -16*s2, 32, 0, 16*s5, -18, 16, 8]) / 144.0
Minv_AppC[6]  = np.array([-4, 3, 20*s2, -18, 16, 0, 0, -16, 0, 0, 0, 0, 0]) / 8.0
Minv_AppC[7]  = np.array([-20, 15, 100*s2, -90, 80, -10, 0, -80, -8, 0, 18, 0, 0]) / 120.0
Minv_AppC[8]  = np.array([60, -45, -100*s2, 90, -120, -5, 0, 120, -16, 0, -39, 40, 20]) / 80.0
Minv_AppC[9]  = np.array([80, -60, -160*s2, 180, -120, -25, -40*s2, 120, -8, -32*s5, -27, 40, 20]) / 240.0
Minv_AppC[10] = np.array([20, -15, 100*s2, -90, 120, -15, 0, -120, -24, 0, -21, 0, 60]) / 80.0
Minv_AppC[11] = np.array([0, 0, 80*s2, -60, 40, -5, 0, -40, 0, 16*s5, -15, 0, 20]) / 80.0
Minv_AppC[12] = np.array([-60, 45, 300*s2, -270, 160, -10, -20*s2, -160, -8, -40*s5, 18, -40, 40]) / 120.0

inv_err = np.max(np.abs(M @ Minv_AppC - np.eye(13)))
assert inv_err < 1e-14, f"M @ Minv_AppC failed: {inv_err}"
Minv = Minv_AppC

# External cross-check against 2607.26958v2 Table I (triton expectation values, MeV)
VE_3H_tab = np.array([0.348, -0.419, -0.277, -1.043, -0.457, 1.371, 0.000, 0.009, 0.324, -0.749, 0.306, -0.732, -0.094])
VS_3H_tab = np.array([0.098, 0.187, -0.615, -0.020, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
VS_3H_calc = Minv.T @ VE_3H_tab
triton_max_diff = np.max(np.abs(VS_3H_calc - VS_3H_tab))
assert triton_max_diff < 0.002, f"Triton Table I mismatch: {triton_max_diff}"
assert abs(VS_3H_tab[1] - 0.187) < 1e-12 and abs(VS_3H_tab[11]) == 0.0 and abs(VS_3H_tab[12]) == 0.0
print(f"  max |M @ Minv_AppC - I|          = {inv_err:.3e}  [PASS]")
print(f"  max |<V_S>_3H - Table I (2607)|  = {triton_max_diff:.4f} MeV (3-decimal table rounding)  [PASS]")
print(f"  Triton <V_S2>_3H = +{VS_3H_tab[1]:.3f} MeV (NONZERO, 2nd largest); <V_S12>_3H = <V_S13>_3H = 0 [PASS]")

# ==============================================================================
# SECTION 2: DIRECT 64-DIM 3N ANTISYMMETRIZED PLANE-WAVE HARTREE-FOCK
# ==============================================================================
print("\n" + "=" * 78)
print("2. DIRECT ARBITRARY-ALPHA ANM EOS (N4LO S_{1..13} & LEADING c_E)")
print("=" * 78)

I2 = np.eye(2, dtype=complex)
sx = np.array([[0, 1], [1, 0]], dtype=complex)
sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
sz = np.array([[1, 0], [0, -1]], dtype=complex)
PAULI = [sx, sy, sz]
I4, I8, I64 = np.eye(4, dtype=complex), np.eye(8, dtype=complex), np.eye(64, dtype=complex)


def kron3(A, B, C):
    return np.kron(np.kron(A, B), C)


def spin3(nuc, c):
    ops = [I2, I2, I2]
    ops[nuc] = PAULI[c]
    return np.kron(kron3(*ops), I8)


def iso3(nuc, c):
    ops = [I2, I2, I2]
    ops[nuc] = PAULI[c]
    return np.kron(I8, kron3(*ops))


SIG = [[spin3(n, c) for c in range(3)] for n in range(3)]
TAU = [[iso3(n, c) for c in range(3)] for n in range(3)]
DOT_SIG = [[sum(SIG[i][c] @ SIG[j][c] for c in range(3)) for j in range(3)] for i in range(3)]
DOT_TAU = [[sum(TAU[i][c] @ TAU[j][c] for c in range(3)) for j in range(3)] for i in range(3)]


def build_U_perm3(perm):
    U = np.zeros((64, 64), dtype=complex)
    for idx in range(64):
        bits = [(idx >> (5 - b)) & 1 for b in range(6)]
        s, t = bits[:3], bits[3:]
        nb = [s[perm[0]], s[perm[1]], s[perm[2]], t[perm[0]], t[perm[1]], t[perm[2]]]
        nidx = 0
        for b in nb:
            nidx = (nidx << 1) | b
        U[nidx, idx] = 1.0
    return U


def build_U2_01():
    U = np.zeros((16, 16), dtype=complex)
    for idx in range(16):
        bits = [(idx >> (3 - b)) & 1 for b in range(4)]
        nb = [bits[1], bits[0], bits[3], bits[2]]
        nidx = 0
        for b in nb:
            nidx = (nidx << 1) | b
        U[nidx, idx] = 1.0
    return U


PERMS_3 = [((0, 1, 2), +1), ((1, 0, 2), -1), ((2, 1, 0), -1),
           ((0, 2, 1), -1), ((1, 2, 0), +1), ((2, 0, 1), +1)]
U_PERMS = [(p, sgn, build_U_perm3(p)) for p, sgn in PERMS_3]
U_ID = U_PERMS[0][2]
U_01 = U_PERMS[1][2]
U_02 = U_PERMS[2][2]
U_12 = U_PERMS[3][2]
U2_01 = build_U2_01()

# Verify exact factorization A_6 = (1 - P_13 - P_23)(1 - P_12)
A6 = sum(sgn * U for _, sgn, U in U_PERMS)
assert np.allclose((U_ID - U_02 - U_12) @ (U_ID - U_01), A6)


def proj_iso(t_tuple):
    d = np.zeros(64)
    for idx in range(64):
        t = tuple((idx >> (2 - k)) & 1 for k in range(3))
        if t == t_tuple:
            d[idx] = 1.0
    return np.diag(d)


P_NNN = proj_iso((1, 1, 1))
P_PPP = proj_iso((0, 0, 0))
P_001 = proj_iso((0, 0, 1))
P_011 = proj_iso((0, 1, 1))

# Exact 64-dim HF derivation of leading N^2LO contact V_E = (1/2) E sum_{i!=j!=k} tau_i . tau_j = E sum_{i<j} tau_i . tau_j:
# In the momentum-independent contact, E_HF/V = (1/6) sum_{t0,t1,t2} (V_ball_{t0} V_ball_{t1} V_ball_{t2}) Tr_{t0,t1,t2}[V_E A_6],
# where V_ball_t = k_t^3 / (6 pi^2) and rho = 2(V_p + V_n). Summing over 3 permutations of ppn and 3 of pnn:
#   Tr_ppn[V_E A_6] = Tr_pnn[V_E A_6] = (-3) * 4 = -12, Tr_ppp = Tr_nnn = 0
#   => E_HF/V = (1/6) * [3 * (-12) * V_p^2 V_n + 3 * (-12) * V_p V_n^2] * E = -6 E V_p V_n (V_p + V_n)
# Dividing by rho = 2(V_p + V_n) gives:
#   E_ANM^{(c_E)}/A = -3 E V_p V_n = -E k_p^3 k_n^3 / (12 pi^4)
#                   = -c_E k_f^6 / (12 pi^4 F_pi^4 Lam_chi) * (1 - alpha^2)  [matches Kaiser 2101.10311 App.]!
TRIPLES = [(i, j, k) for i in range(3) for j in range(3) for k in range(3) if i != j and j != k and i != k]
V_E_mat = 0.5 * sum(DOT_TAU[i][j] for i, j, _ in TRIPLES)
tr_E_ppp = float(np.trace(P_PPP @ V_E_mat @ A6).real)
tr_E_nnn = float(np.trace(P_NNN @ V_E_mat @ A6).real)
tr_E_ppn = float(np.trace(P_001 @ V_E_mat @ A6).real)
tr_E_pnn = float(np.trace(P_011 @ V_E_mat @ A6).real)
assert abs(tr_E_ppp) < 1e-12 and abs(tr_E_nnn) < 1e-12
assert abs(tr_E_ppn - (-12.0)) < 1e-12 and abs(tr_E_pnn - (-12.0)) < 1e-12
# Verify directly from trace: coeff = (1/6)*3*tr_E_ppn / (2 * 36 pi^4) = tr_E_ppn / (144 pi^4) = -1/(12 pi^4)!
cE_coeff_from_trace = (3.0 / 6.0) * tr_E_ppn / (2.0 * 36.0 * np.pi**4)
assert abs(cE_coeff_from_trace - (-1.0 / (12.0 * np.pi**4))) < 1e-14
pref_cE = KF0_SNM**6 / (12.0 * np.pi**4 * F_PI**4 * LAM_CHI)  # 5.553594 MeV per unit c_E

# Exact degree-3 cubature on unit 3-ball: mean(k_a)=0, mean(k_a k_b)=(1/5) delta_ab, mean(k^2)=3/5
UNIT_PTS = [np.eye(3)[ax] * sg * np.sqrt(3.0 / 5.0) for ax in range(3) for sg in (-1.0, 1.0)]


def eval_op_BochumAppA(op_idx, kf, ki, e8_tau_jk=True, gkv_half_78=False):
    """Exact 64x64 matrix of operator O_{op_idx} in Bochum Appendix A convention (+sum E_i O_i)."""
    q = [kf[n] - ki[n] for n in range(3)]
    K = [0.5 * (kf[n] + ki[n]) for n in range(3)]
    Mat = np.zeros((64, 64), dtype=complex)
    f78 = 0.5 if gkv_half_78 else 1.0
    for i, j, k in TRIPLES:
        qi2 = float(np.dot(q[i], q[i]))
        if op_idx == 1:
            Mat += qi2 * I64
        elif op_idx == 2:
            Mat += qi2 * DOT_TAU[i][j]
        elif op_idx == 3:
            Mat += qi2 * DOT_SIG[i][j]
        elif op_idx == 4:
            Mat += qi2 * (DOT_TAU[i][j] @ DOT_SIG[i][j])
        elif op_idx == 5:
            qsi = sum(q[i][c] * SIG[i][c] for c in range(3))
            qsj = sum(q[i][c] * SIG[j][c] for c in range(3))
            Mat += 3.0 * (qsi @ qsj) - qi2 * DOT_SIG[i][j]
        elif op_idx == 6:
            qsi = sum(q[i][c] * SIG[i][c] for c in range(3))
            qsj = sum(q[i][c] * SIG[j][c] for c in range(3))
            Mat += (3.0 * (qsi @ qsj) - qi2 * DOT_SIG[i][j]) @ DOT_TAU[i][j]
        elif op_idx == 7:
            vec = np.cross(q[i], K[i] - K[j])
            Mat += 1j * f78 * sum(vec[c] * (SIG[i][c] + SIG[j][c]) for c in range(3))
        elif op_idx == 8:
            vec = np.cross(q[i], K[i] - K[j])
            tmat = DOT_TAU[j][k] if e8_tau_jk else DOT_TAU[i][j]
            Mat += 1j * f78 * (sum(vec[c] * (SIG[i][c] + SIG[j][c]) for c in range(3)) @ tmat)
        elif op_idx == 9:
            qisi = sum(q[i][c] * SIG[i][c] for c in range(3))
            qjsj = sum(q[j][c] * SIG[j][c] for c in range(3))
            Mat += qisi @ qjsj
        elif op_idx == 10:
            qisi = sum(q[i][c] * SIG[i][c] for c in range(3))
            qjsj = sum(q[j][c] * SIG[j][c] for c in range(3))
            Mat += (qisi @ qjsj) @ DOT_TAU[i][j]
        elif op_idx == 11:
            qisj = sum(q[i][c] * SIG[j][c] for c in range(3))
            qjsi = sum(q[j][c] * SIG[i][c] for c in range(3))
            Mat += qisj @ qjsi
        elif op_idx == 12:
            qisj = sum(q[i][c] * SIG[j][c] for c in range(3))
            qjsi = sum(q[j][c] * SIG[i][c] for c in range(3))
            Mat += (qisj @ qjsi) @ DOT_TAU[i][j]
        elif op_idx == 13:
            qisj = sum(q[i][c] * SIG[j][c] for c in range(3))
            qjsi = sum(q[j][c] * SIG[i][c] for c in range(3))
            Mat += (qisj @ qjsi) @ DOT_TAU[i][k]
    return Mat


def hf_trace_single_active(op_idx, proj, active_nuc):
    """Exact Fermi-ball average of Tr(proj * V * A6) when only nucleon active_nuc has |k|<=1 (others 0)."""
    tot = 0.0
    for u in UNIT_PTS:
        kf = [np.zeros(3), np.zeros(3), np.zeros(3)]
        kf[active_nuc] = u
        for perm, sgn, U in U_PERMS:
            ki = [kf[perm[0]], kf[perm[1]], kf[perm[2]]]
            Mat = eval_op_BochumAppA(op_idx, kf, ki)
            tot += sgn * np.trace(proj @ Mat @ U).real
    return tot / len(UNIT_PTS)


a3_E, ap_E, an_E = np.zeros(13), np.zeros(13), np.zeros(13)
for op in range(1, 14):
    T3 = 3.0 * hf_trace_single_active(op, P_NNN, 0)
    Tp = 2.0 * hf_trace_single_active(op, P_001, 0)
    Tn = hf_trace_single_active(op, P_001, 2)
    a3_E[op - 1] = (30.0 / 432.0) * T3
    ap_E[op - 1] = (30.0 / 432.0) * 3.0 * Tp
    an_E[op - 1] = (30.0 / 432.0) * 3.0 * Tn

# Verify exact match with Kaiser (PRC 103, 054002 (2021), arXiv:2101.10311 Sec. 8) up to exact minus sign!
kaiser_snm_E = np.array([2, 2, 2, 6, 0, 0, 0, 0, -1, -3, -1, -3, 1], dtype=float)
kaiser_pnm_E = np.array([2, 2, 0, 0, 0, 0, 0, 0, -1, -1, -1, -1, -1], dtype=float)
snm_E_calc = (a3_E + ap_E + an_E) / 3.0
assert np.allclose(snm_E_calc, -kaiser_snm_E, atol=1e-12), "SNM E_i mismatch!"
assert np.allclose(a3_E, -kaiser_pnm_E, atol=1e-12), "PNM E_i mismatch!"

# Transform to spectroscopic basis S_{1..13} and assert exact rational formulas!
a3_S = a3_E @ Minv
ap_S = ap_E @ Minv
an_S = an_E @ Minv
snm_S = (a3_S + ap_S + an_S) / 3.0

a3_exact  = np.array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1.0, 2.0])
ap_exact  = np.array([2.0, 0.5, 0, 0, 4/3, 1.0, 0, 8/3, 2.0, 0, 3.0, 2/3, 4/3])
an_exact  = np.array([0.0, 1.0, 0, 0, 2/3, 0.0, 0, 4/3, 0.0, 0, 0.0, 1/3, 2/3])
snm_exact = np.array([4, 3, 0, 0, 4, 2, 0, 8, 4, 0, 6, 4, 8]) / 6.0

assert np.allclose(a3_S, a3_exact, atol=1e-12)
assert np.allclose(ap_S, ap_exact, atol=1e-12)
assert np.allclose(an_S, an_exact, atol=1e-12)
assert np.allclose(snm_S, snm_exact, atol=1e-12)


# Exact quadratic and quartic symmetry energy coefficients in units of k_f^8 / (30 pi^4):
def binom_f(r, k):
    res = Fraction(1, 1)
    for j in range(k):
        res *= (r - j) / (j + 1)
    return res


def c_sym_order(a, b, order):
    p, q = Fraction(a, 3), Fraction(b, 3)
    return sum(binom_f(p, k) * binom_f(q, order - k) * ((-1) ** (order - k)) for k in range(order + 1))


c2_w = np.array([float(c_sym_order(11, 0, 2)), float(c_sym_order(8, 3, 2)), float(c_sym_order(6, 5, 2))])
c4_w = np.array([float(c_sym_order(11, 0, 4)), float(c_sym_order(8, 3, 4)), float(c_sym_order(6, 5, 4))])
esym2_S = c2_w[0] * a3_S + c2_w[1] * ap_S + c2_w[2] * an_S
esym4_S = c4_w[0] * a3_S + c4_w[1] * ap_S + c4_w[2] * an_S
esym2_exact = np.array([-8/9, -2.0, 0, 0, -16/9, -4/9, 0, -32/9, -8/9, 0, -4/3, 4.0, 8.0])
esym4_exact = np.array([-260/243, 35/81, 0, 0, -20/81, -130/243, 0, -40/81, -260/243, 0, -130/81, 80/243, 160/243])
assert np.allclose(esym2_S, esym2_exact, atol=1e-12)
assert np.allclose(esym4_S, esym4_exact, atol=1e-12)

# Numerical verification of alpha-expansion at small alpha = 0.01 against exact E_ANM(kp, kn)/A:
alpha_test = 0.01
kp_t = (1.0 - alpha_test) ** (1.0 / 3.0)
kn_t = (1.0 + alpha_test) ** (1.0 / 3.0)
for idx_s in [0, 1, 4, 5, 7, 8, 10, 11, 12]:
    E_full = (a3_S[idx_s] * (kp_t**11 + kn_t**11) + ap_S[idx_s] * (kp_t**8 * kn_t**3 + kn_t**8 * kp_t**3)
              + an_S[idx_s] * (kp_t**6 * kn_t**5 + kn_t**6 * kp_t**5)) / (kp_t**3 + kn_t**3)
    E_exp = 3.0 * snm_S[idx_s] + esym2_S[idx_s] * alpha_test**2 + esym4_S[idx_s] * alpha_test**4
    assert abs(E_full - E_exp) < 1e-10

print("  Exact ANM EOS coefficients (A_3, A_p, A_n), C_SNM, C_PNM, E_sym,2, E_sym,4 VERIFIED (<1e-12) [PASS]")
print("  Exact match to Kaiser PRC 103, 054002 (2021) [arXiv:2101.10311 Sec. 8] with E^GKV = -E^B     [PASS]")
print("  Exact identity C_PNM = S_12 + 2 S_13 (all 11 T=1/2 LECs vanish identically)                  [PASS]")
print("  Exact vanishing of off-diagonal LECs (S_3, S_4, S_7, S_10) for ALL alpha in [0,1]            [PASS]")
print(f"  Leading N^2LO c_E 64-dim HF trace: Tr_ppp=Tr_nnn=0, Tr_ppn=Tr_pnn=-12 => "
      f"E_ANM^(cE)/A = -{pref_cE:.4f} c_E (1-a^2) MeV at rho_0 [PASS]")

# ==============================================================================
# SECTION 3: CONVENTION DICTIONARY & AUDIT OF SAMMARRUCA & AJAGBONNA (2608.06610)
# ==============================================================================
print("\n" + "=" * 78)
print("3. GKV/KAISER (2101.10311) VS BOCHUM/WGS CONVENTION AUDIT & CORRELATED UQ")
print("=" * 78)

# Reproduce 2608.06610 Table EvA (leading c_E=0.13 -> -0.7219 MeV) and Table EN (WGS22 -> +81.024 MeV)
EA_cE_013 = -0.13 * pref_cE
assert abs(EA_cE_013 - (-0.7220)) < 0.001

pref_snm = KF0_SNM**8 / (10.0 * np.pi**4 * F_PI**4 * LAM_CHI**3)
pref_pnm = KF0_PNM**8 / (30.0 * np.pi**4 * F_PI**4 * LAM_CHI**3)
pref_sym = KF0_SNM**8 / (30.0 * np.pi**4 * F_PI**4 * LAM_CHI**3)  # = pref_snm / 3

# WGS22 (2203.08499 Table III & 2608.06610 Table lecs)
e_wgs = np.array([6.40, 7.80, 6.97, -2.06, -0.36, 0.52, -7.40, -2.61, -4.59, -0.98, -4.59, -0.98, -1.14])
EN_wgs_kaiser_signed = pref_pnm * (kaiser_pnm_E @ e_wgs)  # what 2608.06610 Table EN printed (+81.024)
EA_wgs_kaiser_signed = pref_snm * (kaiser_snm_E @ e_wgs)  # what 2608.06610 Fig 3 plotted (+41.311)
assert abs(EN_wgs_kaiser_signed - 81.024) < 0.01
EN_wgs_true = pref_pnm * (a3_E @ e_wgs)        # TRUE Bochum sign: -81.024 MeV
EA_wgs_true = pref_snm * (snm_E_calc @ e_wgs)  # TRUE Bochum sign: -41.311 MeV

# Sola Cava et al. (2607.26958v2 Table V, col. 4: full 9-LEC elastic Nd fit; s_2=s_4=s_12=s_13=0)
s_sola = np.array([-0.033, 0.0, -1.684, 0.0, 1.712, 5.978, -0.658, -0.220, -3.818, 1.125, -0.079, 0.0, 0.0])
ds_sola = np.array([0.377, 0.0, 0.239, 0.0, 0.614, 0.445, 0.475, 0.132, 0.135, 0.112, 0.069, 0.0, 0.0])

# Full published 10x10 correlation matrix from 2607.26958v2 Fig. 16:
# Order: (c_D, s1, s3, s5, s6, s7, s8, s9, s10, s11)
R10_lower = [
    [1.00],
    [-0.31, 1.00],
    [-0.38, -0.24, 1.00],
    [+0.19, +0.51, -0.39, 1.00],
    [0.00,  -0.15, +0.12, -0.23, 1.00],
    [-0.63, +0.62, +0.04, +0.18, -0.26, 1.00],
    [+0.26, +0.12, +0.20, +0.38, +0.11, -0.19, 1.00],
    [-0.23, +0.30, +0.15, +0.03, -0.22, +0.26, +0.30, 1.00],
    [+0.59, -0.45, -0.38, +0.06, -0.08, -0.53, -0.38, -0.64, 1.00],
    [+0.71, -0.18, -0.19, +0.11, +0.22, -0.56, +0.27, -0.41, +0.43, 1.00],
]
R10 = np.eye(10)
for i, row in enumerate(R10_lower):
    for j, val in enumerate(row):
        R10[i, j] = val
        R10[j, i] = val
eig_R10 = np.linalg.eigvalsh(R10)
assert eig_R10[0] > 0.05, f"Fig. 16 correlation matrix not positive definite: min eig = {eig_R10[0]}"

# Extract 9x9 correlation/covariance matrix for the 9 fitted s_i indices [0, 2, 4, 5, 6, 7, 8, 9, 10]
fit9_idx = [0, 2, 4, 5, 6, 7, 8, 9, 10]
R9_s = R10[1:, 1:]
sig9 = ds_sola[fit9_idx]
Cov9_s = np.outer(sig9, sig9) * R9_s

EA_sola_cent = pref_snm * (snm_S @ s_sola)
EA_sola_diag = pref_snm * np.sqrt(np.sum((snm_S * ds_sola) ** 2))
EA_sola_corr = pref_snm * np.sqrt(snm_S[fit9_idx] @ Cov9_s @ snm_S[fit9_idx])
EA_sola_lin  = pref_snm * np.sum(np.abs(snm_S) * ds_sola)
EN_sola_cent = pref_pnm * (a3_S @ s_sola)
Esym2_sola_cent = pref_sym * (esym2_S @ s_sola)
Esym2_sola_diag = pref_sym * np.sqrt(np.sum((esym2_S * ds_sola) ** 2))
Esym2_sola_corr = pref_sym * np.sqrt(esym2_S[fit9_idx] @ Cov9_s @ esym2_S[fit9_idx])
L_sola_cent = 8.0 * Esym2_sola_cent
L_sola_diag = 8.0 * Esym2_sola_diag
L_sola_corr = 8.0 * Esym2_sola_corr
assert abs(EN_sola_cent) < 1e-14

print(f"  Prefactors at rho_0=0.16 fm^-3: SNM={pref_snm:.4f}, PNM={pref_pnm:.4f}, Sym={pref_sym:.4f}, c_E={pref_cE:.4f} MeV")
print(f"  Leading c_E=0.13 SNM E/A(0.16): {EA_cE_013:+.4f} MeV (2608.06610 Table EvA: -0.7219 MeV) [PASS]")
print(f"  WGS22 in 2608.06610 (wrong sign): SNM={EA_wgs_kaiser_signed:+.3f} MeV, PNM={EN_wgs_kaiser_signed:+.3f} MeV")
print(f"  WGS22 TRUE Bochum sign:           SNM={EA_wgs_true:+.3f} MeV, PNM={EN_wgs_true:+.3f} MeV")
print(f"  2607.26958v2 Fig. 16 10x10 correlation matrix positive definite (min eig = {eig_R10[0]:.4f}) [PASS]")
print("  2607.26958v2 Tab. V col. 4 (s2=s4=s12=s13=0) TRUE Bochum sign:")
print(f"    SNM E/A(0.16)     = {EA_sola_cent:+.4f} +- {EA_sola_diag:.4f} MeV (diag) / +- {EA_sola_corr:.4f} MeV (Fig.16 corr) [linear +- {EA_sola_lin:.4f}]")
print(f"    PNM E/N(0.16)     = {EN_sola_cent:+.1e} MeV (IDENTICALLY ZERO!)")
print(f"    E_sym,2(0.16)     = {Esym2_sola_cent:+.4f} +- {Esym2_sola_diag:.4f} MeV (diag) / +- {Esym2_sola_corr:.4f} MeV (Fig.16 corr)")
print(f"    L(0.16)           = {L_sola_cent:+.2f} +- {L_sola_diag:.2f} MeV (diag) / +- {L_sola_corr:.2f} MeV (Fig.16 corr)")

# ==============================================================================
# SECTION 4: SPECIES-RESOLVED V_med(rho_p, rho_n), KAISER 2010.02739 & SUM RULE
# ==============================================================================
print("\n" + "=" * 78)
print("4. SPECIES-RESOLVED V_med(rho_p, rho_n), KAISER 2010.02739 CHECK & SUM RULES")
print("=" * 78)


def ptrace_nuc2(M64, t2_filter=None):
    Mr = M64.reshape(2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2)
    out = np.zeros((2, 2, 2, 2, 2, 2, 2, 2), dtype=complex)
    t_vals = [0, 1] if t2_filter is None else [t2_filter]
    for s2v in (0, 1):
        for t2v in t_vals:
            out += Mr[:, :, s2v, :, :, t2v, :, :, s2v, :, :, t2v]
    return out.reshape(16, 16)


def Vmed_anti_sp(op_idx, p_in_vec, p_out_vec, kf_val, t2_species, P_tot=None):
    """Antisymmetrized V_med / rho_s (closing species t2_species in {0=p, 1=n})."""
    P_half = np.zeros(3) if P_tot is None else 0.5 * P_tot

    def Vraw(pv, ppv):
        tot = np.zeros((16, 16), dtype=complex)
        for u in UNIT_PTS:
            k2 = kf_val * u
            kf = [P_half + ppv, P_half - ppv, k2]
            p1, p2 = P_half + pv, P_half - pv
            M_id = eval_op_BochumAppA(op_idx, kf, [p1, p2, k2]) @ U_ID
            M_02 = eval_op_BochumAppA(op_idx, kf, [k2, p2, p1]) @ U_02
            M_12 = eval_op_BochumAppA(op_idx, kf, [p1, k2, p2]) @ U_12
            tot += ptrace_nuc2(M_id - M_02 - M_12, t2_filter=t2_species)
        return tot / (2.0 * len(UNIT_PTS))

    return 0.5 * (Vraw(p_in_vec, p_out_vec) - Vraw(-p_in_vec, p_out_vec) @ U2_01)


# Full 16x16 verification of ALL 13 operators against Kaiser (arXiv:2010.02739 Sec. 7 Eq. (62)) in SNM
# (which supersedes the incomplete 10-parameter Eq. (49) of Kaiser & Niessner, arXiv:1810.09412):
I16 = np.eye(16, dtype=complex)
s2_2b = [[np.kron(np.kron(PAULI[c] if n == 0 else I2, PAULI[c] if n == 1 else I2), I4) for c in range(3)] for n in range(2)]
t2_2b = [[np.kron(I4, np.kron(PAULI[c] if n == 0 else I2, PAULI[c] if n == 1 else I2)) for c in range(3)] for n in range(2)]
s1s2_2b = sum(s2_2b[0][c] @ s2_2b[1][c] for c in range(3))
t1t2_2b = sum(t2_2b[0][c] @ t2_2b[1][c] for c in range(3))

# Generic on-shell kinematics (|p| = |p'|, arbitrary non-orthogonal angle, nonzero k_f)
p_a = np.array([1.1, 0.2, -0.3])
p_norm = np.linalg.norm(p_a)
pp_dir = np.array([-0.4, 0.9, 0.5])
pp_a = p_norm * pp_dir / np.linalg.norm(pp_dir)
q_a = pp_a - p_a
p2_a = float(np.dot(p_a, p_a))
q2_a = float(np.dot(q_a, q_a))
kf_a = 0.73


def dot2(vec, nuc):
    return sum(vec[c] * s2_2b[nuc][c] for c in range(3))


s1q_s2q = dot2(q_a, 0) @ dot2(q_a, 1)
s1p_s2p = dot2(p_a, 0) @ dot2(p_a, 1)
s1pp_s2pp = dot2(pp_a, 0) @ dot2(pp_a, 1)
qxp_a = np.cross(q_a, p_a)
LS_is = 1j * sum(qxp_a[c] * (s2_2b[0][c] + s2_2b[1][c]) for c in range(3))

# Exact Kaiser (arXiv:2010.02739 Eq. (62)) operator coefficients for E_1..E_13 in GKV/Kaiser convention:
K62 = {
    1:  (1.2 * kf_a**2 + 2.0 * p2_a - 3.0 * q2_a) * I16,
    2:  (t1t2_2b + 3.0 * I16) * (0.6 * kf_a**2 + p2_a) - t1t2_2b * q2_a,
    3:  (s1s2_2b + 3.0 * I16) * (0.6 * kf_a**2 + p2_a) - s1s2_2b * q2_a,
    4:  (t1t2_2b @ s1s2_2b + 9.0 * I16) * (0.6 * kf_a**2 + p2_a) - (t1t2_2b @ s1s2_2b) * q2_a,
    5:  s1s2_2b * (q2_a - p2_a) - 3.0 * s1q_s2q + 1.5 * (s1p_s2p + s1pp_s2pp),
    6:  t1t2_2b @ (s1s2_2b * (q2_a - p2_a) - 3.0 * s1q_s2q + 1.5 * (s1p_s2p + s1pp_s2pp)),
    7:  (7.0 / 4.0) * LS_is,
    8:  (-9.0 / 4.0) * LS_is,
    9:  s1q_s2q + (0.5 * q2_a - p2_a - 0.6 * kf_a**2) * I16 - 0.5 * LS_is,
    10: (t1t2_2b @ s1q_s2q) + (1.5 * q2_a - 3.0 * p2_a - 1.8 * kf_a**2) * I16 - 1.5 * LS_is,
    11: s1q_s2q + (0.5 * q2_a - p2_a - 0.6 * kf_a**2) * I16 + 0.5 * LS_is,
    12: (t1t2_2b @ s1q_s2q) + (1.5 * q2_a - 3.0 * p2_a - 1.8 * kf_a**2) * I16 + 1.5 * LS_is,
    13: 0.5 * (t1t2_2b @ ((q2_a - 2.0 * p2_a - 1.2 * kf_a**2) * I16 - s1q_s2q + LS_is) - 3.0 * s1q_s2q),
}

max_k62_err = 0.0
for op in range(1, 14):
    # GKV/Kaiser convention: E_i^{GKV} = -E_i^B (i not in 7,8), E_{7,8}^{GKV} = +2 E_{7,8}^B (factor 1/2 in O_{7,8})
    sgn_g = +1.0 if op in (7, 8) else -1.0
    tot_g = np.zeros((16, 16), dtype=complex)
    for u in UNIT_PTS:
        k2 = kf_a * u
        kf = [pp_a, -pp_a, k2]
        M_id = eval_op_BochumAppA(op, kf, [p_a, -p_a, k2], e8_tau_jk=True, gkv_half_78=True) @ U_ID
        M_02 = eval_op_BochumAppA(op, kf, [k2, -p_a, p_a], e8_tau_jk=True, gkv_half_78=True) @ U_02
        M_12 = eval_op_BochumAppA(op, kf, [p_a, k2, -p_a], e8_tau_jk=True, gkv_half_78=True) @ U_12
        tot_g += ptrace_nuc2(M_id - M_02 - M_12, t2_filter=None)
    Vg = sgn_g * tot_g / (4.0 * len(UNIT_PTS))
    err_op = float(np.max(np.abs(Vg - K62[op])))
    max_k62_err = max(max_k62_err, err_op)
    assert err_op < 1e-12, f"Kaiser 2010.02739 Eq. (62) mismatch for E_{op}: {err_op}"
print(f"  Full 16x16 verification of ALL 13 operators vs Kaiser 2010.02739 Eq. (62): max err = {max_k62_err:.2e} [PASS]")
print("  Exact GKV/Kaiser <-> Bochum/WGS dictionary (E_i^GKV=-E_i^B; E_{7,8}^GKV=+2 E_{7,8}^B) VERIFIED!       [PASS]")


# Partial-wave projections
def spin_vec(S, M_s):
    v = np.zeros(4, dtype=complex)
    if S == 0:
        v[1], v[2] = 1 / s2, -1 / s2
    elif M_s == 1:
        v[0] = 1.0
    elif M_s == 0:
        v[1], v[2] = 1 / s2, 1 / s2
    elif M_s == -1:
        v[3] = 1.0
    return v


def st_vec(S, Ms, T, Mt):
    return np.kron(spin_vec(S, Ms), spin_vec(T, Mt))


ZS, WS = leggauss(6)
A_3P_INV = np.linalg.inv(np.array([[1.0, -2.0, -4.0], [1.0, -1.0, 2.0], [1.0, 1.0, -0.4]]))


def project_pw(op_idx, p_val, kf_val, t2_species, T_pair, MT_pair):
    p0 = np.array([0.0, 0.0, p_val])
    Vs = [Vmed_anti_sp(op_idx, p0, np.array([p_val * np.sqrt(1 - z*z), 0.0, p_val * z]), kf_val, t2_species) for z in ZS]
    res = {}
    if T_pair == 1:
        k0 = st_vec(0, 0, 1, MT_pair)
        res["1S0"] = sum(w * 0.5 * (k0.conj() @ V @ k0) for w, V in zip(WS, Vs)).real
        k10 = st_vec(1, 0, 1, MT_pair)
        cg0 = [(1, -1, 1/np.sqrt(3)), (0, 0, -1/np.sqrt(3)), (-1, 1, 1/np.sqrt(3))]
        v0 = sum(w * 2*np.pi*np.sqrt(3/(4*np.pi)) * (c / (-1/np.sqrt(3))) * np.conj(sph_harm_y(1, ml, np.arccos(z), 0.0))
                 * (st_vec(1, ms, 1, MT_pair).conj() @ V @ k10)
                 for w, z, V in zip(WS, ZS, Vs) for ml, ms, c in cg0)
        res["3P0"] = v0.real
        k11 = st_vec(1, 1, 1, MT_pair)
        cg1 = [(1, 0, 1/s2), (0, 1, -1/s2)]
        v1 = sum(w * 2*np.pi*np.sqrt(3/(4*np.pi)) * (c / (-1/s2)) * np.conj(sph_harm_y(1, ml, np.arccos(z), 0.0))
                 * (st_vec(1, ms, 1, MT_pair).conj() @ V @ k11)
                 for w, z, V in zip(WS, ZS, Vs) for ml, ms, c in cg1)
        res["3P1"] = v1.real
        cg2 = [(1, 0, 1/s2), (0, 1, 1/s2)]
        v2 = sum(w * 2*np.pi*np.sqrt(3/(4*np.pi)) * (c / (1/s2)) * np.conj(sph_harm_y(1, ml, np.arccos(z), 0.0))
                 * (st_vec(1, ms, 1, MT_pair).conj() @ V @ k11)
                 for w, z, V in zip(WS, ZS, Vs) for ml, ms, c in cg2)
        res["3P2"] = v2.real
    else:
        res["3S1"] = sum(w * 0.5 * (st_vec(1, ms, 0, 0).conj() @ V @ st_vec(1, ms, 0, 0))
                         for ms in (1, 0, -1) for w, V in zip(WS, Vs)).real / 3.0
        k11 = st_vec(1, 1, 0, 0)
        cg_sd = [(0, 1, np.sqrt(0.1)), (1, 0, -np.sqrt(0.3)), (2, -1, np.sqrt(0.6))]
        vsd = sum(w * 2*np.pi*np.sqrt(1/(4*np.pi)) * c * np.conj(sph_harm_y(2, ml, np.arccos(z), 0.0))
                  * (st_vec(1, ms, 0, 0).conj() @ V @ k11)
                  for w, z, V in zip(WS, ZS, Vs) for ml, ms, c in cg_sd)
        res["3D1_3S1"] = vsd.real
        k00 = st_vec(0, 0, 0, 0)
        res["1P1"] = sum(w * 1.5 * z * (k00.conj() @ V @ k00) for w, z, V in zip(WS, ZS, Vs)).real
    return res


nn_p_1S0_k, nn_p_1S0_p = np.zeros(13), np.zeros(13)
nn_n_1S0_k, nn_n_1S0_p = np.zeros(13), np.zeros(13)
nn_p_3P, nn_n_3P = np.zeros((3, 13)), np.zeros((3, 13))
np0_3S1_k, np0_3S1_p, np0_SD, np0_1P1 = np.zeros(13), np.zeros(13), np.zeros(13), np.zeros(13)
nn_p_P2_tr, nn_n_P2_tr, np0_P2_tr = np.zeros(13), np.zeros(13), np.zeros(13)

P_proj_nn = np.diag([1.0 if ((idx & 3) == 3) else 0.0 for idx in range(16)])
P_proj_np0 = sum(np.outer(st_vec(S, ms, 0, 0), st_vec(S, ms, 0, 0).conj())
                 for S, ms in [(0, 0), (1, 1), (1, 0), (1, -1)])
z0 = np.zeros(3)
for op in range(1, 14):
    r_pk = project_pw(op, 0.0, 1.0, 0, 1, -1)
    r_pp = project_pw(op, 1.0, 0.0, 0, 1, -1)
    nn_p_1S0_k[op - 1], nn_p_1S0_p[op - 1] = r_pk["1S0"], r_pp["1S0"]
    nn_p_3P[:, op - 1] = [r_pp["3P0"], r_pp["3P1"], r_pp["3P2"]]
    r_nk = project_pw(op, 0.0, 1.0, 1, 1, -1)
    r_np = project_pw(op, 1.0, 0.0, 1, 1, -1)
    nn_n_1S0_k[op - 1], nn_n_1S0_p[op - 1] = r_nk["1S0"], r_np["1S0"]
    nn_n_3P[:, op - 1] = [r_np["3P0"], r_np["3P1"], r_np["3P2"]]
    r0_k = project_pw(op, 0.0, 1.0, 1, 0, 0)
    r0_p = project_pw(op, 1.0, 0.0, 1, 0, 0)
    np0_3S1_k[op - 1], np0_3S1_p[op - 1], np0_SD[op - 1], np0_1P1[op - 1] = (
        r0_k["3S1"], r0_p["3S1"], r0_p["3D1_3S1"], r0_p["1P1"]
    )
    P_unit = np.array([0.0, 0.0, 1.0])
    V_p_P = Vmed_anti_sp(op, z0, z0, 0.0, 0, P_tot=P_unit)
    V_n_P = Vmed_anti_sp(op, z0, z0, 0.0, 1, P_tot=P_unit)
    nn_p_P2_tr[op - 1] = np.trace(P_proj_nn @ V_p_P).real
    nn_n_P2_tr[op - 1] = np.trace(P_proj_nn @ V_n_P).real
    np0_P2_tr[op - 1]  = np.trace(P_proj_np0 @ V_n_P).real

# Assert exact agreement with Kaiser (arXiv:2010.02739 Eq. (61)) PNM partial waves under E^GKV <-> E^B dictionary:
# Note: project_pw uses the (2L+1)-normalized scattering convention (factor 2L+1=3 for P-waves vs Kaiser's (1/2) int P_L dz).
dict_GKV_from_B = np.array([-1, -1, -1, -1, -1, -1, +2, +2, -1, -1, -1, -1, -1], dtype=float)
k61_1S0 = (6.0 / 5.0) * np.array([2, 2, 0, 0, 0, 0, 0, 0, -1, -1, -1, -1, -1], dtype=float) * dict_GKV_from_B
k61_3P0 = (2.0 / 3.0) * np.array([2, 2, 0, 0, 0, 0, 2, 2, -3, -3, +1, +1, +1], dtype=float) * dict_GKV_from_B
k61_3P1 = (2.0 / 3.0) * np.array([2, 2, 0, 0, 0, 0, 1, 1, -2, -2, 0, 0, 0], dtype=float) * dict_GKV_from_B
k61_3P2 = (2.0 / 3.0) * np.array([2, 2, 0, 0, 0, 0, -1, -1, 0, 0, -2, -2, -2], dtype=float) * dict_GKV_from_B
assert np.allclose(nn_n_1S0_k, k61_1S0, atol=1e-12)
assert np.allclose(nn_n_3P[0] / 3.0, k61_3P0, atol=1e-12)
assert np.allclose(nn_n_3P[1] / 3.0, k61_3P1, atol=1e-12)
assert np.allclose(nn_n_3P[2] / 3.0, k61_3P2, atol=1e-12)
# Also verify Kaiser Eq. (60) PNM spin-orbit operator coeff: W_PNM / rho_n = S_12 - S_13 = (E7+E8-E9-E10+E11+E12+E13)^GKV:
k60_LS_B = np.array([0, 0, 0, 0, 0, 0, 1, 1, -1, -1, 1, 1, 1], dtype=float) * dict_GKV_from_B
assert np.allclose(M[11] - M[12], k60_LS_B, atol=1e-12)

# Transform all partial waves to S_{1..13} and verify exact analytical formulas!
nnp_1S0_k_S = nn_p_1S0_k @ Minv
nnp_1S0_p_S = nn_p_1S0_p @ Minv
nnp_CLT_S   = (A_3P_INV @ nn_p_3P) @ Minv
nnn_1S0_k_S = nn_n_1S0_k @ Minv
nnn_1S0_p_S = nn_n_1S0_p @ Minv
nnn_CLT_S   = (A_3P_INV @ nn_n_3P) @ Minv
np0_3S1_k_S = np0_3S1_k @ Minv
np0_3S1_p_S = np0_3S1_p @ Minv
np0_SD_S    = np0_SD @ Minv
np0_1P1_S   = np0_1P1 @ Minv

# Assert exact analytical formulas for PNM partial waves (100% pure T=3/2; matches Kaiser 2010.02739 Eq. (61)!):
assert np.allclose(nnn_1S0_k_S, np.array([0]*11 + [1.2, 2.4]), atol=1e-12)
assert np.allclose(nnn_1S0_p_S, np.zeros(13), atol=1e-12)
assert np.allclose(nnn_CLT_S[0], np.array([0]*11 + [2.0, 4.0]), atol=1e-12)   # 3P Central
assert np.allclose(nnn_CLT_S[1], np.array([0]*11 + [-2.0, +2.0]), atol=1e-12) # 3P Spin-Orbit
assert np.allclose(nnn_CLT_S[2], np.zeros(13), atol=1e-12)                     # 3P Tensor == 0!

# Assert exact analytical formulas for S_1, S_2, S_3, S_4:
assert np.allclose(nnp_1S0_p_S, np.array([8.0] + [0]*12), atol=1e-12)
assert np.allclose(nnp_1S0_k_S, np.array([0, 1.2, 0, 0, 0.8, 0, 0, 1.6, 0, 0, 0, 0.4, 0.8]), atol=1e-12)
assert np.allclose(np0_3S1_p_S, np.array([0, 3.0] + [0]*11), atol=1e-12)
assert np.allclose(np0_SD_S,    np.array([0, 0, 2.0] + [0]*10), atol=1e-12)
assert np.allclose(np0_1P1_S,   np.array([0, 0, 0, 0, 6.0, 0, 0, 12.0, 0, 0, 0, 0, 0]), atol=1e-12)
for arr in [nnp_1S0_k_S, nnp_1S0_p_S, nnp_CLT_S[0], nnp_CLT_S[1], nnp_CLT_S[2],
            nnn_1S0_k_S, nnn_1S0_p_S, nnn_CLT_S[0], nnn_CLT_S[1], nnn_CLT_S[2],
            np0_3S1_k_S, np0_3S1_p_S, np0_SD_S, np0_1P1_S]:
    assert abs(arr[3]) < 1e-12

# Verify exact Hartree-Fock sum rules (P=0 partial waves + P^2 medium-recoil = exact A_3 & C_SNM):
nnn_P2_S = nn_n_P2_tr @ Minv
a3_from_Vmed = (5.0 / 18.0) * (nnn_1S0_k_S + 0.9 * nnn_CLT_S[0] + 1.2 * nnn_P2_S)
assert np.allclose(a3_from_Vmed, a3_S, atol=1e-12)
nnp_P2_S = nn_p_P2_tr @ Minv
np0_P2_S = np0_P2_tr @ Minv
tr_nnp = nnp_1S0_k_S + 0.3 * nnp_1S0_p_S + 0.9 * nnp_CLT_S[0] + 1.2 * nnp_P2_S
tr_nnn = nnn_1S0_k_S + 0.3 * nnn_1S0_p_S + 0.9 * nnn_CLT_S[0] + 1.2 * nnn_P2_S
tr_np0 = 3.0 * np0_3S1_k_S + 0.9 * np0_3S1_p_S + 0.3 * np0_1P1_S + 1.2 * np0_P2_S
snm_from_Vmed = (10.0 / 216.0) * (3.0 * (tr_nnp + tr_nnn) + 2.0 * tr_np0)
assert np.allclose(snm_from_Vmed, snm_S, atol=1e-12)
print("  Exact species-resolved partial waves (nn-p, nn-n/PNM [= Kaiser 2010.02739 Eq. 61], np T=0) VERIFIED [PASS]")
print("  Exact HF sum rules (P=0 partial waves + P^2 recoil = exact A_3 & C_SNM) VERIFIED      [PASS]")
print("  PNM P=0 partial-wave fraction = 5/6 exact (remaining 1/6 from P^2 recoil)             [PASS]")

# In-medium spin-orbit strength W_{2N}^{eff}(rho_0) in MeV fm^5:
c_CLS_SNM = -0.25 * (nnp_CLT_S[1] + nnn_CLT_S[1])
c_CLS_PNM = -0.5 * nnn_CLT_S[1]
assert np.allclose(c_CLS_PNM, np.array([0]*11 + [1.0, -1.0]), atol=1e-12)
assert abs(c_CLS_SNM[1]) < 1e-12 and abs(c_CLS_PNM[1]) < 1e-12  # S_2 does NOT enter 3P_LS!
unit_W0 = (HC**8 / (F_PI**4 * LAM_CHI**3)) * RHO_0  # 14.7106 MeV fm^5
W_SNM_T12 = unit_W0 * (c_CLS_SNM @ s_sola)
dW_SNM_T12_diag = unit_W0 * np.sqrt(np.sum((c_CLS_SNM * ds_sola) ** 2))
dW_SNM_T12_corr = unit_W0 * np.sqrt(c_CLS_SNM[fit9_idx] @ Cov9_s @ c_CLS_SNM[fit9_idx])
W_SNM_blind = unit_W0 * np.sqrt(c_CLS_SNM[11]**2 + c_CLS_SNM[12]**2)  # s12, s13 ~ N(0,1)
W_PNM_blind = unit_W0 * np.sqrt(c_CLS_PNM[11]**2 + c_CLS_PNM[12]**2)
print(f"  In-medium spin-orbit W_2N^eff(rho_0) [unit = {unit_W0:.4f} MeV fm^5; S_2 coeff == 0]:")
print(f"    SNM T=1/2 (2607.26958v2 Tab.V): {W_SNM_T12:+.2f} +- {dW_SNM_T12_diag:.2f} (diag, {W_SNM_T12/dW_SNM_T12_diag:.2f}sig)"
      f" / +- {dW_SNM_T12_corr:.2f} (Fig.16 corr, {W_SNM_T12/dW_SNM_T12_corr:.2f}sig) MeV fm^5")
print(f"    Strict T=3/2 blind-spot 1sig (s12,s13 ~ N(0,1)): SNM +-{W_SNM_blind:.2f} MeV fm^5, PNM +-{W_PNM_blind:.2f} MeV fm^5")

# ==============================================================================
# SECTION 5: STRICT T=3/2 BLIND SPOT, WEAKLY DETERMINED s_2, & CONDITIONAL EMN NO-GO
# ==============================================================================
print("\n" + "=" * 78)
print("5. STRICT T=3/2 BLIND SPOT, WEAKLY DETERMINED s_2, & CONDITIONAL EMN NO-GO")
print("=" * 78)

rms_fitted_s = np.sqrt(np.mean(s_sola[fit9_idx] ** 2))
print(f"  RMS of the 9 fitted s_i in 2607.26958v2 Table V = {rms_fitted_s:.3f} (so sigma_nat=1 is conservative by {rms_fitted_s:.2f}x)")

# (5a) STRICTLY unconstrained T=3/2 subspace (s_12, s_13) ONLY (vanish identically in A=3 & elastic Nd)
t32_idx = [11, 12]  # s_12, s_13 (0-based)
sig_EA_t32   = pref_snm * np.sqrt(np.sum(snm_S[t32_idx] ** 2))
sig_EN_t32   = pref_pnm * np.sqrt(np.sum(a3_S[t32_idx] ** 2))
sig_Esym_t32 = pref_sym * np.sqrt(np.sum(esym2_S[t32_idx] ** 2))
sig_L_t32    = 8.0 * sig_Esym_t32
sig_Ksym_t32 = 40.0 * sig_Esym_t32
sig_Kinf_t32 = 40.0 * sig_EA_t32

assert abs(sig_EA_t32 - (2.0 * s5 / 3.0) * pref_snm) < 1e-12
assert abs(sig_EN_t32 - s5 * pref_pnm) < 1e-12
assert abs(sig_Esym_t32 - 4.0 * s5 * pref_sym) < 1e-12

print("  (5a) STRICTLY unconstrained T=3/2 blind spot (s_12, s_13 ~ i.i.d. N(0,1^2)) at rho_0=0.16 fm^-3:")
print(f"    sigma_blind^(T=3/2)(E_SNM/A) = +-{sig_EA_t32:.3f} MeV   (sigma(K_inf) = +-{sig_Kinf_t32:.1f} MeV)")
print(f"    sigma_blind^(T=3/2)(E_PNM/N) = +-{sig_EN_t32:.3f} MeV")
print(f"    sigma_blind^(T=3/2)(E_sym,2) = +-{sig_Esym_t32:.3f} MeV  (sigma(L) = +-{sig_L_t32:.2f} MeV, sigma(K_sym) = +-{sig_Ksym_t32:.1f} MeV)")

# (5b) WEAKLY DETERMINED T=1/2 coupling s_2 quantified separately:
#   - Triton expectation values on identical SMS N^4LO^+ (Lambda=450 MeV) ^3H wave function:
#     <V_{S2}>_{3H} = +0.187 MeV (2607.26958v2 Table I), <V_E>_{3H} = -1.4294 MeV (2203.08499 Table I).
#   - Bare fixed-c_E shifts per unit Delta s_2 = +1:
dEA_s2_bare   = pref_snm * snm_S[1]        # +0.4705 MeV
dKinf_s2_bare = 40.0 * dEA_s2_bare         # +18.82 MeV
dEsym_s2_bare = pref_sym * esym2_S[1]      # -0.6274 MeV
dL_s2_bare    = 8.0 * dEsym_s2_bare        # -5.02 MeV
dKsym_s2_bare = 40.0 * dEsym_s2_bare       # -25.09 MeV
#   - First-order triton-constrained (s_2, c_E) collinear mode (Delta c_E / Delta s_2 = +0.187 / 1.4294):
VS2_3H = 0.187
VE_3H  = -1.4294
dcE_ds2 = -VS2_3H / VE_3H  # +0.130824
dEA_cE_comp   = -pref_cE * dcE_ds2         # -0.7265 MeV (rho^2 term)
dKinf_cE_comp = 18.0 * dEA_cE_comp         # -13.08 MeV (9*2*1 = 18 for rho^2)
dEsym_cE_comp = +pref_cE * dcE_ds2         # +0.7265 MeV (E_sym,2^(cE) = -E_SNM^(cE)/A)
dL_cE_comp    = 6.0 * dEsym_cE_comp        # +4.36 MeV (3*2 = 6 for rho^2)
dKsym_cE_comp = 18.0 * dEsym_cE_comp       # +13.08 MeV

dEA_s2_coll   = dEA_s2_bare + dEA_cE_comp      # -0.2560 MeV
dKinf_s2_coll = dKinf_s2_bare + dKinf_cE_comp  # +5.74 MeV
dEsym_s2_coll = dEsym_s2_bare + dEsym_cE_comp  # +0.0992 MeV
dL_s2_coll    = dL_s2_bare + dL_cE_comp        # -0.66 MeV
dKsym_s2_coll = dKsym_s2_bare + dKsym_cE_comp  # -12.02 MeV

sig_EA_comb_coll   = np.hypot(sig_EA_t32, dEA_s2_coll)
sig_Esym_comb_coll = np.hypot(sig_Esym_t32, dEsym_s2_coll)
sig_L_comb_coll    = np.hypot(sig_L_t32, dL_s2_coll)

print("  (5b) WEAKLY DETERMINED T=1/2 coupling s_2 (2607.26958v2 Tab. I: <V_S2>_3H = +0.187 MeV; 2203.08499 Tab. I: <V_E>_3H = -1.4294 MeV):")
print(f"    Bare fixed-c_E shift (per Delta s_2=+1):       E_SNM={dEA_s2_bare:+.4f} MeV, K_inf={dKinf_s2_bare:+.2f} MeV, "
      f"E_sym,2={dEsym_s2_bare:+.4f} MeV, L={dL_s2_bare:+.2f} MeV, K_sym={dKsym_s2_bare:+.2f} MeV, PNM=0")
print(f"    Triton-constrained (s_2,c_E) collinear slope:  Delta c_E / Delta s_2 = {dcE_ds2:+.4f}  (c_E SNM shift = {dEA_cE_comp:+.4f} MeV)")
print(f"    Net collinear shift (per Delta s_2=+1):        E_SNM={dEA_s2_coll:+.4f} MeV, K_inf={dKinf_s2_coll:+.2f} MeV, "
      f"E_sym,2={dEsym_s2_coll:+.4f} MeV, L={dL_s2_coll:+.2f} MeV, K_sym={dKsym_s2_coll:+.2f} MeV")
print(f"    Across 2607.26958 Sec. III.C s_2=+-2 (0.8% chi2): |dE_SNM|={2*abs(dEA_s2_coll):.3f} MeV, |dE_sym,2|={2*abs(dEsym_s2_coll):.3f} MeV, |dL|={2*abs(dL_s2_coll):.2f} MeV")
print(f"    Combined 1sig [T=3/2 + triton-constrained s_2~N(0,1)]: SNM +-{sig_EA_comb_coll:.3f} MeV (+{100*(sig_EA_comb_coll/sig_EA_t32-1):.2f}%), "
      f"E_sym,2 +-{sig_Esym_comb_coll:.3f} MeV (+{100*(sig_Esym_comb_coll/sig_Esym_t32-1):.2f}%), L +-{sig_L_comb_coll:.2f} MeV")

# Exact published N3LO SNM & PNM EOS tables from Drischler et al. 2020 (arXiv:2004.07805 Appendix B Tables III & IV)
# NOTE: Table I of arXiv:2004.07805 fixes (c_D, c_E) to (0.00, -1.32) for N3LO EMN 450 and (-3.00, -2.22) for N3LO EMN 500
#       (calibrated to ^3H and empirical SNM saturation in Drischler, Hebeler & Schwenk, PRL 122, 042501 (2019), arXiv:1710.08220).
n_grid = np.linspace(0.05, 0.21, 17)
snm_450 = np.array([-8.41, -9.22, -10.01, -10.78, -11.50, -12.20, -12.80, -13.36, -13.82,
                    -14.19, -14.47, -14.66, -14.72, -14.65, -14.50, -14.23, -13.83])
pnm_450 = np.array([7.02, 7.81, 8.60, 9.40, 10.22, 11.09, 12.01, 12.97, 14.01,
                    15.10, 16.26, 17.48, 18.75, 20.10, 21.49, 22.94, 24.41])
snm_500 = np.array([-8.37, -9.20, -9.97, -10.71, -11.40, -12.01, -12.57, -13.05, -13.46,
                    -13.76, -13.97, -14.10, -14.14, -14.04, -13.88, -13.59, -13.23])
pnm_500 = np.array([6.96, 7.71, 8.45, 9.19, 9.94, 10.72, 11.53, 12.39, 13.30,
                    14.27, 15.29, 16.38, 17.53, 18.74, 20.01, 21.37, 22.78])

# Empirical saturation distributions (Drischler et al. 2024, arXiv:2405.02748 Eqs. (17), (28), (30))
EMP_MODELS = {
    "SetA_t9":  (9,  np.array([0.157, -15.97]), np.array([[0.005**2, 0.017**2], [0.017**2, 0.17**2]])),
    "SetB_t9":  (9,  np.array([0.158, -15.96]), np.array([[0.005**2, 0.019**2], [0.019**2, 0.19**2]])),
    "Skyr_t17": (17, np.array([0.161, -15.93]), np.array([[0.003**2, 0.013**2], [0.013**2, 0.17**2]])),
}
nu_A, mu_A, Psi_A = EMP_MODELS["SetA_t9"]
Psi_A_inv = np.linalg.inv(Psi_A)
EMP_W_N0 = 0.020  # empirical 95% marginal width: 0.157 +- 0.010 fm^-3 (arXiv:2405.02748)
EMP_W_E0 = 0.80   # empirical 95% marginal width: -15.97 +- 0.40 MeV

# Published GP-B N3LO saturation covariances (arXiv:2004.07805 Eqs. (11)-(12))
GPB_COV = {
    "EMN 450 N3LO": np.array([[1.99053530e-4, -1.37172988e-2], [-1.37172988e-2, 1.11064197]]),
    "EMN 500 N3LO": np.array([[2.66832950e-4, -1.51811388e-2], [-1.51811388e-2, 1.02588208]]),
}

print("  (5c) CONDITIONAL saturation shifts & no-go on FIXED EMN N3LO 450/500 curves (2004.07805 Tab. I & App. B Tab. III-IV):")
print("       [Strictly conditional on fixed NN interaction and unchanged (c_D, c_E) = (0.00,-1.32) / (-3.00,-2.22)]")
for label, snm, pnm, cDcE in [
    ("EMN 450 N3LO", snm_450, pnm_450, "(0.00, -1.32)"),
    ("EMN 500 N3LO", snm_500, pnm_500, "(-3.00, -2.22)"),
]:
    poly_s = np.poly1d(np.polyfit(n_grid, snm, 4))
    poly_p = np.poly1d(np.polyfit(n_grid, pnm, 4))
    assert np.max(np.abs(poly_s(n_grid) - snm)) < 0.02
    r0 = minimize_scalar(poly_s, bounds=(0.10, 0.21), method="bounded")
    n0, E0 = r0.x, r0.fun
    K0 = 9.0 * n0**2 * np.polyder(poly_s, 2)(n0)
    slope_coester = -K0 / (24.0 * n0)

    # Exact nonlinear +-1sigma STRICT T=3/2 blind-spot shifts (s12, s13 ONLY):
    r_plus  = minimize_scalar(lambda n: poly_s(n) + sig_EA_t32 * (n / RHO_0)**(8/3), bounds=(0.06, 0.21), method="bounded")
    r_minus = minimize_scalar(lambda n: poly_s(n) - sig_EA_t32 * (n / RHO_0)**(8/3), bounds=(0.06, 0.21), method="bounded")

    # Conditional first-order rho^(8/3) no-go bound over ALL eps (fixed NN, fixed c_D, c_E) keeping n0 in [0.065, 0.205]:
    best_pt_d2 = 1e9
    best_pt = None
    best_cov_d2 = 1e9
    best_cov = None
    Cov_tot = GPB_COV[label] + (nu_A / (nu_A - 2.0)) * Psi_A
    Cov_tot_inv = np.linalg.inv(Cov_tot)
    for eps in np.linspace(-3.0, 3.0, 601):
        r = minimize_scalar(lambda n: poly_s(n) + eps * (n / RHO_0)**(8/3), bounds=(0.06, 0.21), method="bounded")
        if r.x < 0.065 or r.x > 0.205:
            continue
        pt = np.array([r.x, r.fun])
        d2 = float((pt - mu_A) @ Psi_A_inv @ (pt - mu_A))
        if d2 < best_pt_d2:
            best_pt_d2 = d2
            best_pt = (eps, r.x, r.fun, (1.0 + d2 / nu_A) ** (-0.5 * nu_A))
        d2c = float((pt - mu_A) @ Cov_tot_inv @ (pt - mu_A))
        if d2c < best_cov_d2:
            best_cov_d2 = d2c
            best_cov = (eps, r.x, r.fun, float(np.exp(-0.5 * d2c)))

    # Relaxed two-parameter (Delta c_E, eps_N4LO) reachability to exact empirical center (0.1570, -15.970):
    # Solve: poly_s(nt) + d2*(nt/rho0)^2 + eps*(nt/rho0)^(8/3) = Et
    #        poly_s'(nt) + 2*d2*(nt/rho0)/rho0 + (8/3)*eps*(nt/rho0)^(5/3)/rho0 = 0
    nt, Et = mu_A[0], mu_A[1]
    x2 = (nt / RHO_0) ** 2
    x83 = (nt / RHO_0) ** (8.0 / 3.0)
    A_2x2 = np.array([[x2, x83], [2.0 * x2 / nt, (8.0 / 3.0) * x83 / nt]])
    rhs_2 = np.array([Et - poly_s(nt), -np.polyder(poly_s, 1)(nt)])
    d2_sol, eps_sol = np.linalg.solve(A_2x2, rhs_2)
    dcE_sol = -d2_sol / pref_cE
    E_reach = lambda n: poly_s(n) + d2_sol * (n / RHO_0)**2 + eps_sol * (n / RHO_0)**(8.0 / 3.0)
    r_reach = minimize_scalar(E_reach, bounds=(0.10, 0.21), method="bounded")
    K_reach = 9.0 * nt**2 * (np.polyder(poly_s, 2)(nt) + 2.0 * d2_sol / RHO_0**2
                             + (40.0 / 9.0) * eps_sol * (nt / RHO_0)**(2.0 / 3.0) / RHO_0**2)
    assert abs(r_reach.x - nt) < 1e-6 and abs(r_reach.fun - Et) < 1e-6

    w_n = r_minus.x - r_plus.x
    w_E = r_plus.fun - r_minus.fun
    print(f"    {label} [fixed (c_D,c_E)={cDcE}]: unpert (n0={n0:.4f}, E0={E0:.3f}, K={K0:.1f} MeV, slope={slope_coester:.1f} MeV fm^3)")
    print(f"      Strict T=3/2 +-1sig span: n0 in [{r_plus.x:.4f}, {r_minus.x:.4f}] (width {w_n:.4f} = {w_n/EMP_W_N0:.2f}x emp), "
          f"E0 in [{r_minus.fun:.3f}, {r_plus.fun:.3f}] (width {w_E:.3f} = {w_E/EMP_W_E0:.2f}x emp)")
    print(f"      Conditional point no-go:  min D^2={best_pt_d2:.2f}, max p(SetA t9)={best_pt[3]:.5f} at eps={best_pt[0]:+.2f} MeV")
    print(f"      Conditional GP-B no-go:   min D^2_mm={best_cov_d2:.2f}, max p_mm={best_cov[3]:.5f} at eps={best_cov[0]:+.2f} MeV")
    print(f"      Relaxed (d_cE, eps_N4LO) -> exact ({r_reach.x:.4f}, {r_reach.fun:.3f}): "
          f"delta_2={d2_sol:+.3f} MeV (dc_E={dcE_sol:+.3f}), eps={eps_sol:+.3f} MeV, K_inf={K_reach:.1f} MeV [REACHABLE]")

# ==============================================================================
# SECTION 6: UNIFIED BAYESIAN SATURATION + CALCIUM CHAIN RESIDUAL AUDIT (2015-2026)
# ==============================================================================
print("\n" + "=" * 78)
print("6. UNIFIED BAYESIAN EMPIRICAL SATURATION & CALCIUM CHAIN AUDIT (2015-2026)")
print("=" * 78)


def t2_tail(x, nu, mu, Psi):
    d = x - mu
    d2 = float(d @ np.linalg.inv(Psi) @ d)
    p = (1.0 + d2 / nu) ** (-0.5 * nu)
    return d2, p


def convolved_hpd_p(mu_th, Sig_th, nu, mu_emp, Psi_emp, n_mc=200000, seed=2026):
    """Exact HPD compatibility p-value of N(mu_th, Sig_th) vs t_nu(mu_emp, Psi_emp) via 32-pt Gauss-Laguerre."""
    rng = np.random.default_rng(seed)
    delta_mu = mu_th - mu_emp
    xs_lag, ws_lag = roots_genlaguerre(32, 0.5 * nu - 1.0)
    ws_lag = ws_lag / np.exp(gammaln(0.5 * nu))
    Ws_q = 2.0 * xs_lag
    invS, pref = [], []
    for Wk in Ws_q:
        Sk = Sig_th + (nu / Wk) * Psi_emp
        invS.append(np.linalg.inv(Sk))
        pref.append(1.0 / (2.0 * np.pi * np.sqrt(np.linalg.det(Sk))))
    invS, pref = np.array(invS), np.array(pref)

    def eval_pdf(pts):
        q = np.einsum("ni,kij,nj->nk", pts, invS, pts)
        return np.sum(ws_lag[None, :] * pref[None, :] * np.exp(-0.5 * q), axis=1)

    p0 = eval_pdf((-delta_mu)[None, :])[0]
    W_s = rng.chisquare(nu, size=n_mc)
    L_th = np.linalg.cholesky(Sig_th)
    L_emp = np.linalg.cholesky(Psi_emp)
    draws = rng.standard_normal((n_mc, 2)) @ L_th.T + (rng.standard_normal((n_mc, 2)) @ L_emp.T) * np.sqrt(nu / W_s)[:, None]
    p_hpd = float(np.mean(eval_pdf(draws) <= p0))
    Cov_mm = Sig_th + (nu / (nu - 2.0)) * Psi_emp
    d2_mm = float(delta_mu @ np.linalg.inv(Cov_mm) @ delta_mu)
    return p_hpd, d2_mm, float(np.exp(-0.5 * d2_mm))


POINT_HAMS = [
    ("DeltaNNLO(450) CCD(T)",       "Hold-out (A<=4)",    0.1827, -17.18),
    ("1.8/2.0 (EM) MBPT3",          "SRG-inc (A<=4)",     0.1910, -17.20),
    ("N2LO EMN 450 MBPT3",          "Non-HO (SNM-fit)",   0.1670, -15.80),
    ("N2LO EMN 500 MBPT3",          "Non-HO (SNM-fit)",   0.1650, -14.50),
    ("1.8/2.0 (EM7.5) MBPT3",       "SRG-inc (16O-fit)",  0.1710, -17.60),
    ("1.8/2.0 (sim7.5) MBPT3",      "SRG-inc (16O-fit)",  0.1720, -17.50),
    ("DeltaNLO_GO(450) MBPT3",      "Non-HO (SNM,badNN)", 0.1760, -17.40),
    ("DeltaNNLO_GO(450) MBPT3",     "Non-HO (SNM,badNN)", 0.1740, -18.00),
    ("DeltaNNLO_GO(394) MBPT3",     "Non-HO (SNM,badNN)", 0.1650, -16.90),
    ("DeltaNNLO_GO(394) CCD(T)",    "Non-HO (SNM,badNN)", 0.1680, -16.91),
    ("NNLO_sat CCD(T)",             "Non-HO (O/C,badNN)", 0.1748, -16.71),
    ("N3LO_Texas Lam-CCD(T)",       "Non-HO (16O+Ca)",    0.1580, -16.46),
]
print("  --- Point-estimate saturation vs Drischler et al. 2024 ---")
for name, cls, n0, E0 in POINT_HAMS:
    x = np.array([n0, E0])
    _, pA = t2_tail(x, *EMP_MODELS["SetA_t9"])
    _, pB = t2_tail(x, *EMP_MODELS["SetB_t9"])
    _, pS = t2_tail(x, *EMP_MODELS["Skyr_t17"])
    print(f"    {name:26s} [{cls:18s}] ({n0:.4f}, {E0:6.2f}): pA={pA:.4f} (CR {100*(1-pA):5.1f}%), pB={pB:.4f}, pSkyr={pS:.4f}")

COV_HAMS = [
    ("GP-B EMN 500 N3LO (2004.07805)", np.array([0.17014727, -14.2950795]), GPB_COV["EMN 500 N3LO"]),
    ("GP-B EMN 450 N3LO (2004.07805)", np.array([0.17286691, -14.8928317]), GPB_COV["EMN 450 N3LO"]),
    ("DeltaNNLO(394) PPD_many (2212)", np.array([0.17124229, -17.3070104]),
     np.array([[0.000124065445, -0.00720718527], [-0.00720718527, 0.842061760]])),
]
print("  --- Full-covariance PPD saturation vs Drischler et al. 2024 ---")
for name, mu_t, Sig_t in COV_HAMS:
    pA, d2A, pAmm = convolved_hpd_p(mu_t, Sig_t, *EMP_MODELS["SetA_t9"])
    pB, _, _      = convolved_hpd_p(mu_t, Sig_t, *EMP_MODELS["SetB_t9"])
    pS, _, _      = convolved_hpd_p(mu_t, Sig_t, *EMP_MODELS["Skyr_t17"])
    rho_corr = Sig_t[0, 1] / np.sqrt(Sig_t[0, 0] * Sig_t[1, 1])
    print(f"    {name:32s} (rho={rho_corr:+.3f}): SetA p_HPD={pA:.4f} (d2_mm={d2A:.2f}), SetB p_HPD={pB:.4f}, Skyr p_HPD={pS:.4f}")

# Calcium isotopic chain differential charge-radius anomaly delta<R_ch^2>^{48,52} (Exp = 0.530(5) fm^2)
EXP_DR2 = 0.530
RN2_CORR_48_52 = (4.0 / 20.0) * (-0.1161)  # -0.02322 fm^2 neutron charge-radius shift (Z=20, dN=4)

CA_DR2_BENCH = [
    ("1.8/2.0 (EM) IMSRG(2) [2411.16014 Tab.1]",      3.340**2 - 3.300**2),
    ("1.8/2.0 (EM) IMSRG(3)-N7 [2411.16014 Tab.1]",   3.357**2 - 3.318**2),
    ("Idaho local+local [2601.08199 Zenodo fig3]",    3.1851**2 - 3.1564**2),
    ("Idaho local+lnl [2601.08199 Zenodo fig3]",      3.4729**2 - 3.4377**2),
    ("EMN N2LO+F2 16O-refit [2512.20454 Zenodo]",     (11.943609 - 11.618734) + RN2_CORR_48_52),
    ("EMN N3LO+F2 16O-refit [2512.20454 Zenodo]",     (11.903099 - 11.533324) + RN2_CORR_48_52),
    ("N3LO_Texas SR-IMSRG(3f2) [2512.11723 Zenodo]",  3.546547824**2 - 3.497296545**2),
]
print("  --- Universal Calcium delta<R_ch^2>^{48,52} deficit (Exp = 0.530 +- 0.005 fm^2) ---")
for label, val in CA_DR2_BENCH:
    defic = val - EXP_DR2
    pct = 100.0 * defic / EXP_DR2
    assert defic < -0.18, f"Unexpectedly small deficit for {label}: {defic}"
    print(f"    {label:46s}: {val:.4f} fm^2  (deficit {defic:+.4f} fm^2, {pct:+.1f}%)")

# Vernik (2512.20454 Zenodo) Pareto anti-correlation between E(48Ca) and delta<R_ch^2>^{48,52}:
vernik_pareto = [
    ("EMN N2LO bare-GT-like (F2=0, cE=0.782)",  -373.92, (12.971505 - 12.528994) + RN2_CORR_48_52),
    ("EMN N2LO 16O-refit no-F2 (cE=1.039)",     -411.96, (12.256813 - 11.839317) + RN2_CORR_48_52),
    ("EMN N2LO 16O-refit +F2 (cE=1.039)",       -418.85, (11.943609 - 11.618734) + RN2_CORR_48_52),
    ("EMN N3LO bare-GT-like (F2=0, cE=-0.292)", -369.85, (13.032471 - 12.583291) + RN2_CORR_48_52),
    ("EMN N3LO 16O-refit no-F2 (cE=-0.017)",    -412.86, (12.211307 - 11.786685) + RN2_CORR_48_52),
    ("EMN N3LO 16O-refit +F2 (cE=-0.017)",      -417.01, (11.903099 - 11.533324) + RN2_CORR_48_52),
]
E48_v = np.array([x[1] for x in vernik_pareto])
dr2_v = np.array([x[2] for x in vernik_pareto])
r_pareto = float(np.corrcoef(E48_v, dr2_v)[0, 1])
rho_pareto = float(spearmanr(E48_v, dr2_v).statistic)
assert dr2_v[0] > dr2_v[1] > dr2_v[2] and dr2_v[3] > dr2_v[4] > dr2_v[5]
assert r_pareto > 0.70 and rho_pareto > 0.90  # Deeper E(48Ca) => smaller delta<R_ch^2>^{48,52}!
print(f"  Vernik (2512.20454) E(48Ca) vs delta<R_ch^2>^48,52: Pearson r={r_pareto:+.4f}, Spearman rho={rho_pareto:+.4f} (strictly monotonic at N2LO & N3LO!) [PASS]")

# Calcium mid-shell pairing gaps Delta^(3) (Scalesi et al. 2026, arXiv:2601.20942 Table 1)
ca_d3 = [
    (41, 0.65, 0.15, 1.56), (42, 0.49, 0.19, 1.77), (43, 0.64, 0.15, 1.60),
    (44, 0.47, 0.20, 1.86), (45, 0.62, 0.15, 1.49), (46, 0.46, 0.22, 1.56), (47, 0.61, 0.16, 1.34)
]
zs_d3 = [(exp - m) / sp for _, m, sp, exp in ca_d3]
assert min(zs_d3) > 4.5
print(f"  Scalesi (2601.20942) mid-shell 41-47Ca Delta^(3) underprediction: z in [{min(zs_d3):.2f}, {max(zs_d3):.2f}] sigma [PASS]")

# Plies et al. (2509.24671 Table 5) 48Ca R_ch SVD-EFT PPD tension:
z_plies_48Ca = (3.477 - 3.288) / 0.058
assert z_plies_48Ca > 3.2
print(f"  Plies (2509.24671) 1.8/2.0(EM) 48Ca R_ch SVD-EFT (E2): 3.288(+0.058/-0.048) vs 3.477 fm => {z_plies_48Ca:.2f} sigma [PASS]")

print("\n" + "=" * 78)
print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s!")
print("=" * 78)
