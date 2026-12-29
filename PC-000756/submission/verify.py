#!/usr/bin/env python3
"""
Verification script for PC-000756 (Revision):
Fluctuation composition across the electron-scale end of the solar-wind cascade.

Reproduces and asserts every analytical identity, linear gyrokinetic and full
hot-plasma Vlasov-Maxwell dispersion result, conditional finite-(k_perp * rho_e)
electron-entropy-cascade susceptibility and closure-spread audit, explicit
observational degeneracy test against linear GK KAW ratios in the Mondal, Chen
& Manzini (arXiv:2509.17061) SNR = 50 pipeline, and quantitative degeneracy-
breaking predictions (high-SNR asymptotic slopes, 3-axis noisy C_par diagnostic,
dn_e-dB_par cross-coherence, non-Maxwellian VDF audit, and Taylor's hypothesis)
reported in SOLUTION.md.

Dependencies: Python 3 standard library, numpy, scipy only (no network).
"""

import time
import numpy as np
from scipy.special import wofz, ive, jv
from scipy.optimize import root

MI_ME = 1836.15267343


# =============================================================================
# 1. Special functions and linear gyrokinetic / Vlasov-Maxwell solvers
# =============================================================================

def Z_func(xi):
    """Plasma dispersion function Z(xi) = i * sqrt(pi) * w(xi)."""
    with np.errstate(over="ignore", invalid="ignore"):
        return 1j * np.sqrt(np.pi) * wofz(xi)


def Gamma0(a):
    """Gyrokinetic Bessel function Gamma_0(a) = I_0(a) * exp(-a)."""
    return ive(0, a)


def Gamma1(a):
    """Gyrokinetic Bessel function Gamma_1(a) = [I_0(a) - I_1(a)] * exp(-a)."""
    return ive(0, a) - ive(1, a)


def gk_2sp_det(wbar, kr_e, beta_i=0.4, tau=1.0, mi_me=MI_ME):
    """Two-species linear collisionless gyrokinetic dispersion determinant
    (Howes et al. 2006, ApJ 651, 590, Eqs. 28-33)."""
    ae = 0.5 * kr_e**2
    ai = ae * mi_me * tau
    xi_i = wbar / np.sqrt(beta_i)
    xi_e = xi_i * np.sqrt(tau / mi_me)
    g0i, g1i = Gamma0(ai), Gamma1(ai)
    g0e, g1e = Gamma0(ae), Gamma1(ae)
    xZi, xZe = xi_i * Z_func(xi_i), xi_e * Z_func(xi_e)
    A = 1.0 + g0i * xZi + tau * (1.0 + g0e * xZe)
    B = (1.0 - g0i) + tau * (1.0 - g0e)
    C = g1i * xZi - g1e * xZe
    D = 2.0 * g1i * xZi + (2.0 / tau) * g1e * xZe
    E = g1i - g1e
    return (ai * A / wbar**2 - A * B + B**2) * (2.0 * A / beta_i - A * D + C**2) - (A * E + B * C)**2


def gk_ad_matrix_and_det(xi_e, kr_e, beta_e=0.4, tau=1.0):
    """Adiabatic-ion (k_perp rho_i >> 1) electron gyrokinetic 3x3 matrix
    and pole-free determinant (multiplied by xi_e^2) as functions of
    (xi_e = omega / (|k_par| v_th,e), k_perp rho_e, beta_e, tau)."""
    a = 0.5 * kr_e**2
    g0, g1 = Gamma0(a), Gamma1(a)
    xZ = xi_e * Z_func(xi_e)
    A = 1.0 + tau * (1.0 + g0 * xZ)
    B = 1.0 + tau * (1.0 - g0)
    C = -g1 * xZ
    D = (2.0 / tau) * g1 * xZ
    E = -g1
    term_amp = a * tau / (beta_e * xi_e**2)
    M = np.array([
        [A, A - B, C],
        [A - B, A - B - term_amp, C + E],
        [C, C + E, D - 2.0 / (tau * beta_e)]
    ], dtype=complex)
    det_poly = (
        ((a * tau / beta_e) * A + xi_e**2 * (B**2 - A * B))
        * (2.0 * A / (tau * beta_e) - A * D + C**2)
        - xi_e**2 * (A * E + B * C)**2
    )
    return M, det_poly


def solve_gk_kaw_branch(k_arr, beta_e=0.4, tau=1.0):
    """Continue the KAW/iKAW linear gyrokinetic root and its eigenmode
    ratios smoothly across k_perp * rho_e."""
    n = len(k_arr)
    xi_arr = np.zeros(n, dtype=complex)
    dn_arr = np.zeros(n, dtype=complex)
    bp_arr = np.zeros(n, dtype=complex)
    bz_arr = np.zeros(n, dtype=complex)
    max_res = 0.0

    k0 = k_arr[0]
    xg = k0 / np.sqrt(beta_e * (beta_e + 2.0 / (1.0 + tau))) - 1j * 0.005 * k0 / np.sqrt(beta_e)
    for i, k in enumerate(k_arr):
        sol = root(
            lambda xy: [
                gk_ad_matrix_and_det(xy[0] + 1j * xy[1], k, beta_e, tau)[1].real,
                gk_ad_matrix_and_det(xy[0] + 1j * xy[1], k, beta_e, tau)[1].imag,
            ],
            [xg.real, xg.imag],
            method="hybr",
            tol=1e-14,
        )
        xg = sol.x[0] + 1j * sol.x[1]
        M, det_val = gk_ad_matrix_and_det(xg, k, beta_e, tau)
        max_res = max(max_res, abs(det_val))
        _, _, Vh = np.linalg.svd(M)
        v = Vh[-1].conj()
        v = v / v[0]
        xi_arr[i] = xg
        dn_arr[i] = -v[0]
        bp_arr[i] = -1j * (tau * k / (2.0 * xg)) * v[1]
        bz_arr[i] = v[2]
    return xi_arr, dn_arr, bp_arr, bz_arr, max_res


def count_gk_zeros_wedge(kr_e, beta_e=0.4, tau=1.0, max_damp_ratio=0.5,
                         r_min=1e-3, r_max=20.0, n_seg=400):
    """Argument-Principle zero count of pole-free D_GK(xi_e) in the
    weakly-damped wedge arg(xi_e) in [-arctan(max_damp_ratio), pi/2 - 0.01]."""
    th1 = -np.arctan(max_damp_ratio)
    th2 = 0.5 * np.pi - 0.01
    r1 = np.geomspace(r_min, r_max, n_seg)
    th_arc = np.linspace(th1, th2, n_seg)
    z_contour = np.concatenate([
        r1[:-1] * np.exp(1j * th1),
        r_max * np.exp(1j * th_arc[:-1]),
        r1[:0:-1] * np.exp(1j * th2),
        r_min * np.exp(1j * th_arc[::-1]),
    ])
    vals = np.array([gk_ad_matrix_and_det(z, kr_e, beta_e, tau)[1] for z in z_contour])
    dphi = np.angle(vals[1:] / vals[:-1])
    return float(np.sum(dphi) / (2.0 * np.pi))


def stix_K(omega, k_perp, k_par, beta_e=0.4, tau=1.0, mi_me=MI_ME,
           vthe_over_c=0.01, N_harm=15):
    """Non-relativistic hot-plasma Vlasov-Maxwell dielectric tensor
    for isotropic Maxwellian protons + electrons.
    Units: omega / Omega_e, k * rho_e."""
    wpe2 = beta_e / (vthe_over_c**2)
    species = [
        (-1.0, wpe2, 1.0, 1.0, 1.0),
        (+1.0, wpe2 / mi_me, 1.0 / mi_me, np.sqrt(tau / mi_me), np.sqrt(tau * mi_me)),
    ]
    K = np.eye(3, dtype=complex)
    for eps_s, wps2, Oms, vts, rhos in species:
        oc = eps_s * Oms
        lam = 0.5 * (k_perp * rhos)**2
        if lam < 50.0:
            z0 = omega / (k_par * vts)
            ns = np.arange(-N_harm, N_harm + 1)
            In = ive(ns, lam)
            Inp = 0.5 * (ive(ns - 1, lam) + ive(ns + 1, lam))
            zn = (omega + ns * oc) / (k_par * vts)
            Zn = Z_func(zn)
            one_p_zZ = 1.0 + zn * Zn
            if lam > 1e-12:
                txx = np.sum((ns**2 / lam) * In * Zn)
                txz = -eps_s * np.sqrt(2.0 / lam) * np.sum(ns * In * one_p_zZ)
            else:
                txx = 0.5 * (Z_func((omega + oc) / (k_par * vts)) + Z_func((omega - oc) / (k_par * vts)))
                txz = 0.0
            tyy = txx + 2.0 * lam * np.sum((In - Inp) * Zn)
            txy = 1j * np.sum(ns * (In - Inp) * Zn)
            tyz = 1j * eps_s * np.sqrt(2.0 * lam) * np.sum((In - Inp) * one_p_zZ)
            tzz = 2.0 * np.sum(zn * In * one_p_zZ)
            pref = (wps2 / omega**2) * z0
            K[0, 0] += pref * txx
            K[1, 1] += pref * tyy
            K[0, 1] += pref * txy
            K[1, 0] -= pref * txy
            K[0, 2] += pref * txz
            K[2, 0] += pref * txz
            K[1, 2] += pref * tyz
            K[2, 1] -= pref * tyz
            K[2, 2] += pref * tzz
        else:
            kmag = np.hypot(k_perp, k_par)
            zk = omega / (kmag * vts)
            Zzk = Z_func(zk)
            chi_L = (2.0 * wps2 / (kmag**2 * vts**2)) * (1.0 + zk * Zzk)
            chi_T = (wps2 / omega**2) * (zk * Zzk)
            khat = np.array([k_perp / kmag, 0.0, k_par / kmag])
            P_L = np.outer(khat, khat)
            K += chi_L * P_L + chi_T * (np.eye(3) - P_L)
    return K


def vm_D(omega, k_perp, k_par, **kw):
    K = stix_K(omega, k_perp, k_par, **kw)
    vc = kw.get("vthe_over_c", 0.01)
    nx = k_perp / (omega * vc)
    nz = k_par / (omega * vc)
    n2 = nx**2 + nz**2
    return np.array([[-nz**2, 0.0, nx * nz], [0.0, -n2, 0.0], [nx * nz, 0.0, -nx**2]], dtype=complex) + K


def vm_det_scaled(omega, k_perp, k_par, **kw):
    if not (np.isfinite(omega.real) and np.isfinite(omega.imag)) or abs(omega) < 1e-12:
        return 1e10 + 1e10j
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        D = vm_D(omega, k_perp, k_par, **kw)
        if not np.all(np.isfinite(D)):
            return 1e10 + 1e10j
        nrm = np.linalg.norm(D, "fro")
        if not np.isfinite(nrm) or nrm == 0.0:
            return 1e10 + 1e10j
        val = np.linalg.det(D / nrm)
    return val if np.isfinite(val) else (1e10 + 1e10j)


def stix_K_bimax(omega, k_perp, k_par, beta_par_e=0.4, tau_par=1.0,
                 elec_comps=None, mi_me=MI_ME, vthe_over_c=0.01, N_harm=25):
    """Non-relativistic bi-Maxwellian multi-component hot-plasma dielectric tensor
    (Stix 1992, Ch. 10 Eq. 56).
    Units: omega / Omega_e, k * rho_ref where rho_ref = v_th_ref / Omega_e,
    beta_par_e = 8 pi n_0 T_ref / B_0^2.
    elec_comps: list of (f_s, T_par_s/T_ref, T_perp_s/T_ref)."""
    if elec_comps is None:
        elec_comps = [(1.0, 1.0, 1.0)]
    wpe2_tot = beta_par_e / (vthe_over_c**2)
    species = []
    for f_s, tpar, tperp in elec_comps:
        vpar, vperp = np.sqrt(tpar), np.sqrt(tperp)
        species.append((-1.0, f_s * wpe2_tot, 1.0, vpar, vperp, vperp, tperp / tpar))
    vti = np.sqrt(tau_par / mi_me)
    rhoi = np.sqrt(tau_par * mi_me)
    species.append((+1.0, wpe2_tot / mi_me, 1.0 / mi_me, vti, vti, rhoi, 1.0))

    K = np.eye(3, dtype=complex)
    for eps_s, wps2, Oms, vpar, vperp, rhoperp, As in species:
        oc = eps_s * Oms
        lam = 0.5 * (k_perp * rhoperp)**2
        if lam < 50.0:
            ns = np.arange(-N_harm, N_harm + 1)
            In = ive(ns, lam)
            Inp = 0.5 * (ive(ns - 1, lam) + ive(ns + 1, lam))
            zn = (omega + ns * oc) / (k_par * vpar)
            Zn = Z_func(zn)
            An = (As - 1.0) * (1.0 + zn * Zn) + (omega / (k_par * vpar)) * Zn
            Bn_over_kpar = ((As * omega + (As - 1.0) * ns * oc) / (k_par * vpar)) * (1.0 + zn * Zn)
            if lam > 1e-12:
                txx = np.sum((ns**2 / lam) * In * An)
                txz = -eps_s * np.sqrt(2.0 / lam) * (vpar / vperp) * np.sum(ns * In * Bn_over_kpar)
            else:
                z_p, z_m = (omega + oc) / (k_par * vpar), (omega - oc) / (k_par * vpar)
                txx = 0.5 * (
                    ((As - 1.0) * (1.0 + z_p * Z_func(z_p)) + (omega / (k_par * vpar)) * Z_func(z_p))
                    + ((As - 1.0) * (1.0 + z_m * Z_func(z_m)) + (omega / (k_par * vpar)) * Z_func(z_m))
                )
                txz = 0.0
            tyy = txx + 2.0 * lam * np.sum((In - Inp) * An)
            txy = 1j * np.sum(ns * (In - Inp) * An)
            tyz = 1j * eps_s * np.sqrt(2.0 * lam) * (vpar / vperp) * np.sum((In - Inp) * Bn_over_kpar)
            tzz = 2.0 * (vpar / vperp)**2 * np.sum(zn * In * Bn_over_kpar)
            pref = wps2 / omega**2
            K[0, 0] += pref * txx
            K[1, 1] += pref * tyy
            K[0, 1] += pref * txy
            K[1, 0] -= pref * txy
            K[0, 2] += pref * txz
            K[2, 0] += pref * txz
            K[1, 2] += pref * tyz
            K[2, 1] -= pref * tyz
            K[2, 2] += pref * tzz
        else:
            kmag = np.hypot(k_perp, k_par)
            zk = omega / (kmag * vpar)
            Zzk = Z_func(zk)
            chi_L = (2.0 * wps2 / (kmag**2 * vpar**2)) * (1.0 + zk * Zzk)
            chi_T = (wps2 / omega**2) * (zk * Zzk)
            khat = np.array([k_perp / kmag, 0.0, k_par / kmag])
            P_L = np.outer(khat, khat)
            K += chi_L * P_L + chi_T * (np.eye(3) - P_L)
    return K


