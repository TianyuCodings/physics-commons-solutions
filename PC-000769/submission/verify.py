#!/usr/bin/env python3
"""
Verification script for PC-000769:
"What triggers the loss of equilibrium in solar eruptions?"

Self-contained Python 3 verification using ONLY standard library, numpy, and scipy.
Reproduces and verifies every analytical theorem, asymptotic limit, numerical
bifurcation boundary, coupled dynamical ODE timing discriminant, and empirical
cross-catalog test reported in SOLUTION.md.
"""

import math
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize_scalar
from scipy import stats

# =============================================================================
# PART 0: EXACT VARIATIONAL LINE-TIED MIRROR-IMAGE PARTIAL-TORUS KERNEL
# =============================================================================
_GL_X, _GL_W = np.polynomial.legendre.leggauss(120)


def R_of_Z(Z, S0=1.0):
    """Major curvature radius R = (Z^2 + S0^2)/(2 Z) of circular arc."""
    return (Z * Z + S0 * S0) / (2.0 * Z)


def Theta_of_Z(Z, S0=1.0):
    """Smooth fractional torus number Theta(zeta) = (2/pi) arctan(zeta)."""
    return (2.0 / np.pi) * np.arctan(Z / S0)


def L_arc(Z, S0=1.0):
    """Arc length L_arc = 2 pi R Theta = 2 S0 ((zeta^2+1)/zeta) arctan(zeta)."""
    zeta = Z / S0
    return 2.0 * S0 * (zeta * zeta + 1.0) / zeta * np.arctan(zeta)


def A_sigma(Z, S0=1.0):
    """Coronal window area A_Sigma(Z) bounded by circular arc C+ and [-S0, S0]."""
    zeta = Z / S0
    R = R_of_Z(Z, S0)
    return 2.0 * R * R * np.arctan(zeta) - S0 * (S0 * S0 - Z * Z) / (2.0 * Z)


def dA_sigma_dZ(Z, S0=1.0):
    """Exact derivative dA_Sigma/dZ = R(Z) * dL_arc/dZ."""
    zeta = Z / S0
    return S0 * (zeta * zeta + 1.0) / zeta * (
        ((zeta * zeta - 1.0) / (zeta * zeta)) * np.arctan(zeta) + 1.0 / zeta
    )


def dL_arc_dZ(Z, S0=1.0):
    """Exact derivative dL_arc/dZ = 2 [((zeta^2-1)/zeta^2) arctan(zeta) + 1/zeta]."""
    zeta = Z / S0
    return 2.0 * (((zeta * zeta - 1.0) / (zeta * zeta)) * np.arctan(zeta) + 1.0 / zeta)


def L_cor_exact(Z, a, S0=1.0, l_i=0.5):
    """
    Exact coronal half-space self-inductance L_cor / mu_0 of line-tied circular arc C+
    closed by its photospheric mirror image C- across z = 0 (enforcing Delta B_z|_{z=0} = 0).
    Uses Maxwell/Landau-Lifshitz thin-wire cutoff s_cut = (a/2) exp(-l_i/2) with
    analytical singularity extraction on C+ and smooth Gauss-Legendre quadrature on C+ x C-.
    """
    zeta = Z / S0
    R = R_of_Z(Z, S0)
    zc = Z - R
    phi_max = 2.0 * np.arctan(zeta)
    s_cut = 0.5 * a * np.exp(-0.5 * l_i)
    phi_cut = s_cut / R
    u_max = 2.0 * phi_max

    # Self-inductance of C+ (1D reduced integral with exact log singularity extraction)
    analytic_sing = 2.0 * phi_max * np.log(u_max / phi_cut) - (u_max - phi_cut)
    u = 0.5 * (u_max - phi_cut) * _GL_X + 0.5 * (u_max + phi_cut)
    wu = 0.5 * (u_max - phi_cut) * _GL_W
    reg_vals = (u_max - u) * (1.0 / (2.0 * np.sin(0.5 * u)) - np.sin(0.5 * u)) - (
        u_max / u - 1.0
    )
    I_self = (R / (2.0 * np.pi)) * (analytic_sing + np.sum(wu * reg_vals))

    # Mutual inductance between C+ and mirror image C-
    p = phi_max * _GL_X
    wp = phi_max * _GL_W
    P1, P2 = np.meshgrid(p, p, indexing="ij")
    W = np.outer(wp, wp)
    dx = R * (np.sin(P1) - np.sin(P2))
    dz = 2.0 * zc + R * (np.cos(P1) + np.cos(P2))
    dist = np.sqrt(dx * dx + dz * dz + s_cut * s_cut)
    dot = -R * R * np.cos(P1 + P2)
    I_mut = (1.0 / (4.0 * np.pi)) * np.sum(W * dot / dist)
    return I_self + I_mut


def L_cor_thick(Z, a, S0=1.0, l_i=0.5):
    """Finite-(a/R)^2 thick-torus correction to coronal half-space inductance,
    matching the Maxwell-Wien-Rosa uniform-current circular-ring expansion
    L_full/(mu0 R) = ln(8R/a) - 7/4 + (a/R)^2 [ln(8R/a) + 1/3] / 8."""
    R = R_of_Z(Z, S0)
    La = L_arc(Z, S0)
    dL_fin = (La / (16.0 * np.pi)) * ((a / R) ** 2) * (np.log(8.0 * R / a) + 1.0 / 3.0)
    return L_cor_exact(Z, a, S0, l_i) + dL_fin


def compute_master_ncrit_thick(zeta, a_over_Z=0.1, l_i=0.5, n_a=1.0):
    """Master critical decay index evaluated with finite-(a/R)^2 thick-torus inductance."""
    S0 = 1.0
    Z = zeta * S0
    a = a_over_Z * Z
    eZ = 1e-4 * Z
    ea = 1e-4 * a
    L0 = L_cor_thick(Z, a, S0, l_i)
    Lp = L_cor_thick(Z + eZ, a, S0, l_i)
    Lm = L_cor_thick(Z - eZ, a, S0, l_i)
    dLdZ = (Lp - Lm) / (2.0 * eZ)
    d2LdZ2 = (Lp - 2.0 * L0 + Lm) / (eZ * eZ)
    dLda = (L_cor_thick(Z, a + ea, S0, l_i) - L_cor_thick(Z, a - ea, S0, l_i)) / (2.0 * ea)

    def Kt_fn(Zv):
        return (1.0 / (8.0 * np.pi * R_of_Z(Zv, S0))) * dA_sigma_dZ(Zv, S0)

    Kt0 = Kt_fn(Z)
    dKt_dZ = (Kt_fn(Z + eZ) - Kt_fn(Z - eZ)) / (2.0 * eZ)
    K0 = 0.5 * dLdZ - Kt0
    dK_dZ = 0.5 * d2LdZ2 - dKt_dZ
    dLdZ_ap = (L_cor_thick(Z + eZ, a + ea, S0, l_i) - L_cor_thick(Z - eZ, a + ea, S0, l_i)) / (2.0 * eZ)
    dLdZ_am = (L_cor_thick(Z + eZ, a - ea, S0, l_i) - L_cor_thick(Z - eZ, a - ea, S0, l_i)) / (2.0 * eZ)
    dK_da = 0.5 * (dLdZ_ap - dLdZ_am) / (2.0 * ea)
    dAp = dA_sigma_dZ(Z, S0)
    d2A = (dA_sigma_dZ(Z + eZ, S0) - dA_sigma_dZ(Z - eZ, S0)) / (2.0 * eZ)
    sigma_Ap = Z * d2A / dAp
    n_I = Z * (0.5 * dLdZ + Kt0) / (L0 - n_a * a * dLda)
    return sigma_Ap - (Z / K0) * dK_dZ + (1.0 - n_a * (a / K0) * dK_da) * n_I


def Phi_ex_exact(Z, Bs_func, S0=1.0):
    """Exact external strapping flux Phi_ex(Z) = int_0^Z Bs(z) w(z; Z, S0) dz."""
    t = 0.25 * np.pi * (_GL_X + 1.0)
    wt = 0.25 * np.pi * _GL_W
    s = np.sin(t)
    c = np.cos(t)
    z = Z * s * s
    Bs = np.array([Bs_func(zv) for zv in z])
    return np.sum(wt * Bs * 4.0 * (Z ** 1.5) * s * c * c * np.sqrt(Z * s * s + S0 * S0 / Z))


def E_exact(Z, Bs_func, S0=1.0):
    """Exact generalized strapping force coeff E(Z) = dPhi_ex/dZ = B_bar_s(Z) dA_Sigma/dZ."""
    t = 0.25 * np.pi * (_GL_X + 1.0)
    wt = 0.25 * np.pi * _GL_W
    s = np.sin(t)
    z = Z * s * s
    Bs = np.array([Bs_func(zv) for zv in z])
    return np.sum(
        wt * Bs * 2.0 * (Z ** 1.5) * (1.0 + (S0 / Z) ** 2) * (s ** 3)
        / np.sqrt(Z * s * s + S0 * S0 / Z)
    )


def compute_master_ncrit(zeta, a_over_Z=0.1, l_i=0.5, gamma_g=0.0, n_a=None, Lambda_t=1.0, dlnLam_dlnZ=0.0):
    """
    Exact Master Generalized Critical Decay Index n_bar_crit(zeta, a/Z, l_i, gamma_g, Lambda_t, dlnLam/dlnZ).
    If n_a is None, uses exact Bennett-pinch guide-field law n_a = 1 / (1 + 2 gamma_g^2).
    """
    if n_a is None:
        n_a = 1.0 / (1.0 + 2.0 * gamma_g * gamma_g)
    S0 = 1.0
    Z = zeta * S0
    a = a_over_Z * Z
    eZ = 1e-4 * Z
    ea = 1e-4 * a

    L0 = L_cor_exact(Z, a, S0, l_i)
    Lp = L_cor_exact(Z + eZ, a, S0, l_i)
    Lm = L_cor_exact(Z - eZ, a, S0, l_i)
    dLdZ = (Lp - Lm) / (2.0 * eZ)
    d2LdZ2 = (Lp - 2.0 * L0 + Lm) / (eZ * eZ)

    dLda = (L_cor_exact(Z, a + ea, S0, l_i) - L_cor_exact(Z, a - ea, S0, l_i)) / (2.0 * ea)

    def Kt_fn(Zv):
        return (Lambda_t / (8.0 * np.pi * R_of_Z(Zv, S0))) * dA_sigma_dZ(Zv, S0)

    Kt0 = Kt_fn(Z)
    dKt_dZ = (Kt_fn(Z + eZ) - Kt_fn(Z - eZ)) / (2.0 * eZ)
    K0 = 0.5 * dLdZ - Kt0
    dK_dZ = 0.5 * d2LdZ2 - dKt_dZ

    dLdZ_ap = (L_cor_exact(Z + eZ, a + ea, S0, l_i) - L_cor_exact(Z - eZ, a + ea, S0, l_i)) / (2.0 * eZ)
    dLdZ_am = (L_cor_exact(Z + eZ, a - ea, S0, l_i) - L_cor_exact(Z - eZ, a - ea, S0, l_i)) / (2.0 * eZ)
    dK_da = 0.5 * (dLdZ_ap - dLdZ_am) / (2.0 * ea)

    dAp = dA_sigma_dZ(Z, S0)
    d2A = (dA_sigma_dZ(Z + eZ, S0) - dA_sigma_dZ(Z - eZ, S0)) / (2.0 * eZ)
    sigma_Ap = Z * d2A / dAp

    n_I = Z * (0.5 * dLdZ + Kt0) / (L0 - n_a * a * dLda)
    n_geom = sigma_Ap - (Z / K0) * dK_dZ
    n_ind = (1.0 - n_a * (a / K0) * dK_da) * n_I
    dn_FT = (Kt0 / K0) * dlnLam_dlnZ
    return n_geom + n_ind + dn_FT, n_geom, n_ind, Kt0 / K0, n_I


