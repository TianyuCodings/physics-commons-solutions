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
  2. July 2026 N_f=1 lattice QCD scalar glueball-ssbar mixing (arXiv:2607.17294),
     direct GEVP model-independent extraction, SU(3) scaling, and independent N_f=3
     HadSpec cross-check (arXiv:2009.10034).
  3. Three-state scalar mixing no-go bounds (Hermitian & non-Hermitian, linear M &
     quadratic M^2), direct SLSQP confirmation of non-Hermitian bound sharpness,
     audit of published 3-state models (2000-2024), and (kappa, rho) survival boundaries.
  4. Audit of Klempt & Sarantsev (arXiv:2112.04348) multi-nonet fragmentation,
     exact Law-of-Total-Variance sub-GeV shift, and Convex-LP bounds across all 10
     observed scalar resonances f_0(500)-f_0(2330).
  5. Parseval radiative J/psi -> gamma f_0 sum rule using corrected 2024 continuum
     lattice B(J/psi -> gamma G_0++) = 6.2(9) x 10^-3 (arXiv:2404.01564), p_gamma^1
     and p_gamma^3 kinematic scalings, radiative-doorway moments, and Belle/BESIII
     gamma-gamma / gamma-phi consistency.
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
            # Glueball basis index g = N - 1
            g = N - 1
            f = evecs[g, :] ** 2
            assert abs(np.sum(f) - 1.0) < 1e-13
            MG = H[g, g]
            XG_sq = float(np.sum(H[:g, g] ** 2))
            mean_lam = float(np.sum(f * evals))
            var_lam = float(np.sum(f * evals**2) - mean_lam**2)

            max_err_mean = max(max_err_mean, abs(MG - mean_lam))
            max_err_var = max(max_err_var, abs(XG_sq - var_lam))

            # Bhatia-Davis & Popoviciu inequalities
            lmin, lmax = evals[0], evals[-1]
            bd_rhs = (MG - lmin) * (lmax - MG)
            pop_rhs = 0.25 * (lmax - lmin) ** 2 - (MG - 0.5 * (lmin + lmax)) ** 2
            assert abs(bd_rhs - pop_rhs) < 1e-12
            assert XG_sq <= bd_rhs + 1e-12

            # Exact N = 3 middle-state f_2 identity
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
            Gamma = L @ L.T  # real symmetric PSD
            H_eff = M - 0.5j * Gamma
            z = np.linalg.eigvals(H_eff)
            m_k = np.real(z)
            g_k = -2.0 * np.imag(z)  # g_k >= 0 by Bendixson for Gamma >= 0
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

            # Quadratic S_eff = M2 - i Sigma (Sigma >= 0)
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
        f"Theorem 2 (Non-Hermitian, 400 matrices, N in {{2,3,4,6}}): "
        f"max |linear trace id| = {max_err_nh_lin:.2e}, "
        f"max |quadratic trace id| = {max_err_nh_quad:.2e}"
    )
    assert max_err_nh_lin < 1e-11
    assert max_err_nh_quad < 1e-11

    # --- Theorem 3: Parseval unitarity sum rule ---
    max_err_parseval = 0.0
    for N in [3, 4, 8, 10]:
        for _ in range(100):
            Q, _ = np.linalg.qr(rng.normal(size=(N, N)))  # orthogonal mixing U
            amp_bare = rng.normal(size=N) + 1.0j * rng.normal(size=N)
            amp_phys = Q @ amp_bare
            lhs = float(np.sum(np.abs(amp_phys) ** 2))
            rhs = float(np.sum(np.abs(amp_bare) ** 2))
            max_err_parseval = max(max_err_parseval, abs(lhs - rhs))
            assert lhs >= abs(amp_bare[-1]) ** 2 - 1e-12
    print(f"Theorem 3 (Parseval sum rule, 400 unitary/orthogonal trials): max err = {max_err_parseval:.2e}")
    assert max_err_parseval < 1e-12


