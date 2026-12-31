#!/usr/bin/env python3
"""
Self-contained verification suite for PC-006632 (Revision Round 2):
  "Experimental observation of rotational vacuum friction on a levitated nanorotor near a surface"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no external data files).
Reproduces every published baseline benchmark, analytical theorem, exact two-sided integrated
damping inversion window (gamma_min, gamma_max), microscopic lattice-dynamics Coriolis analysis
of amorphous/crystalline SiO2 vs Class-I binary crystals (3C-SiC, GaAs), retarded 2x2 Floquet-MS
calculation, scoped T=0 audit (including Rosenbaum et al. 1980 sub-Mott Si:P conductivities),
radiative steady state, stability/finite-size check, and experimental SNR/background budget
reported in SOLUTION.md and CHANGES.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.special import dawsn
from scipy.optimize import brentq, minimize, minimize_scalar

# Physical constants (CODATA 2018 / SI)
HBAR = 1.054571817e-34      # J s
KB = 1.380649e-23           # J / K
C = 2.99792458e8            # m / s
EPS0 = 8.8541878128e-12     # F / m
MU0 = 4.0e-7 * np.pi        # N / A^2
EV = 1.602176634e-19        # J
QE = 1.602176634e-19        # C
SIGMA_SB = 5.670374419e-8   # W / (m^2 K^4)
AMU = 1.66053906660e-27     # kg
TORR_TO_PA = 133.322368421  # Pa / Torr
CM1_TO_RAD = 2.0 * np.pi * C * 100.0
RAD_TO_MEV = HBAR / EV * 1.0e3

# 3C-SiC Reststrahlen optical phonon parameters (Palik / Spitzer / Zhao 2012 / Ahn 2020)
EPS_INF_SIC = 6.7
WT_SIC = 98.3e-3 * EV / HBAR   # 1.49345e14 rad/s (793 cm^-1)
WL_SIC = 120.0e-3 * EV / HBAR  # 1.82313e14 rad/s (969 cm^-1)
GAM_SIC = 0.59e-3 * EV / HBAR  # 8.9637e11 rad/s  (4.76 cm^-1)
S_SIC = EPS_INF_SIC * (WL_SIC**2 - WT_SIC**2)

# Single-crystal zincblende GaAs Reststrahlen single-Lorentzian fits to measured T-dependent
# optical constants of D. Franta et al., J. Appl. Phys. 139, 175704 (2026) (refractiveindex.info)
GAAS_LOR_PARAMS = {
    300: (10.8789, 268.089, 292.119, 2.539),
    370: (10.9715, 266.923, 290.848, 2.637),
    440: (11.0680, 265.734, 289.556, 2.739),
}

# Compact 34-point Reststrahlen tabulated (n, k) from Franta et al. (2026) across 220-340 cm^-1
# (reproduces full 6346-point tabulated datasets to ~1% on integrated torques)
GAAS_FRANTA_ETA = np.array([
    220.0, 235.0, 245.0, 252.0, 257.0, 260.0, 262.5, 264.5, 265.7, 266.8,
    267.8, 268.5, 269.3, 270.5, 272.0, 274.5, 277.5, 281.0, 284.0, 286.5,
    288.0, 289.0, 289.7, 290.3, 291.0, 291.8, 292.8, 294.2, 296.0, 299.0,
    304.0, 312.0, 325.0, 340.0,
], dtype=float)

GAAS_FRANTA_NK = {
    300: [
        (4.10307, 0.01133), (4.39328, 0.01661), (4.78037, 0.02244), (5.31002, 0.08226),
        (5.96201, 0.20340), (6.66106, 0.33119), (7.66474, 0.65944), (9.05596, 1.32711),
        (10.29182, 2.37158), (11.81537, 4.55636), (11.45287, 8.80227), (8.73644, 11.14723),
        (5.11684, 11.24763), (2.39983, 9.22144), (1.22771, 7.32423), (0.63019, 5.38490),
        (0.40134, 4.05509), (0.30320, 3.00329), (0.26302, 2.29641), (0.25488, 1.74658),
        (0.26751, 1.41090), (0.28840, 1.17289), (0.31487, 0.99307), (0.35361, 0.82654),
        (0.43735, 0.61953), (0.60646, 0.40977), (0.85373, 0.26205), (1.12994, 0.17523),
        (1.38746, 0.12494), (1.68872, 0.08370), (2.01931, 0.06299), (2.30274, 0.05334),
        (2.57869, 0.02575), (2.75477, 0.01204),
    ],
    370: [
        (4.13645, 0.01436), (4.44362, 0.02149), (4.86747, 0.03239), (5.44925, 0.11449),
        (6.20589, 0.25324), (7.09110, 0.47410), (8.35680, 0.99978), (10.20194, 2.36247),
        (11.80421, 4.81942), (10.77107, 9.36537), (6.56047, 11.27934), (4.06444, 10.54828),
        (2.54312, 9.22742), (1.48198, 7.68642), (0.88404, 6.28418), (0.54330, 4.79810),
        (0.37600, 3.66289), (0.30844, 2.70611), (0.29335, 2.02811), (0.31282, 1.48508),
        (0.35117, 1.13849), (0.40800, 0.88369), (0.48214, 0.69426), (0.58271, 0.53973),
        (0.73440, 0.39977), (0.90977, 0.29867), (1.09993, 0.22602), (1.31279, 0.16976),
        (1.52449, 0.12864), (1.78795, 0.09188), (2.08312, 0.07854), (2.33859, 0.05843),
        (2.60214, 0.02995), (2.77259, 0.01284),
    ],
    440: [
        (4.17189, 0.01769), (4.49793, 0.02651), (4.96368, 0.04631), (5.60543, 0.15083),
        (6.51907, 0.32660), (7.60252, 0.71199), (9.31390, 1.65787), (11.67344, 4.85640),
        (10.32372, 9.55220), (5.85029, 10.99276), (3.12333, 9.65617), (2.20777, 8.64005),
        (1.56826, 7.69379), (1.01972, 6.55101), (0.70629, 5.48707), (0.48406, 4.30009),
        (0.36476, 3.30310), (0.32850, 2.41829), (0.34223, 1.76535), (0.39589, 1.22009),
        (0.48663, 0.85801), (0.61719, 0.61328), (0.74819, 0.47181), (0.86952, 0.38348),
        (1.00445, 0.31180), (1.14268, 0.25588), (1.29189, 0.20887), (1.46546, 0.16615),
        (1.64633, 0.13135), (1.88016, 0.10129), (2.13999, 0.09403), (2.37478, 0.06236),
        (2.62571, 0.03361), (2.79161, 0.01342),
    ],
}

_GAAS_CS = {}
for _T, _nk in GAAS_FRANTA_NK.items():
    _arr = np.array(_nk, dtype=float)
    _eps = (_arr[:, 0] + 1j * _arr[:, 1])**2
    _w = GAAS_FRANTA_ETA * CM1_TO_RAD
    _GAAS_CS[_T] = (CubicSpline(_w, np.real(_eps)), CubicSpline(_w, np.imag(_eps)))


def eps_gaas_tab(w, T=300):
    """Tabulated Franta et al. (2026) GaAs permittivity across 220-340 cm^-1."""
    cs_re, cs_im = _GAAS_CS[T]
    return cs_re(w) + 1j * np.maximum(cs_im(w), 0.0)


def eps_gaas_lor(w, T=300):
    """Single-Lorentzian fit to Franta et al. (2026) GaAs at T in {300, 370, 440} K."""
    einf, wt_c, wl_c, gam_c = GAAS_LOR_PARAMS[T]
    wt = wt_c * CM1_TO_RAD
    wl = wl_c * CM1_TO_RAD
    gam = gam_c * CM1_TO_RAD
    S = einf * (wl**2 - wt**2)
    return einf + S / (wt**2 - w**2 - 1j * gam * w)


# =============================================================================
# SHARED ELECTRODYNAMICS & STATISTICAL MECHANICS UTILITIES
# =============================================================================
def depol_prolate(aspect):
    """Exact depolarization factors (L_long, L_short) for a prolate ellipsoid of aspect ratio a_L/a_S."""
    if abs(aspect - 1.0) < 1e-12:
        return 1.0 / 3.0, 1.0 / 3.0
    e = np.sqrt(1.0 - 1.0 / (aspect**2))
    L_long = (1.0 - e**2) / (2.0 * e**3) * (np.log((1.0 + e) / (1.0 - e)) - 2.0 * e)
    L_short = 0.5 * (1.0 - L_long)
    return L_long, L_short


def bose_safe(w, T):
    """Bose-Einstein occupation n(w, T) supporting positive, negative, and zero frequencies."""
    w = np.asarray(w, dtype=float)
    if T <= 0.0:
        return np.where(w < 0.0, -1.0, 0.0)
    x = HBAR * w / (KB * T)
    out = np.empty_like(x)
    small = np.abs(x) < 1e-6
    pos = x > 500.0
    neg = x < -500.0
    mid = ~(small | pos | neg)
    out[small] = 1.0 / x[small] - 0.5 + x[small] / 12.0
    out[pos] = 0.0
    out[neg] = -1.0
    out[mid] = 1.0 / np.expm1(x[mid])
    return out


def eps_sic_rest(w):
    """Rest-frame 3C-SiC dielectric permittivity."""
    return EPS_INF_SIC + S_SIC / (WT_SIC**2 - w**2 - 1j * GAM_SIC * w)


def eps_lorentz_rot(wp, Omega, eps_inf, wT, wL, gam, coriolis=True):
    """Rotating-frame circular bulk permittivities (eps_--, eps_++) for a Class-I single-Lorentz crystal."""
    S = eps_inf * (wL**2 - wT**2)
    if coriolis:
        e_mm = eps_inf + S / (wT**2 - (wp + Omega)**2 - 1j * gam * wp)
        e_pp = eps_inf + S / (wT**2 - (wp - Omega)**2 - 1j * gam * wp)
    else:
        e0 = eps_inf + S / (wT**2 - wp**2 - 1j * gam * wp)
        e_mm = e0
        e_pp = e0
    return e_mm, e_pp


def eps_sio2_kitamura(w):
    """
    Kitamura, Pilon, Jonasz (Appl. Opt. 46, 8118, 2007) 8-Gaussian Kramers-Kronig fit to
    Popova, Tolstykh, Vorobev (Opt. Spectrosc. 33, 444, 1972) amorphous SiO2 (7-50 um).
    Satisfies eps(-w) = eps^*(w) identically for real w.
    """
    eta = w / CM1_TO_RAD
    eps_inf = 2.1232
    alpha_k = [3.7998, 0.46089, 1.2520, 7.8147, 1.0313, 5.3757, 6.3305, 1.2948]
    eta0_k = [1089.7, 1187.7, 797.78, 1058.2, 446.13, 443.00, 465.80, 1026.7]
    sig_k = [31.454, 100.46, 91.601, 63.153, 275.111, 45.220, 22.680, 232.14]
    eps = np.full_like(eta, eps_inf, dtype=np.complex128)
    s2 = 2.0 * np.sqrt(np.log(2.0))
    for a_i, e0, s_i in zip(alpha_k, eta0_k, sig_k):
        gc = (a_i * np.exp(-4.0 * np.log(2.0) * ((eta - e0) / s_i)**2)
              - a_i * np.exp(-4.0 * np.log(2.0) * ((eta + e0) / s_i)**2))
        gckkg = (2.0 * a_i / np.sqrt(np.pi)) * (
            dawsn(s2 * (eta + e0) / s_i) - dawsn(s2 * (eta - e0) / s_i)
        )
        eps += gckkg + 1j * gc
    return eps


def alpha_circ_2x2(e_mm, e_pp, V, Lx, Ly):
    """
    Exact 2x2 rotating-frame circular polarizability tensor alpha'_circ(w') in Gaussian units
    for an ellipsoid with in-plane depolarization factors (Lx, Ly). Basis order: (-, +).
    """
    Lbar = 0.5 * (Lx + Ly)
    dL = 0.5 * (Lx - Ly)
    cm = e_mm - 1.0
    cp = e_pp - 1.0
    M00 = 1.0 + Lbar * cm
    M01 = dL * cp
    M10 = dL * cm
    M11 = 1.0 + Lbar * cp
    det = M00 * M11 - M01 * M10
    fac = V / (4.0 * np.pi * det)
    A = np.empty(cm.shape + (2, 2), dtype=np.complex128)
    A[..., 0, 0] = fac * cm * M11
    A[..., 0, 1] = -fac * cm * M01
    A[..., 1, 0] = -fac * cp * M10
    A[..., 1, 1] = fac * cp * M00
    return A


def G_retarded_planar(w_arr, eps_sub_arr, d, include_vac=True):
    """
    Full retarded Weyl-Fresnel reflected electric Green's tensor components (G_par, G_zz)
    in Gaussian units for w_arr > 0 at distance d above a nonmagnetic planar half-space.
    """
    k0 = w_arr / C
    th, w_th = np.polynomial.legendre.leggauss(24)
    th = 0.25 * np.pi * (th + 1.0)
    w_th = 0.25 * np.pi * w_th
    sth = np.sin(th)[None, :]
    cth = np.cos(th)[None, :]
    eps = eps_sub_arr[:, None]
    k0_2d = k0[:, None]
    kzs = np.sqrt(eps - sth**2 + 0j)
    kzs = np.where(np.imag(kzs) < 0.0, -kzs, kzs)
    rs_p = (cth - kzs) / (cth + kzs)
    rp_p = (eps * cth - kzs) / (eps * cth + kzs)
    ph = np.exp(2j * k0_2d * d * cth)
    Gpar_p = 0.5j * (k0**3) * np.sum(w_th[None, :] * sth * (rs_p - (cth**2) * rp_p) * ph, axis=1)
    Gzz_p = 1.0j * (k0**3) * np.sum(w_th[None, :] * (sth**3) * rp_p * ph, axis=1)

    t_nodes, t_weights = [], []
    for a_i, b_i, npts in [(0.0, 0.2, 16), (0.2, 2.0, 24), (2.0, 10.0, 24), (10.0, 42.0, 16)]:
        xi, wi = np.polynomial.legendre.leggauss(npts)
        t_nodes.append(0.5 * (b_i - a_i) * xi + 0.5 * (b_i + a_i))
        t_weights.append(0.5 * (b_i - a_i) * wi)
    t = np.concatenate(t_nodes)[None, :]
    wt = np.concatenate(t_weights)[None, :]
    kap = t / (2.0 * d)
    kp2 = k0_2d**2 + kap**2
    gs = np.sqrt(kp2 - eps * (k0_2d**2) + 0j)
    gs = np.where(np.real(gs) < 0.0, -gs, gs)
    rs_e = (kap - gs) / (kap + gs)
    rp_e = (eps * kap - gs) / (eps * kap + gs)
    et = np.exp(-t)
    Gpar_e = 0.5 / (2.0 * d) * np.sum(wt * et * ((k0_2d**2) * rs_e + (kap**2) * rp_e), axis=1)
    Gzz_e = 1.0 / (2.0 * d) * np.sum(wt * et * kp2 * rp_e, axis=1)

    Gpar = Gpar_p + Gpar_e
    Gzz = Gzz_p + Gzz_e
    if include_vac:
        G0 = (2.0j / 3.0) * (k0**3)
        Gpar = Gpar + G0
        Gzz = Gzz + G0
    return Gpar, Gzz


def G_em_retarded_lowfreq(w, eps_sub, d):
    """Full retarded electric (G_par^E) and magnetic (G_par^H) Green's functions at low GHz-THz frequencies."""
    k0 = w / C
    t_nodes, t_weights = [], []
    for a_i, b_i, npts in [(0.0, 1e-3, 16), (1e-3, 0.05, 24), (0.05, 0.5, 24), (0.5, 4.0, 32), (4.0, 25.0, 24)]:
        xi, wi = np.polynomial.legendre.leggauss(npts)
        t_nodes.append(0.5 * (b_i - a_i) * xi + 0.5 * (b_i + a_i))
        t_weights.append(0.5 * (b_i - a_i) * wi)
    t = np.concatenate(t_nodes)[None, :]
    wt = np.concatenate(t_weights)[None, :]
    kap = t / (2.0 * d)
    k0_2d = k0[:, None]
    eps = eps_sub[:, None]
    kp2 = k0_2d**2 + kap**2
    gs = np.sqrt(kp2 - eps * (k0_2d**2) + 0j)
    gs = np.where(np.real(gs) < 0.0, -gs, gs)
    rs_e = (kap - gs) / (kap + gs)
    rp_e = (eps * kap - gs) / (eps * kap + gs)
    et = np.exp(-t)
    Ge = 0.5 / (2.0 * d) * np.sum(wt * et * ((k0_2d**2) * rs_e + (kap**2) * rp_e), axis=1)
    Gh = 0.5 / (2.0 * d) * np.sum(wt * et * ((k0_2d**2) * rp_e + (kap**2) * rs_e), axis=1)
    G0 = (2.0j / 3.0) * (k0**3)
    return Ge + G0, Gh + G0


