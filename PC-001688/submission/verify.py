r"""
Verification suite for Physics Commons PC-1688 (PC-001688):
Symmetry origin of enhanced ultraviolet cancellations in four-dimensional supergravity.

Independently verifies all three theorems and all numerical/algebraic/Lie-theoretic
identities established in SOLUTION.md:
  1. Theorem 1 (All-Order Unbroken-Local-H Auxiliary-Field Symplectic Master Action,
     Explicit O(lambda) Closure & M-Cancellation in 4D N=8 and N=5 Supergravity,
     and Audit of Kallosh-Yamada arXiv:2304.10514 Secs. 4 & 6):
     - 1A. Sign audit of arXiv:2304.10514 Eqs. (4.3), (4.5)-(4.7) and exact all-order
           deformed twisted self-duality & duality-relation check.
     - 1B. Spacetime-dependent coset vielbein V(x) (nonzero P_mu, Q_mu) with
           nonlinear counterterm I = I_2 + I_4 at finite lam = 0.05: off-shell
           Bianchi identity, all-order M-free envelope theorem, and exact
           O(lam)/O(lam^2) split (bosonic vector-scalar sector).
     - 1C. Curved-spacetime vielbein variation delta e^a_mu (general & symmetric
           metric delta g_{mu nu}) for nonlinear I_2 + I_4 at lam = 0.08.
     - 1D. Repaired 2-component spinor audit of arXiv:2304.10514 Sec. 6.3 on a
           periodic 4D lattice (5^4 = 625 sites): classical SUSY at dF = 0, exact
           Bianchi residual at dF != 0, off-shell identity delta_eps F_{ab} = -2 E_(a eps_b),
           exact cancellation hat_delta_eps S_Dirac + lam delta_{eps, F} I = 0, and
           confirmation that the total O(lam) variation equals lam delta_{eps, barF} I
           = lam delta_{eps, cov}^{(0)} I (NOT lam(delta_F I + delta_barF I)).
     - 1E. Full 4D N=8 and N=5 de Wit-Nicolai supergravity explicit O(lambda) closure:
           (i)  Complete reconstruction of all 7 vector-gravitino-dilatino-scalar-graviton
                sectors (A1, A2, B, C, D1, D2, E) with two overdetermined checks,
                exact partial_mu eps(x) cancellation in tilde{D barJ}^+ - delta_{cov,(0)} O^+,
                full nonlinear quadratic polynomial Q(cF^+, barcF^-) = Q_grav + Q_Sig + Q_O = 0,
                and full nonlinear O(lam) M-cancellation for hat_delta S_vec^cl at |M-I| > 1.2;
           (ii) Full spacetime-dependent 4D N=8 (E_{7(7)}/SU(8), nv=28) and consistent N=5
                truncation (SU(5,1)/U(5), nv=10) with nonconstant V(x) (nonzero P_mu, Q_mu,
                |M(x)-I| > 1.1), local eps_i(x) (partial_mu eps != 0), gravitini psi_{mu i},
                and dilatini chi_{ijk}: classical local SUSY at dF=0, exact Bianchi residual
                at dF!=0, pointwise L_1 = 0, exact off-shell O(lam) M-cancellation
                hat_delta S^cl + delta^cl I = delta_cov^(0) I, exact G-invariant Maxwell-Bianchi
                EOM identity D(cF^+-barO^-) - P^(O^+-barcF^-) = -(i/2) A d(tildeG^cl),
                and explicit check that fermion-dependent I re-introduces M at O(lam^2)
                via lam hat_delta_Psi I;
           (iii) True 4D periodic lattice (7^4 = 2401 sites, all 4 independent momenta
                k_0, k_1, k_2, k_3) verification for N=5 supergravity with |M-I| > 1.3.
     - 1F. Global N=1 remark: Kuzenko-Theisen (hep-th/0007231) SL(2,R)/U(1)
           globally N=1 supersymmetric Born-Infeld-dilaton-axion (BIDA) PDE and
           all-order bosonic match with S_hat_vec (explicitly scoped as global N=1,
           not a test of nonlinear local N>=5 supersymmetry).
  2. Theorem 2 (Principal-Bundle Local U(N) Invariance & Algebraic Verification
     of BHSV arXiv:1105.6087, Refuting Kallosh arXiv:2312.06794):
     - 2A. Principal U(N) & flag bundle F_{1,1}(N) = H\U(N) gauge invariance (N=4,5,6,8).
     - 2B. Exact 256-dim graded differential-operator algebra (BHSV Eqs. (2.35)-(3.5)).
     - 2C. Exact S_4 Weingarten U(N) Haar integral check of BHSV Eq. (4.7) (N=4,5,6,8).
     - 2D. Exact Grassmann verification of BHSV Appendix A nonlinear G-analyticity.
  3. Theorem 3 (Active Symmetry Algebra, Double Quotients & Passive Frame Covariance
     in Sp(2 n_v, R), Refuting Kallosh arXiv:2405.20275 & arXiv:2410.19216):
     - 3A-3D. Explicit matrix constructions of g_U subset sp(2 n_v, R), exact
              dim(g_active) = dim(g_U), disproof of arXiv:2410.19216 Eq. (8.20),
              exact double-quotient dimensions (highlighting pure N=4 counterexample),
              and passive Sp(2 n_v, R) covariance of S_hat_vec.

Requirements: Python 3 with standard library, numpy, and scipy only. No network access.
"""

import time
from itertools import combinations, permutations
import numpy as np
from scipy.linalg import expm, orth
from scipy.optimize import brentq


# ==============================================================================
# Shared 4D Lorentz / Levi-Civita / Clifford Utilities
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
LC_UP = np.einsum('ma,nb,rc,sd,abcd->mnrs', ETA, ETA, ETA, ETA, LC_DOWN)  # eps^{0123} = +1

def hodge_star(T):
    """(*T)_{mn} = 1/2 eps_{mnrs} T^{rs} in 4D Minkowski signature."""
    T_up = np.einsum('mr,ns,...rs->...mn', ETA, ETA, T)
    return 0.5 * np.einsum('mnrs,...rs->...mn', LC_DOWN, T_up)

def proj_sd(T):
    return 0.5 * (T - 1j * hodge_star(T))

def proj_asd(T):
    return 0.5 * (T + 1j * hodge_star(T))

def dot2(X, Y):
    Y_up = np.einsum('mr,ns,...rs->...mn', ETA, ETA, Y)
    return np.einsum('...mn,...mn->...', X, Y_up)

def _build_clifford_4d():
    s0 = np.eye(2, dtype=complex)
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    gam_up = np.zeros((4, 4, 4), dtype=complex)
    gam_up[0] = np.block([[np.zeros((2, 2)), -1j * s0], [-1j * s0, np.zeros((2, 2))]])
    for i, si in enumerate([s1, s2, s3], start=1):
        gam_up[i] = np.block([[np.zeros((2, 2)), 1j * si], [-1j * si, np.zeros((2, 2))]])
    gam_dn = np.einsum('mn,nab->mab', ETA, gam_up)
    gam5 = -1j * gam_up[0] @ gam_up[1] @ gam_up[2] @ gam_up[3]
    P_R = 0.5 * (np.eye(4) + gam5)
    P_L = 0.5 * (np.eye(4) - gam5)
    eps2 = np.array([[0, 1], [-1, 0]], dtype=complex)
    C_mat = np.block([[eps2, np.zeros((2, 2))], [np.zeros((2, 2)), -eps2]])
    gam2_up = np.zeros((4, 4, 4, 4), dtype=complex)
    gam2_dn = np.zeros((4, 4, 4, 4), dtype=complex)
    for m in range(4):
        for n in range(4):
            gam2_up[m, n] = 0.5 * (gam_up[m] @ gam_up[n] - gam_up[n] @ gam_up[m])
            gam2_dn[m, n] = 0.5 * (gam_dn[m] @ gam_dn[n] - gam_dn[n] @ gam_dn[m])
    gam3_up = np.zeros((4, 4, 4, 4, 4), dtype=complex)
    for m in range(4):
        for n in range(4):
            for r in range(4):
                if len({m, n, r}) == 3:
                    gam3_up[m, n, r] = gam_up[m] @ gam_up[n] @ gam_up[r]
    return gam_up, gam_dn, gam5, P_R, P_L, C_mat, gam2_up, gam2_dn, gam3_up


