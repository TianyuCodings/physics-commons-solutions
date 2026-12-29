#!/usr/bin/env python3
"""
Verification suite for PC-007199:
Higher-point axial-anomaly tests near the massless many-flavor QCD transition.

Uses Python 3 standard library, numpy, and scipy ONLY (no numba, no network).
Verifies every analytical identity, spectral theorem, FRG/CFT exponent,
Landau ratio, and RG benchmark reported in SOLUTION.md.
"""

import math
import time
import numpy as np
from scipy.special import iv as bessel_i
from scipy.optimize import root
from scipy.integrate import quad, solve_ivp


def header(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# CHECK 1: Exact Finite-Dimensional Ginsparg-Wilson Ensemble (Nf = 2, 3, 4)
# =============================================================================
def build_gw_operator(n_plus: int, n_minus: int, n_doub: int, lam_hat: np.ndarray,
                      a: float, rng: np.random.Generator):
    """
    Construct an explicit finite-dimensional Ginsparg-Wilson Dirac operator D
    satisfying gamma_5 D + D gamma_5 = a D gamma_5 D and D^dag = gamma_5 D gamma_5,
    with n_plus right-handed zero modes, n_minus left-handed zero modes,
    n_doub real doubler modes at 2/a, and nonzero pairs mapped to stereographic
    eigenvalues +/- i * lam_hat_k (where |mu_k|^2 / (1 - a^2 |mu_k|^2 / 4) = lam_hat_k^2).
    """
    n_pairs = len(lam_hat)
    dim = n_plus + n_minus + n_doub + 2 * n_pairs
    gamma5 = np.zeros((dim, dim), dtype=np.complex128)
    D_diag = np.zeros((dim, dim), dtype=np.complex128)

    idx = 0
    # Right-handed zero modes: gamma5 = +1, D = 0
    for _ in range(n_plus):
        gamma5[idx, idx] = 1.0
        idx += 1
    # Left-handed zero modes: gamma5 = -1, D = 0
    for _ in range(n_minus):
        gamma5[idx, idx] = -1.0
        idx += 1
    # Doubler modes: D = 2/a, gamma5 = +1 or -1 (alternating)
    for j in range(n_doub):
        gamma5[idx, idx] = 1.0 if (j % 2 == 0) else -1.0
        D_diag[idx, idx] = 2.0 / a
        idx += 1
    # Nonzero chiral 2x2 blocks:
    # In chiral basis gamma5 = diag(1, -1), a 2x2 GW operator with eigenvalue pair
    # mu = (1 - e^{-i phi})/a (where tan(phi/2) = a * lam_hat / 2) is:
    # D_2x2 = (1/a) * [[1 - cos(phi), i sin(phi)], [i sin(phi), 1 - cos(phi)]]
    # Check: gamma5 D + D gamma5 = (2/a)(1-cos phi) gamma5;
    # a D gamma5 D = (1/a)((1-cos phi)^2 + sin^2 phi) gamma5 = (2/a)(1-cos phi) gamma5!
    # Check: gamma5 D gamma5 = (1/a)[[1-cos phi, -i sin phi], [-i sin phi, 1-cos phi]] = D^dag!
    for lh in lam_hat:
        phi = 2.0 * np.arctan(0.5 * a * lh)
        c, s = np.cos(phi), np.sin(phi)
        gamma5[idx, idx] = 1.0
        gamma5[idx + 1, idx + 1] = -1.0
        D_diag[idx, idx] = (1.0 - c) / a
        D_diag[idx + 1, idx + 1] = (1.0 - c) / a
        D_diag[idx, idx + 1] = 1j * s / a
        D_diag[idx + 1, idx] = 1j * s / a
        idx += 2

    # Conjugate by a random unitary matrix U so D and gamma5 are completely non-diagonal
    Z = rng.normal(size=(dim, dim)) + 1j * rng.normal(size=(dim, dim))
    Q_mat, R_mat = np.linalg.qr(Z)
    phases = np.diag(R_mat) / np.abs(np.diag(R_mat))
    U = Q_mat * phases[None, :]

    D = U @ D_diag @ U.conj().T
    g5 = U @ gamma5 @ U.conj().T
    return D, g5


def gw_determinant_explicit(D: np.ndarray, g5: np.ndarray, a: float, M: np.ndarray) -> complex:
    """
    Compute det[D_f(M)] where D_f(M) = I_Nf x D + M x (P_R Phat_R) + M^dag x (P_L Phat_L)
    using Luscher's exact GW chiral projectors.
    """
    dim = D.shape[0]
    Nf = M.shape[0]
    I_d = np.eye(dim, dtype=np.complex128)
    g5_hat = g5 @ (I_d - a * D)
    PR = 0.5 * (I_d + g5)
    PL = 0.5 * (I_d - g5)
    PR_hat = 0.5 * (I_d + g5_hat)
    PL_hat = 0.5 * (I_d - g5_hat)
    Op = (np.kron(np.eye(Nf, dtype=np.complex128), D)
          + np.kron(M, PR @ PR_hat)
          + np.kron(M.conj().T, PL @ PL_hat))
    sign, logdet = np.linalg.slogdet(Op)
    return sign * np.exp(logdet)


def check_1_gw_identities():
    header("CHECK 1: Exact Ginsparg-Wilson Lattice Identities (Nf = 2, 3, 4)")
    rng = np.random.default_rng(20261228)
    a = 0.35

    # 1a. Verify GW relation, gamma5-Hermiticity, and exact determinant factorization
    # for arbitrary non-Hermitian complex mass matrix M
    for Nf in [2, 3, 4]:
        n_plus, n_minus, n_doub = 2, 1, 1
        lam_hat = np.array([0.41, 0.87, 1.53])
        D, g5 = build_gw_operator(n_plus, n_minus, n_doub, lam_hat, a, rng)

        gw_err = np.linalg.norm(g5 @ D + D @ g5 - a * (D @ g5 @ D))
        herm_err = np.linalg.norm(D.conj().T - g5 @ D @ g5)
        assert gw_err < 1e-13, f"GW relation failed: {gw_err}"
        assert herm_err < 1e-13, f"gamma5-Hermiticity failed: {herm_err}"

        # Arbitrary complex non-Hermitian M
        M = rng.normal(size=(Nf, Nf)) + 1j * rng.normal(size=(Nf, Nf))
        det_num = gw_determinant_explicit(D, g5, a, M)

        # Analytic factorization formula:
        # det D(M) = (2/a)^{Nf * n_doub} * (det M)^{n_+} * (det M^dag)^{n_-}
        #            * prod_k [ cos^2(phi_k/2)^{Nf} * det(lam_hat_k^2 I + M^dag M) ]
        # Wait: check the pair factor! In 2x2 block at M=0, det(D_2x2) = (2/a^2)(1-cos phi) = (4/a^2) sin^2(phi/2)
        # With lam_hat = (2/a) tan(phi/2), we have (4/a^2) sin^2(phi/2) = cos^2(phi/2) * lam_hat^2.
        # And 1 - a^2 |mu|^2 / 4 = 1 - sin^2(phi/2) = cos^2(phi/2)!
        c_pair = 1.0 + 0j
        MdM = M.conj().T @ M
        for lh in lam_hat:
            phi = 2.0 * np.arctan(0.5 * a * lh)
            cos2 = np.cos(0.5 * phi) ** 2
            c_pair *= (cos2 ** Nf) * np.linalg.det((lh ** 2) * np.eye(Nf) + MdM)
        det_exact = ((2.0 / a) ** (Nf * n_doub)) * (np.linalg.det(M) ** n_plus) * (np.linalg.det(M.conj().T) ** n_minus) * c_pair
        rel_err = abs(det_num - det_exact) / abs(det_exact)
        assert rel_err < 1e-12, f"Factorization failed for Nf={Nf}: {rel_err}"

        # Check exact SU(Nf)_L x SU(Nf)_R invariance and U(1)_A anomaly on single config
        Z1 = rng.normal(size=(Nf, Nf)) + 1j * rng.normal(size=(Nf, Nf))
        Z2 = rng.normal(size=(Nf, Nf)) + 1j * rng.normal(size=(Nf, Nf))
        UL, _ = np.linalg.qr(Z1); UL /= np.linalg.det(UL) ** (1.0 / Nf)
        UR, _ = np.linalg.qr(Z2); UR /= np.linalg.det(UR) ** (1.0 / Nf)
        theta = 0.73
        M_rot = np.exp(1j * theta / Nf) * (UL.conj().T @ M @ UR)
        det_rot = gw_determinant_explicit(D, g5, a, M_rot)
        Q = n_plus - n_minus
        anom_err = abs(det_rot - np.exp(1j * theta * Q) * det_num) / abs(det_num)
        assert anom_err < 1e-12, f"Anomaly check failed for Nf={Nf}: {anom_err}"
        print(f"  Nf={Nf}: GW err={gw_err:.2e}, det factorization rel err={rel_err:.2e}, U(1)_A anomaly rel err={anom_err:.2e}")

    # 1b. Construct a CP-symmetric multi-configuration GW ensemble (finite V4 = 2.5)
    # and verify:
    #   (i) resolvent cumulant identity C(m1..mNf) = V4^{-1} kappa_Nf(X1..XNf)
    #   (ii) exact finite-mass theta=pi sign-flip identity & positivity C >= 0
    #   (iii) exact mixed-channel topological-cumulant Ward identity tower (k=1 for Nf=3; k=1,2 for Nf=4)
    #   (iv) exact connected Carabba-Meggiolaro identity D_{U(1),c}(0) = (-1)^Nf (Nf)! C
    #        vs unconnected D_{U(1),full}(m) divergence with V4!
    V4 = 2.5
    # Build CP-paired configurations (Q and -Q with equal gauge weight w_r and identical nonzero spectra)
    configs = [
        # (weight, n_plus, n_minus, lam_hat_array)
        (0.45, 0, 0, np.array([0.62, 1.15, 1.85])),
        (0.25, 0, 0, np.array([0.78, 1.32, 2.05])),
        (0.11, 1, 0, np.array([0.55, 1.10, 1.75])),
        (0.11, 0, 1, np.array([0.55, 1.10, 1.75])),
        (0.03, 2, 0, np.array([0.68, 1.25, 1.90])),
        (0.03, 0, 2, np.array([0.68, 1.25, 1.90])),
        (0.01, 1, 1, np.array([0.48, 1.02, 1.68])),
    ]

    def ensemble_Z(M: np.ndarray, theta: float = 0.0) -> complex:
        """Partition function using exact GW determinant factorization (already verified to 1e-13)."""
        Nf = M.shape[0]
        MdM = M.conj().T @ M
        detM = np.linalg.det(M)
        detMd = np.linalg.det(M.conj().T)
        Zval = 0.0 + 0j
        for w, np_, nm_, lams in configs:
            Q = np_ - nm_
            prod_nz = 1.0 + 0j
            for lh in lams:
                prod_nz *= np.linalg.det((lh ** 2) * np.eye(Nf) + MdM)
            Zval += w * np.exp(1j * theta * Q) * (detM ** np_) * (detMd ** nm_) * prod_nz
        return Zval

    def ensemble_W(M: np.ndarray, theta: float = 0.0) -> float:
        Zval = ensemble_Z(M, theta)
        assert abs(Zval.imag) < 1e-12 * max(1.0, abs(Zval.real))
        return float(np.log(Zval.real) / V4)

    def ensemble_W_batch(Ms: np.ndarray) -> np.ndarray:
        """Vectorized ensemble_W over a batch of matrices Ms of shape (B, Nf, Nf)."""
        B, Nf, _ = Ms.shape
        MdM = np.matmul(np.conj(np.swapaxes(Ms, -1, -2)), Ms)
        detM = np.linalg.det(Ms)
        detMd = np.linalg.det(np.conj(np.swapaxes(Ms, -1, -2)))
        I_nf = np.eye(Nf, dtype=np.complex128)[None, :, :]
        Zval = np.zeros(B, dtype=np.complex128)
        for w, np_, nm_, lams in configs:
            prod_nz = np.ones(B, dtype=np.complex128)
            for lh in lams:
                prod_nz *= np.linalg.det((lh ** 2) * I_nf + MdM)
            Zval += w * (detM ** np_) * (detMd ** nm_) * prod_nz
        assert np.max(np.abs(Zval.imag)) < 1e-11 * max(1.0, float(np.max(np.abs(Zval.real))))
        return np.log(Zval.real) / V4

    def mixed_fd_raw(func, x0, idxs, h=1e-3):
        n = len(idxs)
        tot = 0.0
        for mask in range(1 << n):
            x = x0.copy()
            sgn = 1.0
            for b in range(n):
                if (mask >> b) & 1:
                    x[idxs[b]] += h
                else:
                    x[idxs[b]] -= h
                    sgn *= -1.0
            tot += sgn * func(x)
        return tot / ((2.0 * h) ** n)

    def mixed_fd(func, x0, idxs, h=2e-3):
        # 4th-order Richardson extrapolation: (4*D(h/2) - D(h)) / 3
        return (4.0 * mixed_fd_raw(func, x0, idxs, 0.5 * h) - mixed_fd_raw(func, x0, idxs, h)) / 3.0

    # Joint cumulant of 3 or 4 random variables from raw expectations
    def joint_cumulant_3(vals, probs):
        # vals shape: (3, Nconf)
        v = vals - np.sum(vals * probs[None, :], axis=1, keepdims=True)
        return float(np.sum(probs * v[0] * v[1] * v[2]))

    def joint_cumulant_4(vals, probs):
        v = vals - np.sum(vals * probs[None, :], axis=1, keepdims=True)
        m1234 = np.sum(probs * v[0] * v[1] * v[2] * v[3])
        m12 = np.sum(probs * v[0] * v[1])
        m34 = np.sum(probs * v[2] * v[3])
        m13 = np.sum(probs * v[0] * v[2])
        m24 = np.sum(probs * v[1] * v[3])
        m14 = np.sum(probs * v[0] * v[3])
        m23 = np.sum(probs * v[1] * v[2])
        return float(m1234 - m12 * m34 - m13 * m24 - m14 * m23)

    for Nf in [3, 4]:
        # Distinct positive masses
        m_vec = np.array([0.23, 0.31, 0.41, 0.53][:Nf])

        # Compute exact ensemble probabilities and observables X_f, Q at diagonal M = diag(m_vec)
        weights = []
        Qs = []
        Xs = [[] for _ in range(Nf)]
        for w, np_, nm_, lams in configs:
            N0 = np_ + nm_
            Q = np_ - nm_
            det_val = (np.prod(m_vec) ** N0) * np.prod([np.prod(lams ** 2 + mf ** 2) for mf in m_vec])
            weights.append(w * det_val)
            Qs.append(Q)
            for f in range(Nf):
                Xf = N0 / m_vec[f] + np.sum(2.0 * m_vec[f] / (lams ** 2 + m_vec[f] ** 2))
                Xs[f].append(Xf)
        probs = np.array(weights)
        probs /= np.sum(probs)
        Qs = np.array(Qs, dtype=float)
        Xs = np.array(Xs, dtype=float)

        # (i) Resolvent cumulant identity: C(m1..mNf) = d^{Nf} W / (dm1..dmNf) = V4^{-1} kappa_Nf(X1..XNf)
        W_of_m = lambda mv: ensemble_W(np.diag(mv))
        h_fd = 2.0e-2 if Nf == 4 else 8.0e-3
        C_fd = mixed_fd(W_of_m, m_vec, list(range(Nf)), h=h_fd)
        if Nf == 3:
            C_cum = joint_cumulant_3(Xs, probs) / V4
        else:
            C_cum = joint_cumulant_4(Xs, probs) / V4
        err_cum = abs(C_fd - C_cum) / abs(C_cum)
        assert err_cum < 1e-6, f"Resolvent cumulant mismatch Nf={Nf}: {C_fd} vs {C_cum}"

        # (ii) Exact finite-mass theta=pi sign-flip identity (WITHOUT analyticity!)
        # -(1 / (2^Nf prod m)) sum_{sigma in {+-1}^Nf} (prod sigma) f(sigma*m)
        # = +(1 / (2^Nf prod m)) sum_{sigma} (prod sigma) W(sigma*m) = (W(m;0) - W(m;pi)) / (2 prod m)
        alt_sum = 0.0
        for mask in range(1 << Nf):
            sigs = np.array([1.0 if ((mask >> b) & 1) else -1.0 for b in range(Nf)])
            alt_sum += np.prod(sigs) * ensemble_W(np.diag(sigs * m_vec))
        lhs_flip = alt_sum / ((2.0 ** Nf) * np.prod(m_vec))
        rhs_flip = (ensemble_W(np.diag(m_vec), 0.0) - ensemble_W(np.diag(m_vec), np.pi)) / (2.0 * np.prod(m_vec))
        err_flip = abs(lhs_flip - rhs_flip) / abs(rhs_flip)
        assert err_flip < 1e-13 and rhs_flip >= 0.0

        # (iii) Exact mixed-channel topological-cumulant Ward identity tower
        # C_k = (-1)^k d^{Nf} W / (dp1..dp_{2k} dm_{2k+1}..dm_{Nf})
        #     = (1 / (V4 prod_{j=1}^{2k} m_j)) kappa_Nf(Q,...,Q, X_{2k+1},...,X_{Nf})
        W_mp = lambda x: ensemble_W(np.diag(x[:Nf] + 1j * x[Nf:]))
        x0_mp = np.concatenate([m_vec, np.zeros(Nf)])
        # k = 1
        C1_fd = -mixed_fd(W_mp, x0_mp, [Nf, Nf + 1] + list(range(2, Nf)), h=h_fd)
        if Nf == 3:
            C1_cum = joint_cumulant_3(np.vstack([Qs, Qs, Xs[2]]), probs) / (V4 * m_vec[0] * m_vec[1])
        else:
            C1_cum = joint_cumulant_4(np.vstack([Qs, Qs, Xs[2], Xs[3]]), probs) / (V4 * m_vec[0] * m_vec[1])
        err_C1 = abs(C1_fd - C1_cum) / abs(C1_cum)
        assert err_C1 < 1e-6, f"C1 Ward identity failed Nf={Nf}: {C1_fd} vs {C1_cum}"

        extra_msg = ""
        if Nf == 4:
            # k = 2: C2 = +d^4 W / (dp1 dp2 dp3 dp4) = chi_{t,4} / (m1 m2 m3 m4)
            C2_fd = mixed_fd(W_mp, x0_mp, [4, 5, 6, 7], h=2.0e-2)
            C2_cum = joint_cumulant_4(np.vstack([Qs, Qs, Qs, Qs]), probs) / (V4 * np.prod(m_vec))
            err_C2 = abs(C2_fd - C2_cum) / abs(C2_cum)
            assert err_C2 < 1e-5, f"C2 Ward identity failed Nf=4: {C2_fd} vs {C2_cum}"
            extra_msg = f", C2_Ward err={err_C2:.2e}"

        # (iv) Exact chiral limit m -> 0: C(0), chi_t/m^Nf, (f(pi)-f(0))/(2 m^Nf),
        #      and connected Carabba-Meggiolaro identity D_{U(1),c}(0) = (-1)^Nf (Nf)! C
        # Exact analytical value of C(0) for this finite ensemble:
        # Z(M) = Z0 + Z1 * (det M + det M^dag) + O(M^2)
        # where Z0 = sum_{Q=0, N0=0} w * prod lh^{2 Nf}, Z1 = sum_{n+=1, n-=0} w * prod lh^{2 Nf}.
        Z0 = sum(w * (np.prod(lams ** 2) ** Nf) for w, np_, nm_, lams in configs if np_ == 0 and nm_ == 0)
        Z1 = sum(w * (np.prod(lams ** 2) ** Nf) for w, np_, nm_, lams in configs if np_ == 1 and nm_ == 0)
        C_zero_exact = 2.0 * (Z1 / Z0) / V4  # because W = W0 + (Z1/Z0)/V4 * (det M + det M^dag) = W0 + (C/2)(det M + det M^dag)

        # Evaluate connected D_{U(1),c}(0) = (-1)^Nf * [det(d/dM^T) + det(d/dM^*)] W(M, M^dag) at M = 0
        # For M = S + i P, d/dM_{ij} = 1/2 (d/dS_{ij} - i d/dP_{ij}), so
        # for real matrix M = S, det(d/dM) acts on holomorphic part and gives exact factorial!
        # Let's evaluate det(d/dM^T) W(M, 0) + det(d/dM^*) W(0, M^dag) directly by finite differences
        # in the full Nf x Nf complex matrix space (treating M and M^dag as independent via real/imag parts)!
        # Actually for real S, d/dM_{ij} = (d/dS_{ij} - i d/dP_{ij})/2:
        # Since W(M, M^dag) is real on real S and symmetric under M <-> M^dag, let's compute the exact
        # permutation sum sum_{sigma in S_Nf} sgn(sigma) prod_{r=1}^{Nf} (d/dM_{r, sigma(r)}) W|_{M=0}
        # via complex-step / Wirtinger finite differences!
        from itertools import permutations
        def wirtinger_mixed_deriv_raw(perm, conjugate, h_step):
            n_sp = 1 << Nf
            n_pm = 1 << Nf
            B = n_sp * n_pm
            Ms = np.zeros((B, Nf, Nf), dtype=np.complex128)
            weights_c = np.zeros(B, dtype=np.complex128)
            idx_b = 0
            for sp_mask in range(n_sp):
                coeff = (0.5 ** Nf) / ((2.0 * h_step) ** Nf)
                for b in range(Nf):
                    if (sp_mask >> b) & 1:
                        coeff *= (1j if conjugate else -1j)
                for pm_mask in range(n_pm):
                    sgn = 1.0
                    for b in range(Nf):
                        step = h_step if ((pm_mask >> b) & 1) else -h_step
                        if not ((pm_mask >> b) & 1):
                            sgn *= -1.0
                        if (sp_mask >> b) & 1:
                            Ms[idx_b, b, perm[b]] += 1j * step
                        else:
                            Ms[idx_b, b, perm[b]] += step
                    weights_c[idx_b] = coeff * sgn
                    idx_b += 1
            W_vals = ensemble_W_batch(Ms)
            return complex(np.dot(weights_c, W_vals))

        def wirtinger_mixed_deriv(perm, conjugate=False):
            h_step = 2.0e-2 if Nf == 4 else 8.0e-3
            return (4.0 * wirtinger_mixed_deriv_raw(perm, conjugate, 0.5 * h_step)
                    - wirtinger_mixed_deriv_raw(perm, conjugate, h_step)) / 3.0

        def perm_sign(p):
            inv = sum(1 for i in range(len(p)) for j in range(i + 1, len(p)) if p[i] > p[j])
            return -1 if (inv % 2) else 1

        D_conn_num = 0.0 + 0j
        for p in permutations(range(Nf)):
            sg = perm_sign(p)
            D_conn_num += sg * (wirtinger_mixed_deriv(p, False) + wirtinger_mixed_deriv(p, True))
        D_conn_num *= ((-1) ** Nf)
        D_conn_pred = ((-1) ** Nf) * math.factorial(Nf) * C_zero_exact
        err_cm = abs(D_conn_num - D_conn_pred) / abs(D_conn_pred)
        assert err_cm < 1e-5, f"Carabba-Meggiolaro identity failed Nf={Nf}: {D_conn_num} vs {D_conn_pred}"

        # Also check chi_t/m^Nf and (f(pi)-f(0))/(2 m^Nf) at small m
        m_small = 5e-3 if Nf == 4 else 1e-3
        # Compute chi_t at m_small
        m_deg = np.full(Nf, m_small)
        w_deg = []
        q_deg = []
        for w, np_, nm_, lams in configs:
            N0 = np_ + nm_
            det_val = (m_small ** (Nf * N0)) * (np.prod(lams ** 2 + m_small ** 2) ** Nf)
            w_deg.append(w * det_val)
            q_deg.append(np_ - nm_)
        p_deg = np.array(w_deg); p_deg /= np.sum(p_deg)
        q_deg = np.array(q_deg, dtype=float)
        chi_t_small = np.sum(p_deg * q_deg ** 2) / V4
        Chat_small = chi_t_small / (m_small ** Nf)
        Cpi_small = (ensemble_W(np.diag(m_deg), 0.0) - ensemble_W(np.diag(m_deg), np.pi)) / (2.0 * m_small ** Nf)
        b2_small = -(np.sum(p_deg * q_deg ** 4) - 3.0 * (np.sum(p_deg * q_deg ** 2) ** 2)) / (12.0 * np.sum(p_deg * q_deg ** 2))

        assert abs(b2_small + 1.0 / 12.0) < 1e-5, f"b2 did not converge to -1/12: {b2_small}"
        print(f"  Nf={Nf} ensemble: C_cum err={err_cum:.2e}, flip err={err_flip:.2e}, C1_Ward err={err_C1:.2e}{extra_msg}")
        print(f"    C(0)={C_zero_exact:.8f}, chi_t/m^Nf={Chat_small:.8f}, (f_pi-f_0)/(2m^Nf)={Cpi_small:.8f}, b2(m={m_small:.0e})={b2_small:.8f}")
        print(f"    D_U1,c(0)={D_conn_num.real:+.8f} vs (-1)^Nf (Nf)! C = {D_conn_pred:+.8f} (rel err={err_cm:.2e})")

    # 1c. Verify explicit volume divergence of UNCONNECTED D_{U(1),full}^{(Nf)}(m) vs intensive D_{U(1),c}^{(Nf)}(m)
    # Using exact generating functional Z(M, M^dag) = exp(V4 * [f2 Tr(M^dag M) + (C/2)(det M + det M^dag)])
    f2_val, C_val, m_test = 0.8, 0.35, 0.15
    print("  Unconnected D_{U(1),full}(m) vs connected D_{U(1),c}(m) as V4 grows (f2=0.8, C=0.35, m=0.15):")
    for Nf in [2, 3]:
        for Vtest in [10.0, 50.0, 200.0]:
            W_gf = lambda M: f2_val * np.real(np.trace(M.conj().T @ M)) + C_val * np.real(np.linalg.det(M))
            h_u = 1e-4 / (Vtest / 10.0) ** 0.5
            from itertools import permutations
            def perm_sgn(p):
                return -1 if (sum(1 for i in range(len(p)) for j in range(i + 1, len(p)) if p[i] > p[j]) % 2) else 1
            D_full_num = 0.0 + 0j
            for p in permutations(range(Nf)):
                sg = perm_sgn(p)
                for conj in (False, True):
                    tot = 0.0 + 0j
                    for sp_mask in range(1 << Nf):
                        coeff = (0.5 ** Nf)
                        for b in range(Nf):
                            if (sp_mask >> b) & 1:
                                coeff *= (1j if conj else -1j)
                        fd_sum = 0.0
                        for pm_mask in range(1 << Nf):
                            S_mat = m_test * np.eye(Nf)
                            P_mat = np.zeros((Nf, Nf))
                            sgn = 1.0
                            for b in range(Nf):
                                step = h_u if ((pm_mask >> b) & 1) else -h_u
                                if not ((pm_mask >> b) & 1):
                                    sgn *= -1.0
                                if (sp_mask >> b) & 1:
                                    P_mat[b, p[b]] += step
                                else:
                                    S_mat[b, p[b]] += step
                            fd_sum += sgn * np.exp(Vtest * (W_gf(S_mat + 1j * P_mat) - W_gf(m_test * np.eye(Nf))))
                        tot += coeff * fd_sum / ((2.0 * h_u) ** Nf)
                    D_full_num += sg * tot
            D_full_num *= ((-1) ** Nf) / Vtest
            w1 = f2_val * m_test + 0.5 * C_val * (m_test ** (Nf - 1))
            if Nf == 2:
                D_full_pred = 2.0 * C_val + 2.0 * Vtest * (w1 ** 2)
            else:
                D_full_pred = -6.0 * C_val - 6.0 * Vtest * C_val * m_test * w1 - 2.0 * (Vtest ** 2) * (w1 ** 3)
            rel_e = abs(D_full_num.real - D_full_pred) / abs(D_full_pred)
            assert rel_e < 1e-4, f"Unconnected divergence mismatch: {D_full_num.real} vs {D_full_pred}"
            print(f"    Nf={Nf}, V4={Vtest:6.1f}: D_full={D_full_num.real:+12.4f}, analytic={D_full_pred:+12.4f} (rel err={rel_e:.2e})")


# =============================================================================
# CHECK 2: Non-Analyticity Diagnostic Channel Ratios
# =============================================================================
def check_2_nonanalytic_ratios():
    header("CHECK 2: Exact Non-Analyticity Diagnostic Channel Ratios")

    def W_anom(m, p, gamma):
        z = m + 1j * p
        d = np.prod(z)
        return ((d + np.conj(d)).real) ** gamma

    def mixed_fd(f, x0, idxs, h=1e-2):
        def raw(hs):
            n = len(idxs)
            tot = 0.0
            for mask in range(1 << n):
                x = x0.copy()
                sgn = 1.0
                for b in range(n):
                    if (mask >> b) & 1:
                        x[idxs[b]] += hs
                    else:
                        x[idxs[b]] -= hs
                        sgn *= -1.0
                tot += sgn * f(x)
            return tot / ((2.0 * hs) ** n)
        return (4.0 * raw(0.5 * h) - raw(h)) / 3.0

    for Nf in [3, 4]:
        print(f"  Nf = {Nf}:")
        m0 = np.full(Nf, 1.5)
        x0 = np.concatenate([m0, np.zeros(Nf)])
        h_na = 2.0e-2 if Nf == 4 else 1.0e-2
        for gamma in [1.0, 0.70, 0.42, 1.30]:
            f = lambda x: W_anom(x[:Nf], x[Nf:], gamma)
            C0 = mixed_fd(f, x0, list(range(Nf)), h=h_na)
            C1 = -mixed_fd(f, x0, [Nf, Nf + 1] + list(range(2, Nf)), h=h_na)
            Chat = gamma * f(x0) / np.prod(m0)
            p_C0 = gamma ** (Nf - 1)
            p_C1 = gamma ** (Nf - 2)
            assert abs(C0 / Chat - p_C0) < 1e-6
            assert abs(C1 / Chat - p_C1) < 1e-6
            line = f"    gamma={gamma:.2f}: C0/Chat={C0/Chat:.6f} (exact {p_C0:.6f}), C1/Chat={C1/Chat:.6f} (exact {p_C1:.6f}), C0/C1={C0/C1:.6f}"
            if Nf == 4:
                C2 = mixed_fd(f, x0, [4, 5, 6, 7], h=h_na)
                p_C2 = 3.0 * gamma - 2.0
                assert abs(C2 / Chat - p_C2) < 1e-6
                line += f", C2/Chat={C2/Chat:+.6f} (exact {p_C2:+.6f}), b2={-p_C2/12.0:+.6f}"
            print(line)


# =============================================================================
# CHECK 3: Half-Normal Cumulants & Super-Extensive Nonzero-Mode Divergence vs Fixed-Q
# =============================================================================
def half_normal_cumulants(max_k: int = 8) -> np.ndarray:
    """Compute exact cumulants kappa_r(|Z|) for Z ~ N(0,1) via exact moments and recursion."""
    # Exact raw moments E[|Z|^r] = 2^{r/2} Gamma((r+1)/2) / sqrt(pi)
    mu = np.zeros(max_k + 1)
    mu[0] = 1.0
    for r in range(1, max_k + 1):
        mu[r] = (2.0 ** (0.5 * r)) * math.gamma(0.5 * (r + 1)) / math.sqrt(math.pi)
    kappa = np.zeros(max_k + 1)
    for n in range(1, max_k + 1):
        s = mu[n]
        for k in range(1, n):
            s -= math.comb(n - 1, k - 1) * kappa[k] * mu[n - k]
        kappa[n] = s
    return kappa


def check_3_superextensive_vs_fixedQ():
    header("CHECK 3: Super-Extensive Nonzero-Mode Cumulant Divergence vs Fixed-Q Convergence")
    kap = half_normal_cumulants(8)
    print("  Exact half-normal cumulants kappa_r(|Z|) for Z ~ N(0, 1):")
    for r in range(1, 9):
        print(f"    r={r}: kappa_{r}(|Z|) = {kap[r]:+.10f}")
    # Verify closed-form expressions for r=2, 3, 4
    assert abs(kap[2] - (1.0 - 2.0 / np.pi)) < 1e-14
    assert abs(kap[3] - np.sqrt(2.0 / np.pi) * (4.0 / np.pi - 1.0)) < 1e-14
    assert abs(kap[4] - (8.0 / np.pi - 24.0 / np.pi ** 2)) < 1e-14

    # Exact Skellam / Poisson instanton-gas ensemble:
    # P(n_+, n_-) = e^{-z} (z/2)^{n_+ + n_-} / (n_+! n_-!) with z = V4 * C * prod(m_f) = V4 * chi_t
    # Here Q = n_+ - n_-, N_0 = |Q|, N_tot = n_+ + n_- (total instantons + anti-instantons),
    # and N_pair = (N_tot - |Q|) / 2 are instanton-anti-instanton overlapping near-zero pairs!
    # The full resolvent is X_f = N_tot / m_f = N_0 / m_f + 2 * N_pair / m_f = N_0 / m_f + Xtilde_f!
    # Crucially, N_tot ~ Poisson(z) has exact cumulants kappa_r(N_tot) = z = V4 * C * prod(m_f) for ALL r >= 1,
    # so V4^{-1} kappa_Nf(X_1, ..., X_Nf) = C identically at every V4!
    # Meanwhile, Xtilde = (N_tot - |Q|) / m has exact cumulants computable from the exact Skellam distribution!
    C_true = 0.75
    m_val = 0.50

    def exact_cumulants_from_pmf(vals: np.ndarray, probs: np.ndarray, max_r: int):
        # Compute raw moments E[X^k] then exact cumulants via recursion (in shifted/centered form for stability)
        mean = np.sum(probs * vals)
        dv = vals - mean
        cm = np.array([np.sum(probs * (dv ** k)) for k in range(max_r + 1)])
        kc = np.zeros(max_r + 1)
        kc[1] = mean
        for n in range(2, max_r + 1):
            s = cm[n]
            for k in range(2, n):
                s -= math.comb(n - 1, k - 1) * kc[k] * cm[n - k]
            kc[n] = s
        return kc

    print("\n  Exact Skellam/Poisson verification of super-extensive divergence at theta=0:")
    print(f"  (Parameters: C={C_true}, m={m_val})")
    for Nf in [2, 3, 4, 5, 6]:
        chi_t = C_true * (m_val ** Nf)
        # Use large z = V4 * chi_t = 2e5 so asymptotic V4^{Nf/2 - 1} dominates cleanly even for Nf=5
        # (where kappa_5(|Z|) = -0.00444 is small); summing +-10*sqrt(z/2) takes < 2 ms!
        z = 2.0e5 if Nf >= 5 else 2.0e4
        V4 = z / chi_t
        mu_p = 0.5 * z
        k_min = max(0, int(mu_p - 12 * np.sqrt(mu_p)))
        k_max = int(mu_p + 12 * np.sqrt(mu_p))
        ks = np.arange(k_min, k_max + 1)
        from scipy.special import gammaln
        log_p = ks * np.log(mu_p) - mu_p - gammaln(ks + 1.0)
        p_single = np.exp(log_p)
        assert abs(np.sum(p_single) - 1.0) < 1e-7
        p_single /= np.sum(p_single)
        S_tail = np.cumsum(p_single[::-1])[::-1]
        S_next = np.append(S_tail[1:], 0.0)
        p_min = S_tail ** 2 - S_next ** 2
        assert abs(np.sum(p_min) - 1.0) < 1e-11
        xtilde_vals = (2.0 * ks) / m_val
        kc_xtilde = exact_cumulants_from_pmf(xtilde_vals, p_min, Nf)
        meas_div = kc_xtilde[Nf] / V4
        pred_div = ((-1) ** Nf) * kap[Nf] * (chi_t ** (0.5 * Nf)) / (m_val ** Nf) * (V4 ** (0.5 * Nf - 1.0))
        sub_div = ((-1) ** (Nf - 1)) * (0.5 * Nf * (Nf - 1)) * kap[Nf - 1] * (chi_t ** (0.5 * (Nf - 1))) / (m_val ** Nf) * (V4 ** (0.5 * Nf - 1.5))
        if Nf == 2:
            pred_nf2 = (2.0 - 2.0 / np.pi) * C_true
            rel_e = abs(meas_div - pred_nf2) / abs(pred_nf2)
            assert rel_e < 1e-2
            print(f"    Nf=2 (O(1) intensive): V4^-1 k2(Xtilde)={meas_div:+.6f}, pred (2-2/pi)C={pred_nf2:+.6f} (rel diff={rel_e:.3e})")
        elif Nf == 3:
            pred_nf3_full = pred_div + sub_div + C_true  # sub_div + C_true = (4 - 6/pi) C
            rel_e = abs(meas_div - pred_nf3_full) / abs(pred_nf3_full)
            assert rel_e < 2e-3, f"Nf=3 full asymptotic mismatch: {meas_div} vs {pred_nf3_full}"
            print(f"    Nf=3 (O(V4^0.5) DIVERGENT): V4^-1 k3(Xtilde)={meas_div:+.6f}, lead={pred_div:+.6f}, "
                  f"lead+sub={pred_nf3_full:+.6f} (rel diff={rel_e:.3e})")
        else:
            pred_full = pred_div + sub_div
            rel_e = abs(meas_div - pred_full) / abs(pred_full)
            assert rel_e < 2e-2, f"Super-extensive mismatch Nf={Nf}: {meas_div} vs {pred_full}"
            print(f"    Nf={Nf} (O(V4^{(Nf-2)/2:.1f}) DIVERGENT): V4^-1 k_{Nf}(Xtilde)={meas_div:+.6e}, "
                  f"lead={pred_div:+.6e}, lead+sub={pred_full:+.6e} (rel diff={rel_e:.3e})")

    # Fixed-Q exact verification: ln Z_Q(m_1..m_Nf) = const + ln I_|Q|(V4 * C * prod m_f)
    # Verify exact O(V4^{-2}) correction: V4^{-1} d^{Nf} ln Z_Q / (dm1..dmNf) = C + (-1)^{Nf+1} (4 Q^2 - 1)/(8 V4^2 C m^{2 Nf})
    print("\n  Exact fixed-Q verification of O(V4^{-2}) finite-volume convergence (O(V4^{-1}) vanishes identically):")
    for Nf in [3, 4]:
        for Q_fix in [0, 1, 2]:
            # Compute mixed partial derivative of ln I_Q(V4 * C * prod m_f) via exact chain rule in x = V4 * C * prod m_f!
            # Wait: let g(x) = ln I_Q(x). Notice x = V4 * C * prod_{f=1}^{Nf} m_f!
            # For any smooth g(x), differentiating w.r.t. m_1, ..., m_Nf gives:
            # d^{Nf} g(x) / (dm1..dmNf) = (x / prod m_f) * [sum_{k=1}^{Nf} S(Nf, k) x^{k-1} g^{(k)}(x)]?
            # Check! Let D_j = m_j d/dm_j. Since x = const * prod m_f, D_j g(x) = x g'(x) = theta_x g(x) for EVERY j!
            # So (prod m_f) * d^{Nf} g(x)/(dm1..dmNf) = (x d/dx)^{Nf} g(x)!!
            # Wait: CHECK THAT!!
            # (x d/dx)^1 g(x) = x g'(x).
            # (x d/dx)^2 g(x) = x g'(x) + x^2 g''(x).
            # (x d/dx)^3 g(x) = x g'(x) + 3 x^2 g''(x) + x^3 g'''(x).
            # (x d/dx)^4 g(x) = x g'(x) + 7 x^2 g''(x) + 6 x^3 g'''(x) + x^4 g^{(4)}(x).
            # Test on g(x) = ln(x): x g' = 1, (x d/dx)^2 ln(x) = 0, (x d/dx)^k ln(x) = 0 for all k >= 2!!
            # Test on g(x) = 1/x: (x d/dx)^k (x^{-1}) = (-1)^k x^{-1}!!
            # Therefore, for g(x) = x - (1/2) ln(2 pi x) - (4 Q^2 - 1)/(8 x) + O(x^{-2}):
            # (1 / (V4 prod m_f)) (x d/dx)^{Nf} g(x)
            # = C * [1 + (-1)^{Nf+1} (4 Q^2 - 1)/(8 x^2) + O(x^{-3})]
            # = C + (-1)^{Nf+1} (4 Q^2 - 1) / (8 V4^2 C m^{2 Nf}) + O(V4^{-3})!!
            # Verify directly by finite-difference evaluation of ln I_Q(V4 C prod m_f) at x = 80.0!
            x_val = 250.0
            V4_q = x_val / (C_true * (m_val ** Nf))
            m0 = np.full(Nf, m_val)
            from scipy.special import ive
            def g_of_m(mv):
                xv = V4_q * C_true * np.prod(mv)
                # Return ONLY the finite-volume correction [ln I_Q(x) - x] / V4 = ln(ive(Q, x)) / V4!
                # This eliminates subtracting C_true and gives 12 digits of precision!
                return np.log(ive(Q_fix, xv)) / V4_q
            h_q = 8e-3
            tot = 0.0
            for mask in range(1 << Nf):
                mv = m0.copy()
                sgn = 1.0
                for b in range(Nf):
                    if (mask >> b) & 1:
                        mv[b] += h_q
                    else:
                        mv[b] -= h_q
                        sgn *= -1.0
                tot += sgn * g_of_m(mv)
            delta_num = tot / ((2.0 * h_q) ** Nf)
            delta_pred = ((-1) ** (Nf + 1)) * (4 * Q_fix ** 2 - 1) / (8.0 * (V4_q ** 2) * C_true * (m_val ** (2 * Nf)))
            rel_e = abs(delta_num - delta_pred) / abs(delta_pred)
            assert rel_e < 4e-2, f"Fixed-Q O(V4^-2) mismatch Nf={Nf}, Q={Q_fix}: {delta_num} vs {delta_pred}"
            print(f"    Nf={Nf}, Q={Q_fix}, x={x_val:.0f}: C_Q - C = {delta_num:+.6e}, pred (-1)^(Nf+1)(4Q^2-1)/(8 V4^2 C m^2Nf) = {delta_pred:+.6e} (rel err={rel_e:.3e})")


# =============================================================================
# CHECK 4: Exact Roots-of-Unity Microscopic V4^{-1/Nf} Spectral Sum Rules
# =============================================================================
def check_4_microscopic_sum_rules():
    header("CHECK 4: Exact Roots-of-Unity Microscopic V4^{-1/Nf} Spectral Sum Rules")
    # For fixed Q, Z_Q(m_1..m_Nf) / Z_Q(0)' = (prod m_f)^{|Q|} * < prod_k prod_{f=1}^{Nf} (1 + m_f^2 / lam_k^2) >_{Q, m=0}
    # Set m_f^2 = omega^f * t with omega = exp(2 pi i / Nf):
    # prod_{f=1}^{Nf} (1 + omega^f t / lam_k^2) = 1 - (-t / lam_k^2)^{Nf} = 1 - (-1)^{Nf} t^{Nf} / lam_k^{2 Nf}!
    # Wait: check the sign!
    # prod_{f=1}^{Nf} (1 + omega^f u) = 1 - (-u)^{Nf}!
    # Check Nf=2: (1 - u)(1 + u) = 1 - u^2 = 1 - (-u)^2.
    # Check Nf=3: (1 + omega u)(1 + omega^2 u)(1 + u) = 1 + u^3 = 1 - (-u)^3.
    # Check Nf=4: (1 + i u)(1 - u)(1 - i u)(1 + u) = (1 + u^2)(1 - u^2) = 1 - u^4 = 1 - (-u)^4.
    # So choosing m_f = sqrt(t) * exp(i pi (2f + 1)/(2 Nf)) gives m_f^2 = t * exp(i pi (2f+1)/Nf),
    # for which prod_{f=1}^{Nf} (1 + m_f^2 / lam_k^2) = 1 + t^{Nf} / lam_k^{2 Nf} (ALL PLUS SIGN!),
    # AND (prod_{f=1}^{Nf} m_f)^2 = t^{Nf} * exp(i pi * (Nf + 1)) = (-1)^{Nf+1} t^{Nf}?
    # Even simpler: check BOTH prod (1 + m_f^2 / lam^2) and x^2 = V4^2 C^2 prod m_f^2!
    # With m_f^2 = t * exp(i pi (2f + 1)/Nf):
    #   sum_{f=0}^{Nf-1} (2f + 1) = Nf^2, so prod m_f^2 = t^{Nf} * exp(i pi Nf) = (-1)^{Nf} t^{Nf}.
    # Wait: if m_f^2 = t * exp(2 pi i f / Nf) (f=0..Nf-1):
    #   prod_{f=0}^{Nf-1} (1 + m_f^2 u) = 1 - (-u t)^{Nf} = 1 + (-1)^{Nf-1} (t u)^{Nf},
    #   AND prod_{f=0}^{Nf-1} m_f^2 = t^{Nf} * exp(i pi (Nf - 1)) = (-1)^{Nf-1} t^{Nf}!!
    # LOOK AT THAT SIGN MATCH: BOTH have the EXACT SAME SIGN (-1)^{Nf-1}!!
    # Let u_k = 1 / lam_k^2, S_p = sum_k u_k^p, and s = (-1)^{Nf-1} t^{Nf}!
    # LHS: < prod_k (1 + s / lam_k^{2 Nf}) >_{Q, m=0}
    #    = 1 + s <S_{Nf}> + (s^2 / 2) <S_{Nf}^2 - S_{2 Nf}> + O(s^3)!
    # RHS: I_{|Q|}(x) / [(x/2)^{|Q|} / |Q|!] = 1 + x^2 / (4(|Q|+1)) + x^4 / (32(|Q|+1)(|Q|+2)) + O(x^6),
    # where x^2 = V4^2 C^2 prod m_f^2 = V4^2 C^2 * s!!
    # Matching powers of s gives EXACTLY (for ALL Nf >= 2 and ALL Q in Z):
    #   (1) V4^{-2} <S_{Nf}>_{Q, m=0} = C^2 / (4(|Q|+1))
    #   (2) V4^{-4} <S_{Nf}^2 - S_{2 Nf}>_{Q, m=0} = C^4 / (16(|Q|+1)(|Q|+2))!
    C_val = 0.60
    V4 = 20.0
    for Nf in [2, 3, 4, 5]:
        # Verify the roots-of-unity polynomial identity numerically first
        lams = np.array([0.37, 0.71, 1.19, 1.83])
        t = 0.13
        m2 = t * np.exp(2j * np.pi * np.arange(Nf) / Nf)
        s = ((-1) ** (Nf - 1)) * (t ** Nf)
        prod_m2 = np.prod(m2)
        assert abs(prod_m2 - s) < 1e-14
        lhs_poly = np.prod([np.prod(1.0 + m2 / (lk ** 2)) for lk in lams])
        rhs_poly = np.prod(1.0 + s / (lams ** (2 * Nf)))
        assert abs(lhs_poly - rhs_poly) < 1e-14

        # Verify exact matching of order s and s^2 against Bessel generating function for Q = 0, 1, 2
        for Q in [0, 1, 2]:
            # Normalized Bessel generating function F_Q(s) = |Q|! (2/x)^|Q| I_|Q|(x) with x = V4 * C * sqrt(s)
            def F_Q(s_arg):
                if abs(s_arg) < 1e-30:
                    return 1.0
                x = V4 * C_val * np.sqrt(s_arg)
                return math.factorial(Q) * ((2.0 / x) ** Q) * bessel_i(Q, x)

            # Extract 1st and 2nd derivatives of F_Q(s) at s = 0 via Cauchy contour integral on circle |s| = r
            r_c = 1e-3
            n_pts = 64
            thetas = 2.0 * np.pi * np.arange(n_pts) / n_pts
            s_ring = r_c * np.exp(1j * thetas)
            F_ring = np.array([F_Q(sc) for sc in s_ring])
            c1 = np.real(np.mean(F_ring * np.exp(-1j * thetas)) / r_c)         # = <S_Nf>
            c2 = np.real(2.0 * np.mean(F_ring * np.exp(-2j * thetas)) / r_c**2) # = <S_Nf^2 - S_{2Nf}>

            pred1 = (C_val ** 2) / (4.0 * (Q + 1))
            pred2 = (C_val ** 4) / (16.0 * (Q + 1) * (Q + 2))
            err1 = abs(c1 / (V4 ** 2) - pred1) / pred1
            err2 = abs(c2 / (V4 ** 4) - pred2) / pred2
            assert err1 < 1e-10 and err2 < 1e-9
            # Also verify kappa_{Nf, Q}(S_1) / V4^2 = C^2 / (4(|Q|+1)) from mixed derivative d^{Nf} ln Z_Q / d(m1^2)..d(mNf^2)
            # including an O(V4) bulk background V4 * [f2 sum m_f^2 + f4a (sum m_f^2)^2] showing bulk vanishes as O(1/V4)!
            if Q == 0:
                V4_big = 5000.0
                f2_b, f4_b = 0.7, 0.2
                def lnZQ_m2(u_vec):
                    s1 = np.sum(u_vec)
                    bulk = V4_big * (f2_b * s1 + f4_b * (s1 ** 2))
                    x = V4_big * C_val * np.sqrt(np.prod(u_vec))
                    return bulk + np.log(bessel_i(0, x))
                h_u2 = (0.05 / (V4_big * C_val)) ** (2.0 / Nf)
                tot_k = 0.0
                for mask in range(1 << Nf):
                    uv = np.array([h_u2 if ((mask >> b) & 1) else 0.0 for b in range(Nf)])
                    sgn = 1.0 if ((Nf - bin(mask).count("1")) % 2 == 0) else -1.0
                    tot_k += sgn * lnZQ_m2(uv)
                kap_S1_over_V4sq = tot_k / ((h_u2 ** Nf) * (V4_big ** 2))
                err_kS1 = abs(kap_S1_over_V4sq - pred1) / pred1
                assert err_kS1 < 2e-3, f"kappa_Nf(S1) mismatch Nf={Nf}: {kap_S1_over_V4sq} vs {pred1}"
            if Q in (0, 1):
                extra_k = f", V4^-2 k_Nf(S1)={kap_S1_over_V4sq:.8f} (err={err_kS1:.2e})" if Q == 0 else ""
                print(f"  Nf={Nf}, Q={Q}: V4^-2 <S_Nf>={c1/V4**2:.8f} (pred {pred1:.8f}, err={err1:.2e}), "
                      f"V4^-4 <S_Nf^2 - S_2Nf>={c2/V4**4:.8f} (pred {pred2:.8f}, err={err2:.2e}){extra_k}")


# =============================================================================
# CHECK 5: Nf = 3 Degenerate-Mass Sub-Mass Concentration & C^4 Bulk Bound
# =============================================================================
def check_5_submass_concentration():
    header("CHECK 5: Nf = 3 Sub-Mass Concentration Theorem & Bulk Contamination (Nf >= 4)")
    # Bulk spectral density satisfying int_0^inf rho_bulk(lam)/lam^4 dlam = -2 f4b < inf:
    # Choose rho_bulk(lam) = A_b * lam^5 * exp(-lam / Lam_b)
    # Exact integrals:
    #   f2 = int_0^inf rho_bulk(lam)/lam^2 dlam = A_b * 3! * Lam_b^4 = 6 A_b Lam_b^4
    #   -2 f4b = int_0^inf rho_bulk(lam)/lam^4 dlam = A_b * 1! * Lam_b^2 = A_b Lam_b^2
    A_b = 0.40
    Lam_b = 1.20
    C_val = 0.50
    f2_exact = 6.0 * A_b * (Lam_b ** 4)
    f4b_exact = -0.5 * A_b * (Lam_b ** 2)

    def rho_bulk(lam):
        return A_b * (lam ** 5) * np.exp(-lam / Lam_b)

    # Case A: Smooth/Breit-Wigner scale-m peak: rho_peak_BW(lam; m) = (C m^3 / pi) / (lam^2 + m^2)
    # Wait: check Delta = 8 int m^2/(lam^2+m^2)^2 * [a m^3/(lam^2+m^2)] dlam:
    # int_0^inf dx / (1+x^2)^3 = 3 pi / 16, so to match Delta = 4 C m we set a = 8 C / (3 pi)
    # (so rho_peak = (8 C / 3 pi) * m^3 / (lam^2 + m^2)).
    # Then S_peak = 8 int lam^2/(lam^2+m^2)^2 * rho_peak dlam = 8 * (8 C / 3 pi) * m * int_0^inf x^2/(1+x^2)^3 dx
    # Since int_0^inf x^2/(1+x^2)^3 dx = pi / 16, S_peak = (4/3) C m != 0 (VIOLATES S(m) - S(0) = O(m^2)!)
    print("  Case A (RULED OUT): Smooth width-~m peak rho_peak = (8C/3pi) m^4/(lam^2+m^2) = (8C/3pi) m^2/((lam/m)^2+1):")
    for m in [1e-2, 3e-3, 1e-3]:
        rho_A = lambda l: rho_bulk(l) + (8.0 * C_val / (3.0 * np.pi)) * (m ** 4) / (l ** 2 + m ** 2)
        Delta_A, _ = quad(lambda l: 8.0 * (m ** 2) / ((l ** 2 + m ** 2) ** 2) * rho_A(l), 0.0, np.inf, limit=200)
        Sum_A, _ = quad(lambda l: 8.0 * (l ** 2) / ((l ** 2 + m ** 2) ** 2) * rho_A(l), 0.0, np.inf, limit=200)
        S_shift_over_m = (Sum_A - 8.0 * f2_exact) / m
        pred_violation = (4.0 / 3.0) * C_val
        print(f"    m={m:.1e}: Delta/m={Delta_A/m:.6f} (4C={4*C_val:.4f}), (S(m)-8f2)/m={S_shift_over_m:+.6f} (O(m) violation = {pred_violation:+.6f}!)")
    assert abs(S_shift_over_m - pred_violation) / pred_violation < 2e-2

    # Case B (ALLOWED): Sub-mass collapsing singular power-law peak
    # rho_peak_B(lam; m) = (C/2) m^3 * gamma(m) * lam^{-1 + gamma(m)} * exp(-lam / Lam_p) with gamma(m) = c_g * m^3
    # (Wait: for numerical quadrature stability with tiny gamma, substitute u = lam^gamma => lam = u^{1/gamma},
    #  dlam * gamma * lam^{-1+gamma} = du! Exact and machine-precision!)
    print("  Case B (ALLOWED): Sub-mass singular peak rho_peak = (C/2) m^3 gamma(m) lam^{-1+gamma(m)} exp(-lam/Lam_b), gamma=2 m^3:")
    c_g = 2.0
    for m in [1e-2, 3e-3, 1e-3]:
        gam = c_g * (m ** 3)
        # Bulk parts
        Delta_b, _ = quad(lambda l: 8.0 * (m ** 2) / ((l ** 2 + m ** 2) ** 2) * rho_bulk(l), 0.0, np.inf, limit=200)
        Sum_b, _ = quad(lambda l: 8.0 * (l ** 2) / ((l ** 2 + m ** 2) ** 2) * rho_bulk(l), 0.0, np.inf, limit=200)
        # Peak parts via u = lam^gam => lam = u^{1/gam} (integrand concentrated on u in [0, 1] since lam <= O(1))
        # Use change of variable y = ln(lam) => lam = e^y, dlam * gam * lam^{-1+gam} = gam * e^{gam y} dy,
        # or split at lam = 1: u = lam^gam on [0, 1] and direct lam on [1, inf).
        Delta_p1, _ = quad(lambda u: 8.0 * (m ** 2) / ((u ** (2.0 / gam) + m ** 2) ** 2) * (0.5 * C_val * m ** 3) * np.exp(-(u ** (1.0 / gam)) / Lam_b),
                           0.0, 1.0, points=[m ** gam], limit=200)
        Sum_p1, _ = quad(lambda u: 8.0 * (u ** (2.0 / gam)) / ((u ** (2.0 / gam) + m ** 2) ** 2) * (0.5 * C_val * m ** 3) * np.exp(-(u ** (1.0 / gam)) / Lam_b),
                         0.0, 1.0, points=[m ** gam], limit=200)
        Delta_B = Delta_b + Delta_p1
        Sum_B = Sum_b + Sum_p1
        # Check Theorem B predictions:
        # 1. Delta_B = 4 C m - 16 f4b m^2 + o(m^2)
        Delta_pred = 4.0 * C_val * m - 16.0 * f4b_exact * (m ** 2)
        # 2. (Sum_B - 8 f2) / m -> 0 (it is O(m^2)!)
        # 3. Sub-mass weight (1/m^3) int_0^{eta m} rho_+(lam; m) dlam -> C/2 for eta = 0.01!
        eta = 0.01
        w_sub_p, _ = quad(lambda u: (0.5 * C_val) * np.exp(-(u ** (1.0 / gam)) / Lam_b), 0.0, (eta * m) ** gam, limit=100)
        w_sub_b, _ = quad(lambda l: rho_bulk(l) / (m ** 3), 0.0, eta * m, limit=100)
        w_sub = w_sub_p + w_sub_b
        print(f"    m={m:.1e}: (Delta - 4Cm)/m^2={(Delta_B - 4*C_val*m)/m**2:+.6f} (pred -16f4b={-16*f4b_exact:+.6f}), "
              f"(S-8f2)/m={(Sum_B - 8*f2_exact)/m:+.3e}, m^-3 int_0^{{0.01m}} rho={w_sub:.6f} (C/2={0.5*C_val:.6f})")
    assert abs((Delta_B - 4.0 * C_val * m) / (m ** 2) - (-16.0 * f4b_exact)) / abs(16.0 * f4b_exact) < 5e-3
    assert abs((Sum_B - 8.0 * f2_exact) / m) < 2e-2
    assert abs(w_sub - 0.5 * C_val) / (0.5 * C_val) < 1e-4

    # Verify bulk contamination in Delta_pi_delta^{(12)}(m) for Nf = 3, 4, 5 from exact C^4 free energy
    print("  Exact Delta_pi_delta^{(12)}(m) = 4 C m^{Nf-2} - 16 f4b m^2 from W(M, M^dag):")
    f4a_val = 0.15
    for Nf in [3, 4, 5]:
        def W_c4(M):
            MdM = M.conj().T @ M
            t1 = np.real(np.trace(MdM))
            t2 = np.real(np.trace(MdM @ MdM))
            return f2_exact * t1 + C_val * np.real(np.linalg.det(M)) + f4a_val * (t1 ** 2) + f4b_exact * t2
        m_c = 0.05
        h_c = 1e-4
        tau1 = np.zeros((Nf, Nf)); tau1[0, 1] = tau1[1, 0] = 1.0
        M0 = m_c * np.eye(Nf)
        chi_pi = (W_c4(M0 + 1j * h_c * tau1) - 2 * W_c4(M0) + W_c4(M0 - 1j * h_c * tau1)) / (h_c ** 2)
        chi_de = (W_c4(M0 + h_c * tau1) - 2 * W_c4(M0) + W_c4(M0 - h_c * tau1)) / (h_c ** 2)
        Delta_num = chi_pi - chi_de
        Delta_pred = 4.0 * C_val * (m_c ** (Nf - 2)) - 16.0 * f4b_exact * (m_c ** 2)
        err_d = abs(Delta_num - Delta_pred) / abs(Delta_pred)
        assert err_d < 1e-6
        print(f"    Nf={Nf}, m={m_c}: Delta_num={Delta_num:.8f}, 4C m^(Nf-2) - 16 f4b m^2 = {Delta_pred:.8f} (err={err_d:.2e})")


# =============================================================================
# CHECK 6: Exact Closed-Form LPA FRG Delta_A, nu, theta_C, alpha_c & CFT Table
# =============================================================================
def check_6_cft_frg_exponents():
    header("CHECK 6: 3D FRG (Fejos-Hatsuda 2404.00554) & CFT Critical Scaling Exponents")

    # 6a. Numerically verify exact Hessian trace identities:
    # tr[H(I1^2) H(Idet)] = +2 Nf (Nf-1) Idet, tr[H(I2_tilde) H(Idet)] = -2 Nf (Nf-1) Idet
    rng = np.random.default_rng(42)
    for Nf in [2, 3, 4]:
        nvar = 2 * Nf * Nf
        v0 = rng.normal(size=nvar)
        def unpack(v):
            return (v[:Nf*Nf].reshape(Nf, Nf) + 1j * v[Nf*Nf:].reshape(Nf, Nf)) / np.sqrt(2.0)
        def f_I1sq(v):
            P = unpack(v); return float(np.real(np.trace(P.conj().T @ P)) ** 2)
        def f_I2t(v):
            P = unpack(v); M = P.conj().T @ P; return float(np.real(np.trace(M @ M)))
        def f_Idet(v):
            P = unpack(v); return float(2.0 * np.real(np.linalg.det(P)))
        def hess(f, v, eps=1e-4):
            H = np.zeros((nvar, nvar))
            f0 = f(v)
            for i in range(nvar):
                ei = np.zeros(nvar); ei[i] = eps
                H[i, i] = (f(v + ei) - 2 * f0 + f(v - ei)) / eps ** 2
                for j in range(i + 1, nvar):
                    ej = np.zeros(nvar); ej[j] = eps
                    H[i, j] = H[j, i] = (f(v + ei + ej) - f(v + ei - ej) - f(v - ei + ej) + f(v - ei - ej)) / (4 * eps ** 2)
            return H
        H1 = hess(f_I1sq, v0); H2 = hess(f_I2t, v0); Hd = hess(f_Idet, v0)
        id0 = f_Idet(v0)
        r1 = np.trace(H1 @ Hd) / id0
        r2 = np.trace(H2 @ Hd) / id0
        assert abs(r1 - 2 * Nf * (Nf - 1)) < 1e-3
        assert abs(r2 - (-2 * Nf * (Nf - 1))) < 1e-3
        assert abs(np.trace(Hd)) < 1e-4
        print(f"  Hessian trace check Nf={Nf}: tr(H(I1^2)H(Idet))/Idet = {r1:+.4f} (exact {+2*Nf*(Nf-1)}), "
              f"tr(H(I2t)H(Idet))/Idet = {r2:+.4f} (exact {-2*Nf*(Nf-1)}), harmonic tr(H(Idet))={np.trace(Hd):.1e}")

    # 6b. Exact Fejos-Hatsuda (2404.00554) Eqs. (245)-(252) fixed points Ctilde_1^{Nf} for Nf = 5, 6, 7, 8, 10, 20
    def solve_marginal(Nf, m2, g1, g2):
        d = 1.0 + m2
        A = np.zeros((3, 3)); b = np.zeros(3)
        A[0, 0] = g1 * Nf**2 * 3 * Nf * (Nf**2 + 7) + g2 * Nf * (Nf**2 - 1) * 3 * Nf
        A[0, 1] = g1 * Nf**2 * 2 * (Nf**2 - 1) + g2 * Nf * (Nf**2 - 1) * 4
        b[0] = (2 * g1**3 * Nf**3 * (Nf**2 + 13) + 6 * g1**2 * g2 * Nf**2 * (Nf**2 - 1)
                + 12 * g1 * g2**2 * Nf * (Nf**2 - 1) + 8 * g2**3 * (Nf**2 - 1)) / d
        A[1, 0] = g2 * 18 * Nf**2
        A[1, 1] = g1 * Nf * Nf * (Nf**2 + 19) + g2 * Nf * (5 * Nf**2 - 1)
        A[1, 2] = g1 * Nf * 3 * (Nf**2 - 4) + g2 * 15 * (Nf**2 - 4)
        b[1] = (72 * Nf**2 * g1**2 * g2 + 6 * g1 * g2**2 * Nf * (2 * Nf**2 + 3) + g2**3 * (24 * Nf**2 - 90)) / d
        A[2, 1] = 12 * Nf * g2
        A[2, 2] = 3 * (5 * Nf * g1 + (2 * Nf**2 - 17) * g2)
        b[2] = (54 * g1 * g2**2 * Nf + g2**3 * (4 * Nf**2 - 54)) / d
        return np.linalg.solve(A, b)

    def beta_rel(Nf, x):
        m2, g1, g2 = x
        lam1, lam2, g3 = solve_marginal(Nf, m2, g1, g2)
        d = 1.0 + m2
        bm2 = -2 * m2 - 2 * (g1 * Nf * (Nf**2 + 1) + g2 * (Nf**2 - 1)) / (3 * np.pi**2 * Nf * d**2)
        bg1 = (-g1
               + 4 * (g1**2 * Nf**2 * (Nf**2 + 4) + 2 * g1 * g2 * Nf * (Nf**2 - 1) + 2 * g2**2 * (Nf**2 - 1)) / (3 * np.pi**2 * Nf**2 * d**3)
               - (3 * lam1 * Nf * (Nf**2 + 2) + 2 * lam2 * (Nf**2 - 1)) / (3 * np.pi**2 * Nf * d**2))
        bg2 = (-g2
               + 8 * (3 * g1 * g2 * Nf + g2**2 * (Nf**2 - 3)) / (3 * np.pi**2 * Nf * d**3)
               - (3 * g3 * (Nf**2 - 4) + lam2 * Nf * (Nf**2 + 4)) / (3 * np.pi**2 * Nf * d**2))
        return np.array([bm2, bg1, bg2])

    print("\n  IR-stable anomaly-free FRG fixed points Ctilde_1^{Nf} (2404.00554, LPA Delta_Phi = 0.5):")
    print("  %3s %10s %10s %11s | %7s %8s %8s %8s %8s %7s" % (
        "Nf", "m2*", "g1*", "g2*", "nu", "Delta_A", "omega_A", "theta_C", "nu*th_C", "alpha_c"))
    guesses = [
        (5,  [-0.36068, 0.19128, -0.12675]),
        (6,  [-0.34848, 0.12934, -0.069536]),
        (7,  [-0.34236, 0.09336, -0.04140]),
        (8,  [-0.33922, 0.07067, -0.02644]),
        (10, [-0.33641, 0.044669, -0.012667]),
        (20, [-0.33393, 0.011010, -0.0014253]),
    ]
    for Nf, x0 in guesses:
        sol = root(lambda x: beta_rel(Nf, x), x0, tol=1e-13)
        assert sol.success
        x = sol.x
        eps = 1e-7
        J = np.zeros((3, 3))
        for j in range(3):
            dx = np.zeros(3); dx[j] = eps
            J[:, j] = (beta_rel(Nf, x + dx) - beta_rel(Nf, x - dx)) / (2 * eps)
        eigs = np.sort(np.real(np.linalg.eigvals(J)))
        assert eigs[0] < 0 and eigs[1] > 0 and eigs[2] > 0  # Exactly 1 relevant direction!
        nu = -1.0 / eigs[0]
        m2, g1, g2 = x
        Delta_A = 0.5 * Nf + 2 * Nf * (Nf - 1) / (3 * np.pi**2 * (1 + m2)**3) * (g1 - (Nf + 1) / Nf * g2)
        omega_A = Delta_A - 3.0
        theta_C = 2.5 * Nf - Delta_A
        alpha_c = Delta_A / 2.5
        assert omega_A > 0 and theta_C > 0 and alpha_c < Nf
        print("  %3d %10.5f %10.6f %11.7f | %7.4f %8.4f %+8.4f %+8.4f %8.4f %7.4f" % (
            Nf, m2, g1, g2, nu, Delta_A, omega_A, theta_C, nu * theta_C, alpha_c))

    # 6c. Summary of U(1)_A-broken candidate CFTs (Chen-Cherman-Pisarski 2603.09977 & Kousvos-Stergiou 2209.02837)
    print("\n  Candidate U(1)_A-broken 3D CFTs (theta_C = Nf(3 - Delta_Phi) - 3, alpha_c = 3/(3 - Delta_Phi)):")
    cfts = [
        ("SU(3)_0 conformal manifold (2603.09977)", 3, 0.64, 0.02, 1.76),
        ("SU(4)_0 conformal manifold (2603.09977)", 4, 0.67, 0.02, 1.64),
        ("SU(5)_0 conformal manifold (2603.09977)", 5, 0.69, 0.02, 1.56),
        ("U(3)xU(3) bootstrap kink (2209.02837)",   3, 0.62, 0.01, None),
    ]
    for label, Nf, dphi, ddphi, dE in cfts:
        th_C = Nf * (3.0 - dphi) - 3.0
        dth_C = Nf * ddphi
        ac = 3.0 / (3.0 - dphi)
        dac = 3.0 * ddphi / ((3.0 - dphi) ** 2)
        if dE is not None:
            nu_c = 1.0 / (3.0 - dE)
            print(f"    {label}: Delta_Phi={dphi:.2f}+/-{ddphi:.2f}, theta_C={th_C:.2f}+/-{dth_C:.2f}, "
                  f"alpha_c={ac:.3f}+/-{dac:.3f}, nu_central={nu_c:.2f}, (nu*theta_C)_central={nu_c*th_C:.2f}")
        else:
            print(f"    {label}: Delta_Phi={dphi:.2f}+/-{ddphi:.2f}, theta_C={th_C:.2f}+/-{dth_C:.2f}, "
                  f"alpha_c={ac:.3f}+/-{dac:.3f}")


# =============================================================================
# CHECK 7: Exact Nf = 3 Cubic Landau RG-Invariant Ratio C(Tc^+) m_q^c / f2(Tc^+) = 3/2
# =============================================================================
def check_7_landau_ratio():
    header("CHECK 7: Exact Nf = 3 Cubic Landau First-Order Ratio C(Tc^+) m_q^c / f2(Tc^+) = 3/2")
    rng = np.random.default_rng(7199)
    # Test across 5 random parameter sets (c_A, lam1, lam2, kappa) with lam = 3 lam1 + lam2 > 0
    for trial in range(5):
        c_A = rng.uniform(0.3, 3.0)
        lam1 = rng.uniform(0.2, 2.0)
        lam2 = rng.uniform(0.1, 1.5)
        kappa = rng.uniform(0.5, 4.0)
        lam = 3.0 * lam1 + lam2

        # Coexistence r_c: minimize V(phi) = 3*(r/2 phi^2 - 2 c_A / 9 phi^3 + lam/4 phi^4)
        # Analytic coexistence: phi_0 = 4 c_A / (9 lam), r_c = 8 c_A^2 / (81 lam)
        r_c = 8.0 * (c_A ** 2) / (81.0 * lam)
        phi_0 = 4.0 * c_A / (9.0 * lam)
        # Verify numerical coexistence V(phi_0) == 0 and V'(phi_0) == 0
        V_hom = lambda ph, r, m: 3.0 * (0.5 * r * ph**2 - (2.0 * c_A / 9.0) * ph**3 + 0.25 * lam * ph**4 - 2.0 * kappa * m * ph)
        assert abs(V_hom(phi_0, r_c, 0.0)) < 1e-14

        # Critical endpoint (r_cep, m_q^c, phi_cep): V' = V'' = V''' = 0
        phi_cep = 2.0 * c_A / (9.0 * lam)
        r_cep = 3.0 * lam * (phi_cep ** 2)
        m_q_c = lam * (phi_cep ** 3) / (2.0 * kappa)

        # Compute f_+(r_c; m1, m2, m3) by exact Newton root-finding on grad V(phi) = 0 near phi = 0
        def f_plus(mvec):
            def grad(phi):
                s2 = np.sum(phi ** 2)
                g = r_c * phi + lam1 * s2 * phi + lam2 * (phi ** 3) - 2.0 * kappa * mvec
                g[0] -= (2.0 * c_A / 3.0) * phi[1] * phi[2]
                g[1] -= (2.0 * c_A / 3.0) * phi[0] * phi[2]
                g[2] -= (2.0 * c_A / 3.0) * phi[0] * phi[1]
                return g
            sol = root(grad, 2.0 * kappa * mvec / r_c, tol=1e-13)
            assert sol.success and np.linalg.norm(grad(sol.x)) < 1e-12
            phi = sol.x
            s2 = np.sum(phi ** 2)
            s4 = np.sum(phi ** 4)
            return (0.5 * r_c * s2 - (2.0 * c_A / 3.0) * np.prod(phi)
                    + 0.25 * lam1 * (s2 ** 2) + 0.25 * lam2 * s4
                    - 2.0 * kappa * np.dot(mvec, phi))

        # Extract f2 = -(1/2) d^2 f_+ / dm1^2|_0 and C = -d^3 f_+ / (dm1 dm2 dm3)|_0
        h = 1e-2 * m_q_c
        f0 = f_plus(np.zeros(3))
        f2_raw = lambda hs: -(f_plus(np.array([hs, 0.0, 0.0])) - 2 * f0 + f_plus(np.array([-hs, 0.0, 0.0]))) / (2.0 * hs**2)
        f2_num = (4.0 * f2_raw(0.5 * h) - f2_raw(h)) / 3.0
        # 3rd mixed derivative with Richardson extrapolation
        def C_raw(hs):
            tot = 0.0
            for mask in range(8):
                mv = np.array([hs if ((mask >> b) & 1) else -hs for b in range(3)])
                sgn = 1.0 if (bin(mask).count("1") % 2 == 1) else -1.0
                tot -= sgn * f_plus(mv)
            return tot / (8.0 * hs**3)
        C_num = (4.0 * C_raw(0.5 * h) - C_raw(h)) / 3.0

        ratio = C_num * m_q_c / f2_num
        f2_exact = 2.0 * (kappa ** 2) / r_c
        C_exact = 16.0 * c_A * (kappa ** 3) / (3.0 * r_c ** 3)
        assert abs(ratio - 1.5) < 1e-6, f"Landau ratio failed: {ratio}"
        assert abs(C_num - C_exact) / C_exact < 1e-5
        print(f"  Trial {trial+1} (c_A={c_A:.2f}, lam={lam:.2f}, kap={kappa:.2f}): "
              f"f2={f2_num:.4f}, C={C_num:.4e}, m_q^c={m_q_c:.4e} => C*m_q^c/f2 = {ratio:.10f} (exact 1.5)")


# =============================================================================
# CHECK 8: 2-Loop MS-bar QCD RG Running of C_R(T; mu) & (2+1)-Flavor Lattice Benchmark
# =============================================================================
def check_8_rg_and_lattice_benchmark():
    header("CHECK 8: MS-bar 2-Loop QCD RG Running of C_R(T; mu) & Lattice Benchmark")

    def run_2loop(Nf: int, mu_start: float, alpha_start: float, mu_target: float):
        """
        Integrate 2-loop MS-bar QCD RG equations:
          d alpha_s / d ln mu = -2 beta_0 (alpha_s^2 / 4pi) - 2 beta_1 (alpha_s^3 / (4pi)^2)
          d ln m / d ln mu    = -gamma_0 (alpha_s / 4pi) - gamma_1 (alpha_s / 4pi)^2
        Returns (alpha_s(mu_target), m(mu_target)/m(mu_start)).
        """
        b0 = 11.0 - (2.0 / 3.0) * Nf
        b1 = 102.0 - (38.0 / 3.0) * Nf
        g0 = 8.0
        g1 = 404.0 / 3.0 - (40.0 / 9.0) * Nf

        def rhs(t, y):
            a_s = y[0]
            x = a_s / (4.0 * np.pi)
            da = -2.0 * (b0 * x + b1 * x**2) * a_s
            dlnm = -(g0 * x + g1 * x**2)
            return [da, dlnm]

        sol = solve_ivp(rhs, [np.log(mu_start), np.log(mu_target)], [alpha_start, 0.0],
                        rtol=1e-12, atol=1e-14)
        assert sol.success
        return sol.y[0, -1], np.exp(sol.y[1, -1])

    # Starting point from Petreczky-Schadler-Sharma (1606.03145): alpha_s(1.5 GeV) = 0.336 (Nf=3)
    alpha_2GeV_nf3, m_ratio_15_to_2 = run_2loop(3, 1.5, 0.336, 2.0)
    print(f"  2-loop Nf=3 MS-bar running from alpha_s(1.5 GeV)=0.336 => alpha_s(2.0 GeV) = {alpha_2GeV_nf3:.5f}")

    # Scale conversion factor C_R(mu_2) / C_R(mu_1) = [m_R(mu_1) / m_R(mu_2)]^{Nf}
    # Compare mu_1 = 2.0 GeV vs mu_2 = 1.0 GeV and mu_2 = 0.628 GeV (2*pi*100 MeV) for Nf = 3, 4, 5, 6
    print("  Scale conversion factor C_R(T; mu_target) / C_R(T; 2.0 GeV) = [m(2 GeV)/m(mu_target)]^{Nf}:")
    for Nf in [3, 4, 5, 6]:
        a_1, mr_1 = run_2loop(Nf, 2.0, alpha_2GeV_nf3, 1.0)
        a_3, mr_3 = run_2loop(Nf, 2.0, alpha_2GeV_nf3, 3.0)
        C_rat_1 = mr_1 ** (-Nf)
        C_rat_3 = mr_3 ** (-Nf)
        # 1-loop analytic exponent: -12 Nf / (33 - 2 Nf)
        exp_1l = -12.0 * Nf / (33.0 - 2.0 * Nf)
        print(f"    Nf={Nf} (1-loop exp {exp_1l:.4f}): alpha_s(1 GeV)={a_1:.4f}, C(1 GeV)/C(2 GeV)={C_rat_1:.4f}; "
              f"alpha_s(3 GeV)={a_3:.4f}, C(3 GeV)/C(2 GeV)={C_rat_3:.4f}")

    # Quantitative (2+1)-flavor finite-mass lattice QCD benchmark from Petreczky-Schadler-Sharma (1606.03145)
    # m_s(2 GeV) = 93.6 MeV, m_l = m_s / 20 = 4.68 MeV => m_l^2 * m_s = 2.05008e-6 GeV^3
    # Data points from 1606.03145/data_to_arxiv/cont_fermion.dat (T=165, 200 MeV) and cont_all (T=300 MeV):
    m_s = 93.6e-3   # GeV, MS-bar(2 GeV)
    m_l = m_s / 20.0
    m_prod = (m_l ** 2) * m_s  # GeV^3
    print(f"\n  Finite-mass (2+1)-flavor lattice benchmark (1606.03145, MS-bar mu=2 GeV, m_s=93.6 MeV, m_l=m_s/20):")
    bench = [
        (0.165, 72.1284e-3, 5.3338e-3, "cont_fermion.dat"),
        (0.200, 49.7691e-3, 4.1854e-3, "cont_fermion.dat"),
        (0.300, 25.5440e-3, 2.7337e-3, "cont_all"),
    ]
    for T, chi14, err14, src in bench:
        chi_t = chi14 ** 4
        ratio_GeV = chi_t / m_prod         # GeV (dimension 4 - 3 = 1)
        ratio_over_T = ratio_GeV / T       # dimensionless C_eff / T
        # Propagate error: d(chi_t)/chi_t = 4 * err14 / chi14
        rel_err = 4.0 * err14 / chi14
        print(f"    T={T*1e3:5.1f} MeV ({src}): chi_t^(1/4)={chi14*1e3:.2f}+/-{err14*1e3:.2f} MeV => "
              f"chi_t/(m_l^2 m_s) = {ratio_GeV*1e3:7.1f} MeV, [chi_t/(m_l^2 m_s)]/T = {ratio_over_T:6.2f} +/- {ratio_over_T*rel_err:.2f}")


def main():
    t0 = time.time()
    check_1_gw_identities()
    check_2_nonanalytic_ratios()
    check_3_superextensive_vs_fixedQ()
    check_4_microscopic_sum_rules()
    check_5_submass_concentration()
    check_6_cft_frg_exponents()
    check_7_landau_ratio()
    check_8_rg_and_lattice_benchmark()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 8 VERIFICATION SUITES PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
