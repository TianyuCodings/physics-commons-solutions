#!/usr/bin/env python3
"""
Verification Suite for PC-000757 (Revision Round 2):
Parabolic Magnetic-Bottle Escape Time (4-Term Asymptotic + 2D PDE Validation),
Exact Perpendicular Rankine-Hugoniot Termination-Shock Closure (Corrected b_g,crit
and Consistent Upstream Transverse-Field beta_TS in solve_m3z_fp),
and Coupled Three-Zone Relativistic Fokker-Planck (M3Z-FP) Calibrated Consistency Checks.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Runtime target: < 60 seconds (strictly < 90 s). Exit status 0 iff all assertions pass.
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
C_WIENER_HOPF = float(-zeta(0.5) * np.sqrt(2.0 / np.pi))  # -zeta(1/2)*sqrt(2/pi) = 1.16519432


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
    Zero-free-parameter four-term parabolic magnetic-bottle escape time:
      tau_esc = W_para(R_M) * (lam_mfp / v)
              + B_para(R_M) * (sqrt(lam_mfp * L_b) / v)
              + 2 * R_M * I_vol(R_M) * (L_b / v)
              + 3 * G_mir(R_M) * (L_b^2 / (lam_mfp * v))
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
    incompressibility: (mu/dx)*(1/b_{i+1/2} - 1/b_{i-1/2}) + (v_{j+1/2} - v_{j-1/2})/dmu = 0.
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
# 2. Zone 1 (Calibrated CS Closure) & Zone 2 (Exact RH Termination Shock)
# ==============================================================================
def solve_zone1_cs(b_g, beta_cs=0.5, nu_iso_tau_out=0.0, r_i_over_RL=2.0):
    """
    Calibrated Zone 1 (Reconnecting Current Sheet) reduced closure:
    Curvature contraction g(b_g) = (1 + 2 b_g^2)^-1 (Arnold+2021) + finite-b_g
    compressibility (1 + b_g^2)^-1 + firehose tension feedback regulated by
    anomalous pitch-angle scattering nu_iso * tau_out_1.
    Calibrated parameters: r_i/(R_m L_CS) = 2.0, break ratio rho_bp = 2.10 (Yin+2024).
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


