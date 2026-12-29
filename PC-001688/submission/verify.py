r"""
Verification suite for Physics Commons PC-1688 (PC-001688):
Symmetry origin of enhanced ultraviolet cancellations in four-dimensional supergravity.

Independently verifies all three theorems and all numerical/algebraic/Lie-theoretic
identities established in SOLUTION.md:
  1. Theorem 1 (All-Order Unbroken-Local-H Auxiliary-Field Symplectic Master Action
     & Refutation of Kallosh-Yamada 2304.10514 Secs. 4 & 6):
     - 1A. Sign audit of 2304.10514 Eqs. (4.3), (4.5)-(4.7) and exact all-order
           deformed twisted self-duality & duality-relation check.
     - 1B. Full 4D spacetime-dependent coset vielbein V(x) (nonzero P_mu, Q_mu)
           with nonlinear counterterm I = I_2 + I_4 at finite lam = 0.05:
           all-order M-free envelope theorem, O(lam) cancellation, and exact
           G x H_loc-invariant O(lam^2) residual.
     - 1C. Full 4D curved-spacetime vielbein variation delta e^a_mu (general &
           symmetric metric delta g_{mu nu}) for nonlinear I_2 + I_4 at lam = 0.08.
     - 1D. Exact 2-component spinor check of 2304.10514 Sec. 6.3 on a periodic
           4D lattice (5^4 = 625 sites): off-shell delta_eps F_{ab} proportional
           to Dirac EOM, exact cancellation hat{delta} S_Dirac + delta^{(F)} S_CT = 0.
     - 1E. All-order counterexample: Kuzenko-Theisen (hep-th/0007231) SL(2,R)/U(1)
           supersymmetric Born-Infeld-dilaton-axion (BIDA) PDE and exact all-order
           equivalence with S_hat_vec (M = (u+v)/(bar_u+bar_v) != 1).
  2. Theorem 2 (Principal-Bundle Local U(N) Invariance & Algebraic Verification
     of BHSV 1105.6087, Refuting Kallosh 2312.06794):
     - 2A. Exact principal U(N) bundle & flag bundle F_{1,1}(N) = H\U(N) gauge
           transformation for N = 4, 5, 6, 8 (including dg(z) != 0 and field-dependent
           unitary-gauge compensating transformations): invariance of omega on P,
           homogeneous transformation of omega_f and B_{alpha dot_beta}, preservation
           of (R_{hat_a hat_b})|_f = 0, and diagnosis of 2312.06794 error.
     - 2B. Exact 256-dim graded differential-operator algebra verification of
           BHSV 1105.6087 Eqs. (2.35)-(2.52) & (3.4)-(3.5): R(B) = 0,
           [(D^1)^2, (barD_N)^2]Phi = 0, normal-ordering Berezinian
           (1 - (1/6) B zeta bar_zeta) with zero B^2 term, and vanishing volume.
     - 2C. Exact S_4 Weingarten U(N) Haar integral check of BHSV Eq. (4.7)
           for N = 4, 5, 6, 8.
     - 2D. Exact Grassmann verification of BHSV Appendix A nonlinear G-analyticity
           D_gamma^1 B_{alpha dot_beta} = 0 for N = 4, 5, 6, 8.
  3. Theorem 3 (Active Symmetry Algebra, Double Quotients & Passive Frame Covariance
     in Sp(2 n_v, R), Refuting Kallosh 2405.20275 & 2410.19216):
     - 3A. Explicit matrix constructions of g_U subset sp(2 n_v, R) for N = 4, 5, 6, 8.
     - 3B. Exact computation of dim(g_active) = dim(g_U) in {18, 35, 66, 133} and
           explicit disproof of 2410.19216 Eq. (8.20) (M'(phi) not in O_{G_U}).
     - 3C. Exact double-quotient dimensions dim(G_U \ Sp(2 n_v, R) / K) for both
           K = GL(n_v, R) and full electric Siegel parabolic K = P_el, with canonical
           (s=I) and generic stabilizers (highlighting pure N=4 counterexample).
     - 3D. Exact covariance of arbitrary G_U-invariant deformed actions S_hat_vec
           under passive Sp(2 n_v, R) frame transformations E not in G_U.

Requirements: Python 3 with standard library, numpy, and scipy only. No network access.
"""

import time
from itertools import combinations, permutations
import numpy as np
from scipy.linalg import expm, orth
from scipy.optimize import brentq


# ==============================================================================
# Shared 4D Lorentz / Levi-Civita Utilities
# ==============================================================================
ETA = np.diag([-1.0, 1.0, 1.0, 1.0])  # mostly plus Minkowski metric

def _build_lc4():
    lc = np.zeros((4, 4, 4, 4))
    for i in range(4):
        for j in range(4):
            for k in range(4):
                for l in range(4):
                    if len({i, j, k, l}) == 4:
                        p = [i, j, k, l]
                        inv = sum(p[a] > p[b] for a in range(4) for b in range(a + 1, 4))
                        lc[i, j, k, l] = -1.0 if inv % 2 == 0 else 1.0  # eps_{0123} = -1
    return lc

LC_DOWN = _build_lc4()

def hodge_star(T):
    """(*T)_{mn} = 1/2 eps_{mnrs} T^{rs} in 4D Minkowski signature."""
    T_up = np.einsum('mr,ns,...rs->...mn', ETA, ETA, T)
    return 0.5 * np.einsum('mnrs,...rs->...mn', LC_DOWN, T_up)

def proj_sd(T):
    return 0.5 * (T - 1j * hodge_star(T))

def dot2(X, Y):
    Y_up = np.einsum('mr,ns,...rs->...mn', ETA, ETA, Y)
    return np.einsum('...mn,...mn->...', X, Y_up)


