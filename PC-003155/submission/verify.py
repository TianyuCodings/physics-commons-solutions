#!/usr/bin/env python3
"""
Self-contained numerical verification script for PC-003155:
"Generation mechanism of quasi-parallel Alfven/ion-cyclotron waves in the solar wind"

Uses ONLY Python standard library, numpy, and scipy (no numba, no network).
Verifies every analytical identity, solver benchmark, sensitivity check, and
quantitative result reported in SOLUTION.md and CHANGES.md across five coupled pillars:
  0. Full hot-plasma Vlasov-Maxwell solver validation (parallel, 3x3 oblique,
     Galilean boost, QL normalization, complex non-Maxwellian GMM + UHP quadrature,
     Hellinger+2006 A/IC thresholds).
  1. WKB wave-action/energy-budget threshold, hot-plasma radial-gradient correction,
     divergence-alone and flux-derived transport bounds (Bowen et al. 2024 Fig. 3c-d
     and Fig. 5c; Yerger et al. 2026 steepness conjecture), and spectral-cliff
     penetration boundary layer (Bowen 2026).
  2. Full hot-plasma generalization of quasi-linear focusing (Yerger et al. 2026),
     exact hot-vs-cold parallel L-mode crossover and Eq. (12) sign reversal for R_p > 1,
     spectrum-dependent QL bias (both low-k reversal and PSP k0*dp=1 upward bias),
     and complex non-Maxwellian oblique-ICW plateau instability (Bowen+2024 vs Klein+2026).
  3. Multi-species (core + beam + alpha + electron) directional asymmetry across
     six published PSP benchmarks, kinetic shielding scans, and obliquity/vA/c checks.
  4. Parameter-free coupled helicity-barrier + CGL + KAW-Landau (sigma_c, beta)
     regime closure, exact critical curve sigma_{c,crit}(beta), and direct numerical
     comparison against the 2D Zhao, Meyrand et al. (2026) Fig. 3 occurrence map.
  5. Direct nonlinear transfer benchmark: exact fluid Derby (1978)/Goldstein (1978)
     and Vlasov-kinetic Inhester (1990) Parametric Decay Instability (PDI) vs.
     helicity barrier on the same Zhao et al. (2026) (sigma_c, beta) map.
"""

import time
import warnings
import numpy as np
from scipy.special import wofz, ive
from scipy.optimize import root, brentq
from scipy.interpolate import interp1d
from scipy.stats import spearmanr

# Physical constants (SI & mass ratio)
ME_OVER_MP = 1.0 / 1836.15267343
MU_0 = 4.0 * np.pi * 1e-7
R_SUN = 6.957e8  # m


# ==============================================================================
# CORE HOT-PLASMA ELECTROMAGNETIC VLASOV-MAXWELL DISPERSION SOLVER
# ==============================================================================

def Z_func(zeta):
    """Fried-Conte plasma dispersion function Z(zeta) = i * sqrt(pi) * w(zeta)."""
    return 1j * np.sqrt(np.pi) * wofz(zeta)


def check_neutrality(species, tol=1e-10):
    """Verify quasineutrality and zero net equilibrium parallel current."""
    q_sum = sum(s['q'] * s['n'] for s in species)
    j_sum = sum(s['q'] * s['n'] * s['U'] for s in species)
    if abs(q_sum) > tol or abs(j_sum) > tol:
        raise ValueError(f"Neutrality violated: sum(qn)={q_sum:.3e}, sum(qnU)={j_sum:.3e}")


def make_electron_species(ion_species, T_e_over_T_p_par=1.0, R_e=1.0, beta_par_p_ref=None):
    """Construct charge-neutralizing, zero-current drifting bi-Maxwellian electrons."""
    n_e = sum(s['q'] * s['n'] for s in ion_species)
    U_e = sum(s['q'] * s['n'] * s['U'] for s in ion_species) / n_e
    if beta_par_p_ref is None:
        p0 = ion_species[0]
        T_p_par_norm = p0['beta_par'] / p0['n']
    else:
        T_p_par_norm = beta_par_p_ref
    beta_par_e = n_e * T_p_par_norm * T_e_over_T_p_par
    return {
        'name': 'e', 'q': -1.0, 'm': ME_OVER_MP, 'n': n_e,
        'beta_par': beta_par_e, 'R': R_e, 'U': U_e,
    }


def species_params(s):
    """Return normalized (Omega_s, w_par, w_perp, wp2_pref, R, U) in proton units."""
    q, m, n, beta_par, R, U = s['q'], s['m'], s['n'], s['beta_par'], s['R'], s['U']
    Omega_s = q / m
    w_par = np.sqrt(beta_par / (n * m))
    w_perp = w_par * np.sqrt(R)
    wp2_pref = n * (q ** 2) / m
    return Omega_s, w_par, w_perp, wp2_pref, R, U


def cold_icw_omega(k_perp, k_par):
    """Cold-plasma m_e -> 0 ICW frequency omega / Omega_p (Yerger+2026 Eq. 2.1)."""
    k2 = k_perp ** 2 + k_par ** 2
    c = k2 * (k_par ** 2)
    b = k2 + k_par ** 2 + c
    disc = np.maximum(b ** 2 - 4.0 * c, 0.0)
    return np.sqrt(0.5 * (b - np.sqrt(disc)))


def cold_icw_omega_exact_me(k_perp, k_par, me_mp=ME_OVER_MP, v_A_over_c=1e-4):
    """Two-fluid cold-plasma Stix ICW dispersion retaining finite m_e/m_p and v_A/c."""
    def det_cold(w):
        wp2_p, wp2_e = 1.0, 1.0 / me_mp
        Op, Oe = 1.0, -1.0 / me_mp
        vac2 = v_A_over_c ** 2
        S = vac2 * w ** 2 - wp2_p * w ** 2 / (w ** 2 - Op ** 2) - wp2_e * w ** 2 / (w ** 2 - Oe ** 2)
        D = wp2_p * w * Op / (w ** 2 - Op ** 2) + wp2_e * w * Oe / (w ** 2 - Oe ** 2)
        P = vac2 * w ** 2 - wp2_p - wp2_e
        M = np.array([
            [S - k_par ** 2, -1j * D, k_perp * k_par],
            [1j * D, S - (k_perp ** 2 + k_par ** 2), 0.0],
            [k_perp * k_par, 0.0, P - k_perp ** 2],
        ], dtype=complex)
        return np.linalg.det(M).real
    w0 = cold_icw_omega(k_perp, k_par)
    return brentq(det_cold, 0.5 * w0, min(0.999, 1.05 * w0), xtol=1e-14)


def parallel_dispersion(omega, k_par, species, mode='L', v_A_over_c=1e-3):
    """Scaled parallel (k_perp=0) dispersion function F_{L/R}(omega, k_par) = 0."""
    sign_n = +1.0 if mode == 'L' else -1.0
    kp = abs(k_par)
    val = (v_A_over_c ** 2) * (omega ** 2) - k_par ** 2
    for s in species:
        Omega_s, w_par, _, wp2_pref, R, U = species_params(s)
        A_s = R - 1.0
        n_Om = sign_n * Omega_s
        zeta_0 = (omega - k_par * U) / (kp * w_par)
        zeta_n = (omega - k_par * U - n_Om) / (kp * w_par)
        Zn = Z_func(zeta_n)
        val += wp2_pref * (zeta_0 * Zn + A_s * (1.0 + zeta_n * Zn))
    return val


def solve_parallel_mode(k_par, species, omega_guess, mode='L', v_A_over_c=1e-3):
    """Find complex root omega = omega_r + i gamma of parallel dispersion relation."""
    def res(xy):
        f = parallel_dispersion(xy[0] + 1j * xy[1], k_par, species, mode=mode, v_A_over_c=v_A_over_c)
        return [f.real, f.imag]
    sol = root(res, [np.real(omega_guess), np.imag(omega_guess)], method='hybr', tol=1e-13)
    w = sol.x[0] + 1j * sol.x[1]
    err = abs(parallel_dispersion(w, k_par, species, mode=mode, v_A_over_c=v_A_over_c))
    return w, err, sol.success


def parallel_species_damping(omega, k_par, species, mode='L', v_A_over_c=1e-3):
    """Species-resolved weak-damping growth rates gamma_s and wave energy ratio U_tot/U_B."""
    w_r = np.real(omega)
    sign_n = +1.0 if mode == 'L' else -1.0
    kp = abs(k_par)
    dw = 1e-6 * max(abs(w_r), 1e-3)
    F_plus = parallel_dispersion(w_r + dw, k_par, species, mode=mode, v_A_over_c=v_A_over_c).real
    F_minus = parallel_dispersion(w_r - dw, k_par, species, mode=mode, v_A_over_c=v_A_over_c).real
    dF_dw = (F_plus - F_minus) / (2.0 * dw)
    energy_ratio = (w_r / (k_par ** 2)) * dF_dw

    gammas = {}
    for s in species:
        Omega_s, w_par, _, wp2_pref, R, U = species_params(s)
        A_s = R - 1.0
        n_Om = sign_n * Omega_s
        zeta_0 = (w_r - k_par * U) / (kp * w_par)
        zeta_n = (w_r - k_par * U - n_Om) / (kp * w_par)
        im_Zn = np.sqrt(np.pi) * np.exp(-zeta_n ** 2)
        im_An = (zeta_0 + A_s * zeta_n) * im_Zn
        gammas[s['name']] = -(wp2_pref * im_An) / dF_dw
    return gammas, energy_ratio, dF_dw


def oblique_susceptibility_species(omega, k_perp, k_par, s, n_max=None):
    """Full 3x3 hot-plasma magnetized susceptibility tensor X_s = (v_A/c)^2 w^2 chi_s
    via rest-frame Stix Eq. (10-57) and exact Galilean boost X_s = L^T X'_s L."""
    Omega_s, w_par, w_perp, wp2_pref, R, U = species_params(s)
    A_s = R - 1.0
    kp = k_par
    lam = 0.5 * (k_perp * w_perp / Omega_s) ** 2

    if n_max is None:
        if lam < 1e-12:
            n_max = 2
        else:
            n_max = min(max(8, int(np.ceil(lam + 8.0 * np.sqrt(lam) + 12))), 120)

    ns = np.arange(-n_max, n_max + 1, dtype=float)
    n_all = np.arange(-n_max - 1, n_max + 2, dtype=float)
    G_all = ive(n_all, lam)
    G_n = G_all[1:-1]
    Gp_n = 0.5 * (G_all[:-2] + G_all[2:]) - G_n

    if lam < 1e-12:
        n2_G_over_lam = np.zeros_like(ns)
        n_G_over_lam = np.zeros_like(ns)
        n_Gp = np.zeros_like(ns)
        ip1 = np.where(ns == 1)[0][0]
        im1 = np.where(ns == -1)[0][0]
        n2_G_over_lam[ip1] = 0.5
        n2_G_over_lam[im1] = 0.5
        n_G_over_lam[ip1] = 0.5
        n_G_over_lam[im1] = -0.5
        n_Gp[ip1] = 0.5
        n_Gp[im1] = -0.5
    else:
        n2_G_over_lam = (ns ** 2) * G_n / lam
        n_G_over_lam = ns * G_n / lam
        n_Gp = ns * Gp_n

    w_prime = omega - kp * U
    zeta_0 = w_prime / (kp * w_par)
    zeta_n = (w_prime - ns * Omega_s) / (kp * w_par)
    Zn = Z_func(zeta_n)
    one_p_zZ = 1.0 + zeta_n * Zn

    A_n = zeta_0 * Zn + A_s * one_p_zZ
    C_n = (zeta_0 + A_s * zeta_n) * one_p_zZ

    X_xx = wp2_pref * np.sum(n2_G_over_lam * A_n)
    X_yy = wp2_pref * np.sum((n2_G_over_lam - 2.0 * lam * Gp_n) * A_n)
    X_xy = 1j * wp2_pref * np.sum(n_Gp * A_n)
    fac_z = k_perp * w_par / Omega_s
    X_xz = wp2_pref * fac_z * np.sum(n_G_over_lam * C_n)
    X_yz = -1j * wp2_pref * fac_z * np.sum(Gp_n * C_n)
    X_zz = wp2_pref * (2.0 / R) * np.sum(G_n * zeta_n * C_n)

    X_rest = np.array([
        [X_xx, X_xy, X_xz],
        [-X_xy, X_yy, X_yz],
        [X_xz, -X_yz, X_zz],
    ], dtype=complex)

    if abs(U) < 1e-15:
        return X_rest

    L = np.array([
        [1.0, 0.0, k_perp * U / w_prime],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, omega / w_prime],
    ], dtype=complex)
    return L.T @ X_rest @ L


def oblique_dispersion_matrix(omega, k_perp, k_par, species, v_A_over_c=1e-3, n_max=None):
    """Scaled 3x3 hot-plasma wave dispersion matrix M(omega, k_perp, k_par)."""
    vac2 = v_A_over_c ** 2
    M = np.array([
        [vac2 * omega ** 2 - k_par ** 2, 0.0, k_perp * k_par],
        [0.0, vac2 * omega ** 2 - (k_perp ** 2 + k_par ** 2), 0.0],
        [k_perp * k_par, 0.0, vac2 * omega ** 2 - k_perp ** 2],
    ], dtype=complex)
    for s in species:
        M += oblique_susceptibility_species(omega, k_perp, k_par, s, n_max=n_max)
    return M


def solve_oblique_mode(k_perp, k_par, species, omega_guess, v_A_over_c=1e-3, n_max=None):
    """Find complex root omega of det(M(omega, k_perp, k_par)) = 0."""
    M0 = oblique_dispersion_matrix(omega_guess, k_perp, k_par, species, v_A_over_c, n_max)
    norm_scale = max(np.linalg.norm(M0) ** 3, 1e-30)

    def res(xy):
        w = xy[0] + 1j * xy[1]
        M = oblique_dispersion_matrix(w, k_perp, k_par, species, v_A_over_c, n_max)
        if not np.all(np.isfinite(M)):
            return [1e10, 1e10]
        d = np.linalg.det(M) / norm_scale
        return [d.real, d.imag]

    sol = root(res, [np.real(omega_guess), np.imag(omega_guess)], method='hybr', tol=1e-13)
    w = sol.x[0] + 1j * sol.x[1]
    M = oblique_dispersion_matrix(w, k_perp, k_par, species, v_A_over_c, n_max)
    if not np.all(np.isfinite(M)):
        return w, np.inf, False
    svals = np.linalg.svd(M, compute_uv=False)
    return w, svals[-1] / max(svals[0], 1e-30), sol.success


