#!/usr/bin/env python3
"""
Verification suite for PC-004606 (Revision):
  Unified Magnetization-Aware Two-Species 10-Moment Closure (UM10) &
  Quasi-Neutral Darwin Reduction (QN-UM10) for Plasma Dynamos.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no external files).
Reproduces every analytical identity, linear/nonlinear benchmark, sensitivity test,
ablation, and 3D dynamo metric reported in SOLUTION.md and CHANGES.md with zero
per-run retuning, and asserts all claims.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.special import wofz, ive
from scipy.optimize import root, minimize

T_START = time.time()
MAX_WORKERS = min(16, max(1, os.cpu_count() or 4))

# Analytically fixed Landau-fluid dimensionless coefficients (Sec. 2)
CHI_PAR  = 2.0 / np.sqrt(np.pi)
CHI_SH   = np.sqrt(np.pi) / 2.0
CHI_PERP = 1.0 / np.sqrt(np.pi)

# Analytically derived & literature-sourced subgrid microinstability constants (Sec. 4)
# Mirror near-threshold & large-Delta asymptotes from Rincon, Schekochihin & Cowley (2015) Eq. (20)
C_MIR_THR = np.sqrt(2.0) / (12.0 * np.sqrt(np.pi))   # = 1 / (6 * sqrt(2*pi)) ~ 1 / 15.0398
C_MIR_CAP = 1.0 / (2.0 * np.sqrt(6.0 * np.pi))       # ~ 0.115165 (large-Delta asymptote)
# Oblique firehose peak wavenumber k_par*rho_s = 0.4 from Kunz, Schekochihin & Stone (2014) p. 2
KPAR_RHO_FH = 0.4
C_FH_PREF = KPAR_RHO_FH / np.sqrt(2.0)               # = 0.4 / sqrt(2) ~ 0.282843
# Free-decay rates of microturbulence from Melville, Schekochihin & Kunz (2016) Figs. 4 & 12
C_DAMP_FH  = 0.90                                     # firehose decay: 0.9 * |Omega| / beta
C_DAMP_MIR = 0.19                                     # mirror decay:  0.19 * |Omega| / beta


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
# SECTION 1: ALGEBRAIC, RANK-3 KERNEL, VISCOUS-STRESS & REALIZABILITY THEOREMS
# ==============================================================================
def run_section_1():
    print("=" * 94)
    print("SECTION 1: RANK-3 HEAT-FLUX ALGEBRA, VISCOUS STRESS, RESOLVENT & THERMODYNAMIC THEOREMS")
    print("=" * 94)
    rng = np.random.default_rng(12345)

    # 1A: Unmagnetized rank-3 heat-flux tensor: cyclic-sum normalization, 4D kernel & minimum-norm selection
    sym3_idx = [
        (0,0,0), (1,1,1), (2,2,2),
        (0,0,1), (0,0,2), (1,1,0), (1,1,2), (2,2,0), (2,2,1),
        (0,1,2)
    ]
    sym3_mult = [1, 1, 1, 3, 3, 3, 3, 3, 3, 6]

    def sym3_basis_tensor(idx):
        T = np.zeros((3, 3, 3))
        i, j, k = idx
        perms = set([(i,j,k),(i,k,j),(j,i,k),(j,k,i),(k,i,j),(k,j,i)])
        val = 1.0 / np.sqrt(len(perms))
        for p in perms:
            T[p] = val
        return T

    def sym_to_vec(M):
        return np.array([M[0,0], M[1,1], M[2,2], np.sqrt(2)*M[0,1], np.sqrt(2)*M[0,2], np.sqrt(2)*M[1,2]])

    def vec_to_sym(v):
        s = 1.0 / np.sqrt(2.0)
        return np.array([[v[0], s*v[3], s*v[4]], [s*v[3], v[1], s*v[5]], [s*v[4], s*v[5], v[2]]])

    def sym3_to_vec(Q):
        return np.array([np.sqrt(m) * Q[idx] for idx, m in zip(sym3_idx, sym3_mult)])

    E3 = [sym3_basis_tensor(idx) for idx in sym3_idx]
    max_sym_err = max_div_err = max_mp_err = max_ptrans_err = max_bad_third_err = 0.0
    for _ in range(30):
        kvec = rng.normal(size=3)
        kmag = float(np.linalg.norm(kvec)); kh = kvec / kmag
        A = rng.normal(size=(3, 3)); T = 0.5 * (A + A.T)
        nbar = float(rng.uniform(0.5, 2.0)); vth = float(rng.uniform(0.2, 2.0))
        w = T @ kh; s_par = float(kh @ w); v = w - s_par * kh
        T_par = s_par * np.outer(kh, kh)
        T_sh  = np.outer(kh, v) + np.outer(v, kh)
        T_prp = T - T_par - T_sh
        D_target = nbar * kmag * vth * (CHI_PAR * T_par + CHI_SH * T_sh + CHI_PERP * T_prp)

        # Unnormalized cyclic sum sum_{cyc(j,k,l)} A_{jkl} = A_{jkl} + A_{klj} + A_{ljk}
        Q = np.zeros((3, 3, 3), dtype=complex)
        Q_norm_bad = np.zeros((3, 3, 3), dtype=complex)
        for j in range(3):
            for k in range(3):
                for l in range(3):
                    t1 = CHI_PAR * kh[j]*kh[k]*kh[l] * s_par
                    t2 = CHI_SH  * (kh[j]*kh[k]*v[l] + kh[k]*kh[l]*v[j] + kh[l]*kh[j]*v[k])
                    t3 = CHI_PERP* (kh[j]*T_prp[k,l] + kh[k]*T_prp[l,j] + kh[l]*T_prp[j,k])
                    Q[j,k,l] = -1j * nbar * vth * (t1 + t2 + t3)
                    Q_norm_bad[j,k,l] = -1j * nbar * vth * (t1 + t2/3.0 + t3/3.0)

        for perm in [(0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0)]:
            max_sym_err = max(max_sym_err, float(np.max(np.abs(Q - np.transpose(Q, perm)))))
        divQ = np.einsum('l,jkl->jk', 1j * kvec, Q)
        max_div_err = max(max_div_err, float(np.linalg.norm(divQ - D_target)))

        divQ_bad = np.einsum('l,jkl->jk', 1j * kvec, Q_norm_bad)
        D_third = nbar * kmag * vth * (CHI_PAR * T_par + (CHI_SH/3.0) * T_sh + (CHI_PERP/3.0) * T_prp)
        max_bad_third_err = max(max_bad_third_err, float(np.linalg.norm(divQ_bad - D_third)))

        M = np.zeros((6, 10), dtype=complex)
        for col in range(10):
            M[:, col] = sym_to_vec(np.einsum('l,jkl->jk', 1j * kvec, E3[col]))
        svals = np.linalg.svd(M, compute_uv=False)
        rank_M = int(np.sum(svals > 1e-12))
        assert rank_M == 6 and (10 - rank_M) == 4
        q_mp = np.linalg.pinv(M) @ sym_to_vec(D_target)
        max_mp_err = max(max_mp_err, float(np.linalg.norm(sym3_to_vec(Q) - q_mp)))
        Pp = np.eye(3) - np.outer(kh, kh)
        Q_trans = np.einsum('ia,jb,kc,abc->ijk', Pp, Pp, Pp, Q)
        max_ptrans_err = max(max_ptrans_err, float(np.linalg.norm(Q_trans)))

    # Linearized bi-Maxwellian Vlasov Gauss-Hermite check: purely transverse dQ_{abc} = 0 identically
    xi, wi = np.polynomial.hermite.hermgauss(12)
    vtx, vty, vtz = 0.8, 1.3, 1.1
    VX, VY, VZ = np.meshgrid(vtx*xi, vty*xi, vtz*xi, indexing='ij')
    W3 = np.einsum('i,j,k->ijk', wi, wi, wi) / (np.pi**1.5)
    df_f0 = (-2.0 / ((0.2 + 0.1j) - 0.5 * VX)) * (
        VX*0.3/vtx**2 + VY*(-0.7)/vty**2 + VZ*0.5/vtz**2
        + VX*VY*(1/vty**2 - 1/vtx**2)*0.9 - VX*VZ*(1/vtz**2 - 1/vtx**2)*(-0.2) + VY*VZ*(1/vtz**2 - 1/vty**2)*0.4
    )
    duy = np.sum(W3 * VY * df_f0); duz = np.sum(W3 * VZ * df_f0)
    py0 = 0.5 * vty**2; pz0 = 0.5 * vtz**2
    max_vlasov_trans = max(
        abs(np.sum(W3 * VY**3 * df_f0) - 3.0 * py0 * duy),
        abs(np.sum(W3 * VY**2 * VZ * df_f0) - py0 * duz),
        abs(np.sum(W3 * VY * VZ**2 * df_f0) - pz0 * duy),
        abs(np.sum(W3 * VZ**3 * df_f0) - 3.0 * pz0 * duz),
    )
    assert max_sym_err < 1e-14 and max_div_err < 1e-13 and max_mp_err < 1e-13
    assert max_ptrans_err < 1e-14 and max_bad_third_err < 1e-14 and max_vlasov_trans < 1e-14
    print(f"  [PASS] Rank-3 Q^unmag (unnorm cyc sum): sym_err={max_sym_err:.2e}, div_err={max_div_err:.2e}, 1/3_norm_check={max_bad_third_err:.2e}")
    print(f"  [PASS] Rank-3 div map 6x10: rank=6, dim(ker)=4, min_Frob_norm_err={max_mp_err:.2e}, P_perp^3_Q={max_ptrans_err:.2e}, Vlasov_dQ_trans={max_vlasov_trans:.2e}")

    # 1B: Rank-2 effective magnetofluid viscosity exact spectral inversion
    def G_b_rank2(T, b):
        bx_m = np.array([[0.0, -b[2], b[1]], [b[2], 0.0, -b[0]], [-b[1], b[0], 0.0]])
        return T @ bx_m - bx_m @ T

    max_inv_err = 0.0; max_gyro_diss = 0.0; min_visc_diss = 1e9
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

    # 1C: Rank-3 Lorentz gyration operator on symmetric in-plane (Q_xxx, Q_xxy, Q_xyy, Q_yyy)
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

    # 1D: Full 6x6 linearized heat-flux divergence Hermitian PSD check across all angles & magnetizations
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

    # 1E: Counterexample (naive off-diagonal rank-3 magnetized tensor without gyro-averaging)
    kp_r = 100.0
    D_bad = np.diag([CHI_PERP, CHI_PERP, CHI_PAR, CHI_PERP, CHI_SH, CHI_SH])
    D_bad[2, 4] += (kp_r / np.sqrt(2.0)) * CHI_SH
    min_eig_bad = float(np.min(np.linalg.eigvalsh(0.5 * (D_bad + D_bad.T))))
    assert min_eig_bad < -1.0
    print(f"  [PASS] Counterexample (naive off-diagonal rank-3 Q^mag at k_perp/k_par=100): min_eig={min_eig_bad:+.2f} < 0")

    # 1F: Nonlinear Gaussian-entropy H-theorem for trace-preserving C_s[P_s] = -nu_s*(P_s - p_s*I)
    min_dS = 1e9
    for _ in range(100):
        A = rng.normal(size=(3, 3)); P = A @ A.T + 0.1 * np.eye(3)
        p = np.trace(P) / 3.0
        min_dS = min(min_dS, 0.5 * (p * np.trace(np.linalg.inv(P)) - 3.0))
    assert min_dS >= 0.0
    print(f"  [PASS] Nonlinear Gaussian-entropy H-theorem for C[P]: min(dS/dt / (n*nu))={min_dS:+.4e} >= 0")


# ==============================================================================
# SECTION 2: LINEAR VLASOV-MAXWELL DISPERSION ACROSS ALL 5 REGIMES + STIX SUBGRID CHECK
# ==============================================================================
def _stix_D2x2(w, kp, kz, bp, A):
    vpar = np.sqrt(bp); vperp = np.sqrt(bp*(1.0+A))
    b = 0.5 * (kp * vperp)**2
    Nmax = max(14, int(2.2*np.sqrt(b) + 14))
    ns = np.arange(-Nmax, Nmax+1)
    Gn = ive(ns, b)
    dGn = 0.5*(ive(ns-1, b) + ive(ns+1, b)) - Gn
    zn = (w - ns)/(kz*vpar)
    Bn = (w/(kz*vpar))*Z_func(zn) + A*(1.0 + zn*Z_func(zn))
    n2_b = np.where(ns == 0, 0.0, (ns**2 / max(b, 1e-30)) * Gn)
    Mxx = np.sum(n2_b * Bn)
    Myy = np.sum((n2_b - 2.0*b*dGn) * Bn)
    Mxy = -1j * np.sum(ns * dGn * Bn)
    return np.array([[-kz**2 + Mxx, Mxy + 1j*w], [-Mxy - 1j*w, -(kp**2+kz**2) + Myy]], dtype=complex)


def _stix_mirror_max(bp, D):
    br = bp*(1.0+D); rho = np.sqrt(br)
    def g_at(log_kp_r, log_kz_r):
        kp = (10**log_kp_r)/rho; kz = (10**log_kz_r)/rho
        if kz <= 1e-5/rho or kp <= 1e-5/rho: return 0.0
        def fdet(g): return np.real(np.linalg.det(_stix_D2x2(1j*g, kp, kz, bp, D)))
        v0 = fdet(1e-8); hi = 0.3
        if v0 * fdet(hi) >= 0: return 0.0
        lo = 1e-8
        for _ in range(28):
            mid = 0.5*(lo+hi)
            if fdet(lo)*fdet(mid) <= 0: hi = mid
            else: lo = mid
        return 0.5*(lo+hi)
    best = (0.0, -0.5, -1.0)
    for lkp in np.linspace(-1.2, 0.1, 10):
        for rat in np.linspace(0.08, 0.55, 8):
            lkz = lkp + np.log10(rat)
            g = g_at(lkp, lkz)
            if g > best[0]: best = (g, lkp, lkz)
    res = minimize(lambda x: -g_at(x[0], x[1]), [best[1], best[2]], method='Nelder-Mead',
                   options={'xatol': 1e-2, 'fatol': 1e-6, 'maxiter': 40})
    return max(best[0], -float(res.fun))


def _stix_oblique_fh_max(bp, D):
    rho = np.sqrt(bp)
    def g_at(log_kp_r, log_kz_r):
        kp = (10**log_kp_r)/rho; kz = (10**log_kz_r)/rho
        def fdet(g): return np.real(np.linalg.det(_stix_D2x2(1j*g, kp, kz, bp, D)))
        gs = np.logspace(-4.5, -0.1, 14)
        vs = [fdet(g) for g in gs]
        best_g = 0.0
        for i in range(len(gs)-1):
            if vs[i]*vs[i+1] < 0:
                lo, hi = gs[i], gs[i+1]
                for _ in range(22):
                    mid = 0.5*(lo+hi)
                    if fdet(lo)*fdet(mid) <= 0: hi = mid
                    else: lo = mid
                best_g = max(best_g, 0.5*(lo+hi))
        return best_g
    best = (0.0, -0.35, -0.35)
    for lkp in np.linspace(-0.7, 0.0, 7):
        for lkz in np.linspace(-0.7, -0.1, 7):
            g = g_at(lkp, lkz)
            if g > best[0]: best = (g, lkp, lkz)
    res = minimize(lambda x: -g_at(x[0], x[1]), [best[1], best[2]], method='Nelder-Mead',
                   options={'xatol': 1e-2, 'fatol': 1e-5, 'maxiter': 30})
    return max(best[0], -float(res.fun))


def run_section_2():
    print("\n" + "=" * 94)
    print("SECTION 2: LINEAR VLASOV-MAXWELL DISPERSION ACROSS ALL 5 REGIMES (FIXED COEFFICIENTS)")
    print("=" * 94)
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
    assert max_mld_err_lowk < 1.5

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
    assert max_weibel_err < 8.5

    # 2C: Intermediate Regime (rho_e << k^-1 << rho_i) Ion-Weibel Suppression & Hybridization
    print("\n--- 2C: Intermediate Regime (rho_e << k^-1 << rho_i) Ion-Weibel Suppression & Hybridization ---")
    mi_me_H = 1836.0; beta_i_H = 100.0; beta_e_H = 100.0; kd_test = 0.2
    b_e = 0.5 * (kd_test**2) * (beta_e_H / mi_me_H)
    G0 = float(ive(0, b_e)); G1 = float(ive(1, b_e))
    Delta_O_thr = kd_test**2 + mi_me_H * G0
    Delta_X_thr = kd_test**2 * (1.0 + beta_e_H * (G0 - G1) + 0.5 * beta_i_H * (G0 - G1)**2)
    krho_i_test = kd_test * np.sqrt(beta_i_H)
    Delta_X_asym = krho_i_test**2 * (0.5 + 1.0 + 1.0 / beta_i_H)
    print(f"  Perpendicular stabilization (m_i/m_e=1836, beta=100, k*d_i={kd_test}, k*rho_i={krho_i_test:.1f}, k*rho_e={np.sqrt(2*b_e):.3f}):")
    print(f"    O-mode threshold Delta_iz > {Delta_O_thr:.1f}  (vs unmagnetized k^2 d_i^2 = {kd_test**2:.3f})")
    print(f"    X-mode threshold Delta_iy > {Delta_X_thr:.2f}  (asymptotic k^2 rho_i^2*(1/2 + Te/Ti + 1/beta_i) = {Delta_X_asym:.2f})")
    assert Delta_O_thr > 1800.0 and Delta_X_thr > 5.0

    print(f"  Parallel surviving mode (k || B0, beta_i=100, Delta_i=0.25):")
    print(f"  {'m_i/m_e':>7} {'k*d_i':>6} {'k*rho_i':>7} {'g_kin/Om_i':>11} {'g_UM10/Om_i':>12} {'err%':>8} {'g_unmag/Om_i':>13} {'supp_ratio':>11}")
    max_inter_err = 0.0
    for mm in [100.0, 1836.0]:
        v_thi = 0.02; beta_i = 100.0; Delta_i = 0.25
        m_e = 1.0 / mm; v_the = v_thi * np.sqrt(mm)
        Om_i = v_thi / np.sqrt(beta_i); Om_e = mm * Om_i
        rho_i = v_thi / Om_i; p0 = 0.5 * v_thi**2
        for k in [0.05, 0.10, 0.15, 0.20, 0.35]:
            def dk(w_ri):
                w = w_ri[0] + 1j * w_ri[1]
                zi = (w - Om_i)/(k*v_thi); ze = (w + Om_e)/(k*v_the)
                val = w**2 - k**2 + (Delta_i + (w/(k*v_thi) + Delta_i*zi)*Z_func(zi)) + mm*(w/(k*v_the))*Z_func(ze)
                return [val.real, val.imag]
            w_r0 = (Delta_i / (1.0 + Delta_i)) * Om_i * 0.5
            sol = root(dk, [w_r0, 0.15 * Om_i], tol=1e-12)
            gk = float(sol.x[1])
            Rmat = np.zeros((6, 6), dtype=complex); ik = 1j * k
            nu_e = CHI_SH * k * v_the; nu_i = CHI_SH * k * v_thi
            Rmat[0,0] = +1j*Om_i/m_e; Rmat[0,1] = -(p0/m_e)*ik; Rmat[0,4] = -1.0/m_e
            Rmat[1,0] = -ik; Rmat[1,1] = -nu_e + 1j*Om_i/m_e
            Rmat[2,2] = -1j*Om_i; Rmat[2,3] = -p0*ik; Rmat[2,4] = +1.0
            Rmat[3,2] = -ik; Rmat[3,3] = -nu_i - 1j*Om_i; Rmat[3,5] = -1j*Delta_i
            Rmat[4,0] = +1.0; Rmat[4,2] = -1.0; Rmat[4,5] = -k
            Rmat[5,4] = +k
            gu = float(np.max(np.linalg.eigvals(Rmat).real))
            g0_u = (1.0/np.sqrt(np.pi))*k*v_thi*max(Delta_i - k**2, 1e-4)/(1.0+Delta_i)
            sol_u = root(lambda g: [np.real(max(g[0],1e-12)**2 + k**2 + 1.0 - (1.0+Delta_i)*R_kin(1j*max(g[0],1e-12)/(k*v_thi)))], [g0_u], tol=1e-12)
            g_unmag = float(sol_u.x[0])
            if gk > 1e-4 * Om_i:
                err_pct = 100.0 * (gu - gk) / gk
                max_inter_err = max(max_inter_err, abs(err_pct))
                err_str = f"{err_pct:+7.2f}%"
                sup_str = f"{gk/g_unmag:10.3f}x"
            else:
                assert gu <= 1e-4 * Om_i and g_unmag > 0.1 * Om_i
                err_str = " STABLE"
                sup_str = "   CUTOFF"
            print(f"  {mm:7.0f} {k:6.2f} {k*rho_i:7.2f} {gk/Om_i:11.4f} {gu/Om_i:12.4f} {err_str:>8} {g_unmag/Om_i:13.4f} {sup_str:>11}")
    assert max_inter_err < 18.0

    # 2D: Magnetized Mirror Instability (3+1 SHD UM10 vs Exact Kinetic vs CGL q=0)
    print("\n--- 2D: Magnetized Mirror Instability (3+1 SHD UM10 vs Exact Kinetic vs CGL q=0) ---")
    print(f"  {'beta_perp':>9} {'Delta':>7} {'g_kin/(k_p v)':>14} {'g_UM10/(k_p v)':>15} {'UM10 err%':>10} {'g_CGL/(k_p v)':>14}")
    max_mir_err = 0.0
    for bp in [20.0, 50.0, 100.0, 500.0]:
        Delta = 2.0 / bp
        rhs_val = (1.0 + 1.0 / bp) / (1.0 + Delta)
        yk = float(root(lambda y: [np.real(R_kin(1j*y[0])) - rhs_val], [0.01], tol=1e-13).x[0])
        yu = (1.0 / rhs_val - 1.0) / np.sqrt(np.pi)
        eu = 100.0 * abs(yu - yk) / yk
        max_mir_err = max(max_mir_err, eu)
        print(f"  {bp:9.1f} {Delta:7.4f} {yk:14.6f} {yu:15.6f} {eu:9.3f}% {'0 (STABLE!)':>14}")
    assert max_mir_err < 2.0

    # 2E: Magnetized Parallel Firehose + FLR Cutoff
    print("\n--- 2E: Magnetized Parallel Firehose + FLR Cutoff (beta_par=100, Delta=-0.05) ---")
    print(f"  {'k*rho_i':>8} {'g_kin/Om_i':>12} {'g_UM10/Om_i':>12} {'err%':>8} {'g_Brag/Om_i':>12}")
    beta_p = 100.0; Delta_f = -0.05; v_thi = 0.02; Om_i = v_thi / np.sqrt(beta_p); rho_i = v_thi / Om_i; p0 = 0.5*v_thi**2
    mm = 1836.0; m_e = 1.0/mm; v_the = v_thi*np.sqrt(mm); Om_e = mm*Om_i
    lowk_fh_err = 0.0; g_um10_cut = 1.0
    for krho in [0.05, 0.10, 0.25, 0.45, 0.70]:
        k = krho / rho_i
        def dfh(w_ri):
            w = w_ri[0] + 1j * w_ri[1]
            zi = (w + Om_i)/(k*v_thi); ze = (w - Om_e)/(k*v_the)
            val = w**2 - k**2 + (Delta_f + (w/(k*v_thi) + Delta_f*zi)*Z_func(zi)) + mm*(w/(k*v_the))*Z_func(ze)
            return [val.real, val.imag]
        g_brag = krho * Om_i * np.sqrt(max(-Delta_f - 2.0/beta_p, 0.0) / 2.0)
        sol = root(dfh, [0.02*Om_i, g_brag*0.8], tol=1e-12)
        gk = max(float(sol.x[1]), 0.0)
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
        if krho <= 0.10: lowk_fh_err = max(lowk_fh_err, abs(100.0*(gu - gk)/gk))
        if krho >= 0.70: g_um10_cut = gu / Om_i
        print(f"  {krho:8.2f} {gk/Om_i:12.5f} {gu/Om_i:12.5f} {err_s:>8} {g_brag/Om_i:12.5f}")
    assert lowk_fh_err < 4.0 and g_um10_cut < 1e-4

    # 2F: Exact Full-Stix Hot-Plasma Vlasov Verification of Subgrid Mirror (RSC15) & Oblique Firehose (KSS14)
    print("\n--- 2F: Subgrid Max Growth Rates vs Full-Stix Kinetic Vlasov (RSC15 Eq. 20 & KSS14 p. 2) ---")
    print("  Mirror (RSC15: C_mir=sqrt(2)/(12*sqrt(pi)), cap=1/(2*sqrt(6*pi)) vs Stix & old ad-hoc br/3.5):")
    for bp, mult in [(40.0, 1.2), (40.0, 2.0), (100.0, 1.2), (100.0, 2.0)]:
        D = (-1.0 + np.sqrt(1.0 + 4.0*mult/bp)) / 2.0
        br = bp*(1.0+D); Lam = D - 1.0/br
        gk = _stix_mirror_max(bp, D)
        g0 = C_MIR_THR * br * (Lam**2) / (1.0 + D)
        g_sub = g0 / np.sqrt(1.0 + (g0/C_MIR_CAP)**2)
        g_old = min((br/3.5)*(Lam**2)/(1.0+D), 0.25)
        assert 0.65 <= g_sub / gk <= 1.35
        print(f"    bp={bp:5.1f} D={D:.4f} Lam={Lam:.5f}: Stix={gk:.6f} | UM10_RSC15={g_sub:.6f} ({g_sub/gk:.2f}x) | old_3.5={g_old:.6f} ({g_old/gk:.2f}x)")
    print("  Oblique Firehose (KSS14: (0.4/sqrt(2))*sqrt(Lam_fh) vs full-Stix):")
    for bp, mult in [(40.0, 1.5), (40.0, 2.0), (100.0, 1.5), (100.0, 2.0)]:
        D = -mult*(2.0/bp); Lam = -2.0/bp - D
        gk = _stix_oblique_fh_max(bp, D)
        g_kss = C_FH_PREF * np.sqrt(Lam)
        assert 0.80 <= g_kss / gk <= 1.15
        print(f"    bp={bp:5.1f} D={D:+.4f} Lam={Lam:.5f}: Stix_obl={gk:.6f} | UM10_KSS14={g_kss:.6f} ({g_kss/gk:.2f}x)")


# ==============================================================================
# SECTION 3: NONLINEAR 1D-2V VLASOV-MAXWELL vs 1D UM10
# ==============================================================================
def _mld_vlasov_1d2v(B0, L=20.0, v_th=0.1, Nx=24, Nv=24, tmax=220.0, dt=0.25):
    k = 2.0 * np.pi / L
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
    eb0 = 0.5 * np.mean(Bz**2)
    for _ in range(nsteps):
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
    eb1 = 0.5 * np.mean(Bz**2)
    return float(-0.5 * np.log(max(eb1 / eb0, 1e-30)) / tmax)


def _mld_fluid_1d(B0, mode='UM10', L=20.0, v_th=0.1, Nx=24, tmax=220.0, dt=0.25):
    k = 2.0 * np.pi / L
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
    nsteps = int(round(tmax / dt))
    eb0 = 0.5 * np.mean(st['Bz']**2)
    for _ in range(nsteps):
        k1 = rhs(st)
        k2 = rhs({kk: st[kk] + 0.5*dt*k1[kk] for kk in st})
        k3 = rhs({kk: st[kk] + 0.5*dt*k2[kk] for kk in st})
        k4 = rhs({kk: st[kk] + dt*k3[kk] for kk in st})
        st = {kk: st[kk] + (dt/6.0)*(k1[kk]+2*k2[kk]+2*k3[kk]+k4[kk]) for kk in st}
    eb1 = 0.5 * np.mean(st['Bz']**2)
    return float(-0.5 * np.log(max(eb1 / eb0, 1e-30)) / tmax)


def _sec3a_worker(L_rho):
    B0 = L_rho * 0.1 / 20.0
    return (L_rho, _mld_vlasov_1d2v(B0), _mld_fluid_1d(B0, 'UM10'),
            _mld_fluid_1d(B0, 'Wang'), _mld_fluid_1d(B0, 'q0'))


def run_section_3(fut_3a):
    print("\n" + "=" * 94)
    print("SECTION 3: NONLINEAR 1D-2V VLASOV-MAXWELL vs 1D UM10 (MAGNETIZATION & SHEAR PHASE MIXING)")
    print("=" * 94)

    L = 20.0; k = 2.0 * np.pi / L
    print(f"\n--- 3A: Magnetization Suppression of Magnetic Landau Damping (Pusztai 2020 Fig. 4b, L/d_e=20, k*d_e={k:.4f}) ---")
    print(f"  {'L/rho_e0':>8} {'Vlasov g/g0':>12} {'UM10 g/g0':>12} {'Wang1.3 g/g0':>13} {'q=0 g/g0':>10}")
    rows = [f.result() for f in fut_3a]
    g_v_0 = rows[0][1]; g_u_0 = rows[0][2]
    print(f"  Unmagnetized baseline (L/rho_e0=0.05): Vlasov g0={g_v_0:.4e}, UM10 g0={g_u_0:.4e} (err={100*(g_u_0-g_v_0)/g_v_0:+.2f}%)")
    val_v_3 = val_u_3 = val_w_3 = 0.0
    for L_rho, gv_raw, gu_raw, gw_raw, gq_raw in rows:
        gv, gu, gw, gq = gv_raw/g_v_0, gu_raw/g_v_0, gw_raw/g_v_0, gq_raw/g_v_0
        if abs(L_rho - 3.0) < 1e-6:
            val_v_3, val_u_3, val_w_3 = gv, gu, gw
        print(f"  {L_rho:8.2f} {gv:12.3f} {gu:12.3f} {gw:13.3f} {gq:10.3f}")
    assert abs(g_u_0 - g_v_0) / g_v_0 < 0.08
    assert abs(val_u_3 - val_v_3) < 0.25 and val_u_3 < val_w_3 * 0.75

    # 3B: Exact unmagnetized Vlasov shear flow (Zhou et al. 2022 Eq. 2.2)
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
                if mode == 'Wang':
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
        if tl <= 0.60: max_pyy_err_early = max(max_pyy_err_early, ep)
        print(f"  {tl:5.2f} ({Me:.3f}, {Pye:.3f}, {De:.3f})   ({Mu:.3f}, {Pyu:.3f}, {Du:.3f})   {ep:5.2f}% / {ed:5.2f}%   {Dw:10.3f}")
    M_inf_exact = (np.sqrt(np.pi) / 2.0) * a0_hat / k0
    assert max_pyy_err_early < 2.0 and abs(u_res[1.50][0] - M_inf_exact) / M_inf_exact < 0.01
    assert w_res[1.50][2] < 0.5 * exact_shear_at(1.50)[2]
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
    iKX = 1j*KX*dealias; iKY = 1j*KY*dealias
    k_filt = np.exp(-0.05*dt*(K/kmax_d)**12) * dealias
    s2 = (N, N); ax2 = (-2, -1)
    def r2(a): return np.fft.rfft2(a, axes=ax2)
    def ir2(ak): return np.fft.irfft2(ak, s=s2, axes=ax2)

    v_th_Z = np.sqrt(theta_e); a0 = S0*(np.pi**2)*theta_e/L
    ay_ext = a0*np.sin(k0*x)[:,None]*np.ones((1,N))
    n0 = 1.0; p0 = n0*theta_e
    rng = np.random.default_rng(seed)
    Bz_k = np.zeros_like(K, dtype=complex)
    mask_seed = (K >= 0.5*k0) & (K <= min(kmax_d*0.9, 1.0))
    Bz_k[mask_seed] = rng.uniform(0.5, 1.5, K.shape)[mask_seed]*np.exp(1j*rng.uniform(0, 2*np.pi, K.shape)[mask_seed])
    Bz_k[0,0] = 0.0; Bz = ir2(Bz_k)
    Bz *= np.sqrt(beta_e0_inv / (0.5*np.mean(Bz**2)/p0))

    w_rfft = np.ones_like(K)*2.0; w_rfft[:,0] = 1.0
    if N % 2 == 0: w_rfft[:,-1] = 1.0
    sigma_B_k = np.zeros_like(K)
    if thermal_floor > 0.0:
        gamma_mld_k = (1.0/np.sqrt(np.pi))*(K**3)*0.5*np.sqrt(2.0*theta_e)
        per_m = (2.0*p0*thermal_floor) / np.sum(w_rfft[mask_seed])
        sigma_B_k[mask_seed] = np.sqrt(2.0*np.maximum(gamma_mld_k[mask_seed], 1e-4)*per_m)*(N*N)

    Bzk0 = r2(Bz); Jx0 = ir2(iKY*Bzk0); Jy0 = -ir2(iKX*Bzk0)
    # State array shape: (17, N, N): [Ex, Ey, Bz, (n,ux,uy,Pxx,Pyy,Pzz,Pxy)_e, (n,ux,uy,Pxx,Pyy,Pzz,Pxy)_p]
    Y = np.zeros((17, N, N))
    Y[2] = Bz
    for idx_sp, q in [(0, -1.0), (1, +1.0)]:
        o = 3 + 7*idx_sp; s = np.sign(q)
        Y[o+0] = n0; Y[o+1] = s*0.5*Jx0/n0; Y[o+2] = s*0.5*Jy0/n0
        Y[o+3] = p0; Y[o+4] = p0; Y[o+5] = p0; Y[o+6] = 0.0

    def divQ_sp(n, Pxx, Pyy, Pzz, Pxy, Bz_f):
        p = (Pxx+Pyy+Pzz)/3.0; vtl = np.sqrt(np.maximum(2.0*p/n, 1e-12))
        if closure_type == 'Wang_k0':
            nu = k0_wang*k0*vtl/np.sqrt(2.0)
            return nu*(Pxx-p), nu*(Pyy-p), nu*(Pzz-p), nu*Pxy
        nb = np.mean(n); vtb = np.mean(vtl); Om2 = np.mean(Bz_f**2)
        Tk = r2(np.stack([Pxx/n, Pyy/n, Pzz/n, Pxy/n], axis=0)) * dealias
        Txx, Tyy, Tzz, Txy = Tk
        T_kk = khx**2*Txx + 2*khx*khy*Txy + khy**2*Tyy
        T_kt = -khx*khy*Txx + (khx**2-khy**2)*Txy + khx*khy*Tyy
        T_tt = khy**2*Txx - 2*khx*khy*Txy + khx**2*Tyy
        kv2 = np.maximum(K2*vtb**2, 1e-30)
        x2p = Om2/(CHI_PAR**2*kv2); x2s = Om2/(CHI_SH**2*kv2); x2r = Om2/(CHI_PERP**2*kv2)
        wp = 0.75/(1+x2p)+0.25/(1+9*x2p); ws = 0.25/(1+x2s)+0.75/(1+9*x2s); wr = 0.25/(1+x2r)+0.75/(1+9*x2r)
        pref = K*nb*vtb
        D_kk = pref*CHI_PAR*wp*T_kk; D_kt = pref*CHI_SH*ws*T_kt; D_tt = pref*CHI_PERP*wr*T_tt; D_zz = pref*CHI_PERP*(1/(1+x2r))*Tzz
        dqk = np.stack([
            khx**2*D_kk-2*khx*khy*D_kt+khy**2*D_tt,
            khy**2*D_kk+2*khx*khy*D_kt+khx**2*D_tt,
            D_zz,
            khx*khy*D_kk+(khx**2-khy**2)*D_kt-khx*khy*D_tt
        ], axis=0)
        dqk[:, 0, 0] = 0.0
        dq = ir2(dqk)
        return dq[0], dq[1], dq[2], dq[3]

    def rhs(Ys):
        Ex_f, Ey_f, Bz_f = Ys[0], Ys[1], Ys[2]
        # Batch spatial derivatives of all 17 fields in one rfft2/irfft2 call!
        Yk = r2(Ys)
        dYx = ir2(iKX * Yk); dYy = ir2(iKY * Yk)
        dY = np.zeros_like(Ys)
        Jx = np.zeros((N,N)); Jy = np.zeros((N,N))
        for idx_sp, q in [(0, -1.0), (1, +1.0)]:
            o = 3 + 7*idx_sp
            n, ux, uy, Pxx, Pyy, Pzz, Pxy = Ys[o:o+7]
            Jx += q*n*ux; Jy += q*n*uy
            ux_x, ux_y = dYx[o+1], dYy[o+1]; uy_x, uy_y = dYx[o+2], dYy[o+2]
            # Flux divergences for n, Pxx, Pyy, Pzz, Pxy via batched rfft2 of (ux*f, uy*f)
            fx = np.stack([n*ux, ux*Pxx, ux*Pyy, ux*Pzz, ux*Pxy], axis=0)
            fy = np.stack([n*uy, uy*Pxx, uy*Pyy, uy*Pzz, uy*Pxy], axis=0)
            divf = ir2(iKX * r2(fx) + iKY * r2(fy))
            dqxx, dqyy, dqzz, dqxy = divQ_sp(n, Pxx, Pyy, Pzz, Pxy, Bz_f)
            dY[o+0] = -divf[0]
            dY[o+1] = -(ux*ux_x+uy*ux_y)-(dYx[o+3]+dYy[o+6])/n + q*(Ex_f+uy*Bz_f)
            dY[o+2] = -(ux*uy_x+uy*uy_y)-(dYx[o+6]+dYy[o+4])/n + q*(Ey_f-ux*Bz_f) + ay_ext
            dY[o+3] = -divf[1]-2*(Pxx*ux_x+Pxy*ux_y)-dqxx+2*q*Pxy*Bz_f
            dY[o+4] = -divf[2]-2*(Pxy*uy_x+Pyy*uy_y)-dqyy-2*q*Pxy*Bz_f
            dY[o+5] = -divf[3]-dqzz
            dY[o+6] = -divf[4]-(Pxx*uy_x+Pxy*uy_y+Pxy*ux_x+Pyy*ux_y)-dqxy+q*(Pyy-Pxx)*Bz_f
        dY[0] = dYy[2] - Jx
        dY[1] = -dYx[2] - Jy
        dY[2] = -(dYx[1] - dYy[0])
        return dY

    tmax = tmax_norm * (L / v_th_Z); nsteps = int(round(tmax / dt))
    k_bins = np.arange(0.5, N//3 + 1.5, 1.0)*k0; k_centers = np.arange(1, N//3 + 1)*k0
    ts, b_tots, ds, kps = [], [], [], []
    for step in range(nsteps + 1):
        if step % max(1, nsteps // 100) == 0:
            Bz_f = Y[2]; Pxx, Pyy, Pzz, Pxy = Y[6], Y[7], Y[8], Y[9]
            p_m = np.mean((Pxx+Pyy+Pzz)/3.0)
            b_tot = 0.25*np.mean(Bz_f**2)/p_m
            tr2 = 0.5*(Pxx+Pyy); rad = np.sqrt(0.25*(Pxx-Pyy)**2 + Pxy**2)
            lams = np.sort(np.stack([tr2+rad, tr2-rad, Pzz], axis=-1), axis=-1)
            D_e = np.sqrt(np.mean((lams[:,:,2]/np.maximum(0.5*(lams[:,:,0]+lams[:,:,1]), 1e-12))**2)) - 1.0
            spec, _ = np.histogram(K.ravel(), bins=k_bins, weights=(np.abs(r2(Bz_f))**2*w_rfft).ravel())
            ts.append(step*dt*v_th_Z/L); b_tots.append(b_tot); ds.append(D_e); kps.append(k_centers[np.argmax(spec)])
        if step == nsteps: break
        k1 = rhs(Y); k2 = rhs(Y + 0.5*dt*k1); k3 = rhs(Y + 0.5*dt*k2); k4 = rhs(Y + dt*k3)
        Y = ir2(r2(Y + (dt/6.0)*(k1 + 2.0*k2 + 2.0*k3 + k4)) * k_filt)
        if thermal_floor > 0.0:
            dW = (rng.normal(0,1,K.shape)+1j*rng.normal(0,1,K.shape))/np.sqrt(2.0)
            Y[2] += ir2(sigma_B_k*np.sqrt(dt)*dW)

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


def _sec4_worker(kw):
    return run_2d_weibel_bench(**kw)


SEC4_JOBS = [
    dict(L_de=128.0, S0=0.2, N=56, closure_type='UM10',    tmax_norm=0.84, beta_e0_inv=1.41e-6, thermal_floor=0.0),
    dict(L_de=128.0, S0=0.2, N=56, closure_type='Wang_k0', k0_wang=1.3, tmax_norm=0.84, beta_e0_inv=1.41e-6, thermal_floor=0.0),
    dict(L_de=64.0,  S0=0.2, N=48, closure_type='UM10',    tmax_norm=0.82),
    dict(L_de=64.0,  S0=0.2, N=48, closure_type='Wang_k0', k0_wang=1.3, tmax_norm=0.82),
    dict(L_de=64.0,  S0=0.3, N=48, closure_type='UM10',    tmax_norm=0.72),
    dict(L_de=128.0, S0=0.2, N=56, closure_type='UM10',    tmax_norm=0.68),
    dict(L_de=128.0, S0=0.2, N=56, closure_type='Wang_k0', k0_wang=1.3, tmax_norm=0.68),
]


def run_section_4(fut_4):
    print("\n" + "=" * 94)
    print("SECTION 4: 2D ZHOU (2022) / HANEBRING (2026) FIG. 8 WEIBEL BENCHMARK (ZERO PER-RUN RETUNING)")
    print("=" * 94)
    r_u_nl, r_w_nl, r64_02_u, r64_02_w, r64_03_u, r128_02_u, r128_02_w = [f.result() for f in fut_4]

    print("\n--- 4A: Noiseless Setup (Hanebring 2026 App. A: L/de=128, S0=0.2, beta_e0^-1=1.41e-6) ---")
    print(f"  UM10 (fixed)    : D(0.42)={r_u_nl['D042']:.3f} | tau_lin={r_u_nl['tau_lin']:.3f} | g_max/w_pe={r_u_nl['g_max']:.4f} | b_sat={r_u_nl['b_sat']:.3e}")
    print(f"  Wang k0=1.3     : D(0.42)={r_w_nl['D042']:.3f} | tau_lin={r_w_nl['tau_lin']:.3f} | g_max/w_pe={r_w_nl['g_max']:.4f} | b_sat={r_w_nl['b_sat']:.3e}")
    assert 0.028 <= r_u_nl['g_max'] <= 0.042 and r_w_nl['g_max'] > 0.050 and abs(r_u_nl['D042'] - 0.397) < 0.03

    print("\n--- 4B: PIC-Noise-Matched Scale & Stirring Scan (Zhou 2022 combined_scan.pdf) ---")
    for lbl, r in [
        ("L/de=128 S0=0.2 UM10      ", r128_02_u),
        ("L/de=128 S0=0.2 Wang k0=1.3", r128_02_w),
        ("L/de= 64 S0=0.2 UM10      ", r64_02_u),
        ("L/de= 64 S0=0.2 Wang k0=1.3", r64_02_w),
        ("L/de= 64 S0=0.3 UM10      ", r64_03_u),
    ]:
        print(f"  {lbl}: tau_lin={r['tau_lin']:.3f} | D(tau)={r['D_lin']:.3f} (max={r['D_max']:.3f}) | "
              f"k_pk*de={r['k_pk']:.3f} | g_max/w_pe={r['g_max']:.4f} | b_tot_sat={r['b_sat']:.3e}")
    assert 0.36 <= r128_02_u['tau_lin'] <= 0.45
    assert 0.50 <= r128_02_u['k_pk'] <= 0.65
    assert 0.030 <= r128_02_u['g_max'] <= 0.040
    assert r128_02_u['tau_lin'] < r64_02_u['tau_lin'] and r64_03_u['tau_lin'] < r64_02_u['tau_lin']
    assert r64_03_u['b_sat'] > r64_02_u['b_sat']


# ==============================================================================
# SECTION 5: MATCHED 1D-3V HYBRID-PIC vs DERIVED UM10 SUBGRID vs HARD-WALL vs CGL
# ==============================================================================
def run_hybrid_pic_1d3v(beta0, S, theta_deg, tmax, Nx=64, Nppc=128, dt=0.05, eta_H=2e-3, seed=42):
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
    ts, ds, db2s = [], [], []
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
            ts.append(step*dt); ds.append(pr/pp - 1.0); db2s.append(np.mean(dBy**2+dBz**2))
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

    ts, ds, db2s = map(np.array, (ts, ds, db2s))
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
            g0 = C_MIR_THR * br * Om * (em**2) / max(1.0 + Delta, 0.2)
            gm = g0 / np.sqrt(1.0 + (g0 / (C_MIR_CAP * Om))**2) if em > 0.0 else 0.0
            gf = C_FH_PREF * Om * np.sqrt(ef) if ef > 0.0 else 0.0
            gd = (C_DAMP_MIR if Delta >= 0.0 else C_DAMP_FH) * Om / max(bp, 1.0)
            r = np.clip((2.0*(gm+gf)-gd)*dt, -30.0, 30.0)
            W = float(np.clip(W/(W+(1.0-W)*np.exp(-r)), 1e-6, 1.0))
            fac = np.exp(-Om*W*dt)
            p_par = pi + fac*(p_par - pi); p_prp = pi + fac*(p_prp - pi)
    ts, ds, ws = map(np.array, (ts, ds, ws)); m = ts >= 0.55*tmax; Ds = float(np.mean(ds[m]))
    return {'Delta_sat': Ds, 'nu_eff': float(3.0*S/Ds), 'dB2_sat': float(np.mean(ws[m]))}


def _sec5_pic_worker(args):
    b0, S, th, tmax, dtp, eh = args
    return run_hybrid_pic_1d3v(b0, S, th, tmax, Nx=64, Nppc=128, dt=dtp, eta_H=eh)


SEC5_CASES = [
    ("Firehose Phase IV (b=40,  S=-0.002)",  40.0, -0.002,  0.0, 200.0, 0.05, 2e-3),
    ("Firehose Phase III(b=100, S=-0.015)", 100.0, -0.015,  0.0, 120.0, 0.05, 4e-3),
    ("Mirror   Phase IV (b=40,  S=+0.005)",  40.0, +0.005, 75.0, 160.0, 0.05, 2e-3),
    ("Mirror   Phase III(b=100, S=+0.015)", 100.0, +0.015, 75.0, 120.0, 0.02, 4e-3),
]


def run_section_5(fut_5):
    print("\n" + "=" * 94)
    print("SECTION 5: MATCHED 1D-3V HYBRID-PIC vs UM10 SUBGRID vs HARD-WALL vs CGL (ZERO PER-RUN RETUNING)")
    print("=" * 94)
    pic_results = [f.result() for f in fut_5]
    for (name, b0, S, th, tmax, dtp, eh), rp in zip(SEC5_CASES, pic_results):
        ru = run_subgrid_0d(b0, S, tmax, mode='UM10')
        rh = run_subgrid_0d(b0, S, tmax, mode='HardWall')
        rc = run_subgrid_0d(b0, S, tmax, mode='CGL')
        print(f"\n  {name}  [3|S|beta/Om = {3*abs(S)*b0:.2f}]")
        for lbl, r in [("1D-3V Hybrid-PIC", rp), ("UM10 Subgrid    ", ru), ("Hard-Wall Lim   ", rh), ("CGL (q=0,nu=0)  ", rc)]:
            print(f"    {lbl}: <Delta>={r['Delta_sat']:+.4f} | nu_eff/Om={r['nu_eff']:.4f} | W or <dB^2>/B0^2={r['dB2_sat']:.3f}")
        assert abs(ru['Delta_sat'] - rp['Delta_sat']) < abs(rc['Delta_sat'] - rp['Delta_sat']) * 0.2
        if 3*abs(S)*b0 > 1.0:
            assert ru['nu_eff'] <= 1.08 and rh['nu_eff'] > 2.0
            assert abs(ru['Delta_sat'] - rp['Delta_sat']) < abs(rh['Delta_sat'] - rp['Delta_sat'])


# ==============================================================================
# SECTION 6: 3D QN-UM10 MAGNETIZATION-BRIDGING TWO-SPECIES FLUCTUATION DYNAMO
# ==============================================================================
def run_3d_qn_um10(N=12, L_de=126.0, mi_me=1.0, f_amp=0.22, T_phys=24.0,
                   beta_inv_0=1e-5, cool_rate=0.0, kpe_mult=2.0,
                   subgrid_mode='kinetic', conserve_hf=True, seed=42):
    L = 1.0; dx = L/N; k0 = 2.0*np.pi/L
    kx = 2.0*np.pi*np.fft.fftfreq(N, d=dx)
    ky = 2.0*np.pi*np.fft.fftfreq(N, d=dx)
    kz = 2.0*np.pi*np.fft.rfftfreq(N, d=dx)
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
    K2 = KX**2 + KY**2 + KZ**2; K = np.sqrt(K2); Ks = np.where(K > 0, K, 1.0)
    khx, khy, khz = KX/Ks, KY/Ks, KZ/Ks
    kmax_d = (2.0/3.0)*(np.pi/dx); dealias = (K <= kmax_d).astype(float)
    nu_H = 0.08*(dx/np.pi)**4
    hyper_k = nu_H * (K2**2) * dealias
    iKX = 1j * KX * dealias; iKY = 1j * KY * dealias; iKZ = 1j * KZ * dealias
    K2_safe = np.where(K2 > 0, K2, 1.0)

    m_i = mi_me/(1.0+mi_me); m_e = 1.0/(1.0+mi_me)
    d_e = L/L_de; e_chg = np.sqrt(m_e)/d_e; d_eff2 = m_i*m_e/(e_chg**2)
    alpha_H = (m_i-m_e)/(m_i+m_e); inv_darwin = dealias/(1.0 + K2*d_eff2); p0_s = 0.5
    s3 = (N, N, N); ax3 = (-3, -2, -1)

    def r3(a): return np.fft.rfftn(a, axes=ax3)
    def ir3(ak): return np.fft.irfftn(ak, s=s3, axes=ax3)

    def proj(v):
        vk = r3(v) * dealias
        kd = (KX*vk[0] + KY*vk[1] + KZ*vk[2]) / K2_safe
        kd[0,0,0] = 0.0
        vk[0] -= KX*kd; vk[1] -= KY*kd; vk[2] -= KZ*kd
        vk[:, 0, 0, 0] = 0.0
        return ir3(vk)

    def curl(a):
        ak = r3(a) * dealias
        return ir3(np.stack([1j*(KY*ak[2] - KZ*ak[1]),
                             1j*(KZ*ak[0] - KX*ak[2]),
                             1j*(KX*ak[1] - KY*ak[0])], axis=0))

    def grad_vec(a):
        ak = r3(a)
        return np.stack([ir3(iKX * ak), ir3(iKY * ak), ir3(iKZ * ak)], axis=1)

    def divP(P):
        Pk = r3(P)
        return ir3(np.stack([iKX*Pk[0] + iKY*Pk[3] + iKZ*Pk[4],
                             iKX*Pk[3] + iKY*Pk[1] + iKZ*Pk[5],
                             iKX*Pk[4] + iKY*Pk[5] + iKZ*Pk[2]], axis=0))

    rng = np.random.default_rng(seed)
    u = np.zeros((3, N, N, N))
    B = rng.normal(0.0, 1.0, (3, N, N, N))
    ms = (K >= 0.5*k0) & (K <= 3.5*k0)
    B = proj(ir3(r3(B) * ms))
    sc = np.sqrt(beta_inv_0 / (0.5*np.mean(np.sum(B**2, axis=0))/(2.0*p0_s)))
    B *= sc

    def isoP():
        P = np.zeros((6, N, N, N)); P[0] = p0_s; P[1] = p0_s; P[2] = p0_s
        return P

    Pi, Pe = isoP(), isoP()
    Wi, We = np.full((N,N,N), 1e-5), np.full((N,N,N), 1e-5)
    x1 = np.arange(N)*dx; X, Y, Z = np.meshgrid(x1, x1, x1, indexing='ij')
    cX, sX = np.cos(k0*X), np.sin(k0*X)
    cY, sY = np.cos(k0*Y), np.sin(k0*Y)
    cZ, sZ = np.cos(k0*Z), np.sin(k0*Z)
    fp = rng.normal(0, 1, (6, 2)); gamma_f = 0.25

    def forcing(fp_):
        return np.stack([
            f_amp*(fp_[0,0]*cY + fp_[0,1]*sY + fp_[1,0]*cZ + fp_[1,1]*sZ),
            f_amp*(fp_[2,0]*cX + fp_[2,1]*sX + fp_[3,0]*cZ + fp_[3,1]*sZ),
            f_amp*(fp_[4,0]*cY + fp_[4,1]*sY + fp_[5,0]*cX + fp_[5,1]*sX),
        ], axis=0)

    def rotP(P, qm, Bf, dts):
        ox, oy, oz = qm*Bf[0], qm*Bf[1], qm*Bf[2]
        om = np.sqrt(ox*ox + oy*oy + oz*oz); th = om*dts
        mk = om > 1e-14; oms = np.where(mk, om, 1.0)
        bx = np.where(mk, ox/oms, 0.); by = np.where(mk, oy/oms, 0.); bz = np.where(mk, oz/oms, 0.)
        st, ct = np.sin(th), np.cos(th); omc = 1.0 - ct
        R00=ct+omc*bx*bx; R01=omc*bx*by+st*bz; R02=omc*bx*bz-st*by
        R10=omc*by*bx-st*bz; R11=ct+omc*by*by; R12=omc*by*bz+st*bx
        R20=omc*bz*bx+st*by; R21=omc*bz*by-st*bx; R22=ct+omc*bz*bz
        Pxx,Pyy,Pzz,Pxy,Pxz,Pyz = P
        M00=R00*Pxx+R01*Pxy+R02*Pxz; M01=R00*Pxy+R01*Pyy+R02*Pyz; M02=R00*Pxz+R01*Pyz+R02*Pzz
        M10=R10*Pxx+R11*Pxy+R12*Pxz; M11=R10*Pxy+R11*Pyy+R12*Pyz; M12=R10*Pxz+R11*Pyz+R12*Pzz
        M20=R20*Pxx+R21*Pxy+R22*Pxz; M21=R20*Pxy+R21*Pyy+R22*Pyz; M22=R20*Pxz+R21*Pyz+R22*Pzz
        return np.stack([
            M00*R00+M01*R01+M02*R02, M10*R10+M11*R11+M12*R12, M20*R20+M21*R21+M22*R22,
            M00*R10+M01*R11+M02*R12, M00*R20+M01*R21+M02*R22, M10*R20+M11*R21+M12*R22
        ], axis=0)

    def hf_step(P, ms_, qs_, Bf, dts):
        p = np.maximum((P[0]+P[1]+P[2])/3.0, 1e-6)
        v_th = np.sqrt(2.0*p/ms_); vtb = float(np.mean(v_th))
        B2 = Bf[0]**2 + Bf[1]**2 + Bf[2]**2
        Om2 = (qs_/ms_)**2 * float(np.mean(B2))
        Tk = r3(P) * dealias
        Txx,Tyy,Tzz,Txy,Txz,Tyz = Tk
        wx=Txx*khx+Txy*khy+Txz*khz; wy=Txy*khx+Tyy*khy+Tyz*khz; wz=Txz*khx+Tyz*khy+Tzz*khz
        sp_ = khx*wx+khy*wy+khz*wz; vx_=wx-sp_*khx; vy_=wy-sp_*khy; vz_=wz-sp_*khz
        Pp = np.stack([sp_*khx*khx, sp_*khy*khy, sp_*khz*khz, sp_*khx*khy, sp_*khx*khz, sp_*khy*khz], axis=0)
        Ps = np.stack([2*khx*vx_, 2*khy*vy_, 2*khz*vz_, khx*vy_+khy*vx_, khx*vz_+khz*vx_, khy*vz_+khz*vy_], axis=0)
        Pr = Tk - Pp - Ps
        kv2 = np.maximum(K2*vtb**2, 1e-30)
        x2p=Om2/(CHI_PAR**2*kv2); x2s=Om2/(CHI_SH**2*kv2); x2r=Om2/(CHI_PERP**2*kv2)
        wp=0.75/(1+x2p)+0.25/(1+9*x2p); ws=0.25/(1+x2s)+0.75/(1+9*x2s); wr=0.25/(1+x2r)+0.75/(1+9*x2r)
        ep=np.exp(-K*vtb*CHI_PAR*wp*dts); es=np.exp(-K*vtb*CHI_SH*ws*dts); er=np.exp(-K*vtb*CHI_PERP*wr*dts)
        ep[0,0,0]=es[0,0,0]=er[0,0,0]=1.0
        Pout = ir3(ep*Pp + es*Ps + er*Pr)
        wh_r = 1.0; rho_r = vtb/max(np.sqrt(Om2), 1e-12); w_mb = 1.0/(1.0+(k0*rho_r)**2)
        if w_mb > 1e-2:
            Bm = np.sqrt(np.maximum(B2, 1e-24)); bx,by,bz = Bf[0]/Bm, Bf[1]/Bm, Bf[2]/Bm
            Pxx,Pyy,Pzz,Pxy,Pxz,Pyz = Pout
            pp = np.maximum(bx*bx*Pxx+by*by*Pyy+bz*bz*Pzz+2*(bx*by*Pxy+bx*bz*Pxz+by*bz*Pyz), 1e-6)
            pr = np.maximum(0.5*((Pxx+Pyy+Pzz)-pp), 1e-6); vp = np.sqrt(2.0*pp/ms_); kpe = kpe_mult*k0
            sc_k = r3(np.stack([pp, pr, np.log(Bm)], axis=0))
            bg_all = bx*ir3(iKX*sc_k) + by*ir3(iKY*sc_k) + bz*ir3(iKZ*sc_k)
            bg_pp, bg_pr, bg_lnB = bg_all[0], bg_all[1], bg_all[2]
            Oml2 = (qs_/ms_)**2*B2; wmir = Oml2/(Oml2 + 0.5*kpe**2*vp**2 + 1e-30)
            qp0 = -(CHI_PAR/kpe)*vp*bg_pp*wmir
            qr0 = -(CHI_PERP/kpe)*vp*(bg_pr - pr*(1.0-pr/pp)*bg_lnB)*wmir
            pi_ = (pp+2*pr)/3.0; qfs = pi_*vp
            qcap = np.minimum(qfs, 3.0*pi_*vp/np.maximum(2.0*pi_/np.maximum(B2,1e-24), 1.0)) if qs_<0 else qfs
            qp = qp0/np.sqrt(1.0+(qp0/np.maximum(qcap,1e-12))**2)
            qr = qr0/np.sqrt(1.0+(qr0/np.maximum(qcap,1e-12))**2)
            wh_r = float(np.sqrt(np.mean(qp**2))/max(np.sqrt(np.mean(qp0**2)), 1e-12))
            vecs = np.stack([bx, by, bz, qp*bx, qp*by, qp*bz, qr*bx, qr*by, qr*bz], axis=0)
            vk = r3(vecs)
            divs = ir3(np.stack([
                iKX*vk[0]+iKY*vk[1]+iKZ*vk[2],
                iKX*vk[3]+iKY*vk[4]+iKZ*vk[5],
                iKX*vk[6]+iKY*vk[7]+iKZ*vk[8]
            ], axis=0))
            db, div_qp, div_qr = divs[0], divs[1], divs[2]
            raw_dpp = w_mb*dts*(-div_qp + 2.0*qr*db)
            raw_dpr = w_mb*dts*(-div_qr - qr*db)
            if conserve_hf:
                max_rel = max(float(np.max(np.abs(raw_dpp)/pp)), float(np.max(np.abs(raw_dpr)/pr)), 1e-12)
                s_lim = min(1.0, 0.25 / max_rel)
                dpp = s_lim * raw_dpp; dpr = s_lim * raw_dpr
            else:
                dpp = np.clip(raw_dpp, -0.25*pp, 0.25*pp)
                dpr = np.clip(raw_dpr, -0.25*pr, 0.25*pr)
            Pout = Pout + np.stack([
                dpp*bx*bx+dpr*(1-bx*bx), dpp*by*by+dpr*(1-by*by), dpp*bz*bz+dpr*(1-bz*bz),
                (dpp-dpr)*bx*by, (dpp-dpr)*bx*bz, (dpp-dpr)*by*bz
            ], axis=0)
        return Pout, wh_r

    def micro_step(P, W, ms_, qs_, Bf, dts):
        Pxx,Pyy,Pzz,Pxy,Pxz,Pyz = P; p = np.maximum((Pxx+Pyy+Pzz)/3.0, 1e-6)
        B2 = Bf[0]**2+Bf[1]**2+Bf[2]**2; Bm = np.sqrt(np.maximum(B2,1e-24))
        b = Bf / Bm; bx,by,bz = b[0], b[1], b[2]
        pp = np.maximum(bx*bx*Pxx+by*by*Pyy+bz*bz*Pzz+2*(bx*by*Pxy+bx*bz*Pxz+by*bz*Pyz), 1e-6)
        pr = np.maximum(0.5*(3*p-pp), 1e-6); D = pr/pp - 1.0
        bp = 2*pp/np.maximum(B2,1e-24); br = 2*pr/np.maximum(B2,1e-24)
        Om = np.abs(qs_/ms_)*Bm; vt = np.sqrt(2*p/ms_); rhos = vt/np.maximum(Om,1e-12)
        wsub = 1.0/(1.0+(kmax_d*rhos)**2); wbox = 1.0/(1.0+(k0*rhos)**2)
        gb = grad_vec(b)
        Kc = np.sqrt((bx*gb[0,0]+by*gb[0,1]+bz*gb[0,2])**2 +
                     (bx*gb[1,0]+by*gb[1,1]+bz*gb[1,2])**2 +
                     (bx*gb[2,0]+by*gb[2,1]+bz*gb[2,2])**2)
        nuc = Om*np.exp(-1.0/np.maximum(Kc*rhos, 1e-4))
        kpf = np.sqrt(np.mean(Kc**2*B2**2)/max(np.mean(B2**2), 1e-30))
        nuf = wbox*(vt*np.clip(kpf, k0, kmax_d)/(2*np.pi))
        em = np.maximum(0., D - 1.0/np.maximum(br,1e-6)); ef = np.maximum(0., (-2.0/np.maximum(bp,1e-6))-D)
        if subgrid_mode == 'old':
            gm = np.minimum((br/3.5)*Om*(em**2)/np.maximum(1+D,0.2), 0.25*Om)
            gf = np.minimum(0.30*Om*np.sqrt(ef), 0.50*Om); gd = Om/np.maximum(bp,1.0)
        else:
            g0 = C_MIR_THR * br * Om * (em**2) / np.maximum(1.0 + D, 0.2)
            gcap = C_MIR_CAP * Om
            gm = g0 / np.sqrt(1.0 + (g0 / np.maximum(gcap, 1e-30))**2)
            gf = C_FH_PREF * Om * np.sqrt(ef)
            gd = np.where(D >= 0.0, C_DAMP_MIR, C_DAMP_FH) * Om / np.maximum(bp, 1.0)
        rdt = np.clip((2*(gm+gf)-gd)*dts, -30.0, 30.0)
        Wnew = np.clip(W/(W+(1-W)*np.exp(-rdt)), 1e-6, 1.0)
        nue = nuf + wbox*nuc + wsub*Om*Wnew
        fac = np.exp(-nue*dts)
        # Strictly trace-preserving scattering: p is unchanged!
        Pnew = np.stack([p+fac*(Pxx-p), p+fac*(Pyy-p), p+fac*(Pzz-p), fac*Pxy, fac*Pxz, fac*Pyz], axis=0)
        return Pnew, Wnew, float(np.mean(nue))

    def cooling_sink_step(P, dts):
        # Explicitly separated isotropic thermal bath (only used in diagnostic 6B when cool_rate > 0)
        if cool_rate <= 0.0:
            return P
        p = (P[0]+P[1]+P[2])/3.0
        dp = (p0_s - p) * (1.0 - np.exp(-cool_rate*dts))
        Pnew = P.copy()
        Pnew[0] += dp; Pnew[1] += dp; Pnew[2] += dp
        return Pnew

    def rhs(uf, Bf, Pif, Pef, ff):
        J = curl(Bf)
        ui = uf + (m_e/e_chg)*J; ue = uf - (m_i/e_chg)*J
        dPi = divP(Pif); dPe = divP(Pef)
        L_f = np.stack([J[1]*Bf[2]-J[2]*Bf[1], J[2]*Bf[0]-J[0]*Bf[2], J[0]*Bf[1]-J[1]*Bf[0]], axis=0)
        gu = grad_vec(uf)
        adv_u = -(uf[0]*gu[:,0] + uf[1]*gu[:,1] + uf[2]*gu[:,2])
        du = proj(adv_u - (dPi + dPe) + L_f + ff) - ir3(hyper_k * r3(uf))
        uxB = np.stack([uf[1]*Bf[2]-uf[2]*Bf[1], uf[2]*Bf[0]-uf[0]*Bf[2], uf[0]*Bf[1]-uf[1]*Bf[0]], axis=0)
        cB = curl(uxB - (alpha_H/e_chg)*L_f + (m_i*dPe - m_e*dPi)/e_chg)
        dB = ir3((r3(cB) - hyper_k*r3(Bf))*inv_darwin)

        def pas(P, s):
            Pk = r3(P)
            adv_P = -(s[0]*ir3(iKX*Pk) + s[1]*ir3(iKY*Pk) + s[2]*ir3(iKZ*Pk))
            g = grad_vec(s)
            Pxx,Pyy,Pzz,Pxy,Pxz,Pyz = P
            o = adv_P - np.stack([
                2*(Pxx*g[0,0]+Pxy*g[0,1]+Pxz*g[0,2]),
                2*(Pxy*g[1,0]+Pyy*g[1,1]+Pyz*g[1,2]),
                2*(Pxz*g[2,0]+Pyz*g[2,1]+Pzz*g[2,2]),
                Pxx*g[1,0]+Pxy*g[1,1]+Pxz*g[1,2]+Pxy*g[0,0]+Pyy*g[0,1]+Pyz*g[0,2],
                Pxx*g[2,0]+Pxy*g[2,1]+Pxz*g[2,2]+Pxz*g[0,0]+Pyz*g[0,1]+Pzz*g[0,2],
                Pxy*g[2,0]+Pyy*g[2,1]+Pyz*g[2,2]+Pxz*g[1,0]+Pyz*g[1,1]+Pzz*g[1,2],
            ], axis=0)
            return o - ir3(hyper_k * Pk)

        return du, dB, pas(Pif, ui), pas(Pef, ue)

    t = 0.0; next_d = 0.0; d_dt = T_phys/45.0; nui_l = 0.0; whe_l = 1.0; minP = 1e9
    max_dE_mic = 0.0; max_dE_hf = 0.0
    h = {'t':[], 'M2':[], 'B2':[], 'b':[], 'Pt':[], 'pi':[], 'pe':[], 'ri':[], 're':[], 'Re':[], 'wh':[]}
    sb = sd = None
    om_mld = (kmax_d**2*d_e*np.sqrt(m_i*p0_s/m_e))/np.sqrt(1+kmax_d**2*d_eff2)

    def rec():
        nonlocal sb, sd, minP
        M2 = float(np.mean(np.sum(u**2, axis=0))); B2m = float(np.mean(np.sum(B**2, axis=0)))
        pim = float(np.mean((Pi[0]+Pi[1]+Pi[2])/3.0)); pem = float(np.mean((Pe[0]+Pe[1]+Pe[2])/3.0))
        Pt = pim + pem
        Br = np.sqrt(max(B2m,1e-30)); B2 = np.sum(B**2, axis=0); Bm = np.sqrt(np.maximum(B2, 1e-24))
        bx,by,bz = B[0]/Bm, B[1]/Bm, B[2]/Bm
        pp = np.maximum(bx*bx*Pi[0]+by*by*Pi[1]+bz*bz*Pi[2]+2*(bx*by*Pi[3]+bx*bz*Pi[4]+by*bz*Pi[5]), 1e-6)
        pr = np.maximum(0.5*(Pi[0]+Pi[1]+Pi[2]-pp), 1e-6)
        minP = min(minP, float(np.min(Pi[:3])), float(np.min(Pe[:3])))
        h['t'].append(t); h['M2'].append(M2); h['B2'].append(B2m); h['b'].append(0.5*B2m/Pt)
        h['Pt'].append(Pt); h['pi'].append(pim); h['pe'].append(pem)
        h['ri'].append(np.sqrt(2*pim/m_i)/((e_chg/m_i)*Br*L))
        h['re'].append(np.sqrt(2*pem/m_e)/((e_chg/m_e)*Br*L))
        h['Re'].append(np.sqrt(max(M2,1e-12))*L*nui_l/(2*pim/m_i))
        h['wh'].append(whe_l)
        sb = (2*pp/np.maximum(B2, 1e-24)).ravel(); sd = (pr/pp - 1.0).ravel()

    rec(); next_d += d_dt
    while t < T_phys - 1e-9:
        um = float(np.max(np.sqrt(np.sum(u**2, axis=0)))); Bm = float(np.max(np.sqrt(np.sum(B**2, axis=0))))
        omw = (alpha_H*kmax_d**2*Bm/e_chg)/(1+kmax_d**2*d_eff2)
        dt = min(0.04, 0.22*dx/max(um,Bm,0.15), 0.38/max(omw,om_mld,1.0), T_phys-t)
        df = np.exp(-gamma_f*dt); fp = fp*df + np.sqrt(max(1-df**2,0.))*rng.normal(0,1,(6,2))
        ff = forcing(fp)
        Pi = rotP(Pi, +e_chg/m_i, B, 0.5*dt); Pe = rotP(Pe, -e_chg/m_e, B, 0.5*dt)
        k1 = rhs(u, B, Pi, Pe, ff)
        k2 = rhs(u+dt*k1[0], B+dt*k1[1], Pi+dt*k1[2], Pe+dt*k1[3], ff)
        u  += 0.5*dt*(k1[0]+k2[0]); B  += 0.5*dt*(k1[1]+k2[1])
        Pi += 0.5*dt*(k1[2]+k2[2]); Pe += 0.5*dt*(k1[3]+k2[3])

        E0i = float(np.mean(Pi[0]+Pi[1]+Pi[2])); E0e = float(np.mean(Pe[0]+Pe[1]+Pe[2]))
        Pi, Wi, nui_l = micro_step(Pi, Wi, m_i, +e_chg, B, dt)
        Pe, We, _     = micro_step(Pe, We, m_e, -e_chg, B, dt)
        max_dE_mic = max(max_dE_mic, abs(float(np.mean(Pi[0]+Pi[1]+Pi[2])) - E0i),
                                     abs(float(np.mean(Pe[0]+Pe[1]+Pe[2])) - E0e))
        if cool_rate > 0.0:
            Pi = cooling_sink_step(Pi, dt); Pe = cooling_sink_step(Pe, dt)

        E0i = float(np.mean(Pi[0]+Pi[1]+Pi[2])); E0e = float(np.mean(Pe[0]+Pe[1]+Pe[2]))
        Pi, _     = hf_step(Pi, m_i, +e_chg, B, dt)
        Pe, whe_l = hf_step(Pe, m_e, -e_chg, B, dt)
        max_dE_hf = max(max_dE_hf, abs(float(np.mean(Pi[0]+Pi[1]+Pi[2])) - E0i),
                                   abs(float(np.mean(Pe[0]+Pe[1]+Pe[2])) - E0e))

        Pi = rotP(Pi, +e_chg/m_i, B, 0.5*dt); Pe = rotP(Pe, -e_chg/m_e, B, 0.5*dt)
        t += dt
        if t >= next_d - 1e-9 or t >= T_phys - 1e-9:
            rec(); next_d += d_dt

    for k_ in h: h[k_] = np.array(h[k_])
    h['minP'] = minP; h['max_dE_mic'] = max_dE_mic; h['max_dE_hf'] = max_dE_hf
    return h, sb, sd


def _sec6_worker(args):
    name, kw = args
    h, sb, sd = run_3d_qn_um10(**kw)
    return name, h, sb, sd


def _extract_metrics(h, sb, sd):
    U_rms = float(np.sqrt(np.mean(h['M2'][len(h['M2'])//3:])))
    M_sat = float(np.sqrt(np.mean(h['M2'][-6:] / h['Pt'][-6:])))
    tt = h['t'] * U_rms; b = h['b']
    mg = (b > 5*b[0]) & (b < 0.35*np.max(b))
    gn = float(0.5*np.polyfit(tt[mg], np.log(b[mg]), 1)[0])
    sat_M0 = float(np.mean(b[-6:]) / max(U_rms**2, 1e-6))
    sat_Ms = float(np.mean(b[-6:]) / max(M_sat**2, 1e-6))
    eb_ek  = float(np.mean(h['B2'][-6:]) / max(float(np.mean(h['M2'][-6:])), 1e-12))
    fm = float(np.mean(sd > 1.0/np.maximum(sb, 1e-6)))
    ff = float(np.mean(sd < -2.0/np.maximum(sb, 1e-6)))
    ie = np.where(h['re'] < 1.0)[0]; ii = np.where(h['ri'] < 1.0)[0]
    te = float(tt[ie[0]]) if len(ie) else -1.0; ti = float(tt[ii[0]]) if len(ii) else -1.0
    return dict(U_rms=U_rms, M_sat=M_sat, gn=gn, sat_M0=sat_M0, sat_Ms=sat_Ms, eb_ek=eb_ek,
                fm=fm, ff=ff, fs=1.0-fm-ff, te=te, ti=ti)


SEC6_JOBS_6A = [
    ("Pair  L/de=126 weak (f=0.12)", dict(L_de=126.0, mi_me=1.0,   f_amp=0.12, T_phys=30.0, beta_inv_0=1e-5, cool_rate=0.0, kpe_mult=2.0, subgrid_mode='kinetic', conserve_hf=True)),
    ("Pair  L/de=126 med  (f=0.22)", dict(L_de=126.0, mi_me=1.0,   f_amp=0.22, T_phys=22.0, beta_inv_0=1e-5, cool_rate=0.0, kpe_mult=2.0, subgrid_mode='kinetic', conserve_hf=True)),
    ("Pair  L/de=378 unmag(f=0.22)", dict(L_de=378.0, mi_me=1.0,   f_amp=0.22, T_phys=22.0, beta_inv_0=5e-7, cool_rate=0.0, kpe_mult=2.0, subgrid_mode='kinetic', conserve_hf=True)),
    ("Ion-e mi/me=100 L/de=378    ", dict(L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, cool_rate=0.0, kpe_mult=2.0, subgrid_mode='kinetic', conserve_hf=True)),
]
SEC6_JOBS_6B = [
    ("Ion-e mi/me=100 [cool=2.0]  ", dict(L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, cool_rate=2.0, kpe_mult=2.0, subgrid_mode='kinetic', conserve_hf=True)),
    ("Abl: Pair 126 weak (no L959)", dict(L_de=126.0, mi_me=1.0,   f_amp=0.12, T_phys=30.0, beta_inv_0=1e-5, cool_rate=0.0, kpe_mult=2.0, subgrid_mode='old',     conserve_hf=False)),
    ("Abl: Pair 126 med  (no L959)", dict(L_de=126.0, mi_me=1.0,   f_amp=0.22, T_phys=22.0, beta_inv_0=1e-5, cool_rate=0.0, kpe_mult=2.0, subgrid_mode='old',     conserve_hf=False)),
    ("Abl: Pair 378 unmg (no L959)", dict(L_de=378.0, mi_me=1.0,   f_amp=0.22, T_phys=22.0, beta_inv_0=5e-7, cool_rate=0.0, kpe_mult=2.0, subgrid_mode='old',     conserve_hf=False)),
    ("Abl: Ion-e 100/378 (no L959)", dict(L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, cool_rate=0.0, kpe_mult=2.0, subgrid_mode='old',     conserve_hf=False)),
]
SEC6_JOBS_6C = [
    ("Ion-e [k_par,eff = 1*k0]    ", dict(L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, cool_rate=0.0, kpe_mult=1.0, subgrid_mode='kinetic', conserve_hf=True)),
    ("Ion-e [k_par,eff = 4*k0]    ", dict(L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, cool_rate=0.0, kpe_mult=4.0, subgrid_mode='kinetic', conserve_hf=True)),
]


def run_section_6(fut_6):
    print("\n" + "=" * 94)
    print("SECTION 6: 3D QN-UM10 MAGNETIZATION-BRIDGING FLUCTUATION DYNAMO (N=12^3, TRACE-PRESERVING)")
    print("=" * 94)

    all_res = [f.result() for f in fut_6]
    res_6a = all_res[:4]; res_6b = all_res[4:9]; res_6c = all_res[9:]

    print("\n--- 6A: Primary Pure Trace-Preserving QN-UM10 (cool_rate=0, k_par,eff=2*k0, RSC15+KSS14+MSK16) ---")
    ion_e_ref = None
    for idx, (name, h, sb, sd) in enumerate(res_6a):
        m = _extract_metrics(h, sb, sd)
        b = h['b']
        print(f"  {name}: U={m['U_rms']:.3f} M_sat={m['M_sat']:.3f} | Pt:1.00->{h['Pt'][-1]:.2f} (pi={h['pi'][-1]:.2f},pe={h['pe'][-1]:.2f}) | g*L/U={m['gn']:+.2f}")
        print(f"    b:{b[0]:.1e}->{np.max(b):.2e} | sat/M0^2={m['sat_M0']:.2f} sat/Msat^2={m['sat_Ms']:.2f} EB/EK={m['eb_ek']:.2f} | "
              f"rho(e/i):{h['re'][0]:.2f}/{h['ri'][0]:.1f}->{h['re'][-1]:.3f}/{h['ri'][-1]:.3f} | t_mag={m['te']:.2f}/{m['ti']:.2f}")
        print(f"    Mir/FH/St={m['fm']:.2f}/{m['ff']:.2f}/{m['fs']:.2f} | Re_pk/end={np.max(h['Re']):.2f}/{h['Re'][-1]:.2f} | "
              f"wh_e={np.mean(h['wh'][-8:]):.2f} | minP={h['minP']:.2f} | dE_mic={h['max_dE_mic']:.1e} dE_hf={h['max_dE_hf']:.1e}")
        # Strict conservation, magnetization, growth, equipartition & realizability assertions
        assert h['max_dE_mic'] < 1e-13, f"Scattering not trace-preserving: {h['max_dE_mic']}"
        assert h['max_dE_hf']  < 1e-12, f"Magnetized heat flux not energy-conserving: {h['max_dE_hf']}"
        assert h['re'][0] > 1.0 and h['ri'][0] > 1.0
        assert h['re'][-1] < 0.1 and h['ri'][-1] < 0.5
        assert np.max(b) > 1000.0 * b[0]
        assert 0.80 <= m['eb_ek'] <= 2.00 and 0.35 <= m['sat_Ms'] <= 0.80
        assert m['gn'] > 0.50 and h['minP'] > 0.20
        assert h['Pt'][-1] > 1.30 and h['pi'][-1] > 0.50 and h['pe'][-1] > 0.50  # genuine viscous heating of both species
        if idx == 3:
            ion_e_ref = (name, h, sb, sd, m)
            assert m['te'] < m['ti'] - 0.3
            assert np.mean(h['wh'][-8:]) < 0.90

    print("\n--- 6B: Explicit Thermal-Sink Diagnostic (gamma_cool=2) & Line-959-Only Reviewer Ablation ---")
    for idx, (name, h, sb, sd) in enumerate(res_6b):
        m = _extract_metrics(h, sb, sd)
        b = h['b']
        print(f"  {name}: U={m['U_rms']:.3f} Pt={h['Pt'][-1]:.2f} (pi={h['pi'][-1]:.2f},pe={h['pe'][-1]:.2f}) | "
              f"b_max={np.max(b):.2e} | sat/M0^2={m['sat_M0']:.2f} sat/Msat^2={m['sat_Ms']:.2f} EB/EK={m['eb_ek']:.2f} | "
              f"Mir/FH/St={m['fm']:.2f}/{m['ff']:.2f}/{m['fs']:.2f} | dE_hf={h['max_dE_hf']:.1e}")
    # Verify explicit cooling recovers wider stable window (~15-20%) at beta_sat ~ 50
    m_cool = _extract_metrics(res_6b[0][1], res_6b[0][2], res_6b[0][3])
    assert m_cool['fs'] > 0.12 and res_6b[0][1]['Pt'][-1] < 1.15
    # Verify exact line-959-only ablation matches reviewer's 0.21-0.33 and ~58/39/3% observation
    abl_sats = [_extract_metrics(r[1], r[2], r[3])['sat_M0'] for r in res_6b[1:]]
    abl_ie   = _extract_metrics(res_6b[4][1], res_6b[4][2], res_6b[4][3])
    assert 0.19 <= min(abl_sats) <= 0.24 and 0.30 <= max(abl_sats) <= 0.36
    assert abs(abl_ie['fm'] - 0.58) < 0.04 and abs(abl_ie['ff'] - 0.39) < 0.04 and abl_ie['fs'] < 0.06

    print("\n--- 6C: Sensitivity to Magnetized Heat-Flux Wavenumber k_par,eff in {1*k0, 2*k0, 4*k0} (Ion-e, trace-pres) ---")
    sens_rows = [
        ("k_par,eff = 1*k0", res_6c[0][1], res_6c[0][2], res_6c[0][3]),
        ("k_par,eff = 2*k0", ion_e_ref[1], ion_e_ref[2], ion_e_ref[3]),
        ("k_par,eff = 4*k0", res_6c[1][1], res_6c[1][2], res_6c[1][3]),
    ]
    gns_s = []; bmax_s = []; sat0_s = []
    for lbl, h, sb, sd in sens_rows:
        m = _extract_metrics(h, sb, sd)
        gns_s.append(m['gn']); bmax_s.append(float(np.max(h['b']))); sat0_s.append(m['sat_M0'])
        print(f"  {lbl}: U={m['U_rms']:.3f} Pt={h['Pt'][-1]:.2f} | b_max={np.max(h['b']):.2e} | "
              f"sat/M0^2={m['sat_M0']:.2f} sat/Msat^2={m['sat_Ms']:.2f} EB/EK={m['eb_ek']:.2f} | "
              f"g*L/U={m['gn']:+.2f} | Mir/FH/St={m['fm']:.2f}/{m['ff']:.2f}/{m['fs']:.2f} | wh_e={np.mean(h['wh'][-8:]):.2f}")
    assert (max(gns_s) - min(gns_s)) / np.mean(gns_s) < 0.15
    assert (max(bmax_s) - min(bmax_s)) / np.mean(bmax_s) < 0.20
    assert (max(sat0_s) - min(sat0_s)) / np.mean(sat0_s) < 0.15


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as pool:
        # Submit all 27 independent heavy runs concurrently across Sections 3A, 4, 5, 6
        fut_3a = [pool.submit(_sec3a_worker, lr) for lr in [0.05, 0.5, 1.5, 3.0, 4.5]]
        fut_4  = [pool.submit(_sec4_worker, kw) for kw in SEC4_JOBS]
        fut_5  = [pool.submit(_sec5_pic_worker, (c[1], c[2], c[3], c[4], c[5], c[6])) for c in SEC5_CASES]
        fut_6  = [pool.submit(_sec6_worker, jb) for jb in (SEC6_JOBS_6A + SEC6_JOBS_6B + SEC6_JOBS_6C)]
        run_section_1()
        run_section_2()
        run_section_3(fut_3a)
        run_section_4(fut_4)
        run_section_5(fut_5)
        run_section_6(fut_6)
    elapsed = time.time() - T_START
    print("\n" + "=" * 94)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total runtime: {elapsed:.1f}s (workers={MAX_WORKERS})")
    print("=" * 94)
    assert elapsed < 300.0, f"Exceeded 5-minute runtime cap: {elapsed:.1f}s"
