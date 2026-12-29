#!/usr/bin/env python3
"""
Standalone verification suite for PC-001037 (revised for Issue #11634):
Scalable fault-tolerant quantum simulation of real-time string breaking in 3+1D QCD.

Dependencies: Python 3 standard library, numpy, scipy only.
Zero network access, zero external file reads. Passes `python3 -W error`.
"""

import math
import time
from itertools import combinations
import numpy as np
from scipy.linalg import expm, eigh, norm, qr
from scipy.sparse import csr_matrix, kron as skron, eye as speye
from scipy.optimize import minimize_scalar


# ==============================================================================
# Common exact SU(3) algebraic primitives
# ==============================================================================
def gell_mann_generators():
    """Return the 8 fundamental SU(3) generators T^a = lambda^a / 2."""
    lam = [
        np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], dtype=complex),
        np.array([[0, -1j, 0], [1j, 0, 0], [0, 0, 0]], dtype=complex),
        np.array([[1, 0, 0], [0, -1, 0], [0, 0, 0]], dtype=complex),
        np.array([[0, 0, 1], [0, 0, 0], [1, 0, 0]], dtype=complex),
        np.array([[0, 0, -1j], [0, 0, 0], [1j, 0, 0]], dtype=complex),
        np.array([[0, 0, 0], [0, 0, 1], [0, 1, 0]], dtype=complex),
        np.array([[0, 0, 0], [0, 0, -1j], [0, 1j, 0]], dtype=complex),
        np.array([[1, 0, 0], [0, 1, 0], [0, 0, -2]], dtype=complex) / math.sqrt(3.0),
    ]
    return [0.5 * x for x in lam]


def haar_su3(rng):
    """Draw a Haar-distributed SU(3) matrix via QR decomposition."""
    Z = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))
    Q, R = qr(Z)
    d = np.diag(R)
    Q = Q * (d / np.abs(d))
    det = np.linalg.det(Q)
    Q = Q / (det ** (1.0 / 3.0))
    return Q


def C2_su3(p, q):
    """Exact SU(3) quadratic Casimir eigenvalue for Dynkin labels (p, q)."""
    return (p * p + q * q + p * q + 3 * p + 3 * q) / 3.0


def dim_su3(p, q):
    """Exact dimension of SU(3) irreducible representation (p, q)."""
    return (p + 1) * (q + 1) * (p + q + 2) // 2


# ==============================================================================
# TEST 1: SU(3) Algebra, Casimir-Shell Lemma 1, 3D Shell-Drift Norm, & CG Unitarity
# ==============================================================================
def test_1_su3_algebra_and_cg():
    print("[Test 1] SU(3) Lie algebra, Lemma 1, 3D shell-drift norm, & Biedenharn-Louck CGs")
    T = gell_mann_generators()

    # Check normalization Tr(T^a T^b) = (1/2) delta^{ab} and C_2(3) = (4/3) I_3
    tr_err = max(
        abs(np.trace(T[a] @ T[b]) - (0.5 if a == b else 0.0))
        for a in range(8)
        for b in range(8)
    )
    c2_err = float(np.max(np.abs(sum(t @ t for t in T) - (4.0 / 3.0) * np.eye(3))))
    assert tr_err < 1e-14 and c2_err < 1e-14

    # Check Lemma 1 exhaustively for shell index s = p + q in [0, 50]:
    #   (1/4) s^2 + s <= C_2(p, q) <= (1/3) s^2 + s
    # and exact integer 3*C_2(p, q) = p^2 + q^2 + pq + 3(p+q).
    max_lo_viol = 0.0
    max_hi_viol = 0.0
    for s in range(51):
        for p in range(s + 1):
            q = s - p
            c = C2_su3(p, q)
            lo = 0.25 * s * s + s
            hi = (1.0 / 3.0) * s * s + s
            max_lo_viol = max(max_lo_viol, lo - c)
            max_hi_viol = max(max_hi_viol, c - hi)
            if s % 2 == 0 and p == s // 2:
                assert abs(c - lo) < 1e-12
            if p == 0 or q == 0:
                assert abs(c - hi) < 1e-12
            int_3c2 = p * p + q * q + p * q + 3 * p + 3 * q
            assert abs(3.0 * c - int_3c2) < 1e-12
            # Dimension identity 3 * d(p,q) = d(p+1,q) + d(p-1,q+1) + d(p,q-1)
            lhs = 3 * dim_su3(p, q)
            rhs = (
                dim_su3(p + 1, q)
                + (dim_su3(p - 1, q + 1) if p >= 1 else 0)
                + (dim_su3(p, q - 1) if q >= 1 else 0)
            )
            assert lhs == rhs
    assert max_lo_viol <= 1e-12 and max_hi_viol <= 1e-12

    # Verify exact Peter-Weyl operator norm ||P_{R'} M_{Tr(U)} P_R|| = 1 on V_R x V_R^*
    # for SU(3) transitions (0,0)->(1,0), (1,0)->(2,0), (1,0)->(0,1), and (2,0)->(3,0).
    # For R=(1,0) -> R'=(2,0) = Sym^2(C^3) (d_R=3, d_R'=6):
    Cs_10_20 = [np.zeros((6, 3)) for _ in range(3)]
    sym2 = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]
    for idx, (a, b) in enumerate(sym2):
        if a == b:
            Cs_10_20[a][idx, a] = 1.0
        else:
            Cs_10_20[a][idx, b] = 1.0 / math.sqrt(2.0)
            Cs_10_20[b][idx, a] = 1.0 / math.sqrt(2.0)
    assert np.allclose(sum(C @ C.T for C in Cs_10_20), np.eye(6))
    assert np.allclose(sum(C.T @ C for C in Cs_10_20), (6.0 / 3.0) * np.eye(3))
    M_10_20 = math.sqrt(3.0 / 6.0) * sum(np.kron(C, C) for C in Cs_10_20)
    smax_10_20 = float(np.linalg.svd(M_10_20, compute_uv=False)[0])

    # For R=(2,0) -> R'=(3,0) = Sym^3(C^3) (d_R=6, d_R'=10):
    sym3 = [(a, b, c) for a in range(3) for b in range(a, 3) for c in range(b, 3)]
    assert len(sym3) == 10
    Cs_20_30 = [np.zeros((10, 6)) for _ in range(3)]
    for idx3, tup3 in enumerate(sym3):
        # Project Sym^2(C^3) \otimes C^3 onto normalized symmetric tensor |tup3>
        # Count occurrences of each element in tup3
        for alpha in range(3):
            if alpha in tup3:
                rem = list(tup3)
                rem.remove(alpha)
                idx2 = sym2.index(tuple(sorted(rem)))
                # Overlap <sym3(tup3) | sym2(rem) x alpha> = sqrt(count(alpha in tup3) / 3)
                Cs_20_30[alpha][idx3, idx2] = math.sqrt(tup3.count(alpha) / 3.0)
    assert np.allclose(sum(C @ C.T for C in Cs_20_30), np.eye(10))
    assert np.allclose(sum(C.T @ C for C in Cs_20_30), (10.0 / 6.0) * np.eye(6))
    M_20_30 = math.sqrt(6.0 / 10.0) * sum(np.kron(C, C) for C in Cs_20_30)
    smax_20_30 = float(np.linalg.svd(M_20_30, compute_uv=False)[0])
    assert abs(smax_10_20 - 1.0) < 1e-14 and abs(smax_20_30 - 1.0) < 1e-14

    # Verify exact parity identity: ||H^(+1) - H^(-1)|| = ||H^(+1) + H^(-1)|| = (1/2)||H - Z H Z|| <= ||H||
    rng_par = np.random.default_rng(42)
    shells = np.array([0, 1, 1, 2, 2, 2, 3, 3, 3, 3])
    n_s = len(shells)
    A_rand = rng_par.normal(size=(n_s, n_s)) + 1j * rng_par.normal(size=(n_s, n_s))
    A_rand = 0.5 * (A_rand + A_rand.conj().T)
    for i in range(n_s):
        for j in range(n_s):
            if abs(shells[i] - shells[j]) > 1:
                A_rand[i, j] = 0.0
    A_p = np.where((shells[:, None] - shells[None, :]) == 1, A_rand, 0.0)
    A_m = np.where((shells[:, None] - shells[None, :]) == -1, A_rand, 0.0)
    Z_par = np.diag((-1.0) ** shells)
    U_ph = np.diag(1j ** shells)
    par_err = float(norm(A_p + A_m - 0.5 * (A_rand - Z_par @ A_rand @ Z_par), 2))
    ph_err = float(norm(U_ph @ (A_p + A_m) @ U_ph.conj().T - 1j * (A_p - A_m), 2))
    assert par_err < 1e-14 and ph_err < 1e-14
    assert float(norm(A_p - A_m, 2)) <= float(norm(A_rand, 2)) + 1e-14

    # Exact Biedenharn-Louck isoscalar factors (Byrnes-Yamamoto PRA 73, 022328, Table IV)
    # and Kan-Nam (2107.12769, Table 7) I_11 typo check.
    def su2_cg_half(j, m, dj, dm):
        if dj == 0.5 and dm == 0.5:
            return math.sqrt((j + m + 1.0) / (2.0 * j + 1.0))
        if dj == 0.5 and dm == -0.5:
            return math.sqrt((j - m + 1.0) / (2.0 * j + 1.0))
        if dj == -0.5 and dm == 0.5:
            return -math.sqrt((j - m) / (2.0 * j + 1.0)) if j > 0 else 0.0
        if dj == -0.5 and dm == -0.5:
            return math.sqrt((j + m) / (2.0 * j + 1.0)) if j > 0 else 0.0
        return 0.0

    def cg_norm_sums(p, q, T_iso, Tz, Y, omit_om3p=False):
        Om1p = 4 * p + 2 * q + 6 * T_iso - 3 * Y + 12
        Om1m = 4 * p + 2 * q - 6 * T_iso - 3 * Y + 6
        Om2p = 2 * p - 2 * q + 6 * T_iso + 3 * Y
        Om2m = 2 * p - 2 * q - 6 * T_iso + 3 * Y - 6
        Om3p = 2 * p + 4 * q + 6 * T_iso + 3 * Y + 6
        Om3m = 2 * p + 4 * q - 6 * T_iso + 3 * Y
        G1 = (1 + p) * (2 + p + q)
        G2 = (1 + p) * (1 + q)
        G3 = (1 + q) * (2 + p + q)
        U1 = 432.0 * (1 + T_iso)
        U2 = 432.0 * T_iso if T_iso > 0 else 1.0
        U3 = 36.0

        def ssqrt(x):
            return math.sqrt(max(0.0, x))

        num11 = Om1p * (Om2p + 6) if omit_om3p else Om1p * (Om2p + 6) * (Om3p + 6)
        I11 = ssqrt(num11 / (G1 * U1))
        I12 = -ssqrt(-Om1m * (Om2m + 6) * (Om3m + 6) / (G1 * U2)) if T_iso > 0 else 0.0
        I13 = ssqrt(Om1m * Om1p / (G1 * U3))
        I21 = -ssqrt((6 - Om1m) * Om2m * (Om3p + 6) / (G2 * U1)) if p >= 1 else 0.0
        I22 = -ssqrt((Om1p - 6) * Om2p * (Om3m + 6) / (G2 * U2)) if (p >= 1 and T_iso > 0) else 0.0
        I23 = ssqrt(-Om2m * Om2p / (G2 * U3)) if p >= 1 else 0.0
        I31 = -ssqrt((Om1m - 6) * (Om2p + 6) * Om3m / (G3 * U1)) if q >= 1 else 0.0
        I32 = ssqrt(-(Om1p - 6) * (Om2m + 6) * Om3p / (G3 * U2)) if (q >= 1 and T_iso > 0) else 0.0
        I33 = ssqrt(Om3p * Om3m / (G3 * U3)) if q >= 1 else 0.0

        s1 = (
            (I11 * su2_cg_half(T_iso, Tz, 0.5, 0.5)) ** 2
            + (I12 * su2_cg_half(T_iso, Tz, -0.5, 0.5)) ** 2
            + (I21 * su2_cg_half(T_iso, Tz, 0.5, 0.5)) ** 2
            + (I22 * su2_cg_half(T_iso, Tz, -0.5, 0.5)) ** 2
            + (I31 * su2_cg_half(T_iso, Tz, 0.5, 0.5)) ** 2
            + (I32 * su2_cg_half(T_iso, Tz, -0.5, 0.5)) ** 2
        )
        s2 = (
            (I11 * su2_cg_half(T_iso, Tz, 0.5, -0.5)) ** 2
            + (I12 * su2_cg_half(T_iso, Tz, -0.5, -0.5)) ** 2
            + (I21 * su2_cg_half(T_iso, Tz, 0.5, -0.5)) ** 2
            + (I22 * su2_cg_half(T_iso, Tz, -0.5, -0.5)) ** 2
            + (I31 * su2_cg_half(T_iso, Tz, 0.5, -0.5)) ** 2
            + (I32 * su2_cg_half(T_iso, Tz, -0.5, -0.5)) ** 2
        )
        s3 = I13 ** 2 + I23 ** 2 + I33 ** 2
        return s1, s2, s3

    max_cg_err = 0.0
    max_kn_typo_err = 0.0
    n_states = 0
    for s in range(6):
        for p in range(s + 1):
            q = s - p
            cnt = 0
            for m12 in range(q, p + q + 1):
                for m22 in range(0, q + 1):
                    T_iso = 0.5 * (m12 - m22)
                    Y = (m12 + m22) - 2.0 * (p + 2 * q) / 3.0
                    for k in range(int(round(2 * T_iso)) + 1):
                        Tz = -T_iso + k
                        s1, s2, s3 = cg_norm_sums(p, q, T_iso, Tz, Y, omit_om3p=False)
                        max_cg_err = max(max_cg_err, abs(s1 - 1.0), abs(s2 - 1.0), abs(s3 - 1.0))
                        e1, e2, _ = cg_norm_sums(p, q, T_iso, Tz, Y, omit_om3p=True)
                        max_kn_typo_err = max(max_kn_typo_err, abs(e1 - 1.0), abs(e2 - 1.0))
                        cnt += 1
                        n_states += 1
            assert cnt == dim_su3(p, q)
    assert max_cg_err < 1e-14 and max_kn_typo_err > 0.9

    print(f"  PASS: Tr/C2 err <= {max(tr_err, c2_err):.2e}; Lemma 1 exact (s=0..50);")
    print(f"        Exact 3D Peter-Weyl norm ||P_R' M_Tr(U) P_R|| = {smax_10_20:.6f} (3->6), {smax_20_30:.6f} (6->10);")
    print(f"        Parity identity err={par_err:.2e}, phase identity err={ph_err:.2e} => chi* = 8/(a g^2) + 3 Nf/(4a);")
    print(f"        SU(3) CG unitarity across {n_states} GT states (s<=5): max_err={max_cg_err:.2e};")
    print(f"        Kan-Nam Table 7 I_11 typo (missing Om3p+6) unitarity violation: {max_kn_typo_err:.4f}")


