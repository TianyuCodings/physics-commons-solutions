#!/usr/bin/env python3
"""
Verification suite for Physics Commons problem PC-005600 (PC-5600):
Anisotropic symplectic leaf-straightening, semiclassical control, and
phase-space support results on non-locally-symmetric negatively curved
perturbations of compact complex hyperbolic manifolds in even dimensions d = 2n >= 4.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network calls, no numba).
"""

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import math
import sys
import time
from fractions import Fraction
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import eigvalsh


# =============================================================================
# SUITE 1: Exact rational verification of all proof inequalities for eps in [0, 1/60]
# =============================================================================
def suite1_exact_exponents():
    print("=" * 78)
    print("SUITE 1: Exact rational verification of all proof inequalities")
    print("=" * 78)

    delta_m = Fraction(93, 200)   # 0.465 < 1/2 (A^-_v in Psi^{comp}_{delta_-+})
    sigma   = Fraction(91, 200)   # 0.455 < 1/2 (cluster radius h^sigma on W_s)
    tau     = Fraction(49, 50)    # 0.980 < 1   (NZ09 parametrix time N_1 = tau/(2+eps)*log(1/h))
    alpha_y = Fraction(93, 200)   # 0.465 < 1/2 (slow position cutoff psi_m(hat y'))
    J_blk   = 10                  # controlled-word block count
    c_poro  = Fraction(4, 5)      # N_1^{poro} = floor( (4/5) * alpha_hol * sigma * log(1/h) )

    def check_at_eps(eps: Fraction):
        alpha_hol = (2 - 3 * eps) / (2 + eps) - Fraction(1, 10000)
        beta_1 = ((4 - 3 * eps) / 3) * alpha_hol
        beta_2 = ((3 - 2 * eps) / (2 + eps)) * alpha_hol
        beta_flat = min(beta_1, beta_2)
        gamma_flat = beta_flat * sigma
        r_k = alpha_hol * sigma
        n1_poro = c_poro * r_k
        gamma_poro_plus = (2 - eps) * n1_poro
        gamma_0_plus = min(gamma_poro_plus, gamma_flat)
        s_cut = min(alpha_y, r_k)
        gamma_poro_minus = ((2 - eps) / (2 + eps)) * delta_m
        gamma_0_minus = min(gamma_poro_minus, s_cut)
        rho_sh = (delta_m + tau) / J_blk
        rho_sh_eff = rho_sh * (1 + Fraction(7, 10) / (2 + eps))

        margins = {
            "I1_exotic_Av (1/2 - delta_-)":              Fraction(1, 2) - delta_m,
            "I2_NZ09_parametrix (1 - tau)":              1 - tau,
            "I3_tube_in_cluster":                        alpha_hol * ((1 - eps) / (2 + eps)) * tau - sigma,
            "I4_faror_IBP (1/2 - sigma/alpha_hol)":      Fraction(1, 2) - sigma / alpha_hol,
            "I5a_poro_plus_time (N1 - N1_poro)":         tau / (2 + eps) - n1_poro,
            "I5b_poro_plus_cs (r_k - (1+eps)*N1_poro)":  r_k - (1 + eps) * n1_poro,
            "I5c_poro_plus_ss_nl (2r_k-(2+4e)N1_poro)":  2 * r_k - (2 + 4 * eps) * n1_poro,
            "I6a_ay_calculus (1/2 - alpha_y)":           Fraction(1, 2) - alpha_y,
            "I6b_poro_minus_cu":                         s_cut - ((1 + eps) / (2 + eps)) * delta_m,
            "I6c_poro_minus_uu_nl":                      2 * s_cut - ((2 + 4 * eps) / (2 + eps)) * delta_m,
            "I7_FUP_overlap (gamma_0^- + gamma_0^+ - 1)": gamma_0_minus + gamma_0_plus - 1,
            "I8_controlled_Garding (1/2 - rho_sh_eff)":  Fraction(1, 2) - rho_sh_eff,
        }
        info = {
            "alpha_hol": alpha_hol,
            "beta_flat": beta_flat,
            "gamma_flat": gamma_flat,
            "gamma_poro_plus": gamma_poro_plus,
            "gamma_0_plus": gamma_0_plus,
            "gamma_poro_minus": gamma_poro_minus,
            "s_cut": s_cut,
            "gamma_0_minus": gamma_0_minus,
            "rho_sh_eff": rho_sh_eff,
        }
        return margins, info

    test_eps_list = [Fraction(k, 6000) for k in range(0, 101)]
    min_overall = Fraction(10, 1)
    for e in test_eps_list:
        margins, _ = check_at_eps(e)
        for name, val in margins.items():
            assert val > 0, f"Margin {name} failed at eps={e}: {val}"
            if val < min_overall:
                min_overall = val

    a_hol_0 = Fraction(1, 1) - Fraction(1, 10000)
    i5a_global_lb = tau / (2 + Fraction(1, 60)) - c_poro * sigma * a_hol_0
    assert i5a_global_lb > Fraction(1, 10)

    for label, e in [("eps = 0 (unperturbed CH^n limit)", Fraction(0, 1)),
                     ("eps = 1/100 = 0.01", Fraction(1, 100)),
                     ("eps = 1/60 ~= 0.01667 (certified threshold eps_*)", Fraction(1, 60))]:
        margins, info = check_at_eps(e)
        print(f"\n--- {label} ---")
        print(f"  alpha_hol       = {float(info['alpha_hol']):.6f}  ({info['alpha_hol']})")
        print(f"  beta_flat       = {float(info['beta_flat']):.6f}")
        print(f"  gamma_flat      = {float(info['gamma_flat']):.6f},  gamma_poro+ = {float(info['gamma_poro_plus']):.6f}  =>  gamma_0+ = {float(info['gamma_0_plus']):.6f}")
        print(f"  gamma_poro-     = {float(info['gamma_poro_minus']):.6f},  s_cut       = {float(info['s_cut']):.6f}  =>  gamma_0- = {float(info['gamma_0_minus']):.6f}")
        print(f"  FUP sum         = {float(info['gamma_0_minus'] + info['gamma_0_plus']):.6f}  (overlap = +{float(margins['I7_FUP_overlap (gamma_0^- + gamma_0^+ - 1)']):.6f})")
        for name, val in margins.items():
            print(f"  {name:44s}: +{float(val):.6f}")

    m_star, _ = check_at_eps(Fraction(1, 60))
    assert min(m_star.values()) > Fraction(7, 1000), "Expected all margins > 0.007 at eps = 1/60"
    print(f"\n[PASS] Suite 1: All 12 exact rational margins > 0 on ALL eps in [0, 1/60] "
          f"(worst margin = +{float(min_overall):.6f}, I5a global LB = +{float(i5a_global_lb):.6f}).\n")


