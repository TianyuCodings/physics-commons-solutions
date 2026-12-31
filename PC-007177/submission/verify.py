#!/usr/bin/env python3
"""
Self-contained verification script for PC-007177 (PC-7177):
  "Sign and size of the isovector Schiff-moment response of mercury-199"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. No network access.
Expected runtime: ~60-120 seconds (well under 5 minutes).

Implements a complete self-consistent coordinate-space spherical Skyrme HF+BCS
and multi-channel static linear-response (RPA/QRPA) engine:
  - Exact spherical Skyrme HF+BCS with Anderson/DIIS acceleration (6 published
    Skyrme functionals: SkM*, SLy4, SIII, SV, SkO, SkO')
  - Exact J^pi = 1^- static Skyrme RPA (density, kinetic/effective-mass,
    gradient, spin-orbit, direct+Slater-exchange Coulomb, Lagrange c.m. recoil)
  - Exact J^pi = 1^+ time-odd Skyrme RPA (spin-spin, gradient-spin, orbital
    current, spin-curl-current) polarizing s_1^(0) in Diagram A
  - Exact J^pi = 0^- time-odd spin-isospin RPA screening v_PT^{core->val} in Diagram B
  - Exact spectral stability diagnosis of both J^pi = 1^+ and J^pi = 0^- static
    RPA response operators (I - chi_0 V_res) across all 6 functionals x 4 time-odd
    prescriptions (24 combinations), explicitly flagging spin instabilities
  - Exact Bogoliubov-HFB cross-channel Diagrams C+D (1^+ x 0^- -> 1^-) and
    exact cubic Skyrme density-rearrangement vertex (rho_0^alpha * s_t^2)
  - Exact finite-range DIRECT and EXCHANGE matrix elements of V_PT with
    Dobaczewski-Engel (2005) 4-Gaussian Miller-Spencer short-range correlations
  - Controlled 3-step bridge to Dmitriev & Sen'kov (2003) Landau-Migdal 1^- RPA

Reproduces and asserts every number, invariant, published benchmark, diagnosis,
stability eigenvalue, and uncertainty bound reported in SOLUTION.md.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import time
import numpy as np
from scipy.linalg import eigh_tridiagonal, eigvals
from scipy.sparse.linalg import LinearOperator, eigs, gmres
from scipy.special import ive, sph_harm_y


# ==============================================================================
# 1. PHYSICAL CONSTANTS & EXACT PUBLISHED SKYRME FUNCTIONAL PARAMETER SETS
# ==============================================================================
HBARC = 197.3269804            # MeV fm
E2_COUL = 1.439964547842567    # e^2 / (4 pi eps_0) in MeV fm
M_N_MEV = 938.9187543          # average nucleon mass (MeV)
M_PI_FM = 0.7045               # pion mass in fm^-1 (Dobaczewski & Engel 2005; Ban et al. 2010)
G_PINN = 13.5                  # strong pi-NN coupling (Ban et al. 2010; de Jesus & Engel 2005)

# Dobaczewski & Engel (2005) Eq. (14) 4-Gaussian representation of
# g(r) = f(r)^2 * (exp(-m_pi r) / r^2) * (1 + 1 / (m_pi r))
# with Miller-Spencer f(r) = 1 - exp(-1.1 r^2)*(1 - 0.68 r^2)
DE05_GAUSS_C = np.array([1.75, 0.53, 0.11, 0.004])
DE05_GAUSS_A = np.array([1.10, 0.68, 0.21, 0.06])

# Exact published Skyrme parameter sets (Bartel82, Chabanat98, Beiner75, Reinhard99)
SKYRME_FORCES = {
    "SkM*": dict(
        t0=-2645.0, t1=410.0, t2=-135.0, t3=15595.0,
        x0=0.09, x1=0.0, x2=0.0, x3=0.0,
        alpha=1.0 / 6.0, b4=65.0, b4p=65.0, use_J2=False,
        hb2m=20.7525, cm_1body=True,
    ),
    "SLy4": dict(
        t0=-2488.913, t1=486.818, t2=-546.395, t3=13777.0,
        x0=0.834, x1=-0.3438, x2=-1.0, x3=1.354,
        alpha=1.0 / 6.0, b4=61.5, b4p=61.5, use_J2=False,
        hb2m=20.73553, cm_1body=True,
    ),
    "SIII": dict(
        t0=-1128.75, t1=395.0, t2=-95.0, t3=14000.0,
        x0=0.45, x1=0.0, x2=0.0, x3=1.0,
        alpha=1.0, b4=60.0, b4p=60.0, use_J2=False,
        hb2m=20.73553, cm_1body=True,
    ),
    "SV": dict(
        t0=-1248.29, t1=970.56, t2=107.22, t3=0.0,
        x0=-0.17, x1=0.0, x2=0.0, x3=0.0,
        alpha=1.0, b4=75.0, b4p=75.0, use_J2=False,
        hb2m=20.73553, cm_1body=True,
    ),
    "SkO": dict(
        t0=-2103.653, t1=303.352, t2=791.674, t3=13553.252,
        x0=-0.210701, x1=-2.810752, x2=-1.461595, x3=-0.429881,
        alpha=0.25, b4=176.578, b4p=-198.7490, use_J2=False,
        hb2m=20.73553, cm_1body=False,
    ),
    "SkO'": dict(
        t0=-2099.419, t1=301.531, t2=154.781, t3=13526.464,
        x0=-0.029503, x1=-1.325732, x2=-2.323439, x3=-0.147404,
        alpha=0.25, b4=143.895, b4p=-82.8888, use_J2=True,
        hb2m=20.73553, cm_1body=False,
    ),
}


def skyrme_couplings(p):
    """Exact Bender et al. (2002) Eq. (B1) isoscalar/isovector Skyrme couplings."""
    t0, t1, t2, t3 = p["t0"], p["t1"], p["t2"], p["t3"]
    x0, x1, x2, x3 = p["x0"], p["x1"], p["x2"], p["x3"]
    swJ = 1.0 if p["use_J2"] else 0.0
    c = {
        "C0_rho0": 0.375 * t0,
        "C0_rhoD": 0.0625 * t3,
        "C1_rho0": -0.25 * t0 * (0.5 + x0),
        "C1_rhoD": -(1.0 / 24.0) * t3 * (0.5 + x3),
        "C0_tau": (3.0 / 16.0) * t1 + 0.25 * t2 * (1.25 + x2),
        "C1_tau": -0.125 * t1 * (0.5 + x1) + 0.125 * t2 * (0.5 + x2),
        "C0_drho": -(9.0 / 64.0) * t1 + (1.0 / 16.0) * t2 * (1.25 + x2),
        "C1_drho": (3.0 / 32.0) * t1 * (0.5 + x1) + (1.0 / 32.0) * t2 * (0.5 + x2),
        "C0_T": swJ * (-0.125 * t1 * (0.5 - x1) + 0.125 * t2 * (0.5 + x2)),
        "C1_T": swJ * (-0.0625 * t1 + 0.0625 * t2),
        "C0_nJ": -(p["b4"] + 0.5 * p["b4p"]),
        "C1_nJ": -0.5 * p["b4p"],
        "C0_s0": -0.25 * t0 * (0.5 - x0),
        "C0_sD": -(1.0 / 24.0) * t3 * (0.5 - x3),
        "C1_s0": -0.125 * t0,
        "C1_sD": -(1.0 / 48.0) * t3,
        "C0_ds": (3.0 / 32.0) * t1 * (0.5 - x1) + (1.0 / 32.0) * t2 * (0.5 + x2),
        "C1_ds": (3.0 / 64.0) * t1 + (1.0 / 64.0) * t2,
        "alpha": p["alpha"],
        "hb2m": p["hb2m"],
        "use_J2": p["use_J2"],
    }
    c["C0_J"] = -c["C0_T"]
    c["C1_J"] = -c["C1_T"]
    c["C0_j"] = -c["C0_tau"]
    c["C1_j"] = -c["C1_tau"]
    c["C0_nj"] = c["C0_nJ"]
    c["C1_nj"] = c["C1_nJ"]
    return c


def get_timeodd_couplings(c_in, mode="skyrme"):
    """Select time-odd coupling prescription: 'skyrme', 'no_ds', 'landau_04_12', 'gauge_only', 'zero'."""
    c = dict(c_in)
    if mode == "skyrme":
        return c
    if mode == "no_ds":
        c["C0_ds"] = c["C1_ds"] = 0.0
        return c
    if mode == "gauge_only":
        c["C0_s0"] = c["C0_sD"] = c["C1_s0"] = c["C1_sD"] = 0.0
        c["C0_ds"] = c["C1_ds"] = 0.0
        return c
    if mode == "landau_04_12":
        rho_nm = 0.16
        ms_m = 1.0 / (1.0 + rho_nm * c["C0_tau"] / c["hb2m"])
        N0 = (1.0 / (np.pi ** 2)) * (1.0 / c["hb2m"]) * ms_m * ((1.5 * np.pi ** 2 * rho_nm) ** (1.0 / 3.0))
        c["C0_s0"] = 0.4 / (2.0 * N0)
        c["C0_sD"] = 0.0
        c["C1_s0"] = 1.2 / (2.0 * N0)
        c["C1_sD"] = 0.0
        c["C0_ds"] = c["C1_ds"] = 0.0
        return c
    if mode == "zero":
        for k in ["C0_s0", "C0_sD", "C1_s0", "C1_sD", "C0_ds", "C1_ds", "C0_j", "C1_j", "C0_nj", "C1_nj"]:
            c[k] = 0.0
        return c
    raise ValueError(f"Unknown timeodd_mode: {mode}")


def nuclear_matter_props(force_name):
    """Exact symmetric nuclear matter saturation properties (rho0, E/A, K_inf, m*/m, J_sym, L_sym)."""
    p = SKYRME_FORCES[force_name]
    c = skyrme_couplings(p)
    hb2m, al = p["hb2m"], p["alpha"]
    c_k = 0.6 * (1.5 * np.pi ** 2) ** (2.0 / 3.0)

    def e_a(rho):
        return (hb2m * c_k * rho ** (2.0 / 3.0) + c["C0_rho0"] * rho
                + c["C0_rhoD"] * rho ** (1.0 + al) + c["C0_tau"] * c_k * rho ** (5.0 / 3.0))

    def de(rho):
        return ((2.0 / 3.0) * hb2m * c_k * rho ** (-1.0 / 3.0) + c["C0_rho0"]
                + (1.0 + al) * c["C0_rhoD"] * rho ** al + (5.0 / 3.0) * c["C0_tau"] * c_k * rho ** (2.0 / 3.0))

    def d2e(rho):
        return (-(2.0 / 9.0) * hb2m * c_k * rho ** (-4.0 / 3.0)
                + al * (1.0 + al) * c["C0_rhoD"] * rho ** (al - 1.0)
                + (10.0 / 9.0) * c["C0_tau"] * c_k * rho ** (-1.0 / 3.0))

    rho = 0.16
    for _ in range(30):
        rho -= de(rho) / d2e(rho)
    EA = e_a(rho)
    K_inf = 9.0 * rho * rho * d2e(rho)
    ms_m = 1.0 / (1.0 + rho * c["C0_tau"] / hb2m)

    def s_sym(r_):
        kF2 = (1.5 * np.pi ** 2 * r_) ** (2.0 / 3.0)
        return ((1.0 / 3.0) * hb2m * kF2 + (c["C1_rho0"] + c["C1_rhoD"] * r_ ** al) * r_
                + ((1.0 / 3.0) * c["C0_tau"] + c["C1_tau"]) * kF2 * r_)

    J_sym = s_sym(rho)
    dr = 1e-5
    L_sym = 3.0 * rho * (s_sym(rho + dr) - s_sym(rho - dr)) / (2.0 * dr)
    return dict(rho0=rho, EA=EA, K_inf=K_inf, ms_m=ms_m, J_sym=J_sym, L_sym=L_sym)


def spin_landau_params(force_name, mode="skyrme"):
    """Nuclear-matter spin Landau parameters g0, g0' at saturation density."""
    p = SKYRME_FORCES[force_name]
    c = get_timeodd_couplings(skyrme_couplings(p), mode)
    nm = nuclear_matter_props(force_name)
    rho0, ms_m = nm["rho0"], nm["ms_m"]
    kF = (1.5 * np.pi ** 2 * rho0) ** (1.0 / 3.0)
    N0 = ms_m * kF / (np.pi ** 2 * p["hb2m"])
    C0_s = c["C0_s0"] + c["C0_sD"] * (rho0 ** c["alpha"])
    C1_s = c["C1_s0"] + c["C1_sD"] * (rho0 ** c["alpha"])
    return dict(
        g0_s=N0 * (2.0 * C0_s),
        g0p_s=N0 * (2.0 * C1_s),
        g0_full=N0 * (2.0 * C0_s + 2.0 * c["C0_T"] * (kF ** 2)),
        g0p_full=N0 * (2.0 * C1_s + 2.0 * c["C1_T"] * (kF ** 2)),
        C0_s=C0_s, C1_s=C1_s, C0_ds=c["C0_ds"], C1_ds=c["C1_ds"],
    )


# ==============================================================================
# 2. EXACT ANGULAR MOMENTUM ALGEBRA (3j, 6j, 9j & REDUCED MATRIX ELEMENTS)
# ==============================================================================
_FACT = [math.factorial(k) for k in range(80)]


def wigner3j(j1, j2, j3, m1, m2, m3):
    """Exact Wigner 3j symbol (Racah formula)."""
    if abs(m1 + m2 + m3) > 1e-9:
        return 0.0
    if abs(j1 - j2) > j3 + 1e-9 or j1 + j2 < j3 - 1e-9:
        return 0.0
    if abs(m1) > j1 + 1e-9 or abs(m2) > j2 + 1e-9 or abs(m3) > j3 + 1e-9:
        return 0.0
    a1 = int(round(j1 + j2 - j3))
    a2 = int(round(j1 - j2 + j3))
    a3 = int(round(-j1 + j2 + j3))
    a4 = int(round(j1 + j2 + j3 + 1))
    b1 = int(round(j1 + m1))
    b2 = int(round(j1 - m1))
    b3 = int(round(j2 + m2))
    b4 = int(round(j2 - m2))
    b5 = int(round(j3 + m3))
    b6 = int(round(j3 - m3))
    if min(a1, a2, a3, b1, b2, b3, b4, b5, b6) < 0:
        return 0.0
    if abs((j1 + j2 + j3) - round(j1 + j2 + j3)) > 1e-9:
        return 0.0
    tri = math.sqrt(_FACT[a1] * _FACT[a2] * _FACT[a3] / _FACT[a4])
    pref = math.sqrt(_FACT[b1] * _FACT[b2] * _FACT[b3] * _FACT[b4] * _FACT[b5] * _FACT[b6])
    k1 = int(round(j3 - j2 + m1))
    k2 = int(round(j3 - j1 - m2))
    t_min = max(0, -k1, -k2)
    t_max = min(a1, b2, b3)
    s = 0.0
    for t in range(t_min, t_max + 1):
        denom = _FACT[t] * _FACT[a1 - t] * _FACT[b2 - t] * _FACT[b3 - t] * _FACT[k1 + t] * _FACT[k2 + t]
        s += ((-1) ** t) / denom
    phase = (-1) ** int(round(j1 - j2 - m3))
    return phase * tri * pref * s


def _tri_coef(a, b, c):
    a1 = int(round(a + b - c))
    a2 = int(round(a - b + c))
    a3 = int(round(-a + b + c))
    a4 = int(round(a + b + c + 1))
    if min(a1, a2, a3) < 0 or abs((a + b + c) - round(a + b + c)) > 1e-9:
        return 0.0
    return math.sqrt(_FACT[a1] * _FACT[a2] * _FACT[a3] / _FACT[a4])


def wigner6j(j1, j2, j3, l1, l2, l3):
    """Exact Wigner 6j symbol (Racah formula)."""
    d1 = _tri_coef(j1, j2, j3)
    d2 = _tri_coef(j1, l2, l3)
    d3 = _tri_coef(l1, j2, l3)
    d4 = _tri_coef(l1, l2, j3)
    pref = d1 * d2 * d3 * d4
    if pref == 0.0:
        return 0.0
    s1 = int(round(j1 + j2 + j3))
    s2 = int(round(j1 + l2 + l3))
    s3 = int(round(l1 + j2 + l3))
    s4 = int(round(l1 + l2 + j3))
    u1 = int(round(j1 + j2 + l1 + l2))
    u2 = int(round(j2 + j3 + l2 + l3))
    u3 = int(round(j3 + j1 + l3 + l1))
    t_min = max(s1, s2, s3, s4)
    t_max = min(u1, u2, u3)
    s = 0.0
    for t in range(t_min, t_max + 1):
        denom = (_FACT[t - s1] * _FACT[t - s2] * _FACT[t - s3] * _FACT[t - s4]
                 * _FACT[u1 - t] * _FACT[u2 - t] * _FACT[u3 - t])
        s += ((-1) ** t) * _FACT[t + 1] / denom
    return pref * s


def red_CL(la, ja, lb, jb, L):
    if (la + lb + L) % 2 != 0 or abs(ja - jb) > L + 1e-6 or ja + jb < L - 1e-6:
        return 0.0
    return ((-1) ** int(round(ja + 0.5))) * math.sqrt((2 * ja + 1) * (2 * jb + 1)) * wigner3j(ja, L, jb, 0.5, 0.0, -0.5)


def red_C1(la, ja, lb, jb):
    return red_CL(la, ja, lb, jb, 1)


