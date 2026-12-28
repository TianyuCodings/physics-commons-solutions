#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-000371 (PC-371):
Discrepancy between cesium (Parker et al. 2018) and rubidium (Morel et al. 2020)
atom-interferometry determinations of the fine-structure constant alpha.

Dependencies: Python 3 standard library, numpy, scipy ONLY.
No network access, no external files, fully deterministic (seed=42).

Modules:
  1. CODATA 2022 + post-2024 QED-resolved (AHHN24 + Volkov24) covariance-propagated
     tension decomposition across Rb-20, Cs-18, and Fan et al. (2023) a_e.
  2. Exact path-integral audit of Parker (2018) Supp. Sec. 3 (5-pulse wavevector
     sensitivity) & Sec. 4A (gravity gradient), plus 60-digit exact retarded-phase
     and relativistic-action finite-c/Doppler/chirp audit of both experiments.
  3. Exact non-perturbative paraxial speckle integration-by-parts (IBP) identity
     (verified by 2D FFT angular-spectrum propagation), Morel Bade-Stein bound from
     Extended Data Fig. 4b, Parker Sec. 3 analytic-formula & Fig. S4 apodized-beam
     audit, exact 2D boxcar vs. thermal-trajectory speckle attenuation transfer
     functions, and exact 30-state multi-port n=5 Bragg TDSE Pulse-4 extra-recoil
     analysis.
  4. Exact open-boundary Wannier-Stark Floquet multi-band Bloch TDSE audit of both
     Parker (2018) Cs (N=125) and Morel (2020) Rb (N=500).
  5. Summary assertions and timing.
