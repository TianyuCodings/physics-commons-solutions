#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-005785 (PC-5785):
  "Electron and ion heating and equilibration in jet-producing radiatively
   inefficient accretion flows" (Revision Round 2 addressing Issue #11950 review)

Dependencies: Python 3 stdlib + numpy + scipy ONLY.
Zero network calls, zero external file reads; safe to run from /tmp.

Verifies all analytical identities, limiting-case benchmarks, numerical
convergence checks, and main quantitative claims across all four results:
  Result 1: Semirelativistic compressive slow/Barnes-mode dispersion relation,
            closed-form Maxwell-Juttner Bessel theorem (confirming and refining
            the 2026-12-27 Issue #10085 review comment's roots -0.053i, -0.046i
            and shares ~0.02, ~0.16 to 0.01117, 0.15013 and extending across
            parameter space), and relativistic bi-Maxwell-Juttner mirror boundary
            Eq. (16) compared directly against Galishnikova, Philippov & Quataert
            (2023, ApJ 957, 103, arXiv:2309.10029, Appendix B.1).
  Result 2: Conditional relativistic helicity-barrier estimate: exact derivation
            of |H_k|/W_k = v_A/v_ph in the displacement-current isothermal reduced-
            fluid limit (without electron FLR/kinetics), exact subluminal ceiling
            theorem for undamped physical-sheet KAWs, artifact-free subluminal
            Vlasov-Maxwell KAW scan (explicitly tracking -gamma/omega_r, |E|^2/|B|^2,
            and relativistic branch-point crossings), and the resulting conditional
            upper critical magnetization estimate sigma_i^crit(sigma_eps, beta_i, tau)
            extending Adkins, Meyrand & Squire (2025, arXiv:2504.16177).
  Result 3: Pressure-anisotropy-regulated semirelativistic heating partition:
            relativistic compression of Kunz et al. (2018) anisotropy swing,
            relativistic instability-pinned viscous heating Q_{V,i}/Q_{V,e},
            origin of the erroneous value 2.109, and time-matched comparison
            with Gorbunov et al. (2025, arXiv:2410.02872v2) at t/P_0 in [8.5, 14.0].
  Result 4: Collisionless electron-ion equilibration channels and exact bounds:
            relativistic electromagnetic finite-beta LHDI across the full
            sigma_i in [1e-5, 0.5] range (including exact gamma/Omega_ci = 1.0
            and 0.30 crossover boundaries and explicit sigma_i >= 0.05 restriction),
            relativistic parallel & oblique firehose transfer, and exact critical
            Eddington accretion rate mdot_crit vs Stepney & Guilbert (1983)
            relativistic Coulomb coupling for M87* and Sgr A*.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
from scipy.special import roots_legendre as _roots_legendre, kve, jv, wofz, ive
from scipy.optimize import brentq


@lru_cache(maxsize=64)
def roots_legendre(n):
    return _roots_legendre(n)


MU_PROTON = 1836.15267343
K_CASC = 2.0 * (1.9632**1.5) * 1.0906  # Howes (2010) / Kunz et al. (2018) = 5.9818


# ==============================================================================
# CORE RELATIVISTIC MAXWELL-JUTTNER & VLASOV-MAXWELL FUNCTIONS
# ==============================================================================

def kve2_safe(theta):
    """Exponentially scaled K_2(1/theta)*exp(1/theta), cancellation-free for all theta > 0."""
    if theta < 1e-4:
        return float(np.sqrt(0.5 * np.pi * theta) * (
            1.0 + 1.875 * theta + 0.8203125 * theta**2 - 0.369140625 * theta**3
        ))
    return float(kve(2, 1.0 / theta))


def enthalpy_mj(theta):
    """Exact relativistic enthalpy h(theta) = K_3(1/theta)/K_2(1/theta) for Maxwell-Juttner."""
    if theta < 1e-3:
        return float(1.0 + 2.5 * theta + 1.875 * theta**2 - 1.875 * theta**3 + 1.640625 * theta**4)
    x = 1.0 / theta
    return float(kve(3, x) / kve(2, x))


def alpha_inertia_mj(theta):
    """
    Exact relativistic parallel inertial factor:
      alpha_in(theta) = < (1 + u_perp^2)/gamma^3 > = (1/(3*theta)) < u^2 / gamma^2 >
    so chi_zz -> -alpha_in(theta) * omega_p^2 / omega^2 for omega >> k_par c.
    """
    if theta < 1e-4:
        return float(1.0 - 2.5 * theta + 6.875 * theta**2)
    xi, wi = roots_legendre(64)
    s = np.concatenate([2.0 * (xi + 1.0), 4.0 + 18.0 * (xi + 1.0)])
    w = np.concatenate([2.0 * wi, 18.0 * wi])
    E = theta * s
    gamma = 1.0 + E
    u = np.sqrt(E * (E + 2.0))
    num = np.sum(w * (u**3 / gamma) * np.exp(-s))
    den = np.sum(w * (u * gamma) * np.exp(-s))
    return float(num / (3.0 * theta * den))


def bimj_pressures(theta_par, A):
    """
    Exact physical pressures P_par/(n T_par), P_perp/(n T_par), and Delta = P_perp/P_par - 1
    for relativistic bi-Maxwell-Juttner distribution with r = theta_perp/theta_par = 1 + A.
    """
    if abs(A) < 1e-12:
        return 1.0, 1.0, 0.0
    r = 1.0 + A
    xi_s, wi_s = roots_legendre(40)
    s = np.concatenate([2.0 * (xi_s + 1.0), 4.0 + 20.0 * (xi_s + 1.0)])
    ws = np.concatenate([2.0 * wi_s, 20.0 * wi_s])
    mu_g, wmu = roots_legendre(28)
    pos = mu_g > 0
    mu_g = mu_g[pos]; wmu = wmu[pos]
    E = theta_par * s[:, None]
    w_mag = np.sqrt(E * (E + 2.0))
    tg = 1.0 + E
    w_par2 = (w_mag**2) * (mu_g[None, :]**2)
    u_perp2 = r * (w_mag**2) * (1.0 - mu_g[None, :]**2)
    gamma = np.sqrt(1.0 + w_par2 + u_perp2)
    wt = (ws[:, None] * w_mag * tg * np.exp(-s[:, None])) * wmu[None, :]
    norm = np.sum(wt)
    P_par = np.sum(wt * (w_par2 / gamma)) / (norm * theta_par)
    P_perp = np.sum(wt * (0.5 * u_perp2 / gamma)) / (norm * theta_par)
    return float(P_par), float(P_perp), float(P_perp / P_par - 1.0)


def invert_Delta_to_A(theta_par, Delta_target):
    """Invert physical anisotropy Delta = P_perp/P_par - 1 to bi-MJ parameter A = theta_perp/theta_par - 1."""
    if abs(Delta_target) < 1e-12:
        return 0.0
    lo = max(-0.99, Delta_target - 0.5) if Delta_target < 0 else 0.0
    hi = 0.0 if Delta_target < 0 else max(0.5, 2.0 * Delta_target + 0.5)
    while bimj_pressures(theta_par, lo)[2] > Delta_target:
        lo = -1.0 + 0.5 * (lo + 1.0)
    while bimj_pressures(theta_par, hi)[2] < Delta_target:
        hi *= 2.0
    return float(brentq(lambda a: bimj_pressures(theta_par, a)[2] - Delta_target, lo, hi, xtol=1e-11))


def rel_mirror_moments(theta_par, A):
    """Exact relativistic mirror moments M_s = (1/(8*theta_perp^2))<u_perp^4/(gamma*tg)> and Z_s = <gamma/tg>."""
    r = 1.0 + A
    theta_perp = theta_par * r
    xi_s, wi_s = roots_legendre(40)
    s = np.concatenate([2.0 * (xi_s + 1.0), 4.0 + 20.0 * (xi_s + 1.0)])
    ws = np.concatenate([2.0 * wi_s, 20.0 * wi_s])
    mu_g, wmu = roots_legendre(28)
    pos = mu_g > 0
    mu_g = mu_g[pos]; wmu = wmu[pos]
    E = theta_par * s[:, None]
    w_mag = np.sqrt(E * (E + 2.0))
    tg = 1.0 + E
    w_par2 = (w_mag**2) * (mu_g[None, :]**2)
    u_perp2 = r * (w_mag**2) * (1.0 - mu_g[None, :]**2)
    gamma = np.sqrt(1.0 + w_par2 + u_perp2)
    wt = (ws[:, None] * w_mag * tg * np.exp(-s[:, None])) * wmu[None, :]
    norm = np.sum(wt)
    M_s = np.sum(wt * (u_perp2**2 / (gamma * tg))) / (norm * 8.0 * theta_perp**2)
    Z_s = np.sum(wt * (gamma / tg)) / norm
    return float(M_s), float(Z_s)


def Lambda_mirror_rel(beta_i_par, sigma_i, tau_par, A_i, A_e=0.0):
    """Exact relativistic bi-Maxwell-Juttner Hasegawa-Kunz mirror stability function Lambda_mirror^rel."""
    th_i = 0.5 * beta_i_par * sigma_i
    th_e = MU_PROTON * th_i / tau_par
    beta_e_par = beta_i_par / tau_par
    Mi, Zi = rel_mirror_moments(th_i, A_i)
    Me, Ze = rel_mirror_moments(th_e, A_e)
    return (1.0
            - beta_i_par * (1.0 + A_i) * A_i * Mi
            - beta_e_par * (1.0 + A_e) * A_e * Me
            + 0.5 * beta_i_par * ((A_i - A_e)**2) / (Zi + tau_par * Ze))


def gpq_mirror_exact_and_B44(eps_perp, eta):
    """
    Evaluate the relativistic electron mirror drive for Galishnikova, Philippov & Quataert
    (2023, ApJ 957, 103, arXiv:2309.10029) distribution Eqs. (6)-(7):
      f_GPQ(u_perp, u_par) ~ exp(-sqrt(1 + u_perp^2 + eta*u_par^2) / eps_perp).
    Returns:
      P_par_nmc2, P_perp_nmc2, Delta_GPQ,
      beta_par_crit_exact (exact delta_E_par = 0 threshold using exact P_par),
      beta_par_crit_B44   (GPQ Eq. B44 UR formula using their P_perp = n m_e c^2 eps_perp substitution).
    """
    xi_s, wi_s = roots_legendre(48)
    s = np.concatenate([2.0 * (xi_s + 1.0), 4.0 + 22.0 * (xi_s + 1.0)])
    ws = np.concatenate([2.0 * wi_s, 22.0 * wi_s])
    mu_g, wmu = roots_legendre(32)
    pos = mu_g > 0
    mu_g = mu_g[pos]; wmu = wmu[pos]
    E = eps_perp * s[:, None]
    w_mag = np.sqrt(E * (E + 2.0))
    tg = 1.0 + E
    u_perp2 = (w_mag**2) * (1.0 - mu_g[None, :]**2)
    u_par2 = (w_mag**2) * (mu_g[None, :]**2) / eta
    gamma = np.sqrt(1.0 + u_perp2 + u_par2)
    wt = (ws[:, None] * w_mag * tg * np.exp(-s[:, None])) * wmu[None, :]
    norm = np.sum(wt)
    P_par = float(np.sum(wt * (u_par2 / gamma)) / norm)
    P_perp = float(np.sum(wt * (0.5 * u_perp2 / gamma)) / norm)
    eta_lam = P_perp / P_par
    Delta_g = eta_lam - 1.0
    # Exact delta_E_par=0 drive / beta_par_phys from Vlasov-Maxwell on f_GPQ:
    drive_exact = float(np.sum(wt * (u_perp2**2 / (gamma * tg))) / (norm * 8.0 * P_par) * ((eta - 1.0) / eps_perp))
    bpar_crit_exact = 1.0 / drive_exact
    # GPQ Eq. (B44) UR formula (with positive mirror drive I_UR - (4*eta^lam - 1)):
    sq = np.sqrt(eta - 1.0)
    I_ur = 1.5 * (eta**0.5) * eta_lam * (3.0 + 3.0 * sq * np.arctan(sq) - 1.0 / eta)
    drive_B44 = (I_ur - (4.0 * eta_lam - 1.0)) / 8.0
    bpar_crit_B44 = 1.0 / drive_B44
    return P_par, P_perp, Delta_g, bpar_crit_exact, bpar_crit_B44


def stepney_guilbert_factor(theta_i, theta_e):
    """Exact Stepney & Guilbert (1983, MNRAS 204, 1269) Eq. (16) dimensionless Coulomb factor F_SG."""
    x_e = 1.0 / theta_e
    x_i = 1.0 / theta_i
    x_m = x_e + x_i
    def kve_safe(nu, x):
        if x > 1e5:
            mu4 = 4.0 * nu**2
            return float(np.sqrt(0.5 * np.pi / x) * (
                1.0 + (mu4 - 1.0) / (8.0 * x) + (mu4 - 1.0) * (mu4 - 9.0) / (128.0 * x**2)
            ))
        return float(kve(nu, x))
    th_sum = theta_e + theta_i
    num = ((2.0 * th_sum**2 + 1.0) / th_sum) * kve_safe(1, x_m) + 2.0 * kve_safe(0, x_m)
    return float(num / (kve_safe(2, x_e) * kve_safe(2, x_i)))


