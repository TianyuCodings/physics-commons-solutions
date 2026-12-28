#!/usr/bin/env python3
"""
Verification suite for PC-000775:
Electron-impact processes in pressure-ionized dense plasmas.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Reproduces every analytical identity, DFT average-atom benchmark, crossover
continuity check, unitarity breakdown test, dynamic RPA screening comparison,
degenerate three-body recombination calculation, and numerical convergence audit
reported in SOLUTION.md.
"""

import time
from math import factorial, sqrt
import numpy as np
from scipy.special import spherical_jn, spherical_yn, ive, kve
from scipy.optimize import brentq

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
    batched simultaneously across all l = 0..lmax and complex energies z_arr.
    Returns array of shape (lmax + 1, len(z_arr), N_r), with
    +(1/pi) Im G_l(r, r; E + i0+) = P_{E,l}(r)^2.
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
    q = (rp[None, :] ** 2) * (
        2.0 * (z_vec[:, None] - V[None, :]) - (l_vec * (l_vec + 1.0))[:, None] / (r[None, :] ** 2)
    ) + 0.5 * schwarz[None, :]
    f = 1.0 + h2_12 * q
    c_mid = 12.0 - 10.0 * f

    # Outward Numerov with dynamic log-scaling
    yL = np.empty((M, N), dtype=np.complex128)
    log_sL = np.empty((M, N), dtype=np.float64)
    r0, r1 = r[0], r[1]
    ym1 = ((r0 ** (l_vec + 1.0)) * (1.0 - Z * r0 / (l_vec + 1.0)) / np.sqrt(rp[0])).astype(np.complex128)
    y0 = ((r1 ** (l_vec + 1.0)) * (1.0 - Z * r1 / (l_vec + 1.0)) / np.sqrt(rp[1])).astype(np.complex128)
    s0 = np.maximum(np.abs(y0), 1e-300)
    ym1 /= s0
    y0 /= s0
    cur_log = np.log(s0)
    yL[:, 0] = ym1
    log_sL[:, 0] = cur_log
    yL[:, 1] = y0
    log_sL[:, 1] = cur_log
    for i in range(1, N - 1):
        yp1 = (c_mid[:, i] * y0 - f[:, i - 1] * ym1) / f[:, i + 1]
        mag = np.maximum(np.abs(yp1), np.abs(y0))
        if np.any((mag > 1e20) | (mag < 1e-20)):
            need = (mag > 1e20) | (mag < 1e-20)
            sc = np.where(need, np.maximum(mag, 1e-300), 1.0)
            yp1 /= sc
            y0 /= sc
            ym1 /= sc
            cur_log = cur_log + np.log(sc)
        yL[:, i + 1] = yp1
        log_sL[:, i + 1] = cur_log
        ym1, y0 = y0, yp1

    # Exact overflow-free outgoing Riccati-Hankel log-derivative at R for all l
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
    qp_end = (3 * q[:, -1] - 4 * q[:, -2] + q[:, -3]) / (2.0 * dx)
    qpp_end = (q[:, -1] - 2 * q[:, -2] + q[:, -3]) / (dx * dx)
    y2 = -q[:, -1] * yR_end
    y3 = -qp_end * yR_end - q[:, -1] * yRp_end
    y4 = -qpp_end * yR_end - 2 * qp_end * yRp_end - q[:, -1] * y2
    yR_endm1 = yR_end - dx * yRp_end + 0.5 * (dx ** 2) * y2 - (dx ** 3 / 6.0) * y3 + (dx ** 4 / 24.0) * y4

    # Inward Numerov with dynamic log-scaling
    yR = np.empty((M, N), dtype=np.complex128)
    log_sR = np.empty((M, N), dtype=np.float64)
    y0 = yR_end.copy()
    ym1 = yR_endm1.copy()
    cur_logR = np.zeros(M, dtype=np.float64)
    yR[:, -1] = y0
    log_sR[:, -1] = cur_logR
    yR[:, -2] = ym1
    log_sR[:, -2] = cur_logR
    for i in range(N - 2, 0, -1):
        ynext = (c_mid[:, i] * ym1 - f[:, i + 1] * y0) / f[:, i - 1]
        mag = np.maximum(np.abs(ynext), np.abs(ym1))
        if np.any((mag > 1e20) | (mag < 1e-20)):
            need = (mag > 1e20) | (mag < 1e-20)
            sc = np.where(need, np.maximum(mag, 1e-300), 1.0)
            ynext /= sc
            ym1 /= sc
            y0 /= sc
            cur_logR = cur_logR + np.log(sc)
        yR[:, i - 1] = ynext
        log_sR[:, i - 1] = cur_logR
        y0, ym1 = ym1, ynext

    idx = N - 1
    sL_ref = log_sL[:, idx]
    sR_ref = log_sR[:, idx]
    yL_tail = yL[:, idx - 4 : idx + 1] * np.exp(log_sL[:, idx - 4 : idx + 1] - sL_ref[:, None])
    yLp_end = (25 * yL_tail[:, 4] - 48 * yL_tail[:, 3] + 36 * yL_tail[:, 2] - 16 * yL_tail[:, 1] + 3 * yL_tail[:, 0]) / (12.0 * dx)
    W_ref = yL_tail[:, 4] * yRp_end - yLp_end * yR_end
    exponent = np.clip(log_sL + log_sR - (sL_ref + sR_ref)[:, None], -700.0, 700.0)
    G = -2.0 * rp[None, :] * yL * yR * np.exp(exponent) / W_ref[:, None]
    return G.reshape(nL, nE, N)


def build_uhp_contour(E_cut, E_max, gamma, n_vert=8, n_seg=10):
    """
    Upper-half-plane rectangular contour E_cut -> E_cut+i*gamma -> E_max+i*gamma -> E_max,
    with split left vertical leg [0, 0.35i] + [0.35i, i*gamma] for clean resolution near the real axis.
    """
    def gl_seg(z1, z2, npts):
        t, w = np.polynomial.legendre.leggauss(npts)
        return 0.5 * (z2 - z1) * t + 0.5 * (z2 + z1), 0.5 * (z2 - z1) * w

    z_list, dz_list = [], []
    y_split = min(0.35, 0.3 * gamma)
    z, dz = gl_seg(E_cut, E_cut + 1j * y_split, n_vert)
    z_list.append(z)
    dz_list.append(dz)
    z, dz = gl_seg(E_cut + 1j * y_split, E_cut + 1j * gamma, n_vert)
    z_list.append(z)
    dz_list.append(dz)
    nodes = [E_cut]
    for pt in [-1.5, -0.5, 0.0, 1.0, 4.0, 10.0]:
        if E_cut + 0.15 < pt < E_max - 0.15:
            nodes.append(pt)
    nodes.append(E_max)
    for a, b in zip(nodes[:-1], nodes[1:]):
        z, dz = gl_seg(a + 1j * gamma, b + 1j * gamma, n_seg)
        z_list.append(z)
        dz_list.append(dz)
    z, dz = gl_seg(E_max + 1j * gamma, E_max, n_vert)
    z_list.append(z)
    dz_list.append(dz)
    return np.concatenate(z_list), np.concatenate(dz_list)