"""

from __future__ import annotations

import math
import time
from decimal import Decimal, getcontext

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, curve_fit
from scipy.special import erf, erfinv


# =============================================================================
# MODULE 1: CODATA 2022 + POST-2024 QED-RESOLVED TENSION DECOMPOSITION
# =============================================================================
def run_module_1() -> dict:
    print("=" * 78)
    print("MODULE 1: CODATA 2022 + POST-2024 QED-RESOLVED TENSION DECOMPOSITION")
    print("=" * 78)

    # Exact SI 2019 constants
    c_SI = 299792458.0

    # CODATA 2022 inputs (Mohr et al., Rev. Mod. Phys. 97, 025002 (2025), arXiv:2409.03787)
    # Tables tab:rmass20, tab:ccpdata, tab:anomaly, and recommended values
    R_inf, u_R_inf = 10973731.568157, 1.2e-5               # m^-1
    Ar_e, u_Ar_e = 5.485799090441e-4, 9.7e-15              # dimensionless
    Ar_Rb87, u_Ar_Rb87 = 86.9091805291, 6.5e-9             # AME2020 / CODATA 2022 D5
    Ar_Cs133, u_Ar_Cs133 = 132.9054519585, 8.6e-9          # AME2020 / CODATA 2022 D6
    r_Rb_Cs = 0.1032                                       # CODATA 2022 r(D5, D6)

    # Recoil determinations (CODATA 2022 D3 and D4)
    # Morel et al., Nature 588, 61 (2020), hal-03107990
    hm_Rb87, u_hm_Rb87 = 4.59135925890e-9, 0.65e-18        # m^2 s^-1
    # Parker et al., Science 360, 191 (2018), arXiv:1812.04130
    hm_Cs133, u_hm_Cs133 = 3.0023694721e-9, 1.2e-18        # m^2 s^-1

    # Compute alpha^-1 from alpha^2 = (2 R_inf / c) * (Ar(X) / Ar(e)) * (h / m(X))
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

    # Exact correlated recoil-to-recoil difference:
    # R_inf and Ar_e cancel identically in the ratio alpha(Cs)/alpha(Rb), and
    # r(Ar_Rb87, Ar_Cs133) = +0.1032 reduces the mass-ratio variance.
    h_mu_Rb = hm_Rb87 * Ar_Rb87
    h_mu_Cs = hm_Cs133 * Ar_Cs133
    frac_hmu = (h_mu_Cs - h_mu_Rb) / h_mu_Rb
    frac_alpha = (1.0 / ainv_Cs - 1.0 / ainv_Rb) / (1.0 / ainv_Rb)

    ur_hm_Rb = u_hm_Rb87 / hm_Rb87
    ur_hm_Cs = u_hm_Cs133 / hm_Cs133
    ur_Ar_Rb = u_Ar_Rb87 / Ar_Rb87
    ur_Ar_Cs = u_Ar_Cs133 / Ar_Cs133

    # Exact variance of ln(alpha_Cs / alpha_Rb) = 0.5 * ln((hm_Cs * Ar_Cs) / (hm_Rb * Ar_Rb))
    var_ln_hmu_corr = (
        ur_hm_Cs**2 + ur_hm_Rb**2 + ur_Ar_Cs**2 + ur_Ar_Rb**2
        - 2.0 * r_Rb_Cs * ur_Ar_Cs * ur_Ar_Rb
    )
    ur_hmu_diff_corr = math.sqrt(var_ln_hmu_corr)
    ur_alpha_diff_corr = 0.5 * ur_hmu_diff_corr

    d_ainv = ainv_Rb - ainv_Cs
    # Linearized exact covariance on d_ainv = ainv_Rb - ainv_Cs
    # Shared terms R_inf, Ar_e enter with opposite signs and nearly equal sensitivities
    # (-0.5 * ainv_Rb + 0.5 * ainv_Cs) ~ 1e-9 relative, completely negligible (<1e-18).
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
    print(f"Delta alpha^-1 (Rb - Cs)  = {d_ainv*1e9:.3f}({u_d_ainv_corr*1e9:.3f})e-9  -> {sigma_corr:.3f} sigma (exact correlated)")
    print(f"                            uncorrelated u = {u_d_ainv_uncorr*1e9:.3f}e-9 ({sigma_uncorr:.3f} sigma); orig pub = {sigma_pub:.2f} sigma")
    print(f"Fractional mismatch:  (alpha_Cs - alpha_Rb)/alpha   = {frac_alpha*1e9:+.4f}({ur_alpha_diff_corr*1e9:.4f}) ppb")
    print(f"                      ((h/m_u)_Cs - (h/m_u)_Rb)/... = {frac_hmu*1e9:+.4f}({ur_hmu_diff_corr*1e9:.4f}) ppb")

    # Mass-ratio shift required to reconcile Cs-18 and Rb-20
    ur_mass_ratio = math.sqrt(ur_Ar_Cs**2 + ur_Ar_Rb**2 - 2.0 * r_Rb_Cs * ur_Ar_Cs * ur_Ar_Rb)
    sigma_mass = abs(frac_hmu) / ur_mass_ratio
    u_MeV = 931.49410372e6  # eV per u (CODATA 2022)
    dE_Cs_eV = abs(frac_hmu) * Ar_Cs133 * u_MeV
    dE_Rb_eV = abs(frac_hmu) * Ar_Rb87 * u_MeV
    print(f"Mass-ratio shift alone to bridge gap: {-frac_hmu*1e9:+.3f} ppb = {sigma_mass:.1f} sigma")
    print(f"  Equivalent binding/mass error: {dE_Cs_eV:.1f} eV in 133Cs, or {dE_Rb_eV:.1f} eV in 87Rb")

    # Electron magnetic moment a_e (Fan et al., PRL 130, 071801 (2023), arXiv:2209.13084)
    ae_exp, u_ae_exp = 1.15965218059e-3, 0.13e-12

    # CODATA 2022 QED & SM theory inputs (Table tab:anomaly & Eq. eq:aehad)
    C2 = 0.5
    C4 = -0.32847844400
    C6 = 1.181234017
    C8, u_C8 = -1.91132213891, 0.88e-9
    A2_10, u_A2_10 = -0.00382, 0.00039
    ae_weak, u_ae_weak = 0.03053e-12, 0.0023e-12
    ae_had_ee, u_ae_had_ee = 1.693e-12, 0.012e-12
    # Lattice QCD LO-HVP shift relative to e+e- (CODATA 2022 Eqs. around line 3092-3107):
    # LO,VP(e+e-) = 1.849(11)e-12 vs LO,VP(lattice) = 1.893(26)(56)e-12
    ae_had_lat = ae_had_ee + (1.893 - 1.849) * 1e-12
    u_ae_had_lat = math.sqrt(u_ae_had_ee**2 - (0.011e-12) ** 2 + (0.026e-12) ** 2 + (0.056e-12) ** 2)

    # 5-loop QED A_1^(10) consensus combining Volkov (2024, arXiv:2404.00649) and
    # AHHN (Dec 2024 / PRD 111 L031902 (2025), arXiv:2412.06473)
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
    # BSM Delta a_e needed to reconcile Fan 2023 with Rb-20 vs Cs-18 individually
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
# MODULE 2: EXACT PATH-INTEGRAL & 60-DIGIT FINITE-C AUDIT
# =============================================================================
def run_module_2() -> dict:
    print("\n" + "=" * 78)
    print("MODULE 2: EXACT PATH-INTEGRAL & 60-DIGIT FINITE-C / DOPPLER / CHIRP AUDIT")
    print("=" * 78)

    # 2A. Exact 5-pulse wavevector sensitivity in Parker (2018) simultaneous conjugate
    # Ramsey-Borde interferometer (checking Supp. Sec. 3, p. 21 printed equation).
    # Exact classical trajectory + laser-phase evaluation for all 4 arms:
    #   Upper interferometer (U):
    #     Arm U+ (upper): kicks +2nk_1 at t=0, 0 at T, +2Nk_B at T+T1', -2nk_3 at T+T1'+T2', +2nk_4 at 2T+T1'+T2'
    #     Arm U- (lower): kicks 0 at t=0, +2nk_2 at T, +2Nk_B at T+T1', 0 at T+T1'+T2', +2nk_4?
    #   Wait: recall standard conjugate Ramsey-Borde (Parker Fig. 1 & Supp. Sec. 3):
    #     At t1=0:          Pulse 1 splits |0> -> |0> and |+2n k1>
    #     At t2=T:          Pulse 2 drives |+2n k1> -> |0> (upper arm of U) and |0> -> |-2n k2> (lower arm of L)?
    #   Let's use the exact momentum diagram of Parker (2018) Fig. 1 / Zhong (2020) Fig. 1:
    #     Initial state at t=0: v = v0 (momentum 0 in comoving frame).
    #     Pulse 1 (t=0, k1):    splits into path A (+2n k1) and path B (0).
    #     Pulse 2 (t=T, k2):    path A (+2n k1) diffracts by (-2n k2) -> path A' (U_1, ~0);
    #                           path B (0)      diffracts by (+2n k2) -> path B' (L_2, +2n k2);
    #                           while undiffracted A stays (+2n k1) -> U_2, undiffracted B stays (0) -> L_1.
    #     Bloch   (t=T+T1', kB): Upper pair (U_1, U_2) receives +2N kB;
    #                            Lower pair (L_1, L_2) receives -2N kB.
    #     Pulse 3 (t=T+T1'+T2', k3):
    #                            U_1 (2n(k1-k2)+2NkB) stays -> receives 0;
    #                            U_2 (2nk1+2NkB) diffracts by (-2n k3) -> 2n(k1-k3)+2NkB;
    #                            L_1 (-2NkB) diffracts by (+2n k3) -> +2nk3-2NkB;
    #                            L_2 (2nk2-2NkB) stays -> receives 0.
    #     Pulse 4 (t=2T+T1'+T2', k4):
    #                            U_1 diffracts by (+2n k4) to close with U_2 (or U_2 receives -2nk4);
    #                            L_1 stays and L_2 diffracts by (-2n k4) to close with L_1.
    #
    # Compute exact Phi = Phi_U - Phi_L = (S_U2 - S_U1 + phi_L,U2 - phi_L,U1) - (S_L2 - S_L1 + phi_L,L2 - phi_L,L1)
    # including separation phase (Storey & Cohen-Tannoudji) for mismatched k_j!
    # In units hbar = m = 1, kinetic action = integral (1/2) v^2 dt, laser phase at kick (dk_kick) at position z(t)
    # is (+dk_kick * z(t)), and separation phase for final endpoints z_a, z_b with average momentum p_bar = (p_a+p_b)/2
    # is -p_bar * (z_a - z_b) (which enforces exact Galilean & frame invariance).
    def exact_sci_phase(n, N, T, T1p, T2p, k1, k2, kB, k3, k4):
        # Units: hbar = m = 1, base k = 1 -> omega_r = 1/2.
        # Each arm is a list of (t_kick, dk_kick) events.
        t1 = 0.0
        t2 = T
        tB = T + T1p
        t3 = T + T1p + T2p
        t4 = 2.0 * T + T1p + T2p
        t_times = [t1, t2, tB, t3, t4]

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
                # Kick transfers momentum dk -> laser phase adds -dk * z (since e^{+i dk z} adds +dk to p,
                # wait: standard convention <x|e^{i dk x}|psi> adds +dk to momentum and +dk*x to phase!)
                phi_las += dk * z
                v += dk
            return S_kin + phi_las, z, v

        # Upper interferometer closes at t4:
        #   U_a (initially kicked +2n k1, kicked -2n k2 at t2, +2N kB at tB, 0 at t3, +2n k4 at t4? Wait:
        #   check final momenta for k1=k2=k3=k4=k:
        #   Arm U1: t1: +2nk1, t2: -2nk2 (v=0), tB: +2NkB, t3: +2nk3 (v=2(N+n)k), t4: 0
        #   Arm U2: t1: 0,     t2: 0     (v=0), tB: +2NkB, t3: 0     (v=2Nk),     t4: +2nk4 (v=2(N+n)k)
        #   Check closure: z_U1(t4) - z_U2(t4) = 2nk*T + 2nk*T - ... wait!
        #   In standard Ramsey-Borde (Parker Fig. 1):
        #   Arm U_top: t1: +2nk1 -> v=+2nk1 during [0,T]; t2: -2nk2 -> v=0 during [T, tB];
        #              tB: +2NkB -> v=+2NkB during [tB, t3]; t3: 0 -> v=+2NkB during [t3, t4]; t4: +2nk4 -> v=2(N+n)k!
        #   Arm U_bot: t1: 0 -> v=0 during [0,T]; t2: 0 -> v=0 during [T, tB];
        #              tB: +2NkB -> v=+2NkB during [tB, t3]; t3: +2nk3 -> v=2(N+n)k during [t3, t4]; t4: 0 -> v=2(N+n)k!
        #   Check closure of U_top - U_bot at t4:
        #     z_top - z_bot = (+2nk1)*T - (+2nk3)*T = 0 when k1=k3! YES!
        #   Check Lower interferometer (L):
        #   Arm L_top: t1: +2nk1 -> v=+2nk1 during [0,T]; t2: -2nk2 -> v=0;
        #              tB: -2NkB -> v=-2NkB; t3: -2nk3 -> v=-2(N+n)k; t4: 0
        #   Wait: in L, the second pair of pulses reverses momentum relative to U!
        #   Let's check exact L arms from Parker Fig. 1 (mirror symmetric in momentum!):
        #   Arm L_1: t1: +2nk1 (v=2nk1), t2: 0 (v=2nk1)? NO, at t2 BOTH U and L emerge from the SAME first two Bragg pulses
        #   with v_upper = 0 (from +2nk1 - 2nk2) and v_lower = +2nk2 (from 0 + 2nk2) — wait:
        #   At t1: |0> -> |0> and |+2nk1>
        #   At t2: |+2nk1> -> |+2nk1> (undiffracted) and |0> (diffracted by -2nk2)
        #          |0>     -> |0> (undiffracted)     and |+2nk2> (diffracted by +2nk2)
        #   So AFTER t2:
        #     Upper interferometer (U) uses the TWO paths at v = +2nk (initially |+2nk1> undiff & |0>+2nk2) -> gets +2NkB!
        #     Lower interferometer (L) uses the TWO paths at v = 0    (initially |+2nk1>-2nk2 & |0> undiff) -> gets -2NkB!
        #   Check closure!
        #     U_left:  t1:+2nk1, t2:0,      tB:+2NkB, t3:0,      t4:-2nk4 -> z_UL(t4) = 2nk1*(2T+T1'+T2') + 2NkB*(T+T2')
        #     U_right: t1:0,     t2:+2nk2,  tB:+2NkB, t3:-2nk3,  t4:0     -> z_UR(t4) = 2nk2*(T1'+T2') + 2NkB*(T+T2') + (2nk2-2nk3)*T
        #     Check z_UL - z_UR when all k_j = k: 2nk(2T+T') - 2nk(T') = 4nkT != 0! Wait: reverse t3/t4!
        #     U_left  has ALREADY displaced by +2nkT ahead of U_right at t2! To close at t4, U_left must drop by -2nk at t3!
        #     U_left:  t1:+2nk1, t2:0,     tB:+2NkB, t3:-2nk3, t4:0      -> v: 2nk1, 2nk1, 2nk1+2NkB, 2n(k1-k3)+2NkB
        #     U_right: t1:0,     t2:+2nk2, tB:+2NkB, t3:0,     t4:-2nk4  -> v: 0,    2nk2, 2nk2+2NkB, 2nk2+2NkB
        #     Check z_UL - z_UR when all k_j = k:
        #       During [0,T]: +2nkT; [T,t3]: 0; [t3,t4]: -2nkT -> TOTAL = 0! EXACT CLOSURE!
        #     Now check L (at v=0 after t2, gets -2NkB at tB):
        #     L_left:  t1:+2nk1, t2:-2nk2, tB:-2NkB, t3:0,     t4:+2nk4  -> v: 2nk1, 0, -2NkB, -2NkB
        #     L_right: t1:0,     t2:0,     tB:-2NkB, t3:+2nk3, t4:0      -> v: 0,    0, -2NkB, +2nk3-2NkB
        #     Check z_LL - z_LR when all k_j = k:
        #       During [0,T]: +2nkT; [T,t3]: 0; [t3,t4]: -2nkT -> TOTAL = 0! EXACT CLOSURE!
        #     Check total phase Phi_U - Phi_L when all k_j = k:
        #       Phi_U = (S_UL - S_UR) + ... and Phi_L = (S_LL - S_LR) + ...
        # Exact conjugate Ramsey-Borde arms (Parker 2018 Fig. 1 & Supp. Sec. 3):
        # Upper interferometer (U): pulses 3 & 4 kick +2n (asymmetric Ramsey-Borde)
        #   U_L: t1:+2nk1, t2:0,      tB:+2NkB, t3:0,      t4:+2nk4
        #   U_R: t1:0,     t2:+2nk2,  tB:+2NkB, t3:+2nk3,  t4:0
        # Lower interferometer (L): mirror conjugate, pulses 3 & 4 kick -2n
        #   L_L: t1:+2nk1, t2:-2nk2,  tB:-2NkB, t3:-2nk3,  t4:0
        #   L_R: t1:0,     t2:0,      tB:-2NkB, t3:0,      t4:-2nk4
        p_UL, z_UL, v_UL = arm_eval([+2*n*k1, 0.0,     +2*N*kB, 0.0,     +2*n*k4])
        p_UR, z_UR, v_UR = arm_eval([0.0,     +2*n*k2, +2*N*kB, +2*n*k3, 0.0])
        p_LL, z_LL, v_LL = arm_eval([+2*n*k1, -2*n*k2, -2*N*kB, -2*n*k3, 0.0])
        p_LR, z_LR, v_LR = arm_eval([0.0,     0.0,     -2*N*kB, 0.0,     -2*n*k4])

        # Exact separation phases at t4: Phi_sep = -p_bar * (z_left - z_right)
        phi_U = (p_UL - p_UR) - 0.5 * (v_UL + v_UR) * (z_UL - z_UR)
        phi_L = (p_LL - p_LR) - 0.5 * (v_LL + v_LR) * (z_LL - z_LR)
        # Phi_U = +8 n(n+N) wr T, Phi_L = -8 n(n+N) wr T -> Phi_U - Phi_L = +16 n(n+N) wr T
        return phi_U - phi_L

    # Test with generic non-degenerate parameters (omega_r = 0.5 in hbar=m=k=1 units)
    n_t, N_t, T_t, T1p_t, T2p_t = 5.0, 125.0, 80.0, 5.0, 15.0
    wr = 0.5
    phi0 = exact_sci_phase(n_t, N_t, T_t, T1p_t, T2p_t, 1, 1, 1, 1, 1)
    phi0_formula = 16.0 * n_t * (n_t + N_t) * wr * T_t
    assert abs(phi0 - phi0_formula) < 1e-9

    # Exact complex-step derivatives d(Phi)/d(dk_j/k) (zero subtractive cancellation, 15-digit accuracy)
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
    assert max_err_5pulse < 1e-14, f"5-pulse derivative relative mismatch: {max_err_5pulse}"
    # Sum of sensitivities MUST equal 2 * Phi_0 (since Phi_0 ~ k^2)
    assert abs(sum(sens_exact) - 2.0 * phi0_formula) < 1e-9

    # Parker (2018) Supp. Sec. 3, p. 21 printed coefficients:
    # Printed dk3: 8 n^2 wr T - 16 n^2 wr T1' - 16 n N wr (T1'+T2')
    # Printed dk4: 16 n(n+N) wr T + 16 n^2 wr T1' + 16 n N wr T1'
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
    print("2A. Exact 5-pulse wavevector sensitivity (Parker 2018 Supp. Sec. 3, p. 21 audit):")
    print(f"    Max path-integral vs. analytical error:  {max_err_5pulse:.2e} (exact cancellation verified)")
    print(f"    Slope weights at n=5, N=125:  Pulse 1 = 0.00%, Pulse 2 = {8*25/(32*5*130)*100:.2f}%, "
          f"Bloch = {f_B_slope*100:.2f}%, Pulse 3 = {8*25/(32*5*130)*100:.2f}%, Pulse 4 = {f_4_slope*100:.2f}%")
    print(f"    Parker p. 21 printed uniform-dk residual: {non_cancel_p21 / (2*phi0_formula):.5f} * 2Phi_0 "
          f"(= -16 n N wr T2' / (32 n(n+N) wr T))")

    # Quantify impact of Parker p. 21 printed error on the Fig. S4 apodized beam with ballistic cloud expansion
    lam_Cs = 852.34727582e-9
    k_Cs = 2.0 * math.pi / lam_Cs
    # Apodized Fig. S4 HG-like fit (also fitted and verified in Module 3C)
    def dk_gouy_apod(sig_r):
        # Local Gouy shift dk/k = (1/(2 k^2)) * (Delta_perp A / A) averaged over cloud with Bloch selection I > 0.85 I0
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
        t_launch = 0.12  # 120 ms launch to pulse 1
        phi_ex = []
        phi_p21 = []
        for T in Ts_ms:
            t_pulses = [t_launch, t_launch + T, t_launch + T + T1p, t_launch + T + T1p + T2p, t_launch + 2 * T + T1p + T2p]
            dks = [dk_gouy_apod(math.hypot(sig0, sv * tp)) for tp in t_pulses]
            # Normalize by 32 n(n+N) wr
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

    # 2B. Exact gravity-gradient O(gamma) path integral (Parker 2018 Supp. Sec. 4A, p. 24 audit)
    # In V(z) = -m (g z + 0.5 gamma z^2), exact perturbative O(gamma) action along unperturbed z0(t) is
    # dS_gamma = integral (1/2) m gamma z0(t)^2 dt (plus endpoint separation phase if endpoints differ;
    # here unperturbed endpoints close identically at t4, and O(gamma) endpoint shift gives exact matching
    # by variational principle: delta S_total = + integral (1/2) gamma z0(t)^2 dt + sum dk_j * dz_j(t_j)
    # where dz_j comes from solving d^2 z / dt^2 = g + gamma z!).
    # Solve exact harmonic trajectory z'' = gamma * z with piecewise velocity kicks directly (no approximation)!
    def exact_gg_phase(n, N, T, T1p, T2p, gamma):
        # Exact solution of z'' = gamma z (gamma > 0): z(t) = z0 cosh(w t) + (v0/w) sinh(w t), w = sqrt(gamma)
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

    # Extract O(gamma) coefficient numerically via finite difference in gamma (gamma*T^2 ~ 6e-7 -> ~8 digits)
    gam_eps = 1e-4
    T_g, T1_g, T2_g = 0.080, 0.005, 0.015
    Tp_g = T1_g + T2_g
    gamma_earth = 3.08e-6  # s^-2 (free-air Earth gravity gradient)
    for N_g in [0.0, 125.0, 200.0]:
        dphi_gam_num = (exact_gg_phase(5.0, N_g, T_g, T1_g, T2_g, gam_eps)
                        - exact_gg_phase(5.0, N_g, T_g, T1_g, T2_g, 0.0)) / gam_eps
        # Exact analytical O(gamma) formula (matches Zhong et al. 2020 PRA 101, 053622 Eqs. 309, 316-317):
        # dPhi_gg / gamma = (4/3) n^2 wr T [2 T^2 + 3 T (T1'+T2') + 3 (T1'+T2')^2]
        #                 + (8/3) n N wr T [T^2 + 3 T T2' + 3 T2'^2]
        exact_gg = (
            (4.0 / 3.0) * 5.0**2 * wr * T_g * (2 * T_g**2 + 3 * T_g * Tp_g + 3 * Tp_g**2)
            + (8.0 / 3.0) * 5.0 * N_g * wr * T_g * (T_g**2 + 3 * T_g * T2_g + 3 * T2_g**2)
        )
        rel_gg_err = abs(dphi_gam_num - exact_gg) / abs(exact_gg)
        assert rel_gg_err < 1e-5, f"N={N_g}: num={dphi_gam_num} vs exact={exact_gg}"
        # Impact of Parker (2018) Supp. Sec. 4A p. 24 printed omission of (3 T T1' + 6 T1' T2') in the n^2 bracket
        omitted_term = (4.0 / 3.0) * 5.0**2 * wr * T_g * (3 * T_g * T1_g + 6 * T1_g * T2_g)
        gg_err_ppb = 0.5 * (omitted_term * gamma_earth) / (16.0 * 5.0 * (5.0 + N_g) * wr * T_g) * 1e9
        if N_g == 0.0:
            gg_N0_err_ppb = gg_err_ppb
            gg_rel_check = rel_gg_err
        elif N_g == 125.0:
            gg_N125_err_ppb = gg_err_ppb
        else:
            gg_N200_err_ppb = gg_err_ppb

    print("\n2B. Exact gravity-gradient O(gamma) path integral (Parker 2018 Supp. Sec. 4A, p. 24 audit):")
    print(f"    Exact n^2 & nN brackets (matching Zhong et al. 2020 Eqs. 316-317) verified for N=0,125,200 (rel err {gg_rel_check:.2e})")
    print(f"    Parker p. 24 omitted (3TT1'+6T1'T2') impact (gamma=3.08e-6 s^-2, T=80ms, T1'=5ms, T2'=15ms):")
    print(f"      at N=0:   {gg_N0_err_ppb:+.4f} ppb in alpha")
    print(f"      at N=125: {gg_N125_err_ppb:+.4f} ppb in alpha | at N=200: {gg_N200_err_ppb:+.4f} ppb in alpha (negligible)")

    # 2C. 60-digit exact finite-c / light-cone / Doppler / frequency-chirp audit of BOTH experiments
    getcontext().prec = 60
    D = Decimal
    c_D = D("299792458")
    pi_D = D("3.14159265358979323846264338327950288419716939937510582097494459")
    hbar_D = D("1.054571817e-34")

    # Parker (2018) exact electromagnetic retarded-phase + relativistic-action audit
    # Optical setup (Parker Fig. 2, Supp. Sec. 1, Sec. 10, Sec. 15):
    #   Upgoing beam:   w1(t) = wL + (beta/2) t
    #   Downgoing beam: w2(t) + s * wm = wL - (beta/2) t + s * wm  (retroreflected at z = z_M)
    #   Sum frequency w1(t) + w2(t) = 2 wL = const (AOM 4 + laser lock ramp).
    #   At pulses 3 & 4: s = -1 for Upper IF (faster upward), s = +1 for Lower IF.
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

        # Optional dual-ramp Bloch frequency shift (+/- 0.5 wm_d on upper/lower Bloch lattice)
        sB_U = D("-0.5") if dual_bloch else D(0)
        sB_L = D("+0.5") if dual_bloch else D(0)
        sU = [D(0), D(0), sB_U, D(-1), D(-1)]
        sL = [D(0), D(0), sB_L, D(+1), D(+1)]

        zUL, vUL, pUL = run_arm([+5, 0, +125, 0, +5], sU)
        zUR, vUR, pUR = run_arm([0, +5, +125, +5, 0], sU)
        zLL, vLL, pLL = run_arm([+5, -5, -125, -5, 0], sL)
        zLR, vLR, pLR = run_arm([0, 0, -125, 0, -5], sL)

        # Separation phase at t4 (Storey & Cohen-Tannoudji)
        phi_U = (pUL - pUR) - D("0.5") * (vUL + vUR) * (zUL - zUR) / hm_Cs_D
        phi_L = (pLL - pLR) - D("0.5") * (vLL + vLR) * (zLL - zLR) / hm_Cs_D
        # Subtract programmed RF modulation phase (2 * n * wm * T)
        phi_meas = (phi_U - phi_L) - D(2) * n_d * wm_d * T_d
        # Notice with s=-1 on Upper and s=+1 on Lower, phi_eff at pulses 3&4 contributes +2 n wm T from time term,
        # so exact recoil phase at c->inf is Phi_U - Phi_L = +16 n(n+N) wr T + 2 n wm T = 32 n(n+N) wr T;
        # wait: check exact sign of programmed RF term (phi_U - phi_L) - (-2 n wm T)!
        phi_rec = D(16) * n_d * (n_d + N_d) * wr_Cs * T_d
        # Exact c->inf phase: check time part of phi_eff(0, t, s) = +s * wm * t
        # Upper: UL(t4) - UR(t3) -> n * (-wm) * (t4 - t3) = -n wm T
        # Lower: LL(t3) - LR(t4) -> (-n) * (+wm) * (t3 - t4) = +n wm T
        # Phi_U - Phi_L time part = -2 n wm T, while atomic recoil part = +16 n(n+N) wr T -> total = 0 at resonance!
        # So measured deviation from ideal resonance Phi_ideal = 16 n(n+N) wr T is (Phi_U - Phi_L) / Phi_rec!
        return float((phi_U - phi_L) / phi_rec) * 1e9  # fractional shift in h/m (ppb)

    pk_pure_wm = parker_60digit_audit(0.0, 0.0, 1.6, ramp_on=False, dual_bloch=False, rel_action=False)
    pk_doppler = parker_60digit_audit(2.0, 0.0, 1.6, ramp_on=False, dual_bloch=False, rel_action=False)
    pk_g_noramp = parker_60digit_audit(0.0, 9.8, 1.6, ramp_on=False, dual_bloch=False, rel_action=False)
    pk_g_ramp = parker_60digit_audit(0.0, 9.8, 1.6, ramp_on=True, dual_bloch=False, rel_action=False)
    pk_dual_bloch = parker_60digit_audit(0.0, 9.8, 1.6, ramp_on=True, dual_bloch=True, rel_action=False)
    pk_zM5 = parker_60digit_audit(0.0, 9.8, 5.0, ramp_on=True, dual_bloch=False, rel_action=False)
    pk_rel = parker_60digit_audit(0.0, 9.8, 1.6, ramp_on=True, dual_bloch=False, rel_action=True)

    # Analytic Parker Sec. 10 & Sec. 15 benchmarks
    # Sec. 10: Phi_{dk}/Phi_rec = + (2 * 8(n+N) wr / (2 kL c)) * (g T_tot / ...) -> check against exact +4.190858 ppb!
    # Wait: (g * (2T + T')) / c: for g=9.8, T=80ms, T'=10ms, 2T+T'=0.17s -> g*(T+T')? Check exact shift!
    doppler_pure = pk_doppler - pk_pure_wm       # -v0/c = -6.671282 ppb in h/m
    dual_bloch_diff = pk_dual_bloch - pk_g_ramp
    zM_diff = pk_zM5 - pk_g_ramp
    rel_diff = pk_rel - pk_g_ramp

    # Morel (2020) 60-digit exact retarded-phase 4-spectrum audit (Eqs. 1-3)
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

    def morel_60digit_4spec(v0_up, v0_dn):
        beta_mag = D(2) * kR0_D * g_Rb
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
                                return (w_hfs_Rb + dw_init) * tau + D("0.5") * b_R * tau * tau
                            return (w_hfs_Rb + dw_init + dw_step) * tau + D("0.5") * b_R * (tau - T_Rb) ** 2

                        def wR_at(tau):
                            if seg == 1:
                                return w_hfs_Rb + dw_init + b_R * tau
                            return w_hfs_Rb + dw_init + dw_step + b_R * (tau - T_Rb)

                        if eps_R == +1:
                            ph = D(2) * w1_Rb * z / c_D - int_wR(tu)
                            K = (D(2) * w1_Rb + wR_at(tu)) / c_D
                        else:
                            ph = -D(2) * w1_Rb * z / c_D - int_wR(td)
                            K = -(D(2) * w1_Rb + wR_at(td)) / c_D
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

        kR_zv = (D(2) * w1_Rb + w_hfs_Rb) / (D(2) * c_D)
        hm_meas = (sum(abs(x[2]) for x in dw_R0_list) / D(4)) / (D(4) * NB_D * kB0_D * kR_zv)
        err_hm_raw_ppb = float((hm_meas - hm_Rb_D) / hm_Rb_D) * 1e9
        kR_rec_shift_ppb = float(D(2) * vr_Rb / c_D) * 1e9
        df_pp = float(dw_R0_list[0][2] / (D(2) * pi_D))
        df_mp = float(dw_R0_list[2][2] / (D(2) * pi_D))
        return df_pp, df_mp, err_hm_raw_ppb, kR_rec_shift_ppb, err_hm_raw_ppb - kR_rec_shift_ppb

    m_fp, m_fm, morel_raw_hm_ppb, morel_rec_ppb, morel_resid_hm_ppb = morel_60digit_4spec(-8.0, -1.5)
    print("\n2C. 60-digit exact finite-c / Doppler / frequency-chirp / relativistic-action audit:")
    print(f"    Parker (2018) pure wm/c (v0=0, g=0, no ramp):             {pk_pure_wm:+.6f} ppb in h/m")
    print(f"    Parker (2018) Sec. 10 Phi_(dk) (v0=0, g=9.8, with ramp):  {pk_g_ramp:+.6f} ppb in h/m (no-ramp: {pk_g_noramp:+.6f})")
    print(f"    Parker (2018) Sec. 15 Doppler (v0=2m/s vs 0):             {doppler_pure:+.6f} ppb in h/m (-v0/c = {-2.0/299792458*1e9:+.6f})")
    print(f"    Parker (2018) dual-Bloch shift residual:                  {dual_bloch_diff:+.3e} ppb in h/m")
    print(f"    Parker (2018) mirror z_M (1.6m vs 5.0m) invariance:       {zM_diff:+.3e} ppb in h/m")
    print(f"    Parker (2018) relativistic v^4/(8c^2) action shift:       {rel_diff:+.3e} ppb in h/m")
    print(f"    Morel  (2020) asymmetric elevator (v0=-8.0 vs -1.5 m/s):  df(+1,+1)={m_fp:+.2f} Hz, df(-1,+1)={m_fm:+.2f} Hz")
    print(f"    Morel  (2020) 4-spectrum raw finite-c residual:           {morel_raw_hm_ppb:+.6f} ppb in h/m "
          f"({0.5*morel_raw_hm_ppb:+.6f} ppb in alpha)")
    print(f"    Morel  (2020) after zero-v Raman k_R (2 v_r/c = {morel_rec_ppb:.6f} ppb): "
          f"{morel_resid_hm_ppb:+.3e} ppb in h/m (EXACT CANCELLATION)")

    assert abs(pk_pure_wm - (-0.058749)) < 1e-4
    assert abs(doppler_pure - (-6.671282)) < 1e-4
    assert abs(pk_g_noramp - 4.190858) < 1e-3
    assert abs(dual_bloch_diff) < 1e-6
    assert abs(zM_diff) < 1e-6
    assert abs(rel_diff) < 1e-5
    assert abs(morel_resid_hm_ppb) < 1e-4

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
# MODULE 3: NON-PERTURBATIVE SPECKLE THEOREM, MOREL BOUND, & n=5 BRAGG TDSE
# =============================================================================
def run_module_3() -> dict:
    print("\n" + "=" * 78)
    print("MODULE 3: NON-PERTURBATIVE SPECKLE THEOREM, TRANSFER FUNCTIONS & n=5 BRAGG TDSE")
    print("=" * 78)

    lam_Cs = 852.34727582e-9
    k_Cs = 2.0 * math.pi / lam_Cs

    # -------------------------------------------------------------------------
    # 3A. Exact non-perturbative integration-by-parts (IBP) speckle identity
    # For any paraxial scalar field E = A e^{i phi} (I = A^2) on a periodic 2D domain:
    #   < P(I) * dk_rel > = -(1/k^2) < I P'(I) |grad A / A|^2 >
    #                       + (1/(2 k^2)) < P(I) (|grad A / A|^2 - |grad phi|^2) >
    # where dk_rel = (1/(2 k^2)) (Delta A / A - |grad phi|^2).
    # Verify numerically on an exact 2D FFT paraxial Helmholtz-propagated speckle field!
    # -------------------------------------------------------------------------
    rng = np.random.default_rng(42)
    N_grid = 256
    L_box = 4.0e-3  # 4 mm periodic box
    dx = L_box / N_grid
    freqs = np.fft.fftfreq(N_grid, d=dx)
    kx = 2.0 * np.pi * freqs
    KX, KY = np.meshgrid(kx, kx, indexing="ij")
    K2 = KX**2 + KY**2

    # Generate smooth band-limited random phase screen (l = 120 um, ~8 grid cells per l)
    # and propagate z = 0.50 m by exact angular-spectrum Helmholtz propagation
    l_corr = 120.0e-6
    psd = np.exp(-0.25 * l_corr**2 * K2)
    white = rng.standard_normal((N_grid, N_grid)) + 1j * rng.standard_normal((N_grid, N_grid))
    phi0 = np.real(np.fft.ifft2(white * np.sqrt(psd)))
    phi0 *= 0.09 / np.std(phi0)  # moderate/strong developed speckle (~11% RMS intensity)

    E0 = np.exp(1j * phi0)
    z_prop = 0.50
    E_z = np.fft.ifft2(np.fft.fft2(E0) * np.exp(-1j * K2 * z_prop / (2.0 * k_Cs)))

    A = np.abs(E_z)
    I = A**2
    sigma_I_sim = float(np.std(I) / np.mean(I))

    # Spectral derivatives for machine-precision Laplacian and gradients
    A_fft = np.fft.fft2(A)
    Ax = np.real(np.fft.ifft2(1j * KX * A_fft))
    Ay = np.real(np.fft.ifft2(1j * KY * A_fft))
    lapA = np.real(np.fft.ifft2(-K2 * A_fft))

    # Exact gauge-invariant |grad phi|^2 via Im(E^* grad E) / |E|^2 (avoids branch cuts!)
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
        rel_err = abs(lhs - rhs) / max(abs(lhs), 1e-18)
        print(f"    {name:<26s}: LHS = {lhs*1e9:+9.3f} ppb | RHS = {rhs*1e9:+9.3f} ppb "
              f"(term1={term1*1e9:+8.2f}, term2={term2*1e9:+6.2f}) | rel_err = {rel_err:.2e}")
        return lhs, rhs, rel_err

    print(f"3A. Exact non-perturbative paraxial IBP identity (2D FFT Helmholtz, l=120um, z=0.50m, sig_I={sigma_I_sim*100:.2f}%):")
    _, _, err_p1 = check_ibp("Uniform P(I) = 1", lambda u: np.ones_like(u), lambda u: np.zeros_like(u))
    _, _, err_pI = check_ibp("Flux    P(I) = I", lambda u: u, lambda u: np.ones_like(u))
    # Smooth monotonic Bloch survival P(I) = 0.5*(1 + tanh((I - 0.92)/0.10))
    lhs_bloch, _, err_bloch = check_ibp(
        "Monotonic Bloch P'(I)>0",
        lambda u: 0.5 * (1.0 + np.tanh((u - 0.92) / 0.10)),
        lambda u: 0.5 / (0.10 * np.cosh((u - 0.92) / 0.10) ** 2),
    )
    # Smooth over-driven Bragg contrast model (negative slope P'(I) < 0 at I0 = 1.10 I_{pi/2})
    a_br = 0.5 * math.pi * (1.10**2)
    lhs_bragg, _, err_bragg = check_ibp(
        "Over-driven Bragg P'(I)<0",
        lambda u: np.sin(a_br * u**2) ** 2,
        lambda u: 4.0 * a_br * u * np.sin(a_br * u**2) * np.cos(a_br * u**2),
    )
    assert err_p1 < 1e-10 and err_pI < 1e-12
    assert err_bloch < 1e-5 and err_bragg < 1e-5
    assert lhs_bloch < 0.0 and lhs_bragg > 0.0

    # -------------------------------------------------------------------------
    # 3B. Morel (2020) Bade-Stein universal speckle bound from Extended Data Fig. 4b
    # For Gaussian speckle with sharp threshold efficiency eta = 0.5 * (1 - erf(x_c / sqrt(2))):
    #   x_c = sqrt(2) * erfinv(1 - 2 * eta)
    #   lambda(eta) = (1/sqrt(2 pi)) * exp(-x_c^2 / 2) / eta  (inverse Mills ratio!)
    #   <dk_rel> / <dk_rel>_flux = lambda(eta) / sigma_I   (universal ratio depends ONLY on eta!)
    # Calibrated to Morel Extended Data Fig. 4b: at 50% power (eta = 0.60), shift in h/m is -1.0 ppb
    # (i.e. -0.50 ppb in alpha)!
    # -------------------------------------------------------------------------
    def inv_mills(eta):
        xc = math.sqrt(2.0) * float(erfinv(1.0 - 2.0 * eta))
        return math.exp(-0.5 * xc**2) / (math.sqrt(2.0 * math.pi) * eta)

    lam_60 = inv_mills(0.60)
    shift_alpha_50pct = -0.50  # ppb in alpha (-1.0 ppb in h/m from Morel Ext. Data Fig. 4b)
    morel_bounds = {}
    print("\n3B. Morel (2020) Bade-Stein universal speckle bound (calibrated to Ext. Data Fig. 4b: -1.0 ppb h/m at eta=0.60):")
    print(f"    Inverse Mills ratio at calibration point eta=0.60: lambda(0.60) = {lam_60:.4f}")
    for eta in [0.95, 0.96, 0.98, 0.99]:
        lam_eta = inv_mills(eta)
        da_ppb = shift_alpha_50pct * (lam_eta / lam_60)
        morel_bounds[eta] = da_ppb
        print(f"    Operating survival eta = {eta:.2f}: lambda = {lam_eta:.4f} -> delta_alpha/alpha = {da_ppb:+.4f} ppb "
              f"(Morel Table 1 correction: +0.039 +/- 0.019 ppb)")
    assert abs(morel_bounds[0.98] - (-0.040)) < 0.005

    # -------------------------------------------------------------------------
    # 3C. Parker (2018) Sec. 3 analytic formula audit, Fig. S4 apodized beam fit,
    #     and exact 2D 5x5 CCD boxcar vs. 2D thermal-trajectory transfer functions
    # -------------------------------------------------------------------------
    # Digitized from Parker (2018) Fig. S4 radial beam profile (normalized I(r)/I(0))
    r_s4 = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]) * 1e-3
    I_s4 = np.array([100.0, 98.5, 93.0, 76.0, 50.0, 26.0, 11.0, 4.0]) / 100.0

    def super_gauss(r, w, p):
        return np.exp(-2.0 * (np.abs(r) / w) ** p)

    def apod_hg(r, w, c2, c4):
        u = (r / w) ** 2
        return np.exp(-2.0 * u) * (1.0 + c2 * u + c4 * u**2)

    popt_sg, _ = curve_fit(super_gauss, r_s4, I_s4, p0=[3.0e-3, 3.0])
    popt_hg, _ = curve_fit(apod_hg, r_s4, I_s4, p0=[2.1e-3, 1.9, 0.4])
    res_hg = I_s4 - apod_hg(r_s4, *popt_hg)
    max_res_hg = float(np.max(np.abs(res_hg)))
    assert max_res_hg < 0.01

    # Audit Parker Sec. 3 p. 22 analytic speckle formula: omitted survival denominator D = 1 - u_c^beta
    w0_eff = math.sqrt(35.0 * lam_Cs / math.pi)  # 3.082 mm (z_R = 35.0 m)
    rI2_pk = -2.44e-9 * 1e12  # -2440 m^-2 (2D Laplacian from Parker p. 23)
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

    print("\n3C. Parker (2018) Fig. S4 fit, Sec. 3 survival denominator, & exact boxcar/thermal transfer functions:")
    print(f"    Fig. S4 Super-Gaussian fit: w = {popt_sg[0]*1e3:.3f} mm, p = {popt_sg[1]:.3f}")
    print(f"    Fig. S4 Apodized HG fit:    w = {popt_hg[0]*1e3:.3f} mm, c2 = {popt_hg[1]:.3f}, c4 = {popt_hg[2]:.3f} "
          f"(max |res| = {max_res_hg*100:.2f}%)")
    print(f"    Parker p. 22 formula (w0={w0_eff*1e3:.3f} mm, Ic/I0=0.85, rI2=-2.44e-9 um^-2):")
    print(f"      sig_c=0.6mm: D={D_06:.3f} (1/D={1/D_06:.2f}x) | printed={pk_pr_06:+.4f} ppb | "
          f"with D (add)={pk_add_06:+.4f} ppb | with D (mult)={pk_mul_06:+.4f} ppb")
    print(f"      sig_c=2.2mm: D={D_22:.3f} (1/D={1/D_22:.2f}x) | printed={pk_pr_22:+.4f} ppb | "
          f"with D (add)={pk_add_22:+.4f} ppb | with D (mult)={pk_mul_22:+.4f} ppb")

    # Exact 2D transfer functions for r_I^(2) = -int q^2 S_I(q) d^2q / (2pi)^2 for Gaussian speckle S_I(q) ~ exp(-q^2 l^2 / 4):
    # (1) 2D square boxcar filter of width L = 5 * 6.25 um = 31.25 um:
    #     |H_box(qx, qy)|^2 = sinc_rad(qx L / 2)^2 * sinc_rad(qy L / 2)^2, where sinc_rad(x) = np.sinc(x / np.pi).
    #     Factorizes cleanly into 1D integrals I0 and I2!
    # (2) 2D isotropic Maxwell-Boltzmann thermal-trajectory time averaging over duration tau with
    #     thermal RMS speed per axis v_th = sqrt(k_B T / m_Cs) (5.00 mm/s at 0.4 uK):
    #     For fixed v_perp, time-averaging filter is sinc_rad(q . v_perp * tau / 2)^2.
    #     Averaging over 1D Gaussian projection v_q ~ N(0, v_th^2):
    #       F_th(q * v_th * tau) = E[ sinc_rad(u * Z / 2)^2 ] = (2 / u^2) * [ sqrt(pi) * u * erf(u/2) / 2? ]
    #     Check exact analytical expectation E[ (sin(a Z)/(a Z))^2 ] for Z ~ N(0, 1) with a = q v_th tau / 2:
    #       Using (sin(a Z)/(a Z))^2 = int_0^1 int_0^1 cos(a Z (s - s')) ds ds':
    #       E[cos(a Z (s - s'))] = exp(-0.5 * a^2 * (s - s')^2)
    #       Int_0^1 int_0^1 exp(-0.5 * a^2 (s - s')^2) ds ds'
    #         = 2 int_0^1 (1 - t) exp(-0.5 a^2 t^2) dt
    #         = (sqrt(2 pi) / a) * erf(a / sqrt(2)) - (2 / a^2) * (1 - exp(-0.5 a^2)) !
    #     Exact, closed-form, zero-warning!
    def boxcar_rI2_atten(l_um, L_um=31.25):
        # Normalized: int_0^inf q^2 exp(-q^2 l^2 / 4) dq / ... in 2D:
        # num = 2 * I2 * I0, den = 2 * I2_0 * I0_0, where
        #   I0 = int_0^inf exp(-q^2 l^2 / 4) sinc_rad(q L / 2)^2 dq
        #   I2 = int_0^inf q^2 exp(-q^2 l^2 / 4) sinc_rad(q L / 2)^2 dq
        # Change variable x = q l / 2 -> q = 2 x / l, q L / 2 = x * (L / l):
        ratio = L_um / l_um
        I0, _ = quad(lambda x: math.exp(-x * x) * (np.sinc(x * ratio / math.pi) ** 2), 0.0, 12.0, limit=200)
        I2, _ = quad(lambda x: (x * x) * math.exp(-x * x) * (np.sinc(x * ratio / math.pi) ** 2), 0.0, 12.0, limit=200)
        I0_0 = 0.5 * math.sqrt(math.pi)
        I2_0 = 0.25 * math.sqrt(math.pi)
        return (I0 * I2) / (I0_0 * I2_0)

    def thermal_rI2_atten(l_um, d_th_um):
        # d_th_um = v_th * tau (in um). Exact Fourier filter: E[sinc_rad(q v_q tau / 2)^2]
        # = (1/tau^2) int_0^tau int_0^tau E[cos(q v_q (t-t'))] dt dt' = 2 int_0^1 (1-s) exp(-0.5 u^2 s^2) ds
        # with u = q d_th = 2 x (d_th / l) where x = q l / 2.
        # 2D radial integral for r_I^(2): int_0^inf x^3 exp(-x^2) F_th(2 x d_th / l) dx / 0.5.
        ratio = d_th_um / l_um

        def F_th(u):
            if u < 1e-5:
                return 1.0 - (u * u) / 12.0 + (u**4) / 120.0
            return (math.sqrt(2.0 * math.pi) / u) * erf(u / math.sqrt(2.0)) - (2.0 / (u * u)) * (1.0 - math.exp(-0.5 * u * u))

        num, _ = quad(lambda x: (x**3) * math.exp(-x * x) * F_th(2.0 * x * ratio), 0.0, 10.0, limit=200)
        return num / 0.5

    kB = 1.380649e-23
    m_Cs_kg = 132.9054519585 * 1.66053906892e-27
    v_th_Cs = math.sqrt(kB * 0.4e-6 / m_Cs_kg)  # ~5.00 mm/s at 0.4 uK
    d_bloch_um = v_th_Cs * 8.0e-3 * 1e6         # ~40.0 um over 8 ms Bloch ramp
    d_bragg_um = v_th_Cs * 109.0e-6 * 1e6       # ~0.545 um over 109 us Bragg pulse

    print(f"    Thermal speed v_th(Cs, 0.4 uK) = {v_th_Cs*1e3:.3f} mm/s "
          f"-> d_Bloch(8ms) = {d_bloch_um:.2f} um, d_Bragg(109us) = {d_bragg_um:.3f} um")
    print(f"    {'l (um)':>7s} | {'T_boxcar(31.25um)':>17s} | {'1/T_box':>8s} | {'T_Bloch(8ms)':>13s} | {'T_Bragg(109us)':>14s}")
    tf_table = {}
    for l_um in [5.0, 10.0, 15.0, 20.0, 30.0, 50.0]:
        tb = boxcar_rI2_atten(l_um, 31.25)
        tbl = thermal_rI2_atten(l_um, d_bloch_um)
        tbr = thermal_rI2_atten(l_um, d_bragg_um)
        tf_table[l_um] = (tb, tbl, tbr)
        print(f"    {l_um:7.1f} | {tb:17.5f} | {1/tb:7.1f}x | {tbl:13.5f} | {tbr:14.5f}")

    # -------------------------------------------------------------------------
    # 3D. Exact 30-state multi-port n=5 Bragg TDSE (Parker 2016 Eq. 98)
    #     and Pulse-4 Bragg extra-recoil speckle channel vs. Morel n=1 Raman
    # -------------------------------------------------------------------------
    # Dimensionless time s = omega_r * t, m in [-12, 17] (30 momentum states |2 m hbar k>),
    # kinetic energies E_m = 4 m (m - n) in units of hbar omega_r (resonance between m=0 and m=n=5),
    # Gaussian pulse V(s) = 2 * Om_wr * exp(-0.5 * (s / s_tau)^2) coupling m <-> m +/- 1.
    f_r_Cs = 2066.3266  # Hz (h / (2 m_Cs lam_Cs^2))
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
        # Find lowest Om_wr giving |t|^2 = |r|^2 (i.e. |psi_n|^2 - |psi_0|^2 = 0)
        return brentq(
            lambda om: abs(solve_bragg_tdse(om, tau_us)[1]) ** 2 - abs(solve_bragg_tdse(om, tau_us)[0]) ** 2,
            6.5, 9.0, xtol=1e-5,
        )

    om_pi2_14p5 = find_om_pi2(14.5)
    tau_zero = 17.0  # exact parasitic n_p=1 minimum (|p_1|^2 = 8.3e-5, 6*tau = 102 us)
    om_pi2_zero = find_om_pi2(tau_zero)
    _, _, p1_z = solve_bragg_tdse(om_pi2_zero, tau_zero)
    p1_sq_zero = abs(p1_z) ** 2

    tau_magic = 109.0 / 6.0  # 6*tau = 109 us (Parker 2016/2018 nominal full pulse width)
    om_pi2_magic = find_om_pi2(tau_magic)
    t_m, r_m, p1_m = solve_bragg_tdse(om_pi2_magic, tau_magic)
    p1_sq_magic = abs(p1_m) ** 2

    assert abs(om_pi2_14p5 - 7.806) < 0.02, f"Parker 2016 benchmark mismatch: {om_pi2_14p5}"
    assert p1_sq_zero < 1e-4

    # Tabulate exact W_4(u) = 2 |t(u)| |r(u)| for u = I / I_{pi/2} in [0.0, 1.30]
    u_tab = np.linspace(0.0, 1.30, 66)
    W_tab = np.zeros_like(u_tab)
    for k_i, u_val in enumerate(u_tab):
        if u_val == 0.0:
            W_tab[k_i] = 0.0
        else:
            t_a, r_a, _ = solve_bragg_tdse(u_val * om_pi2_magic, tau_magic)
            W_tab[k_i] = 2.0 * abs(t_a) * abs(r_a)
    dW_du_tab = np.gradient(W_tab, u_tab)
    dlnW_dlnu_tab = u_tab * dW_du_tab / np.maximum(W_tab, 1e-12)

    slope_100 = float(np.interp(1.00, u_tab, dlnW_dlnu_tab))
    slope_102 = float(np.interp(1.02, u_tab, dlnW_dlnu_tab))
    slope_105 = float(np.interp(1.05, u_tab, dlnW_dlnu_tab))
    # Compare with Morel's n=1 two-photon Raman pi/2 pulse: W_R(u) = sin(pi u / 2) -> dlnW/dlnu = (pi u / 2) cot(pi u / 2)
    slope_raman_102 = (0.5 * math.pi * 1.02) / math.tan(0.5 * math.pi * 1.02)
    ratio_bragg_raman = slope_102 / slope_raman_102

    print("\n3D. Exact 30-state multi-port n=5 Bragg TDSE (Pulse-4 extra-recoil speckle channel):")
    print(f"    Benchmark (Parker 2016 Fig. 3, tau=14.5us): Omega_(pi/2) = {om_pi2_14p5:.3f} w_r (published: 7.81 w_r)")
    print(f"    Parasitic n_p=1 zero (tau=17.0us, 6tau=102us): Omega_(pi/2) = {om_pi2_zero:.3f} w_r, |p_1|^2 = {p1_sq_zero:.2e}")
    print(f"    Nominal 109us width  (tau=18.2us, 6tau=109us): Omega_(pi/2) = {om_pi2_magic:.3f} w_r, |p_1|^2 = {p1_sq_magic:.2e}")
    print(f"    d(ln W4)/d(ln I) at I/I_(pi/2) = 1.00, 1.02, 1.05: {slope_100:+.3f}, {slope_102:+.3f}, {slope_105:+.3f}")
    print(f"    Compare Morel n=1 Raman at 1.02 I_(pi/2):          {slope_raman_102:+.4f} ({ratio_bragg_raman:.1f}x weaker)")

    # Integrate exact S4 = <u W4'(u)> / <W4(u)> over Parker's apodized Fig. S4 beam
    # with Bloch (I > 0.85 I_0) + 3 prior Bragg pulses (W^3) pre-selection!
    rs = np.linspace(0.0, 5.0e-3, 4001)
    I_bg = apod_hg(rs, *popt_hg)
    f_B = 125.0 / (2.0 * 130.0)   # 0.4808
    f_4 = 0.5000                  # exact linear-in-T Pulse-4 slope weight

    # Compute Bloch step sensitivity S_Bloch on apodized beam for sig_c = 2.2 mm (at I_c/I_0 = 0.85)
    # Using numerical smooth edge eps=0.005 (converges to exact delta-function boundary integral)
    sc_22 = 2.2e-3
    rw_22 = rs * np.exp(-0.5 * (rs / sc_22) ** 2)
    idx_edge = int(np.argmin(np.abs(I_bg - 0.85)))
    r_edge = rs[idx_edge]
    dI_dr_edge = abs(float(np.gradient(I_bg, rs)[idx_edge]))
    # Exact S_Bloch = int I delta(I - 0.85) r exp(-r^2/2sc^2) dr / int_{I>0.85} r exp(-r^2/2sc^2) dr
    #               = (0.85 * r_edge * exp(-r_edge^2/(2sc^2)) / |dI/dr|_edge) / int_{r<r_edge} r exp(...) dr
    num_SB = 0.85 * r_edge * math.exp(-0.5 * (r_edge / sc_22) ** 2) / dI_dr_edge
    den_SB = float(np.trapezoid(rw_22[rs <= r_edge], rs[rs <= r_edge]))
    S_Bloch_apod22 = num_SB / den_SB

    S4_table = {}
    print(f"    Apodized Fig. S4 Bloch sensitivity (sig_c=2.2mm, Ic/I0=0.85): S_Bloch = {S_Bloch_apod22:+.3f}")
    print(f"    Pulse-4 Bragg sensitivity S4 (negative S4 => POSITIVE delta_alpha/alpha > 0):")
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

    # Bound vs. sub-filter window under Parker's filtered CCD limit |rI2_filt| <= 2.44e-9 um^-2
    print(f"    CCD-constrained Pulse-4 Bragg vs. Bloch shifts (I0/I_(pi/2)=1.10, sig_c=2.2mm, S4={S4_table[(2.2,1.10)]:+.3f}):")
    print(f"    {'l (um)':>7s} | {'sig_I_max':>10s} | {'da_Bragg4 (ppb)':>15s} | {'da_Bloch (ppb)':>14s} | {'da_net (ppb)':>12s}")
    bragg_bounds = {}
    for l_um in [5.0, 10.0, 15.0, 20.0, 30.0]:
        tb, tbl, tbr = tf_table[l_um]
        rI2_true_mag = (2.44e-9 * 1e12) / tb  # m^-2
        sig_I_max = math.sqrt(rI2_true_mag * (l_um * 1e-6) ** 2 / 4.0)
        base_ppb = (rI2_true_mag / (4.0 * k_Cs**2)) * 1e9
        da_bragg4 = f_4 * base_ppb * tbr * (-S4_table[(2.2, 1.10)])
        da_bloch = -f_B * base_ppb * tbl * S_Bloch_apod22
        da_net = da_bragg4 + da_bloch
        bragg_bounds[l_um] = (sig_I_max, da_bragg4, da_bloch, da_net)
        print(f"    {l_um:7.1f} | {sig_I_max*100:9.3f}% | {da_bragg4:+15.4f} | {da_bloch:+14.4f} | {da_net:+12.4f}")

    assert bragg_bounds[15.0][1] < 0.05  # <= 0.047 ppb for l >= 15 um
    assert bragg_bounds[5.0][1] > 0.80   # ~0.98 ppb gross at l = 5 um

    return {
        "err_ibp_max": max(err_p1, err_pI, err_bloch, err_bragg),
        "morel_eta98_ppb": morel_bounds[0.98],
        "morel_eta96_ppb": morel_bounds[0.96],
        "morel_eta99_ppb": morel_bounds[0.99],
        "om_pi2_14p5": om_pi2_14p5,
        "om_pi2_magic": om_pi2_magic,
        "ratio_bragg_raman": ratio_bragg_raman,
        "S4_22_110": S4_table[(2.2, 1.10)],
        "da_bragg4_15um": bragg_bounds[15.0][1],
        "da_bragg4_5um": bragg_bounds[5.0][1],
        "da_net_5um": bragg_bounds[5.0][3],
    }


# =============================================================================
# MODULE 4: EXACT WANNIER-STARK FLOQUET MULTI-BAND BLOCH TDSE AUDIT
# =============================================================================
def run_module_4() -> dict:
    print("\n" + "=" * 78)
    print("MODULE 4: EXACT WANNIER-STARK FLOQUET MULTI-BAND BLOCH TDSE AUDIT")
    print("=" * 78)

    # Exact 1-period open-boundary Wannier-Stark Floquet operator F = S U_1
    # In the lattice frame (accelerated by a_B = 2 v_r / tau_osc), quasimomentum sweeps q: 0 -> 2
    # in dimensionless time s_osc = omega_r * tau_osc:
    #   H(q) = diag((q + 2 m)^2) + (U0 / 4) * T_mat   (in units of E_r = hbar omega_r,
    #   since V(z) = (U0/2) cos(2 k z) = (U0/4)(e^{i 2 k z} + e^{-i 2 k z}), peak-to-peak depth U0).
    # Wait: check Mathieu convention! V(z) = (U0/2) cos(2kz) has peak-to-peak depth U0 and average 0
    # (or U0 sin^2(kz) = U0/2 - (U0/2) cos(2kz), shifted by +U0/2).
    # In the physical optical lattice V(z) = U0 * sin^2(k z) = U0/2 - (U0/2) cos(2 k z) (blue-detuned,
    # atoms reside at intensity minima V=0, so the ground-band energy scales as E_0(U0) ~ sqrt(U0) - 1/4,
    # NOT -U0/2 + sqrt(U0)!):
    #   H_phys(q) = diag((q + 2 m)^2 + U0 / 2) - (U0 / 4) * T_mat.
    # Let's verify BOTH:
    #   - Parker (2018) uses blue-detuned lattice + AC-Stark compensation beam (Sec. 6):
    #     intensity-dependent ground-band energy in blue-detuned lattice is E_0(U0) = E_Mathieu(U0) + U0/2
    #     (zero-point energy ~ sqrt(U0) E_r, matching Parker Sec. 6's ~160 rad and Morel Eq. 5's sqrt(U0) E_r!).
    #   - Check! For V(z) = U0 sin^2(kz) = (U0/2) - (U0/2) cos(2kz):
    #     For large U0, harmonic approximation near z=0: V(z) ~ U0 k^2 z^2 -> omega_ho = 2 sqrt(U0) omega_r
    #     -> zero-point energy E_0 = (1/2) hbar omega_ho = sqrt(U0) E_r!
    #     Morel (2020) Methods Eq. (5): E_0(U0) = sqrt(U0) E_r (tight-binding / harmonic)!
    #     Wait: exact perturbation expansion of Mathieu eigenvalue a_0(U0/4) + U0/2 is:
    #       E_0(U0) = sqrt(U0) - 1/4 - 1/(16 sqrt(U0)) + ... (i.e. -0.25 to -0.26 E_r below sqrt(U0)!)
    #     YES!! That's the EXACT -0.26 E_r offset between exact Mathieu and Morel Eq. (5)!!
    def ws_floquet_solve(U0_Er, s_osc, N_bo, M_trunc=22, n_steps=160):
        ms = np.arange(-M_trunc, M_trunc + 1, dtype=float)
        Nm = len(ms)
        T_mat = np.diag(np.ones(Nm - 1), 1) + np.diag(np.ones(Nm - 1), -1)
        Tv_evals, Tv = np.linalg.eigh(T_mat)
        TvT = Tv.T
        ds = s_osc / n_steps
        # V = U0/2 - (U0/4) T_mat
        U_V = np.exp(-1j * (0.5 * U0_Er - 0.25 * U0_Er * Tv_evals) * ds)

        U1 = np.eye(Nm, dtype=complex)
        for step in range(n_steps):
            q_mid = 2.0 * (step + 0.5) / n_steps
            U_K_half = np.exp(-1j * ((q_mid + 2.0 * ms) ** 2) * (0.5 * ds))
            U1 = U_K_half[:, None] * U1
            U1 = Tv @ (U_V[:, None] * (TvT @ U1))
            U1 = U_K_half[:, None] * U1

        # Open-boundary shift operator S: (S v)[i] = v[i-1] (absorbs tunneled continuum edge at +M_trunc)
        S = np.zeros((Nm, Nm), dtype=complex)
        for i in range(1, Nm):
            S[i, i - 1] = 1.0
        F = S @ U1

        # Ground Bloch state at q = 0
        H0 = np.diag((2.0 * ms) ** 2 + 0.5 * U0_Er) - 0.25 * U0_Er * T_mat
        e0_vals, e0_vecs = np.linalg.eigh(H0)
        psi0 = e0_vecs[:, 0]

        evals, evecs = np.linalg.eig(F)
        # Select the Wannier-Stark eigenstate with maximal overlap with the ground Bloch state
        ovlps = np.abs(psi0.conj() @ evecs) ** 2
        idx_ws = int(np.argmax(ovlps))
        lam_ws = evals[idx_ws]
        P1 = abs(lam_ws) ** 2
        PN = P1**N_bo
        # Unwrapped Floquet phase per period relative to -E_0(U0) * s_osc
        # Exact adiabatic band-averaged energy <E_0(q)> over q in [0, 2]
        qs_avg = np.linspace(0.0, 2.0, 17)[:-1] + 1.0 / 16.0
        E0_band_avg = 0.0
        for q in qs_avg:
            Hq = np.diag((q + 2.0 * ms) ** 2 + 0.5 * U0_Er) - 0.25 * U0_Er * T_mat
            E0_band_avg += np.linalg.eigvalsh(Hq)[0]
        E0_band_avg /= len(qs_avg)
        phi_adiab_1 = -E0_band_avg * s_osc
        # Unwrap arg(lam_ws) near phi_adiab_1
        dphi = (np.angle(lam_ws) - phi_adiab_1 + math.pi) % (2.0 * math.pi) - math.pi
        phi_ws_1 = phi_adiab_1 + dphi
        return P1, PN, N_bo * phi_ws_1, N_bo * phi_adiab_1, E0_band_avg

    # 4A. Parker (2018) Cs: N=125, tau_B = 8 ms -> tau_osc = 64 us, omega_r = 2 pi * 2066.33 Hz -> s_osc = 0.8309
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

    # Bound on linear-in-T vertical-gradient Bloch light shift in Parker (2018):
    # At the Bloch pulse (t_B = T + T1'), the two arms of BOTH upper and lower interferometers
    # are separated by dz_arm = 2 n v_r T (35.2 mm/s * T), while the upper and lower centers are
    # separated by dz_UL = 2 n v_r T1' (~0.18 mm for T1'=5 ms).
    # In Phi = Phi_U - Phi_L, the uniform vertical gradient d(ln I)/dz cancels identically for
    # balanced lattices; only (i) beam curvature d^2(ln I)/dz^2 * dz_UL = (2/z_R^2) * dz_UL and
    # (ii) a fractional lattice imbalance eps_imb (conservatively 10%) times |d(ln I)/dz| = 2 z / z_R^2
    # (at z = 0.30 m, z_R = 35.0 m -> |d(ln I)/dz| = 4.90e-4 m^-1) survive!
    vr_Cs_f = 3.5225e-3
    z_R_pk = 35.0  # m (Parker 2018 Supp. Sec. 3, apodized beam)
    dlnI_dz_pk = 2.0 * 0.30 / (z_R_pk**2)  # 4.90e-4 m^-1 at z = 0.30 m
    eps_imb_pk = 0.10  # conservative 10% upper/lower Bloch lattice intensity mismatch
    phi0_per_T_pk = 16.0 * 5.0 * 130.0 * wr_Cs
    dphi_adiab_10 = -0.5 * math.sqrt(10.0) * 125.0 * s_osc_pk  # -164.2 rad (Parker Sec. 6 ~160 rad)
    da_bloch_ls_pk_unbal = 0.5 * (abs(pk_ws[10.0][3]) * dlnI_dz_pk * (2.0 * 5.0 * vr_Cs_f)) / phi0_per_T_pk * 1e9
    da_bloch_ls_pk_ppb = eps_imb_pk * da_bloch_ls_pk_unbal
    da_bloch_curv_pk_ppb = 0.5 * (abs(pk_ws[10.0][3]) * (2.0 / z_R_pk**2) * (2.0 * 5.0 * vr_Cs_f * 0.005) * (2.0 * 5.0 * vr_Cs_f)) / phi0_per_T_pk * 1e9
    print(f"    Adiabatic estimate at U0=10Er: {dphi_adiab_10:+.2f} rad vs. exact Floquet: {pk_ws[10.0][3]:+.2f} rad "
          f"({(abs(pk_ws[10.0][3])/abs(dphi_adiab_10)-1)*100:+.1f}% non-adiabatic)")
    print(f"    Vertical-gradient Bloch light shift (z_R=35m, z=0.3m, |dlnI/dz|={dlnI_dz_pk:.2e}/m):")
    print(f"      single-IF: {da_bloch_ls_pk_unbal:.5f} ppb | conjugate 10%-imbalance bound: {da_bloch_ls_pk_ppb:.5f} ppb | "
          f"curvature term: {da_bloch_curv_pk_ppb:.2e} ppb (<0.003 ppb)")

    # 4B. Morel (2020) Rb: N=500, tau_B = 6 ms -> tau_osc = 12 us, omega_r = 2 pi * 3771.07 Hz -> s_osc = 0.2843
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

    # Compare Morel Eq. (5) tight-binding d(phi)/d(ln U0) = -0.5 * sqrt(U0) * N * s_osc at U0 = 44 Er
    dphi_tb_morel = -0.5 * math.sqrt(44.0) * 500.0 * s_osc_mr
    # In Morel (2020), w0 = 4.9 mm, lam = 780.24 nm -> z_R = pi w0^2 / lam = 96.7 m!
    # At |z| <= 0.30 m, |d(ln I)/dz| = 2 z / z_R^2 = 6.42e-5 m^-1.
    # Differential position across Bloch pulse is Raman wavepacket separation dz_R = 2 v_r T_R (T_R = 20 ms -> 0.235 mm).
    vr_Rb_f = 5.8845e-3
    z_R_mr = math.pi * (4.9e-3) ** 2 / 780.2412e-9  # 96.67 m
    dlnI_dz_mr = 2.0 * 0.30 / (z_R_mr**2)           # 6.42e-5 m^-1
    dphi_diff_mr = abs(mr_ws[44.0][3] - dphi_tb_morel) * dlnI_dz_mr * (2.0 * vr_Rb_f * 0.020)
    phi_recoil_mr = 4.0 * 500.0 * (2.0 * wr_Rb) * 0.020  # 8 N_B wr T_R
    da_tb_mr_ppb = 0.5 * (dphi_diff_mr / phi_recoil_mr) * 1e9
    da_full_mr_ppb = 0.5 * (abs(mr_ws[44.0][3]) * dlnI_dz_mr * (2.0 * vr_Rb_f * 0.020) / phi_recoil_mr) * 1e9
    print(f"    Morel Eq. (5) tight-binding dphi/d(lnU0) at 44Er = {dphi_tb_morel:+.2f} rad vs exact = {mr_ws[44.0][3]:+.2f} rad")
    print(f"    Exact Mathieu - sqrt(U0) ground-band offset:       {mr_ws[44.0][5]:+.4f} E_r")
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
    assert abs(r3["morel_eta96_ppb"]) < 0.08
    assert r3["da_bragg4_15um"] < 0.05
    assert r4["da_bloch_ls_pk_ppb"] < 0.003
    assert r4["da_tb_mr_ppb"] < 0.002

    print(f"  [PASS] Exact correlated Cs-18 vs Rb-20 mismatch:   {r1['sigma_corr']:.3f} sigma ({r1['frac_alpha']*1e9:+.4f} ppb in alpha)")
    print(f"  [PASS] Post-2024 AHHN24+Volkov24 a_e tensions:     {r1['s_rb_cons']:+.2f}s (Rb-20), {r1['s_cs_cons']:+.2f}s (Cs-18)")
    print(f"  [PASS] Parker Supp. Sec. 3 & 4A printed errors & 60-digit finite-c cancellation verified")
    print(f"  [PASS] Non-perturbative IBP speckle theorem, Morel <=0.073 ppb bound, & n=5 Bragg TDSE verified")
    print(f"  [PASS] Wannier-Stark Floquet Bloch TDSE bounds (<0.003 ppb Cs, <0.002 ppb Rb) verified")
    print(f"\nALL ASSERTIONS PASSED (wall-clock runtime: {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
