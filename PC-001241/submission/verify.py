#!/usr/bin/env python3
"""Standalone verification script for Physics Commons problem PC-1241:
Thermal feedback in metal-on-ice sliding.

Reproduces every quantitative result, analytical identity, 2D conjugate integral
solution, transient blade-warming calculation, thermodynamic energy-budget
bound, Evans-Nye-Cheeseman (1976) comparison, and experimental/model benchmark
reported in SOLUTION.md, using BPS26's published silica-calibrated constitutive
parameters without refitting (with explicit sensitivity tests to unmeasured
contact-spot radii R_p / R_asp).

Dependencies: Python 3 standard library, numpy, scipy only. No network or
external files required.
"""

from __future__ import annotations

import math
import time
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import erf, gamma as sp_gamma, j0

# ============================================================================
# 1. Calibrated Parameters from Bore, Persson & Sveinsson (PRL 2026,
#    arXiv:2603.11539v4, Zenodo 10.5281/zenodo.20407640 / v.23205825)
# ============================================================================
BPS = dict(
    sigma_k=391.40,      # MPa (Eq. 1 figure fit; iterative co-fit 391.4 MPa)
    v_k=0.5333,          # m/s (co-fit 0.53339 m/s)
    beta=0.6104,         # dimensionless (co-fit 0.610423)
    sigma_c=59.4,        # MPa (Miyashita low-v anchor; co-fit 59.4201 MPa)
    sigma_P=35.0,        # MPa (ice penetration hardness in BPS26)
    T_m=289.0,           # K (DC-R2SCAN model T_m used in BPS26 model.py)
    T_m_exp=273.15,      # K (experimental ice T_m, checked for sensitivity)
    h_0=0.60,            # nm (Eq. 7 offset)
    a_film=0.0130613,    # nm (13.0613 pm)
    gamma_film=2.36597,  # dimensionless
    v_0_film=5.0638,     # m/s
    R_p=0.0005,          # m (0.5 mm curling-pebble asperity radius)
)

# Ice thermophysical properties (BPS26 Table 1; latent heat Liefferink 2021 Eq. A3)
ICE = dict(kappa=2.2, rho=917.0, cp=2100.0, Lf=3.34e5)
ICE["D"] = ICE["kappa"] / (ICE["rho"] * ICE["cp"])
ICE["e"] = math.sqrt(ICE["kappa"] * ICE["rho"] * ICE["cp"])
ETA_W = 1.79e-3  # Pa s, bulk liquid water viscosity at 0 degC

# Analytical 2D isothermal-disk strong-feedback constants (derived in SOLUTION.md)
C_M_2D = 4.0 / math.pi                                         # 1.273240 (Weber-Copson)
C_I_2D_PE = 4.0 * sp_gamma(1.25) / (math.pi * sp_gamma(1.75))  # 1.255701 (Abel advective disk)
C_I_2D_OVER_0D = 8.0 * sp_gamma(1.25) / ((math.pi ** 1.5) * sp_gamma(1.75))  # 1.416907
C_I_RATIO_SQ = (C_I_2D_PE / C_M_2D) ** 2                       # 0.972640

# Counterface material library (BPS26 Table 1; Kietzig et al. 2010 Table 1;
# Evans, Nye & Cheeseman 1976; Scherge et al. 2018 Table 3; standard metals)
MATERIALS = {
    "Perspex (PMMA)":    dict(kappa=0.19, rho=1190.0, cp=1470.0),
    "Glass (soda-lime)": dict(kappa=1.05, rho=2500.0, cp=840.0),
    "Granite (BPS26)":   dict(kappa=3.2,  rho=2700.0, cp=800.0),
    "Ti-6Al-4V":         dict(kappa=7.0,  rho=4430.0, cp=520.0),
    "Stellite 6B":       dict(kappa=14.0, rho=8380.0, cp=420.0),
    "AISI 304L (SS)":    dict(kappa=15.0, rho=7900.0, cp=500.0),
    "AISI 420":          dict(kappa=22.0, rho=7600.0, cp=460.0),
    "AISI P20":          dict(kappa=28.0, rho=7800.0, cp=460.0),
    "Mild/Carbon steel": dict(kappa=45.0, rho=7850.0, cp=460.0),
    "Steel (Scherge18)": dict(kappa=55.0, rho=7900.0, cp=460.0),
    "Brass (C360)":      dict(kappa=115.0,rho=8500.0, cp=380.0),
    "Aluminum (6061)":   dict(kappa=237.0,rho=2780.0, cp=850.0),
    "Copper (OFHC)":     dict(kappa=390.0,rho=8960.0, cp=385.0),
}
for _m in MATERIALS.values():
    _m["D"] = _m["kappa"] / (_m["rho"] * _m["cp"])
    _m["e"] = math.sqrt(_m["kappa"] * _m["rho"] * _m["cp"])

# Embedded BPS26 experimental glass/granite-on-ice pool (n=88, Zenodo experimental_friction.csv)
BPS26_EXP_DATA = [
    ('Penner', -5.0, 0.144817073171, 0.0259158844349),
    ('Penner', -5.0, 0.182926829268, 0.0208986689236),
    ('Penner', -5.0, 0.259146341463, 0.0178673924752),
    ('Penner', -5.0, 0.251524390244, 0.0169213087636),
    ('Penner', -5.0, 0.350609756098, 0.0160658228822),
    ('Penner', -5.0, 0.388719512195, 0.0137930868662),
    ('Penner', -5.0, 0.434451219512, 0.0108576017543),
    ('Penner', -5.0, 0.571646341463, 0.0108524082481),
    ('Nyberg', -3.5, 0.144817073171, 0.0229821304917),
    ('Nyberg', -3.5, 0.297256097561, 0.0191908709702),
    ('Nyberg', -3.5, 0.449695121951, 0.0138854158652),
    ('Nyberg', -3.5, 0.602134146341, 0.012838635839),
    ('Nyberg', -3.5, 1.15091463415, 0.0128178618143),
    ('Nyberg', -3.5, 2.20274390244, 0.010696026006),
    ('Canale_SiO2_ice', -5.0, 0.00260115606936, 0.105421686747),
    ('Canale_SiO2_ice', -5.0, 0.00745664739884, 0.134337349398),
    ('Canale_SiO2_ice', -5.0, 0.0121387283237, 0.094578313253),
    ('Canale_SiO2_ice', -5.0, 0.0163005780347, 0.0897590361446),
    ('Canale_SiO2_ice', -5.0, 0.024450867052, 0.0692771084337),
    ('Canale_SiO2_ice', -5.0, 0.0324277456647, 0.0656626506024),
    ('Canale_SiO2_ice', -5.0, 0.0447398843931, 0.05),
    ('Canale_SiO2_ice', -5.0, 0.0568786127168, 0.0530120481928),
    ('Akkok', -30.0, 0.119011361172, 0.135),
    ('Akkok', -30.0, 0.334818279427, 0.1121875),
    ('Akkok', -30.0, 0.629503416658, 0.1),
    ('Akkok', -30.0, 0.724043453269, 0.0940625),
    ('Akkok', -30.0, 1.14195631657, 0.0825),
    ('Akkok', -30.0, 1.61974469004, 0.0653125),
    ('Akkok', -30.0, 2.42334227313, 0.0534375),
    ('Akkok', -30.0, 3.09956601595, 0.05375),
    ('Akkok', -20.0, 0.171471565132, 0.1015625),
    ('Akkok', -20.0, 0.279843199974, 0.0815625),
    ('Akkok', -20.0, 0.419279067366, 0.081875),
    ('Akkok', -20.0, 0.545247284644, 0.07375),
    ('Akkok', -20.0, 0.605337328075, 0.0659375),
    ('Akkok', -20.0, 0.844853038766, 0.0609375),
    ('Akkok', -20.0, 0.890239781649, 0.0575),
    ('Akkok', -20.0, 0.905130492609, 0.0490625),
    ('Akkok', -20.0, 1.24075600786, 0.040625),
    ('Akkok', -20.0, 1.53233264321, 0.041875),
    ('Akkok', -20.0, 1.55859108683, 0.036875),
    ('Akkok', -20.0, 2.02811639258, 0.0340625),
    ('Akkok', -20.0, 2.33278824418, 0.0284375),
    ('Akkok', -20.0, 2.8291367752, 0.0246875),
    ('Akkok', -20.0, 3.37155919304, 0.0215625),
    ('Akkok', -20.0, 4.01930314918, 0.02125),
    ('Akkok', -20.0, 5.04612512588, 0.0128125),
    ('Akkok', -10.0, 0.0400798611805, 0.1471875),
    ('Akkok', -10.0, 0.106868226073, 0.1165625),
    ('Akkok', -10.0, 0.13864024366, 0.0878125),
    ('Akkok', -10.0, 0.321222986676, 0.0584375),
    ('Akkok', -10.0, 0.70753112078, 0.0471875),
    ('Akkok', -10.0, 0.968927648182, 0.0303125),
    ('Akkok', -10.0, 1.44969100859, 0.01875),
    ('Akkok', -10.0, 1.9869503858, 0.0090625),
    ('Akkok', -10.0, 2.82323776985, 0.006875),
    ('Miyashita', -10.0, 3.01037944976e-06, 0.126455067319),
    ('Miyashita', -10.0, 1.00214943016e-05, 0.119695350622),
    ('Miyashita', -10.0, 2.97414739245e-05, 0.107236277357),
    ('Miyashita', -10.0, 9.97010457545e-05, 0.190866089493),
    ('Miyashita', -10.0, 0.000302759028086, 0.182211018629),
    ('Miyashita', -10.0, 0.000992700604999, 0.156423060269),
    ('Miyashita', -10.0, 0.00301496410308, 0.127787006252),
    ('Miyashita', -10.0, 0.0100385122899, 0.0981918802369),
    ('Miyashita', -30.0, 2.95415125798e-06, 0.587921896722),
    ('Miyashita', -30.0, 9.97376755326e-06, 0.742911729925),
    ('Miyashita', -30.0, 2.9828740751e-05, 0.724743171281),
    ('Miyashita', -30.0, 0.00010177362087, 0.504851068463),
    ('Miyashita', -30.0, 0.000301967898214, 0.523790683011),
    ('Miyashita', -30.0, 0.000997959911416, 0.466603403788),
    ('Miyashita', -30.0, 0.00300859841237, 0.403714868845),
    ('Miyashita', -30.0, 0.0100293710348, 0.217126303768),
    ('Miyashita', -39.0, 2.97398265652e-06, 0.714467490308),
    ('Miyashita', -39.0, 1.00414538877e-05, 0.859942569629),
    ('Miyashita', -39.0, 3.00515338822e-05, 0.753286799877),
    ('Miyashita', -39.0, 0.000100175217499, 0.571455611742),
    ('Miyashita', -39.0, 0.000299545755679, 0.575170987028),
    ('Miyashita', -39.0, 0.000997712646513, 0.498953566988),
    ('Miyashita', -39.0, 0.00300809412286, 0.425598802774),
    ('Miyashita', -39.0, 0.00987574096313, 0.232351176082),
    ('Miyashita', -20.0, 2.93911818826e-06, 0.253954668497),
    ('Miyashita', -20.0, 1.0083917418e-05, 0.309038319832),
    ('Miyashita', -20.0, 2.96916600133e-05, 0.326075616655),
    ('Miyashita', -20.0, 0.000100369613465, 0.318363158468),
    ('Miyashita', -20.0, 0.000297810813443, 0.333496871463),
    ('Miyashita', -20.0, 0.000999138897808, 0.312464390891),
    ('Miyashita', -20.0, 0.00303489405853, 0.267653255274),
    ('Miyashita', -20.0, 0.0099558143969, 0.178116445901),
]

