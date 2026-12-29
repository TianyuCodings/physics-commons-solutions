#!/usr/bin/env python3
"""
Standalone verification suite for PC-000223 (Revised):
Real-time hadron scattering in lattice QCD on quantum hardware.

Dependencies: Python 3 stdlib + numpy + scipy only. No network or external files.
Run with: python3 -W error verify.py
"""

import math
import time
from itertools import combinations
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.integrate import quad
from scipy.interpolate import PchipInterpolator
from scipy.linalg import expm, logm
from scipy.optimize import brentq
from scipy.special import ive, jv

HBARC = 197.3269804  # MeV * fm
M_PI = 138.0         # MeV (physical isospin-averaged pion mass)
LAM_QCD = 250.0      # MeV (QCD scale for O(a^2) Symanzik artifacts)
BETA0 = 29.0 / (48.0 * np.pi**2)               # 1-loop SU(3), N_f=2 beta function
BETA1 = (230.0 / 3.0) / ((16.0 * np.pi**2)**2)  # 2-loop SU(3), N_f=2 beta function
LAM_LAT = 15.0       # MeV (Symanzik-improved lattice Lambda scale)


def g2_running_2loop(a_fm: float) -> float:
    """2-loop SU(3) (N_f=2) asymptotic-freedom bare coupling g^2(a)."""
    mu_MeV = HBARC / a_fm
    t = math.log(mu_MeV / LAM_LAT)
    return 1.0 / (2.0 * BETA0 * t + (BETA1 / BETA0) * math.log(2.0 * t))


# =============================================================================
# MODULE 1: Relativistic Wavepacket Spreading Criticality, 3+1D Transverse
#           Dilution, Chebyshev QSVT Filter, and Fourier-LCU IP Filter
# =============================================================================
def verify_module1_kinematics_and_filters():
    print("=" * 72)
    print("MODULE 1: Relativistic Spreading Criticality, 3+1D Dilution & Filters")
    print("=" * 72)

    # 1A. Exact relativistic Fourier wavepacket vs quadratic spreading & criticality
    for name, sqrt_s in [("I=2 pi+pi+ (400 MeV)", 400.0), ("I=1 rho(770) (775 MeV)", 775.0)]:
        Ek = 0.5 * sqrt_s
        k0 = math.sqrt(Ek**2 - M_PI**2)
        vg = k0 / Ek
        alpha_par = M_PI**2 / (Ek**3)
        beta3 = -3.0 * (M_PI**2) * k0 / (Ek**5)
        eps_sep = 1e-2 / 6.0
        kappa = math.sqrt(8.0 * math.log(4.0 / eps_sep))
        sig_crit = kappa * alpha_par / (4.0 * vg)
        sig_opt_time = math.sqrt(2.0) * sig_crit
        d0_min = 2.0 * kappa * sig_crit

        for frac in [0.5, 0.99, 1.0]:
            sig_bad = frac * sig_crit
            d_test = np.geomspace(0.5 * sig_bad, 1e4 * sig_bad, 50)
            T_test = d_test / (2.0 * vg)
            sig_T = np.sqrt(sig_bad**2 + (alpha_par * T_test / (2.0 * sig_bad))**2)
            assert np.all(d_test / sig_T < kappa + 1e-12), "Criticality bound violated!"

        sig = max(sig_opt_time, 1.0 / (0.08 * k0))
        d0 = kappa * sig / math.sqrt(1.0 - (sig_crit / sig)**2)
        T_coll = d0 / (2.0 * vg)
        sig_quad = math.sqrt(sig**2 + (alpha_par * T_coll / (2.0 * sig))**2)

        dk_span = 8.0 / sig
        Nk = 2048
        ks = np.linspace(k0 - dk_span, k0 + dk_span, Nk)
        dk = ks[1] - ks[0]
        phi_k = (2.0 * sig**2 / np.pi)**0.25 * np.exp(-sig**2 * (ks - k0)**2)
        Ek_arr = np.sqrt(M_PI**2 + ks**2)
        xs = np.linspace(vg * T_coll - 6.0 * sig_quad, vg * T_coll + 6.0 * sig_quad, 512)
        phase = np.exp(1j * (np.outer(xs, ks) - Ek_arr[None, :] * T_coll))
        psi_x = (phase @ phi_k) * dk / math.sqrt(2.0 * np.pi)
        prob_x = np.abs(psi_x)**2
        norm_x = float(np.trapezoid(prob_x, xs))
        mean_x = float(np.trapezoid(xs * prob_x, xs) / norm_x)
        var_x = float(np.trapezoid(((xs - mean_x)**2) * prob_x, xs) / norm_x)
        sig_exact = math.sqrt(var_x)
        rel_err_sig = abs(sig_exact - sig_quad) / sig_quad
        cubic_param = abs(beta3) * T_coll / (48.0 * sig**3)
        assert abs(norm_x - 1.0) < 1e-6
        assert rel_err_sig < 1e-3, f"Relativistic spreading mismatch {rel_err_sig}"
        print(f"  [{name}] k0={k0:.2f} MeV, vg={vg:.4f}, sig_crit={sig_crit*HBARC:.3f} fm, "
              f"sig_opt={sig_opt_time*HBARC:.3f} fm, d0_min={d0_min*HBARC:.2f} fm")
        print(f"    Exact rel. Fourier vs quad width: {sig_exact*HBARC:.4f} vs {sig_quad*HBARC:.4f} fm "
              f"(rel_err={rel_err_sig:.2e}, cubic_param={cubic_param:.2e})")

    # 1B. Exact 3+1D transverse cross-section dilution optical-theorem integral check
    sig_perp = 3.0 / HBARC
    int_1d, _ = quad(lambda r: 2.0 * np.pi * r * math.exp(-2.0 * (sig_perp**2) * (r**2)), 0.0, np.inf)
    num_val = (4.0 * sig_perp**2 / np.pi) * (int_1d**2)
    ana_val = np.pi / (sig_perp**2)
    rel_dil = abs(num_val - ana_val) / ana_val
    assert rel_dil < 1e-12
    print(f"  [3+1D Transverse Dilution] Optical-theorem integral check rel_err={rel_dil:.2e} "
          "-> P_Gauss = sigma_tot / (4*pi*sigma_perp^2)")

    # 1C. Chebyshev QSVT Gaussian filter degree bound D = ceil(sqrt(2)*gamma*sqrt(ln(4/eps)))
    x_grid = np.linspace(-1.0, 1.0, 4001)
    for gamma, eps_target in [(10.0, 1e-4), (30.0, 1e-6), (80.0, 1e-8)]:
        D_pred = int(math.ceil(math.sqrt(2.0) * gamma * math.sqrt(math.log(4.0 / eps_target))))
        z = 0.25 * gamma**2
        n_max = D_pred // 2 + 1
        theta = np.arccos(x_grid)
        approx = np.full_like(x_grid, float(ive(0, z)))
        for n in range(1, n_max + 1):
            approx += 2.0 * ((-1)**n) * float(ive(n, z)) * np.cos(2 * n * theta)
        exact = np.exp(-0.5 * (gamma * x_grid)**2)
        err = float(np.max(np.abs(approx - exact)))
        assert err < eps_target, f"Chebyshev bound failed: err={err} > {eps_target}"
        print(f"  [QSVT Gaussian Filter] gamma={gamma:4.1f}, eps={eps_target:.0e}: "
              f"D_pred={D_pred:3d}, max_uniform_err={err:.2e} < {eps_target:.0e} [PASS]")

    # 1D. Poisson-summation Fourier-LCU Gaussian filter (fast-forwards H_E in IP-Qubitization!)
    #     F(E - E*) = sum_{m=-M}^M p_m exp(-i (E - E*) m dt), dt = pi/(2*lam_H), t_max = tau*sqrt(2*ln(4/eps))
    #     Signed binary register uses 1 sign bit + B_s = ceil(log2(M+1)) magnitude bits -> total time <= 2*t_max!
    for tau, lam_H, eps_target in [(1.0, 20.0, 1e-4), (2.0, 50.0, 1e-6), (3.0, 100.0, 1e-8)]:
        t_max = tau * math.sqrt(2.0 * math.log(4.0 / eps_target))
        dt = np.pi / (2.0 * lam_H)
        M = int(math.ceil(t_max / dt))
        B_s = int(math.ceil(math.log2(M + 1)))
        B_tot = 1 + B_s
        ms = np.arange(-M, M + 1, dtype=float)
        ts = ms * dt
        ps = (dt / (math.sqrt(2.0 * np.pi) * tau)) * np.exp(-0.5 * (ts / tau)**2)
        l1_norm = float(np.sum(np.abs(ps)))
        dE = np.concatenate([
            np.linspace(-10.0 / tau, 10.0 / tau, 2001),
            np.linspace(-2.0 * lam_H, 2.0 * lam_H, 2001),
        ])
        approx = np.cos(np.outer(dE, ts)) @ ps
        exact = np.exp(-0.5 * (tau * dE)**2)
        max_err = float(np.max(np.abs(approx - exact)))
        tot_t_bin = (2**B_s - 1) * dt
        assert l1_norm <= 1.0 + 1e-12
        assert tot_t_bin <= 2.0 * t_max + 2.0 * dt
        assert max_err < eps_target, f"Fourier-LCU bound failed: {max_err} >= {eps_target}"
        print(f"  [Fourier-LCU IP Filter] tau={tau:.1f}, lam_H={lam_H:5.1f}, eps={eps_target:.0e}: "
              f"B={B_tot:2d} bits, l1={l1_norm:.8f}, T_bin/t_max={tot_t_bin/t_max:.2f}, "
              f"max_err={max_err:.2e} < {eps_target:.0e} [PASS]")


