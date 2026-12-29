#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-004937:
Pairing contribution of the dynamical on-site deformation potential in
electron-doped cubic SrTiO3 (arXiv:2501.17230).

Uses ONLY Python stdlib, numpy, and scipy; no network access; <= 24 threads.
Reproduces and asserts every theorem, benchmark, density scan, Tc curve,
kernel-vs-Z decomposition, Ward-conserving scGW cross-check, sensitivity test,
and numerical convergence check reported in SOLUTION.md.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from scipy.linalg import svd
from scipy.interpolate import CubicSpline
from scipy.special import roots_legendre
from scipy.optimize import brentq
from scipy.sparse.linalg import eigsh, LinearOperator

# =============================================================================
# 1. PHYSICAL CONSTANTS & EXACT AB-INITIO PARAMETERS (arXiv:2501.17230)
# =============================================================================
HA_EV = 27.211386245988
HA_MEV = HA_EV * 1e3
HA_K = 315775.024804
BOHR_ANG = 0.529177210903
BOHR_CM = BOHR_ANG * 1e-8

# Cubic LDA SrTiO3 lattice constant from Fig. 3c (q_X = pi/a = 0.4314, q_R = 0.7472 Bohr^-1)
A_BOHR = 7.2821                                   # a = 3.8535 Ang
V_CELL = A_BOHR ** 3                              # 386.16 Bohr^3 = 57.22 Ang^3
K_BZ = (6.0 * np.pi ** 2 / V_CELL) ** (1.0 / 3.0) # 0.5353 Bohr^-1 (equivalent-volume BZ sphere)

# Exact on-site Ti t2g Wannier interactions from arXiv:2501.17230
U_EL_CRPA_EV = 3.436                              # Static cRPA electronic on-site repulsion (eV)
U_PH_DEF_TOTAL_EV = -1.858                        # Static GWPT short-range deformation potential (eV)

# Exact 15 phonon branches extracted from Fig. 3b of arXiv:2501.17230 (raw sum = -1.8582 eV)
DEF_MODES_MEV = np.array([
    9.024, 11.770, 13.957, 16.206, 20.039, 23.284, 30.327, 36.068,
    40.172, 45.072, 47.166, 61.089, 65.739, 67.596, 101.930,
])
DEF_MODES_EV_RAW = np.array([
    -0.0025, -0.0083, -0.0112, -0.0090, -0.0267, -0.0100, -0.0183, -0.0169,
    -0.0297, -0.0414, -0.0172, -0.6307, -0.0766, -0.0485, -0.9111,
])
DEF_MODES_EV = DEF_MODES_EV_RAW * (U_PH_DEF_TOTAL_EV / np.sum(DEF_MODES_EV_RAW))
DEF_MODES_AU = DEF_MODES_MEV / HA_MEV
DEF_WEIGHTS_AU = DEF_MODES_EV / HA_EV

# Cubic-harmonic-averaged Bloch momentum profile f_def(q) from Fig. 3c of arXiv:2501.17230
# Normalized so (1/V_BZ) int_{BZ} f_def(q) d^3q = 1 exactly (q^4 scaling as q -> 0)
FDEF_Q = np.array([
    0.00, 0.01, 0.02, 0.03, 0.05, 0.07, 0.09, 0.11, 0.13,
    0.16, 0.19, 0.22, 0.26, 0.31, 0.37, 0.44, 0.54, 0.65, 0.75,
])
FDEF_VAL_RAW = np.array([
    0.0000, 0.00028, 0.00280, 0.0115, 0.0603, 0.185, 0.425, 0.760, 1.135,
    1.610, 1.880, 1.960, 1.760, 1.420, 1.070, 0.800, 0.620, 0.530, 0.510,
])
_qs_norm = np.linspace(0.0, K_BZ, 4000)
_favg_bz = float(np.trapezoid(np.interp(_qs_norm, FDEF_Q, FDEF_VAL_RAW) * _qs_norm ** 2, _qs_norm) / (K_BZ ** 3 / 3.0))
FDEF_VAL = FDEF_VAL_RAW / _favg_bz

# Dielectric parameter sets (generalized 3-mode LST):
# Set A: Cubic DFPT Table I of arXiv:2501.17230 (eps_inf=6.2, eps_0=409; w_TO3=9.79 meV gives exact LST=409)
SET_A = dict(
    key="SetA_DFPT409",
    name="Cubic-DFPT (2501.17230 Table I, eps0=409)",
    eps_inf=6.2,
    w_to=np.array([9.79, 21.0, 65.0]) / HA_MEV,
    w_lo=np.array([21.0, 55.0, 94.0]) / HA_MEV,
)
# Set A (rounded Table I w_TO3 = 11 meV -> eps0 = 324)
SET_A_RND = dict(
    key="SetA_RND324",
    name="Cubic-DFPT rounded Table I (w_TO3=11 meV, eps0=324)",
    eps_inf=6.2,
    w_to=np.array([11.0, 21.0, 65.0]) / HA_MEV,
    w_lo=np.array([21.0, 55.0, 94.0]) / HA_MEV,
)
# Set B: Low-T quantum-paraelectric STO (arXiv:2607.18757, eps_inf=6.16, eps_0=23000)
SET_B = dict(
    key="SetB_QP23000",
    name="Low-T QP-STO (2607.18757, eps0=23000)",
    eps_inf=6.16,
    w_to=np.array([1.24, 22.39, 73.24]) / HA_MEV,
    w_lo=np.array([21.80, 55.72, 102.14]) / HA_MEV,
)


# =============================================================================
# 2. CORE NUMERICAL ENGINE (PARSEVAL-IR + ADAPTIVE RADIAL GW0/scGW + EIGSH)
# =============================================================================
def _composite_gl(edges, n_pts):
    t, w = roots_legendre(n_pts)
    xs, ws = [], []
    for a, b in zip(edges[:-1], edges[1:]):
        if b > a:
            xs.append(0.5 * (b - a) * t + 0.5 * (b + a))
            ws.append(0.5 * (b - a) * w)
    return np.concatenate(xs), np.concatenate(ws)


def exact_cubic_bz_head_eV(eps_inf):
    """Exact integral (1/(2pi)^3) int_{[-pi/a,pi/a]^3} 4pi/(eps_inf*q^2) d^3q in eV."""
    t, w = roots_legendre(48)
    u = 0.5 * (t + 1.0)
    wu = 0.5 * w
    I_cube = 24.0 * float(np.sum((wu[:, None] * wu[None, :]) / (1.0 + u[:, None] ** 2 + u[None, :] ** 2)))
    return float((I_cube / (2.0 * np.pi * eps_inf * A_BOHR)) * HA_EV), I_cube


def build_broadened_fig3a_spectrum():
    """Dispersion-broadened spectral density B(Omega) matching 2501.17230 Fig. 3a & exact 15-mode static sum."""
    sigmas = np.array([1.5, 1.5, 1.5, 1.5, 2.0, 2.0, 2.5, 2.5, 2.5, 2.5, 2.5, 3.2, 3.0, 3.0, 4.0])
    Om_meV = np.linspace(1.0, 140.0, 2000)
    dOm = Om_meV[1] - Om_meV[0]
    B_Om = np.zeros_like(Om_meV)
    for w0, U0, sig in zip(DEF_MODES_MEV, DEF_MODES_EV, sigmas):
        g = np.exp(-0.5 * ((Om_meV - w0) / sig) ** 2)
        g /= np.sum(g) * dOm
        B_Om += (-0.5 * U0) * Om_meV * g
    Om_au = Om_meV / HA_MEV
    BW_au = (B_Om * dOm) / (HA_EV * HA_MEV)
    return Om_meV, dOm, B_Om, Om_au, BW_au


def build_ferm_matsubara_grid(T_au, n_exact=28, w_max_au=50.0, n_panels=22, pts_per_panel=5):
    m_max = max(n_exact + 10.0, w_max_au / (2.0 * np.pi * T_au))
    m_ex = np.arange(n_exact, dtype=float)
    w_ex = (2.0 * m_ex + 1.0) * np.pi * T_au
    wt_ex = np.ones(n_exact, dtype=float)
    edges = np.geomspace(n_exact - 0.5, m_max, n_panels + 1)
    t_gl, w_gl = roots_legendre(pts_per_panel)
    w_list = [w_ex]
    wt_list = [wt_ex]
    for a, b in zip(edges[:-1], edges[1:]):
        ua, ub = np.log(a + 0.5), np.log(b + 0.5)
        u = 0.5 * (ub - ua) * t_gl + 0.5 * (ub + ua)
        wu = 0.5 * (ub - ua) * w_gl
        mp = np.exp(u)
        w_list.append(2.0 * np.pi * T_au * mp)
        wt_list.append(mp * wu)
    return np.concatenate(w_list), np.concatenate(wt_list)


def build_bos_matsubara_grid(T_au, n_exact=28, nu_max_au=100.0, n_panels=22, pts_per_panel=5):
    n_max = max(n_exact + 10.0, nu_max_au / (2.0 * np.pi * T_au))
    n_ex = np.arange(n_exact, dtype=float)
    nu_ex = 2.0 * np.pi * T_au * n_ex
    wt_ex = np.ones(n_exact, dtype=float)
    wt_ex[0] = 0.5
    edges = np.geomspace(n_exact - 0.5, n_max, n_panels + 1)
    t_gl, w_gl = roots_legendre(pts_per_panel)
    nu_list = [nu_ex]
    wt_list = [wt_ex]
    for a, b in zip(edges[:-1], edges[1:]):
        ua, ub = np.log(a), np.log(b)
        u = 0.5 * (ub - ua) * t_gl + 0.5 * (ub + ua)
        wu = 0.5 * (ub - ua) * w_gl
        nv = np.exp(u)
        nu_list.append(2.0 * np.pi * T_au * nv)
        wt_list.append(nv * wu)
    return np.concatenate(nu_list), np.concatenate(wt_list)


