"""
Self-contained verification script for Physics Commons problem PC-002654:
  "Parameter scaling and temporal evolution of kinetic relative entropy
   during magnetic reconnection"

Requirements: Python 3 stdlib + numpy + scipy ONLY; no numba; no network.
Runs cleanly from any working directory (e.g. `cd /tmp && python3 .../verify.py`).

Verification Structure
----------------------
Part 1: Exact 3-way Pythagorean KL decomposition (Theorem 1), Liang et al. (2020)
        Table 1 benchmarks, and 3D Wishart finite-N bias verification.
Part 2: Exact collisionless Vlasov Gaussian-rate identity (Theorem 2) to < 1e-14
        and reduction to Cassak et al. (2023) bi-Maxwellian Eq. (S.27).
Part 3: Exact Global Eq. (6) sign proof (-int(Pi-D/T) - int(q.grad(1/T))) to < 1e-14
        (showing erroneous + sign fails), low/high-beta crossovers, exact Cassak-Shay
        coarse-graining identity (Eq. 8), and k-NN thermal entropy flux J_th test.
Part 4: Independent regeneration & verification of ALL Tables 1-5, 1D and joint 2D
        power-law fits, Eq. (6) PIC global balance, and Eq. (7) PIC control-volume
        budgets directly from the published 20-run production dataset in outputs/*.json.
Part 5: Live pure-NumPy 2D3V exact-Esirkepov EM-PIC verification (no numba, no
        Poisson cleaning): (5a) exact step-for-step reproduction of three full-
        resolution production runs (R0_base, B3_Bg20, C2_asym_B; 128x64, ppc=48,
        mi/me=16) through flux_ts[1] (28-33 steps), matching outputs/*.json U0,
        U1, and dpsi to < 1e-13; (5b) fast 4-case reduced-grid (48x24, mi/me=9,
        ppc=16) pure-NumPy Esirkepov physics trend check (beta, Bg, asymmetry).
"""

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "2")

import sys
import json
import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.spatial import cKDTree
from scipy.special import digamma, erfcx

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import analyze


# =============================================================================
# PART 1: EXACT THREE-WAY PYTHAGOREAN KL DECOMPOSITION (THEOREM 1)
# =============================================================================

def verify_part1_pythagorean():
    print("=" * 78)
    print("PART 1: Exact Three-Way Pythagorean Decomposition (Theorem 1)")
    print("=" * 78)
    # 1a. General non-gyrotropic 3D Gaussian: exact identity s_rel = s_aniso + s_agyro, s_HO = 0
    A = np.array([[2.0, 0.5, 0.0], [0.5, 1.2, 0.3], [0.0, 0.3, 0.7]])
    C = A @ A.T
    b = np.array([1.0, 0.0, 0.0])
    T = np.trace(C) / 3.0
    T_par = float(b @ C @ b)
    T_perp = 0.5 * (np.trace(C) - T_par)
    detC = float(np.linalg.det(C))
    s_gauss = -0.5 * np.log((T ** 3) / detC)
    s_aniso = -0.5 * np.log((T ** 3) / (T_par * T_perp ** 2))
    s_agyro = -0.5 * np.log((T_par * T_perp ** 2) / detC)
    err_3way = abs(s_gauss - (s_aniso + s_agyro))
    assert s_aniso <= 0.0 and s_agyro <= 0.0 and err_3way < 1e-14
    print(f"  [1a] Agyrotropic 3D Gaussian: s_Gauss={s_gauss:.6f} = s_aniso({s_aniso:.6f}) + s_agyro({s_agyro:.6f}), err={err_3way:.2e}")

    # 1b. Two counter-streaming Maxwellian beams (M = u_b / v_th = 2.5)
    M = 2.5
    f1d = lambda x: 0.5 / np.sqrt(2.0 * np.pi) * (np.exp(-0.5 * (x - M) ** 2) + np.exp(-0.5 * (x + M) ** 2))
    h1d, _ = quad(lambda x: -f1d(x) * np.log(max(f1d(x), 1e-300)), -16.0, 16.0, limit=200)
    s_ho_beam = h1d - 0.5 * np.log(2.0 * np.pi * np.e * (1.0 + M ** 2))
    T_b = (3.0 + M ** 2) / 3.0
    s_aniso_beam = -0.5 * np.log((T_b ** 3) / (1.0 + M ** 2))
    s_rel_beam = s_aniso_beam + s_ho_beam
    h_tot_beam = h1d + np.log(2.0 * np.pi * np.e)
    h_M_beam = 1.5 * np.log(2.0 * np.pi * np.e * T_b)
    err_beam = abs((h_tot_beam - h_M_beam) - s_rel_beam)
    assert s_ho_beam < 0.0 and err_beam < 1e-13
    print(f"  [1b] 2-Beam (M=2.5): s_rel={s_rel_beam:.6f} = s_aniso({s_aniso_beam:.6f}) + s_HO({s_ho_beam:.6f}), err={err_beam:.2e}")

    # 1c. Two-temperature isotropic asymmetric mixture -> s_Gauss = 0, pure s_HO
    eta1, T1, T2 = 0.75, 1.0, 6.0
    eta2 = 1.0 - eta1
    T_mix = eta1 * T1 + eta2 * T2
    def f_r(v):
        f = (eta1 * (2 * np.pi * T1) ** (-1.5) * np.exp(-0.5 * v ** 2 / T1)
             + eta2 * (2 * np.pi * T2) ** (-1.5) * np.exp(-0.5 * v ** 2 / T2))
        return -4.0 * np.pi * v ** 2 * f * np.log(max(f, 1e-300))
    h_mix, _ = quad(f_r, 0.0, 35.0, limit=200)
    s_rel_mix = h_mix - 1.5 * np.log(2.0 * np.pi * np.e * T_mix)
    jensen_bound = 1.5 * np.log(T_mix / (T1 ** eta1 * T2 ** eta2))
    assert s_rel_mix < -0.25 and abs(s_rel_mix) < jensen_bound
    print(f"  [1c] 2-Temp Iso Mix: s_rel=s_HO={s_rel_mix:.6f} (s_Gauss=0; fine-grained thermal-mix bound={jensen_bound:.6f})")

    # 1d. Liang et al. (JPP 2020) Table 1 benchmarks
    def egedal_decomp(b_rat, Phi):
        sqP = np.sqrt(Phi)
        om = max(1.0 - b_rat, 1e-12)
        sqPb = np.sqrt(Phi / om)
        nr = 2.0 * b_rat * np.sqrt(Phi / np.pi) + erfcx(sqP) - (om ** 1.5) * erfcx(sqPb)
        G = (2.0 * b_rat * np.sqrt(Phi / np.pi) + (1.0 - 2.0 * Phi / 3.0) * erfcx(sqP)
             - np.sqrt(om) * (om - 2.0 * Phi / 3.0) * erfcx(sqPb))
        Tpar = (erfcx(sqP) + 2.0 * b_rat * (2.0 - b_rat + 2.0 * Phi / 3.0) * np.sqrt(Phi / np.pi)
                - (om ** 2.5) * erfcx(sqPb)) / nr
        Tperp = (erfcx(sqP) + b_rat * (3.0 * b_rat - 1.0) * np.sqrt(Phi / np.pi)
                 + (om ** 1.5) * (Phi * b_rat / om - (1.5 * b_rat + 1.0)) * erfcx(sqPb)) / nr
        Teff = (2.0 * Tperp + Tpar) / 3.0
        mbar = 1.0 - G / nr + np.log(Teff / (nr ** (2.0 / 3.0)))
        s_rel = -1.5 * mbar
        s_an = -0.5 * np.log((Teff ** 3) / (Tpar * Tperp ** 2))
        return mbar, s_rel, s_an, s_rel - s_an, Tpar / Tperp

    mbar_eg, _, _, _, _ = egedal_decomp(0.57, 0.88)
    assert abs(mbar_eg - 0.151) < 0.005
    m_e_l = 1.0 / 25.0
    n1b, u1b, T1b, n2b, u2b, T2b = 0.0457, 2.455, 0.0350, 0.114, -1.80, 0.0534
    nb = n1b + n2b
    Tb_l = (m_e_l * n1b * n2b / (3.0 * nb ** 2)) * (u1b - u2b) ** 2 + (n1b * T1b + n2b * T2b) / nb
    mbar_beam_l = np.log((Tb_l / nb ** (2 / 3)) / ((T1b / n1b ** (2 / 3)) ** (n1b / nb) * (T2b / n2b ** (2 / 3)) ** (n2b / nb)))
    assert abs(Tb_l - 0.0974) < 0.001 and abs(mbar_beam_l - 0.323) < 0.003
    Tperp_l, Tpar_l = 0.197, 0.425
    mbar_bim_l = np.log(((2 * Tperp_l + Tpar_l) / 3.0) / (Tperp_l ** (2 / 3) * Tpar_l ** (1 / 3)))
    assert abs(mbar_bim_l - 0.0700) < 0.001
    print(f"  [1d] Liang et al. (JPP 2020) Table 1: Egedal={mbar_eg:.4f} (pub 0.151), Beam={mbar_beam_l:.4f} (pub 0.323), Bi-M={mbar_bim_l:.4f} (pub 0.0700)")

    # 1e. Exact 3D Wishart finite-N bias verification for s_aniso and s_agyro
    rng = np.random.default_rng(2654)
    N_w = 512
    sans, sags = [], []
    for _ in range(300):
        v = rng.standard_normal((N_w, 3))
        dv = v - v.mean(axis=0)
        Cw = (dv.T @ dv) / N_w
        ev = np.linalg.eigvalsh(Cw)
        tr = np.sum(ev) / 3.0
        sg = -0.5 * np.log((tr ** 3) / (ev[0] * ev[1] * ev[2]))
        cp = Cw[0, 0]; cperp = 0.5 * (3.0 * tr - cp)
        sa = -0.5 * np.log((tr ** 3) / (cp * cperp ** 2))
        sans.append(sa); sags.append(sg - sa)
    mean_an = float(np.mean(sans)); mean_ag = float(np.mean(sags))
    th_an = -0.5 / (N_w - 1); th_ag = -2.0 / (N_w - 1)
    assert abs(mean_an - th_an) < 2.5e-4 and abs(mean_ag - th_ag) < 4e-4
    print(f"  [1e] Wishart finite-N bias (N={N_w}): s_aniso={mean_an:+.5f} (theory {th_an:+.5f}), s_agyro={mean_ag:+.5f} (theory {th_ag:+.5f})")


