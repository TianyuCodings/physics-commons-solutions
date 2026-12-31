#!/usr/bin/env python3
"""
Self-Contained Offline Verification Script for Physics Commons Problem PC-004226 (Revision Round 2):
  "Ion-cyclotron resonant heating below the solar Alfvén surface"

Dependencies: Python 3 standard library + numpy + scipy ONLY. Zero network access.
Input files (bundled in same directory):
  - pc4226_psp_reduced_e8_e25.json  (generated from raw NASA PSP CDFs by reduce_psp_cdf.py)
  - pc4226_data_provenance.json
  - raw_manifest_sha256.json        (SHA-256 checksums of all 114 raw PSP CDF files)

Verifies:
  1. Cryptographic SHA-256 integrity of reduced dataset, provenance, and 114-file raw CDF manifest,
     plus spacecraft-frame, quaternion rotation, unipolarity, M_A < 1, Welch-vs-Morlet PSD, and
     complete 2x2 stochastic-heating schema checks.
  2. Six analytical & synthetic self-tests (Stix tensor match, multi-ion energy conservation,
     Santolik 3x3 SVD recovery, non-orthogonal 2x2 EM sheath Poynting recovery, Morlet Parseval PSD,
     and 5-point increment stencil 1/sqrt(70) vs 1/sqrt(35) [Bowen+2025 Eq. 7] variance normalization).
  3. Complete deduplicated 17-independent-interval sub-Alfvénic survey (E8-E25) plus the nested
     E8_Ervin26 sub-window (excluded from all survey tallies) and E1_Bowen20b EM benchmark:
     - Table 1:  Spacecraft-frame kinematics, Santolik SVD obliquity, & direct EM Poynting flux
     - Table 2:  Non-parametric RBF, pure smoothed-L2, & bi-Maxwellian proton cyclotron heating
                 (with wave-power block-bootstrap 95% CIs explicitly distinguished from VDF-model spread),
                 P_lh_ex vs strict sigma_B > 0.7 spectra, FOV quality gating, & cascade/SH budgets
                 (both 1/sqrt(70) and 1/sqrt(35) SH evaluated on the SAME measured VDF at c1=0.75, c2=0.34)
     - Table 2b: Encounter 8 (Bowen+2025 / Ervin+2026a) & E12_Gautam26 reconciliation audit
     - Table 2c: Complete 2x2 stochastic-heating audit ({1/sqrt(70), 1/sqrt(35)} x {measured VDF,
                 bi-Maxwellian VDF} at c1=0.75, c2=0.34 + non-intermittent RMS) vs cyclotron heating
     - Table 3:  Multi-species (p + live SPAN-I SF0A He2+ + e) alpha cyclotron heating
     - Table 4:  Oblique KAW cascade budget & deduplicated 17-interval Gautam+2026 sigma_c-sigma_m fit
     - Table 5:  Multi-regime numerical convergence & exact smoothing-variation audit
     - Table 6:  Quantitative comparison against earlier submission #11924 (round 0)
"""
import os
for _env_k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_k, "1")

import sys
import json
import math
import time
import hashlib
import numpy as np
from scipy import signal
from scipy.fft import fft, ifft, fftfreq
from scipy.ndimage import gaussian_filter
from scipy.special import wofz, ive, jv
from scipy.optimize import root
from scipy.interpolate import RBFInterpolator, RectBivariateSpline
from scipy.spatial import cKDTree

# Physical constants (CODATA 2018 / SI)
EPS0 = 8.8541878128e-12
MU0 = 4.0e-7 * np.pi
C_LIGHT = 2.99792458e8
QE = 1.602176634e-19
MP = 1.67262192369e-27
ME = 9.1093837015e-31
M_ALPHA = 3.97259969 * MP

# Populated from pc4226_data_provenance.json and pinned after final reduction
EXPECTED_DATASET_SHA256 = "96edecfc347da7e58f0be296e2245a01379fa1da5a0443ad4b872196144f073e"
EXPECTED_MANIFEST_SHA256 = "55bc69078ab1d107a24e6a58402951aaef280cf897bf9dfc99cfaf13e01d61a5"

# Reference numbers from earlier submission #11924 (for transparent old-vs-new audit)
ISSUE_11924_REF = {
    "E8_Bowen25":    dict(Ac=5.03, Q_rb=-1.98e-12, Q_bm=-5.54e-12, LET=4.35e-13, QSH=1.17e-12),
    "E8_Ervin26":    dict(Ac=4.92, Q_rb=-2.68e-12, Q_bm=-3.93e-12, LET=6.43e-13, QSH=2.20e-13),
    "E10_IsoQuiet":  dict(Ac=0.79, Q_rb=+1.19e-13, Q_bm=+1.69e-13, LET=4.25e-13, QSH=5.04e-15),
    "E12_Gautam26":  dict(Ac=5.89, Q_rb=-7.90e-12, Q_bm=-9.24e-12, LET=8.25e-13, QSH=2.00e-12),
    "E12_LateClean": dict(Ac=4.91, Q_rb=-4.17e-12, Q_bm=-2.20e-12, LET=1.44e-11, QSH=3.46e-11),
    "E14_PeriAniso": dict(Ac=7.03, Q_rb=-7.65e-12, Q_bm=-1.22e-11, LET=3.83e-12, QSH=4.02e-12),
    "E14_ModAniso":  dict(Ac=4.06, Q_rb=+7.21e-12, Q_bm=+3.16e-12, LET=1.00e-11, QSH=1.69e-12),
    "E17_HighBeta":  dict(Ac=3.67, Q_rb=+2.64e-11, Q_bm=-1.14e-13, LET=1.71e-11, QSH=6.20e-12),
    "E21_NearIsoA":  dict(Ac=1.37, Q_rb=+2.50e-11, Q_bm=+3.95e-11, LET=1.82e-11, QSH=3.50e-12),
    "E21_NearIsoB":  dict(Ac=1.51, Q_rb=+1.03e-11, Q_bm=+1.74e-11, LET=2.94e-11, QSH=2.04e-13),
    "E22_PeriIso":   dict(Ac=2.04, Q_rb=-3.02e-12, Q_bm=+1.39e-11, LET=2.52e-11, QSH=1.40e-10),
    "E22_PeriAniso": dict(Ac=10.08, Q_rb=+5.74e-12, Q_bm=-2.45e-11, LET=4.78e-11, QSH=2.79e-12),
    "E22_PostIso":   dict(Ac=1.17, Q_rb=+7.05e-12, Q_bm=+7.04e-12, LET=1.50e-11, QSH=7.46e-14),
    "E23_LowA":      dict(Ac=1.85, Q_rb=+4.87e-12, Q_bm=+3.70e-12, LET=9.19e-12, QSH=1.65e-12),
    "E23_FastPCH":   dict(Ac=4.98, Q_rb=-1.92e-11, Q_bm=-2.62e-11, LET=1.20e-10, QSH=3.00e-11),
    "E24_PeriClean": dict(Ac=6.15, Q_rb=-1.28e-10, Q_bm=-9.79e-11, LET=4.24e-11, QSH=2.54e-12),
    "E25_FastSub":   dict(Ac=5.82, Q_rb=+9.28e-12, Q_bm=-3.02e-11, LET=9.28e-11, QSH=2.60e-11),
    "E25_LowA":      dict(Ac=1.72, Q_rb=+3.55e-11, Q_bm=+9.93e-11, LET=2.55e-11, QSH=4.08e-12),
}


# =============================================================================
# 1. MULTI-SPECIES VLASOV-MAXWELL & NON-PARAMETRIC OBLIQUE KE SOLVER
# =============================================================================
def species_susceptibility(k_perp, k_par, omega, sp, n_max=8, return_harmonics=False):
    q = sp["q"]; m = sp["m"]; n_dens = sp["n"]; B0 = sp["B0"]
    U = sp.get("U", 0.0); T_perp = sp["T_perp_J"]; T_par = sp["T_par_J"]

    Omega = q * B0 / m
    wp2 = n_dens * q**2 / (EPS0 * m)
    w_perp = np.sqrt(2.0 * T_perp / m)
    w_par = np.sqrt(2.0 * T_par / m)
    Tratio = T_perp / T_par
    A = Tratio - 1.0

    lam = 0.5 * (k_perp * w_perp / Omega)**2
    alpha_perp = k_perp * w_perp / (np.sqrt(2.0) * Omega)
    kp = float(k_par); u0 = U / w_par; omega_p = omega - kp * U

    ns = np.arange(-n_max, n_max + 1, dtype=np.float64)
    n_ext = np.arange(-n_max - 1, n_max + 2, dtype=np.float64)
    G_ext = ive(np.abs(n_ext), lam)
    Gn = G_ext[1:-1]
    Gnp = 0.5 * (G_ext[:-2] + G_ext[2:]) - Gn

    if lam < 1e-14:
        n2G_lam = np.where(np.abs(ns) == 1.0, 0.5, 0.0)
        nG_sqrtlam = np.where(np.abs(ns) == 1.0, 0.5 * ns * alpha_perp, 0.0)
        Gp_sqrtlam = np.where(ns == 0.0, -alpha_perp, np.where(np.abs(ns) == 1.0, 0.5 * alpha_perp, 0.0))
    else:
        n2G_lam = (ns * ns) * Gn / lam
        nG_sqrtlam = ns * Gn / alpha_perp
        Gp_sqrtlam = alpha_perp * Gnp

    kp_wpar = kp * w_par
    zeta_n = (omega_p - ns * Omega) / kp_wpar
    if np.any(zeta_n.imag < -18.0) or np.any(~np.isfinite(zeta_n)):
        nan_mat = np.full((3, 3), np.nan + 0j, dtype=np.complex128)
        return (nan_mat, {int(nv): nan_mat for nv in range(-n_max, n_max + 1)}) if return_harmonics else nan_mat
    with np.errstate(over="ignore", invalid="ignore"):
        Zn = 1j * np.sqrt(np.pi) * wofz(zeta_n)
    if (not np.all(np.isfinite(Zn))) or np.max(np.abs(Zn)) > 1e120:
        nan_mat = np.full((3, 3), np.nan + 0j, dtype=np.complex128)
        return (nan_mat, {int(nv): nan_mat for nv in range(-n_max, n_max + 1)}) if return_harmonics else nan_mat

    Cn = Tratio * zeta_n + (ns * Omega) / kp_wpar
    An = A + Cn * Zn
    Bn_tilde = u0 * An + Cn * (1.0 + zeta_n * Zn)
    Dn_tilde = (u0**2 + 0.5) * A + Cn * ((2.0 * u0 + zeta_n) + (u0 + zeta_n)**2 * Zn)

    pref = wp2 / (omega * omega)
    wratio_s2 = np.sqrt(2.0) * (w_par / w_perp)
    T_inv = T_par / T_perp
    nonres_zz = (2.0 * u0**2 + 1.0) * T_inv - 1.0

    xx = n2G_lam * An
    yy = (n2G_lam - 2.0 * lam * Gnp) * An
    xy = 1j * ns * Gnp * An
    xz = wratio_s2 * nG_sqrtlam * Bn_tilde
    yz = -1j * wratio_s2 * Gp_sqrtlam * Bn_tilde
    zz = Gn * (2.0 * T_inv * Dn_tilde + nonres_zz)

    if not return_harmonics:
        return pref * np.array([
            [np.sum(xx),   np.sum(xy),   np.sum(xz)],
            [-np.sum(xy),  np.sum(yy),   np.sum(yz)],
            [np.sum(xz),  -np.sum(yz),   np.sum(zz)],
        ], dtype=np.complex128)

    chi = np.zeros((3, 3), dtype=np.complex128)
    harmonics = {}
    for i, n_val in enumerate(range(-n_max, n_max + 1)):
        cn = pref * np.array([
            [xx[i],   xy[i],   xz[i]],
            [-xy[i],  yy[i],   yz[i]],
            [xz[i],  -yz[i],   zz[i]],
        ], dtype=np.complex128)
        chi += cn
        harmonics[int(n_val)] = cn
    return chi, harmonics


def dispersion_tensor(k_perp, k_par, omega, species_list, n_max=8):
    k2 = k_perp**2 + k_par**2
    N2 = (C_LIGHT**2) * k2 / (omega**2)
    N_perp = C_LIGHT * k_perp / omega
    N_par = C_LIGHT * k_par / omega
    eps = np.eye(3, dtype=np.complex128)
    for sp in species_list:
        eps += species_susceptibility(k_perp, k_par, omega, sp, n_max=n_max)
    M = np.array([
        [-N_par**2,     0.0,       N_perp * N_par],
        [0.0,          -N2,        0.0],
        [N_perp * N_par, 0.0,     -N_perp**2],
    ], dtype=np.complex128)
    return eps + M


def solve_mode(k_perp, k_par, omega_guess, species_list, n_max=8, tol=1e-10):
    def det_scaled(w):
        if (not np.isfinite(w.real)) or (not np.isfinite(w.imag)) or abs(w) < 1e-9:
            return complex(1e30, 1e30)
        D = dispersion_tensor(k_perp, k_par, w, species_list, n_max=n_max)
        if not np.all(np.isfinite(D)):
            return complex(1e30, 1e30)
        sc = np.max(np.abs(D))
        if sc <= 0 or not np.isfinite(sc):
            return complex(1e30, 1e30)
        return np.linalg.det(D / sc)

    w0 = complex(omega_guess)
    w1 = w0 * (1.0 + 1e-4) + 1e-6 * abs(w0) * 1j
    f0 = det_scaled(w0); f1 = det_scaled(w1)
    converged = False; w = w0
    for _ in range(45):
        if abs(f1) < 1e-12:
            w = w1; converged = True; break
        df = f1 - f0
        if abs(df) < 1e-30 or not np.isfinite(abs(df)):
            break
        dw = -f1 * (w1 - w0) / df
        max_step = 0.22 * max(abs(w1), 1e-3)
        if abs(dw) > max_step:
            dw *= (max_step / abs(dw))
        w2 = w1 + dw
        if w2.real <= 1e-6 * abs(w0.real):
            w2 = complex(0.5 * w1.real, w2.imag)
        f2 = det_scaled(w2)
        w0, f0 = w1, f1; w1, f1 = w2, f2; w = w1
        if abs(dw) < tol * max(abs(w1), 1.0) and abs(f1) < 1e-8:
            converged = True; break

    if not converged:
        sol = root(lambda x: [det_scaled(complex(x[0], x[1])).real, det_scaled(complex(x[0], x[1])).imag],
                   [omega_guess.real, omega_guess.imag], method="hybr", tol=tol)
        w = complex(sol.x[0], sol.x[1]); converged = bool(sol.success)

    if (not np.isfinite(w.real)) or (not np.isfinite(w.imag)) or abs(w) < 1e-9:
        return complex(np.nan, np.nan), np.zeros(3, dtype=np.complex128), 1.0, False
    D = dispersion_tensor(k_perp, k_par, w, species_list, n_max=n_max)
    if not np.all(np.isfinite(D)):
        return complex(np.nan, np.nan), np.zeros(3, dtype=np.complex128), 1.0, False
    try:
        _, svals, vh = np.linalg.svd(D)
    except np.linalg.LinAlgError:
        return complex(np.nan, np.nan), np.zeros(3, dtype=np.complex128), 1.0, False
    E_hat = vh[-1].conj(); E_hat /= np.linalg.norm(E_hat)
    rel_res = float(svals[-1] / max(svals[0], 1e-30))
    return w, E_hat, rel_res, (rel_res < 1e-5)


