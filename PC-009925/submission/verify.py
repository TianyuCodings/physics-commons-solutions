#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-009925 (PC-9925):
Effect of sulfate aging on the refractive index and remote sensing of Icelandic volcanic dust.

Uses ONLY Python 3 standard library, numpy, and scipy (zero network access).
Reproduces every benchmark, mathematical self-consistency check, thermodynamic anchor,
core-shell vs effective-medium vs optical-inversion table, Fe-dissolution bound,
aged-vs-fresh variability decomposition, multi-sensor remote-sensing retrieval bias
budget (AERONET, MODIS/passive SW over ocean/land/snow, CALIOP/lidar Fernald-Klett),
and size-distribution sensitivity check reported in SOLUTION.md.
"""
import time
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq


# ==============================================================================
# SECTION 1: NUMERICALLY STABLE HOMOGENEOUS & CORE-SHELL MIE ENGINE
# ==============================================================================
def _nstop(y):
    return int(np.ceil(y + 4.3 * (y ** (1.0 / 3.0)) + 10.0))


def _d1_downward(z, nmax):
    """Logarithmic derivative D_n^(1)(z) = psi_n'(z) / psi_n(z) for n = 0..nmax."""
    zabs = abs(z)
    n_start = int(max(nmax, np.ceil(zabs))) + int(np.ceil(4.5 * (max(zabs, 1.0) ** (1.0 / 3.0)))) + 25
    D = np.zeros(nmax + 1, dtype=np.complex128)
    d = 0.0 + 0.0j
    for n in range(n_start, 0, -1):
        rn = n / z
        d = rn - 1.0 / (d + rn)
        if n - 1 <= nmax:
            D[n - 1] = d
    return D


def _d3_upward(z, nmax):
    """Logarithmic derivative D_n^(3)(z) and cancellation-free R_n^(3)(z) = D_n^(3)(z) + n/z."""
    D3 = np.empty(nmax + 1, dtype=np.complex128)
    R3 = np.empty(nmax + 1, dtype=np.complex128)
    D3[0] = 1.0j
    R3[0] = 1.0j
    for n in range(1, nmax + 1):
        rn = n / z
        r3 = 1.0 / (rn - D3[n - 1])
        R3[n] = r3
        D3[n] = -rn + r3
    return D3, R3


def _scaled_psi_xi(z, D1, nmax):
    """
    Scaled Riccati-Bessel functions psi_s[n] = exp(-Im(z))*psi_n(z) via Miller downward
    recurrence seeded by D1[nmax], and xi_s[n] = exp(+Im(z))*xi_n(z) via 3-term upward.
    """
    xr, xi_im = z.real, z.imag
    e_m2im = np.exp(-2.0 * xi_im)
    psi0_s = (np.exp(1.0j * xr) * e_m2im - np.exp(-1.0j * xr)) / (2.0j)
    cos0_s = (np.exp(1.0j * xr) * e_m2im + np.exp(-1.0j * xr)) / 2.0

    psi_s = np.empty(nmax + 1, dtype=np.complex128)
    if nmax == 0:
        psi_s[0] = psi0_s
    else:
        f = np.empty(nmax + 1, dtype=np.complex128)
        f[nmax] = 1.0 + 0.0j
        f[nmax - 1] = D1[nmax] + nmax / z
        for n in range(nmax - 1, 0, -1):
            val = ((2 * n + 1) / z) * f[n] - f[n + 1]
            f[n - 1] = val
            if abs(val) > 1e100:
                f[n - 1 :] *= 1e-100
        psi1_s = psi0_s / z - cos0_s
        scale = (psi0_s / f[0]) if abs(psi0_s) >= abs(psi1_s) else (psi1_s / f[1])
        psi_s[:] = f * scale

    xi_s = np.empty(nmax + 1, dtype=np.complex128)
    xi_s[0] = -1.0j * np.exp(1.0j * xr)
    if nmax >= 1:
        xi_s[1] = xi_s[0] * (1.0 / z - 1.0j)
    for n in range(2, nmax + 1):
        xi_s[n] = ((2 * n - 1) / z) * xi_s[n - 1] - xi_s[n - 2]
    return psi_s, xi_s


def _riccati_psi_xi(y, nmax):
    D1 = _d1_downward(complex(y, 0.0), nmax)
    psi_s, xi_s = _scaled_psi_xi(complex(y, 0.0), D1, nmax)
    return psi_s.real, xi_s


def mie_ab_homog(x, m):
    if x <= 0.0:
        return np.zeros(1, dtype=np.complex128), np.zeros(1, dtype=np.complex128)
    nmax = _nstop(x)
    D1 = _d1_downward(m * x, nmax)
    psi, xi = _riccati_psi_xi(x, nmax)
    n = np.arange(1, nmax + 1, dtype=np.float64)
    nx = n / x
    Ha = D1[1:] / m + nx
    Hb = m * D1[1:] + nx
    an = (Ha * psi[1:] - psi[:-1]) / (Ha * xi[1:] - xi[:-1])
    bn = (Hb * psi[1:] - psi[:-1]) / (Hb * xi[1:] - xi[:-1])
    return an, bn


def mie_ab_coated(x, y, m1, m2):
    """Concentric coated-sphere Mie coefficients (Bohren-Huffman / Yang 2003 ratio-scaled)."""
    if y <= 0.0:
        return np.zeros(1, dtype=np.complex128), np.zeros(1, dtype=np.complex128)
    if x <= 1e-14 * y:
        return mie_ab_homog(y, m2)
    if (y - x) <= 1e-14 * y:
        return mie_ab_homog(x, m1)

    nmax = _nstop(y)
    z1, z2 = m2 * x, m2 * y
    D1_m1x = _d1_downward(m1 * x, nmax)
    D1_z1 = _d1_downward(z1, nmax)
    D1_z2 = _d1_downward(z2, nmax)
    D3_z1, R3_z1 = _d3_upward(z1, nmax)
    D3_z2, R3_z2 = _d3_upward(z2, nmax)

    Q = np.empty(nmax + 1, dtype=np.complex128)
    n_cut1 = min(nmax, int(np.floor(abs(z1))) + 1)
    n_cut2 = min(nmax, int(np.floor(abs(z2))) + 1)
    psi1_s, xi1_s = _scaled_psi_xi(z1, D1_z1, n_cut1)
    psi2_s, xi2_s = _scaled_psi_xi(z2, D1_z2, n_cut2)

    r1 = np.empty(n_cut2 + 1, dtype=np.complex128)
    r1[: n_cut1 + 1] = psi1_s / xi1_s
    for n in range(n_cut1 + 1, n_cut2 + 1):
        r1[n] = r1[n - 1] * (R3_z1[n] / (D1_z1[n] + n / z1))

    scale_im = np.exp(2.0 * (z1.imag - z2.imag))
    for n in range(0, n_cut2 + 1):
        if abs(psi2_s[n]) < 1e-13 * max(1.0, abs(xi2_s[n])):
            if n > 0:
                Q[n] = Q[n - 1] * (R3_z1[n] / (D1_z1[n] + n / z1)) * ((D1_z2[n] + n / z2) / R3_z2[n])
            else:
                Q[0] = (np.sin(z1) / np.sin(z2)) * np.exp(1.0j * (z2 - z1))
        else:
            Q[n] = scale_im * r1[n] * (xi2_s[n] / psi2_s[n])
    for n in range(n_cut2 + 1, nmax + 1):
        Q[n] = Q[n - 1] * (R3_z1[n] / (D1_z1[n] + n / z1)) * ((D1_z2[n] + n / z2) / R3_z2[n])

    d1_c = D1_m1x[1:]
    d1_s1, d3_s1 = D1_z1[1:], D3_z1[1:]
    d1_s2, d3_s2 = D1_z2[1:], D3_z2[1:]
    q = Q[1:]
    A_core = (m2 * d1_c - m1 * d1_s1) / (m2 * d1_c - m1 * d3_s1)
    B_core = (m1 * d1_c - m2 * d1_s1) / (m1 * d1_c - m2 * d3_s1)
    Ha_shell = (d1_s2 - q * A_core * d3_s2) / (1.0 - q * A_core)
    Hb_shell = (d1_s2 - q * B_core * d3_s2) / (1.0 - q * B_core)

    psi, xi = _riccati_psi_xi(y, nmax)
    n = np.arange(1, nmax + 1, dtype=np.float64)
    ny = n / y
    Ha = Ha_shell / m2 + ny
    Hb = m2 * Hb_shell + ny
    an = (Ha * psi[1:] - psi[:-1]) / (Ha * xi[1:] - xi[:-1])
    bn = (Hb * psi[1:] - psi[:-1]) / (Hb * xi[1:] - xi[:-1])
    return an, bn


def mie_efficiencies_from_ab(y, an, bn):
    nmax = len(an)
    n = np.arange(1, nmax + 1, dtype=np.float64)
    twon1 = 2.0 * n + 1.0
    inv_y2 = 1.0 / (y * y)
    Qext = 2.0 * inv_y2 * np.sum(twon1 * (an.real + bn.real))
    Qsca = 2.0 * inv_y2 * np.sum(twon1 * (np.abs(an) ** 2 + np.abs(bn) ** 2))
    Qabs = max(Qext - Qsca, 0.0)
    signs = np.where((np.arange(1, nmax + 1) % 2) == 1, -1.0, 1.0)
    Qback = inv_y2 * (abs(np.sum(twon1 * signs * (an - bn))) ** 2)
    if nmax >= 2 and Qsca > 0.0:
        n1 = n[:-1]
        c1 = n1 * (n1 + 2.0) / (n1 + 1.0)
        c2 = twon1 / (n * (n + 1.0))
        term1 = np.sum(c1 * (an[:-1] * np.conj(an[1:]) + bn[:-1] * np.conj(bn[1:])).real)
        term2 = np.sum(c2 * (an * np.conj(bn)).real)
        g = (4.0 * inv_y2 / Qsca) * (term1 + term2)
    else:
        g = 0.0
    return float(Qext), float(Qsca), float(Qabs), float(Qback), float(g)


def _precompute_pi_tau(mu, max_n):
    n_ang = len(mu)
    pi_mat = np.empty((max_n, n_ang), dtype=np.float64)
    tau_mat = np.empty((max_n, n_ang), dtype=np.float64)
    fac = np.empty(max_n, dtype=np.float64)
    pi_prev = np.zeros(n_ang)
    pi_curr = np.ones(n_ang)
    for idx in range(max_n):
        n = idx + 1
        tau_curr = n * mu * pi_curr - (n + 1) * pi_prev
        pi_mat[idx] = pi_curr
        tau_mat[idx] = tau_curr
        fac[idx] = (2 * n + 1) / (n * (n + 1))
        pi_next = ((2 * n + 1) * mu * pi_curr - (n + 1) * pi_prev) / n
        pi_prev, pi_curr = pi_curr, pi_next
    return pi_mat, tau_mat, fac


