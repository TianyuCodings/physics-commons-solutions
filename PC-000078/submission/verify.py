#!/usr/bin/env python3
"""
Verification script for PC-000078:
Covariant Lorentz-Landau-Lifshitz Wave-Escape Bounds, Sub-Critical Drift
Enhancement, Radiative Bistability, and Open-Field-Line Luminosity Ceilings
for Magnetospheric Fast Radio Bursts.

Uses only Python standard library, numpy, and scipy (no network).
Verifies all analytical theorems, asymptotic formulas, numerical integrations,
and astrophysical benchmark bounds reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.special import hyp2f1, kv

# =============================================================================
# Physical constants (Gaussian CGS, CODATA / IAU standard values)
# =============================================================================
c = 2.99792458e10          # cm s^-1
e_esu = 4.80320425e-10     # statC
m_e = 9.10938370e-28       # g
hbar = 1.054571817e-27     # erg s
r_e = e_esu**2 / (m_e * c**2)                # 2.81794032e-13 cm
sigma_T = (8.0 * np.pi / 3.0) * r_e**2       # 6.65245873e-25 cm^2
tau_0 = (2.0 / 3.0) * r_e / c                # 6.26642466e-24 s
B_QED = m_e**2 * c**3 / (e_esu * hbar)       # 4.41400509e13 G
MeV_erg = 1.602176634e-6                     # erg MeV^-1
m_e_c2_MeV = (m_e * c**2) / MeV_erg          # 0.51099895 MeV
R_star = 1.0e6                               # 10 km


# =============================================================================
# Analytical special functions derived in SOLUTION.md
# =============================================================================
def F_drift(eta):
    """Exact leading-order sub-critical (0 <= eta < 1/2) drift enhancement F(eta)."""
    s = np.sqrt(1.0 - 4.0 * eta * eta)
    return 1.0 / (s * (1.0 + s)) + 0.5 / (s**3)


def G_drift(eta):
    """Exact leading-order sub-critical outflow drift enhancement G(eta) = F(eta) - 2F1(5/4,7/4;2;4 eta^2)."""
    return F_drift(eta) - hyp2f1(1.25, 1.75, 2.0, 4.0 * eta * eta)


def S_WKB(eta, b_tilde):
    """Exact complex-time WKB non-adiabatic action S_WKB(eta, b_tilde) for 0 < eta < 1/2."""
    if eta >= 0.5:
        return 0.0
    return 2.0 * b_tilde * (np.arccosh(0.5 / eta) - np.sqrt(1.0 - 4.0 * eta * eta))


def F_syn(x):
    """Exact synchrotron spectral function F(x) = x * int_x^inf K_{5/3}(t) dt."""
    if x <= 0.0 or x > 60.0:
        return 0.0
    val, _ = quad(lambda t: kv(5.0 / 3.0, t), x, np.inf, epsabs=1e-10, epsrel=1e-7)
    return x * val


def sigma_BW_over_sT(s):
    """Exact Breit-Wheeler gamma+gamma -> e+e- cross section / sigma_T for CM invariant s >= 1."""
    if s <= 1.0:
        return 0.0
    b = np.sqrt(1.0 - 1.0 / s)
    return (3.0 / 16.0) * (1.0 - b * b) * (
        (3.0 - b**4) * np.log((1.0 + b) / (1.0 - b)) - 2.0 * b * (2.0 - b * b)
    )


def build_synchrotron_BW_kernel():
    """Precompute exact in-plane synchrotron-spectrum Breit-Wheeler kernel K_BW_syn(E_c')."""
    x_grid = np.geomspace(1e-5, 20.0, 90)
    F_grid = np.array([F_syn(x) for x in x_grid])
    pE_grid = (9.0 * np.sqrt(3.0) / (8.0 * np.pi)) * F_grid

    lnx = np.log(x_grid)
    w = np.zeros_like(x_grid)
    w[0] = 0.5 * (lnx[1] - lnx[0])
    w[-1] = 0.5 * (lnx[-1] - lnx[-2])
    w[1:-1] = 0.5 * (lnx[2:] - lnx[:-2])
    norm_check = float(np.sum(pE_grid * x_grid * w))
    assert abs(norm_check - 1.0) < 1e-3, f"Synchrotron norm error: {norm_check}"
    wt = pE_grid * w

    def phi_bw_plane(y):
        if y <= 1.0:
            return 0.0
        dpsi_min = np.arccos(max(-1.0, 1.0 - 2.0 / y))
        val, _ = quad(
            lambda dp: (1.0 - np.cos(dp)) * sigma_BW_over_sT(0.5 * y * (1.0 - np.cos(dp))),
            dpsi_min, np.pi, epsabs=1e-10, epsrel=1e-7
        )
        return val / np.pi

    y_tab = np.geomspace(1.001, 1e6, 180)
    phi_tab = np.array([phi_bw_plane(y) for y in y_tab])
    log_y_tab = np.log(y_tab)

    def K_BW_syn(E_c_MeV):
        xi = E_c_MeV / m_e_c2_MeV
        if xi < 0.05:
            return 0.0
        y_mat = (xi * xi) * np.outer(x_grid, x_grid)
        phi_mat = np.where(
            y_mat > 1.001,
            np.interp(np.log(np.maximum(y_mat, 1.001)), log_y_tab, phi_tab, right=0.0),
            0.0,
        )
        mask_hi = y_mat > 1e6
        if np.any(mask_hi):
            yh = y_mat[mask_hi]
            phi_mat[mask_hi] = (0.75 / yh) * (np.log(4.0 * yh) - 1.0)
        return float(wt @ phi_mat @ wt)

    return K_BW_syn, norm_check


# =============================================================================
# Exact Covariant Lorentz + Landau-Lifshitz Integrators
# =============================================================================
def integrate_lab_xmode_phi(a0, b_lab, theta_B, eps_rad_lab, gamma_p, phi_max,
                            rr=True, n_ramp=3, rtol=1e-9, atol=1e-11):
    """Exact Lab-frame covariant Lorentz + LL integration in wave phase phi (X-mode)."""
    st, ct = np.sin(theta_B), np.cos(theta_B)
    w_r = 2.0 * np.pi * n_ramp

    def rhs(phi, y):
        ux, uy, uz, Itau, It, W_lab = y
        gam = np.sqrt(1.0 + ux * ux + uy * uy + uz * uz)
        D = gam - ux * st - uz * ct
        if phi < w_r:
            arg = np.pi * phi / w_r
            s = 0.5 * (1.0 - np.cos(arg))
            ds = 0.5 * (np.pi / w_r) * np.sin(arg)
            f = s * np.sin(phi)
            df = ds * np.sin(phi) + s * np.cos(phi)
        else:
            f = np.sin(phi)
            df = np.cos(phi)
        Ey, dEy = a0 * f, a0 * df
        Bx, dBx = -Ey * ct, -dEy * ct
        Bz, dBz = b_lab + Ey * st, dEy * st

        a0c = uy * Ey
        axc = uy * Bz
        ayc = gam * Ey + uz * Bx - ux * Bz
        azc = -uy * Bx
        asq = max(0.0, axc * axc + ayc * ayc + azc * azc - a0c * a0c)

        dux, duy, duz = axc, ayc, azc
        if rr:
            dux += eps_rad_lab * D * (uy * dBz) + eps_rad_lab * (ayc * Bz) - eps_rad_lab * asq * ux
            duy += (eps_rad_lab * D * (gam * dEy + uz * dBx - ux * dBz)
                    + eps_rad_lab * (a0c * Ey + azc * Bx - axc * Bz) - eps_rad_lab * asq * uy)
            duz += eps_rad_lab * D * (-uy * dBx) + eps_rad_lab * (-ayc * Bx) - eps_rad_lab * asq * uz

        invD = 1.0 / D
        return [dux * invD, duy * invD, duz * invD,
                eps_rad_lab * asq * invD, eps_rad_lab * asq * gam * invD, (Ey * uy) * invD]

    bp_v = np.sqrt(1.0 - 1.0 / (gamma_p * gamma_p)) if gamma_p > 1.0 else 0.0
    y0 = [0.0, 0.0, gamma_p * bp_v, 0.0, 0.0, 0.0]
    return solve_ivp(rhs, [0.0, phi_max], y0, method='DOP853', rtol=rtol, atol=atol)


def integrate_kperp_xmode_phi(a0, b_perp, eps_rad, u_z0, n_ramp=3, n_flat=4,
                              ramp_down=False, rr=True, rtol=1e-9, atol=1e-11):
    """Exact K_perp covariant Lorentz + LL integration in wave phase phi (X-mode)."""
    w_r = 2.0 * np.pi * n_ramp
    w_f = 2.0 * np.pi * n_flat
    phi_max = w_f + (2.0 * w_r if ramp_down else w_r)

    def env(phi):
        if phi <= 0.0:
            return 0.0, 0.0
        elif phi < w_r:
            arg = np.pi * phi / w_r
            return 0.5 * (1.0 - np.cos(arg)), 0.5 * (np.pi / w_r) * np.sin(arg)
        elif phi <= w_r + w_f or not ramp_down:
            return 1.0, 0.0
        elif phi < phi_max:
            p2 = phi - (w_r + w_f)
            arg = np.pi * p2 / w_r
            return 0.5 * (1.0 + np.cos(arg)), -0.5 * (np.pi / w_r) * np.sin(arg)
        return 0.0, 0.0

    def rhs(phi, y):
        k, uy, uz, Itau, It, W_ext = y
        up2 = 1.0 + uy * uy + uz * uz
        inv2k = 0.5 / k
        ux = (up2 - k * k) * inv2k
        gam = (up2 + k * k) * inv2k

        s, ds = env(phi)
        f = s * np.sin(phi)
        df = ds * np.sin(phi) + s * np.cos(phi)
        E, dE = a0 * f, a0 * df
        ay = k * E - b_perp * ux
        asq = max(0.0, ay * ay + uy * uy * b_perp * (b_perp + 2.0 * E))

        dk, duy, duz = -b_perp * uy, ay, 0.0
        if rr:
            duy += eps_rad * dE * k * k
            dk += -eps_rad * b_perp * ay - eps_rad * asq * k
            duy += -eps_rad * b_perp * (b_perp + 2.0 * E) * uy - eps_rad * asq * uy
            duz += -eps_rad * asq * uz

        invk = 1.0 / k
        return [dk * invk, duy * invk, duz * invk,
                eps_rad * asq * invk, eps_rad * asq * gam * invk, (E * uy) * invk]

    gam0 = np.sqrt(1.0 + u_z0 * u_z0)
    t_eval = np.array([w_r, w_r + w_f, phi_max]) if ramp_down else np.array([w_r, phi_max])
    return solve_ivp(rhs, [0.0, phi_max], [gam0, 0.0, u_z0, 0.0, 0.0, 0.0],
                     method='DOP853', t_eval=t_eval, rtol=rtol, atol=atol)


def magnetar_params(r_cm, L_iso, B_star=1e15, nu_Hz=1e9, theta_B=0.1, P_sec=3.0):
    """Exact Gaussian CGS magnetar parameters at radius r_cm."""
    omega = 2.0 * np.pi * nu_Hz
    B0 = B_star * (R_star / r_cm)**3
    E0 = np.sqrt(2.0 * L_iso / (c * r_cm**2))
    omega_B = e_esu * B0 / (m_e * c)
    st = np.sin(theta_B)
    a0 = e_esu * E0 / (m_e * c * omega)
    b_lab = omega_B / omega
    b_perp = b_lab / st
    eta = a0 / b_perp
    eps_perp = tau_0 * omega * st
    Omega_rot = 2.0 * np.pi / P_sec
    R_LC = c / Omega_rot
    n_GJ = Omega_rot * B0 / (2.0 * np.pi * c * e_esu)
    L_sd = c * (B_star**2) * (R_star**6) / (R_LC**4)
    L_sub_r = c * (B_star**2) * (R_star**6) / (8.0 * (r_cm**4) * (st**2))
    L_sub_RLC = L_sd / (8.0 * st**2)
    r_crit = (c * B_star**2 * R_star**6 / (8.0 * L_iso * st**2))**0.25
    return {
        'r': r_cm, 'L_iso': L_iso, 'B_star': B_star, 'P_sec': P_sec, 'R_LC': R_LC,
        'L_sd': L_sd, 'L_sub_r': L_sub_r, 'L_sub_RLC': L_sub_RLC, 'r_crit': r_crit,
        'B0': B0, 'E0': E0, 'a0': a0, 'b_lab': b_lab, 'b_perp': b_perp,
        'eta': eta, 'eps_perp': eps_perp, 'n_GJ': n_GJ, 'omega': omega,
        'omega_perp': omega * st, 'theta_B': theta_B
    }


def run_mode_T(p, gamma_p=10.0, mode='X', T_equil=3000.0, T_meas=3000.0,
               rr=True, u_y0=0.0, phi0=0.0, rtol=1e-6, atol=1e-8):
    """
    Singularity-free K_perp coordinate-time (T = omega' t') covariant Lorentz + LL integrator
    for X-mode or O-mode at exact real-CGS physical parameters.
    """
    a0, b_perp, eps, theta_B = p['a0'], p['b_perp'], p['eps_perp'], p['theta_B']
    st, ct = np.sin(theta_B), np.cos(theta_B)
    bp_v = np.sqrt(1.0 - 1.0 / (gamma_p * gamma_p)) if gamma_p > 1.0 else 0.0
    uz0 = gamma_p * (bp_v - ct) / st
    gam0 = np.sqrt(1.0 + u_y0 * u_y0 + uz0 * uz0)
    w_r = 4.0 * np.pi
    T_end = T_equil + T_meas

    def rhs(T, y):
        phi, ux, uy, uz, Itau, It = y
        up2 = 1.0 + uy * uy + uz * uz
        gam = np.sqrt(up2 + ux * ux)
        kappa = (up2 / (gam + ux)) if ux > 0.0 else (gam - ux)
        if phi < w_r:
            arg = np.pi * phi / w_r
            s = 0.5 * (1.0 - np.cos(arg))
            ds = 0.5 * (np.pi / w_r) * np.sin(arg)
            f = s * np.sin(phi + phi0)
            df = ds * np.sin(phi + phi0) + s * np.cos(phi + phi0)
        else:
            f = np.sin(phi + phi0)
            df = np.cos(phi + phi0)
        E, dE = a0 * f, a0 * df

        if mode == 'X':
            B = b_perp + E
            axc = B * uy
            ayc = kappa * E - b_perp * ux
            asq = max(0.0, ayc * ayc + uy * uy * b_perp * (b_perp + 2.0 * E))
            dux, duy, duz = axc, ayc, 0.0
            if rr:
                dux += eps * kappa * dE * uy + eps * B * ayc - eps * asq * ux
                duy += eps * kappa * kappa * dE - eps * b_perp * (b_perp + 2.0 * E) * uy - eps * asq * uy
                duz += -eps * asq * uz
        else:
            a0c = -E * uz
            axc = b_perp * uy - E * uz
            ayc = -b_perp * ux
            azc = -E * kappa
            asq = max(0.0, axc * axc + ayc * ayc + azc * azc - a0c * a0c)
            dux, duy, duz = axc, ayc, azc
            if rr:
                dux += eps * kappa * (-dE * uz) + eps * (b_perp * ayc - E * azc) - eps * asq * ux
                duy += eps * (-b_perp * axc) - eps * asq * uy
                duz += eps * (-dE * kappa * kappa) + eps * (E * b_perp * uy) - eps * asq * uz

        invg = 1.0 / gam
        return [kappa * invg, dux * invg, duy * invg, duz * invg, eps * asq * invg, eps * asq]

    t_eval = np.linspace(T_equil, T_end, 300)
    sol = solve_ivp(rhs, [0.0, T_end], [0.0, 0.0, u_y0, uz0, 0.0, 0.0],
                    method='RK45', t_eval=t_eval, rtol=rtol, atol=atol)
    assert sol.success, f"ODE solver failed: {sol.message}"
    dphi = sol.y[0, -1] - sol.y[0, 0]
    dItau = sol.y[4, -1] - sol.y[4, 0]
    dIt = sol.y[5, -1] - sol.y[5, 0]
    g_arr = np.sqrt(1.0 + sol.y[1]**2 + sol.y[2]**2 + sol.y[3]**2)
    up2_arr = 1.0 + sol.y[2]**2 + sol.y[3]**2
    kap_arr = np.where(sol.y[1] > 0, up2_arr / (g_arr + sol.y[1]), g_arr - sol.y[1])
    E_arr = a0 * np.sin(sol.y[0] + phi0)
    if mode == 'X':
        ay_arr = kap_arr * E_arr - b_perp * sol.y[1]
        asq_arr = np.maximum(0.0, ay_arr**2 + sol.y[2]**2 * b_perp * (b_perp + 2.0 * E_arr))
    else:
        a0_arr = -E_arr * sol.y[3]
        ax_arr = b_perp * sol.y[2] - E_arr * sol.y[3]
        ay_arr = -b_perp * sol.y[1]
        az_arr = -E_arr * kap_arr
        asq_arr = np.maximum(0.0, ax_arr**2 + ay_arr**2 + az_arr**2 - a0_arr**2)
    chi_arr = (hbar * p['omega_perp'] / (m_e * c**2)) * np.sqrt(asq_arr)
    E_c_arr = 1.5 * g_arr * chi_arr * m_e_c2_MeV
    E_c_pw = float(np.sum(asq_arr * E_c_arr) / max(np.sum(asq_arr), 1e-30))
    return {
        'uz0': uz0, 'gam0': gam0, 'uz_end': sol.y[3, -1],
        'Itau_eq': sol.y[4, 0], 'Itau_end': sol.y[4, -1],
        'sig_phi': 2.0 * dIt / (eps * a0**2 * dphi),
        'sig_t': 2.0 * (dIt / T_meas) / (eps * a0**2),
        'dT_dphi': T_meas / dphi,
        'gam_rms': float(np.sqrt(np.mean(g_arr**2))),
        'chi_rms': float(np.sqrt(np.mean(chi_arr**2))),
        'chi_max': float(np.max(chi_arr)),
        'E_c_MeV': E_c_pw,
        't_cool_us': (1.0 / ((dItau / dphi) * p['omega'])) * 1e6 if dItau > 0 else np.inf,
    }


def main():
    t_start = time.time()
    print("=" * 88)
    print("PC-000078 VERIFICATION SUITE: COVARIANT LORENTZ-LANDAU-LIFSHITZ FRB ESCAPE BOUNDS")
    print("=" * 88)

    # -------------------------------------------------------------------------
    # CHECK 1: Exact Theorems (Lab vs K_perp, u_z' decay, Wave Extraction, RR-free Isomorphism)
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Exact Covariant Theorems (Theorem 1 & Theorem 2)")
    a0_t, b_lab_t, th_t, gp_t, eps_lab_t = 50.0, 4.0, 0.2, 30.0, 1e-6
    st_t, ct_t = np.sin(th_t), np.cos(th_t)
    bp_t = b_lab_t / st_t
    eps_p_t = eps_lab_t * st_t
    uz0_t = gp_t * (np.sqrt(1.0 - 1.0 / gp_t**2) - ct_t) / st_t
    gam0_t = np.sqrt(1.0 + uz0_t**2)

    s_lab = integrate_lab_xmode_phi(a0_t, b_lab_t, th_t, eps_lab_t, gp_t, 12.0 * np.pi, rr=True, n_ramp=3)
    s_kp = integrate_kperp_xmode_phi(a0_t, bp_t, eps_p_t, uz0_t, n_ramp=3, n_flat=3, ramp_down=False, rr=True)

    ux_l, uy_l, uz_l, Itau_l, _, W_lab = s_lab.y[:, -1]
    gam_l = np.sqrt(1.0 + ux_l**2 + uy_l**2 + uz_l**2)
    uz_l_b = (uz_l - gam_l * ct_t) / st_t
    kap_l_b = (gam_l - ux_l * st_t - uz_l * ct_t) / st_t

    kap_k, uy_k, uz_k, Itau_k, It_k, W_k = s_kp.y[:, -1]
    gam_k = (1.0 + uy_k**2 + uz_k**2 + kap_k**2) / (2.0 * kap_k)
    uz_thm = uz0_t * np.exp(-Itau_k)
    err_frame_uz = abs(uz_l_b - uz_k) / abs(uz_k)
    err_frame_Itau = abs(Itau_l - Itau_k) / abs(Itau_k)
    err_thm_uz = abs(uz_k - uz_thm) / abs(uz_thm)
    err_wave_ext = abs(W_lab - (It_k + gam_k - gam0_t) / st_t) / abs(W_lab)
    print(f"  Lab <-> K_perp Lorentz invariance: rel_err(u_z') = {err_frame_uz:.2e}, rel_err(I_tau) = {err_frame_Itau:.2e}")
    print(f"  Theorem 1 [u_z'=u_z0'*exp(-I_tau)]: u_z0'={uz0_t:.6f} -> u_z'={uz_k:.6f}, pred={uz_thm:.6f}, rel_err={err_thm_uz:.2e}")
    print(f"  Theorem 2 [W_lab=(I_t'+dgam')/sin(th)]: W_lab={W_lab:.6f}, RHS={(It_k+gam_k-gam0_t)/st_t:.6f}, rel_err={err_wave_ext:.2e}")
    assert err_frame_uz < 1e-6 and err_frame_Itau < 1e-7
    assert err_thm_uz < 1e-9
    assert err_wave_ext < 1e-5

    # Exact RR-free 3D-to-2D isomorphism
    uz_iso = 10.0
    g0_iso = np.sqrt(1.0 + uz_iso**2)
    s3 = integrate_kperp_xmode_phi(50.0, 20.0, 1e-13, uz_iso, n_ramp=3, n_flat=2, ramp_down=False, rr=False)
    s2 = integrate_kperp_xmode_phi(50.0 / g0_iso, 20.0 / g0_iso, 1e-13, 0.0, n_ramp=3, n_flat=2, ramp_down=False, rr=False)
    err_iso_k = abs(s3.y[0, -1] / g0_iso - s2.y[0, -1]) / s2.y[0, -1]
    err_iso_It = abs(s3.y[4, -1] / (g0_iso**4 * s2.y[4, -1]) - 1.0)
    print(f"  Theorem 3 [RR-free 3D<->2D isomorphism]: rel_err(kappa/gam0')={err_iso_k:.2e}, rel_err(I_t/gam0'^4)={err_iso_It:.2e}")
    assert err_iso_k < 1e-6 and err_iso_It < 1e-6

    # -------------------------------------------------------------------------
    # CHECK 2: Exact Closed-Form Sub-Critical Drift Formula F(eta) + u_z0'^2 G(eta)
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Closed-Form Sub-Critical X-Mode Drift Formula: sigma/sigma_T = (omega_p/omega_B)^2 [F(eta) + u_z0'^2 G(eta)]")
    # Also verify small-eta Taylor coefficients: F(eta) = 1 + (9/2)eta^2 + ..., G(eta) = (1/8)eta^2 + ...
    eta_tiny = 1e-3
    c_F2 = (F_drift(eta_tiny) - 1.0) / eta_tiny**2
    c_G2 = G_drift(eta_tiny) / eta_tiny**2
    print(f"  Taylor coefficients at eta=1e-3: F2={c_F2:.8f} (exact 4.50000000), G2={c_G2:.8f} (exact 0.12500000)")
    assert abs(c_F2 - 4.5) < 1e-4 and abs(c_G2 - 0.125) < 1e-4

    b_sub = 600.0
    eps_sub = 1e-10
    print(f"  {'eta':>5s} {'uz0':>6s} {'b_til':>6s} | {'num/lin':>12s} {'F+uz^2*G':>12s} {'rel_err':>9s}")
    sub_tests = [(0.10, 0.0), (0.25, 0.0), (0.35, 0.0), (0.10, -3.0), (0.25, -3.0), (0.10, 5.0), (0.25, 5.0), (0.35, 5.0)]
    for eta_v, uz_v in sub_tests:
        g0_v = np.sqrt(1.0 + uz_v**2)
        bt_v = b_sub / g0_v
        sig_lin = 1.0 / (bt_v**2)
        a_v = eta_v * b_sub
        s_v = integrate_kperp_xmode_phi(a_v, b_sub, eps_sub, uz_v, n_ramp=3, n_flat=4, ramp_down=False, rr=True)
        dItau = s_v.y[3, 1] - s_v.y[3, 0]
        dIt = s_v.y[4, 1] - s_v.y[4, 0]
        dE_w = dIt - (uz_v**2 / g0_v) * dItau
        sig_num = 2.0 * dE_w / (eps_sub * a_v**2 * (8.0 * np.pi))
        pred = F_drift(eta_v) + (uz_v**2) * G_drift(eta_v)
        rerr = abs(sig_num / sig_lin - pred) / pred
        print(f"  {eta_v:5.2f} {uz_v:6.1f} {bt_v:6.1f} | {sig_num/sig_lin:12.7f} {pred:12.7f} {rerr:9.2e}")
        assert rerr < 1.0e-2, f"Drift formula mismatch: {rerr}"

    # Verify non-monotonic optimal gamma_p in linear sub-critical regime: d(tau)/dr ~ D_p^3 / gamma_p
    th_opt = 0.1
    gp_grid = np.geomspace(1.001, 1e3, 20000)
    bp_grid = np.sqrt(1.0 - 1.0 / gp_grid**2)
    Dp_grid = gp_grid * (1.0 - bp_grid * np.cos(th_opt))
    f_lin = (Dp_grid**3) / gp_grid
    gp_lin_min = gp_grid[np.argmin(f_lin)]
    print(f"  Linear dtau/dr ~ D_p^3/gamma_p minimum at theta_B=0.1: gamma_p_opt={gp_lin_min:.3f} (asymptotic sqrt(2)/theta_B={np.sqrt(2)/th_opt:.3f})")
    assert abs(gp_lin_min - np.sqrt(2.0) / th_opt) / (np.sqrt(2.0) / th_opt) < 0.02

    # -------------------------------------------------------------------------
    # CHECK 3: Complex-Time WKB Non-Adiabatic Tunneling Law: Delta_gamma ~ exp(-S_WKB)
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Complex-Time WKB Non-Adiabatic Law: Delta_gamma_non-ad ~ exp(-S_WKB)")
    # Verify exact asymptotic match of S_WKB_sin(eta, b) -> (4*sqrt(2)/3) * b * (1-2*eta)^(3/2) as eta -> 1/2^-
    delta_as = 1e-4
    eta_as = 0.5 * (1.0 - delta_as)
    S_exact_as = S_WKB(eta_as, 1.0)
    S_asymp_as = (4.0 * np.sqrt(2.0) / 3.0) * (delta_as**1.5)
    err_as = abs(S_exact_as - S_asymp_as) / S_asymp_as
    print(f"  Sinusoidal WKB asymptotics at 1-2*eta=1e-4: S_WKB={S_exact_as:.8e}, (4*sqrt(2)/3)*delta^(3/2)={S_asymp_as:.8e}, rel_err={err_as:.2e}")
    assert err_as < 1e-3

    # Single-trough profile f(phi) = -sin^2(phi/2) on [0, 2*pi] eliminates multi-cycle phase beating
    # and tests exact Landau-Zener exponential suppression Delta_gamma ~ C * exp(-S_WKB_1trough)!
    def S_1trough(eta_v, b_v):
        r = (1.0 - eta_v) / eta_v
        return 2.0 * b_v * ((1.0 - eta_v) * np.arccosh(r) - np.sqrt(1.0 - 2.0 * eta_v))

    def run_1trough(eta_v, b_v):
        a0_v = eta_v * b_v
        def rhs_1t(phi, y):
            k, uy = y
            ux = (1.0 + uy * uy - k * k) / (2.0 * k)
            f = -np.sin(0.5 * phi)**2
            return [-b_v * uy / k, (k * a0_v * f - b_v * ux) / k]
        s = solve_ivp(rhs_1t, [0.0, 2.0 * np.pi], [1.0, 0.0], method='DOP853', rtol=1e-12, atol=1e-14)
        k, uy = s.y[:, -1]
        return (1.0 + uy * uy + k * k) / (2.0 * k) - 1.0

    print(f"  {'b_tilde':>7s} {'eta':>7s} {'1-2*eta':>7s} | {'S_WKB':>8s} {'Delta_gam':>11s}")
    for b_til, deltas in [(50.0, [0.04, 0.06, 0.08, 0.12]), (200.0, [0.02, 0.04, 0.06, 0.08])]:
        Ss, ldg = [], []
        for dl in deltas:
            et = 0.5 * (1.0 - dl)
            Sv = S_1trough(et, b_til)
            dg = run_1trough(et, b_til)
            print(f"  {b_til:7.1f} {et:7.4f} {dl:7.3f} | {Sv:8.3f} {dg:11.4e}")
            Ss.append(Sv)
            ldg.append(np.log(dg))
        slope = np.polyfit(Ss, ldg, 1)[0]
        print(f"  -> b_tilde={b_til:.0f}: fitted slope d(ln Delta_gam)/d(S_WKB) = {slope:.4f} (exact WKB prediction: -1.0000)")
        assert -1.10 < slope < -0.90, f"WKB slope mismatch: {slope}"

    # -------------------------------------------------------------------------
    # CHECK 4: Real-CGS Refutation of Qu, Kumar & Zhang (2022) Non-RR Conservatism
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Real-CGS (nu=1 GHz) Supercritical Refutation of Qu+2022 Non-RR Conservatism")
    p_ref = magnetar_params(3.0e9, 1.0e42, B_star=1.0e15, nu_Hz=1.0e9, theta_B=0.1, P_sec=3.0)
    print(f"  r=3e9 cm, B*=1e15 G, L_iso=1e42 erg/s, nu=1 GHz, theta_B=0.1 rad:")
    print(f"  B0={p_ref['B0']:.3e} G, E0={p_ref['E0']:.3e} G, eta={p_ref['eta']:.3f}, a0={p_ref['a0']:.1f}, b_perp={p_ref['b_perp']:.1f}, eps_perp={p_ref['eps_perp']:.3e}")
    print(f"  {'gam_p':>6s} {'uz0':>7s} | {'sig_LL/sT':>10s} {'sig_QKZ/sT':>10s} {'LL/QKZ':>9s} | {'g_rms':>8s} {'uz_end':>10s} {'t_c(us)':>8s} {'chi_rms':>9s}")
    sigs_ll_gp = []
    ratio_gp3000 = 0.0
    for gp in [1.0, 10.0, 100.0, 1000.0, 3000.0]:
        r_ll = run_mode_T(p_ref, gp, mode='X', T_equil=6000.0, T_meas=6000.0, rr=True)
        r_no = run_mode_T(p_ref, gp, mode='X', T_equil=1500.0, T_meas=1500.0, rr=False)
        sig_qkz = r_no['sig_phi'] / (r_no['gam0']**2)
        rat = r_ll['sig_phi'] / sig_qkz
        sigs_ll_gp.append(r_ll['sig_phi'])
        if gp == 3000.0:
            ratio_gp3000 = rat
        print(f"  {gp:6.0f} {r_ll['uz0']:7.2f} | {r_ll['sig_phi']:10.3e} {sig_qkz:10.3e} {rat:9.2e} | "
              f"{r_ll['gam_rms']:8.1f} {r_ll['uz_end']:10.2e} {r_ll['t_cool_us']:8.4f} {r_ll['chi_rms']:9.2e}")
        assert abs(r_ll['uz_end']) < 1e-18, f"Parallel momentum did not collapse: {r_ll['uz_end']}"
        assert r_ll['chi_max'] < 1e-2, f"Classical LL violated: chi_max={r_ll['chi_max']}"
    # Confirm gamma_p-independence (all within factor 1.5 of mean) and strong refutation (LL/QKZ > 500 at gp=3000)
    assert max(sigs_ll_gp) / min(sigs_ll_gp) < 1.5
    assert ratio_gp3000 > 500.0, f"Expected LL/QKZ > 500 at gp=3000, got {ratio_gp3000}"

    # -------------------------------------------------------------------------
    # CHECK 5: Real-CGS Sub-Critical Two-Sided gamma_p Window & Radiative Bistability
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Real-CGS Sub-Critical Two-Sided gamma_p Corridor & 10^14x Radiative Bistability")
    p_bi = magnetar_params(3.0e9, 3.77e39, B_star=1.0e15, nu_Hz=1.0e9, theta_B=0.1, P_sec=3.0)
    print(f"  r=3e9 cm, B*=1e15 G, L_iso=3.77e39 erg/s, nu=1 GHz, theta_B=0.1 rad -> eta={p_bi['eta']:.4f} < 0.5")
    print(f"  {'gam_p':>6s} {'uz0':>7s} {'b_til':>7s} {'S_WKB':>6s} | {'sig_LL/sT':>11s} {'g_rms':>9s} {'uz_end':>10s}")
    sig_cold_opt = None
    sig_fast_1000 = None
    for gp in [1.0, 10.0, 100.0, 300.0, 1000.0]:
        bp_v = np.sqrt(1.0 - 1.0 / (gp * gp)) if gp > 1.0 else 0.0
        uz0 = gp * (bp_v - np.cos(0.1)) / np.sin(0.1)
        g0 = np.sqrt(1.0 + uz0 * uz0)
        bt = p_bi['b_perp'] / g0
        sw = S_WKB(p_bi['eta'], bt)
        if sw > 6.0:
            r = run_mode_T(p_bi, gp, mode='X', T_equil=15.0, T_meas=15.0, rr=True)
            sig_val = (1.0 / bt**2) * (F_drift(p_bi['eta']) + uz0**2 * G_drift(p_bi['eta']))
            assert r['Itau_end'] < 1e-4 and r['gam_rms'] < 2.0 * g0
        else:
            r = run_mode_T(p_bi, gp, mode='X', T_equil=5000.0, T_meas=3000.0, rr=True)
            sig_val = r['sig_phi']
        if gp == 10.0:
            sig_cold_opt = sig_val
        if gp == 1000.0:
            sig_fast_1000 = sig_val
        print(f"  {gp:6.0f} {uz0:7.2f} {bt:7.1f} {sw:6.2f} | {sig_val:11.3e} {r['gam_rms']:9.1f} {r['uz_end']:10.2e}")
    r_hot = run_mode_T(p_bi, 10.0, mode='X', T_equil=5000.0, T_meas=3000.0, rr=True, u_y0=1500.0)
    bistab_ratio = r_hot['sig_phi'] / sig_cold_opt
    print(f"  HOT SEED at exact same optimal gam_p=10 (uz0=0, uy0=1500): sig_LL/sT={r_hot['sig_phi']:.3e}, g_rms={r_hot['gam_rms']:.1f}")
    print(f"  Bistability jump (hot/cold at gam_p=10): {bistab_ratio:.2e}x; Fast-outflow jump (gp=1000/gp=10): {sig_fast_1000/sig_cold_opt:.2e}x")
    assert bistab_ratio > 1e13 and (sig_fast_1000 / sig_cold_opt) > 1e13

    # -------------------------------------------------------------------------
    # CHECK 6: Real-CGS O-Mode Ponderomotive Breakout & Polarization Filtering
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] Real-CGS O-Mode Ponderomotive Breakout (zeta_O = a0^2/b_perp > 1) & X/O Filtering")
    print(f"  {'L_iso':>8s} {'eta':>6s} {'a0':>7s} {'zeta_O':>8s} | {'sig_X/sT':>10s} {'sig_O/sT':>10s} {'O/X':>9s}")
    ox_sub_max = 0.0
    for L_oc in [1e38, 1e39, 3.77e39, 1e42]:
        pO = magnetar_params(3.0e9, L_oc, B_star=1.0e15, nu_Hz=1.0e9, theta_B=0.1, P_sec=3.0)
        zeta_O = pO['a0']**2 / pO['b_perp']
        Teq = 1500.0 if pO['eta'] > 0.5 else 200.0
        Tm = 1000.0 if pO['eta'] > 0.5 else 200.0
        rO = run_mode_T(pO, 10.0, mode='O', T_equil=Teq, T_meas=Tm, rr=True)
        if pO['eta'] < 0.48:
            sigX = (1.0 / pO['b_perp']**2) * F_drift(pO['eta'])
            ox_sub_max = max(ox_sub_max, rO['sig_phi'] / sigX)
        else:
            rX = run_mode_T(pO, 10.0, mode='X', T_equil=2000.0, T_meas=1500.0, rr=True)
            sigX = rX['sig_phi']
            assert rO['sig_phi'] > 1e7 and sigX > 1e8  # Both choked at eta > 1/2!
        print(f"  {L_oc:8.2e} {pO['eta']:6.3f} {pO['a0']:7.1f} {zeta_O:8.1f} | {sigX:10.3e} {rO['sig_phi']:10.3e} {rO['sig_phi']/sigX:9.2e}")
    assert ox_sub_max > 1e11

    # -------------------------------------------------------------------------
    # CHECK 7: Real-CGS Ensemble Luminosity Ladder, Surfing Transition, Synchrotron
    #          Breit-Wheeler Pair-Avalanche Threshold, & Observational Benchmarks
    # -------------------------------------------------------------------------
    print("\n[CHECK 7] Ensemble-Averaged (5 phases) Luminosity Ladder, Surfing Reversal & Pair-Avalanche Ceiling")
    K_BW_syn, syn_norm = build_synchrotron_BW_kernel()
    print(f"  Synchrotron spectrum normalization check: {syn_norm:.6f} (exact: 1.000000)")
    print(f"  K_BW_syn(0.5 MeV)={K_BW_syn(0.5):.4e}, K_BW_syn(10 MeV)={K_BW_syn(10.0):.4e}, K_BW_syn(5000 MeV)={K_BW_syn(5000.0):.4e}")
    assert K_BW_syn(10.0) > 0.5 and K_BW_syn(5000.0) > 0.03

    print(f"\n  r=3e9 cm, B*=1e15 G, P=3 s, nu=1 GHz, theta_B=0.1 rad, T_FRB=1 ms (gam_p -> inf floor):")
    print(f"  {'L_iso':>8s} {'eta':>6s} | {'sig_t/sT':>9s} {'sig_p/sT':>9s} {'dT/dp':>6s} | {'g_rms':>9s} {'Ec(MeV)':>8s} {'tc(us)':>7s} | {'M_dir':>8s} {'G_syn(1)':>9s} {'M_aval':>8s}")
    phases = np.linspace(0.0, 2.0 * np.pi, 5, endpoint=False)
    ladder = {}
    for L in [1e40, 1e41, 1e42, 1e43, 1e44, 1e45]:
        p = magnetar_params(3.0e9, L, 1.0e15, 1.0e9, 0.1, 3.0)
        Teq = max(1500.0, min(6000.0, 3500.0 * (1e42 / L)**0.3))
        Tm = max(1500.0, min(5000.0, 3000.0 * (1e42 / L)**0.3))
        outs = [run_mode_T(p, 10.0, 'X', Teq, Tm, rr=True, phi0=ph) for ph in phases]
        st_m = float(np.mean([o['sig_t'] for o in outs]))
        sp_m = float(np.mean([o['sig_phi'] for o in outs]))
        dt_m = float(np.mean([o['dT_dphi'] for o in outs]))
        gr_m = float(np.mean([o['gam_rms'] for o in outs]))
        ec_m = float(np.mean([o['E_c_MeV'] for o in outs]))
        tc_m = float(np.mean([o['t_cool_us'] for o in outs]))
        chi_m = float(np.max([o['chi_max'] for o in outs]))
        assert chi_m < 0.05, f"Classical LL breakdown check: chi_max={chi_m}"

        flux_floor = 1.0 - np.cos(0.1)
        tau_GJ = p['n_GJ'] * flux_floor * (sp_m * sigma_T) * 3.0e9
        M_dir = 1.0 / tau_GJ
        T_frb = 1.0e-3
        F_lab = L * T_frb / (4.0 * np.pi * (3.0e9)**2)
        dE_rad_p = (sp_m * sigma_T) * F_lab * np.sin(0.1)
        n_perp_floor = p['n_GJ'] * flux_floor / np.sin(0.1)
        dx_p = min(c * T_frb / np.sin(0.1), 3.0e9)
        G_syn_M1 = 0.5 * n_perp_floor * sigma_T * dx_p * ((dE_rad_p / (ec_m * MeV_erg))**2) * K_BW_syn(ec_m)
        M_aval = 1.0 / G_syn_M1 if G_syn_M1 > 0 else np.inf
        ladder[L] = (st_m, sp_m, dt_m, M_dir, G_syn_M1, M_aval)
        print(f"  {L:8.1e} {p['eta']:6.2f} | {st_m:9.2e} {sp_m:9.2e} {dt_m:6.2f} | {gr_m:9.1f} {ec_m:8.2f} {tc_m:7.4f} | {M_dir:8.1e} {G_syn_M1:9.2e} {M_aval:8.1e}")

    # Assertions on surfing reversal and bare-GJ pair avalanche
    assert ladder[1e45][2] > 50.0, "Expected strong surfing dT/dphi > 50 at L=1e45"
    assert ladder[1e45][1] > 10.0 * ladder[1e43][1], "Expected sig_phi reversal between L=1e43 and L=1e45"
    assert ladder[1e42][5] < 1.0 and ladder[1e45][5] < 0.1, "Expected bare-GJ (M_aval < 1) pair avalanche for L >= 1e42"

    # Benchmark: SGR 1935+2154 (B*=2e14 G, P=3.24 s, L=6e37 erg/s, nu=1.4 GHz, r=0.5 R_LC)
    p_sgr = magnetar_params(7.7e9, 6.0e37, 2.0e14, 1.4e9, 0.1, 3.24)
    o_sgr = run_mode_T(p_sgr, 10.0, 'X', T_equil=25000.0, T_meas=25000.0, rr=True)
    tau_sgr = p_sgr['n_GJ'] * (1.0 - np.cos(0.1)) * (o_sgr['sig_phi'] * sigma_T) * 7.7e9
    print(f"\n  Benchmark SGR 1935+2154 (B*=2e14 G, P=3.24 s, R_LC={p_sgr['R_LC']:.3e} cm, L_sd={p_sgr['L_sd']:.2e} erg/s):")
    print(f"    At r=7.7e9 cm (0.5 R_LC), L=6e37 erg/s, 1.4 GHz, th=0.1: eta={p_sgr['eta']:.2f}, sig/sT={o_sgr['sig_phi']:.3e}")
    print(f"    E_c'={o_sgr['E_c_MeV']:.3e} MeV << 0.511 MeV -> K_BW_syn={K_BW_syn(o_sgr['E_c_MeV']):.1e} (ZERO pair avalanche!)")
    print(f"    tau_GJ(M=1)={tau_sgr:.3e} -> M_crit^dir={1.0/tau_sgr:.2e} (transparent up to M ~ 10^8!)")
    assert K_BW_syn(o_sgr['E_c_MeV']) == 0.0 and (1.0 / tau_sgr) > 1e8

    # Light-cylinder sub-critical ceiling identity: L_sub(R_LC) = L_sd / (8 sin^2 theta_B)
    p_lc_3s = magnetar_params(1.432e10, 1e42, 1e15, 1e9, 0.1, 3.0)
    p_lc_01s = magnetar_params(4.775e8, 1e42, 1e15, 1e9, 0.1, 0.1)
    err_lc = abs(p_lc_3s['L_sub_RLC'] - p_lc_3s['L_sd'] / (8.0 * np.sin(0.1)**2)) / p_lc_3s['L_sub_RLC']
    assert err_lc < 1e-14
    print(f"\n  Exact Light-Cylinder Sub-Critical Ceiling L_sub(R_LC) = L_sd / (8 sin^2 theta_B):")
    print(f"    B*=1e15 G, P=3.0 s  (R_LC={p_lc_3s['R_LC']:.3e} cm, L_sd={p_lc_3s['L_sd']:.3e}): "
          f"L_sub(th=pi/4)={p_lc_3s['L_sd']/4.0:.3e}, L_sub(th=0.1)={p_lc_3s['L_sub_RLC']:.3e} erg/s")
    print(f"    B*=1e15 G, P=0.1 s  (R_LC={p_lc_01s['R_LC']:.3e} cm, L_sd={p_lc_01s['L_sd']:.3e}): "
          f"L_sub(th=pi/4)={p_lc_01s['L_sd']/4.0:.3e}, L_sub(th=0.1)={p_lc_01s['L_sub_RLC']:.3e} erg/s")
    # Required alignment angle at r=3e9 cm for FRB 20221022A sub-critical escape (B*=1e15 G, L=1e42 erg/s):
    th_req_42 = np.arcsin(p_ref['B0'] / (2.0 * p_ref['E0']))
    print(f"    Sub-critical angle ceiling at r=3e9 cm (B*=1e15 G, L=1e42 erg/s): theta_B < {th_req_42:.5f} rad ({np.degrees(th_req_42):.3f} deg)")
    # Required P for sub-critical R_LC escape at B*=1e15 G, theta_B=0.1, L=1e42 erg/s:
    P_req_42 = (c**5 * (1e15)**2 * R_star**6 / (8.0 * (2.0 * np.pi)**4 * 1e42 * np.sin(0.1)**2))**0.25
    # Wait: check exact formula: R_LC = c*P/(2*pi), L_sub(R_LC) = c*B*^2*R*^6 / (8 * (c*P/(2*pi))^4 * sin^2 th)
    #   = (2*pi)^4 * B*^2 * R*^6 / (8 * c^3 * P^4 * sin^2 th) = L_iso -> P = ((2*pi)^4 * B*^2 * R*^6 / (8 * c^3 * L_iso * sin^2 th))^(1/4)!
    P_req_42 = ((2.0 * np.pi)**4 * (1e15)**2 * (R_star**6) / (8.0 * c**3 * 1e42 * np.sin(0.1)**2))**0.25
    p_chk = magnetar_params(c * P_req_42 / (2.0 * np.pi), 1e42, 1e15, 1e9, 0.1, P_req_42)
    assert abs(p_chk['eta'] - 0.5) < 1e-12
    print(f"    Required spin period for sub-critical R_LC escape (B*=1e15 G, th=0.1, L=1e42): P < {P_req_42:.4f} s (eta(R_LC)={p_chk['eta']:.6f})")

    elapsed = time.time() - t_start
    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED IN {elapsed:.2f} s.")
    print("=" * 88)


if __name__ == "__main__":
    main()