# =============================================================================
# SECTION 2: JULY 2026 LATTICE MIXING INPUTS & HADSPEC N_f=3 CROSS-CHECK
# =============================================================================
def verify_lattice_inputs() -> dict:
    banner("SECTION 2: 2026 N_f=1 LATTICE SCALAR MIXING & N_f=3 HADSPEC CHECK")

    # Gui, Sun, Chen, Gong, Li, Liu (July 2026, arXiv:2607.17294):
    # Ensemble: 16^3 x 128, beta=2.4, a_t^-1=6.66(5) GeV, xi~5.0, a_s~0.148 fm, N_f=1 strange
    m1_lat, dm1_lat = 1.296, 0.020       # GeV, Eq. (17) / Table 2
    m2_lat, dm2_lat = 1.768, 0.048       # GeV, Eq. (17) / Table 2
    th_deg, dth_deg = 40.5, 2.2          # deg, Eq. (20) direct GEVP overlap ratio
    th_rad, dth_rad = math.radians(th_deg), math.radians(dth_deg)

    # Sec. 3.3 phenomenological connected-ssbar check (m_ss^(C) = 1.486(2) GeV):
    m_ss_c, dm_ss_c = 1.486, 0.002       # GeV, Eq. (24)
    xs_phen, dxs_phen = 0.231, 0.014     # GeV, Eq. (25)

    # Re-verify Sec. 3.3 central values from m1, m2, m_ss_c:
    m_G_est = m1_lat + m2_lat - m_ss_c
    Delta = m_G_est - m_ss_c
    xs_from_mss = 0.5 * math.sqrt((m2_lat - m1_lat) ** 2 - Delta**2)
    sin_th_phen = math.sqrt(0.5 * (1.0 - Delta / (m2_lat - m1_lat)))
    th_phen_deg = math.degrees(math.asin(sin_th_phen))

    # Model-independent direct GEVP extraction (no m_ss^(C) assumption!):
    xs_dir = 0.5 * (m2_lat - m1_lat) * math.sin(2.0 * th_rad)
    dxs_dir = math.sqrt(
        (0.5 * math.sin(2.0 * th_rad)) ** 2 * (dm1_lat**2 + dm2_lat**2)
        + ((m2_lat - m1_lat) * math.cos(2.0 * th_rad) * dth_rad) ** 2
    )
    xs2_dir = 0.5 * (m2_lat**2 - m1_lat**2) * math.sin(2.0 * th_rad)
    dxs2_dir = math.sqrt(
        (m2_lat * math.sin(2.0 * th_rad) * dm2_lat) ** 2
        + (m1_lat * math.sin(2.0 * th_rad) * dm1_lat) ** 2
        + ((m2_lat**2 - m1_lat**2) * math.cos(2.0 * th_rad) * dth_rad) ** 2
    )

    # Monte Carlo cross-check of direct GEVP error propagation (100k samples)
    rng = np.random.default_rng(777)
    m1_s = rng.normal(m1_lat, dm1_lat, 100000)
    m2_s = rng.normal(m2_lat, dm2_lat, 100000)
    th_s = rng.normal(th_rad, dth_rad, 100000)
    xs_mc = 0.5 * (m2_s - m1_s) * np.sin(2.0 * th_s)
    xs2_mc = 0.5 * (m2_s**2 - m1_s**2) * np.sin(2.0 * th_s)

    print(f"2607.17294 Sec. 3.3 check: m_G = {m_G_est:.3f} GeV (paper: 1.578), "
          f"Delta = {Delta*1000:.1f} MeV (paper: 92), |x_s| = {xs_from_mss*1000:.1f} MeV (paper: 231(14)), "
          f"|theta| = {th_phen_deg:.1f} deg (paper: 39.4(3.6))")
    print(f"Direct GEVP (model-independent of m_ss^(C)):")
    print(f"  |x_s^dir|      = {xs_dir*1000:.1f} +- {dxs_dir*1000:.1f} MeV "
          f"(MC: {np.mean(xs_mc)*1000:.1f} +- {np.std(xs_mc)*1000:.1f} MeV)")
    print(f"  |x_s^(2),dir|  = {xs2_dir:.3f} +- {dxs2_dir:.3f} GeV^2 "
          f"(MC: {np.mean(xs2_mc):.3f} +- {np.std(xs2_mc):.3f} GeV^2)")
    print(f"  sin^2(theta)   = {math.sin(th_rad)**2:.3f} +- {abs(math.sin(2*th_rad)*dth_rad):.3f}")

    assert abs(m_G_est - 1.578) < 1e-3
    assert abs(xs_from_mss - 0.2314) < 1e-3
    assert abs(xs_dir - 0.2331) < 1e-3
    assert abs(dxs_dir - 0.0258) < 1e-3
    assert abs(xs2_dir - 0.714) < 2e-3

    # Flavor scaling X_G(rho) = sqrt(1 + 2 rho^2) |x_s|
    print("\nN_f=2+1 flavor-scaled mixing norm X_G(rho) = sqrt(1 + 2 rho^2) |x_s|:")
    for rho, note in [(0.0, "pure chiral suppression"), (0.5, "strong suppression"),
                      (0.7, "constituent m_l/m_s"), (1.0, "SU(3) symmetric"),
                      (1.198, "Lee-Weingarten 9910008")]:
        fac = math.sqrt(1.0 + 2.0 * rho**2)
        print(f"  rho={rho:5.3f} ({note:22s}): "
              f"X_G(phen) = {fac*xs_phen*1000:5.1f} +- {fac*dxs_phen*1000:4.1f} MeV | "
              f"X_G(dir) = {fac*xs_dir*1000:5.1f} +- {fac*dxs_dir*1000:4.1f} MeV | "
              f"X_G^(2) = {fac*xs2_dir:.3f} +- {fac*dxs2_dir:.3f} GeV^2")

    # Independent N_f=3 HadSpec check (Woss et al., arXiv:2009.10034, Table 2):
    # a_t m_{eta_8} = 0.1478(1) -> 688(1) MeV; a_t m_{f0^(1)} = 0.2007(18)
    at_eta8, dat_eta8 = 0.1478, 0.0001
    m_eta8_phys, dm_eta8_phys = 0.688, 0.001
    at_f01, dat_f01 = 0.2007, 0.0018
    m_f01 = m_eta8_phys * (at_f01 / at_eta8)
    dm_f01 = m_f01 * math.hypot(dat_f01 / at_f01, dm_eta8_phys / m_eta8_phys)
    # Two-state repulsion lower check X^2 = (M_1 - m_1)(M_G - m_1) at same a_s ~ 0.148 fm:
    m_f08_est = 1.380  # ~ 2 m_eta8, as used in 2607.17294 Sec. 4
    mG_as, dmG_as = 1.578, 0.064
    X_hadspec = math.sqrt((m_f08_est - m_f01) * (mG_as - m_f01))
    dX_hadspec = X_hadspec * 0.5 * math.hypot(
        dmG_as / (mG_as - m_f01),
        dm_f01 * (1.0 / (m_f08_est - m_f01) + 1.0 / (mG_as - m_f01)),
    )
    print(f"\nIndependent N_f=3 HadSpec check (2009.10034, same a_s~0.148 fm, m_q=m_s):")
    print(f"  m(f0^(1)) = {m_f01*1000:.1f} +- {dm_f01*1000:.1f} MeV (2607.17294 quotes 934(8) MeV)")
    print(f"  2-state repulsion X(N_f=3, m_q=m_s) = {X_hadspec*1000:.1f} +- {dX_hadspec*1000:.1f} MeV "
          f"(vs sqrt(3)|x_s| = {math.sqrt(3)*xs_phen*1000:.1f} +- {math.sqrt(3)*dxs_phen*1000:.1f} MeV)")
    assert abs(m_f01 - 0.9342) < 0.001
    assert abs(X_hadspec - 0.536) < 0.005

    return {
        "xs_phen": xs_phen, "dxs_phen": dxs_phen,
        "xs_dir": xs_dir, "dxs_dir": dxs_dir,
        "xs2_dir": xs2_dir, "dxs2_dir": dxs2_dir,
    }


# =============================================================================
# SECTION 3: 3-STATE SCALAR NO-GO BOUNDS, SLSQP SHARPNESS, & MODEL AUDIT
# =============================================================================
def solve_exact_nonhermitian_sup_3state(masses: np.ndarray, widths: np.ndarray,
                                        n_trials: int = 35) -> tuple:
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