# =============================================================================
# PART 2: EXACT COLLISIONLESS VLASOV GAUSSIAN-RATE IDENTITY (THEOREM 2)
# =============================================================================

def verify_part2_vlasov_identity():
    print("\n" + "=" * 78)
    print("PART 2: Exact Collisionless Vlasov Gaussian-Rate Identity (Theorem 2)")
    print("  n_s dE_{s,Gauss}/dt = -Pi-D_s + div(q_s) - (P_s/2) Tr[P_s^{-1} (div Q_s)]")
    print("=" * 78)
    def gmm_moments(x):
        comps = [
            (0.65 + 0.15 * np.sin(x),
             np.array([0.4 + 0.3 * np.cos(x), 0.2 * np.sin(2 * x), -0.5 + 0.2 * np.cos(x)]),
             np.array([[1.4 + 0.3 * np.cos(x), 0.25 * np.sin(x), -0.15],
                       [0.25 * np.sin(x), 0.8 + 0.1 * np.sin(x), 0.2 * np.cos(x)],
                       [-0.15, 0.2 * np.cos(x), 1.1]])),
            (0.35 + 0.10 * np.cos(1.3 * x),
             np.array([-0.6 + 0.2 * np.sin(x), -0.3 * np.cos(x), 0.7 + 0.15 * np.sin(x)]),
             np.array([[0.7, -0.1 * np.cos(x), 0.2 * np.sin(x)],
                       [-0.1 * np.cos(x), 1.3 + 0.2 * np.cos(x), -0.15],
                       [0.2 * np.sin(x), -0.15, 0.6 + 0.1 * np.sin(x)]])),
        ]
        n = 0.0; M1 = np.zeros(3); M2 = np.zeros((3, 3)); M3 = np.zeros((3, 3, 3))
        for wk, mk, Sk in comps:
            n += wk; M1 += wk * mk; M2 += wk * (Sk + np.outer(mk, mk))
            for i in range(3):
                for j in range(3):
                    for k in range(3):
                        M3[i, j, k] += wk * (mk[i]*mk[j]*mk[k] + mk[i]*Sk[j, k] + mk[j]*Sk[i, k] + mk[k]*Sk[i, j])
        u = M1 / n
        P = M2 - n * np.outer(u, u)
        Q = np.zeros((3, 3, 3))
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    Q[i, j, k] = M3[i, j, k] - u[i]*P[j, k] - u[j]*P[i, k] - u[k]*P[i, j] - n*u[i]*u[j]*u[k]
        return n, u, P, Q

    x0 = 0.73; h = 1e-6; B = np.array([0.6, -0.4, 0.9])
    n0, u0, P0, Q0 = gmm_moments(x0)
    _, up, _, Qp = gmm_moments(x0 + h)
    _, um, _, Qm = gmm_moments(x0 - h)
    du_dx = (up - um) / (2 * h)
    dQ_dx = (Qp - Qm) / (2 * h)

    grad_u = np.zeros((3, 3)); grad_u[0, :] = du_dx
    div_u = du_dx[0]; div_Q = dQ_dx[0, :, :]
    P_grad_u = P0 @ grad_u
    eps = np.zeros((3, 3, 3))
    eps[0, 1, 2] = eps[1, 2, 0] = eps[2, 0, 1] = 1.0
    eps[0, 2, 1] = eps[2, 1, 0] = eps[1, 0, 2] = -1.0
    PxB = np.einsum("jkl,ik,l->ij", eps, P0, B)
    dP_dt = -P0 * div_u - P_grad_u - P_grad_u.T - div_Q + PxB + PxB.T

    P_s = np.trace(P0) / 3.0
    dP_s_dt = np.trace(dP_dt) / 3.0
    P_inv = np.linalg.inv(P0)
    lhs = P_s * (-1.5 * dP_s_dt / P_s + 0.5 * np.trace(P_inv @ dP_dt))

    Pi = P0 - P_s * np.eye(3)
    D = 0.5 * (grad_u + grad_u.T) - (div_u / 3.0) * np.eye(3)
    Pi_D = -np.sum(Pi * D)
    div_q = 0.5 * np.trace(div_Q)
    rhs = -Pi_D + div_q - 0.5 * P_s * np.trace(P_inv @ div_Q)
    err = abs(lhs - rhs)
    assert err < 1e-14
    print(f"  [2a] General non-gyrotropic GMM: LHS={lhs:+.15e}, RHS={rhs:+.15e}, |err|={err:.2e}")

    # 2b. Reduction to Cassak et al. (2023) Eq. (S.27) for gyrotropic bi-Maxwellian (Q=0)
    T_perp, T_par, n_bm = 0.8, 2.3, 1.4
    P_bm = n_bm * np.diag([T_perp, T_perp, T_par])
    gu_bm = np.diag([-0.35, -0.25, 0.42])
    div_u_bm = np.trace(gu_bm)
    Pi_bm = P_bm - (np.trace(P_bm) / 3.0) * np.eye(3)
    D_bm = gu_bm - (div_u_bm / 3.0) * np.eye(3)
    dE_thm2 = (-(-np.sum(Pi_bm * D_bm))) / n_bm
    dE_cassak = (1.0 / 3.0) * (T_par - T_perp) * (-(gu_bm[0, 0] + gu_bm[1, 1]) + 2.0 * gu_bm[2, 2])
    err_bm = abs(dE_thm2 - dE_cassak)
    assert err_bm < 1e-14
    print(f"  [2b] Bi-Maxwellian Cassak (2023) Eq. (S.27) match: dE={dE_thm2:+.12f}, |err|={err_bm:.2e}")


# =============================================================================
# PART 3: EXACT EQ. (6) SIGN PROOF, ASYMMETRIC MIXING & COARSE-GRAINING (THM 3)
# =============================================================================