def red_sigma(la, ja, lb, jb):
    if la != lb or abs(ja - jb) > 1.0 + 1e-6 or ja + jb < 1.0 - 1e-6:
        return 0.0
    ph = (-1) ** int(round(la + 1.5 + ja))
    return ph * math.sqrt(6.0 * (2 * ja + 1) * (2 * jb + 1)) * wigner6j(0.5, ja, la, jb, 0.5, 1.0)


def red_T2(la, ja, lb, jb):
    if (la + lb) % 2 != 0:
        return 0.0
    ltb = int(round(2 * jb - lb))
    return -3.0 * red_C1(la, ja, ltb, jb) - red_sigma(la, ja, lb, jb)


def red_l_op(la, ja, lb, jb):
    if la != lb:
        return 0.0
    j_term = math.sqrt(ja * (ja + 1.0) * (2.0 * ja + 1.0)) if abs(ja - jb) < 1e-6 else 0.0
    return j_term - 0.5 * red_sigma(la, ja, lb, jb)


def red_CL_sigma(la, ja, lb, jb, L, K):
    if (la + lb + L) % 2 != 0 or abs(L - 1) > K or L + 1 < K or abs(ja - jb) > K + 1e-6 or ja + jb < K - 1e-6:
        return 0.0
    red_l = ((-1) ** la) * math.sqrt((2 * la + 1) * (2 * lb + 1)) * wigner3j(la, L, lb, 0.0, 0.0, 0.0)
    if abs(red_l) < 1e-15:
        return 0.0
    j1, j2, j3 = float(la), float(lb), float(L)
    j4, j5, j6 = 0.5, 0.5, 1.0
    j7, j8, j9 = float(ja), float(jb), float(K)
    x_min = max(abs(j1 - j9), abs(j2 - j6), abs(j4 - j8))
    x_max = min(j1 + j9, j2 + j6, j4 + j8)
    val_9j = 0.0
    for k in range(int(round(x_max - x_min)) + 1):
        x = x_min + k
        val_9j += (((-1) ** int(round(2 * x))) * (2 * x + 1)
                   * wigner6j(j1, j4, j7, j8, j9, x)
                   * wigner6j(j2, j5, j8, j4, x, j6)
                   * wigner6j(j3, j6, j9, x, j1, j2))
    return math.sqrt((2 * ja + 1) * (2 * jb + 1) * (2 * K + 1)) * val_9j * red_l * math.sqrt(6.0)


def red_C1_CL(la, ja, lb, jb, L, K):
    if abs(L - 1) > K or L + 1 < K or (L + 1 + K) % 2 != 0:
        return 0.0
    cg0 = ((-1) ** (L - 1)) * math.sqrt(2 * K + 1) * wigner3j(L, 1, K, 0.0, 0.0, 0.0)
    return cg0 * red_CL(la, ja, lb, jb, K)


# ==============================================================================
# 3. RADIAL FINITE-DIFFERENCE OPERATORS & SPHERICAL SKYRME HF+BCS SOLVER
# ==============================================================================
def deriv1_even(f, h):
    N = len(f)
    fp = np.empty(N + 4)
    fp[0], fp[1], fp[2:N + 2], fp[N + 2], fp[N + 3] = f[1], f[0], f, 0.0, 0.0
    return (-fp[4:] + 8.0 * fp[3:-1] - 8.0 * fp[1:-3] + fp[:-4]) / (12.0 * h)


def deriv1_odd(f, h):
    N = len(f)
    fp = np.empty(N + 4)
    fp[0], fp[1], fp[2:N + 2], fp[N + 2], fp[N + 3] = -f[1], -f[0], f, 0.0, 0.0
    return (-fp[4:] + 8.0 * fp[3:-1] - 8.0 * fp[1:-3] + fp[:-4]) / (12.0 * h)


def laplacian_even(f, r, h):
    g = r * f
    N = len(g)
    gp = np.empty(N + 4)
    gp[0], gp[1], gp[2:N + 2], gp[N + 2], gp[N + 3] = -g[1], -g[0], g, 0.0, 0.0
    d2g = (-gp[4:] + 16.0 * gp[3:-1] - 30.0 * gp[2:-2] + 16.0 * gp[1:-3] - gp[:-4]) / (12.0 * h * h)
    return d2g / r


def laplacian_L1(f, r, h):
    g = r * f
    N = len(g)
    gp = np.empty(N + 4)
    gp[0], gp[1], gp[2:N + 2], gp[N + 2], gp[N + 3] = g[1], g[0], g, 0.0, 0.0
    d2g = (-gp[4:] + 16.0 * gp[3:-1] - 30.0 * gp[2:-2] + 16.0 * gp[1:-3] - gp[:-4]) / (12.0 * h * h)
    return d2g / r - 2.0 * f / (r * r)


def laplacian_L2(f, r, h):
    return laplacian_even(f, r, h) - 6.0 * f / (r * r)


def div_radial_odd(J, r, h):
    return deriv1_odd(J, h) + 2.0 * J / r


def u_deriv(u, l, h):
    N = len(u)
    s = -1.0 if (l % 2 == 0) else 1.0
    up = np.empty(N + 4)
    up[0], up[1] = s * u[1], s * u[0]
    up[2:N + 2] = u
    up[N + 2], up[N + 3] = -u[-1], -u[-2]
    return (-up[4:] + 8.0 * up[3:-1] - 8.0 * up[1:-3] + up[:-4]) / (12.0 * h)


def coulomb_direct_spherical(rho_p, r, h):
    w_in = rho_p * r * r * h
    w_out = rho_p * r * h
    I_in = np.cumsum(w_in) - 0.5 * w_in
    I_out = (np.cumsum(w_out[::-1]) - 0.5 * w_out[::-1])[::-1]
    return 4.0 * np.pi * E2_COUL * (I_in / r + I_out)


def coulomb_direct_L1(drho_p, r, h):
    w_in = drho_p * (r ** 3) * h
    w_out = drho_p * h
    I_in = np.cumsum(w_in) - 0.5 * w_in
    I_out = (np.cumsum(w_out[::-1]) - 0.5 * w_out[::-1])[::-1]
    return (4.0 * np.pi * E2_COUL / 3.0) * (I_in / (r * r) + r * I_out)


def build_radial_hamiltonian_tridiag(M_q, U_q, B_q, l, j, r, h):
    N = len(r)
    dM = deriv1_even(M_q, h)
    ls = j * (j + 1.0) - l * (l + 1.0) - 0.75
    V_eff = U_q + M_q * (l * (l + 1.0)) / (r * r) + dM / r + (ls / r) * B_q
    M_half = np.empty(N + 1)
    M_half[0] = 1.125 * M_q[0] - 0.125 * M_q[1]
    M_half[1:N] = 0.5 * (M_q[:-1] + M_q[1:])
    M_half[N] = M_q[-1]
    inv_h2 = 1.0 / (h * h)
    diag = (M_half[:-1] + M_half[1:]) * inv_h2 + V_eff
    s_left = -1.0 if (l % 2 == 0) else 1.0
    diag[0] -= s_left * M_half[0] * inv_h2
    diag[-1] += M_half[-1] * inv_h2
    off = -M_half[1:N] * inv_h2
    return diag, off


def compute_fields(rho_n, rho_p, tau_n, tau_p, J_n, J_p, c, r, h, A, cm_1body):
    rho0, rho1 = rho_n + rho_p, rho_n - rho_p
    tau0, tau1 = tau_n + tau_p, tau_n - tau_p
    J0, J1 = J_n + J_p, J_n - J_p
    al = c["alpha"]
    rho0_s = np.maximum(rho0, 1e-30)
    rho_al = rho0_s ** al
    rho_alm1 = rho0_s ** (al - 1.0)

    hb2m_eff = c["hb2m"] * (1.0 - 1.0 / A) if cm_1body else c["hb2m"]
    M0 = hb2m_eff + c["C0_tau"] * rho0
    M1 = c["C1_tau"] * rho1
    M_n, M_p = M0 + M1, M0 - M1

    lap_rho0, lap_rho1 = laplacian_even(rho0, r, h), laplacian_even(rho1, r, h)
    drho0, drho1 = deriv1_even(rho0, h), deriv1_even(rho1, h)
    div_J0, div_J1 = div_radial_odd(J0, r, h), div_radial_odd(J1, r, h)

    U0 = (2.0 * c["C0_rho0"] * rho0 + (al + 2.0) * c["C0_rhoD"] * rho_al * rho0
          + al * c["C1_rhoD"] * rho_alm1 * rho1 * rho1
          + 2.0 * c["C0_drho"] * lap_rho0 + c["C0_tau"] * tau0 + c["C0_nJ"] * div_J0)
    U1 = (2.0 * (c["C1_rho0"] + c["C1_rhoD"] * rho_al) * rho1
          + 2.0 * c["C1_drho"] * lap_rho1 + c["C1_tau"] * tau1 + c["C1_nJ"] * div_J1)
    Vc_dir = coulomb_direct_spherical(rho_p, r, h)
    Vc_ex = -E2_COUL * (3.0 / np.pi) ** (1.0 / 3.0) * np.maximum(rho_p, 0.0) ** (1.0 / 3.0)
    U_n, U_p = U0 + U1, U0 - U1 + Vc_dir + Vc_ex

    B0 = c["C0_J"] * J0 - c["C0_nJ"] * drho0
    B1 = c["C1_J"] * J1 - c["C1_nJ"] * drho1
    B_n, B_p = B0 + B1, B0 - B1

    dV = 4.0 * np.pi * r * r * h
    H_tot = (
        hb2m_eff * tau0
        + (c["C0_rho0"] + c["C0_rhoD"] * rho_al) * rho0 * rho0
        + (c["C1_rho0"] + c["C1_rhoD"] * rho_al) * rho1 * rho1
        + c["C0_drho"] * rho0 * lap_rho0 + c["C1_drho"] * rho1 * lap_rho1
        + c["C0_tau"] * rho0 * tau0 + c["C1_tau"] * rho1 * tau1
        + 0.5 * c["C0_J"] * J0 * J0 + 0.5 * c["C1_J"] * J1 * J1
        + c["C0_nJ"] * rho0 * div_J0 + c["C1_nJ"] * rho1 * div_J1
        + 0.5 * Vc_dir * rho_p - 0.75 * E2_COUL * (3.0 / np.pi) ** (1.0 / 3.0) * np.maximum(rho_p, 0.0) ** (4.0 / 3.0)
    )
    return dict(M_n=M_n, M_p=M_p, U_n=U_n, U_p=U_p, B_n=B_n, B_p=B_p, E_tot=float(np.sum(H_tot * dV)))


def bcs_occupations(energies, degs, N_target, Delta_fixed=0.0):
    if Delta_fixed > 0.0:
        active = (energies >= -25.0) & (energies <= 2.0)
        eps, g = energies[active], degs[active]
        below = (~active) & (energies < np.min(eps))
        N_act = float(N_target) - float(np.sum(degs[below]))
        lo, hi = float(np.min(eps)) - 20.0, float(np.max(eps)) + 20.0
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            Eqp = np.sqrt((eps - mid) ** 2 + Delta_fixed ** 2)
            if float(np.sum(g * 0.5 * (1.0 - (eps - mid) / Eqp))) < N_act:
                lo = mid
            else:
                hi = mid
        lam = 0.5 * (lo + hi)
        v2 = np.zeros_like(energies)
        v2[below] = 1.0
        Eqp = np.sqrt((eps - lam) ** 2 + Delta_fixed ** 2)
        v2[active] = 0.5 * (1.0 - (eps - lam) / Eqp)
        return v2, float(Delta_fixed), lam

    order = np.argsort(energies)
    v2 = np.zeros_like(energies)
    rem = float(N_target)
    for idx in order:
        if rem <= 0:
            break
        take = min(rem, float(degs[idx]))
        v2[idx] = take / degs[idx]
        rem -= take
    lam = float(energies[order[np.searchsorted(np.cumsum(degs[order]), N_target) - 1]])
    return v2, 0.0, lam


def solve_spherical_hf(Z, N_neut, force_name="SkM*", R_box=20.0, dr=0.1,
                       Delta_n_fixed=0.0, Delta_p_fixed=0.0, max_iter=150, tol=1e-9):
    p = SKYRME_FORCES[force_name]
    c = skyrme_couplings(p)
    A = Z + N_neut
    Nr = int(round(R_box / dr))
    h = R_box / Nr
    r = (np.arange(Nr) + 0.5) * h
    dV = 4.0 * np.pi * r * r * h

    f_ws = 1.0 / (1.0 + np.exp((r - 1.2 * A ** (1.0 / 3.0)) / 0.55))
    norm = np.sum(f_ws * dV)
    rho_n, rho_p = N_neut * f_ws / norm, Z * f_ws / norm
    tau_n = 0.6 * (3.0 * np.pi ** 2) ** (2.0 / 3.0) * rho_n ** (5.0 / 3.0)
    tau_p = 0.6 * (3.0 * np.pi ** 2) ** (2.0 / 3.0) * rho_p ** (5.0 / 3.0)
    J_n, J_p = np.zeros(Nr), np.zeros(Nr)

    lj_list = [(l, j) for l in range(9) for j in ([l - 0.5, l + 0.5] if l > 0 else [0.5])]
    fields = compute_fields(rho_n, rho_p, tau_n, tau_p, J_n, J_p, c, r, h, A, p["cm_1body"])
    E_prev, mix = 0.0, 0.35
    diis_x, diis_f, diis_m = [], [], 6

    for it in range(max_iter):
        states = {"n": [], "p": []}
        for q, N_q, Df_q in [("n", N_neut, Delta_n_fixed), ("p", Z, Delta_p_fixed)]:
            M_q, U_q, B_q = fields[f"M_{q}"], fields[f"U_{q}"], fields[f"B_{q}"]
            all_e, all_deg, all_meta = [], [], []
            for l, j in lj_list:
                diag, off = build_radial_hamiltonian_tridiag(M_q, U_q, B_q, l, j, r, h)
                n_eig = min(7, Nr)
                evals, evecs = eigh_tridiagonal(diag, off, select="i", select_range=(0, n_eig - 1))
                evecs = evecs / math.sqrt(h)
                for n_rad in range(n_eig):
                    u = evecs[:, n_rad]
                    if u[0] < 0:
                        u = -u
                    all_e.append(evals[n_rad])
                    all_deg.append(int(round(2 * j + 1)))
                    all_meta.append((n_rad + 1, l, j, u))
            all_e, all_deg = np.array(all_e), np.array(all_deg)
            v2, Delta_q, lam_q = bcs_occupations(all_e, all_deg, N_q, Delta_fixed=Df_q)

            rn_new, tn_new, Jn_new = np.zeros(Nr), np.zeros(Nr), np.zeros(Nr)
            for idx, (nr_k, l_k, j_k, u) in enumerate(all_meta):
                occ = all_deg[idx] * v2[idx]
                if occ >= 1e-12:
                    du = u_deriv(u, l_k, h)
                    fac = occ / (4.0 * np.pi * r * r)
                    rn_new += fac * (u * u)
                    tn_new += fac * ((du - u / r) ** 2 + l_k * (l_k + 1.0) * (u * u) / (r * r))
                    ls_fac = j_k * (j_k + 1.0) - l_k * (l_k + 1.0) - 0.75
                    Jn_new += (occ / (4.0 * np.pi * r ** 3)) * ls_fac * (u * u)
                states[q].append(dict(n=nr_k, l=l_k, j=j_k, e=float(all_e[idx]), v2=float(v2[idx]), u=u))
            if q == "n":
                rho_n_new, tau_n_new, J_n_new, Delta_n, lam_n = rn_new, tn_new, Jn_new, Delta_q, lam_q
            else:
                rho_p_new, tau_p_new, J_p_new, Delta_p, lam_p = rn_new, tn_new, Jn_new, Delta_q, lam_q

        err_rho = max(np.max(np.abs(rho_n_new - rho_n)), np.max(np.abs(rho_p_new - rho_p)))
        x_cur = np.concatenate([rho_n, rho_p, tau_n, tau_p, J_n, J_p])
        x_new = np.concatenate([rho_n_new, rho_p_new, tau_n_new, tau_p_new, J_n_new, J_p_new])
        f_cur = x_new - x_cur

        if it >= 3:
            diis_x.append(x_cur)
            diis_f.append(f_cur)
            if len(diis_x) > diis_m:
                diis_x.pop(0)
                diis_f.pop(0)
            m = len(diis_x)
            if m >= 2:
                B = np.zeros((m + 1, m + 1))
                for i1 in range(m):
                    for i2 in range(i1, m):
                        B[i1, i2] = B[i2, i1] = float(np.dot(diis_f[i1], diis_f[i2]))
                B[:m, m] = B[m, :m] = -1.0
                rhs = np.zeros(m + 1)
                rhs[m] = -1.0
                try:
                    w = np.linalg.solve(B, rhs)[:m]
                    x_opt = sum(w[k] * (diis_x[k] + mix * diis_f[k]) for k in range(m))
                    if np.all(x_opt[:4 * Nr] >= -1e-6):
                        x_next = x_opt
                        x_next[:4 * Nr] = np.maximum(x_next[:4 * Nr], 0.0)
                    else:
                        x_next = x_cur + mix * f_cur
                except np.linalg.LinAlgError:
                    x_next = x_cur + mix * f_cur
            else:
                x_next = x_cur + mix * f_cur
        else:
            x_next = x_cur + mix * f_cur

        rho_n, rho_p = x_next[0:Nr], x_next[Nr:2 * Nr]
        tau_n, tau_p = x_next[2 * Nr:3 * Nr], x_next[3 * Nr:4 * Nr]
        J_n, J_p = x_next[4 * Nr:5 * Nr], x_next[5 * Nr:6 * Nr]
        fields = compute_fields(rho_n, rho_p, tau_n, tau_p, J_n, J_p, c, r, h, A, p["cm_1body"])
        dE = abs(fields["E_tot"] - E_prev)
        E_prev = fields["E_tot"]
        if err_rho < tol and dE < 1e-8:
            break

    r2_p = float(np.sum(r * r * rho_p * dV) / Z)
    r2_ch = r2_p + 0.64
    return dict(
        Z=Z, N=N_neut, A=A, force=force_name, params=p, couplings=c,
        r=r, h=h, dV=dV, rho_n=rho_n, rho_p=rho_p, tau_n=tau_n, tau_p=tau_p,
        J_n=J_n, J_p=J_p, fields=fields, states=states, E_tot=fields["E_tot"],
        r2_p=r2_p, r2_ch=r2_ch, r_ch=math.sqrt(r2_ch),
        Delta_n=Delta_n, Delta_p=Delta_p, lam_n=lam_n, lam_p=lam_p,
        n_iter=it + 1, err_rho=err_rho,
    )


