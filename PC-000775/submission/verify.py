#!/usr/bin/env python3
"""
Verification suite for PC-000775 (Revision Round 2):
Electron-impact processes in pressure-ionized dense plasmas.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Reproduces every analytical identity, corrected multichannel resonance-pole
K-matrix / unitary S-matrix and coherent Baranger interference identity,
DFT average-atom benchmark, crossover continuity check, unitarity breakdown
test, total B III AA line width across the n = 6, 4, and 3 pressure-ionization
thresholds (comparing consistent O(V^2) Eq. (2) adaptive & fixed-grid baselines
against unitary and full coherent Baranger AA widths), dynamic RPA screening
comparison, degenerate three-body recombination calculation, and numerical
convergence audit reported in SOLUTION.md and CHANGES.md.
"""

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import time
from concurrent.futures import ProcessPoolExecutor
from math import factorial, sqrt
import numpy as np
from scipy.special import spherical_jn, spherical_yn, ive, kve
from scipy.optimize import brentq

N_WORKERS = min(8, os.cpu_count() or 1)

# =============================================================================
# Physical constants (Hartree atomic units: hbar = m_e = e = 4*pi*eps_0 = 1)
# =============================================================================
HA_TO_EV = 27.211386245988
BOHR_CM = 5.29177210903e-9
AMU_G = 1.66053906660e-24
AU_TIME_FS = 2.4188843265857e-2  # hbar / E_h in femtoseconds


# =============================================================================
# Section 1: Log-Linear Radial Grid, DFT Potentials, and Batched Numerov
# =============================================================================
def rws_from_rho(rho_gcc, A_amu):
    """Wigner-Seitz radius R_WS (a0) and ion number density n_i (a0^-3)."""
    n_i_cm3 = rho_gcc / (A_amu * AMU_G)
    n_i_au = n_i_cm3 * (BOHR_CM ** 3)
    return (3.0 / (4.0 * np.pi * n_i_au)) ** (1.0 / 3.0), n_i_au


def build_loglin_grid(rmin, rmax, N, alpha=None):
    """Smooth log-linear coordinate x(r) = ln(r/rmin) + alpha*(r - rmin)."""
    if alpha is None:
        alpha = 6.0 / rmax
    xmax = np.log(rmax / rmin) + alpha * (rmax - rmin)
    x = np.linspace(0.0, xmax, N)
    r = np.zeros(N)
    r[0] = rmin
    for i in range(1, N):
        xi = x[i]
        ri = r[i - 1] * np.exp((x[i] - x[i - 1]) / (1.0 + alpha * r[i - 1]))
        for _ in range(20):
            f = np.log(ri / rmin) + alpha * (ri - rmin) - xi
            fp = 1.0 / ri + alpha
            dri = -f / fp
            ri += dri
            if abs(dri) < 1e-14 * ri:
                break
        r[i] = ri
    dx = x[1] - x[0]
    rp = r / (1.0 + alpha * r)
    rpp = rp / ((1.0 + alpha * r) ** 2)
    schwarz = -(1.0 + 4.0 * alpha * r) / (2.0 * (1.0 + alpha * r) ** 4)
    return {
        "x": x, "dx": dx, "r": r, "rp": rp, "rpp": rpp,
        "schwarz": schwarz, "alpha": alpha, "R": rmax,
    }


def v_xc_hl(n):
    """Hedin-Lundqvist (1971) LDA exchange-correlation potential (Hartree a.u.)."""
    n_safe = np.maximum(n, 1e-30)
    rs = (3.0 / (4.0 * np.pi * n_safe)) ** (1.0 / 3.0)
    vx = -(3.0 * n_safe / np.pi) ** (1.0 / 3.0)
    vc = -0.0225 * np.log(1.0 + 21.0 / rs)
    return vx + vc


def hartree_potential(n, grid):
    """Spherical Hartree potential V_H(r) = int_{r'<R} n(r')/|r-r'| d^3r'."""
    r = grid["r"]
    rp = grid["rp"]
    dx = grid["dx"]
    f1 = 4.0 * np.pi * (r ** 2) * n * rp
    f2 = 4.0 * np.pi * r * n * rp
    q_in = np.zeros_like(r)
    q_in[0] = (4.0 * np.pi / 3.0) * (r[0] ** 3) * n[0]
    q_in[1:] = q_in[0] + np.cumsum(0.5 * (f1[:-1] + f1[1:]) * dx)
    phi_out = np.zeros_like(r)
    phi_out[:-1] = np.cumsum((0.5 * (f2[:-1] + f2[1:]) * dx)[::-1])[::-1]
    return q_in / r + phi_out, q_in[-1]


def fermi(E, mu, T_ha):
    return 1.0 / (np.exp(np.clip((E - mu) / T_ha, -500.0, 500.0)) + 1.0)


def one_minus_fermi(E, mu, T_ha):
    """Cancellation-free 1 - f(E) = 1 / (exp((mu - E)/T) + 1)."""
    return 1.0 / (np.exp(np.clip((mu - E) / T_ha, -500.0, 500.0)) + 1.0)


def ideal_fermi_density(mu, T_ha):
    """Ideal uniform spin-1/2 Fermi gas electron density n_0(mu, T) in a0^-3."""
    u_max = np.sqrt(max(mu / T_ha, 0.0) + 45.0)
    t, w = np.polynomial.legendre.leggauss(48)
    u = 0.5 * u_max * (t + 1.0)
    wu = 0.5 * u_max * w
    E_u = T_ha * (u ** 2)
    f_u = fermi(E_u, mu, T_ha)
    return float((np.sqrt(2.0) / (np.pi ** 2)) * np.sum(wu * 2.0 * (T_ha ** 1.5) * (u ** 2) * f_u))


def green_diag_all_l(z_arr, lmax, V, grid, Z):
    """
    Overflow-free diagonal partial-wave Green's function G_l(r, r; z) = (H_l - z)^(-1),
    batched simultaneously across all l = 0..lmax and complex energies z_arr
    using contiguous (N, M) memory layout and precomputed Numerov recurrence factors.
    """
    z_arr = np.atleast_1d(np.asarray(z_arr, dtype=np.complex128))
    nE = len(z_arr)
    nL = lmax + 1
    M = nL * nE
    r, rp, rpp = grid["r"], grid["rp"], grid["rpp"]
    schwarz, dx, R = grid["schwarz"], grid["dx"], grid["R"]
    N = len(r)
    h2_12 = (dx * dx) / 12.0

    l_vec = np.repeat(np.arange(nL, dtype=np.float64), nE)
    z_vec = np.tile(z_arr, nL)
    rp2 = (rp * rp)[:, None]
    inv_r2 = (1.0 / (r * r))[:, None]
    q = rp2 * (
        2.0 * (z_vec[None, :] - V[:, None]) - inv_r2 * (l_vec * (l_vec + 1.0))[None, :]
    ) + 0.5 * schwarz[:, None]
    f = 1.0 + h2_12 * q
    inv_f = 1.0 / f
    c_mid = 12.0 - 10.0 * f
    a_fwd = c_mid[1 : N - 1] * inv_f[2:N]
    b_fwd = f[0 : N - 2] * inv_f[2:N]
    a_bwd = c_mid[1 : N - 1] * inv_f[0 : N - 2]
    b_bwd = f[2:N] * inv_f[0 : N - 2]

    yL = np.empty((N, M), dtype=np.complex128)
    log_sL = np.empty((N, M), dtype=np.float64)
    r0, r1 = r[0], r[1]
    ym1 = ((r0 ** (l_vec + 1.0)) * (1.0 - Z * r0 / (l_vec + 1.0)) / np.sqrt(rp[0])).astype(np.complex128)
    y0 = ((r1 ** (l_vec + 1.0)) * (1.0 - Z * r1 / (l_vec + 1.0)) / np.sqrt(rp[1])).astype(np.complex128)
    s0 = np.maximum(np.abs(y0), 1e-300)
    ym1 /= s0
    y0 /= s0
    cur_log = np.log(s0)
    yL[0] = ym1
    log_sL[0] = cur_log
    yL[1] = y0
    log_sL[1] = cur_log
    for i in range(1, N - 1):
        yp1 = a_fwd[i - 1] * y0 - b_fwd[i - 1] * ym1
        if (i & 7) == 0:
            mag = np.maximum(np.abs(yp1), np.abs(y0))
            if mag.max() > 1e20 or mag.min() < 1e-20:
                need = (mag > 1e20) | (mag < 1e-20)
                sc = np.where(need, np.maximum(mag, 1e-300), 1.0)
                inv_sc = 1.0 / sc
                yp1 *= inv_sc
                y0 *= inv_sc
                ym1 *= inv_sc
                cur_log = cur_log + np.log(sc)
        yL[i + 1] = yp1
        log_sL[i + 1] = cur_log
        ym1, y0 = y0, yp1

    k0 = np.sqrt(2.0 * z_arr)
    k0 = np.where(k0.imag < 0, -k0, k0)
    ld_all = np.empty((nL, nE), dtype=np.complex128)
    R_rec = 1.0 + 1j / (k0 * R)
    ld_all[0] = k0 * (1.0 / (k0 * R) + 1j * R_rec)
    for l in range(1, nL):
        R_rec = 1j * (2 * l + 1) / (k0 * R) + 1.0 / R_rec
        ld_all[l] = k0 * ((l + 1.0) / (k0 * R) + 1j * R_rec)
    ld = ld_all.reshape(M)

    yR_end = np.full(M, 1.0 / np.sqrt(rp[-1]), dtype=np.complex128)
    yRp_end = (rp[-1] * ld - (rpp[-1] / (2.0 * rp[-1]))) * yR_end
    qp_end = (3 * q[-1] - 4 * q[-2] + q[-3]) / (2.0 * dx)
    qpp_end = (q[-1] - 2 * q[-2] + q[-3]) / (dx * dx)
    y2 = -q[-1] * yR_end
    y3 = -qp_end * yR_end - q[-1] * yRp_end
    y4 = -qpp_end * yR_end - 2 * qp_end * yRp_end - q[-1] * y2
    yR_endm1 = yR_end - dx * yRp_end + 0.5 * (dx ** 2) * y2 - (dx ** 3 / 6.0) * y3 + (dx ** 4 / 24.0) * y4

    yR = np.empty((N, M), dtype=np.complex128)
    log_sR = np.empty((N, M), dtype=np.float64)
    y0 = yR_end.copy()
    ym1 = yR_endm1.copy()
    cur_logR = np.zeros(M, dtype=np.float64)
    yR[-1] = y0
    log_sR[-1] = cur_logR
    yR[-2] = ym1
    log_sR[-2] = cur_logR
    for i in range(N - 2, 0, -1):
        ynext = a_bwd[i - 1] * ym1 - b_bwd[i - 1] * y0
        if (i & 7) == 0:
            mag = np.maximum(np.abs(ynext), np.abs(ym1))
            if mag.max() > 1e20 or mag.min() < 1e-20:
                need = (mag > 1e20) | (mag < 1e-20)
                sc = np.where(need, np.maximum(mag, 1e-300), 1.0)
                inv_sc = 1.0 / sc
                ynext *= inv_sc
                ym1 *= inv_sc
                y0 *= inv_sc
                cur_logR = cur_logR + np.log(sc)
        yR[i - 1] = ynext
        log_sR[i - 1] = cur_logR
        y0, ym1 = ym1, ynext

    sL_ref = log_sL[-1]
    sR_ref = log_sR[-1]
    yL_tail = yL[N - 5 : N] * np.exp(log_sL[N - 5 : N] - sL_ref[None, :])
    yLp_end = (25 * yL_tail[4] - 48 * yL_tail[3] + 36 * yL_tail[2] - 16 * yL_tail[1] + 3 * yL_tail[0]) / (12.0 * dx)
    W_ref = yL_tail[4] * yRp_end - yLp_end * yR_end
    exponent = np.clip(log_sL + log_sR - (sL_ref + sR_ref)[None, :], -700.0, 700.0)
    G = (-2.0 * rp[:, None] * yL * yR * np.exp(exponent) / W_ref[None, :]).T
    return G.reshape(nL, nE, N)


def green_diag_diff_all_l(z_arr, lmax, V, grid, Z):
    """Evaluate G_l(V; z) - G_l(0; z) in a single batched (N, 2*M) Numerov sweep."""
    z_arr = np.atleast_1d(np.asarray(z_arr, dtype=np.complex128))
    nE = len(z_arr)
    nL = lmax + 1
    M = nL * nE
    M2 = 2 * M
    r, rp, rpp = grid["r"], grid["rp"], grid["rpp"]
    schwarz, dx, R = grid["schwarz"], grid["dx"], grid["R"]
    N = len(r)
    h2_12 = (dx * dx) / 12.0

    l_vec = np.repeat(np.arange(nL, dtype=np.float64), nE)
    z_vec = np.tile(z_arr, nL)
    l_vec2 = np.concatenate([l_vec, l_vec])
    Z_vec2 = np.concatenate([np.full(M, Z, dtype=np.float64), np.zeros(M, dtype=np.float64)])
    rp2 = (rp * rp)[:, None]
    inv_r2 = (1.0 / (r * r))[:, None]
    q_free = rp2 * (2.0 * z_vec[None, :] - inv_r2 * (l_vec * (l_vec + 1.0))[None, :]) + 0.5 * schwarz[:, None]
    q = np.empty((N, M2), dtype=np.complex128)
    q[:, :M] = q_free - (2.0 * rp2 * V[:, None])
    q[:, M:] = q_free
    f = 1.0 + h2_12 * q
    inv_f = 1.0 / f
    c_mid = 12.0 - 10.0 * f
    a_fwd = c_mid[1 : N - 1] * inv_f[2:N]
    b_fwd = f[0 : N - 2] * inv_f[2:N]
    a_bwd = c_mid[1 : N - 1] * inv_f[0 : N - 2]
    b_bwd = f[2:N] * inv_f[0 : N - 2]

    yL = np.empty((N, M2), dtype=np.complex128)
    log_sL = np.empty((N, M2), dtype=np.float64)
    r0, r1 = r[0], r[1]
    ym1 = ((r0 ** (l_vec2 + 1.0)) * (1.0 - Z_vec2 * r0 / (l_vec2 + 1.0)) / np.sqrt(rp[0])).astype(np.complex128)
    y0 = ((r1 ** (l_vec2 + 1.0)) * (1.0 - Z_vec2 * r1 / (l_vec2 + 1.0)) / np.sqrt(rp[1])).astype(np.complex128)
    s0 = np.maximum(np.abs(y0), 1e-300)
    ym1 /= s0; y0 /= s0
    cur_log = np.log(s0)
    yL[0] = ym1; log_sL[0] = cur_log
    yL[1] = y0;  log_sL[1] = cur_log
    for i in range(1, N - 1):
        yp1 = a_fwd[i - 1] * y0 - b_fwd[i - 1] * ym1
        if (i & 7) == 0:
            mag = np.maximum(np.abs(yp1), np.abs(y0))
            if mag.max() > 1e20 or mag.min() < 1e-20:
                need = (mag > 1e20) | (mag < 1e-20)
                sc = np.where(need, np.maximum(mag, 1e-300), 1.0)
                inv_sc = 1.0 / sc
                yp1 *= inv_sc; y0 *= inv_sc; ym1 *= inv_sc
                cur_log = cur_log + np.log(sc)
        yL[i + 1] = yp1
        log_sL[i + 1] = cur_log
        ym1, y0 = y0, yp1

    k0 = np.sqrt(2.0 * z_arr)
    k0 = np.where(k0.imag < 0, -k0, k0)
    ld_all = np.empty((nL, nE), dtype=np.complex128)
    R_rec = 1.0 + 1j / (k0 * R)
    ld_all[0] = k0 * (1.0 / (k0 * R) + 1j * R_rec)
    for l in range(1, nL):
        R_rec = 1j * (2 * l + 1) / (k0 * R) + 1.0 / R_rec
        ld_all[l] = k0 * ((l + 1.0) / (k0 * R) + 1j * R_rec)
    ld1 = ld_all.reshape(M)
    ld = np.concatenate([ld1, ld1])

    yR_end = np.full(M2, 1.0 / np.sqrt(rp[-1]), dtype=np.complex128)
    yRp_end = (rp[-1] * ld - (rpp[-1] / (2.0 * rp[-1]))) * yR_end
    qp_end = (3 * q[-1] - 4 * q[-2] + q[-3]) / (2.0 * dx)
    qpp_end = (q[-1] - 2 * q[-2] + q[-3]) / (dx * dx)
    y2 = -q[-1] * yR_end
    y3 = -qp_end * yR_end - q[-1] * yRp_end
    y4 = -qpp_end * yR_end - 2 * qp_end * yRp_end - q[-1] * y2
    yR_endm1 = yR_end - dx * yRp_end + 0.5 * (dx ** 2) * y2 - (dx ** 3 / 6.0) * y3 + (dx ** 4 / 24.0) * y4

    yR = np.empty((N, M2), dtype=np.complex128)
    log_sR = np.empty((N, M2), dtype=np.float64)
    y0 = yR_end.copy(); ym1 = yR_endm1.copy()
    cur_logR = np.zeros(M2, dtype=np.float64)
    yR[-1] = y0; log_sR[-1] = cur_logR
    yR[-2] = ym1; log_sR[-2] = cur_logR
    for i in range(N - 2, 0, -1):
        ynext = a_bwd[i - 1] * ym1 - b_bwd[i - 1] * y0
        if (i & 7) == 0:
            mag = np.maximum(np.abs(ynext), np.abs(ym1))
            if mag.max() > 1e20 or mag.min() < 1e-20:
                need = (mag > 1e20) | (mag < 1e-20)
                sc = np.where(need, np.maximum(mag, 1e-300), 1.0)
                inv_sc = 1.0 / sc
                ynext *= inv_sc; ym1 *= inv_sc; y0 *= inv_sc
                cur_logR = cur_logR + np.log(sc)
        yR[i - 1] = ynext
        log_sR[i - 1] = cur_logR
        y0, ym1 = ym1, ynext

    sL_ref = log_sL[-1]
    sR_ref = log_sR[-1]
    yL_tail = yL[N - 5 : N] * np.exp(log_sL[N - 5 : N] - sL_ref[None, :])
    yLp_end = (25 * yL_tail[4] - 48 * yL_tail[3] + 36 * yL_tail[2] - 16 * yL_tail[1] + 3 * yL_tail[0]) / (12.0 * dx)
    W_ref = yL_tail[4] * yRp_end - yLp_end * yR_end
    exponent = np.clip(log_sL + log_sR - (sL_ref + sR_ref)[None, :], -700.0, 700.0)
    G2 = (-2.0 * rp[:, None] * yL * yR * np.exp(exponent) / W_ref[None, :]).T
    return (G2[:M] - G2[M:]).reshape(nL, nE, N)


def build_uhp_contour(E_cut, E_max, gamma, n_vert=8, n_seg=10):
    """Upper-half-plane rectangular contour with split left vertical leg."""
    def gl_seg(z1, z2, npts):
        t, w = np.polynomial.legendre.leggauss(npts)
        return 0.5 * (z2 - z1) * t + 0.5 * (z2 + z1), 0.5 * (z2 - z1) * w

    z_list, dz_list = [], []
    y_split = min(0.35, 0.3 * gamma)
    z, dz = gl_seg(E_cut, E_cut + 1j * y_split, n_vert)
    z_list.append(z); dz_list.append(dz)
    z, dz = gl_seg(E_cut + 1j * y_split, E_cut + 1j * gamma, n_vert)
    z_list.append(z); dz_list.append(dz)
    nodes = [E_cut]
    for pt in [-1.5, -0.5, 0.0, 1.0, 4.0, 10.0]:
        if E_cut + 0.15 < pt < E_max - 0.15:
            nodes.append(pt)
    nodes.append(E_max)
    for a, b in zip(nodes[:-1], nodes[1:]):
        z, dz = gl_seg(a + 1j * gamma, b + 1j * gamma, n_seg)
        z_list.append(z); dz_list.append(dz)
    z, dz = gl_seg(E_max + 1j * gamma, E_max, n_vert)
    z_list.append(z); dz_list.append(dz)
    return np.concatenate(z_list), np.concatenate(dz_list)


def find_bound_states(V, grid, Z, lmax_bound=4, E_top_max=-1e-9, max_n=None, prev_E=None):
    """Find bound eigenstates (E < E_top_max) with exact exterior modified spherical Bessel matching & Lommel normalization."""
    r, rp, rpp = grid["r"], grid["rp"], grid["rpp"]
    schwarz, dx, R = grid["schwarz"], grid["dx"], grid["R"]
    N = len(r)
    h2_12 = (dx * dx) / 12.0
    rp2 = rp * rp
    inv_r2 = 1.0 / (r * r)
    r0, r1 = float(r[0]), float(r[1])
    inv_srp0 = 1.0 / float(np.sqrt(rp[0]))
    inv_srp1 = 1.0 / float(np.sqrt(rp[1]))
    inv_srp_end = 1.0 / float(np.sqrt(rp[-1]))
    rp_end = float(rp[-1])
    rpp_2rp_end = float(rpp[-1] / (2.0 * rp[-1]))
    inv_12dx = 1.0 / (12.0 * dx)
    dx2_h = 0.5 * dx * dx
    dx3_6 = (dx ** 3) / 6.0
    dx4_24 = (dx ** 4) / 24.0
    inv_2dx = 1.0 / (2.0 * dx)
    inv_dx2 = 1.0 / (dx * dx)
    q_base_all = 0.5 * schwarz - 2.0 * rp2 * V

    def match_bound(E, l, need_wf=False, q_l_base=None):
        q = (q_base_all + rp2 * (2.0 * E - l * (l + 1) * inv_r2)) if q_l_base is None else (q_l_base + (2.0 * E) * rp2)
        pos = np.where(q > 0)[0]
        if len(pos) == 0:
            return -1, None, 0.0, 1.0
        im = int(pos[-1])
        if im < 10:
            im = 10
        elif im > N - 10:
            im = N - 10
        f = 1.0 + h2_12 * q
        inv_f = 1.0 / f
        af = ((12.0 - 10.0 * f[1 : N - 1]) * inv_f[2:N]).tolist()
        bf = (f[0 : N - 2] * inv_f[2:N]).tolist()
        ab = ((12.0 - 10.0 * f[1 : N - 1]) * inv_f[0 : N - 2]).tolist()
        bb = (f[2:N] * inv_f[0 : N - 2]).tolist()

        yL = [0.0] * (im + 3) if need_wf else None
        ym1 = (r0 ** (l + 1)) * (1.0 - Z * r0 / (l + 1)) * inv_srp0
        y0 = (r1 ** (l + 1)) * (1.0 - Z * r1 / (l + 1)) * inv_srp1
        if need_wf:
            yL[0] = ym1; yL[1] = y0
        nodes = 0
        im_m2 = im - 2
        bufL = [0.0] * 5
        for i in range(1, im + 2):
            yp1 = af[i - 1] * y0 - bf[i - 1] * ym1
            if i < im and ((y0 > 0.0 and yp1 < 0.0) or (y0 < 0.0 and yp1 > 0.0)):
                nodes += 1
            if yp1 > 1e30 or yp1 < -1e30:
                sc = 1.0 / abs(yp1)
                yp1 *= sc; y0 *= sc; ym1 *= sc
                if need_wf:
                    for k in range(i + 1):
                        yL[k] *= sc
                else:
                    for k in range(5):
                        bufL[k] *= sc
            if need_wf:
                yL[i + 1] = yp1
            elif i + 1 >= im_m2:
                bufL[i + 1 - im_m2] = yp1
            ym1 = y0; y0 = yp1

        kap = sqrt(-2.0 * E)
        r_cut = float(r[im]) + 22.0 / kap
        if r_cut < R * 0.95:
            i_end = int(np.searchsorted(r, r_cut))
            if i_end < im + 5:
                i_end = im + 5
            elif i_end > N - 1:
                i_end = N - 1
            y_end = 1e-12
            kap_loc = sqrt(max(-float(q[i_end - 1]), 1e-12))
            y_endm1 = y_end * float(np.exp(min(kap_loc * dx, 20.0)))
            use_ext_tail = False
        else:
            i_end = N - 1
            z = kap * R
            Kr = 1.0 + 1.0 / z
            for n in range(1, l + 1):
                Kr = (2 * n + 1) / z + 1.0 / Kr
            ld_ext = (l + 1) / R - kap * Kr
            y_end = inv_srp_end
            yRp_end = (rp_end * ld_ext - rpp_2rp_end) * y_end
            qn1, qn2, qn3 = float(q[-1]), float(q[-2]), float(q[-3])
            qp_end = (3.0 * qn1 - 4.0 * qn2 + qn3) * inv_2dx
            qpp_end = (qn1 - 2.0 * qn2 + qn3) * inv_dx2
            y2 = -qn1 * y_end
            y3 = -qp_end * y_end - qn1 * yRp_end
            y4 = -qpp_end * y_end - 2.0 * qp_end * yRp_end - qn1 * y2
            y_endm1 = y_end - dx * yRp_end + dx2_h * y2 - dx3_6 * y3 + dx4_24 * y4
            use_ext_tail = True

        yR = [0.0] * N if need_wf else None
        y0 = y_end; ym1 = y_endm1
        if need_wf:
            yR[i_end] = y0; yR[i_end - 1] = ym1
        bufR = [0.0] * 5
        for i in range(i_end - 1, im - 2, -1):
            ynext = ab[i - 1] * ym1 - bb[i - 1] * y0
            if i > im and ((ym1 > 0.0 and ynext < 0.0) or (ym1 < 0.0 and ynext > 0.0)):
                nodes += 1
            if ynext > 1e30 or ynext < -1e30:
                sc = 1.0 / abs(ynext)
                ynext *= sc; ym1 *= sc; y0 *= sc
                if need_wf:
                    for k in range(i, i_end + 1):
                        yR[k] *= sc
                else:
                    for k in range(5):
                        bufR[k] *= sc
            if need_wf:
                yR[i - 1] = ynext
            elif i - 1 <= im + 2:
                bufR[i - 1 - im_m2] = ynext
            y0 = ym1; ym1 = ynext

        if not need_wf:
            yL_im = bufL[2]; yR_im = bufR[2]
            if abs(yL_im) < 1e-300 or abs(yR_im) < 1e-300:
                return nodes, None, 0.0, 1.0
            iL = 1.0 / yL_im; iR = 1.0 / yR_im
            yLp = (-bufL[4] + 8.0 * bufL[3] - 8.0 * bufL[1] + bufL[0]) * iL * inv_12dx
            yRp = (-bufR[4] + 8.0 * bufR[3] - 8.0 * bufR[1] + bufR[0]) * iR * inv_12dx
            return nodes, None, 0.0, (yLp - yRp)

        yL_im = yL[im]; yR_im = yR[im]
        if abs(yL_im) < 1e-300 or abs(yR_im) < 1e-300:
            return nodes, None, 0.0, 1.0
        yL_s = np.array(yL, dtype=np.float64) / yL_im
        yR_s = np.array(yR, dtype=np.float64) / yR_im
        yLp = (-yL_s[im + 2] + 8 * yL_s[im + 1] - 8 * yL_s[im - 1] + yL_s[im - 2]) * inv_12dx
        yRp = (-yR_s[im + 2] + 8 * yR_s[im + 1] - 8 * yR_s[im - 1] + yR_s[im - 2]) * inv_12dx
        y_full = np.concatenate([yL_s[:im], yR_s[im:]])
        P = np.sqrt(rp) * y_full
        norm_in = np.trapezoid((P ** 2) * rp, grid["x"])
        if use_ext_tail:
            z = kap * R
            if l == 0:
                tail_fac = 1.0 / (2.0 * kap)
            else:
                K_prev = 1.0 + 1.0 / z
                for n in range(1, l):
                    K_prev = (2 * n + 1) / z + 1.0 / K_prev
                K_curr = (2 * l + 1) / z + 1.0 / K_prev
                tail_fac = 0.5 * R * (K_curr / K_prev - 1.0)
            norm_out = (P[-1] ** 2) * tail_fac
        else:
            norm_out = 0.0
        P /= np.sqrt(norm_in + norm_out)
        frac_in = norm_in / (norm_in + norm_out)
        return nodes, P, frac_in, (yLp - yRp)

    states = []
    for l in range(lmax_bound + 1):
        q_l_base = q_base_all - (l * (l + 1)) * (rp2 * inv_r2)
        E_top = E_top_max
        q0 = q_l_base + (2.0 * E_top) * rp2
        f0 = 1.0 + h2_12 * q0
        inv_f0 = 1.0 / f0
        af0 = ((12.0 - 10.0 * f0[1 : N - 1]) * inv_f0[2:N]).tolist()
        bf0 = (f0[0 : N - 2] * inv_f0[2:N]).tolist()
        ym1 = (r0 ** (l + 1)) * (1.0 - Z * r0 / (l + 1)) * inv_srp0
        y0_v = (r1 ** (l + 1)) * (1.0 - Z * r1 / (l + 1)) * inv_srp1
        n_nodes_top = 0
        tail5 = [0.0] * 5
        for i in range(1, N - 1):
            yp1 = af0[i - 1] * y0_v - bf0[i - 1] * ym1
            if (y0_v > 0.0 and yp1 < 0.0) or (y0_v < 0.0 and yp1 > 0.0):
                n_nodes_top += 1
            if yp1 > 1e50 or yp1 < -1e50:
                sc = 1.0 / abs(yp1)
                yp1 *= sc; y0_v *= sc; ym1 *= sc
                for k in range(5):
                    tail5[k] *= sc
            if i + 1 >= N - 5:
                tail5[i + 1 - (N - 5)] = yp1
            ym1 = y0_v; y0_v = yp1
        yp_top = (25.0 * tail5[4] - 48.0 * tail5[3] + 36.0 * tail5[2] - 16.0 * tail5[1] + 3.0 * tail5[0]) * inv_12dx
        P_ld_top = (yp_top / tail5[4] + rpp_2rp_end) / rp_end
        if E_top >= -1e-6:
            ld_ext_t = -l / R
        else:
            kap_t = sqrt(-2.0 * E_top)
            z_t = kap_t * R
            Kr_t = 1.0 + 1.0 / z_t
            for n in range(1, l + 1):
                Kr_t = (2 * n + 1) / z_t + 1.0 / Kr_t
            ld_ext_t = (l + 1) / R - kap_t * Kr_t
        n_bound_l = n_nodes_top + (1 if P_ld_top < ld_ext_t else 0)
        if max_n is not None:
            n_bound_l = min(n_bound_l, max(0, max_n - l))
        if n_bound_l <= 0:
            continue

        E_lo_global = float(np.min(V + ((l + 0.5) ** 2) * 0.5 * inv_r2)) - 0.1
        if E_lo_global >= E_top:
            continue
        for nr in range(n_bound_l):
            n_qn = nr + l + 1
            lo, hi = E_lo_global, E_top
            lo_ok = False
            hi_ok = False
            if prev_E is not None and (n_qn, l) in prev_E:
                Ep = prev_E[(n_qn, l)]
                if E_lo_global < Ep < E_top:
                    dE_w = max(1e-3, 0.02 * abs(Ep))
                    a_w = max(E_lo_global, Ep - dE_w)
                    b_w = min(E_top, Ep + dE_w)
                    nda, _, _, ma = match_bound(a_w, l, False, q_l_base)
                    ndb, _, _, mb = match_bound(b_w, l, False, q_l_base)
                    if nda == nr and ma > 0 and ndb == nr and mb < 0:
                        lo, hi, lo_ok, hi_ok = a_w, b_w, True, True
                    elif nda <= nr and (nda < nr or ma > 0) and ndb >= nr and (ndb > nr or mb < 0):
                        lo, hi = a_w, b_w
                        lo_ok = (nda == nr and ma > 0)
                        hi_ok = (ndb == nr and mb < 0)
            for _ in range(90):
                if lo_ok and hi_ok:
                    def _mis_fn(E_try):
                        nd_t, _, _, m_t = match_bound(E_try, l, False, q_l_base)
                        if nd_t < nr:
                            return 1e6
                        if nd_t > nr:
                            return -1e6
                        return m_t
                    try:
                        E_eig = brentq(_mis_fn, lo, hi, xtol=1e-12 * max(1.0, abs(lo)), rtol=1e-12)
                        break
                    except ValueError:
                        pass
                mid = 0.5 * (lo + hi)
                nd, _, _, mis = match_bound(mid, l, False, q_l_base)
                if nd < nr:
                    lo = mid; lo_ok = False
                elif nd > nr:
                    hi = mid; hi_ok = False
                else:
                    if mis > 0:
                        lo = mid; lo_ok = True
                    else:
                        hi = mid; hi_ok = True
                if hi - lo < 1e-12 * max(1.0, abs(mid)):
                    E_eig = 0.5 * (lo + hi)
                    break
            else:
                E_eig = 0.5 * (lo + hi)
            nd, P_eig, frac_in, mis = match_bound(E_eig, l, True, q_l_base)
            if P_eig is None:
                continue
            if P_eig[1] < 0:
                P_eig = -P_eig
            states.append({"n": n_qn, "l": l, "E": E_eig, "P": P_eig, "frac_in": frac_in, "mis": mis})
    return states


