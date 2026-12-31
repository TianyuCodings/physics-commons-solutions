#!/usr/bin/env python3
"""
Verification script for PC-001672 (Revision of Issue #12720):
"When does fixing the graph approximate Thiemann's Euclidean constraint?"

Uses ONLY Python 3 standard library + numpy (no network calls).
Reproduces and verifies every analytical theorem, rational identity,
rescaling-invariant 4th-order ratio, canonical non-degenerate state definition,
and numerical result reported in SOLUTION.md against:
  - Guedes, Mena Marugan, Muller, Vidotto (Phys. Rev. D 112, 026024, 2025;
    arXiv:2412.20272, companion arXiv:2412.20257, & GC_canonicalLQG.nb)
  - Assanioussi & Zeiss (arXiv:2608.31152, 2026)

Every eigenvector is extracted from strictly non-degenerate eigenvalues of the
oriented volume operator Q (with canonical Perron-Frobenius phase convention
c_{i_min} > 0) or explicit basis/parity states, guaranteeing bit-for-bit
reproducibility across all LAPACK/BLAS backends.

Exits with code 0 iff all assertions pass.
"""

import math
import time
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
import numpy as np


# ==============================================================================
# PART 0: EXACT SU(2) RECOUPLING (3j, 6j, 9j), ORIENTED VOLUME Q, & OPERATORS
# ==============================================================================

_MAX_FACT = 2000
_LOG_FACT = [0.0] * (_MAX_FACT + 1)
for _k in range(2, _MAX_FACT + 1):
    _LOG_FACT[_k] = _LOG_FACT[_k - 1] + math.log(_k)


def _ensure_fact(n):
    global _MAX_FACT
    if n > _MAX_FACT:
        for k in range(_MAX_FACT + 1, n + 1):
            _LOG_FACT.append(_LOG_FACT[-1] + math.log(k))
        _MAX_FACT = n


def _tri_2j(a, b, c):
    if a < 0 or b < 0 or c < 0 or ((a + b + c) & 1):
        return False
    return (a + b >= c) and (a + c >= b) and (b + c >= a)


@lru_cache(maxsize=None)
def _tri_coeff_log(a, b, c):
    s = (a + b + c) // 2
    _ensure_fact(s + 1)
    return 0.5 * (_LOG_FACT[s - a] + _LOG_FACT[s - b] + _LOG_FACT[s - c] - _LOG_FACT[s + 1])


@lru_cache(maxsize=None)
def sixj_2j(j1, j2, j3, j4, j5, j6):
    if not (_tri_2j(j1, j2, j3) and _tri_2j(j1, j5, j6) and _tri_2j(j4, j2, j6) and _tri_2j(j4, j5, j3)):
        return 0.0
    t1 = (j1 + j2 + j3) // 2
    t2 = (j1 + j5 + j6) // 2
    t3 = (j4 + j2 + j6) // 2
    t4 = (j4 + j5 + j3) // 2
    q1 = (j1 + j2 + j4 + j5) // 2
    q2 = (j2 + j3 + j5 + j6) // 2
    q3 = (j3 + j1 + j6 + j4) // 2
    tmin = max(t1, t2, t3, t4)
    tmax = min(q1, q2, q3)
    if tmin > tmax:
        return 0.0
    _ensure_fact(tmax + 1)
    log_pref = (
        _tri_coeff_log(j1, j2, j3) + _tri_coeff_log(j1, j5, j6)
        + _tri_coeff_log(j4, j2, j6) + _tri_coeff_log(j4, j5, j3)
    )
    total = 0.0
    for t in range(tmin, tmax + 1):
        sgn = -1.0 if (t & 1) else 1.0
        lt = (
            _LOG_FACT[t + 1] - _LOG_FACT[t - t1] - _LOG_FACT[t - t2] - _LOG_FACT[t - t3]
            - _LOG_FACT[t - t4] - _LOG_FACT[q1 - t] - _LOG_FACT[q2 - t] - _LOG_FACT[q3 - t]
        )
        total += sgn * math.exp(log_pref + lt)
    return total


@lru_cache(maxsize=None)
def ninej_2j(j1, j2, j3, j4, j5, j6, j7, j8, j9):
    if not (
        _tri_2j(j1, j2, j3) and _tri_2j(j4, j5, j6) and _tri_2j(j7, j8, j9)
        and _tri_2j(j1, j4, j7) and _tri_2j(j2, j5, j8) and _tri_2j(j3, j6, j9)
    ):
        return 0.0
    kmin = max(abs(j1 - j9), abs(j4 - j8), abs(j2 - j6))
    kmax = min(j1 + j9, j4 + j8, j2 + j6)
    if (kmin ^ (j1 + j9)) & 1:
        kmin += 1
    total = 0.0
    for k in range(kmin, kmax + 1, 2):
        s1 = sixj_2j(j1, j4, j7, j8, j9, k)
        if s1 == 0.0:
            continue
        s2 = sixj_2j(j2, j5, j8, j4, k, j6)
        if s2 == 0.0:
            continue
        s3 = sixj_2j(j3, j6, j9, k, j1, j2)
        if s3 == 0.0:
            continue
        total += (-1.0 if (k & 1) else 1.0) * (k + 1) * s1 * s2 * s3
    return total