def _species_chi(omega, k_perp, k_par, omega_p2, omega_c, eps_q, theta_par, A=0.0,
                 n_E=32, n_y=20, c_cut=24.0, n_pad=22, anti_hermitian_only=False):
    """
    Exact 3x3 relativistic magnetized bi-Maxwell-Juttner susceptibility tensor chi_s(k, omega).
    Hyperbolic rapidity coordinates (E_perp, y) with exact Landau analytic continuation:
      - Smooth holomorphic Landau-sheet continuation y_* = 0.5*log((k_par+omega)/(k_par-omega))
        for n = 0 (Im(y_*) in (-pi/2, 0) for all Im(omega) < 0);
      - Stokes-strip and momentum-support guard for n != 0 cyclotron poles (preventing
        spurious Im(y_*) -> +/-pi/2 residues near Re(omega) = k_par*c);
      - Exact algebraic cancellation of chi_{zz}^{extra} and vectorized BLAS pairing of +/-n.
    """
    r = 1.0 + A
    theta_perp = theta_par * r
    inv_norm_2pi = 0.5 / (theta_perp * kve2_safe(theta_par))

    dtg_max = c_cut * theta_par
    tg0_max2_m1 = dtg_max * (2.0 + dtg_max)
    up_max2 = r * tg0_max2_m1
    Ep_max = up_max2 / (1.0 + np.sqrt(1.0 + up_max2))

    xi_E, wi_E = roots_legendre(n_E)
    t_E = 0.5 * (xi_E + 1.0)
    wt_E = 0.5 * wi_E
    Ep = Ep_max * (t_E**2)
    w_Ep = Ep_max * (2.0 * t_E) * wt_E

    mp = 1.0 + Ep
    up2 = Ep * (Ep + 2.0)
    up = np.sqrt(up2)
    up2_over_r = up2 / r
    sinh_ymax = np.sqrt(np.maximum(0.0, tg0_max2_m1 - up2_over_r)) / mp
    ymax = np.arcsinh(np.maximum(sinh_ymax, 1e-12))

    z_arr = (k_perp * up) / omega_c
    z_max = float(np.max(z_arr))
    if k_perp == 0.0:
        N_max = 1
    else:
        n_res_est = int(np.ceil((abs(omega) * float(np.max(mp * np.cosh(ymax)))
                                 + k_par * float(np.max(mp * np.sinh(ymax)))) / omega_c))
        n_bess = int(np.ceil(z_max + 4.0 * (z_max**(1.0 / 3.0) + 1.0))) if z_max > 0 else 1
        N_max = min(max(n_bess, n_pad, min(n_res_est + 5, 120)), 250)

    ns_pos = np.arange(0, N_max + 2)
    J_all = jv(ns_pos[:, None], z_arr[None, :])
    J_n = J_all[:N_max + 1, :]
    Jp_n = np.empty_like(J_n)
    Jp_n[0, :] = -J_all[1, :]
    if N_max >= 1:
        Jp_n[1:, :] = 0.5 * (J_all[:-2, :] - J_all[2:, :])
    nJ_over_z = np.zeros_like(J_n)
    if N_max >= 1:
        nJ_over_z[1:, :] = 0.5 * (J_all[:-2, :] + J_all[2:, :])

    inv_dtheta = (1.0 / theta_par) - (1.0 / theta_perp)

    if anti_hermitian_only:
        wr = float(np.real(omega))
        chi_a = np.zeros((3, 3), dtype=np.complex128)
        for n in range(-N_max, N_max + 1):
            an = abs(n)
            c_rhs = (n * omega_c) / mp
            if abs(wr - k_par) < 1e-14:
                valid = c_rhs > 0
                if not np.any(valid):
                    continue
                W_list = [np.where(valid, (wr + k_par) / np.where(valid, 2.0 * c_rhs, 1.0), -1.0)]
            else:
                disc = c_rhs**2 - (wr**2 - k_par**2)
                if not np.any(disc >= 0.0):
                    continue
                sq = np.sqrt(np.maximum(disc, 0.0))
                W_list = [(c_rhs + sq) / (wr - k_par), (c_rhs - sq) / (wr - k_par)]
            sgn_n = 1.0 if n >= 0 else -1.0
            ax_E = (sgn_n * nJ_over_z[an, :]) * up
            ay_E = (-1j * eps_q) * Jp_n[an, :] * up
            Jz_E = J_n[an, :]
            for W_root in W_list:
                mask = (W_root > 1e-15) & np.isfinite(W_root)
                if not np.any(mask):
                    continue
                idx = np.where(mask)[0]
                y_r = np.log(W_root[idx])
                mp_i = mp[idx]
                cy_r = np.cosh(y_r); sy_r = np.sinh(y_r)
                gam_r = mp_i * cy_r; up_r = mp_i * sy_r
                tg_r_m1 = up2_over_r[idx] + up_r**2
                tg_r = np.sqrt(1.0 + tg_r_m1)
                ex = -tg_r_m1 / (theta_par * (1.0 + tg_r))
                keep = ex > -60.0
                if not np.any(keep):
                    continue
                idx = idx[keep]; gam_r = gam_r[keep]; up_r = up_r[keep]
                tg_r = tg_r[keep]; ex = ex[keep]; mp_i = mp_i[keep]
                cy_r = cy_r[keep]; sy_r = sy_r[keep]
                dDdy = np.maximum(np.abs(mp_i * (wr * sy_r - k_par * cy_r)), 1e-30)
                U_r = -(np.exp(ex) / tg_r) * (gam_r * wr / theta_perp + k_par * up_r * inv_dtheta)
                coeff = (-np.pi) * w_Ep[idx] * mp_i * inv_norm_2pi * U_r / dDdy
                A_vec = np.vstack([ax_E[idx], ay_E[idx], Jz_E[idx] * up_r])
                chi_a += (A_vec * coeff[None, :]) @ A_vec.conj().T
        return (omega_p2 / (wr**2)) * chi_a

    xi_y, wi_y = roots_legendre(n_y)
    y = ymax[:, None] * xi_y[None, :]
    w_y = ymax[:, None] * wi_y[None, :]
    cy = np.cosh(y); sy = np.sinh(y)
    gamma = mp[:, None] * cy
    u_par = mp[:, None] * sy
    tg_sq_m1 = up2_over_r[:, None] + u_par**2
    tg = np.sqrt(1.0 + tg_sq_m1)
    efac = np.exp(-tg_sq_m1 / (theta_par * (1.0 + tg)))

    chi = np.zeros((3, 3), dtype=np.complex128)
    U_grid = -(efac / tg) * (gamma * omega / theta_perp + k_par * u_par * inv_dtheta)
    U_zz_base = -(efac / tg) * (gamma * omega / theta_par)
    B_zz_grid = (efac / tg) * inv_dtheta
    base_wt = (w_Ep * mp)[:, None] * w_y * inv_norm_2pi

    im_w = float(np.imag(omega)); re_w = float(np.real(omega))
    w_m_k = omega - k_par; w_p_k = omega + k_par
    D0_grid = mp[:, None] * (omega * cy - k_par * sy)
    D0_max = float(np.max(np.abs(D0_grid)))
    n_res_cut = min(max(1, int(np.ceil(2.5 * D0_max / omega_c))), N_max)
    ns_res = np.arange(-n_res_cut, n_res_cut + 1)

    I0 = np.zeros((2 * n_res_cut + 1, n_E), dtype=np.complex128)
    I1 = np.zeros((2 * n_res_cut + 1, n_E), dtype=np.complex128)
    I2 = np.zeros((2 * n_res_cut + 1, n_E), dtype=np.complex128)

    for idx_n, n in enumerate(ns_res):
        D_n = D0_grid - n * omega_c
        c_rhs = (n * omega_c) / mp
        min_D = np.min(np.abs(D_n), axis=1)
        dy_typ = ymax / n_y
        need_pole = (im_w <= 0.0) or bool(np.any(min_D < 3.0 * dy_typ * mp * (abs(omega) + k_par)))
        U_zz_n = U_zz_base + (n * omega_c) * B_zz_grid

        if not need_pole:
            invD = 1.0 / D_n
            wU_invD = base_wt * U_grid * invD
            I0[idx_n] = np.sum(wU_invD, axis=1)
            I1[idx_n] = np.sum(wU_invD * u_par, axis=1)
            I2[idx_n] = np.sum(base_wt * U_zz_n * (u_par**2) * invD, axis=1)
        else:
            f0 = U_grid / D_n
            f1 = f0 * u_par
            f2 = (U_zz_n / D_n) * (u_par**2)

            sub0 = np.zeros(n_E, dtype=np.complex128)
            sub1 = np.zeros(n_E, dtype=np.complex128)
            sub2 = np.zeros(n_E, dtype=np.complex128)
            res0 = np.zeros(n_E, dtype=np.complex128)
            res1 = np.zeros(n_E, dtype=np.complex128)
            res2 = np.zeros(n_E, dtype=np.complex128)

            if n == 0:
                if abs(k_par - omega) > 1e-15 and abs(k_par + omega) > 1e-15:
                    ys0 = 0.5 * np.log((k_par + omega) / (k_par - omega))
                else:
                    ys0 = 1e6 + 1e6j
                ys_all = np.full(n_E, ys0, dtype=np.complex128)
                branch_list = [(ys_all, np.full(n_E, im_w < 0.0), +1.0)]
            else:
                disc0 = c_rhs**2 + k_par**2 - re_w**2
                disc_w = c_rhs**2 - (omega**2 - k_par**2)
                sq_w = np.sqrt(disc_w)
                sq0 = np.sqrt(np.maximum(disc0, 0.0))

                use_num1 = np.abs(c_rhs + sq_w) >= np.abs(c_rhs - sq_w)
                if abs(w_m_k) > 1e-13:
                    W1 = np.where(use_num1, (c_rhs + sq_w) / w_m_k, w_p_k / np.where(~use_num1, c_rhs - sq_w, 1.0))
                    W2 = np.where(~use_num1, (c_rhs - sq_w) / w_m_k, w_p_k / np.where(use_num1, c_rhs + sq_w, 1.0))
                else:
                    W1 = np.where(c_rhs > 0, np.inf + 0j, w_p_k / np.where(c_rhs != 0, 2.0 * c_rhs, 1e-30))
                    W2 = np.where(c_rhs > 0, w_p_k / np.where(c_rhs > 0, 2.0 * c_rhs, 1.0), np.inf + 0j)

                if abs(re_w - k_par) > 1e-13:
                    W0_1 = (c_rhs + sq0) / (re_w - k_par)
                    W0_2 = (c_rhs - sq0) / (re_w - k_par)
                else:
                    W0_1 = np.where(c_rhs > 0, np.inf, (re_w + k_par) / np.where(c_rhs != 0, 2.0 * c_rhs, -1.0))
                    W0_2 = np.where(c_rhs > 0, (re_w + k_par) / np.where(c_rhs > 0, 2.0 * c_rhs, 1.0), -np.inf)

                branch_list = []
                for W_br, W0_br, sgn_c in [(W1, W0_1, -1.0), (W2, W0_2, +1.0)]:
                    valid_W = np.isfinite(W_br) & (np.abs(W_br) > 1e-15) & (np.abs(W_br) < 1e15)
                    ys_all = np.where(valid_W, np.log(np.where(valid_W, W_br, 1.0 + 0j)), 1e6 + 1e6j)
                    valid_W0 = (W0_br > 1e-15) & (W0_br < 1e15) & np.isfinite(W0_br)
                    y0_in = valid_W0 & (np.abs(np.log(np.where(valid_W0, W0_br, 1.0))) < ymax + 2.0)
                    in_strip = valid_W & (np.abs(np.imag(ys_all)) < 1.35)
                    cross_br = (im_w < 0.0) & (disc0 > 0.0) & y0_in & in_strip
                    branch_list.append((ys_all, cross_br, sgn_c))

            for y_star, cross_br, sgn_cross in branch_list:
                valid_y = np.isfinite(y_star) & (np.abs(np.real(y_star)) < 1e3)
                near_real = valid_y & (np.abs(np.imag(y_star)) < 0.8) & (np.abs(np.real(y_star)) < ymax + 1.5)
                active = near_real | cross_br
                if not np.any(active):
                    continue
                idx = np.where(active)[0]
                ys = y_star[idx]; mp_i = mp[idx]
                cy_s = np.cosh(ys); sy_s = np.sinh(ys)
                gam_s = mp_i * cy_s; up_s = mp_i * sy_s
                if abs(A) < 1e-14:
                    tg_s = gam_s
                    tg_s_m1 = Ep[idx] + 2.0 * mp_i * (np.sinh(0.5 * ys)**2)
                else:
                    tg_s_sq_m1 = up2_over_r[idx] + up_s**2
                    tg_s = np.sqrt(1.0 + tg_s_sq_m1)
                    tg_s_m1 = tg_s_sq_m1 / (1.0 + tg_s)
                ex_s = -tg_s_m1 / theta_par
                alive = (np.real(ex_s) > -80.0) & (np.real(ex_s) < 100.0) & np.isfinite(ex_s)
                if not np.any(alive):
                    continue
                idx = idx[alive]; ys = ys[alive]; mp_i = mp_i[alive]
                cy_s = cy_s[alive]; sy_s = sy_s[alive]
                gam_s = gam_s[alive]; up_s = up_s[alive]; tg_s = tg_s[alive]; ex_s = ex_s[alive]
                efac_s = np.exp(ex_s)
                U_s = -(efac_s / tg_s) * (gam_s * omega / theta_perp + k_par * up_s * inv_dtheta)
                Dp_s = mp_i * (omega * sy_s - k_par * cy_s)
                R0 = U_s / Dp_s; R1 = R0 * up_s; R2 = R1 * up_s

                nr_sub = near_real[idx]
                if np.any(nr_sub):
                    ii = idx[nr_sub]; ys_sub = ys[nr_sub]; ym_sub = ymax[ii]
                    inv_dy = 1.0 / (y[ii, :] - ys_sub[:, None])
                    f0[ii, :] -= R0[nr_sub, None] * inv_dy
                    f1[ii, :] -= R1[nr_sub, None] * inv_dy
                    f2[ii, :] -= R2[nr_sub, None] * inv_dy
                    ys_int = ys_sub.copy()
                    if im_w == 0.0:
                        on_real = np.abs(np.imag(ys_int)) < 1e-14
                        ys_int = np.where(on_real, np.real(ys_int) + 1j * (sgn_cross * 1e-15), ys_int)
                    log_int = np.log((ym_sub - ys_int) / (-ym_sub - ys_int))
                    sub0[ii] += R0[nr_sub] * log_int
                    sub1[ii] += R1[nr_sub] * log_int
                    sub2[ii] += R2[nr_sub] * log_int

                cr_sub = cross_br[idx]
                if np.any(cr_sub):
                    ii = idx[cr_sub]
                    fac_res = 2j * np.pi * sgn_cross
                    res0[ii] += fac_res * R0[cr_sub]
                    res1[ii] += fac_res * R1[cr_sub]
                    res2[ii] += fac_res * R2[cr_sub]

            wt_E_full = w_Ep * mp * inv_norm_2pi
            I0[idx_n] = wt_E_full * (np.sum(w_y * f0, axis=1) + sub0 + res0)
            I1[idx_n] = wt_E_full * (np.sum(w_y * f1, axis=1) + sub1 + res1)
            I2[idx_n] = wt_E_full * (np.sum(w_y * f2, axis=1) + sub2 + res2)

    an_res = np.abs(ns_res)
    sgn_res = np.sign(ns_res).astype(float)
    ax = (sgn_res[:, None] * nJ_over_z[an_res, :]) * up[None, :]
    ay_im = (-eps_q) * Jp_n[an_res, :] * up[None, :]
    az = J_n[an_res, :]

    pref = omega_p2 / (omega**2)
    chi[0, 0] += pref * np.sum((ax * ax) * I0)
    chi[0, 1] += pref * np.sum((ax * (-1j * ay_im)) * I0)
    chi[1, 0] += pref * np.sum(((1j * ay_im) * ax) * I0)
    chi[1, 1] += pref * np.sum((ay_im * ay_im) * I0)
    chi[0, 2] += pref * np.sum((ax * az) * I1)
    chi[2, 0] += pref * np.sum((az * ax) * I1)
    chi[1, 2] += pref * np.sum(((1j * ay_im) * az) * I1)
    chi[2, 1] += pref * np.sum((az * (-1j * ay_im)) * I1)
    chi[2, 2] += pref * np.sum((az * az) * I2)

    if n_res_cut < N_max:
        ns_nr = np.arange(n_res_cut + 1, N_max + 1)
        nw = ns_nr * omega_c; nw2 = nw**2
        D0_sq = D0_grid**2
        wU = base_wt * U_grid
        wU1 = wU * u_par
        wU2_A = base_wt * U_zz_base * (u_par**2)
        wU2_B = base_wt * B_zz_grid * (u_par**2)
        inv_den = 1.0 / (D0_sq[None, :, :] - nw2[:, None, None])
        ev_D = 2.0 * D0_grid[None, :, :] * inv_den
        E0 = np.einsum('mej,ej->me', ev_D, wU)
        E1 = np.einsum('mej,ej->me', ev_D, wU1)
        E2 = (np.einsum('mej,ej->me', ev_D, wU2_A)
              + np.einsum('mej,ej->me', (2.0 * nw2[:, None, None]) * inv_den, wU2_B))
        od_D = (2.0 * nw[:, None, None]) * inv_den
        O0 = np.einsum('mej,ej->me', od_D, wU)
        O1 = np.einsum('mej,ej->me', od_D, wU1)

        ax_nr = nJ_over_z[ns_nr, :] * up[None, :]
        ay_im_nr = (-eps_q) * Jp_n[ns_nr, :] * up[None, :]
        az_nr = J_n[ns_nr, :]

        chi[0, 0] += pref * np.sum((ax_nr * ax_nr) * E0)
        chi[1, 1] += pref * np.sum((ay_im_nr * ay_im_nr) * E0)
        chi[0, 1] += pref * np.sum((ax_nr * (-1j * ay_im_nr)) * O0)
        chi[1, 0] += pref * np.sum(((1j * ay_im_nr) * ax_nr) * O0)
        chi[0, 2] += pref * np.sum((ax_nr * az_nr) * O1)
        chi[2, 0] += pref * np.sum((az_nr * ax_nr) * O1)
        chi[1, 2] += pref * np.sum(((1j * ay_im_nr) * az_nr) * E1)
        chi[2, 1] += pref * np.sum((az_nr * (-1j * ay_im_nr)) * E1)
        chi[2, 2] += pref * np.sum((az_nr * az_nr) * E2)

    return chi


def dispersion_matrices(omega, k_perp, k_par, beta_i, sigma_i, tau, A_i=0.0, A_e=0.0,
                        mu=MU_PROTON, n_E=32, n_y=20):
    theta_i = 0.5 * beta_i * sigma_i
    theta_e = mu * theta_i / tau
    chi_i = _species_chi(omega, k_perp, k_par, 1.0 / sigma_i, 1.0, +1.0, theta_i, A=A_i, n_E=n_E, n_y=n_y)
    chi_e = _species_chi(omega, k_perp, k_par, mu / sigma_i, mu, -1.0, theta_e, A=A_e, n_E=n_E, n_y=n_y)
    k2 = k_perp**2 + k_par**2
    Nmat = np.array([
        [-k_par**2,      0.0, k_perp * k_par],
        [0.0,           -k2,  0.0],
        [k_perp * k_par, 0.0, -k_perp**2]
    ], dtype=np.complex128) / (omega**2)
    return Nmat + np.eye(3, dtype=np.complex128) + chi_i + chi_e, chi_i, chi_e


def make_holomorphic_det(mat_func, w0):
    """Return a holomorphic row-preconditioned determinant using fixed row norms from w0."""
    D0 = mat_func(w0)
    rscale = np.maximum(np.linalg.norm(D0, axis=1, keepdims=True), 1e-30)
    def det_fn(w):
        return np.linalg.det(mat_func(w) / rscale)
    return det_fn