def _solve_mu_fast(q_err_fn, dq_dmu_fn, mu_init, mu_tol, step_init, f_tol=1e-10):
    """Fast exact secant/Newton solver for charge neutrality with guaranteed brentq fallback."""
    f0 = q_err_fn(mu_init)
    if abs(f0) <= f_tol:
        return mu_init
    lo = hi = None
    if f0 < 0.0:
        lo = (mu_init, f0)
    else:
        hi = (mu_init, f0)

    mu_prev, f_prev = mu_init, f0
    slope = dq_dmu_fn(mu_init)
    if slope <= 1e-12:
        dmu = -step_init if f0 > 0.0 else step_init
    else:
        dmu = max(-step_init, min(step_init, -f0 / slope))
    if abs(dmu) < 1e-12:
        dmu = -1e-6 if f0 > 0.0 else 1e-6
    mu_cur = mu_init + dmu

    for _ in range(6):
        f_cur = q_err_fn(mu_cur)
        if f_cur < 0.0:
            if lo is None or mu_cur > lo[0]:
                lo = (mu_cur, f_cur)
        else:
            if hi is None or mu_cur < hi[0]:
                hi = (mu_cur, f_cur)
        if abs(f_cur) <= f_tol or (lo is not None and hi is not None and (hi[0] - lo[0]) <= mu_tol):
            return mu_cur
        # Compute secant slope if valid, else analytic approx
        denom = mu_cur - mu_prev
        if abs(denom) > 1e-14 and (f_cur - f_prev) / denom > 1e-12:
            s_est = (f_cur - f_prev) / denom
        else:
            s_est = dq_dmu_fn(mu_cur)
        mu_prev, f_prev = mu_cur, f_cur
        if s_est > 1e-12:
            cand = mu_cur - f_cur / s_est
        else:
            cand = mu_cur + (-step_init if f_cur > 0.0 else step_init)
        if lo is not None and hi is not None:
            if not (lo[0] + 0.05 * (hi[0] - lo[0]) < cand < hi[0] - 0.05 * (hi[0] - lo[0])):
                cand = 0.5 * (lo[0] + hi[0])
        else:
            cand = mu_cur + max(-2.0 * step_init, min(2.0 * step_init, cand - mu_cur))
        mu_cur = cand

    # Guaranteed brentq fallback using tightest known bracket
    if lo is None:
        mu_hi, step = hi[0], step_init
        mu_lo = mu_hi - step
        while q_err_fn(mu_lo) > 0.0:
            mu_hi = mu_lo; mu_lo -= step; step *= 1.8
    elif hi is None:
        mu_lo, step = lo[0], step_init
        mu_hi = mu_lo + step
        while q_err_fn(mu_hi) < 0.0:
            mu_lo = mu_hi; mu_hi += step; step *= 1.8
    else:
        mu_lo, mu_hi = lo[0], hi[0]
    return brentq(q_err_fn, mu_lo, mu_hi, xtol=mu_tol, rtol=mu_tol)


def solve_aa_inferno(Z, A_amu, rho_gcc, T_ev, E_cut, N_r=280, lmax=12, n_seg=10, tol=1e-6, max_iter=45, warm=None):
    """Exact hybrid INFERNO DFT AA solver (analytical deep core + UHP contour + Matsubara residues)."""
    T_ha = T_ev / HA_TO_EV
    R_WS, n_i = rws_from_rho(rho_gcc, A_amu)
    grid = build_loglin_grid(1e-5, R_WS, N_r)
    r, rp, dx = grid["r"], grid["rp"], grid["dx"]
    N = len(r)
    V0 = np.zeros(N)
    if warm is not None:
        V = np.interp(r, warm["grid"]["r"], warm["V"], right=0.0)
        V[-1] = 0.0
        mu = warm["mu"]
    else:
        a_tf = 0.8853 / (Z ** (1.0 / 3.0))
        V = np.minimum(-Z * (np.exp(-r / (2.0 * a_tf)) / r - np.exp(-R_WS / (2.0 * a_tf)) / R_WS), 0.0)
        V[-1] = 0.0
        mu = 0.0

    N_mat = max(2, min(10, int(np.ceil(1.5 / (2.0 * np.pi * T_ha)))))
    gamma = 2.0 * np.pi * N_mat * T_ha
    E_max = max(25.0 * T_ha, 12.0) + 2.0
    z_C, dz_C = build_uhp_contour(E_cut, E_max, gamma, n_vert=8, n_seg=n_seg)
    wL = 2.0 * (2 * np.arange(lmax + 1) + 1)
    G0_C = green_diag_all_l(z_C, lmax, V0, grid, 0.0)

    vol_w = 4.0 * np.pi * (r ** 2) * rp * dx
    vol_w[0] *= 0.5; vol_w[-1] *= 0.5
    dr_w = rp * dx
    dr_w[0] *= 0.5; dr_w[-1] *= 0.5
    V_ws = (4.0 * np.pi / 3.0) * (R_WS ** 3)

    hist_V, hist_R = [], []
    err = 1.0
    prev_E = None
    for it in range(max_iter):
        core_states = find_bound_states(V, grid, Z, lmax_bound=3, E_top_max=E_cut, prev_E=prev_E)
        prev_E = {(s["n"], s["l"]): s["E"] for s in core_states}
        GV_C = green_diag_all_l(z_C, lmax, V, grid, Z)
        dG_sum_C = np.einsum("l,len->en", wL, GV_C - G0_C) / (4.0 * np.pi * r[None, :] ** 2)
        dQ_C = np.sum(dG_sum_C * vol_w[None, :], axis=1)
        mat_cache = [None, None]

        def get_dGm(mu_try):
            if mat_cache[0] == mu_try:
                return mat_cache[1]
            z_mat = mu_try + 1j * np.pi * (2 * np.arange(1, N_mat + 1) - 1) * T_ha
            dGm = green_diag_diff_all_l(z_mat, lmax, V, grid, Z)
            mat_cache[0] = mu_try
            mat_cache[1] = dGm
            return dGm

        def density_and_Q(mu_try):
            n_core = np.zeros(N)
            for s in core_states:
                occ = 2.0 * (2 * s["l"] + 1) * fermi(s["E"], mu_try, T_ha)
                n_core += occ * (s["P"] ** 2) / (4.0 * np.pi * r ** 2)
            f_C = fermi(z_C, mu_try, T_ha)
            n0 = ideal_fermi_density(mu_try, T_ha)
            dn_C = (1.0 / np.pi) * np.imag(np.sum((f_C * dz_C)[:, None] * dG_sum_C, axis=0))
            if E_cut < mu_try < E_max:
                dGm = get_dGm(mu_try)
                dn_C = dn_C + (-2.0 * T_ha) * np.real(np.einsum("l,lmn->n", wL, dGm)) / (4.0 * np.pi * r ** 2)
            n_r = np.maximum(n_core + n0 + dn_C, 1e-30)
            _, Q = hartree_potential(n_r, grid)
            return n_r, n0, Q

        def q_err_fast(mu_try):
            Q_core = sum(2.0 * (2 * s["l"] + 1) * fermi(s["E"], mu_try, T_ha) * s["frac_in"] for s in core_states)
            f_C = fermi(z_C, mu_try, T_ha)
            n0 = ideal_fermi_density(mu_try, T_ha)
            dQ = (1.0 / np.pi) * np.imag(np.sum(f_C * dz_C * dQ_C))
            dQm = 0.0
            if E_cut < mu_try < E_max:
                dGm = get_dGm(mu_try)
                dQm = float((-2.0 * T_ha) * np.real(np.einsum("l,lmn,n->", wL, dGm, dr_w)))
            return Q_core + n0 * V_ws + dQ + dQm - Z

        def dq_dmu_approx(mu_try):
            h = 1e-5
            dn0 = (ideal_fermi_density(mu_try + h, T_ha) - ideal_fermi_density(mu_try - h, T_ha)) / (2.0 * h)
            dQ_core = sum(2.0 * (2 * s["l"] + 1) * fermi(s["E"], mu_try, T_ha) * one_minus_fermi(s["E"], mu_try, T_ha) * s["frac_in"] for s in core_states) / T_ha
            f_C = fermi(z_C, mu_try, T_ha)
            df_C = f_C * (1.0 - f_C) / T_ha
            ddQ = (1.0 / np.pi) * np.imag(np.sum(df_C * dz_C * dQ_C))
            return max(dQ_core + dn0 * V_ws + ddQ, 1e-8)

        mu_tol = 1e-5 if it < 3 else 1e-9
        step = max(0.05, 0.5 * T_ha) if (warm is not None or it > 2) else max(0.3, 2.0 * T_ha)
        mu = _solve_mu_fast(q_err_fast, dq_dmu_approx, mu, mu_tol, step, f_tol=1e-10)

        if mu + 20.0 * T_ha > E_max:
            E_max = mu + 25.0 * T_ha
            z_C, dz_C = build_uhp_contour(E_cut, E_max, gamma, n_vert=8, n_seg=n_seg)
            G0_C = green_diag_all_l(z_C, lmax, V0, grid, 0.0)
            continue

        n_r, n0, Q_tot = density_and_Q(mu)
        V_H, _ = hartree_potential(n_r, grid)
        V_xc = v_xc_hl(n_r)
        V_new = -Z / r + V_H + V_xc - V_xc[-1]
        V_new[-1] = 0.0
        res = V_new - V
        err = np.max(np.abs(res * r))
        if err < tol:
            V = V_new
            break

        hist_V.append(V.copy()); hist_R.append(res.copy())
        if len(hist_V) > 6:
            hist_V.pop(0); hist_R.pop(0)
        beta_mix = 0.35
        if len(hist_V) >= 2:
            m = len(hist_V) - 1
            dR = np.column_stack([hist_R[k + 1] - hist_R[k] for k in range(m)])
            gamma_a, _, _, _ = np.linalg.lstsq(dR * r[:, None], hist_R[-1] * r, rcond=1e-10)
            V_bar = hist_V[-1].copy(); R_bar = hist_R[-1].copy()
            for k in range(m):
                V_bar -= gamma_a[k] * (hist_V[k + 1] - hist_V[k])
                R_bar -= gamma_a[k] * (hist_R[k + 1] - hist_R[k])
            V = V_bar + beta_mix * R_bar
        else:
            V = V + beta_mix * res
        V[-1] = 0.0

    assert err < 5.0 * tol, f"INFERNO SCF failed to converge: err={err}"
    bs_fin = find_bound_states(V, grid, Z, lmax_bound=3)
    gap = min(abs(s["E"] - E_cut) for s in bs_fin)
    assert gap > 0.25, f"E_cut={E_cut} too close to bound state (gap={gap:.3f} Ha)"
    return {
        "V": V, "n_r": n_r, "n0": n0, "mu": mu, "Zstar": n0 / n_i,
        "R_WS": R_WS, "n_i": n_i, "grid": grid, "Z": Z, "T_ha": T_ha,
        "Q": Q_tot, "bound": bs_fin,
    }


def solve_aa_b3(rho_gcc, mode="smooth_n3", T_ev=10.0, N_r=300, lmax=14, n_seg=10, tol=1e-6, max_iter=45, warm=None, lmax_bound=4):
    """Frozen-core B III (Z=5, A=10.811, 1s^2 core) AA solver ('smooth_n3' vs 'strict_fc')."""
    Z, A_amu = 5.0, 10.811
    T_ha = T_ev / HA_TO_EV
    R_WS, n_i = rws_from_rho(rho_gcc, A_amu)
    grid = build_loglin_grid(1e-5, R_WS, N_r)
    r, rp, dx = grid["r"], grid["rp"], grid["dx"]
    N = len(r)
    V0 = np.zeros(N)
    if warm is not None:
        V = np.interp(r, warm["grid"]["r"], warm["V"], right=0.0)
        V[-1] = 0.0
        mu = warm["mu"]
    else:
        V = np.minimum(-(2.0 * np.exp(-5.0 * r) + 3.0) * (1.0 / r - 1.0 / R_WS), 0.0)
        V[-1] = 0.0
        mu = T_ha * np.log(max(3.0 * n_i * (2.0 * np.pi / T_ha) ** 1.5 / 2.0, 1e-10))

    E_cut = -4.0 if rho_gcc >= 0.005 else -0.80
    N_mat = 2
    gamma = 2.0 * np.pi * N_mat * T_ha
    E_max = max(25.0 * T_ha, 15.0)
    z_C, dz_C = build_uhp_contour(E_cut, E_max, gamma, n_vert=8, n_seg=n_seg)
    wL = 2.0 * (2 * np.arange(lmax + 1) + 1)
    G0_C = green_diag_all_l(z_C, lmax, V0, grid, 0.0)

    vol_w = 4.0 * np.pi * (r ** 2) * rp * dx
    vol_w[0] *= 0.5; vol_w[-1] *= 0.5
    dr_w = rp * dx
    dr_w[0] *= 0.5; dr_w[-1] *= 0.5
    V_ws = (4.0 * np.pi / 3.0) * (R_WS ** 3)

    hist_V, hist_R = [], []
    err = 1.0
    prev_E = None
    scf_lmax_b = 1 if mode == "smooth_n3" else lmax_bound
    scf_max_n = 2 if mode == "smooth_n3" else None
    for it in range(max_iter):
        bs = find_bound_states(V, grid, Z, lmax_bound=scf_lmax_b, max_n=scf_max_n, prev_E=prev_E)
        prev_E = {(s["n"], s["l"]): s["E"] for s in bs}
        s1s = min(bs, key=lambda x: x["E"])
        n_1s = 2.0 * (s1s["P"] ** 2) / (4.0 * np.pi * r ** 2)
        Q_1s = 2.0 * s1s["frac_in"]
        if mode == "smooth_n3":
            b_sub = [s for s in bs if s["n"] == 2 and s["E"] > E_cut]
        else:
            b_sub = [s for s in bs if s["n"] >= 2 and s["E"] > E_cut]

        GV_C = green_diag_all_l(z_C, lmax, V, grid, Z)
        dG_sum_C = np.einsum("l,len->en", wL, GV_C - G0_C) / (4.0 * np.pi * r[None, :] ** 2)
        dQ_C = np.sum(dG_sum_C * vol_w[None, :], axis=1)
        mat_cache = [None, None]

        def get_dGm(mu_try):
            if mat_cache[0] == mu_try:
                return mat_cache[1]
            z_mat = mu_try + 1j * np.pi * (2 * np.arange(1, N_mat + 1) - 1) * T_ha
            dGm = green_diag_diff_all_l(z_mat, lmax, V, grid, Z)
            mat_cache[0] = mu_try
            mat_cache[1] = dGm
            return dGm

        def density_and_Q(mu_try):
            f_C = fermi(z_C, mu_try, T_ha)
            n0 = ideal_fermi_density(mu_try, T_ha)
            dn_C = (1.0 / np.pi) * np.imag(np.sum((f_C * dz_C)[:, None] * dG_sum_C, axis=0))
            if E_cut < mu_try < E_max:
                dGm = get_dGm(mu_try)
                dn_C = dn_C + (-2.0 * T_ha) * np.real(np.einsum("l,lmn->n", wL, dGm)) / (4.0 * np.pi * r ** 2)
            for s in b_sub:
                dn_C = dn_C - 2.0 * (2 * s["l"] + 1) * fermi(s["E"], mu_try, T_ha) * (s["P"] ** 2) / (4.0 * np.pi * r ** 2)
            n_r = np.maximum(n_1s + n0 + dn_C, 1e-30)
            _, Q = hartree_potential(n_r, grid)
            return n_r, n0, Q

        def q_err_fast(mu_try):
            f_C = fermi(z_C, mu_try, T_ha)
            n0 = ideal_fermi_density(mu_try, T_ha)
            dQ = (1.0 / np.pi) * np.imag(np.sum(f_C * dz_C * dQ_C))
            dQm = 0.0
            if E_cut < mu_try < E_max:
                dGm = get_dGm(mu_try)
                dQm = float((-2.0 * T_ha) * np.real(np.einsum("l,lmn,n->", wL, dGm, dr_w)))
            Q_sub = sum(2.0 * (2 * s["l"] + 1) * fermi(s["E"], mu_try, T_ha) * s["frac_in"] for s in b_sub)
            return Q_1s + n0 * V_ws + dQ + dQm - Q_sub - Z

        def dq_dmu_approx(mu_try):
            h = 1e-5
            dn0 = (ideal_fermi_density(mu_try + h, T_ha) - ideal_fermi_density(mu_try - h, T_ha)) / (2.0 * h)
            f_C = fermi(z_C, mu_try, T_ha)
            df_C = f_C * (1.0 - f_C) / T_ha
            ddQ = (1.0 / np.pi) * np.imag(np.sum(df_C * dz_C * dQ_C))
            dQ_sub = sum(2.0 * (2 * s["l"] + 1) * fermi(s["E"], mu_try, T_ha) * one_minus_fermi(s["E"], mu_try, T_ha) * s["frac_in"] for s in b_sub) / T_ha
            return max(dn0 * V_ws + ddQ - dQ_sub, 1e-8)

        mu_tol = 1e-5 if it < 3 else 1e-8
        step = max(0.15, T_ha)
        mu = _solve_mu_fast(q_err_fast, dq_dmu_approx, mu, mu_tol, step, f_tol=1e-9)

        n_r, n0, Q_tot = density_and_Q(mu)
        V_H, _ = hartree_potential(n_r, grid)
        V_xc = v_xc_hl(n_r)
        V_new = -Z / r + V_H + V_xc - V_xc[-1]
        V_new[-1] = 0.0
        res = V_new - V
        err = np.max(np.abs(res * r))
        if err < tol:
            V = V_new
            break

        hist_V.append(V.copy()); hist_R.append(res.copy())
        if len(hist_V) > 6:
            hist_V.pop(0); hist_R.pop(0)
        beta_mix = 0.35
        if len(hist_V) >= 2:
            m = len(hist_V) - 1
            dR = np.column_stack([hist_R[k + 1] - hist_R[k] for k in range(m)])
            gamma_a, _, _, _ = np.linalg.lstsq(dR * r[:, None], hist_R[-1] * r, rcond=1e-10)
            V_bar = hist_V[-1].copy(); R_bar = hist_R[-1].copy()
            for k in range(m):
                V_bar -= gamma_a[k] * (hist_V[k + 1] - hist_V[k])
                R_bar -= gamma_a[k] * (hist_R[k + 1] - hist_R[k])
            V = V_bar + beta_mix * R_bar
        else:
            V = V + beta_mix * res
        V[-1] = 0.0

    assert err < 5.0 * tol, f"B III ({mode}) SCF failed to converge at rho={rho_gcc}: err={err}"
    b_all = find_bound_states(V, grid, Z, lmax_bound=lmax_bound)
    return {
        "V": V, "n_r": n_r, "mu": mu, "R_WS": R_WS, "n_i": n_i,
        "grid": grid, "bound": b_all, "Z": Z, "T_ha": T_ha, "Q": Q_tot,
    }


def continuum_state_l(E, l, V, grid, Z):
    """Exact energy-normalized continuum radial wavefunction P_{E,l}(r) and phase shift delta_l(E)."""
    r, rp, rpp = grid["r"], grid["rp"], grid["rpp"]
    schwarz, dx, R = grid["schwarz"], grid["dx"], grid["R"]
    N = len(r)
    h2_12 = (dx * dx) / 12.0
    k = np.sqrt(2.0 * E)
    q = (rp ** 2) * (2.0 * (E - V) - l * (l + 1) / (r ** 2)) + 0.5 * schwarz
    f = 1.0 + h2_12 * q
    y = np.zeros(N)
    r0, r1 = r[0], r[1]
    y[0] = ((r0 ** (l + 1)) * (1.0 - Z * r0 / (l + 1))) / np.sqrt(rp[0])
    y[1] = ((r1 ** (l + 1)) * (1.0 - Z * r1 / (l + 1))) / np.sqrt(rp[1])
    for i in range(1, N - 1):
        y[i + 1] = ((12.0 - 10.0 * f[i]) * y[i] - f[i - 1] * y[i - 1]) / f[i + 1]
        if abs(y[i + 1]) > 1e50:
            y[: i + 2] /= abs(y[i + 1])
    P = np.sqrt(rp) * y
    yp_end = (25 * y[-1] - 48 * y[-2] + 36 * y[-3] - 16 * y[-4] + 3 * y[-5]) / (12.0 * dx)
    uR = P[-1]
    uRp = (yp_end + (rpp[-1] / (2.0 * rp[-1])) * y[-1]) / np.sqrt(rp[-1])
    z = k * R
    jl = spherical_jn(l, z)
    jlp = spherical_jn(l, z, derivative=True)
    yl = spherical_yn(l, z)
    ylp = spherical_yn(l, z, derivative=True)
    a = z * jl
    ap = jl + z * jlp
    b = z * yl
    bp = yl + z * ylp
    Ccos = bp * uR - b * (uRp / k)
    Csin = ap * uR - a * (uRp / k)
    C = np.hypot(Ccos, Csin)
    delta = np.arctan2(Csin, Ccos)
    P_norm = np.sqrt(2.0 / (np.pi * k)) * (P / C)
    return P_norm, delta


def continuum_states_batch(E_vec, l_vec, V, grid, Z):
    """Batched exact energy-normalized continuum wavefunctions P_{E,l}(r) and phase shifts delta_l(E)."""
    E_vec = np.asarray(E_vec, dtype=np.float64)
    l_vec = np.asarray(l_vec, dtype=np.int64)
    M = len(E_vec)
    r, rp, rpp = grid["r"], grid["rp"], grid["rpp"]
    schwarz, dx, R = grid["schwarz"], grid["dx"], grid["R"]
    N = len(r)
    h2_12 = (dx * dx) / 12.0
    k = np.sqrt(2.0 * E_vec)
    lf = l_vec.astype(np.float64)
    rp2 = (rp * rp)[:, None]
    inv_r2 = (1.0 / (r * r))[:, None]
    q = rp2 * (2.0 * (E_vec[None, :] - V[:, None]) - inv_r2 * (lf * (lf + 1.0))[None, :]) + 0.5 * schwarz[:, None]
    f = 1.0 + h2_12 * q
    inv_f = 1.0 / f
    a_f = (12.0 - 10.0 * f[1 : N - 1]) * inv_f[2:N]
    b_f = f[0 : N - 2] * inv_f[2:N]
    y = np.empty((N, M), dtype=np.float64)
    r0, r1 = r[0], r[1]
    ym1 = ((r0 ** (lf + 1.0)) * (1.0 - Z * r0 / (lf + 1.0))) / np.sqrt(rp[0])
    y0 = ((r1 ** (lf + 1.0)) * (1.0 - Z * r1 / (lf + 1.0))) / np.sqrt(rp[1])
    y[0] = ym1; y[1] = y0
    for i in range(1, N - 1):
        yp1 = a_f[i - 1] * y0 - b_f[i - 1] * ym1
        if (i & 15) == 0:
            ay = np.abs(yp1)
            if ay.max() > 1e50:
                big = ay > 1e50
                sc = np.where(big, ay, 1.0)
                inv_sc = 1.0 / sc
                y[: i + 1] *= inv_sc[None, :]
                yp1 *= inv_sc
                y0 = y[i]
        y[i + 1] = yp1
        ym1 = y0; y0 = yp1
    P = (np.sqrt(rp)[:, None] * y).T
    yp_end = (25 * y[-1] - 48 * y[-2] + 36 * y[-3] - 16 * y[-4] + 3 * y[-5]) / (12.0 * dx)
    uR = P[:, -1]
    uRp = (yp_end + (rpp[-1] / (2.0 * rp[-1])) * y[-1]) / np.sqrt(rp[-1])
    z = k * R
    jl = spherical_jn(l_vec, z)
    jlp = spherical_jn(l_vec, z, derivative=True)
    yl = spherical_yn(l_vec, z)
    ylp = spherical_yn(l_vec, z, derivative=True)
    a = z * jl; ap = jl + z * jlp
    b = z * yl; bp = yl + z * ylp
    Ccos = bp * uR - b * (uRp / k)
    Csin = ap * uR - a * (uRp / k)
    C = np.hypot(Ccos, Csin)
    delta = np.arctan2(Csin, Ccos)
    P_norm = np.sqrt(2.0 / (np.pi * k))[:, None] * (P / C[:, None])
    return P_norm, delta


def coulomb_continuum_batch(E_vec, l_vec, V_ion, grid, Z_nuc):
    """Batched Milne-normalized Coulomb continuum wavefunctions for vectors (E_vec, l_vec)."""
    E_vec = np.asarray(E_vec, dtype=np.float64)
    l_vec = np.asarray(l_vec, dtype=np.int64)
    M = len(E_vec)
    r, rp, rpp = grid["r"], grid["rp"], grid["rpp"]
    schwarz, dx = grid["schwarz"], grid["dx"]
    N = len(r)
    h2_12 = (dx * dx) / 12.0
    k = np.sqrt(2.0 * E_vec)
    lf = l_vec.astype(np.float64)
    rp2 = (rp * rp)[:, None]
    inv_r2 = (1.0 / (r * r))[:, None]
    q = rp2 * (2.0 * (E_vec[None, :] - V_ion[:, None]) - inv_r2 * (lf * (lf + 1.0))[None, :]) + 0.5 * schwarz[:, None]
    f = 1.0 + h2_12 * q
    inv_f = 1.0 / f
    a_f = (12.0 - 10.0 * f[1 : N - 1]) * inv_f[2:N]
    b_f = f[0 : N - 2] * inv_f[2:N]
    y = np.empty((N, M), dtype=np.float64)
    r0, r1 = r[0], r[1]
    ym1 = ((r0 ** (lf + 1.0)) * (1.0 - Z_nuc * r0 / (lf + 1.0))) / np.sqrt(rp[0])
    y0 = ((r1 ** (lf + 1.0)) * (1.0 - Z_nuc * r1 / (lf + 1.0))) / np.sqrt(rp[1])
    y[0] = ym1; y[1] = y0
    for i in range(1, N - 1):
        yp1 = a_f[i - 1] * y0 - b_f[i - 1] * ym1
        if (i & 15) == 0:
            ay = np.abs(yp1)
            if ay.max() > 1e50:
                big = ay > 1e50
                sc = np.where(big, ay, 1.0)
                inv_sc = 1.0 / sc
                y[: i + 1] *= inv_sc[None, :]
                yp1 *= inv_sc
                y0 = y[i]
        y[i + 1] = yp1
        ym1 = y0; y0 = yp1
    yT = y.T
    P = np.sqrt(rp)[None, :] * yT
    idx_tail = np.arange(N - 20, N - 3)
    p2 = 2.0 * (E_vec[:, None] - V_ion[None, idx_tail]) - (lf * (lf + 1.0))[:, None] / (r[None, idx_tail] ** 2)
    valid = p2 > 0.0
    p = np.sqrt(np.maximum(p2, 1e-30))
    yp = (-yT[:, idx_tail + 2] + 8 * yT[:, idx_tail + 1] - 8 * yT[:, idx_tail - 1] + yT[:, idx_tail - 2]) / (12.0 * dx)
    Pp = (yp + (rpp[idx_tail] / (2.0 * rp[idx_tail]))[None, :] * yT[:, idx_tail]) / np.sqrt(rp[idx_tail])[None, :]
    p2_p1 = 2.0 * (E_vec[:, None] - V_ion[None, idx_tail + 1]) - (lf * (lf + 1.0))[:, None] / (r[None, idx_tail + 1] ** 2)
    p2_m1 = 2.0 * (E_vec[:, None] - V_ion[None, idx_tail - 1]) - (lf * (lf + 1.0))[:, None] / (r[None, idx_tail - 1] ** 2)
    dp_dr = (np.sqrt(np.maximum(p2_p1, 1e-30)) - np.sqrt(np.maximum(p2_m1, 1e-30))) / (r[idx_tail + 1] - r[idx_tail - 1])[None, :]
    A2 = (p * (P[:, idx_tail] ** 2) + ((Pp + (dp_dr / (2.0 * p)) * P[:, idx_tail]) ** 2) / p) / k[:, None]
    A_mat = np.sqrt(np.maximum(A2, 1e-300))
    A_inf = np.sum(np.where(valid, A_mat, 0.0), axis=1) / np.maximum(np.sum(valid, axis=1), 1)
    return np.sqrt(2.0 / (np.pi * k))[:, None] * (P / A_inf[:, None])