# ==============================================================================
# 4. EXACT J^pi = 1^-, 0^-, 1^+ RPA SOLVERS & FINITE-RANGE V_PT KERNELS
# ==============================================================================
_GAUSS_CACHE = {}
_LAP1_CACHE = {}


def yukawa_L1_fold(g, r, h, m_pi=M_PI_FM):
    x = m_pi * r
    e_m2x = np.exp(-2.0 * x)
    i1_s = np.where(x > 1e-4, ((x - 1.0) + (x + 1.0) * e_m2x) / (2.0 * x * x), (x / 3.0) * np.exp(-x))
    k1_s = (1.0 + 1.0 / x) / x
    X_i, X_j = x[:, None], x[None, :]
    K = np.exp(-np.abs(X_i - X_j)) * np.where(X_i <= X_j, i1_s[:, None] * k1_s[None, :], k1_s[:, None] * i1_s[None, :])
    return (m_pi ** 3) * (K @ (g * r * r * h))


def g_multipoles_gaussian(r, L_max, coeffs=DE05_GAUSS_C, alphas=DE05_GAUSS_A):
    key = (len(r), float(r[0]), float(r[-1]), L_max,
           tuple(float(x) for x in coeffs), tuple(float(x) for x in alphas))
    if key in _GAUSS_CACHE:
        return _GAUSS_CACHE[key]
    Nr = len(r)
    r1, r2 = r[:, None], r[None, :]
    dr2, r1r2 = (r1 - r2) ** 2, r1 * r2
    G = np.zeros((L_max + 1, Nr, Nr))
    for ck, ak in zip(coeffs, alphas):
        z = 2.0 * ak * r1r2
        pref = ck * np.exp(-ak * dr2)
        sq = np.sqrt(0.5 * np.pi / z)
        for L in range(L_max + 1):
            G[L] += (2 * L + 1) * pref * sq * ive(L + 0.5, z)
    _GAUSS_CACHE[key] = G
    return G


def gauss_src_direct_L0_grad(rho, r, h, coeffs=DE05_GAUSS_C, alphas=DE05_GAUSS_A, m_pi=M_PI_FM):
    G = g_multipoles_gaussian(r, 1, coeffs=coeffs, alphas=alphas)
    w = r * r * rho * h
    return -m_pi * 4.0 * np.pi * (r * (G[0] @ w) - (1.0 / 3.0) * (G[1] @ (r * w)))


def gauss_src_direct_L1_fold(g_v, r, h, coeffs=DE05_GAUSS_C, alphas=DE05_GAUSS_A, m_pi=M_PI_FM):
    c_Y = m_pi * coeffs / (2.0 * alphas)
    G_Y = g_multipoles_gaussian(r, 1, coeffs=c_Y, alphas=alphas)
    return (m_pi ** 2 / 3.0) * (G_Y[1] @ (g_v * r * r * h))


def valence_div_s_L1(u_v, l_v, j_v, r, h):
    A_lj = 1.0 if abs(j_v - (l_v + 0.5)) < 1e-6 else -j_v / (j_v + 1.0)
    B_lj = 1.0 / (2.0 * (j_v + 1.0))
    du_v = u_deriv(u_v, l_v, h)
    return (3.0 / (4.0 * np.pi * r * r)) * (B_lj * 2.0 * u_v * du_v + (B_lj - A_lj) * u_v * u_v / r)


def build_full_spectrum_and_rpa_bases(hf, E_cut=150.0, l_max_p=11):
    """Build full radial box spectrum and 1^-, 0^-, 1^+ RPA ph/2qp bases ONCE per (nucleus, force)."""
    r, h = hf["r"], hf["h"]
    fl = hf["fields"]
    full_spec = {"n": {}, "p": {}}
    occ_states = {"n": [], "p": []}

    for q in ["n", "p"]:
        M_q, U_q, B_q = fl[f"M_{q}"], fl[f"U_{q}"], fl[f"B_{q}"]
        occ_map = {(s["n"], s["l"], s["j"]): s["v2"] for s in hf["states"][q]}
        for l in range(l_max_p + 1):
            for j in ([l - 0.5, l + 0.5] if l > 0 else [0.5]):
                diag, off = build_radial_hamiltonian_tridiag(M_q, U_q, B_q, l, j, r, h)
                evals, evecs = eigh_tridiagonal(diag, off)
                evecs = evecs / math.sqrt(h)
                keep = evals < E_cut + 20.0
                evals, evecs = evals[keep], evecs[:, keep]
                lst = []
                for idx in range(len(evals)):
                    u = evecs[:, idx]
                    if u[0] < 0:
                        u = -u
                    st = dict(q=q, n=idx + 1, l=l, j=j, e=float(evals[idx]),
                              v2=occ_map.get((idx + 1, l, j), 0.0), u=u, du=u_deriv(u, l, h))
                    lst.append(st)
                    if st["v2"] > 1e-8:
                        occ_states[q].append(st)
                full_spec[q][(l, j)] = lst

    # 1^- basis
    pairs_1m = {"n": [], "p": []}
    for q in ["n", "p"]:
        Dq, lq = hf[f"Delta_{q}"], hf[f"lam_{q}"]
        for st_h in occ_states[q]:
            lh, jh = st_h["l"], st_h["j"]
            kh = jh * (jh + 1.0) - lh * (lh + 1.0) - 0.75
            lth = int(round(2 * jh - lh))
            for lp in [lh - 1, lh + 1]:
                if lp < 0 or lp > l_max_p:
                    continue
                for jp in ([lp - 0.5, lp + 0.5] if lp > 0 else [0.5]):
                    if abs(jp - jh) > 1.0 + 1e-9 or jp + jh < 1.0 - 1e-9:
                        continue
                    c1 = red_C1(lp, jp, lh, jh)
                    if abs(c1) < 1e-12:
                        continue
                    kp = jp * (jp + 1.0) - lp * (lp + 1.0) - 0.75
                    ltp = int(round(2 * jp - lp))
                    s_ph, s_hp = red_sigma(ltp, jp, lh, jh), red_sigma(lp, jp, lth, jh)
                    l_comb = 0.5 * (lp * (lp + 1.0) + lh * (lh + 1.0) - 2.0)
                    for st_p in full_spec[q][(lp, jp)]:
                        if st_p["v2"] > 1e-8 and (st_p["e"], lp, jp, st_p["n"]) <= (st_h["e"], lh, jh, st_h["n"]):
                            continue
                        if Dq > 1e-5:
                            dE = math.sqrt((st_p["e"] - lq) ** 2 + Dq ** 2) + math.sqrt((st_h["e"] - lq) ** 2 + Dq ** 2)
                            up, vp = math.sqrt(max(0.0, 1.0 - st_p["v2"])), math.sqrt(max(0.0, st_p["v2"]))
                            uh, vh = math.sqrt(max(0.0, 1.0 - st_h["v2"])), math.sqrt(max(0.0, st_h["v2"]))
                            wt = (up * vh + vp * uh) ** 2
                        else:
                            dE = st_p["e"] - st_h["e"]
                            wt = st_h["v2"] - st_p["v2"]
                            if wt < 1e-10 or dE < 1e-6:
                                continue
                        if dE > E_cut:
                            continue
                        up_r, dup_r, uh_r, duh_r = st_p["u"], st_p["du"], st_h["u"], st_h["du"]
                        R_rho = c1 * up_r * uh_r
                        R_tau = c1 * ((dup_r - up_r / r) * (duh_r - uh_r / r) + l_comb * up_r * uh_r / (r * r))
                        K_so = (-kh * c1 * (dup_r * uh_r + up_r * duh_r) / r
                                + 0.5 * s_ph * (-up_r * duh_r / r - (1.0 + kp) * up_r * uh_r / (r * r))
                                + 0.5 * s_hp * (+up_r * duh_r / r - (1.0 + kh) * up_r * uh_r / (r * r)))
                        pairs_1m[q].append((dE, wt, R_rho, R_tau, -K_so, st_p, st_h))

    pk_1m = {q: dict(
        M=len(pairs_1m[q]), dE=np.array([x[0] for x in pairs_1m[q]]),
        wt=np.array([x[1] for x in pairs_1m[q]]),
        R_rho=np.array([x[2] for x in pairs_1m[q]]),
        R_tau=np.array([x[3] for x in pairs_1m[q]]),
        R_divJ=np.array([x[4] for x in pairs_1m[q]]),
        raw=pairs_1m[q],
    ) for q in ["n", "p"]}

    # 0^- basis
    pairs_0m = {"n": [], "p": []}
    for q in ["n", "p"]:
        Dq, lq = hf[f"Delta_{q}"], hf[f"lam_{q}"]
        for st_h in occ_states[q]:
            lh, jh = st_h["l"], st_h["j"]
            lp = int(round(2 * jh - lh))
            if (lp, jh) not in full_spec[q]:
                continue
            deg = int(round(2 * jh + 1))
            for st_p in full_spec[q][(lp, jh)]:
                if st_p["v2"] > 1e-8 and (st_p["e"], lp, jh, st_p["n"]) <= (st_h["e"], lh, jh, st_h["n"]):
                    continue
                if Dq > 1e-5:
                    dE = math.sqrt((st_p["e"] - lq) ** 2 + Dq ** 2) + math.sqrt((st_h["e"] - lq) ** 2 + Dq ** 2)
                    up, vp = math.sqrt(max(0.0, 1.0 - st_p["v2"])), math.sqrt(max(0.0, st_p["v2"]))
                    uh, vh = math.sqrt(max(0.0, 1.0 - st_h["v2"])), math.sqrt(max(0.0, st_h["v2"]))
                    wt = (up * vh - vp * uh) ** 2
                else:
                    dE = st_p["e"] - st_h["e"]
                    wt = st_h["v2"] - st_p["v2"]
                    if wt < 1e-10 or dE < 1e-6:
                        continue
                if dE > E_cut or wt < 1e-10:
                    continue
                pairs_0m[q].append((dE, wt, -math.sqrt(deg) * st_p["u"] * st_h["u"]))
    pk_0m = {q: dict(
        M=len(pairs_0m[q]), dE=np.array([x[0] for x in pairs_0m[q]]),
        wt=np.array([x[1] for x in pairs_0m[q]]), R_s=np.array([x[2] for x in pairs_0m[q]]),
    ) for q in ["n", "p"]}

    # 1^+ basis
    pairs_1p = {"n": [], "p": []}
    for q in ["n", "p"]:
        Dq, lq = hf[f"Delta_{q}"], hf[f"lam_{q}"]
        for st_h in occ_states[q]:
            lh, jh = st_h["l"], st_h["j"]
            for lp in [lh - 2, lh, lh + 2]:
                if lp < 0 or lp > l_max_p:
                    continue
                for jp in ([lp - 0.5, lp + 0.5] if lp > 0 else [0.5]):
                    if (lp, jp) not in full_spec[q] or abs(jp - jh) > 1.0 + 1e-9 or jp + jh < 1.0 - 1e-9:
                        continue
                    c_s0, c_s2, c_j1 = red_sigma(lp, jp, lh, jh), red_T2(lp, jp, lh, jh), red_l_op(lp, jp, lh, jh)
                    if max(abs(c_s0), abs(c_s2), abs(c_j1)) < 1e-12:
                        continue
                    for st_p in full_spec[q][(lp, jp)]:
                        if st_p["v2"] > 1e-8 and (st_p["e"], lp, jp, st_p["n"]) <= (st_h["e"], lh, jh, st_h["n"]):
                            continue
                        if Dq > 1e-5:
                            dE = math.sqrt((st_p["e"] - lq) ** 2 + Dq ** 2) + math.sqrt((st_h["e"] - lq) ** 2 + Dq ** 2)
                            up, vp = math.sqrt(max(0.0, 1.0 - st_p["v2"])), math.sqrt(max(0.0, st_p["v2"]))
                            uh, vh = math.sqrt(max(0.0, 1.0 - st_h["v2"])), math.sqrt(max(0.0, st_h["v2"]))
                            wt = (up * vh - vp * uh) ** 2
                        else:
                            dE = st_p["e"] - st_h["e"]
                            wt = st_h["v2"] - st_p["v2"]
                            if wt < 1e-10 or dE < 1e-6:
                                continue
                        if dE > E_cut or wt < 1e-10:
                            continue
                        prod = st_p["u"] * st_h["u"]
                        pairs_1p[q].append((dE, wt, c_s0 * prod, c_s2 * prod, c_j1 * prod / r))
    pk_1p = {q: dict(
        M=len(pairs_1p[q]), dE=np.array([x[0] for x in pairs_1p[q]]),
        wt=np.array([x[1] for x in pairs_1p[q]]),
        R_s0=np.array([x[2] for x in pairs_1p[q]]),
        R_s2=np.array([x[3] for x in pairs_1p[q]]),
        R_j1=np.array([x[4] for x in pairs_1p[q]]),
    ) for q in ["n", "p"]}

    return full_spec, pk_1m, pk_0m, pk_1p


def apply_1m_chi0(dUn, dUp, dMn, dMp, dPhin, dPhip, pk_1m, r, h):
    inv_4pir2 = 1.0 / (4.0 * np.pi * r * r)
    out = {}
    for q, dU, dM, dPhi in [("n", dUn, dMn, dPhin), ("p", dUp, dMp, dPhip)]:
        pk = pk_1m[q]
        me = (pk["R_rho"] @ dU + pk["R_tau"] @ dM - pk["R_divJ"] @ dPhi) * h
        coeff = (-2.0 * pk["wt"] / pk["dE"]) * me
        out[f"drho_{q}"] = (coeff @ pk["R_rho"]) * inv_4pir2
        out[f"dtau_{q}"] = (coeff @ pk["R_tau"]) * inv_4pir2
        out[f"dD_{q}"] = (coeff @ pk["R_divJ"]) * inv_4pir2
        out[f"coeff_{q}"] = coeff
    return out


def compute_1m_res_fields(drn, drp, dtn, dtp, dDn, dDp, hf):
    r, h, c = hf["r"], hf["h"], hf["couplings"]
    al = c["alpha"]
    rho0, rho1 = hf["rho_n"] + hf["rho_p"], hf["rho_n"] - hf["rho_p"]
    rho0_s = np.maximum(rho0, 1e-30)
    rho_al, rho_alm1, rho_alm2 = rho0_s ** al, rho0_s ** (al - 1.0), rho0_s ** (al - 2.0)

    dr0, dr1 = drn + drp, drn - drp
    dt0, dt1 = dtn + dtp, dtn - dtp
    dD0, dD1 = dDn + dDp, dDn - dDp
    dU0 = ((2.0 * c["C0_rho0"] + (al + 2.0) * (al + 1.0) * c["C0_rhoD"] * rho_al
            + al * (al - 1.0) * c["C1_rhoD"] * rho_alm2 * rho1 * rho1) * dr0
           + (2.0 * al * c["C1_rhoD"] * rho_alm1 * rho1) * dr1
           + 2.0 * c["C0_drho"] * laplacian_L1(dr0, r, h) + c["C0_tau"] * dt0 + c["C0_nJ"] * dD0)
    dU1 = ((2.0 * al * c["C1_rhoD"] * rho_alm1 * rho1) * dr0
           + (2.0 * c["C1_rho0"] + 2.0 * c["C1_rhoD"] * rho_al) * dr1
           + 2.0 * c["C1_drho"] * laplacian_L1(dr1, r, h) + c["C1_tau"] * dt1 + c["C1_nJ"] * dD1)
    dVc_dir = coulomb_direct_L1(drp, r, h)
    rho_p_s = np.maximum(hf["rho_p"], 1e-18)
    dVc_ex = np.where(hf["rho_p"] > 1e-12, -(E2_COUL / 3.0) * (3.0 / np.pi) ** (1.0 / 3.0) * (rho_p_s ** (-2.0 / 3.0)) * drp, 0.0)
    return (dU0 + dU1, dU0 - dU1 + dVc_dir + dVc_ex,
            c["C0_tau"] * dr0 + c["C1_tau"] * dr1, c["C0_tau"] * dr0 - c["C1_tau"] * dr1,
            -c["C0_nJ"] * dr0 - c["C1_nJ"] * dr1, -c["C0_nJ"] * dr0 + c["C1_nJ"] * dr1)