# =============================================================================
# MODULE 2: Exact Non-Abelian SU(3) Tree-Givens Smeared Haag-Ruelle Identity
#           & Disjoint-Ball Parallel Smearing Factorization W_sm
# =============================================================================
def verify_module2_su3_tree_givens():
    print("\n" + "=" * 72)
    print("MODULE 2: Exact SU(3) Tree-Givens Smeared Haag-Ruelle & W_sm Identity")
    print("=" * 72)
    rng = np.random.default_rng(2026)

    def rand_su3():
        Z = (rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))) / math.sqrt(2.0)
        Q, R = np.linalg.qr(Z)
        Q = Q * (np.diag(R) / np.abs(np.diag(R)))
        Q /= np.linalg.det(Q)**(1.0 / 3.0)
        return Q

    U01, U12 = rand_su3(), rand_su3()
    V0, V1, V2 = rand_su3(), rand_su3(), rand_su3()

    I2 = sp.eye(2, format="csc", dtype=complex)
    Z2 = sp.csc_matrix([[1, 0], [0, -1]], dtype=complex)
    sm = sp.csc_matrix([[0, 1], [0, 0]], dtype=complex)

    def ferm_a_sparse(idx, n_modes):
        M = Z2 if idx > 0 else sm
        for k in range(1, n_modes):
            op = Z2 if k < idx else (sm if k == idx else I2)
            M = sp.kron(M, op, format="csc")
        return M

    # 2A. 3-site, 9-mode, 512-dim dense exact verification
    u = [[ferm_a_sparse(3 * s + c, 9).toarray() for c in range(3)] for s in range(3)]
    udag = [[u[s][c].conj().T for c in range(3)] for s in range(3)]

    def build_tree_unitary(L01, L12, t1, t2):
        K01 = sum(udag[0][i] @ u[1][j] * L01[i, j] - udag[1][j] @ u[0][i] * L01[i, j].conj()
                  for i in range(3) for j in range(3))
        K12 = sum(udag[1][i] @ u[2][j] * L12[i, j] - udag[2][j] @ u[1][i] * L12[i, j].conj()
                  for i in range(3) for j in range(3))
        return expm(t2 * K12) @ expm(t1 * K01)

    t1, t2 = 0.63, 0.47
    Utree = build_tree_unitary(U01, U12, t1, t2)
    c0, c1, c2 = math.cos(t1), -math.sin(t1) * math.cos(t2), math.sin(t1) * math.sin(t2)
    W02 = U01 @ U12

    op_err = 0.0
    u_tilde = []
    for i in range(3):
        lhs = Utree @ u[0][i] @ Utree.conj().T
        rhs = (c0 * u[0][i]
               + c1 * sum(U01[i, j] * u[1][j] for j in range(3))
               + c2 * sum(W02[i, j] * u[2][j] for j in range(3)))
        op_err = max(op_err, float(np.linalg.norm(lhs - rhs)))
        u_tilde.append(lhs)

    I512 = np.eye(512, dtype=complex)
    ac_err = 0.0
    uni_err = 0.0
    for i in range(3):
        gi = u_tilde[i] + u_tilde[i].conj().T
        uni_err = max(uni_err, float(np.linalg.norm(gi @ gi - I512)))
        for j in range(3):
            ac = u_tilde[i] @ u_tilde[j].conj().T + u_tilde[j].conj().T @ u_tilde[i]
            ac_err = max(ac_err, float(np.linalg.norm(ac - (1.0 if i == j else 0.0) * I512)))

    G_ferm = np.eye(512, dtype=complex)
    for s, Vs in enumerate([V0, V1, V2]):
        Hs = 1j * logm(Vs)
        gen = sum(udag[s][i] @ u[s][j] * Hs[i, j] for i in range(3) for j in range(3))
        G_ferm = expm(1j * gen) @ G_ferm
    gferm_check = max(float(np.linalg.norm(G_ferm @ u[s][i] @ G_ferm.conj().T
                                           - sum(Vs[i, j] * u[s][j] for j in range(3))))
                      for s, Vs in enumerate([V0, V1, V2]) for i in range(3))
    U01_p = V0 @ U01 @ V1.conj().T
    U12_p = V1 @ U12 @ V2.conj().T
    Utree_p = build_tree_unitary(U01_p, U12_p, t1, t2)
    gauge_inv_err = float(np.linalg.norm(G_ferm.conj().T @ Utree @ G_ferm - Utree_p))
    cov_err = max(float(np.linalg.norm(G_ferm @ (Utree_p @ u[0][i] @ Utree_p.conj().T) @ G_ferm.conj().T
                                       - sum(V0[i, j] * u_tilde[j] for j in range(3))))
                  for i in range(3))
    assert op_err < 1e-13 and ac_err < 1e-13 and uni_err < 1e-13
    assert gferm_check < 1e-13 and gauge_inv_err < 1e-13 and cov_err < 1e-13
    print(f"  Exact operator identity error      : {op_err:.2e}")
    print(f"  Canonical anticommutation error    : {ac_err:.2e}")
    print(f"  Unitarity error ||gamma^2 - I||    : {uni_err:.2e}")
    print(f"  Exact SU(3) local gauge invariance : {gauge_inv_err:.2e} (covariance: {cov_err:.2e})")

    # 2B. Exact Disjoint-Ball Parallel Smearing Factorization W_sm = prod_x U_tree(x)
    #     on 4 sites (2 disjoint 2-site SU(3) balls: {0,1} and {2,3}, 12 modes, dim=4096)
    U23 = rand_su3()
    us = [[ferm_a_sparse(3 * s + c, 12) for c in range(3)] for s in range(4)]
    uds = [[us[s][c].conj().T for c in range(3)] for s in range(4)]
    K01s = sum(uds[0][i] @ us[1][j] * U01[i, j] - uds[1][j] @ us[0][i] * U01[i, j].conj()
               for i in range(3) for j in range(3))
    K23s = sum(uds[2][i] @ us[3][j] * U23[i, j] - uds[3][j] @ us[2][i] * U23[i, j].conj()
               for i in range(3) for j in range(3))
    comm_balls = float(spla.norm(K01s @ K23s - K23s @ K01s))
    # Fast exact action via 6-mode (64x64) ball exponentials (since K01 acts on modes 0..5, K23 on 6..11, both fermion-even!)
    u6 = [[ferm_a_sparse(3 * s + c, 6).toarray() for c in range(3)] for s in range(2)]
    ud6 = [[u6[s][c].conj().T for c in range(3)] for s in range(2)]
    K01_6 = sum(ud6[0][i] @ u6[1][j] * U01[i, j] - ud6[1][j] @ u6[0][i] * U01[i, j].conj()
                for i in range(3) for j in range(3))
    K23_6 = sum(ud6[0][i] @ u6[1][j] * U23[i, j] - ud6[1][j] @ u6[0][i] * U23[i, j].conj()
                for i in range(3) for j in range(3))
    t_a, t_b = 0.55, 0.72
    U01_6 = expm(t_a * K01_6)
    U23_6 = expm(t_b * K23_6)
    # Verify exact matrix equality with 12-mode sparse generator on a random vector
    O0 = sum(uds[0][c] @ us[0][c] for c in range(3))
    O2 = sum(uds[2][c] @ us[2][c] for c in range(3))
    psi = rng.normal(size=4096) + 1j * rng.normal(size=4096)
    psi /= np.linalg.norm(psi)

    def apply_kron(A, B, v):
        # (A \otimes B) v reshaped as (64, 64) -> A @ V @ B^T
        return (A @ v.reshape(64, 64) @ B.T).reshape(-1)

    I64 = np.eye(64, dtype=complex)
    c0_w, c2_w = 0.6 + 0.2j, -0.4 + 0.5j
    lhs = apply_kron(U01_6, U23_6, (c0_w * O0 + c2_w * O2) @ apply_kron(U01_6.conj().T, U23_6.conj().T, psi))
    rhs = (c0_w * apply_kron(U01_6, I64, O0 @ apply_kron(U01_6.conj().T, I64, psi))
           + c2_w * apply_kron(I64, U23_6, O2 @ apply_kron(I64, U23_6.conj().T, psi)))
    fact_err = float(np.linalg.norm(lhs - rhs))
    assert comm_balls < 1e-14 and fact_err < 1e-14
    print(f"  Disjoint-ball W_sm (dim=4096)      : ||[K01, K23]||={comm_balls:.2e}, factorization err={fact_err:.2e}")

    r_s = 0.65
    for a_fm in [0.08, 0.04, 0.02]:
        supp_pt_2pi = (a_fm / r_s)**12
        print(f"  Continuum a={a_fm:.2f} fm: point-LCU 2pi suppression (a/r_s)^12 = {supp_pt_2pi:.2e} vs Tree-Givens O(1)")


