#!/usr/bin/env python3
"""
Verification script for PC-000078 (Revision Round 2):
Covariant Lorentz-Landau-Lifshitz Wave-Escape Bounds, Relativistic Dwell-Time
Cancellation, Sub-Critical Drift Enhancement, WKB Breakdown & Radiative
Bistability, High-L Surfing Reversal, Step-by-Step Qu+2022/2026 Optical-Depth
Ablation, and Open-Field-Line Luminosity Ceilings for Magnetospheric FRBs.

Uses only Python 3 standard library, numpy, and scipy (no network).
Tested on numpy 2.2.6 and scipy 1.15.3.
Reproduces every analytical theorem, statistically converged chaotic ensemble
average (with SEM uncertainties and phase spreads), RR-free finite-window
growth audit (including Qu, Kumar & Zhang 2022's Fig. 2 parameter point),
multi-(r, nu, theta_B) verification, step-by-step Qu+2022/Qu+2026 optical-depth
ablation (with finite crossing-time cap f_cross), and astrophysical benchmark
reported in SOLUTION.md.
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
            phi_mat[mask_hi] = (0.75 / yh) * (np.log(yh) - 1.0)
        return float(wt @ phi_mat @ wt)

    return K_BW_syn, norm_check


def mean_sem(arr):
    """Return (mean, standard error of the mean) for a 1D sample array."""
    a = np.asarray(arr, dtype=np.float64)
    n = len(a)
    m = float(np.mean(a))
    sem = float(np.std(a, ddof=1) / np.sqrt(n)) if n > 1 else 0.0
    return m, sem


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


# =============================================================================
# Exact Scalar DOP853 Integrators (Theorems 1-5, cold drift, smooth limit cycles)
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


def run_mode_dop853(p, gamma_p=10.0, mode='X', windows=((3000.0, 3000.0),),
                    rr=True, u_y0=0.0, phi0=0.0, rtol=1e-7, atol=1e-9):
    """Scalar scipy DOP853 K_perp coordinate-time integrator for smooth/cold/limit-cycle runs."""
    a0, b_perp, eps, theta_B = p['a0'], p['b_perp'], p['eps_perp'], p['theta_B']
    st, ct = np.sin(theta_B), np.cos(theta_B)
    bp_v = np.sqrt(1.0 - 1.0 / (gamma_p * gamma_p)) if gamma_p > 1.0 else 0.0
    uz0 = gamma_p * (bp_v - ct) / st
    gam0 = np.sqrt(1.0 + u_y0 * u_y0 + uz0 * uz0)
    w_r = 4.0 * np.pi
    T_max = max(te + tm for te, tm in windows)
    chi_pf = hbar * p['omega_perp'] / (m_e * c**2)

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
        dtp_dtperp = (gam0 * gam - uz0 * uz) * invg
        easq = eps * asq
        return [kappa * invg, dux * invg, duy * invg, duz * invg,
                easq * invg, easq, dtp_dtperp * easq, gam0 * dtp_dtperp]

    t_pts = sorted(set(float(t) for te, tm in windows for t in np.linspace(te, te + tm, 80)))
    sol = solve_ivp(rhs, [0.0, T_max], [0.0, 0.0, u_y0, uz0, 0.0, 0.0, 0.0, 0.0],
                    method='DOP853', t_eval=t_pts, rtol=rtol, atol=atol)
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
        chi_arr = chi_pf * np.sqrt(asq_arr)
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
            'chi_max': float(np.max(chi_arr)),
            'E_c_MeV': E_c_pw,
            't_cool_us': float((1.0 / ((dItau / dphi) * p['omega'])) * 1e6) if dItau > 0 else np.inf,
        })
    return results


# =============================================================================
# Vectorized Per-Trajectory Adaptive Dormand-Prince 5(4) Ensemble Integrator
# =============================================================================
_A21 = 1.0 / 5.0
_A31, _A32 = 3.0 / 40.0, 9.0 / 40.0
_A41, _A42, _A43 = 44.0 / 45.0, -56.0 / 15.0, 32.0 / 9.0
_A51, _A52, _A53, _A54 = 19372.0 / 6561.0, -25360.0 / 2187.0, 64448.0 / 6561.0, -212.0 / 729.0
_A61, _A62, _A63, _A64, _A65 = 9017.0 / 3168.0, -355.0 / 33.0, 46732.0 / 5247.0, 49.0 / 176.0, -5103.0 / 18656.0
_A71, _A73, _A74, _A75, _A76 = 35.0 / 384.0, 500.0 / 1113.0, 125.0 / 192.0, -2187.0 / 6784.0, 11.0 / 84.0
_E1, _E3, _E4, _E5, _E6, _E7 = 71.0 / 57600.0, -71.0 / 16695.0, 71.0 / 1920.0, -17253.0 / 339200.0, 22.0 / 525.0, -1.0 / 40.0


def run_hetero_batch_dopri5(tasks, mode='X', rr=True, track_ec=False,
                            rtol=1e-7, atol=1e-9, h0=1e-3, max_steps=10000000):
    """
    Vectorized per-trajectory adaptive Dormand-Prince 5(4) integrator (exact standard
    Dormand-Prince 1980 Butcher tableau) for heterogeneous ensembles of trajectories.
    Integrates the 8 core dynamical + radiative ODE variables [phi, ux, uy, uz, Itau,
    It, It_p, Tp_int] with per-trajectory adaptive step control, while accumulating
    diagnostic moments (gam^2, gam_p^2, power-weighted E_c', chi_max) via trapezoidal
    quadrature on every accepted step (zero extra RK stages).
    """
    N = len(tasks)
    a0_all = np.array([tk['a0'] for tk in tasks], dtype=np.float64)
    bp_all = np.array([tk['b_perp'] for tk in tasks], dtype=np.float64)
    eps_all = np.array([tk['eps'] for tk in tasks], dtype=np.float64)
    om_all = np.array([tk['omega'] for tk in tasks], dtype=np.float64)
    omp_all = np.array([tk['omega_perp'] for tk in tasks], dtype=np.float64)
    uz0_all = np.array([tk['uz0'] for tk in tasks], dtype=np.float64)
    uy0_all = np.array([tk.get('uy0', 0.0) for tk in tasks], dtype=np.float64)
    phi0_all = np.array([tk['phi0'] for tk in tasks], dtype=np.float64)
    wr_all = np.array([tk.get('w_r', 4.0 * np.pi) for tk in tasks], dtype=np.float64)
    inv_wr_all = np.where(wr_all > 0.0, np.pi / np.maximum(wr_all, 1e-30), 0.0)
    gam0_all = np.sqrt(1.0 + uy0_all * uy0_all + uz0_all * uz0_all)
    chi_pf_all = hbar * omp_all / (m_e * c**2)
    ec_const = 1.5 * m_e_c2_MeV

    per_ckpts = []
    max_ck = 0
    for tk in tasks:
        ts = sorted(set(float(x) for w in tk['windows'] for x in (w[0], w[0] + w[1])))
        per_ckpts.append(ts)
        max_ck = max(max_ck, len(ts))
    ckpt_times = np.full((N, max_ck), np.inf, dtype=np.float64)
    n_ckpts = np.zeros(N, dtype=np.int64)
    t_first_meas = np.zeros(N, dtype=np.float64)
    for i, ts in enumerate(per_ckpts):
        n_ckpts[i] = len(ts)
        ckpt_times[i, :len(ts)] = ts
        t_first_meas[i] = min(w[0] for w in tasks[i]['windows'])

    # Core 8 ODE vars + 3 trapezoidal diagnostic accumulators [G2, Gp2, Ec_num]
    y = np.zeros((8, N), dtype=np.float64)
    y[2, :] = uy0_all
    y[3, :] = uz0_all
    diag_acc = np.zeros((3, N), dtype=np.float64)  # cumulative G2, Gp2, Ec_num
    ckpts = np.zeros((max_ck, 11, N), dtype=np.float64)
    cidx = np.zeros(N, dtype=np.int64)
    asq_max_meas = np.zeros(N, dtype=np.float64)

    for i in range(N):
        while cidx[i] < n_ckpts[i] and ckpt_times[i, cidx[i]] <= 0.0:
            ckpts[cidx[i], :8, i] = y[:, i]
            ckpts[cidx[i], 8:, i] = diag_acc[:, i]
            cidx[i] += 1

    past_ramp = bool(np.all(wr_all <= 0.0))

    if mode == 'X' and rr:
        def rhs(Y, a0, bp, eps, uz0, gam0, ph0, wr, iwr, no_ramp):
            phi = Y[0]; ux = Y[1]; uy = Y[2]; uz = Y[3]
            up2 = 1.0 + uy * uy + uz * uz
            gam = np.sqrt(up2 + ux * ux)
            kap = np.where(ux > 0.0, up2 / (gam + ux), gam - ux)
            pt = phi + ph0
            f = np.sin(pt); df = np.cos(pt)
            if not no_ramp:
                in_r = phi < wr
                if np.any(in_r):
                    arg = phi * iwr
                    s = np.where(in_r, 0.5 * (1.0 - np.cos(arg)), 1.0)
                    ds = np.where(in_r, 0.5 * iwr * np.sin(arg), 0.0)
                    df = ds * f + s * df
                    f = s * f
            E = a0 * f; dE = a0 * df
            B = bp + E
            b2E = bp * (bp + 2.0 * E)
            axc = B * uy
            ayc = kap * E - bp * ux
            asq = ayc * ayc + uy * uy * b2E
            np.maximum(asq, 0.0, out=asq)
            easq = eps * asq
            dux = axc + eps * (kap * dE * uy + B * ayc) - easq * ux
            duy = ayc + eps * (kap * kap * dE - b2E * uy) - easq * uy
            duz = -easq * uz
            invg = 1.0 / gam
            dtp = (gam0 * gam - uz0 * uz) * invg
            out = np.empty_like(Y)
            out[0] = kap * invg
            out[1] = dux * invg
            out[2] = duy * invg
            out[3] = duz * invg
            out[4] = easq * invg
            out[5] = easq
            out[6] = dtp * easq
            out[7] = gam0 * dtp
            return out
    elif mode == 'X' and not rr:
        def rhs(Y, a0, bp, eps, uz0, gam0, ph0, wr, iwr, no_ramp):
            phi = Y[0]; ux = Y[1]; uy = Y[2]; uz = Y[3]
            up2 = 1.0 + uy * uy + uz * uz
            gam = np.sqrt(up2 + ux * ux)
            kap = np.where(ux > 0.0, up2 / (gam + ux), gam - ux)
            pt = phi + ph0
            f = np.sin(pt)
            if not no_ramp:
                in_r = phi < wr
                if np.any(in_r):
                    f = np.where(in_r, 0.5 * (1.0 - np.cos(phi * iwr)), 1.0) * f
            E = a0 * f
            B = bp + E
            axc = B * uy
            ayc = kap * E - bp * ux
            asq = ayc * ayc + uy * uy * bp * (bp + 2.0 * E)
            np.maximum(asq, 0.0, out=asq)
            easq = eps * asq
            invg = 1.0 / gam
            dtp = (gam0 * gam - uz0 * uz) * invg
            out = np.empty_like(Y)
            out[0] = kap * invg
            out[1] = axc * invg
            out[2] = ayc * invg
            out[3] = 0.0
            out[4] = easq * invg
            out[5] = easq
            out[6] = dtp * easq
            out[7] = gam0 * dtp
            return out
    else:
        def rhs(Y, a0, bp, eps, uz0, gam0, ph0, wr, iwr, no_ramp):
            phi = Y[0]; ux = Y[1]; uy = Y[2]; uz = Y[3]
            up2 = 1.0 + uy * uy + uz * uz
            gam = np.sqrt(up2 + ux * ux)
            kap = np.where(ux > 0.0, up2 / (gam + ux), gam - ux)
            pt = phi + ph0
            f = np.sin(pt); df = np.cos(pt)
            if not no_ramp:
                in_r = phi < wr
                if np.any(in_r):
                    arg = phi * iwr
                    s = np.where(in_r, 0.5 * (1.0 - np.cos(arg)), 1.0)
                    ds = np.where(in_r, 0.5 * iwr * np.sin(arg), 0.0)
                    df = ds * f + s * df
                    f = s * f
            E = a0 * f; dE = a0 * df
            a0c = -E * uz; axc = bp * uy - E * uz; ayc = -bp * ux; azc = -E * kap
            asq = axc * axc + ayc * ayc + azc * azc - a0c * a0c
            np.maximum(asq, 0.0, out=asq)
            easq = eps * asq
            if rr:
                dux = axc + eps * (-kap * dE * uz + bp * ayc - E * azc) - easq * ux
                duy = ayc + eps * (-bp * axc) - easq * uy
                duz = azc + eps * (-dE * kap * kap + E * bp * uy) - easq * uz
            else:
                dux, duy, duz = axc, ayc, azc
            invg = 1.0 / gam
            dtp = (gam0 * gam - uz0 * uz) * invg
            out = np.empty_like(Y)
            out[0] = kap * invg
            out[1] = dux * invg
            out[2] = duy * invg
            out[3] = duz * invg
            out[4] = easq * invg
            out[5] = easq
            out[6] = dtp * easq
            out[7] = gam0 * dtp
            return out

    def diag_rates(Y, K, eps, uz0, gam0, cpf):
        g2 = 1.0 + Y[1] * Y[1] + Y[2] * Y[2] + Y[3] * Y[3]
        gam = np.sqrt(g2)
        gp_inst = gam0 * gam - uz0 * Y[3]
        gp2_rate = gp_inst * gp_inst * (gp_inst / gam)
        if track_ec:
            easq = K[5]
            ec_rate = easq * (ec_const * gam * cpf * np.sqrt(np.maximum(easq / eps, 0.0)))
        else:
            ec_rate = np.zeros_like(g2)
        return np.vstack((g2, gp2_rate, ec_rate))

    t = np.zeros(N, dtype=np.float64)
    h = np.full(N, h0, dtype=np.float64)
    active = np.arange(N)
    a0a, bpa, epsa, uz0a, gam0a, ph0a, wra, iwra, cpfa = (
        a0_all, bp_all, eps_all, uz0_all, gam0_all, phi0_all, wr_all, inv_wr_all, chi_pf_all
    )
    k1 = rhs(y, a0a, bpa, epsa, uz0a, gam0a, ph0a, wra, iwra, past_ramp)
    dr_prev = diag_rates(y, k1, epsa, uz0a, gam0a, cpfa)

    steps = 0
    while len(active) > 0 and steps < max_steps:
        steps += 1
        ta = t[active]; ha = h[active]; ya = y[:, active]
        if not past_ramp and np.all(ya[0] >= wra):
            past_ramp = True
        t_target = ckpt_times[active, cidx[active]]
        hit_ckpt = (ta + ha) >= t_target
        ha_step = np.where(hit_ckpt, t_target - ta, ha)

        k2 = rhs(ya + ha_step * (_A21 * k1), a0a, bpa, epsa, uz0a, gam0a, ph0a, wra, iwra, past_ramp)
        k3 = rhs(ya + ha_step * (_A31 * k1 + _A32 * k2), a0a, bpa, epsa, uz0a, gam0a, ph0a, wra, iwra, past_ramp)
        k4 = rhs(ya + ha_step * (_A41 * k1 + _A42 * k2 + _A43 * k3), a0a, bpa, epsa, uz0a, gam0a, ph0a, wra, iwra, past_ramp)
        k5 = rhs(ya + ha_step * (_A51 * k1 + _A52 * k2 + _A53 * k3 + _A54 * k4), a0a, bpa, epsa, uz0a, gam0a, ph0a, wra, iwra, past_ramp)
        k6 = rhs(ya + ha_step * (_A61 * k1 + _A62 * k2 + _A63 * k3 + _A64 * k4 + _A65 * k5), a0a, bpa, epsa, uz0a, gam0a, ph0a, wra, iwra, past_ramp)
        y_new = ya + ha_step * (_A71 * k1 + _A73 * k3 + _A74 * k4 + _A75 * k5 + _A76 * k6)
        k7 = rhs(y_new, a0a, bpa, epsa, uz0a, gam0a, ph0a, wra, iwra, past_ramp)

        err_vec = ha_step * (_E1 * k1 + _E3 * k3 + _E4 * k4 + _E5 * k5 + _E6 * k6 + _E7 * k7)
        scale = atol + rtol * np.maximum(np.abs(ya), np.abs(y_new))
        err2 = np.sum((err_vec / scale)**2, axis=0) * 0.125

        acc = err2 <= 1.0
        if np.any(acc):
            acc_glob = active[acc]
            t_new_acc = ta[acc] + ha_step[acc]
            t[acc_glob] = t_new_acc
            y[:, acc_glob] = y_new[:, acc]
            k1[:, acc] = k7[:, acc]

            dr_new = diag_rates(y_new[:, acc], k7[:, acc], epsa[acc], uz0a[acc], gam0a[acc], cpfa[acc])
            diag_acc[:, acc_glob] += 0.5 * ha_step[acc] * (dr_prev[:, acc] + dr_new)
            dr_prev[:, acc] = dr_new

            in_meas = t_new_acc >= t_first_meas[acc_glob]
            if np.any(in_meas):
                ig = acc_glob[in_meas]
                asq_now = k7[5, acc][in_meas] / epsa[acc][in_meas]
                asq_max_meas[ig] = np.maximum(asq_max_meas[ig], asq_now)

            hit_acc = hit_ckpt[acc]
            if np.any(hit_acc):
                for loc_j in np.where(hit_acc)[0]:
                    g = acc_glob[loc_j]
                    ci = cidx[g]
                    ckpts[ci, :8, g] = y[:, g]
                    ckpts[ci, 8:, g] = diag_acc[:, g]
                    cidx[g] = ci + 1

        factor = np.where(err2 == 0.0, 5.0, 0.9 * np.power(np.maximum(err2, 1e-32), -0.1))
        np.clip(factor, 0.2, 5.0, out=factor)
        h_next = np.where(acc & hit_ckpt, np.maximum(ha_step * factor, np.minimum(ha, ha * factor)), ha_step * factor)
        h_next = np.where(~acc, np.minimum(ha_step * np.clip(factor, 0.1, 0.5), 0.5 * ha_step), h_next)
        h[active] = h_next

        still = cidx[active] < n_ckpts[active]
        if not np.all(still):
            active = active[still]
            k1 = k1[:, still]
            dr_prev = dr_prev[:, still]
            a0a, bpa, epsa, uz0a, gam0a, ph0a, wra, iwra, cpfa = (
                a0_all[active], bp_all[active], eps_all[active], uz0_all[active],
                gam0_all[active], phi0_all[active], wr_all[active], inv_wr_all[active], chi_pf_all[active]
            )
            past_ramp = bool(np.all(y[0, active] >= wra)) if len(active) > 0 else True

    assert len(active) == 0, f"Batched DOPRI5 hit max_steps={max_steps} with {len(active)} active trajectories!"

    all_out = []
    for i, tk in enumerate(tasks):
        tmap = {float(v): idx for idx, v in enumerate(per_ckpts[i])}
        a0_i, eps_i, gam0_i, om_i = a0_all[i], eps_all[i], gam0_all[i], om_all[i]
        chi_max_i = float(chi_pf_all[i] * np.sqrt(asq_max_meas[i]))
        w_res = []
        for te, tm in tk['windows']:
            i0, i1 = tmap[float(te)], tmap[float(te + tm)]
            dphi = float(ckpts[i1, 0, i] - ckpts[i0, 0, i])
            dItau = float(ckpts[i1, 4, i] - ckpts[i0, 4, i])
            dIt = float(ckpts[i1, 5, i] - ckpts[i0, 5, i])
            dIt_p = float(ckpts[i1, 6, i] - ckpts[i0, 6, i])
            dTp = float(ckpts[i1, 7, i] - ckpts[i0, 7, i])
            dG2 = float(ckpts[i1, 8, i] - ckpts[i0, 8, i])
            dGp2 = float(ckpts[i1, 9, i] - ckpts[i0, 9, i])
            dEc = float(ckpts[i1, 10, i] - ckpts[i0, 10, i]) if track_ec else 0.0
            dtp_perp = dTp / gam0_i
            w_res.append({
                'win': (te, tm), 'uz0': float(uz0_all[i]), 'gam0': float(gam0_i),
                'uz_end': float(ckpts[i1, 3, i]), 'Itau_end': float(ckpts[i1, 4, i]),
                'dphi': dphi, 'Tp_end': float(ckpts[i1, 7, i]),
                'sig_eff_perp': 2.0 * dIt / (eps_i * a0_i**2 * dphi),
                'sig_eff_p': 2.0 * dIt_p / (gam0_i * eps_i * a0_i**2 * dphi),
                'sig_t_perp': 2.0 * (dIt / tm) / (eps_i * a0_i**2),
                'sig_t_p': 2.0 * dIt_p / (gam0_i * eps_i * a0_i**2 * dTp),
                'dT_dphi': tm / dphi,
                'dTp_dphi': dTp / dphi,
                'gam_rms': float(np.sqrt(max(dG2 / tm, 0.0))),
                'gam_p_rms': float(np.sqrt(max(dGp2 / max(dtp_perp, 1e-30), 0.0))),
                'chi_max': chi_max_i,
                'E_c_MeV': dEc / max(dIt, 1e-30) if track_ec else 0.0,
                't_cool_us': (1.0 / ((dItau / dphi) * om_i)) * 1e6 if dItau > 0.0 else np.inf,
            })
        all_out.append(w_res)
    return all_out, steps


def make_task(p, gamma_p, phi0, windows, uy0=0.0, w_r=4.0 * np.pi):
    st, ct = np.sin(p['theta_B']), np.cos(p['theta_B'])
    bp_v = np.sqrt(1.0 - 1.0 / (gamma_p * gamma_p)) if gamma_p > 1.0 else 0.0
    uz0 = gamma_p * (bp_v - ct) / st
    return {
        'a0': p['a0'], 'b_perp': p['b_perp'], 'eps': p['eps_perp'],
        'omega': p['omega'], 'omega_perp': p['omega_perp'],
        'uz0': uz0, 'uy0': uy0, 'phi0': float(phi0), 'windows': windows, 'w_r': w_r
    }


def make_kp_task(a0, wB_over_w_p, theta_B_p, nu_p_Hz, phi0, windows, w_r=0.0):
    """Build K_perp task for a particle starting at rest in K_p (Qu+2022/2026 setup)."""
    stp, ctp = np.sin(theta_B_p), np.cos(theta_B_p)
    omega_p = 2.0 * np.pi * nu_p_Hz
    omega_perp = omega_p * stp
    return {
        'a0': float(a0), 'b_perp': float(wB_over_w_p) / stp,
        'eps': tau_0 * omega_perp, 'omega': omega_p, 'omega_perp': omega_perp,
        'uz0': -ctp / stp, 'uy0': 0.0, 'phi0': float(phi0), 'windows': windows, 'w_r': w_r
    }


def doppler_and_thp(gp, th):
    bp_v = np.sqrt(1.0 - 1.0 / (gp * gp)) if gp > 1.0 else 0.0
    D = 1.0 / (gp * (1.0 - bp_v * np.cos(th)))
    stp = min(1.0, D * np.sin(th))
    return D, stp, np.arcsin(stp)


def main(phase_jitter=0.0):
    t_start = time.time()
    print("=" * 98)
    print("PC-000078 VERIFICATION SUITE (REVISION ROUND 2): COVARIANT LORENTZ-LANDAU-LIFSHITZ FRB ESCAPE")
    print("=" * 98)

    # -------------------------------------------------------------------------
    # CHECK 1: Exact Covariant Theorems (Theorems 1, 2a, 3)
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Exact Covariant Theorems (Theorems 1, 2a, and 3)")
    a0_t, b_lab_t, th_t, gp_t, eps_lab_t = 50.0, 4.0, 0.2, 30.0, 1e-6
    st_t, ct_t = np.sin(th_t), np.cos(th_t)
    bp_t = b_lab_t / st_t
    eps_p_t = eps_lab_t * st_t
    uz0_t = gp_t * (np.sqrt(1.0 - 1.0 / gp_t**2) - ct_t) / st_t
    gam0_t = np.sqrt(1.0 + uz0_t**2)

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

    s_lab_c = integrate_lab_xmode_phi(a0_t, b_lab_t, th_t, 1e-8, gp_t, n_ramp=3, n_flat=3, ramp_down=True, rr=True)
    s_kp_c = integrate_kperp_xmode_phi(a0_t, bp_t, 1e-8 * st_t, uz0_t, n_ramp=3, n_flat=3, ramp_down=True, rr=True)
    W_lab_c = s_lab_c.y[5, -1]
    kap_kc, uy_kc, uz_kc, _, It_kc, W_kc = s_kp_c.y[:, -1]
    gam_kc = (1.0 + uy_kc**2 + uz_kc**2 + kap_kc**2) / (2.0 * kap_kc)
    err_wave_exact = abs(W_lab_c - W_kc / st_t) / abs(W_lab_c)
    err_wave_closed = abs(W_lab_c - (It_kc + gam_kc - gam0_t) / st_t) / abs(W_lab_c)

    print(f"  Lab <-> K_perp Lorentz invariance: rel_err(u_z') = {err_frame_uz:.2e}, rel_err(I_tau) = {err_frame_Itau:.2e}")
    print(f"  Theorem 1 [u_z'=u_z0'*exp(-I_tau)]: u_z0'={uz0_t:.6f} -> u_z'={uz_k:.6f}, pred={uz_thm:.6f}, rel_err={err_thm_uz:.2e}")
    print(f"  Theorem 2a [W_lab=W_k/sin(th)=(I_t'+dgam')/sin(th)]: exact W_lab vs W_k/sin(th)={err_wave_exact:.2e}, "
          f"open(eps=1e-6)={err_wave_open:.2e}, closed(eps=1e-8)={err_wave_closed:.2e}")
    assert err_frame_uz < 1e-7 and err_frame_Itau < 1e-8
    assert err_thm_uz < 1e-10
    assert err_wave_exact < 5e-8 and err_wave_open < 1e-5 and err_wave_closed < 5e-8

    uz_iso = 10.0
    g0_iso = np.sqrt(1.0 + uz_iso**2)
    s3 = integrate_kperp_xmode_phi(50.0, 20.0, 1e-13, uz_iso, n_ramp=3, n_flat=2, ramp_down=False, rr=False)
    s2 = integrate_kperp_xmode_phi(50.0 / g0_iso, 20.0 / g0_iso, 1e-13, 0.0, n_ramp=3, n_flat=2, ramp_down=False, rr=False)
    err_iso_k = abs(s3.y[0, -1] / g0_iso - s2.y[0, -1]) / s2.y[0, -1]
    err_iso_It = abs(s3.y[4, -1] / (g0_iso**4 * s2.y[4, -1]) - 1.0)
    print(f"  Theorem 3 [RR-free 3D<->2D isomorphism]: rel_err(kappa/gam0')={err_iso_k:.2e}, rel_err(I_t/gam0'^4)={err_iso_It:.2e}")
    assert err_iso_k < 1e-7 and err_iso_It < 1e-7

    # -------------------------------------------------------------------------
    # CHECK 2: Closed-Form Sub-Critical Drift Formula (Direct Wave-Work Verification)
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Closed-Form Sub-Critical X-Mode Drift Formula: sigma_drift/sT = (omega_p/omega_B)^2 [F(eta) + u_z0'^2 G(eta)]")
    eta_tiny = 1e-3
    c_F2 = (F_drift(eta_tiny) - 1.0) / eta_tiny**2
    c_G2 = G_drift(eta_tiny) / eta_tiny**2
    print(f"  Taylor coefficients at eta=1e-3: F2={c_F2:.8f} (exact 4.50000000), G2={c_G2:.8f} (exact 0.12500000)")
    assert abs(c_F2 - 4.5) < 1e-4 and abs(c_G2 - 0.125) < 1e-4

    b_sub, eps_sub = 600.0, 1e-10
    print(f"  {'eta':>5s} {'uz0':>6s} {'b_til':>6s} | {'W_ext/lin':>11s} {'(It+dg)/lin':>11s} {'F+uz^2*G':>11s} {'err(W_ext)':>10s}")
    sub_tests = [(0.10, 0.0), (0.25, 0.0), (0.35, 0.0), (0.10, -3.0), (0.25, -3.0), (0.10, 5.0), (0.25, 5.0), (0.35, 5.0)]
    for eta_v, uz_v in sub_tests:
        g0_v = np.sqrt(1.0 + uz_v**2)
        bt_v = b_sub / g0_v
        sig_lin = 1.0 / (bt_v**2)
        a_v = eta_v * b_sub
        s2 = integrate_kperp_xmode_phi(a_v, b_sub, eps_sub, uz_v, n_ramp=2, n_flat=2, ramp_down=True, rr=True, rtol=1e-9, atol=1e-11)
        s1 = integrate_kperp_xmode_phi(a_v, b_sub, eps_sub, uz_v, n_ramp=2, n_flat=1, ramp_down=True, rr=True, rtol=1e-9, atol=1e-11)
        dW = s2.y[5, -1] - s1.y[5, -1]
        g2 = (1.0 + s2.y[1, -1]**2 + s2.y[2, -1]**2 + s2.y[0, -1]**2) / (2.0 * s2.y[0, -1])
        g1 = (1.0 + s1.y[1, -1]**2 + s1.y[2, -1]**2 + s1.y[0, -1]**2) / (2.0 * s1.y[0, -1])
        dE = (s2.y[4, -1] + g2 - g0_v) - (s1.y[4, -1] + g1 - g0_v)
        sig_W = 2.0 * dW / (eps_sub * a_v**2 * (2.0 * np.pi))
        sig_E = 2.0 * dE / (eps_sub * a_v**2 * (2.0 * np.pi))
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

    # =========================================================================
    # Execute Batched Vectorized Ensembles for CHECKs 4, 7, and 8
    # =========================================================================
    p_ref = magnetar_params(3.0e9, 1.0e42, B_star=1.0e15, nu_Hz=1.0e9, theta_B=0.1, P_sec=3.0)
    nph16 = 16
    nph12 = 12
    phs16 = np.linspace(0.0, 2.0 * np.pi, nph16, endpoint=False) + phase_jitter
    phs12 = np.linspace(0.0, 2.0 * np.pi, nph12, endpoint=False) + phase_jitter

    # --- Mega-Batch 1: All supercritical X-mode LL chaotic runs ---
    ll_tasks = []
    idx_map = {}

    def add_group(key, tk_list):
        i0 = len(ll_tasks)
        ll_tasks.extend(tk_list)
        idx_map[key] = (i0, len(ll_tasks))

    wins_ll = ((2000.0, 2000.0), (4000.0, 4000.0), (6000.0, 6000.0))
    gps_4 = [1.0, 10.0, 100.0, 1000.0, 3000.0]
    for gp in gps_4:
        add_group(('c4_ll', gp), [make_task(p_ref, gp, ph, wins_ll) for ph in phs16])

    multi_cfgs = [
        ('r=1.91e9, 1.0GHz, th=0.10', 1.91e9, 1.0e42, 1.0e9, 0.10),
        ('r=4.77e9, 1.0GHz, th=0.10', 4.77e9, 1.0e42, 1.0e9, 0.10),
        ('r=3.00e9, 1.0GHz, th=0.05', 3.00e9, 1.0e42, 1.0e9, 0.05),
        ('r=3.00e9, 1.0GHz, th=0.30', 3.00e9, 1.0e42, 1.0e9, 0.30),
        ('r=3.00e9, 0.4GHz, th=0.10', 3.00e9, 1.0e42, 0.4e9, 0.10),
        ('r=3.00e9, 1.4GHz, th=0.10', 3.00e9, 1.0e42, 1.4e9, 0.10),
    ]
    for lbl, r_cm, L_v, nu_v, th_v in multi_cfgs:
        pm = magnetar_params(r_cm, L_v, 1.0e15, nu_v, th_v, 3.0)
        w_m = ((2500.0, 1500.0),) if th_v >= 0.25 else ((4000.0, 4000.0),)
        for gp in [10.0, 1000.0]:
            add_group(('c7_multi', lbl, gp), [make_task(pm, gp, ph, w_m) for ph in phs12])

    p_qu191 = magnetar_params(1.91e9, 1.0e42, 1.0e15, 1.0e9, 0.10, 1.0)
    for gp in [100.0, 3000.0]:
        add_group(('c7_qu191_ll', gp), [make_task(p_qu191, gp, ph, ((4000.0, 4000.0),)) for ph in phs12])

    for L_v in [1.0e40, 1.0e41]:
        pL = magnetar_params(3.0e9, L_v, 1.0e15, 1.0e9, 0.10, 3.0)
        add_group(('c8_lad', L_v), [make_task(pL, 10.0, ph, ((4000.0, 6000.0),)) for ph in phs16])

    p_bi = magnetar_params(3.0e9, 4.10e39, B_star=1.0e15, nu_Hz=1.0e9, theta_B=0.1, P_sec=3.0)
    hot5_cfgs = [('gp=1', 1.0, 0.0), ('gp=300', 300.0, 0.0), ('gp=1000', 1000.0, 0.0), ('hot-seed(gp=10)', 10.0, 1500.0)]
    for lbl_h, gp_h, uy_h in hot5_cfgs:
        add_group(('c5_hot', lbl_h), [make_task(p_bi, gp_h, ph, ((4500.0, 4500.0),), uy0=uy_h) for ph in phs12])

    t_mb1 = time.time()
    ll_out, mb1_steps = run_hetero_batch_dopri5(ll_tasks, mode='X', rr=True, track_ec=True, rtol=1e-7, atol=1e-9)
    dt_mb1 = time.time() - t_mb1

    # Tolerance robustness check: gp=3000 at rtol=1e-8 (12 phases, T=(2000,4000))
    t_tol = time.time()
    tol_tasks = [make_task(p_ref, 3000.0, ph, ((2000.0, 4000.0),)) for ph in phs12]
    tol_out, _ = run_hetero_batch_dopri5(tol_tasks, mode='X', rr=True, track_ec=False, rtol=1e-8, atol=1e-10)
    dt_tol = time.time() - t_tol

    # --- Mega-Batch 2: All X-mode RR-free runs (CHECK 4b + Qu+2022 Fig. 2 + CHECK 7b baseline/local) ---
    norr_tasks = []
    norr_map = {}

    def add_norr(key, tk_list):
        i0 = len(norr_tasks)
        norr_tasks.extend(tk_list)
        norr_map[key] = (i0, len(norr_tasks))

    wins_no = ((1500.0, 1500.0), (4000.0, 4000.0), (10000.0, 10000.0))
    for gp in [10.0, 100.0, 1000.0, 3000.0]:
        add_norr(('c4_norr', gp), [make_task(p_ref, gp, ph, wins_no) for ph in phs16])

    # Local r=1.91e9 cm RR-free at gp=100, 1000, 3000 (finite window T=(4000,4000))
    for gp in [100.0, 1000.0, 3000.0]:
        add_norr(('qu191_norr', gp), [make_task(p_qu191, gp, ph, ((4000.0, 4000.0),)) for ph in phs12])

    # Batch 2b (rtol=1e-6): Qu+2022 Fig. 2 (1.41 ms) + Qu+2022 (0.16 ms) & Qu+2026 (1.0 ms) fixed-(a=1e4, wB'/w'=35) curves
    qu6_tasks = []
    qu6_map = {}

    def add_qu6(key, tk_list):
        i0 = len(qu6_tasks)
        qu6_tasks.extend(tk_list)
        qu6_map[key] = (i0, len(qu6_tasks))

    wins_qu_long = ((0.0, 10000.0), (10000.0, 20000.0), (30000.0, 58000.0))
    add_qu6('qu22_longer', [make_kp_task(1.0e4, 35.0, 0.1, 1.0e9, ph, wins_qu_long, w_r=0.0) for ph in phs16])

    # Fixed-(a=1e4, wB'/w'=35) lookup curve at theta_B=0.1 matched to Qu+2022 (t_p=10^6/omega'~0.16 ms)
    # and Qu+2026 (t_p=10^6/nu'=1.0 ms) in a single trajectory per phase:
    for gp, T_22, T_26 in [(100.0, 39140.0, 245900.0), (1000.0, 400.0, 2508.0), (3000.0, 44.4, 279.0)]:
        _, _, thp = doppler_and_thp(gp, 0.1)
        add_qu6(('qu_fixed', gp), [make_kp_task(1.0e4, 35.0, thp, 1.0e9, ph, ((0.0, T_22), (0.0, T_26)), w_r=0.0) for ph in phs12])

    t_mb2 = time.time()
    norr_out, mb2_steps = run_hetero_batch_dopri5(norr_tasks, mode='X', rr=False, track_ec=False, rtol=1e-7, atol=1e-9)
    qu6_out, ql_steps = run_hetero_batch_dopri5(qu6_tasks, mode='X', rr=False, track_ec=False, rtol=1e-6, atol=1e-8)
    dt_mb2 = time.time() - t_mb2

    def get_ll(key, wi=0):
        i0, i1 = idx_map[key]
        return [ll_out[k][wi] for k in range(i0, i1)]

    def get_norr(key, wi=0):
        if key in qu6_map:
            i0, i1 = qu6_map[key]
            return [qu6_out[k][wi] for k in range(i0, i1)]
        i0, i1 = norr_map[key]
        return [norr_out[k][wi] for k in range(i0, i1)]

    # -------------------------------------------------------------------------
    # CHECK 4: Supercritical LL Attractor, Dwell-Time Identity (Theorem 2b),
    #          16-Phase Statistical Stationarity, & RR-Free Finite-Window Growth Audit
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Supercritical LL Attractor, Dwell-Time Identity (Theorem 2b), 16-Phase Convergence & RR-Free Audit")
    print(f"  Reference point: r=3e9 cm, B*=1e15 G, L_iso=1e42 erg/s, nu=1 GHz, theta_B=0.1 rad")
    print(f"  B0={p_ref['B0']:.3e} G, E0={p_ref['E0']:.3e} G, eta={p_ref['eta']:.3f}, a0={p_ref['a0']:.1f}, b_perp={p_ref['b_perp']:.1f}, eps_perp={p_ref['eps_perp']:.3e}")
    print(f"  (Batched ensembles: LL {len(ll_tasks)} traj in {dt_mb1:.1f}s [{mb1_steps} steps]; "
          f"RR-free {len(norr_tasks)+len(qu6_tasks)} traj in {dt_mb2:.1f}s [{mb2_steps}+{ql_steps} steps]; tol check {dt_tol:.1f}s)")

    print("\n  [4a] Exact LL 16-phase ensemble across gamma_p in [1, 3000] at T=(6000, 6000) (mean +/- SEM):")
    print(f"  {'gam_p':>6s} {'gam0':>7s} | {'sig_eff/sT (mean+/-SEM)':>24s} {'sig_t^(p)/sT':>12s} {'dTp/dphi':>10s} {'(dTp/dp)/g0^2':>13s} | {'g_rms':>8s} {'tc(us)':>7s} {'max|uz|':>9s}")
    ll_eff_means, ll_eff_sems = [], []
    for gp in gps_4:
        ens = get_ll(('c4_ll', gp), wi=2)
        g0 = ens[0]['gam0']
        eff_m, eff_se = mean_sem([r['sig_eff_p'] for r in ens])
        tp_m, _ = mean_sem([r['sig_t_p'] for r in ens])
        dtp_m, _ = mean_sem([r['dTp_dphi'] for r in ens])
        gr_m, _ = mean_sem([r['gam_rms'] for r in ens])
        tc_m, _ = mean_sem([r['t_cool_us'] for r in ens])
        uz_max = max(abs(r['uz_end']) for r in ens)
        chi_max = max(r['chi_max'] for r in ens)
        ll_eff_means.append(eff_m)
        ll_eff_sems.append(eff_se)
        for r in ens:
            assert abs(r['sig_eff_p'] - r['sig_t_p'] * r['dTp_dphi']) / r['sig_eff_p'] < 1e-12
            assert abs(r['sig_eff_p'] - r['sig_eff_perp']) / r['sig_eff_p'] < 1e-6
        assert uz_max < 1e-12 and chi_max < 1e-2
        print(f"  {gp:6.0f} {g0:7.2f} | {eff_m:11.3e} +/- {eff_se:8.2e} {tp_m:12.3e} {dtp_m:10.2e} {dtp_m/(g0**2):13.4f} | {gr_m:8.0f} {tc_m:7.4f} {uz_max:9.2e}")

    grand_m = float(np.mean(ll_eff_means))
    ratio_gp = max(ll_eff_means) / min(ll_eff_means)
    max_z_gp = max(abs(m - grand_m) / max(se, 1e-30) for m, se in zip(ll_eff_means, ll_eff_sems))
    print(f"  -> LL gamma_p-independence (16 phases/pt): grand mean={grand_m:.3e} sT, max/min={ratio_gp:.3f} (max z vs mean = {max_z_gp:.2f} sigma)")
    assert ratio_gp < 1.25 and max_z_gp < 4.5

    m_tol7, se_tol7 = mean_sem([r['sig_eff_p'] for r in get_ll(('c4_ll', 3000.0), wi=2)])
    m_tol8, se_tol8 = mean_sem([r[0]['sig_eff_p'] for r in tol_out])
    z_tol = abs(m_tol7 - m_tol8) / np.sqrt(se_tol7**2 + se_tol8**2)
    print(f"  -> Tolerance robustness (gp=3000): rtol=1e-7 [T=(6000,6000)]: {m_tol7:.3e}+/-{se_tol7:.2e} vs rtol=1e-8 [T=(2000,4000)]: {m_tol8:.3e}+/-{se_tol8:.2e} (diff={z_tol:.2f} sigma)")
    assert z_tol < 4.0

    print("\n  [4b] Window-to-Window Stationarity (16-phase LL) vs. Finite-Window Growth Audit (16-phase RR-free):")
    for gp in [1000.0, 3000.0]:
        print(f"    gam_p={gp:.0f} WITH EXACT LL RR (16 phases, stationary across T=(2000,2000) -> (4000,4000) -> (6000,6000)):")
        wm, wse = [], []
        for wi, w in enumerate(wins_ll):
            ens = get_ll(('c4_ll', gp), wi=wi)
            s = [r['sig_eff_p'] for r in ens]
            g = [r['gam_rms'] for r in ens]
            m, se = mean_sem(s)
            gm, gse = mean_sem(g)
            wm.append(m); wse.append(se)
            print(f"      T={str(w):>16s} | sig_eff={m:.3e}+/-{se:.2e} (SEM {100*se/m:4.1f}%, min/max={min(s):.2e}/{max(s):.2e}) | g_rms={gm:.0f}+/-{gse:.0f}")
        z_max_w = max(abs(wm[a] - wm[b]) / np.sqrt(wse[a]**2 + wse[b]**2) for a in range(3) for b in range(a + 1, 3))
        print(f"      -> window consistency: max/min={max(wm)/min(wm):.3f}, max pairwise diff={z_max_w:.2f} sigma")
        assert max(wm) / min(wm) < 1.25 and z_max_w < 4.5

    print("    RR-FREE FINITE-WINDOW AUDIT at reference point (16 phases; tested windows T=(1500,1500) -> (4000,4000) -> (10000,10000)):")
    for gp in [10.0, 1000.0, 3000.0]:
        nm_eff, nse_eff, nm_g, nse_g = [], [], [], []
        print(f"      gam_p={gp:.0f} WITHOUT RR:")
        for wi, w in enumerate(wins_no):
            ens = get_norr(('c4_norr', gp), wi=wi)
            for r in ens:
                assert abs(r['sig_eff_p'] - r['sig_t_p'] * r['dTp_dphi']) / r['sig_eff_p'] < 1e-12
            s = [r['sig_eff_p'] for r in ens]
            tp = [r['sig_t_p'] for r in ens]
            g = [r['gam_rms'] for r in ens]
            m, se = mean_sem(s); tpm, _ = mean_sem(tp); gm, gse = mean_sem(g)
            nm_eff.append(m); nse_eff.append(se); nm_g.append(gm); nse_g.append(gse)
            print(f"        T={str(w):>16s} | sig_eff={m:.3e}+/-{se:.2e} (med={np.median(s):.2e}, min/max={min(s):.2e}/{max(s):.2e}) | "
                  f"sig_t_p={tpm:.2e} | g_rms={gm:.0f}+/-{gse:.0f}")
            ll_ref = get_ll(('c4_ll', gp), wi=2)
            assert np.mean([r['sig_eff_p'] for r in ll_ref]) < m
            assert np.mean([r['sig_t_p'] for r in ll_ref]) < tpm
        z_g = (nm_g[-1] - nm_g[0]) / np.sqrt(nse_g[-1]**2 + nse_g[0]**2)
        z_s = (nm_eff[-1] - nm_eff[0]) / np.sqrt(nse_eff[-1]**2 + nse_eff[0]**2)
        print(f"        -> W3/W1 growth: g_rms x{nm_g[-1]/nm_g[0]:.2f} (+{z_g:.1f} sigma), sig_eff x{nm_eff[-1]/nm_eff[0]:.2f} (+{z_s:.1f} sigma) [t^(3/7) ref: x{(15000/2250)**(3/7):.2f}, t^(6/7): x{(15000/2250)**(6/7):.2f}]")
        assert nm_g[-1] > 1.4 * nm_g[0] and z_g > 2.5 and nm_eff[-1] > 1.8 * nm_eff[0] and z_s > 2.0

    print("\n    QU, KUMAR & ZHANG (2022) FIG. 2 PARAMETER POINT (a=1e4, th_B'=0.1, w_B'/w'=35, X-mode, RR-free, 16 phases):")
    qu_g_m, qu_g_se, qu_s_m, qu_s_se = [], [], [], []
    for wi, w in enumerate(wins_qu_long):
        ens = get_norr('qu22_longer', wi=wi)
        gp_r = [r['gam_p_rms'] for r in ens]
        stp_r = [r['sig_t_p'] for r in ens]
        seff_r = [r['sig_eff_p'] for r in ens]
        dtp_r = [r['dTp_dphi'] for r in ens]
        tp_end_ms = np.mean([r['Tp_end'] for r in ens]) / (2.0 * np.pi * 1.0e9) * 1.0e3
        gm, gse = mean_sem(gp_r); sm, sse = mean_sem(stp_r); em, _ = mean_sem(seff_r)
        qu_g_m.append(gm); qu_g_se.append(gse); qu_s_m.append(sm); qu_s_se.append(sse)
        print(f"      T_perp={str(w):>18s} (t_p_end={tp_end_ms:4.2f} ms) | gam_p_rms={gm:.3e}+/-{gse:.2e} "
              f"| sig_t_p={sm:.3e}+/-{sse:.2e} | sig_eff={em:.2e} | dTp/dp={np.mean(dtp_r):.1f}")
    z_qu_g = (qu_g_m[-1] - qu_g_m[0]) / np.sqrt(qu_g_se[-1]**2 + qu_g_se[0]**2)
    z_qu_s = (qu_s_m[-1] - qu_s_m[0]) / np.sqrt(qu_s_se[-1]**2 + qu_s_se[0]**2)
    print(f"      -> 1.41 ms vs 0.16 ms ensemble growth: gam_p_rms x{qu_g_m[-1]/qu_g_m[0]:.2f} (+{z_qu_g:.1f} sigma), "
          f"sig_t_p x{qu_s_m[-1]/qu_s_m[0]:.2f} (+{z_qu_s:.1f} sigma) [t^(3/7) ref: x{(0.95/0.08)**(3/7):.2f}]")
    assert qu_g_m[-1] > 1.6 * qu_g_m[0] and z_qu_g > 3.0 and qu_s_m[-1] > 2.5 * qu_s_m[0]

    # -------------------------------------------------------------------------
    # CHECK 5: Real-CGS Sub-Critical Two-Sided gamma_p Corridor & >10^14x Radiative Bistability
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Real-CGS Sub-Critical Two-Sided gamma_p Corridor & >10^14x Radiative Bistability (12 phases/hot branch)")
    print(f"  r=3e9 cm, B*=1e15 G, L_iso=4.10e39 erg/s, nu=1 GHz, theta_B=0.1 rad -> eta={p_bi['eta']:.4f} < 0.5")
    cold_res = {}
    for gp_c, Teq_c, Tm_c in [(10.0, 20.0, 20.0), (50.0, 25.0, 25.0)]:
        rc = run_mode_dop853(p_bi, gp_c, 'X', ((Teq_c, Tm_c),), rr=True)[0]
        g0_c = rc['gam0']
        bt_c = p_bi['b_perp'] / g0_c
        assert rc['Itau_end'] < 1e-4 and rc['gam_rms'] < 2.0 * g0_c
        sig_c = (1.0 / bt_c**2) * (F_drift(p_bi['eta']) + rc['uz0']**2 * G_drift(p_bi['eta']))
        cold_res[gp_c] = (rc, bt_c, S_WKB(p_bi['eta'], bt_c), sig_c)
    sig_cold_opt = cold_res[10.0][3]

    print(f"  (48-trajectory sub-critical hot-branch ensemble T=(4500,4500) evaluated in LL mega-batch)")
    print(f"  {'Case':>15s} {'uz0':>6s} {'b_til':>6s} {'S_WKB':>6s} | {'Branch':>10s} {'sig_eff/sT (mean+/-SEM)':>24s} {'min/max':>17s} {'g_rms':>7s} {'hot':>5s}")

    hot5_means = {}
    st0, ct0 = np.sin(0.1), np.cos(0.1)

    def print_hot5(idx_cfg):
        lbl, gp_h, _ = hot5_cfgs[idx_cfg]
        ens = get_ll(('c5_hot', lbl), wi=0)
        s = [r['sig_eff_p'] for r in ens]
        g = [r['gam_rms'] for r in ens]
        m, se = mean_sem(s); gm, _ = mean_sem(g)
        bp_v = np.sqrt(1.0 - 1.0 / gp_h**2) if gp_h > 1.0 else 0.0
        uz0_v = gp_h * (bp_v - ct0) / st0
        g0_v = np.sqrt(1.0 + uz0_v**2)
        bt_v = p_bi['b_perp'] / g0_v
        sw_v = S_WKB(p_bi['eta'], bt_v)
        n_hot = sum(1 for v in s if v > 1e8)
        hot5_means[lbl] = (m, se, n_hot)
        print(f"  {lbl:>15s} {uz0_v:6.2f} {bt_v:6.1f} {sw_v:6.2f} | {'HOT chaos':>10s} {m:11.3e} +/- {se:8.2e} {min(s):8.2e}/{max(s):8.2e} {gm:7.0f} {n_hot:2d}/12")
        assert n_hot == nph12 and m > 1e9 and gm > 10000.0

    print_hot5(0)
    for gp_c in [10.0, 50.0]:
        rc, bt_c, sw_c, sig_c = cold_res[gp_c]
        print(f"  {f'gp={int(gp_c)}':>15s} {rc['uz0']:6.2f} {bt_c:6.1f} {sw_c:6.2f} | {'cold drift':>10s} {sig_c:11.3e} (analytic)   {'---':>17s} {rc['gam_rms']:7.1f}  0/12")
    print_hot5(1)
    print_hot5(2)
    print_hot5(3)

    jump_low = hot5_means['gp=1'][0] / sig_cold_opt
    jump_hi = hot5_means['gp=1000'][0] / sig_cold_opt
    jump_bi = hot5_means['hot-seed(gp=10)'][0] / sig_cold_opt
    print(f"  Two-sided jumps vs cold gp=10 ({sig_cold_opt:.3e} sT): low-gp (gp=1): {jump_low:.2e}x; "
          f"high-gp (gp=1000): {jump_hi:.2e}x; hot-seed bistability: {jump_bi:.2e}x")
    assert jump_low > 1e14 and jump_hi > 1e14 and jump_bi > 1e14

    # -------------------------------------------------------------------------
    # CHECK 6: Real-CGS O-Mode Ponderomotive Breakout & Mode Filtering
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] Real-CGS O-Mode Ponderomotive Breakout (zeta_O = a0^2/b_perp > 1) & X/O Mode Filtering")
    print(f"  {'L_iso':>8s} {'eta':>6s} {'a0':>7s} {'zeta_O':>8s} | {'sig_X/sT':>10s} {'sig_O/sT (mean+/-SEM)':>24s} {'O/X':>9s} {'Status / Regime'}")

    o_low_cfgs = [
        (1.0e37, 80.0, 80.0, [0.0], "1D parallel (converged)"),
        (1.0e38, 120.0, 120.0, [0.0, 1.3], "breakout zeta_O>1 (conv.)"),
    ]
    for L_oc, Teq, Tm, phs_o, label in o_low_cfgs:
        pO = magnetar_params(3.0e9, L_oc, 1.0e15, 1.0e9, 0.1, 3.0)
        zeta_O = pO['a0']**2 / pO['b_perp']
        outs = [run_mode_dop853(pO, 10.0, 'O', ((Teq, Tm),), rr=True, phi0=float(ph))[0] for ph in phs_o]
        s_o = [o['sig_eff_p'] for o in outs]
        m_o, se_o = mean_sem(s_o)
        sigX = (1.0 / pO['b_perp']**2) * F_drift(pO['eta'])
        sem_str = f"{m_o:10.3e} +/- {se_o:8.2e}" if len(s_o) > 1 else f"{m_o:10.3e} (1-ph)    "
        print(f"  {L_oc:8.2e} {pO['eta']:6.3f} {pO['a0']:7.1f} {zeta_O:8.1f} | {sigX:10.3e} {sem_str:>24s} {m_o/sigX:9.2e} {label}")

    t_c6 = time.time()
    pO_bi = magnetar_params(3.0e9, 4.10e39, 1.0e15, 1.0e9, 0.1, 3.0)
    o_batch_tasks = (
        [make_task(pO_bi, 10.0, ph, ((6000.0, 6000.0),)) for ph in phs12]
        + [make_task(p_ref, 10.0, ph, ((2500.0, 2500.0),)) for ph in phs16]
    )
    o_batch_out, _ = run_hetero_batch_dopri5(o_batch_tasks, mode='O', rr=True, track_ec=False, rtol=1e-7, atol=1e-9)
    dt_c6 = time.time() - t_c6
    o39_out = [o_batch_out[k][0] for k in range(nph12)]
    o42_out = [o_batch_out[k][0] for k in range(nph12, nph12 + nph16)]

    m_o39, se_o39 = mean_sem([o['sig_eff_p'] for o in o39_out])
    sigX_39 = (1.0 / pO_bi['b_perp']**2) * F_drift(pO_bi['eta'])
    zeta_O39 = pO_bi['a0']**2 / pO_bi['b_perp']
    itau_39 = float(np.mean([o['Itau_end'] for o in o39_out]))
    print(f"  {4.10e39:8.2e} {pO_bi['eta']:6.3f} {pO_bi['a0']:7.1f} {zeta_O39:8.1f} | {sigX_39:10.3e} {m_o39:10.3e} +/- {se_o39:8.2e} {m_o39/sigX_39:9.2e} sub-crit O-heating (12-ph transient) [Itau={itau_39:.2f}]")
    assert m_o39 / sigX_39 > 5e11

    s_o42 = np.array([o['sig_eff_p'] for o in o42_out])
    m_o42, se_o42 = mean_sem(s_o42)
    sigX_42, _ = mean_sem([r['sig_eff_p'] for r in get_ll(('c4_ll', 10.0), wi=2)])
    low_br = s_o42[s_o42 < 1.0e8]
    hi_br = s_o42[s_o42 >= 1.0e8]
    zeta_O42 = p_ref['a0']**2 / p_ref['b_perp']
    print(f"  {1.0e42:8.2e} {p_ref['eta']:6.3f} {p_ref['a0']:7.1f} {zeta_O42:8.1f} | {sigX_42:10.3e} {m_o42:10.3e} +/- {se_o42:8.2e} {m_o42/sigX_42:9.2e} supercrit 16-ph (< X-mode) [batch {dt_c6:.1f}s]")
    print(f"    -> O-mode L=1e42 bimodal decomposition (16 ph, min/max={s_o42.min():.2e}/{s_o42.max():.2e}): "
          f"low limit-cycle branch (<1e8): {len(low_br)}/16 (median {np.median(low_br):.3e} sT); "
          f"hot/transient branch (>=1e8): {len(hi_br)}/16" + (f" (mean {np.mean(hi_br):.3e} sT)" if len(hi_br) > 0 else ""))
    assert m_o42 > 2.0e7 and m_o42 < sigX_42 and s_o42.max() < sigX_42

    # -------------------------------------------------------------------------
    # CHECK 7: Multi-(r, nu, theta_B) Verification & Exact Step-by-Step Optical-Depth
    #          Ablation at Qu, Kumar & Zhang (2022) and Qu & Kumar (2026) Parameters
    # -------------------------------------------------------------------------
    print("\n[CHECK 7] Multi-(r, nu, theta_B) gamma_p-Invariance & Step-by-Step Qu+2022 / Qu+2026 Optical-Depth Ablation")
    print("\n  [7a] Multi-radius, multi-angle, multi-frequency verification of gamma_p-collapse (12 phases each, L=1e42, B*=1e15):")
    print(f"  {'Configuration':>26s} {'eta':>6s} | {'gp=10 sig_eff/sT':>21s} | {'gp=1000 sig_eff/sT':>21s} | {'dTp/dp(1000)':>12s} {'diff(sig)':>9s}")
    for lbl, r_cm, L_v, nu_v, th_v in multi_cfgs:
        pm = magnetar_params(r_cm, L_v, 1.0e15, nu_v, th_v, 3.0)
        e10 = get_ll(('c7_multi', lbl, 10.0), wi=0)
        e1k = get_ll(('c7_multi', lbl, 1000.0), wi=0)
        m10, se10 = mean_sem([r['sig_eff_p'] for r in e10])
        m1k, se1k = mean_sem([r['sig_eff_p'] for r in e1k])
        dtp1k = float(np.mean([r['dTp_dphi'] for r in e1k]))
        z_d = abs(m10 - m1k) / max(np.sqrt(se10**2 + se1k**2), 1e-30)
        for r in e10 + e1k:
            assert abs(r['sig_eff_p'] - r['sig_t_p'] * r['dTp_dphi']) / r['sig_eff_p'] < 1e-12
        print(f"  {lbl:>26s} {pm['eta']:6.2f} | {m10:10.3e}+/-{se10:7.1e} | {m1k:10.3e}+/-{se1k:7.1e} | {dtp1k:12.2e} {z_d:6.2f}sig")
        assert abs(m10 - m1k) / max(m10, m1k) < 0.30 or z_d < 3.5

    K_BW_syn, syn_norm = build_synchrotron_BW_kernel()

    print("\n  [7b] Step-by-Step Optical-Depth Ablation at Qu+2022 (P=1 s, R=1.91e9 cm, t_p=0.16 ms) & Qu+2026 (P=3 s, R=1.91e9 & 3.0e9 cm, t_p=1.0 ms):")
    print("       Parameters: B*=1e15 G, L_iso=1e42 erg/s, nu=1 GHz, theta_B=0.1 rad, T_FRB=1 ms, bare GJ density xi=1 (scale linearly with xi).")
    print("       Steps: (0) Qu+2022/2026 fixed (a=1e4,wB'/w'=35) at matched t_p (0.16 ms / 1.0 ms); (1) single (1-b cos) [Qu+2026 recipe];")
    print("              (2) local (a0,b_perp) RR-free [T=(4000,4000) transient]; (3) full covariant LL using sig_t^(p) [no dwell time];")
    print("              (4) full covariant LL with dwell time sig_eff [full pulse]; (5) + finite crossing-time cap f_cross [tau_dir^exp].")

    th_q = 0.1
    st_q, ct_q = np.sin(th_q), np.cos(th_q)
    T_frb = 1.0e-3
    qu22_fixed_sig, qu26_fixed_sig = {}, {}
    for gp in [100.0, 1000.0, 3000.0]:
        qu22_fixed_sig[gp] = mean_sem([r['sig_t_p'] for r in get_norr(('qu_fixed', gp), wi=0)])
        qu26_fixed_sig[gp] = mean_sem([r['sig_t_p'] for r in get_norr(('qu_fixed', gp), wi=1)])

    for r_lbl, r_cm, P_sec, is_qu22 in [
        ("Qu+2022 Fig. 9 (P=1 s, r=1.91e9 cm, t_p=0.16 ms)", 1.91e9, 1.0, True),
        ("Qu+2026 Fig. 8 (P=3 s, r=1.91e9 cm, t_p=1.0 ms)", 1.91e9, 3.0, False),
        ("Qu+2026 outer  (P=3 s, r=3.00e9 cm, t_p=1.0 ms)", 3.00e9, 3.0, False),
    ]:
        pq = magnetar_params(r_cm, 1.0e42, 1.0e15, 1.0e9, th_q, P_sec)
        print(f"\n    {r_lbl} (n_GJ={pq['n_GJ']:.2e} cm^-3, eta={pq['eta']:.2f}, a0={pq['a0']:.0f}, b_perp={pq['b_perp']:.0f}):")
        print(f"    {'gp':>5s} | {'(0)Qu22/26':>10s} {'(1)1-bc':>10s} {'(2)loc_noRR*':>12s} {'(3)LL_tp':>10s} {'(4)LL_eff':>10s} {'(5)+f_cr':>10s} | {'f_cr':>5s} {'(5)/(0)':>9s} {'tau(xi=1e4)':>11s} {'M_av^exp':>8s}")
        for gp in [100.0, 1000.0, 3000.0]:
            bp_v = np.sqrt(1.0 - 1.0 / (gp * gp))
            ombc = 1.0 - bp_v * ct_q
            sig_qu_m, _ = qu22_fixed_sig[gp] if is_qu22 else qu26_fixed_sig[gp]

            if abs(r_cm - 1.91e9) < 1e7:
                ens_ll = get_ll(('c7_multi', 'r=1.91e9, 1.0GHz, th=0.10', 1000.0), wi=0) if gp == 1000.0 else get_ll(('c7_qu191_ll', gp), wi=0)
                ens_no = get_norr(('qu191_norr', gp), wi=0)
            else:
                ens_ll = get_ll(('c4_ll', gp), wi=2)
                ens_no = get_norr(('c4_norr', gp), wi=1)

            sig_ll_tp = float(np.mean([r['sig_t_p'] for r in ens_ll]))
            sig_ll_eff = float(np.mean([r['sig_eff_p'] for r in ens_ll]))
            dT_dp_ll = float(np.mean([r['dT_dphi'] for r in ens_ll]))
            ec_ll = float(np.mean([r['E_c_MeV'] for r in ens_ll]))
            f_cr = min(1.0, (r_cm / c) / (dT_dp_ll * T_frb / (st_q**2)))

            if is_qu22:
                tau0 = pq['n_GJ'] * (sig_qu_m * sigma_T) * (ombc**2 / ct_q) * r_cm
                tau1 = pq['n_GJ'] * (sig_qu_m * sigma_T) * ombc * r_cm
            else:
                tau0 = pq['n_GJ'] * (sig_qu_m * sigma_T) * ombc * r_cm
                tau1 = tau0

            sig_loc_no_tp = float(np.mean([r['sig_t_p'] for r in ens_no]))
            tau2 = pq['n_GJ'] * (sig_loc_no_tp * sigma_T) * ombc * r_cm
            tau3 = pq['n_GJ'] * (sig_ll_tp * sigma_T) * ombc * r_cm
            tau4 = pq['n_GJ'] * (sig_ll_eff * sigma_T) * ombc * r_cm
            tau5 = tau4 * f_cr

            F_lab = 1.0e42 * T_frb / (4.0 * np.pi * r_cm**2)
            dE_p = (sig_ll_eff * sigma_T) * F_lab * st_q
            n_p = pq['n_GJ'] * ombc / st_q
            dx_p = min(c * T_frb / st_q, r_cm)
            G_M1 = 0.5 * n_p * sigma_T * dx_p * ((dE_p / (ec_ll * MeV_erg))**2) * K_BW_syn(ec_ll)
            M_av_exp = (1.0 / G_M1) / (f_cr**2) if G_M1 > 0 else np.inf

            print(f"    {gp:5.0f} | {tau0:10.2e} {tau1:10.2e} {tau2:12.2e} {tau3:10.2e} {tau4:10.2e} {tau5:10.2e} | "
                  f"{f_cr:5.3f} {tau5/tau0:9.2e} {tau5*1e4:11.2e} {M_av_exp:8.2e}")
            assert tau3 < tau4 and M_av_exp < 1.0
            if is_qu22 or gp >= 1000.0:
                assert tau5 > tau0
            else:
                assert tau5 < tau0

    # -------------------------------------------------------------------------
    # CHECK 8: Ensemble-Averaged Luminosity Ladder (1e40-1e45), Surfing Reversal,
    #          Finite-Expansion Cap, Pair-Avalanche Ceiling & FRB Benchmarks
    # -------------------------------------------------------------------------
    print("\n[CHECK 8] Ensemble-Averaged Luminosity Ladder (16-ph chaotic; 2-ph limit cycle), Surfing Reversal & FRB Benchmarks")
    print(f"  Synchrotron spectrum normalization check: {syn_norm:.6f} (exact: 1.000000)")
    print(f"  K_BW_syn(0.5 MeV)={K_BW_syn(0.5):.4e}, K_BW_syn(10 MeV)={K_BW_syn(10.0):.4e}, K_BW_syn(5000 MeV)={K_BW_syn(5000.0):.4e}")
    assert K_BW_syn(10.0) > 0.5 and K_BW_syn(5000.0) > 0.03

    print(f"\n  r=3e9 cm, B*=1e15 G, P=3 s, nu=1 GHz, theta_B=0.1 rad, T_FRB=1 ms (gam_p -> inf floor):")
    print(f"  {'L_iso':>8s} {'eta':>6s} | {'sig_t/sT':>9s} {'sig_eff/sT (mean+/-SEM)':>24s} {'dT/dp':>6s} {'f_cr':>5s} | "
          f"{'g_rms':>9s} {'Ec(MeV)':>7s} {'tc(us)':>7s} | {'M_dir':>7s} {'M_av':>7s} {'M_av^exp':>8s}")

    ladder = {}
    r_cm = 3.0e9
    st_ref = np.sin(0.1)
    flux_floor = 1.0 - np.cos(0.1)

    for L in [1.0e40, 1.0e41, 1.0e42, 1.0e43, 1.0e44, 1.0e45]:
        p = magnetar_params(r_cm, L, 1.0e15, 1.0e9, 0.1, 3.0)
        if L in (1.0e40, 1.0e41):
            outs = get_ll(('c8_lad', L), wi=0)
        elif L == 1.0e42:
            outs = get_ll(('c4_ll', 10.0), wi=2)
        else:
            Teq, Tm = {1e43: (1500.0, 1500.0), 1e44: (4000.0, 4000.0), 1e45: (6000.0, 6000.0)}[L]
            outs = [run_mode_dop853(p, 10.0, 'X', ((Teq, Tm),), rr=True, phi0=ph)[0] for ph in [0.0, 1.3]]

        st_m, _ = mean_sem([o['sig_t_perp'] for o in outs])
        sp_m, sp_se = mean_sem([o['sig_eff_p'] for o in outs])
        dt_m, _ = mean_sem([o['dT_dphi'] for o in outs])
        gr_m, _ = mean_sem([o['gam_rms'] for o in outs])
        ec_m, _ = mean_sem([o['E_c_MeV'] for o in outs])
        tc_m, _ = mean_sem([o['t_cool_us'] for o in outs])
        chi_m = max(o['chi_max'] for o in outs)
        assert chi_m < 0.05, f"Classical LL breakdown check: chi_max={chi_m}"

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
        ladder[L] = (st_m, sp_m, sp_se, dt_m, f_cross, M_dir, G_syn_M1, M_aval, M_aval_exp, ec_m)
        se_str = f"{sp_m:10.2e} +/- {sp_se:7.1e}" if L <= 1e42 else f"{sp_m:10.2e} (lim.cyc) "
        print(f"  {L:8.1e} {p['eta']:6.2f} | {st_m:9.2e} {se_str:>24s} {dt_m:6.2f} {f_cross:5.3f} | "
              f"{gr_m:9.1f} {ec_m:7.2f} {tc_m:7.4f} | {M_dir:7.1e} {M_aval:7.1e} {M_aval_exp:8.1e}")

    assert ladder[1e45][3] > 100.0 and ladder[1e45][1] > 40.0 * ladder[1e43][1]
    assert ladder[1e42][8] < 1.0 and ladder[1e43][8] < 0.02 and ladder[1e44][8] < 1.0

    # Benchmark 1: SGR 1935+2154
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

    # Benchmark 2: FRB 20221022A (Mckinven+2025: L=1.05e41 erg/s, W=2.5 ms; Nimmo+2025: R_obs <= 3e9 cm)
    p_221022 = magnetar_params(3.0e9, 1.05e41, 1.0e15, 1.0e9, 0.1, 3.0)
    th_req_221022 = np.arcsin(p_221022['B0'] / (2.0 * p_221022['E0']))
    P_req_221022 = ((2.0 * np.pi)**4 * (1e15)**2 * (R_star**6) / (8.0 * c**3 * 1.05e41 * st_ref**2))**0.25
    _, sp_41, _, dt_41, _, _, _, _, _, ec_41 = ladder[1e41]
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

    # Exact Light-Cylinder Sub-Critical Ceiling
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

    print("\n" + "=" * 98)
    print(f"ALL ASSERTIONS PASSED IN {time.time() - t_start:.2f} s.")
    print("=" * 98)


if __name__ == '__main__':
    main()