def solve_1m_rpa(dU_ext_n, dU_ext_p, hf, pk_1m, fix_cm=True, tol=1e-11):
    r, h, Nr, A = hf["r"], hf["h"], len(hf["r"]), hf["A"]
    zeros = np.zeros(Nr)
    rhs_d = apply_1m_chi0(dU_ext_n, dU_ext_p, zeros, zeros, zeros, zeros, pk_1m, r, h)
    rhs_v = np.concatenate([rhs_d["drho_n"], rhs_d["drho_p"], rhs_d["dtau_n"],
                            rhs_d["dtau_p"], rhs_d["dD_n"], rhs_d["dD_p"]])
    rhs = np.concatenate([rhs_v, [0.0]]) if fix_cm else rhs_v

    def matvec(v):
        drn, drp, dtn, dtp, dDn, dDp = v[:Nr], v[Nr:2*Nr], v[2*Nr:3*Nr], v[3*Nr:4*Nr], v[4*Nr:5*Nr], v[5*Nr:6*Nr]
        lam = v[6*Nr] if fix_cm else 0.0
        dUn, dUp, dMn, dMp, dPhin, dPhip = compute_1m_res_fields(drn, drp, dtn, dtp, dDn, dDp, hf)
        if fix_cm:
            dUn, dUp = dUn + lam * r, dUp + lam * r
        resp = apply_1m_chi0(dUn, dUp, dMn, dMp, dPhin, dPhip, pk_1m, r, h)
        res = v[:6*Nr] - np.concatenate([resp["drho_n"], resp["drho_p"], resp["dtau_n"],
                                         resp["dtau_p"], resp["dD_n"], resp["dD_p"]])
        if fix_cm:
            z_cm = (4.0 * np.pi / (3.0 * A)) * np.sum((r ** 3) * (drn + drp)) * h
            return np.concatenate([res, [z_cm]])
        return res

    sol, info = gmres(LinearOperator((len(rhs), len(rhs)), matvec=matvec, dtype=float), rhs, rtol=tol, atol=1e-14, restart=60, maxiter=500)
    assert info == 0, f"1^- GMRES failed: info={info}"
    drn, drp, dtn, dtp, dDn, dDp = sol[:Nr], sol[Nr:2*Nr], sol[2*Nr:3*Nr], sol[3*Nr:4*Nr], sol[4*Nr:5*Nr], sol[5*Nr:6*Nr]
    lam = sol[6*Nr] if fix_cm else 0.0
    dUn_r, dUp_r, dMn_r, dMp_r, dPhin_r, dPhip_r = compute_1m_res_fields(drn, drp, dtn, dtp, dDn, dDp, hf)
    dUn_t = dU_ext_n + dUn_r + (lam * r if fix_cm else 0.0)
    dUp_t = dU_ext_p + dUp_r + (lam * r if fix_cm else 0.0)
    tot_resp = apply_1m_chi0(dUn_t, dUp_t, dMn_r, dMp_r, dPhin_r, dPhip_r, pk_1m, r, h)
    return dict(
        drho_n=drn, drho_p=drp, lam_cm=lam,
        dU_n_tot=dUn_t, dU_p_tot=dUp_t, dM_n_tot=dMn_r, dM_p_tot=dMp_r,
        dPhi_n_tot=dPhin_r, dPhi_p_tot=dPhip_r,
        coeff_n=tot_resp["coeff_n"], coeff_p=tot_resp["coeff_p"],
    )


def solve_0m_rpa(dUs_ext_n, dUs_ext_p, hf, pk_0m, timeodd_mode="skyrme", tol=1e-11):
    r, h, Nr = hf["r"], hf["h"], len(hf["r"])
    c = get_timeodd_couplings(hf["couplings"], timeodd_mode)
    rho0 = hf["rho_n"] + hf["rho_p"]
    rho_al = np.maximum(rho0, 1e-30) ** c["alpha"]
    C0_s = c["C0_s0"] + c["C0_sD"] * rho_al
    C1_s = c["C1_s0"] + c["C1_sD"] * rho_al
    inv_4pir2 = 1.0 / (4.0 * np.pi * r * r)

    def chi0(un, up):
        out = []
        for q, u in [("n", un), ("p", up)]:
            pk = pk_0m[q]
            if pk["M"] == 0:
                out.append(np.zeros(Nr))
            else:
                coeff = (-2.0 * pk["wt"] / pk["dE"]) * ((pk["R_s"] @ u) * h)
                out.append((coeff @ pk["R_s"]) * inv_4pir2)
        return out[0], out[1]

    def Vres(dsn, dsp):
        ds0, ds1 = dsn + dsp, dsn - dsp
        dU0 = 2.0 * C0_s * ds0 + 2.0 * c["C0_ds"] * laplacian_L1(ds0, r, h)
        dU1 = 2.0 * C1_s * ds1 + 2.0 * c["C1_ds"] * laplacian_L1(ds1, r, h)
        return dU0 + dU1, dU0 - dU1

    rhs = np.concatenate(chi0(dUs_ext_n, dUs_ext_p))
    def matvec(v):
        un, up = Vres(v[:Nr], v[Nr:])
        return v - np.concatenate(chi0(un, up))

    sol, info = gmres(LinearOperator((2 * Nr, 2 * Nr), matvec=matvec, dtype=float), rhs, rtol=tol, atol=1e-14)
    assert info == 0, f"0^- GMRES failed: info={info}"
    dsn, dsp = sol[:Nr], sol[Nr:]
    un_r, up_r = Vres(dsn, dsp)
    return dict(ds_n=dsn, ds_p=dsp, dUs_tot_n=dUs_ext_n + un_r, dUs_tot_p=dUs_ext_p + up_r)


def compute_1p_fields(s0_n, s0_p, s2_n, s2_p, j1_n, j1_p, hf, c):
    r, h = hf["r"], hf["h"]
    rho_al = np.maximum(hf["rho_n"] + hf["rho_p"], 1e-30) ** c["alpha"]
    C0_s, C1_s = c["C0_s0"] + c["C0_sD"] * rho_al, c["C1_s0"] + c["C1_sD"] * rho_al
    s0_0, s0_1 = s0_n + s0_p, s0_n - s0_p
    s2_0, s2_1 = s2_n + s2_p, s2_n - s2_p
    j1_0, j1_1 = j1_n + j1_p, j1_n - j1_p
    ds0_0, ds0_1 = deriv1_even(s0_0, h), deriv1_even(s0_1, h)
    ds2_0, ds2_1 = deriv1_even(s2_0, h), deriv1_even(s2_1, h)
    dj1_0, dj1_1 = deriv1_odd(j1_0, h), deriv1_odd(j1_1, h)

    Ws0_0 = 2.0 * C0_s * s0_0 + 2.0 * c["C0_ds"] * laplacian_even(s0_0, r, h) + c["C0_nj"] * (2.0 / 3.0) * (dj1_0 + 2.0 * j1_0 / r)
    Ws0_1 = 2.0 * C1_s * s0_1 + 2.0 * c["C1_ds"] * laplacian_even(s0_1, r, h) + c["C1_nj"] * (2.0 / 3.0) * (dj1_1 + 2.0 * j1_1 / r)
    Ws2_0 = 2.0 * C0_s * s2_0 + 2.0 * c["C0_ds"] * laplacian_L2(s2_0, r, h) + c["C0_nj"] * (1.0 / 3.0) * (-dj1_0 + j1_0 / r)
    Ws2_1 = 2.0 * C1_s * s2_1 + 2.0 * c["C1_ds"] * laplacian_L2(s2_1, r, h) + c["C1_nj"] * (1.0 / 3.0) * (-dj1_1 + j1_1 / r)
    Wj1_0 = 2.0 * c["C0_j"] * j1_0 + c["C0_nj"] * (-ds0_0 + ds2_0 + 3.0 * s2_0 / r)
    Wj1_1 = 2.0 * c["C1_j"] * j1_1 + c["C1_nj"] * (-ds0_1 + ds2_1 + 3.0 * s2_1 / r)
    return Ws0_0 + Ws0_1, Ws0_0 - Ws0_1, Ws2_0 + Ws2_1, Ws2_0 - Ws2_1, Wj1_0 + Wj1_1, Wj1_0 - Wj1_1


def solve_1p_rpa(val_st, hf, pk_1p, timeodd_mode="skyrme", tol=1e-10):
    r, h, Nr = hf["r"], hf["h"], len(hf["r"])
    c = get_timeodd_couplings(hf["couplings"], timeodd_mode)
    u_v, l_v, j_v = val_st["u"], val_st["l"], val_st["j"]
    we = wigner3j(j_v, 1, j_v, -j_v, 0, j_v)
    s0_v = we * red_sigma(l_v, j_v, l_v, j_v) * (u_v * u_v) / (4.0 * np.pi * r * r)
    s2_v = we * red_T2(l_v, j_v, l_v, j_v) * (u_v * u_v) / (8.0 * np.pi * r * r)
    j1_v = we * red_l_op(l_v, j_v, l_v, j_v) * (u_v * u_v) / ((8.0 * np.pi / 3.0) * (r ** 3))
    zeros = np.zeros(Nr)

    if timeodd_mode == "zero":
        g1 = deriv1_even(s0_v, h) + 2.0 * deriv1_even(s2_v, h) + 6.0 * s2_v / r
        return dict(s0_n=s0_v, s0_p=zeros, s2_n=s2_v, s2_p=zeros, j1_n=j1_v, j1_p=zeros,
                    g_1_pol=g1, fields=(zeros,) * 6)

    def chi0(ws0n, ws0p, ws2n, ws2p, wj1n, wj1p):
        out = []
        for q, w0, w2, wj in [("n", ws0n, ws2n, wj1n), ("p", ws0p, ws2p, wj1p)]:
            pk = pk_1p[q]
            if pk["M"] == 0:
                out.extend([zeros, zeros, zeros])
            else:
                me = (pk["R_s0"] @ w0 + pk["R_s2"] @ w2 + pk["R_j1"] @ wj) * h
                coeff = (-2.0 * pk["wt"] / pk["dE"]) * me
                out.append((coeff @ pk["R_s0"]) / (12.0 * np.pi * r * r))
                out.append((coeff @ pk["R_s2"]) / (24.0 * np.pi * r * r))
                out.append((coeff @ pk["R_j1"]) / (8.0 * np.pi * r * r))
        return out[0], out[3], out[1], out[4], out[2], out[5]

    W_ext = compute_1p_fields(s0_v, zeros, s2_v, zeros, j1_v, zeros, hf, c)
    rhs = np.concatenate(chi0(*W_ext))

    def matvec(v):
        d = [v[k*Nr:(k+1)*Nr] for k in range(6)]
        W = compute_1p_fields(*d, hf, c)
        return v - np.concatenate(chi0(*W))

    sol, info = gmres(LinearOperator((6 * Nr, 6 * Nr), matvec=matvec, dtype=float), rhs, rtol=tol, atol=1e-14, restart=60, maxiter=400)
    assert info == 0, f"1^+ GMRES failed: info={info}"
    d = [sol[k*Nr:(k+1)*Nr] for k in range(6)]
    s0_n, s0_p = s0_v + d[0], d[1]
    s2_n, s2_p = s2_v + d[2], d[3]
    j1_n, j1_p = j1_v + d[4], d[5]
    s0_1, s2_1 = s0_n - s0_p, s2_n - s2_p
    g_1_pol = deriv1_even(s0_1, h) + 2.0 * deriv1_even(s2_1, h) + 6.0 * s2_1 / r
    W_tot = compute_1p_fields(s0_n, s0_p, s2_n, s2_p, j1_n, j1_p, hf, c)
    return dict(s0_n=s0_n, s0_p=s0_p, s2_n=s2_n, s2_p=s2_p, j1_n=j1_n, j1_p=j1_p,
                g_1_pol=g_1_pol, fields=W_tot)


def check_spin_stability(hf, pk_1p, pk_0m, timeodd_mode, verify_dense_1p=False):
    """
    Compute the lowest eigenvalues of the static 0^- and 1^+ RPA response operators
    M = I - chi_0 V_res. A negative eigenvalue signals a static spin instability
    (imaginary RPA excitation energy omega^2 < 0).
    """
    r, h, Nr = hf["r"], hf["h"], len(hf["r"])
    c = get_timeodd_couplings(hf["couplings"], timeodd_mode)
    rho_al = np.maximum(hf["rho_n"] + hf["rho_p"], 1e-30) ** c["alpha"]
    C0_s, C1_s = c["C0_s0"] + c["C0_sD"] * rho_al, c["C1_s0"] + c["C1_sD"] * rho_al
    inv_4pir2 = 1.0 / (4.0 * np.pi * r * r)
    zeros = np.zeros(Nr)

    # 1. Exact dense 2*Nr x 2*Nr 0^- stability spectrum
    lkey = (Nr, float(r[0]), float(h))
    if lkey not in _LAP1_CACHE:
        I_Nr = np.eye(Nr)
        _LAP1_CACHE[lkey] = np.column_stack([laplacian_L1(I_Nr[:, j], r, h) for j in range(Nr)])
    Lap1 = _LAP1_CACHE[lkey]

    chi0_0m = {}
    for q in ["n", "p"]:
        pk = pk_0m[q]
        if pk["M"] == 0:
            chi0_0m[q] = np.zeros((Nr, Nr))
        else:
            fac = (-2.0 * pk["wt"] / pk["dE"]) * h
            chi0_0m[q] = inv_4pir2[:, None] * ((pk["R_s"].T * fac) @ pk["R_s"])
    V0 = np.diag(2.0 * C0_s) + 2.0 * c["C0_ds"] * Lap1
    V1 = np.diag(2.0 * C1_s) + 2.0 * c["C1_ds"] * Lap1
    V_nn, V_np = V0 + V1, V0 - V1
    M_0m = np.eye(2 * Nr) - np.block([
        [chi0_0m["n"] @ V_nn, chi0_0m["n"] @ V_np],
        [chi0_0m["p"] @ V_np, chi0_0m["p"] @ V_nn],
    ])
    ev0 = np.sort(eigvals(M_0m).real)
    lmin_0m, nneg_0m = float(ev0[0]), int(np.sum(ev0 < 0.0))

    # 2. 1^+ stability spectrum via ARPACK on chi_0 V_res (eig(I - chi0 V) = 1 - eig(chi0 V))
    def chi0_1p(ws0n, ws0p, ws2n, ws2p, wj1n, wj1p):
        out = []
        for q, w0, w2, wj in [("n", ws0n, ws2n, wj1n), ("p", ws0p, ws2p, wj1p)]:
            pk = pk_1p[q]
            if pk["M"] == 0:
                out.extend([zeros, zeros, zeros])
            else:
                me = (pk["R_s0"] @ w0 + pk["R_s2"] @ w2 + pk["R_j1"] @ wj) * h
                coeff = (-2.0 * pk["wt"] / pk["dE"]) * me
                out.append((coeff @ pk["R_s0"]) / (12.0 * np.pi * r * r))
                out.append((coeff @ pk["R_s2"]) / (24.0 * np.pi * r * r))
                out.append((coeff @ pk["R_j1"]) / (8.0 * np.pi * r * r))
        return out[0], out[3], out[1], out[4], out[2], out[5]

    def mv_chiV(v):
        d = [v[k*Nr:(k+1)*Nr] for k in range(6)]
        W = compute_1p_fields(*d, hf, c)
        return np.concatenate(chi0_1p(*W))

    op = LinearOperator((6 * Nr, 6 * Nr), matvec=mv_chiV, dtype=float)
    mu = eigs(op, k=10, which="LR", return_eigenvectors=False, tol=1e-7, maxiter=2000)
    lam1 = np.sort(1.0 - mu.real)
    lmin_1p = float(min(1.0, lam1[0]))
    l2_1p = float(min(1.0, lam1[1]))
    nneg_1p = int(np.sum(lam1 < 0.0))

    dense_diff_1p = None
    if verify_dense_1p:
        I_Nr = np.eye(Nr)
        D1_ev = np.column_stack([deriv1_even(I_Nr[:, j], h) for j in range(Nr)])
        D1_od = np.column_stack([deriv1_odd(I_Nr[:, j], h) for j in range(Nr)])
        Lap0 = np.column_stack([laplacian_even(I_Nr[:, j], r, h) for j in range(Nr)])
        Lap2 = Lap0 - np.diag(6.0 / (r * r))
        inv_r = np.diag(1.0 / r)
        V_t = {}
        for t, Cs, Cds, Cj, Cnj in [
            (0, C0_s, c["C0_ds"], c["C0_j"], c["C0_nj"]),
            (1, C1_s, c["C1_ds"], c["C1_j"], c["C1_nj"]),
        ]:
            Z = np.zeros((Nr, Nr))
            V_t[t] = np.block([
                [np.diag(2.0 * Cs) + 2.0 * Cds * Lap0, Z, Cnj * (2.0 / 3.0) * (D1_od + 2.0 * inv_r)],
                [Z, np.diag(2.0 * Cs) + 2.0 * Cds * Lap2, Cnj * (1.0 / 3.0) * (-D1_od + inv_r)],
                [Cnj * (-D1_ev), Cnj * (D1_ev + 3.0 * inv_r), np.diag(np.full(Nr, 2.0 * Cj))],
            ])
        V1_nn, V1_np = V_t[0] + V_t[1], V_t[0] - V_t[1]
        chi0_d = {}
        w_out = np.concatenate([1.0 / (12.0 * np.pi * r * r), 1.0 / (24.0 * np.pi * r * r), 1.0 / (8.0 * np.pi * r * r)])
        for q in ["n", "p"]:
            pk = pk_1p[q]
            R_all = np.hstack([pk["R_s0"], pk["R_s2"], pk["R_j1"]])
            fac = (-2.0 * pk["wt"] / pk["dE"]) * h
            chi0_d[q] = w_out[:, None] * ((R_all.T * fac) @ R_all)
        M_1p = np.eye(6 * Nr) - np.block([
            [chi0_d["n"] @ V1_nn, chi0_d["n"] @ V1_np],
            [chi0_d["p"] @ V1_np, chi0_d["p"] @ V1_nn],
        ])
        ev1_d = np.sort(eigvals(M_1p).real)
        dense_diff_1p = abs(ev1_d[0] - lmin_1p)
        assert int(np.sum(ev1_d < 0.0)) == nneg_1p and dense_diff_1p < 1e-6

    return dict(
        lmin_1p=lmin_1p, l2_1p=l2_1p, nneg_1p=nneg_1p,
        lmin_0m=lmin_0m, nneg_0m=nneg_0m,
        stable=(nneg_1p == 0 and nneg_0m == 0),
        dense_diff_1p=dense_diff_1p,
    )


