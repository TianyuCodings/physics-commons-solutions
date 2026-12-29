#!/usr/bin/env python3
"""
Verification script for PC-001216:
Strong local single-photon-level interactions in photonic synthetic dimensions.

Verifies all analytical bounds, identities, counterexamples, exact diagonalizations,
Lindblad open-system steady states, and lossless + open-system Lindblad time-dependent
Floquet-Trotter evolutions reported in SOLUTION.md and CHANGES.md.

Dependencies: Python 3 standard library, numpy, scipy only. No network calls.
Run with: python3 -W error verify.py
"""

import math
import time
import numpy as np
from scipy import integrate, linalg, optimize

C_LIGHT = 299792458.0
HBAR = 1.054571817e-34


# =============================================================================
# THEOREM 1: Electromagnetic Causality & Passivity Bounds for Bulk-chi^(3) Rings
# =============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("THEOREM 1: Causality & Passivity Bounds for Bulk-chi^(3) Frequency Rings")
    print("=" * 78)

    # 1.1 Exact continuous-phase integral across arbitrary (L_A, L_B, n_gA, n_gB, gamma_A, gamma_B)
    #     with exact net GVD compensation: beta2_A * L_A = -beta2_B * L_B = D
    rng = np.random.default_rng(121601)
    max_quad_err = 0.0
    for trial in range(12):
        L_A = rng.uniform(0.3, 1.7)
        L_B = rng.uniform(0.3, 1.7)
        L = L_A + L_B
        D = rng.uniform(-0.8, 0.8)
        b2_A = D / L_A
        b2_B = -D / L_B
        Omega = rng.uniform(0.5, 2.0)
        gamma_A = rng.uniform(-2.0, 2.0)
        gamma_B = rng.uniform(-2.0, 2.0)
        if abs(gamma_A * L_A + gamma_B * L_B) < 0.2:
            gamma_A += 1.5
        n, m, p = (2, 0, 1) if trial % 2 == 1 else (3, -1, 1)
        q = n + m - p
        Delta_2 = (n * n + m * m - p * p - q * q) // 2
        assert Delta_2 == (n - p) * (n - q)

        def integrand_re(z):
            if z < L_A:
                return gamma_A * math.cos(Omega**2 * Delta_2 * b2_A * z)
            return gamma_B * math.cos(Omega**2 * Delta_2 * (D + b2_B * (z - L_A)))

        def integrand_im(z):
            if z < L_A:
                return gamma_A * math.sin(Omega**2 * Delta_2 * b2_A * z)
            return gamma_B * math.sin(Omega**2 * Delta_2 * (D + b2_B * (z - L_A)))

        re_A, _ = integrate.quad(integrand_re, 0.0, L_A, epsabs=1e-12, epsrel=1e-12)
        re_B, _ = integrate.quad(integrand_re, L_A, L, epsabs=1e-12, epsrel=1e-12)
        im_A, _ = integrate.quad(integrand_im, 0.0, L_A, epsabs=1e-12, epsrel=1e-12)
        im_B, _ = integrate.quad(integrand_im, L_A, L, epsabs=1e-12, epsrel=1e-12)
        g_fwm = (re_A + re_B) + 1j * (im_A + im_B)
        g_spm = gamma_A * L_A + gamma_B * L_B
        I_num = g_fwm / g_spm
        Theta = 0.5 * D * Omega**2
        I_exact = np.exp(1j * Theta * Delta_2) * np.sinc(Theta * Delta_2 / np.pi)
        max_quad_err = max(max_quad_err, abs(I_num - I_exact))
    assert max_quad_err < 1e-11, f"Quadrature mismatch: {max_quad_err}"
    print(f"[1.1] Exact two-section integral verified (12 random unequal/signed rings): max err = {max_quad_err:.2e}")

    # 1.2 Yuan et al. (2020) p. B13 parameter audit & quadratic causality check
    l_ring = 1e-3            # 1 mm
    L_A_yuan = 0.5 * l_ring  # 0.5 mm
    f_fsr = 10e9             # 10 GHz
    Omega_yuan = 2.0 * np.pi * f_fsr
    v_g_yuan = l_ring * f_fsr  # 1e7 m/s
    n_g_yuan = C_LIGHT / v_g_yuan
    beta2_needed = (2.0 * np.pi) / (L_A_yuan * Omega_yuan**2)
    beta2_yuan_quoted = 1e-19
    Theta_yuan_quoted = 0.5 * beta2_yuan_quoted * L_A_yuan * Omega_yuan**2
    I_yuan_quoted = np.sinc(Theta_yuan_quoted / np.pi)
    b2_vg_Omega_at_pi = beta2_needed * v_g_yuan * Omega_yuan
    assert abs(b2_vg_Omega_at_pi - 2.0) < 1e-12

    M_yuan = 31
    Theta_max_yuan = (np.pi / (M_yuan - 1)) * (1.0 - 1.0 / n_g_yuan)
    I_two_sec_lb = np.sinc(Theta_max_yuan / np.pi)
    I_cont_pos_lb = np.cos(Theta_max_yuan)
    spm_collapse_ub = np.tan(0.5 * Theta_max_yuan)**2
    print(f"[1.2] Yuan et al. (2020) audit (l=1 mm, FSR=10 GHz, M=31, n_g={n_g_yuan:.2f}):")
    print(f"      beta2 for Theta=pi: {beta2_needed:.4e} s^2/m (vs quoted 1e-19: ratio = {beta2_needed/beta2_yuan_quoted:.2f}x)")
    print(f"      At quoted beta2=1e-19: Theta = {Theta_yuan_quoted:.5f} rad, |sinc(Theta)| = {I_yuan_quoted:.5f}")
    print(f"      At Theta=pi: |beta2|*v_g*Omega = {b2_vg_Omega_at_pi:.6f} (beta1 vanishes at -Omega/2!)")
    print(f"      Causal max (M=31, quadratic GVD): Theta_max = {Theta_max_yuan:.5f} rad")
    print(f"        Two-section bound   |I(+-1)| >= {I_two_sec_lb:.5f}")
    print(f"        Continuous gamma>=0 |I(+-1)| >= {I_cont_pos_lb:.5f}")
    print(f"        Signed gamma(z) cancel => |g_SPM|/Gamma_tot <= {spm_collapse_ub:.5f} ({100*(1-spm_collapse_ub):.2f}% SPM collapse)")
    assert abs(beta2_needed - 3.18309886e-18) / 3.18309886e-18 < 1e-6
    assert abs(I_yuan_quoted - 0.99838) < 1e-4
    assert abs(I_two_sec_lb - 0.99829) < 1e-4
    assert abs(I_cont_pos_lb - 0.99488) < 1e-4
    assert abs(spm_collapse_ub - 0.002568) < 1e-5

    # 1.3 Random continuous causal quadratic beta2(z) & gamma(z) stress test + sharp signed attainment
    M_test = 11
    n_g_test = 10.0
    D_pp_max = (2.0 * np.pi / (M_test - 1)) * (1.0 - 1.0 / n_g_test)
    N_grid = 200
    dz = 1.0 / N_grid
    for _ in range(50):
        W = 0.5 * (M_test - 1)
        b1_raw = rng.uniform(1.0 / n_g_test + 0.05, 2.0, size=N_grid)
        b1_0 = b1_raw * (2.0 * np.pi / np.mean(b1_raw))
        b2_lim = (b1_0 - 2.0 * np.pi / n_g_test) / W
        b2 = rng.uniform(-1.0, 1.0, size=N_grid) * b2_lim
        for _it in range(20):
            b2 -= np.mean(b2)
            b2 = np.clip(b2, -b2_lim, b2_lim)
        b2 -= np.mean(b2)
        D_z = np.cumsum(b2) * dz
        D_pp = np.max(D_z) - np.min(D_z)
        assert D_pp <= D_pp_max + 1e-9
        gam_pos = rng.uniform(0.0, 2.0, size=N_grid)
        I_pos = abs(np.sum(gam_pos * np.exp(1j * D_z))) / np.sum(gam_pos)
        assert I_pos >= np.cos(0.5 * D_pp) - 1e-12
        assert I_pos >= np.cos(0.5 * D_pp_max) - 1e-9
        gam_sgn = rng.uniform(-2.0, 2.0, size=N_grid)
        g_fwm_abs = abs(np.sum(gam_sgn * np.exp(1j * D_z))) * dz
        g_spm_abs = abs(np.sum(gam_sgn)) * dz
        G_tot = np.sum(np.abs(gam_sgn)) * dz
        rhs = (np.cos(0.25 * D_pp)**2) * g_spm_abs - (np.sin(0.25 * D_pp)**2) * G_tot
        assert g_fwm_abs >= rhs - 1e-12
    Phi_test = D_pp_max
    w_minus = 1.0
    w_plus = w_minus * np.cos(0.5 * Phi_test)
    g_fwm_opt = w_plus - 0.5 * w_minus * np.exp(0.5j * Phi_test) - 0.5 * w_minus * np.exp(-0.5j * Phi_test)
    ratio_opt = abs(w_plus - w_minus) / (w_plus + w_minus)
    assert abs(g_fwm_opt) < 1e-14
    assert abs(ratio_opt - np.tan(0.25 * Phi_test)**2) < 1e-14
    print(f"[1.3] Continuous causal quadratic GVD & signed-chi^(3) bounds verified (50 random profiles + exact sharp attainment)")

    # 1.3b Non-quadratic passive dispersion WITH single-sign local GVD (arbitrary beta_3, beta_4, ..., arbitrary N_sec):
    #      If incremental excess delay du_m(z) is monotone in m at each z, then
    #      sum_{m=1}^{M-2} Delta_Phi_m <= (1/2) sum_m int |dPhi_m| = (1/2) int |du_{M-2} - du_0| <= 2*pi*(1 - 1/n_g).
    #      Hence avg_m(Delta_Phi_m) <= (2*pi/(M-2))*(1 - 1/n_g), forcing
    #      max_{1<=m<=M-2} |I_{m-1,m+1;mm}| >= cos((pi/(M-2))*(1 - 1/n_g)) for all M >= 4 and gamma(z) >= 0.
    B_yuan = 2.0 * np.pi * (1.0 - 1.0 / n_g_yuan)
    nq_mono_summary = []
    for M_nm in [4, 8, 31]:
        N_sec = 40
        max_avg_dPhi = 0.0
        min_max_I = 1.0
        bound_avg = B_yuan / (M_nm - 2)
        lb_I = math.cos(0.5 * bound_avg)
        for _ in range(50):
            # Parameterize entire cone of frequency-monotone excess delay measures summing to B_yuan per mode
            A = rng.exponential(size=M_nm - 1)
            D_end = rng.exponential()
            tot = float(np.sum(A) + D_end)
            A *= B_yuan / tot
            D_end *= B_yuan / tot
            D = np.zeros(M_nm - 1)
            D[:-1] = A[1:]
            D[-1] = D_end
            n_half = N_sec // 2
            u_mat = np.zeros((N_sec, M_nm - 1))
            for j in range(M_nm - 1):
                w_a = rng.dirichlet(np.ones(n_half)) * A[j]
                for k in range(n_half):
                    u_mat[k, j:] += w_a[k]
                w_d = rng.dirichlet(np.ones(n_half)) * D[j]
                for k in range(n_half):
                    u_mat[n_half + k, :j + 1] += w_d[k]
            u_mat = u_mat[rng.permutation(N_sec)]
            assert np.allclose(np.sum(u_mat, axis=0), B_yuan)
            delta_z = np.vstack([np.zeros(M_nm - 1), np.cumsum(u_mat, axis=0)])
            Phi_z = np.diff(delta_z, axis=1)
            dPhi = np.max(Phi_z, axis=0) - np.min(Phi_z, axis=0)
            avg_dPhi = float(np.mean(dPhi))
            assert avg_dPhi <= bound_avg + 1e-12
            max_avg_dPhi = max(max_avg_dPhi, avg_dPhi)
            gam = rng.exponential(size=N_sec)
            gam /= np.sum(gam)
            Is = [abs(np.sum(gam * np.exp(1j * Phi_z[:-1, m]))) for m in range(M_nm - 2)]
            max_I = max(Is)
            assert max_I >= lb_I - 1e-12
            min_max_I = min(min_max_I, max_I)
        # Sharp attainment of avg(Delta_Phi_m) == B/(M-2) via 2-section linear ramp
        u_sharp = np.zeros((2, M_nm - 1))
        u_sharp[0, :] = np.linspace(0.0, B_yuan, M_nm - 1)
        u_sharp[1, :] = B_yuan - u_sharp[0, :]
        Phi_sh = np.diff(np.vstack([np.zeros(M_nm - 1), np.cumsum(u_sharp, axis=0)]), axis=1)
        dPhi_sh = np.max(Phi_sh, axis=0) - np.min(Phi_sh, axis=0)
        assert abs(float(np.mean(dPhi_sh)) - bound_avg) < 1e-12
        nq_mono_summary.append((M_nm, max_avg_dPhi, bound_avg, min_max_I, lb_I))
    print("[1.3b] Non-quadratic passive dispersion with single-sign local GVD (50 random 40-sec profiles each, n_g=29.98):")
    for M_nm, obs_avg, bnd_avg, obs_I, lb_I in nq_mono_summary:
        print(f"       M={M_nm:2d}: max avg(Delta_Phi_m)={obs_avg:.5f} <= {bnd_avg:.5f} (sharp); min max_m |I_m|={obs_I:.5f} >= {lb_I:.5f}")

    # 1.3c Arbitrary (including frequency-non-monotonic) passive dispersion when n_g < 2:
    #      Eq. (1.11) forces Delta_Phi_m <= 2*pi*(1 - 1/n_g) < pi => |I_{m-1,m+1;mm}| >= cos(pi*(1 - 1/n_g)) > 0.
    M_low = 12
    n_g_low = 1.5  # silica-like refractive/group index (< 2)
    B_low = 2.0 * np.pi * (1.0 - 1.0 / n_g_low)  # 2*pi/3 < pi
    lb_I_low = math.cos(0.5 * B_low)              # 0.5
    min_I_low = 1.0
    max_Phi_bar_low = 0.0
    for _ in range(40):
        # 3 arbitrary non-monotonic causal sections
        z_pts = sorted(rng.uniform(0.1, 0.9, size=3))
        ds_list = [np.zeros(M_low - 1)]
        prev = np.zeros(M_low - 1)
        for z_prev, z_cur in zip([0.0] + z_pts, z_pts):
            lo = prev + (z_cur - z_prev) * (2.0 * np.pi / n_g_low)
            hi = 2.0 * np.pi - (1.0 - z_cur) * (2.0 * np.pi / n_g_low)
            cur = rng.uniform(lo, hi)
            ds_list.append(cur)
            prev = cur
        ds_list.append(np.full(M_low - 1, 2.0 * np.pi))
        all_Phi = np.diff(np.vstack(ds_list), axis=1)
        dPhi_m = np.max(all_Phi, axis=0) - np.min(all_Phi, axis=0)
        bar_Phi = np.mean(all_Phi, axis=1)
        dPhi_bar = float(np.max(bar_Phi) - np.min(bar_Phi))
        assert np.all(dPhi_m <= B_low + 1e-12)
        assert dPhi_bar <= B_low / (M_low - 2) + 1e-12
        max_Phi_bar_low = max(max_Phi_bar_low, dPhi_bar)
        gam = rng.exponential(size=len(ds_list) - 1)
        gam /= np.sum(gam)
        for m in range(M_low - 2):
            Im = abs(np.sum(gam * np.exp(1j * all_Phi[:-1, m])))
            assert Im >= lb_I_low - 1e-12
            min_I_low = min(min_I_low, Im)
    print(f"[1.3c] Arbitrary non-monotonic passive dispersion at n_g={n_g_low} (<2, M={M_low}): "
          f"min |I_m|={min_I_low:.5f} >= cos(pi*(1-1/n_g))={lb_I_low:.5f}; "
          f"max Delta_bar_Phi={max_Phi_bar_low:.4f} <= {B_low/(M_low-2):.4f}")

    # 1.3d Explicit 3-section frequency-non-monotonic counterexample (M=4, n_g=29.98, uniform gamma):
    #      Shows restriction is NECESSARY when N_sec >= 3, n_g > 2, and local GVD flips sign across modes!
    #      Lumped excess phase steps in sections 1, 2, 3 (plus common vacuum/transit delay (2*pi/n_g)*(z/L),
    #      which cancels identically from all phase differences Phi_{nmpq}):
    #        delta_0 = (0, 0.632, 1.933)*pi,  delta_1 = (0.632, 1.933, 1.933)*pi,  delta_2 = (0, 0, 0.632)*pi
    d0_ce = np.array([0.0, 0.632, 1.933]) * np.pi
    d1_ce = np.array([0.632, 1.933, 1.933]) * np.pi
    d2_ce = np.array([0.0, 0.0, 0.632]) * np.pi
    deltas_ce = np.vstack([d0_ce, d1_ce, d2_ce])
    # Verify causal monotonicity & budget 0 <= delta_m(sec1) <= delta_m(sec2) <= delta_m(sec3) <= B_yuan
    for m_idx in range(3):
        assert np.all(np.diff(deltas_ce[m_idx]) >= -1e-15)
        assert deltas_ce[m_idx, 0] >= 0.0 and deltas_ce[m_idx, -1] <= B_yuan + 1e-12
    Phi_02_11 = d1_ce - d0_ce
    Phi_13_22 = d2_ce - d1_ce
    Phi_03_12 = d2_ce - d0_ce
    I_02_11 = abs(np.mean(np.exp(1j * Phi_02_11)))
    I_13_22 = abs(np.mean(np.exp(1j * Phi_13_22)))
    I_03_12 = abs(np.mean(np.exp(1j * Phi_03_12)))
    # Check Eq. (1.11) and Eq. (1.12) both hold despite |I| ~ 0.035!
    dPhi1_ce = float(np.max(np.concatenate([[0.0], Phi_02_11])) - np.min(np.concatenate([[0.0], Phi_02_11])))
    dPhi2_ce = float(np.max(np.concatenate([[0.0], Phi_13_22])) - np.min(np.concatenate([[0.0], Phi_13_22])))
    bar_Phi_ce = np.concatenate([[0.0], 0.5 * (Phi_02_11 + Phi_13_22)])
    dPhi_bar_ce = float(np.max(bar_Phi_ce) - np.min(bar_Phi_ce))
    assert dPhi1_ce <= B_yuan + 1e-12 and dPhi2_ce <= B_yuan + 1e-12
    assert dPhi_bar_ce <= 0.5 * B_yuan + 1e-12
    assert abs(I_02_11 - 0.035017) < 1e-5 and abs(I_13_22 - 0.035017) < 1e-5 and abs(I_03_12 - 0.035017) < 1e-5
    # Verify exact cancellation in the n_g -> infinity limit (B = 2*pi, x = 2*pi/3)
    d0_inf = np.array([0.0, 2.0 / 3.0, 2.0]) * np.pi
    d1_inf = np.array([2.0 / 3.0, 2.0, 2.0]) * np.pi
    d2_inf = np.array([0.0, 0.0, 2.0 / 3.0]) * np.pi
    I_inf = [abs(np.mean(np.exp(1j * (a - b)))) for a, b in [(d1_inf, d0_inf), (d2_inf, d1_inf), (d2_inf, d0_inf)]]
    assert max(I_inf) < 1e-14
    print(f"[1.3d] 3-section frequency-non-monotonic counterexample (M=4, n_g={n_g_yuan:.2f}, uniform gamma):")
    print(f"       Causal monotonicity satisfied (budget B={B_yuan/np.pi:.4f}*pi); Delta_bar_Phi={dPhi_bar_ce/np.pi:.4f}*pi <= {0.5*B_yuan/np.pi:.4f}*pi")
    print(f"       All 3 nonlocal FWM overlaps suppressed: |I_02;11|={I_02_11:.6f}, |I_13;22|={I_13_22:.6f}, |I_03;12|={I_03_12:.6f}")
    print(f"       (As n_g -> inf with step 2*pi/3, all 3 vanish identically: max |I| = {max(I_inf):.2e})")

    # 1.4 Two-section non-causal lumped phase-shifter obstruction: max(|I_02;11|, |I_13;22|, |I_03;12|) >= sqrt(1 - 3*w1*w2) >= 1/2
    min_max_I = 1.0
    for _ in range(5000):
        th = rng.uniform(0.0, 2.0 * np.pi, size=4)
        w1 = rng.uniform(0.0, 1.0)
        w2 = 1.0 - w1
        d1 = th[0] + th[2] - 2.0 * th[1]
        d2 = th[1] + th[3] - 2.0 * th[2]
        d3 = th[0] + th[3] - th[1] - th[2]
        assert abs((d1 + d2) - d3) < 1e-14
        I1 = abs(w1 + w2 * np.exp(1j * d1))
        I2 = abs(w1 + w2 * np.exp(1j * d2))
        I3 = abs(w1 + w2 * np.exp(1j * d3))
        lb = math.sqrt(max(0.0, 1.0 - 3.0 * w1 * w2))
        m_val = max(I1, I2, I3)
        assert m_val >= lb - 1e-12
        min_max_I = min(min_max_I, m_val)
    I_eq = [abs(0.5 + 0.5 * np.exp(1j * d)) for d in [2 * np.pi / 3, 2 * np.pi / 3, 4 * np.pi / 3]]
    assert max(abs(x - 0.5) for x in I_eq) < 1e-14
    print(f"[1.4] 2-section lumped phase-shifter obstruction verified (5000 trials, min={min_max_I:.5f} >= 0.5, exact 0.5 attained)")

    # 1.5 Lossy anomalous dispersion Kramers-Kronig UHP bound
    Lambda_max = 0.01
    eta = 0.5
    tau_boxcar_min, _ = integrate.quad(
        lambda w: (Lambda_max / (2.0 * np.pi)) * (w * w - eta * eta) / (w * w + eta * eta)**2,
        -eta, eta, epsabs=1e-13, epsrel=1e-13
    )
    kk_bound = -Lambda_max / (2.0 * np.pi * eta)
    assert abs(tau_boxcar_min - kk_bound) < 1e-13
    w_grid = np.linspace(-20.0, 20.0, 4001)
    dw = w_grid[1] - w_grid[0]
    kernel = (1.0 / (2.0 * np.pi)) * (w_grid**2 - eta**2) / (w_grid**2 + eta**2)**2
    for _ in range(100):
        Lam = rng.uniform(0.0, Lambda_max, size=w_grid.size)
        tau_ex = np.sum(Lam * kernel) * dw
        assert tau_ex >= kk_bound - 1e-6
    print(f"[1.5] Lossy Kramers-Kronig UHP bound verified: exact boxcar min = {tau_boxcar_min:.6e} == -Lambda_max/(2*pi*eta) = {kk_bound:.6e}")

    # 1.6 Exact M=31 two-photon blockade collapse (Yuan et al. 2020 parameters: g=10J, gamma=0.2J, input |-4,+4>)
    M = 31
    J = 1.0
    g_val = 10.0 * J
    gamma = 0.2 * J
    basis = [(i, j) for i in range(M) for j in range(i, M)]
    dim = len(basis)
    assert dim == 496
    idx_map = {st: idx for idx, st in enumerate(basis)}
    same_indices = np.array([idx for idx, (i, j) in enumerate(basis) if i == j])

    H_kin = np.zeros((dim, dim), dtype=complex)
    for idx, (i, j) in enumerate(basis):
        for pos, other in ((i, j), (j, i)) if i != j else ((i, j),):
            mult_init = math.sqrt(2.0) if i == j else 1.0
            for nxt in (pos - 1, pos + 1):
                if 0 <= nxt < M:
                    a, b = (nxt, other) if nxt <= other else (other, nxt)
                    mult_fin = math.sqrt(2.0) if a == b else 1.0
                    amp = mult_init * mult_fin if (i == j or a == b) else 1.0
                    H_kin[idx_map[(a, b)], idx] += -J * amp

    def build_H_chi3_exact(Theta_val, ideal_H3=False):
        H = H_kin.copy()
        if ideal_H3:
            for idx, (i, j) in enumerate(basis):
                H[idx, idx] += -g_val if i == j else -2.0 * g_val
            return H
        by_sum = {}
        for idx, (i, j) in enumerate(basis):
            by_sum.setdefault(i + j, []).append((idx, i, j))
        for S, group in by_sum.items():
            for idx1, i, j in group:
                c1 = math.sqrt(2.0) if i == j else 2.0
                for idx2, p, q in group:
                    c2 = math.sqrt(2.0) if p == q else 2.0
                    Delta_2 = (p * p + q * q - i * i - j * j) // 2
                    ov = np.exp(1j * Theta_val * Delta_2) * np.sinc(Theta_val * Delta_2 / np.pi)
                    H[idx2, idx1] += -0.5 * g_val * ov * c1 * c2
        assert np.max(np.abs(H - H.conj().T)) < 1e-13
        return H

    H_free = H_kin.copy()
    H_ideal = build_H_chi3_exact(0.0, ideal_H3=True)
    H_causal = build_H_chi3_exact(Theta_max_yuan, ideal_H3=False)
    assert np.max(np.abs(np.diag(H_causal) - np.diag(H_ideal))) < 1e-12

    idx_in = idx_map[(11, 19)]
    src = np.zeros(dim, dtype=complex)
    src[idx_in] = 1.0
    E_res = -2.0 * g_val
    psi_out_ideal = (1j * gamma) * linalg.solve(E_res * np.eye(dim) - (H_ideal - 1j * gamma * np.eye(dim)), src)
    psi_out_causal = (1j * gamma) * linalg.solve(E_res * np.eye(dim) - (H_causal - 1j * gamma * np.eye(dim)), src)
    T_ideal = float(np.sum(np.abs(psi_out_ideal)**2))
    P_same_io_ideal = float(np.sum(np.abs(psi_out_ideal[same_indices])**2))
    T_causal = float(np.sum(np.abs(psi_out_causal)**2))

    psi_out_ideal_2g = (2j * gamma) * linalg.solve(E_res * np.eye(dim) - (H_ideal - 2j * gamma * np.eye(dim)), src)
    psi_out_causal_2g = (2j * gamma) * linalg.solve(E_res * np.eye(dim) - (H_causal - 2j * gamma * np.eye(dim)), src)
    T_ideal_2g = float(np.sum(np.abs(psi_out_ideal_2g)**2))
    P_same_io_ideal_2g = float(np.sum(np.abs(psi_out_ideal_2g[same_indices])**2))
    T_causal_2g = float(np.sum(np.abs(psi_out_causal_2g)**2))

    evals_f, evecs_f = linalg.eigh(H_free)
    evals_i, evecs_i = linalg.eigh(H_ideal)
    evals_c, evecs_c = linalg.eigh(H_causal)
    c_f = evecs_f[idx_in, :].conj()
    c_i = evecs_i[idx_in, :].conj()
    c_c = evecs_c[idx_in, :].conj()

    ts = np.linspace(0.0, 40.0 / J, 401)
    p_same_f, p_same_i, p_same_c = [], [], []
    fid_t5 = None
    for t in ts:
        pf = evecs_f @ (np.exp(-1j * evals_f * t) * c_f)
        pi = evecs_i @ (np.exp(-1j * evals_i * t) * c_i)
        pc = evecs_c @ (np.exp(-1j * evals_c * t) * c_c)
        p_same_f.append(float(np.sum(np.abs(pf[same_indices])**2)))
        p_same_i.append(float(np.sum(np.abs(pi[same_indices])**2)))
        p_same_c.append(float(np.sum(np.abs(pc[same_indices])**2)))
        if abs(t - 5.0 / J) < 1e-9:
            fid_t5 = float(abs(np.vdot(pi, pc))**2)

    avg_ps_f = float(np.mean(p_same_f))
    avg_ps_i = float(np.mean(p_same_i))
    avg_ps_c = float(np.mean(p_same_c))
    print(f"[1.6] M=31 exact 2-photon blockade collapse (g=10J, gamma=0.2J, input |-4,+4>, dim=496):")
    print(f"      Input-output (linewidth gamma=0.2J):   Ideal T={T_ideal:.5f}, P_same/T={P_same_io_ideal/T_ideal:.5f}; "
          f"Causal T={T_causal:.5f} ({T_ideal/T_causal:.1f}x drop)")
    print(f"      Input-output (linewidth 2*gamma=0.4J): Ideal T={T_ideal_2g:.5f}, P_same/T={P_same_io_ideal_2g/T_ideal_2g:.5f}; "
          f"Causal T={T_causal_2g:.5f} ({T_ideal_2g/T_causal_2g:.1f}x drop)")
    print(f"      Unitary quench t in [0, 40/J]: avg P_same: Free={avg_ps_f:.5f}, Ideal H_3={avg_ps_i:.5f}, "
          f"Causal max GVD={avg_ps_c:.5f} ({avg_ps_c/avg_ps_i:.2f}x ideal, > Free!)")
    print(f"      Two-photon state fidelity |<psi_ideal(t)|psi_causal(t)>|^2 at t=5/J=1/gamma: {fid_t5:.5f}")
    assert avg_ps_c > avg_ps_f > 20.0 * avg_ps_i
    assert fid_t5 < 0.01
    assert T_ideal_2g / T_causal_2g > 40.0
    print()


