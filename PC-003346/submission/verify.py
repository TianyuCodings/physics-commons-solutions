#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-3346 (PC-003346):
Electrical conductivity, broadband optical transmission (300-2000 nm),
epsilon-near-zero (ENZ) carrier-density bounds, photocharging screening,
and fluctuational-electrodynamic electric-field noise bounds for ITO shields
over surface-electrode ion-trap optical apertures.

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external files).
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import spsolve
from scipy.special import k0 as bessel_k0, k1 as bessel_k1, jn_zeros, jv

# ============================================================================
# Physical constants (CODATA 2018 / SI defined constants)
# ============================================================================
E_CHARGE = 1.602176634e-19      # C
EPS0 = 8.8541878128e-12         # F / m
MU0 = 4.0 * np.pi * 1e-7        # H / m
C_LIGHT = 2.99792458e8          # m / s
HBAR = 1.054571817e-34          # J s
KB = 1.380649e-23               # J / K
M_E = 9.1093837015e-31          # kg
AMU = 1.66053906660e-27         # kg
HC_EV_NM = 1239.8419843320026   # eV nm
J01 = float(jn_zeros(0, 1)[0])  # 2.4048255576957729

# Ion species data: atomic mass (u) and principal control/readout wavelengths (nm)
SPECIES = {
    "Yb171": {"mass": 170.9363, "lams": [370.0, 435.0, 935.0]},
    "Ca40":  {"mass": 39.9626,  "lams": [397.0, 729.0, 866.0]},
    "Sr88":  {"mass": 87.9056,  "lams": [422.0, 674.0, 1092.0]},
    "Ba137": {"mass": 136.9058, "lams": [493.0, 650.0, 1762.0]},
    "Be9":   {"mass": 9.0122,   "lams": [313.0]},
}

# Published SiO2 MHz dielectric loss parameters:
# Teller et al., PRL 126, 230505 (2021) [arXiv:2103.13846] (300 K)
# Bruff et al. (2025) [arXiv:2506.15057] (6.5 K: eps_r*tan(delta) = 0.0050(7))
EPS_SIO2 = 3.9
TAND_SIO2 = 1.3e-3


def se_to_ndot(S_E, f_hz, mass_amu):
    """Single-sided S_E (V^2 m^-2 Hz^-1) -> motional heating rate (quanta/s)."""
    omega = 2.0 * np.pi * f_hz
    return (E_CHARGE**2 / (4.0 * mass_amu * AMU * HBAR * omega)) * S_E


def ndot_to_se(ndot, f_hz, mass_amu):
    """Motional heating rate (quanta/s) -> single-sided S_E (V^2 m^-2 Hz^-1)."""
    omega = 2.0 * np.pi * f_hz
    return (4.0 * mass_amu * AMU * HBAR * omega / E_CHARGE**2) * ndot


# ============================================================================
# MODULE 1: Self-Consistent Causal Drude + 2-Lorentz ITO Optical Model & TMM
# ============================================================================
def n_sio2_sellmeier(lam_nm):
    """Malitson (1965) Sellmeier refractive index of fused silica (210-3700 nm)."""
    L = np.asarray(lam_nm, dtype=float) * 1e-3
    L2 = L**2
    n2 = (1.0
          + 0.6961663 * L2 / (L2 - 0.0684043**2)
          + 0.4079426 * L2 / (L2 - 0.1162414**2)
          + 0.8974794 * L2 / (L2 - 9.896161**2))
    return np.sqrt(n2)


def ito_eps_components(lam_nm, n_e_cm3, mu_cm2Vs, film_class="annealed", m_eff_rel=0.35):
    """
    Causal Drude + 2-Lorentz ITO dielectric function with self-consistent
    DC resistivity rho_DC = 1 / (e n_e mu_e) = gamma / (eps0 * omega_p^2),
    parameterized with conduction-band effective mass m* = m_eff_rel * m_e
    (nominal m* = 0.35 m_e).
    Returns (eps_total, eps_bg, Ep_eV, gam_d_eV, rho_dc).
    """
    m_star = m_eff_rel * M_E
    n_e = n_e_cm3 * 1e6
    mu = mu_cm2Vs * 1e-4
    wp = np.sqrt(n_e * E_CHARGE**2 / (EPS0 * m_star))
    gam = E_CHARGE / (m_star * mu)
    Ep = HBAR * wp / E_CHARGE
    gam_d = HBAR * gam / E_CHARGE
    rho_dc = 1.0 / (E_CHARGE * n_e * mu)

    E = HC_EV_NM / np.atleast_1d(np.asarray(lam_nm, dtype=float))
    eps_d = -(Ep**2) / (E**2 + 1j * E * gam_d)

    x_n = (n_e_cm3 / 1.0e21) ** (2.0 / 3.0)
    if film_class == "annealed":
        eps_inf = 1.9723
        f1, E1, g1 = 1.7493, 6.1997, 0.1000
        E2 = 3.92 + 0.61 * x_n
        f2, g2 = 0.1383, 0.3948
    elif film_class == "ibs_lowT":
        eps_inf = 2.45
        f1, E1, g1 = 1.45, 5.60, 0.15
        E2 = 3.65 + 0.60 * x_n
        f2, g2 = 0.24, 0.52
    else:
        raise ValueError(f"Unknown film_class: {film_class}")

    eps_l1 = (f1 * E1**2) / (E1**2 - E**2 - 1j * E * g1)
    eps_l2 = (f2 * E2**2) / (E2**2 - E**2 - 1j * E * g2)
    eps_bg = eps_inf + eps_l1 + eps_l2
    eps = eps_bg + eps_d
    return eps, eps_bg, Ep, gam_d, rho_dc


def ito_nk_dl2(lam_nm, n_e_cm3, mu_cm2Vs, film_class="annealed", m_eff_rel=0.35):
    """Complex refractive index n + i*k and DC resistivity rho_DC (Ohm*m)."""
    eps, _, _, _, rho_dc = ito_eps_components(lam_nm, n_e_cm3, mu_cm2Vs, film_class, m_eff_rel)
    nk = np.sqrt(eps)
    nk = np.where(nk.imag < 0, -nk, nk)
    return nk, rho_dc


def ito_enz_wavelength(n_e_cm3, mu_cm2Vs, film_class="annealed", m_eff_rel=0.35):
    """Exact epsilon-near-zero (ENZ) wavelength lam_ENZ (nm) where Re[eps(lam_ENZ)] = 0."""
    def re_eps(lam_nm):
        eps, _, _, _, _ = ito_eps_components([lam_nm], n_e_cm3, mu_cm2Vs, film_class, m_eff_rel)
        return float(eps[0].real)

    return float(brentq(re_eps, 500.0, 12000.0, xtol=1e-10, rtol=1e-12))


def ito_ne_max_for_enz(target_lam_nm, mu_cm2Vs, film_class="annealed", m_eff_rel=0.35):
    """Exact upper bound n_e^max (cm^-3) such that lam_ENZ > target_lam_nm for n_e < n_e^max."""
    def re_eps_at_target(ne):
        eps, _, _, _, _ = ito_eps_components([target_lam_nm], ne, mu_cm2Vs, film_class, m_eff_rel)
        return float(eps[0].real)

    return float(brentq(re_eps_at_target, 1.0e19, 3.0e21, xtol=1e8, rtol=1e-12))


def tmm_ito(lam_nm, d_nm, nk_ito, n_sub=None, theta_deg=0.0, pol="s"):
    """
    2x2 Abeles characteristic transfer matrix for substrate -> ITO(d) -> vacuum.
    Returns (T_bare, R_bare, A_bare, T_AR_max), where
      T_AR_max = Y0 / Re(alpha * conj(beta))
    is the strict analytical upper bound over all passive lossless AR coatings
    placed between the dielectric substrate and the bottom of the ITO film.
    """
    lam = np.atleast_1d(np.asarray(lam_nm, dtype=float))
    nk = np.atleast_1d(np.asarray(nk_ito, dtype=complex))
    if n_sub is None:
        ns = n_sio2_sellmeier(lam).astype(complex)
    else:
        ns = np.atleast_1d(np.asarray(n_sub, dtype=complex))
        if ns.size == 1:
            ns = np.full_like(lam, ns[0], dtype=complex)

    th0 = np.deg2rad(theta_deg)
    sin0, cos0 = np.sin(th0), np.cos(th0)
    Tb = np.zeros_like(lam)
    Rb = np.zeros_like(lam)
    Tmax = np.zeros_like(lam)

    for i in range(len(lam)):
        wl, n1, n2 = lam[i], nk[i], ns[i]
        cos1 = np.sqrt(1.0 - (sin0 / n1)**2 + 0j)
        cos2 = np.sqrt(1.0 - (sin0 / n2)**2 + 0j)
        if pol == "s":
            Y0, Y1, Y2 = cos0, n1 * cos1, n2 * cos2
        else:
            Y0, Y1, Y2 = 1.0 / cos0, n1 / cos1, n2 / cos2

        delta = 2.0 * np.pi * n1 * d_nm * cos1 / wl
        c, s = np.cos(delta), np.sin(delta)
        M00, M01, M10, M11 = c, -1j * s / Y1, -1j * Y1 * s, c

        denom = Y0 * (M00 + M01 * Y2) + (M10 + M11 * Y2)
        num_r = Y0 * (M00 + M01 * Y2) - (M10 + M11 * Y2)
        Rb[i] = np.abs(num_r / denom)**2
        Tb[i] = (4.0 * Y0 * Y2.real) / (np.abs(denom)**2)

        alpha = Y0 * M00 + M10
        beta = Y0 * M01 + M11
        Tmax[i] = Y0 / np.real(alpha * np.conj(beta))

    return Tb, Rb, 1.0 - Tb - Rb, Tmax


# ============================================================================
# MODULE 2: Multilayer Fluctuational Electrodynamics (Full Retarded 4-Layer
#           Sommerfeld Integrals vs Quasistatic Thin-Sheet Decomposition)
# ============================================================================
def multilayer_R_sp(k, omega, d_ito, R_sq, t_ox, eps_ox_r=EPS_SIO2,
                    tand_ox=TAND_SIO2, rho_g=2.2e-8, eps_ito_inf=3.9):
    """Full 4-layer Fresnel reflection coefficients Rs, Rp for vac|ITO|SiO2|metal."""
    k0 = omega / C_LIGHT
    k0_sq = k0**2
    eps0_r = 1.0 + 0j
    has_ito = (d_ito > 0.0) and np.isfinite(R_sq)
    if has_ito:
        rho_ito = R_sq * d_ito
        eps1_r = eps_ito_inf + 1j / (EPS0 * omega * rho_ito)
    else:
        eps1_r = 1.0 + 0j
    eps2_r = eps_ox_r * (1.0 + 1j * tand_ox)
    eps3_r = 1.0 + 1j / (EPS0 * omega * rho_g)

    def q_layer(er):
        val = np.sqrt(er * k0_sq - k**2 + 0j)
        return np.where(val.imag < 0, -val, val)

    q0, q1, q2, q3 = q_layer(eps0_r), q_layer(eps1_r), q_layer(eps2_r), q_layer(eps3_r)

    def fresnel(ea, qa, eb, qb):
        return (qa - qb) / (qa + qb), (eb * qa - ea * qb) / (eb * qa + ea * qb)

    rs23, rp23 = fresnel(eps2_r, q2, eps3_r, q3)
    e2 = np.exp(2j * q2 * t_ox)

    if has_ito:
        rs12, rp12 = fresnel(eps1_r, q1, eps2_r, q2)
        Rs123 = (rs12 + rs23 * e2) / (1.0 + rs12 * rs23 * e2)
        Rp123 = (rp12 + rp23 * e2) / (1.0 + rp12 * rp23 * e2)
        rs01, rp01 = fresnel(eps0_r, q0, eps1_r, q1)
        e1 = np.exp(2j * q1 * d_ito)
        Rs = (rs01 + Rs123 * e1) / (1.0 + rs01 * Rs123 * e1)
        Rp = (rp01 + Rp123 * e1) / (1.0 + rp01 * Rp123 * e1)
    else:
        rs02, rp02 = fresnel(eps0_r, q0, eps2_r, q2)
        Rs = (rs02 + rs23 * e2) / (1.0 + rs02 * rs23 * e2)
        Rp = (rp02 + rp23 * e2) / (1.0 + rp02 * rp23 * e2)
    return Rs, Rp