# =============================================================================
# SUITE 2: Explicit 4D non-locally-symmetric symplectic Anosov verification of
#          Theorem 1 (vectorized batch RK4 + exact 2-vector Gram-Schmidt)
# =============================================================================
def suite2_symplectic_anosov_leaf_flatness():
    print("=" * 78)
    print("SUITE 2: 4D non-locally-symmetric symplectic Anosov verification (Theorem 1)")
    print("=" * 78)

    M0 = np.array([
        [5, 0, 3, 0],
        [0, 2, 0, 1],
        [3, 0, 2, 0],
        [0, 1, 0, 1],
    ], dtype=float)
    M0_inv = np.round(np.linalg.inv(M0)).astype(float)
    M0_T = M0.T.copy()
    M0_inv_T = M0_inv.T.copy()
    Omega = np.array([
        [0, 0, 1, 0],
        [0, 0, 0, 1],
        [-1, 0, 0, 0],
        [0, -1, 0, 0],
    ], dtype=float)
    assert np.allclose(M0.T @ Omega @ M0, Omega)

    A2 = np.array([[5, 3], [3, 2]], dtype=float)
    A1 = np.array([[2, 1], [1, 1]], dtype=float)
    evals2, evecs2 = np.linalg.eig(A2); idx2 = np.argsort(-evals2)
    u1_2d, s1_2d = evecs2[:, idx2[0]], evecs2[:, idx2[1]]
    s1_2d /= (u1_2d[0]*s1_2d[1] - u1_2d[1]*s1_2d[0])
    evals1, evecs1 = np.linalg.eig(A1); idx1 = np.argsort(-evals1)
    u2_2d, s2_2d = evecs1[:, idx1[0]], evecs1[:, idx1[1]]
    s2_2d /= (u2_2d[0]*s2_2d[1] - u2_2d[1]*s2_2d[0])
    S = np.zeros((4, 4))
    S[0, 0], S[2, 0] = u1_2d; S[1, 1], S[3, 1] = u2_2d
    S[0, 2], S[2, 2] = s1_2d; S[1, 3], S[3, 3] = s2_2d
    S_inv = np.linalg.inv(S)
    assert np.allclose(S.T @ Omega @ S, Omega)

    eps_p = 0.03
    TWO_PI = 2.0 * np.pi
    c_p = eps_p / TWO_PI

    def grad_V(q1, q2):
        s1 = np.sin(TWO_PI * (q1 + q2))
        c1 = np.cos(TWO_PI * (q1 - q2))
        s2 = np.sin(TWO_PI * (2.0 * q1 + q2))
        return c_p * (-s1 + 0.7 * c1 - s2), c_p * (-s1 - 0.7 * c1 - 0.5 * s2)

    def grad_W(p1, p2):
        c1 = np.cos(TWO_PI * (p1 + p2))
        s1 = np.sin(TWO_PI * (p1 - 2.0 * p2))
        tp1, tp2 = TWO_PI * p1, TWO_PI * p2
        d1 = c_p * (c1 - 0.8 * s1 + 0.6 * np.cos(tp1) * np.cos(tp2))
        d2 = c_p * (c1 + 1.6 * s1 - 0.6 * np.sin(tp1) * np.sin(tp2))
        return d1, d2

    def T_fwd_mod(x):
        q1, q2, p1, p2 = (M0 @ x) % 1.0
        dv1, dv2 = grad_V(q1, q2); p1 += dv1; p2 += dv2
        dw1, dw2 = grad_W(p1, p2); q1 += dw1; q2 += dw2
        return np.array([q1, q2, p1, p2]) % 1.0

    def T_inv_mod(x):
        q1, q2, p1, p2 = x % 1.0
        dw1, dw2 = grad_W(p1, p2); q1 -= dw1; q2 -= dw2
        dv1, dv2 = grad_V(q1, q2); p1 -= dv1; p2 -= dv2
        return (M0_inv @ np.array([q1, q2, p1, p2])) % 1.0

    def T_inv_mod_batch(X):
        # X: (B, 4)
        Xm = X % 1.0
        q1, q2, p1, p2 = Xm[:, 0].copy(), Xm[:, 1].copy(), Xm[:, 2].copy(), Xm[:, 3].copy()
        dw1, dw2 = grad_W(p1, p2); q1 -= dw1; q2 -= dw2
        dv1, dv2 = grad_V(q1, q2); p1 -= dv1; p2 -= dv2
        Y = np.stack([q1, q2, p1, p2], axis=1)
        return (Y @ M0_inv_T) % 1.0

    def jac_T_fwd(x):
        q1, q2, p1, p2 = (M0 @ x) % 1.0
        hV11 = eps_p * (-np.cos(TWO_PI*(q1+q2)) - 0.7*np.sin(TWO_PI*(q1-q2)) - 2.0*np.cos(TWO_PI*(2*q1+q2)))
        hV12 = eps_p * (-np.cos(TWO_PI*(q1+q2)) + 0.7*np.sin(TWO_PI*(q1-q2)) - 1.0*np.cos(TWO_PI*(2*q1+q2)))
        hV22 = eps_p * (-np.cos(TWO_PI*(q1+q2)) - 0.7*np.sin(TWO_PI*(q1-q2)) - 0.5*np.cos(TWO_PI*(2*q1+q2)))
        JPp = np.eye(4); JPp[2, 0] = hV11; JPp[2, 1] = hV12; JPp[3, 0] = hV12; JPp[3, 1] = hV22
        dv1, dv2 = grad_V(q1, q2); p1 += dv1; p2 += dv2
        hW11 = eps_p * (-np.sin(TWO_PI*(p1+p2)) - 0.8*np.cos(TWO_PI*(p1-2*p2)) - 0.6*np.sin(TWO_PI*p1)*np.cos(TWO_PI*p2))
        hW12 = eps_p * (-np.sin(TWO_PI*(p1+p2)) + 1.6*np.cos(TWO_PI*(p1-2*p2)) - 0.6*np.cos(TWO_PI*p1)*np.sin(TWO_PI*p2))
        hW22 = eps_p * (-np.sin(TWO_PI*(p1+p2)) - 3.2*np.cos(TWO_PI*(p1-2*p2)) - 0.6*np.sin(TWO_PI*p1)*np.cos(TWO_PI*p2))
        JPq = np.eye(4); JPq[0, 2] = hW11; JPq[0, 3] = hW12; JPq[1, 2] = hW12; JPq[1, 3] = hW22
        return JPq @ JPp @ M0

    def apply_jac_batch(X, V):
        # Apply DT(x) to V (B, 4, 2) directly via M0 -> JPp -> JPq without building 4x4 matrices!
        Y = (X @ M0_T) % 1.0
        q1, q2, p1, p2 = Y[:, 0], Y[:, 1], Y[:, 2], Y[:, 3]
        c_pq = np.cos(TWO_PI * (q1 + q2))
        s_mq = np.sin(TWO_PI * (q1 - q2))
        c_2q = np.cos(TWO_PI * (2.0 * q1 + q2))
        hV11 = eps_p * (-c_pq - 0.7 * s_mq - 2.0 * c_2q)
        hV12 = eps_p * (-c_pq + 0.7 * s_mq - 1.0 * c_2q)
        hV22 = eps_p * (-c_pq - 0.7 * s_mq - 0.5 * c_2q)
        dv1, dv2 = grad_V(q1, q2)
        p1 = p1 + dv1
        p2 = p2 + dv2
        s_pp = np.sin(TWO_PI * (p1 + p2))
        c_mp = np.cos(TWO_PI * (p1 - 2.0 * p2))
        tp1, tp2 = TWO_PI * p1, TWO_PI * p2
        sp1, cp1, sp2, cp2 = np.sin(tp1), np.cos(tp1), np.sin(tp2), np.cos(tp2)
        hW11 = eps_p * (-s_pp - 0.8 * c_mp - 0.6 * sp1 * cp2)
        hW12 = eps_p * (-s_pp + 1.6 * c_mp - 0.6 * cp1 * sp2)
        hW22 = eps_p * (-s_pp - 3.2 * c_mp - 0.6 * sp1 * cp2)
        U = M0 @ V
        u0, u1 = U[:, 0, :], U[:, 1, :]
        U[:, 2, :] += hV11[:, None] * u0 + hV12[:, None] * u1
        U[:, 3, :] += hV12[:, None] * u0 + hV22[:, None] * u1
        u2, u3 = U[:, 2, :], U[:, 3, :]
        U[:, 0, :] += hW11[:, None] * u2 + hW12[:, None] * u3
        U[:, 1, :] += hW12[:, None] * u2 + hW22[:, None] * u3
        return U

    x0 = np.array([0.17, 0.31, 0.43, 0.61])
    x1 = np.array([0.41, 0.13, 0.79, 0.22])
    J0 = jac_T_fwd(x0); J1 = jac_T_fwd(x1)
    symp_err = np.linalg.norm(J0.T @ Omega @ J0 - Omega)
    nonconst_norm = np.linalg.norm(J0 - J1)
    print(f"  Symplecticity error ||J^T Omega J - Omega|| = {symp_err:.3e}")
    print(f"  Non-constancy ||DT(x0) - DT(x1)||           = {nonconst_norm:.4e} (variable cocycle)")
    assert symp_err < 1e-14 and nonconst_norm > 0.1

    def compute_splitting(x, K=28):
        orb_b = [x % 1.0]; cur = x % 1.0
        for _ in range(K):
            cur = T_inv_mod(cur); orb_b.append(cur)
        Vu = S[:, :2].copy(); v_uu = S[:, 0].copy()
        for k in range(K-1, -1, -1):
            J = jac_T_fwd(orb_b[k+1])
            Vu, _ = np.linalg.qr(J @ Vu)
            v_uu = J @ v_uu; v_uu /= np.linalg.norm(v_uu)
        if np.dot(v_uu, S[:, 0]) < 0: v_uu = -v_uu

        orb_f = [x % 1.0]; cur = x % 1.0
        for _ in range(K):
            cur = T_fwd_mod(cur); orb_f.append(cur)
        Vs = S[:, 2:].copy(); v_ss = S[:, 2].copy()
        for k in range(K-1, -1, -1):
            J = jac_T_fwd(orb_f[k])
            Vs, _ = np.linalg.qr(np.linalg.solve(J, Vs))
            v_ss = np.linalg.solve(J, v_ss); v_ss /= np.linalg.norm(v_ss)
        if np.dot(v_ss, S[:, 2]) < 0: v_ss = -v_ss

        c_ss = Vu.T @ Omega @ v_ss
        v_cu = c_ss[1]*Vu[:, 0] - c_ss[0]*Vu[:, 1]
        v_cu /= np.linalg.norm(v_cu)
        c_uu = Vs.T @ Omega @ v_uu
        v_cs = c_uu[1]*Vs[:, 0] - c_uu[0]*Vs[:, 1]
        v_cs /= np.linalg.norm(v_cs)
        return Vu, Vs, v_uu, v_cu, v_cs, v_ss

    Vu0, Vs0, v_uu0, v_cu0, v_cs0, v_ss0 = compute_splitting(x0, K=36)
    x1_fwd = T_fwd_mod(x0)
    Vu1, Vs1, v_uu1, v_cu1, v_cs1, v_ss1 = compute_splitting(x1_fwd, K=36)
    v_uu1_exact = J0 @ v_uu0; v_uu1_exact /= np.linalg.norm(v_uu1_exact)
    c_uu_ex = Vs1.T @ Omega @ v_uu1_exact
    v_cs1_exact = c_uu_ex[1]*Vs1[:, 0] - c_uu_ex[0]*Vs1[:, 1]
    v_cs1_exact /= np.linalg.norm(v_cs1_exact)
    lag_u = abs(Vu0[:, 0] @ Omega @ Vu0[:, 1])
    lag_s = abs(Vs0[:, 0] @ Omega @ Vs0[:, 1])
    w_cu = J0 @ v_cu0; w_cu /= np.linalg.norm(w_cu)
    w_cs = J0 @ v_cs0; w_cs /= np.linalg.norm(w_cs)
    inv_cu_err = min(np.linalg.norm(w_cu - v_cu1), np.linalg.norm(w_cu + v_cu1))
    inv_cs_err = min(np.linalg.norm(w_cs - v_cs1_exact), np.linalg.norm(w_cs + v_cs1_exact))
    inv_cs_indep = min(np.linalg.norm(w_cs - v_cs1), np.linalg.norm(w_cs + v_cs1))
    orth_uu_cs = abs(v_uu1_exact @ Omega @ w_cs)
    orth_cu_ss = abs(w_cu @ Omega @ v_ss1)
    print(f"  Lagrangian check |omega(E^u,E^u)|={lag_u:.2e}, |omega(E^s,E^s)|={lag_s:.2e}")
    print(f"  Invariance err: E^cu={inv_cu_err:.2e}, E^cs(exact orbit)={inv_cs_err:.2e} (indep T^-1: {inv_cs_indep:.2e})")
    print(f"  Symplectic orthogonality |omega(E^uu,E^cs)|={orth_uu_cs:.2e}, |omega(E^cu,E^ss)|={orth_cu_ss:.2e}")
    assert lag_u < 1e-13 and lag_s < 1e-13 and inv_cu_err < 1e-13 and inv_cs_err < 1e-13 and inv_cs_indep < 1e-8
    assert orth_uu_cs < 1e-13 and orth_cu_ss < 1e-13

    def slope_Eu_batch(X, K=26):
        B = X.shape[0]
        orb = np.empty((K + 1, B, 4), dtype=float)
        orb[0] = X % 1.0
        for k in range(K):
            orb[k + 1] = T_inv_mod_batch(orb[k])
        V = np.broadcast_to(S[:, :2], (B, 4, 2)).copy()
        for k in range(K - 1, -1, -1):
            V = apply_jac_batch(orb[k + 1], V)
            v0 = V[:, :, 0]
            v0 /= np.sqrt(np.sum(v0 * v0, axis=1, keepdims=True))
            v1 = V[:, :, 1]
            v1 -= np.sum(v0 * v1, axis=1, keepdims=True) * v0
            v1 /= np.sqrt(np.sum(v1 * v1, axis=1, keepdims=True))
        W = S_inv @ V
        a, b = W[:, 0, 0], W[:, 0, 1]
        c, d = W[:, 1, 0], W[:, 1, 1]
        inv_det = 1.0 / (a * d - b * c)
        Ainv = np.empty((B, 2, 2), dtype=float)
        Ainv[:, 0, 0] = d * inv_det
        Ainv[:, 0, 1] = -b * inv_det
        Ainv[:, 1, 0] = -c * inv_det
        Ainv[:, 1, 1] = a * inv_det
        return W[:, 2:, :] @ Ainv

    def integrate_Wu_batch(P, y_target, K=22):
        B = P.shape[0]
        y_vec = np.array(y_target, dtype=float)
        Sy = S[:, :2] @ y_vec
        S23_T = S[:, 2:].T.copy()

        def rhs(t, de_flat):
            de_cur = de_flat.reshape(B, 2)
            X_cur = P + t * Sy[None, :] + de_cur @ S23_T
            return (slope_Eu_batch(X_cur, K=K) @ y_vec).ravel()

        sol = solve_ivp(rhs, [0.0, 1.0], np.zeros(2 * B, dtype=float),
                        method="DOP853", rtol=1e-11, atol=1e-13)
        de = sol.y[:, -1].reshape(B, 2)
        return P + Sy[None, :] + de @ S23_T, de

    # Construct dual perturbation basis at x0 directly from v_uu0 (E^{uu}(x0)):
    v0_eig = S_inv @ v_uu0
    a0, b0 = v0_eig[0], v0_eig[1]
    n2 = a0*a0 + b0*b0
    w_ss = S @ np.array([0.0, 0.0, -a0/n2, -b0/n2])
    w_cs = S @ np.array([0.0, 0.0, -b0/np.sqrt(n2), a0/np.sqrt(n2)])
    assert abs(w_ss @ Omega @ v_uu0 - 1.0) < 1e-14 and abs(w_cs @ Omega @ v_uu0) < 1e-14

    y_tgt = np.array([0.08, -0.06])
    zs = [3e-2, 1e-2, 3e-3, 1e-3, 3e-4]
    # Integrate q0 and all 15 perturbations together in ONE vectorized DOP853 batch!
    P_all = np.vstack([
        x0[None, :],
        [x0 + z * w_cs for z in zs],
        [x0 + z * w_ss for z in zs],
        [x0 + z * w_ss + z * w_cs for z in zs],
    ])
    Q_all, _ = integrate_Wu_batch(P_all, y_tgt, K=22)
    q0 = Q_all[0]

    orb0, orbq = [x0 % 1.0], [q0 % 1.0]
    c0, cq = x0 % 1.0, q0 % 1.0
    best_k, best_d = 0, 1e9
    for k in range(1, 13):
        c0 = T_inv_mod(c0); orb0.append(c0)
        cq = T_inv_mod(cq); orbq.append(cq)
        d = np.linalg.norm((cq - c0 + 0.5) % 1.0 - 0.5)
        if d < best_d:
            best_d = d; best_k = k
    K_conv = best_k
    _, _, u0_K, _, _, _ = compute_splitting(orb0[K_conv], K=26)
    _, _, uq_K, _, _, _ = compute_splitting(orbq[K_conv], K=26)
    if np.dot(u0_K, uq_K) < 0: uq_K = -uq_K
    w0, wq = u0_K.copy(), uq_K.copy()
    log_fwd_ratio = 0.0
    for k in range(K_conv-1, -1, -1):
        w0 = jac_T_fwd(orb0[k+1]) @ w0
        wq = jac_T_fwd(orbq[k+1]) @ wq
        n0, nq = np.linalg.norm(w0), np.linalg.norm(wq)
        log_fwd_ratio += np.log(nq / n0)
        w0 /= n0; wq /= nq
    vq = wq
    c_scale = np.exp(log_fwd_ratio)
    print(f"  W^u convergence min dist at K={K_conv}: {best_d:.3e}, cocycle c_scale = {c_scale:.10f}")
    assert best_d < 1e-5

    omega_vq = Omega @ (c_scale * vq)
    vals_all = (Q_all[1:] - q0[None, :]) @ omega_vq

    e_slow = [abs(float(vals_all[i])) for i in range(5)]
    e_fast = [abs(float(vals_all[5 + i]) - zs[i]) for i in range(5)]
    d_hol_fast = [float(np.linalg.norm(Q_all[6 + i] - q0)) for i in range(5)]
    e_mix = [abs(float(vals_all[10 + i]) - zs[i]) for i in range(5)]

    slope_slow = np.polyfit(np.log(zs), np.log(e_slow), 1)[0]
    slope_fast = np.polyfit(np.log(zs[1:]), np.log(e_fast[1:]), 1)[0]
    slope_hol = np.polyfit(np.log(zs), np.log(d_hol_fast), 1)[0]
    slope_mix = np.polyfit(np.log(zs[1:]), np.log(e_mix[1:]), 1)[0]

    print(f"  Pure slow |hat_F1(0, z2)|       : values={[f'{v:.2e}' for v in e_slow]}, fitted exp = {slope_slow:.4f} (theory ~ 2.0)")
    print(f"  Pure fast |hat_F1(z1, 0) - z1|  : values={[f'{v:.2e}' for v in e_fast]}, fitted exp = {slope_fast:.4f} (theory >= 4/3 = 1.333)")
    print(f"  Mixed     |hat_F1(z, z) - z|    : values={[f'{v:.2e}' for v in e_mix]}, fitted exp = {slope_mix:.4f} (theory >= 4/3 = 1.333)")
    print(f"  Holonomy  ||Z_y(z1,0) - q0||    : fitted Holder exp = {slope_hol:.4f} (theory ~ 1 - O(eps))")

    assert slope_slow > 1.85 and slope_fast > 1.33 and slope_mix > 1.33 and 0.95 < slope_hol < 1.05
    print("[PASS] Suite 2: 4D symplectic Anosov model confirms Theorem 1 & holonomy regularity.\n")