# =============================================================================
# EMBEDDED REAL OBSERVATIONAL CATALOGS (EXTRACTED VERBATIM FROM OPENED ARXIV SOURCES)
# =============================================================================
JING_2018 = [
    (1, '2011-02-13T17:38', 'M6.6', 11158, 'E', 1.1, 5.4, 18.6, 0.58, 0.39),
    (2, '2011-02-15T01:56', 'X2.2', 11158, 'E', 2.6, 13.1, 28.4, 0.86, 0.62),
    (3, '2011-03-09T23:23', 'X1.5', 11166, 'C', 2.2, 12.8, 33.9, 0.62, 0.73),
    (4, '2011-07-30T02:09', 'M9.3', 11261, 'C', 1.1, 7.1, 20.0, 0.45, 0.47),
    (5, '2011-08-03T13:48', 'M6.0', 11261, 'E', 2.1, 18.1, 54.8, 1.28, 0.73),
    (6, '2011-09-06T01:50', 'M5.3', 11283, 'E', 0.8, 10.7, 35.7, 0.86, 0.63),
    (7, '2011-09-06T22:20', 'X2.1', 11283, 'E', 1.0, 22.2, 35.9, 0.98, 0.98),
    (8, '2011-10-02T00:50', 'M3.9', 11305, 'C', 1.0, 7.6, 21.5, 0.63, 0.55),
    (9, '2012-01-23T03:59', 'M8.7', 11402, 'E', 3.0, 19.4, 31.1, 0.79, 1.08),
    (10, '2012-03-07T00:24', 'X5.4', 11429, 'E', 9.3, 14.4, 30.0, 0.89, 0.62),
    (11, '2012-03-09T03:53', 'M6.3', 11429, 'E', 6.8, 10.6, 65.6, 0.78, 0.78),
    (12, '2012-07-02T10:52', 'M5.6', 11515, 'E', 1.4, 12.6, 33.0, 0.6, 1.44),
    (13, '2012-07-12T16:49', 'X1.4', 11520, 'E', 5.8, 9.3, 32.8, 0.51, 0.81),
    (14, '2013-04-11T07:16', 'M6.5', 11719, 'E', 0.5, 13.5, 37.0, 0.61, 0.92),
    (15, '2013-10-24T00:30', 'M9.3', 11877, 'E', 1.5, 8.3, 30.2, 0.18, 0.99),
    (16, '2013-11-01T19:53', 'M6.3', 11884, 'C', 1.2, 8.3, 34.6, 0.7, 1.15),
    (17, '2013-11-03T05:22', 'M4.9', 11884, 'C', 0.9, 8.8, 19.2, 0.53, 0.81),
    (18, '2013-11-05T22:12', 'X3.3', 11890, 'E', 1.9, 7.7, 29.0, 0.31, 0.54),
    (19, '2013-11-08T04:26', 'X1.1', 11890, 'E', 1.1, 8.3, 20.1, 0.28, 0.59),
    (20, '2014-01-07T18:32', 'X1.2', 11944, 'E', 6.0, 19.9, 97.4, 0.61, 0.84),
    (21, '2014-02-02T09:31', 'M4.4', 11967, 'C', 6.7, 7.8, 31.0, 0.43, 0.66),
    (22, '2014-02-04T04:00', 'M5.2', 11967, 'C', 6.3, 8.0, 20.5, 0.67, 0.67),
    (23, '2014-03-29T17:48', 'X1.1', 12017, 'E', 1.5, 7.9, 36.9, 0.73, 1.26),
    (24, '2014-04-18T13:03', 'M7.3', 12036, 'E', 3.1, 25.8, 38.2, 1.07, 0.75),
    (25, '2014-09-10T17:45', 'X1.6', 12158, 'E', 2.6, 8.2, 46.2, 0.42, 0.49),
    (26, '2014-10-22T14:28', 'X1.6', 12192, 'C', 22.8, 5.5, 35.0, 0.22, 0.72),
    (27, '2014-10-24T21:41', 'X3.1', 12192, 'C', 29.2, 23.8, 101.6, 0.7, 0.97),
    (28, '2014-11-07T17:26', 'X1.6', 12205, 'E', 4.2, 7.7, 44.7, 0.66, 1.03),
    (29, '2014-12-04T18:25', 'M6.1', 12222, 'C', 0.7, 12.9, 55.4, 0.56, 1.05),
    (30, '2014-12-17T04:51', 'M8.7', 12242, 'E', 5.9, 27.5, 64.6, 1.34, 0.71),
    (31, '2014-12-18T21:58', 'M6.9', 12241, 'E', 2.2, 43.6, 36.9, 1.57, 1.08),
    (32, '2014-12-20T00:28', 'X1.8', 12242, 'E', 11.8, 10.6, 41.7, 0.65, 0.91),
    (33, '2015-03-12T14:08', 'M4.2', 12297, 'C', 2.9, 3.2, 25.0, 0.36, 0.54),
    (34, '2015-06-22T18:23', 'M6.5', 12371, 'E', 6.9, 12.2, 44.2, 0.92, 1.14),
    (35, '2015-06-25T08:16', 'M7.9', 12371, 'E', 6.9, 20.1, 42.2, 0.74, 0.93),
    (36, '2015-09-28T14:58', 'M7.6', 12422, 'C', 1.7, 10.3, 42.7, 0.44, 0.74),
    (37, '2017-09-04T20:33', 'M5.5', 12673, 'E', 5.4, 2.4, 16.9, 0.8, 0.7),
    (38, '2017-09-06T12:02', 'X9.3', 12673, 'E', 1.3, 5.0, 18.5, 0.63, 0.79),
]

DUAN_2019 = [
    (1, '2011-02-13T17:38', 'M6.6', 11158, 'E', 0.76, 0.99),
    (2, '2011-02-15T01:56', 'X2.2', 11158, 'E', 1.52, 0.98),
    (3, '2011-03-09T23:23', 'X1.5', 11166, 'C', -1.75, 0.5),
    (4, '2011-07-30T02:09', 'M9.3', 11261, 'C', -0.88, 0.51),
    (5, '2011-08-03T13:48', 'M6.0', 11261, 'E', 2.45, 1.4),
    (6, '2011-09-06T01:50', 'M5.3', 11283, 'E', 0.92, 0.52),
    (7, '2011-09-06T22:20', 'X2.1', 11283, 'E', 1.02, 1.65),
    (8, '2011-10-02T00:50', 'M3.9', 11305, 'C', -0.92, 0.42),
    (9, '2012-01-23T03:59', 'M8.7', 11402, 'E', -1.63, 0.73),
    (10, '2012-03-07T00:24', 'X5.4', 11429, 'E', -2.11, 0.71),
    (11, '2012-03-09T03:53', 'M6.3', 11429, 'E', -1.17, 0.73),
    (12, '2012-05-10T04:18', 'M5.7', 11476, 'C', -1.11, 1.21),
    (13, '2012-07-02T10:52', 'M5.6', 11515, 'E', -1.56, 0.35),
    (14, '2012-07-05T11:44', 'M6.1', 11515, 'C', 1.14, -0.41),
    (15, '2012-07-12T16:49', 'X1.4', 11520, 'E', 2.2, 0.42),
    (16, '2013-04-11T07:16', 'M6.5', 11719, 'E', -1.1, 0.26),
    (17, '2013-10-24T00:30', 'M9.3', 11877, 'E', 2.0, 0.56),
    (18, '2013-11-01T19:53', 'M6.3', 11884, 'C', 1.5, 0.42),
    (19, '2013-11-03T05:22', 'M4.9', 11884, 'C', 3.0, 0.07),
    (20, '2013-11-05T22:12', 'X3.3', 11890, 'E', 1.35, 2.72),
    (21, '2013-11-08T04:26', 'X1.1', 11890, 'E', 1.26, 1.87),
    (22, '2013-12-31T21:58', 'M6.4', 11936, 'E', -2.2, 1.11),
    (23, '2014-01-07T10:13', 'M7.2', 11944, 'C', 1.65, 0.21),
    (24, '2014-01-07T18:32', 'X1.2', 11944, 'E', 6.5, 0.2),
    (25, '2014-02-02T09:31', 'M4.4', 11967, 'C', -1.73, -0.12),
    (26, '2014-02-04T04:00', 'M5.2', 11967, 'C', -1.9, 1.03),
    (27, '2014-03-29T17:48', 'X1.1', 12017, 'E', 1.53, 1.72),
    (28, '2014-04-18T13:03', 'M7.3', 12036, 'E', 2.3, 1.82),
    (29, '2014-09-10T17:45', 'X1.6', 12158, 'E', -0.85, 0.17),
    (30, '2014-09-28T02:58', 'M5.1', 12173, 'E', -2.76, 1.96),
    (31, '2014-10-22T14:28', 'X1.6', 12192, 'C', -1.1, 0.94),
    (32, '2014-10-24T21:41', 'X3.1', 12192, 'C', -1.79, 0.64),
    (33, '2014-11-07T17:26', 'X1.6', 12205, 'E', 3.55, 1.21),
    (34, '2014-12-04T18:25', 'M6.1', 12222, 'C', 2.6, 0.6),
    (35, '2014-12-17T04:51', 'M8.7', 12242, 'E', 0.7, 0.66),
    (36, '2014-12-18T21:58', 'M6.9', 12241, 'E', 1.09, 1.49),
    (37, '2014-12-20T00:28', 'X1.8', 12242, 'E', 1.32, 0.56),
    (38, '2015-03-11T16:21', 'X2.1', 12297, 'E', 2.04, 1.8),
    (39, '2015-03-12T14:08', 'M4.2', 12297, 'C', 1.1, 0.72),
    (40, '2015-06-22T18:23', 'M6.5', 12371, 'E', -1.24, 1.51),
    (41, '2015-06-25T08:16', 'M7.9', 12371, 'E', -2.9, 0.49),
    (42, '2015-08-24T07:33', 'M5.6', 12403, 'C', 1.04, 0.33),
    (43, '2015-09-28T14:58', 'M7.6', 12422, 'C', -1.25, 1.2),
    (44, '2017-09-04T20:33', 'M5.5', 12673, 'E', -1.43, 1.09),
    (45, '2017-09-06T12:02', 'X9.3', 12673, 'E', -1.8, 1.72),
]

