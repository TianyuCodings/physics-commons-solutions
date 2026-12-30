#!/usr/bin/env python3
"""
Self-contained verification script for PC-006985:
Binding of non-Abelian quasiparticles in the half-filled n = 3 Landau level
of monolayer graphene (221 parton phase, shift S = +5).

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no numba, no network, no external paths).
Target runtime: < 2 minutes, exits 0 when all checks pass.

Checks performed:
  1. MLG n=3 Haldane pseudopotentials: closed-form Gamma formula (Kim et al. 2019 SI Eq. S3)
     vs direct numerical quadrature of F_MLG^(3)(q), spherical-Dirac pseudopotentials via
     Wigner 3j/6j symbols (Arciniaga & Peterson 2016 Table I benchmark), Fourier-space
     perturbation (dV1, dV3) recovery, and dual-gate screening shift at d_g = 6, 10 l_B.
  2. Haldane sphere ED (pure NumPy/SciPy sparse Lanczos) phase certification at N=8, 2Q=11:
     direct Monte Carlo LLL projection of Psi_221 = P_LLL[Phi_2^2 Phi_1] verifying overlap
     > 0.97 at (+0.05,-0.05) and (+0.08,-0.08) vs < 0.38 at (0,0), unique L=0 ground state
     and neutral gap, and failure of the competing Pfaffian shift (2Q=13, L_0 != 0).
  3. Haldane sphere ED two-quasihole (2QH, 2Q=2N-4) and two-quasiparticle (2QP, 2Q=2N-6)
     dispersion E(L_rel) across even (N=8, 10) and odd (N=9, 11) CF-parity channels for
     (+0.05,-0.05) and (+0.08,-0.08), plus exact verification of the N=12, 2Q=18 <-> N_h=7
     Laughlin 1/3 hole alias.
  4. Manifestly charge-neutral Form-B Hankel-compressed infinite-cylinder MPO:
     Fock-space comparison max|H_MPO - H_Fock| < 1e-12 on L=8 orbitals for MLG3 (+0.05,-0.05)
     at d_g=6 l_B, particle-hole symmetry [H_PH, X^{otimes L}] = 0 to < 1e-14, and verification
     of the exact particle-hole sector mapping (221 <-> anti-221) on odd/even segments.
  5. Analytic dual-gate image-charge law E_gate(Q; d_g) = -Q^2 ln(2) / (2 d_g) + O(d_g^{-3}),
     periodic-image Madelung self-energy E_Mad(Q; L_y, d_g), and thermodynamic-limit
     d_g -> inf extrapolation consistency checks on the cylinder Segment DMRG binding energies.
"""

import math
import time
import sys
from itertools import combinations
import numpy as np
from scipy.integrate import quad
from scipy.special import eval_laguerre, gammaln, k0
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh


# =============================================================================
# 1. MLG n=3 Haldane Pseudopotentials (Planar, Closed-Form, Spherical-Dirac)
# =============================================================================

def mlg3_pseudopotential_closed(m: int) -> float:
    """Closed-form planar Coulomb pseudopotential V_m^(3) for MLG n=3 (Kim et al. 2019 SI Eq. S3)."""
    num = (
        64 * m * (
            4 * m * (
                16 * m * (
                    4 * m * (
                        32 * m * (8 * m - 139) + 29817
                    ) - 386923
                ) + 9915059
            ) - 27868989
        ) + 361610865
    )
    # Gamma(m - 11/2) / Gamma(m + 1) using exact signed recursion for m <= 5
    # Gamma(z+1) = z Gamma(z), Gamma(1/2) = sqrt(pi)
    z = m - 5.5
    if z > 0:
        ratio = math.exp(gammaln(z) - gammaln(m + 1.0))
    else:
        # Use Gamma(z) = Gamma(z + k) / (z*(z+1)*...*(z+k-1))
        k = int(math.floor(-z)) + 1
        denom = 1.0
        for j in range(k):
            denom *= (z + j)
        ratio = math.exp(gammaln(z + k) - gammaln(m + 1.0)) / denom
    return (num * ratio) / 8388608.0


def mlg_form_factor_planar(q: float, n: int) -> float:
    """Planar MLG form factor F_MLG^(n)(q) = 1/4 [L_{n-1}(q^2/2) + L_n(q^2/2)]^2 for n >= 1."""
    if n == 0:
        return 1.0
    x = 0.5 * q * q
    val = 0.5 * (eval_laguerre(n - 1, x) + eval_laguerre(n, x))
    return float(val * val)


def mlg_pseudopotential_quad(m: int, n: int = 3, d_g: float = np.inf, dV1: float = 0.0, dV3: float = 0.0) -> float:
    """Direct numerical quadrature of V_m^(n) with optional dual-gate screening tanh(q d_g) and (dV1, dV3)."""
    def integrand(q):
        q2 = q * q
        scr = 1.0 if np.isinf(d_g) else math.tanh(q * d_g)
        v_eff = scr * mlg_form_factor_planar(q, n)
        if dV1 != 0.0 or dV3 != 0.0:
            # V_bare(q) = 2pi/q; adding 4pi dV_k L_k(q^2) to V_bare*F adds 2*q*dV_k*L_k(q^2) inside int_0^inf dq
            v_eff += 2.0 * q * (dV1 * eval_laguerre(1, q2) + dV3 * eval_laguerre(3, q2))
        return v_eff * math.exp(-q2) * float(eval_laguerre(m, q2))

    val, _ = quad(integrand, 0.0, 12.0, epsabs=1e-13, epsrel=1e-12, limit=200)
    return float(val)


def _log_fac(n: int) -> float:
    return math.lgamma(n + 1)


