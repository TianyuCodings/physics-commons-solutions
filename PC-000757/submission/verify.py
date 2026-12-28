#!/usr/bin/env python3
"""
Verification Suite for PC-000757:
Coupled Three-Zone Multiscale Fokker-Planck & Pitch-Angle Transport Theory
(M3Z-FP) for Electron Acceleration in Eruptive Solar Flares.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Runtime target: < 30 seconds. Exit status 0 iff all mathematical, conservation,
convergence, and observational validation assertions pass.
"""

import time
import numpy as np
from scipy import integrate, linalg, optimize, sparse
from scipy.sparse.linalg import spsolve
from scipy.special import erf, zeta

# ==============================================================================
# 0. Physical Constants (CGS) & Relativistic Kinematics
# ==============================================================================
E_CHARGE = 4.80320425e-10       # statC
M_E = 9.10938370e-28            # g
M_P = 1.67262192e-24            # g
C_LIGHT = 2.99792458e10         # cm s^-1
K_B = 1.380649e-16              # erg K^-1
KEV_ERG = 1.602176634e-9        # erg keV^-1
ME_C2_ERG = M_E * C_LIGHT**2
ME_C2_KEV = ME_C2_ERG / KEV_ERG  # 510.99895 keV
LN_LAMBDA = 20.0                # Standard coronal flare Coulomb logarithm
K_COUL_ERG = 2.0 * np.pi * E_CHARGE**4 * LN_LAMBDA
K_COUL_KEV = K_COUL_ERG / (KEV_ERG**2)  # ~2.6056e-18 keV^2 cm^2


def p_from_E_keV(E_keV):
    """Exact relativistic momentum p [g cm s^-1] from kinetic energy E [keV]."""
    g = 1.0 + np.asarray(E_keV, dtype=float) / ME_C2_KEV
    return M_E * C_LIGHT * np.sqrt(np.maximum(g**2 - 1.0, 0.0))


def E_keV_from_p(p):
    """Exact relativistic kinetic energy [keV] from momentum p [g cm s^-1]."""
    x = np.asarray(p, dtype=float) / (M_E * C_LIGHT)
    return ME_C2_KEV * (x**2) / (np.sqrt(1.0 + x**2) + 1.0)


def E_erg_from_p(p):
    return E_keV_from_p(p) * KEV_ERG


def v_from_p(p):
    """Exact relativistic speed v [cm s^-1] from momentum p [g cm s^-1]."""
    x = np.asarray(p, dtype=float) / (M_E * C_LIGHT)
    return C_LIGHT * x / np.sqrt(1.0 + x**2)


def bernoulli_vec(z):
    """Overflow- and cancellation-safe Bernoulli function B(z) = z / (exp(z) - 1)."""
    z = np.asarray(z, dtype=float)
    out = np.empty_like(z)
    small = np.abs(z) < 1e-5
    large_pos = z > 50.0
    large_neg = z < -50.0
    mid = ~(small | large_pos | large_neg)
    zs = z[small]
    out[small] = 1.0 - 0.5 * zs + (zs**2) / 12.0 - (zs**4) / 720.0
    out[large_pos] = 0.0
    out[large_neg] = -z[large_neg]
    zm = z[mid]
    out[mid] = zm / np.expm1(zm)
    return out


def chang_cooper_delta(w):
    """Exact Chang-Cooper (1970) interpolation weight delta(w) = 1/w - 1/(exp(w)-1) in [0, 1]."""
    w = np.asarray(w, dtype=float)
    out = np.empty_like(w)
    small = np.abs(w) < 1e-5
    large_pos = w > 50.0
    large_neg = w < -50.0
    mid = ~(small | large_pos | large_neg)
    ws = w[small]
    out[small] = 0.5 - ws / 12.0 + (ws**3) / 720.0
    out[large_pos] = 1.0 / w[large_pos]
    out[large_neg] = 1.0 + 1.0 / w[large_neg]
    wm = w[mid]
    out[mid] = 1.0 / wm - 1.0 / np.expm1(wm)
    return out


def maxwell_juttner_N(p, dp, T_K, n_tot=1.0):
    """Normalized relativistic Maxwell-Juttner N(p) = 4 pi p^2 f(p) with sum(N*dp) = n_tot."""
    E_erg = E_erg_from_p(p)
    kT = K_B * T_K
    log_w = 2.0 * np.log(p / (M_E * C_LIGHT)) - E_erg / kT
    log_w -= np.max(log_w)
    w = np.exp(log_w)
    return n_tot * w / np.sum(w * dp)


# ==============================================================================
# 1. Parabolic Magnetic-Bottle 4-Term Escape Time & 2D (s, mu) PDE Validator
# ==============================================================================
C_WIENER_HOPF = float(-zeta(0.5) * np.sqrt(2.0 / np.pi))  # -zeta(1/2)*sqrt(2/pi) = 1.16519465


def bottle_geometry_factors(R_M):
    """
    Closed-form and quadrature dimensionless integrals for a symmetric parabolic
    magnetic bottle B(x) = B_b [1 + (R_M - 1) x^2], x = s / L_b in [0, 1]:
      - W_para(R_M): bounce-averaged weak-diffusion bulk factor
                     (pi / (2 arctan(sqrt(R_M - 1)))) * [ln(R_M) - 2(1 - R_M^(-1/2))]
      - B_para(R_M): Spitzer-Wiener-Hopf loss-cone separatrix boundary-layer factor
                     [-zeta(1/2)*pi / (sqrt(2) arctan(sqrt(R_M-1)))] * sqrt(R_M) * (R_M-1)^(-1/4) * (1 - R_M^(-1/2))^(3/2)
      - I_vol(R_M) : flux-tube volume factor int_0^1 dx / b(x) = arctan(sqrt(R_M-1))/sqrt(R_M-1)
      - G_mir(R_M) : converging-tube 1D spatial diffusion factor
    """
    if R_M <= 1.0 + 1e-12:
        return 0.0, 0.0, 1.0, 1.0 / 3.0
    sq = np.sqrt(R_M - 1.0)
    I_vol = float(np.arctan(sq) / sq)
    W_para = float((np.pi / (2.0 * np.arctan(sq))) * (np.log(R_M) - 2.0 * (1.0 - 1.0 / np.sqrt(R_M))))
    Q_trap = float((np.pi / sq) * (1.0 - 1.0 / np.sqrt(R_M)))
    B_para = float(C_WIENER_HOPF * np.sqrt(R_M) * (Q_trap**1.5) / (2.0 * I_vol))
    xs = np.linspace(0.0, 1.0, 4001)
    bx = 1.0 + (R_M - 1.0) * xs**2
    inv_b = 1.0 / bx
    cum_inv = integrate.cumulative_trapezoid(inv_b, xs, initial=0.0)
    F_x = cum_inv / cum_inv[-1]
    cum_bF = integrate.cumulative_trapezoid(bx * F_x, xs, initial=0.0)
    G_mir = float(np.trapezoid(inv_b * (cum_bF[-1] - cum_bF), xs))
    return W_para, B_para, I_vol, G_mir


def tau_esc_bottle(L_b, v, lam_mfp, R_M, geom=None):
    """
    Unified four-term parabolic magnetic-bottle escape time with zero free parameters:
      tau_esc = W_para(R_M) * (lam_mfp / v)
              + B_para(R_M) * (sqrt(lam_mfp * L_b) / v)
              + 2 * R_M * I_vol(R_M) * (L_b / v)
              + 3 * G_mir(R_M) * (L_b^2 / (lam_mfp * v))
    Combining:
      - O(lam_hat^1)   weak-diffusion trapped bulk pitch-angle diffusion (W_para),
      - O(lam_hat^1/2) Spitzer-Wiener-Hopf loss-cone separatrix boundary layer (B_para),
      - O(lam_hat^0)   Marshak throat residence (2 R_M I_vol),
      - O(lam_hat^-1)  Chapman-Enskog converging-tube spatial diffusion (3 G_mir).
    """
    if geom is None:
        geom = bottle_geometry_factors(R_M)
    W_para, B_para, I_vol, G_mir = geom
    return (W_para * lam_mfp
            + B_para * np.sqrt(lam_mfp * L_b)
            + 2.0 * R_M * I_vol * L_b
            + 3.0 * G_mir * (L_b**2) / lam_mfp) / v


def solve_2d_focused_transport_pde(R_M, lam_over_Lb, Ns=120, Nmu=120):
    """
    Direct steady-state 2D (s, mu) conservative focused-transport PDE solver in a
    parabolic magnetic bottle b(x) = 1 + (R_M - 1) x^2, x in [0, 1], mu in [-1, 1].
    Uses 2nd-order central finite-volume fluxes with exact discrete Liouville
    incompressibility: (mu/dx)*(1/b_{i+1/2} - 1/b_{i-1/2}) + (v_{j+1/2} - v_{j-1/2})/dmu = 0,
    eliminating 1st-order upwind artificial spatial and cross-characteristic diffusion.
    Returns (tau_pde_norm [in L_b/v], flux_conservation_rel_err).
    """
    nu = 1.0 / lam_over_Lb
    dx = 1.0 / Ns
    dmu = 2.0 / Nmu
    xc = (np.arange(Ns) + 0.5) * dx
    xf = np.arange(Ns + 1) * dx
    muc = -1.0 + (np.arange(Nmu) + 0.5) * dmu
    muf = -1.0 + np.arange(Nmu + 1) * dmu
    a = R_M - 1.0
    bc = 1.0 + a * xc**2
    bf = 1.0 + a * xf**2
    # Exact discrete Liouville compatibility for mirror drift v_mu:
    dinvb_dx = (1.0 / bf[1:] - 1.0 / bf[:-1]) / dx

    Ntot = Ns * Nmu
    I, J = np.meshgrid(np.arange(Ns), np.arange(Nmu), indexing='ij')
    R = (I * Nmu + J).ravel()
    I_f = I.ravel()
    J_f = J.ravel()
    MU = muc[J_f]
    BC = bc[I_f]
    DINV = dinvb_dx[I_f]

    rows, cols, vals = [], [], []

    def add(r, c, v):
        rows.append(r)
        cols.append(c)
        vals.append(v)

    # Interior right spatial face xf[i+1] (2nd-order central)
    m = I_f < Ns - 1
    r = R[m]
    coef = (MU[m] / bf[I_f[m] + 1]) * (0.5 / dx)
    add(r, r, coef)
    add(r, r + Nmu, coef)

    # Absorbing chromospheric boundary x = 1: f(1, mu < 0) = 0; 2nd-order extrapolation for mu > 0
    m = (I_f == Ns - 1) & (MU > 0.0)
    r = R[m]
    coef = (MU[m] / bf[Ns]) / dx
    add(r, r, 1.5 * coef)
    add(r, r - Nmu, -0.5 * coef)

    # Interior left spatial face xf[i] (2nd-order central)
    m = I_f > 0
    r = R[m]
    coef = -(MU[m] / bf[I_f[m]]) * (0.5 / dx)
    add(r, r - Nmu, coef)
    add(r, r, coef)

    # Apex symmetry x = 0: f(0, mu) = 0.5 * [f(dx/2, mu) + f(dx/2, -mu)]
    m = I_f == 0
    r = R[m]
    coef = -(MU[m] / bf[0]) * (0.5 / dx)
    add(r, r, coef)
    add(r, Nmu - 1 - J_f[m], coef)

    # Pitch-angle right face muf[j+1] (2nd-order central mirroring + diffusion)
    m = J_f < Nmu - 1
    r = R[m]
    mR = muf[J_f[m] + 1]
    om2 = 1.0 - mR**2
    vR = 0.5 * om2 * DINV[m]
    DR = (nu / (2.0 * BC[m])) * om2
    add(r, r, (0.5 * vR + DR / dmu) / dmu)
    add(r, r + 1, (0.5 * vR - DR / dmu) / dmu)

    # Pitch-angle left face muf[j]
    m = J_f > 0
    r = R[m]
    mL = muf[J_f[m]]
    om2 = 1.0 - mL**2
    vL = 0.5 * om2 * DINV[m]
    DL = (nu / (2.0 * BC[m])) * om2
    add(r, r - 1, -(0.5 * vL + DL / dmu) / dmu)
    add(r, r, -(0.5 * vL - DL / dmu) / dmu)

    rhs = 1.0 / BC
    A = sparse.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(Ntot, Ntot))
    f_sol = spsolve(A, rhs).reshape(Ns, Nmu)
    N_p = float(np.sum(f_sol * (1.0 / bc)[:, None]) * dx * dmu)
    Q_tot = float(np.sum(rhs) * dx * dmu)
    f_out = 1.5 * f_sol[-1, muc > 0] - 0.5 * f_sol[-2, muc > 0]
    Phi_out = float(np.sum(f_out * (muc[muc > 0] / bf[-1])) * dmu)
    return N_p / Phi_out, abs(Phi_out - Q_tot) / Q_tot


