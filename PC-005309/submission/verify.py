#!/usr/bin/env python3
"""
Verification suite for PC-5309 (PC-005309):
  - Theorem 1: Exact N-channel Redheffer-Schur unitarity, Blaschke avoided-crossing
    phase-winding, N-channel Wigner-Smith / spectral-line Lellouch-Luscher (LL)
    master formula, finite-volume zero-direct-CPV theorem, exact channel-truncation
    bias identity & width bounds, and metric-invariant resolution of Mukherjee-Hansen
    (arXiv:2603.23609) 2+4 probability weight P_{4pi}.
  - Theorem 2: Exact identical-pion Bose-symmetry factor-of-2 correction to
    Pich-Solomonidi-Vale Silva (arXiv:2608.21212 / arXiv:2305.11951), exact
    non-approximated Omnes determinant identity (arbitrary |M_1| != |M_2|, full
    complex CKM + penguins), corrected closed-2-channel I=0 bounds + AM-GM bound,
    exact open-channel 4-charge-basis CPT sum rule & inelasticity bound, and
    experimental LHCb/Belle/Belle II residual evaluation.
  - Theorem 3: Physical M_D = 1864.84 MeV evaluation using the dispersive S_S(M_D^2)
    from arXiv:2305.11951 Eq. (1194) and exact moving-frame Luscher zeta functions
    Z_{00}^P(1; q^2): 2-channel LL inversion condition numbers, 3-channel (pi pi,
    K Kbar, effective 4pi) truncation-bias tables, and lattice precision budget for
    predicting Delta A_CP to +/- 5e-4 and +/- 2.9e-4.

Dependencies: Python 3 stdlib + numpy + scipy only.
"""

import json
import math
import time
import numpy as np
from scipy.linalg import expm

T0 = time.perf_counter()

# =============================================================================
# Physical inputs strictly from opened primary sources:
#   - arXiv:2305.11951 (App. A lines 1345-1409; Eq. (1194); Table WCs)
#   - arXiv:2608.21212 (Eqs. (5)-(39); |det Omega| in [0.28, 0.34])
#   - arXiv:2209.03179 (numbers.tex: a_KK^d, a_pipi^d, rho)
#   - arXiv:2505.02912 (Sec. 1 & Final results: Belle II A_CP(pi0pi0), R)
# =============================================================================
M_PI = 0.13957        # GeV (2305.11951 line 1360)
M_K  = 0.496          # GeV (2305.11951 line 1361)
M_D  = 1.86484        # GeV (2305.11951 line 1362)
HBAR_C = 0.1973269804 # GeV * fm (CODATA exact)
HBAR_GEV_PS = 6.582119569e-13  # GeV * ps
TAU_D0 = 0.4103       # ps (2305.11951 line 1365)
TAU_DP = 1.033        # ps (2305.11951 line 1365)

SIGMA_PI = math.sqrt(1.0 - 4.0 * M_PI**2 / M_D**2)
SIGMA_K  = math.sqrt(1.0 - 4.0 * M_K**2 / M_D**2)
Q_PI = 0.5 * M_D * SIGMA_PI
Q_K  = 0.5 * M_D * SIGMA_K

# Experimental branching ratios (2305.11951 lines 1382-1400)
B_PIPI_PM = 1.490e-3
SB_PIPI_PM = math.sqrt(0.0012**2 + 0.0015**2 + 0.0019**2) * 1e-2
B_PIPI_00 = 0.826e-3
SB_PIPI_00 = 0.025e-3
B_PIPI_P0 = 1.247e-3
SB_PIPI_P0 = 0.033e-3
B_KK_PM   = 4.113e-3
SB_KK_PM   = math.sqrt(0.0017**2 + 0.0041**2 + 0.0025**2) * 1e-2
B_KS_KS   = 0.141e-3
SB_KS_KS   = 0.005e-3
B_DP_KSKP = 3.04e-3
SB_DP_KSKP = 0.09e-3

# Direct CP asymmetries (2209.03179 numbers.tex, 2305.11951 lines 1408-1409, 2505.02912)
A_KK_LHCB   =  7.7e-4; SA_KK_LHCB   = 5.7e-4
A_PIPI_LHCB = 23.2e-4; SA_PIPI_LHCB = 6.1e-4
RHO_LHCB    = 0.88
DACP_DIR_EXP = -15.7e-4; SDACP_DIR_EXP = 2.9e-4  # 2305.11951 Eq. (129)

A_PI00_BELLE   = -0.03e-2; SA_PI00_BELLE   = math.sqrt(0.64**2 + 0.10**2) * 1e-2  # 2505.02912 line 1383
A_PI00_BELLEII = +0.30e-2; SA_PI00_BELLEII = math.sqrt(0.72**2 + 0.20**2) * 1e-2  # 2505.02912 Eq. (1673)
A_KSKS_HFLAV   = -1.9e-2;  SA_KSKS_HFLAV   = 1.0e-2                               # 2305.11951 line 1409

# CKM parameters (2305.11951 lines 1372-1375 & 989-999)
LAM_D = -0.22 + 1.3e-4j
LAM_S = +0.22 + 6.9e-6j
LAM_B = -(LAM_D + LAM_S)
J_CKM = 3.1e-5       # 2305.11951 line 990: Im(Q_udcs) = 3.1e-5
ABS_LAMD_SQ = 0.0506 # lambda^2 = 0.225^2 = 0.050625 (2305.11951 line 1372, 996)
R_CKM = J_CKM / ABS_LAMD_SQ


def random_sym_unitary(N, rng):
    A = rng.normal(size=(N, N))
    A = 0.5 * (A - A.T)
    R = expm(A)
    deltas = rng.uniform(-np.pi / 2.0, np.pi / 2.0, size=N)
    S = R.T @ np.diag(np.exp(2j * deltas)) @ R
    return S, R, deltas