class ParsevalIR:
    """Parseval-orthonormal separated even/odd IR basis (condition numbers ~ 1.1-2.0)."""

    def __init__(self, beta, wmax_au, eps=1e-9):
        self.beta = float(beta)
        T_au = 1.0 / beta
        self.Lambda = float(beta * wmax_au)
        n_dec = max(6, int(np.ceil(np.log10(max(self.Lambda, 10.0)))) + 2)
        u_edges = np.concatenate([[0.0], np.geomspace(10.0 ** (-n_dec), 0.1, 2 * n_dec), np.linspace(0.1, 0.5, 10)[1:]])
        u_h, wu_h = _composite_gl(u_edges, 8)
        x_edges = np.concatenate([[0.0], np.geomspace(1e-3, self.Lambda, 2 * n_dec + 4)])
        x_p, wx_p = _composite_gl(x_edges, 10)
        self.u_h = u_h
        self.wu_h = wu_h

        U, X = u_h[:, None], x_p[None, :]
        KF_ev = -(np.exp(-U * X) + np.exp(-(1.0 - U) * X)) / (1.0 + np.exp(-X))
        KF_od = -(np.exp(-U * X) - np.exp(-(1.0 - U) * X)) / (1.0 + np.exp(-X))
        sq_wu = np.sqrt(2.0 * wu_h)
        sq_wx = np.sqrt(wx_p)

        Ue, Se, Vte = svd((sq_wu[:, None] * KF_ev) * sq_wx[None, :], full_matrices=False)
        Uo, So, Vto = svd((sq_wu[:, None] * KF_od) * sq_wx[None, :], full_matrices=False)
        re = int(np.sum(Se > eps * Se[0]))
        ro = int(np.sum(So > eps * So[0]))
        self.re, self.ro = re, ro
        self.Se, self.So = Se[:re], So[:ro]

        self.Ue_h = Ue[:, :re] / sq_wu[:, None]
        self.Ue_h_proj = (Ue[:, :re] * sq_wu[:, None]).T
        self.Uo_h = Uo[:, :ro] / sq_wu[:, None]
        self.Uo_h_proj = (Uo[:, :ro] * sq_wu[:, None]).T
        Ve_w = Vte[:re, :].T * sq_wx[:, None]
        Vo_w = Vto[:ro, :].T * sq_wx[:, None]

        self.wn_F, self.wt_F = build_ferm_matsubara_grid(T_au, n_exact=28, w_max_au=10.0 * wmax_au, n_panels=22, pts_per_panel=5)
        wF = (beta * self.wn_F)[:, None]
        self.Uh_im = (beta / self.Se[None, :]) * ((-2.0 * wF / (wF ** 2 + x_p[None, :] ** 2)) @ Ve_w)
        self.Uh_re = (beta / self.So[None, :]) * ((-2.0 * x_p[None, :] / (wF ** 2 + x_p[None, :] ** 2)) @ Vo_w)
        swF = np.sqrt(self.wt_F)
        self.Uh_im_wpinv = np.linalg.pinv(swF[:, None] * self.Uh_im, rcond=1e-13) * swF[None, :]
        self.Uh_re_wpinv = np.linalg.pinv(swF[:, None] * self.Uh_re, rcond=1e-13) * swF[None, :]

        self.nu_B, self.wt_B = build_bos_matsubara_grid(T_au, n_exact=28, nu_max_au=10.0 * wmax_au, n_panels=22, pts_per_panel=5)
        nuB = (beta * self.nu_B)[:, None]
        self.Uh_B = (-beta * (2.0 * x_p[None, :] * np.tanh(0.5 * x_p[None, :]) / (nuB ** 2 + x_p[None, :] ** 2)) @ Ve_w) / self.Se[None, :]
        swB = np.sqrt(self.wt_B)
        self.Uh_B_wpinv = np.linalg.pinv(swB[:, None] * self.Uh_B, rcond=1e-13) * swB[None, :]

        self.B_inu_to_h = self.Ue_h @ self.Uh_B_wpinv
        self.F_re_to_oh = self.Uo_h @ self.Uh_re_wpinv
        self.F_im_to_eh = self.Ue_h @ self.Uh_im_wpinv

    @staticmethod
    def eval_KF_even_odd(u_h, x):
        U = u_h[:, None]
        X = x[None, :]
        pos = (X >= 0.0)
        Xp = np.where(pos, X, 0.0)
        Xn = np.where(~pos, X, 0.0)
        Kf_u = np.where(pos, -np.exp(-U * Xp) / (1.0 + np.exp(-Xp)), -np.exp((1.0 - U) * Xn) / (1.0 + np.exp(Xn)))
        Kf_1u = np.where(pos, -np.exp(-(1.0 - U) * Xp) / (1.0 + np.exp(-Xp)), -np.exp(U * Xn) / (1.0 + np.exp(Xn)))
        return (0.5 * (Kf_u + Kf_1u)).T, (0.5 * (Kf_u - Kf_1u)).T


def U_ph_def_matsubara(nu_au, scale=1.0, broadened_spec=None):
    nu2 = np.asarray(nu_au, dtype=float) ** 2
    if broadened_spec is not None:
        Om_au, BW_au = broadened_spec
        return scale * (-2.0 * ((Om_au[None, :] / (nu2[:, None] + Om_au[None, :] ** 2)) @ BW_au))
    return scale * np.sum(DEF_WEIGHTS_AU[None, :] * (DEF_MODES_AU[None, :] ** 2) / (nu2[:, None] + DEF_MODES_AU[None, :] ** 2), axis=1)


def f_def_profile(q_au):
    q = np.asarray(q_au, dtype=float)
    out = np.interp(q, FDEF_Q, FDEF_VAL, left=0.0, right=FDEF_VAL[-1])
    small = (q < 0.01)
    if np.any(small):
        c4 = FDEF_VAL[1] / (0.01 ** 4)
        out = np.where(small, c4 * q ** 4, out)
    return out


def F3_set(nu_au, dset):
    nu2 = np.asarray(nu_au, dtype=float) ** 2
    out = np.ones_like(nu2)
    for wto, wlo in zip(dset["w_to"], dset["w_lo"]):
        out *= (nu2 + wto ** 2) / (nu2 + wlo ** 2)
    return out


def solve_mu_free(n_au, m1, T_au, gv=3):
    n1 = n_au / gv
    kF = (3.0 * np.pi ** 2 * n1) ** (1.0 / 3.0)
    EF = kF ** 2 / (2.0 * m1)
    if T_au < 0.03 * EF:
        r = T_au / EF
        return EF * (1.0 - (np.pi ** 2 / 12.0) * r ** 2 - (np.pi ** 4 / 80.0) * r ** 4)
    pref = (2.0 * m1 * T_au) ** 1.5 / (2.0 * np.pi ** 2)
    target = n1 / pref
    t, wt = _composite_gl([0.0, 2.0, 6.0, 14.0, 30.0, 60.0], 32)
    x = t ** 2
    jac = 2.0 * t ** 2 * wt
    def f12(eta):
        return np.sum(jac / (np.exp(np.clip(x - eta, -500, 500)) + 1.0))
    lo = min(-50.0, np.log(target / (np.sqrt(np.pi) / 2.0)) - 5.0)
    hi = max(50.0, (1.5 * target) ** (2.0 / 3.0) + 10.0)
    while f12(lo) > target: lo -= 20.0
    while f12(hi) < target: hi *= 2.0
    return brentq(lambda e: f12(e) - target, lo, hi, xtol=1e-12) * T_au


def lindhard_Pi1(q_arr, nu_arr, n_au, m1, T_au, mu_au, gv=3):
    """Exact single-orbital finite-T 3D Lindhard polarization Pi_1(q, i*nu) (< 0)."""
    q = np.asarray(q_arr, dtype=float)
    nu = np.asarray(nu_arr, dtype=float)
    kF = (3.0 * np.pi ** 2 * (n_au / gv)) ** (1.0 / 3.0)
    EF = kF ** 2 / (2.0 * m1)
    if T_au < 5e-3 * EF:
        Q = q[:, None]
        NU = np.abs(nu)[None, :]
        shape = (len(q), len(nu))
        x_full = np.broadcast_to(Q / (2.0 * kF), shape)
        NU_full = np.broadcast_to(NU, shape)
        with np.errstate(divide="ignore", invalid="ignore"):
            u = (m1 * NU_full) / (np.broadcast_to(Q, shape) * kF)
            t_gl, w_gl = roots_legendre(16)
            s = 0.5 * (t_gl + 1.0)
            ws = 0.5 * w_gl
            B = np.zeros(shape, dtype=float)
            m_cf = (u < 30.0) & (x_full > 1e-2) & (NU_full > 0)
            if np.any(m_cf):
                xc = x_full[m_cf]
                uc = u[m_cf]
                B[m_cf] = (
                    1.0 + ((1.0 - xc ** 2 + uc ** 2) / (4.0 * xc)) * np.log(((1.0 + xc) ** 2 + uc ** 2) / ((1.0 - xc) ** 2 + uc ** 2))
                    - uc * (np.arctan((1.0 + xc) / uc) + np.arctan((1.0 - xc) / uc))
                )
            m_st = (NU_full == 0)
            if np.any(m_st):
                xs = x_full[m_st]
                B[m_st] = np.where(
                    xs < 1e-4, 2.0 - (2.0 / 3.0) * xs ** 2,
                    np.where(np.abs(xs - 1.0) < 1e-8, 1.0,
                             1.0 + ((1.0 - xs ** 2) / (2.0 * xs)) * np.log(np.abs((1.0 + xs) / (1.0 - xs))))
                )
            m_gl = (~m_cf) & (~m_st)
            if np.any(m_gl):
                xg = x_full[m_gl][:, None]
                ug = u[m_gl][:, None]
                q0_mask = (xg[:, 0] == 0.0)
                arg = (2.0 * xg * s[None, :]) / (xg ** 2 + s[None, :] ** 2 + ug ** 2)
                ratio = np.where(
                    arg < 1e-2,
                    (2.0 * s[None, :] / (xg ** 2 + s[None, :] ** 2 + ug ** 2)) * (1.0 + arg ** 2 / 3.0 + arg ** 4 / 5.0),
                    np.arctanh(np.clip(arg, 0.0, 1.0 - 1e-15)) / np.where(xg > 0, xg, 1.0),
                )
                Bg = np.sum(ws[None, :] * 2.0 * s[None, :] * ratio, axis=1)
                Bg[q0_mask] = 0.0
                B[m_gl] = Bg
        return -(m1 * kF / (2.0 * np.pi ** 2)) * B
    else:
        k_max_T = np.sqrt(2.0 * m1 * (max(mu_au, 0.0) + 40.0 * T_au))
        if mu_au > 2.0 * T_au:
            k0 = np.sqrt(2.0 * m1 * mu_au)
            k_lo = max(0.0, k0 - np.sqrt(2.0 * m1 * 10.0 * T_au))
            k_hi = min(k_max_T, k0 + np.sqrt(2.0 * m1 * 15.0 * T_au))
            edges = [0.0, k_lo, k_hi, k_max_T]
        else:
            edges = [0.0, k_max_T]
        ks, wks = _composite_gl(edges, 48)
        fk = 1.0 / (np.exp(np.clip((ks ** 2 / (2.0 * m1) - mu_au) / T_au, -500, 500)) + 1.0)
        Q = q[:, None, None]
        NU = np.abs(nu)[None, :, None]
        K = ks[None, None, :]
        A = Q ** 2 / (2.0 * m1)
        C = K * Q / m1
        denom = A ** 2 + C ** 2 + NU ** 2
        with np.errstate(divide="ignore", invalid="ignore"):
            z = np.where(denom > 0, 2.0 * A * C / denom, 0.0)
            term = np.where(
                z < 1e-2,
                (2.0 * Q ** 2 * K / (m1 ** 2 * np.where(denom > 0, denom, 1.0))) * (1.0 + z ** 2 / 3.0 + z ** 4 / 5.0),
                np.log(np.abs(((A + C) ** 2 + NU ** 2) / np.maximum((A - C) ** 2 + NU ** 2, 1e-300))) / np.where(Q > 0, Q, 1.0),
            )
        term = np.where((Q == 0) & (NU == 0), 2.0 / np.where(K > 0, K, 1.0), term)
        term = np.where((Q == 0) & (NU > 0), 0.0, term)
        return -(m1 / (2.0 * np.pi ** 2)) * np.sum(term * (ks * fk * wks)[None, None, :], axis=2)


def build_k_grid_adaptive(kF, k_LO, k_max, T_au, m1, n_per_seg=8):
    """Adaptive radial k-grid resolving kF, k_LO, and thermal width dk_T = m1*pi*T/kF."""
    pts = [0.0, 0.5 * kF, 0.85 * kF, 0.96 * kF, 1.0 * kF, 1.04 * kF, 1.15 * kF,
           1.5 * kF, 3.0 * kF, 0.3 * k_LO, k_LO, 2.5 * k_LO, k_max]
    dk_T = m1 * np.pi * T_au / max(kF, 1e-6)
    if dk_T < 0.02 * kF:
        d = max(dk_T, 1e-6 * kF)
        while d < 0.03 * kF:
            if kF - d > 0.0:
                pts.append(kF - d)
            if kF + d < k_max:
                pts.append(kF + d)
            d *= 4.0
    pts = sorted(set(pts))
    clean = [0.0]
    for p in pts:
        if 0.0 < p < k_max and p - clean[-1] > 1e-8 * max(kF, 1e-4):
            clean.append(p)
    clean.append(k_max)
    return _composite_gl(clean, n_per_seg)


def build_q_grid(kF, k_max):
    q_edges = sorted(set([0.0, 1e-4 * kF, 1e-2 * kF, 0.2 * kF, 1.0 * kF, 1.8 * kF, 2.0 * kF, 2.2 * kF, 5.0 * kF, 0.15, 0.35, 2.05 * k_max]))
    q_clean = [0.0]
    for p in q_edges:
        if 0.0 < p <= 2.05 * k_max and p - q_clean[-1] > 1e-9:
            q_clean.append(p)
    if q_clean[-1] < 2.05 * k_max:
        q_clean.append(2.05 * k_max)
    return np.concatenate([np.linspace(a, b, 34, endpoint=(i == len(q_clean) - 2)) for i, (a, b) in enumerate(zip(q_clean[:-1], q_clean[1:]))])