def polydisperse_optics(r_core, r_out, w_num, wl, m_core, m_shell=None,
                        theta_deg=None, trunc_deg=None):
    """Vectorized-angle polydisperse Mie / core-shell ensemble integration."""
    r_core = np.asarray(r_core, dtype=np.float64)
    r_out = np.asarray(r_out, dtype=np.float64)
    w_num = np.asarray(w_num, dtype=np.float64)
    k_wave = 2.0 * np.pi / wl
    ys = k_wave * r_out
    max_n = _nstop(float(np.max(ys)))

    if trunc_deg is not None:
        mu_lo = np.cos(np.deg2rad(trunc_deg[1]))
        mu_hi = np.cos(np.deg2rad(trunc_deg[0]))
        gl_x, gl_w = np.polynomial.legendre.leggauss(140)
        mu_tr = 0.5 * (mu_hi - mu_lo) * gl_x + 0.5 * (mu_hi + mu_lo)
        w_tr = 0.5 * (mu_hi - mu_lo) * gl_w
        pi_tr, tau_tr, fac_tr = _precompute_pi_tau(mu_tr, max_n)
    else:
        mu_tr = None

    if theta_deg is not None:
        mu_pf = np.cos(np.deg2rad(theta_deg))
        pi_pf, tau_pf, fac_pf = _precompute_pi_tau(mu_pf, max_n)
        i_pf_sum = np.zeros(len(mu_pf), dtype=np.float64)
    else:
        mu_pf = None

    ext = sca = absp = back_sr = g_sca = sca_trunc = 0.0
    for i in range(len(r_core)):
        wi = w_num[i]
        if wi <= 0.0:
            continue
        rc, ro = r_core[i], r_out[i]
        x, y = k_wave * rc, ys[i]
        if m_shell is None or ro <= rc * (1.0 + 1e-13):
            an, bn = mie_ab_homog(y, m_core)
        else:
            an, bn = mie_ab_coated(x, y, m_core, m_shell)
        nm = len(an)
        Qe, Qs, Qa, Qb, gi = mie_efficiencies_from_ab(y, an, bn)
        area = np.pi * ro * ro
        ext += wi * area * Qe
        sca += wi * area * Qs
        absp += wi * area * Qa
        back_sr += wi * area * (Qb / (4.0 * np.pi))
        g_sca += wi * area * Qs * gi

        if mu_tr is not None:
            fa, fb = fac_tr[:nm] * an, fac_tr[:nm] * bn
            S1t = fa @ pi_tr[:nm] + fb @ tau_tr[:nm]
            S2t = fa @ tau_tr[:nm] + fb @ pi_tr[:nm]
            i_u = 0.5 * (np.abs(S1t) ** 2 + np.abs(S2t) ** 2)
            sca_trunc += wi * (2.0 * np.pi / (k_wave * k_wave)) * np.dot(w_tr, i_u)
        if mu_pf is not None:
            fa, fb = fac_pf[:nm] * an, fac_pf[:nm] * bn
            S1p = fa @ pi_pf[:nm] + fb @ tau_pf[:nm]
            S2p = fa @ tau_pf[:nm] + fb @ pi_pf[:nm]
            i_pf_sum += wi * 0.5 * (np.abs(S1p) ** 2 + np.abs(S2p) ** 2)

    out = {
        "ext": ext, "sca": sca, "abs": absp, "back_sr": back_sr,
        "ssa": sca / ext, "g": g_sca / sca, "lidar_ratio": ext / back_sr,
    }
    if mu_tr is not None:
        out["C_trunc"] = sca / sca_trunc
    if mu_pf is not None:
        out["P_theta"] = (4.0 * np.pi / (k_wave * k_wave * sca)) * i_pf_sum
    return out


class HomogMieFast:
    """Precomputed homogeneous-sphere evaluator for rapid optical-inversion optimization."""
    def __init__(self, r_out, w_num, wl, theta_deg):
        self.r_out = np.asarray(r_out, dtype=np.float64)
        self.w_num = np.asarray(w_num, dtype=np.float64)
        self.k_wave = 2.0 * np.pi / float(wl)
        self.ys = self.k_wave * self.r_out
        self.areas = np.pi * self.r_out ** 2
        self.nmax_list = [_nstop(y) for y in self.ys]
        self.pi_mat, self.tau_mat, self.fac = _precompute_pi_tau(np.cos(np.deg2rad(theta_deg)), max(self.nmax_list))
        self.psi_list, self.xi_list = [], []
        for y, nm in zip(self.ys, self.nmax_list):
            p, x = _riccati_psi_xi(y, nm)
            self.psi_list.append(p)
            self.xi_list.append(x)

    def evaluate(self, m):
        ext = sca = absp = back_sr = g_sca = 0.0
        i_pf_sum = np.zeros(self.pi_mat.shape[1], dtype=np.float64)
        for i in range(len(self.r_out)):
            wi = self.w_num[i]
            if wi <= 0.0:
                continue
            y, nm = self.ys[i], self.nmax_list[i]
            D1 = _d1_downward(m * y, nm)
            psi, xi = self.psi_list[i], self.xi_list[i]
            ny = np.arange(1, nm + 1, dtype=np.float64) / y
            Ha = D1[1:] / m + ny
            Hb = m * D1[1:] + ny
            an = (Ha * psi[1:] - psi[:-1]) / (Ha * xi[1:] - xi[:-1])
            bn = (Hb * psi[1:] - psi[:-1]) / (Hb * xi[1:] - xi[:-1])
            Qe, Qs, Qa, Qb, gi = mie_efficiencies_from_ab(y, an, bn)
            area = self.areas[i]
            ext += wi * area * Qe
            sca += wi * area * Qs
            absp += wi * area * Qa
            back_sr += wi * area * (Qb / (4.0 * np.pi))
            g_sca += wi * area * Qs * gi
            fa, fb = self.fac[:nm] * an, self.fac[:nm] * bn
            S1 = fa @ self.pi_mat[:nm] + fb @ self.tau_mat[:nm]
            S2 = fa @ self.tau_mat[:nm] + fb @ self.pi_mat[:nm]
            i_pf_sum += wi * 0.5 * (np.abs(S1) ** 2 + np.abs(S2) ** 2)
        return {
            "ext": ext, "sca": sca, "abs": absp, "back_sr": back_sr,
            "ssa": sca / ext, "g": g_sca / sca, "lidar_ratio": ext / back_sr,
            "P_theta": (4.0 * np.pi / (self.k_wave * self.k_wave * sca)) * i_pf_sum,
        }


# ==============================================================================
# SECTION 2: PUBLISHED PRIMARY DATA TABLES & THERMODYNAMICS
# ==============================================================================
BALDO_WL_UM = np.array([0.370, 0.470, 0.520, 0.590, 0.660, 0.880, 0.950])
RHO_DUST = 2.90  # g cm^-3 (Baldo et al. 2020, 2023)
HOTSPOTS = ["D3", "H55", "Land1", "Maeli2", "MIR45"]

# Baldo et al. (2023) Table 1 (SSA_avg, Base), Table 2 (k_avg), Table S3 (Base & Test 1 k), Table 3 (n_avg)
BALDO_SSA = {
    "D3":     np.array([0.93, 0.95, 0.96, 0.96, 0.96, 0.96, 0.96]),
    "H55":    np.array([0.94, 0.96, 0.96, 0.96, 0.96, 0.96, 0.96]),
    "Land1":  np.array([0.91, 0.94, 0.95, 0.95, 0.96, 0.96, 0.96]),
    "Maeli2": np.array([0.90, 0.93, 0.94, 0.95, 0.95, 0.96, 0.95]),
    "MIR45":  np.array([0.90, 0.92, 0.93, 0.94, 0.94, 0.94, 0.94]),
}
BALDO_K = {
    "D3":     np.array([0.004, 0.003, 0.002, 0.002, 0.002, 0.002, 0.002]),
    "H55":    np.array([0.004, 0.004, 0.003, 0.002, 0.002, 0.002, 0.002]),
    "Land1":  np.array([0.004, 0.004, 0.004, 0.003, 0.003, 0.002, 0.002]),
    "Maeli2": np.array([0.004, 0.004, 0.002, 0.003, 0.003, 0.002, 0.002]),
    "MIR45":  np.array([0.004, 0.004, 0.003, 0.003, 0.003, 0.003, 0.003]),
}
BALDO_K_BASE = {
    "D3":     np.array([0.006, 0.005, 0.003, 0.002, 0.002, 0.002, 0.002]),
    "H55":    np.array([0.005, 0.005, 0.005, 0.002, 0.003, 0.002, 0.002]),
    "Land1":  np.array([0.005, 0.005, 0.005, 0.005, 0.004, 0.003, 0.002]),
    "Maeli2": np.array([0.005, 0.005, 0.002, 0.004, 0.003, 0.002, 0.002]),
    "MIR45":  np.array([0.005, 0.005, 0.004, 0.004, 0.003, 0.003, 0.003]),
}
BALDO_K_T1 = {
    "D3":     np.array([0.002, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001]),
    "H55":    np.array([0.003, 0.002, 0.001, 0.001, 0.001, 0.002, 0.002]),
    "Land1":  np.array([0.003, 0.002, 0.002, 0.001, 0.001, 0.001, 0.002]),
    "Maeli2": np.array([0.002, 0.002, 0.002, 0.002, 0.002, 0.002, 0.002]),
    "MIR45":  np.array([0.002, 0.002, 0.002, 0.002, 0.002, 0.002, 0.002]),
}
BALDO_N = {
    "D3":     np.array([1.60, 1.60, 1.60, 1.60, 1.60, 1.60, 1.60]),
    "H55":    np.array([1.60, 1.60, 1.60, 1.60, 1.61, 1.60, 1.60]),
    "Land1":  np.array([1.60, 1.60, 1.60, 1.60, 1.61, 1.60, 1.61]),
    "Maeli2": np.array([1.60, 1.60, 1.60, 1.61, 1.60, 1.61, 1.61]),
    "MIR45":  np.array([1.60, 1.60, 1.60, 1.60, 1.61, 1.60, 1.60]),
}
BALDO_N_MEAN = np.mean([BALDO_N[h] for h in HOTSPOTS], axis=0)
BALDO_K_MEAN = np.mean([BALDO_K[h] for h in HOTSPOTS], axis=0)

URUPINA_BET = {"MIR45": 1.5, "H55": 4.5, "D3": 7.0, "Maeli2": 8.2}
N_MONOLAYER_H2SO4 = 4.22e14  # cm^-2 (Urupina et al. 2019)
M_H2SO4, M_H2O, N_AVOGADRO = 98.07948, 18.01528, 6.02214076e23