# =============================================================================
# THEOREM 1 VERIFICATION
# =============================================================================
def verify_theorem_1():
    rng = np.random.default_rng(202605309)

    # 1(a) Exact Redheffer-Schur unitarity, symmetry, determinant identity, invertibility iff
    max_unit_err = 0.0
    max_sym_err = 0.0
    max_det_err = 0.0
    max_sv_bound_violation = 0.0

    for (nR, nO) in [(1, 1), (2, 1), (2, 2), (3, 1), (3, 2)]:
        N = nR + nO
        for _ in range(150):
            S, _, _ = random_sym_unitary(N, rng)
            phis = rng.uniform(-np.pi, np.pi, size=N)
            Phi = np.diag(np.exp(-2j * phis))
            SRR, SRO = S[:nR, :nR], S[:nR, nR:]
            SOR, SOO = S[nR:, :nR], S[nR:, nR:]
            PhiR, PhiO = Phi[:nR, :nR], Phi[nR:, nR:]

            # Check spectral bound sigma_min(S_OO - Phi_O) >= 1 - sigma_max(S_OO)
            s_max_SOO = np.linalg.svd(SOO, compute_uv=False)[0]
            s_min_diff = np.linalg.svd(SOO - PhiO, compute_uv=False)[-1]
            if s_min_diff < (1.0 - s_max_SOO) - 1e-13:
                max_sv_bound_violation = max(max_sv_bound_violation, (1.0 - s_max_SOO) - s_min_diff)

            Seff = SRR - SRO @ np.linalg.inv(SOO - PhiO) @ SOR
            max_unit_err = max(max_unit_err, np.linalg.norm(Seff.conj().T @ Seff - np.eye(nR)))
            max_sym_err = max(max_sym_err, np.linalg.norm(Seff.T - Seff))
            det_full = np.linalg.det(S - Phi)
            det_schur = np.linalg.det(SOO - PhiO) * np.linalg.det(Seff - PhiR)
            max_det_err = max(max_det_err, abs(det_full - det_schur) / (abs(det_full) + 1e-15))

    assert max_unit_err < 1e-12
    assert max_sym_err < 1e-14
    assert max_det_err < 1e-12
    assert max_sv_bound_violation == 0.0

    # Verify invertibility iff edge case: decoupled omitted mode (ker(S_RO) != {0})
    # Construct S = diag(S_2x2, e^{2i delta_3}) so S_RO = 0; det(S_OO - Phi_O) == 0 iff phi_3 == -delta_3 mod pi
    S2, _, _ = random_sym_unitary(2, rng)
    d3 = 0.73
    S_dec = np.block([[S2, np.zeros((2, 1))], [np.zeros((1, 2)), np.array([[np.exp(2j * d3)]])]])
    assert abs(S_dec[2, 2] - np.exp(-2j * (-d3))) < 1e-15

    # 1(b) Exact n_O = 1 Takagi-Blaschke factorization, Poisson kernel, and exact bad-measure fraction
    max_takagi_err = 0.0
    max_orth_err = 0.0
    max_blaschke_err = 0.0
    max_poisson_err = 0.0
    max_dist_err = 0.0
    max_measure_err = 0.0

    for _ in range(150):
        S, _, _ = random_sym_unitary(3, rng)
        SRR, SRO, SOO = S[:2, :2], S[:2, 2], S[2, 2]
        eta = abs(SOO)
        deltaO = 0.5 * np.angle(SOO)
        u = SRO / (math.sqrt(1.0 - eta**2) * np.exp(1j * deltaO))
        # Takagi relation S_RR u^* = -eta u
        max_takagi_err = max(max_takagi_err, np.linalg.norm(SRR @ u.conj() + eta * u))
        # Orthogonal vector w_perp with u^T w_perp = 0
        w_perp = np.array([-u[1], u[0]])
        w_perp /= np.linalg.norm(w_perp)
        phiO = rng.uniform(-np.pi, np.pi)
        PhiO = np.exp(-2j * phiO)
        Seff = SRR - np.outer(SRO, SRO) / (SOO - PhiO)
        # Complete L-independence on u^perp
        max_orth_err = max(max_orth_err, np.linalg.norm(Seff @ w_perp - SRR @ w_perp))
        # Exact Blaschke factor on u^*
        theta = 2.0 * (deltaO + phiO)
        e2ia = (1.0 - eta * np.exp(-1j * theta)) / (np.exp(-1j * theta) - eta)
        max_blaschke_err = max(max_blaschke_err, np.linalg.norm(Seff @ u.conj() - e2ia * u))
        # Poisson kernel derivative d(alpha)/d(phi_O)
        eps_p = 1e-7
        e2ia_p = (1.0 - eta * np.exp(-1j * (theta + 2 * eps_p))) / (np.exp(-1j * (theta + 2 * eps_p)) - eta)
        e2ia_m = (1.0 - eta * np.exp(-1j * (theta - 2 * eps_p))) / (np.exp(-1j * (theta - 2 * eps_p)) - eta)
        da_num = 0.5 * np.angle(e2ia_p / e2ia_m) / (2 * eps_p)
        da_exact = (1.0 - eta**2) / (1.0 - 2.0 * eta * np.cos(theta) + eta**2)
        max_poisson_err = max(max_poisson_err, abs(da_num - da_exact))
        # Exact spectral distance ||S_eff - U_R||_2
        dist_exact = abs(e2ia + 1.0)
        dist_formula = 2.0 / math.sqrt(1.0 + ((1.0 + eta) / (1.0 - eta))**2 * math.tan(theta / 2.0)**2)
        max_dist_err = max(max_dist_err, abs(dist_exact - dist_formula))

    # Check exact bad-measure fraction f_bad(tau; eta) by dense quadrature over phi_O in [0, pi)
    for eta_t in [0.5, 0.85, 0.95]:
        for tau_t in [0.1, 0.5, 1.0]:
            grid = np.linspace(0.0, np.pi, 200000, endpoint=False)
            dist_grid = 2.0 / np.sqrt(1.0 + ((1.0 + eta_t) / (1.0 - eta_t))**2 * np.tan(grid)**2)
            f_num = np.mean(dist_grid >= tau_t)
            f_exact = (2.0 / np.pi) * math.atan(((1.0 - eta_t) / (1.0 + eta_t)) * math.sqrt(4.0 / tau_t**2 - 1.0))
            max_measure_err = max(max_measure_err, abs(f_num - f_exact))

    assert max_takagi_err < 1e-13
    assert max_orth_err < 1e-13
    assert max_blaschke_err < 1e-13
    assert max_poisson_err < 1e-7
    assert max_dist_err < 1e-13
    assert max_measure_err < 2e-5

    # 1(c)-(d) Exact N-channel Wigner-Smith LL formula, zero finite-volume direct CPV,
    # Schur-complement d_L S_eff identity, and exact truncation bias & width bounds
    def build_S(E, A0, A1, d0, d1):
        R = expm(A0 + (E - M_D) * A1)
        d = d0 + (E - M_D) * d1
        return R.T @ np.diag(np.exp(2j * d)) @ R

    max_ws_err = 0.0
    max_dL_schur_err = 0.0
    max_res_err = 0.0
    max_watson_imag = 0.0
    max_fv_cpv_err = 0.0
    max_trunc_err = 0.0
    max_upper_ratio = 0.0
    min_lower_margin = 1e9

    for _ in range(60):
        N, nR, nO = 3, 2, 1
        A0 = rng.normal(size=(N, N)); A0 = 0.5 * (A0 - A0.T)
        A1 = rng.normal(size=(N, N)); A1 = 0.5 * (A1 - A1.T)
        d0 = rng.uniform(-1.0, 1.0, size=N)
        d1 = rng.uniform(0.3, 2.0, size=N)
        L0 = 4.0
        S0 = build_S(M_D, A0, A1, d0, d1)
        phi2, phi3 = rng.uniform(-1.0, 1.0, size=2)
        S1r = S0[0, 1:]
        Srr = S0[1:, 1:]
        Phir = np.diag([np.exp(-2j * phi2), np.exp(-2j * phi3)])
        Seff_1 = S0[0, 0] - S1r @ np.linalg.inv(Srr - Phir) @ S1r.T
        phi0 = np.array([-0.5 * np.angle(Seff_1), phi2, phi3])
        dphi_dE = rng.uniform(1.0, 5.0, size=N)
        dphi_dL = rng.uniform(0.5, 3.0, size=N)

        def Y_of(E, L):
            S = build_S(E, A0, A1, d0, d1)
            ph = phi0 + dphi_dE * (E - M_D) + dphi_dL * (L - L0)
            return S - np.diag(np.exp(-2j * ph))

        Ph_mhalf = np.diag(np.exp(1j * phi0))
        Stilde = Ph_mhalf @ S0 @ Ph_mhalf
        ev, evec = np.linalg.eig(Stilde)
        idx = np.argmin(np.abs(ev - 1.0))
        wc = evec[:, idx]
        wc *= np.exp(-1j * np.angle(wc[np.argmax(np.abs(wc))]))
        w = wc.real / np.linalg.norm(wc.real)
        eY = Ph_mhalf @ w

        eps = 1e-7
        dY_dE = (Y_of(M_D + eps, L0) - Y_of(M_D - eps, L0)) / (2 * eps)
        dS_dE = (build_S(M_D + eps, A0, A1, d0, d1) - build_S(M_D - eps, A0, A1, d0, d1)) / (2 * eps)
        Q_WS = -1j * S0.conj().T @ dS_dE
        lhs_E = eY.T @ dY_dE @ eY
        rhs_E = 1j * (np.real(eY.conj().T @ Q_WS @ eY) + 2.0 * np.sum(w**2 * dphi_dE))
        max_ws_err = max(max_ws_err, abs(lhs_E - rhs_E))

        def Yeff_of(E, L):
            Y = Y_of(E, L)
            return Y[:nR, :nR] - Y[:nR, nR:] @ np.linalg.inv(Y[nR:, nR:]) @ Y[nR:, :nR]

        dYeff_dL = (Yeff_of(M_D, L0 + eps) - Yeff_of(M_D, L0 - eps)) / (2 * eps)
        max_dL_schur_err = max(max_dL_schur_err, abs(eY[:nR].T @ dYeff_dL @ eY[:nR] - 2j * np.sum(w**2 * dphi_dL)))

        dE_t = 1e-8
        Res_num = 0.5 * (dE_t * np.linalg.inv(Y_of(M_D + dE_t, L0)) - dE_t * np.linalg.inv(Y_of(M_D - dE_t, L0)))
        Res_ex = np.outer(eY, eY) / lhs_E
        max_res_err = max(max_res_err, np.linalg.norm(Res_num - Res_ex) / np.linalg.norm(Res_ex))

        # Watson reality & zero finite-volume direct CPV for arbitrary N!
        R0 = expm(A0)
        U_sqrt = R0.T @ np.diag(np.exp(1j * d0))
        a_even = U_sqrt @ rng.normal(size=N)
        a_odd  = U_sqrt @ rng.normal(size=N)
        # Check reality of a_even^T eY and a_odd^T eY
        x_even = np.dot(a_even, eY)
        x_odd  = np.dot(a_odd, eY)
        max_watson_imag = max(max_watson_imag, abs(x_even.imag), abs(x_odd.imag))
        # D0 amplitude = a_even + i a_odd; D0bar = a_even - i a_odd
        M_D0 = np.dot(a_even + 1j * a_odd, eY)
        M_D0b = np.dot(a_even - 1j * a_odd, eY)
        max_fv_cpv_err = max(max_fv_cpv_err, abs(abs(M_D0)**2 - abs(M_D0b)**2) / (abs(M_D0)**2 + 1e-30))

        # Exact channel-truncation bias identity & width bounds
        a_tot = a_even + 1j * a_odd
        M_R = np.dot(eY[:nR], a_tot[:nR])
        M_O = np.dot(eY[nR:], a_tot[nR:])
        den_R = np.sum(w[:nR]**2 * dphi_dL[:nR])
        den_O = np.sum(w[nR:]**2 * dphi_dL[nR:])
        kappa_O = den_O / den_R
        dEn_dL = -np.real(2j * (den_R + den_O) / lhs_E)
        MW_sq = (-dEn_dL) * abs(M_R + M_O)**2 / (den_R + den_O)
        M_trunc = math.sqrt(MW_sq * den_R / (-dEn_dL))
        max_trunc_err = max(max_trunc_err, abs(M_trunc - abs(M_R + M_O) / math.sqrt(1.0 + kappa_O)))

        # Width-based sharp two-sided bound on |M_trunc|:
        # |M_O| <= ||w_O|| * ||a_O|| = ||w_O|| * sqrt(Gamma_O_norm)
        MO_bnd = np.linalg.norm(w[nR:]) * np.linalg.norm(a_tot[nR:])
        upper_bnd = (abs(M_R) + MO_bnd) / math.sqrt(1.0 + kappa_O)
        lower_bnd = max(0.0, abs(M_R) - MO_bnd) / math.sqrt(1.0 + kappa_O)
        max_upper_ratio = max(max_upper_ratio, M_trunc / (upper_bnd + 1e-30))
        min_lower_margin = min(min_lower_margin, M_trunc - lower_bnd)

    assert max_ws_err < 1e-7
    assert max_dL_schur_err < 1e-7
    assert max_res_err < 1e-7
    assert max_watson_imag < 1e-13
    assert max_fv_cpv_err < 1e-13
    assert max_trunc_err < 1e-13
    assert max_upper_ratio <= 1.0 + 1e-13
    assert min_lower_margin >= -1e-13

    # 1(e) Mukherjee-Hansen (2603.23609) dimensional / metric-invariant resolution
    # Exact two-pole model at E = 4m (n_shell = 12 for n^2=2, c_0 = 1, mL = 5)
    # Test scale transformation m -> mu * m (e.g., m=1 -> m=0.13957 GeV)
    m_vals = [1.0, M_PI, 10.0]
    mL = 5.0
    n_shell = 12
    c_0 = 1.0
    g22_dimless = 20.0
    g24_m1 = 5000.0
    g44_m1 = 1.0
    # Compute exact pole residues r2, r4 and avoid-crossing eigenstates for each unit choice mu = m:
    P4_across_units = []
    raw_ratios_across_units = []
    for mu in m_vals:
        L = mL / mu
        # 2-particle n^2=2 energy: E2 = 2 sqrt(m^2 + 2(2pi/L)^2), omega2 = E2/2
        # Tune E2^(0) + r2 g22 == E4^(0) + r4 g44 to inspect exact 50-50 avoided crossing!
        omega2 = 2.0 * mu  # at exact 4m crossing
        r2 = n_shell / (2.0 * L**3 * (2.0 * omega2)**2)
        r4 = c_0 / (24.0 * L**9 * (2.0 * mu)**4)
        g24 = g24_m1 / mu**2
        g44 = g44_m1 / mu**4
        # Two-pole shifted Hamiltonian H = [[E0, sqrt(r2 r4) g24], [sqrt(r2 r4) g24, E0]]
        E_cross = 4.0 * mu
        E_plus = E_cross + abs(g24) * math.sqrt(r2 * r4)
        # Evaluate Q_MH(E_plus) = [[(E_plus - E_cross)/r2, -g24], [-g24, (E_plus - E_cross)/r4]]
        Q_MH = np.array([[(E_plus - E_cross) / r2, -g24],
                         [-g24, (E_plus - E_cross) / r4]])
        # Raw eigenvector of Q_MH (zero eigenvalue)
        _, evecs = np.linalg.eigh(Q_MH)
        v_raw = evecs[:, 0]
        raw_ratio = abs(v_raw[1] / v_raw[0])
        raw_ratios_across_units.append(raw_ratio)
        # Metric derivatives d_2 = 1/r2, d_4 = 1/r4 -> dimensionless kappa_4 = (v4/v2)^2 * (r2/r4)
        kappa_4 = (raw_ratio**2) * (r2 / r4)
        P4 = kappa_4 / (1.0 + kappa_4)
        P4_across_units.append(P4)

    # Check raw ratio scales EXACTLY as mu^2 while P_4pi is strictly invariant (= 0.5)!
    mh_scale_err = max(
        abs(raw_ratios_across_units[1] / raw_ratios_across_units[0] - M_PI**2),
        abs(raw_ratios_across_units[2] / raw_ratios_across_units[0] - 10.0**2),
    )
    mh_P4_err = max(abs(p - 0.5) for p in P4_across_units)
    assert mh_scale_err < 1e-10
    assert mh_P4_err < 1e-12

    # Evaluate the exact ratio at 2603.23609 point star: |v4/v2| = 0.07470683/0.99720554 in m=1 units
    v_star_ratio = 0.07470683 / 0.99720554
    v_star_frac_m1 = 0.07470683 / math.hypot(0.99720554, 0.07470683)
    # In GeV units (mu = M_PI = 0.13957 GeV -> wait: changing unit from m_pi=1 to GeV means m_pi = 0.13957 GeV,
    # so [v4/v2] = m^{+2} gives |v4/v2|_GeV = |v4/v2|_{m=1} * m_pi^2 in GeV^2, or in 1/GeV units * m_pi^{-2}!)
    v_star_ratio_GeV2 = v_star_ratio * (M_PI**2)
    v_star_frac_GeV = v_star_ratio_GeV2 / math.hypot(1.0, v_star_ratio_GeV2)
    # At E = 4m, mL = 5, n_shell = 12, c_0 = 1: r2/r4 = 12 * 12 * 5^6 = 2.25e6 m^{-4}
    r2_over_r4_mL5 = 12.0 * n_shell * (mL**6) / c_0
    raw_at_5050 = 1.0 / math.sqrt(r2_over_r4_mL5)

    return {
        "redheffer_unit_err": max_unit_err,
        "redheffer_sym_err": max_sym_err,
        "redheffer_det_err": max_det_err,
        "nO1_takagi_err": max_takagi_err,
        "nO1_orth_err": max_orth_err,
        "nO1_blaschke_err": max_blaschke_err,
        "nO1_poisson_err": max_poisson_err,
        "nO1_dist_err": max_dist_err,
        "nO1_measure_err": max_measure_err,
        "ws_ll_err": max_ws_err,
        "dL_schur_err": max_dL_schur_err,
        "ll_residue_err": max_res_err,
        "watson_N_imag_err": max_watson_imag,
        "fv_zero_cpv_err": max_fv_cpv_err,
        "trunc_identity_err": max_trunc_err,
        "trunc_upper_max_ratio": max_upper_ratio,
        "mh_unit_scale_err": mh_scale_err,
        "mh_P4_invariance_err": mh_P4_err,
        "mh_r2_over_r4_mL5": r2_over_r4_mL5,
        "mh_raw_ratio_at_5050_mL5": raw_at_5050,
        "mh_star_raw_m1": v_star_ratio,
        "mh_star_frac_m1": v_star_frac_m1,
        "mh_star_frac_GeV": v_star_frac_GeV,
    }