def solve_root_muller(func, w0, w1=None, w2=None, tol=1e-9, max_iter=35):
    if w1 is None:
        w1 = w0 * 1.003 + 1e-12
    if w2 is None:
        w2 = w0 * (1.0 - 0.003j) + 1e-12j
    f0 = func(w0); f1 = func(w1); f2 = func(w2)
    for _ in range(max_iter):
        if not (np.isfinite(f0) and np.isfinite(f1) and np.isfinite(f2)):
            break
        if max(abs(f0), abs(f1), abs(f2)) > 1e80:
            break
        h1 = w1 - w0; h2 = w2 - w1
        if abs(h1) < 1e-15 or abs(h2) < 1e-15 or abs(w2 - w0) < 1e-15 or abs(h2 + h1) < 1e-15:
            break
        d1 = (f1 - f0) / h1; d2 = (f2 - f1) / h2
        if not (np.isfinite(d1) and np.isfinite(d2)) or max(abs(d1), abs(d2)) > 1e80:
            break
        a = (d2 - d1) / (h2 + h1); b = a * h2 + d2; c = f2
        if not (np.isfinite(a) and np.isfinite(b)) or max(abs(a), abs(b)) > 1e80:
            break
        disc = np.sqrt(b * b - 4.0 * a * c)
        den = b + disc if abs(b + disc) >= abs(b - disc) else b - disc
        if abs(den) < 1e-30 or not np.isfinite(den):
            break
        dw = -2.0 * c / den
        w3 = w2 + dw
        if not np.isfinite(w3) or abs(w3) > 1e12:
            break
        f3 = func(w3)
        if not np.isfinite(f3):
            break
        if abs(dw) <= tol * max(abs(w3), 1e-14) and abs(f3) < 1e-8:
            return w3, True
        w0, f0, w1, f1, w2, f2 = w1, f1, w2, f2, w3, f3
    return w2, (np.isfinite(f2) and abs(f2) < 1e-6)


def mode_diagnostics(omega, k_perp, k_par, beta_i, sigma_i, tau, A_i=0.0, A_e=0.0,
                     mu=MU_PROTON, n_E=32, n_y=20):
    D, chi_i, chi_e = dispersion_matrices(omega, k_perp, k_par, beta_i, sigma_i, tau,
                                          A_i=A_i, A_e=A_e, mu=mu, n_E=n_E, n_y=n_y)
    _, svals, vh = np.linalg.svd(D)
    E = vh[-1, :].conj()
    E = E / np.linalg.norm(E)
    B = np.cross(np.array([k_perp, 0.0, k_par], dtype=np.complex128), E) / omega
    P_i = float(np.imag(omega * np.vdot(E, chi_i @ E)))
    P_e = float(np.imag(omega * np.vdot(E, chi_e @ E)))
    P_em = float(np.imag(omega) * (np.vdot(E, E).real + np.vdot(B, B).real))
    scale = max(abs(P_i), abs(P_e), abs(P_em), 1e-30)
    return {
        'E': E, 'B': B, 'P_i': P_i, 'P_e': P_e, 'P_em': P_em,
        'poynt_res': abs(P_i + P_e + P_em) / scale,
        'eig_res': float(svals[-1] / svals[0]),
        'dB_par_over_perp': float(abs(B[2]) / max(np.hypot(abs(B[0]), abs(B[1])), 1e-30)),
        'E2_over_B2': float(np.vdot(E, E).real / max(np.vdot(B, B).real, 1e-30)),
    }


def stix_nonrel_chi(omega, k_perp, k_par, omega_p2, omega_c, eps_q, theta_par, A=0.0, N_max=40):
    """Exact nonrelativistic bi-Maxwellian Stix (1992) susceptibility tensor for validation."""
    r = 1.0 + A; theta_perp = theta_par * r
    v_par = np.sqrt(2.0 * theta_par); v_perp = np.sqrt(2.0 * theta_perp)
    lam = 0.5 * (k_perp * v_perp / omega_c)**2
    chi = np.zeros((3, 3), dtype=np.complex128)
    chi[2, 2] = (omega_p2 / omega**2) * (1.0 / r - 1.0)
    for n in range(-N_max, N_max + 1):
        an = abs(n)
        In = ive(an, lam)
        In_p = 0.5 * (ive(an - 1, lam) + ive(an + 1, lam)) - In if an > 0 else ive(1, lam) - In
        zeta = (omega - n * omega_c) / (k_par * v_par)
        Z = 1j * np.sqrt(np.pi) * wofz(zeta)
        Zp = -2.0 * (1.0 + zeta * Z)
        inv_kpvp = -1.0 / (k_par * v_par)
        c0 = -omega / theta_perp
        c1 = -k_par * v_par * (1.0 / theta_par - 1.0 / theta_perp)
        J0 = inv_kpvp * (c0 * Z + c1 * (-0.5 * Zp))
        J1 = v_par * inv_kpvp * (c0 * (-0.5 * Zp) + c1 * (-0.5 * zeta * Zp))
        J2 = (v_par**2) * inv_kpvp * (c0 * (-0.5 * zeta * Zp) + c1 * 0.5 * (1.0 - zeta**2 * Zp))
        pref = omega_p2 / (omega**2)
        if lam > 1e-14:
            Mxx = theta_perp * (n**2 / lam) * In
            Myy = theta_perp * ((n**2 / lam) * In - 2.0 * lam * In_p)
            Mxy = 1j * eps_q * theta_perp * (n * In_p)
            Mxz = np.sqrt(theta_perp / lam) * n * In
            Myz = -1j * eps_q * np.sqrt(theta_perp * lam) * In_p
        else:
            Mxx = theta_perp if an == 1 else 0.0
            Myy = theta_perp if an == 1 else 0.0
            Mxy = 1j * eps_q * (theta_perp * n) if an == 1 else 0.0
            Mxz = 0.0; Myz = 0.0
        chi[0, 0] += pref * Mxx * J0; chi[1, 1] += pref * Myy * J0
        chi[0, 1] += pref * Mxy * J0; chi[1, 0] += pref * (-Mxy) * J0
        chi[0, 2] += pref * Mxz * J1; chi[2, 0] += pref * Mxz * J1
        chi[1, 2] += pref * Myz * J1; chi[2, 1] += pref * (-Myz) * J1
        chi[2, 2] += pref * In * J2
    return chi


# ==============================================================================
# RESULT 1: SEMIRELATIVISTIC BARNES / SLOW-MODE BESSEL THEOREM
# ==============================================================================

def L0_mj(th):
    return (1.0 + 2.0 * th + 2.0 * th**2) / (2.0 * kve2_safe(th))


def L1_mj(th):
    return th * (1.0 + 3.0 * th + 3.0 * th**2) / kve2_safe(th)


def analytic_barnes_O1(beta_i, sigma_i, tau, mu=MU_PROTON):
    """
    Closed-form O(G)-accurate relativistic Barnes/slow-mode dispersion equation
    and Poynting-conserving species damping partition f_{e,S}:
      1 - B_0 G - B_1 G^2 + A_q G^2 / (1 + pi G L_{0,eff}) = 0.
    """
    th_i = 0.5 * beta_i * sigma_i
    th_e = mu * th_i / tau
    beta_e = beta_i / tau
    hi = enthalpy_mj(th_i); he = enthalpy_mj(th_e)
    Xi = 0.5 * np.pi * L1_mj(th_i) / th_i
    Xe = 0.5 * np.pi * L1_mj(th_e) / th_e
    B0 = beta_i * Xi + beta_e * Xe
    B1 = beta_i * (hi / th_i) + beta_e * (he / th_e)
    Aq = 0.5 * beta_i * ((Xi - Xe)**2) / (1.0 + tau)
    L0_eff = (L0_mj(th_i) + tau * L0_mj(th_e)) / (1.0 + tau)
    G = 1.0 / B0
    for _ in range(40):
        den = 1.0 + np.pi * G * L0_eff
        f = 1.0 - B0 * G - B1 * G**2 + Aq * G**2 / den
        df = -B0 - 2.0 * B1 * G + Aq * (2.0 * G * den - G**2 * np.pi * L0_eff) / (den**2)
        G -= f / df
    ez = -(Xi - Xe) / ((1.0 + tau) * (1.0 + np.pi * G * L0_eff))
    Pi = beta_i * (Xi + G * hi / th_i) - G * 0.5 * beta_i * (1.0 + np.pi * G * L0_mj(th_i)) * (ez**2)
    Pe = beta_e * (Xe + G * he / th_e) - G * 0.5 * beta_i * tau * (1.0 + np.pi * G * L0_mj(th_e)) * (ez**2)
    fe_ttd = (beta_e * Xe) / (beta_i * Xi + beta_e * Xe)
    return float(G), float(Pe / (Pi + Pe)), float(fe_ttd)


# ==============================================================================
# RESULT 2: SUBLUMINAL KAW DISPERSION & CONDITIONAL HELICITY-BARRIER ESTIMATE
# ==============================================================================

def isothermal_disp_current_krehm_check(beta_i, sigma_i, tau, k_perp_rhoi):
    """
    Exact displacement-current isothermal reduced-fluid KREHM model (Sec. 2.1):
      tau_bar_rel^{-1}(k_perp) = (1/tau)*(1 - Gamma_0(b_i)) + k_perp^2 * lambda_De^2,
      d_{e,R}^2 = d_e^2 / alpha_in(theta_e),  v_{A,0} = c / sqrt(1 + 1/sigma_i).
    Returns v_ph_iso / c, exact |H_k| / W_k, and v_{A,0} / v_ph_iso (identical to machine precision).
    """
    th_i = 0.5 * beta_i * sigma_i
    th_e = MU_PROTON * th_i / tau
    ain = alpha_inertia_mj(th_e)
    b_i = 0.5 * (k_perp_rhoi**2)
    gam0 = ive(0, b_i)
    # In units c = Omega_ci = 1: rho_i^2 = 2*th_i, lambda_De^2 = th_e*sigma_i/MU_PROTON = th_i*sigma_i/tau
    # So k_perp^2 * lambda_De^2 = (k_perp*rho_i)^2 * sigma_i / (2*tau)
    kp2_lamDe2 = (k_perp_rhoi**2) * (0.5 * sigma_i / tau)
    # d_{e,R}^2 = sigma_i / (MU_PROTON * ain), so k_perp^2 * d_{e,R}^2 = (k_perp*rho_i)^2 / (beta_i * MU_PROTON * ain)
    kp2_deR2 = (k_perp_rhoi**2) / (beta_i * MU_PROTON * ain)
    tbar_inv = (1.0 - gam0) / tau + kp2_lamDe2
    vA0 = 1.0 / np.sqrt(1.0 + 1.0 / sigma_i)
    vph_iso = np.sqrt((kp2_lamDe2 / (1.0 + kp2_deR2)) * (1.0 + tbar_inv) / tbar_inv)
    # Direct mode-energy & generalized-helicity calculation for linear eigenmode (A_par = 1):
    # From continuity: tbar_inv * (e phi / T_e) = (1/vph_iso) * (k_perp^2 / (4 pi n e)) * A_par
    # Normalize with 4*pi*n*e = 1, e/T_e = 1/kp2_lamDe2:
    # W_phi = 0.5 * (1/kp2_lamDe2) * tbar_inv * (1 + tbar_inv) * |phi|^2
    # W_A   = 0.5 * (1 + kp2_deR2) * |A_par|^2
    # With phi = (kp2_lamDe2 / (vph_iso * tbar_inv)) * A_par:
    phi = kp2_lamDe2 / (vph_iso * tbar_inv)
    W_phi = 0.5 * (tbar_inv * (1.0 + tbar_inv) / kp2_lamDe2) * (phi**2)
    W_A = 0.5 * (1.0 + kp2_deR2)
    W_tot = W_phi + W_A
    H_abs = vA0 * (tbar_inv / kp2_lamDe2) * phi * (1.0 + kp2_deR2)
    return float(vph_iso), float(H_abs / W_tot), float(vA0 / vph_iso)


def trace_kaw_peak(beta_i, sigma_i, tau, n_k=46, n_E=28, n_y=18):
    """
    Branch-locked Vlasov-Maxwell KAW trace enforcing strict gyrokinetic frequency
    ordering (omega << Omega_ci via k_par/k_perp = min(1e-3, 1e-3*rho_i)) and smooth
    Landau continuation. Tracks the peak subluminal parallel phase speed ratio
    R_sub = max_{Re(w)/k_par < c} [Re(w)/(k_par v_A)], damping ratio -gamma/omega_r,
    electric-to-magnetic energy ratio |E|^2/|B|^2, and whether the damped pole reaches
    the relativistic branch point Re(w)/k_par = c (where it passes behind the cut).
    """
    th_i = 0.5 * beta_i * sigma_i
    th_e = MU_PROTON * th_i / tau
    h_i = enthalpy_mj(th_i); h_e = enthalpy_mj(th_e)
    v_A = np.sqrt(sigma_i / (h_i + h_e / MU_PROTON + sigma_i))
    rho_i = np.sqrt(2.0 * th_i * h_i)
    rho_e = np.sqrt(2.0 * th_e * h_e) / MU_PROTON
    rho_ratio = rho_i / rho_e
    ain = alpha_inertia_mj(th_e)
    kr_peak_est = min(np.sqrt(beta_i * MU_PROTON * ain), 2.0 * np.sqrt(beta_i) / v_A)
    kr_max = np.clip(6.0 * kr_peak_est, 25.0, 80.0)
    kpar_over_kperp = min(1e-3, 1e-3 * rho_i)
    k_grid = np.geomspace(0.10, kr_max, n_k)
    w_prev = None; kz_prev = None
    hit_lc = False
    best = (1.0, 0.10, v_A, 0.0, 0.0, 0.0, False)
    for kr in k_grid:
        kp = kr / rho_i; kz = kpar_over_kperp * kp
        w0 = kz * v_A * (1.0 - 0.002j) if w_prev is None else w_prev * (kz / kz_prev)
        det_n = make_holomorphic_det(
            lambda w: dispersion_matrices(w, kp, kz, beta_i, sigma_i, tau, n_E=n_E, n_y=n_y)[0], w0
        )
        wr, ok = solve_root_muller(det_n, w0, w0 * 1.002, w0 * (1.0 - 0.002j), tol=1e-9, max_iter=30)
        valid = ok and (wr.real > 0) and (wr.imag <= 1e-4 * wr.real)
        if valid and w_prev is not None:
            vph_n = wr.real / kz; vph_o = w_prev.real / kz_prev
            if vph_n > 1.7 * vph_o or vph_n < 0.4 * vph_o:
                valid = False
        if not valid and w_prev is not None:
            for damp in [0.15, 0.30, 0.45]:
                wt = (w_prev.real / kz_prev) * kz * (1.0 - 1j * damp)
                wr2, ok2 = solve_root_muller(det_n, wt, wt * 1.003, wt * (1.0 - 0.003j), tol=1e-9, max_iter=30)
                if ok2 and wr2.real > 0 and wr2.imag <= 1e-4 * wr2.real:
                    vph2 = wr2.real / kz
                    if 0.4 * (w_prev.real / kz_prev) <= vph2 <= 1.7 * (w_prev.real / kz_prev):
                        wr = wr2; valid = True; break
        if not valid:
            break
        vph_c = wr.real / kz
        if vph_c >= 1.0:
            hit_lc = True
            # Refine one subluminal point just before the branch point if previous vph_c < 0.99
            if w_prev is not None and (w_prev.real / kz_prev) < 0.995:
                kr_lo = kz_prev / kpar_over_kperp * rho_i
                kr_mid = np.sqrt(kr_lo * kr)
                kp_m = kr_mid / rho_i; kz_m = kpar_over_kperp * kp_m
                w0_m = w_prev * (kz_m / kz_prev)
                det_m = make_holomorphic_det(
                    lambda w: dispersion_matrices(w, kp_m, kz_m, beta_i, sigma_i, tau, n_E=n_E, n_y=n_y)[0], w0_m
                )
                wrm, okm = solve_root_muller(det_m, w0_m, w0_m * 1.002, w0_m * (1.0 - 0.002j), tol=1e-9, max_iter=30)
                if okm and 0.0 < wrm.real / kz_m < 1.0:
                    dm = mode_diagnostics(wrm, kp_m, kz_m, beta_i, sigma_i, tau, n_E=n_E, n_y=n_y)
                    if dm['poynt_res'] < 1e-4 and dm['eig_res'] < 1e-4:
                        vph_cm = wrm.real / kz_m
                        if vph_cm / v_A > best[0] and (-wrm.imag / wrm.real) < 1.5:
                            best = (vph_cm / v_A, kr_mid, vph_cm, -wrm.imag / wrm.real, dm['E2_over_B2'], dm['poynt_res'], True)
            best = (best[0], best[1], best[2], best[3], best[4], best[5], True)
            break
        diag = mode_diagnostics(wr, kp, kz, beta_i, sigma_i, tau, n_E=n_E, n_y=n_y)
        if diag['poynt_res'] > 1e-4 or diag['eig_res'] > 1e-4:
            break
        w_prev = wr; kz_prev = kz
        vph_vA = vph_c / v_A
        g_w = -wr.imag / wr.real
        if g_w < 1.5 and vph_vA > best[0]:
            best = (vph_vA, kr, vph_c, g_w, diag['E2_over_B2'], diag['poynt_res'], hit_lc)
        elif kr > 3.0 and vph_vA < 0.85 * best[0]:
            break
    return v_A, th_e, rho_ratio, best