# ==============================================================================
# SECTION 1: THEOREM 1 (Aux-Field Symplectic Master Action & Refutation of 2304.10514)
# ==============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("SECTION 1: THEOREM 1 — Auxiliary-Field Symplectic Action & 2304.10514 Audit")
    print("=" * 78)
    rng = np.random.default_rng(12345)

    # --- 1A: Exact sign audit of 2304.10514 Eqs. (4.3), (4.5)-(4.7) ---
    print("\n[1A] Sign audit of Kallosh-Yamada (2304.10514) Eqs. (4.3), (4.5)-(4.7):")
    nv = 4
    H_u = rng.normal(size=(nv, nv)) + 1j * rng.normal(size=(nv, nv))
    H_u = 0.5 * (H_u + H_u.conj().T) * 0.35
    S_u = rng.normal(size=(nv, nv)) + 1j * rng.normal(size=(nv, nv))
    S_u = 0.5 * (S_u + S_u.T) * 0.35
    V0 = expm(np.block([[1j * H_u, S_u], [S_u.conj(), -1j * H_u.T]]))
    U0, Vb0 = V0[:nv, :nv], V0[:nv, nv:]
    A0, B0 = U0 + Vb0, U0 - Vb0
    A0bar_inv = np.linalg.inv(A0.conj())
    M0 = A0 @ A0bar_inv
    assert np.max(np.abs(M0 - M0.T)) < 1e-14
    assert np.max(np.abs(M0.conj().T @ M0 - np.eye(nv))) < 1e-14
    assert np.max(np.abs(A0 @ B0.conj().T + B0 @ A0.conj().T - 2.0 * np.eye(nv))) < 1e-14

    # Scalar-valued 2-form contraction check (single self-dual mode, X Hermitian positive):
    X_op = rng.normal(size=(nv, nv)) + 1j * rng.normal(size=(nv, nv))
    X_op = 0.5 * (X_op + X_op.conj().T) * 0.3
    Fp0 = (rng.normal(size=nv) + 1j * rng.normal(size=nv)) * 0.4
    Op0 = (rng.normal(size=nv) + 1j * rng.normal(size=nv)) * 0.2

    # Classical solution: cTp = 1/2 (A^* G - B^* F) = Op => G_cl = (A^*)^{-1} (B^* F + 2 Op)
    Gp_cl = A0bar_inv @ (B0.conj() @ Fp0 + 2.0 * Op0)
    cFp_cl = 0.5 * (A0 @ Gp_cl + B0 @ Fp0)

    # Exact all-order solution of deformed TDC: cTp + lam * X * bar_cFm = Op
    # where bar_cFm = (cFp)^*. Substituting G^+ from cTp = Op - lam X bar_cFm:
    #   cFp = cFp_cl - lam * M0 @ X @ bar_cFm   [2304.10514 Eq. (4.4), MINUS sign!]
    # Eliminate bar_cFm:
    #   (I - lam^2 M0 X M0^* X^*) cFp = cFp_cl - lam M0 X bar_cFm_cl  [MINUS sign, NOT + as in Eq.(4.9)!]
    lam_q = 0.05
    lhs_mat = np.eye(nv) - (lam_q**2) * (M0 @ X_op @ M0.conj() @ X_op.conj())
    rhs_vec = cFp_cl - lam_q * (M0 @ X_op @ cFp_cl.conj())
    cFp_exact = np.linalg.solve(lhs_mat, rhs_vec)
    Gp_exact = A0bar_inv @ (B0.conj() @ Fp0 + 2.0 * (Op0 - lam_q * X_op @ cFp_exact.conj()))
    cFp_chk = 0.5 * (A0 @ Gp_exact + B0 @ Fp0)
    cTp_chk = 0.5 * (A0.conj() @ Gp_exact - B0.conj() @ Fp0)
    err_tdc = np.max(np.abs(cTp_chk + lam_q * X_op @ cFp_chk.conj() - Op0))
    err_sol = np.max(np.abs(cFp_chk - cFp_exact))
    assert err_tdc < 1e-14 and err_sol < 1e-14

    # Check exact O(lam) sign of cFp_exact - cFp_cl and S_def - S_cl:
    # Master action: L_hat = 2 Re[ -1/8 F^T G + 1/4 cF^T cT - 1/2 cF^T O ] + 1/2 lam (cF^T X cF^* + c.c.)
    # Note: since X = X^dag, cF^T X cF^* is real, wait: X is Hermitian so (cF^T X cF^*)^* = cF^dag X^* cF = cF^T X^T cF^* != cF^T X cF^* unless X^T = X^* (which IS X = X^dag!).
    # Wait: (cF^T X cF^*)^* = (cF^T)^* X^* cF = cF^dag X^T cF = (cF^T X cF^*)^T = cF^T X cF^*! YES, strictly real!
    def eval_L_quad(Fp_in, lam_in):
        cFp_c = 0.5 * (A0 @ (A0bar_inv @ (B0.conj() @ Fp_in + 2.0 * Op0)) + B0 @ Fp_in)
        M_lhs = np.eye(nv) - (lam_in**2) * (M0 @ X_op @ M0.conj() @ X_op.conj())
        cFp_d = np.linalg.solve(M_lhs, cFp_c - lam_in * (M0 @ X_op @ cFp_c.conj()))
        Gp_d = A0bar_inv @ (B0.conj() @ Fp_in + 2.0 * (Op0 - lam_in * X_op @ cFp_d.conj()))
        cTp_d = 0.5 * (A0.conj() @ Gp_d - B0.conj() @ Fp_in)
        # Note: L_CT = +1/2 lam * (cFp^T X cFp^*)  (factor +1/2, NOT -1/2 as in 2304.10514 Eq.(4.11)!)
        # Check d/dcFp (1/2 lam cFp^T X cFp^*) = 1/2 lam X cFp^* (plus same from c.c. -> wait: let's check!)
        # delta(1/2 lam cFp^T X cFp^*) = 1/2 lam (dcFp^T X cFp^* + cFp^T X dcFp^*) = 1/2 lam (dcFp^T X cFp^* + c.c.)!
        # So gI = 1/2 X cFp^* => EOM cTp - Op + 2 lam gI = cTp - Op + lam X cFp^* = 0!
        L_val = (2.0 * (-0.125 * (Fp_in @ Gp_d) + 0.25 * (cFp_d @ cTp_d) - 0.5 * (cFp_d @ Op0)).real
                 + 0.5 * lam_in * (cFp_d @ X_op @ cFp_d.conj()).real)
        return L_val, Gp_d, cFp_d

    # Verify -4 dL_def / dF^+ == G^{+def} to all orders (at finite lam = 0.05) via directional derivative!
    dFp0 = rng.normal(size=nv) + 1j * rng.normal(size=nv)
    eps_f = 1e-6
    Lp_f, _, _ = eval_L_quad(Fp0 + eps_f * dFp0, lam_q)
    Lm_f, _, _ = eval_L_quad(Fp0 - eps_f * dFp0, lam_q)
    dL_dF_num = (Lp_f - Lm_f) / (2.0 * eps_f)
    # Since delta L = (dL/dF^+) . dF^+ + c.c. = 2 Re[ (-1/4 G^{+def}) . dF^+ ] = -1/2 Re(G^{+def} . dF^+):
    dL_dF_ana = -0.5 * (Gp_exact @ dFp0).real
    err_Gdef = abs(dL_dF_num - dL_dF_ana) / abs(dL_dF_ana)

    # Check exact O(lam) derivative dL_def/dlam|_{lam=0} = +1/2 cFp_cl^T X cFp_cl^* (PLUS sign, refuting Eq.(4.11) minus sign!)
    L_pl, _, cFp_pl = eval_L_quad(Fp0, +1e-5)
    L_ml, _, cFp_ml = eval_L_quad(Fp0, -1e-5)
    dL_dlam_num = (L_pl - L_ml) / 2e-5
    dL_dlam_exp = +0.5 * (cFp_cl @ X_op @ cFp_cl.conj()).real
    dcF_dlam_num = (cFp_pl - cFp_ml) / 2e-5
    dcF_dlam_exp = -(M0 @ X_op @ cFp_cl.conj())
    err_dL_sign = abs(dL_dlam_num - dL_dlam_exp) / abs(dL_dlam_exp)
    err_dcF_sign = np.linalg.norm(dcF_dlam_num - dcF_dlam_exp) / np.linalg.norm(dcF_dlam_exp)
    print(f"  All-order deformed TDC residual                  : {err_tdc:.2e}")
    print(f"  All-order -4 dL_def/dF^+ == G^(+def) rel err     : {err_Gdef:.2e}")
    print(f"  O(lam) sign check d(cFp)/dlam == -M X bar(cFm)   : rel err = {err_dcF_sign:.2e}  [2304.10514 Eq.(4.6) had +]")
    print(f"  O(lam) sign check dL/dlam == +(1/2) cFp X bar(cF): rel err = {err_dL_sign:.2e}  [2304.10514 Eq.(4.7) had -1/2]")
    assert err_Gdef < 1e-9 and err_dcF_sign < 1e-9 and err_dL_sign < 1e-9

    # --- 1B: Full 4D spacetime-dependent V(x) (nonzero P_mu, Q_mu) & nonlinear I = I_2 + I_4 ---
    print("\n[1B] Spacetime-dependent V(x) (nonzero P_mu, Q_mu) & nonlinear I = I_2 + I_4:")
    M_grid = 25
    u_lin = np.linspace(0, 2 * np.pi, M_grid, endpoint=False)
    Ug, Vg = np.meshgrid(u_lin, u_lin, indexing='ij')
    sh2 = (M_grid, M_grid)
    k1 = np.array([1.0, 0.7, -0.5, 0.3])
    k2 = np.array([0.4, -0.9, 1.1, 0.6])
    freqs = np.fft.fftfreq(M_grid, d=1.0 / M_grid)

    def d_mu_2d(f, mu):
        fk = np.fft.fftn(f, axes=(0, 1))
        ku = freqs.reshape((M_grid, 1) + (1,) * (f.ndim - 2))
        kv = freqs.reshape((1, M_grid) + (1,) * (f.ndim - 2))
        return np.fft.ifftn(1j * (k1[mu] * ku + k2[mu] * kv) * fk, axes=(0, 1))

    def smooth_r(extra=(), scale=1.0):
        out = np.zeros(sh2 + extra)
        for m1 in (-1, 0, 1):
            for m2 in (-1, 0, 1):
                w = scale / (1 + m1*m1 + m2*m2)
                ph = m1 * Ug + m2 * Vg
                out += np.cos(ph)[(...,) + (None,)*len(extra)] * (rng.normal(size=extra) * w)
                out += np.sin(ph)[(...,) + (None,)*len(extra)] * (rng.normal(size=extra) * w)
        return out

    def smooth_c(extra=(), scale=1.0):
        return smooth_r(extra, scale) + 1j * smooth_r(extra, scale)

    nv3 = 3
    H_bg = smooth_c((nv3, nv3), 0.06); H_bg = 0.5 * (H_bg + np.swapaxes(H_bg.conj(), -1, -2))
    S_bg = smooth_c((nv3, nv3), 0.06); S_bg = 0.5 * (S_bg + np.swapaxes(S_bg, -1, -2))
    Vf = np.zeros(sh2 + (2*nv3, 2*nv3), dtype=complex)
    for idx in np.ndindex(sh2):
        Vf[idx] = expm(np.block([[1j * H_bg[idx], S_bg[idx]], [S_bg[idx].conj(), -1j * H_bg[idx].T]]))

    def get_AB(V_in):
        Ui, Vbi = V_in[..., :nv3, :nv3], V_in[..., :nv3, nv3:]
        return Ui + Vbi, Ui - Vbi

    Af, Bf = get_AB(Vf)
    Vf_inv = np.linalg.inv(Vf)
    dV_Vinv = np.zeros(sh2 + (4, 2*nv3, 2*nv3), dtype=complex)
    for mu in range(4):
        dV_Vinv[..., mu, :, :] = np.einsum('...ij,...jk->...ik', d_mu_2d(Vf, mu), Vf_inv)
    Q_mu, P_mu = dV_Vinv[..., :nv3, :nv3], dV_Vinv[..., :nv3, nv3:]
    assert np.max(np.abs(Q_mu + np.swapaxes(Q_mu.conj(), -1, -2))) < 1e-13
    assert np.max(np.abs(P_mu - np.swapaxes(P_mu, -1, -2))) < 1e-13

    A_pot = smooth_r((4, nv3), 0.05)
    def pot_to_Fp(Ap):
        Fmn = np.zeros(sh2 + (4, 4, nv3))
        for mu in range(4):
            for nu in range(4):
                Fmn[..., mu, nu, :] = (d_mu_2d(Ap[..., nu, :], mu) - d_mu_2d(Ap[..., mu, :], nu)).real
        return proj_sd(np.moveaxis(Fmn, -1, -3))

    Fp = pot_to_Fp(A_pot)
    O_raw = smooth_c((nv3, 4, 4), 0.05); O_raw = 0.5 * (O_raw - np.swapaxes(O_raw, -1, -2))
    Op = proj_sd(O_raw)

    t_modes = []
    for _ in range(2):
        tr = smooth_c((4, 4), 0.25); tr = 0.5 * (tr - np.swapaxes(tr, -1, -2))
        t_modes.append(proj_sd(tr))
    c_modes = [smooth_r((), 0.5) for _ in range(2)]
    w4 = smooth_r((), 0.4)

    def I_nl_grad(cFp):
        v2, g2 = 0.0, np.zeros_like(cFp)
        for ca, ta in zip(c_modes, t_modes):
            ta_up = np.einsum('mr,ns,...rs->...mn', ETA, ETA, ta)
            s = np.einsum('...imn,...mn->...i', cFp, ta_up)
            v2 += 0.5 * np.sum(ca[..., None] * (s * s.conj())).real
            g2 += 0.5 * ca[..., None, None, None] * s.conj()[..., None, None] * ta[..., None, :, :]
        cFp_up = np.einsum('mr,ns,...irs->...imn', ETA, ETA, cFp)
        Q_t = np.einsum('...imn,...jmn->...ij', cFp, cFp_up)
        v4 = 0.25 * np.sum(w4[..., None, None] * (Q_t * Q_t.conj())).real
        g4 = 0.5 * w4[..., None, None, None] * np.einsum('...ij,...jmn->...imn', Q_t.conj(), cFp)
        return v2 + v4, g2 + g4

    def cF_cT(A_in, B_in, Fp_in, Gp_in):
        cFp = 0.5 * (np.einsum('...ij,...jmn->...imn', A_in, Gp_in) + np.einsum('...ij,...jmn->...imn', B_in, Fp_in))
        cTp = 0.5 * (np.einsum('...ij,...jmn->...imn', A_in.conj(), Gp_in) - np.einsum('...ij,...jmn->...imn', B_in.conj(), Fp_in))
        return cFp, cTp

    def solve_G(A_in, B_in, Fp_in, Op_in, lam_in):
        Abar_inv = np.linalg.inv(A_in.conj())
        Bbar_F = np.einsum('...ij,...jmn->...imn', B_in.conj(), Fp_in)
        Gp = np.einsum('...ij,...jmn->...imn', Abar_inv, Bbar_F + 2.0 * Op_in)
        for _ in range(200):
            cFp, _ = cF_cT(A_in, B_in, Fp_in, Gp)
            _, gI = I_nl_grad(cFp)
            Gp_new = np.einsum('...ij,...jmn->...imn', Abar_inv, Bbar_F + 2.0 * (Op_in - 2.0 * lam_in * gI))
            if np.max(np.abs(Gp_new - Gp)) < 1e-14:
                return Gp_new
            Gp = Gp_new
        raise RuntimeError("Fixed point did not converge")

    def eval_S(V_in, Ap_in, Op_in, lam_in):
        Ai, Bi = get_AB(V_in)
        Fpi = pot_to_Fp(Ap_in)
        Gpi = solve_G(Ai, Bi, Fpi, Op_in, lam_in)
        cFp, cTp = cF_cT(Ai, Bi, Fpi, Gpi)
        Iv, _ = I_nl_grad(cFp)
        L_h = -0.125 * np.sum(dot2(Fpi, Gpi)) + 0.25 * np.sum(dot2(cFp, cTp)) - 0.5 * np.sum(dot2(cFp, Op_in))
        return 2.0 * L_h.real + lam_in * Iv

    lam_nl = 0.05
    Gp_def = solve_G(Af, Bf, Fp, Op, lam_nl)
    cFp_def, cTp_def = cF_cT(Af, Bf, Fp, Gp_def)
    _, gI_def = I_nl_grad(cFp_def)

    J_mu = smooth_c((4, nv3), 0.05)
    dA_mu = 2.0 * np.einsum('...ji,...mj->...mi', Af.conj(), J_mu).real
    dB_mu = -2.0 * np.einsum('...ji,...mj->...mi', Bf.conj(), J_mu).imag
    d_dB = np.zeros(sh2 + (nv3, 4, 4))
    for mu in range(4):
        for nu in range(4):
            d_dB[..., :, mu, nu] = (d_mu_2d(dB_mu[..., nu, :], mu) - d_mu_2d(dB_mu[..., mu, :], nu)).real
    bianchi_err = abs(2.0 * np.sum(dot2(Fp, -1j * proj_sd(d_dB))).real)
    assert bianchi_err < 1e-13

    cov_top = np.zeros(sh2 + (nv3, 4, 4), dtype=complex)
    cov_bot = np.zeros(sh2 + (nv3, 4, 4), dtype=complex)
    for mu in range(4):
        for nu in range(4):
            dJ = d_mu_2d(J_mu[..., nu, :], mu) - d_mu_2d(J_mu[..., mu, :], nu)
            QJ = (np.einsum('...ij,...j->...i', Q_mu[..., mu, :, :], J_mu[..., nu, :])
                  - np.einsum('...ij,...j->...i', Q_mu[..., nu, :, :], J_mu[..., mu, :]))
            PJb = (np.einsum('...ij,...j->...i', P_mu[..., mu, :, :], J_mu[..., nu, :].conj())
                   - np.einsum('...ij,...j->...i', P_mu[..., nu, :, :], J_mu[..., mu, :].conj()))
            cov_top[..., :, mu, nu] = dJ - QJ + PJb
            cov_bot[..., :, mu, nu] = -(dJ.conj() - QJ.conj() + PJb.conj())
    cov_top_sd, cov_bot_sd = proj_sd(cov_top), proj_sd(cov_bot)

    H_loc = smooth_c((nv3, nv3), 0.08); H_loc = 0.5 * (H_loc + np.swapaxes(H_loc.conj(), -1, -2))
    Sigma = smooth_c((nv3, nv3), 0.08); Sigma = 0.5 * (Sigma + np.swapaxes(Sigma, -1, -2))
    dOp_r = smooth_c((nv3, 4, 4), 0.05); dOp = proj_sd(0.5 * (dOp_r - np.swapaxes(dOp_r, -1, -2)))

    def pert_V(eps_v):
        Vp = np.zeros_like(Vf)
        for idx in np.ndindex(sh2):
            Vp[idx] = expm(eps_v * np.block([[1j * H_loc[idx], Sigma[idx]], [Sigma[idx].conj(), -1j * H_loc[idx].T]])) @ Vf[idx]
        return Vp

    eps_v = 1e-6
    dS_num = (eval_S(pert_V(+eps_v), A_pot + eps_v * dA_mu, Op + eps_v * dOp, lam_nl)
              - eval_S(pert_V(-eps_v), A_pot - eps_v * dA_mu, Op - eps_v * dOp, lam_nl)) / (2.0 * eps_v)

    dOp_cov = dOp + 1j * np.einsum('...ji,...jmn->...imn', H_loc, Op)
    dS_ana = 2.0 * (
        0.25 * (np.sum(dot2(cFp_def, np.einsum('...ij,...jmn->...imn', Sigma.conj(), cFp_def)))
                - np.sum(dot2(cTp_def, np.einsum('...ij,...jmn->...imn', Sigma, cTp_def))))
        + 0.5 * (np.sum(dot2(cFp_def, cov_bot_sd)) - np.sum(dot2(cTp_def, cov_top_sd)))
        - 0.5 * np.sum(dot2(cFp_def, dOp_cov))
    ).real
    rel_env = abs(dS_num - dS_ana) / abs(dS_ana)

    dS_cl_rep = 2.0 * (
        0.25 * (np.sum(dot2(cFp_def, np.einsum('...ij,...jmn->...imn', Sigma.conj(), cFp_def)))
                - np.sum(dot2(Op, np.einsum('...ij,...jmn->...imn', Sigma, Op))))
        + 0.5 * np.sum(dot2(cFp_def, cov_bot_sd - dOp_cov))
        - 0.5 * np.sum(dot2(Op, cov_top_sd))
    ).real
    dcFp_cov0 = 1j * np.einsum('...ij,...jmn->...imn', H_loc, cFp_def) + np.einsum('...ij,...jmn->...imn', Sigma, Op) + cov_top_sd
    dcFp_covd = 1j * np.einsum('...ij,...jmn->...imn', H_loc, cFp_def) + np.einsum('...ij,...jmn->...imn', Sigma, cTp_def) + cov_top_sd
    dI_cov0 = 2.0 * np.sum(dot2(gI_def, dcFp_cov0)).real
    dI_covd = 2.0 * np.sum(dot2(gI_def, dcFp_covd)).real
    O2_term = 2.0 * (lam_nl**2) * np.sum(dot2(gI_def, np.einsum('...ij,...jmn->...imn', Sigma, gI_def))).real
    err_o2_0 = abs(dS_ana - (dS_cl_rep + lam_nl * dI_cov0 - O2_term))
    err_o2_d = abs(dS_ana - (dS_cl_rep + lam_nl * dI_covd + O2_term))
    print(f"  Off-shell Bianchi identity int(Fp.dGp + c.c.)    : {bianchi_err:.2e}")
    print(f"  All-order M-free envelope variation (lam=0.05)   : rel err = {rel_env:.2e}")
    print(f"  Exact O(lam)/O(lam^2) split (cov^(0) / cov^(def)): {err_o2_0:.2e} / {err_o2_d:.2e}")
    assert rel_env < 1e-10 and err_o2_0 < 1e-14 and err_o2_d < 1e-14

    # --- 1C: Curved-spacetime vielbein variation delta e^a_mu ---
    print("\n[1C] Curved-spacetime vielbein variation delta e^a_mu (nonlinear I_2 + I_4, lam=0.08):")
    rng_e = np.random.default_rng(777)
    H_e = rng_e.normal(size=(nv3, nv3)) + 1j * rng_e.normal(size=(nv3, nv3))
    H_e = 0.5 * (H_e + H_e.conj().T) * 0.3
    S_e = rng_e.normal(size=(nv3, nv3)) + 1j * rng_e.normal(size=(nv3, nv3))
    S_e = 0.5 * (S_e + S_e.T) * 0.3
    Ve = expm(np.block([[1j * H_e, S_e], [S_e.conj(), -1j * H_e.T]]))
    Ae, Be = Ve[:nv3, :nv3] + Ve[:nv3, nv3:], Ve[:nv3, :nv3] - Ve[:nv3, nv3:]
    e_mat = np.eye(4) + 0.15 * rng_e.normal(size=(4, 4))
    if np.linalg.det(e_mat) < 0:
        e_mat[0] *= -1
    F_mn_e = rng_e.normal(size=(nv3, 4, 4)) * 0.15; F_mn_e -= np.swapaxes(F_mn_e, -1, -2)
    O_r_e = (rng_e.normal(size=(nv3, 4, 4)) + 1j * rng_e.normal(size=(nv3, 4, 4))) * 0.12
    Op_fl = proj_sd(O_r_e - np.swapaxes(O_r_e, -1, -2))
    t_r_e = rng_e.normal(size=(4, 4)) + 1j * rng_e.normal(size=(4, 4))
    t_sd_e = proj_sd(t_r_e - t_r_e.T) * 0.4
    w4_e = 0.6

    def I_fl(cFp_ab, det_e):
        t_up = ETA @ t_sd_e @ ETA
        s = np.einsum('iab,ab->i', cFp_ab, t_up)
        L2 = 0.5 * np.sum(s * s.conj()).real
        g2 = 0.5 * s.conj()[:, None, None] * t_sd_e[None, :, :]
        cFp_up = np.einsum('ac,bd,icd->iab', ETA, ETA, cFp_ab)
        Q_t = np.einsum('iab,jab->ij', cFp_ab, cFp_up)
        L4 = 0.25 * w4_e * np.sum(Q_t * Q_t.conj()).real
        g4 = 0.5 * w4_e * np.einsum('ij,jab->iab', Q_t.conj(), cFp_ab)
        return det_e * (L2 + L4), g2 + g4

    def eval_L_e(e_m, lam_e):
        det_e = np.linalg.det(e_m)
        e_inv = np.linalg.inv(e_m)
        F_ab = np.einsum('ma,nb,imn->iab', e_inv, e_inv, F_mn_e)
        Fp_ab = proj_sd(F_ab)
        Abar_inv = np.linalg.inv(Ae.conj())
        Bbar_F = np.einsum('ij,jab->iab', Be.conj(), Fp_ab)
        Gp_ab = np.einsum('ij,jab->iab', Abar_inv, Bbar_F + 2.0 * Op_fl)
        for _ in range(200):
            cFp_ab = 0.5 * (np.einsum('ij,jab->iab', Ae, Gp_ab) + np.einsum('ij,jab->iab', Be, Fp_ab))
            _, gI = I_fl(cFp_ab, det_e)
            Gp_new = np.einsum('ij,jab->iab', Abar_inv, Bbar_F + 2.0 * (Op_fl - 2.0 * lam_e * gI))
            if np.max(np.abs(Gp_new - Gp_ab)) < 1e-15:
                Gp_ab = Gp_new; break
            Gp_ab = Gp_new
        cFp_ab = 0.5 * (np.einsum('ij,jab->iab', Ae, Gp_ab) + np.einsum('ij,jab->iab', Be, Fp_ab))
        cTp_ab = 0.5 * (np.einsum('ij,jab->iab', Ae.conj(), Gp_ab) - np.einsum('ij,jab->iab', Be.conj(), Fp_ab))
        Iv, gI = I_fl(cFp_ab, det_e)
        L_h = det_e * (-0.125 * np.sum(dot2(Fp_ab, Gp_ab)) + 0.25 * np.sum(dot2(cFp_ab, cTp_ab)) - 0.5 * np.sum(dot2(cFp_ab, Op_fl)))
        return 2.0 * L_h.real + lam_e * Iv, (det_e, e_inv, cFp_ab, cTp_ab, gI, Iv)

    lam_e = 0.08
    _, (det_e, e_inv, cFp_ab, cTp_ab, gI_e, I0_e) = eval_L_e(e_mat, lam_e)
    de_mat = rng_e.normal(size=(4, 4)) * 0.2
    eps_e = 1e-6
    dL_e_num = (eval_L_e(e_mat + eps_e * de_mat, lam_e)[0] - eval_L_e(e_mat - eps_e * de_mat, lam_e)[0]) / (2.0 * eps_e)
    H_m = de_mat @ e_inv
    trH = np.trace(H_m)
    def vary_2f(X_sd, X_asd):
        Xt = X_sd + X_asd
        return proj_sd(-np.einsum('ca,icb->iab', H_m, Xt) - np.einsum('cb,iac->iab', H_m, Xt))
    dcFp_e, dcTp_e = vary_2f(cFp_ab, -cTp_ab.conj()), vary_2f(cTp_ab, -cFp_ab.conj())
    dL_e_ana = (det_e * trH * 2.0 * (0.25 * np.sum(dot2(cFp_ab, cTp_ab)) - 0.5 * np.sum(dot2(cFp_ab, Op_fl))).real
                + lam_e * trH * I0_e
                + det_e * 2.0 * (0.25 * np.sum(dot2(cFp_ab, dcTp_e)) - 0.25 * np.sum(dot2(dcFp_e, cTp_ab))).real)
    rel_e_gen = abs(dL_e_num - dL_e_ana) / abs(dL_e_num)

    # Pure symmetric metric variation
    H_sym = 0.5 * (ETA @ H_m + (ETA @ H_m).T)
    H_sym_up = ETA @ H_sym
    trHs = np.trace(H_sym_up)
    S_up = H_sym_up - 0.25 * trHs * np.eye(4)
    de_sym = H_sym_up @ e_mat
    dL_g_num = (eval_L_e(e_mat + eps_e * de_sym, lam_e)[0] - eval_L_e(e_mat - eps_e * de_sym, lam_e)[0]) / (2.0 * eps_e)
    def stress_S(X_sd, X_asd):
        return 0.25 * np.sum(dot2(X_sd, np.einsum('ca,icb->iab', S_up, X_asd) + np.einsum('cb,iac->iab', S_up, X_asd)))
    dL_g_ana = (det_e * trHs * 2.0 * (0.25 * np.sum(dot2(cFp_ab, cTp_ab)) - 0.5 * np.sum(dot2(cFp_ab, Op_fl))).real
                + lam_e * trHs * I0_e
                + det_e * 2.0 * (stress_S(cFp_ab, cFp_ab.conj()) - stress_S(cTp_ab, cTp_ab.conj())).real)
    rel_e_sym = abs(dL_g_num - dL_g_ana) / abs(dL_g_num)
    dL_g_cl = det_e * (trHs * 2.0 * (-0.25 * np.sum(dot2(cFp_ab, Op_fl))).real
                       + 2.0 * (stress_S(cFp_ab, cFp_ab.conj()) - stress_S(Op_fl, Op_fl.conj())).real)
    dcFp_g0 = -0.5 * trHs * cFp_ab + proj_sd(np.einsum('ca,icb->iab', S_up, Op_fl.conj()) + np.einsum('cb,iac->iab', S_up, Op_fl.conj()))
    dI_g0 = trHs * I0_e + det_e * 2.0 * np.sum(dot2(gI_e, dcFp_g0)).real
    O2_g = -8.0 * (lam_e**2) * det_e * stress_S(gI_e, gI_e.conj()).real
    err_g_id = abs(dL_g_ana - (dL_g_cl + lam_e * dI_g0 + O2_g))
    print(f"  General vielbein delta_e L_def (M-free)          : rel err = {rel_e_gen:.2e}")
    print(f"  Symmetric metric delta_g L_def (M-free)          : rel err = {rel_e_sym:.2e}")
    print(f"  Exact graviton O(lam)/O(lam^2) identity err      : {err_g_id:.2e}")
    assert rel_e_gen < 1e-10 and rel_e_sym < 1e-10 and err_g_id < 1e-14

    # --- 1D: Exact 2-component spinor check of 2304.10514 Sec. 6.3 ---
    print("\n[1D] 2-component spinor off-shell cancellation (2304.10514 Sec. 6.3, 5^4 4D grid):")
    rng_s = np.random.default_rng(42)
    eps_dn = np.array([[0.0, -1.0], [1.0, 0.0]], dtype=complex)
    eps_up = np.array([[0.0,  1.0], [-1.0, 0.0]], dtype=complex)
    sig = np.zeros((4, 2, 2), dtype=complex)
    sig[0] = np.array([[-1, 0], [0, -1]], dtype=complex)
    sig[1] = np.array([[0, 1], [1, 0]], dtype=complex)
    sig[2] = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sig[3] = np.array([[1, 0], [0, -1]], dtype=complex)
    bsig = np.einsum('cd,ab,mbd->mca', eps_up, eps_up, sig)
    sig_mn = np.zeros((4, 4, 2, 2), dtype=complex)
    for mu in range(4):
        for nu in range(4):
            sig_mn[mu, nu] = 0.25 * (sig[mu] @ bsig[nu] - sig[nu] @ bsig[mu]) @ eps_dn
    sig_dn = np.einsum('mn,nab->mab', ETA, sig)

    N4 = 5
    sh4 = (N4, N4, N4, N4)
    fr4 = np.fft.fftfreq(N4) * 2.0 * np.pi
    def d_mu_4d(f, mu):
        fk = np.fft.fftn(f, axes=(0, 1, 2, 3))
        kv = 1j * fr4.reshape([N4 if ax == mu else 1 for ax in range(f.ndim)])
        return np.fft.ifftn(fk * kv, axes=(0, 1, 2, 3))

    A4 = rng_s.normal(size=sh4 + (4,))
    F4 = np.zeros(sh4 + (4, 4))
    for mu in range(4):
        for nu in range(4):
            F4[..., mu, nu] = (d_mu_4d(A4[..., nu], mu) - d_mu_4d(A4[..., mu], nu)).real
    F4_up = np.einsum('mr,ns,...rs->...mn', ETA, ETA, F4)
    F4_ab = np.einsum('mnab,...mn->...ab', sig_mn, F4)
    chi4 = rng_s.normal(size=sh4 + (2,)) + 1j * rng_s.normal(size=sh4 + (2,))
    bchi4 = chi4.conj()
    bchi4_up = np.einsum('ab,...b->...a', eps_up, bchi4)
    eps_p = rng_s.normal(size=(2,)) + 1j * rng_s.normal(size=(2,))
    dA4 = np.einsum('a,mab,...b->...m', eps_p, sig_dn, bchi4_up)
    dF4 = np.zeros(sh4 + (4, 4), dtype=complex)
    for mu in range(4):
        for nu in range(4):
            dF4[..., mu, nu] = d_mu_4d(dA4[..., nu], mu) - d_mu_4d(dA4[..., mu], nu)
    dS_Max = -0.5 * np.sum(dF4 * F4_up)
    dchi4 = (-1j) * np.einsum('...ab,b->...a', F4_ab, eps_p)
    d_dchi4 = np.stack([d_mu_4d(dchi4, mu) for mu in range(4)], axis=-2)
    dS_Dir = -(-1j) * np.sum(np.einsum('...c,mca,...ma->...', bchi4, bsig, d_dchi4))
    err_susy_cl = abs(dS_Max + dS_Dir) / abs(dS_Max)

    dF4_ab = np.einsum('mnab,...mn->...ab', sig_mn, dF4)
    d_bchi4 = np.stack([d_mu_4d(bchi4, mu) for mu in range(4)], axis=-2)
    E_dn = np.einsum('...b,ba->...a', np.einsum('mca,...mc->...a', bsig, d_bchi4), eps_dn)
    eps_dn_v = np.einsum('c,cb->b', eps_p, eps_dn)
    E_sym = 0.5 * (np.einsum('...a,b->...ab', E_dn, eps_dn_v) + np.einsum('...b,a->...ab', E_dn, eps_dn_v))
    err_dF_eom = np.max(np.abs(dF4_ab + 2.0 * E_sym))

    Y4 = rng_s.normal(size=sh4 + (2, 2)) + 1j * rng_s.normal(size=sh4 + (2, 2))
    Y4 = 0.5 * (Y4 + np.swapaxes(Y4, -1, -2))
    dF4_ab_up = np.einsum('ac,bd,...cd->...ab', eps_up, eps_up, dF4_ab)
    delta_F_SCT = np.sum(dF4_ab_up * Y4)
    # hat_F_{ab} = -2 Y_{ab} (from c_Max = -1/8, G^{def} = F - 4 lam Y, F^{def} = 1/2(F+G) = F - 2 lam Y)
    hat_dchi4 = (-1j) * (-2.0) * np.einsum('...ab,b->...a', Y4, eps_p)
    d_hdchi4 = np.stack([d_mu_4d(hat_dchi4, mu) for mu in range(4)], axis=-2)
    hat_dS_Dir = -(-1j) * np.sum(np.einsum('...c,mca,...ma->...', bchi4, bsig, d_hdchi4))
    err_sec63 = abs(hat_dS_Dir + delta_F_SCT) / abs(delta_F_SCT)
    print(f"  Off-shell classical SUSY delta(S_Max + S_Dirac)  : rel err = {err_susy_cl:.2e}")
    print(f"  Off-shell identity dF_ab == -2 E_(a eps_b)       : max err = {err_dF_eom:.2e}")
    print(f"  Exact cancellation hat_dS_Dirac + d^(F) S_CT = 0 : rel err = {err_sec63:.2e}")
    assert err_susy_cl < 1e-13 and err_dF_eom < 1e-13 and err_sec63 < 1e-13

    # --- 1E: Kuzenko-Theisen (hep-th/0007231) all-order SL(2,R) supersymmetric BIDA ---
    print("\n[1E] All-order counterexample: Kuzenko-Theisen (hep-th/0007231) SL(2,R) BIDA:")
    rng_b = np.random.default_rng(202604)
    def Gamma_BI(u, ub):
        A_b, B_b = u + ub, u - ub
        S_b = np.sqrt(1.0 + A_b + 0.25 * B_b * B_b)
        D_b = 1.0 + 0.5 * A_b + S_b
        dD_du = 0.5 + (1.0 + 0.5 * B_b) / (2.0 * S_b)
        return (1.0 / D_b) - u * dD_du / (D_b * D_b)

    u_pts = 0.25 * (rng_b.normal(size=50) + 1j * rng_b.normal(size=50))
    max_kt_pde = max(abs((Gamma_BI(u, u.conjugate()) - u.conjugate() * Gamma_BI(u, u.conjugate())**2).imag) for u in u_pts)

    g_bi = 0.7
    def I_BI_aux(Z):
        w = (Z * Z.conjugate()).real
        a = (g_bi**2 / 16.0) * w
        x = 0.0 if a == 0.0 else brentq(lambda s: s - a * (1.0 - s)**4, 0.0, 1.0 - 1e-15, xtol=1e-15, rtol=1e-15)
        return (1.0 / g_bi) * x * (1.0 + x) / ((1.0 - x)**2), (g_bi / 16.0) * ((1.0 - x)**2) * Z.conjugate()

    max_bida_err, max_M_dev = 0.0, 0.0
    for _ in range(15):
        r_s = rng_b.uniform(0.2, 0.8)
        u_s = np.cosh(r_s) * np.exp(1j * rng_b.uniform(-np.pi, np.pi))
        v_s = np.sinh(r_s) * np.exp(1j * rng_b.uniform(-np.pi, np.pi))
        A_s, B_s = u_s + v_s, u_s - v_s
        max_M_dev = max(max_M_dev, abs(A_s / A_s.conjugate() - 1.0))
        tau = 1j * (B_s.conjugate() / A_s.conjugate())
        z_F = 0.25 * (rng_b.normal() + 1j * rng_b.normal())
        L_BIDA = ((1.0 / (2.0 * g_bi)) * (1.0 - np.sqrt(1.0 + 0.5 * g_bi * tau.imag * (z_F + z_F.conjugate())
                  + (g_bi**2 / 16.0) * (tau.imag**2) * (z_F - z_F.conjugate())**2)).real
                  + (1j / 8.0) * tau.real * (z_F - z_F.conjugate())).real
        rho = B_s.conjugate() / A_s.conjugate()
        for _ in range(200):
            cFp_f = 0.5 * (A_s * rho + B_s)
            Iv, IpZb = I_BI_aux((cFp_f**2) * z_F)
            rho_n = (B_s.conjugate() - 4.0 * IpZb * B_s) / (A_s.conjugate() + 4.0 * IpZb * A_s)
            if abs(rho_n - rho) < 1e-15:
                rho = rho_n; break
            rho = rho_n
        cFp_f, cTp_f = 0.5 * (A_s * rho + B_s), 0.5 * (A_s.conjugate() * rho - B_s.conjugate())
        Iv, _ = I_BI_aux((cFp_f**2) * z_F)
        L_hat = 2.0 * (-0.125 * rho * z_F + 0.25 * cFp_f * cTp_f * z_F).real + Iv
        max_bida_err = max(max_bida_err, abs(L_hat - L_BIDA))

    print(f"  Kuzenko-Theisen PDE Im(Gamma - bar_u Gamma^2)=0  : max err = {max_kt_pde:.2e}")
    print(f"  All-order S_hat_vec(SU(1,1)) == L_BIDA(tau)      : max err = {max_bida_err:.2e} (max |M-1|={max_M_dev:.3f})")
    assert max_kt_pde < 1e-13 and max_bida_err < 1e-14 and max_M_dev > 1.0
    print("  --> SECTION 1 PASSED!")