def exact_2x2_spectral(wp, Omega, A, Gp, Gm, T1, T0, multiscat=True):
    """Exact 2x2 rotating-frame Floquet-Maxwell spectral densities: dM/dw', dQ_rot/dw', dQ_sub/dw', dS_tot/dw'."""
    N = wp.shape[0]
    G = np.zeros((N, 2, 2), dtype=np.complex128)
    G[:, 0, 0] = Gp
    G[:, 1, 1] = Gm
    A_dag = np.conj(np.swapaxes(A, -1, -2))
    A_A = (A - A_dag) / (2.0j)
    I2 = np.broadcast_to(np.eye(2, dtype=np.complex128), (N, 2, 2))
    if multiscat:
        M = np.linalg.inv(I2 - A @ G)
        M_tilde = np.linalg.inv(I2 - G @ A)
        A_tilde = M @ A
    else:
        M = I2
        M_tilde = I2
        A_tilde = A
    M_dag = np.conj(np.swapaxes(M, -1, -2))
    A_tilde_dag = np.conj(np.swapaxes(A_tilde, -1, -2))

    n1h = bose_safe(wp, T1) + 0.5
    n0ph = bose_safe(wp + Omega, T0) + 0.5
    n0mh = bose_safe(wp - Omega, T0) + 0.5
    N0_GA = np.zeros((N, 2, 2), dtype=np.complex128)
    N0_GA[:, 0, 0] = n0ph * np.imag(Gp)
    N0_GA[:, 1, 1] = n0mh * np.imag(Gm)

    Ep = n1h[:, None, None] * (G @ M @ A_A @ M_dag) + (M_tilde @ N0_GA @ A_tilde_dag)
    r0 = np.imag(Ep[:, 0, 0]) / np.pi
    r1 = np.imag(Ep[:, 1, 1]) / np.pi
    dM = -HBAR * (r0 - r1)
    dQ_rot = HBAR * wp * (r0 + r1)
    dQ_sub = HBAR * ((wp + Omega) * r0 + (wp - Omega) * r1)
    dS = (dQ_sub / T0 - dQ_rot / T1) if (T1 > 0.0 and T0 > 0.0) else np.zeros_like(wp)
    return dM, dQ_rot, dQ_sub, dS


def torque_2x2_pos(wp_pos, Omega, A_pos, Gp_pos, Gm_pos, T1, T0, multiscat=True):
    """Exact 2x2 torque integrated over wp > 0 (factor 2 by Hermitian symmetry for wp_pos >> Omega)."""
    dM, dQr, _, _ = exact_2x2_spectral(wp_pos, Omega, A_pos, Gp_pos, Gm_pos, T1, T0, multiscat=multiscat)
    return 2.0 * np.trapezoid(dM, wp_pos), 2.0 * np.trapezoid(dQr, wp_pos)


def alpha_m_mie_sphere(w, eps_p, a):
    """Exact small-k0 Mie magnetic dipole polarizability alpha_m (Gaussian units) for a sphere of radius a."""
    y = (w * a / C) * np.sqrt(eps_p + 0j)
    out = np.empty_like(y, dtype=np.complex128)
    small = np.abs(y) < 1e-2
    ys = y[small]
    out[small] = 0.5 * (a**3) * (ys**2 / 15.0 + 2.0 * ys**4 / 315.0 + ys**6 / 1575.0)
    yl = y[~small]
    yl_pos = np.where(np.imag(yl) < 0.0, -yl, yl)
    e2iy = np.exp(2j * yl_pos)
    cot_y = 1j * (e2iy + 1.0) / (e2iy - 1.0)
    out[~small] = 0.5 * (a**3) * (3.0 / yl_pos**2 - 1.0 - 3.0 * cot_y / yl_pos)
    return out


# =============================================================================
# MODULE 1: PUBLISHED BASELINE VALIDATIONS
# =============================================================================
def run_module_1():
    print("\n" + "=" * 78)
    print("MODULE 1: PUBLISHED BASELINE VALIDATIONS")
    print("=" * 78)

    # 1A. Zhao et al. (2012) & Manjavacas (2010) graphite sphere (a=5nm, d=30nm, 300K)
    a_g, d_g, rho_g = 5.0e-9, 30.0e-9, 2260.0
    I_g = (8.0 * np.pi / 15.0) * rho_g * (a_g**5)
    sig0_g = 2.1e14
    w_g = np.geomspace(1e9, 5e14, 4000)
    x_g = HBAR * w_g / (KB * 300.0)
    neg_dndw_g = np.where(x_g > 500.0, 0.0, (HBAR / (KB * 300.0)) / (4.0 * np.sinh(0.5 * x_g)**2))
    eps_g = 1.0 + 4.0j * np.pi * sig0_g / w_g
    Im_a_g = (a_g**3) * np.imag((eps_g - 1.0) / (eps_g + 2.0))
    Im_rp_g = np.imag((eps_g - 1.0) / (eps_g + 1.0))
    gamma_s_g = (4.0 * HBAR / np.pi) * np.trapezoid(neg_dndw_g * Im_a_g * 1.5 * Im_rp_g / (2.0 * d_g)**3, w_g) / I_g
    gamma_v_g = (4.0 * HBAR / np.pi) * np.trapezoid(neg_dndw_g * Im_a_g * (2.0 / 3.0) * (w_g / C)**3, w_g) / I_g
    tau_s_g = 1.0 / gamma_s_g
    tau_v_g_days = (1.0 / gamma_v_g) / 86400.0
    tau_s_zhao_ana = 256.0 * rho_g * HBAR * (np.pi**2) * (a_g**2) * (d_g**3) * (sig0_g**2) / (45.0 * (KB * 300.0)**2)
    tau_v_zhao_ana_days = ((HBAR * C)**3 / np.pi * rho_g * (a_g**2) * sig0_g / (KB * 300.0)**4) / 86400.0
    print(f"  [1A] Zhao 2012 / Manjavacas 2010 graphite (a=5nm, d=30nm, 300K, sigma_0=2.1e14 s^-1):")
    print(f"       Numerical:  tau_surface = {tau_s_g:.2f} s, tau_vacuum = {tau_v_g_days:.2f} days")
    print(f"       Analytical: tau_surface = {tau_s_zhao_ana:.2f} s, tau_vacuum = {tau_v_zhao_ana_days:.2f} days")
    assert 22.0 < tau_s_g < 25.0 and 4.4 < tau_v_g_days < 5.2
    assert abs(tau_s_g / tau_s_zhao_ana - 1.0) < 0.03

    def J_drude(r):
        t = np.linspace(1e-6, 1.0 - 1e-6, 2000)
        u1, u2 = r * (1.0 - t), r * t
        f1 = (12.0 * np.pi * u1) / (9.0 * u1**2 + 16.0 * np.pi**2)
        f2 = (8.0 * np.pi * u2) / (4.0 * u2**2 + 16.0 * np.pi**2)
        return r * np.trapezoid(f1 * f2, t)

    opt_J = minimize_scalar(lambda r: -J_drude(r), bounds=(5.0, 60.0), method="bounded")
    opt_J_over_r = minimize_scalar(lambda r: -J_drude(r) / r, bounds=(2.0, 60.0), method="bounded")
    print(f"  [1A] Universal T=0 Drude peak: J_max = {-opt_J.fun:.5f} * sigma_0 at Omega/sigma_0 = {opt_J.x:.4f}")
    print(f"       Fixed-Omega optimum: J/r = {-opt_J_over_r.fun:.5f} at 4*pi*sig_G/Om = {4*np.pi/opt_J_over_r.x:.4f}")
    assert abs(-opt_J.fun - 2.60888) < 2e-3 and abs(opt_J.x - 24.7679) < 2e-2

    # 1B. Ahn et al. (2020) 75nm SiO2 sphere, 1 GHz, 1000 K, axis PAR
    a_ahn, Om_1 = 75.0e-9, 2.0 * np.pi * 1.0e9
    w_sio2 = np.linspace(3.8e13, 2.8e14, 5000)
    eps_s = eps_sio2_kitamura(w_sio2)
    Im_a_s = (a_ahn**3) * np.imag((eps_s - 1.0) / (eps_s + 2.0))
    Im_rp_s = np.imag((eps_s - 1.0) / (eps_s + 1.0))
    Gpar_200, Gzz_200 = G_retarded_planar(w_sio2, eps_s, 200.0e-9, include_vac=False)
    Gpar_300, Gzz_300 = G_retarded_planar(w_sio2, eps_s, 300.0e-9, include_vac=False)
    Gpar_430, Gzz_430 = G_retarded_planar(w_sio2, eps_s, 430.0e-9, include_vac=False)

    def M_ahn_sphere(T, G_avg_im):
        x = HBAR * w_sio2 / (KB * T)
        neg_dn = np.where(x > 500.0, 0.0, (HBAR / (KB * T)) / (4.0 * np.sinh(0.5 * x)**2))
        return -(4.0 * HBAR * Om_1 / np.pi) * np.trapezoid(neg_dn * Im_a_s * G_avg_im, w_sio2)

    M_ahn_qs_200 = M_ahn_sphere(1000.0, 1.5 * Im_rp_s / (2.0 * 200.0e-9)**3)
    M_ahn_ret_200 = M_ahn_sphere(1000.0, 0.5 * (np.imag(Gpar_200) + np.imag(Gzz_200)))
    M_ahn_qs_430 = M_ahn_sphere(1000.0, 1.5 * Im_rp_s / (2.0 * 430.0e-9)**3)
    M_ahn_ret_430 = M_ahn_sphere(1000.0, 0.5 * (np.imag(Gpar_430) + np.imag(Gzz_430)))
    m_air = 28.97 * AMU
    M_air_1e9 = 0.9 * (4.0 / 3.0) * np.sqrt(2.0 * np.pi * m_air / (KB * 300.0)) * (1e-9 * TORR_TO_PA) * (a_ahn**4) * Om_1
    T_cross_200 = brentq(lambda T: abs(M_ahn_sphere(T, 0.5 * (np.imag(Gpar_200) + np.imag(Gzz_200)))) - M_air_1e9, 100.0, 1200.0)
    T_cross_300 = brentq(lambda T: abs(M_ahn_sphere(T, 0.5 * (np.imag(Gpar_300) + np.imag(Gzz_300)))) - M_air_1e9, 100.0, 1200.0)
    print(f"  [1B] Ahn et al. 2020 (75nm SiO2 sphere, 1GHz, 1000K, axis PAR):")
    print(f"       d=200nm: |M_QS|={abs(M_ahn_qs_200):.3e} Nm, |M_ret|={abs(M_ahn_ret_200):.3e} Nm (ret/QS={M_ahn_ret_200/M_ahn_qs_200:.3f})")
    print(f"       d=430nm: |M_QS|={abs(M_ahn_qs_430):.3e} Nm, |M_ret|={abs(M_ahn_ret_430):.3e} Nm (ret/QS={M_ahn_ret_430/M_ahn_qs_430:.3f})")
    print(f"       1e-9 Torr air drag crossovers: {T_cross_200:.0f} K (200nm, pub ~350K), {T_cross_300:.0f} K (300nm, pub ~590K)")
    assert 1.5e-27 < abs(M_ahn_qs_200) < 2.0e-27 and 290.0 < T_cross_200 < 380.0 and 520.0 < T_cross_300 < 640.0

    # 1C. Ju et al. (2023) standing wave stiffness
    k_z_ju = 6.88e-18 * (2.0 * np.pi * 250.0e3)**2
    print(f"  [1C] Ju et al. 2023 standing wave (d=430nm, f_z=250kHz): k_z = {k_z_ju:.3e} N/m")
    assert 1.6e-5 < k_z_ju < 1.8e-5

    # 1D. Xu-Jacob-Li (2021) / 2403.06051 Lorentz-BST causality/stability audit
    eps_inf_bst, wT_bst, wL_bst, gam_bst = 2.9, 5.7e9, 1.3e10, 2.8e8
    S_bst = eps_inf_bst * (wL_bst**2 - wT_bst**2)
    wp_bst = np.sqrt(wT_bst**2 + S_bst / (eps_inf_bst + 2.0))
    ws_bst = np.sqrt(wT_bst**2 + S_bst / (eps_inf_bst + 1.0))
    a_bst, Om_bst = 75.0e-9, 2.0 * np.pi * 3.65e9
    eps_bst_wp = eps_inf_bst + S_bst / (wT_bst**2 - wp_bst**2 - 1j * gam_bst * wp_bst)
    eps_bst_ws = eps_inf_bst + S_bst / (wT_bst**2 - ws_bst**2 - 1j * gam_bst * ws_bst)
    d0_over_a = (3.0 / (4.0 * np.imag(eps_bst_wp) * np.imag(eps_bst_ws)))**(1.0 / 3.0)
    w_b0 = np.linspace(1e6, Om_bst - 1e6, 20000)
    e_p_b = eps_inf_bst + S_bst / (wT_bst**2 - (w_b0 - Om_bst)**2 - 1j * gam_bst * (w_b0 - Om_bst))
    e_s_b = eps_inf_bst + S_bst / (wT_bst**2 - w_b0**2 - 1j * gam_bst * w_b0)
    a_b = (a_bst**3) * (e_p_b - 1.0) / (e_p_b + 2.0)
    G_b = ((e_s_b - 1.0) / (e_s_b + 1.0)) / (2.0 * 200.0e-9)**3
    M_bst_T0_ms = (2.0 * HBAR / np.pi) * np.trapezoid(np.imag(a_b) * np.imag(G_b) / np.abs(1.0 - a_b * G_b)**2, w_b0)
    w_bt = np.linspace(1e7, 2.0 * np.pi * 25.0e9, 40000)
    a_bm = (a_bst**3) * ((eps_inf_bst + S_bst / (wT_bst**2 - (w_bt - Om_bst)**2 - 1j * gam_bst * (w_bt - Om_bst)) - 1.0) /
                         (eps_inf_bst + S_bst / (wT_bst**2 - (w_bt - Om_bst)**2 - 1j * gam_bst * (w_bt - Om_bst)) + 2.0))
    a_bp = (a_bst**3) * ((eps_inf_bst + S_bst / (wT_bst**2 - (w_bt + Om_bst)**2 - 1j * gam_bst * (w_bt + Om_bst)) - 1.0) /
                         (eps_inf_bst + S_bst / (wT_bst**2 - (w_bt + Om_bst)**2 - 1j * gam_bst * (w_bt + Om_bst)) + 2.0))
    e_st = eps_inf_bst + S_bst / (wT_bst**2 - w_bt**2 - 1j * gam_bst * w_bt)
    G_bt = ((e_st - 1.0) / (e_st + 1.0)) / (2.0 * 200.0e-9)**3
    M_bst_300_ms = -(2.0 * HBAR / np.pi) * np.trapezoid(
        (bose_safe(w_bt - Om_bst, 300.0) - bose_safe(w_bt, 300.0)) * np.imag(a_bm) * np.imag(G_bt) / np.abs(1.0 - a_bm * G_bt)**2
        - (bose_safe(w_bt + Om_bst, 300.0) - bose_safe(w_bt, 300.0)) * np.imag(a_bp) * np.imag(G_bt) / np.abs(1.0 - a_bp * G_bt)**2,
        w_bt,
    )
    max_im_pole = np.max(np.imag(np.roots([1.0, 1j * gam_bst, -(wT_bst**2 + 1j * gam_bst * Om_bst)])))
    print(f"  [1D] Xu-Jacob-Li 2021 / 2403.06051 Lorentz-BST (a=75nm, d=200nm, f=3.65GHz):")
    print(f"       f_T={wT_bst/(2*np.pi*1e9):.3f}, f_p={wp_bst/(2*np.pi*1e9):.3f}, f_s={ws_bst/(2*np.pi*1e9):.3f} GHz, d_0/a={d0_over_a:.2f}")
    print(f"       Naive MS: M(T=0)={M_bst_T0_ms:+.3e}, M(300K)={M_bst_300_ms:+.3e} Nm | max Im(w_pole)={max_im_pole:+.3e} rad/s > 0 (UNSTABLE!)")
    assert max_im_pole > 0.0

    # 1E. Khosravi et al. (2024) YIG/Al audit
    a_y, d_y, Om_y = 200.0e-9, 500.0e-9, 2.0 * np.pi * 1.0e9
    wm_y = 2.0 * np.pi * 2.8e6 * 1780.0
    w0_y = Om_y
    dwH_y = 2.0 * np.pi * 2.8e6 * 45.0
    sig_Al = 3.77e7
    w_yp = np.linspace(1e6, 2.0 * np.pi * 15.0e9, 25000)
    w_ya = np.concatenate([-w_yp[::-1], w_yp])
    w_shift = w_ya - Om_y
    alp_y = 0.5 * dwH_y / np.maximum(np.abs(w_shift), 1e6)
    den_y = (w0_y**2 - w_shift**2 * (1.0 + alp_y**2))**2 + 4.0 * (w0_y**2) * (w_shift**2) * (alp_y**2)
    mut_y = 1.0 + (w0_y * wm_y * (w0_y**2 - w_shift**2) + w0_y * wm_y * (w_shift**2) * (alp_y**2)
                   + 1j * alp_y * w_shift * wm_y * (w0_y**2 + (w_shift**2) * (1.0 + alp_y**2))) / den_y
    mug_y = (-2.0 * w0_y * wm_y * (w_shift**2) * alp_y
             + 1j * w_shift * wm_y * (w0_y**2 - (w_shift**2) * (1.0 + alp_y**2))) / den_y
    Dy = (mut_y + 2.0)**2 + mug_y**2
    at_y = (a_y**3) * ((mut_y - 1.0) * (mut_y + 2.0) + mug_y**2) / Dy
    ag_y = (a_y**3) * (3.0 * mug_y) / Dy
    w_al_grid = np.geomspace(1e6, 2.0 * np.pi * 20.0e9, 120)
    _, Gh_al_grid = G_em_retarded_lowfreq(w_al_grid, 1.0 + 1j * sig_Al / (EPS0 * w_al_grid), d_y)
    G_sum_xz = 3.0 * np.interp(np.abs(w_ya), w_al_grid, np.imag(Gh_al_grid)) * np.sign(w_ya)
    n_y = len(w_yp)
    K_y = G_sum_xz * (np.imag(at_y) - np.real(ag_y))
    dn_300 = bose_safe(w_shift, 300.0) - bose_safe(w_ya, 300.0)
    dn_0 = bose_safe(w_shift, 0.0) - bose_safe(w_ya, 0.0)
    M_yig_300 = -(HBAR / np.pi) * (np.trapezoid((dn_300 * K_y)[:n_y], w_ya[:n_y]) + np.trapezoid((dn_300 * K_y)[n_y:], w_ya[n_y:]))
    M_yig_0 = -(HBAR / np.pi) * (np.trapezoid((dn_0 * K_y)[:n_y], w_ya[:n_y]) + np.trapezoid((dn_0 * K_y)[n_y:], w_ya[n_y:]))
    V_y = (4.0 / 3.0) * np.pi * (a_y**3)
    I_y_trap = 2.0 * 0.5 / (np.pi * (0.8e-6)**2)
    lff_y = 9.0 * 2.2 / ((2.2**2 + 2.0)**2)
    P_abs_y_lo, P_abs_y_hi = lff_y * 10.0 * I_y_trap * V_y, lff_y * 1000.0 * I_y_trap * V_y
    P_bb_TC = 4.0 * np.pi * (a_y**2) * SIGMA_SB * (560.0**4 - 300.0**4)
    sig_y_chree = ((3.0 + 0.29) / 8.0) * 5170.0 * (Om_y**2) * (a_y**2)
    m0_y = (1780.0 * 1e3 / (4.0 * np.pi)) * V_y
    F_mag_par = 3.0 * MU0 * (m0_y**2) / (4.0 * np.pi * (2.0 * d_y)**4)
    k_mag_par = 4.0 * F_mag_par / d_y
    _, Gh_Al_1GHz = G_em_retarded_lowfreq(np.array([Om_y]), np.array([1.0 + 1j * sig_Al / (EPS0 * Om_y)]), d_y)
    M_eddy_pref = 1.5 * (MU0 / (4.0 * np.pi)) * (m0_y**2) * np.imag(Gh_Al_1GHz[0])
    theta_crit_y = np.sqrt(abs(M_yig_300) / M_eddy_pref)
    print(f"  [1E] Khosravi et al. 2024 YIG/Al (a=200nm, d=500nm, 1GHz, DH=45Oe):")
    print(f"       |M(300K)|={abs(M_yig_300):.3e}, |M(0K)|={abs(M_yig_0):.3e} Nm (ratio={abs(M_yig_300/M_yig_0):.2e})")
    print(f"       Showstoppers: P_abs={P_abs_y_lo*1e9:.1f}-{P_abs_y_hi*1e9:.0f} nW vs P_BB(560K)={P_bb_TC*1e9:.2f} nW; "
          f"Chree={sig_y_chree/1e9:.2f} GPa; |dF/dd|={k_mag_par:.2e} N/m; eddy th_crit={theta_crit_y*1e3:.2f} mrad")
    assert abs(M_yig_300 / M_yig_0) > 1.0e6 and P_abs_y_lo > 20.0 * P_bb_TC and k_mag_par > k_z_ju

    # 1F. Garcia de Abajo & Manjavacas (2026) lossless diamond
    g0_diam, Om_6 = 4.8e-43, 2.0 * np.pi * 6.0e9
    theta0 = 2.0 * np.pi * KB * 300.0 / HBAR
    M_diam_0 = -(128.0 / (315.0 * np.pi)) * HBAR * (Om_6**7) * g0_diam / (C**6)
    M_diam_300 = -(2.0 / (189.0 * np.pi)) * HBAR * (theta0**6) * Om_6 * g0_diam / (C**6)
    print(f"  [1F] Garcia de Abajo & Manjavacas 2026 lossless diamond (100x76nm, 6GHz, free space):")
    print(f"       M(300K)={M_diam_300:.3e} Nm, M(0K)={M_diam_0:.3e} Nm")
    assert 1.8e-33 < abs(M_diam_300) < 2.2e-33