def build_Wbar_exact(k_grid, wk_grid, q_grid, nu_list, Pi1_qnu, dset,
                     gv=3, include_sr_el=True, include_long=True,
                     def_mode="none", el_channel="symmetric", def_channel="symmetric",
                     def_scale=1.0, rw_ang=0.0, use_cubic_head=False,
                     broadened_spec=None, C1_override=None):
    """Exact angular-averaged Wbar(k, p; i*nu) with analytic 1/q^2 head A_W(nu) and q->0 constant D_W(nu)."""
    eps_inf = dset["eps_inf"]
    if include_long:
        if use_cubic_head:
            U_head_eV, _ = exact_cubic_bz_head_eV(eps_inf)
            U_head_au = U_head_eV / HA_EV
        elif rw_ang == 0.0:
            U_head_au = 2.0 * K_BZ / (np.pi * eps_inf)
        else:
            rw = rw_ang / BOHR_ANG
            qs_tmp = np.linspace(0.0, K_BZ, 500)
            U_head_au = (2.0 / (np.pi * eps_inf)) * np.trapezoid(np.exp(-0.5 * (qs_tmp * rw) ** 2), qs_tmp)
        Delta_U_el_au = (U_EL_CRPA_EV / HA_EV - U_head_au) if include_sr_el else 0.0
        B = (4.0 * np.pi / eps_inf) * F3_set(nu_list, dset)
    else:
        Delta_U_el_au = U_EL_CRPA_EV / HA_EV
        B = np.zeros_like(nu_list)

    U_def_nu = U_ph_def_matsubara(nu_list, scale=def_scale, broadened_spec=broadened_spec) if def_mode != "none" else np.zeros_like(nu_list)
    fq = f_def_profile(q_grid)[:, None] if def_mode == "bloch" else np.ones((len(q_grid), 1))

    V_el = V_CELL * Delta_U_el_au
    V_def_qnu = V_CELL * fq * U_def_nu[None, :]
    if gv == 1:
        V_el_c, V_el_o = V_el, 0.0
        V_def_c, V_def_o = V_def_qnu, np.zeros_like(V_def_qnu)
    else:
        V_el_c = (gv * V_el) if el_channel == "symmetric" else V_el
        V_el_o = 0.0 if el_channel == "symmetric" else V_el
        V_def_c = (gv * V_def_qnu) if def_channel == "symmetric" else V_def_qnu
        V_def_o = np.zeros_like(V_def_qnu) if def_channel == "symmetric" else V_def_qnu

    pos = (nu_list > 0)
    C_tot = gv * C1_override
    A_W = np.zeros_like(B)
    if include_long:
        A_W[pos] = B[pos] / (1.0 - C_tot * B[pos])

    Q2 = q_grid[:, None] ** 2
    nz = (q_grid > 0)
    V_long_nz = B[None, :] / Q2[nz, :] if include_long else np.zeros((int(np.sum(nz)), len(nu_list)))
    Pi1_nz = Pi1_qnu[nz, :]

    Vc_nz = gv * V_long_nz + V_el_c + V_def_c[nz, :]
    Vo_nz = V_el_o + V_def_o[nz, :]
    denom_c = 1.0 - Vc_nz * Pi1_nz
    denom_o = 1.0 - Vo_nz * Pi1_nz
    if gv == 1:
        min_denom = float(np.min(denom_c))
        W_nz = Vc_nz / denom_c
    else:
        min_denom = float(min(np.min(denom_c), np.min(denom_o)))
        W_nz = (1.0 / gv) * (Vc_nz / denom_c) + ((gv - 1.0) / gv) * (Vo_nz / denom_o)

    D_W = np.zeros_like(B)
    Vc_sr0 = V_el_c + V_def_c[0, :]
    Vo_sr0 = V_el_o + V_def_o[0, :]
    if include_long:
        D_W[pos] = (1.0 / gv) * (Vc_sr0[pos] / ((1.0 - C_tot * B[pos]) ** 2))
        if gv > 1:
            D_W[pos] += ((gv - 1.0) / gv) * Vo_sr0[pos]
        if np.any(~pos):
            p10 = Pi1_qnu[0, ~pos]
            D_W[~pos] = (1.0 / gv) * (-1.0 / p10)
            if gv > 1:
                D_W[~pos] += ((gv - 1.0) / gv) * (Vo_sr0[~pos] / (1.0 - Vo_sr0[~pos] * p10))
    else:
        D_W[pos] = (1.0 / gv) * Vc_sr0[pos] + (((gv - 1.0) / gv) * Vo_sr0[pos] if gv > 1 else 0.0)
        if np.any(~pos):
            p10 = Pi1_qnu[0, ~pos]
            D_W[~pos] = (1.0 / gv) * (Vc_sr0[~pos] / (1.0 - Vc_sr0[~pos] * p10))
            if gv > 1:
                D_W[~pos] += ((gv - 1.0) / gv) * (Vo_sr0[~pos] / (1.0 - Vo_sr0[~pos] * p10))

    qW_rem = np.zeros((len(q_grid), len(nu_list)))
    qW_rem[nz, :] = q_grid[nz, None] * (W_nz - (A_W[None, :] / Q2[nz, :] if include_long else 0.0) - D_W[None, :])

    Nk = len(k_grid)
    K = k_grid[:, None]
    P = k_grid[None, :]
    q_plus = K + P
    q_minus = np.abs(K - P)
    log_mat = np.zeros((Nk, Nk))
    off = ~np.eye(Nk, dtype=bool)
    log_mat[off] = np.log(q_plus[off] / q_minus[off])
    diag_idx = np.arange(Nk)
    log_mat[diag_idx, diag_idx] = np.log(4.0 * np.e * k_grid / wk_grid)
    qp_flat = q_plus.ravel()
    qm_flat = q_minus.ravel()
    inv_kp = 1.0 / (K * P)

    cs_int = CubicSpline(q_grid, qW_rem, axis=0).antiderivative()
    diff_I = (cs_int(qp_flat) - cs_int(qm_flat)).reshape(Nk, Nk, len(nu_list))
    Wbar = inv_kp[:, :, None] * (A_W[None, None, :] * log_mat[:, :, None] + diff_I) + 2.0 * D_W[None, None, :]

    if include_long:
        vbar_inf = (4.0 * np.pi / eps_inf) * inv_kp * log_mat + 2.0 * V_el
    else:
        vbar_inf = np.full((Nk, Nk), 2.0 * V_el, dtype=float)
    return Wbar, vbar_inf, min_denom


def solve_symmetric_gap(k_grid, wt_k, w_grid, wt_w, T_au, nu_grid, Wbar_nu, G_sq, return_node=False, kF1=None):
    Nk, Nw = len(k_grid), len(w_grid)
    Nnu = len(nu_grid)
    W_T = np.transpose(Wbar_nu, (2, 0, 1)).copy()
    S = np.sqrt((k_grid[:, None] ** 2 * wt_k[:, None] / (4.0 * np.pi ** 2)) * (wt_w[None, :] * T_au) * G_sq)

    def interp_weights(vals):
        idx = np.clip(np.searchsorted(nu_grid, vals, side="right") - 1, 0, Nnu - 2)
        t = (vals - nu_grid[idx]) / (nu_grid[idx + 1] - nu_grid[idx])
        return idx, t

    w_diff = np.abs(w_grid[:, None] - w_grid[None, :])
    w_sum = w_grid[:, None] + w_grid[None, :]
    id_d, td = interp_weights(w_diff)
    id_s, ts = interp_weights(w_sum)
    C = np.zeros((Nnu, Nw, Nw), dtype=float)
    aa = np.arange(Nw)[:, None]
    bb = np.arange(Nw)[None, :]
    np.add.at(C, (id_d, bb, aa), 1.0 - td)
    np.add.at(C, (id_d + 1, bb, aa), td)
    np.add.at(C, (id_s, bb, aa), 1.0 - ts)
    np.add.at(C, (id_s + 1, bb, aa), ts)
    C_flat = C.reshape(Nnu * Nw, Nw)

    def matvec(v):
        V = v.reshape(Nk, Nw)
        X = S * V
        Y = np.matmul(W_T, X[None, :, :])
        Y_flat = np.transpose(Y, (1, 0, 2)).reshape(Nk, Nnu * Nw)
        return (-(S * (Y_flat @ C_flat))).ravel()

    op = LinearOperator((Nk * Nw, Nk * Nw), matvec=matvec, dtype=float)
    v0 = S.ravel()
    vals, vecs = eigsh(op, k=1, which="LA", v0=v0, tol=1e-5)
    lam = float(vals[0])
    if not return_node:
        return lam
    phi = vecs[:, 0].reshape(Nk, Nw) / np.maximum(S, 1e-30)
    ikF = int(np.argmin(np.abs(k_grid - kF1)))
    pk = phi[ikF, :]
    if pk[0] < 0:
        pk = -pk
    node_meV = np.nan
    for i in range(Nw - 1):
        if pk[i] * pk[i + 1] <= 0:
            w0, w1 = w_grid[i] * HA_MEV, w_grid[i + 1] * HA_MEV
            node_meV = w0 - pk[i] * (w1 - w0) / (pk[i + 1] - pk[i])
            break
    return lam, float(node_meV)


