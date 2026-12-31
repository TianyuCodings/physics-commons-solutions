#!/usr/bin/env python3
"""
Verification suite for PC-004606 (Revision Round 2):
  Unified Magnetization-Aware Two-Species 10-Moment Closure (UM10) &
  Quasi-Neutral Darwin Reduction (QN-UM10) for Plasma Dynamos.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no external files).
Reproduces every analytical identity, linear/nonlinear benchmark, multi-point 2D
Weibel scaling fit, 1D WKB asymptotic continuation, multi-seed / multi-resolution
3D AP-IMEX QN-UM10 ensemble statistic, and ablation reported in SOLUTION.md and
CHANGES.md with zero per-run retuning, and asserts all claims.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import fft as sfft
from scipy.special import wofz, ive
from scipy.optimize import root, minimize

T_START = time.time()
MAX_WORKERS = int(os.environ.get("VERIFY_WORKERS", min(10, max(1, os.cpu_count() or 4))))

# Analytically fixed Landau-fluid dimensionless coefficients (Sec. 2)
CHI_PAR  = 2.0 / np.sqrt(np.pi)
CHI_SH   = np.sqrt(np.pi) / 2.0
CHI_PERP = 1.0 / np.sqrt(np.pi)

# Analytically derived & literature-sourced subgrid microinstability constants (Sec. 4)
# Mirror near-threshold & large-Delta asymptotes from Rincon, Schekochihin & Cowley (2015) Eq. (21)
C_MIR_THR = np.sqrt(2.0) / (12.0 * np.sqrt(np.pi))   # = 1 / (6 * sqrt(2*pi)) ~ 1 / 15.0398
C_MIR_CAP = 1.0 / (2.0 * np.sqrt(6.0 * np.pi))       # ~ 0.115165 (large-Delta asymptote)
# Oblique firehose peak wavenumber k_par*rho_s = 0.4 from Kunz, Schekochihin & Stone (2014) p. 2
KPAR_RHO_FH = 0.4
C_FH_PREF = KPAR_RHO_FH / np.sqrt(2.0)               # = 0.4 / sqrt(2) ~ 0.282843
# Free-decay rates of microturbulence from Melville, Schekochihin & Kunz (2016) Figs. 4-5 & 8-9
C_DAMP_FH  = 0.90                                     # firehose decay: 0.90 * |Omega| / beta
C_DAMP_MIR = 0.19                                     # mirror decay:   0.19 * |Omega| / beta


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


def inv_gyro(P, qm, Bf, dts):
    """Exact analytic inverse (I - dts * Omega_s * G_b^(2))^{-1}[P] on 3 orthogonal eigenspaces (Sec. 5)."""
    B2 = Bf[0]**2 + Bf[1]**2 + Bf[2]**2
    Bm = np.sqrt(np.maximum(B2, 1e-24))
    th = (qm * Bm) * dts
    bx, by, bz = Bf[0]/Bm, Bf[1]/Bm, Bf[2]/Bm
    Pxx, Pyy, Pzz, Pxy, Pxz, Pyz = P
    tr = (Pxx + Pyy + Pzz) / 3.0
    Sxx, Syy, Szz = Pxx - tr, Pyy - tr, Pzz - tr
    Sxy, Sxz, Syz = Pxy, Pxz, Pyz
    bSb = bx*bx*Sxx + by*by*Syy + bz*bz*Szz + 2.0*(bx*by*Sxy + bx*bz*Sxz + by*bz*Syz)
    c0 = 1.5 * bSb
    S0xx = c0*(bx*bx - 1.0/3.0); S0yy = c0*(by*by - 1.0/3.0); S0zz = c0*(bz*bz - 1.0/3.0)
    S0xy = c0*bx*by; S0xz = c0*bx*bz; S0yz = c0*by*bz
    vx = Sxx*bx + Sxy*by + Sxz*bz - bSb*bx
    vy = Sxy*bx + Syy*by + Syz*bz - bSb*by
    vz = Sxz*bx + Syz*by + Szz*bz - bSb*bz
    S1xx = 2.0*vx*bx; S1yy = 2.0*vy*by; S1zz = 2.0*vz*bz
    S1xy = vx*by + vy*bx; S1xz = vx*bz + vz*bx; S1yz = vy*bz + vz*by
    S2xx = Sxx - S0xx - S1xx; S2yy = Syy - S0yy - S1yy; S2zz = Szz - S0zz - S1zz
    S2xy = Sxy - S0xy - S1xy; S2xz = Sxz - S0xz - S1xz; S2yz = Syz - S0yz - S1yz

    def G2(Txx, Tyy, Tzz, Txy, Txz, Tyz):
        A00 = Txy*bz - Txz*by; A01 = -Txx*bz + Txz*bx; A02 = Txx*by - Txy*bx
        A10 = Tyy*bz - Tyz*by; A11 = -Txy*bz + Tyz*bx; A12 = Txy*by - Tyy*bx
        A20 = Tyz*bz - Tzz*by; A21 = -Txz*bz + Tzz*bx; A22 = Txz*by - Tyz*bx
        return 2.0*A00, 2.0*A11, 2.0*A22, A01+A10, A02+A20, A12+A21

    G1 = G2(S1xx, S1yy, S1zz, S1xy, S1xz, S1yz)
    G2s = G2(S2xx, S2yy, S2zz, S2xy, S2xz, S2yz)
    d1 = 1.0 / (1.0 + th*th)
    d2 = 1.0 / (1.0 + 4.0*th*th)
    return np.stack([
        tr + S0xx + d1*(S1xx + th*G1[0]) + d2*(S2xx + th*G2s[0]),
        tr + S0yy + d1*(S1yy + th*G1[1]) + d2*(S2yy + th*G2s[1]),
        tr + S0zz + d1*(S1zz + th*G1[2]) + d2*(S2zz + th*G2s[2]),
        S0xy + d1*(S1xy + th*G1[3]) + d2*(S2xy + th*G2s[3]),
        S0xz + d1*(S1xz + th*G1[4]) + d2*(S2xz + th*G2s[4]),
        S0yz + d1*(S1yz + th*G1[5]) + d2*(S2yz + th*G2s[5]),
    ], axis=0)


# ==============================================================================
# SECTION 1: ALGEBRAIC, RANK-3 KERNEL, VISCOUS-STRESS & REALIZABILITY THEOREMS
# ==============================================================================
def run_section_1():
    print("=" * 96)
    print("SECTION 1: RANK-3 HEAT-FLUX ALGEBRA, VISCOUS STRESS, RESOLVENT & THERMODYNAMIC THEOREMS")
    print("=" * 96)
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

    # 1B: Rank-2 effective magnetofluid viscosity + AP-IMEX gyration resolvent inversion
    def G_b_rank2(T, b):
        bx_m = np.array([[0.0, -b[2], b[1]], [b[2], 0.0, -b[0]], [-b[1], b[0], 0.0]])
        return T @ bx_m - bx_m @ T

    max_inv_err = 0.0; max_gyro_diss = 0.0; min_visc_diss = 1e9; max_imex_res = 0.0; max_imex_tr = 0.0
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

        # Verify AP-IMEX inv_gyro(P, qm, B, dt) solves (I - th*G_b^(2)) P_sol = P_0 at stiff th ~ 100
        A = rng.normal(size=(3, 3)); P0 = A @ A.T + np.eye(3)
        Bvec = (b * 2.5)[:, None, None, None]
        Parr = np.array([P0[0,0], P0[1,1], P0[2,2], P0[0,1], P0[0,2], P0[1,2]])[:, None, None, None]
        qm_stiff = -3800.0; dts = 0.03
        Psol = inv_gyro(Parr, qm_stiff, Bvec, dts)[:, 0, 0, 0]
        Ps = np.array([[Psol[0], Psol[3], Psol[4]], [Psol[3], Psol[1], Psol[5]], [Psol[4], Psol[5], Psol[2]]])
        max_imex_res = max(max_imex_res, float(np.linalg.norm(Ps - (qm_stiff*2.5*dts)*G_b_rank2(Ps, b) - P0)))
        max_imex_tr  = max(max_imex_tr,  abs(float(np.trace(Ps) - np.trace(P0))))

    assert max_inv_err < 1e-12 and max_gyro_diss < 1e-13 and min_visc_diss > 0.0
    assert max_imex_res < 1e-10 and max_imex_tr < 1e-14
    print(f"  [PASS] Rank-2 viscosity inversion: max_err={max_inv_err:.2e}, max|W:G_b(W)|={max_gyro_diss:.2e}, min(-Pi:grad_u)={min_visc_diss:.4e}")
    print(f"  [PASS] AP-IMEX gyration resolvent (|Om*dt|=285): max_res={max_imex_res:.2e}, max|dTr|={max_imex_tr:.2e}")

    # 1C: Rank-3 Lorentz gyration operator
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

    # 1D: Full 6x6 linearized heat-flux divergence Hermitian PSD check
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

    # 1E: Counterexample
    kp_r = 100.0
    D_bad = np.diag([CHI_PERP, CHI_PERP, CHI_PAR, CHI_PERP, CHI_SH, CHI_SH])
    D_bad[2, 4] += (kp_r / np.sqrt(2.0)) * CHI_SH
    min_eig_bad = float(np.min(np.linalg.eigvalsh(0.5 * (D_bad + D_bad.T))))
    assert min_eig_bad < -1.0
    print(f"  [PASS] Counterexample (naive off-diagonal rank-3 Q^mag at k_perp/k_par=100): min_eig={min_eig_bad:+.2f} < 0")

    # 1F: Nonlinear Gaussian-entropy H-theorem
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
    print("\n" + "=" * 96)
    print("SECTION 2: LINEAR VLASOV-MAXWELL DISPERSION ACROSS ALL 5 REGIMES (FIXED COEFFICIENTS)")
    print("=" * 96)
    v_th = 0.1

    print("\n--- 2A: Unmagnetized Magnetic Landau Damping (Pusztai et al. 2020) ---")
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

    print("\n--- 2F: Subgrid Max Growth Rates vs Full-Stix Kinetic Vlasov (RSC15 Eq. 21 & KSS14 p. 2) ---")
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
# SECTION 3: NONLINEAR 1D-2V VLASOV-MAXWELL vs 1D UM10 + WKB ASYMPTOTIC SCALING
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
    print("\n" + "=" * 96)
    print("SECTION 3: NONLINEAR 1D-2V VLASOV-MAXWELL vs 1D UM10 (MAGNETIZATION, SHEAR & WKB SCALING)")
    print("=" * 96)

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

    # 3B: Exact unmagnetized Vlasov shear flow (Zhou et al. 2022 Eq. 4)
    print("\n--- 3B: Unmagnetized Driven Shear Flow (Zhou et al. 2022 Eq. 4, S0=0.2) ---")
    S0 = 0.2; a0_hat = S0 * np.pi**2; k0 = 2.0 * np.pi
    xi, wi = np.polynomial.hermite.hermgauss(48)
    vx_q = np.sqrt(2.0) * xi; w_v = wi / np.sqrt(np.pi)
    Nx_s = 32; x_s = np.linspace(0.0, 1.0, Nx_s, endpoint=False)
    kx_s = 2.0 * np.pi * np.fft.rfftfreq(Nx_s, d=1.0/Nx_s)

    def exact_shear_at(tau, s0_val=0.2):
        a0h = s0_val * np.pi**2
        arg_d = 0.5 * k0 * vx_q[None,:] * tau; arg_s = k0 * x_s[:,None] - arg_d
        sinc = np.where(np.abs(arg_d) > 1e-10, np.sin(arg_d)/arg_d, 1.0 - arg_d**2/6.0)
        ub = a0h * tau * np.sin(arg_s) * sinc
        uy = np.sum(ub * w_v[None,:], axis=1)
        Pxy = np.sum(vx_q[None,:] * (ub - uy[:,None]) * w_v[None,:], axis=1)
        Pyy = 1.0 + np.sum((ub - uy[:,None])**2 * w_v[None,:], axis=1)
        tr2 = 0.5*(1.0 + Pyy); rad = np.sqrt(0.25*(1.0-Pyy)**2 + Pxy**2)
        lams = np.sort(np.stack([tr2+rad, tr2-rad, np.ones(Nx_s)], axis=-1), axis=-1)
        D = float(np.sqrt(np.mean((lams[:,2]/(0.5*(lams[:,0]+lams[:,1])))**2)) - 1.0)
        return float(np.sqrt(np.mean(uy**2))), float(np.mean(Pyy)), D

    def fluid_shear_1d(mode, tau_list, s0_val=0.2, dt=0.002, return_curve=False):
        a0h = s0_val * np.pi**2
        uy = np.zeros(Nx_s); Pxx = np.ones(Nx_s); Pyy = np.ones(Nx_s); Pzz = np.ones(Nx_s); Pxy = np.zeros(Nx_s)
        ay = a0h * np.sin(k0 * x_s); vtb = np.sqrt(2.0)
        nsteps = int(round(max(tau_list) / dt))
        def ddx(f): return np.fft.irfft(1j*kx_s*np.fft.rfft(f), n=Nx_s)
        out = {}; ts_c = np.zeros(nsteps+1); Ds_c = np.zeros(nsteps+1)
        for s in range(nsteps + 1):
            t_cur = s * dt
            tr2 = 0.5*(Pxx+Pyy); rad = np.sqrt(0.25*(Pxx-Pyy)**2 + Pxy**2)
            lams = np.sort(np.stack([tr2+rad, tr2-rad, Pzz], axis=-1), axis=-1)
            D = float(np.sqrt(np.mean((lams[:,2]/(0.5*(lams[:,0]+lams[:,1])))**2)) - 1.0)
            ts_c[s] = t_cur; Ds_c[s] = D
            for tl in tau_list:
                if abs(t_cur - tl) < 0.5 * dt:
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
        return (out, ts_c, Ds_c) if return_curve else out

    taus = [0.20, 0.42, 0.60, 1.50]
    u_res, ts_u02, Ds_u02 = fluid_shear_1d('UM10', taus, s0_val=0.2, dt=0.001, return_curve=True)
    w_res = fluid_shear_1d('Wang', taus, s0_val=0.2, dt=0.002)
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

    # 3C: Finite-tau kappa(tau) = d ln Delta / d ln tau & pair-plasma WKB-UM10 asymptotic convergence (L/de = 64..65536)
    print("\n--- 3C: Finite-tau Anisotropy Exponent kappa(tau) & WKB-UM10 Asymptotic Continuation (L/de=64..65536) ---")
    taus_k = [0.02, 0.04, 0.10, 0.20, 0.35, 0.50, 0.70]
    print(f"  {'tau':>5} {'D_Vlasov':>9} {'D_UM10':>9} {'kappa_Vlasov':>13} {'kappa_UM10':>11}")
    pt = pde = pdu = None
    k_small_u = k_post_u = 0.0
    for tk in taus_k:
        de = exact_shear_at(tk)[2]; du = float(np.interp(tk, ts_u02, Ds_u02))
        if pt is not None:
            ke = np.log(de/pde)/np.log(tk/pt); ku = np.log(du/pdu)/np.log(tk/pt)
            if abs(tk - 0.04) < 1e-6: k_small_u = ku
            if abs(tk - 0.50) < 1e-6: k_post_u = ku
            print(f"  {tk:5.2f} {de:9.4f} {du:9.4f} {ke:13.3f} {ku:11.3f}")
        else:
            print(f"  {tk:5.2f} {de:9.4f} {du:9.4f} {'---':>13} {'---':>11}")
        pt, pde, pdu = tk, de, du
    assert k_small_u > 1.85 and k_post_u < 1.15

    v_th_wkb = np.sqrt(2.0/16.0)
    def g_pair_um10(Delta):
        if Delta <= 1e-6: return 0.0
        ks = np.linspace(1e-4*np.sqrt(2*Delta), 0.99*np.sqrt(2*Delta), 70)
        best = 0.0
        for kd in ks:
            g0 = (1.0/np.sqrt(np.pi))*kd*v_th_wkb*max(2*Delta - kd**2, 1e-9)/(2.0*(1.0+Delta))
            sol = root(lambda g: [np.real(max(g[0],1e-15)**2 + kd**2 + 2.0 - 2.0*(1.0+Delta)*R_um10(1j*max(g[0],1e-15)/(kd*v_th_wkb)))], [g0], tol=1e-11)
            if sol.success and sol.x[0] > best: best = float(sol.x[0])
        return best
    Ds_g = np.concatenate([[0.0], np.geomspace(1e-4, 1.5, 100)])
    gs_g = np.array([g_pair_um10(d) for d in Ds_g])
    gs02 = np.interp(Ds_u02, Ds_g, gs_g)
    acc02 = np.cumsum(2.0 * gs02 * (128.0 / 0.25) * (ts_u02[1] - ts_u02[0]))
    C_thr = float(np.interp(0.397, ts_u02, acc02))
    def wkb_tau(ts_a, Ds_a, L_de_val):
        gs_a = np.interp(Ds_a, Ds_g, gs_g)
        acc = np.cumsum(2.0 * gs_a * (L_de_val / 0.25) * (ts_a[1] - ts_a[0]))
        return float(np.interp(C_thr, acc, ts_a))

    print(f"  Pair-plasma WKB-UM10 continuation (C_thr={C_thr:.3f} calibrated at L/de=128, S0=0.2):")
    Ldes_wkb = [64, 128, 256, 384, 512, 1024, 4096, 16384, 65536]
    pL = ptw = None; sl_asym_L = 0.0
    for L_ in Ldes_wkb:
        tw = wkb_tau(ts_u02, Ds_u02, L_)
        sl_s = f"{np.log(tw/ptw)/np.log(L_/pL):+.4f}" if pL else "    ---"
        if L_ == 65536: sl_asym_L = float(np.log(tw/ptw)/np.log(L_/pL))
        print(f"    L/de={L_:6d}: tau_lin={tw:.4f} (local L/de slope={sl_s}; asymptotic -1/4=-0.2500)")
        pL, ptw = L_, tw
    S0s_wkb = np.array([0.10, 0.15, 0.20, 0.30, 0.40])
    s_curves = [fluid_shear_1d('UM10', [1.4], s0_val=float(s), dt=0.001, return_curve=True)[1:] for s in S0s_wkb]
    sl_asym_S = 0.0
    for L_ in [64, 384, 16384, 65536]:
        tws = np.array([wkb_tau(tc, dc, L_) for tc, dc in s_curves])
        sl_s = float(np.polyfit(np.log(S0s_wkb), np.log(tws), 1)[0])
        if L_ == 65536: sl_asym_S = sl_s
        print(f"    WKB S0 scan (L/de={L_:5d}): slope = {sl_s:+.4f} (asymptotic -3/8=-0.3750)")
    assert -0.28 <= sl_asym_L <= -0.24 and -0.41 <= sl_asym_S <= -0.36


# ==============================================================================
# SECTION 4: 2D ZHOU (2022) / HANEBRING (2026) WEIBEL BENCHMARK & MULTI-POINT SCALING
# ==============================================================================
def run_2d_weibel_bench(L_de=128.0, S0=0.2, N=56, closure_type='UM10', k0_wang=1.3,
                        tmax_norm=0.72, dt=0.40, beta_e0_inv=1.0e-4, thermal_floor=1.0e-4, seed=42):
    theta_e = 1.0 / 16.0
    L = L_de; dx = L / N; x = np.arange(N)*dx; k0 = 2.0*np.pi/L
    kx = 2.0*np.pi*np.fft.fftfreq(N, d=dx); ky = 2.0*np.pi*np.fft.rfftfreq(N, d=dx)
    KX, KY = np.meshgrid(kx, ky, indexing='ij')
    K2 = KX**2 + KY**2; K = np.sqrt(K2); K_safe = np.where(K > 0, K, 1.0)
    khx, khy = KX/K_safe, KY/K_safe
    khx2, khy2, khxy = khx*khx, khy*khy, khx*khy; kh_diff = khx2 - khy2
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
    Y = np.zeros((17, N, N))
    Y[2] = Bz
    for idx_sp, q in [(0, -1.0), (1, +1.0)]:
        o = 3 + 7*idx_sp; s = np.sign(q)
        Y[o+0] = n0; Y[o+1] = s*0.5*Jx0/n0; Y[o+2] = s*0.5*Jy0/n0
        Y[o+3] = p0; Y[o+4] = p0; Y[o+5] = p0; Y[o+6] = 0.0

    ix_list = [1, 2, 3, 4, 5, 7, 8, 9, 10, 12]
    iy_list = [0, 2, 3, 4, 6, 7, 8, 9, 11, 12]
    is_um10 = (closure_type != 'Wang_k0')

    def rhs(Ys):
        Ex_f, Ey_f, Bz_f = Ys[0], Ys[1], Ys[2]
        ne, uxe, uye, Pxxe, Pyye, Pzze, Pxye = Ys[3:10]
        np_, uxp, uyp, Pxxp, Pyyp, Pzzp, Pxyp = Ys[10:17]
        if is_um10:
            inv_ne = 1.0 / ne; inv_np = 1.0 / np_
            fwd_in = np.stack([
                Ex_f, Ey_f, Bz_f, uxe, uye, Pxxe, Pyye, Pxye, uxp, uyp, Pxxp, Pyyp, Pxyp,
                ne*uxe, uxe*Pxxe, uxe*Pyye, uxe*Pzze, uxe*Pxye,
                np_*uxp, uxp*Pxxp, uxp*Pyyp, uxp*Pzzp, uxp*Pxyp,
                ne*uye, uye*Pxxe, uye*Pyye, uye*Pzze, uye*Pxye,
                np_*uyp, uyp*Pxxp, uyp*Pyyp, uyp*Pzzp, uyp*Pxyp,
                Pxxe*inv_ne, Pyye*inv_ne, Pzze*inv_ne, Pxye*inv_ne,
                Pxxp*inv_np, Pyyp*inv_np, Pzzp*inv_np, Pxyp*inv_np,
            ], axis=0)
        else:
            fwd_in = np.stack([
                Ex_f, Ey_f, Bz_f, uxe, uye, Pxxe, Pyye, Pxye, uxp, uyp, Pxxp, Pyyp, Pxyp,
                ne*uxe, uxe*Pxxe, uxe*Pyye, uxe*Pzze, uxe*Pxye,
                np_*uxp, uxp*Pxxp, uxp*Pyyp, uxp*Pzzp, uxp*Pxyp,
                ne*uye, uye*Pxxe, uye*Pyye, uye*Pzze, uye*Pxye,
                np_*uyp, uyp*Pxxp, uyp*Pyyp, uyp*Pzzp, uyp*Pxyp,
            ], axis=0)
        fk = r2(fwd_in)
        dk_x = iKX * fk[ix_list]; dk_y = iKY * fk[iy_list]
        divf_k = iKX * fk[13:23] + iKY * fk[23:33]
        if is_um10:
            Om2 = float(np.mean(Bz_f**2))
            dqk_list = []
            for sp_i, (n_s, Pxx_s, Pyy_s, Pzz_s) in enumerate([(ne, Pxxe, Pyye, Pzze), (np_, Pxxp, Pyyp, Pzzp)]):
                p_s = (Pxx_s + Pyy_s + Pzz_s) / 3.0
                nb = float(np.mean(n_s))
                vtb = float(np.mean(np.sqrt(np.maximum(2.0*p_s/n_s, 1e-12))))
                Tk = fk[33 + 4*sp_i : 37 + 4*sp_i] * dealias
                Txx, Tyy, Tzz, Txy = Tk
                T_kk = khx2*Txx + 2.0*khxy*Txy + khy2*Tyy
                T_kt = -khxy*Txx + kh_diff*Txy + khxy*Tyy
                T_tt = khy2*Txx - 2.0*khxy*Txy + khx2*Tyy
                kv2 = np.maximum(K2*(vtb*vtb), 1e-30)
                x2p = Om2/(CHI_PAR**2*kv2); x2s = Om2/(CHI_SH**2*kv2); x2r = Om2/(CHI_PERP**2*kv2)
                wp = 0.75/(1+x2p)+0.25/(1+9*x2p); ws = 0.25/(1+x2s)+0.75/(1+9*x2s); wr = 0.25/(1+x2r)+0.75/(1+9*x2r)
                pref = K*(nb*vtb)
                D_kk = pref*CHI_PAR*wp*T_kk; D_kt = pref*CHI_SH*ws*T_kt; D_tt = pref*CHI_PERP*wr*T_tt; D_zz = pref*CHI_PERP*(1.0/(1+x2r))*Tzz
                dqk = np.stack([
                    khx2*D_kk - 2.0*khxy*D_kt + khy2*D_tt,
                    khy2*D_kk + 2.0*khxy*D_kt + khx2*D_tt,
                    D_zz,
                    khxy*D_kk + kh_diff*D_kt - khxy*D_tt
                ], axis=0)
                dqk[:, 0, 0] = 0.0
                dqk_list.append(dqk)
            inv_out = ir2(np.concatenate([dk_x, dk_y, divf_k, dqk_list[0], dqk_list[1]], axis=0))
        else:
            inv_out = ir2(np.concatenate([dk_x, dk_y, divf_k], axis=0))
        Ey_x, Bz_x, uxe_x, uye_x, Pxxe_x, Pxye_x, uxp_x, uyp_x, Pxxp_x, Pxyp_x = inv_out[0:10]
        Ex_y, Bz_y, uxe_y, uye_y, Pyye_y, Pxye_y, uxp_y, uyp_y, Pyyp_y, Pxyp_y = inv_out[10:20]
        divfe = inv_out[20:25]; divfp = inv_out[25:30]
        if is_um10:
            dqxxe, dqyye, dqzze, dqxye = inv_out[30:34]
            dqxxp, dqyyp, dqzzp, dqxyp = inv_out[34:38]
        else:
            pe = (Pxxe+Pyye+Pzze)/3.0; nue = k0_wang*k0*np.sqrt(np.maximum(2.0*pe/ne, 1e-12))/np.sqrt(2.0)
            dqxxe, dqyye, dqzze, dqxye = nue*(Pxxe-pe), nue*(Pyye-pe), nue*(Pzze-pe), nue*Pxye
            pp = (Pxxp+Pyyp+Pzzp)/3.0; nup = k0_wang*k0*np.sqrt(np.maximum(2.0*pp/np_, 1e-12))/np.sqrt(2.0)
            dqxxp, dqyyp, dqzzp, dqxyp = nup*(Pxxp-pp), nup*(Pyyp-pp), nup*(Pzzp-pp), nup*Pxyp

        dY = np.empty_like(Ys)
        Jx = -ne*uxe + np_*uxp; Jy = -ne*uye + np_*uyp
        dY[0] = Bz_y - Jx; dY[1] = -Bz_x - Jy; dY[2] = -(Ey_x - Ex_y)
        dY[3] = -divfe[0]
        dY[4] = -(uxe*uxe_x + uye*uxe_y) - (Pxxe_x + Pxye_y)/ne - (Ex_f + uye*Bz_f)
        dY[5] = -(uxe*uye_x + uye*uye_y) - (Pxye_x + Pyye_y)/ne - (Ey_f - uxe*Bz_f) + ay_ext
        dY[6] = -divfe[1] - 2.0*(Pxxe*uxe_x + Pxye*uxe_y) - dqxxe - 2.0*Pxye*Bz_f
        dY[7] = -divfe[2] - 2.0*(Pxye*uye_x + Pyye*uye_y) - dqyye + 2.0*Pxye*Bz_f
        dY[8] = -divfe[3] - dqzze
        dY[9] = -divfe[4] - (Pxxe*uye_x + Pxye*uye_y + Pxye*uxe_x + Pyye*uxe_y) - dqxye - (Pyye - Pxxe)*Bz_f
        dY[10] = -divfp[0]
        dY[11] = -(uxp*uxp_x + uyp*uxp_y) - (Pxxp_x + Pxyp_y)/np_ + (Ex_f + uyp*Bz_f)
        dY[12] = -(uxp*uyp_x + uyp*uyp_y) - (Pxyp_x + Pyyp_y)/np_ + (Ey_f - uxp*Bz_f) + ay_ext
        dY[13] = -divfp[1] - 2.0*(Pxxp*uxp_x + Pxyp*uxp_y) - dqxxp + 2.0*Pxyp*Bz_f
        dY[14] = -divfp[2] - 2.0*(Pxyp*uyp_x + Pyyp*uyp_y) - dqyyp - 2.0*Pxyp*Bz_f
        dY[15] = -divfp[3] - dqzzp
        dY[16] = -divfp[4] - (Pxxp*uyp_x + Pxyp*uyp_y + Pxyp*uxp_x + Pyyp*uxp_y) - dqxyp + (Pyyp - Pxxp)*Bz_f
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


def _sec4_worker(args):
    key, kw = args
    return key, kw, run_2d_weibel_bench(**kw)


# Ordered longest-first inside pool submission; dictionary-keyed for clean assembly
SEC4_SPECS = [
    # Pre-plateau S0 scan at L/de=384 (N=128, dt=0.55) -- L384_S020 also serves as the L/de=384 point in 4B!
    ("L384_S010", dict(L_de=384.0, S0=0.10, N=128, closure_type='UM10', tmax_norm=0.45, dt=0.55)),
    ("L384_S015", dict(L_de=384.0, S0=0.15, N=128, closure_type='UM10', tmax_norm=0.39, dt=0.55)),
    ("L384_S020", dict(L_de=384.0, S0=0.20, N=128, closure_type='UM10', tmax_norm=0.35, dt=0.55)),
    ("L384_S030", dict(L_de=384.0, S0=0.30, N=128, closure_type='UM10', tmax_norm=0.30, dt=0.55)),
    ("L384_S040", dict(L_de=384.0, S0=0.40, N=128, closure_type='UM10', tmax_norm=0.27, dt=0.55)),
    # L/de scan at S0=0.20 across 8 points (32..384)
    ("L256_S020", dict(L_de=256.0, S0=0.20, N=96,  closure_type='UM10', tmax_norm=0.48, dt=0.50)),
    ("L192_S020", dict(L_de=192.0, S0=0.20, N=80,  closure_type='UM10', tmax_norm=0.56, dt=0.45)),
    ("L128_S020", dict(L_de=128.0, S0=0.20, N=56,  closure_type='UM10', tmax_norm=0.68, dt=0.40)),
    ("L096_S020", dict(L_de=96.0,  S0=0.20, N=56,  closure_type='UM10', tmax_norm=0.72, dt=0.40)),
    ("L064_S020", dict(L_de=64.0,  S0=0.20, N=48,  closure_type='UM10', tmax_norm=0.82, dt=0.40)),
    ("L048_S020", dict(L_de=48.0,  S0=0.20, N=40,  closure_type='UM10', tmax_norm=0.95, dt=0.40)),
    ("L032_S020", dict(L_de=32.0,  S0=0.20, N=32,  closure_type='UM10', tmax_norm=1.15, dt=0.40)),
    # Post-plateau S0 scan at L/de=64 (N=48, dt=0.40)
    ("L064_S010", dict(L_de=64.0,  S0=0.10, N=48,  closure_type='UM10', tmax_norm=1.25, dt=0.40)),
    ("L064_S015", dict(L_de=64.0,  S0=0.15, N=48,  closure_type='UM10', tmax_norm=0.95, dt=0.40)),
    ("L064_S030", dict(L_de=64.0,  S0=0.30, N=48,  closure_type='UM10', tmax_norm=0.72, dt=0.40)),
    ("L064_S040", dict(L_de=64.0,  S0=0.40, N=48,  closure_type='UM10', tmax_norm=0.62, dt=0.40)),
    # Noiseless Hanebring (2026) App. A + Wang k0=1.3 comparisons
    ("NL_UM10",   dict(L_de=128.0, S0=0.20, N=56,  closure_type='UM10',    tmax_norm=0.84, dt=0.40, beta_e0_inv=1.41e-6, thermal_floor=0.0)),
    ("NL_Wang",   dict(L_de=128.0, S0=0.20, N=56,  closure_type='Wang_k0', k0_wang=1.3, tmax_norm=0.84, dt=0.40, beta_e0_inv=1.41e-6, thermal_floor=0.0)),
    ("L128_Wang", dict(L_de=128.0, S0=0.20, N=56,  closure_type='Wang_k0', k0_wang=1.3, tmax_norm=0.68, dt=0.40)),
    ("L064_Wang", dict(L_de=64.0,  S0=0.20, N=48,  closure_type='Wang_k0', k0_wang=1.3, tmax_norm=0.82, dt=0.40)),
]


def _fit_powerlaw(xs, ys):
    lx, ly = np.log(np.asarray(xs, float)), np.log(np.asarray(ys, float))
    (slope, intercept), cov = np.polyfit(lx, ly, 1, cov=True)
    se = float(np.sqrt(cov[0, 0]))
    r2 = float(1.0 - np.sum((ly - (slope*lx + intercept))**2) / np.sum((ly - np.mean(ly))**2))
    return float(slope), se, r2


def run_section_4(fut_4):
    print("\n" + "=" * 96)
    print("SECTION 4: 2D ZHOU (2022) / HANEBRING (2026) WEIBEL BENCHMARK & MULTI-POINT SCALING FITS")
    print("=" * 96)
    res = {}
    for f in fut_4:
        k_, kw_, r_ = f.result()
        res[k_] = (kw_, r_)

    print("\n--- 4A: Noiseless Setup (Hanebring 2026 App. A: L/de=128, S0=0.2, beta_e0^-1=1.41e-6) ---")
    r_u_nl = res["NL_UM10"][1]; r_w_nl = res["NL_Wang"][1]
    print(f"  UM10 (fixed)    : D(0.42)={r_u_nl['D042']:.3f} | tau_lin={r_u_nl['tau_lin']:.3f} | g_max/w_pe={r_u_nl['g_max']:.4f} | b_sat={r_u_nl['b_sat']:.3e}")
    print(f"  Wang k0=1.3     : D(0.42)={r_w_nl['D042']:.3f} | tau_lin={r_w_nl['tau_lin']:.3f} | g_max/w_pe={r_w_nl['g_max']:.4f} | b_sat={r_w_nl['b_sat']:.3e}")
    assert 0.028 <= r_u_nl['g_max'] <= 0.042 and r_w_nl['g_max'] > 0.050 and abs(r_u_nl['D042'] - 0.397) < 0.03

    print("\n--- 4B: 8-Point L/de Scan at S0=0.20 (Post-Plateau 32..192 -> Pre-Plateau 192..384) ---")
    lde_keys = ["L032_S020", "L048_S020", "L064_S020", "L096_S020", "L128_S020", "L192_S020", "L256_S020", "L384_S020"]
    print(f"  {'L/de':>5} {'N':>4} {'tau_lin':>8} {'D_lin':>7} {'D_max':>7} {'k_pk*de':>8} {'g_max/wpe':>10} {'b_tot_sat':>10}")
    xs_L, ts_L, ds_L, gs_L = [], [], [], []
    for k_ in lde_keys:
        kw_, r_ = res[k_]
        xs_L.append(kw_['L_de']); ts_L.append(r_['tau_lin']); ds_L.append(r_['D_max']); gs_L.append(r_['g_max'])
        print(f"  {kw_['L_de']:5.0f} {kw_['N']:4d} {r_['tau_lin']:8.4f} {r_['D_lin']:7.4f} {r_['D_max']:7.4f} {r_['k_pk']:8.3f} {r_['g_max']:10.5f} {r_['b_sat']:10.3e}")
    for lbl, k_ in [("Wang k0=1.3 L/de=128", "L128_Wang"), ("Wang k0=1.3 L/de= 64", "L064_Wang")]:
        _, r_ = res[k_]
        print(f"  {lbl}: tau_lin={r_['tau_lin']:.4f} | D_max={r_['D_max']:.4f} | k_pk*de={r_['k_pk']:.3f} | g_max={r_['g_max']:.5f} | b_sat={r_['b_sat']:.3e}")

    xs_L = np.array(xs_L); ts_L = np.array(ts_L); ds_L = np.array(ds_L); gs_L = np.array(gs_L)
    sl_post_all, se_post_all, r2_post_all = _fit_powerlaw(xs_L[xs_L <= 192], ts_L[xs_L <= 192])
    sl_post_48,  se_post_48,  r2_post_48  = _fit_powerlaw(xs_L[(xs_L >= 48) & (xs_L <= 192)], ts_L[(xs_L >= 48) & (xs_L <= 192)])
    sl_pre_L,    se_pre_L,    r2_pre_L    = _fit_powerlaw(xs_L[xs_L >= 192], ts_L[xs_L >= 192])
    sl_all_L,    se_all_L,    r2_all_L    = _fit_powerlaw(xs_L, ts_L)
    sl_256_384 = float(np.log(ts_L[-1]/ts_L[-2]) / np.log(xs_L[-1]/xs_L[-2]))
    print(f"  Fit tau_lin vs L/de post-plateau (32..192, n=6): slope = {sl_post_all:+.4f} +/- {se_post_all:.4f} (R^2={r2_post_all:.4f}; Zhou22 post-plateau=-0.50)")
    print(f"  Fit tau_lin vs L/de post-plateau (48..192, n=5): slope = {sl_post_48:+.4f} +/- {se_post_48:.4f} (R^2={r2_post_48:.4f})")
    print(f"  Fit tau_lin vs L/de pre-plateau (192..384, n=3): slope = {sl_pre_L:+.4f} +/- {se_pre_L:.4f} (R^2={r2_pre_L:.4f}; 256->384 local={sl_256_384:+.4f})")
    print(f"  Fit tau_lin vs L/de full range   (32..384, n=8): slope = {sl_all_L:+.4f} +/- {se_all_L:.4f} (R^2={r2_all_L:.4f})")

    # Key baseline target checks at L/de=128, S0=0.2
    r128 = res["L128_S020"][1]
    assert 0.36 <= r128['tau_lin'] <= 0.45 and 0.50 <= r128['k_pk'] <= 0.65 and 0.030 <= r128['g_max'] <= 0.040
    assert -0.65 <= sl_post_all <= -0.42 and sl_pre_L > sl_post_all  # monotonic flattening entering pre-plateau

    print("\n--- 4C: 5-Point S0 Scans (S0 in {0.10, 0.15, 0.20, 0.30, 0.40}) at L/de=64 (Post) vs L/de=384 (Pre) ---")
    for tag, keys_s in [
        ("Post-plateau L/de= 64 (N=48) ", ["L064_S010", "L064_S015", "L064_S020", "L064_S030", "L064_S040"]),
        ("Pre-plateau  L/de=384 (N=128)", ["L384_S010", "L384_S015", "L384_S020", "L384_S030", "L384_S040"]),
    ]:
        print(f"  {tag}:")
        xs_s, ts_s, ds_s, gs_s = [], [], [], []
        for k_ in keys_s:
            kw_, r_ = res[k_]
            xs_s.append(kw_['S0']); ts_s.append(r_['tau_lin']); ds_s.append(r_['D_max']); gs_s.append(r_['g_max'])
            print(f"    S0={kw_['S0']:.2f}: tau_lin={r_['tau_lin']:.4f} | D_max={r_['D_max']:.4f} | k_pk*de={r_['k_pk']:.3f} | g_max={r_['g_max']:.5f} | b_sat={r_['b_sat']:.3e}")
        st, set_, r2t = _fit_powerlaw(xs_s, ts_s)
        sd, sed, r2d  = _fit_powerlaw(xs_s, ds_s)
        sg, seg, r2g  = _fit_powerlaw(xs_s, gs_s)
        print(f"    -> tau_lin ~ S0^({st:+.4f} +/- {set_:.4f}) [R^2={r2t:.4f}] | D_max ~ S0^({sd:+.4f}) | g_max ~ S0^({sg:+.4f})")
        if "64" in tag:
            sl_S64 = st
        else:
            sl_S384 = st; r2_S384 = r2t
    assert -0.62 <= sl_S64 <= -0.46          # post-plateau steeper than -3/8
    assert -0.43 <= sl_S384 <= -0.35 and r2_S384 > 0.995  # pre-plateau approaches asymptotic -3/8 = -0.375
    assert sl_S384 > sl_S64 + 0.10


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
    print("\n" + "=" * 96)
    print("SECTION 5: MATCHED 1D-3V HYBRID-PIC vs UM10 SUBGRID vs HARD-WALL vs CGL (ZERO PER-RUN RETUNING)")
    print("=" * 96)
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
# SECTION 6: 3D QN-UM10 FLUCTUATION DYNAMO (AP-IMEX, RESOLUTION-INDEPENDENT IC/FORCING)
# ==============================================================================
def run_3d_qn_um10(N=12, L_de=126.0, mi_me=1.0, f_amp=0.22, T_phys=24.0,
                   beta_inv_0=1e-5, cool_rate=0.0, kpe_mult=2.0,
                   scheme='imex', res_indep=True, seed=42):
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
    iKX = 1j*KX*dealias; iKY = 1j*KY*dealias; iKZ = 1j*KZ*dealias
    K2_safe = np.where(K2 > 0, K2, 1.0)

    m_i = mi_me/(1.0+mi_me); m_e = 1.0/(1.0+mi_me)
    d_e = L/L_de; e_chg = np.sqrt(m_e)/d_e; d_eff2 = m_i*m_e/(e_chg**2)
    alpha_H = (m_i-m_e)/(m_i+m_e); inv_darwin = dealias/(1.0 + K2*d_eff2); p0_s = 0.5
    s3 = (N, N, N); ax3 = (-3, -2, -1)
    def r3(a): return sfft.rfftn(a, axes=ax3, workers=1)
    def ir3(ak): return sfft.irfftn(ak, s=s3, axes=ax3, workers=1)

    def proj(v):
        vk = r3(v) * dealias
        kd = (KX*vk[0] + KY*vk[1] + KZ*vk[2]) / K2_safe; kd[0,0,0] = 0.0
        vk[0] -= KX*kd; vk[1] -= KY*kd; vk[2] -= KZ*kd; vk[:,0,0,0] = 0.0
        return ir3(vk)

    if res_indep:
        # Resolution-independent canonical low-k Fourier-space initial B (0.5 <= |n| <= 3.5)
        rng_B = np.random.default_rng(seed * 100003 + 17)
        Bk = np.zeros((3,) + K.shape, dtype=complex)
        for nx in range(-3, 4):
            for ny in range(-3, 4):
                for nz in range(0, 4):
                    if 0.25 <= nx*nx + ny*ny + nz*nz <= 12.25:
                        vals = rng_B.normal(0.0, 1.0, (3, 2))
                        cval = vals[:, 0] + 1j * vals[:, 1]
                        if nz == 0:
                            if (nx < 0) or (nx == 0 and ny < 0): continue
                            ix, iy = nx % N, ny % N; Bk[:, ix, iy, 0] = cval
                            ixm, iym = (-nx) % N, (-ny) % N
                            if (ixm, iym) != (ix, iy): Bk[:, ixm, iym, 0] = np.conj(cval)
                            else: Bk[:, ix, iy, 0] = vals[:, 0]
                        else:
                            Bk[:, nx % N, ny % N, nz] = cval
        B = proj(ir3(Bk * (N**3)))
        B *= np.sqrt(beta_inv_0 / (0.5*np.mean(np.sum(B**2, axis=0))/(2.0*p0_s)))

        # Resolution-independent continuous-time OU forcing on fixed dt_f = 0.04
        dt_f = 0.04; gamma_f = 0.25; n_f = int(np.ceil(T_phys / dt_f)) + 2
        rng_f = np.random.default_rng(seed * 100003 + 91)
        fp_hist = np.zeros((n_f, 6, 2)); fp_hist[0] = rng_f.normal(0.0, 1.0, (6, 2))
        df_f = np.exp(-gamma_f * dt_f); sf_f = np.sqrt(max(1.0 - df_f**2, 0.0))
        for k_t in range(1, n_f):
            fp_hist[k_t] = fp_hist[k_t - 1]*df_f + sf_f*rng_f.normal(0.0, 1.0, (6, 2))
        def get_fp(t_cur):
            idx = t_cur / dt_f; i0 = min(int(idx), n_f - 2); frac = idx - i0
            return (1.0 - frac)*fp_hist[i0] + frac*fp_hist[i0 + 1]
    else:
        # Legacy N-coupled RNG (ONLY for diagnostic reproduction of Round-2 reviewer observation in 6C)
        rng_leg = np.random.default_rng(seed)
        B = rng_leg.normal(0.0, 1.0, (3, N, N, N))
        ms = (K >= 0.5*k0) & (K <= 3.5*k0)
        B = proj(ir3(r3(B) * ms))
        B *= np.sqrt(beta_inv_0 / (0.5*np.mean(np.sum(B**2, axis=0))/(2.0*p0_s)))
        fp_leg = rng_leg.normal(0.0, 1.0, (6, 2)); gamma_f = 0.25

    u = np.zeros((3, N, N, N))
    Pi = np.zeros((6, N, N, N)); Pi[0] = Pi[1] = Pi[2] = p0_s
    Pe = np.zeros((6, N, N, N)); Pe[0] = Pe[1] = Pe[2] = p0_s
    Wi = np.full((N, N, N), 1e-5); We = np.full((N, N, N), 1e-5)
    x1 = np.arange(N)*dx; X, Y, Z = np.meshgrid(x1, x1, x1, indexing='ij')
    cX, sX = np.cos(k0*X), np.sin(k0*X); cY, sY = np.cos(k0*Y), np.sin(k0*Y); cZ, sZ = np.cos(k0*Z), np.sin(k0*Z)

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
        p = np.maximum((P[0]+P[1]+P[2])/3.0, 1e-6); vtb = float(np.mean(np.sqrt(2.0*p/ms_)))
        B2 = Bf[0]**2 + Bf[1]**2 + Bf[2]**2; Om2 = (qs_/ms_)**2 * float(np.mean(B2))
        Tk = r3(P) * dealias; Txx,Tyy,Tzz,Txy,Txz,Tyz = Tk
        wx=Txx*khx+Txy*khy+Txz*khz; wy=Txy*khx+Tyy*khy+Tyz*khz; wz=Txz*khx+Tyz*khy+Tzz*khz
        sp_=khx*wx+khy*wy+khz*wz; vx_=wx-sp_*khx; vy_=wy-sp_*khy; vz_=wz-sp_*khz
        Pp = np.stack([sp_*khx*khx, sp_*khy*khy, sp_*khz*khz, sp_*khx*khy, sp_*khx*khz, sp_*khy*khz], axis=0)
        Ps = np.stack([2*khx*vx_, 2*khy*vy_, 2*khz*vz_, khx*vy_+khy*vx_, khx*vz_+khz*vx_, khy*vz_+khz*vy_], axis=0)
        Pr = Tk - Pp - Ps
        kv2 = np.maximum(K2*(vtb*vtb), 1e-30)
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
            grads = ir3(np.concatenate([iKX*sc_k, iKY*sc_k, iKZ*sc_k], axis=0))
            bg_all = bx*grads[0:3] + by*grads[3:6] + bz*grads[6:9]
            Oml2 = (qs_/ms_)**2*B2; wmir = Oml2/(Oml2 + 0.5*kpe**2*vp**2 + 1e-30)
            qp0 = -(CHI_PAR/kpe)*vp*bg_all[0]*wmir
            qr0 = -(CHI_PERP/kpe)*vp*(bg_all[1] - pr*(1.0-pr/pp)*bg_all[2])*wmir
            pi_ = (pp+2*pr)/3.0; qfs = pi_*vp
            qcap = np.minimum(qfs, 3.0*pi_*vp/np.maximum(2.0*pi_/np.maximum(B2,1e-24), 1.0)) if qs_<0 else qfs
            qp = qp0/np.sqrt(1.0+(qp0/np.maximum(qcap,1e-12))**2)
            qr = qr0/np.sqrt(1.0+(qr0/np.maximum(qcap,1e-12))**2)
            wh_r = float(np.sqrt(np.mean(qp**2))/max(np.sqrt(np.mean(qp0**2)), 1e-12))
            vk = r3(np.stack([bx,by,bz,qp*bx,qp*by,qp*bz,qr*bx,qr*by,qr*bz], axis=0))
            divs = ir3(np.stack([iKX*vk[0]+iKY*vk[1]+iKZ*vk[2], iKX*vk[3]+iKY*vk[4]+iKZ*vk[5], iKX*vk[6]+iKY*vk[7]+iKZ*vk[8]], axis=0))
            raw_dpp = w_mb*dts*(-divs[1] + 2.0*qr*divs[0]); raw_dpr = w_mb*dts*(-divs[2] - qr*divs[0])
            s_lim = min(1.0, 0.25/max(float(np.max(np.abs(raw_dpp)/pp)), float(np.max(np.abs(raw_dpr)/pr)), 1e-12))
            dpp = s_lim*raw_dpp; dpr = s_lim*raw_dpr
            Pout = Pout + np.stack([dpp*bx*bx+dpr*(1-bx*bx), dpp*by*by+dpr*(1-by*by), dpp*bz*bz+dpr*(1-bz*bz),
                                    (dpp-dpr)*bx*by, (dpp-dpr)*bx*bz, (dpp-dpr)*by*bz], axis=0)
        return Pout, wh_r

    def micro_both(Pi_f, Wi_f, Pe_f, We_f, Bf, dts):
        B2 = Bf[0]**2+Bf[1]**2+Bf[2]**2; Bm = np.sqrt(np.maximum(B2,1e-24)); b = Bf/Bm; bx,by,bz = b[0],b[1],b[2]
        bk = r3(b)
        gb = ir3(np.concatenate([iKX*bk, iKY*bk, iKZ*bk], axis=0))
        Kc = np.sqrt((bx*gb[0]+by*gb[3]+bz*gb[6])**2 + (bx*gb[1]+by*gb[4]+bz*gb[7])**2 + (bx*gb[2]+by*gb[5]+bz*gb[8])**2)
        kpf = np.sqrt(np.mean(Kc**2*B2**2)/max(np.mean(B2**2), 1e-30)); kpf_c = np.clip(kpf, k0, kmax_d)
        def do_sp(P, W, ms_, qs_):
            Pxx,Pyy,Pzz,Pxy,Pxz,Pyz = P; p = np.maximum((Pxx+Pyy+Pzz)/3.0, 1e-6)
            pp = np.maximum(bx*bx*Pxx+by*by*Pyy+bz*bz*Pzz+2*(bx*by*Pxy+bx*bz*Pxz+by*bz*Pyz), 1e-6)
            pr = np.maximum(0.5*(3*p-pp), 1e-6); D = pr/pp-1.0
            bp = 2*pp/np.maximum(B2,1e-24); br = 2*pr/np.maximum(B2,1e-24)
            Om = np.abs(qs_/ms_)*Bm; vt = np.sqrt(2*p/ms_); rhos = vt/np.maximum(Om,1e-12)
            wsub = 1.0/(1.0+(kmax_d*rhos)**2); wbox = 1.0/(1.0+(k0*rhos)**2)
            nuc = Om*np.exp(-1.0/np.maximum(Kc*rhos, 1e-4))
            nuf = wbox*(vt*kpf_c/(2*np.pi))
            em = np.maximum(0., D-1.0/np.maximum(br,1e-6)); ef = np.maximum(0., (-2.0/np.maximum(bp,1e-6))-D)
            g0 = C_MIR_THR*br*Om*(em**2)/np.maximum(1.0+D,0.2); gm = g0/np.sqrt(1.0+(g0/np.maximum(C_MIR_CAP*Om,1e-30))**2)
            gf = C_FH_PREF*Om*np.sqrt(ef); gd = np.where(D>=0.0, C_DAMP_MIR, C_DAMP_FH)*Om/np.maximum(bp,1.0)
            Wnew = np.clip(W/(W+(1-W)*np.exp(-np.clip((2*(gm+gf)-gd)*dts,-30.,30.))), 1e-6, 1.0)
            nue = nuf + wbox*nuc + wsub*Om*Wnew; fac = np.exp(-nue*dts)
            return np.stack([p+fac*(Pxx-p), p+fac*(Pyy-p), p+fac*(Pzz-p), fac*Pxy, fac*Pxz, fac*Pyz], axis=0), Wnew, float(np.mean(nue))
        Pi_n, Wi_n, nui = do_sp(Pi_f, Wi_f, m_i, +e_chg)
        Pe_n, We_n, _   = do_sp(Pe_f, We_f, m_e, -e_chg)
        return Pi_n, Wi_n, Pe_n, We_n, nui

    def cooling_sink_step(P, dts):
        if cool_rate <= 0.0: return P
        p = (P[0]+P[1]+P[2])/3.0; dp = (p0_s - p)*(1.0 - np.exp(-cool_rate*dts))
        Pnew = P.copy(); Pnew[0] += dp; Pnew[1] += dp; Pnew[2] += dp
        return Pnew

    def rhs(uf, Bf, Pif, Pef, ff):
        st_k = r3(np.concatenate([uf, Bf, Pif, Pef], axis=0))
        uk = st_k[0:3]; Bk_ = st_k[3:6]; Pik = st_k[6:12]; Pek = st_k[12:18]
        Bk_d = Bk_ * dealias
        Jk = np.stack([1j*(KY*Bk_d[2]-KZ*Bk_d[1]), 1j*(KZ*Bk_d[0]-KX*Bk_d[2]), 1j*(KX*Bk_d[1]-KY*Bk_d[0])], axis=0)
        dPik = np.stack([iKX*Pik[0]+iKY*Pik[3]+iKZ*Pik[4], iKX*Pik[3]+iKY*Pik[1]+iKZ*Pik[5], iKX*Pik[4]+iKY*Pik[5]+iKZ*Pik[2]], axis=0)
        dPek = np.stack([iKX*Pek[0]+iKY*Pek[3]+iKZ*Pek[4], iKX*Pek[3]+iKY*Pek[1]+iKZ*Pek[5], iKX*Pek[4]+iKY*Pek[5]+iKZ*Pek[2]], axis=0)
        inv_all = ir3(np.concatenate([
            Jk, dPik, dPek, iKX*uk, iKY*uk, iKZ*uk, iKX*Jk, iKY*Jk, iKZ*Jk,
            iKX*Pik, iKY*Pik, iKZ*Pik, iKX*Pek, iKY*Pek, iKZ*Pek,
            hyper_k*uk, hyper_k*Pik, hyper_k*Pek
        ], axis=0))
        J = inv_all[0:3]; dPi = inv_all[3:6]; dPe = inv_all[6:9]
        gux, guy, guz = inv_all[9:12], inv_all[12:15], inv_all[15:18]
        gJx, gJy, gJz = inv_all[18:21], inv_all[21:24], inv_all[24:27]
        Pix, Piy, Piz = inv_all[27:33], inv_all[33:39], inv_all[39:45]
        Pex, Pey, Pez = inv_all[45:51], inv_all[51:57], inv_all[57:63]
        hyp_u = inv_all[63:66]; hyp_Pi = inv_all[66:72]; hyp_Pe = inv_all[72:78]

        ui = uf + (m_e/e_chg)*J; ue = uf - (m_i/e_chg)*J
        gix = gux + (m_e/e_chg)*gJx; giy = guy + (m_e/e_chg)*gJy; giz = guz + (m_e/e_chg)*gJz
        gex = gux - (m_i/e_chg)*gJx; gey = guy - (m_i/e_chg)*gJy; gez = guz - (m_i/e_chg)*gJz

        L_f = np.stack([J[1]*Bf[2]-J[2]*Bf[1], J[2]*Bf[0]-J[0]*Bf[2], J[0]*Bf[1]-J[1]*Bf[0]], axis=0)
        adv_u = -(uf[0]*gux + uf[1]*guy + uf[2]*guz)
        rhs_u_raw = adv_u - (dPi + dPe) + L_f + ff
        uxB = np.stack([uf[1]*Bf[2]-uf[2]*Bf[1], uf[2]*Bf[0]-uf[0]*Bf[2], uf[0]*Bf[1]-uf[1]*Bf[0]], axis=0)
        E_ind = uxB - (alpha_H/e_chg)*L_f + (m_i*dPe - m_e*dPi)/e_chg
        fk2 = r3(np.concatenate([rhs_u_raw, E_ind], axis=0))
        vk = fk2[0:3] * dealias
        kd = (KX*vk[0] + KY*vk[1] + KZ*vk[2]) / K2_safe; kd[0,0,0] = 0.0
        vk[0] -= KX*kd; vk[1] -= KY*kd; vk[2] -= KZ*kd; vk[:,0,0,0] = 0.0
        Ek_d = fk2[3:6] * dealias
        cBk = np.stack([1j*(KY*Ek_d[2]-KZ*Ek_d[1]), 1j*(KZ*Ek_d[0]-KX*Ek_d[2]), 1j*(KX*Ek_d[1]-KY*Ek_d[0])], axis=0)
        dBk = (cBk - hyper_k*Bk_) * inv_darwin
        out_uB = ir3(np.concatenate([vk, dBk], axis=0))
        du = out_uB[0:3] - hyp_u; dB = out_uB[3:6]

        def pas_pre(P, s, Px, Py, Pz, gx, gy, gz, hyp_P):
            adv_P = -(s[0]*Px + s[1]*Py + s[2]*Pz)
            Pxx,Pyy,Pzz,Pxy,Pxz,Pyz = P
            o = adv_P - np.stack([
                2*(Pxx*gx[0]+Pxy*gy[0]+Pxz*gz[0]),
                2*(Pxy*gx[1]+Pyy*gy[1]+Pyz*gz[1]),
                2*(Pxz*gx[2]+Pyz*gy[2]+Pzz*gz[2]),
                Pxx*gx[1]+Pxy*gy[1]+Pxz*gz[1]+Pxy*gx[0]+Pyy*gy[0]+Pyz*gz[0],
                Pxx*gx[2]+Pxy*gy[2]+Pxz*gz[2]+Pxz*gx[0]+Pyz*gy[0]+Pzz*gz[0],
                Pxy*gx[2]+Pyy*gy[2]+Pyz*gz[2]+Pxz*gx[1]+Pyz*gy[1]+Pzz*gz[1],
            ], axis=0)
            return o - hyp_P

        return du, dB, pas_pre(Pif, ui, Pix, Piy, Piz, gix, giy, giz, hyp_Pi), pas_pre(Pef, ue, Pex, Pey, Pez, gex, gey, gez, hyp_Pe)

    t = 0.0; next_d = 0.0; d_dt = T_phys/45.0; nui_l = 0.0; whe_l = 1.0; minP = 1e9
    max_dE_mic = max_dE_hf = max_dE_gyro = 0.0
    h = {'t':[], 'M2':[], 'B2':[], 'b':[], 'Pt':[], 'pi':[], 'pe':[], 'ri':[], 're':[], 'Re':[], 'wh':[], 'fm':[], 'ff':[]}
    om_mld = (kmax_d**2*d_e*np.sqrt(m_i*p0_s/m_e))/np.sqrt(1+kmax_d**2*d_eff2)

    def rec():
        nonlocal minP
        M2 = float(np.mean(np.sum(u**2, axis=0))); B2m = float(np.mean(np.sum(B**2, axis=0)))
        pim = float(np.mean((Pi[0]+Pi[1]+Pi[2])/3.0)); pem = float(np.mean((Pe[0]+Pe[1]+Pe[2])/3.0))
        Pt = pim + pem; Br = np.sqrt(max(B2m, 1e-30)); B2 = np.sum(B**2, axis=0); Bm = np.sqrt(np.maximum(B2, 1e-24))
        bx,by,bz = B[0]/Bm, B[1]/Bm, B[2]/Bm
        pp = np.maximum(bx*bx*Pi[0]+by*by*Pi[1]+bz*bz*Pi[2]+2*(bx*by*Pi[3]+bx*bz*Pi[4]+by*bz*Pi[5]), 1e-6)
        pr = np.maximum(0.5*(Pi[0]+Pi[1]+Pi[2]-pp), 1e-6)
        minP = min(minP, float(np.min(Pi[:3])), float(np.min(Pe[:3])))
        sb_ = (2*pp/np.maximum(B2, 1e-24)).ravel(); sd_ = (pr/pp - 1.0).ravel()
        h['t'].append(t); h['M2'].append(M2); h['B2'].append(B2m); h['b'].append(0.5*B2m/Pt)
        h['Pt'].append(Pt); h['pi'].append(pim); h['pe'].append(pem)
        h['ri'].append(np.sqrt(2*pim/m_i)/((e_chg/m_i)*Br*L))
        h['re'].append(np.sqrt(2*pem/m_e)/((e_chg/m_e)*Br*L))
        h['Re'].append(np.sqrt(max(M2,1e-12))*L*nui_l/(2*pim/m_i))
        h['wh'].append(whe_l)
        h['fm'].append(float(np.mean(sd_ > 1.0/np.maximum(sb_, 1e-6))))
        h['ff'].append(float(np.mean(sd_ < -2.0/np.maximum(sb_, 1e-6))))

    rec(); next_d += d_dt
    while t < T_phys - 1e-9:
        um = float(np.max(np.sqrt(np.sum(u**2, axis=0)))); Bm = float(np.max(np.sqrt(np.sum(B**2, axis=0))))
        omw = (alpha_H*kmax_d**2*Bm/e_chg)/(1+kmax_d**2*d_eff2)
        dt = min(0.04, 0.22*dx/max(um,Bm,0.15), 0.38/max(omw,om_mld,1.0), T_phys-t)
        if res_indep:
            ff = forcing(get_fp(t + 0.5*dt))
        else:
            df = np.exp(-gamma_f*dt); fp_leg = fp_leg*df + np.sqrt(max(1-df**2,0.))*rng_leg.normal(0,1,(6,2))
            ff = forcing(fp_leg)

        if scheme == 'imex':
            k1 = rhs(u, B, Pi, Pe, ff)
            u1 = u + dt*k1[0]; B1 = B + dt*k1[1]
            Pi1_r = Pi + dt*k1[2]; Pe1_r = Pe + dt*k1[3]
            Pi1 = inv_gyro(Pi1_r, +e_chg/m_i, B1, dt); Pe1 = inv_gyro(Pe1_r, -e_chg/m_e, B1, dt)
            max_dE_gyro = max(max_dE_gyro,
                              abs(float(np.mean(Pi1[0]+Pi1[1]+Pi1[2] - (Pi1_r[0]+Pi1_r[1]+Pi1_r[2])))),
                              abs(float(np.mean(Pe1[0]+Pe1[1]+Pe1[2] - (Pe1_r[0]+Pe1_r[1]+Pe1_r[2])))))
            k2 = rhs(u1, B1, Pi1, Pe1, ff)
            u = u + 0.5*dt*(k1[0] + k2[0]); B = B + 0.5*dt*(k1[1] + k2[1])
            Pi2_r = 0.5*(Pi + Pi1) + 0.5*dt*k2[2]; Pe2_r = 0.5*(Pe + Pe1) + 0.5*dt*k2[3]
            Pi = inv_gyro(Pi2_r, +e_chg/m_i, B, 0.5*dt); Pe = inv_gyro(Pe2_r, -e_chg/m_e, B, 0.5*dt)
            max_dE_gyro = max(max_dE_gyro,
                              abs(float(np.mean(Pi[0]+Pi[1]+Pi[2] - (Pi2_r[0]+Pi2_r[1]+Pi2_r[2])))),
                              abs(float(np.mean(Pe[0]+Pe[1]+Pe[2] - (Pe2_r[0]+Pe2_r[1]+Pe2_r[2])))))
        else:
            Pi = rotP(Pi, +e_chg/m_i, B, 0.5*dt); Pe = rotP(Pe, -e_chg/m_e, B, 0.5*dt)
            k1 = rhs(u, B, Pi, Pe, ff)
            k2 = rhs(u+dt*k1[0], B+dt*k1[1], Pi+dt*k1[2], Pe+dt*k1[3], ff)
            u += 0.5*dt*(k1[0]+k2[0]); B += 0.5*dt*(k1[1]+k2[1])
            Pi += 0.5*dt*(k1[2]+k2[2]); Pe += 0.5*dt*(k1[3]+k2[3])

        E0i = float(np.mean(Pi[0]+Pi[1]+Pi[2])); E0e = float(np.mean(Pe[0]+Pe[1]+Pe[2]))
        Pi, Wi, Pe, We, nui_l = micro_both(Pi, Wi, Pe, We, B, dt)
        max_dE_mic = max(max_dE_mic, abs(float(np.mean(Pi[0]+Pi[1]+Pi[2])) - E0i),
                                     abs(float(np.mean(Pe[0]+Pe[1]+Pe[2])) - E0e))
        if cool_rate > 0.0:
            Pi = cooling_sink_step(Pi, dt); Pe = cooling_sink_step(Pe, dt)

        E0i = float(np.mean(Pi[0]+Pi[1]+Pi[2])); E0e = float(np.mean(Pe[0]+Pe[1]+Pe[2]))
        Pi, _     = hf_step(Pi, m_i, +e_chg, B, dt)
        Pe, whe_l = hf_step(Pe, m_e, -e_chg, B, dt)
        max_dE_hf = max(max_dE_hf, abs(float(np.mean(Pi[0]+Pi[1]+Pi[2])) - E0i),
                                   abs(float(np.mean(Pe[0]+Pe[1]+Pe[2])) - E0e))
        if scheme != 'imex':
            Pi = rotP(Pi, +e_chg/m_i, B, 0.5*dt); Pe = rotP(Pe, -e_chg/m_e, B, 0.5*dt)

        t += dt
        if t >= next_d - 1e-9 or t >= T_phys - 1e-9:
            rec(); next_d += d_dt

    for k_ in h: h[k_] = np.array(h[k_])
    h['minP'] = minP; h['max_dE_mic'] = max_dE_mic; h['max_dE_hf'] = max_dE_hf; h['max_dE_gyro'] = max_dE_gyro
    return h


def _extract_metrics_3d(h):
    U_rms = float(np.sqrt(np.mean(h['M2'][len(h['M2'])//3:])))
    n3 = len(h['M2']) // 3
    M_sat = float(np.sqrt(np.mean(h['M2'][-n3:] / h['Pt'][-n3:])))
    tt = h['t'] * U_rms; b = h['b']; B2 = h['B2']
    mg = (b > 5*b[0]) & (b < 0.35*np.max(b))
    gn_raw = float(0.5*np.polyfit(tt[mg], np.log(b[mg]), 1)[0]) if np.sum(mg) >= 2 else np.nan
    ipk = int(np.argmax(b))
    mg_ind = (np.arange(len(b)) <= ipk) & (h['re'] < 1.0) & (b < 0.5*np.max(b)) & (h['t'] >= 2.0)
    gn_ind = float(0.5*np.polyfit(tt[mg_ind], np.log(B2[mg_ind]), 1)[0]) if np.sum(mg_ind) >= 3 else np.nan
    sat_M0 = float(np.mean(b[-n3:]) / max(U_rms**2, 1e-6))
    sat_Ms = float(np.mean(b[-n3:]) / max(M_sat**2, 1e-6))
    eb_ek  = float(np.mean(B2[-n3:]) / max(float(np.mean(h['M2'][-n3:])), 1e-12))
    eb_ek6 = float(np.mean(B2[-6:])  / max(float(np.mean(h['M2'][-6:])),  1e-12))
    fm = float(np.mean(h['fm'][-n3:])); ff = float(np.mean(h['ff'][-n3:]))
    ie = np.where(h['re'] < 1.0)[0]; ii = np.where(h['ri'] < 1.0)[0]
    te = float(tt[ie[0]]) if len(ie) else -1.0; ti = float(tt[ii[0]]) if len(ii) else -1.0
    return dict(U_rms=U_rms, M_sat=M_sat, gn_raw=gn_raw, gn_ind=gn_ind,
                sat_M0=sat_M0, sat_Ms=sat_Ms, eb_ek=eb_ek, eb_ek6=eb_ek6,
                b0=float(b[0]), b_max=float(np.max(b)), B2_sat=float(np.mean(B2[-n3:])), M2_sat=float(np.mean(h['M2'][-n3:])),
                Pt=float(h['Pt'][-1]), pi=float(h['pi'][-1]), pe=float(h['pe'][-1]),
                re0=float(h['re'][0]), ri0=float(h['ri'][0]), re_e=float(h['re'][-1]), ri_e=float(h['ri'][-1]),
                Re_pk=float(np.max(h['Re'])), Re_e=float(h['Re'][-1]), te=te, ti=ti,
                fm=fm, ff=ff, fs=1.0-fm-ff, wh=float(np.mean(h['wh'][-n3:])),
                minP=float(h['minP']), dE_mic=float(h['max_dE_mic']), dE_hf=float(h['max_dE_hf']), dE_gyro=float(h['max_dE_gyro']))


def _sec6_worker(args):
    grp, lbl, kw = args
    h = run_3d_qn_um10(**kw)
    return grp, lbl, kw, _extract_metrics_3d(h)


SEEDS_6 = [1, 2, 3, 7, 11, 42]
SEEDS_3 = [1, 7, 42]
SEEDS_2 = [1, 42]


def _build_sec6_jobs():
    jobs = []
    # Submit slowest N=20 jobs FIRST so they start at t=0!
    jobs.append(("Ione_N20",    "s=42", dict(N=20, L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, seed=42)))
    jobs.append(("Pair378_N20", "s=42", dict(N=20, L_de=378.0, mi_me=1.0,   f_amp=0.22, T_phys=22.0, beta_inv_0=5e-7, seed=42)))
    # Next N=16 jobs (3 matched seeds for Ion-e, 2 matched seeds for Pair378, plus legacy N=16)
    for s in SEEDS_3:
        jobs.append(("Ione_N16", f"s={s}", dict(N=16, L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, seed=s)))
    for s in SEEDS_2:
        jobs.append(("Pair378_N16", f"s={s}", dict(N=16, L_de=378.0, mi_me=1.0, f_amp=0.22, T_phys=22.0, beta_inv_0=5e-7, seed=s)))
    jobs.append(("Legacy", "N16_s42", dict(N=16, L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, scheme='strang', res_indep=False, seed=42)))
    # 6A: 6-seed ensembles at N=12 across all 4 regimes
    for s in SEEDS_6:
        jobs.append(("Pair126w_N12", f"s={s}", dict(N=12, L_de=126.0, mi_me=1.0,   f_amp=0.12, T_phys=30.0, beta_inv_0=1e-5, seed=s)))
        jobs.append(("Pair126m_N12", f"s={s}", dict(N=12, L_de=126.0, mi_me=1.0,   f_amp=0.22, T_phys=22.0, beta_inv_0=1e-5, seed=s)))
        jobs.append(("Pair378_N12",  f"s={s}", dict(N=12, L_de=378.0, mi_me=1.0,   f_amp=0.22, T_phys=22.0, beta_inv_0=5e-7, seed=s)))
        jobs.append(("Ione_N12",     f"s={s}", dict(N=12, L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, seed=s)))
    # 6C: Explicit cooling diagnostic, k_par,eff scan (2 seeds each), and legacy Strang-split seed scatter diagnostic
    for s in SEEDS_2:
        jobs.append(("Cool2_N12", f"s={s}", dict(N=12, L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, cool_rate=2.0, seed=s)))
        jobs.append(("Kpe1_N12",  f"s={s}", dict(N=12, L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, kpe_mult=1.0, seed=s)))
        jobs.append(("Kpe4_N12",  f"s={s}", dict(N=12, L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, kpe_mult=4.0, seed=s)))
    for s in SEEDS_3:
        jobs.append(("Legacy", f"N12_s{s}", dict(N=12, L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, scheme='strang', res_indep=False, seed=s)))
    return jobs


def _fmt_stat(rows, key, fmt=".2f"):
    vals = np.array([m[key] for _, m in rows], dtype=float)
    vals = vals[~np.isnan(vals)]
    return f"{np.mean(vals):{fmt}}+/-{np.std(vals):{fmt}} [{np.min(vals):{fmt}}, {np.max(vals):{fmt}}]"


def run_section_6(fut_6):
    print("\n" + "=" * 96)
    print("SECTION 6: 3D QN-UM10 DYNAMO (AP-IMEX, MULTI-SEED ENSEMBLES & N=12,16,20 CONVERGENCE)")
    print("=" * 96)
    by_grp = {}
    for f in fut_6:
        grp, lbl, kw, m = f.result()
        by_grp.setdefault(grp, []).append((lbl, m))

    print("\n--- 6A: 6-Seed Ensembles at N=12 (Pure Trace-Preserving AP-IMEX, Resolution-Independent IC/Forcing) ---")
    for grp, title in [
        ("Pair126w_N12", "Pair  L/de=126 weak (f=0.12)"),
        ("Pair126m_N12", "Pair  L/de=126 med  (f=0.22)"),
        ("Pair378_N12",  "Pair  L/de=378 unmg (f=0.22)"),
        ("Ione_N12",     "Ion-e mi/me=100 L/de=378    "),
    ]:
        rows = by_grp[grp]
        eb_ens = np.mean([m['B2_sat'] for _, m in rows]) / np.mean([m['M2_sat'] for _, m in rows])
        max_mic = max(m['dE_mic'] for _, m in rows)
        max_hf  = max(m['dE_hf']  for _, m in rows)
        max_gyr = max(m['dE_gyro'] for _, m in rows)
        min_p   = min(m['minP']   for _, m in rows)
        amp_min = min(m['b_max'] / m['b0'] for _, m in rows)
        print(f"  {title} (n={len(rows)} seeds: {SEEDS_6}):")
        print(f"    U_rms={_fmt_stat(rows,'U_rms','.3f')} | Pt={_fmt_stat(rows,'Pt','.2f')} (pi={np.mean([m['pi'] for _,m in rows]):.2f}, pe={np.mean([m['pe'] for _,m in rows]):.2f})")
        print(f"    g_raw*L/U={_fmt_stat(rows,'gn_raw','.2f')} | g_ind*L/U={_fmt_stat(rows,'gn_ind','.2f')}")
        print(f"    EB/EK={_fmt_stat(rows,'eb_ek','.2f')} (<B2>/<M2>={eb_ens:.2f}) | sat/M0^2={_fmt_stat(rows,'sat_M0','.2f')} | sat/Msat^2={_fmt_stat(rows,'sat_Ms','.2f')}")
        print(f"    B2_sat={_fmt_stat(rows,'B2_sat','.2e')} | b_max={_fmt_stat(rows,'b_max','.2e')} (min amp={amp_min:.0f}x)")
        print(f"    rho(e/i) end={np.mean([m['re_e'] for _,m in rows]):.3f}/{np.mean([m['ri_e'] for _,m in rows]):.3f} | "
              f"t_mag(e/i)={np.mean([m['te'] for _,m in rows]):.2f}/{np.mean([m['ti'] for _,m in rows]):.2f} | "
              f"Mir/FH/St={np.mean([m['fm'] for _,m in rows]):.2f}/{np.mean([m['ff'] for _,m in rows]):.2f}/{np.mean([m['fs'] for _,m in rows]):.2f} | "
              f"wh_e={np.mean([m['wh'] for _,m in rows]):.2f}")
        print(f"    Conservation & realizability: minP={min_p:.2f} | max_dE_mic={max_mic:.1e} max_dE_hf={max_hf:.1e} max_dE_gyro={max_gyr:.1e}")
        assert max_mic < 1e-13 and max_hf < 1e-12 and max_gyr < 1e-14
        assert min_p > 0.20 and amp_min > 1000.0
        for _, m in rows:
            assert m['re0'] > 1.0 and m['ri0'] > 1.0 and m['re_e'] < 0.1 and m['ri_e'] < 0.85
            assert m['Pt'] > 1.30 and m['pi'] > 0.50 and m['pe'] > 0.50
        if grp == "Ione_N12":
            for _, m in rows:
                assert m['te'] > 0.0 and m['ti'] > 2.5 * m['te'] and m['wh'] < 0.85
            assert 0.35 <= eb_ens <= 0.70

    print("\n--- 6B: Grid-Resolution Convergence N in {12, 16, 20} (Identical Physical B0 & f(t)) ---")
    for base, title, n16_seeds in [
        ("Ione",    "Ion-e mi/me=100 L/de=378", SEEDS_3),
        ("Pair378", "Pair  mi/me=1   L/de=378", SEEDS_2),
    ]:
        print(f"  {title}:")
        # Multi-seed N=12 vs N=16 comparison on identical seeds
        b2_12_16 = []; pt_12_16 = []; eb_12_16 = []
        for N in [12, 16]:
            rows = [(l, m) for l, m in by_grp[f"{base}_N{N}"] if l in [f"s={s}" for s in n16_seeds]]
            eb_ens = np.mean([m['B2_sat'] for _, m in rows]) / np.mean([m['M2_sat'] for _, m in rows])
            b2_m = float(np.mean([m['B2_sat'] for _, m in rows]))
            pt_m = float(np.mean([m['Pt'] for _, m in rows]))
            b2_12_16.append(b2_m); pt_12_16.append(pt_m); eb_12_16.append(eb_ens)
            print(f"    N={N:2d} (seeds {n16_seeds}): U={_fmt_stat(rows,'U_rms','.3f')} | B2_sat={b2_m:.2e} | Pt={pt_m:.2f} | "
                  f"EB/EK={_fmt_stat(rows,'eb_ek','.2f')} (<B2>/<M2>={eb_ens:.2f}) | "
                  f"g_ind={_fmt_stat(rows,'gn_ind','.2f')} | Mir/FH/St={np.mean([m['fm'] for _,m in rows]):.2f}/{np.mean([m['ff'] for _,m in rows]):.2f}/{np.mean([m['fs'] for _,m in rows]):.2f}")
            for l, m in rows:
                print(f"          {l:4s}: U={m['U_rms']:.3f} B2={m['B2_sat']:.2e} M2={m['M2_sat']:.2e} EB/EK={m['eb_ek']:.2f} g_raw={m['gn_raw']:+.2f} g_ind={m['gn_ind']:+.2f} Pt={m['Pt']:.2f} ri={m['ri_e']:.2f}")
        # Matched s=42 across all three resolutions N=12, 16, 20
        m12 = [m for l, m in by_grp[f"{base}_N12"] if l == "s=42"][0]
        m16 = [m for l, m in by_grp[f"{base}_N16"] if l == "s=42"][0]
        m20 = [m for l, m in by_grp[f"{base}_N20"] if l == "s=42"][0]
        print(f"    N=20 (s=42): U={m20['U_rms']:.3f} B2={m20['B2_sat']:.2e} M2={m20['M2_sat']:.2e} EB/EK={m20['eb_ek']:.2f} "
              f"g_raw={m20['gn_raw']:+.2f} g_ind={m20['gn_ind']:+.2f} Pt={m20['Pt']:.2f} ri={m20['ri_e']:.2f} "
              f"Mir/FH/St={m20['fm']:.2f}/{m20['ff']:.2f}/{m20['fs']:.2f}")
        b2_42 = [m12['B2_sat'], m16['B2_sat'], m20['B2_sat']]
        pt_42 = [m12['Pt'], m16['Pt'], m20['Pt']]
        assert (max(pt_12_16) - min(pt_12_16)) / np.mean(pt_12_16) < 0.12
        assert max(b2_12_16) / min(b2_12_16) < 1.30
        assert (max(pt_42) - min(pt_42)) / np.mean(pt_42) < 0.12
        assert max(b2_42) / min(b2_42) < 1.30

    print("\n--- 6C: Diagnostics: Explicit Cooling (cool=2), k_par,eff Sensitivity, & Legacy Strang-Split Bug Reproduction ---")
    rows_cool = by_grp["Cool2_N12"]
    print(f"  Ion-e explicit cooling (gamma_cool=2, n={len(rows_cool)} seeds {SEEDS_2}): Pt={_fmt_stat(rows_cool,'Pt','.2f')} | b_max={_fmt_stat(rows_cool,'b_max','.2e')} | "
          f"EB/EK={_fmt_stat(rows_cool,'eb_ek','.2f')} | Mir/FH/St={np.mean([m['fm'] for _,m in rows_cool]):.2f}/{np.mean([m['ff'] for _,m in rows_cool]):.2f}/{np.mean([m['fs'] for _,m in rows_cool]):.2f}")
    assert np.mean([m['Pt'] for _, m in rows_cool]) < 1.10

    ione_2 = [(l, m) for l, m in by_grp["Ione_N12"] if l in [f"s={s}" for s in SEEDS_2]]
    b2_kpe = []
    for lbl, rows in [("k_par,eff=1*k0", by_grp["Kpe1_N12"]), ("k_par,eff=2*k0", ione_2), ("k_par,eff=4*k0", by_grp["Kpe4_N12"])]:
        b2m = float(np.mean([m['B2_sat'] for _, m in rows])); b2_kpe.append(b2m)
        print(f"  Ion-e {lbl} (n={len(rows)} seeds {SEEDS_2}): U={np.mean([m['U_rms'] for _,m in rows]):.3f} Pt={np.mean([m['Pt'] for _,m in rows]):.2f} "
              f"B2={b2m:.2e} EB/EK={np.mean([m['eb_ek'] for _,m in rows]):.2f} wh_e={np.mean([m['wh'] for _,m in rows]):.2f} "
              f"Mir/FH/St={np.mean([m['fm'] for _,m in rows]):.2f}/{np.mean([m['ff'] for _,m in rows]):.2f}/{np.mean([m['fs'] for _,m in rows]):.2f}")
    assert (max(b2_kpe) - min(b2_kpe)) / np.mean(b2_kpe) < 0.15

    print("  Legacy Strang-split + N-coupled RNG diagnostic (reproducing Round-2 reviewer observation):")
    leg_map = {l: m for l, m in by_grp["Legacy"]}
    for l in ["N12_s1", "N12_s7", "N12_s42", "N16_s42"]:
        m = leg_map[l]
        print(f"    Legacy {l:7s}: U={m['U_rms']:.3f} g_raw*L/U={m['gn_raw']:+.2f} EB/EK(6pt)={m['eb_ek6']:.2f} b_max={m['b_max']:.2e} B2={m['B2_sat']:.2e}")
    assert leg_map["N12_s1"]['gn_raw'] > 5.0 and leg_map["N12_s7"]['gn_raw'] < 1.0
    assert leg_map["N12_s1"]['eb_ek6'] > 4.5 and leg_map["N12_s7"]['eb_ek6'] < 1.0


if __name__ == "__main__":
    sec6_jobs = _build_sec6_jobs()
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as pool:
        # Submit slowest jobs FIRST (N=20 3D + L/de=384 2D + N=16 3D) for optimal load balance
        fut_6_slow = [pool.submit(_sec6_worker, jb) for jb in sec6_jobs[:8]]
        fut_4_slow = [pool.submit(_sec4_worker, sp) for sp in SEC4_SPECS[:6]]
        fut_6_fast = [pool.submit(_sec6_worker, jb) for jb in sec6_jobs[8:]]
        fut_4_fast = [pool.submit(_sec4_worker, sp) for sp in SEC4_SPECS[6:]]
        fut_3a     = [pool.submit(_sec3a_worker, lr) for lr in [0.05, 0.5, 1.5, 3.0, 4.5]]
        fut_5      = [pool.submit(_sec5_pic_worker, (c[1], c[2], c[3], c[4], c[5], c[6])) for c in SEC5_CASES]

        run_section_1()
        run_section_2()
        run_section_3(fut_3a)
        run_section_4(fut_4_slow + fut_4_fast)
        run_section_5(fut_5)
        run_section_6(fut_6_slow + fut_6_fast)

    elapsed = time.time() - T_START
    print("\n" + "=" * 96)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total runtime: {elapsed:.1f}s (workers={MAX_WORKERS})")
    print("=" * 96)
    assert elapsed < 300.0, f"Exceeded 5-minute runtime cap: {elapsed:.1f}s"