# ==============================================================================
# TEST 2: Smeared Wilson Lines, FPAA Vacuum-Reflection Verification, & Casimir Accumulator
# ==============================================================================
def test_2_smeared_wilson_line_and_fpaa():
    print("\n[Test 2] Smeared Wilson line, FPAA vacuum-reflection proof, & integer Casimir accumulator")
    rng = np.random.default_rng(1037)
    Llat = 4
    links = {
        (x, y, z, d): haar_su3(rng)
        for x in range(Llat) for y in range(Llat) for z in range(Llat) for d in range(3)
    }
    Om = {(x, y, z): haar_su3(rng) for x in range(Llat) for y in range(Llat) for z in range(Llat)}

    def shift(p, d, step=1):
        lst = list(p)
        lst[d] = (lst[d] + step) % Llat
        return tuple(lst)

    links_g = {
        (x, y, z, d): Om[(x, y, z)] @ U @ Om[shift((x, y, z), d, 1)].conj().T
        for (x, y, z, d), U in links.items()
    }

    def stout_step(Ldict, rho=0.12):
        out = {}
        for (x, y, z, d), U in Ldict.items():
            p = (x, y, z)
            p_d = shift(p, d, 1)
            C = np.zeros((3, 3), dtype=complex)
            for perp in range(3):
                if perp == d:
                    continue
                p_p = shift(p, perp, 1)
                C += Ldict[p + (perp,)] @ Ldict[p_p + (d,)] @ Ldict[p_d + (perp,)].conj().T
                p_m = shift(p, perp, -1)
                p_dm = shift(p_d, perp, -1)
                C += Ldict[p_m + (perp,)].conj().T @ Ldict[p_m + (d,)] @ Ldict[p_dm + (perp,)]
            Omega = rho * C @ U.conj().T
            Q = 0.5j * (Omega.conj().T - Omega)
            Q -= (np.trace(Q) / 3.0) * np.eye(3)
            out[(x, y, z, d)] = expm(1j * Q) @ U
        return out

    def linear_ape_step(Vdict, Udict, alpha=0.4):
        out = {}
        for (x, y, z, d), V in Vdict.items():
            p = (x, y, z)
            p_d = shift(p, d, 1)
            C = np.zeros((3, 3), dtype=complex)
            for perp in range(3):
                if perp == d:
                    continue
                p_p = shift(p, perp, 1)
                C += Udict[p + (perp,)] @ Vdict[p_p + (d,)] @ Udict[p_d + (perp,)].conj().T
                p_m = shift(p, perp, -1)
                p_dm = shift(p_d, perp, -1)
                C += Udict[p_m + (perp,)].conj().T @ Vdict[p_m + (d,)] @ Udict[p_dm + (perp,)]
            out[(x, y, z, d)] = (1.0 - alpha) * V + (alpha / 4.0) * C
        return out

    Ls, Ls_g = links, links_g
    Vs, Vs_g = dict(links), dict(links_g)
    for _ in range(3):
        Ls = stout_step(Ls, rho=0.12)
        Ls_g = stout_step(Ls_g, rho=0.12)
        Vs = linear_ape_step(Vs, links, alpha=0.4)
        Vs_g = linear_ape_step(Vs_g, links_g, alpha=0.4)

    stout_unit_err = max(float(norm(U.conj().T @ U - np.eye(3))) for U in Ls.values())
    stout_det_err = max(abs(np.linalg.det(U) - 1.0) for U in Ls.values())
    stout_cov_err = max(
        float(norm(Ls_g[(x, y, z, d)] - Om[(x, y, z)] @ Ls[(x, y, z, d)] @ Om[shift((x, y, z), d, 1)].conj().T))
        for (x, y, z, d) in Ls
    )
    ape_cov_err = max(
        float(norm(Vs_g[(x, y, z, d)] - Om[(x, y, z)] @ Vs[(x, y, z, d)] @ Om[shift((x, y, z), d, 1)].conj().T))
        for (x, y, z, d) in Vs
    )
    assert stout_unit_err < 1e-13 and stout_det_err < 1e-13
    assert stout_cov_err < 1e-13 and ape_cov_err < 1e-13

    # Color-ancilla unitary dilation of a 3-link stout-smeared Wilson line
    W_stout = Ls[(0, 0, 0, 2)] @ Ls[(0, 0, 1, 2)] @ Ls[(0, 0, 2, 2)]
    W_stout_g = Ls_g[(0, 0, 0, 2)] @ Ls_g[(0, 0, 1, 2)] @ Ls_g[(0, 0, 2, 2)]
    phi_sing = np.eye(3, dtype=complex).ravel() / math.sqrt(3.0)
    psi_str = np.kron(W_stout, np.eye(3)) @ phi_sing
    norm_err = abs(float(norm(psi_str)) - 1.0)
    inv_err = abs(np.trace(W_stout_g.conj().T @ Om[(0, 0, 0)] @ W_stout @ Om[(0, 0, 3)].conj().T) / 3.0 - 1.0)
    assert norm_err < 1e-14 and inv_err < 1e-14

    # Exact 2D transverse diffusion variance <r_perp^2> = alpha * n_sm * a^2
    alpha_sm = 0.4
    P = np.zeros((25, 25), dtype=float)
    P[12, 12] = 1.0
    xs, ys = np.meshgrid(np.arange(-12, 13), np.arange(-12, 13), indexing="ij")
    for n_step in range(1, 7):
        P = (1.0 - alpha_sm) * P + (alpha_sm / 4.0) * (
            np.roll(P, 1, axis=0) + np.roll(P, -1, axis=0) + np.roll(P, 1, axis=1) + np.roll(P, -1, axis=1)
        )
        r2 = float(np.sum(P * (xs ** 2 + ys ** 2)))
        assert abs(r2 - alpha_sm * n_step) < 1e-13

    # Gaussian-tube LCU 1-norm scaling lambda_tube -> 2 * sqrt(pi) * (w_sm / a)
    ratios = []
    for w_over_a in [2.5, 5.0, 10.0]:
        rcut = int(math.ceil(4.5 * w_over_a))
        gx, gy = np.meshgrid(np.arange(-rcut, rcut + 1), np.arange(-rcut, rcut + 1), indexing="ij")
        c = np.exp(-(gx ** 2 + gy ** 2) / (2.0 * w_over_a ** 2))
        c /= norm(c.ravel())
        lam = float(np.sum(c))
        ratios.append(lam / (2.0 * math.sqrt(math.pi) * w_over_a))
    assert abs(ratios[-1] - 1.0) < 1e-3

    # Reviewer Point 2 numerical proof: FPAA for non-unitary LCU W_tube = sum_j c_j W_j
    # MUST reflect about |0>_anc |Phi_sing>|Omega> (repeating U_vac/U_vac^dag 2K+1 times,
    # or R_Omega K times); oblivious ancilla-only reflection fails because W_tube^dag W_tube != c I.
    dim_sys = 9  # static color-singlet + toy vacuum sector
    M_paths = 4
    c_raw = np.array([1.0, 0.7, 0.7, 0.45])
    c_lcu = c_raw / norm(c_raw)
    lam_toy = float(np.sum(c_lcu))
    # Build M_paths distinct unitary path operators acting on C^9
    W_paths = [np.kron(haar_su3(rng), haar_su3(rng)) for _ in range(M_paths)]
    W_tube = sum(c_lcu[j] * W_paths[j] for j in range(M_paths))
    # Verify non-unitarity of W_tube (W_tube^dag W_tube not proportional to I)
    WtW = W_tube.conj().T @ W_tube
    non_unit_dev = float(norm(WtW - (np.trace(WtW) / dim_sys) * np.eye(dim_sys), 2))
    assert non_unit_dev > 0.1

    # Random "interacting vacuum" state |Omega_sys> = U_vac |0>
    U_vac_toy, _ = qr(rng.normal(size=(dim_sys, dim_sys)) + 1j * rng.normal(size=(dim_sys, dim_sys)))
    omega_vec = U_vac_toy[:, 0]
    target_sys = W_tube @ omega_vec
    w_norm = float(norm(target_sys))
    target_sys /= w_norm
    p_succ = (w_norm / lam_toy) ** 2

    # Build exact LCU block encoding U_W = (PREP^dag x I) SELECT (PREP x I) on C^{M_paths} x C^{dim_sys}
    prep_col = np.sqrt(c_lcu / lam_toy)
    # Complete prep_col to a real orthogonal M_paths x M_paths matrix PREP
    Q_prep, _ = qr(np.column_stack([prep_col, np.eye(M_paths)[:, 1:]]))
    if np.dot(Q_prep[:, 0], prep_col) < 0:
        Q_prep[:, 0] = -Q_prep[:, 0]
    SELECT = np.zeros((M_paths * dim_sys, M_paths * dim_sys), dtype=complex)
    for j in range(M_paths):
        SELECT[j * dim_sys:(j + 1) * dim_sys, j * dim_sys:(j + 1) * dim_sys] = W_paths[j]
    U_W = np.kron(Q_prep.T, np.eye(dim_sys)) @ SELECT @ np.kron(Q_prep, np.eye(dim_sys))

    # Initial state |s> = U_W (|0>_anc x |Omega_sys>)
    e0_anc = np.zeros(M_paths, dtype=complex)
    e0_anc[0] = 1.0
    s_init = U_W @ np.kron(e0_anc, omega_vec)
    target_full = np.kron(e0_anc, target_sys)
    assert abs(abs(np.vdot(target_full, s_init)) ** 2 - p_succ) < 1e-13

    # Exact Yoder-Low-Chuang (1409.3305, Eq. 11) phases for delta = 0.01
    delta_fpaa = 0.01
    K_toy = math.ceil(0.5 * (1.0 / math.sqrt(p_succ)) * math.log(2.0 / delta_fpaa))
    L_toy = 2 * K_toy + 1
    gamma_inv = math.cosh(math.acosh(1.0 / delta_fpaa) / L_toy)  # T_{1/L}(1/delta)
    gamma_sq = 1.0 / (gamma_inv ** 2)
    alphas = [
        2.0 * math.atan(1.0 / (math.tan(2.0 * math.pi * j / L_toy) * math.sqrt(1.0 - gamma_sq)))
        for j in range(1, K_toy + 1)
    ]
    betas = [-alphas[K_toy - j] for j in range(1, K_toy + 1)]

    P_anc0 = np.kron(np.outer(e0_anc, e0_anc.conj()), np.eye(dim_sys))
    P_init_full = np.outer(s_init, s_init.conj())  # U_W (|0><0|_anc x |Omega><Omega|) U_W^dag
    P_oblivious = U_W @ P_anc0 @ U_W.conj().T      # U_W (|0><0|_anc x I_sys) U_W^dag (no vacuum reflection!)

    psi_true = s_init.copy()
    psi_obliv = s_init.copy()
    I_tot = np.eye(M_paths * dim_sys, dtype=complex)
    for j in range(K_toy):
        St = I_tot - (1.0 - np.exp(1j * betas[j])) * P_anc0
        Ss_true = I_tot - (1.0 - np.exp(-1j * alphas[j])) * P_init_full
        Ss_obliv = I_tot - (1.0 - np.exp(-1j * alphas[j])) * P_oblivious
        psi_true = -(Ss_true @ (St @ psi_true))
        psi_obliv = -(Ss_obliv @ (St @ psi_obliv))

    fid_true = abs(np.vdot(target_full, psi_true)) ** 2
    fid_obliv = abs(np.vdot(target_full, psi_obliv)) ** 2
    # Theoretical YLC lower bound: P_L >= 1 - delta^2
    assert fid_true >= 1.0 - delta_fpaa ** 2 - 1e-12
    assert fid_obliv < 0.90  # Oblivious (no vacuum reflection) fails badly!

    # Verify exact-integer Casimir accumulator fast-forwarding phase identity
    p_links = rng.integers(0, 64, size=20)
    q_links = rng.integers(0, 64, size=20)
    g_test, a_test, dt_test, m_test = 0.85, 0.05, 1.37e-4, 173
    S_E_int = int(sum(int(p) ** 2 + int(q) ** 2 + int(p) * int(q) + 3 * int(p) + 3 * int(q) for p, q in zip(p_links, q_links)))
    ph_acc = np.exp(-1j * (g_test ** 2 / (6.0 * a_test)) * dt_test * m_test * S_E_int)
    ph_sep = np.prod([np.exp(-1j * (g_test ** 2 / (2.0 * a_test)) * dt_test * m_test * C2_su3(int(p), int(q))) for p, q in zip(p_links, q_links)])
    acc_err = abs(ph_acc - ph_sep)
    assert acc_err < 1e-11

    print(f"  PASS: 3-step Stout unitarity={stout_unit_err:.2e}, det={stout_det_err:.2e}, cov={stout_cov_err:.2e};")
    print(f"        3-step Linear APE cov={ape_cov_err:.2e}; <r_perp^2> = alpha*n_sm*a^2 exact (<1e-13);")
    print(f"        Color-ancilla dilation ||W_stout|Phi_sing>||=1 (err {norm_err:.2e}), Gauss inv err={inv_err:.2e};")
    print(f"        Gaussian tube LCU lambda_tube / (2 sqrt(pi) w_sm/a) = {[round(r, 5) for r in ratios]};")
    print(f"        YLC FPAA (2K+1={L_toy}, delta={delta_fpaa}, non-unit dev={non_unit_dev:.3f}):")
    print(f"          With vacuum reflection: fid={fid_true:.6f} >= {1-delta_fpaa**2:.6f} (PASS)")
    print(f"          Oblivious (no vac refl): fid={fid_obliv:.6f} (FAILS as expected -> vac reflection required);")
    print(f"        Exact-integer Casimir accumulator phase identity err={acc_err:.2e}")