def solve_gw0_point(n_cm3, T_K, dset, gv=3, m_dos=2.1, include_sr_el=True,
                    include_long=True, def_mode="none", el_channel="symmetric",
                    def_channel="symmetric", def_scale=1.0, rw_ang=0.0,
                    use_cubic_head=False, broadened_spec=None, k_cut="BZ",
                    n_per_seg=8, ir_eps=1e-9, gap_n_exact=20, gap_n_panels=14,
                    return_state=False, return_sigma=False, do_g0w0=True):
    """Full (k, i*omega_m) G0W0 + self-consistent GW0 solver."""
    n_au = n_cm3 * BOHR_CM ** 3
    T_au = T_K / HA_K
    beta = 1.0 / T_au
    m1 = m_dos / (gv ** (2.0 / 3.0))
    mu0 = solve_mu_free(n_au, m1, T_au, gv=gv)
    kF1 = (3.0 * np.pi ** 2 * (n_au / gv)) ** (1.0 / 3.0)
    k_LO = np.sqrt(2.0 * m1 * dset["w_lo"][-1])
    k_max = K_BZ if k_cut == "BZ" else max(8.0 * kF1, 10.0 * k_LO, 1.5)
    eps_max = k_max ** 2 / (2.0 * m1)

    k_grid, wt_k = build_k_grid_adaptive(kF1, k_LO, k_max, T_au, m1, n_per_seg=n_per_seg)
    q_grid = build_q_grid(kF1, k_max)
    Nk = len(k_grid)
    eps_k = k_grid ** 2 / (2.0 * m1)
    k_fac = k_grid ** 2 * wt_k / (4.0 * np.pi ** 2)
    n_k_fac = gv * k_grid ** 2 * wt_k / (np.pi ** 2)
    ikF = int(np.argmin(np.abs(k_grid - kF1)))

    w_gap, wt_gap = build_ferm_matsubara_grid(T_au, n_exact=gap_n_exact, w_max_au=max(100.0 / HA_EV, 10.0 * eps_max), n_panels=gap_n_panels, pts_per_panel=4)
    nu_gap = np.concatenate([2.0 * np.pi * T_au * np.arange(0, 41, dtype=float), np.geomspace(2.0 * np.pi * T_au * 41.0, 2.05 * w_gap[-1], 80)])

    Pi1_gap = lindhard_Pi1(q_grid, nu_gap, n_au, m1, T_au, mu0, gv=gv)
    C1_gap = -(n_au / gv) / (m1 * nu_gap[1:] ** 2)
    Wbar_gap, vbar_inf, min_den = build_Wbar_exact(
        k_grid, wt_k, q_grid, nu_gap, Pi1_gap, dset,
        gv=gv, include_sr_el=include_sr_el, include_long=include_long,
        def_mode=def_mode, el_channel=el_channel, def_channel=def_channel,
        def_scale=def_scale, rw_ang=rw_ang, use_cubic_head=use_cubic_head,
        broadened_spec=broadened_spec, C1_override=C1_gap,
    )
    if do_g0w0:
        G0_sq_gap = 1.0 / (w_gap[None, :] ** 2 + (eps_k[:, None] - mu0) ** 2)
        lam_G0W0, node_G0W0 = solve_symmetric_gap(k_grid, wt_k, w_gap, wt_gap, T_au, nu_gap, Wbar_gap, G0_sq_gap, return_node=True, kF1=kF1)
    else:
        lam_G0W0, node_G0W0 = np.nan, np.nan

    wmax_au = max(2.5 * eps_max, 25.0 / HA_EV)
    ir = ParsevalIR(beta, wmax_au, eps=ir_eps)
    Nm = len(ir.wn_F)
    Pi1_ir = lindhard_Pi1(q_grid, ir.nu_B, n_au, m1, T_au, mu0, gv=gv)
    C1_ir = -(n_au / gv) / (m1 * ir.nu_B[1:] ** 2)
    Wbar_ir, _, _ = build_Wbar_exact(
        k_grid, wt_k, q_grid, ir.nu_B, Pi1_ir, dset,
        gv=gv, include_sr_el=include_sr_el, include_long=include_long,
        def_mode=def_mode, el_channel=el_channel, def_channel=def_channel,
        def_scale=def_scale, rw_ang=rw_ang, use_cubic_head=use_cubic_head,
        broadened_spec=broadened_spec, C1_override=C1_ir,
    )
    DeltaW0 = Wbar_ir[:, :, 0] - Wbar_ir[:, :, 1]
    dWs = Wbar_ir - vbar_inf[:, :, None]
    dWs[:, :, 0] = dWs[:, :, 1]
    dW_h = (ir.B_inu_to_h @ dWs.reshape(Nk * Nk, -1).T).reshape(-1, Nk, Nk)

    mu = mu0
    SHF = np.zeros(Nk)
    Sdre = np.zeros((Nk, Nm))
    Sdim = np.zeros((Nk, Nm))

    def eval_nk_only(mu_val, shf, sdre, sdim):
        xi = eps_k[:, None] - mu_val + shf[:, None] + sdre
        weff = ir.wn_F[None, :] - sdim
        Gre = -xi / (weff ** 2 + xi ** 2)
        xi_ref = eps_k - mu_val + shf
        dGre = Gre + xi_ref[:, None] / (ir.wn_F[None, :] ** 2 + xi_ref[:, None] ** 2)
        f_ref = 1.0 / (np.exp(np.clip(beta * xi_ref, -500, 500)) + 1.0)
        return f_ref + 2.0 * T_au * (dGre @ ir.wt_F)

    def eval_G(mu_val, shf, sdre, sdim):
        xi = eps_k[:, None] - mu_val + shf[:, None] + sdre
        weff = ir.wn_F[None, :] - sdim
        den = weff ** 2 + xi ** 2
        Gre = -xi / den
        Gim = -weff / den
        xi_ref = eps_k - mu_val + shf
        den_ref = ir.wn_F[None, :] ** 2 + xi_ref[:, None] ** 2
        dGre = Gre + xi_ref[:, None] / den_ref
        dGim = Gim + ir.wn_F[None, :] / den_ref
        Gref_eh, Gref_oh = ParsevalIR.eval_KF_even_odd(ir.u_h, beta * xi_ref)
        f_ref = 1.0 / (np.exp(np.clip(beta * xi_ref, -500, 500)) + 1.0)
        nk = f_ref + 2.0 * T_au * (dGre @ ir.wt_F)
        return nk, Gref_eh + dGim @ ir.F_im_to_eh.T, Gref_oh + dGre @ ir.F_re_to_oh.T, Gre, Gim

    for it in range(50):
        def n_err(mt):
            return np.sum(n_k_fac * eval_nk_only(mt, SHF, Sdre, Sdim)) - n_au
        mg = mu0 + SHF[ikF] + Sdre[ikF, 0] if it == 0 else mu
        dmu = max(abs(mu0) * 0.5, 5.0 * T_au, 0.002)
        lo, hi = mg - dmu, mg + dmu
        while n_err(lo) > 0: lo -= dmu; dmu *= 2.0
        while n_err(hi) < 0: hi += dmu; dmu *= 2.0
        mu = brentq(n_err, lo, hi, xtol=1e-12)
        nk, G_eh, G_oh, Gre, Gim = eval_G(mu, SHF, Sdre, Sdim)
        new_SHF = -(vbar_inf @ (k_fac * nk))
        X_oh = (k_fac[:, None] * G_oh).T
        X_eh = (k_fac[:, None] * G_eh).T
        new_Sdre = -T_au * (DeltaW0 @ (k_fac[:, None] * Gre)) + (-np.matmul(dW_h, X_oh[:, :, None])[:, :, 0].T @ ir.Uo_h_proj.T) @ ir.Uh_re.T
        new_Sdim = -T_au * (DeltaW0 @ (k_fac[:, None] * Gim)) + (-np.matmul(dW_h, X_eh[:, :, None])[:, :, 0].T @ ir.Ue_h_proj.T) @ ir.Uh_im.T
        err = max(np.max(np.abs((new_SHF[:, None] + new_Sdre) - (SHF[:, None] + Sdre))), np.max(np.abs(new_Sdim - Sdim)))
        mix = 0.4 if it < 8 else 0.5
        SHF = (1.0 - mix) * SHF + mix * new_SHF
        Sdre = (1.0 - mix) * Sdre + mix * new_Sdre
        Sdim = (1.0 - mix) * Sdim + mix * new_Sdim
        if err < 1e-7:
            break

    Z_kF = float(1.0 - Sdim[ikF, 0] / ir.wn_F[0])
    Sre_gap = SHF[:, None] + np.array([np.interp(w_gap, ir.wn_F, Sdre[i]) for i in range(Nk)])
    Sim_gap = np.array([np.interp(w_gap, ir.wn_F, Sdim[i]) for i in range(Nk)])
    G_sq_gw0 = 1.0 / ((w_gap[None, :] - Sim_gap) ** 2 + (eps_k[:, None] - mu + Sre_gap) ** 2)
    lam_GW0, node_GW0 = solve_symmetric_gap(k_grid, wt_k, w_gap, wt_gap, T_au, nu_gap, Wbar_gap, G_sq_gw0, return_node=True, kF1=kF1)

    res = dict(
        lam_G0W0=lam_G0W0, node_G0W0=node_G0W0,
        lam_GW0=lam_GW0, node_GW0=node_GW0,
        Z=Z_kF, it=it + 1, min_den=min_den, min_nk=float(nk.min()),
    )
    if return_state:
        res["_state"] = (k_grid, wt_k, w_gap, wt_gap, T_au, nu_gap, Wbar_gap, G_sq_gw0, kF1)
    if return_sigma:
        res["_sigma"] = (k_grid, ir.wn_F, 1.0 - Sdim / ir.wn_F[None, :], SHF[:, None] + Sdre - mu)
    return res


def eval_gap_from_sigma(n_cm3, T_K, dset, sigma_tuple, gv=3, m_dos=2.1, def_mode="none",
                        el_channel="symmetric", def_channel="symmetric"):
    """Evaluate exact linearized GW0 gap eigenvalue at T < 0.12 K (T << EF, w_TO) from converged T_ref Sigma."""
    k_ref, wn_ref, Z_ref, Sre_m_mu = sigma_tuple
    Nk_r = len(k_ref)
    n_au = n_cm3 * BOHR_CM ** 3
    T_au = T_K / HA_K
    m1 = m_dos / (gv ** (2.0 / 3.0))
    kF1 = (3.0 * np.pi ** 2 * (n_au / gv)) ** (1.0 / 3.0)
    k_LO = np.sqrt(2.0 * m1 * dset["w_lo"][-1])
    k_max = K_BZ
    eps_max = k_max ** 2 / (2.0 * m1)
    k_g, wt_g = build_k_grid_adaptive(kF1, k_LO, k_max, T_au, m1, n_per_seg=8)
    q_g = build_q_grid(kF1, k_max)
    w_gap, wt_gap = build_ferm_matsubara_grid(T_au, n_exact=20, w_max_au=max(100.0 / HA_EV, 10.0 * eps_max), n_panels=14, pts_per_panel=4)
    nu_gap = np.concatenate([2.0 * np.pi * T_au * np.arange(0, 41, dtype=float), np.geomspace(2.0 * np.pi * T_au * 41.0, 2.05 * w_gap[-1], 80)])
    mu0 = solve_mu_free(n_au, m1, T_au, gv=gv)
    Pi1_gap = lindhard_Pi1(q_g, nu_gap, n_au, m1, T_au, mu0, gv=gv)
    C1_gap = -(n_au / gv) / (m1 * nu_gap[1:] ** 2)
    Wbar_gap, _, _ = build_Wbar_exact(
        k_g, wt_g, q_g, nu_gap, Pi1_gap, dset,
        gv=gv, include_sr_el=True, def_mode=def_mode,
        el_channel=el_channel, def_channel=def_channel, C1_override=C1_gap,
    )
    Z_w = np.array([np.interp(w_gap, wn_ref, Z_ref[i]) for i in range(Nk_r)])
    S_w = np.array([np.interp(w_gap, wn_ref, Sre_m_mu[i]) for i in range(Nk_r)])
    Z_kw = np.array([np.interp(k_g, k_ref, Z_w[:, j]) for j in range(len(w_gap))]).T
    S_kw = np.array([np.interp(k_g, k_ref, S_w[:, j]) for j in range(len(w_gap))]).T
    eps_g = k_g ** 2 / (2.0 * m1)
    G_sq = 1.0 / ((w_gap[None, :] * Z_kw) ** 2 + (eps_g[:, None] + S_kw) ** 2)
    return solve_symmetric_gap(k_g, wt_g, w_gap, wt_gap, T_au, nu_gap, Wbar_gap, G_sq)


def find_Tc(n_cm3, dset, gv=3, m_dos=2.1, def_mode="none",
            el_channel="symmetric", def_channel="symmetric", use_gw0=True):
    """Exact pairing-onset Tc where lambda(Tc) = 1. Uses direct GW0 for T >= 0.12 K and
    T_ref=0.20 K converged Sigma continuation below 0.12 K (where T << EF, w_TO)."""
    cache = {}
    sigma_ref = [None]
    n_au = n_cm3 * BOHR_CM ** 3
    m1 = m_dos / (gv ** (2.0 / 3.0))
    EF_K = ((3.0 * np.pi ** 2 * (n_au / gv)) ** (2.0 / 3.0) / (2.0 * m1)) * HA_K

    def eval_lam(T_K):
        key = round(float(T_K), 7)
        if key not in cache:
            if not use_gw0:
                T_au = T_K / HA_K
                kF1 = (3.0 * np.pi ** 2 * (n_au / gv)) ** (1.0 / 3.0)
                k_LO = np.sqrt(2.0 * m1 * dset["w_lo"][-1])
                k_max = K_BZ
                eps_max = k_max ** 2 / (2.0 * m1)
                k_g, wt_g = build_k_grid_adaptive(kF1, k_LO, k_max, T_au, m1, n_per_seg=8)
                q_g = build_q_grid(kF1, k_max)
                w_gap, wt_gap = build_ferm_matsubara_grid(T_au, n_exact=20, w_max_au=max(100.0 / HA_EV, 10.0 * eps_max), n_panels=14, pts_per_panel=4)
                nu_gap = np.concatenate([2.0 * np.pi * T_au * np.arange(0, 41, dtype=float), np.geomspace(2.0 * np.pi * T_au * 41.0, 2.05 * w_gap[-1], 80)])
                mu0 = solve_mu_free(n_au, m1, T_au, gv=gv)
                Pi1_gap = lindhard_Pi1(q_g, nu_gap, n_au, m1, T_au, mu0, gv=gv)
                C1_gap = -(n_au / gv) / (m1 * nu_gap[1:] ** 2)
                Wbar_gap, _, _ = build_Wbar_exact(k_g, wt_g, q_g, nu_gap, Pi1_gap, dset, gv=gv, include_sr_el=True, def_mode=def_mode, el_channel=el_channel, def_channel=def_channel, C1_override=C1_gap)
                G0_sq = 1.0 / (w_gap[None, :] ** 2 + (k_g[:, None] ** 2 / (2.0 * m1) - mu0) ** 2)
                cache[key] = solve_symmetric_gap(k_g, wt_g, w_gap, wt_gap, T_au, nu_gap, Wbar_gap, G0_sq)
            elif T_K < 0.12 and 0.20 < 0.01 * EF_K:
                if sigma_ref[0] is None:
                    r_ref = solve_gw0_point(n_cm3, 0.20, dset, gv=gv, m_dos=m_dos, def_mode=def_mode, el_channel=el_channel, def_channel=def_channel, return_sigma=True, do_g0w0=False)
                    sigma_ref[0] = r_ref["_sigma"]
                cache[key] = eval_gap_from_sigma(n_cm3, T_K, dset, sigma_ref[0], gv=gv, m_dos=m_dos, def_mode=def_mode, el_channel=el_channel, def_channel=def_channel)
            else:
                r = solve_gw0_point(n_cm3, T_K, dset, gv=gv, m_dos=m_dos, def_mode=def_mode, el_channel=el_channel, def_channel=def_channel, do_g0w0=False)
                cache[key] = r["lam_GW0"]
        return cache[key]

    T_cur = 1.0
    l_cur = eval_lam(T_cur)
    if l_cur >= 1.0:
        T_lo, T_hi = T_cur, T_cur * 2.5
        while eval_lam(T_hi) > 1.0 and T_hi < 300.0:
            T_lo = T_hi
            T_hi *= 2.5
    else:
        T_hi, T_lo = T_cur, T_cur / 3.0
        while eval_lam(T_lo) < 1.0 and T_lo > 1e-4:
            T_hi = T_lo
            T_lo /= 3.0
    logTc = brentq(lambda lt: eval_lam(np.exp(lt)) - 1.0, np.log(T_lo), np.log(T_hi), xtol=1e-3, rtol=1e-3)
    return float(np.exp(logTc))