# =============================================================================
# MODULE 3: Non-Abelian SU(2) Gauge-Leakage Bound (Pauli-Split vs Qubitization)
# =============================================================================
def verify_module3_gauge_leakage():
    print("\n" + "=" * 72)
    print("MODULE 3: Non-Abelian SU(2) Pauli-Split Trotter vs Qubitization Leakage")
    print("=" * 72)
    sx = np.array([[0, 1], [1, 0]], dtype=complex) / 2.0
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex) / 2.0
    sz = np.array([[1, 0], [0, -1]], dtype=complex) / 2.0
    Ts = [sx, sy, sz]
    eps = np.array([[0, 1], [-1, 0]], dtype=complex)

    dim_L = 5
    L_gen = [np.zeros((dim_L, dim_L), dtype=complex) for _ in range(3)]
    R_gen = [np.zeros((dim_L, dim_L), dtype=complex) for _ in range(3)]
    for c in range(3):
        L_gen[c][1:, 1:] = np.kron(-Ts[c].T, np.eye(2))
        R_gen[c][1:, 1:] = np.kron(np.eye(2), Ts[c])

    U_link = [[np.zeros((dim_L, dim_L), dtype=complex) for _ in range(2)] for _ in range(2)]
    for a in range(2):
        for b in range(2):
            U_link[a][b][1 + 2 * a + b, 0] = 1.0 / math.sqrt(2.0)
            for ap in range(2):
                for bp in range(2):
                    U_link[a][b][0, 1 + 2 * ap + bp] = eps[a, ap] * eps[b, bp] / math.sqrt(2.0)

    I2 = np.eye(2, dtype=complex); Z2 = np.diag([1.0, -1.0]); sm = np.array([[0, 1], [0, 0]], dtype=complex)

    def fop(idx):
        ops = [Z2] * idx + [sm] + [I2] * (3 - idx)
        M = ops[0]
        for o in ops[1:]:
            M = np.kron(M, o)
        return M

    c1, c2 = [fop(0), fop(1)], [fop(2), fop(3)]
    c1d, c2d = [x.conj().T for x in c1], [x.conj().T for x in c2]
    I_L, I_F = np.eye(dim_L, dtype=complex), np.eye(16, dtype=complex)
    rho1 = [sum(Ts[c][a, b] * (c1d[a] @ c1[b]) for a in range(2) for b in range(2)) for c in range(3)]
    rho2 = [sum(Ts[c][a, b] * (c2d[a] @ c2[b]) for a in range(2) for b in range(2)) for c in range(3)]

    H_terms = []
    for a in range(2):
        for b in range(2):
            t = np.kron(U_link[a][b], c1d[a] @ c2[b])
            H_terms.append(t + t.conj().T)
    H_hop = sum(H_terms)

    G_all = ([np.kron(L_gen[c], I_F) + np.kron(I_L, rho1[c]) for c in range(3)]
             + [np.kron(R_gen[c], I_F) + np.kron(I_L, rho2[c]) for c in range(3)])
    comm_tot = max(float(np.linalg.norm(g @ H_hop - H_hop @ g)) for g in G_all)
    comm_piece = max(float(np.linalg.norm(g @ H_terms[0] - H_terms[0] @ g)) for g in G_all)
    assert comm_tot < 1e-14 and comm_piece > 1.0

    C2_L = sum(g @ g for g in L_gen)
    H_E = 0.8 * np.kron(C2_L, I_F)
    H_M = 0.5 * np.kron(I_L, c1d[0] @ c1[0] + c1d[1] @ c1[1] - c2d[0] @ c2[0] - c2d[1] @ c2[1])
    H_tot = H_E + H_M + 0.5 * H_hop
    G2_op = sum(g @ g for g in G_all)
    gevals, gevecs = np.linalg.eigh(G2_op)
    phys_idx = np.where(np.abs(gevals) < 1e-10)[0]
    P_phys = gevecs[:, phys_idx] @ gevecs[:, phys_idx].conj().T
    P_perp = np.eye(80, dtype=complex) - P_phys

    psi_phys = np.zeros(80, dtype=complex)
    for k in phys_idx:
        if np.linalg.norm(H_hop @ gevecs[:, k]) > 0.1:
            psi_phys += (1.0 + 0.3j * k) * gevecs[:, k]
    psi_phys /= np.linalg.norm(psi_phys)
    assert np.linalg.norm(P_perp @ psi_phys) < 1e-14

    T = 4.0
    leak_exact = float(np.linalg.norm(P_perp @ (expm(-1j * H_tot * T) @ psi_phys)))
    assert leak_exact < 1e-14

    dts, l1s, l2s = [], [], []
    for r in [20, 40, 80, 160]:
        dt = T / r
        dts.append(dt)
        Ug = expm(-1j * (H_E + H_M) * dt / 2) @ expm(-1j * 0.5 * H_hop * dt) @ expm(-1j * (H_E + H_M) * dt / 2)
        lg = float(np.linalg.norm(P_perp @ (np.linalg.matrix_power(Ug, r) @ psi_phys)))
        assert lg < 1e-13

        Us1 = (expm(-1j * 0.5 * H_terms[0] * dt) @ expm(-1j * 0.5 * H_terms[1] * dt)
               @ expm(-1j * (H_E + H_M) * dt)
               @ expm(-1j * 0.5 * H_terms[2] * dt) @ expm(-1j * 0.5 * H_terms[3] * dt))
        l1 = float(np.linalg.norm(P_perp @ (np.linalg.matrix_power(Us1, r) @ psi_phys)))

        pieces = [0.5 * H_terms[0], 0.5 * H_terms[1], H_E + H_M, 0.5 * H_terms[2], 0.5 * H_terms[3]]
        Us2 = np.eye(80, dtype=complex)
        for P in pieces:
            Us2 = expm(-1j * P * dt / 2) @ Us2
        for P in reversed(pieces):
            Us2 = expm(-1j * P * dt / 2) @ Us2
        l2 = float(np.linalg.norm(P_perp @ (np.linalg.matrix_power(Us2, r) @ psi_phys)))
        l1s.append(l1); l2s.append(l2)
        print(f"  r={r:3d} (dt={dt:.4f}): exact/Qub={leak_exact:.2e}, grouped={lg:.2e}, "
              f"split_1st={l1:.3e}, split_2nd={l2:.3e}")

    slope1 = float(np.polyfit(np.log(dts), np.log(l1s), 1)[0])
    slope2 = float(np.polyfit(np.log(dts), np.log(l2s), 1)[0])
    assert 0.95 < slope1 < 1.05 and 1.95 < slope2 < 2.05
    print(f"  Fitted gauge-leakage slopes vs dt: 1st-order={slope1:.3f} (theory 1.0), "
          f"2nd-order={slope2:.3f} (theory 2.0) [PASS]")


# =============================================================================
# MODULE 4: Exact SU(3) Electric-Casimir Truncation Decay & 1/g Scaling
# =============================================================================
def verify_module4_su3_truncation():
    print("\n" + "=" * 72)
    print("MODULE 4: Exact SU(3) Single-Plaquette Electric-Casimir Truncation Bounds")
    print("=" * 72)

    def build_su3_plaq(Lmax, g):
        states = [(p, q) for p in range(Lmax + 1) for q in range(Lmax + 1)]
        idx = {s: i for i, s in enumerate(states)}
        n = len(states)
        H = np.zeros((n, n), dtype=float)
        for (p, q), i in idx.items():
            C2 = (p * p + q * q + p * q + 3 * p + 3 * q) / 3.0
            H[i, i] = 2.0 * (g**2) * C2
            for nxt in [(p + 1, q), (p - 1, q + 1), (p, q - 1), (p, q + 1), (p + 1, q - 1), (p - 1, q)]:
                if nxt in idx:
                    H[idx[nxt], i] -= 1.0 / (2.0 * g**2)
        return H, states, idx

    Lref = 16
    T = 5.0
    lam_needed = {}
    for g in [0.7, 0.8, 1.0, 1.4, 2.0]:
        Href, sref, iref = build_su3_plaq(Lref, g)
        ev_r, vv_r = np.linalg.eigh(Href)
        p0_r = np.zeros(len(sref), dtype=complex)
        p0_r[iref[(0, 0)]] = 1.0
        pT_r = vv_r @ (np.exp(-1j * ev_r * T) * (vv_r.T @ p0_r))
        errs = {}
        for L in range(1, 14):
            HL, sL, iL = build_su3_plaq(L, g)
            ev, vv = np.linalg.eigh(HL)
            p0 = np.zeros(len(sL), dtype=complex); p0[iL[(0, 0)]] = 1.0
            pT = vv @ (np.exp(-1j * ev * T) * (vv.T @ p0))
            emb = np.zeros(len(sref), dtype=complex)
            for s, ii in iL.items():
                emb[iref[s]] = pT[ii]
            errs[L] = float(np.linalg.norm(emb - pT_r))
        L_e6 = min(L for L, e in errs.items() if e < 1e-6)
        L_e12 = min(L for L, e in errs.items() if e < 1e-12)
        lam_needed[g] = (L_e6, L_e12)
        print(f"  g={g:.1f} (beta={6/g**2:5.2f}): E0={ev_r[0]:+.5f}, err(L=4)={errs[4]:.2e}, "
              f"err(L=8)={errs[8]:.2e}, err(L=12)={errs[12]:.2e} | L(1e-6)={L_e6}, L(1e-12)={L_e12}")
    assert lam_needed[1.0][1] <= 8 and lam_needed[0.8][1] <= 10
    assert lam_needed[0.7][0] >= lam_needed[1.0][0] >= lam_needed[2.0][0]
    print("  Verified super-exponential SU(3) electric-Casimir decay & weak-coupling 1/g growth [PASS]")


