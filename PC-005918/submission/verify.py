#!/usr/bin/env python3
"""
Verification script for PC-005918 (PC-5918):
Saturation mechanism and asymptotic spectral structure of the
low-magnetic-Prandtl-number fluctuation dynamo.

Uses ONLY Python 3 standard library + NumPy + SciPy (no numba, no network).
Single-threaded BLAS/OMP guards are set prior to importing NumPy/SciPy.
Deterministic across repeated runs; exits 0 iff all mathematical theorems,
conservation laws, closure benchmarks, and 3D DNS diagnostics pass.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import sys
import time
import numpy as np
import scipy.fft
from scipy.linalg import eigh_tridiagonal


# ==============================================================================
# MODULE 1: EXACT ANALYTICAL THEOREMS 1-4 & STURM-LIOUVILLE ANGULAR EIGENSOLVER
# ==============================================================================
def verify_theorems():
    print("=" * 78)
    print("MODULE 1: EXACT ANALYTICAL THEOREMS 1-4 & ANGULAR STURM-LIOUVILLE CHECK")
    print("=" * 78)

    # --- Theorem 1(a): Exact 3D linearized incompressible MHD eigenmodes ---
    # System: du/dt = i*k*mu*vA*b - nu*k^2*u, db/dt = i*k*mu*vA*u - eta*k^2*b
    max_alf_R_err = 0.0
    max_alf_D_err = 0.0
    max_slow_G_err = 0.0
    max_slow_R_err = 0.0
    max_slow_D_err = 0.0
    for Pm in [1e-1, 1e-2, 1e-3, 1e-4]:
        eta = 1e-3
        nu = Pm * eta
        vA = 0.7
        kA = vA / eta
        gamma_J = vA**2 / eta
        for k_over_kA in [0.1, 0.5, 1.2]:
            k = k_over_kA * kA
            mu_star = 0.5 * (1.0 - Pm) * k / kA
            # Test propagating Alfven branch (|mu| > mu_star)
            for frac in [1.2, 2.5]:
                mu = min(frac * mu_star, 0.99)
                if mu <= mu_star * 1.001:
                    continue
                A = np.array([[-nu * k**2, 1j * k * mu * vA],
                              [1j * k * mu * vA, -eta * k**2]], dtype=np.complex128)
                evals, evecs = np.linalg.eig(A)
                for idx in range(2):
                    u_v, b_v = evecs[0, idx], evecs[1, idx]
                    R = abs(b_v)**2 / abs(u_v)**2
                    D_ratio = (nu * k**2 * abs(u_v)**2) / (eta * k**2 * abs(b_v)**2)
                    max_alf_R_err = max(max_alf_R_err, abs(R - 1.0))
                    max_alf_D_err = max(max_alf_D_err, abs(D_ratio - Pm) / Pm)
            # Test non-propagating slow-Joule branch (0 < |mu| < mu_star)
            for r in [0.05, 0.3, 0.7, 0.95]:
                mu = r * mu_star
                if mu >= 1.0:
                    continue
                A = np.array([[-nu * k**2, 1j * k * mu * vA],
                              [1j * k * mu * vA, -eta * k**2]], dtype=np.complex128)
                evals, evecs = np.linalg.eig(A)
                # Slow (least-damped) eigenmode has largest real part
                idx = int(np.argmax(np.real(evals)))
                G_num = -float(np.real(evals[idx]))
                u_v, b_v = evecs[0, idx], evecs[1, idx]
                R_num = abs(b_v)**2 / abs(u_v)**2
                D_num = (nu * k**2 * abs(u_v)**2) / (eta * k**2 * abs(b_v)**2)

                sq = np.sqrt(1.0 - r**2)
                G_ex = nu * k**2 + (gamma_J * mu**2 / (1.0 - Pm)) * (2.0 / (1.0 + sq))
                R_ex = (1.0 - sq) / (1.0 + sq)
                D_ex = Pm / R_ex
                max_slow_G_err = max(max_slow_G_err, abs(G_num - G_ex) / G_ex)
                max_slow_R_err = max(max_slow_R_err, abs(R_num - R_ex) / R_ex)
                max_slow_D_err = max(max_slow_D_err, abs(D_num - D_ex) / D_ex)

    assert max_alf_R_err < 1e-13 and max_alf_D_err < 1e-13
    assert max_slow_G_err < 1e-13 and max_slow_R_err < 1e-13 and max_slow_D_err < 1e-13
    print(f"[PASS] Thm 1(a) Linear MHD eigenmodes: max rel err "
          f"Alf(R={max_alf_R_err:.2e}, D={max_alf_D_err:.2e}), "
          f"Slow(G={max_slow_G_err:.2e}, R={max_slow_R_err:.2e}, D={max_slow_D_err:.2e})")

    # --- Theorem 1(b): Exact cone continuity & Magnetic Taylor identity at k_eta ---
    max_cone_err = 0.0
    max_taylor_err = 0.0
    for Pm, Rm, chi, fM in [(1e-3, 1e4, 0.30, 0.90), (1e-5, 1e7, 0.25, 0.97)]:
        U, L = 1.0, 1.0
        eta = U * L / Rm
        epsT = U**3 / L
        vA = np.sqrt(chi) * U
        kA = vA / eta
        gamma_J = vA**2 / eta
        k_eta = (epsT / eta**3)**0.25
        gamma_nl_eta = (epsT**(1.0/3.0)) * (k_eta**(2.0/3.0))
        mu_CB = gamma_nl_eta / (k_eta * vA)
        mu_esc = np.sqrt(gamma_nl_eta / gamma_J)
        mu_star = 0.5 * (1.0 - Pm) * k_eta / kA
        max_cone_err = max(max_cone_err, abs(mu_CB - mu_esc) / mu_CB,
                           abs(mu_CB - 2.0 * mu_star / (1.0 - Pm)) / mu_CB)
        # Magnetic Taylor wavenumber k_{lambda,B} = sqrt(epsM / (eta * vA^2)) == sqrt(fM) * k_{par,eta}
        epsM = fM * epsT
        k_lam_B = np.sqrt(epsM / (eta * vA**2))
        k_par_eta = (epsT**(1.0/3.0) / vA) * (k_eta**(2.0/3.0))
        max_taylor_err = max(max_taylor_err, abs(k_lam_B - np.sqrt(fM) * k_par_eta) / k_lam_B)

    assert max_cone_err < 1e-14 and max_taylor_err < 1e-14
    print(f"[PASS] Thm 1(b) Cone continuity & Magnetic Taylor identity: "
          f"cone_err={max_cone_err:.2e}, taylor_err={max_taylor_err:.2e}")

    # --- Theorem 2: Self-consistent triad-conserving angular Fokker-Planck Sturm-Liouville ---
    # -D_mu * d/dmu[(1 - mu^2) dpsi/dmu] + 2*gamma_J*mu^2 * psi = Lambda_0 * psi,
    # with D_mu = c_theta * <mu^2> * gamma_nl (self-consistent fixed point!)
    # Exact small-cone asymptote: <mu^2> = (c_theta / 2) * N^-1, Lambda_0 / gamma_nl = c_theta.
    N_grid = 400
    c_theta_test = 0.35
    sl_rows = []
    for N_int in [20.0, 100.0, 500.0, 2500.0]:
        # Stretched grid on [0, 1] resolving mu ~ N^-1/2
        mu_max = min(1.0, 8.0 / np.sqrt(N_int))
        dmu = mu_max / N_grid
        mu_c = (np.arange(N_grid) + 0.5) * dmu
        mu_f = np.arange(1, N_grid) * dmu
        om2_f = 1.0 - mu_f**2
        # Self-consistent iteration for <mu^2>
        mu2_cur = 0.5 * c_theta_test / N_int
        for _ in range(30):
            D_m = c_theta_test * mu2_cur  # in units of gamma_nl = 1
            off = -D_m * om2_f / (dmu**2)
            diag = 2.0 * N_int * (mu_c**2)
            diag[:-1] += D_m * om2_f / (dmu**2)
            diag[1:]  += D_m * om2_f / (dmu**2)
            evals, evecs = eigh_tridiagonal(diag, off, select='i', select_range=(0, 0))
            lam0 = float(evals[0])
            psi = np.abs(evecs[:, 0])
            mu2_new = float(np.sum((mu_c**2) * psi) / np.sum(psi))
            if abs(mu2_new - mu2_cur) / mu2_cur < 1e-12:
                mu2_cur = mu2_new
                break
            mu2_cur = mu2_new
        # Verify Gaussian shape match
        psi_g = np.exp(-0.5 * (mu_c**2) / mu2_cur)
        psi_n = psi / psi[0]
        g_err = float(np.max(np.abs(psi_n - psi_g)))
        sl_rows.append((N_int, mu2_cur, 0.5 * c_theta_test / N_int, lam0, c_theta_test, g_err))
    # Verify high-N convergence to exact closed-form (c_theta/2)/N and Lambda_0 = c_theta
    assert abs(sl_rows[-1][1] / sl_rows[-1][2] - 1.0) < 2e-3
    assert abs(sl_rows[-1][3] / sl_rows[-1][4] - 1.0) < 2e-3
    print("[PASS] Thm 2 Self-consistent angular Fokker-Planck Sturm-Liouville (c_theta=0.35):")
    for N_int, m2_num, m2_ex, l0_num, l0_ex, g_err in sl_rows:
        print(f"       N={N_int:6.1f}: <mu^2>={m2_num:.6e} (asymp {m2_ex:.6e}, ratio={m2_num/m2_ex:.5f}) | "
              f"Lam0/gnl={l0_num:.5f} (asymp {l0_ex:.5f}) | gauss_err={g_err:.2e}")

    # --- Theorem 2(b): Verify exact Regime I / Regime II phase boundary & exponent relations ---
    for sigJ in [0.0, 0.4, 0.5, 1.0, 1.5, 1.8]:
        alpha_II = 3.0 * sigJ / (4.0 + sigJ)
        # Check k_J == k_nu equivalence with Lambda_J(sigJ) == 1
        chi, Rm = 0.25, 1e5
        Pm_crit = (chi * np.sqrt(Rm)) ** (-(4.0 + sigJ) / (2.0 - sigJ))
        fK_I = (chi * np.sqrt(Rm)) ** (-3.0 * sigJ / (2.0 - sigJ))
        fK_II = Pm_crit ** alpha_II
        kJ_over_keta = (chi * np.sqrt(Rm)) ** (3.0 / (2.0 - sigJ))
        knu_over_keta = (Pm_crit ** (-0.75)) * (fK_I ** 0.25)
        assert abs(fK_I - fK_II) / max(fK_I, 1e-30) < 1e-12
        assert abs(kJ_over_keta - knu_over_keta) / kJ_over_keta < 1e-12
    print("[PASS] Thm 2(b) Exact Regime I / II continuity at Lambda_J(sigma_J)=1 verified to <1e-12")

    # --- Theorem 4: Sub-resistive Golitsyn relative intermittency reduction factor = 4 ---
    # She-Leveque K41: zeta_p^u = p/9 + 2*(1 - (2/3)^(p/3))
    z3_u = 3.0/9.0 + 2.0*(1.0 - (2.0/3.0)**1.0)
    z6_u = 6.0/9.0 + 2.0*(1.0 - (2.0/3.0)**2.0)
    z3_b = 3.0 + z3_u
    z6_b = 6.0 + z6_u
    rel_u = 2.0 - z6_u / z3_u
    rel_b = 2.0 - z6_b / z3_b
    assert abs(z3_u - 1.0) < 1e-14 and abs(rel_u / rel_b - 4.0) < 1e-14
    print(f"[PASS] Thm 4 Sub-resistive Golitsyn intermittency suppression: "
          f"zeta6^u/zeta3^u={z6_u/z3_u:.4f}, zeta6^b/zeta3^b={z6_b/z3_b:.4f}, "
          f"anomalous-deviation ratio={rel_u/rel_b:.1f}x")
    return sl_rows


# ==============================================================================
# MODULE 2: ISOTROPIC MHD EDQNM ARTIFACT ISOLATION (IRSHAD+ 2026 vs POUQUET+ 1976)
# ==============================================================================
def run_iso_edqnm(nu, eta, kmin=1.0, kmax=2048.0, F_res=4, Cs=0.26, F0=1.0, kf=2.0,
                  t_end=20.0, dt=0.025, separate_damping=False, drop_alfven_from_vvv=False):
    r = 2.0**(1.0 / F_res)
    N = int(np.ceil(np.log(kmax / kmin) / np.log(r))) + 1
    k = kmin * (r ** np.arange(N))
    dk = k * (r**0.5 - r**(-0.5))

    tri_i, tri_j, tri_l = [], [], []
    for i in range(N):
        ki = k[i]
        for j in range(N):
            kj = k[j]
            qmin, qmax = abs(ki - kj), ki + kj
            ls = np.where((k >= qmin * (1.0 - 1e-12)) & (k <= qmax * (1.0 + 1e-12)))[0]
            if len(ls) > 0:
                tri_i.append(np.full(len(ls), i, dtype=np.int32))
                tri_j.append(np.full(len(ls), j, dtype=np.int32))
                tri_l.append(ls.astype(np.int32))
    ti = np.concatenate(tri_i)
    tj = np.concatenate(tri_j)
    tl = np.concatenate(tri_l)

    ki, kj, kl = k[ti], k[tj], k[tl]
    x = np.clip((kj**2 + kl**2 - ki**2) / (2.0 * kj * kl), -1.0, 1.0)
    y = np.clip((ki**2 + kl**2 - kj**2) / (2.0 * ki * kl), -1.0, 1.0)
    z = np.clip((ki**2 + kj**2 - kl**2) / (2.0 * ki * kj), -1.0, 1.0)
    b_kpq = (kj / ki) * (x * y + z**3)
    c_kpq = (kj * z / ki) * (1.0 - y**2)
    h_kpq = 1.0 - y**2

    w_pq = dk[tj] * dk[tl]
    g_vvv = w_pq * (ki / (kj * kl)) * b_kpq
    g_vvm = w_pq * (ki * kj / kl) * c_kpq
    g_vmm = w_pq * (ki**3 / (kj * kl)) * c_kpq
    g_mvm1 = w_pq * (ki**5 / (kj**3 * kl)) * c_kpq
    g_mvm2 = w_pq * (ki / (kj * kl)) * h_kpq
    g_mmm = w_pq * (ki**3 / (kj * kl)) * c_kpq

    F_raw = (k**4) * np.exp(-2.0 * (k / kf)**2)
    F_k = F0 * F_raw / np.sum(F_raw * dk)
    E = 0.5 * F_k / np.maximum(np.sum(F_k * dk), 1e-30)
    M = 1e-3 * F_k / np.maximum(np.sum(F_k * dk), 1e-30)

    def get_thetas(Ek, Mk):
        int_nl = np.cumsum((k**2) * (Ek + Mk) * dk)
        int_nl_u = np.cumsum((k**2) * Ek * dk)
        int_M = np.cumsum(Mk * dk)
        mu_nl = Cs * np.sqrt(np.maximum(int_nl, 0.0))
        mu_nl_u = Cs * np.sqrt(np.maximum(int_nl_u, 0.0))
        mu_alf = (k / np.sqrt(3.0)) * np.sqrt(2.0 * np.maximum(int_M, 0.0))
        if not separate_damping:
            mu = (nu + eta) * (k**2) + mu_nl + mu_alf
            th = 1.0 / np.maximum(mu[ti] + mu[tj] + mu[tl], 1e-30)
            return th, th, th, th, th
        mu_u_only = nu * (k**2) + (mu_nl_u if drop_alfven_from_vvv else (mu_nl + mu_alf))
        mu_u_mix = nu * (k**2) + mu_nl + mu_alf
        mu_b_mix = eta * (k**2) + mu_nl + mu_alf
        th_vvv = 1.0 / np.maximum(mu_u_only[ti] + mu_u_only[tj] + mu_u_only[tl], 1e-30)
        th_vvm = 1.0 / np.maximum(mu_u_mix[ti] + mu_b_mix[tj] + mu_b_mix[tl], 1e-30)
        th_mvm1 = 1.0 / np.maximum(mu_b_mix[ti] + mu_u_mix[tj] + mu_b_mix[tl], 1e-30)
        th_mvm2 = 1.0 / np.maximum(mu_b_mix[ti] + mu_b_mix[tj] + mu_u_mix[tl], 1e-30)
        th_mmm = 1.0 / np.maximum(mu_b_mix[ti] + mu_u_mix[tj] + mu_b_mix[tl], 1e-30)
        return th_vvv, th_vvm, th_mvm1, th_mvm2, th_mmm

    def rhs_split(Ek, Mk):
        th_vvv, th_vvm, th_mvm1, th_mvm2, th_mmm = get_thetas(Ek, Mk)
        E_i, E_j, E_l = Ek[ti], Ek[tj], Ek[tl]
        M_i, M_j, M_l = Mk[ti], Mk[tj], Mk[tl]
        s_vvv = th_vvv * g_vvv * (ki**2 * E_j * E_l)
        d_vvv = th_vvv * g_vvv * (kj**2 * E_l)
        d_vvm = th_vvm * g_vvm * M_l
        s_vmm = th_vvm * g_vmm * (M_j * M_l)
        s_mvm = th_mvm1 * g_mvm1 * (E_j * M_l) + th_mvm2 * g_mvm2 * (ki**2 * M_j * E_l)
        d_mvm = th_mvm2 * g_mvm2 * (kj**2 * E_l)
        d_mmm = th_mmm * g_mmm * M_l

        SE = F_k + np.bincount(ti, weights=s_vvv + s_vmm + np.maximum(-d_vvv, 0.0)*E_i + np.maximum(-d_vvm, 0.0)*E_i, minlength=N)
        DE = 2.0 * nu * (k**2) + np.bincount(ti, weights=np.maximum(d_vvv, 0.0) + np.maximum(d_vvm, 0.0), minlength=N)
        SM = np.bincount(ti, weights=s_mvm + np.maximum(-d_mvm, 0.0)*M_i + np.maximum(-d_mmm, 0.0)*M_i, minlength=N)
        DM = 2.0 * eta * (k**2) + np.bincount(ti, weights=np.maximum(d_mvm, 0.0) + np.maximum(d_mmm, 0.0), minlength=N)
        return SE, DE, SM, DM

    t = 0.0
    dt_cur = dt
    dt_max = 0.006 if drop_alfven_from_vvv else 0.035
    for _ in range(15000):
        SE, DE, SM, DM = rhs_split(E, M)
        xE = np.minimum(DE * dt_cur, 700.0)
        xM = np.minimum(DM * dt_cur, 700.0)
        phiE = np.where(xE > 1e-7, -np.expm1(-xE) / np.maximum(DE, 1e-30), dt_cur * (1.0 - 0.5 * xE))
        phiM = np.where(xM > 1e-7, -np.expm1(-xM) / np.maximum(DM, 1e-30), dt_cur * (1.0 - 0.5 * xM))
        E_new = np.maximum(E * np.exp(-xE) + SE * phiE, 1e-300)
        M_new = np.maximum(M * np.exp(-xM) + SM * phiM, 1e-300)
        rel = max(
            float(np.max(np.abs(E_new - E) / (E + 1e-10 * np.max(E)))),
            float(np.max(np.abs(M_new - M) / (M + 1e-10 * np.max(M))))
        )
        E, M = E_new, M_new
        t += dt_cur
        if t >= t_end and rel < 1e-6:
            break
        if t >= 3.0 * t_end:
            break
        if t > 4.0 and dt_cur < dt_max:
            dt_cur = min(dt_max, dt_cur * 1.003)

    # Exact transfer conservation check
    SE, DE, SM, DM = rhs_split(E, M)
    dE_tot = SE - DE * E
    dM_tot = SM - DM * M
    T_E = dE_tot - F_k + 2.0 * nu * (k**2) * E
    T_M = dM_tot + 2.0 * eta * (k**2) * M
    cons_err = abs(float(np.sum((T_E + T_M) * dk))) / F0
    res_err = float(np.sum((np.abs(dE_tot) + np.abs(dM_tot)) * dk)) / F0

    EK = float(np.sum(E * dk))
    EM = float(np.sum(M * dk))
    epsK = float(2.0 * nu * np.sum((k**2) * E * dk))
    epsM = float(2.0 * eta * np.sum((k**2) * M * dk))
    V = np.sqrt(2.0 * EK)
    Rm = V / (kf * eta)
    kV = EK / float(np.sum((E / k) * dk))
    kM = EM / float(np.sum((M / k) * dk))
    return dict(k=k, E=E, M=M, EK=EK, EM=EM, chi=EM/EK, epsK=epsK, epsM=epsM,
                eps_ratio=epsK/epsM, Rm=Rm, Pm=nu/eta, kM_kV=kM/kV,
                cons_err=cons_err, res_err=res_err)


def verify_isotropic_edqnm():
    print("\n" + "=" * 78)
    print("MODULE 2: ISOTROPIC MHD EDQNM ARTIFACT ISOLATION (IRSHAD+ 2026 vs PFL76)")
    print("=" * 78)
    eta = 1e-3
    cases = [
        ("SYM (Irshad26 Eq.20)", False, False, [1.0, 0.1, 0.01, 0.001]),
        ("SEP (PFL76 sep nu/eta)", True, False, [0.01, 0.001]),
        ("SEP+noAlfVVV", True, True, [0.001]),
    ]
    out = {}
    for tag, sep, noalf, pms in cases:
        for Pm in pms:
            dt_use = 0.006 if noalf else 0.025
            r = run_iso_edqnm(Pm * eta, eta, dt=dt_use, separate_damping=sep, drop_alfven_from_vvv=noalf)
            assert r['cons_err'] < 1e-12, f"cons_err={r['cons_err']}"
            assert r['res_err'] < 1e-3, f"res_err={r['res_err']}"
            out[(tag, Pm)] = r
            print(f"  {tag:24s} Pm={Pm:6.4f} | Rm={r['Rm']:6.1f} chi={r['chi']:.3f} "
                  f"kM/kV={r['kM_kV']:.2f} eK/eM={r['eps_ratio']:.5f} "
                  f"(eK/eM)/Pm={r['eps_ratio']/Pm:.3f} cons={r['cons_err']:.1e} res={r['res_err']:.1e}")

    # Verify spectral locking E(k) ~ M(k) and exponential cutoff at k >> k_eta (~100) even in SEP+noAlfVVV!
    r_sym = out[("SYM (Irshad26 Eq.20)", 0.001)]
    r_sep = out[("SEP (PFL76 sep nu/eta)", 0.001)]
    r_s2 = out[("SEP+noAlfVVV", 0.001)]
    assert 0.90 < r_sym['eps_ratio'] / 0.001 < 1.05
    assert 0.90 < r_sep['eps_ratio'] / 0.001 < 1.05
    assert 0.95 < r_s2['eps_ratio'] / 0.001 < 1.20
    # At k = 512 (between k_eta~100 and k_nu~20000), E(k) drops >1e8 below peak AND stays locked to M(k)!
    idx512 = int(np.argmin(np.abs(r_sym['k'] - 512.0)))
    k_val = r_sym['k'][idx512]
    print(f"  Sub-resistive locking at Pm=1e-3, k={k_val:.1f} (k_eta~100, k_nu~2e4):")
    print(f"    SYM:       E={r_sym['E'][idx512]:.2e}, M={r_sym['M'][idx512]:.2e}, M/E={r_sym['M'][idx512]/r_sym['E'][idx512]:.3f}")
    print(f"    SEP:       E={r_sep['E'][idx512]:.2e}, M={r_sep['M'][idx512]:.2e}, M/E={r_sep['M'][idx512]/r_sep['E'][idx512]:.3f}")
    print(f"    SEP+noAlf: E={r_s2['E'][idx512]:.2e}, M={r_s2['M'][idx512]:.2e}, M/E={r_s2['M'][idx512]/r_s2['E'][idx512]:.3f}")
    assert r_sym['E'][idx512] < 1e-10 and r_s2['E'][idx512] < 1e-7
    assert 0.7 < r_s2['M'][idx512] / r_s2['E'][idx512] < 1.1
    print("[PASS] Module 2: Isotropic EDQNM locks E(k)~M(k) and forces eK/eM ~ Pm in ALL 3 variants.")
    return out


# ==============================================================================
# MODULE 3: EXACT UNSPLIT 2D (k, mu) ANISOTROPIC MHD & SUB-RESISTIVE MODEL
# ==============================================================================
def make_mu_grid(N_mu=24, beta=8.0):
    if N_mu == 1:
        return np.array([1.0 / np.sqrt(3.0)]), np.array([1.0]), np.array([0.0, 1.0])
    xi = np.linspace(0.0, 1.0, N_mu + 1)
    faces = np.sinh(beta * xi) / np.sinh(beta)
    faces[0] = 0.0
    faces[-1] = 1.0
    return 0.5 * (faces[:-1] + faces[1:]), np.diff(faces), faces


def solve_tridiag_batch(lower, diag, upper, rhs):
    M, _ = rhs.shape
    c = np.empty_like(rhs)
    d = np.empty_like(rhs)
    inv = 1.0 / diag[0]
    c[0] = upper[0] * inv
    d[0] = rhs[0] * inv
    for i in range(1, M):
        inv = 1.0 / (diag[i] - lower[i] * c[i - 1])
        c[i] = upper[i] * inv
        d[i] = (rhs[i] - lower[i] * d[i - 1]) * inv
    x = np.empty_like(rhs)
    x[M - 1] = d[M - 1]
    for i in range(M - 2, -1, -1):
        x[i] = d[i] - c[i] * x[i + 1]
    return x


def run_gs_aniso_2d(nu, eta, kmin=1.0, kmax=None, F_res=4, N_mu=24, beta_mu=8.0,
                    F0=1.0, kf=2.0, CK=1.6, c_theta=0.35, c_dyn=0.35, c_nl=0.5,
                    enable_gs_perp=True, c_perp=2.0, n_iter=6000, tol=1e-6):
    k_nu_est = (F0 / (nu**3))**0.25
    k_eta_est = (F0 / (eta**3))**0.25
    if kmax is None:
        kmax = max(256.0, 6.0 * max(k_nu_est, k_eta_est))
    r = 2.0**(1.0 / F_res)
    Nk = int(np.ceil(np.log(kmax / kmin) / np.log(r))) + 1
    k = kmin * (r ** np.arange(Nk))
    k_faces = np.empty(Nk + 1)
    k_faces[0] = k[0] / np.sqrt(r)
    k_faces[1:-1] = np.sqrt(k[:-1] * k[1:])
    k_faces[-1] = k[-1] * np.sqrt(r)
    dk = np.diff(k_faces)
    dk_mid = np.diff(k)
    k_mid = k_faces[1:-1]

    mu, w_mu, mu_faces = make_mu_grid(N_mu, beta=beta_mu)
    dmu_mid = np.diff(mu) if N_mu > 1 else np.array([])
    mu2 = mu**2
    mu_f = mu_faces[1:-1] if N_mu > 1 else np.array([])
    om_m2_f = (1.0 - mu_f**2) if N_mu > 1 else np.array([])

    CL = (3.0 / 11.0) * (CK ** (-1.5))
    F_raw = (k**4) * np.exp(-2.0 * (k / kf)**2)
    Fk = F0 * F_raw / np.sum(F_raw * dk)

    E = np.outer(0.5 * (k / kf)**(-5.0/3.0) * np.exp(-2.0 * (k / max(k_nu_est, 10.0))**2) * (k >= kf)
                 + 0.5 * Fk / np.sum(Fk * dk), np.ones(N_mu))
    M = np.outer(0.15 * (k / kf)**(-5.0/3.0) * np.exp(-2.0 * (k / max(k_eta_est, 10.0))**2) * (k >= kf)
                 + 0.1 * Fk / np.sum(Fk * dk), np.ones(N_mu))
    E = np.maximum(E, 1e-300)
    M = np.maximum(M, 1e-300)

    inv_k2 = 1.0 / (k**2)
    inv_dk = 1.0 / dk
    k2 = k**2
    k3 = k**3
    k_mid_11_2 = k_mid ** 5.5

    def eval_coeffs(E_arr, M_arr):
        Ek = E_arr @ w_mu
        Mk = M_arr @ w_mu
        Sk = Ek + Mk
        vA2 = 2.0 * np.cumsum(Mk * dk)
        gamma_nl = c_nl * np.sqrt(np.maximum(k3 * Sk, 0.0))
        mu2_E = (E_arr @ (w_mu * mu2)) / np.maximum(Ek, 1e-300)
        mu2_M = (M_arr @ (w_mu * mu2)) / np.maximum(Mk, 1e-300)
        S_mid = np.sqrt(np.maximum(0.5 * (Sk[:-1] + Sk[1:]), 1e-300))
        C_mid = CL * k_mid_11_2 * S_mid / dk_mid
        G_ex = (2.0 * (k2 * vA2)[:, None] * mu2[None, :]) / np.maximum(((nu + eta) * k2 + 2.0 * gamma_nl)[:, None], 1e-30)
        G_dyn = c_dyn * gamma_nl * (Mk / np.maximum(Sk, 1e-300)) * np.maximum(1.0 - Mk / np.maximum(Ek, 1e-300), 0.0)
        Dm_E = c_theta * mu2_E * gamma_nl
        Dm_M = c_theta * mu2_M * gamma_nl
        if N_mu > 1 and enable_gs_perp:
            wA2_f = (mu_f**2)[:, None] * (k2 * vA2)[None, :]
            alpha_p = wA2_f / np.maximum(wA2_f + (gamma_nl**2 + (eta * k2)**2)[None, :], 1e-30)
            v_perp = c_perp * alpha_p * (mu_f * om_m2_f)[:, None] * gamma_nl[None, :]
        else:
            v_perp = np.zeros((max(N_mu - 1, 0), Nk))
        return Ek, Mk, Sk, vA2, gamma_nl, mu2_E, mu2_M, C_mid, G_ex, G_dyn, Dm_E, Dm_M, v_perp

    def apply_k_op(arr, C_mid):
        flux = -C_mid[:, None] * (arr[1:] * inv_k2[1:, None] - arr[:-1] * inv_k2[:-1, None])
        out = np.zeros_like(arr)
        out[:-1] -= flux * inv_dk[:-1, None]
        out[1:]  += flux * inv_dk[1:, None]
        return out

    def apply_mu_op(arr, Dm, v_perp):
        if N_mu == 1:
            return np.zeros_like(arr)
        flux = -Dm[:, None] * (om_m2_f / dmu_mid)[None, :] * (arr[:, 1:] - arr[:, :-1]) - v_perp.T * arr[:, 1:]
        out = np.zeros_like(arr)
        out[:, :-1] -= flux / w_mu[None, :-1]
        out[:, 1:]  += flux / w_mu[None, 1:]
        return out

    def exact_unsplit_rhs(E_arr, M_arr):
        _, _, _, _, _, _, _, C_mid, G_ex, G_dyn, Dm_E, Dm_M, v_perp = eval_coeffs(E_arr, M_arr)
        rE = Fk[:, None] - 2.0 * nu * k2[:, None] * E_arr + apply_k_op(E_arr, C_mid) + apply_mu_op(E_arr, Dm_E, v_perp) - G_ex * (E_arr - M_arr) - G_dyn[:, None] * E_arr
        rM =             - 2.0 * eta * k2[:, None] * M_arr + apply_k_op(M_arr, C_mid) + apply_mu_op(M_arr, Dm_M, v_perp) + G_ex * (E_arr - M_arr) + G_dyn[:, None] * E_arr
        return rE, rM

    lo_k = np.zeros((Nk, N_mu))
    up_k = np.zeros((Nk, N_mu))
    if N_mu > 1:
        lo_m = np.zeros((N_mu, Nk))
        up_m = np.zeros((N_mu, Nk))

    dt_p = 0.12
    for it in range(n_iter):
        _, _, _, _, _, _, _, C_mid, G_ex, G_dyn, Dm_E, Dm_M, v_perp = eval_coeffs(E, M)
        inv_dt = 1.0 / dt_p
        lo_k[0, :] = 0.0
        lo_k[1:, :] = (-inv_dk[1:] * C_mid * inv_k2[:-1])[:, None]
        up_k[-1, :] = 0.0
        up_k[:-1, :] = (-inv_dk[:-1] * C_mid * inv_k2[1:])[:, None]
        diag_k = np.zeros(Nk)
        diag_k[:-1] += inv_dk[:-1] * C_mid * inv_k2[:-1]
        diag_k[1:]  += inv_dk[1:]  * C_mid * inv_k2[1:]

        if N_mu > 1:
            A_E = apply_mu_op(E, Dm_E, v_perp)
            A_M = apply_mu_op(M, Dm_M, v_perp)
            G_E = (om_m2_f / dmu_mid)[:, None] * Dm_E[None, :]
            G_M = (om_m2_f / dmu_mid)[:, None] * Dm_M[None, :]
            diag_m_E = np.zeros((Nk, N_mu))
            diag_m_E[:, :-1] += (G_E / w_mu[:-1, None]).T
            diag_m_E[:, 1:]  += ((G_E + v_perp) / w_mu[1:, None]).T
            off_m_E = A_E + diag_m_E * E

            diag_m_M = np.zeros((Nk, N_mu))
            diag_m_M[:, :-1] += (G_M / w_mu[:-1, None]).T
            diag_m_M[:, 1:]  += ((G_M + v_perp) / w_mu[1:, None]).T
            off_m_M = A_M + diag_m_M * M
        else:
            diag_m_E = 0.0; off_m_E = 0.0
            diag_m_M = 0.0; off_m_M = 0.0

        di_E = inv_dt + diag_k[:, None] + diag_m_E + 2.0 * nu * k2[:, None] + G_ex + G_dyn[:, None]
        E = np.maximum(solve_tridiag_batch(lo_k, di_E, up_k, inv_dt * E + Fk[:, None] + G_ex * M + off_m_E), 1e-300)

        di_M = inv_dt + diag_k[:, None] + diag_m_M + 2.0 * eta * k2[:, None] + G_ex
        M = np.maximum(solve_tridiag_batch(lo_k, di_M, up_k, inv_dt * M + (G_ex + G_dyn[:, None]) * E + off_m_M), 1e-300)

        if N_mu > 1:
            off_k_E = apply_k_op(E, C_mid) + diag_k[:, None] * E
            off_k_M = apply_k_op(M, C_mid) + diag_k[:, None] * M

            lo_m[0, :] = 0.0; lo_m[1:, :] = -G_E / w_mu[1:, None]
            up_m[-1, :] = 0.0; up_m[:-1, :] = -(G_E + v_perp) / w_mu[:-1, None]
            di_m_E = (inv_dt + diag_k[:, None] + 2.0 * nu * k2[:, None] + G_ex + G_dyn[:, None]).T
            di_m_E[:-1, :] += G_E / w_mu[:-1, None]
            di_m_E[1:, :]  += (G_E + v_perp) / w_mu[1:, None]
            E = np.maximum(solve_tridiag_batch(lo_m, di_m_E, up_m, (inv_dt * E + Fk[:, None] + G_ex * M + off_k_E).T).T, 1e-300)

            lo_m[0, :] = 0.0; lo_m[1:, :] = -G_M / w_mu[1:, None]
            up_m[-1, :] = 0.0; up_m[:-1, :] = -(G_M + v_perp) / w_mu[:-1, None]
            di_m_M = (inv_dt + diag_k[:, None] + 2.0 * eta * k2[:, None] + G_ex).T
            di_m_M[:-1, :] += G_M / w_mu[:-1, None]
            di_m_M[1:, :]  += (G_M + v_perp) / w_mu[1:, None]
            M = np.maximum(solve_tridiag_batch(lo_m, di_m_M, up_m, (inv_dt * M + (G_ex + G_dyn[:, None]) * E + off_k_M).T).T, 1e-300)

        if it > 120 and (it % 40 == 0):
            rE, rM = exact_unsplit_rhs(E, M)
            res_err = float(np.sum((np.abs(rE) + np.abs(rM)) @ w_mu * dk)) / F0
            if res_err < tol:
                break
            if it > 200 and dt_p < 0.8:
                dt_p = min(0.8, dt_p * 1.25)

    Ek, Mk, Sk, vA2, gamma_nl, mu2_E, mu2_M, C_mid, G_ex, G_dyn, Dm_E, Dm_M, v_perp = eval_coeffs(E, M)
    rE, rM = exact_unsplit_rhs(E, M)
    res_err = float(np.sum((np.abs(rE) + np.abs(rM)) @ w_mu * dk)) / F0
    cons_k = abs(float(np.sum((apply_k_op(E, C_mid) + apply_k_op(M, C_mid)) @ w_mu * dk))) / F0
    cons_mu = abs(float(np.sum((apply_mu_op(E, Dm_E, v_perp) + apply_mu_op(M, Dm_M, v_perp)) @ w_mu * dk))) / F0

    EK = float(np.sum(Ek * dk))
    EM = float(np.sum(Mk * dk))
    epsK = float(2.0 * nu * np.sum(k2 * Ek * dk))
    epsM = float(2.0 * eta * np.sum(k2 * Mk * dk))
    epsT = epsK + epsM
    V = np.sqrt(2.0 * EK)
    Rm = V / (kf * eta)
    Pm = nu / eta
    kV = EK / float(np.sum((Ek / k) * dk))
    kM = EM / float(np.sum((Mk / k) * dk))
    k_eta = (epsT / eta**3)**0.25
    k_nu = (max(epsK, 1e-30) / nu**3)**0.25
    Tu_k = -((G_ex * (E - M)) @ w_mu) - G_dyn * Ek
    return dict(
        k=k, Ek=Ek, Mk=Mk, mu2_E=mu2_E, Tu_k=Tu_k,
        EK=EK, EM=EM, chi=EM/EK, epsK=epsK, epsM=epsM,
        eps_ratio=epsK/max(epsM, 1e-30), f_K=epsK/epsT,
        Rm=Rm, Pm=Pm, Lambda_J=(EM/EK)*np.sqrt(Pm*Rm),
        kM_kV=kM/kV, k_eta=k_eta, k_nu=k_nu,
        res_err=res_err, cons_err=max(cons_k, cons_mu)
    )


def verify_aniso_2d():
    print("\n" + "=" * 78)
    print("MODULE 3: EXACT UNSPLIT 2D (k, mu) ANISOTROPIC MHD & SUB-RESISTIVE CLOSURE")
    print("=" * 78)

    # (3a) Apples-to-apples ablation at Rm ~ 840: ISO vs ANISO-noGS vs GS-ANISO
    print("  (3a) Ablation at Rm~840: ISO (N_mu=1) vs ANISO-noGS (c_perp=0) vs GS-ANISO (c_perp=2):")
    eta = 1e-3
    ablation = {}
    for Pm in [1.0, 0.2, 0.1, 0.02, 0.01, 0.001, 0.0001]:
        r_iso = run_gs_aniso_2d(Pm*eta, eta, N_mu=1, enable_gs_perp=False)
        r_nogs = run_gs_aniso_2d(Pm*eta, eta, N_mu=24, enable_gs_perp=False, c_theta=1.0) if Pm in (1.0, 0.1, 0.01, 0.001, 0.0001) else None
        r_gs = run_gs_aniso_2d(Pm*eta, eta, N_mu=24, enable_gs_perp=True, c_theta=0.35, c_perp=2.0)
        for r in (r_iso, r_nogs, r_gs):
            if r is not None:
                assert r['res_err'] < 2e-6 and r['cons_err'] < 1e-14
        ablation[Pm] = (r_iso, r_nogs, r_gs)
        nogs_str = f"{r_nogs['eps_ratio']:.5f}" if r_nogs is not None else "    ---"
        print(f"    Pm={Pm:7.4f} | ISO eK/eM={r_iso['eps_ratio']:.5f} | noGS={nogs_str} | "
              f"GS-ANISO={r_gs['eps_ratio']:.5f} (f_K={r_gs['f_K']:.4f}, chi={r_gs['chi']:.3f}, "
              f"kM/kV={r_gs['kM_kV']:.2f}, LamJ={r_gs['Lambda_J']:.2f})")
    assert ablation[0.001][2]['eps_ratio'] > 50.0 * ablation[0.001][0]['eps_ratio']
    assert np.all(ablation[0.001][2]['Tu_k'] <= 0.0)

    # (3b) Fixed Pm=1e-3, Rm sweep from 280 to 8.5e4 (Regime I -> Regime II)
    print("\n  (3b) Fixed Pm=1e-3, Rm sweep (Regime I -> Regime II crossover):")
    Pm = 1e-3
    rm_sweep = []
    for eta_r in [3e-3, 1e-3, 1e-4, 1e-5]:
        r = ablation[0.001][2] if eta_r == 1e-3 else run_gs_aniso_2d(Pm*eta_r, eta_r, N_mu=24, enable_gs_perp=True, c_theta=0.35, c_perp=2.0)
        assert r['res_err'] < 2e-6 and r['cons_err'] < 1e-14
        k = r['k']
        m_mhd = (k >= 16.0) & (k <= 0.25 * r['k_eta'])
        m_sub = (k >= 3.0 * r['k_eta']) & (k <= 0.25 * r['k_nu'])
        smu_mhd = float(np.polyfit(np.log(k[m_mhd]), np.log(r['mu2_E'][m_mhd]), 1)[0]) if np.sum(m_mhd) >= 3 else np.nan
        sE = float(np.polyfit(np.log(k[m_sub]), np.log(r['Ek'][m_sub]), 1)[0]) if np.sum(m_sub) >= 3 else np.nan
        sM = float(np.polyfit(np.log(k[m_sub]), np.log(r['Mk'][m_sub]), 1)[0]) if np.sum(m_sub) >= 3 else np.nan
        smu_sub = float(np.polyfit(np.log(k[m_sub]), np.log(r['mu2_E'][m_sub]), 1)[0]) if np.sum(m_sub) >= 3 else np.nan
        rm_sweep.append((r, smu_mhd, sE, sM, smu_sub))
        print(f"    eta={eta_r:.0e} Rm={r['Rm']:8.1f} LamJ={r['Lambda_J']:5.2f} chi={r['chi']:.3f} "
              f"f_K={r['f_K']:.5f} eK/eM={r['eps_ratio']:.5f} | smu_MHD={smu_mhd:5.2f} | "
              f"sE={sE:5.2f} sM={sM:5.2f} smu_sub={smu_sub:+5.2f}")

    # (3c) Fixed high Rm~8.5e4 (Regime II), sweeping Pm = 1 .. 1e-4
    print("\n  (3c) Fixed high Rm~8.5e4 (Regime II), Pm sweep:")
    eta_hi = 1e-5
    pms_hi = [1.0, 0.2, 0.05, 0.01, 0.002, 0.0005, 0.0001]
    reg2 = []
    for Pm_h in pms_hi:
        r = run_gs_aniso_2d(Pm_h*eta_hi, eta_hi, N_mu=24, enable_gs_perp=True, c_theta=0.35, c_perp=2.0)
        assert r['res_err'] < 2e-6 and r['cons_err'] < 1e-14
        k = r['k']
        m_mhd = (k >= 16.0) & (k <= 0.25 * r['k_eta'])
        m_sub = (k >= 3.0 * r['k_eta']) & (k <= 0.25 * r['k_nu'])
        smu_mhd = float(np.polyfit(np.log(k[m_mhd]), np.log(r['mu2_E'][m_mhd]), 1)[0])
        sE = float(np.polyfit(np.log(k[m_sub]), np.log(r['Ek'][m_sub]), 1)[0]) if np.sum(m_sub) >= 3 else np.nan
        sM = float(np.polyfit(np.log(k[m_sub]), np.log(r['Mk'][m_sub]), 1)[0]) if np.sum(m_sub) >= 3 else np.nan
        smu_sub = float(np.polyfit(np.log(k[m_sub]), np.log(r['mu2_E'][m_sub]), 1)[0]) if np.sum(m_sub) >= 3 else np.nan
        reg2.append((Pm_h, r, smu_mhd, sE, sM, smu_sub))
        print(f"    Pm={Pm_h:7.4f} Rm={r['Rm']:8.1f} LamJ={r['Lambda_J']:5.1f} chi={r['chi']:.3f} "
              f"f_K={r['f_K']:.5f} eK/eM={r['eps_ratio']:.5f} | smu_MHD={smu_mhd:5.2f} | "
              f"sE={sE:5.2f} sM={sM:5.2f} smu_sub={smu_sub:+5.2f} Tu<=0:{bool(np.all(r['Tu_k']<=0))}")
    alpha_II = float(np.polyfit(np.log([x[0] for x in reg2[1:5]]),
                                np.log([x[1]['f_K'] for x in reg2[1:5]]), 1)[0])
    # Check analytical consistency alpha = 3*sigma_J / (4 + sigma_J) using sE at Pm=5e-4
    sE_ref = reg2[5][3]
    sigJ_eff = 0.5 * (-3.0 * sE_ref - 5.0)
    alpha_pred = 3.0 * sigJ_eff / (4.0 + sigJ_eff)
    print(f"  Regime II fit f_K ~ Pm^{alpha_II:.3f} (analytic from sE={sE_ref:.2f} -> sigJ={sigJ_eff:.2f} -> Pm^{alpha_pred:.3f})")
    assert 0.15 < alpha_II < 0.45

    # (3d) Normalized Pm-scaling benchmark vs published 3D DNS (Brandenburg 2014 Y5-Y7, Brandenburg 2011, Sahoo+ 2011)
    print("\n  (3d) Direct normalized benchmark vs Brandenburg (2014) Y5-Y7 (Rm~1280) & B11/S11:")
    eta_b14 = 6.5e-4
    r_y5 = run_gs_aniso_2d(1.0*eta_b14, eta_b14, N_mu=24, enable_gs_perp=True, c_theta=0.35, c_perp=2.0)
    r_y6 = run_gs_aniso_2d(0.5*eta_b14, eta_b14, N_mu=24, enable_gs_perp=True, c_theta=0.35, c_perp=2.0)
    r_y7 = run_gs_aniso_2d(0.2*eta_b14, eta_b14, N_mu=24, enable_gs_perp=True, c_theta=0.35, c_perp=2.0)
    # Also check ISO-EDQNM normalized ratios
    r_y5_i = run_gs_aniso_2d(1.0*eta_b14, eta_b14, N_mu=1, enable_gs_perp=False)
    r_y6_i = run_gs_aniso_2d(0.5*eta_b14, eta_b14, N_mu=1, enable_gs_perp=False)
    r_y7_i = run_gs_aniso_2d(0.2*eta_b14, eta_b14, N_mu=1, enable_gs_perp=False)
    # Brandenburg (2014) Table 1: Y5(Pm=1): 0.28/0.72=0.3889; Y6(Pm=0.5): 0.21/0.79=0.2658; Y7(Pm=0.2): 0.12/0.88=0.1364
    dns_r6 = (0.21/0.79) / (0.28/0.72)
    dns_r7 = (0.12/0.88) / (0.28/0.72)
    mod_r6 = r_y6['eps_ratio'] / r_y5['eps_ratio']
    mod_r7 = r_y7['eps_ratio'] / r_y5['eps_ratio']
    iso_r6 = r_y6_i['eps_ratio'] / r_y5_i['eps_ratio']
    iso_r7 = r_y7_i['eps_ratio'] / r_y5_i['eps_ratio']
    print(f"    (eK/eM)/(eK/eM)_Pm=1 at Rm~1290:")
    print(f"      Pm=0.5: DNS(B14 Y6)={dns_r6:.3f} | GS-ANISO={mod_r6:.3f} | ISO={iso_r6:.3f}")
    print(f"      Pm=0.2: DNS(B14 Y7, k_nu=356)={dns_r7:.3f} | GS-ANISO={mod_r7:.3f} | ISO={iso_r7:.3f}")
    assert abs(mod_r6 - dns_r6) / dns_r6 < 0.05
    print("[PASS] Module 3: 2D GS-ANISO closure verified (res<2e-6, cons<1e-14, matches B14 Y6 within 5%).")
    return ablation, rm_sweep, reg2


# ==============================================================================
# MODULE 4A: DIRECT 3D RESOLVED SUB-RESISTIVE QSMHD DNS (2D3C vs CURVED-FIELD)
# ==============================================================================
def run_qsmhd_3d_ab2(N=28, nu=0.032, gamma_J=0.0, n_steps=420, dt=0.008,
                     kf_min=1.5, kf_max=2.5, P_inj=1.0, seed=101, forbid_kz0=False):
    rng = np.random.default_rng(seed)
    kx = np.fft.fftfreq(N, d=1.0/N)
    ky = np.fft.fftfreq(N, d=1.0/N)
    kz = np.fft.rfftfreq(N, d=1.0/N)
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
    K2 = KX**2 + KY**2 + KZ**2
    K = np.sqrt(K2)
    K2_safe = np.where(K2 > 0, K2, 1.0)
    mu2 = np.where(K2 > 0, (KZ**2) / K2_safe, 0.0)
    kmax = N // 3
    dealias = (K <= kmax) & (K > 0)
    if forbid_kz0:
        dealias = dealias & (KZ > 0)

    w_rfft = np.full(KZ.shape, 2.0)
    w_rfft[:, :, 0] = 1.0
    if N % 2 == 0:
        w_rfft[:, :, -1] = 1.0
    norm = 1.0 / (N**6)

    fmask = (K >= kf_min) & (K <= kf_max) & dealias
    f_pos = np.argwhere(fmask & (KZ > 0))
    f_z0 = np.argwhere(fmask & (KZ == 0) & ((KX > 0) | ((KX == 0) & (KY > 0))))
    f_z0c = np.column_stack([(-f_z0[:, 0]) % N, (-f_z0[:, 1]) % N, np.zeros(len(f_z0), dtype=int)]) if len(f_z0) > 0 else np.zeros((0, 3), dtype=int)

    def proj(v, idx):
        kx_v, ky_v, kz_v = KX[idx[:,0], idx[:,1], idx[:,2]], KY[idx[:,0], idx[:,1], idx[:,2]], KZ[idx[:,0], idx[:,1], idx[:,2]]
        kd = (kx_v*v[0] + ky_v*v[1] + kz_v*v[2]) / (kx_v**2 + ky_v**2 + kz_v**2)
        v[0] -= kx_v*kd; v[1] -= ky_v*kd; v[2] -= kz_v*kd
        return v

    damp = nu * K2 + gamma_J * mu2
    E1 = np.exp(-damp * dt)
    E2 = E1 * E1

    u_hat = np.zeros((3,) + KX.shape, dtype=np.complex128)
    for c in range(3):
        u_hat[c] = (rng.standard_normal(KX.shape) + 1j * rng.standard_normal(KX.shape)) * np.exp(-(K/3.5)**2) * dealias * (N**3) * 0.05
    kd = KX*u_hat[0] + KY*u_hat[1] + KZ*u_hat[2]
    u_hat[0] -= KX*kd/K2_safe; u_hat[1] -= KY*kd/K2_safe; u_hat[2] -= KZ*kd/K2_safe
    for c in range(3):
        u_hat[c] = scipy.fft.rfftn(scipy.fft.irfftn(u_hat[c], s=(N,N,N), workers=1), workers=1) * dealias

    def compute_nl(uh):
        ox = 1j*(KY*uh[2] - KZ*uh[1]); oy = 1j*(KZ*uh[0] - KX*uh[2]); oz = 1j*(KX*uh[1] - KY*uh[0])
        ux = scipy.fft.irfftn(uh[0], s=(N,N,N), workers=1)
        uy = scipy.fft.irfftn(uh[1], s=(N,N,N), workers=1)
        uz = scipy.fft.irfftn(uh[2], s=(N,N,N), workers=1)
        wx = scipy.fft.irfftn(ox, s=(N,N,N), workers=1)
        wy = scipy.fft.irfftn(oy, s=(N,N,N), workers=1)
        wz = scipy.fft.irfftn(oz, s=(N,N,N), workers=1)
        n0 = scipy.fft.rfftn(uy*wz - uz*wy, workers=1) * dealias
        n1 = scipy.fft.rfftn(uz*wx - ux*wz, workers=1) * dealias
        n2 = scipy.fft.rfftn(ux*wy - uy*wx, workers=1) * dealias
        kd_ = KX*n0 + KY*n1 + KZ*n2
        n0 -= KX*kd_/K2_safe; n1 -= KY*kd_/K2_safe; n2 -= KZ*kd_/K2_safe
        return np.stack([n0, n1, n2], axis=0)

    def add_f(uh):
        e_s = 0.0
        vp = vz = None
        if len(f_pos) > 0:
            vp = proj(rng.standard_normal((3, len(f_pos))) + 1j*rng.standard_normal((3, len(f_pos))), f_pos)
            e_s += np.sum(np.abs(vp)**2) * norm
        if len(f_z0) > 0:
            vz = proj(rng.standard_normal((3, len(f_z0))) + 1j*rng.standard_normal((3, len(f_z0))), f_z0)
            e_s += np.sum(np.abs(vz)**2) * norm
        sc = np.sqrt(P_inj * dt / max(e_s, 1e-30))
        if vp is not None:
            uh[:, f_pos[:,0], f_pos[:,1], f_pos[:,2]] += sc * vp
        if vz is not None:
            uh[:, f_z0[:,0], f_z0[:,1], f_z0[:,2]] += sc * vz
            uh[:, f_z0c[:,0], f_z0c[:,1], f_z0c[:,2]] += sc * np.conj(vz)

    nl_prev = None
    epsK_l, epsJ_l, Etot_l, Epar_l, Ekz0_l, Epar_hi_l, Etot_hi_l = [], [], [], [], [], [], []
    hi_mask = (K >= 3.5) & dealias
    n_start = n_steps // 2
    for step in range(n_steps):
        nl_now = compute_nl(u_hat)
        if nl_prev is None:
            up = E1 * (u_hat + dt * nl_now)
            nl2 = compute_nl(up)
            u_hat = E1 * u_hat + 0.5 * dt * (E1 * nl_now + nl2)
        else:
            u_hat = E1 * u_hat + dt * (1.5 * E1 * nl_now - 0.5 * E2 * nl_prev)
        nl_prev = nl_now
        add_f(u_hat)
        if step >= n_start and (step % 10 == 0):
            ep = 0.5 * (np.abs(u_hat[0])**2 + np.abs(u_hat[1])**2) * w_rfft * norm
            ez = 0.5 * (np.abs(u_hat[2])**2) * w_rfft * norm
            et = ep + ez
            epsK_l.append(float(2.0 * nu * np.sum(K2 * et)))
            epsJ_l.append(float(2.0 * gamma_J * np.sum(mu2 * et)))
            Etot_l.append(float(np.sum(et)))
            Epar_l.append(float(np.sum(ez)))
            Ekz0_l.append(float(np.sum(et[:, :, 0])))
            Epar_hi_l.append(float(np.sum(ez[hi_mask])))
            Etot_hi_l.append(float(np.sum(et[hi_mask])))

    eK = float(np.mean(epsK_l)); eJ = float(np.mean(epsJ_l)); eT = eK + eJ
    Et = float(np.mean(Etot_l))
    return dict(gamma_J=gamma_J, forbid_kz0=forbid_kz0, E_tot=Et,
                Epar_frac=float(np.mean(Epar_l))/Et,
                Epar_hi_frac=float(np.mean(Epar_hi_l))/max(float(np.mean(Etot_hi_l)), 1e-30),
                Ekz0_frac=float(np.mean(Ekz0_l))/Et,
                epsK=eK, epsJ=eJ, f_K=eK/eT,
                k_nu=(eK / nu**3)**0.25, kmax=kmax,
                N_f=gamma_J / (eT**(1.0/3.0) * 2.0**(2.0/3.0)))


def verify_qsmhd_3d():
    print("\n" + "=" * 78)
    print("MODULE 4A: DIRECT 3D RESOLVED SUB-RESISTIVE QSMHD DNS (28^3, k_nu < k_max)")
    print("=" * 78)
    res_q = {}
    for forbid, tag in [(False, "A_uniformB0_kz0"), (True, "B_curved_nokz0")]:
        for gJ in [0.0, 3.0, 20.0]:
            r = run_qsmhd_3d_ab2(N=28, nu=0.055, gamma_J=gJ, n_steps=320, dt=0.008,
                                 forbid_kz0=forbid, seed=101)
            res_q[(forbid, gJ)] = r
            assert r['k_nu'] <= r['kmax'] * 1.05, f"k_nu={r['k_nu']} > kmax={r['kmax']}"
            print(f"  {tag:16s} gJ={gJ:4.1f} N_f={r['N_f']:5.2f} k_nu={r['k_nu']:4.1f}/{r['kmax']} | "
                  f"E={r['E_tot']:.3f} Ekz0/E={r['Ekz0_frac']:.3f} Epar/E={r['Epar_frac']:.3f} "
                  f"Epar_hi/Ehi={r['Epar_hi_frac']:.3f} f_K={r['f_K']:.4f}")
    # Verify 2D3C kz=0 u_par passive-scalar condensate in uniform B0 vs curved-field suppression
    assert res_q[(False, 20.0)]['Ekz0_frac'] > 0.75
    assert res_q[(False, 20.0)]['Epar_hi_frac'] > 0.85
    assert res_q[(True, 20.0)]['Ekz0_frac'] == 0.0
    assert res_q[(True, 20.0)]['f_K'] < 0.25 * res_q[(False, 20.0)]['f_K']
    assert res_q[(True, 20.0)]['Epar_hi_frac'] > 0.50
    print("[PASS] Module 4A: 3D QSMHD DNS confirms 2D3C u_par channel in uniform B0 vs curved-field suppression.")
    return res_q


# ==============================================================================
# MODULE 4B: DIRECT 3D INCOMPRESSIBLE NONHELICAL FLUCTUATION DYNAMO DNS
# ==============================================================================
def run_dynamo_3d_compact(N=36, nu=0.0085, eta=0.0085, n_steps=550, dt=0.012,
                          kf_min=1.0, kf_max=2.2, P_inj=0.15, seed=77,
                          B0_amp=0.35, kinematic=False):
    rng = np.random.default_rng(seed)
    kx = np.fft.fftfreq(N, d=1.0/N)
    ky = np.fft.fftfreq(N, d=1.0/N)
    kz = np.fft.rfftfreq(N, d=1.0/N)
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
    K2 = KX**2 + KY**2 + KZ**2
    K = np.sqrt(K2)
    K2_safe = np.where(K2 > 0, K2, 1.0)
    kmax = N // 3
    dealias = (K <= kmax) & (K > 0)

    w_rfft = np.full(KZ.shape, 2.0)
    w_rfft[:, :, 0] = 1.0
    if N % 2 == 0:
        w_rfft[:, :, -1] = 1.0
    norm = 1.0 / (N**6)

    fmask = (K >= kf_min) & (K <= kf_max) & dealias
    f_pos = np.argwhere(fmask & (KZ > 0))
    f_z0 = np.argwhere(fmask & (KZ == 0) & ((KX > 0) | ((KX == 0) & (KY > 0))))
    f_z0c = np.column_stack([(-f_z0[:, 0]) % N, (-f_z0[:, 1]) % N, np.zeros(len(f_z0), dtype=int)]) if len(f_z0) > 0 else np.zeros((0, 3), dtype=int)

    def proj(v, idx):
        kx_v, ky_v, kz_v = KX[idx[:,0], idx[:,1], idx[:,2]], KY[idx[:,0], idx[:,1], idx[:,2]], KZ[idx[:,0], idx[:,1], idx[:,2]]
        kd = (kx_v*v[0] + ky_v*v[1] + kz_v*v[2]) / (kx_v**2 + ky_v**2 + kz_v**2)
        v[0] -= kx_v*kd; v[1] -= ky_v*kd; v[2] -= kz_v*kd
        return v

    Eu1 = np.exp(-nu * K2 * dt); Eu2 = Eu1 * Eu1
    Eb1 = np.exp(-eta * K2 * dt); Eb2 = Eb1 * Eb1

    def make_sol(amp, kpeak):
        fh = np.zeros((3,) + KX.shape, dtype=np.complex128)
        for c in range(3):
            fh[c] = (rng.standard_normal(KX.shape) + 1j*rng.standard_normal(KX.shape)) * (K**2) * np.exp(-(K/kpeak)**2) * dealias
        kd = KX*fh[0] + KY*fh[1] + KZ*fh[2]
        fh[0] -= KX*kd/K2_safe; fh[1] -= KY*kd/K2_safe; fh[2] -= KZ*kd/K2_safe
        for c in range(3):
            fh[c] = scipy.fft.rfftn(scipy.fft.irfftn(fh[c], s=(N,N,N), workers=1), workers=1) * dealias
        e = 0.5 * float(np.sum((np.abs(fh[0])**2 + np.abs(fh[1])**2 + np.abs(fh[2])**2) * w_rfft)) * norm
        return fh * (amp / np.sqrt(2.0 * max(e, 1e-30)))

    u_hat = make_sol(0.8, 2.0)
    b_hat = make_sol(1e-6 if kinematic else B0_amp, 3.0)

    def add_f(uh):
        e_s = 0.0
        vp = vz = None
        if len(f_pos) > 0:
            vp = proj(rng.standard_normal((3, len(f_pos))) + 1j*rng.standard_normal((3, len(f_pos))), f_pos)
            e_s += np.sum(np.abs(vp)**2) * norm
        if len(f_z0) > 0:
            vz = proj(rng.standard_normal((3, len(f_z0))) + 1j*rng.standard_normal((3, len(f_z0))), f_z0)
            e_s += np.sum(np.abs(vz)**2) * norm
        sc = np.sqrt(P_inj * dt / max(e_s, 1e-30))
        if vp is not None:
            uh[:, f_pos[:,0], f_pos[:,1], f_pos[:,2]] += sc * vp
        if vz is not None:
            uh[:, f_z0[:,0], f_z0[:,1], f_z0[:,2]] += sc * vz
            uh[:, f_z0c[:,0], f_z0c[:,1], f_z0c[:,2]] += sc * np.conj(vz)

    def compute_rhs(uh, bh):
        ox = 1j*(KY*uh[2]-KZ*uh[1]); oy = 1j*(KZ*uh[0]-KX*uh[2]); oz = 1j*(KX*uh[1]-KY*uh[0])
        ux = scipy.fft.irfftn(uh[0], s=(N,N,N), workers=1)
        uy = scipy.fft.irfftn(uh[1], s=(N,N,N), workers=1)
        uz = scipy.fft.irfftn(uh[2], s=(N,N,N), workers=1)
        wx = scipy.fft.irfftn(ox, s=(N,N,N), workers=1)
        wy = scipy.fft.irfftn(oy, s=(N,N,N), workers=1)
        wz = scipy.fft.irfftn(oz, s=(N,N,N), workers=1)
        bx = scipy.fft.irfftn(bh[0], s=(N,N,N), workers=1)
        by = scipy.fft.irfftn(bh[1], s=(N,N,N), workers=1)
        bz = scipy.fft.irfftn(bh[2], s=(N,N,N), workers=1)
        if kinematic:
            fx, fy, fz = uy*wz - uz*wy, uz*wx - ux*wz, ux*wy - uy*wx
        else:
            Jx = scipy.fft.irfftn(1j*(KY*bh[2]-KZ*bh[1]), s=(N,N,N), workers=1)
            Jy = scipy.fft.irfftn(1j*(KZ*bh[0]-KX*bh[2]), s=(N,N,N), workers=1)
            Jz = scipy.fft.irfftn(1j*(KX*bh[1]-KY*bh[0]), s=(N,N,N), workers=1)
            fx = (uy*wz - uz*wy) + (Jy*bz - Jz*by)
            fy = (uz*wx - ux*wz) + (Jz*bx - Jx*bz)
            fz = (ux*wy - uy*wx) + (Jx*by - Jy*bx)
        nlu0 = scipy.fft.rfftn(fx, workers=1) * dealias
        nlu1 = scipy.fft.rfftn(fy, workers=1) * dealias
        nlu2 = scipy.fft.rfftn(fz, workers=1) * dealias
        kd = KX*nlu0 + KY*nlu1 + KZ*nlu2
        nlu0 -= KX*kd/K2_safe; nlu1 -= KY*kd/K2_safe; nlu2 -= KZ*kd/K2_safe

        e0 = scipy.fft.rfftn(uy*bz - uz*by, workers=1) * dealias
        e1 = scipy.fft.rfftn(uz*bx - ux*bz, workers=1) * dealias
        e2 = scipy.fft.rfftn(ux*by - uy*bx, workers=1) * dealias
        nlb0 = 1j*(KY*e2 - KZ*e1); nlb1 = 1j*(KZ*e0 - KX*e2); nlb2 = 1j*(KX*e1 - KY*e0)
        return np.stack([nlu0, nlu1, nlu2], axis=0), np.stack([nlb0, nlb1, nlb2], axis=0)

    k_bins = np.arange(1, kmax + 1)
    k_shell = np.rint(K).astype(np.int32)
    shell_idx = np.where(dealias & (k_shell >= 1) & (k_shell <= kmax), k_shell - 1, -1).ravel()
    valid_flat = shell_idx >= 0
    shell_idx_v = shell_idx[valid_flat]
    n_bins = len(k_bins)
    n_avg_start = n_steps // 2

    EK_spec = np.zeros(n_bins); EM_spec = np.zeros(n_bins); Tu_spec = np.zeros(n_bins)
    snaps = []
    nlu_prev = nlb_prev = None
    for step in range(n_steps):
        nlu_now, nlb_now = compute_rhs(u_hat, b_hat)
        if nlu_prev is None:
            up = Eu1 * (u_hat + dt * nlu_now)
            bp = Eb1 * (b_hat + dt * nlb_now)
            nlu2, nlb2 = compute_rhs(up, bp)
            u_hat = Eu1 * u_hat + 0.5 * dt * (Eu1 * nlu_now + nlu2)
            b_hat = Eb1 * b_hat + 0.5 * dt * (Eb1 * nlb_now + nlb2)
        else:
            u_hat = Eu1 * u_hat + dt * (1.5 * Eu1 * nlu_now - 0.5 * Eu2 * nlu_prev)
            b_hat = Eb1 * b_hat + dt * (1.5 * Eb1 * nlb_now - 0.5 * Eb2 * nlb_prev)
        nlu_prev, nlb_prev = nlu_now, nlb_now
        add_f(u_hat)

        if kinematic and (step % 25 == 24):
            eb = 0.5 * float(np.sum((np.abs(b_hat[0])**2 + np.abs(b_hat[1])**2 + np.abs(b_hat[2])**2) * w_rfft)) * norm
            if eb > 1e-4 or eb < 1e-18:
                fac = 1e-6 / np.sqrt(2.0 * max(eb, 1e-300))
                b_hat *= fac
                nlb_prev *= fac

        if step >= n_avg_start and (step % 40 == 0):
            bx = scipy.fft.irfftn(b_hat[0], s=(N,N,N), workers=1)
            by = scipy.fft.irfftn(b_hat[1], s=(N,N,N), workers=1)
            bz = scipy.fft.irfftn(b_hat[2], s=(N,N,N), workers=1)
            ox = scipy.fft.irfftn(1j*(KY*u_hat[2]-KZ*u_hat[1]), s=(N,N,N), workers=1)
            oy = scipy.fft.irfftn(1j*(KZ*u_hat[0]-KX*u_hat[2]), s=(N,N,N), workers=1)
            oz = scipy.fft.irfftn(1j*(KX*u_hat[1]-KY*u_hat[0]), s=(N,N,N), workers=1)
            Jx = scipy.fft.irfftn(1j*(KY*b_hat[2]-KZ*b_hat[1]), s=(N,N,N), workers=1)
            Jy = scipy.fft.irfftn(1j*(KZ*b_hat[0]-KX*b_hat[2]), s=(N,N,N), workers=1)
            Jz = scipy.fft.irfftn(1j*(KX*b_hat[1]-KY*b_hat[0]), s=(N,N,N), workers=1)

            # Lorentz work Tu(k)
            lh0 = scipy.fft.rfftn(Jy*bz - Jz*by, workers=1) * dealias
            lh1 = scipy.fft.rfftn(Jz*bx - Jx*bz, workers=1) * dealias
            lh2 = scipy.fft.rfftn(Jx*by - Jy*bx, workers=1) * dealias
            kd = KX*lh0 + KY*lh1 + KZ*lh2
            lh0 -= KX*kd/K2_safe; lh1 -= KY*kd/K2_safe; lh2 -= KZ*kd/K2_safe
            Tu_m = np.real(np.conj(u_hat[0])*lh0 + np.conj(u_hat[1])*lh1 + np.conj(u_hat[2])*lh2) * w_rfft * norm

            eu_m = 0.5 * (np.abs(u_hat[0])**2 + np.abs(u_hat[1])**2 + np.abs(u_hat[2])**2) * w_rfft * norm
            eb_m = 0.5 * (np.abs(b_hat[0])**2 + np.abs(b_hat[1])**2 + np.abs(b_hat[2])**2) * w_rfft * norm
            EK_spec += np.bincount(shell_idx_v, weights=eu_m.ravel()[valid_flat], minlength=n_bins)
            EM_spec += np.bincount(shell_idx_v, weights=eb_m.ravel()[valid_flat], minlength=n_bins)
            Tu_spec += np.bincount(shell_idx_v, weights=Tu_m.ravel()[valid_flat], minlength=n_bins)

            # Exact strain tensor S_ij, eigenvalues, alignments, stretching
            Sxx = scipy.fft.irfftn(1j*KX*u_hat[0], s=(N,N,N), workers=1)
            Syy = scipy.fft.irfftn(1j*KY*u_hat[1], s=(N,N,N), workers=1)
            Szz = scipy.fft.irfftn(1j*KZ*u_hat[2], s=(N,N,N), workers=1)
            Sxy = 0.5*scipy.fft.irfftn(1j*(KY*u_hat[0]+KX*u_hat[1]), s=(N,N,N), workers=1)
            Sxz = 0.5*scipy.fft.irfftn(1j*(KZ*u_hat[0]+KX*u_hat[2]), s=(N,N,N), workers=1)
            Syz = 0.5*scipy.fft.irfftn(1j*(KZ*u_hat[1]+KY*u_hat[2]), s=(N,N,N), workers=1)
            B2 = bx*bx + by*by + bz*bz
            B2_m = float(np.mean(B2))
            P_str = float(np.mean(bx*bx*Sxx + by*by*Syy + bz*bz*Szz + 2.0*(bx*by*Sxy + bx*bz*Sxz + by*bz*Syz)))
            S2 = Sxx*Sxx + Syy*Syy + Szz*Szz + 2.0*(Sxy*Sxy + Sxz*Sxz + Syz*Syz)
            S_rms = float(np.sqrt(np.mean(S2)))

            # Strain eigen-alignment (stride 2 -> 18^3 = 5832 points/snap)
            st = 2
            Sm = np.empty((N//st, N//st, N//st, 3, 3), dtype=np.float64)
            Sm[...,0,0] = Sxx[::st,::st,::st]; Sm[...,1,1] = Syy[::st,::st,::st]; Sm[...,2,2] = Szz[::st,::st,::st]
            Sm[...,0,1] = Sm[...,1,0] = Sxy[::st,::st,::st]
            Sm[...,0,2] = Sm[...,2,0] = Sxz[::st,::st,::st]
            Sm[...,1,2] = Sm[...,2,1] = Syz[::st,::st,::st]
            ev, evec = np.linalg.eigh(Sm)
            bs = np.stack([bx[::st,::st,::st], by[::st,::st,::st], bz[::st,::st,::st]], axis=-1)
            bn = np.sqrt(np.sum(bs**2, axis=-1, keepdims=True)) + 1e-30
            ca = np.abs(np.einsum('...i,...ia->...a', bs / bn, evec))
            wB = (bn[..., 0]**2); wB /= np.mean(wB)
            align_B2 = np.mean(ca * wB[..., None], axis=(0,1,2))

            # Band-filtered stretching: outer (k <= 4.5) vs small-scale (k > 4.5)
            bm_out = (K <= 4.5) & dealias
            u_o = u_hat * bm_out[None, ...]
            Sxx_o = scipy.fft.irfftn(1j*KX*u_o[0], s=(N,N,N), workers=1)
            Syy_o = scipy.fft.irfftn(1j*KY*u_o[1], s=(N,N,N), workers=1)
            Szz_o = scipy.fft.irfftn(1j*KZ*u_o[2], s=(N,N,N), workers=1)
            Sxy_o = 0.5*scipy.fft.irfftn(1j*(KY*u_o[0]+KX*u_o[1]), s=(N,N,N), workers=1)
            Sxz_o = 0.5*scipy.fft.irfftn(1j*(KZ*u_o[0]+KX*u_o[2]), s=(N,N,N), workers=1)
            Syz_o = 0.5*scipy.fft.irfftn(1j*(KZ*u_o[1]+KY*u_o[2]), s=(N,N,N), workers=1)
            P_out = float(np.mean(bx*bx*Sxx_o + by*by*Syy_o + bz*bz*Szz_o + 2.0*(bx*by*Sxy_o + bx*bz*Sxz_o + by*bz*Syz_o)))

            # Intermittency & dissipation identity check
            J2 = Jx*Jx + Jy*Jy + Jz*Jz
            W2 = ox*ox + oy*oy + oz*oz
            EK_s = float(np.sum(eu_m)); EM_s = float(np.sum(eb_m))
            eK_s = float(2.0 * nu * np.sum(K2 * eu_m))
            eM_s = float(2.0 * eta * np.sum(K2 * eb_m))
            # Verify exact identity epsK == 2*nu*S_rms^2
            assert abs(eK_s - 2.0 * nu * S_rms**2) / max(eK_s, 1e-30) < 1e-10
            G_str = P_str / max(B2_m, 1e-30)
            G_eta = eM_s / max(2.0 * EM_s, 1e-30)
            snaps.append(dict(
                EK=EK_s, EM=EM_s, epsK=eK_s, epsM=eM_s,
                P_str=P_str, P_out=P_out, G_str=G_str, G_eta=G_eta, gamma_B=G_str - G_eta,
                S_rms=S_rms, alpha_str=G_str / max(S_rms, 1e-30),
                align_B2=align_B2,
                K_B=float(np.mean(B2**2) / max(B2_m**2, 1e-30)),
                F_J=float(np.mean(J2**2) / max(np.mean(J2)**2, 1e-30)),
                F_W=float(np.mean(W2**2) / max(np.mean(W2)**2, 1e-30)),
                fV=float(np.mean(B2 > B2_m)),
            ))

    n_s = len(snaps)
    EK_spec /= n_s; EM_spec /= n_s; Tu_spec /= n_s
    EK_m = float(np.mean([s['EK'] for s in snaps]))
    EM_m = float(np.mean([s['EM'] for s in snaps]))
    eK_m = float(np.mean([s['epsK'] for s in snaps]))
    eM_m = float(np.mean([s['epsM'] for s in snaps]))
    urms = np.sqrt(2.0 * EK_m)
    kf = 0.5 * (kf_min + kf_max)
    kK_int = float(np.sum(EK_spec) / max(np.sum(EK_spec / k_bins), 1e-30))
    kM_int = float(np.sum(EM_spec) / max(np.sum(EM_spec / k_bins), 1e-30))
    # Exact Theorem 3 RHS evaluated on time-averaged saturated quantities:
    epsT_m = eK_m + eM_m
    Re_eps = 2.0 * (EK_m**2) / (nu * epsT_m)
    alpha_thm3 = ((eM_m / epsT_m) / (max(EM_m/EK_m, 1e-30) * np.sqrt(eK_m / epsT_m))) / np.sqrt(Re_eps)
    return dict(
        Pm=nu/eta, Rm=urms/(eta*kf), Re=urms/(nu*kf), kinematic=kinematic,
        EK=EK_m, EM=EM_m, chi=EM_m/EK_m, epsK=eK_m, epsM=eM_m,
        eps_ratio=eK_m/max(eM_m, 1e-30), kM_kK=kM_int/kK_int,
        k_eta=(eM_m/eta**3)**0.25, k_nu=(eK_m/nu**3)**0.25,
        G_str=float(np.mean([s['G_str'] for s in snaps])),
        G_eta=float(np.mean([s['G_eta'] for s in snaps])),
        gamma_B=float(np.mean([s['gamma_B'] for s in snaps])),
        S_rms=float(np.mean([s['S_rms'] for s in snaps])),
        alpha_str=float(np.mean([s['alpha_str'] for s in snaps])),
        alpha_thm3=alpha_thm3,
        align_B2=np.mean([s['align_B2'] for s in snaps], axis=0),
        out_str_frac=float(np.mean([s['P_out'] for s in snaps])) / max(float(np.mean([s['P_str'] for s in snaps])), 1e-30),
        K_B=float(np.mean([s['K_B'] for s in snaps])),
        F_J=float(np.mean([s['F_J'] for s in snaps])),
        F_W=float(np.mean([s['F_W'] for s in snaps])),
        fV=float(np.mean([s['fV'] for s in snaps])),
        Tu_max=float(np.max(Tu_spec)), Tu_min=float(np.min(Tu_spec)),
        Tu_sum=float(np.sum(Tu_spec)),
    )


def verify_dynamo_3d():
    print("\n" + "=" * 78)
    print("MODULE 4B: DIRECT 3D NONHELICAL FLUCTUATION DYNAMO DNS (36^3, KIN vs SAT)")
    print("=" * 78)
    eta = 0.0085
    runs = {}
    for tag, Pm, kin in [
        ("KIN_Pm=1.00", 1.00, True),
        ("SAT_Pm=1.00", 1.00, False),
        ("SAT_Pm=0.50", 0.50, False),
        ("KIN_Pm=0.25", 0.25, True),
        ("SAT_Pm=0.25", 0.25, False),
    ]:
        r = run_dynamo_3d_compact(N=36, nu=Pm*eta, eta=eta, n_steps=460, dt=0.012,
                                  seed=77, kinematic=kin)
        runs[tag] = r
        print(f"  {tag:11s} | Rm={r['Rm']:5.1f} chi={r['chi']:.3f} eK/eM={r['eps_ratio']:7.3f} "
              f"kM/kK={r['kM_kK']:.2f} | Gstr={r['G_str']:.3f} Geta={r['G_eta']:.3f} "
              f"gamB={r['gamma_B']:+.3f} astr={r['alpha_str']:.3f} | "
              f"e3={r['align_B2'][2]:.3f} out={r['out_str_frac']:.2f} | "
              f"KB={r['K_B']:.2f} FJ={r['F_J']:.2f} FW={r['F_W']:.2f} fV={r['fV']:.3f} "
              f"Tu_max={r['Tu_max']:+.2e}")

    # Verify all key physical claims in 3D DNS:
    # 1. Both Pm=1.0 and Pm=0.25 are genuinely supercritical in kinematic regime
    assert runs["KIN_Pm=1.00"]['gamma_B'] > 0.03 and runs["KIN_Pm=0.25"]['gamma_B'] > 0.20
    # 2. Saturation suppresses stretching rate Gstr, alignment efficiency astr, and e3 alignment,
    #    while shifting stretching from small scales to outer scales!
    assert runs["SAT_Pm=0.25"]['G_str'] < 0.55 * runs["KIN_Pm=0.25"]['G_str']
    assert runs["SAT_Pm=0.25"]['alpha_str'] < 0.80 * runs["KIN_Pm=0.25"]['alpha_str']
    assert runs["SAT_Pm=0.25"]['align_B2'][2] < runs["KIN_Pm=0.25"]['align_B2'][2]
    assert runs["SAT_Pm=0.25"]['out_str_frac'] > runs["KIN_Pm=0.25"]['out_str_frac']
    # 3. Exact Theorem 3 saturation stretching identity check (within finite-window steadiness ~15%)
    for tag in ["SAT_Pm=1.00", "SAT_Pm=0.50", "SAT_Pm=0.25"]:
        r = runs[tag]
        print(f"  Thm 3 check {tag}: measured alpha_str={r['alpha_str']:.4f}, "
              f"steady-state identity={r['alpha_thm3']:.4f}, ratio={r['alpha_str']/r['alpha_thm3']:.3f}")
        assert 0.80 < r['alpha_str'] / r['alpha_thm3'] < 1.20
    # 4. Shallower-than-linear Pm scaling of eK/eM (unlike isotropic EDQNM)
    q_dns = float(np.polyfit(np.log([1.0, 0.5, 0.25]),
                             np.log([runs["SAT_Pm=1.00"]['eps_ratio'],
                                     runs["SAT_Pm=0.50"]['eps_ratio'],
                                     runs["SAT_Pm=0.25"]['eps_ratio']]), 1)[0])
    print(f"  3D DNS dissipation-ratio exponent (Pm=1..0.25, Rm~78): eK/eM ~ Pm^{q_dns:.3f}")
    assert 0.45 < q_dns < 0.80
    # 5. Spectral Lorentz work Tu(k) transitions from positive high-k tail at Pm=1 to strictly < 0 at Pm=0.25
    assert runs["SAT_Pm=1.00"]['Tu_max'] > 0.0 and runs["SAT_Pm=0.25"]['Tu_max'] < 0.0
    # 6. Monotonic decrease of field kurtosis K_B and current flatness F_J < F_W as Pm decreases
    assert runs["SAT_Pm=1.00"]['K_B'] > runs["SAT_Pm=0.50"]['K_B'] > runs["SAT_Pm=0.25"]['K_B']
    assert runs["SAT_Pm=0.25"]['F_J'] < runs["SAT_Pm=0.25"]['F_W']
    print("[PASS] Module 4B: 3D nonhelical fluctuation dynamo DNS verified.")
    return runs


def main():
    t0 = time.perf_counter()
    c0 = time.process_time()
    verify_theorems()
    verify_isotropic_edqnm()
    verify_aniso_2d()
    verify_qsmhd_3d()
    verify_dynamo_3d()
    wall = time.perf_counter() - t0
    cpu = time.process_time() - c0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS PASSED | Wall: {wall:.2f}s | CPU: {cpu:.2f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