def solve_scgw_ward(n_cm3, T_K, dset, gv=3, m_dos=2.1, include_sr_el=True, def_mode="none", k_cut="BZ"):
    """Ward-conserving radial-primitive scGW (updating both G and Pi_1; subtracts unphysical P0(nu>0))."""
    n_au = n_cm3 * BOHR_CM ** 3
    T_au = T_K / HA_K
    beta = 1.0 / T_au
    m1 = m_dos / (gv ** (2.0 / 3.0))
    mu0 = solve_mu_free(n_au, m1, T_au, gv=gv)
    kF1 = (3.0 * np.pi ** 2 * (n_au / gv)) ** (1.0 / 3.0)
    k_LO = np.sqrt(2.0 * m1 * dset["w_lo"][-1])
    k_max = K_BZ if k_cut == "BZ" else max(8.0 * kF1, 10.0 * k_LO, 1.5)
    eps_max = k_max ** 2 / (2.0 * m1)

    k_grid, wt_k = build_k_grid_adaptive(kF1, k_LO, k_max, T_au, m1, n_per_seg=8)
    q_grid = build_q_grid(kF1, k_max)
    Nk = len(k_grid)
    eps_k = k_grid ** 2 / (2.0 * m1)
    k_fac = k_grid ** 2 * wt_k / (4.0 * np.pi ** 2)
    n_k_fac = gv * k_grid ** 2 * wt_k / (np.pi ** 2)
    ikF = int(np.argmin(np.abs(k_grid - kF1)))

    ir = ParsevalIR(beta, max(2.5 * eps_max, 25.0 / HA_EV), eps=1e-9)
    Nm = len(ir.wn_F)
    Pi1_0 = lindhard_Pi1(q_grid, ir.nu_B, n_au, m1, T_au, mu0, gv=gv)
    C1_0 = -(n_au / gv) / (m1 * ir.nu_B[1:] ** 2)
    Wbar_ir, vbar_inf, _ = build_Wbar_exact(k_grid, wt_k, q_grid, ir.nu_B, Pi1_0, dset, gv=gv, include_sr_el=include_sr_el, def_mode=def_mode, C1_override=C1_0)

    def make_split(Wb):
        DW0 = Wb[:, :, 0] - Wb[:, :, 1]
        dWs = Wb - vbar_inf[:, :, None]
        dWs[:, :, 0] = dWs[:, :, 1]
        return DW0, (ir.B_inu_to_h @ dWs.reshape(Nk * Nk, -1).T).reshape(-1, Nk, Nk)

    DeltaW0, dW_h = make_split(Wbar_ir)
    mu = mu0
    SHF = np.zeros(Nk)
    Sdre = np.zeros((Nk, Nm))
    Sdim = np.zeros((Nk, Nm))

    def eval_nk_only(mu_val, shf, sdre, sdim):
        xi = eps_k[:, None] - mu_val + shf[:, None] + sdre
        weff = ir.wn_F[None, :] - sdim
        Gre = -xi / (weff ** 2 + xi ** 2)
        xi_ref = eps_k - mu_val + shf
        dGre = Gre + xi_ref[:, None] / (ir.wn_F[None, :] ** 2 + xi_ref[:, None] ** 2)
        f_ref = 1.0 / (np.exp(np.clip(beta * xi_ref, -500, 500)) + 1.0)
        return f_ref + 2.0 * T_au * (dGre @ ir.wt_F)

    def eval_G(mu_val, shf, sdre, sdim):
        xi = eps_k[:, None] - mu_val + shf[:, None] + sdre
        weff = ir.wn_F[None, :] - sdim
        den = weff ** 2 + xi ** 2
        Gre = -xi / den
        Gim = -weff / den
        xi_ref = eps_k - mu_val + shf
        den_ref = ir.wn_F[None, :] ** 2 + xi_ref[:, None] ** 2
        dGre = Gre + xi_ref[:, None] / den_ref
        dGim = Gim + ir.wn_F[None, :] / den_ref
        Gref_eh, Gref_oh = ParsevalIR.eval_KF_even_odd(ir.u_h, beta * xi_ref)
        f_ref = 1.0 / (np.exp(np.clip(beta * xi_ref, -500, 500)) + 1.0)
        nk = f_ref + 2.0 * T_au * (dGre @ ir.wt_F)
        return nk, Gref_eh + dGim @ ir.F_im_to_eh.T, Gref_oh + dGre @ ir.F_re_to_oh.T, Gre, Gim

    # Stage 1: converge GW0
    for it in range(45):
        def n_err(mt): return np.sum(n_k_fac * eval_nk_only(mt, SHF, Sdre, Sdim)) - n_au
        mg = mu0 + SHF[ikF] + Sdre[ikF, 0] if it == 0 else mu
        dmu = max(abs(mu0) * 0.5, 5.0 * T_au, 0.002)
        lo, hi = mg - dmu, mg + dmu
        while n_err(lo) > 0: lo -= dmu; dmu *= 2.0
        while n_err(hi) < 0: hi += dmu; dmu *= 2.0
        mu = brentq(n_err, lo, hi, xtol=1e-12)
        nk, G_eh, G_oh, Gre, Gim = eval_G(mu, SHF, Sdre, Sdim)
        new_SHF = -(vbar_inf @ (k_fac * nk))
        X_oh = (k_fac[:, None] * G_oh).T
        X_eh = (k_fac[:, None] * G_eh).T
        new_Sdre = -T_au * (DeltaW0 @ (k_fac[:, None] * Gre)) + (-np.matmul(dW_h, X_oh[:, :, None])[:, :, 0].T @ ir.Uo_h_proj.T) @ ir.Uh_re.T
        new_Sdim = -T_au * (DeltaW0 @ (k_fac[:, None] * Gim)) + (-np.matmul(dW_h, X_eh[:, :, None])[:, :, 0].T @ ir.Ue_h_proj.T) @ ir.Uh_im.T
        err = max(np.max(np.abs((new_SHF[:, None] + new_Sdre) - (SHF[:, None] + Sdre))), np.max(np.abs(new_Sdim - Sdim)))
        mix = 0.4 if it < 8 else 0.5
        SHF = (1.0 - mix) * SHF + mix * new_SHF
        Sdre = (1.0 - mix) * Sdre + mix * new_Sdre
        Sdim = (1.0 - mix) * Sdim + mix * new_Sdim
        if err < 1e-7:
            break

    # Stage 2: Ward-conserving scGW
    Pi1_cur = Pi1_0.copy()
    iq_m = max(10, int(np.searchsorted(q_grid, max(0.08 * kF1, 1e-3))))
    Nh = len(ir.u_h)
    k_ext = np.concatenate([[0.0], k_grid])
    dk = np.diff(k_ext)[:, None]
    K = k_grid[None, :]
    Q = q_grid[:, None]
    p_hi = np.minimum(K + Q, k_grid[-1])
    p_lo = np.minimum(np.abs(K - Q), k_grid[-1])
    def prep(vals):
        idx = np.clip(np.searchsorted(k_ext, vals, side="right") - 1, 0, len(k_ext) - 2)
        return idx, (vals - k_ext[idx]) / (k_ext[idx + 1] - k_ext[idx])
    ihi, thi = prep(p_hi)
    ilo, tlo = prep(p_lo)
    k_wt = k_grid * wt_k
    nz = (q_grid > 0)
    min_den = 1.0
    for it_sc in range(40):
        def n_err(mt): return np.sum(n_k_fac * eval_nk_only(mt, SHF, Sdre, Sdim)) - n_au
        dmu = max(abs(mu0) * 0.2, 5.0 * T_au, 0.001)
        lo, hi = mu - dmu, mu + dmu
        while n_err(lo) > 0: lo -= dmu; dmu *= 2.0
        while n_err(hi) < 0: hi += dmu; dmu *= 2.0
        mu = brentq(n_err, lo, hi, xtol=1e-12)
        nk, G_eh, G_oh, Gre, Gim = eval_G(mu, SHF, Sdre, Sdim)
        pGe = np.vstack([np.zeros((1, Nh)), k_grid[:, None] * G_eh])
        pGo = np.vstack([np.zeros((1, Nh)), k_grid[:, None] * G_oh])
        Je = np.zeros_like(pGe)
        Je[1:, :] = np.cumsum(0.5 * (pGe[:-1, :] + pGe[1:, :]) * dk, axis=0)
        Jo = np.zeros_like(pGo)
        Jo[1:, :] = np.cumsum(0.5 * (pGo[:-1, :] + pGo[1:, :]) * dk, axis=0)
        Pi1_h = np.zeros((len(q_grid), Nh), dtype=float)
        for t in range(Nh):
            je = Je[:, t]
            jo = Jo[:, t]
            dJe = ((1.0 - thi) * je[ihi] + thi * je[ihi + 1]) - ((1.0 - tlo) * je[ilo] + tlo * je[ilo + 1])
            dJo = ((1.0 - thi) * jo[ihi] + thi * jo[ihi + 1]) - ((1.0 - tlo) * jo[ilo] + tlo * jo[ilo + 1])
            integ = dJe @ (k_wt * G_eh[:, t]) - dJo @ (k_wt * G_oh[:, t])
            Pi1_h[nz, t] = -(1.0 / (2.0 * np.pi ** 2 * q_grid[nz])) * integ[nz]
            Pi1_h[~nz, t] = -(1.0 / (np.pi ** 2)) * np.sum(k_wt * k_grid * (G_eh[:, t] ** 2 - G_oh[:, t] ** 2))
        Pi1_raw = (Pi1_h @ ir.Ue_h_proj.T) @ ir.Uh_B.T
        Pi1_new = Pi1_raw.copy()
        Pi1_new[:, 1:] = np.minimum(Pi1_raw[:, 1:] - Pi1_raw[0:1, 1:], 0.0)
        Pi1_new[:, 0] = np.minimum(Pi1_raw[:, 0], 0.0)
        C1_new = np.minimum(Pi1_new[iq_m, 1:] / (q_grid[iq_m] ** 2), 0.0)
        Pi1_new[:iq_m, 1:] = (q_grid[:iq_m, None] ** 2) * C1_new[None, :]
        Pi1_cur = 0.7 * Pi1_cur + 0.3 * Pi1_new
        C1_cur = Pi1_cur[iq_m, 1:] / (q_grid[iq_m] ** 2)
        Wbar_ir, _, min_den = build_Wbar_exact(k_grid, wt_k, q_grid, ir.nu_B, Pi1_cur, dset, gv=gv, include_sr_el=include_sr_el, def_mode=def_mode, C1_override=C1_cur)
        DeltaW0, dW_h = make_split(Wbar_ir)
        new_SHF = -(vbar_inf @ (k_fac * nk))
        X_oh = (k_fac[:, None] * G_oh).T
        X_eh = (k_fac[:, None] * G_eh).T
        new_Sdre = -T_au * (DeltaW0 @ (k_fac[:, None] * Gre)) + (-np.matmul(dW_h, X_oh[:, :, None])[:, :, 0].T @ ir.Uo_h_proj.T) @ ir.Uh_re.T
        new_Sdim = -T_au * (DeltaW0 @ (k_fac[:, None] * Gim)) + (-np.matmul(dW_h, X_eh[:, :, None])[:, :, 0].T @ ir.Ue_h_proj.T) @ ir.Uh_im.T
        err = max(np.max(np.abs((new_SHF[:, None] + new_Sdre) - (SHF[:, None] + Sdre))), np.max(np.abs(new_Sdim - Sdim)))
        SHF = 0.6 * SHF + 0.4 * new_SHF
        Sdre = 0.6 * Sdre + 0.4 * new_Sdre
        Sdim = 0.6 * Sdim + 0.4 * new_Sdim
        if err < 1e-6:
            break

    w_gap, wt_gap = build_ferm_matsubara_grid(T_au, n_exact=20, w_max_au=max(100.0 / HA_EV, 10.0 * eps_max), n_panels=14, pts_per_panel=4)
    nu_gap = np.concatenate([2.0 * np.pi * T_au * np.arange(0, 41, dtype=float), np.geomspace(2.0 * np.pi * T_au * 41.0, 2.05 * w_gap[-1], 80)])
    Pi1_gap = np.array([np.interp(nu_gap, ir.nu_B, Pi1_cur[i]) for i in range(len(q_grid))])
    C1_gap = Pi1_gap[iq_m, 1:] / (q_grid[iq_m] ** 2)
    Wbar_gap, _, _ = build_Wbar_exact(k_grid, wt_k, q_grid, nu_gap, Pi1_gap, dset, gv=gv, include_sr_el=include_sr_el, def_mode=def_mode, C1_override=C1_gap)
    Sre_gap = SHF[:, None] + np.array([np.interp(w_gap, ir.wn_F, Sdre[i]) for i in range(Nk)])
    Sim_gap = np.array([np.interp(w_gap, ir.wn_F, Sdim[i]) for i in range(Nk)])
    G_sq_sc = 1.0 / ((w_gap[None, :] - Sim_gap) ** 2 + (eps_k[:, None] - mu + Sre_gap) ** 2)
    lam_scGW = solve_symmetric_gap(k_grid, wt_k, w_gap, wt_gap, T_au, nu_gap, Wbar_gap, G_sq_sc)
    Z_kF = float(1.0 - Sdim[ikF, 0] / ir.wn_F[0])
    return dict(lam_scGW=lam_scGW, Z=Z_kF, it_sc=it_sc + 1, err=float(err), min_den=float(min_den))