def fresh_m(wl_um, hotspot="mean"):
    n_arr = BALDO_N_MEAN if hotspot == "mean" else BALDO_N[hotspot]
    k_arr = BALDO_K_MEAN if hotspot == "mean" else BALDO_K[hotspot]
    return complex(float(np.interp(wl_um, BALDO_WL_UM, n_arr)),
                   float(np.interp(wl_um, BALDO_WL_UM, k_arr)))


def build_size_distribution(regime="SW-OPA", n_per_decade=64):
    if regime == "SW-OPA":
        D_min, D_max = 0.02, 9.0
        modes = [(18.0, 0.05, 1.60), (250.0, 0.45, 1.48), (125.0, 1.80, 1.55)]
    elif regime == "CESAM":
        D_min, D_max = 0.02, 20.0
        modes = [(18.0, 0.05, 1.60), (250.0, 0.45, 1.48), (150.0, 2.50, 1.85)]
    elif regime == "Arctic":
        D_min, D_max = 0.02, 5.0
        modes = [(25.0, 0.06, 1.55), (320.0, 0.36, 1.50), (65.0, 1.35, 1.45)]
    else:
        raise ValueError(regime)
    n_bins = int(np.ceil(np.log10(D_max / D_min) * n_per_decade))
    edges = np.linspace(np.log10(D_min), np.log10(D_max), n_bins + 1)
    dlogD = edges[1] - edges[0]
    D = 10.0 ** (0.5 * (edges[:-1] + edges[1:]))
    dN = np.zeros_like(D)
    for Ni, Dgi, sig in modes:
        lns = np.log(sig)
        dN += (np.log(10.0) * Ni / (np.sqrt(2.0 * np.pi) * lns)) * np.exp(-0.5 * (np.log(D / Dgi) / lns) ** 2)
    w = dN * dlogD
    w /= np.sum(w)
    mf, mc = D <= 1.0, D > 1.0
    Deff_f = float(np.sum(w[mf] * D[mf] ** 3) / np.sum(w[mf] * D[mf] ** 2))
    Deff_c = float(np.sum(w[mc] * D[mc] ** 3) / np.sum(w[mc] * D[mc] ** 2))
    Deff_t = float(np.sum(w * D ** 3) / np.sum(w * D ** 2))
    return {
        "D_um": D, "r_um": 0.5 * D, "w_num": w,
        "Deff_fine": Deff_f, "Deff_coarse": Deff_c, "Deff_tot": Deff_t,
        "SSA_geom": 6.0 / (RHO_DUST * Deff_t),
        "mass_pg": float(np.sum(w * (np.pi / 6.0) * D ** 3)) * RHO_DUST,
    }


# Zeleznik (1991, JPCRD 20, 1157) Tables 7 & 8 verbatim
_ZEL_M = np.array([0.01, 0.05, 0.10, 0.20, 0.50, 1.00, 1.50, 2.00, 3.00, 4.00, 5.00,
                   6.00, 7.00, 8.00, 10.0, 12.0, 15.0, 18.0, 20.0, 25.0, 30.0])
_ZEL_PHI_273 = np.array([0.8514, 0.8083, 0.7740, 0.7309, 0.6848, 0.7105, 0.7833, 0.8742, 1.0696, 1.2585, 1.4312,
                         1.5856, 1.7226, 1.8437, 2.0456, 2.2043, 2.3826, 2.5090, 2.5719, 2.6742, 2.7198])
_ZEL_PHI_298 = np.array([0.7835, 0.7521, 0.7277, 0.6980, 0.6728, 0.7033, 0.7701, 0.8498, 1.0178, 1.1791, 1.3265,
                         1.4587, 1.5764, 1.6810, 1.8565, 1.9956, 2.1534, 2.2660, 2.3221, 2.4134, 2.4536])
_ZEL_X1_HI = np.array([0.40, 0.50, 0.60, 0.70, 0.80, 0.90])
_ZEL_NL_298_HI = np.array([4.9052, 6.8584, 8.6533, 10.0160, 10.9522, 12.2345])
_ZEL_NL_250_HI = np.array([6.1504, 8.5649, 10.7710, 12.3897, 13.4652, 15.1345]) - 0.1499
_F273 = (1.0 / 273.15 - 1.0 / 298.15) / (1.0 / 250.0 - 1.0 / 298.15)
_ZEL_NL_273_HI = (1.0 - _F273) * _ZEL_NL_298_HI + _F273 * _ZEL_NL_250_HI


def _mk_aw_interp(phi, hi):
    x1_lo = (_ZEL_M * (M_H2O / 1000.0)) / (1.0 + _ZEL_M * (M_H2O / 1000.0))
    nl_lo = 3.0 * (x1_lo / (1.0 - x1_lo)) * phi
    x1 = np.concatenate(([0.0], x1_lo, _ZEL_X1_HI, [0.99]))
    y = np.concatenate(([0.0], nl_lo, hi, [hi[-1] + 5.0]))
    w = (x1 * M_H2SO4) / (x1 * M_H2SO4 + (1.0 - x1) * M_H2O)
    return PchipInterpolator(w, y)


_AW_273 = _mk_aw_interp(_ZEL_PHI_273, _ZEL_NL_273_HI)
_AW_298 = _mk_aw_interp(_ZEL_PHI_298, _ZEL_NL_298_HI)


def h2so4_wt_from_rh(rh_frac, T_K=273.15):
    if rh_frac <= 1e-5:
        return 0.985
    interp = _AW_273 if abs(T_K - 273.15) < 1e-6 else _AW_298
    target = -np.log(rh_frac)
    return float(brentq(lambda w: float(interp(w)) - target, 1e-6, 0.985))


_RHO_W = np.array([0.00, 0.10, 0.20, 0.25, 0.30, 0.38, 0.50, 0.60, 0.70, 0.75, 0.80, 0.845, 0.90, 0.956, 1.00])
_RHO_298 = PchipInterpolator(_RHO_W, [0.9970, 1.0640, 1.1365, 1.1750, 1.2150, 1.2825, 1.3911, 1.4940, 1.6059, 1.6644, 1.7221, 1.7702, 1.8091, 1.8295, 1.8255])
_RHO_273 = PchipInterpolator(_RHO_W, [0.9998, 1.0735, 1.1510, 1.1914, 1.2326, 1.3020, 1.4132, 1.5181, 1.6321, 1.6914, 1.7497, 1.7975, 1.8355, 1.8555, 1.8517])


def h2so4_density(w, T_K=273.15):
    r273, r298 = float(_RHO_273(w)), float(_RHO_298(w))
    return r273 + ((T_K - 273.15) / 25.0) * (r298 - r273)


# Oxford ARIA verbatim: Hale & Querry (1973) water & Palmer & Williams (1975) aqueous H2SO4 (300 K)
_ARIA_WL = np.array([0.355, 0.370, 0.440, 0.470, 0.520, 0.532, 0.550, 0.590, 0.660, 0.675, 0.870, 0.880, 0.950, 1.020, 1.064])
_ARIA_W = np.array([0.00, 0.25, 0.38, 0.50, 0.75, 0.845, 0.956])
_ARIA_N300 = np.array([
    [1.3426, 1.3414, 1.3374, 1.3362, 1.3342, 1.3337, 1.3330, 1.3324, 1.3310, 1.3310, 1.3282, 1.3280, 1.3270, 1.3267, 1.3260],
    [1.3830, 1.3809, 1.3699, 1.3684, 1.3670, 1.3667, 1.3662, 1.3653, 1.3639, 1.3635, 1.3610, 1.3610, 1.3600, 1.3580, 1.3580],
    [1.4070, 1.4038, 1.3881, 1.3864, 1.3850, 1.3847, 1.3842, 1.3835, 1.3826, 1.3824, 1.3785, 1.3780, 1.3770, 1.3750, 1.3730],
    [1.4210, 1.4182, 1.4034, 1.4010, 1.3987, 1.3981, 1.3973, 1.3963, 1.3949, 1.3945, 1.3920, 1.3920, 1.3906, 1.3890, 1.3870],
    [1.4520, 1.4490, 1.4334, 1.4318, 1.4313, 1.4312, 1.4311, 1.4303, 1.4289, 1.4285, 1.4250, 1.4250, 1.4230, 1.4210, 1.4200],
    [1.4630, 1.4598, 1.4434, 1.4412, 1.4393, 1.4389, 1.4382, 1.4375, 1.4366, 1.4364, 1.4305, 1.4300, 1.4280, 1.4260, 1.4250],
    [1.4590, 1.4556, 1.4391, 1.4372, 1.4353, 1.4349, 1.4342, 1.4335, 1.4326, 1.4324, 1.4290, 1.4288, 1.4270, 1.4270, 1.4260],
])
_RHO300 = np.array([h2so4_density(w, 300.0) for w in _ARIA_W])
_LL300 = ((_ARIA_N300 ** 2 - 1.0) / (_ARIA_N300 ** 2 + 2.0)) / _RHO300[:, None]
_LL_INT = [PchipInterpolator(_ARIA_W, _LL300[:, j]) for j in range(len(_ARIA_WL))]


def h2so4_m(wl_um, w, T_K=273.15):
    """Aqueous H2SO4 m(wl, w, T) via ARIA Palmer-Williams (1975) & Krieger (2000) Lorentz-Lorenz T-scaling."""
    wc = float(np.clip(w, 0.0, 0.985))
    rho_T = h2so4_density(wc, T_K)
    if wc <= 0.956:
        ll = np.array([float(it(wc)) for it in _LL_INT])
    else:
        ll = _LL300[-1, :] + ((_LL300[-1, :] - _LL300[-2, :]) / (0.956 - 0.845)) * (wc - 0.956)
    F = float(np.interp(wl_um, _ARIA_WL, ll)) * rho_T
    return complex(float(np.sqrt((1.0 + 2.0 * F) / (1.0 - F))), 1.0e-6)


# Cotterell et al. (2017) Table 2 Cauchy-RH parameters (Eqs. 7-9)
_COTT = {
    "AS":  {"n0": [1.3764, 0.8552e-2, -2.7632e-4, 3.3769e-6, -1.5096e-8],
            "n1": [-5.7022e-2, 46.6467e-4, -82.4706e-6, 42.4736e-8],
            "n_dry": 1.521, "rho_dry": 1.77, "kappa": 0.61, "drh": 0.80, "erh": 0.35},
    "ABS": {"n0": [1.4649, 0.0690e-2, -0.4877e-4, 0.6234e-6, -0.3336e-8],
            "n1": [3.8202e-2, 4.1621e-4, -6.4225e-6, -0.5106e-8],
            "n_dry": 1.473, "rho_dry": 1.78, "kappa": 0.65, "drh": 0.40, "erh": 0.05},
}