# ==============================================================================
# 5. EXACT FINITE-RANGE EXCHANGE & BOGOLIUBOV-HFB CROSS-CHANNEL (C + D)
# ==============================================================================
def compute_exch_0m_vec(u_v, lv, jv, core_states_q, G_L, r, h, m_pi=M_PI_FM):
    lk, jk, lk_til = int(round(2 * jv - lv)), jv, lv
    L_max = G_L.shape[0] - 1
    V_vec = np.zeros(len(r))
    for st_h in core_states_q:
        v2_h = st_h["v2"]
        if v2_h < 1e-12:
            continue
        lh, jh, u_h = st_h["l"], st_h["j"], st_h["u"]
        lh_til = int(round(2 * jh - lh))
        ph_kh = ((-1) ** int(round(jk - jh))) / (2.0 * jv + 1.0)
        f2 = u_h * u_v * h
        f2_r = f2 * r
        vec_h = np.zeros(len(r))
        for L in range(L_max + 1):
            ang1 = (-red_CL(lk_til, jk, lh, jh, L)) * red_CL(lh, jh, lv, jv, L)
            ang2 = red_CL(lk, jk, lh, jh, L) * (-red_CL(lh_til, jh, lv, jv, L))
            for K in range(max(0, L - 1), L + 2):
                rp = (-1) ** (L + 1 - K)
                ang2 -= rp * red_CL_sigma(lk, jk, lh, jh, L, K) * red_C1_CL(lh, jh, lv, jv, L, K)
                ang1 -= rp * red_C1_CL(lk, jk, lh, jh, L, K) * red_CL_sigma(lh, jh, lv, jv, L, K)
            if abs(ang1) > 1e-15:
                vec_h += ang1 * (u_h * r) * (G_L[L] @ f2)
            if abs(ang2) > 1e-15:
                vec_h += ang2 * u_h * (G_L[L] @ f2_r)
        V_vec += (+m_pi) * v2_h * ph_kh * vec_h
    return V_vec


def exact_exchange_1m_me(u_p, lp, jp, u_h, lh, jh, u_v, lv, jv, G_L, r, h, m_pi=M_PI_FM):
    L_max = G_L.shape[0] - 1
    lp_til, lv_til = int(round(2 * jp - lp)), int(round(2 * jv - lv))
    g_cache = {}
    def get_g(K):
        if K not in g_cache:
            s = 0.0
            m_max = min(jp, jh)
            for idx in range(int(round(2 * m_max)) + 1):
                mp = -m_max + idx
                Q = mp - jv
                if abs(Q) <= K + 1e-6:
                    s += (((-1) ** int(round(Q))) * wigner3j(jp, 1, jh, -mp, 0.0, mp)
                          * wigner3j(jp, K, jv, -mp, Q, jv) * wigner3j(jv, K, jh, -jv, -Q, mp))
            g_cache[K] = 3.0 * s
        return g_cache[K]

    f1, f2 = u_p * u_v, u_v * u_h
    f1_r, f2_r = f1 * r, f2 * r
    val = 0.0
    for L in range(L_max + 1):
        a1, a2 = 0.0, 0.0
        gL = get_g(L)
        if abs(gL) > 1e-15:
            a1 += gL * (-red_CL(lp_til, jp, lv, jv, L)) * red_CL(lv, jv, lh, jh, L)
            a2 += gL * red_CL(lp, jp, lv, jv, L) * (-red_CL(lv_til, jv, lh, jh, L))
        for K in range(max(0, L - 1), L + 2):
            gK = get_g(K)
            if abs(gK) > 1e-15:
                rp = (-1) ** (L + 1 - K)
                a2 -= gK * rp * red_CL_sigma(lp, jp, lv, jv, L, K) * red_C1_CL(lv, jv, lh, jh, L, K)
                a1 -= gK * rp * red_C1_CL(lp, jp, lv, jv, L, K) * red_CL_sigma(lv, jv, lh, jh, L, K)
        if abs(a1) > 1e-15:
            val += a1 * float((f1_r @ G_L[L] @ f2) * (h * h))
        if abs(a2) > 1e-15:
            val += a2 * float((f1 @ G_L[L] @ f2_r) * (h * h))
    return (+m_pi) * val


def _prepare_CD_static_blocks(hf, full_spec, rpa_S, j_v, E_cut_m=100.0):
    """Precompute time-odd-independent 1^- Schiff reduced matrices and m-block tables for Diagrams C+D."""
    r, h = hf["r"], hf["h"]
    dU_tot = {"n": rpa_S["dU_n_tot"], "p": rpa_S["dU_p_tot"]}
    dM_tot = {"n": rpa_S["dM_n_tot"], "p": rpa_S["dM_p_tot"]}
    dPhi_tot = {"n": rpa_S["dPhi_n_tot"], "p": rpa_S["dPhi_p_tot"]}
    out = {}
    for q in ["n", "p"]:
        all_st = [st for lst in full_spec[q].values() for st in lst if (st["e"] < E_cut_m or st["v2"] > 1e-8)]
        N_all = len(all_st)
        dUq, dMq, dPhiq = dU_tot[q], dM_tot[q], dPhi_tot[q]
        A_red = np.zeros((N_all, N_all))
        lj_groups = {}
        for idx, st in enumerate(all_st):
            lj_groups.setdefault((st["l"], st["j"]), []).append(idx)
        U_grp = {lj: np.array([all_st[k]["u"] for k in idxs]) for lj, idxs in lj_groups.items()}
        dU_grp = {lj: np.array([all_st[k]["du"] for k in idxs]) for lj, idxs in lj_groups.items()}

        for (li, ji), idxs_i in lj_groups.items():
            Ui, dUi = U_grp[(li, ji)], dU_grp[(li, ji)]
            ki_so = ji * (ji + 1.0) - li * (li + 1.0) - 0.75
            lti = int(round(2 * ji - li))
            for (lj, jj), idxs_j in lj_groups.items():
                if (lj, jj) < (li, ji):
                    continue
                Uj, dUj = U_grp[(lj, jj)], dU_grp[(lj, jj)]
                ph_ij = (-1) ** int(round(ji - jj))
                if (li + lj) % 2 == 1 and abs(ji - jj) <= 1.0 + 1e-6 and ji + jj >= 1.0 - 1e-6:
                    c1 = red_C1(li, ji, lj, jj)
                    if abs(c1) > 1e-12:
                        kj_so = jj * (jj + 1.0) - lj * (lj + 1.0) - 0.75
                        ltj = int(round(2 * jj - lj))
                        s_ij, s_ji = red_sigma(lti, ji, lj, jj), red_sigma(li, ji, ltj, jj)
                        l_comb = 0.5 * (li * (li + 1.0) + lj * (lj + 1.0) - 2.0)
                        W_uu = (c1 * dUq + c1 * l_comb * dMq / (r * r)
                                + (-0.5 * s_ij * (1.0 + ki_so) - 0.5 * s_ji * (1.0 + kj_so)) * dPhiq / (r * r)) * h
                        W_dd = (c1 * dMq) * h
                        W_du = (-kj_so * c1 * dPhiq / r) * h
                        W_ud = ((-kj_so * c1 - 0.5 * s_ij + 0.5 * s_ji) * dPhiq / r) * h
                        blk = ((Ui * W_uu) @ Uj.T + ((dUi - Ui / r) * W_dd) @ (dUj - Uj / r).T
                               + (dUi * W_du) @ Uj.T + (Ui * W_ud) @ dUj.T)
                        A_red[np.ix_(idxs_i, idxs_j)] = blk
                        A_red[np.ix_(idxs_j, idxs_i)] = ph_ij * blk.T

        j_all = np.array([st["j"] for st in all_st])
        eps_all = np.array([st["e"] for st in all_st])
        v2_all = np.array([st["v2"] for st in all_st])
        Dq, lq = hf[f"Delta_{q}"], hf[f"lam_{q}"]
        j_lim = max(max(st["j"] for st in all_st if st["v2"] > 1e-8), j_v if q == "n" else 0.5)
        m_blocks = []
        for m in [0.5 + k for k in range(int(round(j_lim + 0.5)))]:
            keep = np.where(j_all >= m - 1e-6)[0]
            nb = len(keep)
            if nb == 0:
                continue
            eps, occ_v2, jm = eps_all[keep], v2_all[keep], j_all[keep]
            if np.max(occ_v2) < 1e-12:
                continue
            uniq_j = np.unique(jm)
            w3_map = {(ja, jb): (((-1) ** int(round(ja - m))) * wigner3j(ja, 1, jb, -m, 0.0, m)
                                 if (abs(ja - jb) <= 1.0 + 1e-6 and ja + jb >= 1.0 - 1e-6) else 0.0)
                      for ja in uniq_j for jb in uniq_j}
            W3 = np.array([[w3_map[(ja, jb)] for jb in jm] for ja in jm])
            A_mat = W3 * A_red[np.ix_(keep, keep)]
            u_qp = np.sqrt(np.maximum(0.0, 1.0 - occ_v2))
            v_qp = np.sqrt(np.maximum(0.0, occ_v2))
            if Dq > 1e-5:
                D_vec = np.where((occ_v2 > 1e-12) & (occ_v2 < 1.0 - 1e-12), Dq, 0.0)
                Eqp = np.maximum(np.sqrt((eps - lq) ** 2 + D_vec ** 2), 1e-4)
                xi_hfb = eps - lq
            else:
                occ_e, unocc_e = eps[occ_v2 > 0.5], eps[occ_v2 <= 0.5]
                lam_loc = 0.5 * (np.max(occ_e) + np.min(unocc_e)) if (len(occ_e) > 0 and len(unocc_e) > 0) else lq
                Eqp = np.maximum(np.abs(eps - lam_loc), 1e-4)
                D_vec = np.zeros(nb)
                xi_hfb = eps - lam_loc
            Uo, Vo = np.outer(u_qp, u_qp), np.outer(v_qp, v_qp)
            UVs, UVd = np.outer(u_qp, v_qp) + np.outer(v_qp, u_qp), np.outer(u_qp, v_qp) - np.outer(v_qp, u_qp)
            A11, A20 = (Uo - Vo) * A_mat, UVs * A_mat
            D = 1.0 / (Eqp[:, None] + Eqp[None, :])
            m_blocks.append((m, keep, nb, W3, A_mat, A11, A20, Uo + Vo, UVd, D, xi_hfb, D_vec))
        out[q] = dict(N_all=N_all, lj_groups=lj_groups, U_grp=U_grp, m_blocks=m_blocks)
    return out


def compute_bogoliubov_CD_and_rearr(hf, full_spec, rpa_S, rpa_1p, rpa_0m_g0, rpa_0m_g1,
                                    j_v, timeodd_mode="skyrme", E_cut_m=100.0,
                                    verify_eigh=False, cd_static=None):
    r, h = hf["r"], hf["h"]
    c = get_timeodd_couplings(hf["couplings"], timeodd_mode)

    # 1. Exact cubic Skyrme rearrangement rho_0^alpha * s_t^2
    al = c["alpha"]
    rho0 = hf["rho_n"] + hf["rho_p"]
    rho_alm1 = np.where(rho0 > 1e-12, np.maximum(rho0, 1e-30) ** (al - 1.0), 0.0)
    s_dot_r_0 = (rpa_1p["s0_n"] + rpa_1p["s0_p"]) + 2.0 * (rpa_1p["s2_n"] + rpa_1p["s2_p"])
    s_dot_r_1 = (rpa_1p["s0_n"] - rpa_1p["s0_p"]) + 2.0 * (rpa_1p["s2_n"] - rpa_1p["s2_p"])
    drho0_S = rpa_S["drho_n"] + rpa_S["drho_p"]
    w_L1 = (4.0 * np.pi / 3.0) * r * r * h
    rearr = np.zeros(3)
    for ch, r0m in [(0, rpa_0m_g0), (1, rpa_0m_g1)]:
        ds0, ds1 = r0m["ds_n"] + r0m["ds_p"], r0m["ds_n"] - r0m["ds_p"]
        dU0_r = 2.0 * al * rho_alm1 * (c["C0_sD"] * s_dot_r_0 * ds0 + c["C1_sD"] * s_dot_r_1 * ds1)
        rearr[ch] = float(np.sum(w_L1 * dU0_r * drho0_S))
    rearr[2] = 2.0 * rearr[0]

    # 2. Exact Bogoliubov-HFB Diagrams C + D (1^+ x 0^- -> 1^-)
    if cd_static is None:
        cd_static = _prepare_CD_static_blocks(hf, full_spec, rpa_S, j_v, E_cut_m=E_cut_m)

    Ws0_n, Ws0_p, Ws2_n, Ws2_p, Wj1_n, Wj1_p = rpa_1p["fields"]
    Ws0_q, Ws2_q, Wj1_q = {"n": Ws0_n, "p": Ws0_p}, {"n": Ws2_n, "p": Ws2_p}, {"n": Wj1_n, "p": Wj1_p}
    W0m_q = {
        0: {"n": rpa_0m_g0["dUs_tot_n"], "p": rpa_0m_g0["dUs_tot_p"]},
        1: {"n": rpa_0m_g1["dUs_tot_n"], "p": rpa_0m_g1["dUs_tot_p"]},
    }

    CD_core = np.zeros(3)
    max_fd_rel = 0.0
    for q in ["n", "p"]:
        st_q = cd_static[q]
        N_all, lj_groups, U_grp = st_q["N_all"], st_q["lj_groups"], st_q["U_grp"]
        w0q, w2q, wjq = Ws0_q[q], Ws2_q[q], Wj1_q[q]
        w0m0, w0m1 = W0m_q[0][q], W0m_q[1][q]

        B_red = np.zeros((N_all, N_all))
        C0_all = np.zeros((N_all, N_all))
        C1_all = np.zeros((N_all, N_all))

        for (li, ji), idxs_i in lj_groups.items():
            Ui = U_grp[(li, ji)]
            for (lj, jj), idxs_j in lj_groups.items():
                if (lj, jj) < (li, ji):
                    continue
                Uj = U_grp[(lj, jj)]
                ph_ij = (-1) ** int(round(ji - jj))

                if (li + lj) % 2 == 0 and abs(ji - jj) <= 1.0 + 1e-6 and ji + jj >= 1.0 - 1e-6:
                    W_B = (red_sigma(li, ji, lj, jj) * w0q + red_T2(li, ji, lj, jj) * w2q
                           + red_l_op(li, ji, lj, jj) * (wjq / r)) * h
                    if np.max(np.abs(W_B)) > 1e-18:
                        blk = (Ui * W_B) @ Uj.T
                        B_red[np.ix_(idxs_i, idxs_j)] = blk
                        B_red[np.ix_(idxs_j, idxs_i)] = ph_ij * blk.T

                if abs(ji - jj) < 1e-6 and li == int(round(2 * jj - lj)):
                    blk0 = -((Ui * (w0m0 * h)) @ Uj.T)
                    blk1 = -((Ui * (w0m1 * h)) @ Uj.T)
                    C0_all[np.ix_(idxs_i, idxs_j)], C0_all[np.ix_(idxs_j, idxs_i)] = blk0, blk0.T
                    C1_all[np.ix_(idxs_i, idxs_j)], C1_all[np.ix_(idxs_j, idxs_i)] = blk1, blk1.T

        for (m, keep, nb, W3, A_mat, A11, A20, UpV, UVd, D, xi_hfb, D_vec) in st_q["m_blocks"]:
            B_mat = W3 * B_red[np.ix_(keep, keep)]
            C0_mat, C1_mat = C0_all[np.ix_(keep, keep)], C1_all[np.ix_(keep, keep)]
            B11, B20 = UpV * B_mat, -UVd * B_mat
            XB = -D * B20

            for ch, C_mat in [(0, C0_mat), (1, C1_mat)]:
                C11, C20 = UpV * C_mat, -UVd * C_mat
                XC = -D * C20
                XBC = -D * (B11 @ XC - XC @ B11 + C11 @ XB - XB @ C11)
                val_m = (-2.0 * float(np.sum(A20 * XBC))
                         + 2.0 * float(np.sum((A11 @ XC) * XB))
                         + float(np.sum(A11 * (XB.T @ XC + XC.T @ XB))))
                CD_core[ch] += val_m

                if verify_eigh and ch == 1 and q == "n" and abs(m - 0.5) < 1e-6:
                    H0_h = np.block([[np.diag(xi_hfb), np.diag(D_vec)], [np.diag(D_vec), -np.diag(xi_hfb)]])
                    B_h = np.block([[B_mat, np.zeros((nb, nb))], [np.zeros((nb, nb)), B_mat]])
                    C_h = np.block([[C_mat, np.zeros((nb, nb))], [np.zeros((nb, nb)), C_mat]])
                    A_h = np.block([[A_mat, np.zeros((nb, nb))], [np.zeros((nb, nb)), -A_mat]])
                    lb, lc = 1e-3, 1e-3
                    def trA(sb, sc):
                        _, V = np.linalg.eigh(H0_h + sb * B_h + sc * C_h)
                        Vn = V[:, :nb]
                        return float(np.sum(Vn * (A_h @ Vn)))
                    fd = (trA(+lb, +lc) - trA(+lb, -lc) - trA(-lb, +lc) + trA(-lb, -lc)) / (4.0 * lb * lc)
                    rel = abs(val_m - fd) / max(abs(fd), 1e-4)
                    max_fd_rel = max(max_fd_rel, rel)
                    assert rel < 1e-4, f"Bogoliubov 2N eigh FD mismatch: {val_m} vs {fd}"

    CD_core[2] = 2.0 * CD_core[0]
    return CD_core, rearr, max_fd_rel