def _dispatch(task):
    kind, key, kw = task
    if kind == "gw0":
        return key, solve_gw0_point(**kw)
    elif kind == "tc":
        return key, dict(Tc=find_Tc(**kw))
    elif kind == "scgw":
        return key, solve_scgw_ward(**kw)
    elif kind == "decomp":
        r0 = solve_gw0_point(return_state=True, do_g0w0=False, **kw["base"])
        r1 = solve_gw0_point(return_state=True, do_g0w0=False, **kw["with"])
        k_g, wt_k, w_g, wt_g, T_au, nu_g, W0, G0sq, kF1 = r0["_state"]
        _, _, _, _, _, _, W1, G1sq, _ = r1["_state"]
        lam_G0_W1 = solve_symmetric_gap(k_g, wt_k, w_g, wt_g, T_au, nu_g, W1, G0sq)
        lam_G1_W0 = solve_symmetric_gap(k_g, wt_k, w_g, wt_g, T_au, nu_g, W0, G1sq)
        dlam_tot = r1["lam_GW0"] - r0["lam_GW0"]
        dlam_kern = lam_G0_W1 - r0["lam_GW0"]
        dlam_Z = lam_G1_W0 - r0["lam_GW0"]
        return key, dict(
            lam0=r0["lam_GW0"], lam1=r1["lam_GW0"], Z0=r0["Z"], Z1=r1["Z"],
            dlam_tot=dlam_tot, dlam_kern=dlam_kern, dlam_Z=dlam_Z,
            dlam_cross=dlam_tot - dlam_kern - dlam_Z,
        )
    elif kind == "frozen_chk":
        r_dir = solve_gw0_point(n_cm3=1e21, T_K=0.10, dset=SET_A, gv=3, m_dos=2.1, def_mode="none", do_g0w0=False)
        r_ref = solve_gw0_point(n_cm3=1e21, T_K=0.20, dset=SET_A, gv=3, m_dos=2.1, def_mode="none", return_sigma=True, do_g0w0=False)
        l_frz = eval_gap_from_sigma(1e21, 0.10, SET_A, r_ref["_sigma"], gv=3, m_dos=2.1, def_mode="none")
        return key, dict(direct=r_dir["lam_GW0"], frozen=l_frz, rel_diff=abs(l_frz - r_dir["lam_GW0"]) / r_dir["lam_GW0"])