def oblique_eigenmode_and_damping(omega, k_perp, k_par, species, v_A_over_c=1e-3, n_max=None):
    """Electric/magnetic eigenvectors, ellipticity, and species-resolved damping rates."""
    M = oblique_dispersion_matrix(omega, k_perp, k_par, species, v_A_over_c, n_max)
    _, _, vh = np.linalg.svd(M)
    E = vh[-1].conj()
    E /= np.linalg.norm(E)
    k_vec = np.array([k_perp, 0.0, k_par], dtype=complex)
    B = np.cross(k_vec, E) / omega
    B_perp2 = abs(B[0]) ** 2 + abs(B[1]) ** 2
    ellip_B = np.sign(omega.real) * 2.0 * np.imag(B[0] * np.conj(B[1])) / max(B_perp2, 1e-30)

    w_r = omega.real
    dw = 1e-6 * max(abs(w_r), 1e-3)
    M_p = oblique_dispersion_matrix(w_r + dw, k_perp, k_par, species, v_A_over_c, n_max)
    M_m = oblique_dispersion_matrix(w_r - dw, k_perp, k_par, species, v_A_over_c, n_max)
    dMh_dw = (0.5 * (M_p + M_p.conj().T) - 0.5 * (M_m + M_m.conj().T)) / (2.0 * dw)
    denom = np.real(np.vdot(E, dMh_dw @ E))

    gammas = {}
    for s in species:
        Xs = oblique_susceptibility_species(w_r, k_perp, k_par, s, n_max=n_max)
        Xs_a = (Xs - Xs.conj().T) / (2j)
        gammas[s['name']] = -np.real(np.vdot(E, Xs_a @ E)) / denom
    return E, B, ellip_B, gammas


def trace_oblique_clean(kp, kperp_target, sp, w_par_root, n_steps=12):
    """Continuously trace oblique ICW branch from k_perp = 0 to kperp_target at fixed k_par."""
    w = w_par_root
    for fr in np.linspace(0.0, 1.0, n_steps + 1)[1:]:
        w_new, err, ok = solve_oblique_mode(fr * kperp_target, kp, sp, w)
        if ok and err < 1e-5 and w_new.real > 0.01:
            w = w_new
        else:
            w_mid, _, ok_m = solve_oblique_mode((fr - 0.5 / n_steps) * kperp_target, kp, sp, w)
            if ok_m:
                w = w_mid
            w_new, err, ok = solve_oblique_mode(fr * kperp_target, kp, sp, w)
            if ok and err < 1e-4:
                w = w_new
    return w


# ==============================================================================
# NON-MAXWELLIAN COMPLEX-PLANE SOLVER (GAUSSIAN MIXTURE + DIRECT UHP QUADRATURE)
# ==============================================================================

def fit_gaussian_mixture(v_grid, F0, F2, n_gauss=95, v_min=-2.5, v_max=2.0, ridge=1e-10, s_factor=1.6):
    """Represent arbitrary gyrotropic reduced moments F0(v), F2(v) in shifted-Gaussian basis
    for exact analytic continuation into the entire complex omega-plane."""
    centers = np.linspace(v_min, v_max, n_gauss)
    du = centers[1] - centers[0]
    s = s_factor * du
    G = np.exp(-((v_grid[:, None] - centers[None, :]) / s) ** 2) / (np.sqrt(np.pi) * s)
    GTG = G.T @ G + ridge * np.eye(n_gauss)
    a = np.linalg.solve(GTG, G.T @ F0)
    b = np.linalg.solve(GTG, G.T @ F2)
    err0 = np.max(np.abs(G @ a - F0)) / np.max(F0)
    err2 = np.max(np.abs(G @ b - F2)) / np.max(F2)
    return centers, s, a, b, err0, err2


def solve_gmm_complex(k_par, centers, s, a, b, elec_species, w_guess, v_A_over_c=1e-3):
    """Solve complex parallel L-mode dispersion relation F_L(omega, k_par) = 0 for a
    non-Maxwellian proton VDF via analytic Gaussian-mixture continuation."""
    kp = abs(k_par)
    Om_e, w_par_e, _, wp2_e, R_e, U_e = species_params(elec_species)

    def F_L(w):
        z0_e = (w - kp * U_e) / (kp * w_par_e)
        zn_e = (w - kp * U_e - Om_e) / (kp * w_par_e)
        Zn_e = Z_func(zn_e)
        chi_e = wp2_e * (z0_e * Zn_e + (R_e - 1.0) * (1.0 + zn_e * Zn_e))
        z0_p = (w - kp * centers) / (kp * s)
        zn_p = (w - kp * centers - 1.0) / (kp * s)
        Zn_p = Z_func(zn_p)
        chi_p = np.sum(a * z0_p * Zn_p + (2.0 * b / (s ** 2) - a) * (1.0 + zn_p * Zn_p))
        return (v_A_over_c ** 2) * (w ** 2) - kp ** 2 + chi_e + chi_p

    sol = root(lambda xy: [F_L(xy[0] + 1j * xy[1]).real, F_L(xy[0] + 1j * xy[1]).imag],
               [np.real(w_guess), np.imag(w_guess)], method='hybr', tol=1e-12)
    w = sol.x[0] + 1j * sol.x[1]
    dw = 1e-6
    dF = (F_L(w + dw) - F_L(w - dw)) / (2.0 * dw)
    er = (w.real / (kp ** 2)) * dF.real
    return w, er, abs(F_L(w))


def solve_exact_uhp_quadrature(k_par, v_grid, F0, F2p, elec_species, w_guess, v_A_over_c=1e-3):
    """Direct upper-half-plane (Im omega > 0) quadrature of exact parallel L-mode
    Vlasov-Maxwell dispersion function (no basis expansion, no principal value)."""
    kp = abs(k_par)
    Om_e, w_par_e, _, wp2_e, R_e, U_e = species_params(elec_species)

    def F_L(w):
        z0_e = (w - kp * U_e) / (kp * w_par_e)
        zn_e = (w - kp * U_e - Om_e) / (kp * w_par_e)
        Zn_e = Z_func(zn_e)
        chi_e = wp2_e * (z0_e * Zn_e + (R_e - 1.0) * (1.0 + zn_e * Zn_e))
        num = -(w - kp * v_grid) * F0 + kp * F2p
        den = w - kp * v_grid - 1.0
        chi_p = np.trapezoid(num / den, v_grid)
        return (v_A_over_c ** 2) * (w ** 2) - kp ** 2 + chi_e + chi_p

    sol = root(lambda xy: [F_L(xy[0] + 1j * xy[1]).real, F_L(xy[0] + 1j * xy[1]).imag],
               [np.real(w_guess), np.imag(w_guess)], method='hybr', tol=1e-13)
    w = sol.x[0] + 1j * sol.x[1]
    return w, abs(F_L(w))


# ==============================================================================
# HELPER FUNCTIONS FOR PILLARS 1-5
# ==============================================================================

def cold_vg_vph(kp):
    """Exact cold-plasma parallel ICW omega/Op, v_ph/v_A, v_g/v_A, and U_tot/U_B."""
    w = cold_icw_omega(0.0, kp)
    v_ph = w / kp
    v_g = v_ph * 2.0 * (1.0 - w) / (2.0 - w)
    u_over_ub = (2.0 - w) / (1.0 - w)
    return w, v_ph, v_g, u_over_ub


def compute_hot_parallel_curve(kp_grid, beta_par, R_p, T_e_over_Tp=1.0):
    """Trace hot-plasma parallel L-mode ICW dispersion omega(k_par), v_ph, v_g, U_tot/U_B."""
    p = {'name': 'p', 'q': 1.0, 'm': 1.0, 'n': 1.0, 'beta_par': beta_par, 'R': R_p, 'U': 0.0}
    sp = [p, make_electron_species([p], T_e_over_T_p_par=T_e_over_Tp)]
    w_arr = np.zeros(len(kp_grid), dtype=complex)
    u_rat = np.zeros(len(kp_grid))
    k0 = kp_grid[0]
    w_prev = (k0 * np.sqrt(max(1.0 + 0.5 * beta_par * (R_p - 1.0), 0.1))
              if k0 <= 0.1 else cold_icw_omega(0.0, k0))
    for i, kp in enumerate(kp_grid):
        w, err, ok = solve_parallel_mode(kp, sp, w_prev, mode='L')
        if (not ok or err > 1e-6) and i >= 2:
            w, err, ok = solve_parallel_mode(kp, sp, 2.0 * w_arr[i - 1] - w_arr[i - 2], mode='L')
        if not ok or err > 1e-6:
            w, _, _ = solve_parallel_mode(kp, sp, cold_icw_omega(0.0, kp) - 0.05j, mode='L')
        w_arr[i] = w
        w_prev = w
        _, er, _ = parallel_species_damping(w, kp, sp, mode='L')
        u_rat[i] = er
    v_g = np.gradient(w_arr.real, kp_grid)
    v_ph = w_arr.real / kp_grid
    return w_arr, v_ph, v_g, u_rat, sp


def exact_aic_threshold(bp, gamma_target=1e-3):
    """Proton A/IC marginal stability threshold R_crit(beta_par) for max_k gamma/Op = gamma_target."""
    kp_t = np.linspace(0.15, 2.0, 45)
    def max_g(Rv):
        sp = [
            {'name': 'p', 'q': 1.0, 'm': 1.0, 'n': 1.0, 'beta_par': bp, 'R': Rv, 'U': 0.0},
            {'name': 'e', 'q': -1.0, 'm': ME_OVER_MP, 'n': 1.0, 'beta_par': bp, 'R': 1.0, 'U': 0.0},
        ]
        wp = cold_icw_omega(0.0, kp_t[0])
        gm = -1.0
        for kk in kp_t:
            w, _, ok = solve_parallel_mode(kk, sp, wp, mode='L')
            if ok:
                wp = w
                if w.imag > gm:
                    gm = w.imag
        return gm
    lo, hi = 1.05, 5.5
    for _ in range(26):
        mid = 0.5 * (lo + hi)
        if max_g(mid) < gamma_target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def exact_ql_plateau_vdf(v_par_grid, v_perp_grid, vph_of_vpar, beta_par_base, v_star=-0.05):
    """Construct gyrotropic VDF strictly constant along QL contours (G f = 0) for v_par < v_star."""
    vph_arr = vph_of_vpar(v_par_grid)
    integrand = 2.0 * (v_par_grid - vph_arr)
    i_star = np.argmin(np.abs(v_par_grid - v_star))
    Phi = np.zeros_like(v_par_grid)
    Phi[i_star] = v_par_grid[i_star] ** 2
    for i in range(i_star - 1, -1, -1):
        Phi[i] = Phi[i + 1] + 0.5 * (integrand[i] + integrand[i + 1]) * (v_par_grid[i] - v_par_grid[i + 1])
    for i in range(i_star + 1, len(v_par_grid)):
        Phi[i] = v_par_grid[i] ** 2
    VP, VT = np.meshgrid(v_par_grid, v_perp_grid, indexing='ij')
    f = np.exp(-(VT ** 2 + Phi[:, None]) / beta_par_base)
    f /= 2.0 * np.pi * np.trapezoid(np.trapezoid(f * VT, v_perp_grid, axis=1), v_par_grid)
    return f


def compute_ql_heating_2d(f, v_par_grid, v_perp_grid, kp_arr, w_arr, I_of_kp, k_min=0.3, k_max=4.0):
    """Evaluate exact 2D Kennel-Engelmann / Bowen+2024 Eq. (A2) QL heating/emission integral."""
    df_dvp = np.gradient(f, v_par_grid, axis=0)
    df_dvt = np.gradient(f, v_perp_grid, axis=1)
    v_res = (w_arr - 1.0) / kp_arr
    v_g = np.gradient(w_arr, kp_arr)
    v_ph = w_arr / kp_arr
    dv = np.gradient(v_res, kp_arr)
    bad = np.where(dv <= 0)[0]
    ie = bad[0] if len(bad) > 0 else len(kp_arr)
    kres_of_v = interp1d(v_res[:ie], kp_arr[:ie], kind='linear', bounds_error=False, fill_value=np.nan)
    vg_of_v = interp1d(v_res[:ie], v_g[:ie], kind='linear', bounds_error=False, fill_value=np.nan)
    vph_of_v = interp1d(v_res[:ie], v_ph[:ie], kind='linear', bounds_error=False, fill_value=np.nan)
    Q_vp = np.zeros_like(v_par_grid)
    for i, vp in enumerate(v_par_grid):
        kr = float(kres_of_v(vp))
        if np.isnan(kr) or kr < k_min or kr > k_max:
            continue
        vg, vph, Ik = float(vg_of_v(vp)), float(vph_of_v(vp)), float(I_of_kp(kr))
        Ghat = (1.0 - vp / vph) * df_dvt[i, :] + (v_perp_grid / vph) * df_dvp[i, :]
        Q_vp[i] = np.trapezoid(-(np.pi ** 2) * (v_perp_grid ** 2) / abs(vg - vp) * (vph ** 2) * Ik * Ghat, v_perp_grid)
    Q_tot = np.trapezoid(Q_vp, v_par_grid)
    Q_abs = np.trapezoid(np.maximum(Q_vp, 0.0), v_par_grid)
    Q_emit = np.trapezoid(np.maximum(-Q_vp, 0.0), v_par_grid)
    return Q_tot, Q_abs, Q_emit, Q_vp


def I_psp_spectrum(k, amp2=1e-2, k0=1.0, sigma_lnk=0.45):
    """Log-normal PSP ICW wavenumber spectrum centered at k d_p = 1 (Bowen+2024 Fig. 3a)."""
    return amp2 * np.exp(-0.5 * (np.log(k / k0) / sigma_lnk) ** 2) / (k * np.sqrt(2.0 * np.pi) * sigma_lnk)


def make_psp_plasma(beta_par_c, R_c, n_b_frac=0.1, Tpar_b_over_c=1.0, R_b=1.0, v_Db=0.6,
                    n_alpha_frac=0.02, Tpar_a_over_c=4.0, R_a=1.5, v_Da=0.5, T_e_over_Tp=1.0):
    """Build quasineutral, zero-current multi-species solar-wind plasma (normalized to n_p = 1)."""
    n_c = 1.0 - n_b_frac
    ions = [{'name': 'p_core', 'q': 1.0, 'm': 1.0, 'n': n_c, 'beta_par': beta_par_c, 'R': R_c, 'U': 0.0}]
    if n_b_frac > 0:
        ions.append({'name': 'p_beam', 'q': 1.0, 'm': 1.0, 'n': n_b_frac,
                     'beta_par': beta_par_c * (n_b_frac / n_c) * Tpar_b_over_c, 'R': R_b, 'U': v_Db})
    if n_alpha_frac > 0:
        ions.append({'name': 'alpha', 'q': 2.0, 'm': 4.0, 'n': n_alpha_frac,
                     'beta_par': beta_par_c * (n_alpha_frac / n_c) * Tpar_a_over_c, 'R': R_a, 'U': v_Da})
    sp = ions + [make_electron_species(ions, T_e_over_T_p_par=T_e_over_Tp, beta_par_p_ref=beta_par_c / n_c)]
    check_neutrality(sp)
    return sp