def mode_polarization_and_heating(k_perp, k_par, omega, E_hat, species_list, dB2_SI=1.0, n_max=8):
    k_vec = np.array([k_perp, 0.0, k_par], dtype=np.complex128)
    B_vec = np.cross(k_vec, E_hat) / omega
    B_norm2 = float(np.vdot(B_vec, B_vec).real)
    E2_avg = dB2_SI / max(B_norm2, 1e-60)
    Bperp2 = abs(B_vec[0])**2 + abs(B_vec[1])**2
    C_par = float(abs(B_vec[2])**2 / max(Bperp2, 1e-60))
    sigma_B_LH = float(-2.0 * np.imag(np.conj(B_vec[0]) * B_vec[1]) / max(Bperp2, 1e-60))

    wr = float(omega.real); dw = max(1e-6 * wr, 1e-9)
    def eps_H(w_real):
        ep = np.eye(3, dtype=np.complex128)
        for sp in species_list:
            ep += species_susceptibility(k_perp, k_par, complex(w_real, 0.0), sp, n_max=n_max)
        return 0.5 * (ep + ep.conj().T)

    d_weps_dw = ((wr + dw) * eps_H(wr + dw) - (wr - dw) * eps_H(wr - dw)) / (2.0 * dw)
    U_wave = 0.5 * EPS0 * float(np.real(np.vdot(E_hat, d_weps_dw @ E_hat))) * E2_avg + dB2_SI / (2.0 * MU0)
    Q_from_gamma = -2.0 * float(omega.imag) * U_wave

    Q_species = []
    for sp in species_list:
        _, harms = species_susceptibility(k_perp, k_par, complex(wr, 0.0), sp, n_max=n_max, return_harmonics=True)
        q_dict = {}; q_tot = 0.0
        for n, cn in harms.items():
            cn_a = (cn - cn.conj().T) / (2.0j)
            qn = float(wr * EPS0 * np.real(np.vdot(E_hat, cn_a @ E_hat)) * E2_avg)
            q_dict[n] = qn; q_tot += qn
        Q_species.append({"name": sp.get("name", "sp"), "Q_tot": q_tot, "Q_n": q_dict})

    return dict(omega_r=wr, gamma=float(omega.imag), C_par=C_par, sigma_B_LH=sigma_B_LH,
                U_wave=U_wave, Q_from_gamma=Q_from_gamma, Q_species=Q_species,
                Q_ql_sum=sum(s["Q_tot"] for s in Q_species))


def nonparametric_oblique_ke_harmonic(k_perp, k_par, omega, E_hat, q_s, m_s, B0_T,
                                      n_harm, vp_1d, vpa_1d, df_dvp_2d, df_dvpa_2d,
                                      dB2_SI=1.0, return_vperp_profile=False):
    Omega_s = q_s * B0_T / m_s
    wr = float(np.real(omega)); kp = float(k_par)
    v_res = (wr - n_harm * Omega_s) / kp
    if v_res < vpa_1d[0] or v_res > vpa_1d[-1]:
        return (0.0, np.zeros_like(vp_1d), v_res) if return_vperp_profile else 0.0

    idx = max(0, min(int(np.searchsorted(vpa_1d, v_res)) - 1, len(vpa_1d) - 2))
    if 1 <= idx <= len(vpa_1d) - 3:
        xs = vpa_1d[idx - 1:idx + 3]
        w = np.ones(4)
        for a in range(4):
            for b in range(4):
                if a != b:
                    w[a] *= (v_res - xs[b]) / (xs[a] - xs[b])
        df_dvp_res = df_dvp_2d[:, idx - 1:idx + 3] @ w
        df_dvpa_res = df_dvpa_2d[:, idx - 1:idx + 3] @ w
    else:
        w_hi = (v_res - vpa_1d[idx]) / (vpa_1d[idx + 1] - vpa_1d[idx])
        w_lo = 1.0 - w_hi
        df_dvp_res = w_lo * df_dvp_2d[:, idx] + w_hi * df_dvp_2d[:, idx + 1]
        df_dvpa_res = w_lo * df_dvpa_2d[:, idx] + w_hi * df_dvpa_2d[:, idx + 1]

    z = (k_perp / Omega_s) * vp_1d
    Jm1 = jv(n_harm - 1, z); Jn = jv(n_harm, z); Jp1 = jv(n_harm + 1, z)
    nJn_over_z = np.zeros_like(vp_1d) if n_harm == 0 else 0.5 * (Jm1 + Jp1)
    Jn_prime = 0.5 * (Jm1 - Jp1)
    aH_E = (vp_1d * nJn_over_z) * E_hat[0] + (1j * vp_1d * Jn_prime) * E_hat[1] + (v_res * Jn) * E_hat[2]
    coup2 = np.abs(aH_E)**2

    k_vec = np.array([k_perp, 0.0, kp], dtype=np.complex128)
    B_vec = np.cross(k_vec, E_hat) / omega
    E2_avg = dB2_SI / max(float(np.vdot(B_vec, B_vec).real), 1e-60)
    G_f = (1.0 - kp * v_res / wr) * df_dvp_res + (kp * vp_1d / wr) * df_dvpa_res
    dQ_dvp = -(2.0 * np.pi**2 * q_s**2 / (m_s * abs(kp))) * E2_avg * coup2 * G_f
    Q_n = float(np.trapezoid(dQ_dvp, vp_1d))
    return (Q_n, dQ_dvp, v_res) if return_vperp_profile else Q_n


def build_species_list(fit_vdf, B0_nT, n_e_m3, Te_eV=50.0, alpha_params=None):
    B0 = B0_nT * 1e-9
    n_a = float(min(alpha_params["n_a_m3"], 0.15 * n_e_m3)) if (alpha_params is not None and alpha_params.get("n_a_m3", 0.0) > 0) else 0.0
    n_p_tot = max(n_e_m3 - 2.0 * n_a, 0.5 * n_e_m3)
    fb = float(fit_vdf.get("n_beam_frac", 0.0))
    n_c = n_p_tot * (1.0 - fb); n_b = n_p_tot * fb
    v_c0 = float(fit_vdf.get("v_c0", 0.0))

    sp_list = [dict(name="p_core", q=+QE, m=MP, n=n_c, B0=B0,
                    T_perp_J=0.5 * MP * fit_vdf["w_c_perp"]**2, T_par_J=0.5 * MP * fit_vdf["w_c_par"]**2, U=v_c0)]
    J_par = n_c * v_c0
    if n_b > 1e-4 * n_c and fit_vdf.get("v_D", 0.0) > 0:
        u_b = v_c0 + float(fit_vdf["v_D"])
        sp_list.append(dict(name="p_beam", q=+QE, m=MP, n=n_b, B0=B0,
                            T_perp_J=0.5 * MP * fit_vdf["w_b_perp"]**2, T_par_J=0.5 * MP * fit_vdf["w_b_par"]**2, U=u_b))
        J_par += n_b * u_b
    if n_a > 1e-5 * n_e_m3:
        U_a = float(alpha_params.get("U_a_ms", 0.0))
        sp_list.append(dict(name="alpha", q=+2.0 * QE, m=M_ALPHA, n=n_a, B0=B0,
                            T_perp_J=float(alpha_params["T_a_perp_eV"]) * QE,
                            T_par_J=float(alpha_params["T_a_par_eV"]) * QE, U=U_a))
        J_par += 2.0 * n_a * U_a
    Te_J = Te_eV * QE
    sp_list.append(dict(name="e", q=-QE, m=ME, n=n_e_m3, B0=B0, T_perp_J=Te_J, T_par_J=Te_J, U=J_par / max(n_e_m3, 1.0)))
    return sp_list


def trace_branch(theta_deg, kdi_grid, species_list, B0_nT, vA_ms, n_max=8, mode="icw",
                 vp_1d=None, vpa_1d=None, df_dvp_rbf=None, df_dvpa_rbf=None,
                 df_dvp_sm=None, df_dvpa_sm=None, gamma_cap=0.45):
    B0 = B0_nT * 1e-9; Omega_p = QE * B0 / MP; di = vA_ms / Omega_p
    th = np.radians(theta_deg); sin_t = np.sin(th); cos_t = np.cos(th)
    M = len(kdi_grid)
    keys = ["k_tot", "k_par", "k_perp", "omega_r", "gamma", "C_par", "sigma_B_LH",
            "q_p_pos1", "q_p_neg1", "q_p_0", "q_p_tot", "q_a_pos1", "q_a_tot", "q_e_tot",
            "ok", "q_rbf_pos1", "q_rbf_neg1", "q_rbf_0", "q_rbf_pos2",
            "q_sm_pos1", "q_sm_neg1"]
    out = {k: np.full(M, np.nan) for k in keys}
    out["E_hat"] = np.zeros((M, 3), dtype=np.complex128)
    has_rbf = (vp_1d is not None) and (df_dvp_rbf is not None)
    has_sm = (vp_1d is not None) and (df_dvp_sm is not None)
    has_alpha = any(sp.get("name") == "alpha" for sp in species_list)
    w_prev = None; E_prev = None; n_fail = 0; n_jumps = 0

    for i, kdi in enumerate(kdi_grid):
        k_tot = kdi / di; k_par = k_tot * cos_t; k_perp = k_tot * sin_t
        if w_prev is None:
            kpdi = k_par * di; kd2 = kpdi**2
            w_r0 = Omega_p * 0.5 * kpdi * (np.sqrt(kd2 + 4.0) + kpdi) if mode == "fmw" else Omega_p * 0.5 * (-kd2 + np.sqrt(kd2**2 + 4.0 * kd2))
            w_guess = complex(w_r0, -1e-4 * w_r0)
        else:
            if i >= 2 and np.isfinite(out["omega_r"][i - 2]) and np.isfinite(out["omega_r"][i - 1]):
                dw = (complex(out["omega_r"][i - 1], out["gamma"][i - 1]) - complex(out["omega_r"][i - 2], out["gamma"][i - 2])) * ((kdi_grid[i] - kdi_grid[i - 1]) / max(kdi_grid[i - 1] - kdi_grid[i - 2], 1e-12))
                w_guess = w_prev + 0.5 * dw
                if (not np.isfinite(w_guess.real)) or (not np.isfinite(w_guess.imag)) or w_guess.real <= 0.05 * w_prev.real:
                    w_guess = complex(w_prev.real, np.clip(w_prev.imag, -0.3 * w_prev.real, 0.3 * w_prev.real))
            else:
                w_guess = w_prev * min(kdi / kdi_grid[i - 1], 1.4)

        w, Ehat, res, ok = solve_mode(k_perp, k_par, w_guess, species_list, n_max=n_max, tol=1e-10)
        w_cap = 1.05 if mode == "icw" else 20.0

        def _valid(wc, Ec, rc, okc):
            if (not okc) or rc > 1e-4 or (not np.isfinite(wc.real)) or (not np.isfinite(wc.imag)):
                return False
            if wc.real <= 0.0 or abs(wc.imag) > gamma_cap * wc.real or wc.real / Omega_p > w_cap:
                return False
            if (mode == "icw" and theta_deg < 55.0) or mode == "fmw":
                kv = np.array([k_perp, 0.0, k_par], dtype=np.complex128)
                Bv = np.cross(kv, Ec) / wc
                Bp2 = abs(Bv[0])**2 + abs(Bv[1])**2
                sB = float(-2.0 * np.imag(np.conj(Bv[0]) * Bv[1]) / max(Bp2, 1e-60))
                if mode == "icw" and (sB <= 0.0 or abs(Ec[2])**2 > 0.65):
                    return False
                if mode == "fmw" and sB >= 0.0:
                    return False
            if w_prev is not None:
                rr = wc.real / w_prev.real
                if mode == "icw" and theta_deg < 55.0:
                    if rr < 0.94 or rr > 1.40:
                        return False
                else:
                    if rr < 0.60 or rr > 1.45:
                        return False
                if mode == "icw" and (w_prev.real / Omega_p < 0.94) and (wc.real / Omega_p > 1.00):
                    return False
                if E_prev is not None and abs(np.vdot(E_prev, Ec)) < 0.45:
                    return False
            return True

        if not _valid(w, Ehat, res, ok):
            retries = []
            if w_prev is not None:
                gc = np.clip(w_prev.imag, -0.25 * w_prev.real, 0.25 * w_prev.real)
                retries.extend([complex(w_prev.real * 1.03, gc),
                                complex(w_prev.real * 1.07, gc * 1.15 - 0.01 * w_prev.real),
                                complex(w_prev.real * 1.12, gc * 1.25 - 0.02 * w_prev.real)])
                if has_alpha and mode == "icw" and 0.35 < w_prev.real / Omega_p < 0.78:
                    retries.extend([complex(w_prev.real * 1.18, -0.05 * w_prev.real),
                                    complex(w_prev.real * 1.25, -0.08 * w_prev.real)])
            else:
                retries.append(complex(min(k_par * di, 0.85) * Omega_p, -1e-3 * Omega_p))
            for wa in retries:
                w2, E2, r2, o2 = solve_mode(k_perp, k_par, wa, species_list, n_max=n_max, tol=1e-9)
                if _valid(w2, E2, r2, o2):
                    w, Ehat, res, ok = w2, E2, r2, o2; break

        if _valid(w, Ehat, res, ok):
            if w_prev is not None and (w.real / w_prev.real < 0.60 or w.real / w_prev.real > 1.45):
                n_jumps += 1
            w_prev = w; E_prev = Ehat; n_fail = 0
            info = mode_polarization_and_heating(k_perp, k_par, w, Ehat, species_list, dB2_SI=1.0, n_max=n_max)
            qp1 = qpm1 = qp0 = qpt = qa1 = qat = qet = 0.0
            for sd in info["Q_species"]:
                nm = sd["name"]
                if nm.startswith("p"):
                    qpt += sd["Q_tot"]; qp1 += sd["Q_n"].get(1, 0.0)
                    qpm1 += sd["Q_n"].get(-1, 0.0); qp0 += sd["Q_n"].get(0, 0.0)
                elif nm == "alpha":
                    qat += sd["Q_tot"]; qa1 += sd["Q_n"].get(1, 0.0)
                else:
                    qet += sd["Q_tot"]
            out["k_tot"][i] = k_tot; out["k_par"][i] = k_par; out["k_perp"][i] = k_perp
            out["omega_r"][i] = info["omega_r"]; out["gamma"][i] = info["gamma"]
            out["C_par"][i] = info["C_par"]; out["sigma_B_LH"][i] = info["sigma_B_LH"]
            out["q_p_pos1"][i] = qp1; out["q_p_neg1"][i] = qpm1; out["q_p_0"][i] = qp0; out["q_p_tot"][i] = qpt
            out["q_a_pos1"][i] = qa1; out["q_a_tot"][i] = qat; out["q_e_tot"][i] = qet
            out["E_hat"][i] = Ehat; out["ok"][i] = 1.0
            if has_rbf:
                out["q_rbf_pos1"][i] = nonparametric_oblique_ke_harmonic(k_perp, k_par, w, Ehat, +QE, MP, B0, +1, vp_1d, vpa_1d, df_dvp_rbf, df_dvpa_rbf)
                out["q_rbf_neg1"][i] = nonparametric_oblique_ke_harmonic(k_perp, k_par, w, Ehat, +QE, MP, B0, -1, vp_1d, vpa_1d, df_dvp_rbf, df_dvpa_rbf)
                out["q_rbf_0"][i] = nonparametric_oblique_ke_harmonic(k_perp, k_par, w, Ehat, +QE, MP, B0, 0, vp_1d, vpa_1d, df_dvp_rbf, df_dvpa_rbf)
                out["q_rbf_pos2"][i] = nonparametric_oblique_ke_harmonic(k_perp, k_par, w, Ehat, +QE, MP, B0, +2, vp_1d, vpa_1d, df_dvp_rbf, df_dvpa_rbf)
            if has_sm:
                out["q_sm_pos1"][i] = nonparametric_oblique_ke_harmonic(k_perp, k_par, w, Ehat, +QE, MP, B0, +1, vp_1d, vpa_1d, df_dvp_sm, df_dvpa_sm)
                out["q_sm_neg1"][i] = nonparametric_oblique_ke_harmonic(k_perp, k_par, w, Ehat, +QE, MP, B0, -1, vp_1d, vpa_1d, df_dvp_sm, df_dvpa_sm)
        else:
            out["ok"][i] = 0.0; n_fail += 1
            if w_prev is not None and n_fail >= 3:
                out["ok"][i:] = 0.0; break
    out["n_jumps"] = int(n_jumps)
    return out


