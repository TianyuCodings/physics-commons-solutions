#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-000371 (PC-371):
Discrepancy between cesium (Parker et al. 2018) and rubidium (Morel et al. 2020)
atom-interferometry determinations of the fine-structure constant alpha.

Dependencies: Python 3 standard library, numpy, scipy ONLY.
No network access, no external files, fully deterministic (seeds 42, 123, 456).

Modules:
  1. CODATA 2022 (Tables I, XVIII, XXV, XXVI, XXXIII) + post-2024 QED-resolved
     (AHHN24 + Volkov24) covariance-propagated tension decomposition across Rb-20,
     Cs-18, and Fan et al. (2023) a_e.
  2. Exact path-integral audit of Parker (2018) Supp. Sec. 3 (5-pulse wavevector
     sensitivity) & Sec. 4A (gravity gradient, verified against Zhong et al. 2020,
     arXiv:1901.03487, Eqs. (5)-(6)), plus 60-digit exact retarded-phase and
     relativistic-action finite-c/Doppler/chirp audit of both experiments.
  3. Non-perturbative paraxial speckle integration-by-parts (IBP) identity,
     counterexample showing equal unweighted gradient means do not remove the
     P(I)-weighted second term, restricted sufficient sign conditions & Condition 3
     single-scale Gaussian CCD bounds (exact distribution-free symbolic 1/f_surv
     inequality + constructive segregated-gradient counterexample violating the
     unweighted value; stationary-Gaussian anti-correlation proof justifying
     weighted <= unweighted for stationary fluctuations; non-attenuation of the
     static quadratic term under transverse thermal motion; paraxial z-propagation
     collapse; boxcar-null spectral caveat; and full static-plane & 1/D ceilings),
     Morel (2020) speckle re-analysis (uniform-beam Bade-Stein sensitivity to
     unknown eta_max and r_09, radial-beam normalization-invariant log-slope
     scaling, and Config A vs. Config D Floquet threshold scaling), Parker Fig. S4
     / Sec. 3 / 2D transfer functions, and 30-state multi-port n=5 Bragg TDSE
     (Parker 2016 Eq. (3), Fig. 4 & Table I).
  4. Open-boundary Wannier-Stark Floquet multi-band Bloch TDSE audit of both
     Parker (2018) Cs (N=125) and Morel (2020) Rb (N=500, 250).
  5. Summary assertions and timing.