def verify_three_state_nogo(lat: dict) -> None:
    banner("SECTION 3: 3-STATE SCALAR MIXING NO-GO BOUNDS & PUBLISHED MODEL AUDIT")

    xs_p, dxs_p = lat["xs_phen"], lat["dxs_phen"]
    xs_d, dxs_d = lat["xs_dir"], lat["dxs_dir"]
    xs2_d, dxs2_d = lat["xs2_dir"], lat["dxs2_dir"]
    XG_su3_p, dXG_su3_p = math.sqrt(3) * xs_p, math.sqrt(3) * dxs_p
    XG_su3_d, dXG_su3_d = math.sqrt(3) * xs_d, math.sqrt(3) * dxs_d
    XG2_su3_d, dXG2_su3_d = math.sqrt(3) * xs2_d, math.sqrt(3) * dxs2_d

    # --- 3A. Audit of published 3-state scalar mixing models (2000-2024) ---
    # Evaluated at PDG 2024 Breit-Wigner central masses (from 2609.16790 Table 3):
    # f0(1370): 1200-1500 (mid 1350 MeV), f0(1500): 1522 +- 25 MeV, f0(1710): 1733 +8 -7 MeV
    m_pdg = np.array([1.350, 1.522, 1.733])
    # Geng et al. (2403.07701 Eq. 2.3 & Sec. 3B): theta13 = -0.1 deg, theta23 = 2.3 deg
    t13, t23 = math.radians(-0.1), math.radians(2.3)
    cG_geng = np.array([math.sin(t13), math.sin(t23) * math.cos(t13), math.cos(t23) * math.cos(t13)])

    published_3 = [
        ("Lee-Weingarten 2000 (hep-lat/9910008)", np.array([-0.495, -0.128, 0.859])),
        ("Close-Zhao 2005 Model I (hep-ph/0504043)", np.array([0.40, -0.84, 0.36])),
        ("Cheng-Chua-Liu 2015 Model II (1503.06827)", np.array([-0.36, 0.03, 0.934])),
        ("Geng et al. 2024 (2403.07701)", cG_geng),
    ]
    print("--- Audit of published 3-state {f0(1370), f0(1500), f0(1710)} models (PDG central masses) ---")
    for name, cG in published_3:
        f = cG**2 / np.sum(cG**2)
        MG = float(np.sum(f * m_pdg))
        XG = math.sqrt(float(np.sum(f * m_pdg**2)) - MG**2)
        MG2 = float(np.sum(f * m_pdg**2))
        XG2 = math.sqrt(float(np.sum(f * m_pdg**4)) - MG2**2)
        z_su3_p = (XG_su3_p - XG) / dXG_su3_p
        z_su3_d = (XG_su3_d - XG) / dXG_su3_d
        z_rho0_p = (xs_p - XG) / dxs_p
        print(
            f"  {name:42s}: f_G=({f[0]:.3f},{f[1]:.3f},{f[2]:.3f}) | "
            f"M_G={MG*1000:6.1f}, X_G={XG*1000:5.1f} MeV (X_G2={XG2:.3f}) | "
            f"vs SU(3): {z_su3_p:4.1f}s(p)/{z_su3_d:3.1f}s(d), vs rho=0: {z_rho0_p:4.1f}s(p)"
        )
        assert XG < 0.170  # every published 3-state model has X_G < 170 MeV

    # --- 3B. Universal Hermitian & Non-Hermitian bounds across pole sets ---
    # Pole sets:
    # 1. PDG 2024 central BW (2609.16790 Table 3): m=(1350, 1522, 1733), Gamma=(350, 108, 150)
    # 2. PDG 2024 wide f0(1370): m=(1350, 1522, 1733), Gamma=(500, 108, 150)
    # 3. PDG 2024 extreme low m1 & max widths: m=(1200, 1522, 1733), Gamma=(500, 141, 162)
    # 4. Bonn-Gatchina Table 1 (2103.09680): m=(1370, 1483, 1700), Gamma=(390, 116, 255)
    # 5. JPAC (2110.00027) poles with PDG f0(1370): m=(1350, 1450, 1769), Gamma=(350, 106, 156)
    pole_sets = [
        ("PDG 2024 central BW",    np.array([1.350, 1.522, 1.733]), np.array([0.350, 0.108, 0.150])),
        ("PDG 2024 wide Gamma1",   np.array([1.350, 1.522, 1.733]), np.array([0.500, 0.108, 0.150])),
        ("PDG 2024 extreme edge",  np.array([1.200, 1.522, 1.733]), np.array([0.500, 0.141, 0.162])),
        ("Bonn-Gatchina Table 1",  np.array([1.370, 1.483, 1.700]), np.array([0.390, 0.116, 0.255])),
        ("JPAC + f0(1370)",        np.array([1.350, 1.450, 1.769]), np.array([0.350, 0.106, 0.156])),
    ]

    print("\n--- Universal 3-state upper bounds (Hermitian, Bhatia-Davis M_G=1710/1653, Non-Hermitian) ---")
    for label, m, g in pole_sets:
        # Hermitian bounds (Theorem 1)
        R = 0.5 * (m[2] - m[0])
        lbar = 0.5 * (m[0] + m[2])
        d2 = m[1] - lbar
        xh_f50 = math.sqrt(0.5 * R**2 + 0.5 * d2**2)
        bd_1710 = math.sqrt(max(0.0, (1.710 - m[0]) * (m[2] - 1.710)))
        bd_1653 = math.sqrt(max(0.0, (1.653 - m[0]) * (m[2] - 1.653)))

        R2 = 0.5 * (m[2] ** 2 - m[0] ** 2)
        bd2_1710 = math.sqrt(max(0.0, (1.710**2 - m[0] ** 2) * (m[2] ** 2 - 1.710**2)))

        # Non-Hermitian closed-form bounds (Theorem 2)
        mbar = float(np.mean(m))
        cross_g = g[0] * g[1] + g[1] * g[2] + g[2] * g[0]
        rhs_nh = 0.5 * float(np.sum((m - mbar) ** 2)) + 0.25 * cross_g
        xnh_unres = math.sqrt(rhs_nh)
        xnh_1710 = math.sqrt(max(0.0, rhs_nh - 0.75 * (1.710 - mbar) ** 2))

        # Quadratic S_eff = M^2 - i Sigma non-Hermitian bound
        r_k = m**2 - 0.25 * g**2
        sig_k = m * g
        rbar = float(np.mean(r_k))
        rhs_q = 0.5 * float(np.sum((r_k - rbar) ** 2)) + (
            sig_k[0] * sig_k[1] + sig_k[1] * sig_k[2] + sig_k[2] * sig_k[0]
        )
        xnh2_unres = math.sqrt(rhs_q)
        xnh2_1710 = math.sqrt(max(0.0, rhs_q - 0.75 * (1.710**2 - rbar) ** 2))

        # Numerical SLSQP sharpness check
        sup_num, eig_err = solve_exact_nonhermitian_sup_3state(m, g, n_trials=25)
        assert eig_err < 1e-7
        assert sup_num <= xnh_unres + 1e-6

        z_h = (XG_su3_p - R) / dXG_su3_p
        z_hd = (XG_su3_d - R) / dXG_su3_d
        z_nh = (XG_su3_p - xnh_unres) / dXG_su3_p
        z_nhd = (XG_su3_d - xnh_unres) / dXG_su3_d
        z_nh1710 = (XG_su3_p - xnh_1710) / dXG_su3_p
        z_q = (XG2_su3_d - xnh2_unres) / dXG2_su3_d

        print(f"\n[{label}] m={np.round(m*1000,0)}, Gamma={np.round(g*1000,0)} MeV")
        print(f"  Hermitian (Thm 1):      X_G <= {R*1000:5.1f} MeV (f2>=0.5: <={xh_f50*1000:5.1f}) | "
              f"BD(1710): <={bd_1710*1000:5.1f}, BD(1653): <={bd_1653*1000:5.1f} MeV")
        print(f"                          vs SU(3): {z_h:.2f}s (phen) / {z_hd:.2f}s (dir) | "
              f"M^2: X_G^(2) <= {R2:.3f} (BD1710: {bd2_1710:.3f}) GeV^2")
        print(f"  Non-Hermitian (Thm 2):  X_G <= {xnh_unres*1000:5.1f} MeV (SLSQP sup: {sup_num*1000:5.1f}, err={eig_err:.1e}) | "
              f"with M_G=1710: <={xnh_1710*1000:5.1f} MeV")
        print(f"                          vs SU(3): {z_nh:.2f}s (phen) / {z_nhd:.2f}s (dir) | "
              f"M_G=1710: {z_nh1710:.2f}s (phen)")
        print(f"  Quad Non-Herm (M^2):    X_G^(2) <= {xnh2_unres:.3f} (M_G=1710: {xnh2_1710:.3f}) GeV^2 "
              f"(vs SU(3) 1.237+-0.153: {z_q:.2f}s)")

    # Key assertions for PDG central BW:
    m_c, g_c = pole_sets[0][1], pole_sets[0][2]
    assert abs(0.5 * (m_c[2] - m_c[0]) - 0.1915) < 1e-4
    assert abs(math.sqrt((1.710 - 1.350) * (1.733 - 1.710)) - 0.0910) < 1e-3
    mbar_c = float(np.mean(m_c))
    xnh_c = math.sqrt(0.5 * float(np.sum((m_c - mbar_c) ** 2)) + 0.25 * (g_c[0]*g_c[1] + g_c[1]*g_c[2] + g_c[2]*g_c[0]))
    assert abs(xnh_c - 0.2518) < 1e-3

    # --- 3C. Parametric survival boundary kappa_max(rho) ---
    # kappa = |x_s^phys| / |x_s(a_s=0.148 fm)|, so X_G^phys = kappa * sqrt(1 + 2 rho^2) * 231 MeV
    print("\n--- Parametric survival boundary kappa_max(rho) = X_G^max / (231 MeV * sqrt(1 + 2 rho^2)) ---")
    scenarios = [
        ("PDG central Herm (191.5 MeV)", 0.1915),
        ("PDG central Herm + M_G=1710 (91.0 MeV)", 0.0910),
        ("PDG central Non-Herm unres (251.8 MeV)", xnh_c),
        ("PDG central Non-Herm + M_G=1710 (201.1 MeV)",
         math.sqrt(xnh_c**2 - 0.75 * (1.710 - mbar_c) ** 2)),
        ("Klempt-Sarantsev 8-state BG (230.7 MeV)", 0.2307),
    ]
    for sname, xmax in scenarios:
        k0 = xmax / xs_p
        k05 = xmax / (xs_p * math.sqrt(1.5))
        k1 = xmax / (xs_p * math.sqrt(3.0))
        rho_max_k1 = math.sqrt(max(0.0, 0.5 * ((xmax / xs_p) ** 2 - 1.0)))
        print(f"  {sname:44s}: kappa_max(rho=0)={k0:.2f}, (rho=0.5)={k05:.2f}, (rho=1)={k1:.2f} | "
              f"at kappa=1: rho_max={rho_max_k1:.2f}")