def SE_planar_retarded(h, f_hz, T, d_ito, R_sq, t_ox,
                       eps_ox_r=EPS_SIO2, tand_ox=TAND_SIO2, rho_g=2.2e-8):
    """Full-Maxwell retarded 4-layer Sommerfeld integral for (S_E_par, S_E_perp)."""
    omega = 2.0 * np.pi * f_hz
    k0 = omega / C_LIGHT

    def int_ev(u):
        kap = u / (2.0 * h)
        k = np.sqrt(k0**2 + kap**2)
        Rs, Rp = multilayer_R_sp(k, omega, d_ito, R_sq, t_ox, eps_ox_r, tand_ox, rho_g)
        w = np.exp(-u) / (2.0 * h)
        gxx = (1.0 / (8.0 * np.pi * EPS0)) * (k0**2 * Rs.imag + kap**2 * Rp.imag) * w
        gzz = (1.0 / (4.0 * np.pi * EPS0)) * (k0**2 + kap**2) * Rp.imag * w
        return gxx, gzz

    im_gxx_ev, _ = quad(lambda u: int_ev(u)[0], 0.0, 36.0, limit=200, epsrel=1e-7, epsabs=1e-35)
    im_gzz_ev, _ = quad(lambda u: int_ev(u)[1], 0.0, 36.0, limit=200, epsrel=1e-7, epsabs=1e-35)

    def int_prop(th):
        k = k0 * np.sin(th)
        Rs, Rp = multilayer_R_sp(k, omega, d_ito, R_sq, t_ox, eps_ox_r, tand_ox, rho_g)
        ph = np.exp(2j * k0 * h * np.cos(th))
        gxx = (1j * k0**3 / (8.0 * np.pi * EPS0)) * np.sin(th) * (Rs - (np.cos(th)**2) * Rp) * ph
        gzz = (1j * k0**3 / (4.0 * np.pi * EPS0)) * (np.sin(th)**3) * Rp * ph
        return gxx.imag, gzz.imag

    im_gxx_p, _ = quad(lambda th: int_prop(th)[0], 0.0, 0.5 * np.pi, limit=80)
    im_gzz_p, _ = quad(lambda th: int_prop(th)[1], 0.0, 0.5 * np.pi, limit=80)

    pref = 4.0 * KB * T / omega
    return pref * (im_gxx_ev + im_gxx_p), pref * (im_gzz_ev + im_gzz_p)


def SE_planar_thin_sheet(h, f_hz, T, R_sq, t_ox, eps_ox_r=EPS_SIO2, tand_ox=TAND_SIO2):
    """
    Closed-form quasistatic thin-sheet additive decomposition:
      Im Rp = 2 (C_ITO + B_ox) / [A^2 + (C_ITO + B_ox)^2]
    Returns (S_par_ITO, S_par_ox); perpendicular components are 2x.
    """
    omega = 2.0 * np.pi * f_hz

    def integ(u):
        k = u / (2.0 * h)
        coth_kt = 1.0 / np.tanh(k * t_ox) if k * t_ox < 30.0 else 1.0
        A = 1.0 + eps_ox_r * coth_kt
        B_ox = eps_ox_r * tand_ox * coth_kt
        C_ito = 0.0 if not np.isfinite(R_sq) else k / (EPS0 * omega * R_sq)
        denom = A**2 + (C_ito + B_ox)**2
        w = (k**2) * np.exp(-u) / (2.0 * h)
        return (2.0 * C_ito / denom) * w, (2.0 * B_ox / denom) * w

    I_ito, _ = quad(lambda u: integ(u)[0], 0.0, 45.0, limit=200, epsrel=1e-10)
    I_ox, _ = quad(lambda u: integ(u)[1], 0.0, 45.0, limit=200, epsrel=1e-10)
    pref = (4.0 * KB * T / omega) / (8.0 * np.pi * EPS0)
    return pref * I_ito, pref * I_ox


# ============================================================================
# MODULE 3: Closed-Form Grounded-Rim Circular ITO Disk Johnson-Nyquist Theorem
# ============================================================================
def F_jn_disk_closed(a_over_h):
    """
    Closed-form geometric suppression factors for Johnson-Nyquist noise of a
    grounded-rim circular ITO disk of radius a at distance h below the ion:
      S_E_perp^disk = (kB T R_sq / (2 pi h^2)) * F_perp(a/h)
      S_E_par^disk  = (kB T R_sq / (4 pi h^2)) * F_par(a/h)
    """
    u = float(a_over_h)
    F_perp = (u**4) / ((1.0 + u**2)**2)
    T = np.sqrt(1.0 + u**2)
    F_par = ((T - 1.0)**3 * (T**2 + 4.0 * T + 1.0)) / (T**4 * (T + 1.0))
    return F_perp, F_par


def F_jn_disk_quad(a_over_h):
    """Direct numerical quadrature check of Dirichlet disk Joule dissipation."""
    u = float(a_over_h)
    I0, _ = quad(lambda s: (s**3) / ((1.0 + s**2)**3), 0.0, u, epsrel=1e-12)
    F_perp = 4.0 * I0
    c_u = (1.0 - 1.0 / np.sqrt(1.0 + u**2)) / (u**2)

    def integ1(s):
        if s < 1e-12:
            return 0.0
        sq = np.sqrt(1.0 + s**2)
        g = (1.0 - 1.0 / sq) / s - c_u * s
        gp = -(1.0 - 1.0 / sq) / (s**2) + 1.0 / (sq**3) - c_u
        return (gp**2 + (g / s)**2) * s

    I1, _ = quad(integ1, 0.0, u, limit=200, epsrel=1e-12)
    return F_perp, 4.0 * I1


def SE_ito_disk_jn(h, a, T, R_sq, R_contact=0.0):
    """
    Johnson-Nyquist S_E (par, perp) of a grounded-rim circular ITO patch of radius a
    with optional lumped perimeter contact resistance R_contact (Ohm).
    """
    Fz, Fp = F_jn_disk_closed(a / h)
    S_par_sheet = (KB * T * R_sq / (4.0 * np.pi * h**2)) * Fp
    S_perp_sheet = (KB * T * R_sq / (2.0 * np.pi * h**2)) * Fz
    S_perp_contact = 4.0 * KB * T * R_contact * (a**4 / ((a**2 + h**2)**3))
    return S_par_sheet, S_perp_sheet + S_perp_contact


def SE_ito_disk_jn_offcenter_par(h, a, T, R_sq, u0=0.5):
    """
    Small-aperture (a << sqrt(h^2 + rho0^2)) grounded-rim ITO Johnson-Nyquist
    parallel-mode S_E for a patch displaced laterally by rho0 = u0 * h along
    the parallel mode axis; peaks at u0 = 0.5 (theta = 26.6 deg).
    """
    return (KB * T * R_sq * (a**4) / (2.0 * np.pi * (h**6))) * (9.0 * (u0**2) / (4.0 * ((1.0 + u0**2)**5)))


def square_patch_jn_spectral(L, h, T, R_sq, x0=0.0, y0=0.0, M_modes=40, N_quad=64):
    """
    Exact 2D Dirichlet sine-basis spectral Poisson solver for Johnson-Nyquist
    S_E (par_x, perp_z) of a grounded-rim square ITO patch [-L/2, L/2]^2 with
    the ion at (x0, y0, h).
    """
    xi, wi = np.polynomial.legendre.leggauss(N_quad)
    xs = 0.5 * L * xi
    ws = 0.5 * L * wi
    m = np.arange(1, M_modes + 1)
    S_mat = np.sqrt(2.0 / L) * np.sin(np.outer(m * np.pi, xs / L + 0.5))
    SW = S_mat * ws[None, :]
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    dx, dy = X - x0, Y - y0
    r2 = dx**2 + dy**2
    R2 = r2 + h**2
    fz = (2.0 * h**2 - r2) / (2.0 * np.pi * R2**2.5)
    fx = (-3.0 * h * dx) / (2.0 * np.pi * R2**2.5)
    cz = SW @ fz @ SW.T
    cx = SW @ fx @ SW.T
    lam_mn = (np.pi / L)**2 * (m[:, None]**2 + m[None, :]**2)
    pref = 4.0 * KB * T * R_sq
    return pref * float(np.sum((cx**2) / lam_mn)), pref * float(np.sum((cz**2) / lam_mn))


def disk_patch_jn_bessel(a, h, T, R_sq, x0=0.0, M_ang=12, N_rad=24, Nr=48, Nth=64):
    """
    Exact 2D Dirichlet Fourier-Bessel Poisson solver for Johnson-Nyquist
    S_E (par_x, perp_z) of a grounded-rim circular ITO disk r <= a with the ion
    at arbitrary lateral offset (x0, 0, h).
    """
    xi, wi = np.polynomial.legendre.leggauss(Nr)
    rs = 0.5 * a * (xi + 1.0)
    wr = 0.5 * a * wi
    ths = np.linspace(0.0, np.pi, Nth, endpoint=False) + 0.5 * np.pi / Nth
    dth = np.pi / Nth
    R, TH = np.meshgrid(rs, ths, indexing="ij")
    dx = R * np.cos(TH) - x0
    dy = R * np.sin(TH)
    r2 = dx**2 + dy**2
    R2 = r2 + h**2
    fz = (2.0 * h**2 - r2) / (2.0 * np.pi * R2**2.5)
    fx = (-3.0 * h * dx) / (2.0 * np.pi * R2**2.5)

    Ez_dir = 0.0
    Ex_dir = 0.0
    for m in range(M_ang):
        norm_th = (1.0 / np.sqrt(2.0 * np.pi)) if m == 0 else (1.0 / np.sqrt(np.pi))
        cm = 2.0 * norm_th * np.cos(m * ths) * dth
        fz_m = fz @ cm
        fx_m = fx @ cm
        zeros = jn_zeros(m, N_rad)
        J_vals = jv(m, np.outer(zeros / a, rs))
        norms = np.sqrt(2.0) / (a * np.abs(jv(m + 1, zeros)))
        RW = (norms[:, None] * J_vals) * (rs * wr)[None, :]
        cz_m = RW @ fz_m
        cx_m = RW @ fx_m
        lam_mk = (zeros / a)**2
        Ez_dir += float(np.sum((cz_m**2) / lam_mk))
        Ex_dir += float(np.sum((cx_m**2) / lam_mk))
    pref = 4.0 * KB * T * R_sq
    return pref * Ex_dir, pref * Ez_dir


# ============================================================================
# MODULE 4 & 5: TFSF Q1 Finite-Element Solvers (Axisymmetric Circular Aperture
#               & 3D Fourier-Decomposed Linear Slit / Inter-Electrode Gaps)
# ============================================================================
def build_stretched_grid(edges, counts):
    pts = [edges[0]]
    for (x0, x1), (n, ratio) in zip(zip(edges[:-1], edges[1:]), counts):
        if abs(ratio - 1.0) < 1e-6:
            seg = np.linspace(x0, x1, n + 1)[1:]
        else:
            t = (ratio**np.arange(1, n + 1) - 1.0) / (ratio**n - 1.0)
            seg = x0 + (x1 - x0) * t
        pts.extend(seg)
    return np.array(pts)


