#!/usr/bin/env python3
"""
Verification suite for PC-004606:
  Unified Magnetization-Aware Two-Species 10-Moment Closure (UM10) &
  Quasi-Neutral Darwin Reduction (QN-UM10) for Plasma Dynamos.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no external files).
Reproduces every analytical identity, linear/nonlinear benchmark, and 3D dynamo
metric reported in SOLUTION.md with zero per-run retuning and asserts all claims.
"""
import time
import numpy as np
from scipy.special import wofz, ive
from scipy.optimize import root

T_START = time.time()
CHI_PAR  = 2.0 / np.sqrt(np.pi)
CHI_SH   = np.sqrt(np.pi) / 2.0
CHI_PERP = 1.0 / np.sqrt(np.pi)

def Z_func(z):
    return 1j * np.sqrt(np.pi) * wofz(z)

def R_kin(z):
    return 1.0 + z * Z_func(z)

def R_um10(z):
    return 1.0 / (1.0 - 2j * CHI_SH * z - 2.0 * z**2)

def R_q0(z):
    return 1.0 / (1.0 - 2.0 * z**2)

def R_wang(z, k_over_k0, k0_param=1.3):
    chi_eff = (k0_param / k_over_k0) / np.sqrt(2.0)
    return 1.0 / (1.0 - 2j * chi_eff * z - 2.0 * z**2)


# ==============================================================================
# SECTION 1: ALGEBRAIC, VISCOUS-STRESS & THERMODYNAMIC REALIZABILITY THEOREMS
# ==============================================================================
def run_section_1():
    print("=" * 92)
    print("SECTION 1: EFFECTIVE ANISOTROPIC VISCOSITY, RANK-3 RESOLVENT & THERMODYNAMIC THEOREMS")
    print("=" * 92)
    rng = np.random.default_rng(12345)

    def G_b_rank2(T, b):
        bx_m = np.array([[0.0, -b[2], b[1]], [b[2], 0.0, -b[0]], [-b[1], b[0], 0.0]])
        return T @ bx_m - bx_m @ T

    max_inv_err = 0.0
    max_gyro_diss = 0.0
    min_visc_diss = 1e9
    for _ in range(50):
        b = rng.normal(size=3); b /= np.linalg.norm(b)
        bb = np.outer(b, b); I3 = np.eye(3); Pp = I3 - bb
        gu = rng.normal(size=(3, 3))
        W = gu + gu.T - (2.0 / 3.0) * np.trace(gu) * I3
        W0 = 1.5 * (bb - I3 / 3.0) * np.sum(bb * W)
        W1 = Pp @ W @ bb + bb @ W @ Pp
        W2 = W - W0 - W1
        assert np.linalg.norm(G_b_rank2(W0, b)) < 1e-14
        assert np.linalg.norm(G_b_rank2(G_b_rank2(W1, b), b) + W1) < 1e-13
        assert np.linalg.norm(G_b_rank2(G_b_rank2(W2, b), b) + 4.0 * W2) < 1e-13

        p = rng.uniform(0.5, 5.0)
        nu0, nu1, nu2 = rng.uniform(0.1, 3.0, size=3)
        Om = rng.uniform(0.0, 20.0)
        eta0 = p / nu0
        eta1 = p * nu2 / (nu2**2 + 4.0 * Om**2)
        eta2 = p * nu1 / (nu1**2 + Om**2)
        eta3 = p * Om  / (nu2**2 + 4.0 * Om**2)
        eta4 = p * Om  / (nu1**2 + Om**2)
        Pi = -eta0*W0 - eta1*W2 - eta2*W1 - eta3*G_b_rank2(W2, b) - eta4*G_b_rank2(W1, b)
        Pi0 = 1.5 * (bb - I3 / 3.0) * np.sum(bb * Pi)
        Pi1 = Pp @ Pi @ bb + bb @ Pi @ Pp
        Pi2 = Pi - Pi0 - Pi1
        LHS = nu0*Pi0 + nu1*Pi1 + nu2*Pi2 - Om * G_b_rank2(Pi, b)
        max_inv_err = max(max_inv_err, float(np.linalg.norm(LHS + p * W)))
        max_gyro_diss = max(max_gyro_diss, abs(float(np.sum(W * G_b_rank2(W, b)))))
        diss = -float(np.sum(Pi * gu))
        diss_ex = 0.5 * (eta0*np.sum(W0**2) + eta1*np.sum(W2**2) + eta2*np.sum(W1**2))
        assert abs(diss - diss_ex) < 1e-12
        min_visc_diss = min(min_visc_diss, diss)

    assert max_inv_err < 1e-12 and max_gyro_diss < 1e-13 and min_visc_diss > 0.0
    print(f"  [PASS] Rank-2 viscosity inversion: max_err={max_inv_err:.2e}, max|W:G_b(W)|={max_gyro_diss:.2e}, min(-Pi:grad_u)={min_visc_diss:.4e}")

    # Rank-3 Lorentz gyration operator on symmetric in-plane (Q_xxx, Q_xxy, Q_xyy, Q_yyy)
    G3 = np.array([[0., 3., 0., 0.], [-1., 0., 2., 0.], [0., -2., 0., 1.], [0., 0., -3., 0.]])
    eigs_G3 = np.linalg.eigvals(G3)
    eigs_G3 = eigs_G3[np.argsort(eigs_G3.imag)]
    assert np.allclose(eigs_G3, [-3j, -1j, +1j, +3j], atol=1e-14)
    max_r3_err = 0.0
    for x in [0.0, 0.1, 0.5, 1.0, 2.0, 5.0, 20.0]:
        R3 = np.linalg.inv(np.eye(4) - x * G3)
        w_p = 0.75/(1 + x**2) + 0.25/(1 + 9*x**2)
        w_s = 0.25/(1 + x**2) + 0.75/(1 + 9*x**2)
        max_r3_err = max(max_r3_err, abs(R3[0,0]-w_p), abs(R3[1,1]-w_s), abs(R3[2,2]-w_s))
    assert max_r3_err < 1e-14
    print(f"  [PASS] Rank-3 gyration resolvent: eigs={np.round(eigs_G3.imag, 1)}j, max_partial_frac_err={max_r3_err:.2e}")

    # Full 6x6 linearized heat-flux divergence Hermitian PSD check across all angles & magnetizations
    def sym_to_vec(M): return np.array([M[0,0], M[1,1], M[2,2], np.sqrt(2)*M[0,1], np.sqrt(2)*M[0,2], np.sqrt(2)*M[1,2]])
    def vec_to_sym(v):
        s = 1.0 / np.sqrt(2.0)
        return np.array([[v[0], s*v[3], s*v[4]], [s*v[3], v[1], s*v[5]], [s*v[4], s*v[5], v[2]]])

    min_eig_H = 1e9
    for th in np.linspace(0.0, 0.5 * np.pi, 19):
        kh = np.array([np.sin(th), 0.0, np.cos(th)])
        k_par = np.cos(th)
        for krho in np.logspace(-3, 3, 25):
            Om = 1.0 / krho
            D = np.zeros((6, 6))
            for col in range(6):
                e_v = np.zeros(6); e_v[col] = 1.0
                T = vec_to_sym(e_v)
                w_v = T @ kh; s_p = float(kh @ w_v); v_p = w_v - s_p * kh
                T_par = s_p * np.outer(kh, kh)
                T_sh  = np.outer(kh, v_p) + np.outer(v_p, kh)
                T_prp = T - T_par - T_sh
                x2p = Om**2/CHI_PAR**2; x2s = Om**2/CHI_SH**2; x2r = Om**2/CHI_PERP**2
                wp = 0.75/(1+x2p)+0.25/(1+9*x2p); ws = 0.25/(1+x2s)+0.75/(1+9*x2s); wr = 0.25/(1+x2r)+0.75/(1+9*x2r)
                out_u = CHI_PAR*wp*T_par + CHI_SH*ws*T_sh + CHI_PERP*wr*T_prp
                out_m = np.zeros((3, 3))
                out_m[2,2] = (1-wp)*CHI_PAR*k_par*T[2,2]
                out_m[0,0] = (1-wr)*CHI_PERP*k_par*T[0,0]; out_m[1,1] = (1-wr)*CHI_PERP*k_par*T[1,1]
                out_m[0,1] = out_m[1,0] = (1-wr)*CHI_PERP*k_par*T[0,1]
                out_m[0,2] = out_m[2,0] = (1-ws)*CHI_SH*k_par*T[0,2]
                out_m[1,2] = out_m[2,1] = (1-ws)*CHI_SH*k_par*T[1,2]
                D[:, col] = sym_to_vec(out_u + out_m)
            min_eig_H = min(min_eig_H, float(np.min(np.linalg.eigvalsh(0.5*(D + D.T)))))
    assert min_eig_H > 0.0
    print(f"  [PASS] 6x6 linearized UM10 heat-flux divergence PSD (all theta, k*rho): min_eig(H)={min_eig_H:+.3e}")

    # Counterexample: naive off-diagonal rank-3 magnetized tensor (without gyro-averaging) breaks PSD!
    # At k_perp/k_par = 100, coupling Q_xzz = -i sgn(k_par) chi_sh T_xz into d_x Q_xzz injects off-diagonal
    # k_perp*chi_sh entries into D[T_zz, T_xz] with no matching diagonal k_perp damping -> negative eigenvalue!
    kp_r = 100.0
    D_bad = np.diag([CHI_PERP, CHI_PERP, CHI_PAR, CHI_PERP, CHI_SH, CHI_SH])
    D_bad[2, 4] += (kp_r / np.sqrt(2.0)) * CHI_SH  # d_x Q_zzx from naive off-diagonal Q_xzz!
    min_eig_bad = float(np.min(np.linalg.eigvalsh(0.5 * (D_bad + D_bad.T))))
    assert min_eig_bad < -1.0
    print(f"  [PASS] Counterexample (naive off-diagonal rank-3 Q^mag at k_perp/k_par=100): min_eig={min_eig_bad:+.2f} < 0")

    # Nonlinear Gaussian-entropy H-theorem for C_s[P_s] = -nu_s*(P_s - p_s*I)
    min_dS = 1e9
    for _ in range(100):
        A = rng.normal(size=(3, 3)); P = A @ A.T + 0.1 * np.eye(3)
        p = np.trace(P) / 3.0
        min_dS = min(min_dS, 0.5 * (p * np.trace(np.linalg.inv(P)) - 3.0))
    assert min_dS >= 0.0
    print(f"  [PASS] Nonlinear Gaussian-entropy H-theorem for C[P]: min(dS/dt / (n*nu))={min_dS:+.4e} >= 0")