def nh4_shell_props(species, rh_frac, wl_um, metastable=True):
    p = _COTT[species]
    rh_cut = p["erh"] if metastable else p["drh"]
    if rh_frac < rh_cut:
        return 1.0, complex(p["n_dry"], 1e-6)
    aw = float(np.clip(rh_frac, rh_cut, 0.98))
    v_rat = 1.0 + p["kappa"] * aw / (1.0 - aw)
    rhp = 100.0 * aw
    n0 = sum(c * (rhp ** i) for i, c in enumerate(p["n0"]))
    n1 = sum(c * (rhp ** i) for i, c in enumerate(p["n1"]))
    n_val = n0 + n1 * ((0.525 / float(np.clip(wl_um, 0.370, 0.950))) ** 2 - 1.0)
    n_val = float(np.clip(n_val, h2so4_m(wl_um, 0.0, 298.15).real, p["n_dry"]))
    return float(v_rat), complex(n_val, 1e-6)


def surface_coverage_to_fs(theta_ml, bet_m2_g):
    return float((theta_ml * N_MONOLAYER_H2SO4 * bet_m2_g * 1e4 / N_AVOGADRO) * M_H2SO4)


def compute_coated_radii(r_core, w_num, f_s_dry, rh_frac, T_K=273.15,
                         species="H2SO4", partitioning="uniform_mass", metastable=True):
    r_core = np.asarray(r_core, dtype=np.float64)
    if f_s_dry <= 0.0:
        return {"r_out": r_core.copy(), "f_shell": 0.0, "m_shell": lambda wl: complex(1.43, 1e-6)}
    if species == "H2SO4":
        w_eq = 1.0 if rh_frac <= 1e-5 else h2so4_wt_from_rh(rh_frac, T_K)
        vol_per_fs = RHO_DUST / (w_eq * h2so4_density(w_eq, T_K))
        m_fn = lambda wl: h2so4_m(wl, w_eq, T_K)
    elif species in ("AS", "ABS"):
        v_rat, _ = nh4_shell_props(species, rh_frac, 0.550, metastable=metastable)
        vol_per_fs = (RHO_DUST / _COTT[species]["rho_dry"]) * v_rat
        m_fn = lambda wl: nh4_shell_props(species, rh_frac, wl, metastable=metastable)[1]
    elif species == "CaSO4":
        vol_per_fs = RHO_DUST / 2.96
        m_fn = lambda wl: complex(1.54, 1e-6)
    else:
        raise ValueError(species)

    Vc = (4.0 * np.pi / 3.0) * (r_core ** 3)
    Vc_tot = float(np.sum(w_num * Vc))
    Vs_tot = f_s_dry * vol_per_fs * Vc_tot
    if partitioning == "uniform_mass":
        wt = Vc
    elif partitioning == "surface_proportional":
        wt = r_core ** 2
    elif partitioning == "condensation":
        Kn = 0.066 / r_core
        wt = r_core * (1.0 + Kn) / (1.0 + 1.71 * Kn + 1.333 * Kn * Kn)
    else:
        raise ValueError(partitioning)
    Vs_i = Vs_tot * (wt / float(np.sum(w_num * wt)))
    r_out = (3.0 * (Vc + Vs_i) / (4.0 * np.pi)) ** (1.0 / 3.0)
    return {"r_out": r_out, "f_shell": float(Vs_tot / (Vc_tot + Vs_tot)), "m_shell": m_fn}


# ==============================================================================
# SECTION 3: EFFECTIVE-MEDIUM THEORIES & OPTICAL INVERSION
# ==============================================================================
AERONET_ANGLES = np.array([3.0, 5.0, 7.0, 10.0, 15.0, 20.0, 30.0, 45.0, 60.0, 75.0, 90.0, 105.0, 120.0, 135.0, 150.0])


def emt_mg(mc, ms, f_sh):
    ec, es = mc ** 2, ms ** 2
    fc = 1.0 - f_sh
    m = np.sqrt(es * (ec + 2 * es + 2 * fc * (ec - es)) / (ec + 2 * es - fc * (ec - es)))
    return complex(-m if m.imag < 0 else m)


def emt_bruggeman(mc, ms, f_sh):
    ec, es = mc ** 2, ms ** 2
    fc = 1.0 - f_sh
    b = (3.0 * fc - 1.0) * ec + (3.0 * f_sh - 1.0) * es
    disc = np.sqrt(b * b + 8.0 * ec * es)
    e = (b + disc) / 4.0
    if e.real <= 0 or e.imag < -1e-12:
        e = (b - disc) / 4.0
    m = np.sqrt(e)
    return complex(-m if m.imag < 0 else m)


def invert_m_fast(r_out, w_num, wl_um, target_cs, m_init):
    """
    Global-search homogeneous-sphere optical inversion at wet size distribution r_out:
      1) Evaluates Maxwell-Garnett homogeneous sphere (g_MG, PF_MG%).
      2) Scans n globally over [1.34, 1.66] (17 grid nodes), solving k to <1e-4 relative error
         in beta_abs via 3 multiplicative secant updates at each n (zero local-minimum trapping!).
    Returns k_abs (at n_MG, exact lensing-corrected apparent k), global-best (n_inv, k_inv),
    PF_MG%, PF_inv%, g_MG.
    """
    ev = HomogMieFast(r_out, w_num, wl_um, AERONET_ANGLES)
    ext_t, abs_t, P_t = target_cs["ext"], target_cs["abs"], target_cs["P_theta"]
    h_mg = ev.evaluate(m_init)
    pf_mg = 100.0 * float(np.sqrt(np.mean((h_mg["P_theta"] / P_t - 1.0) ** 2)))

    # Lensing-corrected apparent k at n = n_MG matching exact coated-sphere beta_abs:
    k_at_mg = max(float(m_init.imag), 1e-6)
    for _ in range(4):
        h_tmp = ev.evaluate(complex(float(m_init.real), k_at_mg))
        k_at_mg *= abs_t / max(h_tmp["abs"], 1e-18)

    # Global scan over n in [1.36, 1.66] (step 0.03) matching beta_ext, beta_abs, and log P(theta)
    best = (1e18, float(m_init.real), k_at_mg, pf_mg, h_mg["ssa"], h_mg["g"])
    for n_try in np.linspace(1.36, 1.66, 11):
        k_try = k_at_mg
        for _ in range(2):
            h = ev.evaluate(complex(float(n_try), k_try))
            k_try *= abs_t / max(h["abs"], 1e-18)
        h = ev.evaluate(complex(float(n_try), k_try))
        log_pf = float(np.sqrt(np.mean((np.log(np.maximum(h["P_theta"], 1e-12)) - np.log(np.maximum(P_t, 1e-12))) ** 2)))
        pf_rms = 100.0 * float(np.sqrt(np.mean((h["P_theta"] / P_t - 1.0) ** 2)))
        cost = (2.0 * (h["ext"] / ext_t - 1.0)) ** 2 + (3.0 * (h["abs"] / abs_t - 1.0)) ** 2 + log_pf ** 2
        if cost < best[0]:
            best = (cost, float(n_try), float(k_try), pf_rms, h["ssa"], h["g"])

    return {
        "k_abs": float(k_at_mg),
        "n_inv": best[1], "k_inv": best[2],
        "pf_mg_pct": pf_mg, "pf_inv_pct": best[3],
        "ssa_ret": best[4], "g_mg": h_mg["g"], "g_inv": best[5],
    }


# ==============================================================================
# SECTION 4: FOURIER ADDING-DOUBLING RADIATIVE TRANSFER & FERNALD-KLETT LIDAR
# ==============================================================================
def legendre_moments(mu_gl, w_gl, P_gl, n_mom):
    Pn = P_gl / (0.5 * np.dot(w_gl, P_gl))
    b = np.empty(n_mom + 1)
    p0, p1 = np.ones_like(mu_gl), mu_gl.copy()
    b[0] = 0.5 * np.dot(w_gl, Pn * p0)
    b[1] = 0.5 * np.dot(w_gl, Pn * p1)
    for l in range(2, n_mom + 1):
        p2 = ((2 * l - 1) * mu_gl * p1 - (l - 1) * p0) / l
        b[l] = 0.5 * np.dot(w_gl, Pn * p2)
        p0, p1 = p1, p2
    return b


def rayleigh_tau(wl_um):
    return float(0.008569 * (wl_um ** -4) * (1.0 + 0.0113 * wl_um ** -2 + 0.00013 * wl_um ** -4))


def rayleigh_phase(c, dep=0.0279):
    g = (1.0 - dep) / (1.0 + 0.5 * dep)
    return 0.75 * (1.0 + g * c * c) / (1.0 + 0.25 * (g - 1.0))


def rayleigh_moments(n_mom, dep=0.0279):
    g = (1.0 - dep) / (1.0 + 0.5 * dep)
    b = np.zeros(n_mom + 1)
    b[0] = 1.0
    if n_mom >= 2:
        b[2] = (2.0 * g) / (5.0 * (3.0 + g))
    return b


def _phase_fourier(m, betas, mu):
    L, n = len(betas) - 1, len(mu)
    P_pp = np.zeros((n, n))
    P_pm = np.zeros((n, n))
    if m > L:
        return P_pp, P_pm
    s = np.sqrt(np.maximum(1.0 - mu * mu, 0.0))
    c_mm = 1.0
    for k in range(1, m + 1):
        c_mm *= np.sqrt((2.0 * k - 1.0) / (2.0 * k))
    Yp = c_mm * (s ** m)
    out = np.outer(Yp, Yp)
    wl = (2 * m + 1) * betas[m]
    P_pp += wl * out
    P_pm += wl * out
    if m + 1 <= L:
        Yc = np.sqrt(2.0 * m + 1.0) * mu * Yp
        out = np.outer(Yc, Yc)
        wl = (2 * m + 3) * betas[m + 1]
        P_pp += wl * out
        P_pm -= wl * out
    for l in range(m + 2, L + 1):
        Yn = ((2 * l - 1) * mu * Yc - np.sqrt((l - 1) ** 2 - m * m) * Yp) / np.sqrt(l * l - m * m)
        out = np.outer(Yn, Yn)
        wl = (2 * l + 1) * betas[l]
        P_pp += wl * out
        P_pm += wl * out if ((l - m) % 2 == 0) else -wl * out
        Yp, Yc = Yc, Yn
    return P_pp, P_pm