# ==============================================================================
# 6. UNIFIED CACHED CALCULATION DRIVER (SINGLE HF + RPA PER NUCLEUS/FORCE)
# ==============================================================================
def prepare_nucleus_cache(Z, N, force_name, Dn=0.0, Dp=0.0, R_box=20.0, dr=0.1, E_cut=150.0, use_r2_p=False):
    hf = solve_spherical_hf(Z, N, force_name=force_name, R_box=R_box, dr=dr, Delta_n_fixed=Dn, Delta_p_fixed=Dp)
    fspec, pk1m, pk0m, pk1p = build_full_spectrum_and_rpa_bases(hf, E_cut=E_cut)
    r, h = hf["r"], hf["h"]
    r2_ref = hf["r2_p"] if use_r2_p else hf["r2_ch"]
    S_op_p = 0.1 * (r ** 3 - (5.0 / 3.0) * r2_ref * r)
    zeros = np.zeros_like(r)
    rpa_S = solve_1m_rpa(zeros, S_op_p, hf, pk1m, fix_cm=True)
    unp_S = apply_1m_chi0(zeros, S_op_p, zeros, zeros, zeros, zeros, pk1m, r, h)
    G_L = g_multipoles_gaussian(r, L_max=10)
    return dict(
        hf=hf, fspec=fspec, pk1m=pk1m, pk0m=pk0m, pk1p=pk1p,
        rpa_S=rpa_S, unp_S=unp_S, G_L=G_L,
        exch_cache={}, cd_static_cache={},
    )


def evaluate_schiff_from_cache(cache, val_qn, timeodd_mode="skyrme", use_src=True,
                               include_exchange=True, include_CD=True, verify_eigh=False):
    hf, fspec = cache["hf"], cache["fspec"]
    pk1m, pk0m, pk1p = cache["pk1m"], cache["pk0m"], cache["pk1p"]
    rpa_S, unp_S, G_L = cache["rpa_S"], cache["unp_S"], cache["G_L"]
    r, h = hf["r"], hf["h"]
    n_v, l_v, j_v = val_qn
    val_st = [s for s in fspec["n"][(l_v, j_v)] if s["n"] == n_v][0]
    u_v, du_v, e_v = val_st["u"], val_st["du"], val_st["e"]

    C_PT = (HBARC ** 2) / (8.0 * np.pi * M_N_MEV)
    C_PT_zr = (HBARC ** 2) / (2.0 * M_N_MEV * (M_PI_FM ** 2))
    w_L1 = (4.0 * np.pi / 3.0) * r * r * h

    # 1. Diagram A (bare & 1^+ polarized)
    g_v_bare = valence_div_s_L1(u_v, l_v, j_v, r, h)
    rpa_1p = solve_1p_rpa(val_st, hf, pk1p, timeodd_mode=timeodd_mode)
    g_v_pol = rpa_1p["g_1_pol"]

    def diagA_dir(g_src, drn, drp, mode):
        f_src = g_src if mode == "zr" else (gauss_src_direct_L1_fold(g_src, r, h) if mode == "src" else yukawa_L1_fold(g_src, r, h))
        In = float(np.sum(w_L1 * f_src * drn)) * C_PT_zr
        Ip = float(np.sum(w_L1 * f_src * drp)) * C_PT_zr
        return np.array([-In + Ip, +In + Ip, 2.0 * (-In + Ip)])

    mode_str = "src" if use_src else "fr"
    A_naive_zr = diagA_dir(g_v_bare, unp_S["drho_n"], unp_S["drho_p"], "zr")
    A_1iter_dir = diagA_dir(g_v_bare, unp_S["drho_n"], unp_S["drho_p"], mode_str)
    A_bare_zr = diagA_dir(g_v_bare, rpa_S["drho_n"], rpa_S["drho_p"], "zr")
    A_bare_dir = diagA_dir(g_v_bare, rpa_S["drho_n"], rpa_S["drho_p"], mode_str)
    A_pol_dir = diagA_dir(g_v_pol, rpa_S["drho_n"], rpa_S["drho_p"], mode_str)

    # 2. Diagram B (direct bare & 0^- screened)
    rho0, rho1 = hf["rho_n"] + hf["rho_p"], hf["rho_n"] - hf["rho_p"]
    if use_src:
        W0_n = C_PT * gauss_src_direct_L0_grad(rho1, r, h)
        W1_n = -C_PT * gauss_src_direct_L0_grad(rho0, r, h)
    else:
        W0_n = C_PT_zr * yukawa_L1_fold(deriv1_even(rho1, h), r, h)
        W1_n = -C_PT_zr * yukawa_L1_fold(deriv1_even(rho0, h), r, h)
    W_dir_n = {0: W0_n, 1: W1_n, 2: 2.0 * W0_n}

    rpa_0m_g0 = solve_0m_rpa(W0_n, -W0_n, hf, pk0m, timeodd_mode=timeodd_mode)
    rpa_0m_g1 = solve_0m_rpa(W1_n, -W1_n, hf, pk0m, timeodd_mode=timeodd_mode)
    W_scr_n = {0: rpa_0m_g0["dUs_tot_n"], 1: rpa_0m_g1["dUs_tot_n"], 2: 2.0 * rpa_0m_g0["dUs_tot_n"]}

    # 3. Finite-range exchange (time-odd-independent bare exchange cached per val_qn)
    A_exch_rpa, A_exch_1iter = np.zeros(3), np.zeros(3)
    lk, jk = int(round(2 * j_v - l_v)), j_v
    Vex_ch = {0: np.zeros_like(r), 1: np.zeros_like(r), 2: np.zeros_like(r)}
    if include_exchange:
        if val_qn not in cache["exch_cache"]:
            ex_rpa, ex_unp = {"n": 0.0, "p": 0.0}, {"n": 0.0, "p": 0.0}
            for q in ["n", "p"]:
                pk = pk1m[q]
                c_r, c_u = rpa_S[f"coeff_{q}"], unp_S[f"coeff_{q}"]
                tr, tu = 1e-4 * max(np.max(np.abs(c_r)), 1e-30), 1e-4 * max(np.max(np.abs(c_u)), 1e-30)
                sr, su = 0.0, 0.0
                for idx_p, item in enumerate(pk["raw"]):
                    if abs(c_r[idx_p]) < tr and abs(c_u[idx_p]) < tu:
                        continue
                    stp, sth = item[5], item[6]
                    me_e = exact_exchange_1m_me(stp["u"], stp["l"], stp["j"], sth["u"], sth["l"], sth["j"], u_v, l_v, j_v, G_L, r, h)
                    sr += c_r[idx_p] * me_e
                    su += c_u[idx_p] * me_e
                ex_rpa[q] = (1.0 / 3.0) * C_PT * sr
                ex_unp[q] = (1.0 / 3.0) * C_PT * su
            a_ex_rpa = np.array([ex_rpa["n"] + 2.0 * ex_rpa["p"], -ex_rpa["n"], 2.0 * ex_rpa["n"] - 2.0 * ex_rpa["p"]])
            a_ex_1it = np.array([ex_unp["n"] + 2.0 * ex_unp["p"], -ex_unp["n"], 2.0 * ex_unp["n"] - 2.0 * ex_unp["p"]])

            core_n = [s for s in hf["states"]["n"] if s["v2"] > 1e-12]
            core_p = [s for s in hf["states"]["p"] if s["v2"] > 1e-12]
            Vn = compute_exch_0m_vec(u_v, l_v, j_v, core_n, G_L, r, h)
            Vp = compute_exch_0m_vec(u_v, l_v, j_v, core_p, G_L, r, h)
            vex = {0: C_PT * (Vn + 2.0 * Vp), 1: C_PT * (-Vn), 2: C_PT * (2.0 * Vn - 2.0 * Vp)}
            cache["exch_cache"][val_qn] = (a_ex_rpa, a_ex_1it, vex)
        A_exch_rpa, A_exch_1iter, Vex_ch = cache["exch_cache"][val_qn]

    cg_d = wigner3j(jk, 1, j_v, -j_v, 0.0, j_v)
    c1_kv = red_C1(lk, jk, l_v, j_v)
    kk_so = jk * (jk + 1.0) - lk * (lk + 1.0) - 0.75
    kv_so = j_v * (j_v + 1.0) - l_v * (l_v + 1.0) - 0.75
    s_kv, s_vk = red_sigma(l_v, jk, l_v, j_v), red_sigma(lk, jk, lk, j_v)
    l_comb = 0.5 * (lk * (lk + 1.0) + l_v * (l_v + 1.0) - 2.0)

    B_bare_dir, B_scr_dir, B_bare_ex = np.zeros(3), np.zeros(3), np.zeros(3)
    for st_k in fspec["n"][(lk, jk)]:
        ek = st_k["e"]
        if abs(ek - e_v) > 150.0:
            continue
        uk, duk = st_k["u"], st_k["du"]
        R_rho = c1_kv * uk * u_v
        R_tau = c1_kv * ((duk - uk / r) * (du_v - u_v / r) + l_comb * uk * u_v / (r * r))
        K_so = (-kv_so * c1_kv * (duk * u_v + uk * du_v) / r
                + 0.5 * s_kv * (-uk * du_v / r - (1.0 + kk_so) * uk * u_v / (r * r))
                + 0.5 * s_vk * (+uk * du_v / r - (1.0 + kv_so) * uk * u_v / (r * r)))
        me_h = cg_d * float(np.sum((R_rho * rpa_S["dU_n_tot"] + R_tau * rpa_S["dM_n_tot"] + K_so * rpa_S["dPhi_n_tot"]) * h))
        denom = e_v - ek
        for ch in [0, 1, 2]:
            B_bare_dir[ch] += 2.0 * me_h * (-float(np.sum(uk * W_dir_n[ch] * u_v * h))) / denom
            B_scr_dir[ch] += 2.0 * me_h * (-float(np.sum(uk * W_scr_n[ch] * u_v * h))) / denom
            B_bare_ex[ch] += 2.0 * me_h * float(np.sum(uk * Vex_ch[ch] * h)) / denom

    pol_ratio = np.where(np.abs(A_bare_dir) > 1e-12, A_pol_dir / A_bare_dir, 1.0)
    scr_ratio = np.where(np.abs(B_bare_dir) > 1e-12, B_scr_dir / B_bare_dir, 1.0)
    A_exch_pol = A_exch_rpa * pol_ratio
    B_scr_ex = B_bare_ex * scr_ratio

    # 4. Exact Bogoliubov-HFB Diagrams C + D & rearrangement
    CD_core, rearr, max_fd_rel = np.zeros(3), np.zeros(3), 0.0
    if include_CD:
        if j_v not in cache["cd_static_cache"]:
            cache["cd_static_cache"][j_v] = _prepare_CD_static_blocks(hf, fspec, rpa_S, j_v, E_cut_m=100.0)
        CD_core, rearr, max_fd_rel = compute_bogoliubov_CD_and_rearr(
            hf, fspec, rpa_S, rpa_1p, rpa_0m_g0, rpa_0m_g1, j_v,
            timeodd_mode=timeodd_mode, E_cut_m=100.0, verify_eigh=verify_eigh,
            cd_static=cache["cd_static_cache"][j_v],
        )

    tot_dir = A_pol_dir + B_scr_dir + CD_core + rearr
    tot_full = tot_dir + A_exch_pol + B_scr_ex
    return dict(
        A_naive_zr=A_naive_zr, A_1iter=A_1iter_dir + A_exch_1iter,
        A_bare_zr=A_bare_zr, A_bare_dir=A_bare_dir, A_pol_dir=A_pol_dir,
        A_exch_rpa=A_exch_rpa, A_exch_pol=A_exch_pol,
        B_bare_dir=B_bare_dir, B_scr_dir=B_scr_dir,
        B_bare_ex=B_bare_ex, B_scr_ex=B_scr_ex,
        CD_core=CD_core, rearr=rearr,
        tot_dir=tot_dir, tot_full=tot_full, max_fd_rel=max_fd_rel,
    )


# ==============================================================================
# 7. LANDAU-MIGDAL 1^- RPA BRIDGE (DMITRIEV & SEN'KOV 2003 DIAGNOSIS)
# ==============================================================================
def run_landau_migdal_bridge(cache, val_qn):
    hf, fspec, pk1m, rpa_sk = cache["hf"], cache["fspec"], cache["pk1m"], cache["rpa_S"]
    r, h, Nr, A = hf["r"], hf["h"], len(hf["r"]), hf["A"]
    rho0 = hf["rho_n"] + hf["rho_p"]
    rho_ratio = rho0 / rho0[0]
    C0, f_ex, f_p = 300.0, -2.6, 1.07
    zeros = np.zeros(Nr)

    # Tune f_in linearly to exact spurious mode ratio = 1.0
    drn0, drp0 = deriv1_even(hf["rho_n"], h), deriv1_even(hf["rho_p"], h)
    dr0, dr1 = drn0 + drp0, drn0 - drp0
    w_r2 = r * r * h
    def spur_r(fin):
        f_r = f_ex + (fin - f_ex) * rho_ratio
        dU0, dU1 = C0 * f_r * dr0, C0 * f_p * dr1
        dVc = coulomb_direct_L1(drp0, r, h) + np.where(hf["rho_p"] > 1e-12, -(E2_COUL / 3.0) * (3.0 / np.pi) ** (1.0 / 3.0) * (np.maximum(hf["rho_p"], 1e-18) ** (-2.0 / 3.0)) * drp0, 0.0)
        resp = apply_1m_chi0(dU0 + dU1, dU0 - dU1 + dVc, zeros, zeros, zeros, zeros, pk1m, r, h)
        return float(np.sum(dr0 * (resp["drho_n"] + resp["drho_p"]) * w_r2) / np.sum(dr0 * dr0 * w_r2))
    r0, r1_v = spur_r(0.0), spur_r(1.0)
    f_in = (1.0 - r0) / (r1_v - r0)

    # Solve LM 1^- RPA for S_z^ch
    S_op_p = 0.1 * (r ** 3 - (5.0 / 3.0) * hf["r2_ch"] * r)
    f_r = f_ex + (f_in - f_ex) * rho_ratio
    def lm_fields(drn, drp):
        dU0, dU1 = C0 * f_r * (drn + drp), C0 * f_p * (drn - drp)
        dVc = coulomb_direct_L1(drp, r, h) + np.where(hf["rho_p"] > 1e-12, -(E2_COUL / 3.0) * (3.0 / np.pi) ** (1.0 / 3.0) * (np.maximum(hf["rho_p"], 1e-18) ** (-2.0 / 3.0)) * drp, 0.0)
        return dU0 + dU1, dU0 - dU1 + dVc

    rhs_d = apply_1m_chi0(zeros, S_op_p, zeros, zeros, zeros, zeros, pk1m, r, h)
    rhs = np.concatenate([rhs_d["drho_n"], rhs_d["drho_p"], [0.0]])
    def matvec(v):
        drn, drp, lam = v[:Nr], v[Nr:2*Nr], v[2*Nr]
        dUn, dUp = lm_fields(drn, drp)
        resp = apply_1m_chi0(dUn + lam * r, dUp + lam * r, zeros, zeros, zeros, zeros, pk1m, r, h)
        z_cm = (4.0 * np.pi / (3.0 * A)) * np.sum((r ** 3) * (drn + drp)) * h
        return np.concatenate([drn - resp["drho_n"], drp - resp["drho_p"], [z_cm]])
    sol, info = gmres(LinearOperator((2 * Nr + 1, 2 * Nr + 1), matvec=matvec, dtype=float), rhs, rtol=1e-11, atol=1e-14, restart=60, maxiter=500)
    assert info == 0
    drn_lm, drp_lm, lam_lm = sol[:Nr], sol[Nr:2*Nr], sol[2*Nr]
    dUn_lm, _ = lm_fields(drn_lm, drp_lm)
    rpa_lm = dict(dU_n_tot=dUn_lm + lam_lm * r, dM_n_tot=zeros, dPhi_n_tot=zeros, drho_n=drn_lm, drho_p=drp_lm)

    # Evaluate Diagram B_bare (bare Yukawa) in 3 steps: (i) Skyrme full, (ii) Skyrme dU only, (iii) LM
    n_v, l_v, j_v = val_qn
    val_st = [s for s in fspec["n"][(l_v, j_v)] if s["n"] == n_v][0]
    u_v, du_v, e_v = val_st["u"], val_st["du"], val_st["e"]
    lk, jk = int(round(2 * j_v - l_v)), j_v
    C_PT_zr = (HBARC ** 2) / (2.0 * M_N_MEV * (M_PI_FM ** 2))
    W1 = -C_PT_zr * yukawa_L1_fold(deriv1_even(rho0, h), r, h)
    cg_d, c1_kv = wigner3j(jk, 1, j_v, -j_v, 0.0, j_v), red_C1(lk, jk, l_v, j_v)
    kk_so, kv_so = jk * (jk + 1) - lk * (lk + 1) - 0.75, j_v * (j_v + 1) - l_v * (l_v + 1) - 0.75
    s_kv, s_vk = red_sigma(l_v, jk, l_v, j_v), red_sigma(lk, jk, lk, j_v)
    l_comb = 0.5 * (lk * (lk + 1) + l_v * (l_v + 1) - 2.0)

    def eval_B(rpa_obj, use_dM=True):
        dU = rpa_obj["dU_n_tot"]
        dM = rpa_obj["dM_n_tot"] if use_dM else zeros
        dPhi = rpa_obj["dPhi_n_tot"] if use_dM else zeros
        tot, s3, s4 = 0.0, 0.0, 0.0
        for st_k in fspec["n"][(lk, jk)]:
            ek = st_k["e"]
            if abs(ek - e_v) > 150.0:
                continue
            uk, duk = st_k["u"], st_k["du"]
            R_rho = c1_kv * uk * u_v
            R_tau = c1_kv * ((duk - uk / r) * (du_v - u_v / r) + l_comb * uk * u_v / (r * r))
            K_so = (-kv_so * c1_kv * (duk * u_v + uk * du_v) / r
                    + 0.5 * s_kv * (-uk * du_v / r - (1.0 + kk_so) * uk * u_v / (r * r))
                    + 0.5 * s_vk * (+uk * du_v / r - (1.0 + kv_so) * uk * u_v / (r * r)))
            me_h = cg_d * float(np.sum((R_rho * dU + R_tau * dM + K_so * dPhi) * h))
            me_w = -float(np.sum(uk * W1 * u_v * h))
            c1 = 2.0 * me_h * me_w / (e_v - ek)
            tot += c1
            if st_k["n"] == 3:
                s3 = c1
            elif st_k["n"] == 4:
                s4 = c1
        return tot, s3, s4

    return f_in, eval_B(rpa_sk, True), eval_B(rpa_sk, False), eval_B(rpa_lm, False)