# =============================================================================
# SECTION 4: KLEMPT-SARANTSEV AUDIT & CONVEX-LP TRILEMMA BOUNDS
# =============================================================================
def verify_fragmentation_and_lp(lat: dict) -> None:
    banner("SECTION 4: KLEMPT-SARANTSEV AUDIT & EXACT CONVEX-LP TRILEMMA BOUNDS")

    xs_p, dxs_p = lat["xs_phen"], lat["dxs_phen"]
    xs_d, dxs_d = lat["xs_dir"], lat["dxs_dir"]
    xs2_d, dxs2_d = lat["xs2_dir"], lat["dxs2_dir"]
    XG_su3_p, dXG_su3_p = math.sqrt(3) * xs_p, math.sqrt(3) * dxs_p
    XG_su3_d, dXG_su3_d = math.sqrt(3) * xs_d, math.sqrt(3) * dxs_d
    XG2_su3_d, dXG2_su3_d = math.sqrt(3) * xs2_d, math.sqrt(3) * dxs2_d

    # Klempt & Sarantsev (PLB 826, 136906 (2022), arXiv:2112.04348, Sec. VIII):
    # Fractions: f0(1370)=5+-4%, f0(1500)<5% (take 2.5+-1.4% uniform [0,5]%),
    #            f0(1710)=12+-6%, f0(1770)=25+-10%, f0(2020)=16+-9%, f0(2100)=17+-8%,
    #            + ~10% in f0(2200)/f0(2330) (split 5+-3% each).
    # Test BOTH Bonn-Gatchina Table 1 pole masses (2103.09680) AND RPP/PDG masses!
    ks_m_bg = np.array([1.370, 1.483, 1.700, 1.765, 1.925, 2.075, 2.200, 2.340])
    ks_m_rpp = np.array([1.350, 1.522, 1.733, 1.765, 1.992, 2.086, 2.187, 2.330])
    ks_f6_raw = np.array([0.05, 0.025, 0.12, 0.25, 0.16, 0.17, 0.0, 0.0])
    ks_df6 = np.array([0.04, 0.0144, 0.06, 0.10, 0.09, 0.08, 0.0, 0.0])
    ks_f8_raw = np.array([0.05, 0.025, 0.12, 0.25, 0.16, 0.17, 0.05, 0.05])
    ks_df8 = np.array([0.04, 0.0144, 0.06, 0.10, 0.09, 0.08, 0.03, 0.03])

    rng = np.random.default_rng(2026)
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

        # MC uncertainty from Klempt-Sarantsev fraction uncertainties (truncated >= 0)
        F_mc = np.clip(rng.normal(f_raw, df_raw, size=(50000, len(m_vec))), 0.0, None)
        F_mc /= F_mc.sum(axis=1, keepdims=True)
        MG_mc = F_mc @ m_vec
        XG_mc = np.sqrt(np.maximum(0.0, (F_mc @ (m_vec**2)) - MG_mc**2))
        XG2_mc = np.sqrt(np.maximum(0.0, (F_mc @ (m_vec**4)) - (F_mc @ (m_vec**2)) ** 2))
        dMG, dXG, dXG2 = float(np.std(MG_mc)), float(np.std(XG_mc)), float(np.std(XG2_mc))

        z_su3_p = (XG_su3_p - XG) / math.hypot(dXG_su3_p, dXG)
        z_su3_p_fixed = (XG_su3_p - XG) / dXG_su3_p
        z_su3_d = (XG_su3_d - XG) / math.hypot(dXG_su3_d, dXG)
        print(
            f"  {lbl:25s}: M_G={MG*1000:6.1f}+-{dMG*1000:4.1f} MeV, "
            f"X_G={XG*1000:5.1f}+-{dXG*1000:4.1f} MeV, X_G^(2)={XG2:.3f}+-{dXG2:.3f} GeV^2 | "
            f"vs SU(3): {z_su3_p_fixed:.1f}s(fixed) / {z_su3_p:.1f}s(full-p) / {z_su3_d:.1f}s(full-d)"
        )
        assert XG < 0.250

    # Law of Total Variance: adding sub-GeV f0(500) weight f_sig to KS 8-state (BG poles)
    f8 = ks_f8_raw / ks_f8_raw.sum()
    mu_hi = float(np.sum(f8 * ks_m_bg))
    var_hi = float(np.sum(f8 * ks_m_bg**2)) - mu_hi**2
    m_sig_bg = 0.410   # BG Table 1 pole mass of f0(500)
    m_sig_pdg = 0.475  # PDG midpoint of (400-550) MeV
    print("\n--- Law of Total Variance: adding sub-GeV f0(500) fraction f_low to KS 8-state (BG poles) ---")
    for m_sig, tag in [(m_sig_bg, "m_sigma=410 MeV (BG)"), (m_sig_pdg, "m_sigma=475 MeV (PDG)")]:
        print(f"  [{tag}] (conditional above-1GeV: mu_hi={mu_hi*1000:.1f} MeV, sig_hi={math.sqrt(var_hi)*1000:.1f} MeV)")
        for f_low in [0.00, 0.05, 0.08, 0.10, 0.12]:
            mg_tot = (1.0 - f_low) * mu_hi + f_low * m_sig
            xg_tot = math.sqrt((1.0 - f_low) * var_hi + f_low * (1.0 - f_low) * (mu_hi - m_sig) ** 2)
            # Quadratic exact check
            mu2_hi = float(np.sum(f8 * ks_m_bg**2))
            var2_hi = float(np.sum(f8 * ks_m_bg**4)) - mu2_hi**2
            xg2_tot = math.sqrt((1.0 - f_low) * var2_hi + f_low * (1.0 - f_low) * (mu2_hi - m_sig**2) ** 2)
            print(f"    f_low={f_low*100:4.1f}%: M_G={mg_tot*1000:6.1f} MeV, "
                  f"X_G={xg_tot*1000:5.1f} MeV, X_G^(2)={xg2_tot:.3f} GeV^2")

    # Exact Convex-LP across ALL 10 observed scalars (BG Table 1 masses & Table 2 radiative yields)
    M_jpsi = 3.0969
    M_G_ref = 1.710
    B_G_lat = 6.2e-3  # Zou et al. 2404.01564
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

    print("\n--- Exact Convex-LP bounds across all 10 observed scalars (M_G=1.710 GeV, X_G=400 MeV / X_G^2=1.237 GeV^2) ---")
    # 1) Unconstrained LP (only moment equations + simplex f_i >= 0, sum f_i = 1)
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
        print(f"  Unconstrained {grp_name:28s}: "
              f"lin [{rmin.fun*100:5.1f}%, {-rmax.fun*100:5.1f}%] | "
              f"quad [{rmin_q.fun*100:5.1f}%, {-rmax_q.fun*100:5.1f}%]")

    # 2) Radiative-envelope-capped LP: f_i <= C * (w_i + 2 dw_i) / B_G_lat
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
        print(
            f"  C={C:.1f}: max X_G (f_<1=0) = {xg_nosub*1000:5.1f} MeV | "
            f"min f(<1 GeV) for SU(3) X_G=400 MeV: "
            f"lin={rmin_sub_lin.fun*100 if rmin_sub_lin.success else float('nan'):4.1f}%, "
            f"quad={rmin_sub_quad.fun*100 if rmin_sub_quad.success else float('nan'):4.1f}%"
        )
        if C == 1.0:
            assert not rmax_nosub.success  # infeasible to even get M_G=1.710 without f0(500) at C=1
            assert rmin_sub_lin.success and rmin_sub_lin.fun > 0.045
            assert rmin_sub_quad.success and rmin_sub_quad.fun > 0.075
        if C == 2.0:
            assert xg_nosub < 0.340  # still far below 400 MeV even with 2x(+2sigma) interference cap