def solve_axisymmetric_tfsf(h, a_ap, t_ox, a_ito=0.0, eps_r=EPS_SIO2, tand=TAND_SIO2,
                            has_top_metal=True, f_hz=1e6, T=300.0, refine=1):
    """
    Total-Field / Scattered-Field (TFSF) axisymmetric Q1 FEM for Teller's FDT
    dielectric noise integral of a circular aperture (radius a_ap) in a grounded
    metal electrode above SiO2 (thickness t_ox) on a grounded substrate.
    If a_ito > 0, a grounded ITO disk covers r <= a_ito (leaving annular gap a_ap - a_ito).
    """
    R_max = max(20.0 * h, 12.0 * a_ap)
    Z_top = max(8.0 * h, 4.0 * a_ap)
    z1, z2 = 0.25 * h, 0.70 * h

    r_breaks = [0.0]
    if a_ito > 0.0 and a_ito < a_ap:
        r_breaks += [a_ito, a_ap, max(3.0 * a_ap, 2.0 * h), R_max]
        r_specs = [(24 * refine, 0.92), (20 * refine, 1.0), (30 * refine, 1.07), (28 * refine, 1.14)]
    elif has_top_metal:
        r_breaks += [a_ap, max(3.0 * a_ap, 2.0 * h), R_max]
        r_specs = [(36 * refine, 0.93), (34 * refine, 1.07), (28 * refine, 1.14)]
    else:
        r_breaks += [2.0 * h, R_max]
        r_specs = [(50 * refine, 1.03), (36 * refine, 1.12)]
    r = build_stretched_grid(r_breaks, r_specs)
    z = build_stretched_grid([-t_ox, 0.0, z1, z2, Z_top],
                             [(24 * refine, 0.92), (16 * refine, 1.04), (24 * refine, 1.0), (26 * refine, 1.14)])

    Nr, Nz = len(r), len(z)
    zc = 0.5 * (z[:-1] + z[1:])
    in_ox = np.broadcast_to((zc >= -t_ox) & (zc <= 0.0), (Nr - 1, Nz - 1))
    eps_cell = np.where(in_ox, eps_r, 1.0)
    jz0 = np.argmin(np.abs(z - 0.0))

    def chi_derivs(zq):
        s = np.clip((zq - z1) / (z2 - z1), 0.0, 1.0)
        in_b = (zq > z1) & (zq < z2)
        L = z2 - z1
        return (np.where(in_b, (30.0 * s**2 - 60.0 * s**3 + 30.0 * s**4) / L, 0.0),
                np.where(in_b, (60.0 * s - 180.0 * s**2 + 120.0 * s**3) / (L**2), 0.0))

    dirichlet = np.zeros((Nr, Nz), dtype=bool)
    dirichlet[-1, :] = True
    dirichlet[:, -1] = True
    dirichlet[:, 0] = True
    if has_top_metal:
        dirichlet[r >= a_ap - 1e-12, jz0] = True
    if a_ito > 0.0:
        dirichlet[r <= a_ito + 1e-12, jz0] = True

    dr, dz = np.diff(r), np.diff(z)
    I_idx, J_idx = np.arange(Nr - 1)[:, None], np.arange(Nz - 1)[None, :]
    nodes = [(I_idx * Nz + J_idx).ravel(), ((I_idx + 1) * Nz + J_idx).ravel(),
             ((I_idx + 1) * Nz + J_idx + 1).ravel(), (I_idx * Nz + J_idx + 1).ravel()]
    DR_f = (dr[:, None] * np.ones((1, Nz - 1))).ravel()
    DZ_f = (np.ones((Nr - 1, 1)) * dz[None, :]).ravel()
    R0_f = (r[:-1, None] * np.ones((1, Nz - 1))).ravel()
    Z0_f = (np.ones((Nr - 1, 1)) * z[:-1][None, :]).ravel()
    EC = eps_cell.ravel()
    ox_mask = in_ox.ravel()
    gp = np.array([-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)])

    def run_m(m):
        N = Nr * Nz
        Ke = np.zeros((len(EC), 4, 4))
        fe = np.zeros((len(EC), 4))
        for xi in gp:
            for eta in gp:
                N_s = np.array([(1 - xi) * (1 - eta), (1 + xi) * (1 - eta),
                                (1 + xi) * (1 + eta), (1 - xi) * (1 + eta)]) * 0.25
                dN_dxi = np.array([-(1 - eta), (1 - eta), (1 + eta), -(1 + eta)]) * 0.25
                dN_deta = np.array([-(1 - xi), -(1 + xi), (1 + xi), (1 - xi)]) * 0.25
                rq = R0_f + 0.5 * (1.0 + xi) * DR_f
                zq = Z0_f + 0.5 * (1.0 + eta) * DZ_f
                jac = 0.25 * DR_f * DZ_f * rq
                dN_dr = dN_dxi[:, None] * (2.0 / DR_f[None, :])
                dN_dz = dN_deta[:, None] * (2.0 / DZ_f[None, :])
                for a in range(4):
                    for b in range(4):
                        Ke[:, a, b] += EC * (dN_dr[a] * dN_dr[b] + dN_dz[a] * dN_dz[b]
                                             + (m**2) * N_s[a] * N_s[b] / (rq**2)) * jac
                cp, cpp = chi_derivs(zq)
                if np.any(cp != 0.0) or np.any(cpp != 0.0):
                    dzh = zq - h
                    d2 = rq**2 + dzh**2
                    if m == 0:
                        pf = dzh / (4.0 * np.pi * EPS0 * d2**1.5)
                        dpf = (rq**2 - 2.0 * dzh**2) / (4.0 * np.pi * EPS0 * d2**2.5)
                    else:
                        pf = rq / (4.0 * np.pi * EPS0 * d2**1.5)
                        dpf = (-3.0 * rq * dzh) / (4.0 * np.pi * EPS0 * d2**2.5)
                    fs = 2.0 * cp * dpf + cpp * pf
                    for a in range(4):
                        fe[:, a] += N_s[a] * fs * jac

        rows = np.concatenate([nodes[a] for a in range(4) for b in range(4)])
        cols = np.concatenate([nodes[b] for a in range(4) for b in range(4)])
        K = csc_matrix((np.concatenate([Ke[:, a, b] for a in range(4) for b in range(4)]),
                        (rows, cols)), shape=(N, N))
        rhs = np.zeros(N)
        for a in range(4):
            np.add.at(rhs, nodes[a], fe[:, a])
        dm = dirichlet.copy()
        if m == 1:
            dm[0, :] = True
        fi = np.where(~dm.ravel())[0]
        u = np.zeros(N)
        u[fi] = spsolve(K[fi][:, fi], rhs[fi])
        u_e = np.stack([u[nodes[a]] for a in range(4)], axis=1)
        e_sq = sum(np.sum(u_e[ox_mask, a] * (Ke[ox_mask, a, b] / eps_r) * u_e[ox_mask, b])
                   for a in range(4) for b in range(4))
        phi_fac = 2.0 * np.pi if m == 0 else np.pi
        return (4.0 * KB * T / (2.0 * np.pi * f_hz)) * EPS0 * eps_r * tand * phi_fac * e_sq

    return run_m(1), run_m(0)  # (S_par, S_perp)


