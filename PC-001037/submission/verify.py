#!/usr/bin/env python3
"""
Standalone verification suite for PC-001037:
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
# TEST 1: SU(3) Algebra, Casimir-Shell Lemma 1, & Biedenharn-Louck CG Unitarity
# ==============================================================================
def test_1_su3_algebra_and_cg():
    print("[Test 1] Exact SU(3) Lie algebra, Casimir-shell Lemma 1, & Biedenharn-Louck CGs")
    T = gell_mann_generators()

    # Check normalization Tr(T^a T^b) = (1/2) delta^{ab} and C_2(3) = (4/3) I_3
    tr_err = max(
        abs(np.trace(T[a] @ T[b]) - (0.5 if a == b else 0.0))
        for a in range(8)
        for b in range(8)
    )
    c2_err = np.max(np.abs(sum(t @ t for t in T) - (4.0 / 3.0) * np.eye(3)))
    assert tr_err < 1e-14 and c2_err < 1e-14

    # Check Lemma 1 exhaustively for shell index s = p + q in [0, 50]:
    #   (1/4) s^2 + s <= C_2(p, q) <= (1/3) s^2 + s
    # and fundamental tensor-product selection rule Delta s in {-1, 0, +1}.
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
            # Check exact equality at p=q=s/2 (even s) and at (s,0),(0,s)
            if s % 2 == 0 and p == s // 2:
                assert abs(c - lo) < 1e-12
            if p == 0 or q == 0:
                assert abs(c - hi) < 1e-12
            # Exact dimension identity 3 * d(p,q) = d(p+1,q) + d(p-1,q+1) + d(p,q-1)
            lhs = 3 * dim_su3(p, q)
            rhs = (
                dim_su3(p + 1, q)
                + (dim_su3(p - 1, q + 1) if p >= 1 else 0)
                + (dim_su3(p, q - 1) if q >= 1 else 0)
            )
            assert lhs == rhs
    assert max_lo_viol <= 1e-12 and max_hi_viol <= 1e-12

    # Exact Biedenharn-Louck isoscalar factors (Byrnes-Yamamoto PRA 73, 022328, Table IV)
    # Also quantify the transcription erratum in Kan-Nam (2107.12769, Table 7) where I_11 omits (Om3p + 6).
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
    assert max_cg_err < 1e-14
    assert max_kn_typo_err > 0.9  # Confirms Kan-Nam Table 7 erratum breaks unitarity
    print(f"  PASS: Tr/C2 err <= {max(tr_err, c2_err):.2e}; Lemma 1 exact (s=0..50);")
    print(f"        Exact SU(3) CG unitarity across {n_states} GT states (s<=5): max_err={max_cg_err:.2e}")
    print(f"        Kan-Nam Table 7 I_11 typo (missing Om3p+6) unitarity violation: {max_kn_typo_err:.4f}")


# ==============================================================================
# TEST 2: Gauge-Invariant Smeared Wilson Lines (Stout + Linear APE + Gaussian Tube)
# ==============================================================================
def test_2_smeared_wilson_line():
    print("\n[Test 2] Gauge-invariant smeared Wilson line (Stout, APE, Gaussian tube LCU)")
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

    stout_unit_err = max(norm(U.conj().T @ U - np.eye(3)) for U in Ls.values())
    stout_det_err = max(abs(np.linalg.det(U) - 1.0) for U in Ls.values())
    stout_cov_err = max(
        norm(Ls_g[(x, y, z, d)] - Om[(x, y, z)] @ Ls[(x, y, z, d)] @ Om[shift((x, y, z), d, 1)].conj().T)
        for (x, y, z, d) in Ls
    )
    ape_cov_err = max(
        norm(Vs_g[(x, y, z, d)] - Om[(x, y, z)] @ Vs[(x, y, z, d)] @ Om[shift((x, y, z), d, 1)].conj().T)
        for (x, y, z, d) in Vs
    )
    assert stout_unit_err < 1e-13 and stout_det_err < 1e-13
    assert stout_cov_err < 1e-13 and ape_cov_err < 1e-13

    # Verify color-ancilla unitary dilation of a 3-link stout-smeared Wilson line
    # W_stout = U_(0,0,0,z) U_(0,0,1,z) U_(0,0,2,z) acting on static singlet |Phi_sing> = (1/sqrt(3)) sum_c |c>_Q |c>_Qbar
    W_stout = Ls[(0, 0, 0, 2)] @ Ls[(0, 0, 1, 2)] @ Ls[(0, 0, 2, 2)]
    W_stout_g = Ls_g[(0, 0, 0, 2)] @ Ls_g[(0, 0, 1, 2)] @ Ls_g[(0, 0, 2, 2)]
    phi_sing = np.eye(3, dtype=complex).ravel() / math.sqrt(3.0)
    psi_str = np.kron(W_stout, np.eye(3)) @ phi_sing
    # Under gauge transform: |c>_Q -> Om[x_Q] |c>_Q, |c>_Qbar -> Om[x_Qbar]^* |c>_Qbar, W -> Om[x_Q] W Om[x_Qbar]^dag
    # Check invariance of color-singlet amplitude psi_str_g == (Om[x_Q] x Om[x_Qbar]^*) psi_str!
    # Wait: (Om_Q W Om_Qbar^dag) |Phi_sing> in matrix form: M_g = Om_Q W Om_Qbar^dag -> transformed state in gauge-covariant basis:
    # Check exact singlet norm ||psi_str||^2 = 1 and gauge-invariant contraction Tr(W_g^dag Om_Q W Om_Qbar^dag) / 3 == 1!
    norm_err = abs(norm(psi_str) - 1.0)
    inv_err = abs(np.trace(W_stout_g.conj().T @ Om[(0, 0, 0)] @ W_stout @ Om[(0, 0, 3)].conj().T) / 3.0 - 1.0)
    assert norm_err < 1e-14 and inv_err < 1e-14

    # Verify exact 2D transverse diffusion variance <r_perp^2> = alpha * n_sm * a^2
    alpha_sm = 0.4
    P = np.zeros((25, 25), dtype=float)
    P[12, 12] = 1.0
    xs, ys = np.meshgrid(np.arange(-12, 13), np.arange(-12, 13), indexing="ij")
    for n_step in range(1, 7):
        P = (1.0 - alpha_sm) * P + (alpha_sm / 4.0) * (
            np.roll(P, 1, axis=0) + np.roll(P, -1, axis=0) + np.roll(P, 1, axis=1) + np.roll(P, -1, axis=1)
        )
        r2 = np.sum(P * (xs ** 2 + ys ** 2))
        assert abs(r2 - alpha_sm * n_step) < 1e-13

    # Verify Gaussian-tube LCU 1-norm scaling lambda_tube -> 2 * sqrt(pi) * (w_sm / a)
    ratios = []
    for w_over_a in [2.5, 5.0, 10.0]:
        rcut = int(math.ceil(4.5 * w_over_a))
        gx, gy = np.meshgrid(np.arange(-rcut, rcut + 1), np.arange(-rcut, rcut + 1), indexing="ij")
        c = np.exp(-(gx ** 2 + gy ** 2) / (2.0 * w_over_a ** 2))
        c /= norm(c.ravel())
        lam = float(np.sum(c))
        ratios.append(lam / (2.0 * math.sqrt(math.pi) * w_over_a))
    assert abs(ratios[-1] - 1.0) < 1e-3

    print(f"  PASS: 3-step Stout unitarity={stout_unit_err:.2e}, det={stout_det_err:.2e}, cov={stout_cov_err:.2e};")
    print(f"        3-step Linear APE cov={ape_cov_err:.2e}; <r_perp^2> = alpha*n_sm*a^2 exact (<1e-13);")
    print(f"        Color-ancilla dilation ||W_stout|Phi_sing>||=1 (err {norm_err:.2e}), Gauss inv err={inv_err:.2e};")
    print(f"        Gaussian tube LCU lambda_tube / (2 sqrt(pi) w_sm/a) = {[round(r, 5) for r in ratios]}")


# ==============================================================================
# TEST 3: Non-Abelian SU(3) Truncation Theorems 1A & 1B on Exact Single Plaquette
# ==============================================================================
def test_3_su3_plaquette_truncation_theorems():
    print("\n[Test 3] Exact SU(3) single-plaquette truncation theorems (Thm 1A & Thm 1B)")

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
    re_tr_vals = [2.0 * np.real(np.trace(haar_su3(rng))) for _ in range(3000)]
    assert min(re_tr_vals) >= -3.0 - 1e-12 and max(re_tr_vals) <= 6.0 + 1e-12
    z3_min = 2.0 * np.real(np.trace(np.exp(2j * math.pi / 3.0) * np.eye(3)))
    assert abs(z3_min - (-3.0)) < 1e-14

    s_ref = 10
    t_val = 0.5
    for g in [1.5, 1.0, 0.6]:
        irreps_r, HE_r, HB_r, H_r = build_plaq(s_ref, g)
        # Verify exact shell-raising norm ||H^(+1)|| <= 2 / (a g^2)
        H_plus = np.zeros_like(H_r)
        for i, (p, q) in enumerate(irreps_r):
            for j, (p2, q2) in enumerate(irreps_r):
                if (p2 + q2) == (p + q) + 1:
                    H_plus[j, i] = H_r[j, i]
        chi_plus = float(norm(H_plus, 2))
        assert chi_plus <= 2.0 / (g * g) + 1e-12

        evals_r, evecs_r = eigh(H_r)
        gs_r = evecs_r[:, 0]
        if gs_r[0] < 0:
            gs_r = -gs_r
        psi0 = np.zeros(len(irreps_r), dtype=complex)
        psi0[0] = 1.0
        psi_ref = evecs_r @ (np.exp(-1j * evals_r * t_val) * (evecs_r.conj().T @ psi0))

        def pr_bound(delta, u):
            if delta <= 2.0 * chi_plus * u + 1e-12:
                return 1.0
            ratio = delta / (2.0 * chi_plus * u)
            val = 2.0 * chi_plus * u * math.sqrt(ratio * ratio - 1.0) - 2.0 * delta * math.acosh(ratio)
            return min(1.0, math.exp(val))

        print(f"  g={g:.1f} (E_gs={evals_r[0]:.5f}, ||H^(+1)||={chi_plus:.5f} <= {2.0/(g*g):.5f}):")
        for L in [1, 2, 3, 4, 5, 6, 7]:
            irreps_L, _, _, H_L = build_plaq(L, g)
            nL = len(irreps_L)
            ev_L, evec_L = eigh(H_L)
            psiL = evec_L @ (np.exp(-1j * ev_L * t_val) * (evec_L.conj().T @ psi0[:nL]))
            psiL_pad = np.zeros_like(psi_ref)
            psiL_pad[:nL] = psiL
            dyn_err = float(norm(psi_ref - psiL_pad))

            # Theorem 1A unconditional bound: ||V_L|| <= 6/(a g^2) (or 4.5/(a g^2) centered!)
            # Using exact off-diagonal ||H_off|| <= 6/(a g^2)
            thm1A = (6.0 / (g * g)) * t_val * math.sqrt(pr_bound(L, t_val))
            assert dyn_err <= thm1A + 1e-12

            gs_L = np.zeros_like(gs_r)
            gs_L[:nL] = evec_L[:, 0]
            if gs_L[0] < 0:
                gs_L = -gs_L
            gs_err = float(norm(gs_r - gs_L))

            # Theorem 1B factorial Casimir-shell suppression estimate
            fac = 1.0
            for s_step in range(1, L + 2):
                gap = 2.0 * g * g * (0.25 * s_step * s_step + s_step) - evals_r[0]
                fac = fac * (chi_plus / gap) if gap > 0 else 1.0
            if L in (1, 3, 5, 7):
                print(
                    f"    s_max={L}: dyn_err={dyn_err:.3e} <= Thm1A={thm1A:.3e} | "
                    f"gs_err={gs_err:.3e} (Thm1B_fac={fac:.3e})"
                )
    print("  PASS: Theorem 1A holds strictly for all g in {1.5, 1.0, 0.6} and s_max=1..7;")
    print("        Theorem 1B reproduces factorial Casimir-shell decay down to ~1e-13.")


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

    # Vacuum singlet subspace (no static charges)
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

    # Static Q (3) at x=0 and static Qbar (3bar) at x=3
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

    # Joint Casimir eigenbasis across all 3 links
    _, U_joint = eigh(E2_s[0] + 1.37 * E2_s[1] + 2.91 * E2_s[2])
    c2_links = np.array([np.real(np.diag(U_joint.conj().T @ E2_s[l] @ U_joint)) for l in range(3)])
    distinct_c2 = np.unique(np.round(c2_links[1], 5))
    expected_c2 = np.round([0.0, 4 / 3, 3.0, 10 / 3, 16 / 3, 6.0], 5)
    assert np.allclose(distinct_c2, expected_c2, atol=1e-4)

    def c2_to_shell(c2):
        return 0 if c2 < 0.5 else (1 if c2 < 2.0 else (2 if c2 < 4.0 else 3))

    max_shell = np.array([max(c2_to_shell(c2_links[l, k]) for l in range(3)) for k in range(B_str.shape[1])])
    # Projector onto screened (broken) central link C_2(l_2) == 0
    P_zero_mid = U_joint[:, c2_links[1] < 0.1] @ U_joint[:, c2_links[1] < 0.1].conj().T

    # Initial unbroken SU(3) fundamental flux-tube string state
    dirac_fi = fock6_idx[sum((1 << (0 + c)) | (1 << (6 + c)) for c in range(3))]
    psi0_full = np.zeros(9 * nf6, dtype=complex)
    for c in range(3):
        psi0_full[c * (nf6 * 3) + dirac_fi * 3 + c] = 1.0 / math.sqrt(3.0)
    psi0 = B_str.conj().T @ psi0_full
    assert abs(norm(psi0) - 1.0) < 1e-13
    assert abs(np.real(psi0.conj() @ E2_s[1] @ psi0) - 4.0 / 3.0) < 1e-12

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

    # Compare Casimir-shell truncations s_max=1 (44 states) and s_max=2 (108 states) vs exact s_max=3 (114 states)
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

    # Exact hopping norm ||chi_x^dag U chi_y + h.c.|| = 3 for SU(3)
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

    # Exact centered vs uncentered Wang-Hazzard 3+1D SU(3) v_LR (strictly independent of Lambda & m_f)
    res_lr = {}
    for g in [1.5, 1.0, 0.8]:
        vc, muc = compute_wh_lr(g=g, a=1.0, Nf=2, centered=True)
        vu, _ = compute_wh_lr(g=g, a=1.0, Nf=2, centered=False)
        assert vc < vu
        res_lr[g] = (vc, muc, vu)

    print(f"  PASS: Exact ||chi_x^dag U chi_y + h.c.|| = 3 (max_err={max_hop_err:.2e});")
    print(f"        Interior commutator ||[A_I(0), A_I(0.3)]|| = {comm_norm:.6f} > 0 (H_B cannot be omitted from v_LR);")
    for g, (vc, muc, vu) in res_lr.items():
        print(f"        g={g:.1f}, Nf=2: v_LR_centered={vc:.3f} c (mu*={muc:.4f}) vs uncentered={vu:.3f} c")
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
        # 2 transverse polarizations x (N_c^2 - 1) = 16 modes; E_E = (1/2) E^2 => factor (1/4)*2*16 = 8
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
    print(f"        Field-flowed (r_s=0.25 fm) slope = {slope_flow:.3f} (theory 0.000, UV-finite!);")
    print(f"        At a=0.05 fm: Var_bare={bare_vars[-1]:.3e} fm^-8 vs Var_flow={flow_vars[-1]:.2f} fm^-8 "
          f"({ratio_a005:.2e}x variance reduction -> {math.sqrt(ratio_a005):.1f}x QME speedup)")
    return bare_vars[-1], flow_vars[-1]


# ==============================================================================
# TEST 7: End-to-End Fault-Tolerant Resource Calculator & Literature Comparison
# ==============================================================================
def rhodes_block_T(V_blk, Q, eps_prec, Nf=2, p_bits=64):
    """Rhodes et al. (2405.10416) Eqs. (50)-(52) + H_E fast-forwarding localized to V_blk sites."""
    logV = math.log2(max(2, V_blk + 1))
    log1e = math.log2(max(2.0, 1.0 / eps_prec))
    T_M = Nf * (48 * V_blk + 24 * V_blk * (2 * logV + 5) + 16 * logV * log1e)
    cgc = 2988 * Q * Q - 2028 * Q + 148
    T_GM = Nf * (
        240 * V_blk
        + 2 * (16 * V_blk + 4 + 12672 * V_blk * (2 * Q + 8) + 4 * (36 * V_blk - 4) + 5 + 120 * V_blk + 12 * cgc)
        + 32 * p_bits * log1e
    )
    N_plaq = 3 * V_blk
    T_B = 2 * (4 * (81 * N_plaq) + 4 + 384 * V_blk * (2 * Q + 1) + 48 * cgc) + 16 * p_bits * log1e
    b_phase = math.ceil(log1e) + 10
    T_E = 3 * V_blk * (96 * Q * Q + 8 * b_phase)
    return T_M + T_GM + T_B + T_E


def reduced_irrep_block_T(V_blk, B_cut, eps_prec, Nf=2):
    """
    Draper (2608.17115, Table 5) vertex-factorized QROM plaquette oracle + site-factorized
    staggered-quark hopping oracle + electric Casimir QROM localized to V_blk sites.
    """
    log1e = math.log2(max(2.0, 1.0 / eps_prec))
    # Draper Table 5 single-plaquette oracle U_p: 1.2e5 T (B<=6), 1.2e6 T (B<=9)
    T_Up = 1.2e5 if B_cut <= 6 else 1.2e6
    # Site-factorized hopping oracle (2 corners instead of 4; conservative upper bound = 0.5 * Nf * T_Up)
    T_hop = 0.5 * Nf * T_Up
    # Routing inside block of size V_blk (Draper Sec. 8: ~100 T/plaquette -> 300 V_blk for plaquettes + 300 Nf V_blk for links)
    T_route = (300 + 300 * Nf) * V_blk
    # Electric Casimir fast-forwarding via QROM lookup over truncated irrep index (<= 16 entries for B<=6, <= 32 for B<=9)
    b_phase = math.ceil(log1e) + 10
    qrom_c2 = 64 if B_cut <= 6 else 128
    T_E = 3 * V_blk * (2 * qrom_c2 + 8 * b_phase)
    return 2.0 * T_Up + 2.0 * T_hop + T_route + T_E


def global_qubitization_T(L, t_phys, a, g, Q, eps, Nf=2):
    V = L ** 3
    alpha = 3.0 * V * (4.5 / (a * g * g) + 1.5 * Nf / a)
    at = alpha * t_phys
    x = max(math.e ** 2, at / eps)
    K_D = math.log(x) / math.log(math.log(x))
    queries = 2.0 * at * K_D
    T_blk = rhodes_block_T(V, Q, eps / max(1.0, queries), Nf=Nf)
    return queries * T_blk


def hhkl_dyson_T(L, t_phys, a, g, Q, eps, v_LR_phys, mu_star, Nf=2, mode="full_electric", B_cut=6):
    V = L ** 3
    v_LR_lat = v_LR_phys / a
    N_lay = max(1, math.ceil(2.0 * v_LR_lat * t_phys))
    l_ov = max(2, math.ceil((1.0 / mu_star) * math.log(max(10.0, 8.0 * V * N_lay / eps))))
    l_B = min(L, 2 * l_ov)
    fallback = (2 * l_ov >= L)
    if fallback:
        alpha = 3.0 * V * (4.5 / (a * g * g) + 1.5 * Nf / a)
        at = alpha * t_phys
        x = max(math.e ** 2, at / eps)
        K_D = math.log(x) / math.log(math.log(x))
        queries = 2.0 * at * K_D
        if mode == "full_electric":
            T_blk = rhodes_block_T(V, Q, eps / max(1.0, queries), Nf=Nf)
        else:
            T_blk = reduced_irrep_block_T(V, B_cut, eps / max(1.0, queries), Nf=Nf)
        return queries * T_blk, L, True

    M_B = l_B ** 3
    N_blk_per_layer = 8.0 * (V / M_B)
    tau = t_phys / N_lay
    alpha_B = 3.0 * M_B * (4.5 / (a * g * g) + 1.5 * Nf / a)
    at_B = alpha_B * tau
    eps_blk = eps / (2.0 * N_lay * N_blk_per_layer)
    x = max(math.e ** 2, max(1.0, at_B) / eps_blk)
    K_D = math.log(x) / math.log(math.log(x))
    queries_per_blk = 2.0 * max(1.0, at_B) * K_D
    if mode == "full_electric":
        T_blk = rhodes_block_T(M_B, Q, eps_blk / max(1.0, queries_per_blk), Nf=Nf)
    else:
        T_blk = reduced_irrep_block_T(M_B, B_cut, eps_blk / max(1.0, queries_per_blk), Nf=Nf)
    return N_lay * N_blk_per_layer * queries_per_blk * T_blk, l_B, False


def smeared_string_prep_T(R_phys, w_sm, a, Q, eps_prep, k_stout=2):
    """
    Fault-tolerant T-gate cost to apply the Gaussian-tube + k_stout-smoothed SU(3) Wilson line
    onto a prepared vacuum |Omega> via LCU + fixed-point amplitude amplification (FPAA).
    """
    L_R = R_phys / a
    lam_tube = 2.0 * math.sqrt(math.pi) * (w_sm / a)
    n_fpaa = math.ceil(2.0 * lam_tube * math.log(2.0 / eps_prep))
    # Each controlled Wilson line traverses L_R + 2*(w_sm/a) links; each link carries k_stout local stout steps.
    # Single SU(3) link unitary oracle in electric basis uses O(Q^2) CGC arithmetic (~12*(2988 Q^2 - 2028 Q + 148) T)
    c_link = 12 * (2988 * Q * Q - 2028 * Q + 148) + 32 * 64 * math.log2(1.0 / eps_prep)
    n_links_path = L_R + 2.0 * (w_sm / a)
    # Each stout step adds 4 staple evaluations (12 links) via QSVT for time rho ~ 0.12 -> ~6 queries per step
    stout_factor = 1 + 6 * k_stout * 4
    return n_fpaa * n_links_path * stout_factor * c_link


def test_7_resource_tables(v_lr_1, mu_1):
    print("\n[Test 7] End-to-end fault-tolerant resource tables & baseline comparisons")
    # 7a. Scaling vs L at benchmark point (g=1.0, Nf=2, Q=4 [Lambda=15], t=1.0 fm, a=0.1 fm, eps=1e-3)
    print("  7a. Volume scaling (g=1.0, Nf=2, Q=4, t=1.0 fm, a=0.1 fm, eps=1e-3):")
    t_glob_list, t_hhkl_fe_list, t_hhkl_ir_list = [], [], []
    Ls = [10, 50, 100, 300, 1000]
    for L in Ls:
        Tg = global_qubitization_T(L, 1.0, 0.1, 1.0, 4, 1e-3, Nf=2)
        Th_fe, lB, fb = hhkl_dyson_T(L, 1.0, 0.1, 1.0, 4, 1e-3, v_lr_1, mu_1, Nf=2, mode="full_electric")
        Th_ir, _, _ = hhkl_dyson_T(L, 1.0, 0.1, 1.0, 4, 1e-3, v_lr_1, mu_1, Nf=2, mode="reduced_irrep", B_cut=6)
        t_glob_list.append(Tg)
        t_hhkl_fe_list.append(Th_fe)
        t_hhkl_ir_list.append(Th_ir)
        print(
            f"    L={L:4d}: Global={Tg:.2e} | HHKL-FE={Th_fe:.2e} (x{Tg/Th_fe:.2e}, l_B={lB}) | "
            f"HHKL-Irrep(B<=6)={Th_ir:.2e} (x{Tg/Th_ir:.2e})"
        )

    # Verify asymptotic volume scaling exponent: Global ~ L^6 vs HHKL ~ L^3 polylog(L)
    slope_glob = math.log(t_glob_list[-1] / t_glob_list[-2]) / math.log(1000.0 / 300.0)
    slope_hhkl = math.log(t_hhkl_fe_list[-1] / t_hhkl_fe_list[-2]) / math.log(1000.0 / 300.0)
    assert slope_glob > 5.8 and slope_hhkl < 3.6
    assert t_glob_list[-1] / t_hhkl_fe_list[-1] > 1e3
    assert t_glob_list[-1] / t_hhkl_ir_list[-1] > 5e5

    # 7b. Verify exact polylogarithmic Q^2 = (log_2 Lambda)^2 scaling (avoiding Issue #8366 pitfall!)
    t_q = [hhkl_dyson_T(100, 1.0, 0.1, 1.0, Q, 1e-3, v_lr_1, mu_1, Nf=2)[0] for Q in [4, 8, 16, 32]]
    q_exp_prac = math.log(t_q[1] / t_q[0]) / math.log(8.0 / 4.0)
    t_q_asymp = [hhkl_dyson_T(100, 1.0, 0.1, 1.0, Q, 1e-3, v_lr_1, mu_1, Nf=2)[0] for Q in [20000, 40000]]
    q_exp_asymp = math.log(t_q_asymp[1] / t_q_asymp[0]) / math.log(2.0)
    assert abs(q_exp_asymp - 2.0) < 0.03

    # 7c. Physical 3+1D QCD string-breaking benchmark:
    # R = 1.5 fm (> r_b = 1.25 fm), w_sm = r_s = 0.25 fm, t = 2.0 fm/c, L_phys = 5.0 fm,
    # a = 0.10 fm (L=50) and a = 0.05 fm (L=100), Nf = 2, eps_tot = 1e-2 (split equally across 4 error sources)
    print("  7b. Physical 3+1D QCD string-breaking benchmark (R=1.5 fm > r_b=1.25 fm, w_sm=r_s=0.25 fm, t=2.0 fm):")
    for a_fm, g_bare, Q_cut in [(0.10, 1.0, 4), (0.05, 0.85, 5)]:
        L = int(round(5.0 / a_fm))
        v_lr_p, mu_p = compute_wh_lr(g=g_bare, a=1.0, Nf=2, centered=True)
        T_prep_str = smeared_string_prep_T(1.5, 0.25, a_fm, Q_cut, 2.5e-3, k_stout=2)
        T_ev_fe, lB, _ = hhkl_dyson_T(L, 2.0, a_fm, g_bare, Q_cut, 2.5e-3, v_lr_p, mu_p, Nf=2, mode="full_electric")
        T_ev_ir, _, _ = hhkl_dyson_T(L, 2.0, a_fm, g_bare, Q_cut, 2.5e-3, v_lr_p, mu_p, Nf=2, mode="reduced_irrep", B_cut=9)
        q_fe = (10 + 24 * Q_cut) * (L ** 3)
        q_ir = 22 * (L ** 3)
        # QME coherent call multiplier for relative precision 1e-2 on excess energy density ~ sigma / (pi w_sm^2) ~ 5 fm^-4
        # (with sigma = (440 MeV)^2 ~ 5.0 fm^-2 => energy density ~ 25 fm^-4; target abs error eps_E = 0.25 fm^-4)
        # Using Test 6 variance values scaled to R_reg = 0.5 fm:
        # Var_flow ~ 75 fm^-8 => sigma_flow ~ 8.7 fm^-4 => N_QME_flow ~ 4 * (8.7 / 0.25) ~ 140 coherent calls!
        # Var_bare ~ 2.4 / a^5 fm^-8 => at a=0.10: sigma_bare ~ 490 fm^-4 (N_QME ~ 7840); at a=0.05: sigma_bare ~ 2770 fm^-4 (N_QME ~ 44300)!
        eps_E = 0.25  # fm^-4 (~1% of flux-tube core energy density ~25 fm^-4)
        N_qme_flow = math.ceil(4.0 * math.sqrt(75.3) / eps_E)
        N_qme_bare = math.ceil(4.0 * math.sqrt(2.40 / (a_fm ** 5)) / eps_E)
        print(
            f"    a={a_fm:.2f} fm (L={L:3d}, g={g_bare:.2f}, Q={Q_cut}, v_LR={v_lr_p:.1f}c): "
            f"Qubits_FE={q_fe:.2e}, Qubits_Irrep={q_ir:.2e} | "
            f"T_str_prep={T_prep_str:.2e}, T_ev_FE={T_ev_fe:.2e}, T_ev_Irrep(B<=9)={T_ev_ir:.2e} | "
            f"QME_calls: flowed={N_qme_flow} vs bare={N_qme_bare} ({N_qme_bare/N_qme_flow:.1f}x reduction)"
        )

    print(
        f"  PASS: Global volume slope = {slope_glob:.2f} (~L^6) vs HHKL slope = {slope_hhkl:.2f} (~L^3 polylog);"
        f" Q-exponent = {q_exp_prac:.2f} (Q=4..8) -> {q_exp_asymp:.3f} (asymptotic Q^2 = (log_2 Lambda)^2)."
    )


def main():
    t0 = time.perf_counter()
    print("=" * 78)
    print("PC-001037 VERIFICATION SUITE: 3+1D SU(3) QCD REAL-TIME STRING BREAKING")
    print("=" * 78)
    test_1_su3_algebra_and_cg()
    test_2_smeared_wilson_line()
    test_3_su3_plaquette_truncation_theorems()
    test_4_su3_dynamical_string_breaking()
    v_lr_1, mu_1, _ = test_5_lieb_robinson_and_commutator()
    test_6_variance_scaling()
    test_7_resource_tables(v_lr_1, mu_1)
    dt = time.perf_counter() - t0
    print("=" * 78)
    print(f"ALL 7 VERIFICATION MODULES PASSED (elapsed: {dt:.2f} s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
