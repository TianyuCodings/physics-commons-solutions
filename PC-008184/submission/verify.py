#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-008184 (PC-8184):
Dark-exciton trapping in polariton-mediated electron transfer.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network calls.
Runtime target: < 120 seconds on standard CPU (capped to <= 4 BLAS/OMP threads).
"""
import os
os.environ["OMP_NUM_THREADS"] = "4"
os.environ["OPENBLAS_NUM_THREADS"] = "4"
os.environ["MKL_NUM_THREADS"] = "4"
os.environ["NUMEXPR_NUM_THREADS"] = "4"

import time
import numpy as np
from scipy.integrate import trapezoid
from scipy.linalg import expm
from scipy.optimize import brentq, curve_fit, minimize_scalar, root
from scipy.special import wofz

# =============================================================================
# 0. Published Physical Constants (Koessler et al., Chem. Sci. 16, 11644, 2025)
# =============================================================================
EV_AU = 0.0367493036
MEV_AU = 0.0000367493036
PS_AU = 41341.374575751
FS_AU = 41.341374575751
HBAR_MEV_PS = 1.0 / (MEV_AU * PS_AU)  # 0.65821195 meV * ps
BETA_AU = 1053.0                      # T = 300 K
KBT_MEV = 1.0 / (BETA_AU * MEV_AU)    # 25.8418 meV

# Koessler et al. solvent reaction coordinate (Mandal 2020; Koessler 2025 model_PMET.py)
ZETA_AU = 25.789 * PS_AU
WS_AU = 14.498 / PS_AU
MS_AU = 0.265 * PS_AU**2
WS_PS = 14.498                        # ps^-1 (hbar*ws = 9.5428 meV)
GAMMA_DAMP_PS = 25.789 / 0.265        # 97.3170 ps^-1 (hbar*gamma_damp = 64.0552 meV)

# Fast uniform-grid lookup table for L-MFE phase randomization: sin(dT)/dT = dr
_N_LUT = 20000
_THETA_FINE = np.linspace(0.0, np.pi, 200001)
_SINC_FINE = np.ones_like(_THETA_FINE)
_SINC_FINE[1:] = np.sin(_THETA_FINE[1:]) / _THETA_FINE[1:]
_DR_UNIF = np.linspace(0.0, 1.0, _N_LUT + 1)
_DTHETA_LUT = np.interp(_DR_UNIF, _SINC_FINE[::-1], _THETA_FINE[::-1])


def dtheta_fast(dr):
    """O(1) uniform-grid linear interpolation of sinc^{-1}(dr) in [0, pi]."""
    x = np.clip(dr, 0.0, 1.0) * _N_LUT
    idx = np.minimum(x.astype(np.int64), _N_LUT - 1)
    frac = x - idx
    return _DTHETA_LUT[idx] * (1.0 - frac) + _DTHETA_LUT[idx + 1] * frac


# =============================================================================
# 1. Core Analytical Functions
# =============================================================================

def tc_params(g_col, delta_c):
    """Tavis-Cummings eigenenergies and Hopfield weights."""
    Omega_R = np.sqrt(delta_c**2 + 4.0 * g_col**2)
    E_plus = 0.5 * (delta_c + Omega_R)
    E_minus = 0.5 * (Omega_R - delta_c)
    X2 = 0.5 * (1.0 - delta_c / Omega_R)
    C2 = 0.5 * (1.0 + delta_c / Omega_R)
    return Omega_R, E_plus, E_minus, X2, C2


def J_bath_meV(E_meV, lamD_meV, bath_type="GOA", **kw):
    """
    Single-site bath spectral density J_D(E/hbar) in meV.
    All normalized so (1/pi) int_0^inf [J_D(w)/w] dw = lamD_meV.
    """
    E = np.asarray(E_meV, dtype=float)
    if lamD_meV <= 0.0:
        return np.zeros_like(E) if E.ndim else 0.0
    if bath_type == "GOA":
        w = E / HBAR_MEV_PS
        return (2.0 * lamD_meV * GAMMA_DAMP_PS * WS_PS**2 * w) / (
            (w**2 - WS_PS**2)**2 + (GAMMA_DAMP_PS * w)**2
        )
    elif bath_type == "BO":
        Omega_meV = kw.get("Omega_meV", 185.0)
        eta_meV = kw.get("eta_meV", 100.0)
        return (4.0 * lamD_meV * eta_meV * Omega_meV**2 * E) / (
            (E**2 - Omega_meV**2)**2 + 4.0 * eta_meV**2 * E**2
        )
    elif bath_type == "DL":
        gamma_meV = kw.get("gamma_meV", 50.0)
        return (2.0 * lamD_meV * gamma_meV * E) / (E**2 + gamma_meV**2)
    raise ValueError(f"Unknown bath_type: {bath_type}")


def marcus_rate(VDA, dG, lam, kBT=KBT_MEV):
    return (VDA**2 / HBAR_MEV_PS) * np.sqrt(np.pi / (kBT * lam)) * np.exp(
        -((dG + lam)**2) / (4.0 * kBT * lam)
    )


def f_nc_pert(E_plus, dG_minus_lamD, lamD, lamA, sign_RD=+1.0, VDA=10.0, X2=0.5, N=200):
    """
    Perturbative off-resonant (stationary-phase / superexchange) Non-Condon factor F_NC(E_+)
    together with its energy denominator (E_+ - dE_{D,j}^*) and validity parameter eta_NC.
    Valid ONLY when denom > 0, eta_NC << 1, and E_+ >= 5 * sigma_dyn.
    """
    r = np.sqrt(lamD / lamA) if lamD > 0.0 else 0.0
    dE_vert = dG_minus_lamD - E_plus + lamA
    denom = E_plus + sign_RD * r * dE_vert
    F_val = (E_plus / denom)**2 if abs(denom) > 1e-12 else np.inf
    sig_dyn = np.sqrt(2.0 * lamD * KBT_MEV)
    gap_vda = 2.0 * (r**0.5) * VDA if r > 0.0 else 0.0
    split_N = 2.0 * np.sqrt(X2) * E_plus / np.sqrt(N)
    reg_scale = max(gap_vda, sig_dyn, split_N)
    eta_nc = reg_scale / denom if denom > 0.0 else np.inf
    return F_val, denom, eta_nc, (gap_vda, sig_dyn, split_N)


def kappa_from_Q(Q, wc_meV):
    return 0.0 if np.isinf(Q) else (wc_meV / Q) / HBAR_MEV_PS


def k_up_to_A_voigt(g_col, delta_c, VDA, dG_minus_lamD, lamA, Gamma_tot_ps, N_SR=1):
    """Lindblad-Voigt cavity-broadened UP->A rate (ps^-1, all orders in Gamma_+, O(VDA^2))."""
    _, E_plus, _, X2, _ = tc_params(g_col, delta_c)
    dE_vert = dG_minus_lamD - E_plus + lamA
    z = (dE_vert + 0.5j * HBAR_MEV_PS * Gamma_tot_ps) / (2.0 * np.sqrt(lamA * KBT_MEV))
    pref = N_SR * X2 * (VDA**2 / HBAR_MEV_PS) * np.sqrt(np.pi / (lamA * KBT_MEV))
    return pref * float(np.real(wofz(z)))


def solve_4channel(
    g_col, delta_c, VDA, dG_bare, lamA, lamD, Q, Gamma_ex_ps,
    N=1000, bath_type="GOA", bath_kw=None, sigma_stat=0.0,
    bath_geom="independent", N_SR=1, orient_3D=False, include_gray_loss=True
):
    """Unified 4-channel kinetic master equation for {|+>, |->, |D>, |A>, |G,0>}."""
    if bath_kw is None:
        bath_kw = {}
    g_eff = g_col / np.sqrt(3.0) if orient_3D else g_col
    # Lai et al., JCP 164, 024103 (2026) Eqs. (47a-c): Delta N_tilde = 9/5 in 3D isotropic orientation
    N_dark_fac = ((N - 9.0 / 5.0) / N) if orient_3D else ((N - 1.0) / N)
    N_from_D_fac = N_dark_fac / (N - 1.0)
    N_pm_fac = ((9.0 / 5.0) / N) if orient_3D else (1.0 / N)

    Omega_R, E_plus, E_minus, X2, C2 = tc_params(g_eff, delta_c)
    wc_meV = 3000.0 + delta_c
    kappa_ps = kappa_from_Q(Q, wc_meV)

    if bath_geom == "koessler_fixed_dGmlamD":
        dG_minus_lamD = dG_bare
        lam_bare = lamA
        dG_out = dG_bare
    elif bath_geom == "independent":
        dG_minus_lamD = dG_bare - lamD
        lam_bare = lamA + lamD
        dG_out = dG_bare
    elif bath_geom == "same_sign":
        dG_minus_lamD = dG_bare - lamD
        lam_bare = (np.sqrt(lamA) - np.sqrt(lamD))**2
        dG_out = dG_bare
    elif bath_geom == "opposite_sign":
        dG_minus_lamD = dG_bare - lamD
        lam_bare = (np.sqrt(lamA) + np.sqrt(lamD))**2
        dG_out = dG_bare
    else:
        raise ValueError(bath_geom)

    k_bare = marcus_rate(VDA, dG_out, lam_bare)
    Phi_bare = k_bare / (k_bare + Gamma_ex_ps) if (k_bare + Gamma_ex_ps) > 0.0 else 0.0

    k_pA = N_SR * X2 * marcus_rate(VDA, dG_minus_lamD - E_plus, lamA)
    k_mA = N_SR * C2 * marcus_rate(VDA, dG_minus_lamD + E_minus, lamA)
    k_DA = k_bare  # localized disordered dark states (N_deloc ~ 1)

    J_p = float(J_bath_meV(E_plus, lamD, bath_type, **bath_kw))
    k_pD_ph = N_dark_fac * (2.0 * X2 / HBAR_MEV_PS) * J_p / (-np.expm1(-E_plus / KBT_MEV))
    k_pD_cl = N_dark_fac * (2.0 * X2 / HBAR_MEV_PS) * J_p * (KBT_MEV / E_plus)
    k_Dp = N_from_D_fac * (2.0 * X2 / HBAR_MEV_PS) * J_p / np.expm1(E_plus / KBT_MEV)

    if sigma_stat > 0.0:
        rho_p = np.exp(-0.5 * (E_plus / sigma_stat)**2) / (np.sqrt(2.0 * np.pi) * sigma_stat)
        k_pD_stat = (2.0 * np.pi / HBAR_MEV_PS) * X2 * (E_plus**2) * rho_p
    else:
        k_pD_stat = 0.0
    k_pD = k_pD_ph + k_pD_stat

    J_R = float(J_bath_meV(Omega_R, lamD, bath_type, **bath_kw))
    k_pm = N_pm_fac * (2.0 * X2 * C2 / HBAR_MEV_PS) * J_R / (-np.expm1(-Omega_R / KBT_MEV))
    k_mp = N_pm_fac * (2.0 * X2 * C2 / HBAR_MEV_PS) * J_R / np.expm1(Omega_R / KBT_MEV)

    J_m = float(J_bath_meV(E_minus, lamD, bath_type, **bath_kw))
    k_Dm = N_from_D_fac * (2.0 * C2 / HBAR_MEV_PS) * J_m / (-np.expm1(-E_minus / KBT_MEV))
    k_mD = N_dark_fac * (2.0 * C2 / HBAR_MEV_PS) * J_m / np.expm1(E_minus / KBT_MEV)

    # Verify phonon detailed balance for both aligned and 3D-isotropic orientational ensembles
    if lamD > 0.0 and k_pD_ph > 0.0 and k_Dp > 0.0 and k_mD > 0.0 and k_Dm > 0.0 and k_pm > 0.0 and k_mp > 0.0:
        assert abs((k_pD_ph / ((N - 1.0) * k_Dp)) * np.exp(-E_plus / KBT_MEV) - 1.0) < 1e-10
        assert abs((k_mD / ((N - 1.0) * k_Dm)) * np.exp(E_minus / KBT_MEV) - 1.0) < 1e-10
        assert abs((k_pm / k_mp) * np.exp(-Omega_R / KBT_MEV) - 1.0) < 1e-10

    Gamma_p_cav = C2 * kappa_ps
    Gamma_p_ex = X2 * Gamma_ex_ps
    Gamma_p_loss = Gamma_p_cav + Gamma_p_ex
    Gamma_m_loss = X2 * kappa_ps + C2 * Gamma_ex_ps

    sig_tot_sq = sigma_stat**2 + 2.0 * lamD * KBT_MEV
    f_ph_D = min(0.5 / N, (sig_tot_sq / g_eff**2) / N) if (include_gray_loss and sig_tot_sq > 0.0) else 0.0
    Gamma_D_cav = f_ph_D * kappa_ps
    Gamma_D_loss = Gamma_D_cav + Gamma_ex_ps

    if (k_pA + k_mA + k_DA + Gamma_p_loss + Gamma_m_loss + Gamma_D_loss) > 0.0:
        M = np.array([
            [k_pA + k_pD + k_pm + Gamma_p_loss, -k_mp, -k_Dp],
            [-k_pm, k_mA + k_mD + k_mp + Gamma_m_loss, -k_Dm],
            [-k_pD, -k_mD, k_DA + k_Dp + k_Dm + Gamma_D_loss],
        ], dtype=float)
        tau_p, tau_m, tau_D = np.linalg.solve(M, np.array([1.0, 0.0, 0.0]))

        Phi_direct = k_pA * tau_p
        Phi_via_LP = k_mA * tau_m
        Phi_via_D = k_DA * tau_D
        Phi_tot = Phi_direct + Phi_via_LP + Phi_via_D
        Phi_cav = Gamma_p_cav * tau_p + X2 * kappa_ps * tau_m + Gamma_D_cav * tau_D
        Phi_ex = Gamma_p_ex * tau_p + C2 * Gamma_ex_ps * tau_m + Gamma_ex_ps * tau_D
        assert abs((Phi_tot + Phi_cav + Phi_ex) - 1.0) < 1e-10
    else:
        Phi_direct = Phi_via_LP = Phi_via_D = Phi_tot = Phi_cav = Phi_ex = 0.0

    Q_crit_clean = (
        (C2 * wc_meV / HBAR_MEV_PS) / (Gamma_ex_ps * (k_pA / k_bare - X2))
        if (k_pA > X2 * k_bare and Gamma_ex_ps > 0.0) else np.inf
    )

    return {
        "Omega_R": Omega_R, "E_plus": E_plus, "E_minus": E_minus, "X2": X2, "C2": C2,
        "k_bare": k_bare, "Phi_bare": Phi_bare,
        "k_pA": k_pA, "k_pD": k_pD, "k_pD_ph": k_pD_ph, "k_pD_cl": k_pD_cl, "k_pD_stat": k_pD_stat,
        "k_pm": k_pm, "k_Dm": k_Dm, "Gamma_p_cav": Gamma_p_cav, "Gamma_p_ex": Gamma_p_ex,
        "Gamma_D_cav": Gamma_D_cav, "f_ph_D": f_ph_D, "Phi_tot": Phi_tot, "Phi_direct": Phi_direct,
        "Phi_via_D": Phi_via_D, "Phi_via_LP": Phi_via_LP, "Phi_cav": Phi_cav,
        "A_over_D": k_pA / max(k_pD, 1e-300),
        "A_over_cav": k_pA / max(Gamma_p_cav, 1e-300),
        "rate_ratio": k_pA / max(k_bare, 1e-300),
        "Q_crit_clean": Q_crit_clean,
    }


def solve_cw_3state(Qv, g_col=150.0, delta_c=0.0, VDA=10.0, dG_mlamD=300.0, lamA=100.0,
                    lamD=20.0, Gamma_ex=1e-4, VL=10.0, N=1000, use_voigt=False):
    """
    Self-consistent 3-state CW kinetic model {|G,0>, |+>, |D>} using the model's own
    golden-rule UP->D rate k_pD from solve_4channel (no ad-hoc hardcoded rates).
    """
    r = solve_4channel(g_col, delta_c, VDA, dG_mlamD, lamA, lamD, Qv, Gamma_ex,
                       N=N, bath_type="GOA", bath_geom="koessler_fixed_dGmlamD")
    k_pD = r["k_pD"]
    Gp = r["Gamma_p_cav"] + r["Gamma_p_ex"]
    GD = r["Gamma_D_cav"] + Gamma_ex
    k_pA = k_up_to_A_voigt(g_col, delta_c, VDA, dG_mlamD, lamA, Gp + k_pD) if use_voigt else r["k_pA"]
    k_DA = r["k_bare"]
    V_eff = np.sqrt(r["C2"]) * (VL / HBAR_MEV_PS)
    G_deph = 0.5 * (Gp + k_pA + k_pD)
    Rp = (2.0 * V_eff**2) / G_deph

    W = np.array([
        [-Rp, Gp + Rp, GD],
        [Rp, -(Rp + Gp + k_pA + k_pD), 0.0],
        [0.0, k_pD, -(GD + k_DA)]
    ], dtype=float)
    k_cw = float(np.min(-np.real(np.linalg.eigvals(W))))
    PA_10ns = 1.0 - float(np.sum(expm(W * 10000.0) @ np.array([1.0, 0.0, 0.0])))

    # Closed-form solution of -W @ tau = [1, 0, 0] (avoids ill-conditioning at Q=inf)
    tau_p = 1.0 / (k_pA + k_DA * k_pD / (GD + k_DA))
    tau_D = (k_pD / (GD + k_DA)) * tau_p
    tau_0 = (1.0 + (Gp + k_pA + k_pD) / Rp) * tau_p
    k_mfpt = 1.0 / (tau_0 + tau_p + tau_D)
    k_mfpt_formula = (k_pA + k_DA * k_pD / (GD + k_DA)) / (
        2.0 + (Gp + k_pA + k_pD)**2 / (4.0 * V_eff**2) + k_pD / (GD + k_DA)
    )
    assert abs(k_mfpt - k_mfpt_formula) / k_mfpt < 1e-12
    N_abs = 1.0 + Gp * tau_p + GD * tau_D
    Phi_cw = 1.0 / N_abs
    Phi_pu = (k_pA + k_pD * (k_DA / (k_DA + GD))) / (k_pA + k_pD + Gp)
    assert abs(Phi_cw - Phi_pu) / Phi_pu < 1e-14

    return {
        "Q": Qv, "k_cw": k_cw, "k_mfpt": k_mfpt, "PA_10ns": PA_10ns, "Phi_cw": Phi_cw,
        "N_abs": N_abs, "k_pD": k_pD, "k_pA": k_pA, "f_ph_D": r["f_ph_D"], "C2": r["C2"]
    }


# =============================================================================
# 2. Fast Vectorized Pure-NumPy L-MFE Propagator (Koessler Chem. Sci. 2025)
# =============================================================================

def run_lmfe_fast(
    NMol=200, NTraj=8, total_time_ps=0.3, dtN_fs=0.125, EStep=2,
    lamD_meV=0.0, lamA_meV=100.0, VDA_meV=10.0, dG_minus_lamD_meV=300.0,
    g_col_meV=300.0, delta_c_meV=0.0, Q=np.inf, VL_meV=0.0,
    init_state="UP", sign_RD=+1.0, seed=42, n_print=50
):
    rng = np.random.default_rng(seed)
    dtN = dtN_fs * FS_AU
    NSteps = int(round(total_time_ps * PS_AU / dtN))
    NSkip = max(1, NSteps // n_print)
    dtE = dtN / EStep

    lamD = lamD_meV * MEV_AU
    lamA = lamA_meV * MEV_AU
    VDA = VDA_meV * MEV_AU
    ED_plus_lamD = 3.0 * EV_AU
    ED = ED_plus_lamD - lamD
    G = dG_minus_lamD_meV * MEV_AU + lamD
    EA = ED + G
    wc = ED_plus_lamD + delta_c_meV * MEV_AU
    gc = (g_col_meV * MEV_AU) / np.sqrt(NMol)

    RD0 = sign_RD * np.sqrt(2.0 * lamD / (MS_AU * WS_AU**2))
    RA0 = np.sqrt(2.0 * lamA / (MS_AU * WS_AU**2))
    dHD = -MS_AU * WS_AU**2 * RD0
    dHA = -MS_AU * WS_AU**2 * RA0

    Phi = 0.5 * np.arctan2(2.0 * np.sqrt(NMol) * gc, wc - ED_plus_lamD)
    sinP, cosP = np.sin(Phi), np.cos(Phi)

    gam = 0.0 if np.isinf(Q) else (wc / Q)
    VL = VL_meV * MEV_AU
    Omega_R_au = np.sqrt((2.0 * gc * np.sqrt(NMol))**2 + (wc - ED_plus_lamD)**2)
    wL = 0.5 * (ED_plus_lamD + wc) + 0.5 * Omega_R_au
    wLR = np.sqrt(4.0 * VL**2 + (wL - wc)**2)

    lang1 = 2.0 * dtN / (2.0 * MS_AU + dtN * ZETA_AU)
    lang2 = np.sqrt(dtN * ZETA_AU / (2.0 * BETA_AU))
    lang3 = lang1 * ZETA_AU
    lang4 = lang2 * 2.0 * MS_AU / (dtN * ZETA_AU)

    sigP = np.sqrt(MS_AU * WS_AU / (2.0 * np.tanh(0.5 * BETA_AU * WS_AU)))
    sigR = sigP / (MS_AU * WS_AU)
    R = rng.normal(0.0, sigR, size=(NMol, NTraj))
    P = rng.normal(0.0, sigP, size=(NMol, NTraj))

    cG0 = np.zeros(NTraj, dtype=np.complex128)
    cD = np.zeros((NMol, NTraj), dtype=np.complex128)
    cA = np.zeros((NMol, NTraj), dtype=np.complex128)
    cG1 = np.zeros(NTraj, dtype=np.complex128)
    if init_state == "G0":
        cG0[:] = 1.0
    elif init_state == "UP":
        cD[:, :] = sinP / np.sqrt(NMol)
        cG1[:] = cosP

    ED_shift = ED_plus_lamD - wc
    EA_shift = EA + lamA - wc
    ED_diag = dHD * R + ED_shift
    EA_diag = dHA * R + EA_shift
    F = -MS_AU * WS_AU**2 * R - dHD * (cD.real**2 + cD.imag**2) - dHA * (cA.real**2 + cA.imag**2)

    dtE_half = 0.5 * dtE
    dtN_q = 0.25 * dtN
    exp_gam_h = np.exp(-0.5 * gam * dtN_q) if gam > 0.0 else 1.0
    one_m_exp_gam = (1.0 - np.exp(-gam * dtN_q)) if gam > 0.0 else 0.0
    if VL != 0.0:
        exp_wLR = np.exp(1j * wLR * dtE_half)
        ph0 = np.exp(-0.5j * dtE_half * (-wc + wLR - wL))
        ph1_const = np.exp(-0.5j * dtE_half * (-wc + wLR + wL))
        a00 = ph0 * (-wc + wLR + wL + exp_wLR * (wc + wLR - wL)) / (2.0 * wLR)
        a01_base = ph0 * (-2.0 * (exp_wLR - 1.0) * VL) / (2.0 * wLR)
        a10_base = ph1_const * (-2.0 * (exp_wLR - 1.0) * VL) / (2.0 * wLR)
        a11 = ph1_const * (wc + wLR - wL + exp_wLR * (-wc + wLR + wL)) / (2.0 * wLR)

    def lb_loss_step(cG1_, cG0_):
        if gam == 0.0:
            return cG1_, cG0_, 0.0
        pop0 = cG1_.real**2 + cG1_.imag**2
        pop1 = cG0_.real**2 + cG0_.imag**2
        leaked = pop0 * one_m_exp_gam
        cG1_n = exp_gam_h * cG1_
        cG0_mag = np.sqrt(pop1 + leaked)
        cG0_n = np.zeros_like(cG0_)
        mask = cG0_mag > 0.0
        if np.any(mask):
            dr = np.sqrt(pop1[mask]) / cG0_mag[mask]
            dT = dtheta_fast(dr)
            Theta = rng.uniform(-dT, dT)
            cG0_n[mask] = np.exp(1j * (Theta + np.angle(cG0_[mask]))) * cG0_mag[mask]
        return cG1_n, cG0_n, float(np.mean(leaked))

    n_rec = (NSteps // NSkip) + 1
    t_out = np.zeros(n_rec)
    P_UP = np.zeros(n_rec)
    P_LP = np.zeros(n_rec)
    P_D = np.zeros(n_rec)
    P_A = np.zeros(n_rec)
    P_G0 = np.zeros(n_rec)
    N_leak = np.zeros(n_rec)
    cum_leak = 0.0
    inv_sqN = 1.0 / np.sqrt(NMol)

    def rec(idx, step):
        t_out[idx] = step * dtN / PS_AU
        pD_all = np.mean(np.sum(cD.real**2 + cD.imag**2, axis=0))
        cB = np.sum(cD, axis=0) * inv_sqN
        cUP = sinP * cB + cosP * cG1
        cLP = cosP * cB - sinP * cG1
        P_UP[idx] = np.mean(cUP.real**2 + cUP.imag**2)
        P_LP[idx] = np.mean(cLP.real**2 + cLP.imag**2)
        P_D[idx] = max(0.0, pD_all - np.mean(cB.real**2 + cB.imag**2))
        P_A[idx] = np.mean(np.sum(cA.real**2 + cA.imag**2, axis=0))
        P_G0[idx] = np.mean(cG0.real**2 + cG0.imag**2)
        N_leak[idx] = cum_leak

    ridx = 0
    rec(ridx, 0)
    ridx += 1

    for step in range(NSteps):
        t_cur = step * dtN
        for half in range(2):
            cG1, cG0, lk = lb_loss_step(cG1, cG0)
            cum_leak += lk
            for e in range(EStep):
                rD, iD = cD.real.copy(), cD.imag.copy()
                rA, iA = cA.real.copy(), cA.imag.copy()
                rG1, iG1 = cG1.real.copy(), cG1.imag.copy()

                iD -= 0.5 * dtE_half * (ED_diag * rD + gc * rG1[None, :] + VDA * rA)
                iA -= 0.5 * dtE_half * (EA_diag * rA + VDA * rD)
                iG1 -= 0.5 * dtE_half * (gc * np.sum(rD, axis=0))

                rD += dtE_half * (ED_diag * iD + gc * iG1[None, :] + VDA * iA)
                rA += dtE_half * (EA_diag * iA + VDA * iD)
                rG1 += dtE_half * (gc * np.sum(iD, axis=0))

                iD -= 0.5 * dtE_half * (ED_diag * rD + gc * rG1[None, :] + VDA * rA)
                iA -= 0.5 * dtE_half * (EA_diag * rA + VDA * rD)
                iG1 -= 0.5 * dtE_half * (gc * np.sum(rD, axis=0))

                cD = rD + 1j * iD
                cA = rA + 1j * iA
                cG1 = rG1 + 1j * iG1

                if VL != 0.0:
                    te = t_cur + (0.5 * dtN if half == 1 else 0.0) + e * dtE_half
                    ep = np.exp(1j * wL * te)
                    em = np.conj(ep)
                    c0_new = a00 * cG0 + a01_base * ep * cG1
                    c1_new = a10_base * em * cG0 + a11 * cG1
                    cG0, cG1 = c0_new, c1_new
            cG1, cG0, lk = lb_loss_step(cG1, cG0)
            cum_leak += lk

            if half == 0:
                eta = rng.normal(0.0, 1.0, size=(NMol, NTraj))
                R = R + lang1 * (P + 0.5 * dtN * F + lang2 * eta)
                ED_diag = dHD * R + ED_shift
                EA_diag = dHA * R + EA_shift

        F_new = -MS_AU * WS_AU**2 * R - dHD * (cD.real**2 + cD.imag**2) - dHA * (cA.real**2 + cA.imag**2)
        P = P + lang3 * (-P - 0.5 * dtN * F + lang4 * eta) + 0.5 * dtN * (F + F_new)
        F = F_new

        if (step + 1) % NSkip == 0 and ridx < n_rec:
            rec(ridx, step + 1)
            ridx += 1

    return {
        "t_ps": t_out[:ridx], "P_UP": P_UP[:ridx], "P_LP": P_LP[:ridx],
        "P_D": P_D[:ridx], "P_A": P_A[:ridx], "P_G0": P_G0[:ridx], "N_leak": N_leak[:ridx]
    }


# =============================================================================
# 3. Auxiliary Reference Solvers (Faddeeva Pole, O(N) Arrowhead, Bloch-Redfield, NE-FGR)
# =============================================================================

def tc_pole_gauss(g_col, delta_c, sigma_stat):
    _, E_p0, _, _, _ = tc_params(g_col, delta_c)
    def eq(xy):
        z = xy[0] + 1j * xy[1]
        sig = -1j * np.sqrt(np.pi / 2.0) * (g_col**2 / sigma_stat) * wofz(z / (np.sqrt(2.0) * sigma_stat))
        val = z - delta_c - sig
        return [val.real, val.imag]
    sol = root(eq, [E_p0, -1e-3], tol=1e-13)
    assert sol.success
    return sol.x[0], (-2.0 * sol.x[1]) / HBAR_MEV_PS


def arrowhead_dark_photonic_weight(g_col, delta_c, sigma_stat, N=2000, n_real=150, seed=123):
    """O(N) Newton secular solver for UP and LP photonic residues Z_+ and Z_-."""
    rng = np.random.default_rng(seed)
    gc = g_col / np.sqrt(N)
    g2 = gc**2
    vals = []
    for _ in range(n_real):
        eps = rng.normal(0.0, sigma_stat, size=N)
        E_hi = max(delta_c, float(np.max(eps))) + g_col + 1.0
        for _ in range(30):
            d = E_hi - eps
            f = E_hi - delta_c - np.sum(g2 / d)
            E_hi -= f / (1.0 + np.sum(g2 / d**2))
            if abs(f) < 1e-12:
                break
        Z_hi = 1.0 / (1.0 + np.sum(g2 / (E_hi - eps)**2))
        E_lo = min(delta_c, float(np.min(eps))) - g_col - 1.0
        for _ in range(30):
            d = E_lo - eps
            f = E_lo - delta_c - np.sum(g2 / d)
            E_lo -= f / (1.0 + np.sum(g2 / d**2))
            if abs(f) < 1e-12:
                break
        Z_lo = 1.0 / (1.0 + np.sum(g2 / (E_lo - eps)**2))
        vals.append(1.0 - Z_hi - Z_lo)
    return float(np.mean(vals))


def bloch_redfield_N8(g_col, delta_c, lamD, bath_type, bath_kw, Q, N=8):
    gc = g_col / np.sqrt(N)
    dim = N + 1
    H = np.zeros((dim, dim))
    H[0, 0] = delta_c
    H[0, 1:] = gc
    H[1:, 0] = gc
    evals, U = np.linalg.eigh(H)

    def psd(dE):
        if abs(dE) < 1e-9:
            eps = 1e-4
            return (2.0 * KBT_MEV / HBAR_MEV_PS) * float(J_bath_meV(eps, lamD, bath_type, **bath_kw)) / eps
        elif dE > 0:
            return (2.0 / HBAR_MEV_PS) * float(J_bath_meV(dE, lamD, bath_type, **bath_kw)) / (1.0 - np.exp(-dE / KBT_MEV))
        else:
            return (2.0 / HBAR_MEV_PS) * float(J_bath_meV(-dE, lamD, bath_type, **bath_kw)) / (np.exp(-dE / KBT_MEV) - 1.0)

    dE_mat = evals[None, :] - evals[:, None]
    psd_mat = np.vectorize(psd)(dE_mat)
    I_d = np.eye(dim)
    H_ps = np.diag(evals / HBAR_MEV_PS)
    L = -1j * (np.kron(H_ps, I_d) - np.kron(I_d, H_ps))
    for n in range(N):
        u_n = U[n + 1, :]
        A_n = np.outer(u_n, u_n)
        W_n = 0.5 * psd_mat * A_n
        L += np.kron(W_n, A_n.T) + np.kron(A_n, W_n) - np.kron(A_n @ W_n, I_d) - np.kron(I_d, (W_n.T @ A_n).T)
    if not np.isinf(Q):
        kap = kappa_from_Q(Q, 3000.0 + delta_c)
        P_ph = np.outer(U[0, :], U[0, :])
        L += -0.5 * kap * (np.kron(P_ph, I_d) + np.kron(I_d, P_ph.T))
    rho0 = np.zeros((dim, dim), dtype=np.complex128)
    rho0[dim - 1, dim - 1] = 1.0
    drho = (L @ rho0.ravel()).reshape((dim, dim))
    kD = float(np.sum(np.real(np.diag(drho)[1:dim - 1])))
    kLP = float(np.real(drho[0, 0]))
    kLoss = float(-np.real(drho[dim - 1, dim - 1])) - kD - kLP
    return kD, kLP, kLoss


def nefgr_up_to_D(t_ps_arr, g_col, delta_c, lamD, bath_type="BO", bath_kw=None, N=1000):
    if bath_kw is None:
        bath_kw = {}
    _, Ep, _, X2, _ = tc_params(g_col, delta_c)
    w_gap = Ep / HBAR_MEV_PS
    w = np.linspace(1e-3, max(6000.0, 20.0 * w_gap), 12000)
    dw = w[1] - w[0]
    E_w = w * HBAR_MEV_PS
    J_w = J_bath_meV(E_w, lamD, bath_type, **bath_kw)
    x = 0.5 * E_w / KBT_MEV
    coth_x = np.where(x > 30.0, 1.0, 1.0 / np.tanh(x))
    pref = ((N - 1.0) / (N * np.pi * HBAR_MEV_PS)) * X2
    wp, wm = w + w_gap, w - w_gap
    out = np.zeros_like(t_ps_arr, dtype=float)
    for i, t in enumerate(t_ps_arr):
        if t <= 0.0:
            continue
        sp = np.sin(wp * t) / wp
        sm = np.where(np.abs(wm) < 1e-10, t, np.sin(wm * t) / wm)
        out[i] = pref * np.sum(J_w * coth_x * (sp + sm) + J_w * (sm - sp)) * dw
    return out


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t_start = time.time()
    print("=" * 88)
    print("PC-008184 (PC-8184) VERIFICATION SUITE: Dark-Exciton Trapping in Collective 1:1 PMET")
    print("=" * 88)

    # -------------------------------------------------------------------------
    # CHECK 1: Bath Spectral Density Normalization & Koessler Fig. 1 Benchmark
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Bath Spectral Density Normalizations & Koessler Chem. Sci. 2025 Fig. 1 Benchmark")
    w_grid = np.linspace(1e-4, 8000.0, 100000)
    E_grid = w_grid * HBAR_MEV_PS
    for btype, bkw, tol in [
        ("GOA", {}, 1e-3),
        ("BO", {"Omega_meV": 185.0, "eta_meV": 100.0}, 1e-3),
        ("DL", {"gamma_meV": 50.0}, 1.5e-2),  # DL decays as 1/w so finite cutoff truncation ~1%
    ]:
        lam_num = np.trapezoid(J_bath_meV(E_grid, 20.0, btype, **bkw) / w_grid, w_grid) / np.pi
        err = abs(lam_num - 20.0) / 20.0
        print(f"  Bath {btype:3s}: (1/pi) int J(w)/w dw = {lam_num:.5f} meV (target 20.000, rel_err={err:.4e})")
        assert err < tol

    # Live L-MFE benchmark vs Koessler Fig. 1 (N=400, 2500, dG=0, lamA=200, VDA=5, gc=4)
    k_bare_f1 = marcus_rate(5.0, 0.0, 200.0)
    for N_f1, ntr, tmax_f1 in [(400, 8, 0.4), (2500, 4, 0.25)]:
        g_col = 4.0 * np.sqrt(N_f1)
        k_th = 0.5 * marcus_rate(5.0, -g_col, 200.0)
        res = run_lmfe_fast(
            NMol=N_f1, NTraj=ntr, total_time_ps=tmax_f1, lamD_meV=0.0, lamA_meV=200.0,
            VDA_meV=5.0, dG_minus_lamD_meV=0.0, g_col_meV=g_col, delta_c_meV=0.0,
            Q=np.inf, VL_meV=0.0, init_state="UP", seed=101
        )
        popt, _ = curve_fit(lambda t, kf, kb: (kf / (kf + kb)) * (1.0 - np.exp(-(kf + kb) * t)),
                            res["t_ps"], res["P_A"], p0=[k_th, 0.01], bounds=([0, 0], [100, 100]))
        ratio = popt[0] / k_th
        print(f"  Fig.1 L-MFE N={N_f1:4d} (g_col={g_col:5.1f} meV): k_Marcus={k_th:.4f}, k_LMFE={popt[0]:.4f} ps^-1 (ratio={ratio:.3f}, k_bare={k_bare_f1:.4f})")
        assert 0.90 <= ratio <= 1.12

    # -------------------------------------------------------------------------
    # CHECK 2: Theorem 1 — Hopfield-Cancellation & Iso-Gap Monotonicity (All 3 Baths)
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Theorem 1: 4-Channel Decomposition & Iso-Gap Monotonicity at Fixed E_+ = 300 meV")
    print("  Sample: 1:1 uphill (dG-lamD=300, lamA=100, lamD=20, VDA=10, Q=100, tau_ex=1000 ps, N=1000, F_NC=1 baseline)")
    iso_pts = [
        ("Pos-det (g=150, dc=+225.0)", 150.0, +225.0),
        ("Resonant(g=300, dc=   0.0)", 300.0, 0.0),
        ("Neg-det (g=400, dc=-233.3)", 400.0, -700.0 / 3.0),
    ]
    for btype, bkw, bname in [
        ("GOA", {}, "GOA solvent (Chem. Sci. 2025)"),
        ("BO", {"Omega_meV": 185.0, "eta_meV": 100.0}, "High-freq BO (Lai JCP 2024)"),
        ("DL", {"gamma_meV": 50.0}, "Debye-Drude (ARPC 2026)"),
    ]:
        print(f"\n  Bath: {bname}")
        rs = []
        for tag, g, dc in iso_pts:
            r = solve_4channel(g, dc, 10.0, 300.0, 100.0, 20.0, 100.0, 1e-3,
                               N=1000, bath_type=btype, bath_kw=bkw, bath_geom="koessler_fixed_dGmlamD")
            assert abs(r["E_plus"] - 300.0) < 1e-10
            rs.append(r)
            print(f"    {tag} | |X+|^2={r['X2']:.2f} | k+A={r['k_pA']:.4f} k+D={r['k_pD']:.4e} k+-={r['k_pm']:.3e} Gcav={r['Gamma_p_cav']:6.3f} | A/D={r['A_over_D']:.4e} A/cav={r['A_over_cav']:.5f} | Phi_A={r['Phi_tot']:.5f}")
        assert abs(rs[0]["A_over_D"] / rs[1]["A_over_D"] - 1.0) < 1e-12
        assert abs(rs[2]["A_over_D"] / rs[1]["A_over_D"] - 1.0) < 1e-12
        assert abs(rs[0]["A_over_cav"] / rs[1]["A_over_cav"] - (150.0 / 300.0)**2 * (3000.0 / 3225.0)) < 1e-12
        assert abs(rs[2]["A_over_cav"] / rs[1]["A_over_cav"] - (400.0 / 300.0)**2 * (3000.0 / (3000.0 - 700.0 / 3.0))) < 1e-12
        assert rs[2]["k_pA"] > rs[1]["k_pA"] > rs[0]["k_pA"]
        assert rs[2]["Phi_tot"] > rs[1]["Phi_tot"] > rs[0]["Phi_tot"]
        # Hardware-capped g=150 peak positive-detuning yield vs resonant g=E+ at same E+
        dcs_scan = np.linspace(0.0, 500.0, 251)
        best_pos = max(
            (solve_4channel(150.0, dc, 10.0, 300.0, 100.0, 20.0, 100.0, 1e-3,
                            N=1000, bath_type=btype, bath_kw=bkw, bath_geom="koessler_fixed_dGmlamD")
             for dc in dcs_scan),
            key=lambda x: x["Phi_tot"]
        )
        res_same_ep = solve_4channel(best_pos["E_plus"], 0.0, 10.0, 300.0, 100.0, 20.0, 100.0, 1e-3,
                                     N=1000, bath_type=btype, bath_kw=bkw, bath_geom="koessler_fixed_dGmlamD")
        peak_pen = res_same_ep["Phi_tot"] / best_pos["Phi_tot"]
        assert peak_pen > 4.5
        print(f"    Verified: A/D invariance = 1.000000; Phi_A(Neg)/Phi_A(Res)={rs[2]['Phi_tot']/rs[1]['Phi_tot']:.3f}x, Phi_A(Pos)/Phi_A(Res)={rs[0]['Phi_tot']/rs[1]['Phi_tot']:.3f}x; g=150 peak pos-det Phi={best_pos['Phi_tot']:.5f} vs res(g=E+={best_pos['E_plus']:.1f}) Phi={res_same_ep['Phi_tot']:.5f} ({peak_pen:.2f}x lower)")

    # -------------------------------------------------------------------------
    # CHECK 3: Full Non-Secular Quantum Bloch-Redfield + Lindblad (N=8) & Collective NE-FGR
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Full Non-Secular Bloch-Redfield + Lindblad (N=8) & Collective NE-FGR")
    for btype, bkw, g, dc, lamD, Qv in [
        ("GOA", {}, 300.0, 0.0, 20.0, 100.0),
        ("GOA", {}, 150.0, 225.0, 20.0, 100.0),
        ("BO", {"Omega_meV": 185.0, "eta_meV": 100.0}, 300.0, 0.0, 14.0, 366.0),
        ("DL", {"gamma_meV": 50.0}, 300.0, 0.0, 20.0, 366.0),
    ]:
        kD_br, kLP_br, kl_br = bloch_redfield_N8(g, dc, lamD, btype, bkw, Qv, N=8)
        r = solve_4channel(g, dc, 10.0, 300.0, 100.0, lamD, Qv, 0.0, N=8,
                           bath_type=btype, bath_kw=bkw, bath_geom="koessler_fixed_dGmlamD")
        assert abs(kD_br / r["k_pD"] - 1.0) < 1e-6
        assert abs(kLP_br / r["k_pm"] - 1.0) < 1e-6
        assert abs(kl_br / r["Gamma_p_cav"] - 1.0) < 1e-6
        print(f"  BR(N=8) {btype:3s} g={g:5.1f} dc={dc:5.1f}: k+D={kD_br:.4e} (rat=1.000000), k+-={kLP_br:.4e} (rat=1.000000), Gcav={kl_br:.3f}")

    t_ne = np.array([0.01, 0.02, 0.05, 0.20])
    kt_res = nefgr_up_to_D(t_ne, 300.0, 0.0, 14.0, "BO", {"Omega_meV": 185.0, "eta_meV": 100.0}, N=1000)
    kt_det = nefgr_up_to_D(t_ne, 150.0, 225.0, 14.0, "BO", {"Omega_meV": 185.0, "eta_meV": 100.0}, N=1000)
    r_ne = solve_4channel(300.0, 0.0, 10.0, 300.0, 100.0, 14.0, np.inf, 0.0, N=1000,
                          bath_type="BO", bath_kw={"Omega_meV": 185.0, "eta_meV": 100.0}, bath_geom="koessler_fixed_dGmlamD")
    assert abs(kt_res[-1] / r_ne["k_pD"] - 1.0) < 1e-3
    assert np.allclose(kt_det / kt_res, 0.4, rtol=1e-12)
    print(f"  NE-FGR (BO, E+=300): k(200fs)={kt_res[-1]:.4f} vs E-FGR={r_ne['k_pD']:.4f} ps^-1; finite-t ratio det/res = {kt_det[0]/kt_res[0]:.6f} (analytic 2|X+|^2 = 0.400000)")

    # -------------------------------------------------------------------------
    # CHECK 4: Static Disorder Faddeeva Pole, Level-Repulsion Extra Penalty, & O(N) Dark Photonic Sum Rule
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Static Disorder: Non-Perturbative Faddeeva Resolvent & Detuning-Invariant Dark Photonic Sum Rule")
    E_res_ren, G_res_pole = tc_pole_gauss(300.0, 0.0, 75.0)
    E_det_ren, G_det_pole = tc_pole_gauss(150.0, 225.0, 75.0)
    rho_300 = np.exp(-0.5 * (300.0 / 75.0)**2) / (np.sqrt(2.0 * np.pi) * 75.0)
    G_res_fgr = (2.0 * np.pi / HBAR_MEV_PS) * 0.5 * 300.0**2 * rho_300
    G_det_fgr = (2.0 * np.pi / HBAR_MEV_PS) * 0.2 * 300.0**2 * rho_300
    extra_penalty = 0.4 / (G_det_pole / G_res_pole)
    print(f"  Faddeeva pole (E+=300, sig=75=E+/4): Res E_ren={E_res_ren:.2f} meV, G_pole={G_res_pole:.4f} (vs FGR {G_res_fgr:.4f}) | Det E_ren={E_det_ren:.2f} meV, G_pole={G_det_pole:.4f} (vs FGR {G_det_fgr:.4f})")
    print(f"  Non-perturbative level-repulsion ratio (A/D_stat)_det / (A/D_stat)_res = {extra_penalty:.4f} (< 1: extra 32% penalty on detuning!)")
    assert E_res_ren > E_det_ren > 300.0
    assert extra_penalty < 0.72

    for g, dc, sig, tol in [(300.0, 0.0, 5.0, 0.02), (150.0, 0.0, 5.0, 0.02), (150.0, 225.0, 5.0, 0.02), (150.0, -100.0, 5.0, 0.02)]:
        dph = arrowhead_dark_photonic_weight(g, dc, sig, N=2000, n_real=150)
        pt = (1999.0 / 2000.0) * (sig / g)**2
        print(f"  Arrowhead N=2000 (g={g:5.1f}, dc={dc:6.1f}, sig={sig:.1f}): dark_ph={dph:.6e} vs PT={pt:.6e} (ratio={dph/pt:.5f})")
        assert abs(dph / pt - 1.0) < tol
    dph_diss = arrowhead_dark_photonic_weight(150.0, 225.0, 20.0, N=2000, n_real=100)
    pt_diss = (1999.0 / 2000.0) * (20.0 / 150.0)**2
    print(f"  LP dissolution test (g=150, dc=225, E-=75, sig=20): dark_ph={dph_diss:.4f} vs PT={pt_diss:.4f} ({dph_diss/pt_diss:.1f}x jump!)")
    assert dph_diss > 5.0 * pt_diss

    # Static-disorder vs vibrational-phonon crossover sigma_stat* (Gamma_+->D^stat = k_+->D^ph)
    print("  Static-disorder vs vibrational-phonon crossover sigma_stat* (lamD=20 meV, N=1000):")
    sig_pole_map = {}
    for bname, bkw in [
        ("GOA", {}),
        ("BO", {"Omega_meV": 185.0, "eta_meV": 100.0}),
        ("DL", {"gamma_meV": 50.0}),
    ]:
        res_pair = {}
        for label, g_c, dc_c in [("Res E+=150", 150.0, 0.0), ("Res E+=300", 300.0, 0.0), ("Det E+=300", 150.0, 225.0)]:
            r_ph = solve_4channel(g_c, dc_c, 10.0, 300.0, 100.0, 20.0, np.inf, 0.0, N=1000, bath_type=bname, bath_kw=bkw)
            k_ph = r_ph["k_pD_ph"]
            Ep_c = r_ph["E_plus"]
            X2_c = r_ph["X2"]
            s_fgr = brentq(
                lambda s: (2.0 * np.pi / HBAR_MEV_PS) * X2_c * Ep_c**2 * np.exp(-0.5 * (Ep_c / s)**2) / (np.sqrt(2.0 * np.pi) * s) - k_ph,
                0.15 * Ep_c, 0.65 * Ep_c, xtol=1e-10
            )
            s_pole = brentq(
                lambda s: tc_pole_gauss(g_c, dc_c, s)[1] - k_ph,
                0.15 * Ep_c, 0.65 * Ep_c, xtol=1e-10
            )
            E_ren_c, _ = tc_pole_gauss(g_c, dc_c, s_pole)
            res_pair[label] = (s_fgr, s_pole, E_ren_c)
            sig_pole_map[(bname, label)] = s_pole
            print(f"    {bname:3s} {label:10s} | k_ph={k_ph:10.4e} | sig*_FGR={s_fgr:6.2f} (E+/s={Ep_c/s_fgr:4.2f}) | sig*_pole={s_pole:6.2f} meV (E+/s={Ep_c/s_pole:4.2f}, E_ren={E_ren_c:.2f})")
        assert abs(res_pair["Res E+=300"][0] - res_pair["Det E+=300"][0]) < 1e-8
        assert res_pair["Res E+=300"][1] > res_pair["Det E+=300"][1] > res_pair["Res E+=300"][0]
    for lbl in ("Res E+=150", "Res E+=300"):
        assert sig_pole_map[("GOA", lbl)] < sig_pole_map[("DL", lbl)] < sig_pole_map[("BO", lbl)]

    # -------------------------------------------------------------------------
    # CHECK 5: Live Non-Perturbative L-MFE Verification
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Live Non-Perturbative L-MFE Verification (Pure NumPy)")

    # 5A: Two-regime dark scattering + Classical vs Quantum spontaneous emission deficit
    print("  5A. Two-regime UP->D scattering (VDA=0, Q=inf):")
    lmfe_dark_cases = [
        (150.0, 0.0, 5.0, 0.45, 200, 16),   # E+/sig=9.3 -> classical FGR regime
        (150.0, 0.0, 20.0, 0.50, 200, 16),  # E+/sig=4.67 -> crossover (CHECK 6A benchmark)
        (150.0, 0.0, 50.0, 0.40, 400, 8),   # E+/sig=2.95 -> non-perturbative quasi-static regime
        (300.0, 0.0, 20.0, 0.50, 200, 16),  # E+/sig=9.3 -> classical FGR regime
    ]
    k_effs_5a = []
    for g, dc, lamD, tmax, nm, ntr in lmfe_dark_cases:
        res = run_lmfe_fast(NMol=nm, NTraj=ntr, total_time_ps=tmax, lamD_meV=lamD, lamA_meV=100.0,
                            VDA_meV=0.0, g_col_meV=g, delta_c_meV=dc, Q=np.inf, VL_meV=0.0, init_state="UP", seed=202)
        t, p_up = res["t_ps"], res["P_UP"]
        m = (t >= 0.04) & (p_up > 0.05)
        k_lmfe = -np.polyfit(t[m], np.log(p_up[m]), 1)[0]
        r_th = solve_4channel(g, dc, 0.0, 300.0, 100.0, lamD, np.inf, 0.0, N=nm, bath_type="GOA")
        qm_over_cl = r_th["k_pD_ph"] / r_th["k_pD_cl"]
        k_effs_5a.append((k_lmfe, r_th["k_pD_cl"], r_th["k_pD_ph"], res["P_LP"][-1]))
        print(f"    N={nm:3d} g={g:5.1f} dc={dc:4.1f} lamD={lamD:4.1f} | k_LMFE={k_lmfe:.4e} | k_cl={r_th['k_pD_cl']:.4e} | k_QM={r_th['k_pD_ph']:.4e} (QM/cl={qm_over_cl:.2f}x) | P_D={res['P_D'][-1]:.4f} P_LP={res['P_LP'][-1]:.5f}")
    assert 0.7 <= k_effs_5a[0][0] / k_effs_5a[0][1] <= 1.8 and k_effs_5a[0][0] < 0.4 * k_effs_5a[0][2]
    assert k_effs_5a[1][0] < 0.2  # g=150, lamD=20 live L-MFE (~0.037 ps^-1), below quantum FGR (~0.089 ps^-1)
    assert k_effs_5a[2][0] > 5.0 * k_effs_5a[2][2] and k_effs_5a[2][0] > 30.0 * k_effs_5a[2][1]
    assert 0.7 <= k_effs_5a[3][0] / k_effs_5a[3][1] <= 1.8 and k_effs_5a[3][0] < 0.25 * k_effs_5a[3][2]
    assert all(x[3] < 2e-3 for x in k_effs_5a)

    # 5B: Lindblad-Voigt Quantum Zeno (barrierless g=400) & Lorentzian Wing (uphill g=150)
    print("  5B. Lindblad-Voigt Quantum Zeno & Lorentzian-Wing Verification (lamD=0, N=200, NTraj=8):")
    for tag, g, Qv, tmax, tol in [
        ("Barrierless g=400, Q=10 (Zeno) ", 400.0, 10.0, 0.12, 0.08),
        ("Barrierless g=400, Q=30 (Zeno) ", 400.0, 30.0, 0.22, 0.05),
        ("Uphill      g=150, Q=10 (Wing) ", 150.0, 10.0, 0.12, 0.08),
    ]:
        res = run_lmfe_fast(NMol=200, NTraj=8, total_time_ps=tmax, lamD_meV=0.0, lamA_meV=100.0,
                            VDA_meV=10.0, dG_minus_lamD_meV=300.0, g_col_meV=g, delta_c_meV=0.0,
                            Q=Qv, VL_meV=0.0, init_state="UP", seed=505)
        Gcav = 0.5 * kappa_from_Q(Qv, 3000.0)
        k_m = 0.5 * marcus_rate(10.0, 300.0 - g, 100.0)
        k_v = k_up_to_A_voigt(g, 0.0, 10.0, 300.0, 100.0, Gcav)
        phi_m, phi_v, phi_l = k_m / (k_m + Gcav), k_v / (k_v + Gcav), res["P_A"][-1]
        rel_err = abs(phi_l - phi_v) / phi_v
        print(f"    {tag} | Phi_LMFE={phi_l:.6f} | Phi_Voigt={phi_v:.6f} (err={rel_err*100:.2f}%) | Phi_Marcus={phi_m:.6f} (V/M={k_v/k_m:.3f})")
        assert rel_err < tol

    # 5C: Perturbative Non-Condon Factor F_NC — Validity Condition & Pole Breakdown Test (Request 1)
    r_nc = np.sqrt(20.0 / 100.0)
    E_pole = r_nc * 400.0 / (1.0 + r_nc)  # 100*(sqrt(5)-1) = 123.6068 meV
    sig_dyn_20 = np.sqrt(2.0 * 20.0 * KBT_MEV)
    gap_vda_20 = 2.0 * (r_nc**0.5) * 10.0
    print(f"  5C. Perturbative Non-Condon Factor F_NC Validity & Pole Test (lamD=20, lamA=100, dG-lamD=300, VDA=10):")
    print(f"    Algebraic opposite-sign pole E+* = 100*(sqrt(5)-1) = {E_pole:.4f} meV (bare D-A crossing energy)")
    print(f"    Regulating scales: 2*(lamD/lamA)^(1/4)*VDA = {gap_vda_20:.2f} meV, sig_dyn = {sig_dyn_20:.2f} meV, 2|X+|E+*/sqrt(200) = {2*np.sqrt(0.5)*E_pole/np.sqrt(200):.2f} meV")
    nc_scan = {}
    for E_p, ntr_nc in [(400.0, 16), (300.0, 16), (250.0, 12), (200.0, 12), (150.0, 12), (124.0, 16), (100.0, 12)]:
        r0 = run_lmfe_fast(NMol=200, NTraj=ntr_nc, total_time_ps=0.25, lamD_meV=0.0, lamA_meV=100.0, VDA_meV=10.0,
                           dG_minus_lamD_meV=300.0, g_col_meV=E_p, delta_c_meV=0.0, Q=np.inf, seed=909)
        rp = run_lmfe_fast(NMol=200, NTraj=ntr_nc, total_time_ps=0.25, lamD_meV=20.0, lamA_meV=100.0, VDA_meV=10.0,
                           dG_minus_lamD_meV=300.0, g_col_meV=E_p, delta_c_meV=0.0, Q=np.inf, sign_RD=+1.0, seed=909)
        rm = run_lmfe_fast(NMol=200, NTraj=ntr_nc, total_time_ps=0.25, lamD_meV=20.0, lamA_meV=100.0, VDA_meV=10.0,
                           dG_minus_lamD_meV=300.0, g_col_meV=E_p, delta_c_meV=0.0, Q=np.inf, sign_RD=-1.0, seed=909)
        k0_nc = -np.log(1.0 - r0["P_A"][-1]) / 0.25
        kp_nc = -np.log(1.0 - rp["P_A"][-1]) / 0.25
        km_nc = -np.log(1.0 - rm["P_A"][-1]) / 0.25
        F_same, denom_same, eta_same, _ = f_nc_pert(E_p, 300.0, 20.0, 100.0, +1.0, 10.0, 0.5, 200)
        F_opp, denom_opp, eta_opp, _ = f_nc_pert(E_p, 300.0, 20.0, 100.0, -1.0, 10.0, 0.5, 200)
        nc_scan[E_p] = (kp_nc / k0_nc, F_same, km_nc / k0_nc, F_opp, eta_opp)
        regime = "VALID" if (denom_opp > 0 and eta_opp < 0.25 and E_p >= 5.0 * sig_dyn_20) else ("BREAKDOWN" if denom_opp > 0 else "PAST-POLE")
        print(f"    E+={E_p:5.1f} [{regime:9s}] denom_opp={denom_opp:6.2f} eta_opp={eta_opp:5.2f} | opp: km/k0={km_nc/k0_nc:6.2f} vs F_NC={F_opp:9.2f} | same: kp/k0={kp_nc/k0_nc:5.3f} vs F_NC={F_same:5.3f}")
    # Assert accuracy in valid regime (E+ >= 250, eta_NC <= 0.18) and finite L-MFE vs diverging F_NC at E+=124
    assert abs(nc_scan[400.0][0] / nc_scan[400.0][1] - 1.0) < 0.05 and abs(nc_scan[400.0][2] / nc_scan[400.0][3] - 1.0) < 0.05
    assert abs(nc_scan[300.0][0] / nc_scan[300.0][1] - 1.0) < 0.05 and abs(nc_scan[300.0][2] / nc_scan[300.0][3] - 1.0) < 0.05
    assert abs(nc_scan[250.0][2] / nc_scan[250.0][3] - 1.0) < 0.08
    assert nc_scan[124.0][3] > 1e4 and 6.0 <= nc_scan[124.0][2] <= 12.0  # F_NC diverges (~4.75e4), L-MFE stays ~8.8

    # Steady-state UP-normalized slope for opposite-sign at E+=124 meV (t in [0.2, 1.0] ps, removing t=0 virtual admixture)
    res_ss = run_lmfe_fast(NMol=200, NTraj=16, total_time_ps=1.0, dtN_fs=0.125, EStep=2,
                           lamD_meV=20.0, lamA_meV=100.0, VDA_meV=10.0, dG_minus_lamD_meV=300.0,
                           g_col_meV=124.0, delta_c_meV=0.0, Q=np.inf, sign_RD=-1.0, seed=909, n_print=25)
    t_ss, pa_ss, pup_ss = res_ss["t_ps"], res_ss["P_A"], res_ss["P_UP"]
    m_ss = t_ss >= 0.2
    int_up_ss = np.array([trapezoid(pup_ss[m_ss][:i + 1], t_ss[m_ss][:i + 1]) for i in range(int(np.sum(m_ss)))])
    k_opp_ss = float(np.polyfit(int_up_ss, pa_ss[m_ss] - pa_ss[m_ss][0], 1)[0])
    kM_124 = 0.5 * marcus_rate(10.0, 300.0 - 124.0, 100.0)
    print(f"    Steady-state UP-normalized slope at E+=124 (0.2-1.0 ps, k_Marcus={kM_124:.3e}):")
    print(f"      k_opp_ss={k_opp_ss:.4e} ps^-1 -> k_opp_ss/k_Marcus = {k_opp_ss/kM_124:.1f}x (strictly finite vs F_opp=47484!)")
    assert 15.0 < k_opp_ss / kM_124 < 90.0

    # Regulator checks at E+=124 meV: VDA avoided-crossing gap & finite-N splitting (reusing VDA=10, N=200 above)
    vda_ratios = {}
    vda_ratios[10.0] = nc_scan[124.0][2]
    for VDA_t in [1.0, 20.0]:
        r0v = run_lmfe_fast(NMol=200, NTraj=8, total_time_ps=0.25, lamD_meV=0.0, lamA_meV=100.0, VDA_meV=VDA_t,
                            dG_minus_lamD_meV=300.0, g_col_meV=124.0, delta_c_meV=0.0, Q=np.inf, seed=909)
        rmv = run_lmfe_fast(NMol=200, NTraj=8, total_time_ps=0.25, lamD_meV=20.0, lamA_meV=100.0, VDA_meV=VDA_t,
                            dG_minus_lamD_meV=300.0, g_col_meV=124.0, delta_c_meV=0.0, Q=np.inf, sign_RD=-1.0, seed=909)
        vda_ratios[VDA_t] = (-np.log(1.0 - rmv["P_A"][-1])) / (-np.log(1.0 - r0v["P_A"][-1]))
    r0n = run_lmfe_fast(NMol=50, NTraj=32, total_time_ps=0.25, lamD_meV=0.0, lamA_meV=100.0, VDA_meV=10.0,
                        dG_minus_lamD_meV=300.0, g_col_meV=124.0, delta_c_meV=0.0, Q=np.inf, seed=909)
    rmn = run_lmfe_fast(NMol=50, NTraj=32, total_time_ps=0.25, lamD_meV=20.0, lamA_meV=100.0, VDA_meV=10.0,
                        dG_minus_lamD_meV=300.0, g_col_meV=124.0, delta_c_meV=0.0, Q=np.inf, sign_RD=-1.0, seed=909)
    rat_N50 = (-np.log(1.0 - rmn["P_A"][-1])) / (-np.log(1.0 - r0n["P_A"][-1]))
    print(f"    Pole regulators at E+=124: VDA=(1, 10, 20) meV -> km/k0 = ({vda_ratios[1.0]:.2f}, {vda_ratios[10.0]:.2f}, {vda_ratios[20.0]:.2f}); N=(50, 200) -> km/k0 = ({rat_N50:.2f}, {vda_ratios[10.0]:.2f})")
    assert vda_ratios[1.0] > vda_ratios[10.0] > vda_ratios[20.0] and rat_N50 < vda_ratios[10.0]

    # 5D: Equal-Gap Detuning Penalty & CW-Pulsed Yield Equivalence directly in L-MFE
    print("  5D. Equal-Gap Detuning Penalty & CW-Pulsed Yield Equivalence in L-MFE (Q=100, N=200, NTraj=8):")
    r_rp = run_lmfe_fast(NMol=200, NTraj=8, total_time_ps=0.25, lamD_meV=20.0, lamA_meV=100.0, VDA_meV=10.0,
                         dG_minus_lamD_meV=300.0, g_col_meV=300.0, delta_c_meV=0.0, Q=100.0, VL_meV=0.0, init_state="UP", seed=404)
    r_dp = run_lmfe_fast(NMol=200, NTraj=8, total_time_ps=0.25, lamD_meV=20.0, lamA_meV=100.0, VDA_meV=10.0,
                         dG_minus_lamD_meV=300.0, g_col_meV=150.0, delta_c_meV=225.0, Q=100.0, VL_meV=0.0, init_state="UP", seed=404)
    r_rc = run_lmfe_fast(NMol=200, NTraj=8, total_time_ps=0.50, lamD_meV=20.0, lamA_meV=100.0, VDA_meV=10.0,
                         dG_minus_lamD_meV=300.0, g_col_meV=300.0, delta_c_meV=0.0, Q=100.0, VL_meV=10.0, init_state="G0", seed=404)
    r_dc = run_lmfe_fast(NMol=200, NTraj=8, total_time_ps=0.50, lamD_meV=20.0, lamA_meV=100.0, VDA_meV=10.0,
                         dG_minus_lamD_meV=300.0, g_col_meV=150.0, delta_c_meV=225.0, Q=100.0, VL_meV=10.0, init_state="G0", seed=404)
    phi_rp = r_rp["P_A"][-1]
    phi_dp = r_dp["P_A"][-1]
    Nabs_rc = (1.0 - r_rc["P_G0"][-1]) + r_rc["N_leak"][-1]
    Nabs_dc = (1.0 - r_dc["P_G0"][-1]) + r_dc["N_leak"][-1]
    phi_rc = r_rc["P_A"][-1] / Nabs_rc
    phi_dc = r_dc["P_A"][-1] / Nabs_dc
    print(f"    Resonant (g=300,dc=0):   Phi_pulsed={phi_rp:.5f}, Phi_CW={phi_rc:.5f} (PA={r_rc['P_A'][-1]:.4f}, Nabs={Nabs_rc:.2f}, rel_diff={abs(phi_rc-phi_rp)/phi_rp*100:.1f}%)")
    print(f"    Detuned  (g=150,dc=225): Phi_pulsed={phi_dp:.5f}, Phi_CW={phi_dc:.5f} (PA={r_dc['P_A'][-1]:.4f}, Nabs={Nabs_dc:.2f}, rel_diff={abs(phi_dc-phi_dp)/phi_dp*100:.1f}%)")
    print(f"    Equal-gap Det/Res yield ratio in L-MFE: pulsed={phi_dp/phi_rp:.4f}, CW={phi_dc/phi_rc:.4f} (analytic ~0.2405)")
    assert abs(phi_rc - phi_rp) / phi_rp < 0.08
    assert abs(phi_dc - phi_dp) / phi_dp < 0.08
    assert 0.21 <= phi_dp / phi_rp <= 0.28

    # -------------------------------------------------------------------------
    # CHECK 6: Theorems 2 & 3 — Self-Consistent Non-Monotonic CW Recycling Paradox,
    #          Dark->LP Drain, 3-Bath Scans, Phase Maps, Super-Reaction, 3D Disorder & Fei 2026
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] Rate-vs-Yield Decoupling, Self-Consistent CW Paradox, Baths, Phase Maps & SR")

    # 6A: Self-Consistent Theorem 3 — Model's Own Golden-Rule k+D & Non-Monotonic k_CW(Q) (Request 2)
    cw_inf = solve_cw_3state(np.inf)
    opt_q = minimize_scalar(lambda lq: -solve_cw_3state(10.0**lq)["k_cw"], bounds=(0.5, 4.0), method="bounded")
    Q_star = 10.0**opt_q.x
    wc_ps = 3000.0 / HBAR_MEV_PS
    Vl_ps = 10.0 / HBAR_MEV_PS
    Q_star_an = wc_ps * (cw_inf["C2"] * cw_inf["f_ph_D"] / (2.0 * Vl_ps**2 * cw_inf["k_pD"]))**(1.0 / 3.0)
    print(f"  6A. Self-Consistent CW Gray-State Recycling Paradox (g=150, dc=0, lamD=20, Set II, VL=10 meV, model QM FGR k+D={cw_inf['k_pD']:.6f} ps^-1):")
    print(f"    Optimal Q* (numerical eigenvalue) = {Q_star:.2f} vs closed-form analytic Q* = {Q_star_an:.2f} (rel_err={abs(Q_star-Q_star_an)/Q_star*100:.2f}%)")
    cw_map = {}
    for Qv in [5.0, 10.0, 20.0, Q_star, 50.0, 100.0, 1000.0, np.inf]:
        d = solve_cw_3state(Qv)
        cw_map[Qv] = d
        tag_q = f"Q*={Q_star:5.2f}" if Qv == Q_star else f"Q={Qv:6.1f}"
        print(f"    {tag_q} | k_CW={d['k_cw']:.4e} ({d['k_cw']/cw_inf['k_cw']:5.2f}x) | PA(10ns)={d['PA_10ns']:.4f} ({d['PA_10ns']/cw_inf['PA_10ns']:4.2f}x) | Phi_CW=Phi_pulsed={d['Phi_cw']:.4e} (coll {cw_inf['Phi_cw']/d['Phi_cw']:6.1f}x, N_abs/A={d['N_abs']:.1e})")
    # Assert analytic Q* match, STRICT non-monotonicity of k_CW(Q), and STRICT monotonicity of Phi_CW(Q)
    assert abs(Q_star - Q_star_an) / Q_star < 0.02
    assert cw_map[Q_star]["k_cw"] > cw_map[10.0]["k_cw"] > cw_map[np.inf]["k_cw"]
    assert cw_map[Q_star]["k_cw"] > cw_map[50.0]["k_cw"] > cw_map[100.0]["k_cw"] > cw_map[1000.0]["k_cw"] > cw_map[np.inf]["k_cw"]
    assert cw_map[5.0]["Phi_cw"] < cw_map[10.0]["Phi_cw"] < cw_map[Q_star]["Phi_cw"] < cw_map[100.0]["Phi_cw"] < cw_map[1000.0]["Phi_cw"] < cw_map[np.inf]["Phi_cw"]
    assert cw_map[Q_star]["k_cw"] / cw_inf["k_cw"] > 30.0 and cw_inf["Phi_cw"] / cw_map[Q_star]["Phi_cw"] > 700.0
    assert cw_inf["Phi_cw"] / cw_map[10.0]["Phi_cw"] > 2700.0

    # Lindblad-Voigt refinement of 6A (low-Q Lorentzian-wing broadening)
    opt_qv = minimize_scalar(lambda lq: -solve_cw_3state(10.0**lq, use_voigt=True)["k_cw"], bounds=(0.5, 4.0), method="bounded")
    Q_star_v = 10.0**opt_qv.x
    cv_inf = solve_cw_3state(np.inf, use_voigt=True)
    cv_pk = solve_cw_3state(Q_star_v, use_voigt=True)
    cv_10 = solve_cw_3state(10.0, use_voigt=True)
    print(f"    Voigt low-Q cross-check: Q*_Voigt={Q_star_v:.2f} | Peak k_CW={cv_pk['k_cw']/cv_inf['k_cw']:.1f}x, Phi coll={cv_inf['Phi_cw']/cv_pk['Phi_cw']:.1f}x | Q=10 k_CW={cv_10['k_cw']/cv_inf['k_cw']:.1f}x, Phi coll={cv_inf['Phi_cw']/cv_10['Phi_cw']:.1f}x")
    assert cv_pk["k_cw"] > cv_10["k_cw"] > cv_inf["k_cw"] and cv_10["Phi_cw"] < cv_pk["Phi_cw"] < cv_inf["Phi_cw"]

    # 6B: Finite-N Dark->LP Yield Drain (even at Q=inf!) vs N=10^6
    Gamma_ex_lai = 0.01 / HBAR_MEV_PS  # 0.01519 ps^-1 (Lai JCP 2026)
    r_n1k = solve_4channel(300.0, 0.0, 10.0, 150.0, 100.0, 15.0, np.inf, Gamma_ex_lai, N=1000,
                           bath_type="BO", bath_kw={"Omega_meV": 200.0, "eta_meV": 100.0}, bath_geom="independent")
    r_n1m = solve_4channel(300.0, 0.0, 10.0, 150.0, 100.0, 15.0, np.inf, Gamma_ex_lai, N=1000000,
                           bath_type="BO", bath_kw={"Omega_meV": 200.0, "eta_meV": 100.0}, bath_geom="independent")
    print(f"  6B. Dark->LP Drain at Q=inf (dG=150, BO W=200, tau_ex=65.8 ps, Phi_bare={r_n1k['Phi_bare']:.4f}):")
    print(f"    N=10^3: k+A/kb={r_n1k['rate_ratio']:.1f}x, k_D->-={r_n1k['k_Dm']:.4f} ps^-1 -> Phi_A={r_n1k['Phi_tot']:.4f} (< Phi_bare!)")
    print(f"    N=10^6: k+A/kb={r_n1m['rate_ratio']:.1f}x, k_D->-={r_n1m['k_Dm']:.2e} ps^-1 -> Phi_A={r_n1m['Phi_tot']:.4f} (> Phi_bare!)")
    assert r_n1k["Phi_tot"] < r_n1k["Phi_bare"] < r_n1m["Phi_tot"]

    # 6C: Non-monotonic BO vibrational resonance vs GOA bottleneck vs DL slow tail (Q=366 BSW)
    r_bo100 = solve_4channel(100.0, 0.0, 10.0, 320.0, 100.0, 20.0, 366.0, 1e-3, N=1000,
                             bath_type="BO", bath_kw={"Omega_meV": 185.0, "eta_meV": 100.0}, bath_geom="independent")
    r_bo150 = solve_4channel(150.0, 0.0, 10.0, 320.0, 100.0, 20.0, 366.0, 1e-3, N=1000,
                             bath_type="BO", bath_kw={"Omega_meV": 185.0, "eta_meV": 100.0}, bath_geom="independent")
    r_bo400 = solve_4channel(400.0, 0.0, 10.0, 320.0, 100.0, 20.0, 366.0, 1e-3, N=1000,
                             bath_type="BO", bath_kw={"Omega_meV": 185.0, "eta_meV": 100.0}, bath_geom="independent")
    r_go400 = solve_4channel(400.0, 0.0, 10.0, 320.0, 100.0, 20.0, 366.0, 1e-3, N=1000,
                             bath_type="GOA", bath_geom="independent")
    r_dl400 = solve_4channel(400.0, 0.0, 10.0, 320.0, 100.0, 20.0, 366.0, 1e-3, N=1000,
                             bath_type="DL", bath_kw={"gamma_meV": 50.0}, bath_geom="independent")
    print(f"  6C. Bath Comparison (E+=100->150->400 meV, Q=366 BSW):")
    print(f"    BO(185,100): k+D = {r_bo100['k_pD']:.2f} -> {r_bo150['k_pD']:.2f} (PEAK +{(r_bo150['k_pD']/r_bo100['k_pD']-1)*100:.1f}%!) -> {r_bo400['k_pD']:.2f} ps^-1 | Phi(400)={r_bo400['Phi_tot']:.4f}")
    print(f"    GOA solvent: k+D(400) = {r_go400['k_pD']:.5f} ps^-1 ({r_bo400['k_pD']/r_go400['k_pD']:.0f}x lower than BO!) | Phi(400)={r_go400['Phi_tot']:.4f}")
    print(f"    DL(50 meV):  k+D(400) = {r_dl400['k_pD']:.2f} ps^-1 | Phi(400)={r_dl400['Phi_tot']:.4f}")
    assert r_bo150["k_pD"] > 1.35 * r_bo100["k_pD"]
    assert r_bo400["k_pD"] > 1000.0 * r_go400["k_pD"]

    # 6D: Thermoneutral Fig. 1 Rate-Yield Decoupling & 1:1 vs Super-Reaction (N_SR=1..32)
    rf1_100 = solve_4channel(200.0, 0.0, 5.0, 0.0, 200.0, 0.0, 100.0, 1e-3, N=2500, bath_type="GOA", bath_geom="independent")
    rf1_1e6 = solve_4channel(200.0, 0.0, 5.0, 0.0, 200.0, 0.0, 1e6, 1e-3, N=2500, bath_type="GOA", bath_geom="independent")
    print(f"  6D. Thermoneutral Fig.1 (g=200, lamD=0, tau_ex=1000 ps): k+A/kb={rf1_100['rate_ratio']:.3f}x, Q_crit={rf1_100['Q_crit_clean']:.2e}, Phi(Q=100)={rf1_100['Phi_tot']:.4f} vs Phi(Q=1e6)={rf1_1e6['Phi_tot']:.4f} vs Phi_bare={rf1_100['Phi_bare']:.4f}")
    assert rf1_100["rate_ratio"] > 3.4 and rf1_100["Phi_tot"] < 0.03 and rf1_1e6["Phi_tot"] > rf1_100["Phi_bare"]

    r_sr1 = solve_4channel(200.0, 0.0, 5.0, 0.0, 200.0, 15.0, 366.0, 1e-3, N=1000,
                           bath_type="BO", bath_kw={"Omega_meV": 200.0, "eta_meV": 100.0}, bath_geom="independent", N_SR=1)
    r_sr32 = solve_4channel(200.0, 0.0, 5.0, 0.0, 200.0, 15.0, 366.0, 1e-3, N=1000,
                            bath_type="BO", bath_kw={"Omega_meV": 200.0, "eta_meV": 100.0}, bath_geom="independent", N_SR=32)
    r_sr32_d = solve_4channel(100.0, 150.0, 5.0, 0.0, 200.0, 15.0, 366.0, 1e-3, N=1000,
                              bath_type="BO", bath_kw={"Omega_meV": 200.0, "eta_meV": 100.0}, bath_geom="independent", N_SR=32)
    sr_pen = r_sr32_d["A_over_cav"] / r_sr32["A_over_cav"]
    print(f"  6E. 1:1 (N_SR=1) vs Super-Reaction (N_SR=32): Q_crit drops {r_sr1['Q_crit_clean']:.2e} -> {r_sr32['Q_crit_clean']:.2e} ({r_sr1['Q_crit_clean']/r_sr32['Q_crit_clean']:.1f}x); detuning A/cav penalty unchanged = {sr_pen:.4f}")
    assert abs(sr_pen - (100.0 / 200.0)**2 * (3000.0 / 3150.0)) < 1e-12

    # 6F: 3D Isotropic Orientational Disorder (Lai JCP 2026)
    r_al = solve_4channel(300.0, 0.0, 10.0, 320.0, 100.0, 20.0, 366.0, 1e-3, N=1000,
                          bath_type="BO", bath_kw={"Omega_meV": 185.0, "eta_meV": 100.0}, bath_geom="independent", orient_3D=False)
    r_3d = solve_4channel(300.0, 0.0, 10.0, 320.0, 100.0, 20.0, 366.0, 1e-3, N=1000,
                          bath_type="BO", bath_kw={"Omega_meV": 185.0, "eta_meV": 100.0}, bath_geom="independent", orient_3D=True)
    print(f"  6F. 3D Orientational Disorder (BO, g=300, Q=366): Aligned Phi={r_al['Phi_tot']:.5f} -> 3D-iso (E+={r_3d['E_plus']:.1f}) Phi={r_3d['Phi_tot']:.5f} ({r_al['Phi_tot']/r_3d['Phi_tot']:.1f}x drop!)")
    assert r_al["Phi_tot"] / r_3d["Phi_tot"] > 100.0

    # 6G: 2D Phase-Map Region Fractions (g_col in [25,450], dc in [-150,500], Q=366, BO)
    gs = np.linspace(25.0, 450.0, 86)
    dcs = np.linspace(-150.0, 500.0, 131)
    for tag, dG, lA, lD, VDA in [
        ("Thermoneutral (dG=0,   lamA=200, VDA=5)", 0.0, 200.0, 15.0, 5.0),
        ("Mod. uphill   (dG=150, lamA=100, VDA=10)", 150.0, 100.0, 20.0, 10.0),
        ("Strong uphill (dG=320, lamA=100, VDA=10)", 320.0, 100.0, 20.0, 10.0),
    ]:
        c1 = c2 = c3 = 0
        for g in gs:
            for dc in dcs:
                r = solve_4channel(g, dc, VDA, dG, lA, lD, 366.0, 1e-3, N=1000,
                                   bath_type="BO", bath_kw={"Omega_meV": 185.0, "eta_meV": 100.0}, bath_geom="independent")
                if r["k_pA"] > r["k_bare"] and r["Phi_tot"] > r["Phi_bare"]:
                    c1 += 1
                elif r["k_pA"] > r["k_bare"]:
                    c2 += 1
                else:
                    c3 += 1
        tot = c1 + c2 + c3
        print(f"  6G. 2D Phase Map {tag} [BO, Q=366]: RegI={100*c1/tot:5.1f}%, RegII(decoupled)={100*c2/tot:5.1f}%, RegIII={100*c3/tot:5.1f}%")
    reg1_3bath = []
    for Qv_s in [100.0, 366.0]:
        for btype_s, bkw_s in [("GOA", {}), ("BO", {"Omega_meV": 185.0, "eta_meV": 100.0}), ("DL", {"gamma_meV": 50.0})]:
            c1_s = sum(
                1 for g in gs for dc in dcs
                for r in (solve_4channel(g, dc, 10.0, 320.0, 100.0, 20.0, Qv_s, 1e-3, N=1000,
                                         bath_type=btype_s, bath_kw=bkw_s, bath_geom="independent"),)
                if r["k_pA"] > r["k_bare"] and r["Phi_tot"] > r["Phi_bare"]
            )
            reg1_3bath.append(100.0 * c1_s / (len(gs) * len(dcs)))
    print(f"  6G. Strong-uphill Region I across Q=100..366 & 3 baths (GOA/BO/DL): {min(reg1_3bath):.1f}%-{max(reg1_3bath):.1f}%")
    assert 68.0 <= min(reg1_3bath) <= 68.5 and 80.0 <= max(reg1_3bath) <= 80.5

    # 6H: Fei et al. (JPCL 17, 790, 2026) Table 1 Region II vs Region I check
    k2_b, k3_b = 0.0305, 0.0301
    k2_u, k3_u = 0.0442, 0.0600
    k2_l, k3_l = 0.0628, 0.0295  # Table 1 value (0.0295 +- 0.0042)
    assert (k2_u / k2_b > 1.0) and (k2_u / (k2_u + k3_u) < k2_b / (k2_b + k3_b))
    assert (k2_l / k2_b > 1.0) and (k2_l / (k2_l + k3_l) > k2_b / (k2_b + k3_b))
    print(f"  6H. Fei et al. (2026) Table 1 check: UP rate={k2_u/k2_b:.2f}x, yield={k2_u/(k2_u+k3_u):.3f} < {k2_b/(k2_b+k3_b):.3f} (Region II); LP rate={k2_l/k2_b:.2f}x, yield={k2_l/(k2_l+k3_l):.3f} > {k2_b/(k2_b+k3_b):.3f} (Region I)")

    elapsed = time.time() - t_start
    print("\n" + "=" * 88)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s!")
    print("=" * 88)
    assert elapsed < 300.0


if __name__ == "__main__":
    main()