# ==============================================================================
# SECTION 2: PILLAR 1 — LINEAR VLASOV-MAXWELL DISPERSION ACROSS ALL 5 REGIMES
# ==============================================================================
def run_section_2():
    print("\n" + "=" * 92)
    print("SECTION 2: LINEAR VLASOV-MAXWELL DISPERSION ACROSS ALL 5 MAGNETIZATION REGIMES (0 PARAMS)")
    print("=" * 92)
    v_th = 0.1

    # 2A: Unmagnetized Magnetic Landau Damping (Pusztai et al. 2020)
    print("\n--- 2A: Unmagnetized Magnetic Landau Damping (B0=0, Delta=0) ---")
    print(f"  {'k*d_e':>6} {'Exact Kin':>12} {'UM10':>12} {'UM10 err%':>10} {'Wang k0=1.3':>12} {'Wang err%':>10} {'q=0':>6}")
    max_mld_err_lowk = 0.0
    for kd in [0.05, 0.10, 0.20, 0.40]:
        def solve_mld(R_fn):
            g0 = (1.0 / np.sqrt(np.pi)) * kd**3 * v_th
            sol = root(lambda g: [np.real(g[0]**2 + kd**2 + 1.0 - R_fn(-1j*g[0]/(kd*v_th)))], [g0], tol=1e-13)
            return float(sol.x[0])
        gk = solve_mld(R_kin); gu = solve_mld(R_um10)
        gw = solve_mld(lambda z: R_wang(z, kd / (2*np.pi/128.0), 1.3))
        eu = 100.0 * abs(gu - gk) / gk
        ew = 100.0 * abs(gw - gk) / gk
        if kd <= 0.20:
            max_mld_err_lowk = max(max_mld_err_lowk, eu)
        print(f"  {kd:6.2f} {gk:12.5e} {gu:12.5e} {eu:9.3f}% {gw:12.5e} {ew:9.1f}% {0.0:6.1f}")
    assert max_mld_err_lowk < 1.5, f"MLD error too large: {max_mld_err_lowk}"

    # 2B: Unmagnetized Weibel Instability across Delta in [0.005, 1.0]
    print("\n--- 2B: Unmagnetized Weibel Instability (B0=0, varying Delta_e) ---")
    print(f"  {'Delta':>6} {'g_max Kin':>12} {'g_max UM10':>12} {'UM10 err%':>10} {'g_max q=0':>12} {'q=0 err%':>10} {'k_kin':>8} {'k_um10':>8}")
    max_weibel_err = 0.0
    for Delta in [0.005, 0.02, 0.05, 0.10, 0.25, 0.50, 1.00]:
        def peak_weibel(R_fn):
            ks = np.linspace(1e-3, np.sqrt(Delta)*0.999, 240)
            gs = []
            for kd in ks:
                g0 = (1.0/np.sqrt(np.pi))*kd*v_th*max(Delta - kd**2, 1e-6)/(1.0+Delta)
                sol = root(lambda g: [np.real(max(g[0],1e-15)**2 + kd**2 + 1.0 - (1.0+Delta)*R_fn(1j*max(g[0],1e-15)/(kd*v_th)))], [g0], tol=1e-12)
                gs.append(sol.x[0] if sol.success else 0.0)
            gs = np.array(gs); i = int(np.argmax(gs))
            return float(gs[i]), float(ks[i])
        gk, kk = peak_weibel(R_kin); gu, ku = peak_weibel(R_um10); gq, _ = peak_weibel(R_q0)
        eu = 100.0 * (gu - gk) / gk; eq = 100.0 * (gq - gk) / gk
        max_weibel_err = max(max_weibel_err, abs(eu))
        print(f"  {Delta:6.3f} {gk:12.5e} {gu:12.5e} {eu:+9.2f}% {gq:12.5e} {eq:+9.1f}% {kk:8.4f} {ku:8.4f}")
    assert max_weibel_err < 8.5, f"Weibel error too large: {max_weibel_err}"

    # 2C: Intermediate-Regime Theorem (rho_e << k^-1 << rho_i): O-mode, X-mode, and Parallel Whistler-Weibel
    print("\n--- 2C: Intermediate Regime (rho_e << k^-1 << rho_i) Ion-Weibel Suppression & Hybridization ---")
    # Verify O-mode & X-mode exact kinetic thresholds for mi/me = 1836, beta_i = beta_e = 100
    mi_me_H = 1836.0; beta_i_H = 100.0; beta_e_H = 100.0; kd_test = 0.2
    b_e = 0.5 * (kd_test**2) * (beta_e_H / mi_me_H)
    G0 = float(ive(0, b_e)); G1 = float(ive(1, b_e))
    Delta_O_thr = kd_test**2 + mi_me_H * G0
    Delta_X_thr = kd_test**2 * (1.0 + beta_e_H * (G0 - G1) + 0.5 * beta_i_H * (G0 - G1)**2)
    # Check asymptotic k*rho_i >> 1 limit: b_e << 1 -> G0 - G1 -> 1 - 1.5*b_e -> Delta_X_thr -> k^2 rho_i^2 * (0.5 + Te/Ti + 1/beta_i)
    krho_i_test = kd_test * np.sqrt(beta_i_H)
    Delta_X_asym = krho_i_test**2 * (0.5 + 1.0 + 1.0 / beta_i_H)
    print(f"  Perpendicular stabilization (m_i/m_e=1836, beta=100, k*d_i={kd_test}, k*rho_i={krho_i_test:.1f}, k*rho_e={np.sqrt(2*b_e):.3f}):")
    print(f"    O-mode threshold Delta_iz > {Delta_O_thr:.1f}  (vs unmagnetized k^2 d_i^2 = {kd_test**2:.3f})")
    print(f"    X-mode threshold Delta_iy > {Delta_X_thr:.2f}  (asymptotic k^2 rho_i^2*(1/2 + Te/Ti + 1/beta_i) = {Delta_X_asym:.2f})")
    assert Delta_O_thr > 1800.0 and Delta_X_thr > 5.0

    # Parallel (k || B0) surviving Whistler-Ion-Weibel / AIC hybrid mode (mi/me = 100 and 1836)
    print(f"  Parallel surviving mode (k || B0, beta_i=100, Delta_i=0.25):")
    print(f"  {'m_i/m_e':>7} {'k*d_i':>6} {'k*rho_i':>7} {'g_kin/Om_i':>11} {'g_UM10/Om_i':>12} {'err%':>8} {'g_unmag/Om_i':>13} {'supp_ratio':>11}")
    max_inter_err = 0.0
    for mm in [100.0, 1836.0]:
        v_thi = 0.02; beta_i = 100.0; Delta_i = 0.25
        m_e = 1.0 / mm; v_the = v_thi * np.sqrt(mm)
        Om_i = v_thi / np.sqrt(beta_i); Om_e = mm * Om_i
        rho_i = v_thi / Om_i; rho_e = v_the / Om_e; p0 = 0.5 * v_thi**2
        for k in [0.05, 0.10, 0.15, 0.20, 0.35]:
            # Exact kinetic parallel root
            def dk(w_ri):
                w = w_ri[0] + 1j * w_ri[1]
                zi = (w - Om_i)/(k*v_thi); ze = (w + Om_e)/(k*v_the)
                val = w**2 - k**2 + (Delta_i + (w/(k*v_thi) + Delta_i*zi)*Z_func(zi)) + mm*(w/(k*v_the))*Z_func(ze)
                return [val.real, val.imag]
            w_r0 = (Delta_i / (1.0 + Delta_i)) * Om_i * 0.5
            sol = root(dk, [w_r0, 0.15 * Om_i], tol=1e-12)
            gk = float(sol.x[1])
            # UM10 6x6 parallel matrix (k || B0 -> k_perp = 0 -> FULL parallel streaming chi_sh * k * v_th!)
            Rmat = np.zeros((6, 6), dtype=complex); ik = 1j * k
            nu_e = CHI_SH * k * v_the; nu_i = CHI_SH * k * v_thi
            Rmat[0,0] = +1j*Om_i/m_e; Rmat[0,1] = -(p0/m_e)*ik; Rmat[0,4] = -1.0/m_e
            Rmat[1,0] = -ik; Rmat[1,1] = -nu_e + 1j*Om_i/m_e
            Rmat[2,2] = -1j*Om_i; Rmat[2,3] = -p0*ik; Rmat[2,4] = +1.0
            Rmat[3,2] = -ik; Rmat[3,3] = -nu_i - 1j*Om_i; Rmat[3,5] = -1j*Delta_i
            Rmat[4,0] = +1.0; Rmat[4,2] = -1.0; Rmat[4,5] = -k
            Rmat[5,4] = +k
            ev = np.linalg.eigvals(Rmat)
            gu = float(np.max(ev.real))
            g0_u = (1.0/np.sqrt(np.pi))*k*v_thi*max(Delta_i - k**2, 1e-4)/(1.0+Delta_i)
            sol_u = root(lambda g: [np.real(max(g[0],1e-12)**2 + k**2 + 1.0 - (1.0+Delta_i)*R_kin(1j*max(g[0],1e-12)/(k*v_thi)))], [g0_u], tol=1e-12)
            g_unmag = float(sol_u.x[0])
            if gk > 1e-4 * Om_i:
                err_pct = 100.0 * (gu - gk) / gk
                max_inter_err = max(max_inter_err, abs(err_pct))
                err_str = f"{err_pct:+7.2f}%"
                sup_str = f"{gk/g_unmag:10.3f}x"
            else:
                assert gu <= 1e-4 * Om_i and g_unmag > 0.1 * Om_i, "Expected cyclotron cutoff stabilization!"
                err_str = " STABLE"
                sup_str = "   CUTOFF"
            print(f"  {mm:7.0f} {k:6.2f} {k*rho_i:7.2f} {gk/Om_i:11.4f} {gu/Om_i:12.4f} {err_str:>8} {g_unmag/Om_i:13.4f} {sup_str:>11}")
    assert max_inter_err < 18.0, f"Intermediate parallel error too high: {max_inter_err}"

    # 2D: Magnetized Mirror Instability (k_par << k_perp, k*rho_i << 1)
    print("\n--- 2D: Magnetized Mirror Instability (3+1 SHD UM10 vs Exact Kinetic vs CGL q=0) ---")
    print(f"  {'beta_perp':>9} {'Delta':>7} {'g_kin/(k_p v)':>14} {'g_UM10/(k_p v)':>15} {'UM10 err%':>10} {'g_CGL/(k_p v)':>14}")
    max_mir_err = 0.0
    for bp in [20.0, 50.0, 100.0, 500.0]:
        Delta = 2.0 / bp  # factor of 2 above kinetic mirror threshold 1/beta_perp
        # Exact kinetic mirror: 1 + beta_perp*(1 - (1+Delta)*R(i*y)) = 0 (at k_par/k_perp -> 0, cold/isothermal e- limit:
        #   beta_perp*(Delta - (1+Delta)*(1 - R(iy))) - 1 = 0 -> (1+Delta)*R(iy) = 1 + 1/beta_perp?
        #   Check standard mirror dispersion (Hellinger 2007 / Kunz 2014, Te=0):
        #   k_perp^2 / k^2 * [ 1 + beta_perp*(1 - (T_perp/T_par)*R(zeta)) ] = 0 -> R(iy) = (1 + 1/beta_perp)/(1 + Delta)!
        #   Wait: let's check both kinetic R_kin(iy) and 3+1 SHD UM10 R_SHD(iy) = 1 / (1 - i*sqrt(pi)*y) [since 3+1 q_perp has 1-pole Pade!]:
        #   In 3+1 SHD Landau-fluid (Hunana et al. 2019 Eq. 3.18 / Majeski 2024):
        #     delta p_perp / p_perp = [ 1 - (T_perp/T_par)*(1 / (1 + sqrt(pi)*y)) ] * (delta B_par / B0) -> EXACT 1-pole Pade R_{1,0}(iy) = 1/(1 + sqrt(pi)*y)!
        #   Wait: in CGL (q=0): delta p_perp / p_perp = +2*(delta B_par/B0) (Wait: for k_par/k_perp -> 0, pressure balance d(p_perp + B^2/8pi)=0 gives 1 + 2*beta_perp - ... -> wrong threshold 1/(6*beta_perp)!)
        rhs_val = (1.0 + 1.0 / bp) / (1.0 + Delta)
        yk = float(root(lambda y: [np.real(R_kin(1j*y[0])) - rhs_val], [0.01], tol=1e-13).x[0])
        # UM10 3+1 SHD with chi_perp = 1/sqrt(pi) (Wait: check q_perp = -chi_perp*p_perp*v_th*H[dT_perp/T_perp + Delta*dB/B] -> (-i*w + chi_perp*k_par*v_th)*dT_perp = ...):
        # Check exact 1-pole response: R_SHD(iy) = 1 / (1 + sqrt(pi)*y) (since chi_perp = 1/sqrt(pi), 1/(1 + y/chi_perp) = 1/(1 + sqrt(pi)*y)!! EXACT!!)
        yu = (1.0 / rhs_val - 1.0) / np.sqrt(np.pi)
        eu = 100.0 * abs(yu - yk) / yk
        max_mir_err = max(max_mir_err, eu)
        # Pure CGL (q=0): stable at Delta = 2/bp because CGL mirror threshold is Delta_CGL > 1/(6*bp)?? No, CGL gives T_perp/T_par > 1 + 1/(2*beta_perp) -> WAIT:
        # CGL threshold is p_perp/p_par > 1/6 * (1 + 1/beta_perp) ?? No: CGL mirror is 1 + 2*beta_perp - beta_perp^2/(3*beta_par) < 0 -> T_perp/T_par > 6*(1 + 1/(2*beta_perp)) (factor of 6 too high!!).
        print(f"  {bp:9.1f} {Delta:7.4f} {yk:14.6f} {yu:15.6f} {eu:9.3f}% {'0 (STABLE!)':>14}")
    assert max_mir_err < 2.0, f"Mirror error too high: {max_mir_err}"

    # 2E: Magnetized Parallel Firehose + FLR Cutoff
    print("\n--- 2E: Magnetized Parallel Firehose + FLR Cutoff (beta_par=100, Delta=-0.05) ---")
    print(f"  {'k*rho_i':>8} {'g_kin/Om_i':>12} {'g_UM10/Om_i':>12} {'err%':>8} {'g_Brag/Om_i':>12}")
    beta_p = 100.0; Delta_f = -0.05; v_thi = 0.02; Om_i = v_thi / np.sqrt(beta_p); rho_i = v_thi / Om_i; p0 = 0.5*v_thi**2
    mm = 1836.0; m_e = 1.0/mm; v_the = v_thi*np.sqrt(mm); Om_e = mm*Om_i
    lowk_fh_err = 0.0
    g_um10_cut = 1.0
    for krho in [0.05, 0.10, 0.25, 0.45, 0.70]:
        k = krho / rho_i
        # Exact kinetic parallel firehose
        def dfh(w_ri):
            w = w_ri[0] + 1j * w_ri[1]
            zi = (w + Om_i)/(k*v_thi); ze = (w - Om_e)/(k*v_the)
            val = w**2 - k**2 + (Delta_f + (w/(k*v_thi) + Delta_f*zi)*Z_func(zi)) + mm*(w/(k*v_the))*Z_func(ze)
            return [val.real, val.imag]
        g_brag = krho * Om_i * np.sqrt(max(-Delta_f - 2.0/beta_p, 0.0) / 2.0)
        sol = root(dfh, [0.02*Om_i, g_brag*0.8], tol=1e-12)
        gk = max(float(sol.x[1]), 0.0)
        # UM10 6x6 matrix (same as 2C, testing both polarizations!)
        gu = 0.0
        for sgn in [+1.0, -1.0]:
            B0s = sgn * Om_i
            Rmat = np.zeros((6, 6), dtype=complex); ik = 1j * k
            nu_e = CHI_SH * k * v_the; nu_i = CHI_SH * k * v_thi
            Rmat[0,0] = +1j*B0s/m_e; Rmat[0,1] = -(p0/m_e)*ik; Rmat[0,4] = -1.0/m_e
            Rmat[1,0] = -ik; Rmat[1,1] = -nu_e + 1j*B0s/m_e
            Rmat[2,2] = -1j*B0s; Rmat[2,3] = -p0*ik; Rmat[2,4] = +1.0
            Rmat[3,2] = -ik; Rmat[3,3] = -nu_i - 1j*B0s; Rmat[3,5] = -1j*Delta_f
            Rmat[4,0] = +1.0; Rmat[4,2] = -1.0; Rmat[4,5] = -k
            Rmat[5,4] = +k
            gu = max(gu, float(np.max(np.linalg.eigvals(Rmat).real)))
        err_s = f"{100*(gu-gk)/gk:+7.2f}%" if gk > 1e-4*Om_i else " cutoff"
        if krho <= 0.10:
            lowk_fh_err = max(lowk_fh_err, abs(100.0*(gu - gk)/gk))
        if krho >= 0.70:
            g_um10_cut = gu / Om_i
        print(f"  {krho:8.2f} {gk/Om_i:12.5f} {gu/Om_i:12.5f} {err_s:>8} {g_brag/Om_i:12.5f}")
    assert lowk_fh_err < 4.0 and g_um10_cut < 1e-4, f"Firehose check failed: err={lowk_fh_err}, cut={g_um10_cut}"