# =============================================================================
# THEOREM 2: Two-Copy SU(2) Charge-Gap Bound & Focusing/Defocusing Dichotomy
# =============================================================================
def _build_fock_basis(M, N):
    states = []
    def rec(mode, rem, cur):
        if mode == M - 1:
            states.append(tuple(cur + [rem]))
            return
        for k in range(rem + 1):
            rec(mode + 1, rem - k, cur + [k])
    rec(0, N, [])
    return states


def _bh_ground_state(H_kin_1p, U, N):
    M = H_kin_1p.shape[0]
    if N == 0:
        return 0.0, np.array([1.0 + 0j]), [(0,) * M]
    states = _build_fock_basis(M, N)
    dim = len(states)
    idx_map = {st: i for i, st in enumerate(states)}
    H = np.zeros((dim, dim), dtype=complex)
    for col, st in enumerate(states):
        e_diag = 0.0
        for m in range(M):
            nm = st[m]
            e_diag += np.real(H_kin_1p[m, m]) * nm + 0.5 * U * nm * (nm - 1)
        H[col, col] = e_diag
        for j in range(M):
            if st[j] == 0:
                continue
            for i in range(M):
                if i == j or abs(H_kin_1p[i, j]) < 1e-15:
                    continue
                nxt = list(st)
                nxt[j] -= 1
                nxt[i] += 1
                row = idx_map[tuple(nxt)]
                H[row, col] += H_kin_1p[i, j] * math.sqrt(st[j] * (st[i] + 1))
    evals, evecs = linalg.eigh(H)
    return float(evals[0]), evecs[:, 0], states