def verify_part3_eq6_and_mixing():
    print("\n" + "=" * 78)
    print("PART 3: Exact Eq. (6) Sign Proof, Beta Crossovers & Coarse-Grained Mixing (Thm 3)")
    print("=" * 78)
    # 3a. Exact Eq. (6) sign verification on smooth 2D periodic-x / no-flux-y domain
    Lx, Ly = 2.0 * np.pi, np.pi
    nx, ny = 64, 65
    dx, dy = Lx / nx, Ly / (ny - 1)
    x = np.arange(nx) * dx
    y = np.linspace(0.0, Ly, ny)
    X, Y = np.meshgrid(x, y, indexing="ij")
    T = 1.5 + 0.4 * np.cos(X) * np.cos(Y) + 0.25 * np.cos(2.0 * Y)
    dTdx = -0.4 * np.sin(X) * np.cos(Y)
    dTdy = -0.4 * np.cos(X) * np.sin(Y) - 0.5 * np.sin(2.0 * Y)
    kappa = 0.7 + 0.2 * np.sin(X) * np.cos(Y)
    qx = -kappa * dTdx + 0.3 * np.cos(2.0 * X) * np.cos(Y)
    qy = -kappa * dTdy + 0.2 * np.sin(X) * np.sin(Y)  # vanishes identically at y=0, pi
    assert np.max(np.abs(qy[:, 0])) < 1e-15 and np.max(np.abs(qy[:, -1])) < 1e-15
    dkdx = 0.2 * np.cos(X) * np.cos(Y)
    dkdy = -0.2 * np.sin(X) * np.sin(Y)
    d2Tdx2 = -0.4 * np.cos(X) * np.cos(Y)
    d2Tdy2 = -0.4 * np.cos(X) * np.cos(Y) - 1.0 * np.cos(2.0 * Y)
    div_q = (-(dkdx * dTdx + kappa * d2Tdx2) - 0.6 * np.sin(2.0 * X) * np.cos(Y)
             - (dkdy * dTdy + kappa * d2Tdy2) + 0.2 * np.sin(X) * np.cos(Y))
    PiD = 0.5 + 0.2 * np.sin(X) * np.cos(Y) + 0.1 * np.cos(2.0 * Y)

    wy = np.ones(ny); wy[0] = 0.5; wy[-1] = 0.5; wy *= dy
    int2d = lambda f: float(np.sum(f * wy[None, :]) * dx)
    lhs = -int2d((PiD - div_q) / T)
    term_PiD = -int2d(PiD / T)
    term_q = int2d(qx * (-dTdx / T ** 2) + qy * (-dTdy / T ** 2))
    rhs_correct = term_PiD - term_q
    rhs_wrong = term_PiD + term_q
    err_ok = abs(lhs - rhs_correct)
    err_bad = abs(lhs - rhs_wrong)
    assert err_ok < 1e-14 and term_q > 1.0 and err_bad > 2.0
    print(f"  [3a] Eq. (6) Exact Sign Test:")
    print(f"       -int((Pi-D - div q)/T)          = {lhs:+.15e}")
    print(f"       -int(Pi-D/T) - int(q.grad(1/T)) = {rhs_correct:+.15e}  (|err|={err_ok:.2e}, PASS)")
    print(f"       -int(Pi-D/T) + int(q.grad(1/T)) = {rhs_wrong:+.15e}  (|err|={err_bad:.3f}, REJECTED)")

    # 3b. Asymptotic beta scaling crossover of symmetric counter-streaming two-beam model
    c_b = 0.7
    betas_lo = np.array([0.02, 0.05, 0.10])
    betas_hi = np.array([5.0, 10.0, 20.0])
    def two_beam_s_rel(beta):
        M = np.sqrt(2.0) * c_b / np.sqrt(beta)
        f1d = lambda z: 0.5 / np.sqrt(2 * np.pi) * (np.exp(-0.5 * (z - M) ** 2) + np.exp(-0.5 * (z + M) ** 2))
        lim = max(12.0, M + 8.0)
        h1d, _ = quad(lambda z: -f1d(z) * np.log(max(f1d(z), 1e-300)), -lim, lim, limit=250)
        T_eff = (3.0 + M ** 2) / 3.0
        return (h1d + np.log(2 * np.pi * np.e)) - 1.5 * np.log(2 * np.pi * np.e * T_eff)

    s_hi = [abs(two_beam_s_rel(b)) for b in betas_hi]
    p_hi = float(np.polyfit(np.log(betas_hi), np.log(s_hi), 1)[0])
    s_lo = [abs(two_beam_s_rel(b)) for b in betas_lo]
    asymp_lo = [1.5 * np.log((2.0 * c_b ** 2 / (3.0 * b)) + 1.0) - np.log(2.0) for b in betas_lo]
    rel_err_lo = max(abs(a - b) / a for a, b in zip(s_lo, asymp_lo))
    assert abs(p_hi - (-2.0)) < 0.12 and rel_err_lo < 0.03
    print(f"  [3b] Beta crossover: high-beta slope={p_hi:.3f} (exact -2.0), low-beta log max err={100*rel_err_lo:.2f}%")

    # 3c. Exact Cassak-Shay fine-grained vs coarse-grained mixing identities (Eqs. 7-8)
    print("  [3c] Exact Asymmetric Mixing & Coarse-Graining Identities (beta_i1=2.0, beta_e1=0.3):")
    for label, B2, n2 in [("C0_sym", 1.0, 1.0), ("C3_asym_mp", 1.6, 0.35),
                          ("C2_asym_B", 1.6, 1.0), ("C1_asym_n", 1.0, 0.35)]:
        th = analyze.theoretical_asym_mixing(2.0, 0.3, B2, n2)
        err_dkl = abs(th["mix_n"] - th["dkl_eta_phi"])
        err_cg = abs((th["mix_T"] - th["js_vel"]) - th["kl_cg_iso"])
        assert err_dkl < 1e-15 and err_cg < 1e-13
        print(f"       {label:10s}: fineMix={th['mix_total_fine']:+.4f} (mix_T={th['mix_T']:.4f}, mix_n=D_KL(eta||phi)={th['mix_n']:.4f}, err={err_dkl:.1e}) | "
              f"JS_vel={th['js_vel']:.4f} => cg_iso_KL={th['kl_cg_iso']:.4f} (err={err_cg:.1e})")

    # 3d. Verify whitened k-NN thermal entropy flux estimator J_th = -k_B int v' f ln f d^3v
    rng = np.random.default_rng(123)
    w1, w2 = 0.7, 0.3
    m1 = np.array([0.6, 0.0, 0.0]); m2 = np.array([-1.4, 0.0, 0.0])
    S1 = np.diag([1.0, 0.8, 0.8]); S2 = np.diag([2.5, 1.8, 1.8])
    Ntot = 80000
    v = np.vstack([rng.multivariate_normal(m1, S1, int(Ntot * w1)),
                   rng.multivariate_normal(m2, S2, Ntot - int(Ntot * w1))])
    rng.shuffle(v)
    vp = v - v.mean(axis=0)
    d1 = v - m1; d2 = v - m2
    p1 = (2 * np.pi) ** (-1.5) * np.linalg.det(S1) ** (-0.5) * np.exp(-0.5 * np.sum((d1 @ np.linalg.inv(S1)) * d1, axis=1))
    p2 = (2 * np.pi) ** (-1.5) * np.linalg.det(S2) ** (-0.5) * np.exp(-0.5 * np.sum((d2 @ np.linalg.inv(S2)) * d2, axis=1))
    J_true = float(-np.mean(vp[:, 0] * np.log(w1 * p1 + w2 * p2)))
    ests = []
    for blk in range(25):
        sub = vp[blk * 2000:(blk + 1) * 2000]
        sub = sub - sub.mean(axis=0)
        Csub = (sub.T @ sub) / len(sub)
        ev, ec = np.linalg.eigh(Csub)
        vw = sub @ (ec @ np.diag(1.0 / np.sqrt(ev)) @ ec.T)
        dist, _ = cKDTree(vw).query(vw, k=5)
        ests.append(3.0 * float(np.mean(sub[:, 0] * np.log(np.maximum(dist[:, 4], 1e-15)))))
    J_knn = float(np.mean(ests))
    rel_err_j = abs(J_knn - J_true) / abs(J_true)
    assert rel_err_j < 0.03
    print(f"  [3d] k-NN thermal entropy flux estimator J_th,x: exact={J_true:+.4f}, kNN={J_knn:+.4f} (rel err={100*rel_err_j:.2f}%, PASS)")


# =============================================================================
# PART 4: INDEPENDENT REGENERATION OF TABLES 1-5 & BUDGETS FROM PRODUCTION DATA
# =============================================================================