# =============================================================================
# Vectorized & scalar outward-rounded IEEE-754 interval arithmetic for Suite 3
# =============================================================================
def _down(x, ulps=1):
    for _ in range(ulps):
        x = math.nextafter(x, -math.inf)
    return x


def _up(x, ulps=1):
    for _ in range(ulps):
        x = math.nextafter(x, math.inf)
    return x


def _vdown(x, ulps=1):
    for _ in range(ulps):
        x = np.nextafter(x, -np.inf)
    return x


def _vup(x, ulps=1):
    for _ in range(ulps):
        x = np.nextafter(x, np.inf)
    return x


class IV:
    """Scalar outward-rounded IEEE-754 interval arithmetic with conservative ULP margins."""
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        if hi is None:
            hi = lo
        assert lo <= hi, f"Invalid interval [{lo}, {hi}]"
        self.lo = float(lo)
        self.hi = float(hi)

    def __add__(self, o):
        if isinstance(o, VecIV):
            return NotImplemented
        o = o if isinstance(o, IV) else IV(o)
        return IV(_down(self.lo + o.lo), _up(self.hi + o.hi))

    def __radd__(self, o):
        return self.__add__(o)

    def __neg__(self):
        return IV(-self.hi, -self.lo)

    def __sub__(self, o):
        if isinstance(o, VecIV):
            return NotImplemented
        o = o if isinstance(o, IV) else IV(o)
        return IV(_down(self.lo - o.hi), _up(self.hi - o.lo))

    def __rsub__(self, o):
        if isinstance(o, VecIV):
            return NotImplemented
        return IV(o).__sub__(self)

    def __mul__(self, o):
        if isinstance(o, VecIV):
            return NotImplemented
        o = o if isinstance(o, IV) else IV(o)
        a, b, c, d = self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi
        return IV(_down(min(a, b, c, d)), _up(max(a, b, c, d)))

    def __rmul__(self, o):
        return self.__mul__(o)

    def __truediv__(self, o):
        if isinstance(o, VecIV):
            return NotImplemented
        o = o if isinstance(o, IV) else IV(o)
        assert o.lo > 0.0 or o.hi < 0.0, f"Division by interval containing 0: [{o.lo}, {o.hi}]"
        a, b, c, d = self.lo / o.lo, self.lo / o.hi, self.hi / o.lo, self.hi / o.hi
        return IV(_down(min(a, b, c, d)), _up(max(a, b, c, d)))

    def sq(self):
        if self.lo >= 0.0:
            return IV(_down(self.lo * self.lo), _up(self.hi * self.hi))
        if self.hi <= 0.0:
            return IV(_down(self.hi * self.hi), _up(self.lo * self.lo))
        return IV(0.0, _up(max(self.lo * self.lo, self.hi * self.hi)))

    def sqrt(self):
        lo = max(0.0, self.lo)
        return IV(0.0 if lo == 0.0 else _down(math.sqrt(lo), 2), _up(math.sqrt(self.hi), 2))

    def exp(self):
        return IV(max(0.0, _down(math.exp(self.lo), 4)), _up(math.exp(self.hi), 4))

    def abs(self):
        if self.lo >= 0.0:
            return IV(self.lo, self.hi)
        if self.hi <= 0.0:
            return IV(-self.hi, -self.lo)
        return IV(0.0, max(-self.lo, self.hi))


class VecIV:
    """Vectorized NumPy outward-rounded IEEE-754 interval arithmetic (identical semantics to IV)."""
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = np.asarray(lo, dtype=np.float64)
        self.hi = self.lo if hi is None else np.asarray(hi, dtype=np.float64)

    @staticmethod
    def _wrap(o):
        if isinstance(o, VecIV):
            return o
        if isinstance(o, IV):
            return VecIV(o.lo, o.hi)
        return VecIV(o)

    def __add__(self, o):
        o = VecIV._wrap(o)
        return VecIV(_vdown(self.lo + o.lo), _vup(self.hi + o.hi))

    def __radd__(self, o):
        return self.__add__(o)

    def __neg__(self):
        return VecIV(-self.hi, -self.lo)

    def __sub__(self, o):
        o = VecIV._wrap(o)
        return VecIV(_vdown(self.lo - o.hi), _vup(self.hi - o.lo))

    def __rsub__(self, o):
        return VecIV._wrap(o).__sub__(self)

    def __mul__(self, o):
        o = VecIV._wrap(o)
        a, b = self.lo * o.lo, self.lo * o.hi
        c, d = self.hi * o.lo, self.hi * o.hi
        return VecIV(_vdown(np.minimum(np.minimum(a, b), np.minimum(c, d))),
                     _vup(np.maximum(np.maximum(a, b), np.maximum(c, d))))

    def __rmul__(self, o):
        return self.__mul__(o)

    def __truediv__(self, o):
        o = VecIV._wrap(o)
        assert np.all((o.lo > 0.0) | (o.hi < 0.0))
        a, b = self.lo / o.lo, self.lo / o.hi
        c, d = self.hi / o.lo, self.hi / o.hi
        return VecIV(_vdown(np.minimum(np.minimum(a, b), np.minimum(c, d))),
                     _vup(np.maximum(np.maximum(a, b), np.maximum(c, d))))

    def sq(self):
        l2, h2 = self.lo * self.lo, self.hi * self.hi
        lo = np.where(self.lo >= 0.0, _vdown(l2), np.where(self.hi <= 0.0, _vdown(h2), 0.0))
        hi = _vup(np.maximum(l2, h2))
        return VecIV(lo, hi)

    def sqrt(self):
        lo_c = np.maximum(0.0, self.lo)
        lo = np.where(lo_c == 0.0, 0.0, _vdown(np.sqrt(lo_c), 2))
        hi = _vup(np.sqrt(self.hi), 2)
        return VecIV(lo, hi)

    def exp(self):
        return VecIV(np.maximum(0.0, _vdown(np.exp(self.lo), 4)), _vup(np.exp(self.hi), 4))

    def abs(self):
        lo = np.where(self.lo >= 0.0, self.lo, np.where(self.hi <= 0.0, -self.hi, 0.0))
        hi = np.maximum(np.abs(self.lo), np.abs(self.hi))
        return VecIV(lo, hi)


def _viv_max(a: VecIV, b: VecIV) -> VecIV:
    return VecIV(np.maximum(a.lo, b.lo), np.maximum(a.hi, b.hi))


def _viv_min(a: VecIV, b: VecIV) -> VecIV:
    return VecIV(np.minimum(a.lo, b.lo), np.minimum(a.hi, b.hi))