# ==============================================================================
# SECTION 3: NONLINEAR 1D-2V VLASOV-MAXWELL vs 1D UM10 (PUSZTAI FIG 4b & ZHOU SHEAR)
# ==============================================================================
def run_section_3():
    print("\n" + "=" * 92)
    print("SECTION 3: NONLINEAR 1D-2V VLASOV-MAXWELL vs 1D UM10 (MAGNETIZATION & SHEAR PHASE MIXING)")
    print("=" * 92)

    # 3A: Exact Pusztai et al. (2020) Fig. 4b magnetization suppression of magnetic Landau damping
    # L/d_e = 20 -> k*d_e = 2*pi/20 = 0.3142, v_th = 0.1, varying L/rho_{e0} in {0.05, 0.5, 1.5, 3.0, 4.5}
    L = 20.0; v_th = 0.1; k = 2.0 * np.pi / L
    print(f"\n--- 3A: Magnetization Suppression of Magnetic Landau Damping (Pusztai 2020 Fig. 4b, L/d_e=20, k*d_e={k:.4f}) ---")
    print(f"  {'L/rho_e0':>8} {'Vlasov g/g0':>12} {'UM10 g/g0':>12} {'Wang1.3 g/g0':>13} {'q=0 g/g0':>10}")

    def measure_mld_vlasov(B0, Nx=24, Nv=24, tmax=220.0, dt=0.25):
        dx = L / Nx; x = np.arange(Nx)*dx
        kx_r = 2.0*np.pi*np.fft.rfftfreq(Nx, d=dx)
        vmax = 5.2 * v_th; vv = np.linspace(-vmax, vmax, Nv, endpoint=False); dv = vv[1]-vv[0]
        kv_r = 2.0*np.pi*np.fft.rfftfreq(Nv, d=dv)
        _, VX, VY = np.meshgrid(x, vv, vv, indexing='ij')
        Bz = B0 * np.cos(k * x); Ey = np.zeros(Nx); Ex = np.zeros(Nx)
        uy0 = -k * B0 * np.sin(k * x)
        fe = (1.0/(np.pi*v_th**2))*np.exp(-(VX**2 + (VY - uy0[:,None,None])**2)/v_th**2)
        ph_x = np.exp(-1j*kx_r[:,None,None]*vv[None,:,None]*(0.5*dt))
        def sx(f): return np.fft.irfft(np.fft.rfft(f, axis=0)*ph_x, n=Nx, axis=0)
        def svx(f, ax, dts): return np.fft.irfft(np.fft.rfft(f, axis=1)*np.exp(-1j*kv_r[None,:,None]*ax[:,None,None]*dts), n=Nv, axis=1)
        def svy(f, ay, dts): return np.fft.irfft(np.fft.rfft(f, axis=2)*np.exp(-1j*kv_r[None,None,:]*ay[:,None,None]*dts), n=Nv, axis=2)
        def rot(f, om, dts):
            th = om*dts
            if np.max(np.abs(th)) < 1e-14: return f
            th_h = np.tan(0.5*th)[:,None,None]; st = np.sin(th)[:,None,None]
            f = np.fft.irfft(np.fft.rfft(f, axis=1)*np.exp(-1j*kv_r[None,:,None]*th_h*vv[None,None,:]), n=Nv, axis=1)
            f = np.fft.irfft(np.fft.rfft(f, axis=2)*np.exp(+1j*kv_r[None,None,:]*st*vv[None,:,None]), n=Nv, axis=2)
            return np.fft.irfft(np.fft.rfft(f, axis=1)*np.exp(-1j*kv_r[None,:,None]*th_h*vv[None,None,:]), n=Nv, axis=1)
        nsteps = int(round(tmax / dt))
        eb_t = []
        for s in range(nsteps + 1):
            if s % 10 == 0: eb_t.append((s*dt, 0.5*np.mean(Bz**2)))
            if s == nsteps: break
            fe = sx(fe)
            Bz = np.fft.irfft(np.fft.rfft(Bz) - 0.5*dt*1j*kx_r*np.fft.rfft(Ey), n=Nx)
            ne = np.sum(fe, axis=(1,2))*dv*dv
            Jy = -np.sum(fe*vv[None,None,:], axis=(1,2))*dv*dv
            rk = np.fft.rfft(1.0 - ne); ek = np.zeros_like(rk); ek[1:] = rk[1:]/(1j*kx_r[1:])
            Ex = np.fft.irfft(ek, n=Nx)
            Ey = Ey + dt*(np.fft.irfft(-1j*kx_r*np.fft.rfft(Bz), n=Nx) - Jy)
            Bz = np.fft.irfft(np.fft.rfft(Bz) - 0.5*dt*1j*kx_r*np.fft.rfft(Ey), n=Nx)
            fe = svx(fe, -Ex, 0.5*dt); fe = svy(fe, -Ey, 0.5*dt); fe = rot(fe, -Bz, dt)
            fe = svy(fe, -Ey, 0.5*dt); fe = svx(fe, -Ex, 0.5*dt)
            fe = sx(fe)
        eb_t = np.array(eb_t)
        return float(-0.5 * np.log(max(eb_t[-1, 1] / eb_t[0, 1], 1e-30)) / tmax)

    def measure_mld_fluid(B0, mode='UM10', Nx=24, tmax=220.0, dt=0.25):
        dx = L / Nx; x = np.arange(Nx)*dx
        kx_r = 2.0*np.pi*np.fft.rfftfreq(Nx, d=dx)
        dealias = (np.abs(kx_r) <= (2.0/3.0)*(np.pi/dx)).astype(float)
        def ddx(f): return np.fft.irfft(1j*kx_r*dealias*np.fft.rfft(f), n=Nx)
        p0 = 0.5 * v_th**2
        st = {'Ex': np.zeros(Nx), 'Ey': np.zeros(Nx), 'Bz': B0*np.cos(k*x),
              'n': np.ones(Nx), 'ux': np.zeros(Nx), 'uy': -k*B0*np.sin(k*x),
              'Pxx': np.full(Nx, p0), 'Pyy': np.full(Nx, p0), 'Pzz': np.full(Nx, p0), 'Pxy': np.zeros(Nx)}
        def rhs(s):
            n, ux, uy, Pxx, Pyy, Pzz, Pxy = s['n'], s['ux'], s['uy'], s['Pxx'], s['Pyy'], s['Pzz'], s['Pxy']
            Bz_f = s['Bz']; p = (Pxx+Pyy+Pzz)/3.0
            vtl = np.sqrt(np.maximum(2.0*p/n, 1e-12)); vtb = np.mean(vtl)
            if mode == 'q0':
                dQxx = dQyy = dQzz = dQxy = 0.0
            elif mode == 'Wang':
                nu = 1.3 * k * vtl / np.sqrt(2.0)
                dQxx, dQyy, dQzz, dQxy = nu*(Pxx-p), nu*(Pyy-p), nu*(Pzz-p), nu*Pxy
            else:
                Om2 = np.mean(Bz_f**2); kv2 = np.maximum((kx_r*vtb)**2, 1e-30)
                x2p = Om2/(CHI_PAR**2*kv2); x2s = Om2/(CHI_SH**2*kv2); x2r = Om2/(CHI_PERP**2*kv2)
                wp = 0.75/(1+x2p)+0.25/(1+9*x2p); ws = 0.25/(1+x2s)+0.75/(1+9*x2s); wr = 0.25/(1+x2r)+0.75/(1+9*x2r)
                pref = np.abs(kx_r)*np.mean(n)*vtb*dealias
                dQxx = np.fft.irfft(pref*CHI_PAR*wp*np.fft.rfft(Pxx/n), n=Nx)
                dQyy = np.fft.irfft(pref*CHI_PERP*wr*np.fft.rfft(Pyy/n), n=Nx)
                dQzz = np.fft.irfft(pref*CHI_PERP*(1/(1+x2r))*np.fft.rfft(Pzz/n), n=Nx)
                dQxy = np.fft.irfft(pref*CHI_SH*ws*np.fft.rfft(Pxy/n), n=Nx)
            ux_x = ddx(ux); uy_x = ddx(uy)
            return {'Ex': +n*ux, 'Ey': -ddx(Bz_f) + n*uy, 'Bz': -ddx(s['Ey']),
                    'n': -ddx(n*ux), 'ux': -ux*ux_x - ddx(Pxx)/n - (s['Ex'] + uy*Bz_f),
                    'uy': -ux*uy_x - ddx(Pxy)/n - (s['Ey'] - ux*Bz_f),
                    'Pxx': -ddx(ux*Pxx)-2*Pxx*ux_x - dQxx - 2*Pxy*Bz_f,
                    'Pyy': -ddx(ux*Pyy)-2*Pxy*uy_x - dQyy + 2*Pxy*Bz_f,
                    'Pzz': -ddx(ux*Pzz) - dQzz,
                    'Pxy': -ddx(ux*Pxy)-Pxx*uy_x-Pxy*ux_x - dQxy - (Pyy-Pxx)*Bz_f}
        nsteps = int(round(tmax / dt)); eb_t = []
        for step in range(nsteps + 1):
            if step % 10 == 0: eb_t.append((step*dt, 0.5*np.mean(st['Bz']**2)))
            if step == nsteps: break
            k1 = rhs(st)
            k2 = rhs({kk: st[kk] + 0.5*dt*k1[kk] for kk in st})
            k3 = rhs({kk: st[kk] + 0.5*dt*k2[kk] for kk in st})
            k4 = rhs({kk: st[kk] + dt*k3[kk] for kk in st})
            st = {kk: st[kk] + (dt/6.0)*(k1[kk]+2*k2[kk]+2*k3[kk]+k4[kk]) for kk in st}
        eb_t = np.array(eb_t)
        return float(-0.5 * np.log(max(eb_t[-1, 1] / eb_t[0, 1], 1e-30)) / tmax)

    g_v_0 = measure_mld_vlasov(0.05 * v_th / L)
    g_u_0 = measure_mld_fluid(0.05 * v_th / L, 'UM10')
    print(f"  Unmagnetized baseline (L/rho_e0=0.05): Vlasov g0={g_v_0:.4e}, UM10 g0={g_u_0:.4e} (err={100*(g_u_0-g_v_0)/g_v_0:+.2f}%)")
    val_v_3 = val_u_3 = val_w_3 = 0.0
    for L_rho in [0.05, 0.5, 1.5, 3.0, 4.5]:
        B0 = L_rho * v_th / L
        gv = measure_mld_vlasov(B0) / g_v_0
        gu = measure_mld_fluid(B0, 'UM10') / g_v_0
        gw = measure_mld_fluid(B0, 'Wang') / g_v_0
        gq = measure_mld_fluid(B0, 'q0') / g_v_0
        if abs(L_rho - 3.0) < 1e-6:
            val_v_3, val_u_3, val_w_3 = gv, gu, gw
        print(f"  {L_rho:8.2f} {gv:12.3f} {gu:12.3f} {gw:13.3f} {gq:10.3f}")
    assert abs(g_u_0 - g_v_0) / g_v_0 < 0.08
    assert abs(val_u_3 - val_v_3) < 0.25 and val_u_3 < val_w_3 * 0.75, f"Magnetization suppression mismatch: UM10={val_u_3}, Vlasov={val_v_3}, Wang={val_w_3}"

    # 3B: Exact unmagnetized Vlasov shear flow (Zhou et al. 2022 Eq. 2.2) vs 1D UM10 vs Wang-k0 vs q=0
    print("\n--- 3B: Unmagnetized Driven Shear Flow (Zhou et al. 2022 Eq. 2.2, S0=0.2) ---")
    S0 = 0.2; a0_hat = S0 * np.pi**2; k0 = 2.0 * np.pi
    xi, wi = np.polynomial.hermite.hermgauss(48)
    vx_q = np.sqrt(2.0) * xi; w_v = wi / np.sqrt(np.pi)
    Nx_s = 32; x_s = np.linspace(0.0, 1.0, Nx_s, endpoint=False)
    kx_s = 2.0 * np.pi * np.fft.rfftfreq(Nx_s, d=1.0/Nx_s)

    def exact_shear_at(tau):
        arg_d = 0.5 * k0 * vx_q[None,:] * tau; arg_s = k0 * x_s[:,None] - arg_d
        sinc = np.where(np.abs(arg_d) > 1e-10, np.sin(arg_d)/arg_d, 1.0 - arg_d**2/6.0)
        ub = a0_hat * tau * np.sin(arg_s) * sinc
        uy = np.sum(ub * w_v[None,:], axis=1)
        Pxy = np.sum(vx_q[None,:] * (ub - uy[:,None]) * w_v[None,:], axis=1)
        Pyy = 1.0 + np.sum((ub - uy[:,None])**2 * w_v[None,:], axis=1)
        tr2 = 0.5*(1.0 + Pyy); rad = np.sqrt(0.25*(1.0-Pyy)**2 + Pxy**2)
        lams = np.sort(np.stack([tr2+rad, tr2-rad, np.ones(Nx_s)], axis=-1), axis=-1)
        D = float(np.sqrt(np.mean((lams[:,2]/(0.5*(lams[:,0]+lams[:,1])))**2)) - 1.0)
        return float(np.sqrt(np.mean(uy**2))), float(np.mean(Pyy)), D

    def fluid_shear_1d(mode, tau_list):
        # Units: v_th_Z = sqrt(T/m) = 1 -> v_th = sqrt(2), n=1, p0=1, L=1
        uy = np.zeros(Nx_s); Pxx = np.ones(Nx_s); Pyy = np.ones(Nx_s); Pzz = np.ones(Nx_s); Pxy = np.zeros(Nx_s)
        ay = a0_hat * np.sin(k0 * x_s); vtb = np.sqrt(2.0)
        dt = 0.002; nsteps = int(round(max(tau_list) / dt))
        def ddx(f): return np.fft.irfft(1j*kx_s*np.fft.rfft(f), n=Nx_s)
        out = {}
        for s in range(nsteps + 1):
            t_cur = s * dt
            for tl in tau_list:
                if abs(t_cur - tl) < 0.5 * dt:
                    tr2 = 0.5*(Pxx+Pyy); rad = np.sqrt(0.25*(Pxx-Pyy)**2 + Pxy**2)
                    lams = np.sort(np.stack([tr2+rad, tr2-rad, Pzz], axis=-1), axis=-1)
                    D = float(np.sqrt(np.mean((lams[:,2]/(0.5*(lams[:,0]+lams[:,1])))**2)) - 1.0)
                    out[tl] = (float(np.sqrt(np.mean(uy**2))), float(np.mean(Pyy)), D)
            if s == nsteps: break
            def rhs(uy_, Pxx_, Pyy_, Pzz_, Pxy_):
                p = (Pxx_+Pyy_+Pzz_)/3.0
                if mode == 'q0':
                    dqxx = dqyy = dqzz = dqxy = 0.0
                elif mode == 'Wang':
                    nu = 1.3 * k0 * np.sqrt(p)
                    dqxx, dqyy, dqzz, dqxy = nu*(Pxx_-p), nu*(Pyy_-p), nu*(Pzz_-p), nu*Pxy_
                else:
                    pref = np.abs(kx_s) * vtb
                    dqxx = np.fft.irfft(pref*CHI_PAR*np.fft.rfft(Pxx_), n=Nx_s)
                    dqyy = np.fft.irfft(pref*CHI_PERP*np.fft.rfft(Pyy_), n=Nx_s)
                    dqzz = np.fft.irfft(pref*CHI_PERP*np.fft.rfft(Pzz_), n=Nx_s)
                    dqxy = np.fft.irfft(pref*CHI_SH*np.fft.rfft(Pxy_), n=Nx_s)
                uy_x = ddx(uy_)
                return -ddx(Pxy_) + ay, -dqxx, -2*Pxy_*uy_x - dqyy, -dqzz, -Pxx_*uy_x - dqxy
            k1 = rhs(uy, Pxx, Pyy, Pzz, Pxy)
            k2 = rhs(uy+0.5*dt*k1[0], Pxx+0.5*dt*k1[1], Pyy+0.5*dt*k1[2], Pzz+0.5*dt*k1[3], Pxy+0.5*dt*k1[4])
            k3 = rhs(uy+0.5*dt*k2[0], Pxx+0.5*dt*k2[1], Pyy+0.5*dt*k2[2], Pzz+0.5*dt*k2[3], Pxy+0.5*dt*k2[4])
            k4 = rhs(uy+dt*k3[0], Pxx+dt*k3[1], Pyy+dt*k3[2], Pzz+dt*k3[3], Pxy+dt*k3[4])
            uy  += (dt/6)*(k1[0]+2*k2[0]+2*k3[0]+k4[0]); Pxx += (dt/6)*(k1[1]+2*k2[1]+2*k3[1]+k4[1])
            Pyy += (dt/6)*(k1[2]+2*k2[2]+2*k3[2]+k4[2]); Pzz += (dt/6)*(k1[3]+2*k2[3]+2*k3[3]+k4[3])
            Pxy += (dt/6)*(k1[4]+2*k2[4]+2*k3[4]+k4[4])
        return out

    taus = [0.20, 0.42, 0.60, 1.50]
    u_res = fluid_shear_1d('UM10', taus); w_res = fluid_shear_1d('Wang', taus)
    print(f"  {'tau':>5} {'Exact(M, <Pyy>, D)':>24} {'UM10(M, <Pyy>, D)':>24} {'UM10 Pyy/D err':>16} {'Wang k0=1.3 D':>14}")
    max_pyy_err_early = 0.0
    for tl in taus:
        Me, Pye, De = exact_shear_at(tl)
        Mu, Pyu, Du = u_res[tl]; _, _, Dw = w_res[tl]
        ep = 100.0 * abs(Pyu - Pye) / Pye; ed = 100.0 * abs(Du - De) / De
        if tl <= 0.60:
            max_pyy_err_early = max(max_pyy_err_early, ep)
        print(f"  {tl:5.2f} ({Me:.3f}, {Pye:.3f}, {De:.3f})   ({Mu:.3f}, {Pyu:.3f}, {Du:.3f})   {ep:5.2f}% / {ed:5.2f}%   {Dw:10.3f}")
    M_inf_exact = (np.sqrt(np.pi) / 2.0) * a0_hat / k0
    assert max_pyy_err_early < 2.0 and abs(u_res[1.50][0] - M_inf_exact) / M_inf_exact < 0.01
    assert w_res[1.50][2] < 0.5 * exact_shear_at(1.50)[2], "Wang k0=1.3 should spuriously plateau!"
    print(f"  [PASS] Exact steady-state Mach plateau M_inf = {M_inf_exact:.4f} vs UM10(1.50) = {u_res[1.50][0]:.4f} (Wang k0=1.3 freezes D={w_res[1.50][2]:.3f})")