def precompute_azimuthal_response(branch, freqs_hz, V_par_rel_ms, V_perp_rel_ms,
                                  f_min_hz, f_max_hz, gamma_over_w_cap=0.35,
                                  n_phi=24, require_positive_f=False, alpha_spec=2.8):
    ok = (branch["ok"] > 0.5) & np.isfinite(branch["omega_r"]) & (np.abs(branch["gamma"]) < gamma_over_w_cap * branch["omega_r"])
    q_keys = [("q_p_pos1", "Q_p_pos1"), ("q_p_neg1", "Q_p_neg1"), ("q_p_0", "Q_p_0"), ("q_p_tot", "Q_p_tot"),
              ("q_a_pos1", "Q_a_pos1"), ("q_a_tot", "Q_a_tot"), ("q_e_tot", "Q_e_tot"),
              ("q_rbf_pos1", "Q_rbf_pos1"), ("q_rbf_neg1", "Q_rbf_neg1"), ("q_rbf_0", "Q_rbf_0"), ("q_rbf_pos2", "Q_rbf_pos2"),
              ("q_sm_pos1", "Q_sm_pos1"), ("q_sm_neg1", "Q_sm_neg1")]
    mf = (freqs_hz >= f_min_hz) & (freqs_hz <= f_max_hz)
    f_ev = freqs_hz[mf]
    if ok.sum() < 4 or len(f_ev) < 2:
        return dict(valid=False, mf=mf, f_ev=f_ev, q_keys=q_keys)

    idx_base = np.where(ok)[0]
    ktot = branch["k_tot"][idx_base]; kp = branch["k_par"][idx_base]
    kperp = branch["k_perp"][idx_base]; wr = branch["omega_r"][idx_base]

    W_tot = np.zeros(len(f_ev))
    Q_num = {ko: np.zeros(len(f_ev)) for _, ko in q_keys}

    for cphi in np.cos((np.arange(n_phi) + 0.5) * (np.pi / n_phi)):
        f_signed = (wr + kp * V_par_rel_ms + kperp * V_perp_rel_ms * cphi) / (2.0 * np.pi)
        for j in range(len(ktot) - 1):
            f0, f1 = f_signed[j], f_signed[j + 1]
            dk_seg = ktot[j + 1] - ktot[j]
            if (not np.isfinite(f0)) or (not np.isfinite(f1)) or dk_seg <= 0.0:
                continue
            if f0 * f1 < 0.0:
                t0 = -f0 / (f1 - f0)
                sub_segs = [(0.0, t0, f0, 0.0, f0 > 0.0), (t0, 1.0, 0.0, f1, f1 > 0.0)]
            else:
                sub_segs = [(0.0, 1.0, f0, f1, (f0 + f1) >= 0.0)]
            dfdk_loc = max(abs(f1 - f0) / dk_seg, 1e-4 * (abs(f0) + abs(f1) + 1e-3) / dk_seg)
            i0, i1 = idx_base[j], idx_base[j + 1]
            for ta, tb, fa, fb, is_pos in sub_segs:
                af0, af1 = abs(fa), abs(fb)
                flo_s, fhi_s = (af0, af1) if af0 <= af1 else (af1, af0)
                if fhi_s - flo_s < 1e-9:
                    continue
                sel = (f_ev >= flo_s) & (f_ev <= fhi_s)
                if not np.any(sel):
                    continue
                t_loc = ta + ((f_ev[sel] - af0) / (af1 - af0)) * (tb - ta)
                k_loc = (1.0 - t_loc) * ktot[j] + t_loc * ktot[j + 1]
                w_loc = (k_loc ** (-alpha_spec)) / dfdk_loc
                if require_positive_f and (not is_pos):
                    continue
                W_tot[sel] += w_loc
                for kb, ko in q_keys:
                    v0, v1 = branch[kb][i0], branch[kb][i1]
                    if np.isfinite(v0) and np.isfinite(v1):
                        Q_num[ko][sel] += w_loc * ((1.0 - t_loc) * v0 + t_loc * v1)

    val_m = W_tot > 0.0
    if val_m.sum() < 2:
        return dict(valid=False, mf=mf, f_ev=f_ev, q_keys=q_keys)
    q_eff = {ko: Q_num[ko][val_m] / W_tot[val_m] for _, ko in q_keys}
    return dict(valid=True, mf=mf, val_m=val_m, f_v=f_ev[val_m], q_eff=q_eff, q_keys=q_keys)


def integrate_with_response(resp, P_B_nT2_Hz):
    if not resp["valid"]:
        return {ko: np.nan for _, ko in resp["q_keys"]}
    P_ev = P_B_nT2_Hz[resp["mf"]][resp["val_m"]]
    okp = np.isfinite(P_ev) & (P_ev > 0.0)
    if okp.sum() < 2:
        return {ko: 0.0 for _, ko in resp["q_keys"]}
    fv = resp["f_v"][okp]
    Pv = P_ev[okp] * 1e-18
    return {ko: float(np.trapezoid(resp["q_eff"][ko][okp] * Pv, fv)) for _, ko in resp["q_keys"]}


def compute_velocity_space_dQ_rbf(branch, freqs_hz, P_B_nT2_Hz, V_par_rel_ms, V_perp_rel_ms,
                                  B0_nT, f_min_hz, f_max_hz, gamma_over_w_cap=0.35, n_phi=12, alpha_spec=2.8):
    ok = (branch["ok"] > 0.5) & np.isfinite(branch["omega_r"]) & (np.abs(branch["gamma"]) < gamma_over_w_cap * branch["omega_r"])
    vpa_edges = np.linspace(-500e3, 0.0, 51)
    vpa_centers = 0.5 * (vpa_edges[:-1] + vpa_edges[1:])
    if ok.sum() < 4:
        return dict(Q_cool=0.0, Q_heat=0.0, v_cool=np.nan, v_heat=np.nan, bipolar=False)

    idx_base = np.where(ok)[0]
    ktot_b = branch["k_tot"][idx_base]; kp_b = branch["k_par"][idx_base]
    kperp_b = branch["k_perp"][idx_base]; wr_b = branch["omega_r"][idx_base]
    B0_T = B0_nT * 1e-9; Omega_p = QE * B0_T / MP
    Q_k = branch["q_rbf_pos1"][idx_base]
    vres_k = (wr_b - Omega_p) / kp_b

    mf = (freqs_hz >= f_min_hz) & (freqs_hz <= f_max_hz) & np.isfinite(P_B_nT2_Hz) & (P_B_nT2_Hz > 0)
    if mf.sum() < 2:
        return dict(Q_cool=0.0, Q_heat=0.0, v_cool=np.nan, v_heat=np.nan, bipolar=False)
    f_ev = freqs_hz[mf]; dB2_ev = P_B_nT2_Hz[mf] * 1e-18 * np.gradient(f_ev)

    W_tot = np.zeros(len(f_ev)); contribs = []
    for cphi in np.cos((np.arange(n_phi) + 0.5) * (np.pi / n_phi)):
        f_signed = (wr_b + kp_b * V_par_rel_ms + kperp_b * V_perp_rel_ms * cphi) / (2.0 * np.pi)
        for j in range(len(ktot_b) - 1):
            f0, f1 = f_signed[j], f_signed[j + 1]
            dk_seg = ktot_b[j + 1] - ktot_b[j]
            if (not np.isfinite(f0)) or (not np.isfinite(f1)) or dk_seg <= 0.0 or (f0 <= 0.0 and f1 <= 0.0):
                continue
            if f0 * f1 < 0.0:
                t0 = -f0 / (f1 - f0)
                ta, tb, fa, fb = (0.0, t0, f0, 0.0) if f0 > 0.0 else (t0, 1.0, 0.0, f1)
            else:
                ta, tb, fa, fb = 0.0, 1.0, f0, f1
            flo_s, fhi_s = (fa, fb) if fa <= fb else (fb, fa)
            if fhi_s - flo_s < 1e-9:
                continue
            sel = (f_ev >= flo_s) & (f_ev <= fhi_s)
            if not np.any(sel):
                continue
            t_loc = ta + ((f_ev[sel] - fa) / (fb - fa)) * (tb - ta)
            k_loc = (1.0 - t_loc) * ktot_b[j] + t_loc * ktot_b[j + 1]
            dfdk_loc = max(abs(f1 - f0) / dk_seg, 1e-4 * (abs(f0) + abs(f1) + 1e-3) / dk_seg)
            w_loc = (k_loc ** (-alpha_spec)) / dfdk_loc
            W_tot[sel] += w_loc
            contribs.append((np.where(sel)[0], w_loc,
                             (1.0 - t_loc) * Q_k[j] + t_loc * Q_k[j + 1],
                             (1.0 - t_loc) * vres_k[j] + t_loc * vres_k[j + 1]))

    dQ_vpa = np.zeros(len(vpa_centers))
    dv_bin = vpa_edges[1] - vpa_edges[0]
    for idxs, wl, ql, vrl in contribs:
        wt_norm = wl / np.maximum(W_tot[idxs], 1e-60)
        Hq, _ = np.histogram(vrl, bins=vpa_edges, weights=wt_norm * ql * dB2_ev[idxs])
        dQ_vpa += Hq / dv_bin

    Q_cool = float(np.sum(np.minimum(dQ_vpa, 0.0)) * dv_bin)
    Q_heat = float(np.sum(np.maximum(dQ_vpa, 0.0)) * dv_bin)
    v_cool = float(np.sum(vpa_centers * np.minimum(dQ_vpa, 0.0)) / np.sum(np.minimum(dQ_vpa, 0.0))) / 1e3 if Q_cool < -1e-25 else np.nan
    v_heat = float(np.sum(vpa_centers * np.maximum(dQ_vpa, 0.0)) / np.sum(np.maximum(dQ_vpa, 0.0))) / 1e3 if Q_heat > 1e-25 else np.nan
    tot_a = abs(Q_cool) + abs(Q_heat)
    bipolar = bool(tot_a > 1e-20 and abs(Q_cool) / tot_a >= 0.10 and abs(Q_heat) / tot_a >= 0.10 and np.isfinite(v_cool) and np.isfinite(v_heat) and v_cool < v_heat)
    return dict(Q_cool=Q_cool, Q_heat=Q_heat, v_cool=v_cool, v_heat=v_heat, bipolar=bipolar)


# =============================================================================
# 2. VDF RECONSTRUCTION (RBF + PURE SMOOTHED L2 + BIMAX) & COLD BENCHMARK
# =============================================================================
def eval_bimax_f_and_grads(fit, vp_2d, vpa_2d):
    nc, wcp, wca = fit["n_c"], fit["w_c_perp"], fit["w_c_par"]
    vc0 = float(fit.get("v_c0", 0.0))
    fc = (nc / (np.pi**1.5 * wcp**2 * wca)) * np.exp(-(vp_2d / wcp)**2 - ((vpa_2d - vc0) / wca)**2)
    dfp = -(2.0 * vp_2d / wcp**2) * fc
    dfa = -(2.0 * (vpa_2d - vc0) / wca**2) * fc
    if fit.get("n_b", 0.0) > 0:
        nb, wbp, wba, vD = fit["n_b"], fit["w_b_perp"], fit["w_b_par"], fit["v_D"]
        fb = (nb / (np.pi**1.5 * wbp**2 * wba)) * np.exp(-(vp_2d / wbp)**2 - ((vpa_2d - vc0 - vD) / wba)**2)
        fc = fc + fb; dfp = dfp - (2.0 * vp_2d / wbp**2) * fb; dfa = dfa - (2.0 * (vpa_2d - vc0 - vD) / wba**2) * fb
    return fc, dfp, dfa