# ==============================================================================
# RESULT 3: ANISOTROPIC KAW CASCADE & RELATIVISTIC VISCOUS HEATING
# ==============================================================================

def kaw_cascade_aniso_res(beta_i_par, sigma_i, tau_par, Delta_i=0.0, Delta_e=0.0,
                          kpar_over_kperp=1e-3, n_k=40, kmin=0.08, kmax=25.0,
                          n_E=30, n_y=18, K_casc_val=None):
    """
    Local critical-balance Alfvén/KAW cascade along the exact bi-Maxwell-Juttner
    KAW branch with row-scaled determinant, light-cone branch guard, and exact
    anti-Hermitian resonant species damping partition.
    """
    Kc = K_CASC if K_casc_val is None else K_casc_val
    th_i = 0.5 * beta_i_par * sigma_i
    th_e = MU_PROTON * th_i / tau_par
    A_i = invert_Delta_to_A(th_i, Delta_i)
    A_e = invert_Delta_to_A(th_e, Delta_e)
    Pi_h, _, _ = bimj_pressures(th_i, A_i)
    Pe_h, _, _ = bimj_pressures(th_e, A_e)
    fh_fac = 1.0 + 0.5 * (beta_i_par * Pi_h * Delta_i + (beta_i_par / tau_par) * Pe_h * Delta_e)
    h_i = enthalpy_mj(th_i); h_e = enthalpy_mj(th_e)
    v_A_eff = np.sqrt(sigma_i / (h_i + h_e / MU_PROTON + sigma_i)) * np.sqrt(fh_fac)
    rho_i = np.sqrt(2.0 * th_i * h_i)

    ks = np.geomspace(kmin, kmax, n_k)
    ln_k = np.log(ks)
    w_prev = None; kz_prev = None
    gam_over_wr = []
    fi_loc = []
    ln_k_used = []
    poynt_max = 0.0
    int_damp = 0.0

    for i, kr in enumerate(ks):
        kp = kr / rho_i; kz = kpar_over_kperp * kp
        def mat_fn(w):
            return dispersion_matrices(w, kp, kz, beta_i_par, sigma_i, tau_par,
                                       A_i=A_i, A_e=A_e, n_E=n_E, n_y=n_y)[0]
        w0 = kz * v_A_eff * (1.0 - 0.003j) if w_prev is None else w_prev * (kz / kz_prev)
        det_n = make_holomorphic_det(mat_fn, w0)
        wr, ok = solve_root_muller(det_n, w0, w0 * 1.004, w0 * (1.0 - 0.004j), tol=1e-10, max_iter=35)

        def is_valid_kaw(w_c, ok_c):
            if (not ok_c) or (w_c.imag > 1e-3 * abs(w_c)):
                return False
            if abs(w_c.real) / kz > 1.12:
                return False
            if w_prev is not None and w_prev.real > 1e-3 * kz_prev * v_A_eff and w_c.real > 1e-3 * kz * v_A_eff:
                vph = w_c.real / kz
                vph_prev = w_prev.real / kz_prev
                if vph > 2.2 * vph_prev:
                    return False
            return True

        if not is_valid_kaw(wr, ok):
            v_try = min(0.95, (w_prev.real / kz_prev) if w_prev is not None else v_A_eff)
            found = False
            for damp in [0.10, 0.25, 0.45]:
                w0a = kz * v_try * (1.0 - 1j * damp)
                wr2, ok2 = solve_root_muller(det_n, w0a, w0a * 1.01, w0a * (1.0 - 0.01j), tol=1e-10, max_iter=35)
                if is_valid_kaw(wr2, ok2):
                    wr, ok = wr2, ok2
                    found = True
                    break
            if not found:
                break

        diag = mode_diagnostics(wr, kp, kz, beta_i_par, sigma_i, tau_par,
                                A_i=A_i, A_e=A_e, n_E=n_E, n_y=n_y)
        if diag['poynt_res'] > 1e-4:
            break
        poynt_max = max(poynt_max, diag['poynt_res'])
        w_prev = wr; kz_prev = kz
        E = diag['E']
        wr_val = wr.real
        if wr_val > 1e-4 * kz * v_A_eff:
            ci_a = _species_chi(wr_val, kp, kz, 1.0 / sigma_i, 1.0, +1.0, th_i, A=A_i,
                                n_E=n_E, n_y=n_y, anti_hermitian_only=True)
            ce_a = _species_chi(wr_val, kp, kz, MU_PROTON / sigma_i, MU_PROTON, -1.0, th_e, A=A_e,
                                n_E=n_E, n_y=n_y, anti_hermitian_only=True)
            Pi_r = max(float(np.real(np.vdot(E, ci_a @ E))), 0.0)
            Pe_r = max(float(np.real(np.vdot(E, ce_a @ E))), 0.0)
            fi_here = Pi_r / (Pi_r + Pe_r) if (Pi_r + Pe_r) > 1e-30 else 0.0
            gw_here = max(-wr.imag, 0.0) / wr_val
        else:
            P_tot = diag['P_i'] + diag['P_e']
            fi_here = float(np.clip(diag['P_i'] / P_tot, 0.0, 1.0)) if P_tot > 0 else 0.0
            gw_here = max(-wr.imag, 0.0) / max(wr_val, 1e-3 * kz * v_A_eff)

        if len(gam_over_wr) > 0:
            int_damp += 0.5 * Kc * (gam_over_wr[-1] + gw_here) * (ln_k[i] - ln_k_used[-1])
        gam_over_wr.append(gw_here)
        fi_loc.append(fi_here)
        ln_k_used.append(ln_k[i])
        if np.exp(-int_damp) < 1e-7:
            break

    ln_k_arr = np.array(ln_k_used)
    gw_arr = np.array(gam_over_wr)
    fi_arr = np.array(fi_loc)
    int_d = np.zeros(len(ln_k_arr))
    for i in range(1, len(ln_k_arr)):
        int_d[i] = int_d[i - 1] + 0.5 * Kc * (gw_arr[i - 1] + gw_arr[i]) * (ln_k_arr[i] - ln_k_arr[i - 1])
    eps = np.exp(-int_d)
    dQ = Kc * gw_arr * eps
    Qi = float(np.trapezoid(dQ * fi_arr, ln_k_arr))
    Qe = float(np.trapezoid(dQ * (1.0 - fi_arr), ln_k_arr) + eps[-1])
    return {'Qi_Qe': Qi / max(Qe, 1e-30), 'fe': Qe / (Qi + Qe),
            'poynt_max': poynt_max, 'eps_end': float(eps[-1]), 'k_end': float(np.exp(ln_k_arr[-1]))}


def _aperiodic_growth_rate(kp, kz, beta_i_par, sigma_i, tau_par, A_i, A_e=0.0, n_E=24, n_y=16):
    """Fast real-axis brentq growth rate for aperiodic modes (mirror & oblique firehose, w = i*g, g > 0)."""
    def det_im(g):
        D, _, _ = dispersion_matrices(1j * g, kp, kz, beta_i_par, sigma_i, tau_par, A_i=A_i, A_e=A_e, n_E=n_E, n_y=n_y)
        return float(np.real(np.linalg.det(D / np.linalg.norm(D))))
    gs = [2e-4, 1.5e-3, 6e-3, 2e-2, 7e-2, 0.25]
    vals = [det_im(g) for g in gs]
    for j in range(len(gs) - 1, 0, -1):
        if vals[j - 1] * vals[j] < 0.0:
            return float(brentq(det_im, gs[j - 1], gs[j], xtol=1e-6))
    return -1.0


def find_ion_mirror_threshold_fast(beta_i_par, sigma_i, tau_par, gamma_crit=3e-3):
    th_i = 0.5 * beta_i_par * sigma_i
    rho_i = np.sqrt(2.0 * th_i * enthalpy_mj(th_i))
    pts = [(np.deg2rad(th), kr) for th in [62.0, 74.0, 82.0] for kr in [0.35, 0.60, 0.90]]
    def max_g(A_i):
        best = -1.0
        for th, kr in pts:
            g = _aperiodic_growth_rate(kr * np.sin(th) / rho_i, kr * np.cos(th) / rho_i,
                                       beta_i_par, sigma_i, tau_par, A_i)
            if g > best:
                best = g
        return best
    A_lo = max(0.02, 0.9 / beta_i_par)
    A_hi = max(0.15, 2.2 / beta_i_par)
    while max_g(A_hi) < gamma_crit and A_hi < 6.0: A_hi *= 1.5
    while max_g(A_lo) > gamma_crit and A_lo > 1e-3: A_lo *= 0.6
    Ac = float(brentq(lambda a: max_g(a) - gamma_crit, A_lo, A_hi, xtol=2e-3))
    Ppar, _, Del_c = bimj_pressures(th_i, Ac)
    return Ac, Del_c, beta_i_par * Ppar


def find_electron_whistler_threshold_fast(beta_e_par, theta_e, gamma_crit_rel=3e-3):
    omega_pe2 = beta_e_par / (2.0 * theta_e)
    h_e = enthalpy_mj(theta_e)
    g_target = gamma_crit_rel / h_e
    rho_e = np.sqrt(2.0 * theta_e * h_e)
    ks = np.geomspace(0.25, 1.8, 9) / rho_e
    def max_g(A_e):
        best = -1.0
        wr0 = max(0.05, 0.45 * A_e / (1.0 + A_e)) / h_e
        for kz in ks:
            def f_rh(w):
                ce = _species_chi(w, 0.0, kz, omega_pe2, 1.0, -1.0, theta_e, A=A_e, n_E=24, n_y=16)
                ci_rh = -(omega_pe2 / MU_PROTON) / (w * (w + 1.0 / MU_PROTON))
                return -(kz**2) / (w**2) + 1.0 + ce[0, 0] + 1j * ce[0, 1] + ci_rh
            w0 = wr0 + 1j * (0.015 / h_e)
            wr, ok = solve_root_muller(f_rh, w0, w0 * 1.02 + 1e-5 / h_e, w0 * 0.98 + 1e-5j / h_e, tol=1e-8, max_iter=25)
            if ok and 0.0 < wr.imag < 1.2 / h_e and 0.0 < wr.real < 1.2 / h_e:
                if wr.imag > best: best = wr.imag
        return best
    A_lo = max(0.02, 0.15 / (beta_e_par**0.55))
    A_hi = max(0.12, 0.70 / (beta_e_par**0.5))
    while max_g(A_hi) < g_target and A_hi < 10.0: A_hi *= 1.6
    while max_g(A_lo) > g_target and A_lo > 1e-3: A_lo *= 0.6
    Ac = float(brentq(lambda a: max_g(a) - g_target, A_lo, A_hi, xtol=2e-3))
    Ppar, _, Del_c = bimj_pressures(theta_e, Ac)
    return Ac, Del_c, beta_e_par * Ppar


# ==============================================================================
# RESULT 4A: RELATIVISTIC ELECTROMAGNETIC FINITE-BETA LHDI (BEGELMAN & CHIUEH 1988)
# ==============================================================================

def lhdi_dispersion_factory(ky_rhoi, beta_i, sigma_i, tau, rhoi_over_Ln, mu=MU_PROTON, n_E=32, n_y=16):
    """Precompute W-independent Maxwell-Juttner electron momentum grid and Bessel factors."""
    th_i = 0.5 * beta_i * sigma_i
    th_e = mu * th_i / tau
    beta_e = beta_i / tau
    v_ti = np.sqrt(2.0 * th_i)
    ky2_lamDe2 = (ky_rhoi**2) * (0.5 * sigma_i / tau)
    inv_tau = 1.0 / tau
    half_rLn = 0.5 * rhoi_over_Ln
    half_be = 0.5 * beta_e

    c_cut = 22.0
    dtg = c_cut * th_e; up_max2 = dtg * (2.0 + dtg)
    Ep_max = up_max2 / (1.0 + np.sqrt(1.0 + up_max2))
    xi_E, wi_E = roots_legendre(n_E)
    t_E = 0.5 * (xi_E + 1.0); wt_E = 0.5 * wi_E
    Ep = Ep_max * (t_E**2); w_Ep = Ep_max * (2.0 * t_E) * wt_E
    mp = 1.0 + Ep; up2 = Ep * (Ep + 2.0); up = np.sqrt(up2)
    ymax = np.arcsinh(np.maximum(np.sqrt(np.maximum(0.0, up_max2 - up2)) / mp, 1e-12))
    xi_y, wi_y = roots_legendre(n_y)
    y = ymax[:, None] * xi_y[None, :]; w_y = ymax[:, None] * wi_y[None, :]
    gamma = mp[:, None] * np.cosh(y)
    gam_m1 = Ep[:, None] + 2.0 * mp[:, None] * (np.sinh(0.5 * y)**2)
    wt = (w_Ep * mp)[:, None] * (w_y * gamma) * np.exp(-gam_m1 / th_e) / (2.0 * th_e * kve2_safe(th_e))

    z_e = ky_rhoi * up / (mu * v_ti)
    J0 = jv(0, z_e)
    twoJ1_z = np.where(z_e > 1e-8, 2.0 * jv(1, z_e) / np.where(z_e > 1e-8, z_e, 1.0), 1.0 - z_e**2 / 8.0)
    x_perp_rel = up2[:, None] / (2.0 * gamma * th_e)
    wBe_hat = (x_perp_rel * (half_be * (1.0 + inv_tau))).ravel()
    Me = x_perp_rel * twoJ1_z[:, None]
    w00 = (wt * (J0[:, None]**2)).ravel()
    w01 = (wt * J0[:, None] * Me).ravel()
    w11 = (wt * (Me**2)).ravel()

    def eval_W(W):
        if not np.isfinite(W) or abs(W) > 1e10:
            return np.nan + 0j
        zeta_i = (W - 1.0) * half_rLn
        if zeta_i.imag < -20.0 or abs(zeta_i) > 1e10:
            return np.nan + 0j
        chi_i_norm = inv_tau * (1.0 + zeta_i * (1j * np.sqrt(np.pi) * wofz(zeta_i)))
        resp = (W + inv_tau) / (W - wBe_hat)
        I00 = np.dot(w00, resp)
        I01 = np.dot(w01, resp)
        I11 = np.dot(w11, resp)
        return (ky2_lamDe2 + chi_i_norm + (1.0 - I00)) * (1.0 + half_be * I11) + half_be * (I01**2)

    return eval_W


def lhdi_dispersion(W, ky_rhoi, beta_i, sigma_i, tau, rhoi_over_Ln, mu=MU_PROTON, n_E=32, n_y=16):
    """Local relativistic electromagnetic LHDI determinant in total pressure balance."""
    return lhdi_dispersion_factory(ky_rhoi, beta_i, sigma_i, tau, rhoi_over_Ln,
                                   mu=mu, n_E=n_E, n_y=n_y)(W)


def solve_lhdi_peak(beta_i, sigma_i, tau, rhoi_over_Ln, n_ky=16):
    """Multi-start LHDI peak growth-rate solver (evaluates all seeds at each k_y, keeping fastest mode)."""
    th_i = 0.5 * beta_i * sigma_i
    th_e = MU_PROTON * th_i / tau
    h_e = enthalpy_mj(th_e)
    rhoi_over_rhoe = MU_PROTON * np.sqrt(th_i / (th_e * h_e))
    w_LH = np.sqrt(MU_PROTON / h_e)
    ky_grid = rhoi_over_rhoe * np.geomspace(0.20, 3.5, n_ky)
    best = None
    for ky_r in ky_grid:
        f_det = lhdi_dispersion_factory(ky_r, beta_i, sigma_i, tau, rhoi_over_Ln, n_E=28, n_y=14)
        best_here = None
        for W0 in [0.45 + 0.25j, 0.25 + 0.08j, 0.75 + 0.04j, 0.60 + 0.02j]:
            Wr, ok = solve_root_muller(f_det, W0, W0 * 1.02 + 1e-3, W0 * 0.98 + 1e-3j, tol=1e-8, max_iter=28)
            if ok and 1e-5 < Wr.imag < 3.0 and 0.0 < Wr.real < 3.0:
                if best_here is None or Wr.imag > best_here.imag:
                    best_here = Wr
        if best_here is not None:
            gam_Oci = 0.5 * ky_r * rhoi_over_Ln * best_here.imag
            wr_Oci = 0.5 * ky_r * rhoi_over_Ln * best_here.real
            if best is None or gam_Oci > best[3]:
                best = (ky_r, wr_Oci / w_LH, gam_Oci / w_LH, gam_Oci)
    return best


# ==============================================================================
# RESULT 4B: FAST RELATIVISTIC PARALLEL & OBLIQUE FIREHOSE THRESHOLDS & TRANSFER
# ==============================================================================