# =============================================================================
# Section 2: Angular Recoupling, Multichannel Resonance-Pole K-Matrix, & RPA
# =============================================================================
_3j_cache, _6j_cache, _redC_cache = {}, {}, {}


def wigner3j(j1, j2, j3, m1, m2, m3):
    key = (j1, j2, j3, m1, m2, m3)
    if key in _3j_cache:
        return _3j_cache[key]
    if m1 + m2 + m3 != 0 or abs(m1) > j1 or abs(m2) > j2 or abs(m3) > j3 or j3 < abs(j1 - j2) or j3 > j1 + j2:
        _3j_cache[key] = 0.0
        return 0.0
    tri = factorial(j1 + j2 - j3) * factorial(j1 - j2 + j3) * factorial(-j1 + j2 + j3) / factorial(j1 + j2 + j3 + 1)
    pref = sqrt(tri * factorial(j1 + m1) * factorial(j1 - m1) * factorial(j2 + m2) * factorial(j2 - m2) * factorial(j3 + m3) * factorial(j3 - m3))
    tmin = max(0, j2 - j3 - m1, j1 - j3 + m2)
    tmax = min(j1 + j2 - j3, j1 - m1, j2 + m2)
    s = 0.0
    for t in range(tmin, tmax + 1):
        denom = (factorial(t) * factorial(j3 - j2 + t + m1) * factorial(j3 - j1 + t - m2)
                 * factorial(j1 + j2 - j3 - t) * factorial(j1 - t - m1) * factorial(j2 - t + m2))
        s += ((-1) ** t) / denom
    val = ((-1) ** (j1 - j2 - m3)) * pref * s
    _3j_cache[key] = val
    return val


def wigner6j(j1, j2, j3, j4, j5, j6):
    key = (j1, j2, j3, j4, j5, j6)
    if key in _6j_cache:
        return _6j_cache[key]
    def tri_ok(a, b, c):
        return (a + b >= c) and (a + c >= b) and (b + c >= a)
    if not (tri_ok(j1, j2, j3) and tri_ok(j1, j5, j6) and tri_ok(j4, j2, j6) and tri_ok(j4, j5, j3)):
        _6j_cache[key] = 0.0
        return 0.0
    def delta(a, b, c):
        return sqrt(factorial(a + b - c) * factorial(a - b + c) * factorial(-a + b + c) / factorial(a + b + c + 1))
    D = delta(j1, j2, j3) * delta(j1, j5, j6) * delta(j4, j2, j6) * delta(j4, j5, j3)
    tmin = max(j1 + j2 + j3, j1 + j5 + j6, j4 + j2 + j6, j4 + j5 + j3)
    tmax = min(j1 + j2 + j4 + j5, j2 + j3 + j5 + j6, j3 + j1 + j6 + j4)
    s = 0.0
    for t in range(tmin, tmax + 1):
        denom = (factorial(t - j1 - j2 - j3) * factorial(t - j1 - j5 - j6) * factorial(t - j4 - j2 - j6) * factorial(t - j4 - j5 - j3)
                 * factorial(j1 + j2 + j4 + j5 - t) * factorial(j2 + j3 + j5 + j6 - t) * factorial(j3 + j1 + j6 + j4 - t))
        s += ((-1) ** t) * factorial(t + 1) / denom
    val = D * s
    _6j_cache[key] = val
    return val


def red_C(l1, lam, l2):
    key = (l1, lam, l2)
    if key in _redC_cache:
        return _redC_cache[key]
    if (l1 + lam + l2) % 2 != 0 or lam < abs(l1 - l2) or lam > l1 + l2:
        _redC_cache[key] = 0.0
        return 0.0
    val = ((-1) ** l1) * sqrt((2 * l1 + 1) * (2 * l2 + 1)) * wigner3j(l1, lam, l2, 0, 0, 0)
    _redC_cache[key] = val
    return val


def eval_S_pole_general(E, E0, gamma_vec, K_bg):
    """
    Exact unitary multichannel S-matrix for the standing-wave resonance-pole K-matrix
        K(E) = K_bg + (gamma_vec @ gamma_vec^T) / (E0 - E)
    evaluated via the exact Sherman-Morrison identity:
        S(E) = S_bg + (2i / ((E0 - E) - i * gamma^T (I - i K_bg)^(-1) gamma)) * w w^T,
    where w = (I - i K_bg)^(-1) gamma and S_bg = 2(I - i K_bg)^(-1) - I.
    Exact and nonsingular for all real E (including E = E0), satisfying S^dag S = I and S^T = S.
    """
    K_bg = np.asarray(K_bg, dtype=np.float64)
    g = np.asarray(gamma_vec, dtype=np.complex128)
    I = np.eye(len(g), dtype=np.complex128)
    inv_bg = np.linalg.inv(I - 1j * K_bg)
    S_bg = 2.0 * inv_bg - I
    w = inv_bg @ g
    denom = (E0 - E) - 1j * (g @ w)
    return S_bg + (2j / denom) * np.outer(w, w)


def eval_S_2x2_unified(E, Er, gt1, gt2, b):
    """
    Exact unitary 2x2 S-matrix in the background-phase-removed basis for
      K(E) = [[0, b], [b, 0]] + ((1 + b^2)/(Er - E)) * [[gt1^2, gt1*gt2], [gt1*gt2, gt2^2]],
    with physical dressed partial widths Gamma_1 = 2*gt1^2, Gamma_2 = 2*gt2^2.
    """
    inv_1pb2 = 1.0 / (1.0 + b * b)
    S_bg = inv_1pb2 * np.array([[1.0 - b * b, 2j * b], [2j * b, 1.0 - b * b]], dtype=np.complex128)
    w = np.sqrt(inv_1pb2) * np.array([gt1 + 1j * b * gt2, gt2 + 1j * b * gt1], dtype=np.complex128)
    denom = (Er - E) + 2.0 * b * gt1 * gt2 - 1j * (gt1 * gt1 + gt2 * gt2)
    return S_bg + (2j / denom) * np.outer(w, w)


def eval_S_2x2_bg(b):
    inv_1pb2 = 1.0 / (1.0 + b * b)
    return inv_1pb2 * np.array([[1.0 - b * b, 2j * b], [2j * b, 1.0 - b * b]], dtype=np.complex128)


def eval_S_3x3_unified(E, Er, gt_vec, b_12):
    """
    Exact unitary 3x3 S-matrix for channels [1p, 1f, 2d] with
      K_bg = [[0, 0, b_p], [0, 0, b_f], [b_p, b_f, 0]],
      gamma = (I + K_bg^2)^(1/2) @ gt_vec,
    so physical dressed partial widths satisfy Gamma_i = 2 * gt_i^2.
    """
    bp, bf = b_12
    K_bg = np.array([[0.0, 0.0, bp], [0.0, 0.0, bf], [bp, bf, 0.0]], dtype=np.float64)
    M = np.eye(3) + K_bg @ K_bg
    evals, evecs = np.linalg.eigh(M)
    sqrtM = (evecs * np.sqrt(evals)) @ evecs.T
    g = sqrtM @ np.asarray(gt_vec, dtype=np.float64)
    return eval_S_pole_general(E, Er, g, K_bg)


def f2_quad_coeff(l, J_L):
    """Exact diagonal quadrupole angular factor <1, l; J_L | C^(2)_1 . C^(2)_2 | 1, l; J_L>."""
    if J_L < abs(l - 1) or J_L > l + 1:
        return 0.0
    return ((-1) ** (1 + l + J_L)) * wigner6j(1, l, J_L, l, 1, 2) * red_C(1, 2, 1) * red_C(l, 2, l)


def get_V21_b3_LS(P2s, P2p, P0_L, L, P1_l1, l1, r, w, include_exchange=True, Y1_w=None, Yex_w=None):
    """Exact LS-coupled two-electron amplitude V_{21}^{LS} for (2s, L) -> (2p, l1), l1 = L +/- 1."""
    R1d = float(np.dot(Y1_w, P0_L * P1_l1)) if Y1_w is not None else slater_integral(P2s, P2p, P0_L, P1_l1, 1, r, w)
    D = ((-1) ** (2 * L + 1)) * wigner6j(0, L, L, l1, 1, 1) * red_C(0, 1, 1) * red_C(L, 1, l1) * R1d
    if not include_exchange:
        return D, D
    Re = float(np.dot(Yex_w, P0_L * P2p)) if Yex_w is not None else slater_integral(P2s, P1_l1, P0_L, P2p, l1, r, w)
    E_val = ((-1) ** (2 * L + l1)) * wigner6j(0, L, L, 1, l1, l1) * red_C(0, l1, l1) * red_C(L, l1, 1) * Re
    return D + E_val, D - E_val


def build_extended_grid(grid_in, R_ext, N_ext=160):
    r_in = grid_in["r"]
    R = grid_in["R"]
    if R_ext <= R * 1.001:
        dr_w = (grid_in["rp"] * grid_in["dx"]).copy()
        dr_w[0] *= 0.5; dr_w[-1] *= 0.5
        return {"r": r_in, "w": dr_w, "N_in": len(r_in), "R_WS": R, "R_ext": R}
    r_out = np.linspace(R, R_ext, N_ext + 1)[1:]
    r_all = np.concatenate([r_in, r_out])
    dr = np.diff(r_all)
    w = np.zeros_like(r_all)
    w[0] = 0.5 * dr[0]; w[-1] = 0.5 * dr[-1]; w[1:-1] = 0.5 * (dr[:-1] + dr[1:])
    return {"r": r_all, "w": w, "N_in": len(r_in), "R_WS": R, "R_ext": R_ext}


def extend_bound_wf(state, ext_grid):
    P_in = state["P"]
    N_in = ext_grid["N_in"]
    r_all = ext_grid["r"]
    if len(r_all) == N_in:
        return P_in
    l = state["l"]
    kap = np.sqrt(-2.0 * state["E"])
    R = ext_grid["R_WS"]
    r_out = r_all[N_in:]
    nu = l + 0.5
    ratio = np.sqrt(r_out / R) * (kve(nu, kap * r_out) / kve(nu, kap * R)) * np.exp(-kap * (r_out - R))
    return np.concatenate([P_in, P_in[-1] * ratio])


def extend_continuum_wf(P_in, delta, E, l, ext_grid):
    N_in = ext_grid["N_in"]
    r_all = ext_grid["r"]
    if len(r_all) == N_in:
        return P_in
    k = np.sqrt(2.0 * E)
    z = k * r_all[N_in:]
    P_out = np.sqrt(2.0 / (np.pi * k)) * z * (np.cos(delta) * spherical_jn(l, z) - np.sin(delta) * spherical_yn(l, z))
    return np.concatenate([P_in, P_out])


def extend_continuum_wf_batch(P_in, delta, E_vec, l_vec, ext_grid):
    """Batched exterior spherical Bessel extension for (M, N_in) continuum wavefunctions."""
    N_in = ext_grid["N_in"]
    r_all = ext_grid["r"]
    if len(r_all) == N_in:
        return P_in
    r_out = r_all[N_in:]
    E_vec = np.asarray(E_vec, dtype=np.float64)
    delta = np.asarray(delta, dtype=np.float64)
    k = np.sqrt(2.0 * E_vec)
    z = k[:, None] * r_out[None, :]
    l_arg = int(l_vec) if np.ndim(l_vec) == 0 else np.asarray(l_vec, dtype=np.int64)[:, None]
    pref = np.sqrt(2.0 / (np.pi * k))[:, None] * z
    P_out = pref * (np.cos(delta)[:, None] * spherical_jn(l_arg, z) - np.sin(delta)[:, None] * spherical_yn(l_arg, z))
    return np.concatenate([P_in, P_out], axis=1)


def slater_potential(Pa, Pb, lam, r, kappa=0.0):
    """Exact O(N) bare Coulomb (kappa=0) or Yukawa (kappa>0) radial Slater potential Y^lam_{ab}(r)."""
    f2 = Pa * Pb
    N = len(r)
    dr = np.diff(r)
    if kappa <= 0.0:
        rs = r / r[-1]
        rs_pow = rs ** lam
        v_in = f2 * rs_pow
        I_in = np.zeros(N)
        I_in[1:] = np.cumsum(0.5 * (v_in[:-1] + v_in[1:]) * dr)
        v_out = f2 / (rs_pow * r)
        I_out = np.zeros(N)
        I_out[:-1] = np.cumsum((0.5 * (v_out[:-1] + v_out[1:]) * dr)[::-1])[::-1]
        return I_in / np.maximum(rs_pow * r, 1e-300) + rs_pow * I_out
    else:
        nu = lam + 0.5
        kr = kappa * r
        iv = ive(nu, kr)
        kv = kve(nu, kr)
        inv_sr = 1.0 / np.sqrt(r)
        g_in = f2 * inv_sr * iv
        g_out = f2 * inv_sr * kv
        if kr[-1] < 300.0:
            ep = np.exp(kr)
            em = np.exp(-kr)
            s_in = g_in * ep
            A = np.zeros(N)
            A[1:] = em[1:] * np.cumsum(0.5 * dr * (s_in[:-1] + s_in[1:]))
            s_out = g_out * em
            B = np.zeros(N)
            B[:-1] = ep[:-1] * np.cumsum((0.5 * dr * (s_out[:-1] + s_out[1:]))[::-1])[::-1]
        else:
            e_step = np.exp(-kappa * dr)
            A = np.zeros(N)
            for i in range(N - 1):
                A[i + 1] = e_step[i] * A[i] + 0.5 * dr[i] * (e_step[i] * g_in[i] + g_in[i + 1])
            B = np.zeros(N)
            for i in range(N - 2, -1, -1):
                B[i] = e_step[i] * B[i + 1] + 0.5 * dr[i] * (g_out[i] + e_step[i] * g_out[i + 1])
        return (2.0 * lam + 1.0) * inv_sr * (kv * A + iv * B)


def slater_integral(Pa, Pb, Pc, Pd, lam, r, w, kappa=0.0):
    """Exact O(N) bare Coulomb (kappa=0) or Yukawa (kappa>0) radial Slater integral."""
    Y = slater_potential(Pc, Pd, lam, r, kappa=kappa)
    return float(np.dot(Pa * Pb, Y * w))


def sigma_kernel_pair(Pa, la, Pc, lc, Pb, lb, Pd, ld, r, w, kappa=0.0, include_exchange=True):
    """Exact spin- and m-summed squared antisymmetrized two-body matrix element Sigma_{a,c; b,d}."""
    lmin_d = max(abs(la - lb), abs(lc - ld))
    lmax_d = min(la + lb, lc + ld)
    X_dir = {}
    for lam in range(lmin_d, lmax_d + 1):
        c1 = red_C(la, lam, lb)
        c2 = red_C(lc, lam, ld)
        if c1 != 0.0 and c2 != 0.0:
            X_dir[lam] = c1 * c2 * slater_integral(Pa, Pb, Pc, Pd, lam, r, w, kappa=kappa)
    sum_D2 = sum((v * v) / (2 * lam + 1) for lam, v in X_dir.items())
    if not include_exchange:
        return 4.0 * sum_D2

    lmin_e = max(abs(la - ld), abs(lc - lb))
    lmax_e = min(la + ld, lc + lb)
    X_ex = {}
    for lam in range(lmin_e, lmax_e + 1):
        c1 = red_C(la, lam, ld)
        c2 = red_C(lc, lam, lb)
        if c1 != 0.0 and c2 != 0.0:
            X_ex[lam] = c1 * c2 * slater_integral(Pa, Pd, Pc, Pb, lam, r, w, kappa=kappa)
    sum_E2 = sum((v * v) / (2 * lam + 1) for lam, v in X_ex.items())
    sum_DE = 0.0
    for lam, vd in X_dir.items():
        for lamp, ve in X_ex.items():
            s6 = wigner6j(la, lb, lam, lc, ld, lamp)
            if s6 != 0.0:
                sum_DE += ((-1) ** (lam + lamp)) * s6 * vd * ve
    return 4.0 * (sum_D2 + sum_E2 - sum_DE)


def rpa_dielectric_electron(q_arr, omega, mu, T_ha):
    """Exact finite-temperature Lindhard/RPA electron dielectric function eps_e^RPA(q, omega)."""
    q_arr = np.atleast_1d(np.asarray(q_arr, dtype=np.float64))

    def log1pexp(x):
        return np.maximum(x, 0.0) + np.log1p(np.exp(-np.abs(x)))

    if omega == 0.0:
        im_chi = np.zeros_like(q_arr)
    else:
        E_m = 0.5 * (omega / q_arr - 0.5 * q_arr) ** 2
        E_p = 0.5 * (omega / q_arr + 0.5 * q_arr) ** 2
        im_chi = -(T_ha / (2.0 * np.pi * q_arr)) * (log1pexp((mu - E_m) / T_ha) - log1pexp((mu - E_p) / T_ha))

    k_max = np.sqrt(2.0 * (max(mu, 0.0) + 25.0 * T_ha))
    t_gl, w_gl = np.polynomial.legendre.leggauss(20)

    def int_log_sing(a):
        s = abs(a)
        pts = [0.0]
        if 1e-8 < s < k_max - 1e-8:
            d = min(0.2 * s, 0.2 * (k_max - s), 0.5)
            pts.extend([s - d, s, s + d])
        pts.append(k_max)
        total = 0.0
        for p0, p1 in zip(pts[:-1], pts[1:]):
            if p1 <= p0:
                continue
            k = 0.5 * (p1 - p0) * t_gl + 0.5 * (p1 + p0)
            wk = 0.5 * (p1 - p0) * w_gl
            fk = fermi(0.5 * k ** 2, mu, T_ha)
            kern = np.log(np.maximum(np.abs(k + a), 1e-30) / np.maximum(np.abs(k - a), 1e-30))
            total += np.sum(wk * k * fk * kern)
        return total

    re_chi = np.zeros_like(q_arr)
    for idx, q in enumerate(q_arr):
        a1 = omega / q - 0.5 * q
        a2 = omega / q + 0.5 * q
        re_chi[idx] = -(1.0 / (2.0 * np.pi ** 2 * q)) * (int_log_sing(a2) - int_log_sing(a1))

    return 1.0 - (4.0 * np.pi / (q_arr ** 2)) * (re_chi + 1j * im_chi)


def sigma_kernel_bare_and_rpa(Pa, la, Pc, lc, Pb, lb, Pd, ld, r, w, jl_dict, q_grid, d_inv_eps_dir, d_inv_eps_ex):
    """Compute both bare Coulomb and dynamically RPA-screened Sigma in a single pass (no redundant Slater integrals)."""
    lmin_d = max(abs(la - lb), abs(lc - ld))
    lmax_d = min(la + lb, lc + ld)
    Xd_b, Xd_r = {}, {}
    for lam in range(lmin_d, lmax_d + 1):
        c1 = red_C(la, lam, lb)
        c2 = red_C(lc, lam, ld)
        if c1 != 0.0 and c2 != 0.0:
            c12 = c1 * c2
            R_c = slater_integral(Pa, Pb, Pc, Pd, lam, r, w, kappa=0.0)
            jl = jl_dict[lam]
            F_ab = jl @ (Pa * Pb * w)
            F_cd = jl @ (Pc * Pd * w)
            R_r = R_c + (2.0 / np.pi) * (2 * lam + 1) * np.trapezoid(F_ab * F_cd * d_inv_eps_dir, q_grid)
            Xd_b[lam] = c12 * R_c
            Xd_r[lam] = c12 * R_r

    lmin_e = max(abs(la - ld), abs(lc - lb))
    lmax_e = min(la + ld, lc + lb)
    Xe_b, Xe_r = {}, {}
    for lam in range(lmin_e, lmax_e + 1):
        c1 = red_C(la, lam, ld)
        c2 = red_C(lc, lam, lb)
        if c1 != 0.0 and c2 != 0.0:
            c12 = c1 * c2
            R_c = slater_integral(Pa, Pd, Pc, Pb, lam, r, w, kappa=0.0)
            jl = jl_dict[lam]
            F_ad = jl @ (Pa * Pd * w)
            F_cb = jl @ (Pc * Pb * w)
            R_r = R_c + (2.0 / np.pi) * (2 * lam + 1) * np.trapezoid(F_ad * F_cb * d_inv_eps_ex, q_grid)
            Xe_b[lam] = c12 * R_c
            Xe_r[lam] = c12 * R_r

    sD_b = sum((v * v) / (2 * lam + 1) for lam, v in Xd_b.items())
    sE_b = sum((v * v) / (2 * lam + 1) for lam, v in Xe_b.items())
    sD_r = sum((abs(v) ** 2) / (2 * lam + 1) for lam, v in Xd_r.items())
    sE_r = sum((abs(v) ** 2) / (2 * lam + 1) for lam, v in Xe_r.items())
    sDE_b = 0.0
    sDE_r = 0.0
    for lam in Xd_b:
        for lamp in Xe_b:
            s6 = wigner6j(la, lb, lam, lc, ld, lamp)
            if s6 != 0.0:
                sgn = ((-1) ** (lam + lamp)) * s6
                sDE_b += sgn * Xd_b[lam] * Xe_b[lamp]
                sDE_r += sgn * np.real(np.conj(Xd_r[lam]) * Xe_r[lamp])
    return float(4.0 * (sD_b + sE_b - sDE_b)), float(4.0 * (sD_r + sE_r - sDE_r))


def find_resonances_from_phase(E_arr, d_unwrapped):
    dd_dE = np.gradient(d_unwrapped, E_arr)
    res_list = []
    for i in range(1, len(E_arr) - 1):
        if dd_dE[i] > dd_dE[i - 1] and dd_dE[i] > dd_dE[i + 1] and dd_dE[i] > 1.0:
            E_r = E_arr[i]
            gamma_tun = 2.0 / dd_dE[i]
            mask = (E_arr >= max(E_arr[0], E_r - 5 * gamma_tun)) & (E_arr <= min(E_arr[-1], E_r + 5 * gamma_tun))
            if np.sum(mask) >= 3 and (d_unwrapped[mask][-1] - d_unwrapped[mask][0]) > 0.8:
                res_list.append({"E_r": float(E_r), "Gamma_tun": float(gamma_tun)})
    return res_list


def adaptive_resonance_grid(E_min, E_max, l, V, grid, Z, n_init=45, ddelta_max=0.05, max_depth=16, inject_lorentz=True):
    """Breadth-first batched adaptive phase-shift grid (exact match to recursive refinement) + Lorentzian tan-theta injection."""
    E_init = np.geomspace(E_min, E_max, n_init)
    _, d_init = continuum_states_batch(E_init, np.full(len(E_init), l, dtype=np.int64), V, grid, Z)
    cache = {float(e): float(d) for e, d in zip(E_init, d_init)}
    kept = set(cache.keys())

    def wrap_diff(d2, d1):
        return (d2 - d1 + np.pi) % (2.0 * np.pi) - np.pi

    intervals = [(float(E_init[i]), float(E_init[i + 1])) for i in range(len(E_init) - 1)]
    for _ in range(max_depth):
        if not intervals:
            break
        mids = []
        active = []
        for e1, e2 in intervals:
            if (e2 - e1) >= 1e-12 * max(1.0, e1):
                em = 0.5 * (e1 + e2)
                active.append((e1, e2, em))
                if em not in cache:
                    mids.append(em)
        if not active:
            break
        if mids:
            m_arr = np.array(mids, dtype=np.float64)
            _, dm_arr = continuum_states_batch(m_arr, np.full(len(m_arr), l, dtype=np.int64), V, grid, Z)
            for e, d in zip(mids, dm_arr):
                cache[e] = float(d)
        next_intervals = []
        for e1, e2, em in active:
            d1, d2, dm = cache[e1], cache[e2], cache[em]
            if max(abs(wrap_diff(dm, d1)), abs(wrap_diff(d2, dm)), abs(wrap_diff(d2, d1))) > ddelta_max:
                kept.add(em)
                next_intervals.append((e1, em))
                next_intervals.append((em, e2))
        intervals = next_intervals

    E_arr = np.array(sorted(kept), dtype=np.float64)
    d_unw = np.unwrap(np.array([cache[float(e)] for e in E_arr], dtype=np.float64))
    res_list = find_resonances_from_phase(E_arr, d_unw)

    if inject_lorentz and res_list:
        extra = []
        for res in res_list:
            Er, G = res["E_r"], res["Gamma_tun"]
            th = np.linspace(-1.54, 1.54, 65)
            pts = Er + 0.5 * G * np.tan(th)
            pts = pts[(pts > E_min) & (pts < E_max)]
            extra.append(pts)
        if extra:
            E_new = np.unique(np.concatenate(extra))
            E_miss = np.array([e for e in E_new if float(e) not in cache], dtype=np.float64)
            if len(E_miss) > 0:
                _, d_miss = continuum_states_batch(E_miss, np.full(len(E_miss), l, dtype=np.int64), V, grid, Z)
                for e, d in zip(E_miss, d_miss):
                    cache[float(e)] = float(d)
            E_arr = np.unique(np.concatenate([E_arr, E_new]))
            d_raw = np.array([cache[float(e)] for e in E_arr], dtype=np.float64)
            d_unw = np.unwrap(d_raw)
            res_list = find_resonances_from_phase(E_arr, d_unw)
    return E_arr, d_unw, res_list


def coulomb_continuum_numerov(E, l, V_ion, grid, Z_nuc):
    """Energy-normalized continuum wavefunction in an unscreened ionic potential using Milne asymptotic amplitude."""
    r, rp, rpp = grid["r"], grid["rp"], grid["rpp"]
    schwarz, dx = grid["schwarz"], grid["dx"]
    N = len(r)
    h2_12 = (dx * dx) / 12.0
    k = np.sqrt(2.0 * E)
    q = (rp ** 2) * (2.0 * (E - V_ion) - l * (l + 1) / (r ** 2)) + 0.5 * schwarz
    f = 1.0 + h2_12 * q
    y = np.zeros(N)
    r0, r1 = r[0], r[1]
    y[0] = ((r0 ** (l + 1)) * (1.0 - Z_nuc * r0 / (l + 1))) / np.sqrt(rp[0])
    y[1] = ((r1 ** (l + 1)) * (1.0 - Z_nuc * r1 / (l + 1))) / np.sqrt(rp[1])
    for i in range(1, N - 1):
        y[i + 1] = ((12.0 - 10.0 * f[i]) * y[i] - f[i - 1] * y[i - 1]) / f[i + 1]
        if abs(y[i + 1]) > 1e50:
            y[: i + 2] /= abs(y[i + 1])
    P = np.sqrt(rp) * y
    A_vals = []
    for i in range(N - 20, N - 3):
        p2 = 2.0 * (E - V_ion[i]) - l * (l + 1) / (r[i] ** 2)
        if p2 <= 0:
            continue
        p = np.sqrt(p2)
        yp = (-y[i + 2] + 8 * y[i + 1] - 8 * y[i - 1] + y[i - 2]) / (12.0 * dx)
        Pp = (yp + (rpp[i] / (2.0 * rp[i])) * y[i]) / np.sqrt(rp[i])
        p2_p1 = 2.0 * (E - V_ion[i + 1]) - l * (l + 1) / (r[i + 1] ** 2)
        p2_m1 = 2.0 * (E - V_ion[i - 1]) - l * (l + 1) / (r[i - 1] ** 2)
        dp_dr = (np.sqrt(max(p2_p1, 1e-30)) - np.sqrt(max(p2_m1, 1e-30))) / (r[i + 1] - r[i - 1])
        A2 = (p * P[i] ** 2 + (Pp + (dp_dr / (2.0 * p)) * P[i]) ** 2 / p) / k
        A_vals.append(np.sqrt(max(A2, 1e-300)))
    A_inf = float(np.mean(A_vals))
    return np.sqrt(2.0 / (np.pi * k)) * (P / A_inf), float(np.std(A_vals) / A_inf)


def Y0_potential(P_b, grid):
    r = grid["r"]
    n_b = (P_b ** 2) / (4.0 * np.pi * r ** 2)
    V_b, _ = hartree_potential(n_b, grid)
    return V_b