def threej_2j(a, b, c, ma, mb, mc):
    if ma + mb + mc != 0 or abs(ma) > a or abs(mb) > b or abs(mc) > c or not _tri_2j(a, b, c):
        return 0.0
    log_tri = _tri_coeff_log(a, b, c)
    log_m = 0.5 * (
        _LOG_FACT[(a + ma) // 2] + _LOG_FACT[(a - ma) // 2]
        + _LOG_FACT[(b + mb) // 2] + _LOG_FACT[(b - mb) // 2]
        + _LOG_FACT[(c + mc) // 2] + _LOG_FACT[(c - mc) // 2]
    )
    t1 = (c - b + ma) // 2
    t2 = (c - a - mb) // 2
    tmin = max(0, -t1, -t2)
    tmax = min((a + b - c) // 2, (a - ma) // 2, (b + mb) // 2)
    s = 0.0
    for t in range(tmin, tmax + 1):
        sgn = -1.0 if (t & 1) else 1.0
        lt = (
            _LOG_FACT[t] + _LOG_FACT[t1 + t] + _LOG_FACT[t2 + t]
            + _LOG_FACT[(a + b - c) // 2 - t] + _LOG_FACT[(a - ma) // 2 - t] + _LOG_FACT[(b + mb) // 2 - t]
        )
        s += sgn * math.exp(log_tri + log_m - lt)
    exp_p = (a - b - mc) // 2
    return -s if (exp_p & 1) else s


def qdim(j2):
    return j2 + 1


def pmone_half(two_x):
    r = two_x % 4
    if r == 0:
        return 1.0 + 0.0j
    elif r == 1:
        return 0.0 + 1.0j
    elif r == 2:
        return -1.0 + 0.0j
    return 0.0 - 1.0j


def Lj_2j(a, b, c):
    ja, jb, jc = 0.5 * a, 0.5 * b, 0.5 * c
    val = ja * (ja + 1.0) * (a + 1.0) * jb * (jb + 1.0) * (b + 1.0) * jc * (jc + 1.0) * (c + 1.0)
    return -math.sqrt(val) if val > 0.0 else 0.0


@lru_cache(maxsize=None)
def Q4_matrix_2j(j1, j2, j3, j4):
    """Exact Hermitian oriented volume matrix Q (purely imaginary, skew-symmetric, tridiagonal)."""
    N = min(j1, j3) + 1
    m_base = abs(j1 - j3)
    Q = np.zeros((N, N), dtype=np.complex128)
    L123, L134, L124, L234 = Lj_2j(j1, j2, j3), Lj_2j(j1, j3, j4), Lj_2j(j1, j2, j4), Lj_2j(j2, j3, j4)
    for jj in range(N):
        mj = m_base + 2 * jj
        for ii in range(N):
            mi = m_base + 2 * ii
            if abs(mi - mj) != 2:
                continue
            pref = -1j * math.sqrt(qdim(mi) * qdim(mj))
            t1 = -pmone_half(2 - mj + 2 * j1 + j2 + 2 * j3 + j4) * sixj_2j(mi, 2, mj, j2, j4, j2) * ninej_2j(mj, 2, mi, j1, 2, j1, j3, 2, j3) * L123
            t2 = -pmone_half(2 * j1 + j2 + 2 * j3 + j4 - mi) * sixj_2j(j4, j2, mi, mj, 2, j4) * ninej_2j(j1, 2, j1, j3, 2, j3, mj, 2, mi) * L134
            t3 = pmone_half(j1 + 2 * j2 + j3 + 2 * j4 - mj) * sixj_2j(2, mj, mi, j3, j1, j1) * ninej_2j(mj, 2, mi, j2, 2, j2, j4, 2, j4) * L124
            t4 = pmone_half(j1 + 2 * j2 + j3 + 2 * j4 + 2 - mi) * sixj_2j(j3, j1, mi, mj, 2, j3) * ninej_2j(mj, 2, mi, j2, 2, j2, j4, 2, j4) * L234
            Q[ii, jj] = pref * (t1 + t2 + t3 + t4)
    return Q


@lru_cache(maxsize=None)
def W4_matrix_2j(j1, j2, j3, j4):
    """Exact unsigned volume matrix V = sqrt(|Q|) (basis-independent)."""
    Q = Q4_matrix_2j(j1, j2, j3, j4)
    evals, evecs = np.linalg.eigh(Q)
    evals_abs = np.where(np.abs(evals) < 1e-12, 0.0, np.abs(evals))
    return (evecs * np.sqrt(evals_abs)) @ evecs.conj().T


def canonical_max_q_states(j1, j2, j3, j4):
    """Canonically extract non-degenerate maximal oriented-volume states from Q:
      - psi_plus  : unique eigenstate of Q with largest positive eigenvalue +q_max,
                    phase fixed by c_{i_min} > 0 real (Perron-Frobenius phase).
      - psi_minus : unique eigenstate of Q with -q_max (= psi_plus.conj()).
      - v_even    : unique real eigenstate of (V, Pi_i = +1) in the 2D max-V subspace,
                    first nonzero entry > 0.
      - v_odd     : unique real eigenstate of (V, Pi_i = -1) in the 2D max-V subspace,
                    first nonzero entry > 0.
    """
    Q = Q4_matrix_2j(j1, j2, j3, j4)
    ev, ec = np.linalg.eigh(Q)
    q_max = float(ev[-1])
    gap = float(ev[-1] - ev[-2])
    assert q_max > 1e-12 and gap > 1e-6, f"Non-simple +q_max for {(j1,j2,j3,j4)}: ev={ev}"
    assert abs(ev[0] + q_max) < 1e-11

    m_base = abs(j1 - j3)
    k_min = max(abs(j1 - j3), abs(j2 - j4))
    idx_min = (k_min - m_base) // 2
    psi_plus = ec[:, -1].copy()
    assert abs(psi_plus[idx_min]) > 1e-6, f"Unexpected zero at i_min for {(j1,j2,j3,j4)}"
    psi_plus *= np.exp(-1j * np.angle(psi_plus[idx_min]))
    psi_minus = psi_plus.conj()

    # Split into Pi_i = (-1)^{(i - i_min)} even and odd parity components
    p_even = np.zeros_like(psi_plus)
    p_odd = np.zeros_like(psi_plus)
    for idx in range(len(psi_plus)):
        if ((idx - idx_min) & 1) == 0:
            p_even[idx] = psi_plus[idx]
        else:
            p_odd[idx] = psi_plus[idx]
    p_even *= np.exp(-1j * np.angle(p_even[idx_min]))
    p_odd *= np.exp(-1j * np.angle(p_odd[idx_min + 1]))
    assert np.max(np.abs(p_even.imag)) < 1e-12 and np.max(np.abs(p_odd.imag)) < 1e-12
    v_even = p_even.real / np.linalg.norm(p_even.real)
    v_odd = p_odd.real / np.linalg.norm(p_odd.real)
    return q_max, gap, psi_plus, psi_minus, v_even, v_odd


@lru_cache(maxsize=None)
def W5Full_matrix_2j(j1, j2, j3, j4, c):
    N = min(j1, j3) + 1
    m_base = abs(j1 - j3)
    W = np.zeros((2 * N, 2 * N), dtype=np.complex128)
    if c < 0 or j4 < 0:
        return W

    def entry_block(j4_out, j4_in, mi, mj):
        if j4_out < 0 or j4_in < 0 or not (_tri_2j(j4_out, 1, c) and _tri_2j(j4_in, 1, c)) or abs(mi - mj) > 2:
            return 0.0 + 0.0j
        pref = -1j * math.sqrt(qdim(mi) * qdim(mj) * qdim(j4_out) * qdim(j4_in))
        val = 0.0 + 0.0j
        if j4_out == j4_in:
            s1 = sixj_2j(mi, 2, mj, j2, j4_out, j2)
            n1 = ninej_2j(mj, 2, mi, j1, 2, j1, j3, 2, j3)
            if s1 != 0.0 and n1 != 0.0:
                val += pmone_half(2 + 2 * j1 - j2 + 2 * j3 - j4_out - mj + 2 * mi) * (1.0 / qdim(j4_out)) * s1 * n1 * Lj_2j(j1, j2, j3)
        sc = sixj_2j(c, 1, j4_out, j4_in, 2, c)
        if sc != 0.0:
            s2 = sixj_2j(j4_out, j2, mi, mj, 2, j4_in)
            n2 = ninej_2j(mj, 2, mi, j1, 2, j1, j3, 2, j3)
            if s2 != 0.0 and n2 != 0.0:
                val -= pmone_half(2 * j1 + j2 + 2 * j3 + j4_in + 1 + c + j4_out - mi) * sc * s2 * n2 * Lj_2j(j1, c, j3)
            s3 = sixj_2j(2, mj, mi, j3, j1, j1)
            n3 = ninej_2j(mj, 2, mi, j2, 2, j2, j4_in, 2, j4_out)
            if s3 != 0.0 and n3 != 0.0:
                val += pmone_half(-j1 + 2 * j2 - j3 + 2 * j4_in + 1 + mj + j4_out + c) * sc * s3 * n3 * Lj_2j(j1, j2, c)
            s4 = sixj_2j(j3, j1, mi, mj, 2, j3)
            if s4 != 0.0 and n3 != 0.0:
                val += pmone_half(j1 + 2 * j2 + j3 + 2 * j4_in - 1 + c + j4_out - mi) * sc * s4 * n3 * Lj_2j(j2, j3, c)
        return pref * val

    if c == j4 - 1 and c >= 0:
        j4_lo, j4_hi = j4 - 2, j4
        for jj in range(N):
            mj = m_base + 2 * jj
            for ii in range(N):
                mi = m_base + 2 * ii
                W[ii + N, jj + N] = entry_block(j4_hi, j4_hi, mi, mj)
                if j4_lo >= 0:
                    W[ii, jj] = entry_block(j4_lo, j4_lo, mi, mj)
                    W[ii + N, jj] = entry_block(j4_hi, j4_lo, mi, mj)
                    W[ii, jj + N] = entry_block(j4_lo, j4_hi, mi, mj)
    elif c == j4 + 1 and j4 >= 0:
        j4_lo, j4_hi = j4, j4 + 2
        for jj in range(N):
            mj = m_base + 2 * jj
            for ii in range(N):
                mi = m_base + 2 * ii
                W[ii, jj] = entry_block(j4_lo, j4_lo, mi, mj)
                W[ii + N, jj + N] = entry_block(j4_hi, j4_hi, mi, mj)
                W[ii + N, jj] = entry_block(j4_hi, j4_lo, mi, mj)
                W[ii, jj + N] = entry_block(j4_lo, j4_hi, mi, mj)
    else:
        return W
    evals, evecs = np.linalg.eigh(W)
    evals_abs = np.where(np.abs(evals) < 1e-12, 0.0, np.abs(evals))
    return (evecs * np.sqrt(evals_abs)) @ evecs.conj().T


def _heaviside(x):
    return 1 if x > 0 else 0


def loop_in_2j(a, b):
    return pmone_half(2 * a) * math.sqrt(qdim(a) * qdim(b))


def loop_out_2j(a, b):
    return (pmone_half(2 * a) / math.sqrt(qdim(a) * qdim(b))) if (a >= 0 and b >= 0) else 0.0j


@lru_cache(maxsize=None)
def coef4valJ4_2j(j1, j2, j3, j4, n, b, a, e, beta, alpha, g_s, m, k):
    if m < 0 or g_s < 0 or alpha < 0 or beta < 0 or k < 0:
        return 0.0j
    s_aa = sixj_2j(1, alpha, a, j3, e, g_s)
    s_bb = sixj_2j(b, beta, 1, g_s, e, j2)
    if s_aa == 0.0 or s_bb == 0.0:
        return 0.0j
    pref_loop = s_aa * s_bb * qdim(alpha) * qdim(beta) * qdim(g_s) * qdim(m)
    total = 0.0j
    N1, p1_base = min(j1, a) + 1, abs(j1 - a)
    col1_idx = (n - p1_base) // 2 + _heaviside(j4 - m) * N1
    W1 = W5Full_matrix_2j(j1, b, a, j4, m) if (0 <= (n - p1_base) // 2 < N1) else None
    N2, p2_base = min(j1, alpha) + 1, abs(j1 - alpha)
    row2_idx = (k - p2_base) // 2 + _heaviside(j4 - m) * N2
    for q in range(abs(m - 1), m + 2, 2):
        if W1 is not None and 0 <= col1_idx < 2 * N1:
            r1_off = _heaviside(q - m) * N1
            for p in range(p1_base, j1 + a + 1, 2):
                v1 = W1[(p - p1_base) // 2 + r1_off, col1_idx]
                if abs(v1) < 1e-16:
                    continue
                norm1 = math.sqrt(qdim(p) * qdim(q) / (qdim(n) * qdim(j4)))
                tA = pmone_half(alpha + 2 + j1 - beta - j4 + a + 2 * b + p + m + e + g_s + j3 + j2) * sixj_2j(p, 1, k, j4, beta, m) * sixj_2j(1, m, q, p, b, beta) * sixj_2j(alpha, j1, k, p, 1, a)
                tB = pmone_half(2 - k + j1 - b - m - a + 2 * j4 + e + j3 - alpha + g_s + j2 + q) * sixj_2j(p, 1, k, m, b, q) * sixj_2j(p, 1, k, alpha, j1, a) * sixj_2j(1, j4, m, k, b, beta)
                total += qdim(k) * (v1 * norm1) * (tA - tB)
        if 0 <= (k - p2_base) // 2 < N2 and 0 <= row2_idx < 2 * N2:
            W2 = W5Full_matrix_2j(j1, beta, alpha, q, m)
            c2_off = _heaviside(q - m) * N2
            for p in range(p2_base, j1 + alpha + 1, 2):
                v2 = W2[row2_idx, (p - p2_base) // 2 + c2_off]
                if abs(v2) < 1e-16:
                    continue
                norm2 = math.sqrt(qdim(k) * qdim(j4) / (qdim(p) * qdim(q)))
                tC = pmone_half(m + 2 * j4 + q + j1 + beta + j3 - alpha - g_s + j2 - a - e + n) * sixj_2j(1, m, j4, n, b, beta) * sixj_2j(alpha, j1, p, n, 1, a) * sixj_2j(1, m, q, beta, p, n)
                tD = pmone_half(a + b + e + g_s + j1 + j2 + j3 + j4 - p + m + alpha + 2 * beta) * sixj_2j(n, 1, p, alpha, j1, a) * sixj_2j(n, 1, p, m, b, j4) * sixj_2j(m, 1, q, beta, p, b)
                total += (qdim(p) * qdim(q) / qdim(j4)) * (v2 * norm2) * (tC - tD)
    return -1j * pref_loop * total * loop_in_2j(b, a)


@lru_cache(maxsize=None)
def coef4valJ1_2j(j1, j2, j3, j4, n, b, a, e, beta, alpha, g_s, m, k):
    if m < 0 or g_s < 0 or alpha < 0 or beta < 0 or k < 0:
        return 0.0j
    s_aa = sixj_2j(1, alpha, a, j3, e, g_s)
    s_bb = sixj_2j(b, beta, 1, g_s, e, j2)
    if s_aa == 0.0 or s_bb == 0.0:
        return 0.0j
    pref_loop = s_aa * s_bb * qdim(alpha) * qdim(beta) * qdim(g_s) * qdim(m) * qdim(k)
    total = 0.0j
    N1, p1_base = min(j4, a) + 1, abs(j4 - a)
    W1 = W5Full_matrix_2j(j4, b, a, j1, m)
    N2, p2_base = min(j4, alpha) + 1, abs(j4 - alpha)
    for q in range(abs(m - 1), m + 2, 2):
        r1_off, c1_off = _heaviside(q - m) * N1, _heaviside(j1 - m) * N1
        for l in range(p1_base, j4 + a + 1, 2):
            s_l = sixj_2j(j1, b, l, j4, a, n)
            if s_l == 0.0:
                continue
            c1_idx = (l - p1_base) // 2 + c1_off
            for p in range(p1_base, j4 + a + 1, 2):
                v1 = W1[(p - p1_base) // 2 + r1_off, c1_idx]
                if abs(v1) < 1e-16:
                    continue
                norm1 = math.sqrt(qdim(p) * qdim(q) / (qdim(l) * qdim(j1)))
                tA = pmone_half(-e + 2 * j1 + j2 + 2 * q - l - 2 * p + 2 * a + 1 - n + 2 * alpha + j3 - g_s - 2 * beta) * sixj_2j(p, m, beta, 1, b, q) * sixj_2j(p, m, beta, k, j4, a) * sixj_2j(1, alpha, a, k, m, j1)
                tB = 0.0j
                for u in range(abs(j4 - b), j4 + b + 1, 2):
                    su = sixj_2j(b, j4, u, a, q, p) * sixj_2j(a, u, q, m, 1, alpha) * sixj_2j(j1, alpha, k, u, 1, m) * sixj_2j(u, 1, k, beta, j4, b)
                    if su != 0.0:
                        tB += qdim(u) * pmone_half(-j1 + j4 + 2 * q - n - l - p + 2 * u - e + alpha + j3 - b - g_s + j2 + m + beta + 2) * su
                total += qdim(l) * (v1 * norm1) * s_l * (tA - tB)
        W2 = W5Full_matrix_2j(j4, beta, alpha, q, m)
        r2_off, c2_off = _heaviside(j1 - m) * N2, _heaviside(q - m) * N2
        for p in range(p2_base, j4 + alpha + 1, 2):
            s_p = sixj_2j(beta, j4, k, alpha, j1, p)
            if s_p == 0.0:
                continue
            r2_idx = (p - p2_base) // 2 + r2_off
            for l in range(p2_base, j4 + alpha + 1, 2):
                v2 = W2[r2_idx, (l - p2_base) // 2 + c2_off]
                if abs(v2) < 1e-16:
                    continue
                norm2 = math.sqrt(qdim(p) * qdim(j1) / (qdim(l) * qdim(q)))
                tC = pmone_half(e + j3 + 2 * b + j2 + g_s + 2 * a + 2 * m + 2 * j4 + 2 * j1 - p - k + 1) * sixj_2j(1, alpha, a, n, j1, m) * sixj_2j(b, m, l, alpha, j4, n) * sixj_2j(m, 1, q, beta, l, b)
                tD = 0.0j
                for u in range(abs(j4 - beta), j4 + beta + 1, 2):
                    su = sixj_2j(beta, q, l, alpha, j4, u) * sixj_2j(m, a, u, n, 1, j1) * sixj_2j(n, 1, u, beta, j4, b) * sixj_2j(u, alpha, q, 1, m, a)
                    if su != 0.0:
                        tD += qdim(u) * pmone_half(2 + a - b + e + g_s + j1 + j2 + j3 + j4 + l + 2 * q - m + 2 * n - p + 2 * u - k + 2 * alpha - beta) * su
                total -= (qdim(l) * qdim(q) / qdim(j1)) * (v2 * norm2) * s_p * (tC - tD)
    return -1j * pref_loop * total * loop_in_2j(b, a)


_OPPOSITE = {1: 3, 3: 1, 2: 4, 4: 2, 5: 6, 6: 5}


def norm_factor_state(state):
    num = qdim(state[0]) * qdim(state[1]) * qdim(state[2]) * qdim(state[3])
    den = qdim(state[4]) * qdim(state[5]) * qdim(state[6]) * qdim(state[7]) * qdim(state[8])
    for idx in range(9, len(state), 4):
        if state[idx] != 0:
            den *= qdim(state[idx + 1]) * qdim(state[idx + 2]) * qdim(state[idx + 3])
    return math.sqrt(num / den)


def canon_state(state, canonicalize_disjoint=True):
    lst = list(state)
    while len(lst) > 9 and lst[-4] == 0:
        lst = lst[:-4]
    if canonicalize_disjoint and len(lst) > 13:
        loops = [tuple(lst[i:i + 4]) for i in range(9, len(lst), 4)]
        changed = True
        while changed:
            changed = False
            for i in range(len(loops) - 1):
                l1, l2 = loops[i][0], loops[i + 1][0]
                if _OPPOSITE.get(l1) == l2 and l1 > l2:
                    loops[i], loops[i + 1] = loops[i + 1], loops[i]
                    changed = True
        flat = []
        for lp in loops:
            flat.extend(lp)
        lst = lst[:9] + flat
    return tuple(lst)


def _apply_loop_action(state, loc, existing_slot=None, canonicalize_disjoint=True):
    out = defaultdict(complex)
    o1, o2, o3, o4 = state[0], state[1], state[2], state[3]
    s5, s6, s7, s8, s9 = state[4], state[5], state[6], state[7], state[8]
    loops = list(state[9:])
    if existing_slot is not None:
        base = 4 * existing_slot
        e_val, adjA, adjB = loops[base + 1], loops[base + 2], loops[base + 3]
    else:
        e_val, adjA, adjB = 0, 0, 0

    def update_loops(new_g, na_adj, nb_adj):
        if existing_slot is None:
            return [loc, new_g, na_adj, nb_adj] + loops
        nl = list(loops)
        base = 4 * existing_slot
        if new_g > 0:
            nl[base + 1] = new_g
        else:
            del nl[base:base + 4]
        return nl

    def emit(ns5, ns6, ns7, ns8, ns9, nl, amp):
        if abs(amp) > 1e-15:
            st = canon_state((o1, o2, o3, o4, ns5, ns6, ns7, ns8, ns9) + tuple(nl), canonicalize_disjoint)
            out[st] += amp

    def c4_sum(p1, p2, p3, p4, pn, pb, pa, pe, pbeta, palpha, pg, dm, pk):
        return (
            coef4valJ4_2j(p1, p2, p3, p4, pn, pb, pa, pe, pbeta, palpha, pg, p4 + dm, pk)
            + coef4valJ1_2j(p1, p2, p3, p4, pn, pb, pa, pe, pbeta, palpha, pg, p1 + dm, pk)
        )

    for da in (-1, 1):
        for db in (-1, 1):
            for dg in (-1, 1):
                new_g = e_val + dg
                if new_g < 0:
                    continue
                for dm in (-1, 1):
                    if loc == 2:
                        nb, na = s6 + db, s7 + da
                        if nb < 0 or na < 0:
                            continue
                        j2a, j3a = (adjA, adjB) if existing_slot is not None else (s6, s7)
                        for k in range(max(abs(s5 - na), abs(nb - s8)), min(s5 + na, nb + s8) + 1, 2):
                            c = c4_sum(s5, j2a, j3a, s8, s9, s6, s7, e_val, nb, na, new_g, dm, k)
                            if abs(c) < 1e-16:
                                continue
                            if existing_slot is not None:
                                c *= loop_out_2j(s6, s7)
                                if new_g == 0:
                                    c *= loop_out_2j(nb, na)
                            emit(s5, nb, na, s8, k, update_loops(new_g, s6, s7), c)
                    elif loc == 4:
                        nb, na = s5 + db, s8 + da
                        if nb < 0 or na < 0:
                            continue
                        j2a, j3a = (adjA, adjB) if existing_slot is not None else (s5, s8)
                        for k in range(max(abs(nb - s7), abs(s6 - na)), min(nb + s7, s6 + na) + 1, 2):
                            c = c4_sum(s6, j2a, j3a, s7, s9, s5, s8, e_val, nb, na, new_g, dm, k)
                            if abs(c) < 1e-16:
                                continue
                            c *= pmone_half(2 * s9 + 2 * k)
                            if existing_slot is not None:
                                c *= loop_out_2j(s5, s8)
                                if new_g == 0:
                                    c *= loop_out_2j(nb, na)
                            emit(nb, s6, s7, na, k, update_loops(new_g, s5, s8), c)
                    elif loc == 1:
                        na, nb = s5 + da, s7 + db
                        if na < 0 or nb < 0:
                            continue
                        j2a, j3a = (adjA, adjB) if existing_slot is not None else (s7, s5)
                        for y in range(max(abs(s7 - s6), abs(s5 - s8)), min(s7 + s6, s5 + s8) + 1, 2):
                            sy = qdim(y) * pmone_half(s5 - s6 + s7 + s8) * sixj_2j(s5, s8, y, s6, s7, s9)
                            if abs(sy) < 1e-16:
                                continue
                            for k in range(max(abs(na - s8), abs(s6 - nb)), min(na + s8, s6 + nb) + 1, 2):
                                c0 = c4_sum(s8, j2a, j3a, s6, y, s7, s5, e_val, nb, na, new_g, dm, k)
                                if abs(c0) < 1e-16:
                                    continue
                                if existing_slot is not None:
                                    c0 *= loop_out_2j(s7, s5)
                                    if new_g == 0:
                                        c0 *= loop_out_2j(nb, na)
                                for z in range(max(abs(na - nb), abs(s6 - s8)), min(na + nb, s6 + s8) + 1, 2):
                                    sz = qdim(z) * pmone_half(2 * y + s8 - nb + na + s6) * sixj_2j(s8, s6, z, nb, na, k)
                                    if abs(sz) > 1e-16:
                                        emit(na, s6, nb, s8, z, update_loops(new_g, s7, s5), sy * c0 * sz)
                    elif loc == 3:
                        na, nb = s6 + da, s8 + db
                        if na < 0 or nb < 0:
                            continue
                        j2a, j3a = (adjA, adjB) if existing_slot is not None else (s8, s6)
                        for y in range(max(abs(s7 - s6), abs(s5 - s8)), min(s7 + s6, s5 + s8) + 1, 2):
                            sy = qdim(y) * pmone_half(s5 - s6 + s7 + s8) * sixj_2j(s5, s8, y, s6, s7, s9)
                            if abs(sy) < 1e-16:
                                continue
                            for k in range(max(abs(s5 - nb), abs(na - s7)), min(s5 + nb, na + s7) + 1, 2):
                                c0 = c4_sum(s7, j2a, j3a, s5, y, s8, s6, e_val, nb, na, new_g, dm, k)
                                if abs(c0) < 1e-16:
                                    continue
                                if existing_slot is not None:
                                    c0 *= loop_out_2j(s8, s6)
                                    if new_g == 0:
                                        c0 *= loop_out_2j(nb, na)
                                for z in range(max(abs(s5 - s7), abs(na - nb)), min(s5 + s7, na + nb) + 1, 2):
                                    sz = qdim(z) * pmone_half(2 * z + s7 - nb + na + s5) * sixj_2j(s7, s5, z, nb, na, k)
                                    if abs(sz) > 1e-16:
                                        emit(s5, na, s7, nb, z, update_loops(new_g, s8, s6), sy * c0 * sz)
                    elif loc == 5:
                        na, nb = s5 + da, s6 + db
                        if na < 0 or nb < 0:
                            continue
                        j2a, j3a = (adjA, adjB) if existing_slot is not None else (s6, s5)
                        for k in range(max(abs(na - s7), abs(nb - s8)), min(na + s7, nb + s8) + 1, 2):
                            ph = pmone_half(2 * adjB + 2 * na + 2 * s7 + 2 * s5 + s9 + k + 2 * e_val + dg) if existing_slot is not None else pmone_half(2 * na + 2 * s7 + s9 + k + dg)
                            c = ph * c4_sum(s7, j2a, j3a, s8, s9, s6, s5, e_val, nb, na, new_g, dm, k)
                            if abs(c) < 1e-16:
                                continue
                            if existing_slot is not None:
                                c *= loop_out_2j(s6, s5)
                                if new_g == 0:
                                    c *= loop_out_2j(nb, na)
                            emit(na, nb, s7, s8, k, update_loops(new_g, s6, s5), c)
                    elif loc == 6:
                        na, nb = s7 + da, s8 + db
                        if na < 0 or nb < 0:
                            continue
                        j2a, j3a = (adjA, adjB) if existing_slot is not None else (s8, s7)
                        for k in range(max(abs(s5 - na), abs(s6 - nb)), min(s5 + na, s6 + nb) + 1, 2):
                            ph = pmone_half(2 * adjA + 2 * s6 + 2 * s8 + 2 * nb + s9 + k + 2 * e_val + dg) if existing_slot is not None else pmone_half(2 * s6 + 2 * nb + s9 + k + dg)
                            c = ph * c4_sum(s5, j2a, j3a, s6, s9, s8, s7, e_val, nb, na, new_g, dm, k)
                            if abs(c) < 1e-16:
                                continue
                            if existing_slot is not None:
                                c *= loop_out_2j(s8, s7)
                                if new_g == 0:
                                    c *= loop_out_2j(nb, na)
                            emit(s5, s6, na, nb, k, update_loops(new_g, s8, s7), c)
    return out


def apply_C_norm(vec, mode="gc", canonicalize_disjoint=True):
    allowed = (1, 2, 3, 4, 5, 6) if mode == "gc" else (2, 4)
    res = defaultdict(complex)
    for st, amp in vec.items():
        if abs(amp) < 1e-15:
            continue
        den = amp / norm_factor_state(st)
        loc0 = st[9] if len(st) > 9 else 0
        loc1 = st[13] if len(st) > 13 else 0
        for loc in allowed:
            if loc0 == loc:
                slot = 0
            elif loc0 != 0 and loc1 == loc and loc1 == _OPPOSITE[loc0]:
                slot = 1
            else:
                slot = None
            sub = _apply_loop_action(st, loc, existing_slot=slot, canonicalize_disjoint=canonicalize_disjoint)
            for ost, oamp in sub.items():
                res[ost] += den * oamp * norm_factor_state(ost)
    return {k: v for k, v in res.items() if abs(v) > 1e-14}


def apply_V_norm(vec):
    res = defaultdict(complex)
    for st, amp in vec.items():
        if abs(amp) < 1e-15:
            continue
        s5, s6, s7, s8, s9 = st[4], st[5], st[6], st[7], st[8]
        Vmat = W4_matrix_2j(s5, s6, s7, s8)
        m_base = abs(s5 - s7)
        col_idx = (s9 - m_base) // 2
        for k in range(max(abs(s5 - s7), abs(s6 - s8)), min(s5 + s7, s6 + s8) + 1, 2):
            val = Vmat[(k - m_base) // 2, col_idx]
            if abs(val) > 1e-15:
                res[st[:8] + (k,) + st[9:]] += amp * val
    return {k: v for k, v in res.items() if abs(v) > 1e-14}


def inner_prod(v1, v2):
    if len(v1) > len(v2):
        return sum(v1[k].conjugate() * v for k, v in v2.items() if k in v1)
    return sum(v.conjugate() * v2[k] for k, v in v1.items() if k in v2)


# ==============================================================================
# PART 1: EXACT CLOSED 4-VALENT K_5 (4-SIMPLEX BOUNDARY) GP OPERATOR
# ==============================================================================

@lru_cache(maxsize=None)
def fmove_matrix(a, b, c, d, target_pair):
    i_list = list(range(max(abs(a - b), abs(c - d)), min(a + b, c + d) + 1, 2))
    if target_pair == 0:
        return i_list, i_list, np.eye(len(i_list))
    elif target_pair == 1:
        I_list = list(range(max(abs(a - c), abs(b - d)), min(a + c, b + d) + 1, 2))
        mat = np.array([[math.sqrt(qdim(I2) * qdim(i2)) * sixj_2j(a, b, i2, d, c, I2) for i2 in i_list] for I2 in I_list])
        return i_list, I_list, mat
    else:
        I_list = list(range(max(abs(a - d), abs(b - c)), min(a + d, b + c) + 1, 2))
        mat = np.array([[math.sqrt(qdim(I2) * qdim(i2)) * sixj_2j(a, b, i2, c, d, I2) for i2 in i_list] for I2 in I_list])
        return i_list, I_list, mat


_K5_LOC_INFO = {
    1: (3, 0, 1, 1, 5),
    2: (2, 1, 3, 1, 6),
    3: (4, 1, 2, 2, 7),
    4: (1, 2, 4, 0, 8),
    5: (2, 0, 1, 0, 9),
    6: (4, 2, 3, 2, 10),
}


def _k5_vertex_edges(st, v):
    j1, j2, j3, j4, i0, e13, e23, e24, e14, e12, e34 = st[:11]
    if v == 1:
        return (j1, e12, e13, e14)
    elif v == 2:
        return (j2, e12, e23, e24)
    elif v == 3:
        return (j3, e13, e23, e34)
    return (j4, e14, e24, e34)


def apply_C_K5(vec):
    res = defaultdict(complex)
    for st, amp in vec.items():
        if abs(amp) < 1e-15:
            continue
        j1, j2, j3, j4, i0 = st[:5]
        for loc in (1, 2, 3, 4, 5, 6):
            vA, tpA, vB, tpB, e_idx = _K5_LOC_INFO[loc]
            e_val = st[e_idx]
            iA_val, iB_val = st[10 + vA], st[10 + vB]
            edA, edB = _k5_vertex_edges(st, vA), _k5_vertex_edges(st, vB)
            iA_l, IA_l, matA = fmove_matrix(*edA, tpA)
            iB_l, IB_l, matB = fmove_matrix(*edB, tpB)
            colA, colB = iA_l.index(iA_val), iB_l.index(iB_val)
            for rA, IA in enumerate(IA_l):
                wA = matA[rA, colA]
                if abs(wA) < 1e-15:
                    continue
                for rB, IB in enumerate(IB_l):
                    wB = matB[rB, colB]
                    if abs(wB) < 1e-15:
                        continue
                    tmp_in = (0, 0, 0, 0, j1, j2, j3, j4, i0, loc, e_val, IA, IB) if e_val > 0 else (0, 0, 0, 0, j1, j2, j3, j4, i0)
                    slot = 0 if e_val > 0 else None
                    n_in = norm_factor_state(tmp_in)
                    sub = _apply_loop_action(tmp_in, loc, existing_slot=slot)
                    for ost_tmp, oamp in sub.items():
                        norm_amp = amp * wA * wB * (oamp / n_in) * norm_factor_state(ost_tmp)
                        if abs(norm_amp) < 1e-15:
                            continue
                        new_base = list(st)
                        new_base[0:5] = list(ost_tmp[4:9])
                        new_base[e_idx] = ost_tmp[10] if len(ost_tmp) > 9 else 0
                        niA_l, nIA_l, nmatA = fmove_matrix(*_k5_vertex_edges(new_base, vA), tpA)
                        niB_l, nIB_l, nmatB = fmove_matrix(*_k5_vertex_edges(new_base, vB), tpB)
                        if IA not in nIA_l or IB not in nIB_l:
                            continue
                        nrA, nrB = nIA_l.index(IA), nIB_l.index(IB)
                        for cA, niA in enumerate(niA_l):
                            bwA = nmatA[nrA, cA]
                            if abs(bwA) < 1e-15:
                                continue
                            for cB, niB in enumerate(niB_l):
                                bwB = nmatB[nrB, cB]
                                if abs(bwB) < 1e-15:
                                    continue
                                nst = list(new_base)
                                nst[10 + vA] = niA
                                nst[10 + vB] = niB
                                res[tuple(nst)] += norm_amp * bwA * bwB
    return {k: v for k, v in res.items() if abs(v) > 1e-14}


def apply_V_K5(vec):
    res = defaultdict(complex)
    for st, amp in vec.items():
        if abs(amp) < 1e-15:
            continue
        j1, j2, j3, j4, i0 = st[:5]
        Vmat = W4_matrix_2j(j1, j2, j3, j4)
        m_base = abs(j1 - j3)
        col_idx = (i0 - m_base) // 2
        for k in range(max(abs(j1 - j3), abs(j2 - j4)), min(j1 + j3, j2 + j4) + 1, 2):
            val = Vmat[(k - m_base) // 2, col_idx]
            if abs(val) > 1e-15:
                res[(j1, j2, j3, j4, k) + st[5:]] += amp * val
    return {k: v for k, v in res.items() if abs(v) > 1e-14}


def krylov_evolution(s0, appC, appV, K_dim=4, N_grid=(0.0, 0.2, 0.35, 0.5)):
    basis, alpha, beta = [], [], []

    def norm_v(v):
        return math.sqrt(inner_prod(v, v).real)

    def add_sc(v1, v2, s):
        out = dict(v1)
        for k, val in v2.items():
            nv = out.get(k, 0.0) + s * val
            if abs(nv) > 1e-14:
                out[k] = nv
            elif k in out:
                del out[k]
        return out

    vc = {k: v / norm_v(s0) for k, v in s0.items()}
    basis.append(vc)
    for k in range(K_dim):
        w = appC(vc)
        if k > 0:
            w = add_sc(w, basis[k - 1], -beta[k - 1])
        ak = inner_prod(vc, w).real
        alpha.append(ak)
        if abs(ak) > 1e-14:
            w = add_sc(w, vc, -ak)
        for prev in basis:
            ov = inner_prod(prev, w)
            if abs(ov) > 1e-14:
                w = add_sc(w, prev, -ov)
        if k + 1 < K_dim:
            bk = norm_v(w)
            beta.append(bk)
            if bk < 1e-14:
                break
            vc = {key: val / bk for key, val in w.items()}
            basis.append(vc)
    K = len(basis)
    T = np.zeros((K, K), dtype=np.complex128)
    for k in range(K):
        T[k, k] = alpha[k]
        if k + 1 < K:
            T[k, k + 1] = T[k + 1, k] = beta[k]
    V_K = np.zeros((K, K), dtype=np.complex128)
    Vb = [appV(b) for b in basis]
    for r in range(K):
        for c in range(K):
            V_K[r, c] = inner_prod(basis[r], Vb[c])
    evals, evecs = np.linalg.eigh(T)
    e0 = np.zeros(K, dtype=np.complex128)
    e0[0] = 1.0
    ce0 = evecs.conj().T @ e0
    Veig = evecs.conj().T @ V_K @ evecs
    M = [e0]
    for _ in range(6):
        M.append(T @ M[-1])
    taylor = [
        sum(
            (1j ** m) * ((-1j) ** (k - m)) / (math.factorial(m) * math.factorial(k - m))
            * (M[m].conj() @ V_K @ M[k - m])
            for m in range(k + 1)
        ).real
        for k in range(7)
    ]
    curv = {N: float(np.real((np.exp(-1j * N * evals) * ce0).conj() @ Veig @ (np.exp(-1j * N * evals) * ce0))) for N in N_grid}
    return taylor, curv


def livine_speziale_reg_tet(j_float):
    j2 = int(round(2 * j_float))
    s3 = 1.0 / math.sqrt(3.0)
    normals = [(s3, s3, s3), (s3, -s3, -s3), (-s3, s3, -s3), (-s3, -s3, s3)]
    c_vecs = []
    for nx, ny, nz in normals:
        th, ph = math.acos(nz), math.atan2(ny, nx)
        ct, st = math.cos(th / 2.0), math.sin(th / 2.0)
        c_vecs.append(np.array([math.sqrt(math.comb(j2, k)) * (ct ** k) * (st ** (j2 - k)) * np.exp(-1j * (-j_float + k) * ph) for k in range(j2 + 1)]))
    amp_i = np.zeros(j2 + 1, dtype=np.complex128)
    for ii in range(j2 + 1):
        i2 = 2 * ii
        tot = 0.0j
        for M2 in range(-i2, i2 + 1, 2):
            v13 = sum(threej_2j(j2, j2, i2, m1, M2 - m1, -M2) * c_vecs[0][(m1 + j2) // 2] * c_vecs[2][(M2 - m1 + j2) // 2] for m1 in range(-j2, j2 + 1, 2) if abs(M2 - m1) <= j2)
            v24 = sum(threej_2j(j2, j2, i2, m2, -M2 - m2, M2) * c_vecs[1][(m2 + j2) // 2] * c_vecs[3][(-M2 - m2 + j2) // 2] for m2 in range(-j2, j2 + 1, 2) if abs(-M2 - m2) <= j2)
            tot += (-1.0 if (((i2 - M2) // 2) & 1) else 1.0) * v13 * v24
        amp_i[ii] = math.sqrt(i2 + 1) * tot
    return amp_i / np.linalg.norm(amp_i)


def build_k5_product_state(j_two, psi_v0, psi_nb):
    """Build exact product state on K_5 with central intertwiner psi_v0 and neighbor intertwiners psi_nb."""
    s0 = {}
    for i0 in range(j_two + 1):
        if abs(psi_v0[i0]) < 1e-14:
            continue
        for i1 in range(j_two + 1):
            if abs(psi_nb[i1]) < 1e-14:
                continue
            for i2 in range(j_two + 1):
                if abs(psi_nb[i2]) < 1e-14:
                    continue
                for i3 in range(j_two + 1):
                    if abs(psi_nb[i3]) < 1e-14:
                        continue
                    for i4 in range(j_two + 1):
                        if abs(psi_nb[i4]) < 1e-14:
                            continue
                        amp = psi_v0[i0] * psi_nb[i1] * psi_nb[i2] * psi_nb[i3] * psi_nb[i4]
                        if abs(amp) > 1e-15:
                            s0[(j_two, j_two, j_two, j_two, 2 * i0,
                                j_two, j_two, j_two, j_two, j_two, j_two,
                                2 * i1, 2 * i2, 2 * i3, 2 * i4)] = amp
    return s0


# ==============================================================================
# VERIFICATION SUITE
# ==============================================================================

def main():
    t_start = time.time()

    # ------------------------------------------------------------------
    # CHECK 1: Exact benchmark against Guedes et al. (2412.20272 & GC_canonicalLQG.nb)
    # ------------------------------------------------------------------
    print("=" * 78)
    print("CHECK 1: Exact benchmark vs Guedes et al. (PRD 2025, arXiv:2412.20272)")
    print("=" * 78)
    W5_a = W5Full_matrix_2j(1, 1, 1, 1, 2)
    W5_b = W5Full_matrix_2j(1, 1, 2, 2, 1)
    W5_c = W5Full_matrix_2j(2, 2, 2, 2, 1)
    assert abs(W5_a[0, 0] - math.sqrt(5) / (2 * 2 ** 0.25)) < 1e-14
    assert abs(W5_b[0, 0] - math.sqrt(5) / (6 * 2 ** 0.25)) < 1e-14
    assert abs(W5_b[2, 2] - 7 * math.sqrt(5) / (18 * 2 ** 0.25)) < 1e-14
    assert abs(W5_c[1, 1] - (5 ** 0.25) / math.sqrt(2)) < 1e-14

    s_i1 = canon_state((1, 1, 1, 1, 1, 1, 1, 1, 2))
    s_loc2 = canon_state((1, 1, 1, 1, 1, 2, 0, 1, 1, 2, 1, 1, 1))
    exp_m2 = -1j * (2 - 6 ** 0.25 + math.sqrt(5) * 6 ** 0.25) / (4 * math.sqrt(2) * 3 ** 0.25)
    m_fwd = inner_prod(apply_C_norm({s_i1: 1.0}, "gc"), {s_loc2: 1.0})
    m_bwd = inner_prod({s_i1: 1.0}, apply_C_norm({s_loc2: 1.0}, "gc"))
    assert abs(m_fwd - exp_m2) < 1e-14 and abs(m_bwd - exp_m2) < 1e-14

    # 4th-order & 6th-order GC + GP benchmarks at j=1/2
    s0_0 = {canon_state((1, 1, 1, 1, 1, 1, 1, 1, 0)): 1.0}
    s0_1 = {canon_state((1, 1, 1, 1, 1, 1, 1, 1, 2)): 1.0}
    tay_gc0, curv_gc0 = krylov_evolution(s0_0, lambda v: apply_C_norm(v, "gc"), apply_V_norm, K_dim=4)
    assert abs(tay_gc0[0] - 2 ** (-0.25)) < 1e-14
    assert abs(tay_gc0[2] - (-5.636811087512063)) < 1e-11
    s1_1 = apply_C_norm(s0_1, "gc")
    V0 = 2 ** (-0.25)
    c2_gc1 = inner_prod(s1_1, apply_V_norm(s1_1)).real - V0 * inner_prod(s1_1, s1_1).real
    assert abs(c2_gc1 - tay_gc0[2]) < 1e-13

    # Guedes et al. bubble, ladder (i=0, i=1), and diamond (canonicalized vs uncanonicalized)
    s0_bub = {canon_state((0, 0, 0, 0, 1, 1, 1, 1, 0, 2, 1, 0, 0, 4, 1, 0, 0)): 1.0}
    assert len(apply_C_norm(s0_bub, "gp_24")) == 0
    tay_lad0, curv_lad0 = krylov_evolution(s0_0, lambda v: apply_C_norm(v, "gp_24"), apply_V_norm, K_dim=6)
    s0_lad1 = {canon_state((1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 1, 1, 4, 2, 1, 1)): 1.0}
    tay_lad1, curv_lad1 = krylov_evolution(s0_lad1, lambda v: apply_C_norm(v, "gp_24"), apply_V_norm, K_dim=6)
    assert abs(tay_lad0[2] / tay_gc0[2] - 0.5) < 1e-13
    assert abs(tay_lad1[2] / tay_gc0[2] - 1.0 / 18.0) < 1e-13

    s0_dia = {canon_state((2, 0, 2, 0, 1, 1, 1, 1, 0, 2, 1, 0, 2, 4, 1, 2, 0)): 1.0}
    s1_dia_raw = apply_C_norm(s0_dia, "gp_24", canonicalize_disjoint=False)
    s2_dia_raw = apply_C_norm(s1_dia_raw, "gp_24", canonicalize_disjoint=False)
    n_err_raw = abs(inner_prod(s1_dia_raw, s1_dia_raw).real - inner_prod(s0_dia, s2_dia_raw).real)
    s1_dia_fix = apply_C_norm(s0_dia, "gp_24", canonicalize_disjoint=True)
    s2_dia_fix = apply_C_norm(s1_dia_fix, "gp_24", canonicalize_disjoint=True)
    n_err_fix = abs(inner_prod(s1_dia_fix, s1_dia_fix).real - inner_prod(s0_dia, s2_dia_fix).real)
    c2_dia_raw = -V0 * inner_prod(s0_dia, s2_dia_raw).real
    c2_dia_fix = -V0 * inner_prod(s0_dia, s2_dia_fix).real
    assert n_err_raw > 1.0 and n_err_fix < 1e-14
    assert abs(c2_dia_fix / tay_gc0[2] - 2.0 / 3.0) < 1e-13
    print("  W5Full & Const4 exact matrix elements matched to < 1e-14.")
    print(f"  GC (j=1/2, i=0,1): c0={tay_gc0[0]:.6f}, c2={tay_gc0[2]:+.6f}, c4={tay_gc0[4]:+.6f}, c6={tay_gc0[6]:+.6f}")
    print(f"    Krylov unitary <V(N)>/V_scale: N=0.20:{curv_gc0[0.2]:.4f}, N=0.35:{curv_gc0[0.35]:.4f}, N=0.50:{curv_gc0[0.5]:.4f} (V(0)={tay_gc0[0]:.4f})")
    print(f"  Ladder-GP (i=0):   c2/c2_gc = {tay_lad0[2]/tay_gc0[2]:.6f} (exact 1/2), c4={tay_lad0[4]:+.6f}, c6={tay_lad0[6]:+.6f}, <V(0.50)>/V_scale={curv_lad0[0.5]:.4f}")
    print(f"  Ladder-GP (i=1):   c2/c2_gc = {tay_lad1[2]/tay_gc0[2]:.6f} (exact 1/18), c4={tay_lad1[4]:+.6f}, c6={tay_lad1[6]:+.6f}, <V(0.50)>/V_scale={curv_lad1[0.5]:.4f}")
    print(f"  Diamond-GP (i=0) disjoint-loop bug check: uncanon norm_err={n_err_raw:.3f} (c2={c2_dia_raw:+.6f}) -> canon norm_err={n_err_fix:.1e} (c2={c2_dia_fix:+.6f}, exact 2/3 of GC)")

    # ------------------------------------------------------------------
    # CHECK 2: Theorem 1 — Exact Loop Factorization, Selection Rule, All Observables, & Canonical Asymmetric State
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("CHECK 2: Theorem 1 (Factorization, J1=-J4_sw Selection Rule, K_5 = 8/9, Observables)")
    print("=" * 78)

    def sixj_sq_half_frac(a, da, e, de, I):
        if not (abs(a - e) <= I <= a + e and (a + e + I).denominator == 1):
            return Fraction(0)
        ap, ep = a + da, e + de
        if ap < 0 or ep < 0 or not (abs(ap - ep) <= I <= ap + ep):
            return Fraction(0)
        if da == Fraction(1, 2) and de == Fraction(1, 2):
            return Fraction((a + e + I + 2) * (a + e - I + 1), (2 * a + 1) * (2 * a + 2) * (2 * e + 1) * (2 * e + 2))
        elif da == Fraction(1, 2) and de == Fraction(-1, 2):
            return Fraction((a - e + I + 1) * (-a + e + I), (2 * a + 1) * (2 * a + 2) * (2 * e) * (2 * e + 1))
        elif da == Fraction(-1, 2) and de == Fraction(1, 2):
            return Fraction((a - e + I) * (-a + e + I + 1), (2 * a) * (2 * a + 1) * (2 * e + 1) * (2 * e + 2))
        return Fraction((a + e + I + 1) * (a + e - I), (2 * a) * (2 * a + 1) * (2 * e) * (2 * e + 1))

    def C_fr(x):
        return x * (x + 1)

    total_rational_checks = 0
    for da, db, sgn_f, den_fn in [
        (Fraction(1, 2), Fraction(-1, 2), -1, lambda a, b: 4 * (a + 1) * b),
        (Fraction(-1, 2), Fraction(1, 2), -1, lambda a, b: 4 * a * (b + 1)),
        (Fraction(1, 2), Fraction(1, 2), +1, lambda a, b: 4 * (a + 1) * (b + 1)),
        (Fraction(-1, 2), Fraction(-1, 2), +1, lambda a, b: 4 * a * b),
    ]:
        for a2 in (1, 2, 3, 4, 6):
            for b2 in (1, 2, 3, 4, 6):
                for e2 in (1, 2, 3, 4):
                    a, b, e = Fraction(a2, 2), Fraction(b2, 2), Fraction(e2, 2)
                    ap, bp = a + da, b + db
                    gc_sq = Fraction((2 * ap + 1) * (2 * bp + 1), 2)
                    for Ia2 in range(abs(a2 - e2), a2 + e2 + 1, 2):
                        for Ib2 in range(abs(b2 - e2), b2 + e2 + 1, 2):
                            Ia, Ib = Fraction(Ia2, 2), Fraction(Ib2, 2)
                            tot = Fraction(0)
                            for de in (Fraction(-1, 2), Fraction(1, 2)):
                                gam = e + de
                                if gam < 0:
                                    continue
                                tot += (2 * a + 1) * (2 * b + 1) * (2 * ap + 1) * (2 * bp + 1) * (2 * e + 1) * (2 * gam + 1) * sixj_sq_half_frac(a, da, e, de, Ia) * sixj_sq_half_frac(b, db, e, de, Ib)
                            r = tot / gc_sq
                            Xa, Xb = C_fr(a) + C_fr(e) - C_fr(Ia), C_fr(b) + C_fr(e) - C_fr(Ib)
                            pred = 1 + sgn_f * Xa * Xb / (den_fn(a, b) * C_fr(e))
                            assert r == pred
                            total_rational_checks += 1
    print(f"  Exact rational identity R_(da,db) verified across {total_rational_checks} spin tuples with 0 errors.")

    # Verify exact matrix-element factorization against full Coef4valJ1 + Coef4valJ4
    max_fact_err = 0.0
    for j_two in (2, 4, 6):
        st_gc = (j_two, j_two, j_two, j_two, j_two, j_two, j_two, j_two, 2)
        c_gc_raw = sum(coef4valJ4_2j(j_two, j_two, j_two, j_two, 2, j_two, j_two, 0, j_two - 1, j_two + 1, 1, j_two + dm, 2)
                       + coef4valJ1_2j(j_two, j_two, j_two, j_two, 2, j_two, j_two, 0, j_two - 1, j_two + 1, 1, j_two + dm, 2) for dm in (-1, 1))
        st_gc_out = (j_two, j_two, j_two, j_two, j_two, j_two - 1, j_two + 1, j_two, 2, 2, 1, j_two, j_two)
        amp_gc = (c_gc_raw / norm_factor_state(st_gc)) * norm_factor_state(st_gc_out)
        F_gc = math.sqrt(qdim(j_two) ** 2 * qdim(j_two + 1) * qdim(j_two - 1) * 2) * sixj_2j(1, j_two + 1, j_two, j_two, 0, 1) * sixj_2j(j_two, j_two - 1, 1, 1, 0, j_two)
        core = amp_gc / F_gc
        for e2 in (2, j_two):
            for gam in (e2 - 1, e2 + 1):
                st_in = (j_two, j_two, j_two, j_two, j_two, j_two, j_two, j_two, 2, 2, e2, j_two, j_two)
                st_out = (j_two, j_two, j_two, j_two, j_two, j_two - 1, j_two + 1, j_two, 2, 2, gam, j_two, j_two)
                c_gp = sum(coef4valJ4_2j(j_two, j_two, j_two, j_two, 2, j_two, j_two, e2, j_two - 1, j_two + 1, gam, j_two + dm, 2)
                           + coef4valJ1_2j(j_two, j_two, j_two, j_two, 2, j_two, j_two, e2, j_two - 1, j_two + 1, gam, j_two + dm, 2) for dm in (-1, 1))
                c_gp *= loop_out_2j(j_two, j_two)
                amp_gp = (c_gp / norm_factor_state(st_in)) * norm_factor_state(st_out)
                F_gp = math.sqrt(qdim(j_two) ** 2 * qdim(j_two + 1) * qdim(j_two - 1) * qdim(e2) * qdim(gam)) * sixj_2j(1, j_two + 1, j_two, j_two, e2, gam) * sixj_2j(j_two, j_two - 1, 1, gam, e2, j_two)
                max_fact_err = max(max_fact_err, abs(abs(amp_gp) - abs(F_gp * core)))
    assert max_fact_err < 1e-14
    print(f"  Full Coef4valJ1+J4 factorization error = {max_fact_err:.2e}.")

    # Verify exact symmetry identity J1 / loop_in(b,a) = -J4_swapped / loop_in(a,b)
    # proving the equal-spin opposite-shift selection rule M_core(da=db) = 0 identically!
    sym_checked = 0
    max_sym_err = 0.0
    for j1 in (1, 2, 3):
        for j4 in (1, 2, 3):
            for a in (1, 2, 3):
                for b in (1, 2, 3):
                    for e in (0, 1, 2):
                        for j3 in range(abs(a - e), a + e + 1, 2):
                            for j2 in range(abs(b - e), b + e + 1, 2):
                                if j2 > 3 or j3 > 3:
                                    continue
                                for da in (-1, 1):
                                    for db in (-1, 1):
                                        alpha, beta = a + da, b + db
                                        if alpha < 0 or beta < 0:
                                            continue
                                        for dg in (-1, 1):
                                            g = e + dg
                                            if g < 0:
                                                continue
                                            for n in range(max(abs(j1 - a), abs(b - j4)), min(j1 + a, b + j4) + 1, 2):
                                                for k in range(max(abs(j1 - alpha), abs(beta - j4)), min(j1 + alpha, beta + j4) + 1, 2):
                                                    for dm in (-1, 1):
                                                        c1 = coef4valJ1_2j(j1, j2, j3, j4, n, b, a, e, beta, alpha, g, j1 + dm, k)
                                                        c4 = coef4valJ4_2j(j4, j3, j2, j1, n, a, b, e, alpha, beta, g, j1 + dm, k)
                                                        if abs(c1) > 1e-9 or abs(c4) > 1e-9:
                                                            err = abs((c1 / loop_in_2j(b, a)) / (c4 / loop_in_2j(a, b)) + 1.0)
                                                            max_sym_err = max(max_sym_err, err)
                                                            sym_checked += 1
    assert max_sym_err < 1e-11 and sym_checked > 10000
    print(f"  Exact rotational-antisymmetry identity J1 = -J4_swapped verified on {sym_checked} nonzero elements (max_err={max_sym_err:.2e}).")

    # Verify exact K_5 = 8/9 on Livine-Speziale regular tetrahedron up to j=8 + LS(j=1) == |+q_max>
    max_k5_reg_err = 0.0
    for j_val in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0):
        j2 = int(round(2 * j_val))
        psi = livine_speziale_reg_tet(j_val)
        _, _, F1 = fmove_matrix(j2, j2, j2, j2, 1)
        _, _, F2 = fmove_matrix(j2, j2, j2, j2, 2)
        probs = [np.abs(psi) ** 2, np.abs(F1 @ psi) ** 2, np.abs(F2 @ psi) ** 2]
        i_arr = np.arange(j2 + 1, dtype=float)
        Cj = j_val * (j_val + 1.0)
        for p_ch in probs:
            max_k5_reg_err = max(max_k5_reg_err, abs(float(np.sum(p_ch * i_arr * (i_arr + 1.0))) / Cj - 4.0 / 3.0))
    assert max_k5_reg_err < 1e-13
    _, _, pp_j1, _, _, _ = canonical_max_q_states(2, 2, 2, 2)
    ls_j1 = livine_speziale_reg_tet(1.0)
    assert abs(abs(np.vdot(pp_j1, ls_j1)) - 1.0) < 1e-14
    print(f"  Livine-Speziale regular tetrahedron <I^2>/J^2 = 4/3 & R_K5 = 8/9 verified j=0.5..8.0 (max_err={max_k5_reg_err:.2e}); |<+q_max|LS(j=1)>| = 1.")

    print("  Large-spin scaling on Livine-Speziale regular tetrahedron (V, A_inner, cos theta_13):")
    for j_val in (1.0, 2.0, 3.0, 4.0, 5.0):
        j2 = int(round(2 * j_val))
        psi = livine_speziale_reg_tet(j_val)
        Cj = j_val * (j_val + 1.0)
        s0 = {canon_state((j2, j2, j2, j2, j2, j2, j2, j2, 2 * i)): psi[i] for i in range(j2 + 1) if abs(psi[i]) > 1e-14}
        s1 = apply_C_norm(s0, "gc")
        Vs0, Vs1 = apply_V_norm(s0), apply_V_norm(s1)
        CVs0 = apply_C_norm(Vs0, "gc")
        V0_j = inner_prod(s0, Vs0).real
        C2_j = inner_prod(s1, s1).real
        c2_V = inner_prod(s1, Vs1).real - inner_prod(CVs0, s1).real
        f_opp = sum(abs(a) ** 2 for st, a in s1.items() if sum(x - j2 for x in st[4:8]) == 0) / C2_j
        assert abs(f_opp - 1.0) < 1e-14
        A0_j = 4.0 * math.sqrt(Cj)
        c2_A = sum(abs(a) ** 2 * sum(math.sqrt(0.5 * x * (0.5 * x + 1.0)) for x in st[4:8]) for st, a in s1.items()) - A0_j * C2_j

        def apply_cos13_gc(vec):
            out = {}
            for st, amp in vec.items():
                j1s, j3s, is_ = 0.5 * st[4], 0.5 * st[6], 0.5 * st[8]
                denom = 2.0 * math.sqrt(j1s * (j1s + 1.0) * j3s * (j3s + 1.0))
                val = (is_ * (is_ + 1.0) - j1s * (j1s + 1.0) - j3s * (j3s + 1.0)) / denom if denom > 0 else 0.0
                out[st] = amp * val
            return out

        cos0 = apply_cos13_gc(s0)
        c2_cos13 = inner_prod(s1, apply_cos13_gc(s1)).real - inner_prod(apply_C_norm(cos0, "gc"), s1).real
        assert abs(inner_prod(s0, cos0).real - (-1.0 / 3.0)) < 1e-13
        print(f"    j={j_val:3.1f}: V0={V0_j:7.4f}, <C^2>={C2_j:7.3f}, c2_V={c2_V:+7.4f} (c2_V/V0={c2_V/V0_j:+.4f}), c2_A/A0={c2_A/A0_j:+.5f}, c2_cos13={c2_cos13:+.5f}, frac_opp={f_opp:.6f}")

    # Canonical asymmetric-spin state (1,2,3,2) via non-degenerate |+q_max> (plus parity states)
    _, _, pp_a, pm_a, ve_a, vo_a = canonical_max_q_states(2, 4, 6, 4)
    m_b = abs(2 - 6)
    asym_f = {}
    for nm, pv in [("+q_max", pp_a), ("-q_max", pm_a), ("v_max,+", ve_a), ("v_max,-", vo_a)]:
        s0_a = {canon_state((2, 4, 6, 4, 2, 4, 6, 4, k)): pv[(k - m_b) // 2]
                for k in range(max(abs(2 - 6), abs(4 - 4)), min(2 + 6, 4 + 4) + 1, 2)
                if abs(pv[(k - m_b) // 2]) > 1e-14}
        s1_a = apply_C_norm(s0_a, "gc")
        C2_a = inner_prod(s1_a, s1_a).real
        asym_f[nm] = sum(abs(a) ** 2 for st, a in s1_a.items() if sum(st[4 + idx] - (2, 4, 6, 4)[idx] for idx in range(4)) != 0) / C2_a
    assert abs(asym_f["+q_max"] - asym_f["-q_max"]) < 1e-14 and asym_f["+q_max"] > 0.14
    print(f"  Asymmetric spins (1,2,3,2) canonical same-sign fraction: |+-q_max>={asym_f['+q_max']:.6f} (|v_max,+>={asym_f['v_max,+']:.6f}, |v_max,->={asym_f['v_max,-']:.6f}).")

    # All-observable O(N^2) and O(N^4) ratios on exact S_4-symmetric K_5 j=1/2 (LS reg tet)
    psi_ls_h = livine_speziale_reg_tet(0.5)
    s0_gc_h = {canon_state((1, 1, 1, 1, 1, 1, 1, 1, 2 * i)): psi_ls_h[i] for i in range(2)}
    s1_gc_h = apply_C_norm(s0_gc_h, "gc")
    s2_gc_h = apply_C_norm(s1_gc_h, "gc")
    s0_gp_h = build_k5_product_state(1, psi_ls_h, psi_ls_h)
    s1_gp_h = apply_C_K5(s0_gp_h)
    s2_gp_h = apply_C_K5(s1_gp_h)

    def obs_c2_c4(s0, s1, s2, appO, appC):
        Os0, Os1, Os2 = appO(s0), appO(s1), appO(s2)
        COs0, COs1 = appC(Os0), appC(Os1)
        C2Os0 = appC(COs0)
        O0 = inner_prod(s0, Os0).real
        c2 = inner_prod(s1, Os1).real - inner_prod(s1, COs0).real
        c4 = (0.25 * inner_prod(s2, Os2).real
              - (1.0 / 3.0) * inner_prod(COs1, s2).real
              + (1.0 / 12.0) * inner_prod(s2, C2Os0).real)
        return O0, c2, c4

    def app_A_in_gc(v): return {st: a * sum(math.sqrt(0.5 * x * (0.5 * x + 1.0)) for x in st[4:8]) for st, a in v.items()}
    def app_A_in_gp(v): return {st: a * sum(math.sqrt(0.5 * x * (0.5 * x + 1.0)) for x in st[0:4]) for st, a in v.items()}
    def app_A_br_gc(v): return {st: a * sum(math.sqrt(0.5 * st[idx + 1] * (0.5 * st[idx + 1] + 1.0)) for idx in range(9, len(st), 4)) for st, a in v.items()}
    def app_A_br_gp(v): return {st: a * sum(math.sqrt(0.5 * x * (0.5 * x + 1.0)) for x in st[5:11]) for st, a in v.items()}
    def app_c13_gc(v):
        out = {}
        for st, a in v.items():
            j1s, j3s, is_ = 0.5 * st[4], 0.5 * st[6], 0.5 * st[8]
            den = 2.0 * math.sqrt(j1s * (j1s + 1.0) * j3s * (j3s + 1.0))
            out[st] = a * ((is_ * (is_ + 1.0) - j1s * (j1s + 1.0) - j3s * (j3s + 1.0)) / den if den > 0 else 0.0)
        return out
    def app_c13_gp(v):
        out = {}
        for st, a in v.items():
            j1s, j3s, is_ = 0.5 * st[0], 0.5 * st[2], 0.5 * st[4]
            den = 2.0 * math.sqrt(j1s * (j1s + 1.0) * j3s * (j3s + 1.0))
            out[st] = a * ((is_ * (is_ + 1.0) - j1s * (j1s + 1.0) - j3s * (j3s + 1.0)) / den if den > 0 else 0.0)
        return out
    def app_V2_gc(v): return apply_V_norm(apply_V_norm(v))
    def app_V2_gp(v): return apply_V_K5(apply_V_K5(v))

    print("  All-observable O(N^2) & rescaling-invariant O(N^4) ratios on S_4-symmetric K_5 j=1/2 (LS reg tet):")
    obs_store = {}
    for oname, ogc, ogp in [
        ("V", apply_V_norm, apply_V_K5),
        ("V^2", app_V2_gc, app_V2_gp),
        ("A_inner", app_A_in_gc, app_A_in_gp),
        ("cos(theta_13)", app_c13_gc, app_c13_gp),
    ]:
        o0g, c2g, c4g = obs_c2_c4(s0_gc_h, s1_gc_h, s2_gc_h, ogc, lambda x: apply_C_norm(x, "gc"))
        o0p, c2p, c4p = obs_c2_c4(s0_gp_h, s1_gp_h, s2_gp_h, ogp, apply_C_K5)
        r2, r4 = c2p / c2g, c4p / c4g
        K_O = r4 / (r2 * r2)
        assert abs(r2 - 8.0 / 9.0) < 1e-13
        obs_store[oname] = (o0g, c2g, c4g, c2p, c4p)
        print(f"    {oname:14s}: c2_gp/gc={r2:.6f} (exact 8/9), c4_gp/gc={r4:+.6f}, rescaling-inv K_O={K_O:+.6f}")
    V0h, c2Vg, c4Vg, c2Vp, c4Vp = obs_store["V"]
    _, c2V2g, c4V2g, c2V2p, c4V2p = obs_store["V^2"]
    c2Varg, c2Varp = c2V2g - 2 * V0h * c2Vg, c2V2p - 2 * V0h * c2Vp
    c4Varg, c4Varp = c4V2g - 2 * V0h * c4Vg - c2Vg ** 2, c4V2p - 2 * V0h * c4Vp - c2Vp ** 2
    r2_var, r4_var = c2Varp / c2Varg, c4Varp / c4Varg
    assert abs(r2_var - 8.0 / 9.0) < 1e-13
    print(f"    {'Var(V)':14s}: c2_gp/gc={r2_var:.6f} (exact 8/9), c4_gp/gc={r4_var:+.6f}, rescaling-inv K_Var={r4_var/(r2_var**2):+.6f}")
    _, c2_br_g, _ = obs_c2_c4(s0_gc_h, s1_gc_h, s2_gc_h, app_A_br_gc, lambda x: apply_C_norm(x, "gc"))
    _, c2_br_p, _ = obs_c2_c4(s0_gp_h, s1_gp_h, s2_gp_h, app_A_br_gp, apply_C_K5)
    r2_br = c2_br_p / c2_br_g
    assert r2_br < 0.05
    print(f"    {'A_bridge':14s}: c2_gp/gc={r2_br:.6f} (under kappa=sqrt(9/8): {(9/8)*r2_br:.6f} -- fails by ~48x!)")

    # ------------------------------------------------------------------
    # CHECK 3: Theorem 2 — Single-Loop 2-Step Norm Ratios (eps = 0, int >= 1, half-int >= 1/2),
    #          Closed K_5 Interference, Coupling Rescaling kappa = sqrt(9/8), & Canonical Spin-1
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("CHECK 3: Theorem 2 (Single-Loop 2-Step Norm Ratios, K_5 Interference & Rescaling)")
    print("=" * 78)

    # 3a: Exact single-loop 2-step asymptotic check at j=200 for eps=0, integer >= 1, and half-integer >= 1/2
    j_big = 200
    j2_big = 400

    def one_step_single_loop(eps2, Ia2, Ib2):
        tot = 0.0
        for dg1 in (-1, 1):
            gam = eps2 + dg1
            if gam < 0:
                continue
            s1a = sixj_2j(1, j2_big + 1, j2_big, Ia2, eps2, gam)
            s1b = sixj_2j(j2_big, j2_big - 1, 1, gam, eps2, Ib2)
            f1 = math.sqrt(qdim(j2_big) ** 2 * qdim(j2_big + 1) * qdim(j2_big - 1) * qdim(eps2) * qdim(gam)) * s1a * s1b
            tot += f1 * f1
        return tot

    def two_step_single_loop(eps2, Ia2, Ib2, da2, db2):
        amps = {}
        for dg1 in (-1, 1):
            gam = eps2 + dg1
            if gam < 0:
                continue
            s1a = sixj_2j(1, j2_big + 1, j2_big, Ia2, eps2, gam)
            s1b = sixj_2j(j2_big, j2_big - 1, 1, gam, eps2, Ib2)
            if s1a == 0.0 or s1b == 0.0:
                continue
            f1 = pmone_half(eps2 + gam + Ia2 + Ib2) * math.sqrt(qdim(j2_big) ** 2 * qdim(j2_big + 1) * qdim(j2_big - 1) * qdim(eps2) * qdim(gam)) * s1a * s1b
            for dg2 in (-1, 1):
                ep = gam + dg2
                if ep < 0:
                    continue
                s2a = sixj_2j(1, j2_big + 1 + da2, j2_big + 1, Ia2, gam, ep)
                s2b = sixj_2j(j2_big - 1, j2_big - 1 + db2, 1, ep, gam, Ib2)
                if s2a == 0.0 or s2b == 0.0:
                    continue
                f2 = pmone_half(gam + ep + Ia2 + Ib2) * math.sqrt(qdim(j2_big + 1) * qdim(j2_big - 1) * qdim(j2_big + 1 + da2) * qdim(j2_big - 1 + db2) * qdim(gam) * qdim(ep)) * s2a * s2b
                amps[ep] = amps.get(ep, 0.0) + f1 * f2
        return sum(abs(v) ** 2 for v in amps.values())

    def exact_2step_asymp(e, da, db, mode="ret"):
        def Nv(ev, sd, dl, de):
            if dl == Fraction(1, 2) and de == Fraction(1, 2): return ev + sd + 1
            if dl == Fraction(1, 2) and de == Fraction(-1, 2): return ev - sd
            if dl == Fraction(-1, 2) and de == Fraction(1, 2): return ev - sd + 1
            return ev + sd
        R_ex = Fraction(1) if e == 0 else (1 - da * db / (e * (e + 1)))
        da2 = Fraction(-1, 2) if mode == "ret" else Fraction(1, 2)
        db2 = Fraction(1, 2) if mode == "ret" else Fraction(-1, 2)
        P2 = Fraction(0)
        for ep, g, de in [(e - 1, e - Fraction(1, 2), Fraction(-1, 2)), (e + 1, e + Fraction(1, 2), Fraction(1, 2))]:
            if ep >= 0 and g >= 0:
                t1 = Nv(e, -da, Fraction(1, 2), de) * Nv(e, -db, Fraction(-1, 2), de)
                t2 = Nv(g, Fraction(1, 2) - da, da2, de) * Nv(g, Fraction(-1, 2) - db, db2, de)
                if t1 > 0 and t2 > 0:
                    P2 += Fraction(t1 * t2, (2 * e + 1) * (2 * ep + 1) * (2 * g + 1) ** 2)
        if mode == "ret":
            amp = Fraction(0)
            for de, den_g in [(Fraction(1, 2), 2 * e + 2), (Fraction(-1, 2), 2 * e)]:
                if e + de >= 0:
                    n1a, n1b = Nv(e, -da, Fraction(1, 2), de), Nv(e, -db, Fraction(-1, 2), de)
                    if n1a > 0 and n1b > 0:
                        amp += Fraction(n1a * n1b, (2 * e + 1) * den_g)
            P2 += amp * amp
        else:
            rad = (e - da + 1) * (e + da) * (e + db + 1) * (e - db)
            if rad > 0:
                coeff = Fraction(1, (2 * e + 1) * (2 * e + 2)) + (Fraction(1, (2 * e + 1) * (2 * e)) if e >= Fraction(1, 2) else 0)
                P2 += coeff * coeff * rad
        return R_ex, P2 / Fraction(1, 3), (P2 / Fraction(1, 3)) / (R_ex * R_ex)

    gc_1 = one_step_single_loop(0, j2_big, j2_big)
    gc_2ret = two_step_single_loop(0, j2_big, j2_big, -1, +1)
    gc_2dbl = two_step_single_loop(0, j2_big, j2_big, +1, -1)
    print("  Single-loop 2-step norm ratio at j=200 (exact rational j->infty limits vs numerical):")
    # eps = 0 (GC reference itself) and integer eps >= 1 (Ia=Ib=j)
    for e_int in (0, 1, 2, 5, 20):
        R_e = one_step_single_loop(2 * e_int, j2_big, j2_big) / gc_1
        p_ret = two_step_single_loop(2 * e_int, j2_big, j2_big, -1, +1)
        p_dbl = two_step_single_loop(2 * e_int, j2_big, j2_big, +1, -1)
        inv_ret = p_ret / (R_e * R_e * gc_2ret)
        inv_dbl = p_dbl / (R_e * R_e * gc_2dbl)
        _, p2_ex, inv_ex = exact_2step_asymp(Fraction(e_int), Fraction(0), Fraction(0), "ret")
        _, p2_ex_d, _ = exact_2step_asymp(Fraction(e_int), Fraction(0), Fraction(0), "dbl")
        assert p2_ex == p2_ex_d
        assert abs(inv_ret - float(inv_ex)) < 2e-5 and abs(inv_dbl - float(inv_ex)) < 2e-5
        print(f"    int  eps={e_int:4.1f} (dIa= 0.0, dIb= 0.0): R={R_e:.6f}, K_ret={inv_ret:.6f}, K_dbl={inv_dbl:.6f}, exact={str(inv_ex):>7s} ({float(inv_ex):.6f})")
    # Half-integer eps >= 1/2 (Ia=j+dIa, Ib=j+dIb)
    for dIa2, dIb2 in [(+1, +1), (+1, -1)]:
        for e2 in (1, 3, 5, 39):
            Ia2, Ib2 = j2_big + dIa2, j2_big + dIb2
            R_e = one_step_single_loop(e2, Ia2, Ib2) / gc_1
            p_ret = two_step_single_loop(e2, Ia2, Ib2, -1, +1)
            p_dbl = two_step_single_loop(e2, Ia2, Ib2, +1, -1)
            inv_ret = p_ret / (R_e * R_e * gc_2ret)
            inv_dbl = p_dbl / (R_e * R_e * gc_2dbl)
            R_ex, p2_ex, inv_ex = exact_2step_asymp(Fraction(e2, 2), Fraction(dIa2, 2), Fraction(dIb2, 2), "ret")
            _, p2_ex_d, _ = exact_2step_asymp(Fraction(e2, 2), Fraction(dIa2, 2), Fraction(dIb2, 2), "dbl")
            assert p2_ex == p2_ex_d
            # O(1/j) finite-size correction at j=200 is ~1e-3 for dI != 0
            assert abs(inv_ret - float(inv_ex)) < 5e-3 and abs(inv_dbl - float(inv_ex)) < 5e-3
            print(f"    half eps={e2/2:4.1f} (dIa={dIa2/2:+.1f}, dIb={dIb2/2:+.1f}): R={R_e:.6f} (lim {str(R_ex):>5s}), "
                  f"P2/GC={p_ret/gc_2ret:.5f} (lim {str(p2_ex):>5s}), K_ret={inv_ret:.6f}, exact_K={float(inv_ex):.6f}")

    # 3b: Exact closed K_5 4th-order Hermiticity, adjacent-shared interference, & coupling rescaling kappa=sqrt(9/8)
    print("  Exact closed K_5 4th-order benchmarks & coupling rescaling kappa=sqrt(9/8):")
    kap2 = 9.0 / 8.0

    def eval_k5_case(label, j_two, psi_v0, psi_nb):
        Vmat = W4_matrix_2j(j_two, j_two, j_two, j_two)
        V0_k = float(np.real(psi_v0.conj() @ Vmat @ psi_v0))
        s0_gc_k = {canon_state((j_two, j_two, j_two, j_two, j_two, j_two, j_two, j_two, 2 * i)): psi_v0[i]
                   for i in range(j_two + 1) if abs(psi_v0[i]) > 1e-14}
        s1_gc_k = apply_C_norm(s0_gc_k, "gc")
        s2_gc_k = apply_C_norm(s1_gc_k, "gc")
        Vs1_gc_k, Vs2_gc_k = apply_V_norm(s1_gc_k), apply_V_norm(s2_gc_k)
        CVs1_gc_k = apply_C_norm(Vs1_gc_k, "gc")
        C2_gc_k = inner_prod(s1_gc_k, s1_gc_k).real
        C4_gc_k = inner_prod(s2_gc_k, s2_gc_k).real
        c2_gc_k = inner_prod(s1_gc_k, Vs1_gc_k).real - V0_k * C2_gc_k
        c4_gc_k = 0.25 * inner_prod(s2_gc_k, Vs2_gc_k).real - (1.0 / 3.0) * inner_prod(CVs1_gc_k, s2_gc_k).real + (1.0 / 12.0) * V0_k * C4_gc_k

        s0_gp_k = build_k5_product_state(j_two, psi_v0, psi_nb)
        s1_gp_k = apply_C_K5(s0_gp_k)
        s2_gp_k = apply_C_K5(s1_gp_k)
        Vs1_gp_k, Vs2_gp_k = apply_V_K5(s1_gp_k), apply_V_K5(s2_gp_k)
        CVs1_gp_k = apply_C_K5(Vs1_gp_k)
        C2_gp_k = inner_prod(s1_gp_k, s1_gp_k).real
        C4_gp_k = inner_prod(s2_gp_k, s2_gp_k).real
        h_err_k = abs(inner_prod(s0_gp_k, s2_gp_k).real - C2_gp_k)
        assert h_err_k < 1e-12
        c2_gp_k = inner_prod(s1_gp_k, Vs1_gp_k).real - V0_k * C2_gp_k
        c4_gp_k = 0.25 * inner_prod(s2_gp_k, Vs2_gp_k).real - (1.0 / 3.0) * inner_prod(CVs1_gp_k, s2_gp_k).real + (1.0 / 12.0) * V0_k * C4_gp_k
        R_k = C2_gp_k / C2_gc_k
        c2_r, c4_r, C4_r = c2_gp_k / c2_gc_k, c4_gp_k / c4_gc_k, C4_gp_k / C4_gc_k
        K_C, K_V = C4_r / (R_k * R_k), c4_r / (c2_r * c2_r)
        adj_gc = sum(abs(a) ** 2 for st, a in s2_gc_k.items() if (len(st) - 9) // 4 == 2 and _OPPOSITE[st[9]] != st[13])
        adj_gp = sum(abs(a) ** 2 for st, a in s2_gp_k.items()
                     if len([x for x in range(6) if st[5 + x] != j_two]) == 2
                     and _OPPOSITE[[x + 1 for x in range(6) if st[5 + x] != j_two][0]] != [x + 1 for x in range(6) if st[5 + x] != j_two][1])
        adj_boost = adj_gp / (R_k * R_k * adj_gc)
        assert adj_boost > 1.20
        print(f"    {label:28s}: R={R_k:.6f}, c4_r={c4_r:+.6f}, C4_r={C4_r:.6f}, K_V={K_V:+.6f}, K_C={K_C:.6f} "
              f"[k=sqrt(9/8): c2->{kap2*c2_r:.5f}, c4->{kap2**2*c4_r:+.5f}] adj={adj_boost:.5f} [herr={h_err_k:.1e}]")
        return R_k, c2_r, c4_r, C4_r, K_V, K_C

    e0_h, e1_h = np.array([1.0, 0.0]), np.array([0.0, 1.0])
    eval_k5_case("K5 j=1/2 (i0=0, nb=0)", 1, e0_h, e0_h)
    eval_k5_case("K5 j=1/2 (i0=0, nb=1)", 1, e0_h, e1_h)
    eval_k5_case("K5 j=1/2 (i0=1, nb=1)", 1, e1_h, e1_h)
    R_h_ls, _, _, _, KV_h_ls, KC_h_ls = eval_k5_case("K5 j=1/2 (LS reg tet all 5)", 1, psi_ls_h, psi_ls_h)
    assert abs(R_h_ls - 8.0 / 9.0) < 1e-13 and KV_h_ls > 1.10 and KC_h_ls > 1.12

    # K5 j=1: canonical S_4-symmetric LS reg tet (= |+q_max>) at all 5 vertices
    _, _, pp_1, pm_1, ve_1, vo_1 = canonical_max_q_states(2, 2, 2, 2)
    R_1_ls, _, c4_1_ls, C4_1_ls, KV_1_ls, KC_1_ls = eval_k5_case("K5 j=1 (LS/+q_max all 5)", 2, pp_1, pp_1)
    assert abs(R_1_ls - 8.0 / 9.0) < 1e-13 and KV_1_ls > 1.85 and KC_1_ls > 1.24

    # K5 j=1 (nb=i1): canonical states & exact 2D max-V degenerate-subspace range via 2x2 Gram matrices
    nb_i1 = np.array([0.0, 1.0, 0.0])
    R_1_qp, _, c4_1_qp, C4_1_qp, _, _ = eval_k5_case("K5 j=1 (|+q_max>, nb=i1)", 2, pp_1, nb_i1)
    R_1_qm, _, c4_1_qm, C4_1_qm, _, _ = eval_k5_case("K5 j=1 (|-q_max>, nb=i1)", 2, pm_1, nb_i1)
    assert abs(c4_1_qp - c4_1_qm) < 1e-12 and abs(R_1_qp - 85.0 / 96.0) < 1e-12

    # Precompute 2x2 Gram matrices in {|v_max,+>, |v_max,->} for exact Bloch-sphere [min, max]
    V0_1 = math.sqrt(float(np.linalg.eigvalsh(Q4_matrix_2j(2, 2, 2, 2))[-1]))
    s0_gc_e = {canon_state((2, 2, 2, 2, 2, 2, 2, 2, 2 * i)): ve_1[i] for i in range(3) if abs(ve_1[i]) > 1e-14}
    s0_gc_o = {canon_state((2, 2, 2, 2, 2, 2, 2, 2, 2 * i)): vo_1[i] for i in range(3) if abs(vo_1[i]) > 1e-14}
    s1_gc_e, s1_gc_o = apply_C_norm(s0_gc_e, "gc"), apply_C_norm(s0_gc_o, "gc")
    s2_gc_e, s2_gc_o = apply_C_norm(s1_gc_e, "gc"), apply_C_norm(s1_gc_o, "gc")
    Vs1_gc_e, Vs1_gc_o = apply_V_norm(s1_gc_e), apply_V_norm(s1_gc_o)
    Vs2_gc_e, Vs2_gc_o = apply_V_norm(s2_gc_e), apply_V_norm(s2_gc_o)
    CVs1_gc_e, CVs1_gc_o = apply_C_norm(Vs1_gc_e, "gc"), apply_C_norm(Vs1_gc_o, "gc")

    s0_gp_e = build_k5_product_state(2, ve_1, nb_i1)
    s0_gp_o = build_k5_product_state(2, vo_1, nb_i1)
    s1_gp_e, s1_gp_o = apply_C_K5(s0_gp_e), apply_C_K5(s0_gp_o)
    s2_gp_e, s2_gp_o = apply_C_K5(s1_gp_e), apply_C_K5(s1_gp_o)
    Vs1_gp_e, Vs1_gp_o = apply_V_K5(s1_gp_e), apply_V_K5(s1_gp_o)
    Vs2_gp_e, Vs2_gp_o = apply_V_K5(s2_gp_e), apply_V_K5(s2_gp_o)
    CVs1_gp_e, CVs1_gp_o = apply_C_K5(Vs1_gp_e), apply_C_K5(Vs1_gp_o)

    def gram2(u, v):
        return np.array([
            [inner_prod(u[0], v[0]), inner_prod(u[0], v[1])],
            [inner_prod(u[1], v[0]), inner_prod(u[1], v[1])],
        ], dtype=np.complex128)

    MC2_g = gram2((s1_gc_e, s1_gc_o), (s1_gc_e, s1_gc_o))
    MC4_g = gram2((s2_gc_e, s2_gc_o), (s2_gc_e, s2_gc_o))
    Mc2_g = gram2((s1_gc_e, s1_gc_o), (Vs1_gc_e, Vs1_gc_o)) - V0_1 * MC2_g
    Mc4_g = (0.25 * gram2((s2_gc_e, s2_gc_o), (Vs2_gc_e, Vs2_gc_o))
             - (1.0 / 6.0) * (gram2((CVs1_gc_e, CVs1_gc_o), (s2_gc_e, s2_gc_o)) + gram2((s2_gc_e, s2_gc_o), (CVs1_gc_e, CVs1_gc_o)))
             + (1.0 / 12.0) * V0_1 * MC4_g)
    MC2_p = gram2((s1_gp_e, s1_gp_o), (s1_gp_e, s1_gp_o))
    MC4_p = gram2((s2_gp_e, s2_gp_o), (s2_gp_e, s2_gp_o))
    Mc2_p = gram2((s1_gp_e, s1_gp_o), (Vs1_gp_e, Vs1_gp_o)) - V0_1 * MC2_p
    Mc4_p = (0.25 * gram2((s2_gp_e, s2_gp_o), (Vs2_gp_e, Vs2_gp_o))
             - (1.0 / 6.0) * (gram2((CVs1_gp_e, CVs1_gp_o), (s2_gp_e, s2_gp_o)) + gram2((s2_gp_e, s2_gp_o), (CVs1_gp_e, CVs1_gp_o)))
             + (1.0 / 12.0) * V0_1 * MC4_p)

    def gen_range(A, B):
        evB, ecB = np.linalg.eigh(B)
        s = 1.0 if evB[0] > 0 else -1.0
        evBs, ecBs = np.linalg.eigh(s * B)
        Bisq = (ecBs / np.sqrt(evBs)) @ ecBs.conj().T
        gev = np.linalg.eigvalsh(Bisq @ (s * A) @ Bisq)
        return float(gev[0]), float(gev[1])

    R_rng = gen_range(MC2_p, MC2_g)
    c4_rng = gen_range(Mc4_p, Mc4_g)
    C4_rng = gen_range(MC4_p, MC4_g)
    c4_ve = float(Mc4_p[0, 0].real / Mc4_g[0, 0].real)
    c4_vo = float(Mc4_p[1, 1].real / Mc4_g[1, 1].real)
    assert abs(c4_ve - 1.376273) < 1e-5 and abs(c4_vo - 1.449242) < 1e-5
    print(f"    K5 j=1 (nb=i1) parity states: |v_max,+> c4_r={c4_ve:+.6f} (R={MC2_p[0,0].real/MC2_g[0,0].real:.6f}), "
          f"|v_max,-> c4_r={c4_vo:+.6f} (R={MC2_p[1,1].real/MC2_g[1,1].real:.6f})")
    print(f"    K5 j=1 (nb=i1) exact 2D max-V subspace range: R in [{R_rng[0]:.6f}, {R_rng[1]:.6f}], "
          f"c4_r in [{c4_rng[0]:.6f}, {c4_rng[1]:.6f}], C4_r in [{C4_rng[0]:.6f}, {C4_rng[1]:.6f}]")

    # 3c: K_5 Krylov unitary evolution (j=1/2, i0=0, nb=1 AND S_4-symmetric LS reg tet with/without kappa=sqrt(9/8))
    s0_k5_u = {(1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2): 1.0}
    tay_k5, curv_k5 = krylov_evolution(s0_k5_u, apply_C_K5, apply_V_K5, K_dim=4)
    print(f"  K5-GP unitary (j=1/2, i0=0, nb=1): c2={tay_k5[2]:+.6f}, c4={tay_k5[4]:+.6f}, c6={tay_k5[6]:+.6f}")
    print(f"    Krylov unitary <V(N)>/V_scale: N=0.20:{curv_k5[0.2]:.4f}, N=0.35:{curv_k5[0.35]:.4f}, N=0.50:{curv_k5[0.5]:.4f} (V(0)={tay_k5[0]:.4f})")

    kap = math.sqrt(9.0 / 8.0)
    N_base = (0.0, 0.1, 0.2, 0.35, 0.5)
    N_both = tuple(sorted(set(N_base) | {kap * x for x in N_base}))
    tay_gc_ls, curv_gc_ls = krylov_evolution(s0_gc_h, lambda v: apply_C_norm(v, "gc"), apply_V_norm, K_dim=4, N_grid=N_base)
    tay_k5_ls, curv_k5_ls = krylov_evolution(s0_gp_h, apply_C_K5, apply_V_K5, K_dim=4, N_grid=N_both)
    print(f"  K5-GP unitary (j=1/2, LS reg tet all 5): c2={tay_k5_ls[2]:+.6f}, c4={tay_k5_ls[4]:+.6f}, c6={tay_k5_ls[6]:+.6f}")
    print(f"    Rescaled kappa=sqrt(9/8):              c2={kap**2*tay_k5_ls[2]:+.6f}, c4={kap**4*tay_k5_ls[4]:+.6f} (c4_resc/c4_gc={kap**4*tay_k5_ls[4]/tay_gc_ls[4]:.6f}), "
          f"c6={kap**6*tay_k5_ls[6]:+.6f} (c6_resc/c6_gc={kap**6*tay_k5_ls[6]/tay_gc_ls[6]:.6f})")
    for Nv in (0.1, 0.2, 0.35, 0.5):
        d_gc = curv_gc_ls[Nv] - tay_gc_ls[0]
        d_u = curv_k5_ls[Nv] - tay_k5_ls[0]
        d_r = curv_k5_ls[kap * Nv] - tay_k5_ls[0]
        print(f"    N={Nv:.2f}: V_gc={curv_gc_ls[Nv]:.4f}, V_k5={curv_k5_ls[Nv]:.4f}, V_k5(resc)={curv_k5_ls[kap*Nv]:.4f} "
              f"| rel_err(Delta V): unresc={abs(d_u-d_gc)/abs(d_gc):.4f}, resc={abs(d_r-d_gc)/abs(d_gc):.4f}")

    # ------------------------------------------------------------------
    # CHECK 4: Theorem 3 — Canonical Coherent-State Z_2 Parity Obstruction & Backend Invariance
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("CHECK 4: Theorem 3 (Canonical |+-q_max> Coherent-State Z_2 Parity & Invariance)")
    print("=" * 78)
    j0_2, eps0_2, sig = 4, 3, 0.9
    a_list = list(range(j0_2 - 2, j0_2 + 3))
    e_list = list(range(eps0_2 - 2, eps0_2 + 3))
    ev_plus_cache, ev_minus_cache = {}, {}
    rng_inv = np.random.default_rng(2026)
    max_rot_err = 0.0
    min_q_gap = 1e9
    for a2 in a_list:
        for b2 in a_list:
            if (a2 - b2) % 2 != 0:
                continue
            _, gap, pp, pm, _, _ = canonical_max_q_states(j0_2, b2, a2, j0_2)
            min_q_gap = min(min_q_gap, gap)
            ev_plus_cache[(a2, b2)] = pp
            ev_minus_cache[(a2, b2)] = pm
            # Verify strict backend invariance under random unitary conjugation U Q U^dag
            Q = Q4_matrix_2j(j0_2, b2, a2, j0_2)
            dim = Q.shape[0]
            A_r = rng_inv.normal(size=(dim, dim)) + 1j * rng_inv.normal(size=(dim, dim))
            U_r, _ = np.linalg.qr(A_r)
            _, ec_rot = np.linalg.eigh(U_r @ Q @ U_r.conj().T)
            v_back = U_r.conj().T @ ec_rot[:, -1]
            idx_min = (max(abs(j0_2 - a2), abs(b2 - j0_2)) - abs(j0_2 - a2)) // 2
            v_back *= np.exp(-1j * np.angle(v_back[idx_min]))
            max_rot_err = max(max_rot_err, float(np.linalg.norm(v_back - pp)))
    assert min_q_gap > 5.0 and max_rot_err < 1e-13
    print(f"  All 13 (a,b) oriented-volume |+q_max> states strictly simple (min Q-gap={min_q_gap:.4f}), random-U invariance err={max_rot_err:.2e}.")

    def app_loc2_only(vec):
        res = defaultdict(complex)
        for st, amp in vec.items():
            den = amp / norm_factor_state(st)
            slot = 0 if (len(st) > 9 and st[9] == 2) else None
            for ost, oamp in _apply_loop_action(st, 2, existing_slot=slot).items():
                res[ost] += den * oamp * norm_factor_state(ost)
        return {k: v for k, v in res.items() if abs(v) > 1e-14}

    for sign_lbl, cache in [("|+q_max>", ev_plus_cache), ("|-q_max>", ev_minus_cache)]:
        print(f"  Canonical orientation {sign_lbl}:")
        for phi in (0.0, math.pi / 4, math.pi / 2):
            psi_gp, psi_gc = {}, {}
            for a2 in a_list:
                for b2 in a_list:
                    if (a2 - b2) % 2 != 0:
                        continue
                    v = cache[(a2, b2)]
                    mb = abs(j0_2 - a2)
                    da, db = 0.5 * (a2 - j0_2), 0.5 * (b2 - j0_2)
                    w0 = math.exp(-(da * da + db * db) / (2 * sig * sig)) * np.exp(1j * phi * (da - db))
                    for k in range(max(abs(j0_2 - a2), abs(b2 - j0_2)), min(j0_2 + a2, b2 + j0_2) + 1, 2):
                        ck = v[(k - mb) // 2]
                        if abs(ck) > 1e-14:
                            psi_gc[canon_state((j0_2, b2, a2, j0_2, j0_2, b2, a2, j0_2, k))] = w0 * ck
                    for e2 in e_list:
                        if not (_tri_2j(a2, j0_2, e2) and _tri_2j(b2, j0_2, e2)):
                            continue
                        de = 0.5 * (e2 - eps0_2)
                        w = math.exp(-(da * da + db * db + de * de) / (2 * sig * sig)) * np.exp(1j * phi * (da - db))
                        for k in range(max(abs(j0_2 - a2), abs(b2 - j0_2)), min(j0_2 + a2, b2 + j0_2) + 1, 2):
                            ck = v[(k - mb) // 2]
                            if abs(ck) > 1e-14:
                                psi_gp[canon_state((j0_2, j0_2, j0_2, j0_2, j0_2, b2, a2, j0_2, k, 2, e2, j0_2, j0_2))] = w * ck
            n_gp = math.sqrt(inner_prod(psi_gp, psi_gp).real)
            psi_gp = {k: v / n_gp for k, v in psi_gp.items()}
            n_gc = math.sqrt(inner_prod(psi_gc, psi_gc).real)
            psi_gc = {k: v / n_gc for k, v in psi_gc.items()}

            V_gp, C_gp = apply_V_norm(psi_gp), app_loc2_only(psi_gp)
            expC_gp = inner_prod(psi_gp, C_gp).real
            dV_gp = -2.0 * inner_prod(C_gp, V_gp).imag
            V_gc, C_gc = apply_V_norm(psi_gc), apply_C_norm(psi_gc, "gc")
            expC_gc_fix = inner_prod(psi_gc, C_gc).real
            dV_gc_fix = -2.0 * inner_prod(C_gc, V_gc).imag
            C_gc_dr = apply_C_norm(psi_gp, "gc")
            expC_gc_dr = inner_prod(psi_gp, C_gc_dr).real
            dV_gc_dr = -2.0 * inner_prod(C_gc_dr, V_gp).imag
            C2_dr = inner_prod(C_gc_dr, C_gc_dr).real
            leak = sum(abs(v) ** 2 for k, v in C_gc_dr.items() if len(k) > 13 or (len(k) > 9 and k[9] != 2)) / C2_dr
            assert abs(expC_gc_fix) < 1e-14 and abs(dV_gc_fix) < 1e-14
            assert abs(expC_gc_dr - expC_gp) < 1e-13 and abs(dV_gc_dr - dV_gp) < 1e-13
            assert leak > 0.70
            if phi == 0.0:
                assert abs(expC_gp) < 1e-12 and abs(dV_gp) < 1e-12
            print(f"    phi={phi:5.3f}: GP <C>={expC_gp:+.6f}, d<V>/dN={dV_gp:+.6f} | GC(fixed) <C>={expC_gc_fix:+.1e}, d<V>/dN={dV_gc_fix:+.1e} | GC(1-dressed) leak={100*leak:.2f}%")

    # ------------------------------------------------------------------
    # CHECK 5: Theorem 4 — Assanioussi & Zeiss (arXiv:2608.31152) RG Flow
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("CHECK 5: Theorem 4 (Assanioussi-Zeiss Betti-Number Decoupling & RG Flow)")
    print("=" * 78)

    h1_L2 = [(a, b, i2) for a in (1, 2) for b in range(a, 3) for i2 in range(0, min(2 * a, 2 * b) + 1, 2)]
    idx_h1 = {st: k for k, st in enumerate(h1_L2)}
    h2_L2 = [("D", 1, 1, 2), ("D", 1, 2, 2), ("D", 2, 2, 2), ("T", 1, 1, 2), ("T", 2, 2, 2)]
    B2 = np.zeros((len(h1_L2), len(h2_L2)))
    for col, st in enumerate(h2_L2):
        if st[0] == "D":
            B2[idx_h1[(st[1], st[2], st[3])], col] = 1.0
        else:
            edges = list(st[1:])
            for r in range(3):
                e_r = edges[r]
                a, b = sorted(edges[:r] + edges[r + 1:])
                for i2 in range(0, min(2 * a, 2 * b) + 1, 2):
                    sgn = -1.0 if (((a + b + i2 + e_r) // 2) & 1) else 1.0
                    B2[idx_h1[(a, b, i2)], col] += sgn * math.sqrt(qdim(e_r) * qdim(i2)) * sixj_2j(a, b, e_r, b, a, i2) / 3.0
    M2 = np.eye(len(h1_L2)) + B2 @ B2.T
    ev2, ec2 = np.linalg.eigh(M2)
    M2_isq = (ec2 / np.sqrt(ev2)) @ ec2.T
    E12_su2 = np.vstack([M2_isq, B2.T @ M2_isq])
    iso_su2_err = np.max(np.abs(E12_su2.T @ E12_su2 - np.eye(len(h1_L2))))
    assert iso_su2_err < 1e-14
    print(f"  Exact SU(2) E_{{1,2}}^(L=2) (j<=1, p=3): dim H_1=7, dim H_{{2\\1}}=5, iso_err={iso_su2_err:.2e}")

    def canon_g3(ks, ls):
        kmat = [[0, ks[0], ks[1]], [ks[0], 0, ks[2]], [ks[1], ks[2], 0]]
        best = min(((kmat[a][b], kmat[a][c], kmat[b][c]), (ls[a], ls[b], ls[c])) for a, b, c in permutations((0, 1, 2)))
        return (3, best[0], best[1])

    def build_gL(L, p_max=4):
        g1 = [(1, (), (L,))]
        g2 = [(2, (k12,), (L1, L - (k12 - 1) - L1))
              for k12 in range(2, p_max + 1, 2) if L >= k12 - 1
              for L1 in range(0, (L - (k12 - 1)) // 2 + 1)
              if k12 + 2 * L1 >= 4 and k12 + 2 * (L - (k12 - 1) - L1) >= 4]
        g3s = set()
        for k12 in range(p_max + 1):
            for k13 in range(p_max + 1):
                for k23 in range(p_max + 1):
                    if (k12 > 0) + (k13 > 0) + (k23 > 0) < 2:
                        continue
                    if (k12 + k13) % 2 or (k12 + k23) % 2 or (k13 + k23) % 2:
                        continue
                    rem = L - (k12 + k13 + k23 - 2)
                    if rem < 0:
                        continue
                    for L1 in range(rem + 1):
                        if k12 + k13 + 2 * L1 < 4:
                            continue
                        for L2 in range(rem - L1 + 1):
                            L3 = rem - L1 - L2
                            if k12 + k23 + 2 * L2 >= 4 and k13 + k23 + 2 * L3 >= 4:
                                g3s.add(canon_g3((k12, k13, k23), (L1, L2, L3)))
        return g1, g2, sorted(g3s)

    def cg_3to2(gr, p_max=4):
        _, (k12, k13, k23), (L1, L2, L3) = gr
        kmat = [[0, k12, k13], [k12, 0, k23], [k13, k23, 0]]
        ls = [L1, L2, L3]
        outs = []
        for a, b, c in ((0, 1, 2), (0, 2, 1), (1, 2, 0)):
            kab = kmat[a][b]
            if kab == 0:
                continue
            Lab, Lc, kext = ls[a] + ls[b] + kab - 1, ls[c], kmat[a][c] + kmat[b][c]
            if kext <= p_max:
                outs.extend([(2, (kext,), tuple(sorted((Lab, Lc))))] * kab)
            else:
                ex = kext - p_max
                for _ in range(kab):
                    for d1 in range(ex + 1):
                        outs.append((2, (p_max,), tuple(sorted((Lab + d1, Lc + ex - d1)))))
        res = defaultdict(float)
        for o in outs:
            res[o] += 1.0 / len(outs)
        return res

    def polar_adj(C):
        ev, ec = np.linalg.eigh(C @ C.T)
        return C.T @ ((ec / np.sqrt(ev)) @ ec.T)

    sp = {}
    for L in (2, 3, 4, 5):
        g1, g2, g3 = build_gL(L)
        all_g = g1 + g2 + g3
        n1, n2, n3 = len(g1), len(g1) + len(g2), len(all_g)
        idx = {gr: i for i, gr in enumerate(all_g)}
        I1 = np.zeros((n3, n3))
        I1[0, :] = 1.0
        I2 = np.zeros((n3, n3))
        for i in range(n2):
            I2[i, i] = 1.0
        for gr in g3:
            for tgt, wt in cg_3to2(gr).items():
                I2[idx[tgt], idx[gr]] = wt
        U1s, U2s, U3s = polar_adj((I1 @ I2)[:n1, :]), polar_adj(I2[:n2, :]), np.eye(n3)
        E12, E23, E13 = U2s.T @ U1s, U3s.T @ U2s, U3s.T @ U1s
        assert np.max(np.abs(E12.T @ E12 - np.eye(n1))) < 1e-14
        assert np.max(np.abs(E23.T @ E23 - np.eye(n2))) < 1e-14
        assert np.max(np.abs(E23 @ E12 - E13)) < 1e-14
        sp[L] = {"all": all_g, "idx": idx, "n1": n1, "n2": n2, "n3": n3, "E12": E12, "E23": E23, "E13": E13}

    tn1, tn2, tn3 = sum(sp[L]["n1"] for L in (2, 3, 4, 5)), sum(sp[L]["n2"] for L in (2, 3, 4, 5)), sum(sp[L]["n3"] for L in (2, 3, 4, 5))
    E12_f, E23_f = np.zeros((tn2, tn1)), np.zeros((tn3, tn2))
    L1_m, L2_m, L3_m = np.zeros((tn1, tn1)), np.zeros((tn2, tn2)), np.zeros((tn3, tn3))
    o1 = o2 = o3 = 0
    for L in (2, 3, 4, 5):
        s = sp[L]
        E12_f[o2:o2 + s["n2"], o1:o1 + s["n1"]] = s["E12"]
        E23_f[o3:o3 + s["n3"], o2:o2 + s["n2"]] = s["E23"]
        L1_m[o1:o1 + s["n1"], o1:o1 + s["n1"]] = L * np.eye(s["n1"])
        L2_m[o2:o2 + s["n2"], o2:o2 + s["n2"]] = L * np.eye(s["n2"])
        L3_m[o3:o3 + s["n3"], o3:o3 + s["n3"]] = L * np.eye(s["n3"])
        o1 += s["n1"]
        o2 += s["n2"]
        o3 += s["n3"]
    comm12 = np.max(np.abs(E12_f @ L1_m - L2_m @ E12_f))
    comm23 = np.max(np.abs(E23_f @ L2_m - L3_m @ E23_f))
    assert comm12 == 0.0 and comm23 == 0.0
    E13_f = E23_f @ E12_f
    rng = np.random.default_rng(1672)
    dL_mat = np.abs(np.diag(L3_m)[:, None] - np.diag(L3_m)[None, :])
    H_gc_rand = rng.normal(size=(tn3, tn3)) * (dL_mat == 1)
    H_gc_rand = 0.5 * (H_gc_rand + H_gc_rand.T)
    H_gp_rand = rng.normal(size=(tn3, tn3)) * (dL_mat == 0)
    H_gp_rand = 0.5 * (H_gp_rand + H_gp_rand.T)
    dL1_mat = np.abs(np.diag(L1_m)[:, None] - np.diag(L1_m)[None, :])
    gc_to_gp_leak = np.max(np.abs((E13_f.T @ H_gc_rand @ E13_f) * (dL1_mat == 0)))
    gp_to_gc_leak = np.max(np.abs((E13_f.T @ H_gp_rand @ E13_f) * (dL1_mat == 1)))
    assert gc_to_gp_leak == 0.0 and gp_to_gc_leak == 0.0
    print(f"  Multi-level U(1) Eulerian (n=1..3, p=4, L=2..5): exact [E, L_hat] = ({comm12:.1e}, {comm23:.1e}), transitivity < 1e-14, RG cross-sector leak = ({gc_to_gp_leak:.1e}, {gp_to_gc_leak:.1e}).")

    for wname, wfn in [("uniform w_v=1", lambda v: 1.0), ("8/E(v)-weighted 6/(v-2)", lambda v: 6.0 / max(1, v - 2))]:
        print(f"  Graph-changing RG step ratios ({wname}):")
        for L in (3, 4):
            sL, sLp = sp[L], sp[L + 1]
            H3 = np.zeros((sLp["n3"], sL["n3"]))
            for col, gr in enumerate(sL["all"]):
                if gr[0] == 1:
                    H3[sLp["idx"][(1, (), (gr[2][0] + 1,))], col] += wfn(2 * gr[2][0])
                elif gr[0] == 2:
                    k12, (L1, L2) = gr[1][0], gr[2]
                    for idx_v, (d1, d2) in enumerate(((1, 0), (0, 1))):
                        H3[sLp["idx"][(2, (k12,), tuple(sorted((L1 + d1, L2 + d2))))], col] += wfn(k12 + 2 * (L1 if idx_v == 0 else L2))
                else:
                    ks, (L1, L2, L3) = gr[1], gr[2]
                    degs = (ks[0] + ks[1] + 2 * L1, ks[0] + ks[2] + 2 * L2, ks[1] + ks[2] + 2 * L3)
                    for idx_v, d in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
                        H3[sLp["idx"][canon_g3(ks, (L1 + d[0], L2 + d[1], L3 + d[2]))], col] += wfn(degs[idx_v])
            H1, H2 = H3[:sLp["n1"], :sL["n1"]], H3[:sLp["n2"], :sL["n2"]]
            r21 = float((sLp["E12"].T @ H2 @ sL["E12"])[0, 0] / H1[0, 0])
            r31 = float((sLp["E13"].T @ H3 @ sL["E13"])[0, 0] / H1[0, 0])
            r32 = float(np.sum(H2 * (sLp["E23"].T @ H3 @ sL["E23"])) / np.sum(H2 * H2))
            assert r21 > 1.0 and r31 > 1.0
            print(f"    L={L}->{L+1}: lambda_gc(2->1)={r21:.5f}, lambda_gc(3->2)={r32:.5f}, lambda_gc(3->1)={r31:.5f}")

    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