"""

from __future__ import annotations

import math
import time
from decimal import Decimal, getcontext

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, curve_fit, fsolve
from scipy.special import erf, erfinv


# =============================================================================
# SHARED WANNIER-STARK FLOQUET SOLVER (used by Modules 3A, 3B, and 4)
# =============================================================================
def ws_floquet_solve(U0_Er: float, s_osc: float, N_bo: int, M_trunc: int = 22, n_steps: int = 160):
    """Open-boundary 1-period Wannier-Stark Floquet operator F = S U_1 in E_r units."""
    ms = np.arange(-M_trunc, M_trunc + 1, dtype=float)
    Nm = len(ms)
    T_mat = np.diag(np.ones(Nm - 1), 1) + np.diag(np.ones(Nm - 1), -1)
    Tv_evals, Tv = np.linalg.eigh(T_mat)
    TvT = Tv.T
    ds = s_osc / n_steps
    U_V = np.exp(-1j * (0.5 * U0_Er - 0.25 * U0_Er * Tv_evals) * ds)

    U1 = np.eye(Nm, dtype=complex)
    for step in range(n_steps):
        q_mid = 2.0 * (step + 0.5) / n_steps
        U_K_half = np.exp(-1j * ((q_mid + 2.0 * ms) ** 2) * (0.5 * ds))
        U1 = U_K_half[:, None] * U1
        U1 = Tv @ (U_V[:, None] * (TvT @ U1))
        U1 = U_K_half[:, None] * U1

    S = np.zeros((Nm, Nm), dtype=complex)
    for i in range(1, Nm):
        S[i, i - 1] = 1.0
    F = S @ U1

    H0 = np.diag((2.0 * ms) ** 2 + 0.5 * U0_Er) - 0.25 * U0_Er * T_mat
    _, e0_vecs = np.linalg.eigh(H0)
    psi0 = e0_vecs[:, 0]

    evals, evecs = np.linalg.eig(F)
    ovlps = np.abs(psi0.conj() @ evecs) ** 2
    idx_ws = int(np.argmax(ovlps))
    lam_ws = evals[idx_ws]
    P1 = abs(lam_ws) ** 2
    PN = P1**N_bo

    qs_avg = np.linspace(0.0, 2.0, 17)[:-1] + 1.0 / 16.0
    E0_band_avg = 0.0
    for q in qs_avg:
        Hq = np.diag((q + 2.0 * ms) ** 2 + 0.5 * U0_Er) - 0.25 * U0_Er * T_mat
        E0_band_avg += np.linalg.eigvalsh(Hq)[0]
    E0_band_avg /= len(qs_avg)
    phi_adiab_1 = -E0_band_avg * s_osc
    dphi = (np.angle(lam_ws) - phi_adiab_1 + math.pi) % (2.0 * math.pi) - math.pi
    phi_ws_1 = phi_adiab_1 + dphi
    return P1, PN, N_bo * phi_ws_1, N_bo * phi_adiab_1, E0_band_avg


# =============================================================================
# MODULE 1: CODATA 2022 + POST-2024 QED-RESOLVED TENSION DECOMPOSITION
# =============================================================================
def run_module_1() -> dict:
    print("=" * 78)
    print("MODULE 1: CODATA 2022 + POST-2024 QED-RESOLVED TENSION DECOMPOSITION")
    print("=" * 78)

    # Exact SI 2019 speed of light
    c_SI = 299792458.0

    # CODATA 2022 inputs (Mohr et al., Rev. Mod. Phys. 97, 025002 (2025), arXiv:2409.03787)
    # Tables I (relative atomic masses), XVIII (electron anomaly QED coefficients),
    # XXV (input data), XXVI (input correlation coefficients), XXXIII (recommended values)
    R_inf, u_R_inf = 10973731.568157, 1.2e-5               # m^-1 (Table XXXIII)
    Ar_e, u_Ar_e = 5.485799090441e-4, 9.7e-15              # dimensionless (Table XXXIII)
    Ar_Rb87, u_Ar_Rb87 = 86.9091805291, 6.5e-9             # AME2020 / CODATA 2022 Table I, XXV (D5)
    Ar_Cs133, u_Ar_Cs133 = 132.9054519585, 8.6e-9          # AME2020 / CODATA 2022 Table I, XXV (D6)
    r_Rb_Cs = 0.1032                                       # CODATA 2022 Table I / XXVI r(D5, D6)

    # Recoil determinations (CODATA 2022 Table XXV: D3 and D4)
    # Morel et al., Nature 588, 61 (2020), hal-03107990
    hm_Rb87, u_hm_Rb87 = 4.59135925890e-9, 0.65e-18        # m^2 s^-1
    # Parker et al., Science 360, 191 (2018), arXiv:1812.04130
    hm_Cs133, u_hm_Cs133 = 3.0023694721e-9, 1.2e-18        # m^2 s^-1

    def alpha_inv_from_recoil(hm, u_hm, ArX, u_ArX):
        alpha2 = (2.0 * R_inf / c_SI) * (ArX / Ar_e) * hm
        ainv = 1.0 / math.sqrt(alpha2)
        ur2 = (
            (u_R_inf / R_inf) ** 2
            + (u_Ar_e / Ar_e) ** 2
            + (u_ArX / ArX) ** 2
            + (u_hm / hm) ** 2
        )
        ur_alpha = 0.5 * math.sqrt(ur2)
        return ainv, ainv * ur_alpha, ur_alpha

    ainv_Rb, u_ainv_Rb, ur_Rb = alpha_inv_from_recoil(hm_Rb87, u_hm_Rb87, Ar_Rb87, u_Ar_Rb87)
    ainv_Cs, u_ainv_Cs, ur_Cs = alpha_inv_from_recoil(hm_Cs133, u_hm_Cs133, Ar_Cs133, u_Ar_Cs133)

    h_mu_Rb = hm_Rb87 * Ar_Rb87
    h_mu_Cs = hm_Cs133 * Ar_Cs133
    frac_hmu = (h_mu_Cs - h_mu_Rb) / h_mu_Rb
    frac_alpha = (1.0 / ainv_Cs - 1.0 / ainv_Rb) / (1.0 / ainv_Rb)

    ur_hm_Rb = u_hm_Rb87 / hm_Rb87
    ur_hm_Cs = u_hm_Cs133 / hm_Cs133
    ur_Ar_Rb = u_Ar_Rb87 / Ar_Rb87
    ur_Ar_Cs = u_Ar_Cs133 / Ar_Cs133

    var_ln_hmu_corr = (
        ur_hm_Cs**2 + ur_hm_Rb**2 + ur_Ar_Cs**2 + ur_Ar_Rb**2
        - 2.0 * r_Rb_Cs * ur_Ar_Cs * ur_Ar_Rb
    )
    ur_hmu_diff_corr = math.sqrt(var_ln_hmu_corr)
    ur_alpha_diff_corr = 0.5 * ur_hmu_diff_corr

    d_ainv = ainv_Rb - ainv_Cs
    var_d_ainv_corr = (
        (0.5 * ainv_Rb * ur_hm_Rb) ** 2
        + (0.5 * ainv_Cs * ur_hm_Cs) ** 2
        + (0.5 * ainv_Rb * ur_Ar_Rb) ** 2
        + (0.5 * ainv_Cs * ur_Ar_Cs) ** 2
        - 2.0 * r_Rb_Cs * (0.5 * ainv_Rb * ur_Ar_Rb) * (0.5 * ainv_Cs * ur_Ar_Cs)
        + (0.5 * (ainv_Rb - ainv_Cs)) ** 2 * ((u_R_inf / R_inf) ** 2 + (u_Ar_e / Ar_e) ** 2)
    )
    u_d_ainv_corr = math.sqrt(var_d_ainv_corr)
    u_d_ainv_uncorr = math.hypot(u_ainv_Rb, u_ainv_Cs)

    sigma_corr = d_ainv / u_d_ainv_corr
    sigma_uncorr = d_ainv / u_d_ainv_uncorr
    sigma_pub = (137.035999206 - 137.035999046) / math.hypot(11e-9, 27e-9)

    print(f"alpha^-1(Rb-20, CODATA22) = {ainv_Rb:.11f} ({u_ainv_Rb*1e9:.2f}e-9)   [u_r = {ur_Rb*1e12:.2f} ppt]")
    print(f"alpha^-1(Cs-18, CODATA22) = {ainv_Cs:.11f} ({u_ainv_Cs*1e9:.2f}e-9)   [u_r = {ur_Cs*1e12:.2f} ppt]")
    print(f"Delta alpha^-1 (Rb - Cs)  = {d_ainv*1e9:.3f}({u_d_ainv_corr*1e9:.3f})e-9  -> {sigma_corr:.3f} sigma (correlated)")
    print(f"                            uncorrelated u = {u_d_ainv_uncorr*1e9:.3f}e-9 ({sigma_uncorr:.3f} sigma); orig pub = {sigma_pub:.2f} sigma")
    print(f"Fractional mismatch:  (alpha_Cs - alpha_Rb)/alpha   = {frac_alpha*1e9:+.4f}({ur_alpha_diff_corr*1e9:.4f}) ppb")
    print(f"                      ((h/m_u)_Cs - (h/m_u)_Rb)/... = {frac_hmu*1e9:+.4f}({ur_hmu_diff_corr*1e9:.4f}) ppb")

    ur_mass_ratio = math.sqrt(ur_Ar_Cs**2 + ur_Ar_Rb**2 - 2.0 * r_Rb_Cs * ur_Ar_Cs * ur_Ar_Rb)
    sigma_mass = abs(frac_hmu) / ur_mass_ratio
    u_MeV = 931.49410372e6  # eV per u (CODATA 2022)
    dE_Cs_eV = abs(frac_hmu) * Ar_Cs133 * u_MeV
    dE_Rb_eV = abs(frac_hmu) * Ar_Rb87 * u_MeV
    print(f"Mass-ratio shift alone to bridge gap: {-frac_hmu*1e9:+.3f} ppb = {sigma_mass:.1f} sigma")
    print(f"  Equivalent binding/mass error: {dE_Cs_eV:.1f} eV in 133Cs, or {dE_Rb_eV:.1f} eV in 87Rb")

    # Electron magnetic moment a_e (Fan et al., PRL 130, 071801 (2023), arXiv:2209.13084)
    ae_exp, u_ae_exp = 1.15965218059e-3, 0.13e-12

    # CODATA 2022 QED & SM theory inputs (Table XVIII & hadronic vacuum polarization section)
    C2 = 0.5
    C4 = -0.32847844400
    C6 = 1.181234017
    C8, u_C8 = -1.91132213891, 0.88e-9
    A2_10, u_A2_10 = -0.00382, 0.00039
    ae_weak, u_ae_weak = 0.03053e-12, 0.0023e-12
    ae_had_ee, u_ae_had_ee = 1.693e-12, 0.012e-12
    # Lattice QCD LO-HVP shift relative to e+e- (CODATA 2022):
    # LO,VP(e+e-) = 1.849(11)e-12 vs LO,VP(lattice) = 1.893(26)(56)e-12
    ae_had_lat = ae_had_ee + (1.893 - 1.849) * 1e-12
    u_ae_had_lat = math.sqrt(u_ae_had_ee**2 - (0.011e-12) ** 2 + (0.026e-12) ** 2 + (0.056e-12) ** 2)

    # 5-loop QED A_1^(10) consensus combining Volkov (2024, arXiv:2404.00649) and
    # AHHN (PRD 111 L031902 (2025), arXiv:2412.06473)
    setV_volkov, u_setV_volkov = 6.828, 0.060
    setV_ahhn24, u_setV_ahhn24 = 6.800, 0.128
    w_v, w_a = 1.0 / u_setV_volkov**2, 1.0 / u_setV_ahhn24**2
    setV_comb = (w_v * setV_volkov + w_a * setV_ahhn24) / (w_v + w_a)
    u_setV_comb = 1.0 / math.sqrt(w_v + w_a)
    lepton_loop, u_lepton_loop = -0.9377, 0.0035  # Volkov (2024)
    A1_10_cons = setV_comb + lepton_loop
    u_A1_10_cons = math.hypot(u_setV_comb, u_lepton_loop)

    print(f"\n5-loop QED Set V consensus (Volkov24 + AHHN24): {setV_comb:.4f}({u_setV_comb*1e3:.0f}e-3)")
    print(f"Total A_1^(10) consensus (with lepton loops):   {A1_10_cons:.4f}({u_A1_10_cons*1e3:.0f}e-3)")

    def solve_ainv_from_ae(A1_10, u_A1_10, ae_had, u_ae_had):
        C10 = A1_10 + A2_10
        u_C10 = math.hypot(u_A1_10, u_A2_10)

        def ae_theory(alpha):
            x = alpha / math.pi
            return (
                C2 * x + C4 * x**2 + C6 * x**3 + C8 * x**4 + C10 * x**5
                + ae_weak + ae_had
            )

        alpha_sol = brentq(lambda a: ae_theory(a) - ae_exp, 1.0 / 137.1, 1.0 / 137.0, xtol=1e-16)
        x = alpha_sol / math.pi
        dae_da = (C2 + 2 * C4 * x + 3 * C6 * x**2 + 4 * C8 * x**3 + 5 * C10 * x**4) / math.pi
        u_ae_th = math.sqrt((u_C8 * x**4) ** 2 + (u_C10 * x**5) ** 2 + u_ae_weak**2 + u_ae_had**2)
        u_ae_tot = math.hypot(u_ae_exp, u_ae_th)
        ainv = 1.0 / alpha_sol
        d_ainv_dae = ainv**2 / dae_da
        return ainv, d_ainv_dae * u_ae_tot, d_ainv_dae * u_ae_exp, d_ainv_dae * u_ae_th, dae_da

    cases = [
        ("AHKN 2019", 6.737, 0.159, ae_had_ee, u_ae_had_ee),
        ("CODATA 2022 (exp.)", 6.080, 0.160, ae_had_ee, u_ae_had_ee),
        ("Volkov 2024", 5.891, 0.061, ae_had_ee, u_ae_had_ee),
        ("AHHN24+Volkov24", A1_10_cons, u_A1_10_cons, ae_had_ee, u_ae_had_ee),
        ("Consensus+LatHVP", A1_10_cons, u_A1_10_cons, ae_had_lat, u_ae_had_lat),
    ]

    print("\n3-Way Comparison vs. Fan et al. (2023) a_e:")
    print(f"  {'Model':<20s} | {'A1^(10)':<12s} | {'alpha^-1(a_e)':<22s} | {'vs Rb-20':>9s} | {'vs Cs-18':>9s}")
    ae_results = {}
    for name, a10, ua10, had, uhad in cases:
        ainv_ae, u_tot, u_e, u_th, dae_da = solve_ainv_from_ae(a10, ua10, had, uhad)
        s_rb = (ainv_Rb - ainv_ae) / math.hypot(u_ainv_Rb, u_tot)
        s_cs = (ainv_ae - ainv_Cs) / math.hypot(u_ainv_Cs, u_tot)
        print(f"  {name:<20s} | {a10:6.3f}({ua10*1e3:3.0f}) | {ainv_ae:.10f}({u_tot*1e10:4.0f}) | {s_rb:+8.2f}s | {s_cs:+8.2f}s")
        ae_results[name] = (ainv_ae, u_tot, u_e, u_th, s_rb, s_cs, dae_da)

    ainv_cons, u_tot_c, u_e_c, u_th_c, s_rb_c, s_cs_c, dae_da_c = ae_results["AHHN24+Volkov24"]
    d_ae_to_Rb = dae_da_c * (1.0 / ainv_cons - 1.0 / ainv_Rb)
    d_ae_to_Cs = dae_da_c * (1.0 / ainv_cons - 1.0 / ainv_Cs)
    print(f"\n  Consensus a_e uncertainty budget: exp = {u_e_c*1e9:.2f}e-9, theory = {u_th_c*1e9:.2f}e-9, total = {u_tot_c*1e9:.2f}e-9")
    print(f"  BSM shift a_e(exp)-a_e(SM): vs Rb-20 = {d_ae_to_Rb*1e12:+.3f}e-12; vs Cs-18 = {d_ae_to_Cs*1e12:+.3f}e-12")
    print("  (Note: BSM Delta a_e cannot resolve Rb-20 vs Cs-18 because both recoil measurements are QED-independent.)")

    return {
        "ainv_Rb": ainv_Rb, "u_ainv_Rb": u_ainv_Rb,
        "ainv_Cs": ainv_Cs, "u_ainv_Cs": u_ainv_Cs,
        "d_ainv": d_ainv, "u_d_ainv_corr": u_d_ainv_corr,
        "sigma_corr": sigma_corr, "frac_alpha": frac_alpha, "frac_hmu": frac_hmu,
        "sigma_mass": sigma_mass, "A1_10_cons": A1_10_cons, "u_A1_10_cons": u_A1_10_cons,
        "ainv_ae_cons": ainv_cons, "u_ainv_ae_cons": u_tot_c,
        "s_rb_cons": s_rb_c, "s_cs_cons": s_cs_c,
    }


# =============================================================================
# MODULE 2: PATH-INTEGRAL & 60-DIGIT FINITE-C AUDIT
# =============================================================================
def run_module_2() -> dict:
    print("\n" + "=" * 78)
    print("MODULE 2: PATH-INTEGRAL & 60-DIGIT FINITE-C / DOPPLER / CHIRP AUDIT")
    print("=" * 78)

    # 2A. 5-pulse wavevector sensitivity in Parker (2018) simultaneous conjugate
    # Ramsey-Borde interferometer (Fig. 2; checking Supp. Sec. 3, Supp. p. 6 / arXiv PDF p. 21).
    def exact_sci_phase(n, N, T, T1p, T2p, k1, k2, kB, k3, k4):
        t_times = [0.0, T, T + T1p, T + T1p + T2p, 2.0 * T + T1p + T2p]

        def arm_eval(kicks):
            z = 0.0
            v = 0.0
            S_kin = 0.0
            phi_las = 0.0
            for idx, (tk, dk) in enumerate(zip(t_times, kicks)):
                if idx > 0:
                    dt = tk - t_times[idx - 1]
                    S_kin += 0.5 * v * v * dt
                    z += v * dt
                phi_las += dk * z
                v += dk
            return S_kin + phi_las, z, v

        p_UL, z_UL, v_UL = arm_eval([+2 * n * k1, 0.0, +2 * N * kB, 0.0, +2 * n * k4])
        p_UR, z_UR, v_UR = arm_eval([0.0, +2 * n * k2, +2 * N * kB, +2 * n * k3, 0.0])
        p_LL, z_LL, v_LL = arm_eval([+2 * n * k1, -2 * n * k2, -2 * N * kB, -2 * n * k3, 0.0])
        p_LR, z_LR, v_LR = arm_eval([0.0, 0.0, -2 * N * kB, 0.0, -2 * n * k4])

        phi_U = (p_UL - p_UR) - 0.5 * (v_UL + v_UR) * (z_UL - z_UR)
        phi_L = (p_LL - p_LR) - 0.5 * (v_LL + v_LR) * (z_LL - z_LR)
        return phi_U - phi_L

    n_t, N_t, T_t, T1p_t, T2p_t = 5.0, 125.0, 80.0, 5.0, 15.0
    wr = 0.5
    phi0 = exact_sci_phase(n_t, N_t, T_t, T1p_t, T2p_t, 1, 1, 1, 1, 1)
    phi0_formula = 16.0 * n_t * (n_t + N_t) * wr * T_t
    assert abs(phi0 - phi0_formula) < 1e-9

    eps_c = 1e-20
    sens_num = []
    for j in range(5):
        kc = [1.0 + 0.0j] * 5
        kc[j] = 1.0 + 1j * eps_c
        dphi = exact_sci_phase(n_t, N_t, T_t, T1p_t, T2p_t, *kc).imag / eps_c
        sens_num.append(dphi)

    sens_exact = [
        0.0,
        8.0 * n_t**2 * wr * T_t,
        16.0 * n_t * N_t * wr * T_t,
        8.0 * n_t**2 * wr * T_t - 8.0 * n_t**2 * wr * (T1p_t + T2p_t) - 16.0 * n_t * N_t * wr * T2p_t,
        16.0 * n_t * (n_t + N_t) * wr * T_t + 8.0 * n_t**2 * wr * (T1p_t + T2p_t) + 16.0 * n_t * N_t * wr * T2p_t,
    ]
    max_err_5pulse = max(abs(a - b) for a, b in zip(sens_num, sens_exact)) / (2.0 * phi0_formula)
    assert max_err_5pulse < 1e-14
    assert abs(sum(sens_exact) - 2.0 * phi0_formula) < 1e-9

    sens_parker_p21 = [
        0.0,
        8.0 * n_t**2 * wr * T_t,
        16.0 * n_t * N_t * wr * T_t,
        8.0 * n_t**2 * wr * T_t - 16.0 * n_t**2 * wr * T1p_t - 16.0 * n_t * N_t * wr * (T1p_t + T2p_t),
        16.0 * n_t * (n_t + N_t) * wr * T_t + 16.0 * n_t**2 * wr * T1p_t + 16.0 * n_t * N_t * wr * T1p_t,
    ]
    non_cancel_p21 = sum(sens_parker_p21) - 2.0 * phi0_formula
    expected_non_cancel = -16.0 * n_t * N_t * wr * T2p_t
    assert abs(non_cancel_p21 - expected_non_cancel) < 1e-9

    f_B_slope = (16.0 * n_t * N_t) / (32.0 * n_t * (n_t + N_t))
    f_4_slope = (16.0 * n_t * (n_t + N_t)) / (32.0 * n_t * (n_t + N_t))
    print("2A. 5-pulse wavevector sensitivity (Parker 2018 Supp. Sec. 3, Supp. p. 6 / PDF p. 21):")
    print(f"    Max path-integral vs. analytical error:  {max_err_5pulse:.2e}")
    print(f"    Slope weights at n=5, N=125:  Pulse 1 = 0.00%, Pulse 2 = {8*25/(32*5*130)*100:.2f}%, "
          f"Bloch = {f_B_slope*100:.2f}%, Pulse 3 = {8*25/(32*5*130)*100:.2f}%, Pulse 4 = {f_4_slope*100:.2f}%")
    print(f"    Parker Supp. p. 6 printed uniform-dk residual: {non_cancel_p21 / (2*phi0_formula):.5f} * 2Phi_0 "
          f"(= -16 n N wr T2' / (32 n(n+N) wr T))")

    lam_Cs = 852.34727582e-9
    k_Cs = 2.0 * math.pi / lam_Cs

    def dk_gouy_apod(sig_r):
        r = np.linspace(1e-7, 5.0e-3, 2500)
        w = 2.075e-3
        u = (r / w) ** 2
        I = np.exp(-2.0 * u) * (1.0 + 1.958 * u + 0.460 * u**2)
        A = np.sqrt(np.maximum(I, 1e-30))
        dA = np.gradient(A, r)
        d2A = np.gradient(dA, r)
        lapA_over_A = d2A / A + (dA / r) / A
        dk_loc = lapA_over_A / (2.0 * k_Cs**2)
        wt = r * np.exp(-0.5 * (r / sig_r) ** 2) * (I >= 0.85)
        return float(np.sum(wt * dk_loc) / np.sum(wt))

    Ts_ms = np.array([5.0, 10.0, 20.0, 40.0, 60.0, 80.0]) * 1e-3
    p21_impacts = {}
    for label, T1p, T2p, sv in [
        ("T1'=2ms, T2'=8ms, sv=1.5mm/s", 2e-3, 8e-3, 1.5e-3),
        ("T1'=2ms, T2'=8ms, sv=5.0mm/s", 2e-3, 8e-3, 5.0e-3),
        ("T1'=5ms, T2'=45ms, sv=5.0mm/s", 5e-3, 45e-3, 5.0e-3),
    ]:
        sig0 = 0.6e-3
        t_launch = 0.12
        phi_ex, phi_p21 = [], []
        for T in Ts_ms:
            t_pulses = [t_launch, t_launch + T, t_launch + T + T1p, t_launch + T + T1p + T2p, t_launch + 2 * T + T1p + T2p]
            dks = [dk_gouy_apod(math.hypot(sig0, sv * tp)) for tp in t_pulses]
            denom = 32.0 * n_t * (n_t + N_t) * wr
            c_ex = [
                0.0,
                8.0 * n_t**2 * wr * T,
                16.0 * n_t * N_t * wr * T,
                8.0 * n_t**2 * wr * T - 8.0 * n_t**2 * wr * (T1p + T2p) - 16.0 * n_t * N_t * wr * T2p,
                16.0 * n_t * (n_t + N_t) * wr * T + 8.0 * n_t**2 * wr * (T1p + T2p) + 16.0 * n_t * N_t * wr * T2p,
            ]
            c_p21 = [
                0.0,
                8.0 * n_t**2 * wr * T,
                16.0 * n_t * N_t * wr * T,
                8.0 * n_t**2 * wr * T - 16.0 * n_t**2 * wr * T1p - 16.0 * n_t * N_t * wr * (T1p + T2p),
                16.0 * n_t * (n_t + N_t) * wr * T + 16.0 * n_t**2 * wr * T1p + 16.0 * n_t * N_t * wr * T1p,
            ]
            phi_ex.append(sum(a * b for a, b in zip(c_ex, dks)) / denom)
            phi_p21.append(sum(a * b for a, b in zip(c_p21, dks)) / denom)
        phi_ex = np.array(phi_ex)
        phi_p21 = np.array(phi_p21)
        slope_ex = np.polyfit(Ts_ms, phi_ex, 1)[0]
        slope_p21 = np.polyfit(Ts_ms, phi_p21, 1)[0]
        diff_slope_ppb = (slope_ex - slope_p21) * 1e9
        diff_single80_ppb = ((phi_ex[-1] - phi_p21[-1]) / Ts_ms[-1]) * 1e9
        p21_impacts[label] = (diff_slope_ppb, diff_single80_ppb)
        print(f"    {label:<32s}: slope err = {diff_slope_ppb:+.4f} ppb | single-T(80ms) err = {diff_single80_ppb:+.4f} ppb")

    # 2B. Gravity-gradient O(gamma) path integral (Parker 2018 Supp. Sec. 4A, Supp. p. 9 / PDF p. 24)
    # Verified against Zhong et al. (2020, arXiv:1901.03487) Eqs. (5)-(6):
    #   Eq. (5): Phi = -2 n T [w_m - 8 w_r (n+N) - w_r gamma C_{IJ,T}] + phi_{IJ}
    #   Eq. (6): C_{BD,T} = (2/3) n (2 T^2 + 3 T T' + 3 T'^2) + (4/3) N (T^2 + 3 T T2' + 3 T2'^2)
    def exact_gg_phase(n, N, T, T1p, T2p, gamma):
        w = math.sqrt(gamma) if gamma > 0.0 else 0.0
        t_times = [0.0, T, T + T1p, T + T1p + T2p, 2.0 * T + T1p + T2p]

        def arm_gg(kicks):
            z = 0.0
            v = 0.0
            S = 0.0
            phi_las = 0.0
            for idx, (tk, dk) in enumerate(zip(t_times, kicks)):
                if idx > 0:
                    dt = tk - t_times[idx - 1]
                    if w == 0.0:
                        z_new = z + v * dt
                        v_new = v
                        S += 0.5 * v * v * dt
                    else:
                        ch, sh = math.cosh(w * dt), math.sinh(w * dt)
                        z_new = z * ch + (v / w) * sh
                        v_new = z * w * sh + v * ch
                        S += 0.5 * (z_new * v_new - z * v)
                    z, v = z_new, v_new
                phi_las += dk * z
                v += dk
            return S + phi_las, z, v

        p_UL, z_UL, v_UL = arm_gg([+2 * n, 0.0, +2 * N, 0.0, +2 * n])
        p_UR, z_UR, v_UR = arm_gg([0.0, +2 * n, +2 * N, +2 * n, 0.0])
        p_LL, z_LL, v_LL = arm_gg([+2 * n, -2 * n, -2 * N, -2 * n, 0.0])
        p_LR, z_LR, v_LR = arm_gg([0.0, 0.0, -2 * N, 0.0, -2 * n])
        phi_U = (p_UL - p_UR) - 0.5 * (v_UL + v_UR) * (z_UL - z_UR)
        phi_L = (p_LL - p_LR) - 0.5 * (v_LL + v_LR) * (z_LL - z_LR)
        return phi_U - phi_L

    gam_eps = 1e-4
    T_g, T1_g, T2_g = 0.080, 0.005, 0.015
    Tp_g = T1_g + T2_g
    gamma_earth = 3.08e-6
    for N_g in [0.0, 125.0, 200.0]:
        dphi_gam_num = (exact_gg_phase(5.0, N_g, T_g, T1_g, T2_g, gam_eps)
                        - exact_gg_phase(5.0, N_g, T_g, T1_g, T2_g, 0.0)) / gam_eps
        exact_gg = (
            (4.0 / 3.0) * 5.0**2 * wr * T_g * (2 * T_g**2 + 3 * T_g * Tp_g + 3 * Tp_g**2)
            + (8.0 / 3.0) * 5.0 * N_g * wr * T_g * (T_g**2 + 3 * T_g * T2_g + 3 * T2_g**2)
        )
        rel_gg_err = abs(dphi_gam_num - exact_gg) / abs(exact_gg)
        assert rel_gg_err < 1e-5
        omitted_term = (4.0 / 3.0) * 5.0**2 * wr * T_g * (3 * T_g * T1_g + 6 * T1_g * T2_g)
        gg_err_ppb = 0.5 * (omitted_term * gamma_earth) / (16.0 * 5.0 * (5.0 + N_g) * wr * T_g) * 1e9
        if N_g == 0.0:
            gg_N0_err_ppb = gg_err_ppb
            gg_rel_check = rel_gg_err
        elif N_g == 125.0:
            gg_N125_err_ppb = gg_err_ppb
        else:
            gg_N200_err_ppb = gg_err_ppb

    print("\n2B. Gravity-gradient O(gamma) path integral (Parker 2018 Supp. Sec. 4A, Supp. p. 9 / PDF p. 24):")
    print(f"    Exact n^2 & nN brackets (matching Zhong et al. 2020, arXiv:1901.03487, Eq. (6)) verified for N=0,125,200 (rel err {gg_rel_check:.2e})")
    print(f"    Parker Supp. p. 9 omitted (3TT1'+6T1'T2') impact (gamma=3.08e-6 s^-2, T=80ms, T1'=5ms, T2'=15ms):")
    print(f"      at N=0:   {gg_N0_err_ppb:+.4f} ppb in alpha")
    print(f"      at N=125: {gg_N125_err_ppb:+.4f} ppb in alpha | at N=200: {gg_N200_err_ppb:+.4f} ppb in alpha (negligible)")

    # 2C. 60-digit finite-c / light-cone / Doppler / frequency-chirp audit of BOTH experiments
    getcontext().prec = 60
    D = Decimal
    c_D = D("299792458")
    pi_D = D("3.14159265358979323846264338327950288419716939937510582097494459")
    hbar_D = D("1.054571817e-34")

    m_Cs_D = D("132.9054519585") * D("1.66053906892e-27")
    hm_Cs_D = hbar_D / m_Cs_D
    lam_Cs_D = D("852.34727582e-9")
    kL_Cs = D(2) * pi_D / lam_Cs_D
    wL_Cs = c_D * kL_Cs
    wr_Cs = hm_Cs_D * kL_Cs * kL_Cs / D(2)

    def parker_60digit_audit(v0_val, g_val, zM_val, ramp_on=True, dual_bloch=False, rel_action=True):
        n_d, N_d = D(5), D(125)
        T_d, T1_d, T2_d = D("0.080"), D("0.002"), D("0.008")
        g_d = D(str(g_val))
        v0_d = D(str(v0_val))
        zM_d = D(str(zM_val))
        bt = -D(2) * kL_Cs * g_d if ramp_on else D(0)
        wm_d = D(8) * (n_d + N_d) * wr_Cs

        def phi_eff(z, t, s_val):
            tu = t - z / c_D
            td = t - (D(2) * zM_d - z) / c_D
            phi_u = -wL_Cs * tu - (bt / D(4)) * tu * tu
            phi_d = -(wL_Cs + s_val * wm_d) * td + (bt / D(4)) * td * td
            return phi_u - phi_d

        def K_eff(z, t, s_val):
            tu = t - z / c_D
            td = t - (D(2) * zM_d - z) / c_D
            return (wL_Cs + (bt / D(2)) * tu) / c_D + (wL_Cs - (bt / D(2)) * td + s_val * wm_d) / c_D

        ts = [D(0), T_d, T_d + T1_d, T_d + T1_d + T2_d, D(2) * T_d + T1_d + T2_d]

        def run_arm(mults, s_pulses):
            z, v, S_hb, phi_l = D(0), v0_d, D(0), D(0)
            for i in range(5):
                M = D(mults[i])
                if M != 0:
                    sv = s_pulses[i]
                    phi_l += M * phi_eff(z, ts[i], sv)
                    v += hm_Cs_D * M * K_eff(z, ts[i], sv)
                if i < 4:
                    dt = ts[i + 1] - ts[i]
                    S_hb += ((D("0.5") * v * v - g_d * z) * dt - g_d * v * dt * dt + (g_d * g_d * dt**3) / D(3)) / hm_Cs_D
                    if rel_action:
                        if g_d != 0:
                            int_v4 = (v**5 - (v - g_d * dt) ** 5) / (D(5) * g_d)
                        else:
                            int_v4 = (v**4) * dt
                        S_hb += (int_v4 / (D(8) * c_D * c_D)) / hm_Cs_D
                    z += v * dt - D("0.5") * g_d * dt * dt
                    v -= g_d * dt
            return z, v, S_hb + phi_l

        sB_U = D("-0.5") if dual_bloch else D(0)
        sB_L = D("+0.5") if dual_bloch else D(0)
        sU = [D(0), D(0), sB_U, D(-1), D(-1)]
        sL = [D(0), D(0), sB_L, D(+1), D(+1)]

        zUL, vUL, pUL = run_arm([+5, 0, +125, 0, +5], sU)
        zUR, vUR, pUR = run_arm([0, +5, +125, +5, 0], sU)
        zLL, vLL, pLL = run_arm([+5, -5, -125, -5, 0], sL)
        zLR, vLR, pLR = run_arm([0, 0, -125, 0, -5], sL)

        phi_U = (pUL - pUR) - D("0.5") * (vUL + vUR) * (zUL - zUR) / hm_Cs_D
        phi_L = (pLL - pLR) - D("0.5") * (vLL + vLR) * (zLL - zLR) / hm_Cs_D
        phi_rec = D(16) * n_d * (n_d + N_d) * wr_Cs * T_d
        return float((phi_U - phi_L) / phi_rec) * 1e9

    pk_pure_wm = parker_60digit_audit(0.0, 0.0, 1.6, ramp_on=False, dual_bloch=False, rel_action=False)
    pk_doppler = parker_60digit_audit(2.0, 0.0, 1.6, ramp_on=False, dual_bloch=False, rel_action=False)
    pk_g_noramp = parker_60digit_audit(0.0, 9.8, 1.6, ramp_on=False, dual_bloch=False, rel_action=False)
    pk_g_ramp = parker_60digit_audit(0.0, 9.8, 1.6, ramp_on=True, dual_bloch=False, rel_action=False)
    pk_dual_bloch = parker_60digit_audit(0.0, 9.8, 1.6, ramp_on=True, dual_bloch=True, rel_action=False)
    pk_zM5 = parker_60digit_audit(0.0, 9.8, 5.0, ramp_on=True, dual_bloch=False, rel_action=False)
    pk_rel = parker_60digit_audit(0.0, 9.8, 1.6, ramp_on=True, dual_bloch=False, rel_action=True)

    doppler_pure = pk_doppler - pk_pure_wm
    dual_bloch_diff = pk_dual_bloch - pk_g_ramp
    zM_diff = pk_zM5 - pk_g_ramp
    rel_diff = pk_rel - pk_g_ramp

    m_Rb_D = D("86.9091805291") * D("1.66053906892e-27")
    hm_Rb_D = hbar_D / m_Rb_D
    lam_Rb_D = D("780.241209686e-9")
    kR0_D = D(2) * pi_D / lam_Rb_D
    w1_Rb = c_D * kR0_D
    w_hfs_Rb = D(2) * pi_D * D("6.834682610904290e9")
    kB0_D = kR0_D
    g_Rb = D("9.809")
    TR_Rb, T_Rb, t_acc_Rb = D("0.020"), D("0.0329"), D("0.0229")
    NB_D = D(500)
    vr_Rb = hm_Rb_D * kB0_D

    wr_Rb_D = hm_Rb_D * kR0_D * kR0_D / D(2)

    def morel_60digit_4spec(v0_up, v0_dn, tuned_beam="absorbed", include_4wr=True):
        beta_mag = D(2) * kR0_D * g_Rb
        w0_base = w_hfs_Rb + (D(4) * wr_Rb_D if include_4wr else D(0))
        dw_R0_list = []
        for eps_R in (+1, -1):
            for eps_B in (+1, -1):
                eR, eB = D(eps_R), D(eps_B)
                v0 = D(str(v0_up)) if eps_B == +1 else D(str(v0_dn))
                z0 = D("0.85")
                dw_init = eR * D(2) * kR0_D * v0
                b_R = -eR * beta_mag

                def eval_Phi(dw_step):
                    def phi_raman(z, t, seg):
                        tu = t - z / c_D
                        td = t + z / c_D

                        def int_wR(tau):
                            if seg == 1:
                                return (w0_base + dw_init) * tau + D("0.5") * b_R * tau * tau
                            return (w0_base + dw_init + dw_step) * tau + D("0.5") * b_R * (tau - T_Rb) ** 2

                        def wR_at(tau):
                            if seg == 1:
                                return w0_base + dw_init + b_R * tau
                            return w0_base + dw_init + dw_step + b_R * (tau - T_Rb)

                        if tuned_beam == "absorbed":
                            # Swept higher-frequency beam (w2 = w1 + wR): k_eff = (2*w1 + wR)/c
                            if eps_R == +1:
                                ph = D(2) * w1_Rb * z / c_D - int_wR(tu)
                                K = (D(2) * w1_Rb + wR_at(tu)) / c_D
                            else:
                                ph = -D(2) * w1_Rb * z / c_D - int_wR(td)
                                K = -(D(2) * w1_Rb + wR_at(td)) / c_D
                        else:
                            # Swept lower-frequency beam (w1_swept = w2 - wR): k_eff = (2*w2 - wR)/c
                            if eps_R == +1:
                                ph = D(2) * w1_Rb * z / c_D - int_wR(td)
                                K = (D(2) * w1_Rb - wR_at(td)) / c_D
                            else:
                                ph = -D(2) * w1_Rb * z / c_D - int_wR(tu)
                                K = -(D(2) * w1_Rb - wR_at(tu)) / c_D
                        return ph, K

                    def run_rb(kicks):
                        ts_r = [D(0), TR_Rb, t_acc_Rb, T_Rb, T_Rb + TR_Rb]
                        segs = [1, 1, 0, 2, 2]
                        z, v, S_hb, phi_l = z0, v0, D(0), D(0)
                        for i in range(5):
                            s_i = kicks[i]
                            if s_i != 0:
                                if i == 2:
                                    K = D(s_i) * D(2) * kB0_D
                                    phi_l += K * z
                                    v += hm_Rb_D * K
                                else:
                                    ph_r, K_r = phi_raman(z, ts_r[i], segs[i])
                                    phi_l += D(s_i) * ph_r
                                    v += hm_Rb_D * (D(s_i) * K_r)
                            if i < 4:
                                dt = ts_r[i + 1] - ts_r[i]
                                S_hb += ((D("0.5") * v * v - g_Rb * z) * dt - g_Rb * v * dt * dt + (g_Rb * g_Rb * dt**3) / D(3)) / hm_Rb_D
                                z += v * dt - D("0.5") * g_Rb * dt * dt
                                v -= g_Rb * dt
                        return z, v, S_hb + phi_l

                    zA, vA, pA = run_rb([+1, -1, eps_B * 500, 0, +1])
                    zB, vB, pB = run_rb([0, 0, eps_B * 500, +1, 0])
                    return (pA - pB) + D("0.5") * (vA + vB) / hm_Rb_D * (zB - zA)

                dw = eR * D(2) * kR0_D * (eB * D(2) * NB_D * vr_Rb - g_Rb * T_Rb)
                for _ in range(3):
                    f0 = eval_Phi(dw)
                    f1 = eval_Phi(dw + D(1))
                    dw -= f0 / (f1 - f0)
                dw_R0_list.append((eps_R, eps_B, dw))

        sgn = D(1) if tuned_beam == "absorbed" else D(-1)
        kR_zv = (D(2) * w1_Rb + sgn * w0_base) / (D(2) * c_D)
        hm_meas = (sum(abs(x[2]) for x in dw_R0_list) / D(4)) / (D(4) * NB_D * kB0_D * kR_zv)
        err_hm_raw_ppb = float((hm_meas - hm_Rb_D) / hm_Rb_D) * 1e9
        recoil_sep_ppb = float(sgn * D(2) * vr_Rb / c_D) * 1e9
        df_pp = float(dw_R0_list[0][2] / (D(2) * pi_D))
        df_mp = float(dw_R0_list[2][2] / (D(2) * pi_D))
        return df_pp, df_mp, err_hm_raw_ppb, recoil_sep_ppb, err_hm_raw_ppb - recoil_sep_ppb

    m_fp, m_fm, morel_raw_hm_ppb, morel_rec_ppb, morel_resid_hm_ppb = morel_60digit_4spec(-8.0, -1.5, "absorbed", True)
    _, _, morel_raw_dn_ppb, morel_rec_dn_ppb, morel_resid_dn_ppb = morel_60digit_4spec(-8.0, -1.5, "emitted", True)
    print("\n2C. 60-digit retarded-phase / Doppler / frequency-chirp / relativistic-action audit:")
    print(f"    Parker (2018) pure wm/c (v0=0, g=0, no ramp):             {pk_pure_wm:+.6f} ppb in h/m")
    print(f"    Parker (2018) Sec. 10 Phi_(dk) (v0=0, g=9.8, with ramp):  {pk_g_ramp:+.6f} ppb in h/m (no-ramp: {pk_g_noramp:+.6f})")
    print(f"    Parker (2018) Sec. 15 Doppler (v0=2m/s vs 0):             {doppler_pure:+.6f} ppb in h/m (-v0/c = {-2.0/299792458*1e9:+.6f})")
    print(f"    Parker (2018) dual-Bloch shift residual:                  {dual_bloch_diff:+.3e} ppb in h/m")
    print(f"    Parker (2018) mirror z_M (1.6m vs 5.0m) invariance:       {zM_diff:+.3e} ppb in h/m")
    print(f"    Parker (2018) relativistic v^4/(8c^2) action shift:       {rel_diff:+.3e} ppb in h/m")
    print(f"    Morel  (2020) asymmetric elevator (v0=-8.0 vs -1.5 m/s):  df(+1,+1)={m_fp:+.2f} Hz, df(-1,+1)={m_fm:+.2f} Hz")
    print(f"    Morel  (2020) 4-spectrum raw finite-c residual (abs/emit): {morel_raw_hm_ppb:+.6f} / {morel_raw_dn_ppb:+.6f} ppb in h/m "
          f"({0.5*morel_raw_hm_ppb:+.6f} ppb in alpha)")
    print(f"    Morel  (2020) after +/-2 v_r/c arm-sep term ({morel_rec_ppb:+.6f} ppb): "
          f"{morel_resid_hm_ppb:+.3e} / {morel_resid_dn_ppb:+.3e} ppb in h/m")

    assert abs(pk_pure_wm - (-0.058749)) < 1e-4
    assert abs(doppler_pure - (-6.671282)) < 1e-4
    assert abs(pk_g_noramp - 4.190858) < 1e-3
    assert abs(dual_bloch_diff) < 1e-6
    assert abs(zM_diff) < 1e-6
    assert abs(rel_diff) < 1e-5
    assert abs(morel_resid_hm_ppb) < 1e-4 and abs(morel_resid_dn_ppb) < 1e-4

    return {
        "max_err_5pulse": max_err_5pulse,
        "p21_impacts": p21_impacts,
        "gg_N0_err_ppb": gg_N0_err_ppb,
        "gg_N125_err_ppb": gg_N125_err_ppb,
        "gg_N200_err_ppb": gg_N200_err_ppb,
        "pk_g_noramp": pk_g_noramp,
        "morel_raw_alpha_ppb": 0.5 * morel_raw_hm_ppb,
        "morel_resid_hm_ppb": morel_resid_hm_ppb,
    }


# =============================================================================
# MODULE 3: NON-PERTURBATIVE SPECKLE ANALYSIS, MOREL AUDIT, & n=5 BRAGG TDSE
# =============================================================================
def run_module_3() -> dict:
    print("\n" + "=" * 78)
    print("MODULE 3: NON-PERTURBATIVE SPECKLE IDENTITY, CONDITIONS, MOREL AUDIT & BRAGG TDSE")
    print("=" * 78)

    lam_Cs = 852.34727582e-9
    k_Cs = 2.0 * math.pi / lam_Cs

    # -------------------------------------------------------------------------
    # 3A. Exact non-perturbative paraxial IBP identity (two equivalent forms):
    #   (IBP-1) <P dk_rel> = -(1/k^2)<I P'(I) |grad ln A|^2>
    #                        + (1/(2 k^2))<P(I) (|grad ln A|^2 - |grad phi|^2)>
    #   (IBP-2) <P dk_rel> = (1/k^2)<(P(I)/2 - I P'(I)) |grad ln A|^2>
    #                        - (1/(2 k^2))<P(I) |grad phi|^2>
    # -------------------------------------------------------------------------
    rng = np.random.default_rng(42)
    N_grid = 256
    L_box = 4.0e-3
    dx = L_box / N_grid
    freqs = np.fft.fftfreq(N_grid, d=dx)
    kx = 2.0 * np.pi * freqs
    KX, KY = np.meshgrid(kx, kx, indexing="ij")
    K2 = KX**2 + KY**2

    l_corr = 120.0e-6
    psd = np.exp(-0.25 * l_corr**2 * K2)
    white = rng.standard_normal((N_grid, N_grid)) + 1j * rng.standard_normal((N_grid, N_grid))
    phi0 = np.real(np.fft.ifft2(white * np.sqrt(psd)))
    phi0 *= 0.09 / np.std(phi0)

    E0 = np.exp(1j * phi0)
    z_prop = 0.50
    E_z = np.fft.ifft2(np.fft.fft2(E0) * np.exp(-1j * K2 * z_prop / (2.0 * k_Cs)))

    A = np.abs(E_z)
    I = A**2
    sigma_I_sim = float(np.std(I) / np.mean(I))

    A_fft = np.fft.fft2(A)
    Ax = np.real(np.fft.ifft2(1j * KX * A_fft))
    Ay = np.real(np.fft.ifft2(1j * KY * A_fft))
    lapA = np.real(np.fft.ifft2(-K2 * A_fft))

    E_fft = np.fft.fft2(E_z)
    Ex = np.fft.ifft2(1j * KX * E_fft)
    Ey = np.fft.ifft2(1j * KY * E_fft)
    phix = np.imag(np.conj(E_z) * Ex) / I
    phiy = np.imag(np.conj(E_z) * Ey) / I

    gradA_over_A_sq = (Ax**2 + Ay**2) / I
    gradphi_sq = phix**2 + phiy**2
    dk_rel = (lapA / A - gradphi_sq) / (2.0 * k_Cs**2)

    def check_ibp(name, P_fn, dP_fn):
        P = P_fn(I)
        dP = dP_fn(I)
        meanP = np.mean(P)
        lhs = np.mean(P * dk_rel) / meanP
        term1 = -(1.0 / k_Cs**2) * np.mean(I * dP * gradA_over_A_sq) / meanP
        term2 = (0.5 / k_Cs**2) * np.mean(P * (gradA_over_A_sq - gradphi_sq)) / meanP
        rhs = term1 + term2
        u1 = (1.0 / k_Cs**2) * np.mean((0.5 * P - I * dP) * gradA_over_A_sq) / meanP
        u2 = -(0.5 / k_Cs**2) * np.mean(P * gradphi_sq) / meanP
        assert abs((u1 + u2) - rhs) <= 1e-14 * max(abs(rhs), 1e-18)
        rel_err = abs(lhs - rhs) / max(abs(lhs), 1e-18)
        print(f"    {name:<26s}: LHS = {lhs*1e9:+9.3f} ppb | RHS = {rhs*1e9:+9.3f} ppb "
              f"(T1={term1*1e9:+8.2f}, T2={term2*1e9:+6.2f}) | rel_err = {rel_err:.2e}")
        return lhs, rhs, rel_err

    print(f"3A. Non-perturbative paraxial IBP identity (2D FFT Helmholtz, l=120um, z=0.50m, sig_I={sigma_I_sim*100:.2f}%):")
    _, _, err_p1 = check_ibp("Uniform P(I) = 1", lambda u: np.ones_like(u), lambda u: np.zeros_like(u))
    _, _, err_pI = check_ibp("Flux    P(I) = I", lambda u: u, lambda u: np.ones_like(u))
    lhs_bloch, _, err_bloch = check_ibp(
        "Monotonic Bloch P'(I)>0",
        lambda u: 0.5 * (1.0 + np.tanh((u - 0.92) / 0.10)),
        lambda u: 0.5 / (0.10 * np.cosh((u - 0.92) / 0.10) ** 2),
    )
    a_br = 0.5 * math.pi * (1.10**2)
    lhs_bragg, _, err_bragg = check_ibp(
        "Over-driven Bragg P'(I)<0",
        lambda u: np.sin(a_br * u**2) ** 2,
        lambda u: 4.0 * a_br * u * np.sin(a_br * u**2) * np.cos(a_br * u**2),
    )
    assert err_p1 < 1e-10 and err_pI < 1e-12
    assert err_bloch < 1e-5 and err_bragg < 1e-5
    assert lhs_bloch < 0.0 and lhs_bragg > 0.0

    # 3A-i. Counterexample (Round 1): equal unweighted means <|grad ln A|^2> = <|grad phi|^2>
    # do NOT remove T2 because T2 is weighted by P(I).
    N1d = 4096
    x1d = np.linspace(0.0, 2.0 * np.pi, N1d, endpoint=False)
    dx1d = 2.0 * np.pi / N1d
    k1d = 2.0 * np.pi * np.fft.fftfreq(N1d, d=dx1d)
    w1d = 0.5 * (1.0 + np.tanh(6.0 * np.cos(x1d)))
    lnA1d = 3.0 * (2.0 * w1d - 1.0) + 0.3 * w1d * np.cos(20.0 * x1d)
    A1d = np.exp(lnA1d)
    I1d = A1d**2
    dlnA1d = np.real(np.fft.ifft(1j * k1d * np.fft.fft(lnA1d)))
    d2lnA1d = np.real(np.fft.ifft(-(k1d**2) * np.fft.fft(lnA1d)))
    phi1d_raw = (1.0 - w1d) * np.cos(20.0 * x1d)
    dphi1d_raw = np.real(np.fft.ifft(1j * k1d * np.fft.fft(phi1d_raw)))
    c_scale = math.sqrt(float(np.mean(dlnA1d**2) / np.mean(dphi1d_raw**2)))
    dphi1d = c_scale * dphi1d_raw
    assert abs(np.mean(dlnA1d**2) - np.mean(dphi1d**2)) < 1e-12
    dk1d = 0.5 * (d2lnA1d + dlnA1d**2 - dphi1d**2)  # k = 1

    print("\n    [Counterexample to equal-unweighted-means corollary (k=1, periodic 2*pi)]:")
    print(f"      c_scale = {c_scale:.6f}, <|dlnA|^2> = <|dphi|^2> = {np.mean(dlnA1d**2):.4f}")
    ce_vals = {}
    for p_exp in [0.05, 0.25, 0.49, 0.50, 0.51, 1.00]:
        P1d = I1d**p_exp
        dP1d = p_exp * I1d ** (p_exp - 1.0)
        mP = np.mean(P1d)
        lhs_ce = float(np.mean(P1d * dk1d) / mP)
        t1_ce = float(-np.mean(I1d * dP1d * dlnA1d**2) / mP)
        t2_ce = float(0.5 * np.mean(P1d * (dlnA1d**2 - dphi1d**2)) / mP)
        u1_ce = float(np.mean((0.5 * P1d - I1d * dP1d) * dlnA1d**2) / mP)
        u2_ce = float(-0.5 * np.mean(P1d * dphi1d**2) / mP)
        assert abs(lhs_ce - (t1_ce + t2_ce)) < 1e-12
        assert abs(lhs_ce - (u1_ce + u2_ce)) < 1e-12
        ce_vals[p_exp] = (lhs_ce, t1_ce, t2_ce)
        print(f"      P = I^{p_exp:4.2f}: <P dk>/<P> = {lhs_ce:+8.4f} (T1={t1_ce:+8.4f}, T2={t2_ce:+8.4f} | U1={u1_ce:+8.4f}, U2={u2_ce:+8.4f})")
    assert ce_vals[0.05][0] > 3.2 and ce_vals[0.05][0] < 3.4
    assert ce_vals[0.50][0] <= 0.0 and ce_vals[1.00][0] <= 0.0

    # 3A-ii. Condition 1 (Unconditional I P'/P >= 1/2) on Parker's Floquet Bloch survival P_125(U0)
    wr_Cs = 2.0 * math.pi * 2066.3266
    s_osc_pk = wr_Cs * (8.0e-3 / 125.0)
    print("\n    [Condition 1 — Unconditional sign (I P'/P >= 1/2) on Parker Cs Floquet P_125(U0)]:")
    pk_logslopes = {}
    for U0 in [9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 14.5, 15.0]:
        _, P0, _, _, _ = ws_floquet_solve(U0, s_osc_pk, 125, M_trunc=16, n_steps=80)
        _, Pp, _, _, _ = ws_floquet_solve(U0 * 1.005, s_osc_pk, 125, M_trunc=16, n_steps=80)
        _, Pm, _, _, _ = ws_floquet_solve(U0 * 0.995, s_osc_pk, 125, M_trunc=16, n_steps=80)
        dlnP_dlnU = (math.log(Pp) - math.log(Pm)) / math.log(1.005 / 0.995)
        pk_logslopes[U0] = (P0, dlnP_dlnU)
        print(f"      U0={U0:4.1f} Er: P_125 = {P0:.5f}, d(ln P_125)/d(ln U0) = {dlnP_dlnU:+7.3f} "
              f"({'PASS >= 0.5' if dlnP_dlnU >= 0.5 else 'below 0.5'})")

    def slope_minus_half(U0):
        _, Pp, _, _, _ = ws_floquet_solve(U0 * 1.005, s_osc_pk, 125, M_trunc=16, n_steps=80)
        _, Pm, _, _, _ = ws_floquet_solve(U0 * 0.995, s_osc_pk, 125, M_trunc=16, n_steps=80)
        return (math.log(Pp) - math.log(Pm)) / math.log(1.005 / 0.995) - 0.5

    U0_crit_pk = brentq(slope_minus_half, 14.0, 15.0, xtol=1e-3)
    _, P_crit_pk, _, _, _ = ws_floquet_solve(U0_crit_pk, s_osc_pk, 125, M_trunc=16, n_steps=80)
    print(f"      Exact crossing d(ln P_125)/d(ln U0) = 0.5 at U0 = {U0_crit_pk:.2f} Er (P_125 = {P_crit_pk:.4f})")
    assert U0_crit_pk > 14.4 and P_crit_pk > 0.94

    # 3A-iii. Condition 2 (Circularly symmetric complex Gaussian Rician speckle: E[T2] = 0 for ANY P(I))
    print("\n    [Condition 2 — Circularly symmetric Rician speckle (E[|grad ln A|^2 - |grad phi|^2 | I] = 0, P = I^0.05)]:")
    Ng_r = 128
    L_r = 4.0e-3
    dx_r = L_r / Ng_r
    kx_r = 2.0 * np.pi * np.fft.fftfreq(Ng_r, d=dx_r)
    KXr, KYr = np.meshgrid(kx_r, kx_r, indexing="ij")
    K2r = KXr**2 + KYr**2
    psd_r = np.exp(-0.25 * (120.0e-6) ** 2 * K2r)
    rng_r = np.random.default_rng(123)
    rician_zscores = {}
    for sig_s in [0.005, 0.05, 0.20]:
        t1_list, t2_list, tot_list = [], [], []
        n_real = 40
        for _ in range(n_real):
            zw = (rng_r.standard_normal((Ng_r, Ng_r)) + 1j * rng_r.standard_normal((Ng_r, Ng_r))) / math.sqrt(2.0)
            Es = np.fft.ifft2(zw * np.sqrt(psd_r))
            Es *= sig_s / math.sqrt(float(np.mean(np.abs(Es) ** 2)))
            Er_f = 1.0 + Es
            Ar = np.abs(Er_f)
            Ir = Ar**2
            Af = np.fft.fft2(Ar)
            Axr = np.real(np.fft.ifft2(1j * KXr * Af))
            Ayr = np.real(np.fft.ifft2(1j * KYr * Af))
            Ef = np.fft.fft2(Er_f)
            Exr = np.fft.ifft2(1j * KXr * Ef)
            Eyr = np.fft.ifft2(1j * KYr * Ef)
            pxr = np.imag(np.conj(Er_f) * Exr) / Ir
            pyr = np.imag(np.conj(Er_f) * Eyr) / Ir
            ga2r = (Axr**2 + Ayr**2) / Ir
            gp2r = pxr**2 + pyr**2
            Pr = Ir**0.05
            dPr = 0.05 * Ir ** (-0.95)
            mPr = np.mean(Pr)
            t1r = -(1.0 / k_Cs**2) * float(np.mean(Ir * dPr * ga2r) / mPr) * 1e9
            t2r = (0.5 / k_Cs**2) * float(np.mean(Pr * (ga2r - gp2r)) / mPr) * 1e9
            t1_list.append(t1r)
            t2_list.append(t2r)
            tot_list.append(t1r + t2r)
        m_t1 = float(np.mean(t1_list))
        m_t2 = float(np.mean(t2_list))
        se_t2 = float(np.std(t2_list, ddof=1) / math.sqrt(n_real))
        z_t2 = abs(m_t2) / se_t2
        rician_zscores[sig_s] = z_t2
        print(f"      sig_s={sig_s:.3f} (40 runs): E[T1]={m_t1:+9.4f} ppb | E[T2]={m_t2:+8.4f} +/- {se_t2:.4f} ppb (|z|={z_t2:.2f}) | E[tot]={np.mean(tot_list):+9.4f} ppb")
        assert z_t2 < 3.0 and np.mean(tot_list) < 0.0

    # Fresnel propagation mixing check (l = 80 um, z_l = 4.72 cm)
    l_fr = 80.0e-6
    z_l_fr = k_Cs * l_fr**2
    psd_fr = np.exp(-0.25 * l_fr**2 * K2r)
    w_fr = rng_r.standard_normal((Ng_r, Ng_r)) + 1j * rng_r.standard_normal((Ng_r, Ng_r))
    scr = np.real(np.fft.ifft2(w_fr * np.sqrt(psd_fr)))
    scr *= 0.05 / np.std(scr)
    print(f"    [Fresnel propagation mixing check (l=80um, z_l = k l^2 = {z_l_fr*100:.2f} cm, P = I^0.05)]:")
    for kind, E_init in [("Amp screen (1+a)", 1.0 + scr), ("Phase screen exp(i phi)", np.exp(1j * scr))]:
        Ef0 = np.fft.fft2(E_init)
        pts = []
        for zm in [0.0, 0.5, 5.0, 10.0]:
            Ez_f = np.fft.ifft2(Ef0 * np.exp(-1j * K2r * (zm * z_l_fr) / (2.0 * k_Cs)))
            Az = np.abs(Ez_f)
            Iz = Az**2
            Afz = np.fft.fft2(Az)
            Axz = np.real(np.fft.ifft2(1j * KXr * Afz))
            Ayz = np.real(np.fft.ifft2(1j * KYr * Afz))
            Efz = np.fft.fft2(Ez_f)
            Exz = np.fft.ifft2(1j * KXr * Efz)
            Eyz = np.fft.ifft2(1j * KYr * Efz)
            ga2z = (Axz**2 + Ayz**2) / Iz
            gp2z = (np.imag(np.conj(Ez_f) * Exz) / Iz) ** 2 + (np.imag(np.conj(Ez_f) * Eyz) / Iz) ** 2
            Pz = Iz**0.05
            dPz = 0.05 * Iz ** (-0.95)
            totz = (-(1.0 / k_Cs**2) * np.mean(Iz * dPz * ga2z) + (0.5 / k_Cs**2) * np.mean(Pz * (ga2z - gp2z))) / np.mean(Pz) * 1e9
            pts.append(f"z/z_l={zm:4.1f}:{totz:+7.2f}ppb")
        print(f"      {kind:<24s}: " + " | ".join(pts))

    # 3A-iv. Condition 3 Mathematical & Physical Audits (Addressing Revision Round 2 Point 2):
    #   (a) Constructive segregated-gradient counterexample showing unweighted 0.5<|dlnA|^2>
    #       FAILS without a stationarity/independence assumption, while 1/f_surv holds.
    #   (b) Stationary Gaussian anti-correlation verification: E[|grad ln A|^2 | I] = E[|grad a|^2]/I
    #       is strictly decreasing in I => E[P |grad ln A|^2]/E[P] <= E[|grad ln A|^2] for any P'>=0.
    #   (c) Non-attenuation of static quadratic mean <|grad ln A|^2> under transverse thermal motion.
    #   (d) Paraxial z-propagation collapse of pure-amplitude modulation (z_l = 0.184 mm at l=5 um).
    #   (e) Exact zero of the 5x5 CCD boxcar transfer function at q_x = 2*pi/L (no spectrum-free bound).
    print("\n    [Condition 3 Audits — Weighted vs. Unweighted, Stationary Anti-Correlation, Thermal Non-Attenuation & z-Collapse]:")

    # (a) Constructive segregated-gradient pure-amplitude counterexample (k = 1)
    N_seg = 16384
    x_seg = np.linspace(0.0, 2.0 * np.pi, N_seg, endpoint=False)
    k_seg = 2.0 * np.pi * np.fft.fftfreq(N_seg, d=2.0 * np.pi / N_seg)
    f_tgt = 0.077
    s_out = 0.5 * (1.0 + np.tanh(20.0 * (np.cos(x_seg) - math.cos(math.pi * f_tgt))))
    s_in = 0.5 * (1.0 + np.tanh(40.0 * (np.cos(x_seg) - math.cos(math.pi * f_tgt * 0.65))))
    lnA_seg = 0.25 * s_out + 0.02 * s_in * np.cos(800.0 * x_seg)
    I_seg = np.exp(2.0 * lnA_seg)
    dlnA_seg = np.real(np.fft.ifft(1j * k_seg * np.fft.fft(lnA_seg)))
    d2lnA_seg = np.real(np.fft.ifft(-(k_seg**2) * np.fft.fft(lnA_seg)))
    dk_seg = 0.5 * (d2lnA_seg + dlnA_seg**2)  # pure amplitude modulation (phi = 0)
    P_seg = 0.5 * (1.0 + np.tanh((I_seg - 1.25) / 0.04))
    f_surv_seg = float(np.mean(P_seg) / np.max(P_seg))
    lhs_seg = float(np.mean(P_seg * dk_seg) / np.mean(P_seg))
    unwt_seg = float(0.5 * np.mean(dlnA_seg**2))
    wt_seg = float(0.5 * np.mean(P_seg * dlnA_seg**2) / np.mean(P_seg))
    fsurv_seg = unwt_seg / f_surv_seg
    assert lhs_seg > 4.0 * unwt_seg and lhs_seg <= wt_seg <= fsurv_seg + 1e-9
    print(f"      (a) Segregated pure-amp counterexample (f_surv={f_surv_seg:.4f}, 1/f_surv={1/f_surv_seg:.2f}x):")
    print(f"          <P dk>/<P> = {lhs_seg:+.4f} vs unweighted 0.5<|dlnA|^2> = {unwt_seg:+.4f} ({lhs_seg/unwt_seg:.2f}x violation!)")
    print(f"          P-weighted = {wt_seg:+.4f} <= 1/f_surv ceiling = {fsurv_seg:+.4f} (HOLDS)")

    # (b) Stationary Gaussian anti-correlation verification (30 runs, f_surv = 0.10):
    #     pure-amp A=1+a (E[|grad a|^2/I] decreasing => <1), Rician E=1+Es (E[|grad Es|^2/(2I)] decreasing => <1),
    #     and log-normal A=exp(chi) (E[|grad chi|^2] constant, strictly non-vanishing => equality = 1).
    rng_c3 = np.random.default_rng(456)
    psd_c3 = np.exp(-0.25 * (80.0e-6) ** 2 * K2r)
    ratios_amp_c3, ratios_ric_c3, ratios_ln_c3 = [], [], []
    n_c3 = 30
    for _ in range(n_c3):
        wa = rng_c3.standard_normal((Ng_r, Ng_r)) + 1j * rng_c3.standard_normal((Ng_r, Ng_r))
        aa = np.real(np.fft.ifft2(wa * np.sqrt(psd_c3)))
        aa *= 0.05 / np.std(aa)
        Aa = 1.0 + aa
        Ia = Aa**2
        Aaf = np.fft.fft2(Aa)
        ga2a = (np.real(np.fft.ifft2(1j * KXr * Aaf)) ** 2 + np.real(np.fft.ifft2(1j * KYr * Aaf)) ** 2) / Ia
        Pa = (Ia >= np.quantile(Ia, 0.90)).astype(float)
        ratios_amp_c3.append(float((np.mean(Pa * ga2a) / np.mean(Pa)) / np.mean(ga2a)))

        wr_f = (rng_c3.standard_normal((Ng_r, Ng_r)) + 1j * rng_c3.standard_normal((Ng_r, Ng_r))) / math.sqrt(2.0)
        Es_c3 = np.fft.ifft2(wr_f * np.sqrt(psd_c3))
        Es_c3 *= 0.10 / math.sqrt(float(np.mean(np.abs(Es_c3) ** 2)))
        Ar_c3 = np.abs(1.0 + Es_c3)
        Ir_c3 = Ar_c3**2
        Arf = np.fft.fft2(Ar_c3)
        ga2_c3 = (np.real(np.fft.ifft2(1j * KXr * Arf)) ** 2 + np.real(np.fft.ifft2(1j * KYr * Arf)) ** 2) / Ir_c3
        Pr_c3 = (Ir_c3 >= np.quantile(Ir_c3, 0.90)).astype(float)
        ratios_ric_c3.append(float((np.mean(Pr_c3 * ga2_c3) / np.mean(Pr_c3)) / np.mean(ga2_c3)))

        wln = rng_c3.standard_normal((Ng_r, Ng_r)) + 1j * rng_c3.standard_normal((Ng_r, Ng_r))
        chi_ln = np.real(np.fft.ifft2(wln * np.sqrt(psd_c3)))
        chi_ln *= 0.05 / np.std(chi_ln)
        chif = np.fft.fft2(chi_ln)
        ga2_ln = np.real(np.fft.ifft2(1j * KXr * chif)) ** 2 + np.real(np.fft.ifft2(1j * KYr * chif)) ** 2
        I_ln = np.exp(2.0 * chi_ln)
        P_ln = (I_ln >= np.quantile(I_ln, 0.90)).astype(float)
        ratios_ln_c3.append(float((np.mean(P_ln * ga2_ln) / np.mean(P_ln)) / np.mean(ga2_ln)))

    rat_amp_m, rat_amp_se = float(np.mean(ratios_amp_c3)), float(np.std(ratios_amp_c3, ddof=1) / math.sqrt(n_c3))
    rat_ric_m, rat_ric_se = float(np.mean(ratios_ric_c3)), float(np.std(ratios_ric_c3, ddof=1) / math.sqrt(n_c3))
    rat_ln_m, rat_ln_se = float(np.mean(ratios_ln_c3)), float(np.std(ratios_ln_c3, ddof=1) / math.sqrt(n_c3))
    assert rat_amp_m < 0.90 and rat_ric_m < 0.90 and abs(rat_ln_m - 1.0) < 3.0 * rat_ln_se
    print(f"      (b) Stationary Gaussian anti-correlation (30 runs, f_surv=0.10, Chebyshev):")
    print(f"          Pure-amp A=1+a (sig_a=5%):  weighted/unweighted <|grad ln A|^2> = {rat_amp_m:.4f} +/- {rat_amp_se:.4f} (< 1)")
    print(f"          Rician E=1+Es (sig_s=10%):  weighted/unweighted <|grad ln A|^2> = {rat_ric_m:.4f} +/- {rat_ric_se:.4f} (< 1)")
    print(f"          Log-normal A=e^chi (5%):    weighted/unweighted <|grad ln A|^2> = {rat_ln_m:.4f} +/- {rat_ln_se:.4f} (= 1, exact equality)")
    print(f"          Additive stray light on I_bg >= 0.85 I_0 core: max center-normalized factor = 1/0.85 = {1.0/0.85:.4f}x")

    # (c) Thermal trajectory-averaging non-attenuation check on pure-amplitude modulation (P=1)
    x_th = np.linspace(0.0, 2.0 * np.pi, 4096, endpoint=False)
    eps_th, q_th = 0.05, 10.0
    dk_static_th = 0.5 * (-eps_th * q_th**2 * np.cos(q_th * x_th)) / (1.0 + eps_th * np.cos(q_th * x_th))
    t_th = np.linspace(0.0, 1.0, 200, endpoint=False)
    d_th_shift = 20.0 * (2.0 * np.pi / q_th)
    dk_bar_th = np.mean(
        [0.5 * (-eps_th * q_th**2 * np.cos(q_th * (x_th + d_th_shift * t))) / (1.0 + eps_th * np.cos(q_th * (x_th + d_th_shift * t))) for t in t_th],
        axis=0,
    )
    th_ratio = float(np.mean(dk_bar_th) / np.mean(dk_static_th))
    assert abs(th_ratio - 1.0) < 1e-12
    print(f"      (c) Thermal trajectory average of pure-amp <dk>_(P=1) over 20 periods: ratio = {th_ratio:.6f} (UNATTENUATED; T_Bloch invalid for static quadratic term)")

    # (d) Paraxial z-propagation collapse of pure-amplitude screen on a RESOLVED 256x256 grid
    #     (L=1.28 mm, dx=5 um = l/4 for l=20 um => PSD(k_Nyq)=7.2e-18; z_l(5um)=0.184mm, z_l(20um)=2.95mm).
    #     Exact analytic weak-screen law: E[dk_rel(z)] / E[dk_rel(0)] = (1 - 16(z/z_l)^2) / (1 + 16(z/z_l)^2)^2.
    z_l_5um = k_Cs * (5.0e-6) ** 2
    l_pzc = 20.0e-6
    z_l_20um = k_Cs * l_pzc**2
    Ng_pzc = 256
    L_pzc = 1.28e-3
    dx_pzc = L_pzc / Ng_pzc
    kx_pzc = 2.0 * np.pi * np.fft.fftfreq(Ng_pzc, d=dx_pzc)
    KXp, KYp = np.meshgrid(kx_pzc, kx_pzc, indexing="ij")
    K2p = KXp**2 + KYp**2
    psd_pzc = np.exp(-0.25 * l_pzc**2 * K2p)
    rng_pzc = np.random.default_rng(456)
    w_pzc = rng_pzc.standard_normal((Ng_pzc, Ng_pzc)) + 1j * rng_pzc.standard_normal((Ng_pzc, Ng_pzc))
    a_pzc = np.real(np.fft.ifft2(w_pzc * np.sqrt(psd_pzc)))
    a_pzc *= 0.01 / np.std(a_pzc)
    Epzc_f0 = np.fft.fft2(1.0 + a_pzc)
    dk0_ana_pzc = (0.5 / k_Cs**2) * (4.0 * 0.01**2 / l_pzc**2) * 1e9
    pzc_vals = {}
    pzc_strs = []
    for zm in [0.0, 0.25, 0.5, 2.0, 5.0, 10.0]:
        Ez_p = np.fft.ifft2(Epzc_f0 * np.exp(-1j * K2p * (zm * z_l_20um) / (2.0 * k_Cs)))
        Az_p = np.abs(Ez_p)
        Iz_p = Az_p**2
        Af_p = np.fft.fft2(Az_p)
        ga2_p = (np.real(np.fft.ifft2(1j * KXp * Af_p)) ** 2 + np.real(np.fft.ifft2(1j * KYp * Af_p)) ** 2) / Iz_p
        Ef_p = np.fft.fft2(Ez_p)
        gp2_p = (np.imag(np.conj(Ez_p) * np.fft.ifft2(1j * KXp * Ef_p)) / Iz_p) ** 2 + (np.imag(np.conj(Ez_p) * np.fft.ifft2(1j * KYp * Ef_p)) / Iz_p) ** 2
        dk_p1 = 0.5 / k_Cs**2 * float(np.mean(ga2_p - gp2_p)) * 1e9
        dk_ana = dk0_ana_pzc * (1.0 - 16.0 * zm**2) / ((1.0 + 16.0 * zm**2) ** 2)
        pzc_vals[zm] = dk_p1
        pzc_strs.append(f"z/z_l={zm:4.2f}:{dk_p1:+6.3f}({dk_ana:+6.3f})")
    assert abs(pzc_vals[0.0] - dk0_ana_pzc) < 0.05 * dk0_ana_pzc and abs(pzc_vals[2.0]) < 0.05 * pzc_vals[0.0]
    print(f"      (d) Paraxial z-collapse (256x256 dx=5um, z_l(5um)={z_l_5um*1e3:.3f}mm, l=20um z_l={z_l_20um*1e3:.2f}mm, sig_a=1%, P=1; sim(analytic) ppb):")
    print("          " + " | ".join(pzc_strs))

    # (e) Boxcar null check: sinc^2(q_x L / 2) = 0 at q_x = 2*pi/L (L = 31.25 um)
    L_box_um = 31.25
    q_null = 2.0 * math.pi / L_box_um
    sinc_null = float(np.sinc((q_null * L_box_um / 2.0) / math.pi) ** 2)
    assert sinc_null < 1e-30
    print(f"      (e) 5x5 CCD boxcar null at lambda_s = L = {L_box_um:.2f} um (q_x=2pi/L): |H_box|^2 = {sinc_null:.2e} (precludes spectrum-free bound)")

    # -------------------------------------------------------------------------
    # 3B. Morel (2020) Speckle Re-Analysis (NOT independent confirmation)
    # -------------------------------------------------------------------------
    def inv_mills(eta):
        if eta >= 1.0:
            return 0.0
        xc = math.sqrt(2.0) * float(erfinv(1.0 - 2.0 * eta))
        return math.exp(-0.5 * xc**2) / (math.sqrt(2.0 * math.pi) * eta)

    shift_alpha_50pct = -0.50  # ppb in alpha (-1.0 ppb in h/m from Morel Ext. Data Fig. 4b)
    print("\n3B. Morel (2020) Speckle Sensitivity & Internal Scaling Re-Analysis (NOT independent confirmation):")
    print("    (i) Uniform-beam Bade-Stein differential calibration (da(0.5) - da(1.0) = -0.50 ppb in alpha):")
    morel_bs_diff = {}
    for eta_max in [0.50, 0.70, 0.80, 0.90, 0.95, 1.00]:
        lam_10 = inv_mills(eta_max)
        lam_50 = inv_mills(0.60 * eta_max)
        row = []
        for r09 in [0.95, 0.96, 0.97, 0.98]:
            da = shift_alpha_50pct * inv_mills(r09 * eta_max) / (lam_50 - lam_10)
            morel_bs_diff[(eta_max, r09)] = da
            row.append(f"r09={r09:.2f}:{da:+.4f}")
        print(f"        eta_max={eta_max:.2f} (eta50={0.60*eta_max:.2f}): " + " | ".join(row))

    assert abs(morel_bs_diff[(1.00, 0.95)] - (-0.0843)) < 1e-3
    assert abs(morel_bs_diff[(1.00, 0.98)] - (-0.0384)) < 1e-3
    assert abs(morel_bs_diff[(0.50, 0.95)]) > 1.10

    print("    (ii) Radial-beam normalization-invariant model fitted to Ext. Data Fig. 4b (N_rel(0.5)=0.60, N_rel(0.9)=r09):")
    morel_radial = {}
    for r09 in [0.95, 0.96, 0.97, 0.975, 0.98]:
        def eqs_rad(p):
            uc, beta = p
            if uc <= 1e-4 or uc >= 0.499 or beta <= 0.05:
                return [1e3, 1e3]
            D1 = 1.0 - uc**beta
            return [(1.0 - (uc / 0.5) ** beta) / D1 - 0.60, (1.0 - (uc / 0.9) ** beta) / D1 - r09]

        uc_s, beta_s = fsolve(eqs_rad, [0.32, 2.0])
        D1_s = 1.0 - uc_s**beta_s
        N07 = (1.0 - (uc_s / 0.7) ** beta_s) / D1_s
        N08 = (1.0 - (uc_s / 0.8) ** beta_s) / D1_s
        S10 = beta_s * (uc_s**beta_s) / (1.0 - uc_s**beta_s)
        S09 = beta_s * ((uc_s / 0.9) ** beta_s) / (1.0 - (uc_s / 0.9) ** beta_s)
        S05 = beta_s * ((uc_s / 0.5) ** beta_s) / (1.0 - (uc_s / 0.5) ** beta_s)
        # Multiplicative speckle (delta I / I_bg independent of r, lam): da(lam) ~ S(lam)
        da_mult_diff = shift_alpha_50pct * S09 / (S05 - S10)
        # Additive coherent stray-light field E = sqrt(lam)*(E_bg0 + E_s0) (same laser, as in Parker Supp. p. 7):
        # at critical ring u = uc/lam, |grad ln A_sp|^2 ~ 1/u = lam/uc => da(lam) ~ lam * S(lam)
        da_add_diff = shift_alpha_50pct * (0.9 * S09) / (0.5 * S05 - 1.0 * S10)
        morel_radial[r09] = (uc_s, beta_s, D1_s, S09, S05, da_mult_diff, da_add_diff)
        print(f"        r09={r09:.3f}: uc={uc_s:.3f}, beta={beta_s:.2f}, eta_max={D1_s:.3f} (N07={N07:.3f}, N08={N08:.3f}) "
              f"| mult={da_mult_diff:+.4f} ppb, add_field={da_add_diff:+.4f} ppb")

    wr_Rb = 2.0 * math.pi * 3771.074
    s12_mr = wr_Rb * 12.0e-6
    s24_mr = wr_Rb * 24.0e-6
    U_scan = np.linspace(12.0, 26.0, 29)
    pA_scan = [ws_floquet_solve(u, s12_mr, 500, M_trunc=16, n_steps=80)[1] for u in U_scan]
    pC_scan = [ws_floquet_solve(u, s12_mr, 250, M_trunc=16, n_steps=80)[1] for u in U_scan]
    pD_scan = [ws_floquet_solve(u, s24_mr, 250, M_trunc=16, n_steps=80)[1] for u in U_scan]
    Uc_A = float(np.interp(0.5, pA_scan, U_scan))
    Uc_C = float(np.interp(0.5, pC_scan, U_scan))
    Uc_D = float(np.interp(0.5, pD_scan, U_scan))
    uc_ratio_DA = Uc_D / Uc_A
    print(f"    (iii) Morel Config A vs. D Floquet 50% LZ thresholds: U_c(A)={Uc_A:.2f} Er, U_c(C)={Uc_C:.2f} Er, "
          f"U_c(D)={Uc_D:.2f} Er (ratio D/A = {uc_ratio_DA:.3f}):")
    config_AD_supp = {}
    config_AD_supp_add = {}
    for r09 in [0.95, 0.96, 0.97, 0.975, 0.98]:
        uc_s, beta_s, _, _, _, _, _ = morel_radial[r09]
        uc_D = uc_s * uc_ratio_DA
        S_A = beta_s * ((uc_s / 0.9) ** beta_s) / (1.0 - (uc_s / 0.9) ** beta_s)
        S_D = beta_s * ((uc_D / 0.9) ** beta_s) / (1.0 - (uc_D / 0.9) ** beta_s)
        supp_mult = 1.0 - S_D / S_A
        # Additive-field ratio scales as (S_D / uc_D) / (S_A / uc_s) = (S_D / S_A) / uc_ratio_DA
        supp_add = 1.0 - (S_D / S_A) / uc_ratio_DA
        config_AD_supp[r09] = supp_mult
        config_AD_supp_add[r09] = supp_add
        print(f"        r09={r09:.3f}: mult red.={supp_mult*100:4.1f}% ({supp_mult*1.1655:.2f} ppb) | "
              f"add_field red.={supp_add*100:4.1f}% ({supp_add*1.1655:.2f} ppb)")
    assert 0.30 < config_AD_supp[0.95] < 0.36 and 0.65 < config_AD_supp[0.98] < 0.75
    assert 0.18 < config_AD_supp_add[0.96] < 0.24 and 0.54 < config_AD_supp_add[0.98] < 0.60

    # -------------------------------------------------------------------------
    # 3C. Parker (2018) Fig. S4 apodized beam fit, Sec. 3 survival denominator,
    #     2D 5x5 CCD boxcar vs. thermal-trajectory transfer functions,
    #     and Condition 3 single-scale Gaussian CCD ceilings (NOT distribution-free!)
    # -------------------------------------------------------------------------
    r_s4 = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]) * 1e-3
    I_s4 = np.array([100.0, 98.5, 93.0, 76.0, 50.0, 26.0, 11.0, 4.0]) / 100.0

    def super_gauss(r, w, p):
        return np.exp(-2.0 * (np.abs(r) / w) ** p)

    def apod_hg(r, w, c2, c4):
        u = (r / w) ** 2
        return np.exp(-2.0 * u) * (1.0 + c2 * u + c4 * u**2)

    popt_sg, _ = curve_fit(super_gauss, r_s4, I_s4, p0=[3.0e-3, 3.0])
    popt_hg, _ = curve_fit(apod_hg, r_s4, I_s4, p0=[2.1e-3, 1.9, 0.4])
    max_res_hg = float(np.max(np.abs(I_s4 - apod_hg(r_s4, *popt_hg))))
    assert max_res_hg < 0.01

    w0_eff = math.sqrt(35.0 * lam_Cs / math.pi)
    rI2_pk = -2.44e-9 * 1e12
    uc_pk = 0.85

    def parker_p22_check(sig_c_m):
        beta = w0_eff**2 / (4.0 * sig_c_m**2)
        D_surv = 1.0 - uc_pk**beta
        dk_printed = (rI2_pk * w0_eff**2) / (16.0 * k_Cs**2 * sig_c_m**2) * uc_pk ** (beta - 1.0)
        dk_exact_add = dk_printed / D_surv
        dk_exact_mult = dk_exact_add * uc_pk
        return D_surv, dk_printed * 1e9, dk_exact_add * 1e9, dk_exact_mult * 1e9

    D_06, pk_pr_06, pk_add_06, pk_mul_06 = parker_p22_check(0.6e-3)
    D_22, pk_pr_22, pk_add_22, pk_mul_22 = parker_p22_check(2.2e-3)

    # Also compute survival fractions on Fig. S4 apodized beam (I_apod >= 0.85)
    # and additive stray-light envelope factor <P/u>/<P> using smooth Floquet P_125(13 Er * u)
    rs_fine = np.linspace(0.0, 5.0e-3, 10001)
    I_apod_fine = apod_hg(rs_fine, *popt_hg)
    r_c_apod = float(rs_fine[int(np.argmin(np.abs(I_apod_fine - uc_pk)))])
    D_apod_06 = 1.0 - math.exp(-0.5 * (r_c_apod / 0.6e-3) ** 2)
    D_apod_22 = 1.0 - math.exp(-0.5 * (r_c_apod / 2.2e-3) ** 2)

    U_fl_grid = np.array([5.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0])
    P_fl_grid = np.array([ws_floquet_solve(u, s_osc_pk, 125, M_trunc=16, n_steps=80)[1] for u in U_fl_grid])
    u_g_fine = np.exp(-2.0 * (rs_fine / w0_eff) ** 2)
    P_fl_g = np.interp(13.0 * u_g_fine, U_fl_grid, P_fl_grid, left=0.0)
    P_fl_a = np.interp(13.0 * I_apod_fine, U_fl_grid, P_fl_grid, left=0.0)
    rw_22_f = rs_fine * np.exp(-0.5 * (rs_fine / 2.2e-3) ** 2)
    add_env_fl_g22 = float(np.trapezoid(rw_22_f * P_fl_g / np.maximum(u_g_fine, 1e-6), rs_fine) / np.trapezoid(rw_22_f * P_fl_g, rs_fine))
    add_env_fl_a22 = float(np.trapezoid(rw_22_f * P_fl_a / np.maximum(I_apod_fine, 1e-6), rs_fine) / np.trapezoid(rw_22_f * P_fl_a, rs_fine))
    assert add_env_fl_g22 < 1.0 / 0.85 and add_env_fl_a22 < 1.0 / 0.85

    print("\n3C. Parker (2018) Fig. S4 fit, Sec. 3 survival denominator, transfer functions, & Condition 3 single-scale bounds:")
    print(f"    Fig. S4 Super-Gaussian fit: w = {popt_sg[0]*1e3:.3f} mm, p = {popt_sg[1]:.3f}")
    print(f"    Fig. S4 Apodized HG fit:    w = {popt_hg[0]*1e3:.3f} mm, c2 = {popt_hg[1]:.3f}, c4 = {popt_hg[2]:.3f} "
          f"(max |res| = {max_res_hg*100:.2f}%)")
    print(f"    Parker Supp. p. 7 formula (w0={w0_eff*1e3:.3f} mm, Ic/I0=0.85, rI2=-2.44e-9 um^-2):")
    print(f"      sig_c=0.6mm: D={D_06:.3f} (1/D={1/D_06:.2f}x) | printed={pk_pr_06:+.4f} ppb | "
          f"with D (add)={pk_add_06:+.4f} ppb | with D (mult)={pk_mul_06:+.4f} ppb")
    print(f"      sig_c=2.2mm: D={D_22:.3f} (1/D={1/D_22:.2f}x) | printed={pk_pr_22:+.4f} ppb | "
          f"with D (add)={pk_add_22:+.4f} ppb | with D (mult)={pk_mul_22:+.4f} ppb")
    print(f"    Fig. S4 apodized survival (I>=0.85 <=> r<={r_c_apod*1e3:.3f} mm): "
          f"D_apod(0.6mm)={D_apod_06:.4f} (1/D={1/D_apod_06:.2f}x), D_apod(2.2mm)={D_apod_22:.4f} (1/D={1/D_apod_22:.2f}x)")
    print(f"    Smooth Floquet P_125(13Er*u) additive-envelope <1/u> (sig_c=2.2mm): "
          f"Gaussian={add_env_fl_g22:.4f}x, Apodized={add_env_fl_a22:.4f}x (both < 1/0.85 = {1.0/0.85:.4f}x)")

    def boxcar_rI2_atten(l_um, L_um=31.25):
        ratio = L_um / l_um
        I0, _ = quad(lambda x: math.exp(-x * x) * (np.sinc(x * ratio / math.pi) ** 2), 0.0, 12.0, limit=200)
        I2, _ = quad(lambda x: (x * x) * math.exp(-x * x) * (np.sinc(x * ratio / math.pi) ** 2), 0.0, 12.0, limit=200)
        return (I0 * I2) / (0.125 * math.pi)

    def thermal_rI2_atten(l_um, d_th_um):
        ratio = d_th_um / l_um

        def F_th(u):
            if u < 1e-5:
                return 1.0 - (u * u) / 12.0 + (u**4) / 120.0
            return (math.sqrt(2.0 * math.pi) / u) * erf(u / math.sqrt(2.0)) - (2.0 / (u * u)) * (1.0 - math.exp(-0.5 * u * u))

        num, _ = quad(lambda x: (x**3) * math.exp(-x * x) * F_th(2.0 * x * ratio), 0.0, 10.0, limit=200)
        return num / 0.5

    kB = 1.380649e-23
    m_Cs_kg = 132.9054519585 * 1.66053906892e-27
    v_th_Cs = math.sqrt(kB * 0.4e-6 / m_Cs_kg)
    d_bloch_um = v_th_Cs * 8.0e-3 * 1e6
    d_bragg_um = v_th_Cs * 109.0e-6 * 1e6
    f_B = 125.0 / (2.0 * 130.0)
    f_4 = 0.5000

    print(f"    Thermal speed v_th(Cs, 0.4 uK) = {v_th_Cs*1e3:.3f} mm/s "
          f"-> d_Bloch(8ms) = {d_bloch_um:.2f} um, d_Bragg(109us) = {d_bragg_um:.3f} um")
    print("    Single-scale Gaussian CCD Condition 3 static-plane ceilings (NOT distribution-free; no spurious T_Bloch):")
    print(f"    {'l (um)':>6s} | {'T_box':>8s} | {'T_Bloch':>8s} | {'T_Bragg':>8s} | "
          f"{'3a:stat(ppb)':>12s} | {'3b:/D06':>9s} | {'3b:/Da22':>9s} | {'3b:/D22':>9s}")
    tf_table = {}
    c3_static = {}
    c3_r1_with_T = {}
    for l_um in [5.0, 10.0, 15.0, 20.0, 30.0, 50.0]:
        tb = boxcar_rI2_atten(l_um, 31.25)
        tbl = thermal_rI2_atten(l_um, d_bloch_um)
        tbr = thermal_rI2_atten(l_um, d_bragg_um)
        tf_table[l_um] = (tb, tbl, tbr)
        rI2_true_mag = (2.44e-9 * 1e12) / tb
        # Condition 3a (static plane, stationary Gaussian gradients => weighted <= unweighted, NO T_Bloch):
        c3a = f_B * (rI2_true_mag / (8.0 * k_Cs**2)) * 1e9
        c3b_06 = c3a / D_06
        c3b_a22 = c3a / D_apod_22
        c3b_22 = c3a / D_22
        c3_static[l_um] = (c3a, c3b_06, c3b_a22, c3b_22)
        c3_r1_with_T[l_um] = (c3a * tbl, (c3a * tbl) / D_06, (c3a * tbl) / D_apod_22, (c3a * tbl) / D_22)
        print(f"    {l_um:6.1f} | {tb:8.5f} | {tbl:8.5f} | {tbr:8.5f} | "
              f"{c3a:+12.4f} | {c3b_06:+9.4f} | {c3b_a22:+9.4f} | {c3b_22:+9.4f}")

    # Direct comparison note for superseded Round-1 T_Bloch-multiplied 5 um numbers (confirming reviewer's 0.08 & 0.7 ppb)
    r1_5 = c3_r1_with_T[5.0]
    print(f"    [Round-1 T_Bloch-weighted 5 um comparison (now superseded; T_Bloch invalid for static quadratic mean): "
          f"unwt={r1_5[0]:+.4f}, /D06={r1_5[1]:+.4f}, /Da22={r1_5[2]:+.4f}, /D22={r1_5[3]:+.4f} ppb]")
    assert abs(r1_5[1] - 0.0814) < 0.002 and abs(r1_5[3] - 0.6985) < 0.005
    assert c3_static[15.0][0] < 0.020 and c3_static[15.0][3] < 0.26
    assert abs(c3_static[5.0][0] - 0.4086) < 0.005 and abs(c3_static[5.0][3] - 5.3324) < 0.02

    # -------------------------------------------------------------------------
    # 3D. 30-state multi-port n=5 Bragg TDSE (Parker et al. 2016, arXiv:1609.06344,
    #     Eq. (3), benchmarked against Fig. 4 & Table I: Omega_0 = 7.81 w_r at tau=14.5 us)
    # -------------------------------------------------------------------------
    f_r_Cs = 2066.3266
    wr_Cs_rad = 2.0 * math.pi * f_r_Cs
    n_br = 5
    m_vals = np.arange(-12, 18, dtype=float)
    Nm = len(m_vals)
    idx_0 = int(np.where(m_vals == 0)[0][0])
    idx_1 = int(np.where(m_vals == 1)[0][0])
    idx_n = int(np.where(m_vals == n_br)[0][0])
    E_diag = 4.0 * m_vals * (m_vals - n_br)
    T_mat = np.diag(np.ones(Nm - 1), 1) + np.diag(np.ones(Nm - 1), -1)
    T_evals, T_evecs = np.linalg.eigh(T_mat)
    T_evecs_T = T_evecs.T

    def solve_bragg_tdse(Om_wr, tau_us, s_max_mult=3.0, n_steps=320):
        s_tau = wr_Cs_rad * (tau_us * 1e-6)
        s_max = s_max_mult * s_tau
        ds = 2.0 * s_max / n_steps
        s_mids = -s_max + (np.arange(n_steps) + 0.5) * ds
        U_kin_half = np.exp(-1j * E_diag * (ds / 2.0))
        V_amps = 2.0 * Om_wr * np.exp(-0.5 * (s_mids / s_tau) ** 2)
        psi = np.zeros(Nm, dtype=complex)
        psi[idx_0] = 1.0
        for V in V_amps:
            psi *= U_kin_half
            psi = T_evecs @ (np.exp(-1j * V * T_evals * ds) * (T_evecs_T @ psi))
            psi *= U_kin_half
        return psi[idx_0], psi[idx_n], psi[idx_1]

    def find_om_pi2(tau_us):
        return brentq(
            lambda om: abs(solve_bragg_tdse(om, tau_us)[1]) ** 2 - abs(solve_bragg_tdse(om, tau_us)[0]) ** 2,
            6.5, 9.0, xtol=1e-5,
        )

    om_pi2_14p5 = find_om_pi2(14.5)
    tau_zero = 17.0
    om_pi2_zero = find_om_pi2(tau_zero)
    _, _, p1_z = solve_bragg_tdse(om_pi2_zero, tau_zero)
    p1_sq_zero = abs(p1_z) ** 2

    tau_magic = 109.0 / 6.0
    om_pi2_magic = find_om_pi2(tau_magic)
    _, _, p1_m = solve_bragg_tdse(om_pi2_magic, tau_magic)
    p1_sq_magic = abs(p1_m) ** 2

    assert abs(om_pi2_14p5 - 7.806) < 0.02
    assert p1_sq_zero < 1e-4

    u_tab = np.linspace(0.0, 1.30, 66)
    W_tab = np.zeros_like(u_tab)
    for k_i, u_val in enumerate(u_tab):
        if u_val > 0.0:
            t_a, r_a, _ = solve_bragg_tdse(u_val * om_pi2_magic, tau_magic)
            W_tab[k_i] = 2.0 * abs(t_a) * abs(r_a)
    dW_du_tab = np.gradient(W_tab, u_tab)
    dlnW_dlnu_tab = u_tab * dW_du_tab / np.maximum(W_tab, 1e-12)

    slope_100 = float(np.interp(1.00, u_tab, dlnW_dlnu_tab))
    slope_102 = float(np.interp(1.02, u_tab, dlnW_dlnu_tab))
    slope_105 = float(np.interp(1.05, u_tab, dlnW_dlnu_tab))
    slope_raman_102 = (0.5 * math.pi * 1.02) / math.tan(0.5 * math.pi * 1.02)
    ratio_bragg_raman = slope_102 / slope_raman_102

    print("\n3D. 30-state multi-port n=5 Bragg TDSE (Parker 2016 Eq. (3); Pulse-4 extra-recoil channel):")
    print(f"    Benchmark (Parker 2016 Fig. 4 & Table I, tau=14.5us): Omega_(pi/2) = {om_pi2_14p5:.3f} w_r (published: 7.81 w_r)")
    print(f"    Parasitic n_p=1 zero (tau=17.0us, 6tau=102us): Omega_(pi/2) = {om_pi2_zero:.3f} w_r, |p_1|^2 = {p1_sq_zero:.2e}")
    print(f"    Nominal 109us width  (tau=18.2us, 6tau=109us): Omega_(pi/2) = {om_pi2_magic:.3f} w_r, |p_1|^2 = {p1_sq_magic:.2e}")
    print(f"    d(ln W4)/d(ln I) at I/I_(pi/2) = 1.00, 1.02, 1.05: {slope_100:+.3f}, {slope_102:+.3f}, {slope_105:+.3f}")
    print(f"    Compare Morel n=1 Raman at 1.02 I_(pi/2):          {slope_raman_102:+.4f} ({ratio_bragg_raman:.1f}x weaker)")

    rs = np.linspace(0.0, 5.0e-3, 4001)
    I_bg = apod_hg(rs, *popt_hg)
    sc_22 = 2.2e-3
    rw_22 = rs * np.exp(-0.5 * (rs / sc_22) ** 2)
    idx_edge = int(np.argmin(np.abs(I_bg - 0.85)))
    r_edge = rs[idx_edge]
    dI_dr_edge = abs(float(np.gradient(I_bg, rs)[idx_edge]))
    num_SB = 0.85 * r_edge * math.exp(-0.5 * (r_edge / sc_22) ** 2) / dI_dr_edge
    den_SB = float(np.trapezoid(rw_22[rs <= r_edge], rs[rs <= r_edge]))
    S_Bloch_apod22 = num_SB / den_SB

    S4_table = {}
    print(f"    Apodized Fig. S4 Bloch sensitivity (sig_c=2.2mm, Ic/I0=0.85): S_Bloch = {S_Bloch_apod22:+.3f}")
    print("    Pulse-4 Bragg sensitivity S4 (under stationary circularly symmetric speckle, S4 < 0 => da/a > 0):")
    for sc_mm in [0.6, 2.2]:
        sc = sc_mm * 1e-3
        rw = rs * np.exp(-0.5 * (rs / sc) ** 2)
        vals = []
        for I0_rat in [1.00, 1.02, 1.04, 1.08, 1.10]:
            u_r = I0_rat * I_bg
            W_r = np.interp(u_r, u_tab, W_tab)
            dW_r = np.interp(u_r, u_tab, dW_du_tab)
            pre = rw * (I_bg >= 0.85) * (W_r**3)
            S4 = float(np.trapezoid(pre * u_r * dW_r, rs) / np.trapezoid(pre * W_r, rs))
            S4_table[(sc_mm, I0_rat)] = S4
            vals.append(f"{I0_rat:.2f}:{S4:+.3f}")
        print(f"      sig_c={sc_mm:.1f}mm (Bloch+W^3): " + " | ".join(vals))

    print(f"    CCD-constrained Pulse-4 Bragg vs. Bloch shifts (I0/I_(pi/2)=1.10, sig_c=2.2mm, S4={S4_table[(2.2,1.10)]:+.3f}):")
    print(f"    {'l (um)':>7s} | {'sig_I_max':>10s} | {'da_Bragg4 (ppb)':>15s} | {'da_Bloch (ppb)':>14s} | {'da_net (ppb)':>12s}")
    bragg_bounds = {}
    for l_um in [5.0, 10.0, 15.0, 20.0, 30.0]:
        tb, tbl, tbr = tf_table[l_um]
        rI2_true_mag = (2.44e-9 * 1e12) / tb
        sig_I_max = math.sqrt(rI2_true_mag * (l_um * 1e-6) ** 2 / 4.0)
        base_ppb = (rI2_true_mag / (4.0 * k_Cs**2)) * 1e9
        da_bragg4 = f_4 * base_ppb * tbr * (-S4_table[(2.2, 1.10)])
        da_bloch = -f_B * base_ppb * tbl * S_Bloch_apod22
        da_net = da_bragg4 + da_bloch
        bragg_bounds[l_um] = (sig_I_max, da_bragg4, da_bloch, da_net)
        print(f"    {l_um:7.1f} | {sig_I_max*100:9.3f}% | {da_bragg4:+15.4f} | {da_bloch:+14.4f} | {da_net:+12.4f}")

    assert bragg_bounds[15.0][1] < 0.05
    assert bragg_bounds[5.0][1] > 0.80

    return {
        "err_ibp_max": max(err_p1, err_pI, err_bloch, err_bragg),
        "ce_p005": ce_vals[0.05][0],
        "ce_p050": ce_vals[0.50][0],
        "U0_crit_pk": U0_crit_pk,
        "P_crit_pk": P_crit_pk,
        "seg_violation_ratio": lhs_seg / unwt_seg,
        "rat_amp_c3": rat_amp_m,
        "rat_ric_c3": rat_ric_m,
        "c3a_15um": c3_static[15.0][0],
        "c3a_5um": c3_static[5.0][0],
        "c3b_D06_5um": c3_static[5.0][1],
        "c3b_Da22_5um": c3_static[5.0][2],
        "c3b_D22_5um": c3_static[5.0][3],
        "c3b_D22_15um": c3_static[15.0][3],
        "r1_D06_5um": r1_5[1],
        "r1_D22_5um": r1_5[3],
        "morel_bs_100_95": morel_bs_diff[(1.00, 0.95)],
        "morel_bs_100_98": morel_bs_diff[(1.00, 0.98)],
        "morel_bs_050_95": morel_bs_diff[(0.50, 0.95)],
        "morel_rad_95_mult": morel_radial[0.95][5],
        "morel_rad_96_mult": morel_radial[0.96][5],
        "morel_rad_98_mult": morel_radial[0.98][5],
        "morel_rad_96_add": morel_radial[0.96][6],
        "morel_rad_98_add": morel_radial[0.98][6],
        "Uc_A_mr": Uc_A,
        "Uc_D_mr": Uc_D,
        "config_AD_supp_95": config_AD_supp[0.95],
        "config_AD_supp_98": config_AD_supp[0.98],
        "config_AD_supp_add_96": config_AD_supp_add[0.96],
        "config_AD_supp_add_98": config_AD_supp_add[0.98],
        "om_pi2_14p5": om_pi2_14p5,
        "om_pi2_magic": om_pi2_magic,
        "ratio_bragg_raman": ratio_bragg_raman,
        "S4_22_110": S4_table[(2.2, 1.10)],
        "da_bragg4_15um": bragg_bounds[15.0][1],
        "da_bragg4_5um": bragg_bounds[5.0][1],
        "da_net_5um": bragg_bounds[5.0][3],
    }


# =============================================================================
# MODULE 4: OPEN-BOUNDARY WANNIER-STARK FLOQUET MULTI-BAND BLOCH TDSE AUDIT
# =============================================================================
def run_module_4() -> dict:
    print("\n" + "=" * 78)
    print("MODULE 4: WANNIER-STARK FLOQUET MULTI-BAND BLOCH TDSE AUDIT")
    print("=" * 78)

    # 4A. Parker (2018) Cs: N=125, tau_B = 8 ms -> tau_osc = 64 us
    wr_Cs = 2.0 * math.pi * 2066.3266
    s_osc_pk = wr_Cs * (8.0e-3 / 125.0)
    print(f"4A. Parker (2018) Cs Wannier-Stark Floquet TDSE (N=125, tau_B=8ms, s_osc={s_osc_pk:.4f}):")
    print(f"    {'U0 (Er)':>8s} | {'P_1':>10s} | {'P_125':>8s} | {'E0_avg (Er)':>11s} | {'phi_WS(125)':>12s} | {'dphi/d(lnU0)':>13s}")
    pk_ws = {}
    for U0 in [8.0, 10.0, 12.0]:
        P1, PN, phiN, phiaN, E0a = ws_floquet_solve(U0, s_osc_pk, 125)
        _, _, phi_p, _, _ = ws_floquet_solve(U0 * 1.01, s_osc_pk, 125)
        _, _, phi_m, _, _ = ws_floquet_solve(U0 * 0.99, s_osc_pk, 125)
        dphi_dlnU = (phi_p - phi_m) / math.log(1.01 / 0.99)
        pk_ws[U0] = (P1, PN, phiN, dphi_dlnU, E0a)
        print(f"    {U0:8.2f} | {P1:10.7f} | {PN:8.4f} | {E0a:11.4f} | {phiN:12.3f} | {dphi_dlnU:+13.2f} rad")

    vr_Cs_f = 3.5225e-3
    z_R_pk = 35.0
    dlnI_dz_pk = 2.0 * 0.30 / (z_R_pk**2)
    eps_imb_pk = 0.10
    phi0_per_T_pk = 16.0 * 5.0 * 130.0 * wr_Cs
    dphi_adiab_10 = -0.5 * math.sqrt(10.0) * 125.0 * s_osc_pk
    da_bloch_ls_pk_unbal = 0.5 * (abs(pk_ws[10.0][3]) * dlnI_dz_pk * (2.0 * 5.0 * vr_Cs_f)) / phi0_per_T_pk * 1e9
    da_bloch_ls_pk_ppb = eps_imb_pk * da_bloch_ls_pk_unbal
    da_bloch_curv_pk_ppb = 0.5 * (abs(pk_ws[10.0][3]) * (2.0 / z_R_pk**2) * (2.0 * 5.0 * vr_Cs_f * 0.005) * (2.0 * 5.0 * vr_Cs_f)) / phi0_per_T_pk * 1e9
    print(f"    Adiabatic estimate at U0=10Er: {dphi_adiab_10:+.2f} rad vs. Floquet: {pk_ws[10.0][3]:+.2f} rad "
          f"({(abs(pk_ws[10.0][3])/abs(dphi_adiab_10)-1)*100:+.1f}% non-adiabatic)")
    print(f"    Vertical-gradient Bloch light shift (z_R=35m, z=0.3m, |dlnI/dz|={dlnI_dz_pk:.2e}/m):")
    print(f"      single-IF: {da_bloch_ls_pk_unbal:.5f} ppb | conjugate 10%-imbalance bound: {da_bloch_ls_pk_ppb:.5f} ppb | "
          f"curvature term: {da_bloch_curv_pk_ppb:.2e} ppb (<0.003 ppb)")

    # 4B. Morel (2020) Rb: N=500, tau_B = 6 ms -> tau_osc = 12 us
    wr_Rb = 2.0 * math.pi * 3771.074
    s_osc_mr = wr_Rb * (6.0e-3 / 500.0)
    print(f"\n4B. Morel (2020) Rb Wannier-Stark Floquet TDSE (N=500, tau_B=6ms, s_osc={s_osc_mr:.4f}):")
    print(f"    {'U0 (Er)':>8s} | {'P_1':>10s} | {'P_500':>8s} | {'E0_avg-sqrt(U0)':>15s} | {'phi_WS(500)':>12s} | {'dphi/d(lnU0)':>13s}")
    mr_ws = {}
    for U0 in [22.0, 30.0, 44.0]:
        P1, PN, phiN, phiaN, E0a = ws_floquet_solve(U0, s_osc_mr, 500)
        _, _, phi_p, _, _ = ws_floquet_solve(U0 * 1.01, s_osc_mr, 500)
        _, _, phi_m, _, _ = ws_floquet_solve(U0 * 0.99, s_osc_mr, 500)
        dphi_dlnU = (phi_p - phi_m) / math.log(1.01 / 0.99)
        mr_ws[U0] = (P1, PN, phiN, dphi_dlnU, E0a, E0a - math.sqrt(U0))
        print(f"    {U0:8.2f} | {P1:10.7f} | {PN:8.4f} | {E0a - math.sqrt(U0):+15.4f} | {phiN:12.3f} | {dphi_dlnU:+13.2f} rad")

    dphi_tb_morel = -0.5 * math.sqrt(44.0) * 500.0 * s_osc_mr
    vr_Rb_f = 5.8845e-3
    z_R_mr = math.pi * (4.9e-3) ** 2 / 780.2412e-9
    dlnI_dz_mr = 2.0 * 0.30 / (z_R_mr**2)
    dphi_diff_mr = abs(mr_ws[44.0][3] - dphi_tb_morel) * dlnI_dz_mr * (2.0 * vr_Rb_f * 0.020)
    phi_recoil_mr = 4.0 * 500.0 * (2.0 * wr_Rb) * 0.020
    da_tb_mr_ppb = 0.5 * (dphi_diff_mr / phi_recoil_mr) * 1e9
    da_full_mr_ppb = 0.5 * (abs(mr_ws[44.0][3]) * dlnI_dz_mr * (2.0 * vr_Rb_f * 0.020) / phi_recoil_mr) * 1e9
    print(f"    Morel Eq. (5) tight-binding dphi/d(lnU0) at 44Er = {dphi_tb_morel:+.2f} rad vs Floquet = {mr_ws[44.0][3]:+.2f} rad")
    print(f"    Mathieu - sqrt(U0) ground-band offset:             {mr_ws[44.0][5]:+.4f} E_r")
    print(f"    Rayleigh-range vertical gradient (w0=4.9mm, z_R={z_R_mr:.1f}m, z=0.3m): |dlnI/dz|={dlnI_dz_mr:.2e}/m")
    print(f"    Full Bloch light shift (unaveraged): {da_full_mr_ppb:.5f} ppb | tight-binding error: {da_tb_mr_ppb:.5f} ppb (<0.002 ppb)")

    assert 0.18 < pk_ws[10.0][1] < 0.27
    assert 0.45 < mr_ws[22.0][1] < 0.56
    assert da_bloch_ls_pk_ppb < 0.003
    assert da_tb_mr_ppb < 0.002

    return {
        "pk_P125_10": pk_ws[10.0][1],
        "pk_dphi_10": pk_ws[10.0][3],
        "da_bloch_ls_pk_ppb": da_bloch_ls_pk_ppb,
        "mr_P500_22": mr_ws[22.0][1],
        "mr_dphi_44": mr_ws[44.0][3],
        "mr_tb_44": dphi_tb_morel,
        "mr_mathieu_offset": mr_ws[44.0][5],
        "da_tb_mr_ppb": da_tb_mr_ppb,
    }


# =============================================================================
# MAIN DRIVER & SUMMARY ASSERTIONS
# =============================================================================
def main() -> None:
    t0 = time.perf_counter()
    r1 = run_module_1()
    r2 = run_module_2()
    r3 = run_module_3()
    r4 = run_module_4()
    elapsed = time.perf_counter() - t0

    print("\n" + "=" * 78)
    print("MODULE 5: SUMMARY ASSERTIONS")
    print("=" * 78)
    assert 5.35 < r1["sigma_corr"] < 5.39
    assert 1.16 < r1["frac_alpha"] * 1e9 < 1.17
    assert 2.38 < r1["s_rb_cons"] < 2.44
    assert 3.56 < r1["s_cs_cons"] < 3.62
    assert r1["sigma_mass"] > 24.0
    assert r2["max_err_5pulse"] < 1e-6
    assert abs(r2["morel_resid_hm_ppb"]) < 1e-5
    assert r3["err_ibp_max"] < 1e-4
    assert 3.30 < r3["ce_p005"] < 3.37 and r3["ce_p050"] < 0.0
    assert r3["U0_crit_pk"] > 14.4
    assert r3["seg_violation_ratio"] > 4.0 and r3["rat_amp_c3"] < 0.90 and r3["rat_ric_c3"] < 0.90
    assert r3["c3a_15um"] < 0.020 and r3["c3b_D22_15um"] < 0.26
    assert abs(r3["c3a_5um"] - 0.4086) < 0.005 and abs(r3["c3b_D22_5um"] - 5.3324) < 0.02
    assert abs(r3["r1_D06_5um"] - 0.0814) < 0.002 and abs(r3["r1_D22_5um"] - 0.6985) < 0.005
    assert abs(r3["morel_bs_100_95"] - (-0.0843)) < 1e-3
    assert abs(r3["morel_rad_95_mult"]) < 0.36 and abs(r3["morel_rad_96_mult"]) < 0.20
    assert abs(r3["morel_rad_96_add"]) < 0.52 and abs(r3["morel_rad_98_add"]) < 0.11
    assert r3["da_bragg4_15um"] < 0.05
    assert r4["da_bloch_ls_pk_ppb"] < 0.003
    assert r4["da_tb_mr_ppb"] < 0.002

    print(f"  [PASS] Correlated Cs-18 vs Rb-20 mismatch:        {r1['sigma_corr']:.3f} sigma ({r1['frac_alpha']*1e9:+.4f} ppb in alpha)")
    print(f"  [PASS] Post-2024 AHHN24+Volkov24 a_e tensions:    {r1['s_rb_cons']:+.2f}s (Rb-20), {r1['s_cs_cons']:+.2f}s (Cs-18)")
    print(f"  [PASS] Parker Supp. Sec. 3 & 4A (Zhong Eq. (6)) & 60-digit finite-c audit verified")
    print(f"  [PASS] Speckle IBP counterexample (+{r3['ce_p005']:.4f}), Conditions 1-2 (U0<={r3['U0_crit_pk']:.2f} Er, Rician E[T2]=0)")
    print(f"  [PASS] Condition 3 single-scale static ceilings:  l>=15um <={r3['c3a_15um']:.4f} ppb (stat) / <={r3['c3b_D22_15um']:.3f} ppb (/D22); "
          f"l=5um: {r3['c3a_5um']:.3f} ppb (stat), {r3['c3b_D06_5um']:.3f} (/D06), {r3['c3b_Da22_5um']:.2f} (/Da22), {r3['c3b_D22_5um']:.2f} ppb (/D22)")
    print(f"  [PASS] Morel speckle sensitivity (radial mult [{r3['morel_rad_95_mult']:+.3f}, {r3['morel_rad_98_mult']:+.3f}] ppb; "
          f"add_field(r09>=0.96) [{r3['morel_rad_96_add']:+.3f}, {r3['morel_rad_98_add']:+.3f}] ppb; Config D/A check)")
    print(f"  [PASS] 30-state n=5 Bragg TDSE (Parker 2016 Eq. (3), Fig. 4) & Wannier-Stark Floquet bounds verified")
    print(f"\nALL ASSERTIONS PASSED (wall-clock runtime: {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
