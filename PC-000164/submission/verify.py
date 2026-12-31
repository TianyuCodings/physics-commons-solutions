#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-000164 (PC-164):
  "Experimental identification of light glueballs in QCD"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. No network calls. No external files.

Verifies:
  1. Exact algebraic theorems (Theorems 1, 2, 3) on synthetic random matrices:
     - Theorem 1: N x N Hermitian spectral-variance identity, Popoviciu, Bhatia-Davis,
                  and N = 3 exact middle-state f_2 identity (linear M and quadratic M^2).
     - Theorem 2: N x N Non-Hermitian complex-pole trace identity & upper bound for
                  H_eff = M - (i/2) Gamma (Gamma >= 0) and S_eff = M^2 - i Sigma (Sigma >= 0).
     - Theorem 3: Orthogonal/unitary Parseval radiative sum rule.
  2. Scalar lattice QCD mixing inputs and systematic spread:
     - Gui et al. (2026, arXiv:2607.17294): single-spacing N_f=1 strange-sea model-dependent
       |x_s| = 231(14) MeV and two-state overlap-ratio extraction |x_s^ovlp| = 233.1(25.8) MeV
       (NOT model-independent: still relies on two-state truncation, diagonal-overlap ansatz,
       N_f=1 sea, single a_s ~ 0.148 fm, single volume), plus SU(3) & (kappa, rho) scaling.
     - Lee & Weingarten (2000, arXiv:hep-lat/9910008): quenched continuum E(mu_s) = 43(31) MeV
       with r = E(mu_n)/E(mu_s) = 1.198(72) => X_G^LW = 84.6 +- 61.1 MeV (approx 85 MeV),
       plus coarse beta=5.70 check and McNeile & Michael (2001, hep-lat/0010019) clover check.
     - Independent N_f=3 HadSpec check (Woss et al., arXiv:2009.10034 Table II).
  3. Conditional three-state scalar mixing bounds (Hermitian & non-Hermitian, linear M &
     quadratic M^2), direct SLSQP confirmation of non-Hermitian bound sharpness, audit of
     published 3-state models (2000-2024), explicit quenched-continuum compatibility check
     (showing 84.6 +- 61.1 MeV is allowed by every 3-state bound), explicit m_f0(1370) = 1200 MeV
     check (Hermitian bound 266.5 MeV > 231 MeV one-flavor scale), full PDG 2024 BW and
     T-matrix pole uncertainty propagation (200,000-sample MC), and (kappa, rho) survival maps.
  4. Conditional audit of Klempt & Sarantsev (arXiv:2112.04348) multi-nonet fragmentation
     with explicit (kappa, rho) and quenched-continuum sensitivity, exact Law-of-Total-Variance
     sub-GeV shift, and Convex-LP bounds across all 10 observed scalars f_0(500)-f_0(2330).
  5. Parseval radiative J/psi -> gamma f_0 sum rule using updated 2024 continuum quenched
     lattice B(J/psi -> gamma G_0++) = 6.2(9) x 10^-3 (Zou et al., arXiv:2404.01564),
     centered on Sarantsev et al. (arXiv:2103.09680 Table 3 caption) properly matched
     f_0(1710)+f_0(1770) / RPP f_0(1750) sums (2.89 sigma / 1.65 sigma at p=1, showing at
     most mild-to-moderate tension rather than exclusion), plus M_G=1.635 GeV sensitivity,
     diagnostic documentation of the invalid omitted-f_0(1770) sum, doorway moments, and
     Belle (Table 8) / BESIII (Table 3) EM checks.
  6. Quantitative 0++ vs 0-+ contrast on the identical N_f=1 lattice ensemble
     (arXiv:2607.17294 vs arXiv:2612.14556) + N_f=2 light/charm lattice (2205.12541,
     2107.12749), BESIII 2026 4-mode X(2370) sum (arXiv:2607.20366) vs pure-glueball
     lattice (arXiv:1906.03666), updated eta_c-X(2370) consistency with BESIII 2026
     (arXiv:2510.15247) & HPQCD (arXiv:2305.06231), parameter-free Gamma(X->gamma gamma)
     correlation, and exact QED Kroll-Wada Dalitz form-factor discriminator.
