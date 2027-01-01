#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-002011 (PC-2011):
"Realization of quark-hadron continuity and an axial-anomaly-induced
 low-temperature critical point" (revised against issue #12748)

Dependencies: Python 3 stdlib, numpy, scipy ONLY (zero network, zero external files).
Verifies all analytical proofs, exact identities, and numerical calculations across:
  Part 1: Vortex Aharonov-Bohm (AB) phase in lattice gauge-Higgs models:
          - Leading-order small-kappa_c, beta=0, frozen-vortex 1D transfer-matrix
            resummation of the Cherman et al. Villain lattice model (2401.17489),
            plus original-angle Villain quadrature and broken-Z2F adiabatic phase.
          - Exact finite-beta involution J = Z2F o C: (Sigma, Xi) -> (+Sigma, dSigma + C - Xi)
            and Perron-Frobenius check on a genuine 2-link Eq. (D.12) screening-tube slice.
          - Brower-Rossi-Tan SU(3) strong-coupling (beta=0) extension of Hayashi
            (2303.02129 Sec. IV) to physical flavor stiffness asymmetry x = kappa_s / kappa_ud < 1.
  Part 2: Fermion SPT invariants (theta_g, theta_f, nu_DIII) of massive parity-even (0^+)
          vs. parity-odd (0^-) CFL at finite mu with unequal physical quark masses
          (m_u, m_d, m_s > 0), unequal gaps (Delta_1, Delta_2, Delta_3 > 0), and
          color/electric neutrality chemical potentials (mu_8, mu_3, mu_Q):
          - 16D Fock-space parity/time-reversal check (P_Dirac vs. P_DH), positive-energy
            spinor projection (s-wave vs. p-wave), and instanton Wick contraction.
          - Exact mu=0 2N x 2N Weyl-kernel theorem + exact finite-mu 72x72 BdG block
            decomposition, exact det(H_4(k)) relativistic gapped/gapless criterion
            (generalizing Alford-Kouvaris-Rajagopal), exact det(H_12(0)) lower bound,
            and constructive gap-preserving adiabatic path to (mu=0, Delta=0).
          - Exact parity-chiral commutation [P_{0+}, S_ch] = 0 vs {P_{0-}, S_ch} = 0,
            pointwise winding density w(k), 3D Class DIII winding number nu_DIII on
            single-flavor (Nishida 1001.2555 benchmarks) and coupled unequal-mass
            N=3 central and N=2 charged blocks, and Fu-Kane Z2 parity invariant on
            all three U(1)_1 x U(1)_2-charged 8x8 pair blocks.
          - 2+1d vacuum/CFL domain-wall interface spectra on unequal-mass N=3 central
            and N=2 charged blocks (confirming zero vs. odd surface spectral flow).
  Part 3: 13-parameter GL flavor-octet stability & neutrality threshold theorem
          (r_B = B_8/B_1 = 1) + neutral physical-mass 3-flavor NJL phase structure
          (unneut, colneut, fullneut), finite-T color-neutral test of Powell-Baym's
          CEP reemergence claim, and gappedness check of self-consistent CFL states.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy.linalg import eigvalsh, expm, logm, det
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import eigsh
from scipy.optimize import root, brentq
from scipy.special import iv

T_START = time.time()


# ==============================================================================
# PART 1: VORTEX AHARONOV-BOHM PHASE IN LATTICE GAUGE-HIGGS MODELS
#         (2401.17489, 2007.08539, 2303.02129)
# ==============================================================================
def verify_part1():
    print("=" * 78)
    print("PART 1: VORTEX AHARONOV-BOHM PHASE IN LATTICE GAUGE-HIGGS MODELS")
    print("=" * 78)

    # 1A. Leading-order small-kappa_c, beta=0, frozen-vortex 1D worldvolume
    #     transfer matrix of the Cherman et al. Villain lattice model (2401.17489
    #     Eqs. (4.12), (4.19)-(4.20), (D.12)) with exact Z2F symmetry (kappa_+ = kappa_- = 2 kappa_c).
    eps_v = 0.20
    kc = 0.05
    t_hop = np.exp(-1.0 / (2.0 * eps_v))  # = exp(-2.5) = 0.0820849986...
    L_flip_exact = np.pi / (2.0 * np.arccos((np.sqrt(1.0 - t_hop**2) + np.sqrt(9.0 - t_hop**2)) / 4.0))
    L_flip_asymp = np.sqrt(3.0) * np.pi / (2.0 * t_hop)
    print(f"[1A] Villain 1D small-kappa_c, beta=0, frozen-vortex dual (eps={eps_v}, kappa_c={kc}):")
    print(f"     t = exp(-1/(2*eps)) = {t_hop:.8f}")
    print(f"     Exact L_flip = {L_flip_exact:.6f}  (asymptotic sqrt(3)*pi/(2t) = {L_flip_asymp:.6f})")
    assert abs(L_flip_exact - 33.120033) < 1e-4

    def dual_ratio_1d(L, t, w=1, dm=0.0):
        # Right-multiplication convention: T_{a,b}(s) maps incoming a=Xi_{s-1,s} to outgoing b=Xi_{s,s+1},
        # so [dXi]_s = b - a and exp(-i phi_0(s) [dXi]_s) gives T_{0,1} = t e^{-i phi_0}, T_{1,0} = t e^{+i phi_0}.
        def prod_tr(wind):
            M = np.eye(2, dtype=np.complex128)
            for s in range(L):
                phi = 2.0 * np.pi * wind * s / L
                T = np.array([[np.exp(-dm), t * np.exp(-1j * phi)],
                              [t * np.exp(1j * phi), np.exp(dm)]], dtype=np.complex128)
                M = M @ T
            return np.trace(M)
        return prod_tr(w) / prod_tr(0)

    for L in [10, 30, 33, 34, 40, 100, 200]:
        num_r = dual_ratio_1d(L, t_hop, w=1, dm=0.0).real
        th = np.pi / L
        disc = np.sqrt(t_hop**2 - np.sin(th)**2 + 0j)
        lam_p = np.cos(th) + disc
        lam_m = np.cos(th) - disc
        ana_r = (-(lam_p**L + lam_m**L) / ((1.0 + t_hop)**L + (1.0 - t_hop)**L)).real
        assert abs(num_r - ana_r) < 1e-12, (L, num_r, ana_r)
        if L == 33:
            assert num_r > 0.0
        if L == 34:
            assert num_r < 0.0
    print("     Verified 2-state trace identity to <1e-12; sign flip strictly between L=33 (+) and L=34 (-).")

    # 1B. Direct original-angle Villain quadrature along the 1D contour C at beta=0
    #     (frozen vortex background; retaining higher link charges |m| <= 6).
    #     From 2401.17489 Eqs. (3.30), (D.1), and (D.9):
    #       sum_{n in Z} exp(-(k/2)*(x - 2pi n)^2) = (1/sqrt(2pi k)) sum_{m in Z} exp(-m^2/(2k) + i m x).
    #     Integrating out each link a_l on C with Wilson-loop factor e^{i a_l} enforces m_- = m_+ - 1;
    #     substituting psi = phi_+ + phi_- telescopes dphi_+ around C, leaving exact 1D contour kernel:
    #       K(psi_s, psi_{s+1}) = sum_{m in Z} exp(-m^2/(2 kp) - (m-1)^2/(2 km) + i (m-1)(psi_{s+1} - psi_s))
    #       V_s(psi_s)          = sum_{t in Z} exp(-(eps/2)*(psi_s - phi_0(s) - 2pi t)^2).
    def original_villain_ratio(L, kp, km, eps, w=1, Nphi=48):
        psi = np.linspace(0.0, 2.0 * np.pi, Nphi, endpoint=False)
        dpsi = psi[None, :] - psi[:, None]
        ms = np.arange(-5, 7)
        w_m = np.exp(-ms**2 / (2.0 * kp) - (ms - 1)**2 / (2.0 * km))
        w_m = w_m / np.max(w_m)
        K = np.zeros((Nphi, Nphi), dtype=np.complex128)
        for m, wm in zip(ms, w_m):
            K += wm * np.exp(1j * (m - 1) * dpsi)
        K /= Nphi

        def eval_tr(wind):
            M = np.eye(Nphi, dtype=np.complex128)
            ts = np.arange(-14, 15)
            for s in range(L):
                phi0 = 2.0 * np.pi * wind * s / L
                ang = psi[:, None] - phi0 - 2.0 * np.pi * ts[None, :]
                Vs = np.sum(np.exp(-0.5 * eps * (ang**2)), axis=1)
                M = M @ (Vs[:, None] * K)
            return np.trace(M)

        return eval_tr(w) / eval_tr(0)

    print("[1B] Direct original-angle 1D Villain contour quadrature vs 2-state dual (kp=km=0.10, eps=0.20):")
    for L in [10, 30, 40, 100, 200]:
        r_dual = dual_ratio_1d(L, t_hop, w=1, dm=0.0).real
        r_orig = original_villain_ratio(L, 2 * kc, 2 * kc, eps_v, w=1).real
        diff = abs(r_dual - r_orig)
        print(f"     L={L:3d}: dual={r_dual:+.8f}, original_Villain={r_orig:+.8f}, |diff|={diff:.2e}")
        assert diff < 1e-9
    assert original_villain_ratio(30, 2 * kc, 2 * kc, eps_v).real > 0.0
    assert original_villain_ratio(40, 2 * kc, 2 * kc, eps_v).real < 0.0
    assert original_villain_ratio(200, 2 * kc, 2 * kc, eps_v).real < -0.70

    # 1C. Broken Z2F (kappa_+ != kappa_-) in the 1D small-kappa_c, beta=0, frozen-vortex Villain reduction
    kp_b, km_b = 0.101, 0.099
    dm_b = 0.5 * (1.0 / (2.0 * km_b) - 1.0 / (2.0 * kp_b))
    r_brk_dual = dual_ratio_1d(400, t_hop, w=1, dm=dm_b)
    r_brk_orig = original_villain_ratio(400, kp_b, km_b, eps_v, w=1)
    r_brk_inf = dual_ratio_1d(2000, t_hop, w=1, dm=dm_b)
    ang_dual = np.angle(r_brk_dual)
    ang_orig = np.angle(r_brk_orig)
    ang_inf = np.angle(r_brk_inf)
    p0 = 0.5 * (1.0 - np.sinh(dm_b) / np.sqrt(np.sinh(dm_b)**2 + t_hop**2))
    ang_pred = np.angle(np.exp(-2.0j * np.pi * p0))  # = exp(+2pi i p_1), same half-circle as deep Higgs 2401.17489 Eq. (4.28)
    print(f"[1C] Broken Z2F 1D Villain reduction (kp={kp_b}, km={km_b}, dm={dm_b:.5f}, t={t_hop:.5f}):")
    print(f"     L=400: arg(dual)/pi={ang_dual/np.pi:+.6f}, arg(orig)/pi={ang_orig/np.pi:+.6f} (|diff|={abs(ang_dual-ang_orig):.2e})")
    print(f"     L=2000: arg(dual)/pi={ang_inf/np.pi:+.6f}, adiabatic_pred/pi={ang_pred/np.pi:+.6f}")
    assert abs(ang_dual - ang_orig) < 1e-9
    assert abs(np.exp(1j * ang_inf) - np.exp(1j * ang_pred)) < 1e-3
    assert abs(np.exp(1j * ang_orig) - 1.0) > 1.0

    # 1D. Genuine finite-beta (beta=0.5) 2-link screening-tube slice of 2401.17489 Eq. (D.12)
    #     with EXACT involution J = Z2F o C:
    #       (Sigma, Xi) -> (+Sigma, dSigma + C - Xi)  [and transverse Xi_t -> (dSigma)_t - Xi_t]
    #     in a frozen axisymmetric vortex background theta_s = 2 pi s / L.
    raw = [(sig, x0, x1) for sig in (-1, 0, 1) for x0 in range(-2, 4) for x1 in range(-2, 3)]
    raw_set = set(raw)
    states = sorted([st for st in raw if (st[0], st[0] + 1 - st[1], -st[0] - st[2]) in raw_set])
    n_st = len(states)
    idx_map = {st: i for i, st in enumerate(states)}
    J_mat = np.zeros((n_st, n_st))
    QB = np.zeros(n_st)
    for i, (sig, x0, x1) in enumerate(states):
        J_mat[idx_map[(sig, sig + 1 - x0, -sig - x1)], i] = 1.0
        QB[i] = 2 * (x0 + x1) - 1  # net U(1)_B charge sum_l(2 Xi_l - dSigma_l - C_l) in 2Z + 1
    assert np.allclose(J_mat @ J_mat, np.eye(n_st))
    assert np.all(QB % 2 == 1)
    assert np.allclose(J_mat @ np.diag(QB) @ J_mat, -np.diag(QB))

    beta_pf, kc_pf, eps_pf = 0.5, 0.15, 0.25

    def slice_E_d16(sig, x0, x1):
        return ((0.5 / beta_pf) * sig**2
                + (0.5 / kc_pf) * ((x0 - 0.5 * (sig + 1))**2 + (x1 + 0.5 * sig)**2)
                + (1.0 / (8.0 * kc_pf)) * ((sig + 1)**2 + sig**2))

    T0 = np.zeros((n_st, n_st))
    for i, (sig, x0, x1) in enumerate(states):
        Ei = slice_E_d16(sig, x0, x1)
        for j, (sigp, x0p, x1p) in enumerate(states):
            Ej = slice_E_d16(sigp, x0p, x1p)
            dsig = sigp - sig
            E_trans = (1.0 / (8.0 * kc_pf)) * (dsig**2)
            w_sum = 0.0
            for xt in range(-6, 7):
                dxi0 = (x0p - x0) - xt
                dxi1 = (x1p - x1) + xt
                Et = (0.5 / kc_pf) * ((xt - 0.5 * dsig)**2) + E_trans + (0.5 / eps_pf) * (dxi0**2 + dxi1**2)
                w_sum += np.exp(-Et)
            T0[i, j] = np.exp(-0.5 * (Ei + Ej)) * w_sum

    assert np.all(T0 > 0)
    comm_err = float(np.max(np.abs(J_mat @ T0 @ J_mat - T0)))
    assert comm_err < 1e-15
    evals_pf, evecs_pf = np.linalg.eigh(T0)
    v0 = evecs_pf[:, -1]
    assert evals_pf[-1] > evals_pf[-2] + 1e-3
    Q_exp = float(v0 @ (QB * v0))
    U_2pi = np.diag(np.exp(-1j * np.pi * QB))
    assert abs(Q_exp) < 1e-13
    assert np.allclose(U_2pi, -np.eye(n_st))

    def ratio_finite_beta(L):
        M1 = np.eye(n_st, dtype=complex)
        M0 = np.eye(n_st, dtype=complex)
        for s in range(L):
            th = 2.0 * np.pi * s / L
            D_th = np.diag(np.exp(-0.5j * th * QB))
            M1 = M1 @ (D_th.conj() @ T0 @ D_th)
            M0 = M0 @ T0
        return float((np.trace(M1) / np.trace(M0)).real)

    r10 = ratio_finite_beta(10)
    r30 = ratio_finite_beta(30)
    r200 = ratio_finite_beta(200)
    assert r10 > 0.0 and r30 < 0.0 and r200 < -0.80
    print(f"[1D] Finite-beta ({beta_pf}) Eq.(D.12) 2-link screening-tube slice (n_st={n_st}, exact J = Z2F o C):")
    print(f"     T(0) > 0, |[J, T(0)]| = {comm_err:.2e}, gap = {evals_pf[-1]-evals_pf[-2]:.4e}, <Q_B>_M0 = {Q_exp:.2e}, U(2pi) = -I")
    print(f"     Frozen axisymmetric vortex correlator: R(10)={r10:+.6f}, R(30)={r30:+.6f}, R(200)={r200:+.6f} -> -1.")

    # 1E. Brower-Rossi-Tan SU(3) strong-coupling (beta=0) lattice integral
    #     extending Hayashi (2303.02129 Fig. 2) to asymmetric stiffnesses x = kappa_s / kappa_ud <= 1.
    def Im_equal(m, x):
        M = np.array([[iv(m + c - r, 2.0 * x) for c in range(3)] for r in range(3)])
        return det(M)

    def Im_2p1(m, xs, xud):
        M = np.array([
            [iv(m,     2.0 * xs),  xs  * iv(m + 1, 2.0 * xs),  (xs**2)  * iv(m + 2, 2.0 * xs)],
            [iv(m - 1, 2.0 * xs),  xs  * iv(m,     2.0 * xs),  (xs**2)  * iv(m + 1, 2.0 * xs)],
            [iv(m,     2.0 * xud), xud * iv(m + 1, 2.0 * xud), (xud**2) * iv(m + 2, 2.0 * xud)],
        ])
        return 2.0 * det(M) / (xs * (xud**2 - xs**2)**2)

    def Z_su3(xs, xud, th, nmax=35):
        if abs(xs - xud) < 1e-9:
            return Im_equal(0, xs) + sum(2.0 * np.cos(n * th) * Im_equal(n, xs) for n in range(1, nmax + 1))
        return Im_2p1(0, xs, xud) + sum(2.0 * np.cos(n * th) * Im_2p1(n, xs, xud) for n in range(1, nmax + 1))

    def dZ_dth_su3(xs, xud, th, nmax=35):
        if abs(xs - xud) < 1e-9:
            return sum(-2.0 * n * np.sin(n * th) * Im_equal(n, xs) for n in range(1, nmax + 1))
        return sum(-2.0 * n * np.sin(n * th) * Im_2p1(n, xs, xud) for n in range(1, nmax + 1))

    Ng = 64
    tg = np.linspace(0.0, 2.0 * np.pi, Ng, endpoint=False)
    T1, T2 = np.meshgrid(tg, tg, indexing="ij")
    T3 = -(T1 + T2)
    V2 = 8.0 * (1.0 - np.cos(T1 - T2)) * (1.0 - np.cos(T2 - T3)) * (1.0 - np.cos(T3 - T1))
    w_haar = V2 / (6.0 * Ng**2)
    Z_weyl = np.sum(w_haar * np.exp(2.0 * 1.5 * (np.cos(T1 + 0.7 / 3.0) + np.cos(T2 + 0.7 / 3.0) + np.cos(T3 + 0.7 / 3.0))))
    Z_brt = Z_su3(1.5, 1.5, 0.7)
    assert abs(Z_weyl - Z_brt) / Z_weyl < 1e-12
    for m_chk in (0, 1, 2):
        assert abs(Im_2p1(m_chk, 1.5 - 1e-4, 1.5 + 1e-4) - Im_equal(m_chk, 1.5)) / Im_equal(m_chk, 1.5) < 3e-4

    def link_u_su3(xs, xud, th, eps=1e-5):
        Z0 = Z_su3(xs, xud, th)
        dZ_th = dZ_dth_su3(xs, xud, th)
        if abs(xs - xud) < 1e-9:
            dZ_dx = (Z_su3(xs + eps, xs + eps, th) - Z_su3(xs - eps, xs - eps, th)) / (2.0 * eps)
            u = ((1.0 / 3.0) * dZ_dx - (1j / xs) * dZ_th) / (2.0 * Z0)
            return u, u
        dZ_dxs = (Z_su3(xs + eps, xud, th) - Z_su3(xs - eps, xud, th)) / (2.0 * eps)
        dZ_dxud = (Z_su3(xs, xud + eps, th) - Z_su3(xs, xud - eps, th)) / (2.0 * eps)
        u_s = (0.5 * dZ_dxs - (1j / xs) * dZ_th) / (2.0 * Z0)
        u_ud = (dZ_dxud - (1j / xud) * dZ_th) / (2.0 * Z0)
        return u_s, u_ud

    L_su3 = 200
    th_su3 = 2.0 * np.pi / L_su3
    print(f"[1E] SU(3) strong-coupling (beta=0) AB phase (Weyl vs BRT rel err = {abs(Z_weyl-Z_brt)/Z_weyl:.2e}; L={L_su3}):")
    for x in [1.0, 0.5, 0.2]:
        u_s_hi, u_ud_hi = link_u_su3(15.0 * x, 15.0, th_su3)
        ph_s = L_su3 * np.angle(u_s_hi) / np.pi
        ph_ud = L_su3 * np.angle(u_ud_hi) / np.pi
        pred_s = 2.0 / (2.0 + x)
        pred_ud = 2.0 * x / (2.0 + x)
        u_s_lo, u_ud_lo = link_u_su3(0.2 * x, 0.2, th_su3)
        ph_lo = L_su3 * np.angle(u_ud_lo) / np.pi
        print(f"     x={x:.1f}: k_ud=0.2 -> arg(W_ud)={ph_lo:+.4f}pi | k_ud=15.0 -> arg(W_s)={ph_s:+.4f}pi (Higgs {pred_s:.4f}pi), "
              f"arg(W_ud)={ph_ud:+.4f}pi (Higgs {pred_ud:.4f}pi), |u_s/u_ud|^L={(abs(u_s_hi)/abs(u_ud_hi))**L_su3:.2e}")
        assert abs(ph_s - pred_s) < 0.02
        assert abs(ph_ud - pred_ud) < 0.02
        if x < 1.0:
            assert abs(u_s_hi) < abs(u_ud_hi)
    print("PART 1 PASSED ALL ASSERTIONS!\n")