def _compute_1rdm_and_vars(psi, states, M):
    idx_map = {st: idx for idx, st in enumerate(states)}
    probs = np.abs(psi)**2
    n_mean = np.zeros(M)
    n2_mean = np.zeros(M)
    for idx, st in enumerate(states):
        p = probs[idx]
        for m in range(M):
            n_mean[m] += p * st[m]
            n2_mean[m] += p * (st[m] ** 2)
    n_var = n2_mean - n_mean**2
    rho = np.zeros((M, M), dtype=complex)
    for m in range(M):
        rho[m, m] = n_mean[m]
    for idx, st in enumerate(states):
        amp_c = psi[idx]
        for j in range(M):
            if st[j] == 0:
                continue
            for i in range(M):
                if i == j:
                    continue
                nxt = list(st)
                nxt[j] -= 1
                nxt[i] += 1
                row = idx_map[tuple(nxt)]
                rho[i, j] += np.conj(psi[row]) * amp_c * math.sqrt(st[j] * (st[i] + 1))
    return rho, n_mean, n_var


def verify_theorem_2():
    print("=" * 78)
    print("THEOREM 2: Two-Copy SU(2) Charge-Gap Bound & Focusing/Defocusing Dichotomy")
    print("=" * 78)

    rng = np.random.default_rng(121602)
    n_checked = 0
    max_ratio_refined = 0.0
    max_ratio_U = 0.0
    max_sx_gap = -1e9

    # 2.1 Focusing regime (U_SPM < 0, U_XPM = 2*U_SPM => U_eff = -U_SPM > 0): universal negative compressibility
    configs = [(3, 2), (3, 3), (4, 2), (4, 3), (4, 4)]
    for (M, N) in configs:
        for trial in range(24):
            U = rng.uniform(0.2, 8.0)
            if trial == 0:
                H1 = np.zeros((M, M), dtype=complex)
                if M == 4:
                    phi = 0.5 * np.pi
                    edges = [(0, 1, 1.0), (1, 2, np.exp(1j * phi)), (2, 3, 1.0), (3, 0, 1.0)]
                else:
                    phi = 2.0 * np.pi / 3.0
                    edges = [(0, 1, 1.0), (1, 2, np.exp(1j * phi)), (2, 0, 1.0)]
                for u, v, phase in edges:
                    H1[u, v] = -phase
                    H1[v, u] = -np.conj(phase)
            else:
                A = rng.normal(size=(M, M)) + 1j * rng.normal(size=(M, M))
                H1 = 0.5 * (A + A.conj().T) * rng.uniform(0.1, 3.0)

            E_m, _, _ = _bh_ground_state(H1, U, N - 1)
            E_0, psi_0, st_0 = _bh_ground_state(H1, U, N)
            E_p, _, _ = _bh_ground_state(H1, U, N + 1)
            Delta_c_BH = E_p + E_m - 2.0 * E_0

            rho, n_mean, n_var = _compute_1rdm_and_vars(psi_0, st_0, M)
            tr_rho2 = float(np.real(np.trace(rho @ rho)))
            rhs_refined = U * (float(np.sum(n_mean**2 - n_var)) + N) / (tr_rho2 + N)

            assert Delta_c_BH <= rhs_refined + 1e-9
            assert rhs_refined <= U + 1e-9
            Delta_c_SX = Delta_c_BH - 2.0 * U
            assert Delta_c_SX <= -U + 1e-9
            max_ratio_refined = max(max_ratio_refined, Delta_c_BH / max(rhs_refined, 1e-12))
            max_ratio_U = max(max_ratio_U, Delta_c_BH / U)
            max_sx_gap = max(max_sx_gap, Delta_c_SX / U)
            n_checked += 1

    # Exact equality limits: Mott (J=0) & Superfluid (J -> inf)
    E_m0, _, _ = _bh_ground_state(np.zeros((3, 3)), 2.0, 2)
    E_00, _, _ = _bh_ground_state(np.zeros((3, 3)), 2.0, 3)
    E_p0, _, _ = _bh_ground_state(np.zeros((3, 3)), 2.0, 4)
    assert abs((E_p0 + E_m0 - 2.0 * E_00) - 2.0) < 1e-12

    H_sf = -1e4 * (np.ones((4, 4)) - np.eye(4))
    E_ms, _, _ = _bh_ground_state(H_sf, 1.0, 2)
    E_0s, psi_0s, st_0s = _bh_ground_state(H_sf, 1.0, 3)
    E_ps, _, _ = _bh_ground_state(H_sf, 1.0, 4)
    rho_s, nm_s, nv_s = _compute_1rdm_and_vars(psi_0s, st_0s, 4)
    rhs_s = 1.0 * (float(np.sum(nm_s**2 - nv_s)) + 3) / (float(np.real(np.trace(rho_s @ rho_s))) + 3)
    dc_sf = E_ps + E_ms - 2.0 * E_0s
    assert abs(dc_sf - 0.25) < 1e-4 and abs(rhs_s - 0.25) < 1e-4
    print(f"[2.1] Universal SU(2) charge-gap bound verified on {n_checked} complex/flux lattices (U_SPM < 0):")
    print(f"      max(Delta_c^BH / RHS_refined) = {max_ratio_refined:.6f} <= 1, max(Delta_c^BH / U) = {max_ratio_U:.6f} <= 1")
    print(f"      max(Delta_c^SX / U_eff) = {max_sx_gap:.6f} <= -1.0 (strictly concave for U_SPM < 0!)")
    print(f"      Exact equality limits: Mott (J=0) Delta_c/U = 1.000000; Superfluid (M=4) Delta_c/U = {dc_sf:.6f} (1/M = 0.250000)")

    # 2.1b Defocusing regime (U_SPM > 0, U_XPM = 2*U_SPM => U_eff = -U_SPM < 0):
    #      Positive J=0 charge gap Delta_c^SX(N)|_{J=0} = +U_SPM > 0, but ground state is maximally bunched on 1 site!
    U_spm_pos = 2.0
    M_pos = 4
    H_zero = np.zeros((M_pos, M_pos), dtype=complex)
    for N_pos in [1, 2, 3]:
        Em_p, _, _ = _bh_ground_state(H_zero, -U_spm_pos, N_pos - 1)
        E0_p, psi_p, st_p = _bh_ground_state(H_zero, -U_spm_pos, N_pos)
        Ep_p, _, _ = _bh_ground_state(H_zero, -U_spm_pos, N_pos + 1)
        # Add global +(U_XPM/2)*N*(N-1) = +U_spm_pos*N*(N-1)
        Esx_m = Em_p + U_spm_pos * (N_pos - 1) * (N_pos - 2)
        Esx_0 = E0_p + U_spm_pos * N_pos * (N_pos - 1)
        Esx_p = Ep_p + U_spm_pos * (N_pos + 1) * N_pos
        dc_pos_j0 = Esx_p + Esx_m - 2.0 * Esx_0
        assert abs(dc_pos_j0 - U_spm_pos) < 1e-12
        # Verify ground state is maximally bunched (pair count sum_m n_m(n_m-1) == N*(N-1))
        pair_cnt = sum(abs(psi_p[i])**2 * sum(nm * (nm - 1) for nm in st) for i, st in enumerate(st_p))
        assert abs(pair_cnt - N_pos * (N_pos - 1)) < 1e-12
    # Also check finite J = 0.2*U_spm_pos on M=4 chain (N=4): still positive charge gap AND strongly bunched!
    H_chain4 = np.zeros((4, 4), dtype=complex)
    for m in range(3):
        H_chain4[m, m + 1] = H_chain4[m + 1, m] = -0.2 * U_spm_pos
    Em_f, _, _ = _bh_ground_state(H_chain4, -U_spm_pos, 3)
    E0_f, psi_f, st_f = _bh_ground_state(H_chain4, -U_spm_pos, 4)
    Ep_f, _, _ = _bh_ground_state(H_chain4, -U_spm_pos, 5)
    dc_pos_finJ = (Ep_f + U_spm_pos * 20) + (Em_f + U_spm_pos * 6) - 2.0 * (E0_f + U_spm_pos * 12)
    pair_finJ = sum(abs(psi_f[i])**2 * sum(nm * (nm - 1) for nm in st) for i, st in enumerate(st_f))
    assert dc_pos_finJ > 0.0 and pair_finJ > 10.0  # out of max 12 (vs 0 for uniform Mott!)
    print(f"[2.1b] Defocusing Kerr (U_SPM > 0, eta = 2, U_eff = -U_SPM < 0) dichotomy verified:")
    print(f"       J=0 charge gap Delta_c^SX(N)/U_SPM = +1.000000 > 0 (stable), ground state 100% single-site bunched")
    print(f"       Finite J=0.2*U_SPM (M=4, N=4): Delta_c^SX/U_SPM = +{dc_pos_finJ/U_spm_pos:.4f} > 0, "
          f"<sum n_m(n_m-1)> = {pair_finJ:.3f} / 12.0 (bunched, vs 0 for Mott)")

    # 2.2 Open-system Lindblad comparison (M=2, U=10*kappa)
    def build_2mode_ops(n_cut):
        d = n_cut + 1
        a1 = np.diag(np.sqrt(np.arange(1, d, dtype=float)), 1)
        I1 = np.eye(d)
        return np.kron(a1, I1), np.kron(I1, a1)

    def solve_lindblad_ss(H, jump_ops):
        d = H.shape[0]
        I = np.eye(d, dtype=complex)
        L = -1j * (np.kron(H, I) - np.kron(I, H.T))
        for Jop in jump_ops:
            JdJ = Jop.conj().T @ Jop
            L += np.kron(Jop, Jop.conj()) - 0.5 * np.kron(JdJ, I) - 0.5 * np.kron(I, JdJ.T)
        L_mod = L.copy()
        L_mod[-1, :] = I.reshape(d * d)
        rhs = np.zeros(d * d, dtype=complex)
        rhs[-1] = 1.0
        rho = linalg.solve(L_mod, rhs).reshape((d, d))
        rho = 0.5 * (rho + rho.conj().T)
        rho /= np.trace(rho)
        assert linalg.norm(L @ rho.reshape(d * d)) < 1e-10
        return rho

    n_cut_c = 3
    a, b = build_2mode_ops(n_cut_c)
    na, nb = a.conj().T @ a, b.conj().T @ b
    kappa_c, U_c, J_c, Od = 1.0, 10.0, 0.5, 0.05
    H_drive = Od * (a + a.conj().T + b + b.conj().T)
    H_hop2 = -J_c * (a.conj().T @ b + b.conj().T @ a)
    H_BH_c = H_hop2 + 0.5 * U_c * (na @ (na - np.eye(16)) + nb @ (nb - np.eye(16))) + H_drive
    H_SX_c = H_hop2 - 0.5 * U_c * (na @ (na - np.eye(16)) + nb @ (nb - np.eye(16))) - 2.0 * U_c * (na @ nb) + H_drive
    jumps_c = [math.sqrt(kappa_c) * a, math.sqrt(kappa_c) * b]
    rho_BH_c = solve_lindblad_ss(H_BH_c, jumps_c)
    rho_SX_c = solve_lindblad_ss(H_SX_c, jumps_c)

    def g2_stats(rho):
        n1 = float(np.real(np.trace(rho @ na)))
        n2 = float(np.real(np.trace(rho @ nb)))
        g2_on = float(np.real(np.trace(rho @ (a.conj().T @ a.conj().T @ a @ a)))) / (n1 * n1)
        g2_cr = float(np.real(np.trace(rho @ (na @ nb)))) / (n1 * n2)
        return g2_on, g2_cr, g2_cr / g2_on

    g2_on_BH, g2_cr_BH, rat_BH = g2_stats(rho_BH_c)
    g2_on_SX, g2_cr_SX, rat_SX = g2_stats(rho_SX_c)
    print(f"[2.2a] Coherent-drive Lindblad (M=2, U=10k, J=0.5k, Omega_d=0.05k, focusing U_SPM=-U):")
    print(f"       True H_BH: g2_onsite = {g2_on_BH:.5f}, g2_cross = {g2_cr_BH:.5f}, ratio = {rat_BH:.2f}")
    print(f"       Yuan H_SX: g2_onsite = {g2_on_SX:.5f}, g2_cross = {g2_cr_SX:.5f}, ratio = {rat_SX:.4f} (inverted blockade!)")
    assert rat_BH > 50.0 and rat_SX < 0.25

    n_cut_m = 4
    a_m, b_m = build_2mode_ops(n_cut_m)
    d_m = (n_cut_m + 1)**2
    na_m, nb_m = a_m.conj().T @ a_m, b_m.conj().T @ b_m
    Ntot_m = na_m + nb_m
    U_m, J_m, kappa_m, R_p, mu_m = 10.0, 0.2, 0.05, 1.0, 5.0
    H_hop_m = -J_m * (a_m.conj().T @ b_m + b_m.conj().T @ a_m)
    H_BH_m = H_hop_m + 0.5 * U_m * (na_m @ (na_m - np.eye(d_m)) + nb_m @ (nb_m - np.eye(d_m)))
    H_SX_m = H_hop_m - 0.5 * U_m * (na_m @ (na_m - np.eye(d_m)) + nb_m @ (nb_m - np.eye(d_m))) - 2.0 * U_m * (na_m @ nb_m)

    def chemical_potential_ss(H_mat):
        evals, evecs = linalg.eigh(H_mat)
        ad_e = evecs.conj().T @ a_m.conj().T @ evecs
        bd_e = evecs.conj().T @ b_m.conj().T @ evecs
        a_e = evecs.conj().T @ a_m @ evecs
        b_e = evecs.conj().T @ b_m @ evecs
        W = np.zeros((d_m, d_m), dtype=float)
        for init in range(d_m):
            for fin in range(d_m):
                if init == fin:
                    continue
                dE = evals[fin] - evals[init]
                rate_loss = kappa_m * (abs(a_e[fin, init])**2 + abs(b_e[fin, init])**2)
                rate_pump = (R_p if dE < mu_m else 0.0) * (abs(ad_e[fin, init])**2 + abs(bd_e[fin, init])**2)
                W[fin, init] = rate_loss + rate_pump
        for col in range(d_m):
            W[col, col] = -np.sum(W[:, col])
        W_mod = W.copy()
        W_mod[-1, :] = 1.0
        rhs = np.zeros(d_m)
        rhs[-1] = 1.0
        p_eig = np.maximum(linalg.solve(W_mod, rhs), 0.0)
        p_eig /= np.sum(p_eig)
        N_diag = np.round(np.diag(Ntot_m)).astype(int)
        fock_probs = np.real(np.diag(evecs @ np.diag(p_eig) @ evecs.conj().T))
        P_N = np.zeros(2 * n_cut_m + 1)
        for idx, nval in enumerate(N_diag):
            P_N[nval] += fock_probs[idx]
        return P_N, float(np.sum(np.arange(len(P_N)) * P_N))

    PN_BH, Nmean_BH = chemical_potential_ss(H_BH_m)
    PN_SX, Nmean_SX = chemical_potential_ss(H_SX_m)
    print(f"[2.2b] Grand-canonical chemical-potential bath (M=2, U=10, J=0.2, k=0.05, R_p=1, mu=5.0, N_max=8):")
    print(f"       True H_BH: P(N=2) = {PN_BH[2]:.4f}, <N> = {Nmean_BH:.3f}, P(N>=7) = {np.sum(PN_BH[7:]):.4f} (Mott stabilized!)")
    print(f"       Yuan H_SX: P(N=2) = {PN_SX[2]:.4f}, <N> = {Nmean_SX:.3f}, P(N>=7) = {np.sum(PN_SX[7:]):.4f} (runaway collapse!)")
    assert PN_BH[2] > 0.90 and np.sum(PN_BH[7:]) < 1e-4
    assert PN_SX[2] < 1e-4 and np.sum(PN_SX[7:]) > 0.99
    print()