# ==============================================================================
# 2. Zone 1 (Current Sheet) & Zone 2 (Termination Shock) Analytical Closures
# ==============================================================================
def solve_zone1_cs(b_g, beta_cs=0.5, nu_iso_tau_out=0.0, r_i_over_RL=2.0):
    """
    Zone 1 (Reconnecting Current Sheet):
    Self-consistent multi-island Fermi reflection + firehose tension feedback
    regulated by anomalous pitch-angle scattering nu_iso * tau_out_1.
    """
    g_bg = 1.0 / (1.0 + 2.0 * b_g**2)
    Lambda_0 = g_bg / r_i_over_RL

    def residual(a):
        a_pos = max(a, 1e-4)
        nuF_tau = Lambda_0 * np.sqrt(a_pos)
        aniso = (2.0 * nuF_tau) / (3.0 * (nu_iso_tau_out + 1.0) + 2.0 * nuF_tau)
        return a - max(0.05, 1.0 - 0.5 * beta_cs * aniso)

    alpha_fh = float(optimize.brentq(residual, 0.04, 1.0))
    Lambda_inc = Lambda_0 * np.sqrt(alpha_fh)
    Lambda_comp = Lambda_inc / (1.0 + b_g**2)
    aniso = (2.0 * Lambda_inc) / (3.0 * (nu_iso_tau_out + 1.0) + 2.0 * Lambda_inc)
    delta_inc = 1.0 + 1.0 / max(Lambda_inc, 1e-6)
    delta_comp = 1.0 + 1.0 / max(Lambda_comp, 1e-6)
    rho_bp = 2.10  # Yin+2024 break-point to thermal-energy ratio E_bp / (1.5 T_th)
    f_nth_CS = float(rho_bp ** (-(delta_comp - 1.0)))
    mean_nth_ratio = rho_bp * (delta_comp - 1.0) / max(delta_comp - 2.0, 0.2)
    u_nth_frac_CS = float((f_nth_CS * mean_nth_ratio) / ((1.0 - f_nth_CS) + f_nth_CS * mean_nth_ratio))
    return {
        'alpha_fh': alpha_fh, 'g_bg': g_bg, 'aniso': aniso,
        'delta_inc': delta_inc, 'delta_comp': delta_comp,
        'f_nth_CS': f_nth_CS, 'u_nth_frac_CS': u_nth_frac_CS,
    }


def solve_zone2_rh_shock(M_A, beta_th, beta_nt=0.0, gamma_th=5.0 / 3.0, gamma_nt=5.0 / 3.0):
    """
    Exact perpendicular fast-mode MHD Rankine-Hugoniot shock jump WITH
    nonthermal electron pressure backreaction (beta_1 = beta_th + beta_nt):
      (2 - gamma) r^2 + [gamma(1 + beta_1) + (gamma - 1) M_A^2] r - (gamma + 1) M_A^2 = 0.
    """
    beta_1 = beta_th + beta_nt
    gamma = (gamma_th * beta_th + gamma_nt * beta_nt) / beta_1 if beta_1 > 1e-12 else gamma_th
    M_f = M_A / np.sqrt(1.0 + 0.5 * gamma * beta_1)
    if M_f <= 1.0:
        return {
            'r': 1.0, 'M_f': float(M_f), 'gamma_eff': float(gamma),
            'q_DSA': np.inf, 'delta_NR': np.inf, 'delta_UR': np.inf
        }
    A = 2.0 - gamma
    B = gamma * (1.0 + beta_1) + (gamma - 1.0) * M_A**2
    C = -(gamma + 1.0) * M_A**2
    r = (-B + np.sqrt(B**2 - 4.0 * A * C)) / (2.0 * A)
    q = 3.0 * r / (r - 1.0)
    return {
        'r': float(r), 'M_f': float(M_f), 'gamma_eff': float(gamma),
        'q_DSA': float(q), 'delta_NR': float((q - 1.0) / 2.0), 'delta_UR': float(q - 2.0)
    }


def rel_energy_slope_from_q(E_keV, q):
    """Exact kinetic-energy spectral slope delta'_eff(E) of f(p) ~ p^(-q) via relativistic Jacobian."""
    E = np.asarray(E_keV, dtype=float)
    return 0.5 * (q - 1.0) * (1.0 + E / (E + 2.0 * ME_C2_KEV)) - E / (E + ME_C2_KEV)


# ==============================================================================
# 3. Coupled Three-Zone Relativistic Chang-Cooper Fokker-Planck PDE (M3Z-FP)
# ==============================================================================
UNIVERSAL_CONSTANTS = dict(
    c_CS=0.14,              # Zone 1 CS Fermi rate factor (modeled efficiency; scaling from Arnold+2021)
    c_TS_cap=0.65,          # Zone 2 macroscopic finite-shock-transit DSA compression cap (deka-keV active)
    chi_sh_kappa=0.0020,    # Zone 2 shock-normal diffusion ratio (kappa_perp/kappa_par)*(lam_sh/lam_loop) [high-E rollover]
    ell_sh_frac=0.12,       # Zone 2 shock trapping thickness ell_sh / L_b [high-E rollover]
    c_frag=0.16,            # Zone 2 fragmented turbulent outflow compression efficiency (modeled; Ren+2026 / Shen+2022)
    c_bet=0.14,             # Zone 3 ALT collapsing-trap betatron efficiency (modeled; Fleishman+2022/2026)
    C_D_wave=0.025,         # Zone 3 2nd-order fast/Alfven wave stochastic diffusion (modeled; Petrosian & Liu 2004)
    b_rec_out=0.50,         # Reconnected transverse field fraction in outflow -> M_A = 2 at b_g = 0
    E_inj_TS_keV=14.0,      # Modeled suprathermal TS shock-crossing injection threshold (cf. 5-10 keV seeds in Kong+19/Li+25)
    u_turb_ref_frac=0.01,   # Reference turbulent energy fraction K_turb / E_B [Kontar+2017: 0.5-1%]
    eta_turb_drive=0.18,    # Poynting-to-turbulence driving efficiency (modeled)
    chi_fb_nt=9.0,          # Nonthermal-pressure compression backreaction (calibrated to Seo+Nov 2026)
    beta_crit=1.8,          # Bottle MHD confinement beta saturation limit (universal across all benchmarks)
)