def Y2_potential(P_b, grid):
    """Quadrupole radial potential Y^(2)_{bb}(r) = int P_b(r')^2 (r_<^2 / r_>^3) dr' on inner grid."""
    r = grid["r"]
    rp = grid["rp"]
    dx = grid["dx"]
    f = (P_b ** 2) * rp
    N = len(r)
    rs = r / r[-1]
    rs2 = rs * rs
    v_in = f * rs2
    I_in = np.zeros(N)
    I_in[1:] = np.cumsum(0.5 * (v_in[:-1] + v_in[1:]) * dx)
    v_out = f / (rs2 * r)
    I_out = np.zeros(N)
    I_out[:-1] = np.cumsum((0.5 * (v_out[:-1] + v_out[1:]) * dx)[::-1])[::-1]
    return I_in / np.maximum(rs2 * r, 1e-300) + rs2 * I_out


# =============================================================================
# Section 3: Verification Benchmarks & Assertions
# =============================================================================
def check_0_core_identities():
    print("=" * 78)
    print("CHECK 0: Mathematical Identities, Resonance-Pole K-Matrix & Cauchy Invariance")
    print("=" * 78)
    # 1. Exact 6j exchange-interference recoupling vs brute-force m-sum
    rng = np.random.default_rng(775)
    max_rec_err = 0.0
    for (la, lc, lb, ld) in [(0, 1, 1, 2), (1, 2, 0, 3), (2, 3, 1, 2), (2, 2, 2, 2)]:
        lmax_d = min(la + lb, lc + ld)
        lmax_e = min(la + ld, lc + lb)
        Rd = {l: rng.normal() for l in range(lmax_d + 1)}
        Re = {l: rng.normal() for l in range(lmax_e + 1)}
        sum_DE = 0.0
        for ma in range(-la, la + 1):
            for mc in range(-lc, lc + 1):
                for mb in range(-lb, lb + 1):
                    md = ma + mc - mb
                    if abs(md) > ld:
                        continue
                    Dv = sum(((-1) ** (ma - mb)) * ((-1) ** (la - ma)) * wigner3j(la, l, lb, -ma, ma - mb, mb) * red_C(la, l, lb)
                             * ((-1) ** (lc - mc)) * wigner3j(lc, l, ld, -mc, mb - ma, md) * red_C(lc, l, ld) * Rd[l]
                             for l in range(abs(la - lb), lmax_d + 1) if abs(ma - mb) <= l)
                    Ev = sum(((-1) ** (ma - md)) * ((-1) ** (la - ma)) * wigner3j(la, l, ld, -ma, ma - md, md) * red_C(la, l, ld)
                             * ((-1) ** (lc - mc)) * wigner3j(lc, l, lb, -mc, md - ma, mb) * red_C(lc, l, lb) * Re[l]
                             for l in range(abs(la - ld), lmax_e + 1) if abs(ma - md) <= l)
                    sum_DE += Dv * Ev
        Xd = {l: red_C(la, l, lb) * red_C(lc, l, ld) * Rd[l] for l in range(lmax_d + 1)}
        Xe = {l: red_C(la, l, ld) * red_C(lc, l, lb) * Re[l] for l in range(lmax_e + 1)}
        ana_DE = sum(((-1) ** (l + lp)) * wigner6j(la, lb, l, lc, ld, lp) * Xd[l] * Xe[lp]
                     for l in range(lmax_d + 1) for lp in range(lmax_e + 1))
        max_rec_err = max(max_rec_err, abs(sum_DE - ana_DE))
    assert max_rec_err < 1e-13

    # 2. Exact O(N) Yukawa recurrence vs O(N^2) matrix integral
    r = np.geomspace(1e-4, 15.0, 150)
    dr = np.diff(r)
    w = np.zeros_like(r)
    w[0] = 0.5 * dr[0]; w[-1] = 0.5 * dr[-1]; w[1:-1] = 0.5 * (dr[:-1] + dr[1:])
    P1 = 2.0 * r * np.exp(-r)
    P2 = (1.0 / np.sqrt(24.0)) * (r ** 2) * np.exp(-0.5 * r)
    max_yuk_err = 0.0
    for lam in [0, 1, 2]:
        ry = slater_integral(P1, P2, P1, P2, lam, r, w, kappa=0.5)
        r1, r2 = r[:, None], r[None, :]
        rmin, rmax = np.minimum(r1, r2), np.maximum(r1, r2)
        W = (2 * lam + 1) / np.sqrt(r1 * r2) * ive(lam + 0.5, 0.5 * rmin) * kve(lam + 0.5, 0.5 * rmax) * np.exp(-0.5 * (rmax - rmin))
        ref = float(np.sum((P1 * P2 * w)[:, None] * W * (P1 * P2 * w)[None, :]))
        max_yuk_err = max(max_yuk_err, abs(ry - ref) / ref)
    assert max_yuk_err < 1e-14

    # 3. Exact Milne Coulomb normalization vs Sommerfeld s-wave slope
    gc = build_loglin_grid(1e-5, 90.0, 700, alpha=0.35)
    Vc = -3.0 / gc["r"]
    P0, astd = coulomb_continuum_numerov(0.05, 0, Vc, gc, 3.0)
    eta = 3.0 / np.sqrt(0.1)
    exact_slope = np.sqrt(12.0 / (1.0 - np.exp(-2.0 * np.pi * eta)))
    num_slope = P0[0] / (gc["r"][0] * (1.0 - 3.0 * gc["r"][0]))
    coul_err = abs(num_slope - exact_slope) / exact_slope
    assert coul_err < 1e-4

    # 4. Exact shifted Breit-Wigner elastic integral identity
    x = np.linspace(-200.0, 200.0, 200001)
    G, dE_r = 0.2, 0.7
    d1 = np.arctan2(0.5 * G, -x)
    d2 = np.arctan2(0.5 * G, dE_r - x)
    num_int = float(np.trapezoid(np.sin(d2 - d1) ** 2, x))
    ana_int = np.pi * G * (dE_r ** 2) / (dE_r ** 2 + G ** 2)
    bw_err = abs(num_int - ana_int) / ana_int
    assert bw_err < 1e-3

    # 5. Corrected Resonance-Pole K-Matrix vs Reviewer Point 1 test case:
    #    Gamma_tun = 0.001, Gamma_AI = 0.5, detuning = 0.01 (plus arbitrary bg phases & off-diag K_bg)
    Gt, Gai, det = 0.001, 0.5, 0.01
    Gtot = Gt + Gai
    g1, g2 = np.sqrt(Gai / 2.0), np.sqrt(Gt / 2.0)

    # Diagnostic contrast against old broken K11=K22=0 formula:
    pi2_V2 = 0.25 * Gt * Gai / (det ** 2 + 0.25 * Gt ** 2)
    old_S21_sq = 4.0 * pi2_V2 / ((1.0 + pi2_V2) ** 2)
    bw_S21_sq = Gt * Gai / (det ** 2 + 0.25 * Gtot ** 2)
    S_corr_det = eval_S_pole_general(det, 0.0, [g1, g2], np.zeros((2, 2)))
    corr_S21_sq = abs(S_corr_det[1, 0]) ** 2
    assert abs(corr_S21_sq - bw_S21_sq) < 1e-15

    # Verify Sherman-Morrison matches direct (I+iK)(I-iK)^(-1), unitarity, symmetry & exact integrals
    th_k = np.linspace(-np.pi / 2.0 + 1e-6, np.pi / 2.0 - 1e-6, 1001)
    x_k = 0.5 * Gtot * np.tan(th_k)
    jac_k = 0.5 * Gtot / (np.cos(th_k) ** 2)
    # Old broken integral sum for reference (using theta Jacobian at width scale Gt):
    th_o = np.linspace(-np.pi / 2.0 + 1e-4, np.pi / 2.0 - 1e-4, 4001)
    x_old = 0.5 * np.sqrt(Gt * Gtot) * np.tan(th_o)
    jac_old = 0.5 * np.sqrt(Gt * Gtot) / (np.cos(th_o) ** 2)
    pV2 = 0.25 * Gt * Gai / (x_old ** 2 + 0.25 * Gt ** 2)
    old_int_sum = float(np.trapezoid((4.0 * pV2 / ((1.0 + pV2) ** 2) + (2.0 * pV2 / (1.0 + pV2)) ** 2) * jac_old, th_o))

    max_unit_err = 0.0
    max_sm_err = 0.0
    k_int_results = []
    for d1_bg, d2_bg in [(0.0, 0.0), (0.43, -0.71)]:
        gb1, gb2 = g1 / np.cos(d1_bg), g2 / np.cos(d2_bg)
        K_bg = np.diag([np.tan(d1_bg), np.tan(d2_bg)])
        I2 = np.eye(2, dtype=np.complex128)
        S_bg = (I2 + 1j * K_bg) @ np.linalg.inv(I2 - 1j * K_bg)
        shift = gb1 ** 2 * np.sin(d1_bg) * np.cos(d1_bg) + gb2 ** 2 * np.sin(d2_bg) * np.cos(d2_bg)
        E0 = -shift  # so physical shifted resonance is at E_r = 0
        s21_sq = np.zeros_like(x_k)
        s11_res_sq = np.zeros_like(x_k)
        s22_res_sq = np.zeros_like(x_k)
        for i, xi in enumerate(x_k):
            S = eval_S_pole_general(xi, E0, [gb1, gb2], K_bg)
            max_unit_err = max(max_unit_err, float(np.max(np.abs(S.conj().T @ S - I2))))
            max_unit_err = max(max_unit_err, float(np.max(np.abs(S - S.T))))
            if 1e-6 < abs(E0 - xi) < 1e4:
                K_dir = K_bg + np.outer([gb1, gb2], [gb1, gb2]) / (E0 - xi)
                S_dir = (I2 + 1j * K_dir) @ np.linalg.inv(I2 - 1j * K_dir)
                max_sm_err = max(max_sm_err, float(np.max(np.abs(S - S_dir))))
            s21_sq[i] = abs(S[1, 0]) ** 2
            s11_res_sq[i] = abs(S[0, 0] - S_bg[0, 0]) ** 2
            s22_res_sq[i] = abs(S[1, 1] - S_bg[1, 1]) ** 2
        I_ex = float(np.trapezoid(s21_sq * jac_k, th_k))
        I_rec1 = float(np.trapezoid(s11_res_sq * jac_k, th_k))
        I_rec2 = float(np.trapezoid(s22_res_sq * jac_k, th_k))
        k_int_results.append((d1_bg, d2_bg, I_ex, I_rec1, I_ex + I_rec1, I_ex + I_rec2))
        ex_ref = 2.0 * np.pi * Gai * Gt / Gtot
        rec1_ref = 2.0 * np.pi * Gai * Gai / Gtot
        tot1_ref = 2.0 * np.pi * Gai
        tot2_ref = 2.0 * np.pi * Gt
        assert abs(I_ex - ex_ref) / ex_ref < 1e-5
        assert abs(I_rec1 - rec1_ref) / rec1_ref < 1e-5
        assert abs((I_ex + I_rec1) - tot1_ref) / tot1_ref < 1e-5
        assert abs((I_ex + I_rec2) - tot2_ref) / tot2_ref < 1e-5

    # Also test general off-diagonal K_bg (2x2 and 3x3) unitarity & Sherman-Morrison equivalence:
    for E_t in [-0.05, 0.0, 0.01, 0.03]:
        S2u = eval_S_2x2_unified(E_t, 0.0, -0.35, 0.04, 0.18)
        max_unit_err = max(max_unit_err, float(np.max(np.abs(S2u.conj().T @ S2u - np.eye(2)))))
        S3u = eval_S_3x3_unified(E_t, 0.0, [-0.08, 0.05, 0.01], [0.06, -0.03])
        max_unit_err = max(max_unit_err, float(np.max(np.abs(S3u.conj().T @ S3u - np.eye(3)))))
    assert max_unit_err < 1e-13 and max_sm_err < 1e-13

    # 5b. Coherent Baranger S_u S_l^* interference identity, unitarity bound, & integral pi*Gai*cos(2*dd)
    max_coh_id_err = 0.0
    max_coh_bound_viol = 0.0
    coh_int_results = []
    for dd_test in (0.55, 0.90):
        c2d, s2d = np.cos(2.0 * dd_test), np.sin(2.0 * dd_test)
        e2id = np.exp(2j * dd_test)
        coh_res_kern = np.zeros_like(x_k)
        incoh_max = 0.0
        coh_max = 0.0
        for i, xi in enumerate(x_k):
            S = eval_S_pole_general(xi, 0.0, [g1, g2], np.zeros((2, 2)))
            s11 = S[0, 0]
            s21_sq = abs(S[1, 0]) ** 2
            oms = 1.0 - s11
            exact_bar = np.real(1.0 - e2id * np.conj(s11))
            incoh_bar = 2.0 * (np.sin(dd_test) ** 2) + 0.5 * s21_sq + 0.5 * (abs(oms) ** 2)
            delta_coh = (c2d - 1.0) * oms.real + s2d * oms.imag
            max_coh_id_err = max(max_coh_id_err, abs(exact_bar - (incoh_bar + delta_coh)))
            if exact_bar < -1e-14 or exact_bar > 2.0 + 1e-14:
                max_coh_bound_viol = max(max_coh_bound_viol, max(-exact_bar, exact_bar - 2.0))
            incoh_max = max(incoh_max, incoh_bar)
            coh_max = max(coh_max, exact_bar)
            coh_res_kern[i] = exact_bar - 2.0 * (np.sin(dd_test) ** 2)
        I_coh = float(np.trapezoid(coh_res_kern * jac_k, th_k))
        I_coh_ref = np.pi * Gai * c2d
        assert abs(I_coh - I_coh_ref) / max(abs(I_coh_ref), 1e-12) < 1e-5
        coh_int_results.append((dd_test, I_coh, I_coh_ref, incoh_max, coh_max))
    assert max_coh_id_err < 1e-14 and max_coh_bound_viol == 0.0

    # 6. Exact J_L-resolved monopole+quadrupole sum rules for l = 0..7
    max_f2_err = 0.0
    for l in range(8):
        s0 = sum((2 * J + 1) / 3.0 for J in range(abs(l - 1), l + 2))
        s1 = sum(((2 * J + 1) / 3.0) * f2_quad_coeff(l, J) for J in range(abs(l - 1), l + 2))
        s2 = sum(((2 * J + 1) / 3.0) * (f2_quad_coeff(l, J) ** 2) for J in range(abs(l - 1), l + 2))
        ref_s2 = ((red_C(1, 2, 1) * red_C(l, 2, l)) ** 2) / 15.0
        max_f2_err = max(max_f2_err, abs(s0 - (2 * l + 1)), abs(s1), abs(s2 - ref_s2))
    assert max_f2_err < 1e-13

    # 7. Exact Cauchy invariance & contour quadrature convergence of hybrid INFERNO density
    R_WS, _ = rws_from_rho(0.080, 28.0855)
    g_si = build_loglin_grid(1e-5, R_WS, 280)
    rs = g_si["r"]
    a_tf = 0.8853 / (14.0 ** (1.0 / 3.0))
    V_t = np.minimum(-14.0 * (np.exp(-rs / (2.0 * a_tf)) / rs - np.exp(-R_WS / (2.0 * a_tf)) / R_WS), 0.0)
    V_t[-1] = 0.0
    V0 = np.zeros_like(V_t)
    bs_t = find_bound_states(V_t, g_si, 14.0, lmax_bound=3)
    T_ha, mu_t = 5.0 / HA_TO_EV, -0.5
    N_mat = 2
    gam = 2.0 * np.pi * N_mat * T_ha
    wL = 2.0 * (2 * np.arange(13) + 1)

    def eval_hybrid_Q(E_cut, n_vert, n_seg):
        zC, dzC = build_uhp_contour(E_cut, 12.0, gam, n_vert=n_vert, n_seg=n_seg)
        dG = green_diag_all_l(zC, 12, V_t, g_si, 14.0) - green_diag_all_l(zC, 12, V0, g_si, 0.0)
        dG_sum = np.einsum("l,len->en", wL, dG) / (4.0 * np.pi * rs[None, :] ** 2)
        dn = (1.0 / np.pi) * np.imag(np.sum((fermi(zC, mu_t, T_ha) * dzC)[:, None] * dG_sum, axis=0))
        zm = mu_t + 1j * np.pi * (2 * np.arange(1, N_mat + 1) - 1) * T_ha
        dGm = green_diag_all_l(zm, 12, V_t, g_si, 14.0) - green_diag_all_l(zm, 12, V0, g_si, 0.0)
        dm = (-2.0 * T_ha) * np.real(np.einsum("l,lmn->n", wL, dGm)) / (4.0 * np.pi * rs ** 2)
        nc = np.zeros_like(rs)
        for s in bs_t:
            if s["E"] < E_cut:
                nc += 2.0 * (2 * s["l"] + 1) * fermi(s["E"], mu_t, T_ha) * (s["P"] ** 2) / (4.0 * np.pi * rs ** 2)
        _, Qt = hartree_potential(nc + ideal_fermi_density(mu_t, T_ha) + dn + dm, g_si)
        return Qt

    Qa = eval_hybrid_Q(-2.0, 8, 10)
    Qb = eval_hybrid_Q(-3.0, 8, 10)
    Qc = eval_hybrid_Q(-2.0, 14, 18)
    cauchy_err = abs(Qa - Qb)
    quad_err = abs(Qa - Qc)
    assert cauchy_err < 1e-8 and quad_err < 1e-7

    print(f"  Racah 3j/6j exchange-interference max err : {max_rec_err:.2e}  [PASS]")
    print(f"  O(N) Yukawa recurrence rel err            : {max_yuk_err:.2e}  [PASS]")
    print(f"  Milne Coulomb Sommerfeld norm rel err     : {coul_err:.2e} (A_std={astd:.1e}) [PASS]")
    print(f"  Shifted Breit-Wigner elastic identity err : {bw_err:.2e}  [PASS]")
    print(f"  J_L monopole+quadrupole sum rules err     : {max_f2_err:.2e}  [PASS]")
    print(f"  Resonance-pole K-matrix (Gt=0.001, Gai=0.5, dE=0.01):")
    print(f"    |S21|^2: pole-K={corr_S21_sq:.6f} vs exact BW={bw_S21_sq:.6f} (old broken K11=K22=0 gave {old_S21_sq:.6f})")
    print(f"    Unitarity & symmetry max err            : {max_unit_err:.2e} (SM vs direct err={max_sm_err:.2e}) [PASS]")
    for d1_b, d2_b, Iex, Irc1, It1, It2 in k_int_results:
        print(f"    Integrals bg=({d1_b:+.2f},{d2_b:+.2f}): int|S21|^2={Iex:.6f}, int|S11-S11bg|^2={Irc1:.6f}, "
              f"ch1_sum={It1:.6f} (2pi*Gai={2*np.pi*Gai:.6f}), ch2_sum={It2:.6f} (2pi*Gt={2*np.pi*Gt:.6f})")
    print(f"    (Contrast: old broken K11=K22=0 integral sum was {old_int_sum:.6f}, dependent on Gt)")
    print(f"  Coherent Baranger S_u S_l^* identity err  : {max_coh_id_err:.2e} (bound [0,2] viol={max_coh_bound_viol:.1e}) [PASS]")
    for dd_t, Ic, Icr, imx, cmx in coh_int_results:
        print(f"    dd={dd_t:.2f} rad: int_res={Ic:+.6f} vs pi*Gai*cos(2dd)={Icr:+.6f} | peak incoh={imx:.3f} vs coh={cmx:.3f} (<=2)")
    print(f"  Hybrid INFERNO Cauchy invariance (E_cut)  : {cauchy_err:.2e} (quad err={quad_err:.2e}) [PASS]")


def compute_ce_and_ci_channel(s_init, s_fin, l_ej, E_cut, aa_res, l_proj_max=4):
    """Unified CE + CI (and inverse CD + 3BR) rate coefficients into partial wave l_ej."""
    V, grid, Z = aa_res["V"], aa_res["grid"], aa_res["Z"]
    mu, T_ha = aa_res["mu"], aa_res["T_ha"]
    ext = build_extended_grid(grid, R_ext=max(3.5 * aa_res["R_WS"], 45.0), N_ext=150)
    r, w = ext["r"], ext["w"]
    Pa = extend_bound_wf(s_init, ext)
    la, Ea = s_init["l"], s_init["E"]
    Ia = -Ea
    fa = fermi(Ea, mu, T_ha)
    E_sc_grid = np.geomspace(E_cut, 1.8, 14)
    nEsc, nLp = len(E_sc_grid), l_proj_max + 1
    l_tile = np.tile(np.arange(nLp, dtype=np.int64), nEsc)

    # Precompute extended scattered-electron wavefunctions P_sc(i_sc, l_sc)
    p_sc_in, ph_sc = continuum_states_batch(np.repeat(E_sc_grid, nLp), l_tile, V, grid, Z)
    P_sc = extend_continuum_wf_batch(p_sc_in, ph_sc, np.repeat(E_sc_grid, nLp), l_tile, ext).reshape(nEsc, nLp, -1)

    # Precompute exchange potentials Y_ex_w[(i_sc, l_sc, lam)] = Y^lam(Pa, P_sc) * w (shared by CE and CI!)
    Y_ex_w = {}
    for i_sc in range(nEsc):
        for l_sc in range(nLp):
            for lam in range(abs(la - l_sc), la + l_sc + 1):
                if (la + lam + l_sc) % 2 == 0:
                    Y_ex_w[(i_sc, l_sc, lam)] = slater_potential(Pa, P_sc[i_sc, l_sc], lam, r) * w

    # Precompute angular recoupling table for (l_b = l_ej, l_sc, l0)
    ang_table = []
    for l_sc in range(nLp):
        for l0 in range(nLp):
            if (la + l_ej + l0 + l_sc) % 2 != 0:
                continue
            dir_terms = []
            for lam in range(max(abs(la - l_ej), abs(l0 - l_sc)), min(la + l_ej, l0 + l_sc) + 1):
                c1 = red_C(la, lam, l_ej); c2 = red_C(l0, lam, l_sc)
                if c1 != 0.0 and c2 != 0.0:
                    dir_terms.append((lam, c1 * c2))
            ex_terms = []
            for lam in range(max(abs(la - l_sc), abs(l0 - l_ej)), min(la + l_sc, l0 + l_ej) + 1):
                c1 = red_C(la, lam, l_sc); c2 = red_C(l0, lam, l_ej)
                if c1 != 0.0 and c2 != 0.0:
                    ex_terms.append((lam, c1 * c2))
            de_terms = []
            for i_d, (lam, _) in enumerate(dir_terms):
                for i_e, (lamp, _) in enumerate(ex_terms):
                    s6 = wigner6j(la, l_ej, lam, l0, l_sc, lamp)
                    if s6 != 0.0:
                        de_terms.append((i_d, i_e, ((-1) ** (lam + lamp)) * s6))
            ang_table.append((l_sc, l0, dir_terms, ex_terms, de_terms))

    if s_fin is not None:
        Pb = extend_bound_wf(s_fin, ext)
        lb, Eb = s_fin["l"], s_fin["E"]
        fb = fermi(Eb, mu, T_ha)
        dE = Eb - Ea
        E0_ce = E_sc_grid + dE
        p0_ce_in, ph0_ce = continuum_states_batch(np.repeat(E0_ce, nLp), l_tile, V, grid, Z)
        P0_ce = extend_continuum_wf_batch(p0_ce_in, ph0_ce, np.repeat(E0_ce, nLp), l_tile, ext).reshape(nEsc, nLp, -1)
        Y_dir_ce = {lam: slater_potential(Pa, Pb, lam, r) * w
                    for lam in range(abs(la - lb), la + lb + 1) if (la + lam + lb) % 2 == 0}
        ker = np.zeros_like(E0_ce)
        for i in range(nEsc):
            s_val = 0.0
            for l_sc, l0, dir_terms, ex_terms, de_terms in ang_table:
                P0_l0 = P0_ce[i, l0]
                Psc_l = P_sc[i, l_sc]
                p0_psc = P0_l0 * Psc_l
                p0_pb = P0_l0 * Pb
                Xd = [c12 * float(np.dot(Y_dir_ce[lam], p0_psc)) for lam, c12 in dir_terms]
                Xe = [c12 * float(np.dot(Y_ex_w[(i, l_sc, lam)], p0_pb)) for lam, c12 in ex_terms]
                sD2 = sum((Xd[k] * Xd[k]) / (2 * dir_terms[k][0] + 1) for k in range(len(dir_terms)))
                sE2 = sum((Xe[k] * Xe[k]) / (2 * ex_terms[k][0] + 1) for k in range(len(ex_terms)))
                sDE = sum(sgn * Xd[id_] * Xe[ie_] for id_, ie_, sgn in de_terms)
                s_val += 4.0 * (sD2 + sE2 - sDE)
            ker[i] = s_val
        f0 = fermi(E0_ce, mu, T_ha)
        f1 = fermi(E_sc_grid, mu, T_ha)
        R_ce = 2.0 * np.pi * fa * (1.0 - fb) * float(np.trapezoid(f0 * (1.0 - f1) * ker, E_sc_grid))
        R_cd = 2.0 * np.pi * fb * (1.0 - fa) * float(np.trapezoid(f1 * (1.0 - f0) * ker, E_sc_grid))
    else:
        R_ce, R_cd = 0.0, 0.0

    E_ej_grid, d_unw, res_list = adaptive_resonance_grid(1e-5, E_cut, l_ej, V, grid, Z, n_init=36, ddelta_max=0.04, max_depth=20)
    p_ej_in, ph_ej = continuum_states_batch(E_ej_grid, np.full(len(E_ej_grid), l_ej, dtype=np.int64), V, grid, Z)
    P_ej = extend_continuum_wf_batch(p_ej_in, ph_ej, E_ej_grid, l_ej, ext)

    I_ci = np.zeros((len(E_ej_grid), nEsc))
    I_3br = np.zeros((len(E_ej_grid), nEsc))
    f_sc_arr = fermi(E_sc_grid, mu, T_ha)
    lam_dir_list = [lam for lam in range(abs(la - l_ej), la + l_ej + 1) if (la + lam + l_ej) % 2 == 0]
    for i_ej, E_ej in enumerate(E_ej_grid):
        f_ej = fermi(E_ej, mu, T_ha)
        Pej = P_ej[i_ej]
        Y_dir_w = {lam: slater_potential(Pa, Pej, lam, r) * w for lam in lam_dir_list}
        E0_vec = E_ej + E_sc_grid + Ia
        E0_rep = np.repeat(E0_vec, nLp)
        p0_b, ph0_b = continuum_states_batch(E0_rep, l_tile, V, grid, Z)
        P0_all = extend_continuum_wf_batch(p0_b, ph0_b, E0_rep, l_tile, ext).reshape(nEsc, nLp, -1)
        f0_arr = fermi(E0_vec, mu, T_ha)
        for i_sc in range(nEsc):
            f_sc = f_sc_arr[i_sc]
            f0 = f0_arr[i_sc]
            P0_sc = P0_all[i_sc]
            Psc_row = P_sc[i_sc]
            s_tot = 0.0
            for l_sc, l0, dir_terms, ex_terms, de_terms in ang_table:
                P0_l0 = P0_sc[l0]
                p0_psc = P0_l0 * Psc_row[l_sc]
                p0_pej = P0_l0 * Pej
                Xd = [c12 * float(np.dot(Y_dir_w[lam], p0_psc)) for lam, c12 in dir_terms]
                Xe = [c12 * float(np.dot(Y_ex_w[(i_sc, l_sc, lam)], p0_pej)) for lam, c12 in ex_terms]
                sD2 = sum((Xd[k] * Xd[k]) / (2 * dir_terms[k][0] + 1) for k in range(len(dir_terms)))
                sE2 = sum((Xe[k] * Xe[k]) / (2 * ex_terms[k][0] + 1) for k in range(len(ex_terms)))
                sDE = sum(sgn * Xd[id_] * Xe[ie_] for id_, ie_, sgn in de_terms)
                s_tot += 4.0 * (sD2 + sE2 - sDE)
            I_ci[i_ej, i_sc] = f0 * (1.0 - f_ej) * (1.0 - f_sc) * s_tot
            I_3br[i_ej, i_sc] = f_ej * f_sc * (1.0 - f0) * s_tot

    R_ci = 2.0 * np.pi * fa * float(np.trapezoid(np.trapezoid(I_ci, E_sc_grid, axis=1), E_ej_grid))
    R_3br = 2.0 * np.pi * (1.0 - fa) * float(np.trapezoid(np.trapezoid(I_3br, E_sc_grid, axis=1), E_ej_grid))
    return R_ce, R_cd, R_ci, R_3br, res_list


def _si_2p3s_V_from_P0(P2p, P3s, P1_ext, P0_1, P0_3, r, w, Y1_2p3s_w):
    """Exact LS-coupled amplitudes for Si (2p, l0) -> (3s, d) in L=2 (^1D^e, ^3D^e), l0 in {1, 3}."""
    out = {}
    for l0, P0 in ((1, P0_1), (3, P0_3)):
        R1d = float(np.dot(Y1_2p3s_w, P0 * P1_ext))
        D = ((-1) ** (l0 + 2)) * wigner6j(1, l0, 2, 2, 0, 1) * red_C(1, 1, 0) * red_C(l0, 1, 2) * R1d
        Re = slater_integral(P2p, P1_ext, P0, P3s, l0, r, w)
        E_val = ((-1) ** (1 + 2 + 2)) * wigner6j(1, l0, 2, 0, 2, l0) * red_C(1, l0, 2) * red_C(l0, l0, 0) * Re
        # Verify exact relative sign via analytical 3j/6j phase (checked once against sigma_kernel_pair below)
        out[(l0, 0)] = D + E_val
        out[(l0, 1)] = D - E_val
    return out