# Embedded Kietzig, Hatzikiriakos & Englezos (2010, J. Glaciol. 56, 473-479) Fig. 5
# 13 metallic sliders (excluding superelastic Nitinol per Kietzig p. 477) at T0 = -7 C, F_N = 3 N
KIETZIG_FIG5 = [
    # (name, k_W_mK, mu_0.004, mu_0.036, mu_0.108, mu_0.361)
    ("TPG",         6.0,  0.0605, 0.0495, 0.0475, 0.0450),
    ("Ti-6-4",      7.0,  0.0955, 0.0760, 0.0675, 0.0575),
    ("AISI 660",   12.0,  0.0920, 0.0820, 0.0580, 0.0405),
    ("AISI 630",   13.0,  0.1075, 0.0935, 0.0670, 0.0435),
    ("Stellite 6K",14.0,  0.0970, 0.0770, 0.0605, 0.0415),
    ("Stellite 6B",14.0,  0.1325, 0.1060, 0.0705, 0.0430),
    ("AISI 631",   15.0,  0.1085, 0.0890, 0.0635, 0.0390),
    ("AISI 304L",  15.0,  0.1490, 0.1155, 0.0725, 0.0460),
    ("AISI D2",    16.0,  0.1225, 0.1195, 0.0895, 0.0420),
    ("AISI M2",    19.0,  0.0605, 0.0560, 0.0525, 0.0485),
    ("AISI 420",   22.0,  0.1425, 0.1270, 0.0955, 0.0540),
    ("AISI P20",   28.0,  0.1700, 0.1255, 0.0780, 0.0415),
    ("AISI P20+Ni",32.0,  0.1595, 0.1215, 0.0725, 0.0410),
]


# ============================================================================
# 2. Core Analytical & 0D Feedback Functions
# ============================================================================
def sigma_f_iso(v: float, dT_sub: float, T_m: float = BPS["T_m"]) -> float:
    """Isothermal BPS26 Eq. (1) shear stress (MPa) at velocity v and subcooling dT_sub = T_m - T."""
    f0 = BPS["sigma_c"] / BPS["sigma_k"]
    return BPS["sigma_k"] * ((max(dT_sub, 1e-12) / T_m) ** BPS["beta"]) * (1.0 - (1.0 - f0) * math.exp(-v / BPS["v_k"]))


def solve_theta(Lam: float, beta: float = BPS["beta"]) -> float:
    """Unique root theta in (0, 1] of universal feedback equation 1 - theta = Lam * theta^beta."""
    if Lam <= 0.0:
        return 1.0
    if Lam < 1e-12:
        return 1.0 - Lam + beta * Lam * Lam
    if Lam > 1e4:
        def g(u: float) -> float:
            return 1.0 - math.exp(-u) - Lam * math.exp(-beta * u)
        u_lo = max(0.0, (math.log(Lam) - 2.0) / beta)
        u_hi = (math.log(Lam) + 2.0) / beta
        while g(u_lo) > 0.0:
            u_lo *= 0.5
        while g(u_hi) < 0.0:
            u_hi *= 1.5
        return math.exp(-brentq(g, u_lo, u_hi, xtol=1e-14, rtol=1e-14))
    return brentq(lambda th: 1.0 - th - Lam * (th ** beta), 1e-15, 1.0, xtol=1e-14, rtol=1e-14)


def alpha_pair_0d(v: float, mat: dict, R_p: float = BPS["R_p"], geom: str = "II"):
    """Greenwood (1991) conductances (alpha_slider, alpha_ice) in W/(m^2 K)."""
    if geom == "I":
        a_s = (mat["kappa"] / R_p) * math.sqrt(1.0 + (math.pi / 8.0) * R_p * v / mat["D"])
        a_i = ICE["kappa"] / R_p
    elif geom == "II":
        a_s = mat["kappa"] / R_p
        a_i = (ICE["kappa"] / R_p) * math.sqrt(1.0 + (math.pi / 8.0) * R_p * v / ICE["D"])
    else:
        raise ValueError(f"Unknown geom: {geom}")
    return a_s, a_i


def alpha_pair_2d_eff(v: float, kappa_m: float, R_p: float = BPS["R_p"]):
    """2D isothermal-disk strong-feedback conductance pair in Geometry II."""
    Pe_i = v * R_p / (2.0 * ICE["D"])
    a_m = C_M_2D * kappa_m / R_p
    a_i = C_M_2D * (ICE["kappa"] / R_p) * math.sqrt(1.0 + C_I_RATIO_SQ * Pe_i)
    return a_m, a_i


def solve_state_0d(v: float, dT0: float, mat: dict, R_p: float = BPS["R_p"],
                   geom: str = "II", T_m: float = BPS["T_m"],
                   sigma_P: float = BPS["sigma_P"], exact_2d_eff: bool = False) -> dict:
    if exact_2d_eff:
        assert geom == "II"
        a_s, a_i = alpha_pair_2d_eff(v, mat["kappa"], R_p=R_p)
    else:
        a_s, a_i = alpha_pair_0d(v, mat, R_p=R_p, geom=geom)
    a_tot = a_s + a_i
    s_slider = a_s / a_tot
    sig_iso = sigma_f_iso(v, dT0, T_m=T_m)
    Lam = (v * sig_iso * 1e6) / (a_tot * dT0)
    theta = solve_theta(Lam, BPS["beta"])
    dT_sub = theta * dT0
    sig_f = sig_iso * (theta ** BPS["beta"])
    mu = sig_f / sigma_P
    mu_enc = (a_tot * dT0) / (sigma_P * 1e6 * max(v, 1e-30))
    h_nm = BPS["h_0"] + BPS["a_film"] * ((-math.log(max(dT_sub / T_m, 1e-30))) ** BPS["gamma_film"]) * (1.0 + v / BPS["v_0_film"])
    eta_mPas = (sig_f * 1e6) * (h_nm * 1e-9) / max(v, 1e-30) * 1e3
    g_loop = BPS["beta"] * (1.0 - theta) / max(theta, 1e-30)
    E_fb = g_loop / (1.0 + g_loop)

    f0 = BPS["sigma_c"] / BPS["sigma_k"]
    xv = v / BPS["v_k"]
    eta_sig = (1.0 - f0) * xv * math.exp(-xv) / (1.0 - (1.0 - f0) * math.exp(-xv)) if xv < 500 else 0.0
    if geom == "I":
        pe_term = (math.pi / 8.0) * R_p * v / mat["D"]
        eta_a = s_slider * 0.5 * pe_term / (1.0 + pe_term)
        s_kappa = s_slider * (1.0 + 0.5 * pe_term) / (1.0 + pe_term)
    else:
        pe_term = (C_I_RATIO_SQ * v * R_p / (2.0 * ICE["D"])) if exact_2d_eff else ((math.pi / 8.0) * R_p * v / ICE["D"])
        eta_a = (1.0 - s_slider) * 0.5 * pe_term / (1.0 + pe_term)
        s_kappa = s_slider
    dlnmu_dlnv = (theta * eta_sig - BPS["beta"] * (1.0 - theta) * (1.0 - eta_a)) / (theta + BPS["beta"] * (1.0 - theta))
    dlnmu_dlnkappa = E_fb * s_kappa
    dlnmu_dlndT0 = BPS["beta"] / (theta + BPS["beta"] * (1.0 - theta))
    return dict(
        v=v, dT0=dT0, a_s=a_s, a_i=a_i, a_tot=a_tot, s_slider=s_slider,
        Lam=Lam, theta=theta, dT_sub=dT_sub, sig_f=sig_f, mu=mu, mu_enc=mu_enc,
        h_nm=h_nm, eta_mPas=eta_mPas, g_loop=g_loop, E_fb=E_fb,
        dlnmu_dlnv=dlnmu_dlnv, dlnmu_dlnkappa=dlnmu_dlnkappa, dlnmu_dlndT0=dlnmu_dlndT0,
    )


def r2_log(y, yhat) -> float:
    ly = np.log10(np.asarray(y, dtype=float))
    lyh = np.log10(np.asarray(yhat, dtype=float))
    return float(1.0 - np.sum((ly - lyh) ** 2) / np.sum((ly - np.mean(ly)) ** 2))


# ============================================================================
# 3. 2D Spatially Resolved Conjugate Integral-Equation Solver
# ============================================================================
def build_disk_grid(n_diam: int = 24, R_p: float = BPS["R_p"]):
    assert n_diam % 2 == 0
    dx = 2.0 * R_p / n_diam
    coords_1d = (np.arange(n_diam) - n_diam / 2.0 + 0.5) * dx
    xs, ys = [], []
    for x in coords_1d:
        for y in coords_1d:
            if y > 0.0 and (x * x + y * y) <= R_p * R_p:
                xs.append(x)
                ys.append(y)
    return np.array(xs), np.array(ys), dx


def _jaeger_self_cell(dx: float, Pe: float, kappa: float, R_p: float) -> float:
    th, w = np.polynomial.legendre.leggauss(48)
    th = 0.5 * math.pi * (th + 1.0)
    w = 0.5 * math.pi * w
    c = np.cos(th)
    s = np.sin(th)
    rm = (0.5 * dx) / np.maximum(np.abs(c), np.abs(s))
    a = (Pe / R_p) * (1.0 - c)
    ar = a * rm
    rad = np.where(ar > 1e-8, (1.0 - np.exp(-ar)) / np.where(ar > 1e-8, a, 1.0), rm * (1.0 - 0.5 * ar + ar * ar / 6.0))
    return float(2.0 * np.sum(w * rad) / (2.0 * math.pi * kappa))