# =============================================================================
# MODULE 2: CORIOLIS-ANISOTROPY THEOREM, EXACT TWO-SIDED INTEGRATED INVERSION
#           WINDOW (POINT 2), AND SECOND-LAW / CARNOT AUDIT
# =============================================================================
def run_module_2():
    print("\n" + "=" * 78)
    print("MODULE 2: CORIOLIS THEOREM, TWO-SIDED INTEGRATED WINDOW (PT 2) & 2ND LAW")
    print("=" * 78)

    V = (4.0 / 3.0) * np.pi * (75.0e-9)**3
    Om_1 = 2.0 * np.pi * 1.0e9

    # 2A. Verify BOTH the generalized zeta Coriolis derivative identity AND the exact D_0(w)^2 numerator identity!
    w_chk = np.linspace(1.3e14, 2.0e14, 250)
    Lx, Ly = depol_prolate(3.0)
    dOm = 1.0e7
    chi0 = eps_sic_rest(w_chk) - 1.0
    chip = (eps_sic_rest(w_chk + dOm) - eps_sic_rest(w_chk - dOm)) / (2.0 * dOm)
    fx = 1.0 / (1.0 + Lx * chi0)
    fy = 1.0 / (1.0 + Ly * chi0)
    for zeta in [0.0, 0.5, 1.0]:
        da_ana = -(V / (8.0 * np.pi)) * (fx**2 + fy**2 - 2.0 * zeta * fx * fy) * chip
        # Rotating-frame eps_mp(w - Om) with intraband Coriolis factor zeta:
        # e_mm(w-Om) = eps(w - (1-zeta)*Om), e_pp(w-Om) = eps(w - (1+zeta)*Om)
        Ap = alpha_circ_2x2(eps_sic_rest(w_chk - (1.0 - zeta) * dOm), eps_sic_rest(w_chk - (1.0 + zeta) * dOm), V, Lx, Ly)
        Am = alpha_circ_2x2(eps_sic_rest(w_chk + (1.0 - zeta) * dOm), eps_sic_rest(w_chk + (1.0 + zeta) * dOm), V, Lx, Ly)
        da_num = (Ap[:, 0, 0] - Am[:, 0, 0]) / (2.0 * dOm)
        err = np.max(np.abs(da_ana - da_num)) / np.max(np.abs(da_ana))
        assert err < 1e-6
        if zeta == 1.0:
            err_z1 = err
        if zeta == 0.5:
            err_z05 = err

    # Verify exact single-Lorentz factorization INCLUDING double transparency zero D_0(w)^2:
    wx3 = np.sqrt(WT_SIC**2 + Lx * S_SIC / (1.0 + Lx * (EPS_INF_SIC - 1.0)))
    wy3 = np.sqrt(WT_SIC**2 + Ly * S_SIC / (1.0 + Ly * (EPS_INF_SIC - 1.0)))
    w0_sic = np.sqrt(WT_SIC**2 + S_SIC / (EPS_INF_SIC - 1.0))
    Dx = wx3**2 - w_chk**2 - 1j * GAM_SIC * w_chk
    Dy = wy3**2 - w_chk**2 - 1j * GAM_SIC * w_chk
    D0 = w0_sic**2 - w_chk**2 - 1j * GAM_SIC * w_chk
    chip_exact = S_SIC * (2.0 * w_chk + 1j * GAM_SIC) / (WT_SIC**2 - w_chk**2 - 1j * GAM_SIC * w_chk)**2
    lhs = ((fx - fy)**2) * chip_exact
    rhs = (((Ly - Lx)**2) * ((EPS_INF_SIC - 1.0)**2) * S_SIC * (2.0 * w_chk + 1j * GAM_SIC) * (D0**2)
           / (((1.0 + Lx * (EPS_INF_SIC - 1.0))**2) * ((1.0 + Ly * (EPS_INF_SIC - 1.0))**2) * (Dx**2) * (Dy**2)))
    err_D0 = np.max(np.abs(lhs - rhs)) / np.max(np.abs(lhs))
    print(f"  [2A] Exact O(Omega) generalized Coriolis derivative identity -(V/8pi)(fx^2+fy^2-2*zeta*fx*fy)chi'(w):")
    print(f"       Max rel err: zeta=1.0 -> {err_z1:.2e}, zeta=0.5 -> {err_z05:.2e}")
    print(f"       Exact single-Lorentz D_0(w)^2 factorization identity: Max rel err = {err_D0:.2e}")
    assert err_D0 < 1e-12

    # 2B. POINT 2 AUDIT: Exact two-sided integrated damping window (gamma_min, gamma_max) vs single-freq gamma_c(w_s)!
    print("\n  [2B] POINT 2 AUDIT: Closed-form integrated inversion window (gamma_min, gamma_max) vs gamma sweep")
    ws_sic = np.sqrt((EPS_INF_SIC * WL_SIC**2 + WT_SIC**2) / (EPS_INF_SIC + 1.0))
    wp_sw = np.linspace(0.4e14, 3.2e14, 25000)

    def eval_sic_born(g_meV, Lx_v, Ly_v, cor=True, T1=1000.0, T0=300.0):
        gam = g_meV * 1e-3 * EV / HBAR
        em, ep = eps_lorentz_rot(wp_sw, Om_1, EPS_INF_SIC, WT_SIC, WL_SIC, gam, coriolis=cor)
        es_p = EPS_INF_SIC + S_SIC / (WT_SIC**2 - (wp_sw + Om_1)**2 - 1j * gam * (wp_sw + Om_1))
        es_m = EPS_INF_SIC + S_SIC / (WT_SIC**2 - (wp_sw - Om_1)**2 - 1j * gam * (wp_sw - Om_1))
        Gp = ((es_p - 1.0) / (es_p + 1.0)) / (2.0 * 200.0e-9)**3
        Gm = ((es_m - 1.0) / (es_m + 1.0)) / (2.0 * 200.0e-9)**3
        M_val, _ = torque_2x2_pos(wp_sw, Om_1, alpha_circ_2x2(em, ep, V, Lx_v, Ly_v), Gp, Gm, T1, T0, False)
        return M_val

    for asp in [2.0, 3.0, 4.0, 6.0]:
        Lx_a, Ly_a = depol_prolate(asp)
        wx_a = np.sqrt(WT_SIC**2 + Lx_a * S_SIC / (1.0 + Lx_a * (EPS_INF_SIC - 1.0)))
        wy_a = np.sqrt(WT_SIC**2 + Ly_a * S_SIC / (1.0 + Ly_a * (EPS_INF_SIC - 1.0)))
        a_d, b_d, c_d = ws_sic - wy_a, ws_sic - wx_a, w0_sic - ws_sic
        g_min_ana = np.sqrt((a_d * b_d * c_d) / (a_d + b_d + c_d)) * RAD_TO_MEV
        g_max_ana = np.sqrt(a_d * b_d + b_d * c_d + c_d * a_d) * RAD_TO_MEV

        def I_const(g_meV):
            gam = g_meV * 1e-3 * EV / HBAR
            eps = EPS_INF_SIC + S_SIC / (WT_SIC**2 - wp_sw**2 - 1j * gam * wp_sw)
            chi = eps - 1.0
            chip_v = S_SIC * (2.0 * wp_sw + 1j * gam) / (WT_SIC**2 - wp_sw**2 - 1j * gam * wp_sw)**2
            fx_v, fy_v = 1.0 / (1.0 + Lx_a * chi), 1.0 / (1.0 + Ly_a * chi)
            rp_v = (eps - 1.0) / (eps + 1.0)
            return np.trapezoid(np.imag(((fx_v - fy_v)**2) * chip_v) * np.imag(rp_v), wp_sw)

        gc_lo = brentq(I_const, 0.2, g_min_ana * 2.5)
        gc_hi = brentq(I_const, g_min_ana * 2.5, g_max_ana * 1.8)
        gt_lo = brentq(lambda g: eval_sic_born(g, Lx_a, Ly_a, True, 1000.0, 300.0), 0.2, g_min_ana * 2.5)
        gt_hi = brentq(lambda g: eval_sic_born(g, Lx_a, Ly_a, True, 1000.0, 300.0), g_min_ana * 2.5, g_max_ana * 1.5)
        gn_lo = brentq(lambda g: eval_sic_born(g, Lx_a, Ly_a, True, 1000.0, 300.0) - eval_sic_born(g, Lx_a, Ly_a, True, 1000.0, 1000.0), 0.2, g_min_ana * 2.5)
        gn_hi = brentq(lambda g: eval_sic_born(g, Lx_a, Ly_a, True, 1000.0, 300.0) - eval_sic_born(g, Lx_a, Ly_a, True, 1000.0, 1000.0), g_min_ana * 2.5, g_max_ana * 1.5)
        print(f"       asp={asp:.1f}: Analytic=[{g_min_ana:.3f}, {g_max_ana:.3f}] | I_const=[{gc_lo:.3f}, {gc_hi:.3f}] | "
              f"M_neq=[{gn_lo:.3f}, {gn_hi:.3f}] | M_tot=[{gt_lo:.3f}, {gt_hi:.3f}] meV")
        assert abs(g_min_ana - gc_lo) / gc_lo < 0.005
        assert abs(g_max_ana - gc_hi) / gc_hi < 0.005
        assert gn_lo < gt_lo < gt_hi < gn_hi < gc_hi

    Lx4, Ly4 = depol_prolate(4.0)
    wx4 = np.sqrt(WT_SIC**2 + Lx4 * S_SIC / (1.0 + Lx4 * (EPS_INF_SIC - 1.0)))
    wy4 = np.sqrt(WT_SIC**2 + Ly4 * S_SIC / (1.0 + Ly4 * (EPS_INF_SIC - 1.0)))
    gam_c_old_ws = 2.0 * np.sqrt((ws_sic - wy4) * (ws_sic - wx4)) * RAD_TO_MEV
    print(f"       Detail sweep at asp=4.0 (old single-freq gam_c(w_s)={gam_c_old_ws:.2f} meV vs exact window [1.191, 7.045] meV):")
    for g_meV in [0.59, 1.00, 1.50, 2.00, 3.99, 5.00, 7.00, 8.00, 10.00]:
        Mc = eval_sic_born(g_meV, Lx4, Ly4, True, 1000.0, 300.0)
        Mn = eval_sic_born(g_meV, Lx4, Ly4, False, 1000.0, 300.0)
        print(f"         gam={g_meV:5.2f} meV: M_Cor={Mc:+.3e} Nm | M_Naive={Mn:+.3e} Nm | Inverted? {'YES' if Mc > 0 else 'no'}")
        if g_meV in (2.00, 5.00):
            assert Mc > 0.0 and Mn < 0.0
        if g_meV in (0.59, 10.00):
            assert Mc < 0.0 and Mn < 0.0

    # 2C. Exact 2x2 Floquet-MS symmetry, First Law, Second Law (mode-by-mode!), and Carnot efficiency
    # Verified on BOTH Class-I binary zincblende crystals: 3C-SiC (gamma < gamma_min) and GaAs (gamma in window)!
    print("\n  [2C] Exact 2x2 Floquet-MS First Law, Mode-by-Mode Second Law & Carnot Audit (Class-I crystals, d=200nm):")
    e300, wt300_c, wl300_c, g300_c = GAAS_LOR_PARAMS[300]
    for mat_name, wp_pos, rot_fn, sub_fn, T_pair_hi in [
        ("3C-SiC", np.linspace(1.25e14, 2.15e14, 8000),
         lambda w, om: eps_lorentz_rot(w, om, EPS_INF_SIC, WT_SIC, WL_SIC, GAM_SIC, True),
         eps_sic_rest, 1000.0),
        ("GaAs", np.linspace(215.0, 345.0, 6000) * CM1_TO_RAD,
         lambda w, om: eps_lorentz_rot(w, om, e300, wt300_c * CM1_TO_RAD, wl300_c * CM1_TO_RAD, g300_c * CM1_TO_RAD, True),
         lambda w: eps_gaas_lor(w, 300), 370.0),
    ]:
        wp_all = np.concatenate([-wp_pos[::-1], wp_pos])
        n = len(wp_pos)
        em0, ep0 = rot_fn(wp_all, 0.0)
        A0 = alpha_circ_2x2(em0, ep0, V, Lx4, Ly4)
        G0 = ((sub_fn(wp_all) - 1.0) / (sub_fn(wp_all) + 1.0)) / (2.0 * 200.0e-9)**3
        dM0, _, _, _ = exact_2x2_spectral(wp_all, 0.0, A0, G0, G0, T_pair_hi, 300.0, multiscat=True)
        M0_val = np.trapezoid(dM0[:n], wp_all[:n]) + np.trapezoid(dM0[n:], wp_all[n:])
        assert abs(M0_val) < 1e-38

        em, ep = rot_fn(wp_all, Om_1)
        Gp = ((sub_fn(wp_all + Om_1) - 1.0) / (sub_fn(wp_all + Om_1) + 1.0)) / (2.0 * 200.0e-9)**3
        Gm = ((sub_fn(wp_all - Om_1) - 1.0) / (sub_fn(wp_all - Om_1) + 1.0)) / (2.0 * 200.0e-9)**3
        A4 = alpha_circ_2x2(em, ep, V, Lx4, Ly4)
        for T1, T0 in [(300.0, 300.0), (T_pair_hi, 300.0), (300.0, T_pair_hi)]:
            dM, dQr, dQs, dS = exact_2x2_spectral(wp_all, Om_1, A4, Gp, Gm, T1, T0, multiscat=True)
            dS_pair = dS[n:] + dS[:n][::-1]
            M_tot = np.trapezoid(dM[n:] + dM[:n][::-1], wp_pos)
            Qr_tot = np.trapezoid(dQr[n:] + dQr[:n][::-1], wp_pos)
            Qs_tot = np.trapezoid(dQs[n:] + dQs[:n][::-1], wp_pos)
            first_law_err = np.max(np.abs((dQr - Om_1 * dM) - dQs))
            assert first_law_err < 1e-35 and np.min(dS_pair) > 0.0
            if T1 == T0:
                assert M_tot < 0.0
            eng_msg = ""
            if M_tot > 0.0:
                eta = (M_tot * Om_1) / (Qr_tot if T1 > T0 else -Qs_tot)
                eta_C = 1.0 - min(T1, T0) / max(T1, T0)
                assert 0.0 < eta < eta_C
                eng_msg = f" [ENGINE eta={eta:.2e} < eta_C={eta_C:.2f}]"
            print(f"       {mat_name:6s} asp=4 ({T1:4.0f},{T0:4.0f}): M={M_tot:+.3e} Nm, Q_sub={Qs_tot:+.2e} W, min(dS)={np.min(dS_pair):+.1e}, 1stLaw={first_law_err:.1e}{eng_msg}")