# =============================================================================
# THEOREM 3: Unified Sylvester-Inertia, Emitter-Count, Spectral & Welch Bounds
# =============================================================================
def verify_theorem_3():
    print("=" * 78)
    print("THEOREM 3: Static Dispersive Emitter-Coupled Synthetic Frequency Bounds")
    print("=" * 78)

    def exact_2tla_2mode_K(w_modes, w_q, g_mat):
        H1 = np.diag([w_modes[0], w_modes[1], w_q[0], w_q[1]])
        for j in range(2):
            for m in range(2):
                H1[m, 2 + j] = g_mat[j, m]
                H1[2 + j, m] = g_mat[j, m]
        e1, v1 = linalg.eigh(H1)
        E1 = [e1[np.argmax(np.abs(v1[m, :]))] for m in range(2)]
        H2 = np.diag([
            2 * w_modes[0], 2 * w_modes[1], w_modes[0] + w_modes[1],
            w_modes[0] + w_q[0], w_modes[1] + w_q[0],
            w_modes[0] + w_q[1], w_modes[1] + w_q[1],
            w_q[0] + w_q[1]
        ])
        def link(a, b, val):
            H2[a, b] += val
            H2[b, a] += val
        link(0, 3, math.sqrt(2.0) * g_mat[0, 0]); link(0, 5, math.sqrt(2.0) * g_mat[1, 0])
        link(1, 4, math.sqrt(2.0) * g_mat[0, 1]); link(1, 6, math.sqrt(2.0) * g_mat[1, 1])
        link(2, 4, g_mat[0, 0]); link(2, 3, g_mat[0, 1])
        link(2, 6, g_mat[1, 0]); link(2, 5, g_mat[1, 1])
        link(3, 7, g_mat[1, 0]); link(4, 7, g_mat[1, 1])
        link(5, 7, g_mat[0, 0]); link(6, 7, g_mat[0, 1])
        e2, v2 = linalg.eigh(H2)
        E2 = [e2[np.argmax(np.abs(v2[k, :]))] for k in range(3)]
        return np.array([E2[0] - 2.0 * E1[0], E2[1] - 2.0 * E1[1], E2[2] - E1[0] - E1[1]])

    w_m = np.array([0.0, 1.37])
    w_q = np.array([-2.15, 3.41])
    g0 = np.array([[0.9, 1.1], [1.2, 0.7]])
    K_pred = np.zeros(3)
    for j in range(2):
        D0, D1 = w_m[0] - w_q[j], w_m[1] - w_q[j]
        K_pred[0] += -2.0 * g0[j, 0]**4 / D0**3
        K_pred[1] += -2.0 * g0[j, 1]**4 / D1**3
        K_pred[2] += -2.0 * g0[j, 0]**2 * g0[j, 1]**2 * (D0 + D1) / (D0**2 * D1**2)

    errs_eps = []
    for eps in [1e-1, 3e-2, 1e-2]:
        K_ed = exact_2tla_2mode_K(w_m, w_q, eps * g0) / (eps**4)
        rel = float(np.max(np.abs(K_ed - K_pred) / np.abs(K_pred)))
        errs_eps.append((eps, rel))
    assert errs_eps[-1][1] < 1e-3 and errs_eps[1][1] < 0.15 * errs_eps[0][1]
    print(f"[3.1] 2-TLA + 2-mode ED linked-cluster additivity verified (O(eps^2) convergence): "
          + ", ".join(f"eps={e:.0e}->rel={r:.2e}" for e, r in errs_eps))

    def exact_3lvl_K(w_modes, w_q_val, alpha_val, gs_vec):
        M_l = len(w_modes)
        H1 = np.diag(list(w_modes) + [w_q_val])
        H1[:M_l, M_l] = gs_vec; H1[M_l, :M_l] = gs_vec
        e1, v1 = linalg.eigh(H1)
        E1 = [e1[np.argmax(np.abs(v1[m, :]))] for m in range(M_l)]
        g_states = [(m, n) for m in range(M_l) for n in range(m, M_l)]
        n_g = len(g_states)
        dim2 = n_g + M_l + 1
        H2 = np.zeros((dim2, dim2))
        for idx, (m, n) in enumerate(g_states):
            H2[idx, idx] = w_modes[m] + w_modes[n]
            if m == n:
                H2[idx, n_g + m] = H2[n_g + m, idx] = math.sqrt(2.0) * gs_vec[m]
            else:
                H2[idx, n_g + n] = H2[n_g + n, idx] = gs_vec[m]
                H2[idx, n_g + m] = H2[n_g + m, idx] = gs_vec[n]
        for m in range(M_l):
            H2[n_g + m, n_g + m] = w_q_val + w_modes[m]
            H2[n_g + m, n_g + M_l] = H2[n_g + M_l, n_g + m] = math.sqrt(2.0) * gs_vec[m]
        H2[n_g + M_l, n_g + M_l] = 2.0 * w_q_val + alpha_val
        e2, v2 = linalg.eigh(H2)
        K_mat = np.zeros((M_l, M_l))
        for idx, (m, n) in enumerate(g_states):
            val = e2[np.argmax(np.abs(v2[idx, :]))] - E1[m] - E1[n]
            K_mat[m, n] = K_mat[n, m] = val
        return K_mat

    w_4 = np.array([0.0, 0.73, 1.61, 2.58])
    wq_4, alpha_4, eps4 = -1.73, -0.35, 1.0e-2
    gs_4 = eps4 * np.array([1.0, 1.2, 0.85, 1.1])
    K_3_ed = exact_3lvl_K(w_4, wq_4, alpha_4, gs_4)
    K_3_an = np.zeros((4, 4))
    for m in range(4):
        Dm = w_4[m] - wq_4
        K_3_an[m, m] = 2.0 * gs_4[m]**4 * alpha_4 / (Dm**3 * (2.0 * Dm - alpha_4))
        for n in range(m + 1, 4):
            Dn = w_4[n] - wq_4
            val = 2.0 * gs_4[m]**2 * gs_4[n]**2 * alpha_4 * (Dm + Dn) / (Dm**2 * Dn**2 * (Dm + Dn - alpha_4))
            K_3_an[m, n] = K_3_an[n, m] = val
    rel_3lvl = float(np.max(np.abs(K_3_ed - K_3_an) / np.abs(K_3_an)))
    assert rel_3lvl < 1.5e-3
    print(f"[3.2] 3-level finite-alpha 4-mode ED vs exact formula: max rel err = {rel_3lvl:.2e}")

    rng = np.random.default_rng(121603)
    for _ in range(500):
        A = rng.normal(size=(6, 6))
        H = 0.5 * (A + A.T)
        assert linalg.norm(2.0 * H - np.diag(np.diag(H)), 2) >= linalg.norm(H, 2) - 1e-12

    M_b = 8
    for N_q in [1, 2, 3, 5, 7]:
        for _ in range(30):
            W = rng.normal(size=(N_q, M_b))
            alphas = rng.choice([-1.0, 1.0], size=N_q) * rng.uniform(0.5, 2.0, size=N_q)
            G_epr = W.T @ np.diag(alphas) @ W
            ev_epr = linalg.eigvalsh(G_epr)
            assert np.sum(ev_epr > 1e-11) <= N_q and np.sum(ev_epr < -1e-11) <= N_q
            K_epr = -2.0 * G_epr + np.diag(np.diag(G_epr))

            G_tla = np.zeros((M_b, M_b))
            for j in range(N_q):
                g_j = rng.uniform(0.1, 1.5, size=M_b)
                D_j = rng.choice([-1.0, 1.0], size=M_b) * rng.uniform(0.5, 3.0, size=M_b)
                u, v = g_j**2 / (D_j**2), g_j**2 / D_j
                G_j = np.outer(u, v) + np.outer(v, u)
                ev_j = linalg.eigvalsh(G_j)
                assert np.sum(ev_j > 1e-11) <= 1 and np.sum(ev_j < -1e-11) <= 1
                G_tla += G_j
            ev_tla = linalg.eigvalsh(G_tla)
            assert np.sum(ev_tla > 1e-11) <= N_q and np.sum(ev_tla < -1e-11) <= N_q
            K_tla = -2.0 * G_tla + np.diag(np.diag(G_tla))

            for c_val in [0.0, 0.5, -0.5]:
                if c_val < 0.0 and N_q > M_b - 2:
                    continue
                K_tgt = np.eye(M_b) + c_val * np.ones((M_b, M_b))
                lb_op = 1.0 + 0.5 * c_val
                assert linalg.norm(K_epr - K_tgt, 2) >= lb_op - 1e-11
                assert linalg.norm(K_tla - K_tgt, 2) >= lb_op - 1e-11

            W_pos = np.abs(W) + 0.05
            G_pos = W_pos.T @ W_pos
            K_pos = -2.0 * G_pos + np.diag(np.diag(G_pos))
            diag_abs = np.abs(np.diag(K_pos))
            R_mat = np.abs(K_pos) / np.sqrt(np.outer(diag_abs, diag_abs))
            np.fill_diagonal(R_mat, 0.0)
            assert np.sum(R_mat) / M_b >= 2.0 * (M_b / N_q - 1.0) - 1e-10

    M_w, N_w = 6, 2
    W_sat = np.zeros((N_w, M_w))
    W_sat[0, :3] = 1.0; W_sat[1, 3:] = 1.0
    G_sat = W_sat.T @ W_sat
    K_sat = -2.0 * G_sat + np.diag(np.diag(G_sat))
    frob2 = float(np.sum((K_sat + np.eye(M_w))**2))
    assert abs(frob2 - 4.0 * M_w * (M_w / N_w - 1.0)) < 1e-12
    print(f"[3.3] Sylvester inertia n_pm(G)<=N_q, Weyl disordered-diagonal bound, Welch Frobenius (sharp={frob2:.1f}), & L1 bounds verified")

    M_str = 40
    alpha_s = -1.0
    xs_sym = np.arange(1, M_str + 1) / (M_str + 1.0)
    Ds = -0.5 * abs(alpha_s) * xs_sym
    K_str = np.zeros((M_str, M_str))
    for m in range(M_str):
        K_str[m, m] = 2.0 * alpha_s / (Ds[m]**3 * (2.0 * Ds[m] - alpha_s))
        for n in range(m + 1, M_str):
            val = 2.0 * alpha_s * (Ds[m] + Ds[n]) / (Ds[m]**2 * Ds[n]**2 * (Ds[m] + Ds[n] - alpha_s))
            K_str[m, n] = K_str[n, m] = val
    assert np.all(K_str > 0.0)
    d_str = np.diag(K_str)
    R_str = K_str / np.sqrt(np.outer(d_str, d_str))
    np.fill_diagonal(R_str, 0.0)
    duality_err = max(abs(R_str[m, n] * R_str[M_str - 1 - m, M_str - 1 - n] - 4.0)
                      for m in range(M_str) for n in range(m + 1, M_str))
    assert duality_err < 1e-12
    R_bar_str = float(np.sum(R_str) / M_str)
    min_nn_str = min(R_str[m, m + 1] for m in range(M_str - 1))
    us_edge = np.arange(1, M_str + 1) * 1e-4
    xs_edge = 1.0 - us_edge
    R_edge_sum = sum(((xs_edge[m] + xs_edge[n]) / math.sqrt(xs_edge[m] * xs_edge[n])) *
                     math.sqrt((1.0 - xs_edge[m]) * (1.0 - xs_edge[n])) / (1.0 - 0.5 * (xs_edge[m] + xs_edge[n]))
                     for m in range(M_str) for n in range(M_str) if m != n)
    R_bar_edge = R_edge_sum / M_str
    asymptotic_const = 8.0 - 2.0 * np.pi
    print(f"[3.4] Straddling regime (M={M_str}): all K_mn > 0; exact duality max|R(x,y)R(1-x,1-y)-4| = {duality_err:.2e};")
    print(f"      Symmetric comb R_bar/(M-1) = {R_bar_str/(M_str-1):.4f} >= 2.0; min R_(m,m+1) = {min_nn_str:.4f} >= 4*sqrt(2)/3 = {4*math.sqrt(2)/3:.4f};")
    print(f"      Worst-case edge-bunched comb R_bar/(M-1) = {R_bar_edge/(M_str-1):.4f} (asymptotic 8-2pi = {asymptotic_const:.4f})")
    assert R_bar_str >= 2.0 * (M_str - 1) - 1e-12
    assert min_nn_str >= 4.0 * math.sqrt(2.0) / 3.0 - 1e-12
    assert abs(R_bar_edge / (M_str - 1) - asymptotic_const) < 0.05

    for _ in range(200):
        g_c, k0_c, gq_c, eps_c = rng.uniform(0.5, 10.0), rng.uniform(0.01, 2.0), rng.uniform(0.01, 2.0), rng.uniform(0.02, 0.4)
        C_val = 4.0 * g_c**2 / (k0_c * gq_c)
        assert (2.0 * g_c * eps_c**3) / (k0_c + eps_c**2 * gq_c) <= 0.5 * math.sqrt(C_val) * eps_c**2 + 1e-12
    g_eq, gq_eq, eps_eq = 5.0, 1.0, 0.2
    k0_eq = (eps_eq**2) * gq_eq
    assert abs((2.0 * g_eq * eps_eq**3) / (k0_eq + eps_eq**2 * gq_eq) - 0.5 * math.sqrt(4.0 * g_eq**2 / (k0_eq * gq_eq)) * eps_eq**2) < 1e-12

    # 3.5 Published platform quantitative benchmarks (verbatim parameters from opened papers)
    L_eng, fsr_eng, lam_eng, gamma_eng, beta2_eng, Lam_e = 64.0, 3.12e6, 1550.12e-9, 1e-3, -20e-27, 0.05
    t_R_eng = 1.0 / fsr_eng
    w0_eng = 2.0 * np.pi * C_LIGHT / lam_eng
    g0_eng = HBAR * w0_eng * gamma_eng * L_eng / (t_R_eng**2)
    kappa_eng = Lam_e / t_R_eng
    Theta_eng = 0.5 * abs(beta2_eng) * (0.5 * L_eng) * (2.0 * np.pi * fsr_eng)**2

    fsr_xie, M_xie, T1_xie, g_max_xie = 7.33e6, 33, 29.1e-6, 7.4e6
    kappa0_xie_hz = 1.0 / (2.0 * np.pi * T1_xie)
    F_xie = fsr_xie / kappa0_xie_hz
    alpha_rep = -200e6
    Delta_0 = 3.0 * g_max_xie
    D_xie = Delta_0 + np.arange(M_xie) * fsr_xie
    K_self_xie = 2.0 * (g_max_xie**4) * alpha_rep / (D_xie**3 * (2.0 * D_xie - alpha_rep))
    disorder_xie = abs(K_self_xie[0] / K_self_xie[-1])
    K_edge_over_k0 = abs(K_self_xie[-1]) / kappa0_xie_hz

    fsr_lee = 155.52e6
    F_lee_xie = fsr_lee / kappa0_xie_hz

    # (d) Chakram et al. (2021) [arXiv:2010.16382] seamless 3D flute multimode cavity:
    fsr_chakram = 200e6  # paper: 200-250 MHz across 9 modes
    T1_chakram = 2.0e-3  # paper: single-photon lifetimes of 2 ms across 9 modes
    kappa0_chakram_hz = 1.0 / (2.0 * np.pi * T1_chakram)
    F_chakram = fsr_chakram / kappa0_chakram_hz

    print(f"[3.5] Verbatim platform benchmarks:")
    print(f"      Englebert et al. (2023): g0/2pi = {g0_eng/(2*np.pi):.3e} Hz, kappa/2pi = {kappa_eng/(2*np.pi)/1e3:.2f} kHz, "
          f"g0/kappa = {g0_eng/kappa_eng:.2e}, Theta = {Theta_eng:.2e} rad")
    print(f"      Xie et al. (2026): FSR = {fsr_xie/1e6:.2f} MHz, M = {M_xie}, kappa0/2pi = {kappa0_xie_hz/1e3:.2f} kHz, F = {F_xie:.1f}")
    print(f"        Static dispersive transmon (alpha/2pi=-200 MHz, D0=3g_max): |K_00|/2pi = {abs(K_self_xie[0])/1e6:.2f} MHz, "
          f"|K_32,32|/2pi = {abs(K_self_xie[-1])/1e3:.3f} kHz ({disorder_xie:.0f}x disorder, |K_32,32|/kappa0 = {K_edge_over_k0:.4f}, R_bar >= {2*(M_xie-1)})")
    print(f"      Lee et al. (2020) FSR (155.52 MHz) + Xie et al. T1 (29.1 us): F = {F_lee_xie:.1f}")
    print(f"      Chakram et al. (2021) seamless 3D flute cavity (FSR=200 MHz, T1_c=2.0 ms): "
          f"kappa0/2pi = {kappa0_chakram_hz:.2f} Hz, F = {F_chakram:.1f}")
    assert abs(F_xie - 1340.2) < 1.0
    assert disorder_xie > 4.5e3 and K_edge_over_k0 < 0.02
    assert abs(F_chakram - 2513274.1) < 1.0
    print()