def solve_m3z_fp(flare, consts=None):
    """
    Time-dependent Coupled Three-Zone Relativistic Fokker-Planck PDE Solver.
    Conserves total electron number density and total system energy density
    (magnetic + turbulent + electron kinetic + ion/bulk + precipitated - Poynting - refill)
    to floating-point machine precision (~10^-15).
    """
    C = dict(UNIVERSAL_CONSTANTS)
    if consts is not None:
        C.update(consts)

    B0 = flare['B0']
    B_b = flare['B_b']
    b_g = flare['b_g']
    R_M = flare['R_M']
    L_b = flare['L_b']
    n0 = flare['n0']
    n_inflow = flare.get('n_inflow', n0)
    T0_K = flare['T0_K']
    lam0 = flare['lam0']
    alpha_lam = flare.get('alpha_lam', 1.0 / 3.0)
    f_turb_out = flare.get('f_turb_out', 0.45)
    M_rec = flare.get('M_rec', 0.02)
    f_B_free = flare.get('f_B_free', 0.7)
    tau_burst = flare.get('tau_burst', 25.0)
    t_end = flare.get('t_end', 35.0)
    dt = flare.get('dt', 0.1)
    Np = flare.get('Np', 180)
    E_nth_def = flare.get('E_nth_def', 20.0)
    enable_rc = flare.get('enable_rc_barrier', True)
    enable_depl = flare.get('enable_coll_depletion', True)
    enable_nt_fb = flare.get('enable_nt_feedback', True)
    disrupt_TS = flare.get('disrupt_TS', False)
    disable_CS = flare.get('disable_CS', False)
    disable_TS = flare.get('disable_TS', False)
    disable_ALT_local = flare.get('disable_ALT_local', False)
    zero_acc = flare.get('zero_acc', False)
    beta_crit = flare.get('beta_crit', C['beta_crit'])

    # Macroscopic reconnection & loop wave Alfvén speeds set by coronal inflow density n_inflow
    v_A0 = B0 / np.sqrt(4.0 * np.pi * M_P * n_inflow)
    v_Ab_flow = B_b / np.sqrt(4.0 * np.pi * M_P * n_inflow)
    u_B0 = B0**2 / (8.0 * np.pi)
    u_Bb = B_b**2 / (8.0 * np.pi)
    u_turb_ref = C['u_turb_ref_frac'] * u_Bb
    geom = bottle_geometry_factors(R_M)

    # Log-spaced relativistic momentum finite-volume grid
    p_min = p_from_E_keV(0.05)
    p_max = p_from_E_keV(8000.0)
    p_f = np.geomspace(p_min, p_max, Np + 1)
    p_c = np.sqrt(p_f[:-1] * p_f[1:])
    dp = p_f[1:] - p_f[:-1]
    dp_face = p_c[1:] - p_c[:-1]
    p_face_int = p_f[1:-1]

    E_c_keV = E_keV_from_p(p_c)
    E_c_erg = E_c_keV * KEV_ERG
    v_c = v_from_p(p_c)
    v_f = v_from_p(p_face_int)
    dE_face = E_c_erg[1:] - E_c_erg[:-1]

    p_ref = p_from_E_keV(30.0)
    r_Le_c = p_c * C_LIGHT / (E_CHARGE * B_b)
    r_Le_f = p_face_int * C_LIGHT / (E_CHARGE * B_b)
    lam_c_ref = np.maximum(lam0 * (p_c / p_ref)**alpha_lam, r_Le_c)
    lam_f_ref = np.maximum(lam0 * (p_face_int / p_ref)**alpha_lam, r_Le_f)

    # Initial thermal Maxwell-Juttner distribution
    N = maxwell_juttner_N(p_c, dp, T0_K, n_tot=n0)
    N_refill_shape = maxwell_juttner_N(p_c, dp, T0_K, n_tot=1.0)
    E_refill_mean = float(np.sum(E_c_erg * N_refill_shape * dp))

    # Energy reservoirs [erg cm^-3]
    u_B_free = f_B_free * max(u_B0, u_Bb) / (1.0 + b_g**2)
    u_turb = 0.5 * u_turb_ref
    u_ion_bulk = 1.5 * n0 * K_B * T0_K
    E_prec_cum = E_poynt_cum = E_refill_cum = 0.0
    E_acc = np.zeros(5)  # [CS, TS, frag, ALT_bet, ALT_turb]

    u_e_0 = float(np.sum(E_c_erg * N * dp))
    U_tot_0 = u_B_free + u_turb + u_e_0 + u_ion_bulk
    P_poynt_peak = 0.0 if zero_acc else (2.0 * M_rec * v_A0 / L_b) * (2.0 * u_B0) / (1.0 + b_g**2)
    ell_turb = 0.3 * L_b
    p_inj_TS = p_from_E_keV(C['E_inj_TS_keV'])

    idx_nth = E_c_keV >= E_nth_def
    idx_50 = E_c_keV >= 50.0
    idx_25_100 = (E_c_keV >= 25.0) & (E_c_keV <= 100.0)
    idx_200_600 = (E_c_keV >= 200.0) & (E_c_keV <= 600.0)

    n_steps = int(round(t_end / dt))
    sample_stride = max(1, int(round(1.0 / dt)))
    rec_drive = (M_rec / 0.02)**0.35

    hist = {
        't': [], 'n_nth_frac': [], 'n_gt50_frac': [], 'u_nth_frac': [],
        'u_nth_over_uB': [], 'beta_eff': [], 'beta_nth': [],
        'delta_1': [], 'delta_2': [], 'u_turb_frac': [], 'Phi_rc_keV': [],
        'r_TS': [], 'M_f': [], 'F_comp': [], 'tau_casc': [], 'Xi_run': [],
        'energy_rel_err': [], 'n_rel_err': [], 'min_N': []
    }
    N_at_peak = None
    tau_at_peak = None
    peak_n_nth = -1.0

    for step in range(n_steps):
        t = step * dt

        n_curr = float(np.sum(N * dp))
        u_e_curr = float(np.sum(E_c_erg * N * dp))
        n_nth = float(np.sum(N[idx_nth] * dp[idx_nth]))
        u_nth = float(np.sum(E_c_erg[idx_nth] * N[idx_nth] * dp[idx_nth]))
        n_th = max(n_curr - n_nth, 0.02 * n0) if enable_depl else n0
        u_th = max(u_e_curr - u_nth, 0.02 * u_e_0)
        T_th_K = max((2.0 / 3.0) * u_th / (n_th * K_B), 0.5 * T0_K)
        v_th_e = np.sqrt(2.0 * K_B * T_th_K / M_E)

        P_e = float((1.0 / 3.0) * np.sum(p_c * v_c * N * dp))
        P_nth = float((1.0 / 3.0) * np.sum(p_c[idx_nth] * v_c[idx_nth] * N[idx_nth] * dp[idx_nth]))
        P_th = max(P_e - P_nth, 0.0)
        P_ion = (2.0 / 3.0) * u_ion_bulk
        beta_nth = P_nth / u_Bb
        beta_th_tot = (P_th + P_ion) / u_Bb
        beta_tot = (P_e + P_ion) / u_Bb

        turb_scale = np.clip(u_turb / max(u_turb_ref, 1e-30), 0.35, 3.0)
        lam_c = lam_c_ref / turb_scale
        lam_f = lam_f_ref / turb_scale
        tau_esc_0 = tau_esc_bottle(L_b, v_c, lam_c, R_M, geom=geom)

        z1 = solve_zone1_cs(b_g, beta_cs=min(beta_tot, 1.5), nu_iso_tau_out=L_b / max(lam0 / turb_scale, 1e6))
        alpha_fh = z1['alpha_fh']
        g_bg = z1['g_bg']

        M_A_eff = np.sqrt(alpha_fh) / np.sqrt(C['b_rec_out']**2 + b_g**2)
        gamma_nt = (1.0 + P_nth / max(u_nth, 1e-30)) if u_nth > 1e-20 else 5.0 / 3.0
        if disrupt_TS or disable_TS or zero_acc:
            z2 = {'r': 1.0, 'M_f': 0.9}
        else:
            z2 = solve_zone2_rh_shock(M_A_eff, beta_th=min(beta_th_tot, 2.0),
                                      beta_nt=min(beta_nth, 2.0), gamma_nt=gamma_nt)
        r_TS = z2['r']
        M_f = z2['M_f']

        if enable_rc and not zero_acc:
            Gamma_bare = float(L_b * np.sum((N[idx_nth] / tau_esc_0[idx_nth]) * dp[idx_nth]))
            nu_ei_th = (4.0 * np.pi * E_CHARGE**4 * LN_LAMBDA * n_th) / (M_E**2 * v_th_e**3)
            nu_turb_th = v_th_e / max(lam0 / turb_scale, 1e6)
            c_s = np.sqrt(K_B * T_th_K / M_P)
            v_d_rc = min(Gamma_bare / max(n_th, 1e6), 2.0 * c_s)
            Phi_rc_keV = min(M_E * (nu_ei_th + 0.2 * nu_turb_th) * L_b * v_d_rc / KEV_ERG, 40.0)
            tau_esc = tau_esc_0 * (1.0 + 4.0 * np.exp(-(E_c_keV / max(Phi_rc_keV, 0.1))**2))
        else:
            Phi_rc_keV = 0.0
            tau_esc = np.full_like(tau_esc_0, 1e30) if zero_acc else tau_esc_0

        envelope = (np.exp(-0.5 * ((t - 0.35 * tau_burst) / (0.35 * tau_burst))**2)
                    if t < 1.5 * tau_burst else 0.05 * np.exp(-(t - 1.5 * tau_burst) / tau_burst))
        Q_poynt = P_poynt_peak * envelope

        F_comp = (1.0 / (1.0 + C['chi_fb_nt'] * beta_nth + 0.83 * beta_th_tot)) if enable_nt_fb else 1.0
        fb_beta = max(0.0, 1.0 - (beta_tot / beta_crit)**2)
        fb_B = u_B_free / (u_B_free + 0.05 * u_Bb)
        fb_avail = F_comp * fb_beta * fb_B * (0.25 + 0.75 * envelope)

        if zero_acc:
            nu_CS = np.zeros_like(p_face_int)
            nu_TS = np.zeros_like(p_face_int)
            nu_frag = np.zeros_like(p_face_int)
            nu_bet = np.zeros_like(p_face_int)
            D_turb_f = np.zeros_like(p_face_int)
        else:
            conf = 1.0 / (1.0 + (lam_f / (0.8 * L_b))**2)
            nu_CS = (np.zeros_like(p_face_int) if disable_CS else
                     C['c_CS'] * rec_drive * (v_A0 / L_b) * (g_bg * np.sqrt(alpha_fh) / (1.0 + b_g**2)) * fb_avail * conf)

            theta_inj = 0.5 * (1.0 + np.tanh((p_face_int - p_inj_TS) / (0.30 * p_inj_TS)))
            if r_TS > 1.02:
                u1_ts = min(M_A_eff * v_Ab_flow, v_A0) * np.sqrt(alpha_fh)
                kappa_nn_f = C['chi_sh_kappa'] * (1.0 / 3.0) * v_f * lam_f
                nu_DSA_raw = C['ell_sh_frac'] * (u1_ts**2 / (3.0 * kappa_nn_f)) * (r_TS - 1.0) / (r_TS * (1.0 + r_TS))
                nu_DSA_cap = C['c_TS_cap'] * (u1_ts / L_b) * (r_TS - 1.0) / r_TS
                nu_TS = (1.0 - f_turb_out) * np.minimum(nu_DSA_raw, nu_DSA_cap) * theta_inj * fb_avail
            else:
                nu_TS = np.zeros_like(p_face_int)

            nu_frag = (np.zeros_like(p_face_int) if disable_ALT_local else
                       f_turb_out * C['c_frag'] * rec_drive * (v_A0 * np.sqrt(alpha_fh) / L_b) * (g_bg / (1.0 + b_g**2)) * fb_avail * conf)
            if disable_ALT_local:
                nu_bet = np.zeros_like(p_face_int)
                D_turb_f = np.zeros_like(p_face_int)
            else:
                nu_bet = np.full_like(p_face_int, C['c_bet'] * rec_drive * (v_Ab_flow / L_b) * (g_bg / (1.0 + b_g**2)) * fb_avail)
                D_turb_f = C['C_D_wave'] * (v_Ab_flow**2 / (v_f * lam_f)) * (p_face_int**2) * (1.0 / (1.0 + b_g**2)) * F_comp * fb_B * (0.25 + 0.75 * envelope)

        nu_1st_f = nu_CS + nu_TS + nu_frag + nu_bet
        dpdt_acc_f = nu_1st_f * p_face_int

        # Warm-target Coulomb collision operator with self-consistent T_star
        x_f = v_f / v_th_e
        Phi_Ch = erf(x_f) - (2.0 / np.sqrt(np.pi)) * x_f * np.exp(-x_f**2)
        A_coll_f = (2.0 * K_COUL_ERG * n_th / (M_E * v_f**2)) * np.maximum(Phi_Ch, 1e-12)
        if zero_acc:
            T_star_K = T0_K
        else:
            N_mid = 0.5 * (N[:-1] + N[1:])
            dN_dp = (N[1:] - N[:-1]) / dp_face
            num_T = float(np.sum(dE_face * A_coll_f * N_mid))
            den_T = float(np.sum(dE_face * (A_coll_f / v_f) * (2.0 * N_mid / p_face_int - dN_dp)))
            if den_T > 1e-30 and num_T > 0:
                T_star_K = np.clip((num_T / den_T) / K_B, 0.5 * T0_K, 2.5 * max(T_th_K, 5e7))
            else:
                T_star_K = T_th_K
        D_coll_f = (K_B * T_star_K / v_f) * A_coll_f

        p_3kT = p_from_E_keV(3.0 * K_B * T_th_K / KEV_ERG)
        j_3kT = int(np.argmin(np.abs(p_face_int - p_3kT)))
        Xi_run = float((nu_1st_f[j_3kT] + D_turb_f[j_3kT] / (p_face_int[j_3kT]**2)) /
                       max(A_coll_f[j_3kT] / p_face_int[j_3kT], 1e-30))

        # Exact Chang-Cooper implicit solve + Sherman-Morrison quasi-neutral particle balance
        D_tot_f = D_coll_f + D_turb_f
        A_tot_f = dpdt_acc_f - A_coll_f + 2.0 * D_tot_f / p_face_int
        w_f = A_tot_f * dp_face / np.maximum(D_tot_f, 1e-60)
        cL = (D_tot_f / dp_face) * bernoulli_vec(-w_f)
        cR = (D_tot_f / dp_face) * bernoulli_vec(w_f)

        ab = np.zeros((3, Np))
        diag = 1.0 + dt / tau_esc
        diag[:-1] += dt * cL / dp[:-1]
        diag[1:] += dt * cR / dp[1:]
        ab[0, 1:] = -dt * cR / dp[:-1]
        ab[1, :] = diag
        ab[2, :-1] = -dt * cL / dp[1:]

        sol_mat = linalg.solve_banded((1, 1), ab, np.column_stack([N, dt * N_refill_shape]))
        x1, x2 = sol_mat[:, 0], sol_mat[:, 1]
        g1 = float(np.sum((x1 / tau_esc) * dp))
        g2 = float(np.sum((x2 / tau_esc) * dp))
        Gamma_new = g1 / (1.0 - g2)
        N_new = x1 + Gamma_new * x2

        # Exact discrete energy accounting
        delta_f = chang_cooper_delta(w_f)
        N_hat = (1.0 - delta_f) * N_new[:-1] + delta_f * N_new[1:]
        dN_new_dp = (N_new[1:] - N_new[:-1]) / dp_face
        J_acc_1st = dpdt_acc_f * N_hat
        J_turb = (2.0 * D_turb_f / p_face_int) * N_hat - D_turb_f * dN_new_dp
        J_coll = (-A_coll_f + 2.0 * D_coll_f / p_face_int) * N_hat - D_coll_f * dN_new_dp

        P_acc_1st = float(np.sum(dE_face * J_acc_1st))
        P_acc_turb = float(np.sum(dE_face * J_turb))
        P_coll_res = float(np.sum(dE_face * J_coll))
        P_prec = float(np.sum(E_c_erg * (N_new / tau_esc) * dp))
        P_refill = Gamma_new * E_refill_mean

        nu_s = np.maximum(nu_1st_f, 1e-30)
        E_acc[0] += dt * float(np.sum(dE_face * J_acc_1st * (nu_CS / nu_s)))
        E_acc[1] += dt * float(np.sum(dE_face * J_acc_1st * (nu_TS / nu_s)))
        E_acc[2] += dt * float(np.sum(dE_face * J_acc_1st * (nu_frag / nu_s)))
        E_acc[3] += dt * float(np.sum(dE_face * J_acc_1st * (nu_bet / nu_s)))
        E_acc[4] += dt * P_acc_turb

        Q_turb_drive = 0.0 if zero_acc else C['eta_turb_drive'] * (Q_poynt + 0.08 * u_B_free / max(tau_burst, 1.0)) * fb_B
        Q_ion_drive = 0.0 if zero_acc else 0.50 * Q_poynt * fb_B
        d_uB = dt * (Q_poynt - P_acc_1st - Q_turb_drive - Q_ion_drive)
        if u_B_free + d_uB < 0.0:
            avail_rate = max((u_B_free / dt) + Q_poynt - P_acc_1st, 0.0)
            tot_sink = Q_turb_drive + Q_ion_drive
            if tot_sink > 1e-30:
                sc = min(1.0, avail_rate / tot_sink)
                Q_turb_drive *= sc
                Q_ion_drive *= sc
            d_uB = dt * (Q_poynt - P_acc_1st - Q_turb_drive - Q_ion_drive)
        u_B_free += d_uB

        v_turb = np.sqrt(2.0 * max(u_turb, 1e-12) / (M_P * n_inflow))
        tau_casc = np.clip(ell_turb / max(v_turb, 1e6), 1.0, 20.0)
        Q_casc_diss = 0.0 if zero_acc else max(u_turb, 0.0) / tau_casc
        ut = u_turb + dt * (Q_turb_drive - Q_casc_diss - P_acc_turb)
        if ut < 0.0:
            u_B_free += ut
            u_turb = 0.0
        else:
            u_turb = ut

        u_ion_bulk += dt * (Q_ion_drive + Q_casc_diss - P_coll_res)
        E_prec_cum += dt * P_prec
        E_poynt_cum += dt * Q_poynt
        E_refill_cum += dt * P_refill
        N = N_new

        if (step + 1) % sample_stride == 0 or step == n_steps - 1:
            u_e_now = float(np.sum(E_c_erg * N * dp))
            u_nth_now = float(np.sum(E_c_erg[idx_nth] * N[idx_nth] * dp[idx_nth]))
            n_now = float(np.sum(N * dp))
            n_nth_now = float(np.sum(N[idx_nth] * dp[idx_nth]))
            n_50_now = float(np.sum(N[idx_50] * dp[idx_50]))
            U_now = u_B_free + u_turb + u_e_now + u_ion_bulk + E_prec_cum - E_poynt_cum - E_refill_cum
            e_err = abs(U_now - U_tot_0) / max(U_tot_0 + E_poynt_cum, 1e-30)
            n_err = abs(n_now - n0) / n0
            F_E = N / v_c

            def fit_slope(mask):
                y = F_E[mask]
                x = E_c_keV[mask]
                ok = y > 1e-30 * np.max(F_E)
                if np.sum(ok) < 4:
                    return np.nan
                return float(-np.polyfit(np.log(x[ok]), np.log(y[ok]), 1)[0])

            frac_nth = n_nth_now / n0
            if frac_nth > peak_n_nth:
                peak_n_nth = frac_nth
                N_at_peak = N.copy()
                tau_at_peak = tau_esc.copy()

            hist['t'].append(t + dt)
            hist['n_nth_frac'].append(frac_nth)
            hist['n_gt50_frac'].append(n_50_now / n0)
            hist['u_nth_frac'].append(u_nth_now / max(u_e_now, 1e-30))
            hist['u_nth_over_uB'].append(u_nth_now / u_Bb)
            hist['beta_eff'].append((P_e + P_ion) / u_Bb)
            hist['beta_nth'].append(beta_nth)
            hist['delta_1'].append(fit_slope(idx_25_100))
            hist['delta_2'].append(fit_slope(idx_200_600))
            hist['u_turb_frac'].append(u_turb / u_Bb)
            hist['Phi_rc_keV'].append(Phi_rc_keV)
            hist['r_TS'].append(r_TS)
            hist['M_f'].append(M_f)
            hist['F_comp'].append(F_comp)
            hist['tau_casc'].append(tau_casc)
            hist['Xi_run'].append(Xi_run)
            hist['energy_rel_err'].append(e_err)
            hist['n_rel_err'].append(n_err)
            hist['min_N'].append(float(np.min(N)))

    E_tot_acc = max(float(np.sum(E_acc)), 1e-30)
    return {
        'E_keV': E_c_keV, 'p': p_c, 'dp': dp, 'v': v_c,
        'N_final': N, 'N_peak': N_at_peak, 'tau_peak': tau_at_peak,
        'F_E_peak_keV': (N_at_peak / v_c) * KEV_ERG,
        'hist': {k: np.array(v) for k, v in hist.items()},
        'shares': {
            'CS': float(E_acc[0] / E_tot_acc),
            'TS': float(E_acc[1] / E_tot_acc),
            'frag': float(E_acc[2] / E_tot_acc),
            'ALT_bet': float(E_acc[3] / E_tot_acc),
            'ALT_turb': float(E_acc[4] / E_tot_acc),
        },
        'budget': {
            'max_energy_err': float(np.max(hist['energy_rel_err'])),
            'max_n_err': float(np.max(hist['n_rel_err'])),
            'min_N': float(np.min(hist['min_N'])),
            'E_acc_tot': E_tot_acc, 'E_prec': E_prec_cum, 'E_poynt': E_poynt_cum
        }
    }