# =============================================================================
# MODULE 3: MICROSCOPIC VIBRATIONAL CORIOLIS MODEL OF DISORDERED a-SiO2 &
#           CRYSTALLINE SiO2 POLYMORPHS (POINT 1 — WITHDRAWING a-SiO2 REVERSAL)
# =============================================================================
def _build_vff_dynamical_matrix(pos, bonds, box, N_si, k_c=1.0, k_nc=0.176, k_tet=0.05, k_siosi=0.015):
    m_Si, m_O = 28.0855, 15.9994
    N = len(pos)
    D = np.zeros((3 * N, 3 * N))
    masses = np.array([m_Si if i < N_si else m_O for i in range(N)])
    inv_box = np.linalg.inv(box)

    def min_img(dr):
        frac = dr @ inv_box
        frac -= np.round(frac)
        return frac @ box

    si_nbrs, o_nbrs = {}, {}
    for i, j in bonds:
        si_nbrs.setdefault(i, []).append(j)
        o_nbrs.setdefault(j, []).append(i)
        dr = min_img(pos[j] - pos[i])
        n = dr / np.linalg.norm(dr)
        K = (k_c - k_nc) * np.outer(n, n) + k_nc * np.eye(3)
        si, sj = slice(3 * i, 3 * i + 3), slice(3 * j, 3 * j + 3)
        D[si, si] += K / masses[i]
        D[sj, sj] += K / masses[j]
        D[si, sj] -= K / np.sqrt(masses[i] * masses[j])
        D[sj, si] -= K / np.sqrt(masses[i] * masses[j])

    if k_tet > 0.0:
        for i, nb in si_nbrs.items():
            for a in range(len(nb)):
                for b in range(a + 1, len(nb)):
                    j1, j2 = nb[a], nb[b]
                    r1, r2 = min_img(pos[j1] - pos[i]), min_img(pos[j2] - pos[i])
                    n1, n2 = r1 / np.linalg.norm(r1), r2 / np.linalg.norm(r2)
                    c12 = np.dot(n1, n2)
                    g1, g2 = n2 - c12 * n1, n1 - c12 * n2
                    gi = -(g1 + g2)
                    for p, gp in [(i, gi), (j1, g1), (j2, g2)]:
                        for q, gq in [(i, gi), (j1, g1), (j2, g2)]:
                            D[3 * p:3 * p + 3, 3 * q:3 * q + 3] += k_tet * np.outer(gp, gq) / np.sqrt(masses[p] * masses[q])
    if k_siosi > 0.0:
        for j, nb in o_nbrs.items():
            if len(nb) != 2:
                continue
            i1, i2 = nb
            r1, r2 = min_img(pos[i1] - pos[j]), min_img(pos[i2] - pos[j])
            n1, n2 = r1 / np.linalg.norm(r1), r2 / np.linalg.norm(r2)
            c12 = np.dot(n1, n2)
            g1, g2 = n2 - c12 * n1, n1 - c12 * n2
            gj = -(g1 + g2)
            for p, gp in [(j, gj), (i1, g1), (i2, g2)]:
                for q, gq in [(j, gj), (i1, g1), (i2, g2)]:
                    D[3 * p:3 * p + 3, 3 * q:3 * q + 3] += k_siosi * np.outer(gp, gq) / np.sqrt(masses[p] * masses[q])
    return 0.5 * (D + D.T), masses, o_nbrs


def _build_alpha_quartz():
    a_q, c_q = 4.9134, 5.4052
    box = np.array([[a_q, 0.0, 0.0], [-0.5 * a_q, 0.5 * np.sqrt(3.0) * a_q, 0.0], [0.0, 0.0, c_q]])
    u = 0.4697
    x, y, z = 0.4135, 0.2669, 0.2142
    si_f = np.array([[u, 0.0, 1.0 / 3.0], [0.0, u, 2.0 / 3.0], [-u, -u, 0.0]]) % 1.0
    o_f = np.array([
        [x, y, z], [-y, x - y, z + 1.0 / 3.0], [-x + y, -x, z + 2.0 / 3.0],
        [y, x, -z], [x - y, -y, -z + 2.0 / 3.0], [-x, -x + y, -z + 1.0 / 3.0],
    ]) % 1.0
    pos = np.vstack([si_f, o_f]) @ box
    inv_box = np.linalg.inv(box)
    bonds = []
    for i in range(3):
        for j in range(3, 9):
            frac = (pos[j] - pos[i]) @ inv_box
            frac -= np.round(frac)
            if np.linalg.norm(frac @ box) < 1.85:
                bonds.append((i, j))
    return pos, bonds, box