def solve_3d_slit_tfsf(h, slits, t_ox, eps_r=EPS_SIO2, tand=TAND_SIO2,
                       f_hz=1e6, T=300.0, n_ky=14):
    """
    3D Fourier-decomposed (along trap axis y) TFSF Q1 FEM for dielectric-loss noise
    from linear exposed SiO2 slits/electrode gaps (x in [xL, xR]) at z=0.
    Returns np.array([S_Ex, S_Ey_axial, S_Ez_normal]).
    """
    X_max = max(10.0 * h, 4.0 * max(abs(x) for s in slits for x in s))
    edges = sorted(set([-X_max, X_max] + [x for s in slits for x in s]))
    x_pts = []
    for a, b in zip(edges[:-1], edges[1:]):
        w = b - a
        is_slit = any((0.5 * (a + b) > s[0]) and (0.5 * (a + b) < s[1]) for s in slits)
        if is_slit:
            n = min(max(14, int(round(w / (min(w, t_ox) / 12.0)))), 30)
            seg = np.linspace(a, b, n + 1)
        else:
            n = 20 if w > h else 14
            if a == -X_max:
                seg = b - build_stretched_grid([0.0, b - a], [(n, 1.15)])[::-1]
            elif b == X_max:
                seg = a + build_stretched_grid([0.0, b - a], [(n, 1.15)])
            else:
                mid = 0.5 * (a + b)
                nh = max(7, n // 2)
                s1 = a + build_stretched_grid([0.0, mid - a], [(nh, 1.12)])
                s2 = b - build_stretched_grid([0.0, b - mid], [(nh, 1.12)])[::-1]
                seg = np.concatenate([s1, s2[1:]])
        x_pts.extend(seg if len(x_pts) == 0 else seg[1:])
    x = np.array(x_pts)

    z1, z2 = 0.25 * h, 0.70 * h
    Z_top = 6.0 * h
    z = build_stretched_grid([-t_ox, 0.0, z1, z2, Z_top],
                             [(20, 0.90), (12, 1.05), (16, 1.0), (18, 1.15)])
    Nx, Nz = len(x), len(z)
    zc = 0.5 * (z[:-1] + z[1:])
    in_ox = np.broadcast_to((zc >= -t_ox) & (zc <= 0.0), (Nx - 1, Nz - 1))
    eps_cell = np.where(in_ox, eps_r, 1.0)
    jz0 = np.argmin(np.abs(z - 0.0))

    on_slit = np.zeros(Nx, dtype=bool)
    for xL, xR in slits:
        on_slit |= (x > xL + 1e-12) & (x < xR - 1e-12)
    dirichlet = np.zeros((Nx, Nz), dtype=bool)
    dirichlet[0, :] = True
    dirichlet[-1, :] = True
    dirichlet[:, 0] = True
    dirichlet[:, -1] = True
    dirichlet[~on_slit, jz0] = True

    def chi_derivs(zq):
        s = np.clip((zq - z1) / (z2 - z1), 0.0, 1.0)
        in_b = (zq > z1) & (zq < z2)
        L = z2 - z1
        return (np.where(in_b, (30.0 * s**2 - 60.0 * s**3 + 30.0 * s**4) / L, 0.0),
                np.where(in_b, (60.0 * s - 180.0 * s**2 + 120.0 * s**3) / (L**2), 0.0))

    dx, dz = np.diff(x), np.diff(z)
    I_idx, J_idx = np.arange(Nx - 1)[:, None], np.arange(Nz - 1)[None, :]
    nodes = [(I_idx * Nz + J_idx).ravel(), ((I_idx + 1) * Nz + J_idx).ravel(),
             ((I_idx + 1) * Nz + J_idx + 1).ravel(), (I_idx * Nz + J_idx + 1).ravel()]
    DX_f = (dx[:, None] * np.ones((1, Nz - 1))).ravel()
    DZ_f = (np.ones((Nx - 1, 1)) * dz[None, :]).ravel()
    X0_f = (x[:-1, None] * np.ones((1, Nz - 1))).ravel()
    Z0_f = (np.ones((Nx - 1, 1)) * z[:-1][None, :]).ravel()
    EC = eps_cell.ravel()
    ox_mask = in_ox.ravel()
    gp = np.array([-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)])

    N = Nx * Nz
    ncell = len(EC)
    Kg_e = np.zeros((ncell, 4, 4))
    Mm_e = np.zeros((ncell, 4, 4))
    strip_cells = (Z0_f < z2) & (Z0_f + DZ_f > z1)
    qpts = []
    for xi in gp:
        for eta in gp:
            N_s = np.array([(1 - xi) * (1 - eta), (1 + xi) * (1 - eta),
                            (1 + xi) * (1 + eta), (1 - xi) * (1 + eta)]) * 0.25
            dN_dxi = np.array([-(1 - eta), (1 - eta), (1 + eta), -(1 + eta)]) * 0.25
            dN_deta = np.array([-(1 - xi), -(1 + xi), (1 + xi), (1 - xi)]) * 0.25
            xq = X0_f + 0.5 * (1.0 + xi) * DX_f
            zq = Z0_f + 0.5 * (1.0 + eta) * DZ_f
            jac = 0.25 * DX_f * DZ_f
            dN_dx = dN_dxi[:, None] * (2.0 / DX_f[None, :])
            dN_dz = dN_deta[:, None] * (2.0 / DZ_f[None, :])
            for a in range(4):
                for b in range(4):
                    Kg_e[:, a, b] += EC * (dN_dx[a] * dN_dx[b] + dN_dz[a] * dN_dz[b]) * jac
                    Mm_e[:, a, b] += EC * (N_s[a] * N_s[b]) * jac
            cp, cpp = chi_derivs(zq)
            qpts.append((N_s, xq[strip_cells], zq[strip_cells], jac[strip_cells],
                         cp[strip_cells], cpp[strip_cells]))

    rows = np.concatenate([nodes[a] for a in range(4) for b in range(4)])
    cols = np.concatenate([nodes[b] for a in range(4) for b in range(4)])
    Kg_sp = csc_matrix((np.concatenate([Kg_e[:, a, b] for a in range(4) for b in range(4)]),
                        (rows, cols)), shape=(N, N))
    Mm_sp = csc_matrix((np.concatenate([Mm_e[:, a, b] for a in range(4) for b in range(4)]),
                        (rows, cols)), shape=(N, N))
    fi = np.where(~dirichlet.ravel())[0]
    Kg_ff = Kg_sp[fi][:, fi]
    Mm_ff = Mm_sp[fi][:, fi]

    u_nodes, u_weights = np.polynomial.laguerre.laggauss(n_ky)
    e_sq_totals = np.zeros(3)

    for u_val, w_val in zip(u_nodes, u_weights):
        ky = u_val / (2.0 * h)
        A_ff = Kg_ff + (ky**2) * Mm_ff
        RHS = np.zeros((N, 3))
        for N_s, xq, zq, jac, cp, cpp in qpts:
            dzh = zq - h
            rho = np.sqrt(xq**2 + dzh**2)
            kr = ky * rho
            K0 = bessel_k0(kr)
            K1 = bessel_k1(kr)
            pref = ky / (2.0 * np.pi * EPS0)
            pf_x = pref * (xq / rho) * K1
            dpf_x = pref * (-xq * dzh / (rho**2)) * (ky * K0 + 2.0 * K1 / rho)
            pf_y = pref * K0
            dpf_y = pref * (-ky * dzh / rho) * K1
            pf_z = pref * (dzh / rho) * K1
            dpf_z = pref * (((xq**2 - dzh**2) / (rho**3)) * K1 - ky * (dzh**2 / (rho**2)) * K0)
            f_srcs = [2.0 * cp * dpf_x + cpp * pf_x,
                      2.0 * cp * dpf_y + cpp * pf_y,
                      2.0 * cp * dpf_z + cpp * pf_z]
            for mi in range(3):
                for a in range(4):
                    np.add.at(RHS[:, mi], nodes[a][strip_cells], N_s[a] * f_srcs[mi] * jac)

        U_all = np.zeros((N, 3))
        U_all[fi, :] = spsolve(A_ff, RHS[fi, :])
        w_ky = w_val * np.exp(u_val) / (2.0 * h)
        for mi in range(3):
            u_e = np.stack([U_all[nodes[a], mi] for a in range(4)], axis=1)
            val_ox = sum(
                np.sum(u_e[ox_mask, a] * ((Kg_e[ox_mask, a, b] + (ky**2) * Mm_e[ox_mask, a, b]) / eps_r) * u_e[ox_mask, b])
                for a in range(4) for b in range(4)
            )
            e_sq_totals[mi] += (1.0 / np.pi) * w_ky * val_ox

    omega = 2.0 * np.pi * f_hz
    return (4.0 * KB * T / omega) * EPS0 * eps_r * tand * e_sq_totals


# ============================================================================
# MODULE 6: Photocharging Screening, RC Relaxation, RF Phase Shift & Charged Gap
# ============================================================================
def photocharging_stray_Ez(a, h, R_sq, I_ph):
    """
    Closed-form stray vertical field Ez(0,0,h) from uniform photocurrent I_ph
    draining radially across a grounded-rim circular ITO disk of radius a:
      V(r) = V_max (1 - r^2/a^2),  V_max = R_sq I_ph / (4 pi)
      Ez(0,0,h) = V_max * (2 / a^2) * (sqrt(a^2 + h^2) - h)^2 / sqrt(a^2 + h^2)
    """
    V_max = R_sq * I_ph / (4.0 * np.pi)
    S = np.sqrt(a**2 + h**2)
    Ez = V_max * (2.0 / (a**2)) * ((S - h)**2) / S
    return V_max, Ez


def rc_and_rf_phase(a, t_ox, R_sq, f_rf=16e6, eps_r=EPS_SIO2):
    """Fundamental Bessel J0 mode RC relaxation time and RF phase lag across ITO patch."""
    tau_rc = R_sq * (EPS0 * eps_r / t_ox) * (a**2) / (J01**2)
    return tau_rc, 2.0 * np.pi * f_rf * tau_rc


def solve_charged_aperture_Ez(h, a_ap, t_ox, a_ito=0.0, sigma_e_per_um2=10.0, eps_r=EPS_SIO2):
    """Axisymmetric Q1 FEM + Dirichlet Green integral for Ez(0,0,h) of charged exposed SiO2."""
    sigma = sigma_e_per_um2 * E_CHARGE * 1e12
    R_max = max(16.0 * h, 10.0 * a_ap)
    Z_top = max(6.0 * h, 3.0 * a_ap)
    r_breaks = [0.0]
    if a_ito > 0.0 and a_ito < a_ap:
        r_breaks += [a_ito, a_ap, max(3.0 * a_ap, 1.5 * h), R_max]
        r_specs = [(22, 0.94), (20, 1.0), (28, 1.07), (24, 1.15)]
    else:
        r_breaks += [a_ap, max(3.0 * a_ap, 1.5 * h), R_max]
        r_specs = [(34, 0.94), (30, 1.07), (24, 1.15)]
    r = build_stretched_grid(r_breaks, r_specs)
    z = build_stretched_grid([-t_ox, 0.0, h, 2.0 * h, Z_top],
                             [(22, 0.92), (24, 1.04), (16, 1.05), (20, 1.16)])
    Nr, Nz = len(r), len(z)
    zc = 0.5 * (z[:-1] + z[1:])
    in_ox = np.broadcast_to((zc >= -t_ox) & (zc <= 0.0), (Nr - 1, Nz - 1))
    eps_cell = np.where(in_ox, eps_r, 1.0)
    jz0 = np.argmin(np.abs(z - 0.0))

    dirichlet = np.zeros((Nr, Nz), dtype=bool)
    dirichlet[-1, :] = True
    dirichlet[:, -1] = True
    dirichlet[:, 0] = True
    dirichlet[r >= a_ap - 1e-12, jz0] = True
    if a_ito > 0.0:
        dirichlet[r <= a_ito + 1e-12, jz0] = True

    dr, dz = np.diff(r), np.diff(z)
    I_idx, J_idx = np.arange(Nr - 1)[:, None], np.arange(Nz - 1)[None, :]
    nodes = [(I_idx * Nz + J_idx).ravel(), ((I_idx + 1) * Nz + J_idx).ravel(),
             ((I_idx + 1) * Nz + J_idx + 1).ravel(), (I_idx * Nz + J_idx + 1).ravel()]
    DR_f = (dr[:, None] * np.ones((1, Nz - 1))).ravel()
    DZ_f = (np.ones((Nr - 1, 1)) * dz[None, :]).ravel()
    R0_f = (r[:-1, None] * np.ones((1, Nz - 1))).ravel()
    EC = eps_cell.ravel()
    gp = np.array([-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)])

    N = Nr * Nz
    Ke = np.zeros((len(EC), 4, 4))
    for xi in gp:
        for eta in gp:
            dN_dxi = np.array([-(1 - eta), (1 - eta), (1 + eta), -(1 + eta)]) * 0.25
            dN_deta = np.array([-(1 - xi), -(1 + xi), (1 + xi), (1 - xi)]) * 0.25
            rq = R0_f + 0.5 * (1.0 + xi) * DR_f
            jac = 0.25 * DR_f * DZ_f * rq
            dN_dr = dN_dxi[:, None] * (2.0 / DR_f[None, :])
            dN_dz = dN_deta[:, None] * (2.0 / DZ_f[None, :])
            for a in range(4):
                for b in range(4):
                    Ke[:, a, b] += EC * (dN_dr[a] * dN_dr[b] + dN_dz[a] * dN_dz[b]) * jac
    rows = np.concatenate([nodes[a] for a in range(4) for b in range(4)])
    cols = np.concatenate([nodes[b] for a in range(4) for b in range(4)])
    K = csc_matrix((np.concatenate([Ke[:, a, b] for a in range(4) for b in range(4)]),
                    (rows, cols)), shape=(N, N))

    rhs = np.zeros(N)
    for i in range(Nr - 1):
        rm = 0.5 * (r[i] + r[i + 1])
        if rm > a_ito and rm < a_ap:
            dri = r[i + 1] - r[i]
            nL, nR = i * Nz + jz0, (i + 1) * Nz + jz0
            for xi in gp:
                rq = r[i] + 0.5 * (1.0 + xi) * dri
                w = 0.5 * dri * rq
                rhs[nL] += 0.5 * (1.0 - xi) * (sigma / EPS0) * w
                rhs[nR] += 0.5 * (1.0 + xi) * (sigma / EPS0) * w

    fi = np.where(~dirichlet.ravel())[0]
    phi = np.zeros(N)
    phi[fi] = spsolve(K[fi][:, fi], rhs[fi])
    V_surf = phi.reshape(Nr, Nz)[:, jz0]
    rm = 0.5 * (r[:-1] + r[1:])
    Vm = 0.5 * (V_surf[:-1] + V_surf[1:])
    Ez_green = np.sum(Vm * (2.0 * h**2 - rm**2) * rm / ((rm**2 + h**2)**2.5) * dr)
    return float(np.max(V_surf)), float(Ez_green)