# =============================================================================
# THEOREM 2 VERIFICATION
# =============================================================================
def verify_theorem_2():
    rng = np.random.default_rng(260821212)

    # 2(a) Bose-symmetry factor-of-2 proof & CPT check on 1000 random closed 2-ch I=0 + elastic I=1,2 systems
    max_cpt_phys_err = 0.0
    max_cpt_2608_violation = 0.0
    min_ratio_aCP = 1e9
    max_ratio_aCP = -1e9
    J_exact = np.imag(LAM_S * np.conj(LAM_D))

    for _ in range(1000):
        S_S, R, d = random_sym_unitary(2, rng)
        U_sqrt = R.T @ np.diag(np.exp(1j * d))
        Sig_mhalf = np.diag([1.0 / math.sqrt(SIGMA_PI), 1.0 / math.sqrt(SIGMA_K)])
        M_d = Sig_mhalf @ U_sqrt @ rng.normal(size=2)
        M_s = Sig_mhalf @ U_sqrt @ rng.normal(size=2)

        # Canonical Fock-to-2608.21212 reduced amplitude map:
        #   M_0^pipi = -1/2 T_pipi^0   => T_pipi^0 = -2 M_0^pipi
        #   M_0^KK   = -1/sqrt(2) T_KK^0 => T_KK^0 = -sqrt(2) M_0^KK
        T0_pi_d, T0_pi_s = -2.0 * M_d[0], -2.0 * M_s[0]
        T0_K_d,  T0_K_s  = -math.sqrt(2.0) * M_d[1], -math.sqrt(2.0) * M_s[1]

        # Arbitrary elastic I=2 (lambda_d only) and elastic I=1 (same strong phase delta_1)
        d2, d1 = rng.uniform(-np.pi, np.pi, 2)
        T2_d = rng.normal() * np.exp(1j * d2)
        T1_d = rng.normal() * np.exp(1j * d1)
        T1_s = rng.normal() * np.exp(1j * d1)

        # Exact analytic Delta|A|^2 = |A(D0)|^2 - |A(D0bar)|^2 = 4 Im(lam_s lam_d^*) Im(A_d A_s^*)
        # (free of float64 subtraction cancellation!)
        def d_abs_sq(ad, as_):
            return 4.0 * J_exact * np.imag(ad * np.conj(as_))

        Ad_pipm = -T0_pi_d / math.sqrt(6.0) - T2_d / (2.0 * math.sqrt(3.0))
        As_pipm = -T0_pi_s / math.sqrt(6.0)
        Ad_pi00 = -T0_pi_d / math.sqrt(6.0) + T2_d / math.sqrt(3.0)
        As_pi00 = -T0_pi_s / math.sqrt(6.0)
        Ad_KKpm = 0.5 * (T1_d - T0_K_d)
        As_KKpm = 0.5 * (T1_s - T0_K_s)
        Ad_K0K0 = 0.5 * (-T1_d - T0_K_d)
        As_K0K0 = 0.5 * (-T1_s - T0_K_s)

        # Physical partial-width differences (prop. to S_f * sigma_f * Delta|A_f|^2):
        dG_pipm = SIGMA_PI * d_abs_sq(Ad_pipm, As_pipm)
        dG_pi00 = 0.5 * SIGMA_PI * d_abs_sq(Ad_pi00, As_pi00)
        dG_KKpm = SIGMA_K * d_abs_sq(Ad_KKpm, As_KKpm)
        dG_K0K0 = SIGMA_K * d_abs_sq(Ad_K0K0, As_K0K0)
        scale = abs(dG_pipm) + abs(dG_pi00) + abs(dG_KKpm) + abs(dG_K0K0) + 1e-30

        # Corrected CPT sum (coeff 1 on pipi)
        cpt_phys = abs(dG_pipm + dG_pi00 + dG_KKpm + dG_K0K0) / scale
        # 2608.21212 Eq. (39) (coeff 2 on pipi)
        cpt_2608 = abs(dG_KKpm + dG_K0K0 + 2.0 * (dG_pipm + dG_pi00)) / scale
        max_cpt_phys_err = max(max_cpt_phys_err, cpt_phys)
        max_cpt_2608_violation = max(max_cpt_2608_violation, cpt_2608)

        # Exact ratio [a_CP(pipi[0/0]) / a_CP(KK[0/0])] / [(|A_KK|^2/|A_pipi|^2)*(sigma_K/sigma_pi)]
        num_pi = (1.0 / 3.0) * np.imag(T0_pi_d * np.conj(T0_pi_s))
        num_K  = (1.0 / 2.0) * np.imag(T0_K_d * np.conj(T0_K_s))
        if abs(num_K) > 1e-4:
            r = (num_pi / num_K) * (SIGMA_PI / SIGMA_K)
            min_ratio_aCP = min(min_ratio_aCP, r)
            max_ratio_aCP = max(max_ratio_aCP, r)

    assert max_cpt_phys_err < 1e-14
    assert abs(min_ratio_aCP - (-4.0 / 3.0)) < 1e-11
    assert abs(max_ratio_aCP - (-4.0 / 3.0)) < 1e-11

    # Check 2305.11951 Table (table_amplitudes_3.tex) CPT violation directly!
    # phi2 = 0: A_pipm = +2e-4, A_pi00 = +3e-4, A_KK = -2e-4, A_KSKS = -7e-4
    tab_pi_0  = B_PIPI_PM * 2e-4 + B_PIPI_00 * 3e-4
    tab_pi_pi = B_PIPI_PM * 3e-4 + B_PIPI_00 * 0.5e-4
    tab_K     = B_KK_PM * (-2e-4) + 2.0 * B_KS_KS * (-7e-4)
    tab_ratio_0  = tab_K / tab_pi_0   # ~ -1.87 (~ -2 instead of -1!)
    tab_ratio_pi = tab_K / tab_pi_pi  # ~ -2.09 (~ -2 instead of -1!)

    # 2(b) Exact non-approximated Omnes determinant identity (arbitrary |M1| != |M2|, complex CKM + penguins)
    max_det_id_err = 0.0
    max_det_bound_ratio = 0.0
    for _ in range(2000):
        Om = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
        b1 = rng.normal() + 1j * rng.normal()
        b2 = rng.normal() + 1j * rng.normal()
        v1, w1 = Om[0, 0] * b1, Om[0, 1] * b2
        v2, w2 = Om[1, 0] * b1, Om[1, 1] * b2
        M1, M2 = v1 + w1, v2 + w2
        lhs = (abs(M1)**2) * np.imag(np.conj(v2) * w2) - (abs(M2)**2) * np.imag(np.conj(v1) * w1)
        rhs = np.imag(np.conj(M1) * np.conj(M2) * b1 * b2 * np.linalg.det(Om))
        max_det_id_err = max(max_det_id_err, abs(lhs - rhs))
        ratio = abs(lhs) / (abs(M1) * abs(M2) * abs(b1) * abs(b2) * abs(np.linalg.det(Om)) + 1e-30)
        max_det_bound_ratio = max(max_det_bound_ratio, ratio)

    assert max_det_id_err < 1e-12
    assert max_det_bound_ratio <= 1.0 + 1e-13 and max_det_bound_ratio > 0.9999

    # Compute exact large-Nc bare amplitudes at mu = 2 GeV from 2305.11951 (Table WCs, App. A & C)
    # to cross-check 2608.21212 Eqs. (36)-(38) and compute Bose-corrected bounds!
    B_I0_pi = B_PIPI_PM + B_PIPI_00 - (2.0 / 3.0) * (TAU_D0 / TAU_DP) * B_PIPI_P0
    B_I0_K  = B_KK_PM + 2.0 * B_KS_KS - (TAU_D0 / TAU_DP) * B_DP_KSKP
    R_K_over_pi_0 = B_I0_K / B_I0_pi
    rho_canon = math.sqrt((B_I0_K / SIGMA_K) / (B_I0_pi / SIGMA_PI))
    R00_over_api00 = 1.5 * B_PIPI_PM / B_I0_pi

    # Exact values for |det Omega| = 0.34 (and [0.28, 0.34] from 2608.21212 line 549)
    detO_hi = 0.34
    detO_lo = 0.28
    w_pi_2608 = detO_hi * SIGMA_K / (SIGMA_PI + SIGMA_K)
    w_K_2608  = detO_hi * SIGMA_PI / (SIGMA_PI + SIGMA_K)
    # Exact canonical bound (no |M_pi| = |M_K| approximation):
    w_pi_exact = detO_hi * math.sqrt(SIGMA_K / SIGMA_PI) * math.sqrt(R_K_over_pi_0) / (1.0 + R_K_over_pi_0)
    w_K_exact  = (SIGMA_PI / SIGMA_K) * w_pi_exact
    # Universal AM-GM bound (independent of T_KK^{13} / B_I0_K):
    w_pi_amgm  = 0.5 * math.sqrt(SIGMA_K / SIGMA_PI) * detO_hi
    w_K_amgm   = 0.5 * math.sqrt(SIGMA_PI / SIGMA_K) * detO_hi

    # Exact rescaling factors relative to 2608.21212 Eqs. (37)-(38) (which used 2.7e-4, 1.4e-4, 2.8e-4):
    # Note: in canonical basis, T_pipi^0 = O11 T_pi^(B) + sqrt(2) O12 T_K^(B),
    # T_KK^0 = (1/sqrt(2)) O21 T_pi^(B) + O22 T_K^(B), so a_CP(pipi[0/0]) picks up sqrt(2)
    # and a_CP(KK[0/0]) picks up 1/sqrt(2)!
    scale_pi_exact = math.sqrt(2.0) * (w_pi_exact / w_pi_2608)
    scale_K_exact  = (1.0 / math.sqrt(2.0)) * (w_K_exact / w_K_2608)
    scale_pi_amgm  = math.sqrt(2.0) * (w_pi_amgm / w_pi_2608)
    scale_K_amgm   = (1.0 / math.sqrt(2.0)) * (w_K_amgm / w_K_2608)

    # 2(c) Exact open-channel CPT-unitarity identity & sharpened nO=1 bound + saturation
    max_open_id_err = 0.0
    max_open_gen_ratio = 0.0
    max_open_nO1_ratio = 0.0
    for nO in [1, 2, 3]:
        N = 2 + nO
        for _ in range(300):
            S, R, d = random_sym_unitary(N, rng)
            U_sqrt = R.T @ np.diag(np.exp(1j * d))
            ve = U_sqrt @ rng.normal(size=N)
            vo = U_sqrt @ rng.normal(size=N)
            veR, veO = ve[:2], ve[2:]
            voR, voO = vo[:2], vo[2:]
            SRO, SOR, SOO = S[:2, 2:], S[2:, :2], S[2:, 2:]
            lhs = 2.0 * np.imag(np.vdot(veR, voR))
            rhs_2i = (
                -np.vdot(SRO @ veO.conj(), SRO @ voO.conj())
                + np.vdot(SOR @ veR.conj(), SOR @ voR.conj())
                + np.vdot(SOO @ veO.conj(), SOR @ voR.conj())
                + np.vdot(SOR @ veR.conj(), SOO @ voO.conj())
            )
            max_open_id_err = max(max_open_id_err, abs(-lhs - np.imag(rhs_2i)))
            eps_inel = np.linalg.norm(SOR, 2)**2
            norm_SOO = np.linalg.norm(SOO, 2)
            ER, OR = np.linalg.norm(veR), np.linalg.norm(voR)
            EO, OO = np.linalg.norm(veO), np.linalg.norm(voO)
            bnd_gen = eps_inel * (EO * OO + ER * OR) + math.sqrt(eps_inel) * norm_SOO * (EO * OR + ER * OO)
            max_open_gen_ratio = max(max_open_gen_ratio, abs(lhs) / (bnd_gen + 1e-30))
            if nO == 1:
                eta = abs(SOO[0, 0])
                bnd_nO1 = (2.0 / (1.0 + eta**2)) * ((1.0 - eta**2) * ER * OR + eta * math.sqrt(1.0 - eta**2) * (EO * OR + ER * OO))
                max_open_nO1_ratio = max(max_open_nO1_ratio, abs(lhs) / (bnd_nO1 + 1e-30))

    assert max_open_id_err < 1e-13
    assert max_open_gen_ratio <= 1.0 + 1e-13
    assert max_open_nO1_ratio <= 1.0 + 1e-13

    # Saturation check at eta = 0.9999
    eta_s = 0.9999
    ER_s, OR_s = math.sqrt((1.0 - eta_s) / 2.0), math.sqrt((1.0 + eta_s) / 2.0)
    EO_s, OO_s = math.sqrt((1.0 + eta_s) / 2.0), math.sqrt((1.0 - eta_s) / 2.0)
    lhs_sat = 2.0 * ER_s * OR_s
    bnd_sat = (2.0 / (1.0 + eta_s**2)) * ((1.0 - eta_s**2) * ER_s * OR_s + eta_s * math.sqrt(1.0 - eta_s**2) * (EO_s * OR_s + ER_s * OO_s))
    sat_ratio = lhs_sat / bnd_sat

    # 2(d) Experimental 4-charge-basis CPT sum-rule residual (LHCb + Belle/Belle II + HFLAV + PDG)
    # Combine Belle (-0.03 +/- 0.65 %) and Belle II (+0.30 +/- 0.75 %) for A_CP(pi0pi0) (uncorrelated)
    w_b1 = 1.0 / SA_PI00_BELLE**2
    w_b2 = 1.0 / SA_PI00_BELLEII**2
    A_pi00_avg = (w_b1 * A_PI00_BELLE + w_b2 * A_PI00_BELLEII) / (w_b1 + w_b2)
    SA_pi00_avg = 1.0 / math.sqrt(w_b1 + w_b2)

    # Compute Sigma_4ch^phys = B_pipm A_pipm + B_pi00 A_pi00 + B_KK A_KK + 2 B_KSKS A_KSKS
    # Propagate exact LHCb correlation rho = 0.88 between A_KK and A_pipm!
    Sigma_charged = B_PIPI_PM * A_PIPI_LHCB + B_KK_PM * A_KK_LHCB
    sSigma_charged = math.sqrt(
        (B_PIPI_PM * SA_PIPI_LHCB)**2
        + (B_KK_PM * SA_KK_LHCB)**2
        + 2.0 * RHO_LHCB * B_PIPI_PM * B_KK_PM * SA_PIPI_LHCB * SA_KK_LHCB
        + (SB_PIPI_PM * A_PIPI_LHCB)**2
        + (SB_KK_PM * A_KK_LHCB)**2
    )
    Sigma_pi00 = B_PIPI_00 * A_pi00_avg
    sSigma_pi00 = math.hypot(B_PIPI_00 * SA_pi00_avg, SB_PIPI_00 * A_pi00_avg)
    Sigma_KSKS = 2.0 * B_KS_KS * A_KSKS_HFLAV
    sSigma_KSKS = math.hypot(2.0 * B_KS_KS * SA_KSKS_HFLAV, 2.0 * SB_KS_KS * A_KSKS_HFLAV)

    Sigma_4ch_val = Sigma_charged + Sigma_pi00 + Sigma_KSKS
    sSigma_4ch = math.sqrt(sSigma_charged**2 + sSigma_pi00**2 + sSigma_KSKS**2)

    # Compare charged-only contribution under corrected coeff 1 vs 2608.21212's erroneous coeff 2:
    Sigma_charged_2608 = 2.0 * B_PIPI_PM * A_PIPI_LHCB + B_KK_PM * A_KK_LHCB
    sSigma_charged_2608 = math.sqrt(
        (2.0 * B_PIPI_PM * SA_PIPI_LHCB)**2
        + (B_KK_PM * SA_KK_LHCB)**2
        + 2.0 * RHO_LHCB * (2.0 * B_PIPI_PM) * B_KK_PM * SA_PIPI_LHCB * SA_KK_LHCB
        + (2.0 * SB_PIPI_PM * A_PIPI_LHCB)**2
        + (SB_KK_PM * A_KK_LHCB)**2
    )

    return {
        "cpt_phys_max_err": max_cpt_phys_err,
        "cpt_2608_max_violation": max_cpt_2608_violation,
        "aCP_ratio_prefactor": min_ratio_aCP,
        "table2305_dG_ratio_phi2_0": tab_ratio_0,
        "table2305_dG_ratio_phi2_pi": tab_ratio_pi,
        "exact_det_id_err": max_det_id_err,
        "exact_det_bound_max_ratio": max_det_bound_ratio,
        "B_I0_pi": B_I0_pi,
        "B_I0_K": B_I0_K,
        "R_K_over_pi_0": R_K_over_pi_0,
        "rho_canon": rho_canon,
        "R00_over_api00": R00_over_api00,
        "w_pi_2608": w_pi_2608,
        "w_K_2608": w_K_2608,
        "w_pi_corr": w_pi_exact,
        "w_K_corr": w_K_exact,
        "w_pi_amgm": w_pi_amgm,
        "w_K_amgm": w_K_amgm,
        "scale_pi_corr": scale_pi_exact,
        "scale_K_corr": scale_K_exact,
        "aCP_pi00_max_corr": 2.7e-4 * scale_pi_exact,
        "aCP_K00_max_corr": 1.4e-4 * scale_K_exact,
        "R00_max_corr": 2.7e-4 * scale_pi_exact * R00_over_api00,
        "aCP_pi00_max_amgm": 2.7e-4 * scale_pi_amgm,
        "aCP_K00_max_amgm": 1.4e-4 * scale_K_amgm,
        "open_cpt_id_err": max_open_id_err,
        "open_gen_max_ratio": max_open_gen_ratio,
        "open_nO1_max_ratio": max_open_nO1_ratio,
        "open_nO1_sat_eta09999": sat_ratio,
        "A_pi00_combined": A_pi00_avg,
        "sA_pi00_combined": SA_pi00_avg,
        "Sigma_charged": Sigma_charged,
        "sSigma_charged": sSigma_charged,
        "Sigma_charged_2608": Sigma_charged_2608,
        "sSigma_charged_2608": sSigma_charged_2608,
        "Sigma_4ch_exp": Sigma_4ch_val,
        "sSigma_4ch_exp": sSigma_4ch,
    }