def vm_det_bimax(omega, k_perp, k_par, **kw):
    if not (np.isfinite(omega.real) and np.isfinite(omega.imag)) or abs(omega) < 1e-12:
        return 1e10 + 1e10j
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        K = stix_K_bimax(omega, k_perp, k_par, **kw)
        vc = kw.get("vthe_over_c", 0.01)
        nx, nz = k_perp / (omega * vc), k_par / (omega * vc)
        n2 = nx**2 + nz**2
        D = np.array([[-nz**2, 0.0, nx * nz], [0.0, -n2, 0.0], [nx * nz, 0.0, -nx**2]], dtype=complex) + K
        if not np.all(np.isfinite(D)):
            return 1e10 + 1e10j
        nrm = np.linalg.norm(D, "fro")
        val = np.linalg.det(D / nrm)
    return val if np.isfinite(val) else (1e10 + 1e10j)


def gk_bimax_det(xi_e, k_ref, beta_ref=0.4, tau_ref=1.0, elec_comps=None):
    """Multi-component bi-Maxwellian adiabatic-ion gyrokinetic pole-free determinant
    (multiplied by xi_e^2), incorporating FLR parallel-Ampere firehose anisotropy.
    elec_comps: [(f_s, T_par_s/T_ref, T_perp_s/T_ref)]."""
    if elec_comps is None:
        elec_comps = [(1.0, 1.0, 1.0)]
    m00 = 1.0 / tau_ref
    m01 = 0.0 + 0.0j
    m02 = 0.0 + 0.0j
    m12 = 0.0 + 0.0j
    m22 = -2.0 / beta_ref
    amp_coeff = 0.5 * k_ref**2 / beta_ref
    for f_s, tpar, tperp in elec_comps:
        As = tperp / tpar
        a_s = 0.5 * k_ref**2 * tperp
        g0, g1 = Gamma0(a_s), Gamma1(a_s)
        xi_s = xi_e / np.sqrt(tpar)
        xZ = xi_s * Z_func(xi_s)
        m00 += (f_s / tperp) * (1.0 - g0) + (f_s / tpar) * g0 * (1.0 + xZ)
        m01 += -(f_s / tpar) * g0 * (1.0 + xZ)
        m02 += -f_s * g1 * (As * (1.0 + xZ) - 1.0)
        m12 += +f_s * g1 * As * (1.0 + xZ)
        m22 += 2.0 * f_s * tperp * g1 * (As * (1.0 + xZ) - 1.0)
        amp_coeff += 0.5 * f_s * (1.0 - 1.0 / As) * (1.0 - g0)
    M0 = np.array([[m00, m01, m02], [m01, -m01, m12], [m02, m12, m22]], dtype=complex)
    return -amp_coeff * (m00 * m22 - m02**2) + (xi_e**2) * np.linalg.det(M0)


def count_gk_bimax_zeros(k_ref, beta_ref, tau_ref, elec_comps, max_damp_ratio=0.5,
                         r_min=1e-3, r_max=20.0, n_seg=400):
    """Argument-Principle zero count of pole-free multi-component bi-Maxwellian D_GK(xi_e)."""
    th1 = -np.arctan(max_damp_ratio)
    th2 = 0.5 * np.pi - 0.01
    r1 = np.geomspace(r_min, r_max, n_seg)
    th_arc = np.linspace(th1, th2, n_seg)
    z_contour = np.concatenate([
        r1[:-1] * np.exp(1j * th1),
        r_max * np.exp(1j * th_arc[:-1]),
        r1[:0:-1] * np.exp(1j * th2),
        r_min * np.exp(1j * th_arc[::-1]),
    ])
    vals = np.array([gk_bimax_det(z, k_ref, beta_ref, tau_ref, elec_comps) for z in z_contour])
    return float(np.sum(np.angle(vals[1:] / vals[:-1])) / (2.0 * np.pi))


def stix_K_drifting_bimax(omega, k_perp, k_par, beta_par_e=0.4, tau_par=1.0,
                          elec_comps=None, mi_me=MI_ME, vthe_over_c=0.01, N_harm=20):
    """Non-relativistic drifting bi-Maxwellian hot-plasma dielectric tensor via
    Galilean susceptibility boost from each species' rest frame
    (Stix 1992, Ch. 10 Eq. 56). elec_comps: [(f_s, tpar_s, tperp_s, vd_s)]."""
    if elec_comps is None:
        elec_comps = [(1.0, 1.0, 1.0, 0.0)]
    wpe2_tot = beta_par_e / (vthe_over_c**2)
    species = []
    for f_s, tpar, tperp, vd in elec_comps:
        vpar, vperp = np.sqrt(tpar), np.sqrt(tperp)
        species.append((-1.0, f_s * wpe2_tot, 1.0, vpar, vperp, vperp, vd, tperp / tpar))
    vti = np.sqrt(tau_par / mi_me)
    rhoi = np.sqrt(tau_par * mi_me)
    species.append((+1.0, wpe2_tot / mi_me, 1.0 / mi_me, vti, vti, rhoi, 0.0, 1.0))

    K = np.eye(3, dtype=complex)
    for eps_s, wps2, Oms, vpar, vperp, rhoperp, vd, As in species:
        oc = eps_s * Oms
        lam = 0.5 * (k_perp * rhoperp)**2
        if lam < 50.0:
            w_eff = omega - k_par * vd
            ns = np.arange(-N_harm, N_harm + 1)
            In = ive(ns, lam)
            Inp = 0.5 * (ive(ns - 1, lam) + ive(ns + 1, lam))
            zn = (w_eff + ns * oc) / (k_par * vpar)
            Zn = Z_func(zn)
            An = (As - 1.0) * (1.0 + zn * Zn) + (w_eff / (k_par * vpar)) * Zn
            Bn_p = ((As * w_eff + (As - 1.0) * ns * oc) / (k_par * vpar)) * (1.0 + zn * Zn)
            if lam > 1e-12:
                txx = np.sum((ns**2 / lam) * In * An)
                txz = -eps_s * np.sqrt(2.0 / lam) * (vpar / vperp) * np.sum(ns * In * Bn_p)
            else:
                z_p, z_m = (w_eff + oc) / (k_par * vpar), (w_eff - oc) / (k_par * vpar)
                txx = 0.5 * (
                    ((As - 1.0) * (1.0 + z_p * Z_func(z_p)) + (w_eff / (k_par * vpar)) * Z_func(z_p))
                    + ((As - 1.0) * (1.0 + z_m * Z_func(z_m)) + (w_eff / (k_par * vpar)) * Z_func(z_m))
                )
                txz = 0.0
            tyy = txx + 2.0 * lam * np.sum((In - Inp) * An)
            txy = 1j * np.sum(ns * (In - Inp) * An)
            tyz = 1j * eps_s * np.sqrt(2.0 * lam) * (vpar / vperp) * np.sum((In - Inp) * Bn_p)
            tzz = 2.0 * (vpar / vperp)**2 * np.sum(zn * In * Bn_p)
            chi_p = (wps2 / (w_eff**2)) * np.array([
                [txx, txy, txz],
                [-txy, tyy, tyz],
                [txz, -tyz, tzz],
            ], dtype=complex)
            G_E = np.array([
                [w_eff / omega, 0.0, k_perp * vd / omega],
                [0.0, w_eff / omega, 0.0],
                [0.0, 0.0, 1.0],
            ], dtype=complex)
            G_J = np.array([
                [1.0, 0.0, 0.0],
                [0.0, 1.0, 0.0],
                [k_perp * vd / w_eff, 0.0, omega / w_eff],
            ], dtype=complex)
            K += (w_eff / omega) * (G_J @ chi_p @ G_E)
        else:
            kmag = np.hypot(k_perp, k_par)
            zk = omega / (kmag * vpar)
            Zzk = Z_func(zk)
            chi_L = (2.0 * wps2 / (kmag**2 * vpar**2)) * (1.0 + zk * Zzk)
            chi_T = (wps2 / omega**2) * (zk * Zzk)
            khat = np.array([k_perp / kmag, 0.0, k_par / kmag])
            P_L = np.outer(khat, khat)
            K += chi_L * P_L + chi_T * (np.eye(3) - P_L)
    return K


def vm_det_drifting(omega, k_perp, k_par, **kw):
    if not (np.isfinite(omega.real) and np.isfinite(omega.imag)) or abs(omega) < 1e-12:
        return 1e10 + 1e10j
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        K = stix_K_drifting_bimax(omega, k_perp, k_par, **kw)
        vc = kw.get("vthe_over_c", 0.01)
        nx, nz = k_perp / (omega * vc), k_par / (omega * vc)
        n2 = nx**2 + nz**2
        D = np.array([[-nz**2, 0.0, nx * nz], [0.0, -n2, 0.0], [nx * nz, 0.0, -nx**2]], dtype=complex) + K
        if not np.all(np.isfinite(D)):
            return 1e10 + 1e10j
        val = np.linalg.det(D / np.linalg.norm(D, "fro"))
    return val if np.isfinite(val) else (1e10 + 1e10j)


def gk_drifting_bimax_M_and_det(xi_e, k_ref, beta_ref=0.4, tau_ref=1.0, elec_comps=None):
    """Multi-component drifting bi-Maxwellian adiabatic-ion gyrokinetic 3x3 matrix
    and pole-free determinant (multiplied by xi_e^2), for zero-net-current equilibria
    sum f_s * vd_s = 0. elec_comps: [(f_s, tpar_s, tperp_s, vd_s)]."""
    if elec_comps is None:
        elec_comps = [(1.0, 1.0, 1.0, 0.0)]
    M = np.zeros((3, 3), dtype=complex)
    M[0, 0] = 1.0 / tau_ref
    M[1, 1] = -0.5 * k_ref**2 / (beta_ref * xi_e**2)
    M[2, 2] = -2.0 / beta_ref
    for f_s, tpar, tperp, vd in elec_comps:
        As = tperp / tpar
        a_s = 0.5 * k_ref**2 * tperp
        g0, g1 = Gamma0(a_s), Gamma1(a_s)
        xi_eff = xi_e - vd
        xi_s = xi_eff / np.sqrt(tpar)
        xZ = xi_s * Z_func(xi_s)
        r00 = (f_s / tperp) * (1.0 - g0) + (f_s / tpar) * g0 * (1.0 + xZ)
        r01 = -(f_s / tpar) * g0 * (1.0 + xZ)
        r02 = -f_s * g1 * (As * (1.0 + xZ) - 1.0)
        r12 = +f_s * g1 * As * (1.0 + xZ)
        r22 = 2.0 * f_s * tperp * g1 * (As * (1.0 + xZ) - 1.0)
        fh = 0.5 * f_s * (1.0 - 1.0 / As) * (1.0 - g0)
        r11 = -r01 - (fh / (xi_eff**2) if fh != 0.0 else 0.0)
        M_rest = np.array([[r00, r01, r02], [r01, r11, r12], [r02, r12, r22]], dtype=complex)
        T_s = np.array([
            [1.0, -vd / xi_e, 0.0],
            [0.0, xi_eff / xi_e, 0.0],
            [0.0, 0.0, 1.0],
        ], dtype=complex)
        M += T_s.T @ M_rest @ T_s
    return M, (xi_e**2) * np.linalg.det(M)


def count_gk_drifting_zeros(k_ref, beta_ref, tau_ref, elec_comps, max_damp_ratio=0.5,
                            r_min=1e-3, r_max=20.0, n_seg=400):
    th1 = -np.arctan(max_damp_ratio)
    th2 = 0.5 * np.pi - 0.01
    r1 = np.geomspace(r_min, r_max, n_seg)
    th_arc = np.linspace(th1, th2, n_seg)
    zc = np.concatenate([
        r1[:-1] * np.exp(1j * th1),
        r_max * np.exp(1j * th_arc[:-1]),
        r1[:0:-1] * np.exp(1j * th2),
        r_min * np.exp(1j * th_arc[::-1]),
    ])
    vals = np.array([gk_drifting_bimax_M_and_det(z, k_ref, beta_ref, tau_ref, elec_comps)[1] for z in zc])
    return float(np.sum(np.angle(vals[1:] / vals[:-1])) / (2.0 * np.pi))


# =============================================================================
# 2. Conditional finite-(k_perp * rho_e) electron-entropy-cascade closures
# =============================================================================

def R_Bn_gibbs(k, beta_e=0.4, tau=1.0, Z_i=1.0, return_coherence=False):
    """Closed-form finite-(k_perp rho_e) magnetic-to-density ratio R_{B/n}
    and magnetic compressibility C_par under the Gibbs free-energy equipartition
    closure (W_eff^{-1})."""
    a = 0.5 * k**2
    g0 = Gamma0(a)
    g1 = Gamma1(a)
    s = 1.0 + Z_i / tau
    b = 2.0 / beta_e
    Delta = (s - g0) * (b + 2.0 * g1) + g1**2
    dn2 = (Z_i / tau)**2 * (g0 * (b + 2.0 * g1) - g1**2) / (s * Delta)
    bz2 = g1 * (2.0 * (s - g0) + g1) / (b * Delta)
    bp2 = g0 / (b * (k**2 / beta_e + g0))
    if return_coherence:
        cov = -(Z_i / tau) * g1 / Delta
        coh2 = cov**2 / (dn2 * bz2)
        return (bp2 + bz2) / dn2, bz2 / bp2, coh2
    return (bp2 + bz2) / dn2, bz2 / bp2


def R_Bn_g_white_noise(k, beta_e=0.4, tau=1.0, Z_i=1.0, r_par=0.5, return_coherence=False):
    """Closed-form finite-(k_perp rho_e) canonical g_e field inversion under
    the 2D velocity-space white-noise closure (c00=G0, c01=G1, c11=2 G1)."""
    a = 0.5 * k**2
    g0 = Gamma0(a)
    g1 = Gamma1(a)
    p11 = 1.0 + Z_i / tau - g0
    p22 = 2.0 / beta_e + 2.0 * g1
    det2 = p11 * p22 + g1**2
    dn2 = (Z_i / tau)**2 * (p22**2 * g0 + 2.0 * g1**3 - 2.0 * p22 * g1**2) / det2**2
    bz2 = (g1**2 * g0 + 2.0 * p11**2 * g1 + 2.0 * g1**2 * p11) / det2**2
    bp2 = (beta_e * k / (k**2 + beta_e * g0))**2 * (r_par * g0)
    if return_coherence:
        cov = -(Z_i / tau) * (p22 * g1 * g0 + (p22 * p11 - g1**2) * g1 - 2.0 * p11 * g1**2) / det2**2
        coh2 = cov**2 / (dn2 * bz2)
        return (bp2 + bz2) / dn2, bz2 / bp2, coh2
    return (bp2 + bz2) / dn2, bz2 / bp2