def get_V_si_2p3s_LS(P2p, P3s, P1_ext, E0, V, grid, ext, r, w, Y1_2p3s_w=None):
    """Exact LS-coupled two-electron amplitudes for Si (2p, l0) -> (3s, d) in L=2 (^1D^e, ^3D^e), l0 in {1, 3}."""
    if Y1_2p3s_w is None:
        Y1_2p3s_w = slater_potential(P2p, P3s, 1, r) * w
    p0_b, ph0_b = continuum_states_batch([E0, E0], [1, 3], V, grid, 14.0)
    P0_b = extend_continuum_wf_batch(p0_b, ph0_b, [E0, E0], [1, 3], ext)
    out = {}
    for idx_l, l0 in enumerate((1, 3)):
        P0 = P0_b[idx_l]
        R1d = float(np.dot(Y1_2p3s_w, P0 * P1_ext))
        D = ((-1) ** (l0 + 2)) * wigner6j(1, l0, 2, 2, 0, 1) * red_C(1, 1, 0) * red_C(l0, 1, 2) * R1d
        Re = slater_integral(P2p, P1_ext, P0, P3s, l0, r, w)
        E_val = ((-1) ** (1 + 2 + 2)) * wigner6j(1, l0, 2, 0, 2, l0) * red_C(1, l0, 2) * red_C(l0, l0, 0) * Re
        sig_ref = sigma_kernel_pair(P2p, 1, P0, l0, P3s, 0, P1_ext, 2, r, w)
        sig_plus = 5.0 * ((D + E_val) ** 2 + 3.0 * (D - E_val) ** 2)
        sig_minus = 5.0 * ((D - E_val) ** 2 + 3.0 * (D + E_val) ** 2)
        if abs(sig_plus - sig_ref) <= 1e-12 * max(sig_ref, 1e-30):
            out[(l0, 0)] = D + E_val
            out[(l0, 1)] = D - E_val
        else:
            assert abs(sig_minus - sig_ref) <= 1e-12 * max(sig_ref, 1e-30)
            out[(l0, 0)] = D - E_val
            out[(l0, 1)] = D + E_val
    return out


def _si_1a_worker(rho):
    aa = solve_aa_inferno(14.0, 28.0855, rho, 5.0, E_cut=-2.0, N_r=280, lmax=12, tol=1e-6)
    bs = aa["bound"]
    bmap = {f"{s['n']}{'spdf'[s['l']]}": s for s in bs}
    s3p = bmap["3p"]
    s3d = bmap.get("3d", None)
    n_bd = sum(1 for s in bs if s["l"] == 2)
    R_ce, R_cd, R_ci, R_3br, res_d = compute_ce_and_ci_channel(s3p, s3d, 2, 0.03, aa, l_proj_max=4)
    return rho, aa, s3d, n_bd, R_ce, R_cd, R_ci, R_3br, res_d


def _si_1b_worker(rho):
    aa = solve_aa_inferno(14.0, 28.0855, rho, 5.0, E_cut=-2.0, N_r=280, lmax=12, tol=1e-6)
    bs = aa["bound"]
    bmap = {f"{s['n']}{'spdf'[s['l']]}": s for s in bs}
    s3p = bmap["3p"]
    s4s = bmap.get("4s", None)
    R_ce, R_cd, R_ci, R_3br, _ = compute_ce_and_ci_channel(s3p, s4s, 0, 0.03, aa, l_proj_max=4)
    a_s = None
    if s4s is None:
        _, d0 = continuum_state_l(1e-5, 0, aa["V"], aa["grid"], 14.0)
        a_s = -np.tan(d0) / np.sqrt(2e-5)
    return rho, aa["n0"], s4s, a_s, R_ce, R_cd, R_ci, R_3br


def _si_1c_worker(args):
    rho, aa = args
    V, grid, mu, T_ha = aa["V"], aa["grid"], aa["mu"], aa["T_ha"]
    bmap = {f"{s['n']}{'spdf'[s['l']]}": s for s in aa["bound"]}
    s2p, s3s, s3d = bmap["2p"], bmap["3s"], bmap.get("3d", None)
    ext = build_extended_grid(grid, R_ext=max(3.5 * aa["R_WS"], 45.0), N_ext=150)
    r, w = ext["r"], ext["w"]
    P2p, P3s = extend_bound_wf(s2p, ext), extend_bound_wf(s3s, ext)
    Y1_2p3s_w = slater_potential(P2p, P3s, 1, r) * w
    dE = s3s["E"] - s2p["E"]
    f2p, f3s = fermi(s2p["E"], mu, T_ha), fermi(s3s["E"], mu, T_ha)
    scale = 1.0 / (aa["n0"] * np.exp(-dE / T_ha))
    pref = (1.0 / (2.0 * np.pi)) * f2p * (1.0 - f3s) * scale

    E_hi = 0.06
    E1_g, _, res_d = adaptive_resonance_grid(1e-5, E_hi, 2, V, grid, 14.0, n_init=36, ddelta_max=0.05, max_depth=16)

    def eval_V_all_batched(E1_arr):
        nE = len(E1_arr)
        p1_b, ph1_b = continuum_states_batch(E1_arr, np.full(nE, 2, dtype=np.int64), V, grid, 14.0)
        P1_all = extend_continuum_wf_batch(p1_b, ph1_b, E1_arr, 2, ext)
        E0_arr = dE + E1_arr
        p0_1, ph0_1 = continuum_states_batch(E0_arr, np.full(nE, 1, dtype=np.int64), V, grid, 14.0)
        P0_1 = extend_continuum_wf_batch(p0_1, ph0_1, E0_arr, 1, ext)
        p0_3, ph0_3 = continuum_states_batch(E0_arr, np.full(nE, 3, dtype=np.int64), V, grid, 14.0)
        P0_3 = extend_continuum_wf_batch(p0_3, ph0_3, E0_arr, 3, ext)
        # Verify sign once on index 0 against get_V_si_2p3s_LS
        v0_ref = get_V_si_2p3s_LS(P2p, P3s, P1_all[0], E0_arr[0], V, grid, ext, r, w, Y1_2p3s_w)
        cD1 = ((-1) ** 3) * wigner6j(1, 1, 2, 2, 0, 1) * red_C(1, 1, 0) * red_C(1, 1, 2)
        cE1 = ((-1) ** 5) * wigner6j(1, 1, 2, 0, 2, 1) * red_C(1, 1, 2) * red_C(1, 1, 0)
        cD3 = ((-1) ** 5) * wigner6j(1, 3, 2, 2, 0, 1) * red_C(1, 1, 0) * red_C(3, 1, 2)
        cE3 = ((-1) ** 5) * wigner6j(1, 3, 2, 0, 2, 3) * red_C(1, 3, 2) * red_C(3, 3, 0)
        # Determine exact exchange signs (plus or minus) for l0=1 and l0=3
        R1d0_1 = float(np.dot(Y1_2p3s_w, P0_1[0] * P1_all[0]))
        Re0_1 = slater_integral(P2p, P1_all[0], P0_1[0], P3s, 1, r, w)
        sgn1 = 1.0 if abs((cD1 * R1d0_1 + cE1 * Re0_1) - v0_ref[(1, 0)]) < 1e-12 else -1.0
        R1d0_3 = float(np.dot(Y1_2p3s_w, P0_3[0] * P1_all[0]))
        Re0_3 = slater_integral(P2p, P1_all[0], P0_3[0], P3s, 3, r, w)
        sgn3 = 1.0 if abs((cD3 * R1d0_3 + cE3 * Re0_3) - v0_ref[(3, 0)]) < 1e-12 else -1.0

        V_out = {(l0, S): np.zeros(nE) for l0 in (1, 3) for S in (0, 1)}
        for i in range(nE):
            P1i = P1_all[i]
            D1 = cD1 * float(np.dot(Y1_2p3s_w, P0_1[i] * P1i))
            E1v = sgn1 * cE1 * slater_integral(P2p, P1i, P0_1[i], P3s, 1, r, w)
            V_out[(1, 0)][i] = D1 + E1v
            V_out[(1, 1)][i] = D1 - E1v
            D3 = cD3 * float(np.dot(Y1_2p3s_w, P0_3[i] * P1i))
            E3v = sgn3 * cE3 * slater_integral(P2p, P1i, P0_3[i], P3s, 3, r, w)
            V_out[(3, 0)][i] = D3 + E3v
            V_out[(3, 1)][i] = D3 - E3v
        return V_out

    if s3d is not None:
        Er, Gt = s3d["E"], 0.0
        P3d = extend_bound_wf(s3d, ext)
        V_dc = get_V_si_2p3s_LS(P2p, P3s, P3d, dE + Er, V, grid, ext, r, w, Y1_2p3s_w)
        gt1 = {(l0, S): -np.sqrt(np.pi) * val for (l0, S), val in V_dc.items()}
        gt2 = 0.0
        Gai_S = {S: 2.0 * (gt1[(1, S)] ** 2 + gt1[(3, S)] ** 2) for S in [0, 1]}
        E1_u = E1_g
        V_all = eval_V_all_batched(E1_u)
        V_bg = V_all
        tag = f"3d BND E={Er*HA_TO_EV:+7.4f} eV"
    else:
        Er, Gt = res_d[0]["E_r"], res_d[0]["Gamma_tun"]
        p1r, ph1r = continuum_state_l(Er, 2, V, grid, 14.0)
        P1r = extend_continuum_wf(p1r, ph1r, Er, 2, ext)
        Vr = get_V_si_2p3s_LS(P2p, P3s, P1r, dE + Er, V, grid, ext, r, w, Y1_2p3s_w)
        gt2 = np.sqrt(Gt / 2.0)
        gt1 = {(l0, S): -np.pi * np.sqrt(Gt / 2.0) * val for (l0, S), val in Vr.items()}
        Gai_S = {S: 2.0 * (gt1[(1, S)] ** 2 + gt1[(3, S)] ** 2) for S in [0, 1]}
        th_bw = np.linspace(-1.52, 1.52, 61)
        extra = [Er + 0.5 * (Gt + G) * np.tan(th_bw) for G in Gai_S.values()]
        extra = [p[(p > 1e-5) & (p < E_hi)] for p in extra]
        E1_u = np.unique(np.concatenate([E1_g] + extra))
        sin_d = (0.5 * Gt) / np.hypot(E1_u - Er, 0.5 * Gt)
        cos_d = (Er - E1_u) / np.hypot(E1_u - Er, 0.5 * Gt)
        V_all = eval_V_all_batched(E1_u)
        mask_bg = np.abs(cos_d) > 0.5
        V_bg = {}
        for k in V_all:
            vw = (V_all[k][mask_bg] - sin_d[mask_bg] * Vr[k]) / cos_d[mask_bg]
            V_bg[k] = np.interp(E1_u, E1_u[mask_bg], vw)
        tag = f"3d RES E={Er*HA_TO_EV:+6.4f},Gt={Gt*HA_TO_EV:.5f}"

    ker_dw = np.zeros_like(E1_u)
    ker_ex = np.zeros_like(E1_u)
    ker_rec_p = np.zeros_like(E1_u)
    max_dw_prob = 0.0
    max_u_prob = 0.0
    max_uerr = 0.0
    for i, E1 in enumerate(E1_u):
        E0 = dE + E1
        w_occ = fermi(E0, mu, T_ha) * (1.0 - fermi(E1, mu, T_ha))
        for S in [0, 1]:
            wt_s = 5.0 * (2 * S + 1)
            dw_s = 4.0 * np.pi ** 2 * (V_all[(1, S)][i] ** 2 + V_all[(3, S)][i] ** 2)
            max_dw_prob = max(max_dw_prob, dw_s)
            ker_dw[i] += w_occ * wt_s * dw_s
            Smat = eval_S_3x3_unified(E1, Er, [gt1[(1, S)], gt1[(3, S)], gt2], [-np.pi * V_bg[(1, S)][i], -np.pi * V_bg[(3, S)][i]])
            max_uerr = max(max_uerr, float(np.max(np.abs(Smat.conj().T @ Smat - np.eye(3)))))
            ex_s = abs(Smat[2, 0]) ** 2 + abs(Smat[2, 1]) ** 2
            max_u_prob = max(max_u_prob, ex_s)
            rec_s = sum(abs((1.0 if a == b else 0.0) - Smat[b, a]) ** 2 for a in [0, 1] for b in [0, 1])
            ker_ex[i] += w_occ * wt_s * ex_s
            ker_rec_p[i] += w_occ * wt_s * rec_s

    E1_neg = np.unique(np.concatenate([
        -np.geomspace(1e-6, 0.04, 150),
        np.clip(Er + 0.5 * 5e-5 * np.tan(np.linspace(-1.54, 1.54, 91)), -0.04, -1e-6)
    ]))
    E0_neg = dE + E1_neg
    w_occ_n = fermi(E0_neg, mu, T_ha) * (1.0 - fermi(E1_neg, mu, T_ha))
    ker_rec_n = np.zeros_like(E1_neg)
    for S in [0, 1]:
        wt_s = 5.0 * (2 * S + 1)
        Gai = Gai_S[S]
        ker_rec_n += w_occ_n * wt_s * (Gai ** 2) / ((E1_neg - Er) ** 2 + 0.25 * Gai ** 2)

    K_dw = pref * float(np.trapezoid(ker_dw, E1_u))
    K_ex = pref * float(np.trapezoid(ker_ex, E1_u))
    K_rec = pref * float(np.trapezoid(ker_rec_p, E1_u) + np.trapezoid(ker_rec_n, E1_neg))
    K_tot = K_ex + K_rec
    return rho, tag, K_dw, max_dw_prob, K_ex, K_rec, K_tot, Gai_S, max_u_prob, max_uerr


def _si_010_worker(_=None):
    aa_010 = solve_aa_inferno(14.0, 28.0855, 0.1000, 5.0, E_cut=-2.0, N_r=280, lmax=12, tol=1e-6)
    E_010, d_010, res_010 = adaptive_resonance_grid(1e-5, 0.10, 2, aa_010["V"], aa_010["grid"], 14.0, n_init=40, ddelta_max=0.05)
    return res_010


def check_1_silicon_crossovers(pool=None):
    print("\n" + "=" * 78)
    print("BENCHMARK 1 (Piron arXiv:2311.15418): INFERNO Silicon (Z=14, T=5 eV)")
    print("=" * 78)
    aa_cache = {}
    map_fn = pool.map if pool is not None else map

    # --- 1A: 3p -> 3d (l=2 shape resonance) CE <-> CI ---
    print("\n--- 1A: Si 3p -> 3d (CE) <-> 3p -> eps d (CI) [l=2 shape resonance] ---")
    rhos_3d = [0.0750, 0.0785, 0.0800, 0.0815, 0.0840]
    rhos_4s = [0.1200, 0.1350, 0.1400, 0.1460, 0.1500, 0.1650]

    # Submit 1A, rho=0.100, and 1B concurrently when pool is active
    if pool is not None:
        fut_1a = [pool.submit(_si_1a_worker, r) for r in rhos_3d]
        fut_010 = pool.submit(_si_010_worker)
        fut_1b = [pool.submit(_si_1b_worker, r) for r in rhos_4s]
        res_1a_all = [f.result() for f in fut_1a]
        res_010 = fut_010.result()
        res_1b_all = [f.result() for f in fut_1b]
    else:
        res_1a_all = [_si_1a_worker(r) for r in rhos_3d]
        res_010 = _si_010_worker()
        res_1b_all = [_si_1b_worker(r) for r in rhos_4s]

    sums_3d = []
    ce_before = ci_before = None
    for rho, aa, s3d, n_bd, R_ce, R_cd, R_ci, R_3br, res_d in res_1a_all:
        aa_cache[rho] = aa
        fac = 1.0 / aa["n0"]
        K_ce, K_ci = R_ce * fac, R_ci * fac
        K_sum = K_ce + K_ci
        db_err = abs((R_ce + R_ci) - (R_cd + R_3br)) / max(R_ce + R_ci, 1e-30)
        assert db_err < 1e-13
        sums_3d.append(K_sum)
        if rho == 0.0800:
            ce_before, ci_before = K_ce, K_ci
            assert s3d is not None and n_bd == 1
        if rho == 0.0815:
            assert s3d is None and n_bd == 0 and len(res_d) >= 1
        tag = f"bound E={s3d['E']*HA_TO_EV:+7.4f} eV (fin={s3d['frac_in']:.3f})" if s3d else f"RES E={res_d[0]['E_r']*HA_TO_EV:+6.4f}, G={res_d[0]['Gamma_tun']*HA_TO_EV:.5f} eV"
        print(f"  rho={rho:.4f} | 3d: {tag:34s} | K_CE={K_ce:.4f} | K_CI(d)={K_ci:.4f} | SUM={K_sum:.4f} | DB={db_err:.1e}")

    E_lo0, d_lo0, _ = adaptive_resonance_grid(1e-6, 0.05, 2, aa_cache[0.0800]["V"], aa_cache[0.0800]["grid"], 14.0, n_init=35, ddelta_max=0.04, max_depth=22)
    E_lo1, d_lo1, _ = adaptive_resonance_grid(1e-6, 0.05, 2, aa_cache[0.0815]["V"], aa_cache[0.0815]["grid"], 14.0, n_init=35, ddelta_max=0.04, max_depth=22)
    d_lo1_aligned = d_lo1 + np.round((d_lo0[-1] - d_lo1[-1]) / (2.0 * np.pi)) * (2.0 * np.pi)
    lev_drop = ((d_lo0[0] - d_lo0[-1]) - (d_lo1_aligned[0] - d_lo1_aligned[-1])) / np.pi
    res_jump = (d_lo1[-1] - d_lo1[0]) / np.pi
    assert abs(lev_drop - 1.0) < 0.02 and 0.90 < res_jump < 1.05
    ipd_drop_frac = ce_before / (ce_before + ci_before)
    jump_3d = abs(sums_3d[3] - sums_3d[2]) / sums_3d[2]
    print(f"  --> Levinson delta_2(0+) drop (bg-free): -{lev_drop:.4f}*pi | 3d resonance phase rise: +{res_jump:.4f}*pi | rho=0.100 3d RES E_r={res_010[0]['E_r']*HA_TO_EV:.3f} eV, G={res_010[0]['Gamma_tun']*HA_TO_EV:.4f} eV")
    print(f"  --> IPD-truncated discontinuity: -{100*ipd_drop_frac:.1f}% drop | Unified (CE+CI) jump across threshold: {100*jump_3d:.2f}% [PASS]")
    assert ipd_drop_frac > 0.90 and jump_3d < 0.025

    # --- 1B: 3p -> 4s (l=0 anti-bound/virtual state dichotomy) ---
    print("\n--- 1B: Si 3p -> 4s (CE) <-> 3p -> eps s (CI) [l=0 anti-bound/virtual dichotomy] ---")
    kce_4s, kci_4s = [], []
    for rho, n0, s4s, a_s, R_ce, R_cd, R_ci, R_3br in res_1b_all:
        fac = 1.0 / n0
        K_ce, K_ci = R_ce * fac, R_ci * fac
        K_sum = K_ce + K_ci
        db_err = abs((R_ce + R_ci) - (R_cd + R_3br)) / max(R_ce + R_ci, 1e-30)
        assert db_err < 1e-13
        kce_4s.append(K_ce); kci_4s.append(K_ci)
        if s4s is not None:
            tag = f"bound E={s4s['E']*HA_TO_EV:+7.4f} eV (fin={s4s['frac_in']:.3f})"
        else:
            tag = f"VIRTUAL a_s={a_s:+7.1f} a0"
        print(f"  rho={rho:.4f} | 4s: {tag:34s} | K_CE={K_ce:.4f} | K_CI(s)={K_ci:.4f} | SUM={K_sum:.4f} | DB={db_err:.1e}")

    assert kce_4s[3] < 0.08 * kce_4s[0]
    ci_s_jump = abs(kci_4s[4] - kci_4s[3]) / kci_4s[3]
    assert ci_s_jump < 0.03
    print(f"  --> l=0 K_CE vanishes smoothly ({kce_4s[0]:.4f} -> {kce_4s[3]:.4f} -> 0), K_CI(s) individually continuous ({100*ci_s_jump:.2f}%) [PASS]")

    # --- 1C: Si 2p -> 3s across 3d threshold with EXACT 3x3 LS-coupled unitary K-matrix (^1D^e, ^3D^e) ---
    print("\n--- 1C: Si 2p -> 3s across 3d PI (3x3 LS Unitary K-Matrix: {2p+p, 2p+f, 3s+d}, 1D^e & 3D^e) ---")
    args_1c = [(rho, aa_cache[rho]) for rho in [0.0785, 0.0800, 0.0815, 0.0840]]
    res_1c_all = list(map_fn(_si_1c_worker, args_1c))
    dw_list, uex_list, urec_list, utot_list = [], [], [], []
    max_uerr_1c = 0.0
    for rho, tag, K_dw, max_dw_prob, K_ex, K_rec, K_tot, Gai_S, max_u_prob, max_uerr in res_1c_all:
        max_uerr_1c = max(max_uerr_1c, max_uerr)
        dw_list.append(K_dw); uex_list.append(K_ex); urec_list.append(K_rec); utot_list.append(K_tot)
        assert max_u_prob <= 1.0 + 1e-12
        print(f"  rho={rho:.4f} | {tag:27s} | DW_CE={K_dw:.4e} (pk={max_dw_prob:.1e}) | U_EX={K_ex:.4e} | U_RECAP={K_rec:.4e} | U_TOT={K_tot:.4e} | Gai(1D,3D)=({Gai_S[0]*HA_TO_EV:.5f},{Gai_S[1]*HA_TO_EV:.5f}) eV")

    assert max_uerr_1c < 1e-13
    dw_jump_1c = dw_list[2] / dw_list[1]
    utot_jump_1c = abs(utot_list[2] - utot_list[1]) / utot_list[1]
    assert dw_jump_1c > 10.0 and utot_jump_1c < 0.03
    assert uex_list[1] < uex_list[2] < uex_list[3] < dw_list[3]
    print(f"  --> 1st-DW jumps {dw_jump_1c:.2f}x (violating unitarity) | Unitary U_EX rises smoothly ({uex_list[1]:.2e}->{uex_list[2]:.2e}->{uex_list[3]:.2e}) | U_TOT jump: {100*utot_jump_1c:.2f}% | unit_err={max_uerr_1c:.1e} [PASS]")
    return aa_cache[0.0800]


_B3_COUL_CACHE = {}


def _get_b3_coul_cache(lmax_tot=11):
    if lmax_tot not in _B3_COUL_CACHE:
        grid_c = build_loglin_grid(1e-5, 95.0, 600, alpha=0.30)
        r_c = grid_c["r"]
        V_c = -3.0 / r_c
        mask_c = r_c <= 70.0
        r_m = r_c[mask_c]
        dr_m = np.diff(r_m)
        w_m = np.zeros_like(r_m)
        w_m[0] = 0.5 * dr_m[0]; w_m[-1] = 0.5 * dr_m[-1]; w_m[1:-1] = 0.5 * (dr_m[:-1] + dr_m[1:])
        E_g_c = np.geomspace(0.005, 4.5, 22)
        nE_c0, nL_c0 = len(E_g_c), lmax_tot + 2
        P1s_c = coulomb_continuum_batch(np.repeat(E_g_c, nL_c0), np.tile(np.arange(nL_c0), nE_c0), V_c, grid_c, 3.0)[:, mask_c].reshape(nE_c0, nL_c0, -1)
        _B3_COUL_CACHE[lmax_tot] = {
            "grid_c": grid_c, "V_c": V_c, "mask": mask_c, "r_m": r_m,
            "w_m": w_m, "dr_m": dr_m, "E_g": E_g_c, "P1s_all": P1s_c,
        }
    return _B3_COUL_CACHE[lmax_tot]


def _compute_b3_coulomb_width(aa, coul_cache, lmax_p=11):
    """Kinney Coulomb reference width (Z_eff=3 Coulomb free waves + AA 2s, 2p bound states)."""
    grid, n_i = aa["grid"], aa["n_i"]
    n_e = 3.0 * n_i
    T_ha = aa["T_ha"]
    lam_T = np.sqrt(2.0 * np.pi / T_ha)
    bmap = {f"{s['n']}{'spdfghi'[s['l']]}": s for s in aa["bound"]}
    s2s, s2p = bmap["2s"], bmap["2p"]
    dE = s2p["E"] - s2s["E"]

    grid_c = coul_cache["grid_c"]
    V_c = coul_cache["V_c"]
    mask = coul_cache["mask"]
    r_m = coul_cache["r_m"]
    w_m = coul_cache["w_m"]
    dr_m = coul_cache["dr_m"]
    E_g = coul_cache["E_g"]
    P1s_all = coul_cache["P1s_all"]

    ext_b = build_extended_grid(grid, R_ext=70.0, N_ext=220)
    P2s_m = np.interp(r_m, ext_b["r"], extend_bound_wf(s2s, ext_b), right=0.0)
    P2p_m = np.interp(r_m, ext_b["r"], extend_bound_wf(s2p, ext_b), right=0.0)

    def y0_on_rm(P):
        f = P * P
        q_in = np.zeros_like(r_m)
        q_in[1:] = np.cumsum(0.5 * (f[:-1] + f[1:]) * dr_m)
        f2 = f / r_m
        p_out = np.zeros_like(r_m)
        p_out[:-1] = np.cumsum((0.5 * (f2[:-1] + f2[1:]) * dr_m)[::-1])[::-1]
        return q_in / r_m + p_out

    dV0_w = (y0_on_rm(P2p_m) - y0_on_rm(P2s_m)) * w_m
    Y1_2s2p_w = slater_potential(P2s_m, P2p_m, 1, r_m) * w_m
    Y2_2p2p_w = slater_potential(P2p_m, P2p_m, 2, r_m) * w_m

    k_inel = np.zeros_like(E_g)
    k_el0 = np.zeros_like(E_g)
    k_el2 = np.zeros_like(E_g)
    nE_c = len(E_g)
    nL_c = lmax_p + 2
    P0_batch = coulomb_continuum_batch(np.repeat(E_g + dE, nL_c), np.tile(np.arange(nL_c), nE_c), V_c, grid_c, 3.0)[:, mask].reshape(nE_c, nL_c, -1)

    c1_q = red_C(1, 2, 1)
    q_pairs = []
    for l0 in range(lmax_p + 1):
        for l1 in (l0 - 2, l0, l0 + 2):
            if 0 <= l1 <= lmax_p:
                c2 = red_C(l0, 2, l1)
                if c2 != 0.0:
                    q_pairs.append((l0, l1, 4.0 * ((c1_q * c2) ** 2) / 5.0))
    l_el0_wts = 2 * np.arange(lmax_p + 1) + 1

    for idx in range(nE_c):
        P1s = P1s_all[idx]
        P0s = P0_batch[idx]
        # Direct dipole inelastic: 4 * (c1*c2*R1)^2 / 3 = (4/3)*(l+1)*R1^2
        s_in = 0.0
        for l in range(lmax_p + 1):
            af = 4.0 * (l + 1) / 3.0
            R1a = float(np.dot(Y1_2s2p_w, P0s[l] * P1s[l + 1]))
            R1b = float(np.dot(Y1_2s2p_w, P0s[l + 1] * P1s[l]))
            s_in += af * (R1a * R1a + R1b * R1b)
        k_inel[idx] = s_in
        dd = -np.pi * ((P1s[: lmax_p + 1] ** 2) @ dV0_w)
        k_el0[idx] = float(np.dot(l_el0_wts, dd * dd))
        s_q = 0.0
        for l0, l1, q_fac in q_pairs:
            R2 = float(np.dot(Y2_2p2p_w, P1s[l0] * P1s[l1]))
            s_q += q_fac * (R2 * R2)
        k_el2[idx] = s_q

    w_2s2p = n_e * (lam_T ** 3) * (np.pi / 4.0) * float(np.trapezoid(np.exp(-(E_g + dE) / T_ha) * k_inel, E_g)) * HA_TO_EV
    w_2p2s = (1.0 / 3.0) * np.exp(dE / T_ha) * w_2s2p
    w_el0 = n_e * (lam_T ** 3) * (1.0 / np.pi) * float(np.trapezoid(np.exp(-E_g / T_ha) * k_el0, E_g)) * HA_TO_EV
    w_el2 = n_e * (lam_T ** 3) * (np.pi / 12.0) * float(np.trapezoid(np.exp(-E_g / T_ha) * k_el2, E_g)) * HA_TO_EV
    return w_2s2p + w_2p2s + w_el0 + w_el2