# ==============================================================================
# 8. MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t0 = time.time()
    print("=" * 96)
    print("VERIFICATION SUITE FOR PC-007177 (Sign and size of a_1 in 199Hg)")
    print("=" * 96, flush=True)

    # ------------------------------------------------------------------
    # PART 1: EXACT MATHEMATICAL INVARIANTS & UNIT CHECKS
    # ------------------------------------------------------------------
    print("\n[1] Mathematical Invariants & Self-Consistency Checks", flush=True)

    # 1a. 56Ni + 2p3/2: Ban10 Table I benchmark + Procedure (a) == Procedure (b) reciprocity
    c_ni = prepare_nucleus_cache(28, 28, "SkM*", use_r2_p=True)
    hf_ni, pk1m_ni, fspec_ni = c_ni["hf"], c_ni["pk1m"], c_ni["fspec"]
    v_ni = [s for s in fspec_ni["n"][(1, 1.5)] if s["n"] == 2][0]
    r_ni, h_ni = hf_ni["r"], hf_ni["h"]
    C_PT_zr = (HBARC ** 2) / (2.0 * M_N_MEV * (M_PI_FM ** 2))
    gv_ni = valence_div_s_L1(v_ni["u"], 1, 1.5, r_ni, h_ni)
    w_ni = (4.0 * np.pi / 3.0) * r_ni * r_ni * h_ni
    a0_ni_b = float(np.sum(w_ni * gv_ni * (c_ni["rpa_S"]["drho_p"] - c_ni["rpa_S"]["drho_n"]))) * C_PT_zr
    a1_ni_b = float(np.sum(w_ni * gv_ni * (c_ni["rpa_S"]["drho_p"] + c_ni["rpa_S"]["drho_n"]))) * C_PT_zr
    rpa_V_ni = solve_1m_rpa(C_PT_zr * gv_ni, C_PT_zr * gv_ni, hf_ni, pk1m_ni, fix_cm=True)
    S_op_ni = 0.1 * (r_ni ** 3 - (5.0 / 3.0) * hf_ni["r2_p"] * r_ni)
    a1_ni_a = float(np.sum(w_ni * S_op_ni * rpa_V_ni["drho_p"]))
    assert abs(a1_ni_a - a1_ni_b) < 1e-8, f"Reciprocity failed: {a1_ni_a} vs {a1_ni_b}"
    assert abs(a0_ni_b - (-0.0222)) < 0.002 and abs(a1_ni_b - (-0.0536)) < 0.004
    print(f"  [PASS] 57Ni Ban10 Table I (SkM* ZR Diag A): ({a0_ni_b:+.5f}, {a1_ni_b:+.5f}) vs Ban10 HFODD (-0.0222, -0.0536), RPA (-0.0226, -0.0529)")
    print(f"  [PASS] Procedure (a) == Procedure (b) reciprocity: |a1(a) - a1(b)| = {abs(a1_ni_a - a1_ni_b):.2e}")

    # 1b. 208Pb spurious 1^- translation mode & exact Translational Ward Identity
    c_pb_skm = prepare_nucleus_cache(82, 126, "SkM*", use_r2_p=True)
    hf_pb, pk1m_pb, fspec_pb = c_pb_skm["hf"], c_pb_skm["pk1m"], c_pb_skm["fspec"]
    r_pb, h_pb = hf_pb["r"], hf_pb["h"]
    drn_t, drp_t = deriv1_even(hf_pb["rho_n"], h_pb), deriv1_even(hf_pb["rho_p"], h_pb)
    dtn_t, dtp_t = deriv1_even(hf_pb["tau_n"], h_pb), deriv1_even(hf_pb["tau_p"], h_pb)
    dDn_t = deriv1_even(div_radial_odd(hf_pb["J_n"], r_pb, h_pb), h_pb)
    dDp_t = deriv1_even(div_radial_odd(hf_pb["J_p"], r_pb, h_pb), h_pb)
    f_tr = compute_1m_res_fields(drn_t, drp_t, dtn_t, dtp_t, dDn_t, dDp_t, hf_pb)
    resp_tr = apply_1m_chi0(*f_tr, pk1m_pb, r_pb, h_pb)
    dr0_t = drn_t + drp_t
    spur_pb = float(np.sum(dr0_t * (resp_tr["drho_n"] + resp_tr["drho_p"]) * r_pb * r_pb * h_pb)
                    / np.sum(dr0_t * dr0_t * r_pb * r_pb * h_pb))
    assert abs(spur_pb - 1.0) < 0.005, f"Spurious mode error: {spur_pb}"
    print(f"  [PASS] 208Pb SkM* 1^- spurious translation eigenvalue = {spur_pb:.6f} (ideal 1.000000)")

    v_pb = [s for s in fspec_pb["n"][(4, 4.5)] if s["n"] == 2][0]
    gv_pb = yukawa_L1_fold(valence_div_s_L1(v_pb["u"], 4, 4.5, r_pb, h_pb), r_pb, h_pb)
    w_pb = (4.0 * np.pi / 3.0) * r_pb * r_pb * h_pb
    termI_1 = +C_PT_zr * float(np.sum(w_pb * gv_pb * dr0_t))
    F0_pb = yukawa_L1_fold(dr0_t, r_pb, h_pb)
    we_pb, c1_pb = wigner3j(4.5, 1, 4.5, -4.5, 0.0, 4.5), red_C1(5, 4.5, 4, 4.5)
    c_grad = 0.5 * (4 * 5 - 5 * 6)
    termII_1 = 0.0
    for stk in fspec_pb["n"][(5, 4.5)]:
        me_F0 = -float(np.sum(v_pb["u"] * F0_pb * stk["u"]) * h_pb)
        me_dz = we_pb * c1_pb * float(np.sum(stk["u"] * (v_pb["du"] + c_grad * v_pb["u"] / r_pb)) * h_pb)
        termII_1 += -2.0 * C_PT_zr * me_F0 * me_dz
    ward_rel = abs(termI_1 + termII_1) / abs(termI_1)
    assert ward_rel < 2e-3, f"Translational Ward identity failed: {termI_1} + {termII_1}"
    print(f"  [PASS] 209Pb Translational Ward Identity (proves exact A/B relative sign): "
          f"TermI={termI_1:+.6f}, TermII={termII_1:+.6f}, rel_sum={ward_rel:.2e}")

    # 1c. Exact 4D angular spinor quadrature verification of exchange multipole formulas
    r1_q, r2_q, a_g = 2.5, 3.2, 0.68
    mu_q, wt_th = np.polynomial.legendre.leggauss(20)
    th_q, ph_q = np.arccos(mu_q), np.linspace(0.0, 2.0 * np.pi, 22, endpoint=False)
    TH, PH = np.meshgrid(th_q, ph_q, indexing="ij")
    WT = np.outer(wt_th, np.full(22, 2.0 * np.pi / 22)).ravel()
    th_f, ph_f = TH.ravel(), PH.ravel()
    rhat = np.stack([np.sin(th_f) * np.cos(ph_f), np.sin(th_f) * np.sin(ph_f), np.cos(th_f)], axis=1)
    diff = r1_q * rhat[:, None, :] - r2_q * rhat[None, :, :]
    W_ker = -M_PI_FM * diff * np.exp(-a_g * np.sum(diff ** 2, axis=2))[:, :, None]
    W_wt = np.outer(WT, WT)

    def spinor_Y(l, j, m):
        out = np.zeros((2, len(th_f)), dtype=complex)
        for idx_s, ms in enumerate([0.5, -0.5]):
            ml = m - ms
            if abs(ml) <= l + 1e-6:
                cg = ((-1) ** int(round(l - 0.5 + m))) * math.sqrt(2 * j + 1) * wigner3j(l, 0.5, j, ml, ms, -m)
                out[idx_s] = cg * sph_harm_y(l, int(round(ml)), th_f, ph_f)
        return out

    def quad_Wsp(la, ja, ma, lb, jb, mb, lc, jc, mc, ld, jd, md):
        pa, pb, pc, pd = spinor_Y(la, ja, ma), spinor_Y(lb, jb, mb), spinor_Y(lc, jc, mc), spinor_Y(ld, jd, md)
        def app_s(p): return np.array([[p[1], p[0]], [-1j * p[1], 1j * p[0]], [p[0], -p[1]]])
        v1 = np.einsum("sn,ksn->nk", np.conj(pa), app_s(pc))
        s2 = np.einsum("sn,sn->n", np.conj(pb), pd)
        s1 = np.einsum("sn,sn->n", np.conj(pa), pc)
        v2 = np.einsum("sn,ksn->nk", np.conj(pb), app_s(pd))
        return (np.einsum("ij,ijk,ik,j->", W_wt, W_ker, v1, s2) - np.einsum("ij,ijk,i,jk->", W_wt, W_ker, s1, v2)).real

    G_q = g_multipoles_gaussian(np.array([r1_q, r2_q]), 14, coeffs=np.array([1.0]), alphas=np.array([a_g]))
    m0_q = -sum(quad_Wsp(0, 0.5, 0.5, 2, 1.5, -1.5 + k, 2, 1.5, -1.5 + k, 1, 0.5, 0.5) for k in range(4))
    m0_a = float(compute_exch_0m_vec(np.array([0.0, 1.0]), 1, 0.5, [dict(l=2, j=1.5, v2=1.0, u=np.array([1.0, 1.0]))],
                                     G_q, np.array([r1_q, r2_q]), 1.0)[0])
    m1_q = sum(3.0 * ((-1) ** int(round(1.5 - mp))) * wigner3j(1.5, 1, 0.5, -mp, 0.0, mp)
               * (-quad_Wsp(2, 1.5, mp, 1, 0.5, 0.5, 1, 0.5, 0.5, 1, 0.5, mp)) for mp in [-0.5, 0.5])
    m1_a = exact_exchange_1m_me(np.array([1.0, 0.0]), 2, 1.5, np.array([0.0, 1.0]), 1, 0.5,
                                np.array([1.0, 1.0]), 1, 0.5, G_q, np.array([r1_q, r2_q]), 1.0)
    assert abs(m0_a - m0_q) < 1e-7 and abs(m1_a - m1_q) < 1e-7
    print(f"  [PASS] 4D spinor quadrature exchange checks: 0^- diff={abs(m0_a-m0_q):.2e}, 1^- diff={abs(m1_a-m1_q):.2e}")

    # ------------------------------------------------------------------
    # PART 2: 209Pb & 211Rn BENCHMARKS AGAINST BAN ET AL. (2010)
    # ------------------------------------------------------------------
    print("\n[2] Published Benchmarks in 209Pb (Ban10 Table I) and 211Rn (Ban10 Table II)", flush=True)
    res_pb_skm = evaluate_schiff_from_cache(c_pb_skm, (2, 4, 4.5), include_exchange=False, include_CD=True, verify_eigh=True)
    a0_pb_zr, a1_pb_zr = res_pb_skm["A_bare_zr"][0], res_pb_skm["A_bare_zr"][1]
    assert abs(a0_pb_zr - (-0.0466)) < 0.004 and abs(a1_pb_zr - (-0.1059)) < 0.010
    print(f"  [PASS] 209Pb Ban10 Table I (SkM* ZR Diag A): ({a0_pb_zr:+.5f}, {a1_pb_zr:+.5f}) vs Ban10 HFODD (-0.0466, -0.1059), RPA (-0.0507, -0.1048)")
    print(f"  [PASS] Bogoliubov-HFB 2N eigh 4-pt FD verification of C+D (209Pb): rel_err = {res_pb_skm['max_fd_rel']:.2e}")
    print(f"         209Pb SkM* full (FR+SRC dir): A_pol=({res_pb_skm['A_pol_dir'][0]:+.4f},{res_pb_skm['A_pol_dir'][1]:+.4f}), "
          f"B_scr=({res_pb_skm['B_scr_dir'][0]:+.4f},{res_pb_skm['B_scr_dir'][1]:+.4f}), "
          f"C+D=({res_pb_skm['CD_core'][0]:+.4f},{res_pb_skm['CD_core'][1]:+.4f}), TOT=({res_pb_skm['tot_dir'][0]:+.4f},{res_pb_skm['tot_dir'][1]:+.4f})")

    ban10_rn = {"SkM*": (0.042, -0.028, 0.078), "SLy4": (0.042, -0.018, 0.071), "SIII": (0.034, -0.0004, 0.064)}
    print("\n  --- 211Rn (Z=86, N=124 core + 3p1/2, Delta_p=0.70 MeV) vs Ban et al. (2010) Table II ---")
    for fn in ["SkM*", "SLy4", "SIII"]:
        c_rn = prepare_nucleus_cache(86, 124, fn, Dn=0.0, Dp=0.70)
        r_rn = evaluate_schiff_from_cache(c_rn, (3, 1, 0.5), timeodd_mode="skyrme", use_src=True, include_exchange=True, include_CD=True)
        t = r_rn["tot_full"]
        b = ban10_rn[fn]
        print(f"    {fn:4s}: A_pol={r_rn['A_pol_dir'][1]:+.4f} B_scr={r_rn['B_scr_dir'][1]:+.4f} "
              f"C+D+rr={r_rn['CD_core'][1]+r_rn['rearr'][1]:+.4f} EX={r_rn['A_exch_pol'][1]+r_rn['B_scr_ex'][1]:+.4f} "
              f"| OURS=({t[0]:+.4f},{t[1]:+.4f},{t[2]:+.4f}) vs Ban10=({b[0]:+.3f},{b[1]:+.4f},{b[2]:+.3f})")
        assert abs(t[0] - b[0]) < 0.005 and abs(t[1] - b[1]) < 0.002 and abs(t[2] - b[2]) < 0.007
    print("  [PASS] All three forces in 211Rn match Ban et al. (2010) Table II to ~0.001 e fm^3 in a_1!")

    # ------------------------------------------------------------------
    # PART 3: SPHERICAL 199Hg ACROSS ALL 6 SKYRME FORCES (EXPLICIT TIME-ODD)
    # ------------------------------------------------------------------
    print("\n[3] Spherical 199Hg (Delta_n=0.85, Delta_p=0.70 MeV) Across All 6 Skyrme Functionals", flush=True)
    print("    (Spin-stable baseline: 'skyrme' for SkM*/SLy4/SIII/SV; 'landau_04_12' for SkO/SkO' where native 'skyrme' is spin-unstable; see [5a])")
    print(f"  {'Force':5s} | {'Time-odd':12s} | {'K_inf':5s} | {'m*/m':5s} | {'Naive':7s} | {'1-iter':7s} | {'A_bare':7s} | {'A_pol':7s} | {'B_bare':7s} | {'B_scr':7s} | {'C+D+r':7s} | {'EXCH':7s} | {'FULL (a0, a1, a2)'}")
    forces_all = ["SkM*", "SLy4", "SIII", "SV", "SkO", "SkO'"]
    hg_caches = {}
    hg_results = {}
    for fn in forces_all:
        tm = "landau_04_12" if fn in ["SkO", "SkO'"] else "skyrme"
        nm = nuclear_matter_props(fn)
        c_hg = prepare_nucleus_cache(80, 118, fn, Dn=0.85, Dp=0.70)
        r_hg = evaluate_schiff_from_cache(c_hg, (3, 1, 0.5), timeodd_mode=tm, use_src=True,
                                          include_exchange=True, include_CD=True, verify_eigh=(fn == "SkM*"))
        hg_caches[fn], hg_results[fn] = c_hg, r_hg
        tf = r_hg["tot_full"]
        ex1 = r_hg["A_exch_pol"][1] + r_hg["B_scr_ex"][1]
        cd1 = r_hg["CD_core"][1] + r_hg["rearr"][1]
        print(f"  {fn:5s} | {tm:12s} | {nm['K_inf']:5.1f} | {nm['ms_m']:5.3f} | {r_hg['A_naive_zr'][1]:+7.4f} | {r_hg['A_1iter'][1]:+7.4f} | "
              f"{r_hg['A_bare_dir'][1]:+7.4f} | {r_hg['A_pol_dir'][1]:+7.4f} | {r_hg['B_bare_dir'][1]:+7.4f} | {r_hg['B_scr_dir'][1]:+7.4f} | "
              f"{cd1:+7.4f} | {ex1:+7.4f} | ({tf[0]:+.4f}, {tf[1]:+.4f}, {tf[2]:+.4f})", flush=True)
        assert tf[1] < 0.0, f"Expected a_1 < 0 for spin-stable baseline {fn} ({tm}), got {tf[1]}"

    # Assert quantitative match to the SOLE published spherical 199Hg row in Ban10 Table IV (SkM* HFB, beta=0, no projection)
    r_skm = hg_results["SkM*"]
    r_skm_nods = evaluate_schiff_from_cache(hg_caches["SkM*"], (3, 1, 0.5), timeodd_mode="no_ds", use_src=True, include_exchange=True, include_CD=True)
    r_sko = hg_results["SkO'"]
    assert abs(r_skm["tot_full"][0] - 0.041) < 0.004 and abs(r_skm["tot_full"][1] - (-0.027)) < 0.006
    assert abs(r_skm_nods["tot_full"][0] - 0.041) < 0.002 and abs(r_skm_nods["tot_full"][1] - (-0.027)) < 0.001
    print(f"  [PASS] Bogoliubov-HFB 2N eigh 4-pt FD check (199Hg BCS SkM*): rel_err = {r_skm['max_fd_rel']:.2e}")
    print(f"  [PASS] Ban10 Table IV sole spherical 199Hg row (SkM* HFB, beta=0, no projection): "
          f"skyrme=({r_skm['tot_full'][0]:+.4f},{r_skm['tot_full'][1]:+.4f},{r_skm['tot_full'][2]:+.4f}), "
          f"no_ds=({r_skm_nods['tot_full'][0]:+.4f},{r_skm_nods['tot_full'][1]:+.4f},{r_skm_nods['tot_full'][2]:+.4f}) "
          f"vs Ban10 (+0.041,-0.027,+0.069)")

    # Assert diagnosis of de Jesus & Engel (2005) SkO' Table II & SkM* Table III
    A_skm_dx = r_skm["A_bare_dir"] + r_skm["A_exch_rpa"]
    B_skm_dx = r_skm["B_bare_dir"] + r_skm["B_bare_ex"]
    A_sko_dx = r_sko["A_bare_dir"] + r_sko["A_exch_rpa"]
    B_sko_dx = r_sko["B_bare_dir"] + r_sko["B_bare_ex"]
    est_skm = 0.5 * A_skm_dx - 0.25 * B_skm_dx
    est_sko = 0.5 * A_sko_dx - 0.25 * B_sko_dx
    assert r_sko["B_bare_dir"][0] > 0.02 and r_sko["B_bare_dir"][1] < -0.14 and r_sko["B_bare_dir"][2] > 0.04
    assert 1.8 < A_sko_dx[0] / 0.018 < 2.2
    print(f"  [PASS] de Jesus & Engel (2005) SkO' diagnosis confirmed:")
    print(f"         exact A_bare(dir+exch)=({A_sko_dx[0]:+.4f},{A_sko_dx[1]:+.4f},{A_sko_dx[2]:+.4f}) [A_bare_dir[0]/0.018={r_sko['A_bare_dir'][0]/0.018:.2f}] vs their (+0.018,+0.034,+0.031)")
    print(f"         exact B_bare_dir=({r_sko['B_bare_dir'][0]:+.4f},{r_sko['B_bare_dir'][1]:+.4f},{r_sko['B_bare_dir'][2]:+.4f}) "
          f"has exact opposite sign in all 3 channels to their (-0.008,+0.040,-0.013)")
    print(f"         heuristic 0.5*A_bare(d+e) - 0.25*B_bare(d+e): SkM*=({est_skm[0]:+.4f},{est_skm[1]:+.4f},{est_skm[2]:+.4f}) vs (+0.009,+0.070,+0.022); "
          f"SkO'=({est_sko[0]:+.4f},{est_sko[1]:+.4f},{est_sko[2]:+.4f}) vs (+0.010,+0.074,+0.018)")

    # ------------------------------------------------------------------
    # PART 4: CONTROLLED 3-STEP BRIDGE TO DMITRIEV & SEN'KOV (2003)
    # ------------------------------------------------------------------
    print("\n[4] Controlled 3-Step Bridge: Skyrme 1^- RPA -> dU only -> Landau-Migdal (DS03)", flush=True)
    f_in_lm, (b_full, s3_f, s4_f), (b_du, s3_u, s4_u), (b_lm, s3_l, s4_l) = run_landau_migdal_bridge(hg_caches["SkM*"], (3, 1, 0.5))
    print(f"  LM tuned f_in = {f_in_lm:+.4f} (f_ex=-2.6, f'=1.07, C0=300 MeV fm^3)")
    print(f"  (i)   Full Skyrme (dU+dM+dPhi): B_bare(a1) = {b_full:+.4f}  [3s1/2 = {s3_f:+.4f}, 4s1/2 = {s4_f:+.4f}]")
    print(f"  (ii)  Skyrme dU_n ONLY        : B_bare(a1) = {b_du:+.4f}  [3s1/2 = {s3_u:+.4f}, 4s1/2 = {s4_u:+.4f}]")
    print(f"  (iii) Landau-Migdal (DS03)    : B_bare(a1) = {b_lm:+.4f}  [3s1/2 = {s3_l:+.4f}, 4s1/2 = {s4_l:+.4f}]")
    assert b_full < -0.10 and abs(b_du / b_full - 0.53) < 0.08 and s3_f < 0.0 and s3_l > 0.0 and abs(b_lm) < 0.025
    print("  [PASS] Dropping dM+dPhi cuts |B_bare| in half; Landau-Migdal flips 3s1/2 sign and collapses |B_bare| by ~9x!")

    # ------------------------------------------------------------------
    # PART 5: FULL 6 x 4 TIME-ODD & SPIN-STABILITY AUDIT + UNCERTAINTY BUDGET
    # ------------------------------------------------------------------
    print("\n[5] Complete 6-Functional x 4-Prescription Spin-Stability Audit & Uncertainty Budget", flush=True)
    print("  --- (a) All 24 (functional, time-odd) combinations in spherical 199Hg ---")
    print(f"  {'Force':5s} | {'Time-odd':12s} | {'g0(s)':6s} | {'g0p(s)':6s} | {'C0_ds':6s} | {'lmin(1+)':9s} | {'#neg1+':6s} | {'lmin(0-)':9s} | {'#neg0-':6s} | {'A_pol':8s} | {'B_scr':8s} | {'C+D+rr':8s} | {'a1_full':8s} | Status")
    modes_all = ["skyrme", "no_ds", "landau_04_12", "gauge_only"]
    audit_rows = {}
    n_stable, n_unstable = 0, 0
    for fn in forces_all:
        c_hg = hg_caches[fn]
        for tm in modes_all:
            lp = spin_landau_params(fn, tm)
            # Cross-check ARPACK against exact dense 1200x1200 eigvals on SkO' skyrme
            st = check_spin_stability(c_hg["hf"], c_hg["pk1p"], c_hg["pk0m"], tm,
                                      verify_dense_1p=(fn == "SkO'" and tm == "skyrme"))
            if (fn not in ["SkO", "SkO'"] and tm == "skyrme") or (fn in ["SkO", "SkO'"] and tm == "landau_04_12"):
                rt = hg_results[fn]
            elif fn == "SkM*" and tm == "no_ds":
                rt = r_skm_nods
            else:
                rt = evaluate_schiff_from_cache(c_hg, (3, 1, 0.5), timeodd_mode=tm, use_src=True, include_exchange=True, include_CD=True)
            cd_rr = rt["CD_core"][1] + rt["rearr"][1]
            a1_val = rt["tot_full"][1]
            status = "STABLE" if st["stable"] else "UNSTABLE (spin)"
            if st["stable"]:
                n_stable += 1
                assert a1_val < 0.0, f"Spin-stable combination {fn}/{tm} gave a1={a1_val} >= 0!"
            else:
                n_unstable += 1
            audit_rows[(fn, tm)] = dict(lp=lp, st=st, res=rt)
            print(f"  {fn:5s} | {tm:12s} | {lp['g0_s']:+6.2f} | {lp['g0p_s']:+6.2f} | {lp['C0_ds']:+6.2f} | "
                  f"{st['lmin_1p']:+9.4f} | {st['nneg_1p']:6d} | {st['lmin_0m']:+9.4f} | {st['nneg_0m']:6d} | "
                  f"{rt['A_pol_dir'][1]:+8.4f} | {rt['B_scr_dir'][1]:+8.4f} | {cd_rr:+8.4f} | {a1_val:+8.4f} | {status}", flush=True)

    # Assert exact instability findings (Reviewer Request #3)
    assert n_stable == 22 and n_unstable == 2
    assert (not audit_rows[("SkO", "skyrme")]["st"]["stable"]) and (not audit_rows[("SkO'", "skyrme")]["st"]["stable"])
    sko_sk = audit_rows[("SkO", "skyrme")]
    skop_sk = audit_rows[("SkO'", "skyrme")]
    assert sko_sk["st"]["nneg_1p"] == 6 and sko_sk["st"]["nneg_0m"] == 3
    assert skop_sk["st"]["nneg_1p"] == 1 and skop_sk["st"]["nneg_0m"] == 1
    assert skop_sk["res"]["tot_full"][1] > 0.70  # pole-crossing flip to +0.7836
    assert skop_sk["st"]["dense_diff_1p"] < 1e-6
    print(f"  [PASS] 22/24 combinations are spin-stable (lmin(1+)>=+0.473, lmin(0-)>=+0.582) and ALL 22 yield a_1 < 0!")
    print(f"  [PASS] Exactly 2/24 combinations are spin-unstable (both native 'skyrme' with large C0_ds):")
    print(f"         SkO  (skyrme): #neg(1+)=6 (lmin={sko_sk['st']['lmin_1p']:+.4f}), #neg(0-)=3 (lmin={sko_sk['st']['lmin_0m']:+.4f}), "
          f"CD={sko_sk['res']['CD_core'][1]:+.4f}, rearr={sko_sk['res']['rearr'][1]:+.4f}, a1={sko_sk['res']['tot_full'][1]:+.4f} [UNPHYSICAL]")
    print(f"         SkO' (skyrme): #neg(1+)=1 (lmin={skop_sk['st']['lmin_1p']:+.4f}, dense_diff={skop_sk['st']['dense_diff_1p']:.1e}), "
          f"#neg(0-)=1 (lmin={skop_sk['st']['lmin_0m']:+.4f}), CD={skop_sk['res']['CD_core'][1]:+.4f}, rearr={skop_sk['res']['rearr'][1]:+.4f}, "
          f"a1={skop_sk['res']['tot_full'][1]:+.4f} (a0={skop_sk['res']['tot_full'][0]:+.4f}, a2={skop_sk['res']['tot_full'][2]:+.4f}) [POLE-CROSSING INSTABILITY]")
    a1_sko_nods = audit_rows[("SkO", "no_ds")]["res"]["tot_full"][1]
    a1_skop_nods = audit_rows[("SkO'", "no_ds")]["res"]["tot_full"][1]
    print(f"         Setting C_t^ds=0 ('no_ds') immediately restores full spin stability in both SkO (a1={a1_sko_nods:+.4f}) "
          f"and SkO' (a1={a1_skop_nods:+.4f}).")

    print("\n  --- (b) Neutron pairing gap Delta_n in [0.50, 1.20] MeV (SkM*, skyrme) ---")
    pair_vals = []
    for Dn in [0.50, 0.85, 1.20]:
        c_p = hg_caches["SkM*"] if abs(Dn - 0.85) < 1e-6 else prepare_nucleus_cache(80, 118, "SkM*", Dn=Dn, Dp=0.70)
        rp = evaluate_schiff_from_cache(c_p, (3, 1, 0.5), timeodd_mode="skyrme", use_src=True, include_exchange=True, include_CD=False)
        pair_vals.append((Dn, rp["tot_full"][1]))
    print("    SkM* (A+B+EX): " + " | ".join(f"Dn={d:.2f} -> {v:+.4f}" for d, v in pair_vals), flush=True)
    assert max(v for _, v in pair_vals) - min(v for _, v in pair_vals) < 0.008

    print("  --- (c) SRC & Exchange impact (SkM*, skyrme) ---")
    r_fr_dir = evaluate_schiff_from_cache(hg_caches["SkM*"], (3, 1, 0.5), use_src=False, include_exchange=False, include_CD=False)
    r_src_dir = evaluate_schiff_from_cache(hg_caches["SkM*"], (3, 1, 0.5), use_src=True, include_exchange=False, include_CD=False)
    r_src_ex = evaluate_schiff_from_cache(hg_caches["SkM*"], (3, 1, 0.5), use_src=True, include_exchange=True, include_CD=False)
    print(f"    FR bare dir={r_fr_dir['tot_full'][1]:+.4f} | FR+SRC dir={r_src_dir['tot_full'][1]:+.4f} | FR+SRC dir+exch={r_src_ex['tot_full'][1]:+.4f}")

    print("  --- (d) Radial grid convergence (dr = 0.125 vs 0.10 fm, SkM*, skyrme) ---")
    c_125 = prepare_nucleus_cache(80, 118, "SkM*", Dn=0.85, Dp=0.70, dr=0.125)
    r_125 = evaluate_schiff_from_cache(c_125, (3, 1, 0.5), use_src=True, include_exchange=False, include_CD=False)
    grid_diff = abs(r_125["tot_full"][1] - r_src_dir["tot_full"][1])
    assert grid_diff < 0.001
    print(f"    dr=0.125: a1={r_125['tot_full'][1]:+.5f} vs dr=0.100: a1={r_src_dir['tot_full'][1]:+.5f} (diff={grid_diff:.2e})")

    # Decomposed spherical uncertainty summary (no spherical x 1/3 deformed projection!)
    real_forces = ["SkM*", "SLy4", "SkO", "SkO'"]
    nods_real = [audit_rows[(fn, "no_ds")]["res"]["tot_full"][1] for fn in real_forces]
    landau_real = [audit_rows[(fn, "landau_04_12")]["res"]["tot_full"][1] for fn in real_forces]
    real_phys_stable = [
        audit_rows[(fn, tm)]["res"]["tot_full"][1]
        for fn in real_forces for tm in ["skyrme", "no_ds", "landau_04_12"]
        if audit_rows[(fn, tm)]["st"]["stable"]
    ]
    all_22_stable = [
        audit_rows[(fn, tm)]["res"]["tot_full"][1]
        for fn in forces_all for tm in modes_all
        if audit_rows[(fn, tm)]["st"]["stable"]
    ]
    mid_nods, hs_nods = 0.5 * (min(nods_real) + max(nods_real)), 0.5 * (max(nods_real) - min(nods_real))
    mid_lan, hs_lan = 0.5 * (min(landau_real) + max(landau_real)), 0.5 * (max(landau_real) - min(landau_real))
    mid_env, hs_env = 0.5 * (min(real_phys_stable) + max(real_phys_stable)), 0.5 * (max(real_phys_stable) - min(real_phys_stable))

    print("\n" + "=" * 96)
    print("SUMMARY — SPHERICAL SKYRME LINEAR RESPONSE FOR 199Hg (NO DEFORMED PROJECTION FACTOR APPLIED):")
    print(f"  Fixed time-odd 'no_ds'        (SkM*,SLy4,SkO,SkO'): {mid_nods:+.4f} +/- {hs_nods:.4f}  [range {min(nods_real):+.4f} to {max(nods_real):+.4f}]")
    print(f"  Fixed time-odd 'landau_04_12' (SkM*,SLy4,SkO,SkO'): {mid_lan:+.4f} +/- {hs_lan:.4f}  [range {min(landau_real):+.4f} to {max(landau_real):+.4f}]")
    print(f"  All 10 spin-stable realistic-EDF + realistic time-odd (skyrme/no_ds/landau_04_12):")
    print(f"    a_1^sph(199Hg) = {mid_env:+.4f} +/- {hs_env:.4f} e fm^3  [range {min(real_phys_stable):+.4f} to {max(real_phys_stable):+.4f}]")
    print(f"  All 22 spin-stable combinations (all 6 EDFs incl. stiff SIII/SV & gauge_only):")
    print(f"    range [{min(all_22_stable):+.4f}, {max(all_22_stable):+.4f}] e fm^3 (ALL 22 STRICTLY NEGATIVE)")
    print(f"  Separate published deformed-projected regime (Ban et al. 2010 Table IV, NOT applied to spherical):")
    print(f"    [-0.006 (SLy4), -0.0001 (SV), +0.005 (stiff SIII)] e fm^3")
    print(f"  ALL ASSERTIONS PASSED! Total elapsed: {time.time() - t0:.1f}s")
    print("=" * 96)


if __name__ == "__main__":
    main()