def find_bound_states(V, grid, Z, lmax_bound=4):
    """Find all bound eigenstates (E < 0) with exact exterior modified spherical Bessel matching & Lommel normalization."""
    r, rp, rpp = grid["r"], grid["rp"], grid["rpp"]
    schwarz, dx, R = grid["schwarz"], grid["dx"], grid["R"]
    N = len(r)
    h2_12 = (dx * dx) / 12.0

    def match_bound(E, l):
        q = (rp ** 2) * (2.0 * (E - V) - l * (l + 1) / (r ** 2)) + 0.5 * schwarz
        f = 1.0 + h2_12 * q
        pos = np.where(q > 0)[0]
        if len(pos) == 0:
            return -1, None, 0.0, 1.0
        im = min(max(pos[-1], 10), N - 10)
        yL = np.zeros(N)
        r0, r1 = r[0], r[1]
        yL[0] = ((r0 ** (l + 1)) * (1.0 - Z * r0 / (l + 1))) / np.sqrt(rp[0])
        yL[1] = ((r1 ** (l + 1)) * (1.0 - Z * r1 / (l + 1))) / np.sqrt(rp[1])
        nodes = 0
        for i in range(1, im + 2):
            yL[i + 1] = ((12.0 - 10.0 * f[i]) * yL[i] - f[i - 1] * yL[i - 1]) / f[i + 1]
            if i < im and yL[i] * yL[i + 1] < 0:
                nodes += 1
            if abs(yL[i + 1]) > 1e30:
                yL[: i + 2] /= abs(yL[i + 1])
        kap = np.sqrt(-2.0 * E)
        r_cut = r[im] + 22.0 / kap
        yR = np.zeros(N)
        if r_cut < R * 0.95:
            i_end = int(np.searchsorted(r, r_cut))
            i_end = min(max(i_end, im + 5), N - 1)
            yR[i_end] = 1e-12
            kap_loc = np.sqrt(max(-q[i_end - 1], 1e-12))
            yR[i_end - 1] = yR[i_end] * np.exp(min(kap_loc * dx, 20.0))
            use_ext_tail = False
        else:
            i_end = N - 1
            z = kap * R
            Kr = 1.0 + 1.0 / z
            for n in range(1, l + 1):
                Kr = (2 * n + 1) / z + 1.0 / Kr
            ld_ext = (l + 1) / R - kap * Kr
            yR[i_end] = 1.0 / np.sqrt(rp[i_end])
            yRp_end = (rp[i_end] * ld_ext - rpp[i_end] / (2.0 * rp[i_end])) * yR[i_end]
            qp_end = (3 * q[-1] - 4 * q[-2] + q[-3]) / (2.0 * dx)
            qpp_end = (q[-1] - 2 * q[-2] + q[-3]) / (dx * dx)
            y2 = -q[-1] * yR[-1]
            y3 = -qp_end * yR[-1] - q[-1] * yRp_end
            y4 = -qpp_end * yR[-1] - 2 * qp_end * yRp_end - q[-1] * y2
            yR[i_end - 1] = yR[i_end] - dx * yRp_end + 0.5 * (dx ** 2) * y2 - (dx ** 3 / 6.0) * y3 + (dx ** 4 / 24.0) * y4
            use_ext_tail = True
        for i in range(i_end - 1, im - 2, -1):
            yR[i - 1] = ((12.0 - 10.0 * f[i]) * yR[i] - f[i + 1] * yR[i + 1]) / f[i - 1]
            if i > im and yR[i] * yR[i - 1] < 0:
                nodes += 1
            if abs(yR[i - 1]) > 1e30:
                yR[i - 1 :] /= abs(yR[i - 1])
        if abs(yL[im]) < 1e-300 or abs(yR[im]) < 1e-300:
            return nodes, None, 0.0, 1.0
        yL_s = yL / yL[im]
        yR_s = yR / yR[im]
        yLp = (-yL_s[im + 2] + 8 * yL_s[im + 1] - 8 * yL_s[im - 1] + yL_s[im - 2]) / (12.0 * dx)
        yRp = (-yR_s[im + 2] + 8 * yR_s[im + 1] - 8 * yR_s[im - 1] + yR_s[im - 2]) / (12.0 * dx)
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
        E_top = -1e-9
        q0 = (rp ** 2) * (2.0 * (E_top - V) - l * (l + 1) / (r ** 2)) + 0.5 * schwarz
        f0 = 1.0 + h2_12 * q0
        y0 = np.zeros(N)
        r0, r1 = r[0], r[1]
        y0[0] = ((r0 ** (l + 1)) * (1.0 - Z * r0 / (l + 1))) / np.sqrt(rp[0])
        y0[1] = ((r1 ** (l + 1)) * (1.0 - Z * r1 / (l + 1))) / np.sqrt(rp[1])
        n_nodes_top = 0
        for i in range(1, N - 1):
            y0[i + 1] = ((12.0 - 10.0 * f0[i]) * y0[i] - f0[i - 1] * y0[i - 1]) / f0[i + 1]
            if y0[i] * y0[i + 1] < 0:
                n_nodes_top += 1
            if abs(y0[i + 1]) > 1e50:
                y0[: i + 2] /= abs(y0[i + 1])
        yp_top = (25 * y0[-1] - 48 * y0[-2] + 36 * y0[-3] - 16 * y0[-4] + 3 * y0[-5]) / (12.0 * dx)
        P_ld_top = (yp_top / y0[-1] + rpp[-1] / (2.0 * rp[-1])) / rp[-1]
        n_bound_l = n_nodes_top + (1 if P_ld_top < -l / R else 0)

        E_lo_global = np.min(V + ((l + 0.5) ** 2) / (2.0 * r ** 2)) - 0.1
        if E_lo_global >= 0:
            continue
        for nr in range(n_bound_l):
            lo, hi = E_lo_global, E_top
            for _ in range(90):
                mid = 0.5 * (lo + hi)
                nd, _, _, mis = match_bound(mid, l)
                if nd < nr:
                    lo = mid
                elif nd > nr:
                    hi = mid
                else:
                    if mis > 0:
                        lo = mid
                    else:
                        hi = mid
                if hi - lo < 1e-12 * max(1.0, abs(mid)):
                    break
            E_eig = 0.5 * (lo + hi)
            nd, P_eig, frac_in, mis = match_bound(E_eig, l)
            if P_eig is None:
                continue
            if P_eig[1] < 0:
                P_eig = -P_eig
            states.append({"n": nr + l + 1, "l": l, "E": E_eig, "P": P_eig, "frac_in": frac_in, "mis": mis})
    return states


def solve_aa_inferno(Z, A_amu, rho_gcc, T_ev, E_cut, N_r=280, lmax=12, n_seg=10, tol=1e-6, max_iter=45, warm=None):
    """
    Exact hybrid INFERNO DFT AA solver:
      - Deep core states (E < E_cut) evaluated analytically via Lommel-normalized bound eigenstates.
      - Shallow bound states (E_cut < E < 0) + continuum (E > 0) evaluated via Cauchy-deformed
        UHP Green's function contour + explicit Matsubara pole residues.
    """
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
    vol_w[0] *= 0.5
    vol_w[-1] *= 0.5
    dr_w = rp * dx
    dr_w[0] *= 0.5
    dr_w[-1] *= 0.5
    V_ws = (4.0 * np.pi / 3.0) * (R_WS ** 3)

    hist_V, hist_R = [], []
    for it in range(max_iter):
        bs = find_bound_states(V, grid, Z, lmax_bound=3)
        core_states = [s for s in bs if s["E"] < E_cut]
        GV_C = green_diag_all_l(z_C, lmax, V, grid, Z)
        dG_sum_C = np.einsum("l,len->en", wL, GV_C - G0_C) / (4.0 * np.pi * r[None, :] ** 2)
        dQ_C = np.sum(dG_sum_C * vol_w[None, :], axis=1)

        def density_and_Q(mu_try):
            n_core = np.zeros(N)
            for s in core_states:
                occ = 2.0 * (2 * s["l"] + 1) * fermi(s["E"], mu_try, T_ha)
                n_core += occ * (s["P"] ** 2) / (4.0 * np.pi * r ** 2)
            f_C = fermi(z_C, mu_try, T_ha)
            n0 = ideal_fermi_density(mu_try, T_ha)
            dn_C = (1.0 / np.pi) * np.imag(np.sum((f_C * dz_C)[:, None] * dG_sum_C, axis=0))
            if E_cut < mu_try < E_max:
                z_mat = mu_try + 1j * np.pi * (2 * np.arange(1, N_mat + 1) - 1) * T_ha
                dGm = green_diag_all_l(z_mat, lmax, V, grid, Z) - green_diag_all_l(z_mat, lmax, V0, grid, 0.0)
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
                z_mat = mu_try + 1j * np.pi * (2 * np.arange(1, N_mat + 1) - 1) * T_ha
                dGm = green_diag_all_l(z_mat, lmax, V, grid, Z) - green_diag_all_l(z_mat, lmax, V0, grid, 0.0)
                dQm = float((-2.0 * T_ha) * np.real(np.einsum("l,lmn,n->", wL, dGm, dr_w)))
            return Q_core + n0 * V_ws + dQ + dQm - Z

        mu_tol = 1e-5 if it < 3 else 1e-9
        step = max(0.05, 0.5 * T_ha) if (warm is not None or it > 2) else max(0.3, 2.0 * T_ha)
        f0 = q_err_fast(mu)
        if abs(f0) > 1e-10:
            if f0 > 0:
                mu_hi = mu
                mu_lo = mu - step
                while q_err_fast(mu_lo) > 0:
                    mu_hi = mu_lo
                    mu_lo -= step
                    step *= 1.8
            else:
                mu_lo = mu
                mu_hi = mu + step
                while q_err_fast(mu_hi) < 0:
                    mu_lo = mu_hi
                    mu_hi += step
                    step *= 1.8
            mu = brentq(q_err_fast, mu_lo, mu_hi, xtol=mu_tol, rtol=mu_tol)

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

        hist_V.append(V.copy())
        hist_R.append(res.copy())
        if len(hist_V) > 6:
            hist_V.pop(0)
            hist_R.pop(0)
        beta_mix = 0.35
        if len(hist_V) >= 2:
            m = len(hist_V) - 1
            dR = np.column_stack([hist_R[k + 1] - hist_R[k] for k in range(m)])
            gamma_a, _, _, _ = np.linalg.lstsq(dR * r[:, None], hist_R[-1] * r, rcond=1e-10)
            V_bar = hist_V[-1].copy()
            R_bar = hist_R[-1].copy()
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