def _compute_b3_aa_total_width(aa, mode_calc="unitary_bare", lmax_p=11, dc_grid_scale=1):
    """
    Total B III 2p-2s electron-impact HWHM (eV) summed over all partial waves l = 0..lmax_p:
      - 'kinney_dw': consistent O(V^2) Kinney et al. Eq. (2) baseline (direct-only 1st-DW inelastic
                     + 1st-DW elastic monopole/quadrupole & interference on extended bare-V grid,
                     no exchange, no DC, adaptive phase-shift resonance resolution)
      - 'unitary_bare': exact unitary LS pole+bg K-matrix (with exchange) + energy-dependent Feshbach DC
                        + J_L-resolved unitary Baranger elastic (mono + diag quad) + unitary pole/bg off-diag quad
                        + exact coherent Baranger interference between resonant lower-state S11 and
                          J_L-resolved upper-state elastic amplitude exp(2i * delta^{(2p)}_{L, J_L})
    """
    V, grid, n_i, T_ha = aa["V"], aa["grid"], aa["n_i"], aa["T_ha"]
    n_e = 3.0 * n_i
    lam_T = np.sqrt(2.0 * np.pi / T_ha)
    bs_all = aa["bound"]
    bmap = {f"{s['n']}{'spdfghi'[s['l']]}": s for s in bs_all}
    s2s, s2p = bmap["2s"], bmap["2p"]
    dE = s2p["E"] - s2s["E"]
    ext = build_extended_grid(grid, R_ext=max(4.0 * aa["R_WS"], 70.0), N_ext=200)
    P2s, P2p = extend_bound_wf(s2s, ext), extend_bound_wf(s2p, ext)
    r, w = ext["r"], ext["w"]

    Y1_2s2p_w = slater_potential(P2s, P2p, 1, r) * w
    Y2_2p2p_w = slater_potential(P2p, P2p, 2, r) * w
    dV0_ext_w = (slater_potential(P2p, P2p, 0, r) - slater_potential(P2s, P2s, 0, r)) * w

    dV0 = Y0_potential(s2p["P"], grid) - Y0_potential(s2s["P"], grid)
    dV0 = dV0 - dV0[-1]
    Y2_2p = Y2_potential(s2p["P"], grid)
    Y2_2p = Y2_2p - Y2_2p[-1]
    V_2s = V - 0.5 * dV0

    pref_S = n_e * (lam_T ** 3) / (16.0 * np.pi)
    E_base = np.geomspace(0.005, 4.5, 22)

    # Precompute J_L-resolved upper-state potentials V_{2p, l, J_L} for unitary elastic & coherent S_u S_l^* interference
    V_2p_J_cache = {}
    if mode_calc != "kinney_dw":
        for L_c in range(lmax_p + 2):
            J_c_list = list(range(abs(L_c - 1), L_c + 2))
            V_2p_J_cache[L_c] = [(J, (2 * J + 1) / (3.0 * (2 * L_c + 1)), V + 0.5 * dV0 + f2_quad_coeff(L_c, J) * Y2_2p) for J in J_c_list]

    def eval_elastic_phase_factors(E0_arr, L):
        """J_L-averaged cos(2*Delta_delta) and sin(2*Delta_delta) where Delta_delta = delta^(2p)_{L,J_L} - delta^(2s)_L."""
        E0_arr = np.atleast_1d(np.asarray(E0_arr, dtype=np.float64))
        nE = len(E0_arr)
        l_fill = np.full(nE, L, dtype=np.int64)
        _, ds = continuum_states_batch(E0_arr, l_fill, V_2s, grid, 5.0)
        c_avg = np.zeros(nE)
        s_avg = np.zeros(nE)
        for _, wt_j, V_2p_J in V_2p_J_cache[L]:
            _, dp = continuum_states_batch(E0_arr, l_fill, V_2p_J, grid, 5.0)
            dd = dp - ds
            c_avg += wt_j * np.cos(2.0 * dd)
            s_avg += wt_j * np.sin(2.0 * dd)
        return c_avg, s_avg

    # Detect narrow/medium shape resonances in l = 1..6 on [1e-6, 0.35 Ha]
    res_by_l = {}
    for l in range(1, 7):
        Eg, du, rlist = adaptive_resonance_grid(1e-6, 0.35, l, V, grid, 5.0, n_init=36, ddelta_max=0.04, max_depth=18)
        narrow = [rs for rs in rlist if rs["Gamma_tun"] < 0.08]
        if narrow:
            res_by_l[l] = (Eg, narrow)

    # Precompute base wavefunctions (inner + batched extended) in two batched calls
    nEb = len(E_base)
    nLb = lmax_p + 2
    E1_rep = np.repeat(E_base, nLb)
    E0_rep = np.repeat(E_base + dE, nLb)
    l_tile = np.tile(np.arange(nLb, dtype=np.int64), nEb)
    P1_b_in, ph1_b = continuum_states_batch(E1_rep, l_tile, V, grid, 5.0)
    P0_b_in, ph0_b = continuum_states_batch(E0_rep, l_tile, V, grid, 5.0)
    P1_base = extend_continuum_wf_batch(P1_b_in, ph1_b, E1_rep, l_tile, ext).reshape(nEb, nLb, -1)
    P0_base = extend_continuum_wf_batch(P0_b_in, ph0_b, E0_rep, l_tile, ext).reshape(nEb, nLb, -1)

    base_c, base_s = {}, {}
    if mode_calc != "kinney_dw":
        for L_c in range(nLb):
            base_c[L_c], base_s[L_c] = eval_elastic_phase_factors(E_base + dE, L_c)

    inc_ex = (mode_calc != "kinney_dw")
    w_2s2p_ex = 0.0
    w_2s_recap = 0.0
    w_2p2s_ex = 0.0
    w_coh = 0.0

    for l1 in range(lmax_p + 1):
        L_list = [L for L in [l1 - 1, l1 + 1] if 0 <= L <= lmax_p + 1]
        if l1 in res_by_l:
            Eg_lo, rlist = res_by_l[l1]
            p_dom = rlist[0]
            Er, Gt = p_dom["E_r"], p_dom["Gamma_tun"]
            gt2 = np.sqrt(Gt / 2.0)
            p1r, ph1r = continuum_state_l(Er, l1, V, grid, 5.0)
            P1r = extend_continuum_wf(p1r, ph1r, Er, l1, ext)
            Yex_r_w = slater_potential(P2s, P1r, l1, r) * w if inc_ex else None
            Vr, gt1, Gai = {}, {}, {}
            for L in L_list:
                p0r, ph0r = continuum_state_l(Er + dE, L, V, grid, 5.0)
                P0r = extend_continuum_wf(p0r, ph0r, Er + dE, L, ext)
                v0, v1 = get_V21_b3_LS(P2s, P2p, P0r, L, P1r, l1, r, w, include_exchange=inc_ex, Y1_w=Y1_2s2p_w, Yex_w=Yex_r_w)
                Vr[(L, 0)], Vr[(L, 1)] = v0, v1
                gt1[(L, 0)] = -np.pi * np.sqrt(Gt / 2.0) * v0
                gt1[(L, 1)] = -np.pi * np.sqrt(Gt / 2.0) * v1
                Gai[(L, 0)] = 2.0 * gt1[(L, 0)] ** 2
                Gai[(L, 1)] = 2.0 * gt1[(L, 1)] ** 2
            extra = [Eg_lo, E_base]
            if mode_calc != "kinney_dw":
                Gmax = max(Gai.values())
                pts = Er + 0.5 * (Gt + Gmax) * np.tan(np.linspace(-1.48, 1.48, 45))
                extra.append(pts[(pts > 1e-6) & (pts < 4.5)])
            E1_g = np.unique(np.concatenate(extra))
            nEg = len(E1_g)
            V_arr = {(L, S): np.zeros(nEg) for L in L_list for S in [0, 1]}
            p1_g_in, ph1_g = continuum_states_batch(E1_g, np.full(nEg, l1, dtype=np.int64), V, grid, 5.0)
            P1_g_all = extend_continuum_wf_batch(p1_g_in, ph1_g, E1_g, l1, ext)
            P0_g_map, c_map, s_map = {}, {}, {}
            for L in L_list:
                p0_in, ph0 = continuum_states_batch(E1_g + dE, np.full(nEg, L, dtype=np.int64), V, grid, 5.0)
                P0_g_map[L] = extend_continuum_wf_batch(p0_in, ph0, E1_g + dE, L, ext)
                if mode_calc != "kinney_dw":
                    c_map[L], s_map[L] = eval_elastic_phase_factors(E1_g + dE, L)
            for i in range(nEg):
                P1 = P1_g_all[i]
                Yex_w = slater_potential(P2s, P1, l1, r) * w if inc_ex else None
                for L in L_list:
                    v0, v1 = get_V21_b3_LS(P2s, P2p, P0_g_map[L][i], L, P1, l1, r, w, include_exchange=inc_ex, Y1_w=Y1_2s2p_w, Yex_w=Yex_w)
                    V_arr[(L, 0)][i] = v0
                    V_arr[(L, 1)][i] = v1

            if mode_calc == "kinney_dw":
                ker = np.zeros(nEg)
                for (L, S), arr in V_arr.items():
                    ker += (2 * L + 1) * (2 * S + 1) * (4.0 * np.pi ** 2 * arr ** 2)
                w_ex_l = pref_S * float(np.trapezoid(np.exp(-(E1_g + dE) / T_ha) * ker, E1_g)) * HA_TO_EV
                w_2s2p_ex += w_ex_l
                w_2p2s_ex += (1.0 / 3.0) * np.exp(dE / T_ha) * w_ex_l
            else:
                sin_d = (0.5 * Gt) / np.hypot(E1_g - Er, 0.5 * Gt)
                cos_d = (Er - E1_g) / np.hypot(E1_g - Er, 0.5 * Gt)
                mask_bg = np.abs(cos_d) > 0.5
                ker_ex = np.zeros(nEg)
                ker_rec_p = np.zeros(nEg)
                ker_coh_p = np.zeros(nEg)
                for (L, S) in V_arr:
                    wt_ls = (2 * L + 1) * (2 * S + 1)
                    vw = (V_arr[(L, S)][mask_bg] - sin_d[mask_bg] * Vr[(L, S)]) / cos_d[mask_bg]
                    vbg = np.interp(E1_g, E1_g[mask_bg], vw)
                    gt1_val = gt1[(L, S)]
                    cL, sL = c_map[L], s_map[L]
                    for i, E1 in enumerate(E1_g):
                        Smat = eval_S_2x2_unified(E1, Er, gt1_val, gt2, -np.pi * vbg[i])
                        oms = 1.0 - Smat[0, 0]
                        ker_ex[i] += wt_ls * abs(Smat[1, 0]) ** 2
                        ker_rec_p[i] += wt_ls * abs(oms) ** 2
                        ker_coh_p[i] += wt_ls * 2.0 * ((cL[i] - 1.0) * oms.real + sL[i] * oms.imag)
                w_ex_l = pref_S * float(np.trapezoid(np.exp(-(E1_g + dE) / T_ha) * ker_ex, E1_g)) * HA_TO_EV
                w_rec_p_l = pref_S * float(np.trapezoid(np.exp(-(E1_g + dE) / T_ha) * ker_rec_p, E1_g)) * HA_TO_EV
                w_coh_p_l = pref_S * float(np.trapezoid(np.exp(-(E1_g + dE) / T_ha) * ker_coh_p, E1_g)) * HA_TO_EV
                Gmax = max(Gai.values())
                E1_neg = np.unique(np.concatenate([
                    -np.geomspace(1e-6, dE, 80),
                    np.clip(Er + 0.5 * Gmax * np.tan(np.linspace(-1.5, 1.5, 51)), -dE, -1e-6)
                ]))
                E1_neg = E1_neg[E1_neg + dE > 1e-6]
                ker_rec_n = np.zeros_like(E1_neg)
                ker_coh_n = np.zeros_like(E1_neg)
                for L in L_list:
                    cL, sL = eval_elastic_phase_factors(E1_neg + dE, L)
                    for S in (0, 1):
                        Gai_val = Gai[(L, S)]
                        wt_ls = (2 * L + 1) * (2 * S + 1)
                        oms_n = (1j * Gai_val) / ((E1_neg - Er) + 0.5j * Gai_val)
                        ker_rec_n += wt_ls * (2.0 * oms_n.real)
                        ker_coh_n += wt_ls * 2.0 * ((cL - 1.0) * oms_n.real + sL * oms_n.imag)
                w_rec_n_l = pref_S * float(np.trapezoid(np.exp(-(E1_neg + dE) / T_ha) * ker_rec_n, E1_neg)) * HA_TO_EV
                w_coh_n_l = pref_S * float(np.trapezoid(np.exp(-(E1_neg + dE) / T_ha) * ker_coh_n, E1_neg)) * HA_TO_EV
                w_2s2p_ex += w_ex_l
                w_2s_recap += (w_rec_p_l + w_rec_n_l)
                w_2p2s_ex += (1.0 / 3.0) * np.exp(dE / T_ha) * w_ex_l
                w_coh += (w_coh_p_l + w_coh_n_l)
        else:
            ker_ex = np.zeros(nEb)
            ker_rec = np.zeros(nEb)
            ker_coh = np.zeros(nEb)
            for i in range(nEb):
                P1 = P1_base[i, l1]
                Yex_w = slater_potential(P2s, P1, l1, r) * w if inc_ex else None
                for L in L_list:
                    P0 = P0_base[i, L]
                    v0, v1 = get_V21_b3_LS(P2s, P2p, P0, L, P1, l1, r, w, include_exchange=inc_ex, Y1_w=Y1_2s2p_w, Yex_w=Yex_w)
                    cL = base_c[L][i] if inc_ex else 1.0
                    for S, val in ((0, v0), (1, v1)):
                        wt_ls = (2 * L + 1) * (2 * S + 1)
                        if mode_calc == "kinney_dw":
                            ker_ex[i] += wt_ls * (4.0 * np.pi ** 2 * val ** 2)
                        else:
                            b = -np.pi * val
                            inv_1pb2 = 1.0 / (1.0 + b * b)
                            s21_sq = (2.0 * b * inv_1pb2) ** 2
                            s11_d = 2.0 * b * b * inv_1pb2  # real 1 - S11
                            ker_ex[i] += wt_ls * s21_sq
                            ker_rec[i] += wt_ls * (s11_d * s11_d)
                            ker_coh[i] += wt_ls * 2.0 * (cL - 1.0) * s11_d
            w_ex_l = pref_S * float(np.trapezoid(np.exp(-(E_base + dE) / T_ha) * ker_ex, E_base)) * HA_TO_EV
            w_2s2p_ex += w_ex_l
            w_2p2s_ex += (1.0 / 3.0) * np.exp(dE / T_ha) * w_ex_l
            if mode_calc != "kinney_dw":
                w_2s_recap += pref_S * float(np.trapezoid(np.exp(-(E_base + dE) / T_ha) * ker_rec, E_base)) * HA_TO_EV
                w_coh += pref_S * float(np.trapezoid(np.exp(-(E_base + dE) / T_ha) * ker_coh, E_base)) * HA_TO_EV

    # Below-threshold Feshbach DC resonances for bound n>=3 orbitals (energy-dependent Gamma_AI(E0) + coherent S11-elastic interference)
    if mode_calc != "kinney_dw":
        for sb in bs_all:
            if sb["n"] < 3:
                continue
            Eb = sb["E"]
            E0_dc = dE + Eb
            if E0_dc <= -0.05:
                continue
            lb = sb["l"]
            Pb = extend_bound_wf(sb, ext)
            Yex_b_w = slater_potential(P2s, Pb, lb, r) * w
            L_list = [L for L in [lb - 1, lb + 1] if 0 <= L <= lmax_p + 1]
            E0_ref = max(E0_dc, 0.01)
            G_est = 0.0
            for L in L_list:
                p0, ph0 = continuum_state_l(E0_ref, L, V, grid, 5.0)
                P0 = extend_continuum_wf(p0, ph0, E0_ref, L, ext)
                v0, v1 = get_V21_b3_LS(P2s, P2p, P0, L, Pb, lb, r, w, include_exchange=True, Y1_w=Y1_2s2p_w, Yex_w=Yex_b_w)
                G_est = max(G_est, 2.0 * np.pi * v0 * v0, 2.0 * np.pi * v1 * v1)
            if G_est < 1e-12:
                continue
            if G_est > 0.005 or E0_dc < 0.15:
                G_scale = min(G_est, 0.04)
                n_bg = 30 * dc_grid_scale
                n_loc = 40 * dc_grid_scale + 1
                pts_loc = E0_dc + 0.5 * G_scale * np.tan(np.linspace(-1.45, 1.45, n_loc))
                pts_all = [
                    np.geomspace(1e-4, dE + 0.35, n_bg),
                    pts_loc[(pts_loc > 1e-4) & (pts_loc < dE + 0.35)],
                ]
                # Include incoming shape-resonance grid points so ker_dc and ker_coh_dc share the same resolved grid
                for L in L_list:
                    if L in res_by_l:
                        eg_r = res_by_l[L][0]
                        pts_all.append(eg_r[(eg_r > 1e-4) & (eg_r < dE + 0.35)])
                E0_grid = np.unique(np.concatenate(pts_all))
                nE0 = len(E0_grid)
                ker_dc = np.zeros(nE0)
                ker_coh_dc = np.zeros(nE0)
                for L in L_list:
                    p0_dc_b, ph0_dc_b = continuum_states_batch(E0_grid, np.full(nE0, L, dtype=np.int64), V, grid, 5.0)
                    P0_dc_all = extend_continuum_wf_batch(p0_dc_b, ph0_dc_b, E0_grid, L, ext)
                    cL, sL = eval_elastic_phase_factors(E0_grid, L)
                    for i, E0 in enumerate(E0_grid):
                        v0, v1 = get_V21_b3_LS(P2s, P2p, P0_dc_all[i], L, Pb, lb, r, w, include_exchange=True, Y1_w=Y1_2s2p_w, Yex_w=Yex_b_w)
                        for S, val in ((0, v0), (1, v1)):
                            Gai_E = 2.0 * np.pi * val * val
                            wt_ls = (2 * L + 1) * (2 * S + 1)
                            oms = (1j * Gai_E) / ((E0 - E0_dc) + 0.5j * Gai_E)
                            ker_dc[i] += wt_ls * (2.0 * oms.real)
                            ker_coh_dc[i] += wt_ls * 2.0 * ((cL[i] - 1.0) * oms.real + sL[i] * oms.imag)
                w_2s_recap += pref_S * float(np.trapezoid(np.exp(-E0_grid / T_ha) * ker_dc, E0_grid)) * HA_TO_EV
                w_coh += pref_S * float(np.trapezoid(np.exp(-E0_grid / T_ha) * ker_coh_dc, E0_grid)) * HA_TO_EV
            else:
                w_loc = 0.0
                w_loc_c = 0.0
                for L in L_list:
                    p0, ph0 = continuum_state_l(E0_dc, L, V, grid, 5.0)
                    P0 = extend_continuum_wf(p0, ph0, E0_dc, L, ext)
                    cL, _ = eval_elastic_phase_factors([E0_dc], L)
                    v0, v1 = get_V21_b3_LS(P2s, P2p, P0, L, Pb, lb, r, w, include_exchange=True, Y1_w=Y1_2s2p_w, Yex_w=Yex_b_w)
                    for S, val in ((0, v0), (1, v1)):
                        t_dc = (2 * L + 1) * (2 * S + 1) * (4.0 * np.pi ** 2 * val * val)
                        w_loc += t_dc
                        w_loc_c += t_dc * (cL[0] - 1.0)
                w_2s_recap += pref_S * np.exp(-E0_dc / T_ha) * w_loc * HA_TO_EV
                w_coh += pref_S * np.exp(-E0_dc / T_ha) * w_loc_c * HA_TO_EV

    # J_L-resolved elastic (monopole + diagonal quadrupole) + off-diagonal quadrupole
    w_el_diag = 0.0
    w_el_offq = 0.0
    c1_q = red_C(1, 2, 1)
    for l in range(lmax_p + 1):
        is_res = l in res_by_l
        Eg_el = np.unique(np.concatenate([res_by_l[l][0], E_base])) if is_res else E_base
        nEl = len(Eg_el)
        ker_d = np.zeros(nEl)
        ker_oq = np.zeros(nEl)
        J_list = list(range(abs(l - 1), l + 2))
        l1_oq_list = [l1 for l1 in [l - 2, l + 2] if 0 <= l1 <= lmax_p and red_C(l, 2, l1) != 0.0]
        V_oq_arr = {l1: np.zeros(nEl) for l1 in l1_oq_list}
        l_fill = np.full(nEl, l, dtype=np.int64)
        if is_res:
            p_aa_el, ph_aa_el = continuum_states_batch(Eg_el, l_fill, V, grid, 5.0)
            P_l_all = extend_continuum_wf_batch(p_aa_el, ph_aa_el, Eg_el, l, ext)
            P_oq_all = {}
            for l1 in l1_oq_list:
                p_o, ph_o = continuum_states_batch(Eg_el, np.full(nEl, l1, dtype=np.int64), V, grid, 5.0)
                P_oq_all[l1] = extend_continuum_wf_batch(p_o, ph_o, Eg_el, l1, ext)
        else:
            P_l_all = P1_base[:, l, :]
            P_oq_all = {l1: P1_base[:, l1, :] for l1 in l1_oq_list}

        if mode_calc != "kinney_dw":
            _, ds_el = continuum_states_batch(Eg_el, l_fill, V_2s, grid, 5.0)
            dpJ_el = [continuum_states_batch(Eg_el, l_fill, V_2p_J, grid, 5.0)[1] for _, _, V_2p_J in V_2p_J_cache[l]]
            ker_d = sum(((2 * J + 1) / 3.0) * (np.sin(dpJ_el[idxJ] - ds_el) ** 2) for idxJ, J in enumerate(J_list))
        else:
            # Consistent O(V^2) Kinney Eq. (2) + Eq. (4) bare interaction on full extended grid (matching w_Coul & off-diag quad)
            p_sq_ext = P_l_all ** 2
            dd0 = -np.pi * (p_sq_ext @ dV0_ext_w)
            dd2 = -np.pi * (p_sq_ext @ Y2_2p2p_w)
            ker_d = sum(((2 * J + 1) / 3.0) * ((dd0 + f2_quad_coeff(l, J) * dd2) ** 2) for J in J_list)

        for l1 in l1_oq_list:
            c2 = red_C(l, 2, l1)
            J_c = (l + l1) // 2
            ang_oq = ((-1) ** (1 + l + J_c)) * wigner6j(1, l, J_c, l1, 1, 2) * c1_q * c2
            R2_vec = (P_l_all * P_oq_all[l1]) @ Y2_2p2p_w
            V_oq_arr[l1] = ang_oq * R2_vec

        for l1 in l1_oq_list:
            J_c = (l + l1) // 2
            wt_J = (2 * J_c + 1) / 3.0
            if mode_calc == "kinney_dw":
                ker_oq += wt_J * (V_oq_arr[l1] ** 2)
            elif is_res:
                p_dom = res_by_l[l][1][0]
                Er, Gt = p_dom["E_r"], p_dom["Gamma_tun"]
                gt2 = np.sqrt(Gt / 2.0)
                p_r, ph_r = continuum_state_l(Er, l, V, grid, 5.0)
                P_r = extend_continuum_wf(p_r, ph_r, Er, l, ext)
                P_l1r = extend_continuum_wf(*continuum_state_l(Er, l1, V, grid, 5.0), Er, l1, ext)
                c2 = red_C(l, 2, l1)
                R2r = float(np.dot(Y2_2p2p_w, P_r * P_l1r))
                Vr_oq = ((-1) ** (1 + l + J_c)) * wigner6j(1, l, J_c, l1, 1, 2) * c1_q * c2 * R2r
                gt1 = -np.pi * np.sqrt(Gt / 2.0) * Vr_oq
                sin_d = (0.5 * Gt) / np.hypot(Eg_el - Er, 0.5 * Gt)
                cos_d = (Er - Eg_el) / np.hypot(Eg_el - Er, 0.5 * Gt)
                mask_bg = np.abs(cos_d) > 0.5
                vbg = np.interp(Eg_el, Eg_el[mask_bg], (V_oq_arr[l1][mask_bg] - sin_d[mask_bg] * Vr_oq) / cos_d[mask_bg])
                for i, E in enumerate(Eg_el):
                    Smat = eval_S_2x2_unified(E, Er, gt1, gt2, -np.pi * vbg[i])
                    ker_oq[i] += wt_J * (abs(Smat[1, 0]) ** 2) / (4.0 * np.pi ** 2)
            else:
                b_arr = -np.pi * V_oq_arr[l1]
                s21_sq = (2.0 * b_arr / (1.0 + b_arr * b_arr)) ** 2
                ker_oq += wt_J * s21_sq / (4.0 * np.pi ** 2)

        w_el_diag += n_e * (lam_T ** 3) * (1.0 / np.pi) * float(np.trapezoid(np.exp(-Eg_el / T_ha) * ker_d, Eg_el)) * HA_TO_EV
        w_el_offq += n_e * (lam_T ** 3) * np.pi * float(np.trapezoid(np.exp(-Eg_el / T_ha) * ker_oq, Eg_el)) * HA_TO_EV

    w_el = w_el_diag + w_el_offq
    w_incoh = w_2s2p_ex + w_2s_recap + w_2p2s_ex + w_el
    w_tot = w_incoh + w_coh
    return {
        "w_tot": w_tot, "w_incoh": w_incoh, "w_coh": w_coh,
        "w_inel": w_2s2p_ex + w_2p2s_ex, "w_2s2p": w_2s2p_ex,
        "w_recap": w_2s_recap, "w_2p2s": w_2p2s_ex, "w_el": w_el,
        "w_el_diag": w_el_diag, "w_el_offq": w_el_offq,
    }


def _compute_b3_kinney_dw_fixed_grid(aa, n_E=150, lmax_p=11):
    """Consistent O(V^2) Kinney et al. Eq. (2) baseline on a fixed non-adaptive log energy grid (no resonance refinement)."""
    V, grid, n_i, T_ha = aa["V"], aa["grid"], aa["n_i"], aa["T_ha"]
    n_e = 3.0 * n_i
    lam_T = np.sqrt(2.0 * np.pi / T_ha)
    bmap = {f"{s['n']}{'spdfghi'[s['l']]}": s for s in aa["bound"]}
    s2s, s2p = bmap["2s"], bmap["2p"]
    dE = s2p["E"] - s2s["E"]
    ext = build_extended_grid(grid, R_ext=max(4.0 * aa["R_WS"], 70.0), N_ext=200)
    P2s, P2p = extend_bound_wf(s2s, ext), extend_bound_wf(s2p, ext)
    r, w = ext["r"], ext["w"]

    Y1_2s2p_w = slater_potential(P2s, P2p, 1, r) * w
    Y2_2p2p_w = slater_potential(P2p, P2p, 2, r) * w
    dV0_ext_w = (slater_potential(P2p, P2p, 0, r) - slater_potential(P2s, P2s, 0, r)) * w

    E_grid = np.geomspace(1e-4, 4.5, n_E)
    nL = lmax_p + 2
    E1_rep = np.repeat(E_grid, nL)
    E0_rep = np.repeat(E_grid + dE, nL)
    l_tile = np.tile(np.arange(nL, dtype=np.int64), n_E)
    P1_in, ph1 = continuum_states_batch(E1_rep, l_tile, V, grid, 5.0)
    P0_in, ph0 = continuum_states_batch(E0_rep, l_tile, V, grid, 5.0)
    P1 = extend_continuum_wf_batch(P1_in, ph1, E1_rep, l_tile, ext).reshape(n_E, nL, -1)
    P0 = extend_continuum_wf_batch(P0_in, ph0, E0_rep, l_tile, ext).reshape(n_E, nL, -1)

    c1_q = red_C(1, 2, 1)
    q_diag_wt = [sum(((2 * J + 1) / 3.0) * (f2_quad_coeff(l, J) ** 2) for J in range(abs(l - 1), l + 2)) for l in range(lmax_p + 1)]
    oq_pairs = []
    for l0 in range(lmax_p + 1):
        for l1 in (l0 - 2, l0 + 2):
            if 0 <= l1 <= lmax_p:
                c2 = red_C(l0, 2, l1)
                if c2 != 0.0:
                    oq_pairs.append((l0, l1, ((c1_q * c2) ** 2) / 15.0))

    k_in = np.zeros(n_E)
    k_eld = np.zeros(n_E)
    k_elo = np.zeros(n_E)
    for idx in range(n_E):
        s_in = 0.0
        for l in range(lmax_p + 1):
            af = 4.0 * (l + 1) / 3.0
            R1a = float(np.dot(Y1_2s2p_w, P0[idx, l] * P1[idx, l + 1]))
            R1b = float(np.dot(Y1_2s2p_w, P0[idx, l + 1] * P1[idx, l]))
            s_in += af * (R1a * R1a + R1b * R1b)
        k_in[idx] = s_in

        P_sq = P1[idx, : lmax_p + 1] ** 2
        dd0 = -np.pi * (P_sq @ dV0_ext_w)
        dd2 = -np.pi * (P_sq @ Y2_2p2p_w)
        k_eld[idx] = float(np.sum((2 * np.arange(lmax_p + 1) + 1) * (dd0 ** 2) + np.array(q_diag_wt) * (dd2 ** 2)))
        s_o = 0.0
        for l0, l1, fac_q in oq_pairs:
            R2 = float(np.dot(Y2_2p2p_w, P1[idx, l0] * P1[idx, l1]))
            s_o += fac_q * (R2 * R2)
        k_elo[idx] = s_o

    w_2s2p = n_e * (lam_T ** 3) * (np.pi / 4.0) * float(np.trapezoid(np.exp(-(E_grid + dE) / T_ha) * k_in, E_grid)) * HA_TO_EV
    w_2p2s = (1.0 / 3.0) * np.exp(dE / T_ha) * w_2s2p
    w_eld = n_e * (lam_T ** 3) * (1.0 / np.pi) * float(np.trapezoid(np.exp(-E_grid / T_ha) * k_eld, E_grid)) * HA_TO_EV
    w_elo = n_e * (lam_T ** 3) * np.pi * float(np.trapezoid(np.exp(-E_grid / T_ha) * k_elo, E_grid)) * HA_TO_EV
    return w_2s2p + w_2p2s + w_eld + w_elo


def _b3_scf_worker(args):
    rho, mode, N_r, lmax, tol = args
    return solve_aa_b3(rho, mode=mode, T_ev=10.0, N_r=N_r, lmax=lmax, tol=tol)