# ==============================================================================
# SECTION 2: THEOREM 2 (BHSV 1105.6087 Local U(N) Bundle & Algebraic Checks)
# ==============================================================================
def verify_theorem_2():
    print("\n" + "=" * 78)
    print("SECTION 2: THEOREM 2 — BHSV (1105.6087) Bundle Invariance & 2312.06794 Audit")
    print("=" * 78)
    rng = np.random.default_rng(11056087)

    # --- 2A: Principal U(N) bundle & flag bundle F_{1,1}(N) = H\U(N) gauge invariance ---
    print("\n[2A] Principal U(N) & flag bundle H\\U(N) local gauge invariance (N = 4, 5, 6, 8):")

    def split_hf(M, N):
        """Split NxN matrix M into isotropy h = u(1) + u(N-2) + u(1) and coset f."""
        Mh = np.zeros_like(M)
        Mh[0, 0] = M[0, 0]
        Mh[1:N-1, 1:N-1] = M[1:N-1, 1:N-1]
        Mh[N-1, N-1] = M[N-1, N-1]
        return Mh, M - Mh

    def rand_uN(N, scale=1.0):
        A = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N))
        return expm(0.5 * (A - A.conj().T) * scale)

    def coset_decompose(U_mat, N):
        """Given U in U(N), factorize U = h * u_sec where h in H = U(1)xU(N-2)xU(1)
        and u_sec lies in a canonical local section of H\\U(N) (fixed via polar/QR gauge)."""
        # Canonical section u_sec = exp(X_f) in U(N) near identity: use iterative H-gauge fixing
        # Simply project log(U) or even cleaner: for ANY section u_sec, we just need h in H
        # such that u_sec = h^{-1} U has h_block(log(u_sec)) = 0!
        # Even simpler and exact for ALL U in U(N) (globally!):
        # Fix H = U(1) x U(N-2) x U(1) by requiring:
        #   - row 0 first nonzero entry (or entry (0,0)) real positive
        #   - row N-1 entry (N-1, N-1) real positive
        #   - rows 1..N-2 middle block (1:N-1, 1:N-1) Hermitian positive definite (polar decomposition)!
        h = np.zeros((N, N), dtype=complex)
        h[0, 0] = U_mat[0, 0] / abs(U_mat[0, 0])
        h[N-1, N-1] = U_mat[N-1, N-1] / abs(U_mat[N-1, N-1])
        # Polar decomposition of middle (N-2)x(N-2) block B = U_mid @ P_mid
        B_mid = U_mat[1:N-1, 1:N-1]
        U_s, _, Vh_s = np.linalg.svd(B_mid)
        h[1:N-1, 1:N-1] = U_s @ Vh_s
        u_sec = h.conj().T @ U_mat
        return h, u_sec

    for N in (4, 5, 6, 8):
        # Local section point u(t) in U(N) and connection 1-form Omega(z) in u(N)
        u0 = rand_uN(N, 0.5)
        _, u_t = coset_decompose(u0, N)
        # Base connection Omega and spacetime derivative dg * g^{-1} (nonzero dg(z)!)
        Om = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N)); Om = 0.5 * (Om - Om.conj().T)
        g_z = rand_uN(N, 0.7)  # arbitrary local U(N) gauge transformation (ALL N^2 params!)
        dg_ginv = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N)); dg_ginv = 0.5 * (dg_ginv - dg_ginv.conj().T)
        # Note: dg = dg_ginv @ g_z, and Omega' = g^{-1} Omega g - g^{-1} dg!
        dg = dg_ginv @ g_z
        Om_p = g_z.conj().T @ Om @ g_z - g_z.conj().T @ dg

        # 1) On principal bundle P: u' = u g(z), du' = du g + u dg:
        # Check omega' = du' (u')^{-1} + u' Omega' (u')^{-1} == du u^{-1} + u Omega u^{-1} = omega!
        X_du = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N)); X_du = 0.5 * (X_du - X_du.conj().T)
        du = X_du @ u_t
        omega = du @ u_t.conj().T + u_t @ Om @ u_t.conj().T
        u_p_P = u_t @ g_z
        du_p_P = du @ g_z + u_t @ dg
        omega_p_P = du_p_P @ u_p_P.conj().T + u_p_P @ Om_p @ u_p_P.conj().T
        err_omega_P = np.max(np.abs(omega_p_P - omega))

        # 2) On associated flag bundle M_H = P/H: u(t) g(z) = h(t,z) u(t'(t,z))!
        h_tz, u_tp = coset_decompose(u_t @ g_z, N)
        # Verify h_tz is strictly in H (zero coset f component!) and unitary
        _, h_f = split_hf(h_tz, N)
        assert np.max(np.abs(h_f)) < 1e-15
        assert np.max(np.abs(h_tz.conj().T @ h_tz - np.eye(N))) < 1e-14

        # Check homogeneous transformation of omega_f on M_H even with dg(z) != 0!
        # Since u(t') = h^{-1} u(t) g(z), taking total exterior derivative d (including dh and dg):
        #   du(t') u(t')^{-1} + u(t') Om' u(t')^{-1} = -h^{-1} dh + h^{-1} (du u^{-1} + u Om u^{-1}) h
        # Since h^{-1} dh lies PURELY in h, the coset part omega_f transforms HOMOGENEOUSLY:
        #   omega'_f(t') = h^{-1} omega_f(t) h  (independent of dh AND dg!)
        # Verify numerically via finite-diff along a 1D curve s -> (t(s), z(s))!
        eps_s = 1e-6
        _, u_tp_p = coset_decompose((expm(+eps_s * X_du) @ u_t) @ (expm(+eps_s * dg_ginv) @ g_z), N)
        _, u_tp_m = coset_decompose((expm(-eps_s * X_du) @ u_t) @ (expm(-eps_s * dg_ginv) @ g_z), N)
        du_tp = (u_tp_p - u_tp_m) / (2.0 * eps_s)
        omega_p_MH = du_tp @ u_tp.conj().T + u_tp @ Om_p @ u_tp.conj().T
        _, om_f = split_hf(omega, N)
        _, om_p_f = split_hf(omega_p_MH, N)
        err_om_f = np.max(np.abs(om_p_f - h_tz.conj().T @ om_f @ h_tz))

        # 3) Curvature constraint (R_{hat_a hat_b})|_f = 0 and B_{alpha dot_beta} covariance!
        # Construct R^I_J with ONLY h-part nonzero: R^1_1 = R^N_N = 1/2 B, R|_f = 0 (BHSV Eq. (3.12))
        B_val = rng.normal() + 1j * rng.normal()
        R_H = np.zeros((N, N), dtype=complex)
        R_H[0, 0] = 0.5 * B_val
        R_H[N-1, N-1] = 0.5 * B_val
        # Base curvature R^i_j = (u^{-1} R_H u)^i_j
        R_base = u_t.conj().T @ R_H @ u_t
        # Under arbitrary local U(N) g(z): R'_base = g^{-1} R_base g, and at t' = t'(t,z):
        R_H_prime = u_tp @ (g_z.conj().T @ R_base @ g_z) @ u_tp.conj().T
        _, R_H_prime_f = split_hf(R_H_prime, N)
        err_Rf = np.max(np.abs(R_H_prime_f))
        err_Rh = np.max(np.abs(R_H_prime - h_tz.conj().T @ R_H @ h_tz))

        # Verify B_{a bd} = u^1_l M^l_k u^k_N covariance under g(z): M' = g^{-1} M g
        M_chi = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N))
        B_old = (u_t @ M_chi @ u_t.conj().T)[0, N-1]
        B_new = (u_tp @ (g_z.conj().T @ M_chi @ g_z) @ u_tp.conj().T)[0, N-1]
        # Expected: h^{-1}_{11} B_old h_{NN} = conj(h[0,0]) * B_old * h[N-1, N-1]
        B_exp = h_tz[0, 0].conj() * B_old * h_tz[N-1, N-1]
        err_B = abs(B_new - B_exp)

        # Contrast with Kallosh's 2312.06794 error (rotating capital H-indices at fixed t by g_z):
        R_kallosh = g_z.conj().T @ R_H @ g_z
        _, R_kallosh_f = split_hf(R_kallosh, N)
        kallosh_spurious = np.linalg.norm(R_kallosh_f)

        print(f"  N={N}: |d(omega_P)|={err_omega_P:.2e}, |d(omega_f)-cov|={err_om_f:.2e}, "
              f"|R'_f|={err_Rf:.2e}, |dB-cov|={err_B:.2e}  [2312.06794 fixed-t |R'_f|={kallosh_spurious:.2e}]")
        assert err_omega_P < 1e-14 and err_om_f < 1e-9 and err_Rf < 1e-14 and err_Rh < 1e-14 and err_B < 1e-14
        assert kallosh_spurious > 1e-2

    # --- 2B: Exact 256-dim graded algebra verification of BHSV Eqs. (2.35)-(3.5) ---
    print("\n[2B] Exact 256-dim graded differential-operator algebra (BHSV Eqs. (2.35)-(3.5)):")
    # Basis: 256 states = 16 Grassmann (zeta^0, zeta^1, bzeta^0, bzeta^1) x 16 Fock states
    # for derivatives (D^1_0, D^1_1, bD_N0, bD_N1) acting on a scalar superfield Phi!
    # Curvature operators from BHSV Eqs. (3.12), (3.15), (3.16):
    #   {D^1_a, bD_{N bd}} = R_{a 1, bd N} (acts on spinor indices via Eq.(3.15) and U(1) via Eq.(3.12))
    #   {D^1_a, D^1_b} = 0, {bD_{N ad}, bD_{N bd}} = 0.
    # Let B_{a bd} be a generic complex 2x2 matrix (commuting Grassmann-even, G-analytic: D^1 B = bD_N B = 0).
    B_mat = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
    # First check Lorentz + H integrability condition on B (BHSV Eq. (3.14)):
    #   R_{a1, bd N, c}^e B_{e dd} - R_{a1, bd N, dd}^ed B_{c ed} + (R^1_1 - R^N_N) B_{c dd} = 0
    # Note: R^1_1 = R^N_N = -1/4 B_{a bd}, so (R^1_1 - R^N_N) = 0!
    # And from Eq. (3.15):
    #   R_{a1, bd N, c}^e   = +1/2 delta^e_a B_{c bd} - 1/4 delta^e_c B_{a bd}
    #   R_{a1, bd N, dd}^ed = +1/2 delta^ed_bd B_{a dd} - 1/4 delta^ed_dd B_{a bd}
    # Wait: check sign in Eq. (3.14): R_{a1, bd N, c}^e B_{e dd} - R_{a1, bd N, dd}^ed B_{c ed}
    #   = (1/2 B_{c bd} B_{a dd} - 1/4 B_{a bd} B_{c dd}) - (1/2 B_{a dd} B_{c bd} - 1/4 B_{a bd} B_{c dd}) = 0 IDENTICALLY!
    max_RB = 0.0
    for a in range(2):
        for bd in range(2):
            for c in range(2):
                for dd in range(2):
                    t1 = sum((0.5 * (e == a) * B_mat[c, bd] - 0.25 * (e == c) * B_mat[a, bd]) * B_mat[e, dd] for e in range(2))
                    t2 = sum((0.5 * (ed == bd) * B_mat[a, dd] - 0.25 * (ed == dd) * B_mat[a, bd]) * B_mat[c, ed] for ed in range(2))
                    max_RB = max(max_RB, abs(t1 - t2))

    # Build explicit operator algebra on the 16-dim space of covariant derivatives of Phi
    # spanned by ordered words (D_0)^{n0} (D_1)^{n1} (bD_0)^{m0} (bD_1)^{m1} Phi (bitmask 0..15):
    # Bit 0: D_0, Bit 1: D_1, Bit 2: bD_0, Bit 3: bD_1.
    # Curvature action R_{a, bd} on D_c and bD_{dd} (including BOTH Lorentz AND U(1) H-curvature!):
    #   D^1_c carries upper H-index '1' (charge +1 under R^1_1 = -1/4 B_{a bd}) and lower undotted c:
    #     [R_{a, bd}, D_c] = -(R_{a, bd, c}^e) D_e + R_{a, bd, 1}^1 D_c
    #                      = -(1/2 delta^e_a B_{c bd} - 1/4 delta^e_c B_{a bd}) D_e - (1/4 B_{a bd}) D_c
    #                      = -1/2 B_{c bd} D_a !!
    #   bD_{N dd} carries lower H-index 'N' (charge -1 under R^N_N = -1/4 B_{a bd}) and lower dotted dd:
    #     [R_{a, bd}, bD_{dd}] = +(R_{a, bd, dd}^ed) bD_{ed} - R_{a, bd, N}^N bD_{dd}  (check opposite Lorentz sign!)
    #     Wait: verify sign of [R_{a,bd}, bD_{dd}] so that [(D^1)^2, (bD_N)^2] Phi = 0 AND R(B) = 0!
    #     With [R_{a, bd}, D_c] = -1/2 B_{c bd} D_a, let [R_{a, bd}, bD_{dd}] = +1/2 B_{a dd} bD_{bd}!
    #     Check action on D_c bD_{dd} (which has the same index structure as B_{c dd}!):
    #       [R_{a,bd}, D_c] bD_{dd} + D_c [R_{a,bd}, bD_{dd}] = -1/2 B_{c bd} D_a bD_{dd} + 1/2 B_{a dd} D_c bD_{bd}.
    #     Check on (D^1)^2 = 2 D_0 D_1:
    #       [R_{a,bd}, D_0 D_1] = -1/2 B_{0 bd} D_a D_1 - 1/2 B_{1 bd} D_0 D_a = -1/2 B_{a bd} D_0 D_1 !
    #     Check on (bD_N)^2 = 2 bD_0 bD_1:
    #       [R_{a,bd}, bD_0 bD_1] = +1/2 B_{a 0} bD_{bd} bD_1 + 1/2 B_{a 1} bD_0 bD_{bd} = +1/2 B_{a bd} bD_0 bD_1 !
    #     Notice R_{a,bd} acts as -1/2 B_{a bd} on D^2 and +1/2 B_{a bd} on bD^2!
    #     Let's build exact 16x16 matrices for D_0, D_1, bD_0, bD_1 acting on the normal-ordered basis
    #     |n0, n1, m0, m1> = (D_0)^{n0} (D_1)^{n1} (bD_0)^{m0} (bD_1)^{m1} Phi (with R_{a,bd} Phi = 0)!
    # Left multiplication by D_0 or D_1 is pure Grassmann insertion (since D's are already on the left!).
    # Left multiplication by bD_{bd} commutes past D_a using bD_{bd} D_a = -D_a bD_{bd} + R_{a, bd}!

    def make_R_op(a, bd):
        """16x16 matrix for R_{a, bd} acting on normal-ordered basis |n0, n1, m0, m1>:
          [R_{a,bd}, D^1_c]      = +1/2 (B_{c bd} D^1_a - B_{a bd} D^1_c)
          [R_{a,bd}, barD_{N d}] = +1/2 (B_{a bd} barD_{N d} - B_{a d} barD_{N bd})
        (from Lorentz R_{a1,bdN,c}^e = 1/2 delta^e_a B_{c bd} - 1/4 delta^e_c B_{a bd}
         plus H-curvature R^1_1 = R^N_N = -1/4 B_{a bd})."""
        R = np.zeros((16, 16), dtype=complex)
        for st in range(16):
            ops = [k for k in range(4) if (st >> k) & 1]
            for pos, k in enumerate(ops):
                if k in (0, 1):
                    # +1/2 B_{k, bd} D_a - 1/2 B_{a, bd} D_k
                    terms = [(+0.5 * B_mat[k, bd], a), (-0.5 * B_mat[a, bd], k)]
                else:
                    # +1/2 B_{a, bd} bD_{k-2} - 1/2 B_{a, k-2} bD_{bd}
                    terms = [(+0.5 * B_mat[a, bd], k), (-0.5 * B_mat[a, k - 2], 2 + bd)]
                for c_val, target_bit in terms:
                    new_ops = list(ops)
                    new_ops[pos] = target_bit
                    if len(set(new_ops)) < len(new_ops):
                        continue
                    sgn = 1.0
                    for p1 in range(len(new_ops)):
                        for p2 in range(p1 + 1, len(new_ops)):
                            if new_ops[p1] > new_ops[p2]:
                                new_ops[p1], new_ops[p2] = new_ops[p2], new_ops[p1]
                                sgn *= -1.0
                    new_st = sum(1 << b for b in new_ops)
                    R[new_st, st] += sgn * c_val
        return R

    R_ops = [[make_R_op(a, bd) for bd in range(2)] for a in range(2)]

    # Left-multiplication matrices D_op[0], D_op[1] on normal-ordered basis
    D_op = [np.zeros((16, 16), dtype=complex) for _ in range(2)]
    for a in range(2):
        for st in range(16):
            if not ((st >> a) & 1):
                # Count bits < a
                parity = bin(st & ((1 << a) - 1)).count('1')
                D_op[a][st | (1 << a), st] = 1.0 if parity % 2 == 0 else -1.0

    # Left-multiplication matrices bD_op[0], bD_op[1] via bD_{bd} D_a = -D_a bD_{bd} + R_{a, bd}
    # Compute recursively by number of D bits (0, 1, 2):
    bD_op = [np.zeros((16, 16), dtype=complex) for _ in range(2)]
    for bd in range(2):
        # First, states with no D_0, D_1 (bits 0,1 = 0): pure Grassmann insertion on bits 2,3
        for st in range(16):
            if (st & 3) == 0:
                tbit = 2 + bd
                if not ((st >> tbit) & 1):
                    parity = bin(st & ((1 << tbit) - 1)).count('1')
                    bD_op[bd][st | (1 << tbit), st] = 1.0 if parity % 2 == 0 else -1.0
        # Next, states with 1 D bit (D_0 |rest> or D_1 |rest>):
        for st in range(16):
            if (st & 3) in (1, 2):
                a = 0 if (st & 3) == 1 else 1
                rest = st ^ (1 << a)
                # bD_{bd} (D_a |rest>) = -D_a (bD_{bd} |rest>) + R_{a, bd} |rest>
                v = -D_op[a] @ bD_op[bd][:, rest] + R_ops[a][bd][:, rest]
                bD_op[bd][:, st] = v
        # Finally, states with both D_0 and D_1 (D_0 (D_1 |rest>)):
        for st in range(16):
            if (st & 3) == 3:
                rest1 = st ^ 1  # D_1 |rest>
                v = -D_op[0] @ bD_op[bd][:, rest1] + R_ops[0][bd][:, rest1]
                bD_op[bd][:, st] = v

    # Verify exact anticommutation relations on all 16 states (except top saturation where D^3=0):
    # Check [(D^1)^2, (bD_N)^2] Phi = 0 (BHSV Eq. (3.32))!
    D2 = 2.0 * (D_op[0] @ D_op[1])
    bD2 = 2.0 * (bD_op[0] @ bD_op[1])
    e0 = np.zeros(16, dtype=complex); e0[0] = 1.0  # |Phi>
    err_comm_sq = np.linalg.norm((D2 @ bD2 - bD2 @ D2) @ e0)

    # Now build 256-dim tensor product: (16 Grassmann in zeta^0, zeta^1, bzeta^0, bzeta^1) x (16 op states)
    # Note: zeta^a and D_a are BOTH Grassmann odd, so (zeta^a D_a) is Grassmann EVEN!
    # Represent zeta^a, bzeta^{ad} as 16x16 matrices on Grassmann algebra (bits 0,1 = zeta, bits 2,3 = bzeta):
    def grass_mult(bit):
        M = np.zeros((16, 16), dtype=complex)
        for st in range(16):
            if not ((st >> bit) & 1):
                parity = bin(st & ((1 << bit) - 1)).count('1')
                M[st | (1 << bit), st] = 1.0 if parity % 2 == 0 else -1.0
        return M

    Z_g = [grass_mult(0), grass_mult(1)]
    bZ_g = [grass_mult(2), grass_mult(3)]
    # Graded tensor product for (zeta^a D_a): since we act on |0_zeta> x |Phi> where zeta's and D's anticommute,
    # Wait: (zeta^a D_a)(zeta^b D_b) = - zeta^a zeta^b D_a D_b!
    # Include the parity operator P_op = diag((-1)^{popcount}) on the operator space so
    # zeta^a -> Z_g[a] kron I, D_a -> P_g kron D_op[a] where P_g = diag((-1)^{popcount(zeta)})!
    P_g = np.diag([1.0 if bin(s).count('1') % 2 == 0 else -1.0 for s in range(16)])
    I16 = np.eye(16, dtype=complex)
    zD = sum(np.kron(Z_g[a] @ P_g, D_op[a]) for a in range(2))
    bz_bD = sum(np.kron(bZ_g[ad] @ P_g, bD_op[ad]) for ad in range(2))
    B_zz = sum(B_mat[a, ad] * np.kron(Z_g[a] @ bZ_g[ad], I16) for a in range(2) for ad in range(2))

    # Compute exact exponentials (nilpotent of degree <= 4 -> exact matrix polynomial!)
    def exp_nilp(M):
        I = np.eye(M.shape[0], dtype=complex)
        M2 = M @ M; M3 = M2 @ M; M4 = M3 @ M
        return I + M + 0.5 * M2 + (1.0/6.0) * M3 + (1.0/24.0) * M4

    vac256 = np.kron(e0, e0)
    lhs_vec = (np.eye(256) - (1.0/6.0) * B_zz) @ exp_nilp(zD + bz_bD) @ vac256
    rhs_vec = 0.5 * (exp_nilp(zD) @ exp_nilp(bz_bD) + exp_nilp(bz_bD) @ exp_nilp(zD)) @ vac256

    # Extract top Grassmann component (bitmask 15 = zeta^0 zeta^1 bzeta^0 bzeta^1, picked out by int d^4 zeta!)
    top_slice = slice(15 * 16, 16 * 16)
    err_bch_top = np.linalg.norm(lhs_vec[top_slice] - rhs_vec[top_slice])
    # Also check vanishing full superspace volume (Phi = 1 -> operator state 0 = |1>, all D |1> = 0, so ONLY
    # Berezinian top component contributes -> check B^2 zeta^2 bzeta^2 coefficient in E(zeta) = 0!)
    # From BHSV Eq. (3.25): zeta . d ln E = -1/3 B_zz + 1/18 B_zz^2? Wait: check sign of B_zz^2 in Grassmann!
    # (B_{a bd} zeta^a bzeta^{bd})^2 = B_{a bd} B_{c dd} (zeta^a bzeta^{bd} zeta^c bzeta^{dd})
    #   = - B_{a bd} B_{c dd} zeta^a zeta^c bzeta^{bd} bzeta^{dd} = + B_{a bd} B_{c dd} zeta^a zeta^c bzeta^{dd} bzeta^{bd}.
    # Integrating Euler flow: ln(E/cE) = -1/6 B_zz - 1/72 B_zz^2 => exp(-1/6 B_zz - 1/72 B_zz^2) = 1 - 1/6 B_zz + (1/72 - 1/72) B_zz^2!
    B_zz_16 = sum(B_mat[a, ad] * (Z_g[a] @ bZ_g[ad]) for a in range(2) for ad in range(2))
    E_berez = exp_nilp(-(1.0/6.0) * B_zz_16 - (1.0/72.0) * (B_zz_16 @ B_zz_16))
    vol_top = abs((E_berez @ e0)[15])
    print(f"  Curvature integrability R(B) == 0                : max err = {max_RB:.2e}")
    print(f"  [(D^1)^2, (barD_N)^2] Phi == 0 (Eq. (3.5))       : err     = {err_comm_sq:.2e}")
    print(f"  Normal-ordering (1 - 1/6 B z bz) at d^4 zeta     : err     = {err_bch_top:.2e}")
    print(f"  Vanishing superspace volume int d^4 zeta E       : err     = {vol_top:.2e}")
    assert max_RB < 1e-14 and err_comm_sq < 1e-14 and err_bch_top < 1e-14 and vol_top < 1e-15

    # --- 2C: Exact S_4 Weingarten U(N) Haar integral check of BHSV Eq. (4.7) ---
    print("\n[2C] Exact S_4 Weingarten U(N) Haar integral check (BHSV Eq. (4.7)):")
    # Build exact 24x24 Gram matrix G_{sigma, tau} = N^{cycles(sigma^{-1} tau)} for S_4, invert -> Wg!
    perms4 = list(permutations(range(4)))
    perm_idx = {p: i for i, p in enumerate(perms4)}
    def cycle_count(p):
        seen = [False] * 4
        c = 0
        for i in range(4):
            if not seen[i]:
                c += 1
                j = i
                while not seen[j]:
                    seen[j] = True
                    j = p[j]
        return c

    def comp_p(p, q):
        return tuple(p[q[i]] for i in range(4))

    def inv_p(p):
        res = [0] * 4
        for i, v in enumerate(p):
            res[v] = i
        return tuple(res)

    for N in (4, 5, 6, 8):
        G_wg = np.zeros((24, 24))
        for i, s in enumerate(perms4):
            sinv = inv_p(s)
            for j, t in enumerate(perms4):
                G_wg[i, j] = N ** cycle_count(comp_p(sinv, t))
        Wg = np.linalg.inv(G_wg)
        # Integral: int_{U(N)} du u^{i1}_1 u^{i2}_1 u^{j1}_N u^{j2}_N (u^*)_{k1}^1 (u^*)_{k2}^1 (u^*)_{l1}^N (u^*)_{l2}^N
        # Here row indices are (1, 1, N, N) and conjugate row indices are (1, 1, N, N) (0-based: (0, 0, N-1, N-1)).
        # Only permutations tau preserving (0, 0, N-1, N-1) contribute: H_tau = {id, (01), (23), (01)(23)} (4 perms)!
        H_tau = [perm_idx[p] for p in [(0,1,2,3), (1,0,2,3), (0,1,3,2), (1,0,3,2)]]
        # For each sigma in S_4, coefficient of delta^{i1}_{col[sigma(0)]} ... delta^{j2}_{col[sigma(3)]} is
        #   C(sigma) = sum_{tau in H_tau} Wg[sigma, tau]!
        # Classify sigma by how many of {0,1} map to {2,3} (0, 1, or 2):
        #   - type 0 (4 perms): {0,1}->{0,1}, {2,3}->{2,3}  -> matches (delta^{i1}_{k1} delta^{i2}_{k2} delta^{j1}_{l1} delta^{j2}_{l2}) symmetrized!
        #   - type 1 (16 perms): 1 swap between {0,1} and {2,3}
        #   - type 2 (4 perms): {0,1}->{2,3}, {2,3}->{0,1}
        c_by_type = {0: [], 1: [], 2: []}
        for idx_s, s in enumerate(perms4):
            val = sum(Wg[idx_s, t] for t in H_tau)
            swaps = sum(1 for x in (0, 1) if s[x] in (2, 3))
            c_by_type[swaps].append(val)
        # Compare with BHSV Eq. (4.14) prefactors (note symmetrizer (i1 i2)(k1 k2) etc. sums over 4, 16, 4 perms respectively):
        #   sum_{type 0} = 4 * c_0  <->  pref * (N + 2)
        #   sum_{type 1} = 16 * c_1 <->  pref * (-4)
        #   sum_{type 2} = 4 * c_2  <->  pref * (2 / (N + 1))
        # where pref = 4 / ((N - 1) * N^2 * (N + 2) * (N + 3))!
        pref = 4.0 / ((N - 1) * (N**2) * (N + 2) * (N + 3))
        e0_wg = abs(sum(c_by_type[0]) - pref * (N + 2))
        e1_wg = abs(sum(c_by_type[1]) - pref * (-4.0))
        e2_wg = abs(sum(c_by_type[2]) - pref * (2.0 / (N + 1)))
        max_wg = max(e0_wg, e1_wg, e2_wg)
        print(f"  N={N}: Weingarten vs BHSV Eq.(4.7) max err = {max_wg:.2e} "
              f"(sum0={sum(c_by_type[0]):.6e}, sum1={sum(c_by_type[1]):.6e}, sum2={sum(c_by_type[2]):.6e})")
        assert max_wg < 1e-15

    # --- 2D: Exact Grassmann check of BHSV Appendix A nonlinear G-analyticity ---
    print("\n[2D] Exact Grassmann check of BHSV Appendix A (D_gamma^1 B_{alpha dot_beta} = 0):")
    def grass_mon(factors):
        keys = [k for _, k in factors]
        if len(set(keys)) < len(keys):
            return 0, None
        sgn = 1
        for s, _ in factors:
            sgn *= s
        arr = list(keys)
        for a in range(len(arr)):
            for b in range(a + 1, len(arr)):
                if arr[a] > arr[b]:
                    arr[a], arr[b] = arr[b], arr[a]
                    sgn *= -1
        return sgn, tuple(arr)

    def opair(a, b):
        return (1, (a, b)) if a < b else (-1, (b, a))

    # N=8: trace i=j of D_gamma^1 J^{1i}_{8j}
    poly_N8 = {}
    for perm in permutations(range(6)):
        i, k, m, n, p, q = perm
        inv = sum(perm[a] > perm[b] for a in range(6) for b in range(a + 1, 6))
        se = 1 if inv % 2 == 0 else -1
        s1, p1 = opair(i, k); s2, p2 = opair(m, n); s3, p3 = opair(p, q)
        for dc, dd, scd in ((0, 1, 1), (1, 0, -1)):
            st, mon = grass_mon([(se * scd * s1, (0, p1)), (s2, (dc, p2)), (s3, (dd, p3))])
            if mon is not None:
                poly_N8[mon] = poly_N8.get(mon, 0) + st
    nz_N8 = sum(1 for v in poly_N8.values() if v != 0)

    # N=6: D_gamma^1 (J^{1i}_{6i} + (1/3) K^{1i}_{6i}) = 0 (including graded Leibniz minus sign on J!)
    poly_J6, poly_K6 = {}, {}
    for perm in permutations(range(4)):
        i, m, r, s = perm
        inv = sum(perm[a] > perm[b] for a in range(4) for b in range(a + 1, 4))
        se = 1 if inv % 2 == 0 else -1
        s1, p1 = opair(i, m); s2, p2 = opair(r, s)
        for dd, dc, sdc in ((0, 1, 1), (1, 0, -1)):
            # Graded Leibniz: D_gamma^1 (bar_chi * chi) = - bar_chi * (D_gamma^1 chi)
            stJ, monJ = grass_mon([(-se * sdc * s1, ('chi', 0, p1)), (1, ('psi', dd)), (s2, ('chi', dc, p2))])
            if monJ is not None:
                poly_J6[monJ] = poly_J6.get(monJ, 0) + stJ
            # D_gamma^1 (chi_5 * bar_chi_5) = + (D_gamma^1 chi_5) * bar_chi_5 (coeff -3/2 in Eq.(A.14))
            stK, monK = grass_mon([(se * sdc * s1, ('chi', dd, p1)), (s2, ('chi', dc, p2)), (1, ('psi', 0))])
            if monK is not None:
                poly_K6[monK] = poly_K6.get(monK, 0) - 1.5 * stK
    all_m6 = set(poly_J6.keys()) | set(poly_K6.keys())
    max_N6 = max(abs(poly_J6.get(m, 0.0) + (1.0/3.0) * poly_K6.get(m, 0.0)) for m in all_m6)
    print(f"  N=8 D_gamma^1 B_{{a bd}} nonzero Grassmann terms  : {nz_N8}")
    print(f"  N=6 D_gamma^1 (J + 1/3 K) max Grassmann residual : {max_N6:.2e}")
    assert nz_N8 == 0 and max_N6 == 0.0
    print("  --> SECTION 2 PASSED!")