# ============================================================================
# MAIN VERIFICATION SUITE
# ============================================================================
def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-3346 VERIFICATION: ITO SHIELDS OVER ION-TRAP OPTICAL APERTURES")
    print("=" * 78)

    # ------------------------------------------------------------------------
    # 1. Optical Calibration, T_AR_max Theorem Check, ENZ Analysis & 300-2000 nm
    # ------------------------------------------------------------------------
    print("\n[1] BROADBAND OPTICAL CALIBRATION, T_AR_MAX BOUND & ENZ DENSITY BOUNDS")
    # 1a. Verify T_AR_max = Y0 / Re(alpha * conj(beta)) against direct 2D optimization over (G, B)
    nk_chk, _ = ito_nk_dl2([370.0, 1762.0], 9.68e20, 38.9, "annealed")
    for wl, n1 in zip([370.0, 1762.0], nk_chk):
        _, _, _, tm_an = tmm_ito([wl], 50.0, [n1])
        delta = 2.0 * np.pi * n1 * 50.0 / wl
        M00, M01, M10, M11 = np.cos(delta), -1j * np.sin(delta) / n1, -1j * n1 * np.sin(delta), np.cos(delta)

        def neg_T(gb):
            G, B = np.exp(gb[0]), gb[1]
            Yout = G + 1j * B
            denom = (M00 + M01 * Yout) + (M10 + M11 * Yout)
            return -4.0 * G / (np.abs(denom)**2)

        res = minimize(neg_T, [0.5, 0.0], method="Nelder-Mead", options={"xatol": 1e-12, "fatol": 1e-13})
        tm_num = -res.fun
        err = abs(tm_an[0] - tm_num)
        assert err < 1e-10, f"T_AR_max mismatch: {err}"
    _, _, _, tm_lossless = tmm_ito([500.0], 50.0, [2.0 + 0j])
    assert abs(tm_lossless[0] - 1.0) < 1e-14
    print("  [PASS] T_AR_max = Y0 / Re(alpha * beta*) verified against 2D optimization (<1e-10) and lossless limit (1.00000000000000).")

    # 1b. Benchmark annealed model vs Minenkov et al. (ACS AMI 2024, 110nm glass ITO, ~15 Ohm/sq)
    minenkov_ref = [
        (312.9, 2.2833, 0.05542),
        (370.6, 2.1002, 0.01756),
        (421.8, 2.0087, 0.00899),
        (728.6, 1.6463, 0.02053),
        (935.7, 1.3394, 0.05307),
        (1092.2, 0.9990, 0.11294),
        (1549.8, 0.2241, 1.42970),
        (1688.7, 0.2334, 1.77193),
    ]
    lams_m = np.array([x[0] for x in minenkov_ref])
    nk_m, rho_ann = ito_nk_dl2(lams_m, 9.68e20, 38.9, "annealed")
    R_sq_110_ann = rho_ann / 110e-9
    lam_enz_min_model = ito_enz_wavelength(9.68e20, 38.9, "annealed")
    max_dn = max(abs(nk_m[i].real - minenkov_ref[i][1]) for i in range(len(minenkov_ref)))
    max_dk = max(abs(nk_m[i].imag - minenkov_ref[i][2]) for i in range(len(minenkov_ref)))
    assert max_dn < 0.015 and max_dk < 0.015, f"Minenkov fit error too large: dn={max_dn}, dk={max_dk}"
    assert abs(R_sq_110_ann - 15.0) < 0.5
    assert abs(lam_enz_min_model - 1260.4) < 0.2
    print(f"  [PASS] Annealed ITO vs Minenkov 2024 (313-1689 nm): max|dn|={max_dn:.4f}, max|dk|={max_dk:.4f}, "
          f"R_sq(110nm)={R_sq_110_ann:.2f} Ohm/sq (spec ~15), lam_ENZ={lam_enz_min_model:.1f} nm (raw table 1260.4 nm).")

    # 1c. Benchmark low-T IBS model vs Jansson et al. (Appl Opt 2025, arXiv:2411.10361, <100-150 C IBS)
    nk_ibs370, rho_ibs = ito_nk_dl2([370.0], 3.5e20, 29.7, "ibs_lowT")
    lam_enz_ibs_ref = ito_enz_wavelength(3.5e20, 29.7, "ibs_lowT")
    print(f"  Low-T IBS ITO calibration (rho={rho_ibs:.2e} Ohm*m vs Jansson ~6.0e-6 Ohm*m, lam_ENZ={lam_enz_ibs_ref:.1f} nm, BK7 n=1.5356 @ 370nm):")
    for d_nm, Rexp, Texp, Aexp in [(30.0, 210, 0.635, 0.070), (51.0, 115, 0.661, 0.097), (111.0, 57, 0.615, 0.223)]:
        Tb, _, Ab, Tm = tmm_ito([370.0], d_nm, nk_ibs370, n_sub=1.5356)
        R_calc = rho_ibs / (d_nm * 1e-9)
        print(f"    d={d_nm:5.1f}nm: R_sq={R_calc:5.1f} (exp {Rexp:3d}), T_bare={Tb[0]:.3f} (exp {Texp:.3f}), A={Ab[0]:.3f} (Fig.2b {Aexp:.3f}), T_ARmax={Tm[0]:.3f}")
    Tb51, _, _, Tm51 = tmm_ito([370.0], 51.0, nk_ibs370, n_sub=1.5356)
    assert abs(Tb51[0] - 0.661) < 0.02 and abs(Tm51[0] * 0.956 - 0.809) < 0.02

    # 1d. EXACT ENZ wavelength vs carrier density & upper-bound density sensitivity (Reviewer Point 2)
    print("\n  Exact ENZ wavelength lam_ENZ(n_e) where Re[eps_ITO(lam_ENZ)] = 0 (m* = 0.35 m_e):")
    print("    n_e (cm^-3) | Ann lam_ENZ (nm)  R(20/51nm) | IBS lam_ENZ (nm)  R(20/51nm)")
    for ne in [1.0e20, 2.0e20, 3.0e20, 3.5e20, 3.8567e20, 4.1929e20, 5.0e20, 6.0e20, 9.68e20]:
        le_a = ito_enz_wavelength(ne, 38.9, "annealed")
        _, rho_a = ito_nk_dl2([2000.0], ne, 38.9, "annealed")
        le_b = ito_enz_wavelength(ne, 29.7, "ibs_lowT")
        _, rho_b = ito_nk_dl2([2000.0], ne, 29.7, "ibs_lowT")
        print(f"    {ne:11.4e} | {le_a:11.1f} nm  {rho_a/20e-9:5.1f}/{rho_a/51e-9:5.1f} | "
              f"{le_b:11.1f} nm  {rho_b/20e-9:5.1f}/{rho_b/51e-9:5.1f}")

    # Verify Reviewer Point 2 numbers and exact upper bounds
    le_ann_6e20 = ito_enz_wavelength(6.0e20, 38.9, "annealed")
    le_ibs_6e20 = ito_enz_wavelength(6.0e20, 29.7, "ibs_lowT")
    assert 1600.0 < le_ann_6e20 < 1602.0 and 1665.0 < le_ibs_6e20 < 1667.0
    ne_max_ann_2000 = ito_ne_max_for_enz(2000.0, 38.9, "annealed")
    ne_max_ibs_2000 = ito_ne_max_for_enz(2000.0, 29.7, "ibs_lowT")
    ne_max_ann_1762 = ito_ne_max_for_enz(1762.0, 38.9, "annealed")
    ne_max_ibs_1762 = ito_ne_max_for_enz(1762.0, 29.7, "ibs_lowT")

    # Cross-check exact closed-form condition Ep^2 = Re(eps_bg) * (E^2 + gam_D^2)
    for fclass, mu, ne_mx in [("annealed", 38.9, ne_max_ann_2000), ("ibs_lowT", 29.7, ne_max_ibs_2000)]:
        eps_chk, eps_bg_chk, Ep_chk, gd_chk, _ = ito_eps_components([2000.0], ne_mx, mu, fclass)
        E2000 = HC_EV_NM / 2000.0
        assert abs(eps_chk[0].real) < 1e-10
        assert abs(Ep_chk**2 - eps_bg_chk[0].real * (E2000**2 + gd_chk**2)) < 1e-10

    print(f"  [PASS] At n_e=6.0e20 cm^-3: lam_ENZ = {le_ann_6e20:.1f} nm (annealed) and {le_ibs_6e20:.1f} nm (IBS) [< 2000 nm].")
    print(f"  Exact upper bound for lam_ENZ > 2000 nm (m*=0.35 m_e): "
          f"n_e < {ne_max_ann_2000:.3e} cm^-3 (annealed), n_e < {ne_max_ibs_2000:.3e} cm^-3 (IBS).")
    print(f"  Exact upper bound for lam_ENZ > 1762 nm (Ba+ IR line): "
          f"n_e < {ne_max_ann_1762:.3e} cm^-3 (annealed), n_e < {ne_max_ibs_1762:.3e} cm^-3 (IBS).")

    # Sensitivity of n_e^max(lam_ENZ=2000 nm) to m* and mobility mu
    print("  Sensitivity of n_e^max(lam_ENZ = 2000 nm) to m* (0.30..0.40 m_e) and mu (20..50 cm^2/Vs):")
    for fclass, mu0 in [("annealed", 38.9), ("ibs_lowT", 29.7)]:
        m_vals = [ito_ne_max_for_enz(2000.0, mu0, fclass, mr) for mr in [0.30, 0.35, 0.40]]
        u_vals = [ito_ne_max_for_enz(2000.0, mv, fclass, 0.35) for mv in [20.0, 30.0, 40.0, 50.0]]
        print(f"    {fclass:8s}: m*=(0.30/0.35/0.40)m_e -> ({m_vals[0]:.2e}/{m_vals[1]:.2e}/{m_vals[2]:.2e}) cm^-3 | "
              f"mu=(20/30/40/50) -> ({u_vals[0]:.2e}/{u_vals[1]:.2e}/{u_vals[2]:.2e}/{u_vals[3]:.2e}) cm^-3")

    # Dense-grid transmittance & sheet-resistance range in the corrected lam_ENZ > 2000 nm window
    lams_1762 = np.linspace(370.0, 1762.0, 140)
    lams_2000 = np.linspace(370.0, 2000.0, 164)
    print("  Corrected lam_ENZ > 2000 nm window (d in [15, 51] nm, n_e >= 2.0e20 cm^-3):")
    for fclass, mu, ne_hi in [("annealed", 38.9, 3.85e20), ("ibs_lowT", 29.7, 4.19e20)]:
        tmin1, tmax1, tmin2, tmax2 = 1.0, 0.0, 1.0, 0.0
        rmin, rmax = 1e9, 0.0
        for ne in np.linspace(2.0e20, ne_hi, 15):
            nk1, rho = ito_nk_dl2(lams_1762, ne, mu, fclass)
            nk2, _ = ito_nk_dl2(lams_2000, ne, mu, fclass)
            for d_nm in [15.0, 25.0, 35.0, 51.0]:
                R_sq = rho / (d_nm * 1e-9)
                rmin, rmax = min(rmin, R_sq), max(rmax, R_sq)
                _, _, _, tm1 = tmm_ito(lams_1762, d_nm, nk1)
                _, _, _, tm2 = tmm_ito(lams_2000, d_nm, nk2)
                tmin1, tmax1 = min(tmin1, float(np.min(tm1))), max(tmax1, float(np.max(tm1)))
                tmin2, tmax2 = min(tmin2, float(np.min(tm2))), max(tmax2, float(np.max(tm2)))
        print(f"    {fclass:8s} (n_e in [2.0, {ne_hi/1e20:.2f}]e20): R_sq=[{rmin:.1f}, {rmax:.1f}] Ohm/sq | "
              f"T_ARmax(370-1762nm)=[{tmin1*100:.1f}%, {tmax1*100:.1f}%] | T_ARmax(370-2000nm)=[{tmin2*100:.1f}%, {tmax2*100:.1f}%]")

    # 1e. Broadband transmittance table across key wavelengths (0 deg and 45 deg s/p)
    lams_tbl = [313.0, 355.0, 370.0, 397.0, 422.0, 493.0, 674.0, 729.0, 935.0, 1092.0, 1762.0, 2000.0]
    nk_ann_t, _ = ito_nk_dl2(lams_tbl, 9.68e20, 38.9, "annealed")
    nk_ibs_t, _ = ito_nk_dl2(lams_tbl, 3.50e20, 29.7, "ibs_lowT")
    print("\n  Broadband T_bare / T_ARmax on SiO2 (0 deg) for d=20nm, 50nm, 110nm:")
    print("    lam(nm) | Ann20(83O)  Ann50(33O)  Ann110(15O) | IBS20(300O) IBS51(118O) IBS111(54O)")
    for i, wl in enumerate(lams_tbl):
        t20a = tmm_ito([wl], 20.0, [nk_ann_t[i]])
        t50a = tmm_ito([wl], 50.0, [nk_ann_t[i]])
        t110a = tmm_ito([wl], 110.0, [nk_ann_t[i]])
        t20b = tmm_ito([wl], 20.0, [nk_ibs_t[i]])
        t51b = tmm_ito([wl], 51.0, [nk_ibs_t[i]])
        t111b = tmm_ito([wl], 111.0, [nk_ibs_t[i]])
        print(f"    {wl:7.1f} | {t20a[0][0]:.3f}/{t20a[3][0]:.3f} {t50a[0][0]:.3f}/{t50a[3][0]:.3f} {t110a[0][0]:.3f}/{t110a[3][0]:.3f} |"
              f" {t20b[0][0]:.3f}/{t20b[3][0]:.3f} {t51b[0][0]:.3f}/{t51b[3][0]:.3f} {t111b[0][0]:.3f}/{t111b[3][0]:.3f}")

    print("  Oblique 45 deg T_ARmax (TE s / TM p) for 50nm Annealed vs 51nm IBS:")
    for idx in [2, 4, 7, 9, 10, 11]:  # 370, 422, 729, 1092, 1762, 2000
        wl = lams_tbl[idx]
        as_ = tmm_ito([wl], 50.0, [nk_ann_t[idx]], theta_deg=45.0, pol="s")[3][0]
        ap_ = tmm_ito([wl], 50.0, [nk_ann_t[idx]], theta_deg=45.0, pol="p")[3][0]
        bs_ = tmm_ito([wl], 51.0, [nk_ibs_t[idx]], theta_deg=45.0, pol="s")[3][0]
        bp_ = tmm_ito([wl], 51.0, [nk_ibs_t[idx]], theta_deg=45.0, pol="p")[3][0]
        print(f"    {wl:6.1f}nm: Ann50(s/p)={as_:.3f}/{ap_:.3f} | IBS51(s/p)={bs_:.3f}/{bp_:.3f}")

    # ------------------------------------------------------------------------
    # 2. Full Retarded 4-Layer Sommerfeld Integrals vs Thin-Sheet Theorem
    # ------------------------------------------------------------------------
    print("\n[2] MULTILAYER FLUCTUATIONAL ELECTRODYNAMICS (4-LAYER RETARDED vs THIN-SHEET)")
    h_ref, f_ref, T_ref, t_ox_ref = 50e-6, 1e6, 300.0, 10e-6
    print("  Reference stack: h=50um, t_ox=10um, d_ITO=50nm, f=1MHz, T=300K (eps_r=3.9, tand=1.3e-3)")
    sp_bare_inf, sz_bare_inf = SE_planar_retarded(h_ref, f_ref, T_ref, 0.0, np.inf, t_ox_ref)
    for R_sq in [10.0, 115.0, 1e3, 2.86e4, 1e6, 1e7, 5.25e7, 1e8, 1e10, np.inf]:
        d_use = 50e-9 if np.isfinite(R_sq) else 0.0
        sp_ex, sz_ex = SE_planar_retarded(h_ref, f_ref, T_ref, d_use, R_sq, t_ox_ref)
        sp_ito, sp_ox = SE_planar_thin_sheet(h_ref, f_ref, T_ref, R_sq, t_ox_ref)
        sp_an = sp_ito + sp_ox
        rel = abs(sp_ex - sp_an) / sp_ex
        if np.isfinite(R_sq) and R_sq <= 1e6:
            assert rel < 1e-5, f"Retarded vs thin-sheet error {rel} at R_sq={R_sq}"
        if not np.isfinite(R_sq):
            assert rel < 1e-7
        lbl = f"{R_sq:9.2e}" if np.isfinite(R_sq) else "   bare  "
        print(f"    R_sq={lbl}: S_par(full)={sp_ex:.4e} | ITO={sp_ito:.3e}, SiO2={sp_ox:.3e} | ratio/bare={sp_ex/sp_bare_inf:.3e} | err={rel:.2e}")

    res_pk = minimize_scalar(lambda lr: -sum(SE_planar_thin_sheet(h_ref, f_ref, T_ref, 10.0**lr, t_ox_ref)),
                             bounds=(5.0, 9.0), method="bounded")
    R_peak, S_peak = 10.0**res_pk.x, -res_pk.fun
    R_break_exact = brentq(lambda R: sum(SE_planar_thin_sheet(h_ref, f_ref, T_ref, R, t_ox_ref)) - sp_bare_inf, 1e3, 1e6)
    R_break_approx = sp_bare_inf * 4.0 * np.pi * (h_ref**2) / (KB * T_ref)
    print("  [PASS] Retarded 4-layer Maxwell agrees with thin-sheet theorem to <1e-5 for R_sq <= 1e6 Ohm/sq.")
    print(f"  Infinite-sheet break-even R_sq_break = {R_break_exact:.3e} Ohm/sq (good-shield approx {R_break_approx:.3e}); "
          f"continuous peak at R_sq_peak = {R_peak:.3e} Ohm/sq (S_peak/S_bare = {S_peak/sp_bare_inf:.1f}x!).")
    k_eff = 1.0 / (2.0 * h_ref)
    A_eff = 1.0 + EPS_SIO2 / np.tanh(k_eff * t_ox_ref)
    f_scr_115 = k_eff / (2.0 * np.pi * EPS0 * 115.0 * A_eff)
    _, s_ox_82 = SE_planar_thin_sheet(h_ref, f_ref, T_ref, 82.0, t_ox_ref)
    _, s_ox_115 = SE_planar_thin_sheet(h_ref, f_ref, T_ref, 115.0, t_ox_ref)
    _, s_ox_700 = SE_planar_thin_sheet(h_ref, f_ref, T_ref, 700.0, t_ox_ref)
    db_82 = 10.0 * np.log10(sp_bare_inf / s_ox_82)
    db_115 = 10.0 * np.log10(sp_bare_inf / s_ox_115)
    db_700 = 10.0 * np.log10(sp_bare_inf / s_ox_700)
    assert db_115 > 92.0
    print(f"  Screening crossover at R_sq=115 Ohm/sq: f_scr = {f_scr_115*1e-9:.2f} GHz ({db_115:.1f} dB at 1 MHz; "
          f"{db_700:.1f}-{db_82:.1f} dB across R_sq = 700-82 Ohm/sq).")

    # ------------------------------------------------------------------------
    # 3. Finite-Disk ITO Johnson-Nyquist Closed-Form Theorem Verification
    # ------------------------------------------------------------------------
    print("\n[3] FINITE GROUNDED-RIM CIRCULAR ITO DISK JOHNSON-NYQUIST THEOREM")
    max_err_F = 0.0
    for u in [0.1, 0.2, 0.3, 0.5, 1.0, 2.0, 5.0]:
        Fz_c, Fx_c = F_jn_disk_closed(u)
        Fz_q, Fx_q = F_jn_disk_quad(u)
        err_z = abs(Fz_c - Fz_q) / Fz_q
        err_x = abs(Fx_c - Fx_q) / Fx_q
        max_err_F = max(max_err_F, err_z, err_x)
        print(f"    a/h={u:4.2f}: F_perp={Fz_c:.5e} (1/F={1/Fz_c:7.1f}x), F_par={Fx_c:.5e} (1/F={1/Fx_c:9.1f}x)")
    assert max_err_F < 1e-11, f"Closed-form disk theorem mismatch: {max_err_F}"
    print(f"  [PASS] Closed-form F_perp(u) and F_par(u) match quadrature to max rel err = {max_err_F:.2e}.")
    amp_Rc = 8.0 * np.pi * (50e-6**2) / (15e-6**2 + 50e-6**2)
    print(f"  Contact-resistance amplification at a=15um, h=50um: S_perp^contact / S_perp^sheet = {amp_Rc:.2f} * (R_c / R_sq).")

    # 3b. Square-vs-equal-area-disk Saint-Venant isoperimetric bound & 2D spectral Poisson check
    n_sv = np.arange(0, 100)
    odd_sv = 2 * n_sv + 1
    sv_sq_disk_exact = 2.0 * np.pi * (1.0 / 3.0 - (64.0 / np.pi**5) * np.sum(np.tanh(0.5 * np.pi * odd_sv) / (odd_sv**5)))
    sx_sq_sm, sz_sq_sm = square_patch_jn_spectral(1e-3, 1.0, 300.0, 100.0, 0.0, 0.0)
    sx_dk_sm, sz_dk_sm = SE_ito_disk_jn(1.0, 1e-3 / np.sqrt(np.pi), 300.0, 100.0)
    sx_sq_sm_off, _ = square_patch_jn_spectral(1e-3, 1.0, 300.0, 100.0, 0.5, 0.0)
    sx_dk_sm_off, _ = disk_patch_jn_bessel(1e-3 / np.sqrt(np.pi), 1.0, 300.0, 100.0, 0.5)
    assert abs(sz_sq_sm / sz_dk_sm - sv_sq_disk_exact) < 2e-5
    assert abs(sx_sq_sm_off / sx_dk_sm_off - sv_sq_disk_exact) < 2e-5
    print(f"  [PASS] Square-vs-equal-area-disk Saint-Venant limit (L/h=1e-3): "
          f"perp={sz_sq_sm/sz_dk_sm:.5f}, off-ctr par={sx_sq_sm_off/sx_dk_sm_off:.5f} (exact P(sq)/P(disk)={sv_sq_disk_exact:.5f}), "
          f"ctr par={sx_sq_sm/sx_dk_sm:.5f}.")
    print("  Exact 2D spectral square patch [-L/2,L/2]^2 vs equal-area disk (a_eq = L/sqrt(pi)):")
    for lbl_sq, L_sq, h_sq, T_sq, R_sq_t in [
        ("Niffenegger 20x20um (h=55um)", 20e-6, 55e-6, 7.0, 300.0),
        ("Knollmann   30x30um (h=50um)", 30e-6, 50e-6, 6.5, 115.0),
        ("Large       50x50um (h=50um)", 50e-6, 50e-6, 6.5, 115.0),
    ]:
        a_eq = L_sq / np.sqrt(np.pi)
        sx_sq, sz_sq = square_patch_jn_spectral(L_sq, h_sq, T_sq, R_sq_t, 0.0, 0.0)
        sx_dk_cl, sz_dk_cl = SE_ito_disk_jn(h_sq, a_eq, T_sq, R_sq_t)
        sx_dk_bs, sz_dk_bs = disk_patch_jn_bessel(a_eq, h_sq, T_sq, R_sq_t, 0.0)
        assert abs(sx_dk_bs - sx_dk_cl) / sx_dk_cl < 1e-4 and abs(sz_dk_bs - sz_dk_cl) / sz_dk_cl < 1e-4
        sx_sq_off, _ = square_patch_jn_spectral(L_sq, h_sq, T_sq, R_sq_t, 0.5 * h_sq, 0.0)
        sx_dk_off, _ = disk_patch_jn_bessel(a_eq, h_sq, T_sq, R_sq_t, 0.5 * h_sq)
        rz, rx, rxo = sz_sq / sz_dk_cl, sx_sq / sx_dk_cl, sx_sq_off / sx_dk_off
        assert rz < 1.0 and rx < 1.0 and rxo < 1.0, "Equal-area circular disk must bound square patch from above!"
        print(f"    {lbl_sq}: S_sq/S_disk(a_eq) = perp {rz:.5f}, ctr-par {rx:.5f}, off-par(u0=0.5) {rxo:.5f} (<1, disk conservative)")

    # ------------------------------------------------------------------------
    # 4. Axisymmetric TFSF FEM: Convergence, Finite Circular Apertures & Annular Gaps
    # ------------------------------------------------------------------------
    print("\n[4] AXISYMMETRIC TFSF FEM: VALIDATION, FINITE APERTURES & ANNULAR RIM GAPS")
    sp_fem_inf, sz_fem_inf = solve_axisymmetric_tfsf(50e-6, 400e-6, 10e-6, has_top_metal=False, refine=1)
    err_inf_p = abs(sp_fem_inf - sp_bare_inf) / sp_bare_inf
    err_inf_z = abs(sz_fem_inf - sz_bare_inf) / sz_bare_inf
    assert err_inf_p < 1e-3 and err_inf_z < 1e-3
    print(f"  [PASS] Infinite-plane FEM vs retarded Sommerfeld: par err={err_inf_p:.3%}, perp err={err_inf_z:.3%}.")

    print("  Bare unshielded circular aperture in metal plane (h=50um, t_ox=10um, f=1MHz, 300K):")
    bare_ap_cache = {}
    for a_um in [5.0, 10.0, 15.0, 25.0, 50.0]:
        sp_a, sz_a = solve_axisymmetric_tfsf(50e-6, a_um * 1e-6, 10e-6, has_top_metal=True, refine=1)
        bare_ap_cache[(50, a_um)] = (sp_a, sz_a)
        print(f"    a={a_um:4.1f}um (a/h={a_um/50:.2f}): S_par={sp_a:.3e} ({se_to_ndot(sp_a,1e6,40.0):8.1f} q/s Ca+), "
              f"S_perp={sz_a:.3e} ({se_to_ndot(sz_a,1e6,40.0):9.1f} q/s Ca+) | Sz/Sp={sz_a/sp_a:5.1f}x")
    for h_um in [30, 100]:
        bare_ap_cache[(h_um, 15.0)] = solve_axisymmetric_tfsf(h_um * 1e-6, 15e-6, 10e-6, has_top_metal=True, refine=1)

    print("  Annular rim-gap dielectric leakage around ITO disk in a=15um aperture (h=50um, t_ox=10um, 300K, 1MHz):")
    sp15, sz15 = bare_ap_cache[(50, 15.0)]
    for gap_um in [0.5, 1.0, 2.0, 5.0]:
        sp_g, sz_g = solve_axisymmetric_tfsf(50e-6, 15e-6, 10e-6, a_ito=(15.0 - gap_um) * 1e-6, refine=1)
        print(f"    gap={gap_um:3.1f}um: S_par={sp_g:.3e} ({sp_g/sp15*100:5.2f}% bare), "
              f"S_perp={sz_g:.3e} ({sz_g/sz15*100:5.2f}% bare; {se_to_ndot(sz_g*6.5/300.0,1e6,40.0):5.1f} q/s Ca+ @ 6.5K)")

    # ------------------------------------------------------------------------
    # 5. 3D Slit TFSF FEM: Knollmann Parametric Bound & Revised Niffenegger Audit
    # ------------------------------------------------------------------------
    print("\n[5] 3D SLIT FEM: KNOLLMANN PARAMETRIC SPLIT-GAP BOUND & NIFFENEGGER PARAMETRIC AUDIT")
    print("  5a. Knollmann et al. (2505.01412) parametric central split-ITO gap bound")
    print("      (published: 88Sr+, h=50um, t_ox=10um; parametric g at nominal f=1MHz, T=6.5K & 300K):")
    S_g1 = None
    for g_um in [1.0, 2.0, 5.0, 10.0]:
        S300 = solve_3d_slit_tfsf(50e-6, [(-0.5 * g_um * 1e-6, 0.5 * g_um * 1e-6)], 10e-6, f_hz=1e6, T=300.0)
        if g_um == 1.0:
            S_g1 = S300
        S65 = S300 * (6.5 / 300.0)
        print(f"    g={g_um:4.1f}um | 6.5K ndot_Sr+(x,y,z)=({se_to_ndot(S65[0],1e6,87.9056):5.2f}, {se_to_ndot(S65[1],1e6,87.9056):6.2f}, {se_to_ndot(S65[2],1e6,87.9056):6.2f}) q/s | "
              f"300K ndot_Sr+(y,z)=({se_to_ndot(S300[1],1e6,87.9056):6.1f}, {se_to_ndot(S300[2],1e6,87.9056):7.1f}) q/s")
    ndot_z_65_g1 = se_to_ndot(S_g1[2] * 6.5 / 300.0, 1e6, 87.9056)
    ndot_z_300_g1 = se_to_ndot(S_g1[2], 1e6, 87.9056)
    gmax_65 = np.sqrt(4.0 / ndot_z_65_g1)
    gmax_300 = np.sqrt(4.0 / ndot_z_300_g1)
    print(f"    -> Max central split-ITO gap for ndot_z <= 4 q/s (88Sr+, 1MHz): g_max(6.5K)={gmax_65:.2f} um, g_max(300K)={gmax_300:.2f} um.")

    # 5b. Revised Niffenegger et al. (2001.05052) parametric & illustrative audit (Reviewer Point 1)
    # Published in arXiv:2001.05052: 88Sr+, h=55um, t_ox=10um PECVD SiO2 (5+5um), four 20x20um^2 apertures,
    # d_ITO=20nm, f_y=1.4MHz, T=7.0K (Methods: "cool-down from room temperature to 7 K"), meas=640+/-200 q/s.
    # NOT published in arXiv:2001.05052: ITO sheet resistance R_sq, electrode gap widths g, gap positions (x_in, x_out),
    # and PECVD SiO2 loss tangent tan(delta). All four are scanned parametrically below!
    h_niff, t_ox_niff, f_niff, T_niff, m_sr = 55e-6, 10e-6, 1.4e6, 7.0, 87.9056
    a_niff = 20e-6 / np.sqrt(np.pi)
    S_niff_meas = ndot_to_se(640.0, f_niff, m_sr)
    print(f"\n  5b. Niffenegger et al. (2001.05052) Parametric & Illustrative Audit")
    print(f"      Published: 88Sr+, h=55um, t_ox=10um PECVD SiO2, four 20x20um^2 apertures (a_eff={a_niff*1e6:.2f}um),")
    print(f"      d_ITO=20nm, T=7.0K, f_y=1.4MHz, ndot_y(meas)=640+/-200 q/s (S_E={S_niff_meas:.2e} V^2 m^-2 Hz^-1).")
    print("      Unstated in 2001.05052 text (scanned parametrically): R_sq, gap positions (x_in, x_out), gap width g, PECVD tan(delta).")
    print("      (i) ITO Johnson-Nyquist sensitivity to unstated R_sq at T=7.0K (6.5K values = 0.929x):")
    for R_sq_n in [83.0, 300.0, 500.0, 1000.0, 3000.0]:
        sp_d, sz_d = SE_ito_disk_jn(h_niff, a_niff, T_niff, R_sq_n)
        sp_off = SE_ito_disk_jn_offcenter_par(h_niff, a_niff, T_niff, R_sq_n, u0=0.5)
        sp_inf = KB * T_niff * R_sq_n / (4.0 * np.pi * (h_niff**2))
        print(f"        R_sq={R_sq_n:4.0f} Ohm/sq (rho@20nm={R_sq_n*20e-9:.2e} Ohm*m): "
              f"disk_par={se_to_ndot(sp_d,f_niff,m_sr):.5f}, disk_off_peak={se_to_ndot(sp_off,f_niff,m_sr):.4f}, "
              f"disk_perp={se_to_ndot(sz_d,f_niff,m_sr):.4f}, inf_par={se_to_ndot(sp_inf,f_niff,m_sr):6.2f} q/s")
    R_inf_640 = S_niff_meas * 4.0 * np.pi * (h_niff**2) / (KB * T_niff)
    dPhi_dy_max = 1.5 * 0.5 / (1.25**2.5) * (a_niff**2) / (h_niff**3)
    Rc_ax_640 = S_niff_meas / (4.0 * KB * T_niff * (dPhi_dy_max**2))
    print(f"        -> Reaching 640 q/s axial thermally at 7.0K requires infinite-sheet R_sq={R_inf_640:.0f} Ohm/sq or contact R_c={Rc_ax_640:.2e} Ohm.")

    print("      (ii) Illustrative 4-gap dielectric-loss scan vs inner gap position x_in (g=5um, w_RF=60um -> x_out=x_in+65um):")
    print("           [T=7.0K (and T=6.5K in brackets) at fused-silica tand=1.3e-3; PECVD tand=1e-2 is 7.69x]:")
    ndot_y_xin55_7K = None
    ndot_y_xin50_65K = None
    for x_in in [20.0, 25.0, 35.0, 45.0, 50.0, 55.0, 65.0, 75.0]:
        g_um = 5.0
        x_out = x_in + g_um + 60.0
        slits_m = [(-(x_out + g_um) * 1e-6, -x_out * 1e-6), (-(x_in + g_um) * 1e-6, -x_in * 1e-6),
                   (x_in * 1e-6, (x_in + g_um) * 1e-6), (x_out * 1e-6, (x_out + g_um) * 1e-6)]
        S7 = solve_3d_slit_tfsf(h_niff, slits_m, t_ox_niff, f_hz=f_niff, T=T_niff)
        ny7, nz7 = se_to_ndot(S7[1], f_niff, m_sr), se_to_ndot(S7[2], f_niff, m_sr)
        ny65 = ny7 * (6.5 / 7.0)
        if x_in == 55.0:
            ndot_y_xin55_7K = ny7
        if x_in == 50.0:
            ndot_y_xin50_65K = ny65
        print(f"        x_in={x_in:4.0f}um, x_out={x_out:5.0f}um, g=5um | y(ax)={ny7:5.2f} [{ny65:5.2f}] q/s, z={nz7:5.2f} q/s | y@tand=1e-2: {ny7*1e-2/1.3e-3:5.1f} q/s")
    assert ndot_y_xin55_7K < 5.0 and ndot_y_xin50_65K < 5.0, "Moving 5um gaps outward must drop axial rate < 5 q/s!"

    print("      (iii) Illustrative 4-gap width scan g in {3, 5, 10} um at 3 representative layouts (T=7.0K [6.5K]):")
    for lbl, x_in, x_out in [("Close-in (prior layout)", 25.0, 115.0),
                             ("Intermediate", 40.0, 100.0),
                             ("Wide-center", 55.0, 120.0)]:
        for g_um in [3.0, 5.0, 10.0]:
            slits_m = [(-(x_out + g_um) * 1e-6, -x_out * 1e-6), (-(x_in + g_um) * 1e-6, -x_in * 1e-6),
                       (x_in * 1e-6, (x_in + g_um) * 1e-6), (x_out * 1e-6, (x_out + g_um) * 1e-6)]
            S7 = solve_3d_slit_tfsf(h_niff, slits_m, t_ox_niff, f_hz=f_niff, T=T_niff)
            ny7, nz7 = se_to_ndot(S7[1], f_niff, m_sr), se_to_ndot(S7[2], f_niff, m_sr)
            ny65 = ny7 * (6.5 / 7.0)
            print(f"        {lbl:23s} (x_in={x_in:2.0f}, x_out={x_out:3.0f}, g={g_um:4.1f}um): "
                  f"y={ny7:5.2f} [{ny65:5.2f}], z={nz7:6.2f} q/s (tand=1.3e-3) | y@tand=5e-3..1e-2: {ny7*5e-3/1.3e-3:5.1f}..{ny7*1e-2/1.3e-3:5.1f} q/s")

    # Verify inner-pair dominance at x_in=40, x_out=100, g=5um
    S_in40 = solve_3d_slit_tfsf(h_niff, [(-45e-6, -40e-6), (40e-6, 45e-6)], t_ox_niff, f_hz=f_niff, T=T_niff)
    S_all40 = solve_3d_slit_tfsf(h_niff, [(-105e-6, -100e-6), (-45e-6, -40e-6), (40e-6, 45e-6), (100e-6, 105e-6)],
                                 t_ox_niff, f_hz=f_niff, T=T_niff)
    inner_frac = S_in40[1] / S_all40[1]
    assert inner_frac > 0.94
    print(f"      [PASS] Inner-pair gaps account for {inner_frac*100:.1f}% of total 4-gap axial noise (at x_in=40, x_out=100um, g=5um),")
    print(f"             matching R_gap^-7 = (x_gap^2 + h^2)^(-7/2) scaling and dropping below 5 q/s for x_in >= 50-55um.")

    # ------------------------------------------------------------------------
    # 6. Photocharging, RC Relaxation, RF Phase Shift & Charged-Gap Fringing
    # ------------------------------------------------------------------------
    print("\n[6] PHOTOCHARGING SCREENING, RC/RF PHASE LAG & CHARGED-GAP FRINGING")
    a_t, h_t, R_t, I_t = 15e-6, 50e-6, 115.0, 1e-7
    Vmax_t, Ez_an = photocharging_stray_Ez(a_t, h_t, R_t, I_t)
    Ez_quad, _ = quad(lambda r: Vmax_t * (1.0 - (r / a_t)**2) * (2.0 * h_t**2 - r**2) * r / ((r**2 + h_t**2)**2.5),
                      0.0, a_t, epsrel=1e-13)
    assert abs(Ez_an - Ez_quad) / Ez_quad < 1e-12
    print(f"  [PASS] Closed-form photocharging Ez verified vs quadrature (rel err={abs(Ez_an-Ez_quad)/Ez_quad:.2e}).")
    for a_um, h_um, R_sq in [(15.0, 50.0, 115.0), (15.0, 50.0, 700.0), (15.0, 50.0, 1e3), (15.0, 50.0, 1e4), (45.1, 100.0, 2e6)]:
        Vm, Ez = photocharging_stray_Ez(a_um * 1e-6, h_um * 1e-6, R_sq, 1e-7)
        tau, dphi16 = rc_and_rf_phase(a_um * 1e-6, 10e-6, R_sq, f_rf=16e6)
        _, dphi50 = rc_and_rf_phase(a_um * 1e-6, 10e-6, R_sq, f_rf=50e6)
        print(f"    a={a_um:4.1f}um, h={h_um:5.1f}um, R_sq={R_sq:7.1e}: Vmax(100nA)={Vm:.2e}V, Ez={Ez:.2e}V/m | tau_RC={tau:.2e}s, dphi(16/50MHz)={dphi16:.2e}/{dphi50:.2e} rad")

    Vb, Ezb = solve_charged_aperture_Ez(50e-6, 15e-6, 10e-6, a_ito=0.0, sigma_e_per_um2=10.0)
    print("  Charged aperture (sigma=10 e/um^2, Bruff 2025; h=50um, a=15um, t_ox=10um):")
    print(f"    Bare aperture : V_max={Vb:.3f} V, Ez={Ezb:.2f} V/m")
    for gap_um in [0.5, 1.0, 2.0, 5.0]:
        Vg, Ezg = solve_charged_aperture_Ez(50e-6, 15e-6, 10e-6, a_ito=(15.0 - gap_um) * 1e-6, sigma_e_per_um2=10.0)
        print(f"    Annular gap={gap_um:3.1f}um: V_max={Vg:.4f} V, Ez={Ezg:.3f} V/m ({20*np.log10(Ezb/Ezg):.1f} dB suppression)")

    # ------------------------------------------------------------------------
    # 7. Matched-Aperture Differential Heating Delta_ndot & Attribution Bounds
    # ------------------------------------------------------------------------
    print("\n[7] MATCHED-APERTURE DIFFERENTIAL (ITO vs BARE SiO2, a=15um, R_sq=115 Ohm/sq, t_ox=10um, 1MHz)")
    print("  Species: 40Ca+ (and 171Yb+ = 0.234x, 88Sr+ = 0.455x, 137Ba+ = 0.292x)")
    for h_um in [30, 50, 100]:
        sp_b300, sz_b300 = bare_ap_cache[(h_um, 15.0)]
        for T_k in [300.0, 6.5]:
            sp_b, sz_b = sp_b300 * (T_k / 300.0), sz_b300 * (T_k / 300.0)
            sp_j, sz_j = SE_ito_disk_jn(h_um * 1e-6, 15e-6, T_k, 115.0)
            R_brk_p = 115.0 * (sp_b / sp_j)
            R_brk_z = 115.0 * (sz_b / sz_j)
            print(f"    h={h_um:3d}um, T={T_k:5.1f}K | Bare(p,z)=({se_to_ndot(sp_b,1e6,40.0):8.1f}, {se_to_ndot(sz_b,1e6,40.0):9.1f}) | "
                  f"ITO-JN(p,z)=({se_to_ndot(sp_j,1e6,40.0):5.3f}, {se_to_ndot(sz_j,1e6,40.0):6.2f}) | "
                  f"R_brk(p,z)=({R_brk_p:.1e}, {R_brk_z:.1e}) Ohm/sq")
    print("  Secular-frequency spectrum (h=50um, a=15um, T=6.5K, 40Ca+, R_sq=115 Ohm/sq):")
    sp50_65, sz50_65 = bare_ap_cache[(50, 15.0)][0] * (6.5 / 300.0), bare_ap_cache[(50, 15.0)][1] * (6.5 / 300.0)
    spj50_65, szj50_65 = SE_ito_disk_jn(50e-6, 15e-6, 6.5, 115.0)
    for f_mhz in [0.5, 1.0, 2.0, 5.0]:
        f_hz = f_mhz * 1e6
        sb_p, sb_z = sp50_65 / f_mhz, sz50_65 / f_mhz
        print(f"    f={f_mhz:3.1f}MHz | Bare S_z={sb_z:.2e} ({se_to_ndot(sb_z,f_hz,40.0):7.1f} q/s) | "
              f"ITO-JN S_z={szj50_65:.2e} ({se_to_ndot(szj50_65,f_hz,40.0):5.2f} q/s) | "
              f"Net Delta_ndot_z={se_to_ndot(szj50_65-sb_z,f_hz,40.0):+8.1f} q/s | R_brk_z={115.0*sb_z/szj50_65:.1e} Ohm/sq")

    # ------------------------------------------------------------------------
    # 8. Coupled Pareto Feasibility Window Matrix Across Ion Species & Budgets
    # ------------------------------------------------------------------------
    print("\n[8] COUPLED PARETO FEASIBILITY WINDOWS (ALL 4 BUDGETS SIMULTANEOUSLY)")
    print("  Budgets: T >= 80% at ALL species wavelengths; ndot_perp <= 4 q/s (eps_h<=1e-4, tau_g=50us, 1MHz);")
    print("           dphi_RF(16MHz) <= 1e-3 rad; Ez_photo(100nA) <= 1 V/m. Aperture a=15um, t_ox=10um.")
    print("  Max allowed R_sq (Ohm/sq) from ITO Johnson-Nyquist budget (ndot_perp <= 4 q/s):")
    for h_um in [30, 50, 100]:
        Fz, _ = F_jn_disk_closed(15.0 / h_um)
        for T_k in [300.0, 6.5]:
            row_str = f"    h={h_um:3d}um, T={T_k:5.1f}K | "
            parts = []
            for sp_name in ["Ca40", "Sr88", "Ba137", "Yb171"]:
                S_lim4 = ndot_to_se(4.0, 1e6, SPECIES[sp_name]["mass"])
                R_max_disk = S_lim4 * 2.0 * np.pi * ((h_um * 1e-6)**2) / (KB * T_k * Fz)
                R_max_inf = S_lim4 * 2.0 * np.pi * ((h_um * 1e-6)**2) / (KB * T_k)
                parts.append(f"{sp_name}:disk<={R_max_disk:7.1f} (inf<={R_max_inf:5.1f})")
            print(row_str + " | ".join(parts))

    print("\n  Optical + Electrical Joint Feasibility Summary (h=50um, a=15um, 1MHz, T_min>=80%):")
    ne_grid = np.geomspace(1.0e20, 1.3e21, 50)
    d_grid = np.geomspace(15.0, 120.0, 45)
    for fclass, mu_val in [("annealed", 38.9), ("ibs_lowT", 29.7)]:
        print(f"  -- Film class: {fclass} (mu={mu_val} cm^2/Vs) --")
        for sp_name in ["Yb171", "Ca40", "Sr88", "Ba137", "Be9"]:
            lams = SPECIES[sp_name]["lams"]
            mass = SPECIES[sp_name]["mass"]
            S_lim4 = ndot_to_se(4.0, 1e6, mass)
            Fz50, _ = F_jn_disk_closed(15.0 / 50.0)
            R_cap_300_disk = min(1e4, S_lim4 * 2.0 * np.pi * (50e-6**2) / (KB * 300.0 * Fz50))
            R_cap_65_disk  = min(1e4, S_lim4 * 2.0 * np.pi * (50e-6**2) / (KB * 6.5 * Fz50))
            R_cap_300_inf  = S_lim4 * 2.0 * np.pi * (50e-6**2) / (KB * 300.0)
            R_cap_65_inf   = S_lim4 * 2.0 * np.pi * (50e-6**2) / (KB * 6.5)
            tags = [("300K-disk", R_cap_300_disk), ("6.5K-disk", R_cap_65_disk),
                    ("6.5K-full", R_cap_65_inf), ("300K-full", R_cap_300_inf)]
            for tag, R_cap in tags:
                best_ar, best_b = 0.0, 0.0
                R_win_ar, d_win_ar = [], []
                for ne in ne_grid:
                    nk, rho = ito_nk_dl2(lams, ne, mu_val, fclass)
                    for d_nm in d_grid:
                        R_sq = rho / (d_nm * 1e-9)
                        if R_sq > R_cap:
                            continue
                        Tb, _, _, Tm = tmm_ito(lams, d_nm, nk)
                        tmin_ar, tmin_b = float(np.min(Tm)), float(np.min(Tb))
                        if tmin_ar > best_ar:
                            best_ar = tmin_ar
                        if tmin_b > best_b:
                            best_b = tmin_b
                        if tmin_ar >= 0.80:
                            R_win_ar.append(R_sq)
                            d_win_ar.append(d_nm)
                if tag == "300K-full" and sp_name not in ["Ca40", "Yb171"]:
                    continue
                if R_win_ar:
                    print(f"    {sp_name:5s} [{tag:9s}, R<={R_cap:6.1f}]: PASS (max T_AR={best_ar*100:5.1f}%, max T_bare={best_b*100:5.1f}%; "
                          f"viable d=[{min(d_win_ar):.0f},{max(d_win_ar):.0f}]nm, R=[{min(R_win_ar):.1f},{max(R_win_ar):.1f}] Ohm/sq)")
                else:
                    print(f"    {sp_name:5s} [{tag:9s}, R<={R_cap:6.1f}]: FAIL (best T_AR={best_ar*100:5.1f}% in d=[15,120]nm, ne=[1e20,1.3e21])")

    print(f"\nALL ASSERTIONS PASSED. Total runtime: {time.time() - t0:.2f} s")


if __name__ == "__main__":
    main()