def _build_disordered_sio2(nx=2, seed=7):
    rng = np.random.default_rng(seed)
    a0 = 7.132
    si_basis = np.array([
        [0, 0, 0], [0, 0.5, 0.5], [0.5, 0, 0.5], [0.5, 0.5, 0],
        [0.25, 0.25, 0.25], [0.25, 0.75, 0.75], [0.75, 0.25, 0.75], [0.75, 0.75, 0.25],
    ], dtype=float)
    pos_si = np.array([(b + np.array([ix, iy, iz])) * a0
                       for ix in range(nx) for iy in range(nx) for iz in range(nx) for b in si_basis])
    N_si = len(pos_si)
    L = nx * a0
    box = np.eye(3) * L
    d_sisi = np.sqrt(3.0) / 4.0 * a0
    bonds, o_list, o_idx = [], [], N_si
    for i in range(N_si):
        for j in range(i + 1, N_si):
            dr = pos_si[j] - pos_si[i]
            dr -= L * np.round(dr / L)
            dist = np.linalg.norm(dr)
            if abs(dist - d_sisi) < 0.2:
                mid = (pos_si[i] + 0.5 * dr) % L
                u = dr / dist
                v = rng.normal(size=3)
                v -= np.dot(v, u) * u
                v /= np.linalg.norm(v)
                ang = np.clip(rng.normal(144.0, 15.0), 115.0, 175.0)
                o_list.append((mid + 0.5 * dist * np.tan(np.deg2rad(90.0 - 0.5 * ang)) * v) % L)
                bonds.append((i, o_idx))
                bonds.append((j, o_idx))
                o_idx += 1
    pos = (np.vstack([pos_si, np.array(o_list)]) + rng.normal(scale=0.80, size=(o_idx, 3))) % L
    N_tot = len(pos)
    si_nbrs = [[] for _ in range(N_si)]
    o_nbrs = [[] for _ in range(N_tot - N_si)]
    for i_si, j_o in bonds:
        si_nbrs[i_si].append(j_o)
        o_nbrs[j_o - N_si].append(i_si)
    b_si, b_o = np.array([b[0] for b in bonds]), np.array([b[1] for b in bonds])
    t_si, t_o1, t_o2 = [], [], []
    for i in range(N_si):
        nb = si_nbrs[i]
        for a in range(len(nb)):
            for b in range(a + 1, len(nb)):
                t_si.append(i); t_o1.append(nb[a]); t_o2.append(nb[b])
    t_si, t_o1, t_o2 = np.array(t_si), np.array(t_o1), np.array(t_o2)
    s_o = np.arange(N_si, N_tot)
    s_i1 = np.array([nb[0] for nb in o_nbrs])
    s_i2 = np.array([nb[1] for nb in o_nbrs])
    cos_siosi_0 = np.cos(np.deg2rad(np.clip(rng.normal(144.0, 15.0, size=len(s_o)), 118.0, 176.0)))

    def e_and_g(x_flat):
        P = x_flat.reshape(N_tot, 3)
        G = np.zeros_like(P)
        dr = P[b_o] - P[b_si]; dr -= L * np.round(dr / L)
        dist = np.linalg.norm(dr, axis=1)
        diff = dist - 1.61
        E = 12.5 * np.sum(diff**2)
        f = (25.0 * diff / dist)[:, None] * dr
        np.add.at(G, b_o, f); np.add.at(G, b_si, -f)

        r1 = P[t_o1] - P[t_si]; r1 -= L * np.round(r1 / L)
        r2 = P[t_o2] - P[t_si]; r2 -= L * np.round(r2 / L)
        l1, l2 = np.linalg.norm(r1, axis=1), np.linalg.norm(r2, axis=1)
        n1, n2 = r1 / l1[:, None], r2 / l2[:, None]
        c12 = np.sum(n1 * n2, axis=1); dc = c12 + 1.0 / 3.0
        E += 2.0 * np.sum(dc**2)
        g1 = (4.0 * dc / l1)[:, None] * (n2 - c12[:, None] * n1)
        g2 = (4.0 * dc / l2)[:, None] * (n1 - c12[:, None] * n2)
        np.add.at(G, t_o1, g1); np.add.at(G, t_o2, g2); np.add.at(G, t_si, -(g1 + g2))

        r1 = P[s_i1] - P[s_o]; r1 -= L * np.round(r1 / L)
        r2 = P[s_i2] - P[s_o]; r2 -= L * np.round(r2 / L)
        l1, l2 = np.linalg.norm(r1, axis=1), np.linalg.norm(r2, axis=1)
        n1, n2 = r1 / l1[:, None], r2 / l2[:, None]
        c12 = np.sum(n1 * n2, axis=1); dc = c12 - cos_siosi_0
        E += 0.2 * np.sum(dc**2)
        g1 = (0.4 * dc / l1)[:, None] * (n2 - c12[:, None] * n1)
        g2 = (0.4 * dc / l2)[:, None] * (n1 - c12[:, None] * n2)
        np.add.at(G, s_i1, g1); np.add.at(G, s_i2, g2); np.add.at(G, s_o, -(g1 + g2))
        return E, G.ravel()

    res = minimize(e_and_g, pos.ravel(), jac=True, method="L-BFGS-B", options={"maxiter": 300, "ftol": 1e-10})
    return res.x.reshape(N_tot, 3) % L, bonds, box, N_si


def run_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: MICROSCOPIC VIBRATIONAL CORIOLIS AUDIT OF SiO2 (POINT 1)")
    print("=" * 78)

    # 3A. Analytical central-force bound for SiO2 vs Class-I binary zincblende (exact zeta = +1)
    m_Si, m_O = 28.0855, 15.9994
    zeta_cf_bound = (2.0 * m_O) / (2.0 * m_O + 3.0 * m_Si)
    # Class-I binary crystal check (2 atoms per cell: m1, m2): C_xy = m2/(m1+m2) + m1/(m1+m2) = 1.0 identically
    m_C = 12.011
    C_xy_sic = m_C / (m_Si + m_C) + m_Si / (m_Si + m_C)
    print(f"  [3A] Exact analytical bounds:")
    print(f"       Class-I binary zincblende (3C-SiC, GaAs): intraband Coriolis zeta = {C_xy_sic:.6f} (EXACT by symmetry)")
    print(f"       Class-II tetrahedral SiO2 central-force limit: zeta_stretch^CF = 2*m_O/(2*m_O+3*m_Si) = {zeta_cf_bound:.4f}")
    assert abs(C_xy_sic - 1.0) < 1e-15 and abs(zeta_cf_bound - 0.2752) < 1e-3

    # Helper to compute exact microscopic Coriolis matrix W_nm, sum rule, band zetas, rms(dw), and direct torque
    V_rod = (4.0 / 3.0) * np.pi * (75.0e-9)**3
    Om_1 = 2.0 * np.pi * 1.0e9
    Lx3, Ly3 = depol_prolate(3.0)
    eta_k = np.linspace(1.0, 2000.0, 20000)
    w_k = eta_k * CM1_TO_RAD
    spec_k = (2.0 * w_k / np.pi) * np.maximum(np.imag(eps_sio2_kitamura(w_k)), 0.0)
    S_kit = np.trapezoid(spec_k, w_k)

    def analyze_sio2_model(pos, bonds, box, N_si, label, k_nc=0.176, k_tet=0.05, k_siosi=0.015,
                           aniso_Z=False, c_axis=False, eval_torque=False, gam_cm1=45.0):
        D, masses, o_nbrs = _build_vff_dynamical_matrix(pos, bonds, box, N_si, 1.0, k_nc, k_tet, k_siosi)
        N = len(pos)
        inv_box = np.linalg.inv(box)
        def min_img(dr):
            frac = dr @ inv_box; frac -= np.round(frac); return frac @ box
        evals, evecs = np.linalg.eigh(D)
        assert evals.min() > -1e-10  # strictly real non-negative normal-mode spectrum (3 zero translations)
        raw_f = np.sqrt(np.maximum(evals, 0.0))
        Z_tens = np.zeros((N, 3, 3))
        for i in range(N_si):
            Z_tens[i] = 3.30 * np.eye(3)
        for j in range(N_si, N):
            if not aniso_Z:
                Z_tens[j] = -1.65 * np.eye(3)
            else:
                i1, i2 = o_nbrs[j]
                r1, r2 = min_img(pos[i1] - pos[j]), min_img(pos[i2] - pos[j])
                u1, u2 = r1 / np.linalg.norm(r1), r2 / np.linalg.norm(r2)
                sv = u1 - u2; sv /= np.linalg.norm(sv)
                bv = u1 + u2
                if np.linalg.norm(bv) < 1e-6:
                    bv = np.cross(sv, [1.0, 0.0, 0.0])
                    if np.linalg.norm(bv) < 1e-6:
                        bv = np.cross(sv, [0.0, 1.0, 0.0])
                bv /= np.linalg.norm(bv)
                rv = np.cross(sv, bv); rv /= np.linalg.norm(rv)
                Z_tens[j] = -2.40 * np.outer(sv, sv) - 1.45 * np.outer(bv, bv) - 1.10 * np.outer(rv, rv)
        Z_sum = Z_tens.sum(axis=0)
        for i in range(N_si):
            Z_tens[i] -= Z_sum / N_si

        E = evecs.reshape(N, 3, 3 * N)
        d_vec = np.einsum("akb,abn,a->nk", Z_tens, E, 1.0 / np.sqrt(masses))
        opt = raw_f > 1e-4 * raw_f.max()
        W_ir_iso = (d_vec[:, 0]**2 + d_vec[:, 1]**2 + d_vec[:, 2]**2) / 3.0
        hi = opt & (raw_f > 0.72 * raw_f.max())
        freqs = raw_f * (1075.0 / (np.sum(raw_f[hi] * W_ir_iso[hi]) / np.sum(W_ir_iso[hi])))

        axes = [(0, 1)] if c_axis else [(0, 1), (1, 2), (2, 0)]
        W_ir = 0.5 * (d_vec[:, 0]**2 + d_vec[:, 1]**2) if c_axis else W_ir_iso
        W_nm = np.zeros((3 * N, 3 * N))
        for ax1, ax2 in axes:
            C_ax = E[:, ax1, :].T @ E[:, ax2, :] - E[:, ax2, :].T @ E[:, ax1, :]
            D_cr = np.outer(d_vec[:, ax1], d_vec[:, ax2]) - np.outer(d_vec[:, ax2], d_vec[:, ax1])
            W_nm += 0.5 * D_cr * C_ax / len(axes)
        if not aniso_Z:
            sr_err = np.max(np.abs(W_nm.sum(axis=1) - W_ir)) / np.max(W_ir)
            assert sr_err < 1e-13
        else:
            sr_err = np.nan

        W_opt = W_nm[np.ix_(opt, opt)]
        f_opt = freqs[opt]
        w_ir_opt = W_ir[opt]
        b_rock = f_opt < 620.0
        b_bend = (f_opt >= 620.0) & (f_opt < 900.0)
        b_str = f_opt >= 900.0
        w_tot_opt = w_ir_opt.sum()
        zr = W_opt[np.ix_(b_rock, b_rock)].sum() / w_ir_opt[b_rock].sum() if w_ir_opt[b_rock].sum() > 1e-4 * w_tot_opt else np.nan
        zb = W_opt[np.ix_(b_bend, b_bend)].sum() / w_ir_opt[b_bend].sum() if w_ir_opt[b_bend].sum() > 1e-4 * w_tot_opt else np.nan
        zs = W_opt[np.ix_(b_str, b_str)].sum() / w_ir_opt[b_str].sum() if w_ir_opt[b_str].sum() > 1e-4 * w_tot_opt else np.nan
        rms_dw = np.sqrt(max(0.0, np.sum(W_opt * ((f_opt[:, None] - f_opt[None, :])**2)) / W_opt.sum()))

        M_out = None
        if eval_torque:
            wp_m = np.linspace(3.8e13, 2.8e14, 2400)
            w_opt = f_opt * CM1_TO_RAD
            gam = gam_cm1 * CM1_TO_RAD
            pref = S_kit / w_ir_opt.sum()
            chi0 = np.zeros_like(wp_m, dtype=np.complex128)
            g_ex = np.zeros_like(wp_m, dtype=np.complex128)
            g_eq = np.zeros_like(wp_m, dtype=np.complex128)
            for i0 in range(0, len(wp_m), 300):
                i1 = min(i0 + 300, len(wp_m))
                wc = wp_m[i0:i1, None]
                invD = 1.0 / (w_opt[None, :]**2 - wc**2 - 1j * gam * wc)
                chi0[i0:i1] = pref * (invD @ w_ir_opt)
                g_eq[i0:i1] = pref * 2.0 * wp_m[i0:i1] * ((invD**2) @ w_ir_opt)
                g_ex[i0:i1] = pref * 2.0 * wp_m[i0:i1] * np.sum((invD @ W_opt) * invD, axis=1)
            eps_m = 2.1232 + chi0
            es_p = np.interp(wp_m + Om_1, wp_m, np.real(eps_m)) + 1j * np.interp(wp_m + Om_1, wp_m, np.imag(eps_m))
            es_m = np.interp(wp_m - Om_1, wp_m, np.real(eps_m)) + 1j * np.interp(wp_m - Om_1, wp_m, np.imag(eps_m))
            Gp_m, _ = G_retarded_planar(wp_m + Om_1, es_p, 266.0e-9, include_vac=True)
            Gm_m, _ = G_retarded_planar(wp_m - Om_1, es_m, 266.0e-9, include_vac=True)
            M_ex, _ = torque_2x2_pos(wp_m, Om_1, alpha_circ_2x2(eps_m + Om_1 * g_ex, eps_m - Om_1 * g_ex, V_rod, Lx3, Ly3), Gp_m, Gm_m, 1000.0, 300.0, True)
            M_eq, _ = torque_2x2_pos(wp_m, Om_1, alpha_circ_2x2(eps_m + Om_1 * g_eq, eps_m - Om_1 * g_eq, V_rod, Lx3, Ly3), Gp_m, Gm_m, 1000.0, 300.0, True)
            M_nv, _ = torque_2x2_pos(wp_m, Om_1, alpha_circ_2x2(eps_m, eps_m, V_rod, Lx3, Ly3), Gp_m, Gm_m, 1000.0, 300.0, True)
            M_out = (M_eq, M_ex, M_nv)
            assert M_eq > 0.0 and M_ex < 0.0 and M_nv < 0.0

        sr_s = f"sum_rule={sr_err:.1e}" if not aniso_Z else "aniso_Z(Pasq-Car)"
        zb_s = f"{zb:+.3f}" if np.isfinite(zb) else "  n/a "
        print(f"       {label:38s} [{sr_s:17s}]: zeta(r,b,s)=({zr:+.3f},{zb_s},{zs:+.3f}), rms_dw={rms_dw:5.1f} cm^-1")
        if M_out is not None:
            print(f"         -> d=266nm asp=3 torque: Equal-freq={M_out[0]:+.3e} (FALSE +) | EXACT_Micro={M_out[1]:+.3e} | RigidDop={M_out[2]:+.3e} Nm")
        assert zs < 0.62 and rms_dw > 270.0
        return zr, zb, zs, rms_dw, M_out

    # 3B. Ideal beta-cristobalite & experimental alpha-quartz
    print("  [3B] Crystalline SiO2 polymorphs (even exact crystal degeneracy fails equal-freq assumption!):")
    a_bc = 7.16
    box_bc = 0.5 * a_bc * np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]])
    tet = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]) * (0.25 * a_bc)
    pos_bc = np.vstack([np.zeros(3), np.full(3, 0.25 * a_bc)] + [0.5 * v for v in tet])
    bonds_bc = [(0, 2), (0, 3), (0, 4), (0, 5), (1, 2), (1, 3), (1, 4), (1, 5)]
    analyze_sio2_model(pos_bc, bonds_bc, box_bc, 2, "Ideal beta-cristobalite (Fd-3m)", k_nc=0.18, k_tet=0.0, k_siosi=0.0, aniso_Z=False)
    pos_q, bonds_q, box_q = _build_alpha_quartz()
    analyze_sio2_model(pos_q, bonds_q, box_q, 3, "alpha-quartz (P3_1 2 1, c-axis)", k_nc=0.14, k_tet=0.06, k_siosi=0.02, aniso_Z=False, c_axis=True, eval_torque=True, gam_cm1=20.0)
    analyze_sio2_model(pos_q, bonds_q, box_q, 3, "alpha-quartz (P3_1 2 1, c-axis)", k_nc=0.14, k_tet=0.06, k_siosi=0.02, aniso_Z=True, c_axis=True, eval_torque=True, gam_cm1=20.0)

    # 3C. 3D Disordered amorphous SiO2 network (N=192 atoms = 64 Si + 128 O)
    print("  [3C] 3D Disordered amorphous SiO2 network (N=192 atoms, Bell-Dean & Sen-Thorpe force fields):")
    pos_a, bonds_a, box_a, Nsi_a = _build_disordered_sio2(nx=2, seed=7)
    analyze_sio2_model(pos_a, bonds_a, box_a, Nsi_a, "a-SiO2 N=192 (k_nc=0.08, Sen-Thorpe)", k_nc=0.08, aniso_Z=False)
    analyze_sio2_model(pos_a, bonds_a, box_a, Nsi_a, "a-SiO2 N=192 (k_nc=0.176, Bell-Dean)", k_nc=0.176, aniso_Z=False, eval_torque=True, gam_cm1=45.0)
    analyze_sio2_model(pos_a, bonds_a, box_a, Nsi_a, "a-SiO2 N=192 (k_nc=0.176, Bell-Dean)", k_nc=0.176, aniso_Z=True, eval_torque=True, gam_cm1=45.0)
    analyze_sio2_model(pos_a, bonds_a, box_a, Nsi_a, "a-SiO2 N=192 (k_nc=0.25, stiff bend)", k_nc=0.25, aniso_Z=True)

    # 3D. Fixed Kitamura rest-frame spectrum: zeta_crit, band-resolved microscopic torques, and bivariate independent-pair test
    print("  [3D] Fixed Kitamura rest-frame SiO2 spectrum (d=266nm, asp=3, 1GHz, 1000K/300K, Ret+MS):")
    wp = np.linspace(3.8e13, 2.8e14, 3000)
    e0 = eps_sio2_kitamura(wp)
    Gp_266, _ = G_retarded_planar(wp + Om_1, eps_sio2_kitamura(wp + Om_1), 266.0e-9, include_vac=True)
    Gm_266, _ = G_retarded_planar(wp - Om_1, eps_sio2_kitamura(wp - Om_1), 266.0e-9, include_vac=True)
    dw = 1.0e8
    g_eq_kit = (eps_sio2_kitamura(wp + dw) - eps_sio2_kitamura(wp - dw)) / (2.0 * dw)

    def M_kit_zeta(zeta_arr):
        em = e0 + Om_1 * zeta_arr * g_eq_kit
        ep = e0 - Om_1 * zeta_arr * g_eq_kit
        return torque_2x2_pos(wp, Om_1, alpha_circ_2x2(em, ep, V_rod, Lx3, Ly3), Gp_266, Gm_266, 1000.0, 300.0, True)[0]

    M_z0 = M_kit_zeta(0.0)
    M_z1 = M_kit_zeta(1.0)
    zeta_crit = -M_z0 / (M_z1 - M_z0)
    eta_w = wp / CM1_TO_RAD
    M_bd = M_kit_zeta(np.where(eta_w < 650.0, -0.02, np.where(eta_w < 900.0, 0.26, 0.515)))
    M_cf = M_kit_zeta(np.where(eta_w < 650.0, 0.00, np.where(eta_w < 900.0, 0.20, 0.35)))
    M_hi = M_kit_zeta(np.where(eta_w < 650.0, 0.10, np.where(eta_w < 900.0, 0.30, 0.55)))

    # Bivariate independent-pair / mixture model on Kitamura
    p_k = spec_k * CM1_TO_RAD / S_kit
    mean_k = np.trapezoid(eta_k * p_k, eta_k)
    rms_indep = np.sqrt(2.0 * np.trapezoid(((eta_k - mean_k)**2) * p_k, eta_k))
    g_indep = (2.0 * wp / S_kit) * ((e0 - 2.1232)**2)
    M_indep, _ = torque_2x2_pos(wp, Om_1, alpha_circ_2x2(e0 + Om_1 * g_indep, e0 - Om_1 * g_indep, V_rod, Lx3, Ly3), Gp_266, Gm_266, 1000.0, 300.0, True)
    lam_zero = -M_indep / (M_z1 - M_indep)
    rms_mix_zero = np.sqrt(1.0 - lam_zero) * rms_indep

    # Continuous fixed-splitting zero crossing
    def M_fixed_split(d_cm1):
        dw_s = d_cm1 * CM1_TO_RAD
        g_s = (eps_sio2_kitamura(wp + 0.5 * dw_s) - eps_sio2_kitamura(wp - 0.5 * dw_s)) / dw_s
        return torque_2x2_pos(wp, Om_1, alpha_circ_2x2(e0 + Om_1 * g_s, e0 - Om_1 * g_s, V_rod, Lx3, Ly3), Gp_266, Gm_266, 1000.0, 300.0, True)[0]

    delta_zero = brentq(M_fixed_split, 10.0, 120.0)
    print(f"       Uniform zeta threshold for M>0: zeta_crit = {zeta_crit:.4f} (above all microscopic SiO2 values!)")
    print(f"       Equal-freq (zeta=1): {M_z1:+.3e} Nm (WITHDRAWN) | Rigid Doppler (zeta=0): {M_z0:+.3e} Nm")
    print(f"       Band-resolved microscopic Kitamura: Bell-Dean={M_bd:+.3e}, Sen-Thorpe={M_cf:+.3e}, UpperEnv={M_hi:+.3e} Nm")
    print(f"       Independent-pair limit (rms={rms_indep:.1f} cm^-1): M={M_indep:+.3e} Nm (mixture zero at rms={rms_mix_zero:.1f} cm^-1; fixed-split zero at {delta_zero:.1f} cm^-1)")
    assert 0.63 < zeta_crit < 0.67 and M_bd < -2.0e-27 and M_hi < -1.5e-27 and M_indep < -1.2e-27

    # Also return dissipative a-SiO2 Bell-Dean microscopic baseline torques at d=266, 430 nm for Module 7 reference
    sio2_micro_res = {}
    for d_nm in [266, 430]:
        d = d_nm * 1e-9
        Gp_d, _ = G_retarded_planar(wp + Om_1, eps_sio2_kitamura(wp + Om_1), d, include_vac=True)
        Gm_d, _ = G_retarded_planar(wp - Om_1, eps_sio2_kitamura(wp - Om_1), d, include_vac=True)
        z_bd = np.where(eta_w < 650.0, -0.02, np.where(eta_w < 900.0, 0.26, 0.515))
        A_bd = alpha_circ_2x2(e0 + Om_1 * z_bd * g_eq_kit, e0 - Om_1 * z_bd * g_eq_kit, V_rod, Lx3, Ly3)
        M_eq, _ = torque_2x2_pos(wp, Om_1, A_bd, Gp_d, Gm_d, 300.0, 300.0, True)
        M_hot, _ = torque_2x2_pos(wp, Om_1, A_bd, Gp_d, Gm_d, 1000.0, 300.0, True)
        sio2_micro_res[(d_nm, 3.0)] = (M_eq, M_hot)
    return sio2_micro_res