def R_Bn_g_phase_mixed(k_arr, beta_e=0.4, tau=1.0, Z_i=1.0, r_par=0.5,
                       c_v=1.0, kernel="exp", env="sqrtF0", n_v=360, vmax=6.5,
                       return_coherence=False):
    """Canonical g_e field inversion under the nonlinear phase-mixing closure
    with velocity correlation width l_v = c_v / (k_perp rho_e)."""
    k_arr = np.asarray(k_arr, dtype=float)
    scalar = k_arr.ndim == 0
    k_1d = np.atleast_1d(k_arr)
    k_c = np.geomspace(float(np.min(k_1d)) * 0.95, float(np.max(k_1d)) * 1.05, 80)
    R_c = np.zeros_like(k_c)
    C_c = np.zeros_like(k_c)
    coh_c = np.zeros_like(k_c)

    v = np.linspace(0.0, vmax, n_v)
    dv = v[1] - v[0]
    w = np.ones(n_v) * dv
    w[0] *= 0.5
    w[-1] *= 0.5
    evec = np.exp(-0.5 * v**2) if env == "sqrtF0" else np.exp(-v**2)
    diff = np.abs(v[:, None] - v[None, :])

    for i, k in enumerate(k_c):
        a = 0.5 * k**2
        g0, g1 = Gamma0(a), Gamma1(a)
        K0 = 2.0 * v * jv(0, k * v)
        kv = k * v
        j1x = np.where(kv > 1e-8, jv(1, kv) / np.where(kv > 1e-8, kv, 1.0), 0.5)
        K1 = 4.0 * v**3 * j1x
        lv = c_v / k
        if kernel == "exp":
            Cmat = np.exp(-diff / lv)
        elif kernel == "gauss":
            Cmat = np.exp(-0.5 * (diff / lv)**2)
        elif kernel == "lorentz":
            Cmat = 1.0 / (1.0 + (diff / lv)**2)
        else:
            raise ValueError(kernel)
        wf0 = w * K0 * evec
        wf1 = w * K1 * evec
        c00 = wf0 @ (Cmat @ wf0)
        c11 = wf1 @ (Cmat @ wf1)
        c01 = wf0 @ (Cmat @ wf1)
        p11 = 1.0 + Z_i / tau - g0
        p22 = 2.0 / beta_e + 2.0 * g1
        det2 = p11 * p22 + g1**2
        dn2 = (Z_i / tau)**2 * (p22**2 * c00 + g1**2 * c11 - 2.0 * p22 * g1 * c01) / det2**2
        bz2 = (g1**2 * c00 + p11**2 * c11 + 2.0 * g1 * p11 * c01) / det2**2
        bp2 = (beta_e * k / (k**2 + beta_e * g0))**2 * r_par * c00
        cov = -(Z_i / tau) * (p22 * g1 * c00 + (p22 * p11 - g1**2) * c01 - g1 * p11 * c11) / det2**2
        R_c[i] = (bp2 + bz2) / dn2
        C_c[i] = bz2 / bp2
        coh_c[i] = cov**2 / (dn2 * bz2)

    R_out = np.exp(np.interp(np.log(k_1d), np.log(k_c), np.log(R_c)))
    C_out = np.exp(np.interp(np.log(k_1d), np.log(k_c), np.log(C_c)))
    coh_out = np.exp(np.interp(np.log(k_1d), np.log(k_c), np.log(np.maximum(coh_c, 1e-30))))
    if return_coherence:
        if scalar:
            return float(R_out[0]), float(C_out[0]), float(coh_out[0])
        return R_out, C_out, coh_out
    if scalar:
        return float(R_out[0]), float(C_out[0])
    return R_out, C_out


def R_Bn_gibbs_multicomp(k, comps_iso, beta_e=0.4, tau=1.0, Z_i=1.0):
    """Closed-form finite-(k_perp rho_eff) Gibbs W_eff^-1 closure for isotropic
    multi-component electrons [(f_a, T_a/T_eff)] with sum f_a = 1, sum f_a*th_a = 1."""
    k = np.asarray(k, dtype=float)
    scalar = k.ndim == 0
    k1 = np.atleast_1d(k)
    s_eff = Z_i / tau + sum(f / th for f, th in comps_iso)
    b = 2.0 / beta_e
    G00 = np.zeros_like(k1)
    G01 = np.zeros_like(k1)
    G11 = np.zeros_like(k1)
    Gpar = np.zeros_like(k1)
    for f, th in comps_iso:
        a = 0.5 * k1**2 * th
        g0, g1 = Gamma0(a), Gamma1(a)
        G00 += (f / th) * g0
        G01 += f * g1
        G11 += 2.0 * f * th * g1
        Gpar += f * g0
    detG = G00 * G11 - G01**2
    h00 = s_eff**2 * G11 / detG - s_eff
    h01 = -s_eff * b * G01 / detG
    h11 = b**2 * G00 / detG + b
    detH = h00 * h11 - h01**2
    c_phi = h11 / detH
    c_bz = h00 / detH
    dn2 = (Z_i / tau)**2 * c_phi
    bp2 = Gpar / (b * (k1**2 / beta_e + Gpar))
    R, C = (bp2 + c_bz) / dn2, c_bz / bp2
    if scalar:
        return float(R[0]), float(C[0])
    return R, C


def R_Bn_g_wn_multicomp(k, comps_iso, beta_e=0.4, tau=1.0, Z_i=1.0, r_par=0.5):
    """Closed-form finite-(k_perp rho_eff) canonical-g_e white-noise closure
    for isotropic multi-component electrons [(f_a, T_a/T_eff)]."""
    k = np.asarray(k, dtype=float)
    scalar = k.ndim == 0
    k1 = np.atleast_1d(k)
    s_eff = Z_i / tau + sum(f / th for f, th in comps_iso)
    b = 2.0 / beta_e
    G00 = np.zeros_like(k1)
    G01 = np.zeros_like(k1)
    G11 = np.zeros_like(k1)
    Gpar = np.zeros_like(k1)
    for f, th in comps_iso:
        a = 0.5 * k1**2 * th
        g0, g1 = Gamma0(a), Gamma1(a)
        G00 += (f / th) * g0
        G01 += f * g1
        G11 += 2.0 * f * th * g1
        Gpar += f * g0
    p11 = s_eff - G00
    p22 = b + G11
    det2 = p11 * p22 + G01**2
    dn2 = (Z_i / tau)**2 * (p22**2 * G00 + G01**2 * G11 - 2.0 * p22 * G01**2) / det2**2
    bz2 = (G01**2 * G00 + p11**2 * G11 + 2.0 * G01**2 * p11) / det2**2
    bp2 = (beta_e * k1 / (k1**2 + beta_e * Gpar))**2 * (r_par * Gpar)
    R, C = (bp2 + bz2) / dn2, bz2 / bp2
    if scalar:
        return float(R[0]), float(C[0])
    return R, C


# =============================================================================
# 3. PSP noise-floor and Mondal et al. (2025/2026) fitting protocol
# =============================================================================

def mondal_bi_powerlaw(f, f_b, alpha1, alpha2, s):
    x = f / f_b
    return (x**alpha1) * (0.5 * (1.0 + x**(1.0 / s)))**(s * (alpha2 - alpha1))


def psp_scm_noise(f, f_b, snr_at_fb, f_flat=280.0, f_high=3500.0, include_high=True):
    shape = (f / f_flat)**(-2.0) + 1.0 + ((f / f_high)**2.0 if include_high else 0.0)
    shape_fb = (f_b / f_flat)**(-2.0) + 1.0 + ((f_b / f_high)**2.0 if include_high else 0.0)
    return (shape / shape_fb) / snr_at_fb