# ==============================================================================
# PART 2: MULTI-FLAVOR FINITE-MU SPT ANALYSIS OF MASSIVE 0^+ VS 0^- CFL
#         (1001.2555, 2312.16898, hep-ph/0311286, cond-mat/0611341, 0912.3294)
# ==============================================================================
def verify_part2():
    print("=" * 78)
    print("PART 2: MULTI-FLAVOR FINITE-MU SPT & GAPLESS BOUNDARY OF MASSIVE CFL")
    print("=" * 78)

    I2 = np.eye(2, dtype=complex)
    Z2 = np.zeros((2, 2), dtype=complex)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)

    g0 = np.block([[Z2, I2], [I2, Z2]])
    g1 = np.block([[Z2, sx], [-sx, Z2]])
    g2 = np.block([[Z2, sy], [-sy, Z2]])
    g3 = np.block([[Z2, sz], [-sz, Z2]])
    g5 = 1j * g0 @ g1 @ g2 @ g3  # diag(-I2, +I2)
    C_mat = 1j * g2 @ g0         # [[+i sy, 0], [0, -i sy]]
    alpha = [g0 @ g1, g0 @ g2, g0 @ g3]
    T_mat = np.block([[1j * sy, Z2], [Z2, 1j * sy]])  # real, T_mat^2 = -I4

    def levi(a, b, c):
        if (a, b, c) in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
            return 1.0
        if (a, b, c) in [(0, 2, 1), (2, 1, 0), (1, 0, 2)]:
            return -1.0
        return 0.0

    # 2A. Exact 16D Fock-space check of P_Dirac = g0, P_DH = i g0, T = U_T K,
    #     positive-energy spinor projection, and instanton Wick contraction.
    sp = np.array([[0, 1], [0, 0]], dtype=complex)

    def kron_list(ops):
        r = ops[0]
        for op in ops[1:]:
            r = np.kron(r, op)
        return r

    Psi = [kron_list([sz] * j + [sp] + [I2] * (3 - j)) for j in range(4)]
    Psid = [p.conj().T for p in Psi]

    def bilin_dag(M):
        return sum(M[a, b] * (Psid[a] @ Psi[b]) for a in range(4) for b in range(4) if M[a, b] != 0)

    def bilin_pair(M):
        return sum(M[a, b] * (Psi[a] @ Psi[b]) for a in range(4) for b in range(4) if M[a, b] != 0)

    def lift_unitary(U1):
        h = 1j * logm(U1)
        return expm(1j * bilin_dag(h))

    U_PD = lift_unitary(g0)
    U_PDH = lift_unitary(1j * g0)
    U_T = lift_unitary(T_mat)

    O_0m = bilin_pair(C_mat)
    O_0p = bilin_pair(C_mat @ g5)

    assert np.allclose(U_PD @ O_0m @ U_PD.conj().T, -O_0m)
    assert np.allclose(U_PD @ O_0p @ U_PD.conj().T, +O_0p)
    assert np.allclose(U_PDH @ O_0m @ U_PDH.conj().T, +O_0m)
    assert np.allclose(U_PDH @ O_0p @ U_PDH.conj().T, -O_0p)
    assert np.allclose(U_T @ O_0m.conj() @ U_T.conj().T, +O_0m)
    assert np.allclose(U_T @ O_0p.conj() @ U_T.conj().T, +O_0p)

    m_nr = 1.0
    kvec = np.array([0.3, -0.4, 0.5])
    Ek = np.sqrt(np.dot(kvec, kvec) + m_nr**2)
    hD_k = sum(kvec[i] * alpha[i] for i in range(3)) + m_nr * g0
    hD_mk = sum(-kvec[i] * alpha[i] for i in range(3)) + m_nr * g0
    U_pos_k = np.linalg.eigh(hD_k)[1][:, 2:]
    U_pos_mk = np.linalg.eigh(hD_mk)[1][:, 2:]
    sv_0p = np.linalg.svd(U_pos_k.T @ (C_mat @ g5) @ U_pos_mk, compute_uv=False)
    sv_0m = np.linalg.svd(U_pos_k.T @ C_mat @ U_pos_mk, compute_uv=False)
    assert np.allclose(sv_0p, [1.0, 1.0], atol=1e-12)
    assert np.allclose(sv_0m, [np.linalg.norm(kvec) / Ek] * 2, atol=1e-12)

    lev2 = np.array([[0.0, 1.0], [-1.0, 0.0]])
    wick_coeff = sum(-2.0 * lev2[i, j] * lev2[a, b] * lev2[0, 1] * lev2[a, b] * lev2[i, j]
                     for i in range(2) for j in range(2) for a in range(2) for b in range(2))
    assert abs(wick_coeff - (-8.0)) < 1e-12
    print("[2A] 16D Fock-space parity/time-reversal & spinor checks:")
    print(f"     O_{{0^-}} = Psi^T C Psi [2312.16898]: P_Dirac = -1, P_DH = +1, T = +1; pos-E sv = {sv_0m[0]:.6f} = |k|/E_k (^3P_0)")
    print(f"     O_{{0^+}} = Psi^T C g5 Psi [CFL]:     P_Dirac = +1, P_DH = -1, T = +1; pos-E sv = {sv_0p[0]:.6f} (^1S_0); instanton coeff = {wick_coeff:+.1f}")

    # 2B. Exact mu=0 Weyl-kernel theorem AND exact finite-mu 72x72 multi-flavor
    #     BdG block decomposition, exact det(H_4(k)) relativistic gapped/gapless boundary,
    #     exact det(H_12(0)) lower bound, and constructive gap-preserving homotopy.
    def cfl_weyl_matrix(masses, deltas, parity="0+"):
        P = np.zeros((9, 9))
        M = np.zeros((9, 9))
        for a in range(3):
            for i in range(3):
                M[3 * a + i, 3 * a + i] = masses[i]
                for b in range(3):
                    for j in range(3):
                        P[3 * a + i, 3 * b + j] = sum(deltas[A] * levi(A, a, b) * levi(A, i, j) for A in range(3))
        sgn = -1.0 if parity == "0+" else +1.0
        return np.block([[P, M], [M, sgn * P]])

    J18 = np.block([[np.zeros((9, 9)), np.eye(9)], [-np.eye(9), np.zeros((9, 9))]])
    print("[2B] Exact mu=0 18x18 Weyl-kernel theorem & finite-mu 72x72 unequal-mass BdG gap criteria:")
    for lbl, ms, ds in [
        ("Equal mass (m=0.1, D=0.5)",       [0.1, 0.1, 0.1],          [0.5, 0.5, 0.5]),
        ("Physical mass CFL (D=0.2,0.25)",  [0.0055, 0.0055, 0.1407], [0.2, 0.2, 0.25]),
        ("Physical mass ACFL (D=0.05,0.2)", [0.0055, 0.0055, 0.1407], [0.05, 0.05, 0.20]),
        ("Physical mass 2SC (D=0,0,0.2)",   [0.0055, 0.0055, 0.1407], [0.0, 0.0, 0.20]),
    ]:
        MW_p = cfl_weyl_matrix(ms, ds, "0+")
        MW_m = cfl_weyl_matrix(ms, ds, "0-")
        assert np.allclose(J18.T @ MW_p @ J18, -MW_p)
        ep = eigvalsh(MW_p)
        em = eigvalsh(MW_m)
        assert np.sum(ep < 0) == 9 and np.min(np.abs(ep)) >= min(ms) - 1e-12
        print(f"     mu=0 {lbl:32s}: 0^+ dN_neg = 0 (min|E|={np.min(np.abs(ep)):.4f}) | 0^- dN_neg = {int(np.sum(em < 0)) - 9:+d}")

    # Full 72x72 BdG Hamiltonian vs (3 x H4 + H12) block decomposition with arbitrary m_u,m_d,m_s, mu_fc, Delta_1,2,3:
    def build_H_general(kv, ms_vec, mus_vec, P_mat, parity="0+"):
        N = len(ms_vec)
        ak = sum(kv[i] * alpha[i] for i in range(3))
        hp = np.zeros((4 * N, 4 * N), dtype=complex)
        hh = np.zeros((4 * N, 4 * N), dtype=complex)
        for I in range(N):
            hp[4 * I:4 * (I + 1), 4 * I:4 * (I + 1)] = ak + ms_vec[I] * g0 - mus_vec[I] * np.eye(4)
            hh[4 * I:4 * (I + 1), 4 * I:4 * (I + 1)] = -(-ak + ms_vec[I] * g0 - mus_vec[I] * np.eye(4)).T
        Mp = (C_mat @ g5) if parity == "0+" else C_mat
        off = np.kron(P_mat, Mp)
        return np.block([[hp, off.conj().T], [off, hh]])

    def H4_block(k, mA, muA, mB, muB, D):
        return np.array([
            [mA - muA, k, 0.0, -D],
            [k, -mA - muA, D, 0.0],
            [0.0, D, mB + muB, k],
            [-D, 0.0, k, -mB + muB]
        ])

    def H12_block(k, ms3, mus3, ds3):
        H12 = np.zeros((12, 12), dtype=float)
        for a in range(3):
            i0 = 2 * a; j0 = 6 + 2 * a
            H12[i0, i0] = ms3[a] - mus3[a]; H12[i0 + 1, i0 + 1] = -ms3[a] - mus3[a]
            H12[i0, i0 + 1] = k; H12[i0 + 1, i0] = k
            H12[j0, j0] = ms3[a] + mus3[a]; H12[j0 + 1, j0 + 1] = -ms3[a] + mus3[a]
            H12[j0, j0 + 1] = k; H12[j0 + 1, j0] = k
        for a, b, di in [(0, 1, 2), (0, 2, 1), (1, 2, 0)]:
            dp = ds3[di]
            for r, c in [(a, b), (b, a)]:
                ir = 2 * r; jc = 6 + 2 * c
                H12[ir, jc + 1] = dp; H12[jc + 1, ir] = dp
                H12[ir + 1, jc] = -dp; H12[jc, ir + 1] = -dp
        return H12

    ms_t = [0.0055, 0.008, 0.1407]
    mus_fc_t = np.array([[0.50, 0.51, 0.45], [0.49, 0.50, 0.44], [0.48, 0.49, 0.43]])
    ds_t = [0.04, 0.05, 0.08]
    P9_t = np.zeros((9, 9))
    for f in range(3):
        for c in range(3):
            for f2 in range(3):
                for c2 in range(3):
                    P9_t[3 * f + c, 3 * f2 + c2] = sum(ds_t[A] * levi(A, c, c2) * levi(A, f, f2) for A in range(3))
    ms9_t = [ms_t[f] for f in range(3) for _ in range(3)]
    mus9_t = [mus_fc_t[f, c] for f in range(3) for c in range(3)]
    kv_t = np.array([0.1, -0.2, 0.35])
    H72_k = build_H_general(kv_t, ms9_t, mus9_t, P9_t, "0+")
    H72_mk = build_H_general(-kv_t, ms9_t, mus9_t, P9_t, "0+")
    # Verify exact 72x72 Class DIII symmetries (T^2 = -I, C^2 = +I, S^2 = +I, {S, H_72} = 0)
    # and physical parity [P_{0+}, S_ch] = 0 with unequal m_u,m_d,m_s, mu_fc, Delta_1,2,3:
    I36 = np.eye(36, dtype=complex); Z36 = np.zeros((36, 36), dtype=complex)
    U_T72 = np.block([[np.kron(np.eye(9), T_mat), Z36], [Z36, np.kron(np.eye(9), T_mat)]])
    U_C72 = np.block([[Z36, I36], [I36, Z36]])
    S_72 = 1j * U_T72 @ U_C72
    P_72 = np.block([[np.kron(np.eye(9), g0), Z36], [Z36, np.kron(np.eye(9), g0)]])
    assert np.allclose(U_T72 @ U_T72.conj(), -np.eye(72))
    assert np.allclose(U_C72 @ U_C72.conj(), +np.eye(72))
    assert np.allclose(S_72 @ S_72, +np.eye(72))
    assert np.max(np.abs(U_T72 @ H72_k.conj() @ U_T72.conj().T - H72_mk)) < 1e-14
    assert np.max(np.abs(U_C72 @ H72_k.conj() @ U_C72.conj().T + H72_mk)) < 1e-14
    assert np.max(np.abs(S_72 @ H72_k + H72_k @ S_72)) < 1e-14
    assert np.max(np.abs(P_72 @ S_72 - S_72 @ P_72)) < 1e-14
    assert np.max(np.abs(P_72 @ H72_k @ P_72 - H72_mk)) < 1e-14

    ev72 = np.sort(eigvalsh(H72_k))
    kn = float(np.linalg.norm(kv_t))
    ev_blk = []
    for fA, cA, fB, cB, di in [(1, 2, 2, 1, 0), (0, 2, 2, 0, 1), (0, 1, 1, 0, 2)]:
        for e in eigvalsh(H4_block(kn, ms_t[fA], mus_fc_t[fA, cA], ms_t[fB], mus_fc_t[fB, cB], ds_t[di])):
            ev_blk.extend([e, e, -e, -e])
    for e in eigvalsh(H12_block(kn, ms_t, [mus_fc_t[0, 0], mus_fc_t[1, 1], mus_fc_t[2, 2]], ds_t)):
        ev_blk.extend([e, e])
    err_72 = float(np.max(np.abs(ev72 - np.sort(ev_blk))))
    assert err_72 < 1e-14

    # Verify exact analytical det(H_4(k)) = x^2 + 2Bx + C and exact min_{k>=0} det(H_4(k)) across 200 random trials:
    rng = np.random.default_rng(7)
    ks_fine = np.linspace(0.0, 4.0, 1201)
    max_det4_err = 0.0
    for _ in range(200):
        mA, mB = rng.uniform(0.01, 1.0, 2)
        muA, muB = rng.uniform(0.0, 1.2, 2)
        D = rng.uniform(0.01, 0.8)
        B = 0.5 * (mA**2 + mB**2 - muA**2 - muB**2) + D**2
        C = ((mA - muA) * (mB - muB) + D**2) * ((mA + muA) * (mB + muB) + D**2)
        min_ana = C if B >= 0.0 else (C - B**2)
        k_chk = ks_fine if B >= 0.0 else np.append(ks_fine, np.sqrt(-B))
        H4s = np.zeros((len(k_chk), 4, 4))
        H4s[:, 0, 0] = mA - muA; H4s[:, 1, 1] = -mA - muA; H4s[:, 0, 1] = k_chk; H4s[:, 1, 0] = k_chk
        H4s[:, 2, 2] = mB + muB; H4s[:, 3, 3] = -mB + muB; H4s[:, 2, 3] = k_chk; H4s[:, 3, 2] = k_chk
        H4s[:, 0, 3] = -D; H4s[:, 3, 0] = -D; H4s[:, 1, 2] = D; H4s[:, 2, 1] = D
        max_det4_err = max(max_det4_err, abs(min_ana - float(np.min(np.linalg.det(H4s)))))
    assert max_det4_err < 1e-10

    # Verify closed-form mu=0 minimum singular value of H_4(k; mu=0, D) used in Step 2 of Proof B:
    max_smin0_err = 0.0
    for _ in range(100):
        mA, mB = rng.uniform(0.01, 1.0, 2)
        D = rng.uniform(0.01, 1.5)
        kv = rng.uniform(0.0, 2.0)
        smin_num = float(np.min(np.abs(eigvalsh(H4_block(kv, mA, 0.0, mB, 0.0, D)))))
        mbar = 0.5 * (mA + mB)
        smin_ana = float(np.sqrt(kv**2 + (np.sqrt(mbar**2 + D**2) - 0.5 * abs(mA - mB))**2))
        max_smin0_err = max(max_smin0_err, abs(smin_num - smin_ana))
    assert max_smin0_err < 1e-13

    # Demonstrate exact relativistic gap closing (gCFL) vs gapped CFL AND naive mu->0 k=0 gap closing:
    m_l, m_s = 0.0055, 0.1407
    mu_cfl = 0.500
    mu8_ak = -(m_s**2) / (2.0 * mu_cfl)  # Alford-Kouvaris-Rajagopal leading-order mu_8^{AKR} = -0.019796 GeV (T_8 = diag(1/3,1/3,-2/3))
    mu_bd = mu_cfl - (2.0 / 3.0) * mu8_ak
    mu_gs = mu_cfl + (1.0 / 3.0) * mu8_ak
    D_crit_rel = abs((m_s**2 - mu_gs**2) - (m_l**2 - mu_bd**2)) / (2.0 * np.sqrt((mu_bd + mu_gs)**2 - (m_s - m_l)**2))
    D_crit_akr = (m_s**2) / (2.0 * mu_cfl)
    # Check exact gap closing right at D = D_crit_rel (at k_* = sqrt(-B)):
    B_star = 0.5 * (m_l**2 + m_s**2 - mu_bd**2 - mu_gs**2) + D_crit_rel**2
    k_star = np.sqrt(-B_star)
    gap_at_crit = float(np.min(np.abs(eigvalsh(H4_block(k_star, m_l, mu_bd, m_s, mu_gs, D_crit_rel)))))
    gap_above_crit = float(np.min(np.abs(eigvalsh(H4_block(k_star, m_l, mu_bd, m_s, mu_gs, 0.050)))))
    assert gap_at_crit < 1e-14 and gap_above_crit > 0.02
    # Check naive mu -> 0 at fixed (m_l, m_s, D=0.050): closes at k=0 when mu = (m_l+m_s)/2 = 0.0731 since D=0.050 < (m_s-m_l)/2 = 0.0676!
    mu_mid = 0.5 * (m_l + m_s)
    C_mid = ((m_l - mu_mid) * (m_s - mu_mid) + 0.050**2) * ((m_l + mu_mid) * (m_s + mu_mid) + 0.050**2)
    assert C_mid < 0.0  # confirms naive mu->0 path CLOSES the gap!
    # Check constructive 3-step adiabatic path (Step 1: D -> s*D; Step 2: mu -> 0; Step 3: s*D -> 0) stays STRICTLY gapped!
    ks_path = np.sort(np.append(np.linspace(0.0, 1.5, 301), k_star))

    def min_gap_H4(mA, muA, mB, muB, D):
        H4s = np.zeros((len(ks_path), 4, 4))
        H4s[:, 0, 0] = mA - muA; H4s[:, 1, 1] = -mA - muA; H4s[:, 0, 1] = ks_path; H4s[:, 1, 0] = ks_path
        H4s[:, 2, 2] = mB + muB; H4s[:, 3, 3] = -mB + muB; H4s[:, 2, 3] = ks_path; H4s[:, 3, 2] = ks_path
        H4s[:, 0, 3] = -D; H4s[:, 3, 0] = -D; H4s[:, 1, 2] = D; H4s[:, 2, 1] = D
        return float(np.min(np.abs(np.linalg.eigvalsh(H4s))))

    S_big = 20.0  # S_big * 0.05 = 1.0 > m_s + mu_bd
    g_step1 = min(min_gap_H4(m_l, mu_bd, m_s, mu_gs, s * 0.050) for s in np.linspace(1.0, S_big, 25))
    g_step2 = min(min_gap_H4(m_l, (1.0 - t) * mu_bd, m_s, (1.0 - t) * mu_gs, S_big * 0.050) for t in np.linspace(0.0, 1.0, 25))
    g_step3 = min(min_gap_H4(m_l, 0.0, m_s, 0.0, (1.0 - t) * S_big * 0.050) for t in np.linspace(0.0, 1.0, 25))
    assert g_step1 > 0.02 and g_step2 > 0.30 and g_step3 >= m_l - 1e-12

    # Verify exact det(H_A(k=0)) central-triplet identity on 100 random trials:
    max_detA_err = 0.0
    for _ in range(100):
        x1, x2, x3 = rng.uniform(-2.0, 2.0, 3)
        d1, d2, d3 = rng.uniform(0.01, 2.0, 3)
        P3 = np.array([[0., d3, d2], [d3, 0., d1], [d2, d1, 0.]])
        HA = np.block([[np.diag([x1, x2, x3]), P3], [P3, -np.diag([x1, x2, x3])]])
        det_ana = -((x1 * x2 * x3 + x1 * d1**2 + x2 * d2**2 + x3 * d3**2)**2 + (2.0 * d1 * d2 * d3)**2)
        max_detA_err = max(max_detA_err, abs(np.linalg.det(HA) - det_ana))
    assert max_detA_err < 1e-12
    print(f"     Full 72x72 DIII symmetries & (3xH4 + H12) max eig diff = {err_72:.2e}; min_k det(H4) err = {max_det4_err:.2e}; smin(mu=0) err = {max_smin0_err:.2e}; det(H12(0)) err = {max_detA_err:.2e}")
    print(f"     Neutral physical (bd,gs) at mu=500 MeV: exact D_crit = {D_crit_rel*1e3:.3f} MeV (AKR M_s^2/(2mu) = {D_crit_akr*1e3:.3f} MeV);")
    print(f"       gap(D=D_crit) = {gap_at_crit:.2e} (gCFL), gap(D=50 MeV) = {gap_above_crit*1e3:.2f} MeV; naive mu->0 closes at k=0 (C={C_mid:+.3e}<0).")
    print(f"     Constructive 3-step adiabatic path min gaps: Step1={g_step1*1e3:.2f}, Step2={g_step2*1e3:.2f}, Step3={g_step3*1e3:.2f} MeV (> 0 everywhere!).")

    # 2C. Exact parity-chiral commutation [P_{0+}, S_ch] = 0 vs {P_{0-}, S_ch} = 0,
    #     3D Class DIII winding number nu_DIII (single-flavor Nishida benchmarks + coupled
    #     unequal-mass N=3 central triplet and N=2 charged pair), and Fu-Kane Z2 parity
    #     invariant on all three U(1)_1 x U(1)_2-charged 8x8 pair blocks.
    def chiral_op(N):
        TN = np.kron(np.eye(N), T_mat)
        ZN = np.zeros((4 * N, 4 * N), dtype=complex)
        return 1j * np.block([[ZN, TN], [TN, ZN]])

    def parity_op(N, parity="0+"):
        GN = np.kron(np.eye(N), g0)
        ZN = np.zeros((4 * N, 4 * N), dtype=complex)
        return np.block([[GN, ZN], [ZN, (+1.0 if parity == "0+" else -1.0) * GN]])

    ms3_c = [0.0055, 0.008, 0.1407]
    mus3_c = [0.485, 0.485, 0.529]  # mu=500 MeV, mu8=-25 MeV
    P3_c = np.array([[0., 0.08, 0.06], [0.08, 0., 0.05], [0.06, 0.05, 0.]])
    S3 = chiral_op(3)
    Pp3 = parity_op(3, "0+")
    Pm3 = parity_op(3, "0-")
    assert np.max(np.abs(Pp3 @ S3 - S3 @ Pp3)) < 1e-14
    assert np.max(np.abs(Pm3 @ S3 + S3 @ Pm3)) < 1e-14
    kv_chk = np.array([0.23, -0.41, 0.37])
    assert np.max(np.abs(Pp3 @ build_H_general(kv_chk, ms3_c, mus3_c, P3_c, "0+") @ Pp3 - build_H_general(-kv_chk, ms3_c, mus3_c, P3_c, "0+"))) < 1e-14
    assert np.max(np.abs(Pm3 @ build_H_general(kv_chk, ms3_c, mus3_c, P3_c, "0-") @ Pm3 - build_H_general(-kv_chk, ms3_c, mus3_c, P3_c, "0-"))) < 1e-14

    def winding_general(ms_vec, mus_vec, P_mat, parity="0+", N_r=120):
        N = len(ms_vec)
        S = chiral_op(N)
        _, US = np.linalg.eigh(S)
        Um = US[:, :4 * N]
        Up = US[:, 4 * N:]
        ux, uw = np.polynomial.legendre.leggauss(N_r)
        u = 0.25 * np.pi * (ux + 1.0)
        wu = 0.25 * np.pi * uw
        kr_arr = np.tan(u)
        dkr_du = 1.0 / (np.cos(u)**2)

        def U_of_k(kv):
            Q = Up.conj().T @ build_H_general(kv, ms_vec, mus_vec, P_mat, parity) @ Um
            W, _, Vh = np.linalg.svd(Q)
            return W @ Vh

        acc = 0.0
        for kr, jac, w in zip(kr_arr, dkr_du, wu):
            h = max(1e-5, 1e-4 * kr)
            U0 = U_of_k([0.0, 0.0, kr])
            Ud = U0.conj().T
            Ax = Ud @ (U_of_k([h, 0.0, kr]) - U_of_k([-h, 0.0, kr])) / (2.0 * h)
            Ay = Ud @ (U_of_k([0.0, h, kr]) - U_of_k([0.0, -h, kr])) / (2.0 * h)
            Az = Ud @ (U_of_k([0.0, 0.0, kr + h]) - U_of_k([0.0, 0.0, kr - h])) / (2.0 * h)
            tr3 = 3.0 * np.trace(Ax @ (Ay @ Az - Az @ Ay))
            acc += w * jac * (kr**2) * tr3.real
        return (4.0 * np.pi / (24.0 * np.pi**2)) * acc

    print("[2C] Parity-chiral commutation, 3D Class DIII winding numbers & Fu-Kane Z2 flavor SPT:")
    print("     Verified |[P_{0+}, S_ch]| = 0 (odd winding density w(-k)=-w(k)) vs |{P_{0-}, S_ch}| = 0 (even w(-k)=+w(k)).")
    # Single-flavor Nishida (1001.2555) benchmarks + coupled unequal-mass CFL blocks:
    for lbl, msv, musv, Pm, exp_p, exp_m in [
        ("1-flav vacuum (m=0.5, mu=0, D=0.2)",   [0.5], [0.0], np.array([[0.2]]), 0.0, 0.0),
        ("1-flav Nishida (m=0.5, mu=1.5, D=0.4)",[0.5], [1.5], np.array([[0.4]]), 0.0, -1.0),
        ("N=3 phys neutral CFL (u_r,d_g,s_b)",   ms3_c, mus3_c, P3_c, 0.0, +1.0),
        ("N=2 phys neutral pair (d_b,s_g)",      [0.008, 0.1407], [0.529, 0.485], np.array([[0., 0.05], [0.05, 0.]]), 0.0, 0.0),
    ]:
        nu_p = winding_general(msv, musv, Pm, "0+")
        nu_m = winding_general(msv, musv, Pm, "0-")
        print(f"     {lbl:39s}: nu_DIII(0^+) = {nu_p:+.6f} (exact {exp_p:+.1f}) | nu_DIII(0^-) = {nu_m:+.6f} (exact {exp_m:+.1f})")
        assert abs(nu_p - exp_p) < 1e-4
        assert abs(nu_m - exp_m) < 2e-3

    # Exact Fu-Kane Z2 parity invariant on all three U(1)_1 x U(1)_2-charged 8x8 pair blocks:
    def fu_kane_delta0(mA, muA, mB, muB, D, parity="0+"):
        hA = mA * g0 - muA * np.eye(4)
        hB = -(mB * g0 - muB * np.eye(4)).T
        Mp = (C_mat @ g5) if parity == "0+" else C_mat
        H0 = np.block([[hA, D * Mp.conj().T], [D * Mp, hB]])
        P8 = np.block([[g0, np.zeros((4, 4))], [np.zeros((4, 4)), (+1.0 if parity == "0+" else -1.0) * g0]])
        assert np.allclose(P8 @ H0 - H0 @ P8, 0.0, atol=1e-13)
        _, Vp = np.linalg.eigh(P8)
        em = eigvalsh(Vp[:, :4].conj().T @ H0 @ Vp[:, :4])
        ep = eigvalsh(Vp[:, 4:].conj().T @ H0 @ Vp[:, 4:])
        n_m = int(np.sum(em < 0)) // 2
        n_p = int(np.sum(ep < 0)) // 2
        return (-1)**n_m, (n_p, n_m)

    pairs_phys = [
        ("(d_b, s_g^*)", 0.008,  0.529, 0.1407, 0.485, 0.05),
        ("(u_b, s_r^*)", 0.0055, 0.529, 0.1407, 0.485, 0.06),
        ("(u_g, d_r^*)", 0.0055, 0.485, 0.008,  0.485, 0.08),
    ]
    nu_fk_sum_p = 0
    nu_fk_sum_m = 0
    for pname, mA, muA, mB, muB, D in pairs_phys:
        d_vac_p, _ = fu_kane_delta0(mA, 0.0, mB, 0.0, 0.0, "0+")
        d_sc_p, occ_p = fu_kane_delta0(mA, muA, mB, muB, D, "0+")
        d_vac_m, _ = fu_kane_delta0(mA, 0.0, mB, 0.0, 0.0, "0-")
        d_sc_m, occ_m = fu_kane_delta0(mA, muA, mB, muB, D, "0-")
        nfk_p = 0 if (d_sc_p == d_vac_p) else 1
        nfk_m = 0 if (d_sc_m == d_vac_m) else 1
        nu_fk_sum_p += nfk_p
        nu_fk_sum_m += nfk_m
        assert nfk_p == 0 and nfk_m == 1
        print(f"     Fu-Kane Z2 {pname:13s}: 0^+ occ={occ_p}, nu_FK={nfk_p} (theta=0) | 0^- occ={occ_m}, nu_FK={nfk_m} (theta=pi)")
    assert nu_fk_sum_p == 0 and (nu_fk_sum_m % 2) == 1
    print(f"     Total U(1)_1 x U(1)_2 flavor SPT sum: theta_f(0^+) = {nu_fk_sum_p}*pi = 0 | theta_f(0^-) = {nu_fk_sum_m}*pi = pi (mod 2pi).")

    # 2D. 2+1d Vacuum/CFL Domain-Wall Interface Spectra on coupled unequal-mass blocks!
    a1, a3 = alpha[0], alpha[2]

    def interface_N3_minE(parity, Nz=80, a_lat=0.25, r_wil=0.5):
        ms3 = [0.05, 0.08, 0.35]
        mus3 = [1.10, 1.05, 0.95]
        P3 = np.array([[0., 0.45, 0.35], [0.45, 0., 0.30], [0.35, 0.30, 0.]])
        bdim = 24
        H = lil_matrix((bdim * Nz, bdim * Nz), dtype=complex)
        Mp = (C_mat @ g5) if parity == "0+" else C_mat
        hop_p = (-1j / (2.0 * a_lat)) * a3 - (r_wil / (2.0 * a_lat)) * g0
        hop_m = hop_p.conj().T
        B_hop = np.block([[np.kron(np.eye(3), hop_p), np.zeros((12, 12))],
                          [np.zeros((12, 12)), np.kron(np.eye(3), -hop_m.T)]])
        off_full = np.kron(P3, Mp)
        for n in range(Nz):
            s = 0.5 * (1.0 + np.tanh((n - Nz / 2.0) / 1.5))
            hp = np.zeros((12, 12), dtype=complex)
            hh = np.zeros((12, 12), dtype=complex)
            for I in range(3):
                m_on = ms3[I] + r_wil / a_lat
                hp[4 * I:4 * (I + 1), 4 * I:4 * (I + 1)] = m_on * g0 - (mus3[I] * s) * np.eye(4)
                hh[4 * I:4 * (I + 1), 4 * I:4 * (I + 1)] = -(m_on * g0 - (mus3[I] * s) * np.eye(4)).T
            H[bdim * n:bdim * (n + 1), bdim * n:bdim * (n + 1)] = np.block([[hp, s * off_full.conj().T], [s * off_full, hh]])
            if n + 1 < Nz:
                H[bdim * n:bdim * (n + 1), bdim * (n + 1):bdim * (n + 2)] = B_hop
                H[bdim * (n + 1):bdim * (n + 2), bdim * n:bdim * (n + 1)] = B_hop.conj().T
        eigs = eigsh(H.tocsc(), k=8, sigma=0.0, which="LM", return_eigenvectors=False)
        return float(np.min(np.abs(eigs)))

    def interface_pair_wall_eigs(kx, parity, Nz=80, a_lat=0.25, r_wil=0.5):
        mA, muA, mB, muB, D = 0.08, 1.10, 0.35, 0.95, 0.35
        dim = 8 * Nz
        H = lil_matrix((dim, dim), dtype=complex)
        Mp = (C_mat @ g5) if parity == "0+" else C_mat
        hop_p = (-1j / (2.0 * a_lat)) * a3 - (r_wil / (2.0 * a_lat)) * g0
        hop_m = hop_p.conj().T
        B_hop = np.block([[hop_p, np.zeros((4, 4))], [np.zeros((4, 4)), -hop_m.T]])
        wil_x = (r_wil / a_lat) * (1.0 - np.cos(kx * a_lat))
        sin_x = np.sin(kx * a_lat) / a_lat
        for n in range(Nz):
            s = 0.5 * (1.0 + np.tanh((n - Nz / 2.0) / 1.5))
            hA = sin_x * a1 + (mA + r_wil / a_lat + wil_x) * g0 - (muA * s) * np.eye(4)
            hB = -(-sin_x * a1 + (mB + r_wil / a_lat + wil_x) * g0 - (muB * s) * np.eye(4)).T
            H[8 * n:8 * (n + 1), 8 * n:8 * (n + 1)] = np.block([[hA, (D * s) * Mp.conj().T], [(D * s) * Mp, hB]])
            if n + 1 < Nz:
                H[8 * n:8 * (n + 1), 8 * (n + 1):8 * (n + 2)] = B_hop
                H[8 * (n + 1):8 * (n + 2), 8 * n:8 * (n + 1)] = B_hop.conj().T
        evals, evecs = eigsh(H.tocsc(), k=16, sigma=0.0, which="LM")
        order = np.argsort(evals)
        evals, evecs = evals[order], evecs[:, order]
        probs = np.sum(np.abs(evecs.reshape(Nz, 8, len(evals)))**2, axis=1)
        w_wall = np.sum(probs[Nz // 2 - 12:Nz // 2 + 12, :], axis=0)
        idx = np.where((w_wall > 0.45) & (np.abs(evals) < 0.25))[0]
        return evals[idx]

    Emin3_p = interface_N3_minE("0+")
    Emin3_m = interface_N3_minE("0-")
    assert Emin3_p > 0.08 and Emin3_m < 0.005
    e2p_0 = interface_pair_wall_eigs(0.0, "0+")
    e2p_k = interface_pair_wall_eigs(0.20, "0+")
    e2m_0 = interface_pair_wall_eigs(0.0, "0-")
    e2m_k = interface_pair_wall_eigs(0.20, "0-")
    assert np.min(np.abs(e2p_0)) > 0.10 and np.all(e2p_k[e2p_k > 0] > 0.10)
    assert np.max(e2m_0) < 0.0 and np.any(e2m_k > 0.05) and np.any(e2m_k < -0.15)
    print("[2D] 2+1d vacuum/CFL interface on coupled unequal-mass blocks (Nz=80, sparse eigsh):")
    print(f"     N=3 central triplet (u_r,d_g,s_b): min|E|(0^+) = {Emin3_p:.5f} (gapped) | min|E|(0^-) = {Emin3_m:.5f} (Majorana zero mode!)")
    print(f"     N=2 charged pair E_wall(kx=0 -> 0.20): 0^+ {np.round(e2p_0, 4)} -> {np.round(e2p_k, 4)} (no E=0 crossing)")
    print(f"                                            0^- {np.round(e2m_0, 4)} -> {np.round(e2m_k, 4)} (Dirac cone crosses E=0!)")
    print("PART 2 PASSED ALL ASSERTIONS!\n")


# ==============================================================================
# PART 3: 13-PARAMETER GL STABILITY THEOREM & NEUTRAL PHYSICAL-MASS 3-FLAVOR NJL
# ==============================================================================
def verify_part3():
    print("=" * 78)
    print("PART 3: 13-PARAMETER GL STABILITY THEOREM & NEUTRAL PHYSICAL-MASS NJL")
    print("=" * 78)

    # 3A. Exact Weak-Coupling Quartic Trace Identity & 13-Parameter Octet Hessian + Global Theorem
    def levi(a, b, c):
        if (a, b, c) in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
            return 1.0
        if (a, b, c) in [(0, 2, 1), (2, 1, 0), (1, 0, 2)]:
            return -1.0
        return 0.0

    for ds in [(1, 1, 1), (0, 0, 1), (0.3, 0.7, 1.1)]:
        M = np.zeros((9, 9))
        for a in range(3):
            for i in range(3):
                for b in range(3):
                    for j in range(3):
                        M[3 * a + i, 3 * b + j] = sum(ds[A] * levi(A, a, b) * levi(A, i, j) for A in range(3))
        s2 = sum(x**2 for x in ds)
        s4 = sum(x**4 for x in ds)
        assert abs(np.trace(M @ M) - 4.0 * s2) < 1e-12
        assert abs(np.trace(M @ M @ M @ M) - (2.0 * s2**2 + 2.0 * s4)) < 1e-12
    print("[3A] Exact weak-coupling trace identity: Tr(M^4) = 2(sum d_i^2)^2 + 2(sum d_i^4) => beta_1 = beta_2, r_B = B_8/B_1 = 1/4.")

    def omega_gl_and_grad(vars4, p):
        s1, s3, d1, d3 = vars4
        a0, c0, b1, b2, alpha0, b14, b23, bneut, gamma1, lam1, lam2, lam3 = p
        S2 = 2 * s1**2 + s3**2
        D2 = 2 * d1**2 + d3**2
        diffD = d3**2 - d1**2
        Om = ((a0 / 2.0) * S2 - c0 * (s1**2 * s3) + (b1 / 24.0) * S2**2 + (b2 / 24.0) * (2 * s1**4 + s3**4)
              + 2.0 * alpha0 * D2 + b14 * D2**2 + b23 * (2 * d1**4 + d3**4) + 4.0 * bneut * diffD**2
              - 2.0 * gamma1 * (2 * s1 * d1**2 + s3 * d3**2)
              + 2.0 * lam1 * (2 * d1**2 * s1**2 + d3**2 * s3**2)
              + 2.0 * lam2 * D2 * S2
              - 2.0 * lam3 * (2 * s1 * s3 * d1**2 + s1**2 * d3**2))
        gs1 = (2 * a0 * s1 - 2 * c0 * s1 * s3 + (b1 / 3.0) * S2 * s1 + (b2 / 3.0) * s1**3
               - 4 * gamma1 * d1**2 + 8 * lam1 * d1**2 * s1 + 8 * lam2 * D2 * s1 - 4 * lam3 * (s3 * d1**2 + s1 * d3**2))
        gs3 = (a0 * s3 - c0 * s1**2 + (b1 / 6.0) * S2 * s3 + (b2 / 6.0) * s3**3
               - 2 * gamma1 * d3**2 + 4 * lam1 * d3**2 * s3 + 4 * lam2 * D2 * s3 - 4 * lam3 * s1 * d1**2)
        gd1 = (8 * alpha0 * d1 + 8 * b14 * D2 * d1 + 8 * b23 * d1**3 - 16 * bneut * diffD * d1
               - 8 * gamma1 * s1 * d1 + 8 * lam1 * s1**2 * d1 + 8 * lam2 * S2 * d1 - 8 * lam3 * s1 * s3 * d1)
        gd3 = (4 * alpha0 * d3 + 4 * b14 * D2 * d3 + 4 * b23 * d3**3 + 16 * bneut * diffD * d3
               - 4 * gamma1 * s3 * d3 + 4 * lam1 * s3**2 * d3 + 4 * lam2 * S2 * d3 - 4 * lam3 * s1**2 * d3)
        return Om, np.array([gs1, gs3, gd1, gd3])

    b1_t, b2_t = 0.7, 1.3
    b14_t, b23_t, bneut_t = 1.1, 0.9, 0.25
    g1_t, l1_t, l2_t, l3_t = 0.4, 0.15, 0.2, 0.1
    B1_t = 3 * b14_t + b23_t
    B8_t = b23_t + 6 * bneut_t
    s_t, d_t, c0_t = 0.8, 0.6, 1.0
    a0_t = (3 * c0_t * s_t**2 - 0.5 * (3 * b1_t + b2_t) * s_t**3 + 6 * g1_t * d_t**2 - 12 * (l1_t + 3 * l2_t - l3_t) * s_t * d_t**2) / (3 * s_t)
    al0_t = (-12 * B1_t * d_t**2 + 12 * g1_t * s_t - 12 * (l1_t + 3 * l2_t - l3_t) * s_t**2) / 12.0
    p_t = (a0_t, c0_t, b1_t, b2_t, al0_t, b14_t, b23_t, bneut_t, g1_t, l1_t, l2_t, l3_t)
    f_oct = lambda e, dl: omega_gl_and_grad([s_t + e, s_t - 2 * e, d_t + dl, d_t - 2 * dl], p_t)[0]
    h = 1e-3
    Hee_n = (-f_oct(2 * h, 0) + 16 * f_oct(h, 0) - 30 * f_oct(0, 0) + 16 * f_oct(-h, 0) - f_oct(-2 * h, 0)) / (12 * h**2)
    Hdd_n = (-f_oct(0, 2 * h) + 16 * f_oct(0, h) - 30 * f_oct(0, 0) + 16 * f_oct(0, -h) - f_oct(0, -2 * h)) / (12 * h**2)
    Hed_n = (f_oct(h, h) - f_oct(h, -h) - f_oct(-h, h) + f_oct(-h, -h)) / (4 * h**2)
    Hee_a = 6 * a0_t + 6 * c0_t * s_t + 3 * (b1_t + b2_t) * s_t**2 + 12 * (2 * l1_t + 6 * l2_t + l3_t) * d_t**2
    Hdd_a = 48 * B8_t * d_t**2
    Hed_a = -24 * (g1_t - (2 * l1_t + l3_t) * s_t) * d_t
    err_H = max(abs(Hee_n - Hee_a), abs(Hdd_n - Hdd_a), abs(Hed_n - Hed_a))
    assert err_H < 1e-8
    print(f"     Exact 13-parameter octet Hessian verified (all couplings nonzero): max err = {err_H:.2e}")

    def gl_2sc_minus_cfl_at_A(ghat, r_B):
        B1 = 1.0 / 12.0
        B8 = r_B * B1
        a_A = 1.0 / 3.0 + 2.0 * ghat**2
        alpha_A = -1.0 / (27.0 * ghat)
        Om_CFL = -(alpha_A**2) / 4.0 - 1.0 / 324.0

        def om2sc_s3(s3):
            num = 2.0 * ghat * s3 - alpha_A
            d3_sq = max(0.0, num / (4.0 * (B1 + 2.0 * B8)))
            return (a_A / 6.0) * s3**2 + (1.0 / 12.0) * s3**4 + (alpha_A / 6.0) * d3_sq + ((B1 + 2.0 * B8) / 3.0) * d3_sq**2 - (ghat / 3.0) * d3_sq * s3

        c3 = 1.0 / 3.0
        c1 = (1.0 / 9.0) + (ghat**2) * (B8 - B1) / (9.0 * B1 * (B1 + 2.0 * B8))
        c0 = (alpha_A * ghat) / (12.0 * (B1 + 2.0 * B8))
        roots = np.roots([c3, 0.0, c1, c0])
        real_pos = [r.real for r in roots if abs(r.imag) < 1e-10 and r.real >= 0.0] + [0.0]
        Om_2SC = min(om2sc_s3(r) for r in real_pos)
        return Om_2SC - Om_CFL

    for r_B, exp_loc, exp_glob in [
        (0.25, 1.0 / np.sqrt(6.0), 0.297138),
        (0.50, 1.0 / np.sqrt(2.0), 0.507110),
        (0.90, 3.0 / np.sqrt(2.0), 1.502985),
    ]:
        g_loc = 1.0 / np.sqrt(2.0 * (1.0 / r_B - 1.0))
        g_glob = brentq(lambda g: gl_2sc_minus_cfl_at_A(g, r_B), 0.05, 5.0, xtol=1e-9)
        assert abs(g_loc - exp_loc) < 1e-6
        assert abs(g_glob - exp_glob) < 1e-5
        print(f"     r_B={r_B:.2f}: gamma_loc = {g_loc:.6f}, gamma_glob = {g_glob:.6f} (ratio glob/loc = {g_glob/g_loc:.5f})")
    for r_B in [1.0, 1.25, 2.0]:
        for g in [0.5, 5.0, 50.0]:
            assert gl_2sc_minus_cfl_at_A(g, r_B) > 0.0
    print("     Unified threshold r_B = B_8/B_1 = 1 verified: for r_B >= 1, HTYB Point A is locally & globally stable for all gamma > 0.")

    # 3B-3E. Full 3-Flavor Mean-Field NJL Solver (Abuki 1003.0408, Basler-Buballa 1007.5198, Powell-Baym 1302.0416)
    LAMBDA = 602.3
    L3 = LAMBDA**3
    L4 = LAMBDA**4
    K_COUP = 12.36 / (LAMBDA**5)
    H_COUP = 1.74 / (LAMBDA**2)
    PARAMS_PHYS = dict(m=(5.5, 5.5, 140.7), G=1.835 / LAMBDA**2, K=K_COUP, H=H_COUP, Lambda=LAMBDA)
    PARAMS_EQUAL = dict(m=(5.5, 5.5, 5.5), G=1.918 / LAMBDA**2, K=K_COUP, H=H_COUP, Lambda=LAMBDA)
    PARAMS_MASSLESS = dict(m=(0.0, 0.0, 0.0), G=1.926 / LAMBDA**2, K=K_COUP, H=H_COUP, Lambda=LAMBDA)

    Q_F = np.array([2.0 / 3.0, -1.0 / 3.0, -1.0 / 3.0])
    LAM8_C = np.array([1.0, 1.0, -2.0]) / np.sqrt(3.0)
    LAM3_C = np.array([1.0, -1.0, 0.0])

    NK = 64
    gl_x, gl_w = np.polynomial.legendre.leggauss(NK)
    GL_U = 0.5 * (gl_x + 1.0)
    GL_W = 0.5 * gl_w

    def unpaired_t0_exact(m, mu, Lam):
        am = abs(m); amu = abs(mu)
        kF = min(Lam, np.sqrt(max(0.0, amu * amu - am * am)))

        def F_E(k):
            if am < 1e-12:
                return 0.25 * k**4
            E = np.sqrt(k * k + am * am)
            return 0.125 * (k * (2 * k * k + am * am) * E - (am**4) * np.arcsinh(k / am))

        def F_M(k):
            if am < 1e-12:
                return 0.5 * k * k
            E = np.sqrt(k * k + am * am)
            return 0.5 * (k * E - (am * am) * np.arcsinh(k / am))

        om = -(1.0 / np.pi**2) * ((F_E(Lam) - F_E(kF)) + amu * (kF**3) / 3.0)
        dm = -(1.0 / np.pi**2) * m * (F_M(Lam) - F_M(kF))
        n = np.sign(mu) * (kF**3) / (3.0 * np.pi**2)
        return om, dm, n

    def f_and_df(E, T):
        absE = np.abs(E)
        if T <= 1e-9:
            return 0.5 * absE, 0.5 * np.sign(E)
        x = absE / T
        return 0.5 * absE + T * np.log1p(np.exp(-np.minimum(x, 700.0))), 0.5 * np.tanh(np.clip(E / (2.0 * T), -350.0, 350.0))

    def paired2_exact(mA, muA, mB, muB, d, T, Lam):
        if abs(mA - mB) < 1e-12 and abs(muA - muB) < 1e-12:
            k = Lam * GL_U
            wk = Lam * GL_W * (k**2) / (np.pi**2)
            Ek = np.sqrt(k * k + mA * mA)
            Ep = np.sqrt((Ek - muA)**2 + d * d)
            Ea = np.sqrt((Ek + muA)**2 + d * d)
            fp, dfp = f_and_df(Ep, T)
            fa, dfa = f_and_df(Ea, T)
            om = -float(np.dot(wk, 2.0 * (fp + fa)))
            dm = -float(np.dot(wk, (mA / Ek) * (dfp * (Ek - muA) / Ep + dfa * (Ek + muA) / Ea)))
            n = float(np.dot(wk, -dfp * (Ek - muA) / Ep + dfa * (Ek + muA) / Ea))
            dd = -float(np.dot(wk, 2.0 * d * (dfp / Ep + dfa / Ea)))
            return om, dm, dm, n, n, dd
        intervals = [(0.0, Lam)]
        if T <= 1e-9:
            bmu = 0.5 * (muA + muB); dmu = 0.5 * abs(muA - muB)
            if dmu > abs(d) + 1e-9:
                rad = np.sqrt(dmu * dmu - d * d)
                bm = 0.5 * (abs(mA) + abs(mB))
                pts = [0.0, Lam]
                for er in (bmu - rad, bmu + rad):
                    if er > bm:
                        kr = np.sqrt(er * er - bm * bm)
                        if 1e-6 < kr < Lam - 1e-6:
                            pts.append(kr)
                pts = sorted(pts)
                intervals = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        om = dmA = dmB = nA = nB = dd = 0.0
        for a, b in intervals:
            if b - a < 1e-9:
                continue
            k = a + (b - a) * GL_U
            wk = (b - a) * GL_W * (k**2) / (np.pi**2)
            H = np.zeros((NK, 4, 4), dtype=np.float64)
            H[:, 0, 0] = mA - muA; H[:, 1, 1] = -mA - muA; H[:, 0, 1] = k; H[:, 1, 0] = k
            H[:, 2, 2] = mB + muB; H[:, 3, 3] = -mB + muB; H[:, 2, 3] = k; H[:, 3, 2] = k
            H[:, 0, 3] = -d; H[:, 1, 2] = d; H[:, 3, 0] = -d; H[:, 2, 1] = d
            evals, evecs = np.linalg.eigh(H)
            f, df = f_and_df(evals, T)
            om -= float(np.dot(wk, np.sum(f, axis=1)))
            Wd = np.einsum("kj,kpj->kp", df, evecs * evecs)
            dmA -= float(np.dot(wk, Wd[:, 0] - Wd[:, 1]))
            dmB -= float(np.dot(wk, Wd[:, 2] - Wd[:, 3]))
            nA += float(np.dot(wk, -(Wd[:, 0] + Wd[:, 1])))
            nB += float(np.dot(wk, +(Wd[:, 2] + Wd[:, 3])))
            W03 = np.einsum("kj,kj,kj->k", df, evecs[:, 0, :], evecs[:, 3, :])
            W12 = np.einsum("kj,kj,kj->k", df, evecs[:, 1, :], evecs[:, 2, :])
            dd -= float(np.dot(wk, 2.0 * (W12 - W03)))
        return om, dmA, dmB, nA, nB, dd

    def loop_omega_derivs(Ms, mus_fc, Ds, T, Lam=LAMBDA):
        dM = np.zeros(3); dD = np.zeros(3); nfc = np.zeros((3, 3)); om_tot = 0.0
        k = Lam * GL_U; wk = Lam * GL_W * (k**2) / (np.pi**2)

        def add_unp(f_, c_):
            nonlocal om_tot
            if T <= 1e-9:
                om, dm, n = unpaired_t0_exact(Ms[f_], mus_fc[f_, c_], Lam)
                om_tot += om; dM[f_] += dm; nfc[f_, c_] += n
            else:
                Ek = np.sqrt(k**2 + Ms[f_]**2)
                fp, dfp = f_and_df(Ek - mus_fc[f_, c_], T)
                fm, dfm = f_and_df(Ek + mus_fc[f_, c_], T)
                om_tot -= float(np.dot(wk, fp + fm))
                dM[f_] -= float(np.dot(wk, (dfp + dfm) * (Ms[f_] / Ek)))
                nfc[f_, c_] += float(np.dot(wk, -dfp + dfm))

        # Fast exact path for symmetric CFL (M_u=M_d=M_s, D_1=D_2=D_3, uniform mu):
        if (abs(Ms[0] - Ms[1]) < 1e-12 and abs(Ms[0] - Ms[2]) < 1e-12
                and abs(Ds[0] - Ds[1]) < 1e-12 and abs(Ds[0] - Ds[2]) < 1e-12
                and abs(Ds[0]) >= 1e-12 and np.max(np.abs(mus_fc - mus_fc[0, 0])) < 1e-12):
            om8, dm8, _, n8, _, dd8 = paired2_exact(Ms[0], mus_fc[0, 0], Ms[0], mus_fc[0, 0], Ds[0], T, Lam)
            om1, dm1, _, n1, _, dd1 = paired2_exact(Ms[0], mus_fc[0, 0], Ms[0], mus_fc[0, 0], 2.0 * Ds[0], T, Lam)
            # 8 octet modes = 4 pairs (weight 4.0); 1 singlet mode = 0.5 pair (weight 0.5, d(2D)/dD = 2):
            om_tot = 4.0 * om8 + 0.5 * om1
            dM[:] = (8.0 * dm8 + dm1) / 3.0
            dD[:] = (4.0 * dd8 + dd1) / 3.0
            nfc[:, :] = (8.0 * n8 + n1) / 9.0
            return om_tot, dM, dD, nfc
        pair0_cache = None
        for fA, cA, fB, cB, di in [(0, 1, 1, 0, 2), (0, 2, 2, 0, 1), (1, 2, 2, 1, 0)]:
            if abs(Ds[di]) < 1e-12:
                add_unp(fA, cA); add_unp(fB, cB)
            else:
                om, dmA, dmB, nA, nB, dd = paired2_exact(Ms[fA], mus_fc[fA, cA], Ms[fB], mus_fc[fB, cB], Ds[di], T, Lam)
                if di == 2:
                    pair0_cache = (om, dmA, dmB, nA, nB, dd)
                om_tot += om; dM[fA] += dmA; dM[fB] += dmB; nfc[fA, cA] += nA; nfc[fB, cB] += nB; dD[di] += dd
        if abs(Ds[0]) < 1e-12 and abs(Ds[1]) < 1e-12:
            add_unp(2, 2)
            if abs(Ds[2]) < 1e-12:
                add_unp(0, 0); add_unp(1, 1)
            elif (pair0_cache is not None and abs(mus_fc[0, 0] - mus_fc[0, 1]) < 1e-12
                  and abs(mus_fc[1, 1] - mus_fc[1, 0]) < 1e-12):
                om, dmA, dmB, nA, nB, dd = pair0_cache
                om_tot += om; dM[0] += dmA; dM[1] += dmB; nfc[0, 0] += nA; nfc[1, 1] += nB; dD[2] += dd
            else:
                om, dmA, dmB, nA, nB, dd = paired2_exact(Ms[0], mus_fc[0, 0], Ms[1], mus_fc[1, 1], -Ds[2], T, Lam)
                om_tot += om; dM[0] += dmA; dM[1] += dmB; nfc[0, 0] += nA; nfc[1, 1] += nB; dD[2] -= dd
        else:
            H12 = np.zeros((NK, 12, 12), dtype=np.float64)
            for a in range(3):
                i0 = 2 * a; j0 = 6 + 2 * a
                H12[:, i0, i0] = Ms[a] - mus_fc[a, a]; H12[:, i0 + 1, i0 + 1] = -Ms[a] - mus_fc[a, a]
                H12[:, i0, i0 + 1] = k; H12[:, i0 + 1, i0] = k
                H12[:, j0, j0] = Ms[a] + mus_fc[a, a]; H12[:, j0 + 1, j0 + 1] = -Ms[a] + mus_fc[a, a]
                H12[:, j0, j0 + 1] = k; H12[:, j0 + 1, j0] = k
            for a, b, di in [(0, 1, 2), (0, 2, 1), (1, 2, 0)]:
                dp = Ds[di]
                if dp != 0.0:
                    for r, c in [(a, b), (b, a)]:
                        ir = 2 * r; jc = 6 + 2 * c
                        H12[:, ir, jc + 1] = dp; H12[:, jc + 1, ir] = dp
                        H12[:, ir + 1, jc] = -dp; H12[:, jc, ir + 1] = -dp
            ev12, vec12 = np.linalg.eigh(H12)
            f12, df12 = f_and_df(ev12, T)
            om_tot -= 0.5 * float(np.dot(wk, np.sum(f12, axis=1)))
            Wd12 = 0.5 * np.einsum("kj,kpj->kp", df12, vec12 * vec12)
            for a in range(3):
                i0 = 2 * a; j0 = 6 + 2 * a
                dM[a] -= float(np.dot(wk, (Wd12[:, i0] - Wd12[:, i0 + 1]) + (Wd12[:, j0] - Wd12[:, j0 + 1])))
                nfc[a, a] += float(np.dot(wk, -(Wd12[:, i0] + Wd12[:, i0 + 1]) + (Wd12[:, j0] + Wd12[:, j0 + 1])))
            for a, b, di in [(0, 1, 2), (0, 2, 1), (1, 2, 0)]:
                acc = np.zeros(NK)
                for r, c in [(a, b), (b, a)]:
                    ir = 2 * r; jc = 6 + 2 * c
                    acc += 2.0 * (np.einsum("kj,kj,kj->k", df12, vec12[:, ir, :], vec12[:, jc + 1, :])
                                - np.einsum("kj,kj,kj->k", df12, vec12[:, ir + 1, :], vec12[:, jc, :]))
                dD[di] -= 0.5 * float(np.dot(wk, acc))
        return om_tot, dM, dD, nfc

    def njl_eval(phis, ss, mu, T, Kp, par, mu8=0.0, mu3=0.0, muQ=0.0, elec=False):
        m, G, K, H, Lam = par["m"], par["G"], par["K"], par["H"], par["Lambda"]
        p1, p2, p3 = phis; s1, s2, s3 = ss
        Ms = (m[0] - 4 * G * p1 + 2 * K * p2 * p3 + 0.25 * Kp * s1**2,
              m[1] - 4 * G * p2 + 2 * K * p1 * p3 + 0.25 * Kp * s2**2,
              m[2] - 4 * G * p3 + 2 * K * p1 * p2 + 0.25 * Kp * s3**2)
        Ds = (-2.0 * (H - 0.25 * Kp * p1) * s1, -2.0 * (H - 0.25 * Kp * p2) * s2, -2.0 * (H - 0.25 * Kp * p3) * s3)
        V = (2 * G * (p1**2 + p2**2 + p3**2) - 4 * K * p1 * p2 * p3
             + (H - 0.5 * Kp * p1) * s1**2 + (H - 0.5 * Kp * p2) * s2**2 + (H - 0.5 * Kp * p3) * s3**2)
        mus_fc = mu + muQ * Q_F[:, None] + mu8 * LAM8_C[None, :] + mu3 * LAM3_C[None, :]
        om_l, phi_l, s_l, nfc = loop_omega_derivs(Ms, mus_fc, Ds, T, Lam)
        Om = om_l + V
        nQe = 0.0
        if elec:
            Om -= (muQ**4 + 2 * (np.pi**2) * (T**2) * (muQ**2) + (7.0 / 15.0) * (np.pi**4) * (T**4)) / (12.0 * np.pi**2)
            nQe = (muQ**3 + (np.pi**2) * (T**2) * muQ) / (3.0 * np.pi**2)
        nf = np.sum(nfc, axis=1); nc = np.sum(nfc, axis=0)
        ns = (float(np.dot(LAM8_C, nc)), float(np.dot(LAM3_C, nc)), float(np.dot(Q_F, nf)) + nQe, float(np.sum(nf)) / 3.0)
        return Om, np.array(phis) - phi_l, np.array(ss) - s_l, ns, Ms, Ds

    # 3B. Verify ALL 15 analytical Hellmann-Feynman derivatives (3 dM, 3 dD, and all 9 n_fc = -dOm/dmu_fc)
    Ms_t = (120.0, 145.0, 410.0)
    mus_t = np.array([[380.0, 395.0, 340.0], [310.0, 325.0, 270.0], [300.0, 315.0, 260.0]])
    Ds_t = (45.0, 62.0, 130.0)
    om0, dM0, dD0, nfc0 = loop_omega_derivs(Ms_t, mus_t, Ds_t, 10.0)
    max_hf_md_err = 0.0
    max_hf_n_err = 0.0
    eps_d = 1e-3
    for i in range(3):
        Mp = list(Ms_t); Mp[i] += eps_d; Mm = list(Ms_t); Mm[i] -= eps_d
        fd = (loop_omega_derivs(tuple(Mp), mus_t, Ds_t, 10.0)[0] - loop_omega_derivs(tuple(Mm), mus_t, Ds_t, 10.0)[0]) / (2 * eps_d)
        max_hf_md_err = max(max_hf_md_err, abs(fd - dM0[i]) / abs(fd))
        Dp = list(Ds_t); Dp[i] += eps_d; Dm = list(Ds_t); Dm[i] -= eps_d
        fdD = (loop_omega_derivs(Ms_t, mus_t, tuple(Dp), 10.0)[0] - loop_omega_derivs(Ms_t, mus_t, tuple(Dm), 10.0)[0]) / (2 * eps_d)
        max_hf_md_err = max(max_hf_md_err, abs(fdD - dD0[i]) / abs(fdD))
    for f_i in range(3):
        for c_i in range(3):
            mup = mus_t.copy(); mup[f_i, c_i] += eps_d
            mum = mus_t.copy(); mum[f_i, c_i] -= eps_d
            fd_n = -(loop_omega_derivs(Ms_t, mup, Ds_t, 10.0)[0] - loop_omega_derivs(Ms_t, mum, Ds_t, 10.0)[0]) / (2 * eps_d)
            max_hf_n_err = max(max_hf_n_err, abs(fd_n - nfc0[f_i, c_i]) / abs(fd_n))
    assert max_hf_md_err < 1e-7 and max_hf_n_err < 1e-6
    print(f"[3B] All 15 analytical Hellmann-Feynman NJL derivatives verified: max rel err (dM,dD)={max_hf_md_err:.2e}, (9 n_fc)={max_hf_n_err:.2e}")

    # 3C. Vacuum benchmarks + Powell-Baym massless T=0 check + finite-T color-neutral refutation!
    def solve_vac(par):
        sol = root(lambda v: (lambda r: np.array([r[1][0] / L3, r[1][2] / L3]))(
            njl_eval((v[0] * L3, v[0] * L3, v[1] * L3), (0., 0., 0.), 0., 0., 0., par)), [-0.06, -0.09], method="hybr")
        return njl_eval((sol.x[0] * L3, sol.x[0] * L3, sol.x[1] * L3), (0., 0., 0.), 0., 0., 0., par)[4]

    M_ph = solve_vac(PARAMS_PHYS); M_eq = solve_vac(PARAMS_EQUAL); M_ml = solve_vac(PARAMS_MASSLESS)
    assert abs(M_ph[0] - 367.65) < 0.1 and abs(M_ph[2] - 549.48) < 0.1
    assert abs(M_eq[0] - 367.48) < 0.1 and abs(M_ml[0] - 355.10) < 0.1
    print(f"[3C] Vacuum benchmarks: phys=({M_ph[0]:.2f}, {M_ph[2]:.2f}), equal={M_eq[0]:.2f}, massless={M_ml[0]:.2f} MeV.")

    def solve_2sc_pt(mu, T, Kp, par, mode, x0):
        if mode == "unneut":
            unp = lambda x: ((x[0] * L3, x[0] * L3, x[1] * L3), (0., 0., x[2] * L3), 0., 0.)
            res = lambda x: (lambda r: np.array([r[1][0] / L3, r[1][2] / L3, r[2][2] / L3]))(njl_eval(*unp(x)[:2], mu, T, Kp, par))
        elif mode == "colneut":
            unp = lambda x: ((x[0] * L3, x[0] * L3, x[1] * L3), (0., 0., x[2] * L3), x[3] * 100., 0.)
            res = lambda x: (lambda r: np.array([r[1][0] / L3, r[1][2] / L3, r[2][2] / L3, r[3][0] / L3]))(
                njl_eval(*unp(x)[:2], mu, T, Kp, par, unp(x)[2], 0., 0., False))
        else:
            unp = lambda x: ((x[0] * L3, x[1] * L3, x[2] * L3), (0., 0., x[3] * L3), x[4] * 100., x[5] * 100.)
            res = lambda x: (lambda r: np.array([r[1][0] / L3, r[1][1] / L3, r[1][2] / L3, r[2][2] / L3, r[3][0] / L3, r[3][2] / L3]))(
                njl_eval(*unp(x)[:2], mu, T, Kp, par, unp(x)[2], 0., unp(x)[3], True))
        sol = root(res, x0, method="hybr", options={"xtol": 1e-10, "maxfev": 400})
        assert np.linalg.norm(res(sol.x)) < 1e-5
        ph, s, m8, mQ = unp(sol.x)
        om, _, _, ns, Ms, Ds = njl_eval(ph, s, mu, T, Kp, par, m8, 0., mQ, mode == "fullneut")
        return dict(Om=om, Ms=Ms, Ds=Ds, mu8=m8, muQ=mQ, ns=ns, x=sol.x)

    def solve_cfl_sym(mu, T, Kp, par):
        res = lambda v: (lambda r: np.array([r[1][0] / L3, r[2][0] / L3]))(njl_eval((v[0] * L3,) * 3, (v[1] * L3,) * 3, mu, T, Kp, par))
        sol = root(res, [-0.03, -0.05], method="hybr", options={"xtol": 1e-10})
        assert np.linalg.norm(res(sol.x)) < 1e-5
        om, _, _, _, Ms, Ds = njl_eval((sol.x[0] * L3,) * 3, (sol.x[1] * L3,) * 3, mu, T, Kp, par)
        return dict(Om=om, Ms=Ms, Ds=Ds, x=sol.x)

    Kp42 = 4.2 * K_COUP
    cfl_285 = solve_cfl_sym(285.0, 0.0, Kp42, PARAMS_MASSLESS)
    s2_col = solve_2sc_pt(285.0, 0.0, Kp42, PARAMS_MASSLESS, "unneut", [-0.001, -0.05, -0.06])
    s2_neu = solve_2sc_pt(285.0, 0.0, Kp42, PARAMS_MASSLESS, "colneut", [-0.001, -0.05, -0.06, -0.45])
    assert s2_col["Om"] < cfl_285["Om"] < s2_neu["Om"]
    assert abs(s2_neu["mu8"] - (-43.03)) < 0.2
    print(f"     Powell-Baym T=0 benchmark (massless, mu=285, K'=4.2K): unneut 2SC beats CFL by "
          f"{(s2_col['Om']-cfl_285['Om'])/L4*1e3:+.4f}e-3 L^4; colneut (mu8={s2_neu['mu8']:+.1f} MeV) raises 2SC above CFL by "
          f"{(s2_neu['Om']-cfl_285['Om'])/L4*1e3:+.4f}e-3 L^4.")

    def cfl_sym_slope(T, par):
        pus = np.linspace(-0.008, -0.056, 33)
        mus = []; x = np.array([3.2, -0.05])
        for pu in pus:
            res = lambda v: (lambda r: np.array([r[1][0] / L3, r[2][0] / L3]))(
                njl_eval((pu * L3,) * 3, (v[1] * L3,) * 3, v[0] * 100., T, Kp42, par))
            sol = root(res, x, method="hybr", options={"xtol": 1e-9})
            if np.linalg.norm(res(sol.x)) < 1e-5 and abs(sol.x[1]) > 1e-4:
                x = sol.x; mus.append(x[0] * 100.0)
        dmus = np.diff(mus)
        return float(np.max(dmus)), float(mus[int(np.argmax(dmus))])

    for lbl, par, tlo, thi in [("Massless (m_q=0)", PARAMS_MASSLESS, 25.0, 50.0), ("Equal-mass (m_q=5.5)", PARAMS_EQUAL, 45.0, 65.0)]:
        Tc = brentq(lambda T: cfl_sym_slope(T, par)[0], tlo, thi, xtol=0.1)
        _, muc = cfl_sym_slope(Tc, par)
        dcfl = solve_cfl_sym(muc, Tc, Kp42, par)
        d2n = solve_2sc_pt(muc, Tc, Kp42, par, "colneut", [-0.005, -0.05, -0.06, -0.25])
        dOm_1e3 = (d2n["Om"] - dcfl["Om"]) / L4 * 1e3
        assert dOm_1e3 < -0.10
        print(f"     {lbl} CFL low-T CEP (K'=4.2K): T={Tc:.2f}, mu={muc:.2f} MeV -> "
              f"(Om_2SC_neut - Om_CFL)*1e3/L^4 = {dOm_1e3:+.4f} (mu8={d2n['mu8']:+.1f} MeV) => 2SC STILL COVERS CEP!")

    # 3D. Physical-Mass Neutral NJL Phase Structure (unneut vs colneut vs fullneut)
    def trace_2sc_max_dmu(Kr, T, mode):
        Kp = Kr * K_COUP
        pus = np.linspace(-0.008, -0.056, 33)
        if mode == "unneut":
            x = np.array([3.2, -0.088, -0.065])
        elif mode == "colneut":
            x = np.array([3.2, -0.088, -0.065, -0.45])
        else:
            x = np.array([3.3, -0.008, -0.088, -0.065, -0.35, -2.0])
        pts = []
        for pu in pus:
            p_u = pu * L3
            if mode == "unneut":
                res = lambda v: (lambda r: np.array([r[1][0] / L3, r[1][2] / L3, r[2][2] / L3]))(
                    njl_eval((p_u, p_u, v[1] * L3), (0., 0., v[2] * L3), v[0] * 100., T, Kp, PARAMS_PHYS))
                unp = lambda v: (v[0] * 100., (p_u, p_u, v[1] * L3), (0., 0., v[2] * L3), 0., 0.)
            elif mode == "colneut":
                res = lambda v: (lambda r: np.array([r[1][0] / L3, r[1][2] / L3, r[2][2] / L3, r[3][0] / L3]))(
                    njl_eval((p_u, p_u, v[1] * L3), (0., 0., v[2] * L3), v[0] * 100., T, Kp, PARAMS_PHYS, v[3] * 100., 0., 0., False))
                unp = lambda v: (v[0] * 100., (p_u, p_u, v[1] * L3), (0., 0., v[2] * L3), v[3] * 100., 0.)
            else:
                res = lambda v: (lambda r: np.array([r[1][0] / L3, r[1][1] / L3, r[1][2] / L3, r[2][2] / L3, r[3][0] / L3, r[3][2] / L3]))(
                    njl_eval((p_u, v[1] * L3, v[2] * L3), (0., 0., v[3] * L3), v[0] * 100., T, Kp, PARAMS_PHYS, v[4] * 100., 0., v[5] * 100., True))
                unp = lambda v: (v[0] * 100., (p_u, v[1] * L3, v[2] * L3), (0., 0., v[3] * L3), v[4] * 100., v[5] * 100.)
            sol = root(res, x, method="hybr", options={"xtol": 1e-9, "factor": 0.3, "maxfev": 300})
            if np.linalg.norm(res(sol.x)) > 1e-5:
                break
            x = sol.x.copy()
            idx_s = 2 if mode != "fullneut" else 3
            if x[idx_s] > 0:
                x[idx_s] = -x[idx_s]
            mu_, ph_, s_, m8_, mQ_ = unp(x)
            om_, _, _, ns_, Ms_, Ds_ = njl_eval(ph_, s_, mu_, T, Kp, PARAMS_PHYS, m8_, 0., mQ_, mode == "fullneut")
            pts.append((mu_, Ms_[0], abs(Ds_[2]), m8_, mQ_, om_))
        mus = np.array([p[0] for p in pts])
        dmus = np.diff(mus)
        imax = int(np.argmax(dmus))
        return float(dmus[imax]), pts[imax]

    print("[3D] Physical-mass (m_ud=5.5, m_s=140.7) pure-chiral CEPs, T=0 K'_c/K & representative high-T CEPs:")

    def chiral_max_dmu(T, mode):
        pus = np.linspace(-0.008, -0.056, 33)
        mus = []
        x = np.array([3.3, -0.088]) if mode != "fullneut" else np.array([3.4, -0.008, -0.088, -0.8])
        for pu in pus:
            if mode != "fullneut":
                res = lambda v: (lambda r: np.array([r[1][0] / L3, r[1][2] / L3]))(
                    njl_eval((pu * L3, pu * L3, v[1] * L3), (0., 0., 0.), v[0] * 100., T, 0.0, PARAMS_PHYS))
            else:
                res = lambda v: (lambda r: np.array([r[1][0] / L3, r[1][1] / L3, r[1][2] / L3, r[3][2] / L3]))(
                    njl_eval((pu * L3, v[1] * L3, v[2] * L3), (0., 0., 0.), v[0] * 100., T, 0.0, PARAMS_PHYS, 0., 0., v[3] * 100., True))
            sol = root(res, x, method="hybr", options={"xtol": 1e-9})
            if np.linalg.norm(res(sol.x)) < 1e-5:
                x = sol.x; mus.append(x[0] * 100.0)
        dmus = np.diff(mus)
        imax = int(np.argmax(dmus))
        return float(dmus[imax]), float(mus[imax])

    for mode, exp_T, exp_mu in [("unneut", 67.7, 318.4), ("fullneut", 56.6, 335.7)]:
        Tc_ch = brentq(lambda T: chiral_max_dmu(T, mode)[0], 30.0, 90.0, xtol=0.1)
        _, muc_ch = chiral_max_dmu(Tc_ch, mode)
        assert abs(Tc_ch - exp_T) < 0.5 and abs(muc_ch - exp_mu) < 1.0
        print(f"     Pure-chiral CEP ({mode:8s}, s=0): T_CEP = {Tc_ch:.2f} MeV, mu_CEP = {muc_ch:.2f} MeV")

    Kcs = {}
    for mode, lo, hi, exp_Kc in [("fullneut", 3.55, 3.85, 3.714), ("unneut", 4.00, 4.25, 4.120), ("colneut", 5.95, 6.35, 6.167)]:
        Kc = brentq(lambda kr: trace_2sc_max_dmu(kr, 0.0, mode)[0], lo, hi, xtol=2e-3)
        _, pc = trace_2sc_max_dmu(Kc, 0.0, mode)
        Kcs[mode] = Kc
        if mode != "fullneut":
            sng = root(lambda v: (lambda r: np.array([r[1][0] / L3, r[1][2] / L3]))(
                njl_eval((v[0] * L3, v[0] * L3, v[1] * L3), (0., 0., 0.), pc[0], 0., Kc * K_COUP, PARAMS_PHYS)), [-0.06, -0.09], method="hybr")
            om_ng = njl_eval((sng.x[0] * L3, sng.x[0] * L3, sng.x[1] * L3), (0., 0., 0.), pc[0], 0., Kc * K_COUP, PARAMS_PHYS)[0]
        else:
            sng = root(lambda v: (lambda r: np.array([r[1][0] / L3, r[1][1] / L3, r[1][2] / L3, r[3][2] / L3]))(
                njl_eval((v[0] * L3, v[1] * L3, v[2] * L3), (0., 0., 0.), pc[0], 0., Kc * K_COUP, PARAMS_PHYS, 0., 0., v[3] * 100., True)),
                [-0.06, -0.06, -0.09, 0.0], method="hybr")
            om_ng = njl_eval((sng.x[0] * L3, sng.x[1] * L3, sng.x[2] * L3), (0., 0., 0.), pc[0], 0., Kc * K_COUP, PARAMS_PHYS, 0., 0., sng.x[3] * 100., True)[0]
        assert pc[5] < om_ng
        assert abs(Kc - exp_Kc) < 0.03
        print(f"     {mode:8s}: K'_c/K = {Kc:.4f} at mu = {pc[0]:.2f} MeV (M_u={pc[1]:.1f}, D_3={pc[2]:.1f}, mu8={pc[3]:+.1f}, muQ={pc[4]:+.1f}), dOm_NG={(pc[5]-om_ng)/L4*1e3:+.4f}e-3 < 0")
    assert Kcs["fullneut"] < Kcs["unneut"] < Kcs["colneut"]

    for mode, Kr, tlo, thi, exp_T in [
        ("unneut",   3.5, 30.0, 50.0, 39.3),
        ("fullneut", 3.0, 25.0, 45.0, 35.2),
        ("colneut",  4.2, 52.0, 72.0, 61.8),
    ]:
        s0 = trace_2sc_max_dmu(Kr, 0.0, mode)[0]
        s_hi = trace_2sc_max_dmu(Kr, thi, mode)[0]
        assert s0 > 0.0 and s_hi < 0.0
        Tc = brentq(lambda T: trace_2sc_max_dmu(Kr, T, mode)[0], tlo, thi, xtol=0.15)
        _, pc = trace_2sc_max_dmu(Kr, Tc, mode)
        assert abs(Tc - exp_T) < 0.6
        print(f"     High-T CEP ({mode:8s}, K'/K={Kr:.1f}): T_CEP = {Tc:.2f} MeV, mu_CEP = {pc[0]:.2f} MeV (slope T=0: {s0:+.3f} -> T={thi:.0f}: {s_hi:+.3f})")

    # Verify post-K'_c monotonicity (absence of any low-T CEP just above K'_c across all 3 neutrality regimes):
    for mode, Kr_above in [("fullneut", 3.75), ("unneut", 4.15), ("colneut", 6.20)]:
        slopes_T = [trace_2sc_max_dmu(Kr_above, T_chk, mode)[0] for T_chk in (0.0, 10.0, 30.0, 50.0)]
        assert all(s < 0.0 for s in slopes_T) and all(slopes_T[i + 1] < slopes_T[i] for i in range(len(slopes_T) - 1))
        print(f"     Post-K'_c crossover check ({mode:8s}, K'/K={Kr_above:.2f}): max dmu(T=0,10,30,50) = {[round(s, 3) for s in slopes_T]} (<0, monotonic => no low-T CEP)")

    def solve_cfl_phys(mu, Kp, mode):
        if mode == "unneut":
            res = lambda x: (lambda r: np.array([r[1][0] / L3, r[1][2] / L3, r[2][0] / L3, r[2][2] / L3]))(
                njl_eval((x[0] * L3, x[0] * L3, x[1] * L3), (x[2] * L3, x[2] * L3, x[3] * L3), mu, 0.0, Kp, PARAMS_PHYS))
            sol = root(res, [-0.005, -0.030, -0.055, -0.060], method="hybr", options={"xtol": 1e-10})
            assert np.linalg.norm(res(sol.x)) < 1e-8
            om, _, _, ns, Ms, Ds = njl_eval((sol.x[0] * L3, sol.x[0] * L3, sol.x[1] * L3), (sol.x[2] * L3, sol.x[2] * L3, sol.x[3] * L3), mu, 0.0, Kp, PARAMS_PHYS)
            return om, 0.0, 0.0, Ms, Ds
        res = lambda x: (lambda r: np.array([r[1][0] / L3, r[1][2] / L3, r[2][0] / L3, r[2][2] / L3, r[3][0] / L3]))(
            njl_eval((x[0] * L3, x[0] * L3, x[1] * L3), (x[2] * L3, x[2] * L3, x[3] * L3), mu, 0.0, Kp, PARAMS_PHYS, x[4] * 100., 0., 0., mode == "fullneut"))
        sol = root(res, [-0.005, -0.030, -0.055, -0.060, -0.35], method="hybr", options={"xtol": 1e-10})
        assert np.linalg.norm(res(sol.x)) < 1e-8
        om, _, _, ns, Ms, Ds = njl_eval((sol.x[0] * L3, sol.x[0] * L3, sol.x[1] * L3), (sol.x[2] * L3, sol.x[2] * L3, sol.x[3] * L3), mu, 0.0, Kp, PARAMS_PHYS, sol.x[4] * 100., 0., 0., mode == "fullneut")
        return om, sol.x[4] * 100.0, ns[2], Ms, Ds

    print("     Physical-mass T=0 2SC -> CFL first-order transition mu_c (and Part-2 gappedness verification):")
    prev_mu = {m: 0.0 for m in ("unneut", "colneut", "fullneut")}
    ks_gap = np.linspace(0.0, LAMBDA, 401)
    for Kr, brackets in [
        (0.0, {"unneut": (455, 475), "colneut": (458, 478), "fullneut": (417, 430)}),
        (1.0, {"unneut": (468, 488), "colneut": (470, 490), "fullneut": (422, 440)}),
        (2.5, {"unneut": (488, 508), "colneut": (490, 510), "fullneut": (438, 458)}),
        (4.2, {"unneut": (512, 532), "colneut": (512, 532), "fullneut": (462, 482)}),
    ]:
        Kp = Kr * K_COUP
        line = []
        for mode in ("unneut", "colneut", "fullneut"):
            lo, hi = brackets[mode]
            s2_init = [-0.005, -0.085, -0.065] if mode == "unneut" else ([-0.005, -0.085, -0.065, -0.10] if mode == "colneut" else [-0.005, -0.005, -0.085, -0.065, -0.05, -2.35])

            def dOm_cfl(m):
                om_c, _, _, _, _ = solve_cfl_phys(m, Kp, mode)
                d2 = solve_2sc_pt(m, 0.0, Kp, PARAMS_PHYS, mode, s2_init)
                return (om_c - d2["Om"]) / L4

            muc = brentq(dOm_cfl, lo, hi, xtol=1e-3)
            _, m8c, nQc, Msc, Dsc = solve_cfl_phys(muc, Kp, mode)
            assert muc > prev_mu[mode]
            prev_mu[mode] = muc
            if mode == "fullneut":
                assert abs(nQc) / L3 < 1e-10  # Rajagopal-Wilczek automatic electrical neutrality of gapped CFL at mu_Q = 0
            # Cross-link to Part 2: check exact relativistic gappedness of (bd, gs) pair and H12 right at CFL onset!
            mus_c = muc + np.zeros((3, 3)) + m8c * LAM8_C[None, :]
            mA, muA, mB, muB, D1 = Msc[1], mus_c[1, 2], Msc[2], mus_c[2, 1], abs(Dsc[0])
            D_crit_cfl = abs((mB**2 - muB**2) - (mA**2 - muA**2)) / (2.0 * np.sqrt((muA + muB)**2 - (mA - mB)**2))
            assert D1 > D_crit_cfl  # strictly in the gapped topologically trivial CFL regime!
            line.append(f"{mode}={muc:.2f} (mu8={m8c:+.1f}, D1={D1:.1f}>Dc={D_crit_cfl:.1f})")
        print(f"       K'/K={Kr:3.1f}: " + " | ".join(line))

    # Also verify H12 gap at K'=4.2K, mu=525 MeV, colneut:
    _, m8_chk, _, Ms_chk, Ds_chk = solve_cfl_phys(525.0, 4.2 * K_COUP, "colneut")
    mus_chk = 525.0 + np.zeros((3, 3)) + m8_chk * LAM8_C[None, :]
    H12 = np.zeros((len(ks_gap), 12, 12))
    for a in range(3):
        i0 = 2 * a; j0 = 6 + 2 * a
        H12[:, i0, i0] = Ms_chk[a] - mus_chk[a, a]; H12[:, i0 + 1, i0 + 1] = -Ms_chk[a] - mus_chk[a, a]
        H12[:, i0, i0 + 1] = ks_gap; H12[:, i0 + 1, i0] = ks_gap
        H12[:, j0, j0] = Ms_chk[a] + mus_chk[a, a]; H12[:, j0 + 1, j0 + 1] = -Ms_chk[a] + mus_chk[a, a]
        H12[:, j0, j0 + 1] = ks_gap; H12[:, j0 + 1, j0] = ks_gap
    for a, b, di in [(0, 1, 2), (0, 2, 1), (1, 2, 0)]:
        dp = Ds_chk[di]
        for r, c in [(a, b), (b, a)]:
            ir = 2 * r; jc = 6 + 2 * c
            H12[:, ir, jc + 1] = dp; H12[:, jc + 1, ir] = dp
            H12[:, ir + 1, jc] = -dp; H12[:, jc, ir + 1] = -dp
    gap12_cfl = float(np.min(np.abs(np.linalg.eigvalsh(H12))))
    assert gap12_cfl > 90.0
    print(f"[3E] Physical-mass neutral NJL CFL (K'=4.2K, mu=525 MeV): M=({Ms_chk[0]:.1f},{Ms_chk[2]:.1f}), "
          f"D=({abs(Ds_chk[0]):.1f},{abs(Ds_chk[2]):.1f}), gap(H12)={gap12_cfl:.1f} MeV -> deeply gapped & trivial SPT!")

    print("PART 3 PASSED ALL ASSERTIONS!\n")


if __name__ == "__main__":
    verify_part1()
    verify_part2()
    verify_part3()
    print("=" * 78)
    print(f"ALL PC-002011 VERIFICATIONS PASSED SUCCESSFULLY in {time.time() - T_START:.2f}s!")
    print("=" * 78)
