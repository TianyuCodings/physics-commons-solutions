#!/usr/bin/env python3
"""
Verification script for PC-000078 (Revised):
Covariant Lorentz-Landau-Lifshitz Wave-Escape Bounds, Relativistic Dwell-Time
Cancellation, Sub-Critical Drift Enhancement, WKB Breakdown & Radiative
Bistability, High-L Surfing Reversal, and Open-Field-Line Luminosity Ceilings
for Magnetospheric Fast Radio Bursts.

Uses only Python standard library, numpy, and scipy (no network).
Reproduces every analytical theorem, convergence/non-stationarity check,
frame-consistent RR vs RR-free comparison, and astrophysical benchmark reported
in SOLUTION.md.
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
def integrate_lab_xmode_phi(a0, b_lab, theta_B, eps_rad_lab, gamma_p, n_ramp=3, n_flat=3,
                            ramp_down=False, rr=True, rtol=1e-10, atol=1e-12):
    """Exact Lab-frame covariant Lorentz + LL integration in wave phase phi (X-mode)."""
    st, ct = np.sin(theta_B), np.cos(theta_B)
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
        ux, uy, uz, Itau, It, W_lab = y
        gam = np.sqrt(1.0 + ux * ux + uy * uy + uz * uz)
        D = gam - ux * st - uz * ct
        s, ds = env(phi)
        f = s * np.sin(phi)
        df = ds * np.sin(phi) + s * np.cos(phi)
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
                              ramp_down=False, rr=True, rtol=1e-10, atol=1e-12):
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


def run_mode_multiwindow(p, gamma_p=10.0, mode='X', windows=((3000.0, 3000.0),),
                         rr=True, u_y0=0.0, phi0=0.0, method='DOP853', rtol=1e-7, atol=1e-9):
    """
    Singularity-free K_perp coordinate-time (T = omega' t') covariant Lorentz + LL integrator
    tracking ALL consistent frame observables simultaneously across one or more (T_equil, T_meas)
    windows in a single integration:
      - sig_eff_perp: dE_rad' / (S_perp T_perp)
      - sig_eff_p:    dE_rad^(p) / (S_p T_p)   [exact K_p wave-attenuation cross section]
      - sig_t_perp:   <P_rad>_{t'} / S_perp    [K_perp time-averaged Larmor cross section]
      - sig_t_p:      <P_rad>_{t_p} / S_p      [K_p time-averaged Larmor cross section, Qu+2022 Eq.16]
      - dT_dphi:      Delta(omega' t') / Delta(phi)
      - dTp_dphi:     Delta(omega_p t_p) / Delta(phi) = Delta t_p / T_p [exact K_p dwell factor]
    """
    a0, b_perp, eps, theta_B = p['a0'], p['b_perp'], p['eps_perp'], p['theta_B']
    st, ct = np.sin(theta_B), np.cos(theta_B)
    bp_v = np.sqrt(1.0 - 1.0 / (gamma_p * gamma_p)) if gamma_p > 1.0 else 0.0
    uz0 = gamma_p * (bp_v - ct) / st
    gam0 = np.sqrt(1.0 + u_y0 * u_y0 + uz0 * uz0)
    w_r = 4.0 * np.pi
    T_max = max(te + tm for te, tm in windows)

    def rhs(T, y):
        phi, ux, uy, uz, Itau, It, It_p, Tp_int = y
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
        # Exact Lorentz boost K_perp -> K_p along B_0: dt_p/dt' = (gam0*gam - uz0*uz)/gam
        dtp_dtperp = (gam0 * gam - uz0 * uz) * invg
        return [kappa * invg, dux * invg, duy * invg, duz * invg,
                eps * asq * invg, eps * asq, dtp_dtperp * eps * asq, gam0 * dtp_dtperp]

    t_pts = sorted(set(float(t) for te, tm in windows for t in np.linspace(te, te + tm, 80)))
    sol = solve_ivp(rhs, [0.0, T_max], [0.0, 0.0, u_y0, uz0, 0.0, 0.0, 0.0, 0.0],
                    method=method, t_eval=t_pts, rtol=rtol, atol=atol)
    assert sol.success, f"ODE solver failed: {sol.message}"
    t_arr = np.array(t_pts)
    results = []
    for te, tm in windows:
        idx = np.where((t_arr >= te - 1e-9) & (t_arr <= te + tm + 1e-9))[0]
        i0, i1 = idx[0], idx[-1]
        dphi = sol.y[0, i1] - sol.y[0, i0]
        dItau = sol.y[4, i1] - sol.y[4, i0]
        dIt = sol.y[5, i1] - sol.y[5, i0]
        dIt_p = sol.y[6, i1] - sol.y[6, i0]
        dTp = sol.y[7, i1] - sol.y[7, i0]
        ux_s, uy_s, uz_s = sol.y[1, idx], sol.y[2, idx], sol.y[3, idx]
        g_arr = np.sqrt(1.0 + ux_s**2 + uy_s**2 + uz_s**2)
        up2_arr = 1.0 + uy_s**2 + uz_s**2
        kap_arr = np.where(ux_s > 0.0, up2_arr / (g_arr + ux_s), g_arr - ux_s)
        E_arr = a0 * np.sin(sol.y[0, idx] + phi0)
        if mode == 'X':
            ay_arr = kap_arr * E_arr - b_perp * ux_s
            asq_arr = np.maximum(0.0, ay_arr**2 + uy_s**2 * b_perp * (b_perp + 2.0 * E_arr))
        else:
            a0_arr = -E_arr * uz_s
            ax_arr = b_perp * uy_s - E_arr * uz_s
            ay_arr = -b_perp * ux_s
            az_arr = -E_arr * kap_arr
            asq_arr = np.maximum(0.0, ax_arr**2 + ay_arr**2 + az_arr**2 - a0_arr**2)
        chi_arr = (hbar * p['omega_perp'] / (m_e * c**2)) * np.sqrt(asq_arr)
        E_c_arr = 1.5 * g_arr * chi_arr * m_e_c2_MeV
        E_c_pw = float(np.sum(asq_arr * E_c_arr) / max(np.sum(asq_arr), 1e-30))
        results.append({
            'win': (te, tm), 'uz0': uz0, 'gam0': gam0,
            'uz_end': float(sol.y[3, i1]), 'Itau_end': float(sol.y[4, i1]),
            'dphi': float(dphi),
            'sig_eff_perp': float(2.0 * dIt / (eps * a0**2 * dphi)),
            'sig_eff_p': float(2.0 * dIt_p / (gam0 * eps * a0**2 * dphi)),
            'sig_t_perp': float(2.0 * (dIt / tm) / (eps * a0**2)),
            'sig_t_p': float(2.0 * dIt_p / (gam0 * eps * a0**2 * dTp)),
            'dT_dphi': float(tm / dphi),
            'dTp_dphi': float(dTp / dphi),
            'gam_rms': float(np.sqrt(np.mean(g_arr**2))),
            'chi_rms': float(np.sqrt(np.mean(chi_arr**2))),
            'chi_max': float(np.max(chi_arr)),
            'E_c_MeV': E_c_pw,
            't_cool_us': float((1.0 / ((dItau / dphi) * p['omega'])) * 1e6) if dItau > 0 else np.inf,
        })
    return results


def main():
    t_start = time.time()
    print("=" * 94)
    print("PC-000078 VERIFICATION SUITE (REVISED): COVARIANT LORENTZ-LANDAU-LIFSHITZ FRB ESCAPE BOUNDS")
    print("=" * 94)

    # -------------------------------------------------------------------------
    # CHECK 1: Exact Covariant Theorems (Theorems 1, 2, 3)
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Exact Covariant Theorems (Theorems 1, 2, and 3)")
    a0_t, b_lab_t, th_t, gp_t, eps_lab_t = 50.0, 4.0, 0.2, 30.0, 1e-6
    st_t, ct_t = np.sin(th_t), np.cos(th_t)
    bp_t = b_lab_t / st_t
    eps_p_t = eps_lab_t * st_t
    uz0_t = gp_t * (np.sqrt(1.0 - 1.0 / gp_t**2) - ct_t) / st_t
    gam0_t = np.sqrt(1.0 + uz0_t**2)

    # Open-ended flat-top test (shows O(eps_rad) Schott boundary residual)
    s_lab = integrate_lab_xmode_phi(a0_t, b_lab_t, th_t, eps_lab_t, gp_t, n_ramp=3, n_flat=3, ramp_down=False, rr=True)
    s_kp = integrate_kperp_xmode_phi(a0_t, bp_t, eps_p_t, uz0_t, n_ramp=3, n_flat=3, ramp_down=False, rr=True)
    ux_l, uy_l, uz_l, Itau_l, _, W_lab = s_lab.y[:, -1]
    gam_l = np.sqrt(1.0 + ux_l**2 + uy_l**2 + uz_l**2)
    uz_l_b = (uz_l - gam_l * ct_t) / st_t
    kap_k, uy_k, uz_k, Itau_k, It_k, _ = s_kp.y[:, -1]
    gam_k = (1.0 + uy_k**2 + uz_k**2 + kap_k**2) / (2.0 * kap_k)
    uz_thm = uz0_t * np.exp(-Itau_k)
    err_frame_uz = abs(uz_l_b - uz_k) / abs(uz_k)
    err_frame_Itau = abs(Itau_l - Itau_k) / abs(Itau_k)
    err_thm_uz = abs(uz_k - uz_thm) / abs(uz_thm)
    err_wave_open = abs(W_lab - (It_k + gam_k - gam0_t) / st_t) / abs(W_lab)

    # Full vacuum-to-vacuum pulse test: W_lab == W_k/sin(th) identically, and the Schott residual
    # drops as O(eps_rad^2) (from ~2.4e-6 at eps_lab=1e-6 to ~7.4e-10 at eps_lab=1e-8)!
    s_lab_c = integrate_lab_xmode_phi(a0_t, b_lab_t, th_t, 1e-8, gp_t, n_ramp=3, n_flat=3, ramp_down=True, rr=True)
    s_kp_c = integrate_kperp_xmode_phi(a0_t, bp_t, 1e-8 * st_t, uz0_t, n_ramp=3, n_flat=3, ramp_down=True, rr=True)
    W_lab_c = s_lab_c.y[5, -1]
    kap_kc, uy_kc, uz_kc, _, It_kc, W_kc = s_kp_c.y[:, -1]
    gam_kc = (1.0 + uy_kc**2 + uz_kc**2 + kap_kc**2) / (2.0 * kap_kc)
    err_wave_exact = abs(W_lab_c - W_kc / st_t) / abs(W_lab_c)
    err_wave_closed = abs(W_lab_c - (It_kc + gam_kc - gam0_t) / st_t) / abs(W_lab_c)

    print(f"  Lab <-> K_perp Lorentz invariance: rel_err(u_z') = {err_frame_uz:.2e}, rel_err(I_tau) = {err_frame_Itau:.2e}")
    print(f"  Theorem 1 [u_z'=u_z0'*exp(-I_tau)]: u_z0'={uz0_t:.6f} -> u_z'={uz_k:.6f}, pred={uz_thm:.6f}, rel_err={err_thm_uz:.2e}")
    print(f"  Theorem 2 [W_lab=W_k/sin(th)=(I_t'+dgam')/sin(th)]: exact W_lab vs W_k/sin(th)={err_wave_exact:.2e}, "
          f"open(eps=1e-6)={err_wave_open:.2e}, closed(eps=1e-8)={err_wave_closed:.2e}")
    assert err_frame_uz < 1e-7 and err_frame_Itau < 1e-8
    assert err_thm_uz < 1e-10
    assert err_wave_exact < 1e-8 and err_wave_open < 1e-5 and err_wave_closed < 1e-8

    # Theorem 3: Exact RR-free 3D-to-2D isomorphism
    uz_iso = 10.0
    g0_iso = np.sqrt(1.0 + uz_iso**2)
    s3 = integrate_kperp_xmode_phi(50.0, 20.0, 1e-13, uz_iso, n_ramp=3, n_flat=2, ramp_down=False, rr=False)
    s2 = integrate_kperp_xmode_phi(50.0 / g0_iso, 20.0 / g0_iso, 1e-13, 0.0, n_ramp=3, n_flat=2, ramp_down=False, rr=False)
    err_iso_k = abs(s3.y[0, -1] / g0_iso - s2.y[0, -1]) / s2.y[0, -1]
    err_iso_It = abs(s3.y[4, -1] / (g0_iso**4 * s2.y[4, -1]) - 1.0)
    print(f"  Theorem 3 [RR-free 3D<->2D isomorphism]: rel_err(kappa/gam0')={err_iso_k:.2e}, rel_err(I_t/gam0'^4)={err_iso_It:.2e}")
    assert err_iso_k < 1e-7 and err_iso_It < 1e-7

    # -------------------------------------------------------------------------
    # CHECK 2: Closed-Form Sub-Critical Drift Formula (Direct Wave-Work Verification!)
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Closed-Form Sub-Critical X-Mode Drift Formula: sigma_drift/sT = (omega_p/omega_B)^2 [F(eta) + u_z0'^2 G(eta)]")
    eta_tiny = 1e-3
    c_F2 = (F_drift(eta_tiny) - 1.0) / eta_tiny**2
    c_G2 = G_drift(eta_tiny) / eta_tiny**2
    print(f"  Taylor coefficients at eta=1e-3: F2={c_F2:.8f} (exact 4.50000000), G2={c_G2:.8f} (exact 0.12500000)")
    assert abs(c_F2 - 4.5) < 1e-4 and abs(c_G2 - 0.125) < 1e-4

    # Non-circular verification: subtract two vacuum-to-vacuum pulses (n_flat=3 minus n_flat=1)
    # and compare DIRECT wave work W_ext = int E_y' u_y' dtau against F(eta) + u_z0'^2 G(eta)!
    b_sub, eps_sub = 600.0, 1e-10
    print(f"  {'eta':>5s} {'uz0':>6s} {'b_til':>6s} | {'W_ext/lin':>11s} {'(It+dg)/lin':>11s} {'F+uz^2*G':>11s} {'err(W_ext)':>10s}")
    sub_tests = [(0.10, 0.0), (0.25, 0.0), (0.35, 0.0), (0.10, -3.0), (0.25, -3.0), (0.10, 5.0), (0.25, 5.0), (0.35, 5.0)]
    for eta_v, uz_v in sub_tests:
        g0_v = np.sqrt(1.0 + uz_v**2)
        bt_v = b_sub / g0_v
        sig_lin = 1.0 / (bt_v**2)
        a_v = eta_v * b_sub
        s3 = integrate_kperp_xmode_phi(a_v, b_sub, eps_sub, uz_v, n_ramp=2, n_flat=3, ramp_down=True, rr=True, rtol=1e-10, atol=1e-12)
        s1 = integrate_kperp_xmode_phi(a_v, b_sub, eps_sub, uz_v, n_ramp=2, n_flat=1, ramp_down=True, rr=True, rtol=1e-10, atol=1e-12)
        dW = s3.y[5, -1] - s1.y[5, -1]
        g3 = (1.0 + s3.y[1, -1]**2 + s3.y[2, -1]**2 + s3.y[0, -1]**2) / (2.0 * s3.y[0, -1])
        g1 = (1.0 + s1.y[1, -1]**2 + s1.y[2, -1]**2 + s1.y[0, -1]**2) / (2.0 * s1.y[0, -1])
        dE = (s3.y[4, -1] + g3 - g0_v) - (s1.y[4, -1] + g1 - g0_v)
        sig_W = 2.0 * dW / (eps_sub * a_v**2 * (4.0 * np.pi))
        sig_E = 2.0 * dE / (eps_sub * a_v**2 * (4.0 * np.pi))
        pred = F_drift(eta_v) + (uz_v**2) * G_drift(eta_v)
        rerr_W = abs(sig_W / sig_lin - pred) / pred
        print(f"  {eta_v:5.2f} {uz_v:6.1f} {bt_v:6.1f} | {sig_W/sig_lin:11.6f} {sig_E/sig_lin:11.6f} {pred:11.6f} {rerr_W:10.2e}")
        assert rerr_W < 1.0e-2, f"Direct wave-work drift formula mismatch: {rerr_W}"

    th_opt = 0.1
    gp_grid = np.geomspace(1.001, 1e3, 20000)
    bp_grid = np.sqrt(1.0 - 1.0 / gp_grid**2)
    Dp_grid = gp_grid * (1.0 - bp_grid * np.cos(th_opt))
    gp_lin_min = gp_grid[np.argmin((Dp_grid**3) / gp_grid)]
    print(f"  Linear dtau/dr ~ D_p^3/gamma_p minimum at theta_B=0.1: gamma_p_opt={gp_lin_min:.3f} (asymptotic sqrt(2)/theta_B={np.sqrt(2)/th_opt:.3f})")
    assert abs(gp_lin_min - np.sqrt(2.0) / th_opt) / (np.sqrt(2.0) / th_opt) < 0.02

    # -------------------------------------------------------------------------
    # CHECK 3: Complex-Time WKB Non-Adiabatic Law: Delta_gamma ~ exp(-S_WKB)
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Complex-Time WKB Non-Adiabatic Law: Delta_gamma_non-ad ~ exp(-S_WKB)")
    delta_as = 1e-4
    S_exact_as = S_WKB(0.5 * (1.0 - delta_as), 1.0)
    S_asymp_as = (4.0 * np.sqrt(2.0) / 3.0) * (delta_as**1.5)
    err_as = abs(S_exact_as - S_asymp_as) / S_asymp_as
    print(f"  Sinusoidal WKB asymptotics at 1-2*eta=1e-4: S_WKB={S_exact_as:.8e}, (4*sqrt(2)/3)*delta^(3/2)={S_asymp_as:.8e}, rel_err={err_as:.2e}")
    assert err_as < 1e-3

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
        assert -1.10 < slope < -0.90

    # -------------------------------------------------------------------------
    # CHECK 4: Frame-Consistent RR vs RR-Free Comparison, Exact K_p Dwell-Time
    #          Cancellation Identity, & Non-Stationarity of RR-Free Scattering
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Frame-Consistent RR vs RR-Free Comparison, K_p Dwell-Time Identity & Convergence Audit")
    p_ref = magnetar_params(3.0e9, 1.0e42, B_star=1.0e15, nu_Hz=1.0e9, theta_B=0.1, P_sec=3.0)
    print(f"  r=3e9 cm, B*=1e15 G, L_iso=1e42 erg/s, nu=1 GHz, theta_B=0.1 rad:")
    print(f"  B0={p_ref['B0']:.3e} G, E0={p_ref['E0']:.3e} G, eta={p_ref['eta']:.3f}, a0={p_ref['a0']:.1f}, b_perp={p_ref['b_perp']:.1f}, eps_perp={p_ref['eps_perp']:.3e}")

    # 4a & 4b share trajectories at phases [0.0, 1.3, 2.9] (the exact phases audited by reviewers!)
    # while gp=10 also runs 5 phases for CHECK 6/7 reuse.
    audit_phases = [0.0, 1.3, 2.9]
    phases5 = np.linspace(0.0, 2.0 * np.pi, 5, endpoint=False)
    wins_no = ((1500.0, 1500.0), (4000.0, 4000.0), (10000.0, 10000.0))
    wins_ll = ((2000.0, 2000.0), (4000.0, 4000.0), (8000.0, 8000.0))
    multi_no_cache = {}
    multi_ll_cache = {}
    for gp in [1000.0, 3000.0]:
        multi_no_cache[gp] = [run_mode_multiwindow(p_ref, gp, 'X', wins_no, rr=False, phi0=ph) for ph in audit_phases]
        multi_ll_cache[gp] = [run_mode_multiwindow(p_ref, gp, 'X', wins_ll, rr=True, phi0=ph) for ph in audit_phases]

    print("\n  [4a] Consistent-definition comparison (mean over phi0=0.0, 1.3, 2.9; 5 phases for gp=10): BOTH sig_eff & sig_t^(p):")
    print("       Note: RR-free values at T=(1500,1500) are NON-STATIONARY transients (see [4b]); RR reduces sigma under BOTH definitions.")
    print(f"  {'gam_p':>6s} {'gam0':>7s} | {'LL sig_eff':>10s} {'LL sig_t_p':>10s} {'dTp/dp':>9s} {'(dTp/dp)/g0^2':>13s} | "
          f"{'noRR eff*':>10s} {'noRR t_p*':>10s} | {'LL/noRR(eff)':>12s} {'LL/noRR(t_p)':>12s} {'|uz_end|':>9s}")
    ll_eff_list = []
    cached_L42_gp10 = None
    for gp in [1.0, 10.0, 100.0, 1000.0, 3000.0]:
        if gp in multi_ll_cache:
            r_ll_ens = [r[1] for r in multi_ll_cache[gp]]   # T=(4000, 4000)
            r_no_ens = [r[0] for r in multi_no_cache[gp]]   # T=(1500, 1500)
        else:
            phs = phases5 if gp == 10.0 else audit_phases
            r_ll_ens = [run_mode_multiwindow(p_ref, gp, 'X', ((4000.0, 4000.0),), rr=True, phi0=ph)[0] for ph in phs]
            r_no_ens = [run_mode_multiwindow(p_ref, gp, 'X', ((1500.0, 1500.0),), rr=False, phi0=ph)[0] for ph in audit_phases]
            if gp == 10.0:
                cached_L42_gp10 = r_ll_ens
        g0 = r_ll_ens[0]['gam0']
        ll_eff = float(np.mean([r['sig_eff_p'] for r in r_ll_ens]))
        ll_tp = float(np.mean([r['sig_t_p'] for r in r_ll_ens]))
        ll_dtp = float(np.mean([r['dTp_dphi'] for r in r_ll_ens]))
        ll_uz = float(np.max([abs(r['uz_end']) for r in r_ll_ens]))
        ll_chi = float(np.max([r['chi_max'] for r in r_ll_ens]))
        no_eff = float(np.mean([r['sig_eff_p'] for r in r_no_ens]))
        no_tp = float(np.mean([r['sig_t_p'] for r in r_no_ens]))
        ll_eff_list.append(ll_eff)
        # Verify exact dwell-time identity sig_eff_p == sig_t_p * dTp_dphi for EVERY individual run (RR & RR-free)
        for r in r_ll_ens + r_no_ens:
            assert abs(r['sig_eff_p'] - r['sig_t_p'] * r['dTp_dphi']) / r['sig_eff_p'] < 1e-12
        # Verify exact K_perp <-> K_p equality of sig_eff on RR attractor
        for r in r_ll_ens:
            assert abs(r['sig_eff_p'] - r['sig_eff_perp']) / r['sig_eff_p'] < 1e-6
        assert ll_uz < 1e-12 and ll_chi < 1e-2
        # Under BOTH consistent definitions, RR strictly lowers sigma relative to RR-free!
        assert ll_eff < no_eff and ll_tp < no_tp
        print(f"  {gp:6.0f} {g0:7.2f} | {ll_eff:10.3e} {ll_tp:10.3e} {ll_dtp:9.2e} {ll_dtp/(g0**2):13.4f} | "
              f"{no_eff:10.3e} {no_tp:10.3e} | {ll_eff/no_eff:12.3e} {ll_tp/no_tp:12.3e} {ll_uz:9.2e}")
    # Confirm gamma_p-independence of RR sig_eff (all means within 35%, vs 22500x variation in gam0'^2)
    assert max(ll_eff_list) / min(ll_eff_list) < 1.35
    print(f"  -> RR sig_eff gamma_p-independence confirmed: max/min = {max(ll_eff_list)/min(ll_eff_list):.3f} across gam_p in [1, 3000]")

    # 4b: Direct Convergence & Non-Stationarity Audit (Reviewer Request 2: windows 1500, 4000, 8000 & phases 0, 1.3, 2.9)
    print("\n  [4b] Convergence & Phase-Sensitivity Audit (gam_p=1000 and 3000; phases phi0=0.0, 1.3, 2.9):")
    for gp in [1000.0, 3000.0]:
        no_runs = multi_no_cache[gp]
        ll_runs = multi_ll_cache[gp]
        print(f"    gam_p={gp:.0f} WITHOUT RR (non-stationary stochastic diffusion; no finite limit):")
        means_no_eff, means_no_g = [], []
        for j, w in enumerate(wins_no):
            effs = [r[j]['sig_eff_p'] for r in no_runs]
            gs = [r[j]['gam_rms'] for r in no_runs]
            means_no_eff.append(float(np.mean(effs)))
            means_no_g.append(float(np.mean(gs)))
            print(f"      T={str(w):>16s} | sig_eff(0/1.3/2.9)={effs[0]:.2e}/{effs[1]:.2e}/{effs[2]:.2e} "
                  f"(spread={max(effs)/min(effs):4.1f}x, mean={np.mean(effs):.2e}) | <g_rms>={np.mean(gs):.0f}")
        assert means_no_g[-1] > 1.25 * means_no_g[0] and means_no_eff[-1] > 1.5 * means_no_eff[0]

        print(f"    gam_p={gp:.0f} WITH EXACT LL RR (stationary radiative attractor):")
        means_ll = []
        for j, w in enumerate(wins_ll):
            effs = [r[j]['sig_eff_p'] for r in ll_runs]
            gs = [r[j]['gam_rms'] for r in ll_runs]
            means_ll.append(float(np.mean(effs)))
            print(f"      T={str(w):>16s} | sig_eff(0/1.3/2.9)={effs[0]:.2e}/{effs[1]:.2e}/{effs[2]:.2e} "
                  f"(spread={max(effs)/min(effs):4.2f}x, mean={np.mean(effs):.2e}) | <g_rms>={np.mean(gs):.0f}")
        assert max(means_ll) / min(means_ll) < 1.25

    # -------------------------------------------------------------------------
    # CHECK 5: Real-CGS Sub-Critical Two-Sided gamma_p Corridor & 10^14x Radiative Bistability
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Real-CGS Sub-Critical Two-Sided gamma_p Corridor & >10^14x Radiative Bistability")
    p_bi = magnetar_params(3.0e9, 3.77e39, B_star=1.0e15, nu_Hz=1.0e9, theta_B=0.1, P_sec=3.0)
    print(f"  r=3e9 cm, B*=1e15 G, L_iso=3.77e39 erg/s, nu=1 GHz, theta_B=0.1 rad -> eta={p_bi['eta']:.4f} < 0.5")
    print(f"  {'gam_p':>6s} {'uz0':>7s} {'b_til':>7s} {'S_WKB':>6s} | {'Branch':>11s} {'sig_eff/sT':>11s} {'g_rms':>9s} {'uz_end':>10s}")
    sig_cold_opt = None
    sig_low_1 = None
    sig_fast_1000 = None
    # Note: gp=1 (S_WKB=6.36) breaks out within T~1000, demonstrating the LOW-gamma_p wall directly!
    # gp=10 (S_WKB=63.71) & gp=100 (S_WKB=12.61) remain cold; gp=300, 1000 break out to the hot attractor.
    corridor_cfg = [
        (1.0, 1500.0, 1500.0, False),
        (10.0, 30.0, 30.0, True),
        (100.0, 60.0, 60.0, True),
        (300.0, 25000.0, 10000.0, False),
        (1000.0, 25000.0, 10000.0, False),
    ]
    for gp, Teq, Tm, is_cold in corridor_cfg:
        bp_v = np.sqrt(1.0 - 1.0 / (gp * gp)) if gp > 1.0 else 0.0
        uz0 = gp * (bp_v - np.cos(0.1)) / np.sin(0.1)
        g0 = np.sqrt(1.0 + uz0 * uz0)
        bt = p_bi['b_perp'] / g0
        sw = S_WKB(p_bi['eta'], bt)
        r = run_mode_multiwindow(p_bi, gp, 'X', ((Teq, Tm),), rr=True)[0]
        if is_cold:
            assert r['Itau_end'] < 1e-4 and r['gam_rms'] < 2.0 * g0
            sig_val = (1.0 / bt**2) * (F_drift(p_bi['eta']) + uz0**2 * G_drift(p_bi['eta']))
            br = "cold drift"
        else:
            assert r['gam_rms'] > 5000.0 and r['sig_eff_p'] > 1e8
            sig_val = r['sig_eff_p']
            br = "HOT chaos"
        if gp == 1.0:
            sig_low_1 = sig_val
        elif gp == 10.0:
            sig_cold_opt = sig_val
        elif gp == 1000.0:
            sig_fast_1000 = sig_val
        print(f"  {gp:6.0f} {uz0:7.2f} {bt:7.1f} {sw:6.2f} | {br:>11s} {sig_val:11.3e} {r['gam_rms']:9.1f} {r['uz_end']:10.2e}")

    # Persistent hot-seed bistability test across 3 starting phases at long window T=(20000, 10000)
    hot_runs = [run_mode_multiwindow(p_bi, 10.0, 'X', ((20000.0, 10000.0),), rr=True, u_y0=1500.0, phi0=ph)[0]
                for ph in [0.0, 1.3, 2.9]]
    hot_sigs = [r['sig_eff_p'] for r in hot_runs]
    hot_mean = float(np.mean(hot_sigs))
    hot_grms = float(np.mean([r['gam_rms'] for r in hot_runs]))
    bistab_ratio = hot_mean / sig_cold_opt
    print(f"  HOT SEED at optimal gam_p=10 (uz0=0, uy0=1500, T=20000+10000, 3 phases):")
    print(f"    sig_eff/sT(0/1.3/2.9) = {hot_sigs[0]:.3e} / {hot_sigs[1]:.3e} / {hot_sigs[2]:.3e}, mean={hot_mean:.3e}, <g_rms>={hot_grms:.1f}")
    print(f"  Two-sided jumps vs cold gam_p=10: low-gp (gp=1): {sig_low_1/sig_cold_opt:.2e}x; "
          f"high-gp (gp=1000): {sig_fast_1000/sig_cold_opt:.2e}x; hot-seed bistability: {bistab_ratio:.2e}x")
    assert min(hot_sigs) > 1e9 and bistab_ratio > 1e14
    assert (sig_low_1 / sig_cold_opt) > 1e13 and (sig_fast_1000 / sig_cold_opt) > 1e14

    # -------------------------------------------------------------------------
    # CHECK 6: Real-CGS O-Mode Ponderomotive Breakout & Mode Filtering
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] Real-CGS O-Mode Ponderomotive Breakout (zeta_O = a0^2/b_perp > 1) & X/O Mode Filtering")
    print(f"  {'L_iso':>8s} {'eta':>6s} {'a0':>7s} {'zeta_O':>8s} | {'sig_X/sT':>10s} {'sig_O/sT':>10s} {'O/X':>9s} {'Status / Regime':>28s}")
    ox_sub_max = 0.0
    o_configs = [
        (1e37, 200.0, 200.0, [0.0], "1D parallel (converged)"),
        (1e38, 300.0, 300.0, [0.0, 1.3], "breakout zeta_O>1 (conv.)"),
        (3.77e39, 20000.0, 10000.0, [0.0, 1.3], "sub-crit O-heating (Itau~0.2)"),
        (1e42, 4000.0, 4000.0, [0.0, 0.7, 1.3, 2.1, 2.9], "supercrit (5-ph, < X-mode)"),
    ]
    for L_oc, Teq, Tm, phs, label in o_configs:
        pO = magnetar_params(3.0e9, L_oc, B_star=1.0e15, nu_Hz=1.0e9, theta_B=0.1, P_sec=3.0)
        zeta_O = pO['a0']**2 / pO['b_perp']
        o_outs = [run_mode_multiwindow(pO, 10.0, 'O', ((Teq, Tm),), rr=True, phi0=ph)[0] for ph in phs]
        sigO = float(np.mean([o['sig_eff_p'] for o in o_outs]))
        if pO['eta'] < 0.48:
            sigX = (1.0 / pO['b_perp']**2) * F_drift(pO['eta'])
            ox_sub_max = max(ox_sub_max, sigO / sigX)
        else:
            sigX = float(np.mean([x['sig_eff_p'] for x in cached_L42_gp10]))
            assert sigO > 1e7 and sigX > 1e9 and sigO < sigX  # Both choked, O < X (Huang+2024)
        print(f"  {L_oc:8.2e} {pO['eta']:6.3f} {pO['a0']:7.1f} {zeta_O:8.1f} | {sigX:10.3e} {sigO:10.3e} {sigO/sigX:9.2e} {label:>28s}")
    assert ox_sub_max > 1e12

    # -------------------------------------------------------------------------
    # CHECK 7: Converged Ensemble Luminosity Ladder, Surfing Reversal, Finite-Expansion
    #          Crossing Cap, Synchrotron BW Pair Avalanche, & Observational Benchmarks
    # -------------------------------------------------------------------------
    print("\n[CHECK 7] Phase-Averaged Luminosity Ladder (3-5 ph chaotic; 2 ph limit-cycle), Surfing Reversal & Pair-Avalanche Ceiling")
    K_BW_syn, syn_norm = build_synchrotron_BW_kernel()
    print(f"  Synchrotron spectrum normalization check: {syn_norm:.6f} (exact: 1.000000)")
    print(f"  K_BW_syn(0.5 MeV)={K_BW_syn(0.5):.4e}, K_BW_syn(10 MeV)={K_BW_syn(10.0):.4e}, K_BW_syn(5000 MeV)={K_BW_syn(5000.0):.4e}")
    assert K_BW_syn(10.0) > 0.5 and K_BW_syn(5000.0) > 0.03

    print(f"\n  r=3e9 cm, B*=1e15 G, P=3 s, nu=1 GHz, theta_B=0.1 rad, T_FRB=1 ms (gam_p -> inf floor):")
    print(f"  {'L_iso':>8s} {'eta':>6s} | {'sig_t/sT':>9s} {'sig_eff':>9s} {'dT/dp':>6s} {'f_cr':>6s} | "
          f"{'g_rms':>9s} {'Ec(MeV)':>7s} {'tc(us)':>7s} | {'M_dir':>7s} {'M_aval':>7s} {'M_av^exp':>8s}")
    ladder = {}
    ladder_cfg = [
        (1e40, 4500.0, 3500.0, audit_phases),
        (1e41, 4000.0, 3500.0, audit_phases),
        (1e42, 4000.0, 4000.0, phases5),
        (1e43, 3000.0, 3000.0, [0.0, 1.3]),     # deterministic limit cycle (0.01% phase spread)
        (1e44, 10000.0, 10000.0, [0.0, 1.3]),   # ~834 rad (~133 wave cycles, 0.1% spread)
        (1e45, 15000.0, 15000.0, [0.0, 1.3]),   # ~117 rad (~19 wave cycles, <0.5% spread)
    ]
    r_cm = 3.0e9
    T_frb = 1.0e-3
    st_ref = np.sin(0.1)
    flux_floor = 1.0 - np.cos(0.1)
    for L, Teq, Tm, phs_L in ladder_cfg:
        p = magnetar_params(r_cm, L, 1.0e15, 1.0e9, 0.1, 3.0)
        if L == 1e42 and cached_L42_gp10 is not None:
            outs = cached_L42_gp10
        else:
            outs = [run_mode_multiwindow(p, 10.0, 'X', ((Teq, Tm),), rr=True, phi0=ph)[0] for ph in phs_L]
        st_m = float(np.mean([o['sig_t_perp'] for o in outs]))
        sp_m = float(np.mean([o['sig_eff_p'] for o in outs]))
        dt_m = float(np.mean([o['dT_dphi'] for o in outs]))
        gr_m = float(np.mean([o['gam_rms'] for o in outs]))
        ec_m = float(np.mean([o['E_c_MeV'] for o in outs]))
        tc_m = float(np.mean([o['t_cool_us'] for o in outs]))
        chi_m = float(np.max([o['chi_max'] for o in outs]))
        assert chi_m < 0.05, f"Classical LL breakdown check: chi_max={chi_m}"

        # Finite spherical expansion-time crossing fraction: f_cross = min(1, (r/c) / t_cross^lab)
        t_cross_lab = dt_m * T_frb / (st_ref**2)
        f_cross = min(1.0, (r_cm / c) / t_cross_lab)

        tau_GJ = p['n_GJ'] * flux_floor * (sp_m * sigma_T) * r_cm
        M_dir = 1.0 / tau_GJ
        F_lab = L * T_frb / (4.0 * np.pi * r_cm**2)
        dE_rad_p = (sp_m * sigma_T) * F_lab * st_ref
        n_perp_floor = p['n_GJ'] * flux_floor / st_ref
        dx_p = min(c * T_frb / st_ref, r_cm)
        G_syn_M1 = 0.5 * n_perp_floor * sigma_T * dx_p * ((dE_rad_p / (ec_m * MeV_erg))**2) * K_BW_syn(ec_m)
        M_aval = 1.0 / G_syn_M1 if G_syn_M1 > 0 else np.inf
        M_aval_exp = M_aval / (f_cross**2) if np.isfinite(M_aval) else np.inf
        ladder[L] = (st_m, sp_m, dt_m, f_cross, M_dir, G_syn_M1, M_aval, M_aval_exp, ec_m)
        print(f"  {L:8.1e} {p['eta']:6.2f} | {st_m:9.2e} {sp_m:9.2e} {dt_m:6.2f} {f_cross:6.3f} | "
              f"{gr_m:9.1f} {ec_m:7.2f} {tc_m:7.4f} | {M_dir:7.1e} {M_aval:7.1e} {M_aval_exp:8.1e}")

    assert ladder[1e45][2] > 100.0 and ladder[1e45][1] > 40.0 * ladder[1e43][1]
    assert ladder[1e42][7] < 1.0 and ladder[1e43][7] < 0.02 and ladder[1e44][7] < 1.0

    # Benchmark 1: SGR 1935+2154 (B*=2e14 G, P=3.24 s, L=6e37 erg/s, nu=1.4 GHz, T_FRB=0.5 ms, r=0.5 R_LC)
    p_sgr = magnetar_params(7.73e9, 6.0e37, 2.0e14, 1.4e9, 0.1, 3.24)
    H_bel = 2.6
    a0_s, bp_s, om_ps = p_sgr['a0'], p_sgr['b_perp'], p_sgr['omega_perp']
    gam_star_s = np.sqrt(a0_s**3 / bp_s)
    gam_RRL_s = ((3.0 * H_bel / (4.0 * np.pi)) * (c / (r_e * om_ps * a0_s)))**0.375 * (bp_s**0.25)
    a_star_s = ((3.0 * H_bel / (4.0 * np.pi)) * (c / (r_e * om_ps)) * (bp_s**2))**0.2
    t_RRL_perp_s = (2.0 * np.pi / om_ps) * (H_bel**-2) * (p_sgr['eta']**1.5) * ((a_star_s / a0_s)**(35.0 / 8.0))
    dphi_sgr = p_sgr['omega'] * 0.5e-3
    gam_diff_s = ((7.0 / 6.0) * (H_bel**2 / (4.0 * np.pi)) * bp_s * (gam_star_s**(4.0 / 3.0)) * dphi_sgr)**(3.0 / 7.0)
    sig_diff_s = 2.0 * gam_diff_s**2
    sig_RRL_s = 2.0 * gam_RRL_s**2
    Ec_diff_s = 1.5 * gam_diff_s * ((hbar * om_ps / (m_e * c**2)) * a0_s * gam_diff_s) * m_e_c2_MeV
    Ec_RRL_s = 1.5 * gam_RRL_s * ((hbar * om_ps / (m_e * c**2)) * a0_s * gam_RRL_s) * m_e_c2_MeV
    tau_diff_s = p_sgr['n_GJ'] * flux_floor * (sig_diff_s * sigma_T) * p_sgr['r']
    tau_RRL_s = p_sgr['n_GJ'] * flux_floor * (sig_RRL_s * sigma_T) * p_sgr['r']
    print(f"\n  Benchmark 1 — SGR 1935+2154 (B*=2e14 G, P=3.24 s, R_LC={p_sgr['R_LC']:.3e} cm, L=6e37 erg/s, 1.4 GHz, T=0.5 ms):")
    print(f"    At r=0.5 R_LC=7.73e9 cm, th=0.1: eta={p_sgr['eta']:.3f}, a0={a0_s:.2f}, b_perp={bp_s:.2f}, t_RRL'={t_RRL_perp_s:.2f} s >> T_perp={0.5e-3/st_ref:.2e} s")
    print(f"    0.5 ms diffusion bound: gam_diff={gam_diff_s:.0f}, sig/sT~{sig_diff_s:.2e}, Ec'={Ec_diff_s:.2e} MeV -> K_BW_syn={K_BW_syn(Ec_diff_s):.1e}, M_dir={1/tau_diff_s:.2e}")
    print(f"    Unreached full-RRL ceiling: gam_RRL={gam_RRL_s:.0f}, sig/sT~{sig_RRL_s:.2e}, Ec'={Ec_RRL_s:.3f} MeV -> K_BW_syn={K_BW_syn(Ec_RRL_s):.2e}, M_dir={1/tau_RRL_s:.2e}")
    assert K_BW_syn(Ec_diff_s) == 0.0 and (1.0 / tau_diff_s) > 1e7 and (1.0 / tau_RRL_s) > 1e5

    # Benchmark 2: FRB 20221022A at its actual published luminosity (Mckinven+2025: L=1.05e41 erg/s, W=2.5 ms; Nimmo+2025: R_obs <= 3e9 cm)
    p_221022 = magnetar_params(3.0e9, 1.05e41, 1.0e15, 1.0e9, 0.1, 3.0)
    th_req_221022 = np.arcsin(p_221022['B0'] / (2.0 * p_221022['E0']))
    P_req_221022 = ((2.0 * np.pi)**4 * (1e15)**2 * (R_star**6) / (8.0 * c**3 * 1.05e41 * st_ref**2))**0.25
    # Evaluate pair-avalanche gain at L=1.05e41, W=2.5 ms using the L=1e41 ladder cross section & Ec:
    _, sp_41, dt_41, _, _, _, _, _, ec_41 = ladder[1e41]
    t_cr_22 = dt_41 * 2.5e-3 / (st_ref**2)
    f_cr_22 = min(1.0, (3.0e9 / c) / t_cr_22)
    F_lab_22 = 1.05e41 * 2.5e-3 / (4.0 * np.pi * (3.0e9)**2)
    dE_22 = (sp_41 * sigma_T) * F_lab_22 * st_ref
    n_p_22 = p_221022['n_GJ'] * flux_floor / st_ref
    dx_22 = min(c * 2.5e-3 / st_ref, 3.0e9)
    G_22_M1 = 0.5 * n_p_22 * sigma_T * dx_22 * ((dE_22 / (ec_41 * MeV_erg))**2) * K_BW_syn(ec_41)
    M_av_22_exp = (1.0 / G_22_M1) / (f_cr_22**2)
    print(f"\n  Benchmark 2 — FRB 20221022A (Mckinven+2025 L=1.05e41 erg/s, W=2.5 ms; Nimmo+2025 R_obs<=3e9 cm):")
    print(f"    At r=3e9 cm, B*=1e15 G, P=3 s, th=0.1: eta={p_221022['eta']:.3f}, f_cross={f_cr_22:.3f}, M_aval(full)={1/G_22_M1:.2f}, M_aval(exp-capped)={M_av_22_exp:.2f}")
    print(f"    Sub-critical escape ceilings: th_B < {th_req_221022:.5f} rad ({np.degrees(th_req_221022):.3f} deg) at r=3e9 cm, or P < {P_req_221022:.4f} s at R_LC (th_B=0.1)")

    # Exact Light-Cylinder Sub-Critical Ceiling Identity L_sub(R_LC) = L_sd / (8 sin^2 theta_B)
    p_lc_3s = magnetar_params(c * 3.0 / (2.0 * np.pi), 1e42, 1e15, 1e9, 0.1, 3.0)
    p_lc_01s = magnetar_params(c * 0.1 / (2.0 * np.pi), 1e42, 1e15, 1e9, 0.1, 0.1)
    assert abs(p_lc_3s['L_sub_RLC'] - p_lc_3s['L_sd'] / (8.0 * st_ref**2)) / p_lc_3s['L_sub_RLC'] < 1e-14
    th_req_42 = np.arcsin(p_ref['B0'] / (2.0 * p_ref['E0']))
    P_req_42 = ((2.0 * np.pi)**4 * (1e15)**2 * (R_star**6) / (8.0 * c**3 * 1e42 * st_ref**2))**0.25
    p_chk = magnetar_params(c * P_req_42 / (2.0 * np.pi), 1e42, 1e15, 1e9, 0.1, P_req_42)
    assert abs(p_chk['eta'] - 0.5) < 1e-12
    print(f"\n  Exact Light-Cylinder Sub-Critical Ceiling L_sub(R_LC) = L_sd / (8 sin^2 theta_B):")
    print(f"    B*=1e15 G, P=3.0 s  (R_LC={p_lc_3s['R_LC']:.3e} cm, L_sd={p_lc_3s['L_sd']:.3e}): "
          f"L_sub(th=pi/4)={p_lc_3s['L_sd']/4.0:.3e}, L_sub(th=0.1)={p_lc_3s['L_sub_RLC']:.3e} erg/s")
    print(f"    B*=1e15 G, P=0.1 s  (R_LC={p_lc_01s['R_LC']:.3e} cm, L_sd={p_lc_01s['L_sd']:.3e}): "
          f"L_sub(th=pi/4)={p_lc_01s['L_sd']/4.0:.3e}, L_sub(th=0.1)={p_lc_01s['L_sub_RLC']:.3e} erg/s")
    print(f"    Canonical L=1e42 erg/s (B*=1e15 G): th_B < {th_req_42:.5f} rad ({np.degrees(th_req_42):.3f} deg) at r=3e9 cm; "
          f"P < {P_req_42:.4f} s at R_LC (th_B=0.1, eta={p_chk['eta']:.6f})")

    elapsed = time.time() - t_start
    print("\n" + "=" * 94)
    print(f"ALL ASSERTIONS PASSED IN {elapsed:.2f} s.")
    print("=" * 94)


if __name__ == "__main__":
    main()