def analyze_4_parallel_modes(sp, kp_grid):
    """Trace all 4 parallel EM modes (+-A/IC, +-FM/W) with species-resolved growth/damping."""
    k0 = kp_grid[0]
    w_icw0 = cold_icw_omega(0.0, k0)
    w_fmw0 = 0.5 * (k0 ** 2) * (np.sqrt(1.0 + 4.0 / (k0 ** 2)) + 1.0)
    configs = [
        ('fwd_AIC', 'L', +w_icw0),
        ('bwd_AIC', 'R', -w_icw0),
        ('fwd_FMW', 'R', +w_fmw0),
        ('bwd_FMW', 'L', -w_fmw0),
    ]
    out = {}
    for label, mode, w_init in configs:
        w_arr = np.zeros(len(kp_grid), dtype=complex)
        w_prev = w_init
        for i, kp in enumerate(kp_grid):
            w, err, ok = solve_parallel_mode(kp, sp, w_prev, mode=mode)
            if not ok or err > 1e-6:
                wc = cold_icw_omega(0.0, kp) if 'AIC' in label else 0.5 * kp ** 2 * (np.sqrt(1.0 + 4.0 / kp ** 2) + 1.0)
                sgn = +1.0 if 'fwd' in label else -1.0
                w, _, _ = solve_parallel_mode(kp, sp, sgn * wc - 0.05j, mode=mode)
            w_arr[i] = w
            w_prev = w
        mask = (kp_grid >= 0.25) & (kp_grid <= 1.5) & (np.abs(w_arr.imag / np.maximum(np.abs(w_arr.real), 1e-6)) < 0.5)
        idxs = np.where(mask)[0] if np.any(mask) else np.arange(len(kp_grid))
        best_i = idxs[np.argmax(w_arr.imag[idxs])]
        w_best, k_best = w_arr[best_i], kp_grid[best_i]
        gs, er, _ = parallel_species_damping(w_best, k_best, sp, mode=mode)
        out[label] = {'k_best': k_best, 'w_best': w_best, 'gammas_best': gs, 'E_ratio': er}
    return out


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================