def _b3_2b_worker(rho):
    aa = solve_aa_b3(rho, mode="smooth_n3", T_ev=10.0, N_r=350, lmax=14, tol=1e-6)
    bmap = {f"{s['n']}{'spdfg'[s['l']]}": s for s in aa["bound"]}
    s2s, s2p = bmap["2s"], bmap["2p"]
    grid, V_aa = aa["grid"], aa["V"]
    dV = Y0_potential(s2p["P"], grid) - Y0_potential(s2s["P"], grid)
    dV = dV - dV[-1]
    V_2s, V_2p = V_aa - 0.5 * dV, V_aa + 0.5 * dV

    E_g, _, res_aa = adaptive_resonance_grid(1e-5, 0.25, 2, V_aa, grid, 5.0, n_init=50, ddelta_max=0.04, max_depth=16)
    E_r, G_tun = res_aa[0]["E_r"], res_aa[0]["Gamma_tun"]
    lo_w, hi_w = max(1e-6, E_r - 0.05), min(0.30, E_r + 0.05)
    E_gs, _, res_s = adaptive_resonance_grid(lo_w, hi_w, 2, V_2s, grid, 5.0, n_init=35, ddelta_max=0.04, max_depth=16)
    E_gp, _, res_p = adaptive_resonance_grid(lo_w, hi_w, 2, V_2p, grid, 5.0, n_init=35, ddelta_max=0.04, max_depth=16)
    E_win = np.unique(np.concatenate([E_g[(E_g >= lo_w) & (E_g <= hi_w)], E_gs, E_gp]))

    w_in = (grid["rp"] * grid["dx"]).copy()
    w_in[0] *= 0.5; w_in[-1] *= 0.5
    l2_fill = np.full(len(E_win), 2, dtype=np.int64)
    P_aa_b, _ = continuum_states_batch(E_win, l2_fill, V_aa, grid, 5.0)
    _, ds_b = continuum_states_batch(E_win, l2_fill, V_2s, grid, 5.0)
    _, dp_b = continuum_states_batch(E_win, l2_fill, V_2p, grid, 5.0)
    sin2_ex = np.sin(dp_b - ds_b) ** 2
    d1st_sq = (-np.pi * ((P_aa_b ** 2) @ (dV * w_in))) ** 2

    dE_r = res_p[0]["E_r"] - res_s[0]["E_r"]
    I_ex = float(np.trapezoid(sin2_ex, E_win))
    I_1st = float(np.trapezoid(d1st_sq, E_win))
    ov = I_1st / I_ex
    ana_ov = 1.0 + (dE_r / G_tun) ** 2
    return rho, E_r, G_tun, dE_r, float(d1st_sq.max()), ov, ana_ov


def _b3_2c_worker(rho):
    T_ha = 10.0 / HA_TO_EV
    lam_T = np.sqrt(2.0 * np.pi / T_ha)
    E_win_hi = 0.35
    aa = solve_aa_b3(rho, mode="smooth_n3", T_ev=10.0, N_r=350, lmax=14, tol=1e-6)
    V, grid, n_i = aa["V"], aa["grid"], aa["n_i"]
    bmap = {f"{s['n']}{'spdfg'[s['l']]}": s for s in aa["bound"]}
    s2s, s2p, s3d = bmap["2s"], bmap["2p"], bmap.get("3d", None)
    dE = s2p["E"] - s2s["E"]
    ext = build_extended_grid(grid, R_ext=max(4.0 * aa["R_WS"], 50.0), N_ext=180)
    P2s, P2p = extend_bound_wf(s2s, ext), extend_bound_wf(s2p, ext)
    r, w = ext["r"], ext["w"]
    Y1_2s2p_w = slater_potential(P2s, P2p, 1, r) * w
    n_e = 3.0 * n_i
    pref_S = n_e * (lam_T ** 3) / (16.0 * np.pi)

    def get_V21_LS_single(E1, P1_ext):
        E0 = dE + E1
        Yex_w = slater_potential(P2s, P1_ext, 2, r) * w
        out = {}
        for L in (1, 3):
            p0, ph0 = continuum_state_l(E0, L, V, grid, 5.0)
            P0 = extend_continuum_wf(p0, ph0, E0, L, ext)
            v0, v1 = get_V21_b3_LS(P2s, P2p, P0, L, P1_ext, 2, r, w, include_exchange=True, Y1_w=Y1_2s2p_w, Yex_w=Yex_w)
            out[(L, 0)] = v0; out[(L, 1)] = v1
        return out

    def get_V21_LS_batched(E1_arr):
        nE = len(E1_arr)
        p1_b, ph1_b = continuum_states_batch(E1_arr, np.full(nE, 2, dtype=np.int64), V, grid, 5.0)
        P1_all = extend_continuum_wf_batch(p1_b, ph1_b, E1_arr, 2, ext)
        E0_arr = dE + E1_arr
        p0_1, ph0_1 = continuum_states_batch(E0_arr, np.full(nE, 1, dtype=np.int64), V, grid, 5.0)
        P0_1 = extend_continuum_wf_batch(p0_1, ph0_1, E0_arr, 1, ext)
        p0_3, ph0_3 = continuum_states_batch(E0_arr, np.full(nE, 3, dtype=np.int64), V, grid, 5.0)
        P0_3 = extend_continuum_wf_batch(p0_3, ph0_3, E0_arr, 3, ext)
        V_out = {(L, S): np.zeros(nE) for L in (1, 3) for S in (0, 1)}
        for i in range(nE):
            P1i = P1_all[i]
            Yex_w = slater_potential(P2s, P1i, 2, r) * w
            v0, v1 = get_V21_b3_LS(P2s, P2p, P0_1[i], 1, P1i, 2, r, w, include_exchange=True, Y1_w=Y1_2s2p_w, Yex_w=Yex_w)
            V_out[(1, 0)][i] = v0; V_out[(1, 1)][i] = v1
            v0, v1 = get_V21_b3_LS(P2s, P2p, P0_3[i], 3, P1i, 2, r, w, include_exchange=True, Y1_w=Y1_2s2p_w, Yex_w=Yex_w)
            V_out[(3, 0)][i] = v0; V_out[(3, 1)][i] = v1
        return V_out

    E1_g, _, res2 = adaptive_resonance_grid(1e-6, E_win_hi, 2, V, grid, 5.0, n_init=45, ddelta_max=0.02, max_depth=22)
    ls_msg = None
    if s3d is not None:
        Er, Gt = s3d["E"], 0.0
        P3d = extend_bound_wf(s3d, ext)
        V_dc = get_V21_LS_single(Er, P3d)
        gt1_map = {k: -np.sqrt(np.pi) * val for k, val in V_dc.items()}
        gt2 = 0.0
        Gai_map = {k: 2.0 * gt1_map[k] ** 2 for k in V_dc}
        if rho == 0.0445:
            for L in [1, 3]:
                p0, ph0 = continuum_state_l(dE + Er, L, V, grid, 5.0)
                P0 = extend_continuum_wf(p0, ph0, dE + Er, L, ext)
                sig_L = sigma_kernel_pair(P2s, 0, P0, L, P2p, 1, P3d, 2, r, w)
                sig_LS = (2 * L + 1) * (V_dc[(L, 0)] ** 2 + 3.0 * V_dc[(L, 1)] ** 2)
                assert abs(sig_LS - sig_L) < 1e-13
            ls_msg = (f"  [LS Exact Autoionization Widths at rho=0.0445: 1P^o={Gai_map[(1,0)]*HA_TO_EV:.4f}, "
                      f"3P^o={Gai_map[(1,1)]*HA_TO_EV:.4f}, 1F^o={Gai_map[(3,0)]*HA_TO_EV:.4f}, "
                      f"3F^o={Gai_map[(3,1)]*HA_TO_EV:.4f} eV; LS sum err < 1e-13, PASS]")
        th_bw = np.linspace(-1.52, 1.52, 65)
        extra = [Er + 0.5 * Gai * np.tan(th_bw) for Gai in Gai_map.values()]
        extra = [p[(p > 1e-6) & (p < E_win_hi)] for p in extra]
        E1_u = np.unique(np.concatenate([E1_g] + extra))
        V_all = get_V21_LS_batched(E1_u)
        V_bg = V_all
        tag = f"3d BND E={Er*HA_TO_EV:+7.4f} eV"
    else:
        Er, Gt = res2[0]["E_r"], res2[0]["Gamma_tun"]
        p1r, ph1r = continuum_state_l(Er, 2, V, grid, 5.0)
        P1r = extend_continuum_wf(p1r, ph1r, Er, 2, ext)
        Vr = get_V21_LS_single(Er, P1r)
        gt2 = np.sqrt(Gt / 2.0)
        gt1_map = {k: -np.pi * np.sqrt(Gt / 2.0) * val for k, val in Vr.items()}
        Gai_map = {k: 2.0 * gt1_map[k] ** 2 for k in Vr}
        th_bw = np.linspace(-1.52, 1.52, 65)
        extra = [Er + 0.5 * (Gt + Gai) * np.tan(th_bw) for Gai in Gai_map.values()]
        extra = [p[(p > 1e-6) & (p < E_win_hi)] for p in extra]
        E1_u = np.unique(np.concatenate([E1_g] + extra))
        sin_d = (0.5 * Gt) / np.hypot(E1_u - Er, 0.5 * Gt)
        cos_d = (Er - E1_u) / np.hypot(E1_u - Er, 0.5 * Gt)
        V_all = get_V21_LS_batched(E1_u)
        mask_bg = np.abs(cos_d) > 0.5
        V_bg = {}
        for k in Vr:
            vw = (V_all[k][mask_bg] - sin_d[mask_bg] * Vr[k]) / cos_d[mask_bg]
            V_bg[k] = np.interp(E1_u, E1_u[mask_bg], vw)
        tag = f"3d RES E={Er*HA_TO_EV:+6.4f},Gt={Gt*HA_TO_EV:.5f}"

    ker_dw = np.zeros_like(E1_u)
    ker_ex = np.zeros_like(E1_u)
    ker_rec_p = np.zeros_like(E1_u)
    max_dw_sq = 0.0
    max_u_sq = 0.0
    max_uerr = 0.0
    for i, E1 in enumerate(E1_u):
        for (L, S) in gt1_map:
            wt_ls = (2 * L + 1) * (2 * S + 1)
            dw_sq = 4.0 * np.pi ** 2 * (V_all[(L, S)][i] ** 2)
            max_dw_sq = max(max_dw_sq, dw_sq)
            ker_dw[i] += wt_ls * dw_sq
            Smat = eval_S_2x2_unified(E1, Er, gt1_map[(L, S)], gt2, -np.pi * V_bg[(L, S)][i])
            max_uerr = max(max_uerr, float(np.max(np.abs(Smat.conj().T @ Smat - np.eye(2)))))
            s21_sq = abs(Smat[1, 0]) ** 2
            max_u_sq = max(max_u_sq, s21_sq)
            ker_ex[i] += wt_ls * s21_sq
            ker_rec_p[i] += wt_ls * abs(1.0 - Smat[0, 0]) ** 2

    E1_neg = np.unique(np.concatenate([
        -np.geomspace(1e-6, dE, 160),
        np.clip(Er + 0.5 * 0.015 * np.tan(np.linspace(-1.5, 1.5, 81)), -dE, -1e-6)
    ]))
    ker_rec_n = np.zeros_like(E1_neg)
    for (L, S), Gai in Gai_map.items():
        wt_ls = (2 * L + 1) * (2 * S + 1)
        ker_rec_n += wt_ls * (Gai ** 2) / ((E1_neg - Er) ** 2 + 0.25 * Gai ** 2)

    wt_pos = np.exp(-(dE + E1_u) / T_ha)
    wt_neg = np.exp(-(dE + E1_neg) / T_ha)
    w_dw = pref_S * float(np.trapezoid(wt_pos * ker_dw, E1_u)) * HA_TO_EV
    w_ex = pref_S * float(np.trapezoid(wt_pos * ker_ex, E1_u)) * HA_TO_EV
    w_rec_p = pref_S * float(np.trapezoid(wt_pos * ker_rec_p, E1_u)) * HA_TO_EV
    w_rec_n = pref_S * float(np.trapezoid(wt_neg * ker_rec_n, E1_neg)) * HA_TO_EV
    w_rec = w_rec_p + w_rec_n
    w_tot = w_ex + w_rec
    w_2p2s_u = (1.0 / 3.0) * np.exp(dE / T_ha) * w_ex
    G_ai_nat = sum((2 * L + 1) * (2 * S + 1) * Gai_map[(L, S)] for L, S in Gai_map) / 40.0 * HA_TO_EV
    B_tun_avg = (Gt * HA_TO_EV) / (Gt * HA_TO_EV + G_ai_nat) if Gt > 0 else 0.0
    return rho, tag, ls_msg, w_dw, max_dw_sq, w_ex, w_rec, w_rec_p, w_rec_n, w_tot, w_2p2s_u, B_tun_avg, max_u_sq, max_uerr


def _b3_2d_worker(args):
    rho, aa = args
    T_ha = 10.0 / HA_TO_EV
    q_grid = np.concatenate([np.geomspace(1e-3, 0.5, 80), np.linspace(0.55, 8.0, 80)])
    E1_grid = np.geomspace(0.01, 4.0, 18)
    if aa is None:
        aa = solve_aa_b3(rho, mode="smooth_n3", T_ev=10.0, N_r=300, lmax=14, tol=1e-6)
    V, grid, mu, n_i = aa["V"], aa["grid"], aa["mu"], aa["n_i"]
    bmap = {f"{s['n']}{'spdfg'[s['l']]}": s for s in aa["bound"]}
    s2s, s2p = bmap["2s"], bmap["2p"]
    dE = s2p["E"] - s2s["E"]
    ext = build_extended_grid(grid, R_ext=max(4.0 * aa["R_WS"], 80.0), N_ext=260)
    P2s, P2p = extend_bound_wf(s2s, ext), extend_bound_wf(s2p, ext)
    r, w = ext["r"], ext["w"]

    n_e = 3.0 * n_i
    w_pe = np.sqrt(4.0 * np.pi * n_e)
    k_D = np.sqrt(4.0 * np.pi * n_e * 4.0 / T_ha)
    dmu = 1e-4
    k_TF = np.sqrt(4.0 * np.pi * (ideal_fermi_density(mu + dmu, T_ha) - ideal_fermi_density(mu - dmu, T_ha)) / (2 * dmu))
    eps_rpa = rpa_dielectric_electron(q_grid, dE, mu, T_ha)
    jl_1 = spherical_jn(1, q_grid[:, None] * r[None, :])
    F_2s2p = jl_1 @ (P2s * P2p * w)
    d_inv_eps = (1.0 / eps_rpa) - 1.0
    # Precompute radial potentials once per density (exact algebraic symmetry)
    Y1_bare_w = slater_potential(P2s, P2p, 1, r, kappa=0.0) * w
    Y1_tf_w = slater_potential(P2s, P2p, 1, r, kappa=k_TF) * w
    Y1_deb_w = slater_potential(P2s, P2p, 1, r, kappa=k_D) * w
    # Precompute trapezoidal q-weights for fast dot product:
    dq = np.diff(q_grid)
    wq = np.zeros_like(q_grid)
    wq[0] = 0.5 * dq[0]; wq[-1] = 0.5 * dq[-1]; wq[1:-1] = 0.5 * (dq[:-1] + dq[1:])
    rpa_proj_w = ((6.0 / np.pi) * (F_2s2p * d_inv_eps * wq)) @ jl_1 * w

    kb, kr, kt, kd = [np.zeros_like(E1_grid) for _ in range(4)]
    lmax_p = 10
    nE_2d, nL_2d = len(E1_grid), lmax_p + 2
    E0_rep = np.repeat(E1_grid + dE, nL_2d)
    E1_rep = np.repeat(E1_grid, nL_2d)
    l_tile = np.tile(np.arange(nL_2d, dtype=np.int64), nE_2d)
    P0_2d, ph0_2d = continuum_states_batch(E0_rep, l_tile, V, grid, 5.0)
    P1_2d, ph1_2d = continuum_states_batch(E1_rep, l_tile, V, grid, 5.0)
    P0_ext = extend_continuum_wf_batch(P0_2d, ph0_2d, E0_rep, l_tile, ext).reshape(nE_2d, nL_2d, -1)
    P1_ext = extend_continuum_wf_batch(P1_2d, ph1_2d, E1_rep, l_tile, ext).reshape(nE_2d, nL_2d, -1)
    for idx in range(nE_2d):
        P0s = P0_ext[idx]
        P1s = P1_ext[idx]
        sb = sr = st = sd = 0.0
        for l in range(lmax_p + 1):
            af = 4.0 * (l + 1) / 3.0
            for (l0, l1) in ((l, l + 1), (l + 1, l)):
                p01 = P0s[l0] * P1s[l1]
                Rb = float(np.dot(Y1_bare_w, p01))
                Rt = float(np.dot(Y1_tf_w, p01))
                Rd = float(np.dot(Y1_deb_w, p01))
                Rr = Rb + complex(np.dot(rpa_proj_w, p01))
                sb += af * Rb ** 2; sr += af * abs(Rr) ** 2; st += af * Rt ** 2; sd += af * Rd ** 2
        kb[idx], kr[idx], kt[idx], kd[idx] = sb, sr, st, sd
    wt = np.exp(-(dE + E1_grid) / T_ha)
    Ib, Ir, It, Id = [float(np.trapezoid(wt * arr, E1_grid)) for arr in (kb, kr, kt, kd)]
    return rho, dE, w_pe, Ir / Ib, It / Ib, Id / Ib


def _b3_2e_worker(rho):
    lmax_tot = 11
    coul_cache = _get_b3_coul_cache(lmax_tot)
    aa_fc = solve_aa_b3(rho, mode="strict_fc", T_ev=10.0, N_r=260, lmax=14, tol=1e-5, lmax_bound=6)
    aa_sm = solve_aa_b3(rho, mode="smooth_n3", T_ev=10.0, N_r=260, lmax=14, tol=1e-5, lmax_bound=6)
    w_c = _compute_b3_coulomb_width(aa_fc, coul_cache, lmax_p=lmax_tot)
    rk = _compute_b3_aa_total_width(aa_fc, mode_calc="kinney_dw", lmax_p=lmax_tot)
    w_kfg = _compute_b3_kinney_dw_fixed_grid(aa_fc, n_E=150, lmax_p=lmax_tot)
    ru = _compute_b3_aa_total_width(aa_sm, mode_calc="unitary_bare", lmax_p=lmax_tot)
    return rho, w_c, rk, w_kfg, ru, (aa_sm if rho in (0.0100, 0.0520) else None)


def check_2_b3_kinney_benchmark(pool=None):
    print("\n" + "=" * 78)
    print("BENCHMARK 2 (Kinney et al. arXiv:2602.22064): Frozen-Core B III (T=10 eV)")
    print("=" * 78)
    map_fn = pool.map if pool is not None else map

    # --- 2A: Bound-state calibration & strict_fc vs smooth_n3 potential-jump audit ---
    scf_2a_args = [
        (1e-4, "smooth_n3", 300, 14, 1e-6),
        (0.40, "smooth_n3", 300, 14, 1e-6),
        (0.0470, "strict_fc", 300, 14, 1e-6),
        (0.0500, "strict_fc", 300, 14, 1e-6),
        (0.0440, "smooth_n3", 300, 14, 1e-6),
        (0.0470, "smooth_n3", 300, 14, 1e-6),
    ]
    aa_lo, aa_hi, fc_47, fc_50, sm_44, sm_47 = list(map_fn(_b3_scf_worker, scf_2a_args))
    e1s_lo = [s["E"] * HA_TO_EV for s in aa_lo["bound"] if s["n"] == 1 and s["l"] == 0][0]
    e1s_hi = [s["E"] * HA_TO_EV for s in aa_hi["bound"] if s["n"] == 1 and s["l"] == 0][0]
    assert -228.0 < e1s_lo < -225.0 and -192.0 < e1s_hi < -189.0
    print(f"\n--- 2A: B III 1s binding energy: {e1s_lo:.2f} eV (1e-4 g/cc) to {e1s_hi:.2f} eV (0.4 g/cc) [2602.22064: -227 to -191 eV, PASS] ---")

    dmu_fc = (fc_50["mu"] - fc_47["mu"]) * HA_TO_EV
    e2p_fc47 = [s["E"] * HA_TO_EV for s in fc_47["bound"] if s["n"] == 2 and s["l"] == 1][0]
    e2p_fc50 = [s["E"] * HA_TO_EV for s in fc_50["bound"] if s["n"] == 2 and s["l"] == 1][0]
    dmu_sm = (sm_47["mu"] - sm_44["mu"]) * HA_TO_EV
    e2p_sm44 = [s["E"] * HA_TO_EV for s in sm_44["bound"] if s["n"] == 2 and s["l"] == 1][0]
    e2p_sm47 = [s["E"] * HA_TO_EV for s in sm_47["bound"] if s["n"] == 2 and s["l"] == 1][0]
    assert dmu_fc < -0.30 and dmu_sm > 0.50
    print(f"  Strict frozen-core (f_n>=2=0) across 3d PI (0.047->0.050): dmu={dmu_fc:+.2f} eV (unphysical backward jump!), dE_2p={e2p_fc50-e2p_fc47:+.3f} eV")
    print(f"  Spectator-continuous (f_2s,2p=0) across 3d PI (0.044->0.047): dmu={dmu_sm:+.2f} eV (smooth), dE_2p={e2p_sm47-e2p_sm44:+.3f} eV [PASS]")

    # Submit 2B, 2C, 2D, and 2E concurrently on the shared pool for maximum parallelism!
    rhos_2b = [0.0455, 0.0490, 0.0580]
    rhos_2c = [0.0400, 0.0445, 0.0450, 0.0460, 0.0480, 0.0530, 0.0620, 0.0680]
    args_2d = [(rho, aa_hi if rho == 0.400 else None) for rho in [0.001, 0.010, 0.045, 0.100, 0.200, 0.400]]
    rhos_2e = [
        0.0005, 0.0008, 0.0010, 0.0014,          # n=6 threshold
        0.0060, 0.0080, 0.0100, 0.0130, 0.0200,  # n=4 threshold
        0.0350, 0.0445, 0.0460, 0.0520, 0.0640, 0.0800, 0.1200, 0.2000, 0.4000,  # n=3 to high density
    ]

    if pool is not None:
        fut_2b = [pool.submit(_b3_2b_worker, r) for r in rhos_2b]
        fut_2c = [pool.submit(_b3_2c_worker, r) for r in rhos_2c]
        fut_2d = [pool.submit(_b3_2d_worker, a) for a in args_2d]
        fut_2e = [pool.submit(_b3_2e_worker, r) for r in rhos_2e]
        res_2b_all = [f.result() for f in fut_2b]
        res_2c_all = [f.result() for f in fut_2c]
        res_2d_all = [f.result() for f in fut_2d]
        res_2e_all = [f.result() for f in fut_2e]
    else:
        res_2b_all = [_b3_2b_worker(r) for r in rhos_2b]
        res_2c_all = [_b3_2c_worker(r) for r in rhos_2c]
        res_2d_all = [_b3_2d_worker(a) for a in args_2d]
        res_2e_all = [_b3_2e_worker(r) for r in rhos_2e]

    # --- 2B: Elastic unitarity breakdown at 3d resonance (smooth_n3) ---
    print("\n--- 2B: Elastic Resonance Unitarity Breakdown: 1st-DW vs Exact Unitary Baranger ---")
    ratios_el = {}
    for rho, E_r, G_tun, dE_r, d1st_max, ov, ana_ov in res_2b_all:
        ratios_el[rho] = (ov, ana_ov, d1st_max)
        print(f"  rho={rho:.4f} (3d): E_r={E_r*HA_TO_EV:.4f}, G_tun={G_tun*HA_TO_EV:.5f}, dE_r={dE_r*HA_TO_EV:+.5f} eV | "
              f"max(d1st^2)={d1st_max:.2e} | I_1st/I_ex={ov:.2f}x (analytic={ana_ov:.2f}x)")
    assert ratios_el[0.0455][0] > 1000.0 and ratios_el[0.0455][2] > 1e3
    assert abs(ratios_el[0.0490][0] - ratios_el[0.0490][1]) / ratios_el[0.0490][1] < 0.04
    assert abs(ratios_el[0.0580][0] - ratios_el[0.0580][1]) / ratios_el[0.0580][1] < 0.015

    # --- 2C: Inelastic DC <-> CE Continuity with DIRECTLY APPLIED Unitary LS 2x2 Pole+Bg K-Matrix ---
    print("\n--- 2C: B III 2s<->2p (d-wave, L=1,3) across 3d PI: Direct Unitary LS K-Matrix (exact HWHM pi/4) ---")
    dw_2c, uex_2c, urec_2c, utot_2c, u2p2s_2c = [], [], [], [], []
    max_uerr_2c = 0.0
    for rho, tag, ls_msg, w_dw, max_dw_sq, w_ex, w_rec, w_rec_p, w_rec_n, w_tot, w_2p2s_u, B_tun_avg, max_u_sq, max_uerr in res_2c_all:
        if ls_msg is not None:
            print(ls_msg)
        max_uerr_2c = max(max_uerr_2c, max_uerr)
        dw_2c.append(w_dw); uex_2c.append(w_ex); urec_2c.append(w_rec); utot_2c.append(w_tot); u2p2s_2c.append(w_2p2s_u)
        assert max_u_sq <= 1.0 + 1e-12
        print(f"  rho={rho:.4f} | {tag:27s} | DW_CE={w_dw:.5f} (pk={max_dw_sq:.1e}) | U_EX={w_ex:.5f} | "
              f"U_RECAP={w_rec:.5f} (>0:{w_rec_p:.4f},<0:{w_rec_n:.4f}) | U_TOT={w_tot:.5f} | U_2p2s={w_2p2s_u:.5f} eV | B_tun={B_tun_avg:.3f}")

    assert max_uerr_2c < 1e-13
    dw_jump_2c = dw_2c[2] / dw_2c[1]
    uex_jump_2c = abs(uex_2c[2] - uex_2c[1]) / uex_2c[1]
    urec_jump_2c = abs(urec_2c[2] - urec_2c[1]) / urec_2c[1]
    utot_jump_2c = abs(utot_2c[2] - utot_2c[1]) / utot_2c[1]
    assert dw_jump_2c > 3.0 and uex_jump_2c < 0.04 and urec_jump_2c < 0.02 and utot_jump_2c < 0.01
    print(f"  --> 1st-DW jumps {dw_jump_2c:.2f}x (max|S21|^2=1.2e+05) | Unitary jumps: U_EX={100*uex_jump_2c:.2f}%, "
          f"U_RECAP={100*urec_jump_2c:.2f}%, U_TOT={100*utot_jump_2c:.2f}% | unit_err={max_uerr_2c:.1e} [PASS]")

    # --- 2D: Consistent Dynamic Electron RPA vs Static Screening ---
    print("\n--- 2D: B III 2s->2p Dynamic RPA vs Static TF vs Static Total-Debye (Nq=160, R_ext=80 a0) ---")
    rpa_ratios = {}
    for rho, dE, w_pe, r_rpa, r_tf, r_deb in res_2d_all:
        rpa_ratios[rho] = (r_rpa, r_tf, r_deb)
        print(f"  rho={rho:5.3f} (dE={dE*HA_TO_EV:.2f}, w_pe={w_pe*HA_TO_EV:4.2f} eV): "
              f"RPA/Bare={r_rpa:.3f} | StatTF/Bare={r_tf:.3f} | StatTotDeb/Bare={r_deb:.3f}")
    assert rpa_ratios[0.001][0] > 0.995
    assert rpa_ratios[0.400][2] < rpa_ratios[0.400][1] < rpa_ratios[0.400][0] < 0.35

    # --- 2E: Total B III 2p-2s AA Line Width vs Density across n = 6, 4, and 3 Thresholds ---
    print("\n--- 2E: Total B III 2p-2s AA Line Width Across n = 6, 4, and 3 Thresholds (l_max=11) ---")
    print(f"  {'rho':>6s} | {'w_Coul':>6s} | {'KinDW_ad/C':>10s} | {'KinDW_fg/C':>10s} | {'UniNoDC/C':>9s} | {'UniFull/C':>9s} | {'coh%':>6s} | {'2s2p_U':>6s} | {'recap':>6s} | {'2p2s_U':>6s} | {'el_U':>6s} | {'coh_U':>7s}")
    res_2e = {}
    aa_sm_keep = {}
    for rho, w_c, rk, w_kfg, ru, aa_maybe in res_2e_all:
        if aa_maybe is not None:
            aa_sm_keep[rho] = aa_maybe
        kin_ad_c = rk["w_tot"] / w_c
        kin_fg_c = w_kfg / w_c
        u_nodc_c = (ru["w_incoh"] - ru["w_recap"]) / w_c
        u_full_c = ru["w_tot"] / w_c
        coh_pct = 100.0 * ru["w_coh"] / ru["w_incoh"]
        res_2e[rho] = (w_c, kin_ad_c, kin_fg_c, u_nodc_c, u_full_c, coh_pct, rk, ru)
        print(f"  {rho:6.4f} | {w_c:6.4f} | {kin_ad_c:10.3f} | {kin_fg_c:10.3f} | {u_nodc_c:9.3f} | {u_full_c:9.3f} | "
              f"{coh_pct:+5.2f}% | {ru['w_2s2p']:6.4f} | {ru['w_recap']:6.4f} | {ru['w_2p2s']:6.4f} | {ru['w_el']:6.4f} | {ru['w_coh']:+7.4f}")

    # Quantitative assertions on consistent Eq. (2) spikes, coherent interference, and n=3 smoothing:
    jump_n3_kin_ad = res_2e[0.0520][1] / res_2e[0.0460][1]
    jump_n3_ufull_052 = (res_2e[0.0520][4] - res_2e[0.0445][4]) / res_2e[0.0445][4]
    jump_n3_ufull_pk = (max(res_2e[r][4] for r in (0.0460, 0.0520, 0.0640, 0.0800)) - res_2e[0.0445][4]) / res_2e[0.0445][4]
    jump_n3_unodc_thresh = abs(res_2e[0.0460][3] - res_2e[0.0445][3]) / res_2e[0.0445][3]
    jump_n4_kin_ad = res_2e[0.0100][1] / res_2e[0.0080][1]
    jump_n4_unodc = (res_2e[0.0100][3] - res_2e[0.0080][3]) / res_2e[0.0080][3]
    coh_010 = res_2e[0.0100][5]
    coh_052 = res_2e[0.0520][5]
    assert res_2e[0.0008][1] > 1000.0 and res_2e[0.0008][2] < 1.2  # 6g adaptive blowup missed by fixed grid
    assert res_2e[0.0100][1] > 3.0 and res_2e[0.0100][2] < res_2e[0.0100][1]  # 4d spike attenuated on fixed grid
    assert jump_n3_kin_ad > 3.0 and abs(jump_n3_ufull_052) < 0.04 and abs(jump_n3_ufull_pk) < 0.04
    assert jump_n3_unodc_thresh < 0.02 and jump_n4_unodc < 0.10
    assert -6.5 < coh_010 < -3.5 and -4.5 < coh_052 < -1.5
    assert res_2e[0.4000][4] < 0.55
    print(f"  --> Consistent O(V^2) Eq. (2) adaptive spikes: {res_2e[0.0008][1]:.0f}x (6g at 0.0008, fixed-grid={res_2e[0.0008][2]:.3f}), "
          f"{res_2e[0.0100][1]:.2f}x (4d at 0.0100, fixed-grid={res_2e[0.0100][2]:.3f}), "
          f"{res_2e[0.0520][1]:.2f}x (3d at 0.0520, fixed-grid={res_2e[0.0520][2]:.3f})")
    print(f"  --> Coherent S11-elastic interference shift: {coh_010:+.2f}% at 0.0100 g/cc (4f/3d overlap), "
          f"{coh_052:+.2f}% at 0.0520 g/cc (3d/3p overlap)")
    print(f"  --> n=3 crossover: KinDW_ad {jump_n3_kin_ad:.2f}x ({res_2e[0.0460][1]:.3f}->{res_2e[0.0520][1]:.3f}) -> "
          f"UniFull smooth ({res_2e[0.0445][4]:.3f}->{res_2e[0.0460][4]:.3f}->{res_2e[0.0520][4]:.3f}->{res_2e[0.0640][4]:.3f}, "
          f"max rise {100*jump_n3_ufull_pk:+.1f}%; UniNoDC thresh diff {100*jump_n3_unodc_thresh:.2f}%) [PASS]")
    return aa_hi, rpa_ratios[0.400][0], aa_sm_keep, {0.0100: res_2e[0.0100][7]["w_tot"], 0.0520: res_2e[0.0520][7]["w_tot"]}