# =============================================================================
# THEOREM 4: Constructive Escape Route — Exact Complex-Analytic Telescoping
#            Cancellation + Open-System Lindblad Verification (Mode & Emitter Loss)
# =============================================================================
def _run_open_floquet_t4(
    M=4, pad=4, r=0.30, eps=0.20, is_tla=True, alpha=-20.0,
    tau_r_cyc=8.0, tau_hold_cyc=24.0, n_ramp=40,
    kappa0=0.0, gamma_q=0.0, gamma_phi=0.0, J_over_U=0.25,
    fsr_hz=None, T1_c=None
):
    """
    Exact lossless unitary + exact open-system Lindblad evolution of the 2-photon
    Floquet-Trotter protocol with mode loss kappa0 (all M modes), emitter relaxation
    gamma_q (|e>->|g>, and |f>->|e> at 2*gamma_q for 3-level transmon), and emitter
    pure dephasing gamma_phi (L_phi = sqrt(gamma_phi) n_q).
    All rates in units of Omega = 1.
    """
    g2_states = [(m, n) for m in range(M) for n in range(m, M)]
    n_g2 = len(g2_states)
    g2_map = {st: i for i, st in enumerate(g2_states)}
    d2 = n_g2 + M + (0 if is_tla else 1)

    g_max = eps * r
    slots = np.arange(-pad, M + pad)
    M_tot = len(slots)
    tau_r = tau_r_cyc * 2.0 * np.pi
    tau_hold = tau_hold_cyc * 2.0 * np.pi
    tau = 2.0 * tau_r + tau_hold
    T_F = M_tot * tau
    eta_4 = (tau_hold + 2.0 * tau_r * (35.0 / 128.0)) / tau
    eta_2 = (tau_hold + 2.0 * tau_r * (3.0 / 8.0)) / tau
    U_est = eta_4 * (2.0 * g_max**4 / M_tot) * np.pi**3 * math.cos(np.pi * r) / (math.sin(np.pi * r)**3)
    kappa_P_est = eta_2 * gamma_q * (g_max**2 / M_tot) * (np.pi**2 / (math.sin(np.pi * r)**2))
    J_hop = J_over_U * U_est

    Hc2 = np.zeros((d2, d2), dtype=complex)
    H_modes2 = np.zeros((d2, d2), dtype=complex)
    Nph2 = np.zeros(d2, dtype=float)
    Nq2 = np.zeros(d2, dtype=float)
    for idx, (m, n) in enumerate(g2_states):
        H_modes2[idx, idx] = (m + n)
        Nph2[idx] = 2.0
        if m == n:
            Hc2[idx, n_g2 + m] = Hc2[n_g2 + m, idx] = math.sqrt(2.0)
        else:
            Hc2[idx, n_g2 + n] = Hc2[n_g2 + n, idx] = 1.0
            Hc2[idx, n_g2 + m] = Hc2[n_g2 + m, idx] = 1.0
    for m in range(M):
        H_modes2[n_g2 + m, n_g2 + m] = m
        Nph2[n_g2 + m] = 1.0
        Nq2[n_g2 + m] = 1.0
    if not is_tla:
        Nq2[n_g2 + M] = 2.0
        for m in range(M):
            Hc2[n_g2 + m, n_g2 + M] = Hc2[n_g2 + M, n_g2 + m] = math.sqrt(2.0)

    H_loss_diag = -0.5j * (kappa0 * Nph2 + gamma_q * Nq2)

    Hhop2 = np.zeros((d2, d2), dtype=complex)
    for i, (m, n) in enumerate(g2_states):
        for m_from in range(M):
            for m_to in (m_from - 1, m_from + 1):
                if 0 <= m_to < M:
                    occ = [0] * M; occ[m] += 1; occ[n] += 1
                    if occ[m_from] == 0:
                        continue
                    amp = math.sqrt(occ[m_from]); occ[m_from] -= 1
                    occ[m_to] += 1; amp *= math.sqrt(occ[m_to])
                    modes = [im for im, c in enumerate(occ) for _ in range(c)]
                    Hhop2[g2_map[(modes[0], modes[1])], i] += -J_hop * amp
    for m in range(M - 1):
        Hhop2[n_g2 + m, n_g2 + m + 1] = Hhop2[n_g2 + m + 1, n_g2 + m] = -J_hop

    H1_c = np.zeros((M + 1, M + 1), dtype=complex)
    H1_c[:M, M] = 1.0; H1_c[M, :M] = 1.0
    dt_r = tau_r / n_ramp
    ws = [0.5 * (1.0 - math.cos(math.pi * (k + 0.5) * dt_r / tau_r)) for k in range(n_ramp)]
    U_rot2 = np.diag(np.exp(1j * np.real(np.diag(H_modes2)) * tau))
    U_rot1 = np.diag(np.exp(1j * np.arange(M + 1, dtype=float) * tau))
    U_rot1[M, M] = 1.0

    U_sw = np.eye(d2, dtype=complex)
    U1_sw = np.eye(M, dtype=complex)
    K_sw = np.eye(d2, dtype=complex)
    max_leak = 0.0

    if gamma_phi > 0.0:
        nq_mat = np.diag(Nq2)
        I2 = np.eye(d2, dtype=complex)
        D_phi = gamma_phi * (np.kron(nq_mat, nq_mat) - 0.5 * np.kron(nq_mat @ nq_mat, I2) - 0.5 * np.kron(I2, nq_mat @ nq_mat))
        slot_ops_phi = []

    for s in slots:
        wq = s + r
        H0 = H_modes2.copy()
        for m in range(M):
            H0[n_g2 + m, n_g2 + m] += wq
        if not is_tla:
            H0[n_g2 + M, n_g2 + M] += 2.0 * wq + alpha
        H0_nh = H0 + np.diag(H_loss_diag)

        U_up = np.eye(d2, dtype=complex)
        K_up = np.eye(d2, dtype=complex)
        Kks = []
        for w in ws:
            U_up = linalg.expm(-1j * (H0 + g_max * w * Hc2) * dt_r) @ U_up
            Kk = linalg.expm(-1j * (H0_nh + g_max * w * Hc2) * dt_r)
            K_up = Kk @ K_up
            if gamma_phi > 0.0:
                Kks.append(Kk)
        H_hold = H0 + g_max * Hc2
        H_hold_nh = H0_nh + g_max * Hc2
        U_hold = linalg.expm(-1j * H_hold * tau_hold)
        K_hold = linalg.expm(-1j * H_hold_nh * tau_hold)
        U_slot = U_rot2 @ (U_up.T @ U_hold @ U_up)
        K_slot = U_rot2 @ (K_up.T @ K_hold @ K_up)
        leak = 1.0 - float(np.min(linalg.svd(U_slot[:n_g2, :n_g2], compute_uv=False)))**2
        max_leak = max(max_leak, leak)
        U_sw = U_slot @ U_sw
        K_sw = K_slot @ K_sw

        if gamma_phi > 0.0:
            L_hold2 = -1j * (np.kron(H_hold_nh, I2) - np.kron(I2, H_hold_nh.conj())) + D_phi
            E_hold2 = linalg.expm(L_hold2 * tau_hold)
            slot_ops_phi.append((Kks, E_hold2))

        H1_0 = np.diag([m for m in range(M)] + [wq]).astype(complex)
        U1_up = np.eye(M + 1, dtype=complex)
        for w in ws:
            U1_up = linalg.expm(-1j * (H1_0 + g_max * w * H1_c) * dt_r) @ U1_up
        U1_hold = linalg.expm(-1j * (H1_0 + g_max * H1_c) * tau_hold)
        U1_sw = (U_rot1 @ (U1_up.T @ U1_hold @ U1_up))[:M, :M] @ U1_sw

    H1_eff = (1j / T_F) * linalg.logm(U1_sw)
    slope_ex, _ = np.polyfit(np.arange(M, dtype=float), np.real(np.diag(H1_eff)), 1)
    U_tilt2 = np.diag(np.exp(1j * slope_ex * T_F * np.real(np.diag(H_modes2))))
    U_hop_half2 = linalg.expm(-1j * Hhop2 * (0.5 * T_F))

    U_F = U_hop_half2 @ U_tilt2 @ U_sw @ U_hop_half2
    K_F = U_hop_half2 @ U_tilt2 @ K_sw @ U_hop_half2
    H_F = (1j / T_F) * linalg.logm(U_F[:n_g2, :n_g2])

    d_self = np.array([np.real(H_F[i, i]) for i, st in enumerate(g2_states) if st[0] == st[1]])
    d_cross = np.array([np.real(H_F[i, i]) for i, st in enumerate(g2_states) if st[0] < st[1]])
    shift2 = float(np.mean(d_cross))
    U_meas = float(np.mean(d_self) - shift2)
    max_xk_rel = float(np.max(np.abs(d_cross - shift2)) / U_meas)

    H_hop_g2 = Hhop2[:n_g2, :n_g2]
    H_BH_id = H_hop_g2.copy()
    for i, (m, n) in enumerate(g2_states):
        H_BH_id[i, i] += shift2 + (U_meas if m == n else 0.0)
    op_err = float(linalg.norm(H_F - H_BH_id, 2) / U_meas)

    n_cycles = max(1, int(round((np.pi / (2.0 * J_hop)) / T_F)))
    t_proto = n_cycles * T_F
    U_many_BH = linalg.expm(-1j * H_BH_id * t_proto)
    U_many_free = linalg.expm(-1j * H_hop_g2 * t_proto)
    same_idx = [i for i, st in enumerate(g2_states) if st[0] == st[1]]
    idx12 = g2_map[(1, 2)]; idx01 = g2_map[(0, 1)]; idx11 = g2_map[(1, 1)]

    if gamma_phi == 0.0:
        K_many = np.linalg.matrix_power(K_F, n_cycles)
        v1 = K_F[:, idx12]
        p2_tot_1 = float(np.sum(np.abs(v1)**2))
        p2_g_1 = float(np.sum(np.abs(v1[:n_g2])**2))
        res_states = {}
        for name, idx_i in [("01", idx01), ("12", idx12), ("11", idx11)]:
            vt = K_many[:, idx_i]
            p2_surv = float(np.sum(np.abs(vt[:n_g2])**2))
            psi_bh = U_many_BH[:, idx_i]
            f_u = float(abs(np.vdot(psi_bh, vt[:n_g2]))**2)
            f_c = f_u / p2_surv if p2_surv > 1e-12 else 0.0
            ps_u = float(np.sum(np.abs(vt[same_idx])**2))
            ps_c = ps_u / p2_surv if p2_surv > 1e-12 else 0.0
            res_states[name] = (p2_surv, f_u, f_c, ps_u, ps_c)
    else:
        diff_sq = (Nq2[:, None] - Nq2[None, :])**2
        deph_half = np.exp(-0.5 * gamma_phi * (0.5 * dt_r) * diff_sq)

        def apply_cycle_phi(rho):
            rho = U_hop_half2 @ rho @ U_hop_half2.conj().T
            for Kks, E_hold2 in slot_ops_phi:
                for Kk in Kks:
                    rho = deph_half * rho
                    rho = Kk @ rho @ Kk.conj().T
                    rho = deph_half * rho
                rho = (E_hold2 @ rho.reshape(d2 * d2)).reshape((d2, d2))
                for Kk in reversed(Kks):
                    rho = deph_half * rho
                    rho = Kk @ rho @ Kk.conj().T
                    rho = deph_half * rho
                rho = U_rot2 @ rho @ U_rot2.conj().T
            rho = U_tilt2 @ rho @ U_tilt2.conj().T
            rho = U_hop_half2 @ rho @ U_hop_half2.conj().T
            return rho

        res_states = {}
        for name, idx_i in [("01", idx01), ("12", idx12), ("11", idx11)]:
            rho = np.zeros((d2, d2), dtype=complex)
            rho[idx_i, idx_i] = 1.0
            for cyc in range(n_cycles):
                rho = apply_cycle_phi(rho)
                if cyc == 0 and name == "12":
                    p2_tot_1 = float(np.real(np.trace(rho)))
                    p2_g_1 = float(np.real(np.trace(rho[:n_g2, :n_g2])))
            p2_surv = float(np.real(np.trace(rho[:n_g2, :n_g2])))
            psi_bh = U_many_BH[:, idx_i]
            f_u = float(np.real(psi_bh.conj() @ rho[:n_g2, :n_g2] @ psi_bh))
            f_c = f_u / p2_surv if p2_surv > 1e-12 else 0.0
            ps_u = float(np.sum(np.real(np.diag(rho))[same_idx]))
            ps_c = ps_u / p2_surv if p2_surv > 1e-12 else 0.0
            res_states[name] = (p2_surv, f_u, f_c, ps_u, ps_c)

    k_tot_meas = -math.log(max(p2_tot_1, 1e-300)) / (2.0 * T_F)
    k_g_meas = -math.log(max(p2_g_1, 1e-300)) / (2.0 * T_F)
    ps_free = float(np.sum(np.abs(U_many_free[:, idx12][same_idx])**2))
    ps_bh = float(np.sum(np.abs(U_many_BH[:, idx12][same_idx])**2))
    t_proto_s = t_proto / (2.0 * np.pi * fsr_hz) if fsr_hz else None

    return {
        "M_tot": M_tot, "n_cycles": n_cycles, "t_proto": t_proto, "t_proto_s": t_proto_s,
        "t_over_T1c": (t_proto_s / T1_c) if (t_proto_s is not None and T1_c) else None,
        "U_est": U_est, "U_meas": U_meas, "max_leak": max_leak,
        "max_xk_rel": max_xk_rel, "op_err": op_err,
        "k_est": kappa0 + kappa_P_est, "k_tot_meas": k_tot_meas, "k_g_meas": k_g_meas,
        "U_over_k_tot": U_meas / k_tot_meas if k_tot_meas > 0 else float("inf"),
        "U_over_k_g": U_meas / k_g_meas if k_g_meas > 0 else float("inf"),
        "res": res_states, "ps_free": ps_free, "ps_bh": ps_bh,
    }


