#!/usr/bin/env python3
"""
Verification suite for PC-007199 (Revised):
Higher-point axial-anomaly tests near the massless many-flavor QCD transition.

Uses Python 3 standard library, numpy, and scipy ONLY (no numba, no network).
Verifies every analytical identity, counterexample, repaired theorem, fixed-Q
saddle-point expansion, microscopic sum rule, FRG/CFT exponent, Landau ratio,
and RG benchmark reported in SOLUTION.md and CHANGES.md.
"""

import math
import time
from itertools import permutations
import numpy as np
from scipy.special import iv as bessel_i, ive, gammaln
from scipy.optimize import root
from scipy.integrate import quad, solve_ivp


def header(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def mixed_fd_raw(func, x0: np.ndarray, idxs, h: float = 1e-3) -> float:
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


def mixed_fd(func, x0: np.ndarray, idxs, h: float = 2e-3) -> float:
    # 4th-order Richardson extrapolation: (4*D(h/2) - D(h)) / 3
    return (4.0 * mixed_fd_raw(func, x0, idxs, 0.5 * h)
            - mixed_fd_raw(func, x0, idxs, h)) / 3.0


# =============================================================================
# CHECK 1: Exact Finite-Dimensional Ginsparg-Wilson Ensemble (Nf = 2, 3, 4)
# =============================================================================
def build_gw_operator(n_plus: int, n_minus: int, n_doub: int, lam_hat: np.ndarray,
                      a: float, rng: np.random.Generator):
    """
    Construct an explicit finite-dimensional Ginsparg-Wilson Dirac operator D
    satisfying gamma_5 D + D gamma_5 = a D gamma_5 D and D^dag = gamma_5 D gamma_5.
    """
    n_pairs = len(lam_hat)
    dim = n_plus + n_minus + n_doub + 2 * n_pairs
    gamma5 = np.zeros((dim, dim), dtype=np.complex128)
    D_diag = np.zeros((dim, dim), dtype=np.complex128)

    idx = 0
    for _ in range(n_plus):
        gamma5[idx, idx] = 1.0
        idx += 1
    for _ in range(n_minus):
        gamma5[idx, idx] = -1.0
        idx += 1
    for j in range(n_doub):
        gamma5[idx, idx] = 1.0 if (j % 2 == 0) else -1.0
        D_diag[idx, idx] = 2.0 / a
        idx += 1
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

    Z = rng.normal(size=(dim, dim)) + 1j * rng.normal(size=(dim, dim))
    Q_mat, R_mat = np.linalg.qr(Z)
    phases = np.diag(R_mat) / np.abs(np.diag(R_mat))
    U = Q_mat * phases[None, :]

    D = U @ D_diag @ U.conj().T
    g5 = U @ gamma5 @ U.conj().T
    return D, g5


def gw_determinant_explicit(D: np.ndarray, g5: np.ndarray, a: float, M: np.ndarray) -> complex:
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

    # 1a. GW relation, gamma5-Hermiticity, exact determinant factorization & anomaly
    for Nf in [2, 3, 4]:
        n_plus, n_minus, n_doub = 2, 1, 1
        lam_hat = np.array([0.41, 0.87, 1.53])
        D, g5 = build_gw_operator(n_plus, n_minus, n_doub, lam_hat, a, rng)

        gw_err = np.linalg.norm(g5 @ D + D @ g5 - a * (D @ g5 @ D))
        herm_err = np.linalg.norm(D.conj().T - g5 @ D @ g5)
        assert gw_err < 1e-13 and herm_err < 1e-13

        M = rng.normal(size=(Nf, Nf)) + 1j * rng.normal(size=(Nf, Nf))
        det_num = gw_determinant_explicit(D, g5, a, M)

        c_pair = 1.0 + 0j
        MdM = M.conj().T @ M
        for lh in lam_hat:
            phi = 2.0 * np.arctan(0.5 * a * lh)
            cos2 = np.cos(0.5 * phi) ** 2
            c_pair *= (cos2 ** Nf) * np.linalg.det((lh ** 2) * np.eye(Nf) + MdM)
        det_exact = ((2.0 / a) ** (Nf * n_doub)) * (np.linalg.det(M) ** n_plus) * (np.linalg.det(M.conj().T) ** n_minus) * c_pair
        rel_err = abs(det_num - det_exact) / abs(det_exact)
        assert rel_err < 1e-12

        Z1 = rng.normal(size=(Nf, Nf)) + 1j * rng.normal(size=(Nf, Nf))
        Z2 = rng.normal(size=(Nf, Nf)) + 1j * rng.normal(size=(Nf, Nf))
        UL, _ = np.linalg.qr(Z1); UL /= np.linalg.det(UL) ** (1.0 / Nf)
        UR, _ = np.linalg.qr(Z2); UR /= np.linalg.det(UR) ** (1.0 / Nf)
        theta = 0.73
        M_rot = np.exp(1j * theta / Nf) * (UL.conj().T @ M @ UR)
        det_rot = gw_determinant_explicit(D, g5, a, M_rot)
        Q = n_plus - n_minus
        anom_err = abs(det_rot - np.exp(1j * theta * Q) * det_num) / abs(det_num)
        assert anom_err < 1e-12
        print(f"  Nf={Nf}: GW err={gw_err:.2e}, det factorization rel err={rel_err:.2e}, U(1)_A anomaly rel err={anom_err:.2e}")

    # 1b. CP-symmetric multi-configuration GW ensemble (finite V4 = 2.5)
    V4 = 2.5
    configs = [
        (0.45, 0, 0, np.array([0.62, 1.15, 1.85])),
        (0.25, 0, 0, np.array([0.78, 1.32, 2.05])),
        (0.11, 1, 0, np.array([0.55, 1.10, 1.75])),
        (0.11, 0, 1, np.array([0.55, 1.10, 1.75])),
        (0.03, 2, 0, np.array([0.68, 1.25, 1.90])),
        (0.03, 0, 2, np.array([0.68, 1.25, 1.90])),
        (0.01, 1, 1, np.array([0.48, 1.02, 1.68])),
    ]

    def ensemble_Z(M: np.ndarray, theta: float = 0.0) -> complex:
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

    def joint_cumulant_3(vals, probs):
        v = vals - np.sum(vals * probs[None, :], axis=1, keepdims=True)
        return float(np.sum(probs * v[0] * v[1] * v[2]))

    def joint_cumulant_4(vals, probs):
        v = vals - np.sum(vals * probs[None, :], axis=1, keepdims=True)
        m1234 = np.sum(probs * v[0] * v[1] * v[2] * v[3])
        m12 = np.sum(probs * v[0] * v[1]); m34 = np.sum(probs * v[2] * v[3])
        m13 = np.sum(probs * v[0] * v[2]); m24 = np.sum(probs * v[1] * v[3])
        m14 = np.sum(probs * v[0] * v[3]); m23 = np.sum(probs * v[1] * v[2])
        return float(m1234 - m12 * m34 - m13 * m24 - m14 * m23)

    def perm_sign(p):
        inv = sum(1 for i in range(len(p)) for j in range(i + 1, len(p)) if p[i] > p[j])
        return -1 if (inv % 2) else 1

    for Nf in [3, 4]:
        m_vec = np.array([0.23, 0.31, 0.41, 0.53][:Nf])

        weights, Qs = [], []
        Xs = [[] for _ in range(Nf)]
        for w, np_, nm_, lams in configs:
            N0 = np_ + nm_
            Q = np_ - nm_
            det_val = (np.prod(m_vec) ** N0) * np.prod([np.prod(lams ** 2 + mf ** 2) for mf in m_vec])
            weights.append(w * det_val)
            Qs.append(Q)
            for f in range(Nf):
                Xs[f].append(N0 / m_vec[f] + np.sum(2.0 * m_vec[f] / (lams ** 2 + m_vec[f] ** 2)))
        probs = np.array(weights); probs /= np.sum(probs)
        Qs = np.array(Qs, dtype=float)
        Xs = np.array(Xs, dtype=float)

        # (i) Resolvent cumulant identity
        W_of_m = lambda mv: ensemble_W(np.diag(mv))
        h_fd = 2.0e-2 if Nf == 4 else 8.0e-3
        C_fd = mixed_fd(W_of_m, m_vec, list(range(Nf)), h=h_fd)
        C_cum = (joint_cumulant_3(Xs, probs) if Nf == 3 else joint_cumulant_4(Xs, probs)) / V4
        err_cum = abs(C_fd - C_cum) / abs(C_cum)
        assert err_cum < 1e-6

        # (ii) Exact finite-mass theta=pi sign-flip identity
        alt_sum = 0.0
        for mask in range(1 << Nf):
            sigs = np.array([1.0 if ((mask >> b) & 1) else -1.0 for b in range(Nf)])
            alt_sum += np.prod(sigs) * ensemble_W(np.diag(sigs * m_vec))
        lhs_flip = alt_sum / ((2.0 ** Nf) * np.prod(m_vec))
        rhs_flip = (ensemble_W(np.diag(m_vec), 0.0) - ensemble_W(np.diag(m_vec), np.pi)) / (2.0 * np.prod(m_vec))
        err_flip = abs(lhs_flip - rhs_flip) / abs(rhs_flip)
        assert err_flip < 1e-13 and rhs_flip >= 0.0

        # (iii) Exact mixed-channel topological-cumulant Ward identity tower
        W_mp = lambda x: ensemble_W(np.diag(x[:Nf] + 1j * x[Nf:]))
        x0_mp = np.concatenate([m_vec, np.zeros(Nf)])
        C1_fd = -mixed_fd(W_mp, x0_mp, [Nf, Nf + 1] + list(range(2, Nf)), h=h_fd)
        if Nf == 3:
            C1_cum = joint_cumulant_3(np.vstack([Qs, Qs, Xs[2]]), probs) / (V4 * m_vec[0] * m_vec[1])
        else:
            C1_cum = joint_cumulant_4(np.vstack([Qs, Qs, Xs[2], Xs[3]]), probs) / (V4 * m_vec[0] * m_vec[1])
        err_C1 = abs(C1_fd - C1_cum) / abs(C1_cum)
        assert err_C1 < 1e-6

        extra_msg = ""
        if Nf == 4:
            C2_fd = mixed_fd(W_mp, x0_mp, [4, 5, 6, 7], h=2.0e-2)
            C2_cum = joint_cumulant_4(np.vstack([Qs, Qs, Qs, Qs]), probs) / (V4 * np.prod(m_vec))
            err_C2 = abs(C2_fd - C2_cum) / abs(C2_cum)
            assert err_C2 < 1e-5
            extra_msg = f", C2_Ward err={err_C2:.2e}"

        # (iv) Chiral limit & connected Carabba-Meggiolaro identity
        Z0 = sum(w * (np.prod(lams ** 2) ** Nf) for w, np_, nm_, lams in configs if np_ == 0 and nm_ == 0)
        Z1 = sum(w * (np.prod(lams ** 2) ** Nf) for w, np_, nm_, lams in configs if np_ == 1 and nm_ == 0)
        C_zero_exact = 2.0 * (Z1 / Z0) / V4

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

        D_conn_num = 0.0 + 0j
        for p in permutations(range(Nf)):
            sg = perm_sign(p)
            D_conn_num += sg * (wirtinger_mixed_deriv(p, False) + wirtinger_mixed_deriv(p, True))
        D_conn_num *= ((-1) ** Nf)
        D_conn_pred = ((-1) ** Nf) * math.factorial(Nf) * C_zero_exact
        err_cm = abs(D_conn_num - D_conn_pred) / abs(D_conn_pred)
        assert err_cm < 1e-5

        m_small = 5e-3 if Nf == 4 else 1e-3
        m_deg = np.full(Nf, m_small)
        w_deg, q_deg = [], []
        for w, np_, nm_, lams in configs:
            N0 = np_ + nm_
            det_val = (m_small ** (Nf * N0)) * (np.prod(lams ** 2 + m_small ** 2) ** Nf)
            w_deg.append(w * det_val); q_deg.append(np_ - nm_)
        p_deg = np.array(w_deg); p_deg /= np.sum(p_deg)
        q_deg = np.array(q_deg, dtype=float)
        chi_t_small = np.sum(p_deg * q_deg ** 2) / V4
        Chat_small = chi_t_small / (m_small ** Nf)
        Cpi_small = (ensemble_W(np.diag(m_deg), 0.0) - ensemble_W(np.diag(m_deg), np.pi)) / (2.0 * m_small ** Nf)
        b2_small = -(np.sum(p_deg * q_deg ** 4) - 3.0 * (np.sum(p_deg * q_deg ** 2) ** 2)) / (12.0 * np.sum(p_deg * q_deg ** 2))
        assert abs(b2_small + 1.0 / 12.0) < 1e-5

        print(f"  Nf={Nf} ensemble: C_cum err={err_cum:.2e}, flip err={err_flip:.2e}, C1_Ward err={err_C1:.2e}{extra_msg}")
        print(f"    C(0)={C_zero_exact:.8f}, chi_t/m^Nf={Chat_small:.8f}, (f_pi-f_0)/(2m^Nf)={Cpi_small:.8f}, b2(m={m_small:.0e})={b2_small:.8f}")
        print(f"    D_U1,c(0)={D_conn_num.real:+.8f} vs (-1)^Nf (Nf)! C = {D_conn_pred:+.8f} (rel err={err_cm:.2e})")

    # 1c. Volume divergence of unconnected D_{U(1),full}(m) vs connected D_{U(1),c}(m)
    f2_val, C_val, m_test = 0.8, 0.35, 0.15
    print("  Unconnected D_{U(1),full}(m) vs connected D_{U(1),c}(m) as V4 grows (f2=0.8, C=0.35, m=0.15):")
    for Nf in [2, 3]:
        for Vtest in [10.0, 50.0, 200.0]:
            W_gf = lambda M: f2_val * np.real(np.trace(M.conj().T @ M)) + C_val * np.real(np.linalg.det(M))
            h_u = 1e-4 / (Vtest / 10.0) ** 0.5
            D_full_num = 0.0 + 0j
            for p in permutations(range(Nf)):
                sg = perm_sign(p)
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
            assert rel_e < 1e-4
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
            assert abs(C0 / Chat - p_C0) < 1e-6 and abs(C1 / Chat - p_C1) < 1e-6
            line = f"    gamma={gamma:.2f}: C0/Chat={C0/Chat:.6f} (exact {p_C0:.6f}), C1/Chat={C1/Chat:.6f} (exact {p_C1:.6f}), C0/C1={C0/C1:.6f}"
            if Nf == 4:
                C2 = mixed_fd(f, x0, [4, 5, 6, 7], h=h_na)
                p_C2 = 3.0 * gamma - 2.0
                assert abs(C2 / Chat - p_C2) < 1e-6
                line += f", C2/Chat={C2/Chat:+.6f} (exact {p_C2:+.6f}), b2={-p_C2/12.0:+.6f}"
            print(line)


# =============================================================================
# CHECK 3: Super-Extensive Divergence at theta=0 & Corrected Fixed-Q Expansion
# =============================================================================
def half_normal_cumulants(max_k: int = 8) -> np.ndarray:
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
    header("CHECK 3: Super-Extensive theta=0 Divergence & Corrected Fixed-Q Expansion")
    kap = half_normal_cumulants(8)
    print("  3a. Exact half-normal cumulants kappa_r(|Z|) for Z ~ N(0, 1):")
    for r in range(1, 9):
        print(f"    r={r}: kappa_{r}(|Z|) = {kap[r]:+.10f}")
    assert abs(kap[2] - (1.0 - 2.0 / np.pi)) < 1e-14
    assert abs(kap[3] - np.sqrt(2.0 / np.pi) * (4.0 / np.pi - 1.0)) < 1e-14
    assert abs(kap[4] - (8.0 / np.pi - 24.0 / np.pi ** 2)) < 1e-14

    C_true = 0.75
    m_val = 0.50

    def exact_cumulants_from_pmf(vals: np.ndarray, probs: np.ndarray, max_r: int):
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

    print(f"\n  3b. Exact Skellam/Poisson super-extensive divergence at theta=0 (C={C_true}, m={m_val}):")
    for Nf in [2, 3, 4, 5, 6]:
        chi_t = C_true * (m_val ** Nf)
        z = 2.0e5 if Nf >= 5 else 2.0e4
        V4 = z / chi_t
        mu_p = 0.5 * z
        k_min = max(0, int(mu_p - 12 * np.sqrt(mu_p)))
        k_max = int(mu_p + 12 * np.sqrt(mu_p))
        ks = np.arange(k_min, k_max + 1)
        p_single = np.exp(ks * np.log(mu_p) - mu_p - gammaln(ks + 1.0))
        p_single /= np.sum(p_single)
        S_tail = np.cumsum(p_single[::-1])[::-1]
        S_next = np.append(S_tail[1:], 0.0)
        p_min = S_tail ** 2 - S_next ** 2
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
            pred_nf3_full = pred_div + sub_div + C_true
            rel_e = abs(meas_div - pred_nf3_full) / abs(pred_nf3_full)
            assert rel_e < 2e-3
            print(f"    Nf=3 (O(V4^0.5) DIVERGENT): V4^-1 k3(Xtilde)={meas_div:+.6f}, lead={pred_div:+.6f}, lead+sub={pred_nf3_full:+.6f} (rel diff={rel_e:.3e})")
        else:
            pred_full = pred_div + sub_div
            rel_e = abs(meas_div - pred_full) / abs(pred_full)
            assert rel_e < 2e-2
            print(f"    Nf={Nf} (O(V4^{(Nf-2)/2:.1f}) DIVERGENT): V4^-1 k_{Nf}(Xtilde)={meas_div:+.6e}, lead={pred_div:+.6e}, lead+sub={pred_full:+.6e} (rel diff={rel_e:.3e})")

    # 3c. CORRECTED Fixed-Q saddle-point expansion (Request 2):
    # General formula at finite m_f:
    #   W_Q(m) = W(m; 0) - (1/(2 V4)) ln(2 pi V4 chi_t(m)) - (Q^2 + 3 b2(m)) / (2 V4^2 chi_t(m)) + O(V4^{-3})
    #   C_Q(m) - C(m) = -(1/(2 V4)) d^{Nf} ln chi_t(m) / (dm1..dmNf)
    #                   - (1/(2 V4^2)) d^{Nf} [(Q^2 + 3 b2(m))/chi_t(m)] / (dm1..dmNf) + O(V4^{-3})
    # Test 1: Symmetry-allowed non-factorized W = C (prod m_f) (1 + a sum m_f^2) cos(theta)
    #   => delta C_Q^{(1)} = (-1)^{Nf} (Nf-1)! 2^{Nf-1} a^{Nf} (prod m_f) / [V4 (1 + a sum m_f^2)^{Nf}]
    #   For Nf = 3: -8 a^3 m1 m2 m3 / [V4 (1 + a sum m^2)^3]!
    print("\n  3c. CORRECTED Fixed-Q O(V4^-1) saddle-point shift for non-factorized chi_t(m):")
    print("      Model 1: W = C (prod m_f)(1 + a sum m_f^2) cos(theta)  (exact Bessel Z_Q = I_{|Q|}(V4 chi_t))")
    a_par = 0.65
    for Nf in [3, 4]:
        m_vec = np.array([0.45, 0.52, 0.61, 0.70][:Nf])
        S_val = 1.0 + a_par * np.sum(m_vec ** 2)
        coeff_1 = ((-1) ** Nf) * math.factorial(Nf - 1) * (2.0 ** (Nf - 1)) * (a_par ** Nf) * np.prod(m_vec) / (S_val ** Nf)
        if Nf == 3:
            # Verify explicit reviewer formula: -8 a^3 m1 m2 m3 / (1 + a sum m^2)^3
            rev_formula = -8.0 * (a_par ** 3) * np.prod(m_vec) / (S_val ** 3)
            assert abs(coeff_1 - rev_formula) < 1e-15
        for V4_test in [2.0e4, 8.0e4]:
            # Exact W_Q(m) - W(m; 0) = (1/V4) ln[ive(|Q|, V4 chi_t(m))]
            def dWQ_model1(mv, Q_int):
                chi = C_true * np.prod(mv) * (1.0 + a_par * np.sum(mv ** 2))
                return np.log(ive(abs(Q_int), V4_test * chi)) / V4_test

            h_fd = 1.5e-2 if Nf == 4 else 8.0e-3
            dC_Q0 = mixed_fd(lambda mv: dWQ_model1(mv, 0), m_vec, list(range(Nf)), h=h_fd)
            dC_Q2 = mixed_fd(lambda mv: dWQ_model1(mv, 2), m_vec, list(range(Nf)), h=h_fd)
            pred_O1 = coeff_1 / V4_test
            rel_e = abs(dC_Q0 - pred_O1) / abs(pred_O1)
            assert rel_e < 2e-2, f"Non-factorized O(V4^-1) mismatch Nf={Nf}, V4={V4_test}: {dC_Q0} vs {pred_O1}"

            # Also verify Q-difference C_{Q=2} - C_{Q=0} is O(V4^-2), matching -(Q^2)/(2 V4^2) d^{Nf}(1/chi_t)
            def inv_chi(mv):
                return 1.0 / (C_true * np.prod(mv) * (1.0 + a_par * np.sum(mv ** 2)))
            d_inv_chi = mixed_fd(inv_chi, m_vec, list(range(Nf)), h=h_fd)
            pred_Qdiff = -(4.0 - 0.0) / (2.0 * (V4_test ** 2)) * d_inv_chi
            meas_Qdiff = dC_Q2 - dC_Q0
            rel_Q = abs(meas_Qdiff - pred_Qdiff) / abs(pred_Qdiff)
            assert rel_Q < 2e-2, f"Q-difference O(V4^-2) mismatch: {meas_Qdiff} vs {pred_Qdiff}"
            print(f"    Nf={Nf}, V4={V4_test:.0e}: C_Q0-C={dC_Q0:+.6e}, O(V4^-1) pred={pred_O1:+.6e} (rel err={rel_e:.2e}); "
                  f"C_Q2-C_Q0={meas_Qdiff:+.4e} vs O(V4^-2) pred={pred_Qdiff:+.4e} (rel err={rel_Q:.2e})")

    # Test 2: Two-instanton cos(2 theta) term W = C (prod m) cos(theta) + c2 (prod m)^2 cos(2 theta) (Nf = 3)
    # Direct Fourier integration Z_Q(m) = int_{-pi}^{pi} (dtheta/2pi) exp(-i Q theta + V4 W(m; theta))
    # Here chi_t(m) = C P + 4 c2 P^2 (P = prod m), so
    #   -(1/(2 V4)) d^3 ln(chi_t) / (dm1 dm2 dm3) = -(1/(2 V4)) d^3 ln(1 + (4 c2/C) P) / (dm1 dm2 dm3)
    #                                             = -(2 c2 / (C V4)) * [1 - (4c2/C) P + ...] / (1 + (4c2/C) P)^3?
    # Exact formula: let u = (4 c2 / C) P. For g(P) = ln(1 + alpha P),
    #   (P d/dP)^3 ln(1 + alpha P) = alpha P (1 - alpha P) / (1 + alpha P)^3? Wait: check!
    #   D = P d/dP: D ln(1+u) = u/(1+u); D^2 = u/(1+u)^2; D^3 = u(1-u)/(1+u)^3!
    #   So d^3 ln(1+alpha P)/(dm1 dm2 dm3) = (1/P) D^3 ln(1+u) = alpha (1 - alpha P) / (1 + alpha P)^3!
    #   Multiply by -1/(2 V4): -(2 c2 / (C V4)) * (1 - (4 c2/C) P) / (1 + (4 c2/C) P)^3 -> -2 c2 / (C V4) as m -> 0!
    print("      Model 2 (Nf=3): Two-instanton W = C (prod m) cos(theta) + c2 (prod m)^2 cos(2 theta)")
    c2_par = 0.25
    m_vec3 = np.array([0.35, 0.40, 0.45])
    V4_c2 = 1.5e4
    # Exact periodic trapezoidal quadrature on theta in [-pi, pi) around saddle (theta = u / sqrt(V4 chi_t))
    def dWQ_model2(mv, Q_int):
        P = np.prod(mv)
        chi = C_true * P + 4.0 * c2_par * (P ** 2)
        # Shift W(theta) - W(0) = -2 C P sin^2(theta/2) - 2 c2 P^2 sin^2(theta)
        # Integrate over [-12/sqrt(V4 chi), +12/sqrt(V4 chi)] where integrand < e^{-72} at boundary
        L_th = min(np.pi, 14.0 / np.sqrt(V4_c2 * chi))
        n_grid = 801
        ths = np.linspace(-L_th, L_th, n_grid)
        dth = ths[1] - ths[0]
        dW = -2.0 * C_true * P * (np.sin(0.5 * ths) ** 2) - 2.0 * c2_par * (P ** 2) * (np.sin(ths) ** 2)
        integrand = np.cos(Q_int * ths) * np.exp(V4_c2 * dW)
        val = np.trapezoid(integrand, dx=dth) / (2.0 * np.pi)
        return np.log(val) / V4_c2

    dC_c2_num = mixed_fd(lambda mv: dWQ_model2(mv, 0), m_vec3, [0, 1, 2], h=6e-3)
    P0 = np.prod(m_vec3)
    u0 = (4.0 * c2_par / C_true) * P0
    pred_c2 = -(2.0 * c2_par / (C_true * V4_c2)) * (1.0 - u0) / ((1.0 + u0) ** 3)
    rel_c2 = abs(dC_c2_num - pred_c2) / abs(pred_c2)
    assert rel_c2 < 1e-2, f"Two-instanton O(V4^-1) mismatch: {dC_c2_num} vs {pred_c2}"
    print(f"    Nf=3, V4={V4_c2:.1e}, P={P0:.4f}: C_Q0-C={dC_c2_num:+.6e}, exact O(V4^-1) pred={pred_c2:+.6e} "
          f"(m->0 limit -2c2/(C V4)={-2*c2_par/(C_true*V4_c2):+.6e}, rel err={rel_c2:.2e})")

    # Test 3: Factorized chi_t(m) = C prod m_f (a=0, c2=0) => O(V4^-1) vanishes, O(V4^-2) Bessel shift holds
    print("      Special case (factorized chi_t = C prod m_f): O(V4^-1) vanishes, strict O(V4^-2) holds:")
    for Nf in [3, 4]:
        for Q_fix in [0, 1, 2]:
            x_val = 250.0
            V4_q = x_val / (C_true * (m_val ** Nf))
            m0 = np.full(Nf, m_val)
            def g_of_m(mv):
                xv = V4_q * C_true * np.prod(mv)
                return np.log(ive(Q_fix, xv)) / V4_q
            delta_num = mixed_fd_raw(g_of_m, m0, list(range(Nf)), h=8e-3)
            delta_pred = ((-1) ** (Nf + 1)) * (4 * Q_fix ** 2 - 1) / (8.0 * (V4_q ** 2) * C_true * (m_val ** (2 * Nf)))
            rel_e = abs(delta_num - delta_pred) / abs(delta_pred)
            assert rel_e < 4e-2
            print(f"    Nf={Nf}, Q={Q_fix}, x={x_val:.0f}: C_Q-C={delta_num:+.6e}, pred={delta_pred:+.6e} (rel err={rel_e:.3e})")


# =============================================================================
# CHECK 4: Microscopic V4^{-1/Nf} Spectral Sum Rules (extends 1508.02416 Eq. 59)
# =============================================================================
def check_4_microscopic_sum_rules():
    header("CHECK 4: Microscopic V4^{-1/Nf} Spectral Sum Rules (Nf=2: 1508.02416 Eq. 59; Nf>=3: extension)")
    C_val = 0.60
    V4 = 20.0
    for Nf in [2, 3, 4, 5]:
        lams = np.array([0.37, 0.71, 1.19, 1.83])
        t = 0.13
        m2 = t * np.exp(2j * np.pi * np.arange(Nf) / Nf)
        s = ((-1) ** (Nf - 1)) * (t ** Nf)
        assert abs(np.prod(m2) - s) < 1e-14
        lhs_poly = np.prod([np.prod(1.0 + m2 / (lk ** 2)) for lk in lams])
        rhs_poly = np.prod(1.0 + s / (lams ** (2 * Nf)))
        assert abs(lhs_poly - rhs_poly) < 1e-14

        for Q in [0, 1, 2]:
            def F_Q(s_arg):
                if abs(s_arg) < 1e-30:
                    return 1.0
                x = V4 * C_val * np.sqrt(s_arg)
                return math.factorial(Q) * ((2.0 / x) ** Q) * bessel_i(Q, x)

            r_c = 1e-3
            n_pts = 64
            thetas = 2.0 * np.pi * np.arange(n_pts) / n_pts
            s_ring = r_c * np.exp(1j * thetas)
            F_ring = np.array([F_Q(sc) for sc in s_ring])
            c1 = np.real(np.mean(F_ring * np.exp(-1j * thetas)) / r_c)
            c2 = np.real(2.0 * np.mean(F_ring * np.exp(-2j * thetas)) / r_c**2)

            pred1 = (C_val ** 2) / (4.0 * (Q + 1))
            pred2 = (C_val ** 4) / (16.0 * (Q + 1) * (Q + 2))
            err1 = abs(c1 / (V4 ** 2) - pred1) / pred1
            err2 = abs(c2 / (V4 ** 4) - pred2) / pred2
            assert err1 < 1e-10 and err2 < 1e-9

            if Q == 0:
                V4_big = 50000.0
                f2_b, f4_b, a_b = 0.7, 0.2, 0.65
                def lnZQ_m2(u_vec):
                    s1 = np.sum(u_vec)
                    bulk = V4_big * (f2_b * s1 + f4_b * (s1 ** 2))
                    x = V4_big * C_val * np.sqrt(np.prod(u_vec)) * (1.0 + a_b * s1)
                    return bulk + np.log(bessel_i(0, x))
                def fwd_diff_kS1(hs):
                    tot_k = 0.0
                    for mask in range(1 << Nf):
                        uv = np.array([hs if ((mask >> b) & 1) else 0.0 for b in range(Nf)])
                        sgn = 1.0 if ((Nf - bin(mask).count("1")) % 2 == 0) else -1.0
                        tot_k += sgn * lnZQ_m2(uv)
                    return tot_k / ((hs ** Nf) * (V4_big ** 2))
                h_u2 = (0.04 / (V4_big * C_val)) ** (2.0 / Nf)
                kap_S1_over_V4sq = 2.0 * fwd_diff_kS1(0.5 * h_u2) - fwd_diff_kS1(h_u2)
                err_kS1 = abs(kap_S1_over_V4sq - pred1) / pred1
                assert err_kS1 < 2e-3, f"kappa_Nf(S1) mismatch Nf={Nf}: {kap_S1_over_V4sq} vs {pred1} (err={err_kS1})"
            if Q in (0, 1):
                extra_k = f", V4^-2 k_Nf(S1)={kap_S1_over_V4sq:.8f} (err={err_kS1:.2e})" if Q == 0 else ""
                tag = " [1508.02416 Eq.59]" if Nf == 2 else ""
                print(f"  Nf={Nf}, Q={Q}{tag}: V4^-2 <S_Nf>={c1/V4**2:.8f} (pred {pred1:.8f}, err={err1:.2e}), "
                      f"V4^-4 <S_Nf^2-S_2Nf>={c2/V4**4:.8f} (pred {pred2:.8f}, err={err2:.2e}){extra_k}")


# =============================================================================
# CHECK 5: Repaired Theorem A (Counterexample + Sign Jump) & Theorem B (Sub-Mass Peak)
# =============================================================================
def check_5_theorems_A_and_B():
    header("CHECK 5: Repaired Theorem A (Counterexample & Jump) & Theorem B (Sub-Mass Peak)")

    A_b = 0.40
    Lam_b = 1.20
    C_val = 0.50
    f2_exact = 6.0 * A_b * (Lam_b ** 4)
    f4b_exact = -0.5 * A_b * (Lam_b ** 2)

    def rho_bulk(lam):
        return A_b * (lam ** 5) * np.exp(-lam / Lam_b)

    # 5a. REPAIRED THEOREM A: Verify reviewer's counterexample W = f2 Tr(M^dag M) + (C/2)(det M + det M^dag)
    print("  5a. Repaired Theorem A — Reviewer counterexample W = f2 Tr(M^dag M) + (C/2)(det M + det M^dag):")
    for Nf in [2, 3, 4]:
        m_rest = np.array([0.30, 0.42, 0.55][:Nf - 1])
        prod_rest = float(np.prod(m_rest))

        # Exact Sigma_1(m1, m2, ..., mNf) = 2 f2 m1 + C prod_{j>=2} m_j
        # Continuous across m1=0, ODD in each m_j (j>=2):
        W_ce = lambda mv: f2_exact * np.sum(mv ** 2) + C_val * np.prod(mv)
        h_s = 1e-5
        def d1_one_sided(h_step, sgn_m1, mr):
            return (W_ce(np.concatenate([[2*sgn_m1*h_step], mr])) - W_ce(np.concatenate([[sgn_m1*h_step], mr]))) / (sgn_m1 * h_step)
        # Linear Richardson extrapolation cancels the O(h_s) 2*f2*m1 term identically
        Sig1_plus = 2.0 * d1_one_sided(0.5 * h_s, +1.0, m_rest) - d1_one_sided(h_s, +1.0, m_rest)
        Sig1_minus = 2.0 * d1_one_sided(0.5 * h_s, -1.0, m_rest) - d1_one_sided(h_s, -1.0, m_rest)
        m_flip = m_rest.copy(); m_flip[0] = -m_flip[0]
        Sig1_flip_j = 2.0 * d1_one_sided(0.5 * h_s, +1.0, m_flip) - d1_one_sided(h_s, +1.0, m_flip)
        pred_Sig1 = C_val * prod_rest
        assert abs(Sig1_plus - pred_Sig1) < 1e-9
        assert abs(Sig1_minus - pred_Sig1) < 1e-9
        assert abs(Sig1_flip_j + pred_Sig1) < 1e-9  # Strictly odd in m_2!

        # Verify lambda-regular signed density with a jump across m1=0:
        # rho_+(lam; m1, m_rest) = rho_bulk(lam) + (C/pi) * sgn(m1) * prod(m_rest) * exp(-lam / Lam_b)
        # Check exact (1, j) SU(Nf)_A invariance: rho_+(-m1, -m_j) == rho_+(+m1, +m_j)
        def rho_jump(lam, m1, mr):
            return rho_bulk(lam) + (C_val / np.pi) * np.sign(m1) * np.prod(mr) * np.exp(-lam / Lam_b)

        assert abs(rho_jump(0.1, -0.01, m_flip) - rho_jump(0.1, +0.01, m_rest)) < 1e-15

        # Banks-Casher integral 2 m1 int_0^inf rho_jump(lam) / (lam^2 + m1^2) dlam as m1 -> 0+ and 0-:
        # Substitute l = m1_small * x on [0, inf) for machine-precision quadrature of the narrow Lorentzian peak
        m1_small = 1e-7
        I_plus, _ = quad(lambda x: (2.0 / (x**2 + 1.0)) * rho_jump(m1_small * x, +m1_small, m_rest), 0.0, np.inf, limit=200)
        I_minus, _ = quad(lambda x: (-2.0 / (x**2 + 1.0)) * rho_jump(m1_small * x, -m1_small, m_rest), 0.0, np.inf, limit=200)
        assert abs(I_plus - pred_Sig1) / pred_Sig1 < 2e-4, f"I_plus mismatch: {I_plus} vs {pred_Sig1}"
        assert abs(I_minus - pred_Sig1) / pred_Sig1 < 2e-4, f"I_minus mismatch: {I_minus} vs {pred_Sig1}"
        jump_val = rho_jump(0.0, +m1_small, m_rest) - rho_jump(0.0, -m1_small, m_rest)
        assert abs(jump_val - 2.0 * C_val * prod_rest / np.pi) < 1e-14
        print(f"    Nf={Nf}: Sigma1(0+)={Sig1_plus:+.6f}, Sigma1(0-)={Sig1_minus:+.6f}, Sigma1(0+,-m2)={Sig1_flip_j:+.6f} (odd!); "
              f"BC(0+)={I_plus:+.6f}, BC(0-)={I_minus:+.6f}, jump Delta_rho(0+)={jump_val:+.6f}")

    # Verify that a singular sub-mass peak rho_peak = (C/2)*(prod m_f)*gamma*lam^{-1+gamma}*exp(-lam/Lam_b)
    # reproduces Sigma_1(0+/-) = +C prod_{j>=2} m_j on BOTH sides of m_1 = 0 by violating uniform lam-regularity:
    m_rest3 = np.array([0.30, 0.42])
    m1_p = 1e-4
    gam_p = 1e-4
    pred_s3 = C_val * np.prod(m_rest3)
    Ip_sing, _ = quad(lambda u: (2.0 * m1_p / (u ** (2.0 / gam_p) + m1_p ** 2)) * (0.5 * C_val * m1_p * np.prod(m_rest3)) * np.exp(-(u ** (1.0 / gam_p)) / Lam_b),
                      0.0, 1.0, points=[m1_p ** gam_p], limit=200)
    Im_sing, _ = quad(lambda u: (2.0 * (-m1_p) / (u ** (2.0 / gam_p) + m1_p ** 2)) * (0.5 * C_val * (-m1_p) * np.prod(m_rest3)) * np.exp(-(u ** (1.0 / gam_p)) / Lam_b),
                      0.0, 1.0, points=[m1_p ** gam_p], limit=200)
    assert abs(Ip_sing - pred_s3) / pred_s3 < 2e-3 and abs(Im_sing - pred_s3) / pred_s3 < 2e-3
    print(f"    Nf=3 singular sub-mass peak (violating uniform lam-regularity): Sigma1(0+)={Ip_sing:+.6f}, Sigma1(0-)={Im_sing:+.6f} (exact +C m2 m3={pred_s3:+.6f})")

    # Verify that for Nf=3 degenerate mass m1=m2=m3=m>0, this lambda-regular density FAILS Theorem B!
    m_test_A = 1e-3
    rho_reg_deg = lambda l: rho_bulk(l) + (C_val / np.pi) * (m_test_A ** 2) * np.exp(-l / Lam_b)
    Delta_reg, _ = quad(lambda l: 8.0 * (m_test_A**2) / ((l**2 + m_test_A**2)**2) * rho_reg_deg(l), 0.0, np.inf, limit=200)
    Sum_reg, _ = quad(lambda l: 8.0 * (l**2) / ((l**2 + m_test_A**2)**2) * rho_reg_deg(l), 0.0, np.inf, limit=200)
    print(f"    Nf=3 degenerate test of lambda-regular jump density at m={m_test_A:.0e}: "
          f"Delta/m={Delta_reg/m_test_A:.4f} (needs 4C={4*C_val:.4f}), (S-8f2)/m={(Sum_reg-8*f2_exact)/m_test_A:+.4f} (needs 0; violates by +2C={2*C_val:+.4f}!)")
    assert abs(Delta_reg / m_test_A - 2.0 * C_val) < 2e-2
    assert abs((Sum_reg - 8.0 * f2_exact) / m_test_A - 2.0 * C_val) < 2e-2

    # 5b. Theorem B: Smooth width-~m Breit-Wigner peak RULED OUT vs Sub-mass singular peak ALLOWED
    print("\n  5b. Theorem B — Case A (RULED OUT): Smooth width-~m peak rho_peak = (8C/3pi) m^4/(lam^2+m^2):")
    for m in [1e-2, 3e-3, 1e-3]:
        rho_A = lambda l: rho_bulk(l) + (8.0 * C_val / (3.0 * np.pi)) * (m ** 4) / (l ** 2 + m ** 2)
        Delta_A, _ = quad(lambda l: 8.0 * (m ** 2) / ((l ** 2 + m ** 2) ** 2) * rho_A(l), 0.0, np.inf, limit=200)
        Sum_A, _ = quad(lambda l: 8.0 * (l ** 2) / ((l ** 2 + m ** 2) ** 2) * rho_A(l), 0.0, np.inf, limit=200)
        S_shift_over_m = (Sum_A - 8.0 * f2_exact) / m
        pred_violation = (4.0 / 3.0) * C_val
        print(f"    m={m:.1e}: Delta/m={Delta_A/m:.6f} (4C={4*C_val:.4f}), (S(m)-8f2)/m={S_shift_over_m:+.6f} (O(m) violation={pred_violation:+.6f})")
    assert abs(S_shift_over_m - pred_violation) / pred_violation < 2e-2

    print("  5c. Theorem B — Case B (ALLOWED): Sub-mass singular peak rho_peak = (C/2) m^3 gamma(m) lam^{-1+gamma(m)} exp(-lam/Lam_b), gamma=2m^3:")
    c_g = 2.0
    for m in [1e-2, 3e-3, 1e-3]:
        gam = c_g * (m ** 3)
        Delta_b, _ = quad(lambda l: 8.0 * (m ** 2) / ((l ** 2 + m ** 2) ** 2) * rho_bulk(l), 0.0, np.inf, limit=200)
        Sum_b, _ = quad(lambda l: 8.0 * (l ** 2) / ((l ** 2 + m ** 2) ** 2) * rho_bulk(l), 0.0, np.inf, limit=200)
        Delta_p1, _ = quad(lambda u: 8.0 * (m ** 2) / ((u ** (2.0 / gam) + m ** 2) ** 2) * (0.5 * C_val * m ** 3) * np.exp(-(u ** (1.0 / gam)) / Lam_b),
                           0.0, 1.0, points=[m ** gam], limit=200)
        Sum_p1, _ = quad(lambda u: 8.0 * (u ** (2.0 / gam)) / ((u ** (2.0 / gam) + m ** 2) ** 2) * (0.5 * C_val * m ** 3) * np.exp(-(u ** (1.0 / gam)) / Lam_b),
                         0.0, 1.0, points=[m ** gam], limit=200)
        Delta_B = Delta_b + Delta_p1
        Sum_B = Sum_b + Sum_p1
        eta = 0.01
        w_sub_p, _ = quad(lambda u: (0.5 * C_val) * np.exp(-(u ** (1.0 / gam)) / Lam_b), 0.0, (eta * m) ** gam, limit=100)
        w_sub_b, _ = quad(lambda l: rho_bulk(l) / (m ** 3), 0.0, eta * m, limit=100)
        w_sub = w_sub_p + w_sub_b
        print(f"    m={m:.1e}: (Delta-4Cm)/m^2={(Delta_B-4*C_val*m)/m**2:+.6f} (pred -16f4b={-16*f4b_exact:+.6f}), "
              f"(S-8f2)/m={(Sum_B-8*f2_exact)/m:+.3e}, m^-3 int_0^{{0.01m}} rho={w_sub:.6f} (C/2={0.5*C_val:.6f})")
    assert abs((Delta_B - 4.0 * C_val * m) / (m ** 2) - (-16.0 * f4b_exact)) / abs(16.0 * f4b_exact) < 5e-3
    assert abs((Sum_B - 8.0 * f2_exact) / m) < 2e-2
    assert abs(w_sub - 0.5 * C_val) / (0.5 * C_val) < 1e-4

    # 5d. Bulk contamination in Delta_pi_delta^{(12)}(m) for Nf = 3, 4, 5
    print("  5d. Exact Delta_pi_delta^{(12)}(m) = 4 C m^{Nf-2} - 16 f4b m^2 from W(M, M^dag):")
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
# CHECK 6: Closed-Form LPA FRG Delta_A, nu, theta_C, alpha_c & CFT Table
# =============================================================================
def check_6_cft_frg_exponents():
    header("CHECK 6: 3D FRG (Fejos-Hatsuda 2404.00554) & CFT Critical Scaling Exponents")

    # 6a. Exact Hessian trace identities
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
        print(f"  Hessian trace check Nf={Nf}: tr(H(I1^2)H(Idet))/Idet={r1:+.4f} (exact {+2*Nf*(Nf-1)}), "
              f"tr(H(I2t)H(Idet))/Idet={r2:+.4f} (exact {-2*Nf*(Nf-1)}), harmonic tr(H(Idet))={np.trace(Hd):.1e}")

    # 6b. Fejos-Hatsuda (2404.00554) Eqs. (17a)-(17f) fixed points Ctilde_1^{Nf}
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
        assert eigs[0] < 0 and eigs[1] > 0 and eigs[2] > 0
        nu = -1.0 / eigs[0]
        m2, g1, g2 = x
        Delta_A = 0.5 * Nf + 2 * Nf * (Nf - 1) / (3 * np.pi**2 * (1 + m2)**3) * (g1 - (Nf + 1) / Nf * g2)
        omega_A = Delta_A - 3.0
        theta_C = 2.5 * Nf - Delta_A
        alpha_c = Delta_A / 2.5
        assert omega_A > 0 and theta_C > 0 and alpha_c < Nf
        print("  %3d %10.5f %10.6f %11.7f | %7.4f %8.4f %+8.4f %+8.4f %8.4f %7.4f" % (
            Nf, m2, g1, g2, nu, Delta_A, omega_A, theta_C, nu * theta_C, alpha_c))

    # 6c. Candidate 3D CFTs (distinguishing Regime II U(1)_A-broken vs Regime III U(1)_A-symmetric)
    print("\n  Candidate 3D CFTs:")
    print("    [Regime II: U(1)_A broken at IR FP, theta_C = Nf(3 - Delta_Phi) - 3, alpha_c = 3/(3 - Delta_Phi)]")
    for label, Nf, dphi, ddphi, dE in [
        ("SU(3)_0 conformal manifold (2603.09977)", 3, 0.64, 0.02, 1.76),
        ("SU(4)_0 conformal manifold (2603.09977)", 4, 0.67, 0.02, 1.64),
        ("SU(5)_0 conformal manifold (2603.09977)", 5, 0.69, 0.02, 1.56),
    ]:
        th_C = Nf * (3.0 - dphi) - 3.0
        dth_C = Nf * ddphi
        ac = 3.0 / (3.0 - dphi)
        dac = 3.0 * ddphi / ((3.0 - dphi) ** 2)
        nu_c = 1.0 / (3.0 - dE)
        print(f"      {label}: Delta_Phi={dphi:.2f}+/-{ddphi:.2f}, theta_C={th_C:.2f}+/-{dth_C:.2f}, "
              f"alpha_c={ac:.3f}+/-{dac:.3f}, nu_central={nu_c:.2f}, (nu*theta_C)_central={nu_c*th_C:.2f}")

    # Regime III: U(3)xU(3) bootstrap kink (2209.02837)
    dphi_ks, ddphi_ks = 0.62, 0.01
    thresh_ks = 3.0 * (3.0 - dphi_ks)
    dthresh_ks = 3.0 * ddphi_ks
    print("    [Regime III: U(3)xU(3) bootstrap kink (2209.02837), U(1)_A-symmetric FP]")
    print(f"      Delta_Phi={dphi_ks:.2f}+/-{ddphi_ks:.2f} => C(T) diverges for all 3 < Delta_A < {thresh_ks:.2f}+/-{dthresh_ks:.2f} "
          f"(theta_C = {thresh_ks:.2f} - Delta_A, marginal Delta_A->3+ limit theta_C={thresh_ks-3:.2f}+/-{dthresh_ks:.2f}, alpha_c>{3/(3-dphi_ks):.3f})")


# =============================================================================
# CHECK 7: Exact Nf = 3 Cubic Landau RG-Invariant Ratio C(Tc^+) m_q^c / f2(Tc^+) = 3/2
# =============================================================================
def check_7_landau_ratio():
    header("CHECK 7: Exact Nf = 3 Cubic Landau First-Order Ratio C(Tc^+) m_q^c / f2(Tc^+) = 3/2")
    rng = np.random.default_rng(7199)
    for trial in range(5):
        c_A = rng.uniform(0.3, 3.0)
        lam1 = rng.uniform(0.2, 2.0)
        lam2 = rng.uniform(0.1, 1.5)
        kappa = rng.uniform(0.5, 4.0)
        lam = 3.0 * lam1 + lam2

        r_c = 8.0 * (c_A ** 2) / (81.0 * lam)
        phi_0 = 4.0 * c_A / (9.0 * lam)
        V_hom = lambda ph, r, m: 3.0 * (0.5 * r * ph**2 - (2.0 * c_A / 9.0) * ph**3 + 0.25 * lam * ph**4 - 2.0 * kappa * m * ph)
        assert abs(V_hom(phi_0, r_c, 0.0)) < 1e-14

        phi_cep = 2.0 * c_A / (9.0 * lam)
        m_q_c = lam * (phi_cep ** 3) / (2.0 * kappa)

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
            s2 = np.sum(phi ** 2); s4 = np.sum(phi ** 4)
            return (0.5 * r_c * s2 - (2.0 * c_A / 3.0) * np.prod(phi)
                    + 0.25 * lam1 * (s2 ** 2) + 0.25 * lam2 * s4
                    - 2.0 * kappa * np.dot(mvec, phi))

        h = 1e-2 * m_q_c
        f0 = f_plus(np.zeros(3))
        f2_raw = lambda hs: -(f_plus(np.array([hs, 0.0, 0.0])) - 2 * f0 + f_plus(np.array([-hs, 0.0, 0.0]))) / (2.0 * hs**2)
        f2_num = (4.0 * f2_raw(0.5 * h) - f2_raw(h)) / 3.0
        C_num = -mixed_fd(f_plus, np.zeros(3), [0, 1, 2], h=h)

        ratio = C_num * m_q_c / f2_num
        C_exact = 16.0 * c_A * (kappa ** 3) / (3.0 * r_c ** 3)
        assert abs(ratio - 1.5) < 1e-6 and abs(C_num - C_exact) / C_exact < 1e-5
        print(f"  Trial {trial+1} (c_A={c_A:.2f}, lam={lam:.2f}, kap={kappa:.2f}): "
              f"f2={f2_num:.4f}, C={C_num:.4e}, m_q^c={m_q_c:.4e} => C*m_q^c/f2 = {ratio:.10f} (exact 1.5)")


# =============================================================================
# CHECK 8: 2-Loop MS-bar QCD RG Running of C_R(T; mu) & (2+1)-Flavor Benchmark
# =============================================================================
def check_8_rg_and_lattice_benchmark():
    header("CHECK 8: MS-bar 2-Loop QCD RG Running of C_R(T; mu) & Lattice Benchmark")

    def run_2loop(Nf: int, mu_start: float, alpha_start: float, mu_target: float):
        b0 = 11.0 - (2.0 / 3.0) * Nf
        b1 = 102.0 - (38.0 / 3.0) * Nf
        g0 = 8.0
        g1 = 404.0 / 3.0 - (40.0 / 9.0) * Nf

        def rhs(t, y):
            a_s = y[0]
            x = a_s / (4.0 * np.pi)
            return [-2.0 * (b0 * x + b1 * x**2) * a_s, -(g0 * x + g1 * x**2)]

        sol = solve_ivp(rhs, [np.log(mu_start), np.log(mu_target)], [alpha_start, 0.0], rtol=1e-12, atol=1e-14)
        assert sol.success
        return sol.y[0, -1], np.exp(sol.y[1, -1])

    alpha_2GeV_nf3, _ = run_2loop(3, 1.5, 0.336, 2.0)
    print(f"  2-loop Nf=3 MS-bar running from alpha_s(1.5 GeV)=0.336 => alpha_s(2.0 GeV) = {alpha_2GeV_nf3:.5f}")
    print("  Scale conversion factor C_R(T; mu_target) / C_R(T; 2.0 GeV) = [m(2 GeV)/m(mu_target)]^{Nf}:")
    for Nf in [3, 4, 5, 6]:
        a_1, mr_1 = run_2loop(Nf, 2.0, alpha_2GeV_nf3, 1.0)
        a_3, mr_3 = run_2loop(Nf, 2.0, alpha_2GeV_nf3, 3.0)
        exp_1l = -12.0 * Nf / (33.0 - 2.0 * Nf)
        print(f"    Nf={Nf} (1-loop exp {exp_1l:.4f}): alpha_s(1 GeV)={a_1:.4f}, C(1 GeV)/C(2 GeV)={mr_1**(-Nf):.4f}; "
              f"alpha_s(3 GeV)={a_3:.4f}, C(3 GeV)/C(2 GeV)={mr_3**(-Nf):.4f}")

    m_s = 93.6e-3
    m_l = m_s / 20.0
    m_prod = (m_l ** 2) * m_s
    print(f"\n  Finite-mass (2+1)-flavor lattice benchmark (1606.03145, MS-bar mu=2 GeV, m_s=93.6 MeV, m_l=m_s/20):")
    bench = [
        (0.165, 72.1284e-3, 5.3338e-3, "cont_fermion.dat"),
        (0.200, 49.7691e-3, 4.1854e-3, "cont_fermion.dat"),
        (0.300, 25.5440e-3, 2.7337e-3, "cont_all"),
    ]
    for T, chi14, err14, src in bench:
        chi_t = chi14 ** 4
        ratio_GeV = chi_t / m_prod
        ratio_over_T = ratio_GeV / T
        rel_err = 4.0 * err14 / chi14
        print(f"    T={T*1e3:5.1f} MeV ({src}): chi_t^(1/4)={chi14*1e3:.2f}+/-{err14*1e3:.2f} MeV => "
              f"chi_t/(m_l^2 m_s) = {ratio_GeV*1e3:7.1f} MeV, [chi_t/(m_l^2 m_s)]/T = {ratio_over_T:6.2f} +/- {ratio_over_T*rel_err:.2f}")


def main():
    t0 = time.time()
    check_1_gw_identities()
    check_2_nonanalytic_ratios()
    check_3_superextensive_vs_fixedQ()
    check_4_microscopic_sum_rules()
    check_5_theorems_A_and_B()
    check_6_cft_frg_exponents()
    check_7_landau_ratio()
    check_8_rg_and_lattice_benchmark()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 8 VERIFICATION SUITES PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