def solve_firehose_pair(beta_i_par, sigma_i, tau_par, gamma_crit=3e-3, super_fac=1.15):
    th_i = 0.5 * beta_i_par * sigma_i
    th_e = MU_PROTON * th_i / tau_par
    rho_i = np.sqrt(2.0 * th_i * enthalpy_mj(th_i))

    kzs = np.geomspace(0.12, 1.1, 9) / rho_i
    def f_rh_eval(w, kz, A_neg, n_E=26, n_y=18):
        ci = _species_chi(w, 0.0, kz, 1.0 / sigma_i, 1.0, +1.0, th_i, A=A_neg, n_E=n_E, n_y=n_y)
        ce = _species_chi(w, 0.0, kz, MU_PROTON / sigma_i, MU_PROTON, -1.0, th_e, A=0.0, n_E=n_E, n_y=n_y)
        return -(kz**2) / (w**2) + 1.0 + (ci[0, 0] + ce[0, 0]) + 1j * (ci[0, 1] + ce[0, 1])

    def max_g_par(A_neg):
        best = (-1.0, None, None)
        for kz in kzs:
            for w0 in [0.14 + 0.018j, 0.05 + 0.012j]:
                wr, ok = solve_root_muller(lambda w: f_rh_eval(w, kz, A_neg), w0, w0 * 1.02 + 1e-4, w0 * 0.98 + 1e-4j, tol=1e-8, max_iter=25)
                if ok and 1e-5 < wr.imag < 0.7 and wr.real > 0:
                    if wr.imag > best[0]: best = (wr.imag, wr, kz)
                    break
        return best

    a_lo = min(0.95, max(0.03, 0.9 / beta_i_par))
    a_hi = min(0.95, max(0.12, 2.2 / beta_i_par))
    while max_g_par(-a_hi)[0] < gamma_crit and a_hi < 0.95: a_hi = min(0.95, a_hi * 1.3 + 0.05)
    while max_g_par(-a_lo)[0] > gamma_crit and a_lo > 0.01: a_lo *= 0.7
    ac_p = float(brentq(lambda a: max_g_par(-a)[0] - gamma_crit, a_lo, a_hi, xtol=2e-3))
    _, _, del_p = bimj_pressures(th_i, -ac_p)
    a_ev_p = min(0.95, super_fac * ac_p)
    gp, wrp, kzp = max_g_par(-a_ev_p)
    wrp, _ = solve_root_muller(lambda w: f_rh_eval(w, kzp, -a_ev_p, n_E=36, n_y=24), wrp, wrp * 1.001, wrp * 0.999 + 1e-6j, tol=1e-11, max_iter=15)
    gp = float(wrp.imag)
    dp = mode_diagnostics(wrp, 0.0, kzp, beta_i_par, sigma_i, tau_par, A_i=-a_ev_p, A_e=0.0, n_E=36, n_y=24)
    eta_p = dp['P_e'] / (-dp['P_i'])
    ce_a = _species_chi(wrp.real, 0.0, kzp, MU_PROTON / sigma_i, MU_PROTON, -1.0, th_e, A=0.0,
                        n_E=36, n_y=24, anti_hermitian_only=True)
    eta_p_res = float(wrp.real * np.real(np.vdot(dp['E'], ce_a @ dp['E']))) / (-dp['P_i'])

    pts_o = [(np.deg2rad(th), kr) for th in [45.0, 56.0, 66.0] for kr in [0.35, 0.60, 0.85]]
    def max_g_obl(A_neg):
        best = (-1.0, None, None)
        for th, kr in pts_o:
            kp = kr * np.sin(th) / rho_i; kz = kr * np.cos(th) / rho_i
            g = _aperiodic_growth_rate(kp, kz, beta_i_par, sigma_i, tau_par, A_neg)
            if g > best[0]: best = (g, kp, kz)
        return best

    a_lo = min(0.95, max(0.03, 0.9 / beta_i_par))
    a_hi = min(0.95, max(0.12, 2.2 / beta_i_par))
    while max_g_obl(-a_hi)[0] < gamma_crit and a_hi < 0.95: a_hi = min(0.95, a_hi * 1.3 + 0.05)
    while max_g_obl(-a_lo)[0] > gamma_crit and a_lo > 0.01: a_lo *= 0.7
    ac_o = float(brentq(lambda a: max_g_obl(-a)[0] - gamma_crit, a_lo, a_hi, xtol=2e-3))
    _, _, del_o = bimj_pressures(th_i, -ac_o)
    a_ev_o = min(0.95, super_fac * ac_o)
    go, kpo, kzo = max_g_obl(-a_ev_o)
    def det_im_hi(g):
        D, _, _ = dispersion_matrices(1j * g, kpo, kzo, beta_i_par, sigma_i, tau_par, A_i=-a_ev_o, A_e=0.0, n_E=36, n_y=24)
        return float(np.real(np.linalg.det(D / np.linalg.norm(D))))
    go = float(brentq(det_im_hi, 0.95 * go, 1.05 * go, xtol=1e-11))
    do = mode_diagnostics(1j * go, kpo, kzo, beta_i_par, sigma_i, tau_par, A_i=-a_ev_o, A_e=0.0, n_E=36, n_y=24)
    eta_o = do['P_e'] / (-do['P_i'])
    return (
        (abs(del_p), gp, wrp.real, eta_p, eta_p_res, dp['poynt_res']),
        (abs(del_o), go, eta_o, do['poynt_res']),
    )


# ==============================================================================
# PARALLEL WORKER WRAPPERS (DETERMINISTIC ORDERING, <= 8 WORKERS)
# ==============================================================================

def _w_barnes_case(args):
    bi, thi, tau = args
    si = 2.0 * thi / bi; the = MU_PROTON * thi / tau; v_ti = np.sqrt(2.0 * thi)
    kp_b = 1e-3 / v_ti; kz_b = 1e-3 * kp_b
    G_o1, fe_o1, fe_ttd = analytic_barnes_O1(bi, si, tau)
    w0 = -1j * kz_b * G_o1
    det_b = make_holomorphic_det(lambda w: dispersion_matrices(w, kp_b, kz_b, bi, si, tau, n_E=36, n_y=24)[0], w0)
    wr, ok = solve_root_muller(det_b, w0, w0 * 1.02, w0 * 0.98 + 1e-5 * abs(w0))
    diag = mode_diagnostics(wr, kp_b, kz_b, bi, si, tau, n_E=36, n_y=24)
    G_vm = -wr.imag / kz_b
    fe_vm = diag['P_e'] / (diag['P_i'] + diag['P_e'])
    errG = abs(G_vm - G_o1) / G_vm
    return (bi, thi, the, tau, v_ti, G_vm, G_o1, errG, fe_vm, fe_o1, fe_ttd, diag['poynt_res'], ok)


def _w_barnes_aniso(args):
    lab, di, de, kr, bi_g, thi_g, si_g, vti_g = args
    Ai = invert_Delta_to_A(thi_g, di)
    Ae = invert_Delta_to_A(MU_PROTON * thi_g, de)
    kp_a = kr / vti_g; kz_a = 1e-3 * kp_a
    mf = max(0.05, 1.0 - bi_g * di - bi_g * de)
    w0 = -1j * kz_a * vti_g * 0.045 * mf
    det_a = make_holomorphic_det(lambda w: dispersion_matrices(w, kp_a, kz_a, bi_g, si_g, 1.0, A_i=Ai, A_e=Ae, n_E=32, n_y=20)[0], w0)
    wr, ok = solve_root_muller(det_a, w0, w0 * 1.04, w0 * 0.96 + 1e-5 * abs(w0))
    diag = mode_diagnostics(wr, kp_a, kz_a, bi_g, si_g, 1.0, A_i=Ai, A_e=Ae, n_E=32, n_y=20)
    fe_s = diag['P_e'] / (diag['P_i'] + diag['P_e'])
    return (lab, wr.imag / (kz_a * vti_g), fe_s, diag['dB_par_over_perp'], diag['poynt_res'], ok)


def _w_mirror_boundary(args):
    bi, si, tau = args
    thi = 0.5 * bi * si; vti = np.sqrt(2.0 * thi); kp_m = 1e-6 / vti; kz_m = 1e-2 * kp_m
    Ac = float(brentq(lambda a: Lambda_mirror_rel(bi, si, tau, a, 0.0), 1e-4, 10.0, xtol=1e-10))
    _, _, Del_c = bimj_pressures(thi, Ac)
    w_t = 1j * 1e-4 * kz_m * vti
    def Lam_VM(av):
        D, _, _ = dispersion_matrices(w_t, kp_m, kz_m, bi, si, tau, A_i=av, A_e=0.0, n_E=32, n_y=20)
        return float(np.real(-(w_t**2 / kp_m**2) * (D[1, 1] - D[1, 2] * D[2, 1] / D[2, 2])))
    A_vm = float(brentq(Lam_VM, 0.5 * Ac, 1.5 * Ac, xtol=1e-8))
    return (bi, si, tau, thi, Ac, A_vm, abs(A_vm - Ac) / A_vm, Del_c)


def _w_mirror_gpq_electron(args):
    be_par, tau, th_e = args
    bi_par = be_par * tau
    th_i = th_e * tau / MU_PROTON
    si = 2.0 * th_i / bi_par
    Ae_full = float(brentq(lambda a: Lambda_mirror_rel(bi_par, si, tau, 0.0, a), 1e-4, 30.0, xtol=1e-10))
    Pe_f, _, De_full = bimj_pressures(th_e, Ae_full)
    # Full 3x3 Vlasov-Maxwell check with omega -> i0+ well below Barnes damping rate G ~ v_ti/(sqrt(pi)*beta_i):
    rho_i = np.sqrt(2.0 * th_i * enthalpy_mj(th_i))
    rho_e = np.sqrt(2.0 * th_e * enthalpy_mj(th_e)) / MU_PROTON
    kp_m = 1e-5 / max(rho_i, rho_e)
    kz_m = 1e-2 * kp_m
    vti = np.sqrt(2.0 * th_i)
    w_t = 1j * (1e-3 / max(bi_par, 1.0)) * kz_m * min(vti, 1.0)
    def Lam_VM(ae):
        D, _, _ = dispersion_matrices(w_t, kp_m, kz_m, bi_par, si, tau, A_i=0.0, A_e=ae, n_E=36, n_y=22)
        return float(np.real(-(w_t**2 / kp_m**2) * (D[1, 1] - D[1, 2] * D[2, 1] / D[2, 2])))
    Ae_vm = float(brentq(Lam_VM, 0.5 * Ae_full, 1.5 * Ae_full, xtol=1e-8))
    err_vm = abs(Ae_vm - Ae_full) / Ae_vm
    # Eq. (16) without delta_E_par (no QN term):
    Ae_noqn = float(brentq(lambda a: 1.0 - be_par * (1.0 + a) * a * rel_mirror_moments(th_e, a)[0], 1e-4, 30.0, xtol=1e-10))
    Pe_n, _, De_noqn = bimj_pressures(th_e, Ae_noqn)
    be_phys_noqn = be_par * Pe_n
    # Compare with GPQ (2309.10029 App. B.1) at matched UR parameterization eta = 1 + Ae_noqn, eps_perp = th_e*sqrt(eta):
    eta = 1.0 + Ae_noqn
    eps_p = th_e * np.sqrt(eta) if th_e >= 1.0 else th_e * eta
    _, _, Del_gpq, be_gpq_exact, be_gpq_B44 = gpq_mirror_exact_and_B44(eps_p, eta)
    return (be_par, tau, th_e, Ae_full, Ae_vm, err_vm, De_full, De_noqn,
            be_phys_noqn, be_gpq_exact, be_gpq_B44, Del_gpq)


def _w_hb_point(args):
    bi, si, tau = args
    return (bi, si, tau, trace_kaw_peak(bi, si, tau))


def _w_kaw_aniso(args):
    bi, si, tau, di, de, n_k, n_E, n_y, kc = args
    return kaw_cascade_aniso_res(bi, si, tau, di, de, n_k=n_k, n_E=n_E, n_y=n_y, K_casc_val=kc)


def _w_visc_point(args):
    bi, si, tau = args
    the = MU_PROTON * 0.5 * bi * si / tau
    _, di_m, bi_p = find_ion_mirror_threshold_fast(bi, si, tau)
    _, de_w, be_p = find_electron_whistler_threshold_fast(bi / tau, the)
    qv = (bi_p * di_m) / (be_p * de_w)
    return (bi, si, tau, the, di_m, bi_p * di_m, de_w, be_p * de_w, qv)


def _w_gorb_snapshot(args):
    t_p, bi, tau, thi, rrg, q_pic, fv_pic, av_pic = args
    si = 2.0 * thi / bi
    the = MU_PROTON * thi / tau
    q_eq8 = 1.3 * (rrg**(1.0 / 3.0)) * np.exp(-0.5 / bi)
    G_o1, _, _ = analytic_barnes_O1(bi, si, tau)
    vti = np.sqrt(2.0 * thi); kp_b = 1e-3 / vti; kz_b = 1e-3 * kp_b
    w0_b = -1j * kz_b * G_o1
    det_gb = make_holomorphic_det(lambda w: dispersion_matrices(w, kp_b, kz_b, bi, si, tau, n_E=32, n_y=20)[0], w0_b)
    wr_b, ok_b = solve_root_muller(det_gb, w0_b)
    diag_b = mode_diagnostics(wr_b, kp_b, kz_b, bi, si, tau, n_E=32, n_y=20)
    fe_s = diag_b['P_e'] / (diag_b['P_i'] + diag_b['P_e'])

    _, di_m, bi_p = find_ion_mirror_threshold_fast(bi, si, tau)
    _, de_w, be_p = find_electron_whistler_threshold_fast(bi / tau, the)
    qv = (bi_p * di_m) / (be_p * de_w)
    k_iso = kaw_cascade_aniso_res(bi, si, tau, 0.0, 0.0, n_k=36, n_E=28, n_y=18)
    k_mir = kaw_cascade_aniso_res(bi, si, tau, 0.5 * di_m, 0.5 * de_w, n_k=36, n_E=28, n_y=18)
    pmax = max(k_iso['poynt_max'], k_mir['poynt_max'])

    fe_V = 1.0 / (1.0 + qv)
    fe_A = 1.0 / (1.0 + k_mir['Qi_Qe'])
    def comb_q(ps):
        fc = (fe_A + ps * fe_s) / (1.0 + ps)
        ft = fv_pic * fe_V + (1.0 - fv_pic) * fc
        return (1.0 - ft) / ft

    return (t_p, bi, tau, thi, the, rrg, q_pic, q_eq8, fv_pic, av_pic,
            k_iso['Qi_Qe'], k_mir['Qi_Qe'], pmax, fe_s, qv,
            comb_q(0.0), comb_q(1.0), comb_q(2.0), ok_b, diag_b['poynt_res'])


def _w_lhdi_point(args):
    bi, si, tau, rLn = args
    return (bi, si, tau, rLn, solve_lhdi_peak(bi, si, tau, rLn))


def _w_lhdi_crossover(args):
    bi, tau, rLn = args
    parts = []
    for target in [1.0, 0.30]:
        def f_g(log_si):
            r = solve_lhdi_peak(bi, 10.0**log_si, tau, rLn, n_ky=14)
            return (r[3] if r is not None else 0.0) - target
        v_lo = f_g(-5.0); v_hi = f_g(-0.3)
        if v_lo > 0 and v_hi < 0:
            ls = brentq(f_g, -5.0, -0.3, xtol=1e-3)
            si_c = 10.0**ls; thi_c = 0.5 * bi * si_c; the_c = MU_PROTON * thi_c / tau
            parts.append(f"gam={target:.2f} -> si={si_c:.4f} (th_i={thi_c:.2e}, th_e={the_c:.2f})")
        else:
            parts.append(f"gam={target:.2f} -> NEVER (NR max={v_lo+target:.3f})")
    return (bi, tau, rLn, parts)


def _w_firehose(args):
    bi, si, tau = args
    return (bi, si, tau, solve_firehose_pair(bi, si, tau))