BAUMGARTNER_2018 = [
    (1, '2011-02-15T01:56', 'X2.2', 11158, 'E', 41.5, 6.0, 56.8, 33.0, 37.1),
    (2, '2011-03-09T23:23', 'X1.5', 11166, 'C', 19.6, 24.1, 68.8, 49.1, None),
    (3, '2011-09-06T22:20', 'X2.1', 11283, 'E', 233.2, 44.3, 69.1, 11.1, None),
    (4, '2011-09-07T22:38', 'X1.8', 11283, 'E', 72.2, 31.3, 61.0, 11.2, None),
    (5, '2012-03-07T00:24', 'X5.4', 11429, 'E', 82.3, 4.4, 42.6, 27.4, 21.6),
    (6, '2012-03-07T01:14', 'X1.3', 11429, 'E', 71.7, 18.5, 42.4, 19.1, 19.2),
    (7, '2012-07-12T16:49', 'X1.4', 11520, 'E', 22.1, 34.7, 40.3, 26.8, 18.0),
    (8, '2013-11-05T22:12', 'X3.3', 11890, 'E', 40.0, 49.3, 64.3, 6.5, None),
    (9, '2013-11-08T04:26', 'X1.1', 11890, 'E', 54.1, 63.8, 91.1, 16.1, None),
    (10, '2013-11-10T05:14', 'X1.1', 11890, 'E', 62.1, 62.2, 98.2, 20.1, None),
    (11, '2014-03-29T17:48', 'X1.0', 12017, 'E', 41.7, 46.5, 47.4, 11.0, None),
    (12, '2014-09-10T17:45', 'X1.6', 12158, 'E', 13.9, 10.4, 47.8, 28.8, 25.9),
    (13, '2014-10-22T14:28', 'X1.6', 12192, 'C', 7.3, 3.0, 113.2, 59.4, 49.2),
    (14, '2014-10-24T21:41', 'X3.1', 12192, 'C', 4.5, 23.9, 123.8, 78.7, 44.1),
    (15, '2014-10-25T17:08', 'X1.0', 12192, 'C', 6.2, 16.1, 120.3, 72.7, 55.6),
    (16, '2014-10-26T10:56', 'X2.0', 12192, 'C', 8.5, 21.1, 100.2, 58.3, 62.5),
    (17, '2014-11-07T17:26', 'X1.6', 12205, 'E', 9.1, 4.6, 55.7, 45.5, 55.3),
    (18, '2014-12-20T00:28', 'X1.8', 12242, 'E', 12.0, 52.3, 107.4, 37.8, 24.8),
    (19, '2015-03-11T16:22', 'X2.1', 12297, 'E', 62.3, 29.8, 37.9, 9.4, 48.2),
    (20, '2011-02-13T17:38', 'M6.6', 11158, 'E', 629.7, 6.7, 45.6, 11.6, 32.7),
    (21, '2011-07-30T02:09', 'M9.3', 11261, 'C', 58.8, 16.9, 37.0, 21.7, 59.0),
    (22, '2011-08-03T23:38', 'M6.0', 11261, 'E', 68.0, 23.1, 38.6, 12.1, 2.7),
    (23, '2011-08-04T03:57', 'M9.3', 11261, 'E', 46.9, 26.7, 41.5, 12.5, 4.7),
    (24, '2011-09-06T01:50', 'M5.3', 11283, 'E', 253.9, 54.2, 76.4, 12.9, None),
    (25, '2011-09-08T14:46', 'M6.7', 11283, 'E', 56.7, 38.3, 72.8, 11.1, None),
    (26, '2012-01-23T03:59', 'M8.7', 11402, 'E', 15.4, 5.3, 45.1, 27.7, 30.4),
    (27, '2012-03-09T03:53', 'M6.3', 11429, 'E', 20.6, 43.6, 53.5, 17.8, 26.6),
    (28, '2012-03-10T17:44', 'M8.4', 11429, 'E', 22.4, 34.1, 55.7, 22.3, 8.7),
    (29, '2012-05-10T04:18', 'M5.7', 11476, 'C', 49.1, 58.1, 71.4, 68.1, None),
    (30, '2012-07-02T10:52', 'M5.6', 11515, 'E', 35.6, 51.8, 52.1, 24.2, None),
    (31, '2013-04-11T07:16', 'M6.5', 11719, 'E', 16.8, 46.2, 43.6, 29.1, 5.5),
    (32, '2013-10-24T00:30', 'M9.3', 11877, 'E', 63.6, 52.7, 81.1, 17.7, None),
    (33, '2013-11-01T19:53', 'M6.3', 11884, 'C', 12.6, 17.1, 74.8, 54.7, 49.1),
    (34, '2013-11-03T05:22', 'M4.9', 11884, 'C', 11.4, 8.5, 89.1, 48.1, 59.2),
    (35, '2013-12-31T21:58', 'M6.4', 11936, 'E', 19.4, 30.8, 61.8, 32.9, None),
    (36, '2014-04-18T13:03', 'M7.3', 12036, 'E', 15.3, 42.1, 41.3, 22.2, 6.1),
    (37, '2014-10-22T01:59', 'M8.7', 12192, 'C', 9.9, 11.8, 109.2, 47.4, 38.7),
    (38, '2014-12-04T18:25', 'M6.1', 12222, 'C', 20.0, 24.1, 68.4, 46.7, 60.2),
    (39, '2014-12-17T04:51', 'M8.7', 12242, 'E', 26.6, 76.1, 128.2, 24.6, None),
    (40, '2015-03-09T23:53', 'M5.8', 12297, 'E', 39.4, 31.3, 44.2, 20.2, 54.4),
    (41, '2015-03-10T03:24', 'M5.1', 12297, 'E', 38.4, 33.9, 42.8, 11.6, None),
    (42, '2015-06-22T18:23', 'M6.5', 12371, 'E', 15.1, 30.1, 93.9, 22.6, 37.7),
    (43, '2015-06-25T08:16', 'M7.9', 12371, 'E', 16.6, 16.7, 76.5, 34.6, 35.5),
    (44, '2015-09-28T14:58', 'M7.6', 12422, 'C', 67.0, 45.7, 91.4, 27.9, None),
]

WANG_2017 = [
    (1, '20110307', 11166, 'M1.7', 'E', 'I', 'D', 46.8),
    (2, '20110802', 11261, 'M1.4', 'E', 'I', 'M', 22.2),
    (3, '20111001', 11305, 'M1.2', 'E', 'I', 'M', 24.1),
    (4, '20111002', 11305, 'M3.9', 'E', 'I', 'M', 19.4),
    (5, '20111226', 11387, 'M1.5', 'E', 'S', 'M', 11.6),
    (6, '20111226', 11387, 'M2.3', 'E', 'S', 'M', 9.3),
    (7, '20120119', 11402, 'M3.2', 'E', 'I', 'M*', 46.9),
    (8, '20120123', 11402, 'M8.7', 'E', 'I', 'M*', 46.0),
    (9, '20120307', 11429, 'X5.4', 'E', 'I', 'D', 38.6),
    (10, '20120307', 11429, 'X1.3', 'E', 'I', 'D', 39.1),
    (11, '20120310', 11429, 'M8.4', 'E', 'I', 'D', 62.4),
    (12, '20120314', 11432, 'M2.8', 'E', 'I', 'M', 31.1),
    (13, '20120315', 11432, 'M1.8', 'E', 'I', 'M', 40.7),
    (14, '20120606', 11494, 'M2.1', 'E', 'I', 'M*', 20.0),
    (15, '20120614', 11504, 'M1.9', 'E', 'I', 'D', 45.8),
    (16, '20120705', 11515, 'M1.2', 'E', 'I', 'M*', 68.9),
    (17, '20120712', 11520, 'X1.4', 'E', 'I', 'M*', 36.0),
    (18, '20130516', 11748, 'M1.3', 'E', 'I', 'M*', 21.9),
    (19, '20130812', 11817, 'M1.5', 'E', 'I', 'M*', 22.9),
    (20, '20131013', 11865, 'M1.7', 'E', 'S', 'M', 15.3),
    (21, '20131028', 11877, 'M1.4', 'E', 'I', 'D', 69.7),
    (22, '20140212', 11974, 'M3.7', 'E', 'S', 'M', 64.8),
    (23, '20141217', 12242, 'M1.5', 'E', 'I', 'M*', 26.6),
    (24, '20141217', 12241, 'M1.1', 'E', 'I', 'M', 15.9),
    (25, '20141217', 12242, 'M8.7', 'E', 'I', 'M*', 27.7),
    (26, '20141220', 12242, 'X1.8', 'E', 'I', 'M', 40.5),
    (27, '20141221', 12241, 'M1.0', 'E', 'I', 'M', 51.7),
    (28, '20150309', 12297, 'M5.8', 'E', 'I', 'M', 31.9),
    (29, '20150315', 12297, 'M1.2', 'E', 'I', 'M', 20.1),
    (30, '20150316', 12297, 'M1.6', 'E', 'S', 'M', 16.8),
    (31, '20150621', 12371, 'M2.0', 'E', 'I', 'D', 46.3),
    (32, '20150622', 12371, 'M6.5', 'E', 'I', 'D', 31.6),
    (33, '20150625', 12371, 'M7.9', 'E', 'I', 'D', 56.6),
    (34, '20151104', 12443, 'M3.7', 'E', 'I', 'D', 68.7),
    (35, '20151109', 12449, 'M3.9', 'E', 'I', 'M*', 35.3),
    (36, '20110309', 11166, 'M1.7', 'C', 'I', 'D', 46.9),
    (37, '20110803', 11261, 'M1.7', 'C', 'S', 'M', 16.9),
    (38, '20111105', 11339, 'M3.7', 'C', 'I', 'M', 74.5),
    (39, '20111105', 11339, 'M1.1', 'C', 'I', 'M', 74.9),
    (40, '20111106', 11339, 'M1.2', 'C', 'I', 'M', 82.2),
    (41, '20111231', 11389, 'M2.4', 'C', 'I', 'M*', 61.4),
    (42, '20111231', 11389, 'M1.5', 'C', 'I', 'M*', 62.5),
    (43, '20120306', 11429, 'M2.1', 'C', 'I', 'D', 37.9),
    (44, '20120427', 11466, 'M1.0', 'C', 'I', 'M*', 27.2),
    (45, '20120509', 11476, 'M1.8', 'C', 'I', 'M', 33.6),
    (46, '20120710', 11520, 'M1.7', 'C', 'I', 'M*', 38.4),
    (47, '20131101', 11884, 'M6.3', 'C', 'S', 'M*', 71.2),
    (48, '20140204', 11967, 'M5.2', 'C', 'S', 'M', 28.4),
    (49, '20140206', 11967, 'M1.5', 'C', 'S', 'M', 19.4),
    (50, '20141020', 12192, 'M3.9', 'C', 'I', 'D', 78.7),
    (51, '20141020', 12192, 'M4.5', 'C', 'I', 'D', 82.1),
    (52, '20141022', 12192, 'X1.6', 'C', 'I', 'D', 70.6),
    (53, '20141024', 12192, 'X3.1', 'C', 'I', 'D', 84.0),
    (54, '20141201', 12222, 'M1.8', 'C', 'I', 'M*', 57.1),
    (55, '20141217', 12241, 'M1.4', 'C', 'I', 'M', 48.6),
    (56, '20141218', 12241, 'M6.9', 'C', 'I', 'M', 54.7),
    (57, '20141219', 12242, 'M1.3', 'C', 'I', 'M*', 48.7),
    (58, '20150103', 12253, 'M1.1', 'C', 'I', 'D', 58.9),
    (59, '20150104', 12253, 'M1.3', 'C', 'I', 'D', 62.5),
    (60, '20150311', 12297, 'M1.0', 'C', 'I', 'M', 19.6),
]

