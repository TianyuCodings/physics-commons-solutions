#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-005616:
  Existence of superconductivity in warm dense hydrogen at rho = 10 g/cm^3 and T = 1000 K.

Self-contained Python 3 implementation using only stdlib, numpy, and scipy (no network).
Deterministic seeds; reproduces every reported number in SOLUTION.md and verifies all
theoretical identities, convergence checks, sum rules, and physical inequalities.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import math
import time
from multiprocessing import Pool
import numpy as np
from scipy import constants as C
from scipy.integrate import quad
from scipy.interpolate import CubicSpline
from scipy.linalg import eigh, solve_banded
from scipy.optimize import brentq
from scipy.sparse.linalg import LinearOperator, eigs
from scipy.special import erfc, eval_legendre, spherical_jn, spherical_yn

# =============================================================================
# 0. EXACT FUNDAMENTAL CONSTANTS & STATE POINT (CODATA via scipy.constants)
# =============================================================================
M_P_OVER_M_E = C.m_p / C.m_e
HA_TO_K = C.physical_constants["Hartree energy"][0] / C.k
HA_TO_EV = C.physical_constants["Hartree energy in eV"][0]
A_B = C.physical_constants["Bohr radius"][0]
HA_BOHR3_TO_TPA = C.physical_constants["Hartree energy"][0] / (A_B ** 3) * 1e-12


def get_state_point(rho_cgs=10.0, T_K=1000.0, m_H=None):
    rho = rho_cgs * 1e3  # kg/m^3
    if m_H is None:
        m_H = C.m_p + C.m_e  # Protium 1H
    n_SI = rho / m_H
    n_au = n_SI * (A_B ** 3)
    V_atom = 1.0 / n_au
    r_s = (3.0 * V_atom / (4.0 * np.pi)) ** (1.0 / 3.0)
    k_F = (9.0 * np.pi / 4.0) ** (1.0 / 3.0) / r_s
    E_F_e = 0.5 * k_F ** 2
    E_F_p = E_F_e / M_P_OVER_M_E
    T_au = T_K / HA_TO_K
    omega_pi_au = np.sqrt(4.0 * np.pi * n_au / M_P_OVER_M_E)
    omega_pe_au = np.sqrt(4.0 * np.pi * n_au)
    nu0 = k_F / (2.0 * np.pi ** 2)
    return dict(
        rho_cgs=rho_cgs, T_K=T_K, m_H=m_H, n_SI=n_SI, n_au=n_au, V_atom=V_atom,
        r_s=r_s, k_F=k_F, E_F_e=E_F_e, E_F_p=E_F_p, T_au=T_au,
        omega_pi_au=omega_pi_au, omega_pe_au=omega_pe_au, nu0=nu0, m_p=M_P_OVER_M_E,
    )


# =============================================================================
# 1. EXACT IMAGINARY-FREQUENCY LINDHARD, SELF-CONSISTENT 3D STLS & VS LFF
# =============================================================================
def lindhard_imag(x, u):
    """Dimensionless imaginary-frequency Lindhard L_tilde(x, u), Pi_0 = (k_F/pi^2)*L_tilde."""
    x, u = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(u, dtype=float))
    out = np.empty_like(x)
    u0 = u < 1e-14
    xsmall = (~u0) & (x < 1e-4)
    large = (~u0) & (~xsmall) & (x ** 2 + u ** 2 > 1e4)
    mid = ~(u0 | xsmall | large)

    if np.any(u0):
        xx = x[u0]
        res = np.empty_like(xx)
        s = xx < 1e-5
        n1 = np.abs(xx - 1.0) < 1e-10
        b = xx > 1e3
        m = ~(s | n1 | b)
        res[s] = 1.0 - xx[s] ** 2 / 3.0 - xx[s] ** 4 / 15.0
        res[n1] = 0.5
        res[b] = 1.0 / (3.0 * xx[b] ** 2) + 1.0 / (15.0 * xx[b] ** 4)
        xm = xx[m]
        res[m] = 0.5 + ((1.0 - xm ** 2) / (4.0 * xm)) * np.log(np.abs((1.0 + xm) / (1.0 - xm)))
        out[u0] = res

    if np.any(xsmall):
        xx, uu = x[xsmall], u[xsmall]
        res = np.where(
            uu > 100.0,
            1.0 / (3.0 * uu ** 2) - 1.0 / (5.0 * uu ** 4) + 1.0 / (7.0 * uu ** 6),
            1.0 - uu * np.arctan(1.0 / uu),
        )
        out[xsmall] = res - (xx ** 2) / (3.0 * (1.0 + uu ** 2) ** 2)

    if np.any(large):
        xx, uu = x[large], u[large]
        invz = 1.0 / (xx + 1j * uu)
        invz2 = invz * invz
        s = invz / 3.0 + (invz * invz2) / 15.0 + (invz * invz2 ** 2) / 35.0 + (invz * invz2 ** 3) / 63.0
        out[large] = np.real(s) / xx

    if np.any(mid):
        xx, uu = x[mid], u[mid]
        out[mid] = (
            0.5
            + ((1.0 - xx ** 2 + uu ** 2) / (8.0 * xx))
            * np.log(((1.0 + xx) ** 2 + uu ** 2) / ((1.0 - xx) ** 2 + uu ** 2))
            - 0.5 * uu * (np.arctan((1.0 + xx) / uu) + np.arctan((1.0 - xx) / uu))
        )
    return out


def solve_stls(r_s, Nu=110, tol=1e-10, max_iter=200, mix=0.5):
    k_F = (9.0 * np.pi / 4.0) ** (1.0 / 3.0) / r_s
    panels = [(0.0, 0.5, 36), (0.5, 1.8, 44), (1.8, 2.2, 36), (2.2, 4.0, 44), (4.0, 10.0, 36), (10.0, 40.0, 36)]
    y_l, wy_l = [], []
    for a, b, m in panels:
        xi, wi = np.polynomial.legendre.leggauss(m)
        y_l.append(0.5 * (b - a) * xi + 0.5 * (b + a))
        wy_l.append(0.5 * (b - a) * wi)
    y = np.concatenate(y_l)
    wy = np.concatenate(wy_l)
    x = 0.5 * y

    xi_u, wi_u = np.polynomial.legendre.leggauss(Nu)
    theta = 0.25 * np.pi * (xi_u + 1.0)
    u_grid = 1.5 * np.tan(theta)
    wu_grid = 1.5 * (0.25 * np.pi) / (np.cos(theta) ** 2) * wi_u

    L_mat = lindhard_imag(x[:, None], u_grid[None, :])
    S_HF_num = (3.0 / np.pi) * y * (L_mat @ wu_grid)
    S_HF_exact = np.where(y < 2.0, 0.75 * y - (y ** 3) / 16.0, 1.0)
    hf_err = float(np.max(np.abs(S_HF_num - S_HF_exact)))

    alpha_y = 4.0 / (np.pi * k_F * y ** 2)
    Y, P = y[:, None], y[None, :]
    with np.errstate(divide="ignore", invalid="ignore"):
        log_term = np.where(
            np.abs(Y - P) < 1e-14, 0.0, ((Y ** 2 - P ** 2) / (2.0 * Y * P)) * np.log(np.abs((Y + P) / (Y - P)))
        )
    K_mat = -0.75 * (1.0 + log_term) * (y[None, :] ** 2) * wy[None, :]

    G = 0.5 * y ** 2 / (y ** 2 + 1.0)
    for it in range(max_iter):
        denom = 1.0 + (alpha_y * (1.0 - G))[:, None] * L_mat
        S_new = (3.0 / np.pi) * y * ((L_mat / denom) @ wu_grid)
        G_new = K_mat @ (S_new - 1.0)
        diff = float(np.max(np.abs(G_new - G)))
        G = (1.0 - mix) * G + mix * G_new
        if diff < tol:
            break

    denom = 1.0 + (alpha_y * (1.0 - G))[:, None] * L_mat
    S = (3.0 / np.pi) * y * ((L_mat / denom) @ wu_grid)
    g0 = float(1.0 + 1.5 * np.sum(wy * (y ** 2) * (S - 1.0)))
    gamma0 = float(-0.5 * np.sum(wy * (S - 1.0)))
    E_pot = float((k_F / np.pi) * np.sum(wy * (S - 1.0)))
    E_x = float(-3.0 * k_F / (4.0 * np.pi))

    cs_G = CubicSpline(np.concatenate([[0.0], y]), np.concatenate([[0.0], G]), bc_type=((1, 0.0), (1, 0.0)))
    G_inf = 1.0 - g0

    def G_func(q):
        yy = np.asarray(q, dtype=float) / k_F
        return np.where(yy <= y[-1], cs_G(np.minimum(yy, y[-1])), G_inf)

    return dict(
        y=y, wy=wy, S=S, G=G, g0=g0, gamma0=gamma0, E_pot=E_pot, E_x=E_x,
        hf_err=hf_err, it=it + 1, diff=diff, G_func=G_func, k_F=k_F,
    )


def solve_vs(r_s):
    """Vashishta-Singwi LFF matching the STLS coupling-constant compressibility sum rule."""
    rs_pts = np.array([r_s * 0.98, r_s, r_s * 1.02])
    stls_list = [solve_stls(r, Nu=90, tol=1e-10) for r in rs_pts]
    stls0 = stls_list[1]
    k_F0 = stls0["k_F"]

    xi, wi = np.polynomial.legendre.leggauss(12)
    Exc_pts = np.empty(3)
    for idx, r_val in enumerate(rs_pts):
        rp = 0.5 * r_val * (xi + 1.0)
        wp = 0.5 * r_val * wi
        ep_m_ex = np.array([solve_stls(rj, Nu=70, tol=1e-9)["E_pot"] - (-3.0 * ((9.0 * np.pi / 4.0) ** (1.0 / 3.0) / rj) / (4.0 * np.pi)) for rj in rp])
        Ec = np.sum(wp * rp * ep_m_ex) / (r_val ** 2)
        Ex = -3.0 * ((9.0 * np.pi / 4.0) ** (1.0 / 3.0) / r_val) / (4.0 * np.pi)
        Exc_pts[idx] = Ex + Ec

    n_pts = 3.0 / (4.0 * np.pi * rs_pts ** 3)
    f_pts = n_pts * Exc_pts
    n0, n1, n2 = n_pts
    d2f_dn2 = 2.0 * (
        f_pts[0] / ((n0 - n1) * (n0 - n2))
        + f_pts[1] / ((n1 - n0) * (n1 - n2))
        + f_pts[2] / ((n2 - n0) * (n2 - n1))
    )
    gamma0_csr = float(-(k_F0 ** 2 / (4.0 * np.pi)) * d2f_dn2)

    q_grid = stls0["y"] * k_F0
    dG_drs = (stls_list[2]["G_func"](q_grid) - stls_list[0]["G_func"](q_grid)) / (rs_pts[2] - rs_pts[0])
    ndG_dn = -(r_s / 3.0) * dG_drs
    dgam_drs = (stls_list[2]["gamma0"] - stls_list[0]["gamma0"]) / (rs_pts[2] - rs_pts[0])
    ndgam_dn = -(r_s / 3.0) * dgam_drs - (2.0 / 3.0) * stls0["gamma0"]
    a_vs = float((gamma0_csr - stls0["gamma0"]) / ndgam_dn)

    G_vs = stls0["G"] + a_vs * ndG_dn
    cs_Gvs = CubicSpline(np.concatenate([[0.0], stls0["y"]]), np.concatenate([[0.0], G_vs]), bc_type=((1, 0.0), (1, 0.0)))
    G_vs_inf = float(G_vs[-1])

    def G_vs_func(q):
        yy = np.asarray(q, dtype=float) / k_F0
        return np.where(yy <= stls0["y"][-1], cs_Gvs(np.minimum(yy, stls0["y"][-1])), G_vs_inf)

    return dict(stls0=stls0, G_func=G_vs_func, gamma0_csr=gamma0_csr, a_vs=a_vs, E_c=float(Exc_pts[1] - stls0["E_x"]))


class DielectricModel:
    def __init__(self, sp, mode="RPA", stls_data=None, vs_data=None):
        self.sp = sp
        self.k_F = sp["k_F"]
        self.n_au = sp["n_au"]
        self.mode = mode
        self.stls_data = stls_data
        self.vs_data = vs_data

    def Pi0_static(self, q):
        return (self.k_F / np.pi ** 2) * lindhard_imag(np.asarray(q) / (2.0 * self.k_F), 0.0)

    def G(self, q):
        q = np.asarray(q, dtype=float)
        if self.mode == "RPA":
            return np.zeros_like(q)
        if self.mode == "Hubbard":
            return 0.5 * q ** 2 / (q ** 2 + self.k_F ** 2)
        if self.mode == "STLS":
            return self.stls_data["G_func"](q)
        if self.mode == "VS":
            return self.vs_data["G_func"](q)
        raise ValueError(self.mode)

    def chi_ee_static(self, q):
        q = np.asarray(q, dtype=float)
        v = 4.0 * np.pi / np.maximum(q ** 2, 1e-30)
        pi0 = self.Pi0_static(q)
        return -pi0 / (1.0 + v * (1.0 - self.G(q)) * pi0)

    def W_ep_static(self, q):
        q = np.asarray(q, dtype=float)
        v = 4.0 * np.pi / np.maximum(q ** 2, 1e-30)
        pi0 = self.Pi0_static(q)
        return v / (1.0 + v * (1.0 - self.G(q)) * pi0)

    def v_el_static(self, q):
        q = np.asarray(q, dtype=float)
        v = 4.0 * np.pi / np.maximum(q ** 2, 1e-30)
        return (v ** 2) * self.chi_ee_static(q)

    def v_eff_pp(self, q):
        q = np.asarray(q, dtype=float)
        v = 4.0 * np.pi / np.maximum(q ** 2, 1e-30)
        return v + self.v_el_static(q)


# =============================================================================
# 2. ALL-ELECTRON NONLINEAR KOHN-SHAM SINGLE-PROTON SCREENING IN JELLIUM
# =============================================================================
def vxc_pz81(n):
    n = np.maximum(np.asarray(n, dtype=float), 1e-30)
    rs = (3.0 / (4.0 * np.pi * n)) ** (1.0 / 3.0)
    vx = -(3.0 / np.pi * n) ** (1.0 / 3.0)
    vc = np.empty_like(rs)
    hi = rs < 1.0
    lo = ~hi
    if np.any(hi):
        r = rs[hi]
        A, B, C_p, D = 0.0311, -0.048, 0.0020, -0.0116
        vc[hi] = A * np.log(r) + (B - A / 3.0) + (2.0 / 3.0) * C_p * r * np.log(r) + ((2.0 * D - C_p) / 3.0) * r
    if np.any(lo):
        r = rs[lo]
        gam, b1, b2 = -0.1423, 1.0529, 0.3334
        sr = np.sqrt(r)
        den = 1.0 + b1 * sr + b2 * r
        vc[lo] = (gam / den) * (1.0 + (7.0 / 6.0) * b1 * sr + (4.0 / 3.0) * b2 * r) / den
    return vx + vc


def solve_helmholtz_uniform(r, h, rhs, k0):
    N = len(r)
    h2 = h * h
    off = -1.0 / h2 + (k0 ** 2) / 12.0
    diag = 2.0 / h2 + 10.0 * (k0 ** 2) / 12.0
    ab = np.zeros((3, N))
    ab[1, :] = diag
    ab[0, 1:] = off
    ab[2, :-1] = off
    rhs_n = np.empty(N)
    rhs_n[1:-1] = (rhs[:-2] + 10.0 * rhs[1:-1] + rhs[2:]) / 12.0
    rhs_n[0] = (10.0 * rhs[0] + rhs[1]) / 12.0
    rhs_n[-1] = (rhs[-2] + 10.0 * rhs[-1]) / 12.0
    return solve_banded((1, 1), ab, rhs_n) / r


def solve_ks_proton_jellium(r_s, mode="LDA", Z=1.0, r_max=14.0, h=0.01, Nk=44, l_max=12, tol=1e-8, max_iter=80):
    k_F = (9.0 * np.pi / 4.0) ** (1.0 / 3.0) / r_s
    n0 = k_F ** 3 / (3.0 * np.pi ** 2)
    k_TF = np.sqrt(4.0 * k_F / np.pi)

    N = int(round(r_max / h))
    r = np.arange(1, N + 1) * h
    wr = np.full(N, h)
    wr[-1] *= 0.5

    xi, wi = np.polynomial.legendre.leggauss(Nk)
    k_arr = 0.5 * k_F * (xi + 1.0)
    wk_arr = 0.5 * k_F * wi
    k_all = np.concatenate([k_arr, [k_F]])
    Nk_all = len(k_all)

    step_m = max(10, int(round(0.5 * np.pi / (k_F * h))))
    i2 = N - 5
    i1 = i2 - step_m
    r1, r2 = r[i1], r[i2]

    u0_sq = np.zeros((Nk, l_max + 1, N))
    j1 = np.zeros((Nk_all, l_max + 1))
    j2 = np.zeros((Nk_all, l_max + 1))
    y1 = np.zeros((Nk_all, l_max + 1))
    y2 = np.zeros((Nk_all, l_max + 1))
    for l in range(l_max + 1):
        kr = k_arr[:, None] * r[None, :]
        u0_sq[:, l, :] = (kr * spherical_jn(l, kr)) ** 2
        j1[:, l] = k_all * r1 * spherical_jn(l, k_all * r1)
        j2[:, l] = k_all * r2 * spherical_jn(l, k_all * r2)
        y1[:, l] = k_all * r1 * spherical_yn(l, k_all * r1)
        y2[:, l] = k_all * r2 * spherical_yn(l, k_all * r2)

    vxc0 = float(vxc_pz81(n0))
    h2_12 = (h ** 2) / 12.0

    def solve_waves(V_cur):
        V0 = 2.0 * (V_cur[0] + Z / r[0]) - (V_cur[1] + Z / r[1])
        deltas = np.zeros((Nk_all, l_max + 1))
        dn = np.zeros(N)
        r0, r1_s = r[0], r[1]
        for l in range(l_max + 1):
            base = l * (l + 1) / (r ** 2) + 2.0 * V_cur
            G = base[None, :] - (k_all[:, None] ** 2)
            c1 = -Z / (l + 1.0)
            c2 = (2.0 * Z ** 2 / (l + 1.0) + 2.0 * V0 - k_all ** 2) / (2.0 * (2.0 * l + 3.0))
            c3 = (-2.0 * Z * c2 + (2.0 * V0 - k_all ** 2) * c1) / (6.0 * (l + 2.0))
            sc = (r0 / r1_s) ** (l + 1)
            u = np.empty((Nk_all, N))
            u[:, 0] = sc * (1.0 + c1 * r0 + c2 * r0 ** 2 + c3 * r0 ** 3)
            u[:, 1] = 1.0 + c1 * r1_s + c2 * r1_s ** 2 + c3 * r1_s ** 3
            A_f = 1.0 - h2_12 * G
            B_f = 2.0 + 10.0 * h2_12 * G
            for i in range(1, N - 1):
                u[:, i + 1] = (B_f[:, i] * u[:, i] - A_f[:, i - 1] * u[:, i - 1]) / A_f[:, i + 1]
                if (i & 31) == 0:
                    mx = np.max(np.abs(u[:, i + 1]))
                    if mx > 1e8:
                        u[:, : i + 2] *= 1.0 / mx
            u1, u2 = u[:, i1], u[:, i2]
            det = j1[:, l] * y2[:, l] - j2[:, l] * y1[:, l]
            Ac = (u1 * y2[:, l] - u2 * y1[:, l]) / det
            Bc = (j1[:, l] * u2 - j2[:, l] * u1) / det
            norm = np.sqrt(Ac ** 2 + Bc ** 2)
            deltas[:, l] = np.arctan(-Bc / Ac)
            dn += (2.0 * l + 1.0) * (wk_arr @ ((u[:Nk, :] / norm[:Nk, None]) ** 2 - u0_sq[:, l, :]))
        return dn / (np.pi ** 2 * r ** 2), deltas

    k0 = 1.2 * k_TF
    V_yuk = -Z * np.exp(-k0 * r) / r
    V_es = V_yuk.copy()
    V_xc = np.zeros_like(r)
    V_eff = V_es + V_xc
    for it in range(max_iter):
        dn, deltas = solve_waves(V_eff)
        rhs = r * (4.0 * np.pi * dn + (k0 ** 2) * V_es)
        V_es_new = V_yuk + solve_helmholtz_uniform(r, h, rhs, k0)
        V_xc_new = np.zeros_like(r) if mode == "Hartree" else (vxc_pz81(n0 + dn) - vxc0)
        V_new = V_es_new + V_xc_new
        diff = float(np.max(np.abs((V_new - V_eff) * r)))
        V_es = 0.5 * V_es + 0.5 * V_es_new
        V_xc = 0.5 * V_xc + 0.5 * V_xc_new
        V_eff = V_es + V_xc
        if diff < tol:
            break

    Q_scr = float(4.0 * np.pi * np.sum(wr * (r ** 2) * dn))
    d_kF = deltas[-1, :]
    friedel = float((2.0 / np.pi) * np.sum((2 * np.arange(l_max + 1) + 1) * d_kF))
    K2_T2 = float(8.0 * np.pi ** 2 * np.sum((np.arange(l_max) + 1.0) * (np.sin(d_kF[1:] - d_kF[:-1]) ** 2)))

    xi_q, wi_q = np.polynomial.legendre.leggauss(80)
    xq = 0.5 * (xi_q + 1.0)
    wxq = 0.5 * wi_q
    Kq = 2.0 * k_F * xq
    dV = V_eff - V_yuk
    V_K = -4.0 * np.pi * Z / (Kq ** 2 + k0 ** 2) + (4.0 * np.pi / Kq) * (np.sin(Kq[:, None] * r[None, :]) @ (r * dV * wr))
    K2_Vb2 = float(np.sum(wxq * 2.0 * xq * (Kq ** 2) * (V_K ** 2)))

    cos_th = 1.0 - 2.0 * xq ** 2
    f_th = sum((2 * l + 1) * np.exp(1j * d_kF[l]) * np.sin(d_kF[l]) * eval_legendre(l, cos_th) for l in range(l_max + 1)) / k_F
    T_K_abs = 2.0 * np.pi * np.abs(f_th)
    n_tot = n0 + dn
    cusp = float((n_tot[1] - n_tot[0]) / (r[1] - r[0]) / (0.5 * (n_tot[0] + n_tot[1])))
    return dict(
        it=it + 1, diff=diff, Q_scr=Q_scr, friedel=friedel, d_kF=d_kF,
        dn0_over_n0=float(dn[0] / n0), cusp=cusp, K2_T2=K2_T2, K2_Vb2=K2_Vb2,
        Kq=Kq, T_K_abs=T_K_abs, r=r, V_eff=V_eff, k0=k0, wr=wr,
    )


# =============================================================================
# 3. EWALD-ACCELERATED MULTI-ATOM CRYSTAL LATTICE & HARMONIC PHONONS
# =============================================================================
def make_structure(name, V_atom, c_over_a=None, b_over_a=None):
    if name == "bcc":
        A = np.array([[-0.5, 0.5, 0.5], [0.5, -0.5, 0.5], [0.5, 0.5, -0.5]])
        basis = np.array([[0.0, 0.0, 0.0]])
    elif name == "fcc":
        A = np.array([[0.0, 0.5, 0.5], [0.5, 0.0, 0.5], [0.5, 0.5, 0.0]])
        basis = np.array([[0.0, 0.0, 0.0]])
    elif name == "fcc_conv":
        A = np.eye(3)
        basis = np.array([[0.0, 0.0, 0.0], [0.0, 0.5, 0.5], [0.5, 0.0, 0.5], [0.5, 0.5, 0.0]])
    elif name == "sc":
        A = np.eye(3)
        basis = np.array([[0.0, 0.0, 0.0]])
    elif name == "hcp":
        ca = np.sqrt(8.0 / 3.0) if c_over_a is None else c_over_a
        A = np.array([[1.0, 0.0, 0.0], [-0.5, np.sqrt(3.0) / 2.0, 0.0], [0.0, 0.0, ca]])
        basis = np.array([[0.0, 0.0, 0.0], [1.0 / 3.0, 2.0 / 3.0, 0.5]])
    elif name == "sh":
        ca = 0.93 if c_over_a is None else c_over_a
        A = np.array([[1.0, 0.0, 0.0], [-0.5, np.sqrt(3.0) / 2.0, 0.0], [0.0, 0.0, ca]])
        basis = np.array([[0.0, 0.0, 0.0]])
    elif name == "Fmmm":
        ba = 1.0 if b_over_a is None else b_over_a
        ca = 1.0 if c_over_a is None else c_over_a
        A = np.array([[0.0, 0.5 * ba, 0.5 * ca], [0.5, 0.0, 0.5 * ca], [0.5, 0.5 * ba, 0.0]])
        basis = np.array([[0.0, 0.0, 0.0]])
    elif name == "I41amd":
        ca = 0.55 if c_over_a is None else c_over_a
        A = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.5, 0.5, 0.5 * ca]])
        basis = np.array([[0.0, 0.0, 0.0], [-0.25, 0.25, 0.5]])
    elif name == "diamond":
        A = np.array([[0.0, 0.5, 0.5], [0.5, 0.0, 0.5], [0.5, 0.5, 0.0]])
        basis = np.array([[0.0, 0.0, 0.0], [0.25, 0.25, 0.25]])
    else:
        raise ValueError(name)
    vol = abs(np.linalg.det(A))
    nat = len(basis)
    scale = (nat * V_atom / vol) ** (1.0 / 3.0)
    A = A * scale
    pos = basis @ A
    B = 2.0 * np.pi * np.linalg.inv(A).T
    return A, B, pos


