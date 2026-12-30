#!/usr/bin/env python3
"""
Verification script for PC-000756 (Revision Round 2):
Fluctuation composition across the electron-scale end of the solar-wind cascade.

Reproduces and asserts every analytical identity, linear gyrokinetic and full
hot-plasma Vlasov-Maxwell dispersion result in BOTH:
  (I)  Exact two-species magnetized gyrokinetics with kinetic ions
       (Howes et al. 2006, ApJ 651, 590), cross-checked against the full
       magnetized Stix Vlasov-Maxwell tensor retaining all ion cyclotron
       harmonics; and
  (II) The unmagnetized, adiabatic-ion regime (magnetized gyrokinetic electrons
       + unmagnetized Boltzmann ions), with explicit derivation and numerical
       verification of its k_parallel/k_perp validity window against
       unmagnetized kinetic-ion Vlasov-Maxwell theory across solar-wind
       critical-balance anisotropies.

Also reproduces the conditional finite-(k_perp * rho_e) electron-entropy-
cascade susceptibility and closure-spread audit, explicit observational
degeneracy test in the Mondal, Chen & Manzini (arXiv:2509.17061) SNR = 50
pipeline, quantitative degeneracy-breaking predictions (high-SNR asymptotic
slopes, 3-axis noisy C_par diagnostic, dn_e-dB_par cross-coherence),
non-Maxwellian VDF audit (bi-Maxwellian, core-halo, drifting core-halo-strahl)
in both ion regimes, and Taylor's hypothesis scaling.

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


def gk_2sp_howes_det(xi_e, kr_e, beta_e=0.4, tau=1.0, mi_me=MI_ME):
    """Exact two-species linear collisionless gyrokinetic dispersion polynomial
    from Howes et al. (2006, ApJ 651, 590, Eqs. 28-33), multiplied by xi_e^2
    and written in terms of xi_e = omega / (|k_par| v_th,e)."""
    ae = 0.5 * kr_e**2
    ai = ae * mi_me * tau
    xi_i = xi_e * np.sqrt(mi_me / tau)
    g0i, g1i = Gamma0(ai), Gamma1(ai)
    g0e, g1e = Gamma0(ae), Gamma1(ae)
    xZi, xZe = xi_i * Z_func(xi_i), xi_e * Z_func(xi_e)
    A = 1.0 + g0i * xZi + tau * (1.0 + g0e * xZe)
    B = (1.0 - g0i) + tau * (1.0 - g0e)
    C = g1i * xZi - g1e * xZe
    D = 2.0 * g1i * xZi + (2.0 / tau) * g1e * xZe
    E = g1i - g1e
    with np.errstate(over="ignore", invalid="ignore"):
        det_howes = (
            ((ae * tau / beta_e) * A + xi_e**2 * (B**2 - A * B))
            * (2.0 * A / (tau * beta_e) - A * D + C**2)
            - xi_e**2 * (A * E + B * C)**2
        )
    return det_howes, A


def gk_general_M_and_det(xi_e, k_ref, beta_ref=0.4, tau_ref=1.0, elec_comps=None,
                         mi_me=MI_ME, kinetic_ions=True):
    """3x3 collisionless gyrokinetic matrix M and pole-free determinant
    xi_e^2 * det(M) for multi-component drifting bi-Maxwellian electrons
    (zero net current sum f_s vd_s = 0) with EITHER:
      - kinetic_ions=True  : exact magnetized kinetic isotropic ions
                             (Howes et al. 2006; satisfies A*tau*xi_e^2*det(M) == D_Howes)
      - kinetic_ions=False : unmagnetized adiabatic (Boltzmann) ions
                             (Gamma_0(a_i) = Gamma_1(a_i) = 0)
    Basis vector: [e phi / T_ref, (e / T_ref)*(omega A_par / (k_par c)), dB_par / B_0].
    elec_comps: [(f_s, T_par_s/T_ref, T_perp_s/T_ref, v_d_s/v_th_ref)]."""
    if elec_comps is None:
        elec_comps = [(1.0, 1.0, 1.0, 0.0)]
    M = np.zeros((3, 3), dtype=complex)
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        if kinetic_ions:
            a_i = 0.5 * k_ref**2 * tau_ref * mi_me
            xi_i = xi_e * np.sqrt(mi_me / tau_ref)
            g0i, g1i = Gamma0(a_i), Gamma1(a_i)
            xZi = xi_i * Z_func(xi_i)
            M[0, 0] = (1.0 + g0i * xZi) / tau_ref
            M[0, 1] = M[1, 0] = -(g0i / tau_ref) * (1.0 + xZi)
            M[1, 1] = +(g0i / tau_ref) * (1.0 + xZi) - 0.5 * k_ref**2 / (beta_ref * xi_e**2)
            M[0, 2] = M[2, 0] = +g1i * xZi
            M[1, 2] = M[2, 1] = -g1i * (1.0 + xZi)
            M[2, 2] = -2.0 / beta_ref + 2.0 * tau_ref * g1i * xZi
        else:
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
        det_val = (xi_e**2) * np.linalg.det(M) if np.all(np.isfinite(M)) else (np.nan + 1j * np.nan)
    return M, det_val


def gk_eigenmode_ratios(xi_e, k_ref, beta_ref=0.4, tau_ref=1.0, elec_comps=None,
                        mi_me=MI_ME, kinetic_ions=True):
    """Compute normalized eigenmode fluctuations (dn_e/n_0, dB_perp/B_0, dB_par/B_0)
    and check quasineutrality dn_e == dn_i at a converged root xi_e."""
    if elec_comps is None:
        elec_comps = [(1.0, 1.0, 1.0, 0.0)]
    M, det_val = gk_general_M_and_det(xi_e, k_ref, beta_ref, tau_ref, elec_comps, mi_me, kinetic_ions)
    # Solve the well-conditioned 2x2 Ampère sub-block M[1:, 1:] [v1, v2] = -M[1:, 0] with v0 = 1
    # (avoids ill-conditioning of unscaled SVD when |M[1,1]| ~ k^2 >> |M[0,0]| at k >> 10).
    sub = M[1:, 1:]
    if abs(np.linalg.det(sub)) > 1e-12 * np.linalg.norm(sub)**2:
        v12 = np.linalg.solve(sub, -M[1:, 0])
        v = np.array([1.0 + 0.0j, v12[0], v12[1]], dtype=complex)
    else:
        rn = np.linalg.norm(M, axis=1, keepdims=True)
        _, _, Vh = np.linalg.svd(M / np.where(rn > 0.0, rn, 1.0))
        v = Vh[-1].conj()
        v = v / v[0]
    # Ion density response dn_i / n_0
    if kinetic_ions:
        a_i = 0.5 * k_ref**2 * tau_ref * mi_me
        xi_i = xi_e * np.sqrt(mi_me / tau_ref)
        g0i, g1i = Gamma0(a_i), Gamma1(a_i)
        xZi = xi_i * Z_func(xi_i)
        dn_i = -((1.0 + g0i * xZi) * v[0] - g0i * (1.0 + xZi) * v[1] + tau_ref * g1i * xZi * v[2]) / tau_ref
    else:
        dn_i = -v[0] / tau_ref
    # Electron density response dn_e / n_0 (sums over electron components)
    dn_e = 0.0j
    for f_s, tpar, tperp, vd in elec_comps:
        As = tperp / tpar
        a_s = 0.5 * k_ref**2 * tperp
        g0, g1 = Gamma0(a_s), Gamma1(a_s)
        xi_eff = xi_e - vd
        xi_s = xi_eff / np.sqrt(tpar)
        xZ = xi_s * Z_func(xi_s)
        # In component rest frame: phi' = v0 - (vd/xi_e)*v1, psi' = (xi_eff/xi_e)*v1, Bpar' = v2
        phi_p = v[0] - (vd / xi_e) * v[1]
        psi_p = (xi_eff / xi_e) * v[1]
        r00 = (f_s / tperp) * (1.0 - g0) + (f_s / tpar) * g0 * (1.0 + xZ)
        r01 = -(f_s / tpar) * g0 * (1.0 + xZ)
        r02 = -f_s * g1 * (As * (1.0 + xZ) - 1.0)
        dn_e += r00 * phi_p + r01 * psi_p + r02 * v[2]
    qn_err = abs(dn_e - dn_i) / max(abs(dn_e), abs(dn_i), 1e-12)
    bp = 1j * (k_ref / (2.0 * xi_e)) * v[1]
    bz = v[2]
    return dn_e, bp, bz, qn_err, abs(det_val)


def solve_gk_branch(k_arr, beta_e=0.4, tau=1.0, elec_comps=None,
                    mi_me=MI_ME, kinetic_ions=True):
    """Smooth continuation of the KAW linear gyrokinetic branch with adaptive
    sub-stepping across the ion Stokes bend (kinetic_ions=True) or smooth
    adiabatic-ion continuation (kinetic_ions=False)."""
    if elec_comps is None:
        elec_comps = [(1.0, 1.0, 1.0, 0.0)]
    k_arr = np.asarray(k_arr, dtype=float)
    k_min = min(0.05, float(np.min(k_arr)))
    k_max = float(np.max(k_arr))
    if kinetic_ions:
        pieces = [k_arr]
        if k_min < 1.5:
            pieces.append(np.geomspace(k_min, min(1.5, k_max), 45))
        if k_max > 1.5:
            pieces.append(np.linspace(max(k_min, 1.51), min(3.2, k_max), 170))
        if k_max > 3.2:
            pieces.append(np.geomspace(3.22, k_max, 260))
        k_int = np.unique(np.concatenate(pieces))
    else:
        k_int = np.unique(np.concatenate([np.geomspace(k_min, k_max, 120), k_arr]))

    xg = k_int[0] / np.sqrt(beta_e * (beta_e + 2.0 / (1.0 + tau))) - 1j * 0.005 * k_int[0] / np.sqrt(beta_e)
    xi_int = np.zeros(len(k_int), dtype=complex)
    max_res = 0.0

    def _solve_one(kk, guess):
        scale = max(1.0, 0.5 * kk**2 / beta_e)
        def f(xy):
            z = xy[0] + 1j * xy[1]
            _, d = gk_general_M_and_det(z, kk, beta_e, tau, elec_comps, mi_me, kinetic_ions)
            if not np.isfinite(d):
                return [1e100, 1e100]
            ds = d / scale
            return [ds.real, ds.imag]
        s = root(f, [guess.real, guess.imag], method="hybr", tol=1e-14)
        z = s.x[0] + 1j * s.x[1]
        _, d = gk_general_M_and_det(z, kk, beta_e, tau, elec_comps, mi_me, kinetic_ions)
        return z, (d / scale if np.isfinite(d) else np.nan + 1j * np.nan)

    for i, k in enumerate(k_int):
        z, ds = _solve_one(k, xg)
        # Guard against hopping across adjacent ion-Landau Stokes comb teeth (spacing ~ 1.8e-3)
        near_stokes = kinetic_ions and (xg.real > 0.0) and (-xg.imag / xg.real > 0.992)
        jump_tol = 0.0007 if near_stokes else 0.015
        bad = (not np.isfinite(ds)) or (abs(ds) > 1e-9) or (kinetic_ions and i > 0 and abs(z - xg) > jump_tol)
        if bad and i > 0:
            z_sub = xg
            for kk in np.linspace(k_int[i - 1], k, 30)[1:]:
                zt, dt = _solve_one(kk, z_sub)
                ns_sub = (z_sub.real > 0.0) and (-z_sub.imag / z_sub.real > 0.992)
                jt_sub = 0.0007 if ns_sub else 0.015
                if kinetic_ions and ((not np.isfinite(dt)) or (abs(dt) > 1e-9) or (abs(zt - z_sub) > jt_sub)):
                    for fac in [0.9999, 1.0001, 0.9995, 1.0005]:
                        zt2, dt2 = _solve_one(kk, z_sub.real - 1j * abs(z_sub.real) * fac)
                        if np.isfinite(dt2) and abs(dt2) < (abs(dt) if np.isfinite(dt) else 1e99):
                            zt, dt = zt2, dt2
                z_sub = zt
            z, ds = _solve_one(k, z_sub)
        assert np.isfinite(ds) and abs(ds) < 1e-8, f"GK continuation failed at k={k} (kinetic_ions={kinetic_ions}): rel_d={ds}"
        xg = z
        xi_int[i] = z
        max_res = max(max_res, abs(ds))

    idx = np.searchsorted(k_int, k_arr)
    xi_out = xi_int[idx]
    dn_out = np.zeros(len(k_arr), dtype=complex)
    bp_out = np.zeros(len(k_arr), dtype=complex)
    bz_out = np.zeros(len(k_arr), dtype=complex)
    max_qn_err = 0.0
    for j, (k, z) in enumerate(zip(k_arr, xi_out)):
        dn, bp, bz, qn_e, _ = gk_eigenmode_ratios(z, k, beta_e, tau, elec_comps, mi_me, kinetic_ions)
        dn_out[j], bp_out[j], bz_out[j] = dn, bp, bz
        max_qn_err = max(max_qn_err, qn_e)
    assert max_qn_err < 1e-7, f"Quasineutrality error too large: {max_qn_err}"
    return xi_out, dn_out, bp_out, bz_out, max_res


def count_gk_zeros_wedge(k_ref, beta_ref=0.4, tau_ref=1.0, elec_comps=None,
                         max_damp_ratio=0.5, kinetic_ions=True,
                         r_min=1e-3, r_max=20.0, n_seg=400):
    """Argument-Principle zero count of pole-free xi_e^2 * det(M) in the
    weakly-damped wedge arg(xi_e) in [-arctan(max_damp_ratio), pi/2 - 0.01].
    Note: for max_damp_ratio < 1, Re(-xi_i^2) < 0 throughout the wedge, so the
    kinetic-ion determinant is entire and non-overflowing everywhere on the contour."""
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
    vals = np.array([
        gk_general_M_and_det(z, k_ref, beta_ref, tau_ref, elec_comps, MI_ME, kinetic_ions)[1]
        for z in zc
    ])
    return float(np.sum(np.angle(vals[1:] / vals[:-1])) / (2.0 * np.pi))


# =============================================================================
# 2. Full Non-Relativistic Stix Hot-Plasma Vlasov-Maxwell Tensor
#    (Explicit ion_mode='magnetized' vs 'unmagnetized' vs 'none' -- NO silent shortcut!)
# =============================================================================

def stix_ion_chi(omega, k_perp, k_par, wpi2, Omi, vti, rhoi, ion_mode="magnetized"):
    """3x3 ion susceptibility chi_i in Stix hot-plasma Vlasov-Maxwell theory.
    ion_mode:
      - 'magnetized'  : exact Bessel cyclotron harmonic sum retaining ALL significant harmonics
      - 'unmagnetized': exact unmagnetized kinetic ions with zeta_i = omega / (k v_ti)
      - 'none'        : zero (used to isolate electron susceptibility chi_e cleanly)
    """
    chi = np.zeros((3, 3), dtype=complex)
    if ion_mode == "none":
        return chi
    if ion_mode == "unmagnetized":
        kmag = np.hypot(k_perp, k_par)
        zk = omega / (kmag * vti)
        Zzk = Z_func(zk)
        chi_L = (2.0 * wpi2 / (kmag**2 * vti**2)) * (1.0 + zk * Zzk)
        chi_T = (wpi2 / omega**2) * (zk * Zzk)
        khat = np.array([k_perp / kmag, 0.0, k_par / kmag])
        P_L = np.outer(khat, khat)
        return chi_L * P_L + chi_T * (np.eye(3) - P_L)
    if ion_mode == "magnetized":
        lam = 0.5 * (k_perp * rhoi)**2
        n_max = int(max(40, 8.0 * np.sqrt(lam) + 2.0 * abs(omega) / Omi + 30))
        ns = np.arange(-n_max, n_max + 1)
        z0 = omega / (k_par * vti)
        In = ive(ns, lam)
        Inp = 0.5 * (ive(ns - 1, lam) + ive(ns + 1, lam))
        zn = (omega + ns * Omi) / (k_par * vti)
        Zn = Z_func(zn)
        opz = 1.0 + zn * Zn
        if lam > 1e-12:
            txx = np.sum((ns**2 / lam) * In * Zn)
            txz = -np.sqrt(2.0 / lam) * np.sum(ns * In * opz)
        else:
            txx = 0.5 * (Z_func((omega + Omi) / (k_par * vti)) + Z_func((omega - Omi) / (k_par * vti)))
            txz = 0.0
        tyy = txx + 2.0 * lam * np.sum((In - Inp) * Zn)
        txy = 1j * np.sum(ns * (In - Inp) * Zn)
        tyz = 1j * np.sqrt(2.0 * lam) * np.sum((In - Inp) * opz)
        tzz = 2.0 * np.sum(zn * In * opz)
        pref = (wpi2 / omega**2) * z0
        chi[0, 0] = pref * txx
        chi[1, 1] = pref * tyy
        chi[0, 1] = pref * txy
        chi[1, 0] = -pref * txy
        chi[0, 2] = pref * txz
        chi[2, 0] = pref * txz
        chi[1, 2] = pref * tyz
        chi[2, 1] = -pref * tyz
        chi[2, 2] = pref * tzz
        return chi
    raise ValueError(f"Unknown ion_mode: {ion_mode}")


def stix_K_explicit(omega, k_perp, k_par, beta_par_e=0.4, tau_par=1.0,
                    elec_comps=None, mi_me=MI_ME, vthe_over_c=0.01,
                    N_harm_e=20, ion_mode="magnetized"):
    """Non-relativistic Stix hot-plasma Vlasov-Maxwell dielectric tensor for
    magnetized multi-component drifting bi-Maxwellian electrons + explicit
    magnetized or unmagnetized kinetic isotropic protons.
    Units: omega / Omega_e, k * rho_ref.
    elec_comps: [(f_s, T_par_s/T_ref, T_perp_s/T_ref, v_d_s/v_th_ref)]."""
    if elec_comps is None:
        elec_comps = [(1.0, 1.0, 1.0, 0.0)]
    wpe2_tot = beta_par_e / (vthe_over_c**2)
    K = np.eye(3, dtype=complex)
    for f_s, tpar, tperp, vd in elec_comps:
        vpar, vperp = np.sqrt(tpar), np.sqrt(tperp)
        As = tperp / tpar
        oc = -1.0
        lam = 0.5 * (k_perp * vperp)**2
        w_eff = omega - k_par * vd
        ns = np.arange(-N_harm_e, N_harm_e + 1)
        In = ive(ns, lam)
        Inp = 0.5 * (ive(ns - 1, lam) + ive(ns + 1, lam))
        zn = (w_eff + ns * oc) / (k_par * vpar)
        Zn = Z_func(zn)
        An = (As - 1.0) * (1.0 + zn * Zn) + (w_eff / (k_par * vpar)) * Zn
        Bn_p = ((As * w_eff + (As - 1.0) * ns * oc) / (k_par * vpar)) * (1.0 + zn * Zn)
        if lam > 1e-12:
            txx = np.sum((ns**2 / lam) * In * An)
            txz = +np.sqrt(2.0 / lam) * (vpar / vperp) * np.sum(ns * In * Bn_p)
        else:
            zp, zm = (w_eff + oc) / (k_par * vpar), (w_eff - oc) / (k_par * vpar)
            txx = 0.5 * (
                ((As - 1.0) * (1.0 + zp * Z_func(zp)) + (w_eff / (k_par * vpar)) * Z_func(zp))
                + ((As - 1.0) * (1.0 + zm * Z_func(zm)) + (w_eff / (k_par * vpar)) * Z_func(zm))
            )
            txz = 0.0
        tyy = txx + 2.0 * lam * np.sum((In - Inp) * An)
        txy = 1j * np.sum(ns * (In - Inp) * An)
        tyz = -1j * np.sqrt(2.0 * lam) * (vpar / vperp) * np.sum((In - Inp) * Bn_p)
        tzz = 2.0 * (vpar / vperp)**2 * np.sum(zn * In * Bn_p)
        chi_p = (f_s * wpe2_tot / (w_eff**2)) * np.array([
            [txx, txy, txz],
            [-txy, tyy, tyz],
            [txz, -tyz, tzz],
        ], dtype=complex)
        if vd != 0.0:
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
            K += chi_p

    K += stix_ion_chi(
        omega, k_perp, k_par,
        wpi2=wpe2_tot / mi_me,
        Omi=1.0 / mi_me,
        vti=np.sqrt(tau_par / mi_me),
        rhoi=np.sqrt(tau_par * mi_me),
        ion_mode=ion_mode,
    )
    return K


def vm_D_explicit(omega, k_perp, k_par, **kw):
    K = stix_K_explicit(omega, k_perp, k_par, **kw)
    vc = kw.get("vthe_over_c", 0.01)
    nx = k_perp / (omega * vc)
    nz = k_par / (omega * vc)
    n2 = nx**2 + nz**2
    return np.array([[-nz**2, 0.0, nx * nz], [0.0, -n2, 0.0], [nx * nz, 0.0, -nx**2]], dtype=complex) + K


def vm_det_equil(omega, k_perp, k_par, **kw):
    """Row-equilibrated determinant of the full Vlasov-Maxwell dispersion tensor
    (avoids spurious underflow when row norms differ by large factors)."""
    if not (np.isfinite(omega.real) and np.isfinite(omega.imag)) or abs(omega) < 1e-14:
        return 1e10 + 1e10j
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        D = vm_D_explicit(omega, k_perp, k_par, **kw)
        if not np.all(np.isfinite(D)):
            return 1e10 + 1e10j
        rn = np.linalg.norm(D, axis=1, keepdims=True)
        if not np.all(np.isfinite(rn)) or np.any(rn == 0.0):
            return 1e10 + 1e10j
        val = np.linalg.det(D / rn)
    return val if np.isfinite(val) else (1e10 + 1e10j)


def solve_unmag_vm_branch(k_arr, r_kpar_kperp, beta_e=0.4, tau=1.0, vc=0.01):
    """Continue the KAW root of unmagnetized kinetic-ion Stix Vlasov-Maxwell
    (retaining full zeta_i Z(zeta_i) and chi_{i,T}) at fixed k_par/k_perp,
    seeded from the unmagnetized adiabatic-ion gyrokinetic branch."""
    k_arr = np.asarray(k_arr, dtype=float)
    xi_seed, _, _, _, _ = solve_gk_branch(k_arr, beta_e, tau, kinetic_ions=False)
    n = len(k_arr)
    xi_arr = np.zeros(n, dtype=complex)
    R_arr = np.zeros(n)
    C_arr = np.zeros(n)
    for i, k in enumerate(k_arr):
        kz = k * r_kpar_kperp
        wg = xi_seed[i] * kz
        s = root(
            lambda xy: [
                vm_det_equil(xy[0] + 1j * xy[1], k, kz, beta_par_e=beta_e, tau_par=tau,
                             vthe_over_c=vc, ion_mode="unmagnetized").real,
                vm_det_equil(xy[0] + 1j * xy[1], k, kz, beta_par_e=beta_e, tau_par=tau,
                             vthe_over_c=vc, ion_mode="unmagnetized").imag,
            ],
            [wg.real, wg.imag],
            method="hybr",
            tol=1e-14,
        )
        w = s.x[0] + 1j * s.x[1]
        assert abs(vm_det_equil(w, k, kz, beta_par_e=beta_e, tau_par=tau,
                                vthe_over_c=vc, ion_mode="unmagnetized")) < 1e-10
        xi_arr[i] = w / kz
        D = vm_D_explicit(w, k, kz, beta_par_e=beta_e, tau_par=tau, vthe_over_c=vc, ion_mode="unmagnetized")
        rn = np.linalg.norm(D, axis=1, keepdims=True)
        _, _, Vh = np.linalg.svd(D / rn)
        E = Vh[-1].conj()
        kvec = np.array([k, 0.0, kz])
        Bvec = np.cross(kvec, E)
        C_arr[i] = abs(Bvec[2])**2 / (abs(Bvec[0])**2 + abs(Bvec[1])**2)
        kmag = np.hypot(k, kz)
        vti = np.sqrt(tau / MI_ME)
        zk = w / (kmag * vti)
        wpi2 = (beta_e / vc**2) / MI_ME
        chi_iL = (2.0 * wpi2 / (kmag**2 * vti**2)) * (1.0 + zk * Z_func(zk))
        dni_dB = (w * vc**2 / beta_e) * (chi_iL * (kvec @ E)) / np.linalg.norm(Bvec)
        R_arr[i] = 1.0 / abs(dni_dB)**2
    return xi_arr, R_arr, C_arr


# =============================================================================
# 3. Conditional finite-(k_perp * rho_e) electron-entropy-cascade closures
# =============================================================================

def R_Bn_gibbs(k, beta_e=0.4, tau=1.0, Z_i=1.0, return_coherence=False):
    """Closed-form finite-(k_perp rho_e) magnetic-to-density ratio R_{B/n}
    and magnetic compressibility C_par under the Gibbs free-energy equipartition
    closure (W_eff^{-1}) in the adiabatic-ion electron-scale GK system."""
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
# 4. PSP noise-floor and Mondal et al. (2025/2026) fitting protocol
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
    print("=" * 80)
    print("VERIFICATION SUITE FOR PC-000756 (REVISION ROUND 2)")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # SECTION 1: Algebraic identities for GK field inversion, Gibbs W_eff,
    #            cross-coherence, and Howes (2006) 2-species determinant
    # -------------------------------------------------------------------------
    print("\n[1] Algebraic Gyrokinetic Field-Inversion, Gibbs, Cross-Coherence, & 2-Species Matrix Identities")
    beta_e_psp, tau_psp, Z_i = 0.4, 1.0, 1.0

    # Verify exact algebraic identity: A * tau * xi_e^2 * det(M_2sp) == D_Howes(Eq. 28)
    max_howes_id_err = 0.0
    for tau_t in [1.0, 5.0]:
        z_t = 0.85 - 0.45j
        _, det_m = gk_general_M_and_det(z_t, 1.3, beta_e_psp, tau_t, kinetic_ions=True)
        det_h, A_h = gk_2sp_howes_det(z_t, 1.3, beta_e_psp, tau_t)
        max_howes_id_err = max(max_howes_id_err, abs(A_h * tau_t * det_m - det_h) / abs(det_h))
    assert max_howes_id_err < 1e-13
    print(f"  Howes (2006) Eq.(28) == A*tau*xi_e^2*det(M_2sp) rel err: {max_howes_id_err:.2e}  [PASS]")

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

    assert max_gibbs_err < 1e-14 and max_coh_err < 1e-14
    print(f"  Closed-form Gibbs W_eff^-1 matrix error: {max_gibbs_err:.2e}; dn-dB_par coherence error: {max_coh_err:.2e}  [PASS]")

    k_asym = 50.0
    R_G_inf, C_G_inf = R_Bn_gibbs(k_asym, beta_e_psp, tau_psp, Z_i)
    R_gw_inf, C_gw_inf = R_Bn_g_white_noise(k_asym, beta_e_psp, tau_psp, Z_i, r_par=0.5)
    pref_asy = (1.0 + tau_psp / Z_i)**2 * beta_e_psp**2
    assert abs(R_G_inf * k_asym**2 - pref_asy) / pref_asy < 0.015
    assert abs(R_gw_inf * k_asym**2 - pref_asy) / pref_asy < 0.03
    assert abs(C_G_inf - 1.0) < 0.002 and abs(C_gw_inf - 1.0) < 0.002
    print(f"  Asymptotic k=50: Gibbs k^2*R={R_G_inf*k_asym**2:.5f}, g-wn k^2*R={R_gw_inf*k_asym**2:.5f} "
          f"(limit={pref_asy:.5f}); C_par={C_G_inf:.5f} (limit=1.0)  [PASS]")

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
    assert max(res_qn, res_ap, res_az) < 1e-13 and max(abs(W_dir - W_h), abs(W_dir - W_g_id)) < 1e-13
    print(f"  Hankel identity error: {hankel_err:.2e}; canonical g_e field-eq residual: {max(res_qn, res_ap, res_az):.2e}; "
          f"W identity err: {max(abs(W_dir - W_h), abs(W_dir - W_g_id)):.2e}  [PASS]")

    R_kaw_psp = 0.5 * beta_e_psp * (1.0 + tau_psp) * (1.0 + beta_e_psp * (1.0 + tau_psp))
    C_kaw_psp = (0.5 * beta_e_psp * (1.0 + tau_psp)) / (1.0 + 0.5 * beta_e_psp * (1.0 + tau_psp))
    assert abs(R_kaw_psp - 0.72) < 1e-12 and abs(C_kaw_psp - 2.0 / 7.0) < 1e-12
    print(f"  Sub-ion KAW (beta_e=0.4, tau=1): R_Bn={R_kaw_psp:.4f} (1/R={1/R_kaw_psp:.4f}), C_par={C_kaw_psp:.4f}  [PASS]")

    # -------------------------------------------------------------------------
    # SECTION 2: Linear Collisionless Gyrokinetic Dispersion -- BOTH
    #            (I) Exact 2-Species Kinetic-Ion GK (Howes et al. 2006) AND
    #            (II) Unmagnetized Adiabatic-Ion GK Limit
    # -------------------------------------------------------------------------
    print("\n[2] Linear Collisionless Gyrokinetic Dispersion: Exact 2-Species Kinetic Ions vs. Unmagnetized Adiabatic Ions")
    k_gk = np.unique(np.concatenate([
        np.geomspace(0.05, 1.5, 45),
        np.linspace(1.52, 3.2, 85),
        np.geomspace(3.25, 100.0, 120),
        [np.sqrt(beta_e_psp), 1.0, 1.5, 1.75, 1.90, 2.0, 2.5, 3.0, 5.0, 10.0, 25.0, 100.0, 1000.0],
    ]))
    xi_ad, dn_ad, bp_ad, bz_ad, max_res_ad = solve_gk_branch(k_gk, beta_e_psp, tau_psp, kinetic_ions=False)
    xi_2s, dn_2s, bp_2s, bz_2s, max_res_2s = solve_gk_branch(k_gk, beta_e_psp, tau_psp, kinetic_ions=True)
    assert max_res_ad < 1e-11 and max_res_2s < 1e-5

    damp_ad = -xi_ad.imag / xi_ad.real
    R_lin_ad = (np.abs(bp_ad)**2 + np.abs(bz_ad)**2) / np.abs(dn_ad)**2
    C_lin_ad = np.abs(bz_ad)**2 / np.abs(bp_ad)**2

    damp_2s = -xi_2s.imag / xi_2s.real
    R_lin_2s = (np.abs(bp_2s)**2 + np.abs(bz_2s)**2) / np.abs(dn_2s)**2
    C_lin_2s = np.abs(bz_2s)**2 / np.abs(bp_2s)**2

    i_de1 = np.argmin(np.abs(k_gk - np.sqrt(beta_e_psp)))
    i_re1 = np.argmin(np.abs(k_gk - 1.0))
    i_re175 = np.argmin(np.abs(k_gk - 1.75))
    i_re190 = np.argmin(np.abs(k_gk - 1.90))
    i_re2 = np.argmin(np.abs(k_gk - 2.0))
    i_re25 = np.argmin(np.abs(k_gk - 2.5))
    i_re3 = np.argmin(np.abs(k_gk - 3.0))
    i_re5 = np.argmin(np.abs(k_gk - 5.0))
    i_re10 = np.argmin(np.abs(k_gk - 10.0))
    i_re100 = np.argmin(np.abs(k_gk - 100.0))
    i_re1000 = np.argmin(np.abs(k_gk - 1000.0))

    # Omitted magnetized-ion exponential factor at adiabatic-ion k_re = 3 root
    xi_i_at_ad3 = xi_ad[i_re3] * np.sqrt(MI_ME / tau_psp)
    re_neg_xii2 = float(np.real(-xi_i_at_ad3**2))
    log10_ion_exp = re_neg_xii2 / np.log(10.0)
    assert 375.0 < log10_ion_exp < 377.0
    print(f"  Omitted magnetized-ion factor at adiabatic k_re=3 root: xi_i={xi_i_at_ad3.real:.4f}{xi_i_at_ad3.imag:+.4f}i, "
          f"Re(-xi_i^2)={re_neg_xii2:.2f}, |exp(-xi_i^2)|=10^{log10_ion_exp:.2f}  [PASS]")

    # Exact crossings of -gamma/omega_r = 1
    k_cross_ad = float(np.interp(1.0, damp_ad[:i_re100], k_gk[:i_re100]))
    idx_c2 = np.where(damp_2s >= 1.0)[0][0]
    k_cross_2s = float(np.interp(1.0, [damp_2s[idx_c2 - 1], damp_2s[idx_c2]], [k_gk[idx_c2 - 1], k_gk[idx_c2]]))
    assert 1.90 < k_cross_ad < 1.94
    assert 2.85 < k_cross_2s < 2.98
    assert 0.9990 < damp_2s[i_re2] < 1.0000 and 0.9999 < damp_2s[i_re3] < 1.0002
    assert 1.240 < damp_ad[i_re3] < 1.250

    print(f"  PSP (beta_e=0.4, tau=1) KAW branch comparison (max |det|: ad={max_res_ad:.1e}, 2sp={max_res_2s:.1e}):")
    print(f"    {'k_re':>8} | {'2sp -g/w':>9} {'2sp R_Bn':>9} {'2sp C_par':>9} | {'ad -g/w':>8} {'ad R_Bn':>9} {'ad C_par':>9}")
    for lbl, idx in [
        ("de=1", i_de1), ("1.0", i_re1), ("1.75", i_re175), ("1.90", i_re190),
        ("2.0", i_re2), ("2.5", i_re25), ("3.0", i_re3), ("5.0", i_re5),
        ("10.0", i_re10), ("100.0", i_re100), ("1000.0", i_re1000),
    ]:
        print(f"    {lbl:>8} | {damp_2s[idx]:9.6f} {R_lin_2s[idx]:9.5f} {C_lin_2s[idx]:9.5f} | "
              f"{damp_ad[idx]:8.5f} {R_lin_ad[idx]:9.5f} {C_lin_ad[idx]:9.5f}")
    print(f"    Crossing -g/w = 1.000: unmagnetized adiabatic-ion at k_re = {k_cross_ad:.3f}; "
          f"exact 2-species magnetized GK at k_re = {k_cross_2s:.3f} (pinned near 1.000 for k_re >= 1.92)")

    # Agreement below Stokes bend
    mask_lo = (k_gk >= 0.6) & (k_gk <= 1.75)
    max_lo_diff = float(np.max(np.abs(xi_2s[mask_lo] - xi_ad[mask_lo]) / np.abs(xi_ad[mask_lo])))
    diff_190 = float(abs(xi_2s[i_re190] - xi_ad[i_re190]) / abs(xi_ad[i_re190]))
    assert max_lo_diff < 0.005 and diff_190 < 0.002
    print(f"    Below Stokes bend: max rel diff in [0.6, 1.75] = {max_lo_diff:.2e}; at k_re=1.90 = {diff_190:.2e}  [PASS]")

    # Verify BOTH large-k asymptotic laws
    # (a) Unmagnetized adiabatic-ion A(xi_e)=0 Landau tower at k_re=100
    K100 = (1.0 + tau_psp) / (tau_psp * Gamma0(0.5 * 100.0**2))
    L100 = np.log((1.0 + tau_psp) / (2.0 * tau_psp) * 100.0)
    y_a = np.sqrt(L100 - 0.5 * np.log(L100))
    x_a = (0.5 * np.pi + np.arctan(y_a / (0.5 * np.pi / y_a))) / (2.0 * y_a)
    y_a = np.sqrt(np.log((K100 - 1.0) / (2.0 * np.sqrt(np.pi) * np.hypot(x_a, y_a))) + x_a**2)
    x_a = (0.5 * np.pi + np.arctan(y_a / x_a)) / (2.0 * y_a)
    asy_err_ad100 = abs(xi_ad[i_re100] - (x_a - 1j * y_a)) / abs(xi_ad[i_re100])
    assert asy_err_ad100 < 0.01

    # (b) Exact 2-species magnetized GK ion-Stokes-line law at k_re=100 and 1000
    xi_i100 = xi_2s[i_re100] * np.sqrt(MI_ME / tau_psp)
    xi_i1000 = xi_2s[i_re1000] * np.sqrt(MI_ME / tau_psp)
    pred_2s_100 = 1.0 + np.log((1.0 + tau_psp) * 100.0 * np.sqrt(tau_psp * MI_ME) / (2.0 * abs(xi_i100))) / (2.0 * xi_i100.real**2)
    pred_2s_1000 = 1.0 + np.log((1.0 + tau_psp) * 1000.0 * np.sqrt(tau_psp * MI_ME) / (2.0 * abs(xi_i1000))) / (2.0 * xi_i1000.real**2)
    err_2s_100 = abs(damp_2s[i_re100] - pred_2s_100)
    err_2s_1000 = abs(damp_2s[i_re1000] - pred_2s_1000)
    k2R_2s_1000 = (1000.0**2) * R_lin_2s[i_re1000]
    pref_2s_R = (1.0 + tau_psp)**2 * beta_e_psp**2 * abs(xi_2s[i_re1000])**2
    assert err_2s_100 < 1e-5 and err_2s_1000 < 5e-6
    assert abs(k2R_2s_1000 - pref_2s_R) / pref_2s_R < 0.01
    print(f"    Large-k asymptotics: adiabatic A(xi_e)=0 @k=100 err={asy_err_ad100:.2e}; "
          f"2sp Stokes-line @k=100,1000 err=({err_2s_100:.1e},{err_2s_1000:.1e}); "
          f"2sp k^2*R(1000)={k2R_2s_1000:.4f} (pred {pref_2s_R:.4f})  [PASS]")

    # Argument-Principle zero counts for BOTH exact 2-species kinetic ions AND adiabatic ions
    for lbl_ap, ki_flag in [("2-species kinetic ions", True), ("unmag adiabatic ions", False)]:
        w03_03 = count_gk_zeros_wedge(0.3, beta_e_psp, tau_psp, None, 0.3, kinetic_ions=ki_flag)
        w03_de = count_gk_zeros_wedge(np.sqrt(beta_e_psp), beta_e_psp, tau_psp, None, 0.3, kinetic_ions=ki_flag)
        w05_1 = count_gk_zeros_wedge(1.0, beta_e_psp, tau_psp, None, 0.5, kinetic_ions=ki_flag)
        w05_3 = count_gk_zeros_wedge(3.0, beta_e_psp, tau_psp, None, 0.5, kinetic_ions=ki_flag)
        w05_10 = count_gk_zeros_wedge(10.0, beta_e_psp, tau_psp, None, 0.5, kinetic_ions=ki_flag)
        w07_15 = count_gk_zeros_wedge(1.5, beta_e_psp, tau_psp, None, 0.7, kinetic_ions=ki_flag)
        w07_5 = count_gk_zeros_wedge(5.0, beta_e_psp, tau_psp, None, 0.7, kinetic_ions=ki_flag)
        assert abs(w03_03 - 1.0) < 0.02
        assert all(abs(w) < 0.02 for w in [w03_de, w05_1, w05_3, w05_10, w07_15, w07_5])
        print(f"  Argument-Principle ({lbl_ap}): N(<0.3; k=0.3,de=1)=({w03_03:.2f},{w03_de:.2f}), "
              f"N(<0.5; k=1,3,10)=({w05_1:.2f},{w05_3:.2f},{w05_10:.2f}), N(<0.7; k=1.5,5)=({w07_15:.2f},{w07_5:.2f})  [PASS]")

    # (beta_e, tau) Phase Diagram & Howes (2008) Free-KAW Flux Survival in BOTH regimes
    print("\n  (beta_e, tau) Phase Diagram & Howes (2008) Free-KAW Flux Survival [2-species kinetic vs. adiabatic]:")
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
    k_ph_base = np.unique(np.concatenate([np.geomspace(0.02, 1.5, 55), np.linspace(1.52, 3.0, 65)]))
    psp_s = {}
    for name, be, ta in regimes:
        k_ph = np.unique(np.concatenate([k_ph_base, [np.sqrt(be), 1.0, 3.0]]))
        dlnk_ph = np.diff(np.log(k_ph))
        jd = np.argmin(np.abs(k_ph - np.sqrt(be)))
        j1 = np.argmin(np.abs(k_ph - 1.0))
        j3 = np.argmin(np.abs(k_ph - 3.0))
        xi_amgm = 1.0 / (np.sqrt(be) + np.sqrt(be + 2.0 / ta))

        xi_p2, _, _, _, _ = solve_gk_branch(k_ph, be, ta, kinetic_ions=True)
        dr2 = -xi_p2.imag / xi_p2.real
        c2 = np.concatenate([[0.0], np.cumsum(0.5 * (dr2[:-1] + dr2[1:]) * dlnk_ph)])
        s1_2_c2, s3_2_c2 = np.exp(-4.0 * c2[j1]), np.exp(-4.0 * c2[j3])
        s1_2_c6, s3_2_c6 = np.exp(-12.0 * c2[j1]), np.exp(-12.0 * c2[j3])

        xi_pa, _, _, _, _ = solve_gk_branch(k_ph, be, ta, kinetic_ions=False)
        dra = -xi_pa.imag / xi_pa.real
        ca = np.concatenate([[0.0], np.cumsum(0.5 * (dra[:-1] + dra[1:]) * dlnk_ph)])
        s1_a_c2, s3_a_c2 = np.exp(-4.0 * ca[j1]), np.exp(-4.0 * ca[j3])
        s1_a_c6, s3_a_c6 = np.exp(-12.0 * ca[j1]), np.exp(-12.0 * ca[j3])

        if name.startswith("PSP mean"):
            psp_s = {
                "2s_c2": (s1_2_c2, s3_2_c2), "2s_c6": (s1_2_c6, s3_2_c6),
                "ad_c2": (s1_a_c2, s3_a_c2), "ad_c6": (s1_a_c6, s3_a_c6),
            }
        print(f"    {name:<21} (b={be:4.2f},t={ta:4.1f}) xi_AMGM={xi_amgm:.3f} | "
              f"2sp: -g/w=({dr2[jd]:.3f},{dr2[j1]:.3f},{dr2[j3]:.3f}) S[C=2]=({s1_2_c2:.2e},{s3_2_c2:.2e}) | "
              f"ad: -g/w(3)={dra[j3]:.3f} S[C=2](3)={s3_a_c2:.2e}")
    assert psp_s["2s_c2"][0] < 0.05 and psp_s["2s_c2"][1] < 1.2e-3
    assert psp_s["2s_c6"][0] < 1.5e-4 and psp_s["2s_c6"][1] < 1.5e-9
    assert psp_s["ad_c2"][0] < 0.05 and psp_s["ad_c2"][1] < 1e-3
    assert psp_s["ad_c6"][0] < 1.5e-4 and psp_s["ad_c6"][1] < 1e-9
    print(f"  PSP fiducial C=6 survival: 2sp=({psp_s['2s_c6'][0]:.2e}, {psp_s['2s_c6'][1]:.2e}); "
          f"ad=({psp_s['ad_c6'][0]:.2e}, {psp_s['ad_c6'][1]:.2e})  [PASS]")

    # -------------------------------------------------------------------------
    # SECTION 3: Full Hot-Plasma Stix Vlasov-Maxwell Benchmarks (Explicit
    #            Magnetized vs. Unmagnetized Kinetic Ions), k_par/k_perp
    #            Validity Window, & Whistler/Bernstein/Lower-Hybrid Audit
    # -------------------------------------------------------------------------
    print("\n[3] Full Stix Vlasov-Maxwell Benchmarks (Magnetized vs. Unmagnetized Ions) & Mode Audit")

    # 3A. Exact MAGNETIZED Stix VM (retaining ALL ion harmonics) vs 2-species GK at theta = 89.999 deg (w << Omi)
    th89999 = np.deg2rad(89.999)
    r89999 = 1.0 / np.tan(th89999)
    mag_vm_diffs = []
    for k_chk, idx_chk in [(1.0, i_re1), (2.0, i_re2), (3.0, i_re3)]:
        kz = k_chk * r89999
        wg = xi_2s[idx_chk] * kz
        sv = root(
            lambda xy: [
                vm_det_equil(xy[0] + 1j * xy[1], k_chk, kz, beta_par_e=beta_e_psp, tau_par=tau_psp,
                             vthe_over_c=0.01, ion_mode="magnetized").real,
                vm_det_equil(xy[0] + 1j * xy[1], k_chk, kz, beta_par_e=beta_e_psp, tau_par=tau_psp,
                             vthe_over_c=0.01, ion_mode="magnetized").imag,
            ],
            [wg.real, wg.imag],
            method="hybr",
            tol=1e-14,
        )
        xi_vm = (sv.x[0] + 1j * sv.x[1]) / kz
        rel = abs(xi_vm - xi_2s[idx_chk]) / abs(xi_2s[idx_chk])
        mag_vm_diffs.append(rel)
    assert max(mag_vm_diffs) < 5e-5
    print(f"  [3A] Full MAGNETIZED Stix VM (all ion harmonics) vs 2-species GK at theta=89.999 deg (w<<Omi): "
          f"k_re=(1,2,3) rel_diff=({mag_vm_diffs[0]:.2e}, {mag_vm_diffs[1]:.2e}, {mag_vm_diffs[2]:.2e})  [PASS]")

    # 3B. Explicit k_par/k_perp validity window for the unmagnetized, adiabatic-ion regime
    #     m_e/m_i / (k_re |xi_e|) << k_par/k_perp << min(sqrt(m_e tau / m_i), 1/k_re) / |xi_e|
    print("  [3B] Unmagnetized Adiabatic-Ion Validity Window vs Unmagnetized Kinetic-Ion Stix VM:")
    for k_w, idx_w in [(1.0, i_re1), (2.0, i_re2), (3.0, i_re3)]:
        xabs = abs(xi_ad[idx_w])
        r_lo = (1.0 / MI_ME) / (k_w * xabs)
        r_hi = min(np.sqrt(tau_psp / MI_ME), 1.0 / k_w) / xabs
        print(f"    k_re={k_w:.1f} (|xi_ad|={xabs:.3f}): {r_lo:.2e} << k_par/k_perp << {r_hi:.2e}")
    # Direct comparison against unmagnetized kinetic-ion Stix VM across k_par/k_perp = 3e-4, 1e-3, 3e-3, 5e-3
    k_win_chk = np.array([np.sqrt(beta_e_psp), 1.0, 2.0, 3.0, 5.0, 10.0])
    idx_win_ad = [np.argmin(np.abs(k_gk - kc)) for kc in k_win_chk]
    for r_sw in [3e-4, 1e-3, 3e-3, 5e-3]:
        xi_uw, R_uw, C_uw = solve_unmag_vm_branch(k_win_chk, r_sw, beta_e_psp, tau_psp)
        rel_max = float(np.max(np.abs(xi_uw - xi_ad[idx_win_ad]) / np.abs(xi_ad[idx_win_ad])))
        w3 = xi_uw[3] * (3.0 * r_sw)
        z3 = abs(w3) / (np.hypot(3.0, 3.0 * r_sw) * np.sqrt(tau_psp / MI_ME))
        print(f"    k_par/k_perp={r_sw:.1e}: max rel_err(xi vs ad, k in [0.63,10])={rel_max:.2%}; "
              f"at k_re=3: |w|/Omi={abs(w3)*MI_ME:5.2f}, |zeta_i|={z3:.3f}, -g/w={-xi_uw[3].imag/xi_uw[3].real:.4f}, C_par={C_uw[3]:.4f}")
        if r_sw == 1e-3:
            assert rel_max < 0.015
        if r_sw == 3e-3:
            assert rel_max < 0.04
    # Formal unmagnetized-ion convergence at k_re=1 as theta -> 90 deg
    rel_unm_conv = []
    for th_deg in [89.9, 89.99, 89.999]:
        kz = 1.0 / np.tan(np.deg2rad(th_deg))
        wg = xi_ad[i_re1] * kz
        su = root(
            lambda xy: [
                vm_det_equil(xy[0] + 1j * xy[1], 1.0, kz, beta_par_e=beta_e_psp, tau_par=tau_psp,
                             vthe_over_c=0.01, ion_mode="unmagnetized").real,
                vm_det_equil(xy[0] + 1j * xy[1], 1.0, kz, beta_par_e=beta_e_psp, tau_par=tau_psp,
                             vthe_over_c=0.01, ion_mode="unmagnetized").imag,
            ],
            [wg.real, wg.imag],
            method="hybr",
            tol=1e-14,
        )
        rel_unm_conv.append(abs((su.x[0] + 1j * su.x[1]) / kz - xi_ad[i_re1]) / abs(xi_ad[i_re1]))
    assert rel_unm_conv[-1] < 5e-4
    # Gordeyev gyro-echo collisionless threshold at k_re = 3: 2*y_e / (pi*tau*k_re)
    echo_r_thresh = 2.0 * (-xi_ad[i_re3].imag) / (np.pi * tau_psp * 3.0)
    assert 0.24 < echo_r_thresh < 0.25
    print(f"    Formal unmag-ion VM -> ad-GK at k_re=1 (89.9,89.99,89.999 deg): "
          f"({rel_unm_conv[0]:.2e}, {rel_unm_conv[1]:.2e}, {rel_unm_conv[2]:.2e}); "
          f"uniform-B0 gyro-echo threshold k_par/k_perp={echo_r_thresh:.3f}  [PASS]")

    # 3C. Whistler, Electron Bernstein, & Oblique Electrostatic Lower-Hybrid Audit
    # Note: for whistlers & Bernstein modes, omega >> Omega_i and omega >> k v_ti, so ions are
    # unmagnetized & nearly immobile (|chi_i/chi_e| ~ m_e/m_i ~ 5e-4).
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
                    vm_det_equil(xy[0] + 1j * xy[1], kp, kz, beta_par_e=beta_e_psp, tau_par=tau_psp,
                                 vthe_over_c=0.01, N_harm_e=20, ion_mode="unmagnetized").real,
                    vm_det_equil(xy[0] + 1j * xy[1], kp, kz, beta_par_e=beta_e_psp, tau_par=tau_psp,
                                 vthe_over_c=0.01, N_harm_e=20, ion_mode="unmagnetized").imag,
                ],
                [wg.real, wg.imag],
                method="hybr",
                tol=1e-12,
            )
            w = sol_w.x[0] + 1j * sol_w.x[1]
            res_w = abs(vm_det_equil(w, kp, kz, beta_par_e=beta_e_psp, tau_par=tau_psp,
                                     vthe_over_c=0.01, N_harm_e=20, ion_mode="unmagnetized"))
            if res_w < 1e-8 and w.real > 0.005 and -w.imag / w.real < 5.0:
                wg = w
                for kt in k_targets:
                    if abs(ktot - kt) / kt < 0.03:
                        dr = -w.imag / w.real
                        D = vm_D_explicit(w, kp, kz, beta_par_e=beta_e_psp, tau_par=tau_psp,
                                          vthe_over_c=0.01, N_harm_e=20, ion_mode="unmagnetized")
                        rn = np.linalg.norm(D, axis=1, keepdims=True)
                        _, _, Vh = np.linalg.svd(D / rn)
                        E = Vh[-1].conj()
                        kvec = np.array([kp, 0.0, kz])
                        Ke = stix_K_explicit(w, kp, kz, beta_par_e=beta_e_psp, tau_par=tau_psp,
                                             vthe_over_c=0.01, N_harm_e=20, ion_mode="none") - np.eye(3)
                        dne_dB = (w * 0.01**2 / beta_e_psp) * (kvec @ (Ke @ E)) / np.linalg.norm(np.cross(kvec, E))
                        nB_n = abs(dne_dB)**2 * R_kaw_psp
                        if dr < min_wh[kt][0] and nB_n < 0.5:
                            min_wh[kt] = (dr, th_deg, nB_n)
            elif res_w > 1e-3:
                break
    for kt in k_targets:
        dr, thb, nb = min_wh[kt]
        print(f"  [3C] Whistler min(-g/w) at k*rho_e={kt:.1f}: {dr:.3f} (theta={thb:.0f} deg), (dn/dB)^2_n={nb:.4f}")
    assert min_wh[1.0][0] > 0.28 and min_wh[1.5][0] > 0.48 and min_wh[2.0][0] > 0.62 and min_wh[2.5][0] > 0.75
    assert all(min_wh[kt][2] < 0.07 for kt in k_targets)

    # Electron Bernstein n=1 mode at theta=89.9 deg
    th_eb = np.deg2rad(89.9)
    wg_eb = 1.71 - 1e-4j
    for kr in [1.0, 2.0, 3.0]:
        kp, kz = kr * np.sin(th_eb), kr * np.cos(th_eb)
        sol_eb = root(
            lambda xy: [
                vm_det_equil(xy[0] + 1j * xy[1], kp, kz, beta_par_e=beta_e_psp, tau_par=tau_psp,
                             vthe_over_c=0.01, N_harm_e=15, ion_mode="unmagnetized").real,
                vm_det_equil(xy[0] + 1j * xy[1], kp, kz, beta_par_e=beta_e_psp, tau_par=tau_psp,
                             vthe_over_c=0.01, N_harm_e=15, ion_mode="unmagnetized").imag,
            ],
            [wg_eb.real, wg_eb.imag],
            method="hybr",
            tol=1e-13,
        )
        w = sol_eb.x[0] + 1j * sol_eb.x[1]
        wg_eb = w
        D = vm_D_explicit(w, kp, kz, beta_par_e=beta_e_psp, tau_par=tau_psp,
                          vthe_over_c=0.01, N_harm_e=15, ion_mode="unmagnetized")
        rn = np.linalg.norm(D, axis=1, keepdims=True)
        _, _, Vh = np.linalg.svd(D / rn)
        E = Vh[-1].conj()
        kvec = np.array([kp, 0.0, kz])
        Ke = stix_K_explicit(w, kp, kz, beta_par_e=beta_e_psp, tau_par=tau_psp,
                             vthe_over_c=0.01, N_harm_e=15, ion_mode="none") - np.eye(3)
        dne_dB = (w * 0.01**2 / beta_e_psp) * (kvec @ (Ke @ E)) / np.linalg.norm(np.cross(kvec, E))
        nB_eb = abs(dne_dB)**2 * R_kaw_psp
        assert w.real > 1.0 and nB_eb < 1e-3
        print(f"  [3C] Electron Bernstein (n=1, k_re={kr:.1f}): w/Omega_e={w.real:.4f}, (dn/dB)^2_n={nB_eb:.2e}, w/(k_perp V_rl)~{w.real/(kp*0.1):.1f}")

    # Oblique electrostatic lower-hybrid / ion-acoustic branch outside the adiabatic-ion window (k_par/k_perp ~ 0.02-0.03)
    for k_lh, g_lh in [(2.0, 0.075 - 0.020j), (3.0, 0.107 - 0.034j)]:
        r_lh = 0.02
        kz_lh = k_lh * r_lh
        s_lh = root(
            lambda xy: [
                vm_det_equil(xy[0] + 1j * xy[1], k_lh, kz_lh, beta_par_e=beta_e_psp, tau_par=tau_psp,
                             vthe_over_c=0.01, N_harm_e=20, ion_mode="unmagnetized").real,
                vm_det_equil(xy[0] + 1j * xy[1], k_lh, kz_lh, beta_par_e=beta_e_psp, tau_par=tau_psp,
                             vthe_over_c=0.01, N_harm_e=20, ion_mode="unmagnetized").imag,
            ],
            [g_lh.real, g_lh.imag],
            method="hybr",
            tol=1e-13,
        )
        w_lh = s_lh.x[0] + 1j * s_lh.x[1]
        D_lh = vm_D_explicit(w_lh, k_lh, kz_lh, beta_par_e=beta_e_psp, tau_par=tau_psp,
                             vthe_over_c=0.01, N_harm_e=20, ion_mode="unmagnetized")
        rn = np.linalg.norm(D_lh, axis=1, keepdims=True)
        _, _, Vh = np.linalg.svd(D_lh / rn)
        E_lh = Vh[-1].conj()
        kvec = np.array([k_lh, 0.0, kz_lh])
        Ke = stix_K_explicit(w_lh, k_lh, kz_lh, beta_par_e=beta_e_psp, tau_par=tau_psp,
                             vthe_over_c=0.01, N_harm_e=20, ion_mode="none") - np.eye(3)
        dne_dB = (w_lh * 0.01**2 / beta_e_psp) * (kvec @ (Ke @ E_lh)) / np.linalg.norm(np.cross(kvec, E_lh))
        nB_lh = abs(dne_dB)**2 * R_kaw_psp
        assert nB_lh > 80.0
        print(f"  [3C] Oblique lower-hybrid/IA (k_re={k_lh:.1f}, k_par/k_perp=0.02): w/Omega_e={w_lh.real:.4f}{w_lh.imag:+.4f}i, "
              f"-g/w={-w_lh.imag/w_lh.real:.3f}, (dn/dB)^2_n={nB_lh:.1f} (electrostatic)  [PASS]")

    # -------------------------------------------------------------------------
    # SECTION 4: Conditional Finite-(k_perp * rho_e) EEC Closures,
    #            Closure-to-Closure Spread, C_par, & Cross-Coherence
    # -------------------------------------------------------------------------
    print("\n[4] Conditional Finite-(k_perp rho_e) EEC Closures & Closure-Spread Audit")
    ks_loc = np.geomspace(0.4, 50.0, 450)
    RG_loc, CG_loc, cohG_loc = R_Bn_gibbs(ks_loc, beta_e_psp, tau_psp, return_coherence=True)
    Rgw_loc, Cgw_loc, cohgw_loc = R_Bn_g_white_noise(ks_loc, beta_e_psp, tau_psp, return_coherence=True)
    Rgp_loc, Cgp_loc, cohgp_loc = R_Bn_g_phase_mixed(ks_loc, beta_e_psp, tau_psp, kernel="exp", c_v=1.0, return_coherence=True)
    Rlin_ad_loc = np.exp(np.interp(np.log(ks_loc), np.log(k_gk), np.log(R_lin_ad)))
    Clin_ad_loc = np.exp(np.interp(np.log(ks_loc), np.log(k_gk), np.log(C_lin_ad)))
    Rlin_2s_loc = np.exp(np.interp(np.log(ks_loc), np.log(k_gk), np.log(R_lin_2s)))
    Clin_2s_loc = np.exp(np.interp(np.log(ks_loc), np.log(k_gk), np.log(C_lin_2s)))

    da_G = np.gradient(np.log(RG_loc), np.log(ks_loc))
    da_gw = np.gradient(np.log(Rgw_loc), np.log(ks_loc))
    da_gp = np.gradient(np.log(Rgp_loc), np.log(ks_loc))
    da_ad = np.gradient(np.log(Rlin_ad_loc), np.log(ks_loc))
    da_2s = np.gradient(np.log(Rlin_2s_loc), np.log(ks_loc))

    print(f"  {'k_rhoe':>6} {'k_de':>5} | {'da(G)':>6} {'C(G)':>5} | {'da(gw)':>6} {'C(gw)':>5} | "
          f"{'da(gp)':>6} {'C(gp)':>5} | {'da(ad)':>7} {'C(ad)':>6} | {'C(2sp)':>7} | {'max/min R':>9}")
    lnk_loc = np.log(ks_loc)
    for kt in [np.sqrt(beta_e_psp), 1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 25.0]:
        lnkt = np.log(kt)
        r3 = [float(np.interp(lnkt, lnk_loc, arr)) for arr in (RG_loc, Rgw_loc, Rgp_loc)]
        print(f"  {kt:6.3f} {kt/np.sqrt(beta_e_psp):5.2f} | "
              f"{float(np.interp(lnkt, lnk_loc, da_G)):6.3f} {float(np.interp(lnkt, lnk_loc, CG_loc)):5.2f} | "
              f"{float(np.interp(lnkt, lnk_loc, da_gw)):6.3f} {float(np.interp(lnkt, lnk_loc, Cgw_loc)):5.2f} | "
              f"{float(np.interp(lnkt, lnk_loc, da_gp)):6.3f} {float(np.interp(lnkt, lnk_loc, Cgp_loc)):5.2f} | "
              f"{float(np.interp(lnkt, lnk_loc, da_ad)):7.3f} {float(np.interp(lnkt, lnk_loc, Clin_ad_loc)):6.4f} | "
              f"{float(np.interp(lnkt, lnk_loc, Clin_2s_loc)):7.5f} | {max(r3)/min(r3):8.3f}x")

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

    cpar_sep_G_ad = float(np.interp(np.log(3.0), lnk_loc, CG_loc)) / C_lin_ad[i_re3]
    cpar_sep_gp_ad = float(np.interp(np.log(3.0), lnk_loc, Cgp_loc)) / C_lin_ad[i_re3]
    cpar_sep_G_2s = float(np.interp(np.log(3.0), lnk_loc, CG_loc)) / C_lin_2s[i_re3]
    cpar_sep_gp_2s = float(np.interp(np.log(3.0), lnk_loc, Cgp_loc)) / C_lin_2s[i_re3]
    assert cpar_sep_G_ad > 60.0 and cpar_sep_G_2s > 150.0
    print(f"  Noise-free C_par separation at k_re=3.0 (EEC / linear KAW): "
          f"vs ad-ion (Gibbs={cpar_sep_G_ad:.1f}x, pm={cpar_sep_gp_ad:.1f}x); "
          f"vs 2sp-GK (Gibbs={cpar_sep_G_2s:.1f}x, pm={cpar_sep_gp_2s:.1f}x)  [PASS]")

    rp_summary = []
    for rp in [0.25, 0.50, 1.00]:
        _, c3_rp = R_Bn_g_white_noise(3.0, beta_e_psp, tau_psp, r_par=rp)
        rp_summary.append(f"r_par={rp:.2f}->C_par(3)={c3_rp:.3f}")
    print(f"  Canonical-g_e r_par sensitivity: {', '.join(rp_summary)}")

    k_lo, k_hi_ch = np.sqrt(beta_e_psp), 4.0 * np.sqrt(beta_e_psp)
    da_chord_G = np.log(R_Bn_gibbs(k_hi_ch, beta_e_psp, tau_psp)[0] / R_Bn_gibbs(k_lo, beta_e_psp, tau_psp)[0]) / np.log(k_hi_ch / k_lo)
    da_chord_gw = np.log(R_Bn_g_white_noise(k_hi_ch, beta_e_psp, tau_psp)[0] / R_Bn_g_white_noise(k_lo, beta_e_psp, tau_psp)[0]) / np.log(k_hi_ch / k_lo)
    Rlin_lo = float(np.exp(np.interp(np.log(k_lo), np.log(k_gk), np.log(R_lin_ad))))
    Rlin_hi = float(np.exp(np.interp(np.log(k_hi_ch), np.log(k_gk), np.log(R_lin_ad))))
    da_chord_ad = np.log(Rlin_hi / Rlin_lo) / np.log(k_hi_ch / k_lo)
    sens_vals = []
    for kern, cv in [("exp", 0.5), ("exp", 1.0), ("exp", 2.0), ("gauss", 1.0), ("lorentz", 1.0)]:
        r_lo, _ = R_Bn_g_phase_mixed(k_lo, beta_e_psp, tau_psp, c_v=cv, kernel=kern)
        r_hi, _ = R_Bn_g_phase_mixed(k_hi_ch, beta_e_psp, tau_psp, c_v=cv, kernel=kern)
        sens_vals.append(np.log(r_hi / r_lo) / np.log(k_hi_ch / k_lo))
    assert -1.35 < da_chord_G < -1.10 and -0.95 < da_chord_gw < -0.75 and -0.92 < da_chord_ad < -0.80
    print(f"  Noise-free chord Delta_alpha over k_de in [1, 4] (k_re in [{k_lo:.2f}, {k_hi_ch:.2f}]):")
    print(f"    Linear KAW (unmag ad-ion)={da_chord_ad:.3f} | Gibbs={da_chord_G:.3f}, g-wn={da_chord_gw:.3f}, "
          f"g-pm(5 variants)={[round(float(v), 3) for v in sens_vals]}  [PASS]")

    print("  Squared cross-coherence gamma^2(dn_e, dB_par) (coherent linear KAW = 1.000):")
    for kt in [np.sqrt(beta_e_psp), 1.0, 2.0, 3.0, 5.0]:
        lnkt = np.log(kt)
        print(f"    k_re={kt:5.2f}: Gibbs={float(np.interp(lnkt, lnk_loc, cohG_loc)):.3f}, "
              f"g-wn={float(np.interp(lnkt, lnk_loc, cohgw_loc)):.3f}, g-pm={float(np.interp(lnkt, lnk_loc, cohgp_loc)):.3f}")
    assert float(np.interp(np.log(3.0), lnk_loc, cohgp_loc)) < 0.10

    # -------------------------------------------------------------------------
    # SECTION 5: Observational Degeneracy at PSP SNR=50 & Degeneracy-Breaking
    #            Predictions (All Ion Regimes: Unmag Ad-Ion, Unmag Kinetic-Ion
    #            VM at Solar-Wind k_par/k_perp, and Exact 2-Species GK)
    # -------------------------------------------------------------------------
    print("\n[5] PSP SNR=50 Observational Degeneracy Test & Degeneracy-Breaking Predictions")
    f_b = 100.0
    f_lin = np.linspace(10.0, 10000.0, 100000)
    f_log = np.geomspace(10.0, 50000.0, 30000)

    Pn_m5 = mondal_bi_powerlaw(f_lin, f_b, -8.0 / 3.0, -10.0 / 3.0, 0.2)
    Pb_m5 = mondal_bi_powerlaw(f_lin, f_b, -8.0 / 3.0, -16.0 / 3.0, 0.2)
    sl_m5_n, _ = fit_slope_snr_window(f_lin, Pn_m5, np.full_like(f_lin, 1.0 / 500.0), f_b)
    sl_m5_b, _ = fit_slope_snr_window(f_lin, Pb_m5, psp_scm_noise(f_lin, f_b, 50.0), f_b)
    assert abs(sl_m5_n - (-3.09)) < 0.04 and abs(sl_m5_b - (-4.72)) < 0.07
    print(f"  Mondal Fig. 5 benchmark: n(SNR=500,s=0.2)={sl_m5_n:.2f} (pub: -3.09), "
          f"B(SNR=50,s=0.2)={sl_m5_b:.2f} (pub: -4.72)  [PASS]")

    idx_fb_lin = np.argmin(np.abs(f_lin - f_b))
    idx_fb_log = np.argmin(np.abs(f_log - f_b))

    # Compute beta_e = 0.33 branches (adiabatic, 2-species GK, and unmagnetized kinetic-ion VM at 1e-3, 3e-3)
    k_gk33 = k_gk[k_gk <= 100.0]
    _, dn_ad33, bp_ad33, bz_ad33, _ = solve_gk_branch(k_gk33, 0.33, tau_psp, kinetic_ions=False)
    R_ad_33 = (np.abs(bp_ad33)**2 + np.abs(bz_ad33)**2) / np.abs(dn_ad33)**2
    C_ad_33 = np.abs(bz_ad33)**2 / np.abs(bp_ad33)**2
    _, dn_2s33, bp_2s33, bz_2s33, _ = solve_gk_branch(k_gk33, 0.33, tau_psp, kinetic_ions=True)
    R_2s_33 = (np.abs(bp_2s33)**2 + np.abs(bz_2s33)**2) / np.abs(dn_2s33)**2

    k_u_grid = np.unique(np.concatenate([np.geomspace(0.02, 25.0, 90), [np.sqrt(0.4), np.sqrt(0.33), 1.0, 2.0, 3.0, 5.0, 10.0]]))
    xi_u1e3_40, R_u1e3_40, C_u1e3_40 = solve_unmag_vm_branch(k_u_grid, 1e-3, 0.40, tau_psp)
    xi_u3e3_40, R_u3e3_40, C_u3e3_40 = solve_unmag_vm_branch(k_u_grid, 3e-3, 0.40, tau_psp)
    _, R_u1e3_33, _ = solve_unmag_vm_branch(k_u_grid, 1e-3, 0.33, tau_psp)
    _, R_u3e3_33, _ = solve_unmag_vm_branch(k_u_grid, 3e-3, 0.33, tau_psp)

    # Check crossings and flux survival for unmagnetized kinetic-ion VM at 1e-3, 3e-3
    for r_lbl, xiu in [("1e-3", xi_u1e3_40), ("3e-3", xi_u3e3_40)]:
        dru = -xiu.imag / xiu.real
        kc_u = float(np.interp(1.0, dru, k_u_grid))
        cumu = np.concatenate([[0.0], np.cumsum(0.5 * (dru[:-1] + dru[1:]) * np.diff(np.log(k_u_grid)))])
        j1u, j3u = np.argmin(np.abs(k_u_grid - 1.0)), np.argmin(np.abs(k_u_grid - 3.0))
        print(f"  Unmag kinetic-ion VM (k_par/k_perp={r_lbl}): k_cross(-g/w=1)={kc_u:.3f}, "
              f"surv[C=2](re=1,3)=({np.exp(-4*cumu[j1u]):.2e},{np.exp(-4*cumu[j3u]):.2e})")

    Pb_ikaw_lin = mondal_bi_powerlaw(f_lin, f_b, -8.0 / 3.0, -11.0 / 3.0, 0.2)
    Pb_ikaw_lin /= Pb_ikaw_lin[idx_fb_lin]

    for be_test, kg_r, R_ad_r, C_ad_r, R_2s_r, R_u1_r, R_u3_r in [
        (0.40, k_gk, R_lin_ad, C_lin_ad, R_lin_2s, R_u1e3_40, R_u3e3_40),
        (0.33, k_gk33, R_ad_33, C_ad_33, R_2s_33, R_u1e3_33, R_u3e3_33),
    ]:
        k_re_lin = np.sqrt(be_test) * (f_lin / f_b)
        R_ad_l = np.exp(np.interp(np.log(k_re_lin), np.log(kg_r), np.log(R_ad_r)))
        C_ad_l = np.exp(np.interp(np.log(k_re_lin), np.log(kg_r), np.log(C_ad_r)))
        R_2s_l = np.exp(np.interp(np.log(k_re_lin), np.log(kg_r), np.log(R_2s_r)))
        R_u1_l = np.exp(np.interp(np.log(np.clip(k_re_lin, k_u_grid[0], k_u_grid[-1])), np.log(k_u_grid), np.log(R_u1_r)))
        R_u3_l = np.exp(np.interp(np.log(np.clip(k_re_lin, k_u_grid[0], k_u_grid[-1])), np.log(k_u_grid), np.log(R_u3_r)))
        R_G_l, _ = R_Bn_gibbs(k_re_lin, be_test, tau_psp)
        R_gw_l, _ = R_Bn_g_white_noise(k_re_lin, be_test, tau_psp)
        R_gp_l, _ = R_Bn_g_phase_mixed(k_re_lin, be_test, tau_psp)
        print(f"  Fitted alpha_2,B at beta_e={be_test:.2f} (f_rhoe/f_de={1/np.sqrt(be_test):.2f}), PSP noise (observed: -3.78 +- 0.04):")
        models_5b = [
            ("Lin KAW (unmag ad-ion)", R_ad_l),
            ("Lin KAW (ad-ion, 2c 90d)", R_ad_l * (0.5 + C_ad_l) / (1.0 + C_ad_l)),
            ("Lin KAW (unmag VM 1e-3)", R_u1_l),
            ("Lin KAW (unmag VM 3e-3)", R_u3_l),
            ("Lin KAW (2sp mag GK)", R_2s_l),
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
            if mname == "Lin KAW (unmag ad-ion)":
                assert -3.85 < sl50 < -3.75
            if mname == "Lin KAW (2sp mag GK)" and be_test == 0.40:
                assert -2.50 < sl50 < -2.30
            if mname == "Lin KAW (2sp mag GK)" and be_test == 0.33:
                assert -3.84 < sl50 < -3.74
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

    # 5C. Mondal Fig. 4(c) at beta_e = 0.33, SNR=50
    be_4c = 0.33
    f_4c = np.geomspace(50.0, 500.0, 300)
    k_4c = np.sqrt(be_4c) * (f_4c / f_b)
    i_4c_fb = np.argmin(np.abs(f_4c - f_b))
    Pn_4c = mondal_bi_powerlaw(f_4c, f_b, -8.0 / 3.0, -10.0 / 3.0, 0.2)
    Pn_4c /= Pn_4c[i_4c_fb]
    Nn_4c = np.full_like(f_4c, 1.0 / 500.0)
    Nb_4c = psp_scm_noise(f_4c, f_b, 50.0)
    Rad_4c = np.exp(np.interp(np.log(k_4c), np.log(k_gk33), np.log(R_ad_33)))
    Cad_4c = np.exp(np.interp(np.log(k_4c), np.log(k_gk33), np.log(C_ad_33)))
    R2s_4c = np.exp(np.interp(np.log(k_4c), np.log(k_gk33), np.log(R_2s_33)))
    Ru1_4c = np.exp(np.interp(np.log(k_4c), np.log(k_u_grid), np.log(R_u1e3_33)))
    Ru3_4c = np.exp(np.interp(np.log(k_4c), np.log(k_u_grid), np.log(R_u3e3_33)))
    RG_4c, _ = R_Bn_gibbs(k_4c, be_4c, tau_psp)
    Rgw_4c, _ = R_Bn_g_white_noise(k_4c, be_4c, tau_psp)
    Rgp_4c, Cgp_4c = R_Bn_g_phase_mixed(k_4c, be_4c, tau_psp)
    Rprem_4c = mondal_bi_powerlaw(f_4c, f_b, -8.0 / 3.0, -16.0 / 3.0, 0.2) / mondal_bi_powerlaw(f_4c, f_b, -8.0 / 3.0, -10.0 / 3.0, 0.2)
    Rikaw_4c = mondal_bi_powerlaw(f_4c, f_b, -8.0 / 3.0, -11.0 / 3.0, 0.2) / mondal_bi_powerlaw(f_4c, f_b, -8.0 / 3.0, -10.0 / 3.0, 0.2)

    print("\n  Mondal Fig. 4(c) normalized |dn^2/dB^2| at f/f_de = [1.0, 1.74, 2.0, 3.0, 4.0] (beta_e=0.33):")
    print("    Observed mean (Fig. 4c):        [1.00, ~1.18, ~1.28, ~1.75, ~2.25]  (+-1sig at 4.0: [1.8, 3.0])")
    for label, Rarr, clean in [
        ("Premature -16/3 (clean)", Rprem_4c, True),
        ("Lin KAW (unmag ad-ion, SNR50)", Rad_4c, False),
        ("Lin KAW (ad-ion 2c 90d, SNR50)", Rad_4c * (0.5 + Cad_4c) / (1.0 + Cad_4c), False),
        ("Lin KAW (unmag VM 1e-3, SNR50)", Ru1_4c, False),
        ("Lin KAW (unmag VM 3e-3, SNR50)", Ru3_4c, False),
        ("Lin KAW (2sp mag GK, SNR50)", R2s_4c, False),
        ("Fluid iKAW -11/3 (noisy SNR50)", Rikaw_4c, False),
        ("Gibbs W_eff^-1 (noisy SNR50)", RG_4c, False),
        ("g_e white-noise (noisy SNR50)", Rgw_4c, False),
        ("g_e phase-mixed (noisy SNR50)", Rgp_4c, False),
        ("g_e phase-mixed (2c th=90)", Rgp_4c * (0.5 + Cgp_4c) / (1.0 + Cgp_4c), False),
    ]:
        Pb_4c = Pn_4c * (Rarr / Rarr[i_4c_fb])
        if clean:
            ratio = Rarr[i_4c_fb] / Rarr
        else:
            ratio = ((Pn_4c + Nn_4c) / (Pb_4c + Nb_4c)) / ((Pn_4c[i_4c_fb] + Nn_4c[i_4c_fb]) / (Pb_4c[i_4c_fb] + Nb_4c[i_4c_fb]))
        pts = [round(float(ratio[np.argmin(np.abs(f_4c / f_b - x))]), 2) for x in [1.0, 1.74, 2.0, 3.0, 4.0]]
        print(f"    {label:<32}: {pts}")
        if label == "Lin KAW (unmag ad-ion, SNR50)":
            assert 1.80 < pts[-1] < 2.05
        if label == "Lin KAW (unmag VM 1e-3, SNR50)":
            assert 1.85 < pts[-1] < 2.10
        if label == "Lin KAW (2sp mag GK, SNR50)":
            assert 1.75 < pts[-2] < 1.95 and 0.90 < pts[-1] < 1.10
        if label == "Fluid iKAW -11/3 (noisy SNR50)":
            assert 1.15 < pts[-1] < 1.35
        if label == "Gibbs W_eff^-1 (noisy SNR50)":
            assert 2.0 < pts[-1] < 2.6

    # 5D. High-SNR asymptotic fit over k_perp*rho_e >= 3.0 (and >= 5.0 for 2-species GK)
    print("\n  Degeneracy-Breaking Prediction 1: High-SNR fit over k_perp*rho_e >= 3.0 (beta_e=0.4, flat high-f floor):")
    k_hi = np.sqrt(beta_e_psp) * (f_log / f_b)
    Pn_hi = mondal_bi_powerlaw(f_log, f_b, -8.0 / 3.0, -10.0 / 3.0, 0.2)
    Rad_hi = np.exp(np.interp(np.log(k_hi), np.log(k_gk), np.log(R_lin_ad)))
    Cad_hi = np.exp(np.interp(np.log(k_hi), np.log(k_gk), np.log(C_lin_ad)))
    R2s_hi = np.exp(np.interp(np.log(k_hi), np.log(k_gk), np.log(R_lin_2s)))
    C2s_hi = np.exp(np.interp(np.log(k_hi), np.log(k_gk), np.log(C_lin_2s)))
    Ru1_hi = np.exp(np.interp(np.log(np.clip(k_hi, k_u_grid[0], k_u_grid[-1])), np.log(k_u_grid), np.log(R_u1e3_40)))
    Ru3_hi = np.exp(np.interp(np.log(np.clip(k_hi, k_u_grid[0], k_u_grid[-1])), np.log(k_u_grid), np.log(R_u3e3_40)))
    RG_hi, CG_hi = R_Bn_gibbs(k_hi, beta_e_psp, tau_psp)
    Rgw_hi, Cgw_hi = R_Bn_g_white_noise(k_hi, beta_e_psp, tau_psp)
    Rgp_hi, Cgp_hi = R_Bn_g_phase_mixed(k_hi, beta_e_psp, tau_psp)
    f_min_k3 = f_b * 3.0 / np.sqrt(beta_e_psp)
    f_min_k5 = f_b * 5.0 / np.sqrt(beta_e_psp)

    eec_sl_3e5 = []
    for mname, Rhi in [
        ("Lin KAW (unmag ad-ion)", Rad_hi),
        ("Lin KAW (unmag VM 1e-3)", Ru1_hi),
        ("Lin KAW (unmag VM 3e-3)", Ru3_hi),
        ("Lin KAW (2sp mag GK)", R2s_hi),
        ("Gibbs W_eff^-1", RG_hi),
        ("g_e white-noise", Rgw_hi),
        ("g_e phase-mixed", Rgp_hi),
    ]:
        Pb_hi = Pn_hi * (Rhi / Rhi[idx_fb_log])
        Pb_hi /= Pb_hi[idx_fb_log]
        sl_1e3, _ = fit_slope_snr_window(f_log, Pb_hi, psp_scm_noise(f_log, f_b, 1e3, include_high=False), f_min_k3)
        sl_1e4, _ = fit_slope_snr_window(f_log, Pb_hi, psp_scm_noise(f_log, f_b, 1e4, include_high=False), f_min_k3)
        sl_1e5, fmax_1e5 = fit_slope_snr_window(f_log, Pb_hi, psp_scm_noise(f_log, f_b, 1e5, include_high=False), f_min_k3)
        sl_3e5, fmax_3e5 = fit_slope_snr_window(f_log, Pb_hi, psp_scm_noise(f_log, f_b, 3e5, include_high=False), f_min_k3)
        sl_1e6, fmax_1e6 = fit_slope_snr_window(f_log, Pb_hi, psp_scm_noise(f_log, f_b, 1e6, include_high=False), f_min_k3)
        if mname == "Lin KAW (unmag ad-ion)":
            assert -4.90 < sl_3e5 < -4.75 and -4.95 < sl_1e6 < -4.82
        elif mname == "Lin KAW (2sp mag GK)":
            assert -6.75 < sl_3e5 < -6.50 and -6.60 < sl_1e6 < -6.38
        elif "unmag VM" in mname:
            assert -4.95 < sl_3e5 < -4.80
        else:
            assert sl_1e3 > -4.50 and sl_3e5 < -5.07
            eec_sl_3e5.append(sl_3e5)
        print(f"    {mname:<25}: 1e3->{sl_1e3:.2f}, 1e4->{sl_1e4:.2f}, "
              f"1e5->{sl_1e5:.2f}(k<{fmax_1e5/f_b*np.sqrt(beta_e_psp):.1f}), "
              f"3e5->{sl_3e5:.2f}(k<{fmax_3e5/f_b*np.sqrt(beta_e_psp):.1f}), "
              f"1e6->{sl_1e6:.2f}(k<{fmax_1e6/f_b*np.sqrt(beta_e_psp):.1f})")
    # Also print 2-species GK over k_re >= 5
    Pb_2s_hi = Pn_hi * (R2s_hi / R2s_hi[idx_fb_log]); Pb_2s_hi /= Pb_2s_hi[idx_fb_log]
    sl2s_k5_3e5, _ = fit_slope_snr_window(f_log, Pb_2s_hi, psp_scm_noise(f_log, f_b, 3e5, include_high=False), f_min_k5)
    sl2s_k5_1e6, _ = fit_slope_snr_window(f_log, Pb_2s_hi, psp_scm_noise(f_log, f_b, 1e6, include_high=False), f_min_k5)
    assert -6.05 < sl2s_k5_3e5 < -5.90 and -6.00 < sl2s_k5_1e6 < -5.85
    assert max(eec_sl_3e5) - min(eec_sl_3e5) < 0.06
    Pb_ik_hi = mondal_bi_powerlaw(f_log, f_b, -8.0 / 3.0, -11.0 / 3.0, 0.2)
    Pb_ik_hi /= Pb_ik_hi[idx_fb_log]
    sl_ik_3e5, _ = fit_slope_snr_window(f_log, Pb_ik_hi, psp_scm_noise(f_log, f_b, 3e5, include_high=False), f_min_k3)
    assert -3.65 < sl_ik_3e5 < -3.50
    print(f"    2sp GK (k_re>=5)         : 3e5->{sl2s_k5_3e5:.2f}, 1e6->{sl2s_k5_1e6:.2f} | "
          f"Fluid iKAW 3e5->{sl_ik_3e5:.2f} | EEC spread at 3e5 = {max(eec_sl_3e5)-min(eec_sl_3e5):.2f}  [PASS]")

    # 5E. 3-axis Noisy C_par for BOTH unmag adiabatic-ion AND exact 2-species GK linear KAW vs EEC closures
    print("\n  Degeneracy-Breaking Prediction 2: 3-axis Noisy C_par (isotropic noise limit = 0.500, beta_e=0.40):")
    for kt in [2.0, 3.0]:
        fk = f_b * kt / np.sqrt(beta_e_psp)
        ik_f = np.argmin(np.abs(f_log - fk))
        print(f"    At k_perp*rho_e = {kt:.1f} (f/f_de = {kt/np.sqrt(beta_e_psp):.2f}):")
        c_ad_chk, c_2s_chk, c_eec_min = {}, {}, {}
        for mname, Rarr, Carr in [
            ("Lin KAW (ad-ion)", Rad_hi, Cad_hi),
            ("Lin KAW (2sp GK)", R2s_hi, C2s_hi),
            ("Gibbs W_eff^-1", RG_hi, CG_hi),
            ("g_e white-noise", Rgw_hi, Cgw_hi),
            ("g_e phase-mixed", Rgp_hi, Cgp_hi),
        ]:
            Pb_tot = Pn_hi * (Rarr / Rarr[idx_fb_log])
            Pb_tot /= Pb_tot[idx_fb_log]
            P_bz = Pb_tot[ik_f] * Carr[ik_f] / (1.0 + Carr[ik_f])
            P_bp = Pb_tot[ik_f] / (1.0 + Carr[ik_f])
            row = [f"clean={Carr[ik_f]:.4f}"]
            for snr in [50, 200, 500, 1000, 3000]:
                Ntot = psp_scm_noise(fk, f_b, snr, include_high=False)
                Cm = (P_bz + Ntot / 3.0) / (P_bp + 2.0 * Ntot / 3.0)
                row.append(f"SNR{snr}={Cm:.3f}")
                if mname == "Lin KAW (ad-ion)":
                    c_ad_chk[snr] = Cm
                elif mname == "Lin KAW (2sp GK)":
                    c_2s_chk[snr] = Cm
                else:
                    c_eec_min[snr] = min(c_eec_min.get(snr, 1e9), Cm)
            print(f"      {mname:<17}: " + ", ".join(row))
        if kt == 2.0:
            assert c_ad_chk[200] < 0.10 and c_2s_chk[200] < 0.09 and c_eec_min[200] > 1.05
        if kt == 3.0:
            assert c_ad_chk[500] < 0.10 and c_2s_chk[500] < 0.02 and c_eec_min[500] > 0.85
            assert c_ad_chk[1000] < 0.06 and c_2s_chk[1000] < 0.015 and c_eec_min[1000] > 0.95
    print("    3-axis C_par cleanly separates opposite sides of 0.500 in BOTH ion regimes by SNR>=200 (k=2) / SNR>=500 (k=3)  [PASS]")

    v_the_over_c = 0.01
    k_re_debye = np.sqrt(2.0 * beta_e_psp) / v_the_over_c
    assert 80.0 < k_re_debye < 100.0
    print(f"  Physical quasineutrality cutoff (k_perp lambda_De = 1, T_e~25 eV, b_e=0.4): k_perp*rho_e = {k_re_debye:.1f}  [PASS]")

    # -------------------------------------------------------------------------
    # SECTION 6: Non-Maxwellian Near-Sun Electron VDF Audit in BOTH Ion Regimes
    # -------------------------------------------------------------------------
    print("\n[6] Non-Maxwellian Electron VDF Audit (Bi-Maxwellian, Core-Halo & Strahl; BOTH Ion Regimes)")
    # Firehose & electrostatic Stix bi-Maxwellian unit checks (explicit magnetized ions!)
    max_fh_err = 0.0
    for As in [0.6, 1.0, 1.4]:
        kz_fh, kp_fh = 1e-5, 1e-7
        vA_fh = 1.0 / np.sqrt(beta_e_psp * MI_ME)
        w_pred = kz_fh * vA_fh * np.sqrt(1.0 + 0.5 * beta_e_psp * (As - 1.0))
        sol_fh = root(
            lambda xy: [
                vm_det_equil(xy[0] + 1j * xy[1], kp_fh, kz_fh, beta_par_e=beta_e_psp,
                             elec_comps=[(1.0, 1.0, As, 0.0)], ion_mode="magnetized").real,
                vm_det_equil(xy[0] + 1j * xy[1], kp_fh, kz_fh, beta_par_e=beta_e_psp,
                             elec_comps=[(1.0, 1.0, As, 0.0)], ion_mode="magnetized").imag,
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
    Ke_bm = stix_K_explicit(xi_es * kz_es, kp_es, kz_es, beta_par_e=beta_e_psp,
                            elec_comps=[(1.0, 1.0, 1.4, 0.0)], ion_mode="none") - np.eye(3)
    kvec_es = np.array([kp_es, 0.0, kz_es])
    k_chi_k = kvec_es @ (Ke_bm @ kvec_es)
    g0_es = Gamma0(0.5 * kp_es**2 * 1.4)
    es_ana = (2.0 * beta_e_psp / 0.01**2) * ((1.0 / 1.4) * (1.0 - g0_es) + g0_es * (1.0 + xi_es * Z_func(xi_es)))
    es_err = abs(k_chi_k - es_ana) / abs(es_ana)
    assert es_err < 1e-9

    def _norm_teff(raw):
        teff = sum(f * (tp + 2.0 * tr) / 3.0 for f, tp, tr in raw)
        return [(f, tp / teff, tr / teff, 0.0) for f, tp, tr in raw]

    def _build_chs(f_c, f_h, f_s, th, ts, vds_over_vtc):
        vdc = -(f_s / f_c) * vds_over_vtc
        raw = [(f_c, 1.0, 1.0, vdc), (f_h, th, th, 0.0), (f_s, ts, ts, vds_over_vtc)]
        teff = sum(f * (tp + 2.0 * tr) / 3.0 for f, tp, tr, _ in raw)
        return [(f, tp / teff, tr / teff, vd / np.sqrt(teff)) for f, tp, tr, vd in raw]

    chs_nom = _build_chs(0.92, 0.05, 0.03, 6.0, 4.0, +2.5)
    chs_str = _build_chs(0.91, 0.05, 0.04, 6.0, 4.0, +3.5)
    assert abs(sum(f * vd for f, _, _, vd in chs_nom)) < 1e-14
    assert abs(sum(f * vd for f, _, _, vd in chs_str)) < 1e-14

    # Cross-check 15 non-Maxwellian points (5 VDFs x k_re=1,2,3) between EXACT 2-species GK
    # and FULL MAGNETIZED Stix VM (retaining all ion harmonics) at theta = 89.999 deg!
    bench_vdfs = [
        ("A=0.7", _norm_teff([(1.0, 1.0, 0.7)])),
        ("A=1.4", _norm_teff([(1.0, 1.0, 1.4)])),
        ("CH 95/5", _norm_teff([(0.95, 1.0, 1.0), (0.05, 6.0, 6.0)])),
        ("Nom Strahl +", chs_nom),
        ("Nom Strahl -", [(f, tp, tr, -vd) for f, tp, tr, vd in chs_nom]),
    ]
    max_mag_vm_nonmax = 0.0
    for _, bcomps in bench_vdfs:
        xi_b2, _, _, _, _ = solve_gk_branch(np.array([1.0, 2.0, 3.0]), beta_e_psp, tau_psp, bcomps, kinetic_ions=True)
        for kb, xib in zip([1.0, 2.0, 3.0], xi_b2):
            kzb = kb * r89999
            wgb = xib * kzb
            svb = root(
                lambda xy: [
                    vm_det_equil(xy[0] + 1j * xy[1], kb, kzb, beta_par_e=beta_e_psp, tau_par=tau_psp,
                                 elec_comps=bcomps, N_harm_e=25, ion_mode="magnetized").real,
                    vm_det_equil(xy[0] + 1j * xy[1], kb, kzb, beta_par_e=beta_e_psp, tau_par=tau_psp,
                                 elec_comps=bcomps, N_harm_e=25, ion_mode="magnetized").imag,
                ],
                [wgb.real, wgb.imag],
                method="hybr",
                tol=1e-14,
            )
            xi_vb = (svb.x[0] + 1j * svb.x[1]) / kzb
            max_mag_vm_nonmax = max(max_mag_vm_nonmax, abs(xi_vb - xib) / abs(xib))
    assert max_mag_vm_nonmax < 1e-4
    print(f"  Stix bi-Maxwellian/drifting checks: firehose err={max_fh_err:.2e}, electrostatic err={es_err:.2e}, "
          f"Full MAGNETIZED VM vs 2sp-GK (15 pts, k=1,2,3)={max_mag_vm_nonmax:.2e}  [PASS]")

    # Complete table of ALL 10 near-Sun electron VDFs in BOTH exact 2-species kinetic-ion GK and unmagnetized adiabatic-ion GK
    all_vdfs = [
        ("Isotropic Maxwellian",          _norm_teff([(1.0, 1.0, 1.0)])),
        ("Bi-Max A_e=0.70 (T_perp<T_par)", _norm_teff([(1.0, 1.0, 0.70)])),
        ("Bi-Max A_e=1.40 (T_perp>T_par)", _norm_teff([(1.0, 1.0, 1.40)])),
        ("Core+Halo (95/5, Th/Tc=6)",     _norm_teff([(0.95, 1.0, 1.0), (0.05, 6.0, 6.0)])),
        ("Core+Halo (90/10, Th/Tc=6)",    _norm_teff([(0.90, 1.0, 1.0), (0.10, 6.0, 6.0)])),
        ("Core(A=.85)+Halo(A=1.15) 95/5", _norm_teff([(0.95, 1.0, 0.85), (0.05, 6.0, 6.9)])),
        ("Nominal 3% @ +2.5vtc (+k_par)", chs_nom),
        ("Nominal 3% @ +2.5vtc (-k_par)", [(f, tp, tr, -vd) for f, tp, tr, vd in chs_nom]),
        ("Strong  4% @ +3.5vtc (+k_par)", chs_str),
        ("Strong  4% @ +3.5vtc (-k_par)", [(f, tp, tr, -vd) for f, tp, tr, vd in chs_str]),
    ]
    kts_vdf = np.array([np.sqrt(beta_e_psp), 1.0, 2.0, 3.0])
    print("  All 10 near-Sun electron VDFs (fixed beta_e=0.4, tau=1) [2-species kinetic ions | unmag adiabatic ions]:")
    for vname, vcomps in all_vdfs:
        xi_v2, _, _, _, _ = solve_gk_branch(kts_vdf, beta_e_psp, tau_psp, vcomps, kinetic_ions=True)
        xi_va, _, _, _, _ = solve_gk_branch(kts_vdf, beta_e_psp, tau_psp, vcomps, kinetic_ions=False)
        dr2 = -xi_v2.imag / xi_v2.real
        dra = -xi_va.imag / xi_va.real
        n1_2s = count_gk_zeros_wedge(1.0, beta_e_psp, tau_psp, vcomps, 0.5, kinetic_ions=True)
        n3_2s = count_gk_zeros_wedge(3.0, beta_e_psp, tau_psp, vcomps, 0.5, kinetic_ions=True)
        assert abs(n3_2s) < 0.02
        if "Strong  4% @ +3.5vtc (+k_par)" not in vname:
            assert abs(n1_2s) < 0.02
        print(f"    {vname:<31}: 2sp=({dr2[0]:.4f},{dr2[1]:.4f},{dr2[2]:.4f},{dr2[3]:.4f}) "
              f"ad=({dra[0]:.4f},{dra[1]:.4f},{dra[2]:.4f},{dra[3]:.4f}) | N_2sp(<0.5;1,3)=({n1_2s:.2f},{n3_2s:.2f})")

    # Strong strahl k=1 fast beam root (both kinetic and adiabatic ions)
    sol_bm2 = root(
        lambda xy: [
            gk_general_M_and_det(xy[0] + 1j * xy[1], 1.0, beta_e_psp, tau_psp, chs_str, kinetic_ions=True)[1].real,
            gk_general_M_and_det(xy[0] + 1j * xy[1], 1.0, beta_e_psp, tau_psp, chs_str, kinetic_ions=True)[1].imag,
        ],
        [6.1265, -2.9708],
        method="hybr",
        tol=1e-14,
    )
    xi_bm2 = sol_bm2.x[0] + 1j * sol_bm2.x[1]
    dn_bm, bp_bm, bz_bm, _, _ = gk_eigenmode_ratios(xi_bm2, 1.0, beta_e_psp, tau_psp, chs_str, kinetic_ions=True)
    nB_bm = (abs(dn_bm)**2 / (abs(bp_bm)**2 + abs(bz_bm)**2)) * R_kaw_psp
    Cpar_bm = abs(bz_bm)**2 / abs(bp_bm)**2
    assert -xi_bm2.imag / xi_bm2.real > 0.45 and nB_bm < 0.05
    print(f"    Strong-strahl k=1 beam root (2sp kinetic ions): xi={xi_bm2.real:.4f}{xi_bm2.imag:+.4f}i "
          f"(-g/w={-xi_bm2.imag/xi_bm2.real:.4f}), (dn/dB)^2_n={nB_bm:.4f}, C_par={Cpar_bm:.4f}  [PASS]")

    # Core+Halo 95/5 linear KAW SNR=50 degeneracy check (unmagnetized adiabatic-ion)
    comps_ch95 = _norm_teff([(0.95, 1.0, 1.0), (0.05, 6.0, 6.0)])
    k_ch_lin = np.geomspace(0.05, 10.0, 120)
    _, dn_ch, bp_ch, bz_ch, _ = solve_gk_branch(k_ch_lin, beta_e_psp, tau_psp, comps_ch95, kinetic_ions=False)
    R_lin_ch95 = (np.abs(bp_ch)**2 + np.abs(bz_ch)**2) / np.abs(dn_ch)**2
    k_re_lin_04 = np.sqrt(beta_e_psp) * (f_lin / f_b)
    R_lch_f = np.exp(np.interp(np.log(np.clip(k_re_lin_04, k_ch_lin[0], k_ch_lin[-1])), np.log(k_ch_lin), np.log(R_lin_ch95)))
    Pb_lch = Pn_m5 * (R_lch_f / R_lch_f[idx_fb_lin])
    Pb_lch /= Pb_lch[idx_fb_lin]
    sl_lch50, fmax_lch50 = fit_slope_snr_window(f_lin, Pb_lch, psp_scm_noise(f_lin, f_b, 50.0), f_b)
    assert -3.82 < sl_lch50 < -3.73
    print(f"  Core+Halo 95/5 linear KAW (unmag ad-ion) SNR=50 check: alpha_2,B={sl_lch50:.2f} (k_re<{fmax_lch50/f_b*np.sqrt(beta_e_psp):.2f})  [PASS]")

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
    assert max(abs(rqn_c), abs(rap_c), abs(raz_c)) < 1e-13 and abs(Wh_c - Wg_c) < 1e-13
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
        assert abs(50.0**2 * r50_gc - pref_ch) / pref_ch < 0.02 and abs(c50_gc - 1.0) < 0.002
        print(f"    {clbl:<26}: Gibbs(da={da_gc:.3f}, a2B={sl_gc:.2f}, Cpar3={c3_gc:.3f}, k2R50={50**2*r50_gc:.4f} [asy={pref_ch:.4f}]) | "
              f"g-wn(da={da_wc:.3f}, a2B={sl_wc:.2f}, Cpar3={c3_wc:.3f})")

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
    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED in {elapsed:.2f} s.")
    print("=" * 80)


if __name__ == "__main__":
    main()