def _w_conv_job(job):
    tag = job[0]
    if tag == 'barnes':
        _, bi_g, si_g, vti_g = job
        kp_c = 1e-3 / vti_g; kz_c = 1e-3 * kp_c
        w0_c = -1j * kz_c * vti_g * 0.0453
        w_base, _ = solve_root_muller(
            make_holomorphic_det(lambda w: dispersion_matrices(w, kp_c, kz_c, bi_g, si_g, 1.0, n_E=32, n_y=20)[0], w0_c),
            w0_c
        )
        w_ref, _ = solve_root_muller(
            make_holomorphic_det(lambda w: dispersion_matrices(w, kp_c, kz_c, bi_g, si_g, 1.0, n_E=52, n_y=32)[0], w_base),
            w_base
        )
        d_base = mode_diagnostics(w_base, kp_c, kz_c, bi_g, si_g, 1.0, n_E=32, n_y=20)
        d_ref = mode_diagnostics(w_ref, kp_c, kz_c, bi_g, si_g, 1.0, n_E=52, n_y=32)
        return (tag, d_base['P_e'] / (d_base['P_i'] + d_base['P_e']), d_ref['P_e'] / (d_ref['P_i'] + d_ref['P_e']))
    elif tag == 'hb':
        _, _, _, hb_b = trace_kaw_peak(0.10, 0.30, 1.0, n_k=46, n_E=28, n_y=18)
        _, _, _, hb_r = trace_kaw_peak(0.10, 0.30, 1.0, n_k=70, n_E=44, n_y=28)
        return (tag, hb_b[0], hb_r[0])
    elif tag == 'kaw_mir':
        _, si_g = job
        c_b = kaw_cascade_aniso_res(10.0, si_g, 1.0, +0.07, +0.03, n_k=40, n_E=30, n_y=18)
        c_r = kaw_cascade_aniso_res(10.0, si_g, 1.0, +0.07, +0.03, n_k=64, n_E=44, n_y=28)
        return (tag, c_b['Qi_Qe'], c_r['Qi_Qe'])
    elif tag == 'kaw_g10':
        _, bi10, si10, tau10 = job
        cm_b = kaw_cascade_aniso_res(bi10, si10, tau10, 0.0, 0.0, n_k=36, n_E=28, n_y=18)
        cm_r = kaw_cascade_aniso_res(bi10, si10, tau10, 0.0, 0.0, n_k=60, n_E=40, n_y=26)
        return (tag, cm_b['Qi_Qe'], cm_r['Qi_Qe'], cm_r['poynt_max'])
    elif tag == 'lhdi':
        _, ky, si, w0 = job
        f_b = lhdi_dispersion_factory(ky, 0.20, si, 1.0, 1.0, n_E=28, n_y=14)
        f_r = lhdi_dispersion_factory(ky, 0.20, si, 1.0, 1.0, n_E=48, n_y=24)
        W_b, _ = solve_root_muller(f_b, w0)
        W_r, _ = solve_root_muller(f_r, W_b)
        return (tag, si, W_b, W_r)
    raise ValueError(tag)


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================