class CrystalLattice:
    def __init__(self, A, B, pos, diel, gmax_el=20.0, ew_cut=6.2):
        self.A, self.B, self.pos, self.diel = A, B, pos, diel
        self.B_inv = np.linalg.inv(B)
        self.nat = len(pos)
        self.vol = abs(np.linalg.det(A))
        self.m_p = diel.sp["m_p"]
        self.eta = np.sqrt(np.pi) / (self.vol ** (1.0 / 3.0)) * (self.nat ** (1.0 / 6.0))
        self.ew_cut = ew_cut
        self.kap = 2.0 * self.eta
        k_F, n_au = diel.k_F, diel.n_au
        self.C6 = -64.0 * np.pi ** 2 * n_au
        self.C8 = -(256.0 / 5.0) * np.pi ** 2 * (k_F ** 2) * n_au + 3.0 * (self.kap ** 2) * self.C6

        rcut_c, rcut_e = ew_cut / self.eta, 28.0 / self.kap
        rcut = max(rcut_c, rcut_e)
        nmax = np.ceil(rcut * np.linalg.norm(B, axis=1) / (2.0 * np.pi)).astype(int) + 2
        gn = np.mgrid[-nmax[0]:nmax[0]+1, -nmax[1]:nmax[1]+1, -nmax[2]:nmax[2]+1].reshape(3, -1).T
        self.R_all = gn @ A

        self.pair_R_coul, self.pair_H_coul = {}, {}
        self.pair_R_el, self.pair_H_el = {}, {}
        self.d_nn = np.inf
        eta, kap = self.eta, self.kap
        for k in range(self.nat):
            for kp in range(self.nat):
                dr = self.R_all + (pos[kp] - pos[k])[None, :]
                r = np.linalg.norm(dr, axis=1)
                mc = (r > 1e-12) & (r < rcut_c)
                dr_m, r_m, R_m = dr[mc], r[mc], self.R_all[mc]
                if len(r_m) > 0:
                    self.d_nn = min(self.d_nn, float(np.min(r_m)))
                erfc_r = erfc(eta * r_m)
                exp_r = (2.0 * eta / np.sqrt(np.pi)) * np.exp(-(eta * r_m) ** 2)
                c1 = -(erfc_r / r_m ** 3 + exp_r / r_m ** 2)
                c2 = 3.0 * erfc_r / r_m ** 3 + exp_r * (3.0 / r_m ** 2 + 2.0 * eta ** 2)
                rh = dr_m / r_m[:, None]
                self.pair_R_coul[(k, kp)] = R_m
                self.pair_H_coul[(k, kp)] = c1[:, None, None] * np.eye(3)[None] + c2[:, None, None] * (rh[:, :, None] * rh[:, None, :])

                me = (r > 1e-12) & (r < rcut_e)
                dr_e, r_e, R_e = dr[me], r[me], self.R_all[me]
                u = kap * r_e
                eu = np.exp(-u)
                c1_e = self.C6 * (-eu / (32.0 * np.pi * kap)) + self.C8 * (-(1.0 + u) * eu / (192.0 * np.pi * kap ** 3))
                c2_e = self.C6 * (r_e * eu / (32.0 * np.pi)) + self.C8 * ((r_e ** 2) * eu / (192.0 * np.pi * kap))
                rhe = dr_e / r_e[:, None]
                self.pair_R_el[(k, kp)] = R_e
                self.pair_H_el[(k, kp)] = c1_e[:, None, None] * np.eye(3)[None] + c2_e[:, None, None] * (rhe[:, :, None] * rhe[:, None, :])

        a_lens = np.linalg.norm(A, axis=1)
        gcut = 2.0 * eta * ew_cut
        mm = np.ceil(gcut * a_lens / (2.0 * np.pi)).astype(int) + 1
        G = np.mgrid[-mm[0]:mm[0]+1, -mm[1]:mm[1]+1, -mm[2]:mm[2]+1].reshape(3, -1).T @ B
        self.G_ew = G[np.sum(G ** 2, axis=1) < gcut ** 2]

        mm2 = np.ceil(gmax_el * a_lens / (2.0 * np.pi)).astype(int) + 1
        Gel = np.mgrid[-mm2[0]:mm2[0]+1, -mm2[1]:mm2[1]+1, -mm2[2]:mm2[2]+1].reshape(3, -1).T @ B
        self.G_el = Gel[np.sum(Gel ** 2, axis=1) < gmax_el ** 2]

        self.C0_coul = self._C_coul(np.zeros(3))
        self.C0_el = self._C_el(np.zeros(3))

    def _C_coul(self, q):
        Cm = np.zeros((self.nat, self.nat, 3, 3), dtype=complex)
        qG = self.G_ew + q[None, :]
        qG2 = np.sum(qG ** 2, axis=1)
        nz = qG2 > 1e-18
        qGv, qG2v = qG[nz], qG2[nz]
        fac = -(4.0 * np.pi / self.vol) * np.exp(-qG2v / (4.0 * self.eta ** 2)) / qG2v
        for k in range(self.nat):
            for kp in range(self.nat):
                Rm, Hm = self.pair_R_coul[(k, kp)], self.pair_H_coul[(k, kp)]
                vr = np.einsum("i,iab->ab", np.exp(1j * (Rm @ q)), Hm)
                vg = np.einsum("i,ia,ib->ab", fac * np.exp(-1j * (qGv @ (self.pos[kp] - self.pos[k]))), qGv, qGv)
                Cm[k, kp] = vr + vg
        return Cm

    def _C_el(self, q):
        Cm = np.zeros((self.nat, self.nat, 3, 3), dtype=complex)
        qG = self.G_el + q[None, :]
        qG2 = np.sum(qG ** 2, axis=1)
        nz = qG2 > 1e-18
        qGv, qG2v = qG[nz], qG2[nz]
        v_rem = self.diel.v_el_static(np.sqrt(qG2v)) - (
            self.C6 / (qG2v + self.kap ** 2) ** 3 + self.C8 / (qG2v + self.kap ** 2) ** 4
        )
        fac = -(1.0 / self.vol) * v_rem
        for k in range(self.nat):
            for kp in range(self.nat):
                Rm, Hm = self.pair_R_el[(k, kp)], self.pair_H_el[(k, kp)]
                vr = np.einsum("i,iab->ab", np.exp(1j * (Rm @ q)), Hm)
                vg = np.einsum("i,ia,ib->ab", fac * np.exp(-1j * (qGv @ (self.pos[kp] - self.pos[k]))), qGv, qGv)
                Cm[k, kp] = vr + vg
        return Cm

    def dynmat(self, q, include_el=True):
        Ctot = self._C_coul(q) + (self._C_el(q) if include_el else 0.0)
        C0 = self.C0_coul + (self.C0_el if include_el else 0.0)
        D = np.zeros((3 * self.nat, 3 * self.nat), dtype=complex)
        for k in range(self.nat):
            ons = np.sum(C0[k, :], axis=0)
            for kp in range(self.nat):
                blk = -Ctot[k, kp]
                if k == kp:
                    blk = blk + ons
                D[3 * k:3 * k + 3, 3 * kp:3 * kp + 3] = blk
        return 0.5 * (D + D.conj().T) / self.m_p

    def static_energies(self):
        eta, kap = self.eta, self.kap
        E_r, E_er = 0.0, 0.0
        rc_c, rc_e = self.ew_cut / eta, 28.0 / kap
        for k in range(self.nat):
            for kp in range(self.nat):
                r = np.linalg.norm(self.R_all + (self.pos[kp] - self.pos[k])[None, :], axis=1)
                mc = (r > 1e-12) & (r < rc_c)
                E_r += 0.5 * np.sum(erfc(eta * r[mc]) / r[mc])
                me = (r > 1e-12) & (r < rc_e)
                re = r[me]
                u = kap * re
                eu = np.exp(-u)
                E_er += 0.5 * np.sum(
                    self.C6 * (1.0 + u) * eu / (32.0 * np.pi * kap ** 3)
                    + self.C8 * (3.0 + 3.0 * u + u ** 2) * eu / (192.0 * np.pi * kap ** 5)
                )
        f_sub_0 = self.C6 / (32.0 * np.pi * kap ** 3) + 3.0 * self.C8 / (192.0 * np.pi * kap ** 5)
        v_sub_0 = self.C6 / (kap ** 6) + self.C8 / (kap ** 8)
        G2 = np.sum(self.G_ew ** 2, axis=1)
        nz = G2 > 1e-12
        S2 = np.abs(np.sum(np.exp(1j * (self.G_ew[nz] @ self.pos.T)), axis=1)) ** 2
        E_mad = (
            E_r
            + (2.0 * np.pi / self.vol) * np.sum(S2 * np.exp(-G2[nz] / (4.0 * eta ** 2)) / G2[nz])
            - self.nat * eta / np.sqrt(np.pi)
            - np.pi * (self.nat ** 2) / (2.0 * self.vol * eta ** 2)
        ) / self.nat
        Gel2 = np.sum(self.G_el ** 2, axis=1)
        nz2 = Gel2 > 1e-12
        G2n = Gel2[nz2]
        S2el = np.abs(np.sum(np.exp(1j * (self.G_el[nz2] @ self.pos.T)), axis=1)) ** 2
        v_rem = self.diel.v_el_static(np.sqrt(G2n)) - (self.C6 / (G2n + kap ** 2) ** 3 + self.C8 / (G2n + kap ** 2) ** 4)
        E2 = np.sum(S2el * v_rem) / (2.0 * self.nat * self.vol) + (
            E_er + 0.5 * self.nat * f_sub_0 - 0.5 * (self.nat ** 2 / self.vol) * v_sub_0
        ) / self.nat
        return float(E_mad), float(E2)

    def phonon_thermodynamics(self, Nq=8):
        u = (np.arange(Nq) + 0.5) / Nq - 0.5
        uu, vv, ww = np.meshgrid(u, u, u, indexing="ij")
        qpts = np.stack([uu.ravel(), vv.ravel(), ww.ravel()], axis=1) @ self.B
        T_au = self.diel.sp["T_au"]
        w2 = np.array([np.linalg.eigvalsh(self.dynmat(q, True)) for q in qpts if np.linalg.norm(q) > 1e-12])
        n_imag = int(np.sum(w2 < 0))
        if n_imag > 0:
            return dict(stable=False, n_imag=n_imag, n_tot=w2.size, w_min_K=-float(np.sqrt(abs(np.min(w2))) * HA_TO_K))
        w = np.sqrt(w2)
        E_zpe = float(0.5 * np.mean(np.sum(w, axis=1)) / self.nat)
        F_ph = float(E_zpe + T_au * np.mean(np.sum(np.log1p(-np.exp(-w / T_au)), axis=1)) / self.nat)
        u2_T = float(np.mean(np.sum((1.0 / (2.0 * self.m_p * w)) / np.tanh(w / (2.0 * T_au)), axis=1)) / self.nat)
        return dict(
            stable=True, n_imag=0, w_mean_K=float(np.mean(w) * HA_TO_K),
            E_zpe=E_zpe, F_ph=F_ph, gamma_LT=float(np.sqrt(u2_T) / self.d_nn),
        )


def compute_harmonic_kernel_mc(lat, Wep_func=None, Npair=12000, seed=42):
    rng = np.random.default_rng(seed)
    sp = lat.diel.sp
    k_F, nu0, n_au, m_p = sp["k_F"], sp["nu0"], sp["n_au"], sp["m_p"]

    def rand_sph(N):
        z = rng.uniform(-1.0, 1.0, N)
        phi = rng.uniform(0.0, 2.0 * np.pi, N)
        r = np.sqrt(1.0 - z ** 2)
        return np.stack([r * np.cos(phi), r * np.sin(phi), z], axis=1)

    Kvecs = k_F * (rand_sph(Npair) - rand_sph(Npair))
    Knorm = np.linalg.norm(Kvecs, axis=1)
    q_fold = ((Kvecs @ lat.B_inv) - np.round(Kvecs @ lat.B_inv)) @ lat.B
    Wep = lat.diel.W_ep_static(Knorm) if Wep_func is None else Wep_func(Knorm)

    nmodes = 3 * lat.nat
    w2_s = np.empty((Npair, nmodes))
    wt_s = np.empty((Npair, nmodes))
    pref = nu0 * (n_au / (lat.nat * m_p))
    for i in range(Npair):
        ev, vec = np.linalg.eigh(lat.dynmat(q_fold[i], True))
        K = Kvecs[i]
        fv = (np.exp(1j * (lat.pos @ K))[:, None] * K[None, :]).reshape(-1)
        w2_s[i] = ev
        wt_s[i] = pref * (Wep[i] ** 2) * (np.abs(fv.conj() @ vec) ** 2)

    cl = wt_s / w2_s
    lam_arr = np.sum(cl, axis=1)
    lam = float(np.mean(lam_arr))
    lam_err = float(np.std(lam_arr) / np.sqrt(Npair))
    Lsum = float(np.mean(np.sum(wt_s, axis=1)))
    w_log_K = float(np.exp(np.mean(np.sum(cl * 0.5 * np.log(w2_s), axis=1)) / lam) * HA_TO_K)
    w_2_K = float(np.sqrt(Lsum / lam) * HA_TO_K)

    w_all = np.sqrt(w2_s).ravel()
    wt_all = (wt_s / Npair).ravel()
    edges = np.linspace(0.0, float(np.max(w_all)) * 1.02, 201)
    hist_wt, _ = np.histogram(w_all, bins=edges, weights=wt_all)
    nz = hist_wt > 0
    wc2 = (0.5 * (edges[:-1] + edges[1:]))[nz] ** 2
    hb = hist_wt[nz]

    def lam_fn(nu_arr):
        nu = np.asarray(nu_arr, dtype=float)
        return np.sum(hb[None, :] / (wc2[None, :] + nu.ravel()[:, None] ** 2), axis=1).reshape(nu.shape)

    return dict(lam=lam, lam_err=lam_err, w_log_K=w_log_K, w_2_K=w_2_K, sqrt_Lsum_K=float(np.sqrt(Lsum) * HA_TO_K), lam_ph_func=lam_fn, wc2=wc2, hb=hb)


# =============================================================================
# 4. CACHED FULL 2D (k, i*omega_n) MATSUBARA MIGDAL-ELIASHBERG SOLVER (NO mu*!)
# =============================================================================
def build_k_grid(k_F, k_max_fac=10.0, n_panel=7):
    eps_l = [1e-4, 5e-4, 2e-3, 1e-2, 5e-2, 2e-1]
    pts = [0.0, 0.4] + [1.0 - e for e in reversed(eps_l)] + [1.0] + [1.0 + e for e in eps_l] + [1.6, 2.5, 4.5, k_max_fac]
    pts = sorted(list(set([p for p in pts if p <= k_max_fac])))
    if pts[-1] < k_max_fac:
        pts.append(k_max_fac)
    xi, wi = np.polynomial.legendre.leggauss(n_panel)
    ks = [k_F * (0.5 * (b - a) * xi + 0.5 * (b + a)) for a, b in zip(pts[:-1], pts[1:])]
    ws = [k_F * (0.5 * (b - a) * wi) for a, b in zip(pts[:-1], pts[1:])]
    return np.concatenate(ks), np.concatenate(ws)


def build_matsubara_grid(T_au, E_F, n_exact=32, w_max_EF=50.0, n_tail=36):
    n_max_int = int(np.ceil((w_max_EF * E_F / (np.pi * T_au) - 1.0) / 2.0))
    idx_ex = np.arange(n_exact, dtype=float)
    w_ex = np.ones(n_exact, dtype=float)
    if n_max_int <= n_exact:
        n_nodes, weights = idx_ex[:n_max_int], w_ex[:n_max_int]
    else:
        edges = np.geomspace(n_exact - 0.5, n_max_int - 0.5, n_tail + 1)
        n_nodes = np.concatenate([idx_ex, 0.5 * (edges[:-1] + edges[1:])])
        weights = np.concatenate([w_ex, edges[1:] - edges[:-1]])
    return n_nodes, (2.0 * n_nodes + 1.0) * np.pi * T_au, weights


class Eliashberg2DCache:
    """
    Precomputes the momentum- and frequency-resolved dynamic screened Coulomb tensor
    Wbar_ee(k, k'; i*nu) and G0W0 normal self-energy Z_e(k, i*w_n) ONCE for a given
    (T_K, coulomb_mode), enabling 0.15s solves for arbitrary phonon kernels lam_ph(i*nu)!
    """
    def __init__(self, T_K, sp, stls, coulomb_mode="RPA", include_Ze=True,
                 k_max_fac=10.0, w_max_EF=50.0, n_panel=7, n_exact=32, n_tail=36):
        self.T_K = T_K
        self.T_au = T_K / HA_TO_K
        self.sp = sp
        self.coulomb_mode = coulomb_mode
        self.k_F = sp["k_F"]
        self.E_F = sp["E_F_e"]
        self.nu0 = sp["nu0"]
        self.omega_pe2 = 4.0 * np.pi * sp["n_au"]

        self.k_grid, self.wk = build_k_grid(self.k_F, k_max_fac=k_max_fac, n_panel=n_panel)
        self.Nk = len(self.k_grid)
        self.xi_k = 0.5 * self.k_grid ** 2 - self.E_F
        self.wt_k = self.wk * (self.k_grid ** 2) / (2.0 * np.pi ** 2)
        self.ikF = int(np.argmin(np.abs(self.k_grid - self.k_F)))

        self.n_nodes, self.w_nodes, self.w_M = build_matsubara_grid(
            self.T_au, self.E_F, n_exact=n_exact, w_max_EF=w_max_EF, n_tail=n_tail
        )
        self.Nw = len(self.w_nodes)
        self.nu_diff = np.abs(self.w_nodes[:, None] - self.w_nodes[None, :])
        self.nu_sum = self.w_nodes[:, None] + self.w_nodes[None, :]

        # Analytic log-singularity matrix M_log
        k_max = k_max_fac * self.k_F
        ki, kj = self.k_grid[:, None], self.k_grid[None, :]
        with np.errstate(divide="ignore", invalid="ignore"):
            lk = (kj / ki) * np.log(np.abs((ki + kj) / (ki - kj)))
        np.fill_diagonal(lk, 0.0)
        self.M_log = (1.0 / np.pi) * lk * self.wk[None, :]
        U = k_max / self.k_grid
        I_bar = self.k_grid * (U + 0.5 * (U ** 2 - 1.0) * np.log(np.abs((U + 1.0) / (U - 1.0))))
        np.fill_diagonal(self.M_log, (1.0 / np.pi) * I_bar - np.sum(self.M_log, axis=1))

        self.dZ_e = np.zeros((self.Nk, self.Nw))
        if coulomb_mode == "ZERO":
            self.Wbar_reg_grid = None
            self.B_flat = None
            self.c_tot_mat = None
            self.Z_e_kF0 = 1.0
            return

        nu_max = 2.0 * self.w_nodes[-1] * 1.001
        nu_grid = np.unique(np.concatenate([
            [0.0], np.geomspace(1e-3 * self.T_au, 0.5 * self.E_F, 40), np.geomspace(0.5 * self.E_F, nu_max, 40)
        ]))
        self.M_nu = len(nu_grid)

        # Compute Wbar_reg(nu_grid, k_i, k_j) via 1D cumulative spline antiderivative
        q_max = 2.0 * np.max(self.k_grid) * 1.01
        q_panels = sorted(list(set([p for p in [0.0, 0.02*self.k_F, 0.1*self.k_F, 0.5*self.k_F, 1.5*self.k_F,
                                                1.95*self.k_F, 2.0*self.k_F, 2.05*self.k_F, 2.5*self.k_F,
                                                4.0*self.k_F, 8.0*self.k_F, q_max] if p <= q_max])))
        if q_panels[-1] < q_max:
            q_panels.append(q_max)
        q_pts = np.concatenate([[0.0]] + [np.linspace(a, b, 50)[1:] for a, b in zip(q_panels[:-1], q_panels[1:])])
        q_nz = q_pts[1:]
        v_nz = 4.0 * np.pi / (q_nz ** 2)
        G_s = stls["G_func"](q_nz)
        G_m = 0.5 * G_s
        x_nz = q_nz / (2.0 * self.k_F)
        c_sing = np.where(nu_grid > 1e-14, 1.0 / (1.0 + self.omega_pe2 / np.maximum(nu_grid, 1e-30) ** 2), 0.0)
        Pi0 = (self.k_F / np.pi ** 2) * lindhard_imag(x_nz[None, :], nu_grid[:, None] / (q_nz[None, :] * self.k_F))
        if coulomb_mode == "RPA":
            W = v_nz[None, :] / (1.0 + v_nz[None, :] * Pi0)
        elif coulomb_mode == "STLS_Landau":
            veff = v_nz * (1.0 - G_s)
            W = veff[None, :] / (1.0 + veff[None, :] * Pi0)
        elif coulomb_mode == "STLS_et":
            W = v_nz[None, :] / (1.0 + (v_nz * (1.0 - G_s))[None, :] * Pi0)
        elif coulomb_mode == "KO_charge":
            chi_p = -Pi0 / (1.0 + (v_nz * (1.0 - G_s))[None, :] * Pi0)
            W = v_nz[None, :] + ((v_nz * (1.0 - G_s)) ** 2)[None, :] * chi_p
        elif coulomb_mode == "KO_full":
            chi_p = -Pi0 / (1.0 + (v_nz * (1.0 - G_s))[None, :] * Pi0)
            chi_m = -Pi0 / (1.0 - (v_nz * G_m)[None, :] * Pi0)
            W = v_nz[None, :] + ((v_nz * (1.0 - G_s)) ** 2)[None, :] * chi_p - 3.0 * ((v_nz * G_m) ** 2)[None, :] * chi_m
        else:
            raise ValueError(coulomb_mode)

        integ = np.zeros((self.M_nu, len(q_pts)))
        integ[:, 1:] = q_nz[None, :] * (W - c_sing[:, None] * v_nz[None, :])
        cs_F = CubicSpline(q_pts, integ, axis=1).antiderivative()
        kp = self.k_grid[:, None] + self.k_grid[None, :]
        km = np.abs(self.k_grid[:, None] - self.k_grid[None, :])
        self.Wbar_reg_grid = (cs_F(kp) - cs_F(km)) / (2.0 * self.k_grid[:, None] * self.k_grid[None, :])[None, :, :]
        self.Wbar_flat = self.Wbar_reg_grid.reshape(self.M_nu * self.Nk, self.Nk)

        cs_basis = CubicSpline(nu_grid, np.eye(self.M_nu), axis=0)
        B_d = cs_basis(self.nu_diff)
        B_s = cs_basis(self.nu_sum)
        self.B_flat = ((B_d + B_s) * self.w_M[None, :, None]).reshape(self.Nw, self.Nw * self.M_nu)

        def cs_ex(nu):
            return np.where(nu > 1e-14, 1.0 / (1.0 + self.omega_pe2 / np.maximum(nu, 1e-30) ** 2), 0.0)

        self.c_tot_mat = (cs_ex(self.nu_diff) + cs_ex(self.nu_sum)) * self.w_M[None, :]

        if include_Ze:
            # Vectorized G0W0 dZ_e using the SAME B_d - B_s interpolation basis!
            g_norm = self.w_nodes[None, :] / (self.w_nodes[None, :] ** 2 + self.xi_k[:, None] ** 2)
            G_z = (self.Wbar_flat @ (self.wt_k[:, None] * g_norm)).reshape(self.M_nu, self.Nk, self.Nw)
            B_z = ((B_d - B_s) * self.w_M[None, :, None]).reshape(self.Nw, self.Nw * self.M_nu)
            term_reg = G_z.transpose(1, 2, 0).reshape(self.Nk, self.Nw * self.M_nu) @ B_z.T
            c_z = (cs_ex(self.nu_diff) - cs_ex(self.nu_sum)) * self.w_M[None, :]
            term_log = (self.M_log @ g_norm) @ c_z.T
            self.dZ_e = -(self.T_au / self.w_nodes[None, :]) * (term_reg + term_log)
        self.Z_e_kF0 = 1.0 + float(self.dZ_e[self.ikF, 0])

    def solve_rho(self, lam_ph_func):
        lam_diff = lam_ph_func(self.nu_diff)
        lam_sum = lam_ph_func(self.nu_sum)
        lam_0 = float(lam_ph_func(np.array([0.0]))[0])
        np.fill_diagonal(lam_diff, 0.0)
        lam_tot_mat = (lam_diff + lam_sum) * self.w_M[None, :]

        n_int_max = int(np.ceil(self.n_nodes[-1])) + 1
        m_all = np.arange(1, n_int_max + 2)
        csum_lam = np.concatenate([[0.0], np.cumsum(lam_ph_func(2.0 * m_all * np.pi * self.T_au))])
        dZ_ph_no0 = (2.0 * np.pi * self.T_au / self.w_nodes) * np.interp(self.n_nodes, np.arange(len(csum_lam)), csum_lam)
        Z_tot = 1.0 + self.dZ_e + dZ_ph_no0[None, :]
        Z_full = Z_tot + (np.pi * self.T_au * lam_0 / self.w_nodes)[None, :]
        P_k = Z_full / ((Z_full * self.w_nodes[None, :]) ** 2 + self.xi_k[:, None] ** 2)

        Nk, Nw, T_au, nu0, wt_k = self.Nk, self.Nw, self.T_au, self.nu0, self.wt_k
        has_c = self.coulomb_mode != "ZERO"
        if has_c:
            M_nu, Wbar_flat, B_flat, M_log, c_tot_T = self.M_nu, self.Wbar_flat, self.B_flat, self.M_log, self.c_tot_mat.T

        def matvec(vec):
            F = P_k * vec.reshape(Nk, Nw)
            RHS = (T_au * (lam_tot_mat @ ((wt_k @ F) / nu0)))[None, :]
            if has_c:
                G_reg = (Wbar_flat @ (wt_k[:, None] * F)).reshape(M_nu, Nk, Nw)
                RHS = RHS - T_au * (G_reg.transpose(1, 2, 0).reshape(Nk, Nw * M_nu) @ B_flat.T) - T_au * ((M_log @ F) @ c_tot_T)
            return (RHS / Z_tot).ravel()

        op = LinearOperator((Nk * Nw, Nk * Nw), matvec=matvec, dtype=float)
        v0 = (np.where(self.w_nodes < 0.05 * self.E_F, 1.0, -0.05)[None, :] * np.ones((Nk, 1))).ravel()
        evals, _ = eigs(op, k=2, which="LR", v0=v0, tol=1e-7, maxiter=300)
        return float(np.max(np.real(evals)))


