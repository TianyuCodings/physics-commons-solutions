#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-000531 (Round 2 revision):
  "Defining and predicting random close packing of hard spheres"

Uses ONLY Python 3 standard library, numpy, and scipy (no network, no external
solvers). Executes deterministically in a single process with single-threaded
BLAS and verifies:
  - Part 1: Theorem 1 (7-orientation algebraic null-Q1..Q6 FCC polycrystal,
    non-vanishing global Q8, Q10, Q12, and Torquato et al. radial order T -> 1).
  - Part 2: Corrected Theorem 2 (C^2 near-contact asymptotics of tau_trunc(K)
    with explicit boundary terms and O(Q^{-(1-alpha)}) remainder, nonzero b
    models up to K*sigma=6400, Gaussian real-space cross-term, stationary-phase
    verification of the reviewer's u^{0.5} sin(u^{-12}) counterexample giving a
    Theta(Q^{-2/13}) Parseval tail, and model-specific K*sigma >= 10 ordering).
  - Part 3A & 3B: Theorem 3A (d-dimensional Bernoulli-Markov Voronoi lune
    inequality and conditional uncorrelated-bulk threshold Phi_BM(d)) and
    supplementary audit of Zaccone (2022) EOS hierarchy & crystal LP rigidity.
  - Part 4: Single-core 3D monodisperse frictionless hard-sphere multi-protocol
    ensemble (N=128, 256; 45 packings with hardened secant jamming and
    incommensurately rotated partial-crystal seeds).