def verify_part4_production_outputs():
    print("\n" + "=" * 78)
    print("PART 4: Production 20-Run Dataset Verification (Tables 1-5, Fits, Eqs. 6 & 7)")
    print("=" * 78)
    outdir = os.path.join(SCRIPT_DIR, "outputs")
    runs = analyze.load_all_runs(outdir)
    assert len(runs) == 20, f"Expected 20 production runs in {outdir}, found {len(runs)}"

    # Check conservation invariants on all 20 runs
    max_dU = max(abs(r["summary"]["dU_pct"]) for r in runs.values())
    max_divB = max(r["summary"]["max_divB"] for r in runs.values())
    max_gauss = max(r["summary"]["max_gauss"] for r in runs.values())
    assert max_dU < 1.5 and max_divB < 1e-11 and max_gauss < 1e-11
    print(f"  [4a] All 20 runs loaded from {os.path.basename(outdir)}/: "
          f"max|dU|={max_dU:.2f}%, max|divB|={max_divB:.1e}, max|Gauss|={max_gauss:.1e} (PASS)")

    res = analyze.analyze_all(outdir, verbose=False)

    # Verify Table 1 & joint 2D power-law fits (including cross-species coupling!)
    t1 = {r["name"]: r for r in res["table1"]}
    assert abs(t1["A1_lowbeta"]["e_EDR"] - (-0.162)) < 0.002
    assert abs(t1["A1_lowbeta"]["i_EDR"] - (-0.323)) < 0.002
    assert abs(t1["R0_base"]["e_EDR"] - (-0.074)) < 0.002
    assert abs(t1["R0_base"]["i_EDR"] - (-0.134)) < 0.002
    assert abs(t1["A7_lowBe"]["e_EDR"] - (-0.182)) < 0.002
    assert abs(t1["A4_highBe"]["i_EDR"] - (-0.075)) < 0.002
    f_i_edr = res["fits"]["i_EDR"]["joint_2d"]
    f_e_edr = res["fits"]["e_EDR"]["joint_2d"]
    assert f_i_edr["R2"] > 0.97 and f_i_edr["p_i"] < -0.55 and f_i_edr["p_e"] < -0.10
    assert f_e_edr["R2"] > 0.95 and f_e_edr["p_e"] < -0.75 and f_e_edr["p_i"] < -0.20
    print(f"  [4b] Table 1 & Joint 2D beta fits verified:")
    print(f"       i_EDR ~ bi^({f_i_edr['p_i']:+.3f}+-{f_i_edr['se_i']:.3f}) * be^({f_i_edr['p_e']:+.3f}+-{f_i_edr['se_e']:.3f}) [R2={f_i_edr['R2']:.3f}]")
    print(f"       e_EDR ~ bi^({f_e_edr['p_i']:+.3f}+-{f_e_edr['se_i']:.3f}) * be^({f_e_edr['p_e']:+.3f}+-{f_e_edr['se_e']:.3f}) [R2={f_e_edr['R2']:.3f}]")
    print(f"       Cross-species check (fixed bi=0.50, A7->R0->A4): i_EDR={t1['A7_lowBe']['i_EDR']:+.3f}->{t1['R0_base']['i_EDR']:+.3f}->{t1['A4_highBe']['i_EDR']:+.3f}")

    # Verify Table 2 (guide field non-monotonic ion exhaust + electron regime switch)
    t2 = {r["name"]: r for r in res["table2"]}
    i_exh_bg = [abs(t2[k]["i_Exh"]) for k in ["R0_base", "B1_Bg05", "B2_Bg10", "B2b_Bg15", "B3_Bg20"]]
    assert i_exh_bg[2] > i_exh_bg[0] and i_exh_bg[4] < i_exh_bg[0]  # non-monotonic peak at Bg=1.0, lower at Bg=2.0
    assert t2["R0_base"]["e_EDR_pct"][0] < 15.0 and t2["B3_Bg20"]["e_EDR_pct"][0] > 65.0
    assert abs(t2["B3_Bg20"]["e_Exh"]) / abs(t2["R0_base"]["e_Exh"]) > 3.0
    print(f"  [4c] Table 2 (Series B) verified: i_Exh |s|={[round(x,3) for x in i_exh_bg]} (non-monotonic peak at Bg=1.0), "
          f"e_EDR aniso {t2['R0_base']['e_EDR_pct'][0]:.1f}%->{t2['B3_Bg20']['e_EDR_pct'][0]:.1f}%, "
          f"e_Exh boost {abs(t2['B3_Bg20']['e_Exh'])/abs(t2['R0_base']['e_Exh']):.2f}x")

    # Verify Table 3 & direct Eq. (7) control-volume budgets
    t3 = {r["name"]: r for r in res["table3"]}
    assert abs(t3["C0_sym"]["i_Exh"]) < abs(t3["C3_asym_mp"]["i_Exh"]) < abs(t3["C2_asym_B"]["i_Exh"]) < abs(t3["C1_asym_n"]["i_Exh"])
    for k in ["C2_asym_B", "C3_asym_mp", "C4_asym_mp_Bg"]:
        q7 = t3[k]["eq7_i"]
        assert q7["valid_outflow"]
        # Exact algebraic closure of control-volume identity
        closure_err = abs(q7["neg_srel_out"] - (q7["dsM_meas"] + q7["dSigma_flux"] + q7["dSigma_unsteady"] - q7["dSigma_cg"]))
        assert closure_err < 1e-12
    print(f"  [4d] Table 3 & Eq. (7) CV budgets verified: antiparallel |s_i,Exh|={abs(t3['C0_sym']['i_Exh']):.3f}<"
          f"{abs(t3['C3_asym_mp']['i_Exh']):.3f}<{abs(t3['C2_asym_B']['i_Exh']):.3f}<{abs(t3['C1_asym_n']['i_Exh']):.3f};")
    print(f"       Direct Delta_Sigma_flux(i): C2={t3['C2_asym_B']['eq7_i']['dSigma_flux']:+.3f}, "
          f"C3={t3['C3_asym_mp']['eq7_i']['dSigma_flux']:+.3f}, C4(Bg=1)={t3['C4_asym_mp_Bg']['eq7_i']['dSigma_flux']:+.3f} "
          f"(C0/C1 stalled high-beta N_out<0)")

    # Verify Table 4 (temporal stages, including Bg=2 EDR drop from Peak to Developed)
    t4_bg2 = [r for r in res["table4"] if r["name"] == "B3_Bg20"]
    assert abs(t4_bg2[2]["e_EDR"]) > abs(t4_bg2[3]["e_EDR"])  # Peak > Developed in EDR!
    assert abs(t4_bg2[3]["e_Exh"]) > abs(t4_bg2[2]["e_Exh"]) > abs(t4_bg2[1]["e_Exh"]) > abs(t4_bg2[0]["e_Exh"])
    print(f"  [4e] Table 4 (temporal) verified: B3_Bg20 e_EDR Peak={t4_bg2[2]['e_EDR']:+.3f}->Dev={t4_bg2[3]['e_EDR']:+.3f} "
          f"(relaxes in EDR while e_Exh grows {t4_bg2[0]['e_Exh']:+.3f}->{t4_bg2[3]['e_Exh']:+.3f})")

    # Verify Table 5 (Series D convergence) and Eq. (6) PIC global sign verification
    t5 = {r["name"]: r for r in res["table5"]}
    assert abs(t5["D1_ppc96"]["e_EDR"] - t5["R0_base"]["e_EDR"]) < 0.010
    assert abs(t5["D1_ppc96"]["i_EDR"] - t5["R0_base"]["i_EDR"]) < 0.010
    assert abs(t5["D2_hires"]["i_Exh"] - t5["R0_base"]["i_Exh"]) < 0.005
    assert abs(t5["D3_mr25"]["i_EDR"] - t5["R0_base"]["i_EDR"]) < 0.010
    max_ibp = max(v["i"]["max_ibp_err"] for v in res["eq6_all"].values())
    assert max_ibp < 1e-14
    for k in ["A1_lowbeta", "A5_lowBi", "C1_asym_n", "C2_asym_B", "R0_base", "D1_ppc96"]:
        qi = res["eq6_all"][k]["i"]
        assert qi["corr_correct"] > 0.90 and qi["corr_correct"] > qi["corr_wrong"] + 0.10
    print(f"  [4f] Table 5 & Eq. (6) PIC sign verified (max discrete IBP err={max_ibp:.1e}):")
    print(f"       C2_asym_B r_ok={res['eq6_all']['C2_asym_B']['i']['corr_correct']:+.3f} vs r_wrong={res['eq6_all']['C2_asym_B']['i']['corr_wrong']:+.3f}; "
          f"C1_asym_n r_ok={res['eq6_all']['C1_asym_n']['i']['corr_correct']:+.3f} vs r_wrong={res['eq6_all']['C1_asym_n']['i']['corr_wrong']:+.3f}; "
          f"A5_lowBi r_ok={res['eq6_all']['A5_lowBi']['i']['corr_correct']:+.3f} vs r_wrong={res['eq6_all']['A5_lowBi']['i']['corr_wrong']:+.3f}")


# =============================================================================
# PART 5: PURE-NUMPY EXACT-ESIRKEPOV 2D3V EM-PIC VERIFICATION (NO NUMBA)
# =============================================================================

_KNN_BIAS_CACHE = {}


def _knn_bias_3d(N, k=4):
    key = (int(round(math.log2(max(N, 64)) * 4)), k)
    if key not in _KNN_BIAS_CACHE:
        n_ref = int(round(2.0 ** (key[0] / 4.0)))
        rng = np.random.default_rng(20262654 + key[0])
        h_norm = 1.5 * math.log(2.0 * math.pi * math.e)
        n_rep = 8 if n_ref <= 1500 else 4
        bs = []
        for _ in range(n_rep):
            pts = rng.standard_normal((n_ref, 3))
            pts -= pts.mean(axis=0)
            C = (pts.T @ pts) / n_ref
            ev, ec = np.linalg.eigh(C)
            pw = pts @ (ec @ np.diag(1.0 / np.sqrt(np.maximum(ev, 1e-30))) @ ec.T)
            d, _ = cKDTree(pw).query(pw, k=k + 1)
            r = np.maximum(d[:, k], 1e-15)
            bs.append(digamma(n_ref) - digamma(k) + math.log(4.0 * math.pi / 3.0) + 3.0 * np.mean(np.log(r)) - h_norm)
        _KNN_BIAS_CACHE[key] = float(np.mean(bs))
    return _KNN_BIAS_CACHE[key]