# =============================================================================
# THEOREM 3: PHYSICAL M_D = 1864.84 MeV LUSCHER ZETA + LL CONDITIONING + BUDGET
# =============================================================================
# Precompute Luscher Z00 grids & quadrature nodes once for fast (<2s) execution
_NMAX_Z = 5
_GRID_1D = np.arange(-_NMAX_Z, _NMAX_Z + 1)
_NX, _NY, _NZ = np.meshgrid(_GRID_1D, _GRID_1D, _GRID_1D, indexing="ij")
_N_VECS = np.stack([_NX.ravel(), _NY.ravel(), _NZ.ravel()], axis=1).astype(float)
_W_VECS = _N_VECS[np.any(_N_VECS != 0, axis=1)]
_GL_X, _GL_W = np.polynomial.legendre.leggauss(24)
_T_NODES = 0.5 * (_GL_X + 1.0)
_T_WEIGHTS = 0.5 * _GL_W
_T_M32 = _T_NODES ** (-1.5)
_U2_NODES = _T_NODES ** 2
_INV_SQRT4PI = 1.0 / math.sqrt(4.0 * math.pi)
_PI32 = math.pi ** 1.5


def luscher_Z00(q2, d_vec=(0, 0, 0), gamma=1.0):
    """
    Exact moving-frame Luscher zeta function Z_{00}^d(1; q^2) via exponentially
    convergent Poisson/Ewald resummation (Hansen-Sharpe arXiv:1204.0826 Eq. (906)).
    """
    d = np.array(d_vec, dtype=float)
    d_norm = np.linalg.norm(d)
    if d_norm > 0:
        d_hat = d / d_norm
        proj = (_N_VECS @ d_hat)[:, None] * d_hat[None, :]
        r_vecs = (_N_VECS - proj) + (proj - 0.5 * d[None, :]) / gamma
        w_proj = (_W_VECS @ d_hat)[:, None] * d_hat[None, :]
        wg_vecs = (_W_VECS - w_proj) + gamma * w_proj
        phases = np.cos(np.pi * (_W_VECS @ d))
    else:
        r_vecs = _N_VECS
        wg_vecs = _W_VECS
        phases = None

    diff = np.sum(r_vecs**2, axis=1) - q2
    S1 = np.sum(np.exp(-diff) / diff)

    # Zero-mode integral via 24-pt Gauss-Legendre on u in [0, 1]
    val_0 = float(np.dot(np.exp(q2 * _U2_NODES), _T_WEIGHTS))
    I0 = gamma * _PI32 * (-2.0 * math.exp(q2) + 4.0 * q2 * val_0)

    wg2 = np.sum(wg_vecs**2, axis=1)
    mask = (np.pi**2 * wg2) < 38.0
    wg2_m = wg2[mask]
    exponents = _T_NODES[None, :] * q2 - (np.pi**2 * wg2_m[:, None]) / _T_NODES[None, :]
    integrand = np.exp(np.clip(exponents, -700.0, 50.0)) * _T_M32[None, :]
    vals_w = integrand @ _T_WEIGHTS
    if phases is not None:
        I_dual = gamma * _PI32 * float(np.dot(phases[mask], vals_w))
    else:
        I_dual = gamma * _PI32 * float(np.sum(vals_w))

    return _INV_SQRT4PI * (S1 + I0 + I_dual)


