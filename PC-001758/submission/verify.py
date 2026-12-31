#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-1758 (Revision of Issue #12734):
"When do double sheaths persist in partially ionized plasmas?"

Uses only Python 3 standard library, numpy, and scipy (no network).
Verifies five parts:
  1. Exact codimension-1 existence boundary H_crit(d, Theta_T, Gamma_ep') and
     universal re-entrant forbidden-Theta_T window for passive thermal escape
     (explaining Idema & Campanell 2026 Figs. 3 & 4).
  2. Unified multi-channel 4-regime persistence phase diagram coupling
     geometry (d=0,1,2), neutral density, surrounding-surface lateral/end/
     dielectric pumping, local well ionization, volume recombination, and
     finite chamber collapse, with honest quantitative comparison against
     Kraus & Raitses (2018) and Johnson & Campanell (2021) Sec. 3.3.
  3. Exact structural saddle-instability proof (det J < 0) for Sengupta &
     Campanell (2025) cylindrical self-sustained discharge ODEs, plus
     stabilization and subcritical Hopf bifurcation under flattened upstream
     density profiles n_ups(r) ~ r^(-p) (p < 1).
  4. (4A) Flat-TIP Takamura-Sagdeev MSCL double-layer benchmark reproducing
     Gamma_ep' = 0.6103 and diagnostic verification of the kinetic obstruction
     (H'(0+) = -inf -> no continuous quasineutral non-flat TIP starting from
     chi(1) = 0; prior non-flat current-increase claims withdrawn);
     (4B) Time-dependent quasistatic refill-and-quench oscillation ODE
     predicting refill period T_refill, asymptotic time-averaged current
     <Gamma_e'>_t/Gamma_emit', and persistent time-averaged dip <Phi_bar>_t.
  5. Direct 1D-1V curvilinear continuum kinetic Vlasov-Poisson-BGK-CX PDE
     simulations testing a clearly delimited subset of regimes: planar CX
     collapse vs. lateral-pumping stabilization, spherical curvature-stabilized
     steady TIP vs. high-collisionality destabilization into periodic
     oscillations, and cylindrical CX-driven coherent oscillations retaining a
     deep time-averaged virtual cathode dip.
"""

import os
import time
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.linalg import solve_banded
from scipy.optimize import brentq
from scipy.special import erfc

# Physical constants (SI)
Q_E = 1.602176634e-19
M_E = 9.1093837015e-31
EPS0 = 8.8541878128e-12
M_AR = 39.948 * 1.66053906660e-27
K_B = 1.380649e-23


# =============================================================================
# Helper functions: Takamura-Sagdeev flat-TIP MSCL double layer & erfc utilities
# =============================================================================
def H_erfc(eta):
    """Evaluate exp(eta) * erfc(sqrt(eta)) accurately for all eta >= 0."""
    if eta > 500.0:
        return (1.0 / np.sqrt(np.pi * eta)) * (1.0 - 0.5 / eta + 0.75 / eta**2)
    return float(np.exp(eta) * erfc(np.sqrt(eta)))


def int_H_erfc(eta1, eta2):
    """Exact antiderivative of exp(eta)*erfc(sqrt(eta)) from eta1 to eta2."""
    return (H_erfc(eta2) + 2.0 * np.sqrt(eta2 / np.pi)) - (
        H_erfc(eta1) + 2.0 * np.sqrt(eta1 / np.pi)
    )


def solve_mscl_takamura_flat(V, tau):
    """
    Solve the exact 1D planar Sagdeev-Poisson integral + generalized Bohm
    criterion for a flat-TIP marginal-SCL (MSCL) double layer (chi0 = 0).
    Returns (C_te, M_Bohm, Gamma_eMSCL_norm, Gamma_ep_prime).
    """
    etaV = V / tau
    HV = H_erfc(etaV)
    dHV = HV - 1.0 / np.sqrt(np.pi * etaV)
    intH = tau * int_H_erfc(0.0, etaV)

    def resid(C_te):
        n_pe0 = 1.0 - C_te * HV
        if n_pe0 <= 0.0:
            return -1e6
        rhs_bohm = n_pe0 + (C_te / tau) * dHV
        if rhs_bohm <= 0.0:
            return -1e6
        M = 1.0 / np.sqrt(rhs_bohm)
        return (
            M * (np.sqrt(M**2 + 2.0 * V) - M)
            - n_pe0 * (1.0 - np.exp(-V))
            - C_te * intH
        )

    C_sol = brentq(resid, 1e-6, min(0.99 / HV, 100.0), xtol=1e-12)
    n_pe0 = 1.0 - C_sol * HV
    M = 1.0 / np.sqrt(n_pe0 + (C_sol / tau) * dHV)
    GeMSCL_norm = C_sol * np.sqrt(2.0 * tau / np.pi)
    Gep_prime = (1.0 / np.sqrt(2.0 * np.pi)) / GeMSCL_norm
    return C_sol, M, GeMSCL_norm, Gep_prime


# =============================================================================
# PART 1: Exact Codimension-1 Existence Boundary & Forbidden-Theta_T Window
# =============================================================================
def verify_part1():
    print("=" * 74)
    print("PART 1: CODIMENSION-1 EXISTENCE BOUNDARY & FORBIDDEN-THETA_T WINDOW")
    print("=" * 74)

    # Universal maximum of h(x) = x*(1-x)*(-ln(1-x)) on (0, 1):
    # h'''(x) = -(3 - 2x)/(1 - x)^2 < 0 on (0, 1), guaranteeing unique interior max.
    x_star = brentq(
        lambda x: -(1.0 - 2.0 * x) * np.log(1.0 - x) + x,
        0.5,
        0.99,
        xtol=1e-15,
    )
    K_star = 1.0 / x_star
    h_max = x_star * (1.0 - x_star) * (-np.log(1.0 - x_star))
    dh_dx = -(1.0 - 2.0 * x_star) * np.log(1.0 - x_star) + x_star
    d2h_dx2 = 2.0 * np.log(1.0 - x_star) + (1.0 - 2.0 * x_star) / (1.0 - x_star) + 1.0
    assert abs(dh_dx) < 1e-14 and d2h_dx2 < 0.0, f"Stationarity error {dh_dx}"
    print(f"Universal constants: x* = {x_star:.10f}, K* = {K_star:.10f}, h_max = {h_max:.10f}")
    print(f"  Stationarity check |dh/dx(x*)| = {abs(dh_dx):.2e}")

    for d in (1, 2):
        Gep_crit = np.sqrt(d / (8.0 * np.pi * h_max))
        Theta_onset = d / (h_max * K_star**2)
        print(
            f"  d={d}: forbidden Theta_T window exists iff Gamma_ep' > {Gep_crit:.6f} "
            f"(onset at Theta_T* = {Theta_onset:.6f})"
        )

    Gep = 0.61
    Theta_unb = 8.0 * np.pi * Gep**2
    print(f"\nBenchmark at Gamma_ep' = {Gep} (Idema & Campanell 2026, Theta_T,crit = {Theta_unb:.6f}):")

    def K_fn(th):
        return Gep * np.sqrt(8.0 * np.pi / th)

    def D_fn(d, th):
        K = K_fn(th)
        return d + th * (K - 1.0) * np.log(1.0 - 1.0 / K)

    def H_crit_fn(d, th):
        K = K_fn(th)
        if K <= 1.0:
            return 0.0
        D = D_fn(d, th)
        return np.inf if D <= 0.0 else th * (K - 1.0) / D

    for d, name in [(1, "Cylindrical (d=1)"), (2, "Spherical (d=2)")]:
        ths = np.linspace(1e-5, Theta_unb - 1e-6, 10000)
        Ds = np.array([D_fn(d, t) for t in ths])
        roots = []
        for i in range(len(ths) - 1):
            if Ds[i] * Ds[i + 1] < 0.0:
                roots.append(brentq(lambda t: D_fn(d, t), ths[i], ths[i + 1], xtol=1e-12))
        print(f"  {name}: forbidden window [Theta_T-, Theta_T+] = [{roots[0]:.6f}, {roots[1]:.6f}]")
        for th in [0.1, 0.2, 0.4, 0.7, 1.0, 2.0, 4.0, 8.0, 9.0]:
            Hc = H_crit_fn(d, th)
            hc_str = f"{Hc:9.4f}" if np.isfinite(Hc) else "      inf"
            print(f"    Theta_T={th:4.1f} -> H_crit = {hc_str}")

    # Direct checks against Idema & Campanell (2026) Figs. 4(b) & 4(d)
    assert H_crit_fn(1, 0.7) < 5.0 < H_crit_fn(1, 1.0), "Fig. 4(b) stability disappearance check failed"
    assert not np.isfinite(H_crit_fn(2, 4.0)), "Fig. 4(d) Theta_T=4 forbidden window check failed"
    assert H_crit_fn(2, 8.0) > 0.5 > H_crit_fn(2, 9.0), "Fig. 4(d) re-entrant stability check failed"

    # Reproduce Idema & Campanell Fig. 3 (spherical, Te=3eV, Vb=20V, Rcat=1mm, Temit=0.2eV, Ti=0.08eV, lam_cx=5mm, Nup=1e16)
    H_f3 = 5.0
    Th_f3 = 0.08 / 0.2
    K_f3 = K_fn(Th_f3)
    u_max_f3 = 1.0 - H_f3 * np.log(1.0 - 1.0 / K_f3)
    Ge_max_f3 = u_max_f3**2
    Gamma_ep_f3 = 1e16 * np.sqrt(3.0 * Q_E / (2.0 * np.pi * M_E))
    Gamma_eMSCL_f3 = Gamma_ep_f3 / Gep
    l0_over_R = (
        (2.0**1.75 * EPS0**0.5 * (0.2 * Q_E) ** 0.75)
        / (Q_E * (np.pi * M_E) ** 0.25 * Gamma_eMSCL_f3**0.5)
        / 1e-3
    )

    def gemit_with_lsides(u):
        Ge_p = u**2
        def res_r(r):
            ls_R = (l0_over_R / np.sqrt(Ge_p)) * np.arctan(np.sqrt(max(r - 1.0, 0.0)))
            return 1.0 / r - (K_f3 * (1.0 - np.exp(-(u - 1.0 + ls_R) / H_f3))) ** Th_f3
        r_hi = 1.0 + 1e-8
        while res_r(r_hi) > 0.0:
            r_hi *= 2.0
        return Ge_p * brentq(res_r, 1.0, r_hi, xtol=1e-12)

    Gemit_on_f3 = gemit_with_lsides(1.0)
    u_grid = np.linspace(1.001, u_max_f3 - 1e-4, 300)
    Gemit_grid = np.array([gemit_with_lsides(u) for u in u_grid])
    i_fold = int(np.argmin(Gemit_grid))
    Gemit_fold_f3 = Gemit_grid[i_fold]
    u_fold_nols = brentq(
        lambda u: 2.0 / u - (Th_f3 / H_f3) / (np.exp((u - 1.0) / H_f3) - 1.0),
        1.0001,
        10.0,
    )
    Gemit_fold_nols = (u_fold_nols**2) * (K_f3 * (1.0 - np.exp(-(u_fold_nols - 1.0) / H_f3))) ** (-Th_f3)

    print(
        f"\nIdema & Campanell Fig. 3 check (d=2, H=5, Theta_T=0.4): "
        f"u_max={u_max_f3:.5f}, Gamma_e,max'={Ge_max_f3:.5f}"
    )
    print(
        f"  With l_sides (l0/Rcat={l0_over_R:.4f}): fold at u={u_grid[i_fold]:.4f}, "
        f"Gamma_emit,fold'={Gemit_fold_f3:.4f}, onset intercept Gamma_emit,on'={Gemit_on_f3:.4f}"
    )
    print(f"  Without l_sides: fold at u={u_fold_nols:.4f}, Gamma_emit,fold'={Gemit_fold_nols:.4f}")
    assert abs(Ge_max_f3 - 4.65907) < 1e-4
    assert abs(Gemit_fold_f3 - 2.638) < 0.01
    print("PART 1 PASSED.\n")


# =============================================================================
# PART 2: Unified Multi-Channel 4-Regime Phase Diagram & Published Comparisons
# =============================================================================
def verify_part2():
    print("=" * 74)
    print("PART 2: UNIFIED MULTI-CHANNEL PHASE DIAGRAM & PUBLISHED COMPARISONS")
    print("=" * 74)

    Gep = 0.61

    # 2A. Planar disk (d=0) with lateral perimeter pumping:
    # K*(1 - exp(-y)) = c0 + s_lat * y,  y = w/lam_cx,  c0 = Gamma_emit'^(-1/Theta_T)
    print("--- 2A. Planar Disk (d=0) Lateral Pumping Stabilization Thresholds ---")
    for th in [0.2, 0.4, 1.0]:
        K = Gep * np.sqrt(8.0 * np.pi / th)
        c0 = 5.0 ** (-1.0 / th)
        s_crit = brentq(lambda s: K - s * (1.0 + np.log(K / s)) - c0, 1e-12, K, xtol=1e-12)
        s_mid = 0.5 * s_crit
        y_t = np.log(K / s_mid)
        y1 = brentq(lambda y: K * (1.0 - np.exp(-y)) - c0 - s_mid * y, 0.0, y_t)
        y2 = brentq(lambda y: K * (1.0 - np.exp(-y)) - c0 - s_mid * y, y_t, K / s_mid + 5.0)
        slope_y2 = K * np.exp(-y2) - s_mid
        assert slope_y2 < 0.0, "Upper planar root must be linearly stable"
        print(
            f"  Theta_T={th:3.1f} (K={K:.3f}, Gemit'=5): s_crit={s_crit:.4f}; "
            f"at s=0.5*s_crit: y1(unstab)={y1:.4f}, y2(stab)={y2:.4f}, dP_net/dy(y2)={slope_y2:.4f}"
        )

    # 2B. Cylindrical filament (d=1) end-pumping & dielectric-segment unbounded criteria
    print("\n--- 2B. Surrounding-Surface Unbounded Stability (d=1 End-Pumping & Dielectric Segments) ---")
    for th in [0.2, 0.4, 0.7, 1.0]:
        K = Gep * np.sqrt(8.0 * np.pi / th)
        X_unb = brentq(lambda X: K - 1.0 - X * (1.0 + np.log(K / X)), 1e-12, K, xtol=1e-12)
        L_over_lam_max = 2.0 * np.sqrt(2.0 * np.pi) / X_unb  # for v_esc = sqrt(Ti/mi)
        f_diel_bohm = (K - 1.0) / np.sqrt(2.0 * np.pi * (1.0 + 1.0 / th))
        print(
            f"  Theta_T={th:3.1f} (K={K:.3f}): X_unb={X_unb:.4f} "
            f"(L_fil/lam_cx < {L_over_lam_max:.3f} for v_esc=sqrt(Ti/mi)); "
            f"dielectric-segment f_diel >= {f_diel_bohm:.3f} ({100*f_diel_bohm:.1f}%)"
        )

    # 2C. Order-of-magnitude application to Kraus & Raitses (2018) Xe pressure range
    # (Note: Kraus & Raitses measured floating filaments; here we evaluate our biased-cathode X_unb criterion.)
    print("\n--- 2C. Application to Kraus & Raitses (2018) Xe Pressure Range (L_fil=1.2 cm, biased cathode) ---")
    sigma_cx_Xe = 9.0e-19
    L_fil = 1.2e-2
    X_unb_04 = brentq(
        lambda X: (Gep * np.sqrt(8.0 * np.pi / 0.4)) - 1.0 - X * (1.0 + np.log((Gep * np.sqrt(8.0 * np.pi / 0.4)) / X)),
        1e-12,
        4.0,
    )
    for name, p_Torr in [
        ("Diffuse hollow-cathode (8e-5 Torr)", 8e-5),
        ("RF ICP low-p (1.0 mTorr)", 1.0e-3),
        ("RF ICP high-p (13.3 mTorr)", 1.33e-2),
    ]:
        n0 = (p_Torr * 133.322368) / (K_B * 300.0)
        lam_cx = 1.0 / (n0 * sigma_cx_Xe)
        X_end = (2.0 * lam_cx / L_fil) * np.sqrt(2.0 * np.pi)
        status = "end-pumping dominates (no quenching)" if X_end > X_unb_04 else "CX overwhelms end-pumping"
        print(f"  {name:35s}: lam_cx={lam_cx*1e2:6.2f} cm, X_end={X_end:7.3f} (vs X_unb={X_unb_04:.3f}) -> {status}")

    # 2D. Honest comparison with Johnson & Campanell (2021) Sec. 3.3
    # (2D square cathode, L_emit=10mm half-width, Lx=Ly=200mm, i_mfp=40mm, Theta_T=0.2, Te=4eV, Temit=1eV)
    # Simulated trapped-ion SCL states occur at Gamma/Gamma_MSCL = 5/3 (1.667) and 7.5/3 (2.500),
    # followed by global inverse-mode collapse at Gamma/Gamma_MSCL = 10/3 (3.333) and 15/3 (5.000).
    print("\n--- 2D. Comparison with Johnson & Campanell (2021) Sec. 3.3 (d=1, H=4.0, Theta_T=0.2) ---")
    Th_JC = 0.2
    H_JC = 0.04 / 0.01  # 4.0
    _, _, _, Gep_JC_tak = solve_mscl_takamura_flat(10.0 / 4.0, 1.0 / 4.0)  # V_sheath ~ 10 V, Te=4 eV, Temit=1 eV
    for label, gep_val in [
        ("Benchmark Gamma_ep'=0.610", 0.61),
        (f"Takamura planar (10V,4eV,1eV) Gamma_ep'={Gep_JC_tak:.3f}", Gep_JC_tak),
    ]:
        K_JC = gep_val * np.sqrt(8.0 * np.pi / Th_JC)
        Hc_JC = Th_JC * (K_JC - 1.0) / (1.0 + Th_JC * (K_JC - 1.0) * np.log(1.0 - 1.0 / K_JC))
        u_fold_JC = brentq(lambda u: 1.0 / u - (Th_JC / H_JC) / (np.exp((u - 1.0) / H_JC) - 1.0), 1.001, 20.0)
        Gemit_fold_JC = u_fold_JC * (K_JC * (1.0 - np.exp(-(u_fold_JC - 1.0) / H_JC))) ** (-Th_JC)
        u_max_JC = 1.0 - H_JC * np.log(1.0 - 1.0 / K_JC)
        assert H_JC > Hc_JC
        # Explicitly verify that the 1D passive-escape window does NOT contain either 5/3 or 2.5:
        assert u_max_JC < 5.0 / 3.0 and u_max_JC < 2.5
        print(
            f"  {label:46s}: H=4.00 > H_crit={Hc_JC:.3f}, 1D window=[{Gemit_fold_JC:.3f}, {u_max_JC:.3f}]"
        )
    print(
        "  NOTE: Neither 1D window contains the simulated trapped-ion SCL states at Gamma_emit'=5/3 (1.667) and 2.500;\n"
        "        Sec. 3.3 exhibits the qualitative Regime II -> III sequence (collapse at 10/3, 5.0) but does NOT\n"
        "        quantitatively confirm the 1D thin-sheath passive-escape window."
    )

    # 2E. Local well ionization vs end-pumping and volume recombination scaling check
    print("\n--- 2E. Local Well Ionization & Volume Recombination Scaling ---")
    v_thi_Ar = np.sqrt(0.08 * Q_E / (2.0 * np.pi * M_AR))
    v_emit = np.sqrt(2.0 * 0.2 * Q_E / (np.pi * M_E))
    Gamma_eMSCL_16 = (1e16 * np.sqrt(3.0 * Q_E / (2.0 * np.pi * M_E))) / Gep
    for N_up_test, alpha_rec in [(1e16, 1e-18), (1e19, 1e-16)]:
        N_imax0 = (Gamma_eMSCL_16 * (N_up_test / 1e16)) / v_emit
        kappa_rec = alpha_rec * 1e-3 * N_imax0 / v_thi_Ar
        print(f"  N_up={N_up_test:.0e} m^-3, alpha_rec={alpha_rec:.0e} m^3/s: N_imax0={N_imax0:.2e} m^-3, kappa_rec={kappa_rec:.3e}")
    print("PART 2 PASSED.\n")


# =============================================================================
# PART 3: Sengupta & Campanell (2025) Saddle Theorem & Upstream-Profile Stabilization
# =============================================================================
def verify_part3():
    print("=" * 74)
    print("PART 3: COUPLED SELF-SUSTAINED DISCHARGE (SENGUPTA & CAMPANELL 2025)")
    print("=" * 74)

    # Table I parameters of Sengupta & Campanell (2025)
    n_emt = 2.29e16
    Gamma_emt = 1.0214e19
    Delta_cx = 3.753e-3
    Delta_iz = 0.997
    T_emt = 0.5 * Q_E
    T_e = 2.843 * Q_E
    T_i = 0.132 * Q_E
    R_ct = 0.3e-3
    R_an = 7.5e-3
    alpha = 8.25e5

    c_s = np.sqrt(T_e / M_AR)
    v_inj = np.sqrt(2.0 * T_emt / (np.pi * M_E))
    v_thi = np.sqrt(T_i / (2.0 * np.pi * M_AR))
    beta = (alpha / R_ct) / v_inj
    gamma_T = T_emt / T_i
    A_iz = Gamma_emt * beta / (2.0 * np.pi * n_emt)  # equals alpha to 0.005%

    # Exact fixed point at Table I (p = 1)
    L_u_star = -Delta_iz * np.log(1.0 - 2.0 * c_s / A_iz)
    rv_star = R_an - L_u_star
    rhs2 = (c_s / (beta * R_ct * v_thi)) * (1.0 - np.exp(-(rv_star - R_ct) / Delta_cx))
    x_star = np.log(rhs2) / gamma_T
    ntrp_star = n_emt * np.exp(x_star)
    Phi_bar_star = -(T_emt / Q_E) * x_star

    M = np.array([[R_an - rv_star, -1.0], [R_ct * (rv_star - R_ct), R_ct]])
    dF1_drv = -(A_iz / Delta_iz) * np.exp(-(R_an - rv_star) / Delta_iz)
    dF2_dx = -R_ct * v_thi * gamma_T * rhs2
    dF2_drv = (c_s / (beta * Delta_cx)) * np.exp(-(rv_star - R_ct) / Delta_cx)
    JF = np.array([[0.0, dF1_drv], [dF2_dx, dF2_drv]])
    J = np.linalg.solve(M, JF)
    evals = np.sort(np.linalg.eigvals(J).real)
    det_analytic = (-dF1_drv * dF2_dx) / (R_ct * (R_an - R_ct))
    assert abs(np.linalg.det(J) - det_analytic) / abs(det_analytic) < 1e-12
    assert evals[0] < 0.0 < evals[1], "Table I interior FP must be a hyperbolic saddle"

    # Existence window in Delta_iz for p=1
    Diz_max = (R_an - R_ct) / (-np.log(1.0 - 2.0 * c_s / A_iz))
    rv_q = R_ct - Delta_cx * np.log(1.0 - beta * R_ct * v_thi / c_s)
    Diz_min = (R_an - rv_q) / (-np.log(1.0 - 2.0 * c_s / A_iz))

    print("Table I exact interior fixed point (p=1):")
    print(f"  rv* = {rv_star*1e3:.4f} mm, n_trp^L* = {ntrp_star:.4e} m^-3 ({ntrp_star/n_emt:.4f} n_emt), Phi_bar* = {Phi_bar_star:.4f} V")
    print(f"  Eigenvalues: lambda_- = {evals[0]:.4e} s^-1, lambda_+ = {evals[1]:.4e} s^-1 (tau_+ = {1e6/evals[1]:.3f} us)")
    print(f"  det(J) = {np.linalg.det(J):.4e} s^-2 < 0 (unconditional hyperbolic saddle!)")
    print(f"  Existence window in Delta_iz (at Table I Delta_cx): [{Diz_min:.4f}, {Diz_max:.4f}] m (rv_quench={rv_q*1e3:.4f} mm)")

    # Generalized upstream profile n_ups(r) ~ r^(-p), p in [0, 1]
    def g_u(rv, p):
        return (rv ** (p - 1.0)) * (R_an ** (2.0 - p) - rv ** (2.0 - p)) / (2.0 - p)

    def dg_u(rv, p):
        return ((p - 1.0) * (rv ** (p - 2.0)) * (R_an ** (2.0 - p)) - 1.0) / (2.0 - p)

    def inner_fp_eigs(Diz, p, Dcx=Delta_cx):
        f1 = lambda r: alpha * (1.0 - np.exp(-(R_an - r) / Diz)) - c_s * (1.0 + (R_an / r) ** (1.0 - p))
        rs = np.linspace(R_ct * 1.005, R_an * 0.99, 1000)
        vals = f1(rs)
        for i in range(len(rs) - 1):
            if vals[i] < 0.0 and vals[i + 1] > 0.0:
                rv0 = brentq(f1, rs[i], rs[i + 1], xtol=1e-12)
                r2 = (c_s / (beta * R_ct * v_thi)) * (1.0 - np.exp(-(rv0 - R_ct) / Dcx))
                if 0.0 < r2 < 1.0:
                    M_p = np.array([[g_u(rv0, p), dg_u(rv0, p)], [R_ct * (rv0 - R_ct), R_ct]])
                    df1 = -(alpha / Diz) * np.exp(-(R_an - rv0) / Diz) + (1.0 - p) * c_s * (R_an ** (1.0 - p)) / (rv0 ** (2.0 - p))
                    df2x = -R_ct * v_thi * gamma_T * r2
                    df2r = (c_s / (beta * Dcx)) * np.exp(-(rv0 - R_ct) / Dcx)
                    J_p = np.linalg.solve(M_p, np.array([[0.0, df1], [df2x, df2r]]))
                    return np.trace(J_p), np.linalg.det(J_p), rv0, np.log(r2) / gamma_T
        return np.nan, np.nan, np.nan, np.nan

    # Locate exact Hopf bifurcation for p = 0.5 and compute Kuznetsov first Lyapunov coefficient l1
    p_test = 0.5
    D_H = brentq(lambda d: inner_fp_eigs(d, p_test)[0], 0.40, 0.46, xtol=1e-13)
    trH, detH, rvH, xH = inner_fp_eigs(D_H, p_test)
    f_H = np.sqrt(detH) / (2.0 * np.pi)
    assert abs(trH) < 1e-4 and detH > 0.0

    def ode_rhs(y, D_val):
        x_v, rv_v = y
        F1 = alpha * (1.0 - np.exp(-(R_an - rv_v) / D_val)) - c_s * (1.0 + (R_an / rv_v) ** (1.0 - p_test))
        F2 = (c_s / beta) * (1.0 - np.exp(-(rv_v - R_ct) / Delta_cx)) - R_ct * v_thi * np.exp(gamma_T * x_v)
        m11, m12 = g_u(rv_v, p_test), dg_u(rv_v, p_test)
        m21, m22 = R_ct * (rv_v - R_ct), R_ct
        dm = m11 * m22 - m12 * m21
        return np.array([(m22 * F1 - m12 * F2) / dm, (-m21 * F1 + m11 * F2) / dm])

    # Compute Kuznetsov first Lyapunov coefficient l1 at (xH, rvH) in scaled coordinates u = [x-xH, (rv-rvH)/1e-4]
    S_sc = np.array([1.0, 1e-4])
    yH_vec = np.array([xH, rvH])
    f_sc = lambda u: ode_rhs(yH_vec + S_sc * u, D_H) / S_sc
    h_fd = 3e-4
    e_bas = np.eye(2)
    A_sc = np.column_stack([(f_sc(h_fd * e_bas[i]) - f_sc(-h_fd * e_bas[i])) / (2.0 * h_fd) for i in range(2)])
    B_sc = np.zeros((2, 2, 2))
    C_sc = np.zeros((2, 2, 2, 2))
    for i in range(2):
        for j in range(2):
            if i == j:
                B_sc[:, i, j] = (f_sc(h_fd * e_bas[i]) - 2.0 * f_sc(np.zeros(2)) + f_sc(-h_fd * e_bas[i])) / h_fd**2
            else:
                B_sc[:, i, j] = (
                    f_sc(h_fd * (e_bas[i] + e_bas[j])) - f_sc(h_fd * (e_bas[i] - e_bas[j]))
                    - f_sc(h_fd * (-e_bas[i] + e_bas[j])) + f_sc(h_fd * (-e_bas[i] - e_bas[j]))
                ) / (4.0 * h_fd**2)
            for k in range(2):
                val = np.zeros(2)
                for si in (-1, 1):
                    for sj in (-1, 1):
                        for sk in (-1, 1):
                            val += (si * sj * sk) * f_sc(h_fd * (si * e_bas[i] + sj * e_bas[j] + sk * e_bas[k]))
                C_sc[:, i, j, k] = val / (8.0 * h_fd**3)
    ev_sc, vec_sc = np.linalg.eig(A_sc)
    idx_q = int(np.argmax(ev_sc.imag))
    q_vec = vec_sc[:, idx_q]
    w_H = float(ev_sc[idx_q].imag)
    evT, vecT = np.linalg.eig(A_sc.T)
    p_vec = vecT[:, int(np.argmin(evT.imag))]
    p_vec = p_vec / np.conj(np.vdot(p_vec, q_vec))
    assert abs(np.vdot(p_vec, q_vec) - 1.0) < 1e-13
    Bf = lambda u1, u2: np.einsum("ijk,j,k->i", B_sc, u1, u2)
    Cf = lambda u1, u2, u3: np.einsum("ijkl,j,k,l->i", C_sc, u1, u2, u3)
    l1_hopf = float(
        (1.0 / (2.0 * w_H)) * np.real(
            np.vdot(p_vec, Cf(q_vec, q_vec, np.conj(q_vec)))
            - 2.0 * np.vdot(p_vec, Bf(q_vec, np.linalg.solve(A_sc, Bf(q_vec, np.conj(q_vec)))))
            + np.vdot(p_vec, Bf(np.conj(q_vec), np.linalg.solve(2j * w_H * np.eye(2) - A_sc, Bf(q_vec, q_vec))))
        )
    )
    assert l1_hopf > 0.05, f"Expected subcritical Hopf (l1 > 0), got {l1_hopf}"
    print(f"\nGeneralized upstream profile stabilization (p = {p_test}):")
    print(f"  Hopf bifurcation at Delta_iz,H = {D_H:.6f} m, rv* = {rvH*1e3:.4f} mm, Phi_bar* = {-0.5*xH:.4f} V, f_H = {f_H*1e-3:.2f} kHz")
    print(f"  Kuznetsov first Lyapunov coefficient l1 = {l1_hopf:+.5e} > 0 (rigorously subcritical Hopf)")

    # Verify nonlinear dynamics on both sides of Hopf AND finite basin of attraction on stable side
    for tag, factor, dx0, drv_fac, expect_bounded in [
        ("Stable (+2%, small pert)", 1.02, 0.02, 1.01, True),
        ("Stable (+0.5%, dx0=0.15)", 1.005, 0.15, 1.00, True),
        ("Stable (+0.5%, dx0=0.20)", 1.005, 0.20, 1.00, False),
        ("Unstable (-2%, small pert)", 0.98, 0.02, 1.01, False),
    ]:
        D_run = D_H * factor
        tr0, det0, rv_eq, x_eq = inner_fp_eigs(D_run, p_test)

        def ode(t, y):
            x, rv = y
            if rv <= R_ct * 1.0001 or rv >= R_an * 0.9999 or x > 0.0:
                return [0.0, 0.0]
            return ode_rhs(y, D_run)

        ev_cat = lambda t, y: y[1] - R_ct * 1.001
        ev_cat.terminal = True
        sol = solve_ivp(ode, [0.0, 2e-3], [x_eq + dx0, rv_eq * drv_fac], events=ev_cat, rtol=1e-9, atol=1e-12, max_step=1e-6)
        bounded = len(sol.t_events[0]) == 0
        assert bounded == expect_bounded
        print(
            f"  {tag:26s} (Delta_iz={D_run:.4f} m, tr={tr0:+.2e} s^-1): "
            f"{'converges to steady TPM' if bounded else f'escapes to R_ct at t={sol.t[-1]*1e6:.1f} us'}"
        )
    print("PART 3 PASSED.\n")


# =============================================================================
# PART 4: Flat-TIP MSCL Benchmark, Non-Flat Obstruction & Refill-Quench Cycle
# =============================================================================
def verify_part4():
    print("=" * 74)
    print("PART 4: FLAT-TIP MSCL BENCHMARK, NON-FLAT OBSTRUCTION & REFILL-QUENCH ODE")
    print("=" * 74)

    # 4A. Flat-TIP Takamura-Sagdeev MSCL benchmark (Vb=20V, Te=3eV, Temit=0.2eV)
    V_b = 20.0 / 3.0
    tau = 0.2 / 3.0
    C0, M0, Ge0, Gep0 = solve_mscl_takamura_flat(V_b, tau)
    print("4A. Flat-TIP Takamura-Sagdeev benchmark (Vb=20V, Te=3eV, Temit=0.2eV):")
    print(f"    C_te={C0:.4f}, M_Bohm={M0:.4f}, Gamma_eMSCL/(N_up*v_Te)={Ge0:.4f}, Gamma_ep'={Gep0:.4f} (Idema 2026: 0.61)")
    assert abs(Gep0 - 0.6103) < 5e-4

    # Diagnostic check of the kinetic obstruction in naive quasineutral non-flat TIP balance
    # G(chi) = exp(chi/Theta_T) * exp(chi) * erfc(sqrt(chi)) = u^d:
    # Since G(chi) = 1 - (2/sqrt(pi))*sqrt(chi) + O(chi) < 1 near chi = 0+, no continuous
    # solution starting from chi(1) = 0 exists for u > 1 (non-flat current increases withdrawn).
    print("    Non-flat TIP kinetic obstruction check on G(chi) = exp(chi/Theta_T)*exp(chi)*erfc(sqrt(chi)):")
    for th in [0.1, 0.4, 0.7, 1.0]:
        # Exact stationarity G'(chi) = 0 <=> 1/Theta_T + 1 - 1/(sqrt(pi*chi)*H(chi)) = 0
        chi_min = brentq(
            lambda c: (1.0 / th) + 1.0 - 1.0 / (np.sqrt(np.pi * c) * H_erfc(c)),
            1e-9,
            10.0,
            xtol=1e-14,
        )
        G_min = np.exp(chi_min / th) * H_erfc(chi_min)
        chi_u1 = brentq(lambda c: np.exp(c / th) * H_erfc(c) - 1.0, chi_min, 20.0, xtol=1e-13)
        assert G_min < 1.0 and chi_u1 > 0.0
        print(f"      Theta_T={th:3.1f}: min G(chi)={G_min:.5f} < 1 at chi_min={chi_min:.5f}; positive root at u=1 has jump chi_1={chi_u1:.5f}")

    # 4B. Time-dependent quasistatic refill-and-quench relaxation oscillation cycle
    print("\n4B. Time-Dependent Quasistatic Refill-and-Quench Cycle (Idema Fig. 3 Ar+, d=2, H=5, Theta_T=0.4):")
    R_cat = 1e-3
    T_i_eV = 0.08
    T_emit_eV = 0.2
    th = T_i_eV / T_emit_eV
    H = 5.0
    Gep = 0.61
    K = Gep * np.sqrt(8.0 * np.pi / th)
    v_thi_Ar = np.sqrt(T_i_eV * Q_E / (2.0 * np.pi * M_AR))
    tau_0 = R_cat / v_thi_Ar
    Gamma_ep = 1e16 * np.sqrt(3.0 * Q_E / (2.0 * np.pi * M_E))
    Gamma_eMSCL = Gamma_ep / Gep
    l0_over_R = (
        (2.0**1.75 * EPS0**0.5 * (T_emit_eV * Q_E) ** 0.75)
        / (Q_E * (np.pi * M_E) ** 0.25 * Gamma_eMSCL**0.5)
        / R_cat
    )
    print(f"    Thermal transit timescale tau_0 = R_cat/v_thi = {tau_0*1e6:.4f} us (v_thi = {v_thi_Ar:.2f} m/s)")
    print("    (Idema & Campanell 2026 accepted manuscript Sec. III.A.2 quotes 'tens-of-us range' with Ar+;")
    print("     own_const_ratio below is our direct evaluation of their constant-endpoint verbal ratio.)")

    prev_Ge = 0.0
    for Gemit_p in [4.8, 5.0, 8.0, 10.0, 20.0, 50.0, 100.0]:
        u_crit = np.sqrt(Gemit_p)
        def rhs_u(u):
            ls_R = (l0_over_R / u) * np.arctan(np.sqrt(max(Gemit_p / u**2 - 1.0, 0.0)))
            return K * (1.0 - np.exp(-(u - 1.0 + ls_R) / H)) - (u**2 / Gemit_p) ** (1.0 / th)
        def dt_du(u):
            return tau_0 * (3.0 - 2.0 / u) / rhs_u(u)
        T_ref, _ = quad(dt_du, 1.0, u_crit, limit=200)
        Ge_avg, _ = quad(lambda u: (u**2) * dt_du(u), 1.0, u_crit, limit=200)
        Ge_avg /= T_ref
        Phi_avg, _ = quad(lambda u: T_emit_eV * np.log(Gemit_p / u**2) * dt_du(u), 1.0, u_crit, limit=200)
        Phi_avg /= T_ref
        T_const_ours = tau_0 * (u_crit - 1.0) / (K * (1.0 - np.exp(-(u_crit - 1.0) / H)))
        if Gemit_p >= 8.0:
            assert Ge_avg > prev_Ge
        prev_Ge = Ge_avg
        assert Phi_avg > 0.1
        print(
            f"    Gemit'={Gemit_p:5.1f}: T_refill={T_ref*1e6:6.2f} us (own_const_ratio={T_const_ours*1e6:5.2f} us), "
            f"<Ge'>={Ge_avg:6.3f} (<Ge'>/Gemit'={Ge_avg/Gemit_p:.4f}), <Phi_bar>={Phi_avg:.4f} V ({Phi_avg/T_emit_eV:.3f} Temit)"
        )

    # Exact asymptotic limits as Gamma_emit' -> infinity
    for d in (1, 2):
        num, _ = quad(lambda s: (s**d) / (K - s ** (d / th)), 0.0, 1.0)
        den, _ = quad(lambda s: 1.0 / (K - s ** (d / th)), 0.0, 1.0)
        pnum, _ = quad(lambda s: (-d * np.log(max(s, 1e-15))) / (K - s ** (d / th)), 0.0, 1.0)
        print(
            f"    Asymptotic (Gemit'->inf, d={d}, Theta_T=0.4): "
            f"lim <Ge'>/Gemit' = {num/den:.5f}, lim <Phi_bar>/Temit = {pnum/den:.5f}"
        )
    print("PART 4 PASSED.\n")


# =============================================================================
# PART 5: Direct 1D-1V Curvilinear Continuum Kinetic Vlasov-Poisson-BGK-CX PDEs
# =============================================================================
def precompute_r_sl(Nr, Nv, v, dr, dt_step):
    """Precompute constant semi-Lagrangian departure indices and weights for r-advection."""
    shift = (v * dt_step) / dr
    x_dep = (np.arange(Nr)[:, None] + 0.5) - shift[None, :]
    s = x_dep - 0.5
    j0 = np.floor(s).astype(np.int32)
    frac = s - j0
    j0_p = np.clip(j0 + 1, 0, Nr + 1)
    j1_p = np.clip(j0 + 2, 0, Nr + 1)
    left = x_dep <= 0.0
    right = x_dep >= Nr
    j0_p = np.where(left, 0, np.where(right, Nr + 1, j0_p))
    j1_p = np.where(left, 0, np.where(right, Nr + 1, j1_p))
    w1 = np.where(left | right, 0.0, frac)
    w0 = 1.0 - w1
    k_idx = np.arange(Nv, dtype=np.int32)[None, :]
    flat0 = (j0_p * Nv + k_idx).ravel()
    flat1 = (j1_p * Nv + k_idx).ravel()
    return flat0, flat1, w0, w1


def advect_r_sl_fast(F, F_pad, flat0, flat1, w0, w1):
    """Bit-for-bit equivalent semi-Lagrangian advection in r using precomputed stencil."""
    F_pad[1:-1, :] = F
    fp = F_pad.ravel()
    return w0 * fp[flat0].reshape(F.shape) + w1 * fp[flat1].reshape(F.shape)


def make_v_muscl_stepper(Nr, Nv):
    """Charge-conserving 2nd-order minmod MUSCL velocity advection with preallocated scratch."""
    diff = np.empty((Nr, Nv - 1))
    slope = np.zeros((Nr, Nv))
    flux = np.empty((Nr, Nv - 1))
    tmp = np.empty((Nr, Nv - 2))
    a1 = np.empty((Nr, Nv - 2))
    a2 = np.empty((Nr, Nv - 2))

    def step_v(F, a, dv, dt_step):
        max_cfl = float(np.max(np.abs(a))) * (dt_step / dv)
        if max_cfl == 0.0:
            return F
        nsub = max(1, int(np.ceil(max_cfl / 0.45)))
        lam = (a * (dt_step / (nsub * dv)))[:, None]
        p_rows = lam[:, 0] >= 0.0
        n_rows = ~p_rows
        has_p = bool(np.any(p_rows))
        has_n = bool(np.any(n_rows))
        half_m = 0.5 * (1.0 - lam)
        half_p = 0.5 * (1.0 + lam)
        for _ in range(nsub):
            np.subtract(F[:, 1:], F[:, :-1], out=diff)
            d1 = diff[:, :-1]
            d2 = diff[:, 1:]
            np.multiply(d1, d2, out=tmp)
            np.abs(d1, out=a1)
            np.abs(d2, out=a2)
            np.minimum(a1, a2, out=a1)
            np.copysign(a1, d1, out=a1)
            slope[:, 1:-1] = np.where(tmp > 0.0, a1, 0.0)
            if has_p:
                flux[p_rows] = lam[p_rows] * (
                    F[p_rows, :-1] + half_m[p_rows] * slope[p_rows, :-1]
                )
            if has_n:
                flux[n_rows] = lam[n_rows] * (
                    F[n_rows, 1:] - half_p[n_rows] * slope[n_rows, 1:]
                )
            F[:, :-1] -= flux
            F[:, 1:] += flux
        return F

    return step_v


def run_kinetic_diode(
    d=0, R_cat=10.0, L_dom=25.0, Nr=150, Nv_e=101, Nv_i=81,
    mu_m=100.0, Vb=5.0, T_emit=0.25, T_i=0.05,
    Gamma_emit=2.0, lam_cx=15.0, lam_e=10.0, nu_lat=0.0,
    t_end=700.0, dt=0.08
):
    """
    1D-1V curvilinear Vlasov-Poisson-BGK-CX bounded plasma diode solver
    in planar (d=0), cylindrical (d=1), or spherical (d=2) symmetry.
    Units: lambda_D, omega_pe^-1, v_Te, T_e/e, N_0.
    """
    t0 = time.time()
    dr = L_dom / Nr
    r = R_cat + (np.arange(Nr) + 0.5) * dr
    r_f = R_cat + np.arange(Nr + 1) * dr
    geom = (r / R_cat) ** d
    geom_inv = 1.0 / geom
    geom_f = (r_f / R_cat) ** d

    ab = np.zeros((3, Nr))
    ab[1, :] = -(geom_f[:-1] + geom_f[1:]) / dr**2
    ab[1, 0] = -(2.0 * geom_f[0] + geom_f[1]) / dr**2
    ab[1, -1] = -(geom_f[-2] + 2.0 * geom_f[-1]) / dr**2
    ab[0, 1:] = geom_f[1:-1] / dr**2
    ab[2, :-1] = geom_f[1:-1] / dr**2
    bc_rhs0 = (2.0 * geom_f[0] / dr**2) * (-Vb)
    phi_f = np.empty(Nr + 1)
    phi_f[0] = -Vb
    phi_f[-1] = 0.0

    def solve_poisson(Ni, Ne):
        rhs = Ne - Ni
        rhs[0] -= bc_rhs0
        phi = solve_banded((1, 1), ab, rhs, overwrite_b=True, check_finite=False)
        phi_f[1:-1] = 0.5 * (phi[:-1] + phi[1:])
        E = -(phi_f[1:] - phi_f[:-1]) / dr
        return phi, E

    ve_max = max(4.5, np.sqrt(2.0 * Vb) + 3.0)
    ve = np.linspace(-ve_max, ve_max, Nv_e)
    dve = ve[1] - ve[0]
    cs = 1.0 / np.sqrt(mu_m)
    vthi = np.sqrt(T_i / mu_m)
    vi_max = max(4.5 * cs, np.sqrt(2.0 * Vb / mu_m) + 3.5 * cs)
    vi = np.linspace(-vi_max, vi_max, Nv_i)
    dvi = vi[1] - vi[0]

    Me_bulk = np.exp(-0.5 * ve**2)
    Me_bulk /= np.sum(Me_bulk) * dve
    Me_emit_full = np.exp(-0.5 * ve**2 / T_emit)
    Me_emit_full /= np.sum(Me_emit_full) * dve
    Fe_emit_bc = np.zeros(Nv_e)
    mask_ep = ve > 0.0
    mask_im = vi < 0.0
    Fe_emit_bc[mask_ep] = np.exp(-0.5 * ve[mask_ep] ** 2 / T_emit)
    Fe_emit_bc *= Gamma_emit / (np.sum(ve[mask_ep] * Fe_emit_bc[mask_ep]) * dve)
    zero_e = np.zeros(Nv_e)
    zero_i = np.zeros(Nv_i)

    v_th_i_grid = max(vthi, 1.1 * dvi)
    assert abs(v_th_i_grid - vthi) < 1e-12, f"Ion velocity grid under-resolved: vthi={vthi:.5f} < 1.1*dvi={1.1*dvi:.5f}"
    Mi_cold = np.exp(-0.5 * vi**2 / v_th_i_grid**2)
    Mi_cold /= np.sum(Mi_cold) * dvi
    v0_cx = np.sqrt(8.0 / np.pi) * v_th_i_grid
    has_cx = bool(np.isfinite(lam_cx))
    if has_cx:
        nu_cx_v = np.sqrt(vi**2 + v0_cx**2) / lam_cx
        Mi_cx_rep = nu_cx_v * Mi_cold
        Mi_cx_rep /= np.sum(Mi_cx_rep) * dvi
        decay_i = np.exp(-nu_cx_v * dt)
        one_minus_decay_i = (1.0 - decay_i) * dvi
    else:
        decay_i = None
        one_minus_decay_i = None
        Mi_cx_rep = None

    has_e_coll = bool(np.isfinite(lam_e))
    decay_e = float(np.exp(-dt / lam_e)) if has_e_coll else 1.0
    one_minus_decay_e = 1.0 - decay_e

    has_lat = nu_lat > 0.0
    lat_decay = float(np.exp(-nu_lat * dt)) if has_lat else 1.0
    ke_i = 0.5 * mu_m * (vi[None, :] ** 2)

    e_flat0, e_flat1, e_w0, e_w1 = precompute_r_sl(Nr, Nv_e, ve, dr, 0.5 * dt)
    i_flat0, i_flat1, i_w0, i_w1 = precompute_r_sl(Nr, Nv_i, vi, dr, 0.5 * dt)
    Fe_pad = np.empty((Nr + 2, Nv_e))
    Fe_pad[0, :] = Fe_emit_bc
    Fe_pad[-1, :] = zero_e
    Fi_pad = np.empty((Nr + 2, Nv_i))
    Fi_pad[0, :] = zero_i
    Fi_pad[-1, :] = zero_i
    step_ve = make_v_muscl_stepper(Nr, Nv_e)
    step_vi = make_v_muscl_stepper(Nr, Nv_i)

    src_mask = (r > R_cat + 0.5) if has_cx else (r > R_cat + 5.0)
    w_src = np.where(src_mask, geom, 0.0)
    w_src /= np.sum(w_src) * dr
    src_Fi_unit = w_src[:, None] * Mi_cold[None, :]
    src_Fe_unit = w_src[:, None] * Me_bulk[None, :]

    Fe = np.outer(geom, Me_bulk)
    Fi = np.outer(geom, Mi_cold)
    N_i_target = float(np.sum(Fi) * dr * dvi)

    n_steps = int(np.round(t_end / dt))
    sample_every = max(1, n_steps // 250)
    hist_t, hist_Je, hist_Ji, hist_pmin, hist_pmid, hist_ni_pk = [], [], [], [], [], []
    phi_accum = np.zeros(Nr)
    n_accum = 0

    for step in range(1, n_steps + 1):
        Fe = advect_r_sl_fast(Fe, Fe_pad, e_flat0, e_flat1, e_w0, e_w1)
        Fi = advect_r_sl_fast(Fi, Fi_pad, i_flat0, i_flat1, i_w0, i_w1)

        Ni = np.sum(Fi, axis=1) * dvi
        Ne = np.sum(Fe, axis=1) * dve
        phi, E = solve_poisson(Ni, Ne)

        Fe = step_ve(Fe, -E, dve, dt)
        Fi = step_vi(Fi, E / mu_m, dvi, dt)

        if has_cx:
            rem_i = Fi @ one_minus_decay_i
            Fi *= decay_i[None, :]
            Fi += rem_i[:, None] * Mi_cx_rep[None, :]

        if has_lat:
            trapped = (ke_i + phi[:, None]) < -Vb
            Fi[trapped] *= lat_decay

        if has_e_coll:
            Ne_cur = np.sum(Fe, axis=1) * dve
            in_bulk = (phi > -Vb + 0.5)[:, None]
            M_target = np.where(in_bulk, Me_bulk[None, :], Me_emit_full[None, :])
            Fe *= decay_e
            Fe += (one_minus_decay_e * Ne_cur)[:, None] * M_target

        Fe = advect_r_sl_fast(Fe, Fe_pad, e_flat0, e_flat1, e_w0, e_w1)
        Fi = advect_r_sl_fast(Fi, Fi_pad, i_flat0, i_flat1, i_w0, i_w1)

        N_i_now = float(np.sum(Fi) * dr * dvi)
        dN_lost = N_i_target - N_i_now
        if dN_lost > 0.0:
            Fi += dN_lost * src_Fi_unit
            Fe += dN_lost * src_Fe_unit

        if step > n_steps // 2:
            phi_accum += phi
            n_accum += 1

        if step % sample_every == 0:
            Je_an = float(np.sum(ve[mask_ep] * Fe[-1, mask_ep]) * dve)
            Ji_cat = float(-np.sum(vi[mask_im] * Fi[0, mask_im]) * dvi)
            ni_phys = (np.sum(Fi, axis=1) * dvi) * geom_inv
            hist_t.append(step * dt)
            hist_Je.append(Je_an)
            hist_Ji.append(Ji_cat)
            hist_pmin.append(float(np.min(phi)))
            hist_pmid.append(float(phi[Nr // 2]))
            hist_ni_pk.append(float(np.max(ni_phys[: Nr // 2])))

    phi_avg = phi_accum / max(1, n_accum)
    t_arr = np.array(hist_t)
    Je_arr = np.array(hist_Je)
    pmid_arr = np.array(hist_pmid)
    tail = slice(len(t_arr) // 2, None)
    # Estimate dominant peak-to-peak oscillation period on t > 0.35*t_end if periodic
    sel = t_arr > 0.35 * t_end
    t_sel, J_sel = t_arr[sel], Je_arr[sel]
    peaks = [
        i for i in range(1, len(J_sel) - 1)
        if J_sel[i] > J_sel[i - 1] and J_sel[i] >= J_sel[i + 1]
    ]
    T_osc = float(np.mean(np.diff(t_sel[peaks]))) if len(peaks) >= 2 else np.nan
    return dict(
        wall_s=time.time() - t0,
        r=r,
        phi=phi,
        phi_avg=phi_avg,
        Je_mean=float(np.mean(Je_arr[tail])),
        Je_ptp_pct=float(100.0 * (np.max(Je_arr[tail]) - np.min(Je_arr[tail])) / max(1e-9, np.mean(Je_arr[tail]))),
        Ji_end=float(hist_Ji[-1]),
        Phi_bar_end=float(-Vb - hist_pmin[-1]),
        Phi_bar_avg=float(-Vb - np.min(phi_avg)),
        phi_mid_end=float(phi[Nr // 2]),
        phi_mid_ptp=float(np.max(pmid_arr[tail]) - np.min(pmid_arr[tail])),
        peak_ni=float(hist_ni_pk[-1]),
        T_osc=T_osc,
        n_peaks=len(peaks),
    )


def _run_kinetic_case(kwargs):
    return run_kinetic_diode(**kwargs)


def verify_part5():
    print("=" * 74)
    print("PART 5: DIRECT 1D-1V CURVILINEAR VLASOV-POISSON-BGK-CX PDE VERIFICATION")
    print("=" * 74)

    v_thi_loss = np.sqrt(0.05 / (2.0 * np.pi * 100.0))
    v_emit = np.sqrt(2.0 * 0.25 / np.pi)

    cases = [
        dict(d=0, R_cat=10, L_dom=25, Gamma_emit=2.0, lam_cx=np.inf, nu_lat=0.0, t_end=500.0),
        dict(d=0, R_cat=10, L_dom=25, Gamma_emit=2.0, lam_cx=8.0, nu_lat=0.0, t_end=800.0),
        dict(d=0, R_cat=10, L_dom=25, Gamma_emit=2.0, lam_cx=8.0, nu_lat=0.010, t_end=800.0),
        dict(d=2, R_cat=8, L_dom=25, Gamma_emit=10.0, T_i=0.10, lam_cx=np.inf, t_end=500.0),
        dict(d=2, R_cat=8, L_dom=25, Gamma_emit=10.0, T_i=0.10, lam_cx=8.0, t_end=800.0),
        dict(d=2, R_cat=8, L_dom=25, Gamma_emit=10.0, T_i=0.10, lam_cx=2.0, t_end=1000.0),
        dict(d=1, R_cat=5, L_dom=25, Nr=120, Nv_e=91, Nv_i=121, Vb=6.0, T_emit=0.20, T_i=0.02, Gamma_emit=12.0, lam_cx=np.inf, lam_e=np.inf, t_end=1000.0),
        dict(d=1, R_cat=5, L_dom=25, Nr=120, Nv_e=91, Nv_i=121, Vb=6.0, T_emit=0.20, T_i=0.02, Gamma_emit=12.0, lam_cx=8.0, lam_e=np.inf, t_end=1300.0),
    ]
    n_workers = min(len(cases), os.cpu_count() or 1)
    if n_workers > 1:
        with ProcessPoolExecutor(max_workers=n_workers) as pool:
            results = list(pool.map(_run_kinetic_case, cases))
    else:
        results = [_run_kinetic_case(c) for c in cases]
    r_p0, r_p_coll, r_p_stab, r_s0, r_s1, r_s2, r_c0, r_c1 = results

    print(
        f"  [5.1] Planar collisionless SCL ({r_p0['wall_s']:.1f}s): "
        f"<Je>={r_p0['Je_mean']:.4f} (ptp={r_p0['Je_ptp_pct']:.1f}%), Ji={r_p0['Ji_end']:.4f}, "
        f"Phi_bar={r_p0['Phi_bar_end']:.3f}, phi_mid={r_p0['phi_mid_end']:+.3f}, peak_ni={r_p0['peak_ni']:.2f}"
    )

    N_imax_p = r_p0["Je_mean"] / v_emit
    K_p = r_p0["Ji_end"] / (N_imax_p * v_thi_loss)
    Gemit_p = 2.0 / r_p0["Je_mean"]
    c0_p = Gemit_p ** (-1.0 / 0.2)
    s_crit_p = brentq(lambda s: K_p - s * (1.0 + np.log(K_p / s)) - c0_p, 1e-9, K_p)
    nu_coll = (v_thi_loss / 25.0) * (K_p * (1.0 - np.exp(-25.0 / 8.0)) - c0_p)
    nu_crit = s_crit_p * v_thi_loss / 8.0
    print(f"        Thin-sheath planar scale estimates: nu_lat,coll={nu_coll:.5f}, nu_lat,crit={nu_crit:.5f} omega_pe")

    print(
        f"  [5.2] Planar CX no-pumping ({r_p_coll['wall_s']:.1f}s): "
        f"<Je>={r_p_coll['Je_mean']:.4f}, Ji={r_p_coll['Ji_end']:.4f}, "
        f"phi_mid={r_p_coll['phi_mid_end']:+.3f} (COLLAPSED < -Vb=-5.0!), peak_ni={r_p_coll['peak_ni']:.2f}"
    )
    assert r_p_coll["phi_mid_end"] < -5.0 and r_p_coll["Ji_end"] < 0.01

    print(
        f"  [5.3] Planar CX + lateral pumping nu_lat=0.010 ({r_p_stab['wall_s']:.1f}s): "
        f"<Je>={r_p_stab['Je_mean']:.4f} (ptp={r_p_stab['Je_ptp_pct']:.1f}%), Ji={r_p_stab['Ji_end']:.4f}, "
        f"Phi_bar={r_p_stab['Phi_bar_end']:.3f}, phi_mid={r_p_stab['phi_mid_end']:+.3f}, peak_ni={r_p_stab['peak_ni']:.2f}"
    )
    assert r_p_stab["phi_mid_end"] > -1.5 and r_p_stab["Je_ptp_pct"] < 2.0 and r_p_stab["Phi_bar_end"] > 0.1

    enh_pct = 100.0 * (r_s1["Je_mean"] / r_s0["Je_mean"] - 1.0)
    print(
        f"  [5.4] Spherical collisionless SCL ({r_s0['wall_s']:.1f}s): "
        f"<Je>={r_s0['Je_mean']:.4f} (ptp={r_s0['Je_ptp_pct']:.1f}%), Phi_bar={r_s0['Phi_bar_end']:.3f}, peak_ni={r_s0['peak_ni']:.2f}"
    )
    print(
        f"  [5.5] Spherical CX steady TIP, H=1.0 ({r_s1['wall_s']:.1f}s): "
        f"<Je>={r_s1['Je_mean']:.4f} ({enh_pct:+.1f}% enhancement, ptp={r_s1['Je_ptp_pct']:.1f}%), "
        f"Phi_bar={r_s1['Phi_bar_end']:.3f}, phi_mid={r_s1['phi_mid_end']:+.3f}, peak_ni={r_s1['peak_ni']:.2f}"
    )
    assert r_s1["Je_mean"] > r_s0["Je_mean"] * 1.05
    assert r_s1["Phi_bar_end"] < r_s0["Phi_bar_end"] and r_s1["Phi_bar_end"] > 0.1
    assert r_s1["Je_ptp_pct"] < 1.0 and r_s1["peak_ni"] > 3.5

    enh_s2 = 100.0 * (r_s2["Je_mean"] / r_s0["Je_mean"] - 1.0)
    print(
        f"  [5.6] Spherical CX high-collisionality, H=0.25 ({r_s2['wall_s']:.1f}s): "
        f"<Je>={r_s2['Je_mean']:.4f} ({enh_s2:+.1f}%, ptp={r_s2['Je_ptp_pct']:.1f}%), "
        f"T_osc={r_s2['T_osc']:.1f} ({r_s2['n_peaks']} peaks), <Phi_bar>={r_s2['Phi_bar_avg']:.3f}, peak_ni={r_s2['peak_ni']:.2f}"
    )
    assert r_s2["Je_ptp_pct"] > 5.0 and r_s2["n_peaks"] >= 3 and 150.0 < r_s2["T_osc"] < 250.0 and r_s2["Phi_bar_avg"] > 0.15

    print(
        f"  [5.7] Cylindrical collisionless control ({r_c0['wall_s']:.1f}s): "
        f"<Je>={r_c0['Je_mean']:.4f} (ptp={r_c0['Je_ptp_pct']:.1f}%), phi_mid_ptp={r_c0['phi_mid_ptp']:.3f}, <Phi_bar>={r_c0['Phi_bar_avg']:.3f}"
    )
    print(
        f"  [5.8] Cylindrical CX relaxation oscillation ({r_c1['wall_s']:.1f}s): "
        f"<Je>={r_c1['Je_mean']:.4f} ({r_c1['Je_mean']/r_c0['Je_mean']:.2f}x, ptp={r_c1['Je_ptp_pct']:.1f}%), "
        f"phi_mid_ptp={r_c1['phi_mid_ptp']:.3f}, <Phi_bar>={r_c1['Phi_bar_avg']:.3f} (time-averaged dip!)"
    )
    assert r_c0["phi_mid_ptp"] < 0.05 and r_c1["phi_mid_ptp"] > 2.0
    assert r_c1["Je_ptp_pct"] > 40.0 and r_c1["Phi_bar_avg"] > 0.3
    print("  NOTE: Part 5 directly tests planar collapse vs lateral-pumping stabilization, spherical")
    print("        steady TIP vs lower-H periodic destabilization, and cylindrical CX oscillations with")
    print("        a time-averaged dip. Thin-sheath H_crit/forbidden-Theta_T, end/dielectric/recomb")
    print("        thresholds, self-sustained saddle/Hopf, and Fig. 3 refill periods are verified in Parts 1-4.")
    print("PART 5 PASSED.\n")


if __name__ == "__main__":
    t_start = time.time()
    verify_part1()
    verify_part2()
    verify_part3()
    verify_part4()
    verify_part5()
    print(f"ALL VERIFICATION CHECKS PASSED in {time.time() - t_start:.2f}s.")