# ==============================================================================
# SECTION 1: THEOREM 1 (Aux-Field Master Action, Full N=8/N=5 O(lam) & 2304.10514)
# ==============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("SECTION 1: THEOREM 1 — Master Action, N=8/N=5 O(lam) Closure & 2304.10514 Audit")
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

    X_op = rng.normal(size=(nv, nv)) + 1j * rng.normal(size=(nv, nv))
    X_op = 0.5 * (X_op + X_op.conj().T) * 0.3
    Fp0 = (rng.normal(size=nv) + 1j * rng.normal(size=nv)) * 0.4
    Op0 = (rng.normal(size=nv) + 1j * rng.normal(size=nv)) * 0.2

    Gp_cl = A0bar_inv @ (B0.conj() @ Fp0 + 2.0 * Op0)
    cFp_cl = 0.5 * (A0 @ Gp_cl + B0 @ Fp0)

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

    def eval_L_quad(Fp_in, lam_in):
        cFp_c = 0.5 * (A0 @ (A0bar_inv @ (B0.conj() @ Fp_in + 2.0 * Op0)) + B0 @ Fp_in)
        M_lhs = np.eye(nv) - (lam_in**2) * (M0 @ X_op @ M0.conj() @ X_op.conj())
        cFp_d = np.linalg.solve(M_lhs, cFp_c - lam_in * (M0 @ X_op @ cFp_c.conj()))
        Gp_d = A0bar_inv @ (B0.conj() @ Fp_in + 2.0 * (Op0 - lam_in * X_op @ cFp_d.conj()))
        cTp_d = 0.5 * (A0.conj() @ Gp_d - B0.conj() @ Fp_in)
        L_val = (2.0 * (-0.125 * (Fp_in @ Gp_d) + 0.25 * (cFp_d @ cTp_d) - 0.5 * (cFp_d @ Op0)).real
                 + 0.5 * lam_in * (cFp_d @ X_op @ cFp_d.conj()).real)
        return L_val, Gp_d, cFp_d

    dFp0 = rng.normal(size=nv) + 1j * rng.normal(size=nv)
    eps_f = 1e-6
    Lp_f, _, _ = eval_L_quad(Fp0 + eps_f * dFp0, lam_q)
    Lm_f, _, _ = eval_L_quad(Fp0 - eps_f * dFp0, lam_q)
    dL_dF_num = (Lp_f - Lm_f) / (2.0 * eps_f)
    dL_dF_ana = -0.5 * (Gp_exact @ dFp0).real
    err_Gdef = abs(dL_dF_num - dL_dF_ana) / abs(dL_dF_ana)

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

    # --- 1D: Repaired 2-component spinor audit of 2304.10514 Sec. 6.3 ---
    print("\n[1D] Repaired 2-component spinor audit (2304.10514 Sec. 6.3, 5^4 4D grid):")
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
    bsig_mn = np.zeros((4, 4, 2, 2), dtype=complex)
    for mu in range(4):
        for nu in range(4):
            sig_mn[mu, nu] = 0.25 * (sig[mu] @ bsig[nu] - sig[nu] @ bsig[mu]) @ eps_dn
            bsig_mn[mu, nu] = 0.25 * eps_dn @ (bsig[mu] @ sig[nu] - bsig[nu] @ sig[mu])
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

    # Explicitly test UNCONSTRAINED F (dF != 0) to confirm classical SUSY uses dF = 0!
    F4_unc = rng_s.normal(size=sh4 + (4, 4)); F4_unc = 0.5 * (F4_unc - np.swapaxes(F4_unc, -1, -2))
    F4_unc_up = np.einsum('mr,ns,...rs->...mn', ETA, ETA, F4_unc)
    F4_unc_ab = np.einsum('mnab,...mn->...ab', sig_mn, F4_unc)
    dS_Max_unc = -0.5 * np.sum(dF4 * F4_unc_up)
    dchi4_unc = (-1j) * np.einsum('...ab,b->...a', F4_unc_ab, eps_p)
    d_dchi4_unc = np.stack([d_mu_4d(dchi4_unc, mu) for mu in range(4)], axis=-2)
    dS_Dir_unc = -(-1j) * np.sum(np.einsum('...c,mca,...ma->...', bchi4, bsig, d_dchi4_unc))
    # Exact Bianchi failure: -1/4 int (F^+ dF^+ - F^- dF^-) = +(i/4) int F ^ d(dA)
    res_unc_1d = dS_Max_unc + dS_Dir_unc
    bianchi_1d = -0.5 * np.sum(dot2(proj_sd(F4_unc), proj_sd(dF4)) - dot2(proj_asd(F4_unc), proj_asd(dF4)))
    err_bianchi_1d = abs(res_unc_1d - bianchi_1d) / abs(res_unc_1d)

    dF4_ab = np.einsum('mnab,...mn->...ab', sig_mn, dF4)
    dF4_dab = np.einsum('mnab,...mn->...ab', bsig_mn, dF4)
    d_bchi4 = np.stack([d_mu_4d(bchi4, mu) for mu in range(4)], axis=-2)
    E_dn = np.einsum('...b,ba->...a', np.einsum('mca,...mc->...a', bsig, d_bchi4), eps_dn)
    eps_dn_v = np.einsum('c,cb->b', eps_p, eps_dn)
    E_sym = 0.5 * (np.einsum('...a,b->...ab', E_dn, eps_dn_v) + np.einsum('...b,a->...ab', E_dn, eps_dn_v))
    err_dF_eom = np.max(np.abs(dF4_ab + 2.0 * E_sym))

    # Full counterterm variation delta_eps I = delta_{eps, F} I + delta_{eps, barF} I:
    Y4 = rng_s.normal(size=sh4 + (2, 2)) + 1j * rng_s.normal(size=sh4 + (2, 2))
    Y4 = 0.5 * (Y4 + np.swapaxes(Y4, -1, -2))
    bY4 = rng_s.normal(size=sh4 + (2, 2)) + 1j * rng_s.normal(size=sh4 + (2, 2))
    bY4 = 0.5 * (bY4 + np.swapaxes(bY4, -1, -2))
    dF4_ab_up = np.einsum('ac,bd,...cd->...ab', eps_up, eps_up, dF4_ab)
    dF4_dab_up = np.einsum('ac,bd,...cd->...ab', eps_up, eps_up, dF4_dab)
    delta_F_I = np.sum(dF4_ab_up * Y4)
    delta_bF_I = np.sum(dF4_dab_up * bY4)
    delta_cl_I = delta_F_I + delta_bF_I
    hat_dchi4 = (-1j) * (-2.0) * np.einsum('...ab,b->...a', Y4, eps_p)
    d_hdchi4 = np.stack([d_mu_4d(hat_dchi4, mu) for mu in range(4)], axis=-2)
    hat_dS_Dir = -(-1j) * np.sum(np.einsum('...c,mca,...ma->...', bchi4, bsig, d_hdchi4))
    err_cancel_F = abs(hat_dS_Dir + delta_F_I) / abs(delta_F_I)
    # Confirm total O(lam) variation == delta_{eps, barF} I == delta_{eps, cov}^{(0)} I (NOT delta_F I + delta_barF I!):
    tot_O1_1d = hat_dS_Dir + delta_cl_I
    err_tot_bF = abs(tot_O1_1d - delta_bF_I) / abs(delta_bF_I)
    print(f"  Classical SUSY at dF=0                           : rel err = {err_susy_cl:.2e}")
    print(f"  Unconstrained F (dF!=0) nonzero residual         : |res|/|dS_Max| = {abs(res_unc_1d)/abs(dS_Max_unc):.3e} (matches Bianchi err={err_bianchi_1d:.2e})")
    print(f"  Off-shell identity dF_ab == -2 E_(a eps_b)       : max err = {err_dF_eom:.2e}")
    print(f"  Exact cancellation hat_dS_Dirac + d^(F) I == 0   : rel err = {err_cancel_F:.2e}")
    print(f"  Total O(lam) var == d^(barF) I == d_cov^(0) I    : rel err = {err_tot_bF:.2e}  [diff from d^cl I = -d^(F) I = hat_dS_Dirac]")
    assert err_susy_cl < 1e-13 and err_bianchi_1d < 1e-13 and err_dF_eom < 1e-13 and err_cancel_F < 1e-13 and err_tot_bF < 1e-13

    # --- 1E: EXPLICIT FULL 4D N=8 & N=5 DE WIT-NICOLAI O(lambda) CLOSURE ---
    _verify_n8_n5_dwn_closure()

    # --- 1F: Global N=1 remark (Kuzenko-Theisen hep-th/0007231 SL(2,R) BIDA) ---
    print("\n[1F] Global N=1 consistency remark (Kuzenko-Theisen hep-th/0007231 SL(2,R) BIDA):")
    print("     [Scope note: globally N=1 model; does NOT test local nonlinear N>=5 SUSY]")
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