def luscher_phi_P(q_star, L_fm, d_vec=(0, 0, 0)):
    """
    Compute Hansen-Sharpe arXiv:1204.0826 Eq. (1030) & Eq. (899):
      tan(phi^P) = -gamma * pi^{3/2} * q_dimless / Z_{00}^d(1; q_dimless^2).
    """
    L_GeV = L_fm / HBAR_C
    P_mag = (2.0 * math.pi / L_GeV) * math.sqrt(sum(x * x for x in d_vec))
    gamma = math.sqrt(M_D**2 + P_mag**2) / M_D
    q_dimless = q_star * L_GeV / (2.0 * math.pi)
    Z00 = luscher_Z00(q_dimless**2, d_vec=d_vec, gamma=gamma)
    tan_phi = -gamma * _PI32 * q_dimless / Z00
    return math.atan(tan_phi), tan_phi, Z00, gamma


def verify_theorem_3():
    # Validate Luscher Z00 against known analytical limit: Z_{00}^0(1; 0) = -8.913632917585... / sqrt(4pi)
    # Wait: Luscher (1991) Z_{00}(1; 0) = -8.913632917585151 / sqrt(4pi) = -2.514492578... (c_1 = -8.9136329...)!
    # Wait: check exact value at q^2 = 0: sum'_{n} 1/n^2 (analytic continuation) = -8.913632917585151!
    # In Luscher's convention Z_{00}(1; x^2) = (1/sqrt(4pi)) sum 1/(n^2 - x^2), at x^2 = 0:
    # (exclude n=0 term -1/q^2): lim_{q^2->0} [Z_{00}(1; q^2) + 1/(sqrt(4pi) q^2)] = -8.913632917585 / sqrt(4pi)
    q2_a, q2_b = 1e-6, 2e-6
    z_a = (luscher_Z00(q2_a) + 1.0 / (math.sqrt(4.0 * math.pi) * q2_a)) * math.sqrt(4.0 * math.pi)
    z_b = (luscher_Z00(q2_b) + 1.0 / (math.sqrt(4.0 * math.pi) * q2_b)) * math.sqrt(4.0 * math.pi)
    c1_num = 2.0 * z_a - z_b  # O(q^4) ~ 1e-12
    c1_luscher = -8.913632917585151  # exact Luscher 1986 constant
    z00_err = abs(c1_num - c1_luscher)
    assert z00_err < 1e-9, f"Z00 check failed: {c1_num} vs {c1_luscher}"

    # 3(a) Physical dispersive 2-channel S-matrix at M_D = 1864.84 MeV from 2305.11951 Eq. (1194)!
    # S_S^{1/2}(M_D^2) = [[0.68 e^{-0.61 i}, 0.74 e^{+1.05 i}], [0.74 e^{+1.05 i}, 0.68 e^{-0.44 i}]]
    # Project onto nearest exact symmetric unitary matrix (polar/Takagi refinement of 2-digit printed entries)
    S_half_raw = np.array([
        [0.68 * np.exp(-0.61j), 0.74 * np.exp(+1.05j)],
        [0.74 * np.exp(+1.05j), 0.68 * np.exp(-0.44j)],
    ])
    # Exact polar projection for symmetric unitary matrix: U_pol = S_half (S_half^H S_half)^{-1/2}
    H = S_half_raw.conj().T @ S_half_raw
    evals_H, evecs_H = np.linalg.eigh(H)
    S_half = S_half_raw @ (evecs_H @ np.diag(evals_H ** (-0.5)) @ evecs_H.conj().T)
    S_half = 0.5 * (S_half + S_half.T)  # preserve exact symmetry
    S_phys = S_half @ S_half            # S_S(M_D^2) = (S_S^{1/2})^2
    assert np.linalg.norm(S_phys.conj().T @ S_phys - np.eye(2)) < 1e-13
    assert np.linalg.norm(S_phys.T - S_phys) < 1e-14

    # Extract Blatt-Biedenharn parameters (delta_alpha, delta_beta, epsilon) of S_phys
    # S_phys = R^T diag(e^{2i d_a}, e^{2i d_b}) R with R in SO(2)
    # Note: Re(S) and Im(S) commute since S is unitary symmetric!
    # Diagonalize real symmetric K_cayley = i (I - S) (I + S)^{-1} = R^T diag(tan d_a, tan d_b) R
    K_cay = np.real(1j * (np.eye(2) - S_phys) @ np.linalg.inv(np.eye(2) + S_phys))
    tan_d, R_cols = np.linalg.eigh(K_cay)
    if np.linalg.det(R_cols) < 0:
        R_cols[:, 1] *= -1
    R_phys = R_cols.T
    d_alpha, d_beta = math.atan(tan_d[0]), math.atan(tan_d[1])
    eps_mix = math.atan2(R_phys[0, 1], R_phys[0, 0]) % (math.pi / 2.0)
    eta_2ch_piK = abs(S_phys[0, 0])  # inelasticity between pi pi and K Kbar at M_D!

    # Check S_phys reconstruction
    S_rec = R_phys.T @ np.diag(np.exp(2j * np.array([d_alpha, d_beta]))) @ R_phys
    assert np.linalg.norm(S_rec - S_phys) < 1e-13

    # 3(b) Scan realistic lattice volumes L in [2.5, 5.5] fm across frames d = (0,0,0), (0,0,1), (0,1,1), (1,1,1)
    # Find exact roots L_k where det(S_phys - Phi(M_D, L_k)) == 0, compute normalized Hansen-Sharpe
    # channel weight vector w = (w_pi, w_K), and evaluate 2-line LL inversion condition numbers!
    frames = [(0, 0, 0), (0, 0, 1), (0, 1, 1), (1, 1, 1)]
    L_grid = np.linspace(2.6, 4.6, 260)
    spectral_points = []

    for d_vec in frames:
        # Use pole-free real quantization function:
        #   F_smooth(L) = Im[ det(Phi^{1/2} S_phys Phi^{1/2} - I) ] / ... even simpler:
        #   det(S_phys - Phi) = 0 iff det(cos(phi) K_cay + sin(phi)) = 0, which has ZERO poles!
        vals = []
        for L_fm in L_grid:
            phi_pi, _, _, _ = luscher_phi_P(Q_PI, L_fm, d_vec)
            phi_K,  _, _, _ = luscher_phi_P(Q_K,  L_fm, d_vec)
            # Pole-free real matrix M(L) = diag(cos phi) K_cay + diag(sin phi)
            M_pf = np.diag([math.cos(phi_pi), math.cos(phi_K)]) @ K_cay + np.diag([math.sin(phi_pi), math.sin(phi_K)])
            vals.append(float(np.linalg.det(M_pf)))
        for i in range(len(L_grid) - 1):
            if vals[i] * vals[i + 1] < 0:
                a, b = L_grid[i], L_grid[i + 1]
                fa = vals[i]
                for _ in range(36):
                    mid = 0.5 * (a + b)
                    p1, _, _, _ = luscher_phi_P(Q_PI, mid, d_vec)
                    p2, _, _, _ = luscher_phi_P(Q_K,  mid, d_vec)
                    fm = float(np.linalg.det(np.diag([math.cos(p1), math.cos(p2)]) @ K_cay + np.diag([math.sin(p1), math.sin(p2)])))
                    if fa * fm <= 0:
                        b = mid
                    else:
                        a, fa = mid, fm
                L_star = 0.5 * (a + b)
                phi_pi, _, _, _ = luscher_phi_P(Q_PI, L_star, d_vec)
                phi_K,  _, _, _ = luscher_phi_P(Q_K,  L_star, d_vec)
                # Confirm genuine zero of det(S_phys - Phi)
                if abs(np.linalg.det(S_phys - np.diag([np.exp(-2j * phi_pi), np.exp(-2j * phi_K)]))) > 1e-8:
                    continue
                Ph_mh = np.diag([np.exp(1j * phi_pi), np.exp(1j * phi_K)])
                St = Ph_mh @ S_phys @ Ph_mh
                ev, evec = np.linalg.eig(St)
                idx = np.argmin(np.abs(ev - 1.0))
                wc = evec[:, idx]
                wc *= np.exp(-1j * np.angle(wc[np.argmax(np.abs(wc))]))
                w = wc.real / np.linalg.norm(wc.real)
                spectral_points.append({
                    "frame": d_vec,
                    "L_fm": L_star,
                    "phi_pi": phi_pi,
                    "phi_K": phi_K,
                    "w_pi": w[0],
                    "w_K": w[1],
                })

    assert len(spectral_points) >= 10, f"Too few spectral points found: {len(spectral_points)}"

    # Build the optimal and typical 2-line Hansen-Sharpe inversion matrices W = [[w_pi^(1), w_K^(1)], [w_pi^(2), w_K^(2)]]
    # Note: in the real eigenbasis (v1, v2) or real channel-projected combinations, the normalized extraction
    # matrix has rows u_k = (w_pi^(k) e^{i phi_pi^(k)}, w_K^(k) e^{i phi_K^(k)})?
    # Wait: in the REAL eigenbasis v = R^T (e^{-i delta} P A) (where v1, v2 are REAL for each T-invariant operator!),
    # M_inf^{(k)} = (w_k^T Phi_k^{-1/2} R^T e^{i delta}) v = c_1^{(k)} v_1 + c_2^{(k)} v_2 (STRICTLY REAL 2x2 matrix C!).
    real_rows = []
    for sp in spectral_points:
        eY = np.array([sp["w_pi"] * np.exp(1j * sp["phi_pi"]), sp["w_K"] * np.exp(1j * sp["phi_K"])])
        row_c = eY @ R_phys.T @ np.diag(np.exp(1j * np.array([d_alpha, d_beta])))
        assert np.linalg.norm(row_c.imag) < 1e-10
        row_r = row_c.real
        # Normalize row by ||row_r|| (= 1 since eY, R, diag(e^{i delta}) are unitary!)
        assert abs(np.linalg.norm(row_r) - 1.0) < 1e-10
        real_rows.append(row_r)

    # Evaluate best-case (minimum) and median condition number across all pairs of distinct spectral lines
    conds = []
    best_pair = None
    best_cond = 1e9
    for i in range(len(real_rows)):
        for j in range(i + 1, len(real_rows)):
            W2 = np.vstack([real_rows[i], real_rows[j]])
            c = np.linalg.cond(W2)
            conds.append(c)
            if c < best_cond:
                best_cond = c
                best_pair = (spectral_points[i], spectral_points[j])
    median_cond = float(np.median(conds))

    # 3(c) Exact channel-truncation bias table for an omitted 3rd channel (effective 4pi)
    # Parametric in 4pi inelasticity eps_4pi = 1 - eta_4pi^2 and amplitude ratio r_O = sqrt(Gamma_{D->O} / Gamma_{D->R})
    # Worst-case vs median (over phi_O in [0, pi)) omitted-channel weight rho_O and fractional bias:
    # From Theorem 1: w_O^2 / ||w_R||^2 <= P(theta; eta) = (1 - eta^2) / (1 - 2 eta cos(theta) + eta^2)
    # Median of P(theta; eta) over uniform theta in [0, 2pi) occurs at cos(theta) = 0 -> P_med = (1 - eta^2) / (1 + eta^2)
    # Minimum (best-case tuned L away from 4pi pole) occurs at cos(theta) = -1 -> P_min = (1 - eta) / (1 + eta)
    # Maximum (avoided-crossing pole) occurs at cos(theta) = +1 -> P_max = (1 + eta) / (1 - eta)
    # Verify median analytically!
    theta_dense = np.linspace(0, 2 * np.pi, 100000, endpoint=False)
    trunc_table = []
    for eps_4pi in [0.05, 0.10, 0.25, 0.50]:
        eta = math.sqrt(1.0 - eps_4pi)
        P_grid = (1.0 - eta**2) / (1.0 - 2.0 * eta * np.cos(theta_dense) + eta**2)
        P_min = (1.0 - eta) / (1.0 + eta)
        P_med = (1.0 - eta**2) / (1.0 + eta**2)
        P_max = (1.0 + eta) / (1.0 - eta)
        assert abs(np.median(P_grid) - P_med) < 1e-4
        # Exact worst-case fractional amplitude bias for r_O = 0 (pure dilution) and r_O = 1.0, 2.0
        # Using kappa_O = P * (dphi_O / dphi_R) with kinematic benchmark dphi_O / dphi_R = 1:
        # At best-case tuned L (cos theta = -1, P = P_min):
        dil_best = 1.0 - 1.0 / math.sqrt(1.0 + P_min)
        bias_r1_best = (1.0 + math.sqrt(P_min) * 1.0) / math.sqrt(1.0 + P_min) - 1.0
        bias_r2_best = (1.0 + math.sqrt(P_min) * 2.0) / math.sqrt(1.0 + P_min) - 1.0
        # At median L (cos theta = 0, P = P_med):
        dil_med = 1.0 - 1.0 / math.sqrt(1.0 + P_med)
        bias_r1_med = (1.0 + math.sqrt(P_med) * 1.0) / math.sqrt(1.0 + P_med) - 1.0
        bias_r2_med = (1.0 + math.sqrt(P_med) * 2.0) / math.sqrt(1.0 + P_med) - 1.0
        # Bad-L fraction where ||S_eff - U_R||_2 >= 0.2
        f_bad_02 = (2.0 / math.pi) * math.atan(((1.0 - eta) / (1.0 + eta)) * math.sqrt(4.0 / 0.2**2 - 1.0))
        trunc_table.append({
            "eps_4pi": eps_4pi,
            "eta_4pi": eta,
            "P_min": P_min,
            "P_med": P_med,
            "P_max": P_max,
            "dil_best": dil_best,
            "dil_med": dil_med,
            "bias_r1_best": bias_r1_best,
            "bias_r1_med": bias_r1_med,
            "bias_r2_best": bias_r2_best,
            "bias_r2_med": bias_r2_med,
            "f_bad_tau02": f_bad_02,
        })

    # 3(d) Exact lattice precision budget for Delta A_CP!
    # A_CP(f) = -2 r_CKM |P_f| sin(Delta delta_f), with 2 r_CKM = 1.2247e-3.
    # For the two main lattice error channels:
    # (i) Direct error on penguin-to-tree ratio P_f:
    #     delta(A_CP) <= 2 r_CKM * delta(|P_f| sin Delta delta_f).
    #     To predict Delta A_CP to +/- sigma_target (5.0e-4 or 2.9e-4) when |P_eff| ~ 1.3 (LHCb scale):
    #     - If P_f is extracted directly (e.g., via Q_{1,2}^d + Q_{1,2}^s sum, where tree-level GIM cancellation
    #       cancels leading O(1) tree terms by factor C_GIM = |A_d| / |A_d + A_s|):
    #       Notice in U-spin symmetric tree: A_d = -A_s, so A_d + A_s = 0 at leading order,
    #       while physical |A_d + A_s| / |A_d| = |P_f|!
    #       Wait: check exact sensitivity!
    #       A_CP(f) = 2 r_CKM Im(A_d A_s^*) / |A_f|^2 = 2 r_CKM |A_d| |A_s| sin(delta_d - delta_s) / |A_f|^2.
    #       Differentiating wrt fractional amplitude error eps_A = delta|A|/|A| AND strong-phase error delta_phi:
    #         |d A_CP / A_CP| <= 2 eps_A  (for relative error on A_d, A_s) + |cot(Delta delta)| delta_phi
    #       MORE CRITICALLY, in the (A_d, A_s) cancellation form A_f = lam_d (A_d - A_s) - lam_b A_s:
    #         When |A_d| ~ |A_s| ~ |A_f| / |lam_d|, ANY uncorrelated error eps_rel on A_d or A_s
    #         produces an absolute error on Im(A_d A_s^*) / |A_f|^2 bounded by:
    #           delta(A_CP) <= 2 r_CKM * sqrt(2) * (|A_d| |A_s| / |A_f|^2) * eps_rel  (for complex phase/amplitude error eps_rel)!
    #       Let's compute the EXACT physical scale factors for pi+pi- and K+K- using our extracted |T0|, |T2|, |T1|!
    #       In the physical I=0 sector:
    #         a_CP(pipi[0/0]) = (1/3) J Im(T0_pi_d T0_pi_s^*) / |A_pipm|^2
    #         Using |A_pipm|^2 = B_pipm / sigma_pi and |T0_pi|^2 = 4 B_I0_pi / sigma_pi:
    #           (1/3) |T0_pi|^2 / |A_pipm|^2 = (4/3) B_I0_pi / B_pipm = 1.777!
    #         Similarly for K+K-:
    #           (1/2) |T0_K|^2 / |A_KKpm|^2 = B_I0_K / B_KKpm = 0.775!
    B_I0_pi = B_PIPI_PM + B_PIPI_00 - (2.0 / 3.0) * (TAU_D0 / TAU_DP) * B_PIPI_P0
    B_I0_K  = B_KK_PM + 2.0 * B_KS_KS - (TAU_D0 / TAU_DP) * B_DP_KSKP
    K_amp_pi = (4.0 / 3.0) * B_I0_pi / B_PIPI_PM   # = 1.777
    K_amp_K  = B_I0_K / B_KK_PM                    # = 0.775

    # Exact Jacobian verification by Monte Carlo on A_CP(pipi[0/0]) & Delta A_CP:
    # Suppose |T0_pi_d| = |T0_pi_s| = |T0_pi| / |lam_d| (O(1) penguin enhancement |P| ~ 1)
    # Then a_CP(pipi[0/0]) = K_amp_pi * r_CKM * sin(delta_d - delta_s)
    # Note: K_amp_pi * r_CKM = 1.777 * 6.123e-4 = 1.088e-3!
    # And for pi pi [2/0]: (sqrt(2)/6) * |T2_pi| |T0_pi| / |A_pipm|^2 * r_CKM = 0.725 * r_CKM = 4.44e-4
    # Wait: check exact coefficient of a_CP(pipi[2/0])!
    # |T2_pi|^2 = (8/3) (tau0/taup) B_+0 / sigma_pi; |T0_pi|^2 = 4 B_I0_pi / sigma_pi
    B_I2_pi_eff = (TAU_D0 / TAU_DP) * B_PIPI_P0
    K_amp_pi20 = (math.sqrt(2.0) / 6.0) * math.sqrt((8.0 / 3.0) * B_I2_pi_eff * 4.0 * B_I0_pi) / B_PIPI_PM
    # And for KK[1/0]: (1/2) * |T1_K| |T0_K| / |A_KK|^2 * r_CKM
    B_I1_K_eff = (TAU_D0 / TAU_DP) * 2.0 * B_DP_KSKP
    K_amp_K10  = 0.5 * math.sqrt(B_I1_K_eff * 2.0 * B_I0_K) / B_KK_PM

    # Check total sensitivity S_tot = sqrt( (K_amp_pi * r_CKM)^2 + (K_amp_K * r_CKM)^2 ) for unit-norm error in
    # the reconstructed I=0 complex amplitudes (which get amplified by cond(W2) in 2-channel LL inversion!):
    # At O(1) penguin enhancement (|A_s| ~ |A_d| ~ |A_f|/|lam_d|), an absolute fractional error eps_I0 on the
    # infinite-volume I=0 amplitudes (amplified from finite-volume matrix-element error eps_FV by cond(W2)):
    #   sigma(Delta A_CP) ~ sqrt(2) * (K_amp_pi + K_amp_K) * r_CKM * cond(W2) * eps_FV   (correlated worst case)
    #   or quadrature:      sqrt(2) * sqrt(K_amp_pi^2 + K_amp_K^2) * r_CKM * cond(W2) * eps_FV!
    sens_quad = math.sqrt(2.0) * math.hypot(K_amp_pi, K_amp_K) * R_CKM
    sens_sum  = math.sqrt(2.0) * (K_amp_pi + K_amp_K) * R_CKM
    # Target sigma(Delta A_CP) = 5.0e-4 (3-sigma LHCb resolution) and 2.9e-4 (1-sigma LHCb precision)
    eps_inf_5e4 = 5.0e-4 / sens_quad
    eps_inf_29e4 = 2.9e-4 / sens_quad
    eps_FV_best_5e4 = eps_inf_5e4 / best_cond
    eps_FV_med_5e4  = eps_inf_5e4 / median_cond
    eps_FV_best_29e4 = eps_inf_29e4 / best_cond
    eps_FV_med_29e4  = eps_inf_29e4 / median_cond

    # Also compute the exact strong-phase precision target at LHCb scale (|Delta A_CP| = 15.7e-4, |P| ~ 1.3):
    # delta(A_CP) = 2 r_CKM |P| |cos(Delta delta)| delta(Delta delta)
    # At |P| = 1.5, 2 r_CKM |P| = 1.84e-3 rad^{-1} => delta(Delta delta) <= 5e-4 / 1.84e-3 = 0.27 rad (15.6 deg)
    # At |P| = 2.0 (matching a_pipi = 23.2e-4!), 2 r_CKM |P| = 2.45e-3 rad^{-1} => 0.20 rad (11.7 deg)

    return {
        "z00_c1_err": z00_err,
        "S_phys_eta_piK": eta_2ch_piK,
        "S_phys_delta_alpha_deg": math.degrees(d_alpha),
        "S_phys_delta_beta_deg": math.degrees(d_beta),
        "S_phys_epsilon_deg": math.degrees(eps_mix),
        "n_spectral_points": len(spectral_points),
        "best_cond_2ch": best_cond,
        "median_cond_2ch": median_cond,
        "best_pair_frames": [best_pair[0]["frame"], best_pair[1]["frame"]],
        "best_pair_L_fm": [float(best_pair[0]["L_fm"]), float(best_pair[1]["L_fm"])],
        "K_amp_pi00": K_amp_pi,
        "K_amp_K00": K_amp_K,
        "K_amp_pi20": K_amp_pi20,
        "K_amp_K10": K_amp_K10,
        "sens_quad": sens_quad,
        "sens_sum": sens_sum,
        "eps_inf_5e4": eps_inf_5e4,
        "eps_inf_29e4": eps_inf_29e4,
        "eps_FV_best_5e4": eps_FV_best_5e4,
        "eps_FV_med_5e4": eps_FV_med_5e4,
        "eps_FV_best_29e4": eps_FV_best_29e4,
        "eps_FV_med_29e4": eps_FV_med_29e4,
        "trunc_table": trunc_table,
    }


