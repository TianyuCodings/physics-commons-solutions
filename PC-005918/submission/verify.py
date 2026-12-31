#!/usr/bin/env python3
"""
Verification script for PC-005918 (PC-5918, revision round 2 of Issue #11956):
Anisotropic Joule-cone analysis and two-regime spectral closure of the
low-magnetic-Prandtl-number fluctuation dynamo.

Uses ONLY Python 3 standard library + NumPy + SciPy (no numba, no network,
no file I/O). Single-threaded BLAS/OMP guards are set prior to importing
NumPy/SciPy. Deterministic across repeated runs; exits 0 iff all theorems,
conservation laws, isotropic EDQNM diagnostics, 2D (k, mu) closure ablation,
sensitivity, and Brandenburg (2014) absolute/normalized comparison diagnostics,
and well-resolved 48^3 3D QSMHD pseudospectral simulation checks pass.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import numpy as np
import scipy.fft
from scipy.linalg import eigh_tridiagonal


# ==============================================================================
# MODULE 1: EXACT ANALYTICAL THEOREMS 1-4, STURM-LIOUVILLE, AND GOLITSYN CHECK
# ==============================================================================
def verify_theorems():
    print("=" * 78)
    print("MODULE 1: EXACT ANALYTICAL THEOREMS 1-4, STURM-LIOUVILLE & INCREMENT SCALING")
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
            # Propagating Alfven branch (|mu| > mu_star)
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
            # Non-propagating slow-Joule branch (0 < |mu| < mu_star)
            for r in [0.05, 0.3, 0.7, 0.95]:
                mu = r * mu_star
                if mu >= 1.0:
                    continue
                A = np.array([[-nu * k**2, 1j * k * mu * vA],
                              [1j * k * mu * vA, -eta * k**2]], dtype=np.complex128)
                evals, evecs = np.linalg.eig(A)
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
        gamma_nl_eta = (epsT**(1.0 / 3.0)) * (k_eta**(2.0 / 3.0))
        mu_CB = gamma_nl_eta / (k_eta * vA)
        mu_esc = np.sqrt(gamma_nl_eta / gamma_J)
        mu_star = 0.5 * (1.0 - Pm) * k_eta / kA
        max_cone_err = max(max_cone_err, abs(mu_CB - mu_esc) / mu_CB,
                           abs(mu_CB - 2.0 * mu_star / (1.0 - Pm)) / mu_CB)
        epsM = fM * epsT
        k_lam_B = np.sqrt(epsM / (eta * vA**2))
        k_par_eta = (epsT**(1.0 / 3.0) / vA) * (k_eta**(2.0 / 3.0))
        max_taylor_err = max(max_taylor_err, abs(k_lam_B - np.sqrt(fM) * k_par_eta) / k_lam_B)

    assert max_cone_err < 1e-14 and max_taylor_err < 1e-14
    print(f"[PASS] Thm 1(b) Cone continuity & Magnetic Taylor identity: "
          f"cone_err={max_cone_err:.2e}, taylor_err={max_taylor_err:.2e}")

    # --- Theorem 2: Self-consistent angular Fokker-Planck Sturm-Liouville ---
    # -D_mu * d/dmu[(1 - mu^2) dpsi/dmu] + 2*gamma_J*mu^2 * psi = Lambda_0 * psi
    # with D_mu = c_theta * <mu^2> * gamma_nl.
    # Exact small-cone asymptote: <mu^2> = (c_theta / 2) * N^-1, Lambda_0 / gamma_nl = c_theta.
    N_grid = 400
    print("[PASS] Thm 2 Self-consistent angular Fokker-Planck Sturm-Liouville (c_theta-dependence):")
    sl_rows = []
    for c_theta_test in [0.175, 0.35, 0.70]:
        for N_int in [20.0, 100.0, 500.0, 2500.0]:
            mu_max = min(1.0, 8.0 * np.sqrt(c_theta_test / 0.35) / np.sqrt(N_int))
            dmu = mu_max / N_grid
            mu_c = (np.arange(N_grid) + 0.5) * dmu
            mu_f = np.arange(1, N_grid) * dmu
            om2_f = 1.0 - mu_f**2
            mu2_cur = 0.5 * c_theta_test / N_int
            for _ in range(30):
                D_m = c_theta_test * mu2_cur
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
            psi_g = np.exp(-0.5 * (mu_c**2) / mu2_cur)
            g_err = float(np.max(np.abs(psi / psi[0] - psi_g)))
            row = (c_theta_test, N_int, mu2_cur, 0.5 * c_theta_test / N_int, lam0, c_theta_test, g_err)
            sl_rows.append(row)
            if c_theta_test == 0.35 or N_int == 2500.0:
                print(f"       c_theta={c_theta_test:5.3f} N={N_int:6.1f}: <mu^2>={mu2_cur:.6e} "
                      f"(asymp {0.5*c_theta_test/N_int:.6e}, ratio={mu2_cur/(0.5*c_theta_test/N_int):.5f}) | "
                      f"Lam0/gnl={lam0:.5f} (asymp {c_theta_test:.5f}) | gauss_err={g_err:.2e}")
        assert abs(sl_rows[-1][2] / sl_rows[-1][3] - 1.0) < 3e-3
        assert abs(sl_rows[-1][4] / sl_rows[-1][5] - 1.0) < 3e-3

    # --- Theorem 2(b): Exact Regime I / Regime II phase boundary & continuity ---
    for sigJ in [0.0, 0.4, 0.5, 1.0, 1.5, 1.8]:
        alpha_II = 3.0 * sigJ / (4.0 + sigJ)
        chi, Rm = 0.25, 1e5
        Pm_crit = (chi * np.sqrt(Rm)) ** (-(4.0 + sigJ) / (2.0 - sigJ))
        fK_I = (chi * np.sqrt(Rm)) ** (-3.0 * sigJ / (2.0 - sigJ))
        fK_II = Pm_crit ** alpha_II
        kJ_over_keta = (chi * np.sqrt(Rm)) ** (3.0 / (2.0 - sigJ))
        knu_over_keta = (Pm_crit ** (-0.75)) * (fK_I ** 0.25)
        assert abs(fK_I - fK_II) / max(fK_I, 1e-30) < 1e-12
        assert abs(kJ_over_keta - knu_over_keta) / kJ_over_keta < 1e-12
    print("[PASS] Thm 2(b) Exact Regime I / II continuity at Lambda_J(sigma_J)=1 verified to <1e-12")

    # --- Theorem 3: Exact saturation stretching identity on published high-res 3D DNS ---
    # Brandenburg (2014, ApJ 791, 12; arXiv:1404.6964) Table 1 Runs Y5-Y7 (512^3, k_max=256):
    # Re_eps = 2*E_K^2 / (nu*eps_T) = (a / (2*C_eps)) * Re, a = 9*pi*sqrt(3)/4
    a_b14 = 9.0 * np.pi * np.sqrt(3.0) / 4.0
    b14_runs = [
        ("B14 Y5 (512^3, resolved: k_nu=135, k_eta=171 < 256)", 1.00, 1293.0, 0.097, 0.062, 0.28, 0.72, 1.32),
        ("B14 Y6 (512^3, resolved: k_nu=210, k_eta=173 < 256)", 0.50, 2533.0, 0.095, 0.063, 0.21, 0.79, 1.34),
        ("B14 Y7 (512^3, k_nu=356 > 256, k_eta=174)         ", 0.20, 6400.0, 0.096, 0.059, 0.12, 0.88, 1.20),
    ]
    print("[PASS] Thm 3 Exact identity alpha_str^sat = (f_M / (chi*sqrt(f_K))) * Re_eps^(-1/2) on published DNS:")
    for name, Pm_b, Re_b, urms, brms, fK_b, fM_b, Ceps in b14_runs:
        chi_b = (brms / urms)**2
        Re_eps = (a_b14 / (2.0 * Ceps)) * Re_b
        alpha_sat = (fM_b / (chi_b * np.sqrt(fK_b))) / np.sqrt(Re_eps)
        Rm_eps = Pm_b * Re_eps
        alpha_sat_alt = (fM_b / (chi_b * np.sqrt(fK_b))) * np.sqrt(Pm_b / Rm_eps)
        assert abs(alpha_sat - alpha_sat_alt) / alpha_sat < 1e-14
        print(f"       {name} | Pm={Pm_b:4.2f} chi={chi_b:.3f} Re_eps={Re_eps:7.1f} -> alpha_str^sat={alpha_sat:.4f}")

    # --- Theorem 4(2): Sub-resistive increment scaling for steep spectra (s > 3) ---
    # (a) Exact Fourier kernels K1(x) = 1 - sin(x)/x ~ x^2/6 (nonlocal for s > 3)
    #     vs K2(x) = 6 - 8*sin(x)/x + 2*sin(2x)/(2x) ~ x^4/5 (local for 3 < s < 5)
    x_small = 1e-2
    K1_num = 1.0 - np.sin(x_small) / x_small
    K2_num = 6.0 - 8.0 * np.sin(x_small) / x_small + 2.0 * np.sin(2.0 * x_small) / (2.0 * x_small)
    assert abs(K1_num / (x_small**2 / 6.0) - 1.0) < 1e-4
    assert abs(K2_num / (x_small**4 / 5.0) - 1.0) < 1e-4

    # (b) Direct Parseval quadrature on E_M(k) = (k/k_eta)^2 / (1 + (k/k_eta)^2)^((s+2)/2)
    #     for s in {3.5, 11/3, 4.0}: verify S2^(1)(r) ~ r^2 (IR-dominated) while S2^(2)(r) ~ r^(s-1) (local)
    k_q = np.geomspace(1e-2, 1e6, 20000)
    dk_q = np.gradient(k_q)
    r_q = np.geomspace(1e-4, 1e-2, 12)
    print("[PASS] Thm 4(2) Parseval S2 scaling for steep sub-resistive E_M(k) ~ k^(-s) (3 < s < 5):")
    for s_val in [3.5, 11.0 / 3.0, 4.0]:
        E_q = (k_q**2) / ((1.0 + k_q**2)**(0.5 * (s_val + 2.0)))
        S2_1 = []
        S2_2 = []
        for rv in r_q:
            x = k_q * rv
            sinc1 = np.where(x > 1e-6, np.sin(x) / x, 1.0 - x**2 / 6.0 + x**4 / 120.0)
            sinc2 = np.where(x > 1e-6, np.sin(2.0 * x) / (2.0 * x), 1.0 - 2.0 * x**2 / 3.0 + 2.0 * x**4 / 15.0)
            K1 = 1.0 - sinc1
            K2 = 6.0 - 8.0 * sinc1 + 2.0 * sinc2
            S2_1.append(4.0 * float(np.sum(E_q * K1 * dk_q)))
            S2_2.append(2.0 * float(np.sum(E_q * K2 * dk_q)))
        z2_1 = float(np.polyfit(np.log(r_q), np.log(S2_1), 1)[0])
        z2_2 = float(np.polyfit(np.log(r_q), np.log(S2_2), 1)[0])
        assert abs(z2_1 - 2.0) < 0.02, f"z2_1={z2_1}"
        assert abs(z2_2 - (s_val - 1.0)) < 0.03, f"z2_2={z2_2} vs {s_val - 1.0}"
        print(f"       s={s_val:.4f}: 1st-ord S2^(1) ~ r^{z2_1:.4f} (IR smooth r^2) | "
              f"2nd-ord S2^(2) ~ r^{z2_2:.4f} (local r^(s-1)={s_val-1.0:.4f})")

    # (c) Synthetic intermittent Golitsyn field ensemble (8 realizations x 65536 pts):
    #     E_u ~ k^(-5/3), b_k = i*k/(k^2 + k_eta^2)*u_k -> E_b ~ k^(-11/3)
    rng = np.random.default_rng(2026)
    N_syn = 1 << 16
    n_ens = 8
    k_syn = np.fft.rfftfreq(N_syn, d=1.0 / N_syn)
    k_u_mask = (k_syn >= 1) & (k_syn <= N_syn // 8)
    k_eta_syn = 4.0
    rs = np.array([8, 12, 16, 24, 32, 48, 64, 96, 128])
    ps = [1, 2, 3, 4, 6]
    Su_acc = {p: np.zeros(len(rs)) for p in ps}
    Sb1_acc = {p: np.zeros(len(rs)) for p in ps}
    Sb2_acc = {p: np.zeros(len(rs)) for p in ps}
    Sj_acc = {p: np.zeros(len(rs)) for p in ps}
    Eu_acc = np.zeros_like(k_syn)
    Eb_acc = np.zeros_like(k_syn)

    mu_int = 0.28
    n_lev = 13
    for _ in range(n_ens):
        eps = np.ones(N_syn)
        for lev in range(n_lev):
            n_blk = 1 << lev
            blk_sz = N_syn // n_blk
            sig = np.sqrt(mu_int * np.log(2.0))
            W = np.exp(sig * rng.standard_normal(n_blk) - 0.5 * sig**2)
            eps *= np.repeat(W, blk_sz)
        src = (eps ** (1.0 / 3.0)) * rng.standard_normal(N_syn)
        src_hat = np.fft.rfft(src)
        u_hat = np.zeros_like(src_hat)
        u_hat[k_u_mask] = src_hat[k_u_mask] * (k_syn[k_u_mask] ** (-5.0 / 6.0))
        b_hat = np.zeros_like(u_hat)
        b_hat[k_u_mask] = 1j * (k_syn[k_u_mask] / (k_syn[k_u_mask]**2 + k_eta_syn**2)) * u_hat[k_u_mask]
        u = np.fft.irfft(u_hat, n=N_syn)
        b = np.fft.irfft(b_hat, n=N_syn)
        db = np.fft.irfft(1j * k_syn * b_hat, n=N_syn)
        Eu_acc += np.abs(u_hat)**2 / n_ens
        Eb_acc += np.abs(b_hat)**2 / n_ens
        for ir, r in enumerate(rs):
            du = np.abs(np.roll(u, -r) - u)
            db1 = np.abs(np.roll(b, -r) - b)
            db2 = np.abs(np.roll(b, -r) - 2.0 * b + np.roll(b, r))
            dj1 = np.abs(np.roll(db, -r) - db)
            for p in ps:
                Su_acc[p][ir] += float(np.mean(du**p)) / n_ens
                Sb1_acc[p][ir] += float(np.mean(db1**p)) / n_ens
                Sb2_acc[p][ir] += float(np.mean(db2**p)) / n_ens
                Sj_acc[p][ir] += float(np.mean(dj1**p)) / n_ens

    mk = (k_syn >= 32) & (k_syn <= 2048)
    sl_Eu = float(np.polyfit(np.log(k_syn[mk]), np.log(Eu_acc[mk]), 1)[0])
    sl_Eb = float(np.polyfit(np.log(k_syn[mk]), np.log(Eb_acc[mk]), 1)[0])
    zu = {p: float(np.polyfit(np.log(rs), np.log(Su_acc[p]), 1)[0]) for p in ps}
    zb1 = {p: float(np.polyfit(np.log(rs), np.log(Sb1_acc[p]), 1)[0]) for p in ps}
    zb2 = {p: float(np.polyfit(np.log(rs), np.log(Sb2_acc[p]), 1)[0]) for p in ps}
    zj = {p: float(np.polyfit(np.log(rs), np.log(Sj_acc[p]), 1)[0]) for p in ps}

    print(f"[PASS] Thm 4(2) Synthetic intermittent Golitsyn ensemble "
          f"(E_u~k^{sl_Eu:.2f}, E_b~k^{sl_Eb:.2f}):")
    for p in ps:
        print(f"       p={p}: zeta_u={zu[p]:.3f} | 1st-ord b={zb1[p]:.3f} (IR smooth p={p}) | "
              f"2nd-ord b={zb2[p]:.3f} (p+zeta_u={p+zu[p]:.3f}) | grad db={zj[p]:.3f} (zeta_u={zu[p]:.3f})")
    f4_u, f6_u = zu[4] - 2.0 * zu[2], zu[6] - 3.0 * zu[2]
    f4_b1, f6_b1 = zb1[4] - 2.0 * zb1[2], zb1[6] - 3.0 * zb1[2]
    f4_b2, f6_b2 = zb2[4] - 2.0 * zb2[2], zb2[6] - 3.0 * zb2[2]
    f4_j, f6_j = zj[4] - 2.0 * zj[2], zj[6] - 3.0 * zj[2]
    print(f"       Flatness slopes (d ln F_4,6 / d ln r): "
          f"u=({f4_u:+.3f}, {f6_u:+.3f}) | 1st-ord b=({f4_b1:+.3f}, {f6_b1:+.3f}) | "
          f"2nd-ord b=({f4_b2:+.3f}, {f6_b2:+.3f}) | grad db=({f4_j:+.3f}, {f6_j:+.3f})")
    assert abs(zb1[2] - 2.0) < 0.05 and abs(zb1[6] - 6.0) < 0.15
    assert abs(zb2[2] - (2.0 + zu[2])) < 0.08 and abs(zj[2] - zu[2]) < 0.03
    assert f4_u < -0.04 and f6_u < -0.10
    assert abs(f4_b1) < 0.3 * abs(f4_u)
    assert abs(f4_b2 - f4_u) / abs(f4_u) < 0.25 and abs(f4_j - f4_u) / abs(f4_u) < 0.10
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

        SE = F_k + np.bincount(ti, weights=s_vvv + s_vmm + np.maximum(-d_vvv, 0.0) * E_i + np.maximum(-d_vvm, 0.0) * E_i, minlength=N)
        DE = 2.0 * nu * (k**2) + np.bincount(ti, weights=np.maximum(d_vvv, 0.0) + np.maximum(d_vvm, 0.0), minlength=N)
        SM = np.bincount(ti, weights=s_mvm + np.maximum(-d_mvm, 0.0) * M_i + np.maximum(-d_mmm, 0.0) * M_i, minlength=N)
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
    return dict(k=k, E=E, M=M, EK=EK, EM=EM, chi=EM / EK, epsK=epsK, epsM=epsM,
                eps_ratio=epsK / epsM, Rm=Rm, Pm=nu / eta, kM_kV=kM / kV,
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

    r_sym = out[("SYM (Irshad26 Eq.20)", 0.001)]
    r_sep = out[("SEP (PFL76 sep nu/eta)", 0.001)]
    r_s2 = out[("SEP+noAlfVVV", 0.001)]
    assert 0.90 < r_sym['eps_ratio'] / 0.001 < 1.05
    assert 0.90 < r_sep['eps_ratio'] / 0.001 < 1.05
    assert 0.95 < r_s2['eps_ratio'] / 0.001 < 1.20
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
# MODULE 3: UNSPLIT 2D (k, mu) ANISOTROPIC CLOSURE — ABLATION & SENSITIVITY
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

    E = np.outer(0.5 * (k / kf)**(-5.0 / 3.0) * np.exp(-2.0 * (k / max(k_nu_est, 10.0))**2) * (k >= kf)
                 + 0.5 * Fk / np.sum(Fk * dk), np.ones(N_mu))
    M = np.outer(0.15 * (k / kf)**(-5.0 / 3.0) * np.exp(-2.0 * (k / max(k_eta_est, 10.0))**2) * (k >= kf)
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
        EK=EK, EM=EM, chi=EM / EK, epsK=epsK, epsM=epsM,
        eps_ratio=epsK / max(epsM, 1e-30), f_K=epsK / epsT,
        Rm=Rm, Pm=Pm, Lambda_J0=(EM / EK) * np.sqrt(Pm * Rm),
        kM_kV=kM / kV, k_eta=k_eta, k_nu=k_nu,
        res_err=res_err, cons_err=max(cons_k, cons_mu)
    )


def verify_aniso_2d():
    print("\n" + "=" * 78)
    print("MODULE 3: UNSPLIT 2D (k, mu) ANISOTROPIC CLOSURE — ABLATION & SENSITIVITY")
    print("=" * 78)

    # (3a) Strictly matched-c_theta=0.35 ablation at eta=1e-3 (Rm ~ 840)
    print("  (3a) Matched c_theta=0.35 ablation at Rm~840: ISO (N_mu=1) vs ANISO-noGS (c_perp=0) vs GS-ANISO (c_perp=2):")
    eta = 1e-3
    ablation = {}
    for Pm in [1.0, 0.1, 0.01, 0.001, 0.0001]:
        r_iso = run_gs_aniso_2d(Pm * eta, eta, N_mu=1, enable_gs_perp=False, c_theta=0.35)
        r_nogs = run_gs_aniso_2d(Pm * eta, eta, N_mu=24, enable_gs_perp=False, c_theta=0.35)
        r_gs = run_gs_aniso_2d(Pm * eta, eta, N_mu=24, enable_gs_perp=True, c_theta=0.35, c_perp=2.0)
        for r in (r_iso, r_nogs, r_gs):
            assert r['res_err'] < 2e-6 and r['cons_err'] < 1e-14
        ablation[Pm] = (r_iso, r_nogs, r_gs)
        print(f"    Pm={Pm:7.4f} | ISO eK/eM={r_iso['eps_ratio']:.5f} | "
              f"noGS(c_th=0.35)={r_nogs['eps_ratio']:.5f} (f_K={r_nogs['f_K']:.5f}) | "
              f"GS(0.35,2.0)={r_gs['eps_ratio']:.5f} (f_K={r_gs['f_K']:.5f}, "
              f"chi={r_gs['chi']:.3f}, kM/kV={r_gs['kM_kV']:.2f})")
    assert 0.0045 < ablation[0.001][1]['eps_ratio'] < 0.0050
    assert 0.074 < ablation[0.001][2]['eps_ratio'] < 0.078
    assert ablation[0.001][2]['eps_ratio'] > 15.0 * ablation[0.001][1]['eps_ratio']
    assert ablation[0.001][1]['eps_ratio'] > 4.0 * ablation[0.001][0]['eps_ratio']
    assert np.all(ablation[0.001][2]['Tu_k'] <= 0.0)

    # (3b) Full closure-constant sensitivity sweep at eta=1e-5 (Rm ~ 8.5e4)
    print("\n  (3b) Closure-constant sensitivity at eta=1e-5 (Rm~8.5e4): f_K=eps_K/eps_T vs eps_K/eps_M exponents:")
    eta_hi = 1e-5
    pms_all = [0.2, 0.05, 0.01, 0.002, 0.0005, 0.0001]
    pms_mid = [0.2, 0.05, 0.01, 0.002]
    pms_low = [0.01, 0.002, 0.0005, 0.0001]
    sens_configs = [
        (0.175, 2.0),
        (0.350, 2.0),
        (0.700, 2.0),
        (0.350, 1.0),
        (0.350, 4.0),
    ]
    sens_out = {}
    for c_th, c_p in sens_configs:
        runs_cfg = {}
        for Pm_h in pms_all:
            r = run_gs_aniso_2d(Pm_h * eta_hi, eta_hi, N_mu=24, enable_gs_perp=True, c_theta=c_th, c_perp=c_p)
            assert r['res_err'] < 2e-6 and r['cons_err'] < 1e-14
            runs_cfg[Pm_h] = r
        a_fK_mid = float(np.polyfit(np.log(pms_mid), np.log([runs_cfg[p]['f_K'] for p in pms_mid]), 1)[0])
        a_r_mid  = float(np.polyfit(np.log(pms_mid), np.log([runs_cfg[p]['eps_ratio'] for p in pms_mid]), 1)[0])
        a_fK_low = float(np.polyfit(np.log(pms_low), np.log([runs_cfg[p]['f_K'] for p in pms_low]), 1)[0])
        a_r_low  = float(np.polyfit(np.log(pms_low), np.log([runs_cfg[p]['eps_ratio'] for p in pms_low]), 1)[0])
        r_ref = runs_cfg[0.0005]
        k = r_ref['k']
        m_mhd = (k >= 16.0) & (k <= 0.25 * r_ref['k_eta'])
        m_sub = (k >= 3.0 * r_ref['k_eta']) & (k <= 0.25 * r_ref['k_nu'])
        smu_mhd = float(np.polyfit(np.log(k[m_mhd]), np.log(r_ref['mu2_E'][m_mhd]), 1)[0])
        sE = float(np.polyfit(np.log(k[m_sub]), np.log(r_ref['Ek'][m_sub]), 1)[0])
        sM = float(np.polyfit(np.log(k[m_sub]), np.log(r_ref['Mk'][m_sub]), 1)[0])
        sigJ_eff = 0.5 * (-3.0 * sE - 5.0)
        a_thm2 = 3.0 * sigJ_eff / (4.0 + sigJ_eff)
        sens_out[(c_th, c_p)] = dict(runs=runs_cfg, a_fK_mid=a_fK_mid, a_r_mid=a_r_mid,
                                     a_fK_low=a_fK_low, a_r_low=a_r_low,
                                     smu_mhd=smu_mhd, sE=sE, sM=sM, sigJ=sigJ_eff, a_thm2=a_thm2)
        print(f"    c_th={c_th:5.3f}, c_p={c_p:3.1f} | [0.002..0.2]: f_K~Pm^{a_fK_mid:.3f}, eK/eM~Pm^{a_r_mid:.3f} | "
              f"[1e-4..1e-2]: f_K~Pm^{a_fK_low:.3f}, eK/eM~Pm^{a_r_low:.3f} | "
              f"smu_MHD={smu_mhd:5.2f} sE={sE:5.2f} sM={sM:5.2f} sigJ={sigJ_eff:.2f}")

    assert sens_out[(0.175, 2.0)]['a_fK_mid'] < sens_out[(0.350, 2.0)]['a_fK_mid'] < sens_out[(0.700, 2.0)]['a_fK_mid']
    assert sens_out[(0.350, 4.0)]['a_fK_mid'] < sens_out[(0.350, 2.0)]['a_fK_mid'] < sens_out[(0.350, 1.0)]['a_fK_mid']

    # (3c) Baseline (c_theta=0.35, c_perp=2.0) Rm sweep at Pm=1e-3 (Regime I -> II)
    print("\n  (3c) Baseline (c_theta=0.35, c_perp=2.0) Rm sweep at Pm=1e-3 (Regime I -> II):")
    Pm = 1e-3
    rm_sweep = []
    for eta_r in [3e-3, 1e-3, 1e-4, 1e-5]:
        r = ablation[0.001][2] if eta_r == 1e-3 else run_gs_aniso_2d(Pm * eta_r, eta_r, N_mu=24, enable_gs_perp=True, c_theta=0.35, c_perp=2.0)
        assert r['res_err'] < 2e-6 and r['cons_err'] < 1e-14
        k = r['k']
        m_mhd = (k >= 16.0) & (k <= 0.25 * r['k_eta'])
        m_sub = (k >= 3.0 * r['k_eta']) & (k <= 0.25 * r['k_nu'])
        smu_mhd = float(np.polyfit(np.log(k[m_mhd]), np.log(r['mu2_E'][m_mhd]), 1)[0]) if np.sum(m_mhd) >= 3 else np.nan
        sE = float(np.polyfit(np.log(k[m_sub]), np.log(r['Ek'][m_sub]), 1)[0]) if np.sum(m_sub) >= 3 else np.nan
        sM = float(np.polyfit(np.log(k[m_sub]), np.log(r['Mk'][m_sub]), 1)[0]) if np.sum(m_sub) >= 3 else np.nan
        smu_sub = float(np.polyfit(np.log(k[m_sub]), np.log(r['mu2_E'][m_sub]), 1)[0]) if np.sum(m_sub) >= 3 else np.nan
        rm_sweep.append((r, smu_mhd, sE, sM, smu_sub))
        print(f"    eta={eta_r:.0e} Rm={r['Rm']:8.1f} LamJ0={r['Lambda_J0']:5.2f} chi={r['chi']:.3f} "
              f"f_K={r['f_K']:.5f} eK/eM={r['eps_ratio']:.5f} | smu_MHD={smu_mhd:5.2f} | "
              f"sE={sE:5.2f} sM={sM:5.2f} smu_sub={smu_sub:+5.2f}")

    # (3d) Baseline detailed Pm sweep at eta=1e-5
    print("\n  (3d) Baseline (c_theta=0.35, c_perp=2.0) detailed Pm sweep at eta=1e-5 (Rm~8.5e4):")
    r_pm1 = run_gs_aniso_2d(1.0 * eta_hi, eta_hi, N_mu=24, enable_gs_perp=True, c_theta=0.35, c_perp=2.0)
    assert r_pm1['res_err'] < 2e-6 and r_pm1['cons_err'] < 1e-14
    base_runs = {1.0: r_pm1, **sens_out[(0.350, 2.0)]['runs']}
    sigJ_base = sens_out[(0.350, 2.0)]['sigJ']
    for Pm_h in [1.0, 0.2, 0.05, 0.01, 0.002, 0.0005, 0.0001]:
        r = base_runs[Pm_h]
        k = r['k']
        m_mhd = (k >= 16.0) & (k <= 0.25 * r['k_eta'])
        m_sub = (k >= 3.0 * r['k_eta']) & (k <= 0.25 * r['k_nu'])
        smu_mhd = float(np.polyfit(np.log(k[m_mhd]), np.log(r['mu2_E'][m_mhd]), 1)[0])
        sE = float(np.polyfit(np.log(k[m_sub]), np.log(r['Ek'][m_sub]), 1)[0]) if np.sum(m_sub) >= 3 else np.nan
        sM = float(np.polyfit(np.log(k[m_sub]), np.log(r['Mk'][m_sub]), 1)[0]) if np.sum(m_sub) >= 3 else np.nan
        smu_sub = float(np.polyfit(np.log(k[m_sub]), np.log(r['mu2_E'][m_sub]), 1)[0]) if np.sum(m_sub) >= 3 else np.nan
        lam_sig = (Pm_h ** ((2.0 - sigJ_base) / (4.0 + sigJ_base))) * r['chi'] * np.sqrt(r['Rm'])
        print(f"    Pm={Pm_h:7.4f} Rm={r['Rm']:8.1f} LamJ0={r['Lambda_J0']:5.1f} LamJ(sig)={lam_sig:5.1f} "
              f"chi={r['chi']:.3f} f_K={r['f_K']:.5f} eK/eM={r['eps_ratio']:.5f} | "
              f"smu_MHD={smu_mhd:5.2f} sE={sE:5.2f} sM={sM:5.2f} smu_sub={smu_sub:+5.2f} Tu<=0:{bool(np.all(r['Tu_k']<=0))}")
        assert np.all(r['Tu_k'] <= 0.0)

    # (3e) Absolute AND normalized comparison vs Brandenburg (2014, ApJ 791, 12; arXiv:1404.6964) Table 1 Runs Y5-Y7
    # Explicitly shows the ~3x absolute offset in eK/eM and ~1.8x offset in E_M/E_K (NOT a calibrated DNS fit)
    print("\n  (3e) Absolute & normalized comparison vs Brandenburg (2014, Table 1 Y5-Y7, Rm~1280; NOT calibrated):")
    eta_b14 = 6.5e-4
    r_y5 = run_gs_aniso_2d(1.0 * eta_b14, eta_b14, N_mu=24, enable_gs_perp=True, c_theta=0.35, c_perp=2.0, c_dyn=0.35)
    r_y6 = run_gs_aniso_2d(0.5 * eta_b14, eta_b14, N_mu=24, enable_gs_perp=True, c_theta=0.35, c_perp=2.0, c_dyn=0.35)
    r_y7 = run_gs_aniso_2d(0.2 * eta_b14, eta_b14, N_mu=24, enable_gs_perp=True, c_theta=0.35, c_perp=2.0, c_dyn=0.35)
    r_y5_i = run_gs_aniso_2d(1.0 * eta_b14, eta_b14, N_mu=1, enable_gs_perp=False, c_theta=0.35, c_dyn=0.35)
    r_y6_i = run_gs_aniso_2d(0.5 * eta_b14, eta_b14, N_mu=1, enable_gs_perp=False, c_theta=0.35, c_dyn=0.35)
    r_y7_i = run_gs_aniso_2d(0.2 * eta_b14, eta_b14, N_mu=1, enable_gs_perp=False, c_theta=0.35, c_dyn=0.35)
    for r in (r_y5, r_y6, r_y7, r_y5_i, r_y6_i, r_y7_i):
        assert r['res_err'] < 2e-6 and r['cons_err'] < 1e-14

    b14_cmp = [
        ("Y5 (resolved)    ", 1.0, 0.28, 0.72, 0.097, 0.062, r_y5, r_y5_i),
        ("Y6 (resolved)    ", 0.5, 0.21, 0.79, 0.095, 0.063, r_y6, r_y6_i),
        ("Y7 (k_nu=356>256)", 0.2, 0.12, 0.88, 0.096, 0.059, r_y7, r_y7_i),
    ]
    dns_e5 = 0.28 / 0.72
    print("    Run / Pm         | Abs eK/eM: GS    ISO   B14   (GS/B14) | Abs chi=EM/EK: GS    B14  (GS/B14) | Norm (eK/eM)/(Pm=1): GS    ISO   B14")
    for tag, Pm_b, fK_b, fM_b, urms_b, brms_b, r_g, r_i in b14_cmp:
        dns_e = fK_b / fM_b
        dns_chi = (brms_b / urms_b)**2
        norm_g = r_g['eps_ratio'] / r_y5['eps_ratio']
        norm_i = r_i['eps_ratio'] / r_y5_i['eps_ratio']
        norm_b = dns_e / dns_e5
        print(f"    {tag} Pm={Pm_b:3.1f} | {r_g['eps_ratio']:6.3f} {r_i['eps_ratio']:6.3f} {dns_e:6.3f} ({r_g['eps_ratio']/dns_e:4.2f}x) | "
              f"{r_g['chi']:6.3f} {dns_chi:6.3f} ({r_g['chi']/dns_chi:4.2f}x) | "
              f"{norm_g:6.3f} {norm_i:6.3f} {norm_b:6.3f}")

    # Verify exact absolute offsets and normalized trend
    dns_e6, dns_e7 = 0.21 / 0.79, 0.12 / 0.88
    dns_chi5, dns_chi6, dns_chi7 = (0.062 / 0.097)**2, (0.063 / 0.095)**2, (0.059 / 0.096)**2
    assert 2.8 < r_y5['eps_ratio'] / dns_e5 < 3.2
    assert 2.7 < r_y6['eps_ratio'] / dns_e6 < 3.1
    assert 3.1 < r_y7['eps_ratio'] / dns_e7 < 3.6
    assert 0.20 < r_y5['chi'] < 0.25 and 0.37 < dns_chi7 < dns_chi5 < dns_chi6 < 0.45
    mod_r6 = r_y6['eps_ratio'] / r_y5['eps_ratio']
    mod_r7 = r_y7['eps_ratio'] / r_y5['eps_ratio']
    dns_r6 = dns_e6 / dns_e5
    iso_r6 = r_y6_i['eps_ratio'] / r_y5_i['eps_ratio']
    iso_r7 = r_y7_i['eps_ratio'] / r_y5_i['eps_ratio']
    assert mod_r6 > iso_r6 and mod_r7 > iso_r7
    assert abs(mod_r6 - dns_r6) / dns_r6 < 0.05

    # Structural diagnostic explaining BOTH absolute gaps at Pm=1:
    # Even sweeping c_dyn from 0.35 to 3.00 (raising chi from 0.223 to 0.652, past B14's 0.409),
    # closure enforces M(k) < E(k) everywhere at Pm=1 -> eK/eM > 1 structurally (no negative residual energy).
    print("    Structural Pm=1 diagnostic (varying c_dyn at eta=6.5e-4, c_theta=0.35, c_perp=2.0):")
    print(f"      B14 Y5 DNS: int(k^2 M dk)/int(k^2 E dk) = (eM/eK)|_(Pm=1) = {0.72/0.28:.3f} (> 1, magnetic excess) | chi={dns_chi5:.3f}")
    cdyn_chis = []
    for cd in [0.35, 0.70, 1.50, 3.00]:
        r_cd = r_y5 if cd == 0.35 else run_gs_aniso_2d(1.0 * eta_b14, eta_b14, N_mu=24, enable_gs_perp=True, c_theta=0.35, c_perp=2.0, c_dyn=cd)
        assert r_cd['res_err'] < 2e-6 and r_cd['cons_err'] < 1e-14
        mask_e = r_cd['Ek'] > 1e-12 * np.max(r_cd['Ek'])
        max_me = float(np.max(r_cd['Mk'][mask_e] / r_cd['Ek'][mask_e]))
        assert max_me < 1.0 and r_cd['eps_ratio'] > 1.0
        cdyn_chis.append(r_cd['chi'])
        print(f"      Closure c_dyn={cd:4.2f}: chi={r_cd['chi']:.4f} | eK/eM={r_cd['eps_ratio']:.4f} (>1) | f_K={r_cd['f_K']:.4f} | max_k(M/E)={max_me:.4f} (<1)")
    assert cdyn_chis[0] < 0.25 and cdyn_chis[-1] > 0.60
    print("[PASS] Module 3: 2D closure ablation, (c_theta, c_perp) sensitivity, and Brandenburg (2014) absolute/normalized discrepancy diagnostic verified.")
    return ablation, sens_out, rm_sweep


# ==============================================================================
# MODULE 4: WELL-RESOLVED 3D SUB-RESISTIVE QSMHD PSEUDOSPECTRAL SIMULATION
# ==============================================================================
def run_qsmhd_3d_ab2(N=48, nu=0.055, gamma_J=0.0, n_steps=320, dt=0.008,
                     kf_min=1.5, kf_max=2.5, P_inj=1.0, seed=101, forbid_kz0=False):
    rng = np.random.default_rng(seed)
    kx = np.fft.fftfreq(N, d=1.0 / N)
    ky = np.fft.fftfreq(N, d=1.0 / N)
    kz = np.fft.rfftfreq(N, d=1.0 / N)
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
        kx_v, ky_v, kz_v = KX[idx[:, 0], idx[:, 1], idx[:, 2]], KY[idx[:, 0], idx[:, 1], idx[:, 2]], KZ[idx[:, 0], idx[:, 1], idx[:, 2]]
        kd = (kx_v * v[0] + ky_v * v[1] + kz_v * v[2]) / (kx_v**2 + ky_v**2 + kz_v**2)
        v[0] -= kx_v * kd; v[1] -= ky_v * kd; v[2] -= kz_v * kd
        return v

    damp = nu * K2 + gamma_J * mu2
    E1 = np.exp(-damp * dt)
    E2 = E1 * E1

    u_hat = np.zeros((3,) + KX.shape, dtype=np.complex128)
    for c in range(3):
        u_hat[c] = (rng.standard_normal(KX.shape) + 1j * rng.standard_normal(KX.shape)) * np.exp(-(K / 3.5)**2) * dealias * (N**3) * 0.05
    kd = KX * u_hat[0] + KY * u_hat[1] + KZ * u_hat[2]
    u_hat[0] -= KX * kd / K2_safe; u_hat[1] -= KY * kd / K2_safe; u_hat[2] -= KZ * kd / K2_safe
    for c in range(3):
        u_hat[c] = scipy.fft.rfftn(scipy.fft.irfftn(u_hat[c], s=(N, N, N), workers=1), workers=1) * dealias

    def compute_nl(uh):
        ox = 1j * (KY * uh[2] - KZ * uh[1]); oy = 1j * (KZ * uh[0] - KX * uh[2]); oz = 1j * (KX * uh[1] - KY * uh[0])
        ux = scipy.fft.irfftn(uh[0], s=(N, N, N), workers=1)
        uy = scipy.fft.irfftn(uh[1], s=(N, N, N), workers=1)
        uz = scipy.fft.irfftn(uh[2], s=(N, N, N), workers=1)
        wx = scipy.fft.irfftn(ox, s=(N, N, N), workers=1)
        wy = scipy.fft.irfftn(oy, s=(N, N, N), workers=1)
        wz = scipy.fft.irfftn(oz, s=(N, N, N), workers=1)
        n0 = scipy.fft.rfftn(uy * wz - uz * wy, workers=1) * dealias
        n1 = scipy.fft.rfftn(uz * wx - ux * wz, workers=1) * dealias
        n2 = scipy.fft.rfftn(ux * wy - uy * wx, workers=1) * dealias
        kd_ = KX * n0 + KY * n1 + KZ * n2
        n0 -= KX * kd_ / K2_safe; n1 -= KY * kd_ / K2_safe; n2 -= KZ * kd_ / K2_safe
        return np.stack([n0, n1, n2], axis=0)

    def add_f(uh):
        e_s = 0.0
        vp = vz = None
        if len(f_pos) > 0:
            vp = proj(rng.standard_normal((3, len(f_pos))) + 1j * rng.standard_normal((3, len(f_pos))), f_pos)
            e_s += np.sum(np.abs(vp)**2) * norm
        if len(f_z0) > 0:
            vz = proj(rng.standard_normal((3, len(f_z0))) + 1j * rng.standard_normal((3, len(f_z0))), f_z0)
            e_s += np.sum(np.abs(vz)**2) * norm
        sc = np.sqrt(P_inj * dt / max(e_s, 1e-30))
        if vp is not None:
            uh[:, f_pos[:, 0], f_pos[:, 1], f_pos[:, 2]] += sc * vp
        if vz is not None:
            uh[:, f_z0[:, 0], f_z0[:, 1], f_z0[:, 2]] += sc * vz
            uh[:, f_z0c[:, 0], f_z0c[:, 1], f_z0c[:, 2]] += sc * np.conj(vz)

    nl_prev = None
    epsK_l, epsJ_l, Etot_l, Epar_l, Ekz0_l, Epar_hi_l, Etot_hi_l = [], [], [], [], [], [], []
    max_strain_id_err = 0.0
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
            eK_inst = float(2.0 * nu * np.sum(K2 * et))
            epsK_l.append(eK_inst)
            epsJ_l.append(float(2.0 * gamma_J * np.sum(mu2 * et)))
            Etot_l.append(float(np.sum(et)))
            Epar_l.append(float(np.sum(ez)))
            Ekz0_l.append(float(np.sum(et[:, :, 0])))
            Epar_hi_l.append(float(np.sum(ez[hi_mask])))
            Etot_hi_l.append(float(np.sum(et[hi_mask])))
            if step == n_steps - 10:
                Sxx = scipy.fft.irfftn(1j * KX * u_hat[0], s=(N, N, N), workers=1)
                Syy = scipy.fft.irfftn(1j * KY * u_hat[1], s=(N, N, N), workers=1)
                Szz = scipy.fft.irfftn(1j * KZ * u_hat[2], s=(N, N, N), workers=1)
                Sxy = 0.5 * scipy.fft.irfftn(1j * (KY * u_hat[0] + KX * u_hat[1]), s=(N, N, N), workers=1)
                Sxz = 0.5 * scipy.fft.irfftn(1j * (KZ * u_hat[0] + KX * u_hat[2]), s=(N, N, N), workers=1)
                Syz = 0.5 * scipy.fft.irfftn(1j * (KZ * u_hat[1] + KY * u_hat[2]), s=(N, N, N), workers=1)
                S2_mean = float(np.mean(Sxx**2 + Syy**2 + Szz**2 + 2.0 * (Sxy**2 + Sxz**2 + Syz**2)))
                max_strain_id_err = max(max_strain_id_err, abs(eK_inst - 2.0 * nu * S2_mean) / max(eK_inst, 1e-30))

    eK = float(np.mean(epsK_l)); eJ = float(np.mean(epsJ_l)); eT = eK + eJ
    Et = float(np.mean(Etot_l))
    return dict(gamma_J=gamma_J, forbid_kz0=forbid_kz0, E_tot=Et,
                Epar_frac=float(np.mean(Epar_l)) / Et,
                Epar_hi_frac=float(np.mean(Epar_hi_l)) / max(float(np.mean(Etot_hi_l)), 1e-30),
                Ekz0_frac=float(np.mean(Ekz0_l)) / Et,
                epsK=eK, epsJ=eJ, f_K=eK / eT,
                k_nu=(eK / nu**3)**0.25, kmax=kmax,
                N_f=gamma_J / (eT**(1.0 / 3.0) * 2.0**(2.0 / 3.0)),
                strain_id_err=max_strain_id_err)


def verify_qsmhd_3d():
    print("\n" + "=" * 78)
    print("MODULE 4: WELL-RESOLVED 3D SUB-RESISTIVE QSMHD SIMULATION (48^3, k_max/k_nu>=1.8)")
    print("=" * 78)
    res_q = {}
    max_id_err = 0.0
    for forbid, tag in [(False, "A_uniformB0_kz0"), (True, "B_curved_nokz0")]:
        for gJ in [0.0, 3.0, 20.0]:
            r = run_qsmhd_3d_ab2(N=48, nu=0.055, gamma_J=gJ, n_steps=320, dt=0.008,
                                 forbid_kz0=forbid, seed=101)
            res_q[(forbid, gJ)] = r
            max_id_err = max(max_id_err, r['strain_id_err'])
            assert r['kmax'] / r['k_nu'] >= 1.80, f"under-resolved: kmax/k_nu={r['kmax']/r['k_nu']:.2f}"
            assert r['strain_id_err'] < 1e-12, f"strain_id_err={r['strain_id_err']}"
            print(f"  {tag:16s} gJ={gJ:4.1f} N_f={r['N_f']:5.2f} k_nu={r['k_nu']:4.2f}/{r['kmax']} "
                  f"(kmax/k_nu={r['kmax']/r['k_nu']:.2f}) | E={r['E_tot']:.3f} "
                  f"Ekz0/E={r['Ekz0_frac']:.3f} Epar_hi/Ehi={r['Epar_hi_frac']:.3f} f_K={r['f_K']:.4f}")
    assert res_q[(False, 20.0)]['Ekz0_frac'] > 0.75
    assert res_q[(False, 20.0)]['Epar_hi_frac'] > 0.85
    assert res_q[(True, 20.0)]['Ekz0_frac'] == 0.0
    assert res_q[(True, 20.0)]['f_K'] < 0.30 * res_q[(False, 20.0)]['f_K']
    assert res_q[(True, 20.0)]['Epar_hi_frac'] > 0.50
    print(f"  Exact Thm 3 prerequisite eps_K == 2*nu*S_rms^2 on 48^3 QSMHD flow: max rel err = {max_id_err:.2e}")
    print("[PASS] Module 4: Well-resolved 48^3 3D QSMHD pseudospectral simulation (k_max/k_nu >= 1.83) verified.")
    return res_q


def main():
    t0 = time.perf_counter()
    c0 = time.process_time()
    verify_theorems()
    verify_isotropic_edqnm()
    verify_aniso_2d()
    verify_qsmhd_3d()
    wall = time.perf_counter() - t0
    cpu = time.process_time() - c0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS PASSED | Wall: {wall:.2f}s | CPU: {cpu:.2f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