def solve_aa_b3(rho_gcc, mode="smooth_n3", T_ev=10.0, N_r=300, lmax=14, n_seg=10, tol=1e-6, max_iter=45, warm=None):
    """
    Frozen-core B III (Z=5, A=10.811, 1s^2 core) AA solver:
      - mode='smooth_n3': f(1s)=1, f(2s)=f(2p)=0 (no active-shell self-screening), continuous
        f_FD(E) across E=0 for all spectator n>=3 bound + continuum orbitals.
      - mode='strict_fc': literal Kinney et al. (2602.22064) rule f(1s)=1, f(n>=2 bound)=0,
        f(E>0)=f_FD(E), evaluated with exact n>=2 bound-state subtraction from a deep UHP contour.
    """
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

    # Safe contour cut: -4.0 Ha (between 1s ~ -7.5 Ha and 2s > -1.3 Ha) for rho >= 0.005,
    # or -0.80 Ha (between 2p < -1.1 Ha and 3s > -0.55 Ha, well above mu < -2.4 Ha) for rho < 0.005.
    E_cut = -4.0 if rho_gcc >= 0.005 else -0.80
    N_mat = 2
    gamma = 2.0 * np.pi * N_mat * T_ha
    E_max = max(25.0 * T_ha, 15.0)
    z_C, dz_C = build_uhp_contour(E_cut, E_max, gamma, n_vert=8, n_seg=n_seg)
    wL = 2.0 * (2 * np.arange(lmax + 1) + 1)
    G0_C = green_diag_all_l(z_C, lmax, V0, grid, 0.0)

    vol_w = 4.0 * np.pi * (r ** 2) * rp * dx
    vol_w[0] *= 0.5
    vol_w[-1] *= 0.5
    dr_w = rp * dx
    dr_w[0] *= 0.5
    dr_w[-1] *= 0.5
    V_ws = (4.0 * np.pi / 3.0) * (R_WS ** 3)

    hist_V, hist_R = [], []
    for it in range(max_iter):
        bs = find_bound_states(V, grid, Z, lmax_bound=4)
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

        def density_and_Q(mu_try):
            f_C = fermi(z_C, mu_try, T_ha)
            n0 = ideal_fermi_density(mu_try, T_ha)
            dn_C = (1.0 / np.pi) * np.imag(np.sum((f_C * dz_C)[:, None] * dG_sum_C, axis=0))
            if E_cut < mu_try < E_max:
                z_mat = mu_try + 1j * np.pi * (2 * np.arange(1, N_mat + 1) - 1) * T_ha
                dGm = green_diag_all_l(z_mat, lmax, V, grid, Z) - green_diag_all_l(z_mat, lmax, V0, grid, 0.0)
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
                z_mat = mu_try + 1j * np.pi * (2 * np.arange(1, N_mat + 1) - 1) * T_ha
                dGm = green_diag_all_l(z_mat, lmax, V, grid, Z) - green_diag_all_l(z_mat, lmax, V0, grid, 0.0)
                dQm = float((-2.0 * T_ha) * np.real(np.einsum("l,lmn,n->", wL, dGm, dr_w)))
            Q_sub = sum(2.0 * (2 * s["l"] + 1) * fermi(s["E"], mu_try, T_ha) * s["frac_in"] for s in b_sub)
            return Q_1s + n0 * V_ws + dQ + dQm - Q_sub - Z

        mu_tol = 1e-5 if it < 3 else 1e-8
        step = max(0.15, T_ha)
        f0 = q_err_fast(mu)
        if abs(f0) > 1e-9:
            if f0 > 0:
                mu_hi = mu
                mu_lo = mu - step
                while q_err_fast(mu_lo) > 0:
                    mu_hi = mu_lo
                    mu_lo -= step
                    step *= 1.8
            else:
                mu_lo = mu
                mu_hi = mu + step
                while q_err_fast(mu_hi) < 0:
                    mu_lo = mu_hi
                    mu_hi += step
                    step *= 1.8
            mu = brentq(q_err_fast, mu_lo, mu_hi, xtol=mu_tol, rtol=mu_tol)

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

        hist_V.append(V.copy())
        hist_R.append(res.copy())
        if len(hist_V) > 6:
            hist_V.pop(0)
            hist_R.pop(0)
        beta_mix = 0.35
        if len(hist_V) >= 2:
            m = len(hist_V) - 1
            dR = np.column_stack([hist_R[k + 1] - hist_R[k] for k in range(m)])
            gamma_a, _, _, _ = np.linalg.lstsq(dR * r[:, None], hist_R[-1] * r, rcond=1e-10)
            V_bar = hist_V[-1].copy()
            R_bar = hist_R[-1].copy()
            for k in range(m):
                V_bar -= gamma_a[k] * (hist_V[k + 1] - hist_V[k])
                R_bar -= gamma_a[k] * (hist_R[k + 1] - hist_R[k])
            V = V_bar + beta_mix * R_bar
        else:
            V = V + beta_mix * res
        V[-1] = 0.0

    assert err < 5.0 * tol, f"B III ({mode}) SCF failed to converge at rho={rho_gcc}: err={err}"
    b_all = find_bound_states(V, grid, Z, lmax_bound=4)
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


# =============================================================================
# Section 2: Exact Angular Recoupling, Extended Slater Integrals, & Dynamic RPA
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


def build_extended_grid(grid_in, R_ext, N_ext=160):
    r_in = grid_in["r"]
    R = grid_in["R"]
    if R_ext <= R * 1.001:
        dr_w = (grid_in["rp"] * grid_in["dx"]).copy()
        dr_w[0] *= 0.5
        dr_w[-1] *= 0.5
        return {"r": r_in, "w": dr_w, "N_in": len(r_in), "R_WS": R, "R_ext": R}
    r_out = np.linspace(R, R_ext, N_ext + 1)[1:]
    r_all = np.concatenate([r_in, r_out])
    dr = np.diff(r_all)
    w = np.zeros_like(r_all)
    w[0] = 0.5 * dr[0]
    w[-1] = 0.5 * dr[-1]
    w[1:-1] = 0.5 * (dr[:-1] + dr[1:])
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


def slater_integral(Pa, Pb, Pc, Pd, lam, r, w, kappa=0.0):
    """Exact O(N) bare Coulomb (kappa=0) or Yukawa (kappa>0) radial Slater integral."""
    f1 = Pa * Pb
    f2 = Pc * Pd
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
        Y = I_in / np.maximum(rs_pow * r, 1e-300) + rs_pow * I_out
        return float(np.sum(f1 * Y * w))
    else:
        nu = lam + 0.5
        kr = kappa * r
        iv = ive(nu, kr)
        kv = kve(nu, kr)
        inv_sr = 1.0 / np.sqrt(r)
        g_in = f2 * inv_sr * iv
        g_out = f2 * inv_sr * kv
        e_step = np.exp(-kappa * dr)
        A = np.zeros(N)
        for i in range(N - 1):
            A[i + 1] = e_step[i] * A[i] + 0.5 * dr[i] * (e_step[i] * g_in[i] + g_in[i + 1])
        B = np.zeros(N)
        for i in range(N - 2, -1, -1):
            B[i] = e_step[i] * B[i + 1] + 0.5 * dr[i] * (g_out[i] + e_step[i] * g_out[i + 1])
        Y = (2.0 * lam + 1.0) * inv_sr * (kv * A + iv * B)
        return float(np.sum(f1 * Y * w))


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