# Cheng et al. (2020), ApJ 894, 85 (arXiv:2004.03790), Tables 1, 2, 3
# (id, type, dt32_min, dt42_min, D_min, v_sr_kms, hc_Mm, nc, h0_Mm, n0, v_CME_kms, chi2_exp, chi2_pl)
CHENG_2020 = [
    ("H1", "H",   -1,  -2,   5, 39.5,  50.0, 1.60,  36.0, 1.37,  732.0, 0.5,   1.0),
    ("H2", "H",    0,  -3,  11, 16.2,  29.0, 1.46,  19.0, 1.06,   None, 0.9,   5.4),
    ("H3", "H",   -3,  -1,   9, 20.6,  70.0, 1.88,  60.0, 1.69, 1905.0, 1.5,   6.2),
    ("H4", "H",   -4, -11,  75, 12.7, 124.0, 1.68,  36.0, 1.08,  684.0, 1.7,  17.3),
    ("H5", "H",   +2,  -3,  18, 45.1,  54.0, 1.57,   5.0, 0.21, 1466.0, 2.8,   1.8),
    ("H6", "H",    0,  -1,   2, 22.7,  21.0, 1.57,  18.0, 1.46, 2142.0, 3.8,   1.5),
    ("F1", "F",  -24, -18,  43,  3.1, 120.0, 1.51, 101.0, 1.34, 1442.0, 0.7,  35.7),
    ("F2", "F",  -10,   0,  97,  1.9, 100.0, 1.00,  79.0, 0.89,  519.0, 1.4,   9.1),
    ("F3", "F",  -18, -21,  40,  3.1,  50.0, 1.05,  40.0, 0.86,  786.0, 0.5,   3.7),
    ("F4", "F",  -28, -33, 188,  2.4, 180.0, 1.25, 131.0, 1.04,  784.0, 1.6,  33.1),
    ("F5", "F",  -47, -45, 202,  2.5, 120.0, 1.42,  63.0, 0.75, 1179.0, 1.5, 949.8),
    ("F6", "F", -103, -90, 171,  2.0, 140.0, 0.92,  95.0, 0.75,  493.0, 0.9,  21.7),
]

# Gupta et al. (2021) A&A 653, A69 (arXiv:2106.08781) Tables 2-3 &
# Gupta et al. (2024) A&A 686, A115 (arXiv:2402.12254) Table 1
# (AR, class, E/C, hc08_Mm, hcenter_Mm, dh08_Mm, hc15_Mm, HJ_over_HV, Efree_over_Etot, Phi_1e22Mx)
GUPTA_2021_2024 = [
    (12673, "X9.3", "E",  7.28, 4.12,  3.16, 25.34, 0.12, 0.25,  5.62),
    (11158, "X2.2", "E",  8.69, 4.46,  4.23, 42.07, 0.20, 0.22,  2.96),
    (11429, "X5.4", "E", 11.34, 5.36,  5.98, 34.28, 0.16, 0.35,  5.82),
    (12297, "X2.1", "E",  5.24, 4.70,  0.54, 13.34, 0.17, 0.29,  3.74),
    (11890, "X1.1", "E",  9.54, 4.51,  5.03, 24.96, 0.06, 0.05,  5.85),
    (12192, "X3.1", "C", 29.42, 5.10, 24.32, 71.05, 0.03, 0.11, 18.94),
    (12268, "M2.0", "C", 50.11, 4.02, 46.09, 86.13, 0.06, 0.08,  4.21),
    (11302, "M4.0", "C", 30.85, 5.52, 25.33, 62.20, 0.02, 0.08,  6.65),
    (11339, "M1.8", "C", 32.75, 7.04, 25.72, 65.63, 0.02, 0.05, 10.68),
    (11166, "X1.5", "C", 15.82, 2.92, 12.90, 44.93, 0.14, 0.11,  4.01),
]


def verify_module_1():
    print("=" * 78)
    print("MODULE 1: EXACT GEOMETRY, CORONAL INDUCTANCE & MINOR-RADIUS BENNETT LAW")
    print("=" * 78)
    # 1a. Verify exact identity dL_arc/dZ == (1/R) dA_sigma/dZ and exact integral E(Z)|_{Bs=1} == dA_sigma/dZ
    max_err_geom = 0.0
    max_err_flux = 0.0
    for Z in [0.05, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0]:
        eps = 1e-6 * Z
        dA_num = (A_sigma(Z + eps) - A_sigma(Z - eps)) / (2.0 * eps)
        dL_num = (L_arc(Z + eps) - L_arc(Z - eps)) / (2.0 * eps)
        err_g = abs(dL_arc_dZ(Z) - dA_sigma_dZ(Z) / R_of_Z(Z)) + abs(dL_arc_dZ(Z) - dL_num)
        err_f = abs(E_exact(Z, lambda z: 1.0) - dA_sigma_dZ(Z)) + abs(dA_num - dA_sigma_dZ(Z))
        max_err_geom = max(max_err_geom, err_g)
        max_err_flux = max(max_err_flux, err_f)
    print(f"Max error in dL_arc/dZ == (1/R) dA_Sigma/dZ : {max_err_geom:.2e}")
    print(f"Max error in E(Z)|_(Bs=1) == dA_Sigma/dZ    : {max_err_flux:.2e}")
    assert max_err_geom < 1e-7
    assert max_err_flux < 1e-7

    # 1b. Verify exact semicircle inductance at zeta=1 against analytical L_cor = 0.5 R [ln(8R/a) - 2 + l_i/2]
    a_t = 0.05
    L_exact_semi = 0.5 * (np.log(8.0 / a_t) - 2.0 + 0.25)
    L_num_semi = L_cor_exact(1.0, a_t, S0=1.0, l_i=0.5)
    rel_err_semi = abs(L_num_semi - L_exact_semi) / L_exact_semi
    print(f"Semicircle (zeta=1, a/R=0.05): L_exact={L_exact_semi:.6f}, L_num={L_num_semi:.6f}, rel_err={rel_err_semi:.2e}")
    assert rel_err_semi < 2e-4

    # 1c. Verify exact Bennett-pinch guide-field expansion exponent n_a(gamma_g) = 1 / (1 + 2 gamma_g^2)
    max_err_na = 0.0
    for gamma_g in [0.0, 0.3, 0.7, 1.0, 1.5, 2.5]:
        # Solve (1 + g^2) / a^4 = I^2 / a^2 + g^2 for a(I) near I = 1, a = 1
        def solve_a(I_val):
            return brentq(lambda av: (1.0 + gamma_g ** 2) / (av ** 4) - (I_val ** 2) / (av ** 2) - gamma_g ** 2, 0.2, 5.0)
        eps_I = 1e-5
        na_num = -(solve_a(1.0 + eps_I) - solve_a(1.0 - eps_I)) / (2.0 * eps_I)
        na_ana = 1.0 / (1.0 + 2.0 * gamma_g ** 2)
        max_err_na = max(max_err_na, abs(na_num - na_ana))
    print(f"Max error in n_a(gamma_g) = 1/(1 + 2 gamma_g^2) : {max_err_na:.2e}")
    assert max_err_na < 1e-8
    print("MODULE 1 PASSED.\n")


def verify_module_2():
    print("=" * 78)
    print("MODULE 2: MASTER CRITICAL DECAY INDEX n_bar_crit(zeta), U-MINIMUM & FOLD==TI")
    print("=" * 78)
    print(f"{'zeta':>6} | {'n_cr(na=0)':>10} {'n_cr(na=1)':>10} | {'n_loc(dip)':>10} {'n_loc(PL)':>10} | {'Kt/K':>7} {'n_I(1)':>7}")
    zetas = [0.10, 0.25, 0.40, 0.50, 0.56, 0.75, 1.00, 1.50, 2.00, 3.00, 5.00, 10.00, 20.00]
    table_rows = {}
    for z in zetas:
        nc0, _, _, _, _ = compute_master_ncrit(z, a_over_Z=0.1, n_a=0.0)
        nc1, _, _, kk, nI = compute_master_ncrit(z, a_over_Z=0.1, n_a=1.0)
        # Solve for exact local dipole n_loc(Z) such that n_bar(Z) == nc1
        def nbar_dip(nloc):
            db = z * (3.0 / nloc - 1.0)
            Bs = lambda zv: (1.0 + zv / db) ** (-3.0)
            e = 1e-4 * z
            Bp = E_exact(z + e, Bs) / dA_sigma_dZ(z + e)
            Bm = E_exact(z - e, Bs) / dA_sigma_dZ(z - e)
            B0 = E_exact(z, Bs) / dA_sigma_dZ(z)
            return -(z / B0) * (Bp - Bm) / (2.0 * e)
        nloc_dip = brentq(lambda nl: nbar_dip(nl) - nc1, 0.2, 2.8)
        # Solve for exact power-law exponent n_PL such that n_bar(Z) == nc1 (for n < 1.95)
        def nbar_pl(npl):
            Bs = lambda zv: zv ** (-npl)
            e = 1e-4 * z
            Bp = E_exact(z + e, Bs) / dA_sigma_dZ(z + e)
            Bm = E_exact(z - e, Bs) / dA_sigma_dZ(z - e)
            B0 = E_exact(z, Bs) / dA_sigma_dZ(z)
            return -(z / B0) * (Bp - Bm) / (2.0 * e)
        nloc_pl = brentq(lambda npv: nbar_pl(npv) - nc1, 0.2, 1.92) if nbar_pl(1.92) > nc1 else float("nan")
        table_rows[z] = (nc0, nc1, nloc_dip, nloc_pl, kk, nI)
        print(f"{z:6.2f} | {nc0:10.4f} {nc1:10.4f} | {nloc_dip:10.4f} {nloc_pl:10.4f} | {kk:7.4f} {nI:7.4f}")

    # Exact U-shaped minimum search
    res_min = minimize_scalar(lambda z: compute_master_ncrit(z, a_over_Z=0.1, n_a=1.0)[0], bounds=(0.3, 1.0), method="bounded")
    zeta_star, ncrit_min = res_min.x, res_min.fun
    print(f"\nExact U-shaped minimum (a/Z=0.1, l_i=0.5, n_a=1): zeta* = {zeta_star:.4f} (h/d = {0.5*zeta_star:.4f}), n_bar_crit,min = {ncrit_min:.4f}")
    assert 0.50 < zeta_star < 0.65
    assert 0.68 < ncrit_min < 0.72
    # Check non-monotonicity: straight limit (zeta=0.1) > minimum AND circular limit (zeta=20) > minimum
    assert table_rows[0.10][1] > ncrit_min + 0.25
    assert table_rows[20.00][1] > ncrit_min + 0.65

    # Sensitivity check at zeta=0.56 and zeta=1.0 across a/Z in {0.05, 0.10, 0.20}, l_i in {0.0, 0.5, 1.0}, gamma_g in {0.0, 1.0}
    print("\nSensitivity of n_bar_crit(zeta) at zeta=0.56 and zeta=1.00:")
    for label, kw in [
        ("Canonical (a/Z=0.10, l_i=0.5, g_g=0)", dict(a_over_Z=0.10, l_i=0.5, gamma_g=0.0)),
        ("Thin rope (a/Z=0.05, l_i=0.5, g_g=0)", dict(a_over_Z=0.05, l_i=0.5, gamma_g=0.0)),
        ("Thick rope(a/Z=0.20, l_i=0.5, g_g=0)", dict(a_over_Z=0.20, l_i=0.5, gamma_g=0.0)),
        ("Surface J (a/Z=0.10, l_i=0.0, g_g=0)", dict(a_over_Z=0.10, l_i=0.0, gamma_g=0.0)),
        ("Peaked J  (a/Z=0.10, l_i=1.0, g_g=0)", dict(a_over_Z=0.10, l_i=1.0, gamma_g=0.0)),
        ("Guide fld (a/Z=0.10, l_i=0.5, g_g=1)", dict(a_over_Z=0.10, l_i=0.5, gamma_g=1.0)),
    ]:
        n56 = compute_master_ncrit(0.56, **kw)[0]
        n100 = compute_master_ncrit(1.00, **kw)[0]
        n500 = compute_master_ncrit(5.00, **kw)[0]
        print(f"  {label:38s}: zeta=0.56 -> {n56:.4f} | zeta=1.0 -> {n100:.4f} | zeta=5.0 -> {n500:.4f}")

    # Exact Fold-Catastrophe == Torus Instability Equivalence check (dipole db=1.0, fixed a=0.08)
    db = 1.0
    a_fix = 0.08
    Bs_dip = lambda zv: (1.0 + zv / db) ** (-3.0)

    def K_fix(Z):
        e = 1e-4 * Z
        dLdZ = (L_cor_exact(Z + e, a_fix) - L_cor_exact(Z - e, a_fix)) / (2.0 * e)
        Kt0 = (1.0 / (8.0 * np.pi * R_of_Z(Z))) * dA_sigma_dZ(Z)
        return 0.5 * dLdZ - Kt0

    def Psi_eq_dip(Z):
        return L_cor_exact(Z, a_fix) * (E_exact(Z, Bs_dip) / K_fix(Z)) - Phi_ex_exact(Z, Bs_dip)

    res_f = minimize_scalar(lambda Z: -Psi_eq_dip(Z), bounds=(0.3, 1.0), method="bounded")
    Z_fold, Psi_fold = res_f.x, -res_f.fun
    e = 1e-4 * Z_fold
    Bp = E_exact(Z_fold + e, Bs_dip) / dA_sigma_dZ(Z_fold + e)
    Bm = E_exact(Z_fold - e, Bs_dip) / dA_sigma_dZ(Z_fold - e)
    B0 = E_exact(Z_fold, Bs_dip) / dA_sigma_dZ(Z_fold)
    n_bar_at_fold = -(Z_fold / B0) * (Bp - Bm) / (2.0 * e)
    n_bar_crit_at_fold = compute_master_ncrit(Z_fold, a_over_Z=a_fix / Z_fold, n_a=0.0)[0]
    diff_fold = abs(n_bar_at_fold - n_bar_crit_at_fold)
    print(f"\nExact Fold-TI Equivalence (dipole db=1.0, a=0.08):")
    print(f"  Z_fold = {Z_fold:.6f}, Psi_fold = {Psi_fold:.6f}, n_loc(Z_fold) = {3.0*Z_fold/(Z_fold+db):.6f}")
    print(f"  n_bar(Z_fold) = {n_bar_at_fold:.6f}, n_bar_crit_master = {n_bar_crit_at_fold:.6f}, |diff| = {diff_fold:.2e}")
    assert diff_fold < 1e-5

    # Module 2B: Finite-(a/R)^2 thick-torus inductance & U-minimum robustness audit
    print("\nFinite-(a/R)^2 Thick-Torus Inductance Audit (Maxwell-Wien-Rosa vs thin-wire cutoff):")
    for aR in [0.05, 0.10, 0.20, 0.25]:
        L_num_t = L_cor_exact(1.0, aR, S0=1.0, l_i=0.5)
        L_rosa_t = 0.5 * (np.log(8.0 / aR) - 1.75 + (aR ** 2 / 8.0) * (np.log(8.0 / aR) + 1.0 / 3.0))
        print(f"  zeta=1, a/R={aR:.2f}: L_thin_cut={L_num_t:.6f} vs L_Rosa={L_rosa_t:.6f} (rel diff={(L_rosa_t-L_num_t)/L_rosa_t:+.4%})")
    for aZ in [0.05, 0.10, 0.20]:
        r_tn = minimize_scalar(lambda z: compute_master_ncrit(z, a_over_Z=aZ, n_a=1.0)[0], bounds=(0.3, 1.0), method="bounded")
        r_tk = minimize_scalar(lambda z: compute_master_ncrit_thick(z, a_over_Z=aZ, n_a=1.0), bounds=(0.3, 1.0), method="bounded")
        n1_tn = compute_master_ncrit(1.0, a_over_Z=aZ, n_a=1.0)[0]
        n1_tk = compute_master_ncrit_thick(1.0, a_over_Z=aZ, n_a=1.0)
        assert abs(r_tk.fun - r_tn.fun) < 0.003
        assert abs(n1_tk - n1_tn) < 0.025
        print(f"  a/Z={aZ:.2f}: thin(z*={r_tn.x:.4f}, n_min={r_tn.fun:.4f}, n1={n1_tn:.4f}) vs "
              f"thick(z*={r_tk.x:.4f}, n_min={r_tk.fun:.4f}, n1={n1_tk:.4f}) | dn_min={r_tk.fun-r_tn.fun:+.4f}, dn1={n1_tk-n1_tn:+.4f}")

    print("MODULE 2 PASSED.\n")
    return Z_fold, Psi_fold


