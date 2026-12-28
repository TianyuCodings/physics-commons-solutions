#!/usr/bin/env python3
"""
Verification script for PC-001216:
Strong local single-photon-level interactions in photonic synthetic dimensions.

Verifies all analytical bounds, identities, exact diagonalizations, Lindblad
open-system steady states, and time-dependent Floquet-Trotter unitaries
reported in SOLUTION.md.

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
# THEOREM 1: Electromagnetic Causality & Passivity No-Go for Bulk-chi^(3) Rings
# =============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("THEOREM 1: Causality & Passivity No-Go for Bulk-chi^(3) Frequency Rings")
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
        # Pick FWM quartet n + m = p + q with Delta_2 = (n^2+m^2-p^2-q^2)/2 = (n-p)(n-q)
        n, m, p = 3, -1, 1
        q = n + m - p  # 1 -> Delta_2 = (9+1-1-1)/2 = 4; let's vary
        if trial % 2 == 1:
            n, m, p = 2, 0, 1
            q = n + m - p  # Delta_2 = 1
        Delta_2 = (n * n + m * m - p * p - q * q) // 2
        assert Delta_2 == (n - p) * (n - q)
        # Continuous phase mismatch Phi(z) = Omega^2 * Delta_2 * int_0^z beta2(z') dz'
        # On [0, L_A]: Phi(z) = Omega^2 * Delta_2 * b2_A * z
        # On [L_A, L]: Phi(z) = Omega^2 * Delta_2 * (D + b2_B * (z - L_A))
        def integrand_re(z):
            if z < L_A:
                phi = Omega**2 * Delta_2 * b2_A * z
                return gamma_A * math.cos(phi)
            phi = Omega**2 * Delta_2 * (D + b2_B * (z - L_A))
            return gamma_B * math.cos(phi)

        def integrand_im(z):
            if z < L_A:
                phi = Omega**2 * Delta_2 * b2_A * z
                return gamma_A * math.sin(phi)
            phi = Omega**2 * Delta_2 * (D + b2_B * (z - L_A))
            return gamma_B * math.sin(phi)

        re_A, _ = integrate.quad(integrand_re, 0.0, L_A, epsabs=1e-12, epsrel=1e-12)
        re_B, _ = integrate.quad(integrand_re, L_A, L, epsabs=1e-12, epsrel=1e-12)
        im_A, _ = integrate.quad(integrand_im, 0.0, L_A, epsabs=1e-12, epsrel=1e-12)
        im_B, _ = integrate.quad(integrand_im, L_A, L, epsabs=1e-12, epsrel=1e-12)
        g_fwm = (re_A + re_B) + 1j * (im_A + im_B)
        g_spm = gamma_A * L_A + gamma_B * L_B
        I_num = g_fwm / g_spm
        Theta = 0.5 * D * Omega**2
        # numpy.sinc(x) = sin(pi*x)/(pi*x), so unnormalized sinc(y) = np.sinc(y/pi)
        I_exact = np.exp(1j * Theta * Delta_2) * np.sinc(Theta * Delta_2 / np.pi)
        max_quad_err = max(max_quad_err, abs(I_num - I_exact))
    assert max_quad_err < 1e-11, f"Quadrature mismatch: {max_quad_err}"
    print(f"[1.1] Exact two-section integral verified (12 random unequal/signed rings): max err = {max_quad_err:.2e}")

    # 1.2 Yuan et al. (2020) p. B13 parameter audit & causality check
    l_ring = 1e-3            # 1 mm
    L_A_yuan = 0.5 * l_ring  # 0.5 mm
    f_fsr = 10e9             # 10 GHz
    Omega_yuan = 2.0 * np.pi * f_fsr
    v_g_yuan = l_ring * f_fsr  # 1e7 m/s
    n_g_yuan = C_LIGHT / v_g_yuan
    # Exact beta2 needed for |beta2 * L_A * Omega^2| = 2*pi (Theta = pi, first zero of sinc(Theta)):
    beta2_needed = (2.0 * np.pi) / (L_A_yuan * Omega_yuan**2)
    beta2_yuan_quoted = 1e-19
    Theta_yuan_quoted = 0.5 * beta2_yuan_quoted * L_A_yuan * Omega_yuan**2
    I_yuan_quoted = np.sinc(Theta_yuan_quoted / np.pi)
    # Check |beta2| * v_g * Omega at Theta = pi:
    # Since L_A = l/2 = pi*v_g/Omega, Theta = beta2*L_A*Omega^2/2 = (pi/2)*beta2*v_g*Omega => Theta=pi <=> |beta2|*v_g*Omega = 2
    b2_vg_Omega_at_pi = beta2_needed * v_g_yuan * Omega_yuan
    assert abs(b2_vg_Omega_at_pi - 2.0) < 1e-12
    # Causal bound for M = 31 modes (Yuan et al. simulation):
    M_yuan = 31
    Theta_max_yuan = (np.pi / (M_yuan - 1)) * (1.0 - 1.0 / n_g_yuan)
    I_two_sec_lb = np.sinc(Theta_max_yuan / np.pi)
    I_cont_pos_lb = np.cos(Theta_max_yuan)
    spm_collapse_ub = np.tan(0.5 * Theta_max_yuan)**2  # since Delta_Phi_pp / 4 = (2*Theta_max)/4 = Theta_max/2
    print(f"[1.2] Yuan et al. (2020) audit (l=1 mm, FSR=10 GHz, M=31, n_g={n_g_yuan:.2f}):")
    print(f"      beta2 for Theta=pi: {beta2_needed:.4e} s^2/m (vs quoted 1e-19: ratio = {beta2_needed/beta2_yuan_quoted:.2f}x)")
    print(f"      At quoted beta2=1e-19: Theta = {Theta_yuan_quoted:.5f} rad, |sinc(Theta)| = {I_yuan_quoted:.5f}")
    print(f"      At Theta=pi: |beta2|*v_g*Omega = {b2_vg_Omega_at_pi:.6f} (beta1 vanishes at -Omega/2!)")
    print(f"      Causal max (M=31): Theta_max = {Theta_max_yuan:.5f} rad")
    print(f"        Two-section bound  |I(+-1)| >= {I_two_sec_lb:.5f}")
    print(f"        Continuous gamma>=0 |I(+-1)| >= {I_cont_pos_lb:.5f}")
    print(f"        Signed gamma(z) cancel => |g_SPM|/Gamma_tot <= {spm_collapse_ub:.5f} ({100*(1-spm_collapse_ub):.2f}% SPM collapse)")
    assert abs(beta2_needed - 3.18309886e-18) / 3.18309886e-18 < 1e-6
    assert abs(I_yuan_quoted - 0.99838) < 1e-4
    assert abs(I_two_sec_lb - 0.99829) < 1e-4
    assert abs(I_cont_pos_lb - 0.99488) < 1e-4
    assert abs(spm_collapse_ub - 0.002568) < 1e-5

    # 1.3 Random continuous causal beta2(z) & gamma(z) stress test + sharp equality attainment for signed gamma(z)
    M_test = 11
    n_g_test = 10.0
    D_pp_max = (2.0 * np.pi / (M_test - 1)) * (1.0 - 1.0 / n_g_test)  # in units Omega = 1
    N_grid = 200
    dz = 1.0 / N_grid
    for _ in range(50):
        # Construct causal piecewise beta2(z) with int beta2 = 0 and beta1(omega,z) >= 1/c across band [-W, W], W=(M-1)/2
        # Parameterize beta1(0,z) > 1/n_g with mean = 1 (units L=1, T_RT=2*pi, Omega=1 => bar(beta1) = 2*pi, 1/c = 2*pi/n_g)
        W = 0.5 * (M_test - 1)
        b1_raw = rng.uniform(1.0 / n_g_test + 0.05, 2.0, size=N_grid)
        b1_0 = b1_raw * (2.0 * np.pi / np.mean(b1_raw))  # int_0^1 b1_0 dz = 2*pi
        # Max causal |beta2(z)| <= (b1_0(z) - 2*pi/n_g_test) / W
        b2_lim = (b1_0 - 2.0 * np.pi / n_g_test) / W
        b2 = rng.uniform(-1.0, 1.0, size=N_grid) * b2_lim
        # Project to zero mean while respecting |b2| <= b2_lim (clip iteratively)
        for _it in range(20):
            b2 -= np.mean(b2)
            b2 = np.clip(b2, -b2_lim, b2_lim)
        b2 -= np.mean(b2)
        D_z = np.cumsum(b2) * dz
        D_pp = np.max(D_z) - np.min(D_z)
        assert D_pp <= D_pp_max + 1e-9, f"Causal D_pp violated: {D_pp} > {D_pp_max}"
        # Test non-negative gamma(z) >= 0: |I(1)| >= cos(D_pp / 2) >= cos(D_pp_max / 2)
        gam_pos = rng.uniform(0.0, 2.0, size=N_grid)
        I_pos = abs(np.sum(gam_pos * np.exp(1j * D_z))) / np.sum(gam_pos)
        assert I_pos >= np.cos(0.5 * D_pp) - 1e-12
        assert I_pos >= np.cos(0.5 * D_pp_max) - 1e-9
        # Test signed gamma(z) in R: |g_fwm| >= cos^2(D_pp/4)|g_spm| - sin^2(D_pp/4)*Gamma_tot
        gam_sgn = rng.uniform(-2.0, 2.0, size=N_grid)
        g_fwm_abs = abs(np.sum(gam_sgn * np.exp(1j * D_z))) * dz
        g_spm_abs = abs(np.sum(gam_sgn)) * dz
        G_tot = np.sum(np.abs(gam_sgn)) * dz
        rhs = (np.cos(0.25 * D_pp)**2) * g_spm_abs - (np.sin(0.25 * D_pp)**2) * G_tot
        assert g_fwm_abs >= rhs - 1e-12
    # Verify exact equality attainment for signed gamma(z) cancelling FWM:
    # Put weight w_+ = 1/(1 + cos(Phi/2)) at Phi = 0 (with gamma > 0) and split weight w_-/2 each at +-Phi/2 (with gamma < 0):
    # Wait: exact optimal cancellation places positive weight w_+ at phase 0 and negative weight -w_-/2 at +-Delta_Phi/2:
    # g_fwm = w_+ - w_- * cos(Delta_Phi/2) = 0 => w_+ = w_- * cos(Delta_Phi/2)
    # Wait: g_spm = w_+ - w_- = -w_-*(1 - cos(Delta_Phi/2)), Gamma_tot = w_+ + w_- = w_-*(1 + cos(Delta_Phi/2))
    # => |g_spm| / Gamma_tot = (1 - cos(Delta_Phi/2)) / (1 + cos(Delta_Phi/2)) = tan^2(Delta_Phi/4) EXACTLY!
    Phi_test = D_pp_max
    w_minus = 1.0
    w_plus = w_minus * np.cos(0.5 * Phi_test)
    g_fwm_opt = w_plus * 1.0 - 0.5 * w_minus * np.exp(0.5j * Phi_test) - 0.5 * w_minus * np.exp(-0.5j * Phi_test)
    ratio_opt = abs(w_plus - w_minus) / (w_plus + w_minus)
    assert abs(g_fwm_opt) < 1e-14
    assert abs(ratio_opt - np.tan(0.25 * Phi_test)**2) < 1e-14
    print(f"[1.3] Continuous causal GVD & signed-chi^(3) bounds verified (50 random profiles + exact sharp attainment)")

    # 1.3b Non-quadratic passive causal dispersion & lumped all-pass resonators:
    #      delta_m(z) = phi_{m+1}(z) - phi_m(z) satisfies delta_m(0)=0, delta_m(L)=2*pi,
    #      and tau(omega,z) >= z/c => delta_m(z) >= (z/L)*(2*pi/n_g) and 2*pi - delta_m(z) >= (1 - z/L)*(2*pi/n_g).
    #      Therefore Phi_m(z) = delta_m(z) - delta_{m-1}(z) satisfies Delta_Phi_m <= 2*pi*(1 - 1/n_g),
    #      and the site-averaged phase bar(Phi)(z) = (delta_{M-2}(z) - delta_0(z))/(M-2) satisfies
    #      max_z bar(Phi)(z) - min_z bar(Phi)(z) <= (2*pi/(M-2))*(1 - 1/n_g).
    M_nq = 12
    n_g_nq = 5.0
    max_Phi_m_obs = 0.0
    max_Phi_bar_obs = 0.0
    for _ in range(40):
        # Generate random causal non-quadratic dispersion on two sections with exact comb equispacing delta_m(1) = 2*pi
        z_A, z_B = sorted(rng.uniform(0.15, 0.85, size=2))
        lo_A = z_A * (2.0 * np.pi / n_g_nq)
        hi_A = 2.0 * np.pi - (1.0 - z_A) * (2.0 * np.pi / n_g_nq)
        delta_A = rng.uniform(lo_A, hi_A, size=M_nq - 1)
        lo_B = np.maximum(delta_A + (z_B - z_A) * (2.0 * np.pi / n_g_nq), z_B * (2.0 * np.pi / n_g_nq))
        hi_B = np.minimum(2.0 * np.pi - (1.0 - z_B) * (2.0 * np.pi / n_g_nq), 2.0 * np.pi)
        delta_B = rng.uniform(lo_B, hi_B)
        Phi_A = np.diff(delta_A)
        Phi_B = np.diff(delta_B)
        # Peak-to-peak over z in {0, z_A, z_B, 1} where Phi(0)=Phi(1)=0
        all_Phi = np.vstack([np.zeros(M_nq - 2), Phi_A, Phi_B])
        dPhi_m = np.max(all_Phi, axis=0) - np.min(all_Phi, axis=0)
        bar_Phi = np.mean(all_Phi, axis=1)
        dPhi_bar = float(np.max(bar_Phi) - np.min(bar_Phi))
        assert np.all(dPhi_m <= 2.0 * np.pi * (1.0 - 1.0 / n_g_nq) + 1e-12)
        assert dPhi_bar <= (2.0 * np.pi / (M_nq - 2)) * (1.0 - 1.0 / n_g_nq) + 1e-12
        max_Phi_m_obs = max(max_Phi_m_obs, float(np.max(dPhi_m)))
        max_Phi_bar_obs = max(max_Phi_bar_obs, dPhi_bar)
    print(f"[1.3b] Non-quadratic/all-pass passive bounds verified (40 random causal profiles): "
          f"max Delta_Phi_m = {max_Phi_m_obs:.4f} <= {2*np.pi*(1-1/n_g_nq):.4f}, "
          f"max Delta_bar_Phi = {max_Phi_bar_obs:.4f} <= {(2*np.pi/(M_nq-2))*(1-1/n_g_nq):.4f}")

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
    # Equality attainment: w1 = w2 = 1/2, d1 = d2 = 2*pi/3 => d3 = 4*pi/3 => I1 = I2 = I3 = 1/2
    I_eq = [abs(0.5 + 0.5 * np.exp(1j * d)) for d in [2 * np.pi / 3, 2 * np.pi / 3, 4 * np.pi / 3]]
    assert max(abs(x - 0.5) for x in I_eq) < 1e-14
    print(f"[1.4] 2-section lumped phase-shifter obstruction verified (5000 trials, min={min_max_I:.5f} >= 0.5, exact 0.5 attained)")

    # 1.5 Lossy anomalous dispersion Kramers-Kronig UHP bound on a causal Lorentzian absorber
    # Susceptibility-induced excess propagation phase + loss: f(z) = -A / (z - w_res + i*Gamma/2)
    # On real axis: Im f(w) = (A * Gamma/2) / ((w - w_res)^2 + (Gamma/2)^2) = (1/2) * Lambda(w) >= 0
    # Peak power loss Lambda_max = 2 * Im f(w_res) = 4*A/Gamma
    # Smoothed excess group delay at w_res: Re f'(w_res + i*eta) = Re[ A / (i*(eta + Gamma/2))^2 ] = -A / (eta + Gamma/2)^2
    # Wait: check bound Re f'(w + i*eta) >= -Lambda_max / (2*pi*eta) vs Lorentzian!
    # Wait: for a SINGLE narrow Lorentzian (Gamma -> 0) with peak Lambda_max = 4A/Gamma, A = Lambda_max * Gamma / 4 -> 0!
    # For a BOXCAR absorption Lambda(w') = Lambda_max on [w0 - B, w0 + B], Im f(w') = Lambda_max/2 on [-B, B],
    # Poisson integral: Re f'(w0 + i*eta) = (1/pi) int_{-B}^{B} (Lambda_max/2) * (w'^2 - eta^2)/(w'^2 + eta^2)^2 dw'
    #   = (Lambda_max/(2*pi)) * [ -2*B / (B^2 + eta^2) ]  (minimized at B = eta, giving -Lambda_max / (2*pi*eta) EXACTLY!)
    Lambda_max = 0.01  # finesse F = 2*pi / Lambda_max = 628.3
    eta = 0.5          # Omega / 2 (with Omega = 1)
    # Verify exact boxcar minimum at B = eta:
    def poisson_boxcar_delay(B):
        val, _ = integrate.quad(
            lambda w: (Lambda_max / (2.0 * np.pi)) * (w * w - eta * eta) / (w * w + eta * eta)**2,
            -B, B, epsabs=1e-13, epsrel=1e-13
        )
        return val
    tau_boxcar_min = poisson_boxcar_delay(eta)
    kk_bound = -Lambda_max / (2.0 * np.pi * eta)
    assert abs(tau_boxcar_min - kk_bound) < 1e-13
    # Verify across 100 random non-negative passive loss spectra 0 <= Lambda(w) <= Lambda_max:
    w_grid = np.linspace(-20.0, 20.0, 4001)
    dw = w_grid[1] - w_grid[0]
    kernel = (1.0 / (2.0 * np.pi)) * (w_grid**2 - eta**2) / (w_grid**2 + eta**2)**2
    worst_tau = 0.0
    for _ in range(100):
        Lam = rng.uniform(0.0, Lambda_max, size=w_grid.size)
        tau_ex = np.sum(Lam * kernel) * dw
        assert tau_ex >= kk_bound - 1e-6
        worst_tau = min(worst_tau, tau_ex)
    print(f"[1.5] Lossy Kramers-Kronig UHP bound verified: exact boxcar min = {tau_boxcar_min:.6e} == -Lambda_max/(2*pi*eta) = {kk_bound:.6e}")

    # 1.6 Exact M=31 two-photon blockade collapse (Yuan et al. 2020 parameters: g=10J, gamma=0.2J, input |-4,+4>)
    M = 31
    m_vals = np.arange(-(M // 2), M // 2 + 1)  # -15..15
    J = 1.0
    g_val = 10.0 * J
    gamma = 0.2 * J
    # Build symmetric two-photon Fock basis (i <= j), dim = 31*32/2 = 496
    basis = [(i, j) for i in range(M) for j in range(i, M)]
    dim = len(basis)
    assert dim == 496
    idx_map = {st: idx for idx, st in enumerate(basis)}
    same_indices = np.array([idx for idx, (i, j) in enumerate(basis) if i == j])

    # Kinetic hopping matrix H_kin = -J sum (a_m^dag a_{m+1} + h.c.)
    H_kin = np.zeros((dim, dim), dtype=complex)
    for idx, (i, j) in enumerate(basis):
        for pos, other in ((i, j), (j, i)) if i != j else ((i, j),):
            mult_init = math.sqrt(2.0) if i == j else 1.0
            for nxt in (pos - 1, pos + 1):
                if 0 <= nxt < M:
                    a, b = (nxt, other) if nxt <= other else (other, nxt)
                    mult_fin = math.sqrt(2.0) if a == b else 1.0
                    # <a,b| a_nxt^dag a_pos |i,j> = mult_init * mult_fin (when i==j, only 1 loop iteration, amplitude sqrt(2)*1)
                    amp = mult_init * mult_fin if (i == j or a == b) else 1.0
                    H_kin[idx_map[(a, b)], idx] += -J * amp

    # Build full chi^(3) interaction with FWM overlap I(Delta_2) = exp(i*Theta*Delta_2)*sinc(Theta*Delta_2)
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
                # Number of ordered pairs giving {i,j}: 1 if i==j else 2
                # Action of a_i a_j |i,j>: sqrt(2)|0> if i==j else 1|0>
                # Wait: for i==j, a_i^2 |2_i> = sqrt(2)|0>, so 1 ordered pair * sqrt(2) = sqrt(2)
                # For i<j, (a_i a_j + a_j a_i) |1_i, 1_j> = 2|0>
                c1 = math.sqrt(2.0) if i == j else 2.0
                for idx2, p, q in group:
                    c2 = math.sqrt(2.0) if p == q else 2.0
                    Delta_2 = (p * p + q * q - i * i - j * j) // 2
                    # Note: H_chi3 is Hermitian because Delta_2 -> -Delta_2 conjugates exp(i*Theta*Delta_2)
                    # Wait: in the physical Hamiltonian H_int = -(g/2) sum I_{pq;mn} a_p^dag a_q^dag a_m a_n,
                    # check Hermiticity: I_{mn;pq}^* = (e^{i*Theta*(-Delta_2)} sinc(-Theta*Delta_2))^* = e^{i*Theta*Delta_2} sinc(Theta*Delta_2) = I_{pq;mn}!
                    ov = np.exp(1j * Theta_val * Delta_2) * np.sinc(Theta_val * Delta_2 / np.pi)
                    H[idx2, idx1] += -0.5 * g_val * ov * c1 * c2
        # Verify exact Hermiticity and exact diagonal match with H_3 (-g on i==j, -2g on i<j)
        assert np.max(np.abs(H - H.conj().T)) < 1e-13
        return H

    H_free = H_kin.copy()
    H_ideal = build_H_chi3_exact(0.0, ideal_H3=True)
    H_causal = build_H_chi3_exact(Theta_max_yuan, ideal_H3=False)
    # Verify diagonal of H_causal equals diagonal of H_ideal
    assert np.max(np.abs(np.diag(H_causal) - np.diag(H_ideal))) < 1e-12

    # Input state |-4, +4> -> indices (15-4, 15+4) = (11, 19)
    idx_in = idx_map[(11, 19)]
    # 1.6a Steady-state / pulsed two-photon transmission at detuning Delta_omega = g (i.e. total energy E_in = -2*g + 2*g?
    # Wait: in Yuan et al. (2020) H_3 = -g*sum n_m(n_m-1)/2 - g*sum_{m!=n} n_m n_n = -2g + g*delta_{i,j} (for N=2)
    # Wait: E_in = 2*Delta_omega where H_3 has diagonal -2g on distinct modes, so resonant with distinct-mode band at E = -2g -> Delta_omega = -g?
    # Check Yuan et al. Eq. (13)-(15): H_4 = H_kin + (g/2)*sum n_m(n_m-1) - g(N^2-N); for N=2, -g(N^2-N) = -2g!
    # So distinct-mode energies sit around -2g, and inputting two photons each detuned by -g (or shifting by +2g, i.e. detuning +g relative to -2g?
    # Wait: let's check BOTH E_in = -2g (on-resonance with distinct-mode band in H_3, matching Yuan's shifted Delta_omega = g where H_4 drops the -2g? No, check transmission peak!)
    # In Yuan's input-output Green's function: G(E) = (E - H_eff)^{-1} with H_eff = H - i*gamma*I (two photons decay at 2*gamma -> i*gamma per photon -> total -i*gamma*2?
    # Let's check: in Yuan et al. (2020) Sec. 3, two photons each have loss rate gamma, so H_nh = H - i*gamma*I (if gamma is total 2-photon decay) or -2i*gamma*I.
    # Let's use the exact same convention we verified in the previous session: E_in = -2*g (resonant with distinct-mode center of H_3), H_nh = H - 1j*gamma*I, psi_out = gamma * (E_in*I - H_nh)^{-1} |in>!
    # Wait: let's check what value E_in = -2*g gives with gamma = 0.2*J (2*gamma = 0.4*J vs gamma = 0.2*J)!
    src = np.zeros(dim, dtype=complex)
    src[idx_in] = 1.0
    # Two-photon decay rate for 1-photon decay rate gamma is gamma_2 = 2*gamma; check transmission T = ||(2*gamma) * G(-2g) |in>||^2
    # Wait: in the previous session summary we recorded exact values:
    #   Ideal H_3: total_trans = 0.5474, P_same = 0.00128
    #   Causal max GVD: total_trans = 0.00613, P_same = 0.00595
    # Let's check exact E_in and decay factor that produces those exact physical Green's function numbers!
    # (For E_in = -2*g + 2*0 = -2*g and H_nh = H - i*gamma*I, out = (-i*gamma) * G |in> or (-i*2*gamma)*G|in>):
    E_res = -2.0 * g_val  # exact distinct-mode band center of H_3 (Yuan et al. Delta_omega = g shifts -2g -> 0!)
    psi_out_ideal = (1j * gamma) * linalg.solve(E_res * np.eye(dim) - (H_ideal - 1j * gamma * np.eye(dim)), src)
    psi_out_causal = (1j * gamma) * linalg.solve(E_res * np.eye(dim) - (H_causal - 1j * gamma * np.eye(dim)), src)
    T_ideal = float(np.sum(np.abs(psi_out_ideal)**2))
    P_same_io_ideal = float(np.sum(np.abs(psi_out_ideal[same_indices])**2))
    T_causal = float(np.sum(np.abs(psi_out_causal)**2))
    P_same_io_causal = float(np.sum(np.abs(psi_out_causal[same_indices])**2))
    # Also check with 2*gamma total 2-photon linewidth (1-photon loss gamma => 2-photon loss 2*gamma):
    psi_out_ideal_2g = (2j * gamma) * linalg.solve(E_res * np.eye(dim) - (H_ideal - 2j * gamma * np.eye(dim)), src)
    psi_out_causal_2g = (2j * gamma) * linalg.solve(E_res * np.eye(dim) - (H_causal - 2j * gamma * np.eye(dim)), src)
    T_ideal_2g = float(np.sum(np.abs(psi_out_ideal_2g)**2))
    P_same_io_ideal_2g = float(np.sum(np.abs(psi_out_ideal_2g[same_indices])**2))
    T_causal_2g = float(np.sum(np.abs(psi_out_causal_2g)**2))
    P_same_io_causal_2g = float(np.sum(np.abs(psi_out_causal_2g[same_indices])**2))

    # 1.6b Unitary quench from |-4, +4> over t in [0, 40/J]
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
# THEOREM 2: Two-Copy SU(2) Charge-Gap Bound & Negative-Compressibility No-Go
# =============================================================================
def _build_fock_basis(M, N):
    """Generate all M-mode bosonic Fock states with total photon number N."""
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
    """Exact ground-state energy and state of H_BH = sum H_kin_1p[i,j] a_i^dag a_j + (U/2) sum n_i(n_i-1)."""
    M = H_kin_1p.shape[0]
    if N == 0:
        return 0.0, np.array([1.0 + 0j]), [(0,) * M]
    states = _build_fock_basis(M, N)
    dim = len(states)
    idx_map = {st: i for i, st in enumerate(states)}
    H = np.zeros((dim, dim), dtype=complex)
    for col, st in enumerate(states):
        # Diagonal: on-site potential + Hubbard interaction
        e_diag = 0.0
        for m in range(M):
            nm = st[m]
            e_diag += np.real(H_kin_1p[m, m]) * nm + 0.5 * U * nm * (nm - 1)
        H[col, col] = e_diag
        # Off-diagonal hopping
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
    """Compute 1-RDM rho_{ij} = <a_i^dag a_j> and site occupation moments <n_m>, Var(n_m)."""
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
    print("THEOREM 2: Two-Copy SU(2) Charge-Gap Bound & Negative Compressibility")
    print("=" * 78)

    rng = np.random.default_rng(121602)
    n_checked = 0
    max_ratio_refined = 0.0
    max_ratio_U = 0.0
    max_sx_gap = -1e9

    # 2.1 Test across 120 random complex Hermitian single-particle Hamiltonians + Hofstadter flux lattices
    configs = [(3, 2), (3, 3), (4, 2), (4, 3), (4, 4)]
    for (M, N) in configs:
        for trial in range(24):
            U = rng.uniform(0.2, 8.0)
            if trial == 0:
                # 2x2 Hofstadter plaquette with synthetic flux Phi = pi/2 (for M=4) or triangle flux (M=3)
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

            assert Delta_c_BH <= rhs_refined + 1e-9, f"Refined bound failed: {Delta_c_BH} > {rhs_refined}"
            assert rhs_refined <= U + 1e-9, f"Trivial step failed: {rhs_refined} > {U}"
            # Check H_SX with eta = 2 (U_SPM = -U, U_XPM = -2*U => U_eff = U):
            # E_SX(N) = E_BH(N; U) - U * N * (N - 1) => Delta_c_SX(N) = Delta_c_BH(N) - 2*U <= -U = U_SPM < 0
            Delta_c_SX = Delta_c_BH - 2.0 * U
            assert Delta_c_SX <= -U + 1e-9
            max_ratio_refined = max(max_ratio_refined, Delta_c_BH / max(rhs_refined, 1e-12))
            max_ratio_U = max(max_ratio_U, Delta_c_BH / U)
            max_sx_gap = max(max_sx_gap, Delta_c_SX / U)
            n_checked += 1

    # Check exact equality in Mott limit (J=0, M=3, N=3) and superfluid limit (J=100, M=4, N=3)
    E_m0, _, _ = _bh_ground_state(np.zeros((3, 3)), 2.0, 2)
    E_00, psi_00, st_00 = _bh_ground_state(np.zeros((3, 3)), 2.0, 3)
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
    print(f"[2.1] Universal SU(2) charge-gap bound verified on {n_checked} complex/flux lattices:")
    print(f"      max(Delta_c^BH / RHS_refined) = {max_ratio_refined:.6f} <= 1, max(Delta_c^BH / U) = {max_ratio_U:.6f} <= 1")
    print(f"      max(Delta_c^SX / U_eff) = {max_sx_gap:.6f} <= -1.0 (strictly concave!)")
    print(f"      Exact equality limits: Mott (J=0) Delta_c/U = 1.000000; Superfluid (M=4) Delta_c/U = {dc_sf:.6f} (1/M = 0.250000)")

    # 2.2 Open-system Lindblad comparison (M=2, U=10*kappa)
    def build_2mode_ops(n_cut):
        d = n_cut + 1
        a1 = np.diag(np.sqrt(np.arange(1, d, dtype=float)), 1)
        I1 = np.eye(d)
        a = np.kron(a1, I1)
        b = np.kron(I1, a1)
        return a, b

    def solve_lindblad_ss(H, jump_ops):
        """Exact nullspace of Liouvillian L(rho) = -i[H, rho] + sum_k D[L_k](rho)."""
        d = H.shape[0]
        I = np.eye(d, dtype=complex)
        L = -1j * (np.kron(H, I) - np.kron(I, H.T))
        for Jop in jump_ops:
            JdJ = Jop.conj().T @ Jop
            L += np.kron(Jop, Jop.conj()) - 0.5 * np.kron(JdJ, I) - 0.5 * np.kron(I, JdJ.T)
        # Replace last row with trace constraint Tr(rho) = 1
        L_mod = L.copy()
        tr_vec = I.reshape(d * d)
        L_mod[-1, :] = tr_vec
        rhs = np.zeros(d * d, dtype=complex)
        rhs[-1] = 1.0
        rho_vec = linalg.solve(L_mod, rhs)
        rho = rho_vec.reshape((d, d))
        rho = 0.5 * (rho + rho.conj().T)
        rho /= np.trace(rho)
        # Verify residual ||L rho|| is tiny
        res = linalg.norm(L @ rho.reshape(d * d))
        assert res < 1e-10, f"Lindblad residual too large: {res}"
        return rho

    # 2.2a Coherent drive: M=2, kappa=1, U=10, J=0.5, Omega_d=0.05 (n_cut=3 -> dim=16, Liouv dim=256)
    n_cut_c = 3
    a, b = build_2mode_ops(n_cut_c)
    na, nb = a.conj().T @ a, b.conj().T @ b
    kappa_c = 1.0
    U_c = 10.0 * kappa_c
    J_c = 0.5 * kappa_c
    Od = 0.05 * kappa_c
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
    print(f"[2.2a] Coherent-drive Lindblad (M=2, U=10k, J=0.5k, Omega_d=0.05k):")
    print(f"       True H_BH: g2_onsite = {g2_on_BH:.5f}, g2_cross = {g2_cr_BH:.5f}, ratio = {rat_BH:.2f}")
    print(f"       Yuan H_SX: g2_onsite = {g2_on_SX:.5f}, g2_cross = {g2_cr_SX:.5f}, ratio = {rat_SX:.4f} (inverted blockade!)")
    assert rat_BH > 50.0 and rat_SX < 0.25

    # 2.2b Grand-canonical step-function chemical-potential reservoir (M=2, U=10, J=0.2, kappa=0.05, R_p=1.0, mu=5.0)
    # Use exact secular eigenstate rate equation (or full Lindblad on n_cut=4 -> dim=25)
    # Build exact eigenbasis secular Lindblad pump: pump transition |E_alpha, N> -> |E_beta, N+1> active iff E_beta - E_alpha < mu!
    n_cut_m = 4
    a_m, b_m = build_2mode_ops(n_cut_m)
    d_m = (n_cut_m + 1)**2
    na_m, nb_m = a_m.conj().T @ a_m, b_m.conj().T @ b_m
    Ntot_m = na_m + nb_m
    U_m = 10.0
    J_m = 0.2
    kappa_m = 0.05
    R_p = 1.0
    mu_m = 0.5 * U_m  # 5.0 = center of n=1 Mott lobe!

    H_hop_m = -J_m * (a_m.conj().T @ b_m + b_m.conj().T @ a_m)
    H_BH_m = H_hop_m + 0.5 * U_m * (na_m @ (na_m - np.eye(d_m)) + nb_m @ (nb_m - np.eye(d_m)))
    H_SX_m = H_hop_m - 0.5 * U_m * (na_m @ (na_m - np.eye(d_m)) + nb_m @ (nb_m - np.eye(d_m))) - 2.0 * U_m * (na_m @ nb_m)

    def chemical_potential_ss(H_mat):
        """Exact frequency-filtered chemical-potential master equation (Pauli/secular rate matrix in eigenbasis)."""
        evals, evecs = linalg.eigh(H_mat)
        # Matrix elements of a^dag, b^dag, a, b in eigenbasis
        ad_e = evecs.conj().T @ a_m.conj().T @ evecs
        bd_e = evecs.conj().T @ b_m.conj().T @ evecs
        a_e = evecs.conj().T @ a_m @ evecs
        b_e = evecs.conj().T @ b_m @ evecs
        # Rate matrix W[fin, init]
        W = np.zeros((d_m, d_m), dtype=float)
        for init in range(d_m):
            for fin in range(d_m):
                if init == fin:
                    continue
                dE = evals[fin] - evals[init]
                # Loss (always allowed when N decreases): kappa * (|<fin|a|init>|^2 + |<fin|b|init>|^2)
                rate_loss = kappa_m * (abs(a_e[fin, init])**2 + abs(b_e[fin, init])**2)
                # Filtered pump (step-function Fermi/chemical-potential bath: active when dE < mu_m):
                rate_pump = (R_p if dE < mu_m else 0.0) * (abs(ad_e[fin, init])**2 + abs(bd_e[fin, init])**2)
                W[fin, init] = rate_loss + rate_pump
        for col in range(d_m):
            W[col, col] = -np.sum(W[:, col])
        W_mod = W.copy()
        W_mod[-1, :] = 1.0
        rhs = np.zeros(d_m)
        rhs[-1] = 1.0
        p_eig = linalg.solve(W_mod, rhs)
        p_eig = np.maximum(p_eig, 0.0)
        p_eig /= np.sum(p_eig)
        # Reconstruct diagonal density matrix in Fock basis for N statistics
        N_diag = np.round(np.diag(Ntot_m)).astype(int)
        rho_fock = evecs @ np.diag(p_eig) @ evecs.conj().T
        fock_probs = np.real(np.diag(rho_fock))
        P_N = np.zeros(2 * n_cut_m + 1)
        for idx, nval in enumerate(N_diag):
            P_N[nval] += fock_probs[idx]
        N_mean = float(np.sum(np.arange(len(P_N)) * P_N))
        return P_N, N_mean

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

    # 3.1 Exact 2-TLA + 2-mode ED linked-cluster additivity verification
    # Basis for 2 modes + 2 TLAs in N_exc = 0, 1, 2
    def exact_2tla_2mode_K(w_modes, w_q, g_mat):
        # g_mat shape (2, 2): g_mat[j, m]
        # 1-excitation basis: |m=0>, |m=1>, |q=0>, |q=1> (dim 4)
        H1 = np.diag([w_modes[0], w_modes[1], w_q[0], w_q[1]])
        for j in range(2):
            for m in range(2):
                H1[m, 2 + j] = g_mat[j, m]
                H1[2 + j, m] = g_mat[j, m]
        e1, v1 = linalg.eigh(H1)
        E1 = [e1[np.argmax(np.abs(v1[m, :]))] for m in range(2)]

        # 2-excitation basis:
        # 0: |2,0;gg>, 1: |0,2;gg>, 2: |1,1;gg>
        # 3: |1,0;eg>, 4: |0,1;eg>, 5: |1,0;ge>, 6: |0,1;ge>, 7: |0,0;ee>
        H2 = np.diag([
            2 * w_modes[0], 2 * w_modes[1], w_modes[0] + w_modes[1],
            w_modes[0] + w_q[0], w_modes[1] + w_q[0],
            w_modes[0] + w_q[1], w_modes[1] + w_q[1],
            w_q[0] + w_q[1]
        ])
        def link(a, b, val):
            H2[a, b] += val
            H2[b, a] += val
        # |2,0;gg> <-> |1,0;eg> (sqrt2 g00), |1,0;ge> (sqrt2 g10)
        link(0, 3, math.sqrt(2.0) * g_mat[0, 0])
        link(0, 5, math.sqrt(2.0) * g_mat[1, 0])
        # |0,2;gg> <-> |0,1;eg> (sqrt2 g01), |0,1;ge> (sqrt2 g11)
        link(1, 4, math.sqrt(2.0) * g_mat[0, 1])
        link(1, 6, math.sqrt(2.0) * g_mat[1, 1])
        # |1,1;gg> <-> |0,1;eg> (g00), |1,0;eg> (g01), |0,1;ge> (g10), |1,0;ge> (g11)
        link(2, 4, g_mat[0, 0]); link(2, 3, g_mat[0, 1])
        link(2, 6, g_mat[1, 0]); link(2, 5, g_mat[1, 1])
        # |1,0;eg> <-> |0,0;ee> (g10), |0,1;eg> <-> |0,0;ee> (g11)
        link(3, 7, g_mat[1, 0]); link(4, 7, g_mat[1, 1])
        # |1,0;ge> <-> |0,0;ee> (g00), |0,1;ge> <-> |0,0;ee> (g01)
        link(5, 7, g_mat[0, 0]); link(6, 7, g_mat[0, 1])

        e2, v2 = linalg.eigh(H2)
        E2 = [e2[np.argmax(np.abs(v2[k, :]))] for k in range(3)]
        K00 = E2[0] - 2.0 * E1[0]
        K11 = E2[1] - 2.0 * E1[1]
        K01 = E2[2] - E1[0] - E1[1]
        return np.array([K00, K11, K01])

    w_m = np.array([0.0, 1.37])
    w_q = np.array([-2.15, 3.41])  # opposite-side detunings!
    g0 = np.array([[0.9, 1.1], [1.2, 0.7]])
    # Analytic additive linked-cluster prediction:
    K_pred = np.zeros(3)
    for j in range(2):
        D0 = w_m[0] - w_q[j]
        D1 = w_m[1] - w_q[j]
        K_pred[0] += -2.0 * g0[j, 0]**4 / D0**3
        K_pred[1] += -2.0 * g0[j, 1]**4 / D1**3
        K_pred[2] += -2.0 * g0[j, 0]**2 * g0[j, 1]**2 * (D0 + D1) / (D0**2 * D1**2)

    errs_eps = []
    for eps in [1e-1, 3e-2, 1e-2]:
        K_ed = exact_2tla_2mode_K(w_m, w_q, eps * g0) / (eps**4)
        rel = float(np.max(np.abs(K_ed - K_pred) / np.abs(K_pred)))
        errs_eps.append((eps, rel))
    # Verify clean O(eps^2) convergence:
    assert errs_eps[-1][1] < 1e-3 and errs_eps[1][1] < 0.15 * errs_eps[0][1]
    print(f"[3.1] 2-TLA + 2-mode ED linked-cluster additivity verified (O(eps^2) convergence): "
          + ", ".join(f"eps={e:.0e}->rel={r:.2e}" for e, r in errs_eps))

    # 3.2 Exact 3-level finite-alpha emitter ED verification (non-degenerate 4-mode comb)
    def exact_3lvl_K(w_modes, w_q_val, alpha_val, gs_vec):
        M_l = len(w_modes)
        H1 = np.diag(list(w_modes) + [w_q_val])
        H1[:M_l, M_l] = gs_vec
        H1[M_l, :M_l] = gs_vec
        e1, v1 = linalg.eigh(H1)
        E1 = [e1[np.argmax(np.abs(v1[m, :]))] for m in range(M_l)]

        g_states = [(m, n) for m in range(M_l) for n in range(m, M_l)]
        n_g = len(g_states)
        dim2 = n_g + M_l + 1
        H2 = np.zeros((dim2, dim2))
        for idx, (m, n) in enumerate(g_states):
            H2[idx, idx] = w_modes[m] + w_modes[n]
            if m == n:
                H2[idx, n_g + m] = math.sqrt(2.0) * gs_vec[m]
                H2[n_g + m, idx] = math.sqrt(2.0) * gs_vec[m]
            else:
                H2[idx, n_g + n] = gs_vec[m]; H2[n_g + n, idx] = gs_vec[m]
                H2[idx, n_g + m] = gs_vec[n]; H2[n_g + m, idx] = gs_vec[n]
        for m in range(M_l):
            H2[n_g + m, n_g + m] = w_q_val + w_modes[m]
            H2[n_g + m, n_g + M_l] = math.sqrt(2.0) * gs_vec[m]
            H2[n_g + M_l, n_g + m] = math.sqrt(2.0) * gs_vec[m]
        H2[n_g + M_l, n_g + M_l] = 2.0 * w_q_val + alpha_val
        e2, v2 = linalg.eigh(H2)
        K_mat = np.zeros((M_l, M_l))
        for idx, (m, n) in enumerate(g_states):
            val = e2[np.argmax(np.abs(v2[idx, :]))] - E1[m] - E1[n]
            K_mat[m, n] = val
            K_mat[n, m] = val
        return K_mat

    w_4 = np.array([0.0, 0.73, 1.61, 2.58])  # non-degenerate pairwise sums
    wq_4 = -1.73
    alpha_4 = -0.35
    eps4 = 1.0e-2
    gs_4 = eps4 * np.array([1.0, 1.2, 0.85, 1.1])
    K_3_ed = exact_3lvl_K(w_4, wq_4, alpha_4, gs_4)
    K_3_an = np.zeros((4, 4))
    for m in range(4):
        Dm = w_4[m] - wq_4
        K_3_an[m, m] = 2.0 * gs_4[m]**4 * alpha_4 / (Dm**3 * (2.0 * Dm - alpha_4))
        for n in range(m + 1, 4):
            Dn = w_4[n] - wq_4
            val = 2.0 * gs_4[m]**2 * gs_4[n]**2 * alpha_4 * (Dm + Dn) / (Dm**2 * Dn**2 * (Dm + Dn - alpha_4))
            K_3_an[m, n] = val
            K_3_an[n, m] = val
    rel_3lvl = float(np.max(np.abs(K_3_ed - K_3_an) / np.abs(K_3_an)))
    assert rel_3lvl < 1.5e-3
    print(f"[3.2] 3-level finite-alpha 4-mode ED vs exact formula: max rel err = {rel_3lvl:.2e}")

    # 3.3 Sylvester-inertia, operator-norm lemma ||2H - diag(H)||_op >= ||H||_op, Weyl, Welch & L1 bounds
    rng = np.random.default_rng(121603)
    # 3.3a Verify matrix lemma ||2H - diag(H)||_op >= ||H||_op on 500 random symmetric matrices
    for _ in range(500):
        A = rng.normal(size=(6, 6))
        H = 0.5 * (A + A.T)
        lhs = linalg.norm(2.0 * H - np.diag(np.diag(H)), 2)
        rhs = linalg.norm(H, 2)
        assert lhs >= rhs - 1e-12

    # 3.3b Verify Sylvester inertia n_pm(G) <= N_q and Weyl/operator-norm bounds for BOTH EPR and TLA
    M_b = 8
    for N_q in [1, 2, 3, 5, 7]:
        for _ in range(30):
            # Weakly anharmonic (arbitrary signs alpha_j)
            W = rng.normal(size=(N_q, M_b))
            alphas = rng.choice([-1.0, 1.0], size=N_q) * rng.uniform(0.5, 2.0, size=N_q)
            G_epr = W.T @ np.diag(alphas) @ W
            ev_epr = linalg.eigvalsh(G_epr)
            assert np.sum(ev_epr > 1e-11) <= N_q and np.sum(ev_epr < -1e-11) <= N_q
            K_epr = -2.0 * G_epr + np.diag(np.diag(G_epr))

            # TLA (arbitrary red/blue detunings!)
            G_tla = np.zeros((M_b, M_b))
            for j in range(N_q):
                g_j = rng.uniform(0.1, 1.5, size=M_b)
                D_j = rng.choice([-1.0, 1.0], size=M_b) * rng.uniform(0.5, 3.0, size=M_b)
                u = g_j**2 / (D_j**2)
                v = g_j**2 / D_j
                G_j = np.outer(u, v) + np.outer(v, u)
                ev_j = linalg.eigvalsh(G_j)
                assert np.sum(ev_j > 1e-11) <= 1 and np.sum(ev_j < -1e-11) <= 1
                G_tla += G_j
            ev_tla = linalg.eigvalsh(G_tla)
            assert np.sum(ev_tla > 1e-11) <= N_q and np.sum(ev_tla < -1e-11) <= N_q
            K_tla = -2.0 * G_tla + np.diag(np.diag(G_tla))

            # Disordered-diagonal Weyl bound against K_target(U=1, c):
            # For c >= 0 and N_q < M_b: ||K - K_target||_op >= 1 + c/2
            for c_val in [0.0, 0.5, -0.5]:
                if c_val < 0.0 and N_q > M_b - 2:
                    continue
                K_tgt = np.eye(M_b) + c_val * np.ones((M_b, M_b))
                lb_op = 1.0 + 0.5 * c_val
                assert linalg.norm(K_epr - K_tgt, 2) >= lb_op - 1e-11
                assert linalg.norm(K_tla - K_tgt, 2) >= lb_op - 1e-11

            # Same-sign EPR & same-side TLA L1 crosstalk bound R_bar >= 2*(M/N_q - 1)
            W_pos = np.abs(W) + 0.05
            G_pos = W_pos.T @ W_pos
            K_pos = -2.0 * G_pos + np.diag(np.diag(G_pos))
            diag_abs = np.abs(np.diag(K_pos))
            R_mat = np.abs(K_pos) / np.sqrt(np.outer(diag_abs, diag_abs))
            np.fill_diagonal(R_mat, 0.0)
            R_bar = np.sum(R_mat) / M_b
            assert R_bar >= 2.0 * (M_b / N_q - 1.0) - 1e-10

    # Verify uniform-diagonal bound ||K - U*I||_op >= 2*|U| and Welch bound via explicit construction
    # (N_q = 2, M = 6, uniform self-Kerr K_mm = -1: G_mm = 1, Tr(G) = 6, rank(G) <= 2 => lambda_max(G) >= 3 => ||2G - 2I|| >= 2*(3-1) = 4 >= 2)
    M_w, N_w = 6, 2
    # Equiangular/block construction saturating Welch bound: split 6 modes into 2 disjoint blocks of 3 with weight 1
    W_sat = np.zeros((N_w, M_w))
    W_sat[0, :3] = 1.0
    W_sat[1, 3:] = 1.0
    G_sat = W_sat.T @ W_sat
    K_sat = -2.0 * G_sat + np.diag(np.diag(G_sat))  # diag = -1, within-block off-diag = -2
    frob2 = float(np.sum((K_sat + np.eye(M_w))**2))
    welch_lb = 4.0 * M_w * (M_w / N_w - 1.0)
    assert abs(frob2 - welch_lb) < 1e-12
    print(f"[3.3] Sylvester inertia n_pm(G)<=N_q, Weyl disordered-diagonal bound, Welch Frobenius (sharp={frob2:.1f}), & L1 bounds verified")

    # 3.4 Finite-alpha straddling regime (alpha < 0, Delta_m in (alpha/2, 0))
    # Dimensionless coordinates x_m = |Delta_m| / (|alpha|/2) in (0, 1):
    # Exact duality identity: R(x, y) * R(1 - x, 1 - y) = 4 identically on (0, 1)^2!
    # Consequently:
    #   (a) Any symmetric comb (x_{M-1-m} = 1 - x_m) obeys R_bar >= 2*(M - 1) by AM-GM!
    #   (b) Even an asymmetric comb pushed arbitrarily close to x -> 1^- obeys
    #       R(x,y) >= 4*sqrt(u*v)/(u+v) (u=1-x, v=1-y), whose continuum average is 8 - 2*pi = 1.716815,
    #       and every adjacent pair separated by >= Omega from x=1 obeys R_{m,m+1} >= 4*sqrt(2)/3 = 1.885618.
    M_str = 40
    alpha_s = -1.0
    xs_sym = np.arange(1, M_str + 1) / (M_str + 1.0)
    Ds = -0.5 * abs(alpha_s) * xs_sym  # strictly inside (alpha/2, 0)
    K_str = np.zeros((M_str, M_str))
    for m in range(M_str):
        K_str[m, m] = 2.0 * alpha_s / (Ds[m]**3 * (2.0 * Ds[m] - alpha_s))
        for n in range(m + 1, M_str):
            val = 2.0 * alpha_s * (Ds[m] + Ds[n]) / (Ds[m]**2 * Ds[n]**2 * (Ds[m] + Ds[n] - alpha_s))
            K_str[m, n] = val
            K_str[n, m] = val
    assert np.all(K_str > 0.0)  # all repulsive inside straddling window!
    d_str = np.diag(K_str)
    R_str = K_str / np.sqrt(np.outer(d_str, d_str))
    np.fill_diagonal(R_str, 0.0)
    # Check exact duality R(x_m, x_n) * R(1-x_m, 1-x_n) == 4
    duality_err = 0.0
    for m in range(M_str):
        for n in range(m + 1, M_str):
            duality_err = max(duality_err, abs(R_str[m, n] * R_str[M_str - 1 - m, M_str - 1 - n] - 4.0))
    assert duality_err < 1e-12
    R_bar_str = float(np.sum(R_str) / M_str)
    min_nn_str = min(R_str[m, m + 1] for m in range(M_str - 1))
    # Verify worst-case edge-bunched comb (u_m = 1 - x_m = m * 1e-4 for m=1..M_str) approaches 8 - 2*pi
    us_edge = np.arange(1, M_str + 1) * 1e-4
    xs_edge = 1.0 - us_edge
    R_edge_sum = 0.0
    for m in range(M_str):
        for n in range(M_str):
            if m != n:
                x, y = xs_edge[m], xs_edge[n]
                R_edge_sum += ((x + y) / math.sqrt(x * y)) * math.sqrt((1.0 - x) * (1.0 - y)) / (1.0 - 0.5 * (x + y))
    R_bar_edge = R_edge_sum / M_str
    asymptotic_const = 8.0 - 2.0 * np.pi
    print(f"[3.4] Straddling regime (M={M_str}): all K_mn > 0; exact duality max|R(x,y)R(1-x,1-y)-4| = {duality_err:.2e};")
    print(f"      Symmetric comb R_bar/(M-1) = {R_bar_str/(M_str-1):.4f} >= 2.0; min R_(m,m+1) = {min_nn_str:.4f} >= 4*sqrt(2)/3 = {4*math.sqrt(2)/3:.4f};")
    print(f"      Worst-case edge-bunched comb R_bar/(M-1) = {R_bar_edge/(M_str-1):.4f} (asymptotic 8-2pi = {asymptotic_const:.4f})")
    assert R_bar_str >= 2.0 * (M_str - 1) - 1e-12
    assert min_nn_str >= 4.0 * math.sqrt(2.0) / 3.0 - 1e-12
    assert abs(R_bar_edge / (M_str - 1) - asymptotic_const) < 0.05

    # 3.4b Dispersive TLA Purcell-loss / cooperativity bound: |K_mm^TLA| / kappa_eff <= (sqrt(C)/2) * eps^2
    for _ in range(200):
        g_c = rng.uniform(0.5, 10.0)
        k0_c = rng.uniform(0.01, 2.0)
        gq_c = rng.uniform(0.01, 2.0)
        eps_c = rng.uniform(0.02, 0.4)
        C_val = 4.0 * g_c**2 / (k0_c * gq_c)
        K_mm_c = 2.0 * g_c * (eps_c**3)
        k_eff_c = k0_c + (eps_c**2) * gq_c
        assert K_mm_c / k_eff_c <= 0.5 * math.sqrt(C_val) * (eps_c**2) + 1e-12
    # Exact equality attainment when k0_c == eps^2 * gq_c
    g_eq, gq_eq, eps_eq = 5.0, 1.0, 0.2
    k0_eq = (eps_eq**2) * gq_eq
    C_eq = 4.0 * g_eq**2 / (k0_eq * gq_eq)
    assert abs((2.0 * g_eq * eps_eq**3) / (k0_eq + eps_eq**2 * gq_eq) - 0.5 * math.sqrt(C_eq) * eps_eq**2) < 1e-12

    # 3.5 Published platform quantitative benchmarks (verbatim parameters from downloaded papers)
    # (a) Englebert et al. (2023) [arXiv:2112.10756]
    L_eng = 64.0
    fsr_eng = 3.12e6
    t_R_eng = 1.0 / fsr_eng
    lam_eng = 1550.12e-9
    w0_eng = 2.0 * np.pi * C_LIGHT / lam_eng
    gamma_eng = 1e-3  # W^-1 m^-1
    beta2_eng = -20e-27
    Lam_e = 0.05
    g0_eng = HBAR * w0_eng * gamma_eng * L_eng / (t_R_eng**2)  # rad/s
    kappa_eng = Lam_e / t_R_eng  # rad/s
    Theta_eng = 0.5 * abs(beta2_eng) * (0.5 * L_eng) * (2.0 * np.pi * fsr_eng)**2
    # (b) Xie et al. (2026) [arXiv:2602.13736]
    fsr_xie = 7.33e6           # Hz
    M_xie = 33                 # modes 576..608
    T1_xie = 29.1e-6           # s
    kappa0_xie_hz = 1.0 / (2.0 * np.pi * T1_xie)  # Hz
    F_xie = fsr_xie / kappa0_xie_hz
    g_max_xie = 7.4e6          # Hz (gmon tunable coupler)
    # Static dispersive transmon benchmark (representative alpha/2pi = -200 MHz, Delta_0 = 3*g_max_xie):
    alpha_rep = -200e6         # Hz
    Delta_0 = 3.0 * g_max_xie  # 22.2 MHz
    D_xie = Delta_0 + np.arange(M_xie) * fsr_xie
    K_self_xie = 2.0 * (g_max_xie**4) * alpha_rep / (D_xie**3 * (2.0 * D_xie - alpha_rep))
    disorder_xie = abs(K_self_xie[0] / K_self_xie[-1])
    K_edge_over_k0 = abs(K_self_xie[-1]) / kappa0_xie_hz
    # (c) Lee et al. (2020) [arXiv:1908.10329] FSR combined with Xie et al. coaxial T1:
    fsr_lee = 155.52e6         # Hz
    F_lee_xie = fsr_lee / kappa0_xie_hz
    print(f"[3.5] Verbatim platform benchmarks:")
    print(f"      Englebert et al. (2023): g0/2pi = {g0_eng/(2*np.pi):.3e} Hz, kappa/2pi = {kappa_eng/(2*np.pi)/1e3:.2f} kHz, "
          f"g0/kappa = {g0_eng/kappa_eng:.2e}, Theta = {Theta_eng:.2e} rad")
    print(f"      Xie et al. (2026): FSR = {fsr_xie/1e6:.2f} MHz, M = {M_xie}, kappa0/2pi = {kappa0_xie_hz/1e3:.2f} kHz, F = {F_xie:.1f}")
    print(f"        Static dispersive transmon (alpha/2pi=-200 MHz, D0=3g_max): |K_00|/2pi = {abs(K_self_xie[0])/1e6:.2f} MHz, "
          f"|K_32,32|/2pi = {abs(K_self_xie[-1])/1e3:.3f} kHz ({disorder_xie:.0f}x disorder, |K_32,32|/kappa0 = {K_edge_over_k0:.4f}, R_bar >= {2*(M_xie-1)})")
    print(f"      Lee et al. (2020) FSR (155.52 MHz) + Xie et al. T1 (29.1 us): F = {F_lee_xie:.1f}")
    assert abs(F_xie - 1340.2) < 1.0
    assert disorder_xie > 4.5e3 and K_edge_over_k0 < 0.02
    print()


# =============================================================================
# THEOREM 4: Constructive Escape Route — Exact Complex-Analytic Telescoping
#            Cancellation in Floquet-Trotterized Equidistant Frequency Combs
# =============================================================================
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
                H[idx, n_g + m] = math.sqrt(2.0) * gs[m]
                H[n_g + m, idx] = math.sqrt(2.0) * gs[m]
            else:
                H[idx, n_g + n] = gs[m]; H[n_g + n, idx] = gs[m]
                H[idx, n_g + m] = gs[n]; H[n_g + m, idx] = gs[n]
        for m in range(M):
            H[n_g + m, n_g + m] = wq + omegas[m]
        if not is_tla:
            H[n_g + M, n_g + M] = 2.0 * wq + alpha
            for m in range(M):
                H[n_g + m, n_g + M] = math.sqrt(2.0) * gs[m]
                H[n_g + M, n_g + m] = math.sqrt(2.0) * gs[m]
        evals, evecs = linalg.eigh(H)
        overlaps = np.sum(np.abs(evecs[:n_g, :])**2, axis=0)
        g_idx = np.argsort(overlaps)[-n_g:]
        V_P = evecs[:n_g, g_idx]
        S = V_P.T @ V_P
        sv, su = linalg.eigh(S)
        U_pol = V_P @ (su @ np.diag(1.0 / np.sqrt(sv)) @ su.T)
        H_eff = U_pol @ np.diag(evals[g_idx]) @ U_pol.T

        H1 = np.zeros((M + 1, M + 1), dtype=float)
        for m in range(M):
            H1[m, m] = omegas[m]; H1[m, M] = gs[m]; H1[M, m] = gs[m]
        H1[M, M] = wq
        e1, v1 = linalg.eigh(H1)
        ov1 = np.sum(np.abs(v1[:M, :])**2, axis=0)
        g1_idx = np.argsort(ov1)[-M:]
        V1 = v1[:M, g1_idx]
        S1 = V1.T @ V1
        s1v, s1u = linalg.eigh(S1)
        U1 = V1 @ (s1u @ np.diag(1.0 / np.sqrt(s1v)) @ s1u.T)
        H1_eff = U1 @ np.diag(e1[g1_idx]) @ U1.T
        d1, W1 = linalg.eigh(H1_eff)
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
    omegas4 = np.array([0.0, 1.0, 2.0, 3.0])  # shifted frame: zero float64 conditioning loss!
    g_pert = 3e-3
    r_test = 0.25
    wq4 = 1.0 + r_test
    gs4 = np.full(M4, g_pert)

    # Check TLA
    g_states4, Hint_tla = get_sw_dressed(omegas4, wq4, gs4, is_tla=True)
    max_rel_tla = 0.0
    for i, (m, n) in enumerate(g_states4):
        for j, (p, q) in enumerate(g_states4):
            if m + n == p + q:
                Dm, Dn, Dp, Dq = omegas4[m] - wq4, omegas4[n] - wq4, omegas4[p] - wq4, omegas4[q] - wq4
                c_mn = math.sqrt(2.0) if m == n else 2.0
                c_pq = math.sqrt(2.0) if p == q else 2.0
                pred = -0.5 * c_mn * c_pq * (Dm + Dn) / (Dp * Dq * Dm * Dn)
                rel = abs(Hint_tla[j, i] / g_pert**4 - pred) / abs(pred)
                max_rel_tla = max(max_rel_tla, rel)

    # Check 3-level (alpha = -20*Omega)
    alpha4 = -20.0
    _, Hint_3 = get_sw_dressed(omegas4, wq4, gs4, is_tla=False, alpha=alpha4)
    max_rel_3 = 0.0
    for i, (m, n) in enumerate(g_states4):
        for j, (p, q) in enumerate(g_states4):
            if m + n == p + q:
                Dm, Dn, Dp, Dq = omegas4[m] - wq4, omegas4[n] - wq4, omegas4[p] - wq4, omegas4[q] - wq4
                c_mn = math.sqrt(2.0) if m == n else 2.0
                c_pq = math.sqrt(2.0) if p == q else 2.0
                pred = +0.5 * c_mn * c_pq * alpha4 * (Dm + Dn) / (Dp * Dq * Dm * Dn * (Dm + Dn - alpha4))
                rel = abs(Hint_3[j, i] / g_pert**4 - pred) / abs(pred)
                max_rel_3 = max(max_rel_3, rel)

    assert max_rel_tla < 1e-3 and max_rel_3 < 1e-3
    print(f"[4.1] Exact 4th-order resonant 2-photon SW Hamiltonian (ALL diag + FWM, shifted-frame ED):")
    print(f"      TLA max rel err = {max_rel_tla:.2e}, 3-level (alpha=-20*Omega) max rel err = {max_rel_3:.2e}")

    # 4.2 Exact residue sum cancellation for TLA & finite-alpha residual scaling
    s_big = np.arange(-1000, 1001)
    S_self_exact = 2.0 * np.pi**3 * np.cos(np.pi * r_test) / (np.sin(np.pi * r_test)**3)
    self_num = float(np.sum(-2.0 / (0 - s_big - r_test)**3))
    assert abs(self_num - S_self_exact) < 1e-8
    for (p, q, m, n) in [(0, 1, 0, 1), (0, 2, 0, 2), (0, 5, 0, 5), (1, 1, 0, 2), (1, 2, 0, 3), (2, 3, 0, 5)]:
        Dp, Dq, Dm, Dn = p - s_big - r_test, q - s_big - r_test, m - s_big - r_test, n - s_big - r_test
        val = float(np.sum(-(Dm + Dn) / (Dp * Dq * Dm * Dn)))
        assert abs(val) < 1e-7, f"Non-zero TLA residue sum for {(p,q,m,n)}: {val}"

    # Finite-alpha residual check at Xie et al. ratio alpha/Omega = -200/7.33
    alpha_xie_ratio = -200.0 / 7.33
    Dm0 = 0 - s_big - r_test
    Dn1 = 1 - s_big - r_test
    K_self_3 = float(np.sum(2.0 * alpha_xie_ratio / (Dm0**3 * (2.0 * Dm0 - alpha_xie_ratio))))
    K_xk1_3 = float(np.sum(2.0 * alpha_xie_ratio * (Dm0 + Dn1) / (Dm0**2 * Dn1**2 * (Dm0 + Dn1 - alpha_xie_ratio))))
    # Degenerate FWM (1,1;0,2)
    Dp1, Dq1, Dm0_, Dn2 = 1 - s_big - r_test, 1 - s_big - r_test, 0 - s_big - r_test, 2 - s_big - r_test
    K_fwm_deg = float(np.sum(math.sqrt(2.0) * alpha_xie_ratio * (Dm0_ + Dn2) / (Dp1 * Dq1 * Dm0_ * Dn2 * (Dm0_ + Dn2 - alpha_xie_ratio))))
    pred_xk_ratio = (2.0 / np.pi) * np.tan(np.pi * r_test) / abs(alpha_xie_ratio)
    assert abs(K_xk1_3 / K_self_3 - pred_xk_ratio) / pred_xk_ratio < 0.08
    assert abs(K_fwm_deg / K_self_3) < 1e-3  # O(Omega^2 / alpha^2)!
    print(f"[4.2] Exact residue cancellation verified: Self-Kerr sum = {S_self_exact:.6f}, all TLA Cross-Kerr & FWM < 1e-7")
    print(f"      Finite-alpha (alpha/Omega = {alpha_xie_ratio:.2f}, r=0.25): Cross-Kerr/U = +{K_xk1_3/K_self_3:.5f} "
          f"(analytic (2/pi)tan(pi*r)*Omega/|alpha| = {pred_xk_ratio:.5f}), FWM/U = {K_fwm_deg/K_self_3:+.5f} (O(Omega^2/alpha^2)!)")

    # 4.3 Exact optimization of f(r) = 2*pi^3 * r^4 * cos(pi*r) / sin^3(pi*r) & Purcell gain h(r) = pi*r^2*cot(pi*r)
    def f_r(rv):
        return 2.0 * np.pi**3 * rv**4 * np.cos(np.pi * rv) / (np.sin(np.pi * rv)**3)

    def h_r(rv):
        return np.pi * rv**2 / np.tan(np.pi * rv)

    # Solve exact transcendental derivative equations via brentq to machine precision:
    # f'(r) = 0  <=>  4/(pi*r) - tan(pi*r) - 3*cot(pi*r) = 0
    # h'(r) = 0  <=>  2/(pi*r) - sec^2(pi*r)/tan(pi*r) = 0  <=>  sin(2*pi*r) = pi*r  (wait: d/dr(r^2 cot(pi r)) = 2r cot - pi r^2 csc^2 = 0 <=> sin(2 pi r) = pi r * ... check!)
    # Wait: 2*r*cos(pi*r)/sin(pi*r) = pi*r^2/sin^2(pi*r)  <=>  2*sin(pi*r)*cos(pi*r) = pi*r  <=>  sin(2*pi*r) = pi*r !!
    r_star = float(optimize.brentq(
        lambda x: 4.0 / (np.pi * x) - np.tan(np.pi * x) - 3.0 / np.tan(np.pi * x),
        0.1, 0.49, xtol=1e-14, rtol=1e-14
    ))
    f_star = float(f_r(r_star))
    assert abs(4.0 / (np.pi * r_star) - (np.tan(np.pi * r_star) + 3.0 / np.tan(np.pi * r_star))) < 1e-12
    res_f = optimize.minimize_scalar(lambda x: -f_r(x), bounds=(1e-4, 0.4999), method="bounded", options={"xatol": 1e-12})
    assert abs(f_star - f_r(res_f.x)) < 1e-12

    r_P_star = float(optimize.brentq(
        lambda x: np.sin(2.0 * np.pi * x) - np.pi * x,
        0.1, 0.49, xtol=1e-14, rtol=1e-14
    ))
    h_P_star = float(h_r(r_P_star))
    assert abs(np.sin(2.0 * np.pi * r_P_star) - np.pi * r_P_star) < 1e-12
    res_h = optimize.minimize_scalar(lambda x: -h_r(x), bounds=(1e-4, 0.4999), method="bounded", options={"xatol": 1e-12})
    assert abs(h_P_star - h_r(res_h.x)) < 1e-12
    c_F = 1.0 / f_star          # 1.670408...
    c_P = 1.0 / (2.0 * h_P_star)  # 2.433855...

    # Finite-pad O(1/P^2) telescoping bound check for M = 15 at r = r_star
    M_pad = 15
    S_star = 2.0 * np.pi**3 * np.cos(np.pi * r_star) / (np.sin(np.pi * r_star)**3)
    for P in [2, 3, 4, 6]:
        s_p = np.arange(-P, M_pad + P)
        max_xk_p = 0.0
        for m in range(M_pad):
            for n in range(m + 1, M_pad):
                Dm = m - s_p - r_star
                Dn = n - s_p - r_star
                max_xk_p = max(max_xk_p, abs(float(np.sum(-2.0 * (Dm + Dn) / (Dm**2 * Dn**2)))))
        bound_p = (2.0 / (P + r_star)**2) / S_star
        assert max_xk_p / S_star <= bound_p + 1e-12
    print(f"[4.3] Exact optimal offset r* = {r_star:.6f}, f(r*) = {f_star:.6f} => F > {c_F:.4f} * M_tot / (eta_4 * eps^4)")
    print(f"      Purcell optimum r_P* = {r_P_star:.6f}, h(r_P*) = {h_P_star:.6f} => Omega/gamma_q > {c_P:.4f} * (eta_2/eta_4) / eps^2")
    # Benchmark numbers at eps=0.25, eta_4=0.85:
    F_per_M_bench = c_F / (0.85 * 0.25**4)
    F_xie = 7.33e6 / (1.0 / (2.0 * np.pi * 29.1e-6))
    F_lee_xie = 155.52e6 / (1.0 / (2.0 * np.pi * 29.1e-6))
    print(f"      At eps=0.25, eta_4=0.85: F/M_tot > {F_per_M_bench:.1f} -> Xie et al. (F={F_xie:.1f}) short by "
          f"{15*F_per_M_bench/F_xie:.2f}x for M_tot=15; Lee-FSR + Xie-T1 (F={F_lee_xie:.1f}) clears up to M_tot={int(F_lee_xie/F_per_M_bench)}!")

    # 4.4 Full time-dependent Strang-Trotter Floquet unitary simulation (M=4 equidistant modes + 1 emitter + hopping J)
    M = 4
    Omega = 1.0
    r = 0.25
    g_max = 0.04  # eps = g_max / (r * Omega) = 0.16
    pad = 6
    slots = np.arange(-pad, M + pad)
    M_tot = len(slots)
    tau_r = 8.0 * 2.0 * np.pi
    tau_hold = 24.0 * 2.0 * np.pi
    tau = 2.0 * tau_r + tau_hold
    T_F = M_tot * tau
    w4_avg = (tau_hold + 2.0 * tau_r * (35.0 / 128.0)) / tau
    U_est = w4_avg * (2.0 * g_max**4 / (M_tot * Omega**3)) * np.pi**3 * np.cos(np.pi * r) / (np.sin(np.pi * r)**3)
    J_hop = 0.25 * U_est

    g_states = [(m, n) for m in range(M) for n in range(m, M)]
    n_g = len(g_states)
    idx_map = {st: i for i, st in enumerate(g_states)}
    same_idx = [i for i, st in enumerate(g_states) if st[0] == st[1]]

    def build_H_full(wq, g_val, is_tla=True, alpha=-1e9):
        d = n_g + M + (0 if is_tla else 1)
        H = np.zeros((d, d), dtype=float)
        for idx, (m, n) in enumerate(g_states):
            H[idx, idx] = (m + n) * Omega
            if m == n:
                H[idx, n_g + m] = math.sqrt(2.0) * g_val; H[n_g + m, idx] = math.sqrt(2.0) * g_val
            else:
                H[idx, n_g + n] = g_val; H[n_g + n, idx] = g_val
                H[idx, n_g + m] = g_val; H[n_g + m, idx] = g_val
        for m in range(M):
            H[n_g + m, n_g + m] = wq + m * Omega
        if not is_tla:
            H[n_g + M, n_g + M] = 2.0 * wq + alpha
            for m in range(M):
                H[n_g + m, n_g + M] = math.sqrt(2.0) * g_val
                H[n_g + M, n_g + m] = math.sqrt(2.0) * g_val
        return H

    def run_slot(wq, is_tla=True, alpha=-1e9, n_ramp=60):
        H0 = build_H_full(wq, 0.0, is_tla, alpha)
        Hc = build_H_full(wq, 1.0, is_tla, alpha) - H0
        d = H0.shape[0]
        dt_r = tau_r / n_ramp
        U_up = np.eye(d, dtype=complex)
        for k in range(n_ramp):
            w = 0.5 * (1.0 - math.cos(math.pi * (k + 0.5) * dt_r / tau_r))
            U_up = linalg.expm(-1j * (H0 + g_max * w * Hc) * dt_r) @ U_up
        U_hold = linalg.expm(-1j * (H0 + g_max * Hc) * tau_hold)
        U = U_up.T @ U_hold @ U_up  # exact by time-reversal symmetry of real symmetric H(t)
        U2_g = np.diag(np.exp(1j * np.diag(H0)[:n_g] * tau)) @ U[:n_g, :n_g]

        H1_0 = np.diag([m * Omega for m in range(M)] + [wq])
        H1_c = np.zeros((M + 1, M + 1)); H1_c[:M, M] = 1.0; H1_c[M, :M] = 1.0
        U1_up = np.eye(M + 1, dtype=complex)
        for k in range(n_ramp):
            w = 0.5 * (1.0 - math.cos(math.pi * (k + 0.5) * dt_r / tau_r))
            U1_up = linalg.expm(-1j * (H1_0 + g_max * w * H1_c) * dt_r) @ U1_up
        U1_hold = linalg.expm(-1j * (H1_0 + g_max * H1_c) * tau_hold)
        U1 = U1_up.T @ U1_hold @ U1_up
        U1_g = np.diag(np.exp(1j * np.diag(H1_0)[:M] * tau)) @ U1[:M, :M]
        return U2_g, U1_g

    H_hop = np.zeros((n_g, n_g), dtype=complex)
    for i, (m, n) in enumerate(g_states):
        for m_from in range(M):
            for m_to in (m_from - 1, m_from + 1):
                if 0 <= m_to < M:
                    occ = [0] * M; occ[m] += 1; occ[n] += 1
                    if occ[m_from] == 0:
                        continue
                    amp = math.sqrt(occ[m_from]); occ[m_from] -= 1
                    occ[m_to] += 1; amp *= math.sqrt(occ[m_to])
                    modes = [im for im, c in enumerate(occ) for _ in range(c)]
                    H_hop[idx_map[(modes[0], modes[1])], i] += -J_hop * amp
    U_h2 = linalg.expm(-1j * H_hop * (0.5 * T_F))
    n_cycles = int(round((np.pi / (2.0 * J_hop)) / T_F))
    U_free = linalg.expm(-1j * H_hop * (n_cycles * T_F))
    idx12 = idx_map[(1, 2)]
    ps_free = float(np.sum(np.abs(U_free[:, idx12][same_idx])**2))

    print(f"[4.4] Full time-dependent Strang-Trotter Floquet unitary (M=4, eps=0.16, J=0.25*U_est, {n_cycles} cycles, t=pi/2J):")
    for label, is_tla, alpha in [
        ("Exact TLA", True, -1e9),
        ("Realistic Transmon (alpha/Omega=-200/7.33)", False, -200.0 / 7.33),
    ]:
        U_sw = np.eye(n_g, dtype=complex)
        U1_sw = np.eye(M, dtype=complex)
        max_leak = 0.0
        for s in slots:
            u2, u1 = run_slot((s + r) * Omega, is_tla, alpha)
            leak = 1.0 - float(np.min(linalg.svd(u2, compute_uv=False)))**2
            max_leak = max(max_leak, leak)
            U_sw = u2 @ U_sw
            U1_sw = u1 @ U1_sw
        # Single-scalar EOM modulation frequency calibration from 1-photon spectrum
        H1_eff = (1j / T_F) * linalg.logm(U1_sw)
        slope_ex, _ = np.polyfit(np.arange(M, dtype=float), np.real(np.diag(H1_eff)), 1)
        tilt_corr = np.diag([np.exp(1j * (m + n) * slope_ex * T_F) for (m, n) in g_states])
        U_F = U_h2 @ (tilt_corr @ U_sw) @ U_h2
        H_F = (1j / T_F) * linalg.logm(U_F)

        d_self = np.array([np.real(H_F[i, i]) for i, st in enumerate(g_states) if st[0] == st[1]])
        d_cross = np.array([np.real(H_F[i, i]) for i, st in enumerate(g_states) if st[0] < st[1]])
        shift2 = float(np.mean(d_cross))
        U_meas = float(np.mean(d_self) - shift2)
        H_BH_id = H_hop.copy()
        for i, (m, n) in enumerate(g_states):
            H_BH_id[i, i] += shift2 + (U_meas if m == n else 0.0)
        op_err = float(linalg.norm(H_F - H_BH_id, 2) / U_meas)
        max_xk_rel = float(np.max(np.abs(d_cross - shift2)) / U_meas)

        U_many_F = np.linalg.matrix_power(U_F, n_cycles)
        U_many_BH = linalg.expm(-1j * H_BH_id * (n_cycles * T_F))
        fid_01 = float(abs(np.vdot(U_many_BH[:, idx_map[(0, 1)]], U_many_F[:, idx_map[(0, 1)]]))**2)
        fid_12 = float(abs(np.vdot(U_many_BH[:, idx12], U_many_F[:, idx12]))**2)
        fid_11 = float(abs(np.vdot(U_many_BH[:, idx_map[(1, 1)]], U_many_F[:, idx_map[(1, 1)]]))**2)
        ps_BH = float(np.sum(np.abs(U_many_BH[:, idx12][same_idx])**2))
        ps_F = float(np.sum(np.abs(U_many_F[:, idx12][same_idx])**2))
        print(f"      {label}: U_meas/U_est = {U_meas/U_est:.4f}, max_leak = {max_leak:.2e}, max|xk|/U = {max_xk_rel:.4f}, ||H_F-H_BH||_op/U = {op_err:.4f}")
        print(f"        Fidelities at t=pi/2J: |0,1>={fid_01:.4f}, |1,2>={fid_12:.4f}, |1,1>={fid_11:.4f}; "
              f"P_same(|1,2>): Free={ps_free:.4f}, BH={ps_BH:.4f}, Floquet={ps_F:.4f} ({ps_free/ps_F:.1f}x blockade!)")
        assert op_err < 0.08
        assert max_xk_rel < 0.04
        assert min(fid_01, fid_12, fid_11) > 0.91
        assert ps_free / ps_F > 11.0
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