def fit_slope_snr_window(f, P_sig, N0, f_min, snr_cut=2.5):
    snr = P_sig / N0
    idx = np.where(f >= f_min)[0]
    valid = []
    for i in idx:
        if snr[i] >= snr_cut:
            valid.append(i)
        else:
            break
    if len(valid) < 10:
        return np.nan, np.nan
    fv = f[valid]
    Pv = P_sig[valid] + N0[valid]
    slope, _ = np.polyfit(np.log10(fv), np.log10(Pv), 1)
    return float(slope), float(fv[-1])


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 78)
    print("VERIFICATION SUITE FOR PC-000756 (SUB-ELECTRON SOLAR-WIND TURBULENCE)")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # SECTION 1: Algebraic identities for GK field inversion, Gibbs W_eff,
    #            and dn_e-dB_par cross-covariance
    # -------------------------------------------------------------------------
    print("\n[1] Algebraic Gyrokinetic Field-Inversion, Gibbs, & Cross-Coherence Identities")
    beta_e_psp, tau_psp, Z_i = 0.4, 1.0, 1.0
    max_gibbs_err = 0.0
    max_coh_err = 0.0
    for k in [0.1, 0.6324555, 1.0, 2.0, 5.0, 15.0]:
        a = 0.5 * k**2
        g0, g1 = Gamma0(a), Gamma1(a)
        s = 1.0 + Z_i / tau_psp
        b = 2.0 / beta_e_psp
        Delta = (s - g0) * (b + 2.0 * g1) + g1**2
        G_even = np.array([[g0, g1], [g1, 2.0 * g1]])
        C_diag = np.diag([-s, -b])
        H_even = C_diag @ np.linalg.inv(G_even) @ C_diag + np.diag([-s, b])
        Cov_num = np.linalg.inv(H_even)
        c_phi = (g0 * (b + 2.0 * g1) - g1**2) / (s * Delta)
        c_bz = g1 * (2.0 * (s - g0) + g1) / (b * Delta)
        c_off = g1 / Delta
        err = max(abs(Cov_num[0, 0] - c_phi), abs(Cov_num[1, 1] - c_bz), abs(Cov_num[0, 1] - c_off))
        max_gibbs_err = max(max_gibbs_err, err)
        assert c_phi > 0 and c_bz > 0 and c_off > 0

        # Verify dn_e-dB_par cross-coherence for both Gibbs and canonical-g_e white-noise
        S_dn = np.diag([-Z_i / tau_psp, 1.0])
        Cov_G_dn = S_dn @ Cov_num @ S_dn.T
        coh2_G_num = Cov_G_dn[0, 1]**2 / (Cov_G_dn[0, 0] * Cov_G_dn[1, 1])
        _, _, coh2_G_ana = R_Bn_gibbs(k, beta_e_psp, tau_psp, Z_i, return_coherence=True)

        A_mat = np.array([[s - g0, g1], [-g1, b + 2.0 * g1]])
        T_gw = np.diag([Z_i / tau_psp, -1.0]) @ np.linalg.inv(A_mat)
        Cov_gw_dn = T_gw @ G_even @ T_gw.T
        coh2_gw_num = Cov_gw_dn[0, 1]**2 / (Cov_gw_dn[0, 0] * Cov_gw_dn[1, 1])
        _, _, coh2_gw_ana = R_Bn_g_white_noise(k, beta_e_psp, tau_psp, Z_i, return_coherence=True)
        max_coh_err = max(max_coh_err, abs(coh2_G_num - coh2_G_ana), abs(coh2_gw_num - coh2_gw_ana))

    assert max_gibbs_err < 1e-14, f"Gibbs identity error too large: {max_gibbs_err}"
    assert max_coh_err < 1e-14, f"Cross-coherence identity error too large: {max_coh_err}"
    print(f"  Closed-form Gibbs W_eff^-1 matrix error: {max_gibbs_err:.2e}; dn-dB_par coherence error: {max_coh_err:.2e}  [PASS]")

    # Verify asymptotic prefactor (k_perp rho_e -> inf): R_{B/n} * k^2 -> (1 + tau/Z)^2 * beta_e^2
    k_asym = 50.0
    R_G_inf, C_G_inf = R_Bn_gibbs(k_asym, beta_e_psp, tau_psp, Z_i)
    R_gw_inf, C_gw_inf = R_Bn_g_white_noise(k_asym, beta_e_psp, tau_psp, Z_i, r_par=0.5)
    pref_asy = (1.0 + tau_psp / Z_i)**2 * beta_e_psp**2  # = 4 * 0.16 = 0.64
    assert abs(R_G_inf * k_asym**2 - pref_asy) / pref_asy < 0.015
    assert abs(R_gw_inf * k_asym**2 - pref_asy) / pref_asy < 0.03
    assert abs(C_G_inf - 1.0) < 0.002 and abs(C_gw_inf - 1.0) < 0.002
    print(f"  Asymptotic k=50: Gibbs k^2*R={R_G_inf*k_asym**2:.5f}, g-wn k^2*R={R_gw_inf*k_asym**2:.5f} "
          f"(limit={pref_asy:.5f}); C_par={C_G_inf:.5f} (limit=1.0)  [PASS]")

    # Verify Hankel-derivative identity M_perp(k) = -(2/k) * d/dp[M_0(p)]|_{p=k}
    # and canonical g_e -> h_e field equations & free-energy identity W_direct == W_h == W_g + W_fields
    s_gl, w_gl = np.polynomial.laguerre.laggauss(80)
    u_gh, w_gh = np.polynomial.hermite.hermgauss(60)
    V_q = np.sqrt(s_gl)[:, None]
    U_q = u_gh[None, :]
    w_F0 = w_gl[:, None] * (w_gh / np.sqrt(np.pi))[None, :]

    k_test = 1.3
    a_t = 0.5 * k_test**2
    g0_t, g1_t = Gamma0(a_t), Gamma1(a_t)
    gt_test = np.sin(2.3 * V_q + 0.7) * (1.0 + 0.8 * U_q) + 1j * np.cos(1.7 * V_q - 0.3 * U_q)
    J0_q = jv(0, k_test * V_q)
    kv_q = k_test * V_q
    K1_q = 2.0 * V_q**2 * np.where(kv_q > 1e-8, jv(1, kv_q) / np.where(kv_q > 1e-8, kv_q, 1.0), 0.5)
    M0_t = np.sum(w_F0 * J0_q * gt_test)
    Mu_t = np.sum(w_F0 * U_q * J0_q * gt_test)
    M1_t = np.sum(w_F0 * K1_q * gt_test)
    dp = 1e-5
    M0_p = np.sum(w_F0 * jv(0, (k_test + dp) * V_q) * gt_test)
    M0_m = np.sum(w_F0 * jv(0, (k_test - dp) * V_q) * gt_test)
    hankel_err = abs(M1_t - (-(2.0 / k_test) * (M0_p - M0_m) / (2.0 * dp)))
    assert hankel_err < 1e-10

    p11_t = 1.0 + Z_i / tau_psp - g0_t
    p22_t = 2.0 / beta_e_psp + 2.0 * g1_t
    phi_t, Bpar_t = np.linalg.solve(np.array([[p11_t, g1_t], [-g1_t, p22_t]], dtype=complex),
                                    np.array([-M0_t, -M1_t], dtype=complex))
    A_t = -2.0 * beta_e_psp * Mu_t / (k_test**2 + beta_e_psp * g0_t)
    Bperp_t = 0.5j * k_test * A_t
    ht_test = gt_test + (-J0_q * phi_t + U_q * J0_q * A_t + K1_q * Bpar_t)
    res_qn = abs((1.0 + Z_i / tau_psp) * phi_t + np.sum(w_F0 * J0_q * ht_test))
    res_ap = abs((k_test**2 / (2.0 * beta_e_psp)) * A_t + np.sum(w_F0 * U_q * J0_q * ht_test))
    res_az = abs(Bpar_t + 0.5 * beta_e_psp * np.sum(w_F0 * K1_q * ht_test))
    W_dir = (
        abs(phi_t)**2 + 2.0 * np.real(phi_t.conj() * np.sum(w_F0 * J0_q * ht_test))
        + np.sum(w_F0 * np.abs(ht_test)**2)
        + (Z_i / tau_psp) * abs(phi_t)**2
        + (2.0 / beta_e_psp) * (abs(Bperp_t)**2 + abs(Bpar_t)**2)
    )
    W_h = (
        np.sum(w_F0 * np.abs(ht_test)**2)
        - (1.0 + Z_i / tau_psp) * abs(phi_t)**2
        + (2.0 / beta_e_psp) * (abs(Bperp_t)**2 + abs(Bpar_t)**2)
    )
    W_g_id = (
        np.sum(w_F0 * np.abs(gt_test)**2)
        + (1.0 + Z_i / tau_psp - g0_t) * abs(phi_t)**2
        - (2.0 / beta_e_psp + 2.0 * g1_t) * abs(Bpar_t)**2
        - (k_test**2 / (2.0 * beta_e_psp) + 0.5 * g0_t) * abs(A_t)**2
        + 2.0 * g1_t * np.real(phi_t.conj() * Bpar_t)
    )
    assert max(res_qn, res_ap, res_az) < 1e-13
    assert max(abs(W_dir - W_h), abs(W_dir - W_g_id)) < 1e-13
    print(f"  Hankel identity error: {hankel_err:.2e}; canonical g_e field-eq residual: {max(res_qn, res_ap, res_az):.2e}; "
          f"W identity err: {max(abs(W_dir - W_h), abs(W_dir - W_g_id)):.2e}  [PASS]")

    # Sub-ion KAW reference (Chen et al. 2013 Eqs. 1-3)
    R_kaw_psp = 0.5 * beta_e_psp * (1.0 + tau_psp) * (1.0 + beta_e_psp * (1.0 + tau_psp))
    C_kaw_psp = (0.5 * beta_e_psp * (1.0 + tau_psp)) / (1.0 + 0.5 * beta_e_psp * (1.0 + tau_psp))
    assert abs(R_kaw_psp - 0.72) < 1e-12
    assert abs(C_kaw_psp - 2.0 / 7.0) < 1e-12
    print(f"  Sub-ion KAW (beta_e=0.4, tau=1): R_Bn={R_kaw_psp:.4f} (1/R={1/R_kaw_psp:.4f}), C_par={C_kaw_psp:.4f}  [PASS]")

    # -------------------------------------------------------------------------
    # SECTION 2: Linear Collisionless Gyrokinetic Dispersion, Argument-Principle
    #            Zero Count, 2-Species Ion Check, Asymptotic Root, & Phase Map
    # -------------------------------------------------------------------------
    print("\n[2] Linear Collisionless Gyrokinetic Dispersion & Free-Mode Overdamping")
    k_gk = np.unique(np.concatenate([
        np.geomspace(0.05, 100.0, 320),
        [np.sqrt(beta_e_psp), 1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 25.0, 100.0],
    ]))
    xi_gk, dn_gk, bp_gk, bz_gk, max_det_res = solve_gk_kaw_branch(k_gk, beta_e_psp, tau_psp)
    assert max_det_res < 1e-11, f"GK determinant residual too large: {max_det_res}"
    damp_gk = -xi_gk.imag / xi_gk.real
    R_lin_gk = (np.abs(bp_gk)**2 + np.abs(bz_gk)**2) / np.abs(dn_gk)**2
    R_lin_norm = (1.0 / R_lin_gk) * R_kaw_psp
    C_lin = np.abs(bz_gk)**2 / np.abs(bp_gk)**2

    i_de1 = np.argmin(np.abs(k_gk - np.sqrt(beta_e_psp)))
    i_re1 = np.argmin(np.abs(k_gk - 1.0))
    i_re2 = np.argmin(np.abs(k_gk - 2.0))
    i_re3 = np.argmin(np.abs(k_gk - 3.0))
    i_re5 = np.argmin(np.abs(k_gk - 5.0))
    i_re10 = np.argmin(np.abs(k_gk - 10.0))
    i_re100 = len(k_gk) - 1

    k_cross1 = float(np.interp(1.0, damp_gk, k_gk))
    assert 1.88 < k_cross1 < 1.96
    print(f"  PSP (beta_e=0.4, tau=1) KAW root (max |det|={max_det_res:.1e}):")
    for lbl, idx in [("k_de=1 (k_re=0.63)", i_de1), ("k_re=1.0", i_re1), ("k_re=2.0", i_re2),
                     ("k_re=3.0", i_re3), ("k_re=5.0", i_re5), ("k_re=10.0", i_re10), ("k_re=100", i_re100)]:
        print(f"    {lbl:<20}: xi={xi_gk[idx].real:.4f}{xi_gk[idx].imag:+.4f}i | "
              f"-g/w={damp_gk[idx]:.4f} | (dn/dB)^2_n={R_lin_norm[idx]:.3f} | C_par={C_lin[idx]:.4f}")
    print(f"    Overdamping crossing (-gamma/omega_r = 1) at k_perp*rho_e = {k_cross1:.3f}")

    # Verify asymptotic formula at k_perp rho_e = 100
    K100 = (1.0 + tau_psp) / (tau_psp * Gamma0(0.5 * 100.0**2))
    L100 = np.log((1.0 + tau_psp) / (2.0 * tau_psp) * 100.0)
    y_a = np.sqrt(L100 - 0.5 * np.log(L100))
    x_a = (0.5 * np.pi + np.arctan(y_a / (0.5 * np.pi / y_a))) / (2.0 * y_a)
    y_a = np.sqrt(np.log((K100 - 1.0) / (2.0 * np.sqrt(np.pi) * np.hypot(x_a, y_a))) + x_a**2)
    x_a = (0.5 * np.pi + np.arctan(y_a / x_a)) / (2.0 * y_a)
    asy_err100 = abs(xi_gk[i_re100] - (x_a - 1j * y_a)) / abs(xi_gk[i_re100])
    assert asy_err100 < 0.01
    print(f"    Asymptotic A(xi_e)=0 formula at k_re=100: {x_a:.4f}{-y_a:+.4f}i (rel err={asy_err100:.2e})  [PASS]")

    # Argument-Principle zero count for free linear modes
    w03_03 = count_gk_zeros_wedge(0.3, beta_e_psp, tau_psp, 0.3)
    w03_de = count_gk_zeros_wedge(np.sqrt(beta_e_psp), beta_e_psp, tau_psp, 0.3)
    w05_re1 = count_gk_zeros_wedge(1.0, beta_e_psp, tau_psp, 0.5)
    w05_re3 = count_gk_zeros_wedge(3.0, beta_e_psp, tau_psp, 0.5)
    w05_re10 = count_gk_zeros_wedge(10.0, beta_e_psp, tau_psp, 0.5)
    w07_re15 = count_gk_zeros_wedge(1.5, beta_e_psp, tau_psp, 0.7)
    w07_re5 = count_gk_zeros_wedge(5.0, beta_e_psp, tau_psp, 0.7)
    assert abs(w03_03 - 1.0) < 0.02
    assert all(abs(w) < 0.02 for w in [w03_de, w05_re1, w05_re3, w05_re10, w07_re15, w07_re5])
    print(f"  Argument-principle zero count: N(-g/w<0.3, k=0.3)={w03_03:.2f}; "
          f"N(-g/w<0.3, k_de=1)={w03_de:.2f}; N(-g/w<0.5, k=1,3,10)=({w05_re1:.2f},{w05_re3:.2f},{w05_re10:.2f}); "
          f"N(-g/w<0.7, k=1.5,5)=({w07_re15:.2f},{w07_re5:.2f})  [PASS]")

    # Adiabatic-ion GK vs full two-species GK for k_perp rho_e in [0.6, 1.75]
    k_2sp_grid = np.geomspace(0.1, 1.75, 25)
    xi_ad_2s, _, _, _, _ = solve_gk_kaw_branch(k_2sp_grid, beta_e_psp, tau_psp)
    wg2 = xi_ad_2s[0] * np.sqrt(beta_e_psp * MI_ME)
    max_2sp_diff = 0.0
    for j, kr in enumerate(k_2sp_grid):
        sol2 = root(
            lambda xy: [
                gk_2sp_det(xy[0] + 1j * xy[1], kr, beta_e_psp * tau_psp, tau_psp, MI_ME).real,
                gk_2sp_det(xy[0] + 1j * xy[1], kr, beta_e_psp * tau_psp, tau_psp, MI_ME).imag,
            ],
            [wg2.real, wg2.imag],
            method="hybr",
            tol=1e-13,
        )
        wg2 = sol2.x[0] + 1j * sol2.x[1]
        xi_2s = wg2 / np.sqrt(beta_e_psp * MI_ME)
        if kr >= 0.6:
            max_2sp_diff = max(max_2sp_diff, abs(xi_2s - xi_ad_2s[j]) / abs(xi_ad_2s[j]))
    assert max_2sp_diff < 0.005
    print(f"  Adiabatic-ion vs 2-species GK max rel diff (k_re in [0.6, 1.75]): {max_2sp_diff:.2e}  [PASS]")

    # (beta_e, tau) Phase Diagram & Howes et al. (2008) free-KAW flux survival
    print("\n  (beta_e, tau) Phase Diagram & Howes (2008) Free-KAW Flux Survival (C_1^(3/2)*C_2 = 2 & 6):")
    k_ph_base = np.geomspace(0.02, 5.0, 140)
    regimes = [
        ("PSP mean (Mondal+25)", 0.40, 1.0),
        ("PSP Fig 4c mean", 0.33, 1.0),
        ("PSP low-beta_e", 0.20, 1.0),
        ("PSP high-beta_e", 0.60, 1.0),
        ("1 AU solar wind", 1.00, 1.0),
        ("Low-b, tau=1", 0.05, 1.0),
        ("Very low-b, tau=1", 0.01, 1.0),
        ("Corona (low-b,hi-tau)", 0.02, 5.0),
        ("Magnetosheath (CB17)", 0.04, 10.0),
    ]
    psp_surv1_c2 = psp_surv3_c2 = psp_surv1_c6 = psp_surv3_c6 = None
    for name, be, ta in regimes:
        k_ph = np.unique(np.concatenate([k_ph_base, [np.sqrt(be), 1.0, 3.0]]))
        dlnk_ph = np.diff(np.log(k_ph))
        xi_p, _, _, _, _ = solve_gk_kaw_branch(k_ph, be, ta)
        dr = -xi_p.imag / xi_p.real
        cum = np.concatenate([[0.0], np.cumsum(0.5 * (dr[:-1] + dr[1:]) * dlnk_ph)])
        j_de1 = np.argmin(np.abs(k_ph - np.sqrt(be)))
        j_re1 = np.argmin(np.abs(k_ph - 1.0))
        j_re3 = np.argmin(np.abs(k_ph - 3.0))
        xi_amgm = 1.0 / (np.sqrt(be) + np.sqrt(be + 2.0 / ta))
        s1_c2, s3_c2 = np.exp(-4.0 * cum[j_re1]), np.exp(-4.0 * cum[j_re3])
        s1_c6, s3_c6 = np.exp(-12.0 * cum[j_re1]), np.exp(-12.0 * cum[j_re3])
        if name.startswith("PSP mean"):
            psp_surv1_c2, psp_surv3_c2, psp_surv1_c6, psp_surv3_c6 = s1_c2, s3_c2, s1_c6, s3_c6
        print(f"    {name:<22} (b_e={be:4.2f}, tau={ta:4.1f}): xi_AMGM={xi_amgm:.3f}, "
              f"-g/w(de=1,re=1,re=3)=({dr[j_de1]:.3f},{dr[j_re1]:.3f},{dr[j_re3]:.3f}), "
              f"surv[C=2](re=1,3)=({s1_c2:.2e},{s3_c2:.2e})")
    assert psp_surv1_c2 < 0.05 and psp_surv3_c2 < 1e-3
    assert psp_surv1_c6 < 2e-4 and psp_surv3_c6 < 1e-9
    print(f"  PSP fiducial C=6 survival: re=1 -> {psp_surv1_c6:.2e}, re=3 -> {psp_surv3_c6:.2e}  [PASS]")

    # -------------------------------------------------------------------------
    # SECTION 3: Full Hot-Plasma Stix Vlasov-Maxwell Benchmark & Mode Audit
    # -------------------------------------------------------------------------
    print("\n[3] Full Hot-Plasma Vlasov-Maxwell Benchmark, Whistler & Bernstein Audit")
    xg1 = xi_gk[i_re1]
    k_re1_val = k_gk[i_re1]
    rel_diffs = []
    for th_deg in [89.9, 89.99, 89.999]:
        kz = k_re1_val / np.tan(np.deg2rad(th_deg))
        wg = xg1 * kz
        sol_vm = root(
            lambda xy: [
                vm_det_scaled(xy[0] + 1j * xy[1], k_re1_val, kz, beta_e=beta_e_psp, tau=tau_psp, vthe_over_c=0.01, N_harm=15).real,
                vm_det_scaled(xy[0] + 1j * xy[1], k_re1_val, kz, beta_e=beta_e_psp, tau=tau_psp, vthe_over_c=0.01, N_harm=15).imag,
            ],
            [wg.real, wg.imag],
            method="hybr",
            tol=1e-14,
        )
        xi_vm = (sol_vm.x[0] + 1j * sol_vm.x[1]) / kz
        rel_diffs.append(abs(xi_vm - xg1) / abs(xg1))
    assert rel_diffs[-1] < 5e-4
    print(f"  VM vs GK convergence at k_re=1 (theta=89.9, 89.99, 89.999 deg): "
          f"rel_diff = ({rel_diffs[0]:.2e}, {rel_diffs[1]:.2e}, {rel_diffs[2]:.2e})  [PASS]")

    # Whistler damping scan across theta in [1, 87] deg at beta_e=0.4, tau=1
    thetas = [1.0, 20.0, 40.0, 60.0, 70.0, 75.0, 80.0, 83.0, 85.0, 87.0]
    k_targets = [1.0, 1.5, 2.0, 2.5]
    min_wh = {kt: (1e9, None, None) for kt in k_targets}
    for th_deg in thetas:
        th = np.deg2rad(th_deg)
        ks_w = np.geomspace(0.15, 2.5, 50)
        kd0 = ks_w[0] / np.sqrt(beta_e_psp)
        wg = (kd0**2 * np.cos(th)) / (1.0 + kd0**2) * (1.0 - 0.005j)
        for ktot in ks_w:
            kp, kz = ktot * np.sin(th), ktot * np.cos(th)
            sol_w = root(
                lambda xy: [
                    vm_det_scaled(xy[0] + 1j * xy[1], kp, kz, beta_e=beta_e_psp, tau=tau_psp, vthe_over_c=0.01, N_harm=20).real,
                    vm_det_scaled(xy[0] + 1j * xy[1], kp, kz, beta_e=beta_e_psp, tau=tau_psp, vthe_over_c=0.01, N_harm=20).imag,
                ],
                [wg.real, wg.imag],
                method="hybr",
                tol=1e-12,
            )
            w = sol_w.x[0] + 1j * sol_w.x[1]
            res_w = abs(vm_det_scaled(w, kp, kz, beta_e=beta_e_psp, tau=tau_psp, vthe_over_c=0.01, N_harm=20))
            if res_w < 1e-8 and w.real > 0.005 and -w.imag / w.real < 5.0:
                wg = w
                for kt in k_targets:
                    if abs(ktot - kt) / kt < 0.03:
                        dr = -w.imag / w.real
                        D = vm_D(w, kp, kz, beta_e=beta_e_psp, tau=tau_psp, vthe_over_c=0.01, N_harm=20)
                        _, _, Vh = np.linalg.svd(D)
                        E = Vh[-1].conj()
                        kvec = np.array([kp, 0.0, kz])
                        Ke = stix_K(w, kp, kz, beta_e=beta_e_psp, tau=tau_psp, mi_me=1e30, vthe_over_c=0.01, N_harm=20) - np.eye(3)
                        dne_dB = (w * 0.01**2 / beta_e_psp) * (kvec @ (Ke @ E)) / np.linalg.norm(np.cross(kvec, E))
                        nB_n = abs(dne_dB)**2 * R_kaw_psp
                        if dr < min_wh[kt][0] and nB_n < 0.5:
                            min_wh[kt] = (dr, th_deg, nB_n)
            elif res_w > 1e-3:
                break
    for kt in k_targets:
        dr, thb, nb = min_wh[kt]
        print(f"  Whistler min(-g/w) at k*rho_e={kt:.1f}: {dr:.3f} (theta={thb:.0f} deg), (dn/dB)^2_n={nb:.4f}")
    assert min_wh[1.0][0] > 0.28 and min_wh[1.5][0] > 0.48 and min_wh[2.0][0] > 0.62 and min_wh[2.5][0] > 0.75
    assert all(min_wh[kt][2] < 0.07 for kt in k_targets)

    # Electron Bernstein n=1 mode at theta=89.9 deg, k_perp rho_e = 1.0, 2.0, 3.0
    th_eb = np.deg2rad(89.9)
    wg_eb = 1.71 - 1e-4j
    for kr in [1.0, 2.0, 3.0]:
        kp, kz = kr * np.sin(th_eb), kr * np.cos(th_eb)
        sol_eb = root(
            lambda xy: [
                vm_det_scaled(xy[0] + 1j * xy[1], kp, kz, beta_e=beta_e_psp, tau=tau_psp, vthe_over_c=0.01, N_harm=15).real,
                vm_det_scaled(xy[0] + 1j * xy[1], kp, kz, beta_e=beta_e_psp, tau=tau_psp, vthe_over_c=0.01, N_harm=15).imag,
            ],
            [wg_eb.real, wg_eb.imag],
            method="hybr",
            tol=1e-13,
        )
        w = sol_eb.x[0] + 1j * sol_eb.x[1]
        wg_eb = w
        D = vm_D(w, kp, kz, beta_e=beta_e_psp, tau=tau_psp, vthe_over_c=0.01, N_harm=15)
        _, _, Vh = np.linalg.svd(D)
        E = Vh[-1].conj()
        kvec = np.array([kp, 0.0, kz])
        Ke = stix_K(w, kp, kz, beta_e=beta_e_psp, tau=tau_psp, mi_me=1e30, vthe_over_c=0.01, N_harm=15) - np.eye(3)
        dne_dB = (w * 0.01**2 / beta_e_psp) * (kvec @ (Ke @ E)) / np.linalg.norm(np.cross(kvec, E))
        nB_eb = abs(dne_dB)**2 * R_kaw_psp
        assert w.real > 1.0 and nB_eb < 1e-3
        print(f"  Electron Bernstein (n=1, k_re={kr:.1f}): w/Omega_e={w.real:.4f}, (dn/dB)^2_n={nB_eb:.2e}, w/(k_perp V_rl)~{w.real/(kp*0.1):.1f}")

    # -------------------------------------------------------------------------
    # SECTION 4: Conditional Finite-(k_perp * rho_e) EEC Closures,
    #            Closure-to-Closure Spread, C_par, & Cross-Coherence
    # -------------------------------------------------------------------------
    print("\n[4] Conditional Finite-(k_perp rho_e) EEC Closures & Closure-Spread Audit")
    ks_loc = np.geomspace(0.4, 50.0, 450)
    RG_loc, CG_loc, cohG_loc = R_Bn_gibbs(ks_loc, beta_e_psp, tau_psp, return_coherence=True)
    Rgw_loc, Cgw_loc, cohgw_loc = R_Bn_g_white_noise(ks_loc, beta_e_psp, tau_psp, return_coherence=True)
    Rgp_loc, Cgp_loc, cohgp_loc = R_Bn_g_phase_mixed(ks_loc, beta_e_psp, tau_psp, kernel="exp", c_v=1.0, return_coherence=True)
    Rlin_loc = np.exp(np.interp(np.log(ks_loc), np.log(k_gk), np.log(R_lin_gk)))
    Clin_loc = np.exp(np.interp(np.log(ks_loc), np.log(k_gk), np.log(C_lin)))

    da_G = np.gradient(np.log(RG_loc), np.log(ks_loc))
    da_gw = np.gradient(np.log(Rgw_loc), np.log(ks_loc))
    da_gp = np.gradient(np.log(Rgp_loc), np.log(ks_loc))
    da_lin = np.gradient(np.log(Rlin_loc), np.log(ks_loc))

    print(f"  {'k_rhoe':>6} {'k_de':>5} | {'da(G)':>6} {'C(G)':>5} | {'da(gw)':>6} {'C(gw)':>5} | "
          f"{'da(gp)':>6} {'C(gp)':>5} | {'da(KAW)':>7} {'C(KAW)':>6} | {'max/min R':>9}")
    lnk_loc = np.log(ks_loc)
    for kt in [np.sqrt(beta_e_psp), 1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 25.0]:
        lnkt = np.log(kt)
        daG_k = float(np.interp(lnkt, lnk_loc, da_G))
        dagw_k = float(np.interp(lnkt, lnk_loc, da_gw))
        dagp_k = float(np.interp(lnkt, lnk_loc, da_gp))
        dalin_k = float(np.interp(lnkt, lnk_loc, da_lin))
        CG_k = float(np.interp(lnkt, lnk_loc, CG_loc))
        Cgw_k = float(np.interp(lnkt, lnk_loc, Cgw_loc))
        Cgp_k = float(np.interp(lnkt, lnk_loc, Cgp_loc))
        Clin_k = float(np.interp(lnkt, lnk_loc, Clin_loc))
        r3 = [float(np.interp(lnkt, lnk_loc, arr)) for arr in (RG_loc, Rgw_loc, Rgp_loc)]
        spread3 = max(r3) / min(r3)
        print(f"  {kt:6.3f} {kt/np.sqrt(beta_e_psp):5.2f} | "
              f"{daG_k:6.3f} {CG_k:5.2f} | {dagw_k:6.3f} {Cgw_k:5.2f} | "
              f"{dagp_k:6.3f} {Cgp_k:5.2f} | {dalin_k:7.3f} {Clin_k:6.4f} | {spread3:8.3f}x")

    # Quantify closure-to-closure spread in the non-asymptotic SNR=50 fit range k_re in [0.632, 2.0]
    mask_fit = (ks_loc >= np.sqrt(beta_e_psp)) & (ks_loc <= 2.0)
    k_fit_win = ks_loc[mask_fit]
    Rgp_g, _ = R_Bn_g_phase_mixed(k_fit_win, beta_e_psp, tau_psp, kernel="gauss", c_v=1.0)
    Rgp_l, _ = R_Bn_g_phase_mixed(k_fit_win, beta_e_psp, tau_psp, kernel="lorentz", c_v=1.0)
    Rgp_05, _ = R_Bn_g_phase_mixed(k_fit_win, beta_e_psp, tau_psp, kernel="exp", c_v=0.5)
    Rgp_20, _ = R_Bn_g_phase_mixed(k_fit_win, beta_e_psp, tau_psp, kernel="exp", c_v=2.0)
    stack3 = np.vstack([RG_loc[mask_fit], Rgw_loc[mask_fit], Rgp_loc[mask_fit]])
    stack7 = np.vstack([stack3, Rgp_g, Rgp_l, Rgp_05, Rgp_20])
    peak_ratio_3 = float(np.max(stack3.max(axis=0) / stack3.min(axis=0)))
    k_peak_3 = float(k_fit_win[np.argmax(stack3.max(axis=0) / stack3.min(axis=0))])
    peak_ratio_7 = float(np.max(stack7.max(axis=0) / stack7.min(axis=0)))
    stack3_norm = stack3 / stack3[:, [0]]
    peak_norm_3 = float(np.max(stack3_norm.max(axis=0) / stack3_norm.min(axis=0)))
    assert 1.90 < peak_ratio_3 < 2.10 and 2.15 < peak_ratio_7 < 2.35 and 1.60 < peak_norm_3 < 1.75
    print(f"  Closure spread over SNR=50 window k_re in [0.63, 2.00]: "
          f"abs R_B/n max/min = {peak_ratio_3:.3f}x (3 closures, peak at k={k_peak_3:.2f}), "
          f"{peak_ratio_7:.3f}x (7 variants); normalized R/R(k_de) max/min = {peak_norm_3:.3f}x  [PASS]")

    # Clean C_par separation at k_perp rho_e = 3.0 & r_par sensitivity
    cpar_sep_G = float(np.interp(np.log(3.0), lnk_loc, CG_loc)) / C_lin[i_re3]
    cpar_sep_gp = float(np.interp(np.log(3.0), lnk_loc, Cgp_loc)) / C_lin[i_re3]
    assert cpar_sep_G > 60.0 and cpar_sep_gp > 130.0
    print(f"  Noise-free C_par separation at k_re=3.0 (EEC / linear KAW): "
          f"Gibbs={cpar_sep_G:.1f}x, phase-mixed={cpar_sep_gp:.1f}x  [PASS]")

    rp_summary = []
    for rp in [0.25, 0.50, 1.00]:
        _, c3_rp = R_Bn_g_white_noise(3.0, beta_e_psp, tau_psp, r_par=rp)
        rp_summary.append(f"r_par={rp:.2f}->C_par(3)={c3_rp:.3f}")
    print(f"  Canonical-g_e r_par sensitivity (non-Maxwellian v_par spread): {', '.join(rp_summary)}")

    # Chord Delta_alpha over k_de in [1, 4] (k_re in [0.632, 2.53])
    k_lo, k_hi_ch = np.sqrt(beta_e_psp), 4.0 * np.sqrt(beta_e_psp)
    da_chord_G = np.log(R_Bn_gibbs(k_hi_ch, beta_e_psp, tau_psp)[0] / R_Bn_gibbs(k_lo, beta_e_psp, tau_psp)[0]) / np.log(k_hi_ch / k_lo)
    da_chord_gw = np.log(R_Bn_g_white_noise(k_hi_ch, beta_e_psp, tau_psp)[0] / R_Bn_g_white_noise(k_lo, beta_e_psp, tau_psp)[0]) / np.log(k_hi_ch / k_lo)
    Rlin_lo = float(np.exp(np.interp(np.log(k_lo), np.log(k_gk), np.log(R_lin_gk))))
    Rlin_hi = float(np.exp(np.interp(np.log(k_hi_ch), np.log(k_gk), np.log(R_lin_gk))))
    da_chord_lin = np.log(Rlin_hi / Rlin_lo) / np.log(k_hi_ch / k_lo)
    sens_vals = []
    for kern, cv in [("exp", 0.5), ("exp", 1.0), ("exp", 2.0), ("gauss", 1.0), ("lorentz", 1.0)]:
        r_lo, _ = R_Bn_g_phase_mixed(k_lo, beta_e_psp, tau_psp, c_v=cv, kernel=kern)
        r_hi, _ = R_Bn_g_phase_mixed(k_hi_ch, beta_e_psp, tau_psp, c_v=cv, kernel=kern)
        sens_vals.append(np.log(r_hi / r_lo) / np.log(k_hi_ch / k_lo))
    assert -1.35 < da_chord_G < -1.10 and -0.95 < da_chord_gw < -0.75 and -0.92 < da_chord_lin < -0.80
    assert all(-1.05 < v < -0.75 for v in sens_vals)
    print(f"  Noise-free chord Delta_alpha over k_de in [1, 4] (k_re in [{k_lo:.2f}, {k_hi_ch:.2f}]):")
    print(f"    Linear GK KAW={da_chord_lin:.3f} | Gibbs={da_chord_G:.3f}, g-wn={da_chord_gw:.3f}, "
          f"g-pm(5 variants)={[round(float(v), 3) for v in sens_vals]}  [PASS]")

    # Cross-coherence gamma^2(dn_e, dB_par) across k_perp*rho_e
    print("  Squared cross-coherence gamma^2(dn_e, dB_par) (coherent linear KAW = 1.000):")
    for kt in [np.sqrt(beta_e_psp), 1.0, 2.0, 3.0, 5.0]:
        lnkt = np.log(kt)
        cG = float(np.interp(lnkt, lnk_loc, cohG_loc))
        cgw = float(np.interp(lnkt, lnk_loc, cohgw_loc))
        cgp = float(np.interp(lnkt, lnk_loc, cohgp_loc))
        print(f"    k_re={kt:5.2f}: Gibbs={cG:.3f}, g-wn={cgw:.3f}, g-pm={cgp:.3f}")
    assert float(np.interp(np.log(3.0), lnk_loc, cohgp_loc)) < 0.10

    # -------------------------------------------------------------------------
    # SECTION 5: Observational Degeneracy at PSP SNR=50 (Mondal et al. 2025/2026)
    #            and Quantitative Degeneracy-Breaking Predictions
    # -------------------------------------------------------------------------
    print("\n[5] PSP SNR=50 Observational Degeneracy Test & Degeneracy-Breaking Predictions")
    f_b = 100.0
    f_lin = np.linspace(10.0, 10000.0, 100000)
    f_log = np.geomspace(10.0, 50000.0, 30000)

    # 5A. Reproduce Mondal et al. Fig. 5a,b,d benchmark
    Pn_m5 = mondal_bi_powerlaw(f_lin, f_b, -8.0 / 3.0, -10.0 / 3.0, 0.2)
    Pb_m5 = mondal_bi_powerlaw(f_lin, f_b, -8.0 / 3.0, -16.0 / 3.0, 0.2)
    sl_m5_n, _ = fit_slope_snr_window(f_lin, Pn_m5, np.full_like(f_lin, 1.0 / 500.0), f_b)
    sl_m5_b, _ = fit_slope_snr_window(f_lin, Pb_m5, psp_scm_noise(f_lin, f_b, 50.0), f_b)
    assert abs(sl_m5_n - (-3.09)) < 0.04
    assert abs(sl_m5_b - (-4.72)) < 0.07
    print(f"  Mondal Fig. 5 benchmark: n(SNR=500,s=0.2)={sl_m5_n:.2f} (pub: -3.09), "
          f"B(SNR=50,s=0.2)={sl_m5_b:.2f} (pub: -4.72)  [PASS]")

    # 5B. Linear GK KAW vs Conditional EEC Closures vs Fluid iKAW at SNR=10, 50, 500
    idx_fb_lin = np.argmin(np.abs(f_lin - f_b))
    # Also compute linear GK KAW branch at beta_e = 0.33
    xi_gk_33, dn_gk_33, bp_gk_33, bz_gk_33, mres_33 = solve_gk_kaw_branch(k_gk, 0.33, tau_psp)
    assert mres_33 < 1e-11
    R_lin_gk_33 = (np.abs(bp_gk_33)**2 + np.abs(bz_gk_33)**2) / np.abs(dn_gk_33)**2
    C_lin_33 = np.abs(bz_gk_33)**2 / np.abs(bp_gk_33)**2

    Pb_ikaw_lin = mondal_bi_powerlaw(f_lin, f_b, -8.0 / 3.0, -11.0 / 3.0, 0.2)
    Pb_ikaw_lin /= Pb_ikaw_lin[idx_fb_lin]

    for be_test, R_lin_ref, C_lin_ref in [(0.40, R_lin_gk, C_lin), (0.33, R_lin_gk_33, C_lin_33)]:
        k_re_lin = np.sqrt(be_test) * (f_lin / f_b)
        R_lin_l = np.exp(np.interp(np.log(k_re_lin), np.log(k_gk), np.log(R_lin_ref)))
        C_lin_l = np.exp(np.interp(np.log(k_re_lin), np.log(k_gk), np.log(C_lin_ref)))
        R_G_l, _ = R_Bn_gibbs(k_re_lin, be_test, tau_psp)
        R_gw_l, _ = R_Bn_g_white_noise(k_re_lin, be_test, tau_psp)
        R_gp_l, _ = R_Bn_g_phase_mixed(k_re_lin, be_test, tau_psp)
        print(f"  Fitted alpha_2,B at beta_e={be_test:.2f} (f_rhoe/f_de={1/np.sqrt(be_test):.2f}), PSP noise (observed: -3.78 +- 0.04):")
        models_5b = [
            ("Linear GK KAW (total B)", R_lin_l),
            ("Linear GK KAW (2c th=90)", R_lin_l * (0.5 + C_lin_l) / (1.0 + C_lin_l)),
            ("Gibbs W_eff^-1 [cond.]", R_G_l),
            ("g_e white-noise [cond.]", R_gw_l),
            ("g_e phase-mixed [cond.]", R_gp_l),
        ]
        for mname, Rl in models_5b:
            Pb_sig = Pn_m5 * (Rl / Rl[idx_fb_lin])
            Pb_sig /= Pb_sig[idx_fb_lin]
            sl10, _ = fit_slope_snr_window(f_lin, Pb_sig, psp_scm_noise(f_lin, f_b, 10.0), f_b)
            sl50, fmax50 = fit_slope_snr_window(f_lin, Pb_sig, psp_scm_noise(f_lin, f_b, 50.0), f_b)
            sl500, fmax500 = fit_slope_snr_window(f_lin, Pb_sig, psp_scm_noise(f_lin, f_b, 500.0), f_b)
            kmax50 = fmax50 / f_b * np.sqrt(be_test)
            kmax500 = fmax500 / f_b * np.sqrt(be_test)
            print(f"    {mname:<25}: SNR=10->{sl10:.2f}, SNR=50->{sl50:.2f} (k_re in [{np.sqrt(be_test):.2f},{kmax50:.2f}]), "
                  f"SNR=500->{sl500:.2f} (k_re<{kmax500:.2f})")
            if mname == "Linear GK KAW (total B)":
                assert -3.85 < sl50 < -3.75, f"Linear KAW SNR=50 slope unexpected: {sl50}"
            if be_test == 0.40 and "Gibbs" in mname:
                assert -4.05 < sl50 < -3.95
            if be_test == 0.40 and "white-noise" in mname:
                assert -3.76 < sl50 < -3.68
            if be_test == 0.40 and "phase-mixed" in mname:
                assert -3.74 < sl50 < -3.65
        if be_test == 0.40:
            sl_ik10, _ = fit_slope_snr_window(f_lin, Pb_ikaw_lin, psp_scm_noise(f_lin, f_b, 10.0), f_b)
            sl_ik50, fmax_ik50 = fit_slope_snr_window(f_lin, Pb_ikaw_lin, psp_scm_noise(f_lin, f_b, 50.0), f_b)
            sl_ik500, fmax_ik500 = fit_slope_snr_window(f_lin, Pb_ikaw_lin, psp_scm_noise(f_lin, f_b, 500.0), f_b)
            assert -3.45 < sl_ik50 < -3.30
            print(f"    {'Fluid iKAW (-11/3)':<25}: SNR=10->{sl_ik10:.2f}, SNR=50->{sl_ik50:.2f} (k_re in [0.63,{fmax_ik50/f_b*np.sqrt(be_test):.2f}]), "
                  f"SNR=500->{sl_ik500:.2f} (k_re<{fmax_ik500/f_b*np.sqrt(be_test):.2f})")

    # 5C. Mondal Fig. 4(c) normalized |dn^2/dB^2| vs f/f_de at beta_e = 0.33 (mean f_rhoe/f_de = 1.74)
    be_4c = 0.33
    f_4c = np.geomspace(50.0, 500.0, 300)
    k_4c = np.sqrt(be_4c) * (f_4c / f_b)
    i_4c_fb = np.argmin(np.abs(f_4c - f_b))
    Pn_4c = mondal_bi_powerlaw(f_4c, f_b, -8.0 / 3.0, -10.0 / 3.0, 0.2)
    Pn_4c /= Pn_4c[i_4c_fb]
    Nn_4c = np.full_like(f_4c, 1.0 / 500.0)
    Nb_4c = psp_scm_noise(f_4c, f_b, 50.0)
    Rlin_4c = np.exp(np.interp(np.log(k_4c), np.log(k_gk), np.log(R_lin_gk_33)))
    Clin_4c = np.exp(np.interp(np.log(k_4c), np.log(k_gk), np.log(C_lin_33)))
    RG_4c, _ = R_Bn_gibbs(k_4c, be_4c, tau_psp)
    Rgw_4c, _ = R_Bn_g_white_noise(k_4c, be_4c, tau_psp)
    Rgp_4c, Cgp_4c = R_Bn_g_phase_mixed(k_4c, be_4c, tau_psp)
    Rprem_4c = mondal_bi_powerlaw(f_4c, f_b, -8.0 / 3.0, -16.0 / 3.0, 0.2) / mondal_bi_powerlaw(f_4c, f_b, -8.0 / 3.0, -10.0 / 3.0, 0.2)
    Rikaw_4c = mondal_bi_powerlaw(f_4c, f_b, -8.0 / 3.0, -11.0 / 3.0, 0.2) / mondal_bi_powerlaw(f_4c, f_b, -8.0 / 3.0, -10.0 / 3.0, 0.2)

    print("\n  Mondal Fig. 4(c) normalized |dn^2/dB^2| at f/f_de = [1.0, 1.74, 2.0, 3.0, 4.0] (beta_e=0.33):")
    print("    Observed mean (Fig. 4c):        [1.00, ~1.18, ~1.28, ~1.75, ~2.25]  (+-1sig at 4.0: [1.8, 3.0])")
    for label, Rarr, clean in [
        ("Premature -16/3 (clean)", Rprem_4c, True),
        ("Linear GK KAW (noisy SNR=50)", Rlin_4c, False),
        ("Linear GK KAW (2c th=90, noisy)", Rlin_4c * (0.5 + Clin_4c) / (1.0 + Clin_4c), False),
        ("Fluid iKAW -11/3 (noisy SNR=50)", Rikaw_4c, False),
        ("Gibbs W_eff^-1 (noisy SNR=50)", RG_4c, False),
        ("g_e white-noise (noisy SNR=50)", Rgw_4c, False),
        ("g_e phase-mixed (noisy SNR=50)", Rgp_4c, False),
        ("g_e phase-mixed (2c th=90)", Rgp_4c * (0.5 + Cgp_4c) / (1.0 + Cgp_4c), False),
    ]:
        Pb_4c = Pn_4c * (Rarr / Rarr[i_4c_fb])
        if clean:
            ratio = Rarr[i_4c_fb] / Rarr
        else:
            ratio = ((Pn_4c + Nn_4c) / (Pb_4c + Nb_4c)) / ((Pn_4c[i_4c_fb] + Nn_4c[i_4c_fb]) / (Pb_4c[i_4c_fb] + Nb_4c[i_4c_fb]))
        pts = [round(float(ratio[np.argmin(np.abs(f_4c / f_b - x))]), 2) for x in [1.0, 1.74, 2.0, 3.0, 4.0]]
        print(f"    {label:<32}: {pts}")
        if label == "Linear GK KAW (noisy SNR=50)":
            assert 1.80 < pts[-1] < 2.05, f"Linear KAW Fig 4c ratio at f/f_de=4 unexpected: {pts[-1]}"
        if label == "Fluid iKAW -11/3 (noisy SNR=50)":
            assert 1.15 < pts[-1] < 1.35
        if label == "Gibbs W_eff^-1 (noisy SNR=50)":
            assert 2.0 < pts[-1] < 2.6
        if label == "g_e phase-mixed (noisy SNR=50)":
            assert 1.6 < pts[-1] < 2.1
    print("  [DEGENERACY CONFIRMED]: Linear GK KAW (-3.79/-3.81, Fig. 4c=1.91) and conditional EEC closures")
    print("    (-3.61..-4.01, Fig. 4c=1.78..2.32) are indistinguishable at SNR=50.  [PASS]")

    # 5D. Degeneracy-Breaking Prediction 1: High-SNR asymptotic fit over k_perp*rho_e >= 3.0
    print("\n  Degeneracy-Breaking Prediction 1: High-SNR fit over k_perp*rho_e >= 3.0 (beta_e=0.4, flat high-f floor):")
    k_hi = np.sqrt(beta_e_psp) * (f_log / f_b)
    i_hi_fb = np.argmin(np.abs(f_log - f_b))
    Pn_hi = mondal_bi_powerlaw(f_log, f_b, -8.0 / 3.0, -10.0 / 3.0, 0.2)
    Rlin_hi = np.exp(np.interp(np.log(k_hi), np.log(k_gk), np.log(R_lin_gk)))
    Clin_hi = np.exp(np.interp(np.log(k_hi), np.log(k_gk), np.log(C_lin)))
    RG_hi, CG_hi = R_Bn_gibbs(k_hi, beta_e_psp, tau_psp)
    Rgw_hi, Cgw_hi = R_Bn_g_white_noise(k_hi, beta_e_psp, tau_psp)
    Rgp_hi, Cgp_hi = R_Bn_g_phase_mixed(k_hi, beta_e_psp, tau_psp)
    f_min_k3 = f_b * 3.0 / np.sqrt(beta_e_psp)

    eec_sl_3e5 = []
    for mname, Rhi in [("Linear GK KAW (log-corr.)", Rlin_hi),
                       ("Gibbs W_eff^-1", RG_hi),
                       ("g_e white-noise", Rgw_hi),
                       ("g_e phase-mixed", Rgp_hi)]:
        Pb_hi = Pn_hi * (Rhi / Rhi[i_hi_fb])
        Pb_hi /= Pb_hi[i_hi_fb]
        sl_1e3, _ = fit_slope_snr_window(f_log, Pb_hi, psp_scm_noise(f_log, f_b, 1e3, include_high=False), f_min_k3)
        sl_1e4, _ = fit_slope_snr_window(f_log, Pb_hi, psp_scm_noise(f_log, f_b, 1e4, include_high=False), f_min_k3)
        sl_1e5, fmax_1e5 = fit_slope_snr_window(f_log, Pb_hi, psp_scm_noise(f_log, f_b, 1e5, include_high=False), f_min_k3)
        sl_3e5, fmax_3e5 = fit_slope_snr_window(f_log, Pb_hi, psp_scm_noise(f_log, f_b, 3e5, include_high=False), f_min_k3)
        sl_1e6, fmax_1e6 = fit_slope_snr_window(f_log, Pb_hi, psp_scm_noise(f_log, f_b, 1e6, include_high=False), f_min_k3)
        if "Linear" in mname:
            assert -4.90 < sl_3e5 < -4.75 and -4.95 < sl_1e6 < -4.82
        else:
            assert sl_1e3 > -4.50 and sl_3e5 < -5.07
            eec_sl_3e5.append(sl_3e5)
        print(f"    {mname:<25}: 1e3->{sl_1e3:.2f}, 1e4->{sl_1e4:.2f}, "
              f"1e5->{sl_1e5:.2f}(k<{fmax_1e5/f_b*np.sqrt(beta_e_psp):.1f}), "
              f"3e5->{sl_3e5:.2f}(k<{fmax_3e5/f_b*np.sqrt(beta_e_psp):.1f}), "
              f"1e6->{sl_1e6:.2f}(k<{fmax_1e6/f_b*np.sqrt(beta_e_psp):.1f})")
    assert max(eec_sl_3e5) - min(eec_sl_3e5) < 0.06
    Pb_ik_hi = mondal_bi_powerlaw(f_log, f_b, -8.0 / 3.0, -11.0 / 3.0, 0.2)
    Pb_ik_hi /= Pb_ik_hi[i_hi_fb]
    sl_ik_3e5, _ = fit_slope_snr_window(f_log, Pb_ik_hi, psp_scm_noise(f_log, f_b, 3e5, include_high=False), f_min_k3)
    assert -3.65 < sl_ik_3e5 < -3.50
    print(f"    {'Fluid iKAW (-11/3)':<25}: 3e5->{sl_ik_3e5:.2f} | EEC closure spread at 3e5 shrinks to {max(eec_sl_3e5)-min(eec_sl_3e5):.2f}  [PASS]")

    # 5E. Degeneracy-Breaking Prediction 2: 3-axis noisy C_par diagnostic (isotropic noise => C_par_noise = 0.5)
    print("\n  Degeneracy-Breaking Prediction 2: 3-axis Noisy C_par (isotropic noise limit = 0.500, beta_e=0.40):")
    for kt in [2.0, 3.0]:
        fk = f_b * kt / np.sqrt(beta_e_psp)
        ik_f = np.argmin(np.abs(f_log - fk))
        print(f"    At k_perp*rho_e = {kt:.1f} (f/f_de = {kt/np.sqrt(beta_e_psp):.2f}):")
        c_lin_check = {}
        c_eec_min = {}
        for mname, Rarr, Carr in [
            ("Linear GK KAW", Rlin_hi, Clin_hi),
            ("Gibbs W_eff^-1", RG_hi, CG_hi),
            ("g_e white-noise", Rgw_hi, Cgw_hi),
            ("g_e phase-mixed", Rgp_hi, Cgp_hi),
        ]:
            Pb_tot = Pn_hi * (Rarr / Rarr[i_hi_fb])
            Pb_tot /= Pb_tot[i_hi_fb]
            P_bz = Pb_tot[ik_f] * Carr[ik_f] / (1.0 + Carr[ik_f])
            P_bp = Pb_tot[ik_f] / (1.0 + Carr[ik_f])
            row = [f"clean={Carr[ik_f]:.3f}"]
            for snr in [50, 200, 500, 1000, 3000]:
                Ntot = psp_scm_noise(fk, f_b, snr, include_high=False)
                Cm = (P_bz + Ntot / 3.0) / (P_bp + 2.0 * Ntot / 3.0)
                row.append(f"SNR{snr}={Cm:.3f}")
                if mname == "Linear GK KAW":
                    c_lin_check[snr] = Cm
                else:
                    c_eec_min[snr] = min(c_eec_min.get(snr, 1e9), Cm)
            print(f"      {mname:<16}: " + ", ".join(row))
        if kt == 2.0:
            assert c_lin_check[200] < 0.10 and c_eec_min[200] > 1.05
        if kt == 3.0:
            assert c_lin_check[500] < 0.10 and c_eec_min[500] > 0.85
            assert c_lin_check[1000] < 0.06 and c_eec_min[1000] > 0.95
    print("    3-axis C_par cleanly separates opposite sides of 0.500 noise baseline by SNR>=200 (k=2) / SNR>=500 (k=3)  [PASS]")

    # 5F. Physical scale-window check at 0.17 AU (k_perp lambda_De = 1)
    v_the_over_c = 0.01  # T_e ~ 25 eV => v_th,e = sqrt(2 T_e/m_e) ~ 2965 km/s => v_th,e/c ~ 0.0099
    k_re_debye = np.sqrt(2.0 * beta_e_psp) / v_the_over_c
    assert 80.0 < k_re_debye < 100.0
    print(f"\n  Physical quasineutrality cutoff (k_perp lambda_De = 1, T_e~25 eV, b_e=0.4): "
          f"k_perp*rho_e = {k_re_debye:.1f}  [PASS]")

    # -------------------------------------------------------------------------
    # SECTION 6: Non-Maxwellian Near-Sun Electron VDF Audit
    #            (Bi-Maxwellian, Core-Halo, & Drifting Core-Halo-Strahl)
    # -------------------------------------------------------------------------
    print("\n[6] Non-Maxwellian Electron VDF Audit (Bi-Maxwellian, Core-Halo & Strahl, Halekas+21)")
    max_fh_err = 0.0
    for As in [0.6, 1.0, 1.4]:
        kz_fh, kp_fh = 1e-5, 1e-7
        vA_fh = 1.0 / np.sqrt(beta_e_psp * MI_ME)
        w_pred = kz_fh * vA_fh * np.sqrt(1.0 + 0.5 * beta_e_psp * (As - 1.0))
        sol_fh = root(
            lambda xy: [
                vm_det_bimax(xy[0] + 1j * xy[1], kp_fh, kz_fh, beta_par_e=beta_e_psp, elec_comps=[(1.0, 1.0, As)]).real,
                vm_det_bimax(xy[0] + 1j * xy[1], kp_fh, kz_fh, beta_par_e=beta_e_psp, elec_comps=[(1.0, 1.0, As)]).imag,
            ],
            [w_pred, -1e-9],
            method="hybr",
            tol=1e-14,
        )
        max_fh_err = max(max_fh_err, abs(sol_fh.x[0] - w_pred) / w_pred)
    assert max_fh_err < 3e-4

    kp_es = 1.0
    kz_es = kp_es / np.tan(np.deg2rad(89.999))
    xi_es = 0.8 - 0.5j
    Ke_bm = stix_K_bimax(xi_es * kz_es, kp_es, kz_es, beta_par_e=beta_e_psp,
                         elec_comps=[(1.0, 1.0, 1.4)], mi_me=1e30, vthe_over_c=0.01) - np.eye(3)
    kvec_es = np.array([kp_es, 0.0, kz_es])
    k_chi_k = kvec_es @ (Ke_bm @ kvec_es)
    g0_es = Gamma0(0.5 * kp_es**2 * 1.4)
    es_ana = (2.0 * beta_e_psp / 0.01**2) * ((1.0 / 1.4) * (1.0 - g0_es) + g0_es * (1.0 + xi_es * Z_func(xi_es)))
    es_err = abs(k_chi_k - es_ana) / abs(es_ana)
    assert es_err < 1e-9

    bm_bench_cases = [
        ("A=0.7", [(1.0, 1.0, 0.7)]),
        ("A=1.4", [(1.0, 1.0, 1.4)]),
        ("Core+Halo(92/8)", [(0.92, 1.0, 1.0), (0.08, 6.0, 6.0)]),
        ("Core(0.85)+Halo(1.15)", [(0.92, 1.0, 0.85), (0.08, 6.0, 6.9)]),
    ]
    max_bm_vm_rel = 0.0
    for _, comps in bm_bench_cases:
        for kp_b in [0.5, 1.0, 2.0]:
            kz_b = kp_b / np.tan(np.deg2rad(89.999))
            sol_g = root(
                lambda xy: [
                    gk_bimax_det(xy[0] + 1j * xy[1], kp_b, beta_e_psp, tau_psp, comps).real,
                    gk_bimax_det(xy[0] + 1j * xy[1], kp_b, beta_e_psp, tau_psp, comps).imag,
                ],
                [0.8, -0.6],
                method="hybr",
                tol=1e-14,
            )
            xi_g = sol_g.x[0] + 1j * sol_g.x[1]
            wg_b = xi_g * kz_b
            sol_v = root(
                lambda xy: [
                    vm_det_bimax(xy[0] + 1j * xy[1], kp_b, kz_b, beta_par_e=beta_e_psp, tau_par=tau_psp, elec_comps=comps).real,
                    vm_det_bimax(xy[0] + 1j * xy[1], kp_b, kz_b, beta_par_e=beta_e_psp, tau_par=tau_psp, elec_comps=comps).imag,
                ],
                [wg_b.real, wg_b.imag],
                method="hybr",
                tol=1e-14,
            )
            xi_v = (sol_v.x[0] + 1j * sol_v.x[1]) / kz_b
            max_bm_vm_rel = max(max_bm_vm_rel, abs(xi_g - xi_v) / abs(xi_v))
    assert max_bm_vm_rel < 3e-4
    print(f"  Stix bi-Maxwellian checks: firehose err={max_fh_err:.2e}, electrostatic err={es_err:.2e}, "
          f"GK-vs-VM max rel diff (12 pts)={max_bm_vm_rel:.2e}  [PASS]")

    def _norm_teff(raw):
        teff = sum(f * (tp + 2.0 * tr) / 3.0 for f, tp, tr in raw)
        return [(f, tp / teff, tr / teff) for f, tp, tr in raw]

    vdf_models = [
        ("Isotropic Maxwellian",          _norm_teff([(1.0, 1.0, 1.0)])),
        ("Bi-Max A_e=0.70 (T_perp<T_par)", _norm_teff([(1.0, 1.0, 0.70)])),
        ("Bi-Max A_e=1.40 (T_perp>T_par)", _norm_teff([(1.0, 1.0, 1.40)])),
        ("Core+Halo (95/5, Th/Tc=6)",     _norm_teff([(0.95, 1.0, 1.0), (0.05, 6.0, 6.0)])),
        ("Core+Halo (90/10, Th/Tc=6)",    _norm_teff([(0.90, 1.0, 1.0), (0.10, 6.0, 6.0)])),
        ("Core(A=.85)+Halo(A=1.15) 95/5", _norm_teff([(0.95, 1.0, 0.85), (0.05, 6.0, 6.9)])),
    ]
    print("  Linear free-mode overdamping & Argument-Principle count (fixed beta_e=0.4, tau=1):")
    for vname, vcomps in vdf_models:
        drs = []
        xg_v = 0.65 - 0.30j
        for kr_v in [np.sqrt(beta_e_psp), 1.0, 2.0, 3.0]:
            sol_v = root(
                lambda xy: [
                    gk_bimax_det(xy[0] + 1j * xy[1], kr_v, beta_e_psp, tau_psp, vcomps).real,
                    gk_bimax_det(xy[0] + 1j * xy[1], kr_v, beta_e_psp, tau_psp, vcomps).imag,
                ],
                [xg_v.real, xg_v.imag],
                method="hybr",
                tol=1e-14,
            )
            xg_v = sol_v.x[0] + 1j * sol_v.x[1]
            drs.append(-xg_v.imag / xg_v.real)
        n05_k1 = count_gk_bimax_zeros(1.0, beta_e_psp, tau_psp, vcomps, 0.5)
        n05_k3 = count_gk_bimax_zeros(3.0, beta_e_psp, tau_psp, vcomps, 0.5)
        assert abs(n05_k1) < 0.02 and abs(n05_k3) < 0.02
        assert drs[1] > 0.55 and drs[3] > 1.05
        print(f"    {vname:<31}: -g/w(de=1,re=1,2,3)=({drs[0]:.4f},{drs[1]:.4f},{drs[2]:.4f},{drs[3]:.4f}) "
              f"| N(-g/w<0.5; k=1,3)=({n05_k1:.2f},{n05_k3:.2f})")

    # Also check Core+Halo 95/5 linear KAW SNR=50 degeneracy
    comps_ch95 = _norm_teff([(0.95, 1.0, 1.0), (0.05, 6.0, 6.0)])
    k_ch_lin = np.geomspace(0.05, 10.0, 150)
    R_lin_ch95 = np.zeros_like(k_ch_lin)
    xg_ch = 0.05 / np.sqrt(beta_e_psp * (beta_e_psp + 2.0 / (1.0 + tau_psp))) - 1j * 0.001
    for i, kc in enumerate(k_ch_lin):
        sol_c = root(
            lambda xy: [
                gk_bimax_det(xy[0] + 1j * xy[1], kc, beta_e_psp, tau_psp, comps_ch95).real,
                gk_bimax_det(xy[0] + 1j * xy[1], kc, beta_e_psp, tau_psp, comps_ch95).imag,
            ],
            [xg_ch.real, xg_ch.imag],
            method="hybr",
            tol=1e-14,
        )
        xg_ch = sol_c.x[0] + 1j * sol_c.x[1]
        Mc, _ = gk_drifting_bimax_M_and_det(xg_ch, kc, beta_e_psp, tau_psp, [(f, tp, tr, 0.0) for f, tp, tr in comps_ch95])
        _, _, Vhc = np.linalg.svd(Mc)
        vc = Vhc[-1].conj(); vc /= vc[0]
        R_lin_ch95[i] = (abs(0.5j * (kc / xg_ch) * vc[1])**2 + abs(vc[2])**2) / abs(-vc[0] / tau_psp)**2
    k_re_lin_04 = np.sqrt(beta_e_psp) * (f_lin / f_b)
    R_lch_f = np.exp(np.interp(np.log(np.clip(k_re_lin_04, k_ch_lin[0], k_ch_lin[-1])), np.log(k_ch_lin), np.log(R_lin_ch95)))
    Pb_lch = Pn_m5 * (R_lch_f / R_lch_f[idx_fb_lin]); Pb_lch /= Pb_lch[idx_fb_lin]
    sl_lch50, fmax_lch50 = fit_slope_snr_window(f_lin, Pb_lch, psp_scm_noise(f_lin, f_b, 50.0), f_b)
    assert -3.82 < sl_lch50 < -3.73
    print(f"  Core+Halo 95/5 linear KAW SNR=50 degeneracy check: alpha_2,B={sl_lch50:.2f} (k_re<{fmax_lch50/f_b*np.sqrt(beta_e_psp):.2f})  [PASS]")

    # Multi-component Core+Halo EEC field inversion, free-energy identity & conditional slopes
    raw_ch_chk = [(0.92, 1.0), (0.08, 6.0)]
    teff_chk = sum(f * t for f, t in raw_ch_chk)
    comps_ch_chk = [(f, t / teff_chk) for f, t in raw_ch_chk]
    s_eff_c = Z_i / tau_psp + sum(f / th for f, th in comps_ch_chk)
    G00_c = sum((f / th) * Gamma0(0.5 * k_test**2 * th) for f, th in comps_ch_chk)
    G01_c = sum(f * Gamma1(0.5 * k_test**2 * th) for f, th in comps_ch_chk)
    G11_c = sum(2.0 * f * th * Gamma1(0.5 * k_test**2 * th) for f, th in comps_ch_chk)
    Gpar_c = sum(f * Gamma0(0.5 * k_test**2 * th) for f, th in comps_ch_chk)
    gt_ch_list = [
        gt_test,
        np.cos(1.5 * V_q - 0.4) * (0.6 - 0.5 * U_q) + 1j * np.sin(2.1 * V_q + 0.2 * U_q),
    ]
    M0_c = Mu_c = M1_c = 0.0j
    for (f, th), gtc in zip(comps_ch_chk, gt_ch_list):
        ka = k_test * np.sqrt(th)
        J0a = jv(0, ka * V_q)
        kva = ka * V_q
        K1a = 2.0 * V_q**2 * np.where(kva > 1e-8, jv(1, kva) / np.where(kva > 1e-8, kva, 1.0), 0.5)
        M0_c += f * np.sum(w_F0 * J0a * gtc)
        Mu_c += f * np.sqrt(th) * np.sum(w_F0 * U_q * J0a * gtc)
        M1_c += f * th * np.sum(w_F0 * K1a * gtc)
    phi_c, Bpar_c = np.linalg.solve(
        np.array([[s_eff_c - G00_c, G01_c], [-G01_c, 2.0 / beta_e_psp + G11_c]], dtype=complex),
        np.array([-M0_c, -M1_c], dtype=complex),
    )
    A_c = -2.0 * beta_e_psp * Mu_c / (k_test**2 + beta_e_psp * Gpar_c)
    Bp_c = 0.5j * k_test * A_c
    rqn_c = s_eff_c * phi_c
    rap_c = (k_test**2 / (2.0 * beta_e_psp)) * A_c
    raz_c = (2.0 / beta_e_psp) * Bpar_c
    Wh_c = -s_eff_c * abs(phi_c)**2 + (2.0 / beta_e_psp) * (abs(Bp_c)**2 + abs(Bpar_c)**2)
    Wg_c = (
        (s_eff_c - G00_c) * abs(phi_c)**2
        - (2.0 / beta_e_psp + G11_c) * abs(Bpar_c)**2
        - (k_test**2 / (2.0 * beta_e_psp) + 0.5 * Gpar_c) * abs(A_c)**2
        + 2.0 * G01_c * np.real(phi_c.conj() * Bpar_c)
    )
    for (f, th), gtc in zip(comps_ch_chk, gt_ch_list):
        ka = k_test * np.sqrt(th)
        J0a = jv(0, ka * V_q)
        kva = ka * V_q
        K1a = 2.0 * V_q**2 * np.where(kva > 1e-8, jv(1, kva) / np.where(kva > 1e-8, kva, 1.0), 0.5)
        htc = gtc + (-(1.0 / th) * J0a * phi_c + (1.0 / np.sqrt(th)) * U_q * J0a * A_c + K1a * Bpar_c)
        rqn_c += f * np.sum(w_F0 * J0a * htc)
        rap_c += f * np.sqrt(th) * np.sum(w_F0 * U_q * J0a * htc)
        raz_c += f * th * np.sum(w_F0 * K1a * htc)
        Wh_c += f * th * np.sum(w_F0 * np.abs(htc)**2)
        Wg_c += f * th * np.sum(w_F0 * np.abs(gtc)**2)
    assert max(abs(rqn_c), abs(rap_c), abs(raz_c)) < 1e-13
    assert abs(Wh_c - Wg_c) < 1e-13
    print(f"  Core+Halo GK field-eq residual: {max(abs(rqn_c), abs(rap_c), abs(raz_c)):.2e}; "
          f"W_h-W_g err: {abs(Wh_c - Wg_c):.2e}  [PASS]")

    k_lo_ch, k_hi_ch2 = np.sqrt(beta_e_psp), 4.0 * np.sqrt(beta_e_psp)
    print("  Conditional Core+Halo EEC susceptibility & Mondal SNR=50 slope (beta_e=0.40, tau=1):")
    for clbl, raw_c in [
        ("Single Maxwellian",         [(1.0, 1.0)]),
        ("Core+Halo 95/5 (Th/Tc=6)",  [(0.95, 1.0), (0.05, 6.0)]),
        ("Core+Halo 90/10 (Th/Tc=6)", [(0.90, 1.0), (0.10, 6.0)]),
    ]:
        te_c = sum(f * t for f, t in raw_c)
        ci = [(f, t / te_c) for f, t in raw_c]
        Rg_c, _ = R_Bn_gibbs_multicomp(k_re_lin_04, ci, beta_e_psp, tau_psp)
        Rgw_c, _ = R_Bn_g_wn_multicomp(k_re_lin_04, ci, beta_e_psp, tau_psp)
        Pb_gc = Pn_m5 * (Rg_c / Rg_c[idx_fb_lin]); Pb_gc /= Pb_gc[idx_fb_lin]
        Pb_wc = Pn_m5 * (Rgw_c / Rgw_c[idx_fb_lin]); Pb_wc /= Pb_wc[idx_fb_lin]
        sl_gc, _ = fit_slope_snr_window(f_lin, Pb_gc, psp_scm_noise(f_lin, f_b, 50.0), f_b)
        sl_wc, _ = fit_slope_snr_window(f_lin, Pb_wc, psp_scm_noise(f_lin, f_b, 50.0), f_b)
        da_gc = np.log(R_Bn_gibbs_multicomp(k_hi_ch2, ci, beta_e_psp, tau_psp)[0] / R_Bn_gibbs_multicomp(k_lo_ch, ci, beta_e_psp, tau_psp)[0]) / np.log(k_hi_ch2 / k_lo_ch)
        da_wc = np.log(R_Bn_g_wn_multicomp(k_hi_ch2, ci, beta_e_psp, tau_psp)[0] / R_Bn_g_wn_multicomp(k_lo_ch, ci, beta_e_psp, tau_psp)[0]) / np.log(k_hi_ch2 / k_lo_ch)
        _, c3_gc = R_Bn_gibbs_multicomp(3.0, ci, beta_e_psp, tau_psp)
        _, c3_wc = R_Bn_g_wn_multicomp(3.0, ci, beta_e_psp, tau_psp)
        r50_gc, c50_gc = R_Bn_gibbs_multicomp(50.0, ci, beta_e_psp, tau_psp)
        pref_ch = (1.0 + (tau_psp / Z_i) * sum(f / th for f, th in ci))**2 * beta_e_psp**2 * (
            sum(f * th**(-0.5) for f, th in ci) / sum(f * th**(-1.5) for f, th in ci)
        )
        assert abs(50.0**2 * r50_gc - pref_ch) / pref_ch < 0.02
        assert abs(c50_gc - 1.0) < 0.002
        print(f"    {clbl:<26}: Gibbs(da={da_gc:.3f}, a2B={sl_gc:.2f}, Cpar3={c3_gc:.3f}, k2R50={50**2*r50_gc:.4f} [asy={pref_ch:.4f}]) | "
              f"g-wn(da={da_wc:.3f}, a2B={sl_wc:.2f}, Cpar3={c3_wc:.3f})")

    # Asymmetric Field-Aligned Electron Strahl Drift (Core+Halo+Strahl, J_par = 0, Halekas+21)
    def _build_chs(f_c, f_h, f_s, th, ts, vds_over_vtc):
        vdc = -(f_s / f_c) * vds_over_vtc
        raw = [(f_c, 1.0, 1.0, vdc), (f_h, th, th, 0.0), (f_s, ts, ts, vds_over_vtc)]
        teff = sum(f * (tp + 2.0 * tr) / 3.0 for f, tp, tr, _ in raw)
        return [(f, tp / teff, tr / teff, vd / np.sqrt(teff)) for f, tp, tr, vd in raw]

    chs_nom = _build_chs(0.92, 0.05, 0.03, 6.0, 4.0, +2.5)
    chs_str = _build_chs(0.91, 0.05, 0.04, 6.0, 4.0, +3.5)
    assert abs(sum(f * vd for f, _, _, vd in chs_nom)) < 1e-14
    assert abs(sum(f * vd for f, _, _, vd in chs_str)) < 1e-14
    print("  Drifting Core+Halo+Strahl (J_par=0, beta_e=0.40, tau=1, both +-k_par):")
    max_chs_vm_rel = 0.0
    for dlbl, dcomps in [
        ("Nominal 3% @ +2.5vtc (+k_par)", chs_nom),
        ("Nominal 3% @ +2.5vtc (-k_par)", [(f, tp, tr, -vd) for f, tp, tr, vd in chs_nom]),
        ("Strong  4% @ +3.5vtc (+k_par)", chs_str),
        ("Strong  4% @ +3.5vtc (-k_par)", [(f, tp, tr, -vd) for f, tp, tr, vd in chs_str]),
    ]:
        xg_d = 0.65 - 0.30j
        drs_d = []
        for kr_d in [np.sqrt(beta_e_psp), 1.0, 2.0, 3.0]:
            sol_d = root(
                lambda xy: [
                    gk_drifting_bimax_M_and_det(xy[0] + 1j * xy[1], kr_d, beta_e_psp, tau_psp, dcomps)[1].real,
                    gk_drifting_bimax_M_and_det(xy[0] + 1j * xy[1], kr_d, beta_e_psp, tau_psp, dcomps)[1].imag,
                ],
                [xg_d.real, xg_d.imag],
                method="hybr",
                tol=1e-14,
            )
            xg_d = sol_d.x[0] + 1j * sol_d.x[1]
            drs_d.append(-xg_d.imag / xg_d.real)
            if kr_d in [1.0, 2.0]:
                kz_d = kr_d / np.tan(np.deg2rad(89.999))
                wg_d = xg_d * kz_d
                sol_vd = root(
                    lambda xy: [
                        vm_det_drifting(xy[0] + 1j * xy[1], kr_d, kz_d, beta_par_e=beta_e_psp, tau_par=tau_psp, elec_comps=dcomps).real,
                        vm_det_drifting(xy[0] + 1j * xy[1], kr_d, kz_d, beta_par_e=beta_e_psp, tau_par=tau_psp, elec_comps=dcomps).imag,
                    ],
                    [wg_d.real, wg_d.imag],
                    method="hybr",
                    tol=1e-14,
                )
                xi_vd = (sol_vd.x[0] + 1j * sol_vd.x[1]) / kz_d
                max_chs_vm_rel = max(max_chs_vm_rel, abs(xg_d - xi_vd) / abs(xi_vd))
        n1_d = count_gk_drifting_zeros(1.0, beta_e_psp, tau_psp, dcomps, 0.5)
        n3_d = count_gk_drifting_zeros(3.0, beta_e_psp, tau_psp, dcomps, 0.5)
        assert abs(n3_d) < 0.02
        if "Nominal" in dlbl:
            assert abs(n1_d) < 0.02
        print(f"    {dlbl:<31}: -g/w(de=1,re=1,2,3)=({drs_d[0]:.4f},{drs_d[1]:.4f},{drs_d[2]:.4f},{drs_d[3]:.4f}) "
              f"| N(-g/w<0.5; k=1,3)=({n1_d:.2f},{n3_d:.2f})")

    sol_bm = root(
        lambda xy: [
            gk_drifting_bimax_M_and_det(xy[0] + 1j * xy[1], 1.0, beta_e_psp, tau_psp, chs_str)[1].real,
            gk_drifting_bimax_M_and_det(xy[0] + 1j * xy[1], 1.0, beta_e_psp, tau_psp, chs_str)[1].imag,
        ],
        [6.1, -3.0],
        method="hybr",
        tol=1e-14,
    )
    xi_bm = sol_bm.x[0] + 1j * sol_bm.x[1]
    M_bm, _ = gk_drifting_bimax_M_and_det(xi_bm, 1.0, beta_e_psp, tau_psp, chs_str)
    _, _, Vh_bm = np.linalg.svd(M_bm)
    v_bm = Vh_bm[-1].conj(); v_bm = v_bm / v_bm[0]
    nB_bm = (abs(-v_bm[0])**2 / (abs(0.5j * (1.0 / xi_bm) * v_bm[1])**2 + abs(v_bm[2])**2)) * R_kaw_psp
    Cpar_bm = abs(v_bm[2])**2 / abs(0.5j * (1.0 / xi_bm) * v_bm[1])**2
    assert max_chs_vm_rel < 3e-4 and -xi_bm.imag / xi_bm.real > 0.45 and nB_bm < 0.05
    print(f"    Drifting GK-vs-VM max rel diff (8 pts)={max_chs_vm_rel:.2e}; strong-strahl k=1 beam root: "
          f"xi={xi_bm.real:.4f}{xi_bm.imag:+.4f}i (-g/w={-xi_bm.imag/xi_bm.real:.4f}), (dn/dB)^2_n={nB_bm:.4f}, C_par={Cpar_bm:.4f}  [PASS]")

    # -------------------------------------------------------------------------
    # SECTION 7: Quantitative Taylor's Hypothesis Scaling Audit (EEC vs Waves)
    # -------------------------------------------------------------------------
    print("\n[7] Quantitative Taylor's Hypothesis Scaling Audit (EEC vs Whistler/Bernstein)")
    v_rl_over_vthe = 0.10
    dn_at_rhoi = 0.15
    dn_at_rhoe = dn_at_rhoi * (np.sqrt(MI_ME))**(-5.0 / 6.0)
    th_ratios = []
    for kr_t in [1.0, 3.0, 10.0, 30.0]:
        dn_k = dn_at_rhoe * kr_t**(-7.0 / 6.0)
        th_r = (1.0 / v_rl_over_vthe) * dn_k * np.sqrt(kr_t)
        th_ratios.append(th_r)
        print(f"  EEC at k_perp*rho_e={kr_t:4.1f}: (dn/n)_k={dn_k:.2e}, omega_nl/(k_perp V_rl)={th_r:.4f} (scales as k^(-2/3))")
    assert th_ratios[0] < 0.10 and th_ratios[-1] < th_ratios[0] / 8.0
    print("  Taylor's hypothesis improves monotonically deeper into EEC (vs Bernstein w/(kV)~4-17)  [PASS]")

    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