def sigma_kernel_rpa(Pa, la, Pc, lc, Pb, lb, Pd, ld, r, w, jl_dict, q_grid, d_inv_eps_dir, d_inv_eps_ex):
    """Exact antisymmetrized |D - E|^2 with dynamically RPA-screened direct and exchange interactions."""
    lmin_d = max(abs(la - lb), abs(lc - ld))
    lmax_d = min(la + lb, lc + ld)
    X_dir = {}
    for lam in range(lmin_d, lmax_d + 1):
        c1 = red_C(la, lam, lb)
        c2 = red_C(lc, lam, ld)
        if c1 != 0.0 and c2 != 0.0:
            R_c = slater_integral(Pa, Pb, Pc, Pd, lam, r, w, kappa=0.0)
            jl = jl_dict[lam]
            F_ab = jl @ (Pa * Pb * w)
            F_cd = jl @ (Pc * Pd * w)
            R_r = R_c + (2.0 / np.pi) * (2 * lam + 1) * np.trapezoid(F_ab * F_cd * d_inv_eps_dir, q_grid)
            X_dir[lam] = c1 * c2 * R_r

    lmin_e = max(abs(la - ld), abs(lc - lb))
    lmax_e = min(la + ld, lc + lb)
    X_ex = {}
    for lam in range(lmin_e, lmax_e + 1):
        c1 = red_C(la, lam, ld)
        c2 = red_C(lc, lam, lb)
        if c1 != 0.0 and c2 != 0.0:
            R_c = slater_integral(Pa, Pd, Pc, Pb, lam, r, w, kappa=0.0)
            jl = jl_dict[lam]
            F_ad = jl @ (Pa * Pd * w)
            F_cb = jl @ (Pc * Pb * w)
            R_r = R_c + (2.0 / np.pi) * (2 * lam + 1) * np.trapezoid(F_ad * F_cb * d_inv_eps_ex, q_grid)
            X_ex[lam] = c1 * c2 * R_r

    sum_D2 = sum((abs(v) ** 2) / (2 * lam + 1) for lam, v in X_dir.items())
    sum_E2 = sum((abs(v) ** 2) / (2 * lam + 1) for lam, v in X_ex.items())
    sum_DE = 0.0
    for lam, vd in X_dir.items():
        for lamp, ve in X_ex.items():
            s6 = wigner6j(la, lb, lam, lc, ld, lamp)
            if s6 != 0.0:
                sum_DE += ((-1) ** (lam + lamp)) * s6 * np.real(np.conj(vd) * ve)
    return float(4.0 * (sum_D2 + sum_E2 - sum_DE))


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
    """Adaptive phase-shift grid resolving sharp shape resonances plus Lorentzian tan-theta mapping around peaks."""
    E_pts = list(np.geomspace(E_min, E_max, n_init))
    cache = {}

    def get_delta(E):
        if E not in cache:
            _, d = continuum_state_l(E, l, V, grid, Z)
            cache[E] = d
        return cache[E]

    def wrap_diff(d2, d1):
        return (d2 - d1 + np.pi) % (2.0 * np.pi) - np.pi

    def refine(e1, e2, depth):
        if depth >= max_depth or (e2 - e1) < 1e-12 * max(1.0, e1):
            return []
        d1, d2 = get_delta(e1), get_delta(e2)
        em = 0.5 * (e1 + e2)
        dm = get_delta(em)
        if max(abs(wrap_diff(dm, d1)), abs(wrap_diff(d2, dm)), abs(wrap_diff(d2, d1))) > ddelta_max:
            return refine(e1, em, depth + 1) + [em] + refine(em, e2, depth + 1)
        return []

    for E in E_pts:
        get_delta(E)
    refined = [E_pts[0]]
    for i in range(len(E_pts) - 1):
        refined.extend(refine(E_pts[i], E_pts[i + 1], 0))
        refined.append(E_pts[i + 1])
    E_arr = np.array(refined)
    d_unw = np.unwrap(np.array([cache[e] for e in refined]))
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
            E_arr = np.unique(np.concatenate([E_arr] + extra))
            d_raw = np.array([get_delta(e) for e in E_arr])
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


# =============================================================================
# Section 3: Verification Benchmarks & Assertions
# =============================================================================
def check_0_core_identities():
    print("=" * 78)
    print("CHECK 0: Mathematical Identities & Hybrid Contour Cauchy Invariance")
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
    w[0] = 0.5 * dr[0]
    w[-1] = 0.5 * dr[-1]
    w[1:-1] = 0.5 * (dr[:-1] + dr[1:])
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

    # 4. Exact shifted Breit-Wigner integral identity (warning-free arctan2)
    x = np.linspace(-200.0, 200.0, 200001)
    G, dE_r = 0.2, 0.7
    d1 = np.arctan2(0.5 * G, -x)
    d2 = np.arctan2(0.5 * G, dE_r - x)
    num_int = float(np.trapezoid(np.sin(d2 - d1) ** 2, x))
    ana_int = np.pi * G * (dE_r ** 2) / (dE_r ** 2 + G ** 2)
    bw_err = abs(num_int - ana_int) / ana_int
    assert bw_err < 1e-3

    # 5. Exact Cauchy invariance & contour quadrature convergence of hybrid INFERNO density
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
    print(f"  Shifted Breit-Wigner integral identity err: {bw_err:.2e}  [PASS]")
    print(f"  Hybrid INFERNO Cauchy invariance (E_cut)  : {cauchy_err:.2e} (quad err={quad_err:.2e}) [PASS]")


def compute_ce_and_ci_channel(s_init, s_fin, l_ej, E_cut, aa_res, l_proj_max=4):
    """
    Unified CE + CI (and inverse CD + 3BR) rate coefficients into partial wave l_ej
    for ejected/excited electron energy in [0, E_cut] (or bound s_fin) and scattered
    electron energy in the disjoint window [E_cut, 1.8 Ha] (zero phase-space overlap).
    """
    V, grid, Z = aa_res["V"], aa_res["grid"], aa_res["Z"]
    mu, T_ha = aa_res["mu"], aa_res["T_ha"]
    ext = build_extended_grid(grid, R_ext=max(3.5 * aa_res["R_WS"], 45.0), N_ext=150)
    r, w = ext["r"], ext["w"]
    Pa = extend_bound_wf(s_init, ext)
    la, Ea = s_init["l"], s_init["E"]
    Ia = -Ea
    fa = fermi(Ea, mu, T_ha)
    E_sc_grid = np.geomspace(E_cut, 1.8, 14)

    if s_fin is not None:
        Pb = extend_bound_wf(s_fin, ext)
        lb, Eb = s_fin["l"], s_fin["E"]
        fb = fermi(Eb, mu, T_ha)
        dE = Eb - Ea
        E0_ce = E_sc_grid + dE
        ker = np.zeros_like(E0_ce)
        for i, E0 in enumerate(E0_ce):
            E1 = E_sc_grid[i]
            P0s = [extend_continuum_wf(*continuum_state_l(E0, l, V, grid, Z), E0, l, ext) for l in range(l_proj_max + 1)]
            P1s = [extend_continuum_wf(*continuum_state_l(E1, l, V, grid, Z), E1, l, ext) for l in range(l_proj_max + 1)]
            s_val = 0.0
            for l0 in range(l_proj_max + 1):
                for l1 in range(l_proj_max + 1):
                    if (la + lb + l0 + l1) % 2 == 0:
                        s_val += sigma_kernel_pair(Pa, la, P0s[l0], l0, Pb, lb, P1s[l1], l1, r, w)
            ker[i] = s_val
        f0 = fermi(E0_ce, mu, T_ha)
        f1 = fermi(E_sc_grid, mu, T_ha)
        R_ce = 2.0 * np.pi * fa * (1.0 - fb) * float(np.trapezoid(f0 * (1.0 - f1) * ker, E_sc_grid))
        R_cd = 2.0 * np.pi * fb * (1.0 - fa) * float(np.trapezoid(f1 * (1.0 - f0) * ker, E_sc_grid))
    else:
        R_ce, R_cd = 0.0, 0.0

    E_ej_grid, d_unw, res_list = adaptive_resonance_grid(1e-5, E_cut, l_ej, V, grid, Z, n_init=36, ddelta_max=0.04, max_depth=20)
    P_ej = [extend_continuum_wf(*continuum_state_l(E, l_ej, V, grid, Z), E, l_ej, ext) for E in E_ej_grid]
    P_sc = [[extend_continuum_wf(*continuum_state_l(E, l, V, grid, Z), E, l, ext) for l in range(l_proj_max + 1)] for E in E_sc_grid]

    I_ci = np.zeros((len(E_ej_grid), len(E_sc_grid)))
    I_3br = np.zeros((len(E_ej_grid), len(E_sc_grid)))
    for i_ej, E_ej in enumerate(E_ej_grid):
        f_ej = fermi(E_ej, mu, T_ha)
        Pej = P_ej[i_ej]
        for i_sc, E_sc in enumerate(E_sc_grid):
            E0 = E_ej + E_sc + Ia
            f_sc = fermi(E_sc, mu, T_ha)
            f0 = fermi(E0, mu, T_ha)
            P0s = [extend_continuum_wf(*continuum_state_l(E0, l0, V, grid, Z), E0, l0, ext) for l0 in range(l_proj_max + 1)]
            s_tot = 0.0
            for l_sc in range(l_proj_max + 1):
                Psc = P_sc[i_sc][l_sc]
                for l0 in range(l_proj_max + 1):
                    if (la + l_ej + l0 + l_sc) % 2 == 0:
                        s_tot += sigma_kernel_pair(Pa, la, P0s[l0], l0, Pej, l_ej, Psc, l_sc, r, w)
            I_ci[i_ej, i_sc] = f0 * (1.0 - f_ej) * (1.0 - f_sc) * s_tot
            I_3br[i_ej, i_sc] = f_ej * f_sc * (1.0 - f0) * s_tot

    R_ci = 2.0 * np.pi * fa * float(np.trapezoid(np.trapezoid(I_ci, E_sc_grid, axis=1), E_ej_grid))
    R_3br = 2.0 * np.pi * (1.0 - fa) * float(np.trapezoid(np.trapezoid(I_3br, E_sc_grid, axis=1), E_ej_grid))
    return R_ce, R_cd, R_ci, R_3br, res_list