def verify_module_3_4_5():
    print("=" * 78)
    print("MODULES 3-5: FAILED TORUS, SADDLE ARREST, CS M_A_crit, RECONNECTION & DYNAMICS")
    print("=" * 78)
    a_fix = 0.08
    Z_g = np.geomspace(0.08, 14.0, 95)
    L_spl = CubicSpline(Z_g, [L_cor_exact(Z, a_fix) for Z in Z_g])
    dL_spl = L_spl.derivative(1)

    def K_hoop(Z):
        return 0.5 * dL_spl(Z)

    def Kt(Z):
        return (1.0 / (8.0 * np.pi * R_of_Z(Z))) * dA_sigma_dZ(Z)

    def K_net(Z):
        return K_hoop(Z) - Kt(Z)

    # --- 3A: Failed-Torus Re-Stabilization (Z0 = 1.0, a0 = 0.1, dipole field + dipole guide field) ---
    print("\n--- 3A: Failed-Torus Re-Stabilization (Z0=1.0, a0=0.1, dipole Bs & Bg) ---")
    Z0_ft, a0_ft = 1.0, 0.1
    L_a0_spl = CubicSpline(Z_g, [L_cor_exact(Z, a0_ft) for Z in Z_g])
    dL_a0_spl = L_a0_spl.derivative(1)
    ft_records = []
    for gamma_g in [0.0, 0.5, 1.0, 1.5]:
        n_a = 1.0 / (1.0 + 2.0 * gamma_g ** 2)
        for nloc0 in [1.5, 1.8]:
            db_l = Z0_ft * (3.0 / nloc0 - 1.0)
            Bs_l = lambda z, d=db_l: (1.0 + z / d) ** (-3.0)
            Bs0_l = Bs_l(Z0_ft)
            Phi_l = CubicSpline(Z_g, [Phi_ex_exact(Z, Bs_l) for Z in Z_g])
            E_l = CubicSpline(Z_g, [E_exact(Z, Bs_l) for Z in Z_g])
            K0 = 0.5 * dL_a0_spl(Z0_ft) - Kt(Z0_ft)
            I0 = E_l(Z0_ft) / K0
            Psi0 = L_a0_spl(Z0_ft) * I0 - Phi_l(Z0_ft)

            def FZ_eval(Z, chi):
                I = (Psi0 + Phi_l(Z)) / L_a0_spl(Z)
                rI = I0 / max(I, 1e-8)
                Bg_rat = Bs_l(Z) / Bs0_l
                g_loc2 = (gamma_g ** 2) * (Bg_rat ** 2) * (rI ** (2.0 * (1.0 + n_a)))
                Lam = 1.0 + (1.0 + g_loc2) * (rI ** (2.0 * chi) - 1.0)
                return I * I * (0.5 * dL_a0_spl(Z) - Kt(Z) * Lam) - I * E_l(Z), Lam

            row = []
            for chi in [0.0, 0.3, 0.6, 1.0]:
                f_eps, _ = FZ_eval(Z0_ft + 0.02, chi)
                if f_eps <= 0.0:
                    row.append(f"chi={chi:.1f}:STABLE")
                else:
                    Zg_s = np.geomspace(1.05, 12.0, 60)
                    fg = [FZ_eval(Zv, chi)[0] for Zv in Zg_s]
                    arr = None
                    for k in range(len(Zg_s) - 1):
                        if fg[k] > 0 and fg[k + 1] <= 0:
                            Zu = brentq(lambda Zv: FZ_eval(Zv, chi)[0], Zg_s[k], Zg_s[k + 1])
                            _, Lam_u = FZ_eval(Zu, chi)
                            arr = (Zu, Lam_u)
                            break
                    if arr:
                        row.append(f"chi={chi:.1f}:FT(Zu={arr[0]:.2f},Lam={arr[1]:.2f})")
                        ft_records.append((gamma_g, nloc0, chi, arr[0], arr[1]))
                    else:
                        row.append(f"chi={chi:.1f}:ERUPT")
            print(f"  g_g={gamma_g:.1f}(na={n_a:.2f}) nloc0={nloc0:.1f} | " + " | ".join(row))
    assert len(ft_records) >= 10

    # Dynamical failed-torus trajectory check (g_g=1.0, nloc0=1.8, chi=1.0 -> arrests at Z_u=1.68)
    db_ft = 1.0 * (3.0 / 1.8 - 1.0)
    Bs_ft = lambda z: (1.0 + z / db_ft) ** (-3.0)
    Bs0_ft = Bs_ft(1.0)
    Phi_ft = CubicSpline(Z_g, [Phi_ex_exact(Z, Bs_ft) for Z in Z_g])
    E_ft = CubicSpline(Z_g, [E_exact(Z, Bs_ft) for Z in Z_g])
    I0_ft = E_ft(1.0) / (0.5 * dL_a0_spl(1.0) - Kt(1.0))
    Psi0_ft = L_a0_spl(1.0) * I0_ft - Phi_ft(1.0)
    M_ft = (I0_ft * E_ft(1.0)) / 1.0
    na_ft = 1.0 / 3.0

    def rhs_ft(t, y):
        Z, v = y
        Zc = np.clip(Z, 0.2, 12.0)
        I = max(1e-6, (Psi0_ft + Phi_ft(Zc)) / L_a0_spl(Zc))
        rI = I0_ft / I
        Bg_rat = Bs_ft(Zc) / Bs0_ft
        g_loc2 = 1.0 * (Bg_rat ** 2) * (rI ** (2.0 * (1.0 + na_ft)))
        Lam = 1.0 + (1.0 + g_loc2) * (rI ** 2.0 - 1.0)
        F = I * I * (0.5 * dL_a0_spl(Zc) - Kt(Zc) * Lam) - I * E_ft(Zc) - 0.15 * M_ft * v
        return [v, F / M_ft]

    sol_ft = solve_ivp(rhs_ft, [0.0, 35.0], [1.02, 0.02], max_step=0.05, rtol=1e-8)
    print(f"  Dynamical Failed Torus (g_g=1.0, nloc=1.8, chi=1.0): Z0=1.02 -> Z_peak={np.max(sol_ft.y[0]):.3f} -> Z_arrest={sol_ft.y[0,-1]:.3f}")
    assert 1.5 < sol_ft.y[0, -1] < 1.9

    # --- 3B: Multipolar Saddle-Profile Arrest vs Escape ---
    print("\n--- 3B: Multipolar Saddle-Profile Energy Barrier (d1=0.25, d2=3.0) ---")
    d1_s, d2_s = 0.25, 3.0
    Bs_1 = lambda z: (1.0 + z / d1_s) ** (-3.0)
    Bs_2 = lambda z: (1.0 + z / d2_s) ** (-3.0)
    Phi_1 = CubicSpline(Z_g, [Phi_ex_exact(Z, Bs_1) for Z in Z_g])
    Phi_2 = CubicSpline(Z_g, [Phi_ex_exact(Z, Bs_2) for Z in Z_g])
    E_1 = CubicSpline(Z_g, [E_exact(Z, Bs_1) for Z in Z_g])
    E_2 = CubicSpline(Z_g, [E_exact(Z, Bs_2) for Z in Z_g])

    def saddle_barrier(alpha_ov):
        Zs = np.geomspace(0.10, 8.0, 120)
        Et = E_1(Zs) + alpha_ov * E_2(Zs)
        Pt = Phi_1(Zs) + alpha_ov * Phi_2(Zs)
        Psi_s = L_spl(Zs) * (Et / K_net(Zs)) - Pt
        dP = np.diff(Psi_s)
        maxima = [i + 1 for i in range(len(dP) - 1) if dP[i] > 0 and dP[i + 1] < 0]
        if not maxima:
            return None, None, None
        # Refine first fold
        i1 = maxima[0]
        r1 = minimize_scalar(
            lambda Z: -(L_spl(Z) * ((E_1(Z) + alpha_ov * E_2(Z)) / K_net(Z)) - (Phi_1(Z) + alpha_ov * Phi_2(Z))),
            bounds=(Zs[max(0, i1 - 2)], Zs[min(len(Zs) - 1, i1 + 2)]),
            method="bounded",
        )
        Z1, Psi1 = r1.x, -r1.fun
        Z_int = np.linspace(Z1, 8.0, 600)
        I_int = (Psi1 + Phi_1(Z_int) + alpha_ov * Phi_2(Z_int)) / L_spl(Z_int)
        F_int = I_int * I_int * K_net(Z_int) - I_int * (E_1(Z_int) + alpha_ov * E_2(Z_int))
        U_rel = -np.concatenate([[0.0], np.cumsum(0.5 * (F_int[:-1] + F_int[1:]) * np.diff(Z_int))])
        return Z1, float(np.min(U_rel)), float(np.max(U_rel[5:]))

    for aov in [0.02, 0.06, 0.09, 0.12, 0.16]:
        Z1, Umin, Ubar = saddle_barrier(aov)
        status = "ARRESTED (Saddle-Confined)" if Ubar > 0 else "ESCAPES (CME)"
        print(f"  alpha_ov={aov:.2f} | Z_fold1={Z1:.3f} | U_well={Umin:+.5f} | U_barrier_top={Ubar:+.5f} => {status}")
    aov_crit = brentq(lambda a: saddle_barrier(a)[2], 0.06, 0.12)
    print(f"  Exact critical saddle coupling alpha_ov,crit = {aov_crit:.5f}")
    assert 0.07 < aov_crit < 0.13

    # --- 3C: 3D Partial-Torus Vertical-CS Restraint & Critical M_A_crit ---
    print("\n--- 3C: 3D Partial-Torus Vertical-CS Restraint & Critical M_A_crit ---")
    db = 1.0
    Bs_dip = lambda z: (1.0 + z / db) ** (-3.0)
    Phi_spl = CubicSpline(Z_g, [Phi_ex_exact(Z, Bs_dip) for Z in Z_g])
    E_spl = CubicSpline(Z_g, [E_exact(Z, Bs_dip) for Z in Z_g])
    Psi_d = L_spl(Z_g) * (E_spl(Z_g) / K_net(Z_g)) - Phi_spl(Z_g)
    im = int(np.argmax(Psi_d))
    rf = minimize_scalar(
        lambda Z: -(L_spl(Z) * (E_spl(Z) / K_net(Z)) - Phi_spl(Z)),
        bounds=(Z_g[im - 2], Z_g[im + 2]),
        method="bounded",
    )
    Z_fold, Psi_fold = rf.x, -rf.fun
    I_fold = E_spl(Z_fold) / K_net(Z_fold)
    M_eff = (I_fold * E_spl(Z_fold)) / Z_fold
    kappa_cs = 0.70

    def run_ode(Z0, v0, M_A=0.05, eta_fast=0.45, tc_rate=0.0, bo_rate=0.0,
                t_max=150.0, Z_stop=8.0, drag=0.08, Psi_override=None,
                kappa_cs_val=kappa_cs, ell_cs=0.08, ZX_mult=1.15,
                stop_on_arrest=False, max_step=0.05):
        I0_eq = E_spl(Z0) / K_net(Z0)
        Psi0 = Psi_override if Psi_override is not None else (L_spl(Z0) * I0_eq - Phi_spl(Z0))
        Zref = max(Z0, Z_fold)
        Z_X = ZX_mult * Zref
        Z_fast = Zref * (1.0 + eta_fast)

        def rhs(t, y):
            Z, v, Psi, Ptrap, fbo = y
            Zc = np.clip(Z, 0.09, 13.5)
            Ptrap_c = max(0.0, Ptrap)
            fbo_c = np.clip(fbo, 0.0, 0.95)
            I = max(1e-6, (Psi + (1.0 - fbo_c) * Phi_spl(Zc)) / L_spl(Zc))
            F_ideal = I * I * K_net(Zc) - (1.0 - fbo_c) * I * E_spl(Zc)
            F_cs = -kappa_cs_val * I * (Ptrap_c / Zc)
            if Zc > Z_X:
                u = (Zc - Z_X) / (0.30 * Zref)
                H_X = (u * u) / (1.0 + u * u)
            else:
                H_X = 0.0
            S_fast = 0.5 * (1.0 + np.tanh(8.0 * (Zc - Z_fast) / (0.12 * Zref)))
            vA_rel = ((1.0 + Zc / db) / (1.0 + Z_fold / db)) ** (-1.5)
            Phi_dot_flare = (M_A / ell_cs) * vA_rel * Ptrap_c * S_fast
            Phi_dot_tc = (
                tc_rate * Psi_fold * 0.5 * (1.0 - np.tanh(6.0 * (Zc - 1.4 * Z_fold) / Z_fold))
                if tc_rate > 0
                else 0.0
            )
            dfbo_dt = (
                bo_rate * (1.0 - fbo_c) * 0.5 * (1.0 - np.tanh(6.0 * (Zc - 1.4 * Z_fold) / Z_fold))
                if bo_rate > 0
                else 0.0
            )
            dPtrap_dt = max(0.0, v) * E_spl(Zc) * (1.0 - fbo_c) * H_X - Phi_dot_flare
            dPsi_dt = Phi_dot_tc + Phi_dot_flare
            F_sling = 0.25 * I * Phi_dot_flare / Z_fold
            F_drag = -drag * M_eff * v * abs(v) / Z_fold
            acc = (F_ideal + F_cs + F_sling + F_drag) / M_eff
            return [v, acc, dPsi_dt, dPtrap_dt, dfbo_dt]

        def ev_esc(t, y):
            return y[0] - Z_stop

        ev_esc.terminal = True
        events = [ev_esc]
        if stop_on_arrest:
            def ev_arr(t, y):
                return y[0] - 0.50
            ev_arr.terminal = True
            ev_arr.direction = -1
            events.append(ev_arr)

        sol = solve_ivp(rhs, [0.0, t_max], [Z0, v0, Psi0, 0.0, 0.0], max_step=max_step, events=events, rtol=1e-8, atol=1e-10)
        t, Z, v = sol.t, sol.y[0], sol.y[1]
        acc = np.zeros_like(t)
        pd = np.zeros_like(t)
        for k in range(len(t)):
            dy = rhs(t[k], sol.y[:, k])
            acc[k] = dy[1]
            pd[k] = dy[2]
        return dict(t=t, Z=Z, v=v, acc=acc, phidot=pd, Z_max=float(np.max(Z)), Z_end=float(Z[-1]), v_max=float(np.max(v)))

    for MA in [0.0, 0.001, 0.0020, 0.0025, 0.005, 0.015, 0.050]:
        r = run_ode(Z_fold * 1.05, 0.02, M_A=MA, eta_fast=0.20, t_max=500.0, Z_stop=8.0, drag=0.08,
                    Psi_override=Psi_fold * 1.005, stop_on_arrest=(MA > 0.0), max_step=0.2)
        st = f"ESCAPED (t={r['t'][-1]:.1f})" if r["Z_end"] >= 7.9 else f"CS-ARRESTED (Z_max={r['Z_max']:.3f} = {r['Z_max']/Z_fold:.2f} Z_fold)"
        print(f"  M_A={MA:6.4f} | v_max={r['v_max']:.3f} | {st}")

    def bisect_MA_crit(kappa_cs_val=0.70, ell_cs=0.08, ZX_mult=1.15, eta_fast=0.20, t_max=600.0):
        lo_ma, hi_ma = 0.0002, 0.0150
        for _ in range(13):
            mid = 0.5 * (lo_ma + hi_ma)
            rm = run_ode(Z_fold * 1.05, 0.02, M_A=mid, eta_fast=eta_fast, t_max=t_max, Z_stop=8.0, drag=0.08,
                         Psi_override=Psi_fold * 1.005, kappa_cs_val=kappa_cs_val, ell_cs=ell_cs,
                         ZX_mult=ZX_mult, stop_on_arrest=True, max_step=0.2)
            if rm["Z_end"] >= 7.9:
                hi_ma = mid
            else:
                lo_ma = mid
        return 0.5 * (lo_ma + hi_ma)

    # Verify convergence of true permanent-arrest separatrix across t_max = 400 vs 800
    MA_crit_400 = bisect_MA_crit(t_max=400.0)
    MA_crit = bisect_MA_crit(t_max=800.0)
    assert abs(MA_crit - MA_crit_400) < 1e-5
    assert 0.0020 < MA_crit < 0.0026
    print(f"  Converged permanent-arrest separatrix M_A,crit (t_max=400 vs 800): {MA_crit_400:.5f} vs {MA_crit:.5f}")

    # Vertical-CS parameter sensitivity sweep on M_A,crit
    print("  Vertical-CS parameter sensitivity sweep on M_A,crit:")
    ma_ell_lo = bisect_MA_crit(ell_cs=0.04)
    ma_ell_hi = bisect_MA_crit(ell_cs=0.16)
    ma_kap_lo = bisect_MA_crit(kappa_cs_val=0.35)
    ma_kap_hi = bisect_MA_crit(kappa_cs_val=1.05)
    ma_zx_lo = bisect_MA_crit(ZX_mult=1.05)
    ma_zx_hi = bisect_MA_crit(ZX_mult=1.30)
    ma_ef_hi = bisect_MA_crit(eta_fast=0.45)
    assert abs(ma_ell_lo / 0.04 - MA_crit / 0.08) / (MA_crit / 0.08) < 0.01
    assert abs(ma_ell_hi / 0.16 - MA_crit / 0.08) / (MA_crit / 0.08) < 0.01
    assert ma_kap_lo < MA_crit < ma_kap_hi
    print(f"    kappa_cs in [0.35, 0.70, 1.05] : M_A,crit = [{ma_kap_lo:.5f}, {MA_crit:.5f}, {ma_kap_hi:.5f}]")
    print(f"    ell_cs   in [0.04, 0.08, 0.16] : M_A,crit = [{ma_ell_lo:.5f}, {MA_crit:.5f}, {ma_ell_hi:.5f}] (exact M_A,crit/ell_cs = {MA_crit/0.08:.4f})")
    print(f"    Z_X/Zref in [1.05, 1.15, 1.30] : M_A,crit = [{ma_zx_lo:.5f}, {MA_crit:.5f}, {ma_zx_hi:.5f}]")
    print(f"    eta_fast in [0.20, 0.45]       : M_A,crit = [{MA_crit:.5f}, {ma_ef_hi:.5f}]")

    # --- 4: Reconnection Initiation Thresholds (Tether-Cutting / DAI & Breakout Duality) ---
    print("\n--- 4A: Tether-Cutting & Uniform Breakout Duality Theorem (dipole db=1.0) ---")
    max_duality_err = 0.0
    for Z0 in [0.15, 0.25, 0.30, 0.35, 0.45, 0.50, 0.55]:
        I0 = E_spl(Z0) / K_net(Z0)
        Psi0 = L_spl(Z0) * I0 - Phi_spl(Z0)
        Phi_FR0 = L_spl(Z0) * I0
        dPhi_tc = Psi_fold - Psi0
        f_bo = 1.0 - Psi0 / Psi_fold
        # Exact duality check: f_bo == (dPhi_tc/Psi0) / (1 + dPhi_tc/Psi0)
        f_bo_dual = (dPhi_tc / Psi0) / (1.0 + dPhi_tc / Psi0)
        max_duality_err = max(max_duality_err, abs(f_bo - f_bo_dual))
        nloc0 = 3.0 * Z0 / (Z0 + db)
        print(
            f"  Z0={Z0:.2f} (Z0/Zf={Z0/Z_fold:.2f}, n_loc={nloc0:.3f}): "
            f"dPhi_tc/Psi0={dPhi_tc/Psi0:6.4f}, dPhi_tc/Phi_FR0={dPhi_tc/Phi_FR0:6.4f}, f_bo_unif={f_bo:6.4f}"
        )
    print(f"  Max Tether-Cutting/Breakout Duality error: {max_duality_err:.2e}")
    assert max_duality_err < 1e-12

    print("\n--- 4B: Quadrupolar Breakout Efficiency Advantage (d1=0.4, d2=1.8, w_ov=0.50) ---")
    d1q, d2q, w_ov = 0.4, 1.8, 0.50
    Bc = lambda z: (1.0 + z / d1q) ** (-3.0)
    Bo = lambda z: (1.0 + z / d2q) ** (-3.0)
    Pc = CubicSpline(Z_g, [Phi_ex_exact(Z, Bc) for Z in Z_g])
    Po = CubicSpline(Z_g, [Phi_ex_exact(Z, Bo) for Z in Z_g])
    Ec = CubicSpline(Z_g, [E_exact(Z, Bc) for Z in Z_g])
    Eo = CubicSpline(Z_g, [E_exact(Z, Bo) for Z in Z_g])

    def Psi_q(Z, fov=0.0):
        Et = (1.0 - w_ov) * Ec(Z) + w_ov * (1.0 - fov) * Eo(Z)
        Pt = (1.0 - w_ov) * Pc(Z) + w_ov * (1.0 - fov) * Po(Z)
        return L_spl(Z) * (Et / K_net(Z)) - Pt

    def max_Psi_q(fov):
        Zs = np.geomspace(0.12, 8.0, 200)
        Ps = Psi_q(Zs, fov)
        k = int(np.argmax(Ps))
        r = minimize_scalar(lambda Z: -Psi_q(Z, fov), bounds=(Zs[max(0, k - 2)], Zs[min(len(Zs) - 1, k + 2)]), method="bounded")
        return -r.fun, r.x

    Pf0, Zf0 = max_Psi_q(0.0)
    print(f"  Quadrupolar Z_fold(f_ov=0) = {Zf0:.4f}, Psi_fold0 = {Pf0:.4f}")
    for Z0q in [0.20, 0.30, 0.45, 0.60]:
        Psi0q = Psi_q(Z0q, 0.0)
        f_unif = 1.0 - Psi0q / Pf0
        f_ov_c = brentq(lambda f: max_Psi_q(f)[0] - Psi0q, 0.0, 0.9999)
        _, Zfn = max_Psi_q(f_ov_c)
        Fc = (1.0 - w_ov) * 0.5 * d1q * (1.0 + Z0q / d1q) ** (-2.0)
        Fo = w_ov * 0.5 * d2q * (1.0 + Z0q / d2q) ** (-2.0)
        f_tot_q = f_ov_c * Fo / (Fc + Fo)
        eff = f_unif / f_tot_q
        print(f"  Z0={Z0q:.2f}: f_bo_unif={f_unif:.4f} | f_ov_crit={f_ov_c:.4f} (Z_fold {Zf0:.3f}->{Zfn:.3f}) | f_tot_quad={f_tot_q:.4f} | Eff={eff:.3f}")
        assert eff > 1.02

    # --- 5: Coupled Dynamical Early-Signature Timing Discriminants ---
    print("\n--- 5: Coupled Dynamical ODE Early-Signature Timing & Cross-Correlation ---")

    def analyze_ode(name, sim, v_sr, tau_A_min, mode="ideal"):
        t, Z, v, acc, pd = sim["t"], sim["Z"], sim["v"], sim["acc"], sim["phidot"]
        if mode == "ideal":
            v_thr = 2.0 * v_sr
        else:
            idx_f = int(np.where(Z >= Z_fold)[0][0])
            v_thr = 2.0 * float(np.median(v[1 : max(2, idx_f)]))
        t3 = float(t[np.where(v >= v_thr)[0][0]])
        t2 = float(t[np.where(pd >= 0.10 * np.max(pd))[0][0]])
        m = Z <= 4.5 * Z_fold
        tf, af, pf = t[m], acc[m], pd[m]
        t_pk_a, t_pk_p = float(tf[np.argmax(af)]), float(tf[np.argmax(pf)])
        tu = np.linspace(tf[0], tf[-1], 1000)
        dtu = tu[1] - tu[0]
        au = np.interp(tu, tf, af)
        pu = np.interp(tu, tf, pf)
        au_n = (au - np.mean(au)) / (np.std(au) + 1e-12)
        pu_n = (pu - np.mean(pu)) / (np.std(pu) + 1e-12)
        cc = np.correlate(pu_n, au_n, mode="full") / len(tu)
        lags = np.arange(-len(tu) + 1, len(tu)) * dtu
        lag_pa = float(lags[np.argmax(cc)])
        dt32 = t3 - t2
        print(
            f"  {name:34s} | t3={t3:5.2f} t2={t2:5.2f} | dt32={dt32:+6.2f} tA ({dt32*tau_A_min:+6.1f}m) | "
            f"tpk(p-a)={t_pk_p-t_pk_a:+5.2f} | cc_lag={lag_pa:+5.2f} (r={np.max(cc):.3f})"
        )
        return dt32, dt32 * tau_A_min, lag_pa

    s1 = run_ode(Z_fold * 1.12, 0.03, M_A=0.05, eta_fast=0.45, drag=0.04, Z_stop=6.0, Psi_override=Psi_fold * 1.005)
    s2 = run_ode(Z_fold * 1.08, 0.004, M_A=0.02, eta_fast=0.45, drag=0.04, Z_stop=6.0, Psi_override=Psi_fold * 1.002)
    s3 = run_ode(0.35, 0.0, M_A=0.05, eta_fast=0.45, tc_rate=0.05, drag=0.04, Z_stop=6.0)
    s4 = run_ode(0.35, 0.0, M_A=0.05, eta_fast=0.45, bo_rate=0.04, drag=0.04, Z_stop=6.0)
    dt1_tA, dt1_m, _ = analyze_ode("1. Ideal-TI (AR Hot Ch, tA=0.8m)", s1, 0.03, 0.8, "ideal")
    dt2_tA, dt2_m, _ = analyze_ode("2. Ideal-TI (Quiesc Fil, tA=7.0m)", s2, 0.004, 7.0, "ideal")
    dt3_tA, dt3_m, _ = analyze_ode("3. Tether-Cutting (Z0=0.35, tA=0.8m)", s3, 0.0, 0.8, "tc")
    dt4_tA, dt4_m, _ = analyze_ode("4. Breakout (Z0=0.35, tA=0.8m)", s4, 0.0, 0.8, "bo")

    # Verify ordering predictions:
    assert -4.0 <= dt1_m <= 0.0, f"AR hot channel Ideal-TI dt32={dt1_m} out of [-4, 0] min"
    assert -100.0 <= dt2_m <= -15.0, f"Quiescent filament Ideal-TI dt32={dt2_m} out of [-100, -15] min"
    assert dt3_m > 1.0, f"Tether-cutting dt32={dt3_m} should be > 0 (flare leads main accel)"

    # Module 5B: Timing-sign invariance audit across Vertical-CS parameters
    print("  Timing-sign invariance sweep across CS parameters (tau_A=0.8m):")
    for slbl, skw in [
        ("k_cs=0.35, eta_fast=0.25", dict(kappa_cs_val=0.35, eta_fast=0.25)),
        ("k_cs=1.05, eta_fast=0.65", dict(kappa_cs_val=1.05, eta_fast=0.65)),
        ("ell_cs=0.04, Z_X=1.05",    dict(ell_cs=0.04, ZX_mult=1.05)),
        ("ell_cs=0.16, Z_X=1.30",    dict(ell_cs=0.16, ZX_mult=1.30)),
    ]:
        st_ti = run_ode(Z_fold * 1.12, 0.03, M_A=0.05, drag=0.04, Z_stop=6.0, Psi_override=Psi_fold * 1.005, max_step=0.08, **skw)
        st_tc = run_ode(0.35, 0.0, M_A=0.05, tc_rate=0.05, drag=0.04, Z_stop=6.0, max_step=0.08, **skw)
        t3_ti = float(st_ti["t"][np.where(st_ti["v"] >= 0.06)[0][0]])
        t2_ti = float(st_ti["t"][np.where(st_ti["phidot"] >= 0.10 * np.max(st_ti["phidot"]))[0][0]])
        idx_ft = int(np.where(st_tc["Z"] >= Z_fold)[0][0])
        v_thrt = 2.0 * float(np.median(st_tc["v"][1 : max(2, idx_ft)]))
        t3_tc = float(st_tc["t"][np.where(st_tc["v"] >= v_thrt)[0][0]])
        t2_tc = float(st_tc["t"][np.where(st_tc["phidot"] >= 0.10 * np.max(st_tc["phidot"]))[0][0]])
        dt_ti_s = (t3_ti - t2_ti) * 0.8
        dt_tc_s = (t3_tc - t2_tc) * 0.8
        assert dt_ti_s < -0.5 and dt_tc_s > 2.0
        print(f"    {slbl:28s}: Ideal-TI dt32={dt_ti_s:+6.2f}m (<0) | Tether-Cut dt32={dt_tc_s:+6.2f}m (>0)")
    print("MODULES 3-5 PASSED.\n")