def _jaeger_cell_quad(cx: float, cy: float, dx: float, Pe: float, kappa: float, R_p: float,
                      pts_6, W_6, xi_8, wi_8) -> float:
    r0 = math.hypot(cx, cy)
    if r0 < 1e-15:
        return _jaeger_self_cell(dx, Pe, kappa, R_p)
    if Pe > 0.0 and cx > 0.49 * dx:
        sig_y = math.sqrt(R_p * cx / Pe)
        if Pe * cx / R_p > 20.0 and sig_y < 0.8 * dx:
            X = cx - 0.5 * dx * xi_8
            W = 0.5 * dx * wi_8
            mask = X > 1e-15
            X = X[mask]; W = W[mask]
            denom_y = np.sqrt(2.0 * R_p * X / Pe)
            e_diff = erf((cy + 0.5 * dx) / denom_y) - erf((cy - 0.5 * dx) / denom_y)
            integrand = e_diff / (2.0 * math.sqrt(2.0 * math.pi) * kappa * np.sqrt(Pe * X / R_p))
            return float(np.sum(W * integrand))
    X = cx - pts_6[:, None]
    Y = cy - pts_6[None, :]
    R = np.hypot(X, Y)
    if Pe == 0.0:
        return float(np.sum(W_6 / R) / (2.0 * math.pi * kappa))
    arg = np.clip((Pe / R_p) * (R - X), 0.0, 700.0)
    return float(np.sum(W_6 * np.exp(-arg) / R) / (2.0 * math.pi * kappa))


def build_halfspace_matrix(xs, ys, dx: float, Pe: float, kappa: float, R_p: float):
    dX = xs[:, None] - xs[None, :]
    dY1 = ys[:, None] - ys[None, :]
    dY2 = ys[:, None] + ys[None, :]
    R1 = np.hypot(dX, dY1)
    R2 = np.hypot(dX, dY2)
    pref = (dx * dx) / (2.0 * math.pi * kappa)
    with np.errstate(divide="ignore", invalid="ignore"):
        if Pe == 0.0:
            G1 = np.where(R1 > 0.0, pref / R1, 0.0)
            G2 = pref / R2
        else:
            arg1 = np.clip((Pe / R_p) * (R1 - dX), 0.0, 700.0)
            arg2 = np.clip((Pe / R_p) * (R2 - dX), 0.0, 700.0)
            G1 = np.where(R1 > 0.0, pref * np.exp(-arg1) / R1, 0.0)
            G2 = pref * np.exp(-arg2) / R2
    xi6, wi6 = np.polynomial.legendre.leggauss(6)
    pts6 = 0.5 * dx * xi6
    W6 = np.outer(0.5 * dx * wi6, 0.5 * dx * wi6)
    xi8, wi8 = np.polynomial.legendre.leggauss(8)
    if Pe == 0.0:
        mask1 = R1 < 2.6 * dx
        mask2 = R2 < 2.6 * dx
    else:
        sig_y_mat = np.sqrt(R_p * np.maximum(dX, dx) / Pe)
        wake1 = (dX > -0.6 * dx) & (np.abs(dY1) < np.maximum(5.0 * sig_y_mat + 1.2 * dx, 2.6 * dx)) & (sig_y_mat < 1.5 * dx)
        wake2 = (dX > -0.6 * dx) & (np.abs(dY2) < np.maximum(5.0 * sig_y_mat + 1.2 * dx, 2.6 * dx)) & (sig_y_mat < 1.5 * dx)
        mask1 = (R1 < 2.6 * dx) | wake1
        mask2 = (R2 < 2.6 * dx) | wake2
    for i, j in np.argwhere(mask1):
        G1[i, j] = _jaeger_cell_quad(dX[i, j], dY1[i, j], dx, Pe, kappa, R_p, pts6, W6, xi8, wi8)
    for i, j in np.argwhere(mask2):
        G2[i, j] = _jaeger_cell_quad(dX[i, j], dY2[i, j], dx, Pe, kappa, R_p, pts6, W6, xi8, wi8)
    return G1 + G2


def slab_correction_matrix(G_unit, xs, ys, dx: float, kappa_par: float, kappa_z: float,
                           d_m: float, h_b: float):
    """Hankel-transform finite-thickness (anisotropic) slab Green's matrix."""
    k_eff = math.sqrt(kappa_par * kappa_z)
    gam = math.sqrt(kappa_par / kappa_z)
    scale = gam * d_m
    dX = xs[:, None] - xs[None, :]
    dY1 = ys[:, None] - ys[None, :]
    dY2 = ys[:, None] + ys[None, :]
    R1 = np.hypot(dX, dY1)
    R2 = np.hypot(dX, dY2)
    r_max = max(float(np.max(R1)), float(np.max(R2))) + dx
    r_grid = np.linspace(0.0, r_max, 600)

    knots = [0.0, 1e-5, 1e-4, 1e-3, 1e-2, 0.05, 0.2, 0.8, 2.5, 6.0, 12.0, 22.0]
    if math.isinf(h_b):
        def F_u(u):
            e2 = np.exp(-2.0 * u)
            return -2.0 * e2 / (1.0 + e2)
    else:
        Bi = h_b * d_m / kappa_z
        if 1e-6 < Bi < 20.0:
            knots = sorted(set(knots + [0.1 * Bi, Bi, 5.0 * Bi]))
        def F_u(u):
            e2 = np.exp(-2.0 * u)
            num = 2.0 * (u - Bi) * e2
            den = (u + Bi) - (u - Bi) * e2
            return np.where(den > 1e-30, num / den, -1.0)
    xi, wi = np.polynomial.legendre.leggauss(24)
    u_pts = np.concatenate([0.5 * (b - a) * xi + 0.5 * (b + a) for a, b in zip(knots[:-1], knots[1:])])
    u_wts = np.concatenate([0.5 * (b - a) * wi for a, b in zip(knots[:-1], knots[1:])])
    Fu = F_u(u_pts)
    dG_grid = (j0(np.outer(r_grid / scale, u_pts)) @ (Fu * u_wts)) / (2.0 * math.pi * k_eff * scale)
    dG1 = np.interp(R1, r_grid, dG_grid) * (dx * dx)
    dG2 = np.interp(R2, r_grid, dG_grid) * (dx * dx)
    if scale < 5.0 * dx:
        xi6, wi6 = np.polynomial.legendre.leggauss(6)
        pts6 = 0.5 * dx * xi6
        W6 = np.outer(0.5 * dx * wi6, 0.5 * dx * wi6)
        for mat_dG, dY, R in [(dG1, dY1, R1), (dG2, dY2, R2)]:
            for i, j in np.argwhere(R < 2.6 * dx):
                X = dX[i, j] - pts6[:, None]
                Y = dY[i, j] - pts6[None, :]
                mat_dG[i, j] = float(np.sum(W6 * np.interp(np.hypot(X, Y), r_grid, dG_grid)))
    return (G_unit / k_eff) + dG1 + dG2


def solve_conjugate_2d(v: float, dT0: float, G_m, G_i,
                       T_m: float = BPS["T_m"], sigma_P: float = BPS["sigma_P"]) -> dict:
    """Solve (G_m^{-1} + G_i^{-1}) dT = v * sigma_f(v, T0 + dT) in log-subcooling u = -ln(theta)."""
    M = G_m.shape[0]
    inv_Gm = np.linalg.inv(G_m)
    inv_Gi = np.linalg.inv(G_i)
    K_eff = inv_Gm + inv_Gi
    f0 = BPS["sigma_c"] / BPS["sigma_k"]
    beta = BPS["beta"]
    v_fac = BPS["sigma_k"] * 1e6 * (1.0 - (1.0 - f0) * math.exp(-v / BPS["v_k"]))
    q_iso = v * v_fac * ((dT0 / T_m) ** beta)

    A_eff = np.linalg.inv(K_eff)
    c_avg = float(np.mean(np.sum(A_eff, axis=1)))
    Lam0 = q_iso * c_avg / dT0
    u0 = -math.log(solve_theta(Lam0, beta))
    u = np.full(M, u0)

    for _ in range(60):
        eu = np.exp(-u)
        ebu = np.exp(-beta * u)
        dT = dT0 * (1.0 - eu)
        q = q_iso * ebu
        res = K_eff @ dT - q
        rel_res = float(np.linalg.norm(res, ord=np.inf)) / max(float(np.linalg.norm(q, ord=np.inf)), 1.0)
        if rel_res < 1e-13:
            break
        J = K_eff * (dT0 * eu)[None, :] + np.diag(beta * q)
        step = np.linalg.solve(J, -res)
        max_step = float(np.max(np.abs(step)))
        alpha = min(1.0, 4.0 / max_step) if max_step > 4.0 else 1.0
        nrm0 = float(np.linalg.norm(res))
        while alpha > 1e-8:
            u_try = np.maximum(u + alpha * step, 0.0)
            res_try = K_eff @ (dT0 * (1.0 - np.exp(-u_try))) - q_iso * np.exp(-beta * u_try)
            if float(np.linalg.norm(res_try)) < nrm0:
                u = u_try
                break
            alpha *= 0.5
        else:
            u = np.maximum(u + alpha * step, 0.0)

    dT = dT0 * (1.0 - np.exp(-u))
    q_tot = q_iso * np.exp(-beta * u)
    q_m = inv_Gm @ dT
    q_i = inv_Gi @ dT
    cons_err = float(np.max(np.abs(q_m + q_i - q_tot)) / max(float(np.max(np.abs(q_tot))), 1.0))
    sig_local = q_tot / (v * 1e6)
    return dict(
        dT=dT, q_tot=q_tot, q_m=q_m, q_i=q_i, sig_local=sig_local,
        mu_mean=float(np.mean(sig_local)) / sigma_P,
        dT_mean=float(np.mean(dT)), dT_min=float(np.min(dT)), dT_max=float(np.max(dT)),
        s_total=float(np.sum(q_m) / np.sum(q_tot)),
        frac_neg_qm=float(np.mean(q_m < 0.0)),
        recycle_frac=float(np.sum(np.maximum(-q_m, 0.0)) / np.sum(q_tot)),
        cons_err=cons_err,
    )