def check_1_silicon_crossovers():
    print("\n" + "=" * 78)
    print("BENCHMARK 1 (Piron arXiv:2311.15418): INFERNO Silicon (Z=14, T=5 eV)")
    print("=" * 78)
    aa_cache = {}

    # --- 1A: 3p -> 3d (l=2 shape resonance) CE <-> CI ---
    print("\n--- 1A: Si 3p -> 3d (CE) <-> 3p -> eps d (CI) [l=2 shape resonance] ---")
    rhos_3d = [0.0750, 0.0785, 0.0800, 0.0815, 0.0840]
    warm = None
    sums_3d = []
    ce_before = ci_before = None
    for rho in rhos_3d:
        aa = solve_aa_inferno(14.0, 28.0855, rho, 5.0, E_cut=-2.0, N_r=280, lmax=12, tol=1e-6, warm=warm)
        warm = aa
        aa_cache[rho] = aa
        bs = aa["bound"]
        bmap = {f"{s['n']}{'spdf'[s['l']]}": s for s in bs}
        s3p = bmap["3p"]
        s3d = bmap.get("3d", None)
        n_bd = sum(1 for s in bs if s["l"] == 2)
        R_ce, R_cd, R_ci, R_3br, res_d = compute_ce_and_ci_channel(s3p, s3d, 2, 0.03, aa, l_proj_max=4)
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

    # Verify Levinson's theorem & Piron Fig. 23b 3d resonance energy at rho=0.100 g/cc
    aa_010 = solve_aa_inferno(14.0, 28.0855, 0.1000, 5.0, E_cut=-2.0, N_r=280, lmax=12, tol=1e-6, warm=warm)
    E_010, d_010, res_010 = adaptive_resonance_grid(1e-5, 0.10, 2, aa_010["V"], aa_010["grid"], 14.0, n_init=40, ddelta_max=0.05)
    # Check Levinson drop of delta_2(0+) and exact +pi phase restoration across the 3d resonance
    E_lo0, d_lo0, _ = adaptive_resonance_grid(1e-6, 0.05, 2, aa_cache[0.0800]["V"], aa_cache[0.0800]["grid"], 14.0, n_init=35, ddelta_max=0.04, max_depth=22)
    E_lo1, d_lo1, _ = adaptive_resonance_grid(1e-6, 0.05, 2, aa_cache[0.0815]["V"], aa_cache[0.0815]["grid"], 14.0, n_init=35, ddelta_max=0.04, max_depth=22)
    # Anchor high-energy (E=0.05 Ha) smooth continuum phase so both share the same branch at E=0.05 Ha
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
    rhos_4s = [0.1200, 0.1350, 0.1400, 0.1460, 0.1500, 0.1650]
    warm = aa_010
    kce_4s, kci_4s = [], []
    for rho in rhos_4s:
        aa = solve_aa_inferno(14.0, 28.0855, rho, 5.0, E_cut=-2.0, N_r=280, lmax=12, tol=1e-6, warm=warm)
        warm = aa
        bs = aa["bound"]
        bmap = {f"{s['n']}{'spdf'[s['l']]}": s for s in bs}
        s3p = bmap["3p"]
        s4s = bmap.get("4s", None)
        R_ce, R_cd, R_ci, R_3br, _ = compute_ce_and_ci_channel(s3p, s4s, 0, 0.03, aa, l_proj_max=4)
        fac = 1.0 / aa["n0"]
        K_ce, K_ci = R_ce * fac, R_ci * fac
        K_sum = K_ce + K_ci
        db_err = abs((R_ce + R_ci) - (R_cd + R_3br)) / max(R_ce + R_ci, 1e-30)
        assert db_err < 1e-13
        kce_4s.append(K_ce)
        kci_4s.append(K_ci)
        if s4s is not None:
            tag = f"bound E={s4s['E']*HA_TO_EV:+7.4f} eV (fin={s4s['frac_in']:.3f})"
        else:
            _, d0 = continuum_state_l(1e-5, 0, aa["V"], aa["grid"], 14.0)
            a_s = -np.tan(d0) / np.sqrt(2e-5)
            tag = f"VIRTUAL a_s={a_s:+7.1f} a0"
        print(f"  rho={rho:.4f} | 4s: {tag:34s} | K_CE={K_ce:.4f} | K_CI(s)={K_ci:.4f} | SUM={K_sum:.4f} | DB={db_err:.1e}")

    assert kce_4s[3] < 0.08 * kce_4s[0]
    ci_s_jump = abs(kci_4s[4] - kci_4s[3]) / kci_4s[3]
    assert ci_s_jump < 0.03
    print(f"  --> l=0 K_CE vanishes smoothly ({kce_4s[0]:.4f} -> {kce_4s[3]:.4f} -> 0), K_CI(s) individually continuous ({100*ci_s_jump:.2f}%) [PASS]")

    # --- 1C: Si 2p -> 3s across 3d pressure ionization (Piron Fig. 23b DC <-> CE crossover) ---
    print("\n--- 1C: Si 2p -> 3s across 3d pressure ionization (Piron Fig. 23b DC <-> CE) ---")
    sums_2p3s = []
    for rho in [0.0785, 0.0800, 0.0815, 0.0840]:
        aa = aa_cache[rho]
        V, grid, mu, T_ha = aa["V"], aa["grid"], aa["mu"], aa["T_ha"]
        bmap = {f"{s['n']}{'spdf'[s['l']]}": s for s in aa["bound"]}
        s2p, s3s, s3d = bmap["2p"], bmap["3s"], bmap.get("3d", None)
        ext = build_extended_grid(grid, R_ext=max(3.5 * aa["R_WS"], 45.0), N_ext=150)
        r, w = ext["r"], ext["w"]
        P2p, P3s = extend_bound_wf(s2p, ext), extend_bound_wf(s3s, ext)
        dE = s3s["E"] - s2p["E"]
        f2p, f3s = fermi(s2p["E"], mu, T_ha), fermi(s3s["E"], mu, T_ha)

        if s3d is not None:
            E0_dc = dE + s3d["E"]
            P3d = extend_bound_wf(s3d, ext)
            s_dc = 0.0
            for l0 in [1, 3, 5]:
                p0, ph0 = continuum_state_l(E0_dc, l0, V, grid, 14.0)
                P0 = extend_continuum_wf(p0, ph0, E0_dc, l0, ext)
                s_dc += sigma_kernel_pair(P2p, 1, P0, l0, P3s, 0, P3d, 2, r, w)
            R_dc = 2.0 * np.pi * f2p * (1.0 - f3s) * (1.0 - fermi(s3d["E"], mu, T_ha)) * fermi(E0_dc, mu, T_ha) * s_dc
            G_ai = 2.0 * np.pi * s_dc / 20.0
            tag = f"3d bound E={s3d['E']*HA_TO_EV:+7.4f} eV"
        else:
            R_dc = 0.0
            G_ai = np.nan

        E1_g, _, res_d = adaptive_resonance_grid(1e-5, 0.06, 2, V, grid, 14.0, n_init=36, ddelta_max=0.05, max_depth=16)
        ker_e1 = np.zeros_like(E1_g)
        for i, E1 in enumerate(E1_g):
            E0 = dE + E1
            p1, ph1 = continuum_state_l(E1, 2, V, grid, 14.0)
            P1 = extend_continuum_wf(p1, ph1, E1, 2, ext)
            s_v = 0.0
            for l0 in [1, 3, 5]:
                p0, ph0 = continuum_state_l(E0, l0, V, grid, 14.0)
                P0 = extend_continuum_wf(p0, ph0, E0, l0, ext)
                s_v += sigma_kernel_pair(P2p, 1, P0, l0, P3s, 0, P1, 2, r, w)
            ker_e1[i] = fermi(E0, mu, T_ha) * (1.0 - fermi(E1, mu, T_ha)) * s_v
        R_ce_d = 2.0 * np.pi * f2p * (1.0 - f3s) * float(np.trapezoid(ker_e1, E1_g))
        scale = 1.0 / (aa["n0"] * np.exp(-dE / T_ha))
        K_dc, K_ce_d = R_dc * scale, R_ce_d * scale
        sums_2p3s.append(K_dc + K_ce_d)
        if s3d is None and res_d:
            Gt = res_d[0]["Gamma_tun"]
            G_ai = 2.0 * np.pi * (R_ce_d / (2.0 * np.pi * f2p * (1.0 - f3s) * fermi(dE + res_d[0]["E_r"], mu, T_ha) * (1.0 - fermi(res_d[0]["E_r"], mu, T_ha)))) / 20.0
            tag = f"3d RES E={res_d[0]['E_r']*HA_TO_EV:+6.4f}, Gt={Gt*HA_TO_EV:.5f} eV"
            bt_str = f"G_AI~{G_ai*HA_TO_EV:.5f} eV, B_tun={Gt/(Gt+G_ai):.3f}"
        else:
            bt_str = f"G_AI={G_ai*HA_TO_EV:.5f} eV, B_tun=0.000"
        print(f"  rho={rho:.4f} | {tag:34s} | DC={K_dc:.4e} | CE(d)={K_ce_d:.4e} | SUM={K_dc+K_ce_d:.4e} | {bt_str}")

    jump_2p3s = abs(sums_2p3s[2] - sums_2p3s[1]) / sums_2p3s[1]
    assert jump_2p3s < 0.05
    print(f"  --> Si 2p->3s (DC + CE_d) jump across 3d threshold: {100*jump_2p3s:.2f}% [PASS]")
    return aa_cache[0.0800]