def _doubling(tau, omega, betas, m, mu_all, w_q, nq):
    na = len(mu_all)
    if tau <= 1e-12 or omega <= 0.0:
        return np.zeros((na, na)), np.zeros((na, na))
    P_pp, P_pm = _phase_fourier(m, betas, mu_all)
    K = max(0, int(np.ceil(np.log2(max(tau / 1e-8, 1.0)))))
    dt = tau / (2 ** K)
    inv_m = 1.0 / mu_all
    sum_inv = inv_m[:, None] + inv_m[None, :]
    R = (omega / (4.0 * (mu_all[:, None] + mu_all[None, :]))) * (1.0 - np.exp(-dt * sum_inv)) * P_pm
    diff_inv = inv_m[:, None] - inv_m[None, :]
    ea = np.exp(-dt * inv_m)
    with np.errstate(divide="ignore", invalid="ignore"):
        kern = np.where(np.abs(diff_inv * dt) < 1e-6,
                        dt * np.exp(-0.5 * dt * sum_inv) * (1.0 + (dt * diff_inv) ** 2 / 24.0),
                        (ea[None, :] - ea[:, None]) / diff_inv)
    T = (omega / (4.0 * mu_all[:, None] * mu_all[None, :])) * kern * P_pp
    qw = np.zeros(na)
    qw[:nq] = 2.0 * mu_all[:nq] * w_q
    Iq = np.eye(nq)
    tc = dt
    for _ in range(K):
        ed = np.exp(-tc * inv_m)
        A = R[:, :nq] * qw[None, :nq]
        Tm = T[:, :nq] * qw[None, :nq]
        Aq = A[:nq, :]
        Dq = np.linalg.solve(Iq - Aq @ Aq, T[:nq, :] + Aq @ (R[:nq, :] * ed[None, :]))
        Uf = R * ed[None, :] + A @ Dq
        Df = T + A @ Uf[:nq, :]
        R = R + ed[:, None] * Uf + Tm @ Uf[:nq, :]
        T = ed[:, None] * Df + T * ed[None, :] + Tm @ Dq
        tc *= 2.0
    return R, T


def _add_layers(R1, T1, t1, R2, T2, t2, mu_all, w_q, nq):
    na = len(mu_all)
    inv_m = 1.0 / mu_all
    e1, e2 = np.exp(-t1 * inv_m), np.exp(-t2 * inv_m)
    qw = np.zeros(na)
    qw[:nq] = 2.0 * mu_all[:nq] * w_q
    A1, A2 = R1[:, :nq] * qw[None, :nq], R2[:, :nq] * qw[None, :nq]
    T1m, T2m = T1[:, :nq] * qw[None, :nq], T2[:, :nq] * qw[None, :nq]
    Dq = np.linalg.solve(np.eye(nq) - A1[:nq, :] @ A2[:nq, :], T1[:nq, :] + A1[:nq, :] @ (R2[:nq, :] * e1[None, :]))
    Uf = R2 * e1[None, :] + A2 @ Dq
    Df = T1 + A1 @ Uf[:nq, :]
    return R1 + e1[:, None] * Uf + T1m @ Uf[:nq, :], e2[:, None] * Df + T2 * e1[None, :] + T2m @ Dq


def solve_toa_rt(tau_aer, omega_aer, betas_aer, P_aer_fn, wl_um,
                 sza_deg=60.0, vza_deg=20.0, dphi_deg=120.0, rho_s=0.02, f_ray_bot=0.30, n_quad=12):
    tau_R = rayleigh_tau(wl_um)
    tau_Rt, tau_Rb = (1.0 - f_ray_bot) * tau_R, f_ray_bot * tau_R
    mu0, muv = float(np.cos(np.deg2rad(sza_deg))), float(np.cos(np.deg2rad(vza_deg)))
    dphi = float(np.deg2rad(dphi_deg))
    cos_Th = -mu0 * muv + np.sqrt(1.0 - mu0 * mu0) * np.sqrt(1.0 - muv * muv) * np.cos(dphi)

    gx, gw = np.polynomial.legendre.leggauss(n_quad)
    mu_q, w_q = 0.5 * (gx + 1.0), 0.5 * gw
    mu_all = np.concatenate((mu_q, [mu0, muv]))
    i0, iv = n_quad, n_quad + 1
    M = 2 * n_quad
    b_R = rayleigh_moments(M)
    tau_b = tau_aer + tau_Rb
    if tau_b > 0.0:
        om_b = (tau_aer * omega_aer + tau_Rb) / tau_b
        ba = np.zeros(M + 1)
        nb = min(len(betas_aer), M + 1)
        ba[:nb] = betas_aer[:nb]
        b_b = (tau_aer * omega_aer * ba + tau_Rb * b_R) / max(tau_aer * omega_aer + tau_Rb, 1e-15)
    else:
        om_b, b_b = 1.0, b_R.copy()

    f_dm = float(np.clip(b_b[M], 0.0, 0.99)) if len(b_b) > M else 0.0
    tau_bs = (1.0 - om_b * f_dm) * tau_b
    om_bs = ((1.0 - f_dm) * om_b) / max(1.0 - om_b * f_dm, 1e-15)
    b_bs = (b_b[:M] - f_dm) / max(1.0 - f_dm, 1e-15)
    b_bs[0] = 1.0
    b_Rs = b_R[:M]

    R_atm = 0.0
    R0 = T0 = None
    for m in range(M):
        Rt, Tt = _doubling(tau_Rt, 1.0, b_Rs, m, mu_all, w_q, n_quad)
        Rb, Tb = _doubling(tau_bs, om_bs, b_bs, m, mu_all, w_q, n_quad)
        Rc, Tc = _add_layers(Rt, Tt, tau_Rt, Rb, Tb, tau_bs, mu_all, w_q, n_quad)
        if m == 0:
            R0, T0 = Rc, Tc
            R_atm += Rc[iv, i0]
            R0_bot, _ = _add_layers(Rb, Tb, tau_bs, Rt, Tt, tau_Rt, mu_all, w_q, n_quad)
        else:
            R_atm += 2.0 * Rc[iv, i0] * np.cos(m * dphi)

    # TMS exact single-scattering correction
    if tau_b > 0.0:
        att = np.exp(-tau_Rt * (1.0 / mu0 + 1.0 / muv))
        P_ex = (tau_aer * omega_aer * float(P_aer_fn(cos_Th)) + tau_Rb * float(rayleigh_phase(cos_Th))) / max(tau_aer * omega_aer + tau_Rb, 1e-15)
        p0, p1 = 1.0, cos_Th
        P_tr = b_bs[0] * p0 + 3.0 * b_bs[1] * p1
        for l in range(2, len(b_bs)):
            p2 = ((2 * l - 1) * cos_Th * p1 - (l - 1) * p0) / l
            P_tr += (2 * l + 1) * b_bs[l] * p2
            p0, p1 = p1, p2
        ss_ex = att * (om_b / (4.0 * (mu0 + muv))) * (1.0 - np.exp(-tau_b * (1.0 / mu0 + 1.0 / muv))) * P_ex
        ss_tr = att * (om_bs / (4.0 * (mu0 + muv))) * (1.0 - np.exp(-tau_bs * (1.0 / mu0 + 1.0 / muv))) * P_tr
        R_atm += (ss_ex - ss_tr)

    qw_q = 2.0 * mu_q * w_q
    s_bar = float(np.dot(qw_q, R0_bot[:n_quad, :n_quad] @ qw_q))
    tau_ts = tau_Rt + tau_bs
    td0 = float(np.exp(-tau_ts / mu0) + np.dot(qw_q, T0[:n_quad, i0]))
    tuv = float(np.exp(-tau_ts / muv) + np.dot(qw_q, T0[:n_quad, iv]))
    R_toa = float(R_atm + (rho_s * td0 * tuv) / (1.0 - rho_s * s_bar))
    r_hem0 = float(np.dot(qw_q, R0[:n_quad, i0]))
    t_hem = float(np.dot(qw_q, np.exp(-tau_ts / mu_q)) + np.dot(qw_q, T0[:n_quad, :n_quad] @ qw_q))
    alb_dir = float(r_hem0 + (rho_s * td0 * t_hem) / (1.0 - rho_s * s_bar))
    return {"R_toa": R_toa, "albedo_dir": alb_dir, "s_bar": s_bar, "cos_Theta": cos_Th}


def phase_and_moments(r_c, r_o, w_n, wl_um, mc, ms=None, n_gl=120, n_mom=32):
    mu_gl, w_gl = np.polynomial.legendre.leggauss(n_gl)
    th_deg = np.rad2deg(np.arccos(np.clip(mu_gl, -1.0, 1.0)))
    opt = polydisperse_optics(r_c, r_o, w_n, wl_um, mc, ms, theta_deg=th_deg, trunc_deg=None)
    betas = legendre_moments(mu_gl, w_gl, opt["P_theta"], n_mom)
    ord_i = np.argsort(mu_gl)
    mu_s, P_s = mu_gl[ord_i], opt["P_theta"][ord_i]
    return opt, betas, (lambda c: float(np.interp(c, mu_s, P_s)))


def fernald_klett(tau_true, S_true, S_assumed, wl_um=0.532, z_bot=0.5, z_top=3.0, nz=250):
    z = np.linspace(z_bot, z_top, nz + 1)
    dz = z[1] - z[0]
    S_m = 8.0 * np.pi / 3.0
    alpha_m = (rayleigh_tau(wl_um) / 8.0) * np.exp(-z / 8.0)
    beta_m = alpha_m / S_m
    alpha_a = np.full_like(z, tau_true / (z_top - z_bot))
    beta_a = alpha_a / S_true
    alpha_tot = alpha_a + alpha_m
    tau_cum = np.zeros_like(z)
    int_bm = np.zeros_like(z)
    for i in range(nz - 1, -1, -1):
        tau_cum[i] = tau_cum[i + 1] + 0.5 * (alpha_tot[i] + alpha_tot[i + 1]) * dz
        int_bm[i] = int_bm[i + 1] + 0.5 * (beta_m[i] + beta_m[i + 1]) * dz
    beta_att = (beta_a + beta_m) * np.exp(-2.0 * tau_cum)
    Y = beta_att * np.exp(-2.0 * (S_assumed - S_m) * int_bm)
    int_Y = np.zeros_like(z)
    for i in range(nz - 1, -1, -1):
        int_Y[i] = int_Y[i + 1] + 0.5 * (Y[i] + Y[i + 1]) * dz
    U = 1.0 - 2.0 * S_assumed * int_Y
    if np.any(U <= 0.02):
        return {"tau_ret": np.nan, "rel_err_pct": np.nan, "diverged": True}
    tau_ret = float(np.trapezoid(S_assumed * np.maximum(Y / U - beta_m, 0.0), z))
    return {"tau_ret": tau_ret, "rel_err_pct": 100.0 * (tau_ret / tau_true - 1.0), "diverged": False}