def ts_guide_field_threshold(alpha_fh, b_rec, beta_th, beta_nt=0.0, gamma_th=5.0 / 3.0, gamma_nt=5.0 / 3.0):
    """
    Exact perpendicular fast-mode termination-shock guide-field quenching threshold
    derived from M_f = M_A^eff / sqrt(1 + (gamma/2)*beta_1) > 1 with
    M_A^eff = sqrt(alpha_fh) / sqrt(b_rec^2 + b_g^2):
      b_g,crit = sqrt(alpha_fh / (1 + (gamma/2)*beta_1) - b_rec^2).
    Returns 0.0 if shock cannot exist even at b_g = 0.
    """
    beta_1 = beta_th + beta_nt
    gamma = (gamma_th * beta_th + gamma_nt * beta_nt) / beta_1 if beta_1 > 1e-12 else gamma_th
    arg = alpha_fh / (1.0 + 0.5 * gamma * beta_1) - b_rec**2
    return float(np.sqrt(max(arg, 0.0)))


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
#    [Calibrated reduced closure with 13 universal dimensionless constants]
# ==============================================================================
UNIVERSAL_CONSTANTS = dict(
    c_CS=0.14,              # Zone 1 CS Fermi rate factor (calibrated efficiency; scaling from Arnold+2021)
    c_TS_cap=0.65,          # Zone 2 macroscopic finite-shock-transit DSA compression cap (deka-keV active)
    chi_sh_kappa=0.0020,    # Zone 2 shock-normal diffusion ratio (kappa_perp/kappa_par)*(lam_sh/lam_loop) [high-E rollover]
    ell_sh_frac=0.12,       # Zone 2 shock trapping thickness ell_sh / L_b [high-E rollover]
    c_frag=0.16,            # Zone 2 fragmented turbulent outflow compression efficiency (calibrated; Ren+2026 / Shen+2022)
    c_bet=0.14,             # Zone 3 ALT collapsing-trap betatron efficiency (calibrated; Fleishman+2022/2026)
    C_D_wave=0.025,         # Zone 3 2nd-order fast/Alfven wave stochastic diffusion (calibrated; Petrosian & Liu 2004)
    b_rec_out=0.50,         # Reconnected transverse field fraction in outflow -> M_A = 2 at b_g = 0
    E_inj_TS_keV=14.0,      # Calibrated suprathermal TS shock-crossing injection threshold (cf. 5-10 keV seeds in Kong+19/Li+25)
    u_turb_ref_frac=0.01,   # Reference turbulent energy fraction K_turb / E_B [Kontar+2017: 0.5-1%]
    eta_turb_drive=0.18,    # Poynting-to-turbulence driving efficiency (calibrated)
    chi_fb_nt=9.0,          # Nonthermal-pressure compression backreaction (calibrated to Seo+2026)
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

    v_A0 = B0 / np.sqrt(4.0 * np.pi * M_P * n_inflow)
    v_Ab_flow = B_b / np.sqrt(4.0 * np.pi * M_P * n_inflow)
    u_B0 = B0**2 / (8.0 * np.pi)
    u_Bb = B_b**2 / (8.0 * np.pi)
    u_turb_ref = C['u_turb_ref_frac'] * u_Bb
    geom = bottle_geometry_factors(R_M)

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

    N = maxwell_juttner_N(p_c, dp, T0_K, n_tot=n0)
    N_refill_shape = maxwell_juttner_N(p_c, dp, T0_K, n_tot=1.0)
    E_refill_mean = float(np.sum(E_c_erg * N_refill_shape * dp))

    u_B_free = f_B_free * max(u_B0, u_Bb) / (1.0 + b_g**2)
    u_turb = 0.5 * u_turb_ref
    u_ion_bulk = 1.5 * n0 * K_B * T0_K
    E_prec_cum = E_poynt_cum = E_refill_cum = 0.0
    E_acc = np.zeros(5)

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
        'u_nth_over_uB': [], 'beta_eff': [], 'beta_nth': [], 'beta_ts': [],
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

        # Upstream transverse magnetic pressure B_perp,1^2/(8*pi) = (b_rec^2 + b_g^2)*B0^2/(8*pi),
        # consistent with M_A_eff = sqrt(alpha_fh) / sqrt(b_rec^2 + b_g^2):
        u_B_ts = (C['b_rec_out']**2 + b_g**2) * u_B0
        beta_th_ts = (P_th + P_ion) / u_B_ts
        beta_nt_ts = P_nth / u_B_ts
        M_A_eff = np.sqrt(alpha_fh) / np.sqrt(C['b_rec_out']**2 + b_g**2)
        gamma_nt = (1.0 + P_nth / max(u_nth, 1e-30)) if u_nth > 1e-20 else 5.0 / 3.0
        if disrupt_TS or disable_TS or zero_acc:
            z2 = {'r': 1.0, 'M_f': 0.9}
        else:
            z2 = solve_zone2_rh_shock(M_A_eff, beta_th=beta_th_ts,
                                      beta_nt=beta_nt_ts, gamma_nt=gamma_nt)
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
            hist['beta_ts'].append(beta_th_ts + beta_nt_ts)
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
    print("=" * 80)
    print("PC-000757 VERIFICATION SUITE (REVISED): INDEPENDENT ANALYTICAL/PDE LAWS +")
    print("CALIBRATED THREE-ZONE FOKKER-PLANCK CONSISTENCY CHECKS")
    print("=" * 80)

    # --------------------------------------------------------------------------
    # SECTION 1: Independent 2D (s, mu) PDE Validation of 4-Term Parabolic Bottle
    #            tau_esc & Comparison vs 3-Term Ablation, MK01, and EP18
    # --------------------------------------------------------------------------
    print("\n[SECTION 1] 2nd-Order 2D (s, mu) Focused-Transport PDE vs 4-Term Parabolic Bottle tau_esc")
    print("            & Quantitative Comparison vs Malyshkin & Kulsrud (2001) and Effenberger & Petrosian (2018)")
    # 1A. Quadrature check of exact bounce integrals C(y) and T_b(y)
    for RM_chk in [1.5, 3.0, 6.0, 12.0]:
        a_chk = RM_chk - 1.0
        for y_chk in [1.0 / RM_chk + 0.2 * (1.0 - 1.0 / RM_chk), 0.5 * (1.0 + 1.0 / RM_chk)]:
            xt = np.sqrt((1.0 - y_chk) / (a_chk * y_chk))
            C_num, _ = integrate.quad(
                lambda x: 2.0 * y_chk * np.sqrt(1.0 - y_chk * (1.0 + a_chk * x**2)) / (1.0 + a_chk * x**2),
                0.0, xt
            )
            C_ana = (np.pi / np.sqrt(a_chk)) * y_chk * (1.0 - np.sqrt(y_chk))
            Tb_num, _ = integrate.quad(lambda x: 1.0 / np.sqrt(1.0 - y_chk * (1.0 + a_chk * x**2)), 0.0, xt)
            Tb_ana = np.pi / (2.0 * np.sqrt(a_chk * y_chk))
            assert abs(C_num - C_ana) / C_ana < 1e-10 and abs(Tb_num - Tb_ana) / Tb_ana < 1e-10
    print(f"  1A. Quadrature check of C(y), T_b(y) passed (<1e-10); c_WH = -zeta(1/2)*sqrt(2/pi) = {C_WIENER_HOPF:.6f}")

    # 1B. 2D PDE validation across lam/L_b in [0.05, 200] for R_M in {1.5, 3.0, 6.0, 12.0}
    lam_grid = [0.05, 0.20, 0.50, 1.00, 2.00, 5.00, 15.0, 50.0, 200.0]
    for R_M in [1.5, 3.0, 6.0, 12.0]:
        W_p, B_p, I_v, G_m = bottle_geometry_factors(R_M)
        u_star = optimize.brentq(lambda u: W_p * u**4 + 0.5 * B_p * u**3 - 3.0 * G_m, 0.05, 50.0)
        lam_star = u_star**2
        print(f"  R_M={R_M:4.1f}: W_para={W_p:.4f} (ln R_M={np.log(R_M):.4f}, ratio={np.log(R_M)/W_p:.2f}x), "
              f"B_para={B_p:.4f}, 2*R_M*I_vol={2*R_M*I_v:.4f}, 3*G_mir={3*G_m:.4f}, lam_*/L_b={lam_star:.2f}")
        rels_4, rels_3, rels_mk, rels_ep2, rels_ep1 = [], [], [], [], []
        taus_pde = []
        Ns_use = 120 if R_M <= 6.0 else 140
        for lam_h in lam_grid:
            t_pde, ferr = solve_2d_focused_transport_pde(R_M, lam_h, Ns=Ns_use, Nmu=Ns_use)
            assert ferr < 1e-10, f"2D PDE flux conservation failed: {ferr}"
            t_4 = tau_esc_bottle(1.0, 1.0, lam_h, R_M, geom=(W_p, B_p, I_v, G_m))
            t_3 = W_p * lam_h + 2.0 * R_M * I_v + 3.0 * G_m / lam_h  # 3-term parabolic (no Wiener-Hopf)
            # Malyshkin & Kulsrud (2001) Eq. (6) for full box length l_m = 2 L_b:
            t_mk = np.log(R_M) * lam_h + 4.0 * R_M + (12.0 / np.pi**2) / lam_h
            # Effenberger & Petrosian (2018, arXiv:1808.07308) Eq. (2):
            #   tau_cross = L_b / (v*sqrt(2)) (p. 4 definition) and tau_cross = L_b / v
            t_ep2 = np.log(R_M) * lam_h + np.sqrt(2.0) * R_M + 0.5 / lam_h
            t_ep1 = np.log(R_M) * lam_h + 2.0 * R_M + 1.0 / lam_h
            r4 = (t_4 - t_pde) / t_pde
            r3 = (t_3 - t_pde) / t_pde
            rmk = (t_mk - t_pde) / t_pde
            rep2 = (t_ep2 - t_pde) / t_pde
            rep1 = (t_ep1 - t_pde) / t_pde
            rels_4.append(abs(r4))
            rels_3.append(abs(r3))
            rels_mk.append(abs(rmk))
            rels_ep2.append(abs(rep2))
            rels_ep1.append(abs(rep1))
            taus_pde.append(t_pde)
            if lam_h in [0.05, 0.20, 2.00, 50.0, 200.0]:
                print(f"    lam/L_b={lam_h:6.2f} | PDE={t_pde:7.3f} | 4-term={t_4:7.3f} ({r4:+5.1%}) | "
                      f"3-term={t_3:7.3f} ({r3:+5.1%}) | MK01={t_mk:7.3f} ({rmk:+6.1%}) | EP18(s2)={t_ep2:7.3f} ({rep2:+6.1%})")
            if lam_h == 0.05:
                assert abs(r4) < 0.01, f"Strong-diffusion asymptote error > 1% for R_M={R_M}: {r4}"
            if lam_h == 50.0:
                assert abs(r4) < 0.05, f"Weak-diffusion lam=50 error > 5% for R_M={R_M}: {r4}"
            if lam_h == 200.0:
                assert abs(r4) < 0.02, f"Weak-diffusion lam=200 error > 2% for R_M={R_M}: {r4}"
        t_pde_80, _ = solve_2d_focused_transport_pde(R_M, 50.0, Ns=80, Nmu=80)
        grid_diff = abs(taus_pde[-2] - t_pde_80) / taus_pde[-2]
        assert grid_diff < 0.005, f"2D PDE grid convergence too coarse for R_M={R_M}: {grid_diff}"
        assert min(taus_pde) < taus_pde[0] and min(taus_pde) < taus_pde[-1], "Non-monotonic U-shape failed!"
        assert max(rels_4) < 0.12, f"4-term formula exceeded 12% error for R_M={R_M}: {max(rels_4)}"
        assert max(rels_4) < 0.5 * max(rels_3), "Wiener-Hopf term failed to cut max error by >2x!"
        assert max(rels_4) < 0.2 * max(rels_mk) and max(rels_4) < 0.2 * max(rels_ep2), "4-term failed to beat MK01/EP18 by >5x!"
        print(f"    -> PASS: max|err| 4-term={max(rels_4):.1%} vs 3-term(no WH)={max(rels_3):.1%} vs "
              f"MK01={max(rels_mk):.1%} vs EP18(s2)={max(rels_ep2):.1%} vs EP18(1)={max(rels_ep1):.1%}; N=80->{Ns_use} shift={100*grid_diff:.2f}%")

    # 1C. Direct asymptotic extraction of O(sqrt(lam)) Wiener-Hopf coefficient from 2D PDE
    print("  1C. Asymptotic Extraction of O(sqrt(lam/L_b)) Wiener-Hopf Coefficient B_para from 2D PDE:")
    for R_M in [1.5, 3.0, 6.0]:
        W_p, B_p, I_v, G_m = bottle_geometry_factors(R_M)
        b_effs = []
        for lam_h in [50.0, 200.0, 800.0]:
            t_pde, ferr = solve_2d_focused_transport_pde(R_M, lam_h, Ns=140, Nmu=140)
            assert ferr < 1e-10
            B_eff = (t_pde - W_p * lam_h - 2.0 * R_M * I_v - 3.0 * G_m / lam_h) / np.sqrt(lam_h)
            b_effs.append(B_eff)
        rel_800 = (b_effs[-1] - B_p) / B_p
        assert abs(rel_800) < 0.08, f"Asymptotic B_para mismatch at lam=800 for R_M={R_M}: {rel_800}"
        print(f"    R_M={R_M:.1f}: B_para={B_p:.4f} | B_eff(lam=50, 200, 800) = ({b_effs[0]:.4f}, {b_effs[1]:.4f}, {b_effs[2]:.4f}) | lam=800 ratio={b_effs[-1]/B_p:.4f}")

    # --------------------------------------------------------------------------
    # SECTION 2: Exact Zone 2 RH Shock (Corrected b_g,crit!), Relativistic Break,
    #            Calibrated Zone 1 Closure & 4D Phase Map
    # --------------------------------------------------------------------------
    print("\n[SECTION 2] Exact Zone 2 RH Shock (Corrected b_g,crit), Calibrated Zone 1 & Phase Map")
    # 2A. Direct verification of perpendicular MHD Rankine-Hugoniot conservation laws
    for M_A_chk, bth_chk, bnt_chk, gnt_chk in [
        (1.5, 0.02, 0.0, 5.0 / 3.0),
        (2.0, 0.05, 0.30, 5.0 / 3.0),
        (2.0, 0.05, 0.30, 4.0 / 3.0),
    ]:
        z2c = solve_zone2_rh_shock(M_A_chk, bth_chk, bnt_chk, 5.0 / 3.0, gnt_chk)
        r = z2c['r']; g = z2c['gamma_eff']; b1 = bth_chk + bnt_chk
        p1, Pmag1 = 0.5 * b1, 0.5
        p2 = (M_A_chk**2 + p1 + Pmag1) - (M_A_chk**2 / r + (r**2) * Pmag1)
        E1 = 0.5 * M_A_chk**2 + (g / (g - 1.0)) * p1 + 2.0 * Pmag1
        E2 = 0.5 * (M_A_chk / r)**2 + (g / (g - 1.0)) * (p2 / r) + 2.0 * r * Pmag1
        assert abs(E2 - E1) / E1 < 1e-14, f"RH energy conservation failed: {abs(E2-E1)/E1}"
    print("  2A. Direct RH mass/momentum/flux/energy conservation passed (<1e-14).")

    # 2B. Corrected exact guide-field TS quenching threshold (Reviewer Point 1)
    print("  2B. Exact Guide-Field TS Quenching Threshold: b_g,crit = sqrt(alpha_fh / (1 + gamma*beta_1/2) - b_rec^2):")
    bg_crit_nom = ts_guide_field_threshold(1.0, 0.50, 0.20, 0.0, 5.0 / 3.0, 5.0 / 3.0)
    assert abs(bg_crit_nom - np.sqrt(17.0 / 28.0)) < 1e-14
    z2_old764 = solve_zone2_rh_shock(1.0 / np.sqrt(0.50**2 + 0.764**2), 0.20, 0.0)
    z2_778 = solve_zone2_rh_shock(1.0 / np.sqrt(0.50**2 + 0.778**2), 0.20, 0.0)
    z2_below = solve_zone2_rh_shock(1.0 / np.sqrt(0.50**2 + (bg_crit_nom - 1e-4)**2), 0.20, 0.0)
    z2_at = solve_zone2_rh_shock(1.0 / np.sqrt(0.50**2 + bg_crit_nom**2), 0.20, 0.0)
    z2_above = solve_zone2_rh_shock(1.0 / np.sqrt(0.50**2 + (bg_crit_nom + 1e-4)**2), 0.20, 0.0)
    z2_800 = solve_zone2_rh_shock(1.0 / np.sqrt(0.50**2 + 0.800**2), 0.20, 0.0)
    assert z2_old764['r'] > 1.01 and z2_778['r'] > 1.001 and z2_below['r'] > 1.0
    assert abs(z2_at['M_f'] - 1.0) < 1e-12 and z2_at['r'] == 1.0 and z2_above['r'] == 1.0 and z2_800['r'] == 1.0
    print(f"    Nominal (alpha_fh=1.0, b_rec=0.50, beta_1=0.20, gamma=5/3): b_g,crit = sqrt(17/28) = {bg_crit_nom:.6f}")
    print(f"      b_g=0.764 (old erroneous value): M_f={z2_old764['M_f']:.5f}, r_TS={z2_old764['r']:.5f} (>1, NOT quenched)")
    print(f"      b_g=0.778:                       M_f={z2_778['M_f']:.5f}, r_TS={z2_778['r']:.5f} (>1, still compressive)")
    print(f"      b_g=b_g,crit - 1e-4 (0.779094):  M_f={z2_below['M_f']:.6f}, r_TS={z2_below['r']:.6f} (>1)")
    print(f"      b_g=b_g,crit        (0.779194):  M_f={z2_at['M_f']:.6f}, r_TS={z2_at['r']:.6f} (=1)")
    print(f"      b_g=b_g,crit + 1e-4 (0.779294):  M_f={z2_above['M_f']:.6f}, r_TS={z2_above['r']:.6f} (=1)")
    print(f"      b_g=0.800:                       M_f={z2_800['M_f']:.5f}, r_TS={z2_800['r']:.5f} (=1)")

    # Second general parameter point (alpha_fh < 1, finite beta_nt, relativistic gamma_nt = 4/3)
    bg_crit_gen = ts_guide_field_threshold(0.90, 0.50, 0.15, 0.10, 5.0 / 3.0, 4.0 / 3.0)
    z2g_lo = solve_zone2_rh_shock(np.sqrt(0.90) / np.sqrt(0.50**2 + (bg_crit_gen - 1e-4)**2), 0.15, 0.10, 5.0 / 3.0, 4.0 / 3.0)
    z2g_hi = solve_zone2_rh_shock(np.sqrt(0.90) / np.sqrt(0.50**2 + (bg_crit_gen + 1e-4)**2), 0.15, 0.10, 5.0 / 3.0, 4.0 / 3.0)
    assert z2g_lo['r'] > 1.0 and z2g_hi['r'] == 1.0
    print(f"    General (alpha_fh=0.90, b_rec=0.50, beta_th=0.15, beta_nt=0.10, gamma_nt=4/3): "
          f"b_g,crit = {bg_crit_gen:.6f} (r[-1e-4]={z2g_lo['r']:.6f}, r[+1e-4]={z2g_hi['r']:.6f})")

    # 2C. Chen+2015 RH jump, relativistic Jacobian break, and Seo+2026 nonthermal pressure backreaction
    print("  2C. Exact RH Shock Applications (Chen+2015 Jump, Relativistic Jacobian Break, Seo+2026 Backreaction):")
    z2_c15 = solve_zone2_rh_shock(1.5, 0.02, 0.0)
    assert abs(z2_c15['r'] - 1.606247) < 1e-5
    print(f"    Chen+2015 (M_A=1.5, beta=0.02): M_f={z2_c15['M_f']:.2f}, r_TS={z2_c15['r']:.3f} (obs ~1.7), q={z2_c15['q_DSA']:.2f}")
    q_chk = z2_c15['q_DSA']
    d_vals = []
    for Ek in [30.0, 200.0, 500.0, 1500.0]:
        eps = 1e-4 * Ek
        def _F(e):
            p = p_from_E_keV(e)
            return (p**(2.0 - q_chk)) / v_from_p(p)
        s_num = -(np.log(_F(Ek + eps)) - np.log(_F(Ek - eps))) / (np.log(Ek + eps) - np.log(Ek - eps))
        s_ana = float(rel_energy_slope_from_q(Ek, q_chk))
        assert abs(s_num - s_ana) < 1e-8
        d_vals.append(s_ana)
    print(f"    Relativistic Jacobian slope delta'_eff(E) for q={q_chk:.2f} (verified <1e-8 vs FD): "
          f"30keV={d_vals[0]:.2f}, 200keV={d_vals[1]:.2f}, 500keV={d_vals[2]:.2f}, 1500keV={d_vals[3]:.2f}, UR={z2_c15['delta_UR']:.2f}")
    assert d_vals[3] - d_vals[0] > 1.2

    r_prev = 10.0
    for bnt in [0.0, 0.15, 0.30, 0.60, 1.00]:
        z2 = solve_zone2_rh_shock(2.0, 0.05, beta_nt=bnt)
        assert z2['r'] < r_prev
        r_prev = z2['r']
        print(f"    Seo+2026 RH sweep (M_A=2.0, beta_nt={bnt:.2f}): M_f={z2['M_f']:.2f}, r_TS={z2['r']:.3f}, delta_NR={z2['delta_NR']:.2f}, delta_UR={z2['delta_UR']:.2f}")

    # 2D. Calibrated Zone 1 (CS) reduced closure vs Yin+2024 Tables 2-3 & Ma+2023 firehose relaxation
    print("  2D. Calibrated Zone 1 (CS) Reduced Closure vs Yin+2024 Tables 2-3 (r_i/(R_m L_CS)=2.0, rho_bp=2.10):")
    for bg, fn_obs, un_obs, de_obs, dp_obs in [
        (0.25, 16.7, 47.0, 3.3, 3.4),
        (0.50, 5.2, 15.2, 5.4, 4.9),
        (0.75, 1.3, 4.4, 8.8, 7.7),
    ]:
        z1 = solve_zone1_cs(bg, beta_cs=0.5, nu_iso_tau_out=0.0)
        print(f"    b_g={bg:.2f} | delta_comp={z1['delta_comp']:.2f} (sim e:{de_obs:.1f}, p:{dp_obs:.1f}) | "
              f"f_nth={100*z1['f_nth_CS']:4.1f}% (sim {fn_obs:4.1f}%) | u_nth/u_e={100*z1['u_nth_frac_CS']:4.1f}% (sim {un_obs:4.1f}%)")
    z1_no_scat = solve_zone1_cs(0.20, beta_cs=1.5, nu_iso_tau_out=0.0)
    z1_whistler = solve_zone1_cs(0.20, beta_cs=1.5, nu_iso_tau_out=10.0)
    assert z1_whistler['alpha_fh'] > z1_no_scat['alpha_fh'] and z1_whistler['delta_comp'] < z1_no_scat['delta_comp']
    print(f"    Ma+2023 scattering relaxation (b_g=0.20, beta_cs=1.5): nu_iso*tau=0->10 raises "
          f"alpha_fh={z1_no_scat['alpha_fh']:.3f}->{z1_whistler['alpha_fh']:.3f}, aniso={z1_no_scat['aniso']:.3f}->{z1_whistler['aniso']:.3f}, "
          f"delta={z1_no_scat['delta_comp']:.2f}->{z1_whistler['delta_comp']:.2f}")

    # 2E. 4D Geometry Phase Diagram (Reduced M3Z-FP Closure Behavior)
    print("  2E. Reduced M3Z-FP 4D Geometry Phase Diagram (Zone Energy-Share Partitioning):")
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
        sh = pr['shares']; h = pr['hist']
        ip = int(np.argmax(h['n_nth_frac']))
        z2_tot = sh['TS'] + sh['frag']
        z3_tot = sh['ALT_bet'] + sh['ALT_turb']
        print(f"    {pname}")
        print(f"      CS={100*sh['CS']:4.1f}% | Zone2(TS={100*sh['TS']:4.1f}%, Frag={100*sh['frag']:4.1f}%)={100*z2_tot:4.1f}% | "
              f"Zone3(Bet={100*sh['ALT_bet']:4.1f}%, Turb={100*sh['ALT_turb']:4.1f}%)={100*z3_tot:4.1f}% | peak n_nth={100*h['n_nth_frac'][ip]:5.2f}%, d1={h['delta_1'][ip]:.2f}")
    assert phase_res[phase_points[0][0]]['shares']['TS'] > 0.20
    alt_sh = phase_res[phase_points[2][0]]['shares']
    assert (alt_sh['ALT_bet'] + alt_sh['ALT_turb']) > (alt_sh['TS'] + alt_sh['frag']) and (alt_sh['ALT_bet'] + alt_sh['ALT_turb']) > alt_sh['CS']

    # --------------------------------------------------------------------------
    # SECTION 3: Calibrated Consistency Checks Across 8 Published Benchmarks
    # --------------------------------------------------------------------------
    print("\n[SECTION 3] Calibrated M3Z-FP Consistency Checks Across 8 Flare/Simulation Benchmarks (Fixed 13-Constant Set)")
    benchmarks = {
        'B1_SOL2017_Early (Chen+2021)': dict(
            B0=450.0, B_b=800.0, b_g=0.30, R_M=2.5, L_b=1.0e9, n0=2.4e10, T0_K=25e6,
            lam0=2.2e8, alpha_lam=1.0 / 3.0, f_turb_out=0.35, M_rec=0.012, t_end=22.0
        ),
        'B2a_SOL2017_Main_DenseEnv (Kontar+23)': dict(
            B0=300.0, B_b=250.0, b_g=0.30, R_M=3.0, L_b=1.2e9, n0=1.2e10, T0_K=25e6,
            lam0=2.5e8, alpha_lam=1.0 / 3.0, f_turb_out=0.45, M_rec=0.015, t_end=35.0
        ),
        'B2b_SOL2017_Main_UnderdenseCav (Fl+22/K+23)': dict(
            B0=300.0, B_b=250.0, b_g=0.30, R_M=3.0, L_b=1.2e9, n0=1.5e9, n_inflow=1.2e10, T0_K=25e6,
            lam0=2.5e8, alpha_lam=1.0 / 3.0, f_turb_out=0.45, M_rec=0.015, t_end=35.0
        ),
        'B3_SOL2012-07-19_ALT (Krucker+Battaglia14)': dict(
            B0=160.0, B_b=120.0, b_g=0.20, R_M=4.0, L_b=0.55e9, n0=3.0e9, n_inflow=1.0e10, T0_K=22e6,
            lam0=1.2e8, alpha_lam=1.0 / 3.0, f_turb_out=0.45, M_rec=0.030, t_end=35.0, E_nth_def=15.0
        ),
        'B4_2007-12-31_ALT (Krucker+10/Oka+13)': dict(
            B0=110.0, B_b=60.0, b_g=0.18, R_M=4.0, L_b=0.5e9, n0=3.0e9, n_inflow=5.0e9, T0_K=25e6,
            lam0=0.8e8, alpha_lam=1.0 / 3.0, f_turb_out=0.45, M_rec=0.035, t_end=40.0, E_nth_def=16.0
        ),
        'B5_SOL2022-10-02_X1 (Fleishman+2026)': dict(
            B0=450.0, B_b=300.0, b_g=0.22, R_M=3.0, L_b=0.8e9, n0=1.5e10, T0_K=20e6,
            lam0=1.8e8, alpha_lam=1.0 / 3.0, f_turb_out=0.45, M_rec=0.030, t_end=35.0, E_nth_def=15.0
        ),
        'B6_High_Guide_Field (b_g=0.75)': dict(
            B0=300.0, B_b=250.0, b_g=0.75, R_M=3.0, L_b=1.2e9, n0=1.2e10, T0_K=25e6,
            lam0=2.5e8, alpha_lam=1.0 / 3.0, f_turb_out=0.45, M_rec=0.015, t_end=35.0
        ),
        'B7a_Chen2015_TS_Active': dict(
            B0=220.0, B_b=180.0, b_g=0.25, R_M=3.0, L_b=0.8e9, n0=1.5e10, T0_K=15e6,
            lam0=1.5e8, alpha_lam=1.0 / 3.0, f_turb_out=0.10, M_rec=0.025, t_end=30.0, E_nth_def=18.0, disrupt_TS=False
        ),
        'B7b_Chen2015_TS_Disrupted': dict(
            B0=220.0, B_b=180.0, b_g=0.25, R_M=3.0, L_b=0.8e9, n0=1.5e10, T0_K=15e6,
            lam0=1.5e8, alpha_lam=1.0 / 3.0, f_turb_out=0.10, M_rec=0.025, t_end=30.0, E_nth_def=18.0, disrupt_TS=True
        ),
        'B8_Ren2026_Turbulent': dict(
            B0=250.0, B_b=200.0, b_g=0.30, R_M=2.5, L_b=1.0e9, n0=1.2e10, T0_K=20e6,
            lam0=2.0e8, alpha_lam=1.0 / 3.0, f_turb_out=0.95, M_rec=0.020, t_end=30.0, E_nth_def=20.0
        ),
    }

    b_res = {}
    for bname, bkw in benchmarks.items():
        r = solve_m3z_fp(bkw)
        b_res[bname] = r
        h = r['hist']; b = r['budget']
        assert b['max_energy_err'] < 1e-12, f"{bname} energy conservation violated: {b['max_energy_err']}"
        assert b['max_n_err'] < 1e-11, f"{bname} particle conservation violated: {b['max_n_err']}"
        assert b['min_N'] >= -1e-30, f"{bname} positivity violated: {b['min_N']}"
        ip = int(np.argmax(h['n_nth_frac']))
        print(f"  {bname}")
        print(f"    peak n_nth={100*h['n_nth_frac'][ip]:5.2f}% (t={h['t'][ip]:2.0f}s) | u_nth/u_e={100*h['u_nth_frac'][ip]:4.1f}% | "
              f"E_nt/E_B={100*h['u_nth_over_uB'][ip]:4.1f}% | beta={h['beta_eff'][ip]:.2f} | F_comp={h['F_comp'][ip]:.2f}")
        print(f"    d1(25-100)={h['delta_1'][ip]:5.2f}, d2(200-600)={h['delta_2'][ip]:5.2f} | r_TS={h['r_TS'][ip]:.2f} | "
              f"tau_casc={h['tau_casc'][ip]:4.1f}s | |dU/U|={b['max_energy_err']:.1e}")

    # Verify consistent upstream transverse-field beta_TS = P / [(b_rec^2 + b_g^2) * B0^2 / (8 pi)]
    b1_cfg = benchmarks['B1_SOL2017_Early (Chen+2021)']
    r_b1_step0 = solve_m3z_fp(dict(b1_cfg, t_end=0.1, dt=0.1))
    u_B_ts_b1 = (UNIVERSAL_CONSTANTS['b_rec_out']**2 + b1_cfg['b_g']**2) * (b1_cfg['B0']**2 / (8.0 * np.pi))
    z1_b1_0 = solve_zone1_cs(b1_cfg['b_g'], beta_cs=min((2.0 * b1_cfg['n0'] * K_B * b1_cfg['T0_K']) / (b1_cfg['B_b']**2 / (8.0 * np.pi)), 1.5),
                             nu_iso_tau_out=b1_cfg['L_b'] / max(b1_cfg['lam0'] / 0.5, 1e6))
    M_A_b1_0 = np.sqrt(z1_b1_0['alpha_fh']) / np.sqrt(UNIVERSAL_CONSTANTS['b_rec_out']**2 + b1_cfg['b_g']**2)
    z2_b1_direct = solve_zone2_rh_shock(M_A_b1_0, beta_th=(2.0 * b1_cfg['n0'] * K_B * b1_cfg['T0_K']) / u_B_ts_b1, beta_nt=0.0)
    assert abs(r_b1_step0['hist']['r_TS'][0] - z2_b1_direct['r']) < 1e-3, (
        f"Upstream transverse-field beta_TS consistency check failed: {r_b1_step0['hist']['r_TS'][0]} vs {z2_b1_direct['r']}"
    )
    h_b1 = b_res['B1_SOL2017_Early (Chen+2021)']['hist']
    ip_b1 = int(np.argmax(h_b1['n_nth_frac']))
    assert 1.60 < h_b1['r_TS'][ip_b1] < 1.64, f"Unexpected B1 peak r_TS: {h_b1['r_TS'][ip_b1]}"

    h_lowbg = b_res['B2a_SOL2017_Main_DenseEnv (Kontar+23)']['hist']
    h_hibg = b_res['B6_High_Guide_Field (b_g=0.75)']['hist']
    quench_ratio = np.max(h_lowbg['n_nth_frac']) / np.max(h_hibg['n_nth_frac'])
    assert quench_ratio > 8.0
    print(f"  -> Upstream TS field-consistency check passed (B1 beta_TS/beta_b = {(b1_cfg['B_b']**2)/((UNIVERSAL_CONSTANTS['b_rec_out']**2 + b1_cfg['b_g']**2)*b1_cfg['B0']**2):.2f}x, B1 peak r_TS = {h_b1['r_TS'][ip_b1]:.2f})")
    print(f"  -> Guide-field quenching (b_g: 0.30 -> 0.75): {quench_ratio:.1f}x reduction (Yin+2024: 12.8x over 0.25->0.75)")

    h_c15_on = b_res['B7a_Chen2015_TS_Active']['hist']
    h_c15_off = b_res['B7b_Chen2015_TS_Disrupted']['hist']
    ip_on, ip_off = int(np.argmax(h_c15_on['n_nth_frac'])), int(np.argmax(h_c15_off['n_nth_frac']))
    ts_drop_pct = 100.0 * (1.0 - h_c15_off['n_nth_frac'][ip_off] / h_c15_on['n_nth_frac'][ip_on])
    assert 1.41 < h_c15_on['r_TS'][ip_on] < 1.45, f"Unexpected B7a peak r_TS: {h_c15_on['r_TS'][ip_on]}"
    assert ts_drop_pct > 30.0 and h_c15_off['delta_1'][ip_off] > h_c15_on['delta_1'][ip_on] + 1.5
    print(f"  -> Chen+2015 TS disruption: >18keV drops {ts_drop_pct:.1f}% (obs 62%), d1: {h_c15_on['delta_1'][ip_on]:.2f} -> {h_c15_off['delta_1'][ip_off]:.2f} "
          f"(d_flux={h_c15_on['delta_1'][ip_on]-0.5:.2f}->{h_c15_off['delta_1'][ip_off]-0.5:.2f}, obs d_thin=5.1->6.7 / d'=5.6->7.2)")

    # Controlled Ablation A: Li+2025 CS+TS Synergy
    synergy_base = dict(
        B0=280.0, B_b=200.0, b_g=0.20, R_M=3.0, L_b=0.9e9, n0=1.2e10, T0_K=16e6,
        lam0=1.8e8, alpha_lam=1.0 / 3.0, f_turb_out=0.05, M_rec=0.025, t_end=25.0,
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
    print(f"  -> Li+2025 CS+TS Synergy (>50 keV fraction, T0=16 MK): TS-only={f50_ts:.2e}, CS-only={f50_cs:.2e}, CS+TS={f50_both:.2e} (boost={synergy_boost:.1f}x)")

    sh_ren = b_res['B8_Ren2026_Turbulent']['shares']
    cs_to_lt_ren = sh_ren['CS'] / max(1.0 - sh_ren['CS'], 1e-30)
    print(f"  -> Ren+2026 Turbulent Energy Partition: CS={100*sh_ren['CS']:.1f}%, Frag={100*sh_ren['frag']:.1f}%, ALT={100*(sh_ren['ALT_bet']+sh_ren['ALT_turb']):.1f}%, CS/(Frag+ALT)={100*cs_to_lt_ren:.1f}% (sim ~21%)")

    # Controlled Ablation B: Seo+2026 Nonthermal Pressure Feedback
    r_b5_nofb = solve_m3z_fp(dict(benchmarks['B5_SOL2022-10-02_X1 (Fleishman+2026)'], enable_nt_feedback=False))
    h_b5_fb = b_res['B5_SOL2022-10-02_X1 (Fleishman+2026)']['hist']
    h_b5_nf = r_b5_nofb['hist']
    i_fb, i_nf = int(np.argmax(h_b5_fb['n_nth_frac'])), int(np.argmax(h_b5_nf['n_nth_frac']))
    assert h_b5_fb['delta_1'][i_fb] > h_b5_nf['delta_1'][i_nf] and h_b5_fb['F_comp'][i_fb] < 0.65
    print(f"  -> Seo+2026 NT-Pressure Feedback (B5): F_comp=1.00 -> {h_b5_fb['F_comp'][i_fb]:.2f} (-{100*(1-h_b5_fb['F_comp'][i_fb]):.0f}%), "
          f"E_nt/E_B={100*h_b5_nf['u_nth_over_uB'][i_nf]:.1f}% -> {100*h_b5_fb['u_nth_over_uB'][i_fb]:.1f}%, d1={h_b5_nf['delta_1'][i_nf]:.2f} -> {h_b5_fb['delta_1'][i_fb]:.2f}")

    # Controlled Ablation C: Triple-Coincidence Bulk-Energization Transition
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
    assert fracs_mod[-1] > 4.0 * fracs_mod[0]
    assert fracs_strong[-1] > 0.45 and fracs_strong[-1] > 2.0 * fracs_mod[-1]

    # 3B. Coupling-Constant Sensitivity Audit (+/- 30% OAT)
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
            assert q_r > 8.0 and tsd > 20.0 and syn > 100.0 and fbu > 45.0
            vals_lh.append((fn2, d1_2, q_r, tsd, syn, fbu))
        lo, hi = vals_lh
        print(f"    {key:14s} | {lo[0]:4.1f}..{hi[0]:4.1f}%  | {lo[1]:4.2f}..{hi[1]:4.2f} | "
              f"{lo[2]:4.1f}..{hi[2]:4.1f}x | {lo[3]:4.1f}..{hi[3]:4.1f}%  | "
              f"{lo[4]:5.0f}..{hi[4]:6.0f}x | {lo[5]:4.1f}..{hi[5]:4.1f}%")
    s3_kw = dict(B0=300.0, B_b=250.0, b_g=0.25, R_M=3.5, L_b=1.0e9, n0=8.0e9, T0_K=25e6,
                 lam0=2.5e8, alpha_lam=2.0, f_turb_out=0.45, M_rec=0.020, t_end=30.0)
    r_chi_lo = solve_m3z_fp(s3_kw, consts={'chi_sh_kappa': 0.7 * UNIVERSAL_CONSTANTS['chi_sh_kappa']})
    r_chi_hi = solve_m3z_fp(s3_kw, consts={'chi_sh_kappa': 1.3 * UNIVERSAL_CONSTANTS['chi_sh_kappa']})
    i_clo = int(np.argmax(r_chi_lo['hist']['n_nth_frac']))
    i_chi = int(np.argmax(r_chi_hi['hist']['n_nth_frac']))
    d2_clo, d2_chi = r_chi_lo['hist']['delta_2'][i_clo], r_chi_hi['hist']['delta_2'][i_chi]
    assert d2_chi > d2_clo + 1.0
    print(f"    High-E rollover check (S3, alpha=2): chi_sh_kappa +/-30% shifts d2(200-600 keV) = {d2_clo:.2f}..{d2_chi:.2f} (d1={r_chi_lo['hist']['delta_1'][i_clo]:.2f})")

    # --------------------------------------------------------------------------
    # SECTION 4: SOL2017-09-10 Algebraic Reconciliation Bounds (Fl+22 vs K+23)
    # --------------------------------------------------------------------------
    print("\n[SECTION 4] SOL2017-09-10 Algebraic Reconciliation Bounds (Fleishman+2022 vs Kontar+2023)")
    E0_ref = 20.0
    d1_hxr = 3.42  # Kontar+2023 delta_flux = 2.92 -> delta' = 3.42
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
    # SECTION 5: Honest Spatial-Localization Diagnostics (Reviewer Point 2) &
    #            4-Model Scattering-Law Inversion (S0..S3)
    # --------------------------------------------------------------------------
    print("\n[SECTION 5] Revised Spatial-Localization Bounds (No Caps / No Hidden Factors / Self-Consistent tau_esc)")
    print("            & 4-Model Scattering-Law Inversion (S0..S3)")

    # 5A-1. Chen+2020 (>300 keV Y-to-X localization): pure transport ratio only; 1868x/99.95% WITHDRAWN
    E_300 = 300.0; p_300 = p_from_E_keV(E_300); v_300 = v_from_p(p_300)
    tau_X_300 = 2.0 * 5.0e8 / v_300  # 0.0430 s anti-mirror crossing across 5 Mm X-point
    tau_b_300_ref = tau_esc_bottle(1.0e9, v_300, 1.5e8, 3.5)
    ratio_Y_X_ref = tau_b_300_ref / tau_X_300
    frac_b_ref = ratio_Y_X_ref / (1.0 + ratio_Y_X_ref)
    lam_300_b2a = 2.5e8 * (p_300 / p_from_E_keV(30.0))**(1.0 / 3.0)
    tau_b_300_b2a = tau_esc_bottle(1.2e9, v_300, lam_300_b2a, 3.0)
    ratio_Y_X_b2a = tau_b_300_b2a / tau_X_300
    frac_b_b2a = ratio_Y_X_b2a / (1.0 + ratio_Y_X_b2a)
    # Document why 0D full/CS-only >300 keV ratio is ill-conditioned (near-zero CS-only tail)
    r_b2a = b_res['B2a_SOL2017_Main_DenseEnv (Kontar+23)']
    r_b2a_cs_only = solve_m3z_fp(dict(benchmarks['B2a_SOL2017_Main_DenseEnv (Kontar+23)'],
                                      disable_TS=True, disable_ALT_local=True))
    idx_300 = r_b2a['E_keV'] >= 300.0
    n300_full = float(np.sum(r_b2a['N_peak'][idx_300] * r_b2a['dp'][idx_300]))
    n300_cs = float(np.sum(r_b2a_cs_only['N_peak'][idx_300] * r_b2a_cs_only['dp'][idx_300]))
    assert 18.0 < ratio_Y_X_ref < 19.5 and n300_cs / benchmarks['B2a_SOL2017_Main_DenseEnv (Kontar+23)']['n0'] < 1e-18
    print("  5A-1. Chen+2020 (>300 keV Y-to-X localization; prior capped 1868x / 99.95% WITHDRAWN):")
    print(f"    Pure transport (L_b=10 Mm, lam=1.5e8, R_M=3.5): tau_X={tau_X_300:.4f}s, tau_bottle={tau_b_300_ref:.3f}s -> "
          f"{ratio_Y_X_ref:.1f}x ({100*frac_b_ref:.1f}% in bottle; obs >100x / >99%)")
    print(f"    Pure transport (B2a params: L_b=12 Mm, lam_300={lam_300_b2a:.2e}, R_M=3.0): tau_bottle={tau_b_300_b2a:.3f}s -> "
          f"{ratio_Y_X_b2a:.1f}x ({100*frac_b_b2a:.1f}% in bottle)")
    print(f"    0D PDE ablation audit: n(>300keV) full={n300_full:.2e} cm^-3 vs CS-only={n300_cs:.2e} cm^-3 (frac={n300_cs/1.2e10:.2e}; ill-conditioned denominator)")

    # 5A-2. Chen+2024 (50 keV upward SEP escape): exact 1D advection-diffusion branching ratio; 0.44% WITHDRAWN
    L_b_c24 = 1.0e9; L_cs_c24 = 3.0e9; R_M_c24 = 3.0; v_down_c24 = 1.5e8
    v_50 = v_from_p(p_from_E_keV(50.0))
    _, _, I_vol_c24, _ = bottle_geometry_factors(R_M_c24)

    def f_esc_up_exact(lam_cm, f_open=1.0):
        D_par = v_50 * lam_cm / 3.0
        Pe = v_down_c24 * L_cs_c24 / D_par
        tau_down = tau_esc_bottle(L_b_c24, v_50, lam_cm, R_M_c24)
        tau_up_unit = (2.0 * L_b_c24 * I_vol_c24 * L_cs_c24 / D_par) * np.expm1(Pe) / Pe
        return f_open * tau_down / (f_open * tau_down + tau_up_unit), Pe, tau_down, tau_up_unit

    # Verify exact 1D advection-diffusion flux formula against finite-difference BVP solution of -D n'' - v n' = 0
    lam_chk = 1.5e8
    D_chk = v_50 * lam_chk / 3.0
    Pe_chk = v_down_c24 * L_cs_c24 / D_chk
    Nz = 400
    dz = L_cs_c24 / Nz
    # 2nd-order FD for D n'' + v n' = 0 on interior nodes i=1..Nz-1, n_0=1, n_Nz=0
    main_d = np.full(Nz - 1, -2.0 * D_chk / dz**2)
    upper_d = np.full(Nz - 2, D_chk / dz**2 + v_down_c24 / (2.0 * dz))
    lower_d = np.full(Nz - 2, D_chk / dz**2 - v_down_c24 / (2.0 * dz))
    rhs_bvp = np.zeros(Nz - 1)
    rhs_bvp[0] = -(D_chk / dz**2 - v_down_c24 / (2.0 * dz)) * 1.0
    n_int = linalg.solve_banded((1, 1), np.vstack([np.append(0.0, upper_d), main_d, np.append(lower_d, 0.0)]), rhs_bvp)
    n_prof = np.concatenate([[1.0], n_int, [0.0]])
    J_fd = -D_chk * (n_prof[-1] - n_prof[-2]) / dz - v_down_c24 * 0.5 * (n_prof[-1] + n_prof[-2])
    J_ana = (D_chk / L_cs_c24) * Pe_chk / np.expm1(Pe_chk)
    assert abs(J_fd - J_ana) / J_ana < 1e-4, f"1D advection-diffusion BVP mismatch: {abs(J_fd-J_ana)/J_ana}"

    f_150_1, pe_150, td_150, tu_150 = f_esc_up_exact(1.5e8, f_open=1.0)
    f_060_1, pe_060, _, _ = f_esc_up_exact(6.0e7, f_open=1.0)
    f_250_1, pe_250, _, _ = f_esc_up_exact(2.5e8, f_open=1.0)
    # Solve for required unmodeled f_open (at lam=1.5e8) and required lam (at f_open=1) to hit 0.1%-1%
    fopen_lo = (0.001 / (1.0 - 0.001)) * (tu_150 / td_150)
    fopen_hi = (0.010 / (1.0 - 0.010)) * (tu_150 / td_150)
    lam_1pct = optimize.brentq(lambda x: f_esc_up_exact(x, 1.0)[0] - 0.01, 5e6, 2e8)
    assert abs(f_150_1 - 0.1250) < 0.002 and abs(pe_150 - 0.727) < 0.01
    print("  5A-2. Chen+2024 (50 keV upward SEP escape; prior unstated f_open=0.10 -> 0.44% WITHDRAWN):")
    print(f"    Exact 1D advection-diffusion BVP verified (<1e-4): at lam=1.5e8 (Pe={pe_150:.2f}), tau_down={td_150:.2f}s, tau_up(f_open=1)={tu_150:.2f}s")
    print(f"    With f_open=1 (no unmodeled open-flux reduction): f_esc_up = {100*f_060_1:.2f}% (lam=6e7, Pe={pe_060:.2f}), "
          f"{100*f_150_1:.2f}% (lam=1.5e8, Pe={pe_150:.2f}), {100*f_250_1:.2f}% (lam=2.5e8, Pe={pe_250:.2f})")
    print(f"    Reaching obs 0.1-1% requires EITHER external f_open = {fopen_lo:.4f}-{fopen_hi:.4f} (at lam=1.5e8) "
          f"OR lam_mfp <= {lam_1pct:.2e} cm (at f_open=1)")

    # 5A-3. Fleishman+2026 (100 keV bottle/leg contrast & escape time): use OWN tau_esc_bottle honestly!
    R_M_f26 = 700.0 / 250.0  # 2.8
    L_b_f26 = 0.8e9
    p_100 = p_from_E_keV(100.0); v_100 = v_from_p(p_100)
    print(f"  5A-3. Fleishman+2026 (100 keV, R_M={R_M_f26:.1f}, L_b=8 Mm; prior hardcoded 30-100s / 220-734x WITHDRAWN):")
    for lam_f in [6.0e7, 1.8e8, 2.5e8]:
        tau_f = tau_esc_bottle(L_b_f26, v_100, lam_f, R_M_f26)
        c_kin = (v_100 * tau_f) / (R_M_f26 * L_b_f26)
        assert 0.45 < tau_f < 1.50
        print(f"    Own tau_esc at lam={lam_f:.1e} cm: tau_esc={tau_f:.3f} s -> kinematic contrast = {c_kin:4.1f}x (vs obs ~10^3x & 15-30s delays)")
    # Invert own 4-term formula for tau_esc = 15 s and 30 s (observed diffusive delays in Fleishman+2026)
    lam_coul_100 = (p_100**2 * v_100**2) / (4.0 * K_COUL_ERG * 1.5e10)  # e-p + e-e isotropic deflection mfp
    tau_coul_100 = tau_esc_bottle(L_b_f26, v_100, lam_coul_100, R_M_f26)
    lam_s15 = optimize.brentq(lambda x: tau_esc_bottle(L_b_f26, v_100, x, R_M_f26) - 15.0, 1e4, 1e8)
    lam_s30 = optimize.brentq(lambda x: tau_esc_bottle(L_b_f26, v_100, x, R_M_f26) - 30.0, 1e4, 1e8)
    lam_w15 = optimize.brentq(lambda x: tau_esc_bottle(L_b_f26, v_100, x, R_M_f26) - 15.0, 1e9, 1e15)
    lam_w30 = optimize.brentq(lambda x: tau_esc_bottle(L_b_f26, v_100, x, R_M_f26) - 30.0, 1e9, 1e15)
    c_15 = (v_100 * 15.0) / (R_M_f26 * L_b_f26)
    c_30 = (v_100 * 30.0) / (R_M_f26 * L_b_f26)
    assert lam_coul_100 < lam_w15 and tau_coul_100 < 10.0
    print(f"    Model inversion for obs 15-30s delays (kinematic contrast {c_15:.0f}-{c_30:.0f}x):")
    print(f"      Strong-diff branch: lam_mfp = {lam_s30:.2e} - {lam_s15:.2e} cm (23-47 km, 38-77x shorter than B5 lam0=1.8e8)")
    print(f"      Weak-diff branch:   lam_mfp = {lam_w15:.2e} - {lam_w30:.2e} cm -> RULED OUT by Coulomb ceiling "
          f"lam_Coul(100 keV, n=1.5e10) = {lam_coul_100:.2e} cm (tau_esc <= {tau_coul_100:.2f} s)")

    # 5B. Exact Flux-Index Shift & Trapping Ratio Across S0..S3 (Kontar+2014 vs Mondal+2024)
    print("  5B. Trapping Ratio R_trap(E) = v*tau_esc/(2 L_b) & Flux Index Shift (delta_LT^flux - delta_FP^flux):")
    E_diag = np.array([20.0, 25.0, 45.0, 100.0, 300.0])
    p_diag = p_from_E_keV(E_diag)
    v_diag = v_from_p(p_diag)
    p_30 = p_from_E_keV(30.0)
    scat_models = [("S0 Constant (a=0)", 0.0), ("S1 Kolmogorov (a=1/3)", 1.0 / 3.0),
                   ("S2 Bohm (a=1)", 1.0), ("S3 Steep/Whistler (a=2)", 2.0)]
    for reg_label, lam0_v, RM_v in [
        ("Strong-Diff (Kontar+2014 regime: lam0=2e8 cm, R_M=3.0)", 2.0e8, 3.0),
        ("Weak-Diff Mirror (Mondal+2024 parametric inversion: lam0=4.0e10 cm, R_M=4.5)", 4.0e10, 4.5),
    ]:
        print(f"    [{reg_label}]")
        geom_v = bottle_geometry_factors(RM_v)
        for s_lbl, alpha in scat_models:
            lam_E = lam0_v * (p_diag / p_30)**alpha
            tau_E = tau_esc_bottle(1.0e9, v_diag, lam_E, RM_v, geom=geom_v)
            R_tr = tau_E * v_diag / (2.0 * 1.0e9)
            d_flux_shift = -np.log(R_tr[3] / R_tr[1]) / np.log(E_diag[3] / E_diag[1])
            print(f"      {s_lbl:24s} | R_trap(25,45,100,300)=({R_tr[1]:5.1f},{R_tr[2]:5.1f},{R_tr[3]:6.1f},{R_tr[4]:7.1f}) | d_LT^flux - d_FP^flux = {d_flux_shift:+.2f}")
            if "Mondal" in reg_label and alpha == 2.0:
                assert 15.0 < R_tr[1] < 25.0 and 30.0 < R_tr[3] < 65.0 and d_flux_shift < -0.80

    # 5C. Full Coupled M3Z-FP Sensitivity Across All 4 Scattering Models + Bethe-Heitler HXR Ratio
    print("  5C. Coupled M3Z-FP Sensitivity Across Scattering Models S0..S3 (Bethe-Heitler HXR Ratio):")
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
        assert 2.0 <= enh30 <= 25.0
        print(f"    {s_lbl:24s} | peak n_nth={100*hs['n_nth_frac'][ip]:5.1f}% | d1={hs['delta_1'][ip]:4.2f}, d2={hs['delta_2'][ip]:5.2f} | "
              f"R_HXR(30keV)={R_hxr[1]:.3f} ({enh30:.1f}x free) | |dU/U|={rs['budget']['max_energy_err']:.1e}")

    # --------------------------------------------------------------------------
    # SECTION 6: Numerical Audits (Maxwell-Juttner Equilibrium & Convergence)
    # --------------------------------------------------------------------------
    print("\n[SECTION 6] Numerical Verification Audits")
    eq_flare = dict(sens_base, zero_acc=True, t_end=10.0, dt=0.1, Np=180)
    r_eq = solve_m3z_fp(eq_flare)
    N_exact = maxwell_juttner_N(r_eq['p'], r_eq['dp'], eq_flare['T0_K'], n_tot=eq_flare['n0'])
    l1_eq_err = float(np.sum(np.abs(r_eq['N_final'] - N_exact) * r_eq['dp']) / eq_flare['n0'])
    assert l1_eq_err < 1e-3 and r_eq['budget']['max_energy_err'] < 1e-13
    print(f"  6A. Relativistic Maxwell-Juttner Equilibrium Audit (10s pure Coulomb): L1 rel err = {l1_eq_err:.2e}, |dU/U| = {r_eq['budget']['max_energy_err']:.2e}")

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
    print("\n" + "=" * 80)
    print(f"ALL VERIFICATION ASSERTIONS PASSED IN {elapsed:.2f} SECONDS.")
    print("=" * 80)


if __name__ == '__main__':
    main()