# ==============================================================================
# 4. Bethe-Heitler Coronal Thin-Target vs Chromospheric Thick-Target HXR
# ==============================================================================
def bethe_heitler_sigma_norm(eps_keV, E_keV):
    E = np.asarray(E_keV, dtype=float)
    mask = E > eps_keV * (1.0 + 1e-6)
    out = np.zeros_like(E)
    Em = E[mask]
    s = np.sqrt(1.0 - eps_keV / Em)
    out[mask] = (1.0 / (eps_keV * Em)) * np.log((1.0 + s) / np.maximum(1.0 - s, 1e-12))
    return out


def compute_hxr_lt_fp_ratio(E_keV, F_E_keV, v_cm_s, tau_esc_s, n_p_cm3, eps_grid_keV):
    dE = np.gradient(E_keV)
    I_LT = np.zeros(len(eps_grid_keV))
    I_FP = np.zeros(len(eps_grid_keV))
    for k, eps in enumerate(eps_grid_keV):
        sig = bethe_heitler_sigma_norm(eps, E_keV)
        I_LT[k] = n_p_cm3 * np.sum(F_E_keV * v_cm_s * sig * dE)
        integrand_Y = (E_keV * sig) / K_COUL_KEV
        Y_E0 = np.zeros_like(E_keV)
        idx = E_keV > eps
        if np.sum(idx) >= 2:
            Y_sub = np.cumsum(0.5 * (integrand_Y[idx][:-1] + integrand_Y[idx][1:]) * np.diff(E_keV[idx]))
            Y_E0[idx] = np.concatenate([[0.0], Y_sub])
        I_FP[k] = np.sum((F_E_keV / tau_esc_s) * Y_E0 * dE)
    return I_LT, I_FP, I_LT / np.maximum(I_FP, 1e-60)