def _esirkepov_np_segment(x0, y0, x1, y1, vz_avg, qw, dx, dy, dt, nx, ny, Jx, Jy, Jz):
    """Vectorized pure-NumPy 1st-order Esirkepov current deposition matching pic2d3v.py to 1e-15."""
    if len(x0) == 0:
        return
    inv_dx = 1.0 / dx; inv_dy = 1.0 / dy
    fx0 = x0 * inv_dx; fy0 = y0 * inv_dy
    fx1 = x1 * inv_dx; fy1 = y1 * inv_dy
    i0 = np.floor(fx0).astype(np.int64); i1 = np.floor(fx1).astype(np.int64)
    j0 = np.clip(np.floor(fy0).astype(np.int64), 0, ny - 1)
    j1 = np.clip(np.floor(fy1).astype(np.int64), 0, ny - 1)
    ib = np.minimum(i0, i1); jb = np.minimum(j0, j1)
    wx0 = fx0 - i0; wx1 = fx1 - i1
    wy0 = np.clip(fy0 - j0, 0.0, 1.0); wy1 = np.clip(fy1 - j1, 0.0, 1.0)

    di0 = i0 - ib; di1 = i1 - ib
    dj0 = j0 - jb; dj1 = j1 - jb

    sx0 = [np.where(di0 == 0, 1.0 - wx0, 0.0), np.where(di0 == 0, wx0, 1.0 - wx0), np.where(di0 == 0, 0.0, wx0)]
    sx1 = [np.where(di1 == 0, 1.0 - wx1, 0.0), np.where(di1 == 0, wx1, 1.0 - wx1), np.where(di1 == 0, 0.0, wx1)]
    sy0 = [np.where(dj0 == 0, 1.0 - wy0, 0.0), np.where(dj0 == 0, wy0, 1.0 - wy0), np.where(dj0 == 0, 0.0, wy0)]
    sy1 = [np.where(dj1 == 0, 1.0 - wy1, 0.0), np.where(dj1 == 0, wy1, 1.0 - wy1), np.where(dj1 == 0, 0.0, wy1)]

    dsx0 = sx1[0] - sx0[0]; dsx2 = sx1[2] - sx0[2]
    dsy0 = sy1[0] - sy0[0]; dsy2 = sy1[2] - sy0[2]
    asx = [0.5 * (sx0[a] + sx1[a]) for a in range(3)]
    asy = [0.5 * (sy0[b] + sy1[b]) for b in range(3)]
    ixs = [ib % nx, (ib + 1) % nx, (ib + 2) % nx]
    ny1 = ny + 1
    cx = qw / (dt * dy); cy = qw / (dt * dx); cz = qw / (dx * dy)

    jx_f = Jx.ravel()
    for b in range(3):
        j_idx = jb + b; m = j_idx <= ny; jj = np.where(m, j_idx, 0)
        jx_f += np.bincount(ixs[0] * ny1 + jj, weights=np.where(m, -cx * dsx0 * asy[b], 0.0), minlength=nx * ny1)
        jx_f += np.bincount(ixs[1] * ny1 + jj, weights=np.where(m, +cx * dsx2 * asy[b], 0.0), minlength=nx * ny1)
    Jx[:] = jx_f.reshape((nx, ny1))

    jy_f = Jy.ravel()
    for a in range(3):
        jy_f += np.bincount(ixs[a] * ny + jb, weights=-cy * dsy0 * asx[a], minlength=nx * ny)
        m = (jb + 1) < ny; jj = np.where(m, jb + 1, 0)
        jy_f += np.bincount(ixs[a] * ny + jj, weights=np.where(m, +cy * dsy2 * asx[a], 0.0), minlength=nx * ny)
    Jy[:] = jy_f.reshape((nx, ny))

    jz_f = Jz.ravel()
    for a in range(3):
        for b in range(3):
            j_idx = jb + b; m = j_idx <= ny; jj = np.where(m, j_idx, 0)
            ww = np.where(m, cz * vz_avg * 0.5 * (sx0[a] * sy0[b] + sx1[a] * sy1[b]), 0.0)
            jz_f += np.bincount(ixs[a] * ny1 + jj, weights=ww, minlength=nx * ny1)
    Jz[:] = jz_f.reshape((nx, ny1))


def _smooth_j_np(Jx, Jy, Jz, passes=2):
    for _ in range(passes):
        Jx = 0.25 * np.roll(Jx, 1, axis=0) + 0.5 * Jx + 0.25 * np.roll(Jx, -1, axis=0)
        Jy = 0.25 * np.roll(Jy, 1, axis=0) + 0.5 * Jy + 0.25 * np.roll(Jy, -1, axis=0)
        Jz = 0.25 * np.roll(Jz, 1, axis=0) + 0.5 * Jz + 0.25 * np.roll(Jz, -1, axis=0)
        tx = Jx.copy()
        Jx[:, 1:-1] = 0.25 * tx[:, :-2] + 0.5 * tx[:, 1:-1] + 0.25 * tx[:, 2:]
        Jx[:, 0] = 0.75 * tx[:, 0] + 0.25 * tx[:, 1]; Jx[:, -1] = 0.25 * tx[:, -2] + 0.75 * tx[:, -1]
        tz = Jz.copy()
        Jz[:, 1:-1] = 0.25 * tz[:, :-2] + 0.5 * tz[:, 1:-1] + 0.25 * tz[:, 2:]
        Jz[:, 0] = 0.75 * tz[:, 0] + 0.25 * tz[:, 1]; Jz[:, -1] = 0.25 * tz[:, -2] + 0.75 * tz[:, -1]
        ty = Jy.copy()
        Jy[:, 1:-1] = 0.25 * ty[:, :-2] + 0.5 * ty[:, 1:-1] + 0.25 * ty[:, 2:]
        Jy[:, 0] = 0.5 * ty[:, 0] + 0.25 * ty[:, 1]; Jy[:, -1] = 0.25 * ty[:, -2] + 0.5 * ty[:, -1]
    return Jx, Jy, Jz


def _smooth_rho_np(arr, passes=2):
    out = arr.copy()
    for _ in range(passes):
        out = 0.25 * np.roll(out, 1, axis=0) + 0.5 * out + 0.25 * np.roll(out, -1, axis=0)
        t = out.copy()
        out[:, 1:-1] = 0.25 * t[:, :-2] + 0.5 * t[:, 1:-1] + 0.25 * t[:, 2:]
        out[:, 0] = 0.75 * t[:, 0] + 0.25 * t[:, 1]; out[:, -1] = 0.25 * t[:, -2] + 0.75 * t[:, -1]
    return out


def _dep_node_np(x, y, val, dx, dy, nx, ny):
    fx = x / dx; fy = y / dy
    ix = np.floor(fx).astype(np.int64); iy = np.clip(np.floor(fy).astype(np.int64), 0, ny - 1)
    wx1 = fx - ix; wx0 = 1.0 - wx1; wy1 = fy - iy; wy0 = 1.0 - wy1
    ix0 = ix % nx; ix1 = (ix + 1) % nx; ny1 = ny + 1
    out = np.bincount(ix0 * ny1 + iy, weights=val * wx0 * wy0, minlength=nx * ny1)
    out += np.bincount(ix1 * ny1 + iy, weights=val * wx1 * wy0, minlength=nx * ny1)
    out += np.bincount(ix0 * ny1 + iy + 1, weights=val * wx0 * wy1, minlength=nx * ny1)
    out += np.bincount(ix1 * ny1 + iy + 1, weights=val * wx1 * wy1, minlength=nx * ny1)
    return out.reshape((nx, ny1)) / (dx * dy)


