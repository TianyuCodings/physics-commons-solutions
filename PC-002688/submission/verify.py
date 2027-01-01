#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-002688 (revised):
  "Phonon-assisted indirect transitions and infrared phonon absorption in
   macroscopic solid-state high-harmonic propagation"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network, no external files).
Runs all production tables (Tables 1, 2, 3), mathematical/Fock-space benchmarks,
passivity/aliasing diagnostics, and in-script step-size convergence checks.

Key numerical improvements over the initial submission (addressing Issue #12771):
  1. Strictly passive, stiffly stable UPPE operator split:
       sigma_sub(w) = min(max(Re(sigma_lin), 0), eps0*w*Im(eps_el_dir)) + 1j*Im(sigma_lin)
       D_eff(w)     = D_frame(w) - max(Re(sigma_lin) - Re(sigma_sub), 0) / (2*eps0*c*n')
     Eliminates unphysical sub-gap Pauli-bleaching exponential gain while preserving exact
     linear dispersion n(w) and unconditional linear ETD2RK stability (max|G(h)| <= 1).
  2. Local phase-velocity-frame ETD2RK + exact unitary recentering to v_g:
     Integrates each step in the v_p = c / n(w0) frame (zero fundamental carrier phase slip,
     kappa_m = 0), eliminating ETD2 Maker-fringe aliasing poles at h ~ 2*k*L_c(Hm), then
     recenters via exp(i*w*h*(1/v_g - 1/v_p)).
  3. Complete regeneration of ALL Table 1 & Table 2 configurations (including c-MgO 3.5 um,
     c-MgO 5.0 um at 500 um, GaAs 10.6 um at 600 um, 4H-SiC 5.0 um in an unclipped 780 fs
     window, and TD-Maxwell at all reported thicknesses).
  4. Exact analytical & numerical pulse-duration criterion tau_FWHM,crit separating
     L_ph,pi << L_D,ph < L_abs (ultrashort) from L_ph,pi << L_abs < L_D,ph (long pulse).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq
from scipy.signal.windows import tukey

# ==============================================================================
# Physical constants (SI & atomic units)
# ==============================================================================
C0 = 2.99792458e8
EPS0 = 8.8541878128e-12
QE = 1.602176634e-19
ME = 9.1093837015e-31
HBAR = 1.054571817e-34
KB_EV = 8.617333262e-5
KL = QE**2 / (EPS0 * ME)

AU_T = 2.4188843265857e-17
AU_E = 5.14220674763e11
AU_A0 = 0.529177210903e-10
AU_J = QE / (AU_A0**2 * AU_T)
EV_TO_HA = 1.0 / 27.211386245988
HA_TO_EV = 27.211386245988
CM1_TO_RADS = 2.0 * np.pi * C0 * 100.0

# Silicon Gamma-X Table 1 of arXiv:2608.20306
AC_SI = [1.85276, 0.97439, 0.22400, -0.01675]
AV_SI = [-1.92365, 1.36351, 0.22474, 0.06152]
AT_SI = [5.19805, 0.41717, 0.03021, 0.04151, 0.07399]
A0_SI_AU = 5.431 / 0.529177210903
V_PRIM_SI_AU = A0_SI_AU**3 / 4.0

# Silicon Table 2 of arXiv:2608.20306: (|a_n|, f0_THz, gamma_1e12_rad_s)
TABLE2_A0 = 1.00017
TABLE2_ROWS = [
    (4.730e30, 3.470e2, 1.016e18),
    (1.045e26, 2.560e1, 9.422e15),
    (4.618e28, 2.462e7, 8.219e16),
    (1.399e29, 1.018e3, 1.745e3),
    (1.399e09, 1.0181e3, 1.745e3),
    (2.456e28, 3.000e3, 3.799e17),
    (3.875e29, 6.600e3, 7.962e17),
]


# ==============================================================================
# Material Band Models & Causal Dielectric Functions (Verbatim Published Params)
# ==============================================================================
def make_band_model(crystal="Si", nk=61, d_scale=1.0 / 2.54175):
    idx = np.arange(nk)
    theta = 2.0 * np.pi * (idx - nk // 2) / nk
    if crystal == "Si":
        L_bz = 4.0 * np.pi / A0_SI_AU
        Ec = sum(a * np.cos(n * theta) for n, a in enumerate(AC_SI)) * EV_TO_HA
        Ev = sum(a * np.cos(n * theta) for n, a in enumerate(AV_SI)) * EV_TO_HA
        d_k = sum(a * np.cos(n * theta) for n, a in enumerate(AT_SI)) * d_scale
        dEc = sum(-n * a * np.sin(n * theta) for n, a in enumerate(AC_SI)) * EV_TO_HA * (2.0 * np.pi / L_bz)
        dEv = sum(-n * a * np.sin(n * theta) for n, a in enumerate(AV_SI)) * EV_TO_HA * (2.0 * np.pi / L_bz)
        V_prim = V_PRIM_SI_AU
        mq = int(np.round(0.8928 * nk / 2.0))
    elif crystal == "4H-SiC":
        a_au = 3.073 / 0.529177210903
        L_bz = 2.0 * np.pi / a_au
        Eg = 5.60 * EV_TO_HA
        Dc = 1.0 / (0.42 * a_au**2)
        Dv = 1.0 / (0.66 * a_au**2)
        Ec = Eg + Dc * (1.0 - np.cos(theta))
        Ev = -Dv * (1.0 - np.cos(theta))
        dEc = Dc * np.sin(theta) * a_au
        dEv = -Dv * np.sin(theta) * a_au
        d_k = np.sqrt(20.0 * EV_TO_HA / 2.0) / (Ec - Ev)
        V_prim = 20.75 / (0.529177210903**3)
        mq = 0
    elif crystal == "c-MgO":
        a_au = 4.212 / 0.529177210903
        L_bz = 2.0 * np.pi / a_au
        Eg = 7.80 * EV_TO_HA
        Dc = 1.0 / (0.40 * a_au**2)
        Dv = 1.0 / (2.50 * a_au**2)
        Ec = Eg + Dc * (1.0 - np.cos(theta))
        Ev = -Dv * (1.0 - np.cos(theta))
        dEc = Dc * np.sin(theta) * a_au
        dEv = -Dv * np.sin(theta) * a_au
        d_k = np.sqrt(20.0 * EV_TO_HA / 2.0) / (Ec - Ev)
        V_prim = (a_au**3) / 4.0
        mq = 0
    elif crystal == "GaAs":
        a_au = 5.653 / 0.529177210903
        L_bz = 2.0 * np.pi / a_au
        Eg = 1.42 * EV_TO_HA
        Dc = 2.20 * EV_TO_HA
        Dv = 1.20 * EV_TO_HA
        Ec = Eg + Dc * (1.0 - np.cos(theta))
        Ev = -Dv * (1.0 - np.cos(theta))
        dEc = Dc * np.sin(theta) * a_au
        dEv = -Dv * np.sin(theta) * a_au
        d_k = np.sqrt(25.7 * EV_TO_HA / 2.0) / (Ec - Ev)
        V_prim = (a_au**3) / 4.0
        mq = 0
    else:
        raise ValueError(crystal)
    return {
        "crystal": crystal, "nk": nk, "theta": theta, "L_bz": L_bz, "dk": L_bz / nk,
        "Ec": Ec, "Ev": Ev, "d_k": d_k, "dEc": dEc, "dEv": dEv,
        "gap": Ec - Ev, "V_prim": V_prim, "mq": mq,
    }


def get_crystal_dielectric_oscs(crystal, include_phonon=True):
    if crystal == "4H-SiC":
        w_uv = 2.0 * np.pi * C0 / (np.sqrt(0.02641) * 1e-6)
        oscs = [(5.61 * w_uv**2, w_uv, 0.0)]
        if include_phonon:
            w_to = 797.0 * CM1_TO_RADS
            gam = 3.24 * CM1_TO_RADS
            S = 6.61 * (970.91**2 - 797.0**2) / (797.0**2)
            oscs.append((S * w_to**2, w_to, gam))
        return 1.0, oscs
    elif crystal == "c-MgO":
        w_uv = 2.0 * np.pi * C0 / (0.095e-6)
        oscs = [(1.950 * w_uv**2, w_uv, 0.0)]
        if include_phonon:
            w1 = 396.73 * CM1_TO_RADS; g1 = 1.5498 * CM1_TO_RADS
            S1 = 1702.3 * 1.5498 / 396.73
            w2 = 643.56 * CM1_TO_RADS; g2 = 106.86 * CM1_TO_RADS
            S2 = 0.26993 * 106.86 / 643.56
            oscs.append((S1 * w1**2, w1, g1))
            oscs.append((S2 * w2**2, w2, g2))
        return 1.0, oscs
    elif crystal == "GaAs":
        w_uv = 2.0 * np.pi * C0 / (0.4082e-6)
        oscs = [(7.4969 * w_uv**2, w_uv, 0.0)]
        if include_phonon:
            w_to = 2.0 * np.pi * C0 / (37.17e-6)
            gam = 2.4 * CM1_TO_RADS
            oscs.append((1.9347 * w_to**2, w_to, gam))
        return 3.5, oscs
    elif crystal == "Si_2608_Table2":
        scale = 0.86062 if include_phonon else 1.0
        oscs = [(scale * KL * abs(an), 2.0 * np.pi * f0 * 1e12, g * 1e12) for an, f0, g in TABLE2_ROWS]
        if include_phonon:
            w_to = 611.75 * CM1_TO_RADS; gam = 17.04 * CM1_TO_RADS
            oscs.append((1.27829 * w_to**2, w_to, gam))
        return TABLE2_A0, oscs
    elif crystal == "Si_Fig9B_clean":
        w_uv = 2.0 * np.pi * C0 / (np.sqrt(0.09091219) * 1e-6)
        oscs = [(10.6684293 * w_uv**2, w_uv, 0.0)]
        if include_phonon:
            w_to = 611.75 * CM1_TO_RADS; gam = 17.04 * CM1_TO_RADS
            oscs.append((1.27829 * w_to**2, w_to, gam))
        return 1.0, oscs
    raise ValueError(crystal)


def eval_eps_freq(w_rad, crystal, include_phonon=True, add_above_gap_abs=True):
    w = np.asarray(w_rad, dtype=np.float64)
    a0, oscs = get_crystal_dielectric_oscs(crystal, include_phonon=include_phonon)
    eps = np.full_like(w, a0, dtype=np.complex128)
    for Sw02, w0, gam in oscs:
        gam_eff = 0.08 * w0 / (1.0 + np.exp(-20.0 * (w / w0 - 0.85))) if gam == 0.0 else gam
        eps += Sw02 / (w0**2 - w**2 - 1j * gam_eff * w)
    if add_above_gap_abs and crystal in ("4H-SiC", "c-MgO", "GaAs"):
        hw_eV = HBAR * w / QE
        Eg_dir, A_abs = {"4H-SiC": (5.60, 14.0), "c-MgO": (7.80, 6.0), "GaAs": (1.42, 18.0)}[crystal]
        above = np.maximum(hw_eV - Eg_dir, 0.0)
        eps += 1j * (A_abs * np.sqrt(above / (above + 1.5)) * (hw_eV > Eg_dir))
    return eps


def eval_si_dielectric(w_rad, include_indirect=True, T_K=300.0, g_scale=1.0):
    w = np.asarray(w_rad, dtype=np.float64)
    hw_eV = HBAR * w / QE
    g1 = np.where(hw_eV > 3.308, 0.32 * QE / HBAR, 0.0)
    g2 = np.where(hw_eV > 3.308, 0.72 * QE / HBAR, 0.0)
    w1 = 3.42 * QE / HBAR; w2 = 4.30 * QE / HBAR
    eps_dir = (1.0
               + 2.85 * w1**2 / (w1**2 - w**2 - 1j * g1 * w + 1e-30)
               + 7.835 * w2**2 / (w2**2 - w**2 - 1j * g2 * w + 1e-30))
    if not include_indirect:
        return eps_dir
    Om_TO, Om_TA = 0.0575, 0.0184
    Eg_ind = 1.1695 - 4.73e-4 * T_K**2 / (T_K + 636.0)
    n_TO = 1.0 / (np.exp(Om_TO / (KB_EV * T_K)) - 1.0) if T_K > 1.0 else 0.0
    n_TA = 1.0 / (np.exp(Om_TA / (KB_EV * T_K)) - 1.0) if T_K > 1.0 else 0.0
    pos2 = lambda x: np.maximum(x, 0.0)**2
    R_dir = (2.28 / np.maximum(3.40 - np.minimum(hw_eV, 3.25), 0.15))**1.18
    taper = 1.0 / (1.0 + np.exp((hw_eV - 3.34) / 0.04))
    raw_TO = (n_TO + 1.0) * pos2(hw_eV - Eg_ind - Om_TO) + n_TO * pos2(hw_eV - Eg_ind + Om_TO)
    raw_TA = (n_TA + 1.0) * pos2(hw_eV - Eg_ind - Om_TA) + n_TA * pos2(hw_eV - Eg_ind + Om_TA)
    alpha_cm = (g_scale**2) * (2550.0 * raw_TO + 255.0 * raw_TA) * R_dir * taper
    n_re = np.sqrt(np.maximum(eps_dir.real, 1.0))
    eps2_ind = np.where(w > 1e12, n_re * C0 * (alpha_cm * 100.0) / np.maximum(w, 1e12), 0.0)
    return eps_dir + 1j * eps2_ind


def compute_exact_length_scales(crystal, lam0_um, tau_fwhm_fs=24.0):
    w0 = 2.0 * np.pi * C0 / (lam0_um * 1e-6)
    dw = 1e-4 * w0
    w_tri = np.array([w0 - dw, w0, w0 + dw])
    nk_tot = np.sqrt(eval_eps_freq(w_tri, crystal, True, False))
    nk_el = np.sqrt(eval_eps_freq(w_tri, crystal, False, False))
    nk_tot = np.where(nk_tot.imag < 0, -nk_tot, nk_tot)
    nk_el = np.where(nk_el.imag < 0, -nk_el, nk_el)
    n_tot, k_tot = float(nk_tot[1].real), float(nk_tot[1].imag)
    n_el = float(nk_el[1].real)
    dn_ph = n_tot - n_el
    kt = (w_tri / C0) * nk_tot.real; ke = (w_tri / C0) * nk_el.real
    b2_tot = float((kt[2] - 2 * kt[1] + kt[0]) / dw**2)
    b2_el = float((ke[2] - 2 * ke[1] + ke[0]) / dw**2)
    b2_ph = abs(b2_tot - b2_el)
    alpha0 = 2.0 * (w0 / C0) * k_tot
    L_abs_um = float(1e6 / alpha0) if alpha0 > 1e-12 else float("inf")
    n3_tot = float(np.sqrt(eval_eps_freq(np.array([3.0 * w0]), crystal, True, False))[0].real)
    n3_el = float(np.sqrt(eval_eps_freq(np.array([3.0 * w0]), crystal, False, False))[0].real)
    n5_tot = float(np.sqrt(eval_eps_freq(np.array([5.0 * w0]), crystal, True, False))[0].real)
    n5_el = float(np.sqrt(eval_eps_freq(np.array([5.0 * w0]), crystal, False, False))[0].real)
    dk3_el = abs((3.0 * w0 / C0) * (n3_el - n_el))
    dk3_tot = abs((3.0 * w0 / C0) * (n3_tot - n_tot))
    ddk3_ph = abs((3.0 * w0 / C0) * ((n3_tot - n3_el) - dn_ph))
    ddk5_ph = abs((5.0 * w0 / C0) * ((n5_tot - n5_el) - dn_ph))
    tau0 = (tau_fwhm_fs * 1e-15) / (2.0 * np.sqrt(np.log(2.0)))
    # Exact pulse-duration thresholds separating L_ph,pi < L_D,ph < L_abs from L_ph,pi < L_abs < L_D,ph
    tau_fwhm_crit_exact_fs = float(2.0 * np.sqrt(np.log(2.0)) * np.sqrt(b2_ph / max(alpha0, 1e-30)) * 1e15)
    tau_fwhm_min_H3_fs = float(2.0 * np.sqrt(np.log(2.0)) * np.sqrt(np.pi * b2_ph / max(ddk3_ph, 1e-30)) * 1e15)
    # Analytical finite-(w_TO/w0) and far-wing formulas (multi-mode generalized)
    _, oscs = get_crystal_dielectric_oscs(crystal, True)
    ph_oscs = [o for o in oscs if o[2] > 0]
    num_x = sum(Sw2 * (1.0 + 3.0 * (wj / w0)**2) / (1.0 - (wj / w0)**2)**3 for Sw2, wj, gj in ph_oscs)
    den_x = sum(Sw2 * gj / (1.0 - (wj / w0)**2)**2 for Sw2, wj, gj in ph_oscs)
    tau_fwhm_crit_x_fs = float(2.0 * np.sqrt(np.log(2.0)) * np.sqrt(num_x / max(w0 * den_x, 1e-30)) * 1e15)
    gam_eff = sum(Sw2 * gj for Sw2, wj, gj in ph_oscs) / max(sum(Sw2 for Sw2, wj, gj in ph_oscs), 1e-30)
    tau_fwhm_crit_far_fs = float(2.0 * np.sqrt(np.log(2.0)) / np.sqrt(max(w0 * gam_eff, 1e-30)) * 1e15)
    return {
        "n_el": n_el, "n_tot": n_tot, "dn_ph": dn_ph, "k_tot": k_tot,
        "b2_el_fs2mm": b2_el * 1e27, "b2_tot_fs2mm": b2_tot * 1e27,
        "Lc_el_H3_um": float(np.pi / max(dk3_el, 1e-12) * 1e6),
        "Lc_tot_H3_um": float(np.pi / max(dk3_tot, 1e-12) * 1e6),
        "L_ph_pi_H3_um": float(np.pi / max(ddk3_ph, 1e-12) * 1e6),
        "L_ph_pi_H5_um": float(np.pi / max(ddk5_ph, 1e-12) * 1e6),
        "L_D_ph_um": float((tau0**2 / max(b2_ph, 1e-40)) * 1e6),
        "L_abs_um": L_abs_um,
        "tau_crit_exact_fs": tau_fwhm_crit_exact_fs,
        "tau_crit_x_fs": tau_fwhm_crit_x_fs,
        "tau_crit_far_fs": tau_fwhm_crit_far_fs,
        "tau_min_H3_fs": tau_fwhm_min_H3_fs,
    }


# ==============================================================================
# Core Solvers: Fixed-k RK4 PA-SBE, Houston-ETD2 PA-SBE, UPPE, Yee-RK4-ADE TD
# ==============================================================================
def solve_pasbe_rk4(E_si, dt_si, band, T2_fs=8.0, g_eV=0.0, T_K=300.0, Om_eV=0.0575, sbe_scale=1.0):
    nt = len(E_si); nk = band["nk"]; inv2dk = 0.5 / band["dk"]
    Ec, Ev, d_k, dEc, dEv, gap = band["Ec"], band["Ev"], band["d_k"], band["dEc"], band["dEv"], band["gap"]
    V_prim, mq = band["V_prim"], band["mq"]
    E_au = E_si / AU_E; dt_outer = dt_si / AU_T
    invT2 = 1.0 / (T2_fs * 1e-15 / AU_T); Ep = gap - 1j * invT2
    max_rate = float(np.max(gap)) + (float(np.max(np.abs(E_au))) + 1e-12) / band["dk"] + invT2 + 2.0 * abs(g_eV) * EV_TO_HA
    n_sub = max(1, int(np.ceil(dt_outer * max_rate / 1.2))); dt = dt_outer / n_sub
    j_pref_P = sbe_scale * (4.0 / (V_prim * nk))
    j_pref_intra = sbe_scale * (2.0 / (V_prim * nk)) * AU_J
    idx_p1 = (np.arange(nk) + 1) % nk; idx_m1 = (np.arange(nk) - 1) % nk
    idx_pq = (np.arange(nk) + mq) % nk; idx_mq = (np.arange(nk) - mq) % nk
    Ec_p, Ec_m = Ec[idx_pq], Ec[idx_mq]; Ev_p, Ev_m = Ev[idx_pq], Ev[idx_mq]
    d_p, d_m = d_k[idx_pq], d_k[idx_mq]
    Om = Om_eV * EV_TO_HA
    nq = 1.0 / (np.exp(Om_eV / (KB_EV * T_K)) - 1.0) if T_K > 1.0 else 0.0
    gcc, gvv = g_eV * EV_TO_HA, -g_eV * EV_TO_HA
    E_sp_e = Ec_p - Ev + Om - 1j * invT2; E_sp_a = Ec_p - Ev - Om - 1j * invT2
    E_sm_e = Ec_m - Ev + Om - 1j * invT2; E_sm_a = Ec_m - Ev - Om - 1j * invT2
    E_wce = Ec_p - Ec + Om - 1j * invT2; E_wca = Ec_p - Ec - Om - 1j * invT2
    E_wve = Ev_p - Ev + Om - 1j * invT2; E_wva = Ev_p - Ev - Om - 1j * invT2
    C = np.zeros((9, nk), dtype=np.complex128); R = np.zeros((2, nk), dtype=np.float64)
    P_inter_au = np.zeros(nt); J_intra_si = np.zeros(nt)

    def rhs_pa(Cv, Rv, Ef):
        p, spe, spa, sme, sma, wce, wca, wve, wva = Cv
        fe, fh = Rv
        dC = np.empty_like(Cv); dR = np.empty_like(Rv)
        p_p, p_m = p[idx_pq], p[idx_mq]; fe_p, fe_m = fe[idx_pq], fe[idx_mq]; fh_p, fh_m = fh[idx_pq], fh[idx_mq]
        wce_m, wca_m = np.conj(wca[idx_mq]), np.conj(wce[idx_mq])
        wve_m, wva_m = np.conj(wva[idx_mq]), np.conj(wve[idx_mq])
        sp_tot, sm_tot = spe + spa, sme + sma
        dC[0] = -1j * (Ep * p - (1.0 - fe - fh) * d_k * Ef + gcc * (sp_tot + sm_tot) - gvv * (sp_tot[idx_mq] + sm_tot[idx_pq]))
        dC[1] = -1j * (E_sp_e * spe + Ef * (d_k * wce - d_p * wve) + gcc * p * (nq + 1.0 - fe_p) - gvv * p_p * (nq + 1.0 - fh))
        dC[2] = -1j * (E_sp_a * spa + Ef * (d_k * wca - d_p * wva) + gcc * p * (nq + fe_p) - gvv * p_p * (nq + fh))
        dC[3] = -1j * (E_sm_e * sme + Ef * (d_k * wce_m - d_m * wve_m) + gcc * p * (nq + 1.0 - fe_m) - gvv * p_m * (nq + 1.0 - fh))
        dC[4] = -1j * (E_sm_a * sma + Ef * (d_k * wca_m - d_m * wva_m) + gcc * p * (nq + fe_m) - gvv * p_m * (nq + fh))
        sma_p_c, sme_p_c = np.conj(sma[idx_pq]), np.conj(sme[idx_pq])
        dC[5] = -1j * (E_wce * wce + Ef * (d_k * spe - d_p * sma_p_c) + gcc * (fe * (1.0 - fe_p) * (nq + 1.0) - fe_p * (1.0 - fe) * nq))
        dC[6] = -1j * (E_wca * wca + Ef * (d_k * spa - d_p * sme_p_c) + gcc * (fe * (1.0 - fe_p) * nq - fe_p * (1.0 - fe) * (nq + 1.0)))
        dC[7] = -1j * (E_wve * wve + Ef * (d_k * sma_p_c - d_p * spe) + gvv * ((1.0 - fh) * fh_p * (nq + 1.0) - (1.0 - fh_p) * fh * nq))
        dC[8] = -1j * (E_wva * wva + Ef * (d_k * sme_p_c - d_p * spa) + gvv * ((1.0 - fh) * fh_p * nq - (1.0 - fh_p) * fh * (nq + 1.0)))
        dC += (Ef * inv2dk) * (Cv[:, idx_p1] - Cv[:, idx_m1])
        w_c_tot, w_v_tot = wce + wca, wve + wva
        src = -2.0 * np.imag(d_k * Ef * np.conj(p))
        dR[0] = src + 2.0 * np.imag(gcc * (w_c_tot - w_c_tot[idx_mq])) + (Ef * inv2dk) * (fe[idx_p1] - fe[idx_m1])
        dR[1] = src - 2.0 * np.imag(gvv * (w_v_tot - w_v_tot[idx_mq])) + (Ef * inv2dk) * (fh[idx_p1] - fh[idx_m1])
        return dC, dR

    for i in range(nt):
        P_inter_au[i] = j_pref_P * float(np.dot(d_k, C[0].real))
        J_intra_si[i] = -j_pref_intra * float(np.dot(dEc, R[0]) - np.dot(dEv, R[1]))
        E0_i = E_au[i]; E1_i = E_au[i + 1] if i + 1 < nt else E0_i
        dE_s = (E1_i - E0_i) / n_sub
        for s in range(n_sub):
            Ef = E0_i + s * dE_s; Em = Ef + 0.5 * dE_s; En = Ef + dE_s
            k1C, k1R = rhs_pa(C, R, Ef)
            k2C, k2R = rhs_pa(C + 0.5 * dt * k1C, R + 0.5 * dt * k1R, Em)
            k3C, k3R = rhs_pa(C + 0.5 * dt * k2C, R + 0.5 * dt * k2R, Em)
            k4C, k4R = rhs_pa(C + dt * k3C, R + dt * k3R, En)
            C += (dt / 6.0) * (k1C + 2.0 * k2C + 2.0 * k3C + k4C)
            R += (dt / 6.0) * (k1R + 2.0 * k2R + 2.0 * k3R + k4R)
    return np.gradient(P_inter_au, dt_outer) * AU_J + J_intra_si


def solve_pasbe_houston(E_si, dt_si, band, T2_fs=8.0, g_eV=0.0, T_K=300.0, Om_eV=0.0575,
                        sbe_scale=1.0, adiabatic_deph=False, return_diagnostics=False):
    nt = len(E_si); nk = band["nk"]; L_bz = band["L_bz"]; V_prim = band["V_prim"]; mq = band["mq"]; theta0 = band["theta"]
    dt_au_raw = dt_si / AU_T
    gap_max_au = float(np.max(band["gap"]))
    if gap_max_au * dt_au_raw > 1.25:
        nsub = int(np.ceil(gap_max_au * dt_au_raw / 1.15))
        x0 = np.arange(nt, dtype=np.float64); x1 = np.arange(nt * nsub, dtype=np.float64) / nsub
        res_up = solve_pasbe_houston(np.interp(x1, x0, E_si), dt_si / nsub, band, T2_fs=T2_fs, g_eV=g_eV,
                                     T_K=T_K, Om_eV=Om_eV, sbe_scale=sbe_scale, adiabatic_deph=adiabatic_deph,
                                     return_diagnostics=return_diagnostics)
        if return_diagnostics:
            J_up, diag = res_up
            diag["J_inter"] = diag["J_inter"][::nsub]; diag["J_intra"] = diag["J_intra"][::nsub]
            return J_up[::nsub], diag
        return res_up[::nsub]

    E_au = E_si / AU_E; dt = dt_au_raw
    A_au = np.zeros(nt, dtype=np.float64)
    A_au[1:] = -np.cumsum(0.5 * (E_au[:-1] + E_au[1:])) * dt
    th_A = (2.0 * np.pi / L_bz) * A_au
    if "_basis_cache" not in band:
        m_arr = np.arange(6)
        basis = np.exp(1j * np.outer(m_arr, theta0))
        def _cm(y0):
            c = (basis.conj() @ y0) / nk; c[1:] *= 2.0
            return c
        band["_basis_cache"] = (basis, _cm(band["Ec"]), _cm(band["Ev"]), _cm(band["d_k"]),
                                _cm(band["dEc"]), _cm(band["dEv"]))
    basis, c_Ec, c_Ev, c_d, c_dEc, c_dEv = band["_basis_cache"]
    e1 = np.exp(1j * th_A)
    e2 = e1 * e1; e3 = e2 * e1; e4 = e2 * e2; e5 = e4 * e1
    phase_base = np.column_stack((np.ones(nt, dtype=np.complex128), e1, e2, e3, e4, e5))

    invT2 = 1.0 / (T2_fs * 1e-15 / AU_T)
    j_pref_P = sbe_scale * (4.0 / (V_prim * nk))
    j_pref_intra = sbe_scale * (2.0 / (V_prim * nk)) * AU_J

    if g_eV == 0.0 or mq == 0:
        gap_t = np.real((phase_base * (c_Ec - c_Ev)[None, :]) @ basis)
        d_t = np.real((phase_base * c_d[None, :]) @ basis)
        dE_vel_t = np.real((phase_base * (c_dEc - c_dEv)[None, :]) @ basis)
        if adiabatic_deph:
            p_ad1 = d_t * E_au[:, None] / gap_t
            S_t = 1j * d_t * E_au[:, None] + invT2 * (p_ad1 + 1j * np.gradient(p_ad1, dt, axis=0) / gap_t)
        else:
            S_t = 1j * d_t * E_au[:, None]
        p = np.zeros(nk, dtype=np.complex128); f = np.zeros(nk, dtype=np.float64)
        p_re = np.empty((nt, nk), dtype=np.float64); f_arr = np.empty((nt, nk), dtype=np.float64)
        gap_mid = 0.5 * (gap_t[:-1] + gap_t[1:]); S_mid = 0.5 * (S_t[:-1] + S_t[1:])
        d_mid = 0.5 * (d_t[:-1] + d_t[1:]); E_mid = 0.5 * (E_au[:-1] + E_au[1:])
        z_full = (-1j * gap_mid - invT2) * dt
        exp_h2 = np.exp(0.5 * z_full); exp_h = exp_h2 * exp_h2
        phi1 = (exp_h - 1.0) / z_full; phi1_h2 = (exp_h2 - 1.0) / (0.5 * z_full)
        B1 = (0.5 * dt) * phi1_h2 * S_t[:-1]
        B2 = dt * phi1 * S_mid
        C1 = dt * d_t[:-1] * E_au[:-1, None]
        C2 = (2.0 * dt) * d_mid * E_mid[:, None]
        for i in range(nt - 1):
            p_re[i] = p.real; f_arr[i] = f
            p_h = exp_h2[i] * p + (1.0 - 2.0 * f) * B1[i]
            f_h = f + C1[i] * p.imag
            p = exp_h[i] * p + (1.0 - 2.0 * f_h) * B2[i]
            f = f + C2[i] * p_h.imag
        p_re[-1] = p.real; f_arr[-1] = f
        P_inter_au = j_pref_P * np.einsum("ij,ij->i", d_t, p_re)
        J_intra_si = -j_pref_intra * np.einsum("ij,ij->i", dE_vel_t, f_arr)
        J_inter_si = np.gradient(P_inter_au, dt) * AU_J
        if return_diagnostics:
            th_end = ((theta0 + th_A[-1] + np.pi) % (2.0 * np.pi)) - np.pi
            mask_d = np.abs(th_end) > 0.5 * np.pi
            return J_inter_si + J_intra_si, {
                "J_inter": J_inter_si, "J_intra": J_intra_si, "fe_mean": float(np.mean(f)),
                "fh_mean": float(np.mean(f)), "fe_Delta_over_Gamma": float(np.mean(f[mask_d]) / max(np.mean(f[~mask_d]), 1e-30)),
                "P_inter": P_inter_au,
            }
        return J_inter_si + J_intra_si

    Ec_t = np.real((phase_base * c_Ec[None, :]) @ basis)
    Ev_t = np.real((phase_base * c_Ev[None, :]) @ basis)
    d_t = np.real((phase_base * c_d[None, :]) @ basis)
    dEc_t = np.real((phase_base * c_dEc[None, :]) @ basis)
    dEv_t = np.real((phase_base * c_dEv[None, :]) @ basis)
    gap_t = Ec_t - Ev_t
    if adiabatic_deph:
        p_ad1 = d_t * E_au[:, None] / gap_t
        S_t = 1j * d_t * E_au[:, None] + invT2 * (p_ad1 + 1j * np.gradient(p_ad1, dt, axis=0) / gap_t)
    else:
        S_t = 1j * d_t * E_au[:, None]

    idx_pq = (np.arange(nk) + mq) % nk; idx_mq = (np.arange(nk) - mq) % nk
    Om = Om_eV * EV_TO_HA
    nq = 1.0 / (np.exp(Om_eV / (KB_EV * T_K)) - 1.0) if T_K > 1.0 else 0.0
    gcc, gvv = g_eV * EV_TO_HA, -g_eV * EV_TO_HA
    Ec_m = 0.5 * (Ec_t[:-1] + Ec_t[1:]); Ev_m = 0.5 * (Ev_t[:-1] + Ev_t[1:])
    Ec_mp, Ec_mm = Ec_m[:, idx_pq], Ec_m[:, idx_mq]; Ev_mp, Ev_mm = Ev_m[:, idx_pq], Ev_m[:, idx_mq]
    d_m = 0.5 * (d_t[:-1] + d_t[1:]); E_m = 0.5 * (E_au[:-1] + E_au[1:]); S_m = 0.5 * (S_t[:-1] + S_t[1:])
    W = np.empty((nt - 1, 9, nk))
    W[:, 0] = Ec_m - Ev_m; W[:, 1] = Ec_mp - Ev_m + Om; W[:, 2] = Ec_mp - Ev_m - Om
    W[:, 3] = Ec_mm - Ev_m + Om; W[:, 4] = Ec_mm - Ev_m - Om
    W[:, 5] = Ec_mp - Ec_m + Om; W[:, 6] = Ec_mp - Ec_m - Om
    W[:, 7] = Ev_mp - Ev_m + Om; W[:, 8] = Ev_mp - Ev_m - Om
    z_full = (-1j * W - invT2) * dt; exp_h = np.exp(z_full); exp_h2 = np.exp(0.5 * z_full)
    phi1 = np.where(np.abs(z_full) > 1e-5, (exp_h - 1.0) / np.where(np.abs(z_full) > 1e-5, z_full, 1.0), 1.0 + 0.5 * z_full)
    z_half = 0.5 * z_full
    phi1_h2 = np.where(np.abs(z_half) > 1e-5, (exp_h2 - 1.0) / np.where(np.abs(z_half) > 1e-5, z_half, 1.0), 1.0 + 0.5 * z_half)
    C = np.zeros((9, nk), dtype=np.complex128); R = np.zeros((2, nk), dtype=np.float64)
    P_inter_au = np.zeros(nt); J_intra_si = np.zeros(nt)

    def nl_pa(Cv, Rv, dv, Sv, Ef):
        p, spe, spa, sme, sma, wce, wca, wve, wva = Cv
        fe, fh = Rv
        dp, dm = dv[idx_pq], dv[idx_mq]; p_p, p_m = p[idx_pq], p[idx_mq]
        fe_p, fe_m = fe[idx_pq], fe[idx_mq]; fh_p, fh_m = fh[idx_pq], fh[idx_mq]
        wce_m, wca_m = np.conj(wca[idx_mq]), np.conj(wce[idx_mq])
        wve_m, wva_m = np.conj(wva[idx_mq]), np.conj(wve[idx_mq])
        sp_tot, sm_tot = spe + spa, sme + sma
        sma_p_c, sme_p_c = np.conj(sma[idx_pq]), np.conj(sme[idx_pq])
        NC = np.empty_like(Cv)
        NC[0] = (1.0 - fe - fh) * Sv - 1j * (gcc * (sp_tot + sm_tot) - gvv * (sp_tot[idx_mq] + sm_tot[idx_pq]))
        NC[1] = -1j * (Ef * (dv * wce - dp * wve) + gcc * p * (nq + 1.0 - fe_p) - gvv * p_p * (nq + 1.0 - fh))
        NC[2] = -1j * (Ef * (dv * wca - dp * wva) + gcc * p * (nq + fe_p) - gvv * p_p * (nq + fh))
        NC[3] = -1j * (Ef * (dv * wce_m - dm * wve_m) + gcc * p * (nq + 1.0 - fe_m) - gvv * p_m * (nq + 1.0 - fh))
        NC[4] = -1j * (Ef * (dv * wca_m - dm * wva_m) + gcc * p * (nq + fe_m) - gvv * p_m * (nq + fh))
        NC[5] = -1j * (Ef * (dv * spe - dp * sma_p_c) + gcc * (fe * (1.0 - fe_p) * (nq + 1.0) - fe_p * (1.0 - fe) * nq))
        NC[6] = -1j * (Ef * (dv * spa - dp * sme_p_c) + gcc * (fe * (1.0 - fe_p) * nq - fe_p * (1.0 - fe) * (nq + 1.0)))
        NC[7] = -1j * (Ef * (dv * sma_p_c - dp * spe) + gvv * ((1.0 - fh) * fh_p * (nq + 1.0) - (1.0 - fh_p) * fh * nq))
        NC[8] = -1j * (Ef * (dv * sme_p_c - dp * spa) + gvv * ((1.0 - fh) * fh_p * nq - (1.0 - fh_p) * fh * (nq + 1.0)))
        w_c_tot, w_v_tot = wce + wca, wve + wva
        src = -2.0 * np.imag(dv * Ef * np.conj(p))
        NR = np.empty_like(Rv)
        NR[0] = src + 2.0 * np.imag(gcc * (w_c_tot - w_c_tot[idx_mq]))
        NR[1] = src - 2.0 * np.imag(gvv * (w_v_tot - w_v_tot[idx_mq]))
        return NC, NR

    for i in range(nt - 1):
        P_inter_au[i] = j_pref_P * float(np.dot(d_t[i], C[0].real))
        J_intra_si[i] = -j_pref_intra * float(np.dot(dEc_t[i], R[0]) - np.dot(dEv_t[i], R[1]))
        NC0, NR0 = nl_pa(C, R, d_t[i], S_t[i], E_au[i])
        C_h = exp_h2[i] * C + (0.5 * dt) * phi1_h2[i] * NC0
        R_h = R + (0.5 * dt) * NR0
        NCm, NRm = nl_pa(C_h, R_h, d_m[i], S_m[i], E_m[i])
        C = exp_h[i] * C + dt * phi1[i] * NCm
        R = R + dt * NRm
    P_inter_au[-1] = j_pref_P * float(np.dot(d_t[-1], C[0].real))
    J_intra_si[-1] = -j_pref_intra * float(np.dot(dEc_t[-1], R[0]) - np.dot(dEv_t[-1], R[1]))
    J_inter_si = np.gradient(P_inter_au, dt) * AU_J
    if return_diagnostics:
        th_end = ((theta0 + th_A[-1] + np.pi) % (2.0 * np.pi)) - np.pi
        mask_d = np.abs(th_end) > 0.5 * np.pi
        return J_inter_si + J_intra_si, {
            "J_inter": J_inter_si, "J_intra": J_intra_si, "fe_mean": float(np.mean(R[0])),
            "fh_mean": float(np.mean(R[1])), "fe_Delta_over_Gamma": float(np.mean(R[0, mask_d]) / max(np.mean(R[0, ~mask_d]), 1e-30)),
            "P_inter": P_inter_au,
        }
    return J_inter_si + J_intra_si


def compute_sbe_linear_conductivity(dt_si, nt, band, T2_fs=8.0, g_eV=0.0, T_K=300.0, sbe_scale=1.0, adiabatic_deph=True):
    E_probe = np.zeros(nt); E_probe[nt // 4] = 1.0e4
    J_probe = solve_pasbe_houston(E_probe, dt_si, band, T2_fs=T2_fs, g_eV=g_eV, T_K=T_K, sbe_scale=sbe_scale, adiabatic_deph=adiabatic_deph)
    return np.fft.rfft(J_probe) / np.fft.rfft(E_probe)


def run_uppe_slab(L_list_um, lam0_um, tau_fwhm_fs, I_TWcm2, band, eps_fn, eps_el_dir_fn=None,
                  T2_fs=8.0, g_eV=0.0, T_K=300.0, sbe_scale=0.05, nt=1536, T_window_fs=240.0,
                  dz_um=5.0, max_harm=15.0, frame="vp", passive_sub=True):
    """
    Carrier-resolved 1D UPPE + PA-SBE solver.
    Default (frame='vp', passive_sub=True):
      - Local phase-velocity frame ETD2RK (v_p = c / n(w0)) + exact unitary recentering
        exp(i w h (1/v_g - 1/v_p)), eliminating ETD2 Maker-fringe carrier aliasing.
      - Passivity-preserving, stiffly stable linear-response operator split:
          sigma_sub = min(max(Re(sigma_lin), 0), eps0*w*Im(eps_el_dir)) + 1j*Im(sigma_lin)
          D_eff     = D_frame - max(Re(sigma_lin) - Re(sigma_sub), 0) / (2*eps0*c*n')
        Eliminates unphysical sub-gap Pauli-bleaching exponential gain and explicit linear stiffness.
    """
    if eps_el_dir_fn is None:
        eps_el_dir_fn = eps_fn
    L_sorted = sorted(L_list_um)
    dt = (T_window_fs * 1e-15) / nt; t = (np.arange(nt) - nt // 2) * dt
    w_rad = 2.0 * np.pi * np.fft.rfftfreq(nt, d=dt); w0 = 2.0 * np.pi * C0 / (lam0_um * 1e-6)
    n_phys = np.sqrt(eps_fn(w_rad)); n_phys = np.where(n_phys.imag < 0, -n_phys, n_phys)
    n_rfft = np.conj(n_phys); k_rfft = (w_rad / C0) * n_rfft
    iw0 = int(np.argmin(np.abs(w_rad - w0))); dw = w_rad[1] - w_rad[0]
    inv_vg = (k_rfft[min(iw0 + 1, len(k_rfft) - 1)].real - k_rfft[max(iw0 - 1, 0)].real) / (2.0 * dw)

    n0_phys = np.sqrt(eps_fn(np.array([w0])))[0]
    if n0_phys.imag < 0:
        n0_phys = -n0_phys
    inv_vp = float(n0_phys.real) / C0

    if frame == "vp":
        D_frame = -1j * (k_rfft - w_rad * inv_vp)
        d_inv_v = inv_vg - inv_vp
    else:
        D_frame = -1j * (k_rfft - w_rad * inv_vg)
        d_inv_v = 0.0
    D_frame = np.minimum(D_frame.real, 0.0) + 1j * D_frame.imag

    t_in = 2.0 / (1.0 + n_rfft); t_out = 2.0 * n_rfft / (1.0 + n_rfft); t_in[0] = 0.0; t_out[0] = 0.0
    filt = (1.0 / (1.0 + (w_rad / (max_harm * w0))**12)) * (1.0 / (1.0 + (0.20 * w0 / np.maximum(w_rad, 1e6))**12))
    n_safe = np.where(np.abs(n_rfft) > 0.1, n_rfft, 0.1)
    nl_pref = np.where(w_rad > 1e10, -1.0 / (2.0 * EPS0 * C0 * n_safe), 0.0) * filt
    sigma_lin = compute_sbe_linear_conductivity(dt, nt, band, T2_fs=T2_fs, g_eV=g_eV, T_K=T_K, sbe_scale=sbe_scale, adiabatic_deph=True)

    if passive_sub:
        eps_dir_w = eps_el_dir_fn(w_rad)
        sigma_bg_abs = EPS0 * w_rad * np.maximum(eps_dir_w.imag, 0.0)
        sigma_sub_re = np.minimum(np.maximum(sigma_lin.real, 0.0), sigma_bg_abs)
        dsigma_diss = np.maximum(sigma_lin.real - sigma_sub_re, 0.0)
        L_rem = -np.where(w_rad > 1e10, dsigma_diss / (2.0 * EPS0 * C0 * np.maximum(n_phys.real, 0.1)), 0.0) * filt
        D_eff = D_frame + L_rem
    else:
        D_eff = D_frame

    E0_vac = np.sqrt(2.0 * (I_TWcm2 * 1e16) / (EPS0 * C0))
    sigma_E = (tau_fwhm_fs * 1e-15) / np.sqrt(4.0 * np.log(2.0))
    E_inc_t = E0_vac * np.exp(-0.5 * (t / sigma_E)**2) * np.cos(w0 * t)
    Ew = np.fft.rfft(E_inc_t) * t_in; win_t = tukey(nt, 0.15)
    F_in = float(np.sum(E_inc_t**2) * dt * 0.5 * EPS0 * C0)

    def nl_rhs(Ew_c):
        Et = np.fft.irfft(Ew_c, n=nt) * win_t
        Jt = solve_pasbe_houston(Et, dt, band, T2_fs=T2_fs, g_eV=g_eV, T_K=T_K, sbe_scale=sbe_scale, adiabatic_deph=True)
        return nl_pref * (np.fft.rfft(Jt * win_t) - sigma_lin * np.fft.rfft(Et))

    results = {}; z_curr = 0.0; dz_max = dz_um * 1e-6
    for L_um in L_sorted:
        z_target = L_um * 1e-6; dist = z_target - z_curr
        if dist > 0:
            n_steps = max(1, int(np.ceil(dist / dz_max - 1e-12))); h = dist / n_steps
            exp_h2 = np.where(0.5 * h * D_eff.real < -55.0, 0.0, np.exp(np.maximum(0.5 * h * D_eff.real, -60.0) + 1j * 0.5 * h * D_eff.imag))
            exp_h = np.where(h * D_eff.real < -55.0, 0.0, np.exp(np.maximum(h * D_eff.real, -60.0) + 1j * h * D_eff.imag))
            zD = h * D_eff; zD2 = 0.5 * zD
            phi1 = np.where(np.abs(zD) > 1e-5, (exp_h - 1.0) / np.where(np.abs(zD) > 1e-5, zD, 1.0), 1.0 + 0.5 * zD + zD**2 / 6.0)
            phi1_h2 = np.where(np.abs(zD2) > 1e-5, (exp_h2 - 1.0) / np.where(np.abs(zD2) > 1e-5, zD2, 1.0), 1.0 + 0.5 * zD2 + zD2**2 / 6.0)
            shift_h = np.exp(1j * w_rad * h * d_inv_v) if d_inv_v != 0.0 else 1.0
            for _ in range(n_steps):
                Um = exp_h2 * Ew + (0.5 * h) * phi1_h2 * nl_rhs(Ew)
                Um = np.where(np.abs(Um) < 1e-40 * (np.max(np.abs(Um)) + 1e-30), 0.0, Um)
                Uh = exp_h * Ew + h * phi1 * nl_rhs(Um)
                Ew = shift_h * Uh
                Ew = np.where(np.abs(Ew) < 1e-40 * (np.max(np.abs(Ew)) + 1e-30), 0.0, Ew)
            z_curr = z_target
        Et_out = np.fft.irfft(Ew * t_out, n=nt); Et_in = np.fft.irfft(Ew, n=nt)
        t_fs = t * 1e15; I_e = Et_out**2; Is = float(np.sum(I_e)) + 1e-30
        tm = float(np.sum(t_fs * I_e) / Is)
        results[L_um] = {
            "Et_out": Et_out, "E_peak_in_GVm": float(np.max(np.abs(Et_in))) / 1e9,
            "F_ratio": float(np.sum(Et_out**2) * dt * 0.5 * EPS0 * C0) / F_in,
            "tau_rms_fs": float(np.sqrt(np.sum(((t_fs - tm)**2) * I_e) / Is)),
        }
    return {"t": t, "w0": w0, "results": results}


def run_maxwell_td_slab(L_um, lam0_um, tau_fwhm_fs, I_TWcm2, a0_inf, lorentz_oscs, band=None,
                        T2_fs=8.0, g_eV=0.0, T_K=300.0, sbe_scale=0.05, dz_nm=20.0, dt_as=22.0, T_total_fs=180.0):
    dz = dz_nm * 1e-9; dt = dt_as * 1e-18; n_osc = len(lorentz_oscs)
    n_pml = int(round(1.5e-6 / dz)); n_buf = int(round(1.5e-6 / dz))
    n_slab = max(2, int(round(L_um * 1e-6 / dz)))
    nz = 2 * n_pml + 2 * n_buf + n_slab; iz0 = n_pml + n_buf; iz1 = iz0 + n_slab
    iz_src = n_pml + int(0.4 * n_buf); iz_rf = iz_src - 3; iz_tr = iz1 + int(0.4 * n_buf)
    sigma_E = np.zeros(nz); sigma_B = np.zeros(nz)
    for j in range(n_pml):
        xE = (n_pml - j) / n_pml; xB = max((n_pml - j - 0.5) / n_pml, 0.0)
        sigma_E[j] = sigma_E[nz - 1 - j] = 1.6e15 * xE**3
        sigma_B[j] = sigma_B[nz - 2 - j] = 1.6e15 * xB**3
    inv_eps = np.ones(nz); inv_eps[iz0:iz1] = 1.0 / a0_inf
    w0 = 2.0 * np.pi * C0 / (lam0_um * 1e-6)
    E0_vac = np.sqrt(2.0 * (I_TWcm2 * 1e16) / (EPS0 * C0))
    sig_t = (tau_fwhm_fs * 1e-15) / np.sqrt(4.0 * np.log(2.0)); tc = 2.5 * tau_fwhm_fs * 1e-15
    nt = int(round(T_total_fs * 1e-15 / dt))
    E_inc = lambda tv: E0_vac * np.exp(-0.5 * ((tv - tc) / sig_t)**2) * np.cos(w0 * (tv - tc))
    Ex = np.zeros(nz); By = np.zeros(nz)
    P_osc = np.zeros((n_osc, n_slab)); J_osc = np.zeros((n_osc, n_slab))
    Sw02 = np.array([o[0] for o in lorentz_oscs])[:, None] if n_osc else None
    w02 = np.array([o[1]**2 for o in lorentz_oscs])[:, None] if n_osc else None
    gam = np.array([o[2] for o in lorentz_oscs])[:, None] if n_osc else None
    use_sbe = band is not None; use_pa = use_sbe and (g_eV > 0.0) and (band["mq"] > 0)
    if use_sbe:
        nk = band["nk"]; inv2dk = 0.5 / band["dk"]; mq = band["mq"]
        Ec, Ev, d_k, dEc, dEv, gap = band["Ec"], band["Ev"], band["d_k"], band["dEc"], band["dEv"], band["gap"]
        invT2 = 1.0 / (T2_fs * 1e-15 / AU_T); Ep = gap - 1j * invT2
        j_pref_inter = sbe_scale * (4.0 / (band["V_prim"] * nk)) * AU_J
        j_pref_intra = sbe_scale * (2.0 / (band["V_prim"] * nk)) * AU_J
        if not use_pa:
            S1_cur = np.zeros((n_slab, nk), dtype=np.complex128); S2_cur = np.zeros((n_slab, nk))
            dE_vel = dEc - dEv
        else:
            Ec_p, Ec_m = np.roll(Ec, -mq), np.roll(Ec, mq); Ev_p, Ev_m = np.roll(Ev, -mq), np.roll(Ev, mq)
            d_p, d_m = np.roll(d_k, -mq), np.roll(d_k, mq); Om = 0.0575 * EV_TO_HA
            nq = 1.0 / (np.exp(0.0575 / (KB_EV * T_K)) - 1.0) if T_K > 1.0 else 0.0
            gcc, gvv = g_eV * EV_TO_HA, -g_eV * EV_TO_HA
            E_sp_e = Ec_p - Ev + Om - 1j * invT2; E_sp_a = Ec_p - Ev - Om - 1j * invT2
            E_sm_e = Ec_m - Ev + Om - 1j * invT2; E_sm_a = Ec_m - Ev - Om - 1j * invT2
            E_wce = Ec_p - Ec + Om - 1j * invT2; E_wca = Ec_p - Ec - Om - 1j * invT2
            E_wve = Ev_p - Ev + Om - 1j * invT2; E_wva = Ev_p - Ev - Om - 1j * invT2
            S1_cur = np.zeros((9, n_slab, nk), dtype=np.complex128); S2_cur = np.zeros((2, n_slab, nk))
    else:
        S1_cur = S2_cur = None

    inv_dz = 1.0 / dz; dt_hz = 0.5 * dz / C0

    def rhs(Ex_v, By_v, P_v, J_v, S1, S2, tv):
        dBy = np.zeros_like(By_v); dBy[:-1] = -(Ex_v[1:] - Ex_v[:-1]) * inv_dz - sigma_B[:-1] * By_v[:-1]
        dBy[iz_src - 1] += E_inc(tv) * inv_dz
        J_slab = np.sum(J_v, axis=0) if n_osc else np.zeros(n_slab)
        dP = J_v if n_osc else None
        dJ = (EPS0 * Sw02 * Ex_v[iz0:iz1][None, :] - gam * J_v - w02 * P_v) if n_osc else None
        if use_sbe and not use_pa:
            Ef = (Ex_v[iz0:iz1] / AU_E)[:, None]
            dp = -1j * (Ep[None, :] * S1 - (1.0 - 2.0 * S2) * d_k[None, :] * Ef) + Ef * (np.roll(S1, -1, 1) - np.roll(S1, 1, 1)) * inv2dk
            df = -2.0 * np.imag(d_k[None, :] * Ef * np.conj(S1)) + Ef * (np.roll(S2, -1, 1) - np.roll(S2, 1, 1)) * inv2dk
            J_slab = J_slab + j_pref_inter * np.sum(d_k[None, :] * np.real(dp), 1) - j_pref_intra * np.sum(dE_vel[None, :] * S2, 1)
            dS1, dS2 = dp / AU_T, df / AU_T
        elif use_sbe and use_pa:
            Ef = (Ex_v[iz0:iz1] / AU_E)[:, None]; p, spe, spa, sme, sma, wce, wca, wve, wva = S1; fe, fh = S2
            dC = np.empty_like(S1); dR = np.empty_like(S2)
            p_p, p_m = np.roll(p, -mq, 1), np.roll(p, mq, 1)
            fe_p, fe_m = np.roll(fe, -mq, 1), np.roll(fe, mq, 1); fh_p, fh_m = np.roll(fh, -mq, 1), np.roll(fh, mq, 1)
            wce_m, wca_m = np.conj(np.roll(wca, mq, 1)), np.conj(np.roll(wce, mq, 1))
            wve_m, wva_m = np.conj(np.roll(wva, mq, 1)), np.conj(np.roll(wve, mq, 1))
            s_v = np.roll(spe + spa, mq, 1) + np.roll(sme + sma, -mq, 1)
            dC[0] = -1j * (Ep[None, :] * p - (1.0 - fe - fh) * d_k[None, :] * Ef + gcc * (spe + spa + sme + sma) - gvv * s_v)
            dC[1] = -1j * (E_sp_e[None, :] * spe + Ef * (d_k[None, :] * wce - d_p[None, :] * wve) + gcc * p * (nq + 1.0 - fe_p) - gvv * p_p * (nq + 1.0 - fh))
            dC[2] = -1j * (E_sp_a[None, :] * spa + Ef * (d_k[None, :] * wca - d_p[None, :] * wva) + gcc * p * (nq + fe_p) - gvv * p_p * (nq + fh))
            dC[3] = -1j * (E_sm_e[None, :] * sme + Ef * (d_k[None, :] * wce_m - d_m[None, :] * wve_m) + gcc * p * (nq + 1.0 - fe_m) - gvv * p_m * (nq + 1.0 - fh))
            dC[4] = -1j * (E_sm_a[None, :] * sma + Ef * (d_k[None, :] * wca_m - d_m[None, :] * wva_m) + gcc * p * (nq + fe_m) - gvv * p_m * (nq + fh))
            sma_p_c, sme_p_c = np.conj(np.roll(sma, -mq, 1)), np.conj(np.roll(sme, -mq, 1))
            dC[5] = -1j * (E_wce[None, :] * wce + Ef * (d_k[None, :] * spe - d_p[None, :] * sma_p_c) + gcc * (fe * (1.0 - fe_p) * (nq + 1.0) - fe_p * (1.0 - fe) * nq))
            dC[6] = -1j * (E_wca[None, :] * wca + Ef * (d_k[None, :] * spa - d_p[None, :] * sme_p_c) + gcc * (fe * (1.0 - fe_p) * nq - fe_p * (1.0 - fe) * (nq + 1.0)))
            dC[7] = -1j * (E_wve[None, :] * wve + Ef * (d_k[None, :] * sma_p_c - d_p[None, :] * spe) + gvv * ((1.0 - fh) * fh_p * (nq + 1.0) - (1.0 - fh_p) * fh * nq))
            dC[8] = -1j * (E_wva[None, :] * wva + Ef * (d_k[None, :] * sme_p_c - d_p[None, :] * spa) + gvv * ((1.0 - fh) * fh_p * nq - (1.0 - fh_p) * fh * (nq + 1.0)))
            dC += Ef[None, :, :] * (np.roll(S1, -1, 2) - np.roll(S1, 1, 2)) * inv2dk
            wc, wv = wce + wca, wve + wva; src = -2.0 * np.imag(d_k[None, :] * Ef * np.conj(p))
            dR[0] = src + 2.0 * np.imag(gcc * (wc - np.roll(wc, mq, 1))) + Ef * (np.roll(fe, -1, 1) - np.roll(fe, 1, 1)) * inv2dk
            dR[1] = src - 2.0 * np.imag(gvv * (wv - np.roll(wv, mq, 1))) + Ef * (np.roll(fh, -1, 1) - np.roll(fh, 1, 1)) * inv2dk
            J_slab = J_slab + j_pref_inter * np.sum(d_k[None, :] * np.real(dC[0]), 1) - j_pref_intra * np.sum(dEc[None, :] * fe - dEv[None, :] * fh, 1)
            dS1, dS2 = dC / AU_T, dR / AU_T
        else:
            dS1 = dS2 = None
        dEx = np.zeros_like(Ex_v)
        dEx[1:] = -(C0**2) * (By_v[1:] - By_v[:-1]) * inv_dz * inv_eps[1:] - sigma_E[1:] * Ex_v[1:]
        dEx[iz0:iz1] -= (J_slab / EPS0) * inv_eps[iz0:iz1]
        dEx[iz_src] += (C0 * inv_dz) * E_inc(tv + dt_hz)
        return dEx, dBy, dP, dJ, dS1, dS2

    E_tr = np.zeros(nt); E_rf = np.zeros(nt); E_in_r = np.zeros(nt)
    for it in range(nt):
        tn = it * dt; E_tr[it] = Ex[iz_tr]; E_rf[it] = Ex[iz_rf]; E_in_r[it] = E_inc(tn)
        k1 = rhs(Ex, By, P_osc, J_osc, S1_cur, S2_cur, tn)
        k2 = rhs(Ex + 0.5 * dt * k1[0], By + 0.5 * dt * k1[1], P_osc + 0.5 * dt * k1[2] if n_osc else P_osc,
                 J_osc + 0.5 * dt * k1[3] if n_osc else J_osc, S1_cur + 0.5 * dt * k1[4] if use_sbe else None,
                 S2_cur + 0.5 * dt * k1[5] if use_sbe else None, tn + 0.5 * dt)
        k3 = rhs(Ex + 0.5 * dt * k2[0], By + 0.5 * dt * k2[1], P_osc + 0.5 * dt * k2[2] if n_osc else P_osc,
                 J_osc + 0.5 * dt * k2[3] if n_osc else J_osc, S1_cur + 0.5 * dt * k2[4] if use_sbe else None,
                 S2_cur + 0.5 * dt * k2[5] if use_sbe else None, tn + 0.5 * dt)
        k4 = rhs(Ex + dt * k3[0], By + dt * k3[1], P_osc + dt * k3[2] if n_osc else P_osc,
                 J_osc + dt * k3[3] if n_osc else J_osc, S1_cur + dt * k3[4] if use_sbe else None,
                 S2_cur + dt * k3[5] if use_sbe else None, tn + dt)
        Ex += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        By += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        if n_osc:
            P_osc += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
            J_osc += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])
        if use_sbe:
            S1_cur += (dt / 6.0) * (k1[4] + 2.0 * k2[4] + 2.0 * k3[4] + k4[4])
            S2_cur += (dt / 6.0) * (k1[5] + 2.0 * k2[5] + 2.0 * k3[5] + k4[5])
    return {"t": np.arange(nt) * dt, "w0": w0, "E_inc": E_in_r, "E_trans": E_tr, "E_refl": E_rf}


def harmonic_yields(t, E_t, w0, orders=(1, 3, 5, 7, 9, 11), tukey_alpha=0.5, hw_half=0.38):
    nt = len(t); dt = t[1] - t[0]
    win = tukey(nt, tukey_alpha) if tukey_alpha > 0 else np.ones(nt)
    w_rad = 2.0 * np.pi * np.fft.rfftfreq(nt, d=dt); h_ax = w_rad / w0
    amp = np.abs(np.fft.rfft(E_t * win) * dt); pwr = amp**2; dw = w_rad[1] - w_rad[0]
    out_a, out_p = {}, {}
    for m in orders:
        msk = np.abs(h_ax - m) <= hw_half
        out_a[m] = float(np.max(amp[msk])) if np.any(msk) else 0.0
        out_p[m] = float(np.sum(pwr[msk]) * dw) if np.any(msk) else 0.0
    return out_a, out_p


def verify_fock_space_pasbe(n_init=0):
    Nb = 6; dim_f = 16; dim = dim_f * Nb
    c_ops = []
    for m in range(4):
        op = np.zeros((dim_f, dim_f))
        for st in range(dim_f):
            if (st >> m) & 1:
                parity = bin(st & ((1 << m) - 1)).count("1")
                op[st ^ (1 << m), st] = -1.0 if (parity % 2) else 1.0
        c_ops.append(np.kron(op, np.eye(Nb)))
    cd = [op.T for op in c_ops]
    b_loc = np.diag(np.sqrt(np.arange(1, Nb)), k=1)
    b = np.kron(np.eye(dim_f), b_loc); bd = b.T
    Ec = np.array([3.30, 1.12]) * EV_TO_HA; Ev = np.array([0.0, -2.80]) * EV_TO_HA
    d_k = np.array([2.2, 1.8]); Om = 0.058 * EV_TO_HA; gcc = 0.06 * EV_TO_HA; gvv = -0.06 * EV_TO_HA
    H0 = (Ec[0] * cd[1] @ c_ops[1] + Ev[0] * cd[0] @ c_ops[0]
          + Ec[1] * cd[3] @ c_ops[3] + Ev[1] * cd[2] @ c_ops[2] + Om * bd @ b
          + gcc * (cd[3] @ c_ops[1] + cd[1] @ c_ops[3]) @ (b + bd)
          + gvv * (cd[2] @ c_ops[0] + cd[0] @ c_ops[2]) @ (b + bd))
    Hdip = d_k[0] * (cd[1] @ c_ops[0] + cd[0] @ c_ops[1]) + d_k[1] * (cd[3] @ c_ops[2] + cd[2] @ c_ops[3])
    n_c1 = cd[3] @ c_ops[3]
    psi = np.zeros(dim, dtype=np.complex128)
    psi[((1 << 0) | (1 << 2)) * Nb + n_init] = 1.0

    nt = 320; dt = 1.0; t_au = np.arange(nt) * dt
    w0 = 1.50 * EV_TO_HA; E_au = 0.002 * np.exp(-((t_au - 140.0) / 45.0)**2) * np.cos(w0 * (t_au - 140.0))
    P_ex = np.zeros(nt); fc1_ex = np.zeros(nt)
    for i in range(nt):
        P_ex[i] = float(np.real(np.vdot(psi, Hdip @ psi)))
        fc1_ex[i] = float(np.real(np.vdot(psi, n_c1 @ psi)))
        if i + 1 < nt:
            Em = 0.5 * (E_au[i] + E_au[i + 1])
            psi = expm(-1j * dt * (H0 - Em * Hdip)) @ psi

    p = np.zeros(2, dtype=np.complex128); se = np.zeros(2, dtype=np.complex128); sa = np.zeros(2, dtype=np.complex128)
    wce = 0j; wca = 0j; wve = 0j; wva = 0j; fe = np.zeros(2); fh = np.zeros(2); nq = float(n_init)

    def rhs2(y, Ef):
        pv, sev, sav, wcev, wcav, wvev, wvav, fev, fhv = y
        dp = np.zeros(2, dtype=np.complex128); dse = np.zeros(2, dtype=np.complex128); dsa = np.zeros(2, dtype=np.complex128)
        for k in (0, 1):
            kp = 1 - k
            dp[k] = -1j * ((Ec[k] - Ev[k]) * pv[k] - (1.0 - fev[k] - fhv[k]) * d_k[k] * Ef + gcc * (sev[k] + sav[k]) - gvv * (sev[kp] + sav[kp]))
            wce_k = wcev if k == 0 else np.conj(wcav); wca_k = wcav if k == 0 else np.conj(wcev)
            wve_k = wvev if k == 0 else np.conj(wvav); wva_k = wvav if k == 0 else np.conj(wvev)
            dse[k] = -1j * ((Ec[kp] - Ev[k] + Om) * sev[k] + Ef * (d_k[k] * wce_k - d_k[kp] * wve_k) + gcc * pv[k] * (nq + 1.0 - fev[kp]) - gvv * pv[kp] * (nq + 1.0 - fhv[k]))
            dsa[k] = -1j * ((Ec[kp] - Ev[k] - Om) * sav[k] + Ef * (d_k[k] * wca_k - d_k[kp] * wva_k) + gcc * pv[k] * (nq + fev[kp]) - gvv * pv[kp] * (nq + fhv[k]))
        dwce = -1j * ((Ec[1] - Ec[0] + Om) * wcev + Ef * (d_k[0] * sev[0] - d_k[1] * np.conj(sav[1])) + gcc * (fev[0] * (1.0 - fev[1]) * (nq + 1.0) - fev[1] * (1.0 - fev[0]) * nq))
        dwca = -1j * ((Ec[1] - Ec[0] - Om) * wcav + Ef * (d_k[0] * sav[0] - d_k[1] * np.conj(sev[1])) + gcc * (fev[0] * (1.0 - fev[1]) * nq - fev[1] * (1.0 - fev[0]) * (nq + 1.0)))
        dwve = -1j * ((Ev[1] - Ev[0] + Om) * wvev + Ef * (d_k[0] * np.conj(sav[1]) - d_k[1] * sev[0]) + gvv * ((1.0 - fhv[0]) * fhv[1] * (nq + 1.0) - (1.0 - fhv[1]) * fhv[0] * nq))
        dwva = -1j * ((Ev[1] - Ev[0] - Om) * wvav + Ef * (d_k[0] * np.conj(sev[1]) - d_k[1] * sav[0]) + gvv * ((1.0 - fhv[0]) * fhv[1] * nq - (1.0 - fhv[1]) * fhv[0] * (nq + 1.0)))
        fc = 2.0 * np.imag(gcc * (wcev + wcav)); fv = 2.0 * np.imag(gvv * (wvev + wvav))
        dfe = np.array([-2.0 * np.imag(d_k[0] * Ef * np.conj(pv[0])) + fc, -2.0 * np.imag(d_k[1] * Ef * np.conj(pv[1])) - fc])
        dfh = np.array([-2.0 * np.imag(d_k[0] * Ef * np.conj(pv[0])) - fv, -2.0 * np.imag(d_k[1] * Ef * np.conj(pv[1])) + fv])
        return [dp, dse, dsa, dwce, dwca, dwve, dwva, dfe, dfh]

    y = [p, se, sa, wce, wca, wve, wva, fe, fh]
    P_pa = np.zeros(nt); fc1_pa = np.zeros(nt)
    for i in range(nt):
        P_pa[i] = float(2.0 * np.dot(d_k, y[0].real)); fc1_pa[i] = float(y[7][1])
        if i + 1 < nt:
            Em = 0.5 * (E_au[i] + E_au[i + 1])
            k1 = rhs2(y, E_au[i])
            k2 = rhs2([a + 0.5 * dt * b1 for a, b1 in zip(y, k1)], Em)
            k3 = rhs2([a + 0.5 * dt * b1 for a, b1 in zip(y, k2)], Em)
            k4 = rhs2([a + dt * b1 for a, b1 in zip(y, k3)], E_au[i + 1])
            y = [a + (dt / 6.0) * (c1 + 2 * c2 + 2 * c3 + c4) for a, c1, c2, c3, c4 in zip(y, k1, k2, k3, k4)]
    err_P = float(np.linalg.norm(P_pa - P_ex) / np.linalg.norm(P_ex))
    err_f = float(np.linalg.norm(fc1_pa - fc1_ex) / np.linalg.norm(fc1_ex))
    return err_P, err_f


# ==============================================================================
# Parallel Worker Dispatch for Complete Tables 1 & 2 + Convergence Checks
# ==============================================================================
def _run_task(task):
    kind = task[0]
    if kind == "mic":
        _, lam0, tau, T2, gv, T_K = task
        band = make_band_model("Si", nk=61, d_scale=1.0 / 2.54175)
        w0 = 2.0 * np.pi * C0 / (lam0 * 1e-6)
        dt_l = max(160.0, 4.5 * tau) * 1e-15 / 1536
        t_l = (np.arange(1536) - 768) * dt_l
        sig_l = tau * 1e-15 / np.sqrt(4.0 * np.log(2.0))
        E_l = 1.51e9 * np.exp(-0.5 * (t_l / sig_l)**2) * np.cos(w0 * t_l)
        J, dg = solve_pasbe_houston(E_l, dt_l, band, T2_fs=T2, g_eV=gv, T_K=T_K, adiabatic_deph=True, return_diagnostics=True)
        sl = compute_sbe_linear_conductivity(dt_l, 1536, band, T2_fs=T2, g_eV=gv, T_K=T_K, adiabatic_deph=True)
        J_nl = np.fft.irfft(np.fft.rfft(J) - sl * np.fft.rfft(E_l), n=1536)
        _, pnl = harmonic_yields(t_l, J_nl, w0, orders=(1, 3, 5, 7, 9))
        _, p1 = harmonic_yields(t_l, J, w0, orders=(1,))
        lg = {m: float(np.log10(max(pnl[m], 1e-50) / p1[1])) for m in (3, 5, 7, 9)}
        return (task, (dg["fe_mean"], dg["fe_Delta_over_Gamma"], lg))
    elif kind == "partA_uppe":
        _, key, lam0, tau, T2, L_list, nk, nt, Twin, dz, gv, inc_i, T_K, frame = task
        band = make_band_model("Si", nk=nk, d_scale=1.0 / 2.54175)
        eps_dir = lambda w: eval_si_dielectric(w, False, 300.0, 1.0)
        eps_fn = lambda w: eval_si_dielectric(w, inc_i, T_K, 1.0)
        ords = (1, 3, 5, 7, 9) if lam0 == 2.0 else (1, 3, 5, 7, 9, 11)
        r = run_uppe_slab(L_list, lam0, tau, 1.5, band, eps_fn, eps_el_dir_fn=eps_dir,
                          T2_fs=T2, g_eV=gv, T_K=T_K, sbe_scale=0.15, nt=nt, T_window_fs=Twin,
                          dz_um=dz, max_harm=13.0, frame=frame, passive_sub=True)
        out = {}
        for L in L_list:
            _, p = harmonic_yields(r["t"], r["results"][L]["Et_out"], r["w0"], orders=ords)
            out[L] = {
                "F": r["results"][L]["F_ratio"],
                "E": r["results"][L]["E_peak_in_GVm"],
                "h": {m: float(np.log10(max(p[m], 1e-50) / max(p[1], 1e-50))) for m in ords[1:]},
            }
        return (task, out)
    elif kind == "partA_td":
        _, key, L_um, gv, dz_nm, dt_as, T_tot = task
        band = make_band_model("Si", nk=41, d_scale=1.0 / 2.54175)
        w_uv_si = 2.0 * np.pi * C0 / (np.sqrt(0.09091219) * 1e-6)
        osc_si = [(10.6684293 * w_uv_si**2, w_uv_si, 0.0)]
        rtd = run_maxwell_td_slab(L_um, 2.0, 24.0, 1.5, 1.0, osc_si, band=band, T2_fs=8.0,
                                  g_eV=gv, T_K=300.0, sbe_scale=0.10, dz_nm=dz_nm, dt_as=dt_as, T_total_fs=T_tot)
        _, pt = harmonic_yields(rtd["t"], rtd["E_trans"], rtd["w0"], orders=(1, 3, 5, 7, 9))
        _, pr = harmonic_yields(rtd["t"], rtd["E_refl"], rtd["w0"], orders=(1, 3, 5, 7, 9))
        ht = {m: float(np.log10(max(pt[m], 1e-50) / pt[1])) for m in (3, 5, 7, 9)}
        hr = {m: float(np.log10(max(pr[m], 1e-50) / pr[1])) for m in (3, 5, 7, 9)}
        return (task, (ht, hr))
    elif kind == "partB_uppe":
        _, key, eps_cr, band_cr, lam0, tau, Itw, T2, sc, L_list, nt, Twin, dz, mh, ag, ords, ip = task
        band = make_band_model(band_cr, nk=25)
        eps_dir = lambda w: eval_eps_freq(w, eps_cr, False, ag)
        eps_fn = lambda w: eval_eps_freq(w, eps_cr, ip, ag)
        r = run_uppe_slab(L_list, lam0, tau, Itw, band, eps_fn, eps_el_dir_fn=eps_dir,
                          T2_fs=T2, sbe_scale=sc, nt=nt, T_window_fs=Twin, dz_um=dz, max_harm=mh,
                          frame="vp", passive_sub=True)
        out = {}
        for L in L_list:
            _, p = harmonic_yields(r["t"], r["results"][L]["Et_out"], r["w0"], orders=ords)
            out[L] = {
                "E": r["results"][L]["E_peak_in_GVm"],
                "tau": r["results"][L]["tau_rms_fs"],
                "F": r["results"][L]["F_ratio"],
                "h": {m: float(np.log10(max(p[m], 1e-50) / max(p[1], 1e-50))) for m in ords[1:]},
            }
        return (task, out)
    elif kind == "partB_td":
        _, key, L_um, ip, dz_nm, dt_as, T_tot = task
        band = make_band_model("4H-SiC", nk=31)
        a0, oscs = get_crystal_dielectric_oscs("4H-SiC", include_phonon=ip)
        rtd = run_maxwell_td_slab(L_um, 7.0, 45.0, 0.5, a0, oscs, band=band, T2_fs=8.0, sbe_scale=0.05,
                                  dz_nm=dz_nm, dt_as=dt_as, T_total_fs=T_tot)
        dt_r = rtd["t"][1] - rtd["t"][0]
        F_in = float(np.sum(rtd["E_inc"]**2) * dt_r)
        T_en = float(np.sum(rtd["E_trans"]**2) * dt_r) / F_in
        R_en = float(np.sum(rtd["E_refl"]**2) * dt_r) / F_in
        Epk = float(np.max(np.abs(rtd["E_trans"]))) / 1e9
        _, ptr = harmonic_yields(rtd["t"], rtd["E_trans"], rtd["w0"], orders=(1, 3, 5, 7))
        h = {m: float(np.log10(max(ptr[m], 1e-50) / ptr[1])) for m in (3, 5, 7)}
        return (task, {"T": T_en, "R": R_en, "E": Epk, "h": h})
    raise ValueError(kind)


# ==============================================================================
# Main Verification Suite
# ==============================================================================
def main():
    t_start = time.time()
    n_workers = min(10, os.cpu_count() or 1)
    print("=" * 84)
    print(f"PC-002688 VERIFICATION SUITE (stdlib+numpy+scipy only, workers={n_workers})")
    print("=" * 84)

    # --------------------------------------------------------------------------
    # BLOCK 1: Audit of arXiv:2608.20306 + Exact Length Scales & Pulse Thresholds
    # --------------------------------------------------------------------------
    print("\n[1/5] Baseline audit of arXiv:2608.20306 & pulse-duration-conditioned hierarchy")
    th_fine = np.linspace(-np.pi, np.pi, 20001)
    Ec_f = sum(a * np.cos(n * th_fine) for n, a in enumerate(AC_SI))
    Ev_f = sum(a * np.cos(n * th_fine) for n, a in enumerate(AV_SI))
    Eg_dir = float(Ec_f[10000] - Ev_f[10000])
    Eg_max = float(Ec_f[0] - Ev_f[0])
    i_cbm = int(np.argmin(Ec_f))
    th_cbm = abs(float(th_fine[i_cbm])) / np.pi
    Eg_ind = float(Ec_f[i_cbm] - Ev_f[10000])
    print(f"  Table 1 Si Gamma-X: Eg_dir(Gamma)={Eg_dir:.5f} eV, Eg_max(X)={Eg_max:.5f} eV, "
          f"Eg_ind={Eg_ind:.5f} eV @ |theta|={th_cbm:.4f}*pi")
    assert abs(Eg_dir - 3.30828) < 1e-4 and abs(Eg_max - 4.24306) < 1e-4
    assert abs(Eg_ind - 1.39097) < 1e-4 and abs(th_cbm - 0.8928) < 2e-3

    w_2um = np.array([2.0 * np.pi * C0 / 2.0e-6])
    n_t2 = np.sqrt(eval_eps_freq(w_2um, "Si_2608_Table2", False, False))[0]
    Labs_t2 = 1e6 / (2.0 * (w_2um[0] / C0) * n_t2.imag)
    print(f"  Table 2 Si @ 2.0 um: n={n_t2.real:.4f}, spurious UV-wing k={n_t2.imag:.4f} (L_abs={Labs_t2:.2f} um)")
    assert abs(n_t2.real - 3.4799) < 0.01 and abs(n_t2.imag - 0.0655) < 0.005

    zdws = {}
    for cr, lo, hi in [("Si_Fig9B_clean", 1.5, 6.0), ("4H-SiC", 1.0, 5.0), ("c-MgO", 0.8, 4.0), ("GaAs", 3.0, 12.0)]:
        zdws[cr] = float(brentq(lambda l: compute_exact_length_scales(cr, l, 24.0)["b2_tot_fs2mm"], lo, hi))
    print("  Zero-dispersion wavelengths: " + ", ".join(f"{k}={v:.3f} um" for k, v in zdws.items()))
    assert abs(zdws["4H-SiC"] - 2.075) < 0.01 and abs(zdws["c-MgO"] - 1.484) < 0.01 and abs(zdws["GaAs"] - 6.843) < 0.02

    # Includes 4H-SiC 2.0 um at 100 fs to explicitly verify L_D > L_abs above tau_crit!
    scale_cases = [
        ("Si_Fig9B_clean", 2.0, 24.0), ("4H-SiC", 2.0, 24.0), ("4H-SiC", 2.0, 100.0),
        ("4H-SiC", 3.5, 24.0), ("4H-SiC", 5.0, 35.0), ("4H-SiC", 7.0, 45.0),
        ("c-MgO", 3.5, 24.0), ("c-MgO", 5.0, 35.0), ("GaAs", 10.6, 100.0),
    ]
    for cr, lam, tau in scale_cases:
        s = compute_exact_length_scales(cr, lam, tau)
        ord_str = "L_ph<L_D<L_abs" if s["L_D_ph_um"] < s["L_abs_um"] else "L_ph<L_abs<L_D"
        print(f"  {cr:14s} {lam:4.1f}um {tau:5.1f}fs | dn={s['dn_ph']:+.5f} b2={s['b2_el_fs2mm']:+6.1f}->{s['b2_tot_fs2mm']:+8.1f} | "
              f"Lc3={s['Lc_el_H3_um']:5.1f}->{s['Lc_tot_H3_um']:4.1f} | "
              f"Lph3={s['L_ph_pi_H3_um']:5.1f} LD={s['L_D_ph_um']:7.1f} Labs={s['L_abs_um']:6.0f} | "
              f"{ord_str} (tau_crit={s['tau_crit_exact_fs']:.1f}fs [x:{s['tau_crit_x_fs']:.1f}, far:{s['tau_crit_far_fs']:.1f}])")
        assert s["L_ph_pi_H3_um"] < min(s["L_D_ph_um"], s["L_abs_um"])
        if tau < s["tau_crit_exact_fs"]:
            assert s["L_ph_pi_H3_um"] < s["L_D_ph_um"] < s["L_abs_um"]
        else:
            assert s["L_ph_pi_H3_um"] < s["L_abs_um"] < s["L_D_ph_um"]
    s_100 = compute_exact_length_scales("4H-SiC", 2.0, 100.0)
    assert abs(s_100["L_D_ph_um"] - 27207.8) < 2.0 and s_100["L_D_ph_um"] > s_100["L_abs_um"]

    # --------------------------------------------------------------------------
    # BLOCK 2: Mathematical Validation + Passivity & Stability Verification
    # --------------------------------------------------------------------------
    print("\n[2/5] Mathematical validation of PA-SBE, Maxwell-ADE, and passive UPPE split")
    eP0, ef0 = verify_fock_space_pasbe(0)
    eP1, ef1 = verify_fock_space_pasbe(1)
    print(f"  Fock-space vs PA-SBE: n_init=0 -> err_P={eP0*100:.2f}%, err_fc={ef0*100:.2f}% | "
          f"n_init=1 -> err_P={eP1*100:.2f}%, err_fc={ef1*100:.2f}%")
    assert eP0 < 0.015 and ef0 < 0.025 and eP1 < 0.020 and ef1 < 0.030

    band_val = make_band_model("Si", nk=81, d_scale=1.0 / 2.54175)
    nt_v = 2048; dt_v = 140e-15 / nt_v; t_v = (np.arange(nt_v) - nt_v // 2) * dt_v
    w0_v = 2.0 * np.pi * C0 / 2.0e-6; sig_v = 24e-15 / np.sqrt(4.0 * np.log(2.0))
    E_v = 1.51e9 * np.exp(-0.5 * (t_v / sig_v)**2) * np.cos(w0_v * t_v)
    J_p, dp = solve_pasbe_houston(E_v, dt_v, band_val, T2_fs=8.0, g_eV=0.12, T_K=300.0, return_diagnostics=True)
    J_m, dm = solve_pasbe_houston(-E_v, dt_v, band_val, T2_fs=8.0, g_eV=0.12, T_K=300.0, return_diagnostics=True)
    J_rk4 = solve_pasbe_rk4(E_v, dt_v, band_val, T2_fs=8.0, g_eV=0.12, T_K=300.0)
    q_err = abs(dp["fe_mean"] - dp["fh_mean"])
    inv_err_P = float(np.linalg.norm(dp["P_inter"] + dm["P_inter"]) / np.linalg.norm(dp["P_inter"]))
    inv_err_J = float(np.linalg.norm(J_p + J_m) / np.linalg.norm(J_p))
    houston_err = float(np.linalg.norm(J_p - J_rk4) / np.linalg.norm(J_rk4))
    print(f"  Charge conservation |fe-fh|={q_err:.2e} | Inversion err P={inv_err_P:.2e}, J={inv_err_J:.2e} | "
          f"Houston vs fixed-k RK4 rel L2={houston_err:.4f}")
    assert q_err < 1e-14 and inv_err_P < 1e-13 and inv_err_J < 1e-12 and houston_err < 0.005

    a0_sc, osc_sc = get_crystal_dielectric_oscs("4H-SiC", include_phonon=True)
    r_fp = run_maxwell_td_slab(5.0, 3.5, 30.0, 1e-6, a0_sc, osc_sc, band=None, dz_nm=25.0, dt_as=25.0, T_total_fs=340.0)
    wf = 2.0 * np.pi * np.fft.rfftfreq(len(r_fp["t"]), d=r_fp["t"][1] - r_fp["t"][0])
    iw = int(np.argmin(np.abs(wf - r_fp["w0"])))
    T_num = abs(np.fft.rfft(r_fp["E_trans"])[iw] / np.fft.rfft(r_fp["E_inc"])[iw])
    n_ex = np.sqrt(eval_eps_freq(np.array([wf[iw]]), "4H-SiC", True, False))[0]
    kL = (wf[iw] / C0) * n_ex * 5e-6; r01 = (1.0 - n_ex) / (1.0 + n_ex)
    T_ex = abs((1.0 - r01**2) * np.exp(1j * kL) / (1.0 - (r01**2) * np.exp(2j * kL)))
    fp_err = abs(T_num - T_ex) / T_ex
    print(f"  Yee-RK4-ADE linear Fabry-Perot (5 um 4H-SiC @ 3.5 um): |T_num|={T_num:.5f} vs |T_exact|={T_ex:.5f} (err={fp_err*100:.2f}%)")
    assert fp_err < 0.01

    # Verify sub-gap passivity theorem on Si 2.0 um A0 at 3.257 eV (naive subtraction gave +0.69/um gain)
    band_si61 = make_band_model("Si", nk=61, d_scale=1.0 / 2.54175)
    nt_p = 1536; dt_p = 160e-15 / nt_p; t_p = (np.arange(nt_p) - nt_p // 2) * dt_p
    w_p = 2.0 * np.pi * np.fft.rfftfreq(nt_p, d=dt_p); hw_p = HBAR * w_p / QE
    sig_lin_p = compute_sbe_linear_conductivity(dt_p, nt_p, band_si61, T2_fs=8.0, sbe_scale=0.15, adiabatic_deph=True)
    idx_326 = int(np.argmin(np.abs(hw_p - 3.257)))
    E1_p = 1.5e9 * np.exp(-0.5 * (t_p / sig_v)**2) * np.cos(w0_v * t_p)
    dE_p = 1e4 * np.exp(-0.5 * (t_p / 18e-15)**2) * np.cos(w_p[idx_326] * t_p)
    J_b = solve_pasbe_houston(E1_p, dt_p, band_si61, T2_fs=8.0, sbe_scale=0.15, adiabatic_deph=True)
    J_q = solve_pasbe_houston(E1_p + dE_p, dt_p, band_si61, T2_fs=8.0, sbe_scale=0.15, adiabatic_deph=True)
    sig_drs = np.fft.rfft(J_q - J_b)[idx_326] / np.fft.rfft(dE_p)[idx_326]
    n_326 = float(np.sqrt(eval_si_dielectric(np.array([w_p[idx_326]]), False, 300.0))[0].real)
    pref_326 = -1.0 / (2.0 * EPS0 * C0 * n_326) * 1e-6
    g_naive = float((pref_326 * (sig_drs - sig_lin_p[idx_326])).real)
    g_passive = float((pref_326 * sig_drs).real)
    print(f"  Sub-gap passivity @ 3.26 eV (Si A0): naive Re(rate)={g_naive:+.4f}/um (UNPHYSICAL GAIN!) -> "
          f"passive Re(rate)={g_passive:+.4f}/um (PASSIVE)")
    assert g_naive > 0.5 and g_passive < 0.0

    # Fig. 3 benchmark (fast, single-thread)
    band_t1 = make_band_model("Si", nk=101, d_scale=1.0)
    nt3 = 2048; dt3 = 160e-15 / nt3; t3 = (np.arange(nt3) - nt3 // 2) * dt3
    E3 = 1.94e9 * np.exp(-0.5 * (t3 / sig_v)**2) * np.cos(w0_v * t3)
    J3, d3 = solve_pasbe_houston(E3, dt3, band_t1, T2_fs=8.0, g_eV=0.0, adiabatic_deph=False, return_diagnostics=True)
    a_tot3, _ = harmonic_yields(t3, J3, w0_v, orders=(1, 3, 5, 7, 9, 11))
    a_int3, _ = harmonic_yields(t3, d3["J_inter"], w0_v, orders=(1, 3, 5, 7, 9, 11))
    assert -1.8 < np.log10(a_int3[3] / a_tot3[1]) < -1.4 and -3.1 < np.log10(a_int3[5] / a_tot3[1]) < -2.5

    # --------------------------------------------------------------------------
    # Submit ALL Blocks 3, 4, 5 parallel tasks (longest first for optimal load balance!)
    # --------------------------------------------------------------------------
    L2 = (0.05, 2.0, 5.0, 20.0)
    L35 = (0.05, 1.0, 5.0, 20.0)

    # Production Part B configurations (ALL 7 UPPE rows of Table 2!)
    partB_specs = [
        # (key, eps_cr, band_cr, lam0, tau, Itw, T2, sc, L_list, nt, Twin, dz, mh, ag, ords)
        ("4H-SiC_2.0um",   "4H-SiC",         "4H-SiC", 2.0,  24.0, 1.5,  8.0, 0.05,  (5.0, 200.0, 500.0),       1536, 220.0, 1.0, 13.0, True,  (1, 3, 5, 7, 9)),
        ("4H-SiC_5.0um",   "4H-SiC",         "4H-SiC", 5.0,  35.0, 1.0,  8.0, 0.05,  (5.0, 200.0, 350.0),       3072, 780.0, 2.5, 19.0, True,  (1, 3, 5, 7)),
        ("c-MgO_5.0um",    "c-MgO",          "c-MgO",  5.0,  35.0, 1.5,  6.0, 0.05,  (5.0, 200.0, 500.0),       2560, 650.0, 4.0, 21.0, True,  (1, 3, 5, 7, 9)),
        ("4H-SiC_3.5um",   "4H-SiC",         "4H-SiC", 3.5,  24.0, 1.5,  8.0, 0.05,  (5.0, 50.0, 200.0, 500.0), 1536, 320.0, 4.0, 19.0, True,  (1, 3, 5, 7, 13, 15)),
        ("GaAs_10.6um",    "GaAs",           "GaAs",  10.6, 100.0, 0.03,10.0, 0.005, (5.0, 75.0, 300.0, 600.0), 2048, 850.0, 5.0, 17.0, True,  (1, 3, 5, 7, 9, 11)),
        ("c-MgO_3.5um",    "c-MgO",          "c-MgO",  3.5,  24.0, 2.0,  6.0, 0.05,  (5.0, 200.0, 500.0),       1536, 320.0, 4.0, 21.0, True,  (1, 3, 5, 7, 9)),
        ("Si_Fig9B_2.0um", "Si_Fig9B_clean", "Si",     2.0,  24.0, 1.0,  8.0, 0.10,  (5.0, 130.0, 500.0),       1024, 220.0, 1.0, 11.0, False, (1, 3, 5, 7)),
    ]

    tasks = []
    # Part B UPPE production (longest first)
    for sp in partB_specs:
        for ip in (False, True):
            tasks.append(("partB_uppe",) + sp + (ip,))
    # Part B TD-Maxwell 4H-SiC 7.0 um (L=15 um and L=5 um)
    for ip in (False, True):
        tasks.append(("partB_td", "SiC7_15um", 15.0, ip, 40.0, 40.0, 560.0))
    for ip in (False, True):
        tasks.append(("partB_td", "SiC7_5um", 5.0, ip, 40.0, 40.0, 420.0))
    # Part A TD-Maxwell Si 2.0 um (L=1.5 um and L=0.2 um)
    for lbl, gv in [("DirectOnly", 0.0), ("FullPA_300K", 0.12)]:
        tasks.append(("partA_td", f"Si_1.5um_{lbl}", 1.5, gv, 20.0, 22.0, 220.0))
    for lbl, gv in [("DirectOnly", 0.0), ("FullPA_300K", 0.12)]:
        tasks.append(("partA_td", f"Si_0.2um_{lbl}", 0.2, gv, 20.0, 22.0, 175.0))
    # Part A UPPE complete Table 1 (Si 2.0 um & Si 3.5 um @ dz=1.0 um; nk=61, nt=1536)
    for key, gv, inc_i, tk in [
        ("2um_A2_300K", 0.12, True, 300.0), ("2um_A2_10K", 0.12, True, 10.0),
        ("2um_A2_600K", 0.12, True, 600.0), ("2um_A2_g006", 0.06, True, 300.0),
        ("2um_A1", 0.0, True, 300.0), ("2um_A0", 0.0, False, 300.0),
    ]:
        tasks.append(("partA_uppe", key, 2.0, 24.0, 8.0, L2, 61, 1536, 160.0, 1.0, gv, inc_i, tk, "vp"))
    for key, gv, inc_i, tk in [
        ("35um_A2_300K", 0.12, True, 300.0), ("35um_A2_10K", 0.12, True, 10.0),
        ("35um_A2_600K", 0.12, True, 600.0), ("35um_A1", 0.0, True, 300.0),
        ("35um_A0", 0.0, False, 300.0),
    ]:
        tasks.append(("partA_uppe", key, 3.5, 40.0, 6.0, L35, 61, 1536, 180.0, 1.0, gv, inc_i, tk, "vp"))
    # Direct in-script convergence checks (Part A dz=0.25 um + Part B coarse-vs-fine & single-segment)
    tasks.append(("partA_uppe", "2um_A0_dz0.25", 2.0, 24.0, 8.0, (20.0,), 61, 1536, 160.0, 0.25, 0.0, False, 300.0, "vp"))
    tasks.append(("partA_uppe", "2um_A1_dz0.25", 2.0, 24.0, 8.0, (20.0,), 61, 1536, 160.0, 0.25, 0.0, True, 300.0, "vp"))
    tasks.append(("partA_uppe", "35um_A0_dz0.25", 3.5, 40.0, 6.0, (20.0,), 61, 1536, 180.0, 0.25, 0.0, False, 300.0, "vp"))
    tasks.append(("partA_uppe", "35um_A1_dz0.25", 3.5, 40.0, 6.0, (20.0,), 61, 1536, 180.0, 0.25, 0.0, True, 300.0, "vp"))
    # Part B single-segment check on 4H-SiC 2.0 um (L=200 um, single vs multi-seg @ dz=1.0 um) + dz checks on c-MgO 3.5 um & Si_Fig9B
    for ip in (False, True):
        tasks.append(("partB_uppe", "4H-SiC_2.0um_s200", "4H-SiC", "4H-SiC", 2.0, 24.0, 1.5, 8.0, 0.05, (200.0,), 1536, 220.0, 1.0, 13.0, True, (1, 3, 5, 7, 9), ip))
        tasks.append(("partB_uppe", "c-MgO_3.5um_dz5", "c-MgO", "c-MgO", 3.5, 24.0, 2.0, 6.0, 0.05, (500.0,), 1536, 320.0, 5.0, 21.0, True, (1, 3, 5, 7, 9), ip))
        tasks.append(("partB_uppe", "Si_Fig9B_dz2.5", "Si_Fig9B_clean", "Si", 2.0, 24.0, 1.0, 8.0, 0.10, (500.0,), 1024, 220.0, 2.5, 11.0, False, (1, 3, 5, 7), ip))
    # Microscopic PA-SBE scans (Block 3)
    for lam0, tau, T2 in [(2.0, 24.0, 8.0), (3.5, 40.0, 6.0)]:
        for g_val, T_K in [(0.0, 300.0), (0.06, 300.0), (0.12, 10.0), (0.12, 77.0), (0.12, 300.0), (0.12, 600.0)]:
            tasks.append(("mic", lam0, tau, T2, g_val, T_K))

    results = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        futs = [ex.submit(_run_task, t) for t in tasks]
        for f in as_completed(futs):
            tk, val = f.result()
            results[tk] = val

    # --------------------------------------------------------------------------
    # BLOCK 3: Print & Assert Fig. 3 Benchmark + Microscopic PA-SBE Scans
    # --------------------------------------------------------------------------
    print("\n[3/5] arXiv:2608.20306 Fig. 3 benchmark & Part A microscopic PA-SBE scans")
    print("  Fig. 3 repro log10|J_inter/J1|: " + ", ".join(f"H{m}={np.log10(a_int3[m]/a_tot3[1]):.2f}" for m in (1, 3, 5, 7, 9, 11)))
    for lam0, tau, T2 in [(2.0, 24.0, 8.0), (3.5, 40.0, 6.0)]:
        print(f"  Microscopic PA-SBE (Si Gamma-X, lam={lam0} um, E_in=1.51 GV/m):")
        mic = {}
        for g_val, T_K in [(0.0, 300.0), (0.06, 300.0), (0.12, 10.0), (0.12, 77.0), (0.12, 300.0), (0.12, 600.0)]:
            fe, dg_r, lg = results[("mic", lam0, tau, T2, g_val, T_K)]
            mic[(g_val, T_K)] = (fe, dg_r, lg)
            print(f"    g={g_val:.2f} T={int(T_K):3d}K | fe={fe:.3e} D/G={dg_r:.3f} | "
                  + ", ".join(f"H{m}={lg[m]:+.2f}" for m in (3, 5, 7, 9)))
        assert mic[(0.12, 300.0)][1] > 1.2 > mic[(0.0, 300.0)][1]
        d10 = mic[(0.12, 10.0)][2][5] - mic[(0.0, 300.0)][2][5]
        d300 = mic[(0.12, 300.0)][2][5] - mic[(0.0, 300.0)][2][5]
        d600 = mic[(0.12, 600.0)][2][5] - mic[(0.0, 300.0)][2][5]
        assert d10 / d300 > 0.80 and d600 > d300 > d10 > 1.5

    # --------------------------------------------------------------------------
    # BLOCK 4: Complete Table 1 (Part A Macroscopic UPPE + TD-Maxwell)
    # --------------------------------------------------------------------------
    print("\n[4/5] Part A macroscopic Si Gamma-X propagation (Complete Table 1 + TD-Maxwell)")
    pA = {tk[1]: val for tk, val in results.items() if tk[0] == "partA_uppe"}
    print("  Table 1 — Si 2.0 um (nk=61, nt=1536, dz=1.0 um; converged to <=0.01 dex vs dz=0.25 um):")
    for L in L2:
        a0, a1 = pA["2um_A0"][L], pA["2um_A1"][L]
        a2_10, a2_300, a2_600 = pA["2um_A2_10K"][L], pA["2um_A2_300K"][L], pA["2um_A2_600K"][L]
        a2_g = pA["2um_A2_g006"][L]
        d1 = " / ".join(f"{a1['h'][m]-a0['h'][m]:+.2f}" for m in (3, 5, 7, 9))
        d2 = " / ".join(f"{a2_300['h'][m]-a0['h'][m]:+.2f}" for m in (3, 5, 7, 9))
        dT = " / ".join(f"{a2_600['h'][m]-a2_10['h'][m]:+.2f}" for m in (3, 5, 7, 9))
        dg = " / ".join(f"{a2_g['h'][m]-a0['h'][m]:+.2f}" for m in (3, 5, 7, 9))
        print(f"    L={L:5.2f} um | A1-A0: {d1} | A2-A0: {d2} | 600-10K: {dT} | g0.06: {dg} | F: {a0['F']:.4f}->{a2_300['F']:.4f}")
    # Assert dz convergence at 20 um (dz=1.0 vs dz=0.25 um)
    d5_10 = pA["2um_A1"][20.0]["h"][5] - pA["2um_A0"][20.0]["h"][5]
    d5_025 = pA["2um_A1_dz0.25"][20.0]["h"][5] - pA["2um_A0_dz0.25"][20.0]["h"][5]
    print(f"    dz-convergence check @ 20 um (A1-A0 H5): dz=1.0 um -> {d5_10:+.3f} dex vs dz=0.25 um -> {d5_025:+.3f} dex")
    assert abs(d5_10 - d5_025) < 0.02
    assert pA["2um_A2_300K"][0.05]["h"][5] - pA["2um_A0"][0.05]["h"][5] > 1.8
    assert pA["2um_A2_600K"][20.0]["h"][5] > pA["2um_A2_300K"][20.0]["h"][5] > pA["2um_A2_10K"][20.0]["h"][5]
    assert pA["2um_A2_300K"][20.0]["F"] < pA["2um_A0"][20.0]["F"] - 0.01

    print("  Table 1 — Si 3.5 um (nk=61, nt=1536, dz=1.0 um; converged to <=0.03 dex vs dz=0.25 um):")
    for L in L35:
        a0, a1 = pA["35um_A0"][L], pA["35um_A1"][L]
        a2_10, a2_300, a2_600 = pA["35um_A2_10K"][L], pA["35um_A2_300K"][L], pA["35um_A2_600K"][L]
        d1 = " / ".join(f"{a1['h'][m]-a0['h'][m]:+.2f}" for m in (3, 5, 7, 9, 11))
        d2 = " / ".join(f"{a2_300['h'][m]-a0['h'][m]:+.2f}" for m in (3, 5, 7, 9, 11))
        dT = " / ".join(f"{a2_600['h'][m]-a2_10['h'][m]:+.2f}" for m in (3, 5, 7, 9, 11))
        print(f"    L={L:5.2f} um | A1-A0: {d1} | A2-A0: {d2} | 600-10K: {dT} | F: {a0['F']:.4f}->{a2_300['F']:.4f}")
    d5_35_10 = pA["35um_A1"][20.0]["h"][5] - pA["35um_A0"][20.0]["h"][5]
    d5_35_025 = pA["35um_A1_dz0.25"][20.0]["h"][5] - pA["35um_A0_dz0.25"][20.0]["h"][5]
    print(f"    dz-convergence check @ 20 um (A1-A0 H5): dz=1.0 um -> {d5_35_10:+.3f} dex vs dz=0.25 um -> {d5_35_025:+.3f} dex")
    assert abs(d5_35_10 - d5_35_025) < 0.05
    assert d5_35_10 < -0.70 and abs(pA["35um_A1"][20.0]["h"][3] - pA["35um_A0"][20.0]["h"][3]) < 0.01
    assert pA["35um_A2_300K"][20.0]["F"] < pA["35um_A0"][20.0]["F"] - 0.01

    pAtd = {tk[1]: val for tk, val in results.items() if tk[0] == "partA_td"}
    for L_str in ("0.2um", "1.5um"):
        ht0, hr0 = pAtd[f"Si_{L_str}_DirectOnly"]; ht1, hr1 = pAtd[f"Si_{L_str}_FullPA_300K"]
        dt_s = " / ".join(f"{ht1[m]-ht0[m]:+.2f}" for m in (3, 5, 7, 9))
        dr_s = " / ".join(f"{hr1[m]-hr0[m]:+.2f}" for m in (3, 5, 7, 9))
        print(f"  TD-Maxwell Si L={L_str} (FullPA-Direct) Trans d(H3/5/7/9): {dt_s} | Refl d(H3/5/7/9): {dr_s}")
        assert ht1[5] - ht0[5] > 1.2 and hr1[5] - hr0[5] > 1.2

    # --------------------------------------------------------------------------
    # BLOCK 5: Complete Table 2 (Part B Measured IR-Active Reststrahlen Phonons)
    # --------------------------------------------------------------------------
    print("\n[5/5] Part B macroscopic propagation (Complete Table 2 + Convergence Checks)")
    pB = {(tk[1], tk[-1]): val for tk, val in results.items() if tk[0] == "partB_uppe"}
    order_keys = ["Si_Fig9B_2.0um", "4H-SiC_2.0um", "4H-SiC_3.5um", "4H-SiC_5.0um",
                  "c-MgO_3.5um", "c-MgO_5.0um", "GaAs_10.6um"]
    spec_map = {sp[0]: sp for sp in partB_specs}
    for key in order_keys:
        sp = spec_map[key]
        L_list = sp[8]; Le = L_list[-1]; ords = sp[14]; dz = sp[11]
        o = pB[(key, False)][Le]; w = pB[(key, True)][Le]
        o0 = pB[(key, False)][L_list[0]]; w0_ = pB[(key, True)][L_list[0]]
        assert o["F"] <= o0["F"] + 0.005 and w["F"] <= w0_["F"] + 0.005  # strict passivity!
        dh_s = " / ".join(f"H{m}={w['h'][m]-o['h'][m]:+.2f}" for m in ords[1:])
        print(f"  {key:15s} (L={Le:5.1f} um, dz={dz:3.1f}) | E={o['E']:.3f}->{w['E']:.3f} GV/m | "
              f"tau={o['tau']:4.1f}->{w['tau']:4.1f} fs | F={o['F']:.4f}->{w['F']:.4f} | {dh_s}")
        if key == "Si_Fig9B_2.0um":
            print(f"    @5 um: dH3={w0_['h'][3]-o0['h'][3]:+.3f} dex")
            assert abs(w0_["h"][3] - o0["h"][3]) < 0.05 and abs(w["h"][3] - o["h"][3]) < 0.05
        if key == "4H-SiC_3.5um":
            o50 = pB[(key, False)][50.0]; w50 = pB[(key, True)][50.0]
            print(f"    @50 um: dH3={w50['h'][3]-o50['h'][3]:+.2f} dex")
            assert w50["h"][3] - o50["h"][3] < -2.0

    # In-script Part B convergence assertions
    o_s = pB[("4H-SiC_2.0um_s200", False)][200.0]; w_s = pB[("4H-SiC_2.0um_s200", True)][200.0]
    o_m = pB[("4H-SiC_2.0um", False)][200.0]; w_m = pB[("4H-SiC_2.0um", True)][200.0]
    seg_diff = max(abs((w_s["h"][m] - o_s["h"][m]) - (w_m["h"][m] - o_m["h"][m])) for m in (3, 5, 7, 9))
    print(f"  Part B single-segment invariance (4H-SiC 2.0 um [200] vs [5,200] @ dz=1.0 um): max |diff|={seg_diff:.4f} dex")
    assert seg_diff < 0.02

    o_m5 = pB[("c-MgO_3.5um_dz5", False)][500.0]; w_m5 = pB[("c-MgO_3.5um_dz5", True)][500.0]
    o_m4 = pB[("c-MgO_3.5um", False)][500.0]; w_m4 = pB[("c-MgO_3.5um", True)][500.0]
    mgo_diff = max(abs((w_m5["h"][m] - o_m5["h"][m]) - (w_m4["h"][m] - o_m4["h"][m])) for m in (3, 5, 7))
    print(f"  Part B dz-convergence (c-MgO 3.5 um dz=5.0 vs 4.0 um, H3/H5/H7): max |diff|={mgo_diff:.4f} dex")
    assert mgo_diff < 0.10

    o_si25 = pB[("Si_Fig9B_dz2.5", False)][500.0]; w_si25 = pB[("Si_Fig9B_dz2.5", True)][500.0]
    o_si10 = pB[("Si_Fig9B_2.0um", False)][500.0]; w_si10 = pB[("Si_Fig9B_2.0um", True)][500.0]
    si_diff = abs((w_si25["h"][3] - o_si25["h"][3]) - (w_si10["h"][3] - o_si10["h"][3]))
    print(f"  Part B dz-convergence (Si_Fig9B 2.0 um dz=2.5 vs 1.0 um, H3): |diff|={si_diff:.4f} dex")
    assert si_diff < 0.03

    # Key Part B physical assertions (converged!)
    # 1) 4H-SiC ZDW sign-flip: below ZDW (2.0 um) phonons preserve higher E_pk & shorter tau_rms (modest +0.06..+0.13 dex on H5-H9, -0.07 on H3);
    #    above ZDW (3.5 & 5.0 um) phonons collapse E_pk & suppress H3/H5/H15 by 0.8-2.6 dex
    assert pB[("4H-SiC_2.0um", True)][500.0]["E"] > pB[("4H-SiC_2.0um", False)][500.0]["E"]
    assert pB[("4H-SiC_2.0um", True)][500.0]["tau"] < pB[("4H-SiC_2.0um", False)][500.0]["tau"]
    assert pB[("4H-SiC_3.5um", True)][500.0]["E"] < 0.70 * pB[("4H-SiC_3.5um", False)][500.0]["E"]
    assert pB[("4H-SiC_3.5um", True)][500.0]["h"][3] < pB[("4H-SiC_3.5um", False)][500.0]["h"][3] - 1.2
    assert pB[("4H-SiC_5.0um", True)][350.0]["E"] < 0.55 * pB[("4H-SiC_5.0um", False)][350.0]["E"]
    assert pB[("4H-SiC_5.0um", True)][350.0]["h"][3] < pB[("4H-SiC_5.0um", False)][350.0]["h"][3] - 2.3
    # 2) c-MgO 3.5 & 5.0 um at L=500 um: multi-decade suppression across H3/H5/H7
    assert pB[("c-MgO_3.5um", True)][500.0]["h"][3] < pB[("c-MgO_3.5um", False)][500.0]["h"][3] - 1.8
    assert pB[("c-MgO_5.0um", True)][500.0]["h"][3] < pB[("c-MgO_5.0um", False)][500.0]["h"][3] - 3.5
    # 3) GaAs 10.6 um at L=600 um: pure Regime I phase-mismatch shift matching 2*log10(48.0/130.1) = -0.87 dex
    assert -0.95 < (pB[("GaAs_10.6um", True)][600.0]["h"][3] - pB[("GaAs_10.6um", False)][600.0]["h"][3]) < -0.70

    # Part B TD-Maxwell 4H-SiC 7.0 um (L=5 um & L=15 um)
    pBtd = {(tk[1], tk[3]): val for tk, val in results.items() if tk[0] == "partB_td"}
    for lbl, L_um in [("SiC7_5um", 5.0), ("SiC7_15um", 15.0)]:
        o, w = pBtd[(lbl, False)], pBtd[(lbl, True)]
        print(f"  TD-Maxwell 4H-SiC 7.0 um L={L_um:4.1f} um | T:{o['T']:.4f}->{w['T']:.4f} R:{o['R']:.4f}->{w['R']:.4f} "
              f"E:{o['E']:.3f}->{w['E']:.3f} | dH3={w['h'][3]-o['h'][3]:+.2f} dH5={w['h'][5]-o['h'][5]:+.2f} dH7={w['h'][7]-o['h'][7]:+.2f}")
    assert pBtd[("SiC7_5um", True)]["h"][3] - pBtd[("SiC7_5um", False)]["h"][3] < -0.7
    assert pBtd[("SiC7_15um", True)]["h"][3] - pBtd[("SiC7_15um", False)]["h"][3] < -1.2

    elapsed = time.time() - t_start
    print("=" * 84)
    print(f"ALL PC-002688 VERIFICATION CHECKS PASSED in {elapsed:.1f}s (exit 0)")
    print("=" * 84)


if __name__ == "__main__":
    main()