def find_Tc_from_cache(lam_ph_func, cache_dict, T_grid, cm):
    rhos = np.array([cache_dict[(T, cm)].solve_rho(lam_ph_func) for T in T_grid])
    # Interpolate rho vs log(T) with CubicSpline to find the crossing rho(T_c) == 1.
    logT = np.log(T_grid)
    cs = CubicSpline(logT, rhos)
    if rhos[0] < 1.0:
        return 0.0, float(rhos[-1])
    Tc = float(np.exp(brentq(lambda lt: float(cs(lt)) - 1.0, logT[0], logT[-1], xtol=1e-6)))
    return Tc, float(rhos[-1])


def solve_1d_eliashberg_rho(T_K, lam_ph_func, mu_star, w_cut_K, w_mat_K=None):
    """
    Linearized 1D isotropic Matsubara Eliashberg eigenvalue rho(T, mu*) with
    Anderson cancellation of lambda(0) and Coulomb cutoff w_cut_K.
    """
    T_au = T_K / HA_TO_K
    w_cut_au = w_cut_K / HA_TO_K
    w_mat_au = w_cut_au if w_mat_K is None else (w_mat_K / HA_TO_K)
    N_mat = max(2, int(np.floor((w_mat_au / (np.pi * T_au) + 1.0) / 2.0)))
    N_c = min(N_mat, max(1, int(np.floor((w_cut_au / (np.pi * T_au) + 1.0) / 2.0))))
    idx = np.arange(N_mat)
    nu_m = 2.0 * np.pi * np.arange(2 * N_mat + 1) * T_au
    lm = lam_ph_func(nu_m)
    d = (2.0 * idx + 1.0) + 2.0 * (np.cumsum(lm)[:N_mat] - lm[0])
    K = lm[np.abs(idx[:, None] - idx[None, :])] + lm[idx[:, None] + idx[None, :] + 1]
    np.fill_diagonal(K, lm[2 * idx + 1])
    if mu_star != 0.0:
        K[:N_c, :N_c] -= 2.0 * mu_star
    inv_sd = 1.0 / np.sqrt(d)
    M = (inv_sd[:, None] * K) * inv_sd[None, :]
    rho = float(eigh(M, eigvals_only=True, subset_by_index=[N_mat - 1, N_mat - 1])[0])
    return rho, N_c, N_mat


def invert_mu_star_1d(T_K, lam_ph_func, target_rho, w_cut_K, w_mat_K=None):
    return float(
        brentq(
            lambda ms: solve_1d_eliashberg_rho(T_K, lam_ph_func, ms, w_cut_K, w_mat_K)[0] - target_rho,
            -0.05, 0.50, xtol=1e-7,
        )
    )


def build_brovman_kagan_quad(k_F, nr=24, nphi=32):
    """Smooth 2D Gauss-Legendre polar quadrature of the 3-leg fermion ring (for q_i > 2 k_F)."""
    xi_r, wi_r = np.polynomial.legendre.leggauss(nr)
    u_gl = 0.5 * (xi_r + 1.0)
    wu_gl = 0.5 * wi_r
    rho_gl = k_F * np.sqrt(1.0 - u_gl ** 2)
    w_rad = 2.0 * (k_F ** 3) * (u_gl ** 2) * wu_gl
    phi_gl = (2.0 * np.pi / nphi) * np.arange(nphi)
    KX = rho_gl[:, None] * np.cos(phi_gl)[None, :]
    KY = rho_gl[:, None] * np.sin(phi_gl)[None, :]
    W2D = (2.0 / ((2.0 * np.pi) ** 3)) * (w_rad[:, None] * (2.0 * np.pi / nphi))
    return KX, KY, W2D


def lambda3_ring_quad(q1, q2, q3, quad_data):
    KX, KY, W2D = quad_data
    q2x = (q3 ** 2 - q1 ** 2 - q2 ** 2) / (2.0 * q1)
    q2y = np.sqrt(max(q2 ** 2 - q2x ** 2, 0.0))
    q3x, q3y = -(q1 + q2x), -q2y
    d1 = -(KX * q1 + 0.5 * q1 ** 2)
    d3 = +(KX * q3x + KY * q3y) - 0.5 * q3 ** 2
    return float(np.sum(W2D / (d1 * d3)))


def compute_brovman_kagan_E3(A, B, pos, diel, G_cut=24.0, nr=24, nphi=48, match_pw_basis=False):
    """
    3rd-order electron-gas (Brovman-Kagan ring) energy per atom:
      E^(3)/atom = (Omega_cell / N_at) * sum_{G1+G2+G3=0} Lambda_0^(3)(G1,G2,G3) W_{G1} W_{G2} W_{G3}
    with statically screened electron-proton vertices W_G = -(S(G)/Omega_cell) W_ep(G).
    """
    vol = abs(np.linalg.det(A))
    nat = len(pos)
    k_F = diel.k_F
    quad_data = build_brovman_kagan_quad(k_F, nr=nr, nphi=nphi)
    mm = np.ceil(G_cut * np.linalg.norm(A, axis=1) / (2.0 * np.pi)).astype(int) + 1
    Ga = np.mgrid[-mm[0]:mm[0]+1, -mm[1]:mm[1]+1, -mm[2]:mm[2]+1].reshape(3, -1).T @ B
    Gna = np.linalg.norm(Ga, axis=1)
    SG = np.sum(np.exp(-1j * (Ga @ pos.T)), axis=1)
    m = (Gna > 1e-8) & (Gna < G_cut) & (np.abs(SG) > 1e-8)
    Gm, qm, SGm = Ga[m], Gna[m], SG[m]
    W_G = -(SGm / vol) * diel.W_ep_static(qm)
    cache = {}
    s3 = 0.0
    n_tri = 0
    if match_pw_basis:
        for i in range(len(Gm)):
            G1, q1, w1 = Gm[i], qm[i], W_G[i]
            for j in range(len(Gm)):
                G3, q3, w3 = Gm[j], qm[j], W_G[j]
                G2 = -(G1 + G3)
                q2 = float(np.linalg.norm(G2))
                if q2 < 1e-8:
                    continue
                sg2 = np.sum(np.exp(-1j * (pos @ G2)))
                if abs(sg2) < 1e-8:
                    continue
                w2 = -(sg2 / vol) * float(diel.W_ep_static(q2))
                key = (round(q1, 5), round(q2, 5), round(q3, 5))
                if key not in cache:
                    cache[key] = lambda3_ring_quad(q1, q2, q3, quad_data)
                s3 += cache[key] * float(np.real(w1 * w2 * w3))
                n_tri += 1
    else:
        mi = np.round(Gm @ A.T / (2.0 * np.pi)).astype(int)
        wmap = {tuple(mi[i]): (W_G[i], qm[i]) for i in range(len(mi))}
        for i in range(len(mi)):
            m1 = mi[i]
            w1, q1 = W_G[i], qm[i]
            for j in range(len(mi)):
                m2 = mi[j]
                m3 = (-m1[0] - m2[0], -m1[1] - m2[1], -m1[2] - m2[2])
                if m3 in wmap:
                    w2, q2 = W_G[j], qm[j]
                    w3, q3 = wmap[m3]
                    key = (round(q1, 5), round(q2, 5), round(q3, 5))
                    if key not in cache:
                        cache[key] = lambda3_ring_quad(q1, q2, q3, quad_data)
                    s3 += cache[key] * float(np.real(w1 * w2 * w3))
                    n_tri += 1
    return float((vol / nat) * s3), n_tri, len(cache)


# =============================================================================
# 5. FAST HALF-SPACE FACTORIZED 3D EWALD POTENTIAL, SSCHA & PIMD
# =============================================================================
def _build_1d_exp_full(coord, m_max, L_a):
    ang = (2.0 * np.pi / L_a) * coord
    e1 = np.cos(ang) - 1j * np.sin(ang)
    out = np.empty(coord.shape + (2 * m_max + 1,), dtype=np.complex128)
    out[..., m_max] = 1.0
    for m in range(1, m_max + 1):
        out[..., m_max + m] = out[..., m_max + m - 1] * e1
        out[..., m_max - m] = out[..., m_max + m].conj()
    return out


def _build_1d_exp_pos(coord, m_max, L_a):
    ang = (2.0 * np.pi / L_a) * coord
    e1 = np.cos(ang) - 1j * np.sin(ang)
    out = np.empty(coord.shape + (m_max + 1,), dtype=np.complex128)
    out[..., 0] = 1.0
    for m in range(1, m_max + 1):
        out[..., m] = out[..., m - 1] * e1
    return out


class FastEwaldHalfPotential:
    """
    Half-space (mz >= 0) factorized 3D separable Ewald potential with k^-6 + k^-8
    analytic acceleration and uniform-r^2 lookup table (FD force err ~5e-5, zero Friedel cutoff).
    """
    def __init__(self, L, N, diel, eta=1.9, kap=5.0, gcut=10.5):
        self.L = np.asarray(L, dtype=float)
        self.invL = 1.0 / self.L
        self.Omega = float(np.prod(self.L))
        self.N = int(N)
        self.diel = diel
        self.eta = float(eta)
        self.kap = float(kap)
        self.rcut = 0.495 * float(np.min(self.L))

        k_F, n_au = diel.k_F, diel.n_au
        self.C6 = -64.0 * np.pi ** 2 * n_au
        self.C8 = -(256.0 / 5.0) * np.pi ** 2 * (k_F ** 2) * n_au + 3.0 * (kap ** 2) * self.C6
        f_sub_0 = self.C6 / (32.0 * np.pi * kap ** 3) + 3.0 * self.C8 / (192.0 * np.pi * kap ** 5)
        v_sub_0 = self.C6 / (kap ** 6) + self.C8 / (kap ** 8)
        self.E_const_per_atom = -eta / np.sqrt(np.pi) - np.pi * n_au / (2.0 * eta ** 2) + 0.5 * f_sub_0 - 0.5 * n_au * v_sub_0

        self.mmax = np.ceil(gcut * self.L / (2.0 * np.pi)).astype(int)
        M0, M1, M2h = 2 * self.mmax[0] + 1, 2 * self.mmax[1] + 1, self.mmax[2] + 1
        self.M_shape = (M0, M1, M2h)
        g3x = (np.arange(M0) - self.mmax[0]) * (2.0 * np.pi * self.invL[0])
        g3y = (np.arange(M1) - self.mmax[1]) * (2.0 * np.pi * self.invL[1])
        g3z = np.arange(M2h) * (2.0 * np.pi * self.invL[2])
        GX, GY, GZ = np.meshgrid(g3x, g3y, g3z, indexing="ij")
        G2 = GX ** 2 + GY ** 2 + GZ ** 2
        mask = (G2 > 1e-12) & (G2 < gcut ** 2)
        V3 = np.zeros_like(G2)
        G2m = G2[mask]
        V3[mask] = (
            (4.0 * np.pi / G2m) * np.exp(-G2m / (4.0 * eta ** 2))
            + diel.v_el_static(np.sqrt(G2m))
            - (self.C6 / (G2m + kap ** 2) ** 3 + self.C8 / (G2m + kap ** 2) ** 4)
        )
        # Half-space weight: mz == 0 has weight 1 (both +G and -G in plane); mz > 0 has weight 2!
        w_half = np.ones((1, 1, M2h))
        w_half[:, :, 1:] = 2.0
        V3w = V3 * w_half
        self.V3_E = np.ascontiguousarray(V3w / (2.0 * self.Omega))
        self.VX3 = np.ascontiguousarray((V3w * GX / self.Omega).reshape(M0 * M1, M2h))
        self.VY3 = np.ascontiguousarray((V3w * GY / self.Omega).reshape(M0 * M1, M2h))
        self.VZ3 = np.ascontiguousarray((V3w * GZ / self.Omega).reshape(M0 * M1, M2h))

        # FS wavevectors (0 < |K| <= 2 k_F) with exact half-space multiplicity w_half
        m_fs = (G2 > 1e-12) & (G2 <= (2.0 * k_F) ** 2)
        self.G_fs_idx = np.argwhere(m_fs)
        self.G_fs_norm = np.sqrt(G2[m_fs])
        self.G_fs_mult = np.where(self.G_fs_idx[:, 2] == 0, 1.0, 2.0)

        # First Bragg shell (4.0 < |G| < 7.5 a_B^-1) for melting/crystallization order parameter
        m_br = (G2 > 4.0 ** 2) & (G2 < 7.5 ** 2)
        self.G_br_idx = np.argwhere(m_br)

        self.iu, self.ju = np.triu_indices(self.N, k=1)
        self.r_tab_min = 0.15
        self.r2_min = self.r_tab_min ** 2
        self.r2_max = self.rcut ** 2
        self.N_tab = 8192
        self.inv_dr2 = (self.N_tab - 1) / (self.r2_max - self.r2_min)
        r_g = np.sqrt(np.linspace(self.r2_min, self.r2_max, self.N_tab))
        u_g = kap * r_g
        eu_g = np.exp(-u_g)
        erfc_g = erfc(eta * r_g)
        expc_g = (2.0 * eta / np.sqrt(np.pi)) * np.exp(-(eta * r_g) ** 2)
        self.v_tab = erfc_g / r_g + self.C6 * (1.0 + u_g) * eu_g / (32.0 * np.pi * kap ** 3) + self.C8 * (3.0 + 3.0 * u_g + u_g ** 2) * eu_g / (192.0 * np.pi * kap ** 5)
        self.f_tab = erfc_g / (r_g ** 3) + expc_g / (r_g ** 2) + self.C6 * eu_g / (32.0 * np.pi * kap) + self.C8 * (1.0 + u_g) * eu_g / (192.0 * np.pi * kap ** 3)

    def energy_and_forces_batch(self, R, return_rho3=False):
        single = R.ndim == 2
        if single:
            R = R[None, :, :]
        P, N, _ = R.shape
        M0, M1, M2h = self.M_shape

        dr = R[:, self.iu, :] - R[:, self.ju, :]
        dr -= self.L[None, None, :] * np.round(dr * self.invL[None, None, :])
        r2 = np.sum(dr ** 2, axis=2)
        mask = r2 < self.r2_max
        t_pos = (r2 - self.r2_min) * self.inv_dr2
        idx = np.clip(t_pos.astype(np.int64), 0, self.N_tab - 2)
        frac = np.clip(t_pos - idx, 0.0, 1.0)
        v_p = np.where(mask, self.v_tab[idx] + frac * (self.v_tab[idx + 1] - self.v_tab[idx]), 0.0)
        ndv = np.where(mask, self.f_tab[idx] + frac * (self.f_tab[idx + 1] - self.f_tab[idx]), 0.0)
        close = r2 < self.r2_min
        if np.any(close):
            rs = np.sqrt(r2[close])
            u = self.kap * rs
            eu = np.exp(-u)
            er = erfc(self.eta * rs)
            ec = (2.0 * self.eta / np.sqrt(np.pi)) * np.exp(-(self.eta * rs) ** 2)
            v_p[close] = er / rs + self.C6 * (1.0 + u) * eu / (32.0 * np.pi * self.kap ** 3) + self.C8 * (3.0 + 3.0 * u + u ** 2) * eu / (192.0 * np.pi * self.kap ** 5)
            ndv[close] = er / (rs ** 3) + ec / (rs ** 2) + self.C6 * eu / (32.0 * np.pi * self.kap) + self.C8 * (1.0 + u) * eu / (192.0 * np.pi * self.kap ** 3)

        U_real = np.sum(v_p, axis=1)
        f_p = ndv[:, :, None] * dr
        F_mat = np.zeros((P, N, N, 3))
        F_mat[:, self.iu, self.ju, :] = f_p
        F_mat[:, self.ju, self.iu, :] = -f_p
        F_real = np.sum(F_mat, axis=2)

        ex = _build_1d_exp_full(R[:, :, 0], self.mmax[0], self.L[0])
        ey = _build_1d_exp_full(R[:, :, 1], self.mmax[1], self.L[1])
        ez = _build_1d_exp_pos(R[:, :, 2], self.mmax[2], self.L[2])
        exy = (ex[:, :, :, None] * ey[:, :, None, :]).reshape(P, N, M0 * M1)
        rho3_2d = np.matmul(exy.transpose(0, 2, 1), ez)
        rho3 = rho3_2d.reshape(P, M0, M1, M2h)
        U_rec = np.sum((rho3.real ** 2 + rho3.imag ** 2) * self.V3_E[None, ...], axis=(1, 2, 3))

        rho3c = rho3_2d.conj()
        ezT = ez.transpose(0, 2, 1)
        F_rec = np.empty((P, N, 3))
        for a, Va in enumerate((self.VX3, self.VY3, self.VZ3)):
            WT = np.matmul(Va[None, :, :] * rho3c, ezT).transpose(0, 2, 1)
            F_rec[:, :, a] = -np.sum(exy.real * WT.imag + exy.imag * WT.real, axis=2)

        U_tot = U_real + U_rec + self.N * self.E_const_per_atom
        F_tot = F_real + F_rec
        if single:
            return (float(U_tot[0]), F_tot[0], rho3[0]) if return_rho3 else (float(U_tot[0]), F_tot[0])
        return (U_tot, F_tot, rho3) if return_rho3 else (U_tot, F_tot)

    def energy_only_batch(self, R):
        """Fast energy-only evaluation (omitting force matrices) for scaled-coordinate virial pressure."""
        single = R.ndim == 2
        if single:
            R = R[None, :, :]
        P, N, _ = R.shape
        M0, M1, M2h = self.M_shape

        dr = R[:, self.iu, :] - R[:, self.ju, :]
        dr -= self.L[None, None, :] * np.round(dr * self.invL[None, None, :])
        r2 = np.sum(dr ** 2, axis=2)
        mask = r2 < self.r2_max
        t_pos = (r2 - self.r2_min) * self.inv_dr2
        idx = np.clip(t_pos.astype(np.int64), 0, self.N_tab - 2)
        frac = np.clip(t_pos - idx, 0.0, 1.0)
        v_p = np.where(mask, self.v_tab[idx] + frac * (self.v_tab[idx + 1] - self.v_tab[idx]), 0.0)
        close = r2 < self.r2_min
        if np.any(close):
            rs = np.sqrt(r2[close])
            u = self.kap * rs
            eu = np.exp(-u)
            er = erfc(self.eta * rs)
            v_p[close] = er / rs + self.C6 * (1.0 + u) * eu / (32.0 * np.pi * self.kap ** 3) + self.C8 * (3.0 + 3.0 * u + u ** 2) * eu / (192.0 * np.pi * self.kap ** 5)
        U_real = np.sum(v_p, axis=1)

        ex = _build_1d_exp_full(R[:, :, 0], self.mmax[0], self.L[0])
        ey = _build_1d_exp_full(R[:, :, 1], self.mmax[1], self.L[1])
        ez = _build_1d_exp_pos(R[:, :, 2], self.mmax[2], self.L[2])
        exy = (ex[:, :, :, None] * ey[:, :, None, :]).reshape(P, N, M0 * M1)
        rho3 = np.matmul(exy.transpose(0, 2, 1), ez).reshape(P, M0, M1, M2h)
        U_rec = np.sum((rho3.real ** 2 + rho3.imag ** 2) * self.V3_E[None, ...], axis=(1, 2, 3))
        U_tot = U_real + U_rec + self.N * self.E_const_per_atom
        return float(U_tot[0]) if single else U_tot