def check_2_b3_kinney_benchmark():
    print("\n" + "=" * 78)
    print("BENCHMARK 2 (Kinney et al. arXiv:2602.22064): Frozen-Core B III (T=10 eV)")
    print("=" * 78)
    T_ha = 10.0 / HA_TO_EV

    # --- 2A: Bound-state benchmark & strict_fc vs smooth_n3 potential-jump audit ---
    aa_lo = solve_aa_b3(1e-4, mode="smooth_n3", T_ev=10.0, N_r=300, lmax=14, tol=1e-6)
    aa_hi = solve_aa_b3(0.40, mode="smooth_n3", T_ev=10.0, N_r=300, lmax=14, tol=1e-6)
    e1s_lo = [s["E"] * HA_TO_EV for s in aa_lo["bound"] if s["n"] == 1 and s["l"] == 0][0]
    e1s_hi = [s["E"] * HA_TO_EV for s in aa_hi["bound"] if s["n"] == 1 and s["l"] == 0][0]
    assert -228.0 < e1s_lo < -225.0 and -192.0 < e1s_hi < -189.0
    print(f"\n--- 2A: B III 1s binding energy: {e1s_lo:.2f} eV (1e-4 g/cc) to {e1s_hi:.2f} eV (0.4 g/cc) [2602.22064: -227 to -191 eV, PASS] ---")

    # Quantify strict_fc (f_{n>=2}=0, f(E>0)=f_FD) potential jump vs smooth_n3 across 3d threshold
    fc_47 = solve_aa_b3(0.0470, mode="strict_fc", T_ev=10.0, N_r=300, lmax=14, tol=1e-6)
    fc_50 = solve_aa_b3(0.0500, mode="strict_fc", T_ev=10.0, N_r=300, lmax=14, tol=1e-6)
    sm_44 = solve_aa_b3(0.0440, mode="smooth_n3", T_ev=10.0, N_r=300, lmax=14, tol=1e-6)
    sm_47 = solve_aa_b3(0.0470, mode="smooth_n3", T_ev=10.0, N_r=300, lmax=14, tol=1e-6)
    dmu_fc = (fc_50["mu"] - fc_47["mu"]) * HA_TO_EV
    e2p_fc47 = [s["E"] * HA_TO_EV for s in fc_47["bound"] if s["n"] == 2 and s["l"] == 1][0]
    e2p_fc50 = [s["E"] * HA_TO_EV for s in fc_50["bound"] if s["n"] == 2 and s["l"] == 1][0]
    dmu_sm = (sm_47["mu"] - sm_44["mu"]) * HA_TO_EV
    e2p_sm44 = [s["E"] * HA_TO_EV for s in sm_44["bound"] if s["n"] == 2 and s["l"] == 1][0]
    e2p_sm47 = [s["E"] * HA_TO_EV for s in sm_47["bound"] if s["n"] == 2 and s["l"] == 1][0]
    assert dmu_fc < -0.30 and dmu_sm > 0.50
    print(f"  Strict frozen-core (f_n>=2=0) across 3d PI (0.047->0.050): dmu={dmu_fc:+.2f} eV (unphysical backward jump!), dE_2p={e2p_fc50-e2p_fc47:+.3f} eV")
    print(f"  Spectator-continuous (f_2s,2p=0) across 3d PI (0.044->0.047): dmu={dmu_sm:+.2f} eV (smooth), dE_2p={e2p_sm47-e2p_sm44:+.3f} eV [PASS]")

    # --- 2B: Elastic unitarity breakdown at 3d resonance (smooth_n3) ---
    print("\n--- 2B: Elastic Resonance Unitarity Breakdown: 1st-DW vs Exact Unitary Baranger ---")
    warm = sm_44
    ratios_el = {}
    for rho in [0.0455, 0.0490, 0.0580]:
        aa = solve_aa_b3(rho, mode="smooth_n3", T_ev=10.0, N_r=350, lmax=14, tol=1e-6, warm=warm)
        warm = aa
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
        w_in[0] *= 0.5
        w_in[-1] *= 0.5
        sin2_ex = np.zeros_like(E_win)
        d1st_sq = np.zeros_like(E_win)
        for i, E in enumerate(E_win):
            P_aa, _ = continuum_state_l(E, 2, V_aa, grid, 5.0)
            _, ds = continuum_state_l(E, 2, V_2s, grid, 5.0)
            _, dp = continuum_state_l(E, 2, V_2p, grid, 5.0)
            sin2_ex[i] = np.sin(dp - ds) ** 2
            d1st_sq[i] = (-np.pi * float(np.sum((P_aa ** 2) * dV * w_in))) ** 2

        dE_r = res_p[0]["E_r"] - res_s[0]["E_r"]
        I_ex = float(np.trapezoid(sin2_ex, E_win))
        I_1st = float(np.trapezoid(d1st_sq, E_win))
        ov = I_1st / I_ex
        ana_ov = 1.0 + (dE_r / G_tun) ** 2
        ratios_el[rho] = (ov, ana_ov, float(d1st_sq.max()))
        print(f"  rho={rho:.4f} (3d): E_r={E_r*HA_TO_EV:.4f}, G_tun={G_tun*HA_TO_EV:.5f}, dE_r={dE_r*HA_TO_EV:+.5f} eV | "
              f"max(d1st^2)={d1st_sq.max():.2e} | I_1st/I_ex={ov:.2f}x (analytic={ana_ov:.2f}x)")
    assert ratios_el[0.0455][0] > 1000.0 and ratios_el[0.0455][2] > 1e3
    assert abs(ratios_el[0.0490][0] - ratios_el[0.0490][1]) / ratios_el[0.0490][1] < 0.04
    assert abs(ratios_el[0.0580][0] - ratios_el[0.0580][1]) / ratios_el[0.0580][1] < 0.015

    # --- 2C: Inelastic DC <-> CE Continuity & Exact LS-resolved K-matrix Unitarization ---
    print("\n--- 2C: B III 2s<->2p across 3d Threshold: DC<->CE Continuity & Exact LS K-Matrix ---")
    warm = None
    sums_b3 = []
    wce_lo = wce_hi = None
    lam_T = np.sqrt(2.0 * np.pi / T_ha)
    for rho in [0.0400, 0.0445, 0.0450, 0.0460, 0.0480, 0.0530, 0.0620, 0.0680]:
        aa = solve_aa_b3(rho, mode="smooth_n3", T_ev=10.0, N_r=350, lmax=14, tol=1e-6, warm=warm)
        warm = aa
        V, grid, n_i = aa["V"], aa["grid"], aa["n_i"]
        bmap = {f"{s['n']}{'spdfg'[s['l']]}": s for s in aa["bound"]}
        s2s, s2p, s3d = bmap["2s"], bmap["2p"], bmap.get("3d", None)
        dE = s2p["E"] - s2s["E"]
        ext = build_extended_grid(grid, R_ext=max(4.0 * aa["R_WS"], 50.0), N_ext=180)
        P2s, P2p = extend_bound_wf(s2s, ext), extend_bound_wf(s2p, ext)
        r, w = ext["r"], ext["w"]
        pref_2s = (3.0 * n_i) * (np.pi / 8.0) * (lam_T ** 3)

        if s3d is not None:
            E0_dc = dE + s3d["E"]
            P3d = extend_bound_wf(s3d, ext)
            s_dc = 0.0
            LS_G = {}
            for L in [1, 3]:
                p0, ph0 = continuum_state_l(E0_dc, L, V, grid, 5.0)
                P0 = extend_continuum_wf(p0, ph0, E0_dc, L, ext)
                sig_L = sigma_kernel_pair(P2s, 0, P0, L, P2p, 1, P3d, 2, r, w)
                s_dc += sig_L
                if rho == 0.0445:
                    R1d = slater_integral(P2s, P2p, P0, P3d, 1, r, w)
                    R2e = slater_integral(P2s, P3d, P0, P2p, 2, r, w)
                    DL = ((-1) ** (2 * L + 1)) * wigner6j(0, L, L, 2, 1, 1) * red_C(0, 1, 1) * red_C(L, 1, 2) * R1d
                    EL = ((-1) ** (2 * L + 2)) * wigner6j(0, L, L, 1, 2, 2) * red_C(0, 2, 2) * red_C(L, 2, 1) * R2e
                    sig_LS = (2 * L + 1) * ((DL + EL) ** 2 + 3.0 * (DL - EL) ** 2)
                    assert abs(sig_LS - sig_L) < 1e-13
                    LS_G[L] = (2.0 * np.pi * (DL + EL) ** 2 * HA_TO_EV, 2.0 * np.pi * (DL - EL) ** 2 * HA_TO_EV)
            w_dc = pref_2s * np.exp(-E0_dc / T_ha) * s_dc
            G_ai_nat = (2.0 * np.pi * s_dc / 40.0) * HA_TO_EV
            tag = f"3d bound E={s3d['E']*HA_TO_EV:+7.4f} eV"
            bt_info = f"G_AI(nat)={G_ai_nat:.4f} eV, B_tun=0.000"
            if rho == 0.0445:
                print(f"  [LS Exact Autoionization Widths at rho=0.0445: 1P^o={LS_G[1][0]:.4f}, 3P^o={LS_G[1][1]:.4f}, "
                      f"1F^o={LS_G[3][0]:.4f}, 3F^o={LS_G[3][1]:.4f} eV; LS sum err < 1e-13, PASS]")
        else:
            w_dc = 0.0

        E1_g, _, res2 = adaptive_resonance_grid(1e-6, 0.12, 2, V, grid, 5.0, n_init=45, ddelta_max=0.02, max_depth=22)
        ker = np.zeros_like(E1_g)
        for i, E1 in enumerate(E1_g):
            E0 = dE + E1
            p1, ph1 = continuum_state_l(E1, 2, V, grid, 5.0)
            P1 = extend_continuum_wf(p1, ph1, E1, 2, ext)
            s_v = 0.0
            for L in [1, 3]:
                p0, ph0 = continuum_state_l(E0, L, V, grid, 5.0)
                P0 = extend_continuum_wf(p0, ph0, E0, L, ext)
                s_v += sigma_kernel_pair(P2s, 0, P0, L, P2p, 1, P1, 2, r, w)
            ker[i] = s_v
        w_ce = pref_2s * float(np.trapezoid(np.exp(-(dE + E1_g) / T_ha) * ker, E1_g))
        w_sum = (w_dc + w_ce) * HA_TO_EV
        sums_b3.append(w_sum)
        if rho == 0.0445:
            wce_lo = w_ce * HA_TO_EV
        if rho == 0.0450:
            wce_hi = w_ce * HA_TO_EV
        if s3d is None and res2:
            Er, Gt = res2[0]["E_r"], res2[0]["Gamma_tun"]
            G_ai_nat = (np.pi ** 2 * Gt / 40.0) * float(np.max(ker)) * HA_TO_EV
            Gt_ev = Gt * HA_TO_EV
            B_tun = Gt_ev / (Gt_ev + G_ai_nat)
            tag = f"3d RES E={Er*HA_TO_EV:+6.4f}, Gt={Gt_ev:.5f} eV"
            bt_info = f"G_AI(nat)={G_ai_nat:.4f} eV, B_tun={B_tun:.3f}"
        print(f"  rho={rho:.4f} | {tag:34s} | w_DC={w_dc*HA_TO_EV:.5f} | w_CE(d)={w_ce*HA_TO_EV:.5f} | SUM={w_sum:.5f} eV | {bt_info}")

    ce_jump_ratio = wce_hi / wce_lo
    sum_jump = abs(sums_b3[2] - sums_b3[1]) / sums_b3[1]
    print(f"  --> Continuum-only w_CE(d) jumps {ce_jump_ratio:.2f}x | Unified (w_DC+w_CE) jump: {100*sum_jump:.2f}% [PASS]")
    assert ce_jump_ratio > 7.0 and sum_jump < 0.02

    # --- 2D: Consistent Dynamic Electron RPA vs Static Screening ---
    print("\n--- 2D: B III 2s->2p Dynamic RPA vs Static TF vs Static Total-Debye (Nq=160, R_ext=80 a0) ---")
    q_grid = np.concatenate([np.geomspace(1e-3, 0.5, 80), np.linspace(0.55, 8.0, 80)])
    E1_grid = np.geomspace(0.01, 4.0, 18)
    rpa_ratios = {}
    for rho in [0.001, 0.010, 0.045, 0.100, 0.200, 0.400]:
        aa = aa_hi if rho == 0.400 else solve_aa_b3(rho, mode="smooth_n3", T_ev=10.0, N_r=300, lmax=14, tol=1e-6)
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

        kb = np.zeros_like(E1_grid)
        kr = np.zeros_like(E1_grid)
        kt = np.zeros_like(E1_grid)
        kd = np.zeros_like(E1_grid)
        lmax_p = 10
        for idx, E1 in enumerate(E1_grid):
            E0 = dE + E1
            P0s = [extend_continuum_wf(*continuum_state_l(E0, l, V, grid, 5.0), E0, l, ext) for l in range(lmax_p + 2)]
            P1s = [extend_continuum_wf(*continuum_state_l(E1, l, V, grid, 5.0), E1, l, ext) for l in range(lmax_p + 2)]
            sb = sr = st = sd = 0.0
            for l in range(lmax_p + 1):
                af = 4.0 * (l + 1) / 3.0
                for (l0, l1) in [(l, l + 1), (l + 1, l)]:
                    Rb = slater_integral(P2s, P2p, P0s[l0], P1s[l1], 1, r, w, kappa=0.0)
                    Rt = slater_integral(P2s, P2p, P0s[l0], P1s[l1], 1, r, w, kappa=k_TF)
                    Rd = slater_integral(P2s, P2p, P0s[l0], P1s[l1], 1, r, w, kappa=k_D)
                    F01 = jl_1 @ (P0s[l0] * P1s[l1] * w)
                    Rr = Rb + (6.0 / np.pi) * np.trapezoid(F_2s2p * F01 * d_inv_eps, q_grid)
                    sb += af * Rb ** 2
                    sr += af * abs(Rr) ** 2
                    st += af * Rt ** 2
                    sd += af * Rd ** 2
            kb[idx], kr[idx], kt[idx], kd[idx] = sb, sr, st, sd
        wt = np.exp(-(dE + E1_grid) / T_ha)
        Ib, Ir, It, Id = [float(np.trapezoid(wt * arr, E1_grid)) for arr in (kb, kr, kt, kd)]
        rpa_ratios[rho] = (Ir / Ib, It / Ib, Id / Ib)
        print(f"  rho={rho:5.3f} (dE={dE*HA_TO_EV:.2f}, w_pe={w_pe*HA_TO_EV:4.2f} eV): "
              f"RPA/Bare={Ir/Ib:.3f} | StatTF/Bare={It/Ib:.3f} | StatTotDeb/Bare={Id/Ib:.3f}")
    assert rpa_ratios[0.001][0] > 0.995
    assert rpa_ratios[0.400][2] < rpa_ratios[0.400][1] < rpa_ratios[0.400][0] < 0.35
    return aa_hi, rpa_ratios[0.400][0]