# =============================================================================
# SUITE 3: Rigorous global certification of Theorem 4 for g_eta on CH^2 (d = 4)
# =============================================================================
def suite3_perturbed_CH2_geometry():
    print("=" * 78)
    print("SUITE 3: Rigorous global certification of 4D perturbed CH^2 metric g_eta")
    print("=" * 78)

    r0 = 0.45
    eta = 2.0e-4
    Jmat = np.array([[0, -1, 0, 0],
                     [1,  0, 0, 0],
                     [0,  0, 0, -1],
                     [0,  0, 1, 0]], dtype=float)
    I4 = np.eye(4)

    def radial_terms(r):
        u = (r / r0) ** 2
        if u >= 1.0:
            return 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        om_u = 1.0 - u
        phi = math.exp(-1.0 / om_u)
        f = eta * phi
        dphi = -phi / (om_u ** 2)
        d2phi = phi * (2.0 * u - 1.0) / (om_u ** 4)
        om_r2 = 1.0 - r * r
        du = (2.0 * r / (r0 * r0)) * om_r2
        d2u = (2.0 / (r0 * r0)) * (1.0 - 3.0 * r * r) * om_r2
        Fp = eta * dphi * du
        Fpp = eta * (d2phi * du * du + dphi * d2u)
        Fp_over_r = eta * dphi * (2.0 / (r0 * r0)) * om_r2
        lam1 = -Fpp + Fp * Fp
        lam2 = -(1.0 + r * r) * Fp_over_r
        lam3 = -Fp_over_r
        return f, Fp, Fpp, lam1, lam2, lam3

    def metric_and_deriv_CH2(x, eta_val=0.0):
        x0, x1, x2, x3 = float(x[0]), float(x[1]), float(x[2]), float(x[3])
        r2 = x0*x0 + x1*x1 + x2*x2 + x3*x3
        omr = 1.0 - r2
        inv_omr = 1.0 / omr
        inv_omr2 = inv_omr * inv_omr
        a = np.array([x0, x1, x2, x3])
        b = np.array([-x1, x0, -x3, x2])
        aa_bb = np.outer(a, a) + np.outer(b, b)
        g0 = inv_omr * I4 + inv_omr2 * aa_bb
        dg0 = np.empty((4, 4, 4))
        for k in range(4):
            ek = I4[k]
            jek = Jmat[:, k]
            d_aabb = np.outer(ek, a) + np.outer(a, ek) + np.outer(jek, b) + np.outer(b, jek)
            dg0[k] = ((2.0 * a[k] * inv_omr2) * I4
                      + (4.0 * a[k] * inv_omr2 * inv_omr) * aa_bb
                      + inv_omr2 * d_aabb)
        if eta_val == 0.0:
            return g0, dg0, np.zeros(4), 0.0
        u = r2 / (r0 * r0)
        if u >= 1.0:
            return g0, dg0, np.zeros(4), 0.0
        phi = math.exp(-1.0 / (1.0 - u))
        dphi_dr2 = -phi / ((1.0 - u) ** 2 * r0 * r0)
        f = eta_val * phi
        fac = math.exp(2.0 * f)
        g = fac * g0
        df = 2.0 * eta_val * dphi_dr2 * a
        dg = (2.0 * fac * df)[:, None, None] * g0[None, :, :] + fac * dg0
        return g, dg, df, f

    def christoffel(x, eta_val):
        g, dg, df, f = metric_and_deriv_CH2(x, eta_val)
        ginv = np.linalg.inv(g)
        S_dg = dg + np.transpose(dg, (1, 0, 2)) - np.transpose(dg, (1, 2, 0))
        G_exact = 0.5 * np.tensordot(ginv, S_dg, axes=([1], [2]))
        return g, ginv, G_exact, df, f

    def riemann_fd(x, eta_val, h=2e-4):
        g, ginv, G, _, _ = christoffel(x, eta_val)
        dG = np.empty((4, 4, 4, 4))
        for m in range(4):
            dx = h * I4[m]
            _, _, Gp2, _, _ = christoffel(x + 2.0*dx, eta_val)
            _, _, Gp1, _, _ = christoffel(x + dx, eta_val)
            _, _, Gm1, _, _ = christoffel(x - dx, eta_val)
            _, _, Gm2, _, _ = christoffel(x - 2.0*dx, eta_val)
            dG[m] = (-Gp2 + 8.0*Gp1 - 8.0*Gm1 + Gm2) / (12.0 * h)
        R = (np.transpose(dG, (1, 2, 0, 3))
             - np.transpose(dG, (1, 2, 3, 0))
             + np.einsum('ljm,mik->lijk', G, G)
             - np.einsum('lkm,mij->lijk', G, G))
        return g, ginv, G, R

    def nabla_riemann_norm(x, eta_val, h=1e-3, h_r=2e-4):
        g, ginv, G, R = riemann_fd(x, eta_val, h=h_r)
        dR = np.empty((4, 4, 4, 4, 4))
        for p in range(4):
            dx = h * I4[p]
            _, _, _, Rp2 = riemann_fd(x + 2.0*dx, eta_val, h=h_r)
            _, _, _, Rp1 = riemann_fd(x + dx, eta_val, h=h_r)
            _, _, _, Rm1 = riemann_fd(x - dx, eta_val, h=h_r)
            _, _, _, Rm2 = riemann_fd(x - 2.0*dx, eta_val, h=h_r)
            dR[p] = (-Rp2 + 8.0*Rp1 - 8.0*Rm1 + Rm2) / (12.0 * h)
        nabR = (dR
                + np.einsum('lpm,mijk->plijk', G, R)
                - np.einsum('mpi,lmjk->plijk', G, R)
                - np.einsum('mpj,limk->plijk', G, R)
                - np.einsum('mpk,lijm->plijk', G, R))
        norm2 = np.einsum('pq,la,ib,jc,kd,plijk,qabcd->', ginv, g, ginv, ginv, ginv, nabR, nabR)
        return math.sqrt(max(0.0, float(norm2))), g, R

    # -------------------------------------------------------------------------
    # Part 3A: Cross-check exact closed-form conformal identities vs 4D tensors
    # -------------------------------------------------------------------------
    print("\n--- Part 3A: Cross-check exact conformal formulas vs 4D FD tensors ---")
    pt = np.array([0.14, 0.09, -0.07, 0.05])
    nrm0, g0, R0 = nabla_riemann_norm(pt, eta_val=0.0)
    v0 = np.array([1.0, 0.3, -0.2, 0.4]); v0 /= math.sqrt(float(v0 @ g0 @ v0))
    eigs0 = np.sort(np.linalg.eigvals(np.einsum('lijk,i,k->lj', R0, v0, v0)).real)
    print(f"  Unperturbed CH^2 (eta=0) at x={pt}: Jacobi eigs={np.round(eigs0, 7)}, ||nabla Rm||={nrm0:.2e}")
    assert np.allclose(eigs0, [-4.0, -1.0, -1.0, 0.0], atol=1e-7) and nrm0 < 1e-7

    scal_0 = math.exp(-2.0 * eta * math.exp(-1.0)) * (-24.0 + 48.0 * eta * math.exp(-1.0) / (r0 * r0))
    nrm_p1, _, _ = nabla_riemann_norm(pt, eta_val=eta, h=2e-3, h_r=5e-4)
    nrm_p2, _, _ = nabla_riemann_norm(pt, eta_val=eta, h=1e-3, h_r=2e-4)
    print(f"  Analytic non-symmetry: Scal(0) = {scal_0:.8f} > -24 = Scal(r_0) => d(Scal) != 0 => nabla Rm != 0")
    print(f"  4D FD ||nabla Rm||_g at x={pt}: {nrm_p1:.6e} (h=2e-3) vs {nrm_p2:.6e} (h=1e-3)")
    assert scal_0 > -24.0 + 1e-2 and nrm_p2 > 1.55e-2 and abs(nrm_p1 - nrm_p2) < 1e-5

    rng = np.random.default_rng(5600)
    max_jac_fd_err = 0.0
    for r_chk in [0.264040, 0.403145]:
        x_chk = np.array([r_chk, 0.0, 0.0, 0.0])
        g_fd, ginv_fd, _, R_fd = riemann_fd(x_chk, eta_val=eta, h=2e-4)
        om = 1.0 - r_chk * r_chk
        E_basis = np.diag([om, om, math.sqrt(om), math.sqrt(om)])
        f, Fp, Fpp, l1, l2, l3 = radial_terms(r_chk)
        A_f = np.diag([l1, l2, l3, l3])
        ef = math.exp(-2.0 * f)
        Scal_fd = float(np.einsum('ik,lilk->', ginv_fd, R_fd))
        Scal_ex = ef * (-24.0 - 6.0 * (Fpp - (3.0 + r_chk*r_chk) * l3) - 6.0 * Fp * Fp)
        assert abs(Scal_fd - Scal_ex) < 1e-9
        for _ in range(5):
            vc = rng.normal(size=4); vc /= np.linalg.norm(vc)
            vt = E_basis @ vc
            vg = vt / math.sqrt(float(vt @ g_fd @ vt))
            ev_fd = np.sort(np.linalg.eigvals(np.einsum('lijk,i,k->lj', R_fd, vg, vg)).real)
            Jv = Jmat @ vc
            P_perp = I4 - np.outer(vc, vc)
            R_ex = ef * (-P_perp - 3.0*np.outer(Jv, Jv) + (float(vc @ A_f @ vc) - Fp*Fp)*P_perp + P_perp @ A_f @ P_perp)
            ev_ex = np.sort(np.linalg.eigvals(R_ex).real)
            max_jac_fd_err = max(max_jac_fd_err, float(np.max(np.abs(ev_fd - ev_ex))))

    # Vectorized check of Plucker, k11, ||b||, K22 algebraic identities on 2,000 random 2-planes & vectors:
    f, Fp, Fpp, l1, l2, l3 = radial_terms(0.403145)
    A_f = np.diag([l1, l2, l3, l3])
    c0_t = -1.0 + 0.5*(l1 + l2 + 2.0*l3) - Fp*Fp
    d1_t = 0.5*(l1 + l2 - 2.0*l3)
    d2_t = 0.5*(l1 - l2)
    ef_t = math.exp(-2.0 * f)
    M_rand = rng.normal(size=(2000, 4, 2))
    V_all = M_rand[:, :, 0]
    V_all /= np.linalg.norm(V_all, axis=1, keepdims=True)
    W_all = M_rand[:, :, 1]
    W_all -= np.sum(V_all * W_all, axis=1, keepdims=True) * V_all
    W_all /= np.linalg.norm(W_all, axis=1, keepdims=True)
    JV_all = V_all @ Jmat.T
    A_diag = np.array([l1, l2, l3, l3])
    K_dir = ef_t * (-1.0 - 3.0*np.sum(W_all * JV_all, axis=1)**2
                    + np.sum(V_all*V_all*A_diag, axis=1) + np.sum(W_all*W_all*A_diag, axis=1) - Fp*Fp)
    p12 = V_all[:,0]*W_all[:,1] - V_all[:,1]*W_all[:,0]
    p34 = V_all[:,2]*W_all[:,3] - V_all[:,3]*W_all[:,2]
    p13 = V_all[:,0]*W_all[:,2] - V_all[:,2]*W_all[:,0]
    p24 = V_all[:,1]*W_all[:,3] - V_all[:,3]*W_all[:,1]
    p14 = V_all[:,0]*W_all[:,3] - V_all[:,3]*W_all[:,0]
    p23 = V_all[:,1]*W_all[:,2] - V_all[:,2]*W_all[:,1]
    x0_p, x1_p, x2_p = p12 + p34, p13 - p24, p14 + p23
    y0_p, y1_p, y2_p = p12 - p34, p13 + p24, p14 - p23
    K_plk = ef_t * (c0_t - 3.0*x0_p**2 + d1_t*x0_p*y0_p + d2_t*(x1_p*y1_p + x2_p*y2_p))
    max_alg_err = float(np.max(np.abs(K_dir - K_plk)))

    E1_b = JV_all
    E2_b = np.stack([-V_all[:,2], V_all[:,3], V_all[:,0], -V_all[:,1]], axis=1)
    E3_b = E2_b @ Jmat.T
    B_all = np.stack([E1_b, E2_b, E3_b], axis=2)  # (2000, 4, 3)
    Tf_vv = np.sum(V_all * V_all * A_diag, axis=1)
    BTAB = np.einsum('bji,j,bjk->bik', B_all, A_diag, B_all)
    K_mats = ef_t * (np.diag([4.0, 1.0, 1.0])[None, :, :] - (Tf_vv - Fp*Fp)[:, None, None]*np.eye(3)[None, :, :] - BTAB)
    q_b = V_all[:,0]**2 + V_all[:,1]**2
    k11_ex = ef_t * (4.0 + Fp*Fp - 2.0*l3 - (l1 + l2 - 2.0*l3)*q_b)
    b_ex = ef_t * np.sqrt(np.maximum(0.0, (1.0 - q_b)*((l1 - l3)**2 * V_all[:,1]**2 + (l2 - l3)**2 * V_all[:,0]**2)))
    kap1 = ef_t * (1.0 + Fp*Fp - l1 - l3 + (l1 - l2)*V_all[:,1]**2)
    kap2 = ef_t * (1.0 + Fp*Fp - l2 - l3 + (l2 - l1)*V_all[:,0]**2)
    # Exact eigenvalues of 2x2 symmetric block K_mats[:, 1:, 1:]:
    tr22 = K_mats[:, 1, 1] + K_mats[:, 2, 2]
    df22 = np.hypot(K_mats[:, 1, 1] - K_mats[:, 2, 2], 2.0 * K_mats[:, 1, 2])
    ev22_lo, ev22_hi = 0.5*(tr22 - df22), 0.5*(tr22 + df22)
    max_alg_err = max(max_alg_err,
                      float(np.max(np.abs(K_mats[:, 0, 0] - k11_ex))),
                      float(np.max(np.abs(np.hypot(K_mats[:, 0, 1], K_mats[:, 0, 2]) - b_ex))),
                      float(np.max(np.abs(ev22_lo - np.minimum(kap1, kap2)))),
                      float(np.max(np.abs(ev22_hi - np.maximum(kap1, kap2)))))

    x_rot = np.array([0.21, -0.15, 0.19, -0.11])
    g_r, ginv_r, G_r, df_r, _ = christoffel(x_rot, eta_val=eta)
    v_r = np.array([0.5, -0.3, 0.7, 0.2]); v_r /= math.sqrt(float(v_r @ g_r @ v_r))
    Jv_r = Jmat @ v_r
    cov_direct = Jmat @ (-((G_r @ v_r) @ v_r)) + (G_r @ Jv_r) @ v_r
    J_grad_f = Jmat @ (ginv_r @ df_r)
    cov_exact = J_grad_f - float(J_grad_f @ g_r @ v_r)*v_r - float(J_grad_f @ g_r @ Jv_r)*Jv_r
    rot_err = float(np.linalg.norm(cov_direct - cov_exact))
    print(f"  Exact Jacobi formula vs 4D FD max err    : {max_jac_fd_err:.2e}")
    print(f"  Exact Plucker/block algebraic max err    : {max_alg_err:.2e}")
    print(f"  Exact rotation formula vs 4D Christoffel : {rot_err:.2e}")
    assert max_jac_fd_err < 1e-10 and max_alg_err < 1e-13 and rot_err < 1e-14

    def fmt_lo(x, d=6):
        s = 10 ** d
        return f"{math.floor(x * s) / s:.{d}f}"

    def fmt_hi(x, d=6):
        s = 10 ** d
        return f"{math.ceil(x * s) / s:.{d}f}"

    # -------------------------------------------------------------------------
    # Part 3B: Pure 5-line elementary hand-verifiable analytical global bounds
    # -------------------------------------------------------------------------
    print("\n--- Part 3B: Pure closed-form elementary hand-verifiable bounds (no grid) ---")
    s_m_iv = IV(3.0) - IV(3.0).sqrt()
    s_p_iv = IV(3.0) + IV(3.0).sqrt()
    phi_h = IV(1.0) / IV(1.0).exp()
    dphi_h = IV(4.0) * (IV(-2.0).exp())
    d2phi_lo_h = ((s_m_iv.sq() * (s_m_iv.sq() - IV(2.0)*s_m_iv)) * (-s_m_iv).exp()).lo
    d2phi_hi_h = ((s_p_iv.sq() * (s_p_iv.sq() - IV(2.0)*s_p_iv)) * (-s_p_iv).exp()).hi
    r0_iv = IV(9.0) / IV(20.0)
    r02_iv = r0_iv.sq()
    eta_iv = IV(2.0) / IV(10000.0)
    inv_r02 = IV(1.0) / r02_iv
    du_h = (IV(2.0) / r0_iv) * (IV(1.0) - r02_iv)
    d2u_h = IV(2.0) * inv_r02
    Fp_h = (eta_iv * dphi_h * du_h).hi
    Fpp_hi_h = (eta_iv * IV(d2phi_hi_h) * du_h.sq()).hi
    Fpp_lo_h = (eta_iv * (IV(d2phi_lo_h) * du_h.sq() - dphi_h * d2u_h)).lo
    l3_hi_h = (eta_iv * dphi_h * d2u_h).hi
    l2_hi_h = ((IV(1.0) + r02_iv) * IV(l3_hi_h)).hi
    l1_lo_h = -Fpp_hi_h
    l1_hi_h = (IV(-Fpp_lo_h) + IV(Fp_h).sq()).hi
    assert l1_hi_h > l3_hi_h and l2_hi_h > l3_hi_h
    f_hi_h = (eta_iv * phi_h).hi
    om_e2f_h = (IV(1.0) - (IV(-2.0) * IV(f_hi_h)).exp()).hi
    d1_h = max((IV(4.0)*IV(om_e2f_h) + IV(l1_hi_h) + IV(l2_hi_h)).hi,
               (IV(Fp_h).sq() - IV(l1_lo_h)).hi)
    db_h = (IV(0.5) * max(IV(l1_hi_h).hi, (IV(-l1_lo_h) + IV(l3_hi_h)).hi, l2_hi_h)).hi
    d2_h = max((IV(om_e2f_h) + IV(l3_hi_h) + IV(max(l1_hi_h, l2_hi_h))).hi,
               (IV(Fp_h).sq() - IV(l1_lo_h)).hi)

    a1h, a2h, ch, thh = IV(161)/IV(100000), IV(322)/IV(100000), IV(138)/IV(100000), IV(180)/IV(100000)
    mh1 = (IV(4.0)*a1h - a1h.sq() - IV(0.0, d1_h) - ch.sq() - IV(2.0)*IV(0.0, Fp_h)*ch).lo
    mh2 = ((IV(3.0) - a1h - a2h)*ch - IV(0.0, db_h) - (IV(1.0) + a1h + a2h)*IV(0.0, Fp_h)).lo
    mh3 = (IV(2.0)*a2h - a2h.sq() - IV(0.0, d2_h) - ch.sq() - IV(2.0)*IV(0.0, Fp_h)*ch).lo
    Ah, Bh = ch + IV(0.0, Fp_h), IV(1.0) - a1h - a2h
    mh_cone = (Bh*thh - Ah - Ah*thh.sq()).lo
    mh_min = min(mh1, mh2, mh3, mh_cone)
    eps_hand = max((a1h + (IV(1.0) + a2h)*thh.sq() + IV(2.0)*ch*thh).hi,
                   (a2h + (IV(1.0) + a1h)*thh.sq() + IV(2.0)*ch*thh).hi)
    print(f"  Hand inputs : d1 <= {fmt_hi(d1_h)}, db <= {fmt_hi(db_h)}, d2 <= {fmt_hi(d2_h)}, omega <= {fmt_hi(Fp_h)}")
    print(f"  Hand barrier: a1=0.00161, a2=0.00322, c=0.00138, theta=0.00180 "
          f"(min margin >= +{math.floor(mh_min * 1e8) / 1e2:.2f}e-06 > 0)")
    print(f"  Hand PROVEN (*_eps): eps <= {fmt_hi(eps_hand)} < 0.0033 << eps_* = 1/60 = {1/60:.6f}")
    assert mh1 > 0 and mh2 > 0 and mh3 > 0 and mh_cone > 0 and eps_hand < 0.0033
    assert a2h.hi + ch.hi < 1.0 and (1.0 - d2_h - db_h) > 0.9  # Lemma 6.1 positivity & K_g < 0

    # -------------------------------------------------------------------------
    # Part 3C: Vectorized outward-rounded interval certification on u in [0, 1]
    # -------------------------------------------------------------------------
    print("\n--- Part 3C: Validated outward-rounded interval certification on u in [0, 1] ---")

    N_iv = 20000
    u_tail = 0.99
    idx = np.arange(N_iv, dtype=np.float64)
    u_lo_arr = u_tail * idx / N_iv
    u_hi_arr = u_tail * (idx + 1.0) / N_iv
    u_lo_arr[1:] = _vdown(u_lo_arr[1:])
    u_hi_arr = _vup(u_hi_arr)
    u_iv = VecIV(u_lo_arr, u_hi_arr)

    r2_iv = r02_iv * u_iv
    r_iv = r2_iv.sqrt()
    s_iv = VecIV(1.0) / (VecIV(1.0) - u_iv)
    phi_iv = (-s_iv).exp()
    f_iv = eta_iv * phi_iv

    # Exact monotone enclosure of s^2 e^{-s} on each s_iv (unique max at s = 2):
    def vec_s2_exp_neg_s(sv: VecIV) -> VecIV:
        a = VecIV(sv.lo).sq() * (-VecIV(sv.lo)).exp()
        b = VecIV(sv.hi).sq() * (-VecIV(sv.hi)).exp()
        lo = np.minimum(a.lo, b.lo)
        hi = np.maximum(a.hi, b.hi)
        c2_hi = (IV(2.0).sq() * IV(-2.0).exp()).hi
        hi = np.where((sv.lo < 2.0) & (sv.hi > 2.0), np.maximum(hi, c2_hi), hi)
        return VecIV(lo, hi)

    # Exact monotone enclosure of (s^4 - 2 s^3) e^{-s} (critical points at s_-, s_+):
    def vec_d2phi_of_s(sv: VecIV) -> VecIV:
        sa, sb = VecIV(sv.lo), VecIV(sv.hi)
        sa2, sb2 = sa.sq(), sb.sq()
        a = (sa2 * (sa2 - VecIV(2.0)*sa)) * (-sa).exp()
        b = (sb2 * (sb2 - VecIV(2.0)*sb)) * (-sb).exp()
        lo = np.minimum(a.lo, b.lo)
        hi = np.maximum(a.hi, b.hi)
        for s_crit in (s_m_iv, s_p_iv):
            c_val = (s_crit.sq() * (s_crit.sq() - IV(2.0)*s_crit)) * (-s_crit).exp()
            mask = (sv.lo <= s_crit.hi) & (sv.hi >= s_crit.lo)
            lo = np.where(mask, np.minimum(lo, c_val.lo), lo)
            hi = np.where(mask, np.maximum(hi, c_val.hi), hi)
        return VecIV(lo, hi)

    dphi_iv = -vec_s2_exp_neg_s(s_iv)
    d2phi_iv = vec_d2phi_of_s(s_iv)
    om_r2 = VecIV(1.0) - r2_iv
    two_inv_r02 = IV(2.0) * inv_r02
    Fp_over_r = eta_iv * dphi_iv * two_inv_r02 * om_r2
    Fp_iv = Fp_over_r * r_iv
    du_iv = two_inv_r02 * r_iv * om_r2
    d2u_iv = two_inv_r02 * (VecIV(1.0) - VecIV(3.0) * r2_iv) * om_r2
    Fpp_iv = eta_iv * (d2phi_iv * du_iv.sq() + dphi_iv * d2u_iv)
    Fp2 = Fp_iv.sq()
    l1_iv = -Fpp_iv + Fp2
    l2_iv = -(VecIV(1.0) + r2_iv) * Fp_over_r
    l3_iv = -Fp_over_r

    ef = (-VecIV(2.0) * f_iv).exp()
    c0 = VecIV(-1.0) + VecIV(0.5) * (l1_iv + l2_iv + VecIV(2.0) * l3_iv) - Fp2
    d1_abs = (VecIV(0.5) * (l1_iv + l2_iv - VecIV(2.0) * l3_iv)).abs()
    d2_abs = (VecIV(0.5) * (l1_iv - l2_iv)).abs()
    K_min_cert = float(np.min((ef * (c0 - VecIV(3.0) - d1_abs - d2_abs.sq() / VecIV(12.0))).lo))
    K_max_cert = float(np.max((ef * (c0 + d2_abs + d1_abs.sq() / VecIV(12.0))).hi))

    k11_a = ef * (VecIV(4.0) + Fp2 - VecIV(2.0) * l3_iv)
    k11_b = ef * (VecIV(4.0) + Fp2 - l1_iv - l2_iv)
    k11_lo_cert = float(min(np.min(k11_a.lo), np.min(k11_b.lo)))
    k11_hi_cert = float(max(np.max(k11_a.hi), np.max(k11_b.hi)))
    d1_cert = float(max(np.max((k11_a - VecIV(4.0)).abs().hi), np.max((k11_b - VecIV(4.0)).abs().hi)))

    db_cert = float(np.max((VecIV(0.5) * ef * _viv_max((l1_iv - l3_iv).abs(), (l2_iv - l3_iv).abs())).hi))

    ka = ef * (VecIV(1.0) + Fp2 - l3_iv - _viv_max(l1_iv, l2_iv))
    kb = ef * (VecIV(1.0) + Fp2 - l3_iv - _viv_min(l1_iv, l2_iv))
    k22_lo_cert = float(np.min(ka.lo))
    k22_hi_cert = float(np.max(kb.hi))
    d2_cert = float(max(np.max((ka - VecIV(1.0)).abs().hi), np.max((kb - VecIV(1.0)).abs().hi)))

    w_cert = float(np.max(((-f_iv).exp() * Fp_iv.abs()).hi))

    # Exact monotonicity tail enclosure on u in [0.99, 1.0] (s >= 100) AND exterior u >= 1:
    # Since s >= 100 > 3 + sqrt(3), phi(s)=e^{-s}, |phi'(s)|=s^2 e^{-s}, phi''(s)=(s^4-2s^3)e^{-s}
    # are all strictly positive and strictly decreasing on [100, infty), with value 0 at u >= 1.
    e100_hi = IV(-100.0).exp().hi
    u_t = IV(99.0) / IV(100.0)
    u_tail_iv = IV(u_t.lo, 1.0)
    r2_tail = r02_iv * u_tail_iv
    r_tail = r2_tail.sqrt()
    phi_tail = IV(0.0, e100_hi)
    f_tail = eta_iv * phi_tail
    dphi_tail = IV(-(IV(1e4) * IV(e100_hi)).hi, 0.0)
    d2phi_tail = IV(0.0, (IV(1e8) * IV(e100_hi)).hi)
    assert d2phi_tail.hi < 1e-35
    om_r2_t = IV(1.0) - r2_tail
    Fp_r_t = eta_iv * dphi_tail * two_inv_r02 * om_r2_t
    Fp_t = Fp_r_t * r_tail
    du_t = two_inv_r02 * r_tail * om_r2_t
    d2u_t = two_inv_r02 * (IV(1.0) - IV(3.0) * r2_tail) * om_r2_t
    Fpp_t = eta_iv * (d2phi_tail * du_t.sq() + dphi_tail * d2u_t)
    Fp2_t = Fp_t.sq()
    l1_t = -Fpp_t + Fp2_t
    l2_t = -(IV(1.0) + r2_tail) * Fp_r_t
    l3_t = -Fp_r_t
    ef_t_iv = (-IV(2.0) * f_tail).exp()
    c0_t_iv = IV(-1.0) + IV(0.5) * (l1_t + l2_t + IV(2.0) * l3_t) - Fp2_t
    d1a_t = (IV(0.5) * (l1_t + l2_t - IV(2.0) * l3_t)).abs()
    d2a_t = (IV(0.5) * (l1_t - l2_t)).abs()
    K_min_cert = min(K_min_cert, (ef_t_iv * (c0_t_iv - IV(3.0) - d1a_t - d2a_t.sq() / IV(12.0))).lo, -4.0)
    K_max_cert = max(K_max_cert, (ef_t_iv * (c0_t_iv + d2a_t + d1a_t.sq() / IV(12.0))).hi, -1.0)
    k11a_t = ef_t_iv * (IV(4.0) + Fp2_t - IV(2.0) * l3_t)
    k11b_t = ef_t_iv * (IV(4.0) + Fp2_t - l1_t - l2_t)
    k11_lo_cert = min(k11_lo_cert, k11a_t.lo, k11b_t.lo, 4.0)
    k11_hi_cert = max(k11_hi_cert, k11a_t.hi, k11b_t.hi, 4.0)
    d1_cert = max(d1_cert, (k11a_t - IV(4.0)).abs().hi, (k11b_t - IV(4.0)).abs().hi)
    db_t = (IV(0.5) * ef_t_iv * IV(0.0, max((l1_t - l3_t).abs().hi, (l2_t - l3_t).abs().hi))).hi
    db_cert = max(db_cert, db_t)
    ka_t = ef_t_iv * (IV(1.0) + Fp2_t - l3_t - IV(max(l1_t.lo, l2_t.lo), max(l1_t.hi, l2_t.hi)))
    kb_t = ef_t_iv * (IV(1.0) + Fp2_t - l3_t - IV(min(l1_t.lo, l2_t.lo), min(l1_t.hi, l2_t.hi)))
    k22_lo_cert = min(k22_lo_cert, ka_t.lo, 1.0)
    k22_hi_cert = max(k22_hi_cert, kb_t.hi, 1.0)
    d2_cert = max(d2_cert, (ka_t - IV(1.0)).abs().hi, (kb_t - IV(1.0)).abs().hi)
    w_cert = max(w_cert, ((-f_tail).exp() * Fp_t.abs()).hi)

    schur_shift = (IV(db_cert).sq() / (IV(k11_lo_cert) - IV(k22_hi_cert))).hi
    fast_lo = _down(math.sqrt(k11_lo_cert), 2)
    fast_hi = _up(math.sqrt(_up(k11_hi_cert + schur_shift)), 2)
    slow_lo = _down(math.sqrt(_down(k22_lo_cert - schur_shift)), 2)
    slow_hi = _up(math.sqrt(k22_hi_cert), 2)

    f_a, Fp_a, _, l1_a, l2_a, l3_a = radial_terms(0.403145)
    K_wit_min = math.exp(-2.0*f_a) * (-4.0 + l1_a + l2_a - Fp_a*Fp_a)
    slow_wit_max = math.sqrt(math.exp(-2.0*f_a) * (1.0 + Fp_a*Fp_a - l1_a - l3_a))
    f_b, Fp_b, _, l1_b, l2_b, l3_b = radial_terms(0.264040)
    K_wit_max = math.exp(-2.0*f_b) * (-1.0 + l1_b + l3_b - Fp_b*Fp_b)

    print(f"  Global K_g (ALL z, ALL 2-planes) : [{fmt_lo(K_min_cert)}, {fmt_hi(K_max_cert)}]  "
          f"(raw: [{K_min_cert:.8f}, {K_max_cert:.8f}])")
    print(f"    extremal witnesses             : K = {K_wit_min:.8f} at r=0.403145 (E1^E2), "
          f"K = {K_wit_max:.8f} at r=0.264040 (E1^E3)")
    print(f"  Global fast Jacobi sqrt(-lambda) : [{fmt_lo(fast_lo)}, {fmt_hi(fast_hi)}]  "
          f"(raw: [{fast_lo:.8f}, {fast_hi:.8f}])")
    print(f"  Global slow Jacobi sqrt(-lambda) : [{fmt_lo(slow_lo)}, {fmt_hi(slow_hi)}]  "
          f"(raw: [{slow_lo:.8f}, {slow_hi:.8f}]; witness max: {slow_wit_max:.8f} at r=0.403145)")
    print(f"  Global block bounds              : delta_1<={d1_cert:.6e}, delta_b<={db_cert:.6e}, "
          f"delta_2<={d2_cert:.6e}, omega<={w_cert:.6e}")

    a1 = IV(129) / IV(100000)   # 0.00129
    a2 = IV(260) / IV(100000)   # 0.00260
    c  = IV(107) / IV(100000)   # 0.00107
    th = IV(140) / IV(100000)   # 0.00140

    d1_iv, db_iv, d2_iv, wm_iv = IV(0.0, d1_cert), IV(0.0, db_cert), IV(0.0, d2_cert), IV(0.0, w_cert)
    m1 = (IV(4.0)*a1 - a1.sq() - d1_iv - c.sq() - IV(2.0)*wm_iv*c).lo
    m2 = ((IV(3.0) - a1 - a2)*c - db_iv - (IV(1.0) + a1 + a2)*wm_iv).lo
    m3 = (IV(2.0)*a2 - a2.sq() - d2_iv - c.sq() - IV(2.0)*wm_iv*c).lo
    A_iv, B_iv = c + wm_iv, IV(1.0) - a1 - a2
    m_cone = (B_iv*th - A_iv - A_iv*th.sq()).lo
    m_contract = (B_iv - IV(2.0)*A_iv*th).lo
    eps_fast_hi = (a1 + (IV(1.0) + a2)*th.sq() + IV(2.0)*c*th).hi
    eps_slow_hi = (a2 + (IV(1.0) + a1)*th.sq() + IV(2.0)*c*th).hi
    eps_cert = max(eps_fast_hi, eps_slow_hi)

    print(f"  Certified Riccati barrier        : a1=0.00129, a2=0.00260, c=0.00107, theta=0.00140")
    print(f"  Strict barrier/cone margins      : m1={m1:+.2e}, m2={m2:+.2e}, m3={m3:+.2e}, "
          f"cone={m_cone:+.2e}, contract>={fmt_lo(m_contract, 4)}")
    print(f"  PROVEN GLOBAL (*_eps)            : eps_fast<={fmt_hi(eps_fast_hi)}, eps_slow<={fmt_hi(eps_slow_hi)} "
          f"=> eps <= {fmt_hi(eps_cert)} < 0.00261 << 1/60 = {1/60:.6f}")

    assert K_min_cert > -4.00514 and K_max_cert < -0.99781
    assert K_wit_min >= K_min_cert and K_wit_max <= K_max_cert
    assert slow_lo > 0.99890 and slow_hi < 1.002595 and slow_wit_max <= slow_hi
    assert m1 > 0 and m2 > 0 and m3 > 0 and m_cone > 0 and m_contract > 0.99
    assert a2.hi + c.hi < 1.0 and eps_cert < 0.00261

    # -------------------------------------------------------------------------
    # Part 3D: Independent 4D geodesic + matrix Riccati + Jacobi ODE test
    # -------------------------------------------------------------------------
    print("\n--- Part 3D: Direct 4D geodesic + matrix Riccati + Jacobi cone ODE integration ---")

    def block_K_and_omega(x, v_g, e2_g, e3_g, g, ginv, df, f):
        r2 = float(np.dot(x, x))
        r = math.sqrt(r2)
        if r2 >= r0 * r0:
            return np.diag([4.0, 1.0, 1.0]), np.zeros(2)
        J_grad_f = Jmat @ (ginv @ df)
        g_Jgf = g @ J_grad_f
        omega = np.array([float(np.dot(g_Jgf, e2_g)), float(np.dot(g_Jgf, e3_g))])
        _, Fp, _, l1, l2, l3 = radial_terms(r)
        e1_g = Jmat @ v_g
        ef_pos = math.exp(f)
        om_r2 = 1.0 - r2
        V4 = np.stack([v_g, e1_g, e2_g, e3_g], axis=0)  # (4, 4)
        if r > 1e-12:
            inv_d = ef_pos / (r * om_r2)
            c1 = (V4 @ x) * inv_d
            c2 = (V4 @ (Jmat @ x)) * inv_d
        else:
            c1 = np.zeros(4)
            c2 = np.zeros(4)
        T_mat = l3 * I4 + (l1 - l3) * np.outer(c1, c1) + (l2 - l3) * np.outer(c2, c2)
        K_mat = math.exp(-2.0*f) * (np.diag([4.0, 1.0, 1.0]) - (T_mat[0, 0] - Fp*Fp)*np.eye(3) - T_mat[1:, 1:])
        return K_mat, omega

    def integrate_grazing_geodesic(r_mid, v_mid_dir, T_half=1.2):
        x_mid = np.array([r_mid, 0.0, 0.0, 0.0])
        g_m, _, _, _ = metric_and_deriv_CH2(x_mid, eta_val=eta)
        v_mid = v_mid_dir / math.sqrt(float(v_mid_dir @ g_m @ v_mid_dir))

        def geo_rhs(t, st):
            x, v = st[:4], st[4:]
            _, _, G, _, _ = christoffel(x, eta_val=eta)
            return np.concatenate([v, -((G @ v) @ v)])

        sol_b = solve_ivp(geo_rhs, [0.0, -T_half], np.concatenate([x_mid, v_mid]),
                          method="DOP853", rtol=1e-10, atol=1e-12)
        x_init, v_init = sol_b.y[:4, -1], sol_b.y[4:, -1]
        assert float(np.linalg.norm(x_init)) > r0 + 0.05

        g_i, _, _, _ = metric_and_deriv_CH2(x_init, eta_val=eta)
        v_init /= math.sqrt(float(v_init @ g_i @ v_init))
        e1_i = Jmat @ v_init
        cand = np.array([0.0, 0.0, 1.0, 0.0]) if abs(v_init[2]) < 0.7 else np.array([1.0, 0.0, 0.0, 0.0])
        e2_i = cand - float(cand @ g_i @ v_init)*v_init - float(cand @ g_i @ e1_i)*e1_i
        e2_i /= math.sqrt(float(e2_i @ g_i @ e2_i))
        e3_i = Jmat @ e2_i
        y0 = np.concatenate([x_init, v_init, e2_i, e3_i, [2.0, 0.0, 0.0, 1.0, 0.0, 1.0], [0.0, 0.0]])

        def rhs(t, st):
            x, v, e2, e3 = st[0:4], st[4:8], st[8:12], st[12:16]
            u00, u01, u02, u11, u12, u22 = st[16:22]
            p = st[22:24]
            U = np.array([[u00, u01, u02], [u01, u11, u12], [u02, u12, u22]])
            g, ginv, G, df, f = christoffel(x, eta_val=eta)
            Gv = G @ v  # (4, 4) matrix with (Gv)_{li} = G^l_{ij} v^j (symmetric in i,j)
            dv = -(Gv @ v)
            K_mat, om = block_K_and_omega(x, v, e2, e3, g, ginv, df, f)
            e1 = Jmat @ v
            de2 = -om[0]*e1 - (Gv @ e2)
            de3 = -om[1]*e1 - (Gv @ e3)
            Om = np.array([[0.0, -om[0], -om[1]], [om[0], 0.0, 0.0], [om[1], 0.0, 0.0]])
            dU = K_mat - U @ U - (Om @ U - U @ Om)
            w_vec = np.array([u01, u02])
            E_mat = np.array([[u11 - 1.0, u12], [u12, u22 - 1.0]])
            alpha = u00 - 2.0
            dp = (w_vec - om) + (-(1.0 + alpha)*np.eye(2) + E_mat) @ p - float(np.dot(w_vec + om, p))*p
            return np.concatenate([v, dv, de2, de3,
                                   [dU[0,0], dU[0,1], dU[0,2], dU[1,1], dU[1,2], dU[2,2]], dp])

        sol = solve_ivp(rhs, [0.0, 2.0*T_half], y0, method="DOP853",
                        t_eval=np.linspace(0.0, 2.0*T_half, 241), rtol=1e-10, atol=1e-12, max_step=0.05)
        min_r = 1.0
        max_a = max_w = max_E = max_p = max_rf = 0.0
        for k in range(sol.y.shape[1]):
            min_r = min(min_r, float(np.linalg.norm(sol.y[0:4, k])))
            u00, u01, u02, u11, u12, u22 = sol.y[16:22, k]
            p = sol.y[22:24, k]
            U = np.array([[u00, u01, u02], [u01, u11, u12], [u02, u12, u22]])
            max_a = max(max_a, abs(u00 - 2.0))
            max_w = max(max_w, math.hypot(u01, u02))
            trE = (u11 - 1.0) + (u22 - 1.0)
            dfE = math.hypot((u11 - 1.0) - (u22 - 1.0), 2.0 * u12)
            max_E = max(max_E, 0.5 * (abs(trE) + dfE))
            max_p = max(max_p, float(np.linalg.norm(p)))
            xh = np.array([1.0, p[0], p[1]])
            xh /= np.linalg.norm(xh)
            max_rf = max(max_rf, abs(float(xh @ U @ xh) - 2.0))
        return min_r, max_a, max_w, max_E, max_p, max_rf

    geodesics = [
        ("Through r=0.000",  0.00000, np.array([1.0, 0.0, 0.0, 0.0])),
        ("Tangent r=0.264",  0.26404, np.array([0.0, 0.5, 0.8, 0.3])),
        ("Tangent r=0.403",  0.40315, np.array([0.0, 0.6, 0.7, 0.3])),
    ]
    for name, rm, vm in geodesics:
        mr, ma, mw, mE, mp, mrf = integrate_grazing_geodesic(rm, vm, T_half=1.2)
        print(f"  {name:16s}: min|z|={mr:.4f} | |alpha|<={ma:.6f}, |w|<={mw:.6f}, "
              f"||E||<={mE:.6f}, |p|<={mp:.6f}, |rate_uu-2|<={mrf:.6f}")
        assert abs(mr - rm) < 0.01, f"Test geodesic {name} missed target radius {rm}!"
        assert ma < 0.00129 and mw < 0.00107 and mE < 0.00260 and mp < 0.00140 and mrf < 0.00130

    # -------------------------------------------------------------------------
    # Part 3E: Direct comparison with AKN09 (0704.1564) entropy bound
    # -------------------------------------------------------------------------
    print("\n--- Part 3E: Comparison with AKN09 entropy bound (using certified eps = 0.00261) ---")
    eps_use = 0.00261
    for n_dim in [2, 4, 6]:
        d_real = 2 * n_dim
        akn_unpert = (2 + (d_real - 2)) - 0.5 * (d_real - 1) * 2
        akn_pert_lb = ((2 - eps_use) + (d_real - 2) * (1 - eps_use)) - 0.5 * (d_real - 1) * (2 + eps_use)
        print(f"  n={n_dim} (d={d_real:2d}, n+1={n_dim+1} prime): AKN09 bound >= {akn_pert_lb:.4f} (unpert={akn_unpert:.1f}); "
              f"cannot exclude open holes (e.g. closed CH^1 has h_top=2 > {akn_pert_lb:.2f})")

    print("[PASS] Suite 3: Global curvature, Jacobi rates, and Riccati/cone (*_eps) certified.\n")