def _verify_full_20x20_lindblad_equivalence():
    """Verify autonomous N_exc=2 Lindblad block matches full {0,1,2}-excitation 20x20 master equation to < 1e-13."""
    M = 4
    g2_states = [(m, n) for m in range(M) for n in range(m, M)]
    n_g2 = len(g2_states)
    d2 = n_g2 + M
    off1 = d2
    off0 = off1 + M + 1
    d_full = off0 + 1  # 20

    a_ops = []
    for m in range(M):
        a = np.zeros((d_full, d_full), dtype=complex)
        for idx, (i, j) in enumerate(g2_states):
            if i == m and j == m:
                a[off1 + m, idx] = math.sqrt(2.0)
            elif i == m:
                a[off1 + j, idx] = 1.0
            elif j == m:
                a[off1 + i, idx] = 1.0
        a[off1 + M, n_g2 + m] = 1.0
        a[off0, off1 + m] = 1.0
        a_ops.append(a)
    bq = np.zeros((d_full, d_full), dtype=complex)
    for m in range(M):
        bq[off1 + m, n_g2 + m] = 1.0
    bq[off0, off1 + M] = 1.0
    nq = bq.conj().T @ bq

    Hc = sum(a.conj().T @ bq + bq.conj().T @ a for a in a_ops)
    H_modes = sum(m * (a.conj().T @ a) for m, a in enumerate(a_ops))
    wq = 1.30
    H0 = H_modes.copy()
    for m in range(M):
        H0[n_g2 + m, n_g2 + m] += wq
    H0[off1 + M, off1 + M] += wq
    H_full = H0 + 0.06 * Hc

    kappa0, gamma_q, gamma_phi = 1e-4, 5e-4, 3e-4
    tau_h = 20.0 * 2.0 * np.pi
    I_f = np.eye(d_full, dtype=complex)
    jumps = [math.sqrt(kappa0) * a for a in a_ops] + [math.sqrt(gamma_q) * bq, math.sqrt(gamma_phi) * nq]
    L_full = -1j * (np.kron(H_full, I_f) - np.kron(I_f, H_full.T))
    for Jop in jumps:
        JdJ = Jop.conj().T @ Jop
        L_full += np.kron(Jop, Jop.conj()) - 0.5 * np.kron(JdJ, I_f) - 0.5 * np.kron(I_f, JdJ.T)
    idx12 = g2_states.index((1, 2))
    rho0_f = np.zeros((d_full, d_full), dtype=complex)
    rho0_f[idx12, idx12] = 1.0
    rho_f = (linalg.expm(L_full * tau_h) @ rho0_f.reshape(d_full**2)).reshape((d_full, d_full))

    H2 = H_full[:d2, :d2]
    Nph2 = np.array([2.0] * n_g2 + [1.0] * M)
    Nq2 = np.array([0.0] * n_g2 + [1.0] * M)
    H2_nh = H2 - 0.5j * np.diag(kappa0 * Nph2 + gamma_q * Nq2)
    I2 = np.eye(d2, dtype=complex)
    nq2 = np.diag(Nq2)
    D_phi2 = gamma_phi * (np.kron(nq2, nq2) - 0.5 * np.kron(nq2 @ nq2, I2) - 0.5 * np.kron(I2, nq2 @ nq2))
    L2 = -1j * (np.kron(H2_nh, I2) - np.kron(I2, H2_nh.conj())) + D_phi2
    rho0_2 = np.zeros((d2, d2), dtype=complex)
    rho0_2[idx12, idx12] = 1.0
    rho_2 = (linalg.expm(L2 * tau_h) @ rho0_2.reshape(d2**2)).reshape((d2, d2))

    err_phi = float(np.max(np.abs(rho_f[:d2, :d2] - rho_2)))
    tr_full = float(np.real(np.trace(rho_f)))
    assert err_phi < 1e-12 and abs(tr_full - 1.0) < 1e-12

    L_full_0 = -1j * (np.kron(H_full, I_f) - np.kron(I_f, H_full.T))
    for Jop in jumps[:-1]:
        JdJ = Jop.conj().T @ Jop
        L_full_0 += np.kron(Jop, Jop.conj()) - 0.5 * np.kron(JdJ, I_f) - 0.5 * np.kron(I_f, JdJ.T)
    rho_f0 = (linalg.expm(L_full_0 * tau_h) @ rho0_f.reshape(d_full**2)).reshape((d_full, d_full))
    K2 = linalg.expm(-1j * H2_nh * tau_h)
    err_nophi = float(np.max(np.abs(rho_f0[:d2, :d2] - K2 @ rho0_2 @ K2.conj().T)))
    assert err_nophi < 1e-12

    # Also cross-check full 21x21 3-level transmon (including |f,0> with |f>->|e> rate 2*gamma_q) vs 15x15 autonomous block
    d2_3 = n_g2 + M + 1
    off1_3 = d2_3
    off0_3 = off1_3 + M + 1
    d_full_3 = off0_3 + 1  # 21
    a3_ops = []
    for m in range(M):
        a = np.zeros((d_full_3, d_full_3), dtype=complex)
        for idx, (i, j) in enumerate(g2_states):
            if i == m and j == m:
                a[off1_3 + m, idx] = math.sqrt(2.0)
            elif i == m:
                a[off1_3 + j, idx] = 1.0
            elif j == m:
                a[off1_3 + i, idx] = 1.0
        a[off1_3 + M, n_g2 + m] = 1.0
        a[off0_3, off1_3 + m] = 1.0
        a3_ops.append(a)
    bq3 = np.zeros((d_full_3, d_full_3), dtype=complex)
    for m in range(M):
        bq3[off1_3 + m, n_g2 + m] = 1.0
    bq3[off1_3 + M, n_g2 + M] = math.sqrt(2.0)  # |f,0> -> sqrt(2)|e,0>
    bq3[off0_3, off1_3 + M] = 1.0
    nq3 = bq3.conj().T @ bq3
    Hc3 = sum(a.conj().T @ bq3 + bq3.conj().T @ a for a in a3_ops)
    H0_3 = sum(m * (a.conj().T @ a) for m, a in enumerate(a3_ops))
    for m in range(M):
        H0_3[n_g2 + m, n_g2 + m] += wq
    H0_3[n_g2 + M, n_g2 + M] += 2.0 * wq - 20.0
    H0_3[off1_3 + M, off1_3 + M] += wq
    H_full_3 = H0_3 + 0.06 * Hc3
    I_f3 = np.eye(d_full_3, dtype=complex)
    jumps3 = [math.sqrt(kappa0) * a for a in a3_ops] + [math.sqrt(gamma_q) * bq3, math.sqrt(gamma_phi) * nq3]
    L_full_3 = -1j * (np.kron(H_full_3, I_f3) - np.kron(I_f3, H_full_3.T))
    for Jop in jumps3:
        JdJ = Jop.conj().T @ Jop
        L_full_3 += np.kron(Jop, Jop.conj()) - 0.5 * np.kron(JdJ, I_f3) - 0.5 * np.kron(I_f3, JdJ.T)
    rho0_f3 = np.zeros((d_full_3, d_full_3), dtype=complex)
    rho0_f3[idx12, idx12] = 1.0
    rho_f3 = (linalg.expm(L_full_3 * tau_h) @ rho0_f3.reshape(d_full_3**2)).reshape((d_full_3, d_full_3))
    H2_3 = H_full_3[:d2_3, :d2_3]
    Nph2_3 = np.array([2.0] * n_g2 + [1.0] * M + [0.0])
    Nq2_3 = np.array([0.0] * n_g2 + [1.0] * M + [2.0])
    H2_3_nh = H2_3 - 0.5j * np.diag(kappa0 * Nph2_3 + gamma_q * Nq2_3)
    I2_3 = np.eye(d2_3, dtype=complex)
    nq2_3 = np.diag(Nq2_3)
    D_phi2_3 = gamma_phi * (np.kron(nq2_3, nq2_3) - 0.5 * np.kron(nq2_3 @ nq2_3, I2_3) - 0.5 * np.kron(I2_3, nq2_3 @ nq2_3))
    L2_3 = -1j * (np.kron(H2_3_nh, I2_3) - np.kron(I2_3, H2_3_nh.conj())) + D_phi2_3
    rho0_23 = np.zeros((d2_3, d2_3), dtype=complex)
    rho0_23[idx12, idx12] = 1.0
    rho_23 = (linalg.expm(L2_3 * tau_h) @ rho0_23.reshape(d2_3**2)).reshape((d2_3, d2_3))
    err_3lvl = float(np.max(np.abs(rho_f3[:d2_3, :d2_3] - rho_23)))
    tr_3lvl = float(np.real(np.trace(rho_f3)))
    assert err_3lvl < 1e-12 and abs(tr_3lvl - 1.0) < 1e-12

    return err_phi, err_nophi, tr_full, err_3lvl, tr_3lvl