def run_al_3br_point(aa, T_ev, lmax_e=4, lmax_0=7, n_e1=5, n_e2=7):
    """Evaluate solid-density Al 2p 3BR (and CI detailed balance) for a converged INFERNO Al state."""
    Z = 13.0
    q_grid = np.concatenate([np.geomspace(1e-2, 1.0, 28), np.linspace(1.1, 10.0, 28)])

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
    w_c15[0] = 0.5 * dr_c15[0]
    w_c15[-1] = 0.5 * dr_c15[-1]
    w_c15[1:-1] = 0.5 * (dr_c15[:-1] + dr_c15[1:])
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

    P_aa_low = [[extend_continuum_wf(*continuum_state_l(E, l, aa["V"], aa["grid"], Z), E, l, ext_aa)
                 for l in range(lmax_e + 1)] for E in E_grid]
    P_c4_low = [[coulomb_continuum_numerov(E, l, V_al4, grid_coul, Z)[0][mask_15]
                 for l in range(lmax_e + 1)] for E in E_grid]
    P_c3_low = [[coulomb_continuum_numerov(E, l, V_al3, grid_coul, Z)[0][mask_15]
                 for l in range(lmax_e + 1)] for E in E_grid]
    d_inv_eps = [(1.0 / rpa_dielectric_electron(q_grid, E + I2p, mu, T_ha)) - 1.0 for E in E_grid]

    G_aa = G_rpa = G_tf = G_c4 = G_c3 = G_ci_aa = 0.0
    f_2p = fermi(s2p["E"], mu, T_ha)
    omf_2p = one_minus_fermi(s2p["E"], mu, T_ha)
    for i1 in range(len(E_grid)):
        E1 = E_grid[i1]
        f1 = fermi(E1, mu, T_ha)
        omf1 = one_minus_fermi(E1, mu, T_ha)
        for i2 in range(i1, len(E_grid)):
            E2 = E_grid[i2]
            f2 = fermi(E2, mu, T_ha)
            omf2 = one_minus_fermi(E2, mu, T_ha)
            E0 = E1 + E2 + I2p
            f0 = fermi(E0, mu, T_ha)
            omf0 = one_minus_fermi(E0, mu, T_ha)
            sym = 1.0 if i1 == i2 else 2.0
            wt_3br = sym * W_E[i1] * W_E[i2] * f1 * f2 * omf0
            wt_ci = sym * W_E[i1] * W_E[i2] * f0 * omf1 * omf2
            if wt_3br < 1e-14:
                continue
            P0_aa = [extend_continuum_wf(*continuum_state_l(E0, l0, aa["V"], aa["grid"], Z), E0, l0, ext_aa) for l0 in range(lmax_0 + 1)]
            P0_c3 = [coulomb_continuum_numerov(E0, l0, V_al3, grid_coul, Z)[0][mask_15] for l0 in range(lmax_0 + 1)]
            s_aa = s_rpa = s_tf = s_c4 = s_c3 = 0.0
            for l1 in range(lmax_e + 1):
                for l2 in range(lmax_e + 1):
                    for l0 in range(lmax_0 + 1):
                        if (1 + l0 + l1 + l2) % 2 != 0:
                            continue
                        s_aa += sigma_kernel_pair(P2p_aa, 1, P0_aa[l0], l0, P_aa_low[i1][l1], l1, P_aa_low[i2][l2], l2, r_aa, w_aa, kappa=0.0)
                        s_rpa += sigma_kernel_rpa(P2p_aa, 1, P0_aa[l0], l0, P_aa_low[i1][l1], l1, P_aa_low[i2][l2], l2, r_aa, w_aa, jl_dict, q_grid, d_inv_eps[i1], d_inv_eps[i2])
                        s_tf += sigma_kernel_pair(P2p_aa, 1, P0_aa[l0], l0, P_aa_low[i1][l1], l1, P_aa_low[i2][l2], l2, r_aa, w_aa, kappa=k_tf)
                        s_c4 += sigma_kernel_pair(P2p_c15, 1, P0_c3[l0], l0, P_c4_low[i1][l1], l1, P_c4_low[i2][l2], l2, r_c15, w_c15, kappa=0.0)
                        s_c3 += sigma_kernel_pair(P2p_c15, 1, P0_c3[l0], l0, P_c3_low[i1][l1], l1, P_c3_low[i2][l2], l2, r_c15, w_c15, kappa=0.0)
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