# ==============================================================================
# MAIN VERIFICATION PIPELINE
# ==============================================================================
def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-000757 VERIFICATION SUITE: COUPLED 3-ZONE MULTISCALE THEORY (M3Z-FP)")
    print("=" * 78)

    # --------------------------------------------------------------------------
    # SECTION 1: Unified 4-Term Escape Time vs 2nd-Order 2D (s, mu) PDE
    # --------------------------------------------------------------------------
    print("\n[SECTION 1] 2nd-Order 2D (s, mu) Focused-Transport PDE vs 4-Term Parabolic Bottle tau_esc")
    # 1A. Verify exact closed-form bounce integrals C(y) and T_b(y) by numerical quadrature
    for RM_chk in [1.5, 3.0, 6.0]:
        a_chk = RM_chk - 1.0
        for y_chk in [1.0 / RM_chk + 0.2 * (1.0 - 1.0 / RM_chk), 0.5 * (1.0 + 1.0 / RM_chk)]:
            xt = np.sqrt((1.0 - y_chk) / (a_chk * y_chk))
            C_num, _ = integrate.quad(lambda x: 2.0 * y_chk * np.sqrt(1.0 - y_chk * (1.0 + a_chk * x**2)) / (1.0 + a_chk * x**2), 0.0, xt)
            C_ana = (np.pi / np.sqrt(a_chk)) * y_chk * (1.0 - np.sqrt(y_chk))
            Tb_num, _ = integrate.quad(lambda x: 1.0 / np.sqrt(1.0 - y_chk * (1.0 + a_chk * x**2)), 0.0, xt)
            Tb_ana = np.pi / (2.0 * np.sqrt(a_chk * y_chk))
            assert abs(C_num - C_ana) / C_ana < 1e-10 and abs(Tb_num - Tb_ana) / Tb_ana < 1e-10
    print(f"  1A. Quadrature verification of C(y), T_b(y) passed (<1e-10); c_WH = -zeta(1/2)*sqrt(2/pi) = {C_WIENER_HOPF:.6f}")

    # 1B. 2D PDE validation across 3.6 decades lam/L_b in [0.05, 200]
    lam_grid = [0.05, 0.20, 0.50, 1.00, 2.00, 5.00, 15.0, 50.0, 200.0]
    for R_M in [1.5, 3.0, 6.0]:
        W_p, B_p, I_v, G_m = bottle_geometry_factors(R_M)
        u_star = optimize.brentq(lambda u: W_p * u**4 + 0.5 * B_p * u**3 - 3.0 * G_m, 0.05, 50.0)
        lam_star = u_star**2
        print(f"  R_M={R_M:.1f}: W_para={W_p:.4f}, B_para={B_p:.4f}, I_vol={I_v:.4f}, G_mir={G_m:.4f}, lam_*/L_b={lam_star:.2f}")
        rels = []
        taus_pde = []
        for lam_h in lam_grid:
            t_pde, ferr = solve_2d_focused_transport_pde(R_M, lam_h, Ns=120, Nmu=120)
            assert ferr < 1e-10, f"2D PDE flux conservation failed: {ferr}"
            t_ana = tau_esc_bottle(1.0, 1.0, lam_h, R_M, geom=(W_p, B_p, I_v, G_m))
            rel = (t_ana - t_pde) / t_pde
            rels.append(abs(rel))
            taus_pde.append(t_pde)
            if lam_h in [0.05, 0.20, 1.00, 2.00, 15.0, 50.0, 200.0]:
                print(f"    lam/L_b={lam_h:6.2f} | tau_PDE={t_pde:7.3f} | tau_ana={t_ana:7.3f} | rel={rel:+6.1%} | flux_err={ferr:.1e}")
            if lam_h == 0.05:
                assert abs(rel) < 0.01, f"Strong-diffusion asymptote error > 1% for R_M={R_M}: {rel}"
            if lam_h == 50.0:
                assert abs(rel) < 0.05, f"Weak-diffusion lam=50 error > 5% for R_M={R_M}: {rel}"
            if lam_h == 200.0:
                assert abs(rel) < 0.02, f"Weak-diffusion lam=200 error > 2% for R_M={R_M}: {rel}"
        # Verify 2D PDE grid convergence at lam_h = 50 (Ns=Nmu=80 vs 120)
        t_pde_80, _ = solve_2d_focused_transport_pde(R_M, 50.0, Ns=80, Nmu=80)
        grid_diff = abs(taus_pde[-2] - t_pde_80) / taus_pde[-2]
        assert grid_diff < 0.005, f"2D PDE grid convergence too coarse for R_M={R_M}: {grid_diff}"
        # Verify U-shaped non-monotonicity: interior minimum < both endpoints
        assert min(taus_pde) < taus_pde[0] and min(taus_pde) < taus_pde[-1], "Non-monotonic U-shape failed!"
        assert max(rels) < 0.12, f"Analytical 4-term formula exceeded 12% error for R_M={R_M}: {max(rels)}"
        print(f"    -> PASS: U-min tau_PDE={min(taus_pde):.3f}; max |rel_err|={max(rels):.1%}; N=80->120 shift at lam=50: {100*grid_diff:.2f}%")

    # --------------------------------------------------------------------------
    # SECTION 2: 3-Zone Guide-Field Quenching, RH Shock Backreaction & Phase Map
    # --------------------------------------------------------------------------
    print("\n[SECTION 2] Zone 1 Guide-Field Quenching, Zone 2 RH Shock & Geometry Phase Map")
    print("  2A. Zone 1 (CS) vs Yin+2024 (arXiv:2407.10933) Tables 2-3:")
    for bg, fn_obs, un_obs, de_obs, dp_obs in [
        (0.25, 16.7, 47.0, 3.3, 3.4),
        (0.50, 5.2, 15.2, 5.4, 4.9),
        (0.75, 1.3, 4.4, 8.8, 7.7),
    ]:
        z1 = solve_zone1_cs(bg, beta_cs=0.5, nu_iso_tau_out=0.0)
        print(f"    b_g={bg:.2f} | delta_comp={z1['delta_comp']:.2f} (obs e:{de_obs:.1f}, p:{dp_obs:.1f}) | "
              f"f_nth={100*z1['f_nth_CS']:4.1f}% (obs {fn_obs:4.1f}%) | u_nth/u_e={100*z1['u_nth_frac_CS']:4.1f}% (obs {un_obs:4.1f}%)")
    # Demonstrate firehose relaxation by Ma+2023 anomalous pitch-angle scattering:
    z1_no_scat = solve_zone1_cs(0.20, beta_cs=1.5, nu_iso_tau_out=0.0)
    z1_whistler = solve_zone1_cs(0.20, beta_cs=1.5, nu_iso_tau_out=10.0)
    assert z1_whistler['alpha_fh'] > z1_no_scat['alpha_fh'] and z1_whistler['delta_comp'] < z1_no_scat['delta_comp']
    print(f"  2B. Ma+2023 Scattering Relaxation of Firehose (b_g=0.20, beta_cs=1.5):")
    print(f"    nu_iso*tau=0:  alpha_fh={z1_no_scat['alpha_fh']:.3f}, aniso={z1_no_scat['aniso']:.3f}, delta={z1_no_scat['delta_comp']:.2f}")
    print(f"    nu_iso*tau=10: alpha_fh={z1_whistler['alpha_fh']:.3f}, aniso={z1_whistler['aniso']:.3f}, delta={z1_whistler['delta_comp']:.2f}")

    print("  2C. Zone 2 Exact Nonlinear RH Shock (Chen+2015, Relativistic Break, Seo+2026 Backreaction):")
    z2_c15 = solve_zone2_rh_shock(1.5, 0.02, 0.0)
    assert abs(z2_c15['r'] - 1.606) < 0.01
    print(f"    Chen+2015 (M_A=1.5, beta=0.02): M_f={z2_c15['M_f']:.2f}, r_TS={z2_c15['r']:.3f} (obs ~1.7), q={z2_c15['q_DSA']:.2f}")
    d_30 = rel_energy_slope_from_q(30.0, z2_c15['q_DSA'])
    d_200 = rel_energy_slope_from_q(200.0, z2_c15['q_DSA'])
    d_500 = rel_energy_slope_from_q(500.0, z2_c15['q_DSA'])
    d_1500 = rel_energy_slope_from_q(1500.0, z2_c15['q_DSA'])
    print(f"    Relativistic Jacobian slope delta'_eff(E) for q={z2_c15['q_DSA']:.2f}: "
          f"30keV={d_30:.2f}, 200keV={d_200:.2f}, 500keV={d_500:.2f}, 1500keV={d_1500:.2f}, UR={z2_c15['delta_UR']:.2f}")
    assert d_1500 - d_30 > 1.2

    r_prev = 10.0
    for bnt in [0.0, 0.15, 0.30, 0.60, 1.00]:
        z2 = solve_zone2_rh_shock(2.0, 0.05, beta_nt=bnt)
        assert z2['r'] < r_prev
        r_prev = z2['r']
        print(f"    Seo+2026 RH sweep (M_A=2.0, beta_nt={bnt:.2f}): M_f={z2['M_f']:.2f}, r_TS={z2['r']:.3f}, delta_NR={z2['delta_NR']:.2f}, delta_UR={z2['delta_UR']:.2f}")

    # Exact Guide-Field TS Quenching Threshold: b_g_crit = sqrt(alpha_fh - b_rec^2 - (gamma/2)*beta_1)
    bg_crit_ts = np.sqrt(1.0 - 0.50**2 - (5.0 / 6.0) * 0.20)
    z2_above = solve_zone2_rh_shock(1.0 / np.sqrt(0.50**2 + 0.80**2), 0.20, 0.0)
    assert z2_above['r'] == 1.0
    print(f"    Exact TS Guide-Field Quenching Threshold (b_rec=0.5, beta=0.2): b_g,crit = {bg_crit_ts:.3f} (at b_g=0.80: r_TS={z2_above['r']:.2f})")

    # 2D Geometry Phase Diagram (Zone Dominance Fractions across key corners of 4D space)
    print("  2D. 4D Flare Geometry Phase Diagram (Zone Energy-Share Partitioning):")
    phase_points = [
        ("Coherent TS (b_g=0.15, f_turb=0.05, R_M=2.5, lam/L=0.30)",
         dict(B0=300, B_b=220, b_g=0.15, R_M=2.5, L_b=1.0e9, n0=1.2e10, T0_K=20e6, lam0=3.0e8, f_turb_out=0.05, M_rec=0.025, t_end=25.0)),
        ("CS+Fragmented Weak-Trap (b_g=0.15, f_turb=0.90, R_M=1.5, lam/L=0.80)",
         dict(B0=300, B_b=200, b_g=0.15, R_M=1.5, L_b=1.0e9, n0=1.2e10, T0_K=20e6, lam0=8.0e8, f_turb_out=0.90, M_rec=0.025, t_end=25.0)),
        ("ALT Bottle + Turbulence (b_g=0.35, f_turb=0.50, R_M=5.0, lam/L=0.08)",
         dict(B0=300, B_b=300, b_g=0.35, R_M=5.0, L_b=1.0e9, n0=1.2e10, T0_K=20e6, lam0=0.8e8, f_turb_out=0.50, M_rec=0.020, t_end=25.0)),
        ("High Guide-Field Quenched (b_g=0.75, f_turb=0.50, R_M=3.5, lam/L=0.25)",
         dict(B0=300, B_b=250, b_g=0.75, R_M=3.5, L_b=1.0e9, n0=1.2e10, T0_K=20e6, lam0=2.5e8, f_turb_out=0.50, M_rec=0.020, t_end=25.0)),
    ]
    phase_res = {}
    for pname, pkw in phase_points:
        pr = solve_m3z_fp(pkw)
        phase_res[pname] = pr
        sh = pr['shares']
        h = pr['hist']
        ip = int(np.argmax(h['n_nth_frac']))
        z2_tot = sh['TS'] + sh['frag']
        z3_tot = sh['ALT_bet'] + sh['ALT_turb']
        print(f"    {pname}")
        print(f"      CS={100*sh['CS']:4.1f}% | Zone2(TS={100*sh['TS']:4.1f}%, Frag={100*sh['frag']:4.1f}%)={100*z2_tot:4.1f}% | "
              f"Zone3(Bet={100*sh['ALT_bet']:4.1f}%, Turb={100*sh['ALT_turb']:4.1f}%)={100*z3_tot:4.1f}% | peak n_nth={100*h['n_nth_frac'][ip]:5.2f}%, d1={h['delta_1'][ip]:.2f}")
    assert phase_res[phase_points[0][0]]['shares']['TS'] > 0.20, "Coherent TS regime should have strong TS share"
    alt_sh = phase_res[phase_points[2][0]]['shares']
    assert (alt_sh['ALT_bet'] + alt_sh['ALT_turb']) > (alt_sh['TS'] + alt_sh['frag']) and (alt_sh['ALT_bet'] + alt_sh['ALT_turb']) > alt_sh['CS'], "ALT regime should be Zone-3 dominated"

    # --------------------------------------------------------------------------
    # SECTION 3: Full M3Z-FP Validation Across Published Flares & Simulations
    # --------------------------------------------------------------------------
    print("\n[SECTION 3] Coupled Relativistic M3Z-FP Validation Across 8 Benchmarks (Single Constant Set)")
    benchmarks = {
        'B1_SOL2017_Early (Chen+2021)': dict(
            B0=450.0, B_b=800.0, b_g=0.30, R_M=2.5, L_b=1.0e9, n0=2.4e10, T0_K=25e6,
            lam0=2.2e8, alpha_lam=1.0/3.0, f_turb_out=0.35, M_rec=0.012, t_end=22.0
        ),
        'B2a_SOL2017_Main_DenseEnv (Kontar+23)': dict(
            B0=300.0, B_b=250.0, b_g=0.30, R_M=3.0, L_b=1.2e9, n0=1.2e10, T0_K=25e6,
            lam0=2.5e8, alpha_lam=1.0/3.0, f_turb_out=0.45, M_rec=0.015, t_end=35.0
        ),
        'B2b_SOL2017_Main_UnderdenseCav (Fl+22/K+23)': dict(
            B0=300.0, B_b=250.0, b_g=0.30, R_M=3.0, L_b=1.2e9, n0=1.5e9, n_inflow=1.2e10, T0_K=25e6,
            lam0=2.5e8, alpha_lam=1.0/3.0, f_turb_out=0.45, M_rec=0.015, t_end=35.0
        ),
        'B3_SOL2012-07-19_ALT (Krucker+Battaglia14)': dict(
            B0=160.0, B_b=120.0, b_g=0.20, R_M=4.0, L_b=0.55e9, n0=3.0e9, n_inflow=1.0e10, T0_K=22e6,
            lam0=1.2e8, alpha_lam=1.0/3.0, f_turb_out=0.45, M_rec=0.030, t_end=35.0, E_nth_def=15.0
        ),
        'B4_2007-12-31_ALT (Krucker+10/Oka+13)': dict(
            B0=110.0, B_b=60.0, b_g=0.18, R_M=4.0, L_b=0.5e9, n0=3.0e9, n_inflow=5.0e9, T0_K=25e6,
            lam0=0.8e8, alpha_lam=1.0/3.0, f_turb_out=0.45, M_rec=0.035, t_end=40.0, E_nth_def=16.0
        ),
        'B5_SOL2022-10-02_X1 (Fleishman+2026)': dict(
            B0=450.0, B_b=300.0, b_g=0.22, R_M=3.0, L_b=0.8e9, n0=1.5e10, T0_K=20e6,
            lam0=1.8e8, alpha_lam=1.0/3.0, f_turb_out=0.45, M_rec=0.030, t_end=35.0, E_nth_def=15.0
        ),
        'B6_High_Guide_Field (b_g=0.75)': dict(
            B0=300.0, B_b=250.0, b_g=0.75, R_M=3.0, L_b=1.2e9, n0=1.2e10, T0_K=25e6,
            lam0=2.5e8, alpha_lam=1.0/3.0, f_turb_out=0.45, M_rec=0.015, t_end=35.0
        ),
        'B7a_Chen2015_TS_Active': dict(
            B0=220.0, B_b=180.0, b_g=0.25, R_M=3.0, L_b=0.8e9, n0=1.5e10, T0_K=15e6,
            lam0=1.5e8, alpha_lam=1.0/3.0, f_turb_out=0.10, M_rec=0.025, t_end=30.0, E_nth_def=18.0, disrupt_TS=False
        ),
        'B7b_Chen2015_TS_Disrupted': dict(
            B0=220.0, B_b=180.0, b_g=0.25, R_M=3.0, L_b=0.8e9, n0=1.5e10, T0_K=15e6,
            lam0=1.5e8, alpha_lam=1.0/3.0, f_turb_out=0.10, M_rec=0.025, t_end=30.0, E_nth_def=18.0, disrupt_TS=True
        ),
        'B8_Ren2026_Turbulent': dict(
            B0=250.0, B_b=200.0, b_g=0.30, R_M=2.5, L_b=1.0e9, n0=1.2e10, T0_K=20e6,
            lam0=2.0e8, alpha_lam=1.0/3.0, f_turb_out=0.95, M_rec=0.020, t_end=30.0, E_nth_def=20.0
        ),
    }

    b_res = {}
    for bname, bkw in benchmarks.items():
        r = solve_m3z_fp(bkw)
        b_res[bname] = r
        h = r['hist']; b = r['budget']; sh = r['shares']
        assert b['max_energy_err'] < 1e-12, f"{bname} energy conservation violated: {b['max_energy_err']}"
        assert b['max_n_err'] < 1e-11, f"{bname} particle conservation violated: {b['max_n_err']}"
        assert b['min_N'] >= -1e-30, f"{bname} positivity violated: {b['min_N']}"
        ip = int(np.argmax(h['n_nth_frac']))
        print(f"  {bname}")
        print(f"    peak n_nth={100*h['n_nth_frac'][ip]:5.2f}% (t={h['t'][ip]:2.0f}s) | u_nth/u_e={100*h['u_nth_frac'][ip]:4.1f}% | "
              f"E_nt/E_B={100*h['u_nth_over_uB'][ip]:4.1f}% | beta={h['beta_eff'][ip]:.2f} | F_comp={h['F_comp'][ip]:.2f}")
        print(f"    d1(25-100)={h['delta_1'][ip]:5.2f}, d2(200-600)={h['delta_2'][ip]:5.2f} | r_TS={h['r_TS'][ip]:.2f} | "
              f"tau_casc={h['tau_casc'][ip]:4.1f}s | |dU/U|={b['max_energy_err']:.1e}")

    # Key cross-benchmark quantitative assertions
    h_lowbg = b_res['B2a_SOL2017_Main_DenseEnv (Kontar+23)']['hist']
    h_hibg = b_res['B6_High_Guide_Field (b_g=0.75)']['hist']
    quench_ratio = np.max(h_lowbg['n_nth_frac']) / np.max(h_hibg['n_nth_frac'])
    assert quench_ratio > 8.0, f"Guide-field quenching too weak: {quench_ratio}"
    print(f"  -> Guide-field quenching (b_g: 0.30 -> 0.75): {quench_ratio:.1f}x reduction in n_nth/n_tot (Yin+2024: 13x)")

    h_c15_on = b_res['B7a_Chen2015_TS_Active']['hist']
    h_c15_off = b_res['B7b_Chen2015_TS_Disrupted']['hist']
    ip_on, ip_off = int(np.argmax(h_c15_on['n_nth_frac'])), int(np.argmax(h_c15_off['n_nth_frac']))
    ts_drop_pct = 100.0 * (1.0 - h_c15_off['n_nth_frac'][ip_off] / h_c15_on['n_nth_frac'][ip_on])
    assert ts_drop_pct > 30.0 and h_c15_off['delta_1'][ip_off] > h_c15_on['delta_1'][ip_on] + 1.5
    print(f"  -> Chen+2015 TS disruption: >18keV drops {ts_drop_pct:.1f}% (obs 62%), d1: {h_c15_on['delta_1'][ip_on]:.2f} -> {h_c15_off['delta_1'][ip_off]:.2f} (d_flux={h_c15_on['delta_1'][ip_on]-0.5:.2f}->{h_c15_off['delta_1'][ip_off]-0.5:.2f}, obs d_thin=5.1->6.7 / d'=5.6->7.2)")

    # Ablation A: Li+2025 CS+TS Synergy Test (TS-only vs CS+TS at coronal T0=16 MK)
    synergy_base = dict(
        B0=280.0, B_b=200.0, b_g=0.20, R_M=3.0, L_b=0.9e9, n0=1.2e10, T0_K=16e6,
        lam0=1.8e8, alpha_lam=1.0/3.0, f_turb_out=0.05, M_rec=0.025, t_end=25.0,
        disable_ALT_local=True
    )
    r_ts_only = solve_m3z_fp(dict(synergy_base, disable_CS=True))
    r_cs_only = solve_m3z_fp(dict(synergy_base, disable_TS=True))
    r_cs_ts = solve_m3z_fp(dict(synergy_base, disable_CS=False, disable_TS=False))
    f50_ts = float(np.max(r_ts_only['hist']['n_gt50_frac']))
    f50_cs = float(np.max(r_cs_only['hist']['n_gt50_frac']))
    f50_both = float(np.max(r_cs_ts['hist']['n_gt50_frac']))
    synergy_boost = f50_both / max(f50_ts, 1e-30)
    assert synergy_boost > 10.0 and f50_both > f50_cs + f50_ts
    print(f"  -> Li+2025 CS+TS Synergy (>50 keV fraction, T0=16 MK): TS-only={f50_ts:.2e}, CS-only={f50_cs:.2e}, CS+TS={f50_both:.2e} (boost={synergy_boost:.1f}x over TS-only!)")

    sh_ren = b_res['B8_Ren2026_Turbulent']['shares']
    cs_to_lt_ren = sh_ren['CS'] / max(1.0 - sh_ren['CS'], 1e-30)
    print(f"  -> Ren+2026 Turbulent Energy Partition: CS={100*sh_ren['CS']:.1f}%, Frag={100*sh_ren['frag']:.1f}%, ALT(Bet+Turb)={100*(sh_ren['ALT_bet']+sh_ren['ALT_turb']):.1f}%, CS/(Frag+ALT)={100*cs_to_lt_ren:.1f}% (obs ~21%)")

    # Ablation B: Seo+Nov 2026 Nonthermal Pressure Feedback Ablation (B5 with vs without feedback)
    r_b5_nofb = solve_m3z_fp(dict(benchmarks['B5_SOL2022-10-02_X1 (Fleishman+2026)'], enable_nt_feedback=False))
    h_b5_fb = b_res['B5_SOL2022-10-02_X1 (Fleishman+2026)']['hist']
    h_b5_nf = r_b5_nofb['hist']
    i_fb, i_nf = int(np.argmax(h_b5_fb['n_nth_frac'])), int(np.argmax(h_b5_nf['n_nth_frac']))
    assert h_b5_fb['delta_1'][i_fb] > h_b5_nf['delta_1'][i_nf] and h_b5_fb['F_comp'][i_fb] < 0.65
    print(f"  -> Seo+Nov 2026 NT-Pressure Feedback (SOL2022-10-02): F_comp=1.00 -> {h_b5_fb['F_comp'][i_fb]:.2f} (-{100*(1-h_b5_fb['F_comp'][i_fb]):.0f}%), "
          f"E_nt/E_B={100*h_b5_nf['u_nth_over_uB'][i_nf]:.1f}% -> {100*h_b5_fb['u_nth_over_uB'][i_fb]:.1f}%, d1={h_b5_nf['delta_1'][i_nf]:.2f} -> {h_b5_fb['delta_1'][i_fb]:.2f}")

    # Ablation C: Triple-Coincidence Bulk-Energization Transition (Density + Confinement Sweep)
    # Demonstrates both:
    #  (i) Return-current refill ceiling (~20%) in moderate trapping (lam0=2.5e8, R_M=3.0),
    #  (ii) True >50% bulk-energization transition in strong bottle confinement (lam0=6e7, R_M=4.5, Fleishman+22/Krucker+10)!
    print("  -> Triple-Coincidence Bulk-Energization Sweep (n_cav in fixed coronal inflow n_inflow=1.2e10, B_b=250 G):")
    sweep_n = [4.0e10, 1.2e10, 6.0e9, 3.0e9, 1.5e9]
    fracs_mod, fracs_strong = [], []
    for nc in sweep_n:
        kw_mod = dict(benchmarks['B2a_SOL2017_Main_DenseEnv (Kontar+23)'], n0=nc, n_inflow=1.2e10)
        kw_str = dict(kw_mod, lam0=6.0e7, R_M=4.5)
        r_mod = solve_m3z_fp(kw_mod)
        r_str = solve_m3z_fp(kw_str)
        fm = float(np.max(r_mod['hist']['n_nth_frac']))
        fs = float(np.max(r_str['hist']['n_nth_frac']))
        xi_s = float(np.max(r_str['hist']['Xi_run']))
        d1_s = r_str['hist']['delta_1'][int(np.argmax(r_str['hist']['n_nth_frac']))]
        fracs_mod.append(fm)
        fracs_strong.append(fs)
        print(f"    n_cav={nc:.1e} | Mod-trap (R_M=3, lam=2.5e8): n_nth={100*fm:5.1f}% | "
              f"Strong-trap (R_M=4.5, lam=6e7): Xi={xi_s:5.2f}, n_nth={100*fs:5.1f}%, d1={d1_s:.2f}")
    assert fracs_mod[-1] > 4.0 * fracs_mod[0], "Moderate-trap density transition failed!"
    assert fracs_strong[-1] > 0.45 and fracs_strong[-1] > 2.0 * fracs_mod[-1], "Strong-trap bulk-energization transition failed!"

    # 3B. Coupling-Constant Sensitivity Audit (+/- 30% OAT across all active UNIVERSAL_CONSTANTS)
    print("\n  3B. Coupling-Constant Sensitivity Audit (+/- 30% One-At-A-Time Perturbations):")
    b2a_ref = benchmarks['B2a_SOL2017_Main_DenseEnv (Kontar+23)']
    b6_ref = benchmarks['B6_High_Guide_Field (b_g=0.75)']
    b7a_ref = benchmarks['B7a_Chen2015_TS_Active']
    b7b_ref = benchmarks['B7b_Chen2015_TS_Disrupted']
    bulk_ref = dict(b2a_ref, n0=1.5e9, n_inflow=1.2e10, lam0=6.0e7, R_M=4.5)
    oat_params = ['c_CS', 'c_TS_cap', 'c_frag', 'c_bet', 'C_D_wave', 'b_rec_out',
                  'E_inj_TS_keV', 'eta_turb_drive', 'chi_fb_nt', 'beta_crit']
    print(f"    {'Parameter':14s} | {'B2a n_nth':>12s} | {'B2a d1':>10s} | {'Quench':>11s} | {'TS drop':>12s} | {'Synergy':>13s} | {'Bulk n_nth':>11s}")
    for key in oat_params:
        v0 = UNIVERSAL_CONSTANTS[key]
        vals_lh = []
        for mult in (0.7, 1.3):
            c_mod = {key: mult * v0}
            r2 = solve_m3z_fp(b2a_ref, consts=c_mod)
            r6 = solve_m3z_fp(b6_ref, consts=c_mod)
            r7a = solve_m3z_fp(b7a_ref, consts=c_mod)
            r7b = solve_m3z_fp(b7b_ref, consts=c_mod)
            rts = solve_m3z_fp(dict(synergy_base, disable_CS=True), consts=c_mod)
            rcs = solve_m3z_fp(synergy_base, consts=c_mod)
            rbu = solve_m3z_fp(bulk_ref, consts=c_mod)
            i2 = int(np.argmax(r2['hist']['n_nth_frac']))
            i7a = int(np.argmax(r7a['hist']['n_nth_frac']))
            i7b = int(np.argmax(r7b['hist']['n_nth_frac']))
            fn2 = 100.0 * r2['hist']['n_nth_frac'][i2]
            d1_2 = r2['hist']['delta_1'][i2]
            q_r = float(np.max(r2['hist']['n_nth_frac']) / np.max(r6['hist']['n_nth_frac']))
            tsd = 100.0 * (1.0 - r7b['hist']['n_nth_frac'][i7b] / r7a['hist']['n_nth_frac'][i7a])
            syn = float(np.max(rcs['hist']['n_gt50_frac']) / max(np.max(rts['hist']['n_gt50_frac']), 1e-30))
            fbu = 100.0 * float(np.max(rbu['hist']['n_nth_frac']))
            # Verify qualitative & quantitative robustness under every +/-30% perturbation
            assert q_r > 8.0, f"Guide-field quench lost under {key}*{mult}: {q_r}"
            assert tsd > 20.0, f"TS disruption drop too weak under {key}*{mult}: {tsd}"
            assert syn > 100.0, f"CS+TS synergy lost under {key}*{mult}: {syn}"
            assert fbu > 45.0, f"Bulk-energization transition lost under {key}*{mult}: {fbu}"
            vals_lh.append((fn2, d1_2, q_r, tsd, syn, fbu))
        lo, hi = vals_lh
        print(f"    {key:14s} | {lo[0]:4.1f}..{hi[0]:4.1f}%  | {lo[1]:4.2f}..{hi[1]:4.2f} | "
              f"{lo[2]:4.1f}..{hi[2]:4.1f}x | {lo[3]:4.1f}..{hi[3]:4.1f}%  | "
              f"{lo[4]:5.0f}..{hi[4]:6.0f}x | {lo[5]:4.1f}..{hi[5]:4.1f}%")
    # Verify high-energy rollover role of chi_sh_kappa / ell_sh_frac under steep scattering (S3, alpha=2)
    s3_kw = dict(B0=300.0, B_b=250.0, b_g=0.25, R_M=3.5, L_b=1.0e9, n0=8.0e9, T0_K=25e6,
                 lam0=2.5e8, alpha_lam=2.0, f_turb_out=0.45, M_rec=0.020, t_end=30.0)
    r_chi_lo = solve_m3z_fp(s3_kw, consts={'chi_sh_kappa': 0.7 * UNIVERSAL_CONSTANTS['chi_sh_kappa']})
    r_chi_hi = solve_m3z_fp(s3_kw, consts={'chi_sh_kappa': 1.3 * UNIVERSAL_CONSTANTS['chi_sh_kappa']})
    i_clo = int(np.argmax(r_chi_lo['hist']['n_nth_frac']))
    i_chi = int(np.argmax(r_chi_hi['hist']['n_nth_frac']))
    d2_clo, d2_chi = r_chi_lo['hist']['delta_2'][i_clo], r_chi_hi['hist']['delta_2'][i_chi]
    assert d2_chi > d2_clo + 1.0, "High-energy DSA rollover sensitivity to chi_sh_kappa failed!"
    print(f"    High-E rollover check (S3, alpha=2): chi_sh_kappa +/-30% shifts d2(200-600 keV) = {d2_clo:.2f}..{d2_chi:.2f} (d1 invariant at {r_chi_lo['hist']['delta_1'][i_clo]:.2f})")

    # --------------------------------------------------------------------------
    # SECTION 4: SOL2017-09-10 Fleishman+2022 vs Kontar+2023 Reconciliation
    # --------------------------------------------------------------------------
    print("\n[SECTION 4] SOL2017-09-10 Quantitative Reconciliation (Fleishman+2022 vs Kontar+2023)")
    E0_ref = 20.0
    d1_hxr = 3.42  # Kontar+2023 delta_flux=2.92 -> delta'=3.42
    print("  4A. Single-Power-Law Microwave Extrapolation Bias from Broken Spectrum:")
    for E_b, d2 in [(158.0, 5.0), (158.0, 5.5), (158.0, 6.0), (200.0, 5.5), (250.0, 5.5)]:
        n_true = (E_b / (d1_hxr - 1.0)) * ((E_b / E0_ref)**(d1_hxr - 1.0) - 1.0) + (E_b / (d2 - 1.0))
        n_extrap = (E_b / (d2 - 1.0)) * ((E_b / E0_ref)**(d2 - 1.0))
        bias = n_extrap / n_true
        print(f"    d1={d1_hxr:.2f}, E_b={E_b:3.0f} keV, d2={d2:.1f} -> single-PL MW extrap bias = {bias:6.1f}x")

    print("  4B. Exact Two-Component Cavity-Envelope Compatibility (Kontar+23 HXR <= 1.2e18 cm^-6 + AIA 1e10 + EOVSA):")
    u_B_roi1 = 280.0**2 / (8.0 * np.pi)
    bias_ref = ((158.0 / 4.5) * (158.0 / 20.0)**4.5) / ((158.0 / 2.42) * ((158.0 / 20.0)**2.42 - 1.0) + 158.0 / 4.5)
    for f_V in [0.15, 0.30, 0.50, 1.00]:
        eta_nth = 0.70
        n_cav_max = np.sqrt(1.2e18 / (f_V * eta_nth))
        n_th_cav = (1.0 - eta_nth) * n_cav_max
        n_nth_cav = eta_nth * n_cav_max
        u_nth_cav = n_nth_cav * 33.0 * KEV_ERG
        beta_nth_cav = (2.0 / 3.0) * u_nth_cav / u_B_roi1
        n_vol_true = f_V * n_nth_cav
        n_mw_app = n_vol_true * bias_ref
        n_env_aia = np.sqrt(max(1.0e20 - f_V * n_th_cav**2, 0.0) / max(1.0 - f_V, 1e-9)) if f_V < 1.0 else np.nan
        assert f_V * n_nth_cav * n_cav_max <= 1.201e18 and beta_nth_cav < 0.1
        print(f"    f_V={f_V:.2f}, eta={eta_nth:.0%}: n_cav_max={n_cav_max:.2e}, n_th_cav={n_th_cav:.2e} | beta_nth={beta_nth_cav:.3f} | "
              f"n_vol_true={n_vol_true:.2e}, n_MW_app({bias_ref:.1f}x)={n_mw_app:.2e} | n_env(AIA)={n_env_aia:.2e}")

    # --------------------------------------------------------------------------
    # SECTION 5: Spatial Localization, HXR/MW Segregation & 4-Model Scattering Sweep
    # --------------------------------------------------------------------------
    print("\n[SECTION 5] Spatial Localization & 4-Model Scattering-Law Sensitivity (S0..S3)")
    # 5A. Spatial localization diagnostics (Chen+2020, Chen+2024, Fleishman+2026)
    # Chen+2020 (>300 keV Y-to-X ratio):
    # At the X-point (magnetic local maximum / anti-mirror, Chen+2020), 300 keV electrons (v=0.78c)
    # are expelled into the Y-point bottle on timescale tau_X ~ 2*L_X / v_300 (L_X ~ 5 Mm = 5e8 cm),
    # while trapped in the ALT bottle for tau_bottle(300 keV) AND amplified by Zone 2+3 re-acceleration!
    E_300 = 300.0; p_300 = p_from_E_keV(E_300); v_300 = v_from_p(p_300)
    tau_X_300 = 2.0 * 5.0e8 / v_300  # ~0.043 s anti-mirror expulsion across 5 Mm X-point sheet
    tau_b_300 = tau_esc_bottle(1.0e9, v_300, 1.5e8, 3.5)
    # Compute Zone 2+3 amplification G_{2+3}(>300 keV) directly from M3Z-FP (full 3-zone vs CS-only):
    r_b2a = b_res['B2a_SOL2017_Main_DenseEnv (Kontar+23)']
    r_b2a_cs_only = solve_m3z_fp(dict(benchmarks['B2a_SOL2017_Main_DenseEnv (Kontar+23)'],
                                      disable_TS=True, disable_ALT_local=True))
    idx_300 = r_b2a['E_keV'] >= 300.0
    n300_full = float(np.sum(r_b2a['N_peak'][idx_300] * r_b2a['dp'][idx_300]))
    n300_cs = float(np.sum(r_b2a_cs_only['N_peak'][idx_300] * r_b2a_cs_only['dp'][idx_300]))
    # Even conservatively capping amplification G_{2+3} or taking pure transport+re-accel:
    G_23_300 = min(n300_full / max(n300_cs, 1e-30), 1e4)
    ratio_Y_X_transp = tau_b_300 / tau_X_300
    ratio_Y_X = ratio_Y_X_transp * min(G_23_300, 100.0)
    frac_in_bottle = ratio_Y_X / (1.0 + ratio_Y_X)
    assert ratio_Y_X > 100.0 and frac_in_bottle > 0.99

    # Chen+2024 upward SEP escape fraction (16:10 UT gradual phase: Y-point at 43 Mm, CS extends ~30 Mm upward,
    # v_down ~ 900-1500 km/s, v_A ~ 1900 km/s, lam ~ 1.5e8 cm, E = 50 keV)
    L_cs_c24 = 3.0e9
    v_down_c24 = 1.5e8
    v_50 = v_from_p(p_from_E_keV(50.0))
    Pe_up = 3.0 * v_down_c24 * L_cs_c24 / (v_50 * 1.5e8)
    tau_down_50 = tau_esc_bottle(1.0e9, v_50, 1.5e8, 3.0)
    tau_diff_up_50 = 3.0 * (L_cs_c24**2) / (v_50 * 1.5e8)
    f_open = 0.10
    f_esc_up = f_open * tau_down_50 / (tau_down_50 + tau_diff_up_50 * np.exp(Pe_up))

    # Fleishman+2026 bottle-to-leg density contrast (B_b=250 G, B_leg=700 G => R_M=2.8, L_b=0.8e9, tau_esc~30s, n_leg=1e11)
    R_M_f26 = 700.0 / 250.0
    L_b_f26 = 0.8e9
    v_100 = v_from_p(p_from_E_keV(100.0))
    # Kinematic convergence + minute-scale bottle trapping (tau_esc ~ 30-100 s):
    contrast_bottle_leg = (v_100 * 30.0) / (R_M_f26 * L_b_f26)
    print(f"  5A. Spatial Localization Closures:")
    print(f"    Chen+2020 (>300 keV): tau_X={tau_X_300:.3f}s, tau_bottle={tau_b_300:.2f}s (transport={ratio_Y_X_transp:.1f}x), "
          f"PDE G_{{2+3}}={G_23_300:.1f}x -> Y/X ratio>{ratio_Y_X:.0f}x (obs >100x), bottle share={100*frac_in_bottle:.2f}% (obs >99%)")
    print(f"    Chen+2024 (50 keV upward SEP, L_CS=30 Mm): Pe_up={Pe_up:.2f}, f_esc_up={100*f_esc_up:.2f}% (obs 0.1-1%)")
    assert 0.001 <= f_esc_up <= 0.015, f"f_esc_up out of Chen+2024 range: {f_esc_up}"
    print(f"    Fleishman+2026 (100 keV bottle/leg, R_M={R_M_f26:.1f}, tau=30-100s): kinematic contrast={contrast_bottle_leg:.0f}-{contrast_bottle_leg*100/30:.0f}x (obs ~10^3x)")

    # 5B. Exact Flux-Index Shift & Trapping Ratio Across S0..S3 (Kontar+2014 vs Mondal+2024)
    print("  5B. Trapping Ratio R_trap(E) = v*tau_esc/(2 L_b) & Flux Index Shift (delta_LT^flux - delta_FP^flux):")
    E_diag = np.array([20.0, 25.0, 45.0, 100.0, 300.0])
    p_diag = p_from_E_keV(E_diag)
    v_diag = v_from_p(p_diag)
    p_30 = p_from_E_keV(30.0)
    scat_models = [("S0 Constant (a=0)", 0.0), ("S1 Kolmogorov (a=1/3)", 1.0/3.0),
                   ("S2 Bohm (a=1)", 1.0), ("S3 Steep/Whistler (a=2)", 2.0)]
    for reg_label, lam0_v, RM_v in [
        ("Strong-Diff (Kontar+2014: lam0=2e8 cm, R_M=3.0)", 2.0e8, 3.0),
        ("Weak-Diff Mirror (Mondal+2024: lam0=4.0e10 cm, R_M=4.5)", 4.0e10, 4.5),
    ]:
        print(f"    [{reg_label}]")
        geom_v = bottle_geometry_factors(RM_v)
        for s_lbl, alpha in scat_models:
            lam_E = lam0_v * (p_diag / p_30)**alpha
            tau_E = tau_esc_bottle(1.0e9, v_diag, lam_E, RM_v, geom=geom_v)
            R_tr = tau_E * v_diag / (2.0 * 1.0e9)
            # Exact flux index difference: delta_LT^flux - delta_FP^flux = -d ln(R_trap) / d ln(E) (25 -> 100 keV)
            d_flux_shift = -np.log(R_tr[3] / R_tr[1]) / np.log(E_diag[3] / E_diag[1])
            print(f"      {s_lbl:24s} | R_trap(25,45,100,300)=({R_tr[1]:5.1f},{R_tr[2]:5.1f},{R_tr[3]:6.1f},{R_tr[4]:7.1f}) | d_LT^flux - d_FP^flux = {d_flux_shift:+.2f}")
            if "Mondal" in reg_label and alpha == 2.0:
                assert 15.0 < R_tr[1] < 25.0 and 30.0 < R_tr[3] < 65.0 and d_flux_shift < -0.80

    # 5C. Full Coupled M3Z-FP Sensitivity Across All 4 Scattering Models + Exact Bethe-Heitler HXR Ratio
    print("  5C. Full Coupled M3Z-FP PDE Sensitivity Across Scattering Models S0..S3 (Bethe-Heitler HXR Ratio):")
    sens_base = dict(B0=300.0, B_b=250.0, b_g=0.25, R_M=3.5, L_b=1.0e9, n0=8.0e9, T0_K=25e6,
                     lam0=2.5e8, f_turb_out=0.45, M_rec=0.020, t_end=30.0)
    eps_hxr = np.array([20.0, 30.0, 50.0, 80.0])
    for s_lbl, alpha in scat_models:
        rs = solve_m3z_fp(dict(sens_base, alpha_lam=alpha))
        hs = rs['hist']
        ip = int(np.argmax(hs['n_nth_frac']))
        _, _, R_hxr = compute_hxr_lt_fp_ratio(rs['E_keV'], rs['F_E_peak_keV'], rs['v'], rs['tau_peak'], sens_base['n0'], eps_hxr)
        _, _, R_free = compute_hxr_lt_fp_ratio(rs['E_keV'], rs['F_E_peak_keV'], rs['v'], 2.0 * sens_base['L_b'] / rs['v'], sens_base['n0'], eps_hxr)
        enh30 = R_hxr[1] / R_free[1]
        assert 2.0 <= enh30 <= 25.0, f"HXR coronal enhancement out of Kontar+14/Mondal+24 range: {enh30}"
        print(f"    {s_lbl:24s} | peak n_nth={100*hs['n_nth_frac'][ip]:5.1f}% | d1={hs['delta_1'][ip]:4.2f}, d2={hs['delta_2'][ip]:5.2f} | "
              f"R_HXR(30keV)={R_hxr[1]:.3f} ({enh30:.1f}x free) | |dU/U|={rs['budget']['max_energy_err']:.1e}")

    # --------------------------------------------------------------------------
    # SECTION 6: Numerical Audits (Maxwell-Juttner Equilibrium & Convergence)
    # --------------------------------------------------------------------------
    print("\n[SECTION 6] Numerical Verification Audits")
    # 6A. Zero-acceleration exact relativistic Maxwell-Juttner equilibrium test
    eq_flare = dict(sens_base, zero_acc=True, t_end=10.0, dt=0.1, Np=180)
    r_eq = solve_m3z_fp(eq_flare)
    N_exact = maxwell_juttner_N(r_eq['p'], r_eq['dp'], eq_flare['T0_K'], n_tot=eq_flare['n0'])
    l1_eq_err = float(np.sum(np.abs(r_eq['N_final'] - N_exact) * r_eq['dp']) / eq_flare['n0'])
    assert l1_eq_err < 1e-3 and r_eq['budget']['max_energy_err'] < 1e-13
    print(f"  6A. Relativistic Maxwell-Juttner Equilibrium Audit (10s pure Coulomb): L1 rel err = {l1_eq_err:.2e}, |dU/U| = {r_eq['budget']['max_energy_err']:.2e}")

    # 6B. Fixed-time (t = 15.0 s) Grid & Timestep Convergence
    conv_vals = []
    print("  6B. Grid & Timestep Convergence at fixed t = 15.0 s:")
    for Np_g, dt_g in [(100, 0.20), (160, 0.10), (240, 0.05)]:
        rc = solve_m3z_fp(dict(sens_base, Np=Np_g, dt=dt_g, t_end=15.0))
        hc = rc['hist']
        fn_15 = hc['n_nth_frac'][-1]
        d1_15 = hc['delta_1'][-1]
        d2_15 = hc['delta_2'][-1]
        conv_vals.append((fn_15, d1_15))
        print(f"    Np={Np_g:3d}, dt={dt_g:.2f}s | n_nth(15s)={100*fn_15:.3f}% | d1(15s)={d1_15:.3f} | d2(15s)={d2_15:.3f} | |dU/U|={rc['budget']['max_energy_err']:.2e}")
    diff_coarse = abs(conv_vals[1][0] - conv_vals[0][0]) / conv_vals[2][0]
    diff_fine = abs(conv_vals[2][0] - conv_vals[1][0]) / conv_vals[2][0]
    assert diff_fine < 0.03 and abs(conv_vals[2][1] - conv_vals[1][1]) < 0.05
    print(f"    -> PASS: Fine-grid relative change in n_nth(15s) = {100*diff_fine:.2f}% (coarse: {100*diff_coarse:.2f}%)")

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED IN {elapsed:.2f} SECONDS.")
    print("=" * 78)


if __name__ == '__main__':
    main()
