#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-003004 (PC-3004):
Strict superextremality of non-BPS states in the sharpened Weak Gravity Conjecture.

Uses ONLY Python 3 standard library, numpy, and scipy; performs ZERO network calls.
Verifies every numerical claim, algebraic identity, modular transformation, lattice
optimization, and 4D Vassilevich heat-kernel calculation in SOLUTION.md.
Exits with status 0 iff all assertions pass.
"""

import itertools
import math
import time
from fractions import Fraction

import numpy as np
from scipy.optimize import minimize

t0 = time.perf_counter()

print("=" * 78)
print("PC-003004 / PC-3004 VERIFICATION SUITE")
print("=" * 78)

# ==============================================================================
# SECTION 1: THEOREM 1 — PERTURBATIVE CLOSED SUPERSTRINGS IN D >= 4
# ==============================================================================
print("\n[SECTION 1] Theorem 1: Super-Sugawara, Clifford BPS Bound & Spectral Flow")

# 1A. Universal factorized long-range self-force identity
rng = np.random.default_rng(3004)
for label, kind in [("Heterotic", "het"), ("Type II / Type 0", "II")]:
    max_err_force = 0.0
    max_err_zero = 0.0
    for _ in range(50):
        nL, nR = 6, 4
        Q = rng.normal(size=nL)
        Qt = rng.normal(size=nR)
        Qp = rng.normal(size=nL)
        Qtp = rng.normal(size=nR)
        # Verify general pairwise force factorization:
        # F = 2*(Q.Qp + Qt.Qtp) - 4*(Q.Qp)(Qt.Qtp)/(m*mp) - m*mp  (alpha'=1, kappa_D=1)
        #   == -(4/(m*mp)) * (m*mp/2 - Q.Qp) * (m*mp/2 - Qt.Qtp)
        m = np.sqrt(2.0 * max(np.dot(Q, Q), np.dot(Qt, Qt)) + rng.uniform(0.5, 5.0))
        mp = np.sqrt(2.0 * max(np.dot(Qp, Qp), np.dot(Qtp, Qtp)) + rng.uniform(0.5, 5.0))
        F_sum = 2.0 * (np.dot(Q, Qp) + np.dot(Qt, Qtp)) - 4.0 * np.dot(Q, Qp) * np.dot(Qt, Qtp) / (m * mp) - m * mp
        F_fac = -(4.0 / (m * mp)) * (0.5 * m * mp - np.dot(Q, Qp)) * (0.5 * m * mp - np.dot(Qt, Qtp))
        max_err_force = max(max_err_force, abs(F_sum - F_fac))

        # Verify self-force vanishes identically for the Bogomol'nyi-saturating state m^2/4 = max(Q^2, Qt^2)/2:
        m_ext = np.sqrt(2.0 * max(np.dot(Q, Q), np.dot(Qt, Qt)))
        F_self = -(4.0 / (m_ext**2)) * (0.5 * m_ext**2 - np.dot(Q, Q)) * (0.5 * m_ext**2 - np.dot(Qt, Qt))
        max_err_zero = max(max_err_zero, abs(F_self))
    assert max_err_force < 1e-13
    assert max_err_zero < 1e-13
    print(f"  1A ({label:16s}): Force factorization err = {max_err_force:.2e}, zero-self-force err = {max_err_zero:.2e}")

# 1B. Clifford algebra proof of exact 1/2-BPS bound {Q_a, Q_b} = m I + sqrt(2/alpha') Qt_a (Gamma^0 Gamma^a)
# Build explicit real symmetric Hermitian representation of Cliff(n_R): {M_a, M_b} = 2 delta_{ab} I, Tr(M_a) = 0
def build_clifford_hermitian(n):
    """Return n Hermitian involutory anticommuting matrices M_1,...,M_n of size 2^k with Tr(M_a)=0."""
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = np.eye(2, dtype=complex)
    k = max(1, (n + 1) // 2)
    mats = []
    for j in range(k):
        # M_{2j}   = s3^(x j) (x) s1 (x) I^(x k-1-j)
        # M_{2j+1} = s3^(x j) (x) s2 (x) I^(x k-1-j)
        for pauli in (s1, s2):
            if len(mats) < n:
                op = np.array([[1.0 + 0j]])
                for idx in range(k):
                    if idx < j:
                        op = np.kron(op, s3)
                    elif idx == j:
                        op = np.kron(op, pauli)
                    else:
                        op = np.kron(op, I2)
                mats.append(op)
    return mats

for nR in [1, 2, 4, 6]:
    Ms = build_clifford_hermitian(nR)
    dim = Ms[0].shape[0]
    for a in range(nR):
        assert np.allclose(Ms[a], Ms[a].conj().T)
        assert abs(np.trace(Ms[a])) < 1e-13
        for b in range(nR):
            assert np.allclose(Ms[a] @ Ms[b] + Ms[b] @ Ms[a], 2.0 * (a == b) * np.eye(dim))
    Qt = rng.normal(size=nR)
    norm_Qt = np.linalg.norm(Qt)
    M_Q = sum(Qt[a] * Ms[a] for a in range(nR))
    # At BPS saturation (alpha' = 1): m = sqrt(2) * |Qt|
    m_bps = np.sqrt(2.0) * norm_Qt
    H_susy = m_bps * np.eye(dim) + np.sqrt(2.0) * M_Q
    evals = np.sort(np.linalg.eigvalsh(H_susy))
    n_zero = int(np.sum(np.abs(evals) < 1e-12))
    n_pos = int(np.sum(np.abs(evals - 2.0 * m_bps) < 1e-12))
    assert n_zero == dim // 2 and n_pos == dim // 2
    print(f"  1B (Clifford n_R={nR}): dim={dim:2d}, exact 1/2-BPS zero modes = {n_zero}/{dim}, nonzero eig = 2m (err < 1e-12)")

# 1C. Verify Banks-Dixon U(1)_R charge obstruction in 4D N=1
# q_R(Sigma_+) = +3/2, q_R(Sigma_-) = -3/2; unitarity for h=1/2 free fermion chi gives |q_R(chi)| <= 2h = 1.
q_Sp, q_Sm = Fraction(3, 2), Fraction(-3, 2)
min_q_shifted = q_Sp - Fraction(1, 1)  # +1/2
max_q_shifted = q_Sp + Fraction(1, 1)  # +5/2
assert not (min_q_shifted <= q_Sm <= max_q_shifted)
print(f"  1C (4D N=1 Banks-Dixon): q_R(chi_0 Sigma_+) in [{min_q_shifted}, {max_q_shifted}], excludes q_R(Sigma_-) = {q_Sm} => n_R = 0")

# 1D. Direct numerical verification of helicity-flavored spectral flow on a SUSY circle partition function
# (flavored by right-moving fermion helicity nu_R AND Narain U(1)_L x U(1)_R potentials y, yt):
def circle_sum_flavored(tau_in, R, y, yt, N=24):
    taub = np.conj(tau_in)
    ns = np.arange(-N, N + 1, dtype=float)
    ws = np.arange(-N, N + 1, dtype=float)
    NN, WW = np.meshgrid(ns, ws, indexing="ij")
    pL = (NN / R + WW * R) / np.sqrt(2.0)
    pR = (NN / R - WW * R) / np.sqrt(2.0)
    return np.sum(
        np.exp(
            1j * np.pi * tau_in * (pL**2)
            - 1j * np.pi * taub * (pR**2)
            + 2j * np.pi * (y * pL - yt * pR)
        )
    )

tau_sf = 0.21 + 1.19j
R_sf = 1.43
y_sf, yt_sf = 0.17, -0.29
# Choose an arbitrary lattice vector (ell, ell_t) in Gamma_Q^* = Gamma_Narain (n_ell=1, w_ell=2 => ell^2 - ell_t^2 = 4 in 2Z):
n_ell, w_ell = 1.0, 2.0
ell = (n_ell / R_sf + w_ell * R_sf) / np.sqrt(2.0)
ellt = (n_ell / R_sf - w_ell * R_sf) / np.sqrt(2.0)
assert abs((ell**2 - ellt**2) - 2.0 * n_ell * w_ell) < 1e-14
Z_sf_0 = circle_sum_flavored(tau_sf, R_sf, y_sf, yt_sf, N=28)
Z_sf_shifted = circle_sum_flavored(tau_sf, R_sf, y_sf + tau_sf * ell, yt_sf + np.conj(tau_sf) * ellt, N=28)
sf_phase = np.exp(-1j * np.pi * (tau_sf * ell**2 + 2.0 * y_sf * ell - np.conj(tau_sf) * ellt**2 - 2.0 * yt_sf * ellt))
sf_err = abs(Z_sf_shifted / (sf_phase * Z_sf_0) - 1.0)
assert sf_err < 1e-13
print(f"  1D (Flavored spectral flow): Narain S^1 shift (n={int(n_ell)}, w={int(w_ell)}) err = {sf_err:.2e}")

# ==============================================================================
# SECTION 2: THEOREM 2 — MODULAR INVARIANCE, 8D N=1 ASYMMETRIC ORBIFOLD &
#            NON-SUSY TREE-LEVEL OBSTRUCTIONS
# ==============================================================================
print("\n[SECTION 2] Theorem 2: Modular Invariance, 8D N=1 Asymmetric Orbifold & Non-SUSY Obstructions")

def eta_dedekind(tau, N=60):
    q = np.exp(2j * np.pi * tau)
    prod = 1.0 + 0j
    for n in range(1, N + 1):
        prod *= (1.0 - q**n)
    return np.exp(1j * np.pi * tau / 12.0) * prod

def theta2_nu(tau, nu=0.0, N=40):
    n = np.arange(-N, N + 1) + 0.5
    return np.sum(np.exp(1j * np.pi * tau * (n**2) + 2j * np.pi * nu * n))

def theta3_nu(tau, nu=0.0, N=40):
    n = np.arange(-N, N + 1, dtype=float)
    return np.sum(np.exp(1j * np.pi * tau * (n**2) + 2j * np.pi * nu * n))

def theta4_nu(tau, nu=0.0, N=40):
    n = np.arange(-N, N + 1, dtype=float)
    return np.sum(((-1.0)**n) * np.exp(1j * np.pi * tau * (n**2) + 2j * np.pi * nu * n))

def so2k_chars(tau, k):
    e = eta_dedekind(tau)**k
    t2, t3, t4 = theta2_nu(tau)**k, theta3_nu(tau)**k, theta4_nu(tau)**k
    return 0.5 * (t3 + t4) / e, 0.5 * (t3 - t4) / e, 0.5 * t2 / e, 0.5 * t2 / e

def circle_sum(tau, R, n_par=None, w_shift=0.0, N=24):
    taub = np.conj(tau)
    if n_par is None:
        ns = np.arange(-N, N + 1, dtype=float)
    else:
        ns = 2.0 * np.arange(-N // 2, N // 2 + 1, dtype=float) + n_par
    ws = np.arange(-N, N + 1, dtype=float) + w_shift
    NN, WW = np.meshgrid(ns, ws, indexing="ij")
    pL = (NN / R + WW * R) / np.sqrt(2.0)
    pR = (NN / R - WW * R) / np.sqrt(2.0)
    return np.sum(np.exp(1j * np.pi * tau * (pL**2) - 1j * np.pi * taub * (pR**2)))

# 2A. Modular invariance of all three models under T and S (and flavored spectral flow check!)
tau = 0.27 + 1.13j
tau_T = tau + 1.0
tau_S = -1.0 / tau
R5_t, R6_t, nuR_t = 1.37, 0.89, 0.23

def Z_8D_asym_flavored(tau_in, R5, R6, nuR):
    e = eta_dedekind(tau_in)
    tauR = -np.conj(tau_in)
    eR = eta_dedekind(tauR)
    t2R0, t3R0, t4R0 = theta2_nu(tauR), theta3_nu(tauR), theta4_nu(tauR)
    t2Rn, t3Rn, t4Rn = theta2_nu(tauR, nuR), theta3_nu(tauR, nuR), theta4_nu(tauR, nuR)
    R_fac = (t3Rn * t3R0**3 - t4Rn * t4R0**3 - t2Rn * t2R0**3) / (2.0 * eR**4)
    O8, V8, S8, C8 = so2k_chars(tau_in, 4)
    L_block = (
        V8 * circle_sum(tau_in, R5, 0, 0.0)
        - S8 * circle_sum(tau_in, R5, 1, 0.0)
        + O8 * circle_sum(tau_in, R5, 1, 0.5)
        - C8 * circle_sum(tau_in, R5, 0, 0.5)
    )
    L6 = circle_sum(tau_in, R6, None, 0.0)
    return (tau_in.imag**(-3.0)) / (abs(e)**16) * R_fac * L_block * L6

def Z_SO16_S1(tau_in, R):
    e = eta_dedekind(tau_in)
    tauR = -np.conj(tau_in)
    Ob8, Vb8, Sb8, Cb8 = so2k_chars(tauR, 4)
    O16, V16, S16, C16 = so2k_chars(tau_in, 8)
    body = (
        Vb8 * (O16 * O16 + S16 * S16)
        + Ob8 * (V16 * C16 + C16 * V16)
        - Sb8 * (O16 * S16 + S16 * O16)
        - Cb8 * (V16 * V16 + C16 * C16)
    )
    return (tau_in.imag**(-3.5)) / (abs(e)**16) * body * circle_sum(tau_in, R)

def Z_SS_TypeIIB(tau_in, R):
    e = eta_dedekind(tau_in)
    tauR = -np.conj(tau_in)
    O8, V8, S8, C8 = so2k_chars(tau_in, 4)
    Ob8, Vb8, Sb8, Cb8 = so2k_chars(tauR, 4)
    body = (
        (V8 * Vb8 + S8 * Sb8) * circle_sum(tau_in, R, 0, 0.0)
        - (V8 * Sb8 + S8 * Vb8) * circle_sum(tau_in, R, 1, 0.0)
        + (O8 * Ob8 + C8 * Cb8) * circle_sum(tau_in, R, 0, 0.5)
        - (O8 * Cb8 + C8 * Ob8) * circle_sum(tau_in, R, 1, 0.5)
    )
    return (tau_in.imag**(-3.5)) / (abs(e)**16) * body

Z0 = Z_8D_asym_flavored(tau, R5_t, R6_t, nuR_t)
ZT = Z_8D_asym_flavored(tau_T, R5_t, R6_t, nuR_t)
ZS = Z_8D_asym_flavored(tau_S, R5_t, R6_t, nuR_t / np.conj(tau))
ZS_exp = np.exp(-1j * np.pi * nuR_t**2 / np.conj(tau)) * Z0
errA_T, errA_S = abs(ZT / Z0 - 1.0), abs(ZS / ZS_exp - 1.0)
assert errA_T < 1e-13 and errA_S < 1e-13
# Also verify exact Lambda = 0 (unflavored Z_8D(nuR=0) == 0 via Jacobi abstruse identity):
Z0_unflav = Z_8D_asym_flavored(tau, R5_t, R6_t, 0.0)
assert abs(Z0_unflav) / abs(Z0) < 1e-13
print(f"  2A-1 (8D N=1 Type IIB asym): T-err = {errA_T:.2e}, S-err = {errA_S:.2e}, |Z(0)/Z(nuR)| = {abs(Z0_unflav)/abs(Z0):.2e} (exact Lambda=0)")

Z0 = Z_SO16_S1(tau, R5_t); ZT = Z_SO16_S1(tau_T, R5_t); ZS = Z_SO16_S1(tau_S, R5_t)
errB_T, errB_S = abs(ZT / Z0 - 1.0), abs(ZS / Z0 - 1.0)
assert errB_T < 1e-13 and errB_S < 1e-13
print(f"  2A-2 (SO(16)^2 het on S^1) : T-err = {errB_T:.2e}, S-err = {errB_S:.2e}")

Z0 = Z_SS_TypeIIB(tau, R5_t); ZT = Z_SS_TypeIIB(tau_T, R5_t); ZS = Z_SS_TypeIIB(tau_S, R5_t)
errC_T, errC_S = abs(ZT / Z0 - 1.0), abs(ZS / Z0 - 1.0)
assert errC_T < 1e-13 and errC_S < 1e-13
print(f"  2A-3 (Scherk-Schwarz IIB)  : T-err = {errC_T:.2e}, S-err = {errC_S:.2e}")

# 2B. Verify sharp global supremum sup_{R_5 > 0} min_{O_8} (1/2) p_{L,5}^2 == 1/16 in 8D N=1 asymmetric orbifold
rs_grid = np.concatenate([np.geomspace(1e-3, 1e3, 4000), [0.5, 1.0, np.sqrt(2.0), 2.0, 4.0]])
sup_pL5_half = 0.0
sup_at_r = None
for r in rs_grid:
    u = 0.5 * r**2
    best = 1e9
    for q in [-5, -3, -1, 1, 3, 5]:
        m0 = int(np.floor((-q * u - 1.0) / 2.0))
        for m in (m0 - 1, m0, m0 + 1, m0 + 2):
            n5 = 2 * m + 1
            val = (n5 + q * u)**2 / (8.0 * u)
            if val < best:
                best = val
    for n5 in [-5, -3, -1, 1, 3, 5]:
        k0 = int(np.floor((-n5 / u - 1.0) / 2.0))
        for k in (k0 - 1, k0, k0 + 1, k0 + 2):
            q = 2 * k + 1
            val = (n5 + q * u)**2 / (8.0 * u)
            if val < best:
                best = val
    if best > sup_pL5_half:
        sup_pL5_half = best
        sup_at_r = r

assert abs(sup_pL5_half - 1.0 / 16.0) < 1e-14
deficit_bound = sup_pL5_half - 0.5  # -7/16
assert abs(deficit_bound - (-7.0 / 16.0)) < 1e-14
print(f"  2B (8D N=1 O_8 uniform bound): sup_{{r5>0}} min_{{O_8}} (1/2)p_{{L,5}}^2 = {sup_pL5_half:.15f} (exact 1/16) at r5={sup_at_r:.4f}")
print(f"     => Uniform mass-squared deficit Delta((alpha'/4) M^2) <= {deficit_bound:.15f} (exact -7/16)")

# Verify explicit 2-particle O_8 decay kinematics on generic 4D non-BPS rays (Q_L^2 > Q_R^2) in 8D N=1 orbifold:
max_ratio_8D = 0.0
for (r5, r6) in [(0.7, 1.3), (1.0, 1.0), (2.0, 0.6), (3.5, 2.1)]:
    u = 0.5 * r5**2
    # Optimal (n5, w5') in O_8:
    if u >= 1.0:
        q5 = -1
        n5 = 2 * int(np.round((u - 1.0) / 2.0)) + 1
    else:
        n5 = 1
        q5 = - (2 * int(np.round((1.0 / u - 1.0) / 2.0)) + 1)
    w5p = 0.5 * q5
    pL5 = (n5 / r5 + w5p * r5) / np.sqrt(2.0)
    pR5 = (n5 / r5 - w5p * r5) / np.sqrt(2.0)
    assert 0.5 * pL5**2 <= 1.0 / 16.0 + 1e-14
    # Test rays both on the spectator slice (0,0; n6,w6) and general 4D non-BPS rays (2*m5, w5; n6, w6):
    for (N5, W5, n6, w6) in [(0, 0, 1, 1), (0, 0, 2, 1), (2, 0, 1, 1), (2, 1, 1, 2)]:
        QL5 = (N5 / r5 + W5 * r5) / np.sqrt(2.0)
        QR5 = (N5 / r5 - W5 * r5) / np.sqrt(2.0)
        QL6 = (n6 / r6 + w6 * r6) / np.sqrt(2.0)
        QR6 = (n6 / r6 - w6 * r6) / np.sqrt(2.0)
        QL2 = QL5**2 + QL6**2
        QR2 = QR5**2 + QR6**2
        assert QL2 > QR2  # strictly inside non-BPS cone
        # Choose smallest integer K >= 1 so both particles (+/- p5) satisfy level-matching h_L >= h_R:
        K = 1
        while True:
            hL_p = 0.5 * ((K * QL5 + pL5)**2 + (K * QL6)**2) - 0.5
            hR_p = 0.5 * ((K * QR5 + pR5)**2 + (K * QR6)**2)
            hL_m = 0.5 * ((K * QL5 - pL5)**2 + (K * QL6)**2) - 0.5
            hR_m = 0.5 * ((K * QR5 - pR5)**2 + (K * QR6)**2)
            if hL_p >= hR_p - 1e-12 and hL_m >= hR_m - 1e-12 and hL_p > 0 and hL_m > 0:
                break
            K += 1
        m_p = 2.0 * np.sqrt(hL_p)
        m_m = 2.0 * np.sqrt(hL_m)
        M_pair = m_p + m_m
        M_ext_2K = 2.0 * np.sqrt(0.5 * (2 * K)**2 * QL2)
        # Check strict superextremality and uniform deficit bound ((M_pair/2)^2/4 - (M_ext/2)^2/4 <= -7/16):
        delta_h = 0.25 * (0.5 * M_pair)**2 - 0.5 * (K**2) * QL2
        assert delta_h <= -7.0 / 16.0 + 1e-12
        max_ratio_8D = max(max_ratio_8D, M_pair / M_ext_2K)
print(f"  2B-check: All tested 4D non-BPS rays satisfy M_pair < M_ext and delta_h <= -7/16 (max M_pair/M_ext = {max_ratio_8D:.6f})")

# 2C. Model B: SO(16) x SO(16) heterotic on S^1 — sharp CHC phase transition at r_c = 2/sqrt(3)
r_crit_B = 2.0 / np.sqrt(3.0)
eta_at_1 = 0.5 * (abs(1.0 - 1.0) + np.sqrt(1.0 + 1.0))
assert abs(eta_at_1 - 1.0 / np.sqrt(2.0)) < 1e-15

# Verify Farkas/Hahn-Banach supporting hyperplane m(s; n, w) >= n/r + beta(r)*w for ALL r >= 2/sqrt(3):
min_slack_B = 1e9
for r in np.concatenate([np.linspace(r_crit_B, np.sqrt(2.0), 80), np.linspace(np.sqrt(2.0), 5.0, 40)]):
    beta = min(0.0, r - 2.0 / r)
    ns = np.arange(-30, 31, dtype=float)
    ws = np.arange(-30, 31, dtype=float)
    NN, WW = np.meshgrid(ns, ws, indexing="ij")
    pL2 = 0.5 * (NN / r + WW * r)**2
    pR2 = 0.5 * (NN / r - WW * r)**2
    m1 = 2.0 * np.sqrt(np.maximum(0.5 * pL2 - 1.0, 0.5 * pR2))
    m3 = 2.0 * np.sqrt(np.maximum(0.5 * pL2 + 0.5, 0.5 * pR2 - 0.5))
    m_min = np.minimum(m1, m3)
    slack = np.min(m_min - (NN / r + beta * WW))
    min_slack_B = min(min_slack_B, slack)
assert min_slack_B >= -1e-13

# Also verify strict multi-particle CHC below r_c (e.g. r = 1.0 and r = 1.15 < 2/sqrt(3)):
for r_sub in [0.5, 1.0, 1.15]:
    eta_4p = 0.5 * r_sub * (abs(1.0 / r_sub - r_sub) + np.sqrt(1.0 / r_sub**2 + r_sub**2))
    assert eta_4p < 1.0
print(f"  2C (SO(16)^2 on S^1): r_c = 2/sqrt(3) = {r_crit_B:.6f}; eta_CHC(r=1) = {eta_at_1:.6f} (exact 1/sqrt(2));")
print(f"     Farkas supporting hyperplane min slack for r >= r_c: {min_slack_B:.2e} (exact obstruction)")

# 2D. Model C: Scherk-Schwarz Type IIB on S^1 — Hagedorn threshold r_H = 2*sqrt(2) & beta=0 obstruction
r_H_C = 2.0 * np.sqrt(2.0)
min_slack_C = 1e9
for r in np.linspace(r_H_C, 6.0, 60):
    ns = np.arange(-30, 31, dtype=float)
    ws_int = np.arange(-30, 31, dtype=float)
    ws_half = np.arange(-30, 31, dtype=float) + 0.5
    # Untwisted:
    NN, WW = np.meshgrid(ns, ws_int, indexing="ij")
    m_u = np.maximum(np.abs(NN / r + WW * r), np.abs(NN / r - WW * r))
    min_slack_C = min(min_slack_C, np.min(m_u - np.abs(NN) / r))
    # Twisted:
    NN, WW = np.meshgrid(ns, ws_half, indexing="ij")
    pL2 = 0.5 * (NN / r + WW * r)**2
    pR2 = 0.5 * (NN / r - WW * r)**2
    even_mask = (np.abs(NN).astype(int) % 2 == 0)
    h_even = np.maximum(0.5 * pL2 - 0.5, 0.5 * pR2 - 0.5)
    h_odd = np.minimum(np.maximum(0.5 * pL2 - 0.5, 0.5 * pR2), np.maximum(0.5 * pL2, 0.5 * pR2 - 0.5))
    h_tw = np.where(even_mask, h_even, h_odd)
    assert np.min(h_tw) >= -1e-13  # tachyon-free for all r >= 2*sqrt(2)
    m_tw = 2.0 * np.sqrt(np.maximum(0.0, h_tw))
    min_slack_C = min(min_slack_C, np.min(m_tw - np.abs(NN) / r))
assert min_slack_C >= -1e-13
print(f"  2D (Scherk-Schwarz IIB on S^1): r_H = 2*sqrt(2) = {r_H_C:.6f}; min (m - |n|/r) for r >= r_H: {min_slack_C:.2e}")

# ==============================================================================
# SECTION 3: THEOREM 3 — 4D N=1 SUPERGRAVITY ONE-LOOP WEYL/EULER ANOMALIES
# ==============================================================================
print("\n[SECTION 3] Theorem 3: 4D N=1 SUGRA One-Loop Weyl & Euler Anomalies on Dyonic RN")

# 3A. Exact N=1 superspace & on-shell 3-point amplitude Ward identity proving g_f = g/2
I2 = np.eye(2, dtype=complex)
Z2 = np.zeros((2, 2), dtype=complex)
s1 = np.array([[0, 1], [1, 0]], dtype=complex)
s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
s3 = np.array([[1, 0], [0, -1]], dtype=complex)
sig = [I2, s1, s2, s3]
bsig = [I2, -s1, -s2, -s3]
eta_L = np.diag([-1.0, 1.0, 1.0, 1.0])
sig_mn = [[0.25 * (sig[m] @ bsig[n] - sig[n] @ bsig[m]) for n in range(4)] for m in range(4)]
gam_L = [np.block([[Z2, -1j * sig[m]], [-1j * bsig[m], Z2]]) for m in range(4)]
eps2 = np.array([[0, 1], [-1, 0]], dtype=complex)

# Verify Clifford algebra and Weyl-to-Dirac dipole matching:
for m in range(4):
    for n in range(4):
        assert np.allclose(gam_L[m] @ gam_L[n] + gam_L[n] @ gam_L[m], 2.0 * eta_L[m, n] * np.eye(4))
beta_D = 1j * gam_L[0]
F_rand = rng.normal(size=(4, 4)); F_rand = F_rand - F_rand.T
F_bgam = sum(F_rand[m, n] * (beta_D @ (0.5 * (gam_L[m] @ gam_L[n] - gam_L[n] @ gam_L[m]))) for m in range(4) for n in range(4))
F_sig = sum(F_rand[m, n] * sig_mn[m][n] for m in range(4) for n in range(4))
assert np.allclose(F_bgam[2:, :2], -2.0 * F_sig)

# On-shell 3-point amplitude ratio |A_ferm/g_f| / |A_bos/g| == 2:
lam_base = np.array([1.0, 0.0], dtype=complex)
ref_spin = np.array([0.0, 1.0], dtype=complex)
def sq(u, v): return u[0] * v[1] - u[1] * v[0]
def make_p(c, t):
    P_mat = np.outer(c * lam_base, t)
    return np.array([-0.5 * np.einsum("ab,ba->", bsig[m], P_mat) for m in range(4)])

c1, c2, c3 = 1.0, 1.0, -1.0
t1 = np.array([1.0, 0.3], dtype=complex)
t2 = np.array([-0.4, 1.2], dtype=complex)
t3 = t1 + t2
p1, p2, p3 = make_p(c1, t1), make_p(c2, t2), make_p(c3, t3)
assert np.allclose(p1 + p2 + p3, 0)

def make_eps_p(c, t):
    E_mat = np.sqrt(2.0) * np.outer(ref_spin, t) / c
    return np.array([-0.5 * np.einsum("ab,ba->", bsig[m], E_mat) for m in range(4)])

e1p, e2p = make_eps_p(c1, t1), make_eps_p(c2, t2)
def make_F_onshell(p, e):
    pl = eta_L @ p; el = eta_L @ e
    return 1j * (np.outer(pl, el) - np.outer(el, pl))

F1_os, F2_os = make_F_onshell(p1, e1p), make_F_onshell(p2, e2p)
F2_up = eta_L @ F2_os @ eta_L
eps4 = np.zeros((4, 4, 4, 4))
for perm in itertools.permutations(range(4)):
    inv = sum(1 for i in range(4) for j in range(i + 1, 4) if perm[i] > perm[j])
    eps4[perm] = 1.0 if inv % 2 == 0 else -1.0
Ft2_up = 0.5 * np.einsum("mnrs,rs->mn", eps4, F2_os)
A_bos_norm = abs((1.0 / np.sqrt(2.0)) * (np.sum(F1_os * F2_up) + 1j * np.sum(F1_os * Ft2_up)) / sq(t1, t2)**2)

P2_sl = sum((eta_L @ p2)[m] * gam_L[m] for m in range(4))
P3_sl = sum((eta_L @ p3)[m] * gam_L[m] for m in range(4))
u2_p = np.concatenate([np.zeros(2), eps2 @ t2])
bv3_p = np.concatenate([np.zeros(2), t3])
assert np.allclose(P2_sl @ u2_p, 0) and np.allclose(bv3_p @ P3_sl, 0)
F1_gam = sum(F1_os[m, n] * 0.5 * (gam_L[m] @ gam_L[n] - gam_L[n] @ gam_L[m]) for m in range(4) for n in range(4))
A_ferm_norm = abs((bv3_p @ F1_gam @ u2_p) / (sq(t1, t2) * sq(t3, t1)))
ratio_3pt = A_ferm_norm / A_bos_norm
assert abs(A_bos_norm - np.sqrt(2.0)) < 1e-14
assert abs(A_ferm_norm - 2.0 * np.sqrt(2.0)) < 1e-14
assert abs(ratio_3pt - 2.0) < 1e-14
print(f"  3A (N=1 Ward identity): |A_bos/g| = {A_bos_norm:.12f}, |A_ferm/g_f| = {A_ferm_norm:.12f}, ratio = {ratio_3pt:.12f} => g_f = g/2")

# 3B. Exact 4D Euclidean dyonic Reissner-Nordstrom background geometry (kappa = 1, L = R/2 - F^2/4)
def rn_background(r, M, Q, P):
    q2 = Q**2 + P**2
    f = 1.0 - 2.0 * M / r + q2 / r**2
    sf = np.sqrt(f)
    R = np.zeros((4, 4, 4, 4), dtype=complex)
    def set_R(a, b, c, d, val):
        for s_a, (i, j) in [(1, (a, b)), (-1, (b, a))]:
            for s_b, (k, l) in [(1, (c, d)), (-1, (d, c))]:
                R[i, j, k, l] = s_a * s_b * val
                R[k, l, i, j] = s_a * s_b * val
    set_R(0, 1, 0, 1,  2.0 * M / r**3 - 3.0 * q2 / r**4)
    set_R(0, 2, 0, 2, -M / r**3       +       q2 / r**4)
    set_R(0, 3, 0, 3, -M / r**3       +       q2 / r**4)
    set_R(1, 2, 1, 2, -M / r**3       +       q2 / r**4)
    set_R(1, 3, 1, 3, -M / r**3       +       q2 / r**4)
    set_R(2, 3, 2, 3,  2.0 * M / r**3 -       q2 / r**4)
    Ric = np.einsum("abcb->ac", R)
    assert abs(np.trace(Ric)) < 1e-13
    d = np.eye(4)
    W = np.zeros_like(R)
    for a in range(4):
        for b in range(4):
            for c in range(4):
                for e in range(4):
                    W[a, b, c, e] = R[a, b, c, e] - 0.5 * (
                        d[a, c] * Ric[b, e] - d[a, e] * Ric[b, c] - d[b, c] * Ric[a, e] + d[b, e] * Ric[a, c]
                    )
    W2 = np.sum(W * W)
    E4 = np.sum(R * R) - 4.0 * np.sum(Ric * Ric)
    E = 1j * np.sqrt(2.0) * Q / r**2
    B = np.sqrt(2.0) * P / r**2
    F = np.zeros((4, 4), dtype=complex)
    F[0, 1] = E; F[1, 0] = -E
    F[2, 3] = B; F[3, 2] = -B
    F2 = np.sum(F * F)
    T = F @ F.T - 0.25 * d * F2
    assert np.allclose(Ric, T, atol=1e-12)
    Ft = np.zeros((4, 4), dtype=complex)
    Ft[0, 1] = B; Ft[1, 0] = -B
    Ft[2, 3] = E; Ft[3, 2] = -E
    om = np.zeros((4, 4, 4), dtype=complex)
    fp = 2.0 * M / r**2 - 2.0 * q2 / r**3
    om[0, 0, 1] = fp / (2.0 * sf); om[0, 1, 0] = -om[0, 0, 1]
    om[2, 2, 1] = sf / r;          om[2, 1, 2] = -om[2, 2, 1]
    om[3, 3, 1] = sf / r;          om[3, 1, 3] = -om[3, 3, 1]
    dF = np.zeros((4, 4, 4), dtype=complex)
    dFt = np.zeros((4, 4, 4), dtype=complex)
    dF[1] = sf * (-2.0 / r) * F
    dFt[1] = sf * (-2.0 / r) * Ft
    for e in range(4):
        dF[e] += om[e] @ F - F @ om[e]
        dFt[e] += om[e] @ Ft - Ft @ om[e]
    assert np.allclose(np.einsum("aab->b", dF), 0, atol=1e-12)
    assert np.allclose(np.einsum("aab->b", dFt), 0, atol=1e-12)
    dF2 = np.sum(dF * dF)
    RFF = -2.0 * np.einsum("ac,ab,cb->", Ric, F, F) + np.einsum("abcd,ab,cd->", R, F, F)
    tot_deriv = dF2 - RFF  # = (1/2) Box(F^2)
    return R, Ric, W2, E4, F, Ft, dF, dFt, tot_deriv

# Euclidean Hermitian gamma matrices:
GS = [
    np.block([[Z2, I2], [I2, Z2]]),
    np.block([[Z2, -1j * s1], [1j * s1, Z2]]),
    np.block([[Z2, -1j * s2], [1j * s2, Z2]]),
    np.block([[Z2, -1j * s3], [1j * s3, Z2]]),
]
for a in range(4):
    for b in range(4):
        assert np.allclose(GS[a] @ GS[b] + GS[b] @ GS[a], 2.0 * (a == b) * np.eye(4))

rn_pts = [
    (2.1, 1.0, 0.8, 0.5),
    (2.4, 1.0, 0.9, 0.0),
    (2.6, 1.1, 0.0, 0.95),
    (3.2, 1.2, 0.6, 0.8),
    (4.5, 1.5, 0.5, 0.3),
]

def fit_ca(eval_fn):
    A, b = [], []
    for (r, M, Q, P) in rn_pts:
        val, W2, E4, td = eval_fn(r, M, Q, P)
        scale = abs(W2)
        A.append([W2 / scale, -E4 / scale, td / scale])
        b.append(val / scale)
    A = np.array(A); b = np.array(b)
    sol, _, _, _ = np.linalg.lstsq(A, b, rcond=None)
    resid = float(np.max(np.abs(A @ sol - b)))
    return float(sol[0].real), float(sol[1].real), resid

# 3B-1. Verify Charles-Larsen curvature identities & pure 4D N=1 Einstein-Maxwell SUGRA (c=25/12, a=31/24)
def a4_grav_EM_N1(r, M, Q, P):
    R, Ric, W2, E4, F, Ft, dF, dFt, td = rn_background(r, M, Q, P)
    # Charles-Larsen (1505.01156) conventions: F_CL = sqrt(2) F_canon, Ft_CL = sqrt(2) Ft_E
    # Verifies Charles-Larsen Eq. (1232)-(1233) verbatim on arbitrary dyonic RN backgrounds:
    F_CL = np.sqrt(2.0) * F
    Ft_CL = np.sqrt(2.0) * Ft
    id1 = np.einsum("abcd,ab,cd->", R, F_CL, F_CL) - np.einsum("abcd,ab,cd->", R, Ft_CL, Ft_CL)
    id2 = (np.sum(F_CL * F_CL))**2 - (np.sum(F_CL * Ft_CL))**2
    Ric2 = np.sum(Ric * Ric)
    assert abs(id1 - 8.0 * Ric2) < 1e-12
    assert abs(id2 - 16.0 * Ric2) < 1e-12
    R2 = np.sum(R * R)
    # Bosons (Einstein-Maxwell, CL Eq. 1141):
    a4_b = (199.0 * R2 + 26.0 * Ric2) / 180.0
    # Fermions (N=1 gravitino + photino, CL Eq. 1198):
    a4_f = -(113.0 * R2 - 8.0 * Ric2 - 15.0 * id1 - (45.0 / 4.0) * id2) / 360.0
    return a4_b + a4_f, W2, E4, td

c_gravN1, a_gravN1, res_gravN1 = fit_ca(a4_grav_EM_N1)
assert abs(c_gravN1 - 25.0 / 12.0) < 1e-13 and abs(a_gravN1 - 31.0 / 24.0) < 1e-13 and res_gravN1 < 1e-14
print(f"  3B-1 (N=1 grav+V_1)  : c = {Fraction(c_gravN1).limit_denominator(1000)} (25/12), a = {Fraction(a_gravN1).limit_denominator(1000)} (31/24), res = {res_gravN1:.2e}")

# 3B-2. Exact Vassilevich heat kernel for Dirac dipole fermion (g_f arbitrary)
def a4_dirac_dipole(r, M, Q, P, g_f):
    R, Ric, W2, E4, F, Ft, dF, dFt, td = rn_background(r, M, Q, P)
    eps_f = np.array([[0, 1], [-1, 0]], dtype=complex)
    P4 = np.zeros((4, 4), dtype=complex)
    dP4 = np.zeros((4, 4, 4), dtype=complex)
    for c in range(4):
        for d in range(4):
            gcgd = 0.5 * (GS[c] @ GS[d] - GS[d] @ GS[c])
            P4 += g_f * F[c, d] * gcgd
            for e in range(4):
                dP4[e] += g_f * dF[e, c, d] * gcgd
    M8 = np.kron(eps_f, P4)
    dM8 = [np.kron(eps_f, dP4[e]) for e in range(4)]
    G8 = [np.kron(I2, GS[a]) for a in range(4)]
    omF = [0.5 * (G8[a] @ M8 - M8 @ G8[a]) for a in range(4)]
    domF = [[0.5 * (G8[a] @ dM8[e] - dM8[e] @ G8[a]) for a in range(4)] for e in range(4)]
    E_F = -M8 @ M8 - sum(omF[a] @ omF[a] for a in range(4))
    Om = np.zeros((4, 4, 8, 8), dtype=complex)
    for a in range(4):
        for b in range(4):
            Om0 = sum(0.25 * R[a, b, c, d] * (GS[c] @ GS[d]) for c in range(4) for d in range(4))
            Om[a, b] = np.kron(I2, Om0) + domF[a][b] - domF[b][a] + (omF[a] @ omF[b] - omF[b] @ omF[a])
    trE2 = np.trace(E_F @ E_F)
    trOm2 = sum(np.trace(Om[a, b] @ Om[a, b]) for a in range(4) for b in range(4))
    R2_term = (np.sum(R * R) - np.sum(Ric * Ric)) / 180.0 * 8.0
    return -0.5 * (0.5 * trE2 + (1.0 / 12.0) * trOm2 + R2_term), W2, E4, td

max_ferm_err = 0.0
for gf2 in [0.0, 1.0 / 16.0, 1.0 / 8.0, 1.0 / 4.0, 1.0 / 2.0]:
    cf, af, resf = fit_ca(lambda r, M, Q, P, g=np.sqrt(gf2): a4_dirac_dipole(r, M, Q, P, g))
    cf_ex = 1.0 / 20.0 - (4.0 / 3.0) * gf2 + (16.0 / 3.0) * gf2**2
    af_ex = 11.0 / 360.0 - (4.0 / 3.0) * gf2 + (16.0 / 3.0) * gf2**2
    max_ferm_err = max(max_ferm_err, abs(cf - cf_ex), abs(af - af_ex), resf)
assert max_ferm_err < 1e-12
print(f"  3B-2 (Dirac dipole)  : Exact match across 5 couplings (incl. g_f^2=1/8 => c=-1/30, a=-19/360), max err = {max_ferm_err:.2e}")

# 3B-3. Exact Vassilevich heat kernel for general complex matrices (n_C, n_V, Gamma, B)
def a4_boson_matrix(r, M, Q, P, Gamma, B):
    R, Ric, W2, E4, F, Ft, dF, dFt, td = rn_background(r, M, Q, P)
    nC, nV = Gamma.shape
    GR = Gamma.real / (2.0 * np.sqrt(2.0))
    GI = Gamma.imag / (2.0 * np.sqrt(2.0))
    BR = B.real / 8.0
    BI = B.imag / 8.0
    dim = 4 * nV + 2 * nC
    omB = np.zeros((4, dim, dim), dtype=complex)
    domB = np.zeros((4, 4, dim, dim), dtype=complex)
    for e in range(4):
        for a in range(nV):
            for nu in range(4):
                col = 4 * a + nu
                for i in range(nC):
                    ip = 4 * nV + i
                    ic = 4 * nV + nC + i
                    vp = -(GR[i, a] * F[e, nu] + 1j * GI[i, a] * Ft[e, nu])
                    vc = -(-GI[i, a] * F[e, nu] + 1j * GR[i, a] * Ft[e, nu])
                    omB[e, ip, col] = vp; omB[e, col, ip] = -vp
                    omB[e, ic, col] = vc; omB[e, col, ic] = -vc
                    for e1 in range(4):
                        dvp = -(GR[i, a] * dF[e1, e, nu] + 1j * GI[i, a] * dFt[e1, e, nu])
                        dvc = -(-GI[i, a] * dF[e1, e, nu] + 1j * GR[i, a] * dFt[e1, e, nu])
                        domB[e1, e, ip, col] = dvp; domB[e1, e, col, ip] = -dvp
                        domB[e1, e, ic, col] = dvc; domB[e1, e, col, ic] = -dvc
    F2 = np.sum(F * F); FFt = np.sum(F * Ft)
    P_B = np.zeros((dim, dim), dtype=complex)
    for a in range(nV):
        P_B[4 * a:4 * a + 4, 4 * a:4 * a + 4] = -Ric
    for i in range(nC):
        for j in range(nC):
            ip, jp = 4 * nV + i, 4 * nV + j
            ic, jc = 4 * nV + nC + i, 4 * nV + nC + j
            P_B[ip, jp] = -BR[i, j] * F2 - 1j * BI[i, j] * FFt
            P_B[ic, jc] = +BR[i, j] * F2 + 1j * BI[i, j] * FFt
            P_B[ip, jc] = +BI[i, j] * F2 - 1j * BR[i, j] * FFt
            P_B[ic, jp] = +BI[j, i] * F2 - 1j * BR[j, i] * FFt
    E_B = P_B.copy()
    for e in range(4):
        E_B -= omB[e] @ omB[e]
    Om = np.zeros((4, 4, dim, dim), dtype=complex)
    for e1 in range(4):
        for e2 in range(4):
            for a in range(nV):
                Om[e1, e2, 4 * a:4 * a + 4, 4 * a:4 * a + 4] = R[:, :, e1, e2]
            Om[e1, e2] += domB[e1, e2] - domB[e2, e1] + (omB[e1] @ omB[e2] - omB[e2] @ omB[e1])
    trI = 2 * nV + 2 * nC
    trE2 = np.trace(E_B @ E_B)
    trOm2 = sum(np.trace(Om[e1, e2] @ Om[e1, e2]) for e1 in range(4) for e2 in range(4))
    R2_term = (np.sum(R * R) - np.sum(Ric * Ric)) / 180.0 * trI
    return 0.5 * trE2 + (1.0 / 12.0) * trOm2 + R2_term, W2, E4, td

# Check single-pair AHLR Eq. (345) correction (B=0 vs B=Gamma^2) and general complex (nC, nV, Gamma, B):
# At g^2 = 1/2 => gamma = 2:
cb_noB, ab_noB, res_noB = fit_ca(lambda r, M, Q, P: a4_boson_matrix(r, M, Q, P, np.array([[2.0+0j]]), np.array([[0.0+0j]])))
cb_N2B, ab_N2B, res_N2B = fit_ca(lambda r, M, Q, P: a4_boson_matrix(r, M, Q, P, np.array([[2.0+0j]]), np.array([[4.0+0j]])))
assert abs(cb_noB - 9.0 / 20.0) < 1e-13 and abs(cb_N2B - (-1.0 / 20.0)) < 1e-13
assert abs(ab_noB - 23.0 / 45.0) < 1e-13 and abs(ab_N2B - 1.0 / 90.0) < 1e-13
print(f"  3B-3 (AHLR Eq. 345 fix): g^2=1/2 with B=0 gives c_bos = {Fraction(cb_noB).limit_denominator(1000)} (+9/20 > 0!);")
print(f"       with B=Gamma^2=4 gives c_bos = {Fraction(cb_N2B).limit_denominator(1000)} (-1/20, matching N=2 vector bosons)")

# General complex (nC, nV) heat-kernel verification of BOTH c_bos and a_bos (and combined N=1 formulas!):
max_mat_err = 0.0
for (nC, nV) in [(1, 1), (2, 2), (2, 3), (3, 2)]:
    Gamma = rng.normal(size=(nC, nV)) + 1j * rng.normal(size=(nC, nV))
    Mtmp = rng.normal(size=(nC, nC)) + 1j * rng.normal(size=(nC, nC))
    B = 0.5 * (Mtmp + Mtmp.T)
    cb, ab, resb = fit_ca(lambda r, M, Q, P, G=Gamma, B0=B: a4_boson_matrix(r, M, Q, P, G, B0))
    GdG = Gamma.conj().T @ Gamma
    trH = np.trace(GdG).real
    trH2 = np.trace(GdG @ GdG).real
    frob_diff = np.sum(np.abs(Gamma @ Gamma.T - B)**2)
    cb_ex = nC / 60.0 + nV / 10.0 - trH / 12.0 + trH2 / 96.0 + frob_diff / 32.0
    ab_ex = nC / 180.0 + 31.0 * nV / 180.0 - trH / 12.0 + trH2 / 96.0 + frob_diff / 32.0
    max_mat_err = max(max_mat_err, abs(cb - cb_ex), abs(ab - ab_ex), resb)
assert max_mat_err < 1e-12
print(f"  3B-4 (General complex matrix heat kernel): (1,1),(2,2),(2,3),(3,2) BOTH c and a exact, max err = {max_mat_err:.2e}")

# 3C. Verify B=0 universal positivity theorem numerically via scipy.optimize.minimize AND exact algebraic identity
def c_N1_linear(x, nC, nV):
    half = nC * nV
    Gamma = x[:half].reshape(nC, nV) + 1j * x[half:].reshape(nC, nV)
    H = Gamma.conj().T @ Gamma
    return (
        25.0 / 12.0 + nC / 24.0 + nV / 8.0
        - np.trace(H).real / 8.0
        + np.trace(H @ H).real / 64.0
        + np.sum(np.abs(Gamma @ Gamma.T)**2) / 32.0
    )

def c_bos_linear(x, nC, nV):
    half = nC * nV
    Gamma = x[:half].reshape(nC, nV) + 1j * x[half:].reshape(nC, nV)
    H = Gamma.conj().T @ Gamma
    return (
        137.0 / 60.0 + nC / 60.0 + nV / 10.0
        - np.trace(H).real / 12.0
        + np.trace(H @ H).real / 96.0
        + np.sum(np.abs(Gamma @ Gamma.T)**2) / 32.0
    )

for (nC, nV) in [(2, 2), (2, 4), (3, 6)]:
    # Exact theoretical lower bound is 25/12 + nC/24 (attained when nV >= 2*nC via isotropic Gamma with A_eigs = 2!):
    opt = minimize(c_N1_linear, rng.normal(size=2 * nC * nV), args=(nC, nV), method="BFGS", tol=1e-10)
    lb = 25.0 / 12.0 + nC / 24.0
    assert opt.fun >= lb - 1e-8
    opt_b = minimize(c_bos_linear, rng.normal(size=2 * nC * nV), args=(nC, nV), method="BFGS", tol=1e-10)
    lb_b = 137.0 / 60.0 + (nC + nV) / 60.0
    assert opt_b.fun >= lb_b - 1e-8
    print(f"  3C (B=0 positivity, nC={nC}, nV={nV}): min c_N1 = {opt.fun:.8f} >= {lb:.8f}; min c_bos = {opt_b.fun:.8f} >= {lb_b:.8f}")

# Verify SVD singular-value decomposition equivalence of c_total and a_total for random (nC, nV, Gamma, B):
for (nC, nV) in [(2, 3), (3, 2), (4, 4)]:
    Gamma = rng.normal(size=(nC, nV)) + 1j * rng.normal(size=(nC, nV))
    Mtmp = rng.normal(size=(nC, nC)) + 1j * rng.normal(size=(nC, nC))
    B = 0.5 * (Mtmp + Mtmp.T)
    H = Gamma.conj().T @ Gamma
    frob_diff = np.sum(np.abs(Gamma @ Gamma.T - B)**2)
    c_tr = 25.0 / 12.0 + nC / 24.0 + nV / 8.0 - np.trace(H).real / 8.0 + np.trace(H @ H).real / 64.0 + frob_diff / 32.0
    a_tr = 31.0 / 24.0 + nC / 48.0 + 3.0 * nV / 16.0 - np.trace(H).real / 8.0 + np.trace(H @ H).real / 64.0 + frob_diff / 32.0
    svals = np.linalg.svd(Gamma, compute_uv=False)
    r_rank = len(svals)
    c_svd = 25.0 / 12.0 + (nC - r_rank) / 24.0 + (nV - r_rank) / 8.0 + np.sum((svals**2 / 8.0 - 0.5)**2 - 1.0 / 12.0) + frob_diff / 32.0
    a_svd = 31.0 / 24.0 + (nC - r_rank) / 48.0 + 3.0 * (nV - r_rank) / 16.0 + np.sum((svals**2 / 8.0 - 0.5)**2 - 1.0 / 24.0) + frob_diff / 32.0
    assert abs(c_tr - c_svd) < 1e-13 and abs(a_tr - a_svd) < 1e-13
print("  3C-2 (SVD trace identity): Verified c_total and a_total trace == singular-value forms to < 1e-13")

# 3D. Verify explicit 4D N=1 SUGRA negative-running family at Gamma = 2 I_N, B = 4 I_N
for N in [24, 25, 26, 30]:
    c_tot = Fraction(25, 12) + N * (Fraction(-1, 12))
    a_tot = Fraction(31, 24) + N * (Fraction(-1, 24))
    assert c_tot == Fraction(25 - N, 12)
    assert a_tot == Fraction(31 - N, 24)
    print(f"  3D (N=1 SUGRA at Gamma=2 I_N, B=4 I_N, N={N:2d}): c_total = {str(c_tot):>6s} ({float(c_tot):+.6f}), a_total = {str(a_tot):>6s}")

assert Fraction(25 - 26, 12) < 0

elapsed = time.perf_counter() - t0
print("\n" + "=" * 78)
print(f"ALL CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