def _eval_macro_np(xp, yp, vx, vy, vz, m, w, Bx, By, Bz, Lx, Ly, mx=8, my=16, k=4):
    dx_m = Lx / mx; dy_m = Ly / my; dV_m = dx_m * dy_m
    nx, ny = Bx.shape; sx = nx // mx; sy = ny // my
    B_mac = np.zeros((mx, my, 3))
    for i in range(mx):
        for j in range(my):
            B_mac[i, j, 0] = np.mean(Bx[i*sx:(i+1)*sx, j*sy:(j+1)*sy])
            B_mac[i, j, 1] = np.mean(By[i*sx:(i+1)*sx, j*sy:(j+1)*sy+1])
            B_mac[i, j, 2] = np.mean(Bz[i*sx:(i+1)*sx, j*sy:(j+1)*sy])
    ix = np.clip((xp / dx_m).astype(np.int64), 0, mx - 1)
    iy = np.clip((yp / dy_m).astype(np.int64), 0, my - 1)
    cid = ix * my + iy
    order = np.argsort(cid)
    bnds = np.searchsorted(cid[order], np.arange(mx * my + 1))
    n_arr = np.zeros((mx, my)); s_rel = np.zeros((mx, my))
    s_an = np.zeros((mx, my)); s_ag = np.zeros((mx, my)); s_ho = np.zeros((mx, my))
    for c_idx in range(mx * my):
        i, j = c_idx // my, c_idx % my
        a, b = bnds[c_idx], bnds[c_idx + 1]
        cnt = b - a; n_arr[i, j] = cnt * w / dV_m
        if cnt >= 40:
            idx = order[a:b]
            v = np.column_stack((vx[idx], vy[idx], vz[idx]))
            dv = v - v.mean(axis=0)
            C = (dv.T @ dv) / cnt
            ev, ec = np.linalg.eigh(C); ev = np.maximum(ev, 1e-30)
            c_tr = float(np.sum(ev) / 3.0)
            sg = -0.5 * math.log((c_tr ** 3) / float(ev[0] * ev[1] * ev[2]))
            Bn = float(np.linalg.norm(B_mac[i, j]))
            if Bn > 1e-10:
                bh = B_mac[i, j] / Bn
                cp = float(bh @ C @ bh); cperp = max(0.5 * (3.0 * c_tr - cp), 1e-30)
                san = -0.5 * math.log((c_tr ** 3) / (cp * cperp * cperp))
                sag = sg - san
            else:
                san, sag = sg, 0.0
            san += 0.5 / (cnt - 1.0); sag += 2.0 / (cnt - 1.0); sg = san + sag
            vw = dv @ (ec @ np.diag(1.0 / np.sqrt(ev)) @ ec.T)
            d, _ = cKDTree(vw).query(vw, k=k + 1)
            r = np.maximum(d[:, k], 1e-15)
            h_est = digamma(cnt) - digamma(k) + math.log(4.0 * math.pi / 3.0) + 3.0 * np.mean(np.log(r))
            sho = (h_est - 1.5 * math.log(2.0 * math.pi * math.e)) - _knn_bias_3d(cnt, k=k)
            s_an[i, j] = san; s_ag[i, j] = sag; s_ho[i, j] = sho; s_rel[i, j] = sg + sho
    return {"n": n_arr, "s_rel": s_rel, "s_aniso": s_an, "s_agyro": s_ag, "s_ho": s_ho}