"""

import math
import time
import numpy as np
from scipy import integrate
from scipy.optimize import linprog, minimize


def banner(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# SECTION 1: RANDOMIZED NUMERICAL VERIFICATION OF EXACT THEOREMS 1, 2, AND 3
# =============================================================================
def verify_exact_theorems() -> None:
    banner("SECTION 1: EXACT MATHEMATICAL THEOREMS (RANDOMIZED VERIFICATION)")
    rng = np.random.default_rng(20261228)

    # --- Theorem 1: Hermitian spectral-variance identity & inequalities ---
    max_err_mean = 0.0
    max_err_var = 0.0
    max_err_n3_id = 0.0
    for N in [2, 3, 4, 6, 10]:
        for _ in range(100):
            A = rng.normal(size=(N, N))
            H = 0.5 * (A + A.T)
            evals, evecs = np.linalg.eigh(H)
            g = N - 1
            f = evecs[g, :] ** 2
            assert abs(np.sum(f) - 1.0) < 1e-13
            MG = H[g, g]
            XG_sq = float(np.sum(H[:g, g] ** 2))
            mean_lam = float(np.sum(f * evals))
            var_lam = float(np.sum(f * evals**2) - mean_lam**2)

            max_err_mean = max(max_err_mean, abs(MG - mean_lam))
            max_err_var = max(max_err_var, abs(XG_sq - var_lam))

            lmin, lmax = evals[0], evals[-1]
            bd_rhs = (MG - lmin) * (lmax - MG)
            pop_rhs = 0.25 * (lmax - lmin) ** 2 - (MG - 0.5 * (lmin + lmax)) ** 2
            assert abs(bd_rhs - pop_rhs) < 1e-12
            assert XG_sq <= bd_rhs + 1e-12

            if N == 3:
                R = 0.5 * (evals[2] - evals[0])
                lbar = 0.5 * (evals[0] + evals[2])
                d2 = evals[1] - lbar
                f2 = f[1]
                rhs_n3 = (1.0 - f2) * R**2 + f2 * d2**2 - (MG - lbar) ** 2
                max_err_n3_id = max(max_err_n3_id, abs(XG_sq - rhs_n3))
                assert XG_sq <= R**2 - f2 * (R**2 - d2**2) + 1e-12

    print(
        f"Theorem 1 (Hermitian, 500 matrices, N in {{2,3,4,6,10}}): "
        f"max |M_G - E[lam]| = {max_err_mean:.2e}, "
        f"max |X_G^2 - Var[lam]| = {max_err_var:.2e}, "
        f"max |N=3 f_2 id| = {max_err_n3_id:.2e}"
    )
    assert max_err_mean < 1e-12
    assert max_err_var < 1e-12
    assert max_err_n3_id < 1e-12

    # --- Theorem 2: Non-Hermitian complex-pole trace identity & bound ---
    max_err_nh_lin = 0.0
    max_err_nh_quad = 0.0
    for N in [2, 3, 4, 6]:
        for _ in range(100):
            A = rng.normal(size=(N, N))
            M = 0.5 * (A + A.T)
            L = rng.normal(size=(N, N))
            Gamma = L @ L.T
            H_eff = M - 0.5j * Gamma
            z = np.linalg.eigvals(H_eff)
            m_k = np.real(z)
            g_k = -2.0 * np.imag(z)
            assert np.all(g_k >= -1e-11)
            mbar = float(np.mean(m_k))
            g = N - 1
            XG_sq = float(np.sum(M[:g, g] ** 2))
            off_nonG = float(np.sum(np.triu(M[:g, :g], k=1) ** 2))
            diag_var = float(np.sum((np.diag(M) - mbar) ** 2))
            tr_G2 = float(np.trace(Gamma @ Gamma))

            lhs_id = 2.0 * XG_sq + diag_var + 2.0 * off_nonG
            rhs_id = float(np.sum((m_k - mbar) ** 2)) + 0.25 * (tr_G2 - float(np.sum(g_k**2)))
            max_err_nh_lin = max(max_err_nh_lin, abs(lhs_id - rhs_id))

            cross_g = 0.5 * (float(np.sum(g_k)) ** 2 - float(np.sum(g_k**2)))
            bound_lin = 0.5 * float(np.sum((m_k - mbar) ** 2)) + 0.25 * cross_g
            if N == 3:
                bound_lin_tight = (
                    bound_lin
                    - 0.75 * (M[2, 2] - mbar) ** 2
                    - 0.25 * (M[1, 1] - M[0, 0]) ** 2
                    - M[0, 1] ** 2
                    - 0.125 * (float(np.sum(g_k)) ** 2 - tr_G2)
                )
                assert abs(XG_sq - bound_lin_tight) < 1e-11
            assert XG_sq <= bound_lin + 1e-11

            # Quadratic S_eff = M^2 - i Sigma (Sigma >= 0)
            S_eff = M - 1.0j * Gamma
            s_eigs = np.linalg.eigvals(S_eff)
            r_k = np.real(s_eigs)
            sig_k = -np.imag(s_eigs)
            rbar = float(np.mean(r_k))
            lhs_q = 2.0 * XG_sq + float(np.sum((np.diag(M) - rbar) ** 2)) + 2.0 * off_nonG
            rhs_q = float(np.sum((r_k - rbar) ** 2)) + (tr_G2 - float(np.sum(sig_k**2)))
            max_err_nh_quad = max(max_err_nh_quad, abs(lhs_q - rhs_q))
            cross_sig = 0.5 * (float(np.sum(sig_k)) ** 2 - float(np.sum(sig_k**2)))
            bound_q = 0.5 * float(np.sum((r_k - rbar) ** 2)) + cross_sig
            assert XG_sq <= bound_q + 1e-11

    print(
        f"Theorem 2 (Non-Hermitian real-symmetric, 400 matrices, N in {{2,3,4,6}}): "
        f"max |linear trace id| = {max_err_nh_lin:.2e}, "
        f"max |quadratic trace id| = {max_err_nh_quad:.2e}"
    )
    assert max_err_nh_lin < 1e-11
    assert max_err_nh_quad < 1e-11

    # Complex Hermitian extension (M = M^dagger, Gamma = Gamma^dagger >= 0):
    max_err_nh_herm = 0.0
    for N in [2, 3, 4, 6]:
        for _ in range(50):
            A = rng.normal(size=(N, N)) + 1.0j * rng.normal(size=(N, N))
            M = 0.5 * (A + A.conj().T)
            L = rng.normal(size=(N, N)) + 1.0j * rng.normal(size=(N, N))
            Gamma = L @ L.conj().T
            z = np.linalg.eigvals(M - 0.5j * Gamma)
            m_k, g_k = np.real(z), -2.0 * np.imag(z)
            assert np.all(g_k >= -1e-11)
            mbar = float(np.mean(m_k))
            g = N - 1
            XG_sq = float(np.sum(np.abs(M[:g, g]) ** 2))
            off_nonG = float(np.sum(np.abs(np.triu(M[:g, :g], k=1)) ** 2))
            diag_var = float(np.sum((np.real(np.diag(M)) - mbar) ** 2))
            tr_G2 = float(np.real(np.trace(Gamma @ Gamma)))
            lhs_id = 2.0 * XG_sq + diag_var + 2.0 * off_nonG
            rhs_id = float(np.sum((m_k - mbar) ** 2)) + 0.25 * (tr_G2 - float(np.sum(g_k**2)))
            max_err_nh_herm = max(max_err_nh_herm, abs(lhs_id - rhs_id))
            cross_g = 0.5 * (float(np.sum(g_k)) ** 2 - float(np.sum(g_k**2)))
            assert XG_sq <= 0.5 * float(np.sum((m_k - mbar) ** 2)) + 0.25 * cross_g + 1e-11
    print(f"Theorem 2 (Complex Hermitian extension, 200 matrices): max |trace id| = {max_err_nh_herm:.2e}")
    assert max_err_nh_herm < 1e-11

    # --- Theorem 3: Parseval unitarity sum rule ---
    max_err_parseval = 0.0
    for N in [3, 4, 8, 10]:
        for _ in range(100):
            Q, _ = np.linalg.qr(rng.normal(size=(N, N)))
            amp_bare = rng.normal(size=N) + 1.0j * rng.normal(size=N)
            amp_phys = Q @ amp_bare
            lhs = float(np.sum(np.abs(amp_phys) ** 2))
            rhs = float(np.sum(np.abs(amp_bare) ** 2))
            max_err_parseval = max(max_err_parseval, abs(lhs - rhs))
            assert lhs >= abs(amp_bare[-1]) ** 2 - 1e-12
    print(f"Theorem 3 (Parseval sum rule, 400 unitary/orthogonal trials): max err = {max_err_parseval:.2e}")
    assert max_err_parseval < 1e-12


# =============================================================================
# SECTION 2: SCALAR LATTICE MIXING INPUTS (GUI 2026, LEE-WEINGARTEN, HADSPEC)
# =============================================================================
def verify_lattice_inputs() -> dict:
    banner("SECTION 2: SCALAR LATTICE MIXING INPUTS & SYSTEMATIC SPREAD")

    # 2A. Gui, Sun, Chen, Gong, Li, Liu (July 2026, arXiv:2607.17294):
    # Ensemble: 16^3 x 128, beta=2.4, a_t^-1=6.66(5) GeV, xi~5.0, a_s~0.148 fm, N_f=1 strange
    # Table 3 & Sec. 3.1-3.2:
    m1_lat, dm1_lat = 1.296, 0.020       # GeV
    m2_lat, dm2_lat = 1.768, 0.048       # GeV
    th_deg, dth_deg = 40.5, 2.2          # deg (overlap-ratio GEVP in 2-state truncation)
    th_rad, dth_rad = math.radians(th_deg), math.radians(dth_deg)

    # Sec. 3.3 phenomenological connected-ssbar prescription (Table 2: m_ss^(C) = 1.486(2) GeV):
    m_ss_c = 1.486                       # GeV
    xs_phen, dxs_phen = 0.231, 0.014     # GeV (explicitly called model-dependent by Gui et al.)

    m_G_est = m1_lat + m2_lat - m_ss_c
    Delta = m_G_est - m_ss_c
    xs_from_mss = 0.5 * math.sqrt((m2_lat - m1_lat) ** 2 - Delta**2)
    sin_th_phen = math.sqrt(0.5 * (1.0 - Delta / (m2_lat - m1_lat)))
    th_phen_deg = math.degrees(math.asin(sin_th_phen))

    # Two-state overlap-ratio extraction: removes the auxiliary m_ss^(C) assumption,
    # but REMAINS MODEL-DEPENDENT on the 2-state Hermitian truncation, diagonal-overlap
    # ansatz <0|O_X|Y> ~ Z_X delta_{XY}, N_f=1 strange sea, single a_s ~ 0.148 fm, single volume.
    xs_ovlp = 0.5 * (m2_lat - m1_lat) * math.sin(2.0 * th_rad)
    dxs_ovlp = math.sqrt(
        (0.5 * math.sin(2.0 * th_rad)) ** 2 * (dm1_lat**2 + dm2_lat**2)
        + ((m2_lat - m1_lat) * math.cos(2.0 * th_rad) * dth_rad) ** 2
    )
    xs2_ovlp = 0.5 * (m2_lat**2 - m1_lat**2) * math.sin(2.0 * th_rad)
    dxs2_ovlp = math.sqrt(
        (m2_lat * math.sin(2.0 * th_rad) * dm2_lat) ** 2
        + (m1_lat * math.sin(2.0 * th_rad) * dm1_lat) ** 2
        + ((m2_lat**2 - m1_lat**2) * math.cos(2.0 * th_rad) * dth_rad) ** 2
    )

    rng = np.random.default_rng(777)
    m1_s = rng.normal(m1_lat, dm1_lat, 100000)
    m2_s = rng.normal(m2_lat, dm2_lat, 100000)
    th_s = rng.normal(th_rad, dth_rad, 100000)
    xs_mc = 0.5 * (m2_s - m1_s) * np.sin(2.0 * th_s)
    xs2_mc = 0.5 * (m2_s**2 - m1_s**2) * np.sin(2.0 * th_s)

    print(
        f"Gui et al. (2607.17294) Sec. 3.3 check: m_G = {m_G_est:.3f} GeV (paper: 1.578(64)), "
        f"Delta = {Delta*1000:.1f} MeV (paper: 92(64)), |x_s| = {xs_from_mss*1000:.1f} MeV "
        f"(paper: 231(14), model-dependent), |theta| = {th_phen_deg:.1f} deg (paper: 39.4(3.6))"
    )
    print("Two-state overlap-ratio extraction (independent of m_ss^(C), still 2-state model-dependent):")
    print(
        f"  |x_s^ovlp|     = {xs_ovlp*1000:.1f} +- {dxs_ovlp*1000:.1f} MeV "
        f"(MC: {np.mean(xs_mc)*1000:.1f} +- {np.std(xs_mc)*1000:.1f} MeV)"
    )
    print(
        f"  |x_s^(2),ovlp| = {xs2_ovlp:.3f} +- {dxs2_ovlp:.3f} GeV^2 "
        f"(MC: {np.mean(xs2_mc):.3f} +- {np.std(xs2_mc):.3f} GeV^2)"
    )
    print(f"  sin^2(theta)   = {math.sin(th_rad)**2:.3f} +- {abs(math.sin(2*th_rad)*dth_rad):.3f}")

    assert abs(m_G_est - 1.578) < 1e-3
    assert abs(xs_from_mss - 0.2314) < 1e-3
    assert abs(xs_ovlp - 0.2331) < 1e-3
    assert abs(dxs_ovlp - 0.0258) < 1e-3
    assert abs(xs2_ovlp - 0.714) < 2e-3

    # Flavor scaling at kappa=1: X_G(kappa=1, rho) = sqrt(1 + 2 rho^2) |x_s|
    print("\nN_f=2+1 flavor-scaled mixing norm at kappa=1: X_G(1, rho) = sqrt(1 + 2 rho^2) |x_s|:")
    for rho, note in [
        (0.0, "pure chiral suppression"),
        (0.5, "strong suppression"),
        (0.7, "constituent m_l/m_s"),
        (1.0, "SU(3) symmetric"),
        (1.198, "Lee-Weingarten ratio"),
    ]:
        fac = math.sqrt(1.0 + 2.0 * rho**2)
        print(
            f"  rho={rho:5.3f} ({note:23s}): "
            f"X_G(phen) = {fac*xs_phen*1000:5.1f} +- {fac*dxs_phen*1000:4.1f} MeV | "
            f"X_G(ovlp) = {fac*xs_ovlp*1000:5.1f} +- {fac*dxs_ovlp*1000:4.1f} MeV | "
            f"X_G^(2) = {fac*xs2_ovlp:.3f} +- {fac*dxs2_ovlp:.3f} GeV^2"
        )

    # 2B. Quenched continuum lattice mixing (Lee & Weingarten, PRD 61, 014015 (2000), hep-lat/9910008):
    # Sec. V: linear continuum extrapolation (beta=5.93, 6.17, 6.40) gives:
    #   E(mu_s) = 43(31) MeV, r = E(mu_n)/E(mu_s) = 1.198(72)
    # Sec. VI 3x3 Hamiltonian has off-diagonals E(mu_s) and sqrt(2)*r*E(mu_s), so:
    #   X_G = E(mu_s) * sqrt(1 + 2 r^2)
    xs_lw, dxs_lw = 0.043, 0.031          # GeV
    r_lw, dr_lw = 1.198, 0.072
    fac_lw = math.sqrt(1.0 + 2.0 * r_lw**2)
    XG_lw = xs_lw * fac_lw
    dXG_lw = math.hypot(fac_lw * dxs_lw, xs_lw * (2.0 * r_lw / fac_lw) * dr_lw)
    XG_lw_r12 = 0.043 * math.sqrt(1.0 + 2.0 * 1.2**2)
    kappa_lw = xs_lw / xs_phen
    dkappa_lw = kappa_lw * math.hypot(dxs_lw / xs_lw, dxs_phen / xs_phen)

    # Coarse quenched comparisons at beta=5.7:
    hbar_c = 0.1973269804  # GeV fm
    E57_lw = 0.211 * hbar_c / 0.140
    dE57_lw = E57_lw * math.hypot(0.016 / 0.211, 0.004 / 0.140)
    # Lee & Weingarten Sec. VI phenomenological fit: E(mu_s) = 64(13) MeV
    XG_lw_fit = 0.064 * fac_lw
    dXG_lw_fit = math.hypot(fac_lw * 0.013, 0.064 * (2.0 * r_lw / fac_lw) * dr_lw)
    # McNeile & Michael (PRD 63, 114503 (2001), hep-lat/0010019): quenched clover beta=5.7
    # x_00 * r_0 = 0.76(12) (r_0 ~ 0.5 fm) and x_00 * a = 0.26(4) (a^-1 ~ 1.1 GeV)
    x_mm_r0, dx_mm_r0 = 0.76 * hbar_c / 0.5, 0.12 * hbar_c / 0.5
    x_mm_a, dx_mm_a = 0.26 * 1.1, 0.04 * 1.1

    print("\nQuenched continuum & coarse-lattice comparison (Lee-Weingarten 9910008, McNeile-Michael 0010019):")
    print(
        f"  LW quenched continuum: E(mu_s) = {xs_lw*1000:.1f} +- {dxs_lw*1000:.1f} MeV, "
        f"r = x_l/x_s = {r_lw:.3f} +- {dr_lw:.3f} (sqrt(1+2r^2) = {fac_lw:.4f})"
    )
    print(
        f"    => X_G^LW = {XG_lw*1000:.1f} +- {dXG_lw*1000:.1f} MeV "
        f"(at r=1.2 exact: {XG_lw_r12*1000:.1f} MeV; +1sigma edge = {(XG_lw+dXG_lw)*1000:.1f} MeV)"
    )
    print(f"    => effective kappa_LW = E(mu_s)/231 MeV = {kappa_lw:.3f} +- {dkappa_lw:.3f}")
    print(f"  LW coarse beta=5.70 (a=0.140 fm): E(mu_s) = {E57_lw*1000:.1f} +- {dE57_lw*1000:.1f} MeV")
    print(f"  LW phenomenological 3-state fit E(mu_s)=64(13) MeV => X_G = {XG_lw_fit*1000:.1f} +- {dXG_lw_fit*1000:.1f} MeV")
    print(
        f"  McNeile-Michael quenched clover (beta=5.7): x_00(r_0=0.5 fm) = {x_mm_r0*1000:.1f} +- {dx_mm_r0*1000:.1f} MeV "
        f"(a^-1=1.1 GeV: {x_mm_a*1000:.1f} +- {dx_mm_a*1000:.1f} MeV)"
    )
    assert abs(XG_lw - 0.0846) < 5e-4
    assert abs(dXG_lw - 0.0611) < 5e-4
    assert abs(kappa_lw - 0.186) < 2e-3

    # 2C. Independent N_f=3 HadSpec check (Woss et al., arXiv:2009.10034, Table II):
    at_eta8, dat_eta8 = 0.1478, 0.0001
    m_eta8_phys, dm_eta8_phys = 0.688, 0.001
    at_f01, dat_f01 = 0.2007, 0.0018
    m_f01 = m_eta8_phys * (at_f01 / at_eta8)
    dm_f01 = m_f01 * math.hypot(dat_f01 / at_f01, dm_eta8_phys / m_eta8_phys)
    m_f08_est = 1.380
    mG_as, dmG_as = 1.578, 0.064
    X_hadspec = math.sqrt((m_f08_est - m_f01) * (mG_as - m_f01))
    dX_hadspec = X_hadspec * 0.5 * math.hypot(
        dmG_as / (mG_as - m_f01),
        dm_f01 * (1.0 / (m_f08_est - m_f01) + 1.0 / (mG_as - m_f01)),
    )
    print("\nIndependent N_f=3 HadSpec check (2009.10034 Table II, m_q=m_s, finite spacing):")
    print(f"  m(f0^(1)) = {m_f01*1000:.1f} +- {dm_f01*1000:.1f} MeV (Gui et al. quotes 934(8) MeV)")
    print(
        f"  2-state repulsion X(N_f=3, m_q=m_s) = {X_hadspec*1000:.1f} +- {dX_hadspec*1000:.1f} MeV "
        f"(vs sqrt(3)|x_s| = {math.sqrt(3)*xs_phen*1000:.1f} +- {math.sqrt(3)*dxs_phen*1000:.1f} MeV)"
    )
    assert abs(m_f01 - 0.9342) < 0.001
    assert abs(X_hadspec - 0.536) < 0.005

    return {
        "xs_phen": xs_phen, "dxs_phen": dxs_phen,
        "xs_ovlp": xs_ovlp, "dxs_ovlp": dxs_ovlp,
        "xs2_ovlp": xs2_ovlp, "dxs2_ovlp": dxs2_ovlp,
        "XG_lw": XG_lw, "dXG_lw": dXG_lw, "kappa_lw": kappa_lw,
    }


# =============================================================================
# SECTION 3: CONDITIONAL 3-STATE BOUNDS, QUENCHED CHECK, MASS UNCERTAINTY & SLSQP
# =============================================================================
def solve_exact_nonhermitian_sup_3state(masses: np.ndarray, widths: np.ndarray,
                                        n_trials: int = 25) -> tuple:
    """Numerically maximize X_G = sqrt(M_13^2 + M_23^2) over all 3x3 real symmetric
    M and PSD Gamma = L L^T such that eig(M - i/2 Gamma) = masses - i/2 widths."""
    z = masses - 0.5j * widths
    e2_t = z[0] * z[1] + z[1] * z[2] + z[2] * z[0]
    e3_t = z[0] * z[1] * z[2]
    tr_m = float(np.sum(masses))
    tr_g = float(np.sum(widths))

    def unpack(x):
        M11, M22, M12, M13, M23 = x[:5]
        M33 = tr_m - M11 - M22
        M = np.array([[M11, M12, M13], [M12, M22, M23], [M13, M23, M33]])
        L = np.zeros((3, 3))
        L[0, 0], L[1, 0], L[1, 1], L[2, 0], L[2, 1], L[2, 2] = x[5:11]
        nf = float(np.sum(L**2))
        G = np.zeros((3, 3)) if nf < 1e-14 else (L @ L.T) * (tr_g / nf)
        return M, G

    def eq_con(x):
        M, G = unpack(x)
        H = M - 0.5j * G
        e2 = (
            H[0, 0] * H[1, 1] + H[1, 1] * H[2, 2] + H[2, 2] * H[0, 0]
            - H[0, 1] ** 2 - H[1, 2] ** 2 - H[0, 2] ** 2
        )
        e3 = np.linalg.det(H)
        return np.array([np.real(e2 - e2_t), np.imag(e2 - e2_t),
                         np.real(e3 - e3_t), np.imag(e3 - e3_t)])

    best_xg = 0.0
    best_err = 1.0
    rng = np.random.default_rng(314159)
    for _ in range(n_trials):
        x0 = np.zeros(11)
        x0[:2] = masses[:2] + rng.normal(0.0, 0.08, 2)
        x0[2:5] = rng.normal(0.0, 0.22, 3)
        x0[5:11] = rng.normal(0.0, 0.5, 6)
        res = minimize(
            lambda x: -(x[3] ** 2 + x[4] ** 2),
            x0,
            method="SLSQP",
            constraints={"type": "eq", "fun": eq_con},
            options={"ftol": 1e-11, "maxiter": 400},
        )
        if np.linalg.norm(eq_con(res.x)) < 1e-6:
            xg = math.hypot(res.x[3], res.x[4])
            if xg > best_xg:
                M, G = unpack(res.x)
                eigs = np.linalg.eigvals(M - 0.5j * G)
                eigs = eigs[np.argsort(np.real(eigs))]
                best_err = float(np.max(np.abs(eigs - z)))
                best_xg = xg
    return best_xg, best_err


def solve_exact_nonhermitian_sup_3state_quad(masses: np.ndarray, widths: np.ndarray,
                                             n_trials: int = 25) -> tuple:
    """Numerically maximize X_G^(2) = sqrt((M^2)_13^2 + (M^2)_23^2) over all 3x3 real symmetric
    M^2 and PSD Sigma = L L^T such that eig(M^2 - i Sigma) = (masses - i/2 widths)^2."""
    s = (masses - 0.5j * widths) ** 2
    r_k = np.real(s)
    sig_k = -np.imag(s)
    e2_t = s[0] * s[1] + s[1] * s[2] + s[2] * s[0]
    e3_t = s[0] * s[1] * s[2]
    tr_r = float(np.sum(r_k))
    tr_sig = float(np.sum(sig_k))

    def unpack(x):
        A11, A22, A12, A13, A23 = x[:5]
        A33 = tr_r - A11 - A22
        A = np.array([[A11, A12, A13], [A12, A22, A23], [A13, A23, A33]])
        L = np.zeros((3, 3))
        L[0, 0], L[1, 0], L[1, 1], L[2, 0], L[2, 1], L[2, 2] = x[5:11]
        nf = float(np.sum(L**2))
        Sig = np.zeros((3, 3)) if nf < 1e-14 else (L @ L.T) * (tr_sig / nf)
        return A, Sig

    def eq_con(x):
        A, Sig = unpack(x)
        S = A - 1.0j * Sig
        e2 = (
            S[0, 0] * S[1, 1] + S[1, 1] * S[2, 2] + S[2, 2] * S[0, 0]
            - S[0, 1] ** 2 - S[1, 2] ** 2 - S[0, 2] ** 2
        )
        e3 = np.linalg.det(S)
        return np.array([np.real(e2 - e2_t), np.imag(e2 - e2_t),
                         np.real(e3 - e3_t), np.imag(e3 - e3_t)])

    best_xg2 = 0.0
    best_err = 1.0
    rng = np.random.default_rng(271828)
    for _ in range(n_trials):
        x0 = np.zeros(11)
        x0[:2] = r_k[:2] + rng.normal(0.0, 0.25, 2)
        x0[2:5] = rng.normal(0.0, 0.65, 3)
        x0[5:11] = rng.normal(0.0, 0.5, 6)
        res = minimize(
            lambda x: -(x[3] ** 2 + x[4] ** 2),
            x0,
            method="SLSQP",
            constraints={"type": "eq", "fun": eq_con},
            options={"ftol": 1e-11, "maxiter": 400},
        )
        if np.linalg.norm(eq_con(res.x)) < 1e-6:
            xg2 = math.hypot(res.x[3], res.x[4])
            if xg2 > best_xg2:
                A, Sig = unpack(res.x)
                eigs = np.linalg.eigvals(A - 1.0j * Sig)
                eigs = eigs[np.argsort(np.real(eigs))]
                best_err = float(np.max(np.abs(eigs - s)))
                best_xg2 = xg2
    return best_xg2, best_err


def verify_three_state_bounds(lat: dict) -> None:
    banner("SECTION 3: CONDITIONAL 3-STATE BOUNDS, QUENCHED CHECK & MASS UNCERTAINTIES")

    xs_p, dxs_p = lat["xs_phen"], lat["dxs_phen"]
    xs_d, dxs_d = lat["xs_ovlp"], lat["dxs_ovlp"]
    xs2_d, dxs2_d = lat["xs2_ovlp"], lat["dxs2_ovlp"]
    XG_su3_p, dXG_su3_p = math.sqrt(3) * xs_p, math.sqrt(3) * dxs_p
    XG_su3_d, dXG_su3_d = math.sqrt(3) * xs_d, math.sqrt(3) * dxs_d
    XG2_su3_d, dXG2_su3_d = math.sqrt(3) * xs2_d, math.sqrt(3) * dxs2_d
    XG_lw, dXG_lw = lat["XG_lw"], lat["dXG_lw"]

    # --- 3A. Audit of published 3-state scalar mixing models (2000-2024) ---
    m_pdg = np.array([1.350, 1.522, 1.733])
    m_lw99 = np.array([1.404, 1.505, 1.697])  # Lee-Weingarten 2000 own input masses
    t13, t23 = math.radians(-0.1), math.radians(2.3)  # Geng et al. 2403.07701 Sec. 3B central
    cG_geng = np.array([math.sin(t13), math.sin(t23) * math.cos(t13), math.cos(t23) * math.cos(t13)])

    published_3 = [
        ("Lee-Weingarten 2000 (PDG 2024 central)", np.array([-0.495, -0.128, 0.859]), m_pdg),
        ("Lee-Weingarten 2000 (own 1999 masses)", np.array([-0.495, -0.128, 0.859]), m_lw99),
        ("Close-Zhao 2005 Fit-II (hep-ph/0504043)", np.array([0.40, -0.84, 0.36]), m_pdg),
        ("Cheng-Chua-Liu 2015 Model II (1503.06827)", np.array([-0.36, 0.03, 0.934]), m_pdg),
        ("Geng et al. 2024 central (2403.07701)", cG_geng, m_pdg),
    ]
    print("--- Audit of published 3-state {f0(1370), f0(1500), f0(1710)} models ---")
    for name, cG, mvec in published_3:
        f = cG**2 / np.sum(cG**2)
        MG = float(np.sum(f * mvec))
        XG = math.sqrt(float(np.sum(f * mvec**2)) - MG**2)
        MG2 = float(np.sum(f * mvec**2))
        XG2 = math.sqrt(float(np.sum(f * mvec**4)) - MG2**2)
        z_su3_p = (XG_su3_p - XG) / dXG_su3_p
        z_su3_d = (XG_su3_d - XG) / dXG_su3_d
        z_lw = (XG - XG_lw) / dXG_lw
        kmax_su3 = XG / XG_su3_p
        print(
            f"  {name:42s}: M_G={MG*1000:6.1f}, X_G={XG*1000:5.1f} MeV (X_G2={XG2:.3f}) | "
            f"vs Gui SU(3): {z_su3_p:4.1f}s(p)/{z_su3_d:3.1f}s(o) [kmax={kmax_su3:.2f}] | vs LW cont (84.6+-61.1): {z_lw:+.2f}s"
        )
        assert XG < 0.170

    # --- 3B. Universal Hermitian & Non-Hermitian bounds across fixed pole sets ---
    # Sources: PDG 2024 BW & T-matrix poles (Chevalier & Mathieu 2609.16790 Table 3),
    #          Bonn-Gatchina (Sarantsev et al. 2103.09680 Table 2),
    #          JPAC (Rodas et al. 2110.00027 Table 4).
    pole_sets = [
        ("PDG 2024 central BW",           np.array([1.350, 1.522, 1.733]), np.array([0.350, 0.108, 0.150])),
        ("PDG 2024 low m1=1200, mid G",   np.array([1.200, 1.522, 1.733]), np.array([0.350, 0.108, 0.150])),
        ("PDG 2024 wide Gamma1=500",      np.array([1.350, 1.522, 1.733]), np.array([0.500, 0.108, 0.150])),
        ("PDG 2024 extreme BW edge",      np.array([1.200, 1.522, 1.733]), np.array([0.500, 0.141, 0.162])),
        ("Bonn-Gatchina Table 2 poles",   np.array([1.370, 1.483, 1.700]), np.array([0.390, 0.116, 0.255])),
        ("JPAC Table 4 + PDG f0(1370)",   np.array([1.350, 1.450, 1.769]), np.array([0.350, 0.106, 0.156])),
        ("PDG 2024 T-pole widest corner", np.array([1.250, 1.430, 1.820]), np.array([0.600, 0.180, 0.360])),
    ]

    print("\n--- Universal 3-state upper bounds (fixed pole sets; no resonance-mass error included here) ---")
    for label, m, g in pole_sets:
        R = 0.5 * (m[2] - m[0])
        lbar = 0.5 * (m[0] + m[2])
        d2 = m[1] - lbar
        xh_f50 = math.sqrt(0.5 * R**2 + 0.5 * d2**2)
        bd_1710 = math.sqrt(max(0.0, (1.710 - m[0]) * (m[2] - 1.710)))
        bd_1653 = math.sqrt(max(0.0, (1.653 - m[0]) * (m[2] - 1.653)))

        R2 = 0.5 * (m[2] ** 2 - m[0] ** 2)
        bd2_1710 = math.sqrt(max(0.0, (1.710**2 - m[0] ** 2) * (m[2] ** 2 - 1.710**2)))

        mbar = float(np.mean(m))
        cross_g = g[0] * g[1] + g[1] * g[2] + g[2] * g[0]
        rhs_nh = 0.5 * float(np.sum((m - mbar) ** 2)) + 0.25 * cross_g
        xnh_unres = math.sqrt(rhs_nh)
        xnh_1710 = math.sqrt(max(0.0, rhs_nh - 0.75 * (1.710 - mbar) ** 2))

        r_k = m**2 - 0.25 * g**2
        sig_k = m * g
        rbar = float(np.mean(r_k))
        rhs_q = 0.5 * float(np.sum((r_k - rbar) ** 2)) + (
            sig_k[0] * sig_k[1] + sig_k[1] * sig_k[2] + sig_k[2] * sig_k[0]
        )
        xnh2_unres = math.sqrt(rhs_q)
        xnh2_1710 = math.sqrt(max(0.0, rhs_q - 0.75 * (1.710**2 - rbar) ** 2))

        sup_num, eig_err = solve_exact_nonhermitian_sup_3state(m, g, n_trials=25)
        assert eig_err < 1e-7
        assert sup_num <= xnh_unres + 1e-6
        assert xnh_unres - sup_num <= 0.0035

        sup_q, eig_err_q = solve_exact_nonhermitian_sup_3state_quad(m, g, n_trials=25)
        assert eig_err_q < 1e-7
        assert sup_q <= xnh2_unres + 1e-6
        assert xnh2_unres - sup_q <= 0.009

        z_h = (XG_su3_p - R) / dXG_su3_p
        z_hd = (XG_su3_d - R) / dXG_su3_d
        z_hf50 = (XG_su3_p - xh_f50) / dXG_su3_p
        z_hf50d = (XG_su3_d - xh_f50) / dXG_su3_d
        z_bd1710 = (XG_su3_p - bd_1710) / dXG_su3_p
        z_bd1653 = (XG_su3_p - bd_1653) / dXG_su3_p
        z_nh = (XG_su3_p - xnh_unres) / dXG_su3_p
        z_nhd = (XG_su3_d - xnh_unres) / dXG_su3_d
        z_nh1710 = (XG_su3_p - xnh_1710) / dXG_su3_p
        z_nh1710d = (XG_su3_d - xnh_1710) / dXG_su3_d
        z_q = (XG2_su3_d - xnh2_unres) / dXG2_su3_d

        # Check explicitly that Lee-Weingarten quenched continuum (84.6 MeV) is ALLOWED
        lw_allowed_h = XG_lw < R
        lw_allowed_nh = XG_lw < xnh_unres
        assert lw_allowed_h and lw_allowed_nh

        print(f"\n[{label}] m={np.round(m*1000,0)}, Gamma={np.round(g*1000,0)} MeV")
        print(
            f"  Hermitian (Thm 1):      X_G <= {R*1000:5.1f} MeV (kmax={R/XG_su3_p:.2f}) | "
            f"f2>=0.5: <={xh_f50*1000:5.1f} ({z_hf50:+.1f}s/{z_hf50d:+.1f}s, kmax={xh_f50/XG_su3_p:.2f}) | "
            f"BD(1710): <={bd_1710*1000:5.1f} ({z_bd1710:+.1f}s, kmax={bd_1710/XG_su3_p:.2f}), "
            f"BD(1653): <={bd_1653*1000:5.1f} ({z_bd1653:+.1f}s, kmax={bd_1653/XG_su3_p:.2f}) MeV"
        )
        print(
            f"                          fixed-mass vs Gui SU(3): {z_h:+.2f}s (phen) / {z_hd:+.2f}s (ovlp) | "
            f"M^2: X_G^(2) <= {R2:.3f} (BD1710: {bd2_1710:.3f}) GeV^2"
        )
        print(
            f"  Non-Hermitian (Thm 2):  X_G <= {xnh_unres*1000:5.1f} MeV (SLSQP sup: {sup_num*1000:5.1f}, err={eig_err:.1e}, kmax={xnh_unres/XG_su3_p:.2f}) | "
            f"with M_G=1710: <={xnh_1710*1000:5.1f} MeV (kmax={xnh_1710/XG_su3_p:.2f})"
        )
        print(
            f"                          fixed-mass vs Gui SU(3): {z_nh:+.2f}s (phen) / {z_nhd:+.2f}s (ovlp) | "
            f"M_G=1710: {z_nh1710:+.2f}s (phen) / {z_nh1710d:+.2f}s (ovlp)"
        )
        print(
            f"  Quad Non-Herm (M^2):    X_G^(2) <= {xnh2_unres:.3f} (SLSQP sup: {sup_q:.3f}, gap={xnh2_unres-sup_q:.4f}, err={eig_err_q:.1e}; M_G=1710: {xnh2_1710:.3f}) GeV^2 "
            f"(fixed-mass vs Gui SU(3) 1.237+-0.153: {z_q:+.2f}s) | LW 84.6 MeV allowed: {lw_allowed_h and lw_allowed_nh}"
        )

    # Key exact assertions requested by Reviewer 1:
    # (1) PDG central BW: R = 191.5, BD(1710) = 91.0, NH = 251.8 MeV
    m_c, g_c = pole_sets[0][1], pole_sets[0][2]
    assert abs(0.5 * (m_c[2] - m_c[0]) - 0.1915) < 1e-4
    assert abs(math.sqrt((1.710 - 1.350) * (1.733 - 1.710)) - 0.0910) < 1e-3
    mbar_c = float(np.mean(m_c))
    xnh_c = math.sqrt(0.5 * float(np.sum((m_c - mbar_c) ** 2)) + 0.25 * (g_c[0]*g_c[1] + g_c[1]*g_c[2] + g_c[2]*g_c[0]))
    assert abs(xnh_c - 0.2518) < 1e-3
    # (2) Quenched continuum 84.6 +- 61.1 MeV is ALLOWED even by BD(1710) = 91.0 MeV, and +1sigma (145.7) < 191.5 MeV:
    assert XG_lw < 0.0910
    assert (XG_lw + dXG_lw) < 0.1915
    # (3) With m_f0(1370) = 1200 MeV: Hermitian bound = 266.5 MeV > 231.0 MeV one-flavor scale!
    R_1200 = 0.5 * (1.733 - 1.200)
    assert abs(R_1200 - 0.2665) < 1e-4
    assert R_1200 > xs_p and R_1200 > xs_d

    # --- 3C. Full PDG 2024 Resonance-Mass & Width Uncertainty Propagation (200k MC) ---
    print("\n--- Full PDG 2024 Resonance-Mass & Width Uncertainty Propagation (200,000 MC samples) ---")
    rng = np.random.default_rng(20261231)
    Nmc = 200000

    # (i) PDG 2024 Breit-Wigner ranges (Chevalier & Mathieu 2609.16790 Table 3):
    #     m1 ~ U[1.200, 1.500], m2 ~ N(1.522, 0.025), m3 ~ split-N(1.733, +0.008/-0.007)
    #     G1 ~ U[0.200, 0.500], G2 ~ N(0.108, 0.033) clipped >0.01, G3 ~ split-N(0.150, +0.012/-0.010)
    m1_bw = rng.uniform(1.200, 1.500, Nmc)
    m2_bw = rng.normal(1.522, 0.025, Nmc)
    u3 = rng.normal(0.0, 1.0, Nmc)
    m3_bw = 1.733 + np.where(u3 >= 0, 0.008 * u3, 0.007 * u3)
    g1_bw = rng.uniform(0.200, 0.500, Nmc)
    g2_bw = np.clip(rng.normal(0.108, 0.033, Nmc), 0.010, None)
    ug3 = rng.normal(0.0, 1.0, Nmc)
    g3_bw = np.clip(1.50e-1 + np.where(ug3 >= 0, 0.012 * ug3, 0.010 * ug3), 0.010, None)

    R_bw = 0.5 * (m3_bw - m1_bw)
    mbar_bw = (m1_bw + m2_bw + m3_bw) / 3.0
    xnh_bw = np.sqrt(
        0.5 * ((m1_bw - mbar_bw) ** 2 + (m2_bw - mbar_bw) ** 2 + (m3_bw - mbar_bw) ** 2)
        + 0.25 * (g1_bw * g2_bw + g2_bw * g3_bw + g3_bw * g1_bw)
    )
    xnh_bw_1710 = np.sqrt(np.maximum(0.0, xnh_bw**2 - 0.75 * (1.710 - mbar_bw) ** 2))

    X_1f_mc = rng.normal(xs_p, dxs_p, Nmc)
    X_su3_p_mc = rng.normal(XG_su3_p, dXG_su3_p, Nmc)

    R2_bw = 0.5 * (m3_bw**2 - m1_bw**2)
    r1_bw, r2_bw, r3_bw = m1_bw**2 - 0.25 * g1_bw**2, m2_bw**2 - 0.25 * g2_bw**2, m3_bw**2 - 0.25 * g3_bw**2
    rbar_bw = (r1_bw + r2_bw + r3_bw) / 3.0
    s1_bw, s2_bw, s3_bw = m1_bw * g1_bw, m2_bw * g2_bw, m3_bw * g3_bw
    xnh2_bw = np.sqrt(
        0.5 * ((r1_bw - rbar_bw) ** 2 + (r2_bw - rbar_bw) ** 2 + (r3_bw - rbar_bw) ** 2)
        + (s1_bw * s2_bw + s2_bw * s3_bw + s3_bw * s1_bw)
    )

    z_bw_h_p = (XG_su3_p - float(np.mean(R_bw))) / math.hypot(dXG_su3_p, float(np.std(R_bw)))
    z_bw_h_d = (XG_su3_d - float(np.mean(R_bw))) / math.hypot(dXG_su3_d, float(np.std(R_bw)))
    z_bw_nh_p = (XG_su3_p - float(np.mean(xnh_bw))) / math.hypot(dXG_su3_p, float(np.std(xnh_bw)))
    z_bw_nh_d = (XG_su3_d - float(np.mean(xnh_bw))) / math.hypot(dXG_su3_d, float(np.std(xnh_bw)))
    z_bw_nh1710_p = (XG_su3_p - float(np.mean(xnh_bw_1710))) / math.hypot(dXG_su3_p, float(np.std(xnh_bw_1710)))
    z_bw_h2_d = (XG2_su3_d - float(np.mean(R2_bw))) / math.hypot(dXG2_su3_d, float(np.std(R2_bw)))
    z_bw_nh2_d = (XG2_su3_d - float(np.mean(xnh2_bw))) / math.hypot(dXG2_su3_d, float(np.std(xnh2_bw)))
    p_bw_exceeds_1f = float(np.mean(R_bw >= X_1f_mc))
    p_bw_nh_exceeds_su3_p = float(np.mean(xnh_bw >= X_su3_p_mc))

    # (ii) PDG 2024 T-matrix pole box (Chevalier & Mathieu 2609.16790 Table 3):
    #      f0(1370): [1250,1440] - i[60,300] => Gamma in [120,600]
    #      f0(1500): [1430,1530] - i[40,90]  => Gamma in [80,180]
    #      f0(1710): [1680,1820] - i[50,180] => Gamma in [100,360]
    m1_t = rng.uniform(1.250, 1.440, Nmc)
    m2_t = rng.uniform(1.430, 1.530, Nmc)
    m3_t = rng.uniform(1.680, 1.820, Nmc)
    g1_t = rng.uniform(0.120, 0.600, Nmc)
    g2_t = rng.uniform(0.080, 0.180, Nmc)
    g3_t = rng.uniform(0.100, 0.360, Nmc)

    X_su3_d_mc = rng.normal(XG_su3_d, dXG_su3_d, Nmc)
    X2_su3_d_mc = rng.normal(XG2_su3_d, dXG2_su3_d, Nmc)
    p_bw_nh_exceeds_su3_d = float(np.mean(xnh_bw >= X_su3_d_mc))
    p_bw_nh2_exceeds_su3 = float(np.mean(xnh2_bw >= X2_su3_d_mc))

    print("  [PDG 2024 Breit-Wigner uncertainty propagation (RMS moment z-scores + exact MC tails)]")
    print(
        f"    Hermitian R      = {np.mean(R_bw)*1000:.1f} +- {np.std(R_bw)*1000:.1f} MeV "
        f"(central-m3 range across m1 in [1200,1500]: [116.5, 266.5] MeV)"
    )
    print(
        f"      vs Gui SU(3): {z_bw_h_p:.2f}s (phen) / {z_bw_h_d:.2f}s (ovlp) "
        f"[fixed-mass was 8.60s / 4.74s; P(R >= 231+-14 MeV 1-flavor) = {p_bw_exceeds_1f*100:.1f}%]"
    )
    print(
        f"    Non-Herm X_NH    = {np.mean(xnh_bw)*1000:.1f} +- {np.std(xnh_bw)*1000:.1f} MeV "
        f"(95% band [{np.percentile(xnh_bw,2.5)*1000:.1f}, {np.percentile(xnh_bw,97.5)*1000:.1f}] MeV)"
    )
    print(
        f"      vs Gui SU(3): {z_bw_nh_p:.2f}s (phen, P={p_bw_nh_exceeds_su3_p*100:.3f}%) / "
        f"{z_bw_nh_d:.2f}s (ovlp, P={p_bw_nh_exceeds_su3_d*100:.2f}%) "
        f"| M_G=1710: X_NH = {np.mean(xnh_bw_1710)*1000:.1f} +- {np.std(xnh_bw_1710)*1000:.1f} MeV ({z_bw_nh1710_p:.2f}s phen)"
    )
    print(
        f"    Quadratic M^2:   Herm R^(2) = {np.mean(R2_bw):.3f} +- {np.std(R2_bw):.3f} GeV^2 ({z_bw_h2_d:.2f}s) | "
        f"Non-Herm X_NH^(2) = {np.mean(xnh2_bw):.3f} +- {np.std(xnh2_bw):.3f} GeV^2 "
        f"({z_bw_nh2_d:.2f}s, P={p_bw_nh2_exceeds_su3*100:.2f}%)"
    )

    R_t = 0.5 * (m3_t - m1_t)
    mbar_t = (m1_t + m2_t + m3_t) / 3.0
    xnh_t = np.sqrt(
        0.5 * ((m1_t - mbar_t) ** 2 + (m2_t - mbar_t) ** 2 + (m3_t - mbar_t) ** 2)
        + 0.25 * (g1_t * g2_t + g2_t * g3_t + g3_t * g1_t)
    )
    R2_t = 0.5 * (m3_t**2 - m1_t**2)
    r1_t, r2_t, r3_t = m1_t**2 - 0.25 * g1_t**2, m2_t**2 - 0.25 * g2_t**2, m3_t**2 - 0.25 * g3_t**2
    rbar_t = (r1_t + r2_t + r3_t) / 3.0
    s1_t, s2_t, s3_t = m1_t * g1_t, m2_t * g2_t, m3_t * g3_t
    xnh2_t = np.sqrt(
        0.5 * ((r1_t - rbar_t) ** 2 + (r2_t - rbar_t) ** 2 + (r3_t - rbar_t) ** 2)
        + (s1_t * s2_t + s2_t * s3_t + s3_t * s1_t)
    )

    z_t_h_p = (XG_su3_p - float(np.mean(R_t))) / math.hypot(dXG_su3_p, float(np.std(R_t)))
    z_t_h_d = (XG_su3_d - float(np.mean(R_t))) / math.hypot(dXG_su3_d, float(np.std(R_t)))
    z_t_nh_p = (XG_su3_p - float(np.mean(xnh_t))) / math.hypot(dXG_su3_p, float(np.std(xnh_t)))
    z_t_nh_d = (XG_su3_d - float(np.mean(xnh_t))) / math.hypot(dXG_su3_d, float(np.std(xnh_t)))
    z_t_h2_d = (XG2_su3_d - float(np.mean(R2_t))) / math.hypot(dXG2_su3_d, float(np.std(R2_t)))
    z_t_nh2_d = (XG2_su3_d - float(np.mean(xnh2_t))) / math.hypot(dXG2_su3_d, float(np.std(xnh2_t)))
    p_t_exceeds_1f = float(np.mean(R_t >= X_1f_mc))
    p_t_nh_exceeds_su3 = float(np.mean(xnh_t >= X_su3_p_mc))
    p_t_nh_exceeds_su3_d = float(np.mean(xnh_t >= X_su3_d_mc))
    p_t_nh2_exceeds_su3 = float(np.mean(xnh2_t >= X2_su3_d_mc))

    print("  [PDG 2024 T-matrix pole box uncertainty propagation (RMS moment z-scores + exact MC tails)]")
    print(
        f"    Hermitian R      = {np.mean(R_t)*1000:.1f} +- {np.std(R_t)*1000:.1f} MeV "
        f"(box range [120.0, 285.0] MeV)"
    )
    print(
        f"      vs Gui SU(3): {z_t_h_p:.2f}s (phen) / {z_t_h_d:.2f}s (ovlp) "
        f"[P(R >= 231+-14 MeV 1-flavor) = {p_t_exceeds_1f*100:.1f}%]"
    )
    print(
        f"    Non-Herm X_NH    = {np.mean(xnh_t)*1000:.1f} +- {np.std(xnh_t)*1000:.1f} MeV "
        f"(95% band [{np.percentile(xnh_t,2.5)*1000:.1f}, {np.percentile(xnh_t,97.5)*1000:.1f}] MeV; corner max 426.7 MeV)"
    )
    print(
        f"      vs Gui SU(3): {z_t_nh_p:.2f}s (phen, P={p_t_nh_exceeds_su3*100:.2f}%) / "
        f"{z_t_nh_d:.2f}s (ovlp, P={p_t_nh_exceeds_su3_d*100:.2f}%)"
    )
    print(
        f"    Quadratic M^2:   Herm R^(2) = {np.mean(R2_t):.3f} +- {np.std(R2_t):.3f} GeV^2 ({z_t_h2_d:.2f}s) | "
        f"Non-Herm X_NH^(2) = {np.mean(xnh2_t):.3f} +- {np.std(xnh2_t):.3f} GeV^2 "
        f"({z_t_nh2_d:.2f}s, P={p_t_nh2_exceeds_su3*100:.2f}%)"
    )
    assert abs(z_bw_h_p - 4.19) < 0.05
    assert abs(z_bw_nh_p - 3.43) < 0.05
    assert abs(z_t_nh_p - 2.55) < 0.05

    # --- 3D. Parametric survival boundary kappa_max(rho) & rho_max(kappa=1) ---
    print("\n--- Parametric survival boundary kappa_max(rho) = X_G^max / (231 MeV * sqrt(1 + 2 rho^2)) ---")
    m_ext, g_ext = pole_sets[3][1], pole_sets[3][2]
    mbar_ext = float(np.mean(m_ext))
    xnh_ext = math.sqrt(0.5 * float(np.sum((m_ext - mbar_ext) ** 2)) + 0.25 * (g_ext[0]*g_ext[1] + g_ext[1]*g_ext[2] + g_ext[2]*g_ext[0]))

    scenarios = [
        ("PDG central Herm (191.5 MeV)", 0.1915),
        ("PDG central Herm + M_G=1710 (91.0 MeV)", 0.0910),
        ("PDG low m1=1200 Herm (266.5 MeV)", 0.2665),
        ("PDG central Non-Herm unres (251.8 MeV)", xnh_c),
        ("PDG central Non-Herm + M_G=1710 (201.1 MeV)", math.sqrt(xnh_c**2 - 0.75 * (1.710 - mbar_c) ** 2)),
        ("PDG extreme BW Non-Herm unres (340.1 MeV)", xnh_ext),
        ("Klempt-Sarantsev 8-state BG (230.7 MeV)", 0.2307),
    ]
    for sname, xmax in scenarios:
        k0 = xmax / xs_p
        k05 = xmax / (xs_p * math.sqrt(1.5))
        k1 = xmax / (xs_p * math.sqrt(3.0))
        rho_max_k1 = math.sqrt(max(0.0, 0.5 * ((xmax / xs_p) ** 2 - 1.0)))
        print(
            f"  {sname:45s}: kappa_max(rho=0)={k0:.2f}, (rho=0.5)={k05:.2f}, (rho=1)={k1:.2f} | "
            f"at kappa=1: rho_max={rho_max_k1:.2f}"
        )


# =============================================================================
# SECTION 4: CONDITIONAL KLEMPT-SARANTSEV AUDIT & CONVEX-LP TRILEMMA BOUNDS
# =============================================================================
def verify_fragmentation_and_lp(lat: dict) -> None:
    banner("SECTION 4: CONDITIONAL KLEMPT-SARANTSEV AUDIT & CONVEX-LP TRILEMMA")

    xs_p, dxs_p = lat["xs_phen"], lat["dxs_phen"]
    xs_d, dxs_d = lat["xs_ovlp"], lat["dxs_ovlp"]
    XG_su3_p, dXG_su3_p = math.sqrt(3) * xs_p, math.sqrt(3) * dxs_p
    XG_su3_d, dXG_su3_d = math.sqrt(3) * xs_d, math.sqrt(3) * dxs_d
    XG_lw, dXG_lw = lat["XG_lw"], lat["dXG_lw"]

    # Klempt & Sarantsev (PLB 826, 136906 (2022), arXiv:2112.04348, Sec. VIII):
    ks_m_bg = np.array([1.370, 1.483, 1.700, 1.765, 1.925, 2.075, 2.200, 2.340])
    ks_m_rpp = np.array([1.350, 1.522, 1.733, 1.765, 1.992, 2.086, 2.187, 2.330])
    ks_f6_raw = np.array([0.05, 0.025, 0.12, 0.25, 0.16, 0.17, 0.0, 0.0])
    ks_df6 = np.array([0.04, 0.0144, 0.06, 0.10, 0.09, 0.08, 0.0, 0.0])
    ks_f8_raw = np.array([0.05, 0.025, 0.12, 0.25, 0.16, 0.17, 0.05, 0.05])
    ks_df8 = np.array([0.04, 0.0144, 0.06, 0.10, 0.09, 0.08, 0.03, 0.03])

    rng = np.random.default_rng(2026)
    ks8_xg, ks8_dxg = 0.0, 0.0
    for lbl, m_vec, f_raw, df_raw in [
        ("KS 6-state (BG poles)",  ks_m_bg,  ks_f6_raw, ks_df6),
        ("KS 8-state (BG poles)",  ks_m_bg,  ks_f8_raw, ks_df8),
        ("KS 8-state (RPP masses)", ks_m_rpp, ks_f8_raw, ks_df8),
    ]:
        f = f_raw / f_raw.sum()
        MG = float(np.sum(f * m_vec))
        XG = math.sqrt(float(np.sum(f * m_vec**2)) - MG**2)
        MG2 = float(np.sum(f * m_vec**2))
        XG2 = math.sqrt(float(np.sum(f * m_vec**4)) - MG2**2)

        F_mc = np.clip(rng.normal(f_raw, df_raw, size=(50000, len(m_vec))), 0.0, None)
        F_mc /= F_mc.sum(axis=1, keepdims=True)
        MG_mc = F_mc @ m_vec
        XG_mc = np.sqrt(np.maximum(0.0, (F_mc @ (m_vec**2)) - MG_mc**2))
        XG2_mc = np.sqrt(np.maximum(0.0, (F_mc @ (m_vec**4)) - (F_mc @ (m_vec**2)) ** 2))
        dMG, dXG, dXG2 = float(np.std(MG_mc)), float(np.std(XG_mc)), float(np.std(XG2_mc))

        if lbl == "KS 8-state (BG poles)":
            ks8_xg, ks8_dxg = XG, dXG

        z_su3_p = (XG_su3_p - XG) / math.hypot(dXG_su3_p, dXG)
        z_su3_p_fixed = (XG_su3_p - XG) / dXG_su3_p
        z_su3_d = (XG_su3_d - XG) / math.hypot(dXG_su3_d, dXG)
        print(
            f"  {lbl:25s}: M_G={MG*1000:6.1f}+-{dMG*1000:4.1f} MeV, "
            f"X_G={XG*1000:5.1f}+-{dXG*1000:4.1f} MeV, X_G^(2)={XG2:.3f}+-{dXG2:.3f} GeV^2 | "
            f"conditional vs (kappa=1,rho=1): {z_su3_p_fixed:.1f}s(fixed) / {z_su3_p:.1f}s(full-p) / {z_su3_d:.1f}s(full-o)"
        )
        assert XG < 0.250

    # Explicit conditional sensitivity of KS 8-state tension to assumed (kappa, rho) & quenched continuum:
    print("\n--- Conditional dependence of KS 8-state (230.7+-28.0 MeV) tension on assumed lattice scale ---")
    for lbl, xlat, dxlat in [
        ("Gui 2026 SU(3) (kappa=1, rho=1.0) phen",   XG_su3_p, dXG_su3_p),
        ("Gui 2026 SU(3) (kappa=1, rho=1.0) ovlp",   XG_su3_d, dXG_su3_d),
        ("Gui 2026 constituent (kappa=1, rho=0.7)",  xs_p * math.sqrt(1 + 2 * 0.7**2), dxs_p * math.sqrt(1 + 2 * 0.7**2)),
        ("Gui 2026 strong chiral (kappa=1, rho=0.5)", xs_p * math.sqrt(1 + 2 * 0.5**2), dxs_p * math.sqrt(1 + 2 * 0.5**2)),
        ("Gui 2026 1-flavor (kappa=1, rho=0.0)",     xs_p, dxs_p),
        ("LW 2000 quenched continuum (43(31), r=1.2)", XG_lw, dXG_lw),
    ]:
        z = (xlat - ks8_xg) / math.hypot(dxlat, ks8_dxg)
        print(f"  vs {lbl:44s} ({xlat*1000:5.1f}+-{dxlat*1000:4.1f} MeV): {z:+5.2f} sigma")
    # Exact chiral-suppression thresholds rho at kappa=1 for KS 8-state (230.7+-28.0 MeV) within 1sigma / 2sigma of Gui phen:
    def rho_for_sigma(n_sig: float) -> float:
        lo, hi = 0.0, 2.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            fac = math.sqrt(1.0 + 2.0 * mid * mid)
            z_m = (xs_p * fac - ks8_xg) / math.hypot(dxs_p * fac, ks8_dxg)
            if z_m < n_sig:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)
    rho_1s, rho_2s = rho_for_sigma(1.0), rho_for_sigma(2.0)
    print(f"  KS 8-state chiral-suppression threshold at kappa=1: rho <= {rho_1s:.2f} (within 1sigma), rho <= {rho_2s:.2f} (within 2sigma); at rho=1: kappa <= {ks8_xg/XG_su3_p:.2f} (central)")

    # Law of Total Variance: adding sub-GeV f0(500) weight f_low to KS 8-state (BG poles)
    f8 = ks_f8_raw / ks_f8_raw.sum()
    mu_hi = float(np.sum(f8 * ks_m_bg))
    var_hi = float(np.sum(f8 * ks_m_bg**2)) - mu_hi**2
    m_sig_bg = 0.410
    m_sig_pdg = 0.475
    print("\n--- Law of Total Variance: adding sub-GeV f0(500) fraction f_low to KS 8-state (BG poles) ---")
    for m_sig, tag in [(m_sig_bg, "m_sigma=410 MeV (BG)"), (m_sig_pdg, "m_sigma=475 MeV (PDG)")]:
        print(f"  [{tag}] (conditional >1GeV: mu_hi={mu_hi*1000:.1f} MeV, sig_hi={math.sqrt(var_hi)*1000:.1f} MeV)")
        for f_low in [0.00, 0.05, 0.08, 0.10, 0.12]:
            mg_tot = (1.0 - f_low) * mu_hi + f_low * m_sig
            xg_tot = math.sqrt((1.0 - f_low) * var_hi + f_low * (1.0 - f_low) * (mu_hi - m_sig) ** 2)
            mu2_hi = float(np.sum(f8 * ks_m_bg**2))
            var2_hi = float(np.sum(f8 * ks_m_bg**4)) - mu2_hi**2
            xg2_tot = math.sqrt((1.0 - f_low) * var2_hi + f_low * (1.0 - f_low) * (mu2_hi - m_sig**2) ** 2)
            print(
                f"    f_low={f_low*100:4.1f}%: M_G={mg_tot*1000:6.1f} MeV, "
                f"X_G={xg_tot*1000:5.1f} MeV, X_G^(2)={xg2_tot:.3f} GeV^2"
            )

    # Exact Convex-LP across ALL 10 observed scalars (Sarantsev et al. 2103.09680 Tables 2 & 3)
    M_jpsi = 3.0969
    M_G_ref = 1.710
    B_G_lat = 6.2e-3
    def pg(m_val): return (M_jpsi**2 - m_val**2) / (2.0 * M_jpsi)
    pG = pg(M_G_ref)

    bg10 = [
        ("f0(500)",  0.410, 114.0, 21.0),
        ("f0(980)",  1.014,   2.1,  0.4),
        ("f0(1370)", 1.370,  69.0, 12.0),
        ("f0(1500)", 1.483,  47.0,  9.0),
        ("f0(1710)", 1.700,  56.0, 10.0),
        ("f0(1770)", 1.765, 181.0, 26.0),
        ("f0(2020)", 1.925, 145.0, 32.0),
        ("f0(2100)", 2.075, 108.0, 25.0),
        ("f0(2200)", 2.200,  49.0, 17.0),
        ("f0(2330)", 2.340,   8.0,  3.0),
    ]
    m10 = np.array([x[1] for x in bg10])
    w10 = np.array([(pG / pg(x[1])) * x[2] * 1e-5 for x in bg10])
    dw10 = np.array([(pG / pg(x[1])) * x[3] * 1e-5 for x in bg10])
    N = len(m10)

    print("\n--- Exact Convex-LP bounds across all 10 observed scalars (conditional on M_G=1.710 GeV, X_G=400 MeV) ---")
    for grp_name, idxs in [
        ("f(<1 GeV) = f(500)+f(980)", [0, 1]),
        ("f(1710+1770)", [4, 5]),
        ("f(1370..1770)", [2, 3, 4, 5]),
        ("f(>1.8 GeV) = f(2020..2330)", [6, 7, 8, 9]),
    ]:
        c = np.zeros(N)
        for i in idxs:
            c[i] = 1.0
        rmin = linprog(c, A_eq=np.vstack([np.ones(N), m10, m10**2]),
                       b_eq=np.array([1.0, 1.710, 1.710**2 + 0.400**2]), bounds=[(0, 1)] * N, method="highs")
        rmax = linprog(-c, A_eq=np.vstack([np.ones(N), m10, m10**2]),
                       b_eq=np.array([1.0, 1.710, 1.710**2 + 0.400**2]), bounds=[(0, 1)] * N, method="highs")
        rmin_q = linprog(c, A_eq=np.vstack([np.ones(N), m10**2, m10**4]),
                         b_eq=np.array([1.0, 1.710**2, 1.710**4 + 1.237**2]), bounds=[(0, 1)] * N, method="highs")
        rmax_q = linprog(-c, A_eq=np.vstack([np.ones(N), m10**2, m10**4]),
                         b_eq=np.array([1.0, 1.710**2, 1.710**4 + 1.237**2]), bounds=[(0, 1)] * N, method="highs")
        print(
            f"  Unconstrained {grp_name:28s}: "
            f"lin [{rmin.fun*100:5.1f}%, {-rmax.fun*100:5.1f}%] | "
            f"quad [{rmin_q.fun*100:5.1f}%, {-rmax_q.fun*100:5.1f}%]"
        )

    print("\n--- Radiative-envelope-capped LP: f_i <= C * (w_i + 2*sigma_i) / B_G_lat (M_G=1.710 GeV) ---")
    c_sub = np.zeros(N); c_sub[0] = 1.0; c_sub[1] = 1.0
    for C in [1.0, 1.5, 2.0, 3.0]:
        ub = np.minimum(1.0, C * (w10 + 2.0 * dw10) / B_G_lat)
        ub_nosub = ub.copy(); ub_nosub[0] = 0.0; ub_nosub[1] = 0.0
        rmax_nosub = linprog(-(m10**2), A_eq=np.vstack([np.ones(N), m10]),
                             b_eq=np.array([1.0, 1.710]), bounds=[(0, u) for u in ub_nosub], method="highs")
        xg_nosub = math.sqrt(-rmax_nosub.fun - 1.710**2) if rmax_nosub.success else float("nan")

        rmin_sub_lin = linprog(c_sub, A_eq=np.vstack([np.ones(N), m10, m10**2]),
                               b_eq=np.array([1.0, 1.710, 1.710**2 + 0.400**2]),
                               bounds=[(0, u) for u in ub], method="highs")
        rmin_sub_quad = linprog(c_sub, A_eq=np.vstack([np.ones(N), m10**2, m10**4]),
                                b_eq=np.array([1.0, 1.710**2, 1.710**4 + 1.237**2]),
                                bounds=[(0, u) for u in ub], method="highs")
        nosub_str = f"{xg_nosub*1000:5.1f} MeV" if rmax_nosub.success else "INFEASIBLE"
        print(
            f"  C={C:.1f}: max X_G (f_<1=0) = {nosub_str:10s} | "
            f"min f(<1 GeV) for SU(3) X_G=400 MeV: "
            f"lin={rmin_sub_lin.fun*100 if rmin_sub_lin.success else float('nan'):4.1f}%, "
            f"quad={rmin_sub_quad.fun*100 if rmin_sub_quad.success else float('nan'):4.1f}%"
        )
        if C == 1.0:
            assert not rmax_nosub.success
            assert rmin_sub_lin.success and rmin_sub_lin.fun > 0.045
            assert rmin_sub_quad.success and rmin_sub_quad.fun > 0.075
        if C == 2.0:
            assert xg_nosub < 0.340

    # Cross-check radiative-envelope LP under p=3 scaling:
    w10_p3 = np.array([((pG / pg(x[1])) ** 3) * x[2] * 1e-5 for x in bg10])
    dw10_p3 = np.array([((pG / pg(x[1])) ** 3) * x[3] * 1e-5 for x in bg10])
    ub_p3 = np.minimum(1.0, (w10_p3 + 2.0 * dw10_p3) / B_G_lat)
    rlin_p3 = linprog(c_sub, A_eq=np.vstack([np.ones(N), m10, m10**2]),
                      b_eq=np.array([1.0, 1.710, 1.710**2 + 0.400**2]),
                      bounds=[(0, u) for u in ub_p3], method="highs")
    rquad_p3 = linprog(c_sub, A_eq=np.vstack([np.ones(N), m10**2, m10**4]),
                       b_eq=np.array([1.0, 1.710**2, 1.710**4 + 1.237**2]),
                       bounds=[(0, u) for u in ub_p3], method="highs")
    print(f"  p=3 cross-check (C=1.0): min f(<1 GeV) = {rlin_p3.fun*100:.1f}% (lin), {rquad_p3.fun*100:.1f}% (quad)")
    assert rlin_p3.success and rlin_p3.fun > 0.050 and rquad_p3.success and rquad_p3.fun > 0.085


# =============================================================================
# SECTION 5: PARSEVAL RADIATIVE SUM RULE (PROPERLY MATCHED PER SARANTSEV TAB 3)
# =============================================================================
def verify_radiative_sum_rule() -> None:
    banner("SECTION 5: PARSEVAL RADIATIVE J/psi -> gamma f_0 SUM RULE & EM CHECKS")

    M_jpsi = 3.0969
    # Zou et al. (2024, arXiv:2404.01564): continuum quenched lattice
    # Table I continuum glueball mass: 1.635(62) GeV; canonical reference: 1.710 GeV
    B_G, dB_G = 6.2e-3, 0.9e-3
    G_G_gphi = 0.074  # +- 0.047 keV
    G_G_gg = 0.52     # +- 0.33 eV (text VMD; abstract 0.53(46) eV)

    def pg(m_val): return (M_jpsi**2 - m_val**2) / (2.0 * M_jpsi)

    # Sarantsev et al. (arXiv:2103.09680) Table 2 (pole masses) & Table 3 (radiative yields in 10^-5):
    # Table 3 caption explicitly instructs: "Under f_0(1750) we quote results listed in RPP as decays
    # of f_0(1710), f_0(1750) and f_0(1800). The RPP values should be compared to the sum of our yields
    # for f_0(1710) and f_0(1770)."
    bg = [
        ("f0(500)",  0.410, 114.0, 21.0),
        ("f0(980)",  1.014,   2.1,  0.4),
        ("f0(1370)", 1.370,  69.0, 12.0),
        ("f0(1500)", 1.483,  47.0,  9.0),
        ("f0(1710)", 1.700,  56.0, 10.0),
        ("f0(1770)", 1.765, 181.0, 26.0),
        ("f0(2020)", 1.925, 145.0, 32.0),
        ("f0(2100)", 2.075, 108.0, 25.0),
        ("f0(2200)", 2.200,  49.0, 17.0),
        ("f0(2330)", 2.340,   8.0,  3.0),
    ]

    pG = pg(1.710)
    rng = np.random.default_rng(4242)
    for power in [1, 3]:
        print(f"\n--- Parseval sum Sigma_rad = sum (p_G/p_i)^{power} B(J/psi -> gamma f_i) [M_G=1.710 GeV] vs 6.2(9) x 10^-3 ---")
        for lbl, idxs in [
            ("MATCHED 3-state region {1370,1500,1710+1770}", [2, 3, 4, 5]),
            ("6-state <=1.8 GeV {500..1770}",                [0, 1, 2, 3, 4, 5]),
            ("8-state >1 GeV {1370..2330}",                  [2, 3, 4, 5, 6, 7, 8, 9]),
            ("All 10 scalars {500..2330}",                   list(range(10))),
            ("[DIAGNOSTIC ONLY: BG omitting 1770]",          [2, 3, 4]),
        ]:
            ms = np.array([bg[i][1] for i in idxs])
            bs = np.array([bg[i][2] * 1e-5 for i in idxs])
            dbs = np.array([bg[i][3] * 1e-5 for i in idxs])
            wts = (pG / pg(ms)) ** power
            S = float(np.sum(wts * bs))
            dS = math.sqrt(float(np.sum((wts * dbs) ** 2)))
            z_def = (B_G - S) / math.hypot(dB_G, dS)

            W_mc = np.maximum(1e-12, rng.normal(wts * bs, wts * dbs, size=(50000, len(idxs))))
            F_mc = W_mc / W_mc.sum(axis=1, keepdims=True)
            MG_mc = F_mc @ ms
            XG_mc = np.sqrt(np.maximum(0.0, (F_mc @ (ms**2)) - MG_mc**2))
            XG2_mc = np.sqrt(np.maximum(0.0, (F_mc @ (ms**4)) - (F_mc @ (ms**2)) ** 2))

            f0 = (wts * bs) / S
            mg0 = float(np.sum(f0 * ms))
            xg0 = math.sqrt(float(np.sum(f0 * ms**2)) - mg0**2)
            xg20 = math.sqrt(float(np.sum(f0 * ms**4)) - float(np.sum(f0 * ms**2)) ** 2)
            print(
                f"  {lbl:46s}: Sigma={S*1e3:5.2f}+-{dS*1e3:4.2f}e-3 (def={z_def:+5.2f}s) | "
                f"door: M_G={mg0*1000:6.1f}+-{np.std(MG_mc)*1000:4.1f}, "
                f"X_G={xg0*1000:5.1f}+-{np.std(XG_mc)*1000:4.1f} MeV, "
                f"X_G^(2)={xg20:.3f}+-{np.std(XG2_mc):.3f}"
            )
            if power == 1 and idxs == [2, 3, 4, 5]:
                assert abs(z_def - 2.89) < 0.02
            if power == 3 and idxs == [2, 3, 4, 5]:
                assert abs(z_def - 3.02) < 0.02
            if power == 1 and idxs == [2, 3, 4]:
                assert abs(z_def - 5.05) < 0.02
            if power == 1 and len(idxs) == 10:
                assert abs(mg0 - 1.7109) < 0.002
                assert abs(xg20 - 1.298) < 0.005

    # Matched RPP/PDG exclusive-channel sums for {f0(1370), f0(1500), f0(1750=1710+1770)}
    # From Sarantsev et al. (2103.09680) Table 3 small-font RPP/Bugg entries:
    #   f0(1370): RPP K Kbar = 42+-15, Bugg/BES 4pi = 27+-9 (plus BG pipi = 38+-10 in generous sum)
    #   f0(1500): RPP pipi=10.9+-2.4, KK=2.9+-1.2, etaeta=1.7+0.6-1.4, etaeta'=6.4+1.0-2.2, 4pi=36+-9
    #   f0(1750): RPP pipi=38+-5, KK=99+10-6, etaeta=24+12-7, omegaphi=25+-6, 4pi=97+-18, omegaomega=31+-10
    rpp_1370_gen, drpp_1370_gen = (38.0 + 42.0 + 27.0) * 1e-5, math.sqrt(10**2 + 15**2 + 9**2) * 1e-5
    rpp_1370_pure, drpp_1370_pure = (42.0 + 27.0) * 1e-5, math.hypot(15.0, 9.0) * 1e-5
    rpp_1500 = (10.9 + 2.9 + 1.7 + 6.4 + 36.0) * 1e-5
    drpp_1500 = math.sqrt(2.4**2 + 1.2**2 + 1.0**2 + 1.6**2 + 9.0**2) * 1e-5
    rpp_1750 = (38.0 + 99.0 + 24.0 + 25.0 + 97.0 + 31.0) * 1e-5
    drpp_1750 = math.sqrt(5**2 + 8**2 + 10**2 + 6**2 + 18**2 + 10**2) * 1e-5

    print("\n--- Properly matched RPP/PDG sums for {1370, 1500, 1750(1710+1770)} & M_G=1.635 GeV sensitivity ---")
    for mg_ref in [1.710, 1.635]:
        pgr = pg(mg_ref)
        for power in [1, 3]:
            w1, w2, w3 = (pgr / pg(1.350)) ** power, (pgr / pg(1.522)) ** power, (pgr / pg(1.733)) ** power
            s_gen = w1 * rpp_1370_gen + w2 * rpp_1500 + w3 * rpp_1750
            ds_gen = math.sqrt((w1 * drpp_1370_gen) ** 2 + (w2 * drpp_1500) ** 2 + (w3 * drpp_1750) ** 2)
            z_gen = (B_G - s_gen) / math.hypot(dB_G, ds_gen)

            s_pure = w1 * rpp_1370_pure + w2 * rpp_1500 + w3 * rpp_1750
            ds_pure = math.sqrt((w1 * drpp_1370_pure) ** 2 + (w2 * drpp_1500) ** 2 + (w3 * drpp_1750) ** 2)
            z_pure = (B_G - s_pure) / math.hypot(dB_G, ds_pure)

            # Matched BG 4-state at same M_G
            bg4 = [(1.370, 69.0, 12.0), (1.483, 47.0, 9.0), (1.700, 56.0, 10.0), (1.765, 181.0, 26.0)]
            s_bg4 = sum((pgr / pg(m)) ** power * b * 1e-5 for m, b, db in bg4)
            ds_bg4 = math.sqrt(sum(((pgr / pg(m)) ** power * db * 1e-5) ** 2 for m, b, db in bg4))
            z_bg4 = (B_G - s_bg4) / math.hypot(dB_G, ds_bg4)

            print(
                f"  M_G={mg_ref:.3f} GeV, p^{power}: "
                f"BG matched={s_bg4*1e3:.2f}+-{ds_bg4*1e3:.2f}e-3 ({z_bg4:+.2f}s) | "
                f"RPP generous={s_gen*1e3:.2f}+-{ds_gen*1e3:.2f}e-3 ({z_gen:+.2f}s) | "
                f"RPP pure={s_pure*1e3:.2f}+-{ds_pure*1e3:.2f}e-3 ({z_pure:+.2f}s)"
            )
            if mg_ref == 1.710 and power == 1:
                assert abs(z_gen - 1.65) < 0.02
                assert abs(z_pure - 1.99) < 0.02
                assert abs(z_bg4 - 2.89) < 0.02
            if mg_ref == 1.710 and power == 3:
                assert abs(z_gen - 1.92) < 0.02

    # Electromagnetic scalar constraints:
    # 1) Belle gamma gamma -> K_S^0 K_S^0 (arXiv:1307.7457, Table 8):
    #    Gamma_gg(f0(1710)) * B(K Kbar) = 12 +3+227 / -2-8 eV => 1sigma lower edge 3.8 eV
    belle_lo = 12.0 - math.hypot(2.0, 8.0)
    lat_gg_kk = G_G_gg * 0.40
    # 2) BESIII J/psi -> gamma gamma phi (arXiv:2401.00918, Table 3):
    #    f0(2200) observed at 6.3sigma with B(J/psi->gamma f0(2200)->gamma gamma phi) = (2.0 +- 0.4 +0.5/-0.7) x 10^-7
    b_g_ggphi = B_G * (G_G_gphi * 1e-6 / 0.150)
    b_g_ggphi_207 = B_G * (G_G_gphi * 1e-6 / 0.207)  # PDG f0(2200) width 207 MeV (2401.00918 Table 3)
    print("\nEM scalar checks:")
    print(
        f"  Belle (1307.7457 Table 8) f0(1710) Gamma_gg*B(KKbar) = 12 (+227/-8.2) eV "
        f"(1sigma lower: {belle_lo:.1f} eV) vs pure-glueball <= {lat_gg_kk:.2f} eV (ratio >= {belle_lo/lat_gg_kk:.0f}x)"
    )
    print(
        f"  BESIII (2401.00918 Table 3) f0(2200)->gamma phi product BF = 2.0e-7 (6.3sigma) "
        f"vs pure-glueball estimate {b_g_ggphi:.1e} at Gamma_G=150 MeV (ratio ~ {2.0e-7 / b_g_ggphi:.0f}x; "
        f"{b_g_ggphi_207:.1e}, ratio ~ {2.0e-7 / b_g_ggphi_207:.0f}x at PDG Gamma=207 MeV)"
    )
    assert belle_lo / lat_gg_kk > 15.0
    assert 2.0e-7 / b_g_ggphi > 30.0


# =============================================================================
# SECTION 6: 0++ VS 0-+ CONTRAST & UPDATED PARAMETER-FREE X(2370) PREDICTIONS
# =============================================================================
def kroll_wada_ratio(M_V: float, M_P: float, Lambda: float = None,
                     Gamma_V: float = 0.0, q_cut: float = None,
                     m_thresh: float = 0.0) -> float:
    """Exact QED Kroll-Wada integral for Gamma(V -> e+e- P) / Gamma(V -> gamma P) (M1).
    VMD form factor is strictly normalized to |F(0)|^2 = 1.
    """
    alpha_em = 1.0 / 137.035999084
    m_e = 0.000510998950
    q2_min = 4.0 * m_e**2 if q_cut is None else q_cut**2
    q2_max = (M_V - M_P) ** 2
    assert q2_min < q2_max

    def integrand(u: float) -> float:
        q2 = q2_min * math.exp(u)
        if q2 >= q2_max:
            return 0.0
        beta = math.sqrt(1.0 - 4.0 * m_e**2 / q2)
        lep = beta * (1.0 + 2.0 * m_e**2 / q2)
        kin_sq = (1.0 + q2 / (M_V**2 - M_P**2)) ** 2 - 4.0 * M_V**2 * q2 / (M_V**2 - M_P**2) ** 2
        if kin_sq <= 0.0:
            return 0.0
        if Lambda is None:
            ff_sq = 1.0
        elif m_thresh > 0.0 and Gamma_V > 0.0:
            if q2 > m_thresh**2:
                g_q = Gamma_V * (Lambda / math.sqrt(q2)) * ((q2 - m_thresh**2) / (Lambda**2 - m_thresh**2)) ** 1.5
            else:
                g_q = 0.0
            ff_sq = 1.0 / ((1.0 - q2 / Lambda**2) ** 2 + (math.sqrt(q2) * g_q / Lambda**2) ** 2)
        else:
            ff_sq = (1.0 + (Gamma_V / Lambda) ** 2) / ((1.0 - q2 / Lambda**2) ** 2 + (Gamma_V / Lambda) ** 2)
        return (alpha_em / (3.0 * math.pi)) * lep * (kin_sq**1.5) * ff_sq

    val, _ = integrate.quad(integrand, 0.0, math.log(q2_max / q2_min), epsrel=1e-10, limit=250)
    return val


def verify_pseudoscalar_sector(lat: dict) -> None:
    banner("SECTION 6: 0++ VS 0-+ CONTRAST & PARAMETER-FREE X(2370) PREDICTIONS")

    # --- 6A. Identical N_f=1 ensemble contrast (2607.17294 vs 2612.14556) ---
    leak_0pp, dleak_0pp = math.sin(math.radians(40.5)) ** 2, abs(math.sin(math.radians(81.0)) * math.radians(2.2))
    leak_0mp, dleak_0mp = 1.0 - 0.9840, 0.0056
    ratio_leak = leak_0pp / leak_0mp

    M_X, dM_X_hi, dM_X_lo = 2.359, 0.013, 0.014  # BESIII 2605.26495 combined
    G_X = 0.170                                   # +0.044/-0.029 GeV
    M_etac = 2.98455                              # +- 0.00078 GeV (BESIII 2510.15247)
    M_jpsi = 3.0969
    x_eta_G = 0.107                               # +- 0.015 GeV (Jiang et al. 2205.12541)
    x_c_phys, dx_c_phys = 0.049 / math.sqrt(2.0), 0.006 / math.sqrt(2.0)  # Zhang et al. 2107.12749 / sqrt(2)
    x_s_0mp_su3 = x_eta_G / math.sqrt(2.0)
    XG_0mp_est = math.sqrt(x_eta_G**2 + x_s_0mp_su3**2 + x_c_phys**2)

    xi_etap = (x_eta_G / (M_X - 0.958)) ** 2
    xi_etac = (x_c_phys / (M_etac - M_X)) ** 2
    xi_0mp_tot = xi_etap + xi_etac + leak_0mp
    xi_0pp = (math.sqrt(3) * lat["xs_phen"] / (1.710 - 1.480)) ** 2

    print("Identical N_f=1 ensemble (a_s~0.148 fm, m_eta_s=693 MeV; single-spacing proof-of-concept):")
    print(f"  0++ (2607.17294): mixing leakage = {leak_0pp*100:.1f} +- {dleak_0pp*100:.1f}%")
    print(
        f"  0-+ (2612.14556 Table S2): normalized overlap leakage = {leak_0mp*100:.2f} +- {dleak_0mp*100:.2f}% "
        f"(ratio 0++/0-+ = {ratio_leak:.1f}x)"
    )
    print("Full-QCD perturbative fragmentation parameter Xi = sum x_a^2 / (M_G - M_a)^2:")
    print(
        f"  0-+ : X_G(0-+) ~ {XG_0mp_est*1000:.1f} MeV | "
        f"Xi(eta')={xi_etap*100:.2f}%, Xi(eta_c)={xi_etac*100:.2f}%, "
        f"N_f=1 strange={leak_0mp*100:.2f}% => Xi_tot(0-+) ~ {xi_0mp_tot:.4f} (f_G > {(1-xi_0mp_tot)*100:.1f}%)"
    )
    print(
        f"  0++ (at kappa=1, rho=1): X_G(0++) = {math.sqrt(3)*lat['xs_phen']*1000:.1f} MeV => "
        f"Xi(0++) ~ {xi_0pp:.2f} (ratio Xi_0++ / Xi_0-+ ~ {xi_0pp/xi_0mp_tot:.0f}x)"
    )
    assert ratio_leak > 20.0
    assert xi_0mp_tot < 0.05
    assert xi_0pp > 1.0

    # --- 6B. BESIII July 2026 4-mode sum vs pure-glueball quenched lattice (1906.03666) ---
    # 2607.20366 Table I (units 10^-4):
    b4 = (3.25 + 3.20 + 1.94 + 0.39) * 1e-4
    db4_hi = math.sqrt(0.25**2 + 0.73**2 + 0.1**2 + 0.9**2 + 0.04**2 + 0.33**2 + 0.05**2 + 0.10**2) * 1e-4
    db4_lo = math.sqrt(0.25**2 + 0.75**2 + 0.1**2 + 1.0**2 + 0.04**2 + 0.88**2 + 0.05**2 + 0.10**2) * 1e-4
    db4_lo_corr = math.hypot(math.sqrt(0.25**2 + 0.1**2 + 0.04**2 + 0.05**2), 0.75 + 1.0 + 0.88 + 0.10) * 1e-4
    b_gui, db_gui = 2.31e-4, 0.90e-4  # Gui et al. 1906.03666 abstract (at m_G=2.395 GeV)
    z_pure_glue = (b4 - b_gui) / math.hypot(db4_lo, db_gui)
    # Consistent rescaling of 1906.03666 to BESIII combined M_X = 2.359 GeV:
    def _pg(m_val): return (M_jpsi**2 - m_val**2) / (2.0 * M_jpsi)
    fac_2359 = (_pg(M_X) / _pg(2.395)) ** 3 * ((M_jpsi + 2.395) / (M_jpsi + M_X)) ** 2
    b_gui_2359, db_gui_2359 = b_gui * fac_2359, db_gui * fac_2359
    z_pure_glue_2359 = (b4 - b_gui_2359) / math.hypot(db4_lo, db_gui_2359)
    z_pure_glue_corr = (b4 - b_gui) / math.hypot(db4_lo_corr, db_gui)
    z_pure_glue_2359_corr = (b4 - b_gui_2359) / math.hypot(db4_lo_corr, db_gui_2359)
    print(f"\nBESIII July 2026 4-mode sum (2607.20366 Table I): ({b4*1e4:.2f} +{db4_hi*1e4:.2f}/-{db4_lo*1e4:.2f}) x 10^-4")
    print(
        f"Pure-glueball quenched lattice (1906.03666, m_G=2.395 GeV): ({b_gui*1e4:.2f} +- {db_gui*1e4:.2f}) x 10^-4 "
        f"=> {b4/b_gui:.2f}x excess ({z_pure_glue:.2f}sigma uncorr / {z_pure_glue_corr:.2f}sigma 100%-corr syst)"
    )
    print(
        f"Rescaled consistently to M_X=2.359 GeV: ({b_gui_2359*1e4:.2f} +- {db_gui_2359*1e4:.2f}) x 10^-4 "
        f"=> {b4/b_gui_2359:.2f}x excess ({z_pure_glue_2359:.2f}sigma uncorr / {z_pure_glue_2359_corr:.2f}sigma 100%-corr syst, "
        f"conditional on BESIII local-fit BFs)"
    )
    assert abs(b4 - 8.78e-4) < 1e-7
    assert abs(z_pure_glue - 3.60) < 0.02
    assert abs(z_pure_glue_2359 - 3.27) < 0.02

    # --- 6C. Updated eta_c-X(2370) consistency with BESIII 2026 (2510.15247) & HPQCD (2305.06231) ---
    B_jpsi_etac = 0.0229
    B_etac_gg, dB_etac_gg = 2.28e-4, math.sqrt(0.01**2 + 0.04**2 + 0.18**2) * 1e-4
    G_etac, dG_etac = 29.74, math.hypot(0.17, 0.33)  # MeV
    G_etac_gg_exp = B_etac_gg * G_etac * 1e3         # keV
    dG_etac_gg_exp = G_etac_gg_exp * math.hypot(dB_etac_gg / B_etac_gg, dG_etac / G_etac)

    G_etac_gg_lat, dG_etac_gg_lat = 6.788, math.hypot(0.045, 0.041)  # keV (HPQCD 2305.06231)
    M_cc0, dM_cc0 = 1.227, 0.007   # GeV^-1 (Chen et al. 2605.01757 Eq. 6)
    M_G0, dM_G0 = 0.0090, 0.0016   # GeV^-1 (Chen et al. 2605.01757 Eq. 6)
    eps_G = M_G0 / M_cc0
    deps_G = eps_G * math.hypot(dM_G0 / M_G0, dM_cc0 / M_cc0)

    def pg(m_val): return (M_jpsi**2 - m_val**2) / (2.0 * M_jpsi)
    k_X = pg(M_X)
    k_etac = pg(M_etac)
    R_k = (k_X / k_etac) ** 3
    R_k_hi = (pg(M_X - dM_X_lo) / k_etac) ** 3 - R_k
    R_k_lo = R_k - (pg(M_X + dM_X_hi) / k_etac) ** 3
    R_k_old = (pg(2.395) / pg(2.9841)) ** 3  # 2605.01757 Eq. 8

    print("\nBESIII 2026 (2510.15247) vs HPQCD (2305.06231):")
    print(
        f"  Gamma_exp(eta_c -> gamma gamma) = {G_etac_gg_exp:.2f} +- {dG_etac_gg_exp:.2f} keV "
        f"vs HPQCD {G_etac_gg_lat:.3f} +- {dG_etac_gg_lat:.3f} keV "
        f"(diff = {(G_etac_gg_exp - G_etac_gg_lat)/math.hypot(dG_etac_gg_exp, dG_etac_gg_lat):+.2f}sigma)"
    )
    print(
        f"  Kinematic factor (k_X/k_etac)^3: old(2.395 GeV)={R_k_old:.1f} -> "
        f"updated(2.359 GeV)={R_k:.1f} (+{R_k_hi:.1f}/-{R_k_lo:.1f}) (+{(R_k/R_k_old-1)*100:.1f}%)"
    )
    print(f"  eps_G = M^(G)(0)/M^(cc)(0) = {eps_G:.5f} +- {deps_G:.5f}")
    assert abs(G_etac_gg_exp - 6.78) < 0.02
    assert abs(R_k_old - 177.5) < 0.5
    assert abs(R_k - 204.6) < 0.5

    th_lat_rad = x_c_phys / (M_etac - M_X)
    dth_lat_rad = dx_c_phys / (M_etac - M_X)
    print(
        f"  1/sqrt(2)-rescaled N_f=2->1 charm lattice (2107.12749 per 2605.01757 at M_X=2.359 GeV): "
        f"x_c = {x_c_phys*1000:.1f} +- {dx_c_phys*1000:.1f} MeV => "
        f"theta_gc = {math.degrees(th_lat_rad):.2f} +- {math.degrees(dth_lat_rad):.2f} deg"
    )

    print("\n--- Parameter-free correlation: B(J/psi -> gamma X) -> |theta_gc| & Gamma(X -> gamma gamma)_{cc-mix} ---")
    r_w = math.sqrt((M_X * G_X) / (M_etac * (G_etac * 1e-3)))
    for B_X, tag in [
        (8.78e-4, "4-mode strict lower bound"),
        (2.0e-3,  "plausible low (B_4PPP=44%)"),
        (5.0e-3,  "eta_c-like (B_4PPP=17.6%)"),
        (1.0e-2,  "high (B_4PPP=8.8%)"),
    ]:
        # Eq. (175): B_X / B_{J/psi->gamma eta_c} = R_k * (tan(theta_gc) -/+ eps_G)^2
        t_eff = math.sqrt(B_X / (R_k * B_jpsi_etac))
        t_lo = max(0.0, t_eff - eps_G)
        t_hi = t_eff + eps_G
        th_lo, th_hi = math.atan(t_lo), math.atan(t_hi)
        # Gamma(X->gg) / Gamma(eta_c->gg) = (M_X/M_etac)^3 * tan^2(theta_gc)
        Ggg_lo = (t_lo**2) * ((M_X / M_etac) ** 3) * G_etac_gg_lat * 1e3
        Ggg_hi = (t_hi**2) * ((M_X / M_etac) ** 3) * G_etac_gg_lat * 1e3
        # Full Zhang et al. (2107.12749) Gamma_etac / Gamma_cc envelope over |theta_gc| <= th_hi:
        sin_hi, cos_hi = math.sin(th_hi), math.cos(th_hi)
        rat_hi = (cos_hi / (1.0 - sin_hi * r_w)) ** 2
        rat_lo = (cos_hi / (1.0 + sin_hi * r_w)) ** 2
        print(
            f"  B_X={B_X:.2e} ({tag:26s}): "
            f"|theta_gc| in [{math.degrees(th_lo):4.2f}, {math.degrees(th_hi):4.2f}] deg | "
            f"Gamma(X->gg)_cc in [{Ggg_lo:4.2f}, {Ggg_hi:4.2f}] eV | "
            f"Gamma_etac/Gamma_cc in [{rat_lo:.2f}, {rat_hi:.2f}]"
        )

    # --- 6D. Exact QED Kroll-Wada Dalitz ratio & high-q^2 form-factor discriminator ---
    r_hpqcd_check = kroll_wada_ratio(3.0969, 2.9839, Lambda=None)
    assert abs(r_hpqcd_check - 0.006078421) < 1e-7

    q2_max_X = (M_jpsi - M_X) ** 2
    r_X_pt = kroll_wada_ratio(M_jpsi, M_X, Lambda=None)
    r_X_jpsi = kroll_wada_ratio(M_jpsi, M_X, Lambda=3.0969, Gamma_V=0.0)
    r_X_phi = kroll_wada_ratio(M_jpsi, M_X, Lambda=1.01946, Gamma_V=0.00425)
    r_X_rho = kroll_wada_ratio(M_jpsi, M_X, Lambda=0.77526, Gamma_V=0.1474, m_thresh=2.0 * 0.13957)

    t_pt = kroll_wada_ratio(M_jpsi, M_X, Lambda=None, q_cut=0.40)
    t_jpsi = kroll_wada_ratio(M_jpsi, M_X, Lambda=3.0969, Gamma_V=0.0, q_cut=0.40)
    t_phi = kroll_wada_ratio(M_jpsi, M_X, Lambda=1.01946, Gamma_V=0.00425, q_cut=0.40)
    t_rho = kroll_wada_ratio(M_jpsi, M_X, Lambda=0.77526, Gamma_V=0.1474, q_cut=0.40, m_thresh=2.0 * 0.13957)

    print("\nExact QED Kroll-Wada Dalitz ratio R_ee/gamma = B(J/psi -> e+e- P)/B(J/psi -> gamma P):")
    print(f"  Validation J/psi -> e+e- eta_c (F=1): {r_hpqcd_check:.9f} (HPQCD 2305.06231: 0.006078421)")
    print(f"  J/psi -> e+e- X(2370) (M_X=2.359 GeV, q^2_max={q2_max_X:.4f} GeV^2):")
    print(
        f"    Total ratio: Pointlike={r_X_pt:.6f} | J/psi-VMD={r_X_jpsi:.6f} (+{(r_X_jpsi/r_X_pt-1)*100:.2f}%) | "
        f"phi-VMD={r_X_phi:.6f} (+{(r_X_phi/r_X_pt-1)*100:.2f}%) | rho-VMD={r_X_rho:.6f} (+{(r_X_rho/r_X_pt-1)*100:.2f}%)"
    )
    print("    High-q^2 tail (m_ee > 0.40 GeV):")
    print(
        f"      Pointlike = {t_pt:.4e} | J/psi-VMD = {t_jpsi:.4e} ({t_jpsi/t_pt:.2f}x) | "
        f"phi-VMD = {t_phi:.4e} ({t_phi/t_pt:.2f}x) | rho-VMD = {t_rho:.4e} ({t_rho/t_pt:.2f}x)"
    )
    print(
        f"      Discriminator ratios (m_ee > 0.40 GeV): "
        f"rho-VMD / J/psi-VMD = {t_rho/t_jpsi:.2f}x | phi-VMD / J/psi-VMD = {t_phi/t_jpsi:.2f}x"
    )
    assert abs(r_X_pt - 0.008976) < 1e-5
    assert abs(t_rho / t_jpsi - 3.29) < 0.02
    assert abs(t_phi / t_jpsi - 1.69) < 0.02


def main() -> None:
    t0 = time.time()
    verify_exact_theorems()
    lat = verify_lattice_inputs()
    verify_three_state_bounds(lat)
    verify_fragmentation_and_lp(lat)
    verify_radiative_sum_rule()
    verify_pseudoscalar_sector(lat)
    dt = time.time() - t0
    banner(f"ALL VERIFICATION ASSERTIONS PASSED CLEANLY IN {dt:.2f} s")


if __name__ == "__main__":
    main()