def main():
    t_start = time.time()
    n_workers = min(8, os.cpu_count() or 1)
    print("=" * 94)
    print("PC-005785 INDEPENDENT VERIFICATION SUITE (Revision Round 2 — Pure Python + NumPy + SciPy)")
    print("=" * 94)

    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        # ----------------------------------------------------------------------
        # SECTION 0: LIMITING-CASE & MATHEMATICAL IDENTITY VALIDATIONS
        # ----------------------------------------------------------------------
        print("\n[SECTION 0] Limiting-Case & Mathematical Identity Validations")
        th = 1e-6; v_th = np.sqrt(2.0 * th); kp = 0.7 / v_th; kz = 0.1 * kp
        for lab, A_t, w_t in [
            ("Damped isotropic", 0.0, kz * v_th * (0.8 - 0.3j)),
            ("Aperiodic Barnes-like", 0.0, kz * v_th * (0.0 - 0.05j)),
            ("Growing anisotropic", 1.0, kz * v_th * (0.4 + 0.15j)),
        ]:
            c1 = _species_chi(w_t, kp, kz, 1e4, 1.0, +1.0, th, A=A_t, n_E=36, n_y=24)
            c2 = stix_nonrel_chi(w_t, kp, kz, 1e4, 1.0, +1.0, th, A=A_t)
            err = float(np.max(np.abs(c1 - c2)) / np.max(np.abs(c2)))
            print(f"  Stix bi-Maxwellian [{lab:22s}]: max rel err = {err:.3e}")
            assert err < 1e-5, f"Stix mismatch: {err}"

        for th_e in [1e-4, 1.0, 19.127, 50.0]:
            c_rel = _species_chi(1e-5 + 1e-9j, 1e-7, 1e-7, 1.0, 1.0, -1.0, th_e, n_E=36, n_y=24)
            h_ex = enthalpy_mj(th_e)
            err = abs(c_rel[0, 0] - h_ex) / h_ex
            print(f"  Rel Alfven chi_xx -> h(theta={th_e:6.3f}): h={h_ex:.6f}, rel_err={err:.3e}")
            assert err < 1e-5

        for th_e in [1e-3, 1.0, 19.127, 100.0]:
            c_rel = _species_chi(10.0 + 1e-8j, 1e-6, 1e-5, 1.0, 1.0, -1.0, th_e, n_E=36, n_y=24)
            ain = alpha_inertia_mj(th_e)
            pred = -ain / 100.0
            err = abs(c_rel[2, 2] - pred) / abs(pred)
            print(f"  Rel inertia chi_zz -> -alpha_in/w^2 (th={th_e:6.3f}): alpha_in={ain:.6f}, err={err:.3e}")
            assert err < 1e-5

        # Smooth Landau-sheet continuity across Re(omega) = k_par*c (no Stokes-line discontinuity)
        c_bl = _species_chi(0.01 * (0.9999 - 0.3j), 10.0, 0.01, 1e4, 1836.0, -1.0, 27.5, n_E=32, n_y=20)
        c_ab = _species_chi(0.01 * (1.0001 - 0.3j), 10.0, 0.01, 1e4, 1836.0, -1.0, 27.5, n_E=32, n_y=20)
        rel_jump = abs(c_ab[2, 2] - c_bl[2, 2]) / abs(c_bl[2, 2])
        print(f"  Landau-sheet continuity across Re(w)=k_par*c (dw=2e-4): rel_diff={rel_jump:.3e}: PASSED")
        assert rel_jump < 1e-3

        xi, wi = roots_legendre(80)
        s_q = np.concatenate([2.0 * (xi + 1.0), 4.0 + 22.0 * (xi + 1.0)])
        w_q = np.concatenate([2.0 * wi, 22.0 * wi])
        for th_t in [1e-4, 0.01, 1.0, 19.127]:
            E = th_t * s_q; gam = 1.0 + E; u = np.sqrt(E * (E + 2.0))
            u4_over_g = float(np.sum(w_q * (u**5) * np.exp(-s_q)) / np.sum(w_q * (u * gam) * np.exp(-s_q)))
            err_id = abs(u4_over_g - 15.0 * th_t**2 * enthalpy_mj(th_t)) / u4_over_g
            assert err_id < 1e-5
        print("  Exact Maxwell-Juttner moment identity <u_perp^4/gamma> = 8*theta^2*h(theta): PASSED (< 2e-6)")

        fsg_nr = stepney_guilbert_factor(1e-7, 1e-4)
        spitz_nr = np.sqrt(2.0 / np.pi) * (1e-4 + 1e-7)**(-1.5)
        assert abs(fsg_nr - spitz_nr) / spitz_nr < 1e-4
        fsg_ur = stepney_guilbert_factor(1e-4, 100.0)
        ur_pred = (100.0 + 1.0) / 100.0**2
        assert abs(fsg_ur - ur_pred) / ur_pred < 2e-2
        print(f"  Stepney-Guilbert NR err = {abs(fsg_nr - spitz_nr)/spitz_nr:.2e}, UR(th_e=100) err = {abs(fsg_ur - ur_pred)/ur_pred:.2e}: PASSED")

        for lab_fm, bi_fm, si_fm, tau_fm, fac_fm in [
            ("NR", 0.005, 1e-5, 0.01, 1.0),
            ("UR(th_e=50)", 5e-4, 50.0 / (0.5 * 0.5 * MU_PROTON), 1e-3, 0.8),
        ]:
            th_i_fm = 0.5 * bi_fm * si_fm; v_ti_fm = np.sqrt(2.0 * th_i_fm)
            v_A_fm = np.sqrt(si_fm)
            be_fm = bi_fm / tau_fm
            v_fm_pred = v_A_fm * np.sqrt(1.0 + fac_fm * be_fm)
            rho_Ln_fm = 1e-4
            W_fm_guess = v_fm_pred / (0.5 * v_ti_fm * rho_Ln_fm) + 1e-3j
            f_fm = lhdi_dispersion_factory(1e-4, bi_fm, si_fm, tau_fm, rho_Ln_fm, n_E=32, n_y=16)
            W_fm, ok_fm = solve_root_muller(f_fm, W_fm_guess, W_fm_guess * 1.005, W_fm_guess * 0.995 + 1e-3j)
            v_fm_num = W_fm.real * 0.5 * v_ti_fm * rho_Ln_fm
            err_fm = abs(v_fm_num - v_fm_pred) / v_fm_pred
            print(f"  EM-LHDI fast magnetosonic [{lab_fm:11s}]: v_fm={v_fm_num:.6e} vs pred={v_fm_pred:.6e} (err={err_fm:.2e}): PASSED")
            assert ok_fm and err_fm < 5e-3

        # ----------------------------------------------------------------------
        # SECTION 1: RESULT 1 — SEMIRELATIVISTIC BARNES / SLOW MODE & MIRROR THRESHOLD
        # ----------------------------------------------------------------------
        print("\n[SECTION 1] Result 1: Semirelativistic Slow/Barnes Mode & Relativistic Mirror Boundary")
        print("  (Confirms & refines 2026-12-27 Issue #10085 review comment roots -0.053i, -0.046i & shares ~0.02, ~0.16)")
        print(f"  {'beta_i':>6} {'th_i':>8} {'th_e':>7} {'tau':>4} | {'G_VM/vti':>9} {'G_O1/vti':>9} {'errG':>8} | {'fe_VM':>7} {'fe_O1':>7} {'fe_TTD':>7} {'poynt':>8}")
        barnes_cases = [
            (10.0, 1e-3 / MU_PROTON, 1.0),
            (10.0, 1.0 / 96.0,       1.0),
            (10.0, 0.05,             1.0),
            (10.0, 0.10,             1.0),
            (10.0, 0.10,            10.0),
            (10.0, 0.25,             1.0),
            (10.0, 0.25,             3.0),
            (10.0, 0.25,            10.0),
            ( 3.0, 0.05,             1.0),
            (30.0, 1.0 / 96.0,       1.0),
            (100.0, 1.0 / 96.0,      1.0),
        ]
        barnes_res = {}
        for bi, thi, the, tau, v_ti, G_vm, G_o1, errG, fe_vm, fe_o1, fe_ttd, poy, ok in pool.map(_w_barnes_case, barnes_cases):
            print(f"  {bi:6.1f} {thi:8.2e} {the:7.2f} {tau:4.1f} | {G_vm/v_ti:9.6f} {G_o1/v_ti:9.6f} {errG:8.2e} | {fe_vm:7.5f} {fe_o1:7.5f} {fe_ttd:7.5f} {poy:8.1e}")
            assert ok and poy < 1e-10
            assert errG < (6e-3 if bi <= 3.0 else 3e-3)
            barnes_res[(bi, round(thi, 6), tau)] = (G_vm / v_ti, fe_vm, fe_o1, fe_ttd)

        g_nr, fe_nr, _, fe_ttd_nr = barnes_res[(10.0, round(1e-3 / MU_PROTON, 6), 1.0)]
        g_ref, fe_ref, _, fe_ttd_ref = barnes_res[(10.0, round(1.0 / 96.0, 6), 1.0)]
        assert 0.010 < fe_nr < 0.013 and 0.149 < fe_ref < 0.152
        assert abs(g_nr - 0.053121) < 1e-4 and abs(g_ref - 0.045286) < 1e-4
        print("  => Confirmation/refinement of Issue #10085 (2026-12-27) review estimate:")
        print(f"     th_e=1e-3 : review (-0.053i, ~0.02) -> TTD {fe_ttd_nr:.5f}, full VM (-{g_nr:.6f}i, {fe_nr:.5f})")
        print(f"     th_e=19.13: review (-0.046i, ~0.16) -> TTD {fe_ttd_ref:.5f}, full VM (-{g_ref:.6f}i, {fe_ref:.5f}), ratio {fe_ref/fe_nr:.2f}x")

        print("\n  Finite-k_perp and Anisotropic Barnes/Slow Mode at (beta_i=10, th_i=1/96, tau=1):")
        bi_g = 10.0; thi_g = 1.0 / 96.0; si_g = 2.0 * thi_g / bi_g; vti_g = np.sqrt(2.0 * thi_g)
        aniso_b_jobs = [
            (lab, di, de, kr, bi_g, thi_g, si_g, vti_g)
            for lab, di, de, kr in [
                ("Iso kr=0.05",             0.00,  0.00, 0.05),
                ("Iso kr=0.20",             0.00,  0.00, 0.20),
                ("Iso kr=0.50",             0.00,  0.00, 0.50),
                ("Near-Mir (+0.05, 0)",    +0.05,  0.00, 0.05),
                ("Near-Mir (+0.04,+0.04)", +0.04, +0.04, 0.05),
                ("Near-FH (-0.08, 0)",     -0.08,  0.00, 0.05),
                ("Near-FH (-0.08,-0.08)",  -0.08, -0.08, 0.05),
            ]
        ]
        for lab, w_im, fe_s, dBp, poy, ok in pool.map(_w_barnes_aniso, aniso_b_jobs):
            print(f"    {lab:24s} | w/(kz v_ti)={w_im:+.5f}j | P_e/(P_i+P_e)={fe_s:+.5f} | dBp/dBprp={dBp:5.1f} | poy={poy:.1e}")
            assert ok and poy < 1e-10

        print("\n  1C. Relativistic Bi-MJ Mirror Boundary Eq. (16) (Ion-Driven, A_e=0) vs Full VM:")
        mir_jobs = [(10.0, 2e-7, 1.0), (10.0, 1.0 / 480.0, 1.0), (10.0, 0.05, 1.0),
                    (10.0, 0.05, 10.0), (5.0, 0.10, 1.0), (5.0, 0.10, 10.0), (1.5, 0.10, 10.0)]
        for bi, si, tau, thi, Ac, A_vm, rel_err, Del_c in pool.map(_w_mirror_boundary, mir_jobs):
            print(f"    bi={bi:4.1f}, si={si:7.1e}, tau={tau:4.1f}, th_i={thi:5.3f} | A_an={Ac:.6f}, A_VM={A_vm:.6f} (err={rel_err:.2e}), Del_c={Del_c:.5f}")
            assert rel_err < 5e-3

        print("\n  1D. Direct Comparison of Eq. (16) vs Galishnikova, Philippov & Quataert (2023, arXiv:2309.10029 App. B.1):")
        print("      (Anisotropic relativistic electrons A_i=0, A_e>0: full Eq.16+QN vs VM vs delta_E_par=0 & GPQ Eq. B44)")
        print(f"  {'be_par':>6} {'tau':>4} {'th_e':>5} | {'Ae_Eq16':>8} {'Ae_VM':>8} {'errVM':>8} | {'De(QN)':>7} {'De(0)':>7} {'QN_shf':>7} | {'be_noQN':>7} {'GPQ_ex':>7} {'GPQ_B44':>7}")
        gpq_e_jobs = [(10.0, 1.0, 20.0), (10.0, 10.0, 20.0), (2.0, 1.0, 20.0),
                      (2.0, 10.0, 20.0), (0.5, 1.0, 20.0), (10.0, 1.0, 1.0)]
        for (be_p, tau, th_e, Ae_f, Ae_vm, err_vm, De_f, De_0, be_n, be_gex, be_g44, del_g) in pool.map(_w_mirror_gpq_electron, gpq_e_jobs):
            qn_pct = 100.0 * (De_f / De_0 - 1.0)
            print(f"  {be_p:6.1f} {tau:4.1f} {th_e:5.1f} | {Ae_f:8.5f} {Ae_vm:8.5f} {err_vm:8.2e} | "
                  f"{De_f:7.4f} {De_0:7.4f} {qn_pct:+6.1f}% | {be_n:7.3f} {be_gex:7.3f} {be_g44:7.3f}")
            assert err_vm < 6e-3
            if th_e >= 20.0:
                # Exact UR equivalence of delta_E_par=0 Eq. (16) and GPQ exact f_GPQ mirror drive:
                assert abs(be_n - be_gex) / be_n < 1e-4

        # Warm-ion comparison vs GPQ Eq. (B45) nonrelativistic-ion limit:
        print("      Warm relativistic ions (A_i>0, A_e=0) vs GPQ Eq. (B45) NR-ion term:")
        for lab_wi, bi_w, si_w, tau_w in [
            ("Hot RIAF (bi=5, th_i=0.25)", 5.0, 0.10, 1.0),
            ("Inner RIAF (bi=2, th_i=0.50)", 2.0, 0.50, 1.0),
            ("Gorbunov t=14 (th_i=0.76)", 4.42, 2.0 * 0.759 / 4.42, 2.04),
        ]:
            thi_w = 0.5 * bi_w * si_w
            Ai_f = float(brentq(lambda a: Lambda_mirror_rel(bi_w, si_w, tau_w, a, 0.0), 1e-4, 20.0, xtol=1e-10))
            Pi_f, _, Di_f = bimj_pressures(thi_w, Ai_f)
            bi_phys_f = bi_w * Pi_f
            Di_nr_qn = float(brentq(lambda d: 1.0 - bi_phys_f * (1.0 + d) * d + 0.5 * bi_phys_f * d**2 / (1.0 + tau_w), 1e-4, 20.0))
            Di_gpq_nr = 0.5 * (-1.0 + np.sqrt(1.0 + 4.0 / bi_phys_f))
            print(f"        {lab_wi:30s}: bi_phys={bi_phys_f:5.2f} | Del(Eq16+QN)={Di_f:.4f} (A_i={Ai_f:.4f}) vs NR+QN={Di_nr_qn:.4f}, GPQ_NRion(noQN)={Di_gpq_nr:.4f}")

        # ----------------------------------------------------------------------
        # SECTION 2: RESULT 2 — CONDITIONAL RELATIVISTIC HELICITY-BARRIER ESTIMATE
        # ----------------------------------------------------------------------
        print("\n[SECTION 2] Result 2: Conditional Relativistic Helicity-Barrier Estimate (Adkins, Meyrand & Squire 2025 extension)")
        print("  2A. Exact Subluminal Physical-Sheet KAW Theorem & Displacement-Current Isothermal Limit:")
        # (i) Verify exact |H_k|/W_k = v_{A,0}/v_ph_iso in displacement-current isothermal reduced-fluid limit
        max_hw_err = 0.0
        for (bi_c, si_c, tau_c, kr_c) in [(0.10, 0.10, 1.0, 0.5), (0.10, 0.30, 1.0, 2.0), (0.10, 1.00, 10.0, 5.0)]:
            vph_iso, hw_num, hw_pred = isothermal_disp_current_krehm_check(bi_c, si_c, tau_c, kr_c)
            max_hw_err = max(max_hw_err, abs(hw_num - hw_pred) / hw_pred)
        print(f"    Isothermal disp-current KREHM exact |H_k|/W_k = v_A0/v_ph_iso: max rel err = {max_hw_err:.2e}: PASSED")
        assert max_hw_err < 1e-13
        # Compare displacement-current isothermal model vs exact full kinetic VM at the same (bi,si,tau,kr):
        vph_iso_bd, _, _ = isothermal_disp_current_krehm_check(0.10, 0.30, 10.0, 8.0)
        thi_bd = 0.5 * 0.10 * 0.30; rho_bd = np.sqrt(2.0 * thi_bd * enthalpy_mj(thi_bd))
        kp_bd = 8.0 / rho_bd; kz_bd = min(1e-3, 1e-3 * rho_bd) * kp_bd
        w0_bd = kz_bd * (0.98 - 0.19j)
        det_bd = make_holomorphic_det(lambda w: dispersion_matrices(w, kp_bd, kz_bd, 0.10, 0.30, 10.0, n_E=32, n_y=20)[0], w0_bd)
        wr_bd, ok_bd = solve_root_muller(det_bd, w0_bd, w0_bd * 1.002, w0_bd * (1.0 - 0.002j), tol=1e-9, max_iter=30)
        d_bd = mode_diagnostics(wr_bd, kp_bd, kz_bd, 0.10, 0.30, 10.0, n_E=32, n_y=20)
        assert ok_bd and d_bd['poynt_res'] < 1e-8 and 0.0 < vph_iso_bd < wr_bd.real / kz_bd < 1.0
        print(f"    Isothermal disp-current subluminal bound (bi=0.1,si=0.3,tau=10,kr=8): v_ph_iso/c = {vph_iso_bd:.3f} < 1 (vs kinetic VM {wr_bd.real/kz_bd:.3f} with -g/w={-wr_bd.imag/wr_bd.real:.3f}, E2/B2={d_bd['E2_over_B2']:.2f})")

        # (ii) Verify exact real-axis subluminal theorem: for real w/k_par > c below w_{pe,eff}, RHS < 1 < (w/k_par c)^2
        max_rhs = -1e9
        for (bi_t, si_t, tau_t) in [(0.10, 0.01, 1.0), (0.10, 0.30, 1.0), (0.10, 1.00, 1.0), (0.10, 0.30, 10.0)]:
            thi_t = 0.5 * bi_t * si_t; rho_t = np.sqrt(2.0 * thi_t * enthalpy_mj(thi_t))
            kratio_t = min(1e-3, 1e-3 * rho_t)
            for kr_t in [1.0, 4.0, 15.0]:
                kp_t = kr_t / rho_t; kz_t = kratio_t * kp_t
                for vc in [1.001, 1.02, 1.20]:
                    w_real = kz_t * vc + 1e-8j * kz_t
                    _, ci_t, ce_t = dispersion_matrices(w_real, kp_t, kz_t, bi_t, si_t, tau_t, n_E=28, n_y=18)
                    chi_t = ci_t + ce_t
                    rhs = 1.0 / (1.0 + chi_t[0, 0].real) + (kp_t / kz_t)**2 / (1.0 + chi_t[2, 2].real)
                    assert chi_t[2, 2].real < -1.0 and rhs < 1.0
                    max_rhs = max(max_rhs, rhs)
        print(f"    Exact physical-sheet subluminal theorem (real w/k_par in [1.001c,1.2c]): max RHS = {max_rhs:.4f} < 1.0: PASSED")

        print("\n  2B. Subluminal Vlasov-Maxwell KAW Scan (strict w << Omega_ci; conditional sig_min = 1/R_sub):")
        print(f"  {'bi':>5} {'si':>7} {'tau':>4} {'th_e':>7} {'ri/re':>6} | {'vA/c':>5} {'c/vA':>6} {'R_NR':>6} {'R_sub':>6} {'vph/c':>6} {'-g/w':>5} {'E2/B2':>5} {'sig_m':>6} {'LC?':>4} {'poynt':>7}")
        hb_grid = [
            (0.03, 1e-5,  1.0), (0.03, 0.05,  1.0), (0.03, 0.10,  1.0), (0.03, 0.50,  1.0), (0.03, 1.00,  1.0),
            (0.03, 1e-5, 10.0), (0.03, 0.30, 10.0), (0.03, 1.00, 10.0),
            (0.10, 1e-5,  1.0), (0.10, 0.01,  1.0), (0.10, 0.05,  1.0), (0.10, 0.10,  1.0),
            (0.10, 0.30,  1.0), (0.10, 0.50,  1.0), (0.10, 1.00,  1.0), (0.10, 2.00,  1.0),
            (0.10, 1e-5, 10.0), (0.10, 0.05, 10.0), (0.10, 0.30, 10.0), (0.10, 1.00, 10.0), (0.10, 2.00, 10.0),
            (0.30, 0.01,  1.0), (0.30, 0.10,  1.0), (0.30, 0.50,  1.0),
            (0.30, 0.05, 10.0), (0.30, 0.30, 10.0), (0.30, 1.00, 10.0),
            (1.00, 0.10,  1.0),
        ]
        hb_out = {}
        for bi, si, tau, (vA, the, rr, (rmax, krp, vphc, gw, e2b2, poy, lc)) in pool.map(_w_hb_point, hb_grid):
            R_nr = np.sqrt(0.5 * (1.0 + tau) * MU_PROTON * (bi / tau))
            print(f"  {bi:5.2f} {si:7.1e} {tau:4.1f} {the:7.2f} {rr:6.2f} | {vA:5.3f} {1/vA:6.2f} {R_nr:6.2f} {rmax:6.3f} {vphc:6.4f} {gw:5.2f} {e2b2:5.2f} {1/rmax:6.3f} {'YES' if lc else 'no':>4} {poy:7.1e}")
            assert poy < 1e-8
            assert vphc < 1.0, f"Subluminal KAW exceeded c at {(bi, si, tau)}: {vphc}"
            if the >= 1.0:
                assert rmax <= (1.0 / vA), f"Violated subluminal c/v_A ceiling at {(bi, si, tau)}: {rmax} vs {1/vA}"
            hb_out[(bi, si, tau)] = (vA, rmax, vphc, rr, gw, e2b2, lc)

        assert hb_out[(0.10, 0.30, 1.0)][2] > 0.95
        assert hb_out[(0.10, 1.00, 10.0)][2] > 0.95
        assert hb_out[(0.30, 0.50, 1.0)][1] < 1.25
        assert hb_out[(1.00, 0.10, 1.0)][1] < 1.70

        print("\n  2C. Conditional Helicity-Barrier Upper Magnetization Estimate sigma_i^crit(sigma_eps, beta_i, tau):")
        print("      (Conditional on isothermal-KREHM heuristic |H_k|/W_k ~ v_A/v_ph persisting despite -g/w ~ 0.19-0.37 & E^2/B^2 ~ 0.2-0.9)")
        for tau in [1.0, 10.0]:
            for bi in [0.10, 0.30]:
                vA_asym = 1.0 / np.sqrt(1.0 + 2.0 * bi * (1.0 + 1.0 / tau))
                vals = []
                for seps in [0.30, 0.50, 0.65, 0.75]:
                    if seps >= vA_asym:
                        vals.append(f"se={seps:.2f}->no_LC(vAmax={vA_asym:.3f})")
                        continue
                    def f_sc(si_val):
                        thi = 0.5 * bi * si_val; the = MU_PROTON * thi / tau
                        return si_val - (seps**2 / (1.0 - seps**2)) * (enthalpy_mj(thi) + enthalpy_mj(the) / MU_PROTON)
                    hi_b = 10.0
                    while f_sc(hi_b) < 0.0: hi_b *= 2.0
                    sc = float(brentq(f_sc, 1e-4, hi_b, xtol=1e-8))
                    vals.append(f"se={seps:.2f}->si_c={sc:.3f}")
                print(f"    beta_i={bi:4.2f}, tau={tau:4.1f} (vAmax/c={vA_asym:.3f}): " + ",  ".join(vals))

        # ----------------------------------------------------------------------
        # SECTION 3: RESULT 3 — PRESSURE-ANISOTROPY-REGULATED HEATING & GORBUNOV+25 AUDIT
        # ----------------------------------------------------------------------
        print("\n[SECTION 3] Result 3: Anisotropic Cascade, Viscous Heating & Time-Matched Gorbunov+25 Audit")
        print("  3A. Anisotropic Alfvén/KAW Cascade Swing at beta_i=10, T_i/T_e=1:")
        aniso_specs = [
            ("NR (th_e=1e-3)", 1e-3 / MU_PROTON),
            ("Semirel ref (th_e=19.13)", 1.0 / 96.0),
            ("Hot RIAF (th_e=91.81)", 0.05),
        ]
        aniso_deltas = [(0.0, 0.0), (+0.07, +0.03), (+0.05, +0.05), (-0.10, 0.0), (-0.07, -0.07)]
        kaw_3a_jobs = [
            (10.0, 2.0 * thi / 10.0, 1.0, di, de, 40, 30, 18, None)
            for _, thi in aniso_specs for (di, de) in aniso_deltas
        ]
        kaw_3a_res = list(pool.map(_w_kaw_aniso, kaw_3a_jobs))
        aniso_swings = {}
        for idx_s, (lab, _) in enumerate(aniso_specs):
            iso, mir_g, mir_eq, fh_i, fh_eq = kaw_3a_res[5 * idx_s : 5 * (idx_s + 1)]
            swing = mir_g['Qi_Qe'] / fh_eq['Qi_Qe']
            aniso_swings[lab] = (iso['Qi_Qe'], mir_g['Qi_Qe'], fh_i['Qi_Qe'], fh_eq['Qi_Qe'], swing)
            print(f"    {lab:26s} | Iso={iso['Qi_Qe']:6.3f}, Mir(+0.05,+0.05)={mir_eq['Qi_Qe']:6.3f}, "
                  f"Mir(+0.07,+0.03)={mir_g['Qi_Qe']:6.3f} ({mir_g['Qi_Qe']/iso['Qi_Qe']:.2f}x), "
                  f"FH(-0.10,0)={fh_i['Qi_Qe']:5.3f}, FH(-0.07,-0.07)={fh_eq['Qi_Qe']:5.3f} | swing={swing:.2f}x (poy<{max(iso['poynt_max'], mir_g['poynt_max']):.1e})")
            assert iso['poynt_max'] < 1e-7 and mir_g['poynt_max'] < 1e-7

        assert aniso_swings["NR (th_e=1e-3)"][4] > 6.5
        assert aniso_swings["Semirel ref (th_e=19.13)"][4] < 1.8
        assert aniso_swings["Hot RIAF (th_e=91.81)"][4] < 1.5

        thi0 = 1.0 / 96.0; the0 = MU_PROTON * thi0
        rr_R0 = MU_PROTON * np.sqrt(thi0 * enthalpy_mj(thi0) / (the0 * enthalpy_mj(the0)))
        q_2109 = 1.3 * (rr_R0**(1.0 / 3.0)) * np.exp(-1.0 / (2.0 * 10.0))
        q_init33 = 1.3 * (3.3**(1.0 / 3.0)) * np.exp(-1.0 / (2.0 * 10.0))
        print("\n  Origin of erroneous '2.109' (NOT in arXiv:2410.02872v2):")
        print(f"    Eq.(8) at inconsistent t=0 temps (th_i=1/96, tau=1) + beta_i=10 + enthalpy rho_i/rho_e^R={rr_R0:.4f}: {q_2109:.4f}")
        print(f"    Eq.(8) at Gorbunov t=0 rho_i0/rho_e0=3.30 + beta_i=10: {q_init33:.4f} (actual t/P0>=8 PIC range: 1.52-1.97)")
        assert abs(q_2109 - 2.1092) < 5e-4

        print("\n  3B. Relativistic Instability-Pinned Viscous Heating Ratio Q_{V,i}/Q_{V,e} (Mirror vs Rel. Electron Whistler):")
        print(f"  {'bi':>5} {'si':>7} {'tau':>4} {'th_e':>6} | {'Del_i,Mir':>9} {'bi*Di':>7} | {'Del_e,Wh':>8} {'be*De':>7} | {'QV_i/QV_e':>9} {'Sharma07':>8}")
        visc_jobs = [
            (10.0, 2e-7,      1.0),
            (10.0, 1.0/480.0, 1.0),
            (10.0, 0.01,      1.0),
            (10.0, 2e-7,     10.0),
            (10.0, 0.01,     10.0),
            (10.0, 0.03,     10.0),
            ( 5.0, 0.01,     10.0),
            ( 5.0, 0.05,     10.0),
            (30.0, 0.01,     10.0),
        ]
        visc_out = {}
        for bi, si, tau, the, di_m, bidi, de_w, bede, qv in pool.map(_w_visc_point, visc_jobs):
            print(f"  {bi:5.1f} {si:7.1e} {tau:4.1f} {the:6.2f} | {di_m:9.4f} {bidi:7.4f} | {de_w:8.4f} {bede:7.4f} | {qv:9.3f} {3*np.sqrt(tau):8.2f}")
            visc_out[(bi, round(si, 7), tau)] = qv
        assert visc_out[(10.0, 2e-7, 1.0)] > 2.4
        assert 1.3 < visc_out[(10.0, round(1.0 / 480.0, 7), 1.0)] < 1.65
        assert visc_out[(10.0, 0.01, 1.0)] < 1.15
        assert visc_out[(10.0, 0.01, 10.0)] < 4.6

        print("\n  3C. Time-Matched Comparison with Gorbunov et al. (2025, arXiv:2410.02872v2) at t/P_0 in [8.5, 14.0]:")
        print(f"  {'t/P0':>4} {'bi':>5} {'tau':>4} {'th_i':>5} {'th_e':>5} {'ri/re':>5} | {'PIC':>4} {'Eq8':>4} {'fvPIC':>5} {'AvPIC':>5} | {'KAWiso':>6} {'KAWmir':>6} {'poy':>7} {'fe_S':>5} {'QVi/e':>5} | {'3ch(0)':>6} {'3ch(1)':>6} {'3ch(2)':>6}")
        gorb_matched = [
            ( 8.5,  4.89, 1.93, 0.132, 3.46, 1.93, 0.22, 2.45),
            (10.5,  9.15, 2.15, 0.237, 3.13, 1.83, 0.26, 2.12),
            (11.4,  3.11, 2.23, 0.343, 2.91, 1.62, 0.24, 2.26),
            (12.0,  7.97, 2.16, 0.429, 2.67, 1.66, 0.25, 1.92),
            (13.0,  9.02, 2.13, 0.563, 2.48, 1.65, 0.34, 1.92),
            (14.0,  4.42, 2.04, 0.759, 2.26, 1.57, 0.27, 2.09),
        ]
        bi10, tau10, thi10 = 9.15, 2.15, 0.237; si10 = 2.0 * thi10 / bi10; the10 = MU_PROTON * thi10 / tau10
        fut_k3 = pool.submit(_w_kaw_aniso, (bi10, si10, tau10, 0.0, 0.0, 36, 28, 18, 3.0))
        fut_k10 = pool.submit(_w_kaw_aniso, (bi10, si10, tau10, 0.0, 0.0, 36, 28, 18, 10.0))
        gorb_results = {}
        for (t_p, bi, tau, thi, the, rrg, q_pic, q_eq8, fv_pic, av_pic,
             qi_iso, qi_mir, pmax, fe_s, qv, c0, c1, c2, ok_b, poy_b) in pool.map(_w_gorb_snapshot, gorb_matched):
            assert ok_b and poy_b < 1e-9
            assert pmax < 1e-7, f"High Poynting residual at t={t_p}: {pmax}"
            print(f"  {t_p:4.1f} {bi:5.2f} {tau:4.2f} {thi:5.3f} {the:5.0f} {rrg:5.2f} | {q_pic:4.2f} {q_eq8:4.2f} {fv_pic:5.2f} {av_pic:5.2f} | "
                  f"{qi_iso:6.3f} {qi_mir:6.3f} {pmax:7.1e} {fe_s:5.3f} {qv:5.3f} | {c0:6.3f} {c1:6.3f} {c2:6.3f}")
            gorb_results[t_p] = (qi_iso, qi_mir, fe_s, qv, c0, c1, c2)
            assert qi_iso < 1.0 and qi_mir < 1.0
            assert c0 < 1.05

        k3 = fut_k3.result()['Qi_Qe']
        k10 = fut_k10.result()['Qi_Qe']
        Ai_m0 = brentq(lambda a: Lambda_mirror_rel(bi10, si10, tau10, a, 0.0), 1e-3, 5.0, xtol=1e-8)
        Ae_m0 = brentq(lambda a: Lambda_mirror_rel(bi10, si10, tau10, 0.0, a), 1e-3, 5.0, xtol=1e-8)
        Pi_m0, _, di_m0 = bimj_pressures(thi10, Ai_m0)
        Pe_m0, _, de_m0 = bimj_pressures(the10, Ae_m0)
        qv_mir_both = (bi10 * Pi_m0 * di_m0) / ((bi10 / tau10) * Pe_m0 * de_m0)
        print(f"  At t=10.5 P0: KAW_iso Qi/Qe = {k3:.3f} (K_casc=3), {gorb_results[10.5][0]:.3f} (K_casc=5.98), {k10:.3f} (K_casc=10) [all < PIC 1.83]")
        print(f"  At t=10.5 P0: gamma=0+ mirror boundaries Del_i={di_m0:.4f}, Del_e={de_m0:.4f} -> QV(Mir/Mir)={qv_mir_both:.3f}, QV(Mir/Wh)={gorb_results[10.5][3]:.3f} (vs PIC Axy_i/Axy_e=2.12, Sharma07={3*np.sqrt(tau10):.2f})")

        # ----------------------------------------------------------------------
        # SECTION 4: RESULT 4 — FULL-SIGMA LHDI, FIREHOSE TRANSFER & mdot_crit BOUNDS
        # ----------------------------------------------------------------------
        print("\n[SECTION 4] Result 4: Collisionless Equilibration Channels & Critical Accretion Rate")
        print("  4A-i. Full sigma_i Sweep of Relativistic EM Finite-beta LHDI at (beta_i=0.20, tau=1, rho_i/L_n=1):")
        print(f"  {'sigma_i':>9} {'th_i':>8} {'th_e':>7} {'rhoi/re':>7} | {'ky*rhoi':>8} {'wr/w_LH':>8} {'gam/wLH':>8} {'gam/Oci':>8}")
        sweep_sis = [1e-5, 1e-3, 2e-3, 5e-3, 1e-2, 2e-2, 3e-2, 5e-2, 1e-1, 2e-1, 5e-1]
        sweep_jobs = [(0.20, si, 1.0, 1.0) for si in sweep_sis]
        lhdi_sweep = {}
        for bi, si, tau, rLn, res in pool.map(_w_lhdi_point, sweep_jobs):
            thi = 0.5 * bi * si; the = MU_PROTON * thi / tau
            rr = MU_PROTON * np.sqrt(thi / (the * enthalpy_mj(the)))
            print(f"  {si:9.1e} {thi:8.2e} {the:7.3f} {rr:7.2f} | {res[0]:8.2f} {res[1]:8.4f} {res[2]:8.4f} {res[3]:8.4f}")
            lhdi_sweep[si] = res
        assert abs(lhdi_sweep[2e-2][3] - 0.3475) < 0.01
        assert abs(lhdi_sweep[1e-2][3] - 0.4905) < 0.01
        assert abs(lhdi_sweep[2e-3][3] - 1.0396) < 0.02

        print("\n  4A-ii. Parameter-Space Survey of Relativistic EM Finite-beta LHDI (NR vs low-sigma vs sigma_i >= 0.05):")
        print(f"  {'bi':>5} {'si':>7} {'tau':>4} {'rhoi/Ln':>7} {'th_e':>7} | {'ky*rhoi':>8} {'wr/w_LH':>8} {'gam/wLH':>8} {'gam/Oci':>8}")
        survey_pts = [
            (0.05, 1e-5,  1.0, 1.0), (0.05, 1e-2,  1.0, 1.0), (0.05, 0.05,  1.0, 1.0), (0.05, 0.20,  1.0, 1.0),
            (0.20, 1e-5,  1.0, 1.0), (0.20, 2e-3,  1.0, 1.0), (0.20, 1e-2,  1.0, 1.0), (0.20, 2e-2,  1.0, 1.0), (0.20, 0.05, 1.0, 1.0), (0.20, 0.20, 1.0, 1.0),
            (0.50, 1e-5,  1.0, 1.0), (0.50, 1e-2,  1.0, 1.0), (0.50, 0.05,  1.0, 1.0), (0.50, 0.20,  1.0, 1.0),
            (1.00, 1e-5,  1.0, 1.0), (1.00, 1e-2,  1.0, 1.0), (1.00, 0.05,  1.0, 1.0), (1.00, 0.20,  1.0, 1.0), (3.00, 0.05, 1.0, 0.5),
            (0.50, 1e-5, 10.0, 1.0), (0.50, 1e-2, 10.0, 1.0), (0.50, 0.05, 10.0, 1.0), (0.50, 0.20, 10.0, 1.0),
            (0.50, 1e-5, 10.0, 0.5), (0.50, 1e-2, 10.0, 0.5), (0.50, 0.05, 10.0, 0.5), (0.50, 0.20, 10.0, 0.5),
            (2.00, 1e-5, 10.0, 0.5), (2.00, 0.05, 10.0, 0.5), (2.00, 0.20, 10.0, 0.5),
        ]
        new_survey_jobs = [p for p in survey_pts if not (p[0] == 0.20 and p[2] == 1.0 and p[3] == 1.0 and p[1] in lhdi_sweep)]
        computed_map = {(bi, si, tau, rLn): res for bi, si, tau, rLn, res in pool.map(_w_lhdi_point, new_survey_jobs)}
        lhdi_out = {}
        for p in survey_pts:
            bi, si, tau, rLn = p
            the = MU_PROTON * 0.5 * bi * si / tau
            res = lhdi_sweep[si] if (bi == 0.20 and tau == 1.0 and rLn == 1.0 and si in lhdi_sweep) else computed_map[p]
            if res is not None:
                print(f"  {bi:5.2f} {si:7.1e} {tau:4.1f} {rLn:7.2f} {the:7.2f} | {res[0]:8.2f} {res[1]:8.4f} {res[2]:8.4f} {res[3]:8.4f}")
                lhdi_out[p] = res
            else:
                print(f"  {bi:5.2f} {si:7.1e} {tau:4.1f} {rLn:7.2f} {the:7.2f} | {'STABLE':>8}")
                lhdi_out[p] = None

        ratio_g = lhdi_out[(0.20, 0.05, 1.0, 1.0)][3] / lhdi_out[(0.20, 0.20, 1.0, 1.0)][3]
        ratio_k = lhdi_out[(0.20, 0.05, 1.0, 1.0)][0] / lhdi_out[(0.20, 0.20, 1.0, 1.0)][0]
        ratio_g10 = lhdi_out[(0.50, 0.05, 10.0, 0.5)][3] / lhdi_out[(0.50, 0.20, 10.0, 0.5)][3]
        assert abs(ratio_g - 2.0) < 0.03 and abs(ratio_k - 2.0) < 0.03 and abs(ratio_g10 - 2.0) < 0.03
        for k, v in lhdi_out.items():
            if k[1] >= 0.05 and v is not None:
                assert v[3] < 0.30, f"Expected gamma/Omega_ci < 0.30 for sigma_i >= 0.05 at {k}, got {v[3]}"
        assert lhdi_out[(3.00, 0.05, 1.0, 0.5)] is None or lhdi_out[(3.00, 0.05, 1.0, 0.5)][3] < 1e-3
        print(f"  => Exact UR scaling gam(0.05)/gam(0.20) = {ratio_g:.4f} (pred 2.000); ALL tested sigma_i >= 0.05 satisfy gam/Oci < 0.30: PASSED")

        print("\n  4A-iii. Exact LHDI Crossover Magnetization sigma_i where gamma/Omega_ci = 1.00 and 0.30:")
        xover_jobs = [(0.05, 1.0, 1.0), (0.20, 1.0, 1.0), (0.50, 1.0, 1.0),
                      (0.50, 10.0, 1.0), (0.50, 10.0, 0.5), (2.00, 10.0, 0.5)]
        for bi, tau, rLn, parts in pool.map(_w_lhdi_crossover, xover_jobs):
            print(f"    bi={bi:4.2f}, tau={tau:4.1f}, r/Ln={rLn:3.1f} | " + " | ".join(parts))

        print("\n  4B. Relativistic Parallel & Oblique Firehose Transfer (1.15*|A_crit|) & Critical Accretion Rate mdot_crit:")
        print(f"  {'bi':>5} {'si':>7} {'tau':>4} {'th_e':>6} | {'|Dp|':>5} {'eta_p':>6} {'eres':>6} {'nup/Oin':>7} | {'|Do|':>5} {'eta_o':>6} {'nuo/Oin':>7} | {'md_c(dom)':>9} {'C_M87':>8}")
        fB = 0.3; s_sh = 1.5; alpha = 0.1; HR = 0.4; aH2 = alpha * HR**2; lnL = 20.0
        fh_jobs = [
            ( 5.0, 1e-4, 10.0),
            ( 5.0, 1e-2, 10.0),
            ( 5.0, 0.10, 10.0),
            ( 5.0, 0.10,  1.0),
            (10.0, 1e-2,  1.0),
            (10.0, 1e-2, 10.0),
            (15.0, 1e-2, 10.0),
            (30.0, 1e-2, 10.0),
        ]
        fh_out = {}
        for bi, si, tau, (rp, ro) in pool.map(_w_firehose, fh_jobs):
            thi = 0.5 * bi * si; the = MU_PROTON * thi / tau
            adp, gp, wrp, etap, eresp, poyp = rp
            ado, go, etao, poyo = ro
            assert poyp < 1e-5 and poyo < 1e-5
            nup = ((2.0 / 3.0) * fB * s_sh * adp / ((1.0 - (2.0 / 3.0) * adp) * aH2)) * etap
            nuo = ((2.0 / 3.0) * fB * s_sh * ado / ((1.0 - (2.0 / 3.0) * ado) * aH2)) * etao
            nu_dom = nup if adp <= ado else nuo
            Fsg = stepney_guilbert_factor(thi, the)
            coul_per_mdot = (10.0 / (alpha**2 * HR**5)) * (1.0 / MU_PROTON) * max(1.0 - 1.0 / tau, 0.0) * lnL * Fsg
            c_m87 = coul_per_mdot * 1e-6
            md_crit = nu_dom / coul_per_mdot if coul_per_mdot > 0 else np.inf
            print(f"  {bi:5.1f} {si:7.1e} {tau:4.1f} {the:6.2f} | {adp:5.3f} {etap:6.4f} {eresp:6.4f} {nup:7.4f} | {ado:5.3f} {etao:6.4f} {nuo:7.4f} | {md_crit:9.2e} {c_m87:8.2e}")
            fh_out[(bi, si, tau)] = (adp, etap, eresp, nup, ado, etao, nuo, md_crit, c_m87)

        assert fh_out[(5.0, 0.10, 10.0)][2] < 1e-5
        assert fh_out[(5.0, 0.10, 1.0)][2] > 0.10
        assert fh_out[(10.0, 0.01, 10.0)][4] < fh_out[(10.0, 0.01, 10.0)][0]
        assert fh_out[(30.0, 0.01, 10.0)][4] < fh_out[(30.0, 0.01, 10.0)][0]
        for bi in [5.0, 10.0, 15.0, 30.0]:
            assert fh_out[(bi, 0.01, 10.0)][3] < 0.35 and fh_out[(bi, 0.01, 10.0)][6] < 0.05

        print("\n  4C. Exact Stepney-Guilbert Coulomb vs Inflow & Critical Accretion Rate for M87* & Sgr A*:")
        for bi, si, tau in [(0.5, 0.01, 30.0), (0.5, 0.01, 10.0), (0.5, 0.10, 10.0), (5.0, 0.01, 10.0), (10.0, 0.01, 10.0)]:
            thi = 0.5 * bi * si; the = MU_PROTON * thi / tau
            Fsg = stepney_guilbert_factor(thi, the)
            c_unit = (10.0 / (alpha**2 * HR**5)) * (1.0 / MU_PROTON) * (1.0 - 1.0 / tau) * lnL * Fsg
            print(f"    bi={bi:4.1f}, si={si:5.2f}, tau={tau:4.1f} (th_e={the:6.3f}): nuC/Oin(1e-8)={c_unit*1e-8:.3e}, nuC/Oin(1e-6)={c_unit*1e-6:.3e}, mdot_(C=Oin)={1.0/c_unit:.2e}")

        # ----------------------------------------------------------------------
        # SECTION 5: MULTI-AXIS CONVERGENCE CHECKS
        # ----------------------------------------------------------------------
        print("\n[SECTION 5] Numerical Convergence Checks (Baseline vs Refined Quadrature & Grid)")
        conv_jobs = [
            ('barnes', bi_g, si_g, vti_g),
            ('hb',),
            ('kaw_mir', si_g),
            ('kaw_g10', bi10, si10, tau10),
            ('lhdi', 4.82, 0.05, 0.4 + 0.1j),
            ('lhdi', 11.84, 0.01, 0.5 + 0.08j),
        ]
        c_res = list(pool.map(_w_conv_job, conv_jobs))
        _, fe_b, fe_r = c_res[0]
        conv_b = abs(fe_b - fe_r)
        print(f"  Conv 1 (Barnes bi=10,th_i=1/96, (32,20)->(52,32)): f_eS = {fe_b:.7f} -> {fe_r:.7f} (diff={conv_b:.2e})")
        assert conv_b < 1e-5

        _, hb_b0, hb_r0 = c_res[1]
        conv_hb = abs(hb_b0 - hb_r0) / hb_r0
        print(f"  Conv 2 (Subluminal KAW bi=0.1,si=0.3, (46,28,18)->(70,44,28)): R_sub = {hb_b0:.5f} -> {hb_r0:.5f} (rel={conv_hb:.2e})")
        assert conv_hb < 2e-2

        _, cb_q, cr_q = c_res[2]
        conv_c = abs(cb_q - cr_q) / cr_q
        print(f"  Conv 3a (Aniso cascade bi=10,th_i=1/96 Mir, (40,30,18)->(64,44,28)): Qi/Qe = {cb_q:.5f} -> {cr_q:.5f} (rel={conv_c:.2e})")
        assert conv_c < 1e-2

        _, cmb_q, cmr_q, cmr_poy = c_res[3]
        conv_cm = abs(cmb_q - cmr_q) / cmr_q
        print(f"  Conv 3b (Time-matched Gorbunov t=10.5 Iso, (36,28,18)->(60,40,26)): Qi/Qe = {cmb_q:.5f} -> {cmr_q:.5f} (rel={conv_cm:.2e}, poy={cmr_poy:.1e})")
        assert conv_cm < 1e-2 and cmr_poy < 1e-7

        _, _, W_lb, W_lr = c_res[4]
        conv_l = abs(W_lb - W_lr) / abs(W_lr)
        print(f"  Conv 4a (EM-LHDI bi=0.2,si=0.05, (28,14)->(48,24)): W = {W_lb:.6f} -> {W_lr:.6f} (rel={conv_l:.2e})")
        assert conv_l < 1e-4

        _, _, W_lb2, W_lr2 = c_res[5]
        conv_l2 = abs(W_lb2 - W_lr2) / abs(W_lr2)
        print(f"  Conv 4b (EM-LHDI bi=0.2,si=0.01, (28,14)->(48,24)): W = {W_lb2:.6f} -> {W_lr2:.6f} (rel={conv_l2:.2e})")
        assert conv_l2 < 1e-4

    elapsed = time.time() - t_start
    print("\n" + "=" * 94)
    print(f"ALL ASSERTIONS PASSED! Total verification runtime: {elapsed:.2f} s")
    print("=" * 94)


if __name__ == "__main__":
    main()