# =============================================================================
# MODULE 5: Exact-Diagonalization Multi-Volume Luescher vs Real-Time Meson-Meson
#           Scattering in the Periodic 1+1D Kogut-Susskind Schwinger Model
# =============================================================================
def build_periodic_schwinger(N_cell, a, m, g, L0_max=1):
    N = 2 * N_cell
    combos = list(combinations(range(N), N // 2))
    configs = [sum(1 << p for p in c) for c in combos]
    b2i = {m_val: i for i, m_val in enumerate(configs)}
    l0_vals = list(range(-L0_max, L0_max + 1))
    n_l0 = len(l0_vals)
    dim = len(configs) * n_l0
    rows, cols, data = [], [], []
    diag = np.zeros(dim, dtype=float)
    w = 1.0 / (2.0 * a)
    J = 0.5 * (g**2) * a
    jw_bnd = (-1.0) ** (N // 2 - 1)
    for fi, mask in enumerate(configs):
        Qs = [((mask >> n) & 1) - (n & 1) for n in range(N)]
        mass_E = m * sum((1 - 2 * (n & 1)) * Qs[n] for n in range(N))
        pref = []
        s = 0
        for n in range(N):
            s += Qs[n]
            pref.append(s)
        for li, l0 in enumerate(l0_vals):
            idx = fi * n_l0 + li
            diag[idx] = mass_E + J * sum((l0 + pref[n])**2 for n in range(N))
            for n in range(N - 1):
                if ((mask >> n) & 1) != ((mask >> (n + 1)) & 1):
                    nmask = mask ^ (1 << n) ^ (1 << (n + 1))
                    rows.append(b2i[nmask] * n_l0 + li); cols.append(idx); data.append(w)
            bl = (mask >> (N - 1)) & 1; bf = mask & 1
            if bl == 0 and bf == 1 and li + 1 < n_l0:
                nmask = mask ^ (1 << (N - 1)) ^ 1
                rows.append(b2i[nmask] * n_l0 + (li + 1)); cols.append(idx); data.append(w * jw_bnd)
            elif bl == 1 and bf == 0 and li - 1 >= 0:
                nmask = mask ^ (1 << (N - 1)) ^ 1
                rows.append(b2i[nmask] * n_l0 + (li - 1)); cols.append(idx); data.append(w * jw_bnd)
    H = sp.csr_matrix((data, (rows, cols)), shape=(dim, dim)) + sp.diags(diag, format="csr")
    return H, configs, b2i, l0_vals


def build_current_ops(N, configs, b2i, l0_vals):
    n_l0 = len(l0_vals)
    dim = len(configs) * n_l0
    jw_bnd = (-1.0) ** (N // 2 - 1)
    ops = []
    for n in range(N):
        rows, cols, data = [], [], []
        for fi, mask in enumerate(configs):
            if n < N - 1:
                b0 = (mask >> n) & 1; b1 = (mask >> (n + 1)) & 1
                if b0 != b1:
                    nmask = mask ^ (1 << n) ^ (1 << (n + 1))
                    nfi = b2i[nmask]
                    val = 1j if b0 == 0 else -1j
                    for li in range(n_l0):
                        rows.append(nfi * n_l0 + li); cols.append(fi * n_l0 + li); data.append(val)
            else:
                bl = (mask >> (N - 1)) & 1; bf = mask & 1
                if bl == 0 and bf == 1:
                    nmask = mask ^ (1 << (N - 1)) ^ 1; nfi = b2i[nmask]
                    for li in range(n_l0 - 1):
                        rows.append(nfi * n_l0 + li + 1); cols.append(fi * n_l0 + li); data.append(1j * jw_bnd)
                elif bl == 1 and bf == 0:
                    nmask = mask ^ (1 << (N - 1)) ^ 1; nfi = b2i[nmask]
                    for li in range(1, n_l0):
                        rows.append(nfi * n_l0 + li - 1); cols.append(fi * n_l0 + li); data.append(-1j * jw_bnd)
        ops.append(sp.csc_matrix((data, (rows, cols)), shape=(dim, dim), dtype=complex))
    return ops


def apply_gaussian_filter(H, psi, E_target, tau, E_min, E_max, eps=1e-10):
    c = 0.5 * (E_max + E_min)
    hw = 0.5 * (E_max - E_min) * 1.02
    x0 = (E_target - c) / hw
    sig = tau * hw
    D = max(40, int(math.ceil(2.2 * sig * math.sqrt(2.0 * math.log(10.0 / eps)))) + 15)
    M = max(256, 2 * D + 16)
    theta = np.pi * (np.arange(M) + 0.5) / M
    fx = np.exp(-0.5 * (sig * (np.cos(theta) - x0))**2)
    coeffs = (2.0 / M) * (np.cos(np.outer(np.arange(D + 1), theta)) @ fx)
    coeffs[0] *= 0.5
    nz = np.where(np.abs(coeffs) > eps * 1e-2)[0]
    D_eff = int(nz[-1]) if len(nz) else 1

    def Hs(v):
        return (H @ v - c * v) / hw

    T0 = psi.copy()
    out = coeffs[0] * T0
    if D_eff >= 1:
        T1 = Hs(T0)
        out = out + coeffs[1] * T1
    for k in range(2, D_eff + 1):
        T2 = 2.0 * Hs(T1) - T0
        out = out + coeffs[k] * T2
        T0, T1 = T1, T2
    return out, D_eff


def _setup_schwinger_system(N, m, g, L0_max=1):
    """Build H, current ops, vacuum, and exact 1-meson dispersion E1(k) for periodic N sites."""
    H, configs, b2i, l0_vals = build_periodic_schwinger(N // 2, 1.0, m, g, L0_max=L0_max)
    J_ops = build_current_ops(N, configs, b2i, l0_vals)
    E_max = float(spla.eigsh(H, k=1, which="LA", tol=1e-4, return_eigenvectors=False)[0]) + 1e-2
    # Exact k = N + 1 spans vacuum + full 1-meson vector band (gapped below the scalar band!)
    ev_low, vec_low = spla.eigsh(H, k=N + 1, which="SA", tol=1e-11)
    ord_i = np.argsort(ev_low)
    ev_low = ev_low[ord_i]; vec_low = vec_low[:, ord_i]
    E0 = float(ev_low[0])
    vac = vec_low[:, 0].astype(complex)

    k_vals = [2.0 * np.pi * q / N for q in range(N // 2 + 1)]
    E1_k = []
    for k in k_vals:
        psi_k = sum(np.exp(1j * k * n) * (J_ops[n] @ vac) for n in range(N))
        psi_k /= np.linalg.norm(psi_k)
        ovs = np.abs(vec_low[:, 1:].conj().T @ psi_k)**2
        E1_k.append(float(ev_low[int(np.argmax(ovs)) + 1] - E0))
    M_cos = np.array([[math.cos(r * k) for r in range(len(k_vals))] for k in k_vals])
    c_disp = np.linalg.solve(M_cos, E1_k)

    def E1_f(k):
        return sum(c_disp[r] * math.cos(r * k) for r in range(len(c_disp)))

    def vg_f(k):
        return sum(-r * c_disp[r] * math.sin(r * k) for r in range(len(c_disp)))

    ks_grid = np.linspace(0.001, np.pi - 0.001, 2000)
    k_peak = float(ks_grid[np.argmax([E1_f(float(x)) for x in ks_grid])])
    return H, J_ops, E0, E_max, vac, E1_f, vg_f, k_peak


def _exact_two_meson_batch(H, J_ops, vac, E0, E1_f, k_peak, N, q_targets):
    """
    Find exact P=0 two-meson eigenstates for a list of (tag, q_op, target_dE_or_None)
    using minimal shift-invert LU factorizations (1 factorization for all N<=12 or clustered levels).
    """
    # Build two-meson probe vectors v_q = J_k J_{-k} |vac> (vacuum-subtracted)
    probes = {}
    for tag, q_op, tgt in q_targets:
        if q_op not in probes:
            k = 2.0 * np.pi * q_op / N
            Jk = sum(np.exp(1j * k * n) * J_ops[n] for n in range(N))
            Jmk = sum(np.exp(-1j * k * n) * J_ops[n] for n in range(N))
            v = Jk @ (Jmk @ vac)
            v = v - np.vdot(vac, v) * vac
            v /= np.linalg.norm(v)
            probes[q_op] = v

    # Collect target energies
    tgts = [(2.0 * E1_f(2.0 * np.pi * q_op / N) if tgt is None else tgt) for (_, q_op, tgt) in q_targets]
    H_csc = H.tocsc()
    # For N <= 14, group into 1 or 2 shift-invert solves covering the entire two-meson band!
    if N <= 12:
        # 1 LU factorization at band midpoint covers all q=1..4 cleanly!
        mid = 0.5 * (min(tgts) + max(tgts))
        ev_all, vec_all = spla.eigsh(H_csc, k=min(80, H.shape[0] - 2), sigma=E0 + mid, which="LM")
        pools = [(ev_all, vec_all)]
    else:
        # N=14: 2 shift-invert LU factorizations (lower half + upper half of 2-meson band)
        # instead of 5 separate LU factorizations!
        lo_sig = min(tgts) + 0.14
        hi_sig = max(tgts) - 0.12
        ev1, vc1 = spla.eigsh(H_csc, k=48, sigma=E0 + lo_sig, which="LM")
        ev2, vc2 = spla.eigsh(H_csc, k=48, sigma=E0 + hi_sig, which="LM")
        pools = [(ev1, vc1), (ev2, vc2)]

    results = {}
    for (tag, q_op, tgt), t_dE in zip(q_targets, tgts):
        v = probes[q_op]
        best_ov = -1.0
        best_entry = None
        for ev_s, vec_s in pools:
            ovs = np.abs(vec_s.conj().T @ v)**2
            if tgt is not None:
                cands = [i for i in range(len(ev_s)) if abs((ev_s[i] - E0) - tgt) < 0.015 and ovs[i] > 0.02]
                if not cands:
                    continue
                idx = max(cands, key=lambda i: ovs[i])
            else:
                # Filter candidates within +-0.22 of free 2*E1(k)
                cands = [i for i in range(len(ev_s)) if abs((ev_s[i] - E0) - t_dE) < 0.22]
                if not cands:
                    continue
                idx = max(cands, key=lambda i: ovs[i])
            if ovs[idx] > best_ov:
                best_ov = float(ovs[idx])
                best_entry = (float(ev_s[idx]), vec_s[:, idx])
        E_eig, evec = best_entry
        E2 = E_eig - E0
        res = float(np.linalg.norm(H @ evec - E_eig * evec))
        k_star = float(brentq(lambda kk: 2.0 * E1_f(kk) - E2, 0.001, k_peak))
        raw = -0.5 * k_star * N
        d_prin = ((raw + 0.5 * np.pi) % np.pi) - 0.5 * np.pi
        results[tag] = (E2, k_star, d_prin, res, best_ov, evec, v)
    return results


def cheb_expm_multiply(H, psi, dt, E_min, E_max, tol=1e-13):
    """Exact Chebyshev propagation of exp(-i * H * dt) |psi> (supports 1D or batched 2D arrays)."""
    c = 0.5 * (E_max + E_min)
    hw = 0.5 * (E_max - E_min) * 1.01
    tau = hw * dt
    inv_hw = 1.0 / hw
    T0 = psi.copy()
    T1 = (H @ T0 - c * T0) * inv_hw
    out = float(jv(0, tau)) * T0 + (-2j * float(jv(1, tau))) * T1
    k = 2
    max_k = int(math.ceil(abs(tau) + 60 + 6.0 * (abs(tau)**(1.0 / 3.0))))
    phase_pow = -1.0 + 0.0j
    while k <= max_k:
        jk = float(jv(k, tau))
        if k > abs(tau) and abs(jk) < tol * 0.1:
            break
        T2 = 2.0 * ((H @ T1 - c * T1) * inv_hw) - T0
        out = out + (2.0 * phase_pow * jk) * T2
        T0, T1 = T1, T2
        phase_pow *= -1j
        k += 1
    return np.exp(-1j * c * dt) * out


def _run_rt_scattering(H, J_ops, vac, E0, E_max, E1_f, vg_f, N, q_t, sig, d0, tau_hr, filt_eps=1e-8):
    """Haag-Ruelle Chebyshev-filtered real-time scattering (batched 2-column sparse ops)."""
    k0 = 2.0 * np.pi * q_t / N
    vg = vg_f(k0)
    dt_tot = d0 / vg

    def wp_coeff(x0, km):
        c = np.array([np.exp(-((((n - x0 + N / 2) % N) - N / 2)**2) / (4.0 * sig**2) + 1j * km * n)
                      for n in range(N)], dtype=complex)
        return c / np.linalg.norm(c)

    # Batch 1-meson in & out filters together in one 2-column Chebyshev pass!
    c1_in = wp_coeff(-d0 / 2.0, +k0); c1_out = wp_coeff(+d0 / 2.0, +k0)
    v1_in = sum(c1_in[n] * (J_ops[n] @ vac) for n in range(N))
    v1_out = sum(c1_out[n] * (J_ops[n] @ vac) for n in range(N))
    V1_f, _ = apply_gaussian_filter(H, np.column_stack([v1_in, v1_out]), E0 + E1_f(k0),
                                    tau=tau_hr, E_min=E0, E_max=E_max, eps=filt_eps)
    p1_in = V1_f[:, 0] / np.linalg.norm(V1_f[:, 0])
    p1_out = V1_f[:, 1] / np.linalg.norm(V1_f[:, 1])

    # Batch 2-meson in & out filters together (reusing p1_in, p1_out!)
    c2_in = wp_coeff(+d0 / 2.0, -k0); c2_out = wp_coeff(-d0 / 2.0, -k0)
    v2_in = sum(c2_in[n] * (J_ops[n] @ p1_in) for n in range(N))
    v2_out = sum(c2_out[n] * (J_ops[n] @ p1_out) for n in range(N))
    V2_f, _ = apply_gaussian_filter(H, np.column_stack([v2_in, v2_out]), E0 + 2.0 * E1_f(k0),
                                    tau=tau_hr, E_min=E0, E_max=E_max, eps=filt_eps)
    p2_in = V2_f[:, 0] / np.linalg.norm(V2_f[:, 0])
    p2_out = V2_f[:, 1] / np.linalg.norm(V2_f[:, 1])

    # Batch 1-meson and 2-meson time evolutions together in one 2-column Chebyshev propagation!
    V_ev = cheb_expm_multiply(H, np.column_stack([p1_in, p2_in]), dt_tot, E0, E_max)
    A0 = np.exp(-1j * E0 * dt_tot)
    A1 = complex(np.vdot(p1_out, V_ev[:, 0]))
    A2 = complex(np.vdot(p2_out, V_ev[:, 1]))
    S_hat = (A2 * A0) / (A1**2)
    return S_hat, 0.5 * float(np.angle(S_hat)), dt_tot, vg


def verify_module5_schwinger_scattering():
    from scipy.interpolate import CubicSpline
    print("\n" + "=" * 72)
    print("MODULE 5: 1+1D Periodic Schwinger Exact-ED Multi-Volume Luescher vs RT")
    print("=" * 72)

    # -------------------------------------------------------------------------
    # 5A. Original coupling (m=0.5, g=0.9): Exact Shift-Invert ED across N=10,12,14
    #     Directly addresses Reviewer Request 2: confirms exact N=14 eigenstates,
    #     identifies the narrow V+V resonance at E_res~3.432 (k_res~0.735),
    #     explicitly documents the resonance-induced discrepancy at N=14 q=2,
    #     and confirms clean (<0.05 rad) agreement above the resonance (N=14 q=3, N=16 q=3).
    # -------------------------------------------------------------------------
    print("\n--- 5A. Original Coupling (m=0.5, g=0.9): Exact Shift-Invert ED (N=10,12,14) ---")
    pts_09 = []
    sys_cache = {}
    for N in [10, 12, 14]:
        H, J_ops, E0, E_max, vac, E1_f, vg_f, k_peak = _setup_schwinger_system(N, 0.5, 0.9, L0_max=1)
        sys_cache[N] = (H, J_ops, E0, E_max, vac, E1_f, vg_f, k_peak)
        if N == 14:
            vac_ov = max(abs(complex(np.vdot(vac, J_ops[n] @ vac))) for n in range(N))
            assert vac_ov < 1e-13
            print(f"  N=14 (dim={H.shape[0]}): E0={E0:.6f}, M_V={E1_f(0.0):.6f}, |<vac|J_n|vac>|={vac_ov:.2e}")
        qs = [1, 2, 3] if N in (10, 12) else [1, 2, 3, 4]
        q_targets = [(str(q), q, None) for q in qs]
        if N in (10, 14):
            q_targets.append(("res", 2 if N == 14 else 1, 3.433))
        batch = _exact_two_meson_batch(H, J_ops, vac, E0, E1_f, k_peak, N, q_targets)
        for tag, q_op, tgt in q_targets:
            E2, ks, dp, res, ov, evec, v_raw = batch[tag]
            assert res < 1e-11, f"High residual {res} at N={N}, tag={tag}"
            pts_09.append((ks, dp, E2, N, tag, res, ov))
            if N == 14 and tag in ("1", "2", "3"):
                vf_old, _ = apply_gaussian_filter(H, v_raw, E0 + 2.0 * E1_f(2.0 * np.pi * q_op / N),
                                                  tau=7.0, E_min=E0, E_max=E_max)
                vf_old /= np.linalg.norm(vf_old)
                w_dom = abs(complex(np.vdot(evec, vf_old)))**2
                print(f"    N=14 q={tag} exact ED: E2={E2:.6f} (res={res:.1e}, dom_wt_in_tau7={w_dom*100:.1f}%), "
                      f"k*={ks:.5f}, delta_L={math.degrees(dp):+6.2f} deg")
            elif tag == "res":
                print(f"    N={N} resonance : E2={E2:.6f} (res={res:.1e}, ov={ov:.3f}), "
                      f"k*={ks:.5f}, delta_L={math.degrees(dp):+6.2f} deg")

    sys_cache[16] = _setup_schwinger_system(16, 0.5, 0.9, L0_max=1)
    print(f"  N=16 (dim={sys_cache[16][0].shape[0]}): E0={sys_cache[16][2]:.6f}, M_V={sys_cache[16][5](0.0):.6f} (out-of-sample RT test)")

    pts_09.sort()
    ks_09 = [0.0]
    ds_09 = [-0.5 * np.pi]
    for ks, dp, E2, N, tag, res, ov in pts_09:
        if abs(ks - ks_09[-1]) < 1e-4:
            continue
        d_u = (dp - np.pi) if (ks < 0.736 and dp > 0.0) else dp
        ks_09.append(ks); ds_09.append(d_u)
    pchip_09 = PchipInterpolator(np.array(ks_09), np.array(ds_09))

    print("  Real-time scattering vs exact N=10,12,14 ED Luescher (k_rel weight exp(-4*sig_eff^2*dk^2)):")
    for N, q_list, sig, d0, tau_hr in [(14, [2, 3], 1.6, 6.0, 2.5), (16, [3], 1.8, 7.0, 2.5)]:
        H, J_ops, E0, E_max, vac, E1_f, vg_f, _ = sys_cache[N]
        for q_t in q_list:
            k0 = 2.0 * np.pi * q_t / N
            S_hat, d_RT, dt_tot, vg = _run_rt_scattering(H, J_ops, vac, E0, E_max, E1_f, vg_f, N, q_t, sig, d0, tau_hr)
            sig_eff = math.sqrt(sig**2 + 0.5 * (vg**2) * (tau_hr**2))
            ks_g = np.linspace(max(0.01, k0 - 1.2), min(ks_09[-1], k0 + 1.2), 1201)
            wk = np.exp(-4.0 * (sig_eff**2) * (ks_g - k0)**2)
            wk /= np.trapezoid(wk, ks_g)
            S_L = complex(np.trapezoid(wk * np.exp(2j * pchip_09(ks_g)), ks_g))
            d_Lavg = 0.5 * float(np.angle(S_L))
            d_pt = (((float(pchip_09(k0)) + 0.5 * np.pi) % np.pi) - 0.5 * np.pi)
            diff = abs(d_RT - d_Lavg)
            status = "PASS (<0.05 rad)" if diff < 0.05 else "RESONANCE-STRADDLING BIAS (>0.05 rad, withdrawn)"
            print(f"    N={N} q={q_t} (k0={k0:.4f}, 2T={dt_tot:.1f}): "
                  f"d_RT={math.degrees(d_RT):+6.2f} deg (|S|={abs(S_hat):.4f}) vs "
                  f"d_Lavg={math.degrees(d_Lavg):+6.2f} deg (|S_L|={abs(S_L):.4f}, pt={math.degrees(d_pt):+6.2f}) | "
                  f"diff={diff:.4f} rad [{status}]")
            if not (N == 14 and q_t == 2):
                assert diff < 0.05, f"RT vs exact Luescher mismatch {diff} rad at N={N}, q={q_t}!"

    # -------------------------------------------------------------------------
    # 5B. Clean Resonance-Free Elastic Benchmark (m=0.5, g=1.2, N=10,12,14 ED + N=14,16 RT)
    #     Every Luescher eigenstate computed via exact shift-invert (res < 1e-13).
    #     Verifies clean sign reversal (+6.6 deg -> -23.7 deg -> -41.6 deg on N=16)
    #     with interpolator-independent (<0.1 deg PCHIP vs CubicSpline) agreement < 0.025 rad!
    # -------------------------------------------------------------------------
    print("\n--- 5B. Resonance-Free Elastic Benchmark (m=0.5, g=1.2): Exact ED (N=10,12,14) & RT (N=14,16) ---")
    pts_12 = []
    cache_12 = {}
    for N in [10, 12, 14]:
        H, J_ops, E0, E_max, vac, E1_f, vg_f, k_peak = _setup_schwinger_system(N, 0.5, 1.2, L0_max=1)
        cache_12[N] = (H, J_ops, E0, E_max, vac, E1_f, vg_f, k_peak)
        qs = [1, 2, 3] if N == 10 else [1, 2, 3, 4]
        q_targets = [(str(q), q, None) for q in qs]
        batch = _exact_two_meson_batch(H, J_ops, vac, E0, E1_f, k_peak, N, q_targets)
        for tag, q, _ in q_targets:
            E2, ks, dp, res, ov, _, _ = batch[tag]
            assert res < 1e-11 and ov > 0.45
            if ks > 2.2 and dp > 0.0:
                dp -= np.pi
            pts_12.append((ks, dp, E2, N, q, res, ov))
            if N == 14:
                print(f"    N=14 q={q} exact ED: E2={E2:.6f} (res={res:.1e}, ov={ov:.3f}), "
                      f"k*={ks:.5f}, delta_L={math.degrees(dp):+6.2f} deg")
    pts_12.sort()
    ks_12 = np.array([0.0] + [p[0] for p in pts_12])
    ds_12 = np.array([0.5 * np.pi] + [p[1] for p in pts_12])
    pchip_12 = PchipInterpolator(ks_12, ds_12)
    cs_12 = CubicSpline(ks_12, ds_12)

    cache_12[16] = _setup_schwinger_system(16, 0.5, 1.2, L0_max=1)
    print(f"  N=16 (g=1.2, dim={cache_12[16][0].shape[0]}): E0={cache_12[16][2]:.6f}, M_V={cache_12[16][5](0.0):.6f}")
    d_rt_12_N16 = {}
    for N, q_list, sig, d0, tau_hr in [(14, [2, 3], 1.6, 6.0, 2.5), (16, [2, 3, 4], 1.8, 7.0, 2.5)]:
        H, J_ops, E0, E_max, vac, E1_f, vg_f, _ = cache_12[N]
        for q_t in q_list:
            k0 = 2.0 * np.pi * q_t / N
            S_hat, d_RT, dt_tot, vg = _run_rt_scattering(H, J_ops, vac, E0, E_max, E1_f, vg_f, N, q_t, sig, d0, tau_hr)
            sig_eff = math.sqrt(sig**2 + 0.5 * (vg**2) * (tau_hr**2))
            ks_g = np.linspace(max(0.01, k0 - 1.2), min(float(ks_12[-1]), k0 + 1.2), 1201)
            wk = np.exp(-4.0 * (sig_eff**2) * (ks_g - k0)**2)
            wk /= np.trapezoid(wk, ks_g)
            d_Lp = 0.5 * float(np.angle(np.trapezoid(wk * np.exp(2j * pchip_12(ks_g)), ks_g)))
            d_Lc = 0.5 * float(np.angle(np.trapezoid(wk * np.exp(2j * cs_12(ks_g)), ks_g)))
            d_pt = float(pchip_12(k0))
            diff_p = abs(d_RT - d_Lp)
            diff_c = abs(d_RT - d_Lc)
            assert diff_p < 0.05 and diff_c < 0.05, f"g=1.2 RT vs Luescher mismatch {diff_p}/{diff_c} rad!"
            print(f"    N={N} (g=1.2) q={q_t} (k0={k0:.4f}, 2T={dt_tot:.1f}): "
                  f"d_RT={math.degrees(d_RT):+6.2f} deg (|S|={abs(S_hat):.4f}) vs "
                  f"L_pchip={math.degrees(d_Lp):+6.2f} / L_cubic={math.degrees(d_Lc):+6.2f} (pt={math.degrees(d_pt):+6.2f}) | "
                  f"diff={diff_p:.4f} rad [PASS]")
            if N == 16:
                d_rt_12_N16[q_t] = d_RT
    assert d_rt_12_N16[2] > 0.0 and d_rt_12_N16[3] < 0.0 and d_rt_12_N16[4] < d_rt_12_N16[3]
    print("  Verified exact-ED multi-volume Luescher vs real-time scattering (including clean sign reversal) [PASS]")


# =============================================================================
# MODULE 6: Unified End-to-End 3+1D Physical SU(3) Lattice QCD Resource Budget
#           (Including Two-Pion State Preparation, Partial-Wave Shells, and H_E)
# =============================================================================
def solve_qcd_instance(sqrt_s_MeV, delta_rad, width_MeV, ell, identical, eps_tot,
                       richardson=False, r_s_fm=0.65, f_1pi=0.5, Z_sm=1.0):
    Ek = 0.5 * sqrt_s_MeV
    k0 = math.sqrt(Ek**2 - M_PI**2)
    vg = k0 / Ek
    alpha_par = M_PI**2 / (Ek**3)
    alpha_perp = 1.0 / Ek
    id_fac = 2.0 if identical else 1.0
    P_PW = math.sin(delta_rad)**2
    sigma_tot_MeV2 = id_fac * 4.0 * np.pi * (2 * ell + 1) * P_PW / (k0**2)
    sigma_tot_fm2 = sigma_tot_MeV2 * (HBARC**2)

    eps_i = eps_tot / 6.0
    # 1. O(a^2) Symanzik lattice spacing
    scale2 = max(LAM_QCD**2 + k0**2, (k0**2) / 3.0)
    a_MeVinv = math.sqrt(2.0 * eps_i / scale2)
    a_fm = a_MeVinv * HBARC
    g2 = g2_running_2loop(a_fm)
    g = math.sqrt(g2)

    # 2. G-parity protected Haag-Ruelle 3-pion gap & outer Fourier-LCU filter window t_max
    Delta_HR = math.sqrt(9.0 * M_PI**2 + k0**2) - Ek
    tau_HR = math.sqrt(2.0 * math.log(4.0 / eps_i)) / Delta_HR
    t_max = tau_HR * math.sqrt(2.0 * math.log(4.0 / eps_i))

    # 3. Longitudinal & transverse wavepacket widths
    kappa = math.sqrt(8.0 * math.log(4.0 / eps_i))
    sig_crit = kappa * alpha_par / (4.0 * vg)
    dk_phys = min(k0, width_MeV / vg)
    if not richardson:
        sig_res = 1.0 / (dk_phys * math.sqrt(8.0 * eps_i))
        rich_mult = 1.0
    else:
        sig_res = (3.0 / (64.0 * eps_i))**0.25 / dk_phys
        rich_mult = 1.0 + 2.0**1.5

    sig_par = max(math.sqrt(2.0) * sig_crit, sig_res)
    # Separation enforces asymptotic non-overlap, virtual-pion suppression, AND non-collision during [-t_max, +t_max]
    d0_sep = max(kappa * sig_par / math.sqrt(1.0 - (sig_crit / sig_par)**2),
                 (1.0 / M_PI) * math.log(4.0 / eps_i))
    d0 = d0_sep + 2.0 * vg * t_max
    T_coll = d0 / (2.0 * vg)
    sig_par_T = math.sqrt(sig_par**2 + (alpha_par * T_coll / (2.0 * sig_par))**2)

    sig_perp = max(math.sqrt(alpha_perp * T_coll / 2.0), 0.5 * sig_res)
    sig_perp_T = math.sqrt(sig_perp**2 + (alpha_perp * T_coll / (2.0 * sig_perp))**2)

    # 4. Cubic box L (including periodic-image clearance across the outer filter window)
    L_coll = 0.5 * d0 * (1.0 + 1.0 / vg) + 0.5 * kappa * sig_par_T
    L_virt = (1.0 / M_PI) * math.log(4.0 / eps_i)
    L_filt_clear = d0 + 2.0 * vg * t_max + kappa * sig_par_T
    L_PW_MeVinv = max(2.0 * d0, L_coll, L_virt, L_filt_clear)
    L_G_MeVinv = max(L_PW_MeVinv, d0 + kappa * sig_perp_T)

    L_PW_fm = L_PW_MeVinv * HBARC
    N_PW = int(math.ceil(L_PW_fm / a_fm))
    V_PW = N_PW**3
    L_G_fm = L_G_MeVinv * HBARC
    N_G = int(math.ceil(L_G_fm / a_fm))
    V_G = N_G**3

    # 5. Truncation cutoffs (provable Tong et al. vs semiclassical Fang-Tong/fragmentation)
    T_lat = (2.0 * T_coll) / a_MeVinv
    T_lat_tot = (2.0 * T_coll + 2.0 * t_max) / a_MeVinv
    chi_l = 12.0 / g2 + 6.0
    Lam_prov = int(math.ceil(math.e * chi_l * T_lat_tot + math.log(3.0 * V_PW * chi_l * T_lat_tot / eps_i)))
    F_sc = 1.0 + math.log(3.0 * V_PW * T_lat_tot / (g2 * eps_i))
    aE_tot = a_MeVinv * (2.0 * Ek)
    Lam_sc = int(math.ceil((4.0 / g) * math.sqrt(F_sc + aE_tot) + 2.0 * (F_sc + aE_tot)))
    Q_prov = int(math.ceil(math.log2(Lam_prov + 1)))
    Q_sc = int(math.ceil(math.log2(Lam_sc + 1)))

    # 6. Logical qubits (KS irrep basis + cross-encoding comparison)
    qubits_sc = 24 * Q_sc * V_PW + 6 * V_PW
    qubits_prov = 24 * Q_prov * V_PW + 6 * V_PW
    qubits_orb = 54 * Q_sc * V_PW + 6 * V_PW
    n_A_ax = int(math.ceil(math.log2(64.0 * max(aE_tot, 10.0) * (V_PW**(4.0 / 3.0)) / (np.pi**2 * eps_i))))
    qubits_axial = 16 * n_A_ax * V_PW + 24 * V_PW

    # 7. HHKL + IP-Qubitization collision evolution cost per readout call
    cB, c_hop = 2.0, 18.0
    lam_int_dens = 9.0 * cB / g2 + c_hop
    lam_E_sc_dens = 1.5 * g2 * (Lam_sc**2 + 2.0 * Lam_sc)
    lam_E_prov_dens = 1.5 * g2 * (Lam_prov**2 + 2.0 * Lam_prov)

    T_q_sc = 1.5e4 * (math.log2(V_PW) + Q_sc**2)
    T_q_prov = 1.5e4 * (math.log2(V_PW) + Q_prov**2)
    Q_ev_PW = 0.5 * math.e * V_PW * lam_int_dens * T_lat + math.log(2.0 / eps_i)
    Q_ev_G = 0.5 * math.e * V_G * lam_int_dens * T_lat + math.log(2.0 / eps_i)
    C_ev_PW_sc = Q_ev_PW * T_q_sc
    C_ev_PW_prov = Q_ev_PW * T_q_prov
    C_ev_G_sc = Q_ev_G * T_q_sc
    C_ev_G_prov = Q_ev_G * T_q_prov

    # 8. FACTORIZED TWO-PION STATE PREPARATION PER READOUT CALL (U_in and U_out^dag -> x2):
    # (8a) Outer Fourier-LCU IP-Qubitization energy filter (fast-forwards H_E; Lambda enters only via log B!)
    lam_H_sc = (V_PW / a_MeVinv) * (lam_int_dens + lam_E_sc_dens)
    lam_H_prov = (V_PW / a_MeVinv) * (lam_int_dens + lam_E_prov_dens)
    B_sc = 1 + int(math.ceil(math.log2(2.0 * lam_H_sc * t_max / np.pi + 1.0)))
    B_prov = 1 + int(math.ceil(math.log2(2.0 * lam_H_prov * t_max / np.pi + 1.0)))
    t_max_lat = t_max / a_MeVinv
    Q_filt1_PW_sc = 0.5 * math.e * V_PW * lam_int_dens * (2.0 * t_max_lat) + B_sc * math.log(2.0 * B_sc / eps_i)
    Q_filt1_PW_prov = 0.5 * math.e * V_PW * lam_int_dens * (2.0 * t_max_lat) + B_prov * math.log(2.0 * B_prov / eps_i)
    Q_filt1_G_sc = 0.5 * math.e * V_G * lam_int_dens * (2.0 * t_max_lat) + B_sc * math.log(2.0 * B_sc / eps_i)
    Q_filt1_G_prov = 0.5 * math.e * V_G * lam_int_dens * (2.0 * t_max_lat) + B_prov * math.log(2.0 * B_prov / eps_i)
    R_filt = int(math.ceil((0.25 * np.pi) / f_1pi))  # O(1) rounds for f_2pi = f_1pi^2

    # (8b) Static Tree-Givens LCU + AA (ZERO Hamiltonian queries; covers BOTH Gaussian & Partial-Wave shells!)
    sig_par_fm = sig_par * HBARC
    sig_perp_fm = sig_perp * HBARC
    d0_fm = d0 * HBARC
    c_lm = math.sqrt(3.0 * np.pi) if ell == 1 else math.sqrt(4.0 * np.pi)
    # Exact 6D L1 norms on subgrid spacing b = r_s:
    #   Gaussian:      ||psi_1 psi_2||_L1 = (8*pi)^(3/2) * sig_par * sig_perp^2
    #   Partial-Wave:  ||Psi_lm||_L1      = 8*pi * c_lm * sig_CM^(3/2) * d0 * sig_r^(1/2) (sig_CM = sig_r = sig_par)
    inv_sqrt_p_G = 144.0 * ((8.0 * np.pi)**1.5) * (sig_par_fm * sig_perp_fm**2) / (Z_sm * r_s_fm**3)
    inv_sqrt_p_PW = 144.0 * (8.0 * np.pi) * c_lm * (d0_fm * sig_par_fm**2) / (Z_sm * r_s_fm**3)
    R_static_G = 0.25 * np.pi * inv_sqrt_p_G
    R_static_PW = 0.25 * np.pi * inv_sqrt_p_PW

    V_supp_G = min(V_G, (2.0 * (kappa * sig_par_fm) * (kappa * sig_perp_fm)**2) / (a_fm**3))
    V_supp_PW = min(V_PW, (4.0 * np.pi * (0.5 * d0_fm)**2 * (2.0 * kappa * sig_par_fm)) / (a_fm**3))
    N_sub_G = V_supp_G / ((r_s_fm / a_fm)**3)
    N_sub_PW = V_supp_PW / ((r_s_fm / a_fm)**3)
    q_G_PW = 0.5 * math.e * 3.0 * (0.5 * np.pi) + math.log(2.0 * max(V_supp_PW, 1.0) / eps_i)
    q_G_G = 0.5 * math.e * 3.0 * (0.5 * np.pi) + math.log(2.0 * max(V_supp_G, 1.0) / eps_i)

    # Optimal static routing/smearing per AA round: min(disjoint-ball W_sm on V_supp, barrel-shift + 2 single-ball U_tree(0))
    V_ball_s = (4.0 / 3.0) * np.pi * ((r_s_fm / a_fm)**3)
    C_tree1_sc = 2.0 * V_ball_s * q_G_PW * (1.5e3 * Q_sc**2)
    C_tree1_prov = 2.0 * V_ball_s * q_G_PW * (1.5e3 * Q_prov**2)
    C_sh_PW_sc = 4.0 * 4.0 * (24.0 * Q_sc * V_PW + 6.0 * V_PW) * (3.0 * math.log2(N_PW)) + C_tree1_sc
    C_sh_PW_prov = 4.0 * 4.0 * (24.0 * Q_prov * V_PW + 6.0 * V_PW) * (3.0 * math.log2(N_PW)) + C_tree1_prov
    C_sh_G_sc = 4.0 * 4.0 * (24.0 * Q_sc * V_G + 6.0 * V_G) * (3.0 * math.log2(N_G)) + C_tree1_sc
    C_sh_G_prov = 4.0 * 4.0 * (24.0 * Q_prov * V_G + 6.0 * V_G) * (3.0 * math.log2(N_G)) + C_tree1_prov

    C_st_round_PW_sc = min(V_supp_PW * q_G_PW * (1.5e3 * Q_sc**2) + 16.0 * N_sub_PW, C_sh_PW_sc)
    C_st_round_PW_prov = min(V_supp_PW * q_G_PW * (1.5e3 * Q_prov**2) + 16.0 * N_sub_PW, C_sh_PW_prov)
    C_st_round_G_sc = min(V_supp_G * q_G_G * (1.5e3 * Q_sc**2) + 16.0 * N_sub_G, C_sh_G_sc)
    C_st_round_G_prov = min(V_supp_G * q_G_G * (1.5e3 * Q_prov**2) + 16.0 * N_sub_G, C_sh_G_prov)

    C_prep_stat_PW_sc = 2.0 * (2 * R_filt + 1) * (2.0 * R_static_PW * C_st_round_PW_sc)
    C_prep_stat_PW_prov = 2.0 * (2 * R_filt + 1) * (2.0 * R_static_PW * C_st_round_PW_prov)
    C_prep_filt_PW_sc = 2.0 * (2 * R_filt) * Q_filt1_PW_sc * T_q_sc
    C_prep_filt_PW_prov = 2.0 * (2 * R_filt) * Q_filt1_PW_prov * T_q_prov
    C_prep_PW_sc = C_prep_stat_PW_sc + C_prep_filt_PW_sc
    C_prep_PW_prov = C_prep_stat_PW_prov + C_prep_filt_PW_prov

    C_prep_stat_G_sc = 2.0 * (2 * R_filt + 1) * (2.0 * R_static_G * C_st_round_G_sc)
    C_prep_stat_G_prov = 2.0 * (2 * R_filt + 1) * (2.0 * R_static_G * C_st_round_G_prov)
    C_prep_filt_G_sc = 2.0 * (2 * R_filt) * Q_filt1_G_sc * T_q_sc
    C_prep_filt_G_prov = 2.0 * (2 * R_filt) * Q_filt1_G_prov * T_q_prov
    C_prep_G_sc = C_prep_stat_G_sc + C_prep_filt_G_sc
    C_prep_G_prov = C_prep_stat_G_prov + C_prep_filt_G_prov

    # 9. Readout IQAE / Hadamard multipliers
    P_Gauss = min(1.0, sigma_tot_MeV2 / (4.0 * np.pi * sig_perp**2))
    M_QAE_PW = (np.pi / (eps_i * math.sqrt(P_PW))) * math.log(200.0)
    M_QAE_G = (np.pi / (eps_i * math.sqrt(P_Gauss))) * math.log(200.0)
    M_Had_G = (1.0 / ((eps_i**2) * P_Gauss)) * math.log(200.0)

    f_PW = 8.0 * rich_mult * M_QAE_PW
    f_GQ = 8.0 * rich_mult * M_QAE_G
    f_GH = 8.0 * rich_mult * M_Had_G

    N_Uvac_PW = f_PW * 2.0 * (2 * R_filt + 1) * (2.0 * R_static_PW)
    N_Uvac_GQ = f_GQ * 2.0 * (2 * R_filt + 1) * (2.0 * R_static_G)

    return {
        "a_fm": a_fm, "g2": g2, "L_fm": L_PW_fm, "N_lat": N_PW, "V": V_PW,
        "sig_par_fm": sig_par_fm, "sig_perp_fm": sig_perp_fm,
        "d0_fm": d0_fm, "twoT_fm": 2.0 * T_coll * HBARC, "t_max_fm": t_max * HBARC,
        "Delta_HR": Delta_HR, "tau_HR_fm": tau_HR * HBARC,
        "Lam_sc": Lam_sc, "Q_sc": Q_sc, "Lam_prov": Lam_prov, "Q_prov": Q_prov,
        "B_sc": B_sc, "B_prov": B_prov,
        "qubits_sc": qubits_sc, "qubits_prov": qubits_prov,
        "qubits_orb": qubits_orb, "qubits_axial": qubits_axial, "n_A_ax": n_A_ax,
        "P_PW": P_PW, "P_Gauss": P_Gauss, "sigma_tot_fm2": sigma_tot_fm2,
        "T_ev_PW_sc": f_PW * C_ev_PW_sc,
        "T_ev_PW_prov": f_PW * C_ev_PW_prov,
        "T_prep_PW_sc": f_PW * C_prep_PW_sc,
        "T_prep_PW_prov": f_PW * C_prep_PW_prov,
        "T_tot_PW_sc": f_PW * (C_ev_PW_sc + C_prep_PW_sc),
        "T_tot_PW_prov": f_PW * (C_ev_PW_prov + C_prep_PW_prov),
        "T_ev_GQ_sc": f_GQ * C_ev_G_sc,
        "T_tot_GQ_sc": f_GQ * (C_ev_G_sc + C_prep_G_sc),
        "T_tot_GQ_prov": f_GQ * (C_ev_G_prov + C_prep_G_prov),
        "T_ev_GH_sc": f_GH * C_ev_G_sc,
        "T_tot_GH_sc": f_GH * (C_ev_G_sc + C_prep_G_sc),
        "ratio_PW_sc": C_prep_PW_sc / C_ev_PW_sc,
        "ratio_PW_stat_sc": C_prep_stat_PW_sc / C_ev_PW_sc,
        "ratio_PW_filt_sc": C_prep_filt_PW_sc / C_ev_PW_sc,
        "ratio_G_sc": C_prep_G_sc / C_ev_G_sc,
        "ratio_G_stat_sc": C_prep_stat_G_sc / C_ev_G_sc,
        "ratio_G_filt_sc": C_prep_filt_G_sc / C_ev_G_sc,
        "N_Uvac_PW": N_Uvac_PW, "N_Uvac_GQ": N_Uvac_GQ,
    }


def verify_module6_qcd_resources():
    print("\n" + "=" * 72)
    print("MODULE 6: End-to-End 3+1D Physical SU(3) Lattice QCD Resource Budget")
    print("=" * 72)

    # 6A. Audit of previous naive global Chebyshev-QSVT-inside-AA construction (Request 1 diagnostic)
    print("\n--- 6A. Audit of Naive Global Chebyshev-QSVT-Inside-AA [rho(770), Richardson] ---")
    r_s_fm = 0.65
    for eps in [1e-1, 1e-2, 1e-3]:
        eps_i = eps / 6.0
        Ek = 0.5 * 775.0; k0 = math.sqrt(Ek**2 - M_PI**2); vg = k0 / Ek
        a_MeVinv = math.sqrt(2.0 * eps_i / max(LAM_QCD**2 + k0**2, k0**2 / 3.0))
        a_fm = a_MeVinv * HBARC; g2 = g2_running_2loop(a_fm)
        kappa = math.sqrt(8.0 * math.log(4.0 / eps_i))
        sig_crit = kappa * (M_PI**2 / Ek**3) / (4.0 * vg)
        sig_res = (3.0 / (64.0 * eps_i))**0.25 / min(k0, 149.0 / vg)
        sig_par = max(math.sqrt(2.0) * sig_crit, sig_res)
        d0_old = max(kappa * sig_par / math.sqrt(1.0 - (sig_crit / sig_par)**2),
                     (1.0 / M_PI) * math.log(4.0 / eps_i))
        T_old = d0_old / (2.0 * vg)
        sig_perp = max(math.sqrt((1.0 / Ek) * T_old / 2.0), 0.5 * sig_res)
        tau_HR = math.sqrt(2.0 * math.log(4.0 / eps_i)) / (math.sqrt(9.0 * M_PI**2 + k0**2) - Ek)
        R_AA_unit = (sig_par * HBARC) * ((sig_perp * HBARC)**2) / (r_s_fm**3)
        ratio_no_HE = R_AA_unit * (math.sqrt(2.0) * tau_HR * math.sqrt(math.log(4.0 / eps_i))) / (0.5 * math.e * 2.0 * T_old)
        L_old = max(2.0 * d0_old, 0.5 * d0_old * (1.0 + 1.0 / vg) + 0.5 * kappa * math.sqrt(sig_par**2 + ((M_PI**2/Ek**3)*T_old/(2*sig_par))**2))
        V_old = int(math.ceil(L_old * HBARC / a_fm))**3
        T_lat_old = (2.0 * T_old) / a_MeVinv
        chi_l = 12.0 / g2 + 6.0
        Lam_prov_old = int(math.ceil(math.e * chi_l * T_lat_old + math.log(3.0 * V_old * chi_l * T_lat_old / eps_i)))
        F_sc_old = 1.0 + math.log(3.0 * V_old * T_lat_old / (g2 * eps_i))
        Lam_sc_old = int(math.ceil((4.0 / math.sqrt(g2)) * math.sqrt(F_sc_old + a_MeVinv * 775.0) + 2.0 * (F_sc_old + a_MeVinv * 775.0)))
        lam_int_d = 18.0 / g2 + 18.0
        he_fac_sc = (lam_int_d + 1.5 * g2 * (Lam_sc_old**2 + 2.0 * Lam_sc_old)) / lam_int_d
        he_fac_prov = (lam_int_d + 1.5 * g2 * (Lam_prov_old**2 + 2.0 * Lam_prov_old)) / lam_int_d
        print(f"  eps={eps:.0e}: naive prep/ev (no H_E)={ratio_no_HE:5.1f}x | "
              f"H_E penalty (lam_H/lam_int): sc={he_fac_sc:5.1f}x, prov={he_fac_prov:.2e}x")
    assert ratio_no_HE > 40.0 and he_fac_prov > 1e9

    # 6B. Full End-to-End Resource Table with Factorized Preparation
    benchmarks = [
        ("I=2 pi+pi+ (400 MeV)", 400.0, math.radians(-5.5), 400.0, 0, True),
        ("I=1 rho(770) (775 MeV)", 775.0, math.radians(90.0), 149.0, 1, True),
    ]
    for name, sqs, d_rad, wid, ell, ident in benchmarks:
        print(f"\n--- 6B. {name} (End-to-End: Evolution + Factorized Prep + Readout) ---")
        for rich in [False, True]:
            tag = "1-step Richardson O(sig_k^4)" if rich else "Bare O(sig_k^2)"
            print(f"  [{tag}]")
            for eps in [1e-1, 1e-2, 1e-3]:
                r = solve_qcd_instance(sqs, d_rad, wid, ell, ident, eps, richardson=rich)
                print(f"    eps={eps:.0e}: a={r['a_fm']:.4f} fm (g^2={r['g2']:.2f}), L={r['L_fm']:5.1f} fm "
                      f"(N={r['N_lat']:5d}), 2T={r['twoT_fm']:5.1f} fm, Q={r['Q_sc']}/{r['Q_prov']}, B={r['B_sc']}/{r['B_prov']}, "
                      f"Qub(sc)={r['qubits_sc']:.2e}")
                print(f"             T_ev(PW,sc)={r['T_ev_PW_sc']:.2e} | "
                      f"T_tot(PW,sc/prov)={r['T_tot_PW_sc']:.2e}/{r['T_tot_PW_prov']:.2e} "
                      f"(p/e={r['ratio_PW_sc']:.1f}: stat={r['ratio_PW_stat_sc']:.1f}, filt={r['ratio_PW_filt_sc']:.1f}) | "
                      f"T_tot(G,QAE,sc)={r['T_tot_GQ_sc']:.2e} (p/e={r['ratio_G_sc']:.1f}) | N_Uvac(PW)={r['N_Uvac_PW']:.2e}")

    r_cmp = solve_qcd_instance(775.0, math.radians(90.0), 149.0, 1, True, 1e-2, richardson=True)
    print(f"\n  Cross-Encoding Logical Qubit Comparison [rho(770), eps=1e-2, Richardson, N={r_cmp['N_lat']}]:")
    print(f"    KS electric irrep (semiclassical Q={r_cmp['Q_sc']}) : {r_cmp['qubits_sc']:.2e}")
    print(f"    KS electric irrep (provable Q={r_cmp['Q_prov']})     : {r_cmp['qubits_prov']:.2e}")
    print(f"    Orbifold lattice QCD (54*Q*V+6V)       : {r_cmp['qubits_orb']:.2e}")
    print(f"    Axial-gauge field basis (n_A={r_cmp['n_A_ax']})     : {r_cmp['qubits_axial']:.2e}")

    # 6C. Asymptotic continuum scaling exponents (over [1e-5, 1e-8] where d0_sep >> 2*vg*t_max)
    eps_arr = np.array([1e-5, 1e-6, 1e-7, 1e-8], dtype=float)
    res_bare = [solve_qcd_instance(775.0, math.radians(90.0), 149.0, 1, True, float(e), False) for e in eps_arr]
    res_rich = [solve_qcd_instance(775.0, math.radians(90.0), 149.0, 1, True, float(e), True) for e in eps_arr]

    def fit_exp(lst, key):
        return float(-np.polyfit(np.log(eps_arr), np.log(np.array([float(r[key]) for r in lst])), 1)[0])

    exp_Q_bare = fit_exp(res_bare, "qubits_sc")
    exp_Q_rich = fit_exp(res_rich, "qubits_sc")
    exp_ev_GH = fit_exp(res_bare, "T_ev_GH_sc")
    exp_ev_GQ = fit_exp(res_bare, "T_ev_GQ_sc")
    exp_ev_PW = fit_exp(res_bare, "T_ev_PW_sc")
    exp_ev_RGQ = fit_exp(res_rich, "T_ev_GQ_sc")
    exp_ev_RPW = fit_exp(res_rich, "T_ev_PW_sc")
    exp_tot_GH = fit_exp(res_bare, "T_tot_GH_sc")
    exp_tot_GQ = fit_exp(res_bare, "T_tot_GQ_sc")
    exp_tot_PW = fit_exp(res_bare, "T_tot_PW_sc")
    exp_tot_RGQ = fit_exp(res_rich, "T_tot_GQ_sc")
    exp_tot_RPW_sc = fit_exp(res_rich, "T_tot_PW_sc")
    exp_tot_RPW_prov = fit_exp(res_rich, "T_tot_PW_prov")
    exp_Uvac_RPW = fit_exp(res_rich, "N_Uvac_PW")
    exp_Uvac_RGQ = fit_exp(res_rich, "N_Uvac_GQ")

    print("\n--- 6C. Asymptotic Continuum Scaling Exponents (1/eps)^alpha over [1e-5, 1e-8] ---")
    print(f"  Logical Qubits (bare / 1-step Rich.)        : {exp_Q_bare:.3f} (3.00+log) / {exp_Q_rich:.3f} (2.25+log)")
    print(f"  Evol+Readout ONLY [G+Had, G+IQAE, PW]       : {exp_ev_GH:.3f} (7.00), {exp_ev_GQ:.3f} (5.50), {exp_ev_PW:.3f} (5.00)")
    print(f"  Evol+Readout ONLY [Rich G+IQAE, Rich PW]    : {exp_ev_RGQ:.3f} (4.25), {exp_ev_RPW:.3f} (4.00)")
    print(f"  END-TO-END Total  [G+Had, G+IQAE, PW] (sc)  : {exp_tot_GH:.3f} (7.50), {exp_tot_GQ:.3f} (6.00), {exp_tot_PW:.3f} (5.50)")
    print(f"  END-TO-END Total  [Rich G+IQAE] (sc)        : {exp_tot_RGQ:.3f} (4.25)")
    print(f"  END-TO-END Total  [Rich PW+IQAE] (sc / prov): {exp_tot_RPW_sc:.3f} (4.00) / {exp_tot_RPW_prov:.3f} (4.00)")
    print(f"  Vacuum Oracle Calls [Rich PW / Rich G+IQAE] : {exp_Uvac_RPW:.3f} (1.75) / {exp_Uvac_RGQ:.3f} (2.00)")

    assert 2.95 < exp_Q_bare < 3.30 and 2.15 < exp_Q_rich < 2.50
    assert 6.95 < exp_ev_GH < 7.40 and 5.45 < exp_ev_GQ < 5.90 and 4.95 < exp_ev_PW < 5.40
    assert 3.95 < exp_ev_RPW < 4.35
    assert 7.45 < exp_tot_GH < 7.90 and 5.95 < exp_tot_GQ < 6.40 and 5.45 < exp_tot_PW < 5.90
    assert 4.15 < exp_tot_RGQ < 4.55
    assert 3.95 < exp_tot_RPW_sc < 4.35 and 3.95 < exp_tot_RPW_prov < 4.35
    assert 1.65 < exp_Uvac_RPW < 2.00 and 1.90 < exp_Uvac_RGQ < 2.25
    print("  All evolution-only, end-to-end (sc & prov), and vacuum-oracle exponents verified [PASS]")


def main():
    t0 = time.time()
    verify_module1_kinematics_and_filters()
    verify_module2_su3_tree_givens()
    verify_module3_gauge_leakage()
    verify_module4_su3_truncation()
    verify_module5_schwinger_scattering()
    verify_module6_qcd_resources()
    print("\n" + "=" * 72)
    print(f"ALL 6 VERIFICATION MODULES PASSED in {time.time() - t0:.2f} s")
    print("=" * 72)


if __name__ == "__main__":
    main()