# ============================================================================
# 4. Transient Volterra-Abel Blade-Warming Solver & Stefan-Melt Crossover
# ============================================================================
def solve_transient_blade_glide(v: float, dT0: float, blade_mat: dict,
                                L_contact: float, w_blade: float, F_N: float,
                                t_end: float = 2.0, n_steps: int = 350,
                                R_asp: float | None = None, sigma_P: float = BPS["sigma_P"]) -> dict:
    A_app = w_blade * L_contact
    A_real = F_N / (sigma_P * 1e6)
    phi = min(1.0, A_real / A_app)
    if R_asp is None or phi >= 0.999:
        alpha_i = (2.0 / math.sqrt(math.pi)) * ICE["e"] * math.sqrt(v / L_contact)
        R_constr = 0.0
    else:
        Pe_i = v * R_asp / (2.0 * ICE["D"])
        alpha_i = C_M_2D * (ICE["kappa"] / R_asp) * math.sqrt(1.0 + C_I_RATIO_SQ * Pe_i)
        R_constr = (math.pi * R_asp / (4.0 * blade_mat["kappa"])) * ((1.0 - math.sqrt(phi)) ** 1.5)

    t_grid = t_end * (np.linspace(0.0, 1.0, n_steps + 1) ** 3)
    dT_int = np.zeros(n_steps + 1)
    dT_macro = np.zeros(n_steps + 1)
    qm_real = np.zeros(n_steps + 1)
    qi_real = np.zeros(n_steps + 1)
    mu_arr = np.zeros(n_steps + 1)

    sig_iso = sigma_f_iso(v, dT0)
    q_iso = v * sig_iso * 1e6
    inv_sqrtpi_em = 1.0 / (math.sqrt(math.pi) * blade_mat["e"])
    mu_arr[0] = sig_iso / sigma_P

    for n in range(1, n_steps + 1):
        tn = t_grid[n]
        if n > 1:
            w_prev = 2.0 * (np.sqrt(tn - t_grid[:n-1]) - np.sqrt(tn - t_grid[1:n]))
            hist = float(np.sum(w_prev * qm_real[1:n]))
        else:
            hist = 0.0
        w_last = 2.0 * math.sqrt(tn - t_grid[n - 1])
        dT_hist = phi * inv_sqrtpi_em * hist
        c_step = phi * inv_sqrtpi_em * w_last
        R_m_eff = c_step + R_constr
        alpha_tot_n = alpha_i + 1.0 / R_m_eff

        def res_u(u: float) -> float:
            return alpha_tot_n * dT0 * (1.0 - math.exp(-u)) - dT_hist / R_m_eff - q_iso * math.exp(-BPS["beta"] * u)

        u_hi = 1.0
        while res_u(u_hi) < 0.0 and u_hi < 500.0:
            u_hi *= 2.0
        u_sol = brentq(res_u, 0.0, u_hi, xtol=1e-13, rtol=1e-13)
        dT_n = dT0 * (1.0 - math.exp(-u_sol))
        qm_n = (dT_n - dT_hist) / R_m_eff
        dT_int[n] = dT_n
        dT_macro[n] = dT_hist + c_step * qm_n
        qm_real[n] = qm_n
        qi_real[n] = alpha_i * dT_n
        mu_arr[n] = (sig_iso * math.exp(-BPS["beta"] * u_sol)) / sigma_P

    return dict(
        t=t_grid, dT_int=dT_int, dT_macro=dT_macro, qm_real=qm_real, qi_real=qi_real,
        mu=mu_arr, s_blade=qm_real / np.maximum(qm_real + qi_real, 1e-30), phi=phi, alpha_i=alpha_i,
    )


def mu_stefan_melt(v: float, dT0: float, kappa_m: float, R_p: float = BPS["R_p"],
                   sigma_P: float = BPS["sigma_P"]):
    a_m, a_i = alpha_pair_2d_eff(v, kappa_m, R_p=R_p)
    q_c = (a_m + a_i) * dT0
    term_lat = 2.0 * ICE["rho"] * ICE["Lf"] * ETA_W * (v ** 3) / R_p
    h_m = (R_p / (ICE["rho"] * ICE["Lf"] * v)) * (math.sqrt(q_c * q_c + term_lat) - q_c)
    mu = (q_c + math.sqrt(q_c * q_c + term_lat)) / (2.0 * sigma_P * 1e6 * v)
    return mu, h_m * 1e9