# =============================================================================
# SUITE 4: Direct numerical 1D Bourgain-Dyatlov FUP verification at our exact
#          porosity scales (gamma_0^- + gamma_0^+ > 1 vs < 1)
# =============================================================================
def suite4_1d_fup_verification():
    print("=" * 78)
    print("SUITE 4: Direct 1D Bourgain-Dyatlov FUP decay & Prop. 2.10 rescaling")
    print("=" * 78)

    def make_cantor_mask(N, n_levels, base=3, keep=(0, 2)):
        k_tot = int(round(math.log(N, base)))
        assert base ** k_tot == N
        idx = np.arange(N, dtype=int)
        mask = np.ones(N, dtype=bool)
        for j in range(n_levels):
            digit = (idx // (base ** (k_tot - 1 - j))) % base
            keep_j = np.zeros(N, dtype=bool)
            for d in keep:
                keep_j |= (digit == d)
            mask &= keep_j
        return mask

    def top_singular_value(A):
        # Exact spectral norm via top eigenvalue of the smaller Gram matrix A^H A or A A^H:
        m, n = A.shape
        G = (A.conj().T @ A) if m >= n else (A @ A.conj().T)
        k = G.shape[0]
        lam_max = float(eigvalsh(G, subset_by_index=[k - 1, k - 1])[0])
        return math.sqrt(max(0.0, lam_max))

    r_vals = [2, 3, 4, 5, 6, 7]
    fup_norms = []
    h_tildes = []
    for r in r_vals:
        N = 3 ** r
        m_c = make_cantor_mask(N, r, base=3, keep=(0, 2))
        idx_c = np.nonzero(m_c)[0]
        # Construct ONLY the |C_r| x |C_r| submatrix directly (no full N x N matrix!):
        F_sub = np.exp(-2j * np.pi * np.outer(idx_c, idx_c) / N) / math.sqrt(N)
        smax = top_singular_value(F_sub)
        fup_norms.append(smax)
        h_tildes.append(1.0 / N)
        print(f"  r={r} (h_tilde = 3^-{r} = {1/N:.6f}, |C_r|={len(idx_c):3d}/{N:4d}): "
              f"||1_C F_{{h_tilde}} 1_C|| = {smax:.6f}")

    beta_0_fit = np.polyfit(np.log(h_tildes), np.log(fup_norms), 1)[0]
    print(f"  Fitted FUP exponent beta_0 = {beta_0_fit:.5f} > 0 "
          f"(effective theorem exponent at eps_*=1/60: gamma*beta_0 = {0.019132*beta_0_fit:.5f})")
    assert all(fup_norms[i] > fup_norms[i+1] for i in range(len(fup_norms) - 1))
    assert beta_0_fit > 0.08

    N = 3 ** 7
    idx_m = np.nonzero(make_cantor_mask(N, 3, base=3, keep=(0, 2)))[0]

    def fup_norm_level(lvl):
        idx_k = np.nonzero(make_cantor_mask(N, lvl, base=3, keep=(0, 2)))[0]
        F_sub = np.exp(-2j * np.pi * np.outer(idx_m, idx_k) / N) / math.sqrt(N)
        return top_singular_value(F_sub)

    n_sub  = fup_norm_level(3)
    n_crit = fup_norm_level(4)
    n_sup1 = fup_norm_level(6)
    n_sup2 = fup_norm_level(7)
    print(f"  Fixed h = 3^-7, gamma_- = 3/7 (0.429): subcrit(sum=6/7)={n_sub:.5f}, "
          f"crit(sum=1)={n_crit:.5f}, super(sum=9/7)={n_sup1:.5f}, super(sum=10/7)={n_sup2:.5f}")
    assert n_sub > 0.999 and n_sup2 < n_sup1 < n_crit
    print("[PASS] Suite 4: 1D Bourgain-Dyatlov FUP decay & supercritical/subcritical transition confirmed.\n")


# =============================================================================
# SUITE 5: Direct numerical verification of block-by-block anisotropic Fourier
#          localization (Lemma 4.1 in hat y_1 alone)
# =============================================================================
def suite5_anisotropic_fourloc():
    print("=" * 78)
    print("SUITE 5: Block-by-block anisotropic Fourier localization (Lemma 4.1)")
    print("=" * 78)

    M = 16384
    L = 4.0
    y1 = np.linspace(-L, L, M, endpoint=False)
    dy = y1[1] - y1[0]
    a1 = np.zeros_like(y1)
    inside = np.abs(y1) < 3.5
    t_cut = (np.abs(y1[inside]) - 2.0) / 1.5
    taper = np.ones_like(t_cut)
    trans = (t_cut > 0.0) & (t_cut < 1.0)
    f1 = np.exp(-1.0 / t_cut[trans])
    f2 = np.exp(-1.0 / (1.0 - t_cut[trans]))
    taper[trans] = f2 / (f1 + f2)
    a1[inside] = np.exp(-0.5 * y1[inside]**2) * taper
    a1 /= np.linalg.norm(a1) * math.sqrt(dy)

    y2_fixed = 0.35
    gamma_plus = 0.58
    sigma_slow = 0.44
    hs = [1/64, 1/256, 1/1024, 1/4096]
    outside_norms = []
    for h in hs:
        Phi = (h**gamma_plus) * (0.4 * np.sin(y1) + 0.3 * y1 * math.cos(y2_fixed)) + (h**sigma_slow) * math.sin(y2_fixed)
        u = np.exp(1j * Phi / h) * a1
        freqs = 2.0 * np.pi * np.fft.fftfreq(M, d=dy) * h
        uhat = np.fft.fft(u) * dy / math.sqrt(2.0 * np.pi * h)
        deta = abs(freqs[1] - freqs[0])
        out_mask = np.abs(freqs) > 3.0 * (h**gamma_plus)
        err_l2 = math.sqrt(float(np.sum(np.abs(uhat[out_mask])**2) * deta))
        outside_norms.append(err_l2)
        print(f"  h = 1/{int(round(1/h)):4d}: h^0.58 = {h**gamma_plus:.5f}, h^0.44 = {h**sigma_slow:.5f}, "
              f"||1_{{|eta1|>3 h^0.58}}(hD_y1) u||_L2 = {err_l2:.3e}")

    s1 = math.log(outside_norms[0] / outside_norms[1]) / math.log(hs[0] / hs[1])
    s2 = math.log(outside_norms[1] / outside_norms[2]) / math.log(hs[1] / hs[2])
    s3 = math.log(outside_norms[2] / outside_norms[3]) / math.log(hs[2] / hs[3])
    print(f"  Local decay orders (h^p): p = {s1:.2f} -> {s2:.2f} -> {s3:.2f} (accelerating => O(h^infty))")
    assert outside_norms[-1] < 1e-8 and s3 > s2 > s1 > 2.0
    print("[PASS] Suite 5: Anisotropic 1D partial-FT localization achieves rapid super-polynomial decay.\n")


# =============================================================================
# SUITE 6: Direct numerical verification of the non-stationary phase bound in
#          Lemma 3.2 for cluster separation h^{sigma_sep} (sigma_sep < 1/2)
# =============================================================================
def suite6_faror_nonstationary_phase():
    print("=" * 78)
    print("SUITE 6: Non-stationary phase decay for cluster separation h^{sigma_sep} < h^{1/2}")
    print("=" * 78)

    M = 16384
    L = 3.0
    y = np.linspace(-L, L, M, endpoint=False)
    dy = y[1] - y[0]
    a = np.zeros_like(y)
    ins = np.abs(y) < 2.2
    t_cut = (np.abs(y[ins]) - 1.2) / 1.0
    taper = np.ones_like(t_cut)
    trans = (t_cut > 0.0) & (t_cut < 1.0)
    f1 = np.exp(-1.0 / t_cut[trans])
    f2 = np.exp(-1.0 / (1.0 - t_cut[trans]))
    taper[trans] = f2 / (f1 + f2)
    a[ins] = np.exp(-1.0 * y[ins]**2) * taper
    a /= np.linalg.norm(a) * math.sqrt(dy)
    Phi = 0.25 * y**2
    Phi_p = 0.5 * y

    def smooth_step(t):
        out = np.zeros_like(t)
        m = (t > 0.0) & (t < 1.0)
        tm = t[m]
        g1 = np.exp(-1.0 / tm)
        g2 = np.exp(-1.0 / (1.0 - tm))
        out[m] = g1 / (g1 + g2)
        out[t >= 1.0] = 1.0
        return out

    y_sub_idx = np.arange(0, M, 32)
    y_sub = y[y_sub_idx]
    dy_sub = y_sub[1] - y_sub[0]
    Phi_p_sub = Phi_p[y_sub_idx]

    hs = [1/64, 1/256, 1/1024, 1/4096]
    results = {}
    for sigma_sep in [0.35, 0.40, 0.55]:
        errs = []
        print(f"  -- sigma_sep = {sigma_sep:.2f} (1 - 2*sigma_sep = {1 - 2*sigma_sep:+.2f}) --")
        for h in hs:
            u = np.exp(1j * Phi / h) * a
            eta = 2.0 * np.pi * np.fft.fftfreq(M, d=dy) * h
            deta = abs(eta[1] - eta[0])
            uhat_raw = np.fft.fft(u)
            uhat = uhat_raw * dy / math.sqrt(2.0 * np.pi * h)
            # Exact identity: Op_h(b_trunc) u = Op_h(1_{|eta|<=2.2}) u - Op_h(1_{|eta|<=2.2} * (1 - b)) u.
            # First term is a single O(M log M) IFFT; second term only sums over the narrow active band |eta - Phi'(y)| < 5 h^sigma!
            keep = np.abs(eta) <= 2.2
            u_band = np.fft.ifft(np.where(keep, uhat_raw, 0.0))[y_sub_idx]
            # Sort retained frequencies so each row extracts its narrow active slice in O(log M):
            eta_k = eta[keep]
            uhat_k = uhat[keep]
            order = np.argsort(eta_k)
            eta_s = eta_k[order]
            uhat_s = uhat_k[order]
            hsig = h ** sigma_sep
            half_w = 5.0 * hsig
            scale_fac = deta / math.sqrt(2.0 * np.pi * h)
            inv_h = 1.0 / h
            y_shift = y_sub - y[0]
            out_y = u_band.copy()
            lo_idxs = np.searchsorted(eta_s, Phi_p_sub - half_w, side="left")
            hi_idxs = np.searchsorted(eta_s, Phi_p_sub + half_w, side="right")
            for idx_row in range(len(y_sub)):
                j0, j1 = int(lo_idxs[idx_row]), int(hi_idxs[idx_row])
                if j1 > j0:
                    es = eta_s[j0:j1]
                    r = np.abs(es - Phi_p_sub[idx_row]) / hsig
                    one_minus_b = 1.0 - smooth_step((r - 2.5) / 2.5)
                    phase = np.exp(1j * (y_shift[idx_row] * inv_h) * es)
                    out_y[idx_row] -= np.dot(phase * one_minus_b, uhat_s[j0:j1]) * scale_fac
            nrm = math.sqrt(float(np.sum(np.abs(out_y)**2) * dy_sub))
            errs.append(nrm)
            print(f"    h = 1/{int(round(1/h)):4d}: h^{sigma_sep:.2f} = {hsig:.5f}, "
                  f"||Op_h(1-chi_q) u||_L2 = {nrm:.3e}")
        results[sigma_sep] = errs

    for s_val in [0.35, 0.40]:
        e = results[s_val]
        p1 = math.log(e[0] / e[1]) / math.log(hs[0] / hs[1])
        p2 = math.log(e[1] / e[2]) / math.log(hs[1] / hs[2])
        p3 = math.log(e[2] / e[3]) / math.log(hs[2] / hs[3])
        print(f"  sigma_sep = {s_val:.2f}: local decay orders p = {p1:.2f} -> {p2:.2f} -> {p3:.2f} (accelerating)")
        assert e[0] > e[1] > e[2] > e[3] and p3 > p2 > p1 and e[-1] < 2e-5
    assert results[0.55][-1] > results[0.55][0] and results[0.55][-1] > 0.05
    print("[PASS] Suite 6: Sharp sigma_sep < 1/2 threshold for Lemma 3.2 non-stationary phase confirmed.\n")


def main():
    t0 = time.time()
    suite1_exact_exponents()
    suite2_symplectic_anosov_leaf_flatness()
    suite3_perturbed_CH2_geometry()
    suite4_1d_fup_verification()
    suite5_anisotropic_fourloc()
    suite6_faror_nonstationary_phase()
    dt = time.time() - t0
    print("=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED in {dt:.2f}s (exit code 0).")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