def verify_theorem_4():
    print("=" * 78)
    print("THEOREM 4: Exact Telescoping Cross-Kerr & FWM Cancellation (Floquet-Trotter)")
    print("=" * 78)

    # 4.1 Verify exact 4th-order TLA & 3-level resonant Hamiltonian (diagonal + ALL FWM) vs shifted-frame ED
    def get_sw_dressed(omegas, wq, gs, is_tla=True, alpha=-1e9):
        M = len(omegas)
        g_states = [(m, n) for m in range(M) for n in range(m, M)]
        n_g = len(g_states)
        dim = n_g + M + (0 if is_tla else 1)
        H = np.zeros((dim, dim), dtype=float)
        for idx, (m, n) in enumerate(g_states):
            H[idx, idx] = omegas[m] + omegas[n]
            if m == n:
                H[idx, n_g + m] = H[n_g + m, idx] = math.sqrt(2.0) * gs[m]
            else:
                H[idx, n_g + n] = H[n_g + n, idx] = gs[m]
                H[idx, n_g + m] = H[n_g + m, idx] = gs[n]
        for m in range(M):
            H[n_g + m, n_g + m] = wq + omegas[m]
        if not is_tla:
            H[n_g + M, n_g + M] = 2.0 * wq + alpha
            for m in range(M):
                H[n_g + m, n_g + M] = H[n_g + M, n_g + m] = math.sqrt(2.0) * gs[m]
        evals, evecs = linalg.eigh(H)
        overlaps = np.sum(np.abs(evecs[:n_g, :])**2, axis=0)
        g_idx = np.argsort(overlaps)[-n_g:]
        V_P = evecs[:n_g, g_idx]
        sv, su = linalg.eigh(V_P.T @ V_P)
        U_pol = V_P @ (su @ np.diag(1.0 / np.sqrt(sv)) @ su.T)
        H_eff = U_pol @ np.diag(evals[g_idx]) @ U_pol.T

        H1 = np.zeros((M + 1, M + 1), dtype=float)
        for m in range(M):
            H1[m, m] = omegas[m]; H1[m, M] = H1[M, m] = gs[m]
        H1[M, M] = wq
        e1, v1 = linalg.eigh(H1)
        g1_idx = np.argsort(np.sum(np.abs(v1[:M, :])**2, axis=0))[-M:]
        V1 = v1[:M, g1_idx]
        s1v, s1u = linalg.eigh(V1.T @ V1)
        U1 = V1 @ (s1u @ np.diag(1.0 / np.sqrt(s1v)) @ s1u.T)
        d1, W1 = linalg.eigh(U1 @ np.diag(e1[g1_idx]) @ U1.T)
        perm = [int(np.argmax(np.abs(W1[m, :]))) for m in range(M)]
        d1 = d1[perm]; W1 = W1[:, perm]
        for m in range(M):
            if W1[m, m] < 0:
                W1[:, m] *= -1

        T2 = np.zeros((n_g, n_g), dtype=float)
        for col, (a, b) in enumerate(g_states):
            nab = math.sqrt(2.0) if a == b else 1.0
            for row, (m, n) in enumerate(g_states):
                nmn = math.sqrt(2.0) if m == n else 1.0
                T2[row, col] = (W1[m, a] * W1[n, b] + W1[m, b] * W1[n, a]) / (nab * nmn)
        Hd = T2.T @ H_eff @ T2
        for i, (m, n) in enumerate(g_states):
            Hd[i, i] -= (d1[m] + d1[n])
        return g_states, Hd

    M4 = 4
    omegas4 = np.array([0.0, 1.0, 2.0, 3.0])
    g_pert, r_test = 3e-3, 0.25
    wq4 = 1.0 + r_test
    gs4 = np.full(M4, g_pert)
    g_states4, Hint_tla = get_sw_dressed(omegas4, wq4, gs4, is_tla=True)
    max_rel_tla = max(
        abs(Hint_tla[j, i] / g_pert**4 - (-0.5 * (math.sqrt(2.0) if m == n else 2.0) * (math.sqrt(2.0) if p == q else 2.0) *
            ((omegas4[m] - wq4) + (omegas4[n] - wq4)) / ((omegas4[p] - wq4) * (omegas4[q] - wq4) * (omegas4[m] - wq4) * (omegas4[n] - wq4)))) /
        abs(-0.5 * (math.sqrt(2.0) if m == n else 2.0) * (math.sqrt(2.0) if p == q else 2.0) *
            ((omegas4[m] - wq4) + (omegas4[n] - wq4)) / ((omegas4[p] - wq4) * (omegas4[q] - wq4) * (omegas4[m] - wq4) * (omegas4[n] - wq4)))
        for i, (m, n) in enumerate(g_states4) for j, (p, q) in enumerate(g_states4) if m + n == p + q
    )
    alpha4 = -20.0
    _, Hint_3 = get_sw_dressed(omegas4, wq4, gs4, is_tla=False, alpha=alpha4)
    max_rel_3 = max(
        abs(Hint_3[j, i] / g_pert**4 - (0.5 * (math.sqrt(2.0) if m == n else 2.0) * (math.sqrt(2.0) if p == q else 2.0) *
            alpha4 * ((omegas4[m] - wq4) + (omegas4[n] - wq4)) /
            ((omegas4[p] - wq4) * (omegas4[q] - wq4) * (omegas4[m] - wq4) * (omegas4[n] - wq4) * ((omegas4[m] - wq4) + (omegas4[n] - wq4) - alpha4)))) /
        abs(0.5 * (math.sqrt(2.0) if m == n else 2.0) * (math.sqrt(2.0) if p == q else 2.0) *
            alpha4 * ((omegas4[m] - wq4) + (omegas4[n] - wq4)) /
            ((omegas4[p] - wq4) * (omegas4[q] - wq4) * (omegas4[m] - wq4) * (omegas4[n] - wq4) * ((omegas4[m] - wq4) + (omegas4[n] - wq4) - alpha4)))
        for i, (m, n) in enumerate(g_states4) for j, (p, q) in enumerate(g_states4) if m + n == p + q
    )
    assert max_rel_tla < 1e-3 and max_rel_3 < 1e-3
    print(f"[4.1] Exact 4th-order resonant 2-photon SW Hamiltonian (ALL diag + FWM, shifted-frame ED):")
    print(f"      TLA max rel err = {max_rel_tla:.2e}, 3-level (alpha=-20*Omega) max rel err = {max_rel_3:.2e}")

    # 4.2 Exact residue sum cancellation & finite-alpha residual scaling
    s_big = np.arange(-1000, 1001)
    S_self_exact = 2.0 * np.pi**3 * np.cos(np.pi * r_test) / (np.sin(np.pi * r_test)**3)
    assert abs(float(np.sum(-2.0 / (0 - s_big - r_test)**3)) - S_self_exact) < 1e-8
    for (p, q, m, n) in [(0, 1, 0, 1), (0, 2, 0, 2), (0, 5, 0, 5), (1, 1, 0, 2), (1, 2, 0, 3), (2, 3, 0, 5)]:
        Dp, Dq, Dm, Dn = p - s_big - r_test, q - s_big - r_test, m - s_big - r_test, n - s_big - r_test
        assert abs(float(np.sum(-(Dm + Dn) / (Dp * Dq * Dm * Dn)))) < 1e-7

    alpha_xie_ratio = -200.0 / 7.33
    Dm0, Dn1 = 0 - s_big - r_test, 1 - s_big - r_test
    K_self_3 = float(np.sum(2.0 * alpha_xie_ratio / (Dm0**3 * (2.0 * Dm0 - alpha_xie_ratio))))
    K_xk1_3 = float(np.sum(2.0 * alpha_xie_ratio * (Dm0 + Dn1) / (Dm0**2 * Dn1**2 * (Dm0 + Dn1 - alpha_xie_ratio))))
    Dp1, Dq1, Dm0_, Dn2 = 1 - s_big - r_test, 1 - s_big - r_test, 0 - s_big - r_test, 2 - s_big - r_test
    K_fwm_deg = float(np.sum(math.sqrt(2.0) * alpha_xie_ratio * (Dm0_ + Dn2) / (Dp1 * Dq1 * Dm0_ * Dn2 * (Dm0_ + Dn2 - alpha_xie_ratio))))
    pred_xk_ratio = (2.0 / np.pi) * np.tan(np.pi * r_test) / abs(alpha_xie_ratio)
    assert abs(K_xk1_3 / K_self_3 - pred_xk_ratio) / pred_xk_ratio < 0.08
    assert abs(K_fwm_deg / K_self_3) < 1e-3
    print(f"[4.2] Exact residue cancellation verified: Self-Kerr sum = {S_self_exact:.6f}, all TLA Cross-Kerr & FWM < 1e-7")
    print(f"      Finite-alpha (alpha/Omega = {alpha_xie_ratio:.2f}, r=0.25): Cross-Kerr/U = +{K_xk1_3/K_self_3:.5f} "
          f"(analytic {pred_xk_ratio:.5f}), FWM/U = {K_fwm_deg/K_self_3:+.5f}")

    # 4.3 Exact optimization of f(r) and h(r) & hardware thresholds
    def f_r(rv):
        return 2.0 * np.pi**3 * rv**4 * np.cos(np.pi * rv) / (np.sin(np.pi * rv)**3)

    def h_r(rv):
        return np.pi * rv**2 / np.tan(np.pi * rv)

    r_star = float(optimize.brentq(lambda x: 4.0 / (np.pi * x) - np.tan(np.pi * x) - 3.0 / np.tan(np.pi * x), 0.1, 0.49, xtol=1e-14))
    f_star = float(f_r(r_star))
    r_P_star = float(optimize.brentq(lambda x: np.sin(2.0 * np.pi * x) - np.pi * x, 0.1, 0.49, xtol=1e-14))
    h_P_star = float(h_r(r_P_star))
    c_F = 1.0 / f_star
    c_P = 1.0 / (2.0 * h_P_star)

    M_pad = 15
    S_star = 2.0 * np.pi**3 * np.cos(np.pi * r_star) / (np.sin(np.pi * r_star)**3)
    for P in [2, 3, 4, 6]:
        s_p = np.arange(-P, M_pad + P)
        max_xk_p = max(abs(float(np.sum(-2.0 * ((m - s_p - r_star) + (n - s_p - r_star)) / ((m - s_p - r_star)**2 * (n - s_p - r_star)**2))))
                       for m in range(M_pad) for n in range(m + 1, M_pad))
        assert max_xk_p / S_star <= (2.0 / (P + r_star)**2) / S_star + 1e-12

    F_per_M_bench = c_F / (0.85 * 0.25**4)
    F_xie = 7.33e6 / (1.0 / (2.0 * np.pi * 29.1e-6))
    F_lee_xie = 155.52e6 / (1.0 / (2.0 * np.pi * 29.1e-6))
    F_chakram = 200e6 / (1.0 / (2.0 * np.pi * 2.0e-3))
    print(f"[4.3] Exact optimal offset r* = {r_star:.6f}, f(r*) = {f_star:.6f} => F > {c_F:.4f} * M_tot / (eta_4 * eps^4)")
    print(f"      Purcell optimum r_P* = {r_P_star:.6f}, h(r_P*) = {h_P_star:.6f} => Omega/gamma_q > {c_P:.4f} * (eta_2/eta_4) / eps^2")
    print(f"      At eps=0.25, eta_4=0.85: F/M_tot > {F_per_M_bench:.1f} -> Xie (F={F_xie:.1f}) short {15*F_per_M_bench/F_xie:.2f}x (M_tot=15); "
          f"Lee+Xie (F={F_lee_xie:.1f}) clears M_tot<={int(F_lee_xie/F_per_M_bench)}; Chakram (F={F_chakram:.1f}) clears M_tot<={int(F_chakram/F_per_M_bench)}")

    # 4.4 LOSSLESS Strang-Trotter Floquet unitary reference (M=4, pad=6, r=0.25, eps=0.16, 111 cycles)
    print(f"[4.4] LOSSLESS Strang-Trotter Floquet unitary reference (kappa0=gamma_q=gamma_phi=0, M=4, pad=6, r=0.25, eps=0.16):")
    for label, is_tla, alpha_v in [
        ("Exact TLA (LOSSLESS)", True, -1e9),
        ("3-level Transmon alpha/Omega=-200/7.33 (LOSSLESS)", False, -200.0 / 7.33),
    ]:
        out = _run_open_floquet_t4(
            M=4, pad=6, r=0.25, eps=0.16, is_tla=is_tla, alpha=alpha_v,
            tau_r_cyc=8.0, tau_hold_cyc=24.0, n_ramp=60,
            kappa0=0.0, gamma_q=0.0, gamma_phi=0.0, J_over_U=0.25
        )
        r12, r01, r11 = out["res"]["12"], out["res"]["01"], out["res"]["11"]
        print(f"      {label}: {out['n_cycles']} cyc, U_meas/U_est={out['U_meas']/out['U_est']:.4f}, leak={out['max_leak']:.2e}, "
              f"max|xk|/U={out['max_xk_rel']:.4f}, ||H_F-H_BH||_op/U={out['op_err']:.4f}")
        print(f"        Lossless fidelities at t=pi/2J: |0,1>={r01[1]:.4f}, |1,2>={r12[1]:.4f}, |1,1>={r11[1]:.4f}; "
              f"P_same(|1,2>): Free={out['ps_free']:.4f}, BH={out['ps_bh']:.4f}, Floquet={r12[3]:.4f} ({out['ps_free']/r12[3]:.1f}x blockade)")
        assert out["op_err"] < 0.08 and min(r01[1], r12[1], r11[1]) > 0.95 and out["ps_free"] / r12[3] > 10.0

    # 4.5 OPEN-SYSTEM LINDBLAD SIMULATIONS WITH MODE LOSS, EMITTER DECAY, AND EMITTER DEPHASING
    err_phi, err_nophi, tr_full, err_3lvl, tr_3lvl = _verify_full_20x20_lindblad_equivalence()
    print(f"[4.5a] Full {{0,1,2}}-excitation Lindblad vs N_exc=2 autonomous block cross-check:")
    print(f"       TLA 20x20 (kappa0,gamma_q,gamma_phi>0): max err = {err_phi:.2e}, Tr(rho) = {tr_full:.15f}; gamma_phi=0: {err_nophi:.2e}")
    print(f"       3-lvl 21x21 (|f>->|e> rate 2*gamma_q):  max err = {err_3lvl:.2e}, Tr(rho) = {tr_3lvl:.15f}")

    print("[4.5b] Lossy re-evaluation of previous Sec. 4.4 parameters (pad=6, r=0.25, eps=0.16, 111 cycles) WITH mode & emitter loss:")
    # (1) Xie et al. (2026) FSR=7.33 MHz, T1_c=29.1 us, T1_q=29.1 us
    fsr_x = 7.33e6; Om_x = 2.0 * np.pi * fsr_x
    out_xie_loss = _run_open_floquet_t4(
        M=4, pad=6, r=0.25, eps=0.16, is_tla=False, alpha=-200.0 / 7.33,
        tau_r_cyc=8.0, tau_hold_cyc=24.0, n_ramp=40,
        kappa0=(1.0 / 29.1e-6) / Om_x, gamma_q=(1.0 / 29.1e-6) / Om_x, gamma_phi=0.0,
        fsr_hz=fsr_x, T1_c=29.1e-6
    )
    print(f"       Xie et al. (FSR=7.33 MHz, T1_c=T1_q=29.1 us): t_proto={out_xie_loss['t_proto_s']*1e3:.3f} ms ({out_xie_loss['t_over_T1c']:.1f}*T1_c), "
          f"U/kappa_g={out_xie_loss['U_over_k_g']:.4f} (<1), P_N=2={out_xie_loss['res']['12'][0]:.2e}, F_uncond(|1,2>)={out_xie_loss['res']['12'][1]:.2e}")
    assert out_xie_loss["U_over_k_g"] < 0.02 and out_xie_loss["res"]["12"][0] < 1e-100

    # (2) Lee et al. FSR=155.52 MHz + Xie T1_c=T1_q=29.1 us
    fsr_l = 155.52e6; Om_l = 2.0 * np.pi * fsr_l
    out_lee_old = _run_open_floquet_t4(
        M=4, pad=6, r=0.25, eps=0.16, is_tla=True,
        tau_r_cyc=8.0, tau_hold_cyc=24.0, n_ramp=40,
        kappa0=(1.0 / 29.1e-6) / Om_l, gamma_q=(1.0 / 29.1e-6) / Om_l, gamma_phi=0.0,
        fsr_hz=fsr_l, T1_c=29.1e-6
    )
    print(f"       Lee FSR + Xie T1 (FSR=155.52 MHz, T1_c=T1_q=29.1 us): t_proto={out_lee_old['t_proto_s']*1e3:.3f} ms ({out_lee_old['t_over_T1c']:.2f}*T1_c), "
          f"U/kappa_g={out_lee_old['U_over_k_g']:.4f} (<1), P_N=2={out_lee_old['res']['12'][0]:.2e}, F_uncond(|1,2>)={out_lee_old['res']['12'][1]:.2e}")
    assert 0.30 < out_lee_old["U_over_k_g"] < 0.42 and out_lee_old["res"]["12"][0] < 1e-12

    print("[4.5c] Open-system Lindblad simulations in U/kappa_eff > 1 strong-interaction regimes (mode loss + emitter T1 + pure dephasing):")
    # (1) Optimized Lee-FSR (155.52 MHz) + Xie T1_c=29.1 us + TLA T1_q=100 us (pad=4, r=0.30, eps=0.25, 17 cyc)
    out_lee_opt = _run_open_floquet_t4(
        M=4, pad=4, r=0.30, eps=0.25, is_tla=True,
        tau_r_cyc=6.0, tau_hold_cyc=24.0, n_ramp=40,
        kappa0=(1.0 / 29.1e-6) / Om_l, gamma_q=(1.0 / 100e-6) / Om_l, gamma_phi=0.0,
        fsr_hz=fsr_l, T1_c=29.1e-6
    )
    r12 = out_lee_opt["res"]["12"]
    print(f"       (1) Optimized Lee-FSR + Xie T1_c=29.1 us (TLA T1_q=100 us, pad=4, r=0.30, eps=0.25, {out_lee_opt['n_cycles']} cyc):")
    print(f"           t_proto={out_lee_opt['t_proto_s']*1e3:.4f} ms ({out_lee_opt['t_over_T1c']:.2f}*T1_c), U/kappa_tot={out_lee_opt['U_over_k_tot']:.2f}, "
          f"U/kappa_g={out_lee_opt['U_over_k_g']:.2f} (>1), ||H_F-H_BH||/U={out_lee_opt['op_err']:.4f}")
    print(f"           |1,2>: P_N=2={r12[0]:.4f}, F_uncond={r12[1]:.4f}, F_cond={r12[2]:.4f}, P_same(cond)={r12[4]:.4f} "
          f"(BH={out_lee_opt['ps_bh']:.4f}, Free={out_lee_opt['ps_free']:.4f}, {out_lee_opt['ps_free']/r12[4]:.1f}x cond. blockade)")
    assert out_lee_opt["U_over_k_g"] > 2.5 and r12[2] > 0.94

    # (2) Full 3-level transmon (alpha/2pi=-300 MHz, T1_q=100 us, T_phi=100 us) + Chakram-grade cavity T1_c=2 ms at moderate FSR=15 MHz
    fsr_tr = 15e6; Om_tr = 2.0 * np.pi * fsr_tr
    out_tr15 = _run_open_floquet_t4(
        M=4, pad=4, r=0.30, eps=0.22, is_tla=False, alpha=-300e6 / fsr_tr,
        tau_r_cyc=8.0, tau_hold_cyc=24.0, n_ramp=40,
        kappa0=(1.0 / 2.0e-3) / Om_tr, gamma_q=(1.0 / 100e-6) / Om_tr, gamma_phi=(1.0 / 100e-6) / Om_tr,
        fsr_hz=fsr_tr, T1_c=2.0e-3
    )
    r12, r01, r11 = out_tr15["res"]["12"], out_tr15["res"]["01"], out_tr15["res"]["11"]
    print(f"       (2) 3-level Transmon (FSR=15 MHz, alpha=-300 MHz, T1_c=2 ms, T1_q=100 us, T_phi=100 us, pad=4, r=0.30, eps=0.22, {out_tr15['n_cycles']} cyc):")
    print(f"           t_proto={out_tr15['t_proto_s']*1e3:.3f} ms ({out_tr15['t_over_T1c']:.3f}*T1_c), U/kappa_tot={out_tr15['U_over_k_tot']:.2f}, "
          f"U/kappa_g={out_tr15['U_over_k_g']:.2f} (>10), ||H_F-H_BH||/U={out_tr15['op_err']:.4f}, max|xk|/U={out_tr15['max_xk_rel']:.4f}")
    print(f"           |1,2>: P_N=2={r12[0]:.4f}, F_uncond={r12[1]:.4f} (F_cond={r12[2]:.4f}); |0,1>: F_u={r01[1]:.4f} (F_c={r01[2]:.4f}); "
          f"|1,1>: F_u={r11[1]:.4f} (F_c={r11[2]:.4f})")
    print(f"           P_same(|1,2>): Free={out_tr15['ps_free']:.4f}, BH={out_tr15['ps_bh']:.4f}, "
          f"Floquet uncond={r12[3]:.4f} / cond={r12[4]:.4f} ({out_tr15['ps_free']/r12[4]:.1f}x cond. blockade)")
    assert out_tr15["U_over_k_g"] > 9.5 and r12[0] > 0.35 and r12[2] > 0.95

    # (3) Chakram et al. (2021) exact cavity (FSR=200 MHz, T1_c=2 ms) + high-anharmonicity TLA (T1_q=100 us, T_phi=50 us)
    fsr_ch = 200e6; Om_ch = 2.0 * np.pi * fsr_ch
    out_ch = _run_open_floquet_t4(
        M=4, pad=5, r=0.30, eps=0.20, is_tla=True,
        tau_r_cyc=8.0, tau_hold_cyc=24.0, n_ramp=40,
        kappa0=(1.0 / 2.0e-3) / Om_ch, gamma_q=(1.0 / 100e-6) / Om_ch, gamma_phi=(1.0 / 50e-6) / Om_ch,
        fsr_hz=fsr_ch, T1_c=2.0e-3
    )
    r12, r01, r11 = out_ch["res"]["12"], out_ch["res"]["01"], out_ch["res"]["11"]
    print(f"       (3) Chakram 3D cavity (FSR=200 MHz, T1_c=2 ms) + TLA (T1_q=100 us, T_phi=50 us, pad=5, r=0.30, eps=0.20, {out_ch['n_cycles']} cyc):")
    print(f"           t_proto={out_ch['t_proto_s']*1e3:.4f} ms ({out_ch['t_over_T1c']:.4f}*T1_c), U/kappa_tot={out_ch['U_over_k_tot']:.2f}, "
          f"U/kappa_g={out_ch['U_over_k_g']:.2f} (>>1), ||H_F-H_BH||/U={out_ch['op_err']:.4f}, max|xk|/U={out_ch['max_xk_rel']:.4f}")
    print(f"           |1,2>: P_N=2={r12[0]:.4f}, F_uncond={r12[1]:.4f} (F_cond={r12[2]:.4f}); |0,1>: F_u={r01[1]:.4f} (F_c={r01[2]:.4f}); "
          f"|1,1>: F_u={r11[1]:.4f} (F_c={r11[2]:.4f})")
    print(f"           P_same(|1,2>): Free={out_ch['ps_free']:.4f}, BH={out_ch['ps_bh']:.4f}, "
          f"Floquet uncond={r12[3]:.4f} / cond={r12[4]:.4f} ({out_ch['ps_free']/r12[4]:.1f}x cond. blockade)")
    assert out_ch["U_over_k_g"] > 75.0 and r12[0] > 0.87 and min(r01[1], r12[1], r11[1]) > 0.82 and out_ch["ps_free"] / r12[4] > 8.5
    print()


def main():
    t0 = time.time()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    verify_theorem_4()
    dt = time.time() - t0
    print("=" * 78)
    print(f"ALL ASSERTIONS PASSED CLEANLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