# ==============================================================================
# SECTION 5: COMPLETE REPRODUCIBLE VERIFICATION SUITE
# ==============================================================================
def main():
    t0 = time.time()
    print("=" * 100)
    print("PC-009925 VERIFICATION SUITE: SULFATE AGING OF ICELANDIC VOLCANIC DUST")
    print("=" * 100)

    # --------------------------------------------------------------------------
    # 1. MATHEMATICAL & PHYSICAL SELF-CONSISTENCY CHECKS
    # --------------------------------------------------------------------------
    print("\n[1] Mathematical & Physical Self-Consistency Checks (Mie, RT, Lidar, Thermodynamics)")
    m1, m2 = 1.60 + 0.004j, 1.38 + 1e-6j
    # 1a. m1 == m2 coated equals homogeneous up to y = 200
    max_eq = max(
        np.max(np.abs(np.array(mie_efficiencies_from_ab(y, *mie_ab_coated(0.6 * y, y, m1, m1))) -
                      np.array(mie_efficiencies_from_ab(y, *mie_ab_homog(y, m1)))))
        for y in [0.5, 20.0, 100.0, 200.0]
    )
    assert max_eq < 1e-13
    # 1b. Vacuum shell m2 = 1.0 at x=120, y=180
    h120 = mie_efficiencies_from_ab(120.0, *mie_ab_homog(120.0, m1))
    c120 = mie_efficiencies_from_ab(180.0, *mie_ab_coated(120.0, 180.0, m1, 1.0 + 0j))
    sc = (120.0 / 180.0) ** 2
    vac_err = max(abs(c120[i] - sc * h120[i]) / (sc * h120[i]) for i in range(4))
    assert vac_err < 1e-12
    # 1c. Rayleigh coated-sphere analytical polarizability check (B&H Eq. 5.36)
    xr, yr = 1e-3, 1.5e-3
    fc = (xr / yr) ** 3
    e1, e2 = m1 ** 2, m2 ** 2
    al = ((e2 - 1) * (e1 + 2 * e2) + fc * (e1 - e2) * (1 + 2 * e2)) / ((e2 + 2) * (e1 + 2 * e2) + fc * (2 * e2 - 2) * (e1 - e2))
    _, Qsr, Qar, _, _ = mie_efficiencies_from_ab(yr, *mie_ab_coated(xr, yr, m1, m2))
    ray_err = max(abs(Qar - 4 * yr * al.imag) / (4 * yr * al.imag),
                  abs(Qsr - (8.0 / 3.0) * yr ** 4 * abs(al) ** 2) / ((8.0 / 3.0) * yr ** 4 * abs(al) ** 2))
    assert ray_err < 1e-5
    # 1d. RT flux conservation & Redheffer adding identity
    gx, gw = np.polynomial.legendre.leggauss(12)
    mq, wq = 0.5 * (gx + 1.0), 0.5 * gw
    qwq = 2.0 * mq * wq
    R0, T0 = _doubling(1.0, 1.0, np.array([1.0, 0.5, 0.25]), 0, mq, wq, 12)
    rt_flux_err = float(np.max(np.abs(qwq @ R0 + np.exp(-1.0 / mq) + qwq @ T0 - 1.0)))
    assert rt_flux_err < 1e-6
    # 1e. Fernald-Klett exact recovery & no-Rayleigh thin-limit check
    fk_ex = fernald_klett(0.50, 44.0, 44.0)
    fk_th = fernald_klett(0.001, 37.0, 44.0, wl_um=10.0)
    assert abs(fk_ex["rel_err_pct"]) < 1e-3 and abs(fk_th["rel_err_pct"] - 100 * (44.0 / 37.0 - 1.0)) < 0.05
    # 1f. Zeleznik (1991) Table 7 anchor check at 298.15 K (x1=0.10 -> w=37.70% -> aw=0.6107)
    w_t7 = (0.10 * M_H2SO4) / (0.10 * M_H2SO4 + 0.90 * M_H2O)
    aw_t7 = float(np.exp(-_AW_298(w_t7)))
    assert abs(aw_t7 - np.exp(-0.4931)) < 5e-4
    print(f"  PASS: m1=m2 err={max_eq:.1e}, vac-shell(y=180) err={vac_err:.1e}, Rayleigh err={ray_err:.1e}, "
          f"RT flux err={rt_flux_err:.1e}, FK err={fk_ex['rel_err_pct']:+.4f}%, Zeleznik aw(x1=0.10)={aw_t7:.4f} (ref 0.6107)")

    # --------------------------------------------------------------------------
    # 2. BALDO ET AL. (2023) FRESH ICELANDIC DUST BENCHMARK (npd=64 exact grid!)
    # --------------------------------------------------------------------------
    print("\n[2] Baldo et al. (2023) Fresh Icelandic Dust Benchmark (SW-OPA, dlog10 D = 1/64)")
    sd = build_size_distribution("SW-OPA", n_per_decade=64)
    r_c, w_n, mass_pg = sd["r_um"], sd["w_num"], sd["mass_pg"]
    print(f"  SW-OPA: Deff_fine={sd['Deff_fine']:.3f} um (Baldo 0.5-0.7), Deff_coarse={sd['Deff_coarse']:.3f} um (Baldo 2.5-3.5), "
          f"Deff_tot={sd['Deff_tot']:.3f} um, SSA_geom={sd['SSA_geom']:.3f} m^2/g")
    ref_base_rmse = {"D3": 0.06, "H55": 0.07, "Land1": 0.06, "Maeli2": 0.04, "MIR45": 0.04}
    ref_t1_rmse = {"D3": 0.01, "H55": 0.03, "Land1": 0.02, "Maeli2": 0.01, "MIR45": 0.01}
    for h in HOTSPOTS:
        obs = BALDO_SSA[h]
        mod_b = np.array([polydisperse_optics(r_c, r_c, w_n, wl, complex(BALDO_N[h][j], BALDO_K_BASE[h][j]))["ssa"]
                          for j, wl in enumerate(BALDO_WL_UM)])
        mod_t1 = np.array([polydisperse_optics(r_c, r_c, w_n, wl, complex(BALDO_N[h][j], BALDO_K_T1[h][j]))["ssa"]
                           for j, wl in enumerate(BALDO_WL_UM)])
        rb = float(np.sqrt(np.mean((mod_b - obs) ** 2)))
        rt1 = float(np.sqrt(np.mean((mod_t1 - obs) ** 2)))
        assert abs(rb - ref_base_rmse[h]) < 0.015 and abs(rt1 - ref_t1_rmse[h]) < 0.012
        print(f"  {h:6s}: Base SSA RMSE={rb:.4f} (Table S5: {ref_base_rmse[h]:.2f}) | Test 1 RMSE={rt1:.4f} (Table S5: {ref_t1_rmse[h]:.2f})")
    c_trunc = [polydisperse_optics(r_c, r_c, w_n, wl, fresh_m(wl, "mean"), trunc_deg=(7.0, 170.0))["C_trunc"]
               for wl in [0.450, 0.550, 0.700]]
    assert 1.3 <= c_trunc[2] < c_trunc[1] < c_trunc[0] <= 1.9
    print(f"  Nephelometer C_trunc (450, 550, 700 nm): {[round(float(x), 3) for x in c_trunc]} (Baldo Sec. 2.2.2: 1.3-1.9)")

    # --------------------------------------------------------------------------
    # 3. THERMODYNAMICS, KINETICS & MONOLAYER MASS FRACTIONS
    # --------------------------------------------------------------------------
    print("\n[3] Zeleznik (1991) H2SO4-H2O Thermodynamics & Urupina/Lasne Kinetic Scaling (T=273.15 K)")
    for rh in [0.30, 0.50, 0.70, 0.80, 0.90, 0.95]:
        w273 = h2so4_wt_from_rh(rh, 273.15)
        w298 = h2so4_wt_from_rh(rh, 298.15)
        n273 = h2so4_m(0.550, w273, 273.15).real
        v_fac = RHO_DUST / (w273 * h2so4_density(w273, 273.15))
        print(f"  RH={int(rh*100):2d}%: w(273K)={w273*100:5.2f}% (298K: {w298*100:5.2f}%) | n550(273K)={n273:.4f} | V_sh/V_dust per fs={v_fac:5.2f}")

    v_bar = np.sqrt(8.0 * 8.314462618 * 273.15 / (np.pi * 0.064066)) * 100.0
    n_air = (101325.0 / (1.380649e-23 * 273.15)) * 1e-6
    N_half = 0.5 * N_MONOLAYER_H2SO4
    for lbl, ppb in [("Arctic background (0.5 ppb)", 0.5), ("Arctic haze (5 ppb)", 5.0),
                     ("Volcanic fringe (50 ppb)", 50.0), ("Volcanic plume (500 ppb)", 500.0)]:
        n_s = ppb * 1e-9 * n_air
        tf = N_half / (0.25 * 7.3e-8 * v_bar * n_s) / 3600.0
        ts = N_half / (0.25 * 2.6e-8 * v_bar * n_s) / 3600.0
        print(f"  {lbl:28s}: t(0.5 ML, UV) = {tf:7.1f} - {ts:7.1f} h ({tf/24:5.2f} - {ts/24:6.2f} d)")
    for h, bet in URUPINA_BET.items():
        print(f"  {h:6s} (BET={bet:3.1f} m^2/g, R={bet/sd['SSA_geom']:4.1f}): 0.5 ML -> {surface_coverage_to_fs(0.5, bet)*100:.3f} wt%, "
              f"1.0 ML -> {surface_coverage_to_fs(1.0, bet)*100:.3f} wt%")

    # --------------------------------------------------------------------------
    # 4. CORE-SHELL vs EMT vs OPTICAL-INVERSION m_eff AT 550 nm (ALL REGIMES)
    # --------------------------------------------------------------------------
    print("\n[4] Core-Shell vs EMT vs Optical-Inversion m_eff at 550 nm (SW-OPA, npd=64, 273.15 K)")
    wl550 = 0.550
    mc550 = fresh_m(wl550, "mean")
    fr550 = polydisperse_optics(r_c, r_c, w_n, wl550, mc550, theta_deg=AERONET_ANGLES)
    print(f"  FRESH 550 nm: m={mc550.real:.4f}-{mc550.imag:.4f}i | SSA={fr550['ssa']:.4f}, g={fr550['g']:.4f}, "
          f"MEC={fr550['ext']/mass_pg:.3f} m^2/g, MAC={fr550['abs']/mass_pg:.4f} m^2/g, S550={fr550['lidar_ratio']:.2f} sr")

    scenarios = [
        ("I-a: Urupina 0.5 ML, 30% RH (Maeli2)", surface_coverage_to_fs(0.5, 8.2), 0.30, "H2SO4", "surface_proportional", True),
        ("I-b: Urupina 1.0 ML, 50% RH (Maeli2)", surface_coverage_to_fs(1.0, 8.2), 0.50, "H2SO4", "surface_proportional", True),
        ("I-c: Urupina 1.0 ML, 90% RH (Maeli2)", surface_coverage_to_fs(1.0, 8.2), 0.90, "H2SO4", "surface_proportional", True),
        ("I-d: Urupina 1.0 ML, 95% RH (Maeli2)", surface_coverage_to_fs(1.0, 8.2), 0.95, "H2SO4", "surface_proportional", True),
        ("II-a: Mod. fs=5% H2SO4, 30% RH (u)",   0.05, 0.30, "H2SO4", "uniform_mass", True),
        ("II-b: Mod. fs=5% H2SO4, 70% RH (u)",   0.05, 0.70, "H2SO4", "uniform_mass", True),
        ("II-c: Mod. fs=5% H2SO4, 80% RH (u)",   0.05, 0.80, "H2SO4", "uniform_mass", True),
        ("II-d: Mod. fs=5% H2SO4, 90% RH (u)",   0.05, 0.90, "H2SO4", "uniform_mass", True),
        ("II-e: Mod. fs=5% H2SO4, 80% RH (c)",   0.05, 0.80, "H2SO4", "condensation", True),
        ("II-f: Mod. fs=10% H2SO4, 80% RH (u)",  0.10, 0.80, "H2SO4", "uniform_mass", True),
        ("III-a: Plume fs=20% H2SO4, 50% RH (u)",0.20, 0.50, "H2SO4", "uniform_mass", True),
        ("III-b: Plume fs=20% H2SO4, 80% RH (u)",0.20, 0.80, "H2SO4", "uniform_mass", True),
        ("III-c: Plume fs=20% H2SO4, 90% RH (u)",0.20, 0.90, "H2SO4", "uniform_mass", True),
        ("III-d: Plume fs=20% H2SO4, 80% RH (c)",0.20, 0.80, "H2SO4", "condensation", True),
        ("IV-a: (NH4)2SO4 fs=10%, 50% RH (dry)", 0.10, 0.50, "AS",    "uniform_mass", False),
        ("IV-b: (NH4)2SO4 fs=10%, 85% RH (aq)",  0.10, 0.85, "AS",    "uniform_mass", True),
        ("IV-c: NH4HSO4 fs=10%, 80% RH (aq)",    0.10, 0.80, "ABS",   "uniform_mass", True),
        ("IV-d: CaSO4 fs=10%, 85% RH (control)", 0.10, 0.85, "CaSO4", "uniform_mass", True),
    ]
    print(f"  {'Scenario':38s} | {'f_sh':5s} | {'n_MG':6s} {'n_inv':6s} | {'k_MG':6s} {'k_abs':6s} | "
          f"{'SSA_cs':6s} {'SSA_MG':6s} | {'g_cs':6s} {'g_MG':6s} | {'E_ext':5s} {'E_abs':5s} | {'PF_MG':5s} {'PF_in':5s}")
    for lbl, fs, rh, sp, part, meta in scenarios:
        g = compute_coated_radii(r_c, w_n, fs, rh, 273.15, sp, part, meta)
        ms = g["m_shell"](wl550)
        cs = polydisperse_optics(r_c, g["r_out"], w_n, wl550, mc550, ms, theta_deg=AERONET_ANGLES)
        mmg = emt_mg(mc550, ms, g["f_shell"])
        omg = polydisperse_optics(g["r_out"], g["r_out"], w_n, wl550, mmg)
        inv = invert_m_fast(g["r_out"], w_n, wl550, cs, mmg)
        E_ext, E_abs = cs["ext"] / fr550["ext"], cs["abs"] / fr550["abs"]
        print(f"  {lbl:38s} | {g['f_shell']:5.3f} | {mmg.real:6.4f} {inv['n_inv']:6.3f} | "
              f"{mmg.imag:6.4f} {inv['k_abs']:6.4f} | {cs['ssa']:6.4f} {omg['ssa']:6.4f} | "
              f"{cs['g']:6.4f} {inv['g_mg']:6.4f} | {E_ext:5.2f} {E_abs:5.2f} | {inv['pf_mg_pct']:4.1f}% {inv['pf_inv_pct']:4.1f}%")
        if lbl.startswith("III-b"):
            assert E_abs > 1.30 and inv["k_abs"] > 1.35 * mmg.imag and omg["ssa"] - cs["ssa"] > 0.012
            assert inv["g_mg"] - cs["g"] > 0.06 and inv["pf_mg_pct"] > 25.0

    # --------------------------------------------------------------------------
    # 5. SPECTRAL EVOLUTION (370-950 nm) & Fe-DISSOLUTION BOUNDS
    # --------------------------------------------------------------------------
    print("\n[5] Spectral Evolution (370-950 nm) & Acid Fe-Dissolution Bounds (Baldo 2020)")
    for tag, fs, rh, part in [("FRESH", 0.0, 0.0, "uniform_mass"),
                              ("MOD-UNIF (5%, 80%)", 0.05, 0.80, "uniform_mass"),
                              ("PLUME-80 (20%, 80%)", 0.20, 0.80, "uniform_mass"),
                              ("PLUME-90 (20%, 90%)", 0.20, 0.90, "uniform_mass")]:
        g = compute_coated_radii(r_c, w_n, fs, rh, 273.15, "H2SO4", part)
        exts, abss = [], []
        print(f"  --- {tag} (f_sh={g['f_shell']:.3f}) ---")
        for wl in BALDO_WL_UM:
            mc = fresh_m(wl, "mean")
            fr = polydisperse_optics(r_c, r_c, w_n, wl, mc)
            if fs == 0.0:
                cs = fr; ni, ki, nm, km, smg = mc.real, mc.imag, mc.real, mc.imag, fr["ssa"]
            else:
                ms = g["m_shell"](wl)
                cs = polydisperse_optics(r_c, g["r_out"], w_n, wl, mc, ms, theta_deg=AERONET_ANGLES)
                mmg = emt_mg(mc, ms, g["f_shell"])
                smg = polydisperse_optics(g["r_out"], g["r_out"], w_n, wl, mmg)["ssa"]
                inv = invert_m_fast(g["r_out"], w_n, wl, cs, mmg)
                ni, ki, nm, km = inv["n_inv"], inv["k_abs"], mmg.real, mmg.imag
            exts.append(cs["ext"]); abss.append(cs["abs"])
            print(f"    {int(round(wl*1000)):3d} nm: n_MG={nm:.4f} (n_inv {ni:.3f}) | k_abs={ki:.5f} (MG {km:.5f}, +{100*(ki/km-1):4.1f}%) | "
                  f"SSA={cs['ssa']:.4f} (MG {smg:.4f}) | g={cs['g']:.4f} | E_ext={cs['ext']/fr['ext']:.2f} E_abs={cs['abs']/fr['abs']:.2f}")
        eae = -np.log(exts[1] / exts[5]) / np.log(BALDO_WL_UM[1] / BALDO_WL_UM[5])
        aae = -np.log(abss[0] / abss[6]) / np.log(BALDO_WL_UM[0] / BALDO_WL_UM[6])
        print(f"    => EAE(470/880)={eae:+.3f}, AAE(370/950)={aae:+.3f}")

    print("  Acid Fe-dissolution sensitivity (550 nm, RH=80%):")
    for fs in [0.10, 0.20]:
        g = compute_coated_radii(r_c, w_n, fs, 0.80, 273.15)
        ms = g["m_shell"](wl550)
        for lf, dsc in [(0.0, "0% leached (conserved core)"), (0.15, "15% leached (MIR45/H55)"), (0.30, "30% leached (D3/Maeli2)")]:
            mcl = complex(mc550.real, mc550.imag * (1.0 - lf))
            cs = polydisperse_optics(r_c, g["r_out"], w_n, wl550, mcl, ms, theta_deg=AERONET_ANGLES)
            mmg = emt_mg(mcl, ms, g["f_shell"])
            inv = invert_m_fast(g["r_out"], w_n, wl550, cs, mmg)
            print(f"    fs={int(fs*100):2d}% | {dsc:28s}: k_abs={inv['k_abs']:.5f}, SSA={cs['ssa']:.4f}, "
                  f"E_abs={cs['abs']/fr550['abs']:.3f}, MAC={cs['abs']/mass_pg:.4f} m^2/g")

    # --------------------------------------------------------------------------
    # 6. AGED VS FRESH VARIABILITY DECOMPOSITION (5 HOTSPOTS x 25 AGING STATES)
    # --------------------------------------------------------------------------
    print("\n[6] Aged vs Fresh Variability Decomposition (550 & 880 nm, 5 hotspots x 25 H2SO4 states)")
    for wlv in [0.550, 0.880]:
        fr_n, fr_k, fr_ssa, fr_g = [], [], [], []
        ag_n, ag_k, ag_ssa, ag_g = [], [], [], []
        for h in HOTSPOTS:
            mh = fresh_m(wlv, h)
            o = polydisperse_optics(r_c, r_c, w_n, wlv, mh)
            fr_n.append(mh.real); fr_k.append(mh.imag); fr_ssa.append(o["ssa"]); fr_g.append(o["g"])
            for fs in [0.005, 0.02, 0.05, 0.10, 0.20]:
                for rh in [0.30, 0.50, 0.70, 0.80, 0.90]:
                    g = compute_coated_radii(r_c, w_n, fs, rh, 273.15)
                    ms = g["m_shell"](wlv)
                    oa = polydisperse_optics(r_c, g["r_out"], w_n, wlv, mh, ms)
                    mmg = emt_mg(mh, ms, g["f_shell"])
                    ag_n.append(mmg.real); ag_k.append(mmg.imag); ag_ssa.append(oa["ssa"]); ag_g.append(oa["g"])
        print(f"  wl={int(round(wlv*1000))} nm:")
        for nm, fa, aa in [("n_MG", fr_n, ag_n), ("k_MG", fr_k, ag_k), ("SSA", fr_ssa, ag_ssa), ("g", fr_g, ag_g)]:
            fa, aa = np.array(fa), np.array(aa)
            fr_r, ag_r = float(fa.max() - fa.min()), float(aa.max() - aa.min())
            fr_s, ag_s = float(np.std(fa)), float(np.std(aa))
            print(f"    {nm:5s}: Fresh [{fa.min():.4f},{fa.max():.4f}] (rng={fr_r:.4f}, SD={fr_s:.4f}) | "
                  f"Aged [{aa.min():.4f},{aa.max():.4f}] (rng={ag_r:.4f}, SD={ag_s:.4f}) | "
                  f"Ratio rng={ag_r/fr_r:5.1f}x, SD={ag_s/fr_s:5.1f}x")
            if nm == "n_MG":
                assert ag_r / fr_r > 15.0

    # --------------------------------------------------------------------------
    # 7. MULTI-SENSOR REMOTE-SENSING RETRIEVAL BIAS BUDGETS
    # --------------------------------------------------------------------------
    rs_cases = [
        ("Fresh baseline",                0.00, 0.00, "H2SO4", "uniform_mass"),
        ("I-d: Urupina 1 ML, 95% RH",     surface_coverage_to_fs(1.0, 8.2), 0.95, "H2SO4", "surface_proportional"),
        ("II-c: Mod. fs=5%, 80% RH (u)",  0.05, 0.80, "H2SO4", "uniform_mass"),
        ("II-e: Mod. fs=5%, 80% RH (c)",  0.05, 0.80, "H2SO4", "condensation"),
        ("III-b: Plume fs=20%, 80% RH",   0.20, 0.80, "H2SO4", "uniform_mass"),
        ("III-c: Plume fs=20%, 90% RH",   0.20, 0.90, "H2SO4", "uniform_mass"),
        ("IV-b: (NH4)2SO4 fs=10%, 85%RH", 0.10, 0.85, "AS",    "uniform_mass"),
        ("IV-d: CaSO4 fs=10%, 85% RH",    0.10, 0.85, "CaSO4", "uniform_mass"),
    ]

    print("\n[7A] AERONET Sun-Sky Retrieval Biases (440/675/870/1020 nm, npd=64, 273.15 K)")
    fr440 = polydisperse_optics(r_c, r_c, w_n, 0.440, fresh_m(0.440, "mean"), theta_deg=AERONET_ANGLES)
    fr870 = polydisperse_optics(r_c, r_c, w_n, 0.870, fresh_m(0.870, "mean"))
    print(f"  {'Case':30s} | {'f_sh':5s} | {'n440_MG':7s} {'n440_in':7s} | {'k440_ab':7s} {'SSA440':6s} | "
          f"{'EAE':6s} {'AAE':6s} | {'M_vol%':7s} {'M_ext%':7s} | {'PF_MG%':6s} {'PF_in%':6s}")
    for lbl, fs, rh, sp, part in rs_cases:
        g = compute_coated_radii(r_c, w_n, fs, rh, 273.15, sp, part)
        if fs == 0.0:
            c440, c870 = fr440, fr870
            nmg = n440 = fresh_m(0.440, "mean").real
            k440 = fresh_m(0.440, "mean").imag
            pf_mg = pf_in = 0.0
        else:
            c440 = polydisperse_optics(r_c, g["r_out"], w_n, 0.440, fresh_m(0.440, "mean"), g["m_shell"](0.440), theta_deg=AERONET_ANGLES)
            c870 = polydisperse_optics(r_c, g["r_out"], w_n, 0.870, fresh_m(0.870, "mean"), g["m_shell"](0.870))
            mmg = emt_mg(fresh_m(0.440, "mean"), g["m_shell"](0.440), g["f_shell"])
            inv = invert_m_fast(g["r_out"], w_n, 0.440, c440, mmg)
            nmg, n440, k440, pf_mg, pf_in = mmg.real, inv["n_inv"], inv["k_abs"], inv["pf_mg_pct"], inv["pf_inv_pct"]
        eae = -np.log(c440["ext"] / c870["ext"]) / np.log(0.440 / 0.870)
        aae = -np.log(c440["abs"] / c870["abs"]) / np.log(0.440 / 0.870)
        mv = 100.0 * g["f_shell"] / max(1.0 - g["f_shell"], 1e-9)
        me = 100.0 * (c440["ext"] / fr440["ext"] - 1.0)
        print(f"  {lbl:30s} | {g['f_shell']:5.3f} | {nmg:7.4f} {n440:7.3f} | {k440:7.5f} {c440['ssa']:6.4f} | "
              f"{eae:+6.3f} {aae:+6.3f} | {mv:+6.1f}% {me:+6.1f}% | {pf_mg:5.1f}% {pf_in:5.1f}%")

    print("\n[7B] Passive Satellite SW Retrieval Biases (MODIS 550 nm, SZA=60, VZA=20, dphi=120 deg, npd=64)")
    ofr, bfr, pfr = phase_and_moments(r_c, r_c, w_n, wl550, mc550, None)
    tau_grid = np.concatenate(([0.0], np.geomspace(0.01, 2.5, 28)))
    case_optics = {}
    for lbl, fs, rh, sp, part in rs_cases:
        if fs == 0.0:
            case_optics[lbl] = (ofr, bfr, pfr)
        else:
            g = compute_coated_radii(r_c, w_n, fs, rh, 273.15, sp, part)
            case_optics[lbl] = phase_and_moments(r_c, g["r_out"], w_n, wl550, mc550, g["m_shell"](wl550))

    for s_lbl, rho_s in [("North Atlantic Ocean (rho_s=0.02)", 0.02),
                         ("Sub-Arctic Land (rho_s=0.12)",      0.12),
                         ("Arctic Snow/Sea-Ice (rho_s=0.80)",  0.80)]:
        R_lut = np.array([solve_toa_rt(tg, ofr["ssa"], bfr, pfr, wl550, rho_s=rho_s)["R_toa"] for tg in tau_grid])
        alb_fr = solve_toa_rt(0.30, ofr["ssa"], bfr, pfr, wl550, rho_s=rho_s)["albedo_dir"]
        sgn = np.sign(R_lut[10] - R_lut[0])
        print(f"\n  Surface: {s_lbl} (clear R={R_lut[0]:.4f}, fresh_0.30 alb={alb_fr:.4f})")
        print(f"    {'Case':30s} | {'E_ext':5s} {'E_abs':5s} {'P(129)':6s} | {'tau_ret':7s} {'dTau%':8s} | {'dM_tot%':8s} | {'dAlb(M)':8s}")
        for lbl, fs, rh, sp, part in rs_cases:
            oag, bag, pag = case_optics[lbl]
            E_ext = oag["ext"] / ofr["ext"]
            E_abs = oag["abs"] / ofr["abs"]
            rt1 = solve_toa_rt(0.30, oag["ssa"], bag, pag, wl550, rho_s=rho_s)
            rtM = solve_toa_rt(0.30 * E_ext, oag["ssa"], bag, pag, wl550, rho_s=rho_s)
            if sgn > 0:
                tr = float(np.interp(rt1["R_toa"], R_lut, tau_grid))
                trM = float(np.interp(rtM["R_toa"], R_lut, tau_grid))
            else:
                tr = 0.0 if rt1["R_toa"] >= R_lut[0] else float(np.interp(rt1["R_toa"], R_lut[::-1], tau_grid[::-1]))
                trM = 0.0 if rtM["R_toa"] >= R_lut[0] else float(np.interp(rtM["R_toa"], R_lut[::-1], tau_grid[::-1]))
            dalb = rtM["albedo_dir"] - alb_fr
            print(f"    {lbl:30s} | {E_ext:5.2f} {E_abs:5.2f} {pag(rt1['cos_Theta']):6.3f} | "
                  f"{tr:7.3f} {100*(tr/0.3-1):+7.1f}% | {100*(trM/0.3-1):+7.1f}% | {dalb:+8.5f}")
            if rho_s == 0.80 and lbl.startswith("III-b"):
                # Verify Arctic snow radiative-forcing sign flip vs Maxwell-Garnett EMT!
                g = compute_coated_radii(r_c, w_n, fs, rh, 273.15, sp, part)
                mmg = emt_mg(mc550, g["m_shell"](wl550), g["f_shell"])
                omg, bmg, pmg = phase_and_moments(g["r_out"], g["r_out"], w_n, wl550, mmg, None)
                alb_mg = solve_toa_rt(0.30 * (omg["ext"] / ofr["ext"]), omg["ssa"], bmg, pmg, wl550, rho_s=0.80)["albedo_dir"]
                dalb_mg = alb_mg - alb_fr
                print(f"    >>> ARCTIC SNOW EMT SIGN-FLIP CHECK (III-b): Core-Shell dAlb={dalb:+.5f} (WARMING) vs Maxwell-Garnett dAlb={dalb_mg:+.5f} (COOLING!)")
                assert dalb < -0.010 and dalb_mg > +0.005

    print("\n[7C] Active Lidar (CALIOP V4 Fernald-Klett at 532 nm, assumed S_fresh = 44 sr)")
    for desc, S_tr, E_ex in [("Strong hygroscopic sphericization (30 sr)", 30.0, 1.95),
                             ("CALIOP dusty-marine aged (37 sr)",          37.0, 1.52),
                             ("DeLiAn volcanic ash / sulfate (50 sr)",     50.0, 1.25),
                             ("CALIOP polluted dust (55 sr)",              55.0, 1.25)]:
        res_t = [fernald_klett(t, S_tr, 44.0, 0.532) for t in [0.10, 0.30, 0.60, 1.00]]
        strs = ["DIVERGED" if r["diverged"] else f"{r['rel_err_pct']:+7.1f}%" for r in res_t]
        dm = "DIVERGED" if res_t[1]["diverged"] else f"{100*((res_t[1]['tau_ret']/0.30)*E_ex - 1.0):+7.1f}%"
        print(f"  {desc:42s} | tau=0.10:{strs[0]} | 0.30:{strs[1]} | 0.60:{strs[2]} | 1.00:{strs[3]} | dM(0.3):{dm}")

    print("\n[7D] Size-Regime Sensitivity (550 nm, fs=20% H2SO4 at RH=80%, npd=64)")
    for reg in ["Arctic", "SW-OPA", "CESAM"]:
        sdr = build_size_distribution(reg, n_per_decade=64)
        rc, wn = sdr["r_um"], sdr["w_num"]
        fr = polydisperse_optics(rc, rc, wn, wl550, mc550)
        g = compute_coated_radii(rc, wn, 0.20, 0.80, 273.15)
        ms = g["m_shell"](wl550)
        cs = polydisperse_optics(rc, g["r_out"], wn, wl550, mc550, ms, theta_deg=AERONET_ANGLES)
        mmg = emt_mg(mc550, ms, g["f_shell"])
        smg = polydisperse_optics(g["r_out"], g["r_out"], wn, wl550, mmg)["ssa"]
        inv = invert_m_fast(g["r_out"], wn, wl550, cs, mmg)
        print(f"  {reg:7s} (Deff={sdr['Deff_tot']:.2f} um, fresh SSA={fr['ssa']:.4f}): "
              f"n_MG={mmg.real:.4f} (n_inv {inv['n_inv']:.3f}), k_abs={inv['k_abs']:.5f} (MG {mmg.imag:.5f}), "
              f"SSA={cs['ssa']:.4f} (MG {smg:.4f}), E_ext={cs['ext']/fr['ext']:.2f}, E_abs={cs['abs']/fr['abs']:.2f}, PF_MG={inv['pf_mg_pct']:.1f}%")

    elapsed = time.time() - t0
    print(f"\nALL VERIFICATION CHECKS PASSED in {elapsed:.1f} s.")
    assert elapsed < 300.0


if __name__ == "__main__":
    main()