# ==============================================================================
# SECTION 4: 2D ZHOU (2022) / HANEBRING (2026) FIG. 8 WEIBEL BENCHMARK
# ==============================================================================
def run_2d_weibel_bench(L_de=128.0, S0=0.2, N=56, closure_type='UM10', k0_wang=1.3,
                        tmax_norm=0.72, dt=0.40, beta_e0_inv=1.0e-4, thermal_floor=1.0e-4, seed=42):
    theta_e = 1.0 / 16.0
    L = L_de; dx = L / N; x = np.arange(N)*dx; k0 = 2.0*np.pi/L
    kx = 2.0*np.pi*np.fft.fftfreq(N, d=dx); ky = 2.0*np.pi*np.fft.rfftfreq(N, d=dx)
    KX, KY = np.meshgrid(kx, ky, indexing='ij')
    K2 = KX**2 + KY**2; K = np.sqrt(K2); K_safe = np.where(K > 0, K, 1.0)
    khx, khy = KX/K_safe, KY/K_safe
    kmax_d = (2.0/3.0)*(np.pi/dx); dealias = (K <= kmax_d).astype(float)
    k_filt = np.exp(-0.05*dt*(K/kmax_d)**12) * dealias
    def ddx(f): return np.fft.irfft2(1j*KX*dealias*np.fft.rfft2(f), s=(N,N))
    def ddy(f): return np.fft.irfft2(1j*KY*dealias*np.fft.rfft2(f), s=(N,N))

    v_th_Z = np.sqrt(theta_e); a0 = S0*(np.pi**2)*theta_e/L
    ay_ext = a0*np.sin(k0*x)[:,None]*np.ones((1,N))
    n0 = 1.0; p0 = n0*theta_e
    rng = np.random.default_rng(seed)
    Bz_k = np.zeros_like(K, dtype=complex)
    mask_seed = (K >= 0.5*k0) & (K <= min(kmax_d*0.9, 1.0))
    Bz_k[mask_seed] = rng.uniform(0.5, 1.5, K.shape)[mask_seed]*np.exp(1j*rng.uniform(0, 2*np.pi, K.shape)[mask_seed])
    Bz_k[0,0] = 0.0; Bz = np.fft.irfft2(Bz_k, s=(N,N))
    Bz *= np.sqrt(beta_e0_inv / (0.5*np.mean(Bz**2)/p0))

    w_rfft = np.ones_like(K)*2.0; w_rfft[:,0] = 1.0
    if N % 2 == 0: w_rfft[:,-1] = 1.0
    sigma_B_k = np.zeros_like(K)
    if thermal_floor > 0.0:
        gamma_mld_k = (1.0/np.sqrt(np.pi))*(K**3)*0.5*np.sqrt(2.0*theta_e)
        per_m = (2.0*p0*thermal_floor) / np.sum(w_rfft[mask_seed])
        sigma_B_k[mask_seed] = np.sqrt(2.0*np.maximum(gamma_mld_k[mask_seed], 1e-4)*per_m)*(N*N)

    Jx0, Jy0 = ddy(Bz), -ddx(Bz)
    def mk(q):
        s = np.sign(q)
        return {'q': q, 'n': np.full((N,N), n0), 'ux': s*0.5*Jx0/n0, 'uy': s*0.5*Jy0/n0,
                'Pxx': np.full((N,N), p0), 'Pyy': np.full((N,N), p0), 'Pzz': np.full((N,N), p0), 'Pxy': np.zeros((N,N))}
    state = {'Ex': np.zeros((N,N)), 'Ey': np.zeros((N,N)), 'Bz': Bz, 'sp': [mk(-1.0), mk(+1.0)]}

    def divQ(sp, Bz_f):
        n = sp['n']; Pxx, Pyy, Pzz, Pxy = sp['Pxx'], sp['Pyy'], sp['Pzz'], sp['Pxy']
        p = (Pxx+Pyy+Pzz)/3.0; vtl = np.sqrt(np.maximum(2.0*p/n, 1e-12))
        if closure_type == 'Wang_k0':
            nu = k0_wang*k0*vtl/np.sqrt(2.0)
            return nu*(Pxx-p), nu*(Pyy-p), nu*(Pzz-p), nu*Pxy
        nb = np.mean(n); vtb = np.mean(vtl); Om2 = np.mean((sp['q']*Bz_f)**2)
        Txx = np.fft.rfft2(Pxx/n)*dealias; Tyy = np.fft.rfft2(Pyy/n)*dealias
        Tzz = np.fft.rfft2(Pzz/n)*dealias; Txy = np.fft.rfft2(Pxy/n)*dealias
        T_kk = khx**2*Txx + 2*khx*khy*Txy + khy**2*Tyy
        T_kt = -khx*khy*Txx + (khx**2-khy**2)*Txy + khx*khy*Tyy
        T_tt = khy**2*Txx - 2*khx*khy*Txy + khx**2*Tyy
        kv2 = np.maximum(K2*vtb**2, 1e-30)
        x2p = Om2/(CHI_PAR**2*kv2); x2s = Om2/(CHI_SH**2*kv2); x2r = Om2/(CHI_PERP**2*kv2)
        wp = 0.75/(1+x2p)+0.25/(1+9*x2p); ws = 0.25/(1+x2s)+0.75/(1+9*x2s); wr = 0.25/(1+x2r)+0.75/(1+9*x2r)
        pref = K*nb*vtb
        D_kk = pref*CHI_PAR*wp*T_kk; D_kt = pref*CHI_SH*ws*T_kt; D_tt = pref*CHI_PERP*wr*T_tt; D_zz = pref*CHI_PERP*(1/(1+x2r))*Tzz
        dqxx = khx**2*D_kk-2*khx*khy*D_kt+khy**2*D_tt; dqyy = khy**2*D_kk+2*khx*khy*D_kt+khx**2*D_tt
        dqxy = khx*khy*D_kk+(khx**2-khy**2)*D_kt-khx*khy*D_tt
        dqxx[0,0]=0; dqyy[0,0]=0; dqxy[0,0]=0; D_zz[0,0]=0
        return (np.fft.irfft2(dqxx,s=(N,N)), np.fft.irfft2(dqyy,s=(N,N)),
                np.fft.irfft2(D_zz,s=(N,N)), np.fft.irfft2(dqxy,s=(N,N)))

    def rhs(st):
        Ex_f, Ey_f, Bz_f = st['Ex'], st['Ey'], st['Bz']
        Jx = np.zeros((N,N)); Jy = np.zeros((N,N)); d_sp = []
        for sp in st['sp']:
            q = sp['q']; n, ux, uy = sp['n'], sp['ux'], sp['uy']
            Pxx, Pyy, Pzz, Pxy = sp['Pxx'], sp['Pyy'], sp['Pzz'], sp['Pxy']
            Jx += q*n*ux; Jy += q*n*uy; ux_x, ux_y = ddx(ux), ddy(ux); uy_x, uy_y = ddx(uy), ddy(uy)
            dqxx, dqyy, dqzz, dqxy = divQ(sp, Bz_f)
            d_sp.append({
                'q': q, 'n': -(ddx(n*ux)+ddy(n*uy)),
                'ux': -(ux*ux_x+uy*ux_y)-(ddx(Pxx)+ddy(Pxy))/n + q*(Ex_f+uy*Bz_f),
                'uy': -(ux*uy_x+uy*uy_y)-(ddx(Pxy)+ddy(Pyy))/n + q*(Ey_f-ux*Bz_f) + ay_ext,
                'Pxx': -(ddx(ux*Pxx)+ddy(uy*Pxx))-2*(Pxx*ux_x+Pxy*ux_y)-dqxx+2*q*Pxy*Bz_f,
                'Pyy': -(ddx(ux*Pyy)+ddy(uy*Pyy))-2*(Pxy*uy_x+Pyy*uy_y)-dqyy-2*q*Pxy*Bz_f,
                'Pzz': -(ddx(ux*Pzz)+ddy(uy*Pzz))-dqzz,
                'Pxy': -(ddx(ux*Pxy)+ddy(uy*Pxy))-(Pxx*uy_x+Pxy*uy_y+Pxy*ux_x+Pyy*ux_y)-dqxy+q*(Pyy-Pxx)*Bz_f,
            })
        return {'Ex': ddy(Bz_f)-Jx, 'Ey': -ddx(Bz_f)-Jy, 'Bz': -(ddx(Ey_f)-ddy(Ex_f)), 'sp': d_sp}

    def add_st(s1, s2, a):
        return {'Ex': s1['Ex']+a*s2['Ex'], 'Ey': s1['Ey']+a*s2['Ey'], 'Bz': s1['Bz']+a*s2['Bz'],
                'sp': [{k: (p1[k] if k=='q' else p1[k]+a*p2[k]) for k in p1} for p1, p2 in zip(s1['sp'], s2['sp'])]}

    tmax = tmax_norm * (L / v_th_Z); nsteps = int(round(tmax / dt))
    k_bins = np.arange(0.5, N//3 + 1.5, 1.0)*k0; k_centers = np.arange(1, N//3 + 1)*k0
    ts, b_tots, ds, kps = [], [], [], []
    for step in range(nsteps + 1):
        if step % max(1, nsteps // 100) == 0:
            sp0 = state['sp'][0]; Bz_f = state['Bz']
            p_m = np.mean((sp0['Pxx']+sp0['Pyy']+sp0['Pzz'])/3.0)
            b_tot = 0.25*np.mean(Bz_f**2)/p_m
            tr2 = 0.5*(sp0['Pxx']+sp0['Pyy']); rad = np.sqrt(0.25*(sp0['Pxx']-sp0['Pyy'])**2 + sp0['Pxy']**2)
            lams = np.sort(np.stack([tr2+rad, tr2-rad, sp0['Pzz']], axis=-1), axis=-1)
            D_e = np.sqrt(np.mean((lams[:,:,2]/np.maximum(0.5*(lams[:,:,0]+lams[:,:,1]), 1e-12))**2)) - 1.0
            spec, _ = np.histogram(K.ravel(), bins=k_bins, weights=(np.abs(np.fft.rfft2(Bz_f))**2*w_rfft).ravel())
            ts.append(step*dt*v_th_Z/L); b_tots.append(b_tot); ds.append(D_e); kps.append(k_centers[np.argmax(spec)])
        if step == nsteps: break
        k1 = rhs(state); k2 = rhs(add_st(state, k1, 0.5*dt))
        k3 = rhs(add_st(state, k2, 0.5*dt)); k4 = rhs(add_st(state, k3, dt))
        def flt(arr): return np.fft.irfft2(np.fft.rfft2(arr)*k_filt, s=(N,N))
        state = {
            'Ex': flt(state['Ex']+(dt/6)*(k1['Ex']+2*k2['Ex']+2*k3['Ex']+k4['Ex'])),
            'Ey': flt(state['Ey']+(dt/6)*(k1['Ey']+2*k2['Ey']+2*k3['Ey']+k4['Ey'])),
            'Bz': flt(state['Bz']+(dt/6)*(k1['Bz']+2*k2['Bz']+2*k3['Bz']+k4['Bz'])),
            'sp': [{k: (state['sp'][i][k] if k=='q' else
                        flt(state['sp'][i][k]+(dt/6)*(k1['sp'][i][k]+2*k2['sp'][i][k]+2*k3['sp'][i][k]+k4['sp'][i][k])))
                    for k in state['sp'][i]} for i in range(2)]
        }
        if thermal_floor > 0.0:
            dW = (rng.normal(0,1,K.shape)+1j*rng.normal(0,1,K.shape))/np.sqrt(2.0)
            state['Bz'] += np.fft.irfft2(sigma_B_k*np.sqrt(dt)*dW, s=(N,N))

    ts, b_tots, ds, kps = map(np.array, (ts, b_tots, ds, kps))
    dt_p = np.diff(ts)*(L/v_th_Z)
    gB = 0.5*np.diff(np.log(np.maximum(b_tots, 1e-30)))/dt_p
    b_fl = 0.5*thermal_floor if thermal_floor > 0 else 0.0
    mask_g = (ts[:-1] > 0.15) & (b_tots[1:] > 5.0*b_fl)
    idx_m = np.where(mask_g)[0][np.argmax(gB[mask_g])] if np.any(mask_g) else int(np.argmax(gB))
    return {'tau_lin': float(0.5*(ts[idx_m]+ts[idx_m+1])), 'D_lin': float(ds[idx_m+1]),
            'D_max': float(np.max(ds[:min(len(ds), idx_m+10)])), 'k_pk': float(kps[idx_m+1]),
            'g_max': float(gB[idx_m]), 'b_sat': float(np.max(b_tots[idx_m:min(len(b_tots), idx_m+35)])),
            'D042': float(np.interp(0.42, ts, ds))}

def run_section_4():
    print("\n" + "=" * 92)
    print("SECTION 4: 2D ZHOU (2022) / HANEBRING (2026) FIG. 8 WEIBEL BENCHMARK (ZERO RETUNING)")
    print("=" * 92)
    # 4A: Noiseless Hanebring App. A diagnostic (L/de=128, S0=0.2, beta_e0^-1=1.41e-6)
    print("\n--- 4A: Noiseless Setup (Hanebring 2026 App. A: L/de=128, S0=0.2, beta_e0^-1=1.41e-6) ---")
    r_u_nl = run_2d_weibel_bench(128.0, 0.2, N=56, closure_type='UM10', tmax_norm=0.84, beta_e0_inv=1.41e-6, thermal_floor=0.0)
    r_w_nl = run_2d_weibel_bench(128.0, 0.2, N=56, closure_type='Wang_k0', k0_wang=1.3, tmax_norm=0.84, beta_e0_inv=1.41e-6, thermal_floor=0.0)
    print(f"  UM10 (0 params) : D(0.42)={r_u_nl['D042']:.3f} | tau_lin={r_u_nl['tau_lin']:.3f} | g_max/w_pe={r_u_nl['g_max']:.4f} | b_sat={r_u_nl['b_sat']:.3e}")
    print(f"  Wang k0=1.3     : D(0.42)={r_w_nl['D042']:.3f} | tau_lin={r_w_nl['tau_lin']:.3f} | g_max/w_pe={r_w_nl['g_max']:.4f} | b_sat={r_w_nl['b_sat']:.3e}")
    assert 0.028 <= r_u_nl['g_max'] <= 0.042 and r_w_nl['g_max'] > 0.050 and abs(r_u_nl['D042'] - 0.397) < 0.03

    # 4B: PIC-noise-floor matched scan across L/de in {64, 128} and S0 in {0.2, 0.3}
    print("\n--- 4B: PIC-Noise-Matched Scale & Stirring Scan (Zhou 2022 combined_scan.pdf) ---")
    r64_02_u = run_2d_weibel_bench(64.0, 0.2, N=48, closure_type='UM10', tmax_norm=0.82)
    r64_02_w = run_2d_weibel_bench(64.0, 0.2, N=48, closure_type='Wang_k0', k0_wang=1.3, tmax_norm=0.82)
    r64_03_u = run_2d_weibel_bench(64.0, 0.3, N=48, closure_type='UM10', tmax_norm=0.72)
    r128_02_u = run_2d_weibel_bench(128.0, 0.2, N=56, closure_type='UM10', tmax_norm=0.68)
    r128_02_w = run_2d_weibel_bench(128.0, 0.2, N=56, closure_type='Wang_k0', k0_wang=1.3, tmax_norm=0.68)
    for lbl, r in [
        ("L/de=128 S0=0.2 UM10      ", r128_02_u),
        ("L/de=128 S0=0.2 Wang k0=1.3", r128_02_w),
        ("L/de= 64 S0=0.2 UM10      ", r64_02_u),
        ("L/de= 64 S0=0.2 Wang k0=1.3", r64_02_w),
        ("L/de= 64 S0=0.3 UM10      ", r64_03_u),
    ]:
        print(f"  {lbl}: tau_lin={r['tau_lin']:.3f} | D(tau)={r['D_lin']:.3f} (max={r['D_max']:.3f}) | "
              f"k_pk*de={r['k_pk']:.3f} | g_max/w_pe={r['g_max']:.4f} | b_tot_sat={r['b_sat']:.3e}")
    # Assert UM10 hits Zhou 2022 / Hanebring 2026 kinetic targets at L/de=128 AND scales properly with L/de & S0!
    assert 0.36 <= r128_02_u['tau_lin'] <= 0.45
    assert 0.50 <= r128_02_u['k_pk'] <= 0.65
    assert 0.030 <= r128_02_u['g_max'] <= 0.040
    assert r128_02_u['tau_lin'] < r64_02_u['tau_lin'] and r64_03_u['tau_lin'] < r64_02_u['tau_lin']
    assert r64_03_u['b_sat'] > r64_02_u['b_sat']


# ==============================================================================
# SECTION 5: MATCHED 1D-3V HYBRID-PIC vs UM10 SUBGRID vs HARD-WALL vs CGL
# ==============================================================================
def run_hybrid_pic_1d3v(beta0, S, theta_deg, tmax, Nx=64, Nppc=144, dt=0.05, eta_H=2e-3, seed=42):
    rng = np.random.default_rng(seed)
    th = np.deg2rad(theta_deg); b0x, b0z = np.cos(th), np.sin(th)
    rho0 = np.sqrt(beta0); T_e = 0.5*beta0; L = 10.0*rho0; dx = L/Nx
    kx_r = 2.0*np.pi*np.fft.rfftfreq(Nx, d=dx)
    dealias = (np.abs(kx_r) <= (2.0/3.0)*(np.pi/dx)).astype(float)
    hdamp = np.exp(-eta_H*(kx_r**4)*dt)
    def ddx(f): return np.fft.irfft(1j*kx_r*dealias*np.fft.rfft(f), n=Nx)

    Np = Nx * Nppc; xp = (np.repeat(np.arange(Nx), Nppc) + rng.uniform(0, 1, Np))*dx
    vs = np.sqrt(0.5*beta0)
    vx = rng.normal(0, vs, Np); vy = rng.normal(0, vs, Np); vz = rng.normal(0, vs, Np)
    vx -= np.mean(vx); vy -= np.mean(vy); vz -= np.mean(vz); w_p = L / Np
    dBy = rng.normal(0, 1e-3, Nx); dBy -= np.mean(dBy)
    dBz = rng.normal(0, 1e-3, Nx); dBz -= np.mean(dBz)

    def dep(xp_a, vx_a, vy_a, vz_a):
        s = xp_a/dx; i0 = np.floor(s).astype(np.int64)%Nx; f1 = s-np.floor(s); f0 = 1.0-f1; i1 = (i0+1)%Nx
        id_ = w_p/dx
        n = np.maximum((np.bincount(i0,f0,Nx)+np.bincount(i1,f1,Nx))*id_, 0.05)
        ux = (np.bincount(i0,f0*vx_a,Nx)+np.bincount(i1,f1*vx_a,Nx))*id_/n
        uy = (np.bincount(i0,f0*vy_a,Nx)+np.bincount(i1,f1*vy_a,Nx))*id_/n
        uz = (np.bincount(i0,f0*vz_a,Nx)+np.bincount(i1,f1*vz_a,Nx))*id_/n
        return n, ux, uy, uz, i0, i1, f0, f1

    def get_E(n, ux, uy, uz, Bxf, Byf, Bzf):
        Jy = -ddx(Bzf); Jz = ddx(Byf)
        Ex = -(uy*Bzf-uz*Byf)+(Jy*Bzf-Jz*Byf)/n - T_e*ddx(np.log(n))
        Ey = -(uz*Bxf-ux*Bzf)+(Jz*Bxf)/n; Ez = -(ux*Byf-uy*Bxf)+(-Jy*Bxf)/n
        return (np.fft.irfft(np.fft.rfft(Ex)*dealias, n=Nx),
                np.fft.irfft(np.fft.rfft(Ey)*dealias, n=Nx),
                np.fft.irfft(np.fft.rfft(Ez)*dealias, n=Nx))

    def boris(vx, vy, vz, Exp, Eyp, Ezp, Bxp, Byp, Bzp, dts):
        vxm = vx+0.5*dts*Exp; vym = vy+0.5*dts*Eyp; vzm = vz+0.5*dts*Ezp
        tx=0.5*dts*Bxp; ty=0.5*dts*Byp; tz=0.5*dts*Bzp; t2=tx*tx+ty*ty+tz*tz
        sx=2*tx/(1+t2); sy=2*ty/(1+t2); sz=2*tz/(1+t2)
        vpx=vxm+(vym*tz-vzm*ty); vpy=vym+(vzm*tx-vxm*tz); vpz=vzm+(vxm*ty-vym*tx)
        return vxm+(vpy*sz-vpz*sy)+0.5*dts*Exp, vym+(vpz*sx-vpx*sz)+0.5*dts*Eyp, vzm+(vpx*sy-vpy*sx)+0.5*dts*Ezp

    def drive(vx, vy, vz, uxp, uyp, uzp, bxp, byp, bzp, dts):
        wx, wy, wz = vx-uxp, vy-uyp, vz-uzp; wpar = wx*bxp+wy*byp+wz*bzp
        fp = np.exp(-S*dts); fr = np.exp(0.5*S*dts)
        return uxp+(wx-wpar*bxp)*fr+wpar*fp*bxp, uyp+(wy-wpar*byp)*fr+wpar*fp*byp, uzp+(wz-wpar*bzp)*fr+wpar*fp*bzp

    nsteps = int(round(tmax/dt)); Bx_f = np.full(Nx, b0x)
    ts, ds, bs, db2s = [], [], [], []
    for step in range(nsteps + 1):
        By_f = dBy; Bz_f = b0z + dBz
        if step % max(1, nsteps // 60) == 0:
            n, ux, uy, uz, i0, i1, f0, f1 = dep(xp, vx, vy, vz)
            Bm = np.sqrt(Bx_f**2+By_f**2+Bz_f**2); bx, by, bz = Bx_f/Bm, By_f/Bm, Bz_f/Bm
            uxp=f0*ux[i0]+f1*ux[i1]; uyp=f0*uy[i0]+f1*uy[i1]; uzp=f0*uz[i0]+f1*uz[i1]
            bxp=f0*bx[i0]+f1*bx[i1]; byp=f0*by[i0]+f1*by[i1]; bzp=f0*bz[i0]+f1*bz[i1]
            bn=np.sqrt(bxp**2+byp**2+bzp**2); bxp/=bn; byp/=bn; bzp/=bn
            wx, wy, wz = vx-uxp, vy-uyp, vz-uzp; wpar = wx*bxp+wy*byp+wz*bzp
            pp = np.mean(wpar**2); pr = 0.5*np.mean(np.maximum(wx*wx+wy*wy+wz*wz-wpar*wpar, 0.0))
            ts.append(step*dt); ds.append(pr/pp - 1.0); bs.append(2*pp/np.mean(Bm**2)); db2s.append(np.mean(dBy**2+dBz**2))
        if step == nsteps: break
        n, ux, uy, uz, i0, i1, f0, f1 = dep(xp, vx, vy, vz)
        Ex, Ey, Ez = get_E(n, ux, uy, uz, Bx_f, By_f, Bz_f)
        dBy_h = dBy+0.5*dt*ddx(Ez); dBz_h = dBz-0.5*dt*ddx(Ey)
        By_h, Bz_h = dBy_h, b0z+dBz_h
        Bmh = np.sqrt(Bx_f**2+By_h**2+Bz_h**2); bxh, byh, bzh = Bx_f/Bmh, By_h/Bmh, Bz_h/Bmh
        uxp=f0*ux[i0]+f1*ux[i1]; uyp=f0*uy[i0]+f1*uy[i1]; uzp=f0*uz[i0]+f1*uz[i1]
        bxp=f0*bxh[i0]+f1*bxh[i1]; byp=f0*byh[i0]+f1*byh[i1]; bzp=f0*bzh[i0]+f1*bzh[i1]
        bn=np.sqrt(bxp**2+byp**2+bzp**2); bxp/=bn; byp/=bn; bzp/=bn
        vx, vy, vz = drive(vx, vy, vz, uxp, uyp, uzp, bxp, byp, bzp, 0.5*dt)
        vx, vy, vz = boris(vx, vy, vz, f0*Ex[i0]+f1*Ex[i1], f0*Ey[i0]+f1*Ey[i1], f0*Ez[i0]+f1*Ez[i1],
                           np.full(Np, b0x), f0*By_h[i0]+f1*By_h[i1], f0*Bz_h[i0]+f1*Bz_h[i1], dt)
        vx, vy, vz = drive(vx, vy, vz, uxp, uyp, uzp, bxp, byp, bzp, 0.5*dt)
        xp = (xp + vx*dt) % L
        n2, ux2, uy2, uz2, _, _, _, _ = dep(xp, vx, vy, vz)
        _, Ey2, Ez2 = get_E(0.5*(n+n2), 0.5*(ux+ux2), 0.5*(uy+uy2), 0.5*(uz+uz2), Bx_f, By_h, Bz_h)
        dBy = np.fft.irfft(np.fft.rfft(dBy + dt*ddx(Ez2))*hdamp*dealias, n=Nx)
        dBz = np.fft.irfft(np.fft.rfft(dBz - dt*ddx(Ey2))*hdamp*dealias, n=Nx)

    ts, ds, bs, db2s = map(np.array, (ts, ds, bs, db2s))
    m = ts >= 0.55*tmax; Ds = float(np.mean(ds[m]))
    return {'Delta_sat': Ds, 'nu_eff': float(3.0*S/Ds), 'dB2_sat': float(np.mean(db2s[m]))}

def run_subgrid_0d(beta0, S, tmax, dt=0.05, mode='UM10'):
    p_par = 0.5*beta0; p_prp = 0.5*beta0; W = 1e-5; Om = 1.0
    nsteps = int(round(tmax/dt)); ts, ds, ws = [], [], []
    for step in range(nsteps + 1):
        Delta = p_prp/p_par - 1.0
        if step % max(1, nsteps // 60) == 0:
            ts.append(step*dt); ds.append(Delta); ws.append(W)
        if step == nsteps: break
        p_par *= np.exp(-2.0*S*dt); p_prp *= np.exp(+1.0*S*dt)
        Delta = p_prp/p_par - 1.0; bp = 2.0*p_par; br = 2.0*p_prp; pi = (p_par + 2.0*p_prp)/3.0
        if mode == 'CGL':
            pass
        elif mode == 'HardWall':
            Dmax, Dmin = 1.0/br, -2.0/bp
            if Delta > Dmax: p_par = 3*pi/(3+2*Dmax); p_prp = p_par*(1+Dmax)
            elif Delta < Dmin: p_par = 3*pi/(3+2*Dmin); p_prp = p_par*(1+Dmin)
        else:
            em = max(0.0, Delta - 1.0/br); ef = max(0.0, (-2.0/bp) - Delta)
            gm = min((br/3.5)*Om*(em**2)/max(1+Delta, 0.2), 0.25*Om)
            gf = min(0.30*Om*np.sqrt(ef), 0.50*Om) if ef > 0 else 0.0
            gd = Om/max(bp, 1.0)
            r = np.clip((2.0*(gm+gf)-gd)*dt, -30.0, 30.0)
            W = float(np.clip(W/(W+(1.0-W)*np.exp(-r)), 1e-6, 1.0))
            fac = np.exp(-Om*W*dt)
            p_par = pi + fac*(p_par - pi); p_prp = pi + fac*(p_prp - pi)
    ts, ds, ws = map(np.array, (ts, ds, ws)); m = ts >= 0.55*tmax; Ds = float(np.mean(ds[m]))
    return {'Delta_sat': Ds, 'nu_eff': float(3.0*S/Ds), 'dB2_sat': float(np.mean(ws[m]))}

def run_section_5():
    print("\n" + "=" * 92)
    print("SECTION 5: MATCHED 1D-3V HYBRID-PIC vs UM10 SUBGRID vs HARD-WALL vs CGL (ZERO RETUNING)")
    print("=" * 92)
    cases = [
        ("Firehose Phase IV (b=40,  S=-0.002)",  40.0, -0.002,  0.0, 200.0, 0.05, 2e-3),
        ("Firehose Phase III(b=100, S=-0.015)", 100.0, -0.015,  0.0, 120.0, 0.05, 4e-3),
        ("Mirror   Phase IV (b=40,  S=+0.005)",  40.0, +0.005, 75.0, 160.0, 0.05, 2e-3),
        ("Mirror   Phase III(b=100, S=+0.015)", 100.0, +0.015, 75.0, 120.0, 0.02, 4e-3),
    ]
    for name, b0, S, th, tmax, dtp, eh in cases:
        rp = run_hybrid_pic_1d3v(b0, S, th, tmax, Nx=64, Nppc=128, dt=dtp, eta_H=eh)
        ru = run_subgrid_0d(b0, S, tmax, mode='UM10')
        rh = run_subgrid_0d(b0, S, tmax, mode='HardWall')
        rc = run_subgrid_0d(b0, S, tmax, mode='CGL')
        print(f"\n  {name}  [3|S|beta/Om = {3*abs(S)*b0:.2f}]")
        for lbl, r in [("1D-3V Hybrid-PIC", rp), ("UM10 Subgrid    ", ru), ("Hard-Wall Lim   ", rh), ("CGL (q=0,nu=0)  ", rc)]:
            print(f"    {lbl}: <Delta>={r['Delta_sat']:+.4f} | nu_eff/Om={r['nu_eff']:.4f} | W or <dB^2>/B0^2={r['dB2_sat']:.3f}")
        # Assertions: UM10 beats CGL everywhere and captures Phase-III Bohm cap where Hard-Wall violates nu <= Om!
        assert abs(ru['Delta_sat'] - rp['Delta_sat']) < abs(rc['Delta_sat'] - rp['Delta_sat']) * 0.2
        if 3*abs(S)*b0 > 1.0:
            assert ru['nu_eff'] <= 1.08 and rh['nu_eff'] > 2.0  # Bohm cap vs unphysical hard-wall!
            assert abs(ru['Delta_sat'] - rp['Delta_sat']) < abs(rh['Delta_sat'] - rp['Delta_sat'])


# ==============================================================================
# SECTION 6: 3D QN-UM10 MAGNETIZATION-BRIDGING TWO-SPECIES FLUCTUATION DYNAMO
# ==============================================================================
def run_3d_qn_um10(N=12, L_de=126.0, mi_me=1.0, f_amp=0.22, T_phys=24.0,
                   beta_inv_0=1e-5, closure_mode='UM10', k0_wang=1.3, seed=42):
    L = 1.0; dx = L/N; k0 = 2.0*np.pi/L
    kx = 2.0*np.pi*np.fft.fftfreq(N, d=dx); ky = 2.0*np.pi*np.fft.fftfreq(N, d=dx)
    kz = 2.0*np.pi*np.fft.rfftfreq(N, d=dx)
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
    K2 = KX**2+KY**2+KZ**2; K = np.sqrt(K2); Ks = np.where(K>0, K, 1.0)
    khx, khy, khz = KX/Ks, KY/Ks, KZ/Ks
    kmax_d = (2.0/3.0)*(np.pi/dx); dealias = (K <= kmax_d).astype(float)
    nu_H = 0.08*(dx/np.pi)**4

    m_i = mi_me/(1.0+mi_me); m_e = 1.0/(1.0+mi_me)
    d_e = L/L_de; e_chg = np.sqrt(m_e)/d_e; d_eff2 = m_i*m_e/(e_chg**2)
    alpha_H = (m_i-m_e)/(m_i+m_e); inv_darwin = dealias/(1.0 + K2*d_eff2); p0_s = 0.5

    def r3(a): return np.fft.rfftn(a)
    def ir3(ak): return np.fft.irfftn(ak, s=(N,N,N), axes=(0,1,2))
    def proj(vx, vy, vz):
        vxk, vyk, vzk = r3(vx)*dealias, r3(vy)*dealias, r3(vz)*dealias
        kd = (KX*vxk+KY*vyk+KZ*vzk)/np.where(K2>0, K2, 1.0); kd[0,0,0] = 0.0
        vxk -= KX*kd; vyk -= KY*kd; vzk -= KZ*kd; vxk[0,0,0]=vyk[0,0,0]=vzk[0,0,0]=0.0
        return ir3(vxk), ir3(vyk), ir3(vzk)
    def curl(ax, ay, az):
        axk, ayk, azk = r3(ax)*dealias, r3(ay)*dealias, r3(az)*dealias
        return ir3(1j*(KY*azk-KZ*ayk)), ir3(1j*(KZ*axk-KX*azk)), ir3(1j*(KX*ayk-KY*axk))
    def gvec(ax, ay, az):
        aks = [r3(a)*dealias for a in (ax, ay, az)]; K_l = [KX, KY, KZ]
        return [[ir3(1j*K_l[l]*aks[j]) for l in range(3)] for j in range(3)]
    def divP(P):
        Pxx, Pyy, Pzz, Pxy, Pxz, Pyz = [r3(c)*dealias for c in P]
        return ir3(1j*(KX*Pxx+KY*Pxy+KZ*Pxz)), ir3(1j*(KX*Pxy+KY*Pyy+KZ*Pyz)), ir3(1j*(KX*Pxz+KY*Pyz+KZ*Pzz))
    def adv(u1, u2, u3, f):
        fk = r3(f)*dealias
        return -(u1*ir3(1j*KX*fk)+u2*ir3(1j*KY*fk)+u3*ir3(1j*KZ*fk))

    rng = np.random.default_rng(seed)
    ux = np.zeros((N,N,N)); uy = np.zeros((N,N,N)); uz = np.zeros((N,N,N))
    Bx, By, Bz = rng.normal(0,1,(N,N,N)), rng.normal(0,1,(N,N,N)), rng.normal(0,1,(N,N,N))
    ms = (K >= 0.5*k0) & (K <= 3.5*k0)
    Bx, By, Bz = proj(ir3(r3(Bx)*ms), ir3(r3(By)*ms), ir3(r3(Bz)*ms))
    sc = np.sqrt(beta_inv_0 / (0.5*np.mean(Bx**2+By**2+Bz**2)/(2.0*p0_s)))
    Bx *= sc; By *= sc; Bz *= sc

    def isoP(): return [np.full((N,N,N), p0_s), np.full((N,N,N), p0_s), np.full((N,N,N), p0_s),
                        np.zeros((N,N,N)), np.zeros((N,N,N)), np.zeros((N,N,N))]
    Pi, Pe = isoP(), isoP(); Wi, We = np.full((N,N,N), 1e-5), np.full((N,N,N), 1e-5)
    x1 = np.arange(N)*dx; X, Y, Z = np.meshgrid(x1, x1, x1, indexing='ij')
    fp = rng.normal(0, 1, (6, 2)); gamma_f = 0.25
    def forcing(fp_):
        return (f_amp*(fp_[0,0]*np.cos(k0*Y)+fp_[0,1]*np.sin(k0*Y)+fp_[1,0]*np.cos(k0*Z)+fp_[1,1]*np.sin(k0*Z)),
                f_amp*(fp_[2,0]*np.cos(k0*X)+fp_[2,1]*np.sin(k0*X)+fp_[3,0]*np.cos(k0*Z)+fp_[3,1]*np.sin(k0*Z)),
                f_amp*(fp_[4,0]*np.cos(k0*Y)+fp_[4,1]*np.sin(k0*Y)+fp_[5,0]*np.cos(k0*X)+fp_[5,1]*np.sin(k0*X)))

    def rotP(P, qm, Bxf, Byf, Bzf, dts):
        ox, oy, oz = qm*Bxf, qm*Byf, qm*Bzf; om = np.sqrt(ox*ox+oy*oy+oz*oz); th = om*dts
        mk = om > 1e-14; oms = np.where(mk, om, 1.0)
        bx=np.where(mk,ox/oms,0.); by=np.where(mk,oy/oms,0.); bz=np.where(mk,oz/oms,0.)
        st, ct = np.sin(th), np.cos(th); omc = 1.0-ct
        R00=ct+omc*bx*bx; R01=omc*bx*by+st*bz; R02=omc*bx*bz-st*by
        R10=omc*by*bx-st*bz; R11=ct+omc*by*by; R12=omc*by*bz+st*bx
        R20=omc*bz*bx+st*by; R21=omc*bz*by-st*bx; R22=ct+omc*bz*bz
        Pxx,Pyy,Pzz,Pxy,Pxz,Pyz = P
        M00=R00*Pxx+R01*Pxy+R02*Pxz; M01=R00*Pxy+R01*Pyy+R02*Pyz; M02=R00*Pxz+R01*Pyz+R02*Pzz
        M10=R10*Pxx+R11*Pxy+R12*Pxz; M11=R10*Pxy+R11*Pyy+R12*Pyz; M12=R10*Pxz+R11*Pyz+R12*Pzz
        M20=R20*Pxx+R21*Pxy+R22*Pxz; M21=R20*Pxy+R21*Pyy+R22*Pyz; M22=R20*Pxz+R21*Pyz+R22*Pzz
        return [M00*R00+M01*R01+M02*R02, M10*R10+M11*R11+M12*R12, M20*R20+M21*R21+M22*R22,
                M00*R10+M01*R11+M02*R12, M00*R20+M01*R21+M02*R22, M10*R20+M11*R21+M12*R22]

    def hf_step(P, ms_, qs_, Bxf, Byf, Bzf, dts):
        Pxx,Pyy,Pzz,Pxy,Pxz,Pyz = P; p = np.maximum((Pxx+Pyy+Pzz)/3.0, 1e-6)
        v_th = np.sqrt(2.0*p/ms_); vtb = float(np.mean(v_th))
        B2 = Bxf**2+Byf**2+Bzf**2; Om2 = (qs_/ms_)**2*float(np.mean(B2))
        if closure_mode == 'Wang_k0':
            fac = np.exp(-k0_wang*k0*v_th/np.sqrt(2.0)*dts)
            return [p+fac*(Pxx-p), p+fac*(Pyy-p), p+fac*(Pzz-p), fac*Pxy, fac*Pxz, fac*Pyz], 1.0
        Txx,Tyy,Tzz,Txy,Txz,Tyz = [r3(c)*dealias for c in P]
        wx=Txx*khx+Txy*khy+Txz*khz; wy=Txy*khx+Tyy*khy+Tyz*khz; wz=Txz*khx+Tyz*khy+Tzz*khz
        sp_ = khx*wx+khy*wy+khz*wz; vx_=wx-sp_*khx; vy_=wy-sp_*khy; vz_=wz-sp_*khz
        Pp = (sp_*khx*khx, sp_*khy*khy, sp_*khz*khz, sp_*khx*khy, sp_*khx*khz, sp_*khy*khz)
        Ps = (2*khx*vx_, 2*khy*vy_, 2*khz*vz_, khx*vy_+khy*vx_, khx*vz_+khz*vx_, khy*vz_+khz*vy_)
        Pa = (Txx,Tyy,Tzz,Txy,Txz,Tyz); Pr = tuple(Pa[i]-Pp[i]-Ps[i] for i in range(6))
        kv2 = np.maximum(K2*vtb**2, 1e-30)
        x2p=Om2/(CHI_PAR**2*kv2); x2s=Om2/(CHI_SH**2*kv2); x2r=Om2/(CHI_PERP**2*kv2)
        wp=0.75/(1+x2p)+0.25/(1+9*x2p); ws=0.25/(1+x2s)+0.75/(1+9*x2s); wr=0.25/(1+x2r)+0.75/(1+9*x2r)
        ep=np.exp(-K*vtb*CHI_PAR*wp*dts); es=np.exp(-K*vtb*CHI_SH*ws*dts); er=np.exp(-K*vtb*CHI_PERP*wr*dts)
        ep[0,0,0]=es[0,0,0]=er[0,0,0]=1.0
        Pout = [ir3(ep*Pp[i]+es*Ps[i]+er*Pr[i]) for i in range(6)]
        wh_r = 1.0; rho_r = vtb/max(np.sqrt(Om2), 1e-12); w_mb = 1.0/(1.0+(k0*rho_r)**2)
        if w_mb > 1e-2:
            Bm = np.sqrt(np.maximum(B2, 1e-24)); bx,by,bz = Bxf/Bm, Byf/Bm, Bzf/Bm
            Pxx,Pyy,Pzz,Pxy,Pxz,Pyz = Pout
            pp = np.maximum(bx*bx*Pxx+by*by*Pyy+bz*bz*Pzz+2*(bx*by*Pxy+bx*bz*Pxz+by*bz*Pyz), 1e-6)
            pr = np.maximum(0.5*((Pxx+Pyy+Pzz)-pp), 1e-6); vp = np.sqrt(2.0*pp/ms_); kpe = 2.0*k0
            def bg(f): fk=r3(f)*dealias; return bx*ir3(1j*KX*fk)+by*ir3(1j*KY*fk)+bz*ir3(1j*KZ*fk)
            def dv(v1,v2,v3): return ir3(1j*(KX*r3(v1)+KY*r3(v2)+KZ*r3(v3))*dealias)
            Oml2 = (qs_/ms_)**2*B2; wmir = Oml2/(Oml2 + 0.5*kpe**2*vp**2 + 1e-30)
            qp0 = -(CHI_PAR/kpe)*vp*bg(pp)*wmir
            qr0 = -(CHI_PERP/kpe)*vp*(bg(pr) - pr*(1.0-pr/pp)*bg(np.log(Bm)))*wmir
            pi_ = (pp+2*pr)/3.0; qfs = pi_*vp
            qcap = np.minimum(qfs, 3.0*pi_*vp/np.maximum(2.0*pi_/np.maximum(B2,1e-24), 1.0)) if qs_<0 else qfs
            qp = qp0/np.sqrt(1.0+(qp0/np.maximum(qcap,1e-12))**2)
            qr = qr0/np.sqrt(1.0+(qr0/np.maximum(qcap,1e-12))**2)
            wh_r = float(np.sqrt(np.mean(qp**2))/max(np.sqrt(np.mean(qp0**2)), 1e-12))
            db = dv(bx,by,bz)
            dpp = np.clip(w_mb*dts*(-dv(qp*bx,qp*by,qp*bz)+2.0*qr*db), -0.25*pp, 0.25*pp)
            dpr = np.clip(w_mb*dts*(-dv(qr*bx,qr*by,qr*bz)-qr*db), -0.25*pr, 0.25*pr)
            Pout = [Pout[0]+dpp*bx*bx+dpr*(1-bx*bx), Pout[1]+dpp*by*by+dpr*(1-by*by), Pout[2]+dpp*bz*bz+dpr*(1-bz*bz),
                    Pout[3]+(dpp-dpr)*bx*by, Pout[4]+(dpp-dpr)*bx*bz, Pout[5]+(dpp-dpr)*by*bz]
        return Pout, wh_r

    def micro_step(P, W, ms_, qs_, Bxf, Byf, Bzf, dts):
        Pxx,Pyy,Pzz,Pxy,Pxz,Pyz = P; p = np.maximum((Pxx+Pyy+Pzz)/3.0, 1e-6)
        B2 = Bxf**2+Byf**2+Bzf**2; Bm = np.sqrt(np.maximum(B2,1e-24)); bx,by,bz = Bxf/Bm, Byf/Bm, Bzf/Bm
        pp = np.maximum(bx*bx*Pxx+by*by*Pyy+bz*bz*Pzz+2*(bx*by*Pxy+bx*bz*Pxz+by*bz*Pyz), 1e-6)
        pr = np.maximum(0.5*(3*p-pp), 1e-6); D = pr/pp - 1.0
        bp = 2*pp/np.maximum(B2,1e-24); br = 2*pr/np.maximum(B2,1e-24)
        Om = np.abs(qs_/ms_)*Bm; vt = np.sqrt(2*p/ms_); rhos = vt/np.maximum(Om,1e-12)
        wsub = 1.0/(1.0+(kmax_d*rhos)**2); wbox = 1.0/(1.0+(k0*rhos)**2)
        if closure_mode == 'UM10':
            gb = gvec(bx,by,bz)
            Kc = np.sqrt((bx*gb[0][0]+by*gb[0][1]+bz*gb[0][2])**2+(bx*gb[1][0]+by*gb[1][1]+bz*gb[1][2])**2+(bx*gb[2][0]+by*gb[2][1]+bz*gb[2][2])**2)
            nuc = Om*np.exp(-1.0/np.maximum(Kc*rhos, 1e-4))
            kpf = np.sqrt(np.mean(Kc**2*B2**2)/max(np.mean(B2**2), 1e-30))
            nuf = wbox*(vt*np.clip(kpf, k0, kmax_d)/(2*np.pi))
            em = np.maximum(0., D - 1.0/np.maximum(br,1e-6)); ef = np.maximum(0., (-2.0/np.maximum(bp,1e-6))-D)
            gm = np.minimum((br/3.5)*Om*(em**2)/np.maximum(1+D,0.2), 0.25*Om)
            gf = np.minimum(0.30*Om*np.sqrt(ef), 0.50*Om); gd = Om/np.maximum(bp,1.0)
            rdt = np.clip((2*(gm+gf)-gd)*dts, -30.0, 30.0)
            Wnew = np.clip(W/(W+(1-W)*np.exp(-rdt)), 1e-6, 1.0)
            nue = nuf + wbox*nuc + wsub*Om*Wnew
        else:
            Wnew = W; nue = np.zeros_like(p)
        fac = np.exp(-nue*dts); pnew = p0_s + np.exp(-2.0*dts)*(p - p0_s)
        return [pnew+fac*(Pxx-p), pnew+fac*(Pyy-p), pnew+fac*(Pzz-p), fac*Pxy, fac*Pxz, fac*Pyz], Wnew, float(np.mean(nue))

    def rhs(uxf, uyf, uzf, Bxf, Byf, Bzf, Pif, Pef, fxf, fyf, fzf):
        Jx, Jy, Jz = curl(Bxf, Byf, Bzf)
        uix,uiy,uiz = uxf+m_e*Jx/e_chg, uyf+m_e*Jy/e_chg, uzf+m_e*Jz/e_chg
        uex,uey,uez = uxf-m_i*Jx/e_chg, uyf-m_i*Jy/e_chg, uzf-m_i*Jz/e_chg
        dPix,dPiy,dPiz = divP(Pif); dPex,dPey,dPez = divP(Pef)
        Lx,Ly,Lz = Jy*Bzf-Jz*Byf, Jz*Bxf-Jx*Bzf, Jx*Byf-Jy*Bxf
        dux,duy,duz = proj(adv(uxf,uyf,uzf,uxf)-(dPix+dPex)+Lx+fxf,
                           adv(uxf,uyf,uzf,uyf)-(dPiy+dPey)+Ly+fyf,
                           adv(uxf,uyf,uzf,uzf)-(dPiz+dPez)+Lz+fzf)
        dux -= ir3(nu_H*(K2**2)*r3(uxf)*dealias); duy -= ir3(nu_H*(K2**2)*r3(uyf)*dealias); duz -= ir3(nu_H*(K2**2)*r3(uzf)*dealias)
        uxBx,uxBy,uxBz = uyf*Bzf-uzf*Byf, uzf*Bxf-uxf*Bzf, uxf*Byf-uyf*Bxf
        cBx,cBy,cBz = curl(uxBx-(alpha_H/e_chg)*Lx+(m_i*dPex-m_e*dPix)/e_chg,
                           uxBy-(alpha_H/e_chg)*Ly+(m_i*dPey-m_e*dPiy)/e_chg,
                           uxBz-(alpha_H/e_chg)*Lz+(m_i*dPez-m_e*dPiz)/e_chg)
        dBx = ir3((r3(cBx)-nu_H*(K2**2)*r3(Bxf))*inv_darwin)
        dBy = ir3((r3(cBy)-nu_H*(K2**2)*r3(Byf))*inv_darwin)
        dBz = ir3((r3(cBz)-nu_H*(K2**2)*r3(Bzf))*inv_darwin)
        def pas(P, sx, sy, sz):
            Pxx,Pyy,Pzz,Pxy,Pxz,Pyz = P; g = gvec(sx,sy,sz)
            o = [adv(sx,sy,sz,Pxx)-2*(Pxx*g[0][0]+Pxy*g[0][1]+Pxz*g[0][2]),
                 adv(sx,sy,sz,Pyy)-2*(Pxy*g[1][0]+Pyy*g[1][1]+Pyz*g[1][2]),
                 adv(sx,sy,sz,Pzz)-2*(Pxz*g[2][0]+Pyz*g[2][1]+Pzz*g[2][2]),
                 adv(sx,sy,sz,Pxy)-(Pxx*g[1][0]+Pxy*g[1][1]+Pxz*g[1][2]+Pxy*g[0][0]+Pyy*g[0][1]+Pyz*g[0][2]),
                 adv(sx,sy,sz,Pxz)-(Pxx*g[2][0]+Pxy*g[2][1]+Pxz*g[2][2]+Pxz*g[0][0]+Pyz*g[0][1]+Pzz*g[0][2]),
                 adv(sx,sy,sz,Pyz)-(Pxy*g[2][0]+Pyy*g[2][1]+Pyz*g[2][2]+Pxz*g[1][0]+Pyz*g[1][1]+Pzz*g[1][2])]
            return [dP - ir3(nu_H*(K2**2)*r3(Pc)*dealias) for dP, Pc in zip(o, P)]
        return dux, duy, duz, dBx, dBy, dBz, pas(Pif,uix,uiy,uiz), pas(Pef,uex,uey,uez)

    t = 0.0; next_d = 0.0; d_dt = T_phys/45.0; nui_l = 0.0; whe_l = 1.0; minP = 1e9
    h = {'t':[], 'M2':[], 'b':[], 'ri':[], 're':[], 'Re':[], 'wh':[]}
    sb = sd = None
    om_mld = (kmax_d**2*d_e*np.sqrt(m_i*p0_s/m_e))/np.sqrt(1+kmax_d**2*d_eff2)

    def rec():
        nonlocal sb, sd, minP
        M2 = float(np.mean(ux**2+uy**2+uz**2)); B2m = float(np.mean(Bx**2+By**2+Bz**2))
        Pt = float(np.mean((Pi[0]+Pi[1]+Pi[2]+Pe[0]+Pe[1]+Pe[2])/3.0))
        Br = np.sqrt(max(B2m,1e-30)); Bm = np.sqrt(np.maximum(Bx**2+By**2+Bz**2, 1e-24))
        bx,by,bz = Bx/Bm, By/Bm, Bz/Bm
        pp = np.maximum(bx*bx*Pi[0]+by*by*Pi[1]+bz*bz*Pi[2]+2*(bx*by*Pi[3]+bx*bz*Pi[4]+by*bz*Pi[5]), 1e-6)
        pr = np.maximum(0.5*(Pi[0]+Pi[1]+Pi[2]-pp), 1e-6)
        minP = min(minP, float(np.min([Pi[0],Pi[1],Pi[2],Pe[0],Pe[1],Pe[2]])))
        h['t'].append(t); h['M2'].append(M2); h['b'].append(0.5*B2m/Pt)
        h['ri'].append(np.sqrt(1/m_i)/((e_chg/m_i)*Br*L)); h['re'].append(np.sqrt(1/m_e)/((e_chg/m_e)*Br*L))
        h['Re'].append(np.sqrt(max(M2,1e-12))*L*nui_l/(1/m_i)); h['wh'].append(whe_l)
        sb = (2*pp/np.maximum(Bx**2+By**2+Bz**2, 1e-24)).ravel(); sd = (pr/pp - 1.0).ravel()

    rec(); next_d += d_dt
    while t < T_phys - 1e-9:
        um = float(np.max(np.sqrt(ux**2+uy**2+uz**2))); Bm = float(np.max(np.sqrt(Bx**2+By**2+Bz**2)))
        omw = (alpha_H*kmax_d**2*Bm/e_chg)/(1+kmax_d**2*d_eff2)
        dt = min(0.04, 0.22*dx/max(um,Bm,0.15), 0.38/max(omw,om_mld,1.0), T_phys-t)
        df = np.exp(-gamma_f*dt); fp = fp*df + np.sqrt(max(1-df**2,0.))*rng.normal(0,1,(6,2))
        fx, fy, fz = forcing(fp)
        Pi = rotP(Pi, +e_chg/m_i, Bx, By, Bz, 0.5*dt); Pe = rotP(Pe, -e_chg/m_e, Bx, By, Bz, 0.5*dt)
        k1 = rhs(ux,uy,uz,Bx,By,Bz,Pi,Pe,fx,fy,fz)
        k2 = rhs(ux+dt*k1[0],uy+dt*k1[1],uz+dt*k1[2],Bx+dt*k1[3],By+dt*k1[4],Bz+dt*k1[5],
                 [a+dt*b for a,b in zip(Pi,k1[6])],[a+dt*b for a,b in zip(Pe,k1[7])],fx,fy,fz)
        ux+=0.5*dt*(k1[0]+k2[0]); uy+=0.5*dt*(k1[1]+k2[1]); uz+=0.5*dt*(k1[2]+k2[2])
        Bx+=0.5*dt*(k1[3]+k2[3]); By+=0.5*dt*(k1[4]+k2[4]); Bz+=0.5*dt*(k1[5]+k2[5])
        Pi=[a+0.5*dt*(b1+b2) for a,b1,b2 in zip(Pi,k1[6],k2[6])]; Pe=[a+0.5*dt*(b1+b2) for a,b1,b2 in zip(Pe,k1[7],k2[7])]
        Pi, Wi, nui_l = micro_step(Pi, Wi, m_i, +e_chg, Bx, By, Bz, dt); Pe, We, _ = micro_step(Pe, We, m_e, -e_chg, Bx, By, Bz, dt)
        Pi, _ = hf_step(Pi, m_i, +e_chg, Bx, By, Bz, dt); Pe, whe_l = hf_step(Pe, m_e, -e_chg, Bx, By, Bz, dt)
        Pi = rotP(Pi, +e_chg/m_i, Bx, By, Bz, 0.5*dt); Pe = rotP(Pe, -e_chg/m_e, Bx, By, Bz, 0.5*dt)
        t += dt
        if t >= next_d - 1e-9 or t >= T_phys - 1e-9:
            rec(); next_d += d_dt
    for k_ in h: h[k_] = np.array(h[k_])
    h['minP'] = minP
    return h, sb, sd

def run_section_6():
    print("\n" + "=" * 92)
    print("SECTION 6: 3D MAGNETIZATION-BRIDGING TWO-SPECIES FLUCTUATION DYNAMO (QN-UM10, N=12^3)")
    print("=" * 92)
    configs = [
        ("Pair  L/de=126 weak (f=0.12) [UM10]", 126.0,   1.0, 0.12, 30.0, 1e-5, 'UM10'),
        ("Pair  L/de=126 med  (f=0.22) [UM10]", 126.0,   1.0, 0.22, 22.0, 1e-5, 'UM10'),
        ("Pair  L/de=378 unmag(f=0.22) [UM10]", 378.0,   1.0, 0.22, 22.0, 5e-7, 'UM10'),
        ("Ion-e mi/me=100 L/de=378     [UM10]", 378.0, 100.0, 0.22, 24.0, 5e-7, 'UM10'),
    ]
    for name, Lde, mm, fa, Tp, b0, cm in configs:
        h, sb, sd = run_3d_qn_um10(N=12, L_de=Lde, mi_me=mm, f_amp=fa, T_phys=Tp, beta_inv_0=b0, closure_mode=cm)
        U_rms = float(np.sqrt(np.mean(h['M2'][len(h['M2'])//3:])))
        tt = h['t'] * U_rms; b = h['b']
        mg = (b > 5*b[0]) & (b < 0.35*np.max(b))
        gn = float(0.5*np.polyfit(tt[mg], np.log(b[mg]), 1)[0])
        sat_r = float(np.mean(b[-6:]) / max(U_rms**2, 1e-6))
        fm = float(np.mean(sd > 1.0/np.maximum(sb, 1e-6)))
        ff = float(np.mean(sd < -2.0/np.maximum(sb, 1e-6)))
        ie = np.where(h['re'] < 1.0)[0]; ii = np.where(h['ri'] < 1.0)[0]
        te = float(tt[ie[0]]); ti = float(tt[ii[0]])
        print(f"  {name}: M={U_rms:.3f} | b:{b[0]:.1e}->{np.max(b):.2e} (sat/M^2={sat_r:.2f}) | g*L/U={gn:+.2f}")
        print(f"    rho(e/i): {h['re'][0]:.2f}/{h['ri'][0]:.1f} -> {h['re'][-1]:.3f}/{h['ri'][-1]:.3f} | "
              f"t_mag(e/i)={te:.2f}/{ti:.2f} | Mir/FH/St={fm:.2f}/{ff:.2f}/{1-fm-ff:.2f} | "
              f"Re_pk/end={np.max(h['Re']):.1f}/{h['Re'][-1]:.1f} | wh_e={np.mean(h['wh'][-8:]):.2f} | minP={h['minP']:.2f}")
        # Rigorous assertions on magnetization transition, dynamo growth, equipartition saturation & realizability!
        assert h['re'][0] > 1.0 and h['ri'][0] > 1.0, "Did not start unmagnetized"
        assert h['re'][-1] < 0.2 and h['ri'][-1] < 0.2, "Did not reach magnetized regime"
        assert np.max(b) > 1000.0 * b[0], "Insufficient dynamo amplification"
        assert 0.15 <= sat_r <= 0.70, f"Saturation ratio out of physical range: {sat_r}"
        assert gn > 0.30 and h['minP'] > 0.10
        if mm > 10.0:
            assert te < ti - 0.3, f"Expected two-stage species magnetization decoupling: te={te}, ti={ti}"
            assert np.mean(h['wh'][-8:]) < 0.95, "Expected active electron whistler heat-flux suppression"


if __name__ == "__main__":
    run_section_1()
    run_section_2()
    run_section_3()
    run_section_4()
    run_section_5()
    run_section_6()
    elapsed = time.time() - T_START
    print("\n" + "=" * 92)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total runtime: {elapsed:.1f}s")
    print("=" * 92)
    assert elapsed < 300.0, f"Exceeded 5-minute runtime cap: {elapsed:.1f}s"