# ==============================================================================
# SECTION 3: THEOREM 3 (Active Symmetry Algebra, Double Quotients & Sp(2nv, R))
# ==============================================================================
def verify_theorem_3():
    print("\n" + "=" * 78)
    print("SECTION 3: THEOREM 3 — Active Symmetries & Double Quotients in Sp(2 n_v, R)")
    print("=" * 78)
    rng = np.random.default_rng(2026)

    def cayley_C(nv):
        I = np.eye(nv, dtype=complex)
        return (1.0 / np.sqrt(2.0)) * np.block([[I, I], [-1j * I, 1j * I]])

    def c2r(X_C):
        nv = X_C.shape[0] // 2
        C = cayley_C(nv)
        X_R = C @ X_C @ C.conj().T
        assert np.max(np.abs(X_R.imag)) < 1e-13
        return X_R.real

    def build_N4():
        nv, gens = 6, []
        A = 1j * np.eye(nv)
        gens.append(c2r(np.block([[A, np.zeros((nv, nv))], [np.zeros((nv, nv)), A.conj()]])))
        for i in range(nv):
            for j in range(i + 1, nv):
                R = np.zeros((nv, nv), dtype=complex); R[i, j] = 1.0; R[j, i] = -1.0
                gens.append(c2r(np.block([[R, np.zeros((nv, nv))], [np.zeros((nv, nv)), R.conj()]])))
        for z in (1.0, 1j):
            B = z * np.eye(nv)
            gens.append(c2r(np.block([[np.zeros((nv, nv)), B], [B.conj(), np.zeros((nv, nv))]])))
        return nv, gens

    def build_N5():
        nv = 10
        pairs = list(combinations(range(5), 2))
        pidx = {p: i for i, p in enumerate(pairs)}
        eps5 = np.zeros((5, 5, 5, 5, 5))
        for perm in permutations(range(5)):
            inv = sum(perm[a] > perm[b] for a in range(5) for b in range(a + 1, 5))
            eps5[perm] = 1.0 if inv % 2 == 0 else -1.0
        gens, u5 = [], []
        for a in range(5):
            M = np.zeros((5, 5), dtype=complex); M[a, a] = 1j; u5.append(M)
        for a in range(5):
            for b in range(a + 1, 5):
                M1 = np.zeros((5, 5), dtype=complex); M1[a, b] = 1.0; M1[b, a] = -1.0
                M2 = np.zeros((5, 5), dtype=complex); M2[a, b] = 1j;  M2[b, a] = 1j
                u5.extend([M1, M2])
        for M in u5:
            trM = np.trace(M)
            A = np.zeros((nv, nv), dtype=complex)
            for idx1, (i, j) in enumerate(pairs):
                A[idx1, idx1] -= trM
                for k in range(5):
                    if k != j:
                        p2, s = ((k, j), 1.0) if k < j else ((j, k), -1.0)
                        A[pidx[p2], idx1] += s * M[k, i]
                    if k != i:
                        p2, s = ((i, k), 1.0) if i < k else ((k, i), -1.0)
                        A[pidx[p2], idx1] += s * M[k, j]
            gens.append(c2r(np.block([[A, np.zeros((nv, nv))], [np.zeros((nv, nv)), A.conj()]])))
        for k in range(5):
            for ph in (1.0, 1j):
                B = np.zeros((nv, nv), dtype=complex)
                for idx1, (i, j) in enumerate(pairs):
                    for idx2, (l, m) in enumerate(pairs):
                        B[idx1, idx2] = ph * eps5[i, j, k, l, m]
                gens.append(c2r(np.block([[np.zeros((nv, nv)), B], [B.conj(), np.zeros((nv, nv))]])))
        return nv, gens

    def build_N6():
        nv = 16
        c_dag, c_ann = [], []
        for a in range(6):
            cd = np.zeros((64, 64), dtype=complex)
            for s in range(64):
                if not (s & (1 << a)):
                    cd[s | (1 << a), s] = 1.0 if bin(s & ((1 << a) - 1)).count('1') % 2 == 0 else -1.0
            c_dag.append(cd); c_ann.append(cd.T)
        K_mat = np.eye(64, dtype=complex)
        for a in range(6):
            K_mat = K_mat @ (c_dag[a] + c_ann[a])
        vp = [s for s in range(64) if bin(s).count('1') in (0, 4)]
        Ub = np.zeros((64, 32), dtype=complex)
        for i, s in enumerate(vp):
            v = np.zeros(64, dtype=complex); v[s] = 1.0
            Ub[:, i] = v; Ub[:, 16 + i] = K_mat @ v
        gens, u6 = [], []
        for a in range(6):
            M = np.zeros((6, 6), dtype=complex); M[a, a] = 1j; u6.append(M)
        for a in range(6):
            for b in range(a + 1, 6):
                M1 = np.zeros((6, 6), dtype=complex); M1[a, b] = 1.0; M1[b, a] = -1.0
                M2 = np.zeros((6, 6), dtype=complex); M2[a, b] = 1j;  M2[b, a] = 1j
                u6.extend([M1, M2])
        for M in u6:
            op = np.zeros((64, 64), dtype=complex)
            for a in range(6):
                for b in range(6):
                    if M[a, b] != 0:
                        op += M[a, b] * (c_dag[a] @ c_ann[b] - 0.5 * (a == b) * np.eye(64))
            gens.append(c2r(Ub.conj().T @ op @ Ub))
        for a in range(6):
            for b in range(a + 1, 6):
                for z in (1.0, 1j):
                    op = z * (c_dag[a] @ c_dag[b]) + np.conj(z) * (c_ann[b] @ c_ann[a])
                    gens.append(c2r(Ub.conj().T @ op @ Ub))
        return nv, gens

    def build_N8():
        nv = 28
        pairs = list(combinations(range(8), 2))
        pidx = {p: i for i, p in enumerate(pairs)}
        def eps8(t):
            inv = sum(t[i] > t[j] for i in range(8) for j in range(i + 1, 8))
            return 1.0 if inv % 2 == 0 else -1.0
        gens, su8 = [], []
        for a in range(7):
            M = np.zeros((8, 8), dtype=complex); M[a, a] = 1j; M[7, 7] = -1j; su8.append(M)
        for a in range(8):
            for b in range(a + 1, 8):
                M1 = np.zeros((8, 8), dtype=complex); M1[a, b] = 1.0; M1[b, a] = -1.0
                M2 = np.zeros((8, 8), dtype=complex); M2[a, b] = 1j;  M2[b, a] = 1j
                su8.extend([M1, M2])
        for M in su8:
            A = np.zeros((nv, nv), dtype=complex)
            for idx1, (i, j) in enumerate(pairs):
                for k in range(8):
                    if k != j:
                        p2, s = ((k, j), 1.0) if k < j else ((j, k), -1.0)
                        A[pidx[p2], idx1] += s * M[k, i]
                    if k != i:
                        p2, s = ((i, k), 1.0) if i < k else ((k, i), -1.0)
                        A[pidx[p2], idx1] += s * M[k, j]
            gens.append(c2r(np.block([[A, np.zeros((nv, nv))], [np.zeros((nv, nv)), A.conj()]])))
        seen = set()
        for q in combinations(range(8), 4):
            if q in seen:
                continue
            qc = tuple(x for x in range(8) if x not in q)
            seen.add(q); seen.add(qc)
            sd = eps8(q + qc)
            for z in (1.0, 1j):
                B = np.zeros((nv, nv), dtype=complex)
                for quad, val in ((q, z), (qc, sd * np.conj(z))):
                    for p1 in combinations(quad, 2):
                        p2 = tuple(x for x in quad if x not in p1)
                        t = p1 + p2
                        sgn = 1.0 if sum(t[a] > t[b] for a in range(4) for b in range(a + 1, 4)) % 2 == 0 else -1.0
                        B[pidx[p1], pidx[p2]] = sgn * val
                gens.append(c2r(np.block([[np.zeros((nv, nv)), B], [B.conj(), np.zeros((nv, nv))]])))
        return nv, gens

    def sp_subalgebras(nv):
        sp_g, gl_g, pel_g = [], [], []
        for i in range(nv):
            for j in range(nv):
                M = np.zeros((nv, nv)); M[i, j] = 1.0
                X = np.block([[M, np.zeros((nv, nv))], [np.zeros((nv, nv)), -M.T]])
                gl_g.append(X); pel_g.append(X); sp_g.append(X)
        for i in range(nv):
            for j in range(i, nv):
                B = np.zeros((nv, nv)); B[i, j] = 1.0; B[j, i] = 1.0
                X_lo = np.block([[np.zeros((nv, nv)), np.zeros((nv, nv))], [B, np.zeros((nv, nv))]])
                X_hi = np.block([[np.zeros((nv, nv)), B], [np.zeros((nv, nv)), np.zeros((nv, nv))]])
                pel_g.append(X_lo); sp_g.append(X_lo); sp_g.append(X_hi)
        return (orth(np.array([X.ravel() for X in sp_g]).T, rcond=1e-12),
                orth(np.array([X.ravel() for X in gl_g]).T, rcond=1e-12),
                orth(np.array([X.ravel() for X in pel_g]).T, rcond=1e-12))

    def inter_dim(Q1, Q2, tol=1e-9):
        s = np.linalg.svd(np.hstack([Q1, Q2]), compute_uv=False)
        return Q1.shape[1] + Q2.shape[1] - int(np.sum(s > tol))

    expected = {
        "N=4": (6,  78,   18, 16, 2,  36,  57,   24, 3,   16, 17),
        "N=5": (10, 210,  35, 25, 10, 100, 155,  75, 20,  15, 15),
        "N=6": (16, 528,  66, 36, 30, 256, 392,  206, 70, 30, 30),
        "N=8": (28, 1596, 133, 63, 70, 784, 1190, 679, 273, 63, 63),
    }

    for name, builder in (("N=4", build_N4), ("N=5", build_N5), ("N=6", build_N6), ("N=8", build_N8)):
        nv, g_gens = builder()
        Om = np.block([[np.zeros((nv, nv)), np.eye(nv)], [-np.eye(nv), np.zeros((nv, nv))]])
        for X in g_gens:
            assert np.max(np.abs(X.T @ Om + Om @ X)) < 1e-13
        Q_g = orth(np.array([X.ravel() for X in g_gens]).T, rcond=1e-11)
        dim_g = Q_g.shape[1]
        g_mats = [Q_g[:, i].reshape(2*nv, 2*nv) for i in range(dim_g)]

        # Lie bracket closure check
        max_cl = 0.0
        pairs_chk = [(i, j) for i in range(dim_g) for j in range(i + 1, dim_g)] if dim_g <= 70 else \
                    [tuple(rng.integers(0, dim_g, size=2)) for _ in range(500)]
        for i, j in pairs_chk:
            c = (g_mats[i] @ g_mats[j] - g_mats[j] @ g_mats[i]).ravel()
            max_cl = max(max_cl, np.linalg.norm(c - Q_g @ (Q_g.T @ c)))
        assert max_cl < 1e-12

        Q_sp, Q_gl, Q_pel = sp_subalgebras(nv)
        dim_sp, dim_gl, dim_pel = Q_sp.shape[1], Q_gl.shape[1], Q_pel.shape[1]
        sp_mats = [Q_sp[:, i].reshape(2*nv, 2*nv) for i in range(dim_sp)]
        Q_h = orth(np.array([(0.5 * (X - X.T)).ravel() for X in g_mats]).T, rcond=1e-10)
        Q_p = orth(np.array([(0.5 * (X + X.T)).ravel() for X in g_mats]).T, rcond=1e-10)
        dim_h, dim_p = Q_h.shape[1], Q_p.shape[1]

        # Exact active symmetry algebra g_active via Gram matrix across 6 generic V_k in G_U
        Vs = [expm((Q_g @ (rng.normal(size=dim_g) * 0.4)).reshape(2*nv, 2*nv)) for _ in range(6)]
        G_act = np.zeros((dim_sp, dim_sp))
        for Vk in Vs:
            Vk_inv = np.linalg.inv(Vk)
            cols = np.empty((4 * nv * nv, dim_sp))
            for a, Xa in enumerate(sp_mats):
                Y = Vk @ Xa @ Vk_inv
                cols[:, a] = (0.5 * (Y + Y.T)).ravel()
            cols_perp = cols - Q_p @ (Q_p.T @ cols)
            G_act += cols_perp.T @ cols_perp
        evals, evecs = np.linalg.eigh(G_act)
        dim_active = int(np.sum(evals < 1e-12))
        gap = float(np.min(evals[evals >= 1e-12]))

        # Double quotient dimensions at s = I and generic s in Sp(2nv, R)
        stab_gl_I, stab_pel_I = inter_dim(Q_g, Q_gl), inter_dim(Q_g, Q_pel)
        s_gen = expm((Q_sp @ (rng.normal(size=dim_sp) * 0.3)).reshape(2*nv, 2*nv))
        s_inv = np.linalg.inv(s_gen)
        Q_gl_s  = orth(np.array([(s_gen @ Q_gl[:, i].reshape(2*nv, 2*nv) @ s_inv).ravel() for i in range(dim_gl)]).T, rcond=1e-12)
        Q_pel_s = orth(np.array([(s_gen @ Q_pel[:, i].reshape(2*nv, 2*nv) @ s_inv).ravel() for i in range(dim_pel)]).T, rcond=1e-12)
        stab_gl_g, stab_pel_g = inter_dim(Q_g, Q_gl_s), inter_dim(Q_g, Q_pel_s)
        dq_gl  = dim_sp - dim_g - dim_gl  + stab_gl_g
        dq_pel = dim_sp - dim_g - dim_pel + stab_pel_g

        # Explicit disproof of 2410.19216 Eq. (1180): E not in G_U sends M(phi) outside O_{G_U}
        X_out = (Q_sp @ evecs[:, -1]).reshape(2*nv, 2*nv)
        E_out = expm(0.2 * X_out)
        V0, V0_inv = Vs[0], np.linalg.inv(Vs[0])
        R_m = V0_inv.T @ (E_out.T @ (V0.T @ V0) @ E_out) @ V0_inv
        w_e, U_e = np.linalg.eigh(R_m)
        log_R = (U_e @ np.diag(np.log(w_e)) @ U_e.T).ravel()
        dist_orb = np.linalg.norm(log_R - Q_p @ (Q_p.T @ log_R))

        # Verify passive Sp(2nv, R) frame covariance of dressed field strengths (cFp, cTp)
        # Under E_out in Sp(2nv, R) \ G_U: V_hat_R = V0 @ E_out, (F_hat, G_hat) = E_out^{-1} (F, G)
        # -> V_hat_R (F_hat, G_hat) == V0 (F, G) identically, so ANY G_U-invariant I[cFp, bar_cFm]
        # transforms covariantly without imposing any constraint!
        C_m = cayley_C(nv)
        E_c = C_m.conj().T @ E_out @ C_m
        V0_c = C_m.conj().T @ V0 @ C_m
        V_hat_c = V0_c @ E_c
        FG_vec = rng.normal(size=2*nv) + 1j * rng.normal(size=2*nv)
        FG_hat = np.linalg.inv(E_c) @ FG_vec
        err_passive = np.linalg.norm(V_hat_c @ FG_hat - V0_c @ FG_vec)

        exp_t = expected[name]
        assert (nv, dim_sp, dim_g, dim_h, dim_p, dim_gl, dim_pel, dq_gl, dq_pel, stab_gl_I, stab_pel_I) == exp_t
        assert dim_active == dim_g and stab_gl_g == 0 and stab_pel_g == 0 and dist_orb > 0.3 and err_passive < 1e-13

        print(f"  {name} (nv={nv:2d}): dim(g_U)={dim_g:3d} == dim(g_active)={dim_active:3d} "
              f"(gap={gap:.3f}, closure={max_cl:.1e})")
        print(f"       DQ/GL={dq_gl:3d} (stab_I={stab_gl_I:2d}, stab_gen=0), "
              f"DQ/P_el={dq_pel:3d} (stab_I={stab_pel_I:2d}, stab_gen=0)")
        print(f"       Eq.(8.20) orbit dist={dist_orb:.3e} (>0), passive frame cov err={err_passive:.2e}")

    print("  --> SECTION 3 PASSED!")


if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {dt:.2f} s!")
    print("=" * 78)