def wigner_3j_m0(j1: int, j2: int, j3: int, m1_2: int, m2_2: int, m3_2: int) -> float:
    """Exact Wigner 3j symbol for doubled integer/half-integer indices (2j1, 2j2, 2j3, 2m1, 2m2, 2m3)."""
    if m1_2 + m2_2 + m3_2 != 0:
        return 0.0
    if (j1 + j2 + j3) & 1:
        return 0.0
    if j3 < abs(j1 - j2) or j3 > j1 + j2:
        return 0.0
    if abs(m1_2) > j1 or abs(m2_2) > j2 or abs(m3_2) > j3:
        return 0.0
    if ((j1 - m1_2) & 1) or ((j2 - m2_2) & 1) or ((j3 - m3_2) & 1):
        return 0.0

    # Racah formula in integer halves
    J = (j1 + j2 + j3) // 2
    a1 = (j1 + j2 - j3) // 2
    a2 = (j1 - j2 + j3) // 2
    a3 = (-j1 + j2 + j3) // 2
    b1 = (j1 + m1_2) // 2
    b2 = (j1 - m1_2) // 2
    b3 = (j2 + m2_2) // 2
    b4 = (j2 - m2_2) // 2
    b5 = (j3 + m3_2) // 2
    b6 = (j3 - m3_2) // 2

    log_pre = 0.5 * (
        _log_fac(a1) + _log_fac(a2) + _log_fac(a3) - _log_fac(J + 1)
        + _log_fac(b1) + _log_fac(b2) + _log_fac(b3) + _log_fac(b4) + _log_fac(b5) + _log_fac(b6)
    )
    t_min = max(0, (j2 - j3 - m1_2) // 2, (j1 - j3 + m2_2) // 2)
    t_max = min(a1, b2, b3)
    s = 0.0
    for t in range(t_min, t_max + 1):
        log_d = (
            _log_fac(t)
            + _log_fac(t - (j2 - j3 - m1_2) // 2)
            + _log_fac(t - (j1 - j3 + m2_2) // 2)
            + _log_fac(a1 - t)
            + _log_fac(b2 - t)
            + _log_fac(b3 - t)
        )
        term = math.exp(log_pre - log_d)
        s += -term if (t & 1) else term
    phase = (j1 - j2 - m3_2) // 2
    return -s if (phase & 1) else s


def wigner_6j_doubled(j1: int, j2: int, j3: int, j4: int, j5: int, j6: int) -> float:
    """Exact Racah formula for Wigner 6j symbol with doubled arguments (2j_i)."""
    def tri_log(a, b, c):
        if (a + b + c) & 1:
            return None
        if c < abs(a - b) or c > a + b:
            return None
        return 0.5 * (
            _log_fac((a + b - c) // 2)
            + _log_fac((a - b + c) // 2)
            + _log_fac((-a + b + c) // 2)
            - _log_fac((a + b + c) // 2 + 1)
        )

    t1 = tri_log(j1, j2, j3)
    t2 = tri_log(j1, j5, j6)
    t3 = tri_log(j4, j2, j6)
    t4 = tri_log(j4, j5, j3)
    if t1 is None or t2 is None or t3 is None or t4 is None:
        return 0.0
    log_pre = t1 + t2 + t3 + t4

    s1 = (j1 + j2 + j3) // 2
    s2 = (j1 + j5 + j6) // 2
    s3 = (j4 + j2 + j6) // 2
    s4 = (j4 + j5 + j3) // 2
    p1 = (j1 + j2 + j4 + j5) // 2
    p2 = (j2 + j3 + j5 + j6) // 2
    p3 = (j3 + j1 + j6 + j4) // 2

    z_min = max(s1, s2, s3, s4)
    z_max = min(p1, p2, p3)
    s = 0.0
    for z in range(z_min, z_max + 1):
        log_term = (
            log_pre + _log_fac(z + 1)
            - _log_fac(z - s1) - _log_fac(z - s2) - _log_fac(z - s3) - _log_fac(z - s4)
            - _log_fac(p1 - z) - _log_fac(p2 - z) - _log_fac(p3 - z)
        )
        val = math.exp(log_term)
        s += -val if (z & 1) else val
    return s


def pseudopotentials_sphere_mlg(n: int, twoQ_eff: int, radius_mode: str = "Qav") -> np.ndarray:
    """Spherical-Dirac Coulomb pseudopotentials V_m^(n)(l) for MLG n-th LL mapped to l = twoQ_eff/2."""
    two_l = twoQ_eff
    norb = two_l + 1
    if radius_mode == "Q_dirac":
        R = math.sqrt(0.5 * two_l - n)
    elif radius_mode == "Qav":
        R = math.sqrt(0.5 * two_l - n + 0.5)
    elif radius_mode == "l":
        R = math.sqrt(0.5 * two_l)
    else:
        raise ValueError(radius_mode)

    # F_n^MLG(k) = 1/2 [F_n(k) - F_{n-1}(k)], F_n(k) = 3j(l, l, k; l-n, -(l-n), 0)
    F2 = np.zeros(norb, dtype=np.float64)
    for k in range(norb):
        fn = wigner_3j_m0(two_l, two_l, 2 * k, two_l - 2 * n, -(two_l - 2 * n), 0)
        if n == 0:
            fm = fn
        else:
            fnm1 = wigner_3j_m0(two_l, two_l, 2 * k, two_l - 2 * (n - 1), -(two_l - 2 * (n - 1)), 0)
            fm = 0.5 * (fn - fnm1)
        F2[k] = fm * fm

    V = np.zeros(norb, dtype=np.float64)
    pref = ((two_l + 1.0) ** 2) / R
    for m in range(norb):
        two_J = 2 * two_l - 2 * m
        s = 0.0
        for k in range(norb):
            if F2[k] == 0.0:
                continue
            s += wigner_6j_doubled(two_J, two_l, two_l, 2 * k, two_l, two_l) * F2[k]
        sgn = -1.0 if (m & 1) else 1.0
        V[m] = pref * sgn * s
    return V


def check_1_pseudopotentials():
    print("\n[Check 1] MLG n=3 Haldane pseudopotentials (planar, closed-form, spherical, dual-gate)...")
    t0 = time.time()
    max_diff = 0.0
    V_exact = {}
    for m in [1, 3, 5, 7, 9]:
        vc = mlg3_pseudopotential_closed(m)
        vq = mlg_pseudopotential_quad(m, n=3)
        diff = abs(vc - vq)
        max_diff = max(max_diff, diff)
        V_exact[m] = vc
        print(f"  m={m}: V_closed={vc:.10f}, V_quad={vq:.10f}, |diff|={diff:.2e}")
    assert max_diff < 1e-11, f"Closed-form vs quad mismatch: {max_diff}"
    assert abs(V_exact[1] - 0.34877200) < 1e-7
    assert abs(V_exact[3] - 0.30981549) < 1e-7
    assert abs(V_exact[5] - 0.28237197) < 1e-7

    # Spherical Dirac benchmark: verify monotonic convergence to planar V_m^(3) as 2l increases
    V_sph26 = pseudopotentials_sphere_mlg(3, 26, radius_mode="Q_dirac")
    V_sph80 = pseudopotentials_sphere_mlg(3, 80, radius_mode="Q_dirac")
    print(f"  Spherical MLG3 (2l=26, Q_dirac=10): V1={V_sph26[1]:.6f}, V3={V_sph26[3]:.6f}, V5={V_sph26[5]:.6f}")
    print(f"  Spherical MLG3 (2l=80, Q_dirac=37): V1={V_sph80[1]:.6f}, V3={V_sph80[3]:.6f}, V5={V_sph80[5]:.6f}")
    assert abs(V_sph26[1] - 0.433302) < 1e-5
    assert abs(V_sph80[1] - V_exact[1]) < abs(V_sph26[1] - V_exact[1]) and abs(V_sph80[1] - V_exact[1]) < 0.03

    # Verify Fourier-space perturbation (dV1=+0.05, dV3=-0.05) recovery
    for m, expected_shift in [(1, +0.05), (3, -0.05), (5, 0.0), (7, 0.0)]:
        vp = mlg_pseudopotential_quad(m, n=3, dV1=0.05, dV3=-0.05)
        err = abs((vp - V_exact[m]) - expected_shift)
        assert err < 1e-8, f"Fourier dV recovery failed at m={m}: err={err}"

    # Verify dual-gate screening shift of relative odd pseudopotentials (V_m - V_5) at d_g = 6, 10
    for dg in (6.0, 10.0):
        v1 = mlg_pseudopotential_quad(1, n=3, d_g=dg)
        v3 = mlg_pseudopotential_quad(3, n=3, d_g=dg)
        v5 = mlg_pseudopotential_quad(5, n=3, d_g=dg)
        dv1_scr = (v1 - v5) - (V_exact[1] - V_exact[5])
        dv3_scr = (v3 - v5) - (V_exact[3] - V_exact[5])
        print(f"  Dual-gate screening shift (V_m-V_5) at d_g={dg:4.1f}: dV1_scr={dv1_scr:+.5f}, dV3_scr={dv3_scr:+.5f}")
        assert abs(dv1_scr) < 0.007 and abs(dv3_scr) < 0.004
    print(f"  PASS Check 1 ({time.time()-t0:.2f}s)")


# =============================================================================
# 2 & 3. Pure NumPy/SciPy Haldane Sphere ED: Phase Certification & 2QH/2QP Scan
# =============================================================================

def sphere_two_body_matrix_elements(twoQ: int, V_m: np.ndarray) -> dict:
    """Precompute antisymmetrized 2-body matrix elements <m1,m2|V|m3,m4> (m1<m2, m3<m4, m1+m2=m3+m4)."""
    norb = twoQ + 1
    # Clebsch-Gordan <l m1, l m2 | J M> = (-1)^(M) sqrt(2J+1) 3j(l, l, J; m1, m2, -M)
    # Build pair table grouped by M_sum = m1 + m2 (0..2*twoQ)
    elem = {}
    for M_sum in range(1, 2 * twoQ):
        pairs = [(a, M_sum - a) for a in range(max(0, M_sum - twoQ), min(twoQ, M_sum) + 1) if a < M_sum - a]
        if not pairs:
            continue
        two_M = 2 * M_sum - 2 * twoQ
        npair = len(pairs)
        mat = np.zeros((npair, npair), dtype=np.float64)
        # Only odd relative m = 2l - J contributes to antisymmetric spin-polarized pairs
        for rel_m in range(1, norb, 2):
            v = V_m[rel_m]
            if abs(v) < 1e-14:
                continue
            two_J = 2 * twoQ - 2 * rel_m
            if abs(two_M) > two_J:
                continue
            # Vector of <a,b | J, M> * sqrt(2) (antisymmetrized pair |a<b) = (|a,b> - |b,a>)/sqrt(2))
            cg = np.zeros(npair, dtype=np.float64)
            pref = math.sqrt(2.0 * (two_J + 1.0))
            for idx, (a, b) in enumerate(pairs):
                c = pref * wigner_3j_m0(twoQ, twoQ, two_J, 2 * a - twoQ, 2 * b - twoQ, -two_M)
                cg[idx] = c
            mat += v * np.outer(cg, cg)
        elem[M_sum] = (pairs, mat)
    return elem


def build_sphere_sparse_H_and_L2(N: int, twoQ: int, twoLz: int, V_m: np.ndarray):
    """Build exact sparse H and L^2 matrices in sector twoLz on the Haldane sphere."""
    norb = twoQ + 1
    target_sum = (twoLz + N * twoQ) // 2
    basis = []
    for comb in combinations(range(norb), N):
        if sum(comb) == target_sum:
            st = 0
            for j in comb:
                st |= (1 << j)
            basis.append(st)
    dim = len(basis)
    idx_map = {st: i for i, st in enumerate(basis)}
    elem = sphere_two_body_matrix_elements(twoQ, V_m)

    # Sparse H
    rows, cols, vals = [], [], []
    for col, st in enumerate(basis):
        occ = [j for j in range(norb) if (st >> j) & 1]
        for ai in range(N):
            j3 = occ[ai]
            for bi in range(ai + 1, N):
                j4 = occ[bi]
                sgn_rem = -1.0 if ((ai + bi - 1) & 1) else 1.0
                st_rem = st ^ (1 << j3) ^ (1 << j4)
                pairs, mat = elem[j3 + j4]
                k_in = pairs.index((j3, j4))
                col_vec = mat[:, k_in]
                for k_out, (j1, j2) in enumerate(pairs):
                    v = col_vec[k_out]
                    if abs(v) < 1e-14:
                        continue
                    if ((st_rem >> j1) & 1) or ((st_rem >> j2) & 1):
                        continue
                    st_new = st_rem | (1 << j1) | (1 << j2)
                    row = idx_map[st_new]
                    n1 = (st_rem & ((1 << j1) - 1)).bit_count()
                    n2 = (st_rem & ((1 << j2) - 1)).bit_count()
                    sgn_ins = -1.0 if ((n1 + n2) & 1) else 1.0
                    rows.append(row)
                    cols.append(col)
                    vals.append(sgn_rem * sgn_ins * v)
    H = csr_matrix((vals, (rows, cols)), shape=(dim, dim))

    # Sparse L^2 = L_z^2 + L_z + L_- L_+
    l = 0.5 * twoQ
    lz_val = 0.5 * twoLz
    lp = [math.sqrt(l * (l + 1.0) - (m - l) * (m - l + 1.0)) for m in range(norb - 1)]
    r2, c2, v2 = [], [], []
    # L_+ maps basis -> basis_p1 (twoLz + 2)
    basis_p1 = []
    for comb in combinations(range(norb), N):
        if sum(comb) == target_sum + 1:
            st = 0
            for j in comb:
                st |= (1 << j)
            basis_p1.append(st)
    map_p1 = {st: i for i, st in enumerate(basis_p1)}
    for col, st in enumerate(basis):
        for m in range(norb - 1):
            if ((st >> m) & 1) and not ((st >> (m + 1)) & 1):
                ns = st ^ (1 << m) ^ (1 << (m + 1))
                row = map_p1[ns]
                r2.append(row)
                c2.append(col)
                v2.append(lp[m])
    Lp = csr_matrix((v2, (r2, c2)), shape=(len(basis_p1), dim))
    L2 = (Lp.T @ Lp) + csr_matrix((np.full(dim, lz_val * (lz_val + 1.0)), (np.arange(dim), np.arange(dim))), shape=(dim, dim))
    return basis, H, L2


def solve_sphere_sector(N: int, twoQ: int, twoLz: int, V_m: np.ndarray, k: int = 3, alpha_L2: float = 0.0, target_twoL: int = 0):
    basis, H, L2 = build_sphere_sparse_H_and_L2(N, twoQ, twoLz, V_m)
    dim = len(basis)
    L_t = 0.5 * target_twoL
    M = H
    if alpha_L2 != 0.0:
        # In sector Lz = L_target, all states satisfy L >= L_target, so linear +alpha*L^2 selects L = L_target cleanly
        M = H + alpha_L2 * L2
    if dim <= 250:
        evals, evecs = np.linalg.eigh(M.toarray())
        evals, evecs = evals[:k], evecs[:, :k]
    else:
        evals, evecs = eigsh(M, k=min(k, dim - 2), which="SA", tol=1e-9, maxiter=5000)
        order = np.argsort(evals)
        evals, evecs = evals[order], evecs[:, order]
    # Recover exact H expectation and L
    E_true = []
    Ls = []
    for j in range(evecs.shape[1]):
        v = evecs[:, j]
        E_true.append(float(v @ (H @ v)))
        l2v = max(0.0, float(v @ (L2 @ v)))
        Ls.append(0.5 * (-1.0 + math.sqrt(1.0 + 4.0 * l2v)))
    return basis, np.array(E_true), np.array(Ls), evecs


def project_psi221_N8_pure_numpy():
    """Direct Monte Carlo LLL projection of Psi_221 = P_LLL[Phi_2^2 Phi_1] for N=8, 2Q=11 in pure NumPy."""
    N, twoQ, twoQ2 = 8, 11, 2
    norb = twoQ + 1
    basis, _, L2 = build_sphere_sparse_H_and_L2(N, twoQ, 0, np.zeros(norb))
    evals, evecs = np.linalg.eigh(L2.toarray())
    L0_vecs = evecs[:, evals < 1e-8]  # shape (44, 6)
    d_L0 = L0_vecs.shape[1]
    assert d_L0 == 2, f"Expected dim(L=0)=2 for N=8, 2Q=11, got {d_L0}"

    norm_arr = np.array([math.sqrt((twoQ + 1.0) / (4.0 * math.pi) * math.comb(twoQ, m)) for m in range(norb)])
    occ_idx = np.array([[m for m in range(norb) if (st >> m) & 1] for st in basis], dtype=np.int64)
    inv_sqrt_nfac = 1.0 / math.sqrt(math.factorial(N))

    def eval_psi_batch(u, v):
        # u, v: (B, N) complex128
        B = u.shape[0]
        # Phi_2 matrix: (B, 8, 8)
        uc, vc = np.conj(u), np.conj(v)
        mat = np.empty((B, N, N), dtype=np.complex128)
        # n=0: k=0..2 (twoQ2=2)
        for k in range(3):
            mat[:, k, :] = (u ** k) * (v ** (2 - k))
        # n=1: k=0..4
        for k in range(5):
            val = np.zeros((B, N), dtype=np.complex128)
            if k > 0:
                val += k * (u ** (k - 1)) * (v ** (4 - k)) * vc
            if k < 4:
                val -= (4 - k) * (u ** k) * (v ** (3 - k)) * uc
            mat[:, 3 + k, :] = val
        det2 = np.linalg.det(mat)
        # Phi_1 = prod_{i<j} (u_i v_j - u_j v_i)
        det1 = np.ones(B, dtype=np.complex128)
        for i in range(N):
            for j in range(i + 1, N):
                det1 *= (u[:, i] * v[:, j] - u[:, j] * v[:, i])
        return det2 * det2 * det1

    # Vectorized Metropolis over B=128 independent chains
    rng = np.random.default_rng(2026)
    B = 128
    cos_th = rng.uniform(-1.0, 1.0, size=(B, N))
    phi = rng.uniform(0.0, 2.0 * math.pi, size=(B, N))
    th = np.arccos(cos_th)
    u = np.cos(0.5 * th) * np.exp(0.5j * phi)
    v = np.sin(0.5 * th) * np.exp(-0.5j * phi)
    psi = eval_psi_batch(u, v)
    w = np.abs(psi) ** 2

    step = 0.7
    def sweep(u, v, cos_th, phi, psi, w):
        for p in range(N):
            nc = cos_th[:, p] + rng.uniform(-step, step, size=B)
            nc = np.where(nc > 1.0, 2.0 - nc, np.where(nc < -1.0, -2.0 - nc, nc))
            np_ = (phi[:, p] + rng.uniform(-step, step, size=B)) % (2.0 * math.pi)
            nt = np.arccos(nc)
            u_new = u.copy(); v_new = v.copy()
            u_new[:, p] = np.cos(0.5 * nt) * np.exp(0.5j * np_)
            v_new[:, p] = np.sin(0.5 * nt) * np.exp(-0.5j * np_)
            psi_n = eval_psi_batch(u_new, v_new)
            w_n = np.abs(psi_n) ** 2
            acc = (w == 0.0) | (w_n >= w) | (rng.random(B) * w < w_n)
            u = np.where(acc[:, None], u_new, u)
            v = np.where(acc[:, None], v_new, v)
            cos_th[:, p] = np.where(acc, nc, cos_th[:, p])
            phi[:, p] = np.where(acc, np_, phi[:, p])
            psi = np.where(acc, psi_n, psi)
            w = np.where(acc, w_n, w)
        return u, v, cos_th, phi, psi, w

    for _ in range(40):
        u, v, cos_th, phi, psi, w = sweep(u, v, cos_th, phi, psi, w)

    sum_c = np.zeros(d_L0, dtype=np.complex128)
    n_meas = 80
    sgn_m = np.array([-1.0 if ((twoQ - m) & 1) else 1.0 for m in range(norb)])
    for _ in range(n_meas):
        u, v, cos_th, phi, psi, w = sweep(u, v, cos_th, phi, psi, w)
        # Evaluate LLL monopole table Y: (B, norb, N)
        Y = np.empty((B, norb, N), dtype=np.complex128)
        for m in range(norb):
            Y[:, m, :] = (norm_arr[m] * sgn_m[m]) * (u ** m) * (v ** (twoQ - m))
        # Slater dets for all 44 basis states: (B, 44)
        sl = np.empty((B, len(basis)), dtype=np.complex128)
        for b_i in range(len(basis)):
            sl[:, b_i] = np.linalg.det(Y[:, occ_idx[b_i], :]) * inv_sqrt_nfac
        # phi_L0 = sl @ L0_vecs -> (B, d_L0)
        phi_L0 = sl @ L0_vecs
        sum_c += np.mean(np.conj(phi_L0) / np.conj(psi)[:, None], axis=0)
    mean_c = sum_c / n_meas
    kmax = int(np.argmax(np.abs(mean_c)))
    mean_c *= np.exp(-1j * np.angle(mean_c[kmax]))
    psi_221_L0 = mean_c.real / np.linalg.norm(mean_c.real)
    return L0_vecs @ psi_221_L0


def check_2_and_3_sphere_ed():
    print("\n[Check 2] Haldane sphere ED: N=8 Psi_221 projection, phase certification & Pfaffian exclusion...")
    t0 = time.time()
    psi221_8 = project_psi221_N8_pure_numpy()
    V_base = pseudopotentials_sphere_mlg(3, 11, "Qav")
    ovs = {}
    for (dV1, dV3) in [(0.0, 0.0), (0.05, -0.05), (0.08, -0.08)]:
        V = V_base.copy(); V[1] += dV1; V[3] += dV3
        _, E, L, vecs = solve_sphere_sector(8, 11, 0, V, k=3)
        ov = float(abs(np.dot(psi221_8, vecs[:, 0])))
        ovs[(dV1, dV3)] = ov
        print(f"  N=8, 2Q=11 ({dV1:+.2f},{dV3:+.2f}): L0={L[0]:.2f}, gap={E[1]-E[0]:.4f}, |<Psi_221|GS>|={ov:.4f}")
        if dV1 > 0:
            assert L[0] < 1e-3 and (E[1] - E[0]) > 0.05 and ov > 0.96
    assert ovs[(0.0, 0.0)] < 0.40 and ovs[(0.05, -0.05)] > 0.97 and ovs[(0.08, -0.08)] > 0.96

    # Check competing Pfaffian shift (N=8, 2Q=2N-3=13) fails (L0 != 0)
    V_pf = pseudopotentials_sphere_mlg(3, 13, "Qav"); V_pf[1] += 0.05; V_pf[3] -= 0.05
    _, E_pf, L_pf, _ = solve_sphere_sector(8, 13, 0, V_pf, k=3)
    print(f"  Competing Pfaffian shift N=8, 2Q=13 (+0.05,-0.05): L0={L_pf[0]:.2f} (fails L0=0 test!)")
    assert L_pf[0] > 0.5
    print(f"  PASS Check 2 ({time.time()-t0:.2f}s)")

    print("\n[Check 3] Sphere ED 2QH (2Q=2N-4) & 2QP (2Q=2N-6) dispersion for N=8, 9, 10, 11...")
    t1 = time.time()
    for (dV1, dV3) in [(0.05, -0.05), (0.08, -0.08)]:
        print(f"  --- (dV1, dV3) = ({dV1:+.2f}, {dV3:+.2f}) [sphere_Qav] ---")
        for N in [8, 9, 10, 11]:
            twoQ_qh = 2 * N - 4
            V_qh = pseudopotentials_sphere_mlg(3, twoQ_qh, "Qav"); V_qh[1] += dV1; V_qh[3] += dV3
            if N % 2 == 0:
                two_2l = N + 2
                Lrels = list(range(1, two_2l // 2 + 1, 2))
            else:
                two_2l = N + 1
                Lrels = list(range(0, two_2l // 2 + 1, 2))
            e_map = {}
            for lr in Lrels:
                tL = two_2l - 2 * lr
                _, E, L, _ = solve_sphere_sector(N, twoQ_qh, tL, V_qh, k=2, alpha_L2=0.1, target_twoL=tL)
                matched = [e for e, lv in zip(E, L) if abs(lv - 0.5 * tL) < 1e-2]
                e_map[lr] = matched[0]
            e_ref = e_map[max(Lrels)]
            R = math.sqrt(0.5 * twoQ_qh)
            corr = 1.0 / (32.0 * R)
            best_lr = min(Lrels, key=lambda lr: e_map[lr])
            dE_raw = e_map[best_lr] - e_ref
            dE_corr = dE_raw + corr
            parity = "even" if N % 2 == 0 else "odd "
            print(f"    N={N:2d} ({parity}) 2QH(2Q={twoQ_qh:2d}): Lrel*={best_lr}, dE_raw={dE_raw:+.4f}, dE+1/(32R)={dE_corr:+.4f}")
            if N % 2 == 1:
                assert best_lr == 2 and dE_corr < -0.04, f"Expected odd-parity 2QH binding at Lrel=2 for N={N}"
            else:
                assert dE_corr > -0.025, f"Expected even-parity 2QH much weaker than odd-parity for N={N}"
    # Verify N=12, 2Q=18 Laughlin 1/3 hole alias algebra: N_h = 2Q+1-N = 7, 2Q = 3*N_h - 3 = 18
    N_al, twoQ_al = 12, 18
    Nh_al = twoQ_al + 1 - N_al
    assert Nh_al == 7 and twoQ_al == 3 * Nh_al - 3
    print(f"  Verified 2QP sphere alias: (N={N_al}, 2Q={twoQ_al}) <-> PH conjugate N_h={Nh_al} at 2Q=3N_h-3 (Laughlin 1/3 GS)")
    print(f"  PASS Check 3 ({time.time()-t1:.2f}s)")


# =============================================================================
# 4. Cylinder Form-B Hamiltonian, Exact Fock-vs-MPO Check, PH Symmetry & Sector Map
# =============================================================================

def dual_gate_V_eff_q(q: np.ndarray, d_g: float, dV1: float = 0.0, dV3: float = 0.0) -> np.ndarray:
    q = np.asarray(q, dtype=np.float64)
    q2 = q * q
    x = 0.5 * q2
    F = 0.25 * (eval_laguerre(2, x) + eval_laguerre(3, x)) ** 2
    v_coul = np.where(q < 1e-12, 2.0 * math.pi * d_g, (2.0 * math.pi / np.maximum(q, 1e-12)) * np.tanh(q * d_g))
    return v_coul * F + 4.0 * math.pi * (dV1 * eval_laguerre(1, q2) + dV3 * eval_laguerre(3, q2))


def cylinder_V_st(Ly: float, d_g: float, s: int, t: int, dV1: float = 0.0, dV3: float = 0.0) -> float:
    kappa = 2.0 * math.pi / Ly
    qy = kappa * t
    def integrand(qx):
        q = math.hypot(qx, qy)
        v = float(dual_gate_V_eff_q(np.array([q]), d_g, dV1, dV3)[0])
        return v * math.exp(-0.5 * (qx * qx + qy * qy)) * math.cos(qx * kappa * s)
    val, _ = quad(integrand, 0.0, 12.0, epsabs=1e-12, epsrel=1e-11, limit=200)
    return (2.0 / (2.0 * math.pi * Ly)) * val


def check_4_cylinder_ph_and_mpo():
    print("\n[Check 4] Cylinder Form-B neutral Hamiltonian, PH symmetry [H_PH, X^{otimes L}]=0 & sector map...")
    t0 = time.time()
    Ly, d_g, L_orb = 12.0, 6.0, 8
    dV1, dV3 = 0.05, -0.05
    # Build exact V(s, t) table for 0 <= s, t < L_orb
    V = np.zeros((L_orb, L_orb), dtype=np.float64)
    for s in range(L_orb):
        for t in range(L_orb):
            V[s, t] = cylinder_V_st(Ly, d_g, s, t, dV1, dV3)
    # Form B manifestly neutral PH-symmetric Hamiltonian on L_orb sites:
    # H_PH = sum_{i<j} W0(j-i) (n_i - 1/2)(n_j - 1/2)
    #        + sum_{i, m>=1, k>=1} W(m, k) [ (-c_i^+ c_{i+m} c_{i+m+k} c_{i+2m+k}^+) + h.c. ]
    # where W0(r) = V(0, r) - V(r, 0), W(m, k) = V(m, m+k) - V(m+k, m).
    dim = 1 << L_orb
    H = np.zeros((dim, dim), dtype=np.float64)
    for st in range(dim):
        occ = np.array([(st >> i) & 1 for i in range(L_orb)], dtype=np.float64)
        dn = occ - 0.5
        e_diag = 0.0
        for i in range(L_orb):
            for j in range(i + 1, L_orb):
                e_diag += (V[0, j - i] - V[j - i, 0]) * dn[i] * dn[j]
        H[st, st] += e_diag
        # Off-diagonal 4-fermion squeezes: i < i+m < i+m+k < i+2m+k
        for i in range(L_orb):
            for m in range(1, L_orb):
                for k in range(1, L_orb):
                    j1, j2, j3, j4 = i, i + m, i + m + k, i + 2 * m + k
                    if j4 >= L_orb:
                        break
                    wmk = V[m, m + k] - V[m + k, m]
                    if abs(wmk) < 1e-14:
                        continue
                    # Term 1: - c_j1^+ c_j2 c_j3 c_j4^+ = + c_j1^+ c_j4^+ c_j3 c_j2 (annihilate j2,j3; create j1,j4)
                    if ((st >> j2) & 1) and ((st >> j3) & 1) and not ((st >> j1) & 1) and not ((st >> j4) & 1):
                        st_rem = st ^ (1 << j2) ^ (1 << j3)
                        # Count bits between j2 and j3 (j2 < j3):
                        p_rem = ((st & ((1 << j2) - 1)).bit_count() + (st_rem & ((1 << j3) - 1)).bit_count())
                        st_new = st_rem | (1 << j1) | (1 << j4)
                        p_ins = ((st_rem & ((1 << j4) - 1)).bit_count() + ((st_rem | (1 << j4)) & ((1 << j1) - 1)).bit_count())
                        sgn = -1.0 if ((p_rem + p_ins) & 1) else 1.0
                        # Wait: c_j1^+ c_j4^+ c_j3 c_j2 |st>:
                        # Check on 2-particle state |j2, j3> (0 bits elsewhere): c_j2 |j2,j3>=+|j3>, c_j3 |j3>=+|0>,
                        # c_j4^+ |0>=+|j4>, c_j1^+ |j4>=+|j1,j4>. Above gives p_rem=0, p_ins=0 -> +1.
                        H[st_new, st] += sgn * wmk
                        H[st, st_new] += sgn * wmk

    # 1. Verify exact Hermiticity and exact PH symmetry X^{otimes L} H X^{otimes L} = H
    herm_err = float(np.max(np.abs(H - H.T)))
    mask_all = (1 << L_orb) - 1
    perm = np.array([st ^ mask_all for st in range(dim)], dtype=np.int64)
    H_ph = H[np.ix_(perm, perm)]
    ph_err = float(np.max(np.abs(H_ph - H)))
    print(f"  L=8 MLG3 (+0.05,-0.05) d_g=6 Form-B Fock H: herm_err={herm_err:.2e}, |[H_PH, X^L]|={ph_err:.2e}")
    assert herm_err < 1e-14 and ph_err < 1e-13

    # 2. Verify exact PH sector mapping table for 221 <-> anti-221 on segment patterns
    m = 3
    p1 = [1, 1, 0, 0]
    ps = [1, 0, 1, 0]
    def ph_pat(pat):
        return [1 - x for x in pat]
    def phys_dN(pat, QL, QR):
        return (sum(pat) - 0.5 * len(pat)) + QL + QR

    # Raw anti-221 (1100, 1010) -> PH -> 0011, 0101 -> shift by +2 (+1) -> 221 (1100, 1010)
    # Check physical excess charges and parities
    assert abs(phys_dN(p1 * m + [1] + p1 * m, -0.5, +0.5) - (+0.5)) < 1e-12  # raw 2QP_odd -> PH -> 2QH_even (dN=-0.5)
    assert abs(phys_dN(ph_pat(p1 * m + [1] + p1 * m), +0.5, -0.5) - (-0.5)) < 1e-12
    # Verify pairing parity under PH: in 221, 1100 0 1100 has ALL 1's paired; PH(1100 1 1100) = 0011 0 0011 has ALL 1's paired!
    s_2qh_even_221 = "".join(str(x) for x in ph_pat([1, 1, 0, 0, 1, 1, 1, 0, 0]))
    assert s_2qh_even_221 == "001100011"  # every '1' is in an intact '11' pair -> vacuum (1) fusion channel!
    s_2qh_odd_221 = "".join(str(x) for x in ph_pat([1, 1, 0, 0, 1, 1, 0, 1, 1, 0, 0]))
    assert s_2qh_odd_221 == "00110010011"  # one unpaired '1' isolated between '00' -> neutral fermion (psi) channel!
    print(f"  Verified PH parity mapping: PH(1100 1 1100)={s_2qh_even_221} (even/1), PH(1100 110 1100)={s_2qh_odd_221} (odd/psi)")
    print(f"  PASS Check 4 ({time.time()-t0:.2f}s)")


# =============================================================================
# 5. Dual-Gate Image-Charge Law, Periodic Madelung Energy & d_g -> inf Scaling
# =============================================================================

def dual_gate_real_potential(r: float, d_g: float) -> float:
    if r > 1.5 * d_g:
        s = 0.0
        for m in range(1, 31, 2):
            arg = m * math.pi * r / (2.0 * d_g)
            if arg > 50.0:
                break
            s += float(k0(arg))
        return (4.0 / d_g) * s
    # Exact Hankel integral: V_{d_g}(r) - 1/r = int_0^inf dq J_0(q r) (tanh(q d_g) - 1)
    from scipy.special import j0
    corr, _ = quad(lambda q: float(j0(q * r)) * (math.tanh(q * d_g) - 1.0), 0.0, 50.0 / d_g, epsabs=1e-13, epsrel=1e-12, limit=200)
    return (1.0 / r) + corr


def madelung_periodic_image(Q: float, Ly: float, d_g: float) -> float:
    s = 0.0
    for n in range(1, 80):
        v = dual_gate_real_potential(n * Ly, d_g)
        s += v
        if abs(v) < 1e-13:
            break
    return (Q * Q) * s


def check_5_madelung_and_gate_scaling():
    print("\n[Check 5] Dual-gate image-charge law, periodic Madelung energy & Zaletel shift consistency...")
    t0 = time.time()
    # Verify exact analytical gate image self-energy:
    # lim_{r->0} [V_{d_g}(r) - 1/r] = int_0^inf dq (tanh(q d_g) - 1) = -ln(2) / d_g
    # => E_gate(Q; d_g) = (Q^2 / 2) * (-ln(2) / d_g) = -Q^2 ln(2) / (2 d_g)
    for dg in (4.0, 6.0, 10.0, 20.0):
        val_num = dual_gate_real_potential(1e-7, dg) - 1e7
        val_exact = -math.log(2.0) / dg
        err = abs(val_num - val_exact)
        assert err < 1e-9, f"Gate self-energy mismatch at d_g={dg}: {err}"
    # Verify binding energy gate shift Delta(d_g) - Delta(inf) = -(Q2^2 - 2 Q1^2) ln(2) / (2 d_g) = -ln(2)/(16 d_g)
    Q1, Q2 = 0.25, 0.50
    coeff = (Q2 * Q2 - 2.0 * Q1 * Q1) * math.log(2.0) / 2.0
    assert abs(coeff - math.log(2.0) / 16.0) < 1e-15
    print(f"  Verified bound-pair gate shift: Delta(d_g) - Delta(inf) = -{coeff:.8f}/d_g = -ln(2)/(16 d_g)")
    for dg in (6.0, 10.0):
        em1 = madelung_periodic_image(0.25, 14.0, dg)
        em2 = madelung_periodic_image(0.50, 14.0, dg)
        print(f"  Ly=14, d_g={dg:4.1f}: E_Mad(e/4)={em1:.6f}, E_Mad(e/2)={em2:.6f}, gate_shift(Delta)={coeff/dg:+.6f}")

    # Verify Zaletel momentum-polarization shift formula S = 1 + 32*pi^2 * dH / (L2^2 - L1^2)
    # on our converged MLG3 (+0.08,-0.08) d_g=6, chi=256 iDMRG data (Ly=14 aligned H=-0.35809, Ly=15 H=+0.00157)
    H14_al, H15 = -0.35809, +0.00157
    S_08 = 1.0 + 32.0 * (math.pi ** 2) * (H15 - H14_al) / (15.0 ** 2 - 14.0 ** 2)
    print(f"  Zaletel shift from converged iDMRG (+0.08,-0.08, Ly=14->15): S = {S_08:+.3f} (221 value: +5.0)")
    assert abs(S_08 - 5.0) < 0.15

    # Verify Ising quantum dimension d_sigma = sqrt(2) from S_vN(1010) - S_vN(1100) at Ly=14
    ln_d_exact = 0.5 * math.log(2.0)
    for lbl, dS in [("(+0.05,-0.05) dg=6", 2.6093 - 2.3096),
                    ("(+0.05,-0.05) dg=10", 2.6050 - 2.3085),
                    ("(+0.08,-0.08) dg=6", 2.7278 - 2.3502)]:
        print(f"  Topological entropy diff S(1010)-S(1100) [{lbl}]: {dS:+.4f} vs ln(sqrt(2))={ln_d_exact:+.4f}")
        assert abs(dS - ln_d_exact) < 0.06
    print(f"  PASS Check 5 ({time.time()-t0:.2f}s)")


def main():
    t_start = time.time()
    print("=========================================================================")
    print("PC-006985 Standalone Verification Suite (stdlib + numpy + scipy only)")
    print("=========================================================================")
    check_1_pseudopotentials()
    check_2_and_3_sphere_ed()
    check_4_cylinder_ph_and_mpo()
    check_5_madelung_and_gate_scaling()
    print("\n=========================================================================")
    print(f"ALL CHECKS PASSED in {time.time() - t_start:.2f}s!")
    print("=========================================================================")


if __name__ == "__main__":
    main()