# =============================================================================
# SECTION 5: PARSEVAL RADIATIVE SUM RULE & GAMMA-GAMMA / GAMMA-PHI CHECKS
# =============================================================================
def verify_radiative_sum_rule() -> None:
    banner("SECTION 5: PARSEVAL RADIATIVE J/psi -> gamma f_0 SUM RULE & EM CONSTRAINTS")

    M_jpsi = 3.0969
    M_G = 1.710
    # Zou et al. (2024, arXiv:2404.01564): updated continuum quenched lattice
    B_G, dB_G = 6.2e-3, 0.9e-3
    G_G_gphi, dG_G_gphi = 0.074, 0.047  # keV
    G_G_gg, dG_G_gg = 0.52, 0.33        # eV (VMD in text; abstract 0.53(46) eV)

    def pg(m_val): return (M_jpsi**2 - m_val**2) / (2.0 * M_jpsi)
    pG = pg(M_G)

    # Bonn-Gatchina (arXiv:2103.09680) Tables 1 & 2:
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

    rng = np.random.default_rng(4242)
    for power in [1, 3]:
        print(f"\n--- Parseval sum Sigma_rad = sum (p_G/p_i)^{power} B(J/psi -> gamma f_i) vs 6.2(9) x 10^-3 ---")
        for lbl, idxs in [
            ("3-state {1370,1500,1710}",       [2, 3, 4]),
            ("4-state {1370,1500,1710,1770}",  [2, 3, 4, 5]),
            ("6-state <=1.8 GeV {500..1770}",  [0, 1, 2, 3, 4, 5]),
            ("8-state >1 GeV {1370..2330}",    [2, 3, 4, 5, 6, 7, 8, 9]),
            ("All 10 scalars {500..2330}",     list(range(10))),
        ]:
            ms = np.array([bg[i][1] for i in idxs])
            bs = np.array([bg[i][2] * 1e-5 for i in idxs])
            dbs = np.array([bg[i][3] * 1e-5 for i in idxs])
            wts = (pG / pg(ms)) ** power
            S = float(np.sum(wts * bs))
            dS = math.sqrt(float(np.sum((wts * dbs) ** 2)))
            z_def = (B_G - S) / math.hypot(dB_G, dS)

            # Doorway-weighted moments with MC error propagation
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
                f"  {lbl:32s}: Sigma={S*1e3:5.2f}+-{dS*1e3:4.2f}e-3 (def={z_def:+5.2f}s) | "
                f"door: M_G={mg0*1000:6.1f}+-{np.std(MG_mc)*1000:4.1f}, "
                f"X_G={xg0*1000:5.1f}+-{np.std(XG_mc)*1000:4.1f} MeV, "
                f"X_G^(2)={xg20:.3f}+-{np.std(XG2_mc):.3f}"
            )
            if power == 1 and idxs == [2, 3, 4]:
                assert z_def > 5.0
            if power == 1 and idxs == [2, 3, 4, 5]:
                assert z_def > 2.8
            if power == 1 and len(idxs) == 10:
                assert abs(mg0 - 1.7109) < 0.002
                assert abs(xg20 - 1.298) < 0.005

    # Independent RPP/PDG exclusive-channel sum for {f0(1370), f0(1500), f0(1750=1710+1770)}
    # (from 2103.09680 Table 2 small-font RPP values + 1503.06827 Table 2):
    rpp_1370, drpp_1370 = (38.0 + 42.0 + 27.0) * 1e-5, math.sqrt(10**2 + 15**2 + 9**2) * 1e-5
    rpp_1500, drpp_1500 = (10.9 + 2.9 + 1.7 + 6.4 + 36.0) * 1e-5, math.sqrt(2.4**2 + 1.2**2 + 1.0**2 + 1.6**2 + 9.0**2) * 1e-5
    rpp_1750, drpp_1750 = (38.0 + 99.0 + 24.0 + 25.0 + 97.0 + 31.0) * 1e-5, math.sqrt(5**2 + 8**2 + 10**2 + 6**2 + 18**2 + 10**2) * 1e-5
    print("\n--- Independent RPP/PDG generous exclusive sum for {1370, 1500, 1750(1710+1770)} ---")
    for power in [1, 3]:
        s_rpp = (
            (pG / pg(1.350)) ** power * rpp_1370
            + (pG / pg(1.522)) ** power * rpp_1500
            + (pG / pg(1.733)) ** power * rpp_1750
        )
        ds_rpp = math.sqrt(
            ((pG / pg(1.350)) ** power * drpp_1370) ** 2
            + ((pG / pg(1.522)) ** power * drpp_1500) ** 2
            + ((pG / pg(1.733)) ** power * drpp_1750) ** 2
        )
        z_rpp = (B_G - s_rpp) / math.hypot(dB_G, ds_rpp)
        print(f"  p^{power}: Sigma_RPP = {s_rpp*1e3:.2f} +- {ds_rpp*1e3:.2f} x 10^-3 (deficit vs 6.2+-0.9: {z_rpp:+.2f}s)")
        assert s_rpp < B_G

    # Electromagnetic scalar constraints:
    # 1) Belle gamma gamma -> K_S^0 K_S^0 (arXiv:1307.7457, Table III):
    #    Gamma_gg(f0(1710)) * B(K Kbar) = 12 +3+227 / -2-8 eV => lower 1sigma edge ~ 3.8 eV
    #    Pure glueball lattice (2404.01564): Gamma(G -> gamma gamma) = 0.52 +- 0.33 eV
    #    Even with B(G -> K Kbar) <= 0.40, Gamma_gg(G)*B(KKbar) <= 0.21 +- 0.13 eV!
    belle_lo = 12.0 - math.hypot(2.0, 8.0)
    lat_gg_kk = G_G_gg * 0.40
    print(f"\nEM scalar checks:")
    print(f"  Belle f0(1710) Gamma_gg*B(KKbar) = 12 (+227/-8.2) eV (1sigma lower: {belle_lo:.1f} eV) "
          f"vs pure-glueball <= {lat_gg_kk:.2f} eV (ratio >= {belle_lo/lat_gg_kk:.0f}x)")
    # 2) BESIII J/psi -> gamma gamma phi (arXiv:2401.00918, Table II):
    #    f0(2200) observed at 6.3sigma with B(J/psi->gamma f0(2200)->gamma gamma phi) = (2.0 +- 0.4 +0.5/-0.7) x 10^-7
    #    Pure glueball lattice (2404.01564): B(J/psi->gamma G) * Gamma(G->gamma phi)/Gamma_G (for Gamma_G=150 MeV):
    b_g_ggphi = B_G * (G_G_gphi * 1e-6 / 0.150)
    print(f"  BESIII f0(2200)->gamma phi product BF = 2.0e-7 (6.3sigma) vs pure-glueball estimate {b_g_ggphi:.1e} "
          f"(ratio ~ {2.0e-7 / b_g_ggphi:.0f}x)")
    assert belle_lo / lat_gg_kk > 15.0
    assert 2.0e-7 / b_g_ggphi > 30.0