def _verify_n8_n5_dwn_closure():
    """
    [1E] Complete explicit verification of the repaired O(lambda) closure theorem
    in full 4D N=8 de Wit-Nicolai supergravity (E_{7(7)}/SU(8), nv=28) and its
    exact SU(3)-invariant N=5 consistent truncation (SU(5,1)/U(5), nv=10):
      - [1E-i]  All 7 pointwise sectors (A1, A2, B, C, D1, D2, E), exact partial_mu eps
                cancellation in tilde{D barJ}^+ - delta_{cov,(0)} O^+, exact nonlinear
                quadratic polynomial Q = Q_grav + Q_Sig + Q_O = 0, and exact nonlinear
                hat_delta S_vec^cl M-cancellation at |M-I| > 1.2.
      - [1E-ii] Full spacetime-dependent N=8 and N=5 with nonconstant V(x) (P_mu != 0,
                Q_mu != 0, |M(x)-I| > 1.1), local eps_i(x) (partial_mu eps != 0),
                gravitini psi_{mu i}, dilatini chi_{ijk}: classical SUSY at dF=0, exact
                Bianchi residual at dF!=0, pointwise L_1=0, exact off-shell M-cancellation
                hat_delta S^cl + delta^cl I = delta_cov^(0) I, G-invariant Maxwell-Bianchi
                EOM identity, and explicit O(lam^2) M-re-entry check in lam hat_delta_Psi I.
      - [1E-iii] True 4D periodic lattice (7^4 = 2401 sites, all 4 independent momenta)
                verification for N=5 supergravity (SU(5,1)/U(5), nv=10, |M-I| > 1.3).
    """
    print("\n[1E] Explicit Full 4D N=8 & N=5 de Wit-Nicolai O(lambda) Closure Verification:")
    gam_up, gam_dn, gam5, P_R, P_L, C_mat, gam2_up, gam2_dn, gam3_up = _build_clifford_4d()
    CP_R, CP_L = C_mat @ P_R, C_mat @ P_L
    Cg_dn = np.einsum('ab,mbc->mac', C_mat, gam_dn)
    Cg_up = np.einsum('ab,mbc->mac', C_mat, gam_up)
    Cg3 = np.einsum('ab,mrsbc->mrsac', C_mat, gam3_up)
    Cg2g1 = np.einsum('pq,abqr,lrs->ablps', C_mat, gam2_dn, gam_up)
    Cg2g1_T = np.swapaxes(Cg2g1, -1, -2)
    Cg2 = np.einsum('pq,abqr->abpr', C_mat, gam2_dn)

    PAIRS8 = list(combinations(range(8), 2))
    PIDX8 = {p: idx for idx, p in enumerate(PAIRS8)}
    TRIPLES8 = list(combinations(range(8), 3))
    TIDX8 = {t: idx for idx, t in enumerate(TRIPLES8)}
    QUADS8 = list(combinations(range(8), 4))

    def eps8_sign(tup):
        inv = sum(tup[a] > tup[b] for a in range(8) for b in range(a + 1, 8))
        return 1.0 if inv % 2 == 0 else -1.0

    EPS8_233 = []
    for a, (i, j) in enumerate(PAIRS8):
        rem6 = [x for x in range(8) if x not in (i, j)]
        for t1 in combinations(rem6, 3):
            t2 = tuple(x for x in rem6 if x not in t1)
            EPS8_233.append((a, TIDX8[t1], TIDX8[t2], eps8_sign((i, j) + t1 + t2)))
    QCOMP8 = [(q, tuple(x for x in range(8) if x not in q),
               eps8_sign(q + tuple(x for x in range(8) if x not in q))) for q in QUADS8]

    def dual4_tensor(T4):
        out = np.zeros_like(T4)
        for q, qc, sgn in QCOMP8:
            val = sgn * T4[(...,) + qc]
            for perm in permutations(q):
                inv = sum(perm[a] > perm[b] for a in range(4) for b in range(a + 1, 4))
                out[(...,) + perm] = (1.0 if inv % 2 == 0 else -1.0) * val
        return out

    def four_to_28(T4):
        M = np.zeros(T4.shape[:-4] + (28, 28), dtype=complex)
        for a, (i, j) in enumerate(PAIRS8):
            for b, (k, l) in enumerate(PAIRS8):
                M[..., a, b] = T4[..., i, j, k, l]
        return M

    def mat28_to_four(M28):
        T = np.zeros(M28.shape[:-2] + (8, 8, 8, 8), dtype=complex)
        for a, (i, j) in enumerate(PAIRS8):
            for b, (k, l) in enumerate(PAIRS8):
                v = M28[..., a, b]
                T[..., i, j, k, l] = v;  T[..., j, i, k, l] = -v
                T[..., i, j, l, k] = -v; T[..., j, i, l, k] = v
        return T

    def su8_to_28(Q8):
        M = np.zeros(Q8.shape[:-2] + (28, 28), dtype=complex)
        for idx1, (i, j) in enumerate(PAIRS8):
            for k in range(8):
                if k != j:
                    p2, s = ((k, j), 1.0) if k < j else ((j, k), -1.0)
                    M[..., idx1, PIDX8[p2]] += s * Q8[..., i, k]
                if k != i:
                    p2, s = ((i, k), 1.0) if i < k else ((k, i), -1.0)
                    M[..., idx1, PIDX8[p2]] += s * Q8[..., j, k]
        return M

    def extract_su8_from_28(Q28):
        Q8 = np.zeros(Q28.shape[:-2] + (8, 8), dtype=complex)
        for i in range(8):
            for k in range(8):
                acc = np.zeros(Q28.shape[:-2], dtype=complex)
                for j in range(8):
                    if j == i or j == k:
                        continue
                    p1, s1 = ((i, j), 1.0) if i < j else ((j, i), -1.0)
                    p2, s2 = ((k, j), 1.0) if k < j else ((j, k), -1.0)
                    acc += (s1 * s2) * Q28[..., PIDX8[p1], PIDX8[p2]]
                Q8[..., i, k] = acc / 6.0
        tr = np.einsum('...ii->...', Q8) / 8.0
        for i in range(8):
            Q8[..., i, i] -= tr
        return Q8

    def antisym3(T):
        n = T.ndim - 4
        base = tuple(range(n))
        out = np.zeros_like(T)
        for perm in permutations(range(3)):
            inv = sum(perm[a] > perm[b] for a in range(3) for b in range(a + 1, 3))
            out += (1.0 if inv % 2 == 0 else -1.0) * np.transpose(T, base + tuple(n + p for p in perm) + (T.ndim - 1,))
        return out / 6.0

    def antisym4(T4):
        out = np.zeros_like(T4)
        for perm in permutations(range(4)):
            inv = sum(perm[a] > perm[b] for a in range(4) for b in range(a + 1, 4))
            out += (1.0 if inv % 2 == 0 else -1.0) * np.transpose(T4, perm)
        return out / 24.0

    # Exact unified N=8 de Wit-Nicolai coefficients (verified across all 7 sectors):
    b_psi, b_chi = -1.0, +1.0
    c_RS, c_Dir, c_Noe = -0.5, -1.0 / 6.0, +1.0 / 6.0
    c_pp, c_pc, c_cc = -1.0, -0.5, +0.5
    a_psi, a_chi, a_P, a_e, a_Sig = -0.125, +0.375, -0.5, +0.5, -4.0

    # --- [1E-i]: Pointwise nonlinear Q = 0, partial_mu eps cancellation, and hat_delta S_vec^cl M-cancellation ---
    rng_nl = np.random.default_rng(202612)
    Z0 = (rng_nl.normal(size=(8, 8)) + 1j * rng_nl.normal(size=(8, 8))) * 0.45
    Q8_nl = 0.5 * (Z0 - Z0.conj().T); Q8_nl -= np.trace(Q8_nl) * np.eye(8) / 8.0
    P4_nl = np.zeros((8, 8, 8, 8), dtype=complex)
    for q, qc, sgn in QCOMP8:
        if P4_nl[q] != 0:
            continue
        val = (rng_nl.normal() + 1j * rng_nl.normal()) * 0.45
        val_c = sgn * np.conj(val)
        for perm in permutations(q):
            inv = sum(perm[a] > perm[b] for a in range(4) for b in range(a + 1, 4))
            P4_nl[perm] = (1.0 if inv % 2 == 0 else -1.0) * val
        for perm in permutations(qc):
            inv = sum(perm[a] > perm[b] for a in range(4) for b in range(a + 1, 4))
            P4_nl[perm] = (1.0 if inv % 2 == 0 else -1.0) * val_c
    V_nl = expm(np.block([[su8_to_28(Q8_nl), four_to_28(P4_nl)],
                          [four_to_28(P4_nl).conj(), su8_to_28(Q8_nl).conj()]]))
    A_nl = V_nl[:28, :28] + V_nl[:28, 28:]
    M_nl = A_nl @ np.linalg.inv(A_nl.conj())
    assert np.max(np.abs(M_nl - M_nl.T)) < 1e-13
    assert np.max(np.abs(M_nl.conj().T @ M_nl - np.eye(28))) < 1e-13

    def rand_sp(r, shape, P):
        return np.einsum('ab,...b->...a', P, r.normal(size=shape + (4,)) + 1j * r.normal(size=shape + (4,)))

    eps_dn_p = rand_sp(rng_nl, (8,), P_R); eps_up_p = rand_sp(rng_nl, (8,), P_L)
    deps_dn_p = rand_sp(rng_nl, (8, 4), P_R); deps_up_p = rand_sp(rng_nl, (8, 4), P_L)
    psi_dn_p = rand_sp(rng_nl, (8, 4), P_R); psi_up_p = rand_sp(rng_nl, (8, 4), P_L)
    chi_dn_p = antisym3(rand_sp(rng_nl, (8, 8, 8), P_R)); chi_up_p = antisym3(rand_sp(rng_nl, (8, 8, 8), P_L))

    def rand_F28(r, proj_fn):
        X = r.normal(size=(28, 4, 4)) + 1j * r.normal(size=(28, 4, 4))
        return proj_fn(0.5 * (X - np.swapaxes(X, -1, -2)))

    cFp_p = rand_F28(rng_nl, proj_sd); bcFm_p = rand_F28(rng_nl, proj_asd)
    gI_p = rand_F28(rng_nl, proj_sd);  bgI_p = rand_F28(rng_nl, proj_asd)

    # Check exact partial_mu eps cancellation in tilde{D barJ}^+ - delta_{cov,(0)} O^+ (both psi-psi & psi-chi)!
    dbJ_deps_p = np.zeros((28, 4, 4), dtype=complex)
    dOp_deps_p = np.zeros((28, 4, 4), dtype=complex)
    for a, (i, j) in enumerate(PAIRS8):
        t = (b_psi * (np.einsum('np,pq,mq->mn', psi_up_p[i], CP_L, deps_up_p[j])
                    - np.einsum('np,pq,mq->mn', psi_up_p[j], CP_L, deps_up_p[i]))
           + b_chi * np.einsum('kp,npq,kmq->mn', chi_up_p[i, j], Cg_dn, deps_dn_p))
        dbJ_deps_p[a] = proj_sd(t - t.T)
        t1 = np.einsum('bp,pq,aq->ab', psi_up_p[j], CP_L, deps_up_p[i]) + np.einsum('ap,pq,bq->ab', psi_up_p[i], CP_L, deps_up_p[j])
        dOp_deps_p[a] = c_pp * proj_sd(t1 - t1.T) - c_pc * proj_sd(np.einsum('kp,ablpq,klq->ab', chi_up_p[i, j], Cg2g1_T, deps_dn_p))
    err_deps_pt = np.max(np.abs(-dbJ_deps_p - dOp_deps_p)) / np.max(np.abs(dbJ_deps_p))

    T4_up = antisym4(np.einsum('ijka,ab,lb->ijkl', chi_up_p, C_mat, eps_up_p))
    T4_dn = antisym4(np.einsum('ijka,ab,lb->ijkl', chi_dn_p, C_mat, eps_dn_p))
    barSig_28 = a_Sig * four_to_28(T4_up + dual4_tensor(T4_dn))
    Sig_28    = a_Sig * four_to_28(T4_dn + dual4_tensor(T4_up))
    H_am_p = -a_e * (np.einsum('kma,ab,nbc,kc->nm', psi_dn_p, C_mat, gam_dn, eps_up_p)
                   + np.einsum('kma,ab,nbc,kc->nm', psi_up_p, C_mat, gam_dn, eps_dn_p))
    H_sym_up_p = ETA @ (0.5 * (H_am_p + H_am_p.T))
    S_up_p = H_sym_up_p - 0.25 * np.trace(H_sym_up_p) * np.eye(4)

    def eval_dF_O_pt(cFp_in, bcFm_in):
        cFp_8 = np.zeros((8, 8, 4, 4), dtype=complex); bcFm_8 = np.zeros((8, 8, 4, 4), dtype=complex)
        for a, (i, j) in enumerate(PAIRS8):
            cFp_8[i, j] = cFp_in[a]; cFp_8[j, i] = -cFp_in[a]
            bcFm_8[i, j] = bcFm_in[a]; bcFm_8[j, i] = -bcFm_in[a]
        cFp_g = np.einsum('ijab,abpq->ijpq', cFp_8, gam2_up)
        bcFm_g = np.einsum('ijab,abpq->ijpq', bcFm_8, gam2_up)
        dp_dn = a_psi * np.einsum('ijpq,mqr,jr->imp', cFp_g, gam_dn, eps_up_p)
        dp_up = a_psi * np.einsum('ijpq,mqr,jr->imp', bcFm_g, gam_dn, eps_dn_p)
        dc_dn = a_chi * antisym3(np.einsum('ijpq,kq->ijkp', cFp_g, eps_dn_p))
        dc_up = a_chi * antisym3(np.einsum('ijpq,kq->ijkp', bcFm_g, eps_up_p))
        dOp = np.zeros((28, 4, 4), dtype=complex); dOm = np.zeros((28, 4, 4), dtype=complex)
        for a, (i, j) in enumerate(PAIRS8):
            t1 = np.einsum('bp,pq,aq->ab', psi_up_p[j], CP_L, dp_up[i]) + np.einsum('ap,pq,bq->ab', psi_up_p[i], CP_L, dp_up[j])
            dOp[a] += c_pp * proj_sd(t1 - t1.T)
            t2 = np.einsum('bp,pq,aq->ab', psi_dn_p[j], CP_R, dp_dn[i]) + np.einsum('ap,pq,bq->ab', psi_dn_p[i], CP_R, dp_dn[j])
            dOm[a] += c_pp * proj_asd(t2 - t2.T)
            pc1 = np.einsum('klp,ablpq,kq->ab', psi_dn_p, Cg2g1, dc_up[i, j]) - np.einsum('kp,ablpq,klq->ab', chi_up_p[i, j], Cg2g1_T, dp_dn)
            dOp[a] += c_pc * proj_sd(pc1)
            pc2 = np.einsum('klp,ablpq,kq->ab', psi_up_p, Cg2g1, dc_dn[i, j]) - np.einsum('kp,ablpq,klq->ab', chi_dn_p[i, j], Cg2g1_T, dp_up)
            dOm[a] += c_pc * proj_asd(pc2)
        cd56 = np.array([chi_dn_p[t] for t in TRIPLES8]); cu56 = np.array([chi_up_p[t] for t in TRIPLES8])
        dcd56 = np.array([dc_dn[t] for t in TRIPLES8]); dcu56 = np.array([dc_up[t] for t in TRIPLES8])
        for a, t1i, t2i, sgn in EPS8_233:
            dOp[a] += c_cc * proj_sd(2.0 * sgn * np.einsum('p,abpq,q->ab', cd56[t1i], Cg2, dcd56[t2i]))
            dOm[a] += c_cc * proj_asd(2.0 * sgn * np.einsum('p,abpq,q->ab', cu56[t1i], Cg2, dcu56[t2i]))
        return dOp, dOm

    dOp_cl_p, dOm_cl_p = eval_dF_O_pt(cFp_p, bcFm_p)
    bcFm_p_up = np.einsum('ma,nb,iab->imn', ETA, ETA, bcFm_p)
    Q_grav = np.sum(np.einsum('iac,cb,iab->', cFp_p, S_up_p, bcFm_p_up))
    Q_sig = 0.25 * (np.sum(dot2(cFp_p, np.einsum('ab,bmn->amn', barSig_28, cFp_p)))
                  + np.sum(dot2(bcFm_p, np.einsum('ab,bmn->amn', Sig_28, bcFm_p))))
    Q_O = -0.5 * (np.sum(dot2(cFp_p, dOp_cl_p)) + np.sum(dot2(bcFm_p, dOm_cl_p)))
    err_Q_nl = abs(Q_grav + Q_sig + Q_O) / abs(Q_O)

    hat_cFp_p = -2.0 * np.einsum('ij,jmn->imn', M_nl, gI_p)
    hat_bcFm_p = -2.0 * np.einsum('ij,jmn->imn', M_nl.conj(), bgI_p)
    hat_dOp_p, hat_dOm_p = eval_dF_O_pt(hat_cFp_p, hat_bcFm_p)
    hat_dS_vec_p = -0.5 * (np.sum(dot2(cFp_p, hat_dOp_p)) + np.sum(dot2(bcFm_p, hat_dOm_p)))
    de_cTp_p = proj_sd(np.einsum('ca,icb->iab', S_up_p, bcFm_p) + np.einsum('cb,iac->iab', S_up_p, bcFm_p))
    de_bcTm_p = proj_asd(np.einsum('ca,icb->iab', S_up_p, cFp_p) + np.einsum('cb,iac->iab', S_up_p, cFp_p))
    E_nl_p = dOp_cl_p - np.einsum('ij,jmn->imn', barSig_28, cFp_p) - de_cTp_p
    E_nl_m = dOm_cl_p - np.einsum('ij,jmn->imn', Sig_28, bcFm_p) - de_bcTm_p
    dI_M_nl_p = np.sum(dot2(gI_p, np.einsum('ij,jmn->imn', M_nl, E_nl_p))
                     + dot2(bgI_p, np.einsum('ij,jmn->imn', M_nl.conj(), E_nl_m)))
    err_hat_Svec_nl = abs(hat_dS_vec_p + dI_M_nl_p) / abs(hat_dS_vec_p)
    print(f"  [1E-i] N=8 pointwise nonlinear checks (max|M-I|={np.max(np.abs(M_nl-np.eye(28))):.3f}):")
    print(f"    partial_mu eps cancellation (psi-psi & psi-chi): rel err = {err_deps_pt:.2e}")
    print(f"    Full Q(cF^+,barcF^-) = Q_grav + Q_Sig + Q_O = 0: rel err = {err_Q_nl:.2e}")
    print(f"    Nonlinear hat_delta S_vec^cl + dI_M_nl == 0    : rel err = {err_hat_Svec_nl:.2e}")
    assert err_deps_pt < 1e-14 and err_Q_nl < 1e-14 and err_hat_Svec_nl < 1e-14

    # --- [1E-ii]: Full spacetime-dependent N=8 and N=5 (nonconstant V(x), P_mu, Q_mu, local eps(x)) ---
    for mode in ("N8", "N5"):
        rng_m = np.random.default_rng(1688 if mode == "N8" else 5555)
        M_g = 25
        u = np.linspace(0, 2 * np.pi, M_g, endpoint=False)
        Ug, Vg = np.meshgrid(u, u, indexing='ij')
        sh = (M_g, M_g)
        k1 = np.array([1.0, 0.7, -0.5, 0.3])
        k2 = np.array([0.4, -0.9, 1.1, 0.6])
        fr = np.fft.fftfreq(M_g, d=1.0 / M_g)

        def d_mu(f, mu):
            fk = np.fft.fftn(f, axes=(0, 1))
            ku = fr.reshape((M_g, 1) + (1,) * (f.ndim - 2))
            kv = fr.reshape((1, M_g) + (1,) * (f.ndim - 2))
            return np.fft.ifftn(1j * (k1[mu] * ku + k2[mu] * kv) * fk, axes=(0, 1))

        def smooth_r(extra, scale=1.0):
            out = np.zeros(sh + extra)
            for m1 in (-1, 0, 1):
                for m2 in (-1, 0, 1):
                    w = scale / (1 + m1*m1 + m2*m2)
                    ph = m1 * Ug + m2 * Vg
                    out += np.cos(ph)[(...,) + (None,)*len(extra)] * (rng_m.normal(size=extra) * w)
                    out += np.sin(ph)[(...,) + (None,)*len(extra)] * (rng_m.normal(size=extra) * w)
            return out

        def smooth_c(extra, scale=1.0):
            return smooth_r(extra, scale) + 1j * smooth_r(extra, scale)

        def rand_gen(scale_q, scale_p, spatial=False):
            if mode == "N8":
                if not spatial:
                    Z = (rng_m.normal(size=(8, 8)) + 1j * rng_m.normal(size=(8, 8))) * scale_q
                    Q8 = 0.5 * (Z - Z.conj().T); Q8 -= np.trace(Q8) * np.eye(8) / 8.0
                    P4 = np.zeros((8, 8, 8, 8), dtype=complex)
                    for q, qc, sgn in QCOMP8:
                        if P4[q] != 0: continue
                        val = (rng_m.normal() + 1j * rng_m.normal()) * scale_p
                        val_c = sgn * np.conj(val)
                        for perm in permutations(q):
                            inv = sum(perm[a] > perm[b] for a in range(4) for b in range(a+1, 4))
                            P4[perm] = (1.0 if inv % 2 == 0 else -1.0) * val
                        for perm in permutations(qc):
                            inv = sum(perm[a] > perm[b] for a in range(4) for b in range(a+1, 4))
                            P4[perm] = (1.0 if inv % 2 == 0 else -1.0) * val_c
                    return Q8, P4
                Z = smooth_c((8, 8), scale_q)
                Q8 = 0.5 * (Z - np.swapaxes(Z.conj(), -1, -2))
                tr = np.einsum('...ii->...', Q8) / 8.0
                for i in range(8): Q8[..., i, i] -= tr
                P4 = np.zeros(sh + (8, 8, 8, 8), dtype=complex)
                for q, qc, sgn in QCOMP8:
                    if np.any(P4[(...,) + q] != 0): continue
                    val = smooth_c((), scale_p); val_c = sgn * val.conj()
                    for perm in permutations(q):
                        inv = sum(perm[a] > perm[b] for a in range(4) for b in range(a+1, 4))
                        P4[(...,) + perm] = (1.0 if inv % 2 == 0 else -1.0) * val
                    for perm in permutations(qc):
                        inv = sum(perm[a] > perm[b] for a in range(4) for b in range(a+1, 4))
                        P4[(...,) + perm] = (1.0 if inv % 2 == 0 else -1.0) * val_c
                return Q8, P4
            else:
                if not spatial:
                    Z5 = (rng_m.normal(size=(5, 5)) + 1j * rng_m.normal(size=(5, 5))) * scale_q
                    Q5 = 0.5 * (Z5 - Z5.conj().T)
                    Q8 = np.zeros((8, 8), dtype=complex); Q8[:5, :5] = Q5
                    tr5 = np.trace(Q5)
                    for a in (5, 6, 7): Q8[a, a] = -tr5 / 3.0
                    P4 = np.zeros((8, 8, 8, 8), dtype=complex)
                    for i in range(5):
                        q = (i, 5, 6, 7); qc = tuple(x for x in range(5) if x != i)
                        sgn = eps8_sign(q + qc)
                        val = (rng_m.normal() + 1j * rng_m.normal()) * scale_p; val_c = sgn * np.conj(val)
                        for perm in permutations(q):
                            inv = sum(perm[a] > perm[b] for a in range(4) for b in range(a+1, 4))
                            P4[perm] = (1.0 if inv % 2 == 0 else -1.0) * val
                        for perm in permutations(qc):
                            inv = sum(perm[a] > perm[b] for a in range(4) for b in range(a+1, 4))
                            P4[perm] = (1.0 if inv % 2 == 0 else -1.0) * val_c
                    return Q8, P4
                Z5 = smooth_c((5, 5), scale_q)
                Q5 = 0.5 * (Z5 - np.swapaxes(Z5.conj(), -1, -2))
                Q8 = np.zeros(sh + (8, 8), dtype=complex); Q8[..., :5, :5] = Q5
                tr5 = np.einsum('...ii->...', Q5)
                for a in (5, 6, 7): Q8[..., a, a] = -tr5 / 3.0
                P4 = np.zeros(sh + (8, 8, 8, 8), dtype=complex)
                for i in range(5):
                    q = (i, 5, 6, 7); qc = tuple(x for x in range(5) if x != i)
                    sgn = eps8_sign(q + qc)
                    val = smooth_c((), scale_p); val_c = sgn * val.conj()
                    for perm in permutations(q):
                        inv = sum(perm[a] > perm[b] for a in range(4) for b in range(a+1, 4))
                        P4[(...,) + perm] = (1.0 if inv % 2 == 0 else -1.0) * val
                    for perm in permutations(qc):
                        inv = sum(perm[a] > perm[b] for a in range(4) for b in range(a+1, 4))
                        P4[(...,) + perm] = (1.0 if inv % 2 == 0 else -1.0) * val_c
                return Q8, P4

        Q8_0, P4_0 = rand_gen(0.35, 0.35, spatial=False)
        V0 = expm(np.block([[su8_to_28(Q8_0), four_to_28(P4_0)], [four_to_28(P4_0).conj(), su8_to_28(Q8_0).conj()]]))
        Q8_x, P4_x = rand_gen(0.018, 0.018, spatial=True)
        Q28_x, P28_x = su8_to_28(Q8_x), four_to_28(P4_x)
        Vf = np.empty(sh + (56, 56), dtype=complex)
        for idx in np.ndindex(sh):
            Vf[idx] = expm(np.block([[Q28_x[idx], P28_x[idx]], [P28_x[idx].conj(), Q28_x[idx].conj()]])) @ V0

        U_f, Vb_f = Vf[..., :28, :28], Vf[..., :28, 28:]
        A_f, B_f = U_f + Vb_f, U_f - Vb_f
        Abar_inv = np.linalg.inv(A_f.conj())
        M_f = np.einsum('...ij,...jk->...ik', A_f, Abar_inv)
        K_mat = np.linalg.inv(np.swapaxes(A_f.conj(), -1, -2))
        G_mat = np.einsum('...ij,...jk->...ik', Abar_inv, B_f.conj())

        Vf_inv = np.linalg.inv(Vf)
        dV_Vinv = np.zeros(sh + (4, 56, 56), dtype=complex)
        for m in range(4):
            dV_Vinv[..., m, :, :] = np.einsum('...ij,...jk->...ik', d_mu(Vf, m), Vf_inv)
        Q28_m = dV_Vinv[..., :28, :28]; P28_m = dV_Vinv[..., :28, 28:]; barP28_m = P28_m.conj()
        Q8_m = extract_su8_from_28(Q28_m); barQ8_m = Q8_m.conj()
        P4_m = mat28_to_four(P28_m); barP4_m = P4_m.conj()

        A_pot = smooth_r((4, 28), 0.1)
        psi_dn = np.einsum('ab,...b->...a', P_R, smooth_c((8, 4, 4), 0.1))
        psi_up = np.einsum('ab,...b->...a', P_L, smooth_c((8, 4, 4), 0.1))
        chi_dn = antisym3(np.einsum('ab,...b->...a', P_R, smooth_c((8, 8, 8, 4), 0.1)))
        chi_up = antisym3(np.einsum('ab,...b->...a', P_L, smooth_c((8, 8, 8, 4), 0.1)))
        eps_dn = np.einsum('ab,...b->...a', P_R, smooth_c((8, 4), 0.1))
        eps_up = np.einsum('ab,...b->...a', P_L, smooth_c((8, 4), 0.1))

        if mode == "N5":
            psi_dn[..., 5:, :, :] = 0.0; psi_up[..., 5:, :, :] = 0.0
            eps_dn[..., 5:, :] = 0.0;    eps_up[..., 5:, :] = 0.0
            for a, (i, j) in enumerate(PAIRS8):
                if j >= 5: A_pot[..., :, a] = 0.0
            mask_c5 = np.zeros((8, 8, 8), dtype=bool)
            for t in TRIPLES8:
                if t[2] < 5 or t == (5, 6, 7):
                    for perm in permutations(t): mask_c5[perm] = True
            chi_dn[..., ~mask_c5, :] = 0.0; chi_up[..., ~mask_c5, :] = 0.0

        F_mn = np.zeros(sh + (28, 4, 4))
        for m in range(4):
            for n in range(4):
                F_mn[..., :, m, n] = (d_mu(A_pot[..., n, :], m) - d_mu(A_pot[..., m, :], n)).real
        Fp_m, Fm_m = proj_sd(F_mn), proj_asd(F_mn)

        Deps_dn = np.stack([d_mu(eps_dn, r) for r in range(4)], axis=2) - np.einsum('...rik,...ka->...ria', Q8_m, eps_dn)
        Deps_up = np.stack([d_mu(eps_up, r) for r in range(4)], axis=2) - np.einsum('...rik,...ka->...ria', barQ8_m, eps_up)
        Dpsi_dn = np.stack([d_mu(psi_dn, r) for r in range(4)], axis=2) - np.einsum('...rik,...kma->...rima', Q8_m, psi_dn)
        Dpsi_up = np.stack([d_mu(psi_up, r) for r in range(4)], axis=2) - np.einsum('...rik,...kma->...rima', barQ8_m, psi_up)
        Dchi_dn = (np.stack([d_mu(chi_dn, r) for r in range(4)], axis=2)
                   - np.einsum('...ril,...ljka->...rijka', Q8_m, chi_dn)
                   - np.einsum('...rjl,...ilka->...rijka', Q8_m, chi_dn)
                   - np.einsum('...rkl,...ijla->...rijka', Q8_m, chi_dn))
        Dchi_up = (np.stack([d_mu(chi_up, r) for r in range(4)], axis=2)
                   - np.einsum('...ril,...ljka->...rijka', barQ8_m, chi_up)
                   - np.einsum('...rjl,...ilka->...rijka', barQ8_m, chi_up)
                   - np.einsum('...rkl,...ijla->...rijka', barQ8_m, chi_up))

        J_m = np.zeros(sh + (4, 28), dtype=complex); bJ_m = np.zeros(sh + (4, 28), dtype=complex)
        for a, (i, j) in enumerate(PAIRS8):
            J_m[..., :, a] = (b_psi * (np.einsum('...ma,ab,...b->...m', psi_dn[..., i, :, :], CP_R, eps_dn[..., j, :])
                                     - np.einsum('...ma,ab,...b->...m', psi_dn[..., j, :, :], CP_R, eps_dn[..., i, :]))
                            + b_chi * np.einsum('...ka,mab,...kb->...m', chi_dn[..., i, j, :, :], Cg_dn, eps_up))
            bJ_m[..., :, a] = (b_psi * (np.einsum('...ma,ab,...b->...m', psi_up[..., i, :, :], CP_L, eps_up[..., j, :])
                                      - np.einsum('...ma,ab,...b->...m', psi_up[..., j, :, :], CP_L, eps_up[..., i, :]))
                             + b_chi * np.einsum('...ka,mab,...kb->...m', chi_up[..., i, j, :, :], Cg_dn, eps_dn))

        dA_m = np.einsum('...ji,...mj->...mi', A_f.conj(), J_m) + np.einsum('...ji,...mj->...mi', A_f, bJ_m)
        neg_i_dB_m = np.einsum('...ji,...mj->...mi', B_f.conj(), J_m) - np.einsum('...ji,...mj->...mi', B_f, bJ_m)
        d_dA = np.zeros(sh + (28, 4, 4), dtype=complex); d_neg_i_dB = np.zeros(sh + (28, 4, 4), dtype=complex)
        tDJ_raw = np.zeros(sh + (28, 4, 4), dtype=complex); tDbJ_raw = np.zeros(sh + (28, 4, 4), dtype=complex)
        for m in range(4):
            for n in range(4):
                d_dA[..., :, m, n] = d_mu(dA_m[..., n, :], m) - d_mu(dA_m[..., m, :], n)
                d_neg_i_dB[..., :, m, n] = d_mu(neg_i_dB_m[..., n, :], m) - d_mu(neg_i_dB_m[..., m, :], n)
                tDJ_raw[..., :, m, n] = ((d_mu(J_m[..., n, :], m) - d_mu(J_m[..., m, :], n))
                                         - (np.einsum('...ij,...j->...i', Q28_m[..., m, :, :], J_m[..., n, :])
                                            - np.einsum('...ij,...j->...i', Q28_m[..., n, :, :], J_m[..., m, :]))
                                         + (np.einsum('...ij,...j->...i', P28_m[..., m, :, :], bJ_m[..., n, :])
                                            - np.einsum('...ij,...j->...i', P28_m[..., n, :, :], bJ_m[..., m, :])))
                tDbJ_raw[..., :, m, n] = -((d_mu(bJ_m[..., n, :], m) - d_mu(bJ_m[..., m, :], n))
                                           - (np.einsum('...ij,...j->...i', Q28_m[..., m, :, :].conj(), bJ_m[..., n, :])
                                              - np.einsum('...ij,...j->...i', Q28_m[..., n, :, :].conj(), bJ_m[..., m, :]))
                                           + (np.einsum('...ij,...j->...i', barP28_m[..., m, :, :], J_m[..., n, :])
                                              - np.einsum('...ij,...j->...i', barP28_m[..., n, :, :], J_m[..., m, :])))
        d_dA_p, d_dA_m = proj_sd(d_dA), proj_asd(d_dA)
        tDJ_p, tDJ_m = proj_sd(tDJ_raw), proj_asd(tDJ_raw)
        tDbJ_p, tDbJ_m = proj_sd(tDbJ_raw), proj_asd(tDbJ_raw)

        d0_psi_dn = np.swapaxes(Deps_dn, 2, 3); d0_psi_up = np.swapaxes(Deps_up, 2, 3)
        dP_chi_dn = a_P * np.einsum('...nijkl,npq,...lq->...ijkp', P4_m, gam_up, eps_up, optimize=True)
        dP_chi_up = a_P * np.einsum('...nijkl,npq,...lq->...ijkp', barP4_m, gam_up, eps_dn, optimize=True)

        d0_Op = np.zeros(sh + (28, 4, 4), dtype=complex); d0_Om = np.zeros(sh + (28, 4, 4), dtype=complex)
        for a, (i, j) in enumerate(PAIRS8):
            t1 = np.einsum('...bp,pq,...aq->...ab', psi_up[..., j, :, :], CP_L, d0_psi_up[..., i, :, :]) + np.einsum('...ap,pq,...bq->...ab', psi_up[..., i, :, :], CP_L, d0_psi_up[..., j, :, :])
            d0_Op[..., a, :, :] += c_pp * proj_sd(t1 - np.swapaxes(t1, -1, -2))
            t2 = np.einsum('...bp,pq,...aq->...ab', psi_dn[..., j, :, :], CP_R, d0_psi_dn[..., i, :, :]) + np.einsum('...ap,pq,...bq->...ab', psi_dn[..., i, :, :], CP_R, d0_psi_dn[..., j, :, :])
            d0_Om[..., a, :, :] += c_pp * proj_asd(t2 - np.swapaxes(t2, -1, -2))
            pc1 = np.einsum('...klp,ablpq,...kq->...ab', psi_dn, Cg2g1, dP_chi_up[..., i, j, :, :], optimize=True) - np.einsum('...kp,ablpq,...klq->...ab', chi_up[..., i, j, :, :], Cg2g1_T, d0_psi_dn, optimize=True)
            d0_Op[..., a, :, :] += c_pc * proj_sd(pc1)
            pc2 = np.einsum('...klp,ablpq,...kq->...ab', psi_up, Cg2g1, dP_chi_dn[..., i, j, :, :], optimize=True) - np.einsum('...kp,ablpq,...klq->...ab', chi_dn[..., i, j, :, :], Cg2g1_T, d0_psi_up, optimize=True)
            d0_Om[..., a, :, :] += c_pc * proj_asd(pc2)
        cd56 = np.stack([chi_dn[(...,) + t + (slice(None),)] for t in TRIPLES8], axis=-2)
        cu56 = np.stack([chi_up[(...,) + t + (slice(None),)] for t in TRIPLES8], axis=-2)
        dcd56 = np.stack([dP_chi_dn[(...,) + t + (slice(None),)] for t in TRIPLES8], axis=-2)
        dcu56 = np.stack([dP_chi_up[(...,) + t + (slice(None),)] for t in TRIPLES8], axis=-2)
        for a, t1i, t2i, sgn in EPS8_233:
            d0_Op[..., a, :, :] += c_cc * proj_sd(2.0 * sgn * np.einsum('...p,abpq,...q->...ab', cd56[..., t1i, :], Cg2, dcd56[..., t2i, :]))
            d0_Om[..., a, :, :] += c_cc * proj_asd(2.0 * sgn * np.einsum('...p,abpq,...q->...ab', cu56[..., t1i, :], Cg2, dcu56[..., t2i, :]))

        def eval_deltaF_S0(cFp_in, bcFm_in):
            cFp_8 = np.zeros(sh + (8, 8, 4, 4), dtype=complex); bcFm_8 = np.zeros(sh + (8, 8, 4, 4), dtype=complex)
            for a, (i, j) in enumerate(PAIRS8):
                cFp_8[..., i, j, :, :] = cFp_in[..., a, :, :]; cFp_8[..., j, i, :, :] = -cFp_in[..., a, :, :]
                bcFm_8[..., i, j, :, :] = bcFm_in[..., a, :, :]; bcFm_8[..., j, i, :, :] = -bcFm_in[..., a, :, :]
            cFp_g = np.einsum('...ijab,abpq->...ijpq', cFp_8, gam2_up, optimize=True)
            bcFm_g = np.einsum('...ijab,abpq->...ijpq', bcFm_8, gam2_up, optimize=True)
            dp_dn = a_psi * np.einsum('...ijpq,mqr,...jr->...imp', cFp_g, gam_dn, eps_up, optimize=True)
            dp_up = a_psi * np.einsum('...ijpq,mqr,...jr->...imp', bcFm_g, gam_dn, eps_dn, optimize=True)
            dc_dn = a_chi * antisym3(np.einsum('...ijpq,...kq->...ijkp', cFp_g, eps_dn, optimize=True))
            dc_up = a_chi * antisym3(np.einsum('...ijpq,...kq->...ijkp', bcFm_g, eps_up, optimize=True))
            dRS = -2.0 * c_RS * (np.sum(np.einsum('...rima,mrsab,...isb->...', Dpsi_up, Cg3, dp_dn, optimize=True))
                               + np.sum(np.einsum('...rima,mrsab,...isb->...', Dpsi_dn, Cg3, dp_up, optimize=True)))
            dDir = -2.0 * c_Dir * (np.sum(np.einsum('...rijka,rab,...ijkb->...', Dchi_up, Cg_up, dc_dn, optimize=True))
                                 + np.sum(np.einsum('...rijka,rab,...ijkb->...', Dchi_dn, Cg_up, dc_up, optimize=True)))
            dNoe = c_Noe * (np.sum(np.einsum('...ima,ab,nbc,mcd,...jkld,...nijkl->...', psi_dn, C_mat, gam_up, gam_up, dc_dn, barP4_m, optimize=True))
                          - np.sum(np.einsum('...ima,ab,nbc,mcd,...jkld,...nijkl->...', dp_dn, C_mat, gam_up, gam_up, chi_dn, barP4_m, optimize=True))
                          + np.sum(np.einsum('...ima,ab,nbc,mcd,...jkld,...nijkl->...', psi_up, C_mat, gam_up, gam_up, dc_up, P4_m, optimize=True))
                          - np.sum(np.einsum('...ima,ab,nbc,mcd,...jkld,...nijkl->...', dp_up, C_mat, gam_up, gam_up, chi_up, P4_m, optimize=True)))
            return dRS + dDir + dNoe, (dp_dn, dc_dn)

        cFp_cl = np.einsum('...ij,...jmn->...imn', K_mat, Fp_m)
        bcFm_cl = np.einsum('...ij,...jmn->...imn', K_mat.conj(), Fm_m)
        dS0_cl, _ = eval_deltaF_S0(cFp_cl, bcFm_cl)
        dS_P_cl = -0.5 * np.sum(dot2(cFp_cl, d0_Op) + dot2(bcFm_cl, d0_Om))
        dS_M_cl = -0.25 * np.sum(dot2(Fp_m, np.einsum('...ij,...jmn->...imn', G_mat, d_dA_p))
                               + dot2(Fm_m, np.einsum('...ij,...jmn->...imn', G_mat.conj(), d_dA_m)))
        err_cl_m = abs(dS0_cl + dS_P_cl + dS_M_cl) / abs(dS_M_cl)

        # Unconstrained F (dF != 0)
        F_u = smooth_r((28, 4, 4), 0.1); F_u = 0.5 * (F_u - np.swapaxes(F_u, -1, -2))
        Fp_u, Fm_u = proj_sd(F_u), proj_asd(F_u)
        dS0_u, _ = eval_deltaF_S0(np.einsum('...ij,...jmn->...imn', K_mat, Fp_u), np.einsum('...ij,...jmn->...imn', K_mat.conj(), Fm_u))
        dS_P_u = -0.5 * np.sum(dot2(np.einsum('...ij,...jmn->...imn', K_mat, Fp_u), d0_Op) + dot2(np.einsum('...ij,...jmn->...imn', K_mat.conj(), Fm_u), d0_Om))
        dS_M_u = -0.25 * np.sum(dot2(Fp_u, np.einsum('...ij,...jmn->...imn', G_mat, d_dA_p)) + dot2(Fm_u, np.einsum('...ij,...jmn->...imn', G_mat.conj(), d_dA_m)))
        tot_u = dS0_u + dS_P_u + dS_M_u
        bianchi_u = -0.25 * np.sum(dot2(Fp_u, proj_sd(d_neg_i_dB)) + dot2(Fm_u, -proj_asd(d_neg_i_dB)))
        err_bi_m = abs(tot_u - bianchi_u) / abs(tot_u)

        # L_1 == 0 check for arbitrary unconstrained (cFp, bcFm)
        cFp_a = proj_sd(smooth_c((28, 4, 4), 0.1)); bcFm_a = proj_asd(smooth_c((28, 4, 4), 0.1))
        dS0_a, _ = eval_deltaF_S0(cFp_a, bcFm_a)
        err_L1_m = abs(dS0_a + 0.5 * np.sum(dot2(cFp_a, tDbJ_p - d0_Op) + dot2(bcFm_a, -tDJ_m - d0_Om))) / abs(dS0_a)

        # Full O(lambda) off-shell M-cancellation
        gI_m = proj_sd(smooth_c((28, 4, 4), 0.1)); bgI_m = proj_asd(smooth_c((28, 4, 4), 0.1))
        hat_cFp_m = -2.0 * np.einsum('...ij,...jmn->...imn', M_f, gI_m)
        hat_bcFm_m = -2.0 * np.einsum('...ij,...jmn->...imn', M_f.conj(), bgI_m)
        hat_dS_cl_m, (h_dp_dn, h_dc_dn) = eval_deltaF_S0(hat_cFp_m, hat_bcFm_m)
        dcFp_off_m = np.einsum('...ij,...jmn->...imn', K_mat, d_dA_p) + np.einsum('...ij,...jmn->...imn', M_f, d0_Op)
        dbcFm_off_m = np.einsum('...ij,...jmn->...imn', K_mat.conj(), d_dA_m) + np.einsum('...ij,...jmn->...imn', M_f.conj(), d0_Om)
        dI_off_m = np.sum(dot2(gI_m, dcFp_off_m) + dot2(bgI_m, dbcFm_off_m))
        dI_cov0_m = np.sum(dot2(gI_m, tDJ_p) + dot2(bgI_m, -tDbJ_m))
        err_O1_m = abs((hat_dS_cl_m + dI_off_m) - dI_cov0_m) / abs(dI_cov0_m)

        # Check G-invariant Maxwell-Bianchi EOM identity D(cF^+ - barO^-) - P^(O^+ - barcF^-) == -(i/2) A d(tildeG^cl)
        O_t = proj_sd(smooth_c((28, 4, 4), 0.08)); bO_t = O_t.conj()
        Gp_t = np.einsum('...ij,...jmn->...imn', Abar_inv, np.einsum('...ij,...jmn->...imn', B_f.conj(), Fp_m) + 2.0 * O_t)
        tG_t = (1j * (Gp_t - Gp_t.conj())).real
        cFp_t = 0.5 * (np.einsum('...ij,...jmn->...imn', A_f, Gp_t) + np.einsum('...ij,...jmn->...imn', B_f, Fp_m))
        X_top = cFp_t - bO_t; X_bot = O_t - cFp_t.conj()
        me_err, me_mag = 0.0, 0.0
        for (m, n, r) in combinations(range(4), 3):
            lhs3 = np.zeros(sh + (28,), dtype=complex); dtG3 = np.zeros(sh + (28,), dtype=complex)
            for a1, a2, a3 in ((m, n, r), (n, r, m), (r, m, n)):
                lhs3 += (d_mu(X_top[..., :, a2, a3], a1)
                         - np.einsum('...ij,...j->...i', Q28_m[..., a1, :, :], X_top[..., :, a2, a3])
                         - np.einsum('...ij,...j->...i', P28_m[..., a1, :, :], X_bot[..., :, a2, a3]))
                dtG3 += d_mu(tG_t[..., :, a2, a3], a1)
            rhs3 = -0.5j * np.einsum('...ij,...j->...i', A_f, dtG3)
            me_err = max(me_err, np.max(np.abs(lhs3 - rhs3))); me_mag = max(me_mag, np.max(np.abs(rhs3)))
        err_mb_m = me_err / me_mag

        # Verify O(lam^2) honesty check: for fermion-dependent I, hat_delta psi / hat_delta chi
        # carries nontrivial M(x)-dependence into lam hat_delta_Psi I at O(lam^2)!
        # Compare hat_delta chi evaluated with M(x) vs M=I:
        hat_cFp_M1 = -2.0 * gI_m
        _, (_, h_dc_M1) = eval_deltaF_S0(hat_cFp_M1, -2.0 * bgI_m)
        m_dep_O2 = np.linalg.norm(h_dc_dn - h_dc_M1) / np.linalg.norm(h_dc_dn)

        print(f"  [1E-ii] {mode} nonconstant V(x) (max|M-I|={np.max(np.abs(M_f-np.eye(28))):.3f}, max|P|={np.max(np.abs(P4_m)):.3f}, max|Q|={np.max(np.abs(Q8_m)):.3f}):")
        print(f"    Classical SUSY dF=0={err_cl_m:.2e} | Bianchi dF!=0 match={err_bi_m:.2e} | L_1=0 err={err_L1_m:.2e}")
        print(f"    O(lam) off-shell M-cancellation err={err_O1_m:.2e} | Maxwell-Bianchi EOM err={err_mb_m:.2e} | O(lam^2) M-shift={m_dep_O2:.2f}")
        assert err_cl_m < 1e-12 and err_bi_m < 1e-12 and err_L1_m < 1e-12 and err_O1_m < 1e-12 and err_mb_m < 1e-10 and m_dep_O2 > 0.5

    # --- [1E-iii]: True 4D periodic lattice (7^4 = 2401 sites, all 4 independent momenta!) for N=5 ---
    rng_4d = np.random.default_rng(50505)
    N4 = 7
    sh4 = (N4, N4, N4, N4)
    fr4 = np.fft.fftfreq(N4) * 2.0 * np.pi
    ki4 = np.round(np.fft.fftfreq(N4) * N4).astype(int)
    mask1 = (np.abs(ki4[:, None, None, None]) <= 1) & (np.abs(ki4[None, :, None, None]) <= 1) & \
            (np.abs(ki4[None, None, :, None]) <= 1) & (np.abs(ki4[None, None, None, :]) <= 1)

    def d_mu_4(f, mu):
        fk = np.fft.fftn(f, axes=(0, 1, 2, 3))
        kv = 1j * fr4.reshape([N4 if ax == mu else 1 for ax in range(f.ndim)])
        return np.fft.ifftn(fk * kv, axes=(0, 1, 2, 3))

    def bl_r4(extra, scale=0.1):
        arr = rng_4d.normal(size=sh4 + extra) * scale
        fk = np.fft.fftn(arr, axes=(0, 1, 2, 3)); fk[~mask1] = 0.0
        return np.fft.ifftn(fk, axes=(0, 1, 2, 3)).real

    def bl_c4(extra, scale=0.1):
        return bl_r4(extra, scale) + 1j * bl_r4(extra, scale)

    # Compact 10-vector SU(5,1) realization (pairs i<j in {0..4}, triples i<j<k in {0..4} + singlet):
    PAIRS5 = list(combinations(range(5), 2))
    PIDX5 = {p: idx for idx, p in enumerate(PAIRS5)}
    eps5 = np.zeros((5, 5, 5, 5, 5))
    for perm in permutations(range(5)):
        inv = sum(perm[a] > perm[b] for a in range(5) for b in range(a + 1, 5))
        eps5[perm] = 1.0 if inv % 2 == 0 else -1.0
    Z5 = (rng_4d.normal(size=(5, 5)) + 1j * rng_4d.normal(size=(5, 5))) * 0.45
    Q5 = 0.5 * (Z5 - Z5.conj().T); trQ5 = np.trace(Q5)
    Q10 = np.zeros((10, 10), dtype=complex)
    for idx1, (i, j) in enumerate(PAIRS5):
        for k in range(5):
            if k != j:
                p2, s = ((k, j), 1.0) if k < j else ((j, k), -1.0)
                Q10[idx1, PIDX5[p2]] += s * Q5[i, k]
            if k != i:
                p2, s = ((i, k), 1.0) if i < k else ((k, i), -1.0)
                Q10[idx1, PIDX5[p2]] += s * Q5[j, k]
    p5 = (rng_4d.normal(size=5) + 1j * rng_4d.normal(size=5)) * 0.45
    P10 = np.zeros((10, 10), dtype=complex)
    for a, (i, j) in enumerate(PAIRS5):
        for b, (l, m) in enumerate(PAIRS5):
            P10[a, b] = sum(eps5[i, j, l, m, k] * p5[k] for k in range(5))
    V5_0 = expm(np.block([[Q10, P10], [P10.conj(), Q10.conj()]]))
    A5, B5 = V5_0[:10, :10] + V5_0[:10, 10:], V5_0[:10, :10] - V5_0[:10, 10:]
    A5bar_inv = np.linalg.inv(A5.conj())
    M5 = A5 @ A5bar_inv
    K5 = np.linalg.inv(A5.conj().T)
    G5 = A5bar_inv @ B5.conj()

    A4_5 = bl_r4((4, 10), 0.1)
    F4_5 = np.zeros(sh4 + (10, 4, 4))
    for m in range(4):
        for n in range(4):
            F4_5[..., :, m, n] = (d_mu_4(A4_5[..., n, :], m) - d_mu_4(A4_5[..., m, :], n)).real
    Fp4, Fm4 = proj_sd(F4_5), proj_asd(F4_5)

    psi5_dn = np.einsum('ab,...b->...a', P_R, bl_c4((5, 4, 4), 0.1))
    psi5_up = np.einsum('ab,...b->...a', P_L, bl_c4((5, 4, 4), 0.1))
    eps5_dn = np.einsum('ab,...b->...a', P_R, bl_c4((5, 4), 0.1))
    eps5_up = np.einsum('ab,...b->...a', P_L, bl_c4((5, 4), 0.1))
    # Antisymmetrize 5-index chi_{ijk} (10 spinors):
    raw_c5_d = np.einsum('ab,...b->...a', P_R, bl_c4((5, 5, 5, 4), 0.1))
    raw_c5_u = np.einsum('ab,...b->...a', P_L, bl_c4((5, 5, 5, 4), 0.1))
    chi5_dn = np.zeros_like(raw_c5_d); chi5_up = np.zeros_like(raw_c5_u)
    for perm in permutations(range(3)):
        inv = sum(perm[a] > perm[b] for a in range(3) for b in range(a + 1, 3))
        sgn = 1.0 if inv % 2 == 0 else -1.0
        chi5_dn += sgn * np.transpose(raw_c5_d, (0, 1, 2, 3, 4 + perm[0], 4 + perm[1], 4 + perm[2], 7)) / 6.0
        chi5_up += sgn * np.transpose(raw_c5_u, (0, 1, 2, 3, 4 + perm[0], 4 + perm[1], 4 + perm[2], 7)) / 6.0

    deps5_dn = np.stack([d_mu_4(eps5_dn, r) for r in range(4)], axis=5)  # (..., i, r, a)
    deps5_up = np.stack([d_mu_4(eps5_up, r) for r in range(4)], axis=5)
    dpsi5_dn = np.stack([d_mu_4(psi5_dn, r) for r in range(4)], axis=4)  # (..., r, i, m, a)
    dpsi5_up = np.stack([d_mu_4(psi5_up, r) for r in range(4)], axis=4)
    dchi5_dn = np.stack([d_mu_4(chi5_dn, r) for r in range(4)], axis=4)  # (..., r, i,j,k, a)
    dchi5_up = np.stack([d_mu_4(chi5_up, r) for r in range(4)], axis=4)

    J5 = np.zeros(sh4 + (4, 10), dtype=complex); bJ5 = np.zeros(sh4 + (4, 10), dtype=complex)
    for a, (i, j) in enumerate(PAIRS5):
        J5[..., :, a] = (b_psi * (np.einsum('...ma,ab,...b->...m', psi5_dn[..., i, :, :], CP_R, eps5_dn[..., j, :])
                                - np.einsum('...ma,ab,...b->...m', psi5_dn[..., j, :, :], CP_R, eps5_dn[..., i, :]))
                       + b_chi * np.einsum('...ka,mab,...kb->...m', chi5_dn[..., i, j, :, :], Cg_dn, eps5_up))
        bJ5[..., :, a] = (b_psi * (np.einsum('...ma,ab,...b->...m', psi5_up[..., i, :, :], CP_L, eps5_up[..., j, :])
                                 - np.einsum('...ma,ab,...b->...m', psi5_up[..., j, :, :], CP_L, eps5_up[..., i, :]))
                        + b_chi * np.einsum('...ka,mab,...kb->...m', chi5_up[..., i, j, :, :], Cg_dn, eps5_dn))

    dA5 = np.einsum('ji,...mj->...mi', A5.conj(), J5) + np.einsum('ji,...mj->...mi', A5, bJ5)
    nidB5 = np.einsum('ji,...mj->...mi', B5.conj(), J5) - np.einsum('ji,...mj->...mi', B5, bJ5)
    d_dA5 = np.zeros(sh4 + (10, 4, 4), dtype=complex); d_nidB5 = np.zeros(sh4 + (10, 4, 4), dtype=complex)
    dJ5_raw = np.zeros(sh4 + (10, 4, 4), dtype=complex); dbJ5_raw = np.zeros(sh4 + (10, 4, 4), dtype=complex)
    for m in range(4):
        for n in range(4):
            d_dA5[..., :, m, n] = d_mu_4(dA5[..., n, :], m) - d_mu_4(dA5[..., m, :], n)
            d_nidB5[..., :, m, n] = d_mu_4(nidB5[..., n, :], m) - d_mu_4(nidB5[..., m, :], n)
            dJ5_raw[..., :, m, n] = d_mu_4(J5[..., n, :], m) - d_mu_4(J5[..., m, :], n)
            dbJ5_raw[..., :, m, n] = -(d_mu_4(bJ5[..., n, :], m) - d_mu_4(bJ5[..., m, :], n))
    d_dA5_p, d_dA5_m = proj_sd(d_dA5), proj_asd(d_dA5)
    dJ5_p, dbJ5_m = proj_sd(dJ5_raw), proj_asd(dbJ5_raw)

    d0_Op5 = np.zeros(sh4 + (10, 4, 4), dtype=complex); d0_Om5 = np.zeros(sh4 + (10, 4, 4), dtype=complex)
    for a, (i, j) in enumerate(PAIRS5):
        t1 = np.einsum('...bp,pq,...aq->...ab', psi5_up[..., j, :, :], CP_L, deps5_up[..., i, :, :]) + np.einsum('...ap,pq,...bq->...ab', psi5_up[..., i, :, :], CP_L, deps5_up[..., j, :, :])
        d0_Op5[..., a, :, :] = c_pp * proj_sd(t1 - np.swapaxes(t1, -1, -2)) - c_pc * proj_sd(np.einsum('...kp,ablpq,...klq->...ab', chi5_up[..., i, j, :, :], Cg2g1_T, deps5_dn, optimize=True))
        t2 = np.einsum('...bp,pq,...aq->...ab', psi5_dn[..., j, :, :], CP_R, deps5_dn[..., i, :, :]) + np.einsum('...ap,pq,...bq->...ab', psi5_dn[..., i, :, :], CP_R, deps5_dn[..., j, :, :])
        d0_Om5[..., a, :, :] = c_pp * proj_asd(t2 - np.swapaxes(t2, -1, -2)) - c_pc * proj_asd(np.einsum('...kp,ablpq,...klq->...ab', chi5_dn[..., i, j, :, :], Cg2g1_T, deps5_up, optimize=True))

    def eval_S0_N5_4d(cFp_in, bcFm_in):
        cFp_5 = np.zeros(sh4 + (5, 5, 4, 4), dtype=complex); bcFm_5 = np.zeros(sh4 + (5, 5, 4, 4), dtype=complex)
        for a, (i, j) in enumerate(PAIRS5):
            cFp_5[..., i, j, :, :] = cFp_in[..., a, :, :]; cFp_5[..., j, i, :, :] = -cFp_in[..., a, :, :]
            bcFm_5[..., i, j, :, :] = bcFm_in[..., a, :, :]; bcFm_5[..., j, i, :, :] = -bcFm_in[..., a, :, :]
        cFp_g = np.einsum('...ijab,abpq->...ijpq', cFp_5, gam2_up, optimize=True)
        bcFm_g = np.einsum('...ijab,abpq->...ijpq', bcFm_5, gam2_up, optimize=True)
        dp_dn = a_psi * np.einsum('...ijpq,mqr,...jr->...imp', cFp_g, gam_dn, eps5_up, optimize=True)
        dp_up = a_psi * np.einsum('...ijpq,mqr,...jr->...imp', bcFm_g, gam_dn, eps5_dn, optimize=True)
        # Note: in Dchi_up * dF_chi_dn, Dchi_up is ALREADY totally antisym in (i,j,k), so [ij k] antisym is automatic!
        dc_dn = a_chi * np.einsum('...ijpq,...kq->...ijkp', cFp_g, eps5_dn, optimize=True)
        dc_up = a_chi * np.einsum('...ijpq,...kq->...ijkp', bcFm_g, eps5_up, optimize=True)
        dRS = -2.0 * c_RS * (np.sum(np.einsum('...rima,mrsab,...isb->...', dpsi5_up, Cg3, dp_dn, optimize=True))
                           + np.sum(np.einsum('...rima,mrsab,...isb->...', dpsi5_dn, Cg3, dp_up, optimize=True)))
        dDir = -2.0 * c_Dir * (np.sum(np.einsum('...rijka,rab,...ijkb->...', dchi5_up, Cg_up, dc_dn, optimize=True))
                             + np.sum(np.einsum('...rijka,rab,...ijkb->...', dchi5_dn, Cg_up, dc_up, optimize=True)))
        return dRS + dDir

    cFp4_cl = np.einsum('ij,...jmn->...imn', K5, Fp4); bcFm4_cl = np.einsum('ij,...jmn->...imn', K5.conj(), Fm4)
    dS0_4 = eval_S0_N5_4d(cFp4_cl, bcFm4_cl)
    dSP_4 = -0.5 * np.sum(dot2(cFp4_cl, d0_Op5) + dot2(bcFm4_cl, d0_Om5))
    dSM_4 = -0.25 * np.sum(dot2(Fp4, np.einsum('ij,...jmn->...imn', G5, d_dA5_p)) + dot2(Fm4, np.einsum('ij,...jmn->...imn', G5.conj(), d_dA5_m)))
    err_4d_cl = abs(dS0_4 + dSP_4 + dSM_4) / abs(dSM_4)

    gI5 = proj_sd(bl_c4((10, 4, 4), 0.1)); bgI5 = proj_asd(bl_c4((10, 4, 4), 0.1))
    hat_dS_4 = eval_S0_N5_4d(-2.0 * np.einsum('ij,...jmn->...imn', M5, gI5), -2.0 * np.einsum('ij,...jmn->...imn', M5.conj(), bgI5))
    dI_off_4 = np.sum(dot2(gI5, np.einsum('ij,...jmn->...imn', K5, d_dA5_p) + np.einsum('ij,...jmn->...imn', M5, d0_Op5))
                    + dot2(bgI5, np.einsum('ij,...jmn->...imn', K5.conj(), d_dA5_m) + np.einsum('ij,...jmn->...imn', M5.conj(), d0_Om5)))
    dI_cov0_4 = np.sum(dot2(gI5, dJ5_p) + dot2(bgI5, -dbJ5_m))
    err_4d_O1 = abs((hat_dS_4 + dI_off_4) - dI_cov0_4) / abs(dI_cov0_4)
    print(f"  [1E-iii] N=5 true 4D lattice (7^4=2401 sites, all 4 k_mu independent, max|M-I|={np.max(np.abs(M5-np.eye(10))):.3f}):")
    print(f"    Classical local SUSY dF=0 err={err_4d_cl:.2e} | O(lam) off-shell M-cancellation err={err_4d_O1:.2e}")
    assert err_4d_cl < 1e-13 and err_4d_O1 < 1e-13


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
        Mh = np.zeros_like(M)
        Mh[0, 0] = M[0, 0]
        Mh[1:N-1, 1:N-1] = M[1:N-1, 1:N-1]
        Mh[N-1, N-1] = M[N-1, N-1]
        return Mh, M - Mh

    def rand_uN(N, scale=1.0):
        A = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N))
        return expm(0.5 * (A - A.conj().T) * scale)

    def coset_decompose(U_mat, N):
        h = np.zeros((N, N), dtype=complex)
        h[0, 0] = U_mat[0, 0] / abs(U_mat[0, 0])
        h[N-1, N-1] = U_mat[N-1, N-1] / abs(U_mat[N-1, N-1])
        B_mid = U_mat[1:N-1, 1:N-1]
        U_s, _, Vh_s = np.linalg.svd(B_mid)
        h[1:N-1, 1:N-1] = U_s @ Vh_s
        u_sec = h.conj().T @ U_mat
        return h, u_sec

    for N in (4, 5, 6, 8):
        u0 = rand_uN(N, 0.5)
        _, u_t = coset_decompose(u0, N)
        Om = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N)); Om = 0.5 * (Om - Om.conj().T)
        g_z = rand_uN(N, 0.7)
        dg_ginv = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N)); dg_ginv = 0.5 * (dg_ginv - dg_ginv.conj().T)
        dg = dg_ginv @ g_z
        Om_p = g_z.conj().T @ Om @ g_z - g_z.conj().T @ dg

        X_du = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N)); X_du = 0.5 * (X_du - X_du.conj().T)
        du = X_du @ u_t
        omega = du @ u_t.conj().T + u_t @ Om @ u_t.conj().T
        u_p_P = u_t @ g_z
        du_p_P = du @ g_z + u_t @ dg
        omega_p_P = du_p_P @ u_p_P.conj().T + u_p_P @ Om_p @ u_p_P.conj().T
        err_omega_P = np.max(np.abs(omega_p_P - omega))

        h_tz, u_tp = coset_decompose(u_t @ g_z, N)
        _, h_f = split_hf(h_tz, N)
        assert np.max(np.abs(h_f)) < 1e-15
        assert np.max(np.abs(h_tz.conj().T @ h_tz - np.eye(N))) < 1e-14

        eps_s = 1e-6
        _, u_tp_p = coset_decompose((expm(+eps_s * X_du) @ u_t) @ (expm(+eps_s * dg_ginv) @ g_z), N)
        _, u_tp_m = coset_decompose((expm(-eps_s * X_du) @ u_t) @ (expm(-eps_s * dg_ginv) @ g_z), N)
        du_tp = (u_tp_p - u_tp_m) / (2.0 * eps_s)
        omega_p_MH = du_tp @ u_tp.conj().T + u_tp @ Om_p @ u_tp.conj().T
        _, om_f = split_hf(omega, N)
        _, om_p_f = split_hf(omega_p_MH, N)
        err_om_f = np.max(np.abs(om_p_f - h_tz.conj().T @ om_f @ h_tz))

        B_val = rng.normal() + 1j * rng.normal()
        R_H = np.zeros((N, N), dtype=complex)
        R_H[0, 0] = 0.5 * B_val
        R_H[N-1, N-1] = 0.5 * B_val
        R_base = u_t.conj().T @ R_H @ u_t
        R_H_prime = u_tp @ (g_z.conj().T @ R_base @ g_z) @ u_tp.conj().T
        _, R_H_prime_f = split_hf(R_H_prime, N)
        err_Rf = np.max(np.abs(R_H_prime_f))
        err_Rh = np.max(np.abs(R_H_prime - h_tz.conj().T @ R_H @ h_tz))

        M_chi = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N))
        B_old = (u_t @ M_chi @ u_t.conj().T)[0, N-1]
        B_new = (u_tp @ (g_z.conj().T @ M_chi @ g_z) @ u_tp.conj().T)[0, N-1]
        B_exp = h_tz[0, 0].conj() * B_old * h_tz[N-1, N-1]
        err_B = abs(B_new - B_exp)

        R_kallosh = g_z.conj().T @ R_H @ g_z
        _, R_kallosh_f = split_hf(R_kallosh, N)
        kallosh_spurious = np.linalg.norm(R_kallosh_f)

        print(f"  N={N}: |d(omega_P)|={err_omega_P:.2e}, |d(omega_f)-cov|={err_om_f:.2e}, "
              f"|R'_f|={err_Rf:.2e}, |dB-cov|={err_B:.2e}  [2312.06794 fixed-t |R'_f|={kallosh_spurious:.2e}]")
        assert err_omega_P < 1e-14 and err_om_f < 1e-9 and err_Rf < 1e-14 and err_Rh < 1e-14 and err_B < 1e-14
        assert kallosh_spurious > 1e-2

    # --- 2B: Exact 256-dim graded algebra verification of BHSV Eqs. (2.35)-(3.5) ---
    print("\n[2B] Exact 256-dim graded differential-operator algebra (BHSV Eqs. (2.35)-(3.5)):")
    B_mat = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
    max_RB = 0.0
    for a in range(2):
        for bd in range(2):
            for c in range(2):
                for dd in range(2):
                    t1 = sum((0.5 * (e == a) * B_mat[c, bd] - 0.25 * (e == c) * B_mat[a, bd]) * B_mat[e, dd] for e in range(2))
                    t2 = sum((0.5 * (ed == bd) * B_mat[a, dd] - 0.25 * (ed == dd) * B_mat[a, bd]) * B_mat[c, ed] for ed in range(2))
                    max_RB = max(max_RB, abs(t1 - t2))

    def make_R_op(a, bd):
        R = np.zeros((16, 16), dtype=complex)
        for st in range(16):
            ops = [k for k in range(4) if (st >> k) & 1]
            for pos, k in enumerate(ops):
                if k in (0, 1):
                    terms = [(+0.5 * B_mat[k, bd], a), (-0.5 * B_mat[a, bd], k)]
                else:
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
    D_op = [np.zeros((16, 16), dtype=complex) for _ in range(2)]
    for a in range(2):
        for st in range(16):
            if not ((st >> a) & 1):
                parity = bin(st & ((1 << a) - 1)).count('1')
                D_op[a][st | (1 << a), st] = 1.0 if parity % 2 == 0 else -1.0

    bD_op = [np.zeros((16, 16), dtype=complex) for _ in range(2)]
    for bd in range(2):
        for st in range(16):
            if (st & 3) == 0:
                tbit = 2 + bd
                if not ((st >> tbit) & 1):
                    parity = bin(st & ((1 << tbit) - 1)).count('1')
                    bD_op[bd][st | (1 << tbit), st] = 1.0 if parity % 2 == 0 else -1.0
        for st in range(16):
            if (st & 3) in (1, 2):
                a = 0 if (st & 3) == 1 else 1
                rest = st ^ (1 << a)
                bD_op[bd][:, st] = -D_op[a] @ bD_op[bd][:, rest] + R_ops[a][bd][:, rest]
        for st in range(16):
            if (st & 3) == 3:
                rest1 = st ^ 1
                bD_op[bd][:, st] = -D_op[0] @ bD_op[bd][:, rest1] + R_ops[0][bd][:, rest1]

    D2 = 2.0 * (D_op[0] @ D_op[1])
    bD2 = 2.0 * (bD_op[0] @ bD_op[1])
    e0 = np.zeros(16, dtype=complex); e0[0] = 1.0
    err_comm_sq = np.linalg.norm((D2 @ bD2 - bD2 @ D2) @ e0)

    def grass_mult(bit):
        M = np.zeros((16, 16), dtype=complex)
        for st in range(16):
            if not ((st >> bit) & 1):
                parity = bin(st & ((1 << bit) - 1)).count('1')
                M[st | (1 << bit), st] = 1.0 if parity % 2 == 0 else -1.0
        return M

    Z_g = [grass_mult(0), grass_mult(1)]
    bZ_g = [grass_mult(2), grass_mult(3)]
    P_g = np.diag([1.0 if bin(s).count('1') % 2 == 0 else -1.0 for s in range(16)])
    I16 = np.eye(16, dtype=complex)
    zD = sum(np.kron(Z_g[a] @ P_g, D_op[a]) for a in range(2))
    bz_bD = sum(np.kron(bZ_g[ad] @ P_g, bD_op[ad]) for ad in range(2))
    B_zz = sum(B_mat[a, ad] * np.kron(Z_g[a] @ bZ_g[ad], I16) for a in range(2) for ad in range(2))

    def exp_nilp(M):
        I = np.eye(M.shape[0], dtype=complex)
        M2 = M @ M; M3 = M2 @ M; M4 = M3 @ M
        return I + M + 0.5 * M2 + (1.0/6.0) * M3 + (1.0/24.0) * M4

    vac256 = np.kron(e0, e0)
    lhs_vec = (np.eye(256) - (1.0/6.0) * B_zz) @ exp_nilp(zD + bz_bD) @ vac256
    rhs_vec = 0.5 * (exp_nilp(zD) @ exp_nilp(bz_bD) + exp_nilp(bz_bD) @ exp_nilp(zD)) @ vac256
    top_slice = slice(15 * 16, 16 * 16)
    err_bch_top = np.linalg.norm(lhs_vec[top_slice] - rhs_vec[top_slice])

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
    perms4 = list(permutations(range(4)))
    perm_idx = {p: i for i, p in enumerate(perms4)}
    def cycle_count(p):
        seen = [False] * 4; c = 0
        for i in range(4):
            if not seen[i]:
                c += 1; j = i
                while not seen[j]:
                    seen[j] = True; j = p[j]
        return c
    def comp_p(p, q): return tuple(p[q[i]] for i in range(4))
    def inv_p(p):
        res = [0] * 4
        for i, v in enumerate(p): res[v] = i
        return tuple(res)

    for N in (4, 5, 6, 8):
        G_wg = np.zeros((24, 24))
        for i, s in enumerate(perms4):
            sinv = inv_p(s)
            for j, t in enumerate(perms4):
                G_wg[i, j] = N ** cycle_count(comp_p(sinv, t))
        Wg = np.linalg.inv(G_wg)
        H_tau = [perm_idx[p] for p in [(0,1,2,3), (1,0,2,3), (0,1,3,2), (1,0,3,2)]]
        c_by_type = {0: [], 1: [], 2: []}
        for idx_s, s in enumerate(perms4):
            val = sum(Wg[idx_s, t] for t in H_tau)
            swaps = sum(1 for x in (0, 1) if s[x] in (2, 3))
            c_by_type[swaps].append(val)
        pref = 4.0 / ((N - 1) * (N**2) * (N + 2) * (N + 3))
        max_wg = max(abs(sum(c_by_type[0]) - pref * (N + 2)),
                     abs(sum(c_by_type[1]) - pref * (-4.0)),
                     abs(sum(c_by_type[2]) - pref * (2.0 / (N + 1))))
        print(f"  N={N}: Weingarten vs BHSV Eq.(4.7) max err = {max_wg:.2e}")
        assert max_wg < 1e-15

    # --- 2D: Exact Grassmann check of BHSV Appendix A nonlinear G-analyticity ---
    print("\n[2D] Exact Grassmann check of BHSV Appendix A (D_gamma^1 B_{alpha dot_beta} = 0):")
    def grass_mon(factors):
        keys = [k for _, k in factors]
        if len(set(keys)) < len(keys): return 0, None
        sgn = 1
        for s, _ in factors: sgn *= s
        arr = list(keys)
        for a in range(len(arr)):
            for b in range(a + 1, len(arr)):
                if arr[a] > arr[b]:
                    arr[a], arr[b] = arr[b], arr[a]; sgn *= -1
        return sgn, tuple(arr)
    def opair(a, b): return (1, (a, b)) if a < b else (-1, (b, a))

    poly_N8 = {}
    for perm in permutations(range(6)):
        i, k, m, n, p, q = perm
        se = 1 if sum(perm[a] > perm[b] for a in range(6) for b in range(a + 1, 6)) % 2 == 0 else -1
        s1, p1 = opair(i, k); s2, p2 = opair(m, n); s3, p3 = opair(p, q)
        for dc, dd, scd in ((0, 1, 1), (1, 0, -1)):
            st, mon = grass_mon([(se * scd * s1, (0, p1)), (s2, (dc, p2)), (s3, (dd, p3))])
            if mon is not None: poly_N8[mon] = poly_N8.get(mon, 0) + st
    nz_N8 = sum(1 for v in poly_N8.values() if v != 0)

    poly_J6, poly_K6 = {}, {}
    for perm in permutations(range(4)):
        i, m, r, s = perm
        se = 1 if sum(perm[a] > perm[b] for a in range(4) for b in range(a + 1, 4)) % 2 == 0 else -1
        s1, p1 = opair(i, m); s2, p2 = opair(r, s)
        for dd, dc, sdc in ((0, 1, 1), (1, 0, -1)):
            stJ, monJ = grass_mon([(-se * sdc * s1, ('chi', 0, p1)), (1, ('psi', dd)), (s2, ('chi', dc, p2))])
            if monJ is not None: poly_J6[monJ] = poly_J6.get(monJ, 0) + stJ
            stK, monK = grass_mon([(se * sdc * s1, ('chi', dd, p1)), (s2, ('chi', dc, p2)), (1, ('psi', 0))])
            if monK is not None: poly_K6[monK] = poly_K6.get(monK, 0) - 1.5 * stK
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

        stab_gl_I, stab_pel_I = inter_dim(Q_g, Q_gl), inter_dim(Q_g, Q_pel)
        s_gen = expm((Q_sp @ (rng.normal(size=dim_sp) * 0.3)).reshape(2*nv, 2*nv))
        s_inv = np.linalg.inv(s_gen)
        Q_gl_s  = orth(np.array([(s_gen @ Q_gl[:, i].reshape(2*nv, 2*nv) @ s_inv).ravel() for i in range(dim_gl)]).T, rcond=1e-12)
        Q_pel_s = orth(np.array([(s_gen @ Q_pel[:, i].reshape(2*nv, 2*nv) @ s_inv).ravel() for i in range(dim_pel)]).T, rcond=1e-12)
        stab_gl_g, stab_pel_g = inter_dim(Q_g, Q_gl_s), inter_dim(Q_g, Q_pel_s)
        dq_gl  = dim_sp - dim_g - dim_gl  + stab_gl_g
        dq_pel = dim_sp - dim_g - dim_pel + stab_pel_g

        X_out = (Q_sp @ evecs[:, -1]).reshape(2*nv, 2*nv)
        E_out = expm(0.2 * X_out)
        V0, V0_inv = Vs[0], np.linalg.inv(Vs[0])
        R_m = V0_inv.T @ (E_out.T @ (V0.T @ V0) @ E_out) @ V0_inv
        w_e, U_e = np.linalg.eigh(R_m)
        log_R = (U_e @ np.diag(np.log(w_e)) @ U_e.T).ravel()
        dist_orb = np.linalg.norm(log_R - Q_p @ (Q_p.T @ log_R))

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