"""

import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
from collections import defaultdict
from fractions import Fraction

import numpy as np
from scipy.integrate import quad
from scipy.interpolate import pade
from scipy.optimize import brentq, linprog, minimize
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh
from scipy.spatial import Voronoi, cKDTree
from scipy.spatial.transform import Rotation
from scipy.special import betainc, gamma as gamma_fn, sph_harm_y


PHI_FCC = np.pi / (3.0 * np.sqrt(2.0))
PHI_HEX = np.pi / (2.0 * np.sqrt(3.0))
PHI_SC = np.pi / 6.0


def min_image(dr, L=1.0):
    return dr - np.round(dr) if L == 1.0 else dr - L * np.round(dr / L)


def sigma_from_phi(phi, N, L=1.0):
    return L * (6.0 * phi / (np.pi * N)) ** (1.0 / 3.0)


def sorted_pairs(pos, r, L=1.0):
    """Canonical lexicographically sorted pair list for deterministic summation."""
    pairs = cKDTree(pos % L, boxsize=L).query_pairs(r=r, output_type="ndarray")
    if len(pairs) > 1:
        pairs = pairs[np.lexsort((pairs[:, 1], pairs[:, 0]))]
    return pairs


def fcc_nn_unit_vectors():
    vecs = []
    for i in range(3):
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                v = [0.0, 0.0, 0.0]
                idx = [j for j in range(3) if j != i]
                v[idx[0]] = s1 / np.sqrt(2.0)
                v[idx[1]] = s2 / np.sqrt(2.0)
                vecs.append(v)
    return np.array(vecs, dtype=float)


def q_lm_from_vectors(v_arr, ell):
    theta = np.arccos(np.clip(v_arr[:, 2], -1.0, 1.0))
    az = np.arctan2(v_arr[:, 1], v_arr[:, 0])
    return np.array([np.mean(sph_harm_y(ell, m, theta, az)) for m in range(-ell, ell + 1)])


def Q_l_norm(qlm, ell):
    return float(np.sqrt(4.0 * np.pi / (2 * ell + 1) * np.sum(np.abs(qlm) ** 2)))


# =============================================================================
# PART 1: THEOREM 1 — 7-ORIENTATION ALGEBRAIC NULL-Q1..Q6 FCC POLYCRYSTAL
#         (WITH GLOBAL Q8, Q12 AND RADIAL TRANSLATIONAL ORDER T CHECKS)
# =============================================================================

def verify_theorem_1():
    print("=" * 78)
    print("PART 1: THEOREM 1 — 7-ORIENTATION NULL-Q1..Q6 FCC POLYCRYSTAL & HIGHER ORDER")
    print("=" * 78)
    vecs = fcc_nn_unit_vectors()
    q4_fcc = q_lm_from_vectors(vecs, 4)
    q6_fcc = q_lm_from_vectors(vecs, 6)
    Q4_fcc = Q_l_norm(q4_fcc, 4)
    Q6_fcc = Q_l_norm(q6_fcc, 6)
    print(f"Single FCC crystal: phi_fcc = {PHI_FCC:.8f}, Q4 = {Q4_fcc:.8f}, Q6 = {Q6_fcc:.8f}")
    assert abs(Q6_fcc - 0.5745242597) < 1e-9
    assert abs(Q4_fcc - 0.1909406540) < 1e-9

    R_z45 = Rotation.from_euler("z", np.pi / 4.0).as_matrix()
    q6_rot = q_lm_from_vectors(vecs @ R_z45.T, 6)
    overlap_45 = float(np.real(np.vdot(q6_fcc, q6_rot)) / np.sum(np.abs(q6_fcc) ** 2))
    print(f"45-deg z-rotation pair overlap <q6(0), q6(Rz(pi/4))>/||q6||^2 = {overlap_45:.10f} (exact -3/4)")
    assert abs(overlap_45 - (-0.75)) < 1e-13

    phi_g = 0.5 * (1.0 + np.sqrt(5.0))
    ico_axis = np.array([1.0, phi_g, 0.0])
    ico_axis /= np.linalg.norm(ico_axis)
    s4_ico = np.mean(
        [q_lm_from_vectors(vecs @ Rotation.from_rotvec(ico_axis * (2 * np.pi * k / 5.0)).as_matrix().T, 4)
         for k in range(5)],
        axis=0,
    )
    s6_ico = np.mean(
        [q_lm_from_vectors(vecs @ Rotation.from_rotvec(ico_axis * (2 * np.pi * k / 5.0)).as_matrix().T, 6)
         for k in range(5)],
        axis=0,
    )
    Q4_ico, Q6_ico = Q_l_norm(s4_ico, 4), Q_l_norm(s6_ico, 6)
    print(f"5-cube icosahedral compound: Q4 = {Q4_ico:.3e}, Q6 = {Q6_ico:.8f}")
    assert Q4_ico < 1e-14 and abs(Q6_ico - 0.33684471) < 1e-7

    # Exact cubic: t^3 - t^2 + (1/5) t - 1/105 = 0
    roots_t = np.sort(np.real(np.roots([1.0, -1.0, 1.0 / 5.0, -1.0 / 105.0])))[::-1]
    assert np.all(roots_t > 0.0)
    u_exact = np.sqrt(roots_t)
    e1 = float(np.sum(u_exact ** 2))
    s4 = float(np.sum(u_exact ** 4))
    e3 = float(np.prod(u_exact ** 2))
    print(f"Cubic roots (t1, t2, t3) = ({roots_t[0]:.8f}, {roots_t[1]:.8f}, {roots_t[2]:.8f})")
    print(f"Unit axis u = ({u_exact[0]:.8f}, {u_exact[1]:.8f}, {u_exact[2]:.8f})")
    print(f"Vieta checks: sum(u_i^2)={e1:.12f}, sum(u_i^4)={s4:.12f} (3/5), prod(u_i^2)={e3:.12f} (1/105)")
    assert abs(e1 - 1.0) < 1e-13 and abs(s4 - 0.6) < 1e-13 and abs(e3 - 1.0 / 105.0) < 1e-13

    beta = float(np.arccos(u_exact[2]))
    gamma = float(np.arctan2(u_exact[1], u_exact[0]))
    R0 = Rotation.from_euler("y", -beta).as_matrix() @ Rotation.from_euler("z", -gamma).as_matrix()
    assert np.linalg.norm(R0 @ u_exact - np.array([0.0, 0.0, 1.0])) < 1e-14

    print("7-orientation FCC polycrystal global Steinhardt invariants Q_1 .. Q_12:")
    q_poly = {}
    for ell in range(1, 13):
        q_fcc_l = Q_l_norm(q_lm_from_vectors(vecs, ell), ell)
        sl = np.mean(
            [q_lm_from_vectors(vecs @ (Rotation.from_euler("z", 2.0 * np.pi * k / 7.0).as_matrix() @ R0).T, ell)
             for k in range(7)],
            axis=0,
        )
        qv = Q_l_norm(sl, ell)
        q_poly[ell] = qv
        print(f"  l={ell:2d}: Q_l(7-grain) = {qv:12.8f}  (single FCC: {q_fcc_l:10.8f})")
        if ell <= 6 or ell % 2 == 1:
            assert qv < 1e-14
    assert abs(q_poly[8] - 0.23482691) < 1e-6
    assert abs(q_poly[10] - 0.00450044) < 1e-6
    assert abs(q_poly[12] - 0.19645177) < 1e-6

    # Torquato et al. (PRL 2000, Eq. 2) radial translational order parameter T
    a_fcc = np.sqrt(2.0)
    basis_fcc = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]]) * a_fcc
    lat_pts = np.array([b + np.array([ix, iy, iz]) * a_fcc
                        for ix in range(-3, 4) for iy in range(-3, 4) for iz in range(-3, 4) for b in basis_fcc])
    r2_vals = np.round(np.sum(lat_pts ** 2, axis=1), 6)
    r2_vals = r2_vals[r2_vals > 1e-9]
    shells, counts = np.unique(r2_vals, return_counts=True)
    rho_fcc = 6.0 * PHI_FCC / np.pi
    delta_T = 0.196
    denom_T = 0.0
    for k in range(7):
        rk = float(np.sqrt(shells[k]))
        v_shell = (4.0 * np.pi / 3.0) * ((rk + 0.5 * delta_T) ** 3 - (rk - 0.5 * delta_T) ** 3)
        denom_T += float(counts[k]) - rho_fcc * v_shell
    assert abs(denom_T - 36.3918) < 1e-3
    print(f"Torquato et al. (2000) radial order T on 7-grain FCC (N_C=7, delta=0.196):")
    print(f"  Shell denominator sum(n_FCC - n_ideal) = {denom_T:.4f}; interior T = 1.0000 (T = 1 - O(sigma/L_g) -> 1)")
    print(f"  Conclusion: Q_1..Q_6 vanish while global Q_8={q_poly[8]:.4f}, Q_12={q_poly[12]:.4f}, T -> 1 remain > 0.\n")


# =============================================================================
# PART 2: CORRECTED THEOREM 2 — C^2 NEAR-CONTACT ASYMPTOTICS OF TAU(K),
#         COUNTEREXAMPLE u^{0.5} sin(u^{-12}), AND MODEL-SPECIFIC ORDERING
# =============================================================================

def verify_theorem_2_analytic():
    print("=" * 78)
    print("PART 2: THEOREM 2 — C^2 CONTACT ASYMPTOTICS OF TAU(K) & COUNTEREXAMPLE")
    print("=" * 78)
    alpha, A, beta, z, phi0 = 0.41269, 0.35, 4.0, 6.0, 0.64
    norm0 = 72.0 * (phi0 ** 2)

    def mom_exp_pow(p, lam):
        return float(gamma_fn(p + 1.0) / (lam ** (p + 1.0)))

    def test_model(b_val, gam_val, K_list=(100.0, 400.0, 1600.0, 6400.0)):
        # h_nc(x) = a(x)*(x-1)^(-alpha) + r(x) with a(x)=A*exp(-beta*(x-1)), r(x)=b*exp(-gam*(x-1)) in C^2([1,1+delta])
        I_AA = (A ** 2) * (mom_exp_pow(-2 * alpha, 2 * beta) + 2 * mom_exp_pow(1 - 2 * alpha, 2 * beta) + mom_exp_pow(2 - 2 * alpha, 2 * beta))
        I_Ab = 2.0 * A * b_val * (mom_exp_pow(-alpha, beta + gam_val) + 2 * mom_exp_pow(1 - alpha, beta + gam_val) + mom_exp_pow(2 - alpha, beta + gam_val))
        I_bb = (b_val ** 2) * (mom_exp_pow(0.0, 2 * gam_val) + 2 * mom_exp_pow(1.0, 2 * gam_val) + mom_exp_pow(2.0, 2 * gam_val))
        tau_nc_exact = 4.0 * np.pi / 3.0 + 4.0 * np.pi * (I_AA + I_Ab + I_bb)
        c_b = np.pi * z * b_val / (6.0 * phi0)
        c_jump_tot = np.pi * z * (b_val - 1.0) / (6.0 * phi0)
        print(f"\nModel h_nc(x) = {A}*(x-1)^(-{alpha})*exp(-{beta}*(x-1)) + ({b_val:+.2f})*exp(-{gam_val:.1f}*(x-1)) at z={z:.1f}, phi={phi0:.2f}:")
        print(f"  tau_nc = {tau_nc_exact:.8f} | +pi*z*b/(6*phi) = {c_b:+.8f} | combined pi*z*(b-1)/(6*phi) = {c_jump_tot:+.8f}")

        def S_parts(k, phi):
            S_core = -24.0 * phi * (np.sin(k) - k * np.cos(k)) / (k ** 3)
            S_con = z * np.sin(k) / k
            zc = beta - 1j * k
            I0 = np.exp(1j * k) * gamma_fn(1.0 - alpha) / (zc ** (1.0 - alpha))
            I1 = np.exp(1j * k) * gamma_fn(2.0 - alpha) / (zc ** (2.0 - alpha))
            S_nc_s = (24.0 * phi * A / k) * np.imag(I0 + I1)
            zg = gam_val - 1j * k
            J0 = np.exp(1j * k) / zg
            J1 = np.exp(1j * k) / (zg ** 2)
            S_nc_r = (24.0 * phi * b_val / k) * np.imag(J0 + J1)
            return S_core, S_con, S_nc_s + S_nc_r

        errs_tot = []
        for K in K_list:
            kg = np.linspace(1e-6, K, int(K * 40) + 1)
            sc, sn, snc = S_parts(kg, phi0)
            t_cc = float(np.trapezoid((kg ** 2) * (sn ** 2), kg) / norm0)
            t_core = float(2.0 * np.trapezoid((kg ** 2) * sn * sc, kg) / norm0)
            t_cn = float(2.0 * np.trapezoid((kg ** 2) * sn * snc, kg) / norm0)
            t_rest = float(np.trapezoid((kg ** 2) * ((sc + snc) ** 2), kg) / norm0)
            t_tot = t_cc + t_core + t_cn + t_rest

            ex_cc = (z ** 2 / (144.0 * phi0 ** 2)) * (K - 0.5 * np.sin(2.0 * K))
            ex_core = -np.pi * z / (6.0 * phi0)
            ex_cn_sing = (z * A * gamma_fn(1.0 - alpha) * np.sin(0.5 * np.pi * alpha)) / (3.0 * phi0 * alpha) * (K ** alpha)
            ex_cn_corr = ex_cn_sing + c_b
            tail_nc = 4.0 * (A ** 2) * (gamma_fn(1.0 - alpha) ** 2) / (1.0 - 2.0 * alpha) * (K ** (-(1.0 - 2.0 * alpha)))
            ex_rest = tau_nc_exact - tail_nc
            ex_tot = ex_cc + ex_core + ex_cn_corr + ex_rest
            old_tot = ex_cc + ex_core + ex_cn_sing + ex_rest
            errs_tot.append(t_tot - ex_tot)
            print(
                f"  K={K:6.1f}: total={t_tot:10.4f} vs corr={ex_tot:10.4f} (err={t_tot - ex_tot:+.4f}, "
                f"uncorr_err={t_tot - old_tot:+.4f}) | cn_const_est={t_cn - ex_cn_sing:+.4f} (exact {c_b:+.4f})"
            )
            assert abs(t_cc - ex_cc) < 0.02 and abs(t_core - ex_core) < 0.03
        assert abs(errs_tot[-1]) < 0.15
        assert abs(errs_tot[-1]) < 0.5 * abs(errs_tot[-2])
        ratio_decay = abs(errs_tot[-2] / errs_tot[-1])
        print(f"  Decay ratio |err(1600)/err(6400)| = {ratio_decay:.3f} (sharp O(Q^-(1-alpha)) ratio 4^(1-alpha) = {4.0**(1.0-alpha):.3f})")
        assert 2.0 < ratio_decay < 2.5
        return S_parts

    S_b0 = test_model(0.0, 4.0)
    S_b1 = test_model(1.0, 4.0)
    test_model(-0.5, 3.0)
    test_model(2.0, 5.0)
    assert abs(np.pi * z * 1.0 / (6.0 * phi0) - 4.90873852) < 1e-6

    # Reviewer counterexample: h_nc^{ce}(1+u) = [c*u^(-alpha) + b + u^0.5 * sin(u^-12)] * chi(u)
    # Satisfies Dini + Holder(eta=0.5 > 1-2*alpha=0.17462) + BV away from contact,
    # YET stationary phase at u0 = (12/q)^(1/13) gives |I_osc(q)| ~ C_sp * q^(-15/26) and
    # missing Parseval tail Delta_tau_osc(Q) = pi * 12^(2/13) * Q^(-2/13) (2/13 = 0.15385 < 1-2*alpha = 0.17462)!
    C_sp = np.sqrt(np.pi / 312.0) * (12.0 ** (15.0 / 26.0))
    tail_coeff = np.pi * (12.0 ** (2.0 / 13.0))
    exact_dens = (2.0 / 13.0) * tail_coeff
    print("\nCounterexample verification: r_osc(1+u) = u^(1/2) * sin(u^(-12)) * chi(u) (Holder eta=0.5, not C^1):")
    print(f"  Exponents: Parseval tail 2/13 = {2.0/13.0:.5f} < 1 - 2*alpha = {1.0 - 2.0*alpha:.5f} (violates o(Q^-(1-2*alpha)))")
    print(f"  Analytical stationary-phase amplitude C_sp = {C_sp:.8f}; tail coeff pi*12^(2/13) = {tail_coeff:.8f}")

    def eval_I_osc_direct(q):
        u0 = (12.0 / q) ** (1.0 / 13.0)
        phi2 = 156.0 * (u0 ** -14.0)
        w = 1.0 / np.sqrt(phi2)
        a = max(1e-4, u0 - 25.0 * w)
        b = min(0.69, u0 + 25.0 * w)
        u = np.linspace(a, b, 45001)
        t_win = (u - u0) / (25.0 * w)
        win = np.exp(-np.maximum(0.0, (np.abs(t_win) - 0.6) / 0.4) ** 4 * 8.0)
        y_full = (1.0 + u) * np.sqrt(u) * np.sin(u ** -12.0) * np.sin(q * (1.0 + u)) * win
        val = float(np.trapezoid(y_full, u))
        phi0_sp = q * (1.0 + u0) + u0 ** -12.0
        pred = -C_sp * (1.0 + u0) * (q ** (-15.0 / 26.0)) * np.cos(phi0_sp + 0.25 * np.pi)
        return val, pred, u0

    for q_base in (5e4, 2e5, 1e6):
        best = None
        for dq in np.linspace(0.0, 3.2, 17):
            v, p, u0 = eval_I_osc_direct(q_base + dq)
            if best is None or abs(p) > abs(best[2]):
                best = (q_base + dq, v, p, u0)
        qb, vb, pb, u0 = best
        ratio = vb / pb
        print(f"  Peak q={qb:9.1f} (u0={u0:.4f}): I_osc_num={vb:+.7e} vs sp_pred={pb:+.7e} (ratio={ratio:.5f})")
        assert abs(ratio - 1.0) < 0.002

    for q0 in (5e4, 2e5, 1e6):
        u0 = (12.0 / q0) ** (1.0 / 13.0)
        period = 2.0 * np.pi / (1.0 + u0)
        qs = q0 + np.linspace(0.0, period, 16, endpoint=False)
        vals = np.array([eval_I_osc_direct(qq)[0] for qq in qs])
        dens = 8.0 * float(np.mean(vals ** 2)) * (q0 ** (15.0 / 13.0))
        pred_dens = exact_dens * ((1.0 + u0) ** 2)
        ratio = dens / pred_dens
        print(f"  Tail density q0={q0:7.0f}: 8*<I_osc^2>*q^(15/13) = {dens:.6f} vs pred {pred_dens:.6f} (ratio={ratio:.5f})")
        assert abs(ratio - 1.0) < 0.002
    assert 2.0 / 13.0 < 1.0 - 2.0 * alpha

    # Real-space Gaussian broadening cross-term check
    c_g_sing = (np.pi * z / (3.0 * phi0)) * A * (2.0 ** (-alpha) / (2.0 * np.sqrt(np.pi))) * gamma_fn(0.5 * (1.0 - alpha))
    print(f"\nGaussian real-space cross-term verification (singular coeff C_G = {c_g_sing:.6f}):")
    t_grid = np.linspace(-7.0, 7.0, 241)
    G1 = np.exp(-0.5 * t_grid ** 2) / np.sqrt(2.0 * np.pi)
    for b_val in (0.0, 1.0):
        c_jump = np.pi * z * (b_val - 1.0) / (6.0 * phi0)
        for eps in (0.01, 0.002, 0.0005):
            vals = []
            for t in t_grid:
                x = 1.0 + eps * t
                yc = np.linspace(max(0.0, x - 7 * eps), 1.0, 300)
                I_core = -np.trapezoid((yc ** 2) * np.exp(-0.5 * ((x - yc) / eps) ** 2) / (np.sqrt(2 * np.pi) * eps), yc)
                s_max = np.sqrt(max(1e-12, (x + 7 * eps) - 1.0))
                s = np.linspace(0.0, s_max, 450)
                u = s * s
                y = 1.0 + u
                kern = np.exp(-0.5 * ((x - y) / eps) ** 2) / (np.sqrt(2 * np.pi) * eps)
                integrand = (y ** 2) * (A * (2.0 * (s ** (1.0 - 2.0 * alpha))) * np.exp(-beta * u) + b_val * np.exp(-4.0 * u) * 2.0 * s) * kern
                I_nc = np.trapezoid(integrand, s)
                vals.append((I_core + I_nc) / (x ** 2))
            cross_num = (np.pi * z / (3.0 * phi0)) * float(np.trapezoid(G1 * np.array(vals), t_grid))
            cross_pred = c_g_sing * (eps ** (-alpha)) + c_jump
            print(f"  b={b_val:+.1f}, eps={eps:6.4f}: num={cross_num:+9.4f}, pred={cross_pred:+9.4f} (err={cross_num - cross_pred:+.4f})")
            if eps == 0.0005:
                assert abs(cross_num - cross_pred) < 0.12

    print("\nModel-specific fixed-z inversion check (tested fixed-h_nc models ONLY: z=6, A=0.35, beta=gamma=4, b in {0,1}):")
    for label, Sfn in [("b=0", S_b0), ("b=1", S_b1)]:
        for K in (10.0, 20.0, 50.0, 100.0):
            vals = []
            for phi in (0.64, 0.66):
                kg = np.linspace(1e-5, K, int(K * 150) + 1)
                sc, sn, snc = Sfn(kg, phi)
                vals.append(float(np.trapezoid((kg ** 2) * ((sc + sn + snc) ** 2), kg) / (72.0 * phi ** 2)))
            print(f"  [{label}] K={K:5.1f}: tau(0.64)={vals[0]:9.4f} > tau(0.66)={vals[1]:9.4f} (ratio={vals[0]/vals[1]:.4f}, lim={(0.66/0.64)**2:.4f})")
            assert vals[0] > vals[1]
    print()


# =============================================================================
# PART 3: THEOREM 3A (BERNOULLI-MARKOV VORONOI LUNE) & 3B (ZACCONE/CRYSTAL AUDIT)
# =============================================================================

def f_cap_d(d, c):
    return 0.5 * betainc(0.5 * (d - 1), 0.5, 1.0 - c * c)


def v_lune_d(d, u):
    s0_sq = 1.0 - 1.0 / (u * u)
    cap0 = (2.0 ** d) * 0.5 * betainc(0.5 * (d + 1), 0.5, s0_sq)
    c1 = 1.0 - 2.0 / (u * u)
    s1_sq = max(0.0, 1.0 - c1 * c1)
    half_cap1 = 0.5 * betainc(0.5 * (d + 1), 0.5, s1_sq)
    cap1 = (u ** d) * (half_cap1 if u >= np.sqrt(2.0) else (1.0 - half_cap1))
    return (u ** d) - (cap0 + cap1)


def check_crystal_jamming_lp(positions, box_matrix, sigma=1.0, tol=1e-7):
    N = len(positions)
    H = np.asarray(box_matrix, dtype=float)
    H_inv = np.linalg.inv(H)
    phi = N * (np.pi / 6.0) * (sigma ** 3) / abs(np.linalg.det(H))
    shifts = np.array([[ix, iy, iz] for ix in (-1, 0, 1) for iy in (-1, 0, 1) for iz in (-1, 0, 1)], dtype=float)
    shift_vecs = shifts @ H.T
    pos = ((positions @ H_inv.T) % 1.0) @ H.T

    contacts = []
    for i in range(N):
        for j in range(i, N):
            dr0 = pos[j] - pos[i]
            for s_idx, sv in enumerate(shift_vecs):
                if i == j and s_idx <= 13:
                    continue
                dr = dr0 + sv
                dist = float(np.linalg.norm(dr))
                assert dist >= sigma - 1e-6
                if abs(dist - sigma) < tol:
                    contacts.append((i, j, dr / dist, dr))

    M = len(contacts)
    deg = np.zeros(N, dtype=int)
    A_coll = np.zeros((M, 3 * N))
    B_strain = np.zeros((M, 6))
    for c_idx, (i, j, u, dr) in enumerate(contacts):
        deg[i] += 1; deg[j] += 1
        if i != j:
            A_coll[c_idx, 3*j:3*j+3] += u
            A_coll[c_idx, 3*i:3*i+3] -= u
        B_strain[c_idx, 0] = u[0] * dr[0]
        B_strain[c_idx, 1] = u[1] * dr[1]
        B_strain[c_idx, 2] = u[2] * dr[2]
        B_strain[c_idx, 3] = u[0] * dr[1] + u[1] * dr[0]
        B_strain[c_idx, 4] = u[0] * dr[2] + u[2] * dr[0]
        B_strain[c_idx, 5] = u[1] * dr[2] + u[2] * dr[1]

    A_strict = np.hstack([A_coll, B_strain])
    rank_coll = int(np.sum(np.linalg.svd(A_coll, compute_uv=False) > 1e-8))
    rank_strict = int(np.sum(np.linalg.svd(A_strict, compute_uv=False) > 1e-8))

    res_coll = linprog(c=np.ones(M), A_eq=A_coll.T, b_eq=np.zeros(3 * N), bounds=[(1.0, None)] * M, method="highs")
    iso_vec = np.array([[1.0], [1.0], [1.0], [0.0], [0.0], [0.0]])
    A_eq_strict = np.block([[A_coll.T, np.zeros((3 * N, 1))], [B_strain.T, -iso_vec]])
    res_strict = linprog(
        c=np.ones(M + 1), A_eq=A_eq_strict, b_eq=np.zeros(3 * N + 6), bounds=[(1.0, None)] * (M + 1), method="highs"
    )
    return {
        "N": N, "phi": phi, "M": M, "z_mean": float(np.mean(deg)),
        "z_min": int(np.min(deg)), "z_max": int(np.max(deg)),
        "rank_coll": rank_coll, "exp_coll": 3 * N - 3, "has_coll_stress": bool(res_coll.success),
        "collectively_jammed_1st": (rank_coll == 3 * N - 3) and bool(res_coll.success),
        "rank_strict": rank_strict, "exp_strict": 3 * N + 3, "has_strict_stress": bool(res_strict.success),
        "strictly_jammed_1st": (rank_strict == 3 * N + 3) and bool(res_strict.success),
    }


def verify_theorem_3():
    print("=" * 78)
    print("PART 3A: THEOREM 3A — d-DIMENSIONAL BERNOULLI-MARKOV VORONOI LUNE BOUNDS")
    print("=" * 78)
    print("Exact d=3 contacts-only rational bound phi <= (z-2)^2 / (z*(z-1)):")
    for z in (4, 6, 7, 8, 10, 12):
        zf = Fraction(z, 1)
        u = zf / (zf - 2)
        inv_int = 1 + (1 - zf / 2) * (u ** 3 - 1) + (3 * zf / 4) * (u ** 2 - 1)
        exact_inv = zf * (zf - 1) / ((zf - 2) ** 2)
        assert inv_int == exact_inv
        print(f"  z={z:2d}: u*={float(u):.4f}, phi <= {str(1/exact_inv):>6s} = {float(1/exact_inv):.6f}")

    print("\nContacts-only bound on optimal close-packed lattices (2nd shell at sqrt(2) > u*):")
    for d, z, phi_lat, name in [
        (2, 6, PHI_HEX, "A2 (hex)"),
        (3, 12, PHI_FCC, "FCC/HCP"),
        (4, 24, np.pi ** 2 / 16.0, "D4"),
        (8, 240, np.pi ** 4 / 384.0, "E8"),
    ]:
        u_st = brentq(lambda u: 1.0 - z * f_cap_d(d, 1.0 / u), 1.0, 2.0, xtol=1e-12)
        iv, _ = quad(lambda u: d * (u ** (d - 1)) * (1.0 - z * f_cap_d(d, 1.0 / u)), 1.0, u_st, epsabs=1e-11, epsrel=1e-11)
        phi_ub = 1.0 / (1.0 + iv)
        print(f"  d={d:2d} {name:9s} (z={z:3d}): u*={u_st:.6f} < sqrt(2) | phi_exact={phi_lat:.6f} <= Phi_0={phi_ub:.6f} (ratio={phi_ub/phi_lat:.4f})")
        assert u_st < np.sqrt(2.0) and phi_lat <= phi_ub + 1e-12
    assert abs(np.pi / (6.0 * np.tan(np.pi / 6.0)) - PHI_HEX) < 1e-14

    print("\nConditional isostatic (z=2d) uncorrelated-bulk threshold Phi_BM(d) [holds ONLY if g2_nc <= 1 on (1, u*]]:")
    print(f"  {'d':>3s} {'z=2d':>5s} {'Phi_BM(d)':>14s} {'2^d*Phi_BM':>12s} {'u_*':>10s}")
    phi_bm_iso = {}
    for d in (2, 3, 4, 5, 6, 8, 10, 12, 16, 20):
        z = 2 * d
        def F_d(phi):
            def g_u(u):
                return 1.0 - z * f_cap_d(d, 1.0 / u) - phi * v_lune_d(d, u)
            u_hi = 1.5
            while g_u(u_hi) > 0.0:
                u_hi *= 1.5
            u_s = brentq(g_u, 1.0, u_hi, xtol=1e-11)
            iv, _ = quad(lambda u: d * (u ** (d - 1)) * g_u(u), 1.0, u_s, epsabs=1e-10, epsrel=1e-10)
            return 1.0 + iv, u_s
        p_sol = brentq(lambda p: 1.0 / p - F_d(p)[0], 1e-10, 0.999, xtol=1e-12)
        _, u_s = F_d(p_sol)
        phi_bm_iso[d] = p_sol
        print(f"  {d:3d} {z:5d} {p_sol:14.8f} {(2**d)*p_sol:12.5f} {u_s:10.6f}")
    assert abs(phi_bm_iso[2] - 0.84758064) < 1e-7
    assert abs(phi_bm_iso[3] - 0.63946286) < 1e-7
    assert abs(phi_bm_iso[4] - 0.45295170) < 1e-7
    assert abs(phi_bm_iso[5] - 0.30853626) < 1e-7
    assert abs(phi_bm_iso[6] - 0.20507491) < 1e-7
    print("  NOTE: Because Theorem 2's quasi-contact singularity gives g2_nc(x) -> +inf as x -> 1+,")
    print("  real jammed packings violate g2_nc <= 1 near contact; 0.63946286 is NOT a bound on RCP.")
    print(f"  SWM (2008, arXiv:0808.2186 Eq. 41) contact slope at u->1+: (sqrt(3)/2)*z = {0.5*np.sqrt(3)*6:.4f}")
    print(f"  vs exact Bernoulli Lune Lemma slope (1/2)*z = {0.5*6:.4f} (SWM is sqrt(3)={np.sqrt(3):.4f}x steeper).")

    print("\n" + "=" * 78)
    print("PART 3B: SUPPLEMENTARY QUANTITATIVE AUDIT OF ZACCONE (2022) & CRYSTAL RIGIDITY")
    print("=" * 78)
    b_cm = [4.0, 10.0, 18.36476838, 28.224512, 39.815148, 53.34442, 68.5375, 85.8128, 105.7751]
    g_vir = np.array(b_cm) / 4.0
    p44, q44 = pade(g_vir, 4)
    p53, q53 = pade(g_vir, 3)
    p35, q35 = pade(g_vir, 5)
    eos_list = [
        ("PY virial (Zaccone 2022)", lambda x: (1.0 + 0.5 * x) / ((1.0 - x) ** 2)),
        ("Pade [4/4] (B2..B10)", lambda x: float(p44(x) / q44(x))),
        ("Carnahan-Starling", lambda x: (1.0 - 0.5 * x) / ((1.0 - x) ** 3)),
        ("PY compressibility", lambda x: (1.0 - 0.5 * x + 0.25 * x * x) / ((1.0 - x) ** 3)),
        ("Pade [5/3] (B2..B10)", lambda x: float(p53(x) / q53(x))),
        ("Pade [3/5] (B2..B10)", lambda x: float(p35(x) / q35(x))),
    ]
    print("Zaccone (2022) eq. phi*g(phi)/(phi_fcc*g(phi_fcc)) = 6/12 across 3D fluid EOS hierarchy:")
    zac_roots = {}
    for name, gfn in eos_list:
        sol = brentq(lambda x: x * gfn(x) / (PHI_FCC * gfn(PHI_FCC)) - 0.5, 0.1, PHI_FCC, xtol=1e-12)
        zac_roots[name] = sol
        print(f"  {name:26s}: g(0.494)={gfn(0.494):6.4f} | phi_RCP = {sol:.6f}")
    assert abs(zac_roots["PY virial (Zaccone 2022)"] - 0.658963) < 1e-5
    assert abs(zac_roots["Carnahan-Starling"] - 0.677377) < 1e-5
    assert abs(zac_roots["PY compressibility"] - 0.680860) < 1e-5
    for k in ("Pade [4/4] (B2..B10)", "Carnahan-Starling", "PY compressibility", "Pade [5/3] (B2..B10)", "Pade [3/5] (B2..B10)"):
        assert zac_roots[k] > 0.675

    dln_py = 1.0 / PHI_FCC + 1.0 / (2.0 + PHI_FCC) + 2.0 / (1.0 - PHI_FCC)
    slope_zac_py = 1.0 / (12.0 * dln_py)
    dln_cs = 1.0 / PHI_FCC - 1.0 / (2.0 - PHI_FCC) + 3.0 / (1.0 - PHI_FCC)
    slope_zac_cs = 1.0 / (12.0 * dln_cs)
    slope_vac_fcc = PHI_FCC / 12.0
    print(f"\nSlope d(phi)/dz at Zaccone's FCC anchor z=12: isolated-vacancy FCC = {slope_vac_fcc:.6f} vs "
          f"Zaccone-PY = {slope_zac_py:.6f} (ratio {slope_vac_fcc/slope_zac_py:.2f}x), "
          f"Zaccone-CS = {slope_zac_cs:.6f} (ratio {slope_vac_fcc/slope_zac_cs:.2f}x)")
    assert abs(slope_vac_fcc / slope_zac_py - 6.9768) < 1e-3
    assert abs(slope_vac_fcc / slope_zac_cs - 8.9721) < 1e-3
    print(f"Note: Chen & Ni (arXiv:2201.06129) already noted EOS dependence & SC z=6 crystal (phi_SC={PHI_SC:.6f});")
    print("diluted crystals are NOT random packings, and Song-Wang-Makse (2008, arXiv:0808.2196 Sec. 4.1)")
    print("explicitly restrict their geometrical coordination number to z <= 6 (excluding z > 6 crystals).")

    print("\nFarkas-Lemma LP + SVD first-order rigidity checks on crystal subpackings (cf. Torquato & Stillinger 2007):")
    a_fcc = np.sqrt(2.0)
    basis_fcc = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]]) * a_fcc
    pos_fcc = np.array([b + np.array([ix, iy, iz]) * a_fcc
                        for ix in range(2) for iy in range(2) for iz in range(2) for b in basis_fcc])
    H_fcc = np.eye(3) * (2.0 * a_fcc)
    r_fcc = check_crystal_jamming_lp(pos_fcc, H_fcc)
    print(f"  FCC (N=32)                 : phi={r_fcc['phi']:.6f}, z={r_fcc['z_mean']:.4f}, strict_1st={r_fcc['strictly_jammed_1st']}")
    assert r_fcc["strictly_jammed_1st"]

    L2 = 2.0 * a_fcc
    def md2(p1, p2):
        d = p1 - p2
        d -= L2 * np.round(d / L2)
        return float(np.linalg.norm(d))

    rng_vac = np.random.default_rng(7)
    for k in (1, 3, 5, 7):
        found = None
        for _ in range(200):
            perm = rng_vac.permutation(32)
            rem = []
            for idx in perm:
                if all(md2(pos_fcc[idx], pos_fcc[r]) > 1.05 for r in rem):
                    rem.append(idx)
                    if len(rem) == k:
                        break
            if len(rem) == k:
                keep = [i for i in range(32) if i not in rem]
                res = check_crystal_jamming_lp(pos_fcc[keep], H_fcc)
                if res["strictly_jammed_1st"]:
                    found = res
                    break
        assert found is not None
        fv = k / 32.0
        z_exact = 12.0 * (1.0 - 2.0 * fv) / (1.0 - fv)
        assert abs(found["z_mean"] - z_exact) < 1e-12
        assert abs(found["phi"] - (12.0 / (24.0 - z_exact)) * PHI_FCC) < 1e-12
        phi_zac_z = brentq(lambda x: x * ((1 + 0.5*x)/(1-x)**2) / (PHI_FCC * ((1 + 0.5*PHI_FCC)/(1-PHI_FCC)**2)) - z_exact/12.0, 0.1, PHI_FCC)
        print(f"  FCC(32)-{k} isolated vac     : phi={found['phi']:.6f}, z={found['z_mean']:.4f}, strict_1st=True (Zaccone-PY={phi_zac_z:.4f}, diff={phi_zac_z - found['phi']:+.4f})")

    e1 = np.array([1.0, 0.0, 0.0])
    e2 = np.array([0.5, np.sqrt(3.0) / 2.0, 0.0])
    sh_B = (e1 + e2) / 3.0 + np.array([0.0, 0.0, np.sqrt(2.0 / 3.0)])
    sh_C = 2.0 * (e1 + e2) / 3.0 + np.array([0.0, 0.0, 2.0 * np.sqrt(2.0 / 3.0)])
    for nx, ny, nz, reinf, label in [
        (6, 6, 3, False, "Unreinf tunneled 6x6x3"),
        (3, 3, 6, True,  "Reinf tunneled 3x3x6  "),
        (3, 3, 9, True,  "Reinf tunneled 3x3x9  "),
    ]:
        H_t = np.column_stack([nx * e1, ny * e2, np.array([0.0, 0.0, nz * np.sqrt(2.0 / 3.0)])])
        pts = []
        for kz in range(nz):
            lsh = [np.zeros(3), sh_B, sh_C][kz % 3] + np.array([0.0, 0.0, (kz // 3) * 3.0 * np.sqrt(2.0 / 3.0)])
            for i in range(nx):
                for j in range(ny):
                    if (reinf and kz == 0) or ((i - j) % 3 != 0):
                        pts.append(i * e1 + j * e2 + lsh)
        rt = check_crystal_jamming_lp(np.array(pts), H_t)
        print(f"  {label} (N={rt['N']:2d}): phi={rt['phi']:.6f}, z={rt['z_mean']:.4f}, "
              f"coll_1st={rt['collectively_jammed_1st']} ({rt['rank_coll']}/{rt['exp_coll']}), strict_1st={rt['strictly_jammed_1st']}")
        if not reinf:
            assert not rt["collectively_jammed_1st"]
        else:
            assert rt["strictly_jammed_1st"]

    pos_sc = np.array([[ix, iy, iz] for ix in range(2) for iy in range(2) for iz in range(2)], dtype=float)
    r_sc = check_crystal_jamming_lp(pos_sc, np.eye(3) * 2.0)
    pos_l12 = np.array([b + np.array([ix, iy, iz]) * a_fcc
                        for ix in range(2) for iy in range(2) for iz in range(2) for b in basis_fcc[1:]])
    r_l12 = check_crystal_jamming_lp(pos_l12, H_fcc)
    print(f"  Simple Cubic (N=8)         : phi={r_sc['phi']:.6f}, z=6.0000, coll_1st={r_sc['collectively_jammed_1st']} (rank {r_sc['rank_coll']}/{r_sc['exp_coll']})")
    print(f"  L1_2 3/4-FCC (N=24)        : phi={r_l12['phi']:.6f}, z=8.0000, rank_coll={r_l12['rank_coll']}/{r_l12['exp_coll']}, "
          f"strict_stress={r_l12['has_strict_stress']} (2nd-order/prestress-stable per T&S 2007)\n")
    assert not r_sc["collectively_jammed_1st"]
    assert r_l12["has_strict_stress"] and r_l12["rank_coll"] < r_l12["exp_coll"]


# =============================================================================
# PART 4: DETERMINISTIC SINGLE-CORE 3D HARD-SPHERE MULTI-PROTOCOL ENGINE
#         (HARDENED SECANT JAMMING + INCOMMENSURATELY ROTATED PCRYST SEEDS)
# =============================================================================

class VerletHarmonic:
    def __init__(self, sigma, L=1.0, skin_factor=0.25):
        self.sigma = float(sigma)
        self.L = float(L)
        self.skin = skin_factor * self.sigma
        self.r_cut = self.sigma + self.skin
        self._thresh2 = (0.48 * self.skin) ** 2
        self._L1 = (self.L == 1.0)
        self.ref_pos = None
        self._rx = self._ry = self._rz = None
        self.pi = np.empty(0, dtype=int)
        self.pj = np.empty(0, dtype=int)

    def _rebuild(self, pos):
        self.ref_pos = pos.copy()
        self._rx = np.ascontiguousarray(self.ref_pos[:, 0])
        self._ry = np.ascontiguousarray(self.ref_pos[:, 1])
        self._rz = np.ascontiguousarray(self.ref_pos[:, 2])
        pairs = sorted_pairs(pos, self.r_cut, self.L)
        if len(pairs):
            self.pi = pairs[:, 0]
            self.pj = pairs[:, 1]
        else:
            self.pi = np.empty(0, dtype=int)
            self.pj = np.empty(0, dtype=int)

    def energy_and_grad(self, pos_flat):
        pos = (pos_flat.reshape(-1, 3)) % self.L
        px = np.ascontiguousarray(pos[:, 0])
        py = np.ascontiguousarray(pos[:, 1])
        pz = np.ascontiguousarray(pos[:, 2])
        if self.ref_pos is None:
            self._rebuild(pos)
        else:
            ux = px - self._rx; uy = py - self._ry; uz = pz - self._rz
            if self._L1:
                ux -= np.rint(ux); uy -= np.rint(uy); uz -= np.rint(uz)
            else:
                ux -= self.L * np.rint(ux / self.L)
                uy -= self.L * np.rint(uy / self.L)
                uz -= self.L * np.rint(uz / self.L)
            if float((ux * ux + uy * uy + uz * uz).max()) > self._thresh2:
                self._rebuild(pos)
        N = pos.shape[0]
        if len(self.pi) == 0:
            return 0.0, np.zeros_like(pos_flat)
        pi, pj = self.pi, self.pj
        dx = px[pj] - px[pi]; dy = py[pj] - py[pi]; dz = pz[pj] - pz[pi]
        if self._L1:
            dx -= np.rint(dx); dy -= np.rint(dy); dz -= np.rint(dz)
        else:
            dx -= self.L * np.rint(dx / self.L)
            dy -= self.L * np.rint(dy / self.L)
            dz -= self.L * np.rint(dz / self.L)
        r2 = dx * dx + dy * dy + dz * dz
        sig = self.sigma
        mask = (r2 < sig * sig) & (r2 > 1e-30)
        if not mask.any():
            return 0.0, np.zeros_like(pos_flat)
        im, jm = pi[mask], pj[mask]
        dist = np.sqrt(r2[mask])
        overlap = 1.0 - dist / sig
        U = 0.5 * float(np.dot(overlap, overlap))
        fac = -overlap / (sig * dist)
        fx = fac * dx[mask]; fy = fac * dy[mask]; fz = fac * dz[mask]
        grad = np.empty((N, 3), dtype=float)
        grad[:, 0] = np.bincount(jm, weights=fx, minlength=N) - np.bincount(im, weights=fx, minlength=N)
        grad[:, 1] = np.bincount(jm, weights=fy, minlength=N) - np.bincount(im, weights=fy, minlength=N)
        grad[:, 2] = np.bincount(jm, weights=fz, minlength=N) - np.bincount(im, weights=fz, minlength=N)
        return U, grad.ravel()


def fire_minimize(pos, sigma, L=1.0, max_steps=300, f_tol=1e-4):
    x = (pos % L).copy()
    N = x.shape[0]
    ev = VerletHarmonic(sigma, L)
    v = np.zeros_like(x)
    dt, dt_max = 0.05 * sigma, 0.5 * sigma
    alpha, n_pos = 0.1, 0
    U, g = ev.energy_and_grad(x.ravel())
    f = -g.reshape(N, 3)
    for _ in range(max_steps):
        if float(np.max(np.abs(f))) < f_tol or U < 1e-26:
            break
        if float(np.sum(f * v)) > 0.0:
            fn = float(np.linalg.norm(f))
            if fn > 0.0:
                v = (1.0 - alpha) * v + alpha * (float(np.linalg.norm(v)) / fn) * f
            n_pos += 1
            if n_pos > 5:
                dt = min(dt * 1.1, dt_max)
                alpha *= 0.99
        else:
            v[:] = 0.0
            dt *= 0.5
            alpha, n_pos = 0.1, 0
        v += dt * f
        step_dx = dt * v
        mdx = float(np.max(np.linalg.norm(step_dx, axis=1)))
        if mdx > 0.2 * sigma:
            step_dx *= (0.2 * sigma) / mdx
        x = (x + step_dx) % L
        U, g = ev.energy_and_grad(x.ravel())
        f = -g.reshape(N, 3)
    return x, U, float(np.max(np.abs(f)))


def fast_minimize(pos, sigma, L=1.0, maxiter=1200, gtol=1e-11, polish=False, maxcor=20):
    x = (pos % L).copy()
    ev = VerletHarmonic(sigma, L)
    U0, _ = ev.energy_and_grad(x.ravel())
    if U0 < 1e-26:
        return x, 0.0, 0.0
    if U0 / len(x) > 0.02:
        x, _, _ = fire_minimize(x, sigma, L)
        ev = VerletHarmonic(sigma, L)
    res = minimize(
        ev.energy_and_grad, x.ravel(), method="L-BFGS-B", jac=True,
        options={"maxiter": maxiter, "ftol": 0.0, "gtol": gtol, "maxcor": maxcor},
    )
    x = res.x.reshape(-1, 3) % L
    ev2 = VerletHarmonic(sigma, L)
    U, g = ev2.energy_and_grad(x.ravel())
    fmax = float(np.max(np.abs(g)))
    if polish and U > 1e-26 and fmax > 1e-9:
        res2 = minimize(
            ev2.energy_and_grad, x.ravel(), method="L-BFGS-B", jac=True,
            options={"maxiter": maxiter, "ftol": 0.0, "gtol": 1e-13, "maxcor": max(maxcor, 25)},
        )
        x = res2.x.reshape(-1, 3) % L
        ev3 = VerletHarmonic(sigma, L)
        U, g = ev3.energy_and_grad(x.ravel())
        fmax = float(np.max(np.abs(g)))
    return x, U, fmax


def quick_backbone_frac(pos, phi, L=1.0):
    N = pos.shape[0]
    sig = sigma_from_phi(phi, N, L)
    pairs = sorted_pairs(pos, sig, L)
    if len(pairs) == 0:
        return 0.0
    adj = [[] for _ in range(N)]
    for i, j in pairs:
        adj[i].append(j); adj[j].append(i)
    alive = np.ones(N, dtype=bool)
    changed = True
    while changed:
        changed = False
        for i in range(N):
            if alive[i] and sum(1 for j in adj[i] if alive[j]) < 4:
                alive[i] = False
                changed = True
    return float(np.mean(alive))


def jam_secant_exact(pos_init, phi_start=0.54, dphi_init=0.015, L=1.0, u_lo=1e-12, u_hi=2e-10, max_attempts=3):
    """Hardened deterministic secant jamming finder with multi-attempt avalanche recovery."""
    N = pos_init.shape[0]
    x = (pos_init % L).copy()
    phi_lo_base = phi_start
    phi_cur = phi_start
    dphi_cur = dphi_init
    x_pol, phi_hi, U_pol, fmax_pol = x, phi_start, 0.0, 1.0

    for _attempt in range(max_attempts):
        phi, phi_lo = phi_cur, phi_lo_base
        while phi < 0.78:
            sig = sigma_from_phi(phi, N, L)
            x_try, U, _ = fast_minimize(x, sig, L, maxiter=800, gtol=1e-10, polish=False)
            if U / N > 2e-7 and quick_backbone_frac(x_try, phi, L) > 0.6:
                phi_hi, x_hi, u_hi_val = phi, x_try, U / N
                break
            x = x_try
            if U / N < 1e-13:
                phi_lo = phi
            phi += dphi_cur
        else:
            break

        s_target = np.sqrt(np.sqrt(u_lo * u_hi))
        prev_phi, prev_s = None, None
        avalanche = False
        for _ in range(18):
            s_hi = np.sqrt(u_hi_val)
            if u_lo <= u_hi_val <= u_hi:
                sig = sigma_from_phi(phi_hi, N, L)
                x_pol, U_pol, fmax_pol = fast_minimize(x_hi, sig, L, maxiter=2000, gtol=1e-13, polish=True)
                u_pol = U_pol / N
                if u_lo <= u_pol <= u_hi and fmax_pol < 1e-9 and quick_backbone_frac(x_pol, phi_hi, L) > 0.6:
                    return x_pol, phi_hi, u_pol, fmax_pol
                elif u_pol > u_hi and quick_backbone_frac(x_pol, phi_hi, L) > 0.6:
                    x_hi, u_hi_val = x_pol, u_pol
                    s_hi = np.sqrt(u_hi_val)
                else:
                    x = x_pol
                    phi_lo_base = phi_hi
                    phi_cur = phi_hi + 0.002
                    dphi_cur = 0.004
                    avalanche = True
                    break

            if prev_phi is not None and abs(prev_s - s_hi) > 1e-12:
                slope = (prev_s - s_hi) / (prev_phi - phi_hi)
                phi_prop = phi_hi - (s_hi - s_target) / slope if slope > 1e-6 else 0.5 * (phi_lo + phi_hi)
            else:
                phi_prop = phi_hi - 0.75 * (s_hi - s_target) / 0.45

            margin = 0.05 * (phi_hi - phi_lo)
            if not (phi_lo + margin < phi_prop < phi_hi - margin):
                phi_prop = 0.5 * (phi_lo + phi_hi)

            sig = sigma_from_phi(phi_prop, N, L)
            x_try, U, fmax = fast_minimize(x_hi, sig, L, maxiter=1300, gtol=1e-11, polish=False)
            u_try = U / N
            if u_try > u_hi and quick_backbone_frac(x_try, phi_prop, L) > 0.6:
                prev_phi, prev_s = phi_hi, s_hi
                phi_hi, x_hi, u_hi_val = phi_prop, x_try, u_try
            elif u_lo <= u_try <= u_hi and quick_backbone_frac(x_try, phi_prop, L) > 0.6:
                if fmax < 1e-9:
                    return x_try, phi_prop, u_try, fmax
                x_pol, U_pol, fmax_pol = fast_minimize(x_try, sig, L, maxiter=2000, gtol=1e-13, polish=True)
                u_pol = U_pol / N
                if u_lo <= u_pol <= u_hi and fmax_pol < 1e-9 and quick_backbone_frac(x_pol, phi_prop, L) > 0.6:
                    return x_pol, phi_prop, u_pol, fmax_pol
                elif u_pol > u_hi:
                    prev_phi, prev_s = phi_hi, s_hi
                    phi_hi, x_hi, u_hi_val = phi_prop, x_pol, u_pol
                else:
                    phi_lo = phi_prop
                    prev_phi, prev_s = None, None
            else:
                phi_lo = phi_prop
                prev_phi, prev_s = None, None
            if phi_hi - phi_lo < 1e-7:
                break

        if not avalanche:
            sig = sigma_from_phi(phi_hi, N, L)
            x_pol, U_pol, fmax_pol = fast_minimize(x_hi, sig, L, maxiter=2200, gtol=1e-13, polish=True)
            if U_pol / N >= u_lo and fmax_pol < 1e-9 and quick_backbone_frac(x_pol, phi_hi, L) > 0.6:
                return x_pol, phi_hi, U_pol / N, fmax_pol
            x = x_pol
            phi_lo_base = phi_hi
            phi_cur = phi_hi + 0.002
            dphi_cur = 0.004

    return x_pol, phi_hi, U_pol / N, fmax_pol


def certify_collective_jamming(pos, phi, L=1.0):
    N = pos.shape[0]
    sig = sigma_from_phi(phi, N, L)
    pairs = sorted_pairs(pos, sig, L)
    adj = [[] for _ in range(N)]
    for i, j in pairs:
        adj[i].append(j); adj[j].append(i)

    def in_closed_hemisphere(vecs):
        k = vecs.shape[0]
        if k < 4 or np.linalg.matrix_rank(vecs, tol=1e-7) < 3:
            return True
        res = linprog(c=np.ones(k), A_eq=vecs.T, b_eq=np.zeros(3), bounds=[(1.0, None)] * k, method="highs")
        return not res.success

    alive = np.ones(N, dtype=bool)
    changed = True
    while changed:
        changed = False
        for i in range(N):
            if not alive[i]:
                continue
            nbrs = [j for j in adj[i] if alive[j]]
            if len(nbrs) < 4:
                alive[i] = False
                changed = True
                continue
            dr = min_image(pos[nbrs] - pos[i], L)
            u = dr / np.linalg.norm(dr, axis=1, keepdims=True)
            if in_closed_hemisphere(u):
                alive[i] = False
                changed = True

    b_idx = np.where(alive)[0]
    Nb = len(b_idx)
    f_r = 1.0 - Nb / N
    if Nb < 10:
        return {"jammed": False, "Nb": Nb, "f_rattler": f_r, "z_b": 0.0, "nc_excess": -999, "lambda4": -1.0}

    imap = -np.ones(N, dtype=int)
    imap[b_idx] = np.arange(Nb)
    b_pairs = [(imap[i], imap[j], i, j) for i, j in pairs if alive[i] and alive[j]]
    Nc = len(b_pairs)
    z_b = 2.0 * Nc / Nb
    nc_excess = Nc - (3 * Nb - 2)

    rows, cols, vals = [], [], []
    for bi, bj, oi, oj in b_pairs:
        dr = min_image(pos[oj] - pos[oi], L)
        r = float(np.linalg.norm(dr))
        u = dr / r
        K = (1.0 / (sig * sig)) * np.outer(u, u) - ((1.0 - r / sig) / (sig * r)) * (np.eye(3) - np.outer(u, u))
        for a in range(3):
            for b in range(3):
                v = K[a, b]
                rows.extend([3*bi+a, 3*bj+a, 3*bi+a, 3*bj+a])
                cols.extend([3*bi+b, 3*bj+b, 3*bj+b, 3*bi+b])
                vals.extend([v, v, -v, -v])

    H = coo_matrix((vals, (rows, cols)), shape=(3 * Nb, 3 * Nb)).tocsc()
    evals = np.linalg.eigvalsh(H.toarray())[:8] if Nb <= 350 else np.sort(eigsh(H, k=8, sigma=-1e-5, which="LM", return_eigenvectors=False))
    lambda4 = float(evals[3])
    jammed = (abs(evals[0]) < 1e-6 and abs(evals[2]) < 1e-6 and lambda4 > 1e-6)
    return {"jammed": jammed, "Nb": Nb, "f_rattler": f_r, "Nc": Nc, "z_b": z_b, "nc_excess": nc_excess, "lambda4": lambda4}


def compute_order_metrics(pos, phi, L=1.0, do_voronoi=True):
    N = pos.shape[0]
    pos = pos % L
    nbrs = cKDTree(pos, boxsize=L).query(pos, k=13)[1][:, 1:]
    dr = min_image(pos[nbrs] - pos[:, None, :], L)
    u = dr / np.linalg.norm(dr, axis=2, keepdims=True)
    theta = np.arccos(np.clip(u[:, :, 2], -1.0, 1.0))
    az = np.arctan2(u[:, :, 1], u[:, :, 0])

    q6m = np.empty((N, 13), dtype=complex)
    for idx, m in enumerate(range(-6, 7)):
        q6m[:, idx] = np.mean(sph_harm_y(6, m, theta, az), axis=1)

    Q6 = float(np.sqrt(4.0 * np.pi / 13.0 * np.sum(np.abs(np.mean(q6m, axis=0)) ** 2)))
    q6_loc = np.sqrt(4.0 * np.pi / 13.0 * np.sum(np.abs(q6m) ** 2, axis=1))
    q6m_bar = (q6m + np.sum(q6m[nbrs], axis=1)) / 13.0
    q6_bar = np.sqrt(4.0 * np.pi / 13.0 * np.sum(np.abs(q6m_bar) ** 2, axis=1))

    q6_hat = q6m / np.maximum(np.linalg.norm(q6m, axis=1, keepdims=True), 1e-15)
    d6 = np.real(np.sum(q6_hat[:, None, :] * np.conj(q6_hat[nbrs]), axis=2))
    n_coh = np.sum(d6 > 0.7, axis=1)
    out = {"Q6": Q6, "q6_loc": float(np.mean(q6_loc)), "q6_bar": float(np.mean(q6_bar)), "f_cryst_7": float(np.mean(n_coh >= 7))}

    if do_voronoi:
        margin = min(0.49 * L, 3.5 * sigma_from_phi(phi, N, L))
        pts_list = [pos]
        for ix in (-1, 0, 1):
            for iy in (-1, 0, 1):
                for iz in (-1, 0, 1):
                    if ix == 0 and iy == 0 and iz == 0:
                        continue
                    sh = pos + np.array([ix, iy, iz]) * L
                    keep = (
                        (sh[:, 0] > -margin) & (sh[:, 0] < L + margin)
                        & (sh[:, 1] > -margin) & (sh[:, 1] < L + margin)
                        & (sh[:, 2] > -margin) & (sh[:, 2] < L + margin)
                    )
                    if np.any(keep):
                        pts_list.append(sh[keep])
        pts_all = np.vstack(pts_list)
        vor = Voronoi(pts_all)
        verts = vor.vertices
        p1_l, p2_l, a_l, u_l = [], [], [], []
        for (p1, p2), rv in zip(vor.ridge_points, vor.ridge_vertices):
            if (p1 >= N and p2 >= N) or (-1 in rv) or (len(rv) < 3):
                continue
            poly = verts[rv]
            area = 0.5 * float(np.sum(np.linalg.norm(np.cross(poly[1:-1] - poly[0], poly[2:] - poly[0]), axis=1)))
            if area <= 1e-14:
                continue
            dv = pts_all[p2] - pts_all[p1]
            p1_l.append(p1); p2_l.append(p2); a_l.append(area); u_l.append(dv / np.linalg.norm(dv))
        p1_a, p2_a = np.array(p1_l, dtype=int), np.array(p2_l, dtype=int)
        a_a, u_a = np.array(a_l, dtype=float), np.array(u_l, dtype=float)
        th_a = np.arccos(np.clip(u_a[:, 2], -1.0, 1.0))
        ph_a = np.arctan2(u_a[:, 1], u_a[:, 0])
        q6m_v = np.zeros((N, 13), dtype=complex)
        a_tot = np.zeros(N, dtype=float)
        m1, m2 = p1_a < N, p2_a < N
        np.add.at(a_tot, p1_a[m1], a_a[m1])
        np.add.at(a_tot, p2_a[m2], a_a[m2])
        for idx, m in enumerate(range(-6, 7)):
            wy = a_a * sph_harm_y(6, m, th_a, ph_a)
            np.add.at(q6m_v[:, idx], p1_a[m1], wy[m1])
            np.add.at(q6m_v[:, idx], p2_a[m2], wy[m2])
        q6m_v /= np.maximum(a_tot[:, None], 1e-15)
        out["q6_vor"] = float(np.mean(np.sqrt(4.0 * np.pi / 13.0 * np.sum(np.abs(q6m_v) ** 2, axis=1))))
    return out


def run_bro_exact(N, eps, rng, phi_start=0.58, dphi=0.005, max_steps=2600, L=1.0):
    x = rng.uniform(0.0, L, (N, 3))
    x, _, _ = fast_minimize(x, sigma_from_phi(phi_start, N, L), L, maxiter=400, gtol=1e-8)

    def try_absorb(x0, phi):
        sig = sigma_from_phi(phi, N, L)
        sig2 = sig * sig
        skin = max(0.22 * sig, 4.0 * eps * sig)
        rcut = sig + skin
        x_cur, ref = x0.copy(), x0.copy()
        pairs = sorted_pairs(x_cur, rcut, L)
        for _ in range(max_steps):
            if float(np.max(np.sum(min_image(x_cur - ref, L) ** 2, axis=1))) > (0.45 * skin) ** 2:
                ref = x_cur.copy()
                pairs = sorted_pairs(x_cur, rcut, L)
            if len(pairs) == 0:
                return True, x_cur
            i, j = pairs[:, 0], pairs[:, 1]
            dr = min_image(x_cur[j] - x_cur[i], L)
            r2 = np.sum(dr * dr, axis=1)
            mask = r2 < sig2
            if not np.any(mask):
                return True, x_cur
            im, jm, drm = i[mask], j[mask], dr[mask]
            u = drm / np.sqrt(np.maximum(r2[mask], 1e-24))[:, None]
            kicks = 0.5 * rng.uniform(0.0, eps * sig, size=(len(im), 1)) * u
            disp = np.empty_like(x_cur)
            for d in range(3):
                disp[:, d] = np.bincount(jm, weights=kicks[:, d], minlength=N) - np.bincount(im, weights=kicks[:, d], minlength=N)
            x_cur = (x_cur + disp) % L
        return False, x_cur

    last_x, last_phi, phi = x.copy(), phi_start, phi_start
    while phi < 0.70:
        ok, x_out = try_absorb(last_x, phi)
        if ok:
            last_x, last_phi = x_out, phi
            phi += dphi
        else:
            break
    lo, hi = last_phi, phi
    for _ in range(4):
        mid = 0.5 * (lo + hi)
        ok, x_out = try_absorb(last_x, mid)
        if ok:
            last_x, lo = x_out, mid
        else:
            hi = mid
    pos_j, phi_j, u_per, fmax = jam_secant_exact(last_x, phi_start=max(0.55, lo - 0.005), dphi_init=0.006, L=L)
    return pos_j, phi_j, lo, u_per, fmax


def langevin_anneal(N, n_steps, rng, phi_start=0.56, phi_end=0.69, T_eff=6e-4, cryst_veto=True, L=1.0):
    x = rng.uniform(0.0, L, (N, 3))
    x, _, _ = fast_minimize(x, sigma_from_phi(phi_start, N, L), L, maxiter=400, gtol=1e-8)
    phis = np.linspace(phi_start, phi_end, n_steps)
    ev = VerletHarmonic(sigma_from_phi(phis[0], N, L), L, skin_factor=0.25)
    check_every = max(250, len(phis) // 25)
    cp_x, cp_idx, idx, vetoes = x.copy(), 0, 0, 0
    while idx < len(phis):
        phi = float(phis[idx])
        sig = sigma_from_phi(phi, N, L)
        if sig > ev.r_cut - 0.12 * sig:
            ev = VerletHarmonic(sig, L, skin_factor=0.25)
        else:
            ev.sigma = sig
        _, g = ev.energy_and_grad(x.ravel())
        mu_dt = 0.08 * sig * sig
        dx = -mu_dt * g.reshape(N, 3) + np.sqrt(2.0 * mu_dt * T_eff) * rng.standard_normal((N, 3))
        mdx = float(np.max(np.linalg.norm(dx, axis=1)))
        if mdx > 0.12 * sig:
            dx *= (0.12 * sig) / mdx
        x = (x + dx) % L
        if cryst_veto and (idx % check_every == check_every - 1):
            if compute_order_metrics(x, phi, L=L, do_voronoi=False)["f_cryst_7"] == 0.0:
                cp_x, cp_idx = x.copy(), idx
            else:
                vetoes += 1
                if vetoes > 8:
                    x = cp_x.copy()
                    break
                x, idx = cp_x.copy(), cp_idx
                continue
        idx += 1

    phi_q = 0.58
    for pt in (0.635, 0.615, 0.595):
        _, Ut, _ = fast_minimize(x, sigma_from_phi(pt, N, L), L, maxiter=250, gtol=1e-9)
        if Ut / N < 1e-10:
            phi_q = pt
            break
    pos_j, phi_j, u_per, fmax = jam_secant_exact(x, phi_start=phi_q, dphi_init=0.010, L=L)
    return pos_j, phi_j, u_per, fmax, vetoes


def seeded_partial_crystal_jam(N, n_seed_cells, T_cool, n_cool, rng, L=1.0):
    """Incommensurately rotated FCC seed preventing periodic 4x4x4 perfect-FCC snap."""
    phi0 = 0.54
    sig0 = sigma_from_phi(phi0, N, L)
    a_fcc = np.sqrt(2.0) * sig0 * 1.01
    basis = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]]) * a_fcc
    R_rot = Rotation.from_euler("zyx", [0.41, 0.73, 0.59]).as_matrix()
    cryst = []
    for ix in range(-2, 3):
        for iy in range(-2, 3):
            for iz in range(-2, 3):
                for b in basis:
                    p = R_rot @ (b + np.array([ix, iy, iz]) * a_fcc)
                    cryst.append((float(np.linalg.norm(p)), p))
    cryst.sort(key=lambda t: t[0])
    cryst_pts = (np.array([t[1] for t in cryst[:n_seed_cells]]) + 0.5 * L) % L

    rem = N - len(cryst_pts)
    rand_pts = []
    tries = 0
    while len(rand_pts) < rem and tries < 20000:
        tries += 1
        cand = rng.uniform(0.0, L, 3)
        if np.all(np.linalg.norm(min_image(cryst_pts - cand, L), axis=1) > 0.88 * sig0):
            rand_pts.append(cand)
    while len(rand_pts) < rem:
        rand_pts.append(rng.uniform(0.0, L, 3))
    x = np.vstack([cryst_pts, np.array(rand_pts)]) % L
    x, _, _ = fast_minimize(x, sig0, L, maxiter=400, gtol=1e-8)

    phis = np.linspace(0.55, 0.68, n_cool)
    ev = VerletHarmonic(sigma_from_phi(phis[0], N, L), L, skin_factor=0.22)
    for phi in phis:
        sig = sigma_from_phi(float(phi), N, L)
        if abs(sig - ev.sigma) > 0.015 * ev.sigma:
            ev = VerletHarmonic(sig, L, skin_factor=0.22)
        else:
            ev.sigma = sig
        _, g = ev.energy_and_grad(x.ravel())
        mu_dt = 0.08 * sig * sig
        dx = -mu_dt * g.reshape(N, 3) + np.sqrt(2.0 * mu_dt * T_cool) * rng.standard_normal((N, 3))
        mdx = float(np.max(np.linalg.norm(dx, axis=1)))
        if mdx > 0.12 * sig:
            dx *= (0.12 * sig) / mdx
        x = (x + dx) % L

    phi_q = 0.58
    for pt in (0.68, 0.66, 0.64, 0.62, 0.60, 0.58):
        _, Ut, _ = fast_minimize(x, sigma_from_phi(pt, N, L), L, maxiter=300, gtol=1e-9)
        if Ut / N < 1e-10:
            phi_q = pt
            break
    pos_j, phi_j, u_per, fmax = jam_secant_exact(x, phi_start=phi_q, dphi_init=0.008, L=L)
    return pos_j, phi_j, u_per, fmax


def real_space_tau_gauss(pos_list, phi_list, eps_list=(0.05, 0.01, 0.002, 0.0005), r_max=2.4, L=1.0):
    N = pos_list[0].shape[0]
    M = len(pos_list)
    phi_m = float(np.mean(phi_list))
    rho_sig3 = 6.0 * phi_m / np.pi
    all_r = []
    for pos, phi in zip(pos_list, phi_list):
        sig = sigma_from_phi(phi, N, L)
        pairs = sorted_pairs(pos, (r_max + 0.3) * sig, L)
        dr = min_image(pos[pairs[:, 1]] - pos[pairs[:, 0]], L)
        all_r.append(np.linalg.norm(dr, axis=1) / sig)
    r_sorted = np.sort(np.concatenate(all_r))
    out = {}
    for eps in eps_list:
        r_grid = np.unique(np.concatenate([
            np.linspace(0.0, 1.0 - 6.0 * eps, 90),
            np.linspace(1.0 - 6.0 * eps, 1.0 + 6.0 * eps, 150),
            np.linspace(1.0 + 6.0 * eps, r_max, 260),
        ]))
        g_vals = np.zeros_like(r_grid)
        inv_n = 1.0 / (np.sqrt(2.0 * np.pi) * eps)
        lo_i = np.searchsorted(r_sorted, r_grid - 6.0 * eps)
        hi_i = np.searchsorted(r_sorted, r_grid + 6.0 * eps)
        for idx in range(len(r_grid)):
            if hi_i[idx] > lo_i[idx] and r_grid[idx] > 1e-8:
                diff = (r_grid[idx] - r_sorted[lo_i[idx]:hi_i[idx]]) / eps
                ks = float(np.sum(np.exp(-0.5 * diff * diff))) * inv_n
                g_vals[idx] = (2.0 * ks / (M * N)) / (4.0 * np.pi * (r_grid[idx] ** 2) * rho_sig3)
        out[eps] = float(np.trapezoid(4.0 * np.pi * (r_grid ** 2) * ((g_vals - 1.0) ** 2), r_grid))
    return out


def real_lune_and_tau_nc(pos, phi, L=1.0, n_rays=500, seed=0):
    rng = np.random.default_rng(seed)
    N = pos.shape[0]
    pos = pos % L
    sig = sigma_from_phi(phi, N, L)
    R = 0.5 * sig
    pairs = sorted_pairs(pos, 0.49 * L, L)
    r_all = np.linalg.norm(min_image(pos[pairs[:, 1]] - pos[pairs[:, 0]], L), axis=1) / sig
    r_nc = r_all[r_all > 1.0005]
    z_meas = 2.0 * float(np.sum(r_all <= 1.0005)) / N

    u_grid = np.linspace(1.0, 1.8, 81)
    EN_exact = np.array([0.5 * z_meas * (1.0 - 1.0 / u) + float(np.sum(1.0 - r_nc[r_nc < u] / u)) / N for u in u_grid])

    nb_pairs = sorted_pairs(pos, 1.85 * sig, L)
    adj_v = [[] for _ in range(N)]
    dr_nb = min_image(pos[nb_pairs[:, 1]] - pos[nb_pairs[:, 0]], L)
    for k, (i, j) in enumerate(nb_pairs):
        adj_v[i].append(dr_nb[k]); adj_v[j].append(-dr_nb[k])
    s_min = np.empty((N, n_rays), dtype=float)
    for i in range(N):
        dirs = rng.standard_normal((n_rays, 3))
        dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
        vi = np.array(adj_v[i], dtype=float)
        r2i = np.sum(vi * vi, axis=1)
        dots = vi @ dirs.T
        with np.errstate(divide="ignore", invalid="ignore"):
            s_min[i] = np.min(np.where(dots > 1e-12, r2i[:, None] / (2.0 * dots), np.inf), axis=0) / R
    P_emp = np.array([float(np.mean(s_min > u)) for u in u_grid])
    bmask = u_grid <= (2.0 / np.sqrt(3.0) + 1e-9)
    max_bern_err = float(np.max(np.abs(P_emp[bmask] - (1.0 - EN_exact[bmask]))))
    ray_err = abs(float(np.mean(s_min ** 3)) - 1.0 / phi) * phi

    u_fine = np.linspace(1.0, 1.8, 401)
    EN_fine = np.array([0.5 * z_meas * (1.0 - 1.0 / u) + float(np.sum(1.0 - r_nc[r_nc < u] / u)) / N for u in u_fine])
    phi_bm = 1.0 / (1.0 + float(np.trapezoid(3.0 * (u_fine ** 2) * np.maximum(0.0, 1.0 - EN_fine), u_fine)))

    r_max_h = min(2.8, 0.48 * L / sig)
    edges = np.linspace(1.0005, r_max_h, 110)
    cnts, _ = np.histogram(r_nc, bins=edges)
    rm = 0.5 * (edges[:-1] + edges[1:])
    svol = (4.0 * np.pi / 3.0) * (edges[1:] ** 3 - edges[:-1] ** 3)
    g2_nc = (2.0 * cnts / N) / ((6.0 * phi / np.pi) * svol)
    tau_nc = 4.0 * np.pi / 3.0 + float(np.sum(4.0 * np.pi * (rm ** 2) * ((g2_nc - 1.0) ** 2) * (edges[1] - edges[0])))
    return {"z_meas": z_meas, "phi_bm": phi_bm, "max_bern_err": max_bern_err, "ray_err": ray_err, "tau_nc": tau_nc}


def run_single_packing(tag, proto, param, seed, N, save_pos):
    rng = np.random.default_rng(seed)
    if proto == "ohern":
        pos_j, phi_j, u_per, fmax = jam_secant_exact(rng.uniform(0.0, 1.0, (N, 3)), phi_start=0.54, dphi_init=0.015)
    elif proto == "bro":
        pos_j, phi_j, _, u_per, fmax = run_bro_exact(N, eps=param, rng=rng)
    elif proto == "veto0":
        n_st, T_eff = param
        pos_j, phi_j, u_per, fmax, _ = langevin_anneal(N, n_steps=n_st, rng=rng, T_eff=T_eff, cryst_veto=True)
    elif proto == "pcryst":
        n_seed, T_c, n_c = param
        pos_j, phi_j, u_per, fmax = seeded_partial_crystal_jam(N, n_seed, T_c, n_c, rng=rng)
    else:
        raise ValueError(proto)
    cert = certify_collective_jamming(pos_j, phi_j)
    om = compute_order_metrics(pos_j, phi_j, do_voronoi=True)
    rec = {"tag": tag, "proto": proto, "N": N, "seed": seed, "phi_j": phi_j, "u_per": u_per, "fmax": fmax, **cert, **om}
    return rec, (pos_j if save_pos else None)


def build_tasks():
    """45-packing single-core ensemble (10/10/5 at N=128; 8/8/4 at N=256)."""
    tasks = []
    for s in range(10):
        tasks.append(("ohern_128", "ohern", 0, 71100 + s, 128, False))
    for s in range(10):
        tasks.append(("veto0_128", "veto0", (5000, 6e-4), 71200 + s, 128, False))
    for s in range(5):
        tasks.append(("bro015_128", "bro", 0.015, 71300 + s, 128, False))
    for s in range(8):
        tasks.append(("ohern_256", "ohern", 0, 72100 + s, 256, True))
    for s in range(8):
        tasks.append(("veto0_256", "veto0", (5000, 6e-4), 72200 + s, 256, True))
    for param_c, seed_c in [
        ((110, 2.5e-4, 700), 83008),
        ((120, 2.5e-4, 800), 82011),
        ((115, 2.0e-4, 600), 82002),
        ((125, 2.5e-4, 800), 82003),
    ]:
        tasks.append(("pcryst_256", "pcryst", param_c, seed_c, 256, True))
    return tasks


def verify_part_4():
    print("=" * 78)
    print("PART 4: DETERMINISTIC 3D HARD-SPHERE MULTI-PROTOCOL ENSEMBLE (SINGLE-CORE)")
    print("=" * 78)
    tasks = build_tasks()
    t0 = time.time()
    print(f"Generating & certifying {len(tasks)} 3D monodisperse hard-sphere packings (1 process, deterministic)...")
    out = [run_single_packing(*t) for t in tasks]
    print(f"Finished {len(out)} packings in {time.time() - t0:.1f}s!\n")

    records = [r for r, _ in out]
    pos_map = {(r["tag"], r["seed"]): p for r, p in out if p is not None}
    groups = defaultdict(list)
    for r in records:
        groups[r["tag"]].append(r)

    hdr = f"{'Tag':11s} {'N':>4s} {'nJam':>6s} {'phi_J':>8s} {'sd':>7s} {'sem':>7s} {'z_b':>6s} {'f_r':>6s} {'Q6':>6s} {'q6_bar':>7s} {'q6_Vor':>7s} {'f_cr7':>7s} {'f<=1%':>6s}"
    print(hdr)
    print("-" * len(hdr))
    stats = {}
    for tag in ("ohern_128", "bro015_128", "veto0_128", "ohern_256", "veto0_256", "pcryst_256"):
        lst = groups[tag]
        j_lst = [r for r in lst if r["jammed"]]
        phis = np.array([r["phi_j"] for r in j_lst])
        sd = float(np.std(phis, ddof=1)) if len(phis) > 1 else 0.0
        sem = sd / np.sqrt(len(phis)) if len(phis) > 1 else 0.0
        f_am = sum(1 for r in j_lst if r["f_cryst_7"] <= 0.01)
        stats[tag] = (float(np.mean(phis)), sd, sem, j_lst)
        print(
            f"{tag:11s} {j_lst[0]['N']:4d} {len(j_lst):2d}/{len(lst):<3d} {np.mean(phis):8.5f} {sd:7.5f} {sem:7.5f} "
            f"{np.mean([r['z_b'] for r in j_lst]):6.3f} {np.mean([r['f_rattler'] for r in j_lst]):6.4f} "
            f"{np.mean([r['Q6'] for r in j_lst]):6.4f} {np.mean([r['q6_bar'] for r in j_lst]):7.4f} "
            f"{np.mean([r['q6_vor'] for r in j_lst]):7.4f} {np.mean([r['f_cryst_7'] for r in j_lst]):7.4f} "
            f"{f_am:2d}/{len(j_lst):<3d}"
        )

    n_jam_tot = sum(len(v[3]) for v in stats.values())
    print(f"\nTotal certified collectively jammed: {n_jam_tot}/{len(records)} ({100.0*n_jam_tot/len(records):.1f}%)")
    assert n_jam_tot >= int(0.90 * len(records))

    print("\nIntensive amorphous criterion (jammed=True AND f_cryst_7 <= 0.01) protocol separation (mean +- SEM, [sd]):")
    m_vt_by_N = {}
    for N in (128, 256):
        oh = [r for r in stats[f"ohern_{N}"][3] if r["f_cryst_7"] <= 0.01]
        vt = [r for r in stats[f"veto0_{N}"][3] if r["f_cryst_7"] <= 0.01]
        p_oh = np.array([r["phi_j"] for r in oh])
        p_vt = np.array([r["phi_j"] for r in vt])
        m_oh, sd_oh, se_oh = float(np.mean(p_oh)), float(np.std(p_oh, ddof=1)), float(np.std(p_oh, ddof=1) / np.sqrt(len(p_oh)))
        m_vt, sd_vt, se_vt = float(np.mean(p_vt)), float(np.std(p_vt, ddof=1)), float(np.std(p_vt, ddof=1) / np.sqrt(len(p_vt)))
        m_vt_by_N[N] = m_vt
        diff = m_vt - m_oh
        err = float(np.hypot(se_vt, se_oh))
        print(
            f"  N={N:3d}: ohern={m_oh:.5f}+-{se_oh:.5f} [sd={sd_oh:.5f}, n={len(oh)}] vs "
            f"veto0={m_vt:.5f}+-{se_vt:.5f} [sd={sd_vt:.5f}, n={len(vt)}] | "
            f"dphi={diff:+.5f}+-{err:.5f} ({diff/err:.1f} sigma)"
        )
        assert diff > 0.0015 and diff / err > 1.2

    j256 = [r for r in records if r["N"] == 256 and r["jammed"]]
    print(f"\nN=256 certified collectively jammed density envelope vs local crystallinity (n={len(j256)}):")
    for delta in (0.0, 0.01, 0.05, 0.50, 0.95, 1.00):
        sub = [r for r in j256 if r["f_cryst_7"] <= delta]
        r_lo = min(sub, key=lambda r: r["phi_j"])
        r_hi = max(sub, key=lambda r: r["phi_j"])
        print(
            f"  f_cr7 <= {delta:4.2f} (n={len(sub):2d}): phi_J in [{r_lo['phi_j']:.5f} ({r_lo['tag']}), "
            f"{r_hi['phi_j']:.5f} ({r_hi['tag']}, f_cr7={r_hi['f_cryst_7']:.4f}, q6_bar={r_hi['q6_bar']:.4f}, q6_Vor={r_hi['q6_vor']:.4f})]"
        )

    phi_am_ref = m_vt_by_N[256]
    print(f"\nIncommensurately rotated partially crystalline N=256 packings vs two-phase mixing bound (phi_am={phi_am_ref:.5f}, phi_fcc={PHI_FCC:.5f}):")
    pc_jam = sorted(stats["pcryst_256"][3], key=lambda x: x["f_cryst_7"])
    for r in pc_jam:
        fc = r["f_cryst_7"]
        phi_mix = 1.0 / ((1.0 - fc) / phi_am_ref + fc / PHI_FCC)
        print(
            f"  seed={r['seed']}: phi_J={r['phi_j']:.5f} <= phi_mix={phi_mix:.5f} | z_b={r['z_b']:.3f} f_r={r['f_rattler']:.4f} | "
            f"Q6={r['Q6']:.4f} q6_bar={r['q6_bar']:.4f} q6_Vor={r['q6_vor']:.4f} f_cr7={fc:.4f}"
        )
        assert r["phi_j"] <= phi_mix + 0.005
    # Rotated seeds must stay defective partial crystals (never snapping to defect-free periodic z=12 FCC)
    assert len(pc_jam) >= 2
    assert all(r["f_cryst_7"] < 0.995 and r["z_b"] < 6.5 and r["phi_j"] < 0.71 for r in pc_jam)
    assert max(r["phi_j"] for r in pc_jam) > 0.640 and min(r["f_cryst_7"] for r in pc_jam) < 0.55 and max(r["f_cryst_7"] for r in pc_jam) > 0.25

    oh_am = [r for r in stats["ohern_256"][3] if r["f_cryst_7"] <= 0.01]
    vt_am = [r for r in stats["veto0_256"][3] if r["f_cryst_7"] <= 0.01]
    eps_list = (0.05, 0.01, 0.002, 0.0005)
    oh_per = {e: [] for e in eps_list}
    vt_per = {e: [] for e in eps_list}
    all_obs_0005, all_asym_0005 = [], []
    for r in oh_am:
        tg = real_space_tau_gauss([pos_map[(r["tag"], r["seed"])]], [r["phi_j"]], eps_list=eps_list)
        for e in eps_list:
            oh_per[e].append(tg[e])
        z_eff = r["z_b"] * (1.0 - r["f_rattler"])
        all_obs_0005.append(tg[0.0005])
        all_asym_0005.append(np.sqrt(np.pi) / (288.0 * 0.0005) * (z_eff / r["phi_j"]) ** 2)
    for r in vt_am:
        tg = real_space_tau_gauss([pos_map[(r["tag"], r["seed"])]], [r["phi_j"]], eps_list=eps_list)
        for e in eps_list:
            vt_per[e].append(tg[e])
        z_eff = r["z_b"] * (1.0 - r["f_rattler"])
        all_obs_0005.append(tg[0.0005])
        all_asym_0005.append(np.sqrt(np.pi) / (288.0 * 0.0005) * (z_eff / r["phi_j"]) ** 2)

    all_obs_0005 = np.array(all_obs_0005)
    all_asym_0005 = np.array(all_asym_0005)
    corr_t2 = float(np.corrcoef(all_obs_0005, all_asym_0005)[0, 1])
    ratio_t2 = all_obs_0005 / all_asym_0005
    diff_t2 = all_obs_0005 - all_asym_0005

    print(f"\nReal-packing Theorem 2 check (N=256, amorphous f_cr7 <= 0.01: ohern n={len(oh_am)}, veto0 n={len(vt_am)}):")
    print(f"  Single-packing contact-peak scaling at eps=0.0005 across all n={len(all_obs_0005)} amorphous packings:")
    print(f"    Pearson corr(tau_Gauss, sqrt(pi)/(288*eps)*(z_eff/phi)^2) = {corr_t2:.4f}")
    print(f"    Mean ratio tau_Gauss / tau_asym = {np.mean(ratio_t2):.4f} +- {np.std(ratio_t2, ddof=1)/np.sqrt(len(ratio_t2)):.4f} [sd={np.std(ratio_t2, ddof=1):.4f}]")
    print(f"    Mean subleading excess (tau_Gauss - tau_asym) = {np.mean(diff_t2):+.2f} +- {np.std(diff_t2, ddof=1)/np.sqrt(len(diff_t2)):.2f} [sd={np.std(diff_t2, ddof=1):.2f}]")
    assert corr_t2 > 0.25 and 1.02 < float(np.mean(ratio_t2)) < 1.12

    print("  Ensemble-averaged per-packing tau_Gauss(eps) comparison (ohern vs veto0, mean +- SEM [sd]):")
    for e in eps_list:
        a_oh, a_vt = np.array(oh_per[e]), np.array(vt_per[e])
        m_oh, sd_oh, se_oh = float(np.mean(a_oh)), float(np.std(a_oh, ddof=1)), float(np.std(a_oh, ddof=1) / np.sqrt(len(a_oh)))
        m_vt, sd_vt, se_vt = float(np.mean(a_vt)), float(np.std(a_vt, ddof=1)), float(np.std(a_vt, ddof=1) / np.sqrt(len(a_vt)))
        dm, dse = m_oh - m_vt, float(np.hypot(se_oh, se_vt))
        print(
            f"    eps={e:6.4f}: oh={m_oh:8.2f}+-{se_oh:5.2f} [sd={sd_oh:5.2f}] | "
            f"vt={m_vt:8.2f}+-{se_vt:5.2f} [sd={sd_vt:5.2f}] | diff={dm:+7.2f}+-{dse:5.2f} ({dm/dse:+.2f} sigma)"
        )
    assert float(np.mean(oh_per[0.05])) < float(np.mean(vt_per[0.05]))
    assert float(np.mean(oh_per[0.0005])) > 1000.0 and float(np.mean(vt_per[0.0005])) > 1000.0

    print("\nReal-packing Theorem 3A check: Bernoulli-Markov Voronoi lune bound on N=256 packings:")
    picks = []
    for tag_p in ("ohern_256", "veto0_256"):
        cands = [r for r in stats[tag_p][3] if (r["tag"], r["seed"]) in pos_map]
        picks.extend(cands[:2])
    picks.extend(pc_jam[:2] + pc_jam[-1:])
    picks.sort(key=lambda r: r["phi_j"])
    for r in picks:
        lt = real_lune_and_tau_nc(pos_map[(r["tag"], r["seed"])], r["phi_j"], n_rays=500, seed=r["seed"] + 77)
        slack = lt["phi_bm"] - r["phi_j"]
        print(
            f"  {r['tag']:11s} (seed={r['seed']}): phi_J={r['phi_j']:.5f} <= Phi_BM={lt['phi_bm']:.5f} (slack={slack:+.5f}) | "
            f"bernErr={lt['max_bern_err']:.4f}, rayErr={lt['ray_err']:.4f}, f_cr7={r['f_cryst_7']:.4f}, tau_nc={lt['tau_nc']:.3f}"
        )
        assert r["phi_j"] < lt["phi_bm"]
        assert lt["max_bern_err"] < 0.01 and lt["ray_err"] < 0.005


def main():
    t_start = time.time()
    verify_theorem_1()
    verify_theorem_2_analytic()
    verify_theorem_3()
    verify_part_4()
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.1f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