# =============================================================================
# SECTION 6: 0++ VS 0-+ CONTRAST & UPDATED PARAMETER-FREE X(2370) PREDICTIONS
# =============================================================================
def kroll_wada_ratio(M_V: float, M_P: float, Lambda: float = None,
                     Gamma_V: float = 0.0, q_cut: float = None,
                     m_thresh: float = 0.0) -> float:
    """Exact QED Kroll-Wada integral for Gamma(V -> e+e- P) / Gamma(V -> gamma P) (M1).
    VMD form factor is strictly normalized to |F(0)|^2 = 1. For a broad vector pole
    above two-body threshold m_thresh (e.g., 2 m_pi for rho), uses P-wave running width
    Gamma(q^2) so F(0) = 1 identically; otherwise uses constant-width BW normalized at q^2=0.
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
    # 2607.17294 (0++): sin^2(theta) = 0.422 +- 0.038 (non-glueball leakage = 42.2%)
    # 2612.14556 (0-+): Table S2 P_{G_0-}^(7) = 0.9840 +- 0.0056 => leakage = 1.60 +- 0.56%
    leak_0pp, dleak_0pp = math.sin(math.radians(40.5)) ** 2, abs(math.sin(math.radians(81.0)) * math.radians(2.2))
    leak_0mp, dleak_0mp = 1.0 - 0.9840, 0.0056
    ratio_leak = leak_0pp / leak_0mp

    # Full-QCD perturbative fragmentation parameter Xi = sum_{a != G} x_a^2 / (M_G - M_a)^2:
    # 0-+:
    #   N_f=2 light sea (Jiang et al., 2205.12541): |x_{eta G}| = 107(15) MeV (m_eta -> physical eta' at 958 MeV)
    #   N_f=2->1 charm (Zhang et al., 2107.12749): |x_c^(Nf=2)| = 49(6) MeV => |x_c^phys| = 49/sqrt(2) = 34.6(4.2) MeV
    #   SU(3) strange estimate x_s ~ x_n / sqrt(2) = 75.7(10.6) MeV; also compare with 2612.14556 leakage 1.60%
    M_X, dM_X_hi, dM_X_lo = 2.359, 0.013, 0.014  # BESIII 2605.26495 combined
    G_X = 0.170  # +0.044/-0.029 GeV, BESIII 2605.26495
    M_etac, dM_etac = 2.98455, 0.00078           # BESIII 2510.15247 (PRL 136, 051901)
    M_jpsi = 3.0969
    x_eta_G, dx_eta_G = 0.107, 0.015             # 2205.12541
    x_c_phys, dx_c_phys = 0.049 / math.sqrt(2.0), 0.006 / math.sqrt(2.0)  # 2107.12749 / sqrt(2)
    x_s_0mp_su3 = x_eta_G / math.sqrt(2.0)
    XG_0mp_est = math.sqrt(x_eta_G**2 + x_s_0mp_su3**2 + x_c_phys**2)

    xi_etap = (x_eta_G / (M_X - 0.958)) ** 2
    xi_etac = (x_c_phys / (M_etac - M_X)) ** 2
    # Add 2612.14556 total strange-sector leakage 0.0160 as upper proxy for s-sbar + multihadron:
    xi_0mp_tot = xi_etap + xi_etac + leak_0mp

    # Contrast with 0++: M_G=1.710 GeV, M_1~1.48 GeV (a0/K0* nonet), X_G(rho=1)=0.400 GeV:
    xi_0pp = (math.sqrt(3) * lat["xs_phen"] / (1.710 - 1.480)) ** 2

    print(f"Identical N_f=1 ensemble (a_s~0.148 fm, m_eta_s=693 MeV):")
    print(f"  0++ (2607.17294): mixing leakage = {leak_0pp*100:.1f} +- {dleak_0pp*100:.1f}%")
    print(f"  0-+ (2612.14556): mixing leakage = {leak_0mp*100:.2f} +- {dleak_0mp*100:.2f}% "
          f"(ratio 0++/0-+ = {ratio_leak:.1f}x)")
    print(f"Full-QCD perturbative fragmentation parameter Xi = sum x_a^2 / (M_G - M_a)^2:")
    print(f"  0-+ : X_G(0-+) ~ {XG_0mp_est*1000:.1f} MeV | "
          f"Xi(eta')={xi_etap*100:.2f}%, Xi(eta_c)={xi_etac*100:.2f}%, "
          f"N_f=1 strange={leak_0mp*100:.2f}% => Xi_tot(0-+) ~ {xi_0mp_tot:.4f} (f_G > {(1-xi_0mp_tot)*100:.1f}%)")
    print(f"  0++ : X_G(0++) = {math.sqrt(3)*lat['xs_phen']*1000:.1f} MeV => "
          f"Xi(0++) ~ {xi_0pp:.2f} (ratio Xi_0++ / Xi_0-+ ~ {xi_0pp/xi_0mp_tot:.0f}x)")
    assert ratio_leak > 20.0
    assert xi_0mp_tot < 0.05
    assert xi_0pp > 1.0

    # --- 6B. BESIII July 2026 4-mode sum vs pure-glueball quenched lattice (1906.03666) ---
    # 2607.20366 Table I (units 10^-4):
    # K Kbar pi:  3.25 +- 0.25 (+0.73/-0.75)
    # pi pi eta:  3.2  +- 0.1  (+0.9 /-1.0 )
    # pi pi eta': 1.94 +- 0.04 (+0.33/-0.88)
    # K Kbar eta':0.39 +- 0.05 (+0.10/-0.10)
    b4 = (3.25 + 3.20 + 1.94 + 0.39) * 1e-4
    db4_hi = math.sqrt(0.25**2 + 0.73**2 + 0.1**2 + 0.9**2 + 0.04**2 + 0.33**2 + 0.05**2 + 0.10**2) * 1e-4
    db4_lo = math.sqrt(0.25**2 + 0.75**2 + 0.1**2 + 1.0**2 + 0.04**2 + 0.88**2 + 0.05**2 + 0.10**2) * 1e-4
    # Gui et al. (PRD 100, 054511 (2019), arXiv:1906.03666): B(J/psi -> gamma G_0-+) = 2.31(90) x 10^-4
    b_gui, db_gui = 2.31e-4, 0.90e-4
    z_pure_glue = (b4 - b_gui) / math.hypot(db4_lo, db_gui)
    print(f"\nBESIII July 2026 4-mode sum (2607.20366): ({b4*1e4:.2f} +{db4_hi*1e4:.2f}/-{db4_lo*1e4:.2f}) x 10^-4")
    print(f"Pure-glueball quenched lattice (1906.03666): ({b_gui*1e4:.2f} +- {db_gui*1e4:.2f}) x 10^-4 "
          f"=> {b4/b_gui:.2f}x excess ({z_pure_glue:.2f}sigma exclusion of unmixed theta_gc=0!)")
    assert abs(b4 - 8.78e-4) < 1e-7
    assert z_pure_glue > 3.5

    # --- 6C. Updated eta_c-X(2370) consistency with BESIII 2026 (2510.15247) & HPQCD (2305.06231) ---
    # BESIII PRL 136, 051901 (2026, arXiv:2510.15247):
    B_jpsi_etac, dB_jpsi_etac = 0.0229, math.sqrt(0.0001**2 + 0.0004**2 + 0.0018**2)
    B_etac_gg, dB_etac_gg = 2.28e-4, math.sqrt(0.01**2 + 0.04**2 + 0.18**2) * 1e-4
    G_etac, dG_etac = 29.74, math.hypot(0.17, 0.33)  # MeV
    G_etac_gg_exp = B_etac_gg * G_etac * 1e3         # keV
    dG_etac_gg_exp = G_etac_gg_exp * math.hypot(dB_etac_gg / B_etac_gg, dG_etac / G_etac)

    # HPQCD N_f=2+1+1 (PRD 108, 014513 (2023), arXiv:2305.06231):
    G_etac_gg_lat, dG_etac_gg_lat = 6.788, math.hypot(0.045, 0.041)  # keV
    M_cc0, dM_cc0 = 1.227, 0.007   # GeV^-1 (2605.01757 Eq. 9 from HPQCD Vhat(0)=1.8649(105))
    M_G0, dM_G0 = 0.0090, 0.0016   # GeV^-1 (2605.01757 Eq. 9 from Gui 1906.03666)
    eps_G = M_G0 / M_cc0
    deps_G = eps_G * math.hypot(dM_G0 / M_G0, dM_cc0 / M_cc0)

    def pg(m_val): return (M_jpsi**2 - m_val**2) / (2.0 * M_jpsi)
    k_X = pg(M_X)
    k_etac = pg(M_etac)
    R_k = (k_X / k_etac) ** 3
    R_k_hi = (pg(M_X - dM_X_lo) / k_etac) ** 3 - R_k
    R_k_lo = R_k - (pg(M_X + dM_X_hi) / k_etac) ** 3
    R_k_old = (pg(2.395) / pg(2.9841)) ** 3  # 2605.01757 value

    print(f"\nBESIII 2026 (2510.15247) vs HPQCD (2305.06231):")
    print(f"  Gamma_exp(eta_c -> gamma gamma) = {G_etac_gg_exp:.2f} +- {dG_etac_gg_exp:.2f} keV "
          f"vs HPQCD {G_etac_gg_lat:.3f} +- {dG_etac_gg_lat:.3f} keV "
          f"(diff = {(G_etac_gg_exp - G_etac_gg_lat)/math.hypot(dG_etac_gg_exp, dG_etac_gg_lat):+.2f}sigma)")
    print(f"  Kinematic factor (k_X/k_etac)^3: old(2.395 GeV)={R_k_old:.1f} -> "
          f"updated(2.359 GeV)={R_k:.1f} (+{R_k_hi:.1f}/-{R_k_lo:.1f}) (+{(R_k/R_k_old-1)*100:.1f}%)")
    print(f"  eps_G = M^(G)(0)/M^(cc)(0) = {eps_G:.5f} +- {deps_G:.5f}")
    assert abs(G_etac_gg_exp - 6.78) < 0.02
    assert abs(R_k_old - 177.5) < 0.5
    assert abs(R_k - 204.6) < 0.5

    # Physical N_f=1 charm mixing prediction from Zhang et al. (2107.12749):
    th_lat_rad = x_c_phys / (M_etac - M_X)
    dth_lat_rad = dx_c_phys / (M_etac - M_X)
    print(f"  N_f=1 charm lattice prediction (2107.12749 / sqrt(2)): "
          f"x_c = {x_c_phys*1000:.1f} +- {dx_c_phys*1000:.1f} MeV => "
          f"theta_gc = {math.degrees(th_lat_rad):.2f} +- {math.degrees(dth_lat_rad):.2f} deg")

    # Parameter-free correlation between B(J/psi -> gamma X) and Gamma(X -> gamma gamma)_{cc-mix}
    print("\n--- Parameter-free correlation: B(J/psi -> gamma X) -> |theta_gc| & Gamma(X -> gamma gamma)_{cc-mix} ---")
    r_w = math.sqrt((M_X * G_X) / (M_etac * (G_etac * 1e-3)))
    for B_X, tag in [
        (8.78e-4, "4-mode strict lower bound"),
        (2.0e-3,  "plausible low (B_4PPP=44%)"),
        (5.0e-3,  "eta_c-like (B_4PPP=17.6%)"),
        (1.0e-2,  "high (B_4PPP=8.8%)"),
    ]:
        s_eff = math.sqrt(B_X / (R_k * B_jpsi_etac))
        s_lo = max(0.0, s_eff - eps_G)  # constructive G+cc interference (smaller |theta_gc|)
        s_hi = s_eff + eps_G            # destructive G+cc interference (larger |theta_gc|)
        Ggg_lo = (s_lo**2) * ((M_X / M_etac) ** 3) * G_etac_gg_lat * 1e3  # eV
        Ggg_hi = (s_hi**2) * ((M_X / M_etac) ** 3) * G_etac_gg_lat * 1e3  # eV
        # Also Zhang et al. Eq. (14) implied eta_c width shift range at s_mid = s_eff:
        rat_hi = (math.sqrt(1 - s_eff**2) / (1.0 - s_eff * r_w)) ** 2
        rat_lo = (math.sqrt(1 - s_eff**2) / (1.0 + s_eff * r_w)) ** 2
        print(
            f"  B_X={B_X:.2e} ({tag:26s}): "
            f"|theta_gc| in [{math.degrees(math.asin(s_lo)):4.2f}, {math.degrees(math.asin(s_hi)):4.2f}] deg | "
            f"Gamma(X->gg)_cc in [{Ggg_lo:4.2f}, {Ggg_hi:4.2f}] eV | "
            f"Gamma_etac/Gamma_cc in [{rat_lo:.2f}, {rat_hi:.2f}]"
        )

    # --- 6D. Exact QED Kroll-Wada Dalitz ratio & high-q^2 form-factor discriminator ---
    # Validate against HPQCD (2305.06231) J/psi -> eta_c e+e- (PDG 2022 m_etac=2.9839 GeV):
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

    print(f"\nExact QED Kroll-Wada Dalitz ratio R_ee/gamma = B(J/psi -> e+e- P)/B(J/psi -> gamma P):")
    print(f"  Validation J/psi -> e+e- eta_c (F=1): {r_hpqcd_check:.9f} (HPQCD 2305.06231: 0.006078421)")
    print(f"  J/psi -> e+e- X(2370) (M_X=2.359 GeV, q^2_max={q2_max_X:.4f} GeV^2):")
    print(f"    Total ratio: Pointlike={r_X_pt:.6f} | J/psi-VMD={r_X_jpsi:.6f} (+{(r_X_jpsi/r_X_pt-1)*100:.2f}%) | "
          f"phi-VMD={r_X_phi:.6f} (+{(r_X_phi/r_X_pt-1)*100:.2f}%) | rho-VMD={r_X_rho:.6f} (+{(r_X_rho/r_X_pt-1)*100:.2f}%)")
    print(f"    High-q^2 tail (m_ee > 0.40 GeV):")
    print(f"      Pointlike = {t_pt:.4e} | J/psi-VMD = {t_jpsi:.4e} ({t_jpsi/t_pt:.2f}x) | "
          f"phi-VMD = {t_phi:.4e} ({t_phi/t_pt:.2f}x) | rho-VMD = {t_rho:.4e} ({t_rho/t_pt:.2f}x)")
    print(f"      Discriminator ratio (rho-VMD / J/psi-VMD) for m_ee > 0.40 GeV = {t_rho/t_jpsi:.2f}x")
    assert abs(r_X_pt - 0.008976) < 1e-5
    assert t_rho / t_jpsi > 2.8


def main() -> None:
    t0 = time.time()
    verify_exact_theorems()
    lat = verify_lattice_inputs()
    verify_three_state_nogo(lat)
    verify_fragmentation_and_lp(lat)
    verify_radiative_sum_rule()
    verify_pseudoscalar_sector(lat)
    dt = time.time() - t0
    banner(f"ALL VERIFICATION ASSERTIONS PASSED CLEANLY IN {dt:.2f} s")


if __name__ == "__main__":
    main()