# =============================================================================
# MODULE 4: FULL RETARDED + EXACT 2x2 MS FOR SYMMETRY-PROTECTED CLASS-I
#           BINARY POLAR CRYSTALS (3C-SiC & GaAs)
# =============================================================================
def run_module_4():
    print("\n" + "=" * 78)
    print("MODULE 4: FULL RETARDED + EXACT 2x2 MS FOR CLASS-I CRYSTALS (3C-SiC & GaAs)")
    print("=" * 78)

    V = (4.0 / 3.0) * np.pi * (75.0e-9)**3
    Om_1 = 2.0 * np.pi * 1.0e9

    # 4A. Single-crystal zincblende 3C-SiC (exact zeta = +1, gamma < gamma_min)
    wp_sic = np.linspace(1.25e14, 2.15e14, 6000)
    em_sic, ep_sic = eps_lorentz_rot(wp_sic, Om_1, EPS_INF_SIC, WT_SIC, WL_SIC, GAM_SIC, True)
    em_sic_nv, ep_sic_nv = eps_lorentz_rot(wp_sic, Om_1, EPS_INF_SIC, WT_SIC, WL_SIC, GAM_SIC, False)
    es_sic_p, es_sic_m = eps_sic_rest(wp_sic + Om_1), eps_sic_rest(wp_sic - Om_1)

    sic_results = {}
    print("  [4A] Single-crystal 3C-SiC/3C-SiC (Class I, exact zeta=+1, a_eq=75nm, f=1GHz, Ret+MS):")
    for d_nm in [200, 266, 300, 430]:
        d = d_nm * 1e-9
        Gp_r, _ = G_retarded_planar(wp_sic + Om_1, es_sic_p, d, include_vac=True)
        Gm_r, _ = G_retarded_planar(wp_sic - Om_1, es_sic_m, d, include_vac=True)
        Gp_q = ((es_sic_p - 1.0) / (es_sic_p + 1.0)) / (2.0 * d)**3
        Gm_q = ((es_sic_m - 1.0) / (es_sic_m + 1.0)) / (2.0 * d)**3
        if d_nm == 200:
            A1_nv = alpha_circ_2x2(em_sic_nv, ep_sic_nv, V, 1.0 / 3.0, 1.0 / 3.0)
            A1_cr = alpha_circ_2x2(em_sic, ep_sic, V, 1.0 / 3.0, 1.0 / 3.0)
            M_nv_h, _ = torque_2x2_pos(wp_sic, Om_1, A1_nv, Gp_q, Gm_q, 1000.0, 300.0, False)
            M_cr_h, _ = torque_2x2_pos(wp_sic, Om_1, A1_cr, Gp_q, Gm_q, 1000.0, 300.0, False)
            M_nv_c, _ = torque_2x2_pos(wp_sic, Om_1, A1_nv, Gp_q, Gm_q, 300.0, 1000.0, False)
            M_cr_c, _ = torque_2x2_pos(wp_sic, Om_1, A1_cr, Gp_q, Gm_q, 300.0, 1000.0, False)
            print(f"       Sphere Coriolis suppression (QS Born, 200nm): NaiveHot={M_nv_h:+.3e} vs CorHot={M_cr_h:+.3e} ({M_nv_h/M_cr_h:.1f}x); "
                  f"Cold: Naive={M_nv_c:+.3e} vs Cor={M_cr_c:+.3e}")
            assert abs(M_nv_h / M_cr_h - 72.3) < 2.0 and M_nv_c > 0.0 and M_cr_c < 0.0

        for asp in [1.0, 3.0, 4.0]:
            Lx, Ly = depol_prolate(asp)
            A = alpha_circ_2x2(em_sic, ep_sic, V, Lx, Ly)
            M_eq, _ = torque_2x2_pos(wp_sic, Om_1, A, Gp_r, Gm_r, 300.0, 300.0, True)
            M_hot, _ = torque_2x2_pos(wp_sic, Om_1, A, Gp_r, Gm_r, 1000.0, 300.0, True)
            M_cold, _ = torque_2x2_pos(wp_sic, Om_1, A, Gp_r, Gm_r, 300.0, 1000.0, True)
            M_hot_q, _ = torque_2x2_pos(wp_sic, Om_1, A, Gp_q, Gm_q, 1000.0, 300.0, True)
            sic_results[(d_nm, asp)] = (M_eq, M_hot, M_cold, M_hot_q)
            print(f"       d={d_nm:3d}nm asp={asp:.1f}: Eq300={M_eq:+.3e} | Hot(1000,300)={M_hot:+.3e} (ret/qs={M_hot/M_hot_q:.3f}) | Cold(300,1000)={M_cold:+.3e} Nm")
        if d_nm == 266:
            Lx3, Ly3 = depol_prolate(3.0)
            unblock_266 = abs(sic_results[(266, 3.0)][1] / sic_results[(266, 1.0)][1])
            print(f"       Rod-vs-sphere Coriolis unblocking ratio at d=266nm (asp=3 vs asp=1): {unblock_266:.1f}x")
            assert unblock_266 > 95.0
            for T1_s, sh_pct, g_mul in [(500.0, -0.3, 1.3), (1000.0, -1.0, 2.5)]:
                ems, epss = eps_lorentz_rot(wp_sic, Om_1, EPS_INF_SIC, WT_SIC * (1.0 + sh_pct / 100.0), WL_SIC * (1.0 + sh_pct / 100.0), GAM_SIC * g_mul, True)
                M_soft, _ = torque_2x2_pos(wp_sic, Om_1, alpha_circ_2x2(ems, epss, V, Lx3, Ly3), Gp_r, Gm_r, T1_s, 300.0, True)
                print(f"       SiC thermal-softening check (266nm, T1={T1_s:.0f}K, {sh_pct:+.1f}%, gam x{g_mul:.1f}): M={M_soft:+.3e} Nm")
                assert M_soft < -1.0e-27

    assert abs(sic_results[(200, 3.0)][1] - (-1.778e-26)) / 1.778e-26 < 0.02
    assert abs(sic_results[(266, 3.0)][1] - (-1.309e-26)) / 1.309e-26 < 0.02
    assert abs(sic_results[(430, 3.0)][1] - (-3.647e-27)) / 3.647e-27 < 0.02
    assert sic_results[(200, 3.0)][2] > 1.65e-26

    # 4B. Single-crystal zincblende GaAs (exact zeta = +1, gamma inside (gamma_min, gamma_max)!)
    # Verified on BOTH single-Lorentz fit AND compact tabulated Franta et al. (2026) optical constants (300, 370, 440 K)
    print("\n  [4B] Single-crystal GaAs/GaAs (Class I, exact zeta=+1, Franta et al. 2026 measured T-dependent n,k):")
    e300, wt300_c, wl300_c, g300_c = GAAS_LOR_PARAMS[300]
    e370, wt370_c, wl370_c, g370_c = GAAS_LOR_PARAMS[370]
    e440, wt440_c, wl440_c, g440_c = GAAS_LOR_PARAMS[440]
    S300 = e300 * (wl300_c**2 - wt300_c**2)
    Lx3, Ly3 = depol_prolate(3.0)
    wx_g = np.sqrt(wt300_c**2 + Lx3 * S300 / (1.0 + Lx3 * (e300 - 1.0)))
    wy_g = np.sqrt(wt300_c**2 + Ly3 * S300 / (1.0 + Ly3 * (e300 - 1.0)))
    ws_g = np.sqrt((e300 * wl300_c**2 + wt300_c**2) / (e300 + 1.0))
    w0_g = np.sqrt(wt300_c**2 + S300 / (e300 - 1.0))
    a_g, b_g, c_g = ws_g - wy_g, ws_g - wx_g, w0_g - ws_g
    gmin_g = np.sqrt(a_g * b_g * c_g / (a_g + b_g + c_g))
    gmax_g = np.sqrt(a_g * b_g + b_g * c_g + c_g * a_g)
    print(f"       GaAs 300K (asp=3): gam={g300_c:.3f} cm^-1 INSIDE exact analytical window [{gmin_g:.2f}, {gmax_g:.2f}] cm^-1!")
    assert gmin_g < g300_c < gmax_g

    wp_g = np.linspace(222.0, 338.0, 5000) * CM1_TO_RAD
    em_g300, ep_g300 = eps_lorentz_rot(wp_g, Om_1, e300, wt300_c * CM1_TO_RAD, wl300_c * CM1_TO_RAD, g300_c * CM1_TO_RAD, True)
    em_g370, ep_g370 = eps_lorentz_rot(wp_g, Om_1, e370, wt370_c * CM1_TO_RAD, wl370_c * CM1_TO_RAD, g370_c * CM1_TO_RAD, True)
    em_g440, ep_g440 = eps_lorentz_rot(wp_g, Om_1, e440, wt440_c * CM1_TO_RAD, wl440_c * CM1_TO_RAD, g440_c * CM1_TO_RAD, True)
    em_g370_nv, ep_g370_nv = eps_lorentz_rot(wp_g, Om_1, e370, wt370_c * CM1_TO_RAD, wl370_c * CM1_TO_RAD, g370_c * CM1_TO_RAD, False)

    es_gl_p, es_gl_m = eps_gaas_lor(wp_g + Om_1, 300), eps_gaas_lor(wp_g - Om_1, 300)
    es_gt_p, es_gt_m = eps_gaas_tab(wp_g + Om_1, 300), eps_gaas_tab(wp_g - Om_1, 300)
    em_gt370, ep_gt370 = eps_gaas_tab(wp_g + Om_1, 370), eps_gaas_tab(wp_g - Om_1, 370)
    em_gt440, ep_gt440 = eps_gaas_tab(wp_g + Om_1, 440), eps_gaas_tab(wp_g - Om_1, 440)

    gaas_results = {}
    for d_nm in [200, 266, 300, 430]:
        d = d_nm * 1e-9
        Gp_l, _ = G_retarded_planar(wp_g + Om_1, es_gl_p, d, include_vac=True)
        Gm_l, _ = G_retarded_planar(wp_g - Om_1, es_gl_m, d, include_vac=True)
        Gp_t, _ = G_retarded_planar(wp_g + Om_1, es_gt_p, d, include_vac=True)
        Gm_t, _ = G_retarded_planar(wp_g - Om_1, es_gt_m, d, include_vac=True)
        M300, _ = torque_2x2_pos(wp_g, Om_1, alpha_circ_2x2(em_g300, ep_g300, V, Lx3, Ly3), Gp_l, Gm_l, 300.0, 300.0, True)
        M370_l, _ = torque_2x2_pos(wp_g, Om_1, alpha_circ_2x2(em_g370, ep_g370, V, Lx3, Ly3), Gp_l, Gm_l, 370.0, 300.0, True)
        M370_t, _ = torque_2x2_pos(wp_g, Om_1, alpha_circ_2x2(em_gt370, ep_gt370, V, Lx3, Ly3), Gp_t, Gm_t, 370.0, 300.0, True)
        M370_nv, _ = torque_2x2_pos(wp_g, Om_1, alpha_circ_2x2(em_g370_nv, ep_g370_nv, V, Lx3, Ly3), Gp_l, Gm_l, 370.0, 300.0, True)
        M440_l, _ = torque_2x2_pos(wp_g, Om_1, alpha_circ_2x2(em_g440, ep_g440, V, Lx3, Ly3), Gp_l, Gm_l, 440.0, 300.0, True)
        M440_t, _ = torque_2x2_pos(wp_g, Om_1, alpha_circ_2x2(em_gt440, ep_gt440, V, Lx3, Ly3), Gp_t, Gm_t, 440.0, 300.0, True)
        gaas_results[(d_nm, 3.0)] = (M300, M370_l, M370_t, M370_nv, M440_l, M440_t)
        print(f"       d={d_nm:3d}nm asp=3.0: Eq300={M300:+.3e} | RealT(370,300) Lor={M370_l:+.3e} Tab={M370_t:+.3e} (Naive={M370_nv:+.3e}) | RealT(440,300) Lor={M440_l:+.3e} Tab={M440_t:+.3e} Nm")
        assert M300 < 0.0 and M370_l > 0.0 and M370_t > 0.0 and M440_l > 0.0 and M440_t > 0.0 and M370_nv < 0.0
    # Sphere null control on GaAs at d=266nm (370K/300K):
    Gp_266l, _ = G_retarded_planar(wp_g + Om_1, es_gl_p, 266.0e-9, include_vac=True)
    Gm_266l, _ = G_retarded_planar(wp_g - Om_1, es_gl_m, 266.0e-9, include_vac=True)
    M370_sph, _ = torque_2x2_pos(wp_g, Om_1, alpha_circ_2x2(em_g370, ep_g370, V, 1.0 / 3.0, 1.0 / 3.0), Gp_266l, Gm_266l, 370.0, 300.0, True)
    print(f"       GaAs sphere control (d=266nm, asp=1.0, RealT 370/300): M={M370_sph:+.3e} Nm (< 0, no reversal!)")
    assert M370_sph < 0.0
    return sic_results, gaas_results