# ============================================================================
# 5. Main Verification Suite
# ============================================================================
def main():
    t_start = time.time()

    # ------------------------------------------------------------------
    # CHECK 1: Reproduction of BPS26 glass/granite baseline
    # ------------------------------------------------------------------
    print("=" * 84)
    print("CHECK 1: BPS26 (PRL 2026) Glass/Granite-on-Ice Baseline Reproduction")
    print("=" * 84)
    obs_all, pred_all, obs_val, pred_val, pred_273 = [], [], [], [], []
    for ds, T_C, v, mu_obs in BPS26_EXP_DATA:
        st = solve_state_0d(v, -T_C, MATERIALS["Granite (BPS26)"], geom="I", T_m=BPS["T_m"])
        st273 = solve_state_0d(v, -T_C, MATERIALS["Granite (BPS26)"], geom="I", T_m=BPS["T_m_exp"])
        obs_all.append(mu_obs); pred_all.append(st["mu"]); pred_273.append(st273["mu"])
        if ds != "Miyashita" and v >= 5e-3:
            obs_val.append(mu_obs); pred_val.append(st["mu"])
    r2_full = r2_log(obs_all, pred_all)
    r2_val = r2_log(obs_val, pred_val)
    r2_273 = r2_log(obs_all, pred_273)
    s_tm_lo_289 = solve_state_0d(1e-5, 10.0, MATERIALS["AISI 304L (SS)"], geom="II", T_m=BPS["T_m"])["mu"]
    s_tm_lo_273 = solve_state_0d(1e-5, 10.0, MATERIALS["AISI 304L (SS)"], geom="II", T_m=BPS["T_m_exp"])["mu"]
    s_tm_hi_289 = solve_state_0d(1.0,  10.0, MATERIALS["AISI 304L (SS)"], geom="II", T_m=BPS["T_m"])["mu"]
    s_tm_hi_273 = solve_state_0d(1.0,  10.0, MATERIALS["AISI 304L (SS)"], geom="II", T_m=BPS["T_m_exp"])["mu"]
    print(f"  Full pool (n={len(obs_all)}):  R2_log = {r2_full:.6f} (BPS26 Zenodo: 0.938381)")
    print(f"  Held-out (n={len(obs_val)}):   R2_log = {r2_val:.6f} (BPS26 Zenodo: 0.882710)")
    print(f"  T_m=273.15 K check: R2_log = {r2_273:.6f} | AISI 304L (-10 C) shift: {(s_tm_lo_273/s_tm_lo_289-1)*100:+.2f}% (v=1e-5), {(s_tm_hi_273/s_tm_hi_289-1)*100:+.3f}% (v=1 m/s)")
    assert abs(r2_full - 0.938381) < 1e-4
    assert abs(r2_val - 0.882710) < 1e-4

    # ------------------------------------------------------------------
    # CHECK 2: Analytical Log-Derivative & Bifurcation Identities
    # ------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("CHECK 2: Feedback Sensitivities, Monotonicity Bifurcation & Geom I vs II")
    print("=" * 84)
    eps = 1e-6
    for geom in ["I", "II"]:
        mat = MATERIALS["AISI 304L (SS)"]
        v0, dT0 = 0.25, 10.0
        st = solve_state_0d(v0, dT0, mat, geom=geom)
        fd_v = (math.log(solve_state_0d(v0*(1+eps), dT0, mat, geom=geom)["mu"]) -
                math.log(solve_state_0d(v0*(1-eps), dT0, mat, geom=geom)["mu"])) / (2.0 * math.atanh(eps))
        mkp = dict(mat); mkp["kappa"] = mat["kappa"]*(1+eps); mkp["D"] = mkp["kappa"]/(mkp["rho"]*mkp["cp"])
        mkm = dict(mat); mkm["kappa"] = mat["kappa"]*(1-eps); mkm["D"] = mkm["kappa"]/(mkm["rho"]*mkm["cp"])
        fd_k = (math.log(solve_state_0d(v0, dT0, mkp, geom=geom)["mu"]) -
                math.log(solve_state_0d(v0, dT0, mkm, geom=geom)["mu"])) / (2.0 * math.atanh(eps))
        fd_T = (math.log(solve_state_0d(v0, dT0*(1+eps), mat, geom=geom)["mu"]) -
                math.log(solve_state_0d(v0, dT0*(1-eps), mat, geom=geom)["mu"])) / (2.0 * math.atanh(eps))
        err_v = abs(fd_v - st["dlnmu_dlnv"])
        err_k = abs(fd_k - st["dlnmu_dlnkappa"])
        err_T = abs(fd_T - st["dlnmu_dlndT0"])
        print(f"  Geom {geom} derivative verification: err_v={err_v:.2e}, err_k={err_k:.2e}, err_T={err_T:.2e}")
        assert max(err_v, err_k, err_T) < 1e-8

    print("\n  Monotonicity bifurcation threshold kappa_crit(T0, R_p=0.5 mm):")
    for T0_C in [-5, -7, -10, -20, -40]:
        dT0 = -T0_C
        a_crit = (BPS["beta"] * (BPS["sigma_c"] * 1e6)**2 * BPS["v_k"]) / (
            (BPS["sigma_k"] - BPS["sigma_c"]) * 1e6 * BPS["T_m"]
        ) * ((dT0 / BPS["T_m"]) ** (BPS["beta"] - 1.0))
        k_crit_0d = BPS["R_p"] * a_crit - ICE["kappa"]
        k_crit_2d = (8.0 / (3.0 * math.pi)) * BPS["R_p"] * a_crit - ICE["kappa"]
        print(f"    T0={T0_C:4d} C: alpha_crit={a_crit/1e4:5.3f}e4 W/(m^2 K) | k_crit(0D)={k_crit_0d:5.2f}, k_crit(2D)={k_crit_2d:5.2f} W/(m K)")
        if T0_C == -10:
            assert abs(k_crit_0d - 20.00) < 0.05
            assert abs(k_crit_2d - 16.64) < 0.05

    print("\n  Geometry II metal summary (T0 = -10 C, R_p = 0.5 mm, 0D Greenwood):")
    print(f"  {'Material':<18} {'k':>5} {'v_th':>7} {'v_rev':>7} {'v_pk':>7} {'mu_pk/0':>7} {'mu_I(10)':>8} {'mu_II(10)':>9} {'I/II':>5} {'s_II(10)':>8} {'v_eta':>6}")
    vs_scan = np.logspace(-5, 2.0, 2000)
    for name in ["Glass (soda-lime)", "Granite (BPS26)", "Ti-6Al-4V", "AISI 304L (SS)", "AISI P20",
                 "Mild/Carbon steel", "Brass (C360)", "Aluminum (6061)", "Copper (OFHC)"]:
        mat = MATERIALS[name]
        k = mat["kappa"]
        v_rev = (8.0 / math.pi) * (ICE["D"] / BPS["R_p"]) * max((k / ICE["kappa"])**2 - 1.0, 0.0)
        v_th = brentq(lambda vv: solve_state_0d(vv, 10.0, mat, geom="II")["Lam"] - 1.0, 1e-6, 1e3)
        mus = np.array([solve_state_0d(vv, 10.0, mat, geom="II")["mu"] for vv in vs_scan])
        mu0 = solve_state_0d(1e-6, 10.0, mat, geom="II")["mu"]
        imax = int(np.argmax(mus))
        v_pk = vs_scan[imax] if mus[imax] > mu0 * 1.0002 else 0.0
        v_eta = brentq(lambda vv: solve_state_0d(vv, 10.0, mat, geom="II")["eta_mPas"] - 1.79, 1e-2, 100.0)
        sI10 = solve_state_0d(10.0, 10.0, mat, geom="I")
        sII10 = solve_state_0d(10.0, 10.0, mat, geom="II")
        print(f"  {name:<18} {k:5.1f} {v_th:7.4f} {v_rev:7.3f} {v_pk:7.4f} {mus[imax]/mu0:7.2f} "
              f"{sI10['mu']:8.4f} {sII10['mu']:9.4f} {sI10['mu']/sII10['mu']:5.2f} {sII10['s_slider']:8.3f} {v_eta:6.2f}")
        if name == "AISI 304L (SS)":
            assert abs(v_rev - 0.265) < 0.005
            assert abs(sI10["mu"] / sII10["mu"] - 3.23) < 0.05
        if name == "Copper (OFHC)":
            assert abs(mus[imax] / mu0 - 2.06) < 0.02

    c_rev_0d = 8.0 / math.pi
    c_rev_2d = 2.0 / C_I_RATIO_SQ
    v_rev_304_2d = c_rev_2d * (ICE["D"] / BPS["R_p"]) * ((15.0 / ICE["kappa"])**2 - 1.0)
    s_check_rev = solve_state_0d(v_rev_304_2d, 10.0, MATERIALS["AISI 304L (SS)"], geom="II", exact_2d_eff=True)["s_slider"]
    print(f"\n  Heat-partition reversal prefactor: 0D = {c_rev_0d:.4f}, 2D = {c_rev_2d:.4f} ({(1 - c_rev_2d/c_rev_0d)*100:.2f}% lower); "
          f"304L v_rev(2D)={v_rev_304_2d:.3f} m/s (s_2D={s_check_rev:.6f})")
    assert abs(s_check_rev - 0.5) < 1e-12

    print("\n  Premelted film h (nm), subcooling dT_sub (K), & viscosity eta (mPa s) at T0 = -10 C (Geom II, 2D-eff):")
    print(f"  {'Material':<18} | {'h(0.1)':>6} {'eta(0.1)':>8} | {'h(1.0)':>6} {'eta(1.0)':>8} {'dTs(1)':>7} | {'h(10)':>6} {'eta(10)':>7} | {'eta(30)':>7}")
    for name in ["Granite (BPS26)", "AISI 304L (SS)", "Mild/Carbon steel", "Copper (OFHC)"]:
        mat = MATERIALS[name]
        s01 = solve_state_0d(0.1, 10.0, mat, geom="II", exact_2d_eff=True)
        s1  = solve_state_0d(1.0, 10.0, mat, geom="II", exact_2d_eff=True)
        s10 = solve_state_0d(10.0, 10.0, mat, geom="II", exact_2d_eff=True)
        s30 = solve_state_0d(30.0, 10.0, mat, geom="II", exact_2d_eff=True)
        print(f"  {name:<18} | {s01['h_nm']:6.2f} {s01['eta_mPas']:8.2f} | {s1['h_nm']:6.2f} {s1['eta_mPas']:8.2f} {s1['dT_sub']:7.4f} | "
              f"{s10['h_nm']:6.2f} {s10['eta_mPas']:7.3f} | {s30['eta_mPas']:7.3f}")

    print("\n  Friction mu(v, T0) & metal/glass ratio across ice temperatures (Geom II, 2D-eff, R_p = 0.5 mm):")
    print(f"  {'T0(C)':>5} {'v(m/s)':>6} | {'Glass':>7} {'304L':>7} {'MildSt':>7} {'Copper':>7} | {'304L/Gl':>7} {'Cu/Gl':>7} {'dlnmu/dlndT0(304L)':>18}")
    for T0_C in [-2, -5, -10, -20, -40]:
        for vv in [0.01, 0.1, 1.0, 10.0]:
            sg = solve_state_0d(vv, -T0_C, MATERIALS["Glass (soda-lime)"], geom="II", exact_2d_eff=True)
            s3 = solve_state_0d(vv, -T0_C, MATERIALS["AISI 304L (SS)"],    geom="II", exact_2d_eff=True)
            sm = solve_state_0d(vv, -T0_C, MATERIALS["Mild/Carbon steel"], geom="II", exact_2d_eff=True)
            sc = solve_state_0d(vv, -T0_C, MATERIALS["Copper (OFHC)"],     geom="II", exact_2d_eff=True)
            if vv in [0.1, 1.0] or T0_C == -10:
                print(f"  {T0_C:5d} {vv:6.2f} | {sg['mu']:7.4f} {s3['mu']:7.4f} {sm['mu']:7.4f} {sc['mu']:7.4f} | "
                      f"{s3['mu']/sg['mu']:6.2f}x {sc['mu']/sg['mu']:6.2f}x {s3['dlnmu_dlndT0']:18.4f}")
            assert BPS["beta"] - 1e-6 <= s3["dlnmu_dlndT0"] <= 1.0 + 1e-6

    # ------------------------------------------------------------------
    # CHECK 3: 2D Spatially Resolved Conjugate Integral Solver
    # ------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("CHECK 3: 2D Conjugate Integral Solver & Analytical Strong-Feedback Constants")
    print("=" * 84)
    R_p = BPS["R_p"]
    print(f"  Analytical constants: 4/pi = {C_M_2D:.6f}, 8*Gamma(5/4)/(pi^(3/2)*Gamma(7/4)) = {C_I_2D_OVER_0D:.6f}")
    print(f"  Implied effective radius R_eff/R_true: ice-advective = {1.0/C_I_2D_OVER_0D**2:.5f} (BPS26: 0.50, diff={(1.0/C_I_2D_OVER_0D**2 - 0.5)/0.5*100:+.2f}%), "
          f"metal-sink = {1.0/C_M_2D:.5f} (shift={(1.0/C_M_2D)/(1.0/C_I_2D_OVER_0D**2):.2f}x)")
    assert abs(1.0 / C_I_2D_OVER_0D**2 - 0.49810) < 1e-4

    xs, ys, dx = build_disk_grid(n_diam=24, R_p=R_p)
    G_unit = build_halfspace_matrix(xs, ys, dx, Pe=0.0, kappa=1.0, R_p=R_p)
    c_stat_mean = float(np.mean(G_unit @ np.ones(len(xs)))) / R_p
    c_stat_exact = 8.0 / (3.0 * math.pi)
    Pe_bench = 1000.0
    G_fast = build_halfspace_matrix(xs, ys, dx, Pe=Pe_bench, kappa=1.0, R_p=R_p)
    c_fast_mean = float(np.mean(G_fast @ np.ones(len(xs)))) * math.sqrt(Pe_bench) / R_p
    c_fast_exact = (16.0 / (3.0 * (math.pi ** 1.5))) * 0.5 * math.sqrt(math.pi) * sp_gamma(1.75) / sp_gamma(2.25)
    print(f"  Disk benchmark (n_diam=24, M={len(xs)}): static err={(c_stat_mean/c_stat_exact-1)*100:+.2f}%, high-Pe(1000) err={(c_fast_mean/c_fast_exact-1)*100:+.2f}%")
    assert abs(c_stat_mean / c_stat_exact - 1.0) < 0.01
    assert abs(c_fast_mean / c_fast_exact - 1.0) < 0.01

    mu_conv = []
    for nd in [16, 24, 30]:
        xc, yc, dxc = build_disk_grid(n_diam=nd, R_p=R_p)
        G_ic = build_halfspace_matrix(xc, yc, dxc, Pe=5.0*R_p/(2.0*ICE["D"]), kappa=ICE["kappa"], R_p=R_p)
        G_mc = build_halfspace_matrix(xc, yc, dxc, Pe=0.0, kappa=15.0, R_p=R_p)
        rc = solve_conjugate_2d(5.0, 10.0, G_mc, G_ic)
        mu_conv.append(rc["mu_mean"])
        print(f"  Grid conv (n={nd:2d}, M={len(xc):3d}): mu_2D={rc['mu_mean']:.6f}, s_2D={rc['s_total']:.5f}, cons_err={rc['cons_err']:.1e}")
        assert rc["cons_err"] < 1e-12
    assert abs(mu_conv[2] / mu_conv[1] - 1.0) < 0.01

    print(f"\n  2D Conjugate vs 0D Greenwood (T0 = -10 C, R_p = 0.5 mm, Geometry II):")
    print(f"  {'Material':<18} {'v':>5} {'mu_0D':>7} {'mu_2D':>7} {'2D/0D':>6} {'s_0D':>6} {'s_2D':>6} {'sig_lead':>8} {'sig_mid':>8} {'sig_trail':>9}")
    y_min = float(np.min(ys))
    idx_cl = np.where(np.isclose(ys, y_min))[0]
    idx_cl = idx_cl[np.argsort(xs[idx_cl])]
    for v in [0.1, 1.0, 10.0]:
        G_i = build_halfspace_matrix(xs, ys, dx, Pe=v*R_p/(2.0*ICE["D"]), kappa=ICE["kappa"], R_p=R_p)
        for name in ["Granite (BPS26)", "AISI 304L (SS)", "Mild/Carbon steel", "Copper (OFHC)"]:
            mat = MATERIALS[name]
            r2d = solve_conjugate_2d(v, 10.0, G_unit / mat["kappa"], G_i)
            s0d = solve_state_0d(v, 10.0, mat, geom="II")
            s_lead = r2d["sig_local"][idx_cl[0]]
            s_mid = r2d["sig_local"][idx_cl[len(idx_cl)//2]]
            s_trail = r2d["sig_local"][idx_cl[-1]]
            print(f"  {name:<18} {v:5.1f} {s0d['mu']:7.4f} {r2d['mu_mean']:7.4f} {r2d['mu_mean']/s0d['mu']:6.3f} "
                  f"{s0d['s_slider']:6.3f} {r2d['s_total']:6.3f} {s_lead:8.2f} {s_mid:8.2f} {s_trail:9.2f}")
            assert r2d["cons_err"] < 1e-12
            if name == "Granite (BPS26)" and v == 10.0:
                assert abs(r2d["mu_mean"] / s0d["mu"] - C_I_2D_OVER_0D) / C_I_2D_OVER_0D < 0.015
            if name == "Copper (OFHC)" and v == 1.0:
                assert s_trail > s_mid * 1.4

    print("\n  Finite-thickness 1 mm metal slab on Al sink vs 3 mm fiberglass (T0 = -10 C, R_p = 0.5 mm):")
    hb_fg = 0.04 / 0.003
    slab_mu = {}
    for v in [0.1, 1.0]:
        G_i = build_halfspace_matrix(xs, ys, dx, Pe=v*R_p/(2.0*ICE["D"]), kappa=ICE["kappa"], R_p=R_p)
        for label, kpar, kz, dm, hb in [
            ("AISI 304L (1mm Al)",  15.0,  15.0, 1e-3, np.inf),
            ("AISI 304L (1mm FG)",  15.0,  15.0, 1e-3, hb_fg),
            ("Copper (1mm Al)",    390.0, 390.0, 1e-3, np.inf),
            ("Copper (1mm FG)",    390.0, 390.0, 1e-3, hb_fg),
            ("Copper (0.2mm FG)",  390.0, 390.0, 2e-4, hb_fg),
            ("TPG (1mm Al, inf)", 1700.0,   6.0, 1e-3, np.inf),
        ]:
            G_m = slab_correction_matrix(G_unit, xs, ys, dx, kpar, kz, dm, hb)
            r = solve_conjugate_2d(v, 10.0, G_m, G_i)
            slab_mu[(v, label)] = r["mu_mean"]
            print(f"    v={v:3.1f} | {label:<19}: mu_2D={r['mu_mean']:.4f}, s_2D={r['s_total']:.3f}, neg_A={r['frac_neg_qm']*100:4.1f}%, recyc={r['recycle_frac']*100:4.2f}%")
            assert r["cons_err"] < 1e-11
            if label == "AISI 304L (1mm FG)" and v == 0.1:
                assert r["frac_neg_qm"] > 0.02
    drop_304 = (1.0 - slab_mu[(0.1, "AISI 304L (1mm FG)")] / slab_mu[(0.1, "AISI 304L (1mm Al)")]) * 100.0
    fac_cu_1 = slab_mu[(1.0, "Copper (1mm Al)")] / slab_mu[(1.0, "Copper (1mm FG)")]
    fac_cu_02 = slab_mu[(1.0, "Copper (1mm Al)")] / slab_mu[(1.0, "Copper (0.2mm FG)")]
    print(f"  Insulation reductions: 304L(1mm, 0.1 m/s) = -{drop_304:.1f}%; Cu(1mm, 1.0 m/s) = {fac_cu_1:.2f}x; Cu(0.2mm, 1.0 m/s) = {fac_cu_02:.2f}x")

    v_eps = 1e-4
    G_ieps = build_halfspace_matrix(xs, ys, dx, Pe=v_eps*R_p/(2.0*ICE["D"]), kappa=ICE["kappa"], R_p=R_p)
    mu0_ex = solve_state_0d(0.0, 10.0, MATERIALS["AISI 304L (SS)"], geom="II")["mu"]
    sl_16 = (solve_conjugate_2d(v_eps, 10.0, G_unit/16.0, G_ieps)["mu_mean"] - mu0_ex) / v_eps
    sl_17 = (solve_conjugate_2d(v_eps, 10.0, G_unit/17.0, G_ieps)["mu_mean"] - mu0_ex) / v_eps
    print(f"  2D bifurcation sign flip at T0=-10 C: dmu/dv(k=16)={sl_16:+.4f}, dmu/dv(k=17)={sl_17:+.4f} s/m")
    assert sl_16 < 0.0 and sl_17 > 0.0

    # ------------------------------------------------------------------
    # CHECK 4: Transient Skate-Blade Warming vs Lever (2022) Model Predictions
    #          and de Koning (1992) Measurements (with R_asp Sensitivity)
    # ------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("CHECK 4: Skate Comparison (Lever 2022 Model Predictions & de Koning 1992 Data)")
    print("=" * 84)
    e_420 = MATERIALS["AISI 420"]["e"]
    e_304 = MATERIALS["AISI 304L (SS)"]["e"]
    e_gl = MATERIALS["Glass (soda-lime)"]["e"]
    e_cu = MATERIALS["Copper (OFHC)"]["e"]
    print("  Analytical full-patch s<20% blade-warming time t_20% = 4*(e_m/e_i)^2*(L/v):")
    for lbl, v_s, L_s in [
        ("de Koning speed skate (8.0 m/s, L=37.8 mm)",   8.0, 0.0378),
        ("Lever Fig. 12 hockey  (4.0 m/s, L=28.5 mm)",   4.0, 0.0285),
        ("Lever Tab. 4 speed    (2.0 m/s, L=33.0 mm)",   2.0, 0.0330),
    ]:
        t_gl = 4.0 * (e_gl / ICE["e"])**2 * (L_s / v_s)
        t_304 = 4.0 * (e_304 / ICE["e"])**2 * (L_s / v_s)
        t_420 = 4.0 * (e_420 / ICE["e"])**2 * (L_s / v_s)
        t_cu = 4.0 * (e_cu / ICE["e"])**2 * (L_s / v_s)
        print(f"    {lbl}: Glass={t_gl:.3f}s | 304L={t_304:.3f}s | AISI420={t_420:.3f}s | Cu={t_cu:.2f}s")
    t20_304_dk = 4.0 * (e_304 / ICE["e"])**2 * (0.0378 / 8.0)
    t20_420_dk = 4.0 * (e_420 / ICE["e"])**2 * (0.0378 / 8.0)
    assert 0.20 < t20_304_dk < 0.40 and 0.25 < t20_420_dk < 0.45

    def at_t(res, ts):
        idx = int(np.argmin(np.abs(res["t"] - ts)))
        return res["mu"][idx], res["s_blade"][idx], res["dT_int"][idx], res["qm_real"][idx]

    print("\n  de Koning (1992) measured speed skate (8 m/s, -5 C, obs = 0.0046 +- 0.0004):")
    print("  Sensitivity to unmeasured asperity radius R_asp (AISI 420, L=37.8 mm, w=1.1 mm, F_N=706 N):")
    print(f"  {'Contact assumption':<18} | {'mu(5 ms)':>8} {'mu(2 s)':>8} {'ratio to 0.0046':>15} {'s_blade(2 s)':>12}")
    dk_by_r = {}
    for r_mm in [0.05, 0.10, 0.25, 0.50, 1.00, 2.00, None]:
        R_asp = None if r_mm is None else r_mm * 1e-3
        res_dk = solve_transient_blade_glide(8.0, 5.0, MATERIALS["AISI 420"], 0.0378, 0.0011, 706.0, t_end=2.0, R_asp=R_asp)
        m5, _, _, _ = at_t(res_dk, 0.005)
        m2, s2, _, _ = at_t(res_dk, 2.0)
        lbl = "Full patch (phi=1)" if r_mm is None else f"R_asp = {r_mm:4.2f} mm"
        dk_by_r[r_mm] = m2
        print(f"  {lbl:<18} | {m5:8.4f} {m2:8.4f} {m2/0.0046:14.2f}x {s2*100:11.1f}%")
    assert abs(dk_by_r[0.10] - 0.0094) < 0.0003
    assert abs(dk_by_r[0.50] - 0.0043) < 0.0003
    assert abs(dk_by_r[2.00] - 0.0022) < 0.0003
    assert abs(dk_by_r[None] - 0.0007) < 0.0002

    print("\n  Inter-model comparison vs Lever et al. (2022) Table 4 MODEL PREDICTIONS (NOT measurements):")
    print(f"  {'Case (Lever Tab. 4 model)':<25} | {'BPS(0.5mm) 5ms->2s':>18} {'BPS full 5ms->2s':>16} | {'Lever Tab.4 init->2s':>20} {'BPS/Lever(2s)':>13}")
    lever_cases = [
        ("Speed skate,  -2.5 C", 2.0,  2.5, 0.0330, 0.00104, 608.0, 0.0104, 0.0049),
        ("Speed skate, -10.0 C", 2.0, 10.0, 0.0330, 0.00104, 608.0, 0.0299, 0.0070),
        ("Hockey skate, -2.5 C", 4.0,  2.5, 0.0285, 0.00150, 755.4, 0.0125, 0.0068),
        ("Hockey skate,-10.0 C", 4.0, 10.0, 0.0285, 0.00150, 755.4, 0.0296, 0.0080),
    ]
    lv_2s_multi = {}
    for lbl, vv, dT, LL, ww, FN, lv_i, lv_2 in lever_cases:
        rm = solve_transient_blade_glide(vv, dT, MATERIALS["AISI 420"], LL, ww, FN, t_end=2.0, R_asp=0.0005)
        rf = solve_transient_blade_glide(vv, dT, MATERIALS["AISI 420"], LL, ww, FN, t_end=2.0, R_asp=None)
        m5, m2 = at_t(rm, 0.005)[0], at_t(rm, 2.0)[0]
        f5, f2 = at_t(rf, 0.005)[0], at_t(rf, 2.0)[0]
        lv_2s_multi[lbl] = m2
        print(f"  {lbl:<25} | {m5:7.4f} -> {m2:7.4f} | {f5:6.4f} -> {f2:6.4f} | {lv_i:8.4f} -> {lv_2:8.4f} | {m2/lv_2:12.2f}x")
    assert abs(lv_2s_multi["Speed skate, -10.0 C"] - 0.0175) < 0.0004
    ratio_T_bps = lv_2s_multi["Speed skate, -10.0 C"] / lv_2s_multi["Speed skate,  -2.5 C"]
    print(f"  Temperature scaling (-10 C / -2.5 C at 2 s, speed skate): BPS26 = {ratio_T_bps:.2f}x vs Lever Tab.4 model = {0.0070/0.0049:.2f}x")

    res_ir_full  = solve_transient_blade_glide(2.7, 4.7, MATERIALS["AISI 420"], 0.035, 0.00104, 608.0, t_end=2.0, R_asp=None)
    res_ir_multi = solve_transient_blade_glide(2.7, 4.7, MATERIALS["AISI 420"], 0.035, 0.00104, 608.0, t_end=2.0, R_asp=0.0005)
    print(f"  Lever IR 210112 measurement (2.7 m/s, -4.7 C, t=1.5s): full-patch s={at_t(res_ir_full,1.5)[1]*100:.1f}%, q_m={at_t(res_ir_full,1.5)[3]/1e4:.2f}e4 W/m^2 | "
          f"multi-asp s={at_t(res_ir_multi,1.5)[1]*100:.1f}%, T_int={-4.7+at_t(res_ir_multi,1.5)[2]:.3f} C (measured corner: -0.45 C, ~2e4 W/m^2, ~10%)")

    # ------------------------------------------------------------------
    # CHECK 5: Experimental Transferability Benchmarks (Kietzig 2010,
    #          Liefferink 2021, Weber 2018)
    # ------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("CHECK 5: Experimental Benchmarks (Kietzig 2010, Liefferink 2021, Weber 2018)")
    print("=" * 84)
    ks = np.array([r[1] for r in KIETZIG_FIG5])
    by_name = {r[0]: r for r in KIETZIG_FIG5}
    vs_k = [0.004, 0.036, 0.108, 0.361]
    obs_k, pred_k_2d, pred_k_0d, pred_k_165 = [], [], [], []
    obs_k39, pred_k39_2d, pred_k39_0d, pred_k39_165 = [], [], [], []

    print("  Kietzig (2010) Fig. 5 (13 metals, T0 = -7 C, F_N = 3 N) — ALL speeds:")
    print(f"  {'v(m/s)':>6} | {'Obs mu':>6} {'2D(0.5)':>7} {'Bias%':>7} {'0D(0.5)':>7} {'2D(.165)':>8} | {'Obs dmu/dk':>10} {'R':>5} {'2D dmu/dk':>10} {'Ratio':>7} {'(.165) sl':>10}")
    slopes_2d, slopes_obs, bias_2d = {}, {}, {}
    for iv, vv in enumerate(vs_k):
        yo = np.array([r[2 + iv] for r in KIETZIG_FIG5])
        y2d = np.array([solve_state_0d(vv, 7.0, dict(kappa=k, rho=7800, cp=460, D=k/(7800*460)), R_p=0.0005, exact_2d_eff=True)["mu"] for k in ks])
        y0d = np.array([solve_state_0d(vv, 7.0, dict(kappa=k, rho=7800, cp=460, D=k/(7800*460)), R_p=0.0005, exact_2d_eff=False)["mu"] for k in ks])
        y165 = np.array([solve_state_0d(vv, 7.0, dict(kappa=k, rho=7800, cp=460, D=k/(7800*460)), R_p=0.000165, exact_2d_eff=True)["mu"] for k in ks])
        slo = float(np.polyfit(ks, yo, 1)[0]); ro = float(np.corrcoef(ks, yo)[0, 1])
        sl2 = float(np.polyfit(ks, y2d, 1)[0]); sl165 = float(np.polyfit(ks, y165, 1)[0])
        b2 = (float(np.mean(y2d)) / float(np.mean(yo)) - 1.0) * 100.0
        slopes_obs[vv], slopes_2d[vv], bias_2d[vv] = slo, sl2, b2
        print(f"  {vv:6.3f} | {np.mean(yo):6.4f} {np.mean(y2d):7.4f} {b2:+6.1f}% {np.mean(y0d):7.4f} {np.mean(y165):8.4f} | "
              f"{slo:+10.5f} {ro:+5.2f} {sl2:+10.5f} {sl2/slo:+6.2f}x {sl165:+10.5f}")
        obs_k.extend(yo); pred_k_2d.extend(y2d); pred_k_0d.extend(y0d); pred_k_165.extend(y165)
        if vv >= 0.036:
            obs_k39.extend(yo); pred_k39_2d.extend(y2d); pred_k39_0d.extend(y0d); pred_k39_165.extend(y165)

    r2_k_2d = r2_log(obs_k, pred_k_2d)
    r2_k_0d = r2_log(obs_k, pred_k_0d)
    r2_k_165 = r2_log(obs_k, pred_k_165)
    r2_k39_2d = r2_log(obs_k39, pred_k39_2d)
    r2_k39_0d = r2_log(obs_k39, pred_k39_0d)
    r2_k39_165 = r2_log(obs_k39, pred_k39_165)
    print(f"  Kietzig all 4 speeds (n=52):      R2_log(0.5mm 2D)={r2_k_2d:.3f}, (0.5mm 0D)={r2_k_0d:+.3f}, (0.165mm 2D)={r2_k_165:.3f}")
    print(f"  Kietzig 0.036-0.361 m/s (n=39):   R2_log(0.5mm 2D)={r2_k39_2d:.3f}, (0.5mm 0D)={r2_k39_0d:+.3f}, (0.165mm 2D)={r2_k39_165:.3f}")
    assert r2_k_2d < 0.0 and r2_k39_2d < -0.5 and r2_k_165 < -2.0
    assert bias_2d[0.036] > 55.0 and bias_2d[0.108] > 50.0
    assert abs(slopes_2d[0.108] / slopes_obs[0.108] - 3.49) < 0.10
    assert slopes_obs[0.361] < 0.0 and slopes_2d[0.361] > 0.0

    print("\n  Kietzig (2010) pairwise contrasts — ALL speeds & BOTH pairs (Kietzig p. 477: P20/Ti-6-4 +65..85%, P20/Stellite 6B +15..25%):")
    print(f"  {'v(m/s)':>7} | {'Obs P20/Ti':>10} {'2D(0.5)':>8} {'2D(.165)':>9} | {'Obs P20/St':>10} {'2D(0.5)':>8} {'2D(.165)':>9}")
    fig5_idx = {0.004: 2, 0.036: 3, 0.108: 4, 0.361: 5}
    p20_st_05 = {}
    for vv in [0.004, 0.0108, 0.036, 0.108, 0.361, 1.45]:
        m_ti  = solve_state_0d(vv, 7.0, MATERIALS["Ti-6Al-4V"], exact_2d_eff=True)["mu"]
        m_st  = solve_state_0d(vv, 7.0, MATERIALS["Stellite 6B"], exact_2d_eff=True)["mu"]
        m_p20 = solve_state_0d(vv, 7.0, MATERIALS["AISI P20"], exact_2d_eff=True)["mu"]
        m_ti165  = solve_state_0d(vv, 7.0, MATERIALS["Ti-6Al-4V"], R_p=0.000165, exact_2d_eff=True)["mu"]
        m_st165  = solve_state_0d(vv, 7.0, MATERIALS["Stellite 6B"], R_p=0.000165, exact_2d_eff=True)["mu"]
        m_p20165 = solve_state_0d(vv, 7.0, MATERIALS["AISI P20"], R_p=0.000165, exact_2d_eff=True)["mu"]
        c_ti = (m_p20 / m_ti - 1.0) * 100.0
        c_st = (m_p20 / m_st - 1.0) * 100.0
        c_ti165 = (m_p20165 / m_ti165 - 1.0) * 100.0
        c_st165 = (m_p20165 / m_st165 - 1.0) * 100.0
        p20_st_05[vv] = c_st
        if vv in fig5_idx:
            ic = fig5_idx[vv]
            obs_ti_s = f"{(by_name['AISI P20'][ic]/by_name['Ti-6-4'][ic]-1)*100:+9.1f}%"
            obs_st_s = f"{(by_name['AISI P20'][ic]/by_name['Stellite 6B'][ic]-1)*100:+9.1f}%"
        else:
            obs_ti_s = "  (Fig. 4)"
            obs_st_s = "  (Fig. 4)"
        print(f"  {vv:7.4f} | {obs_ti_s:>10} {c_ti:+7.1f}% {c_ti165:+8.1f}% | {obs_st_s:>10} {c_st:+7.1f}% {c_st165:+8.1f}%")
    assert abs(p20_st_05[0.004] - 2.3) < 0.2
    assert abs(p20_st_05[0.036] - 18.7) < 0.2
    assert abs(p20_st_05[0.108] - 39.6) < 0.2
    assert abs(p20_st_05[0.361] - 40.5) < 0.2

    print("\n  Geom I vs Geom II on Kietzig at v=0.361 m/s, T0=-7 C (obs mu ~ 0.041-0.058):")
    for nm in ["Ti-6Al-4V", "AISI 304L (SS)", "AISI P20"]:
        mI   = solve_state_0d(0.361, 7.0, MATERIALS[nm], geom="I")["mu"]
        mII0 = solve_state_0d(0.361, 7.0, MATERIALS[nm], geom="II", exact_2d_eff=False)["mu"]
        mII2 = solve_state_0d(0.361, 7.0, MATERIALS[nm], geom="II", exact_2d_eff=True)["mu"]
        print(f"    {nm:<15}: GeomI={mI:.4f}, GeomII(0D)={mII0:.4f}, GeomII(2D)={mII2:.4f}")

    # Kietzig v = 0.004 m/s energy-budget impossibility bound
    A_ring = 0.25 * math.pi * (0.0254**2 - 0.0214**2)
    C_ring = 7900.0 * 500.0 * A_ring * 0.001
    P_004 = 0.149 * 3.0 * 0.004
    dT_adiab_60 = P_004 * 60.0 / C_ring
    Rm_35 = math.sqrt(3.0 / (math.pi * 35e6))
    Rm_209 = math.sqrt(3.0 / (math.pi * 208.6e6))
    dT_fl_35 = (0.149 * 35e6 * 0.004 * Rm_35) / (15.0 + ICE["kappa"] * math.sqrt(1.0 + (math.pi/8.0)*0.004*Rm_35/ICE["D"]))
    dT_fl_209 = (0.149 * 208.6e6 * 0.004 * Rm_209) / (15.0 + ICE["kappa"] * math.sqrt(1.0 + (math.pi/8.0)*0.004*Rm_209/ICE["D"]))
    max_bps_drop = (1.0 - ((7.0 - (dT_adiab_60 + dT_fl_35)) / 7.0) ** BPS["beta"]) * 100.0
    print(f"  Kietzig v=0.004 m/s energy bound (304L, mu=0.149): P={P_004*1e3:.2f} mW, dT_adiab(60s)={dT_adiab_60:.3f} K, "
          f"dT_fl(35MPa)={dT_fl_35:.3f} K, dT_fl(209MPa)={dT_fl_209:.3f} K -> max BPS drop={max_bps_drop:.1f}% (obs FG drop: 48-68%)")
    assert dT_adiab_60 < 0.25 and dT_fl_35 < 0.25 and max_bps_drop < 5.0

    L_tpg = math.sqrt(1700.0 / 6.0) * 1e-3
    print(f"  TPG anisotropy spreading length = {L_tpg*1e3:.2f} mm = {L_tpg/2e-3:.2f} x ring width (k_eff={math.sqrt(1700*6):.1f} W/mK)")
    assert L_tpg > 0.015

    # Liefferink (2021) SiC vs glass null test at v = 0.38 mm/s & Weber (2018) smooth SS sphere
    R_c_lief = math.sqrt(2.5 / (math.pi * 35e6))
    for T0_C_l in [-10, -50]:
        mu_gl_l = solve_state_0d(3.8e-4, -T0_C_l, MATERIALS["Glass (soda-lime)"], R_p=R_c_lief, exact_2d_eff=True)["mu"]
        mu_sic_l = solve_state_0d(3.8e-4, -T0_C_l, dict(kappa=200.0, rho=3200.0, cp=700.0, D=200/(3200*700)), R_p=R_c_lief, exact_2d_eff=True)["mu"]
        diff_l = (mu_sic_l / mu_gl_l - 1.0) * 100.0
        print(f"  Liefferink (2021) SiC vs glass at 0.38 mm/s, {T0_C_l:3d} C: diff = {diff_l:+.3f}% (<1%, null test PASSED)")
        assert abs(diff_l) < 1.0
    mu_bps_m77 = solve_state_0d(3.8e-4, 7.7, MATERIALS["AISI 304L (SS)"], R_p=0.0005, exact_2d_eff=True)["mu"]
    mu_arr_m77 = 1.5e-4 * math.exp(11500.0 / (8.31446 * (273.15 - 7.7)))
    print(f"  Liefferink model SS skate (-7.7 C, 0.38 mm/s, obs 0.039): BPS26={mu_bps_m77:.4f} ({mu_bps_m77/0.039:.2f}x obs; Arrhenius={mu_arr_m77:.4f})")
    E_star = 0.75e9 / (1.0 - 0.33**2)
    a_H_web = ((3.0 * 1.0 * 2.4e-3) / (4.0 * E_star)) ** (1.0 / 3.0)
    P_H_web = 1.0 / (math.pi * a_H_web**2) / 1e6
    mu_web_bps_lo = solve_state_0d(1e-5, 21.0, MATERIALS["AISI 304L (SS)"], R_p=a_H_web, exact_2d_eff=True)["mu"]
    mu_web_bps_hi = solve_state_0d(1e-1, 21.0, MATERIALS["AISI 304L (SS)"], R_p=a_H_web, exact_2d_eff=True)["mu"]
    a_m_w, a_i_w = alpha_pair_2d_eff(0.1, 15.0, R_p=a_H_web)
    dT_web_actual = (0.028 * P_H_web * 1e6 * 0.1) / (a_m_w + a_i_w)
    print(f"  Weber (2018) SS sphere (a_H={a_H_web*1e6:.1f} um, P_c={P_H_web:.1f} MPa, -21 C): BPS mu={mu_web_bps_lo:.3f}->{mu_web_bps_hi:.3f} (obs ~0.028 flat), actual dT(0.1 m/s)={dT_web_actual:.3f} K")
    assert mu_web_bps_hi > mu_web_bps_lo * 1.3 and dT_web_actual < 0.35

    # ------------------------------------------------------------------
    # CHECK 6: Bulk-Water Viscosity Floor, Stefan Minimum & Scherge (2018)
    # ------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("CHECK 6: Bulk-Water Viscosity Floor (eta < 1.79 mPa s), Stefan Minimum & Scherge (2018)")
    print("=" * 84)
    c_const = (2.0 * math.sqrt(2.0) * sp_gamma(1.25) / (math.pi * sp_gamma(1.75))) * ICE["e"]
    b_const = 2.0 * ICE["rho"] * ICE["Lf"] * ETA_W
    v_min_coeff = math.sqrt(3.0) * c_const / math.sqrt(b_const)
    res_min0 = minimize_scalar(lambda lv: mu_stefan_melt(10**lv, 5.0, 1e-4, R_p=0.0005)[0], bounds=(-1.0, 2.5), method="bounded")
    v_min_num0 = 10.0 ** res_min0.x
    mu_min_num0, h_min_num0 = mu_stefan_melt(v_min_num0, 5.0, 1e-4, R_p=0.0005)
    a_m0, a_i0 = alpha_pair_2d_eff(v_min_num0, 1e-4, R_p=0.0005)
    mu_cond0 = (a_m0 + a_i0) * 5.0 / (BPS["sigma_P"] * 1e6 * v_min_num0)
    q_c0 = (a_m0 + a_i0) * 5.0
    q_lat0 = (ICE["rho"] * ICE["Lf"] * v_min_num0 / (2.0 * 0.0005)) * (h_min_num0 * 1e-9)
    lat_share0 = q_lat0 / (q_c0 + q_lat0)
    print(f"  Ice-advective Stefan minimum (u_* = 3): v_min^(ice) = {v_min_coeff:.4f} * dT0 m/s")
    print(f"  Check at -5 C (k_m->0): v_min={v_min_num0:.4f} vs analytical {v_min_coeff*5:.4f} m/s; "
          f"mu_min/mu_cond={mu_min_num0/mu_cond0:.6f} (exact 1.500000); q_lat/q_tot={lat_share0:.6f} (exact 0.333333)")
    assert abs(v_min_num0 / (v_min_coeff * 5.0) - 1.0) < 1e-3
    assert abs(mu_min_num0 / mu_cond0 - 1.5) < 1e-3
    assert abs(lat_share0 - 1.0 / 3.0) < 1e-3

    for T0_C_s in [-5, -10]:
        for name in ["Granite (BPS26)", "AISI 304L (SS)", "Mild/Carbon steel", "Copper (OFHC)"]:
            k = MATERIALS[name]["kappa"]
            v_eta = brentq(lambda vv: solve_state_0d(vv, -T0_C_s, MATERIALS[name], exact_2d_eff=True)["eta_mPas"] - 1.79, 0.01, 100.0)
            rmin = minimize_scalar(lambda lv: mu_stefan_melt(10**lv, -T0_C_s, k, R_p=0.0005)[0], bounds=(-1.0, 2.5), method="bounded")
            vmin = 10.0 ** rmin.x
            mumin, hmin = mu_stefan_melt(vmin, -T0_C_s, k, R_p=0.0005)
            print(f"  T0={T0_C_s:3d} C | {name:<18} (k={k:5.1f}): v_eta={v_eta:5.2f} m/s, v_min(Stefan)={vmin:6.2f} m/s, mu_min={mumin:.4f}, h_min={hmin:5.1f} nm")

    print("\n  Scherge et al. (2018, Lubricants) high-speed steel-on-ice check (1-65 m/s, k=55 W/mK per Table 3, R_p=0.5 mm):")
    print("  (Obs: mu(1 m/s) ~ 0.03, 0.06, 0.09 at -6, -10, -17 C; floor ~ 0.008 at 20-55 m/s; rising at -6 C)")
    for T0_C_sc in [-6, -10, -17]:
        mat_sc = MATERIALS["Steel (Scherge18)"]
        b1, s1 = solve_state_0d(1.0, -T0_C_sc, mat_sc, exact_2d_eff=True)["mu"], mu_stefan_melt(1.0, -T0_C_sc, 55.0)[0]
        b25, s25 = solve_state_0d(25.0, -T0_C_sc, mat_sc, exact_2d_eff=True)["mu"], mu_stefan_melt(25.0, -T0_C_sc, 55.0)[0]
        b65, s65 = solve_state_0d(65.0, -T0_C_sc, mat_sc, exact_2d_eff=True)["mu"], mu_stefan_melt(65.0, -T0_C_sc, 55.0)[0]
        rmin_sc = minimize_scalar(lambda lv: mu_stefan_melt(10**lv, -T0_C_sc, 55.0)[0], bounds=(0.0, 2.5), method="bounded")
        vmin_sc = 10.0 ** rmin_sc.x
        mumin_sc, _ = mu_stefan_melt(vmin_sc, -T0_C_sc, 55.0)
        print(f"    T0={T0_C_sc:3d} C | v=1: BPS={b1:.4f}, Stf={s1:.4f} | v=25: BPS={b25:.4f}, Stf={s25:.4f} | v=65: BPS={b65:.4f}, Stf={s65:.4f} | Stf min: {mumin_sc:.4f} at {vmin_sc:.1f} m/s")

    # ------------------------------------------------------------------
    # CHECK 7: Direct Quantitative Comparison with Evans, Nye & Cheeseman (1976)
    # ------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("CHECK 7: Comparison with Evans, Nye & Cheeseman (1976, doi:10.1098/rspa.1976.0013)")
    print("=" * 84)
    print("  T0 = -11.5 C, v = 0.2 to 10 m/s (ENC76 experimental window; mild steel data in Marmo 2005 Fig. 9):")
    print("  Comparing coupled sub-melting BPS26 (Geom II, 2D-eff) vs ENC76 T=T_m conduction limit mu_ENC = (a_m+a_i)*dT0/(sigma_P*v):")
    for R_mm in [0.5, 1.0, 2.0]:
        R_test = R_mm * 1e-3
        print(f"\n  --- Contact radius R_p = {R_mm:.1f} mm ---")
        print(f"  {'Material':<18} {'v(m/s)':>6} | {'mu_BPS':>7} {'mu_ENC':>7} {'BPS/ENC':>7} | {'Lam':>6} {'theta':>6} {'T_int(C)':>8} {'s_m':>5} {'dlnmu/dlnv':>10}")
        for nm in ["Perspex (PMMA)", "Mild/Carbon steel", "Copper (OFHC)"]:
            mat = MATERIALS[nm]
            for vv in [0.2, 1.0, 5.0, 10.0]:
                st = solve_state_0d(vv, 11.5, mat, R_p=R_test, geom="II", exact_2d_eff=True)
                T_int_C = -st["dT_sub"]
                print(f"  {nm:<18} {vv:6.1f} | {st['mu']:7.4f} {st['mu_enc']:7.4f} {st['mu']/st['mu_enc']:7.3f} | "
                      f"{st['Lam']:6.1f} {st['theta']:6.4f} {T_int_C:8.3f} {st['s_slider']:5.3f} {st['dlnmu_dlnv']:+10.3f}")
                if R_mm == 0.5 and nm == "Perspex (PMMA)" and vv >= 1.0:
                    assert st["mu"] / st["mu_enc"] > 0.995 and st["s_slider"] < 0.01
                if R_mm == 0.5 and nm == "Mild/Carbon steel" and vv >= 1.0:
                    assert st["mu"] / st["mu_enc"] > 0.99
                if R_mm == 0.5 and nm == "Copper (OFHC)" and vv == 0.2:
                    assert abs(st["mu"] / st["mu_enc"] - 0.308) < 0.01 and st["theta"] > 0.65

    elapsed = time.time() - t_start
    print("\n" + "=" * 84)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