def check_3_aluminum_3br():
    print("\n" + "=" * 78)
    print("BENCHMARK 3 (Ansia et al. arXiv:2607.00875): Solid-Density Al 2p CI & 3BR")
    print("=" * 78)
    Z, A, rho = 13.0, 26.9815, 2.7
    warm = None
    suppressions = {}
    aa_5ev = None
    res_5ev = None
    for T_ev in [2.0, 5.0, 10.0, 13.0]:
        aa = solve_aa_inferno(Z, A, rho, T_ev, E_cut=-1.0, N_r=280, lmax=14, tol=1e-6, warm=warm)
        warm = aa
        res = run_al_3br_point(aa, T_ev, lmax_e=4, lmax_0=7, n_e1=5, n_e2=7)
        if T_ev == 5.0:
            aa_5ev, res_5ev = aa, res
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


def check_4_convergence_audit(aa_si_080, aa_b3_hi, rpa_ratio_ref, aa_al_5ev, res_al_5ev):
    print("\n" + "=" * 78)
    print("CHECK 4: Numerical Convergence Audit (Radial Grid, Partial Waves, RPA q/R)")
    print("=" * 78)
    # 1. Radial grid refinement on Si rho=0.0800 g/cc: N_r=280 vs N_r=420
    aa_si_fine = solve_aa_inferno(14.0, 28.0855, 0.0800, 5.0, E_cut=-2.0, N_r=420, lmax=12, tol=1e-6)
    e3d_280 = [s["E"] * HA_TO_EV for s in aa_si_080["bound"] if s["n"] == 3 and s["l"] == 2][0]
    e3d_420 = [s["E"] * HA_TO_EV for s in aa_si_fine["bound"] if s["n"] == 3 and s["l"] == 2][0]
    de_si = abs(e3d_420 - e3d_280)
    assert de_si < 1e-3
    print(f"  Si radial grid (N_r=280 vs 420) E_3d     : {e3d_280:+.6f} vs {e3d_420:+.6f} eV (diff={de_si:.2e} eV) [PASS]")

    # 2. B III dynamic RPA convergence at rho=0.40 g/cc: (Nq=160, R_ext=80) vs (Nq=220, R_ext=110)
    V, grid, mu, T_ha = aa_b3_hi["V"], aa_b3_hi["grid"], aa_b3_hi["mu"], aa_b3_hi["T_ha"]
    bmap = {f"{s['n']}{'spdfg'[s['l']]}": s for s in aa_b3_hi["bound"]}
    s2s, s2p = bmap["2s"], bmap["2p"]
    dE = s2p["E"] - s2s["E"]
    ext = build_extended_grid(grid, R_ext=110.0, N_ext=340)
    P2s, P2p = extend_bound_wf(s2s, ext), extend_bound_wf(s2p, ext)
    r, w = ext["r"], ext["w"]
    q_fine = np.concatenate([np.geomspace(1e-3, 0.5, 110), np.linspace(0.55, 10.0, 110)])
    d_inv_eps = (1.0 / rpa_dielectric_electron(q_fine, dE, mu, T_ha)) - 1.0
    jl_1 = spherical_jn(1, q_fine[:, None] * r[None, :])
    F_2s2p = jl_1 @ (P2s * P2p * w)
    E1_grid = np.geomspace(0.01, 4.0, 18)
    kb, kr = np.zeros_like(E1_grid), np.zeros_like(E1_grid)
    for idx, E1 in enumerate(E1_grid):
        E0 = dE + E1
        P0s = [extend_continuum_wf(*continuum_state_l(E0, l, V, grid, 5.0), E0, l, ext) for l in range(12)]
        P1s = [extend_continuum_wf(*continuum_state_l(E1, l, V, grid, 5.0), E1, l, ext) for l in range(12)]
        sb = sr = 0.0
        for l in range(11):
            af = 4.0 * (l + 1) / 3.0
            for (l0, l1) in [(l, l + 1), (l + 1, l)]:
                Rb = slater_integral(P2s, P2p, P0s[l0], P1s[l1], 1, r, w, kappa=0.0)
                F01 = jl_1 @ (P0s[l0] * P1s[l1] * w)
                Rr = Rb + (6.0 / np.pi) * np.trapezoid(F_2s2p * F01 * d_inv_eps, q_fine)
                sb += af * Rb ** 2
                sr += af * abs(Rr) ** 2
        kb[idx], kr[idx] = sb, sr
    wt = np.exp(-(dE + E1_grid) / T_ha)
    rpa_fine = float(np.trapezoid(wt * kr, E1_grid)) / float(np.trapezoid(wt * kb, E1_grid))
    rpa_diff = abs(rpa_fine - rpa_ratio_ref) / rpa_fine
    assert rpa_diff < 0.015
    print(f"  B III RPA (160/80 vs 220/110) at 0.4 g/cc: {rpa_ratio_ref:.4f} vs {rpa_fine:.4f} (rel diff={100*rpa_diff:.2f}%) [PASS]")

    # 3. Al 3BR partial-wave & energy-grid convergence at T=5 eV: (4,7,12) vs (5,8,14)
    res_fine = run_al_3br_point(aa_al_5ev, 5.0, lmax_e=5, lmax_0=8, n_e1=6, n_e2=8)
    tau_aa_0, tau_aa_f = AU_TIME_FS / res_al_5ev["G_rpa"], AU_TIME_FS / res_fine["G_rpa"]
    tau_c4_0, tau_c4_f = AU_TIME_FS / res_al_5ev["G_c4"], AU_TIME_FS / res_fine["G_c4"]
    d_aa = abs(tau_aa_f - tau_aa_0) / tau_aa_f
    d_c4 = abs(tau_c4_f - tau_c4_0) / tau_c4_f
    assert d_aa < 0.02 and d_c4 < 0.05
    print(f"  Al 3BR T=5 eV (lmax=4/7,NE=12 vs 5/8,14) : tau_RPA {tau_aa_0:.2f}->{tau_aa_f:.2f} fs ({100*d_aa:.2f}%), "
          f"tau_Z4 {tau_c4_0:.2f}->{tau_c4_f:.2f} fs ({100*d_c4:.2f}%) [PASS]")


if __name__ == "__main__":
    t0 = time.time()
    check_0_core_identities()
    aa_si_080 = check_1_silicon_crossovers()
    aa_b3_hi, rpa_ref = check_2_b3_kinney_benchmark()
    aa_al_5ev, res_al_5ev = check_3_aluminum_3br()
    check_4_convergence_audit(aa_si_080, aa_b3_hi, rpa_ref, aa_al_5ev, res_al_5ev)
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS AND ASSERTIONS PASSED in {time.time() - t0:.1f}s")
    print("=" * 78)