class PILEThermostatPIMD:
    def __init__(self, pot, T_K, P_beads, m_p, dt_au=6.0, tau0_au=80.0, seed=42):
        self.pot = pot
        self.T_au = T_K / HA_TO_K
        self.P = int(P_beads)
        self.N = pot.N
        self.m = float(m_p)
        self.dt = float(dt_au)
        self.beta = 1.0 / self.T_au
        self.T_P = self.P * self.T_au
        self.omega_P = self.P * self.T_au
        self.rng = np.random.default_rng(seed)

        P = self.P
        C_m = np.zeros((P, P))
        s = np.arange(P)
        C_m[0, :] = 1.0 / np.sqrt(P)
        omega_k = np.zeros(P)
        idx = 1
        for m in range(1, (P + 1) // 2):
            C_m[idx, :] = np.sqrt(2.0 / P) * np.cos(2.0 * np.pi * m * s / P)
            omega_k[idx] = 2.0 * self.omega_P * np.sin(np.pi * m / P)
            idx += 1
            C_m[idx, :] = np.sqrt(2.0 / P) * np.sin(2.0 * np.pi * m * s / P)
            omega_k[idx] = 2.0 * self.omega_P * np.sin(np.pi * m / P)
            idx += 1
        if P % 2 == 0:
            C_m[P - 1, :] = ((-1.0) ** s) / np.sqrt(P)
            omega_k[P - 1] = 2.0 * self.omega_P
        self.C = C_m
        self.omega_k = omega_k
        self.c_prop = np.cos(omega_k * self.dt)
        self.s_prop = np.sin(omega_k * self.dt)
        self.q_from_p = np.where(omega_k > 1e-14, self.s_prop / (self.m * np.where(omega_k > 1e-14, omega_k, 1.0)), self.dt / self.m)
        self.p_from_q = -self.m * omega_k * self.s_prop
        gamma_k = np.where(omega_k > 1e-14, 2.0 * omega_k, 1.0 / tau0_au)
        self.c1 = np.exp(-0.5 * gamma_k * self.dt)
        self.c2 = np.sqrt(np.maximum(1.0 - self.c1 ** 2, 0.0))
        self.sigma_p = np.sqrt(self.m * self.T_P)

    def init_state(self, R_init):
        qm = np.zeros((self.P, self.N, 3))
        qm[0] = np.sqrt(self.P) * R_init
        for k in range(1, self.P):
            qm[k] = self.rng.normal(0.0, np.sqrt(self.T_P / (self.m * self.omega_k[k] ** 2)), size=(self.N, 3))
        R = np.einsum("ks,kja->sja", self.C, qm)
        Mom = self.rng.normal(0.0, self.sigma_p, size=(self.P, self.N, 3))
        U, F = self.pot.energy_and_forces_batch(R)
        return R, Mom, U, F

    def step(self, R, Mom, F, return_rho3=False):
        pm = np.einsum("ks,sja->kja", self.C, Mom)
        pm = self.c1[:, None, None] * pm + (self.c2 * self.sigma_p)[:, None, None] * self.rng.standard_normal(pm.shape)
        Mom = np.einsum("ks,kja->sja", self.C, pm) + 0.5 * self.dt * F
        qm = np.einsum("ks,sja->kja", self.C, R)
        pm = np.einsum("ks,sja->kja", self.C, Mom)
        R = np.einsum("ks,kja->sja", self.C, self.c_prop[:, None, None] * qm + self.q_from_p[:, None, None] * pm)
        Mom = np.einsum("ks,kja->sja", self.C, self.p_from_q[:, None, None] * qm + self.c_prop[:, None, None] * pm)
        if return_rho3:
            U, F, rho3 = self.pot.energy_and_forces_batch(R, return_rho3=True)
        else:
            U, F = self.pot.energy_and_forces_batch(R)
        Mom = Mom + 0.5 * self.dt * F
        pm = np.einsum("ks,sja->kja", self.C, Mom)
        pm = self.c1[:, None, None] * pm + (self.c2 * self.sigma_p)[:, None, None] * self.rng.standard_normal(pm.shape)
        Mom = np.einsum("ks,kja->sja", self.C, pm)
        if return_rho3:
            return R, Mom, U, F, rho3
        return R, Mom, U, F

    def centroid_virial_kinetic(self, R, F):
        R_c = np.mean(R, axis=0, keepdims=True)
        return 1.5 * self.T_au - float(np.sum((R - R_c) * F)) / (2.0 * self.P * self.N)


def build_orthorhombic_supercell(struct, V_atom, reps):
    nx, ny, nz = reps
    if struct == "bcc":
        a = (2.0 * V_atom) ** (1.0 / 3.0)
        a_cell = np.array([a, a, a])
        tau_basis = np.array([[0.0, 0.0, 0.0], [0.5, 0.5, 0.5]]) * a
    elif struct == "fcc":
        a = (4.0 * V_atom) ** (1.0 / 3.0)
        a_cell = np.array([a, a, a])
        tau_basis = np.array([[0.0, 0.0, 0.0], [0.0, 0.5, 0.5], [0.5, 0.0, 0.5], [0.5, 0.5, 0.0]]) * a
    elif struct == "hcp":
        ca = np.sqrt(8.0 / 3.0)
        a = (4.0 * V_atom / (np.sqrt(3.0) * ca)) ** (1.0 / 3.0)
        a_cell = np.array([a, np.sqrt(3.0) * a, ca * a])
        tau_basis = np.array([[0.0, 0.0, 0.0], [0.5, 0.5, 0.0], [0.5, 1.0 / 6.0, 0.5], [0.0, 2.0 / 3.0, 0.5]]) * a_cell[None, :]
    else:
        raise ValueError(struct)
    L = a_cell * np.array([nx, ny, nz], dtype=float)
    R_cells, pos0 = [], []
    for ix in range(nx):
        for iy in range(ny):
            for iz in range(nz):
                rc = np.array([ix, iy, iz], dtype=float) * a_cell
                R_cells.append(rc)
                for b in tau_basis:
                    pos0.append(rc + b)
    return L, np.array(pos0), np.array(R_cells), tau_basis, a_cell


def run_sscha_fast(struct, reps, diel, T_K=1000.0, n_iter=9, n_samples=100, mix=0.5, seed=42):
    sp = diel.sp
    T_au = T_K / HA_TO_K
    m_p = sp["m_p"]
    L, pos0, R_cells, tau_basis, a_cell = build_orthorhombic_supercell(struct, sp["V_atom"], reps)
    N, N_cell, n_bas = len(pos0), len(R_cells), len(tau_basis)
    dim_q = 3 * n_bas
    nx, ny, nz = reps

    pot = FastEwaldHalfPotential(L, N, diel, eta=1.9, kap=5.0, gcut=10.5)
    q_int = [(mx, my, mz) for mx in range(nx) for my in range(ny) for mz in range(nz)]
    q_grid = np.array([2.0 * np.pi * np.array([mx / L[0], my / L[1], mz / L[2]]) for (mx, my, mz) in q_int])
    q_map = {t: i for i, t in enumerate(q_int)}
    neg_idx = np.array([q_map[((-mx) % nx, (-my) % ny, (-mz) % nz)] for (mx, my, mz) in q_int])
    U_FT = np.exp(-1j * (q_grid @ R_cells.T)) / np.sqrt(N_cell)

    A_cell = np.diag(a_cell)
    lat = CrystalLattice(A_cell, 2.0 * np.pi * np.linalg.inv(A_cell).T, tau_basis, diel, gmax_el=18.0)
    D_q = np.zeros((N_cell, dim_q, dim_q), dtype=complex)
    w_floor2 = (1500.0 / HA_TO_K) ** 2
    n_harm_imag = 0
    for iq, q in enumerate(q_grid):
        ev, vec = np.linalg.eigh(lat.dynmat(q, True))
        if iq == 0:
            ev[:3] = 0.0
            if np.any(ev[3:] <= 0):
                n_harm_imag += int(np.sum(ev[3:] <= 0))
                ev[3:] = np.maximum(ev[3:], w_floor2)
        else:
            if np.any(ev <= 0):
                n_harm_imag += int(np.sum(ev <= 0))
                ev = np.maximum(ev, w_floor2)
        D_q[iq] = (vec * ev[None, :]) @ vec.conj().T
    for iq in range(N_cell):
        D_q[iq] = 0.5 * (D_q[iq] + D_q[neg_idx[iq]].conj())

    rng = np.random.default_rng(seed)
    for it in range(n_iter):
        M_half = n_samples if it < n_iter - 2 else n_samples * 2
        u_q = np.zeros((M_half, N_cell, dim_q), dtype=complex)
        F0_sum, u2_sum = 0.0, 0.0
        Sigma_q = np.zeros((N_cell, dim_q, dim_q), dtype=complex)
        visited = np.zeros(N_cell, dtype=bool)
        all_w = []
        for iq in range(N_cell):
            ev, vec = np.linalg.eigh(D_q[iq])
            st = 3 if iq == 0 else 0
            w_m = np.sqrt(np.maximum(ev[st:], 1e-16))
            all_w.append(w_m)
            sig2 = (1.0 / (2.0 * m_p * w_m)) / np.tanh(w_m / (2.0 * T_au))
            F0_sum += np.sum(0.5 * w_m + T_au * np.log1p(-np.exp(-w_m / T_au)))
            u2_sum += np.sum(sig2)
            ev_act = vec[:, st:]
            Sigma_q[iq] = (ev_act * sig2[None, :]) @ ev_act.conj().T
            if visited[iq]:
                continue
            iq_n = neg_idx[iq]
            visited[iq] = visited[iq_n] = True
            if iq == iq_n:
                u_q[:, iq, :] = (rng.standard_normal((M_half, len(w_m))) * np.sqrt(sig2)[None, :]) @ np.real(ev_act).T
            else:
                zc = (rng.standard_normal((M_half, len(w_m))) + 1j * rng.standard_normal((M_half, len(w_m)))) * np.sqrt(0.5 * sig2)[None, :]
                uv = zc @ ev_act.T
                u_q[:, iq, :] = uv
                u_q[:, iq_n, :] = uv.conj()

        u_r_h = np.real(np.einsum("qc,mqd->mcd", U_FT.conj(), u_q)).reshape(M_half, N, 3)
        u_real = np.concatenate([u_r_h, -u_r_h], axis=0)
        u_q_full = np.concatenate([u_q, -u_q], axis=0)
        M_tot = len(u_real)
        U_vals = np.empty(M_tot)
        F_vals = np.empty_like(u_real)
        for s in range(0, M_tot, 32):
            e = min(s + 32, M_tot)
            U_vals[s:e], F_vals[s:e] = pot.energy_and_forces_batch(pos0[None, :, :] + u_real[s:e])
        U0_vals = 0.5 * m_p * np.real(np.einsum("mqd,qde,mqe->m", u_q_full.conj(), D_q, u_q_full))
        dU = (U_vals - U0_vals) / N
        dU_a = 0.5 * (dU[:M_half] + dU[M_half:])
        F_sscha = F0_sum / N + float(np.mean(dU_a))
        F_err = float(np.std(dU_a) / np.sqrt(M_half))

        F_q = np.einsum("qc,mcd->mqd", U_FT, F_vals.reshape(M_tot, N_cell, dim_q))
        dF_q = F_q + m_p * np.einsum("qde,mqe->mqd", D_q, u_q_full)
        D_new = np.zeros_like(D_q)
        for iq in range(N_cell):
            C_fu = (dF_q[:, iq, :].T @ u_q_full[:, iq, :].conj()) / M_tot
            if iq == 0:
                evs, vcs = np.linalg.eigh(Sigma_q[0])
                invs = np.where(evs > 1e-12, 1.0 / np.maximum(evs, 1e-12), 0.0)
                dD = -(1.0 / m_p) * (C_fu @ ((vcs * invs[None, :]) @ vcs.conj().T))
                dD = 0.5 * (dD + dD.conj().T)
                Pint = (vcs * (evs > 1e-12)[None, :]) @ vcs.conj().T
                dD = Pint @ dD @ Pint
            else:
                dD = -(1.0 / m_p) * (C_fu @ np.linalg.inv(Sigma_q[iq]))
                dD = 0.5 * (dD + dD.conj().T)
            evc, vcc = np.linalg.eigh(D_q[iq] + mix * dD)
            if iq == 0:
                evc[:3] = 0.0
                evc[3:] = np.maximum(evc[3:], (200.0 / HA_TO_K) ** 2)
            else:
                evc = np.maximum(evc, (200.0 / HA_TO_K) ** 2)
            D_new[iq] = (vcc * evc[None, :]) @ vcc.conj().T
        for iq in range(N_cell):
            D_q[iq] = 0.5 * (D_new[iq] + D_new[neg_idx[iq]].conj())

    all_w = np.concatenate(all_w)
    return dict(
        struct=struct, N=N, F_sscha=F_sscha, F_err=F_err,
        w_min_K=float(np.min(all_w) * HA_TO_K), w_mean_K=float(np.mean(all_w) * HA_TO_K),
        gamma_L=float(np.sqrt(u2_sum / N) / lat.d_nn), n_harm_imag=n_harm_imag,
        D_q=D_q, q_grid=q_grid, a_cell=a_cell, tau_basis=tau_basis,
    )


def sscha_eliashberg_kernel(ss, diel, Wep_func=None):
    sp = diel.sp
    k_F, nu0, n_au, m_p = sp["k_F"], sp["nu0"], sp["n_au"], sp["m_p"]
    D_q, q_grid, a_cell, tau_basis = ss["D_q"], ss["q_grid"], ss["a_cell"], ss["tau_basis"]
    n_bas = len(tau_basis)
    B_cell = 2.0 * np.pi / a_cell
    mmax = np.ceil(2.0 * k_F / B_cell).astype(int) + 1
    G_cell = np.mgrid[-mmax[0]:mmax[0]+1, -mmax[1]:mmax[1]+1, -mmax[2]:mmax[2]+1].reshape(3, -1).T * B_cell[None, :]
    K_norms, w2_rows, wt_rows = [], [], []
    pref = nu0 * (n_au / (n_bas * m_p))
    for iq, q in enumerate(q_grid):
        ev, vec = np.linalg.eigh(D_q[iq])
        st = 3 if iq == 0 else 0
        ev_a, vec_a = ev[st:], vec[:, st:]
        if len(ev_a) == 0:
            continue
        Kc = q[None, :] + G_cell
        Kn = np.linalg.norm(Kc, axis=1)
        m = (Kn > 1e-8) & (Kn <= 2.0 * k_F)
        K_ok, Kn_ok = Kc[m], Kn[m]
        if len(Kn_ok) == 0:
            continue
        Wep = diel.W_ep_static(Kn_ok) if Wep_func is None else Wep_func(Kn_ok)
        for j in range(len(Kn_ok)):
            K = K_ok[j]
            fv = (np.exp(1j * (tau_basis @ K))[:, None] * K[None, :]).reshape(-1)
            K_norms.append(Kn_ok[j])
            w2_rows.append(ev_a)
            wt_rows.append(pref * (Wep[j] ** 2) * (np.abs(fv.conj() @ vec_a) ** 2))
    K_norms = np.array(K_norms)
    wK = (1.0 / K_norms) / np.sum(1.0 / K_norms)
    xi, wi = np.polynomial.legendre.leggauss(120)
    x = 0.5 * (xi + 1.0); wx = 0.5 * wi
    K_c = 2.0 * k_F * x
    Wep_c = diel.W_ep_static(K_c) if Wep_func is None else Wep_func(K_c)
    Lambda_cont = float(nu0 * (n_au / m_p) * np.sum(wx * 2.0 * x * (K_c ** 2) * (Wep_c ** 2)))
    w2_f = np.concatenate(w2_rows)
    wt_f = np.concatenate([wK[j] * wt_rows[j] for j in range(len(K_norms))])
    wt_f *= Lambda_cont / float(np.sum(wt_f))
    lam_0 = float(np.sum(wt_f / w2_f))
    w_log_K = float(np.exp(np.sum((wt_f / w2_f) * 0.5 * np.log(w2_f)) / lam_0) * HA_TO_K)
    w_2_K = float(np.sqrt(Lambda_cont / lam_0) * HA_TO_K)

    def lam_fn(nu_arr):
        nu = np.asarray(nu_arr, dtype=float)
        return np.sum(wt_f[None, :] / (w2_f[None, :] + nu.ravel()[:, None] ** 2), axis=1).reshape(nu.shape)

    return dict(lam=lam_0, w_log_K=w_log_K, w_2_K=w_2_K, lam_ph_func=lam_fn, wc2=w2_f, hb=wt_f)


# =============================================================================
# 6. PARALLEL WORKER TASKS FOR PIMD PHASES, FRENKEL-LADD, LIQUID TI & MELTING
# =============================================================================
_WORKER_CACHE = {}


def _get_worker_diel():
    if "diel" not in _WORKER_CACHE:
        sp = get_state_point()
        stls = solve_stls(sp["r_s"])
        _WORKER_CACHE["sp"] = sp
        _WORKER_CACHE["diel"] = DielectricModel(sp, mode="STLS", stls_data=stls)
    return _WORKER_CACHE["sp"], _WORKER_CACHE["diel"]


def _get_worker_virial_diels(eps_v=1e-3):
    if "virial_diels" not in _WORKER_CACHE:
        sp, _ = _get_worker_diel()
        out = []
        for fac in (1.0 + eps_v, 1.0 - eps_v):
            rs_v = sp["r_s"] * fac
            sp_r = dict(sp)
            sp_r["r_s"] = rs_v
            sp_r["V_atom"] = (4.0 * np.pi / 3.0) * (rs_v ** 3)
            sp_r["n_au"] = 1.0 / sp_r["V_atom"]
            sp_r["k_F"] = (9.0 * np.pi / 4.0) ** (1.0 / 3.0) / rs_v
            sp_r["E_F_e"] = 0.5 * sp_r["k_F"] ** 2
            st_r = solve_stls(rs_v, Nu=110, tol=1e-10)
            out.append((DielectricModel(sp_r, mode="STLS", stls_data=st_r), sp_r["V_atom"]))
        _WORKER_CACHE["virial_diels"] = (out[0][0], out[0][1], out[1][0], out[1][1], eps_v)
    return _WORKER_CACHE["virial_diels"]


def _worker_eliashberg_cm(args):
    """Build Eliashberg2DCache for one Coulomb mode across T_grid and evaluate all kernels."""
    cm, T_grid, kernel_specs = args
    sp, _ = _get_worker_diel()
    stls = solve_stls(sp["r_s"])
    include_Ze = (cm != "ZERO")
    caches = {Tv: Eliashberg2DCache(Tv, sp, stls, coulomb_mode=cm, include_Ze=include_Ze) for Tv in T_grid}
    Ze_1000 = caches[1000.0].Z_e_kF0

    results = {}
    for kname, kind, data in kernel_specs:
        if kind == "zero":
            if cm == "ZERO":
                results[kname] = (0.0, 0.0)
            else:
                fn = lambda nu: np.zeros_like(np.asarray(nu, dtype=float))
                results[kname] = (caches[1000.0].solve_rho(fn), 0.0)
        elif kind == "einst":
            lam0, wE = data
            fn = lambda nu, l0=lam0, w=wE: l0 * (w ** 2) / (w ** 2 + np.asarray(nu, dtype=float) ** 2)
            results[kname] = (caches[1000.0].solve_rho(fn), 0.0)
        elif kind == "hist":
            wc2, hb, need_Tc = data
            fn = lambda nu, w2=wc2, h=hb: np.sum(h[None, :] / (w2[None, :] + np.asarray(nu, dtype=float).ravel()[:, None] ** 2), axis=1).reshape(np.asarray(nu, dtype=float).shape)
            if need_Tc:
                rhos = np.array([caches[Tv].solve_rho(fn) for Tv in T_grid])
                logT = np.log(T_grid)
                cs = CubicSpline(logT, rhos)
                Tc = 0.0 if rhos[0] < 1.0 else float(np.exp(brentq(lambda lt: float(cs(lt)) - 1.0, logT[0], logT[-1], xtol=1e-6)))
                results[kname] = (float(rhos[-1]), Tc)
            else:
                results[kname] = (caches[1000.0].solve_rho(fn), 0.0)
        elif kind == "pimd":
            nu_nodes, lam_nodes, lam0_v, Lcont, w_tail2 = data
            w_ref2 = (8000.0 / HA_TO_K) ** 2
            cs_p = CubicSpline(np.concatenate([[0.0], nu_nodes]), np.concatenate([[w_ref2 * lam0_v], (nu_nodes ** 2 + w_ref2) * lam_nodes]))
            fn = lambda nu, cs=cs_p, nm=nu_nodes[-1], wr=w_ref2, Lc=Lcont, wt=w_tail2: np.maximum(
                np.where(np.asarray(nu, dtype=float) <= nm, cs(np.minimum(np.asarray(nu, dtype=float), nm)) / (np.asarray(nu, dtype=float) ** 2 + wr), Lc / (np.asarray(nu, dtype=float) ** 2 + wt)),
                0.0,
            )
            results[kname] = (caches[1000.0].solve_rho(fn), 0.0)
        elif kind == "stress":
            if cm not in ("RPA", "STLS_Landau"):
                results[kname] = (0.0, 0.0)
            else:
                wc2, hb = data
                fn_base = lambda nu, w2=wc2, h=hb: np.sum(h[None, :] / (w2[None, :] + np.asarray(nu, dtype=float).ravel()[:, None] ** 2), axis=1).reshape(np.asarray(nu, dtype=float).shape)
                f_req = brentq(lambda fac: caches[1000.0].solve_rho(lambda nu: fac * fn_base(nu)) - 1.0, 1.0, 5.0, xtol=1e-3)
                results[kname] = (float(f_req), 0.0)
    return cm, Ze_1000, results


def _dispatch_job(tagged_job):
    kind, payload = tagged_job
    if kind == "phase":
        return kind, _worker_pimd_phase(payload)
    if kind == "fl":
        return kind, _worker_fl_point(payload)
    if kind == "lam":
        return kind, _worker_liq_lam(payload)
    if kind == "temp":
        return kind, _worker_temp_pt(payload)
    if kind == "sscha":
        struct, reps = payload
        _, diel = _get_worker_diel()
        return kind, run_sscha_fast(struct, reps, diel, T_K=1000.0, n_iter=9, n_samples=100, mix=0.5, seed=42)
    if kind == "harm_mc":
        nm, scr, use_lda = payload
        sp = get_state_point()
        vs = solve_vs(sp["r_s"]) if scr == "VS" else None
        stls = vs["stls0"] if vs is not None else solve_stls(sp["r_s"])
        dm = DielectricModel(sp, scr, stls, vs)
        ca = np.sqrt(8.0 / 3.0) if nm == "HCP" else None
        A, B, pos = make_structure(nm.lower(), sp["V_atom"], ca)
        lat = CrystalLattice(A, B, pos, dm, gmax_el=20.0)
        ep_fn = None
        if use_lda:
            ks_l = solve_ks_proton_jellium(sp["r_s"], mode="LDA", Z=1.0)
            cs_T = CubicSpline(ks_l["Kq"], ks_l["T_K_abs"])
            ep_fn = lambda K: cs_T(np.clip(np.asarray(K, dtype=float), ks_l["Kq"][0], ks_l["Kq"][-1]))
        kn = compute_harmonic_kernel_mc(lat, Wep_func=ep_fn, Npair=12000, seed=42)
        # Return picklable histogram representation instead of closure
        return kind, (nm, scr, use_lda, kn["lam"], kn["lam_err"], kn["w_log_K"], kn["w_2_K"], kn["sqrt_Lsum_K"], kn["wc2"], kn["hb"])
    raise ValueError(kind)


def _worker_pimd_phase(args):
    if len(args) == 9:
        label, struct, reps, T_K, P_beads, n_eq, n_prod, melt_first, seed = args
        eta_e, kap_e, gcut_e = 1.9, 5.0, 10.5
    else:
        label, struct, reps, T_K, P_beads, n_eq, n_prod, melt_first, seed, (eta_e, kap_e, gcut_e) = args
    sp, diel = _get_worker_diel()
    L, pos0, _, _, _ = build_orthorhombic_supercell(struct, sp["V_atom"], reps)
    N = len(pos0)
    pot = FastEwaldHalfPotential(L, N, diel, eta=eta_e, kap=kap_e, gcut=gcut_e)
    diel_p, V_p, diel_m, V_m, eps_v = _get_worker_virial_diels()
    dV_atom = V_p - V_m
    pot_p = FastEwaldHalfPotential(L * (1.0 + eps_v), N, diel_p, eta=eta_e / (1.0 + eps_v), kap=kap_e / (1.0 + eps_v), gcut=gcut_e / (1.0 + eps_v))
    pot_m = FastEwaldHalfPotential(L * (1.0 - eps_v), N, diel_m, eta=eta_e / (1.0 - eps_v), kap=kap_e / (1.0 - eps_v), gcut=gcut_e / (1.0 - eps_v))
    diff0 = pos0[:, None, :] - pos0[None, :, :]
    diff0 -= L[None, None, :] * np.round(diff0 / L[None, None, :])
    d0 = np.linalg.norm(diff0, axis=2)
    d_nn = float(np.min(d0[d0 > 1e-8]))

    if melt_first:
        ph = PILEThermostatPIMD(pot, 15000.0, P_beads=8, m_p=sp["m_p"], dt_au=4.0, tau0_au=40.0, seed=seed + 100)
        Rh, Mh, _, Fh = ph.init_state(pos0)
        for _ in range(250):
            Rh, Mh, _, Fh = ph.step(Rh, Mh, Fh)
        pm = PILEThermostatPIMD(pot, 4000.0, P_beads=16, m_p=sp["m_p"], dt_au=5.0, tau0_au=60.0, seed=seed + 200)
        Rm, Mm, _, Fm = pm.init_state(np.mean(Rh, axis=0) % L[None, :])
        for _ in range(200):
            Rm, Mm, _, Fm = pm.step(Rm, Mm, Fm)
        pos_start = np.mean(Rm, axis=0) % L[None, :]
    else:
        pos_start = pos0.copy()

    pimd = PILEThermostatPIMD(pot, T_K, P_beads=P_beads, m_p=sp["m_p"], dt_au=6.0, tau0_au=80.0, seed=seed)
    R, Mom, U, F = pimd.init_state(pos_start)
    for _ in range(n_eq):
        R, Mom, U, F = pimd.step(R, Mom, F)

    R_c_ref = np.mean(R, axis=0).copy()
    R_c_ref -= np.mean(R_c_ref, axis=0)
    pos0_cm = np.mean(pos0, axis=0)

    ix, iy, iz = pot.G_fs_idx[:, 0], pot.G_fs_idx[:, 1], pot.G_fs_idx[:, 2]
    ibx, iby, ibz = pot.G_br_idx[:, 0], pot.G_br_idx[:, 1], pot.G_br_idx[:, 2]
    nK = len(pot.G_fs_norm)
    n_mat = P_beads // 2 + 1
    rho_m_sq_sum = np.zeros((n_mat, nK))
    rho_0_sum = np.zeros(nK, dtype=complex)
    S_inst_sum = np.zeros(nK)
    K_l, U_l, u2_l, S_br_l, P_vir_l = [], [], [], [], []
    n_samp = 0
    for step in range(n_prod):
        if step % 2 == 0:
            R, Mom, U, F, rho3 = pimd.step(R, Mom, F, return_rho3=True)
            n_samp += 1
            K_l.append(pimd.centroid_virial_kinetic(R, F))
            U_l.append(float(np.mean(U) / N))
            if not melt_first:
                dr = (R - np.mean(R, axis=(0, 1))[None, None, :]) - (pos0 - pos0_cm)[None, :, :]
                dr -= L[None, None, :] * np.round(dr / L[None, None, :])
                u2_l.append(float(np.mean(np.sum(dr ** 2, axis=2))))
            r_fs = rho3[:, ix, iy, iz]
            S_inst_sum += np.mean(np.abs(r_fs) ** 2, axis=0) / N
            rm = np.fft.fft(r_fs, axis=0) / P_beads
            rho_m_sq_sum[0] += np.abs(rm[0]) ** 2
            rho_0_sum += rm[0]
            for m in range(1, n_mat - 1):
                rho_m_sq_sum[m] += 0.5 * (np.abs(rm[m]) ** 2 + np.abs(rm[P_beads - m]) ** 2)
            rho_m_sq_sum[n_mat - 1] += np.abs(rm[n_mat - 1]) ** 2
            if step % 20 == 0:
                r_br = rho3[:, ibx, iby, ibz]
                S_br_l.append(float(np.max(np.mean(np.abs(r_br) ** 2, axis=0) / N)))
            if step % 8 == 0:
                Up_v = pot_p.energy_only_batch(R * (1.0 + eps_v))
                Um_v = pot_m.energy_only_batch(R * (1.0 - eps_v))
                P_vir_l.append(-float(np.mean(Up_v - Um_v)) / (N * dV_atom))
        else:
            R, Mom, U, F = pimd.step(R, Mom, F)

    R_c_end = np.mean(R, axis=0)
    R_c_end -= np.mean(R_c_end, axis=0)
    msd_end = float(np.mean(np.sum((R_c_end - R_c_ref) ** 2, axis=1)))
    E_arr = np.array(K_l) + np.array(U_l)
    bl = np.array_split(E_arr, 8)
    E_m, E_e = float(np.mean(E_arr)), float(np.std([np.mean(b) for b in bl], ddof=1) / np.sqrt(8))
    P_vir_arr = np.array(P_vir_l)
    pbl = np.array_split(P_vir_arr, 4)
    P_vir_m = float(np.mean(P_vir_arr))
    P_vir_e = float(np.std([np.mean(b) for b in pbl], ddof=1) / np.sqrt(4))

    rho_m_sq = rho_m_sq_sum / n_samp
    rho_0_bragg = np.abs(rho_0_sum / n_samp) ** 2
    rho_m_sq_conn = rho_m_sq.copy()
    rho_m_sq_conn[0] = np.maximum(rho_m_sq[0] - rho_0_bragg, 0.0)
    neg_chi = (pimd.beta / pot.Omega) * rho_m_sq_conn
    S_from_chi = (1.0 / (pimd.beta * sp["n_au"])) * (neg_chi[0] + 2.0 * np.sum(neg_chi[1:n_mat - 1], axis=0) + neg_chi[n_mat - 1])
    sum_rule_err = float(np.max(np.abs(S_from_chi - (S_inst_sum / n_samp - rho_0_bragg / N))))
    gamma_L = float(np.sqrt(np.mean(u2_l)) / d_nn) if not melt_first else float("nan")
    return dict(
        label=label, N=N, P=P_beads, T_K=T_K, E_m=E_m, E_e=E_e,
        K_m=float(np.mean(K_l)), U_m=float(np.mean(U_l)), gamma_L=gamma_L,
        P_vir_m=P_vir_m, P_vir_e=P_vir_e,
        msd_end=msd_end, S_bragg_max=float(np.mean(S_br_l)), sum_rule_err=sum_rule_err,
        K_fs_norm=pot.G_fs_norm, K_fs_mult=pot.G_fs_mult, neg_chi_pp=neg_chi,
    )


def _worker_fl_point(args):
    if len(args) == 9:
        struct, reps, alpha, w_E_K, T_K, P_beads, n_eq, n_prod, seed = args
        eta_e, kap_e, gcut_e = 1.9, 5.0, 10.5
    else:
        struct, reps, alpha, w_E_K, T_K, P_beads, n_eq, n_prod, seed, (eta_e, kap_e, gcut_e) = args
    sp, diel = _get_worker_diel()
    L, pos0, _, _, _ = build_orthorhombic_supercell(struct, sp["V_atom"], reps)
    N = len(pos0)
    pot = FastEwaldHalfPotential(L, N, diel, eta=eta_e, kap=kap_e, gcut=gcut_e)
    pos_c = pos0 - np.mean(pos0, axis=0, keepdims=True)
    k_E = sp["m_p"] * ((w_E_K / HA_TO_K) ** 2)

    class FLPot:
        def __init__(self):
            self.N = N
            self.last_Ue = None
            self.last_Ui = None
        def u_ein(self, R):
            dr = (R - np.mean(R, axis=1, keepdims=True)) - pos_c[None, :, :]
            dr -= L[None, None, :] * np.round(dr / L[None, None, :])
            Fe = -k_E * dr
            Fe -= np.mean(Fe, axis=1, keepdims=True)
            return 0.5 * k_E * np.sum(dr ** 2, axis=(1, 2)), Fe
        def energy_and_forces_batch(self, R):
            Ue, Fe_ex = pot.energy_and_forces_batch(R)
            Ui, Fi = self.u_ein(R)
            self.last_Ue, self.last_Ui = Ue, Ui
            Ft = alpha * Fe_ex + (1.0 - alpha) * Fi
            Ft -= np.mean(Ft, axis=1, keepdims=True)
            return alpha * Ue + (1.0 - alpha) * Ui, Ft

    fl = FLPot()
    pimd = PILEThermostatPIMD(fl, T_K, P_beads=P_beads, m_p=sp["m_p"], dt_au=6.0, tau0_au=70.0, seed=seed)
    R, Mom, _, F = pimd.init_state(pos_c)
    R -= np.mean(R, axis=1, keepdims=True); Mom -= np.mean(Mom, axis=1, keepdims=True)
    for _ in range(n_eq):
        R, Mom, _, F = pimd.step(R, Mom, F)
        R -= np.mean(R, axis=1, keepdims=True); Mom -= np.mean(Mom, axis=1, keepdims=True)
    dU_l = []
    for step in range(n_prod):
        R, Mom, _, F = pimd.step(R, Mom, F)
        R -= np.mean(R, axis=1, keepdims=True); Mom -= np.mean(Mom, axis=1, keepdims=True)
        if step % 2 == 0:
            dU_l.append(float(np.mean(fl.last_Ue - fl.last_Ui) / N))
    arr = np.array(dU_l)
    bl = np.array_split(arr, 8)
    return alpha, float(np.mean(arr)), float(np.std([np.mean(b) for b in bl], ddof=1) / np.sqrt(8))


def _worker_liq_lam(args):
    if len(args) == 6:
        u_val, T_K, P_beads, n_eq, n_prod, seed = args
        reps = (4, 4, 4)
        eta_e, kap_e, gcut_e = 1.9, 5.0, 10.5
    else:
        u_val, T_K, P_beads, n_eq, n_prod, seed, reps, (eta_e, kap_e, gcut_e) = args
    lam = u_val ** 2
    sp, diel = _get_worker_diel()
    L, pos0, _, _, _ = build_orthorhombic_supercell("bcc", sp["V_atom"], reps)
    N = len(pos0)
    pot = FastEwaldHalfPotential(L, N, diel, eta=eta_e, kap=kap_e, gcut=gcut_e)

    class ScPot:
        def __init__(self):
            self.N = N
        def energy_and_forces_batch(self, R):
            U, F = pot.energy_and_forces_batch(R)
            return lam * U, lam * F

    rng = np.random.default_rng(seed)
    pimd = PILEThermostatPIMD(ScPot(), T_K, P_beads=P_beads, m_p=sp["m_p"], dt_au=4.0 if T_K >= 8000 else 5.0, tau0_au=40.0, seed=seed)
    R, Mom, U, F = pimd.init_state(pos0 + rng.uniform(-0.3, 0.3, size=pos0.shape))
    for _ in range(n_eq):
        R, Mom, U, F = pimd.step(R, Mom, F)
    U_l = []
    for step in range(n_prod):
        R, Mom, U, F = pimd.step(R, Mom, F)
        if step % 2 == 0:
            U_l.append(float(np.mean(U) / (lam * N)))
    arr = np.array(U_l)
    bl = np.array_split(arr, 8)
    return u_val, lam, float(np.mean(arr)), float(np.std([np.mean(b) for b in bl], ddof=1) / np.sqrt(8))


def _worker_temp_pt(args):
    if len(args) == 9:
        label, struct, reps, T_K, P_beads, melt_first, n_eq, n_prod, seed = args
        eta_e, kap_e, gcut_e = 1.9, 5.0, 10.5
    else:
        label, struct, reps, T_K, P_beads, melt_first, n_eq, n_prod, seed, (eta_e, kap_e, gcut_e) = args
    sp, diel = _get_worker_diel()
    L, pos0, _, _, _ = build_orthorhombic_supercell(struct, sp["V_atom"], reps)
    N = len(pos0)
    pot = FastEwaldHalfPotential(L, N, diel, eta=eta_e, kap=kap_e, gcut=gcut_e)
    if melt_first:
        ph = PILEThermostatPIMD(pot, 18000.0, P_beads=8, m_p=sp["m_p"], dt_au=3.5, tau0_au=35.0, seed=seed + 50)
        Rh, Mh, _, Fh = ph.init_state(pos0)
        for _ in range(200):
            Rh, Mh, _, Fh = ph.step(Rh, Mh, Fh)
        pos_start = np.mean(Rh, axis=0) % L[None, :]
    else:
        pos_start = pos0.copy()
    dt = 4.0 if T_K >= 6000 else (5.0 if T_K >= 2500 else 6.0)
    pimd = PILEThermostatPIMD(pot, T_K, P_beads=P_beads, m_p=sp["m_p"], dt_au=dt, tau0_au=60.0, seed=seed)
    R, Mom, U, F = pimd.init_state(pos_start)
    for _ in range(n_eq):
        R, Mom, U, F = pimd.step(R, Mom, F)
    R_ref = np.mean(R, axis=0).copy(); R_ref -= np.mean(R_ref, axis=0)
    ibx, iby, ibz = pot.G_br_idx[:, 0], pot.G_br_idx[:, 1], pot.G_br_idx[:, 2]
    K_l, U_l, S_l = [], [], []
    for step in range(n_prod):
        if step % 20 == 0:
            R, Mom, U, F, rho3 = pimd.step(R, Mom, F, return_rho3=True)
            K_l.append(pimd.centroid_virial_kinetic(R, F))
            U_l.append(float(np.mean(U) / N))
            S_l.append(float(np.max(np.mean(np.abs(rho3[:, ibx, iby, ibz]) ** 2, axis=0) / N)))
        else:
            R, Mom, U, F = pimd.step(R, Mom, F)
            if step % 2 == 0:
                K_l.append(pimd.centroid_virial_kinetic(R, F))
                U_l.append(float(np.mean(U) / N))
    R_end = np.mean(R, axis=0); R_end -= np.mean(R_end, axis=0)
    msd = float(np.mean(np.sum((R_end - R_ref) ** 2, axis=1)))
    E_arr = np.array(K_l) + np.array(U_l)
    bl = np.array_split(E_arr, 8)
    return dict(
        label=label, T_K=T_K, P=P_beads, E_m=float(np.mean(E_arr)),
        E_e=float(np.std([np.mean(b) for b in bl], ddof=1) / np.sqrt(8)),
        msd=msd, S_max=float(np.mean(S_l)),
    )


def build_pimd_lam_fn(res, diel, Wep_func=None):
    sp = diel.sp
    nu0, n_au, m_p = sp["nu0"], sp["n_au"], sp["m_p"]
    T_au = res["T_K"] / HA_TO_K
    P = res["P"]
    K = res["K_fs_norm"]
    mult = res["K_fs_mult"]
    neg_chi = res["neg_chi_pp"]
    Wep = diel.W_ep_static(K) if Wep_func is None else Wep_func(K)
    wK = (mult / K) / np.sum(mult / K)
    Lambda_disc = float(nu0 * (n_au / m_p) * np.sum(wK * (K ** 2) * (Wep ** 2)))
    xi, wi = np.polynomial.legendre.leggauss(120)
    x = 0.5 * (xi + 1.0); wx = 0.5 * wi
    Kc = 2.0 * sp["k_F"] * x
    Wep_c = diel.W_ep_static(Kc) if Wep_func is None else Wep_func(Kc)
    Lambda_cont = float(nu0 * (n_au / m_p) * np.sum(wx * 2.0 * x * (Kc ** 2) * (Wep_c ** 2)))
    lam_m = (Lambda_cont / Lambda_disc) * nu0 * (neg_chi @ (wK * (Wep ** 2)))
    m_arr = np.arange(len(lam_m))
    nu_tilde = 2.0 * P * T_au * np.sin(np.pi * m_arr / P)
    m_fit = min(10, P // 3)
    nu_nodes = nu_tilde[1:m_fit + 1]
    lam_nodes = lam_m[1:m_fit + 1]
    w_tail2 = max(Lambda_cont / lam_nodes[-1] - nu_nodes[-1] ** 2, 0.0)
    w_ref2 = (8000.0 / HA_TO_K) ** 2
    cs_prod = CubicSpline(
        np.concatenate([[0.0], nu_nodes]),
        np.concatenate([[w_ref2 * lam_m[0]], (nu_nodes ** 2 + w_ref2) * lam_nodes]),
    )

    def lam_fn(nu_arr):
        nu = np.asarray(nu_arr, dtype=float)
        return np.maximum(
            np.where(nu <= nu_nodes[-1], cs_prod(np.minimum(nu, nu_nodes[-1])) / (nu ** 2 + w_ref2), Lambda_cont / (nu ** 2 + w_tail2)),
            0.0,
        )

    return lam_fn, lam_m, nu_tilde, Lambda_cont, (nu_nodes, lam_nodes, float(lam_m[0]), Lambda_cont, w_tail2)


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================
def main():
    t_global = time.time()
    print("=" * 84)
    print("PC-005616 VERIFICATION: BULK HYDROGEN AT rho = 10 g/cm^3, T = 1000 K, B = 0")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # SECTION 1: FUNDAMENTAL SCALES & ISOTOPE SENSITIVITY
    # -------------------------------------------------------------------------
    sp = get_state_point(10.0, 1000.0)
    sp_nat = get_state_point(10.0, 1000.0, m_H=1.00797 * C.u)
    k_TF = np.sqrt(4.0 * sp["k_F"] / np.pi)
    a_ws = sp["r_s"] * A_B
    Gamma_cl = C.e ** 2 / (4.0 * np.pi * C.epsilon_0 * a_ws * C.k * 1000.0)
    Lambda_p_au = np.sqrt(2.0 * np.pi / (sp["m_p"] * sp["T_au"]))
    print("\n[1] FUNDAMENTAL SCALES (1H: m_H = m_p + m_e)")
    print(f"  n = {sp['n_SI']:.6e} m^-3 = {sp['n_au']:.6f} a_B^-3 | V_atom = {sp['V_atom']:.6f} a_B^3")
    print(f"  r_s = {sp['r_s']:.6f} a_B | k_F = {sp['k_F']:.6f} a_B^-1 | k_TF/k_F = {k_TF/sp['k_F']:.6f}")
    print(f"  E_F,e = {sp['E_F_e']*HA_TO_EV:.3f} eV ({sp['E_F_e']*HA_TO_K:.1f} K) | T/T_F,e = {1000.0/(sp['E_F_e']*HA_TO_K):.6e}")
    print(f"  E_F,p = {sp['E_F_p']*HA_TO_EV*1e3:.3f} meV (T_F,p = {sp['E_F_p']*HA_TO_K:.2f} K) | T/T_F,p = {1000.0/(sp['E_F_p']*HA_TO_K):.5f}")
    print(f"  hbar*omega_pi = {sp['omega_pi_au']*HA_TO_EV:.4f} eV (Theta_pi = {sp['omega_pi_au']*HA_TO_K:.1f} K) | omega_pi/E_F,e = {sp['omega_pi_au']/sp['E_F_e']:.6f}")
    print(f"  Gamma_cl = {Gamma_cl:.2f} | r_sp = {sp['r_s']*sp['m_p']:.2f} | n*Lambda_p^3 = {sp['n_au']*Lambda_p_au**3:.5f}")
    print(f"  Natural-H vs 1H shift: delta_r_s/r_s = {(sp_nat['r_s']-sp['r_s'])/sp['r_s']:+.3e}")
    assert abs(sp["r_s"] - 0.646022) < 1e-5
    assert abs((sp_nat["r_s"] - sp["r_s"]) / sp["r_s"]) < 1e-4

    # -------------------------------------------------------------------------
    # SECTION 2: ELECTRONIC SCREENING (STLS, VS, FINITE-T LINDHARD, NONLINEAR KS)
    # -------------------------------------------------------------------------
    print("\n[2] ELECTRONIC DIELECTRIC SCREENING & NONLINEAR KOHN-SHAM T-MATRIX")
    # Verify imaginary Lindhard vs direct quadrature
    val_an = float(lindhard_imag(0.3, 0.2))
    val_qd, _ = quad(lambda r: (r / 1.2) * np.log(((r + 0.3) ** 2 + 0.04) / ((r - 0.3) ** 2 + 0.04)), 0.0, 1.0, epsabs=1e-14, epsrel=1e-13)
    assert abs(val_an - val_qd) / val_qd < 1e-13

    vs = solve_vs(sp["r_s"])
    stls = vs["stls0"]
    print(f"  STLS (it={stls['it']}, diff={stls['diff']:.2e}, HF_err={stls['hf_err']:.2e}): g(0)={stls['g0']:.6f}, gamma0={stls['gamma0']:.6f}, E_c={vs['E_c']:.6f} Ha")
    print(f"  VS (CSR-matched): gamma0_CSR={vs['gamma0_csr']:.6f}, a_VS={vs['a_vs']:.5f}, G_VS(k_F)={float(vs['G_func'](sp['k_F'])):.5f}, G_VS(2k_F)={float(vs['G_func'](2*sp['k_F'])):.5f}")
    assert stls["hf_err"] < 1e-9 and stls["diff"] < 1e-9

    # Finite-T Lindhard check at T = 1000 K across m = 0, 1, 2 (static & nonzero Matsubara!)
    k_F, E_F, T_au = sp["k_F"], sp["E_F_e"], sp["T_au"]
    mu_e = E_F * (1.0 - (np.pi ** 2 / 12.0) * (T_au / E_F) ** 2)
    fT_max_by_m = {}
    for m_mat in [0, 1, 2]:
        nu_m = 2.0 * np.pi * m_mat * T_au
        max_rel_m = 0.0
        parts = []
        for y_t in [0.1, 1.0, 2.0]:
            q_t = y_t * k_F
            p0 = (k_F / np.pi ** 2) * float(lindhard_imag(0.5 * y_t, nu_m / (q_t * k_F)))
            pts = sorted([p for p in [0.5 * q_t, k_F - 12 * T_au / k_F, k_F, k_F + 12 * T_au / k_F] if 0 < p < 1.1 * k_F])
            if m_mat == 0:
                pT, _ = quad(lambda k: 0.0 if abs(2*k-q_t) < 1e-14 else (k/(np.pi**2*q_t))/(np.exp(np.clip((0.5*k**2-mu_e)/T_au,-500,500))+1.0)*np.log(abs((2*k+q_t)/(2*k-q_t))), 0.0, 1.1*k_F, points=pts, epsabs=1e-13, epsrel=1e-12, limit=250)
            else:
                c_nu = (2.0 * nu_m / q_t) ** 2
                pT, _ = quad(lambda k: (k/(2.0*np.pi**2*q_t))/(np.exp(np.clip((0.5*k**2-mu_e)/T_au,-500,500))+1.0)*np.log(((2*k+q_t)**2 + c_nu)/((2*k-q_t)**2 + c_nu)), 0.0, 1.1*k_F, points=pts, epsabs=1e-13, epsrel=1e-12, limit=250)
            rel_v = abs(pT - p0) / p0
            max_rel_m = max(max_rel_m, rel_v)
            parts.append(f"q/kF={y_t}:{rel_v:.3e}")
        fT_max_by_m[m_mat] = max_rel_m
        print(f"  Finite-T Lindhard (1000 K vs 0 K, m={m_mat}, nu_m={nu_m*HA_TO_K:7.1f} K): " + ", ".join(parts) + f" | max={max_rel_m:.3e}")
        assert max_rel_m < 5e-6

    # Exact f-sum-rule Lambda_sum benchmarks + all-electron nonlinear Kohn-Sham proton in jellium
    diel_rpa = DielectricModel(sp, "RPA", stls, vs)
    diel_vs = DielectricModel(sp, "VS", stls, vs)
    diel_stls = DielectricModel(sp, "STLS", stls, vs)
    xi, wi = np.polynomial.legendre.leggauss(120)
    x_q = 0.5 * (xi + 1.0); wx_q = 0.5 * wi; K_q = 2.0 * k_F * x_q
    pref_L = sp["nu0"] * sp["n_au"] / sp["m_p"]
    K2_rpa = float(np.sum(wx_q * 2.0 * x_q * K_q ** 2 * diel_rpa.W_ep_static(K_q) ** 2))
    K2_vs = float(np.sum(wx_q * 2.0 * x_q * K_q ** 2 * diel_vs.W_ep_static(K_q) ** 2))
    K2_stls = float(np.sum(wx_q * 2.0 * x_q * K_q ** 2 * diel_stls.W_ep_static(K_q) ** 2))

    ks_weak = solve_ks_proton_jellium(sp["r_s"], mode="Hartree", Z=0.01)
    ks_hart = solve_ks_proton_jellium(sp["r_s"], mode="Hartree", Z=1.0)
    ks_lda = solve_ks_proton_jellium(sp["r_s"], mode="LDA", Z=1.0)
    print(f"  f-sum benchmarks <K^2 W^2> / sqrt(L): LR-RPA={K2_rpa:.5f} ({np.sqrt(pref_L*K2_rpa)*HA_TO_K:.1f} K), LR-VS={K2_vs:.5f} ({np.sqrt(pref_L*K2_vs)*HA_TO_K:.1f} K), LR-STLS={K2_stls:.5f} ({np.sqrt(pref_L*K2_stls)*HA_TO_K:.1f} K)")
    print(f"  Weak-Z=0.01 Hartree test: Friedel/Z={ks_weak['friedel']/0.01:.6f}, <K^2 T^2>/Z^2={ks_weak['K2_T2']/1e-4:.5f} vs LR-RPA={K2_rpa:.5f}")
    print(f"  NL-Hartree (Z=1): Q_scr={ks_hart['Q_scr']:.5f}, Friedel={ks_hart['friedel']:.5f}, cusp={ks_hart['cusp']:.4f}, dn(0)/n0={ks_hart['dn0_over_n0']:.4f}, <K^2 T^2>={ks_hart['K2_T2']:.5f}, sqrt(L)={np.sqrt(pref_L*ks_hart['K2_T2'])*HA_TO_K:.1f} K")
    print(f"  NL-LDA     (Z=1): Q_scr={ks_lda['Q_scr']:.5f}, Friedel={ks_lda['friedel']:.5f}, cusp={ks_lda['cusp']:.4f}, dn(0)/n0={ks_lda['dn0_over_n0']:.4f}, <K^2 T^2>={ks_lda['K2_T2']:.5f}, sqrt(L)={np.sqrt(pref_L*ks_lda['K2_T2'])*HA_TO_K:.1f} K (+{(ks_lda['K2_T2']/K2_stls-1)*100:.2f}% vs STLS)")
    assert abs(ks_weak["friedel"] / 0.01 - 1.0) < 2e-3
    assert abs(ks_weak["K2_T2"] / 1e-4 - K2_rpa) / K2_rpa < 3e-3
    assert abs(ks_lda["friedel"] - 1.0) < 2e-3 and abs(ks_lda["cusp"] + 2.0) < 0.02

    cs_T_lda = CubicSpline(ks_lda["Kq"], ks_lda["T_K_abs"])
    Wep_nl_lda = lambda K: cs_T_lda(np.clip(np.asarray(K, dtype=float), ks_lda["Kq"][0], ks_lda["Kq"][-1]))

    # -------------------------------------------------------------------------
    # SECTION 3: 3D PLANE-WAVE FERMI SURFACE & BAND DOS (BCC, FCC, HCP)
    # -------------------------------------------------------------------------
    print("\n[3] 3D PLANE-WAVE FERMI SURFACE ANISOTROPY & BAND DOS RATIO N(E_F)/N_0")
    Ndir = 120
    ia = np.arange(Ndir)
    zd = 1.0 - 2.0 * (ia + 0.5) / Ndir
    phid = 2.0 * np.pi * ia / ((1.0 + np.sqrt(5.0)) / 2.0)
    dirs = np.stack([np.sqrt(1.0 - zd ** 2) * np.cos(phid), np.sqrt(1.0 - zd ** 2) * np.sin(phid), zd], axis=1)
    for name, ca in [("bcc", None), ("fcc", None), ("hcp", np.sqrt(8.0 / 3.0))]:
        A, B, pos = make_structure(name, sp["V_atom"], ca)
        vol = abs(np.linalg.det(A))
        G_cut = 14.5
        mm = np.ceil(G_cut * np.linalg.norm(A, axis=1) / (2.0 * np.pi)).astype(int) + 1
        Gall = np.mgrid[-mm[0]:mm[0]+1, -mm[1]:mm[1]+1, -mm[2]:mm[2]+1].reshape(3, -1).T @ B
        Gpw = Gall[np.linalg.norm(Gall, axis=1) < G_cut]
        Npw = len(Gpw)
        iG0 = int(np.argmin(np.linalg.norm(Gpw, axis=1)))
        dG = Gpw[:, None, :] - Gpw[None, :, :]
        dGn = np.linalg.norm(dG, axis=2)
        nz = dGn > 1e-12
        Smat = sum(np.exp(-1j * np.einsum("ija,a->ij", dG, p)) for p in pos)
        Vmat = np.zeros((Npw, Npw), dtype=complex)
        Vmat[nz] = (-diel_stls.W_ep_static(dGn[nz]) / vol) * Smat[nz]
        # Smallest active G / (2 k_F)
        Gn_pw = np.linalg.norm(Gpw, axis=1)
        S_pw = np.abs(np.sum(np.exp(-1j * (Gpw @ pos.T)), axis=1))
        gmin_rat = float(np.min(Gn_pw[(Gn_pw > 1e-8) & (S_pw > 1e-5)]) / (2.0 * k_F))

        def eval_band(kv):
            kG = Gpw + kv[None, :]
            H = Vmat.copy()
            H[np.arange(Npw), np.arange(Npw)] += 0.5 * np.sum(kG ** 2, axis=1)
            ev, vc = eigh(H, subset_by_index=[0, min(5, Npw - 1)])
            ib = 0 if len(pos) == 1 else int(np.argmax(np.abs(vc[iG0, :]) ** 2))
            return float(ev[ib]), (np.abs(vc[:, ib]) ** 2) @ kG

        EF_b = brentq(lambda ef: np.mean([brentq(lambda km: eval_band(km * d)[0] - ef, 0.9 * k_F, 1.1 * k_F, xtol=1e-8) ** 3 for d in dirs]) - k_F ** 3, E_F - 0.3, E_F + 0.1, xtol=1e-7)
        kfs = np.array([brentq(lambda km: eval_band(km * d)[0] - EF_b, 0.9 * k_F, 1.1 * k_F, xtol=1e-9) for d in dirs])
        dos_r = float(np.mean([(kfs[j] ** 2) / np.dot(eval_band(kfs[j] * dirs[j])[1], dirs[j]) for j in range(Ndir)]) / k_F)
        anis = float((np.max(kfs) - np.min(kfs)) / k_F)
        print(f"  {name.upper():3s} (Npw={Npw:3d}): G_min/(2k_F)={gmin_rat:.4f}, E_F/E_F0={EF_b/E_F:.6f}, N(E_F)/N_0={dos_r:.5f}, FS_anis={anis:.5f}")
        assert gmin_rat > 1.04 and 1.00 < dos_r < 1.03 and anis < 0.005

    # 3B. 3rd-order electron-gas (Brovman-Kagan ring) non-pairwise energy E^(3) & PW cross-check
    print("\n[3B] 3RD-ORDER BROVMAN-KAGAN RING NON-PAIRWISE ENERGY E^(3) (STLS VERTEX)")
    # Quadrature convergence check on a representative FCC triangle
    qd24 = build_brovman_kagan_quad(k_F, nr=24, nphi=48)
    qd32 = build_brovman_kagan_quad(k_F, nr=32, nphi=64)
    l3_q24 = lambda3_ring_quad(6.6, 7.6, 10.1, qd24)
    l3_q32 = lambda3_ring_quad(6.6, 7.6, 10.1, qd32)
    l3_qerr = abs(l3_q32 - l3_q24) / abs(l3_q32)
    # Independent 3D plane-wave lambda^3 cross-check on FCC (matching G1, G3 < 14.5 basis)
    A_fc, B_fc, p_fc = make_structure("fcc", sp["V_atom"])
    E3_fc_pwmatch, ntri_m, _ = compute_brovman_kagan_E3(A_fc, B_fc, p_fc, diel_stls, G_cut=14.5, match_pw_basis=True)
    vol_fc = abs(np.linalg.det(A_fc))
    mm_fc = np.ceil(14.5 * np.linalg.norm(A_fc, axis=1) / (2.0 * np.pi)).astype(int) + 1
    G_fc_all = np.mgrid[-mm_fc[0]:mm_fc[0]+1, -mm_fc[1]:mm_fc[1]+1, -mm_fc[2]:mm_fc[2]+1].reshape(3, -1).T @ B_fc
    G_fc = G_fc_all[np.linalg.norm(G_fc_all, axis=1) < 14.5]
    Npw_fc = len(G_fc)
    iG0_fc = int(np.argmin(np.linalg.norm(G_fc, axis=1)))
    dG_fc = G_fc[:, None, :] - G_fc[None, :, :]
    dGn_fc = np.linalg.norm(dG_fc, axis=2)
    V_fc = np.zeros((Npw_fc, Npw_fc), dtype=complex)
    V_fc[dGn_fc > 1e-12] = -diel_stls.W_ep_static(dGn_fc[dGn_fc > 1e-12]) / vol_fc
    xi_k3, wi_k3 = np.polynomial.legendre.leggauss(10)
    rk3, wrk3 = k_F * 0.5 * (xi_k3 + 1.0), k_F * 0.5 * wi_k3
    ia3 = np.arange(32)
    zd3 = 1.0 - 2.0 * (ia3 + 0.5) / 32
    ph3 = 2.0 * np.pi * ia3 / ((1.0 + np.sqrt(5.0)) / 2.0)
    dirs3 = np.stack([np.sqrt(1.0 - zd3 ** 2) * np.cos(ph3), np.sqrt(1.0 - zd3 ** 2) * np.sin(ph3), zd3], axis=1)
    lam_pt3 = 0.15
    E3_pw_chk = 0.0
    for ir3, kr3 in enumerate(rk3):
        w_sh = 3.0 * (kr3 ** 2) * wrk3[ir3] / (k_F ** 3) / len(dirs3)
        for d3 in dirs3:
            kG3 = G_fc + (kr3 * d3)[None, :]
            dg0 = 0.5 * np.sum(kG3 ** 2, axis=1)
            Hp = lam_pt3 * V_fc.copy(); Hp[np.arange(Npw_fc), np.arange(Npw_fc)] += dg0
            Hm = -lam_pt3 * V_fc.copy(); Hm[np.arange(Npw_fc), np.arange(Npw_fc)] += dg0
            evp, vcp = eigh(Hp, subset_by_index=[0, 2])
            evm, vcm = eigh(Hm, subset_by_index=[0, 2])
            E3_pw_chk += w_sh * (evp[int(np.argmax(np.abs(vcp[iG0_fc, :]) ** 2))] - evm[int(np.argmax(np.abs(vcm[iG0_fc, :]) ** 2))]) / (2.0 * lam_pt3 ** 3)
    print(f"  Ring quadrature convergence (24x48 vs 32x64): rel_err={l3_qerr:.2e}")
    print(f"  FCC PW cross-check (G1,G3<14.5, n_tri={ntri_m}): E^(3)_ring={E3_fc_pwmatch*1e3:+.5f} mHa vs 3D PW={E3_pw_chk*1e3:+.5f} mHa (diff={(E3_fc_pwmatch-E3_pw_chk)*1e3:+.4f} mHa)")
    assert l3_qerr < 1e-9 and abs(E3_fc_pwmatch - E3_pw_chk) < 2e-5

    E3_by_cut = {}
    for gc3 in [14.5, 20.0, 24.0]:
        vals3 = {}
        for nm3, ca3 in [("bcc", None), ("fcc", None), ("hcp", np.sqrt(8.0 / 3.0))]:
            A3, B3, p3 = make_structure(nm3, sp["V_atom"], ca3)
            e3_v, nt3, nu3 = compute_brovman_kagan_E3(A3, B3, p3, diel_stls, G_cut=gc3)
            vals3[nm3] = e3_v
        E3_by_cut[gc3] = vals3
        print(f"  G_cut={gc3:4.1f} a_B^-1: BCC={vals3['bcc']*1e3:+.4f}, FCC={vals3['fcc']*1e3:+.4f}, HCP={vals3['hcp']*1e3:+.4f} mHa | dE(BCC-FCC)={(vals3['bcc']-vals3['fcc'])*1e3:+.4f}, dE(HCP-FCC)={(vals3['hcp']-vals3['fcc'])*1e3:+.4f} mHa")
    assert abs(E3_by_cut[24.0]["bcc"] - E3_by_cut[24.0]["fcc"]) < 2e-4
    assert abs(E3_by_cut[24.0]["hcp"] - E3_by_cut[24.0]["fcc"]) < 2e-4

    # -------------------------------------------------------------------------
    # SECTION 4: EWALD-ACCELERATED HARMONIC CRYSTAL SURVEY & 1-vs-4-ATOM CHECK
    # -------------------------------------------------------------------------
    print("\n[4] HARMONIC CRYSTAL SURVEY (EWALD k^-6+k^-8 ACCELERATED)")
    A1, B1, p1 = make_structure("fcc", sp["V_atom"])
    A4, B4, p4 = make_structure("fcc_conv", sp["V_atom"])
    lat1 = CrystalLattice(A1, B1, p1, diel_stls, gmax_el=20.0)
    lat4 = CrystalLattice(A4, B4, p4, diel_stls, gmax_el=20.0)
    q_chk = 0.13 * B4[0] + 0.27 * B4[1] + 0.31 * B4[2]
    kohn_err = abs(float(np.real(np.trace(lat1.dynmat(q_chk, False)))) / (sp["omega_pi_au"] ** 2) - 1.0)
    cosets = [np.array([0, 0, 0]), np.array([1, 0, 0]), np.array([0, 1, 0]), np.array([0, 0, 1])]
    ev4 = np.sort(np.linalg.eigvalsh(lat4.dynmat(q_chk, True)))
    ev1 = np.sort(np.concatenate([np.linalg.eigvalsh(lat1.dynmat(q_chk + c @ B4, True)) for c in cosets]))
    fc_err = float(np.max(np.abs(ev4 - ev1)))
    print(f"  Identity checks: Kohn sum rule err={kohn_err:.2e}, 1-atom vs 4-atom FCC max|dw^2|={fc_err:.2e}")
    assert kohn_err < 1e-12 and fc_err < 1e-6

    cands = [("bcc", None), ("fcc", None), ("hcp", np.sqrt(8.0 / 3.0)), ("sc", None), ("I41amd", 0.55), ("I41amd", 2.60), ("diamond", None)]
    for mode, dm in [("RPA", diel_rpa), ("VS", diel_vs), ("STLS", diel_stls)]:
        print(f"  --- Harmonic ({mode}) ---")
        for nm, ca in cands:
            A, B, pos = make_structure(nm, sp["V_atom"], ca)
            lat = CrystalLattice(A, B, pos, dm, gmax_el=20.0)
            em, e2 = lat.static_energies()
            th = lat.phonon_thermodynamics(Nq=8 if lat.nat == 1 else 6)
            lbl = nm if ca is None else f"{nm}({ca:.2f})"
            extra = ""
            if nm == "bcc":
                ev_N = np.linalg.eigvalsh(lat.dynmat(0.5 * B[2], True))
                wN_min = float(np.sign(ev_N[0]) * np.sqrt(abs(ev_N[0])) * HA_TO_K)
                extra = f" | N-pt T1[110]={wN_min:+.0f} K"
            if not th["stable"]:
                print(f"    {lbl:<12s}: E_stat={em+e2:.6f} Ha | UNSTABLE ({th['n_imag']}/{th['n_tot']}, min {th['w_min_K']:.0f} K){extra}")
            else:
                print(f"    {lbl:<12s}: E_stat={em+e2:.6f} Ha, F_ph={th['F_ph']:.6f} Ha, F_tot={em+e2+th['F_ph']:.6f} Ha, <w>={th['w_mean_K']:.0f} K, g_L={th['gamma_LT']:.4f}{extra}")
            if nm in ("sc", "I41amd", "diamond"):
                assert not th["stable"] and (em + e2) > -1.425

    # 4B. Expanded crystal-structure phase space (I41amd [0.45,3.40], hcp [1.45,1.85], sh, Fmmm)
    print("\n[4B] EXPANDED CRYSTAL-STRUCTURE PHASE SPACE (STLS)")
    E_fcc_ref = sum(lat1.static_energies())
    # Exact symmetry identities: I41amd(sqrt(2))==diamond, Fmmm(1,1)==fcc, Fmmm(1,1/sqrt(2))==bcc
    A_d, B_d, p_d = make_structure("diamond", sp["V_atom"])
    E_diam_ref = sum(CrystalLattice(A_d, B_d, p_d, diel_stls, gmax_el=20.0).static_energies())
    A_i2, B_i2, p_i2 = make_structure("I41amd", sp["V_atom"], np.sqrt(2.0))
    E_i41_sq2 = sum(CrystalLattice(A_i2, B_i2, p_i2, diel_stls, gmax_el=20.0).static_energies())
    A_b0, B_b0, p_b0 = make_structure("bcc", sp["V_atom"])
    E_bcc_ref = sum(CrystalLattice(A_b0, B_b0, p_b0, diel_stls, gmax_el=20.0).static_energies())
    A_fm1, B_fm1, p_fm1 = make_structure("Fmmm", sp["V_atom"], 1.0, 1.0)
    E_fm_fcc = sum(CrystalLattice(A_fm1, B_fm1, p_fm1, diel_stls, gmax_el=20.0).static_energies())
    A_fmb, B_fmb, p_fmb = make_structure("Fmmm", sp["V_atom"], 1.0 / np.sqrt(2.0), 1.0)
    E_fm_bcc = sum(CrystalLattice(A_fmb, B_fmb, p_fmb, diel_stls, gmax_el=20.0).static_energies())
    print(f"  Symmetry checks: |I41amd(sqrt2)-diamond|={abs(E_i41_sq2-E_diam_ref):.2e}, |Fmmm(1,1)-fcc|={abs(E_fm_fcc-E_fcc_ref):.2e}, |Fmmm(1,1/sqrt2)-bcc|={abs(E_fm_bcc-E_bcc_ref):.2e} Ha")
    assert abs(E_i41_sq2 - E_diam_ref) < 1e-10 and abs(E_fm_fcc - E_fcc_ref) < 1e-10 and abs(E_fm_bcc - E_bcc_ref) < 1e-10

    print("  --- I41amd full c/a scan in [0.45, 3.40] (beta-Sn -> diamond -> Cs-IV) ---")
    i41_min_dE = 1e9
    for ca in [0.45, 0.55, 0.70, 0.90, 1.15, np.sqrt(2.0), 1.70, 2.00, 2.30, 2.60, 2.90, 3.20, 3.40]:
        A_s, B_s, p_s = make_structure("I41amd", sp["V_atom"], ca)
        lat_s = CrystalLattice(A_s, B_s, p_s, diel_stls, gmax_el=20.0)
        es = sum(lat_s.static_energies())
        th_s = lat_s.phonon_thermodynamics(Nq=4 if ca < 2.8 else 6)
        dE_ms = (es - E_fcc_ref) * 1e3
        i41_min_dE = min(i41_min_dE, dE_ms)
        print(f"    I41amd(c/a={ca:5.3f}): E_stat={es:.6f} Ha (dE vs FCC={dE_ms:+6.2f} mHa) | UNSTABLE ({th_s['n_imag']}/{th_s['n_tot']}, min {th_s['w_min_K']:.0f} K)")
        assert (not th_s["stable"]) and dE_ms > 7.0
    print(f"    --> Minimum I41amd excess energy across [0.45, 3.40]: +{i41_min_dE:.2f} mHa/atom (all dynamically unstable)")

    print("  --- HCP c/a scan in [1.45, 1.85] ---")
    hcp_scan = []
    for ca in [1.45, 1.50, 1.55, 1.60, np.sqrt(8.0 / 3.0), 1.66, 1.70, 1.75, 1.80, 1.85]:
        A_s, B_s, p_s = make_structure("hcp", sp["V_atom"], ca)
        lat_s = CrystalLattice(A_s, B_s, p_s, diel_stls, gmax_el=20.0)
        es = sum(lat_s.static_energies())
        th_s = lat_s.phonon_thermodynamics(Nq=6)
        assert th_s["stable"]
        hcp_scan.append((ca, es, es + th_s["F_ph"], th_s["w_mean_K"]))
        print(f"    HCP(c/a={ca:6.4f}): E_stat={es:.6f} Ha, F_tot={es+th_s['F_ph']:.6f} Ha, <w>={th_s['w_mean_K']:.0f} K | STABLE")
    best_hcp = min(hcp_scan, key=lambda x: x[2])
    print(f"    --> Optimal HCP c/a in scan: {best_hcp[0]:.4f} (E_stat={best_hcp[1]:.6f}, F_tot={best_hcp[2]:.6f} Ha)")

    print("  --- Simple Hexagonal (sh) c/a scan in [0.75, 1.25] ---")
    for ca in [0.75, 0.85, 0.93, 1.00, 1.10, 1.25]:
        A_s, B_s, p_s = make_structure("sh", sp["V_atom"], ca)
        lat_s = CrystalLattice(A_s, B_s, p_s, diel_stls, gmax_el=20.0)
        es = sum(lat_s.static_energies())
        th_s = lat_s.phonon_thermodynamics(Nq=6)
        dE_ms = (es - E_fcc_ref) * 1e3
        print(f"    sh(c/a={ca:5.2f}): E_stat={es:.6f} Ha (dE vs FCC={dE_ms:+6.2f} mHa) | UNSTABLE ({th_s['n_imag']}/{th_s['n_tot']}, min {th_s['w_min_K']:.0f} K)")
        assert (not th_s["stable"]) and dE_ms > 6.5

    print("  --- Orthorhombic Fmmm shears & Bain path ---")
    fmmm_list = [
        (1.00, 1.00, "FCC exact"),
        (1.02, 0.98, "shear 2%"),
        (1.05, 0.95, "shear 5%"),
        (1.10, 0.90, "shear 10%"),
        (1.15, 0.85, "shear 15%"),
        (1.20, 0.80, "shear 20%"),
        (1.00, 1.0 / np.sqrt(2.0), "BCC exact"),
        (1.00, 0.80, "Bain 0.80"),
        (1.00, 0.85, "Bain 0.85"),
        (1.00, 0.90, "Bain 0.90"),
        (1.00, 1.10, "Bain 1.10"),
        (1.00, 1.15, "Bain 1.15"),
        (1.10, 0.75, "ortho-BCC"),
    ]
    E_fm_shears = {}
    for ba, ca, note in fmmm_list:
        A_s, B_s, p_s = make_structure("Fmmm", sp["V_atom"], ca, ba)
        lat_s = CrystalLattice(A_s, B_s, p_s, diel_stls, gmax_el=20.0)
        es = sum(lat_s.static_energies())
        nq_fm = 8 if note in ("FCC exact", "BCC exact", "shear 2%", "shear 5%", "Bain 0.80", "Bain 0.85") else 6
        th_s = lat_s.phonon_thermodynamics(Nq=nq_fm)
        dE_ms = (es - E_fcc_ref) * 1e3
        E_fm_shears[note] = es
        st_str = f"STABLE (F_tot={es+th_s['F_ph']:.6f} Ha, <w>={th_s['w_mean_K']:.0f} K)" if th_s["stable"] else f"UNSTABLE ({th_s['n_imag']}/{th_s['n_tot']}, min {th_s['w_min_K']:.0f} K)"
        print(f"    Fmmm(b/a={ba:.2f},c/a={ca:.4f}) [{note:<10s}]: E_stat={es:.6f} Ha (dE vs FCC={dE_ms:+6.3f} mHa) | {st_str}")
        if note != "FCC exact":
            assert dE_ms > 0.0
    # Elastic cubic shear modulus C' = (C11 - C12)/2 from 2% orthorhombic shear: dE/V = 2 C' delta^2 (for a->a, b->(1+d), c->(1-d) at const V -> eps_xx=0, eps_yy=+d, eps_zz=-d -> u = C' (2 d^2)?)
    # Careful: for volume-conserving a' = s, b' = s*(1+d), c' = s*(1-d), s = (1-d^2)^(-1/3) = 1 + d^2/3:
    # Linearized strains: e_xx = 0, e_yy = +d, e_zz = -d, sum e_ii = 0; cubic elastic energy density = (1/2) C11 (e_yy^2 + e_zz^2) + C12 (e_yy e_zz) = (C11 - C12) d^2 = 2 C' d^2!
    C_prime_TPa = ((E_fm_shears["shear 2%"] - E_fcc_ref) / sp["V_atom"]) / (2.0 * 0.02 ** 2) * HA_BOHR3_TO_TPA
    print(f"    --> FCC cubic shear modulus C'=(C11-C12)/2 from 2% Fmmm shear: {C_prime_TPa:.3f} TPa (>0, elastically stable)")
    assert C_prime_TPa > 0.5

    # 4C. Equation-of-state pressure P (in TPa) at rho = 10 g/cm^3, T = 1000 K & -dF/dV cross-check
    print("\n[4C] EQUATION-OF-STATE PRESSURE P (TPa) AT rho=10 g/cm^3, T=1000 K & -dF/dV CROSS-CHECK")
    def _ueg_eos(rs_v):
        Vat = (4.0 * np.pi / 3.0) * (rs_v ** 3)
        nv = 1.0 / Vat
        kf_v = (9.0 * np.pi / 4.0) ** (1.0 / 3.0) / rs_v
        ef_v = 0.5 * kf_v ** 2
        F_id = 0.6 * ef_v - (np.pi ** 2 / 4.0) * (T_au ** 2) / ef_v
        P_id = 0.4 * nv * ef_v + (np.pi ** 2 / 6.0) * nv * (T_au ** 2) / ef_v
        Ex = -3.0 * kf_v / (4.0 * np.pi)
        Px = (1.0 / 3.0) * nv * Ex
        st_v = solve_stls(rs_v, Nu=110, tol=1e-10)
        xi_c, wi_c = np.polynomial.legendre.leggauss(16)
        rp_c = 0.5 * rs_v * (xi_c + 1.0)
        wp_c = 0.5 * rs_v * wi_c
        uc_c = np.array([solve_stls(rj, Nu=90, tol=1e-10)["E_pot"] - (-3.0 * ((9.0 * np.pi / 4.0) ** (1.0 / 3.0) / rj) / (4.0 * np.pi)) for rj in rp_c])
        Ec = float(np.sum(wp_c * rp_c * uc_c) / (rs_v ** 2))
        Uc = st_v["E_pot"] - st_v["E_x"]
        Pc = (nv / 3.0) * (2.0 * Ec - Uc)
        sp_r = dict(sp, r_s=rs_v, V_atom=Vat, n_au=nv, k_F=kf_v, E_F_e=ef_v, omega_pi_au=np.sqrt(4.0 * np.pi * nv / sp["m_p"]))
        dm_r = DielectricModel(sp_r, "STLS", st_v, None)
        A_r, B_r, p_r = make_structure("fcc", Vat)
        lat_r = CrystalLattice(A_r, B_r, p_r, dm_r, gmax_el=20.0)
        em_r, e2_r = lat_r.static_energies()
        th_r = lat_r.phonon_thermodynamics(Nq=8)
        u8 = (np.arange(8) + 0.5) / 8.0 - 0.5
        uu8, vv8, ww8 = np.meshgrid(u8, u8, u8, indexing="ij")
        qp8 = np.stack([uu8.ravel(), vv8.ravel(), ww8.ravel()], axis=1) @ B_r
        w_r = np.sqrt(np.array([np.linalg.eigvalsh(lat_r.dynmat(q, True)) for q in qp8 if np.linalg.norm(q) > 1e-12]))
        K_ph = 0.5 * float(np.mean(np.sum(0.5 * w_r / np.tanh(w_r / (2.0 * T_au)), axis=1)))
        F_tot = F_id + Ex + Ec + em_r + e2_r + th_r["F_ph"]
        return dict(Vat=Vat, nv=nv, F_id=F_id, P_id=P_id, Ex=Ex, Px=Px, Ec=Ec, Pc=Pc, dm=dm_r, lat=lat_r, em=em_r, e2=e2_r, F_ph=th_r["F_ph"], K_ph=K_ph, F_tot=F_tot)

    delta_rs = 0.002
    eos0 = _ueg_eos(sp["r_s"])
    eosp = _ueg_eos(sp["r_s"] * (1.0 + delta_rs))
    eosm = _ueg_eos(sp["r_s"] * (1.0 - delta_rs))
    dV_eos = eosp["Vat"] - eosm["Vat"]

    # Analytic 2nd-order band pressure P_2 = (1/(2 V^2)) sum_{G!=0} [v_el + (1/3)G dv_el/dG + n dv_el/dn]
    gmax_p2 = 26.0
    mm_p2 = np.ceil(gmax_p2 * np.linalg.norm(eos0["lat"].A, axis=1) / (2.0 * np.pi)).astype(int) + 1
    G_p2 = np.mgrid[-mm_p2[0]:mm_p2[0]+1, -mm_p2[1]:mm_p2[1]+1, -mm_p2[2]:mm_p2[2]+1].reshape(3, -1).T @ eos0["lat"].B
    G2_p2 = np.sum(G_p2 ** 2, axis=1)
    Gn_p2 = np.sqrt(G2_p2[(G2_p2 > 1e-12) & (G2_p2 < gmax_p2 ** 2)])
    ve_p2 = eos0["dm"].v_el_static(Gn_p2)
    G_dv_dG = (eos0["dm"].v_el_static(Gn_p2 * 1.0001) - eos0["dm"].v_el_static(Gn_p2 * 0.9999)) / 0.0002
    dn_rel_eos = (eosp["nv"] - eosm["nv"]) / eos0["nv"]
    n_dv_dn = (eosp["dm"].v_el_static(Gn_p2) - eosm["dm"].v_el_static(Gn_p2)) / dn_rel_eos
    P2_an = float(np.sum(ve_p2 + (1.0 / 3.0) * G_dv_dG + n_dv_dn) / (2.0 * eos0["Vat"] ** 2))
    P_mad_an = (1.0 / 3.0) * eos0["nv"] * eos0["em"]
    P_kin_harm = (2.0 / 3.0) * eos0["nv"] * eos0["K_ph"]
    P_ph_fd = -(eosp["F_ph"] - eosm["F_ph"]) / dV_eos
    P_vir_harm = P_ph_fd - P_kin_harm
    P_ueg_au = eos0["P_id"] + eos0["Px"] + eos0["Pc"]

    eos_rows = [
        ("Ideal electron Fermi", eos0["P_id"], -(eosp["F_id"] - eosm["F_id"]) / dV_eos),
        ("Electron exchange",    eos0["Px"],   -(eosp["Ex"] - eosm["Ex"]) / dV_eos),
        ("STLS correlation",     eos0["Pc"],   -(eosp["Ec"] - eosm["Ec"]) / dV_eos),
        ("Madelung (static)",    P_mad_an,     -(eosp["em"] - eosm["em"]) / dV_eos),
        ("2nd-order band E_2",   P2_an,        -(eosp["e2"] - eosm["e2"]) / dV_eos),
        ("Proton ZP+th (harm.)", P_kin_harm + P_vir_harm, P_ph_fd),
    ]
    P_tot_an = sum(x[1] for x in eos_rows)
    P_tot_fd = -(eosp["F_tot"] - eosm["F_tot"]) / dV_eos
    for cname, pan, pfd in eos_rows:
        print(f"  EOS {cname:<22s}: analytic/vir={pan*HA_BOHR3_TO_TPA:+10.5f} TPa | -dF/dV={pfd*HA_BOHR3_TO_TPA:+10.5f} TPa | diff={(pan-pfd)*HA_BOHR3_TO_TPA:+.5f} TPa")
    print(f"    (Harmonic proton split: P_kin,p={P_kin_harm*HA_BOHR3_TO_TPA:+.5f} TPa, P_vir,p^harm={P_vir_harm*HA_BOHR3_TO_TPA:+.5f} TPa)")
    print(f"  TOTAL FCC (harmonic, 1000 K): sum={P_tot_an*HA_BOHR3_TO_TPA:+.5f} TPa | direct -dF_tot/dV={P_tot_fd*HA_BOHR3_TO_TPA:+.5f} TPa (diff={(P_tot_an-P_tot_fd)*HA_BOHR3_TO_TPA:+.5f} TPa)")
    # Also estimate 3rd-order Brovman-Kagan ring pressure P^(3) = -dE^(3)/dV on FCC at G_cut=20!
    E3_p_v, _, _ = compute_brovman_kagan_E3(eosp["lat"].A, eosp["lat"].B, eosp["lat"].pos, eosp["dm"], G_cut=20.0)
    E3_m_v, _, _ = compute_brovman_kagan_E3(eosm["lat"].A, eosm["lat"].B, eosm["lat"].pos, eosm["dm"], G_cut=20.0)
    P3_est_TPa = -(E3_p_v - E3_m_v) / dV_eos * HA_BOHR3_TO_TPA
    print(f"  3rd-order Brovman-Kagan pressure estimate P^(3) = -dE^(3)/dV (FCC, G<20): {P3_est_TPa:+.5f} TPa ({P3_est_TPa/(P_tot_an*HA_BOHR3_TO_TPA)*100:+.2f}% of P_tot)")
    assert abs(P_tot_an - P_tot_fd) * HA_BOHR3_TO_TPA < 2e-3
    assert 27.5 < P_tot_an * HA_BOHR3_TO_TPA < 29.0

    # -------------------------------------------------------------------------
    # SECTION 5: ANHARMONIC SSCHA (BCC, FCC, HCP) & FORCE/POTENTIAL CHECKS
    # -------------------------------------------------------------------------
    print("\n[5] FAST HALF-SPACE EWALD CHECKS & ANHARMONIC SSCHA (STLS, T=1000 K)")
    Lb, pos_b, _, _, _ = build_orthorhombic_supercell("bcc", sp["V_atom"], (4, 4, 4))
    pot_chk = FastEwaldHalfPotential(Lb, len(pos_b), diel_stls, eta=1.9, kap=5.0, gcut=10.5)
    Ub0, Fb0 = pot_chk.energy_and_forces_batch(pos_b)
    rng_f = np.random.default_rng(7)
    pos_bp = pos_b + rng_f.normal(0.0, 0.08, size=pos_b.shape)
    _, Fbp = pot_chk.energy_and_forces_batch(pos_bp)
    max_fd = 0.0
    for j in [0, 17, 77]:
        for ax in range(3):
            p_p = pos_bp.copy(); p_p[j, ax] += 1e-5
            p_m = pos_bp.copy(); p_m[j, ax] -= 1e-5
            fd = -(pot_chk.energy_and_forces_batch(p_p)[0] - pot_chk.energy_and_forces_batch(p_m)[0]) / 2e-5
            max_fd = max(max_fd, abs(fd - Fbp[j, ax]))
    print(f"  FastEwaldHalf check (BCC N=128): E0={Ub0/len(pos_b):.8f} Ha, max|F0|={np.max(np.abs(Fb0)):.2e}, FD force err={max_fd:.2e}")
    assert np.max(np.abs(Fb0)) < 1e-13 and max_fd < 5e-5

    # Exact QHO PIMD benchmark
    class QHO:
        def __init__(self, N, m, w):
            self.N = N; self.m = m; self.w2 = w ** 2
        def energy_and_forces_batch(self, R):
            return 0.5 * self.m * self.w2 * np.sum(R ** 2, axis=(1, 2)), -self.m * self.w2 * R

    w_ho = 9000.0 / HA_TO_K
    pimd_ho = PILEThermostatPIMD(QHO(64, sp["m_p"], w_ho), 1000.0, P_beads=48, m_p=sp["m_p"], dt_au=8.0, tau0_au=120.0, seed=11)
    Rh, Mh, Uh, Fh = pimd_ho.init_state(np.zeros((64, 3)))
    E_ho_l, chi1_l = [], []
    for st in range(1000):
        Rh, Mh, Uh, Fh = pimd_ho.step(Rh, Mh, Fh)
        if st >= 250:
            E_ho_l.append(pimd_ho.centroid_virial_kinetic(Rh, Fh) + float(np.mean(Uh) / 64.0))
            xk = np.fft.rfft(Rh, axis=0) / pimd_ho.P
            chi1_l.append(pimd_ho.beta * float(np.mean(np.abs(xk[1]) ** 2)))
    E_ho_ex = 1.5 * w_ho / np.tanh(w_ho / (2.0 * T_au))
    chi1_ex = 1.0 / (sp["m_p"] * (w_ho ** 2 + (2.0 * np.pi * T_au) ** 2))
    print(f"  QHO PIMD benchmark (w=9000K, P=48): E={np.mean(E_ho_l):.6f} (exact {E_ho_ex:.6f}, rel {(np.mean(E_ho_l)-E_ho_ex)/E_ho_ex:+.2%}), chi(nu1)={np.mean(chi1_l):.4e} (exact {chi1_ex:.4e}, rel {(np.mean(chi1_l)-chi1_ex)/chi1_ex:+.2%})")
    assert abs(np.mean(E_ho_l) - E_ho_ex) / E_ho_ex < 0.025 and abs(np.mean(chi1_l) - chi1_ex) / chi1_ex < 0.03

    # Parallelize all 3 SSCHA runs + all Section 6 PIMD/TI jobs + all 8 harmonic MC kernels
    n_workers = min(16, max(1, os.cpu_count() or 1))
    with Pool(processes=min(3, n_workers)) as pool:
        ss_raw = pool.map(_dispatch_job, [("sscha", ("hcp", (4, 3, 3))), ("sscha", ("bcc", (4, 4, 4))), ("sscha", ("fcc", (3, 3, 3)))])
    sscha_res = {x[1]["struct"]: x[1] for x in ss_raw}
    for struct in ["bcc", "fcc", "hcp"]:
        ss = sscha_res[struct]
        print(f"  SSCHA {struct.upper():3s} (N={ss['N']:3d}): F_SSCHA={ss['F_sscha']:.6f}+/-{ss['F_err']:.6f} Ha | w_min={ss['w_min_K']:.1f}K, <w>={ss['w_mean_K']:.1f}K, g_L={ss['gamma_L']:.4f} (harm_imag={ss['n_harm_imag']})")
        assert ss["w_min_K"] > 1500.0 and ss["w_mean_K"] > 9000.0 and ss["gamma_L"] < 0.18

    # -------------------------------------------------------------------------
    # SECTION 6: PARALLEL PAIR-POTENTIAL PIMD (BCC, FCC, HCP, LIQUID) & TI
    # -------------------------------------------------------------------------
    t_s6 = time.time()
    print("\n[6] PAIR-POTENTIAL PIMD AT T=1000 K (BCC, FCC, HCP, LIQUID) & QUANTUM FREE-ENERGY TI")
    xi5, wi5 = np.polynomial.legendre.leggauss(5)
    alphas, walphas = 0.5 * (xi5 + 1.0), 0.5 * wi5
    xi6, wi6 = np.polynomial.legendre.leggauss(6)
    u_pts, wu_pts = 0.5 * (xi6 + 1.0), 0.5 * wi6
    w_E_K = 9150.0
    T_hi = 12000.0
    P_fl = 24
    T_liq_grid = [12000.0, 8000.0, 5000.0, 3200.0, 2000.0, 1400.0, 1000.0]
    P_T = {12000.0: 12, 8000.0: 14, 5000.0: 16, 3200.0: 18, 2000.0: 20, 1400.0: 24, 1000.0: 24}

    all_jobs = []
    ew54 = (2.2, 5.8, 12.0)
    # Heaviest jobs first for optimal 16-worker load balancing!
    # Main 4 phases at P=24 + Trotter P=48 checks on BOTH FCC & LIQUID + N=54 finite-size checks on BCC & LIQUID!
    jobs_ph = [
        ("LIQ_P48", "bcc", (4, 4, 4), 1000.0, 48, 150, 220, True,  404),
        ("FCC_P48", "fcc", (3, 3, 3), 1000.0, 48, 150, 220, False, 701),
        ("HCP",     "hcp", (4, 3, 3), 1000.0, 24, 180, 300, False, 303),
        ("LIQUID",  "bcc", (4, 4, 4), 1000.0, 24, 200, 320, True,  404),
        ("BCC",     "bcc", (4, 4, 4), 1000.0, 24, 180, 320, False, 101),
        ("FCC",     "fcc", (3, 3, 3), 1000.0, 24, 180, 320, False, 202),
        ("BCC_N54", "bcc", (3, 3, 3), 1000.0, 24, 180, 320, False, 801, ew54),
        ("LIQ_N54", "bcc", (3, 3, 3), 1000.0, 24, 200, 320, True,  802, ew54),
    ]
    for jb in jobs_ph:
        all_jobs.append(("phase", jb))
    for i, a in enumerate(alphas):
        all_jobs.append(("fl", ("bcc", (4, 4, 4), float(a), w_E_K, 1000.0, P_fl, 100, 200, 1100 + i)))
    for i, a in enumerate(alphas):
        all_jobs.append(("fl", ("fcc", (3, 3, 3), float(a), w_E_K, 1000.0, P_fl, 100, 200, 1000 + i)))
    for i, Tv in enumerate(T_liq_grid):
        all_jobs.append(("temp", ("LIQ", "bcc", (4, 4, 4), Tv, P_T[Tv], True, 140, 260, 3000 + i)))
    for i, Tv in enumerate([2000.0, 3200.0, 5000.0]):
        all_jobs.append(("temp", ("FCC", "fcc", (3, 3, 3), Tv, P_T[Tv], False, 140, 260, 4000 + i)))
    for i, u in enumerate(u_pts):
        all_jobs.append(("lam", (float(u), 5000.0, 16, 100, 200, 5000 + i)))
    for i, u in enumerate(u_pts):
        all_jobs.append(("lam", (float(u), T_hi, 12, 100, 200, 2000 + i)))
    # Also run all 8 harmonic MC kernels in the same pool!
    harm_specs = [
        ("HCP", "RPA", False), ("HCP", "VS", False), ("HCP", "STLS", False), ("HCP", "STLS", True),
        ("FCC", "RPA", False), ("FCC", "VS", False), ("FCC", "STLS", False), ("FCC", "STLS", True),
    ]
    for hs in harm_specs:
        all_jobs.append(("harm_mc", hs))
    # Finite-size N=54 complete solid-liquid free-energy TI (BCC vs LIQUID)!
    for i, a in enumerate(alphas):
        all_jobs.append(("fl", ("bcc", (3, 3, 3), float(a), w_E_K, 1000.0, P_fl, 100, 200, 6100 + i, ew54)))
    for i, Tv in enumerate(T_liq_grid):
        all_jobs.append(("temp", ("LIQ54", "bcc", (3, 3, 3), Tv, P_T[Tv], True, 140, 240, 6300 + i, ew54)))
    for i, u in enumerate(u_pts):
        all_jobs.append(("lam", (float(u), T_hi, 12, 100, 200, 6200 + i, (3, 3, 3), ew54)))

    with Pool(processes=n_workers) as pool:
        raw_out = pool.map(_dispatch_job, all_jobs, chunksize=1)

    n_ph = len(jobs_ph)
    n_fl = len(alphas)
    n_tl = len(T_liq_grid)
    n_u = len(u_pts)
    n_hm = len(harm_specs)
    pimd_all = [x[1] for x in raw_out[:n_ph]]
    by_lbl = {r["label"]: r for r in pimd_all}
    pimd_res = [by_lbl["BCC"], by_lbl["FCC"], by_lbl["HCP"], by_lbl["LIQUID"]]
    pimd_extra = [by_lbl["FCC_P48"], by_lbl["LIQ_P48"], by_lbl["BCC_N54"], by_lbl["LIQ_N54"]]
    c = n_ph
    fl_bcc = [x[1] for x in raw_out[c:c + n_fl]]; c += n_fl
    fl_fcc = [x[1] for x in raw_out[c:c + n_fl]]; c += n_fl
    liq_scan = [x[1] for x in raw_out[c:c + n_tl]]; c += n_tl
    sol_scan = [x[1] for x in raw_out[c:c + 3]]; c += 3
    lam_5k = [x[1] for x in raw_out[c:c + n_u]]; c += n_u
    lam_hi = [x[1] for x in raw_out[c:c + n_u]]; c += n_u
    harm_raw = [x[1] for x in raw_out[c:c + n_hm]]; c += n_hm
    fl_bcc_54 = [x[1] for x in raw_out[c:c + n_fl]]; c += n_fl
    liq_scan_54 = [x[1] for x in raw_out[c:c + n_tl]]; c += n_tl
    lam_hi_54 = [x[1] for x in raw_out[c:c + n_u]]; c += n_u

    for r in pimd_res + pimd_extra:
        P_kin_r = (2.0 / 3.0) * sp["n_au"] * r["K_m"]
        P_tot_r = (P_ueg_au + P_kin_r + r["P_vir_m"]) * HA_BOHR3_TO_TPA
        P_err_r = r["P_vir_e"] * HA_BOHR3_TO_TPA
        print(f"  PIMD {r['label']:7s} (N={r['N']:3d}, P={r['P']:2d}): E={r['E_m']:.6f}+/-{r['E_e']:.6f} Ha (K={r['K_m']:.5f}, U={r['U_m']:.5f}) | P={P_tot_r:.4f}+/-{P_err_r:.4f} TPa (P_kin={P_kin_r*HA_BOHR3_TO_TPA:.4f}, P_vir={r['P_vir_m']*HA_BOHR3_TO_TPA:+.4f}) | g_L={r['gamma_L']:.4f} | MSD={r['msd_end']:.4f} | S_bragg={r['S_bragg_max']:.2f} | sum_err={r['sum_rule_err']:.2e}")
        assert r["sum_rule_err"] < 1e-13
        assert 27.5 < P_tot_r < 29.0
        if r["label"] not in ("LIQUID", "LIQ_P48", "LIQ_N54"):
            assert r["msd_end"] < 0.12 and r["S_bragg_max"] > 20.0
        else:
            assert r["msd_end"] > 0.08 and r["S_bragg_max"] < 20.0
    dE_trot_fcc = (by_lbl["FCC_P48"]["E_m"] - by_lbl["FCC"]["E_m"]) * 1e3
    dE_trot_liq = (by_lbl["LIQ_P48"]["E_m"] - by_lbl["LIQUID"]["E_m"]) * 1e3
    print(f"  Trotter P=24->48 energy shift check: dE(FCC)={dE_trot_fcc:+.3f} mHa vs dE(LIQUID)={dE_trot_liq:+.3f} mHa (diff={dE_trot_liq-dE_trot_fcc:+.3f} mHa -> Trotter cancellation OK)")
    assert abs(dE_trot_liq - dE_trot_fcc) < 0.7

    # Assemble Frenkel-Ladd solid free energies (finite-P quantum Einstein reference!)
    w_E_au = w_E_K / HA_TO_K
    xp = P_fl * np.arcsinh(w_E_au / (2.0 * P_fl * T_au))
    f_ho_P = T_au * (xp + np.log1p(-np.exp(-2.0 * xp)))
    F_sol = {}
    for nm, N_at, fl_r in [("FCC", 108, fl_fcc), ("BCC", 128, fl_bcc)]:
        dU = np.array([x[1] for x in fl_r]); dUe = np.array([x[2] for x in fl_r])
        integ = float(np.sum(walphas * dU))
        ierr = float(np.sqrt(np.sum((walphas * dUe) ** 2)))
        F_tot = 3.0 * (N_at - 1.0) / N_at * f_ho_P - (T_au / N_at) * np.log(sp["V_atom"] * (N_at ** 1.5) / (Lambda_p_au ** 3)) + integ
        F_sol[nm] = (F_tot, ierr)
        print(f"  F_PIMD({nm}, 1000 K, P={P_fl}) = {F_tot:.6f} +/- {ierr:.6f} Ha (vs F_SSCHA = {sscha_res[nm.lower()]['F_sscha']:.6f} Ha -> Gibbs-Bogoliubov OK)")
        assert F_tot < sscha_res[nm.lower()]["F_sscha"] + 1e-4

    def ideal_boltz_F(T_val, N_at=128):
        Tv = T_val / HA_TO_K
        Lam = np.sqrt(2.0 * np.pi / (sp["m_p"] * Tv))
        return Tv * (np.log(sp["n_au"] * (Lam ** 3)) - 1.0 + (math.lgamma(N_at + 1) - (N_at * np.log(N_at) - N_at)) / N_at)

    F_ex_hi = float(np.sum(wu_pts * 2.0 * u_pts * np.array([x[2] for x in lam_hi])))
    F_ex_hi_e = float(np.sqrt(np.sum((wu_pts * 2.0 * u_pts * np.array([x[3] for x in lam_hi])) ** 2)))
    F_liq_hi = ideal_boltz_F(T_hi) + F_ex_hi

    Ts = np.array([r["T_K"] for r in liq_scan])
    Es = np.array([r["E_m"] for r in liq_scan])
    Ees = np.array([r["E_e"] for r in liq_scan])
    s_arr = np.log(T_hi / Ts)
    cs_gh = CubicSpline(s_arr, Es / (Ts / HA_TO_K))
    T_hi_au = T_hi / HA_TO_K
    F_liq_T = np.array([(Tv / HA_TO_K) * (F_liq_hi / T_hi_au + cs_gh.integrate(0.0, sv)) for Tv, sv in zip(Ts, s_arr)])
    rng_e = np.random.default_rng(99)
    F1000_mc = [T_au * ((F_liq_hi + rng_e.normal(0.0, F_ex_hi_e)) / T_hi_au + CubicSpline(s_arr, (Es + rng_e.normal(0.0, Ees)) / (Ts / HA_TO_K)).integrate(0.0, s_arr[-1])) for _ in range(500)]
    F_liq_1000, F_liq_1000_e = float(F_liq_T[-1]), float(np.std(F1000_mc))

    F_liq_5k_dir = ideal_boltz_F(5000.0) + float(np.sum(wu_pts * 2.0 * u_pts * np.array([x[2] for x in lam_5k])))
    F_liq_5k_err = float(np.sqrt(np.sum((wu_pts * 2.0 * u_pts * np.array([x[3] for x in lam_5k])) ** 2)))
    F_liq_5k_gh = float(F_liq_T[2])
    dF_fcc = F_liq_1000 - F_sol["FCC"][0]
    dF_fcc_e = float(np.hypot(F_liq_1000_e, F_sol["FCC"][1]))
    dF_bcc = F_liq_1000 - F_sol["BCC"][0]
    dF_bcc_e = float(np.hypot(F_liq_1000_e, F_sol["BCC"][1]))

    # Assemble N=54 finite-size solid-liquid TI check!
    dU54 = np.array([x[1] for x in fl_bcc_54]); dUe54 = np.array([x[2] for x in fl_bcc_54])
    F_bcc_54 = 3.0 * (54.0 - 1.0) / 54.0 * f_ho_P - (T_au / 54.0) * np.log(sp["V_atom"] * (54.0 ** 1.5) / (Lambda_p_au ** 3)) + float(np.sum(walphas * dU54))
    F_bcc_54_e = float(np.sqrt(np.sum((walphas * dUe54) ** 2)))
    F_ex_hi_54 = float(np.sum(wu_pts * 2.0 * u_pts * np.array([x[2] for x in lam_hi_54])))
    F_ex_hi_54_e = float(np.sqrt(np.sum((wu_pts * 2.0 * u_pts * np.array([x[3] for x in lam_hi_54])) ** 2)))
    F_liq_hi_54 = ideal_boltz_F(T_hi, 54) + F_ex_hi_54
    Es54 = np.array([r["E_m"] for r in liq_scan_54]); Ees54 = np.array([r["E_e"] for r in liq_scan_54])
    cs_gh54 = CubicSpline(s_arr, Es54 / (Ts / HA_TO_K))
    F_liq_54 = float(T_au * (F_liq_hi_54 / T_hi_au + cs_gh54.integrate(0.0, s_arr[-1])))
    rng_e54 = np.random.default_rng(199)
    F54_mc = [T_au * ((F_liq_hi_54 + rng_e54.normal(0.0, F_ex_hi_54_e)) / T_hi_au + CubicSpline(s_arr, (Es54 + rng_e54.normal(0.0, Ees54)) / (Ts / HA_TO_K)).integrate(0.0, s_arr[-1])) for _ in range(500)]
    F_liq_54_e = float(np.std(F54_mc))
    dF_bcc_54 = F_liq_54 - F_bcc_54
    dF_bcc_54_e = float(np.hypot(F_liq_54_e, F_bcc_54_e))
    # 1/N thermodynamic-limit linear extrapolation from N=54 and N=128
    dF_inf = (128.0 * dF_bcc - 54.0 * dF_bcc_54) / (128.0 - 54.0)
    dF_inf_e = float(np.hypot(128.0 * dF_bcc_e, 54.0 * dF_bcc_54_e) / (128.0 - 54.0))

    print(f"  Liquid TI anchor (12000 K): F_id={ideal_boltz_F(T_hi):.6f} Ha, F_ex={F_ex_hi:.6f}+/-{F_ex_hi_e:.6f} Ha, F_liq(12000K)={F_liq_hi:.6f} Ha")
    print("  Liquid GH scan E(T): " + ", ".join(f"{int(r['T_K'])}K(P={r['P']}):{r['E_m']:.5f}" for r in liq_scan))
    print(f"  Liquid 5000 K TI cross-check: F_direct={F_liq_5k_dir:.6f}+/-{F_liq_5k_err:.6f} vs F_GH={F_liq_5k_gh:.6f} Ha (diff={(F_liq_5k_dir-F_liq_5k_gh)*1e3:+.3f} mHa)")
    print(f"  F_liquid(1000 K, N=128) = {F_liq_1000:.6f} +/- {F_liq_1000_e:.6f} Ha")
    print(f"  F_liquid - F_FCC (N=128/108) = {dF_fcc*1e3:+.3f} +/- {dF_fcc_e*1e3:.3f} mHa ({dF_fcc*HA_TO_K:+.1f} +/- {dF_fcc_e*HA_TO_K:.1f} K/atom)")
    print(f"  F_liquid - F_BCC (N=128)     = {dF_bcc*1e3:+.3f} +/- {dF_bcc_e*1e3:.3f} mHa ({dF_bcc*HA_TO_K:+.1f} +/- {dF_bcc_e*HA_TO_K:.1f} K/atom)")
    print(f"  Finite-size TI check (N=54): F_BCC={F_bcc_54:.6f}+/-{F_bcc_54_e:.6f}, F_LIQ={F_liq_54:.6f}+/-{F_liq_54_e:.6f} -> F_liq-F_BCC={dF_bcc_54*1e3:+.3f}+/-{dF_bcc_54_e*1e3:.3f} mHa ({dF_bcc_54*HA_TO_K:+.1f}+/-{dF_bcc_54_e*HA_TO_K:.1f} K/atom)")
    print(f"  1/N thermodynamic-limit extrapolation (N->inf): F_liq-F_BCC = {dF_inf*1e3:+.3f} +/- {dF_inf_e*1e3:.3f} mHa ({dF_inf*HA_TO_K:+.1f} +/- {dF_inf_e*HA_TO_K:.1f} K/atom)")
    print(f"  Melting scan (FCC heated): T=2000K S_max={sol_scan[0]['S_max']:.1f} (crystal) -> T=3200K S_max={sol_scan[1]['S_max']:.1f} (melted) -> T=5000K S_max={sol_scan[2]['S_max']:.1f}")
    print(f"  [Section 6 elapsed: {time.time() - t_s6:.1f} s on {n_workers} workers]")
    assert abs(F_liq_5k_dir - F_liq_5k_gh) < 1.8e-3
    assert dF_fcc > 0.8e-3 and dF_bcc > 0.8e-3 and dF_bcc_54 > 0.8e-3 and dF_inf > 0.8e-3
    assert sol_scan[0]["S_max"] > 25.0 and sol_scan[1]["S_max"] < 15.0

    # -------------------------------------------------------------------------
    # SECTION 7: FULL 2D (k, i*omega_n) MATSUBARA MIGDAL-ELIASHBERG (ZERO mu*!)
    # -------------------------------------------------------------------------
    t_s7 = time.time()
    print("\n[7] FULL 2D (k, i*omega_n) MATSUBARA MIGDAL-ELIASHBERG (ZERO mu* PARAMETER)")
    T_grid = np.array([125.0, 200.0, 325.0, 560.0, 1000.0])
    c_modes = ["ZERO", "STLS_Landau", "RPA", "KO_full"]

    # Collect all kernels to evaluate in parallel across the 4 Coulomb modes!
    wE = 7500.0 / HA_TO_K
    lam_bm = lambda nu: 0.65 * (wE ** 2) / (wE ** 2 + np.asarray(nu) ** 2)
    kernel_specs = [("zero_ph", "zero", None), ("bm_einst", "einst", (0.65, wE))]

    harm_meta = []
    for nm, scr, use_lda, lam_v, lam_e, wlog_v, w2_v, sL_v, wc2_v, hb_v in harm_raw:
        ep_lbl = "NL-LDA-Tmat" if use_lda else f"LR-{scr}"
        kname = f"HARM_{nm}_{ep_lbl}"
        kernel_specs.append((kname, "hist", (wc2_v, hb_v, True)))
        harm_meta.append((kname, nm, ep_lbl, lam_v, lam_e, wlog_v, wc2_v, hb_v))

    sscha_meta = []
    for struct in ["bcc", "fcc", "hcp"]:
        for ep_lbl, ep_fn in [("LR-STLS", None), ("NL-LDA-Tmat", Wep_nl_lda)]:
            kn = sscha_eliashberg_kernel(sscha_res[struct], diel_stls, Wep_func=ep_fn)
            kname = f"SSCHA_{struct.upper()}_{ep_lbl}"
            kernel_specs.append((kname, "hist", (kn["wc2"], kn["hb"], True)))
            sscha_meta.append((kname, struct.upper(), ep_lbl, kn["lam"], kn["w_log_K"], kn["wc2"], kn["hb"]))

    pimd_meta = []
    for ep_lbl, ep_fn in [("LR-STLS", None), ("NL-LDA-Tmat", Wep_nl_lda)]:
        for r in pimd_res + pimd_extra:
            _, lam_m, nu_t, Lc, p_tup = build_pimd_lam_fn(r, diel_stls, Wep_func=ep_fn)
            kname = f"PIMD_{r['label']}_{ep_lbl}"
            kernel_specs.append((kname, "pimd", p_tup))
            f_idx = min(8, len(lam_m) - 2)
            pimd_meta.append((kname, r["label"], ep_lbl, float(lam_m[0]), float(lam_m[1]), float(lam_m[f_idx] * nu_t[f_idx] ** 2 / Lc), f_idx))

    # Also include stress-test kernels for HCP LR-STLS and HCP NL-LDA-Tmat!
    hcp_stls_item = [m for m in harm_meta if m[1] == "HCP" and m[2] == "LR-STLS"][0]
    hcp_lda_item = [m for m in harm_meta if m[1] == "HCP" and m[2] == "NL-LDA-Tmat"][0]
    kernel_specs.append(("STRESS_HCP_STLS", "stress", (hcp_stls_item[6], hcp_stls_item[7])))
    kernel_specs.append(("STRESS_HCP_LDA", "stress", (hcp_lda_item[6], hcp_lda_item[7])))

    with Pool(processes=min(4, n_workers)) as pool:
        el_out = pool.map(_worker_eliashberg_cm, [(cm, T_grid, kernel_specs) for cm in c_modes])
    el_by_cm = {cm: res for cm, _, res in el_out}
    Ze_by_cm = {cm: ze for cm, ze, _ in el_out}

    # 7A. Benchmark vs exact 1D FS at mu=0 + pure Coulomb plasmonic check + UV convergence check!
    rho_2d_0 = el_by_cm["ZERO"]["bm_einst"][0]
    idx1 = np.arange(200)
    lm1 = lam_bm(2.0 * np.arange(401) * np.pi * T_au)
    d1 = (2 * idx1 + 1) + 2.0 * (np.cumsum(lm1)[:200] - lm1[0])
    M1 = lm1[np.abs(idx1[:, None] - idx1[None, :])] + lm1[idx1[:, None] + idx1[None, :] + 1]
    np.fill_diagonal(M1, lm1[2 * idx1 + 1])
    rho_1d_0 = float(eigh(((1.0 / np.sqrt(d1))[:, None] * M1) * (1.0 / np.sqrt(d1))[None, :], eigvals_only=True, subset_by_index=[199, 199])[0])
    print(f"  2D vs 1D benchmark (mu=0): rho_2D={rho_2d_0:.6f}, rho_1D={rho_1d_0:.6f} (diff={rho_2d_0-rho_1d_0:+.2e})")
    assert abs(rho_2d_0 - rho_1d_0) < 5e-4

    rho_pl = {cm: el_by_cm[cm]["zero_ph"][0] for cm in ["STLS_Landau", "RPA", "KO_full"]}
    print(f"  Pure Coulomb (no phonons) at 1000 K: Ze(kF,w0)={Ze_by_cm['RPA']:.5f}, rho_plasmon=[STLS_L={rho_pl['STLS_Landau']:.4f}, RPA={rho_pl['RPA']:.4f}, KO={rho_pl['KO_full']:.4f}]")
    assert all(v < 0.20 for v in rho_pl.values())

    uv_lo = Eliashberg2DCache(1000.0, sp, stls, "RPA", True, k_max_fac=6.0, w_max_EF=25.0).solve_rho(lam_bm)
    uv_mid = el_by_cm["RPA"]["bm_einst"][0]
    uv_hi = Eliashberg2DCache(1000.0, sp, stls, "RPA", True, k_max_fac=14.0, w_max_EF=120.0).solve_rho(lam_bm)
    print(f"  UV convergence check (RPA): (6k_F,25E_F)={uv_lo:.6f} -> (10k_F,50E_F)={uv_mid:.6f} -> (14k_F,120E_F)={uv_hi:.6f}")
    assert abs(uv_hi - uv_lo) < 5e-3

    # 7B. Harmonic HCP & FCC
    print("\n  --- Tier 1: Harmonic Crystals (HCP & FCC) ---")
    for kname, nm, ep_lbl, lam_v, lam_e, wlog_v, _, _ in harm_meta:
        out = {cm: el_by_cm[cm][kname] for cm in c_modes}
        for cm in c_modes:
            r1k, Tc = out[cm]
            if cm != "ZERO":
                assert r1k < 0.60 and Tc < 450.0
            else:
                assert r1k < 0.75
        print(f"    {nm} ({ep_lbl:<11s}) lam={lam_v:.4f}+/-{lam_e:.4f}, w_log={wlog_v:.0f}K | rho(1000K): [ZERO={out['ZERO'][0]:.4f}, STLS_L={out['STLS_Landau'][0]:.4f}, RPA={out['RPA'][0]:.4f}, KO={out['KO_full'][0]:.4f}] | T_c: [ZERO={out['ZERO'][1]:.0f}K, STLS_L={out['STLS_Landau'][1]:.0f}K, RPA={out['RPA'][1]:.0f}K, KO={out['KO_full'][1]:.0f}K]")

    # 7C. Anharmonic SSCHA BCC, FCC, HCP
    print("\n  --- Tier 2: Anharmonic SSCHA Crystals (BCC, FCC, HCP) ---")
    for kname, st_lbl, ep_lbl, lam_v, wlog_v, _, _ in sscha_meta:
        out = {cm: el_by_cm[cm][kname] for cm in c_modes}
        for cm in c_modes:
            assert out[cm][0] < (0.72 if cm == "ZERO" else 0.56)
        print(f"    SSCHA-{st_lbl} ({ep_lbl:<11s}) lam={lam_v:.4f}, w_log={wlog_v:.0f}K | rho(1000K): [ZERO={out['ZERO'][0]:.4f}, STLS_L={out['STLS_Landau'][0]:.4f}, RPA={out['RPA'][0]:.4f}, KO={out['KO_full'][0]:.4f}] | T_c: [ZERO={out['ZERO'][1]:.0f}K, STLS_L={out['STLS_Landau'][1]:.0f}K, RPA={out['RPA'][1]:.0f}K, KO={out['KO_full'][1]:.0f}K]")

    # 7D. Direct PIMD Imaginary-Time chi_pp(K, i*nu_m) (incl. P=48 LIQUID & N=54 finite-size checks!)
    print("\n  --- Tier 3: Direct PIMD chi_pp(K, i*nu_m) at T=1000 K (BCC, FCC, HCP, LIQUID + P=48 & N=54 checks) ---")
    for ep_lbl in ["LR-STLS", "NL-LDA-Tmat"]:
        rhos_rpa_main = {}
        rhos_rpa_all_lbl = {}
        for kname, r_lbl, ep_l, l0, l1, frat, f_idx in pimd_meta:
            if ep_l != ep_lbl:
                continue
            rs = {cm: el_by_cm[cm][kname][0] for cm in c_modes}
            rhos_rpa_all_lbl[r_lbl] = rs
            if r_lbl in ("BCC", "FCC", "HCP", "LIQUID"):
                rhos_rpa_main[r_lbl] = rs["RPA"]
            print(f"    PIMD-{r_lbl:<7s} ({ep_lbl:<11s}) lam(0)={l0:.4f}, lam(nu1)={l1:.4f}, f_sum(m={f_idx})={frat:.3f} | rho(1000K): [ZERO={rs['ZERO']:.4f}, STLS_L={rs['STLS_Landau']:.4f}, RPA={rs['RPA']:.4f}, KO={rs['KO_full']:.4f}]")
            assert rs["ZERO"] < 0.70 and rs["STLS_Landau"] < 0.55 and rs["RPA"] < 0.53 and rs["KO_full"] < 0.50
        vals_main = list(rhos_rpa_main.values())
        spread = (max(vals_main) - min(vals_main)) / np.mean(vals_main)
        sp_p48 = abs(rhos_rpa_all_lbl["FCC_P48"]["RPA"] - rhos_rpa_all_lbl["LIQ_P48"]["RPA"]) / (0.5 * (rhos_rpa_all_lbl["FCC_P48"]["RPA"] + rhos_rpa_all_lbl["LIQ_P48"]["RPA"]))
        sp_n54 = abs(rhos_rpa_all_lbl["BCC_N54"]["RPA"] - rhos_rpa_all_lbl["LIQ_N54"]["RPA"]) / (0.5 * (rhos_rpa_all_lbl["BCC_N54"]["RPA"] + rhos_rpa_all_lbl["LIQ_N54"]["RPA"]))
        d_liq_p48 = rhos_rpa_all_lbl["LIQ_P48"]["RPA"] - rhos_rpa_all_lbl["LIQUID"]["RPA"]
        d_bcc_n54 = rhos_rpa_all_lbl["BCC_N54"]["RPA"] - rhos_rpa_all_lbl["BCC"]["RPA"]
        d_liq_n54 = rhos_rpa_all_lbl["LIQ_N54"]["RPA"] - rhos_rpa_all_lbl["LIQUID"]["RPA"]
        print(f"    --> Phase universality spread BCC/FCC/HCP/LIQUID ({ep_lbl}): {spread*100:.2f}% | P=48 FCC-vs-LIQ spread: {sp_p48*100:.2f}% (LIQ P24->48: {d_liq_p48:+.4f}) | N=54 BCC-vs-LIQ spread: {sp_n54*100:.2f}% (N54-N128: BCC {d_bcc_n54:+.4f}, LIQ {d_liq_n54:+.4f})")
        assert spread < 0.03 and sp_p48 < 0.03 and sp_n54 < 0.04

    # 7E. Equivalent Phenomenological mu* Extraction via 1D Matsubara Eliashberg Inversion at T_c
    print("\n  --- Section 7E: Equivalent Phenomenological mu* (1D Matsubara Inversion at T_c) ---")
    mu_star_specs = [
        ("Harm. HCP LR-STLS",   "HARM_HCP_LR-STLS",   hcp_stls_item[3], hcp_stls_item[5], hcp_stls_item[6], hcp_stls_item[7]),
        ("Harm. HCP NL-LDA-T",  "HARM_HCP_NL-LDA-Tmat", hcp_lda_item[3], hcp_lda_item[5], hcp_lda_item[6], hcp_lda_item[7]),
    ]
    fcc_stls_item = [m for m in harm_meta if m[1] == "FCC" and m[2] == "LR-STLS"][0]
    fcc_lda_item = [m for m in harm_meta if m[1] == "FCC" and m[2] == "NL-LDA-Tmat"][0]
    mu_star_specs.append(("Harm. FCC LR-STLS",  "HARM_FCC_LR-STLS",    fcc_stls_item[3], fcc_stls_item[5], fcc_stls_item[6], fcc_stls_item[7]))
    mu_star_specs.append(("Harm. FCC NL-LDA-T", "HARM_FCC_NL-LDA-Tmat", fcc_lda_item[3], fcc_lda_item[5], fcc_lda_item[6], fcc_lda_item[7]))
    for kname, st_lbl, ep_lbl, lam_v, wlog_v, wc2_v, hb_v in sscha_meta:
        mu_star_specs.append((f"SSCHA {st_lbl} {ep_lbl[:7]}", kname, lam_v, wlog_v, wc2_v, hb_v))

    for lbl_ms, kname, lam_v, wlog_v, wc2_v, hb_v in mu_star_specs:
        fn_ms = lambda nu, w2=wc2_v, h=hb_v: np.sum(h[None, :] / (w2[None, :] + np.asarray(nu, dtype=float).ravel()[:, None] ** 2), axis=1).reshape(np.asarray(nu, dtype=float).shape)
        ms10, ms10_ext, ms5, ms20, ms_ad = {}, {}, {}, {}, {}
        for cm in c_modes:
            Tc_v = el_by_cm[cm][kname][1]
            ms10[cm] = invert_mu_star_1d(Tc_v, fn_ms, 1.0, 10.0 * wlog_v, w_mat_K=10.0 * wlog_v)
            ms10_ext[cm] = invert_mu_star_1d(Tc_v, fn_ms, 1.0, 10.0 * wlog_v, w_mat_K=30.0 * wlog_v)
            if cm != "ZERO":
                ms5[cm] = invert_mu_star_1d(Tc_v, fn_ms, 1.0, 5.0 * wlog_v, w_mat_K=5.0 * wlog_v)
                ms20[cm] = invert_mu_star_1d(Tc_v, fn_ms, 1.0, 20.0 * wlog_v, w_mat_K=20.0 * wlog_v)
                ms_ad[cm] = (lam_v - 1.04 * (1.0 + lam_v) / np.log(wlog_v / (1.2 * Tc_v))) / (1.0 + 0.62 * lam_v)
        print(f"    {lbl_ms:<20s} | mu*(10*wlog): [ZERO={ms10['ZERO']:+.4f}, STLS_L={ms10['STLS_Landau']:.4f}, RPA={ms10['RPA']:.4f}, KO={ms10['KO_full']:.4f}] | ext(30wlog) RPA={ms10_ext['RPA']:.4f} | (5wlog/20wlog) RPA={ms5['RPA']:.4f}/{ms20['RPA']:.4f} | AD RPA={ms_ad['RPA']:.4f}")
        assert abs(ms10["ZERO"]) < 2e-3
        assert abs(ms10["RPA"] - ms10_ext["RPA"]) < 5e-4
        assert 0.065 < ms10["STLS_Landau"] < ms10["RPA"] < ms10["KO_full"] < 0.135

    # High-frequency Morel-Anderson RG consistency & 1000 K conservatism check on Harm. FCC LR-STLS
    fn_fcc_s = lambda nu, w2=fcc_stls_item[6], h=fcc_stls_item[7]: np.sum(h[None, :] / (w2[None, :] + np.asarray(nu, dtype=float).ravel()[:, None] ** 2), axis=1).reshape(np.asarray(nu, dtype=float).shape)
    Tc_fcc_rpa = el_by_cm["RPA"]["HARM_FCC_LR-STLS"][1]
    wlog_fcc_s = fcc_stls_item[5]
    ms40_r = invert_mu_star_1d(Tc_fcc_rpa, fn_fcc_s, 1.0, 40.0 * wlog_fcc_s, w_mat_K=100.0 * wlog_fcc_s)
    ms80_r = invert_mu_star_1d(Tc_fcc_rpa, fn_fcc_s, 1.0, 80.0 * wlog_fcc_s, w_mat_K=100.0 * wlog_fcc_s)
    rg_diff = (1.0 / ms80_r - 1.0 / ms40_r)
    ms10_fcc_r = invert_mu_star_1d(Tc_fcc_rpa, fn_fcc_s, 1.0, 10.0 * wlog_fcc_s, w_mat_K=10.0 * wlog_fcc_s)
    rho1d_1k_r, _, _ = solve_1d_eliashberg_rho(1000.0, fn_fcc_s, ms10_fcc_r, 10.0 * wlog_fcc_s, w_mat_K=10.0 * wlog_fcc_s)
    rho2d_1k_r = el_by_cm["RPA"]["HARM_FCC_LR-STLS"][0]
    print(f"    Morel-Anderson RG check (FCC RPA): 1/mu*(80wlog)-1/mu*(40wlog) = {rg_diff:+.4f} vs -ln(2) = {-np.log(2.0):+.4f}")
    print(f"    1000 K conservatism check (FCC RPA, T_c-matched mu*={ms10_fcc_r:.4f}): rho_1D(1000 K)={rho1d_1k_r:.4f} vs rho_2D(1000 K)={rho2d_1k_r:.4f} (2D retains dynamic plasmonic pairing)")
    assert abs(rg_diff + np.log(2.0)) < 0.02 and rho1d_1k_r < rho2d_1k_r
    print(f"  [Section 7 elapsed: {time.time() - t_s7:.1f} s]")

    # -------------------------------------------------------------------------
    # SECTION 8: ALTERNATIVE CHANNELS, PROTON PAIRING, SUSCEPTIBILITY & MARGIN
    # -------------------------------------------------------------------------
    print("\n[8] ALTERNATIVE CHANNELS, PROTON PAIRING, SUSCEPTIBILITY & STRESS-TEST MARGIN")
    # 8A. Higher angular momentum l=1,2,3 electronic KO & phonon partial-wave projections + FS anisotropy
    xi_m, wi_m = np.polynomial.legendre.leggauss(48)
    xm = 0.5 * (xi_m + 1.0); wxm = 0.5 * wi_m
    qm = 2.0 * k_F * xm; vm = 4.0 * np.pi / qm ** 2
    Gs = stls["G_func"](qm); Gm = 0.5 * Gs
    Pi0m = (k_F / np.pi ** 2) * lindhard_imag(xm, 0.0)
    chip = -Pi0m / (1.0 + vm * (1.0 - Gs) * Pi0m)
    chim = -Pi0m / (1.0 - vm * Gm * Pi0m)
    Ws = vm + (vm * (1.0 - Gs)) ** 2 * chip - 3.0 * (vm * Gm) ** 2 * chim
    Wt = vm + (vm * (1.0 - Gs)) ** 2 * chip + 1.0 * (vm * Gm) ** 2 * chim
    for l_ang, Wch, lbl in [(0, Ws, "singlet"), (1, Wt, "triplet"), (2, Ws, "singlet"), (3, Wt, "triplet")]:
        mu_l = float(sp["nu0"] * np.sum(wxm * 2.0 * xm * eval_legendre(l_ang, 1.0 - 2.0 * xm ** 2) * Wch))
        print(f"  KO_full electronic l={l_ang} ({lbl}): mu_l(0) = {mu_l:+.6f}")
        assert mu_l > 0.0

    # Phonon partial-wave projections l=0,1,2,3 on FCC (STLS)
    rng_pw = np.random.default_rng(42)
    Npw_mc = 6000
    def _rsph(N_):
        z_ = rng_pw.uniform(-1.0, 1.0, N_); ph_ = rng_pw.uniform(0.0, 2.0 * np.pi, N_); r_ = np.sqrt(1.0 - z_ ** 2)
        return np.stack([r_ * np.cos(ph_), r_ * np.sin(ph_), z_], axis=1)
    u1, u2 = _rsph(Npw_mc), _rsph(Npw_mc)
    cth = np.sum(u1 * u2, axis=1)
    Kv_p = k_F * (u2 - u1); Kn_p = np.linalg.norm(Kv_p, axis=1)
    qf_p = ((Kv_p @ lat1.B_inv) - np.round(Kv_p @ lat1.B_inv)) @ B1
    Wep_p = diel_stls.W_ep_static(Kn_p)
    nu1_au = 2.0 * np.pi * T_au
    l0_arr, l1_arr = np.empty(Npw_mc), np.empty(Npw_mc)
    for i in range(Npw_mc):
        ev, vc = np.linalg.eigh(lat1.dynmat(qf_p[i], True))
        wt = (sp["nu0"] * sp["n_au"] / sp["m_p"]) * (Wep_p[i] ** 2) * (np.abs(Kv_p[i] @ vc) ** 2)
        l0_arr[i] = np.sum(wt / ev)
        l1_arr[i] = np.sum(wt / (ev + nu1_au ** 2))
    lam_nu1_0 = float(np.mean(l1_arr))
    for l_ang in [0, 1, 2, 3]:
        Pl = eval_legendre(l_ang, cth)
        lv0, lv1 = float(np.mean(Pl * l0_arr)), float(np.mean(Pl * l1_arr))
        print(f"  Phonon FCC (STLS) l={l_ang}: lambda_l(0)={lv0:+.4f}, lambda_l(nu1)={lv1:+.4f} (ratio {lv1/lam_nu1_0:+.4f})")
        if l_ang >= 1:
            assert abs(lv1 / lam_nu1_0) < 0.10

    # Fermi-surface anisotropy <a^2> = Var(lambda(k_hat)) / <lambda>^2 on FCC
    kp_a = _rsph(160)
    lk_0, lk_1 = np.empty(32), np.empty(32)
    for j_d in range(32):
        Kv_a = k_F * (kp_a - dirs[j_d * 3][None, :]); Kn_a = np.linalg.norm(Kv_a, axis=1)
        m_a = Kn_a > 1e-6; Kv_a, Kn_a = Kv_a[m_a], Kn_a[m_a]
        qf_a = ((Kv_a @ lat1.B_inv) - np.round(Kv_a @ lat1.B_inv)) @ B1
        Wa = diel_stls.W_ep_static(Kn_a)
        s0, s1 = 0.0, 0.0
        for jj in range(len(Kn_a)):
            ev, vc = np.linalg.eigh(lat1.dynmat(qf_a[jj], True))
            wt = (sp["nu0"] * sp["n_au"] / sp["m_p"]) * (Wa[jj] ** 2) * (np.abs(Kv_a[jj] @ vc) ** 2)
            s0 += np.sum(wt / ev); s1 += np.sum(wt / (ev + nu1_au ** 2))
        lk_0[j_d] = s0 / len(Kn_a); lk_1[j_d] = s1 / len(Kn_a)
    a2_0 = float(np.var(lk_0) / np.mean(lk_0) ** 2)
    a2_1 = float(np.var(lk_1) / np.mean(lk_1) ** 2)
    print(f"  FS pairing anisotropy (FCC, STLS): <a^2>(0)={a2_0:.6f}, <a^2>(nu1)={a2_1:.6f}")
    assert a2_1 < 2e-3

    # 8B. Proton ideal Fermi chemical potential, strictly repulsive v_eff^pp(q), & Bargmann bound
    eta_p = brentq(lambda et: (2.0 / Lambda_p_au ** 3) * (2.0 / np.sqrt(np.pi)) * quad(lambda t: np.sqrt(t) / (np.exp(np.clip(t - et, -500, 500)) + 1.0), 0.0, 100.0)[0] - sp["n_au"], -5.0, 5.0)
    I32, _ = quad(lambda t: (t ** 1.5) / (np.exp(np.clip(t - eta_p, -500, 500)) + 1.0), 0.0, 100.0)
    F_id_F = eta_p * T_au - (2.0 / 3.0) * (2.0 / Lambda_p_au ** 3) * T_au * (2.0 / np.sqrt(np.pi)) * I32 / sp["n_au"]
    dF_ex_p = F_id_F - T_au * (np.log(sp["n_au"] * Lambda_p_au ** 3 / 2.0) - 1.0)
    q_scan = np.geomspace(1e-3, 30.0, 1000)
    vmin_pp = float(np.min(diel_stls.v_eff_pp(q_scan)))

    # Real-space v_eff^pp(r) minimum & Bargmann bound
    kap_b = 4.0
    C6_b = -64.0 * np.pi ** 2 * sp["n_au"]
    C8_b = -(256.0 / 5.0) * np.pi ** 2 * (k_F ** 2) * sp["n_au"] + 3.0 * (kap_b ** 2) * C6_b
    k_p = np.concatenate([0.5 * (b - a) * np.polynomial.legendre.leggauss(32)[0] + 0.5 * (b + a) for a, b in zip([0, 0.5*k_F, 1.8*k_F, 2.0*k_F, 2.2*k_F, 5.0*k_F, 15.0*k_F][:-1], [0, 0.5*k_F, 1.8*k_F, 2.0*k_F, 2.2*k_F, 5.0*k_F, 15.0*k_F][1:])])
    wk_p = np.concatenate([0.5 * (b - a) * np.polynomial.legendre.leggauss(32)[1] for a, b in zip([0, 0.5*k_F, 1.8*k_F, 2.0*k_F, 2.2*k_F, 5.0*k_F, 15.0*k_F][:-1], [0, 0.5*k_F, 1.8*k_F, 2.0*k_F, 2.2*k_F, 5.0*k_F, 15.0*k_F][1:])])
    vrem_b = diel_stls.v_el_static(k_p) - (C6_b / (k_p ** 2 + kap_b ** 2) ** 3 + C8_b / (k_p ** 2 + kap_b ** 2) ** 4)
    r_b = np.linspace(0.05, 10.0, 2000)
    ub = kap_b * r_b; eub = np.exp(-ub)
    vr_b = 1.0 / r_b + C6_b * (1.0 + ub) * eub / (32.0 * np.pi * kap_b ** 3) + C8_b * (3.0 + 3.0 * ub + ub ** 2) * eub / (192.0 * np.pi * kap_b ** 5) + (np.sin(r_b[:, None] * k_p[None, :]) @ (wk_p * k_p * vrem_b)) / (2.0 * np.pi ** 2 * r_b)
    bargmann = float(sp["m_p"] * np.trapezoid(r_b * np.maximum(-vr_b, 0.0), r_b))
    d_nn_fcc = (4.0 * sp["V_atom"]) ** (1.0 / 3.0) / np.sqrt(2.0)
    S_ex = 0.5 * sp["m_p"] * (d_nn_fcc ** 2) * T_au
    print(f"  Proton pairing: mu_p={eta_p*1000.0:+.2f} K (<0), dF_ex^ideal=+{dF_ex_p*1e3:.3f} mHa (+{dF_ex_p*HA_TO_K:.1f} K), min v_eff^pp(q)={vmin_pp:+.4e} (>0), min v_eff^pp(r)={np.min(vr_b)*HA_TO_K:+.2f} K, Bargmann I_B={bargmann:.4f} (<1), exp(-S_ex)={np.exp(-S_ex):.4e}")
    assert eta_p < 0.0 and vmin_pp > 0.0 and bargmann < 1.0

    # 8C. Normal-state magnetic susceptibility & stress-test enhancement factor to reach T_c = 1000 K
    mu_B = C.physical_constants["Bohr magneton"][0]
    chi_P = C.mu_0 * (mu_B ** 2) * (C.m_e * (k_F / A_B) / (np.pi ** 2 * C.hbar ** 2))
    chi_tot = chi_P / (1.0 - 4.0 * 0.25 / (np.pi * k_F)) - chi_P / 3.0
    print(f"  Normal-state magnetic susceptibility (SI): chi_P={chi_P:+.3e}, chi_L={-chi_P/3:+.3e}, chi_tot(Stoner)={chi_tot:+.3e} (vs Meissner -1.0)")
    assert abs(chi_tot) < 1e-4

    for lbl, kname, lam_base in [("HCP LR-STLS", "STRESS_HCP_STLS", hcp_stls_item[3]), ("HCP NL-LDA-Tmat", "STRESS_HCP_LDA", hcp_lda_item[3])]:
        for cm in ["RPA", "STLS_Landau"]:
            f_req = el_by_cm[cm][kname][0]
            print(f"  Stress test [{lbl:15s}, {cm:11s}]: requires {f_req:.3f}x enhancement of alpha^2F (lambda -> {f_req*lam_base:.3f}) to reach T_c = 1000 K")
            assert f_req > 1.8

    elapsed = time.time() - t_global
    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED! Total verification runtime: {elapsed:.1f} s (< 300 s limit).")
    print("=" * 84)
    assert elapsed < 300.0


if __name__ == "__main__":
    main()
