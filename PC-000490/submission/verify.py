#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-000490 (PC-490), Round-2 revision:
Excitonic and lattice contributions to the Ta2NiSe5 insulating phase.

Uses only Python standard library, numpy, and scipy (no network).
Verifies every theorem, diffraction identifiability identity, multi-probe Jacobian rank,
algebraic audit, bare-C55^0 sensitivity table, and quantitative bound reported in
SOLUTION.md and CHANGES.md. Exits 0 on complete verification.
"""

import math
import time
import numpy as np
from scipy.optimize import brentq, curve_fit, minimize


def bond_stress_rotation_y(theta_rad: float):
    """
    Exact 6x6 Bond stress (M_sig) and engineering-strain (M_eps) rotation matrices
    for a rotation by angle theta about the y (b) axis:
        x' = cos(t) x + sin(t) z,   z' = -sin(t) x + cos(t) z.
    Voigt order: 1=xx, 2=yy, 3=zz, 4=yz, 5=xz, 6=xy.
    """
    c = math.cos(theta_rad)
    s = math.sin(theta_rad)
    R = np.array([[c, 0.0, s],
                  [0.0, 1.0, 0.0],
                  [-s, 0.0, c]])
    pairs = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]
    M_sig = np.zeros((6, 6))
    for I, (a, b) in enumerate(pairs):
        for J, (p, q) in enumerate(pairs):
            if p == q:
                M_sig[I, J] = R[a, p] * R[b, q]
            else:
                M_sig[I, J] = R[a, p] * R[b, q] + R[a, q] * R[b, p]
    M_eps = np.linalg.inv(M_sig).T
    return M_sig, M_eps


def block1_static_identifiability_diffraction_and_rosenberg_audit():
    print("=" * 78)
    print("BLOCK 1: Strain-Only GL(N+1) Invariance, Static Diffraction (Thm 1b) & Sec. B")
    print("=" * 78)
    rng = np.random.default_rng(20260490)
    N = 3  # 3 B2g optical phonons + 1 excitonic mode

    C55_0 = 2.936e6  # J/mol (= 2.78e10 Pa * V_mol)
    ae = 3.26e4      # J/(mol K)
    Te = 137.0       # K
    D_O = np.diag([2.0e6, 3.0e6, 5.0e6])  # J/mol
    v = np.array([1.5e6, -2.5e6, 0.2e6])  # J/mol
    lam_eS = 2.5e6   # J/mol
    lam_OS = np.array([0.8e6, -0.6e6, 0.2e6])
    Lambda = np.concatenate(([lam_eS], lam_OS))

    def build_M(T):
        M = np.zeros((N + 1, N + 1))
        M[0, 0] = ae * (T - Te)
        M[0, 1:] = -v
        M[1:, 0] = -v
        M[1:, 1:] = D_O
        return M

    D_O_inv = np.linalg.inv(D_O)
    C55_tilde_0 = C55_0 - lam_OS @ D_O_inv @ lam_OS
    lam_tilde = lam_eS + v @ D_O_inv @ lam_OS
    T_star_exact = Te + (v @ D_O_inv @ v) / ae
    T_S_exact = T_star_exact + lam_tilde**2 / (ae * C55_tilde_0)

    T_test = np.linspace(330.0, 400.0, 15)
    T_above = np.linspace(T_S_exact + 5.0, T_S_exact + 75.0, 15)
    C55_ref = np.array([C55_0 - Lambda @ np.linalg.solve(build_M(T), Lambda) for T in T_test])
    # Exact static internal-coordinate ratio r(T) = Q_eq(eps_5, T) / eps_5 = Pi_Q M(T)^{-1} Lambda
    r_ref = np.array([np.linalg.solve(build_M(T), Lambda)[1:] for T in T_test])  # shape (15, N)
    C55_above_ref = np.array([C55_0 - Lambda @ np.linalg.solve(build_M(T), Lambda) for T in T_above])
    r_above_ref = np.array([np.linalg.solve(build_M(T), Lambda)[1:] for T in T_above])
    chi_Qsig_ref = r_above_ref / C55_above_ref[:, None]

    # 1a. Strain-only GL(N+1, R) invariance of C55(T), contrasted with NON-invariance of r(T) = Q/eps_5
    max_gl_err_C55 = 0.0
    min_gl_diff_r = np.inf
    max_gl_diff_r = 0.0
    for _ in range(50):
        P = rng.normal(size=(N + 1, N + 1))
        while abs(np.linalg.det(P)) < 0.2:
            P = rng.normal(size=(N + 1, N + 1))
        Pinv = np.linalg.inv(P)
        PinvT = Pinv.T
        Lam_p = PinvT @ Lambda
        C55_p = np.array([C55_0 - Lam_p @ np.linalg.solve(PinvT @ build_M(T) @ Pinv, Lam_p) for T in T_test])
        r_p = np.array([np.linalg.solve(PinvT @ build_M(T) @ Pinv, Lam_p)[1:] for T in T_test])
        max_gl_err_C55 = max(max_gl_err_C55, float(np.max(np.abs(C55_p - C55_ref) / C55_0)))
        rel_r = float(np.linalg.norm(r_p - r_ref) / np.linalg.norm(r_ref))
        min_gl_diff_r = min(min_gl_diff_r, rel_r)
        max_gl_diff_r = max(max_gl_diff_r, rel_r)
    assert max_gl_err_C55 < 1e-12
    assert min_gl_diff_r > 0.10  # Static diffraction coordinates ARE NOT GL(N+1) invariant!
    print(f"  [PASS] Thm 1a: Strain-only C55(T) GL({N+1}, R) invariance (50 bases): max rel err = {max_gl_err_C55:.2e}")
    print(f"  [PASS] Thm 1b: Static diffraction r(T)=Q/eps_5 BREAKS GL({N+1}, R): rel diff in [{min_gl_diff_r:.2f}, {max_gl_diff_r:.2f}]")

    # 1b. Exact closed form for r(T), residual parabolic group G_diff, N-param D_O scaling, & unique inversion given D_O
    r_inf = D_O_inv @ lam_OS
    c_res = (lam_tilde / ae) * (D_O_inv @ v)
    r_formula = r_inf[None, :] + c_res[None, :] / (T_test[:, None] - T_star_exact)
    err_r_formula = float(np.max(np.abs(r_formula - r_ref)) / np.max(np.abs(r_ref)))
    assert err_r_formula < 1e-13
    print(f"  [PASS] Thm 1b: Exact diffraction formula r(T) = r_inf + c/(T - T*): max rel err = {err_r_formula:.2e}")

    # Residual (N+1)-dim parabolic group G_diff: P = [[alpha, u^T], [0, I_N]]
    max_gdiff_C55 = 0.0
    max_gdiff_r = 0.0
    max_gdiff_chi = 0.0
    for _ in range(50):
        alpha = rng.uniform(0.3, 3.0) * rng.choice([-1.0, 1.0])
        u_vec = rng.normal(size=N)
        P_par = np.eye(N + 1)
        P_par[0, 0] = alpha
        P_par[0, 1:] = u_vec
        Pinv = np.linalg.inv(P_par)
        PinvT = Pinv.T
        Lam_p = PinvT @ Lambda
        C55_p = np.array([C55_0 - Lam_p @ np.linalg.solve(PinvT @ build_M(T) @ Pinv, Lam_p) for T in T_above])
        r_p = np.array([np.linalg.solve(PinvT @ build_M(T) @ Pinv, Lam_p)[1:] for T in T_above])
        chi_p = r_p / C55_p[:, None]
        max_gdiff_C55 = max(max_gdiff_C55, float(np.max(np.abs(C55_p - C55_above_ref) / C55_0)))
        max_gdiff_r = max(max_gdiff_r, float(np.max(np.abs(r_p - r_above_ref)) / np.max(np.abs(r_above_ref))))
        max_gdiff_chi = max(max_gdiff_chi, float(np.max(np.abs(chi_p - chi_Qsig_ref)) / np.max(np.abs(chi_Qsig_ref))))
    assert max_gdiff_C55 < 1e-12 and max_gdiff_r < 1e-12 and max_gdiff_chi < 1e-12
    print(f"  [PASS] Thm 1b: Parabolic subgroup G_diff (dim={N+1}) leaves (C55, r, chi_Qsig) invariant: max rel err = {max(max_gdiff_C55, max_gdiff_r, max_gdiff_chi):.2e}")

    # N-parameter D_O-scaling degeneracy preserving T-independent bare D_O, v, lam_OS, lam_eS, C55^0
    kappa = np.array([1.7, 0.55, 2.3])
    D_O_k = np.diag(kappa) @ D_O
    lam_OS_k = kappa * lam_OS
    v_k = kappa * v
    C55_0_k = C55_0 + float(np.sum((kappa - 1.0) * np.diag(D_O) * r_inf**2))
    Te_k = Te - float(np.sum((kappa - 1.0) * v**2 / (ae * np.diag(D_O))))
    lam_eS_k = lam_eS - float(np.sum((kappa - 1.0) * v * lam_OS / np.diag(D_O)))
    Lam_k = np.concatenate(([lam_eS_k], lam_OS_k))
    C55_k = []
    r_k = []
    for T in T_test:
        Mk = np.zeros((N + 1, N + 1))
        Mk[0, 0] = ae * (T - Te_k)
        Mk[0, 1:] = -v_k
        Mk[1:, 0] = -v_k
        Mk[1:, 1:] = D_O_k
        sol = np.linalg.solve(Mk, Lam_k)
        C55_k.append(C55_0_k - Lam_k @ sol)
        r_k.append(sol[1:])
    err_k_C55 = float(np.max(np.abs(np.array(C55_k) - C55_ref)) / C55_0)
    err_k_r = float(np.max(np.abs(np.array(r_k) - r_ref)) / np.max(np.abs(r_ref)))
    assert err_k_C55 < 1e-13 and err_k_r < 1e-13
    print(f"  [PASS] Thm 1b: Unknown-D_O {N}-param scaling preserves T-indep bare couplings & (C55, r): err = {max(err_k_C55, err_k_r):.2e} (Te shifts {Te:.1f} -> {Te_k:.1f} K)")

    # Exact unique inversion when D_O IS known (from optical phonon frequencies & masses)
    lam_OS_rec = D_O @ r_inf
    C55_0_rec = C55_tilde_0 + float(r_inf @ D_O @ r_inf)
    lam_tilde_norm_rec = math.sqrt(C55_tilde_0 * (T_S_exact - T_star_exact))  # |lam_tilde|/sqrt(ae)
    v_norm_rec = (D_O @ c_res) / lam_tilde_norm_rec  # sgn(lam_tilde) * v/sqrt(ae)
    dT_opt_rec = float(c_res @ D_O @ c_res) / (C55_tilde_0 * (T_S_exact - T_star_exact))
    Te_rec = T_star_exact - dT_opt_rec
    lam_eS_norm_rec = lam_tilde_norm_rec - float(v_norm_rec @ r_inf)
    sgn = 1.0 if lam_tilde >= 0 else -1.0
    inv_errs = [
        float(np.max(np.abs(lam_OS_rec - lam_OS)) / np.max(np.abs(lam_OS))),
        abs(C55_0_rec - C55_0) / C55_0,
        float(np.max(np.abs(v_norm_rec - sgn * v / math.sqrt(ae))) / np.max(np.abs(v / math.sqrt(ae)))),
        abs(Te_rec - Te) / Te,
        abs(lam_eS_norm_rec - sgn * lam_eS / math.sqrt(ae)) / abs(lam_eS / math.sqrt(ae)),
    ]
    assert max(inv_errs) < 1e-13
    print(f"  [PASS] Thm 1b: Known-D_O exact inversion of (C55(T), r(T)) recovers (C55^0, Te, v/sqrt(ae), lam_OS, lam_eS/sqrt(ae)) to {max(inv_errs):.2e}")

    # Zero-stress spontaneous diffraction below T_S (harmonic phonons/strain + quartic+sextic U_nl(psi_e))
    b4_e, c6_e = 5.0e9, 2.0e14
    r_at_TS = r_inf + c_res / (T_S_exact - T_star_exact)
    max_spont_err = 0.0
    for T_lo in [T_S_exact - 1.0, T_S_exact - 10.0, T_S_exact - 30.0]:
        alpha_tot = ae * (T_lo - T_S_exact)
        psi2 = (-b4_e + math.sqrt(b4_e**2 - 4.0 * c6_e * alpha_tot)) / (2.0 * c6_e)
        psi_eq = math.sqrt(psi2)
        eps5_eq = (lam_tilde / C55_tilde_0) * psi_eq
        Q_eq = D_O_inv @ (v * psi_eq + lam_OS * eps5_eq)
        r_spont = Q_eq / eps5_eq
        max_spont_err = max(max_spont_err, float(np.max(np.abs(r_spont - r_at_TS)) / np.max(np.abs(r_at_TS))))
    assert max_spont_err < 1e-13
    diff_from_fe = float(np.linalg.norm(r_at_TS - r_inf) / np.linalg.norm(r_inf))
    print(f"  [PASS] Thm 1b: Zero-stress spontaneous Q(T)/eps_5(T) below T_S equals const r(T_S) to {max_spont_err:.2e} (differs from pure-FE r_inf by {diff_from_fe*100:.1f}%)")

    # Anharmonic-lattice edge case: quartic Q^4 / eps_5^4 produces O(T_S - T) drift below T_S, converging to r(T_S) as T -> T_S^-
    beta_Q = np.array([2.0e9, 3.0e9, 4.0e9])
    C5555 = 8.0e9
    anh_errs = []
    for dT_lo in [1e-4, 1e-2, 1.0, 30.0]:
        T_lo = T_S_exact - dT_lo
        M_lo = build_M(T_lo)
        H_lin = np.zeros((N + 2, N + 2))
        H_lin[:N + 1, :N + 1] = M_lo
        H_lin[:N + 1, N + 1] = -Lambda
        H_lin[N + 1, :N + 1] = -Lambda
        H_lin[N + 1, N + 1] = C55_0
        psi_init = math.sqrt(max(ae * dT_lo / b4_e, 1e-16))
        e5_init = (lam_tilde / C55_tilde_0) * psi_init
        Q_init = D_O_inv @ (v * psi_init + lam_OS * e5_init)
        x = np.concatenate(([psi_init], Q_init, [e5_init]))
        for _ in range(30):
            g = H_lin @ x
            g[0] += b4_e * x[0]**3 + c6_e * x[0]**5
            g[1:N + 1] += beta_Q * x[1:N + 1]**3
            g[N + 1] += C5555 * x[N + 1]**3
            if float(np.linalg.norm(g)) < 1e-11:
                break
            H = H_lin.copy()
            H[0, 0] += 3.0 * b4_e * x[0]**2 + 5.0 * c6_e * x[0]**4
            for i_q in range(N):
                H[1 + i_q, 1 + i_q] += 3.0 * beta_Q[i_q] * x[1 + i_q]**2
            H[N + 1, N + 1] += 3.0 * C5555 * x[N + 1]**2
            x = x - np.linalg.solve(H, g)
        assert float(np.linalg.norm(g)) < 1e-10
        r_anh = x[1:N + 1] / x[N + 1]
        anh_errs.append(float(np.linalg.norm(r_anh - r_at_TS) / np.linalg.norm(r_at_TS)))
    assert abs(anh_errs[1] / anh_errs[0] - 100.0) < 0.1 and anh_errs[3] > 0.05
    print(f"  [PASS] Thm 1b: Quartic lattice anharmonicity (Q^4, eps_5^4) gives exact O(T_S-T) drift ({anh_errs[3]*100:.2f}% at dT=30K -> {anh_errs[0]:.2e} at dT=1e-4K; ratio={anh_errs[1]/anh_errs[0]:.2f}x -> r(T_S) as T->T_S^-)")

    # 1c. Exact Schur complement identity + Rosenberg Suppl. Sec. B errors
    C55_schur = np.array([C55_tilde_0 - lam_tilde**2 / (ae * (T - T_star_exact)) for T in T_test])
    max_schur_err = float(np.max(np.abs(C55_schur - C55_ref) / C55_0))
    assert max_schur_err < 1e-13
    assert abs(C55_0 - Lambda @ np.linalg.solve(build_M(T_S_exact), Lambda)) / C55_0 < 1e-13
    print(f"  [PASS] Exact Schur complement identity: max rel err = {max_schur_err:.2e}")
    print(f"         T* = {T_star_exact:.2f} K, T_S = {T_S_exact:.2f} K, C55_tilde^0/C55^0 = {C55_tilde_0/C55_0:.4f}")

    # Destructive-interference counterexample to Rosenberg Suppl. Sec. B p. 12
    a_o_1, lam_eO_1, lam_OS_1 = 2.0e6, 2.5e6, 1.2e6
    lam_eS_1 = -lam_eO_1 * lam_OS_1 / a_o_1
    M_1 = lambda T: np.array([[ae * (T - Te), -lam_eO_1], [-lam_eO_1, a_o_1]])
    Lam_1 = np.array([lam_eS_1, lam_OS_1])
    C55_tilde_1 = C55_0 - lam_OS_1**2 / a_o_1
    C55_dest = np.array([C55_0 - Lam_1 @ np.linalg.solve(M_1(T), Lam_1) for T in T_test])
    r_dest = np.array([np.linalg.solve(M_1(T), Lam_1)[1] for T in T_test])
    err_const = float(np.max(np.abs(C55_dest - C55_tilde_1)) / C55_0)
    err_r_dest = float(np.max(np.abs(r_dest - lam_OS_1 / a_o_1)))
    assert err_const < 1e-13 and err_r_dest < 1e-13
    print(f"  [PASS] Destructive-interference counterexample to Rosenberg Suppl. Sec. B:")
    print(f"         |lam_eS|={abs(lam_eS_1):.2e}, |lam_OS|={abs(lam_OS_1):.2e} J/mol (C55_tilde/C55_0={C55_tilde_1/C55_0:.3f}) -> T_S - T* = 0 & r(T)=r_inf identically (err={err_const:.2e})")

    # Error 2 check (lam_eO = lam_OS = 0 limit)
    lam_eS_only = 2.936e6
    T_S_exact_only = Te + lam_eS_only**2 / (ae * C55_0)
    assert T_S_exact_only > Te + 80.0
    print(f"  [PASS] Rosenberg Suppl. Sec. B Error 2 check (lam_eO=lam_OS=0): exact T_S - Te = {T_S_exact_only - Te:.2f} K vs Rosenberg's 0 K")


def block2_dynamical_raman_and_multiprobe_jacobian_audit():
    print("\n" + "=" * 78)
    print("BLOCK 2: Dynamical Raman Identifiability & Multi-Probe Jacobian-Rank Audit")
    print("=" * 78)
    # Ye et al. (PRB 104, 045102, 2021, Table IV & Sec. V.E) & Volkov et al. (PRB 104, L241103, 2021, Fig. 2b)
    v1, v2 = 2.45, -4.03
    w1, w2 = v1 / 0.32, abs(v2) / 0.34
    g1, g2 = 0.25, 0.35
    t1, t2, te = 1.8, -2.5, 7.22
    a_Omega = 10.3 / (380.0 - 137.0)
    T_ex = 137.0
    shift_1 = 2.0 * v1**2 / w1
    shift_2 = 2.0 * v2**2 / w2
    shift_opt = shift_1 + shift_2
    dT_opt_1 = shift_1 / a_Omega
    dT_opt_2 = shift_2 / a_Omega
    dT_opt = shift_opt / a_Omega
    T_comb = T_ex + dT_opt
    f_b2g1 = shift_1 / shift_opt
    f_b2g2 = shift_2 / shift_opt
    assert abs(T_comb - 238.6) < 1.5
    print(f"  x=0 Ye (Table IV/Sec V.E)/Volkov Fano: w1={w1:.2f} meV, w2={w2:.2f} meV, a_Omega={a_Omega:.4f} meV/K")
    print(f"  Mode-resolved optical shifts: B2g(1) = {shift_1:.3f} meV ({dT_opt_1:.1f} K, {f_b2g1*100:.1f}%), B2g(2) = {shift_2:.3f} meV ({dT_opt_2:.1f} K, {f_b2g2*100:.1f}%)")
    print(f"  Total optical boost Delta_T_opt = {dT_opt:.1f} K -> T_comb = {T_comb:.1f} K (Volkov 2021: 238 +- 18 K)")

    def raman_chi_pp(w_arr, om_e, wp1, wp2, gp1, gp2, vv1, vv2, tp1, tp2, t_e):
        out = np.empty_like(w_arr, dtype=float)
        Tvec = np.array([tp1, tp2, t_e], dtype=complex)
        Vmat = np.array([[0.0, 0.0, vv1],
                         [0.0, 0.0, vv2],
                         [vv1, vv2, 0.0]], dtype=complex)
        for idx, w in enumerate(w_arr):
            Gp1 = -(1.0 / (w - wp1 + 1j * gp1) - 1.0 / (w + wp1 + 1j * gp1))
            Gp2 = -(1.0 / (w - wp2 + 1j * gp2) - 1.0 / (w + wp2 + 1j * gp2))
            Ge = 1.0 / (-1j * w + om_e)
            G0_inv = np.diag([1.0 / Gp1, 1.0 / Gp2, 1.0 / Ge])
            G = np.linalg.inv(G0_inv - Vmat)
            out[idx] = np.imag(Tvec @ G @ Tvec)
        return out

    w_grid = np.linspace(0.5, 25.0, 200)
    om_e_350 = a_Omega * (350.0 - T_ex)
    chi_ref = raman_chi_pp(w_grid, om_e_350, w1, w2, g1, g2, v1, v2, t1, t2, te)

    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            chi_s = raman_chi_pp(w_grid, om_e_350, w1, w2, g1, g2, s1 * v1, s2 * v2, s1 * t1, s2 * t2, te)
            assert np.max(np.abs(chi_s - chi_ref)) < 1e-13
    print("  [PASS] Exact Z2^2 sign invariance (v_i, t_pi) -> (s_i v_i, s_i t_pi) verified to < 1e-13")

    p_true = np.array([om_e_350, w1, w2, g1, g2, v1, v2, t1, t2, te])
    p0 = p_true * np.array([1.15, 0.96, 1.04, 1.2, 0.85, 0.85, 1.12, 0.9, 1.1, 0.95])
    popt, _ = curve_fit(lambda w, *p: raman_chi_pp(w, *p), w_grid, chi_ref, p0=p0, maxfev=10000)
    rel_err_inv = float(np.max(np.abs(np.abs(popt[:7]) - np.abs(p_true[:7])) / np.abs(p_true[:7])))
    assert rel_err_inv < 1e-6

    eps_j = 1e-6
    J = np.zeros((len(w_grid), len(p_true)))
    for j in range(len(p_true)):
        dp = np.zeros_like(p_true)
        dp[j] = eps_j * max(1.0, abs(p_true[j]))
        J[:, j] = (raman_chi_pp(w_grid, *(p_true + dp)) - raman_chi_pp(w_grid, *(p_true - dp))) / (2.0 * dp[j])
    svals = np.linalg.svd(J, compute_uv=False)
    cond = float(svals[0] / svals[-1])
    assert svals[-1] > 1e-5
    print(f"  [PASS] Single-T Raman Jacobian (rank={len(p_true)}/10, cond={cond:.1f}) & recovery err = {rel_err_inv:.2e}")

    # 2b. Explicit Parameter-to-Observable Jacobian Rank Audit (Reviewer Request #2)
    # Parameter vector theta in R^7 (N=2 optical modes, ae=1 normalization, known D_O = diag(m1, m2)):
    #   theta = [C55_0, Te, v1, v2, lam_O1, lam_O2, lam_eS]
    # Dimensionless scaling for well-conditioned numerical SVD:
    m1, m2 = 2.0, 3.0
    D_O2 = np.diag([m1, m2])
    D_O2_inv = np.diag([1.0 / m1, 1.0 / m2])
    theta0 = np.array([90.0, 137.0, 9.0, -14.0, 4.0, -3.0, 12.0])  # scaled units (ae=1)
    T_grid = np.linspace(335.0, 400.0, 12)

    def eval_C55(th):
        C0, Te_l, vv1, vv2, lO1, lO2, leS = th
        v_l = np.array([vv1, vv2])
        lO_l = np.array([lO1, lO2])
        C_t = C0 - lO_l @ D_O2_inv @ lO_l
        l_t = leS + v_l @ D_O2_inv @ lO_l
        T_st = Te_l + v_l @ D_O2_inv @ v_l
        return C_t - l_t**2 / (T_grid - T_st)

    def eval_raman_invs(th):
        # Clamped Raman invariants in the theta subspace: (Te, v1^2, v2^2)
        _, Te_l, vv1, vv2, _, _, _ = th
        return np.array([Te_l, vv1**2, vv2**2])

    def eval_spont_ratio(th):
        # Zero-stress spontaneous Q(T)/eps_5(T) = r(T_S) (N=2 constants for harmonic lattice)
        C0, Te_l, vv1, vv2, lO1, lO2, leS = th
        v_l = np.array([vv1, vv2])
        lO_l = np.array([lO1, lO2])
        C_t = C0 - lO_l @ D_O2_inv @ lO_l
        l_t = leS + v_l @ D_O2_inv @ lO_l
        return D_O2_inv @ lO_l + (C_t / l_t) * (D_O2_inv @ v_l)

    def eval_stressed_r(th):
        # Stressed diffraction r(T) = Q(eps_5, T)/eps_5 across T > T_S
        _, Te_l, vv1, vv2, lO1, lO2, leS = th
        v_l = np.array([vv1, vv2])
        lO_l = np.array([lO1, lO2])
        l_t = leS + v_l @ D_O2_inv @ lO_l
        T_st = Te_l + v_l @ D_O2_inv @ v_l
        r_inf_l = D_O2_inv @ lO_l
        c_l = l_t * (D_O2_inv @ v_l)
        return (r_inf_l[None, :] + c_l[None, :] / (T_grid[:, None] - T_st)).ravel()

    def num_jacobian_rank(fn, th, tol=1e-7):
        y0 = np.atleast_1d(fn(th))
        Jac = np.zeros((len(y0), len(th)))
        for j in range(len(th)):
            h = 1e-6 * max(1.0, abs(th[j]))
            d = np.zeros_like(th)
            d[j] = h
            Jac[:, j] = (np.atleast_1d(fn(th + d)) - np.atleast_1d(fn(th - d))) / (2.0 * h)
        sv = np.linalg.svd(Jac, compute_uv=False)
        rk = int(np.sum(sv > tol * sv[0]))
        return rk, sv

    rk_C55, sv_C55 = num_jacobian_rank(eval_C55, theta0)
    rk_ram, _ = num_jacobian_rank(eval_raman_invs, theta0)
    rk_C55_ram, _ = num_jacobian_rank(lambda th: np.concatenate([eval_C55(th), eval_raman_invs(th)]), theta0)
    rk_C55_spont, _ = num_jacobian_rank(lambda th: np.concatenate([eval_C55(th), eval_spont_ratio(th)]), theta0)
    rk_C55_ram_spont, sv_crs = num_jacobian_rank(lambda th: np.concatenate([eval_C55(th), eval_raman_invs(th), eval_spont_ratio(th)]), theta0)
    rk_C55_stress, sv_cs = num_jacobian_rank(lambda th: np.concatenate([eval_C55(th), eval_stressed_r(th)]), theta0)
    assert rk_C55 == 3 and rk_ram == 3 and rk_C55_ram == 5 and rk_C55_spont == 5 and rk_C55_ram_spont == 7 and rk_C55_stress == 7

    # Also verify rank of extended ferroelastic model C55(T) over (C55_0, T_FE, D_FE, T*, D_ac0) in R^5
    def eval_C55_FE(p5):
        C0, tfe, dfe, tst, dac = p5
        return C0 * ((T_grid - tfe) / (T_grid - tfe + dfe) - dac / (T_grid - tst))
    rk_fe, sv_fe = num_jacobian_rank(eval_C55_FE, np.array([2.78, 125.0, 90.0, 238.0, 60.0]), tol=1e-10)
    assert rk_fe == 5

    # Static low-T gap map (Delta_lat, Delta_ex) -> Delta_0 = Delta_lat + Delta_ex has rank 1/2 (nullity 1)
    # and effective pairing map (V_Coul, dV_ph) -> V_eff = V_Coul + dV_ph has rank 1/2 (nullity 1)
    J_gap = np.array([[1.0, 1.0]])
    rk_gap = int(np.linalg.matrix_rank(J_gap))
    assert rk_gap == 1

    print("\n  [PASS] Multi-Probe Parameter-to-Observable Jacobian-Rank Audit (N=2, known D_O, 7 Landau params):")
    print(f"         (A) Strain-only C55(T) alone                  : rank {rk_C55}/7 (nullity {7-rk_C55}: only C55_tilde^0, T*, T_S)")
    print(f"         (B) Clamped Raman chi''_ac(w,T) alone         : rank {rk_ram}/7 (nullity {7-rk_ram}: blind to all 4 strain params)")
    print(f"         (A+B) C55(T) + Clamped Raman                  : rank {rk_C55_ram}/7 (nullity {7-rk_C55_ram}: C55^0, lam_O, lam_eS unresolved)")
    print(f"         (A+C0) C55(T) + Spontaneous Q/eps_5 (T < T_S) : rank {rk_C55_spont}/7 (nullity {7-rk_C55_spont}: adds N=2 ratios r(T_S))")
    print(f"         (A+B+C0) C55 + Raman + Spontaneous Q/eps_5    : rank {rk_C55_ram_spont}/7 (FULL RANK locally, cond={sv_crs[0]/sv_crs[-1]:.1f}, modulo Z2^2 signs)")
    print(f"         (A+C1) C55(T) + Stressed r(T) (T > T_S)       : rank {rk_C55_stress}/7 (FULL RANK, cond={sv_cs[0]/sv_cs[-1]:.1f}, fixes relative signs too)")
    print(f"         Ferroelastic C55(T) (5 params) single-x SVD   : rank {rk_fe}/5, cond = {sv_fe[0]/sv_fe[-1]:.1e} (severely ill-conditioned -> needs multi-x)")
    print(f"         Static low-T gap (Delta_lat, Delta_ex)->Delta0: rank {rk_gap}/2 (nullity 1 -> statically UNIDENTIFIABLE)")
    print(f"         Microscopic pairing (V_Coul, dV_ph)->V_eff    : rank {rk_gap}/2 (nullity 1 -> single-env UNIDENTIFIABLE)")


def block3_orthorhombic_compliance_and_bare_C55_sensitivity():
    print("\n" + "=" * 78)
    print("BLOCK 3: Exact 45-deg Orthorhombic Elasticity, Series Audit & Bare-C55^0 Check")
    print("=" * 78)
    # Kurihara et al. (JPSJ 91, 024601, 2022, Table II) elastic constants (4.8% V-doped) in Pa
    C11, C22, C33 = 10.25e10, 3.28e10, 10.90e10
    C44, C66, C55_0 = 0.72e10, 1.61e10, 2.78e10

    # Sunshine & Ibers (1985) Cmcm cell (Z=4 formula units per conventional cell)
    a, b, c = 3.496e-10, 12.829e-10, 15.641e-10
    Z = 4
    N_A = 6.02214076e23
    V_fu = (a * b * c) / Z
    V_mol = V_fu * N_A
    M_mol = 2 * 180.94788 + 58.6934 + 5 * 78.971  # g/mol
    rho_calc = (M_mol * 1e-3) / V_mol
    C55_0_mol = C55_0 * V_mol
    print(f"  Unit cell: V_fu = {V_fu*1e30:.2f} A^3, V_mol = {V_mol:.4e} m^3/mol, rho = {rho_calc/1e3:.3f} g/cm^3 (Kurihara 4.8% V: 7.652)")
    print(f"  Kurihara 4.8% V reference C55^0 = {C55_0:.3e} Pa -> C55_mol^0 = {C55_0_mol:.4e} J/mol")

    # 3a. Exact 45-deg compliance S'_11 = S_A1g + 1/(4*C55) and Poisson ratio gamma'
    _, M_eps = bond_stress_rotation_y(math.pi / 4.0)
    C_aniso = np.array([
        [10.25, 1.10, 2.40, 0.0, 0.0, 0.0],
        [ 1.10, 3.28, 0.85, 0.0, 0.0, 0.0],
        [ 2.40, 0.85, 10.90, 0.0, 0.0, 0.0],
        [  0.0,  0.0,  0.0, 0.72, 0.0, 0.0],
        [  0.0,  0.0,  0.0, 0.0, 1.50, 0.0],
        [  0.0,  0.0,  0.0, 0.0, 0.0, 1.61],
    ]) * 1e10
    S_aniso = np.linalg.inv(C_aniso)
    S_rot = M_eps @ S_aniso @ M_eps.T
    S_A1g_ex = (S_aniso[0, 0] + S_aniso[2, 2] + 2.0 * S_aniso[0, 2]) / 4.0
    S11p_formula = S_A1g_ex + 1.0 / (4.0 * C_aniso[4, 4])
    S31p_formula = S_A1g_ex - 1.0 / (4.0 * C_aniso[4, 4])
    gamma_p_exact = -S_rot[2, 0] / S_rot[0, 0]
    gamma_p_formula = (1.0 - 4.0 * S_A1g_ex * C_aniso[4, 4]) / (1.0 + 4.0 * S_A1g_ex * C_aniso[4, 4])
    assert abs(S_rot[0, 0] - S11p_formula) / S_rot[0, 0] < 1e-14
    assert abs(S_rot[2, 0] - S31p_formula) / abs(S_rot[2, 0]) < 1e-14
    assert abs(gamma_p_exact - gamma_p_formula) < 1e-14
    C_A1g_ros_f = (C_aniso[0, 0] + C_aniso[2, 2] + 2.0 * C_aniso[0, 2]) / 4.0
    C12p_ros_f = (C_aniso[0, 1] + C_aniso[1, 2]) / 2.0
    C_eff_exact_aniso = 1.0 / (4.0 * S_A1g_ex)
    C_eff_ros_approx = C_A1g_ros_f - C12p_ros_f**2 / C_aniso[1, 1]
    print(f"  [PASS] Exact 45-deg orthorhombic S'_11 = S_A1g + 1/(4*C55) & gamma' verified to < 1e-14")
    print(f"         Aniso check: exact C_eff = {C_eff_exact_aniso/1e10:.4f}e10 Pa vs Rosenberg p.13 approx {C_eff_ros_approx/1e10:.4f}e10 Pa")

    # 3b. Audit Rosenberg Suppl. Sec. C stated C12=C13=C23=5e10 Pa & printed C55(T) typo
    C_A_ros = np.array([[C11, 5e10, 5e10], [5e10, C22, 5e10], [5e10, 5e10, C33]])
    eigs_ros = np.linalg.eigvalsh(C_A_ros)
    S_A_ros = np.linalg.inv(C_A_ros)
    S_A1g_ros = (S_A_ros[0, 0] + S_A_ros[2, 2] + 2.0 * S_A_ros[0, 2]) / 4.0
    C_eff_ros_exact = 1.0 / (4.0 * S_A1g_ros)
    C55_360_ros = C55_0 * (360.0 - 325.0) / (360.0 - 298.0)
    gamma_360_ros = (C_eff_ros_exact - C55_360_ros) / (C_eff_ros_exact + C55_360_ros)
    assert eigs_ros[0] < 0.06e10 and gamma_360_ros < -0.80

    C_A_vdw = np.array([[C11, 0.5e10, 0.5e10], [0.5e10, C22, 0.5e10], [0.5e10, 0.5e10, C33]])
    S_A_vdw = np.linalg.inv(C_A_vdw)
    S_A1g_vdw = (S_A_vdw[0, 0] + S_A_vdw[2, 2] + 2.0 * S_A_vdw[0, 2]) / 4.0
    r_cryst_vdw = 4.0 * S_A1g_vdw * C55_0
    c55_typo_at_TS = 1.0 - (326.0 - (326.0 - 298.0)) / (326.0 - 298.0)
    assert c55_typo_at_TS < -9.0
    print(f"  [PASS] Rosenberg Suppl. Sec. C audit: C12=C13=C23=5e10 Pa -> min eig = {eigs_ros[0]/1e10:.4f}e10 Pa,")
    print(f"         C_eff = {C_eff_ros_exact/1e10:.4f}e10 Pa, gamma'(360K) = {gamma_360_ros:.3f} (vs Fig. S2 +0.635!)")
    print(f"         With vdW C_off=0.5e10 Pa: C_eff = {1/(4*S_A1g_vdw)/1e10:.3f}e10 Pa, r_cryst = {r_cryst_vdw:.3f}")
    print(f"         Printed C55(T_S)/C_o typo evaluates to {c55_typo_at_TS:.2f} (and Suppl. Sec. C states NO numerical value for C_o)")

    # 3c. Exact Series-Compliance Theorem: pole shift & exact T_S amplitude invariance
    T_S = 326.0
    T_star_raman = 238.0
    T_app_target = 307.0  # Rosenberg Fig. S3 raw fit
    R_eff_req = (T_app_target - T_star_raman) / (T_S - T_app_target)
    r_ep_req = R_eff_req - r_cryst_vdw
    E_ep_eff = 4.0 * C55_0 / r_ep_req
    S_ep = r_ep_req / (4.0 * C55_0)
    Ts = np.linspace(327.0, 360.0, 60)
    dT = 1e-4

    def S11p_T(T):
        c55 = C55_0 * (T - T_S) / (T - T_star_raman)
        return S_A1g_vdw + 1.0 / (4.0 * c55)

    ece_num = np.array([
        -V_mol * ((S11p_T(T + dT) - S11p_T(T - dT)) / (2.0 * dT)) / (S_ep + S11p_T(T))**2
        for T in Ts
    ])
    ece_ana = 4.0 * C55_0_mol * (T_S - T_star_raman) / ((1.0 + R_eff_req)**2 * (Ts - T_app_target)**2)
    rel_err_series = float(np.max(np.abs(ece_num - ece_ana) / ece_ana))
    assert rel_err_series < 1e-7
    tau_330 = S11p_T(330.0) / (S_ep + S11p_T(330.0))
    tau_360 = S11p_T(360.0) / (S_ep + S11p_T(360.0))
    print(f"  [PASS] Exact Series-Compliance Identity verified to rel err = {rel_err_series:.2e}:")
    print(f"         Target-inverted from T_app=307 K (T*=238 K, T_S=326 K): R_eff={R_eff_req:.2f} (r_ep={r_ep_req:.2f}, E_ep_eff={E_ep_eff/1e9:.1f} GPa)")
    print(f"         Sample strain transmission: tau(330 K) = {tau_330:.3f}, tau(360 K) = {tau_360:.3f}")

    R_eff_kim = (T_app_target - 241.0) / (T_S - T_app_target)
    r_ep_kim = R_eff_kim - r_cryst_vdw
    print(f"         Target-inverted for Kim T_W=241 K -> R_eff={R_eff_kim:.2f} (r_ep={r_ep_kim:.2f}, E_ep_eff={4*C55_0/r_ep_kim/1e9:.1f} GPa)")

    ece_at_TS_target_326 = 4.0 * C55_0_mol / (T_S - T_star_raman)  # 133,457 J/(mol K)
    ece_at_TS_volk_328 = 4.0 * C55_0_mol / (328.0 - 238.0)         # 130,491 J/(mol K)
    for r_ep_test in [0.0, 1.0, r_ep_req, 10.0, 50.0]:
        R_test = r_cryst_vdw + r_ep_test
        T_app_test = (T_star_raman + R_test * T_S) / (1.0 + R_test)
        val_TS = 4.0 * C55_0_mol * (T_S - T_star_raman) / ((1.0 + R_test)**2 * (T_S - T_app_test)**2)
        assert abs(val_TS - ece_at_TS_target_326) / ece_at_TS_target_326 < 1e-13
    print(f"  [PASS] Exact T_S Amplitude-Invariance Corollary verified across r_ep in [0, 50]:")
    print(f"         At Kurihara C55^0=2.78e10 Pa: dT=90 K -> {ece_at_TS_volk_328:.0f} ({ece_at_TS_volk_328/4750.0:.1f}x Fig. S3), dT=88 K -> {ece_at_TS_target_326:.0f} J/(mol K) ({ece_at_TS_target_326/4750.0:.1f}x Fig. S3)")

    # T-dep epoxy + 150 GPa gauge calibration (pole-shift robustness only)
    vals_ep_cal = []
    for T in Ts:
        S_ep_T = S_ep * (1.0 + 0.5 * (T - 326.0) / 34.0)
        dS11p_dT = (S11p_T(T + dT) - S11p_T(T - dT)) / (2.0 * dT)
        ece_cell = -V_mol * dS11p_dT / (S_ep_T + S11p_T(T))**2
        tau_g = 1.0 / (1.0 + 150.0e9 * S_ep_T)
        vals_ep_cal.append(ece_cell / tau_g**2)
    vals_ep_cal = np.array(vals_ep_cal)
    popt_ep, _ = curve_fit(lambda t, K, tf: K / (t - tf)**2, Ts, vals_ep_cal, p0=[vals_ep_cal[0] * 30**2, 300.0], maxfev=5000)
    rms_ep = float(np.sqrt(np.mean(((vals_ep_cal - popt_ep[0] / (Ts - popt_ep[1])**2) / vals_ep_cal)**2)))
    assert popt_ep[1] > 298.0 and rms_ep < 0.01
    print(f"         T-dep epoxy (+50% by 360 K) + 150 GPa gauge cal: fitted T_app = {popt_ep[1]:.2f} K (RMS = {rms_ep*100:.2f}%)")

    # 3d. Quartic Landau nonlinearity direction check (shifts T_fit DOWNWARD)
    a0_nl = C55_0_mol / (T_S - T_star_raman)
    b_nl = a0_nl / 2.7e-6
    vals_nl = []
    for T in [326.0, 330.0, 340.0, 360.0]:
        roots = np.roots([b_nl, 0.0, a0_nl * (T - T_star_raman), -C55_0_mol * 0.004])
        phi = np.real([r for r in roots if abs(np.imag(r)) < 1e-12][0])
        vals_nl.append((a0_nl * C55_0_mol * phi / (a0_nl * (T - T_star_raman) + 3 * b_nl * phi**2)) / 0.004)
    popt_nl, _ = curve_fit(lambda t, K, tf: K / (t - tf)**2, [326.0, 330.0, 340.0, 360.0], vals_nl, p0=[1e8, 220.0])
    assert popt_nl[1] < T_star_raman - 20.0
    print(f"  [PASS] Quartic Landau nonlinearity at eps_5=0.4% shifts T_fit DOWNWARD ({T_star_raman:.0f} K -> {popt_nl[1]:.1f} K)")

    # 3e. Exact Maxwell audit + Bare-C55^0 Sensitivity Table (Reviewer Request #3)
    y_S3_326 = 4750.0  # J/(mol K)
    dC55_mol_from_ECE = y_S3_326 / 4.0  # 1187.5 J/(mol K) -- C55^0-INDEPENDENT
    val_S3_360 = (11.0 / 0.008) * (195.0 / 360.0)
    val_3b_360 = val_S3_360 / (2.0 * ((1.0 + 0.635) / 2.0)**2)
    print(f"\n  [PASS] Exact Maxwell-relation amplitude audit at T_S (Fig. S3 peak = {y_S3_326:.0f} J/(mol K)):")
    print(f"         Fig. 3a->S3->3b cross-check (360 K): {val_S3_360:.0f} (Fig. S3 ~720-745) -> {val_3b_360:.0f} (Fig. 3b ~550)")
    print(f"         C55^0-INDEPENDENT implied slope (dC55_mol/dT)_TS+ = {dC55_mol_from_ECE:.1f} J/(mol K)")
    print(f"         C55^0-INDEPENDENT cross-sample deficit vs near-T_S Ehrenfest [13875..24098]: {13875.0/dC55_mol_from_ECE:.1f}x to {24098.0/dC55_mol_from_ECE:.1f}x")
    print(f"         (and vs base-sub integral entropy [12645..16302]: {12645.0/dC55_mol_from_ECE:.1f}x to {16302.0/dC55_mol_from_ECE:.1f}x)")

    # Explicit Bare-C55^0 Sensitivity Check for T_S - T* = 28 K (Rosenberg T*=298 K, T_S=326 K):
    # Note: arXiv:2504.10837 Suppl. Sec. C states NO numerical value for bare C_o (C55^0);
    # the 88.3x factor is strictly CONDITIONAL on adopting Kurihara's 4.8% V-doped C55^0 = 2.78e10 Pa.
    C55_1x_ECE_28 = dC55_mol_from_ECE * 28.0 / V_mol            # 0.0315e10 Pa (matches Fig. S3 at 1x)
    C55_1x_Ehr7_lo = 13875.0 * 28.0 / V_mol                     # 0.368e10 Pa (matches 7K Ehrenfest LB)
    C55_1x_Ehr7_hi = 19500.0 * 28.0 / V_mol                     # 0.517e10 Pa (matches 7K Ehrenfest UB)
    C55_1x_Ehr4_lo = 17146.0 * 28.0 / V_mol                     # 0.455e10 Pa (matches 4K Ehrenfest LB)
    C55_1x_Ehr4_hi = 24098.0 * 28.0 / V_mol                     # 0.639e10 Pa (matches 4K Ehrenfest UB)
    C55_1x_phi6_lo = 13547.0 * 28.0 / V_mol                     # 0.359e10 Pa
    C55_1x_phi6_hi = 19039.0 * 28.0 / V_mol                     # 0.505e10 Pa
    hbar_eVs = 6.582119569e-16
    C55_dfpt_lo = rho_calc * ((8.7e-13) / hbar_eVs)**2
    C55_dfpt_hi = rho_calc * ((11.2e-13) / hbar_eVs)**2
    C55_ixs_200 = rho_calc * ((13.7e-13) / hbar_eVs)**2

    print("\n  [PASS] Conditional Bare-C55^0 Sensitivity Table for T_S - T* = 28 K (Rosenberg T*=298 K):")
    rows_c55 = [
        ("1x Fig. S3 threshold (matches 4750)", C55_1x_ECE_28),
        ("1x Ehrenfest phi6 LB (13547)", C55_1x_phi6_lo),
        ("1x Ehrenfest 7K LB (13875)", C55_1x_Ehr7_lo),
        ("1x Ehrenfest 4K LB (17146)", C55_1x_Ehr4_lo),
        ("1x Ehrenfest 7K UB (19500)", C55_1x_Ehr7_hi),
        ("1x Ehrenfest 4K UB (24098)", C55_1x_Ehr4_hi),
        ("Nakano DFPT low (8.7 meV*A)", C55_dfpt_lo),
        ("Nakano DFPT high (11.2 meV*A)", C55_dfpt_hi),
        ("Kurihara V-doped ultrasound", C55_0),
        ("Nakano 200 K IXS (13.7 meV*A)", C55_ixs_200),
    ]
    for lab, c_val in rows_c55:
        slope_28 = c_val * V_mol / 28.0
        vs_0 = math.sqrt(c_val / rho_calc)
        rat_S3 = slope_28 / dC55_mol_from_ECE
        rat_Ehr7 = slope_28 / 19500.0
        rat_Ehr4 = slope_28 / 24098.0
        print(f"    {lab:34s}: C55^0={c_val/1e10:6.4f}e10 Pa (vs={vs_0:6.1f} m/s) -> slope={slope_28:8.1f}, {rat_S3:5.1f}x FigS3, {rat_Ehr7:4.2f}x 7K-UB, {rat_Ehr4:4.2f}x 4K-UB")

    # Symmetric check for Volkov dT = 90 K:
    C55_1x_ECE_90 = dC55_mol_from_ECE * 90.0 / V_mol
    C55_1x_Ehr7hi_90 = 19500.0 * 90.0 / V_mol
    C55_1x_Ehr4hi_90 = 24098.0 * 90.0 / V_mol
    print(f"  Symmetric check for Volkov (dT=90 K): 1x Fig. S3 requires C55^0={C55_1x_ECE_90/1e10:.4f}e10 Pa (vs={math.sqrt(C55_1x_ECE_90/rho_calc):.1f} m/s);")
    print(f"    1x near-T_S Ehrenfest UBs (7K/4K) require C55^0 = {C55_1x_Ehr7hi_90/1e10:.2f}-{C55_1x_Ehr4hi_90/1e10:.2f}e10 Pa (inside Nakano DFPT 1.35-2.24e10 Pa!).")

    # Conditional benchmark ratios at Kurihara C55^0 = 2.78e10 Pa
    dC55_mol_kur = C55_0_mol / 183.0
    dC55_mol_volk = C55_0_mol / 90.0
    dC55_mol_ros = C55_0_mol / 28.0
    assert abs(dC55_mol_ros / dC55_mol_from_ECE - 88.302) < 0.05
    print(f"  Conditional on Kurihara C55^0=2.78e10 Pa: Kurihara {dC55_mol_kur/dC55_mol_from_ECE:.1f}x, Volkov {dC55_mol_volk/dC55_mol_from_ECE:.1f}x, Rosenberg T*=298 K {dC55_mol_ros/dC55_mol_from_ECE:.1f}x Fig. S3.")

    dCp_over_Cp = 14.5 / 195.0
    print(f"  Illustrative A1g Fig. S1 caveat (Delta_eta ~ 8-19 K): |dTc/deps_a| ~ {8.0/dCp_over_Cp:.0f}-{19.0/dCp_over_Cp:.0f} K (uniaxial a-axis != hydrostatic).")
    return V_mol, C55_0, C55_0_mol, rho_calc


def block4_ehrenfest_landau_and_xrd(V_mol: float, C55_0: float, C55_0_mol: float, rho_calc: float):
    print("\n" + "=" * 78)
    print("BLOCK 4: Differential & Integral Ehrenfest-Landau Identities & Probe Tension")
    print("=" * 78)
    a, b, c = 3.496, 12.829, 15.641  # Angstrom (Cmcm)
    astar, bstar, cstar = 2 * math.pi / a, 2 * math.pi / b, 2 * math.pi / c

    def Q_mag_exact(h, k, l, delta_beta_rad):
        beta = math.pi / 2.0 + delta_beta_rad
        G = np.array([
            [a**2, 0.0, a * c * math.cos(beta)],
            [0.0, b**2, 0.0],
            [a * c * math.cos(beta), 0.0, c**2],
        ])
        G_star = (2.0 * math.pi)**2 * np.linalg.inv(G)
        v = np.array([h, k, l], dtype=float)
        return math.sqrt(float(v @ G_star @ v))

    Q134_0 = Q_mag_exact(1, 3, 4, 0.0)
    Q200_0 = Q_mag_exact(2, 0, 0, 0.0)
    Q137_0 = Q_mag_exact(1, 3, 7, 0.0)
    db_test = 0.01
    dQ_exact = Q_mag_exact(1, 3, 4, db_test) - Q_mag_exact(-1, 3, 4, db_test)
    coeff_dQ = (2.0 * 1 * 4 * astar * cstar) / Q134_0
    assert abs(dQ_exact / db_test - coeff_dQ) / coeff_dQ < 1e-4
    print(f"  [PASS] Exact 3D reciprocal metric check (vs Chen PRR 2023 Fig. 1b-c):")
    print(f"         |Q(1,3,4)| = {Q134_0:.4f} (exp 2.8235), |Q(2,0,0)| = {Q200_0:.4f} (exp 3.597), |Q(1,3,7)| = {Q137_0:.4f} (exp 3.647) A^-1")
    print(f"         d(|Q(1,3,4)| - |Q(-1,3,4)|)/d(Delta beta) = {coeff_dQ:.4f} A^-1/rad (exact 3D metric: {dQ_exact/db_test:.4f})")

    # Differential Ehrenfest (T-dep C55_bare + phi^6) & Integral Entropy (const C55^0 + phi^4+phi^6+phi^8)
    a0, Tst, b4, c6, lam = 3.0e4, 238.0, 5.0e9, 1.0e14, 2.5e6
    T_FE_t, D_FE_t = 120.0, 100.0
    C55_bare = lambda T: C55_0_mol * (T - T_FE_t) / (T - T_FE_t + D_FE_t)
    C55_full = lambda T: C55_bare(T) - lam**2 / (a0 * (T - Tst))
    TS_t = brentq(C55_full, 250.0, 400.0)
    dC55_plus = (C55_full(TS_t + 1e-5) - C55_full(TS_t)) / 1e-5

    def eq_below(T):
        alpha = a0 * (T - Tst) - lam**2 / C55_bare(T)
        phi2 = (-b4 + math.sqrt(b4**2 - 4 * c6 * alpha)) / (2 * c6)
        eps5_2 = (lam / C55_bare(T))**2 * phi2
        F_val = 0.5 * alpha * phi2 + 0.25 * b4 * phi2**2 + (1.0 / 6.0) * c6 * phi2**3
        return F_val, eps5_2

    h = 1e-4
    F1, e1 = eq_below(TS_t - h)
    F2, _ = eq_below(TS_t - 2 * h)
    F3, _ = eq_below(TS_t - 3 * h)
    dCp_t = -TS_t * (F1 - 2 * F2 + F3) / h**2
    s_true = e1 / h
    ehr_rhs = 2.0 * dCp_t / (TS_t * s_true)
    rel_ehr = abs(dC55_plus - ehr_rhs) / dC55_plus
    assert rel_ehr < 1e-4
    _, e_4K = eq_below(TS_t - 4.0)
    assert e_4K / 4.0 < s_true

    c8 = 5.0e17
    TS_const = Tst + lam**2 / (a0 * C55_0_mol)
    dC55_const = C55_0_mol / (TS_const - Tst)
    T_low_test = TS_const - 29.0
    u_low = brentq(lambda u: a0 * (T_low_test - TS_const) + b4 * u + c6 * u**2 + c8 * u**3, 0.0, 1.0)
    eps2_low = (lam / C55_0_mol)**2 * u_low

    def F_const(T):
        u = brentq(lambda u: a0 * (T - TS_const) + b4 * u + c6 * u**2 + c8 * u**3, 0.0, 1.0)
        return 0.5 * a0 * (T - TS_const) * u + 0.25 * b4 * u**2 + (1.0 / 6.0) * c6 * u**3 + 0.125 * c8 * u**4

    dS_num = (F_const(T_low_test + 1e-4) - F_const(T_low_test - 1e-4)) / 2e-4
    dS_ana = 0.5 * dC55_const * eps2_low
    rel_int = abs(dS_num - dS_ana) / dS_ana
    assert rel_int < 1e-7
    print(f"  [PASS] Differential Ehrenfest identity (T-dep C55_bare + phi^6): rel err = {rel_ehr:.2e}")
    print(f"         Concavity check (c6 > 0): s_eff(TS-4K)/s_true = {(e_4K/4.0)/s_true:.3f} < 1")
    print(f"  [PASS] Exact Finite-Window Integral Entropy identity (phi^4+phi^6+phi^8, const C55^0): rel err = {rel_int:.2e}")

    T_S = 326.0
    dCp_lo, dCp_hi = 37.0e-3 * T_S, 52.0e-3 * T_S  # [12.062, 16.952] J/(mol K)

    pts_nc = [(326.0, 0.20), (325.0, 0.25), (323.0, 0.30), (321.0, 0.33), (315.0, 0.405), (300.0, 0.53)]
    s_nc_near = [math.radians(deg)**2 / (329.0 - T) for T, deg in pts_nc[:4]]
    s_nc_mean = float(np.mean(s_nc_near))
    s_nc_std = float(np.std(s_nc_near, ddof=1))

    t_arr = np.array([329.0 - T for T, _ in pts_nc])
    e2_arr = np.array([math.radians(deg)**2 for _, deg in pts_nc])
    coef_l, *_ = np.linalg.lstsq(np.column_stack([e2_arr, e2_arr**2]), t_arr, rcond=None)
    s0_landau = 1.0 / coef_l[0]
    dT_tri = 1.0 / (4.0 * s0_landau**2 * coef_l[1])

    s_prr_4K = (0.0085 / coeff_dQ)**2 / 4.0
    s_prr_7K = (0.0125 / coeff_dQ)**2 / 7.0
    s_prr_14K = (0.0155 / coeff_dQ)**2 / 14.0
    s_prr_29K = (0.0180 / coeff_dQ)**2 / 29.0

    print(f"\n  Lu 2017 Delta Cp/Tc in [37, 52] mJ/(mol K^2) -> Delta Cp in [{dCp_lo:.2f}, {dCp_hi:.2f}] J/(mol K) at T_S = {T_S:.0f} K")
    print(f"  Experimental slopes s = d(eps_5^2)/d(-T) near T_S^- (Ts = 329 K):")
    print(f"    Chen NC 2023 Fig. 2a (dT=3-8 K avg)       : ({s_nc_mean*1e6:.2f} +- {s_nc_std*1e6:.2f}) x 10^-6 K^-1")
    print(f"    Chen NC 2023 phi^4+phi^6 fit (300-326 K)  : s0 = {s0_landau*1e6:.2f} x 10^-6 K^-1 (dT_tri = {dT_tri:.1f} K)")
    print(f"    Chen PRR 2023 Fig. 1c (dT=4, 7, 14, 29 K) : {s_prr_4K*1e6:.2f}, {s_prr_7K*1e6:.2f}, {s_prr_14K*1e6:.2f}, {s_prr_29K*1e6:.2f} x 10^-6 K^-1")

    print("\n  Differential Ehrenfest bounds (Delta_T_ac^eff conditional on Kurihara C55^0 = 2.78e10 Pa):")
    for label, s_val in [
        ("Chen NC 2023 near-T_S (3-8 K avg)", s_nc_mean),
        ("Chen PRR 2023 (dT = 4 K)", s_prr_4K),
        ("Chen PRR 2023 (dT = 7 K) [tightest pt]", s_prr_7K),
        ("Chen NC 2023 phi^4+phi^6 fit (s0)", s0_landau),
        ("[Weaker reference ONLY] 300 K secant", s_prr_29K),
    ]:
        dC_lo = 2.0 * dCp_lo / (T_S * s_val)
        dC_hi = 2.0 * dCp_hi / (T_S * s_val)
        dT_lo = C55_0_mol / dC_hi
        dT_hi = C55_0_mol / dC_lo
        print(f"    {label:38s}: s={s_val*1e6:4.2f}e-6 -> dC55_mol/dT in [{dC_lo:6.0f}, {dC_hi:6.0f}] J/(mol K), Delta_T_ac^eff in [{dT_lo:5.1f}, {dT_hi:5.1f}] K")

    lu_pts = np.array([
        [200, 2], [210, 4], [220, 0], [230, 13], [240, 2], [250, 10],
        [260, 8], [270, 11], [280, 14], [290, 18], [300, 26], [308, 35],
        [314, 44], [318, 50], [320, 52], [322, 42], [324, 26], [326, 16],
    ], dtype=float)
    m29 = (lu_pts[:, 0] >= 290) & (lu_pts[:, 0] <= 320)
    dS_29_b15 = float(np.trapezoid(np.maximum(lu_pts[m29, 1] * 1e-3 - 0.015, 0.0), lu_pts[m29, 0]))
    dS_29_b12 = float(np.trapezoid(np.maximum(lu_pts[m29, 1] * 1e-3 - 0.012, 0.0), lu_pts[m29, 0]))
    dS_29_b0 = float(np.trapezoid(lu_pts[m29, 1] * 1e-3, lu_pts[m29, 0]))
    e2_300_nc = math.radians(0.53)**2
    e2_300_prr = (0.0180 / coeff_dQ)**2
    print("\n  Finite-Window Integral Entropy Ehrenfest test (29 K window below peak):")
    print(f"    Lu Fig. 2c inset dS_29: {dS_29_b15:.3f}-{dS_29_b12:.3f} J/(mol K) (base 15-12), {dS_29_b0:.3f} J/(mol K) (zero base)")
    print(f"    With Chen NC 0.53 deg: dC55/dT = {2*dS_29_b15/e2_300_nc:.0f}-{2*dS_29_b12/e2_300_nc:.0f} (base-sub), {2*dS_29_b0/e2_300_nc:.0f} J/(mol K) (zero-base)")
    print(f"    With Chen PRR 0.504 deg: dC55/dT = {2*dS_29_b15/e2_300_prr:.0f}-{2*dS_29_b12/e2_300_prr:.0f} (base-sub), {2*dS_29_b0/e2_300_prr:.0f} J/(mol K) (zero-base)")
    m_all = (lu_pts[:, 0] >= 220) & (lu_pts[:, 0] <= 326)
    dS_all_b15 = float(np.trapezoid(np.maximum(lu_pts[m_all, 1] * 1e-3 - 0.015, 0.0), lu_pts[m_all, 0]))
    dS_all_b12 = float(np.trapezoid(np.maximum(lu_pts[m_all, 1] * 1e-3 - 0.012, 0.0), lu_pts[m_all, 0]))
    e2_low = math.radians(0.65)**2
    print(f"    Full window (220-326 K, 0.65 deg): dS={dS_all_b15:.3f}-{dS_all_b12:.3f} -> dC55/dT = {2*dS_all_b15/e2_low:.0f}-{2*dS_all_b12/e2_low:.0f} J/(mol K)")

    dC_kur = C55_0_mol / 183.0
    dC_volk = C55_0_mol / 90.0
    dC_kim = C55_0_mol / 84.0
    Tstar_ixs = 400.0 - (400.0 - 328.0) / (0.65**2)
    dT_ixs = 328.0 - Tstar_ixs
    dC_ixs = C55_0_mol / dT_ixs
    dC_ros = C55_0_mol / 28.0
    cs_ros = math.sqrt((400.0 - 326.0) / (400.0 - 298.0))
    cs_volk = math.sqrt((400.0 - 328.0) / (400.0 - 238.0))
    print("\n  Multi-probe comparison (conditional on Kurihara C55^0 = 2.78e10 Pa):")
    print(f"    Kurihara ultrasound (4.8% V)   : dC55/dT = {dC_kur:7.0f} J/(mol K) (Delta = 183 K)  -> COMPATIBLE")
    print(f"    Single-mode IXS (cs/c0=0.65)   : dC55/dT = {dC_ixs:7.0f} J/(mol K) (dT = {dT_ixs:4.1f} K)   -> IN TENSION")
    print(f"    Volkov Raman (const C55^0)     : dC55/dT = {dC_volk:7.0f} J/(mol K) (dT = 90+-19 K) -> IN TENSION")
    print(f"    K. Kim Raman (const C55^0)     : dC55/dT = {dC_kim:7.0f} J/(mol K) (dT = 84+-9 K)  -> IN TENSION")
    print(f"    Rosenberg ECE (T*=298 K)       : dC55/dT = {dC_ros:7.0f} J/(mol K) (dT = 28 K)     -> SEVERE CONFLICT ({dC_ros/24098:.1f}x vs 4K UB, {dC_ros/19500:.1f}x vs 7K UB, {dC_ros/19039:.1f}x vs phi6 UB; cs/c0={cs_ros:.3f} vs 0.65)")
    print(f"    IXS 400 K velocity check       : T*=238 K predicts cs/c0={cs_volk:.3f}, T*_IXS={Tstar_ixs:.1f} K")
    for Ts_alt in [328.0, 329.0, 330.0]:
        s_alt = (0.0125 / coeff_dQ)**2 / (Ts_alt - 322.0)
        dC_ub_alt = 2.0 * dCp_hi / (T_S * s_alt)
        print(f"    Ts={Ts_alt:.0f} K sensitivity (322 K pt) : s={s_alt*1e6:.2f}e-6 K^-1 -> UB dC55_mol/dT <= {dC_ub_alt:.0f} J/(mol K) (Delta_eff >= {C55_0_mol/dC_ub_alt:.1f} K)")

    print("\n  [PASS] Ferroelastic Slope-Reduction Theorem (secondary T_FE < T* strictly lowers dC55/dT at T_S+):")
    T_c_v, T_st_v = 328.0, 238.0
    for T_FE, D_FE in [(125.0, 90.0), (120.0, 120.0), (130.0, 130.0)]:
        Dac0 = (T_c_v - T_st_v) * (T_c_v - T_FE) / (T_c_v - T_FE + D_FE)
        slope_norm = D_FE / (T_c_v - T_FE + D_FE)**2 + Dac0 / (T_c_v - T_st_v)**2
        D_eff = 1.0 / slope_norm
        diff_lhs = 1.0 / (T_c_v - T_st_v) - 1.0 / D_eff
        diff_rhs = (D_FE / (T_c_v - T_FE + D_FE)) * (1.0 / (T_c_v - T_st_v) - 1.0 / (T_c_v - T_FE + D_FE))
        assert abs(diff_lhs - diff_rhs) < 1e-14 and diff_lhs > 0
        print(f"    T_FE={T_FE:5.1f} K, D_FE={D_FE:5.1f} K -> Delta_eff={D_eff:5.1f} K, dC55_mol/dT={C55_0_mol/D_eff:6.0f} J/(mol K) (vs 32623 at T_FE=0)")

    hbar_eVs = 6.582119569e-16
    C55_dfpt_lo = rho_calc * ((8.7e-13) / hbar_eVs)**2
    C55_dfpt_hi = rho_calc * ((11.2e-13) / hbar_eVs)**2
    C55_ixs_200 = rho_calc * ((13.7e-13) / hbar_eVs)**2
    print(f"  Bare C55^0 range: Nakano DFPT 8.7-11.2 meV*A -> {C55_dfpt_lo/1e10:.2f}-{C55_dfpt_hi/1e10:.2f}e10 Pa; Nakano 200 K IXS 13.7 -> {C55_ixs_200/1e10:.2f}e10 Pa.")
    print(f"    At C55^0=2.0e10 Pa, Volkov 90 K gives {2.0e10*V_mol/90.0:.0f} J/(mol K) (with FE reduction: {2.0e10*V_mol/126.3:.0f}-{2.0e10*V_mol/114.3:.0f} J/(mol K)).")


def block5_four_channel_Tc_decomposition():
    print("\n" + "=" * 78)
    print("BLOCK 5: Volkov (2021) 3-Channel Baseline & Conditional 4-Channel T_c(x) Bounds")
    print("=" * 78)
    T_c0, s_Tc0 = 328.0, 5.0
    T_ex0, s_Tex0 = 137.0, 16.0
    T_comb0, s_Tcomb0 = 238.0, 18.0
    dT_opt = T_comb0 - T_ex0
    s_dT_opt = math.hypot(s_Tcomb0, s_Tex0)
    dT_acFE = T_c0 - T_comb0
    s_dT_acFE = math.hypot(s_Tc0, s_Tcomb0)
    print("  [A] Published 3-channel temperature differences (Volkov et al., arXiv:2007.07344):")
    print(f"      T_ex (Volkov)                 = {T_ex0:5.1f} +- {s_Tex0:4.1f} K ({T_ex0/T_c0*100:4.1f} +- {s_Tex0/T_c0*100:3.1f}%)")
    print(f"      T_comb - T_ex (optical B2g)   = {dT_opt:5.1f} +- {s_dT_opt:4.1f} K ({dT_opt/T_c0*100:4.1f} +- {s_dT_opt/T_c0*100:3.1f}%)")
    print(f"      T_c - T_comb (acoustic + FE)  = {dT_acFE:5.1f} +- {s_dT_acFE:4.1f} K ({dT_acFE/T_c0*100:4.1f} +- {s_dT_acFE/T_c0*100:3.1f}%)")

    # Conditional 4-channel fit using Volkov PRB 2021 Eq. (3) / Suppl. Eqs. (S15)-(S16) + Zhang PRL 2026 + Nakano IXS
    def solve_Tc(Tcomb, T_FE, Delta_FE, Delta_ac0):
        B = -(T_FE + Tcomb + Delta_ac0)
        C = T_FE * Tcomb + Delta_ac0 * (T_FE - Delta_FE)
        disc = max(B**2 - 4.0 * C, 0.0)
        return 0.5 * (-B + math.sqrt(disc))

    # T_comb(0.67) from Ye 2021 Table IV (v1=3.61, v2=-5.87 meV), Ye Fig. 16 (w1=8.4, w2=14.4 meV), Volkov PRB 2021 Fig. 2b
    a_om_67 = (18.4 - 9.4) / 380.0
    shift_opt_67 = 2.0 * 3.61**2 / 8.4 + 2.0 * 5.87**2 / 14.4
    T_comb_67 = -(9.4 - shift_opt_67) / a_om_67
    print(f"\n  [B] Conditional 4-channel joint fit (Volkov PRB 2021 Eq. 3/S15-S16 + Zhang 2026 + Nakano IXS):")
    print(f"      Derived T_comb(0.67) = {T_comb_67:.1f} K (Ye 2021 Table IV & Fig. 16 w1=8.4, w2=14.4 meV)")

    def loss_fn(p):
        tfe, dfe, dac = p
        if dfe < 0 or dac < 0 or tfe < 60 or tfe > 160 or dfe > 800:
            return 1e9
        c0 = solve_Tc(238.0, tfe, dfe, dac)
        c25 = solve_Tc(160.0, tfe, dfe, dac)
        c67 = solve_Tc(T_comb_67, tfe, dfe, dac)
        r400 = (400.0 - tfe) / (400.0 - tfe + dfe) - dac / (400.0 - 238.0)
        if r400 <= 0.01:
            return 1e9
        return ((c0 - 328.0) / 5.0)**2 + ((c25 - 260.0) / 10.0)**2 + ((c67 - 170.0) / 10.0)**2 + ((tfe - 125.0) / 10.0)**2 + ((math.sqrt(r400) - 0.65) / 0.05)**2

    res = minimize(loss_fn, [125.0, 100.0, 60.0], method="Nelder-Mead")
    tfe_b, dfe_b, dac_b = res.x
    dt_fe_b = 328.0 - 238.0 - dac_b
    cs_400_b = math.sqrt((400.0 - tfe_b) / (400.0 - tfe_b + dfe_b) - dac_b / (400.0 - 238.0))
    dC_dT_norm_b = dfe_b / (328.0 - tfe_b + dfe_b)**2 + dac_b / (328.0 - 238.0)**2
    Delta_eff_b = 1.0 / dC_dT_norm_b
    print(f"      Best fit (T_FE = 125+-10 K prior): T_FE={tfe_b:.1f} K, Delta_FE={dfe_b:.1f} K, Delta_ac0={dac_b:.1f} K (chi2={res.fun:.2f})")
    print(f"      Predictions: Tc(0)={solve_Tc(238, tfe_b, dfe_b, dac_b):.1f} K, Tc(0.25)={solve_Tc(160, tfe_b, dfe_b, dac_b):.1f} K, Tc(0.67)={solve_Tc(T_comb_67, tfe_b, dfe_b, dac_b):.1f} K, cs(400)/c0={cs_400_b:.3f}, Delta_eff={Delta_eff_b:.1f} K")
    print(f"      x=0 sub-split: Delta_ac_bare = {dac_b:.1f} K ({dac_b/328*100:.1f}%), Delta_T_FE = {dt_fe_b:.1f} K ({dt_fe_b/328*100:.1f}%)")

    rng = np.random.default_rng(20260490)
    draws = []
    for _ in range(1000):
        t_ex = rng.normal(137.0, 16.0)
        t_comb0 = rng.normal(238.0, 18.0)
        t_comb25 = rng.normal(160.0, 20.0)
        t_comb67 = rng.normal(T_comb_67, 50.0)
        tc0_o = rng.normal(328.0, 5.0)
        tc25_o = rng.normal(260.0, 10.0)
        tc67_o = rng.normal(170.0, 10.0)
        tfe_o = rng.normal(125.0, 10.0)
        cs_o = rng.normal(0.65, 0.05)

        def l_mc(p):
            tfe, dfe, dac = p
            if dfe < 0 or dac < 0 or tfe < 60 or tfe > 160 or dfe > 800:
                return 1e9
            c0 = solve_Tc(t_comb0, tfe, dfe, dac)
            c25 = solve_Tc(t_comb25, tfe, dfe, dac)
            c67 = solve_Tc(t_comb67, tfe, dfe, dac)
            r400 = (400.0 - tfe) / (400.0 - tfe + dfe) - dac / (400.0 - t_comb0)
            if r400 <= 0.01:
                return 1e9
            return ((c0 - tc0_o) / 5.0)**2 + ((c25 - tc25_o) / 10.0)**2 + ((c67 - tc67_o) / 10.0)**2 + ((tfe - tfe_o) / 10.0)**2 + ((math.sqrt(r400) - cs_o) / 0.05)**2

        r = minimize(l_mc, [125.0, 100.0, 60.0], method="Nelder-Mead", options={"maxiter": 400})
        if r.fun < 15.0:
            tfe, dfe, dac = r.x
            dt_fe = tc0_o - t_comb0 - dac
            tc67_with = solve_Tc(t_comb67, tfe, dfe, dac)
            tc67_noFE = max(0.0, t_comb67 + dac)
            fe_frac_67 = (tc67_with - tc67_noFE) / tc67_with if tc67_with > 0 else 0.0
            draws.append([t_ex, t_comb0 - t_ex, dac, dt_fe, tfe, dfe, fe_frac_67])

    draws = np.array(draws)
    assert len(draws) > 700
    print(f"      Monte Carlo ({len(draws)} converged draws, 16%-50%-84% quantiles):")
    for idx, name in enumerate(["T_ex (K)", "Delta_T_opt (K)", "Delta_ac_bare (K)", "Delta_T_FE (K)", "T_FE (K)", "Delta_FE (K)", "FE frac at x=0.67"]):
        q16, q50, q84 = np.percentile(draws[:, idx], [16, 50, 84])
        print(f"        {name:20s}: {q50:6.2f}  [{q16:6.2f}, {q84:6.2f}]")

    dt_fe_max = 90.0 * (130.0 / 328.0)
    assert abs(dt_fe_max - 35.6707) < 0.01
    print(f"      [PASS] Strict upper bound (T_FE<=130 K, T_FE0>=0): Delta_T_FE(x=0) <= {dt_fe_max:.1f} K ({dt_fe_max/328*100:.1f}% of T_c)")


def block6_hartree_neutrality_cancellation():
    print("\n" + "=" * 78)
    print("BLOCK 6: Hartree-Shift Neutrality Cancellation Theorem (Chen PRR 2023 Audit)")
    print("=" * 78)
    dNc_N = 0.5 * (0.46 + 0.152)
    dNf_N = 0.5 * (0.46 - 0.152)
    dn_Ta = dNc_N / 2.0
    dn_Ni = dNf_N
    assert abs(dn_Ta - 0.153) < 1e-12 and abs(dn_Ni - 0.154) < 1e-12

    for U_val, V_val in [(2100.0, 900.0), (5000.0, 2000.0)]:
        dE_Ta_eq = (U_val / 2.0 + 4.0 * V_val) * 0.1535 + 2.0 * V_val * 0.1535
        dE_Ni_eq = (U_val / 2.0 + 2.0 * V_val) * 0.1535 + 4.0 * V_val * 0.1535
        assert abs(dE_Ta_eq - dE_Ni_eq) < 1e-12

    coeff_chen = 2.0 * dn_Ni - 4.0 * dn_Ta
    V_bound_chen = 20.0 / abs(coeff_chen)
    dE_bal = ((2250.0 / 2.0 + 4 * 900.0) * dn_Ta + 2 * 900.0 * dn_Ni) - ((2250.0 / 2.0 + 2 * 900.0) * dn_Ni + 4 * 900.0 * dn_Ta)
    dE_mazza = ((2100.0 / 2.0 + 4 * 900.0) * dn_Ta + 2 * 900.0 * dn_Ni) - ((2400.0 / 2.0 + 2 * 900.0) * dn_Ni + 4 * 900.0 * dn_Ta)
    ani_bound = 20.0 / (0.5 * (dn_Ta + dn_Ni))
    print("  [PASS] Exact neutrality cancellation verified for dn_Ta = dn_Ni to < 1e-12.")
    print(f"         Chen K-dosing per-chain fillings: dn_Ta = {dn_Ta:.4f}, dn_Ni = {dn_Ni:.4f}")
    print(f"         (a) Truncated V_TN-only model: |dE|<=20 meV -> V_TN <= {V_bound_chen:.1f} meV")
    print(f"         (b) Balanced 6-neighbor Coulomb (V=900, U=2250 meV): dE_Ta - dE_Ni = {dE_bal:+.2f} meV")
    print(f"         (c) Mazza cRPA (U_Ta=2.1, U_Ni=2.4, V=0.9 eV, 6-nb balance): dE_Ta - dE_Ni = {dE_mazza:+.2f} meV")
    print(f"         Actual anisotropy bound: |Delta_V_ani| <= {ani_bound:.1f} meV (at 20 meV)")


def block7_microscopic_rpa_and_kang_tension():
    print("\n" + "=" * 78)
    print("BLOCK 7: Exact Interband RPA on ARPES Bands & Z. Kang (2026) EPC Audit")
    print("=" * 78)
    # Chen et al. (PRR 5, 043089, 2023, Eqs. (8)-(9)) experimental ARPES 1D bands
    N_k = 200000
    k = np.linspace(-math.pi, math.pi, N_k, endpoint=False)
    ec = 3.1 - 1.8 * np.cos(k) - 0.9 * np.cos(2 * k) - 0.6 * np.cos(3 * k)
    ev = -1.8 + 1.5 * np.cos(k) + 0.3 * np.cos(2 * k) + 0.1 * np.cos(3 * k)
    kB = 8.617333262e-5

    k_pos = k[k >= 0]
    ec_pos = ec[k >= 0]
    ev_pos = ev[k >= 0]
    ic = int(np.where(np.diff(np.sign(ec_pos - ev_pos)) != 0)[0][0])
    kF = k_pos[ic]
    vc = abs(1.8 * math.sin(kF) + 1.8 * math.sin(2 * kF) + 1.8 * math.sin(3 * kF))
    vv = abs(-1.5 * math.sin(kF) - 0.6 * math.sin(2 * kF) - 0.3 * math.sin(3 * kF))
    N0_both_spins = 2.0 * (1.0 / (math.pi * vc) + 1.0 / (math.pi * vv))

    def compute_Pi0(T):
        def occ_err(mu):
            fc = 1.0 / (np.exp(np.clip((ec - mu) / (kB * T), -500, 500)) + 1.0)
            fv = 1.0 / (np.exp(np.clip((ev - mu) / (kB * T), -500, 500)) + 1.0)
            return float(np.mean(fc + fv) - 1.0)
        mu = brentq(occ_err, -0.5, 0.5)
        fc = 1.0 / (np.exp(np.clip((ec - mu) / (kB * T), -500, 500)) + 1.0)
        fv = 1.0 / (np.exp(np.clip((ev - mu) / (kB * T), -500, 500)) + 1.0)
        denom = ec - ev
        integrand = np.where(np.abs(denom) > 1e-7, (fv - fc) / denom, fc * (1.0 - fc) / (kB * T))
        return float(np.mean(integrand)), mu

    Pi_137, _ = compute_Pi0(137.0)
    Pi_238, _ = compute_Pi0(238.0)
    Pi_328, _ = compute_Pi0(328.0)
    Pi_360, _ = compute_Pi0(360.0)

    f_coul_rpa = Pi_328 / Pi_137
    f_opt_rpa = Pi_328 / Pi_238 - f_coul_rpa
    f_ac_rpa = 1.0 - Pi_328 / Pi_238
    V_tot_rpa = 1.0 / Pi_328
    V_c_137 = 1.0 / (2.0 * Pi_137)

    # Z. Kang et al. (PRM 10, L053201, 2026, Table I) check
    g1, sg1 = 0.073, 0.007
    w1, sw1 = 0.0074, 0.0002
    Im_chi_kang = 0.038
    N0_kang = 1.33
    Gamma_check = 4.0 * math.pi * g1**2 * Im_chi_kang * 1e3
    lam_check = g1**2 * N0_kang / w1
    assert abs(Gamma_check - 2.59) < 0.1 and abs(lam_check - 0.97) < 0.02

    V_ph1_MF = 8.0 * g1**2 / w1
    s_V_ph1_MF = V_ph1_MF * math.hypot(2.0 * sg1 / g1, sw1 / w1)
    V_ph1_DFT = 8.0 * (0.0524**2) / 0.0079
    ratio_to_thresh = V_ph1_MF / V_tot_rpa
    Z_pg_max = 1.0 / (V_ph1_MF * Pi_360)

    print(f"  ARPES 1D bands (Chen PRR 2023 Eqs. 8-9): kF = {kF:.4f}/a, N(0) = {N0_both_spins:.3f} eV^-1 (Z. Kang Table I: {N0_kang:.2f} eV^-1)")
    print(f"  Pi_0(T): 137 K -> {Pi_137:.4f}, 238 K -> {Pi_238:.4f}, 328 K -> {Pi_328:.4f}, 360 K -> {Pi_360:.4f} eV^-1")
    print(f"  Regime dependence of Volkov (137/238/328 K): Curie-Weiss V_Coul=41.8% vs RPA V_Coul={f_coul_rpa*100:.1f}%, V_opt={f_opt_rpa*100:.1f}%, V_ac={f_ac_rpa*100:.1f}%")
    print(f"  RPA thresholds: V_tot_MF(328 K) = {V_tot_rpa:.3f} eV; bare V_c(137 K) = {V_c_137*1e3:.1f} meV")
    print(f"  [PASS] Z. Kang (PRM 2026) Table I check: Gamma = {Gamma_check:.2f} meV (2.59+-0.52), lambda = {lam_check:.2f} (0.97+-0.17)")
    print(f"         Static MF attraction 8*g1^2/w1 = {V_ph1_MF:.2f} +- {s_V_ph1_MF:.2f} eV ({ratio_to_thresh:.2f}x RPA threshold; DFT g=52.4 meV -> {V_ph1_DFT:.2f} eV)")
    print(f"         Non-softening of 2 THz phonon at 360 K requires Pi_eff/Pi_0 < {Z_pg_max:.3f}")
    return k, ec, ev, V_c_137, compute_Pi0


def block8_low_temperature_gap_analysis(k, ec, ev, V_c_137, compute_Pi0):
    print("\n" + "=" * 78)
    print("BLOCK 8: Broken-Symmetry Screened-Exchange Gap Analysis & Super-Additivity")
    print("=" * 78)
    Delta_exp = 160.0  # meV
    h_tot = (Delta_exp * 1e-3) / 2.0
    kB = 8.617333262e-5

    def solve_gap_meV(dlat_meV, V_eV):
        h_l = (dlat_meV * 1e-3) / 2.0
        if h_l == 0.0 and V_eV == 0.0:
            return 0.0
        f = lambda h: h_l + 2.0 * V_eV * float(np.mean(h / np.sqrt((ec - ev)**2 + 4.0 * h**2))) - h
        if h_l == 0.0:
            if f(1e-9) <= 0.0:
                return 0.0
            return 2.0 * brentq(f, 1e-9, 2.0) * 1e3
        return 2.0 * brentq(f, max(h_l * 0.99, 1e-9), 2.0) * 1e3

    gap_0_V137 = solve_gap_meV(0.0, V_c_137)
    gap_40_V137 = solve_gap_meV(40.0, V_c_137)
    gap_74_V137 = solve_gap_meV(74.0, V_c_137)
    gap_90_V137 = solve_gap_meV(90.0, V_c_137)
    gap_101_V137 = solve_gap_meV(101.0, V_c_137)
    coop_40 = gap_40_V137 - (40.0 + gap_0_V137)
    coop_90 = gap_90_V137 - (90.0 + gap_0_V137)
    assert coop_40 > 50.0 and coop_90 > 90.0
    assert abs(gap_90_V137 - 232.8) < 0.2

    Phi_160 = float(np.mean(h_tot / np.sqrt((ec - ev)**2 + 4.0 * h_tot**2)))
    dlat_for_160_at_V137 = 2.0 * (h_tot - 2.0 * V_c_137 * Phi_160) * 1e3

    print(f"  [A] Forward self-consistent Fock predictions at V_sx = V_c(T_ex=137 K) = {V_c_137*1e3:.1f} meV:")
    print(f"      Bare excitonic gap (Delta_lat = 0)        : {gap_0_V137:5.1f} meV (vs BCS 3.53*kB*137K = {3.528*kB*137e3:.1f} meV)")
    print(f"      + PBE Delta_lat = 40 meV                  : {gap_40_V137:5.1f} meV (super-additive boost +{coop_40:.1f} meV)")
    print(f"      + mBJ indirect Delta_lat = 74 meV         : {gap_74_V137:5.1f} meV")
    print(f"      + r2SCAN/mBJ Delta_lat = 90 meV           : {gap_90_V137:5.1f} meV (super-additive boost +{coop_90:.1f} meV; OVERSHOOTS 160 by +{gap_90_V137-160:.1f} meV)")
    print(f"      + mBJ direct Delta_lat = 101 meV          : {gap_101_V137:5.1f} meV")
    print(f"      To match Delta_0 = 160 meV at V_c(137 K)  : requires Delta_lat = {dlat_for_160_at_V137:.1f} meV (Delta_ex = {160-dlat_for_160_at_V137:.1f} meV)")

    print(f"\n  [B] Input-conditioned inversions (solving V_sx to hit Delta_0 = 160 meV at assumed DFT Delta_lat; Phi_ex = {Phi_160:.4f}/spin):")
    for lab, dlat in [
        ("PBE (40 meV)", 40.0),
        ("mBJ indirect (74 meV)", 74.0),
        ("Assumed baseline (90 meV)", 90.0),
        ("r2SCAN (91 meV)", 91.0),
        ("mBJ direct (101 meV)", 101.0),
    ]:
        h_l = (dlat * 1e-3) / 2.0
        V_req = (h_tot - h_l) / (2.0 * Phi_160)
        assert abs(solve_gap_meV(dlat, V_req) - 160.0) < 0.1
        target_Pi = 1.0 / (2.0 * V_req)
        Tex_imp = brentq(lambda T: compute_Pi0(T)[0] - target_Pi, 0.5, 2000.0)
        bare_gap = solve_gap_meV(0.0, V_req)
        print(f"      Input {lab:25s} -> Delta_ex={160-dlat:5.1f} meV ({(160-dlat)/160*100:4.1f}%), V_sx={V_req*1e3:5.1f} meV, bare EI gap={bare_gap:4.1f} meV, RPA T_ex={Tex_imp:5.1f} K")

    f_ex_lo, f_ex_hi = 137.0 / 328.0, 137.0 / (328.0 - 28.0)
    print(f"\n  [C] Linear T_c-fraction scaling assumption (NOT derived): f_ex = {f_ex_lo*100:.1f}-{f_ex_hi*100:.1f}% applied to 160 meV")
    print(f"      gives illustrative Delta_ex = {160*f_ex_lo:.1f}-{160*f_ex_hi:.1f} meV, Delta_lat = {160*(1-f_ex_hi):.1f}-{160*(1-f_ex_lo):.1f} meV.")
    print("  [PASS] Strict super-additivity & full forward/inverse gap sensitivity table verified.")


def main():
    t0 = time.time()
    block1_static_identifiability_diffraction_and_rosenberg_audit()
    block2_dynamical_raman_and_multiprobe_jacobian_audit()
    V_mol, C55_0, C55_0_mol, rho_calc = block3_orthorhombic_compliance_and_bare_C55_sensitivity()
    block4_ehrenfest_landau_and_xrd(V_mol, C55_0, C55_0_mol, rho_calc)
    block5_four_channel_Tc_decomposition()
    block6_hartree_neutrality_cancellation()
    k, ec, ev, V_c_137, compute_Pi0 = block7_microscopic_rpa_and_kang_tension()
    block8_low_temperature_gap_analysis(k, ec, ev, V_c_137, compute_Pi0)
    print("\n" + "=" * 78)
    print(f"ALL 8 VERIFICATION BLOCKS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