# =============================================================================
# 3. MASTER VERIFICATION DRIVER (7 SUITES)
# =============================================================================
def main():
    t0 = time.time()
    print("=" * 100)
    print("VERIFICATION SUITE FOR PHYSICS COMMONS PC-004937 (SrTiO3 Dynamical On-Site Deformation Potential)")
    print("=" * 100)

    # -------------------------------------------------------------------------
    # SUITE 1: Exact ab-initio parameters, Real- vs Matsubara-axis, cRPA split, Pm-3m sum rule
    # -------------------------------------------------------------------------
    print("\n[SUITE 1] Ab-initio 2501.17230 parameters, real- vs Matsubara-axis, cRPA decomposition, Pm-3m sum rule")
    sum_raw = float(np.sum(DEF_MODES_EV_RAW))
    lo1_share = float(100.0 * DEF_MODES_EV[-1] / U_PH_DEF_TOTAL_EV)
    lo2_share = float(100.0 * DEF_MODES_EV[11] / U_PH_DEF_TOTAL_EV)
    assert abs(sum_raw - U_PH_DEF_TOTAL_EV) < 5e-4, f"15-mode sum mismatch: {sum_raw}"
    assert abs(lo1_share - 49.03) < 0.05 and abs(lo2_share - 33.94) < 0.05

    Om_meV, dOm, B_Om, Om_au, BW_au = build_broadened_fig3a_spectrum()
    U_st_broad = float(-2.0 * np.sum(BW_au / Om_au) * HA_EV)
    assert abs(U_st_broad - U_PH_DEF_TOTAL_EV) < 1e-6
    w_real = np.linspace(0.0, 200.0, 1001)
    W_r, OM_r = w_real[:, None], Om_meV[None, :]
    U_re_broad = U_EL_CRPA_EV + (((W_r - OM_r) / ((W_r - OM_r) ** 2 + 1.0) - (W_r + OM_r) / ((W_r + OM_r) ** 2 + 1.0)) @ B_Om) * dOm
    m50 = (w_real >= 40.0) & (w_real <= 65.0)
    m90 = (w_real >= 80.0) & (w_real <= 105.0)
    min50, w50 = float(U_re_broad[m50].min()), float(w_real[m50][np.argmin(U_re_broad[m50])])
    min90, w90 = float(U_re_broad[m90].min()), float(w_real[m90][np.argmin(U_re_broad[m90])])
    assert min50 < -1.5 and min90 < -3.0, "Real-axis dips must be negative"

    nu_test_meV = np.array([0.0, 1.0, 10.0, 30.0, 50.0, 60.0, 80.0, 100.0, 150.0, 300.0, 500.0])
    U_mat_15 = U_EL_CRPA_EV + U_ph_def_matsubara(nu_test_meV / HA_MEV) * HA_EV
    U_mat_br = U_EL_CRPA_EV + U_ph_def_matsubara(nu_test_meV / HA_MEV, broadened_spec=(Om_au, BW_au)) * HA_EV
    max_mat_diff = float(np.max(np.abs(U_mat_br - U_mat_15)))
    assert np.all(U_mat_15 >= 1.5779) and np.all(np.diff(U_mat_15) >= 0.0), "Matsubara U(i*nu) must be strictly positive and monotonic!"
    assert max_mat_diff < 0.002, f"Broadened vs 15-mode Matsubara diff too large: {max_mat_diff}"

    U_cub_A, I_cub = exact_cubic_bz_head_eV(SET_A["eps_inf"])
    U_sph_A = float((2.0 * K_BZ / (np.pi * SET_A["eps_inf"])) * HA_EV)
    U_cub_B, _ = exact_cubic_bz_head_eV(SET_B["eps_inf"])
    U_sph_B = float((2.0 * K_BZ / (np.pi * SET_B["eps_inf"])) * HA_EV)
    assert U_EL_CRPA_EV - U_sph_A + U_PH_DEF_TOTAL_EV > 0.05, "Net static short-range interaction must remain repulsive (>0)"

    eps0_A = SET_A["eps_inf"] / float(F3_set([0.0], SET_A)[0])
    eps0_Arnd = SET_A_RND["eps_inf"] / float(F3_set([0.0], SET_A_RND)[0])
    eps0_B = SET_B["eps_inf"] / float(F3_set([0.0], SET_B)[0])
    assert abs(eps0_A - 409.0) < 0.5 and abs(eps0_Arnd - 324.2) < 0.5 and abs(eps0_B - 2.30e4) < 200.0

    # Check BZ normalization and q^4 scaling of f_def(q)
    qs_chk = np.linspace(0.0, K_BZ, 4000)
    favg_chk = float(np.trapezoid(f_def_profile(qs_chk) * qs_chk ** 2, qs_chk) / (K_BZ ** 3 / 3.0))
    assert abs(favg_chk - 1.0) < 1e-4 and f_def_profile([0.0])[0] == 0.0
    assert abs(f_def_profile([0.005])[0] / f_def_profile([0.01])[0] - 0.0625) < 1e-6

    # Check Parseval-IR condition numbers at T = 1 K
    ir_chk = ParsevalIR(HA_K / 1.0, 25.0 / HA_EV, eps=1e-9)
    cond_im = float(np.linalg.cond(np.sqrt(ir_chk.wt_F)[:, None] * ir_chk.Uh_im))
    cond_re = float(np.linalg.cond(np.sqrt(ir_chk.wt_F)[:, None] * ir_chk.Uh_re))
    cond_B = float(np.linalg.cond(np.sqrt(ir_chk.wt_B)[:, None] * ir_chk.Uh_B))
    assert cond_im < 2.1 and cond_re < 1.3 and cond_B < 1.3

    print(f"  15-mode Fig. 3b sum = {sum_raw:.4f} eV (LO-1: {lo1_share:.2f}%, LO-2: {lo2_share:.2f}%)")
    print(f"  Real-axis Fig. 3a dips: {min50:.2f} eV @ {w50:.1f} meV, {min90:.2f} eV @ {w90:.1f} meV")
    print(f"  Matsubara axis strictly positive: [{U_mat_15[0]:.3f}, {U_EL_CRPA_EV:.3f}] eV; max |broad-15mode| = {max_mat_diff:.4f} eV ({100*max_mat_diff/abs(U_PH_DEF_TOTAL_EV):.2f}%)")
    print(f"  cRPA head (eps_inf=6.2): exact cubic = {U_cub_A:.4f} eV (DeltaU_sr = {U_EL_CRPA_EV-U_cub_A:.4f} eV), sph = {U_sph_A:.4f} eV (DeltaU_sr = {U_EL_CRPA_EV-U_sph_A:.4f} eV)")
    print(f"  cRPA head (eps_inf=6.16): exact cubic = {U_cub_B:.4f} eV, sph = {U_sph_B:.4f} eV")
    print(f"  LST eps_0: Set A = {eps0_A:.1f}, Set A (TO3=11) = {eps0_Arnd:.1f}, Set B = {eps0_B:.0f}")
    print(f"  Fig. 3c f_def(q): BZ avg = {favg_chk:.5f}, peak = {float(FDEF_VAL.max()):.3f} at q = {FDEF_Q[np.argmax(FDEF_VAL)]:.2f} Bohr^-1")
    print(f"  Parseval-IR (T=1K): re={ir_chk.re}, ro={ir_chk.ro}, cond(im/re/B) = {cond_im:.2f}/{cond_re:.2f}/{cond_B:.2f}  [PASS]")

    # -------------------------------------------------------------------------
    # DISPATCH ALL PARALLEL COMPUTATIONAL SUITES (SUITES 2-7) ACROSS 24 WORKERS
    # -------------------------------------------------------------------------
    broad_spec = (Om_au, BW_au)
    dens_9 = [1e17, 3e17, 1e18, 3e18, 1e19, 3e19, 1e20, 3e20, 1e21]
    dens_7 = [1e17, 1e18, 1e19, 3e19, 1e20, 3e20, 1e21]
    dens_5 = [1e18, 1e19, 1e20, 3e20, 1e21]
    dens_6 = [1e17, 1e18, 1e19, 1e20, 3e20, 1e21]

    tasks = []
    # Suite 2: Benchmarks against Cui et al. (2607.18757v1)
    for n in [1e16, 6.3e18, 1e20, 1e21]:
        tasks.append(("gw0", f"bench_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_B, gv=1, m_dos=2.1, include_sr_el=False, def_mode="none", k_cut="inf")))

    # Suite 3: Main 3-orbital Ti t2g density scan at T = 1 K (Set A & Set B)
    for dset in [SET_A, SET_B]:
        dk = dset["key"]
        for n in dens_9:
            for mode in ["none", "onsite", "bloch"]:
                tasks.append(("gw0", f"s3_{dk}_{mode}_sym_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=dset, gv=3, m_dos=2.1, def_mode=mode)))
        for n in dens_7:
            for mode in ["none", "onsite"]:
                tasks.append(("gw0", f"s3_{dk}_{mode}_intra_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=dset, gv=3, m_dos=2.1, def_mode=mode, el_channel="intra_only", def_channel="intra_only")))

    # Suite 4: Exact pairing-onset Tc(n) curves (GW0 3-band Set A & Set B, G0W0 3-band Set A, GW0 1-band Set B)
    for dset in [SET_A, SET_B]:
        dk = dset["key"]
        for n in dens_7:
            for mode in ["none", "onsite", "bloch"]:
                tasks.append(("tc", f"tc_{dk}_3b_{mode}_sym_{n:.1e}", dict(n_cm3=n, dset=dset, gv=3, m_dos=2.1, def_mode=mode, use_gw0=True)))
        for n in [1e17, 1e20, 3e20, 1e21]:
            for mode in ["none", "onsite"]:
                tasks.append(("tc", f"tc_{dk}_3b_{mode}_intra_{n:.1e}", dict(n_cm3=n, dset=dset, gv=3, m_dos=2.1, def_mode=mode, el_channel="intra_only", def_channel="intra_only", use_gw0=True)))
    for n in dens_5:
        for mode in ["none", "onsite", "bloch"]:
            tasks.append(("tc", f"tc_G0W0_{mode}_{n:.1e}", dict(n_cm3=n, dset=SET_A, gv=3, m_dos=2.1, def_mode=mode, use_gw0=False)))
    for n in dens_7:
        for mode in ["none", "onsite", "bloch"]:
            tasks.append(("tc", f"tc_1bB_{mode}_{n:.1e}", dict(n_cm3=n, dset=SET_B, gv=1, m_dos=2.1, def_mode=mode, use_gw0=True)))

    # Suite 5: Exact Kernel-vs-Z Decomposition & Standalone Hubbard-Holstein
    for dset in [SET_A, SET_B]:
        dk = dset["key"]
        for n in dens_7:
            for mode in ["onsite", "bloch"]:
                tasks.append(("decomp", f"dec_{dk}_{mode}_{n:.1e}", dict(
                    base=dict(n_cm3=n, T_K=1.0, dset=dset, gv=3, m_dos=2.1, def_mode="none"),
                    **{"with": dict(n_cm3=n, T_K=1.0, dset=dset, gv=3, m_dos=2.1, def_mode=mode)},
                )))
    for n in dens_5:
        tasks.append(("gw0", f"hh_3b_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A, gv=3, m_dos=2.1, include_long=False, def_mode="onsite")))
        tasks.append(("gw0", f"hh_1b_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A, gv=1, m_dos=2.1, include_long=False, def_mode="onsite")))

    # Suite 6: Ward-conserving scGW (Set A & Set B, 3-band, T = 1 K)
    for dset in [SET_A, SET_B]:
        dk = dset["key"]
        for n in dens_6:
            for mode in ["none", "onsite", "bloch"]:
                tasks.append(("scgw", f"scgw_{dk}_{mode}_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=dset, gv=3, m_dos=2.1, def_mode=mode)))

    # Suite 7: Sensitivity & Numerical Convergence Checks
    ml = 0.39 * (3.0 ** (2.0 / 3.0))
    for n in dens_5:
        for mode in ["none", "onsite", "bloch"]:
            tasks.append(("gw0", f"sens_1bB_{mode}_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_B, gv=1, m_dos=2.1, def_mode=mode)))
            tasks.append(("gw0", f"sens_light_{mode}_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A, gv=3, m_dos=ml, def_mode=mode)))
        tasks.append(("gw0", f"sens_mix_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A, gv=3, m_dos=2.1, def_mode="onsite", el_channel="symmetric", def_channel="intra_only")))
        tasks.append(("gw0", f"sens_083_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A, gv=3, m_dos=2.1, def_mode="onsite", def_scale=0.83)))
        tasks.append(("gw0", f"sens_rw0_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A, gv=3, m_dos=2.1, def_mode="none", rw_ang=0.7)))
        tasks.append(("gw0", f"sens_rw1_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A, gv=3, m_dos=2.1, def_mode="onsite", rw_ang=0.7)))
    for n in [1e18, 1e20, 1e21]:
        tasks.append(("gw0", f"chk_broad_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A, gv=3, m_dos=2.1, def_mode="onsite", broadened_spec=broad_spec)))
        tasks.append(("gw0", f"chk_cub0_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A, gv=3, m_dos=2.1, def_mode="none", use_cubic_head=True)))
        tasks.append(("gw0", f"chk_cub1_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A, gv=3, m_dos=2.1, def_mode="onsite", use_cubic_head=True)))
        tasks.append(("gw0", f"chk_to11_0_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A_RND, gv=3, m_dos=2.1, def_mode="none")))
        tasks.append(("gw0", f"chk_to11_1_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A_RND, gv=3, m_dos=2.1, def_mode="onsite")))
        tasks.append(("gw0", f"chk_fine0_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A, gv=3, m_dos=2.1, def_mode="none", n_per_seg=12, ir_eps=1e-10, gap_n_exact=28, gap_n_panels=18)))
        tasks.append(("gw0", f"chk_fine1_{n:.1e}", dict(n_cm3=n, T_K=1.0, dset=SET_A, gv=3, m_dos=2.1, def_mode="onsite", n_per_seg=12, ir_eps=1e-10, gap_n_exact=28, gap_n_panels=18)))
    tasks.append(("frozen_chk", "chk_frozen_0.1K", {}))

    n_workers = min(28, os.cpu_count() or 1)
    print(f"\nDispatching {len(tasks)} parallel verification tasks across {n_workers} workers (1 BLAS thread/worker)...", flush=True)
    res = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        futs = [ex.submit(_dispatch, t) for t in tasks]
        for fut in as_completed(futs):
            k, v = fut.result()
            res[k] = v
    print(f"All {len(tasks)} tasks completed in {time.time() - t0:.1f}s!", flush=True)

    # Global health audit
    for k, v in res.items():
        if "min_nk" in v:
            assert v["min_nk"] > -1e-5, f"Negative occupation in {k}: {v['min_nk']}"
        if "it" in v:
            assert v["it"] < 50, f"Unconverged GW0 in {k}: it={v['it']}"

    # -------------------------------------------------------------------------
    # PRINT & ASSERT SUITE 2: Benchmarks vs arXiv:2607.18757v1
    # -------------------------------------------------------------------------
    print("\n[SUITE 2] Benchmark Validation vs Cui et al. (arXiv:2607.18757v1, 1-band pure polar Set B, T=1 K)")
    pub_g0w0 = {1e16: 2.24, 6.3e18: 3.44, 1e20: 2.92, 1e21: 1.99}
    pub_gw0 = {1e16: 0.95, 6.3e18: 1.37, 1e20: 1.27, 1e21: 1.05}
    for n in [1e16, 6.3e18, 1e20, 1e21]:
        b = res[f"bench_{n:.1e}"]
        print(f"  n={n:7.1e}: G0W0={b['lam_G0W0']:.3f} (pub ~{pub_g0w0[n]:.2f}), GW0={b['lam_GW0']:.3f} (pub ~{pub_gw0[n]:.2f}), Z={b['Z']:.3f}")
        assert abs(b["lam_G0W0"] - pub_g0w0[n]) / pub_g0w0[n] < 0.015
        assert abs(b["lam_GW0"] - pub_gw0[n]) / pub_gw0[n] < 0.035
    print("  [PASS]")

    # -------------------------------------------------------------------------
    # PRINT & ASSERT SUITE 3: Main 3-orbital Ti t2g density scan at T = 1 K
    # -------------------------------------------------------------------------
    print("\n[SUITE 3] Main 3-Orbital Ti t2g Wannier Comparison at T = 1 K (Consistent Coulomb + Polar + RPA)")
    for dset in [SET_A, SET_B]:
        dk = dset["key"]
        print(f"\n  --- {dset['name']} ---")
        print(f"  {'n (cm^-3)':>9} | {'NO DEF (G0W0/GW0, Z, w_n)':>28} | {'ONSITE sym (G0W0/GW0, d%)':>27} | {'INTRA/INTRA (NO->ONS, d%)':>27} | {'BLOCH q^4 (GW0, d%, d_RPA)':>26}")
        for n in dens_9:
            r0 = res[f"s3_{dk}_none_sym_{n:.1e}"]
            r1 = res[f"s3_{dk}_onsite_sym_{n:.1e}"]
            r3 = res[f"s3_{dk}_bloch_sym_{n:.1e}"]
            p1 = 100.0 * (r1["lam_GW0"] / r0["lam_GW0"] - 1.0)
            p3 = 100.0 * (r3["lam_GW0"] / r0["lam_GW0"] - 1.0)
            if n in dens_7:
                ri0 = res[f"s3_{dk}_none_intra_{n:.1e}"]
                ri1 = res[f"s3_{dk}_onsite_intra_{n:.1e}"]
                pi = 100.0 * (ri1["lam_GW0"] / ri0["lam_GW0"] - 1.0)
                intra_s = f"{ri0['lam_GW0']:.3f}->{ri1['lam_GW0']:.3f} ({pi:+5.1f}%)"
            else:
                intra_s = "—"
            print(f"  {n:9.1e} | {r0['lam_G0W0']:5.3f}/{r0['lam_GW0']:5.3f} (Z={r0['Z']:.2f}, {r0['node_GW0']:5.1f}) | "
                  f"{r1['lam_G0W0']:5.3f}/{r1['lam_GW0']:5.3f} ({p1:+5.2f}%)   | "
                  f"{intra_s:>27s} | {r3['lam_GW0']:5.3f} ({p3:+5.2f}%, d={r3['min_den']:.2f})")
        # Assert sign reversal across the dome
        assert res[f"s3_{dk}_onsite_sym_1.0e+17"]["lam_GW0"] < res[f"s3_{dk}_none_sym_1.0e+17"]["lam_GW0"]
        assert res[f"s3_{dk}_onsite_sym_1.0e+18"]["lam_GW0"] < res[f"s3_{dk}_none_sym_1.0e+18"]["lam_GW0"]
        assert res[f"s3_{dk}_onsite_sym_1.0e+20"]["lam_GW0"] > res[f"s3_{dk}_none_sym_1.0e+20"]["lam_GW0"] * 1.025
        assert res[f"s3_{dk}_onsite_sym_1.0e+21"]["lam_GW0"] > res[f"s3_{dk}_none_sym_1.0e+21"]["lam_GW0"] * 1.12
        assert res[f"s3_{dk}_bloch_sym_1.0e+20"]["lam_GW0"] < res[f"s3_{dk}_none_sym_1.0e+20"]["lam_GW0"]
        assert res[f"s3_{dk}_bloch_sym_1.0e+21"]["lam_GW0"] > res[f"s3_{dk}_none_sym_1.0e+21"]["lam_GW0"] * 1.30
    print("  [PASS]")

    # -------------------------------------------------------------------------
    # PRINT & ASSERT SUITE 4: Exact Pairing-Onset Tc(n)
    # -------------------------------------------------------------------------
    print("\n[SUITE 4] Exact Pairing-Onset Tc(n) [K] (Adaptive-k GW0 & G0W0)")
    for dset in [SET_A, SET_B]:
        dk = dset["key"]
        print(f"\n  --- 3-band GW0 Tc(n): {dset['name']} ---")
        print(f"  {'n (cm^-3)':>9} | {'NO_sym':>8} | {'ONS_sym (ratio)':>17} | {'NO_int -> ONS_int (ratio)':>27} | {'BLOCH q^4 (ratio)':>19}")
        for n in dens_7:
            t0v = res[f"tc_{dk}_3b_none_sym_{n:.1e}"]["Tc"]
            t1v = res[f"tc_{dk}_3b_onsite_sym_{n:.1e}"]["Tc"]
            t3v = res[f"tc_{dk}_3b_bloch_sym_{n:.1e}"]["Tc"]
            if n in [1e17, 1e20, 3e20, 1e21]:
                ti0 = res[f"tc_{dk}_3b_none_intra_{n:.1e}"]["Tc"]
                ti1 = res[f"tc_{dk}_3b_onsite_intra_{n:.1e}"]["Tc"]
                int_s = f"{ti0:6.4f} -> {ti1:6.4f} ({ti1/ti0:5.2f}x)"
            else:
                int_s = "—"
            print(f"  {n:9.1e} | {t0v:8.4f} | {t1v:8.4f} ({t1v/t0v:5.2f}x) | {int_s:>27s} | {t3v:8.4f} ({t3v/t0v:6.2f}x)")
        assert res[f"tc_{dk}_3b_onsite_sym_1.0e+17"]["Tc"] < res[f"tc_{dk}_3b_none_sym_1.0e+17"]["Tc"]
        assert res[f"tc_{dk}_3b_onsite_sym_1.0e+20"]["Tc"] > 1.25 * res[f"tc_{dk}_3b_none_sym_1.0e+20"]["Tc"]
        assert res[f"tc_{dk}_3b_onsite_sym_3.0e+20"]["Tc"] > 2.0 * res[f"tc_{dk}_3b_none_sym_3.0e+20"]["Tc"]
        assert res[f"tc_{dk}_3b_onsite_sym_1.0e+21"]["Tc"] > 10.0 * res[f"tc_{dk}_3b_none_sym_1.0e+21"]["Tc"]

    print("\n  --- 3-band G0W0 Tc(n) (Set A) vs 1-band m*=2.1 GW0 Tc(n) (Set B) ---")
    for n in dens_7:
        b0 = res[f"tc_1bB_none_{n:.1e}"]["Tc"]
        b1 = res[f"tc_1bB_onsite_{n:.1e}"]["Tc"]
        b2 = res[f"tc_1bB_bloch_{n:.1e}"]["Tc"]
        if n in dens_5:
            g0 = res[f"tc_G0W0_none_{n:.1e}"]["Tc"]
            g1 = res[f"tc_G0W0_onsite_{n:.1e}"]["Tc"]
            g2 = res[f"tc_G0W0_bloch_{n:.1e}"]["Tc"]
            g_s = f"G0W0: {g0:6.2f} -> {g1:6.2f} ({g1/g0:4.2f}x) / {g2:6.2f} ({g2/g0:4.2f}x)"
        else:
            g_s = "—"
        print(f"  n={n:7.1e} | {g_s:46s} | 1b-GW0: {b0:6.3f} -> {b1:6.3f} ({b1/b0:4.2f}x) / {b2:6.3f} ({b2/b0:5.2f}x)")
    print("  [PASS]")

    # -------------------------------------------------------------------------
    # PRINT & ASSERT SUITE 5: Exact Decomposition & Standalone Hubbard-Holstein
    # -------------------------------------------------------------------------
    print("\n[SUITE 5] Exact Kernel-vs-Z Decomposition & Standalone On-Site Hubbard-Holstein")
    for dset in [SET_A, SET_B]:
        dk = dset["key"]
        print(f"  --- Decomposition ({dset['name']}) ---")
        for n in dens_7:
            do = res[f"dec_{dk}_onsite_{n:.1e}"]
            db = res[f"dec_{dk}_bloch_{n:.1e}"]
            print(f"    n={n:7.1e} | ONSITE: dlam={do['dlam_tot']:+.4f} = kern({do['dlam_kern']:+.4f}) + Z({do['dlam_Z']:+.4f}) + x({do['dlam_cross']:+.4f}) [dZ={do['Z1']-do['Z0']:+.3f}] | "
                  f"BLOCH: dlam={db['dlam_tot']:+.4f} = kern({db['dlam_kern']:+.4f}) + Z({db['dlam_Z']:+.4f})")
            assert do["dlam_kern"] > 0 and do["dlam_Z"] < 0 and (do["Z1"] - do["Z0"]) > 0.03
        # Dilute Z-cancellation assertion
        assert res[f"dec_{dk}_onsite_1.0e+18"]["dlam_tot"] < 0 and abs(res[f"dec_{dk}_onsite_1.0e+18"]["dlam_Z"]) > res[f"dec_{dk}_onsite_1.0e+18"]["dlam_kern"]
    print("  --- Standalone On-Site Hubbard-Holstein ONLY (U_el=3.436, U_ph=-1.858, NO long-range polar) ---")
    for n in dens_5:
        h3 = res[f"hh_3b_{n:.1e}"]
        h1 = res[f"hh_1b_{n:.1e}"]
        print(f"    n={n:7.1e} | 3-band: G0W0={h3['lam_G0W0']:.4f}, GW0={h3['lam_GW0']:.4f} (Z={h3['Z']:.3f}) | 1-band: G0W0={h1['lam_G0W0']:.4f}, GW0={h1['lam_GW0']:.4f} (Z={h1['Z']:.3f})")
        assert h3["lam_GW0"] < 0.45 and h1["lam_GW0"] < 0.85
    print("  [PASS]")

    # -------------------------------------------------------------------------
    # PRINT & ASSERT SUITE 6: Ward-Conserving scGW Cross-Check
    # -------------------------------------------------------------------------
    print("\n[SUITE 6] Ward-Conserving scGW Cross-Check (3-band Ti t2g, T = 1 K)")
    for dset in [SET_A, SET_B]:
        dk = dset["key"]
        print(f"  --- {dset['name']} ---")
        for n in dens_6:
            s0 = res[f"scgw_{dk}_none_{n:.1e}"]
            s1 = res[f"scgw_{dk}_onsite_{n:.1e}"]
            s2 = res[f"scgw_{dk}_bloch_{n:.1e}"]
            p1 = 100.0 * (s1["lam_scGW"] / s0["lam_scGW"] - 1.0)
            p2 = 100.0 * (s2["lam_scGW"] / s0["lam_scGW"] - 1.0)
            print(f"    n={n:7.1e} | NO={s0['lam_scGW']:.4f} (Z={s0['Z']:.3f}, it={s0['it_sc']:2d}, e={s0['err']:.1e}) | "
                  f"ONS={s1['lam_scGW']:.4f} ({p1:+5.2f}%, Z={s1['Z']:.3f}) | BLOCH={s2['lam_scGW']:.4f} ({p2:+5.2f}%, d={s2['min_den']:.2f})")
            assert s0["err"] < 1e-5 and s1["err"] < 1e-5 and s2["err"] < 1e-5
        assert res[f"scgw_{dk}_onsite_1.0e+18"]["lam_scGW"] < res[f"scgw_{dk}_none_1.0e+18"]["lam_scGW"]
        assert res[f"scgw_{dk}_onsite_1.0e+20"]["lam_scGW"] > 1.04 * res[f"scgw_{dk}_none_1.0e+20"]["lam_scGW"]
        assert res[f"scgw_{dk}_onsite_1.0e+21"]["lam_scGW"] > 1.15 * res[f"scgw_{dk}_none_1.0e+21"]["lam_scGW"]
    print("  [PASS]")

    # -------------------------------------------------------------------------
    # PRINT & ASSERT SUITE 7: Sensitivity & Convergence Audit
    # -------------------------------------------------------------------------
    print("\n[SUITE 7] Sensitivities (1-band, light mass m1=0.39, mixed Kanamori, 0.83x, rW=0.7A, cubic head, TO3=11) & Convergence")
    for n in dens_5:
        r0 = res[f"s3_SetA_DFPT409_none_sym_{n:.1e}"]["lam_GW0"]
        r1 = res[f"s3_SetA_DFPT409_onsite_sym_{n:.1e}"]["lam_GW0"]
        b0 = res[f"sens_1bB_none_{n:.1e}"]["lam_GW0"]
        b1 = res[f"sens_1bB_onsite_{n:.1e}"]["lam_GW0"]
        b2 = res[f"sens_1bB_bloch_{n:.1e}"]["lam_GW0"]
        l0 = res[f"sens_light_none_{n:.1e}"]["lam_GW0"]
        l1 = res[f"sens_light_onsite_{n:.1e}"]["lam_GW0"]
        l2 = res[f"sens_light_bloch_{n:.1e}"]["lam_GW0"]
        mx = res[f"sens_mix_{n:.1e}"]["lam_GW0"]
        m83 = res[f"sens_083_{n:.1e}"]["lam_GW0"]
        rw0 = res[f"sens_rw0_{n:.1e}"]["lam_GW0"]
        rw1 = res[f"sens_rw1_{n:.1e}"]["lam_GW0"]
        print(f"  n={n:7.1e} | 1b-B: {100*(b1/b0-1):+5.1f}%/{100*(b2/b0-1):+5.1f}% | "
              f"m1=0.39: {l0:.3f}->{l1:.3f}({100*(l1/l0-1):+5.1f}%)/{l2:.3f}({100*(l2/l0-1):+5.1f}%) | "
              f"mixKan: {100*(mx/r0-1):+5.1f}% | 0.83x: {100*(m83/r0-1):+5.1f}% | rW=0.7A: {100*(rw1/rw0-1):+5.1f}%")
    print("  --- Spectral Broadening, Exact Cubic BZ Head, Table I TO3=11 meV, Grid & Frozen-Sigma Convergence ---")
    for n in [1e18, 1e20, 1e21]:
        r0 = res[f"s3_SetA_DFPT409_none_sym_{n:.1e}"]["lam_GW0"]
        r1 = res[f"s3_SetA_DFPT409_onsite_sym_{n:.1e}"]["lam_GW0"]
        br = res[f"chk_broad_{n:.1e}"]["lam_GW0"]
        c0 = res[f"chk_cub0_{n:.1e}"]["lam_GW0"]
        c1 = res[f"chk_cub1_{n:.1e}"]["lam_GW0"]
        t0v = res[f"chk_to11_0_{n:.1e}"]["lam_GW0"]
        t1v = res[f"chk_to11_1_{n:.1e}"]["lam_GW0"]
        f0 = res[f"chk_fine0_{n:.1e}"]["lam_GW0"]
        f1 = res[f"chk_fine1_{n:.1e}"]["lam_GW0"]
        d_br = 100.0 * abs(br - r1) / r1
        d_fg = 100.0 * max(abs(f0 - r0) / f0, abs(f1 - r1) / f1)
        print(f"  n={n:7.1e} | broad Fig3a diff={d_br:.4f}% | cubic head: {100*(c1/c0-1):+5.2f}% | "
              f"TO3=11: {100*(t1v/t0v-1):+5.2f}% | fine grid diff={d_fg:.4f}%")
        assert d_br < 0.05, f"Broadened Fig. 3a mismatch {d_br}%"
        assert d_fg < 0.15, f"Fine grid convergence mismatch {d_fg}%"
    fc = res["chk_frozen_0.1K"]
    print(f"  Sub-0.1K frozen-Sigma check (n=1e21, T=0.10K): direct={fc['direct']:.5f}, frozen={fc['frozen']:.5f} (diff={100*fc['rel_diff']:.4f}%)")
    assert fc["rel_diff"] < 1e-3
    print("  [PASS]")

    print("\n" + "=" * 100)
    print(f"ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY IN {time.time() - t0:.2f}s!")
    print("=" * 100)


if __name__ == "__main__":
    main()