def run_esirkepov_np(label, beta_i1, beta_e1, Bg=0.0, B2=1.0, n2=1.0,
                     nx=64, ny=32, Lx=12.8, Ly=6.4, w0=0.5, mass_ratio=9.0,
                     c=6.5, ppc_bg=12, dt=0.015, n_steps=None, t_end=13.5,
                     perturb_amp=0.12, seed=42, eval_entropy=True):
    """Pure-NumPy exact-Esirkepov 2D3V EM-PIC solver (ZERO Poisson cleaning)."""
    t0_w = time.time()
    dx = Lx / nx; dy = Ly / ny; yc = 0.5 * Ly
    B1, n1 = 1.0, 1.0
    T_i1 = 0.5 * beta_i1; T_e1 = 0.5 * beta_e1
    P1 = T_i1 + T_e1; P2 = P1 + 0.5 * (B1 ** 2 - B2 ** 2)
    f_i = T_i1 / P1; f_e = 1.0 - f_i
    B_bar = 0.5 * (B1 + B2); dB = 0.5 * (B2 - B1)

    Ex = np.zeros((nx, ny + 1)); Ey = np.zeros((nx, ny)); Ez = np.zeros((nx, ny + 1))
    yh = (np.arange(ny) + 0.5) * dy
    Bx = np.broadcast_to((dB + B_bar * np.tanh((yh - yc) / w0))[None, :], (nx, ny)).copy()
    By = np.zeros((nx, ny + 1)); Bz = np.full((nx, ny), Bg, dtype=np.float64)

    kx = 2.0 * math.pi / Lx; ky = math.pi / Ly; psi0 = perturb_amp * B_bar / kx
    xn = np.arange(nx) * dx; yn = np.arange(ny + 1) * dy
    Az_p = psi0 * np.cos(kx * (xn[:, None] - 0.5 * Lx)) * np.sin(ky * yn[None, :])
    Bx += (Az_p[:, 1:] - Az_p[:, :-1]) / dy
    By -= (np.roll(Az_p, -1, axis=0) - Az_p) / dx

    n_prof = lambda y: 0.5 * (n1 + n2) + 0.5 * (n2 - n1) * np.tanh((y - yc) / w0) + (1.0 - np.tanh((y - yc) / w0) ** 2)
    P_prof = lambda y: 0.5 * (P1 + P2) + 0.5 * (P2 - P1) * np.tanh((y - yc) / w0) + 0.5 * B_bar ** 2 * (1.0 - np.tanh((y - yc) / w0) ** 2)

    yq = np.linspace(0.0, Ly, 4001)
    n_mean = float(np.trapezoid(n_prof(yq), yq) / Ly)
    Np = int(round(ppc_bg * nx * ny * n_mean))
    w = n_mean * Lx * Ly / Np

    rng = np.random.default_rng(seed)
    cdf = np.cumsum(0.5 * (n_prof(yq[:-1]) + n_prof(yq[1:])) * (yq[1] - yq[0]))
    cdf = np.concatenate(([0.0], cdf / cdf[-1]))
    uy = (np.arange(Np) + rng.random(Np)) / Np; rng.shuffle(uy)
    y0 = np.clip(np.interp(uy, cdf, yq), 1e-5 * dy, Ly - 1e-5 * dy)
    x0 = rng.uniform(0.0, Lx, Np)

    nv = n_prof(y0); Pv = P_prof(y0)
    Jz0 = -(B_bar / w0) * (1.0 - np.tanh((y0 - yc) / w0) ** 2)
    mi = 1.0; me = 1.0 / mass_ratio
    xi, yi, xe, ye = x0.copy(), y0.copy(), x0.copy(), y0.copy()
    vti = np.sqrt(f_i * Pv / (nv * mi)); vte = np.sqrt(f_e * Pv / (nv * me))
    vxi = rng.standard_normal(Np) * vti; vyi = rng.standard_normal(Np) * vti
    vzi = rng.standard_normal(Np) * vti + f_i * Jz0 / nv
    vxe = rng.standard_normal(Np) * vte; vye = rng.standard_normal(Np) * vte
    vze = rng.standard_normal(Np) * vte - f_e * Jz0 / nv
    c2 = c * c; ones_w = np.full(Np, w)

    def totU():
        dV = dx * dy
        return (0.5 * dV * (np.sum(Bx ** 2) + np.sum(By[:, 1:-1] ** 2) + np.sum(Bz ** 2))
                + 0.5 / c2 * dV * (np.sum(Ex[:, 1:-1] ** 2) + np.sum(Ey ** 2) + np.sum(Ez[:, 1:-1] ** 2))
                + 0.5 * mi * w * float(np.sum(vxi ** 2 + vyi ** 2 + vzi ** 2))
                + 0.5 * me * w * float(np.sum(vxe ** 2 + vye ** 2 + vze ** 2)))

    def flux_xpt():
        Az = np.zeros((nx, ny + 1)); Az[:, 1:] = np.cumsum(Bx * dy, axis=1)
        sub = Az[:, 2:-2]; an = np.min(sub, axis=1)
        ixX = int(np.argmax(an)); iyX = int(np.argmin(sub[ixX])) + 2
        return float(np.max(an) - np.min(an)), ixX * dx, iyX * dy

    def push_esirkepov(xp, yp, vx, vy, vz, q, m, Jx, Jy, Jz):
        fx = xp / dx; fy = yp / dy
        ix = np.floor(fx).astype(np.int64); iy = np.clip(np.floor(fy).astype(np.int64), 0, ny - 1)
        wx1 = fx - ix; wx0 = 1.0 - wx1; wy1 = fy - iy; wy0 = 1.0 - wy1
        ix0 = ix % nx; ix1 = (ix + 1) % nx
        fxh = fx - 0.5; fyh = fy - 0.5
        ixh = np.floor(fxh).astype(np.int64); iyh = np.floor(fyh).astype(np.int64)
        wxh1 = fxh - ixh; wxh0 = 1.0 - wxh1; wyh1 = fyh - iyh; wyh0 = 1.0 - wyh1
        ixh0 = ixh % nx; ixh1 = (ixh + 1) % nx
        iyh0 = np.clip(iyh, 0, ny - 1); iyh1 = np.clip(iyh + 1, 0, ny - 1)
        ex = wxh0*wy0*Ex[ixh0,iy] + wxh1*wy0*Ex[ixh1,iy] + wxh0*wy1*Ex[ixh0,iy+1] + wxh1*wy1*Ex[ixh1,iy+1]
        ey = wx0*wyh0*Ey[ix0,iyh0] + wx1*wyh0*Ey[ix1,iyh0] + wx0*wyh1*Ey[ix0,iyh1] + wx1*wyh1*Ey[ix1,iyh1]
        ez = wx0*wy0*Ez[ix0,iy] + wx1*wy0*Ez[ix1,iy] + wx0*wy1*Ez[ix0,iy+1] + wx1*wy1*Ez[ix1,iy+1]
        bx = wx0*wyh0*Bx[ix0,iyh0] + wx1*wyh0*Bx[ix1,iyh0] + wx0*wyh1*Bx[ix0,iyh1] + wx1*wyh1*Bx[ix1,iyh1]
        by = wxh0*wy0*By[ixh0,iy] + wxh1*wy0*By[ixh1,iy] + wxh0*wy1*By[ixh0,iy+1] + wxh1*wy1*By[ixh1,iy+1]
        bz = wxh0*wyh0*Bz[ixh0,iyh0] + wxh1*wyh0*Bz[ixh1,iyh0] + wxh0*wyh1*Bz[ixh0,iyh1] + wxh1*wyh1*Bz[ixh1,iyh1]
        a = 0.5 * q * dt / m
        vmx = vx + a * ex; vmy = vy + a * ey; vmz = vz + a * ez
        tx = a * bx; ty = a * by; tz = a * bz
        s = 2.0 / (1.0 + tx * tx + ty * ty + tz * tz)
        sx, sy, sz = s * tx, s * ty, s * tz
        vpx = vmx + vmy * tz - vmz * ty; vpy = vmy + vmz * tx - vmx * tz; vpz = vmz + vmx * ty - vmy * tx
        vx = vmx + vpy * sz - vpz * sy + a * ex
        vy = vmy + vpz * sx - vpx * sz + a * ey
        vz = vmz + vpx * sy - vpy * sx + a * ez
        x1 = xp + vx * dt; y1 = yp + vy * dt
        qw = q * w

        # Split interior vs wall-reflected particles for exact Esirkepov conservation
        m_int = (y1 > 0.0) & (y1 < Ly)
        m_lo = y1 <= 0.0
        m_hi = y1 >= Ly
        _esirkepov_np_segment(xp[m_int], yp[m_int], x1[m_int], y1[m_int], vz[m_int], qw, dx, dy, dt, nx, ny, Jx, Jy, Jz)
        if np.any(m_lo):
            y0s = yp[m_lo]; y1s = y1[m_lo]; x0s = xp[m_lo]; x1s = x1[m_lo]; vzs = vz[m_lo]
            fr = y0s / np.maximum(y0s - y1s, 1e-30)
            xw = x0s + fr * (x1s - x0s); yf = np.minimum(-y1s, Ly - 1e-9 * dy)
            _esirkepov_np_segment(x0s, y0s, xw, np.zeros_like(y0s), vzs * fr, qw, dx, dy, dt, nx, ny, Jx, Jy, Jz)
            _esirkepov_np_segment(xw, np.zeros_like(y0s), x1s, yf, vzs * (1.0 - fr), qw, dx, dy, dt, nx, ny, Jx, Jy, Jz)
            y1[m_lo] = yf; vy[m_lo] = -vy[m_lo]
        if np.any(m_hi):
            y0s = yp[m_hi]; y1s = y1[m_hi]; x0s = xp[m_hi]; x1s = x1[m_hi]; vzs = vz[m_hi]
            fr = (Ly - y0s) / np.maximum(y1s - y0s, 1e-30)
            xw = x0s + fr * (x1s - x0s); yf = np.maximum(2.0 * Ly - y1s, 1e-9 * dy)
            _esirkepov_np_segment(x0s, y0s, xw, np.full_like(y0s, Ly), vzs * fr, qw, dx, dy, dt, nx, ny, Jx, Jy, Jz)
            _esirkepov_np_segment(xw, np.full_like(y0s, Ly), x1s, yf, vzs * (1.0 - fr), qw, dx, dy, dt, nx, ny, Jx, Jy, Jz)
            y1[m_hi] = yf; vy[m_hi] = -vy[m_hi]
        return x1 % Lx, y1, vx, vy, vz

    U0 = totU(); psi0_v, _, _ = flux_xpt()
    steps = int(round(t_end / dt)) if n_steps is None else int(n_steps)
    s0_e = s0_i = 0.0
    if eval_entropy:
        mx_e, my_e = nx // 8, ny // 2
        s0_e = float(np.mean(_eval_macro_np(xe, ye, vxe, vye, vze, me, w, Bx, By, Bz, Lx, Ly, mx=mx_e, my=my_e)["s_rel"]))
        s0_i = float(np.mean(_eval_macro_np(xi, yi, vxi, vyi, vzi, mi, w, Bx, By, Bz, Lx, Ly, mx=mx_e, my=my_e)["s_rel"]))

    # Sample last 3 snapshots (spaced by ~1.0 Omega_ci^-1) for low-noise window averages when eval_entropy=True
    snap_steps = set()
    if eval_entropy:
        ds = max(1, int(round(1.0 / dt)))
        snap_steps = {max(1, steps - 2 * ds), max(1, steps - ds), steps}
    snaps = []

    for st in range(1, steps + 1):
        Bx -= (0.5 * dt / dy) * (Ez[:, 1:] - Ez[:, :-1])
        By[:, 1:-1] += (0.5 * dt / dx) * (np.roll(Ez[:, 1:-1], -1, axis=0) - Ez[:, 1:-1])
        Bz += (0.5 * dt / dy) * (Ex[:, 1:] - Ex[:, :-1]) - (0.5 * dt / dx) * (np.roll(Ey, -1, axis=0) - Ey)
        Jx = np.zeros((nx, ny + 1)); Jy = np.zeros((nx, ny)); Jz = np.zeros((nx, ny + 1))
        xi, yi, vxi, vyi, vzi = push_esirkepov(xi, yi, vxi, vyi, vzi, 1.0, mi, Jx, Jy, Jz)
        xe, ye, vxe, vye, vze = push_esirkepov(xe, ye, vxe, vye, vze, -1.0, me, Jx, Jy, Jz)
        Jx, Jy, Jz = _smooth_j_np(Jx, Jy, Jz, passes=2)
        Bx -= (0.5 * dt / dy) * (Ez[:, 1:] - Ez[:, :-1])
        By[:, 1:-1] += (0.5 * dt / dx) * (np.roll(Ez[:, 1:-1], -1, axis=0) - Ez[:, 1:-1])
        Bz += (0.5 * dt / dy) * (Ex[:, 1:] - Ex[:, :-1]) - (0.5 * dt / dx) * (np.roll(Ey, -1, axis=0) - Ey)
        Ex[:, 1:-1] += c2 * dt * ((Bz[:, 1:] - Bz[:, :-1]) / dy - Jx[:, 1:-1])
        Ey += c2 * dt * (-(Bz - np.roll(Bz, 1, axis=0)) / dx - Jy)
        Ez[:, 1:-1] += c2 * dt * ((By[:, 1:-1] - np.roll(By[:, 1:-1], 1, axis=0)) / dx - (Bx[:, 1:] - Bx[:, :-1]) / dy - Jz[:, 1:-1])
        if st in snap_steps:
            _, xXs, yXs = flux_xpt()
            me_s = _eval_macro_np(xe, ye, vxe, vye, vze, me, w, Bx, By, Bz, Lx, Ly, mx=mx_e, my=my_e)
            mi_s = _eval_macro_np(xi, yi, vxi, vyi, vzi, mi, w, Bx, By, Bz, Lx, Ly, mx=mx_e, my=my_e)
            snaps.append((xXs, yXs, me_s, mi_s))

    U1 = totU(); psi1, xX, yX = flux_xpt()
    divB = float(np.max(np.abs((np.roll(Bx, -1, axis=0) - Bx) / dx + (By[:, 1:] - By[:, :-1]) / dy)))
    rho = _smooth_rho_np(_dep_node_np(xi, yi, ones_w, dx, dy, nx, ny) - _dep_node_np(xe, ye, ones_w, dx, dy, nx, ny), passes=2)
    divE = (Ex[:, 1:-1] - np.roll(Ex[:, 1:-1], 1, axis=0)) / dx + (Ey[:, 1:] - Ey[:, :-1]) / dy
    gauss = float(np.max(np.abs(divE - c2 * rho[:, 1:-1])))
    dU_pct = (U1 - U0) / U0 * 100.0

    out = {"label": label, "elapsed": time.time() - t0_w, "U0": U0, "U1": U1,
           "dpsi": psi1 - psi0_v, "dU_pct": dU_pct, "divB": divB, "gauss": gauss,
           "s0_e": s0_e, "s0_i": s0_i}
    if eval_entropy:
        mx, my = nx // 8, ny // 2
        dx_m, dy_m = Lx / mx, Ly / my
        xc = (np.arange(mx) + 0.5) * dx_m; yc_g = (np.arange(my) + 0.5) * dy_m
        def avg_snaps(sp_idx, is_edr):
            acc = {k: [] for k in ("s_rel", "s_aniso", "s_agyro", "s_ho")}
            for xXs, yXs, me_s, mi_s in snaps:
                md = me_s if sp_idx == 0 else mi_s
                adx = np.abs(((xc[:, None] - xXs + 0.5 * Lx) % Lx) - 0.5 * Lx)
                ady = np.abs(yc_g[None, :] - yXs)
                msk = ((adx <= 1.8) & (ady <= 0.6)) if is_edr else ((adx >= 1.8) & (adx <= 4.8) & (ady <= 0.9))
                nw = md["n"][msk]; ns = float(np.sum(nw)) + 1e-30
                for k in acc:
                    acc[k].append(float(np.sum(nw * md[k][msk]) / ns))
            return {k: float(np.mean(v)) for k, v in acc.items()}
        out.update({"e_EDR": avg_snaps(0, True), "e_Exh": avg_snaps(0, False),
                    "i_EDR": avg_snaps(1, True), "i_Exh": avg_snaps(1, False)})
        print(f"  [{label:11s}] {out['elapsed']:4.1f}s | dpsi={out['dpsi']:+.3f} | dU={dU_pct:+.2f}% | divB={divB:.1e} g={gauss:.1e} | "
              f"eEDR={out['e_EDR']['s_rel']:+.3f}(an={out['e_EDR']['s_aniso']:+.2f},ag={out['e_EDR']['s_agyro']:+.2f},HO={out['e_EDR']['s_ho']:+.2f}) "
              f"eExh={out['e_Exh']['s_rel']:+.3f} | iEDR={out['i_EDR']['s_rel']:+.3f}(HO={out['i_EDR']['s_ho']:+.2f}) iExh={out['i_Exh']['s_rel']:+.3f}")
    assert abs(dU_pct) < 2.0 and divB < 1e-11 and gauss < 1e-11
    return out