# =============================================================================
# MODULE 5: SCOPED T=0 ZERO-POINT FRICTION AUDIT (POINT 3 + ROSENBAUM 1980)
# =============================================================================
def run_module_5():
    print("\n" + "=" * 78)
    print("MODULE 5: SCOPED T=0 ZERO-POINT FRICTION AUDIT (POINT 3 + ROSENBAUM 1980)")
    print("=" * 78)

    a, d = 75.0e-9, 200.0e-9
    V = (4.0 / 3.0) * np.pi * (a**3)

    def ohmic_T0_T300(sig_SI, eps_bg, f_GHz):
        Om = 2.0 * np.pi * f_GHz * 1e9
        w0 = np.linspace(1e-4 * Om, (1.0 - 1e-4) * Om, 350)
        ep = eps_bg + 1j * sig_SI / (EPS0 * (Om - w0))
        es = eps_bg + 1j * sig_SI / (EPS0 * w0)
        ae = (a**3) * (ep - 1.0) / (ep + 2.0)
        am = alpha_m_mie_sphere(Om - w0, ep, a)
        Ge, Gh = G_em_retarded_lowfreq(w0, es, d)
        Me0 = -(2.0 * HBAR / np.pi) * np.trapezoid(np.imag(ae) * np.imag(Ge), w0)
        Mm0 = -(2.0 * HBAR / np.pi) * np.trapezoid(np.imag(am) * np.imag(Gh), w0)

        wt = np.geomspace(1e7, 2.5e14, 700)
        x = HBAR * wt / (KB * 300.0)
        neg_dn = np.where(x > 500.0, 0.0, (HBAR / (KB * 300.0)) / (4.0 * np.sinh(0.5 * x)**2))
        ept = eps_bg + 1j * sig_SI / (EPS0 * wt)
        aet = (a**3) * (ept - 1.0) / (ept + 2.0)
        amt = alpha_m_mie_sphere(wt, ept, a)
        Get, Ght = G_em_retarded_lowfreq(wt, ept, d)
        Me3 = -(4.0 * HBAR * Om / np.pi) * np.trapezoid(neg_dn * np.imag(aet) * np.imag(Get), wt)
        Mm3 = -(4.0 * HBAR * Om / np.pi) * np.trapezoid(neg_dn * np.imag(amt) * np.imag(Ght), wt)
        return Me0, Mm0, Me3, Mm3

    print("  [5A] Local-constitutive retarded E+H audit (sphere a=75nm, d=200nm, axis PERP):")
    t0_table = {}
    for label, sig, ebg, fG in [
        ("Au bulk (4.1e7 S/m)", 4.1e7, 1.0, 5.0),
        ("Al bulk (3.5e7 S/m)", 3.5e7, 1.0, 5.0),
        ("Graphite (1.0e5 S/m)", 1.0e5, 1.0, 5.0),
        ("Mott-scale metal (5e3 S/m, ebg=1)", 5.0e3, 1.0, 5.0),
        ("Si:P Mott scale (2e3 S/m, ebg=11.7)", 2.0e3, 11.7, 5.0),
        ("Sub-Mott Si:P (5e2 S/m, ebg=11.7)", 5.0e2, 11.7, 5.0),
        ("Sub-Mott Si:P (1e2 S/m, ebg=11.7)", 1.0e2, 11.7, 5.0),
        ("Sub-Mott Si:P (20 S/m, ebg=11.7)", 20.0, 11.7, 5.0),
        ("Screened opt Si (4.0 S/m, ebg=11.7)", 4.0, 11.7, 5.0),
        ("Hypoth. unscreened Drude (0.70 S/m)", 0.70, 1.0, 5.0),
    ]:
        Me0, Mm0, Me3, Mm3 = ohmic_T0_T300(sig, ebg, fG)
        t0_table[label] = (Me0, Mm0, Me3, Mm3)
        dec = np.log10(1e-27 / abs(Me0 + Mm0))
        print(f"       {label:36s}: T=0 [E={Me0:+.2e}, H={Mm0:+.2e}, Tot={Me0+Mm0:+.2e}] ({dec:+.2f} dec vs 1e-27) | T=300K={Me3+Mm3:+.2e}")

    ratio_si_screen = abs(t0_table["Hypoth. unscreened Drude (0.70 S/m)"][0] / t0_table["Screened opt Si (4.0 S/m, ebg=11.7)"][0])
    dec_si_opt = np.log10(1e-27 / abs(t0_table["Screened opt Si (4.0 S/m, ebg=11.7)"][0]))
    n_e_light = 0.70 / (QE * 0.14)
    N_e_light = n_e_light * V
    lam_D_300 = np.sqrt(EPS0 * 11.7 * KB * 300.0 / (n_e_light * QE**2))
    N_e_crit_sip = 3.74e24 * V  # n_c ~ 3.74e18 cm^-3 in bulk Si:P (Rosenbaum et al. 1980)
    print(f"  [5B] Screened-Si penalty: {ratio_si_screen:.1f}x -> optimal screened Si is {dec_si_opt:.2f} orders below 1e-27 Nm (NOT >=4 orders!)")
    print(f"       Lightly doped Si (0.70 S/m): N_e={N_e_light:.3f} (<1 electron), lambda_D={lam_D_300*1e9:.0f} nm >> a")
    print(f"       Critical Si:P near MIT (Rosenbaum 1980, n_c~3.74e18 cm^-3): N_e={N_e_crit_sip:.0f} electrons, but correlation length xi > a invalidates local Drude")
    assert 28.0 < ratio_si_screen < 33.0 and abs(dec_si_opt - 1.36) < 0.05

    Om_5 = 2.0 * np.pi * 5.0e9
    Im_a_sio2_mw = (a**3) * 3.0 * (3.8 * 1e-4) / ((3.8 + 2.0)**2)
    Im_rp_sio2_mw = 2.0 * (3.8 * 1e-4) / ((3.8 + 1.0)**2)
    M_sio2_T0_5G = -(2.0 * HBAR / np.pi) * Om_5 * Im_a_sio2_mw * Im_rp_sio2_mw / (2.0 * d)**3
    w0_5 = np.linspace(1e-3 * Om_5, (1.0 - 1e-3) * Om_5, 200)
    M_sic_T0_5G = -(2.0 * HBAR / np.pi) * np.trapezoid(
        (a**3) * np.imag((eps_sic_rest(Om_5 - w0_5) - 1.0) / (eps_sic_rest(Om_5 - w0_5) + 2.0))
        * np.imag((eps_sic_rest(w0_5) - 1.0) / (eps_sic_rest(w0_5) + 1.0)) / (2.0 * d)**3, w0_5
    )
    Om_6 = 2.0 * np.pi * 6.0e9
    M_2pe_sio2 = -(HBAR / np.pi) * 4.8e-43 * (2.0 * Om_6) * (Im_rp_sio2_mw / (2.0 * d)**3)**2
    M_2pe_opt = -(HBAR / np.pi) * 4.8e-43 * (2.0 * Om_6) * (0.5 / (2.0 * d)**3)**2
    print(f"  [5C] Dielectrics & 2-photon DCE (d=200nm): SiO2={M_sio2_T0_5G:+.2e}, SiC={M_sic_T0_5G:+.2e}, "
          f"2PE(SiO2)={M_2pe_sio2:+.2e}, 2PE(opt-Drude)={M_2pe_opt:+.2e} Nm")
    assert abs(M_sio2_T0_5G) < 5e-35 and abs(M_sic_T0_5G) < 1e-40 and abs(M_2pe_opt) < 1e-28


# =============================================================================
# MODULE 6: SELF-CONSISTENT RADIATIVE HEAT TRANSFER & PASSIVE STEADY STATE
# =============================================================================
def run_module_6():
    print("\n" + "=" * 78)
    print("MODULE 6: SELF-CONSISTENT RADIATIVE HEAT BALANCE & PASSIVE STEADY STATE")
    print("=" * 78)

    V = (4.0 / 3.0) * np.pi * (75.0e-9)**3
    Lx3, Ly3 = depol_prolate(3.0)
    Om_1 = 2.0 * np.pi * 1.0e9

    w_sic_h = np.concatenate([np.linspace(1.0e13, 1.35e14, 300), np.linspace(1.35e14, 2.05e14, 3000), np.linspace(2.05e14, 5.5e14, 300)])
    w_gaas_h = np.concatenate([np.linspace(1.0e13, 4.2e13, 250), np.linspace(4.2e13, 6.2e13, 2500), np.linspace(6.2e13, 3.0e14, 250)])
    w_sio2_h = np.linspace(3.5e13, 4.5e14, 3000)

    for mat_name, eps_fn, wg, rho_m, cp_m, T_hot in [
        ("3C-SiC", eps_sic_rest, w_sic_h, 3210.0, 750.0, 1000.0),
        ("GaAs", lambda w: eps_gaas_lor(w, 300), w_gaas_h, 5317.0, 330.0, 370.0),
        ("a-SiO2", eps_sio2_kitamura, w_sio2_h, 2200.0, 1000.0, 1000.0),
    ]:
        ew = eps_fn(wg)
        ImG0 = (2.0 / 3.0) * (wg / C)**3
        ax = V / (4.0 * np.pi) * (ew - 1.0) / (1.0 + Lx3 * (ew - 1.0))
        ay = V / (4.0 * np.pi) * (ew - 1.0) / (1.0 + Ly3 * (ew - 1.0))
        C_th = rho_m * V * cp_m
        print(f"  [6] {mat_name:6s} nanorod (a_eq=75nm, asp=3.0, C_th={C_th:.2e} J/K, T_hot={T_hot:.0f}K):")
        for d_nm in [200, 266, 300, 430]:
            d = d_nm * 1e-9
            Gpar, Gzz = G_retarded_planar(wg, ew, d, include_vac=False)
            K_nf = (np.imag(ax) * np.imag(Gpar) / np.abs(1.0 - ax * (Gpar + 1j * ImG0))**2
                    + np.imag(ay) * np.imag(Gpar) / np.abs(1.0 - ay * (Gpar + 1j * ImG0))**2
                    + np.imag(ay) * np.imag(Gzz) / np.abs(1.0 - ay * (Gzz + 1j * ImG0))**2)
            K_ff = (np.imag(ax) / np.abs(1.0 - ax * (Gpar + 1j * ImG0))**2
                    + np.imag(ay) / np.abs(1.0 - ay * (Gpar + 1j * ImG0))**2
                    + np.imag(ay) / np.abs(1.0 - ay * (Gzz + 1j * ImG0))**2) * ImG0

            def P_parts(T1, T0, Tenv):
                n1, n0, ne = bose_safe(wg, T1), bose_safe(wg, T0), bose_safe(wg, Tenv)
                return ((2.0 * HBAR / np.pi) * np.trapezoid(wg * (n1 - n0) * K_nf, wg),
                        (2.0 * HBAR / np.pi) * np.trapezoid(wg * (n1 - ne) * K_ff, wg))

            Pnf, Pff = P_parts(T_hot, 300.0, 300.0)
            Pnf_p, Pff_p = P_parts(T_hot + 5.0, 300.0, 300.0)
            tau_th = C_th / (((Pnf_p + Pff_p) - (Pnf + Pff)) / 5.0)
            T1_ss = brentq(lambda T: sum(P_parts(T, T_hot, 300.0)), 300.5, T_hot - 1e-4)
            print(f"      d={d_nm:3d}nm: P_req({T_hot:.0f}/300)={Pnf+Pff:.2e} W (NF/FF={Pnf/Pff:.1f}x, tau_th={tau_th*1e3:.2f} ms) | Passive T1_ss={T1_ss:.2f} K")
            if mat_name == "3C-SiC" and d_nm == 430:
                wp_c = np.linspace(1.25e14, 2.15e14, 5000)
                em_c, ep_c = eps_lorentz_rot(wp_c, Om_1, EPS_INF_SIC, WT_SIC, WL_SIC, GAM_SIC, True)
                A_c = alpha_circ_2x2(em_c, ep_c, V, Lx3, Ly3)
                Gp_c, _ = G_retarded_planar(wp_c + Om_1, eps_sic_rest(wp_c + Om_1), d, include_vac=True)
                Gm_c, _ = G_retarded_planar(wp_c - Om_1, eps_sic_rest(wp_c - Om_1), d, include_vac=True)
                M_pass, _ = torque_2x2_pos(wp_c, Om_1, A_c, Gp_c, Gm_c, T1_ss, 1000.0, True)
                M_eq1000, _ = torque_2x2_pos(wp_c, Om_1, A_c, Gp_c, Gm_c, 1000.0, 1000.0, True)
                print(f"      -> 3C-SiC d=430nm passive steady-state torque (P_abs=0): M_eq(1000)={M_eq1000:+.3e} -> M_ss({T1_ss:.1f}K, 1000K)={M_pass:+.3e} Nm (SPONTANEOUS SPIN-UP!)")
                assert M_eq1000 < 0.0 and M_pass > 0.0