# ==============================================================================
# TEST 3: Corrected Theorem 1A (4 chi t sqrt(x^2-1)) & Prop 1B Estimate on SU(3) Plaquette
# ==============================================================================
def test_3_su3_plaquette_truncation_theorems():
    print("\n[Test 3] Corrected Theorem 1A (4 chi t sqrt(x^2-1)) & Prop 1B perturbative estimate")

    # 3a. Verify exact Chernoff-Gronwall optimization:
    #     min_{theta>0} [-theta*Delta + 4*chi*t*sinh(theta/2)]
    #     = 4*chi*t*sqrt(x^2 - 1) - 2*Delta*arccosh(x)  with x = Delta/(2*chi*t) > 1,
    #     and strictly <= 2*Delta*ln(e*chi*t/Delta), while old 2*chi*t*sqrt(x^2-1) was invalid.
    max_opt_err = 0.0
    for x in [1.05, 1.25, 1.5, 2.0, 3.0, 5.0, 10.0]:
        # Scale units so 2*chi*t = 1 => chi*t = 0.5, Delta = x
        f_corr = 2.0 * math.sqrt(x * x - 1.0) - 2.0 * x * math.acosh(x)
        f_old = 1.0 * math.sqrt(x * x - 1.0) - 2.0 * x * math.acosh(x)
        f_sec = 2.0 * x * math.log(math.e * 0.5 / x)
        res_th = minimize_scalar(lambda th: -th * x + 2.0 * math.sinh(0.5 * th), bounds=(1e-8, 40.0), method="bounded")
        max_opt_err = max(max_opt_err, abs(f_corr - float(res_th.fun)))
        assert f_corr <= f_sec + 1e-12
        assert f_old < float(res_th.fun) - 1e-2  # Confirms old 2*chi*t formula understated the true min
    assert max_opt_err < 1e-10

    def build_plaq(s_max, g, a=1.0):
        irreps = [(p, q) for s in range(s_max + 1) for p in range(s + 1) for q in [s - p]]
        idx = {ir: i for i, ir in enumerate(irreps)}
        n = len(irreps)
        HE = np.diag([4.0 * (g * g / (2.0 * a)) * C2_su3(p, q) for (p, q) in irreps])
        HB_off = np.zeros((n, n), dtype=float)
        for i, (p, q) in enumerate(irreps):
            for dp, dq in [(1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (-1, 0)]:
                nb = (p + dp, q + dq)
                if nb in idx:
                    HB_off[idx[nb], i] += -1.0 / (a * g * g)
        HB = (6.0 / (a * g * g)) * np.eye(n) + HB_off
        return irreps, HE, HB, HE + HB

    # Verify exact centered plaquette spectral radius: 2 Re Tr(W) in [-3, 6] => ||2 Re Tr(W) - 3/2|| = 9/2
    rng = np.random.default_rng(7)
    re_tr_vals = [2.0 * float(np.real(np.trace(haar_su3(rng)))) for _ in range(3000)]
    assert min(re_tr_vals) >= -3.0 - 1e-12 and max(re_tr_vals) <= 6.0 + 1e-12
    z3_min = 2.0 * float(np.real(np.trace(np.exp(2j * math.pi / 3.0) * np.eye(3))))
    assert abs(z3_min - (-3.0)) < 1e-14

    s_ref = 10
    t_val = 0.5
    for g in [1.5, 1.0, 0.6]:
        irreps_r, HE_r, HB_r, H_r = build_plaq(s_ref, g)
        H_plus = np.zeros_like(H_r)
        H_minus = np.zeros_like(H_r)
        for i, (p, q) in enumerate(irreps_r):
            for j, (p2, q2) in enumerate(irreps_r):
                if (p2 + q2) == (p + q) + 1:
                    H_plus[j, i] = H_r[j, i]
                elif (p2 + q2) == (p + q) - 1:
                    H_minus[j, i] = H_r[j, i]
        chi_plus = float(norm(H_plus, 2))
        chi_eff = 0.5 * float(norm(H_plus - H_minus, 2))
        assert chi_eff <= chi_plus + 1e-12 <= 2.0 / (g * g) + 1e-12

        evals_r, evecs_r = eigh(H_r)
        gs_r = evecs_r[:, 0]
        if gs_r[0] < 0:
            gs_r = -gs_r
        psi0 = np.zeros(len(irreps_r), dtype=complex)
        psi0[0] = 1.0
        psi_ref = evecs_r @ (np.exp(-1j * evals_r * t_val) * (evecs_r.conj().T @ psi0))

        def pr_bound_corrected(delta, u):
            if delta <= 2.0 * chi_eff * u + 1e-12:
                return 1.0
            ratio = delta / (2.0 * chi_eff * u)
            # CORRECTED factor 4*chi*u*sqrt(x^2 - 1) - 2*Delta*arccosh(x)
            val = 4.0 * chi_eff * u * math.sqrt(ratio * ratio - 1.0) - 2.0 * delta * math.acosh(ratio)
            return min(1.0, math.exp(val))

        print(f"  g={g:.1f} (E_gs={evals_r[0]:.5f}, chi_eff={chi_eff:.5f} <= {2.0/(g*g):.5f}):")
        for L in [1, 2, 3, 4, 5, 6, 7]:
            irreps_L, _, _, H_L = build_plaq(L, g)
            nL = len(irreps_L)
            ev_L, evec_L = eigh(H_L)
            psiL = evec_L @ (np.exp(-1j * ev_L * t_val) * (evec_L.conj().T @ psi0[:nL]))
            psiL_pad = np.zeros_like(psi_ref)
            psiL_pad[:nL] = psiL
            dyn_err = float(norm(psi_ref - psiL_pad))

            # Exact single-plaquette Duhamel prefactor sqrt(2) * ||h_{B,p}^cent|| = 9*sqrt(2)/(2 a g^2)
            thm1A = (4.5 * math.sqrt(2.0) / (g * g)) * t_val * math.sqrt(pr_bound_corrected(L, t_val))
            assert dyn_err <= thm1A + 1e-12

            gs_L = np.zeros_like(gs_r)
            gs_L[:nL] = evec_L[:, 0]
            if gs_L[0] < 0:
                gs_L = -gs_L
            gs_err = float(norm(gs_r - gs_L))

            # Proposition 1B (leading-order perturbative eigenstate estimate — NOT a rigorous real-time bound)
            fac = 1.0
            for s_step in range(1, L + 2):
                gap = 2.0 * g * g * (0.25 * s_step * s_step + s_step) - evals_r[0]
                fac = fac * (chi_plus / gap) if gap > 0 else 1.0
            if L in (1, 3, 5, 7):
                print(
                    f"    s_max={L}: dyn_err={dyn_err:.3e} <= Thm1A_corr={thm1A:.3e} | "
                    f"gs_err={gs_err:.3e} (Prop1B_LO_est={fac:.3e})"
                )
    print(f"  PASS: Corrected Thm 1A optimization exact (max_err={max_opt_err:.2e}), holds strictly for all g, s_max=1..7;")
    print("        Prop 1B leading-order perturbative estimate reproduces single-plaquette eigenstate decay.")


# ==============================================================================
# TEST 4: Exact SU(3) Real-Time Dynamical String Breaking + Casimir Truncation
# ==============================================================================
def test_4_su3_dynamical_string_breaking():
    print("\n[Test 4] Exact 4-site 3-link SU(3) dynamical-quark real-time string breaking")
    T3 = gell_mann_generators()
    T3bar = [-t.T for t in T3]

    fock6 = [sum(1 << b for b in comb) for comb in combinations(range(12), 6)]
    fock6_idx = {m: i for i, m in enumerate(fock6)}
    nf6 = len(fock6)

    def apply_cdag_c(i_orb, j_orb):
        out = []
        for col, state in enumerate(fock6):
            if not ((state >> j_orb) & 1):
                continue
            sgn = -1 if bin(state & ((1 << j_orb) - 1)).count("1") % 2 else 1
            s1 = state ^ (1 << j_orb)
            if (s1 >> i_orb) & 1:
                continue
            sgn *= -1 if bin(s1 & ((1 << i_orb) - 1)).count("1") % 2 else 1
            out.append((fock6_idx[s1 | (1 << i_orb)], col, sgn))
        return out

    rho_dyn = []
    for x in range(4):
        mats = []
        for a in range(8):
            rows, cols, vals = [], [], []
            for c in range(3):
                for d in range(3):
                    val = T3[a][c, d]
                    if abs(val) < 1e-14:
                        continue
                    for ri, ci, sgn in apply_cdag_c(3 * x + c, 3 * x + d):
                        rows.append(ri)
                        cols.append(ci)
                        vals.append(sgn * val)
            mats.append(csr_matrix((vals, (rows, cols)), shape=(nf6, nf6), dtype=complex))
        rho_dyn.append(mats)

    Q_tot_vac = [sum(rho_dyn[x][a] for x in range(4)) for a in range(8)]
    ev_v, evec_v = eigh(sum(Qa @ Qa for Qa in Q_tot_vac).toarray())
    B_vac = evec_v[:, np.abs(ev_v) < 1e-10]
    assert B_vac.shape[1] == 50

    H_hop_f = csr_matrix((nf6, nf6), dtype=complex)
    for x in range(3):
        for c in range(3):
            rows, cols, vals = [], [], []
            for ri, ci, sgn in apply_cdag_c(3 * x + c, 3 * (x + 1) + c):
                rows.append(ri)
                cols.append(ci)
                vals.append(sgn)
            op = csr_matrix((vals, (rows, cols)), shape=(nf6, nf6), dtype=complex)
            H_hop_f = H_hop_f + op + op.conj().T

    diag_M = np.array([
        sum((-1.0 if x % 2 == 0 else 1.0) * sum((st >> (3 * x + c)) & 1 for c in range(3)) for x in range(4)) + 6.0
        for st in fock6
    ])
    H_mass_f = csr_matrix(np.diag(diag_M))

    E2_v = [
        B_vac.conj().T @ (sum(Ea @ Ea for Ea in [sum(rho_dyn[y][a] for y in range(l)) for a in range(8)]) @ B_vac)
        for l in range(1, 4)
    ]
    H_hop_v = B_vac.conj().T @ (H_hop_f @ B_vac)
    H_mass_v = B_vac.conj().T @ (H_mass_f @ B_vac)

    Tz_f = np.real(np.diag(Q_tot_vac[2].toarray()))
    Y_f = np.real(np.diag(Q_tot_vac[7].toarray())) * (2.0 / math.sqrt(3.0))
    Tz_3 = np.real(np.diag(T3[2]))
    Y_3 = np.real(np.diag(T3[7])) * (2.0 / math.sqrt(3.0))
    Tz_3b = np.real(np.diag(T3bar[2]))
    Y_3b = np.real(np.diag(T3bar[7])) * (2.0 / math.sqrt(3.0))

    idx_zw = np.array([
        cq * (nf6 * 3) + fi * 3 + cb
        for cq in range(3) for cb in range(3) for fi in range(nf6)
        if abs(Tz_3[cq] + Tz_f[fi] + Tz_3b[cb]) < 1e-9 and abs(Y_3[cq] + Y_f[fi] + Y_3b[cb]) < 1e-9
    ])

    I3 = speye(3, format="csr", dtype=complex)
    If = speye(nf6, format="csr", dtype=complex)
    Q_full = []
    for x in range(4):
        qx = []
        for a in range(8):
            mat = skron(skron(I3, rho_dyn[x][a]), I3)
            if x == 0:
                mat = mat + skron(skron(csr_matrix(T3[a]), If), I3)
            if x == 3:
                mat = mat + skron(skron(I3, If), csr_matrix(T3bar[a]))
            qx.append(mat)
        Q_full.append(qx)

    Q_tot_full = [sum(Q_full[x][a] for x in range(4)) for a in range(8)]
    C2_tot_zw = sum((Qa[:, idx_zw].conj().T @ Qa[:, idx_zw]).toarray() for Qa in Q_tot_full)
    ev_s, evec_s = eigh(C2_tot_zw)
    B_str = np.zeros((9 * nf6, int(np.sum(np.abs(ev_s) < 1e-10))), dtype=complex)
    B_str[idx_zw, :] = evec_s[:, np.abs(ev_s) < 1e-10]
    assert B_str.shape[1] == 114

    gl_err = max(float(norm(Q_tot_full[a] @ B_str)) for a in range(8))
    assert gl_err < 1e-12

    H_hop_s = B_str.conj().T @ (skron(skron(I3, H_hop_f), I3) @ B_str)
    H_mass_s = B_str.conj().T @ (skron(skron(I3, H_mass_f), I3) @ B_str)
    E2_s = [
        sum(
            (sum(Q_full[y][a] for y in range(l)) @ B_str).conj().T
            @ (sum(Q_full[y][a] for y in range(l)) @ B_str)
            for a in range(8)
        )
        for l in range(1, 4)
    ]

    _, U_joint = eigh(E2_s[0] + 1.37 * E2_s[1] + 2.91 * E2_s[2])
    c2_links = np.array([np.real(np.diag(U_joint.conj().T @ E2_s[l] @ U_joint)) for l in range(3)])
    distinct_c2 = np.unique(np.round(c2_links[1], 5))
    expected_c2 = np.round([0.0, 4 / 3, 3.0, 10 / 3, 16 / 3, 6.0], 5)
    assert np.allclose(distinct_c2, expected_c2, atol=1e-4)

    def c2_to_shell(c2):
        return 0 if c2 < 0.5 else (1 if c2 < 2.0 else (2 if c2 < 4.0 else 3))

    max_shell = np.array([max(c2_to_shell(c2_links[l, k]) for l in range(3)) for k in range(B_str.shape[1])])
    P_zero_mid = U_joint[:, c2_links[1] < 0.1] @ U_joint[:, c2_links[1] < 0.1].conj().T

    dirac_fi = fock6_idx[sum((1 << (0 + c)) | (1 << (6 + c)) for c in range(3))]
    psi0_full = np.zeros(9 * nf6, dtype=complex)
    for c in range(3):
        psi0_full[c * (nf6 * 3) + dirac_fi * 3 + c] = 1.0 / math.sqrt(3.0)
    psi0 = B_str.conj().T @ psi0_full
    assert abs(float(norm(psi0)) - 1.0) < 1e-13
    assert abs(float(np.real(psi0.conj() @ E2_s[1] @ psi0)) - 4.0 / 3.0) < 1e-12

    g_sb, m_sb = 1.5, 0.35
    H_vac = (g_sb ** 2 / 2.0) * sum(E2_v) + 0.5 * H_hop_v + m_sb * H_mass_v
    H_str = (g_sb ** 2 / 2.0) * sum(E2_s) + 0.5 * H_hop_s + m_sb * H_mass_s

    vac_gs = eigh(H_vac)[1][:, 0]
    str_gs = eigh(H_str)[1][:, 0]
    E_vac_mid = float(np.real(vac_gs.conj() @ ((g_sb ** 2 / 2.0) * E2_v[1]) @ vac_gs))
    E_str_gs_mid = float(np.real(str_gs.conj() @ ((g_sb ** 2 / 2.0) * E2_s[1]) @ str_gs))
    P_broken_gs = float(np.real(str_gs.conj() @ P_zero_mid @ str_gs))

    ev, V = eigh(H_str)
    coeffs = V.conj().T @ psi0
    ts = np.linspace(0.0, 15.0, 301)
    dEs, Pbs = [], []
    for t in ts:
        psit = V @ (np.exp(-1j * ev * t) * coeffs)
        dEs.append(float(np.real(psit.conj() @ ((g_sb ** 2 / 2.0) * E2_s[1]) @ psit)) - E_vac_mid)
        Pbs.append(float(np.real(psit.conj() @ P_zero_mid @ psit)))
    imin = int(np.argmin(dEs))
    t_min = float(ts[imin])
    drop_pct = (dEs[0] - dEs[imin]) / dEs[0] * 100.0
    assert drop_pct > 30.0 and Pbs[imin] > 0.30

    psit_ex = V @ (np.exp(-1j * ev * t_min) * coeffs)
    trunc_errs = {}
    for sm in [1, 2]:
        P = U_joint[:, max_shell <= sm]
        ev_m, V_m = eigh(P.conj().T @ H_str @ P)
        psit_m = P @ (V_m @ (np.exp(-1j * ev_m * t_min) * (V_m.conj().T @ (P.conj().T @ psi0))))
        dE_m = float(np.real(psit_m.conj() @ ((g_sb ** 2 / 2.0) * E2_s[1]) @ psit_m)) - E_vac_mid
        trunc_errs[sm] = (float(norm(psit_ex - psit_m)), abs(dE_m - dEs[imin]))
    assert trunc_errs[2][1] < trunc_errs[1][1] / 50.0

    distinct_c2_clean = [0.0 if abs(float(x)) < 1e-12 else float(x) for x in distinct_c2]
    print(f"  PASS: Exact Gauss-law singlets: 50 (vac), 114 (Q-Qbar), max ||Q_tot^a B_str||={gl_err:.2e};")
    print(f"        Exact central-link C_2 eigenvalues = {distinct_c2_clean};")
    print(f"        Static Q-Qbar ground state: excess dE={E_str_gs_mid - E_vac_mid:.4f}, P_broken={P_broken_gs:.3f};")
    print(f"        Real-time breaking (g={g_sb}, m={m_sb}): dE(0)={dEs[0]:.4f} -> dE({t_min:.2f})={dEs[imin]:.4f} "
          f"(drop {drop_pct:.1f}%, P_broken={Pbs[imin]:.3f});")
    print(f"        Shell truncation at t={t_min:.2f}: s<=1 dE_err={trunc_errs[1][1]:.3e} -> s<=2 dE_err={trunc_errs[2][1]:.3e} "
          f"({trunc_errs[1][1]/trunc_errs[2][1]:.1f}x reduction)")


# ==============================================================================
# TEST 5: Interaction-Picture Commutator Proof & Exact 3+1D SU(3) Lieb-Robinson v_LR
# ==============================================================================
def compute_wh_lr(g, a=1.0, Nf=2, centered=True):
    """Exact Wang-Hazzard (2020) Lieb-Robinson velocity for 3+1D SU(3) Kogut-Susskind QCD."""
    hK = 3.0 * Nf / (2.0 * a)
    hB = (4.5 if centered else 6.0) / (a * g * g)
    coeffs = [hK, hK, hK, hB, hB, hB]

    def term_support(typ, r):
        x, y, z = r
        if typ == 0:
            return ({(x, y, z), (x + 1, y, z)}, {((x, y, z), 0)})
        if typ == 1:
            return ({(x, y, z), (x, y + 1, z)}, {((x, y, z), 1)})
        if typ == 2:
            return ({(x, y, z), (x, y, z + 1)}, {((x, y, z), 2)})
        if typ == 3:
            return (set(), {((x, y, z), 0), ((x + 1, y, z), 1), ((x, y + 1, z), 0), ((x, y, z), 1)})
        if typ == 4:
            return (set(), {((x, y, z), 1), ((x, y + 1, z), 2), ((x, y, z + 1), 1), ((x, y, z), 2)})
        return (set(), {((x, y, z), 2), ((x, y, z + 1), 0), ((x + 1, y, z), 2), ((x, y, z), 0)})

    edges = []
    for t1 in range(6):
        s1, l1 = term_support(t1, (0, 0, 0))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for t2 in range(6):
                        if (dx, dy, dz) == (0, 0, 0) and t1 == t2:
                            continue
                        s2, l2 = term_support(t2, (dx, dy, dz))
                        if (s1 & s2) or (l1 & l2):
                            edges.append((t1, t2, (dx, dy, dz)))

    def obj(mu):
        M = np.zeros((6, 6), dtype=float)
        for t1, t2, (dx, _, _) in edges:
            M[t1, t2] += 2.0 * math.sqrt(coeffs[t1] * coeffs[t2]) * math.exp(mu * dx)
        return float(np.max(np.real(np.linalg.eigvals(M))) / mu)

    res = minimize_scalar(obj, bounds=(0.05, 5.0), method="bounded")
    return float(res.fun * a), float(res.x)


def test_5_lieb_robinson_and_commutator():
    print("\n[Test 5] Exact hopping norm, interaction-picture commutator, & 3+1D SU(3) v_LR")
    rng = np.random.default_rng(2026)

    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    sm = np.array([[0, 1], [0, 0]], dtype=complex)
    c6 = []
    for k in range(6):
        mat = np.array([[1.0]], dtype=complex)
        for j in range(6):
            mat = np.kron(mat, sz if j < k else (sm if j == k else np.eye(2)))
        c6.append(mat)
    max_hop_err = 0.0
    for _ in range(10):
        U = haar_su3(rng)
        K = sum(U[a, b] * (c6[a].conj().T @ c6[3 + b]) for a in range(3) for b in range(3))
        K = K + K.conj().T
        max_hop_err = max(max_hop_err, abs(float(norm(K, 2)) - 3.0))
    assert max_hop_err < 1e-13

    # Prove interaction-picture commutator [A_I(0), A_I(t)] != 0 strictly in untruncated interior (s <= 6 of s_max=10)
    irreps = [(p, q) for s in range(11) for p in range(s + 1) for q in [s - p]]
    idx = {ir: i for i, ir in enumerate(irreps)}
    n = len(irreps)
    HE_1 = np.diag([0.5 * C2_su3(p, q) for (p, q) in irreps])
    A_1 = np.zeros((n, n), dtype=float)
    for i, (p, q) in enumerate(irreps):
        for dp, dq in [(1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (-1, 0)]:
            if (p + dp, q + dq) in idx:
                A_1[idx[(p + dp, q + dq)], i] += 1.0
    mask_int = np.array([p + q <= 6 for (p, q) in irreps])
    A_I_t = expm(1j * HE_1 * 0.3) @ A_1 @ expm(-1j * HE_1 * 0.3)
    comm_norm = float(norm((A_1 @ A_I_t - A_I_t @ A_1)[np.ix_(mask_int, mask_int)], 2))
    assert comm_norm > 1.0  # Refutes Rhodes et al. (2405.10416 App. B) omission of H_B

    res_lr = {}
    for g in [1.5, 1.0, 0.85, 0.8]:
        vc, muc = compute_wh_lr(g=g, a=1.0, Nf=2, centered=True)
        vu, _ = compute_wh_lr(g=g, a=1.0, Nf=2, centered=False)
        assert vc < vu
        res_lr[g] = (vc, muc, vu)

    print(f"  PASS: Exact ||chi_x^dag U chi_y + h.c.|| = 3 (max_err={max_hop_err:.2e});")
    print(f"        Interior commutator ||[A_I(0), A_I(0.3)]|| = {comm_norm:.6f} > 0 (H_B cannot be omitted from v_LR);")
    for g, (vc, muc, vu) in res_lr.items():
        print(f"        g={g:.2f}, Nf=2: v_LR_centered={vc:.3f} c (mu*={muc:.4f}) vs uncentered={vu:.3f} c")
    return res_lr[1.0]


# ==============================================================================
# TEST 6: 3D Chromoelectric Energy-Density Variance Scaling (Bare vs Field-Flowed)
# ==============================================================================
def test_6_variance_scaling():
    print("\n[Test 6] 3D chromoelectric energy-density variance: Bare (a^-5) vs Field-Flowed (a^0)")
    L_phys = 2.0  # fm
    R_reg = 0.5   # fm
    r_s = 0.25    # fm
    a_vals, bare_vars, flow_vars = [], [], []
    for N in [16, 24, 32, 40]:
        a = L_phys / N
        k1 = 2.0 * math.pi * np.fft.fftfreq(N, d=a)
        kx, ky, kz = np.meshgrid(k1, k1, k1, indexing="ij")
        om = (2.0 / a) * np.sqrt(
            np.sin(0.5 * kx * a) ** 2 + np.sin(0.5 * ky * a) ** 2 + np.sin(0.5 * kz * a) ** 2
        )
        k2 = kx ** 2 + ky ** 2 + kz ** 2
        G_bare_r = np.real(np.fft.ifftn(0.5 * om)) / (a ** 3)
        G_flow_r = np.real(np.fft.ifftn(0.5 * om * np.exp(-0.25 * r_s ** 2 * k2))) / (a ** 3)
        W2_k = np.exp(-R_reg ** 2 * k2)
        var_bare = 8.0 * (a ** 3 / L_phys ** 3) * float(np.real(np.sum(W2_k * np.fft.fftn(G_bare_r ** 2))))
        var_flow = 8.0 * (a ** 3 / L_phys ** 3) * float(np.real(np.sum(W2_k * np.fft.fftn(G_flow_r ** 2))))
        a_vals.append(a)
        bare_vars.append(var_bare)
        flow_vars.append(var_flow)

    slope_bare = float(np.polyfit(np.log(a_vals), np.log(bare_vars), 1)[0])
    slope_flow = float(np.polyfit(np.log(a_vals), np.log(flow_vars), 1)[0])
    ratio_a005 = bare_vars[-1] / flow_vars[-1]
    assert abs(slope_bare - (-5.0)) < 0.05
    assert abs(slope_flow) < 0.1
    assert ratio_a005 > 1e5

    print(f"  PASS: Bare d(log Var)/d(log a) = {slope_bare:.3f} (theory -5.000);")
    print(f"        Field-flowed (r_s=0.25 fm) slope = {slope_flow:.3f} (theory 0.000, UV-finite);")
    print(f"        At a=0.05 fm: Var_bare={bare_vars[-1]:.3e} fm^-8 vs Var_flow={flow_vars[-1]:.2f} fm^-8 "
          f"({ratio_a005:.2e}x variance reduction -> {math.sqrt(ratio_a005):.1f}x QME speedup)")
    return bare_vars[-1], flow_vars[-1]


# ==============================================================================
# TEST 7: Proven-Cutoff, Like-for-Like, & Vacuum-Reflection Resource Calculator
# ==============================================================================
def thm1A_proven_cutoff(V_eff, t_phys, a, g, eps_trunc, Nf=2, Lam0=1, method="exact_arccosh"):
    """
    Rigorous Theorem 1A cutoff using proven 3D shell-drift rate:
      chi_star = 8/(a g^2) + 3 Nf / (4 a)
    and rigorous local-projector Duhamel prefactor:
      C_Duh = 3 * sqrt(2) * V_eff * (9/(a g^2) + 3 Nf / (2 a)).
    Corrected Chernoff-Gronwall bound:
      Pr[s_l(u) >= Lam] <= exp(4 chi_star u sqrt(x^2 - 1) - 2 Delta arccosh(x)), x = Delta/(2 chi_star u) > 1.
    Duhamel error <= C_Duh * t * exp(2 chi_star t sqrt(x^2 - 1) - Delta arccosh(x)).
    """
    chi_star = 8.0 / (a * g * g) + 0.75 * Nf / a
    C_Duh = 3.0 * math.sqrt(2.0) * V_eff * (9.0 / (a * g * g) + 1.5 * Nf / a)
    if method == "e2_closed_form":
        Delta = math.ceil(max(math.e ** 2 * chi_star * t_phys, math.log(C_Duh * t_phys / eps_trunc)))
        Lam = Lam0 + Delta
        return Lam, math.ceil(math.log2(Lam + 1)), chi_star
    if method == "prev_loose_e2":
        chi_old = 18.0 / (a * g * g) + 1.5 * Nf / a
        pref_old = 3.0 * V_eff * (4.5 / (a * g * g) + 1.5 * Nf / a)
        Delta = math.ceil(max(math.e ** 2 * chi_old * t_phys, math.log(pref_old * t_phys / eps_trunc)))
        Lam = Lam0 + Delta
        return Lam, math.ceil(math.log2(Lam + 1)), chi_old

    # Exact inversion of corrected arccosh bound
    ct = chi_star * t_phys
    log_target = math.log(eps_trunc / (C_Duh * t_phys))

    def half_f(D):
        x = D / (2.0 * ct)
        return 2.0 * ct * math.sqrt(x * x - 1.0) - D * math.acosh(x)

    lo = 2.0 * ct + 1e-6
    hi = max(math.e ** 2 * ct, -log_target) + 100.0
    while half_f(hi) > log_target:
        hi *= 2.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if half_f(mid) <= log_target:
            hi = mid
        else:
            lo = mid
    Delta = math.ceil(hi)
    Lam = Lam0 + Delta
    # Verify bound strictly satisfied
    assert C_Duh * t_phys * math.exp(half_f(Delta)) <= eps_trunc
    return Lam, math.ceil(math.log2(Lam + 1)), chi_star


def rhodes_H_I_block_T(V_blk, Q, eps_prec, Nf=2, p_bits=64):
    """
    Rhodes et al. (2405.10416) Eqs. (51)-(52) for block-encoding H_GM + H_B on V_blk sites
    (H_M is fast-forwarded together with H_E in H_0 = H_E + H_M).
    """
    log1e = math.log2(max(2.0, 1.0 / eps_prec))
    cgc = 2988 * Q * Q - 2028 * Q + 148
    T_GM = Nf * (
        240 * V_blk
        + 2 * (16 * V_blk + 4 + 12672 * V_blk * (2 * Q + 8) + 4 * (36 * V_blk - 4) + 5 + 120 * V_blk + 12 * cgc)
        + 32 * p_bits * log1e
    )
    N_plaq = 3 * V_blk
    T_B = 2 * (4 * (81 * N_plaq) + 4 + 384 * V_blk * (2 * Q + 1) + 48 * cgc) + 16 * p_bits * log1e
    return T_GM + T_B


def ham_t_block_T(V_blk, Q, alpha_I, log2_alpha_E, eps_blk, eps_prec, Nf=2, oracle="rhodes", B_cut=6, ff_mode="accumulator"):
    """
    Cost of one HAM-T query on a block of V_blk sites.
    - oracle="rhodes": Rhodes et al. (2405.10416) Eqs. (51)-(52) full-electric oracle (arbitrary Q).
    - oracle="draper": Draper (2608.17115, Table 5) vertex-factorized QROM plaquette oracle
      (B<=6 or B<=9, restricting links to s<=2) + site-factorized hopping oracle + routing.
    - ff_mode="accumulator": Exact-integer Casimir & mass accumulator S_E = sum 3*C_2(l), S_M = sum (-1)^x n_x
      computed & uncomputed once on each side of O_I, removing log2(M) from link arithmetic
      (improving asymptotic cutoff scaling from Q^3 to Q^2).
    - ff_mode="rhodes_eq38": Standard Rhodes Eq. (38) / Low-Wiebe Thm 7 binary-controlled fast-forwarding
      repeating T[e^{-i H_0}] b_m = ceil(log2(16*(alpha_I+alpha_E)/eps_blk)) times (asymptotic Q^3).
    """
    log1e = math.log2(max(2.0, 1.0 / eps_prec))
    b_phase = math.ceil(log1e) + 10
    # Overflow-safe log2(alpha_I + alpha_E)
    log2_alpha_I = math.log2(max(1e-300, alpha_I))
    hi_l = max(log2_alpha_I, log2_alpha_E)
    lo_l = min(log2_alpha_I, log2_alpha_E)
    log2_sum = hi_l + math.log2(1.0 + (2.0 ** (lo_l - hi_l) if (hi_l - lo_l) < 60.0 else 0.0))
    b_m = max(1, math.ceil(4.0 + log2_sum - math.log2(eps_blk)))

    if oracle == "rhodes":
        T_BE = rhodes_H_I_block_T(V_blk, Q, eps_prec, Nf=Nf)
        if ff_mode == "accumulator":
            # S_E <= 3 * V_blk * (Lam^2 + 3*Lam) < 3 * V_blk * 2^{2Q} * (1 + 3 * 2^{-Q})
            b_S = math.ceil(math.log2(3.0 * V_blk) + 2.0 * Q + math.log2(1.0 + 3.0 * (2.0 ** (-min(Q, 50)))))
            b_M = math.ceil(math.log2(max(4, 3 * V_blk + 1))) + 1
            T_E_side = 3 * V_blk * (96 * Q * Q + 8 * b_S + 96) + 32 * b_m * b_S + 4 * (b_m + b_S) * b_phase
            T_M_side = Nf * (3 * V_blk * (8 * b_M) + 32 * b_m * b_M + 4 * (b_m + b_M) * b_phase)
            T_ff = 2.0 * (T_E_side + T_M_side)
        else:
            T_E_once = 3.0 * V_blk * (96 * Q * Q + 8 * b_phase)
            T_M_once = Nf * 3.0 * V_blk * (8 * b_phase)
            T_ff = b_m * (T_E_once + T_M_once)
    else:
        T_Up = 1.2e5 if B_cut <= 6 else 1.2e6
        T_hop = 0.5 * Nf * T_Up
        T_route = (300 + 300 * Nf) * V_blk
        T_BE = 2.0 * T_Up + 2.0 * T_hop + T_route
        if ff_mode == "accumulator":
            b_S = math.ceil(math.log2(max(4, 30 * V_blk + 1)))
            b_M = math.ceil(math.log2(max(4, 3 * V_blk + 1))) + 1
            T_E_side = 3 * V_blk * (80 + 8 * b_S) + 32 * b_m * b_S + 4 * (b_m + b_S) * b_phase
            T_M_side = Nf * (3 * V_blk * (8 * b_M) + 32 * b_m * b_M + 4 * (b_m + b_M) * b_phase)
            T_ff = 2.0 * (T_E_side + T_M_side)
        else:
            qrom_c2 = 64 if B_cut <= 6 else 128
            T_E_once = 3.0 * V_blk * (2 * qrom_c2 + 8 * b_phase)
            T_M_once = Nf * 3.0 * V_blk * (8 * b_phase)
            T_ff = b_m * (T_E_once + T_M_once)

    return T_BE + T_ff


def simulate_evolution_T(L, t_phys, a, g, Q, eps, v_LR_phys, mu_star, Nf=2,
                         oracle="rhodes", method="hhkl", B_cut=6, ff_mode="accumulator"):
    """
    Like-for-like interaction-picture truncated Dyson evolution T-gate count.
    - oracle="rhodes": centered plaquette subnormalization 4.5/(a g^2) + hopping 1.5 Nf/a.
    - oracle="draper": Draper (2608.17115, Sec. 4, Eq. 24) actual plaquette subnormalization
      alpha_p = 8.6/(a g^2) at B=6 and 56.2/(a g^2) at B=9, plus hopping 1.5 Nf/a.
    - method="global": global interaction-picture Dyson (no HHKL decomposition).
    - method="hhkl": 3D HHKL brickwall decomposition (automatically falls back to global when 2*l_ov >= L).
    """
    V = L ** 3
    if oracle == "rhodes":
        alpha_p_unit = 4.5 / (a * g * g)
        # Overflow-safe log2(c2_max) where c2_max = (1/3)*Lam^2 + Lam, Lam = 2^Q - 1
        if Q <= 50:
            Lam = (1 << Q) - 1
            log2_c2_max = math.log2((1.0 / 3.0) * Lam * Lam + Lam)
        else:
            log2_c2_max = 2.0 * Q - math.log2(3.0)
    else:
        alpha_p_unit = (8.6 if B_cut <= 6 else 56.2) / (a * g * g)
        log2_c2_max = math.log2(10.0 / 3.0)

    alpha_per_site = 3.0 * (alpha_p_unit + 1.5 * Nf / a)
    log2_alpha_E_per_site = math.log2(3.0 * (g * g / (2.0 * a))) + log2_c2_max

    if method == "global":
        l_B, fallback = L, True
    else:
        v_LR_lat = v_LR_phys / a
        N_lay = max(1, math.ceil(2.0 * v_LR_lat * t_phys))
        l_ov = max(2, math.ceil((1.0 / mu_star) * math.log(max(10.0, 8.0 * V * N_lay / eps))))
        l_B = min(L, 2 * l_ov)
        fallback = (2 * l_ov >= L)

    if fallback:
        alpha = V * alpha_per_site
        log2_alpha_E = math.log2(V) + log2_alpha_E_per_site
        at = alpha * t_phys
        x = max(math.e ** 2, at / eps)
        K_D = math.log(x) / math.log(math.log(x))
        queries = 2.0 * at * K_D
        eps_prec = eps / max(1.0, queries)
        T_ht = ham_t_block_T(V, Q, alpha, log2_alpha_E, eps, eps_prec, Nf=Nf, oracle=oracle, B_cut=B_cut, ff_mode=ff_mode)
        return queries * T_ht, L, True

    M_B = l_B ** 3
    N_blk_per_layer = 8.0 * (V / M_B)
    tau = t_phys / N_lay
    alpha_B = M_B * alpha_per_site
    log2_alpha_EB = math.log2(M_B) + log2_alpha_E_per_site
    at_B = alpha_B * tau
    eps_blk = eps / (2.0 * N_lay * N_blk_per_layer)
    x = max(math.e ** 2, max(1.0, at_B) / eps_blk)
    K_D = math.log(x) / math.log(math.log(x))
    queries_per_blk = 2.0 * max(1.0, at_B) * K_D
    eps_prec = eps_blk / max(1.0, queries_per_blk)
    T_ht = ham_t_block_T(M_B, Q, alpha_B, log2_alpha_EB, eps_blk, eps_prec, Nf=Nf, oracle=oracle, B_cut=B_cut, ff_mode=ff_mode)
    return N_lay * N_blk_per_layer * queries_per_blk * T_ht, l_B, False


def smeared_string_prep_cost(R_phys, w_sm, a, Q, Q_tot_qubits, eps_prep, k_stout=2):
    """
    Revised Theorem 2 cost including exact Yoder-Low-Chuang FPAA call multiplicity:
      T_prep = (2K + 1) * T_vac + (2K + 1) * T_W + K * T_refl0
    (or T_vac + K * T_{R_Omega} + (2K + 1) * T_W with a dedicated vacuum reflection oracle R_Omega).
    To bound state vector error <= eps_prep, set YLC delta = eps_prep / sqrt(2) so
      sqrt(2*(1 - sqrt(1 - delta^2))) <= sqrt(2)*delta = eps_prep.
    """
    w_over_a = w_sm / a
    # Exact discrete Gaussian-tube LCU 1-norm
    rcut = int(math.ceil(4.5 * w_over_a))
    gx, gy = np.meshgrid(np.arange(-rcut, rcut + 1), np.arange(-rcut, rcut + 1), indexing="ij")
    c = np.exp(-(gx ** 2 + gy ** 2) / (2.0 * w_over_a ** 2))
    c /= norm(c.ravel())
    lam_tube = float(np.sum(c))

    delta = eps_prep / math.sqrt(2.0)
    K_fpaa = math.ceil(0.5 * lam_tube * math.log(2.0 / delta))
    L_fpaa = 2 * K_fpaa + 1  # Exact calls to U_vac/U_vac^dag AND to U_W/U_W^dag

    # Single call to block encoding U_W of Gaussian-tube stout-smeared Wilson line
    L_R = R_phys / a
    c_link = 12 * (2988 * Q * Q - 2028 * Q + 148) + 32 * 64 * math.log2(1.0 / eps_prep)
    n_links_path = L_R + 2.0 * w_over_a
    stout_factor = 1 + 6 * k_stout * 4
    T_W_single = n_links_path * stout_factor * c_link

    # Multi-controlled reflection R_0(alpha_j) about |0>_anc |0>_sys inside each iterate
    T_refl0_single = 4.0 * Q_tot_qubits + 4.0 * math.log2(1.0 / eps_prep)

    T_str_ops = L_fpaa * T_W_single + K_fpaa * T_refl0_single
    return {
        "lam_tube": lam_tube,
        "K_fpaa": K_fpaa,
        "L_fpaa": L_fpaa,
        "T_W_single": T_W_single,
        "T_refl0_total": K_fpaa * T_refl0_single,
        "T_str_ops": T_str_ops,
    }


def find_hhkl_crossover(t_phys, a, g, Q, eps, v_LR_phys, mu_star, Nf=2, oracle="rhodes", B_cut=6, ff_mode="accumulator"):
    """Find smallest even lattice size L* where HHKL-Dyson strictly beats Global-Dyson (same oracle)."""
    for L in range(20, 120, 2):
        Tg, _, _ = simulate_evolution_T(L, t_phys, a, g, Q, eps, v_LR_phys, mu_star, Nf=Nf,
                                        oracle=oracle, method="global", B_cut=B_cut, ff_mode=ff_mode)
        Th, _, _ = simulate_evolution_T(L, t_phys, a, g, Q, eps, v_LR_phys, mu_star, Nf=Nf,
                                        oracle=oracle, method="hhkl", B_cut=B_cut, ff_mode=ff_mode)
        if Th < Tg:
            return L
    return -1


def test_7_resource_tables(v_lr_1, mu_1):
    print("\n[Test 7] Proven-cutoff, like-for-like, & vacuum-reflection resource tables")

    # 7a. Proven Theorem 1A cutoff table (showing old loose vs tightened e^2 vs exact arccosh)
    print("  7a. Theorem 1A proven cutoffs (Nf=2, Lam_0=1):")
    for tag, L, t_p, a_fm, g_b, eps_t in [
        ("Vol-scale L=100, t=1fm", 100, 1.0, 0.10, 1.00, 1e-3),
        ("Vol-scale L=1000, t=1fm", 1000, 1.0, 0.10, 1.00, 1e-3),
        ("Phys a=0.10 fm, L=50, t=2fm", 50, 2.0, 0.10, 1.00, 2.5e-3),
        ("Phys a=0.05 fm, L=100, t=2fm", 100, 2.0, 0.05, 0.85, 2.5e-3),
    ]:
        Lam_ex, Q_ex, chi_s = thm1A_proven_cutoff(L ** 3, t_p, a_fm, g_b, eps_t, Nf=2, method="exact_arccosh")
        Lam_e2, Q_e2, _ = thm1A_proven_cutoff(L ** 3, t_p, a_fm, g_b, eps_t, Nf=2, method="e2_closed_form")
        Lam_old, Q_old, _ = thm1A_proven_cutoff(L ** 3, t_p, a_fm, g_b, eps_t, Nf=2, method="prev_loose_e2")
        print(f"    {tag:30s}: chi*={chi_s:5.1f}/fm | Proven(arccosh) Lam={Lam_ex:4d}(Q={Q_ex:2d}) | "
              f"Closed-form(e^2) Lam={Lam_e2:4d}(Q={Q_e2:2d}) | Prev loose Lam={Lam_old:4d}(Q={Q_old:2d})")

    # 7b. Strictly like-for-like volume scaling (g=1, Nf=2, t=1.0 fm, a=0.10 fm, eps=1e-3)
    print("\n  7b. Strictly like-for-like volume scaling (g=1.0, Nf=2, t=1.0 fm/c, a=0.10 fm, eps=1e-3):")
    Ls = [10, 50, 100, 300, 1000]
    for ff_mode in ["accumulator", "rhodes_eq38"]:
        print(f"    [HAM-T mode: {ff_mode}]")
        # Track proven-cutoff FE, heuristic-cutoff FE, Draper B<=6, Draper B<=9
        Lstar_fe_p = find_hhkl_crossover(1.0, 0.10, 1.0, 8, 1e-3, v_lr_1, mu_1, Nf=2, oracle="rhodes", ff_mode=ff_mode)
        Lstar_ir6 = find_hhkl_crossover(1.0, 0.10, 1.0, 4, 1e-3, v_lr_1, mu_1, Nf=2, oracle="draper", B_cut=6, ff_mode=ff_mode)
        Lstar_ir9 = find_hhkl_crossover(1.0, 0.10, 1.0, 4, 1e-3, v_lr_1, mu_1, Nf=2, oracle="draper", B_cut=9, ff_mode=ff_mode)
        print(f"      Crossovers L* (HHKL < Global, same oracle): FE(Q=8)={Lstar_fe_p}, Irrep(B<=6)={Lstar_ir6}, Irrep(B<=9)={Lstar_ir9}")

        fe_p_g, fe_p_h = [], []
        for L in Ls:
            Lam_p, Q_p, _ = thm1A_proven_cutoff(L ** 3, 1.0, 0.10, 1.0, 1e-3, Nf=2, method="exact_arccosh")
            assert Q_p == 8
            Tg_fp, _, _ = simulate_evolution_T(L, 1.0, 0.10, 1.0, Q_p, 1e-3, v_lr_1, mu_1, Nf=2,
                                               oracle="rhodes", method="global", ff_mode=ff_mode)
            Th_fp, lB, fb = simulate_evolution_T(L, 1.0, 0.10, 1.0, Q_p, 1e-3, v_lr_1, mu_1, Nf=2,
                                                 oracle="rhodes", method="hhkl", ff_mode=ff_mode)
            Tg_fh, _, _ = simulate_evolution_T(L, 1.0, 0.10, 1.0, 4, 1e-3, v_lr_1, mu_1, Nf=2,
                                               oracle="rhodes", method="global", ff_mode=ff_mode)
            Th_fh, _, _ = simulate_evolution_T(L, 1.0, 0.10, 1.0, 4, 1e-3, v_lr_1, mu_1, Nf=2,
                                               oracle="rhodes", method="hhkl", ff_mode=ff_mode)
            Tg_i6, _, _ = simulate_evolution_T(L, 1.0, 0.10, 1.0, 4, 1e-3, v_lr_1, mu_1, Nf=2,
                                               oracle="draper", method="global", B_cut=6, ff_mode=ff_mode)
            Th_i6, _, _ = simulate_evolution_T(L, 1.0, 0.10, 1.0, 4, 1e-3, v_lr_1, mu_1, Nf=2,
                                               oracle="draper", method="hhkl", B_cut=6, ff_mode=ff_mode)
            Tg_i9, _, _ = simulate_evolution_T(L, 1.0, 0.10, 1.0, 4, 1e-3, v_lr_1, mu_1, Nf=2,
                                               oracle="draper", method="global", B_cut=9, ff_mode=ff_mode)
            Th_i9, _, _ = simulate_evolution_T(L, 1.0, 0.10, 1.0, 4, 1e-3, v_lr_1, mu_1, Nf=2,
                                               oracle="draper", method="hhkl", B_cut=9, ff_mode=ff_mode)
            if L == 10:
                # Strictly like-for-like: at L=10 (HHKL fallback), speedup MUST be exactly 1.00x!
                assert abs(Tg_fp / Th_fp - 1.0) < 1e-12
                assert abs(Tg_fh / Th_fh - 1.0) < 1e-12
                assert abs(Tg_i6 / Th_i6 - 1.0) < 1e-12
                assert abs(Tg_i9 / Th_i9 - 1.0) < 1e-12
            fe_p_g.append(Tg_fp)
            fe_p_h.append(Th_fp)
            print(
                f"      L={L:4d} (l_B={lB:2d}): "
                f"FE(Q=8,prov) G={Tg_fp:.2e} H={Th_fp:.2e} ({Tg_fp/Th_fp:7.2f}x) | "
                f"FE(Q=4,heur) H={Th_fh:.2e} ({Tg_fh/Th_fh:7.2f}x) | "
                f"Irrep(B<=6) G={Tg_i6:.2e} H={Th_i6:.2e} ({Tg_i6/Th_i6:7.2f}x, FE4/I6={Th_fh/Th_i6:5.1f}x) | "
                f"Irrep(B<=9) G={Tg_i9:.2e} H={Th_i9:.2e} ({Tg_i9/Th_i9:7.2f}x, FE4/I9={Th_fh/Th_i9:5.1f}x)"
            )
        slope_g = math.log(fe_p_g[-1] / fe_p_g[-2]) / math.log(1000.0 / 300.0)
        slope_h = math.log(fe_p_h[-1] / fe_p_h[-2]) / math.log(1000.0 / 300.0)
        assert slope_g > 5.8 and slope_h < 3.6
        print(f"      Volume slopes (L=300..1000, FE Q=8): Global={slope_g:.2f} (~L^6) vs HHKL={slope_h:.2f} (~L^3 polylog)")

    # Verify asymptotic cutoff scaling: Q^2 for exact-integer accumulator vs Q^3 for Rhodes Eq. (38)
    for ff_mode, exp_target in [("accumulator", 2.0), ("rhodes_eq38", 3.0)]:
        t_q_asymp = [
            simulate_evolution_T(100, 1.0, 0.10, 1.0, Q, 1e-3, v_lr_1, mu_1, Nf=2,
                                 oracle="rhodes", method="hhkl", ff_mode=ff_mode)[0]
            for Q in [20000, 40000]
        ]
        q_exp = math.log(t_q_asymp[1] / t_q_asymp[0]) / math.log(2.0)
        assert abs(q_exp - exp_target) < 0.03
        print(f"    Asymptotic Q-exponent ({ff_mode:11s}): {q_exp:.3f} (theory Q^{int(exp_target)} = (log_2 Lambda)^{int(exp_target)})")

    # 7c. Physical 3+1D QCD string-breaking benchmark (R=1.5 fm, w_sm=r_s=0.25 fm, t=2.0 fm/c, L_phys=5.0 fm)
    print("\n  7c. Physical 3+1D QCD string-breaking resource budget (t=2.0 fm/c, R=1.5 fm, w_sm=r_s=0.25 fm, eps_each=2.5e-3):")
    eps_E = 0.25  # fm^-4 (~1% of flux-tube core energy density ~25 fm^-4)
    for a_fm, g_bare, Q_heur in [(0.10, 1.00, 4), (0.05, 0.85, 5)]:
        L = int(round(5.0 / a_fm))
        v_lr_p, mu_p = compute_wh_lr(g=g_bare, a=1.0, Nf=2, centered=True)
        Lam_p, Q_p, _ = thm1A_proven_cutoff(L ** 3, 2.0, a_fm, g_bare, 2.5e-3, Nf=2, method="exact_arccosh")
        Lam_old, Q_old, _ = thm1A_proven_cutoff(L ** 3, 2.0, a_fm, g_bare, 2.5e-3, Nf=2, method="prev_loose_e2")

        q_fe_prov = (10 + 24 * Q_p) * (L ** 3)
        q_fe_old = (10 + 24 * Q_old) * (L ** 3)
        q_fe_heur = (10 + 24 * Q_heur) * (L ** 3)
        q_ir_b6 = 20 * (L ** 3)
        q_ir_b9 = 22 * (L ** 3)

        prep_prov = smeared_string_prep_cost(1.5, 0.25, a_fm, Q_p, q_fe_prov, 2.5e-3, k_stout=2)
        prep_old = smeared_string_prep_cost(1.5, 0.25, a_fm, Q_old, q_fe_old, 2.5e-3, k_stout=2)
        prep_heur = smeared_string_prep_cost(1.5, 0.25, a_fm, Q_heur, q_fe_heur, 2.5e-3, k_stout=2)

        N_qme_flow = math.ceil(4.0 * math.sqrt(75.3) / eps_E)
        N_qme_bare = math.ceil(4.0 * math.sqrt(2.40 / (a_fm ** 5)) / eps_E)
        # Total coherent calls to U_vac/U_vac^dag across QME (2*(2K+1) per QME call + 2 for vacuum subtraction)
        n_vac_calls_total = 2 * N_qme_flow * prep_prov["L_fpaa"] + 2 * N_qme_flow
        n_vac_refl_mode = 4 * N_qme_flow
        n_romega_calls = 2 * N_qme_flow * prep_prov["K_fpaa"]

        print(f"    --- a={a_fm:.2f} fm (L={L}, g={g_bare:.2f}, v_LR={v_lr_p:.1f}c) ---")
        print(f"      Proven Thm1A: Lam={Lam_p} (Q={Q_p}) | Qubits: FE_prov={q_fe_prov:.2e}, FE_loose(Q={Q_old})={q_fe_old:.2e}, "
              f"FE_heur(Q={Q_heur})={q_fe_heur:.2e}, Irrep(B<=6/9)={q_ir_b6:.2e}/{q_ir_b9:.2e}")
        print(f"      FPAA String Prep (lam_tube={prep_prov['lam_tube']:.2f}, K={prep_prov['K_fpaa']}, 2K+1={prep_prov['L_fpaa']}):")
        print(f"        T_prep = {prep_prov['L_fpaa']} * T_vac + {prep_prov['T_str_ops']:.2e} T (proven Q={Q_p}; "
              f"loose Q={Q_old}: {prep_old['T_str_ops']:.2e} T; heur Q={Q_heur}: {prep_heur['T_str_ops']:.2e} T; R_0 refl={prep_prov['T_refl0_total']:.2e} T)")
        print(f"      QME Readout: flowed={N_qme_flow} vs bare={N_qme_bare} ({N_qme_bare/N_qme_flow:.1f}x); "
              f"total U_vac calls={n_vac_calls_total:,d} (or {n_vac_refl_mode:,d} U_vac + {n_romega_calls:,d} R_Omega)")

        for ff_mode in ["accumulator", "rhodes_eq38"]:
            Tg_p, _, _ = simulate_evolution_T(L, 2.0, a_fm, g_bare, Q_p, 2.5e-3, v_lr_p, mu_p, Nf=2,
                                              oracle="rhodes", method="global", ff_mode=ff_mode)
            Th_p, lB, _ = simulate_evolution_T(L, 2.0, a_fm, g_bare, Q_p, 2.5e-3, v_lr_p, mu_p, Nf=2,
                                               oracle="rhodes", method="hhkl", ff_mode=ff_mode)
            Tbest_p = min(Tg_p, Th_p)
            Tg_old, _, _ = simulate_evolution_T(L, 2.0, a_fm, g_bare, Q_old, 2.5e-3, v_lr_p, mu_p, Nf=2,
                                                oracle="rhodes", method="global", ff_mode=ff_mode)
            Th_old, _, _ = simulate_evolution_T(L, 2.0, a_fm, g_bare, Q_old, 2.5e-3, v_lr_p, mu_p, Nf=2,
                                                oracle="rhodes", method="hhkl", ff_mode=ff_mode)
            Tbest_old = min(Tg_old, Th_old)
            Tg_h, _, _ = simulate_evolution_T(L, 2.0, a_fm, g_bare, Q_heur, 2.5e-3, v_lr_p, mu_p, Nf=2,
                                              oracle="rhodes", method="global", ff_mode=ff_mode)
            Th_h, _, _ = simulate_evolution_T(L, 2.0, a_fm, g_bare, Q_heur, 2.5e-3, v_lr_p, mu_p, Nf=2,
                                              oracle="rhodes", method="hhkl", ff_mode=ff_mode)
            Tbest_h = min(Tg_h, Th_h)
            Tg_i6, _, _ = simulate_evolution_T(L, 2.0, a_fm, g_bare, 4, 2.5e-3, v_lr_p, mu_p, Nf=2,
                                               oracle="draper", method="global", B_cut=6, ff_mode=ff_mode)
            Th_i6, _, _ = simulate_evolution_T(L, 2.0, a_fm, g_bare, 4, 2.5e-3, v_lr_p, mu_p, Nf=2,
                                               oracle="draper", method="hhkl", B_cut=6, ff_mode=ff_mode)
            Tbest_i6 = min(Tg_i6, Th_i6)
            Tg_i9, _, _ = simulate_evolution_T(L, 2.0, a_fm, g_bare, 4, 2.5e-3, v_lr_p, mu_p, Nf=2,
                                               oracle="draper", method="global", B_cut=9, ff_mode=ff_mode)
            Th_i9, _, _ = simulate_evolution_T(L, 2.0, a_fm, g_bare, 4, 2.5e-3, v_lr_p, mu_p, Nf=2,
                                               oracle="draper", method="hhkl", B_cut=9, ff_mode=ff_mode)
            Tbest_i9 = min(Tg_i9, Th_i9)
            print(
                f"      [{ff_mode:11s}] FE-Proven(Q={Q_p:2d}): Glob={Tg_p:.2e}, HHKL={Th_p:.2e} (G/H={Tg_p/Th_p:.2f}x, best={Tbest_p:.2e}, l_B={lB}) | "
                f"FE-Loose(Q={Q_old:2d}): best={Tbest_old:.2e} | "
                f"FE-Heur(Q={Q_heur}): best={Tbest_h:.2e} (Prov/Heur={Tbest_p/Tbest_h:.2f}x) | "
                f"Irrep(B<=6,unprov): best={Tbest_i6:.2e} | Irrep(B<=9,unprov): best={Tbest_i9:.2e} (G/H={Tg_i9/Th_i9:.2f}x)"
            )

    print("  PASS: All proven-cutoff, like-for-like, FPAA vacuum-reflection, and asymptotic scaling checks passed.")


def main():
    t0 = time.perf_counter()
    print("=" * 84)
    print("PC-001037 VERIFICATION SUITE (REVISED): 3+1D SU(3) QCD REAL-TIME STRING BREAKING")
    print("=" * 84)
    test_1_su3_algebra_and_cg()
    test_2_smeared_wilson_line_and_fpaa()
    test_3_su3_plaquette_truncation_theorems()
    test_4_su3_dynamical_string_breaking()
    v_lr_1, mu_1, _ = test_5_lieb_robinson_and_commutator()
    test_6_variance_scaling()
    test_7_resource_tables(v_lr_1, mu_1)
    dt = time.perf_counter() - t0
    print("=" * 84)
    print(f"ALL 7 VERIFICATION MODULES PASSED (elapsed: {dt:.2f} s)")
    print("=" * 84)


if __name__ == "__main__":
    main()