def verify_part5_live_esirkepov_pic():
    print("\n" + "=" * 78)
    print("PART 5: Live Pure-NumPy Exact-Esirkepov 2D3V EM-PIC Verification (No Poisson Cleaning)")
    print("=" * 78)
    # 5a. Step-for-step exact production-grid reproducibility check against 3 saved JSON outputs
    print("  [5a] Exact production-grid (128x64, ppc=48, mi/me=16) step-for-step reproduction vs outputs/*.json:")
    for nm in ("R0_base", "B3_Bg20", "C2_asym_B"):
        with open(os.path.join(SCRIPT_DIR, "outputs", f"{nm}.json")) as f:
            prod = json.load(f)
        c = prod["config"]
        f0, f1 = prod["flux_ts"][0], prod["flux_ts"][1]
        n_steps = int(round(f1["t"] / c["dt"]))
        chk = run_esirkepov_np(nm, c["beta_i1"], c["beta_e1"], Bg=c["Bg"], B2=c["B2"], n2=c["n2"],
                               nx=c["nx"], ny=c["ny"], Lx=c["Lx"], Ly=c["Ly"], w0=c["w0"],
                               mass_ratio=c["mass_ratio"], c=c["c"], ppc_bg=c["ppc_bg"], dt=c["dt"],
                               n_steps=n_steps, perturb_amp=c["perturb_amp"], seed=c["seed"], eval_entropy=False)
        u0_err = abs(chk["U0"] - f0["U"]) / f0["U"]
        u1_err = abs(chk["U1"] - f1["U"]) / f1["U"]
        dpsi_err = abs(chk["dpsi"] - f1["dpsi"])
        assert u0_err < 1e-13 and u1_err < 1e-13 and dpsi_err < 1e-13
        print(f"       {nm:10s} ({n_steps:2d} steps, {chk['elapsed']:4.1f}s): U0_err={u0_err:.2e}, U1_err={u1_err:.2e}, "
              f"dpsi_err={dpsi_err:.2e} | divB={chk['divB']:.1e}, Gauss={chk['gauss']:.1e} (PASS)")

    # 5b. Standalone reduced-grid (48x24, mi/me=9, ppc=16, 3-snapshot avg) live physics trend check
    #     (qualitative sanity check only; full quantitative Tables 1-5 come from the 20 production
    #      128x64 runs verified in Part 4 and reproduced step-for-step in Part 5a)
    print("  [5b] Standalone reduced-grid (48x24, mi/me=9, ppc=16) live Esirkepov physics trend check:")
    r_lo = run_esirkepov_np("V1_lowbeta",  beta_i1=0.15, beta_e1=0.03, Bg=0.0, B2=1.0, n2=1.0, nx=48, ny=24, Lx=12.0, Ly=6.0, c=6.5, ppc_bg=16, dt=0.018, t_end=11.5)
    r_hi = run_esirkepov_np("V2_highbeta", beta_i1=1.50, beta_e1=0.30, Bg=0.0, B2=1.0, n2=1.0, nx=48, ny=24, Lx=12.0, Ly=6.0, c=7.5, ppc_bg=16, dt=0.017, t_end=11.5)
    r_bg = run_esirkepov_np("V3_Bg15",     beta_i1=0.50, beta_e1=0.10, Bg=1.5, B2=1.0, n2=1.0, nx=48, ny=24, Lx=12.0, Ly=6.0, c=7.5, ppc_bg=16, dt=0.017, t_end=11.5)
    r_as = run_esirkepov_np("V4_asym_n",   beta_i1=1.50, beta_e1=0.30, Bg=0.0, B2=1.0, n2=0.35, nx=48, ny=24, Lx=12.0, Ly=6.0, c=8.5, ppc_bg=16, dt=0.015, t_end=11.5)

    assert abs(r_lo["i_EDR"]["s_rel"]) > 2.5 * abs(r_hi["i_EDR"]["s_rel"])
    assert abs(r_lo["i_Exh"]["s_rel"]) > 2.5 * abs(r_hi["i_Exh"]["s_rel"])
    assert abs(r_lo["e_EDR"]["s_rel"]) > 3.0 * abs(r_hi["e_EDR"]["s_rel"])
    aniso_bg = abs(r_bg["e_EDR"]["s_aniso"]) / (abs(r_bg["e_EDR"]["s_rel"]) + 1e-12)
    aniso_lo = abs(r_lo["e_EDR"]["s_aniso"]) / (abs(r_lo["e_EDR"]["s_rel"]) + 1e-12)
    agyro_bg = abs(r_bg["e_EDR"]["s_agyro"]) / (abs(r_bg["e_EDR"]["s_rel"]) + 1e-12)
    agyro_lo = abs(r_lo["e_EDR"]["s_agyro"]) / (abs(r_lo["e_EDR"]["s_rel"]) + 1e-12)
    assert aniso_bg > 0.45 and aniso_bg > 3.0 * aniso_lo and agyro_bg < agyro_lo
    assert abs(r_bg["e_Exh"]["s_rel"]) > abs(r_lo["e_Exh"]["s_rel"])  # exceeds even 3.3x lower beta_e at Bg=0
    assert abs(r_as["i_EDR"]["s_rel"]) > 1.35 * abs(r_hi["i_EDR"]["s_rel"])
    assert abs(r_as["i_Exh"]["s_rel"]) > 2.0 * abs(r_hi["i_Exh"]["s_rel"])
    ho_asym_i = abs(r_as["i_EDR"]["s_ho"]) / (abs(r_as["i_EDR"]["s_rel"]) + 1e-12)
    assert ho_asym_i > 0.50
    print(f"       [PASS] Beta: |s_e,EDR| low/high={abs(r_lo['e_EDR']['s_rel'])/max(abs(r_hi['e_EDR']['s_rel']),1e-4):.2f}x, "
          f"|s_i,EDR|={abs(r_lo['i_EDR']['s_rel'])/max(abs(r_hi['i_EDR']['s_rel']),1e-4):.2f}x, "
          f"|s_i,Exh|={abs(r_lo['i_Exh']['s_rel'])/max(abs(r_hi['i_Exh']['s_rel']),1e-4):.2f}x")
    print(f"       [PASS] Guide field (Bg=1.5): eEDR aniso {100*aniso_lo:.1f}%->{100*aniso_bg:.1f}%, "
          f"agyro {100*agyro_lo:.1f}%->{100*agyro_bg:.1f}%, |s_e,Exh|={r_bg['e_Exh']['s_rel']:+.3f} (exceeds low-beta Bg=0 {r_lo['e_Exh']['s_rel']:+.3f})")
    print(f"       [PASS] Asymmetry (n2/n1=0.35): |s_i,EDR| boost={abs(r_as['i_EDR']['s_rel'])/max(abs(r_hi['i_EDR']['s_rel']),1e-4):.2f}x, "
          f"|s_i,Exh| boost={abs(r_as['i_Exh']['s_rel'])/max(abs(r_hi['i_Exh']['s_rel']),1e-4):.2f}x (iEDR HO={100*ho_asym_i:.1f}%)")


if __name__ == "__main__":
    t_all = time.time()
    verify_part1_pythagorean()
    verify_part2_vlasov_identity()
    verify_part3_eq6_and_mixing()
    verify_part4_production_outputs()
    verify_part5_live_esirkepov_pic()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS PASSED in {time.time() - t_all:.2f} s.")
    print("=" * 78)