# =============================================================================
# MODULE 7: STABILITY (PULL-IN, FRACTURE), FINITE-SIZE BOUNDS, NOISE & SNR
# =============================================================================
def run_module_7(sic_results, gaas_results, sio2_micro_res):
    print("\n" + "=" * 78)
    print("MODULE 7: PULL-IN, FRACTURE, FINITE-SIZE BOUNDS, NOISE & SNR BUDGET")
    print("=" * 78)

    a_eq = 75.0e-9
    V = (4.0 / 3.0) * np.pi * (a_eq**3)
    asp = 3.0
    a_L, a_S = a_eq * (asp**(2.0 / 3.0)), a_eq * (asp**(-1.0 / 3.0))
    Lx3, Ly3 = depol_prolate(asp)

    # 7A. Lifshitz Casimir-Polder pull-in limits
    wt_gaas = GAAS_LOR_PARAMS[300][1] * CM1_TO_RAD
    def eps_imag_sio2(xi):
        return 1.0 + 1.69 / (1.0 + (xi / 2.093e14)**2) + 1.098 / (1.0 + (xi / 2.033e16)**2)
    def eps_imag_sic(xi):
        return 1.0 + 3.285 / (1.0 + (xi / WT_SIC)**2) + 5.70 / (1.0 + (xi / 1.33e16)**2)
    def eps_imag_gaas(xi):
        return 1.0 + 2.02 / (1.0 + (xi / wt_gaas)**2) + 9.88 / (1.0 + (xi / (3.5 * EV / HBAR))**2)

    t_lag, w_lag = np.polynomial.laguerre.laggauss(48)
    xi_grid = np.geomspace(1e11, 2e17, 300)

    def U_cp_rod(d, eps_fn):
        eps = eps_fn(xi_grid)
        ax = V / (4.0 * np.pi) * (eps - 1.0) / (1.0 + Lx3 * (eps - 1.0))
        ay = V / (4.0 * np.pi) * (eps - 1.0) / (1.0 + Ly3 * (eps - 1.0))
        xi_2d, eps_2d = xi_grid[:, None], eps[:, None]
        kap = xi_2d / C + t_lag[None, :] / (2.0 * d)
        kap_s = np.sqrt(kap**2 + (eps_2d - 1.0) * (xi_2d / C)**2)
        rs, rp = (kap - kap_s) / (kap + kap_s), (eps_2d * kap - kap_s) / (eps_2d * kap + kap_s)
        ef = np.exp(-2.0 * xi_2d * d / C)
        Gpar = 0.5 / (2.0 * d) * np.sum(w_lag[None, :] * ef * (-(xi_2d / C)**2 * rs + (kap**2) * rp), axis=1)
        Gzz = 1.0 / (2.0 * d) * np.sum(w_lag[None, :] * ef * ((kap**2) - (xi_2d / C)**2) * rp, axis=1)
        return -(HBAR / (2.0 * np.pi)) * np.trapezoid((ax + ay) * Gpar + ay * Gzz, xi_grid)

    def k_cp_rod(d, eps_fn):
        dd = 1.0e-9
        return -(U_cp_rod(d + dd, eps_fn) - 2.0 * U_cp_rod(d, eps_fn) + U_cp_rod(d - dd, eps_fn)) / (dd**2)

    k_z_sw, k_z_fs = 1.697e-5, 3.0e-7
    print("  [7A] Exact Lifshitz Casimir-Polder pull-in limits (asp=3.0 flat nanorod):")
    for label, efn in [("3C-SiC", eps_imag_sic), ("GaAs  ", eps_imag_gaas), ("a-SiO2", eps_imag_sio2)]:
        k266 = k_cp_rod(266.0e-9, efn)
        d_pi_sw = brentq(lambda d: k_cp_rod(d, efn) - k_z_sw, 55.0e-9, 250.0e-9)
        d_pi_fs = brentq(lambda d: k_cp_rod(d, efn) - k_z_fs, 80.0e-9, 350.0e-9)
        print(f"       {label}: |dF/dd|(266nm)={k266:.2e} N/m ({k266/k_z_sw:.2e} k_z_sw) | d_pullin(SW)={d_pi_sw*1e9:.1f} nm, d_pullin(FS)={d_pi_fs*1e9:.1f} nm")
        assert d_pi_sw < 115.0e-9

    # 7B. Finite-size multipolar correction bound
    u_g, w_g = np.polynomial.legendre.leggauss(40)
    x_pts, wt_pts = a_L * u_g, 0.75 * (1.0 - u_g**2) * w_g
    dx, W2 = x_pts[:, None] - x_pts[None, :], wt_pts[:, None] * wt_pts[None, :]
    print("  [7B] Finite-size multipolar correction factor (flat-spinning asp=3.0 rod, a_L=156nm, a_S=52nm):")
    for d_nm in [200, 266, 300, 430]:
        d = d_nm * 1e-9
        R2 = dx**2 + (2.0 * d)**2
        F_avg = 0.5 * (np.sum(W2 * ((2.0 * d)**3) * ((2.0 * d)**2 - 2.0 * dx**2) / (R2**2.5))
                       + np.sum(W2 * ((2.0 * d)**3) / (R2**1.5)))
        F_vert = 1.0 + 2.4 * (a_S / (2.0 * d))**2
        comb = F_avg * F_vert
        print(f"       d={d_nm:3d}nm (z_gap={d_nm-a_S*1e9:.1f}nm): F_horiz={F_avg:.3f}, F_vert={F_vert:.3f}, combined={comb:.3f} ({(comb-1)*100:+.1f}%)")

    # 7C. Complete Noise, Fracture, Electrostatic Backgrounds & SNR=5 Integration Times
    print("  [7C] Complete Noise, Fracture, Electrostatic Backgrounds & SNR=5 Integration Times:")
    m_gas, T_gas, f_acc = 28.0 * AMU, 300.0, 0.9
    beta = (2.0 * a_L) / a_S
    geom_fac = (1.0 / 6.0 + 1.0 / (8.0 * beta**3)) + f_acc * (
        (np.pi - 2.0) / 48.0 + 1.0 / (8.0 * beta) + 1.0 / (8.0 * beta**2) + (np.pi - 4.0) / (64.0 * beta**3)
    )
    lam_opt = 1550.0e-9
    k0_opt, w_opt = 2.0 * np.pi / lam_opt, 2.0 * np.pi * C / lam_opt

    configs = [
        ("Platform A: 3C-SiC rod (Class I, primary)", 3210.0, 2.58, 15.0e9, 9.7, 1.0e11,
         [(266, 1.0, sic_results[(266, 3.0)][1] - sic_results[(266, 3.0)][0], "300->1000K"),
          (266, 3.0, 3.0 * (sic_results[(266, 3.0)][1] - sic_results[(266, 3.0)][0]), "300->1000K"),
          (430, 1.0, sic_results[(430, 3.0)][1] - sic_results[(430, 3.0)][0], "300->1000K"),
          (430, 3.0, 3.0 * (sic_results[(430, 3.0)][1] - sic_results[(430, 3.0)][0]), "300->1000K")]),
        ("Platform B: GaAs rod (Class I, RT-sub sign reversal)", 5317.0, 3.3711, 5.0e9, 12.9, 2.0e10,
         [(200, 1.5, 1.5 * (gaas_results[(200, 3.0)][1] - gaas_results[(200, 3.0)][0]), "300->370K realT"),
          (266, 1.5, 1.5 * (gaas_results[(266, 3.0)][1] - gaas_results[(266, 3.0)][0]), "300->370K realT")]),
        ("Reference: a-SiO2 rod (Class II, dissipative baseline)", 2200.0, 1.45, 6.0e9, 3.8, 1.0e11,
         [(266, 1.0, sio2_micro_res[(266, 3.0)][1] - sio2_micro_res[(266, 3.0)][0], "300->1000K Bell-Dean"),
          (266, 3.0, 3.0 * (sio2_micro_res[(266, 3.0)][1] - sio2_micro_res[(266, 3.0)][0]), "300->1000K Bell-Dean")]),
    ]
    for name, rho_m, n_opt, sig_UTS, eps_dc, I_opt, runs in configs:
        m_p = rho_m * V
        I_perp = 0.2 * m_p * (a_L**2 + a_S**2)
        f_max = np.sqrt(4.0 * sig_UTS / (rho_m * a_L**2)) / (2.0 * np.pi)
        f_r_1e10 = np.pi * a_S * ((2.0 * a_L)**3) * (1e-10 * TORR_TO_PA) * np.sqrt(2.0 * m_gas / (np.pi * KB * T_gas)) * geom_fac
        SM_gas_1e10 = np.sqrt(4.0 * KB * T_gas * f_r_1e10)
        SM_gas_1e8 = 10.0 * SM_gas_1e10
        M_gas_1e10_1G = f_r_1e10 * (2.0 * np.pi * 1.0e9)

        eps_opt = n_opt**2
        ax_SI = EPS0 * V * (eps_opt - 1.0) / (1.0 + Lx3 * (eps_opt - 1.0))
        ay_SI = EPS0 * V * (eps_opt - 1.0) / (1.0 + Ly3 * (eps_opt - 1.0))
        Jp = I_opt / (HBAR * w_opt)
        SM_rec = np.sqrt((16.0 * np.pi / 3.0) * Jp * (k0_opt**2 / (4.0 * np.pi * EPS0))**2 * ((ax_SI - ay_SI)**2) * (HBAR**2))
        SM_tot_1e10 = np.sqrt(SM_gas_1e10**2 + SM_rec**2)
        SM_tot_1e8 = np.sqrt(SM_gas_1e8**2 + SM_rec**2)

        tan_d = 1.0e-4
        p0 = 100.0 * QE * 1e-9
        Im_rp_dc = 2.0 * eps_dc * tan_d / ((eps_dc + 1.0)**2)
        M_dip_266 = (p0**2) / (4.0 * np.pi * EPS0 * (2.0 * 266.0e-9)**3) * Im_rp_dc
        eps_dc_c = eps_dc * (1.0 + 1j * tan_d)
        Im_ax_G = np.imag(V / (4.0 * np.pi) * (eps_dc_c - 1.0) / (1.0 + Lx3 * (eps_dc_c - 1.0)))
        Im_ay_G = np.imag(V / (4.0 * np.pi) * (eps_dc_c - 1.0) / (1.0 + Ly3 * (eps_dc_c - 1.0)))
        M_patch_266 = 2.0 * np.pi * EPS0 * ((10.0e-3 / 266.0e-9)**2) * (Im_ax_G + Im_ay_G)

        print(f"\n       {name}: m={m_p:.2e} kg, I_perp={I_perp:.2e} kg m^2, f_max={f_max/1e9:.2f} GHz (I_opt={I_opt:.0e} W/m^2)")
        print(f"       Noise PSD: S_M_rec={SM_rec:.2e}, S_M_tot(1e-10)={SM_tot_1e10:.2e}, S_M_tot(1e-8)={SM_tot_1e8:.2e} Nm/rtHz")
        print(f"       Backgrounds @ 266nm: M_gas(1e-10,1G)={M_gas_1e10_1G:.2e}, M_dip={M_dip_266:.2e}, M_patch={M_patch_266:.2e} Nm")
        for d_nm, f_GHz, dM, lbl in runs:
            df_dot = dM / (2.0 * np.pi * I_perp)
            t10 = 25.0 * (SM_tot_1e10 / abs(dM))**2
            t8 = 25.0 * (SM_tot_1e8 / abs(dM))**2
            print(f"         d={d_nm}nm f={f_GHz:.1f}GHz ({lbl}): DeltaM={dM:+.3e} Nm (df/dt={df_dot:+.2e} Hz/s) | tau(SNR=5): {t10:.2f}s (1e-10), {t8:.2f}s (1e-8 Torr)")
            if "3C-SiC" in name and d_nm == 266 and f_GHz == 3.0:
                assert t10 < 0.1
            if "GaAs" in name:
                assert dM > 0.0
            if "a-SiO2" in name:
                assert dM < 0.0


def main():
    t0 = time.time()
    print("PC-006632 SELF-CONTAINED VERIFICATION SUITE (REVISION ROUND 2)")
    run_module_1()
    run_module_2()
    sio2_micro_res = run_module_3()
    sic_res, gaas_res = run_module_4()
    run_module_5()
    run_module_6()
    run_module_7(sic_res, gaas_res, sio2_micro_res)
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {dt:.1f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