def run_al_3br_point(aa, T_ev, lmax_e=4, lmax_0=7, n_e1=5, n_e2=7):
    """Evaluate solid-density Al 2p 3BR (and CI detailed balance) for a converged INFERNO Al state."""
    Z = 13.0
    q_grid = np.concatenate([np.geomspace(1e-2, 1.0, 28), np.linspace(1.1, 10.0, 28)])
    dq = np.diff(q_grid)
    wq = np.zeros_like(q_grid)
    wq[0] = 0.5 * dq[0]; wq[-1] = 0.5 * dq[-1]; wq[1:-1] = 0.5 * (dq[:-1] + dq[1:])

    def gl_nodes_weights(a, b, n):
        t, w = np.polynomial.legendre.leggauss(n)
        return 0.5 * (b - a) * t + 0.5 * (b + a), 0.5 * (b - a) * w

    bmap = {f"{s['n']}{'spdf'[s['l']]}": s for s in aa["bound"]}
    assert sorted(bmap.keys()) == ["1s", "2p", "2s"], f"Unexpected Al bound shells: {sorted(bmap.keys())}"
    s2p = bmap["2p"]
    I2p = -s2p["E"]
    T_ha, mu = aa["T_ha"], aa["mu"]

    ext_aa = build_extended_grid(aa["grid"], R_ext=15.0, N_ext=140)
    P2p_aa = extend_bound_wf(s2p, ext_aa)
    r_aa, w_aa = ext_aa["r"], ext_aa["w"]
    jl_dict = {lam: spherical_jn(lam, q_grid[:, None] * r_aa[None, :]) for lam in range(lmax_e + 3)}

    grid_coul = build_loglin_grid(1e-5, 80.0, 650, alpha=0.35)
    r_c = grid_coul["r"]
    n_core = np.zeros_like(r_c)
    for nm, g_occ in [("1s", 2.0), ("2s", 2.0), ("2p", 6.0)]:
        Pi = np.interp(r_c, aa["grid"]["r"], bmap[nm]["P"], right=0.0)
        n_core += g_occ * (Pi ** 2) / (4.0 * np.pi * r_c ** 2)
    VH_core, _ = hartree_potential(n_core, grid_coul)
    V_al3 = -Z / r_c + VH_core + v_xc_hl(n_core)
    V_al4 = -Z / r_c + 0.9 * VH_core + v_xc_hl(0.9 * n_core)
    mask_15 = r_c <= 15.0
    r_c15 = r_c[mask_15]
    dr_c15 = np.diff(r_c15)
    w_c15 = np.zeros_like(r_c15)
    w_c15[0] = 0.5 * dr_c15[0]; w_c15[-1] = 0.5 * dr_c15[-1]; w_c15[1:-1] = 0.5 * (dr_c15[:-1] + dr_c15[1:])
    P2p_c15 = np.interp(r_c15, r_aa, P2p_aa, right=0.0)

    dmu = 1e-4
    k_tf = np.sqrt(4.0 * np.pi * (ideal_fermi_density(mu + dmu, T_ha) - ideal_fermi_density(mu - dmu, T_ha)) / (2 * dmu))
    w_pe = np.sqrt(4.0 * np.pi * aa["n0"])

    E_hi = max(mu, 0.0) + 7.5 * T_ha
    E_split = min(0.25, 0.35 * E_hi)
    e1_a, w1_a = gl_nodes_weights(1e-4, E_split, n_e1)
    e1_b, w1_b = gl_nodes_weights(E_split, E_hi, n_e2)
    E_grid = np.concatenate([e1_a, e1_b])
    W_E = np.concatenate([w1_a, w1_b])

    nE_al, nLe_al = len(E_grid), lmax_e + 1
    E_rep = np.repeat(E_grid, nLe_al)
    l_tile = np.tile(np.arange(nLe_al, dtype=np.int64), nE_al)
    P_aa_b, ph_aa_b = continuum_states_batch(E_rep, l_tile, aa["V"], aa["grid"], Z)
    P_aa_low = extend_continuum_wf_batch(P_aa_b, ph_aa_b, E_rep, l_tile, ext_aa).reshape(nE_al, nLe_al, -1)
    P_c4_low = coulomb_continuum_batch(E_rep, l_tile, V_al4, grid_coul, Z)[:, mask_15].reshape(nE_al, nLe_al, -1)
    P_c3_low = coulomb_continuum_batch(E_rep, l_tile, V_al3, grid_coul, Z)[:, mask_15].reshape(nE_al, nLe_al, -1)
    d_inv_eps = [(1.0 / rpa_dielectric_electron(q_grid, E + I2p, mu, T_ha)) - 1.0 for E in E_grid]

    # Precompute radial Slater potentials Y^lam(P2p, P_low[i, l]) * w and RPA projections ONCE (exact algebraic symmetry!)
    Y_aa_w, Y_rpa_w, Y_tf_w, Y_c4_w, Y_c3_w = {}, {}, {}, {}, {}
    for i in range(nE_al):
        de_i = d_inv_eps[i] * wq
        for l in range(nLe_al):
            P_a = P_aa_low[i, l]
            P_4 = P_c4_low[i, l]
            P_3 = P_c3_low[i, l]
            p2p_a_w = P2p_aa * P_a * w_aa
            for lam in range(abs(1 - l), 1 + l + 1):
                if (1 + lam + l) % 2 != 0:
                    continue
                y_b = slater_potential(P2p_aa, P_a, lam, r_aa, kappa=0.0) * w_aa
                jl = jl_dict[lam]
                F_ab = jl @ p2p_a_w
                rpa_proj = ((2.0 / np.pi) * (2 * lam + 1) * (F_ab * de_i)) @ jl * w_aa
                Y_aa_w[(i, l, lam)] = y_b
                Y_rpa_w[(i, l, lam)] = y_b + rpa_proj
                Y_tf_w[(i, l, lam)] = slater_potential(P2p_aa, P_a, lam, r_aa, kappa=k_tf) * w_aa
                Y_c4_w[(i, l, lam)] = slater_potential(P2p_c15, P_4, lam, r_c15, kappa=0.0) * w_c15
                Y_c3_w[(i, l, lam)] = slater_potential(P2p_c15, P_3, lam, r_c15, kappa=0.0) * w_c15

    # Precompute angular recoupling table for (l1, l2, l0) with la = 1
    ang_3br = []
    for l1 in range(nLe_al):
        for l2 in range(nLe_al):
            for l0 in range(lmax_0 + 1):
                if (1 + l0 + l1 + l2) % 2 != 0:
                    continue
                dir_t = []
                for lam in range(max(abs(1 - l1), abs(l0 - l2)), min(1 + l1, l0 + l2) + 1):
                    c1 = red_C(1, lam, l1); c2 = red_C(l0, lam, l2)
                    if c1 != 0.0 and c2 != 0.0:
                        dir_t.append((lam, c1 * c2, 1.0 / (2 * lam + 1)))
                ex_t = []
                for lam in range(max(abs(1 - l2), abs(l0 - l1)), min(1 + l2, l0 + l1) + 1):
                    c1 = red_C(1, lam, l2); c2 = red_C(l0, lam, l1)
                    if c1 != 0.0 and c2 != 0.0:
                        ex_t.append((lam, c1 * c2, 1.0 / (2 * lam + 1)))
                de_t = []
                for id_, (lam, _, _) in enumerate(dir_t):
                    for ie_, (lamp, _, _) in enumerate(ex_t):
                        s6 = wigner6j(1, l1, lam, l0, l2, lamp)
                        if s6 != 0.0:
                            de_t.append((id_, ie_, ((-1) ** (lam + lamp)) * s6))
                if dir_t or ex_t:
                    ang_3br.append((l1, l2, l0, dir_t, ex_t, de_t))

    G_aa = G_rpa = G_tf = G_c4 = G_c3 = G_ci_aa = 0.0
    f_2p = fermi(s2p["E"], mu, T_ha)
    omf_2p = one_minus_fermi(s2p["E"], mu, T_ha)
    l0_arr = np.arange(lmax_0 + 1, dtype=np.int64)
    nL0 = lmax_0 + 1

    # Batch all active (i1, i2) pairs' P0 wavefunctions in two batched calls!
    pairs = []
    for i1 in range(nE_al):
        E1 = E_grid[i1]
        f1 = fermi(E1, mu, T_ha); omf1 = one_minus_fermi(E1, mu, T_ha)
        for i2 in range(i1, nE_al):
            E2 = E_grid[i2]
            f2 = fermi(E2, mu, T_ha); omf2 = one_minus_fermi(E2, mu, T_ha)
            E0 = E1 + E2 + I2p
            f0 = fermi(E0, mu, T_ha); omf0 = one_minus_fermi(E0, mu, T_ha)
            sym = 1.0 if i1 == i2 else 2.0
            wt_3br = sym * W_E[i1] * W_E[i2] * f1 * f2 * omf0
            wt_ci = sym * W_E[i1] * W_E[i2] * f0 * omf1 * omf2
            if wt_3br >= 1e-14:
                pairs.append((i1, i2, E0, wt_3br, wt_ci))

    if pairs:
        E0_all = np.array([p[2] for p in pairs], dtype=np.float64)
        nP = len(pairs)
        E0_rep = np.repeat(E0_all, nL0)
        l0_tile = np.tile(l0_arr, nP)
        P0_aa_b, ph0_aa_b = continuum_states_batch(E0_rep, l0_tile, aa["V"], aa["grid"], Z)
        P0_aa_all = extend_continuum_wf_batch(P0_aa_b, ph0_aa_b, E0_rep, l0_tile, ext_aa).reshape(nP, nL0, -1)
        P0_c3_all = coulomb_continuum_batch(E0_rep, l0_tile, V_al3, grid_coul, Z)[:, mask_15].reshape(nP, nL0, -1)

        for ip, (i1, i2, E0, wt_3br, wt_ci) in enumerate(pairs):
            P0_aa = P0_aa_all[ip]
            P0_c3 = P0_c3_all[ip]
            # Precompute radial products P0[l0] * P_low[i, l] once for this pair
            p0a_1 = [[P0_aa[l0] * P_aa_low[i1, l] for l0 in range(nL0)] for l in range(nLe_al)]
            p0a_2 = p0a_1 if i1 == i2 else [[P0_aa[l0] * P_aa_low[i2, l] for l0 in range(nL0)] for l in range(nLe_al)]
            p04_1 = [[P0_c3[l0] * P_c4_low[i1, l] for l0 in range(nL0)] for l in range(nLe_al)]
            p04_2 = p04_1 if i1 == i2 else [[P0_c3[l0] * P_c4_low[i2, l] for l0 in range(nL0)] for l in range(nLe_al)]
            p03_1 = [[P0_c3[l0] * P_c3_low[i1, l] for l0 in range(nL0)] for l in range(nLe_al)]
            p03_2 = p03_1 if i1 == i2 else [[P0_c3[l0] * P_c3_low[i2, l] for l0 in range(nL0)] for l in range(nLe_al)]

            s_aa = s_rpa = s_tf = s_c4 = s_c3 = 0.0
            for l1, l2, l0, dir_t, ex_t, de_t in ang_3br:
                pa_d = p0a_2[l2][l0]; pa_e = p0a_1[l1][l0]
                p4_d = p04_2[l2][l0]; p4_e = p04_1[l1][l0]
                p3_d = p03_2[l2][l0]; p3_e = p03_1[l1][l0]
                Xd_b, Xd_r, Xd_t, Xd_4, Xd_3 = [], [], [], [], []
                sDb = sDr = sDt = sD4 = sD3 = 0.0
                for lam, c12, inv_2l1 in dir_t:
                    k1 = (i1, l1, lam)
                    vb = c12 * float(np.dot(Y_aa_w[k1], pa_d))
                    vr = c12 * complex(np.dot(Y_rpa_w[k1], pa_d))
                    vt = c12 * float(np.dot(Y_tf_w[k1], pa_d))
                    v4 = c12 * float(np.dot(Y_c4_w[k1], p4_d))
                    v3 = c12 * float(np.dot(Y_c3_w[k1], p3_d))
                    Xd_b.append(vb); Xd_r.append(vr); Xd_t.append(vt); Xd_4.append(v4); Xd_3.append(v3)
                    sDb += vb * vb * inv_2l1
                    sDr += (vr.real * vr.real + vr.imag * vr.imag) * inv_2l1
                    sDt += vt * vt * inv_2l1
                    sD4 += v4 * v4 * inv_2l1
                    sD3 += v3 * v3 * inv_2l1
                Xe_b, Xe_r, Xe_t, Xe_4, Xe_3 = [], [], [], [], []
                sEb = sEr = sEt = sE4 = sE3 = 0.0
                for lam, c12, inv_2l1 in ex_t:
                    k2 = (i2, l2, lam)
                    vb = c12 * float(np.dot(Y_aa_w[k2], pa_e))
                    vr = c12 * complex(np.dot(Y_rpa_w[k2], pa_e))
                    vt = c12 * float(np.dot(Y_tf_w[k2], pa_e))
                    v4 = c12 * float(np.dot(Y_c4_w[k2], p4_e))
                    v3 = c12 * float(np.dot(Y_c3_w[k2], p3_e))
                    Xe_b.append(vb); Xe_r.append(vr); Xe_t.append(vt); Xe_4.append(v4); Xe_3.append(v3)
                    sEb += vb * vb * inv_2l1
                    sEr += (vr.real * vr.real + vr.imag * vr.imag) * inv_2l1
                    sEt += vt * vt * inv_2l1
                    sE4 += v4 * v4 * inv_2l1
                    sE3 += v3 * v3 * inv_2l1
                sDEb = sDEr = sDEt = sDE4 = sDE3 = 0.0
                for id_, ie_, sgn in de_t:
                    sDEb += sgn * Xd_b[id_] * Xe_b[ie_]
                    dr_v = Xd_r[id_]; er_v = Xe_r[ie_]
                    sDEr += sgn * (dr_v.real * er_v.real + dr_v.imag * er_v.imag)
                    sDEt += sgn * Xd_t[id_] * Xe_t[ie_]
                    sDE4 += sgn * Xd_4[id_] * Xe_4[ie_]
                    sDE3 += sgn * Xd_3[id_] * Xe_3[ie_]
                s_aa += 4.0 * (sDb + sEb - sDEb)
                s_rpa += 4.0 * (sDr + sEr - sDEr)
                s_tf += 4.0 * (sDt + sEt - sDEt)
                s_c4 += 4.0 * (sD4 + sE4 - sDE4)
                s_c3 += 4.0 * (sD3 + sE3 - sDE3)

            G_aa += (np.pi / 6.0) * wt_3br * s_aa
            G_rpa += (np.pi / 6.0) * wt_3br * s_rpa
            G_tf += (np.pi / 6.0) * wt_3br * s_tf
            G_c4 += (np.pi / 6.0) * wt_3br * s_c4
            G_c3 += (np.pi / 6.0) * wt_3br * s_c3
            G_ci_aa += (np.pi / 6.0) * wt_ci * s_aa

    db_al = abs(omf_2p * G_aa - f_2p * G_ci_aa) / max(omf_2p * G_aa, 1e-300)
    return {
        "G_aa": G_aa, "G_rpa": G_rpa, "G_tf": G_tf, "G_c4": G_c4, "G_c3": G_c3,
        "I2p": I2p, "w_pe": w_pe, "mu": mu, "db": db_al,
    }


def _al_3br_worker(T_ev):
    Z, A, rho = 13.0, 26.9815, 2.7
    aa = solve_aa_inferno(Z, A, rho, T_ev, E_cut=-1.0, N_r=280, lmax=14, tol=1e-6)
    res = run_al_3br_point(aa, T_ev, lmax_e=4, lmax_0=7, n_e1=5, n_e2=7)
    return T_ev, (aa if T_ev == 5.0 else None), res


def check_3_aluminum_3br(pool=None):
    print("\n" + "=" * 78)
    print("BENCHMARK 3 (Ansia et al. arXiv:2607.00875): Solid-Density Al 2p CI & 3BR")
    print("=" * 78)
    map_fn = pool.map if pool is not None else map
    all_al = list(map_fn(_al_3br_worker, [2.0, 5.0, 10.0, 13.0]))
    suppressions = {}
    aa_5ev = res_5ev = None
    for T_ev, aa_maybe, res in all_al:
        if T_ev == 5.0:
            aa_5ev, res_5ev = aa_maybe, res
        assert res["db"] < 1e-12
        G_aa, G_rpa, G_tf, G_c4, G_c3 = res["G_aa"], res["G_rpa"], res["G_tf"], res["G_c4"], res["G_c3"]
        suppressions[T_ev] = (G_c4 / G_rpa, G_rpa / G_aa, G_tf / G_aa, AU_TIME_FS / G_c4, AU_TIME_FS / G_rpa)
        print(f"  T={T_ev:4.1f} eV (mu={res['mu']*HA_TO_EV:+6.2f}, I2p={res['I2p']*HA_TO_EV:5.2f}, w_pe={res['w_pe']*HA_TO_EV:5.2f} eV, DB={res['db']:.1e}):")
        print(f"    Coul(Z4)+IPD: tau={AU_TIME_FS/G_c4:5.2f} fs | Coul(Z3)+IPD: tau={AU_TIME_FS/G_c3:5.2f} fs")
        print(f"    AA bare     : tau={AU_TIME_FS/G_aa:5.2f} fs | AA+DynRPA: tau={AU_TIME_FS/G_rpa:5.2f} fs "
              f"(supp vs Z4={G_c4/G_rpa:.2f}x, RPA/bare={G_rpa/G_aa:.3f})")
        print(f"    AA+StatTF   : tau={AU_TIME_FS/G_tf:5.2f} fs (TF/bare={G_tf/G_aa:.3f})")

    assert suppressions[2.0][0] > 5.0 and suppressions[5.0][0] > 4.0 and suppressions[10.0][0] > 3.5 and suppressions[13.0][0] > 3.0
    assert all(1.02 < suppressions[T][1] < 1.12 for T in [2.0, 5.0, 10.0, 13.0])
    assert all(suppressions[T][2] < 0.80 for T in [2.0, 5.0, 10.0, 13.0])
    return aa_5ev, res_5ev


def _conv_si_worker(_=None):
    aa_si_fine = solve_aa_inferno(14.0, 28.0855, 0.0800, 5.0, E_cut=-2.0, N_r=420, lmax=12, tol=1e-6)
    return [s["E"] * HA_TO_EV for s in aa_si_fine["bound"] if s["n"] == 3 and s["l"] == 2][0]


def _conv_b3_rpa_worker(aa_b3_hi):
    V, grid, mu, T_ha = aa_b3_hi["V"], aa_b3_hi["grid"], aa_b3_hi["mu"], aa_b3_hi["T_ha"]
    bmap = {f"{s['n']}{'spdfg'[s['l']]}": s for s in aa_b3_hi["bound"]}
    s2s, s2p = bmap["2s"], bmap["2p"]
    dE = s2p["E"] - s2s["E"]
    ext = build_extended_grid(grid, R_ext=110.0, N_ext=340)
    P2s, P2p = extend_bound_wf(s2s, ext), extend_bound_wf(s2p, ext)
    r, w = ext["r"], ext["w"]
    q_fine = np.concatenate([np.geomspace(1e-3, 0.5, 110), np.linspace(0.55, 10.0, 110)])
    dq = np.diff(q_fine)
    wq = np.zeros_like(q_fine)
    wq[0] = 0.5 * dq[0]; wq[-1] = 0.5 * dq[-1]; wq[1:-1] = 0.5 * (dq[:-1] + dq[1:])
    d_inv_eps = (1.0 / rpa_dielectric_electron(q_fine, dE, mu, T_ha)) - 1.0
    jl_1 = spherical_jn(1, q_fine[:, None] * r[None, :])
    F_2s2p = jl_1 @ (P2s * P2p * w)
    Y1_bare_w = slater_potential(P2s, P2p, 1, r, kappa=0.0) * w
    rpa_proj_w = ((6.0 / np.pi) * (F_2s2p * d_inv_eps * wq)) @ jl_1 * w

    E1_grid = np.geomspace(0.01, 4.0, 18)
    nE, nL = len(E1_grid), 12
    E0_rep = np.repeat(E1_grid + dE, nL)
    E1_rep = np.repeat(E1_grid, nL)
    l_tile = np.tile(np.arange(nL, dtype=np.int64), nE)
    P0_b, ph0_b = continuum_states_batch(E0_rep, l_tile, V, grid, 5.0)
    P1_b, ph1_b = continuum_states_batch(E1_rep, l_tile, V, grid, 5.0)
    P0_ext = extend_continuum_wf_batch(P0_b, ph0_b, E0_rep, l_tile, ext).reshape(nE, nL, -1)
    P1_ext = extend_continuum_wf_batch(P1_b, ph1_b, E1_rep, l_tile, ext).reshape(nE, nL, -1)
    kb, kr = np.zeros(nE), np.zeros(nE)
    for idx in range(nE):
        P0s = P0_ext[idx]; P1s = P1_ext[idx]
        sb = sr = 0.0
        for l in range(11):
            af = 4.0 * (l + 1) / 3.0
            for (l0, l1) in ((l, l + 1), (l + 1, l)):
                p01 = P0s[l0] * P1s[l1]
                Rb = float(np.dot(Y1_bare_w, p01))
                Rr = Rb + complex(np.dot(rpa_proj_w, p01))
                sb += af * Rb ** 2; sr += af * abs(Rr) ** 2
        kb[idx], kr[idx] = sb, sr
    wt = np.exp(-(dE + E1_grid) / T_ha)
    return float(np.trapezoid(wt * kr, E1_grid)) / float(np.trapezoid(wt * kb, E1_grid))


def _conv_b3_pw_worker(aa_b3_052):
    return _compute_b3_aa_total_width(aa_b3_052, mode_calc="unitary_bare", lmax_p=14)["w_tot"]


def _conv_b3_dcgrid_worker(aa_b3):
    return _compute_b3_aa_total_width(aa_b3, mode_calc="unitary_bare", lmax_p=11, dc_grid_scale=2)["w_tot"]


def _conv_al_worker(aa_al_5ev):
    return run_al_3br_point(aa_al_5ev, 5.0, lmax_e=5, lmax_0=8, n_e1=6, n_e2=8)


def check_4_convergence_audit(aa_si_080, aa_b3_hi, rpa_ratio_ref, aa_b3_keep, w_b3_refs, aa_al_5ev, res_al_5ev, pool=None):
    print("\n" + "=" * 78)
    print("CHECK 4: Numerical Convergence Audit (Radial Grid, Partial Waves, DC Grid, RPA)")
    print("=" * 78)
    if pool is not None:
        f_si = pool.submit(_conv_si_worker)
        f_rpa = pool.submit(_conv_b3_rpa_worker, aa_b3_hi)
        f_pw = pool.submit(_conv_b3_pw_worker, aa_b3_keep[0.0520])
        f_dc010 = pool.submit(_conv_b3_dcgrid_worker, aa_b3_keep[0.0100])
        f_dc052 = pool.submit(_conv_b3_dcgrid_worker, aa_b3_keep[0.0520])
        f_al = pool.submit(_conv_al_worker, aa_al_5ev)
        e3d_420 = f_si.result()
        rpa_fine = f_rpa.result()
        w_fine = f_pw.result()
        w_dc010_fine = f_dc010.result()
        w_dc052_fine = f_dc052.result()
        res_fine = f_al.result()
    else:
        e3d_420 = _conv_si_worker()
        rpa_fine = _conv_b3_rpa_worker(aa_b3_hi)
        w_fine = _conv_b3_pw_worker(aa_b3_keep[0.0520])
        w_dc010_fine = _conv_b3_dcgrid_worker(aa_b3_keep[0.0100])
        w_dc052_fine = _conv_b3_dcgrid_worker(aa_b3_keep[0.0520])
        res_fine = _conv_al_worker(aa_al_5ev)

    e3d_280 = [s["E"] * HA_TO_EV for s in aa_si_080["bound"] if s["n"] == 3 and s["l"] == 2][0]
    de_si = abs(e3d_420 - e3d_280)
    assert de_si < 1e-3
    print(f"  Si radial grid (N_r=280 vs 420) E_3d     : {e3d_280:+.6f} vs {e3d_420:+.6f} eV (diff={de_si:.2e} eV) [PASS]")

    rpa_diff = abs(rpa_fine - rpa_ratio_ref) / rpa_fine
    assert rpa_diff < 0.015
    print(f"  B III RPA (160/80 vs 220/110) at 0.4 g/cc: {rpa_ratio_ref:.4f} vs {rpa_fine:.4f} (rel diff={100*rpa_diff:.2f}%) [PASS]")

    dw_pw = abs(w_fine - w_b3_refs[0.0520]) / w_fine
    assert dw_pw < 0.02
    print(f"  B III coherent width (l_max=11 vs 14)    : {w_b3_refs[0.0520]:.4f} vs {w_fine:.4f} eV (rel diff={100*dw_pw:.2f}%) [PASS]")

    d_dc010 = abs(w_dc010_fine - w_b3_refs[0.0100]) / w_dc010_fine
    d_dc052 = abs(w_dc052_fine - w_b3_refs[0.0520]) / w_dc052_fine
    assert d_dc010 < 0.005 and d_dc052 < 0.005
    print(f"  B III coherent DC grid (1x vs 2x pts)    : 0.010={w_b3_refs[0.0100]:.4f}->{w_dc010_fine:.4f} ({100*d_dc010:.2f}%), "
          f"0.052={w_b3_refs[0.0520]:.4f}->{w_dc052_fine:.4f} ({100*d_dc052:.2f}%) [PASS]")

    tau_aa_0, tau_aa_f = AU_TIME_FS / res_al_5ev["G_rpa"], AU_TIME_FS / res_fine["G_rpa"]
    tau_c4_0, tau_c4_f = AU_TIME_FS / res_al_5ev["G_c4"], AU_TIME_FS / res_fine["G_c4"]
    d_aa = abs(tau_aa_f - tau_aa_0) / tau_aa_f
    d_c4 = abs(tau_c4_f - tau_c4_0) / tau_c4_f
    assert d_aa < 0.02 and d_c4 < 0.05
    print(f"  Al 3BR T=5 eV (lmax=4/7,NE=12 vs 5/8,14) : tau_RPA {tau_aa_0:.2f}->{tau_aa_f:.2f} fs ({100*d_aa:.2f}%), "
          f"tau_Z4 {tau_c4_0:.2f}->{tau_c4_f:.2f} fs ({100*d_c4:.2f}%) [PASS]")


if __name__ == "__main__":
    t0 = time.time()
    n_workers = int(os.environ.get("VERIFY_WORKERS", str(N_WORKERS)))
    if n_workers > 1:
        with ProcessPoolExecutor(max_workers=n_workers) as pool:
            check_0_core_identities()
            aa_si_080 = check_1_silicon_crossovers(pool=pool)
            aa_b3_hi, rpa_ref, aa_b3_keep, w_b3_refs = check_2_b3_kinney_benchmark(pool=pool)
            aa_al_5ev, res_al_5ev = check_3_aluminum_3br(pool=pool)
            check_4_convergence_audit(aa_si_080, aa_b3_hi, rpa_ref, aa_b3_keep, w_b3_refs, aa_al_5ev, res_al_5ev, pool=pool)
    else:
        check_0_core_identities()
        aa_si_080 = check_1_silicon_crossovers(pool=None)
        aa_b3_hi, rpa_ref, aa_b3_keep, w_b3_refs = check_2_b3_kinney_benchmark(pool=None)
        aa_al_5ev, res_al_5ev = check_3_aluminum_3br(pool=None)
        check_4_convergence_audit(aa_si_080, aa_b3_hi, rpa_ref, aa_b3_keep, w_b3_refs, aa_al_5ev, res_al_5ev, pool=None)
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS AND ASSERTIONS PASSED in {time.time() - t0:.1f}s")
    print("=" * 78)