def verify_module_6():
    print("=" * 78)
    print("MODULE 6: EMPIRICAL VALIDATION ACROSS 6 OPENED SOLAR ERUPTION CATALOGS")
    print("=" * 78)

    # --- 6A: Jing et al. (2018) zero-free-parameter n_bar_crit(zeta) test (N=38: 26 E, 12 C) ---
    assert len(JING_2018) == 38
    jing_e, jing_c = [], []
    for row in JING_2018:
        no, dt, cls, ar, ec, efree, h, d, n_obs, tw = row
        zeta = 2.0 * h / d
        nc = compute_master_ncrit(zeta, a_over_Z=0.1, l_i=0.5, n_a=1.0)[0]
        rec = dict(no=no, dt=dt, cls=cls, ar=ar, ec=ec, h=h, d=d, zeta=zeta, n=n_obs, Tw=tw, nc=nc, margin=n_obs - nc)
        (jing_e if ec == "E" else jing_c).append(rec)

    tp_j = sum(x["n"] >= x["nc"] for x in jing_e)
    fp_j = sum(x["n"] >= x["nc"] for x in jing_c)
    max_c_margin = max(x["margin"] for x in jing_c)
    u_j, p_j = stats.mannwhitneyu([x["margin"] for x in jing_e], [x["margin"] for x in jing_c])
    auc_j = u_j / (len(jing_e) * len(jing_c))
    print(f"6A. Jing et al. (2018) [N=38: 26 E, 12 C]:")
    print(f"    Mean zeta = 2h/d: E={np.mean([x['zeta'] for x in jing_e]):.3f}, C={np.mean([x['zeta'] for x in jing_c]):.3f}")
    print(f"    Zero-param n >= n_bar_crit(zeta): TP={tp_j}/26, FP={fp_j}/12 (Precision={100*tp_j/(tp_j+fp_j):.1f}%, TSS={tp_j/26 - fp_j/12:.3f})")
    print(f"    Max margin (n - n_bar_crit) among all 12 Confined events: {max_c_margin:+.4f}")
    print(f"    Margin n - n_bar_crit(zeta): AUC={auc_j:.4f}, Mann-Whitney p={p_j:.5f}")
    assert tp_j == 12 and fp_j == 0 and max_c_margin < 0.0

    # --- 6B: Cross-Match Jing (2018) ∩ Baumgartner (2018) ∩ Duan (2019) ---
    assert len(DUAN_2019) == 45 and len(BAUMGARTNER_2018) == 44
    duan_map = {r[1]: r for r in DUAN_2019}
    jing_map = {r[1]: r for r in JING_2018}
    baum_map = {r[1]: r for r in BAUMGARTNER_2018}

    def match(dt, ar, cls, cmap):
        if dt in cmap:
            return cmap[dt]
        ymd = dt[:10]
        for k, v in cmap.items():
            if k[:10] == ymd and v[3] == ar and v[2][:2] == cls[:2]:
                return v
        return None

    jb_e, jb_c = [], []
    sub_e, sub_c = [], []
    for rj in JING_2018:
        rb = match(rj[1], rj[3], rj[2], baum_map)
        if rb is None:
            continue
        dh = rb[8] - rj[6]  # h_crit - h_apex
        rat = rb[8] / rj[6]  # h_crit / h_apex
        rec = (rj[8], rb[8], dh, rat, rb[9])  # (n_J, h_crit, dh, h_crit/h_apex, dphi)
        (jb_e if rj[4] == "E" else jb_c).append(rec)
        if rj[8] < 0.72:
            (sub_e if rj[4] == "E" else sub_c).append(rec)

    print(f"\n6B. Jing (2018) ∩ Baumgartner (2018) Cross-Match [N={len(jb_e)+len(jb_c)}: {len(jb_e)} E, {len(jb_c)} C]:")
    for idx, label in [(0, "n_J alone"), (1, "h_crit alone (Mm)"), (2, "dh = h_crit - h_apex (Mm)"), (3, "h_crit / h_apex")]:
        ve = [x[idx] for x in jb_e]
        vc = [x[idx] for x in jb_c]
        u, p = stats.mannwhitneyu(vc, ve)
        auc = max(u, len(ve) * len(vc) - u) / (len(ve) * len(vc))
        print(f"    {label:26s}: E med={np.median(ve):5.2f}, C med={np.median(vc):5.2f} | AUC={auc:.4f}, p={p:.6f}")
    u_sub, p_sub = stats.mannwhitneyu([x[2] for x in sub_c], [x[2] for x in sub_e])
    auc_sub = u_sub / (len(sub_e) * len(sub_c))
    print(f"    Sub-critical (n_J < 0.72) subset [N={len(sub_e)+len(sub_c)}: {len(sub_e)} E, {len(sub_c)} C]:")
    print(f"      dh = h_crit - h_apex: E med={np.median([x[2] for x in sub_e]):.1f} Mm, C med={np.median([x[2] for x in sub_c]):.1f} Mm | AUC={auc_sub:.4f}, p={p_sub:.5f}")
    assert len(jb_e) == 22 and len(jb_c) == 8
    assert auc_sub > 0.85 and p_sub < 0.01

    # --- 6C: Duan (2019) Q3 Sub-Critical Quadrant (n < 1.3 and |Tw| < 2.0) ∩ Baumgartner (2018) ---
    q3_all = [r for r in DUAN_2019 if r[6] < 1.3 and abs(r[5]) < 2.0]
    q3_e_hcr, q3_c_hcr, q3_e_dp, q3_c_dp = [], [], [], []
    for rd in q3_all:
        rb = match(rd[1], rd[3], rd[2], baum_map)
        if rb is None:
            continue
        if rd[4] == "E":
            q3_e_hcr.append(rb[8])
            if rb[9] is not None:
                q3_e_dp.append(rb[9])
        else:
            q3_c_hcr.append(rb[8])
            if rb[9] is not None:
                q3_c_dp.append(rb[9])
    u_qh, p_qh = stats.mannwhitneyu(q3_c_hcr, q3_e_hcr)
    u_qd, p_qd = stats.mannwhitneyu(q3_c_dp, q3_e_dp)
    print(f"\n6C. Duan (2019) Q3 Sub-Critical [N_total={len(q3_all)}: {sum(r[4]=='E' for r in q3_all)} E, {sum(r[4]=='C' for r in q3_all)} C] ∩ Baumgartner:")
    print(f"    Matched h_crit [N={len(q3_e_hcr)+len(q3_c_hcr)}: {len(q3_e_hcr)} E, {len(q3_c_hcr)} C]: E={np.mean(q3_e_hcr):.1f}+/-{np.std(q3_e_hcr):.1f} Mm vs C={np.mean(q3_c_hcr):.1f}+/-{np.std(q3_c_hcr):.1f} Mm | AUC={u_qh/(len(q3_e_hcr)*len(q3_c_hcr)):.4f}, p={p_qh:.5f}")
    print(f"    Matched dphi   [N={len(q3_e_dp)+len(q3_c_dp)}: {len(q3_e_dp)} E, {len(q3_c_dp)} C]: E max={max(q3_e_dp):.1f} deg (mean {np.mean(q3_e_dp):.1f}) vs C min={min(q3_c_dp):.1f} deg (mean {np.mean(q3_c_dp):.1f}) | U={u_qd:.1f}, AUC={u_qd/(len(q3_e_dp)*len(q3_c_dp)):.4f}, p={p_qd:.5f}")
    assert len(q3_all) == 25 and len(q3_e_dp) == 7 and len(q3_c_dp) == 4
    assert max(q3_e_dp) < min(q3_c_dp)  # 100% exact separation!

    # Audit of specific Baumgartner/Duan outliers
    ar12205 = duan_map["2014-11-07T17:26"]
    ar11261 = baum_map["2011-07-30T02:09"]
    print(f"    Outlier audit: AR 12205 (h_crit=45.5, dphi=55.3, E) has Duan |Tw|={abs(ar12205[5]):.2f} (q_a={1/abs(ar12205[5]):.2f}, kink-bypassed)")
    print(f"    Outlier audit: AR 11261 (h_crit=21.7, C) has dphi={ar11261[9]:.1f} deg (tan={math.tan(math.radians(ar11261[9])):.2f}) & Duan |Tw|={abs(duan_map['2011-07-30T02:09'][5]):.2f}")
    assert abs(ar12205[5]) == 3.55 and ar11261[9] == 59.0

    # --- 6D: Cheng et al. (2020) Timing-Lag Scaling Law [N=12] ---
    dt32 = np.array([r[2] for r in CHENG_2020], dtype=float)
    dt42 = np.array([r[3] for r in CHENG_2020], dtype=float)
    hc = np.array([r[6] for r in CHENG_2020], dtype=float)
    vsr = np.array([r[5] for r in CHENG_2020], dtype=float)
    tau_rise = (hc * 1000.0) / (vsr * 60.0)  # minutes
    idx_cme = [i for i, r in enumerate(CHENG_2020) if r[10] is not None]
    tau_A_prx = np.array([CHENG_2020[i][6] * 1000.0 / (CHENG_2020[i][10] * 60.0) for i in idx_cme])
    rs_rise = stats.spearmanr(-dt32, tau_rise)
    rs_42 = stats.spearmanr(-dt42, tau_rise)
    rs_tA = stats.spearmanr(-dt32[idx_cme], tau_A_prx)
    print(f"\n6D. Cheng et al. (2020) Early Kinematics & Timing [N=12: 6 Hot Channels, 6 Filaments]:")
    print(f"    Spearman(-dt32 vs hc/v_sr)  [N=12]: r_s={rs_rise.statistic:.4f}, p={rs_rise.pvalue:.6f}")
    print(f"    Spearman(-dt42 vs hc/v_sr)  [N=12]: r_s={rs_42.statistic:.4f}, p={rs_42.pvalue:.6f}")
    print(f"    Spearman(-dt32 vs hc/v_CME) [N=11]: r_s={rs_tA.statistic:.4f}, p={rs_tA.pvalue:.6f}")
    # Verify H5 smoking gun: unique positive dt32, deepest sub-critical n0, power-law better than exponential
    h5 = [r for r in CHENG_2020 if r[0] == "H5"][0]
    print(f"    H5 smoking gun: dt32={h5[2]:+d}m (unique >0), n0={h5[9]:.2f} (lowest of all 12), chi2_pl={h5[12]} < chi2_exp={h5[11]}")
    assert rs_rise.statistic > 0.90 and rs_rise.pvalue < 1e-4
    assert h5[2] > 0 and h5[9] == min(r[9] for r in CHENG_2020) and h5[12] < h5[11]

    # --- 6E: Gupta et al. (2021, 2024) [N=10: 5 E, 5 C] ---
    ge = [r for r in GUPTA_2021_2024 if r[2] == "E"]
    gc = [r for r in GUPTA_2021_2024 if r[2] == "C"]
    rat_e = [r[3] / r[4] for r in ge]
    rat_c = [r[3] / r[4] for r in gc]
    u_g, p_g = stats.mannwhitneyu(rat_c, rat_e)
    print(f"\n6E. Gupta et al. (2021, 2024) [N=10: 5 E, 5 C]:")
    print(f"    h_crit(0.8)/h_center: E=[{min(rat_e):.2f}, {max(rat_e):.2f}] (Z0/Zf in [{1/max(rat_e):.2f}, {1/min(rat_e):.2f}])")
    print(f"                          C=[{min(rat_c):.2f}, {max(rat_c):.2f}] (Z0/Zf in [{1/max(rat_c):.2f}, {1/min(rat_c):.2f}])")
    print(f"    Exact 10/10 separation: AUC={u_g/25.0:.4f}, Mann-Whitney p={p_g:.5f}")
    assert max(rat_e) < min(rat_c) and u_g == 25.0

    # --- 6F: Wang et al. (2017) Monotonic (I) vs Saddle (S) Profiles [N=60: 35 E, 25 C] ---
    assert len(WANG_2017) == 60
    c_I = [r[7] for r in WANG_2017 if r[4] == "C" and r[5] == "I"]
    c_S = [r[7] for r in WANG_2017 if r[4] == "C" and r[5] == "S"]
    e_I = [r[7] for r in WANG_2017 if r[4] == "E" and r[5] == "I"]
    e_S = [r[7] for r in WANG_2017 if r[4] == "E" and r[5] == "S"]
    u_wI, p_wI = stats.mannwhitneyu(c_I, e_I)
    u_cIS, p_cIS = stats.mannwhitneyu(c_I, c_S)
    print(f"\n6F. Wang et al. (2017) [N=60: 35 E, 25 C]:")
    print(f"    Monotonic I [N={len(e_I)+len(c_I)}]: E med={np.median(e_I):.1f} Mm, C med={np.median(c_I):.1f} Mm | AUC={u_wI/(len(e_I)*len(c_I)):.4f}, p={p_wI:.5f}")
    print(f"    Saddle S    [N={len(e_S)+len(c_S)}]: E med={np.median(e_S):.1f} Mm, C med={np.median(c_S):.1f} Mm (C vals={sorted(c_S)})")
    print(f"    Confined I vs Confined S: C_I med={np.median(c_I):.1f} vs C_S med={np.median(c_S):.1f} Mm (p={p_cIS:.5f})")
    assert np.median(c_S) < 0.5 * np.median(c_I)
    print("MODULE 6 PASSED.\n")


if __name__ == "__main__":
    t0 = time.time()
    verify_module_1()
    verify_module_2()
    verify_module_3_4_5()
    verify_module_6()
    print(f"ALL VERIFICATION MODULES PASSED in {time.time() - t0:.2f} s.")