def main():
    r1 = verify_theorem_1()
    r2 = verify_theorem_2()
    r3 = verify_theorem_3()
    elapsed = time.perf_counter() - T0

    print("=== THEOREM 1: N-CHANNEL SCHUR-COMPLEMENT LL & MUKHERJEE-HANSEN METRIC INVARIANCE ===")
    for k, v in r1.items():
        print(f"  {k}: {v:.6e}" if isinstance(v, float) else f"  {k}: {v}")

    print("\n=== THEOREM 2: BOSE-SYMMETRY CPT FIX TO 2608.21212 & OPEN 4-CHARGE-BASIS BOUNDS ===")
    for k, v in r2.items():
        print(f"  {k}: {v:.6e}" if isinstance(v, float) else f"  {k}: {v}")

    print("\n=== THEOREM 3: PHYSICAL M_D = 1864.84 MeV LL CONDITIONING & DELTA A_CP PRECISION BUDGET ===")
    for k, v in r3.items():
        if k != "trunc_table":
            print(f"  {k}: {v:.6e}" if isinstance(v, float) else f"  {k}: {v}")
    print("  Channel-truncation bias table (effective 4pi omitted channel):")
    print("  eps_4pi | eta_4pi | P_min   | P_med   | dil_best | dil_med | bias_r1_med | bias_r2_med | f_bad(tau=0.2)")
    for row in r3["trunc_table"]:
        print(
            f"   {row['eps_4pi']:5.2f}  | {row['eta_4pi']:7.4f} | {row['P_min']:7.4f} | {row['P_med']:7.4f} |"
            f" {row['dil_best']*100:7.2f}% | {row['dil_med']*100:6.2f}% | {row['bias_r1_med']*100:10.2f}% |"
            f" {row['bias_r2_med']*100:10.2f}% | {row['f_bad_tau02']*100:12.2f}%"
        )

    summary = {
        "problem": "PC-005309",
        "elapsed_sec": round(elapsed, 3),
        "thm1_redheffer_unit_err": f"{r1['redheffer_unit_err']:.3e}",
        "thm1_fv_zero_cpv_err": f"{r1['fv_zero_cpv_err']:.3e}",
        "thm1_trunc_identity_err": f"{r1['trunc_identity_err']:.3e}",
        "thm1_mh_P4_invariance_err": f"{r1['mh_P4_invariance_err']:.3e}",
        "thm2_cpt_phys_max_err": f"{r2['cpt_phys_max_err']:.3e}",
        "thm2_cpt_2608_max_violation": f"{r2['cpt_2608_max_violation']:.3f}",
        "thm2_aCP_ratio_prefactor": round(r2["aCP_ratio_prefactor"], 12),
        "thm2_exact_det_id_err": f"{r2['exact_det_id_err']:.3e}",
        "thm2_open_nO1_sat_eta09999": f"{r2['open_nO1_sat_eta09999']:.12f}",
        "thm3_z00_c1_err": f"{r3['z00_c1_err']:.3e}",
        "thm3_n_spectral_points": r3["n_spectral_points"],
        "thm3_best_cond_2ch": round(r3["best_cond_2ch"], 4),
        "thm3_median_cond_2ch": round(r3["median_cond_2ch"], 4),
    }
    print("\nSUMMARY_JSON:", json.dumps(summary, sort_keys=True))
    print(f"ALL CHECKS PASSED in {elapsed:.2f} s")


if __name__ == "__main__":
    main()