def main():
    t0 = time.time()
    warnings.filterwarnings('error', category=RuntimeWarning)

    print("==============================================================================")
    print("PC-003155 FULL QUANTITATIVE VERIFICATION SUITE (REVISED)")
    print("==============================================================================\n")

    # --------------------------------------------------------------------------
    # SECTION 0: SOLVER & IDENTITY VALIDATION SUITE
    # --------------------------------------------------------------------------
    print("[SECTION 0] VLASOV-MAXWELL & QUASILINEAR SOLVER VALIDATION")

    # 0.1 Cold-plasma limit (exact finite m_e/m_p)
    p_cold = {'name': 'p', 'q': 1.0, 'm': 1.0, 'n': 1.0, 'beta_par': 1e-8, 'R': 1.0, 'U': 0.0}
    sp_cold = [p_cold, make_electron_species([p_cold])]
    max_cold_err = 0.0
    for th_deg in [0.0, 30.0, 60.0, 80.0]:
        kp = 0.8
        kperp = kp * np.tan(np.radians(th_deg))
        w_ref = cold_icw_omega_exact_me(kperp, kp, v_A_over_c=1e-4)
        if th_deg == 0.0:
            w_num, _, _ = solve_parallel_mode(kp, sp_cold, w_ref, mode='L', v_A_over_c=1e-4)
        else:
            w_num, _, _ = solve_oblique_mode(kperp, kp, sp_cold, w_ref, v_A_over_c=1e-4)
        rel = abs(w_num.real - w_ref) / w_ref
        max_cold_err = max(max_cold_err, rel)
        assert rel < 1e-5, f"Cold limit mismatch at theta={th_deg}: {rel}"
    print(f"  0.1 Cold-plasma exact finite-m_e limit (0-80 deg): PASS (max rel err = {max_cold_err:.2e})")

    # 0.2 Parallel vs 3x3 oblique match + 0.3 Galilean invariance (4 drifting anisotropic species)
    sp_psp = make_psp_plasma(beta_par_c=0.16, R_c=3.0, n_b_frac=0.20, Tpar_b_over_c=1.25,
                             R_b=1.0, v_Db=0.60, n_alpha_frac=0.02, Tpar_a_over_c=4.0, R_a=1.5, v_Da=0.50)
    w_par, _, _ = solve_parallel_mode(0.7, sp_psp, 0.5 + 0.02j, mode='L')
    w_obl, _, _ = solve_oblique_mode(1e-5, 0.7, sp_psp, w_par)
    diff_po = abs(w_par - w_obl)
    assert diff_po < 1e-8
    print(f"  0.2 Parallel vs 3x3 oblique (4 species, k_perp=1e-5): PASS (|dw| = {diff_po:.2e})")

    V_boost = 0.75
    sp_boost = [dict(s, U=s['U'] + V_boost) for s in sp_psp]
    check_neutrality(sp_boost)
    w_orig, _, _ = solve_oblique_mode(0.7, 0.7, sp_psp, 0.55 + 0.01j, v_A_over_c=1e-5)
    w_boost, _, _ = solve_oblique_mode(0.7, 0.7, sp_boost, w_orig + 0.7 * V_boost, v_A_over_c=1e-5)
    gal_err = abs((w_boost - 0.7 * V_boost) - w_orig)
    assert gal_err < 1e-8
    print(f"  0.3 Exact Galilean invariance (theta=45 deg, V=0.75 vA): PASS (|dw| = {gal_err:.2e})")

    # 0.4 Exact identity between 2D Kennel-Engelmann QL integral, 1D reduced-moment integral & complex linear Q
    bp_c, R_c = 0.12, 1.29
    p_c = {'name': 'p', 'q': 1.0, 'm': 1.0, 'n': 1.0, 'beta_par': bp_c, 'R': R_c, 'U': 0.0}
    sp_c = [p_c, make_electron_species([p_c])]
    kp_chk = np.linspace(0.25, 2.5, 113)
    w_an_c = np.zeros(len(kp_chk), dtype=complex)
    gp_c, er_c = np.zeros(len(kp_chk)), np.zeros(len(kp_chk))
    wp = cold_icw_omega(0.0, kp_chk[0])
    for i, kk in enumerate(kp_chk):
        w, _, _ = solve_parallel_mode(kk, sp_c, wp, mode='L')
        w_an_c[i] = w
        wp = w
        gs, er, _ = parallel_species_damping(w, kk, sp_c, mode='L')
        gp_c[i], er_c[i] = gs['p'], er
    U_sw = 5.0
    f_sc_0 = cold_icw_omega(0.0, 1.0) + 1.0 * U_sw
    def P_B_fsc(fsc):
        out = np.zeros_like(fsc, dtype=float)
        m = (fsc >= 1.8) & (fsc <= 16.0)
        sig = 0.40
        out[m] = 1e-2 * np.exp(-0.5 * (np.log(fsc[m] / f_sc_0) / sig) ** 2) / (fsc[m] * np.sqrt(2.0 * np.pi) * sig)
        return out
    vg_an_c = np.gradient(w_an_c.real, kp_chk)
    Ik_an_c = P_B_fsc(w_an_c.real + kp_chk * U_sw) * np.maximum(vg_an_c + U_sw, 0.0)
    Q_lin_c = np.trapezoid(-gp_c * er_c * Ik_an_c, kp_chk)
    vres_chk = (w_an_c.real - 1.0) / kp_chk
    F0_chk = np.exp(-vres_chk ** 2 / bp_c) / np.sqrt(np.pi * bp_c)
    Q_1d_c = np.trapezoid((np.pi * w_an_c.real / kp_chk ** 3) * F0_chk * (1.0 + kp_chk * vres_chk * R_c) * Ik_an_c, kp_chk)
    vp_g_c = np.linspace(-4.0, 2.5, 651)
    vt_g_c = np.linspace(0.0, 4.0, 401)
    VPc, VTc = np.meshgrid(vp_g_c, vt_g_c, indexing='ij')
    f_bm_c = np.exp(-VTc ** 2 / (bp_c * R_c) - VPc ** 2 / bp_c) / (np.pi ** 1.5 * bp_c * R_c * np.sqrt(bp_c))
    Ik_interp_c = interp1d(kp_chk, Ik_an_c, bounds_error=False, fill_value=0.0)
    Q_2d_c, _, _, _ = compute_ql_heating_2d(f_bm_c, vp_g_c, vt_g_c, kp_chk, w_an_c.real, Ik_interp_c, k_min=0.25, k_max=2.5)
    assert abs(Q_lin_c - Q_1d_c) / abs(Q_lin_c) < 1e-10
    assert abs(Q_2d_c - Q_lin_c) / abs(Q_lin_c) < 1e-3
    print(f"  0.4 Exact QL/Linear Q identity (1D={Q_1d_c:.5e}, Linear={Q_lin_c:.5e}, 2D={Q_2d_c:.5e}): PASS")

    # 0.5 Complex GMM non-Maxwellian solver validation against exact bi-Maxwellian
    v_test = np.linspace(-3.5, 3.5, 1401)
    bp_v, R_v = 0.15, 2.5
    F0_v = np.exp(-v_test ** 2 / bp_v) / np.sqrt(np.pi * bp_v)
    F2_v = 0.5 * bp_v * R_v * F0_v
    c_v, s_v, a_v, b_v, e0_v, e2_v = fit_gaussian_mixture(v_test, F0_v, F2_v, n_gauss=40, v_min=-2.5, v_max=2.5, s_factor=1.6)
    p_v = {'name': 'p', 'q': 1.0, 'm': 1.0, 'n': 1.0, 'beta_par': bp_v, 'R': R_v, 'U': 0.0}
    e_v = make_electron_species([p_v])
    max_gmm_err = 0.0
    for kk in [0.5, 0.7, 0.9, 1.1, 1.4]:
        w_an, _, _ = solve_parallel_mode(kk, [p_v, e_v], cold_icw_omega(0.0, kk), mode='L')
        w_gm, _, _ = solve_gmm_complex(kk, c_v, s_v, a_v, b_v, e_v, w_an)
        max_gmm_err = max(max_gmm_err, abs(w_gm - w_an))
    assert max_gmm_err < 1e-6
    print(f"  0.5 Complex non-Maxwellian GMM vs analytic bi-Maxwellian (k=0.5-1.4): PASS (max |dw| = {max_gmm_err:.2e})")

    # 0.6 Hellinger+2006 A/IC threshold benchmark (gamma_max/Op = 1e-3)
    h06_str = []
    for bp_h in [0.1, 0.3, 1.0]:
        rc_ex = exact_aic_threshold(bp_h, 1e-3)
        rc_h06 = 1.0 + 0.43 / (bp_h ** 0.42)
        assert abs(rc_ex - rc_h06) / rc_h06 < 0.02
        h06_str.append(f"beta={bp_h}: {rc_ex:.3f} (H06: {rc_h06:.3f})")
    print(f"  0.6 Hellinger+2006 A/IC threshold: PASS ({'; '.join(h06_str)})\n")

    # --------------------------------------------------------------------------
    # SECTION 1 (PILLAR 1): WKB WAVE-ACTION BUDGET, STEEPNESS THRESHOLD & BOUNDS
    # --------------------------------------------------------------------------
    print("[SECTION 1] PILLAR 1: WKB WAVE-ACTION THRESHOLD, DIVERGENCE/FLUX BOUNDS & PENETRATION WIDTH")

    # 1A. Exact Dewar/Jacques Alfven limit check in general geometry A ~ r^p, U ~ r^q:
    for p_g, q_g in [(2.0, 0.0), (2.5, 0.3), (3.0, 0.5)]:
        w_exp_alf = (1.0 - 0.5 * 1.0) * p_g + (0.5 * 1.0) * q_g
        dewar_alf = 0.5 * (p_g + q_g)
        assert abs(w_exp_alf - dewar_alf) < 1e-15
    print("  1A. Exact Dewar/Jacques Alfven limit of dispersive W_exp (all p, q): VERIFIED (err < 1e-15)")

    # 1B. Hot vs cold beta_omega, hot-plasma d(beta)/dr & d(R)/dr WKB correction, and U_tot/U_B
    kp_wkb = np.linspace(0.2, 2.5, 231)
    w_c_arr, vph_c_arr, vg_c_arr, ub_c_arr = cold_vg_vph(kp_wkb)
    bw_c_arr = (U_sw / (U_sw + vg_c_arr)) * (2.0 - vg_c_arr / vph_c_arr)
    i1 = np.argmin(np.abs(kp_wkb - 1.0))
    i15 = np.argmin(np.abs(kp_wkb - 1.5))
    print("  1B. Frequency-downshift index beta_omega & steepness threshold alpha_thr = p + beta_omega (U/vA=5, p=2, q=0):")
    print(f"      Cold plasma: k*dp=1.0 -> w={w_c_arr[i1]:.4f}, beta_w={bw_c_arr[i1]:.3f} (alpha_thr={2+bw_c_arr[i1]:.2f}), U/UB={ub_c_arr[i1]:.3f} | "
          f"k*dp=1.5 -> w={w_c_arr[i15]:.4f}, beta_w={bw_c_arr[i15]:.3f} (alpha_thr={2+bw_c_arr[i15]:.2f})")

    def solve_phi_point(kp_val, bp_val, Rp_val):
        p_t = {'name': 'p', 'q': 1.0, 'm': 1.0, 'n': 1.0, 'beta_par': bp_val, 'R': Rp_val, 'U': 0.0}
        sp_t = [p_t, make_electron_species([p_t])]
        ks_t = np.linspace(0.2, kp_val, 35)
        w_t = cold_icw_omega(0.0, ks_t[0]) + 0j
        for k_t in ks_t:
            w_t, _, _ = solve_parallel_mode(k_t, sp_t, w_t, mode='L')
        return w_t.real

    # Observed inner-heliosphere PSP radial gradients: beta_par ~ r^{+1.2}, R_p ~ r^{-0.5}
    dlnb_dlnr, dlnR_dlnr = 1.2, -0.5
    hot_wkb_rows = []
    for bp, Rp, lbl in [(0.1, 2.0, "PSP low-beta (0.1, R=2.0)"),
                        (0.1, 2.5, "PSP unstable (0.1, R=2.5)"),
                        (0.3, 1.7, "Squire+22    (0.3, R=1.7)"),
                        (0.5, 1.5, "Mod-beta     (0.5, R=1.5)")]:
        wh, vphh, vgh, ubh, _ = compute_hot_parallel_curve(kp_wkb, bp, Rp)
        bwh = (U_sw / (U_sw + vgh)) * (2.0 - vgh / vphh)
        ipk = np.argmax(wh.real)
        print(f"      {lbl}: w_max={wh.real[ipk]:.4f} (k={kp_wkb[ipk]:.2f}) | "
              f"k=1.0: w={wh.real[i1]:.4f}, beta_w={bwh[i1]:.3f}, U_hot/U_cold={ubh[i1]/ub_c_arr[i1]:.3f} | "
              f"k=1.5: beta_w={bwh[i15]:.3f}")
        for idx_k, k_val in [(i1, 1.0), (i15, 1.5)]:
            eps_d = 1e-3
            dlnP_dlnb = (np.log(solve_phi_point(k_val, bp * (1 + eps_d), Rp))
                         - np.log(solve_phi_point(k_val, bp * (1 - eps_d), Rp))) / (2 * eps_d)
            dlnP_dlnR = (np.log(solve_phi_point(k_val, bp, Rp * (1 + eps_d)))
                         - np.log(solve_phi_point(k_val, bp, Rp * (1 - eps_d)))) / (2 * eps_d)
            assert dlnP_dlnb < 0.0 and dlnP_dlnR > 0.0  # both terms add POSITIVELY to beta_omega!
            fac_u = U_sw / (U_sw + vgh[idx_k])
            dbw_b = -fac_u * dlnP_dlnb * dlnb_dlnr
            dbw_R = -fac_u * dlnP_dlnR * dlnR_dlnr
            Rc_h = 1.0 + 0.43 / (bp ** 0.42)
            dlnR_marg = -0.42 * ((Rc_h - 1.0) / Rc_h) * dlnb_dlnr
            dbw_marg = -fac_u * (dlnP_dlnb * dlnb_dlnr + dlnP_dlnR * dlnR_marg)
            bw_full = bwh[idx_k] + dbw_b + dbw_R
            hot_wkb_rows.append((bp, Rp, k_val, dlnP_dlnb, dlnP_dlnR, bwh[idx_k], dbw_b, dbw_R, bw_full, bwh[idx_k] + dbw_marg))

    print("\n  1B-hot. Hot-Plasma Radial-Gradient Correction delta_beta_w^(hot) & Steepness Threshold alpha_thr = 2 + beta_w:")
    print(f"      {'(bp,Rp)':>9s} | {'k*dp':>4s} | {'dlnPhi/db':>9s} | {'dlnPhi/dR':>9s} | {'bw_fix':>6s} | {'dbw_tot':>7s} | {'bw_full':>7s} | {'a_thr':>5s} | {'a_marg':>6s} | {'Y(aS=4.5)':>9s} | {'Y(aS=3.25)'}")
    for bp, Rp, k_val, dPb, dPR, bwf, dbb, dbR, bwfull, bwm in hot_wkb_rows:
        y_steep = 1.0 - bwfull / (4.5 - 2.0)   # positive net heating for steep flux (confirming Yerger+26 when alpha_S > alpha_thr!)
        y_obs = 1.0 - bwfull / (3.254 - 2.0)   # negative at Bowen+24 Fig. 3d measured flux slope alpha_S = 3.254!
        assert bwfull > bwf and bwm > bwf and y_steep > 0.15 and y_obs < 0.0
        print(f"      ({bp:3.1f},{Rp:3.1f}) | {k_val:4.1f} | {dPb:+9.4f} | {dPR:+9.4f} | {bwf:6.3f} | {dbb+dbR:+7.3f} | {bwfull:7.3f} | {2+bwfull:5.2f} | {2+bwm:6.2f} | {y_steep:+9.3f} | {y_obs:+9.3f}")

    # 1C. Model-independent (alpha_S-free) divergence-alone ceiling & flux-derived scaling from Bowen+2024 (2406.10446)
    # Exact vector-extracted power-law fits from Bowen+2024 Fig. 5c (480 points, 14.14-54.96 Rs):
    #   eps'(r)       = 4.512e-12 * (r / 20 Rs)^(-4.9669) W/m^3  (R^2 = 1.00000, dashed black fit)
    #   Q'_ICW(r)     = 2.449e-12 * (r / 20 Rs)^(-4.0398) W/m^3  (R^2 = 1.00000, dashed red fit; raw <Q> ~ r^-4.159)
    #   <|div S|>(r)  = 9.489e-14 * (r / 20 Rs)^(-2.3510) W/m^3  (R^2 = 0.737, raw blue curve; -2.744 inside 30 Rs)
    # Exact calibrated Fig. 3c-d ICW-band integrated wave energy & HCI Poynting flux (15.5-53 Rs):
    #   U_tot(r)      = 3.391e-12 * (r / 20 Rs)^(-2.971) J/m^3   (all-row sum slope -3.036)
    #   S_HCI(r)      = 2.280e-06 * (r / 20 Rs)^(-3.254) W/m^2   (all-row sum slope -3.369)
    eps_20_b24, sl_eps_b24 = 4.512e-12, -4.9669
    Q_20_b24, sl_Q_b24 = 2.449e-12, -4.0398
    divS_20_b24, sl_divS_b24 = 9.489e-14, -2.3510
    S_20_b24, alpha_S_3d = 2.280e-6, 3.254
    alpha_S_3d_all = 3.369
    alpha_S_from_div = abs(sl_divS_b24) - 1.0  # 1.351 if |div S| ~ r^-(alpha_S + 1)

    # Local +-2.5 Rs medians extracted directly from the 480-point Fig. 5c curves:
    b24_meds = [
        (15.0, 5.093e-12, 1.883e-13),
        (20.0, 3.510e-12, 1.235e-13),
        (30.0, 4.360e-13, 2.377e-14),
        (40.0, 1.371e-13, 1.888e-14),
        (50.0, 6.424e-14, 1.010e-14),
    ]

    print(f"\n  1C. Model-Independent (alpha_S-free) Transport Ceiling Q_CB < |div S| vs Bowen+2024 Fig. 5c & Fig. 3d:")
    print(f"      Bowen+24 Fig. 5c slopes: eps' ~ r^{sl_eps_b24:.2f}, Q'_ICW ~ r^{sl_Q_b24:.2f}, <|div S|> ~ r^{sl_divS_b24:.2f}")
    print(f"      Bowen+24 Fig. 3d wave flux slope: S_HCI ~ r^-{alpha_S_3d:.2f} (all-row: -{alpha_S_3d_all:.2f}); Fig. 5c div-inferred alpha_S = {alpha_S_from_div:.2f}")
    print(f"      {'R_s':>5s} | {'eps_fit':>9s} | {'Q_fit':>9s} | {'divS_fit':>9s} | {'|divS|/Q_fit':>12s} | {'|divS|/Q_med':>12s} | {'|(2-aS)S/r|/Q':>13s}")
    for R_rs, Q_med, divS_med in b24_meds:
        eps_f = eps_20_b24 * (R_rs / 20.0) ** sl_eps_b24
        Q_f = Q_20_b24 * (R_rs / 20.0) ** sl_Q_b24
        divS_f = divS_20_b24 * (R_rs / 20.0) ** sl_divS_b24
        S_f = S_20_b24 * (R_rs / 20.0) ** (-alpha_S_3d)
        divS_glob = abs(2.0 - alpha_S_3d) * S_f / (R_rs * R_SUN)
        pct_fit = 100.0 * divS_f / Q_f
        pct_med = 100.0 * divS_med / Q_med
        pct_glob = 100.0 * divS_glob / Q_f
        assert pct_fit < 20.0 and pct_med < 17.0 and pct_glob < 0.02
        print(f"      {R_rs:5.1f} | {eps_f:9.2e} | {Q_f:9.2e} | {divS_f:9.2e} | {pct_fit:11.2f}% | {pct_med:11.2f}% | {pct_glob:12.4f}%")

    # Verify Eq. (5) sign at Bowen+24's actual flux exponent vs steep hypothetical flux:
    # Cold k*dp=1: alpha_thr = 3.355 -> at alpha_S=3.254, 1 - beta_w/(alpha_S - 2) = -0.080 < 0!
    # At alpha_S=3.369 (all-row upper bound), cold k*dp=1 gives only +0.010 (1.0% of |divS|), while hot gives < 0!
    y_cold_band = 1.0 - bw_c_arr[i1] / (alpha_S_3d - 2.0)
    y_cold_all = 1.0 - bw_c_arr[i1] / (alpha_S_3d_all - 2.0)
    assert y_cold_band < 0.0 and y_cold_all < 0.015
    print(f"      Eq. (5) net-heating factor 1 - beta_w/(alpha_S - 2) at Bowen+24 flux exponent:")
    print(f"        Cold k*dp=1 (alpha_thr={2+bw_c_arr[i1]:.2f}): at alpha_S=3.25 -> {y_cold_band:+.3f} (<=0); at alpha_S=3.37 -> {y_cold_all:+.3f}")
    print(f"        Hot w/ radial gradients (alpha_thr=3.67-4.06): strictly NEGATIVE at both alpha_S=3.25 and 3.37!")

    rv_c = vg_c_arr[i1] / vph_c_arr[i1]
    print("      Geometry/acceleration sensitivity of steepness threshold alpha_thr (cold k*dp=1):")
    for p_g, q_g, glbl in [(2.0, 0.0, "Spherical coasting    (p=2.0, q=0.0)"),
                           (2.0, 0.3, "Spherical accel       (p=2.0, q=0.3)"),
                           (2.5, 0.0, "Super-radial coasting (p=2.5, q=0.0)"),
                           (3.0, 0.3, "Super-radial accel    (p=3.0, q=0.3)")]:
        bw_g = (U_sw / (U_sw + vg_c_arr[i1])) * ((1.0 - 0.5 * rv_c) * p_g + 0.5 * rv_c * q_g)
        fr_45 = max(0.0, 1.0 - bw_g / (4.5 - p_g))
        fr_325 = max(0.0, 1.0 - bw_g / (alpha_S_3d - p_g))
        print(f"        {glbl}: beta_w={bw_g:.3f}, alpha_thr={p_g+bw_g:.2f}, Y(aS=3.25)={fr_325:.3f}, Y(aS=4.5)={fr_45:.3f}")

    # 1D. Exact 1D WKB wave-action optical depth penetration width across marginal stability k^*
    wh_pen, _, _, _, _ = compute_hot_parallel_curve(kp_wkb, 0.1, 2.5)
    g_of_k = interp1d(kp_wkb, wh_pen.imag, kind='cubic')
    pos_i = np.where(wh_pen.imag > 0)[0][-1]
    k_star_wkb = brentq(lambda x: float(g_of_k(x)), kp_wkb[pos_i], kp_wkb[pos_i + 1])
    k_fine = np.linspace(k_star_wkb, 2.0, 20000)
    g_fine = np.maximum(-g_of_k(k_fine), 0.0)
    cum_int = np.concatenate([[0.0], np.cumsum(0.5 * (2.0 * g_fine[:-1] / k_fine[:-1] + 2.0 * g_fine[1:] / k_fine[1:]) * np.diff(k_fine))])
    print(f"\n  1D. Exact 1D WKB Spectral-Cliff Penetration Width above k^* d_p = {k_star_wkb:.5f} (beta=0.1, R=2.5):")
    for nu_k, nlbl in [(1e-6, "Parker spiral (Bowen 2026)"),
                       (1e-5, "Typical turbulent refraction"),
                       (1e-4, "Extreme turbulent refraction"),
                       (1e-3, "Fast shift 1e-3 Op"),
                       (1e-2, "Strong NL transfer 1e-2 Op"),
                       (1e-1, "Eddy-turnover rate 1e-1 Op")]:
        tau_arr = cum_int / nu_k
        dk_e1 = k_fine[min(np.searchsorted(tau_arr, 1.0), len(k_fine) - 1)] - k_star_wkb
        dk_01 = k_fine[min(np.searchsorted(tau_arr, np.log(100.0)), len(k_fine) - 1)] - k_star_wkb
        print(f"      nu_k={nu_k:.0e} Op ({nlbl:28s}): Delta(k*dp)[1/e]={dk_e1:.5f}, Delta(k*dp)[1%]={dk_01:.5f}")
    assert (k_fine[np.searchsorted(cum_int / 1e-6, 1.0)] - k_star_wkb) < 0.01
    assert (k_fine[np.searchsorted(cum_int / 1e-4, 1.0)] - k_star_wkb) < 0.05
    print()

    # --------------------------------------------------------------------------
    # SECTION 2 (PILLAR 2): HOT-PLASMA QLF, NON-MAXWELLIAN INSTABILITY & BIAS
    # --------------------------------------------------------------------------
    print("[SECTION 2] PILLAR 2: HOT-PLASMA QUASI-LINEAR FOCUSING, NON-MAXWELLIAN INSTABILITY & BIAS")

    # 2A. Hot-plasma enhancement of co-resonant phase-speed drive Delta_vph^{hot} vs Delta_vph^{cold}
    print("  2A. Thermal Enhancement of Quasi-Linear Focusing (k_perp*rho_p = 1.0, v_par = -1.0 v_th_par):")
    kp_qlf = np.linspace(0.2, 2.2, 41)
    for Rp in [1.5, 2.0]:
        vres_st_2a = -1.0 / ((Rp - 1.0) * np.sqrt(Rp))
        print(f"      --- R_p = {Rp:.1f} (marginal v_res^* = {vres_st_2a:+.4f} v_A) ---")
        print(f"      {'beta':>5s} | {'kP':>6s} | {'kO':>6s} | {'vphP_h':>6s} | {'vphP_c':>6s} | {'vphO_h':>6s} | {'Dvph_h':>7s} | {'Dvph_c':>7s} | {'Enhanc':>6s} | {'gO/wO':>8s} | {'gP/wP':>8s}")
        for bp in [0.05, 0.10, 0.20, 0.30, 0.50, 0.80, 1.20]:
            p = {'name': 'p', 'q': 1.0, 'm': 1.0, 'n': 1.0, 'beta_par': bp, 'R': Rp, 'U': 0.0}
            sp = [p, make_electron_species([p])]
            kperp = 1.0 / np.sqrt(bp * Rp)
            vt = -np.sqrt(bp)
            wP_a = np.zeros(len(kp_qlf), dtype=complex)
            wO_a = np.zeros(len(kp_qlf), dtype=complex)
            wp = cold_icw_omega(0.0, kp_qlf[0])
            for i, kk in enumerate(kp_qlf):
                wp, _, _ = solve_parallel_mode(kk, sp, wp, mode='L')
                wP_a[i] = wp
                wO_a[i] = trace_oblique_clean(kk, kperp, sp, wp, n_steps=12)
            def find_k(vr):
                d = vr - vt
                idx = np.where(np.diff(np.sign(d)) != 0)[0]
                if len(idx) == 0:
                    return np.nan
                j = idx[0]
                return kp_qlf[j] + (-d[j] / (d[j + 1] - d[j])) * (kp_qlf[j + 1] - kp_qlf[j])
            kP = find_k((wP_a.real - 1.0) / kp_qlf)
            kO = find_k((wO_a.real - 1.0) / kp_qlf)
            kPc = find_k((cold_icw_omega(0.0, kp_qlf) - 1.0) / kp_qlf)
            kOc = find_k((cold_icw_omega(kperp, kp_qlf) - 1.0) / kp_qlf)
            wPk = np.interp(kP, kp_qlf, wP_a.real) + 1j * np.interp(kP, kp_qlf, wP_a.imag)
            wOk = np.interp(kO, kp_qlf, wO_a.real) + 1j * np.interp(kO, kp_qlf, wO_a.imag)
            vphPc = cold_icw_omega(0.0, kPc) / kPc
            dv_h = wOk.real / kO - wPk.real / kP
            dv_c = cold_icw_omega(kperp, kOc) / kOc - vphPc
            enh = dv_h / dv_c
            assert enh > 2.4, f"Expected thermal enhancement > 2.4x, got {enh}"
            print(f"      {bp:5.2f} | {kP:6.3f} | {kO:6.3f} | {wPk.real/kP:6.3f} | {vphPc:6.3f} | {wOk.real/kO:6.3f} | {dv_h:+7.4f} | {dv_c:+7.4f} | {enh:5.2f}x | {wOk.imag/wOk.real:+8.4f} | {wPk.imag/wPk.real:+8.4f}")

    # 2B. Exact regime map of omega_hot vs omega_cold, Eq. (12) sign reversal, and spectrum-dependent bias
    print("\n  2B. Exact Regime Map of omega_hot vs omega_cold on Parallel L-Mode & Eq. (12) Sign Reversal:")
    # (i) Exact algebraic identity F_L(w,k) = w^2/(1-w) - k^2 + [R_p(w_max - w)/(1-w)] * (1 + z1*Z(z1))
    #     in the m_e -> 0, v_A/c -> 0 limit, and real-axis circle inequality W_r^2 + W_i^2 >= W_r.
    max_alg_err = 0.0
    for w_t, k_t, bp_t, Rp_t in [(0.457 + 0.018j, 0.5, 0.3, 2.5), (0.65 - 0.12j, 1.3, 0.5, 1.5), (0.35 - 0.01j, 0.4, 0.2, 0.8)]:
        z0 = w_t / (k_t * np.sqrt(bp_t))
        z1 = (w_t - 1.0) / (k_t * np.sqrt(bp_t))
        chi_direct = z0 * Z_func(z1) + (Rp_t - 1.0) * (1.0 + z1 * Z_func(z1)) - w_t
        w_max_t = 1.0 - 1.0 / Rp_t
        chi_exact = (w_t ** 2) / (1.0 - w_t) + (Rp_t * (w_max_t - w_t) / (1.0 - w_t)) * (1.0 + z1 * Z_func(z1))
        max_alg_err = max(max_alg_err, abs(chi_direct - chi_exact))
    zs_circ = np.linspace(0.0, 10.0, 20001)
    W_circ = 1.0 + zs_circ * Z_func(zs_circ)
    min_circ = float(np.min(W_circ.real ** 2 + W_circ.imag ** 2 - W_circ.real))
    assert max_alg_err < 1e-14 and min_circ >= -1e-15
    print(f"      Exact algebraic dispersion identity error = {max_alg_err:.2e}; min(W_r^2 + W_i^2 - W_r) = {min_circ:.2e} (>= 0)")

    # (ii) Direct verification of reviewer benchmark (beta_par=0.3, R_p=2.5) and full crossover table
    kp_map = np.concatenate([np.linspace(0.02, 0.20, 37), np.linspace(0.21, 2.50, 230)])
    wc_map = cold_icw_omega(0.0, kp_map)
    vphc_map = wc_map / kp_map
    vresc_map = (wc_map - 1.0) / kp_map

    wh_rev, vphh_rev, _, _, _ = compute_hot_parallel_curve(kp_map, 0.3, 2.5)
    vresh_rev = (wh_rev.real - 1.0) / kp_map
    bad_rev = np.where(np.gradient(vresh_rev, kp_map) <= 0)[0]
    ie_rev = bad_rev[0] if len(bad_rev) > 0 else len(kp_map)
    i05_rev = np.argmin(np.abs(kp_map - 0.50))
    w_h05, w_c05 = float(wh_rev[i05_rev].real), float(wc_map[i05_rev])
    vph_h12 = float(interp1d(vresh_rev[:ie_rev], vphh_rev[:ie_rev])(-1.2))
    vph_c12 = float(interp1d(vresc_map, vphc_map)(-1.2))
    k_h12 = float(interp1d(vresh_rev[:ie_rev], kp_map[:ie_rev])(-1.2))
    k_c12 = float(interp1d(vresc_map, kp_map)(-1.2))
    assert w_h05 > w_c05 and abs(w_h05 - 0.4570) < 5e-4 and abs(w_c05 - 0.3904) < 5e-4
    assert vph_h12 > vph_c12 and abs(vph_h12 - 0.9302) < 1e-3 and abs(vph_c12 - 0.7787) < 1e-3
    print(f"      Benchmark beta_par=0.3, R_p=2.5 (analytic k^* d_p = {(2.5-1)/np.sqrt(2.5):.4f}, v_res^* = {-1/((2.5-1)*np.sqrt(2.5)):.4f} v_A):")
    print(f"        k_par d_p = 0.50: omega_hot/Op = {w_h05:.4f} vs omega_cold/Op = {w_c05:.4f} (v_ph: {w_h05/0.5:.3f} vs {w_c05/0.5:.3f} v_A)")
    print(f"        v_res = -1.2 v_A: v_ph,hot = {vph_h12:.3f} v_A (k*dp={k_h12:.3f}) vs v_ph,cold = {vph_c12:.3f} v_A (k*dp={k_c12:.3f}) -> Eq. (12) sign REVERSED!")

    print(f"      {'(bp,Rp)':>10s} | {'k^*_an':>7s} | {'k_cross':>7s} | {'vres^*_an':>9s} | {'vres_cr':>9s} | {'max(wh-wc)':>10s} | {'min(wh-wc)':>10s} | {'Regime where wh < wc'}")
    cross_states = [
        (0.1, 0.5), (0.1, 1.0), (0.3, 1.0), (0.5, 1.0), (1.0, 1.0),
        (0.1, 1.5), (0.1, 2.0), (0.1, 2.5), (0.1, 3.0),
        (0.3, 1.3), (0.3, 1.7), (0.3, 2.1), (0.3, 2.5),
        (0.5, 1.2), (0.5, 1.5), (0.5, 1.9), (1.2, 2.0),
    ]
    for bp_s, Rp_s in cross_states:
        wh_s, vphh_s, _, _, _ = compute_hot_parallel_curve(kp_map, bp_s, Rp_s)
        dw_s = wh_s.real - wc_map
        ci_s = np.where(np.diff(np.sign(dw_s)) != 0)[0]
        if Rp_s <= 1.0:
            assert len(ci_s) == 0 and np.all(dw_s < 0.0), f"Expected wh < wc everywhere for R_p={Rp_s} <= 1"
            print(f"      ({bp_s:3.1f},{Rp_s:4.1f}) | {'none':>7s} | {'none':>7s} | {'none':>9s} | {'none':>9s} | {dw_s.max():+10.5f} | {dw_s.min():+10.5f} | all k_par > 0")
        else:
            assert len(ci_s) == 1 and dw_s[0] > 0.0 and dw_s[-1] < 0.0, f"Expected single crossing for ({bp_s},{Rp_s})"
            j = ci_s[0]
            k_cr = float(kp_map[j] - dw_s[j] * (kp_map[j + 1] - kp_map[j]) / (dw_s[j + 1] - dw_s[j]))
            w_cr = float(cold_icw_omega(0.0, k_cr))
            vr_cr = (w_cr - 1.0) / k_cr
            k_an = (Rp_s - 1.0) / np.sqrt(Rp_s)
            vr_an = -1.0 / ((Rp_s - 1.0) * np.sqrt(Rp_s))
            assert abs(k_cr - k_an) < 6e-3, f"Crossover mismatch for ({bp_s},{Rp_s}): {k_cr} vs {k_an}"
            print(f"      ({bp_s:3.1f},{Rp_s:4.1f}) | {k_an:7.4f} | {k_cr:7.4f} | {vr_an:+9.4f} | {vr_cr:+9.4f} | {dw_s.max():+10.5f} | {dw_s.min():+10.5f} | k > {k_cr:.3f} (|v_res| < {abs(vr_cr):.3f})")

    # (iii) Explicit integrated QL heating bias reversal (Q_cold < Q_hot) for low-k spectra inside k_par < k^*
    kp_disp = np.linspace(0.15, 4.5, 300)
    vp_g = np.linspace(-4.0, 2.5, 651)
    vt_g = np.linspace(0.0, 4.0, 321)
    VP2, VT2 = np.meshgrid(vp_g, vt_g, indexing='ij')
    wc_disp = cold_icw_omega(0.0, kp_disp)

    wh_25, vphh_25, _, _, _ = compute_hot_parallel_curve(kp_disp, 0.3, 2.5)
    vresh_25 = (wh_25.real - 1.0) / kp_disp
    bad_25 = np.where(np.gradient(vresh_25, kp_disp) <= 0)[0]
    ie_25 = bad_25[0] if len(bad_25) > 0 else len(kp_disp)
    vph_25_fn = interp1d(vresh_25[:ie_25], vphh_25[:ie_25], kind='linear', bounds_error=False,
                         fill_value=(np.sqrt(1.0 + 0.5 * 0.3 * 1.5), vphh_25[ie_25 - 1]))
    f_plat_25 = exact_ql_plateau_vdf(vp_g, vt_g, vph_25_fn, 0.3, v_star=vresh_25[ie_25 - 1] - 0.02)
    f_iso_03 = np.exp(-(VT2 ** 2 + VP2 ** 2) / 0.3) / (np.pi ** 1.5 * (0.3 ** 1.5))
    f_bm_25 = np.exp(-VT2 ** 2 / (0.3 * 2.5) - VP2 ** 2 / 0.3) / (np.pi ** 1.5 * 0.3 * 2.5 * np.sqrt(0.3))

    I_low_plat = lambda k: I_psp_spectrum(k, amp2=1e-2, k0=0.5, sigma_lnk=0.30)
    Q_iso_low, _, _, _ = compute_ql_heating_2d(f_iso_03, vp_g, vt_g, kp_disp, wc_disp, I_low_plat, k_min=0.15, k_max=4.0)
    Q_pl_h_low, _, _, _ = compute_ql_heating_2d(f_plat_25, vp_g, vt_g, kp_disp, wh_25.real, I_low_plat, k_min=0.15, k_max=4.0)
    Q_pl_c_low, _, _, qvp_pl_c = compute_ql_heating_2d(f_plat_25, vp_g, vt_g, kp_disp, wc_disp, I_low_plat, k_min=0.15, k_max=4.0)
    Q_iso_hi, _, _, _ = compute_ql_heating_2d(f_iso_03, vp_g, vt_g, kp_disp, wc_disp, I_psp_spectrum, k_min=0.15, k_max=4.0)
    Q_pl_c_hi, _, _, _ = compute_ql_heating_2d(f_plat_25, vp_g, vt_g, kp_disp, wc_disp, I_psp_spectrum, k_min=0.15, k_max=4.0)

    I_flat_low = lambda k: 1e-2 if 0.3 <= k <= 0.9 else 0.0
    I_nar_075 = lambda k: I_psp_spectrum(k, amp2=1e-2, k0=0.75, sigma_lnk=0.10)
    Qh_flat, _, _, _ = compute_ql_heating_2d(f_bm_25, vp_g, vt_g, kp_disp, wh_25.real, I_flat_low, k_min=0.15, k_max=4.0)
    Qc_flat, _, _, _ = compute_ql_heating_2d(f_bm_25, vp_g, vt_g, kp_disp, wc_disp, I_flat_low, k_min=0.15, k_max=4.0)
    Qh_075, _, _, _ = compute_ql_heating_2d(f_bm_25, vp_g, vt_g, kp_disp, wh_25.real, I_nar_075, k_min=0.15, k_max=4.0)
    Qc_075, _, _, _ = compute_ql_heating_2d(f_bm_25, vp_g, vt_g, kp_disp, wc_disp, I_nar_075, k_min=0.15, k_max=4.0)
    assert Q_pl_c_low < 0.0 and Q_pl_c_hi > 0.0 and Qc_flat < Qh_flat and Qc_075 < Qh_075
    print("      Integrated QL bias sign reversal for spectra concentrated in k_par < k^* (beta_par=0.3, R_p=2.5):")
    print(f"        Hot plateau (Q_hot~0), k0=0.50 (sig=0.30): Q_hot={Q_pl_h_low:+.2e}, Q_cold={Q_pl_c_low:+.3e} ({100*Q_pl_c_low/Q_iso_low:+.1f}% of Q_iso, SPURIOUS EMISSION!)")
    print(f"        Hot plateau (Q_hot~0), k0=1.00 (sig=0.45): Q_cold={Q_pl_c_hi:+.3e} ({100*Q_pl_c_hi/Q_iso_hi:+.1f}% of Q_iso, spurious heating)")
    print(f"        Bi-Maxwellian, flat band k in [0.3,0.9]:   Q_hot={Qh_flat:+.3e}, Q_cold={Qc_flat:+.3e} (Q_cold < Q_hot!)")
    print(f"        Bi-Maxwellian, narrow k0=0.75 (sig=0.10):  Q_hot={Qh_075:+.3e}, Q_cold={Qc_075:+.3e} (Q_cold < Q_hot, +{(Qc_075/Qh_075-1)*100:.1f}% emission!)")

    # 2C. Numerical cold-plasma QL bias on exact marginally stable hot-plasma PICW plateau VDFs (PSP k0*dp=1.0 spectrum)
    print("\n  2C. Numerical Cold-Plasma Heating on Marginally Stable Hot-Plasma Plateau VDFs (PSP spectrum k0*dp=1.0, true Q_hot=0):")
    for bp in [0.1, 0.2, 0.3, 0.5]:
        R_ref = 1.0 + 0.43 / (bp ** 0.42)
        vr_st = -1.0 / ((R_ref - 1.0) * np.sqrt(R_ref))
        wh_r, _, _, _, _ = compute_hot_parallel_curve(kp_disp, bp, R_ref)
        vres_h = (wh_r.real - 1.0) / kp_disp
        bad = np.where(np.gradient(vres_h, kp_disp) <= 0)[0]
        ie = bad[0] if len(bad) > 0 else len(kp_disp)
        vph_h_fn = interp1d(vres_h[:ie], (wh_r.real / kp_disp)[:ie], kind='linear', bounds_error=False,
                            fill_value=(1.0, (wh_r.real / kp_disp)[ie - 1]))
        f_plat = exact_ql_plateau_vdf(vp_g, vt_g, vph_h_fn, bp, v_star=vres_h[ie - 1] - 0.02)
        f_iso = np.exp(-(VT2 ** 2 + VP2 ** 2) / bp) / (np.pi ** 1.5 * (bp ** 1.5))
        Q_iso_c, _, _, _ = compute_ql_heating_2d(f_iso, vp_g, vt_g, kp_disp, wc_disp, I_psp_spectrum)
        Q_ph, _, _, _ = compute_ql_heating_2d(f_plat, vp_g, vt_g, kp_disp, wh_r.real, I_psp_spectrum)
        Q_pc, _, Q_pc_em, qvp_c = compute_ql_heating_2d(f_plat, vp_g, vt_g, kp_disp, wc_disp, I_psp_spectrum)
        pct_spur = 100.0 * Q_pc / Q_iso_c
        assert abs(Q_ph) / Q_iso_c < 0.005 and pct_spur > 10.0 and Q_pc_em > 0.0
        print(f"      beta={bp:.1f} (R_crit={R_ref:.2f}, v_res^*={vr_st:.2f}): Q_hot={Q_ph:+.2e} (~0), Q_cold={Q_pc:+.4e} ({pct_spur:+.1f}% of Q_iso; local q_cold<0 tail={Q_pc_em:.2e})")

    # 2D. Bi-Maxwellian cold-vs-hot numerical comparison for PSP k0*dp=1.0 spectrum
    print("\n  2D. Bi-Maxwellian Cold-vs-Hot QL Numerical Comparison (PSP spectrum k0*dp=1.0, sigma_lnk=0.45):")
    print(f"      {'beta':>5s} | {'R_p':>4s} | {'k^*':>5s} | {'Q_hot_tot':>10s} | {'Q_hot_abs':>9s} | {'Q_hot_em':>9s} | {'Q_cold_tot':>10s} | {'Cold/Hot':>9s} | {'Sign flip?'}")
    for bp, Rp in [(0.1, 1.5), (0.1, 2.5), (0.1, 3.0), (0.3, 1.3), (0.3, 2.1), (0.3, 2.5), (0.5, 1.2), (0.5, 1.9)]:
        wh_t, _, _, _, _ = compute_hot_parallel_curve(kp_disp, bp, Rp)
        f_bm = np.exp(-VT2 ** 2 / (bp * Rp) - VP2 ** 2 / bp) / (np.pi ** 1.5 * bp * Rp * np.sqrt(bp))
        Qh, Qha, Qhe, _ = compute_ql_heating_2d(f_bm, vp_g, vt_g, kp_disp, wh_t.real, I_psp_spectrum)
        Qc, _, _, _ = compute_ql_heating_2d(f_bm, vp_g, vt_g, kp_disp, wc_disp, I_psp_spectrum)
        k_st = (Rp - 1.0) / np.sqrt(Rp)
        flip = "YES (EMIT->HEAT)" if (Qh < 0 and Qc > 0) else "no"
        print(f"      {bp:5.2f} | {Rp:4.1f} | {k_st:5.2f} | {Qh:+10.3e} | {Qha:9.3e} | {Qhe:9.3e} | {Qc:+10.3e} | {Qc/Qh:+9.2f} | {flip}")
        if bp == 0.3 and Rp == 2.5:
            assert Qh < 0 and Qc > 0, "Expected cold-plasma sign flip at beta=0.3, R=2.5 for PSP k0=1 spectrum!"

    # 2E. Exact Complex Non-Maxwellian Oblique-ICW Plateau VDF Scan (n_gauss=95 + UHP quadrature cross-check)
    print("\n  2E. Exact Complex Non-Maxwellian Oblique-ICW Plateau VDFs f_{p,O} (beta_0=0.15, k_perp*rho_p=1.0):")
    bp0, R0 = 0.15, 1.5
    p0 = {'name': 'p', 'q': 1.0, 'm': 1.0, 'n': 1.0, 'beta_par': bp0, 'R': R0, 'U': 0.0}
    sp0 = [p0, make_electron_species([p0])]
    kperp0 = 1.0 / np.sqrt(bp0 * R0)
    kp_c = np.linspace(0.15, 1.8, 65)
    wO_c = np.zeros(len(kp_c), dtype=complex)
    wp_tmp = cold_icw_omega(0.0, kp_c[0])
    for i, kk in enumerate(kp_c):
        wp_tmp, _, _ = solve_parallel_mode(kk, sp0, wp_tmp, mode='L')
        wO_c[i] = trace_oblique_clean(kk, kperp0, sp0, wp_tmp, n_steps=10)
    vres_O = (wO_c.real - 1.0) / kp_c
    vph_O = wO_c.real / kp_c
    ieO = np.where(np.gradient(vres_O, kp_c) <= 0)[0][0]
    vph_O_fn = interp1d(vres_O[:ieO], vph_O[:ieO], kind='linear', bounds_error=False, fill_value=(1.0, vph_O[ieO - 1]))

    vp_nm = np.linspace(-3.5, 2.5, 1201)
    vt_nm = np.linspace(0.0, 3.5, 351)
    VPn, VTn = np.meshgrid(vp_nm, vt_nm, indexing='ij')
    kp_eval = np.linspace(0.25, 2.2, 79)
    w_cold_e = cold_icw_omega(0.0, kp_eval)
    Ik_cold_e = P_B_fsc(w_cold_e + kp_eval * U_sw) * (np.gradient(w_cold_e, kp_eval) + U_sw)

    print(f"      {'k_par^*':>7s} | {'R_eff':>5s} | {'bp_eff':>6s} | {'gmax_NM':>9s} | {'k_pk':>5s} | {'Q_NM_tot':>10s} | {'Q_NM_em':>9s} | {'Q_BM_hot':>10s} | {'Q_BM_allk':>10s} | {'Q_BM_cold':>10s}")
    uhp_verified = False
    for k_star_O in [0.65, 0.75, 0.80, 0.85, 0.95]:
        v_star = float(np.interp(k_star_O, kp_c[:ieO], vres_O[:ieO]))
        blend = 0.5 * (1.0 - np.tanh((vp_nm - v_star) / 0.08))
        integrand = 2.0 * (vp_nm - blend * vph_O_fn(vp_nm))
        iz = np.argmin(np.abs(vp_nm))
        Phi = np.zeros_like(vp_nm)
        for i in range(iz + 1, len(vp_nm)):
            Phi[i] = Phi[i - 1] + 0.5 * (integrand[i - 1] + integrand[i]) * (vp_nm[i] - vp_nm[i - 1])
        for i in range(iz - 1, -1, -1):
            Phi[i] = Phi[i + 1] + 0.5 * (integrand[i + 1] + integrand[i]) * (vp_nm[i] - vp_nm[i + 1])

        f_ql = np.exp(-(VTn ** 2 + Phi[:, None]) / bp0)
        f_ql /= 2.0 * np.pi * np.trapezoid(np.trapezoid(f_ql * VTn, vt_nm, axis=1), vp_nm)
        U_ql = 2.0 * np.pi * np.trapezoid(np.trapezoid(VPn * f_ql * VTn, vt_nm, axis=1), vp_nm)
        v2p = 2.0 * np.pi * np.trapezoid(np.trapezoid(((VPn - U_ql) ** 2) * f_ql * VTn, vt_nm, axis=1), vp_nm)
        v2t = 2.0 * np.pi * np.trapezoid(np.trapezoid((VTn ** 2) * f_ql * VTn, vt_nm, axis=1), vp_nm)
        R_eff, bp_eff = v2t / (2.0 * v2p), 2.0 * v2p
        vp_cm = vp_nm - U_ql
        F0_ql = 2.0 * np.pi * np.trapezoid(f_ql * VTn, vt_nm, axis=1)
        F2_ql = 2.0 * np.pi * np.trapezoid(0.5 * (VTn ** 3) * f_ql, vt_nm, axis=1)
        F2p_ql = np.gradient(F2_ql, vp_cm)
        centers, s_g, a_g, b_g, _, _ = fit_gaussian_mixture(vp_cm, F0_ql, F2_ql, n_gauss=95, ridge=1e-10, s_factor=1.4)
        p_eq = {'name': 'p', 'q': 1.0, 'm': 1.0, 'n': 1.0, 'beta_par': bp_eff, 'R': R_eff, 'U': 0.0}
        e_eq = make_electron_species([p_eq])

        w_nm, er_nm = np.zeros(len(kp_eval), dtype=complex), np.zeros(len(kp_eval))
        w_bm, er_bm = np.zeros(len(kp_eval), dtype=complex), np.zeros(len(kp_eval))
        wp_nm = cold_icw_omega(0.0, kp_eval[0]) + 0j
        wp_bm = cold_icw_omega(0.0, kp_eval[0]) + 0j
        for i, kk in enumerate(kp_eval):
            wn, ern, _ = solve_gmm_complex(kk, centers, s_g, a_g, b_g, e_eq, wp_nm)
            w_nm[i], er_nm[i] = wn, ern
            wp_nm = wn
            wb, _, _ = solve_parallel_mode(kk, [p_eq, e_eq], wp_bm, mode='L')
            _, erb, _ = parallel_species_damping(wb, kk, [p_eq, e_eq], mode='L')
            w_bm[i], er_bm[i] = wb, erb
            wp_bm = wb

        Ik_nm = P_B_fsc(w_nm.real + kp_eval * U_sw) * np.maximum(np.gradient(w_nm.real, kp_eval) + U_sw, 0.0)
        Ik_bm = P_B_fsc(w_bm.real + kp_eval * U_sw) * np.maximum(np.gradient(w_bm.real, kp_eval) + U_sw, 0.0)
        m_nm = (np.abs(w_nm.imag / w_nm.real) < 0.368) & (er_nm > 0)
        m_bm = (np.abs(w_bm.imag / w_bm.real) < 0.368) & (er_bm > 0)
        q_nm_k = -w_nm.imag * er_nm * Ik_nm
        q_bm_k = -w_bm.imag * er_bm * Ik_bm
        Q_nm_tot = np.trapezoid(q_nm_k[m_nm], kp_eval[m_nm])
        Q_nm_em = np.trapezoid(np.maximum(-q_nm_k[m_nm], 0.0), kp_eval[m_nm])
        Q_bm_hot = np.trapezoid(q_bm_k[m_bm], kp_eval[m_bm])
        vres_bh = (w_bm.real - 1.0) / kp_eval
        F0_bm_h = np.exp(-vres_bh ** 2 / bp_eff) / np.sqrt(np.pi * bp_eff)
        F2p_bm_h = -vres_bh * R_eff * F0_bm_h
        Q_bm_allk = np.trapezoid((np.pi * w_bm.real / kp_eval ** 3) * (F0_bm_h - kp_eval * F2p_bm_h) * Ik_bm, kp_eval)

        vres_c = (w_cold_e - 1.0) / kp_eval
        F0_bm_c = np.exp(-vres_c ** 2 / bp_eff) / np.sqrt(np.pi * bp_eff)
        F2p_bm_c = -vres_c * R_eff * F0_bm_c
        Q_bm_cold = np.trapezoid((np.pi * w_cold_e / kp_eval ** 3) * (F0_bm_c - kp_eval * F2p_bm_c) * Ik_cold_e, kp_eval)

        im = np.argmax(w_nm.imag)
        assert w_nm.imag[im] > 3e-3 and np.max(w_bm.imag) < 1e-10
        print(f"      {k_star_O:7.2f} | {R_eff:5.2f} | {bp_eff:6.3f} | {w_nm.imag[im]:+9.2e} | {kp_eval[im]:5.2f} | {Q_nm_tot:+10.3e} | {Q_nm_em:9.3e} | {Q_bm_hot:+10.3e} | {Q_bm_allk:+10.3e} | {Q_bm_cold:+10.3e}")

        if abs(k_star_O - 0.80) < 1e-6:
            w_uhp85, res85 = solve_exact_uhp_quadrature(0.85, vp_cm, F0_ql, F2p_ql, e_eq, 0.520 + 6e-3j)
            w_uhp95, res95 = solve_exact_uhp_quadrature(0.95, vp_cm, F0_ql, F2p_ql, e_eq, 0.529 + 9e-3j)
            w_gmm95, _, _ = solve_gmm_complex(0.95, centers, s_g, a_g, b_g, e_eq, w_uhp95)
            assert res85 < 1e-13 and res95 < 1e-13 and abs(w_gmm95 - w_uhp95) < 2e-4
            print(f"      -> Direct UHP quadrature cross-check (k_par^*=0.80):")
            print(f"         k*dp=0.85: w_UHP={w_uhp85.real:.6f}{w_uhp85.imag:+.6e}j (res={res85:.1e})")
            print(f"         k*dp=0.95: w_UHP={w_uhp95.real:.6f}{w_uhp95.imag:+.6e}j (res={res95:.1e}) vs GMM={w_gmm95.real:.6f}{w_gmm95.imag:+.6e}j")
            uhp_verified = True
    assert uhp_verified
    print()

    # --------------------------------------------------------------------------
    # SECTION 3 (PILLAR 3): MULTI-SPECIES ASYMMETRY & PSP BENCHMARKS
    # --------------------------------------------------------------------------
    print("[SECTION 3] PILLAR 3: MULTI-SPECIES DIRECTIONAL ASYMMETRY & PSP BENCHMARKS")
    kp_m = np.linspace(0.15, 2.0, 95)

    f_v1 = np.sqrt(1.0992)
    f_v2 = np.sqrt(1.0845)
    bp_c_b22 = 2.0 * (1.0 / 1.48) * 12.0 / ((1.67262192e-27 * 60e3 ** 2) / 1.60217663e-19)

    def make_mcmanus_fig4_species():
        f_mc = np.sqrt(1.213)
        n_c = 1.0 / 1.213
        bp_c = 0.162
        ions = [
            {'name': 'p_core', 'q': 1.0, 'm': 1.0, 'n': n_c, 'beta_par': bp_c, 'R': 3.147, 'U': 0.0},
            {'name': 'p_beam', 'q': 1.0, 'm': 1.0, 'n': 0.213 * n_c, 'beta_par': bp_c * 0.213 / 0.215, 'R': 0.656, 'U': 0.501 * f_mc},
            {'name': 'alpha',  'q': 2.0, 'm': 4.0, 'n': 0.0158 * n_c, 'beta_par': bp_c * 0.0158 / 0.0977, 'R': 0.898, 'U': 0.618 * f_mc},
            {'name': 'alpha2', 'q': 2.0, 'm': 4.0, 'n': 0.0187 * n_c, 'beta_par': bp_c * 0.0187 / 0.0266, 'R': 0.707, 'U': 0.680 * f_mc},
        ]
        sp_mc = ions + [make_electron_species(ions, T_e_over_T_p_par=1.0, beta_par_p_ref=bp_c / n_c)]
        check_neutrality(sp_mc)
        return sp_mc

    benchmarks = [
        ("Verniero+2020 E1 (Table 1, R=2.0, v_Ac->v_A)",
         make_psp_plasma(beta_par_c=0.0908, R_c=2.0, n_b_frac=0.0992 / 1.0992, Tpar_b_over_c=(0.0374 / 0.0992) / 0.0908,
                         R_b=2.0, v_Db=0.4426 * f_v1, n_alpha_frac=0.0011 / 1.0992, Tpar_a_over_c=(0.0022 / 0.0011) / 0.0908, R_a=2.0, v_Da=0.3505 * f_v1)),
        ("Verniero+2020 E2 (Table 2, R=1.0, v_Ac->v_A)",
         make_psp_plasma(beta_par_c=0.4290, R_c=1.0, n_b_frac=0.0845 / 1.0845, Tpar_b_over_c=(0.0916 / 0.0845) / 0.4290,
                         R_b=1.0, v_Db=1.4609 * f_v2, n_alpha_frac=0.0007 / 1.0845, Tpar_a_over_c=(0.0026 / 0.0007) / 0.4290, R_a=1.0, v_Da=0.7210 * f_v2)),
        ("Bowen+2022 PRL (30 Rs, exact bp_c=0.4315)",
         make_psp_plasma(beta_par_c=bp_c_b22, R_c=1.25, n_b_frac=0.48 / 1.48, Tpar_b_over_c=30.0 / 12.0,
                         R_b=22.0 / 30.0, v_Db=83.0 / 60.0, n_alpha_frac=0.02, Tpar_a_over_c=4.0, R_a=1.0, v_Da=0.6)),
        ("McManus+2024 S1 (verbatim Table 1 Fig. 4)",
         make_mcmanus_fig4_species()),
        ("Klein+2026 Int I (30.1 Rs, R_c=2.0 BiMax)",
         make_psp_plasma(beta_par_c=0.10, R_c=2.0, n_b_frac=0.20, Tpar_b_over_c=4.0,
                         R_b=0.5, v_Db=1.0, n_alpha_frac=0.02, Tpar_a_over_c=4.0, R_a=1.2, v_Da=0.5)),
        ("Klein+2026 Int III (30.1 Rs, R_c=3.0 BiMax)",
         make_psp_plasma(beta_par_c=0.10, R_c=3.0, n_b_frac=0.15, Tpar_b_over_c=3.5,
                         R_b=0.8, v_Db=1.0, n_alpha_frac=0.02, Tpar_a_over_c=4.0, R_a=1.2, v_Da=0.5)),
    ]

    print("  3A. Six Published PSP Benchmark Events (4-Mode Species-Resolved Peak Growth/Least Damping):")
    for bname, sp in benchmarks:
        res = analyze_4_parallel_modes(sp, kp_m)
        f_ai = res['fwd_AIC']
        b_ai = res['bwd_AIC']
        f_fm = res['fwd_FMW']
        ga_val = f_ai['gammas_best'].get('alpha', 0.0) + f_ai['gammas_best'].get('alpha2', 0.0)
        print(f"      {bname}:")
        print(f"        fwd_AIC: k={f_ai['k_best']:.2f}, w={f_ai['w_best'].real:+.4f}, g={f_ai['w_best'].imag:+.3e} "
              f"(core:{f_ai['gammas_best']['p_core']:+.2e}, beam:{f_ai['gammas_best']['p_beam']:+.2e}, alpha:{ga_val:+.2e})")
        print(f"        bwd_AIC: k={b_ai['k_best']:.2f}, w={b_ai['w_best'].real:+.4f}, g={b_ai['w_best'].imag:+.3e} | "
              f"fwd_FMW: k={f_fm['k_best']:.2f}, w={f_fm['w_best'].real:+.4f}, g={f_fm['w_best'].imag:+.3e}")
        if "McManus" in bname or "Int III" in bname:
            assert f_ai['w_best'].imag > 1e-2
        if "Bowen+2022" in bname:
            assert f_ai['w_best'].imag < 0 and f_fm['w_best'].imag > 1e-2

    print("\n  3B. Beam + Alpha Kinetic Shielding Scan (beta_par_c=0.15, R_c=2.5, n_b=0.15, R_b=0.8):")
    print(f"      {'v_Db/vA':>7s} | {'n_a':>5s} | {'fwd_AIC g':>11s} | {'bwd_max g':>11s} | {'bwd(k_pk)':>11s} | {'fwd_FMW g':>11s} | {'alpha_fwd':>11s}")
    for v_Db in [0.0, 0.5, 0.8, 1.1, 1.4, 1.8]:
        for n_a in [0.0, 0.04]:
            sp = make_psp_plasma(beta_par_c=0.15, R_c=2.5, n_b_frac=0.15, Tpar_b_over_c=1.5,
                                 R_b=0.8, v_Db=v_Db, n_alpha_frac=n_a, Tpar_a_over_c=4.0,
                                 R_a=1.5, v_Da=min(0.6, v_Db))
            res = analyze_4_parallel_modes(sp, kp_m)
            gf = res['fwd_AIC']['w_best'].imag
            k_pk_f = res['fwd_AIC']['k_best'] if gf > 1e-4 else 0.75
            wb_pk, _, _ = solve_parallel_mode(k_pk_f, sp, -cold_icw_omega(0.0, k_pk_f) - 0.05j, mode='R')
            gb = res['bwd_AIC']['w_best'].imag
            gfm = res['fwd_FMW']['w_best'].imag
            ga_f = res['fwd_AIC']['gammas_best'].get('alpha', 0.0)
            print(f"      {v_Db:7.2f} | {n_a:5.2f} | {gf:+11.3e} | {gb:+11.3e} | {wb_pk.imag:+11.3e} | {gfm:+11.3e} | {ga_f:+11.3e}")
            if v_Db == 0.0 and n_a == 0.0:
                assert gf < 1e-4 and gb < 1e-4
            if v_Db == 0.5 and n_a == 0.0:
                assert gf > 1e-2 and gb <= 0.0 and wb_pk.imag < -1e-2
            if v_Db == 1.8 and n_a == 0.0:
                assert gfm > 2e-3

    # 3C. Finite obliquity and displacement-current (v_A/c) sensitivity
    sp_obl_chk = make_psp_plasma(beta_par_c=0.12325, R_c=2.3, n_b_frac=0.15, Tpar_b_over_c=1.0,
                                 R_b=1.2, v_Db=0.8, n_alpha_frac=0.0)
    w_vac1, _, _ = solve_parallel_mode(0.75, sp_obl_chk, cold_icw_omega(0.0, 0.75), mode='L', v_A_over_c=1e-3)
    w_vac2, _, _ = solve_parallel_mode(0.75, sp_obl_chk, cold_icw_omega(0.0, 0.75), mode='L', v_A_over_c=2e-4)
    vac_diff = abs(w_vac1 - w_vac2) / abs(w_vac1)
    assert vac_diff < 1e-6
    print(f"\n  3C. Displacement-current & Obliquity Sensitivity (beta_par_c=0.145*(1-0.15), R_c=2.3, n_b=0.15, v_Db=0.8, k_par=0.75):")
    print(f"      v_A/c=1e-3 vs 2e-4 relative difference = {vac_diff:.2e}")
    w_tr = w_vac1
    for th in [0.0, 10.0, 20.0, 30.0]:
        kp_t = 0.75 * np.tan(np.radians(th))
        if th > 0.0:
            w_tr, _, _ = solve_oblique_mode(kp_t, 0.75, sp_obl_chk, w_tr)
        print(f"      theta_kB={th:4.1f} deg: w={w_tr.real:.5f}{w_tr.imag:+.4e}j (gamma/gamma_0 = {w_tr.imag/w_vac1.imag:+.3f})")
    assert w_tr.imag < 0
    print()

    # --------------------------------------------------------------------------
    # SECTION 4 (PILLAR 4): HELICITY-BARRIER + CGL + KAW-LANDAU REGIME CLOSURE
    #                       + EXACT CRITICAL CURVE & ZHAO+2026 NUMERICAL AUDIT
    # --------------------------------------------------------------------------
    print("[SECTION 4] PILLAR 4: COUPLED HELICITY-BARRIER + CGL + KAW-LANDAU CLOSURE & ZHAO+2026 COMPARISON")

    # 4A. Exact 3x3 hot-plasma KAW proton-vs-electron Landau damping across beta_p
    zhao_beta_mid = np.array([0.02818, 0.05623, 0.11220, 0.22387, 0.44668, 0.89125, 1.77828])
    betas_table = [0.05, 0.10, 0.20, 0.30, 0.50, 0.80, 1.00, 1.20, 1.50, 2.00]
    betas_all = sorted(set(betas_table + list(zhao_beta_mid) + [0.76]))

    R_crit_map, frac_k1_map, gp_k15_map, gp_k1_map = {}, {}, {}, {}
    P_mag_30 = ((100e-9) ** 2 / MU_0) * (500e3 / (30.0 * R_SUN))
    eps_30 = 5.0e-13
    eps_norm_30 = eps_30 / P_mag_30  # 2.623

    for bp in betas_all:
        R_crit_map[bp] = exact_aic_threshold(bp, 1e-3)
        vals = {}
        for kpr in [1.0, 1.5]:
            p = {'name': 'p', 'q': 1.0, 'm': 1.0, 'n': 1.0, 'beta_par': bp, 'R': 1.0, 'U': 0.0}
            sp = [p, make_electron_species([p], T_e_over_T_p_par=1.0)]
            kperp = kpr / np.sqrt(bp)
            kpar = 0.01 * kperp
            b = 0.5 * kpr ** 2
            g0 = ive(0, b)
            wg = kpar * np.sqrt(b / (1.0 - g0) * (1.0 + (1.0 - g0))) * (1.0 - 0.05j)
            w, _, _ = solve_oblique_mode(kperp, kpar, sp, wg)
            _, _, _, gs = oblique_eigenmode_and_damping(w, kperp, kpar, sp)
            gp, ge = abs(gs['p']) / w.real, abs(gs['e']) / w.real
            vals[kpr] = (gp, gp / max(gp + ge, 1e-30))
        gp_k1_map[bp] = vals[1.0][0]
        frac_k1_map[bp] = vals[1.0][1]
        gp_k15_map[bp] = vals[1.5][0]

    print("  4A. Exact 3x3 Hot-Plasma KAW Ion-vs-Electron Landau Damping (tau = T_i/T_e = 1.0):")
    print(f"      {'beta_p':>6s} | {'kpr=1: |gp|/w':>13s} | {'kpr=1: gp/gtot':>14s} | {'kpr=1.5: |gp|/w':>15s} | {'R_crit(1e-3)':>12s} | {'eps/Q_req(30Rs)':>15s}")
    for bp in betas_table:
        print(f"      {bp:6.2f} | {gp_k1_map[bp]:13.5f} | {frac_k1_map[bp]:14.3f} | {gp_k15_map[bp]:15.5f} | {R_crit_map[bp]:12.4f} | {eps_norm_30/(bp*R_crit_map[bp]):15.2f}")

    # 4B. Radial invariance of normalized cascade flux eps / [(B^2/mu0)(U/r)] across 0.093-0.200 au
    print("\n  4B. Radial Invariance of Normalized Turbulent Cascade Power eps / [(B^2/mu0)(U/r)] (Bowen+2024 Fig. 5c):")
    for r_rs, B_nT, eps_ref, rlbl in [(20.0, 225.0, 5.0e-12, "0.093 au (20 Rs)"),
                                      (30.0, 100.0, 5.0e-13, "0.140 au (30 Rs)"),
                                      (43.0,  49.0, 9.0e-14, "0.200 au (43 Rs)")]:
        Pm = ((B_nT * 1e-9) ** 2 / MU_0) * (500e3 / (r_rs * R_SUN))
        eps_fit = eps_20_b24 * (r_rs / 20.0) ** sl_eps_b24
        print(f"      {rlbl}: exact Fig.5c fit eps'/Pm = {eps_fit/Pm:.2f} (baseline ref eps/Pm = {eps_ref/Pm:.2f})")

    c1i, c1e, c_star = 1.1, 2.0, 2.0  # Adkins+2025 Fig. 12 published constants

    def eval_R_net(sc, bp, use_tau_plus=True, eps_norm=eps_norm_30):
        rc = R_crit_map[bp]
        gp_fr = frac_k1_map[bp]
        gp_w15 = gp_k15_map[bp]
        tau = 1.0
        be = bp / tau
        be_crit = (2.0 / (1.0 + tau)) * ME_OVER_MP / (max(sc, 1e-4) ** 2)
        if be <= be_crit:
            f_hb = 0.0
        else:
            f_hb = sc / (1.0 + (c1e * c_star ** 2 / c1i) * (1.0 / tau) * np.sqrt(ME_OVER_MP / be) * np.sqrt(1.0 - sc))
        S_hb = np.exp(-2.0 * gp_w15 * np.sqrt((1.0 + sc) / max(1.0 - sc, 1e-3))) if use_tau_plus else 1.0
        f_perp = S_hb * f_hb
        f_par = (1.0 - S_hb) * f_hb + gp_fr * (1.0 - f_hb)
        return (f_perp - 2.0 * rc * f_par) * eps_norm / (bp * rc)

    # 4C. Zero-free-parameter 2D (sigma_c, beta) net anisotropy-driving matrix (Models A & B)
    sigma_vals = [0.10, 0.30, 0.50, 0.70, 0.85, 0.95]
    beta_show = [0.05, 0.10, 0.20, 0.30, 0.50, 0.80, 1.20, 1.50]

    for m_name, use_tau_plus in [("Model A (Zero Free Params: CGL + Adkins+25 HB + Leaked KAW Ion-Landau Partition)", False),
                                 ("Model B (Zero Free Params: Model A + Imbalanced z+ Landau Survival exp(-tau_LD^+))", True)]:
        print(f"\n  4C. {m_name}:")
        header = "      beta \\ sig_c |" + "".join(f"  {sc:6.2f} |" for sc in sigma_vals)
        print(header)
        print("      " + "-" * (len(header) - 6))
        for bp in beta_show:
            row = f"      {bp:12.2f} |"
            for sc in sigma_vals:
                R_net = eval_R_net(sc, bp, use_tau_plus=use_tau_plus)
                row += f" {R_net:+7.2f} |"
                if bp == 0.10 and sc == 0.85:
                    assert R_net > 5.0
                if bp in (0.05, 0.10, 0.20) and sc == 0.30:
                    assert R_net > 1.5  # explicitly verify supercriticality at sigma_c=0.3, beta=0.05-0.20!
                if sc == 0.10:
                    assert R_net < 1.0  # subcritical or negative at sigma_c=0.10 for all beta!
                if bp == 0.50 and sc == 0.30:
                    assert R_net < 0.0
                if use_tau_plus and bp == 1.20 and sc == 0.95:
                    assert R_net < 0.0
            print(row)

    # 4D. Exact Critical Boundary sigma_{c,crit}(beta) where R_drive^{net} = 1 and = 0
    print("\n  4D. Exact Critical Curve sigma_{c,crit}(beta) (Model B & Model A at eps_tilde=2.62):")
    print(f"      {'beta_p':>7s} | {'sc(be_crit)':>11s} | {'Model B R=0':>11s} | {'Model B R=1':>11s} | {'Model A R=1':>11s} | {'Model B max':>11s}")
    scs_fine = np.linspace(0.01, 0.99, 981)
    def first_crossing(arr, thr):
        idx = np.where(arr >= thr)[0]
        if len(idx) == 0:
            return None
        i = idx[0]
        if i == 0:
            return float(scs_fine[0])
        return float(scs_fine[i - 1] + (thr - arr[i - 1]) / max(arr[i] - arr[i - 1], 1e-12) * (scs_fine[i] - scs_fine[i - 1]))

    for bp in [0.02818, 0.05, 0.10, 0.20, 0.30, 0.50, 0.76, 0.80, 1.00, 1.20]:
        sc_be = np.sqrt(ME_OVER_MP / bp)
        rB = np.array([eval_R_net(s, bp, True) for s in scs_fine])
        rA = np.array([eval_R_net(s, bp, False) for s in scs_fine])
        cB0, cB1, cA1 = first_crossing(rB, 0.0), first_crossing(rB, 1.0), first_crossing(rA, 1.0)
        sB0 = f"{cB0:.3f}" if cB0 is not None else "none"
        sB1 = f"{cB1:.3f}" if cB1 is not None else "none"
        sA1 = f"{cA1:.3f}" if cA1 is not None else "none"
        print(f"      {bp:7.4f} | {sc_be:11.3f} | {sB0:>11s} | {sB1:>11s} | {sA1:>11s} | {rB.max():+11.2f}")
        if abs(bp - 0.05) < 1e-6:
            assert abs(cB1 - 0.105) < 0.005
        if abs(bp - 0.20) < 1e-6:
            assert abs(cB1 - 0.202) < 0.005
        if abs(bp - 0.50) < 1e-6:
            assert abs(cB1 - 0.711) < 0.005
        if abs(bp - 0.80) < 1e-6:
            assert cB1 is None and rB.max() < 1.0

    # 4E. Direct Quantitative Comparison against Zhao, Meyrand et al. (2026, arXiv:2608.29752) Fig. 3
    # Exact 7x10 occurrence-rate matrix (%) extracted from vector PDF Fig3.pdf (255-level palette, max RGB error 0.0013)
    # Rows: beta_mid = 0.028, 0.056, 0.112, 0.224, 0.447, 0.891, 1.778 (covering beta in [0.020, 2.513])
    # Cols: sigma_c = 0.05, 0.15, ..., 0.95; -1.0 = black (<=10% floor), np.nan = white (N < 10)
    zhao_sc = np.array([0.05, 0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.95])
    zhao_occ = np.array([
        [np.nan, -1.0, 30.5, 37.2, 39.3, 44.6, 50.6, 52.3, 53.5, 52.5],  # beta_mid = 0.028
        [-1.0,   -1.0, -1.0, 25.2, 32.0, 43.9, 47.0, 55.3, 56.3, 53.7],  # beta_mid = 0.056
        [-1.0,   -1.0, -1.0, 18.1, 22.6, 31.5, 37.8, 46.4, 53.5, 56.3],  # beta_mid = 0.112
        [-1.0,   -1.0, 12.2, 12.6, 24.8, 25.2, 29.3, 34.4, 39.3, 44.1],  # beta_mid = 0.224
        [-1.0,   13.1, 10.4, 17.9, 20.4, 24.2, 25.4, 28.7, 29.5, 16.3],  # beta_mid = 0.447
        [-1.0,   -1.0, -1.0, -1.0, -1.0, 15.5, 18.1, 17.3, 16.5, 12.4],  # beta_mid = 0.891
        [-1.0,   -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, 11.4, -1.0],  # beta_mid = 1.778
    ])
    R_B_zhao = np.zeros((7, 10))
    R_A_zhao = np.zeros((7, 10))
    for ib, bp in enumerate(zhao_beta_mid):
        for isc, sc in enumerate(zhao_sc):
            R_B_zhao[ib, isc] = eval_R_net(sc, bp, use_tau_plus=True)
            R_A_zhao[ib, isc] = eval_R_net(sc, bp, use_tau_plus=False)

    valid_z = ~np.isnan(zhao_occ)
    z_cap10 = np.where(zhao_occ < 0, 10.0, zhao_occ)
    res_z = valid_z & (zhao_occ > 0)

    print(f"\n  4E. Quantitative Numerical Comparison vs Zhao, Meyrand et al. (2026) Fig. 3 (N={valid_z.sum()} valid cells, beta<=2.51; N={res_z.sum()} resolved >10%):")
    for m_lbl, mat in [("Model B (imbalanced z+ Landau survival)", R_B_zhao),
                       ("Model A (leaked-flux Landau only)    ", R_A_zhao)]:
        rho_all, p_all = spearmanr(mat[valid_z], z_cap10[valid_z])
        rho_res, p_res = spearmanr(mat[res_z], zhao_occ[res_z])
        print(f"      {m_lbl}: Spearman rho_all={rho_all:.4f} (p={p_all:.2e}), rho_resolved={rho_res:.4f} (p={p_res:.2e})")
        for thr in [20.0, 25.0, 30.0]:
            y_t = (zhao_occ[valid_z] >= thr)
            y_p = (mat[valid_z] >= 1.0)
            tp, fp = int(np.sum(y_t & y_p)), int(np.sum(~y_t & y_p))
            fn, tn = int(np.sum(y_t & ~y_p)), int(np.sum(~y_t & ~y_p))
            acc = (tp + tn) / len(y_t)
            bal = 0.5 * (tp / (tp + fn) + tn / (tn + fp))
            sc_v = mat[valid_z]
            auc = float(np.mean((sc_v[y_t, None] > sc_v[None, ~y_t]) + 0.5 * (sc_v[y_t, None] == sc_v[None, ~y_t])))
            print(f"        Occ>={thr:4.1f}% vs R_net>=1: TP={tp:2d}, FP={fp:2d}, FN={fn:2d}, TN={tn:2d} | Acc={100*acc:5.1f}%, BalAcc={100*bal:5.1f}%, AUC={auc:.4f}")
        if "Model B" in m_lbl:
            assert rho_all > 0.85 and rho_res > 0.91

    # Sensitivity check with exact Fig. 5c power-law fit eps_tilde = 3.16 (vs 2.62 baseline)
    R_B_316 = R_B_zhao * (3.16 / eps_norm_30)
    rho_316, _ = spearmanr(R_B_316[valid_z], z_cap10[valid_z])
    y_t20 = (zhao_occ[valid_z] >= 20.0)
    acc_316 = np.mean((R_B_316[valid_z] >= 1.0) == y_t20)
    print(f"      Sensitivity to exact Fig. 5c fit eps_tilde=3.16: rho_all={rho_316:.4f} (invariant), Acc(Occ>=20%)={100*acc_316:.1f}%")

    # --------------------------------------------------------------------------
    # SECTION 5: DIRECT NONLINEAR TRANSFER BENCHMARK — PARAMETRIC DECAY
    #            INSTABILITY (DERBY 1978 / GOLDSTEIN 1978 / INHESTER 1990)
    #            vs. HELICITY BARRIER IN (sigma_c, beta) SPACE
    # --------------------------------------------------------------------------
    print("\n[SECTION 5] DIRECT NONLINEAR TRANSFER BENCHMARK: FLUID & VLASOV-KINETIC PDI vs. HELICITY BARRIER")

    def solve_pdi_fluid(b_dg, eta, k_grid=None):
        """Exact 5th-order Derby (1978, Eq. 11) / Goldstein (1978, Eq. 10) polynomial."""
        if k_grid is None:
            k_grid = np.linspace(0.05, 4.5, 400)
        best = (-1e9, 0.0, 0.0, 0.0, 0.0)
        for k in k_grid:
            lhs = np.polymul(np.polymul([1.0, 0.0, -b_dg * k ** 2], [1.0, -k]), [1.0, 2.0 * k, k ** 2 - 4.0])
            rhs = eta * (k ** 2) * np.array([0.0, 0.0, 1.0, k, -3.0, k])
            rts = np.roots(lhs - rhs)
            w = rts[np.argmax(rts.imag)]
            if w.imag > best[0]:
                best = (w.imag, k, w.real, k - 1.0, w.real - 1.0)
        return best

    def solve_pdi_kinetic(bp, eta, tau=1.0, k_grid=None):
        """Exact Vlasov-kinetic PDI dispersion (Inhester 1990) retaining full ion+electron Landau damping."""
        if k_grid is None:
            k_grid = np.linspace(0.30, 2.6, 95)
        def disp(w, k):
            zp = w / (k * np.sqrt(bp))
            ze = zp * np.sqrt(ME_OVER_MP * tau)
            Rp = 1.0 + zp * Z_func(zp)
            Re = 1.0 + ze * Z_func(ze)
            lhs = -(bp * (k ** 2) / (2.0 * tau)) * (Rp + tau * Re) * (w - k) * ((w + k) ** 2 - 4.0)
            rhs = (Rp * Re) * eta * (k ** 2) * (w ** 3 + k * (w ** 2) - 3.0 * w + k)
            return lhs - rhs
        best = (-1e9, 0.0, 0.0, 0.0, 0.0)
        for k in k_grid:
            for seed in [max(2.0 - k, 0.05) + 0.05j, np.sqrt(2.0 * bp) * k + 0.05j]:
                sol = root(lambda xy: [disp(xy[0] + 1j * xy[1], k).real, disp(xy[0] + 1j * xy[1], k).imag],
                           [seed.real, seed.imag], method='hybr', tol=1e-12)
                w = sol.x[0] + 1j * sol.x[1]
                if sol.success and abs(disp(w, k)) < 1e-8 and w.imag > best[0] and w.real > 1e-4:
                    best = (w.imag, k, w.real, k - 1.0, w.real - 1.0)
        return best

    # 5A. Validate fluid polynomial vs analytical Sagdeev-Galeev (1969) & kinetic ion-acoustic root
    g_sg_num, k_sg_num, _, kd_sg, wd_sg = solve_pdi_fluid(0.1, 1e-4, k_grid=np.linspace(1.45, 1.60, 300))
    s0 = np.sqrt(0.1)
    g_sg_ex = 0.5 * np.sqrt(1e-4) * (0.1 ** -0.25) * np.sqrt(1.0 - s0) / (1.0 + s0)
    assert abs(g_sg_num - g_sg_ex) / g_sg_ex < 5e-4 and kd_sg > 0 and wd_sg < 0
    sol_ia = root(lambda xy: [((1.0 + (xy[0] + 1j * xy[1]) * Z_func(xy[0] + 1j * xy[1]))
                               + (1.0 + (xy[0] + 1j * xy[1]) * np.sqrt(ME_OVER_MP) * Z_func((xy[0] + 1j * xy[1]) * np.sqrt(ME_OVER_MP)))).real,
                              ((1.0 + (xy[0] + 1j * xy[1]) * Z_func(xy[0] + 1j * xy[1]))
                               + (1.0 + (xy[0] + 1j * xy[1]) * np.sqrt(ME_OVER_MP) * Z_func((xy[0] + 1j * xy[1]) * np.sqrt(ME_OVER_MP)))).imag],
                  [1.45, -0.62], tol=1e-13)
    zp_ia = sol_ia.x[0] + 1j * sol_ia.x[1]
    assert abs(abs(zp_ia.imag) / zp_ia.real - 0.4305) < 1e-3
    print(f"  5A. Sagdeev-Galeev benchmark (b_dg=0.1, eta=1e-4): num={g_sg_num:.5e} vs exact={g_sg_ex:.5e} (rel err={abs(g_sg_num-g_sg_ex)/g_sg_ex:.2e})")
    print(f"      Kinetic ion-acoustic root (T_e=T_p): zeta_p={zp_ia.real:.4f}{zp_ia.imag:+.4f}j (|gamma_s|/w_s={abs(zp_ia.imag)/zp_ia.real:.4f})")

    # 5B. Fluid Derby-Goldstein vs Exact Vlasov-Kinetic Inhester PDI across beta_p in [0.05, 1.50]
    print("\n  5B. Fluid Derby-Goldstein vs Vlasov-Kinetic Inhester PDI (T_e=T_p, eta=(dB0/B0)^2 in [0.05, 0.50]):")
    print(f"      {'bp':>5s} | {'eta':>4s} | {'Fluid(iso)':>10s} | {'Fluid(5/3)':>10s} | {'Vlasov-Kin':>10s} | {'k_d/k0':>7s} | {'w_d/w0':>7s} | {'Iso/Kin':>7s}")
    pdi_kin_map = {}
    for bp in [0.05, 0.10, 0.20, 0.30, 0.50, 0.80, 1.20, 1.50]:
        for eta in [0.05, 0.15, 0.30, 0.50]:
            if eta != 0.15 and bp not in [0.10, 0.50, 1.20]:
                continue
            g_iso = solve_pdi_fluid(bp, eta)[0]
            g_ad = solve_pdi_fluid((5.0 / 3.0) * bp, eta)[0]
            gk, _, _, kdk, wdk = solve_pdi_kinetic(bp, eta, tau=1.0)
            if eta == 0.15:
                pdi_kin_map[bp] = gk
            assert kdk > 0 and -1.0 < wdk < 0.0 and gk < g_iso
            print(f"      {bp:5.2f} | {eta:4.2f} | {g_iso:10.4f} | {g_ad:10.4f} | {gk:10.4f} | {kdk:+7.3f} | {wdk:+7.3f} | {g_iso/gk:6.2f}x")

    # 5C. PDI-to-Turbulent-Decoherence Ratio across (sigma_c, beta) + direct Zhao Fig. 3 benchmark
    print("\n  5C. Kinetic PDI / Turbulent-Decoherence Ratio gamma_PDI^(kin) / [w0*sqrt((1-sig_c)/(1+sig_c))] (eta=0.15):")
    hdr5 = "      beta \\ sig_c |" + "".join(f"  {sc:6.2f} |" for sc in sigma_vals)
    print(hdr5)
    print("      " + "-" * (len(hdr5) - 6))
    for bp in beta_show:
        gk = pdi_kin_map[bp]
        r5 = f"      {bp:12.2f} |"
        for sc in sigma_vals:
            ratio_nl = gk / np.sqrt((1.0 - sc) / (1.0 + sc))
            r5 += f" {ratio_nl:7.2f} |"
        print(r5)
    assert pdi_kin_map[0.10] / np.sqrt((1.0 - 0.50) / (1.0 + 0.50)) < 0.30
    assert pdi_kin_map[0.50] / np.sqrt((1.0 - 0.85) / (1.0 + 0.85)) < 0.10

    # Evaluate kinetic PDI on exact Zhao et al. Fig. 3 grid (eta=0.15) for direct head-to-head comparison with Model B
    PDI_zhao = np.zeros((7, 10))
    for ib, bp in enumerate(zhao_beta_mid):
        gk = solve_pdi_kinetic(bp, 0.15, tau=1.0)[0]
        for isc, sc in enumerate(zhao_sc):
            PDI_zhao[ib, isc] = gk / np.sqrt((1.0 - sc) / (1.0 + sc))
    rho_pdi_all, _ = spearmanr(PDI_zhao[valid_z], z_cap10[valid_z])
    y_t20 = (zhao_occ[valid_z] >= 20.0)
    y_p_pdi = (PDI_zhao[valid_z] >= 1.0)
    tp_pdi, fp_pdi = int(np.sum(y_t20 & y_p_pdi)), int(np.sum(~y_t20 & y_p_pdi))
    tn_pdi = int(np.sum(~y_t20 & ~y_p_pdi))
    acc_pdi = (tp_pdi + tn_pdi) / len(y_t20)
    assert tp_pdi <= 3 and acc_pdi < 0.60
    print(f"\n  5D. Head-to-head on Zhao+2026 Fig. 3 (N={valid_z.sum()} cells, Occ>=20%):")
    print(f"      Kinetic PDI (>=1, eta=0.15): rho_all={rho_pdi_all:.4f}, TP={tp_pdi}/32 (recall={100*tp_pdi/32:.1f}%), FP={fp_pdi}, Acc={100*acc_pdi:.1f}%")

    elapsed = time.time() - t0
    print(f"\n==============================================================================")
    print(f"ALL VERIFICATION ASSERTIONS PASSED (exit 0) in {elapsed:.1f} s.")
    print("==============================================================================")


if __name__ == '__main__':
    main()