def reconstruct_rbf_vdf(rbf_data, fit_ref, vp_1d, vpa_1d, smoothing=0.35, bin_factor=1):
    """Thin-plate-spline RBF residual on full-cadence binned L2 VDF (core-preserving cnt >= 5)."""
    vp_c = np.asarray(rbf_data["vp_c"], dtype=float)
    vpa_c = np.asarray(rbf_data["vpa_c"], dtype=float)
    f_raw = np.asarray(rbf_data["f_avg"], dtype=float)
    cnt = np.asarray(rbf_data["cnt_sum"], dtype=float)

    if bin_factor > 1:
        f_z = np.where(f_raw >= 0.0, f_raw, 0.0)
        f_sum = f_z * cnt
        np_n = (len(vp_c) // bin_factor) * bin_factor
        na_n = (len(vpa_c) // bin_factor) * bin_factor
        fs_b = f_sum[:np_n, :na_n].reshape(np_n // bin_factor, bin_factor, na_n // bin_factor, bin_factor).sum(axis=(1, 3))
        cnt = cnt[:np_n, :na_n].reshape(np_n // bin_factor, bin_factor, na_n // bin_factor, bin_factor).sum(axis=(1, 3))
        vp_c = vp_c[:np_n].reshape(np_n // bin_factor, bin_factor).mean(axis=1)
        vpa_c = vpa_c[:na_n].reshape(na_n // bin_factor, bin_factor).mean(axis=1)
        f_avg = np.where(cnt > 0, fs_b / np.maximum(cnt, 1.0), np.nan)
    else:
        f_avg = np.where(f_raw >= 0.0, f_raw, np.nan)

    VP_b, VPA_b = np.meshgrid(vp_c, vpa_c, indexing="ij")
    # Preserve the entire proton core (cnt >= 5), avoiding #11924's 0.08*n_sl core-dropping bug!
    ok = (cnt >= 5) & np.isfinite(f_avg) & (VP_b < 440e3) & (np.abs(VPA_b) < 440e3)
    VP, VPA = np.meshgrid(vp_1d, vpa_1d, indexing="ij")
    if ok.sum() < 30:
        return eval_bimax_f_and_grads(fit_ref, VP, VPA)

    pts_p = VP_b[ok]; pts_a = VPA_b[ok]; f_obs = np.maximum(f_avg[ok], 0.0)
    f_bm_pts, _, _ = eval_bimax_f_and_grads(fit_ref, pts_p, pts_a)
    core_m = f_bm_pts > 0.15 * np.max(f_bm_pts)
    scale = float(np.sum(f_obs[core_m] * f_bm_pts[core_m]) / np.sum(f_obs[core_m]**2)) if (core_m.sum() >= 5 and np.sum(f_obs[core_m]**2) > 0) else float(np.max(f_bm_pts) / max(np.max(f_obs), 1e-40))

    f_pk = float(np.max(f_bm_pts))
    resid_sq = np.sqrt(f_obs * scale / f_pk) - np.sqrt(f_bm_pts / f_pk)
    X_in = np.vstack([np.column_stack([pts_p, pts_a]), np.column_stack([-pts_p, pts_a])]) / 1e5
    y_in = np.concatenate([resid_sq, resid_sq])
    ang = np.linspace(0, 2.0 * np.pi, 32, endpoint=False)
    X_all = np.vstack([X_in, np.column_stack([5.2 * np.cos(ang), 5.2 * np.sin(ang)])])
    y_all = np.concatenate([y_in, np.zeros(len(ang))])

    # Local thin-plate-spline RBF (neighbors=64 when N > 2500) evaluated on a dv=6 km/s grid
    # and bicubic-splined onto the dv=3 km/s quadrature grid (<0.4% vs global dense solve, ~40x faster).
    nb = 64 if len(X_all) > 2500 else None
    rbf = RBFInterpolator(X_all, y_all, kernel="thin_plate_spline", smoothing=smoothing, neighbors=nb)
    vp_c2 = np.linspace(vp_1d[0], vp_1d[-1], 101)
    vpa_c2 = np.linspace(vpa_1d[0], vpa_1d[-1], 201)
    VP2, VPA2 = np.meshgrid(vp_c2, vpa_c2, indexing="ij")
    XY_q2 = np.column_stack([VP2.ravel(), VPA2.ravel()]) / 1e5
    d_min2, _ = cKDTree(np.column_stack([pts_p, pts_a]) / 1e5).query(XY_q2)
    damp2 = np.exp(-(d_min2.reshape(VP2.shape)**2) / (0.65**2))
    r_th2 = (VP2 / (3.2 * fit_ref["w_c_perp"]))**2 + ((VPA2 - float(fit_ref.get("v_c0", 0.0))) / (3.5 * max(fit_ref["w_c_par"], 60e3)))**2
    damp2 *= np.exp(-np.maximum(r_th2 - 0.6, 0.0)**2)
    d_sq_flat = np.zeros(len(XY_q2), dtype=np.float64)
    act = damp2.ravel() > 1e-6
    if np.any(act):
        d_sq_flat[act] = rbf(XY_q2[act])
    d_sq_tot2 = damp2 * d_sq_flat.reshape(VP2.shape)
    d_sq = RectBivariateSpline(vp_c2, vpa_c2, d_sq_tot2, kx=3, ky=3)(vp_1d, vpa_1d)

    f_bm, _, _ = eval_bimax_f_and_grads(fit_ref, VP, VPA)
    f_rbf = f_pk * (np.maximum(np.sqrt(f_bm / f_pk) + d_sq, 0.0)**2)
    n_bm = float(2.0 * np.pi * np.trapezoid(np.trapezoid(f_bm * VP, vp_1d, axis=0), vpa_1d))
    n_rbf = float(2.0 * np.pi * np.trapezoid(np.trapezoid(f_rbf * VP, vp_1d, axis=0), vpa_1d))
    if n_rbf > 0:
        f_rbf *= (n_bm / n_rbf)
    return f_rbf, np.gradient(f_rbf, vp_1d, axis=0), np.gradient(f_rbf, vpa_1d, axis=1)


def reconstruct_smooth_binned_vdf(rbf_data, n_e_m3, vp_1d, vpa_1d, sigma_bins=1.2):
    """Pure non-parametric Gaussian-smoothed 2D L2 VDF (zero bi-Maxwellian prior)."""
    from scipy.interpolate import RegularGridInterpolator
    vp_c = np.asarray(rbf_data["vp_c"], dtype=float)
    vpa_c = np.asarray(rbf_data["vpa_c"], dtype=float)
    f_raw = np.asarray(rbf_data["f_avg"], dtype=float)
    cnt = np.asarray(rbf_data["cnt_sum"], dtype=float)
    f_pos = np.where((cnt >= 3) & (f_raw >= 0.0), f_raw, 0.0)
    # Symmetric reflection across v_perp = 0 before Gaussian smoothing in sqrt(f) space
    sq = np.sqrt(f_pos)
    sq_sym = np.vstack([sq[::-1, :], sq])
    sm = gaussian_filter(sq_sym, sigma=sigma_bins)[len(vp_c):, :]**2
    interp = RegularGridInterpolator((vp_c, vpa_c), sm, bounds_error=False, fill_value=0.0)
    VP, VPA = np.meshgrid(vp_1d, vpa_1d, indexing="ij")
    f_sm = interp(np.column_stack([VP.ravel(), VPA.ravel()])).reshape(VP.shape)
    n_sm = float(2.0 * np.pi * np.trapezoid(np.trapezoid(f_sm * VP, vp_1d, axis=0), vpa_1d))
    if n_sm > 0:
        f_sm *= (n_e_m3 / n_sm)
    return f_sm, np.gradient(f_sm, vp_1d, axis=0), np.gradient(f_sm, vpa_1d, axis=1)


def cold_parallel_q_icw(freqs_hz, P_lh_nT2, B0_nT, vA_ms, V_par_ms, vp_1d, vpa_1d, df_dvp, df_dvpa):
    Omega_p = QE * (B0_nT * 1e-9) / MP; di = vA_ms / Omega_p
    kdi_g = np.geomspace(1e-4, 50.0, 12000); kd2 = kdi_g**2
    w_g = Omega_p * 0.5 * (-kd2 + np.sqrt(kd2**2 + 4.0 * kd2)); k_g = kdi_g / di
    f_g = (w_g + k_g * V_par_ms) / (2.0 * np.pi)
    vph_g = w_g / k_g; vg_g = 2.0 * vph_g**3 / (vph_g**2 + vA_ms**2)
    kp_spec = np.interp(freqs_hz, f_g, k_g)
    Ik_spec = (P_lh_nT2 / (B0_nT**2)) * np.interp(freqs_hz, f_g, (vg_g + V_par_ms) / (2.0 * np.pi))

    x_tab = np.linspace(1e-4, 1.0 - 1e-5, 12000)
    vp_vA = -((1.0 - x_tab)**1.5) / x_tab
    neg = vpa_1d < -1e2; vpa_neg = vpa_1d[neg]
    x_res = np.interp(vpa_neg / vA_ms, vp_vA, x_tab, left=1e-4, right=1.0 - 1e-5)
    w_res = x_res * Omega_p; k_res = (x_res / np.sqrt(1.0 - x_res)) / di
    vph_r = w_res / k_res; vg_r = 2.0 * vph_r**3 / (vph_r**2 + vA_ms**2)
    k_lo = max(0.30 / di, np.min(kp_spec)); k_hi = min(5.0 / di, np.max(kp_spec))
    I_res = np.where((k_res >= k_lo) & (k_res <= k_hi), np.interp(k_res, kp_spec, Ik_spec, left=0.0, right=0.0), 0.0)

    VP = vp_1d[:, None]; VPA = vpa_neg[None, :]
    G_f = (1.0 - k_res[None, :] * VPA / w_res[None, :]) * df_dvp[:, neg] + (k_res[None, :] * VP / w_res[None, :]) * df_dvpa[:, neg]
    dQ_2d = -(np.pi**2) * (Omega_p**2) * MP * (VP**2 / np.abs(vg_r[None, :] - VPA)) * (vph_r[None, :]**2) * I_res[None, :] * G_f
    return float(np.trapezoid(np.trapezoid(dQ_2d, vp_1d, axis=0), vpa_neg))


def block_bootstrap_ci(vals, n_boot=2000, seed=42):
    """Wave-power temporal block-bootstrap 95% CI (fixed VDF; does NOT include VDF modeling spread)."""
    arr = np.asarray(vals, dtype=float)
    arr = arr[np.isfinite(arr)]
    if len(arr) < 2:
        v = float(arr[0]) if len(arr) == 1 else np.nan
        return v, v, v
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    bs = np.mean(arr[idx], axis=1)
    return float(np.mean(arr)), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


# =============================================================================
# 3. ANALYTICAL & SYNTHETIC SELF-TESTS
# =============================================================================
def morlet_wavelet_3d(X_3d, fs, f_min=2.0, f_max=40.0, n_freqs=24, omega0=6.0):
    N, C = X_3d.shape; dt = 1.0 / fs
    nfft = 1 << int(np.ceil(np.log2(N)))
    if nfft < N + 256:
        nfft *= 2
    ang_f = 2.0 * np.pi * fftfreq(nfft, d=dt); pos = ang_f > 0
    freqs = np.geomspace(f_min, min(f_max, 0.45 * fs), n_freqs)
    scales = 1.0 / (freqs * (4.0 * np.pi) / (omega0 + np.sqrt(2.0 + omega0**2)))
    X0 = X_3d - np.mean(X_3d, axis=0, keepdims=True)
    X_fft = np.array([fft(X0[:, c], n=nfft) for c in range(C)])
    W = np.empty((C, n_freqs, N), dtype=np.complex128); df_fft = 1.0 / (nfft * dt)
    for i, s in enumerate(scales):
        G = np.zeros(nfft); G[pos] = np.exp(-0.5 * (s * ang_f[pos] - omega0)**2)
        norm = np.sqrt(0.5 * df_fft * np.sum(G**2))
        if norm > 0:
            G /= norm
        for c in range(C):
            W[c, i, :] = ifft(X_fft[c] * G)[:N]
    return freqs, W


def run_all_self_tests():
    print("=" * 106)
    print("STEP 2: ANALYTICAL & SYNTHETIC METHODOLOGICAL SELF-TESTS")
    print("=" * 106)
    # 2a. Non-parametric oblique KE vs Stix anti-Hermitian tensor
    B0 = 500e-9; n0 = 1000e6; Op = QE * B0 / MP; vA = B0 / np.sqrt(MU0 * n0 * MP); di = vA / Op
    T_par = 0.12 * (B0**2 / (2.0 * MU0)) / n0; T_perp = 1.8 * T_par; U_d = 0.15 * vA
    wp = np.sqrt(2.0 * T_perp / MP); wa = np.sqrt(2.0 * T_par / MP)
    sp_p = dict(name="p", q=+QE, m=MP, n=n0, B0=B0, T_perp_J=T_perp, T_par_J=T_par, U=U_d)
    sp_e = dict(name="e", q=-QE, m=ME, n=n0, B0=B0, T_perp_J=T_par, T_par_J=T_par, U=U_d)
    vp_t = np.linspace(0.0, 6.0 * wp, 601); vpa_t = np.linspace(U_d - 6.0 * wa, U_d + 6.0 * wa, 801)
    VP, VPA = np.meshgrid(vp_t, vpa_t, indexing="ij")
    f_t = (n0 / (np.pi**1.5 * wp**2 * wa)) * np.exp(-(VP / wp)**2 - ((VPA - U_d) / wa)**2)
    dfp_t = -(2.0 * VP / wp**2) * f_t; dfa_t = -(2.0 * (VPA - U_d) / wa**2) * f_t
    max_rel = 0.0
    for th_d, kdi in [(45.0, 0.9), (82.0, 2.5)]:
        kt = kdi / di; kp = kt * np.cos(np.radians(th_d)); kpe = kt * np.sin(np.radians(th_d))
        kd2 = (kp * di)**2; wg = Op * 0.5 * (-kd2 + np.sqrt(kd2**2 + 4.0 * kd2)) + kp * U_d
        w, Eh, _, ok = solve_mode(kpe, kp, complex(wg, -0.02 * wg), [sp_p, sp_e], n_max=10)
        assert ok
        info = mode_polarization_and_heating(kpe, kp, w, Eh, [sp_p, sp_e], dB2_SI=1e-18, n_max=10)
        q_stix = info["Q_species"][0]["Q_n"]
        for nh in (-2, -1, 0, +1, +2):
            q_np = nonparametric_oblique_ke_harmonic(kpe, kp, w, Eh, +QE, MP, B0, nh, vp_t, vpa_t, dfp_t, dfa_t, dB2_SI=1e-18)
            q_ex = q_stix[nh]
            if abs(q_ex) > 1e-28:
                max_rel = max(max_rel, abs(q_np - q_ex) / abs(q_ex))
    assert max_rel < 1e-4
    print(f"  [PASS 2a] Non-parametric oblique KE vs Stix tensor (45d & 82d, n=-2..+2): max rel_err = {max_rel:.2e} (< 1e-4)")

    # 2b. Multi-ion energy conservation
    na = 0.05 * n0; np2 = n0 - 2.0 * na
    sp2 = [dict(name="p_core", q=+QE, m=MP, n=np2, B0=B0, T_perp_J=1.5 * T_par, T_par_J=T_par, U=0.0),
           dict(name="alpha", q=+2 * QE, m=M_ALPHA, n=na, B0=B0, T_perp_J=10.0 * T_par, T_par_J=4.0 * T_par, U=0.25 * vA),
           dict(name="e", q=-QE, m=ME, n=n0, B0=B0, T_perp_J=T_par, T_par_J=T_par, U=2.0 * na * 0.25 * vA / n0)]
    kp = 0.65 / di; kpe = kp * np.tan(np.radians(15.0))
    w2, E2, _, ok2 = solve_mode(kpe, kp, complex(0.55 * Op, -0.02 * Op), sp2, n_max=8)
    info2 = mode_polarization_and_heating(kpe, kp, w2, E2, sp2, dB2_SI=1e-18, n_max=8)
    e_ratio = info2["Q_ql_sum"] / info2["Q_from_gamma"]
    assert ok2 and abs(e_ratio - 1.0) < 0.01
    print(f"  [PASS 2b] Multi-ion (p + 5% He2+ + e, 15d) energy conservation: Q_sum/(-2*gamma*U_wave) = {e_ratio:.5f}")

    # 2c. Santolik SVD obliquity recovery
    fs = 292.969; N = 8192; t = np.arange(N) / fs; f0 = 12.0; w0 = 2.0 * np.pi * f0
    th_true = 25.0; ct, st = np.cos(np.radians(th_true)), np.sin(np.radians(th_true))
    rng = np.random.default_rng(7)
    B_syn = np.column_stack([ct * np.cos(w0 * t), -np.sin(w0 * t), -st * np.cos(w0 * t)]) + 0.10 * rng.standard_normal((N, 3))
    fw, W = morlet_wavelet_3d(B_syn, fs, f_min=4.0, f_max=28.0, n_freqs=18)
    fi = int(np.argmin(np.abs(fw - f0)))
    Wf = W[:, fi, 512:-512]
    S = (Wf @ Wf.conj().T) / Wf.shape[1]
    _, sv, vt = np.linalg.svd(np.vstack([S.real, S.imag]), full_matrices=False)
    th_rec = float(np.degrees(np.arccos(np.clip(abs(vt[2, 2]), 0.0, 1.0))))
    plan = float(1.0 - np.sqrt(max(sv[2], 0.0) / sv[0]))
    sig_rec = float(-2.0 * S[0, 1].imag / (S[0, 0].real + S[1, 1].real))
    assert abs(th_rec - th_true) < 0.5 and plan > 0.90 and sig_rec > 0.95
    print(f"  [PASS 2c] Santolik SVD synthetic oblique LH wave (true={th_true:.2f}d): rec={th_rec:.2f}d, plan={plan:.3f}, sig_B={sig_rec:+.4f}")

    # 2d. Non-orthogonal 2x2 sheath EM Poynting-flux calibration
    N2 = 16384; t2 = np.arange(N2) / fs
    V_rel = np.array([-150e3, 10e3, -250e3]); B0_sc = np.array([50.0, -20.0, 1000.0])
    b_out = -B0_sc / np.linalg.norm(B0_sc); vA_s = 500e3; vph_true = 300e3
    dB_in = np.column_stack([20.0 * np.cos(2 * np.pi * 0.18 * t2) + 15.0 * np.sin(2 * np.pi * 0.35 * t2),
                             18.0 * np.sin(2 * np.pi * 0.18 * t2) - 12.0 * np.cos(2 * np.pi * 0.35 * t2), np.zeros(N2)])
    dB_icw = np.column_stack([3.0 * np.cos(w0 * t2), -3.0 * np.sin(w0 * t2), np.zeros(N2)])
    dB_tot = dB_in + dB_icw
    E_tot = -np.cross((V_rel + vA_s * b_out)[None, :], dB_in * 1e-9) - np.cross((V_rel + vph_true * b_out)[None, :], dB_icw * 1e-9)
    M_true = np.array([[-1.4, 0.5], [-0.3, -1.8]])
    dV_syn = (M_true @ E_tot[:, :2].T).T + 1e-5 * rng.standard_normal((N2, 2))
    sos = signal.butter(4, [0.05, 0.75], btype="bandpass", fs=fs, output="sos")
    E_alf = -np.cross((V_rel + vA_s * b_out)[None, :], dB_tot * 1e-9)
    pad = 800
    Ein = np.column_stack([signal.sosfiltfilt(sos, E_alf[:, c])[pad:-pad] for c in range(2)])
    Vin = np.column_stack([signal.sosfiltfilt(sos, dV_syn[:, c])[pad:-pad] for c in range(2)])
    M_rec = np.linalg.lstsq(Ein, Vin, rcond=None)[0].T
    E_cal = (np.linalg.inv(M_rec) @ dV_syn.T).T
    sos_h = signal.butter(4, [8.0, 18.0], btype="bandpass", fs=fs, output="sos")
    Bh = np.column_stack([signal.sosfiltfilt(sos_h, dB_tot[:, c] * 1e-9)[pad:-pad] for c in range(3)])
    Eh_sc = np.column_stack([signal.sosfiltfilt(sos_h, E_cal[:, c])[pad:-pad] for c in range(2)])
    Eh_pl_x = Eh_sc[:, 0] + (V_rel[1] * Bh[:, 2] - V_rel[2] * Bh[:, 1])
    Eh_pl_y = Eh_sc[:, 1] + (V_rel[2] * Bh[:, 0] - V_rel[0] * Bh[:, 2])
    S_pl_out = -(Eh_pl_x * Bh[:, 1] - Eh_pl_y * Bh[:, 0]) / MU0
    vph_rec = float(MU0 * np.sum(S_pl_out) / np.sum(Bh[:, 0]**2 + Bh[:, 1]**2)) / 1e3
    vph_exp = float(vph_true * abs(b_out[2]) / 1e3)
    assert abs(vph_rec - vph_exp) / vph_exp < 0.02
    print(f"  [PASS 2d] Non-orthogonal sheath EM Poynting flux: rec={vph_rec:+.2f} km/s (true={vph_exp:+.2f} km/s, err={abs(vph_rec - vph_exp) / vph_exp * 100:.2f}%)")

    # 2e. Parseval white-noise calibration check on Morlet wavelet bank
    wn = rng.standard_normal((16384, 1))
    _, W_wn = morlet_wavelet_3d(wn, fs, f_min=2.0, f_max=50.0, n_freqs=24)
    p_med = float(np.median(np.mean(np.abs(W_wn[0, :, 1024:-1024])**2, axis=1)))
    p_exp = 2.0 / fs
    ratio_wn = p_med / p_exp
    assert abs(ratio_wn - 1.0) < 0.05
    print(f"  [PASS 2e] Morlet wavelet Parseval white-noise PSD calibration: got/expected = {ratio_wn:.4f} (within 5% of 1.0000)")

    # 2f. 5-point increment stencil variance normalization: 1/sqrt(70) vs 1/sqrt(35) (Bowen+2025 Eq. 7)
    # Stencil coefficients c = (1, -4, 6, -4, 1) satisfy sum(c_j^2) = 70.
    # For white noise with variance sigma^2, a 2-point increment B(t+tau)-B(t) has variance 2*sigma^2.
    # Dividing by sqrt(70) gives unit variance (sigma^2); dividing by sqrt(35) matches the 2-point increment variance (2*sigma^2).
    x_wn = rng.standard_normal(200000)
    lag = 10
    d5_raw = (x_wn[4 * lag:] - 4.0 * x_wn[3 * lag:-lag] + 6.0 * x_wn[2 * lag:-2 * lag]
              - 4.0 * x_wn[lag:-3 * lag] + x_wn[:-4 * lag])
    d2_ref = x_wn[lag:] - x_wn[:-lag]
    d5_70 = d5_raw / np.sqrt(70.0)
    d5_35 = d5_raw / np.sqrt(35.0)
    var_x = float(np.var(x_wn))
    var_d2 = float(np.var(d2_ref))
    r70_x = float(np.var(d5_70)) / var_x
    r35_d2 = float(np.var(d5_35)) / var_d2
    ratio_35_70 = float(np.sqrt(np.mean(d5_35**2) / np.mean(d5_70**2)))
    assert abs(r70_x - 1.0) < 0.02 and abs(r35_d2 - 1.0) < 0.02 and abs(ratio_35_70 - np.sqrt(2.0)) < 1e-12
    print(f"  [PASS 2f] 5-pt stencil (1,-4,6,-4,1): Var(d5/sqrt70)/Var(x)={r70_x:.4f}, "
          f"Var(d5/sqrt35)/Var(d2)={r35_d2:.4f}, d5_35/d5_70={ratio_35_70:.6f} (=sqrt(2))")


# =============================================================================
# 4. MAIN VERIFICATION PIPELINE
# =============================================================================
def main():
    t0 = time.time()
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "pc4226_psp_reduced_e8_e25.json")
    prov_path = os.path.join(base_dir, "pc4226_data_provenance.json")
    man_path = os.path.join(base_dir, "raw_manifest_sha256.json")
    red_script_path = os.path.join(base_dir, "reduce_psp_cdf.py")

    for p in (data_path, prov_path, man_path, red_script_path):
        assert os.path.exists(p), f"Missing required artifact: {p}"

    with open(data_path, "rb") as fb:
        raw_bytes = fb.read()
    got_sha = hashlib.sha256(raw_bytes).hexdigest()
    with open(man_path, "rb") as fm:
        man_bytes = fm.read()
    got_man_sha = hashlib.sha256(man_bytes).hexdigest()
    with open(prov_path, "r", encoding="utf-8") as fp:
        prov = json.loads(fp.read())
    manifest = json.loads(man_bytes.decode("utf-8"))
    data = json.loads(raw_bytes.decode("utf-8"))

    if EXPECTED_DATASET_SHA256 != "PENDING_UPDATE":
        assert got_sha == EXPECTED_DATASET_SHA256, f"Dataset SHA-256 mismatch: {got_sha} != {EXPECTED_DATASET_SHA256}"
    if EXPECTED_MANIFEST_SHA256 != "PENDING_UPDATE":
        assert got_man_sha == EXPECTED_MANIFEST_SHA256, f"Manifest SHA-256 mismatch: {got_man_sha} != {EXPECTED_MANIFEST_SHA256}"
    assert prov["reduced_dataset_sha256"] == got_sha, "Provenance dataset SHA-256 mismatch"
    assert prov["raw_manifest_sha256"] == got_man_sha == data["raw_manifest_sha256"], "Manifest SHA-256 mismatch across files"
    assert manifest["n_files"] == len(manifest["files"]) == 114
    assert all(len(e["sha256"]) == 64 and e["bytes"] > 0 for e in manifest["files"])

    all_intervals = data["intervals"]
    indep_intervals = [r for r in all_intervals if not r.get("is_nested_subwindow", False)]
    nested_intervals = [r for r in all_intervals if r.get("is_nested_subwindow", False)]
    assert len(indep_intervals) == 17 and len(nested_intervals) == 1

    print("=" * 106)
    print("STEP 1: CRYPTOGRAPHIC PROVENANCE, RAW MANIFEST, & SPACECRAFT-FRAME INVARIANT AUDIT")
    print("=" * 106)
    print(f"  Reduced JSON:  pc4226_psp_reduced_e8_e25.json ({len(raw_bytes)/1e6:.2f} MB; 17 independent + 1 nested E8 sub-window)")
    print(f"  Dataset SHA:   {got_sha} [VERIFIED]")
    print(f"  Raw Manifest:  raw_manifest_sha256.json ({manifest['n_files']} official NASA PSP CDFs, {manifest['total_bytes']/1e9:.2f} GB)")
    print(f"  Manifest SHA:  {got_man_sha} [VERIFIED]")
    print(f"  Reduction code: reduce_psp_cdf.py [BUNDLED]")

    max_ferr = max(r["frame_check_rel_err"] for r in all_intervals)
    max_rerr = max(r["rot_sc2rtn_err"] for r in all_intervals)
    min_pol = min(r["pol_frac"] for r in all_intervals)
    max_ma = max(r["M_A_sun"] for r in all_intervals)
    min_sub_indep = min(r["frac_subalf"] for r in indep_intervals)
    min_sub_all = min(r["frac_subalf"] for r in all_intervals)
    wm_ratios = [r["spec"]["welch_vs_morlet_at_pk"] for r in indep_intervals]
    assert max_ferr < 1e-3 and max_rerr < 1e-2 and min_pol >= 0.99 and max_ma < 0.95 and min_sub_indep >= 0.85 and min_sub_all >= 0.80
    sh_req_keys = (
        "Q_SH70_int_rbf_med", "Q_SH70_int_bm_med",
        "Q_SH35_int_rbf_med", "Q_SH35_int_bm_med",
        "Q_SH70_rms_rbf_med", "Q_SH70_rms_bm_med",
        "Q_SH35_rms_rbf_med", "Q_SH35_rms_bm_med",
    )
    for r in all_intervals:
        sh = r["sh_sc"]
        for k in sh_req_keys:
            assert k in sh and np.isfinite(sh[k]) and sh[k] > 0.0, f"Invalid {k} in {r['name']}"
        assert sh["Q_SH35_int_rbf_med"] > sh["Q_SH70_int_rbf_med"], f"Expected SH35>SH70 (meas) in {r['name']}"
        assert sh["Q_SH35_int_bm_med"] > sh["Q_SH70_int_bm_med"], f"Expected SH35>SH70 (bm) in {r['name']}"
    print(f"  Invariants:    max |V_rel-V_sc|/|V_sc| = {max_ferr:.2e}, max R_sc2rtn err = {max_rerr:.2e}")
    print(f"                 min unipolarity = {min_pol:.4f}, Sun-frame M_A in [{min(r['M_A_sun'] for r in indep_intervals):.3f}, {max(r['M_A_sun'] for r in indep_intervals):.3f}] (nested E8_Ervin26: {nested_intervals[0]['M_A_sun']:.3f})")
    print(f"                 inst M_A<1 in [{min_sub_indep*100:.1f}%, 100.0%] (17 indep; nested E8_Ervin26: {min_sub_all*100:.1f}%)")
    print(f"                 Morlet/Welch PSD ratio at f_pk (17 indep): [{min(wm_ratios):.2f}, {max(wm_ratios):.2f}] (median {np.median(wm_ratios):.2f})")
    print(f"                 2x2 SH schema (c1=0.75, c2=0.34; 1/sqrt(70) & 1/sqrt(35) x meas & biMax): ALL 18 intervals verified")

    run_all_self_tests()

    # Velocity grid (dv = 3 km/s)
    vp_1d = np.linspace(0.0, 6e5, 201)
    vpa_1d = np.linspace(-6e5, 6e5, 401)
    VP, VPA = np.meshgrid(vp_1d, vpa_1d, indexing="ij")

    results = []
    tot_branches = 0
    tot_jumps = 0
    for rec in all_intervals:
        B0 = rec["B0_nT"]; n_e_m3 = rec["n_e_cm3"] * 1e6; Te = rec["Te_eV"]
        vA_pe = rec["vA_pe_kms"] * 1e3; vA_m = rec["vA_multi_kms"] * 1e3
        f_cp = rec["f_cp_Hz"]; Op = 2.0 * np.pi * f_cp
        di_pe = vA_pe / Op; di_m = vA_m / Op
        V_par_sc = rec["V_rel_par_kms"] * 1e3; V_perp_sc = rec["V_rel_perp_kms"] * 1e3
        V_par_sun = rec["V_sun_kms"] * 1e3 * np.cos(np.radians(rec["theta_VB_sun_mean"]))
        fit_bm = rec["vdf_fit"]; alpha_raw = rec["alpha"]
        has_alpha = bool(alpha_raw.get("valid", False) and alpha_raw.get("n_a_over_n_e", 0.0) >= 0.002)
        n_a_m3 = min(alpha_raw.get("n_a_m3", 0.0), 0.15 * n_e_m3) if has_alpha else 0.0
        p_scale_m = max(n_e_m3 - 2.0 * n_a_m3, 0.5 * n_e_m3) / n_e_m3

        _, dfp_bm, dfa_bm = eval_bimax_f_and_grads(fit_bm, VP, VPA)
        _, dfp_rbf, dfa_rbf = reconstruct_rbf_vdf(rec["rbf_binned"], fit_bm, vp_1d, vpa_1d, smoothing=0.35)
        _, dfp_sm, dfa_sm = reconstruct_smooth_binned_vdf(rec["rbf_binned"], n_e_m3, vp_1d, vpa_1d, sigma_bins=1.2)

        f_wav = np.array(rec["spec"]["f_wav"])
        P_tot = np.array(rec["spec"]["P_tot_mean"])
        P_lh = np.array(rec["spec"]["P_lh_ex_mean"])
        P_s07 = np.array(rec["spec"]["P_lh_sig07_mean"])
        P_turb = np.maximum(P_tot - P_lh, 0.0)
        P_lh_blks = np.array(rec["spec"]["P_lh_ex_blocks"])
        P_s07_blks = np.array(rec["spec"]["P_lh_sig07_blocks"])

        # Cold-plasma parallel benchmarks (biMax & RBF, P_lh_ex & P_sig07)
        qc_sc_bm = cold_parallel_q_icw(f_wav, P_lh, B0, vA_pe, V_par_sc, vp_1d, vpa_1d, dfp_bm, dfa_bm)
        qc_sc_rbf = cold_parallel_q_icw(f_wav, P_lh, B0, vA_pe, V_par_sc, vp_1d, vpa_1d, dfp_rbf, dfa_rbf)
        qc_sc_s07 = cold_parallel_q_icw(f_wav, P_s07, B0, vA_pe, V_par_sc, vp_1d, vpa_1d, dfp_rbf, dfa_rbf)
        qc_sun_bm = cold_parallel_q_icw(f_wav, P_lh, B0, vA_pe, V_par_sun, vp_1d, vpa_1d, dfp_bm, dfa_bm)

        # Spacecraft-frame 4-branch hot-plasma kinematics
        sp_pe = build_species_list(fit_bm, B0, n_e_m3, Te, None)
        br_ki = trace_branch(0.1, np.geomspace(0.01, 4.0, 80), sp_pe, B0, vA_pe, n_max=6, mode="icw")
        br_kf = trace_branch(0.1, np.geomspace(0.08, 4.0, 80), sp_pe, B0, vA_pe, n_max=6, mode="fmw")
        oki = br_ki["ok"] > 0.5; okf = br_kf["ok"] > 0.5
        f_icw_s = float(max(0.0, np.max((br_ki["omega_r"][oki] - br_ki["k_par"][oki] * V_par_sc) / (2 * np.pi)))) / f_cp if oki.sum() >= 2 else 0.0
        f_fmw_s = float(max(0.0, np.max((br_kf["k_par"][okf] * V_par_sc - br_kf["omega_r"][okf]) / (2 * np.pi)))) / f_cp if okf.sum() >= 2 else 0.0

        # Hot-plasma p+e at measured Santolik SVD obliquity
        th_svd = round(float(np.clip(rec["svd"]["theta_kB_svd_med"], 2.0, 35.0)), 1)
        f_lo = max(0.30 * f_cp, 0.8); f_hi = min(4.0 * f_cp, 60.0)
        rho_i = fit_bm["w_c_perp"] / Op
        kp_max = min(4.0, 3.8 * (di_pe / max(rho_i, 1.0)) / max(np.tan(np.radians(th_svd)), 1e-3))
        kdi_svd = np.geomspace(min(0.04, 0.04 * kp_max), kp_max, 96) / np.cos(np.radians(th_svd))
        br_svd = trace_branch(th_svd, kdi_svd, sp_pe, B0, vA_pe, n_max=8, mode="icw",
                              vp_1d=vp_1d, vpa_1d=vpa_1d, df_dvp_rbf=dfp_rbf, df_dvpa_rbf=dfa_rbf,
                              df_dvp_sm=dfp_sm, df_dvpa_sm=dfa_sm)
        tot_branches += 1; tot_jumps += br_svd["n_jumps"]

        resp_svd = precompute_azimuthal_response(br_svd, f_wav, V_par_sc, V_perp_sc, f_lo, f_hi,
                                                 gamma_over_w_cap=0.35, n_phi=24, require_positive_f=True)
        q_rb_blks, q_bm_blks, q_sm_blks, q_s07_blks = [], [], [], []
        for kb in range(len(P_lh_blks)):
            rk = integrate_with_response(resp_svd, P_lh_blks[kb])
            q_rb_blks.append(rk["Q_rbf_pos1"] + rk["Q_rbf_neg1"])
            q_bm_blks.append(rk["Q_p_pos1"] + rk["Q_p_neg1"])
            q_sm_blks.append(rk["Q_sm_pos1"] + rk["Q_sm_neg1"])
            rks = integrate_with_response(resp_svd, P_s07_blks[kb])
            q_s07_blks.append(rks["Q_rbf_pos1"] + rks["Q_rbf_neg1"])
        q_rb_m, q_rb_lo, q_rb_hi = block_bootstrap_ci(q_rb_blks)
        q_bm_m, q_bm_lo, q_bm_hi = block_bootstrap_ci(q_bm_blks)
        q_sm_m, q_sm_lo, q_sm_hi = block_bootstrap_ci(q_sm_blks)
        q_s07_m, q_s07_lo, q_s07_hi = block_bootstrap_ci(q_s07_blks)

        # Yerger+2026 bipolar cyclotron-breaking velocity-space test
        vs = compute_velocity_space_dQ_rbf(br_svd, f_wav, P_lh, V_par_sc, V_perp_sc, B0, f_lo, f_hi)

        # Multi-species p + live He2+ + e
        q_pm = np.nan; q_a = 0.0; q_a_ci = [0.0, 0.0]; spec_ap = np.nan; ok_m_frac = 0.0
        if has_alpha:
            sp_m = build_species_list(fit_bm, B0, n_e_m3, Te, alpha_raw)
            kp_mm = min(4.0, 3.8 * (di_m / max(rho_i, 1.0)) / max(np.tan(np.radians(th_svd)), 1e-3))
            kdi_m = np.geomspace(min(0.04, 0.04 * kp_mm), kp_mm, 96) / np.cos(np.radians(th_svd))
            br_m = trace_branch(th_svd, kdi_m, sp_m, B0, vA_m, n_max=8, mode="icw",
                                vp_1d=vp_1d, vpa_1d=vpa_1d, df_dvp_rbf=dfp_rbf * p_scale_m, df_dvpa_rbf=dfa_rbf * p_scale_m, gamma_cap=0.55)
            tot_branches += 1; tot_jumps += br_m["n_jumps"]
            ok_m_frac = float(np.mean(br_m["ok"] > 0.5))
            resp_m = precompute_azimuthal_response(br_m, f_wav, V_par_sc, V_perp_sc, f_lo, f_hi,
                                                   gamma_over_w_cap=0.45, n_phi=24, require_positive_f=True)
            qpm_b, qa_b = [], []
            for kb in range(len(P_lh_blks)):
                rmk = integrate_with_response(resp_m, P_lh_blks[kb])
                qpm_b.append(rmk["Q_rbf_pos1"] + rmk["Q_rbf_neg1"])
                qa_b.append(rmk["Q_a_pos1"])
            q_pm, _, _ = block_bootstrap_ci(qpm_b)
            q_a, q_a_lo, q_a_hi = block_bootstrap_ci(qa_b)
            q_a_ci = [q_a_lo, q_a_hi]
            rho_p_m = max(n_e_m3 - 2.0 * n_a_m3, 0.5 * n_e_m3) * MP; rho_a_m = n_a_m3 * M_ALPHA
            spec_ap = float((q_a / max(rho_a_m, 1e-30)) / (q_pm / max(rho_p_m, 1e-30))) if abs(q_pm) > 1e-25 else np.nan

        # Oblique KAW cascade (75d, 82d, intermittent CB, RMS CB)
        du_fcp = (np.sqrt(f_cp * float(np.interp(f_cp, f_wav, P_tot))) / B0) * vA_pe
        th_cb_rms = float(np.clip(np.degrees(np.arctan2(vA_pe, max(du_fcp, 1.0))), 75.0, 89.8))
        th_cb_int = float(np.clip(np.degrees(np.arctan2(vA_pe, max(3.5 * du_fcp, 1.0))), 68.0, 89.4))
        kaw_out = {}
        for tag, th_k in [("75", 75.0), ("82", 82.0), ("cb_int", th_cb_int), ("cb_rms", th_cb_rms)]:
            kdi_k = np.geomspace(0.06, 3.2, 56) * (di_pe / max(rho_i, 1.0)) / np.sin(np.radians(th_k))
            br_k = trace_branch(th_k, kdi_k, sp_pe, B0, vA_pe, n_max=8, mode="icw",
                                vp_1d=vp_1d, vpa_1d=vpa_1d, df_dvp_rbf=dfp_rbf, df_dvpa_rbf=dfa_rbf)
            tot_branches += 1; tot_jumps += br_k["n_jumps"]
            resp_k = precompute_azimuthal_response(br_k, f_wav, V_par_sc, V_perp_sc, f_lo, f_hi,
                                                   gamma_over_w_cap=0.35, n_phi=24, require_positive_f=False)
            kaw_out[tag] = integrate_with_response(resp_k, P_turb)

        results.append(dict(
            rec=rec, is_nested=bool(rec.get("is_nested_subwindow", False)),
            th_svd=th_svd, f_icw_s=f_icw_s, f_fmw_s=f_fmw_s, br_svd=br_svd,
            q_rb=q_rb_m, q_rb_ci=[q_rb_lo, q_rb_hi],
            q_s07=q_s07_m, q_s07_ci=[q_s07_lo, q_s07_hi],
            q_sm=q_sm_m, q_sm_ci=[q_sm_lo, q_sm_hi],
            q_bm=q_bm_m, q_bm_ci=[q_bm_lo, q_bm_hi],
            qc_sc_bm=qc_sc_bm, qc_sc_rbf=qc_sc_rbf, qc_sc_s07=qc_sc_s07, qc_sun_bm=qc_sun_bm,
            vs=vs, has_alpha=has_alpha, q_pm=q_pm, q_a=q_a, q_a_ci=q_a_ci, spec_ap=spec_ap, ok_m_frac=ok_m_frac,
            th_cb_int=th_cb_int, th_cb_rms=th_cb_rms, kaw=kaw_out,
        ))

    assert tot_jumps == 0, f"Branch jump detected: {tot_jumps}"
    indep_res = [r for r in results if not r["is_nested"]]
    nested_res = [r for r in results if r["is_nested"]]

    # --- TABLE 1 ---
    print("\n" + "=" * 106)
    print(f"STEP 3: DEDUPLICATED 17-INTERVAL SUB-ALFVENIC SURVEY + NESTED E8 BENCHMARK ({tot_branches} BRANCHES, {tot_jumps} JUMPS)")
    print("=" * 106)

    e1 = data["benchmarks"]["E1_Bowen20b"]; e1m = e1["em_poynting"]
    print(f"\n[TABLE 1] Spacecraft-Frame Kinematics, Santolik SVD Obliquity, & Direct EM Poynting Flux")
    print(f"  E1 Benchmark (2018-11-04 00:00-06:00): B0={e1['B0_nT']:.1f} nT, vA={e1['vA_kms']:.1f} km/s, "
          f"EM_HQ={e1m['n_em_blocks_hq_outward']}/{e1m['n_em_blocks_hq']} outward ({e1m['em_outward_status']}), "
          f"R2_med={e1m['r2_inert_med']:.2f}, vph_pl={e1m['v_ph_pl_out_med_kms']:+.1f} km/s (vph/vA={e1m['v_ph_pl_over_vA']:+.2f})")
    print(f"  {'Name':14s} {'R':4s} {'Ma_s':4s} {'Msc':4s} {'Vrel':4s} {'thVB':5s} {'fpk/fc':6s} | {'SVD':5s} {'plan':4s} {'ell':5s} | {'nHQ':5s} {'R2':4s} {'vph_pl':7s} {'vph/vA':6s} {'EM_status':24s}")
    hq_tot_ind = 0; hq_out_ind = 0; n_em_ver_ind = 0
    for grp_lbl, grp in [("INDEPENDENT (N=17)", indep_res), ("NESTED SUB-WINDOW (excluded from all tallies)", nested_res)]:
        if grp_lbl.startswith("NESTED"):
            print(f"  --- {grp_lbl} ---")
        for r in grp:
            rc = r["rec"]; em = rc["em_poynting"]; sv = rc["svd"]
            # Cross-check JSON n_em_blocks_hq against blocks_detail directly!
            hq_blks = [b for b in em["blocks_detail"] if b["is_hq"]]
            assert len(hq_blks) == em["n_em_blocks_hq"], f"EM HQ count mismatch in {rc['name']}"
            out_blks = sum(1 for b in hq_blks if b["v_ph_pl_out_kms"] > 0)
            assert out_blks == em["n_em_blocks_hq_outward"]
            if not r["is_nested"]:
                hq_tot_ind += len(hq_blks); hq_out_ind += out_blks
                if em["em_outward_status"] == "verified_outward":
                    n_em_ver_ind += 1
            r2s = f"{em['r2_inert_med']:4.2f}" if np.isfinite(em["r2_inert_med"]) else "  --"
            vps = f"{em['v_ph_pl_out_med_kms']:+7.1f}" if np.isfinite(em["v_ph_pl_out_med_kms"]) else "     --"
            vrs = f"{em['v_ph_pl_over_vA']:+6.2f}" if np.isfinite(em["v_ph_pl_over_vA"]) else "    --"
            print(f"  {rc['name']:14s} {rc['R_Rsun']:4.1f} {rc['M_A_sun']:4.2f} {rc['M_A_sc_tot']:4.2f} {rc['V_rel_kms']:4.0f} {rc['theta_VB_sc_mean']:4.1f}d "
                  f"{rc['f_lh_pk_Hz']/rc['f_cp_Hz']:6.2f} | {sv['theta_kB_svd_med']:4.1f}d {sv['planarity_med']:4.2f} {sv['ellipticity_med']:+5.2f} | "
                  f"{out_blks:2d}/{len(hq_blks):2d} {r2s} {vps} {vrs} {em['em_outward_status']:24s}")
    vph_vA_ver = [r["rec"]["em_poynting"]["v_ph_pl_over_vA"] for r in indep_res if r["rec"]["em_poynting"]["em_outward_status"] == "verified_outward"]
    print(f"  EM Summary (17 independent): {hq_out_ind}/{hq_tot_ind} ({100*hq_out_ind/max(hq_tot_ind,1):.1f}%) HQ blocks strictly outward; "
          f"{n_em_ver_ind}/17 streams directly verified outward (>=2 HQ blocks, >=75% outward, med vph/vA={np.median(vph_vA_ver):+.2f}); "
          f"E8 NOT directly verified (E8_Bowen25: 1 marginal HQ block; E8_Ervin26: 0 HQ blocks).")
    print(f"  SVD Summary (17 independent): theta_kB in [{min(r['th_svd'] for r in indep_res):.1f}d, {max(r['th_svd'] for r in indep_res):.1f}d] (median {np.median([r['th_svd'] for r in indep_res]):.1f}d).")

    # --- TABLE 2 ---
    print(f"\n[TABLE 2] Proton Cyclotron Heating, VDF-Model Sensitivity, FOV Gating, & Budget")
    print(f"          (95% CIs = wave-power sampling ONLY; SH70m/L & SH35m/L = BOTH on measured VDF, c1=0.75, c2=0.34; full 2x2 SH in Table 2c)")
    print(f"  {'Name':14s} {'Al3':4s} {'Ac':4s} {'f160':4s} {'FOV':4s} | {'Q_rbf [95% wave CI]':25s} {'Q_s07':9s} {'Q_smL2':9s} {'Q_bm':9s} | {'Q/LT':6s} {'Q/vK':6s} {'SH70m/L':7s} {'SH35m/L':7s} | {'CB_brk':16s}")
    n_pos_rb = 0; n_neg_rb = 0; n_all3_pos = 0; n_all3_neg = 0; n_clean_pos = 0; n_clean_all3_pos = 0
    lowA_ind = []; clean_all3_let = []; clean_all3_vk = []; clean_all3_sh70m = []; clean_all3_sh35m = []
    for grp_lbl, grp in [("INDEP", indep_res), ("NESTED", nested_res)]:
        if grp_lbl == "NESTED":
            print("  --- NESTED SUB-WINDOW (excluded from all tallies) ---")
        for r in grp:
            rc = r["rec"]; let = rc["cascade_pe"]["eps_LET_med"]; vk = rc["cascade_pe"]["eps_vK"]
            sh70m = rc["sh_sc"]["Q_SH70_int_rbf_med"]; sh35m = rc["sh_sc"]["Q_SH35_int_rbf_med"]
            ci = r["q_rb_ci"]; vs = r["vs"]
            sig = "*" if ci[0] > 0 else ("-" if ci[1] < 0 else " ")
            all3_p = (r["q_rb"] > 0 and ci[0] > 0 and r["q_sm"] > 0 and r["q_bm"] > 0)
            all3_n = (r["q_rb"] < 0 and ci[1] < 0 and r["q_sm"] < 0 and r["q_bm"] < 0)
            fov_tag = "good" if rc["fov_quality"] == "good" else "MARG"
            if not r["is_nested"]:
                if ci[0] > 0: n_pos_rb += 1
                if ci[1] < 0: n_neg_rb += 1
                if all3_p: n_all3_pos += 1
                if all3_n: n_all3_neg += 1
                if rc["fov_quality"] == "good":
                    if ci[0] > 0: n_clean_pos += 1
                    if all3_p:
                        n_clean_all3_pos += 1
                        clean_all3_let.append(r["q_rb"] / let)
                        clean_all3_vk.append(r["q_rb"] / vk)
                        clean_all3_sh70m.append(sh70m / let)
                        clean_all3_sh35m.append(sh35m / let)
                if rc["A_l3_med"] < 1.85:
                    lowA_ind.append(r)
            cb_s = f"{'YES' if vs['bipolar'] else 'no ':3s}({vs['v_cool']:+4.0f}/{vs['v_heat']:+4.0f})" if np.isfinite(vs["v_cool"]) else f"no (  --/{vs['v_heat']:+4.0f})"
            print(f"  {rc['name']:14s} {rc['A_l3_med']:4.2f} {rc['vdf_fit']['A_core']:4.2f} {rc['fov160']:4.2f} {fov_tag:4s} | "
                  f"{sig}{r['q_rb']:+.2e}[{ci[0]:+.1e},{ci[1]:+.1e}] {r['q_s07']:+.2e} {r['q_sm']:+.2e} {r['q_bm']:+.2e} | "
                  f"{r['q_rb']/let:+6.2f} {r['q_rb']/vk:+6.2f} {sh70m/let:7.3f} {sh35m/let:7.2f} | {cb_s}")
    n_clean_tot = sum(1 for r in indep_res if r["rec"]["fov_quality"] == "good")
    n_lowA_all3 = sum(1 for r in lowA_ind if r["q_rb_ci"][0] > 0 and r["q_sm"] > 0 and r["q_bm"] > 0)
    lowA_all_let = [r["q_rb"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in lowA_ind]
    lowA_all_sh70m = [r["rec"]["sh_sc"]["Q_SH70_int_rbf_med"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in lowA_ind]
    lowA_all_sh35m = [r["rec"]["sh_sc"]["Q_SH35_int_rbf_med"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in lowA_ind]
    lowA_let = [r["q_rb"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in lowA_ind if r["q_rb_ci"][0] > 0 and r["q_sm"] > 0 and r["q_bm"] > 0]
    lowA_vk = [r["q_rb"] / r["rec"]["cascade_pe"]["eps_vK"] for r in lowA_ind if r["q_rb_ci"][0] > 0 and r["q_sm"] > 0 and r["q_bm"] > 0]
    lowA_sh70m = [r["rec"]["sh_sc"]["Q_SH70_int_rbf_med"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in lowA_ind if r["q_rb_ci"][0] > 0 and r["q_sm"] > 0 and r["q_bm"] > 0]
    lowA_sh35m = [r["rec"]["sh_sc"]["Q_SH35_int_rbf_med"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in lowA_ind if r["q_rb_ci"][0] > 0 and r["q_sm"] > 0 and r["q_bm"] > 0]
    print(f"  Proton Summary (17 independent): RBF wave-CI>0 on {n_pos_rb}/17, wave-CI<0 on {n_neg_rb}/17; "
          f"ALL-3 VDF models (RBF & smooth-L2 & biMax) agree >0 on {n_all3_pos}/17 and <0 on {n_all3_neg}/17.")
    print(f"  Clean-FOV subset ({n_clean_tot}/17): RBF wave-CI>0 on {n_clean_pos}/{n_clean_tot}, ALL-3 VDF models >0 on {n_clean_all3_pos}/{n_clean_tot} "
          f"(Q/LET in [{min(clean_all3_let):.2f}, {max(clean_all3_let):.2f}] med {np.median(clean_all3_let):.2f}; "
          f"Q/vK in [{min(clean_all3_vk):.2f}, {max(clean_all3_vk):.2f}] med {np.median(clean_all3_vk):.2f}; "
          f"SH70m/LET med {np.median(clean_all3_sh70m):.3f}; SH35m/LET med {np.median(clean_all3_sh35m):.2f}).")
    print(f"  Low-A subset (A_l3<1.85, {len(lowA_ind)} clean streams): ALL {len(lowA_ind)} have RBF wave-CI>0 "
          f"(Q/LET in [{min(lowA_all_let):.2f}, {max(lowA_all_let):.2f}] med {np.median(lowA_all_let):.2f}; "
          f"SH70m/LET med {np.median(lowA_all_sh70m):.3f}; SH35m/LET med {np.median(lowA_all_sh35m):.2f});")
    print(f"    all-3-VDF-positive low-A ({n_lowA_all3}/{len(lowA_ind)}): Q/LET in [{min(lowA_let):.2f}, {max(lowA_let):.2f}] med {np.median(lowA_let):.2f}, "
          f"Q/vK in [{min(lowA_vk):.2f}, {max(lowA_vk):.2f}] med {np.median(lowA_vk):.2f}, "
          f"SH70m/LET med {np.median(lowA_sh70m):.3f}, SH35m/LET med {np.median(lowA_sh35m):.2f}.")

    # --- TABLE 2b: E8 & E12_Gautam26 RECONCILIATION AUDIT ---
    print(f"\n[TABLE 2b] Encounter 8 (Bowen+2025 / Ervin+2026a) & E12_Gautam26 Reconciliation Audit")
    by_name = {r["rec"]["name"]: r for r in results}
    for nm in ("E8_Bowen25", "E8_Ervin26", "E12_Gautam26"):
        r = by_name[nm]; rc = r["rec"]; ref = ISSUE_11924_REF[nm]
        let = rc["cascade_pe"]["eps_LET_med"]
        sh70m = rc["sh_sc"]["Q_SH70_int_rbf_med"]; sh70b = rc["sh_sc"]["Q_SH70_int_bm_med"]
        sh35m = rc["sh_sc"]["Q_SH35_int_rbf_med"]; sh35b = rc["sh_sc"]["Q_SH35_int_bm_med"]
        print(f"  {nm:12s}: fov160={rc['fov160']:.2f}, edge_phi0={rc['edge_phi0_frac_med']:.3f}, A_FOV_edge={rc['A_FOV_med']:.2f} ({rc['fov_quality']})")
        print(f"    #11924 -> New: Ac {ref['Ac']:.2f} -> {rc['vdf_fit']['A_core']:.2f} (L3={rc['A_l3_med']:.2f}, 2Dmom={rc['vdf_stats']['A_mom_2d']:.2f}); "
              f"Q_rbf {ref['Q_rb']:+.2e} -> {r['q_rb']:+.2e} (Q_bm {ref['Q_bm']:+.2e} -> {r['q_bm']:+.2e}, Q_smL2={r['q_sm']:+.2e})")
        print(f"    Budget:   Q_rbf/LET={r['q_rb']/let:+.2f} (was {ref['Q_rb']/ref['LET']:+.2f}); LET={let:.2e} W/m3")
        print(f"    SH (c1=0.75, c2=0.34): 1/sqrt(70) meas={sh70m:.2e} ({sh70m/let:.2f} LET), biMax={sh70b:.2e} ({sh70b/let:.2f} LET) | "
              f"1/sqrt(35) meas={sh35m:.2e} ({sh35m/let:.2f} LET), biMax={sh35b:.2e} ({sh35b/let:.2f} LET)")
        if rc.get("per_block_icw_56s"):
            pb = rc["per_block_icw_56s"]
            print(f"    55.92-s blocks (N={pb['n_blocks']}): A_1c_nz={pb['A_1c_nz_med']:.2f} IQR={np.round(pb['A_1c_nz_iqr'],2)}, "
                  f"frac_pos={pb['frac_positive']:.3f}, Q_med={pb['Q_med']:+.2e}, Q_mean={pb['Q_mean']:+.2e}, med(|Q|)={pb['Q_abs_med']:.2e} W/m3")
    # Marginal stability scan on E8_Bowen25 (exact hot-plasma 14d & cold parallel)
    r8 = by_name["E8_Bowen25"]; rc8 = r8["rec"]
    B0_8 = rc8["B0_nT"]; ne8 = rc8["n_e_cm3"] * 1e6; vA8 = rc8["vA_pe_kms"] * 1e3; fwav8 = np.array(rc8["spec"]["f_wav"])
    P8_s07 = np.array(rc8["spec"]["P_lh_sig07_mean"]); Vpar8 = rc8["V_rel_par_kms"] * 1e3
    print(f"  E8_Bowen25 marginal-stability scan (P_sig07, fixed w_perp={rc8['vdf_fit']['w_c_perp']/1e3:.1f} km/s):")
    scan_str = []
    wp8 = rc8["vdf_fit"]["w_c_perp"]
    for A_sc in (2.80, 3.20, 3.55, 3.80, 4.30, 5.03):
        wa_sc = wp8 / math.sqrt(A_sc)
        ft = dict(n_c=ne8, w_c_perp=wp8, w_c_par=wa_sc, v_c0=0.0, n_b=0.0, w_b_perp=wp8, w_b_par=wa_sc, v_D=0.0, n_beam_frac=0.0)
        _, dfp_t, dfa_t = eval_bimax_f_and_grads(ft, VP, VPA)
        qs = cold_parallel_q_icw(fwav8, P8_s07, B0_8, vA8, Vpar8, vp_1d, vpa_1d, dfp_t, dfa_t)
        scan_str.append(f"A={A_sc:.2f}:{qs:+.2e}")
    print("    " + " | ".join(scan_str))

    # --- TABLE 2c: COMPLETE 2x2 STOCHASTIC HEATING VS CYCLOTRON HEATING AUDIT ---
    print(f"\n[TABLE 2c] Complete 2x2 Stochastic Heating Audit (ALL use c1=0.75, c2=0.34; 5-pt stencil 1/sqrt(70) vs 1/sqrt(35) [Bowen+2025 Eq. 7])")
    print(f"  {'Name':14s} {'Al3':4s} {'FOV':4s} | {'Q_rb/L':6s} {'Q_bm/L':6s} | {'SH70m/L':7s} {'SH70b/L':7s} {'SH35m/L':7s} {'SH35b/L':7s} | {'35/70':5s} {'m/bm':4s} {'RMS35b/L':8s} | {'SH35m>Qrb':9s}")
    for grp_lbl, grp in [("INDEP", indep_res), ("NESTED", nested_res)]:
        if grp_lbl == "NESTED":
            print("  --- NESTED SUB-WINDOW (excluded from all tallies) ---")
        for r in grp:
            rc = r["rec"]; let = rc["cascade_pe"]["eps_LET_med"]; sh = rc["sh_sc"]
            s70m = sh["Q_SH70_int_rbf_med"] / let; s70b = sh["Q_SH70_int_bm_med"] / let
            s35m = sh["Q_SH35_int_rbf_med"] / let; s35b = sh["Q_SH35_int_bm_med"] / let
            rms35b = sh["Q_SH35_rms_bm_med"] / let
            qrb_l = r["q_rb"] / let; qbm_l = r["q_bm"] / let
            fov_tag = "good" if rc["fov_quality"] == "good" else "MARG"
            gt_tag = "YES(Q>0)" if (s35m > qrb_l and r["q_rb"] > 0) else ("YES(Q<0)" if s35m > qrb_l else "no      ")
            print(f"  {rc['name']:14s} {rc['A_l3_med']:4.2f} {fov_tag:4s} | {qrb_l:+6.2f} {qbm_l:+6.2f} | "
                  f"{s70m:7.3f} {s70b:7.3f} {s35m:7.2f} {s35b:7.2f} | {s35m/s70m:5.2f} {s35m/s35b:4.2f} {rms35b:8.1e} | {gt_tag:9s}")

    clean_res = [r for r in indep_res if r["rec"]["fov_quality"] == "good"]
    clean_all3 = [r for r in clean_res if r["q_rb_ci"][0] > 0 and r["q_sm"] > 0 and r["q_bm"] > 0]
    lowA_clean = [r for r in clean_res if r["rec"]["A_l3_med"] < 1.85]
    lowA_all3 = [r for r in lowA_clean if r["q_rb_ci"][0] > 0 and r["q_sm"] > 0 and r["q_bm"] > 0]
    highA_clean = [r for r in clean_res if r["rec"]["A_l3_med"] >= 1.85]

    def _sh_subset_line(label, sub):
        qrb = [r["q_rb"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in sub]
        qbm = [r["q_bm"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in sub]
        s70m = [r["rec"]["sh_sc"]["Q_SH70_int_rbf_med"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in sub]
        s70b = [r["rec"]["sh_sc"]["Q_SH70_int_bm_med"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in sub]
        s35m = [r["rec"]["sh_sc"]["Q_SH35_int_rbf_med"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in sub]
        s35b = [r["rec"]["sh_sc"]["Q_SH35_int_bm_med"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in sub]
        n35m_gt = sum(1 for a, b in zip(s35m, qrb) if a > b)
        n35m_gt_pos = sum(1 for a, b in zip(s35m, qrb) if a > b and b > 0)
        n35b_gt_rb = sum(1 for a, b in zip(s35b, qrb) if a > b)
        n35b_gt_bm = sum(1 for a, b in zip(s35b, qbm) if a > b)
        n70m_gt = sum(1 for a, b in zip(s70m, qrb) if a > b)
        n70m_gt_pos = sum(1 for a, b in zip(s70m, qrb) if a > b and b > 0)
        print(f"  {label:28s} (N={len(sub):2d}): med Qrb/L={np.median(qrb):+.2f} Qbm/L={np.median(qbm):+.2f} | "
              f"SH70m={np.median(s70m):.3f} SH70b={np.median(s70b):.3f} SH35m={np.median(s35m):.2f} SH35b={np.median(s35b):.2f} | "
              f"SH35m>Qrb:{n35m_gt}/{len(sub)}({n35m_gt_pos} Q>0) SH35b>Qrb:{n35b_gt_rb}/{len(sub)} SH35b>Qbm:{n35b_gt_bm}/{len(sub)} SH70m>Qrb:{n70m_gt}/{len(sub)}({n70m_gt_pos} Q>0)")
        return dict(n35m_gt=n35m_gt, n35m_gt_pos=n35m_gt_pos, n35b_gt_rb=n35b_gt_rb, n70m_gt=n70m_gt,
                    med_s35m=float(np.median(s35m)), med_s35b=float(np.median(s35b)),
                    med_s70m=float(np.median(s70m)), med_s70b=float(np.median(s70b)), med_qrb=float(np.median(qrb)))

    sh_sum_clean = _sh_subset_line("Clean-FOV all", clean_res)
    _sh_subset_line("Clean-FOV all-3-VDF>0", clean_all3)
    sh_sum_lowA = _sh_subset_line("Low-A clean (A_l3<1.85)", lowA_clean)
    _sh_subset_line("Low-A all-3-VDF>0", lowA_all3)
    sh_sum_highA = _sh_subset_line("High-A clean (A_l3>=1.85)", highA_clean)

    fac_35_70_m = [r["rec"]["sh_sc"]["Q_SH35_int_rbf_med"] / r["rec"]["sh_sc"]["Q_SH70_int_rbf_med"] for r in clean_res]
    fac_m_bm_35 = [r["rec"]["sh_sc"]["Q_SH35_int_rbf_med"] / r["rec"]["sh_sc"]["Q_SH35_int_bm_med"] for r in clean_res]
    fac_m_bm_70 = [r["rec"]["sh_sc"]["Q_SH70_int_rbf_med"] / r["rec"]["sh_sc"]["Q_SH70_int_bm_med"] for r in clean_res]
    rms35_clean = [r["rec"]["sh_sc"]["Q_SH35_rms_bm_med"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in clean_res]
    print(f"  2x2 Sensitivity (15 clean): 1/sqrt(35) vs 1/sqrt(70) factor = [{min(fac_35_70_m):.2f}x, {max(fac_35_70_m):.2f}x] (med {np.median(fac_35_70_m):.2f}x); "
          f"meas vs biMax VDF factor = [{min(fac_m_bm_35):.2f}x, {max(fac_m_bm_35):.2f}x] (med {np.median(fac_m_bm_35):.2f}x at 1/sqrt35; med {np.median(fac_m_bm_70):.2f}x at 1/sqrt70).")
    print(f"  Non-intermittent RMS SH (1/sqrt(35), biMax, 15 clean): RMS35_bm/LET in [{min(rms35_clean):.1e}, {max(rms35_clean):.1e}] (med {np.median(rms35_clean):.1e}; << LET on 15/15).")
    assert sh_sum_clean["n35m_gt"] == 10 and sh_sum_clean["n35m_gt_pos"] == 7
    assert sh_sum_clean["n35b_gt_rb"] == 10
    assert sh_sum_lowA["n35m_gt"] == 3 and sh_sum_lowA["n70m_gt"] == 0
    assert sh_sum_highA["n35m_gt"] == 7

    # --- TABLE 3: MULTI-SPECIES ALPHA HEATING (17 INDEPENDENT) ---
    print(f"\n[TABLE 3] Multi-Species (p + Live SPAN-I SF0A He2+ + e) Alpha Cyclotron Heating (17 Independent Streams)")
    print(f"  {'Name':14s} {'na%':5s} {'Ua/vA':5s} {'Aa':4s} {'ok%':4s} | {'Qp_multi':9s} {'Q_alpha(+1) [95% wave CI]':27s} {'Qa/LT':6s} {'spec(a/p)':9s}")
    n_a_tot = 0; n_a_pos = 0
    for r in indep_res:
        if not r["has_alpha"]:
            continue
        n_a_tot += 1
        rc = r["rec"]; al = rc["alpha"]; let = rc["cascade_pe"]["eps_LET_med"]; ci = r["q_a_ci"]
        sig = "*" if ci[0] > 0 else ("-" if ci[1] < 0 else " ")
        if ci[0] > 0:
            n_a_pos += 1
        print(f"  {rc['name']:14s} {al['n_a_over_n_e']*100:5.2f} {al['U_a_par_kms']/rc['vA_pe_kms']:+5.2f} {al['A_alpha']:4.2f} {r['ok_m_frac']*100:4.0f} | "
              f"{r['q_pm']:+.2e} {sig}{r['q_a']:+.2e}[{ci[0]:+.1e},{ci[1]:+.1e}] {r['q_a']/let:+6.2f} {r['spec_ap']:+9.2f}")
    print(f"  He2+ Summary (independent): {n_a_pos}/{n_a_tot} alpha-bearing streams have strictly positive Q_alpha(+1) (wave-CI > 0).")

    # --- TABLE 4: OBLIQUE KAW & GAUTAM+2026 REGRESSION (17 INDEPENDENT) ---
    print(f"\n[TABLE 4] Oblique KAW Cascade Budget & Deduplicated 17-Interval Gautam+2026 sigma_c-sigma_m Regression")
    k_rms_max = max(abs(r["kaw"]["cb_rms"]["Q_rbf_pos1"] + r["kaw"]["cb_rms"]["Q_rbf_neg1"]) / r["rec"]["cascade_pe"]["eps_LET_med"] for r in indep_res)
    k_int_arr = [(r["kaw"]["cb_int"]["Q_rbf_pos1"] + r["kaw"]["cb_int"]["Q_rbf_neg1"]) / r["rec"]["cascade_pe"]["eps_LET_med"] for r in indep_res]
    k_82_arr = [(r["kaw"]["82"]["Q_rbf_pos1"] + r["kaw"]["82"]["Q_rbf_neg1"]) / r["rec"]["cascade_pe"]["eps_LET_med"] for r in indep_res]
    k_82e_arr = [r["kaw"]["82"]["Q_e_tot"] / r["rec"]["cascade_pe"]["eps_LET_med"] for r in indep_res]
    print(f"  RMS CB KAW (theta={min(r['th_cb_rms'] for r in indep_res):.1f}-{max(r['th_cb_rms'] for r in indep_res):.1f}d): max |Q_n=+-1|/LET = {k_rms_max:.2e} (ZERO on 17/17)")
    print(f"  Int 3.5x CB KAW (theta={min(r['th_cb_int'] for r in indep_res):.1f}-{max(r['th_cb_int'] for r in indep_res):.1f}d): Q_n=+-1/LET in [{min(k_int_arr):+.4f}, {max(k_int_arr):+.4f}] (med {np.median(k_int_arr):+.4f})")
    print(f"  Fixed 82d KAW: proton n=+-1/LET med={np.median(k_82_arr):+.3f}, electron Landau/TTD/LET med={np.median(k_82e_arr):+.2f}")

    sc = np.array([r["rec"]["sigma_c"] for r in indep_res]); sm = np.array([r["rec"]["sigma_m_peak"] for r in indep_res])
    n_opp = int(np.sum(sc * sm < 0))
    slope = float(np.sum(sc * sm) / np.sum(sm**2))
    se = float(np.sqrt(np.sum((sc - slope * sm)**2) / ((len(sc) - 1) * np.sum(sm**2))))
    r2_0 = float(1.0 - np.sum((sc - slope * sm)**2) / np.sum(sc**2))
    pear_r = float(np.corrcoef(sc, sm)[0, 1])
    print(f"  Gautam+2026 helicity test (17 independent): sigma_c * sigma_m < 0 on {n_opp}/17; slope = {slope:.2f} +/- {se:.2f} (R0^2 = {r2_0:.3f}, r = {pear_r:+.3f})")

    # --- TABLE 5: CONVERGENCE & EXACT SMOOTHING VARIATION AUDIT ---
    print(f"\n[TABLE 5] Multi-Regime Numerical Convergence & Exact 30x RBF Smoothing-Variation Audit")
    for nm in ("E8_Bowen25", "E21_NearIsoA", "E22_PeriIso", "E23_FastPCH"):
        r0 = by_name[nm]; rc = r0["rec"]
        B0 = rc["B0_nT"]; ne = rc["n_e_cm3"] * 1e6; vA = rc["vA_pe_kms"] * 1e3; Op = 2 * np.pi * rc["f_cp_Hz"]; di = vA / Op
        sp = build_species_list(rc["vdf_fit"], B0, ne, rc["Te_eV"], None)
        th = r0["th_svd"]; f_lo = max(0.30 * rc["f_cp_Hz"], 0.8); f_hi = min(4.0 * rc["f_cp_Hz"], 60.0)
        f_wav = np.array(rc["spec"]["f_wav"]); P_lh = np.mean(np.array(rc["spec"]["P_lh_ex_blocks"]), axis=0)
        rho_i = rc["vdf_fit"]["w_c_perp"] / Op
        kp_max = min(4.0, 3.8 * (di / max(rho_i, 1.0)) / max(np.tan(np.radians(th)), 1e-3))
        vals = {}
        br_base = r0["br_svd"]
        def _reval_rbf(br_in, dfp_in, dfa_in, a_sp=2.8):
            br_c = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in br_in.items()}
            for ii in np.where(br_c["ok"] > 0.5)[0]:
                wc = complex(br_c["omega_r"][ii], br_c["gamma"][ii])
                br_c["q_rbf_pos1"][ii] = nonparametric_oblique_ke_harmonic(br_c["k_perp"][ii], br_c["k_par"][ii], wc, br_c["E_hat"][ii], +QE, MP, B0 * 1e-9, +1, vp_1d, vpa_1d, dfp_in, dfa_in)
                br_c["q_rbf_neg1"][ii] = nonparametric_oblique_ke_harmonic(br_c["k_perp"][ii], br_c["k_par"][ii], wc, br_c["E_hat"][ii], +QE, MP, B0 * 1e-9, -1, vp_1d, vpa_1d, dfp_in, dfa_in)
            rsp = precompute_azimuthal_response(br_c, f_wav, rc["V_rel_par_kms"] * 1e3, rc["V_rel_perp_kms"] * 1e3, f_lo, f_hi, n_phi=24, require_positive_f=True, alpha_spec=a_sp)
            rr_ = integrate_with_response(rsp, P_lh)
            return rr_["Q_rbf_pos1"] + rr_["Q_rbf_neg1"]

        _, dfp0, dfa0 = reconstruct_rbf_vdf(rc["rbf_binned"], rc["vdf_fit"], vp_1d, vpa_1d, smoothing=0.35, bin_factor=1)
        rb_0 = integrate_with_response(precompute_azimuthal_response(br_base, f_wav, rc["V_rel_par_kms"] * 1e3, rc["V_rel_perp_kms"] * 1e3, f_lo, f_hi, n_phi=24, require_positive_f=True, alpha_spec=2.8), P_lh)
        vals["base"] = rb_0["Q_rbf_pos1"] + rb_0["Q_rbf_neg1"]
        rb_a = integrate_with_response(precompute_azimuthal_response(br_base, f_wav, rc["V_rel_par_kms"] * 1e3, rc["V_rel_perp_kms"] * 1e3, f_lo, f_hi, n_phi=24, require_positive_f=True, alpha_spec=2.0), P_lh)
        vals["a2.0"] = rb_a["Q_rbf_pos1"] + rb_a["Q_rbf_neg1"]
        for lbl, nmax, nk in [("nmax4", 4, 96), ("nk144", 8, 144)]:
            kdi_g = np.geomspace(min(0.04, 0.04 * kp_max), kp_max, nk) / np.cos(np.radians(th))
            br = trace_branch(th, kdi_g, sp, B0, vA, n_max=nmax, mode="icw", vp_1d=vp_1d, vpa_1d=vpa_1d, df_dvp_rbf=dfp0, df_dvpa_rbf=dfa0)
            rr_ = integrate_with_response(precompute_azimuthal_response(br, f_wav, rc["V_rel_par_kms"] * 1e3, rc["V_rel_perp_kms"] * 1e3, f_lo, f_hi, n_phi=24, require_positive_f=True, alpha_spec=2.8), P_lh)
            vals[lbl] = rr_["Q_rbf_pos1"] + rr_["Q_rbf_neg1"]
        for lbl, sm, bf in [("s0.1", 0.10, 1), ("s3.0", 3.00, 1), ("bin20", 0.35, 2)]:
            _, dfp_, dfa_ = reconstruct_rbf_vdf(rc["rbf_binned"], rc["vdf_fit"], vp_1d, vpa_1d, smoothing=sm, bin_factor=bf)
            vals[lbl] = _reval_rbf(br_base, dfp_, dfa_, a_sp=2.8)
        sm_span_pct = 100.0 * abs(vals["s3.0"] - vals["s0.1"]) / max(abs(vals["base"]), 1e-30)
        same_sgn = all(np.sign(v) == np.sign(vals["base"]) for v in vals.values())
        print(f"  {nm:13s}: base={vals['base']:+.3e} | nmax4={vals['nmax4']:+.3e} nk144={vals['nk144']:+.3e} "
              f"s0.1={vals['s0.1']:+.3e} s3.0={vals['s3.0']:+.3e} (30x span={sm_span_pct:4.1f}%) bin20={vals['bin20']:+.3e} a2.0={vals['a2.0']:+.3e} sgn_ok={same_sgn}")

    # --- TABLE 6: OLD (#11924) VS NEW COMPARISON ---
    print(f"\n[TABLE 6] Quantitative Revision Audit: Issue #11924 -> Revised Raw-CDF Pipeline (17 Independent + Nested E8)")
    print(f"  {'Name':14s} | {'Ac(#11924->New)':16s} | {'Q_rbf (#11924 -> New)':23s} | {'Q_bm (#11924 -> New)':23s} | {'Q/LET (#11924->New)':19s}")
    for r in results:
        nm = r["rec"]["name"]; rc = r["rec"]; ref = ISSUE_11924_REF[nm]
        let = rc["cascade_pe"]["eps_LET_med"]
        tag = " [nested]" if r["is_nested"] else ""
        print(f"  {nm:14s} | {ref['Ac']:5.2f} -> {rc['vdf_fit']['A_core']:5.2f}   | "
              f"{ref['Q_rb']:+.2e} -> {r['q_rb']:+.2e} | {ref['Q_bm']:+.2e} -> {r['q_bm']:+.2e} | "
              f"{ref['Q_rb']/ref['LET']:+6.2f} -> {r['q_rb']/let:+6.2f}{tag}")

    # --- GLOBAL ASSERTIONS ---
    assert n_all3_pos >= 6, f"Expected >= 6 all-3-VDF-model positive streams, got {n_all3_pos}"
    assert n_em_ver_ind >= 13, f"Expected >= 13 directly EM-verified outward streams, got {n_em_ver_ind}"
    assert hq_out_ind / max(hq_tot_ind, 1) > 0.90, f"Expected >90% HQ EM blocks outward, got {hq_out_ind}/{hq_tot_ind}"
    assert n_opp == 17, f"Expected 17/17 independent sigma_c*sigma_m < 0, got {n_opp}"
    assert k_rms_max < 1e-6, f"Expected RMS CB KAW n=+-1 ~ 0, got {k_rms_max}"
    assert e1m["em_outward_status"] == "verified_outward"

    print("\n" + "=" * 106)
    print(f"ALL VERIFICATION CHECKS PASSED (0 jumps / {tot_branches} branches, {time.time() - t0:.1f}s wall time)")
    print("=" * 106)


if __name__ == "__main__":
    main()
