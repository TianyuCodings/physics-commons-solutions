#!/usr/bin/env python3
"""
Standalone verification script for PC-008880 (PC-8880):
"Stability of a four-atom nematic superfluid after melting LO stripes"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network).
Runtime: ~95-130 seconds (8 workers) / < 4 minutes (2 workers), strictly < 5 min.

Reproduces and asserts every key quantitative result reported in SOLUTION.md & CHANGES.md:
  Module 1: 1D Machida-Nakanishi benchmark & 3D quasiclassical Eilenberger soliton lattice
            (h_c1(0), strictly repulsive V_3D(L), O(1) superfluid stiffnesses rho_s^perp and
            current-conserving rho_s^parallel).
  Module 2: 3D Eilenberger linear-response Hessian for smectic bend modulus K(L, h, T),
            confirming microscopically Radzihovsky (2011) Sec. IV.2.2 relation K(L) = kappa_dw / L,
            and full verified-equilibrium h-sweep across the 3D LO phase at T = 0.10 Delta_0 from
            h = 0.6587 (strictly above h_c1(0.10) = 0.65855) up to h = 0.715 (near h_c2^-).
  Module 3: O(ds^4) Richardson-extrapolated 3D spherical pi-domain wall ray integration
            extracting the Gaussian saddle-splay modulus kappa_bar_dw(T) < 0 and proving
            0 < gamma_G(T) = -kappa_bar_dw(T) / kappa_dw(T) < 10/9 across T = 0.12, 0.16, 0.18, 0.20 Delta_0.
  Module 4: 3D BCS-BEC crossover calibration (matching Yoshida-Yip 2007), thermal Helfrich +
            Peliti-Leibler/David RG window Delta h_{SF4-Nm}(T, 1/(k_F a)) strictly inside the
            LO stability region 1/(k_F a) <= -0.845 across T = 0.12, 0.16, 0.18, 0.20 Delta_0
            (demonstrating bulk thermal depairing T_4e/T < 1 at T = 0.18-0.20 near -0.85),
            3D anisotropic Frank-de Gennes-LO dual propagator check, and dilute Helfrich moduli.
  Module 5: Nonperturbative 3D lattice Monte Carlo with ALL couplings computed directly from
            microscopic moduli via the explicit continuum-to-lattice mapping (zero hand-picked J4),
            with 10-block jackknife standard errors on every observable:
            - Exact unit tests (Model A Ax/Ay/phase dE & Frank overrelaxation invariance; Model B
              phase/director dE & Z_2 gauge invariance; Villain Z_2 gauge, Poisson continuity, d2H & LUT);
            - Mapped Model A (Anisotropic Frank K1=K2=K3 vs Maxwell K1=0, exact Gaussian heat-bath +
              overrelaxation for A_perp) at low-h (h=0.6587) and high-h control (h=0.715);
            - Mapped Model B (Full SO(3) RP^2 nematic with pi-disclinations) at bare low-h (h=0.6587,
              with hot-start check), dilute Helfrich low-h (T=0.16, 1/(k_F a)=-0.90, L=xi_top, with
              hot-start check), and high-h control (h=0.715, yielding J4=0 automatically);
            - Exact Poisson-resummed Villain Model B cross-check (ZERO cosine J4 term) at both
              dilute Helfrich low-h and high-h control (h=0.715).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import ellipk, ellipe
from scipy.optimize import brentq
from scipy.interpolate import CubicSpline
from scipy.integrate import quad

N_WORKERS = min(8, os.cpu_count() or 1)


# =============================================================================
# SHARED 3D QUASICLASSICAL EILENBERGER / RICCATI CORE
# =============================================================================

def get_omega_quadrature(T, Nw=40):
    if T == 0.0:
        x, wx = leggauss(Nw)
        theta = 0.25 * np.pi * (x + 1.0)
        c_scale = 1.5
        wn = c_scale * np.tan(theta)
        ww = c_scale * 0.25 * np.pi * wx / (np.cos(theta) ** 2)
        return wn, ww
    n_cut = max(24, int(np.ceil(max(10.0, 25.0 * T) / (2.0 * np.pi * T))))
    wn_ex = (2 * np.arange(n_cut) + 1) * np.pi * T
    ww_ex = np.full(n_cut, 2.0 * np.pi * T)
    w_start = 2.0 * n_cut * np.pi * T
    x, wx = leggauss(20)
    u = 0.5 * (x + 1.0)
    wn_tail = w_start / u
    ww_tail = 0.5 * wx * w_start / (u ** 2)
    return np.concatenate([wn_ex, wn_tail]), np.concatenate([ww_ex, ww_tail])


def get_clustered_c_quad(N_low=24, N_high=24, c_split=0.25):
    x1, w1 = leggauss(N_low)
    c1 = 0.5 * c_split * (x1 + 1.0)
    wc1 = 0.5 * c_split * w1
    x2, w2 = leggauss(N_high)
    c2 = c_split + 0.5 * (1.0 - c_split) * (x2 + 1.0)
    wc2 = 0.5 * (1.0 - c_split) * w2
    return np.concatenate([c1, c2]), np.concatenate([wc1, wc2])


def solve_uniform_bcs(h, T=0.0, Nw=44):
    """Exact uniform BCS gap Delta, grand potential dOm, and bulk superfluid stiffness rho_bulk/rho_BCS(0)."""
    wn, ww = get_omega_quadrature(T, Nw=Nw)
    gamma_E = 0.5772156649015329
    Tc0 = np.exp(gamma_E) / np.pi
    C_T = 0.0 if T == 0.0 else (np.log(T / Tc0) + np.sum(ww * (1.0 / wn - 1.0 / np.sqrt(wn**2 + 1.0))))
    inv_S0 = 1.0 / np.sqrt(wn**2 + 1.0)
    inv_g_num = C_T + np.sum(ww * inv_S0)

    def gap_res(D):
        w = wn - 1j * h
        S = np.sqrt(w * w + D * D)
        S = np.where(np.real(S) < 0, -S, S)
        return float(np.sum(ww * np.real(1.0 / S)) - inv_g_num)

    d_hi = 1.05
    f_hi = gap_res(d_hi)
    d_lo = 0.99
    while d_lo > 0.15 and gap_res(d_lo) * f_hi > 0:
        d_lo -= 0.05
    if gap_res(d_lo) * f_hi <= 0:
        D = brentq(gap_res, d_lo, d_hi, xtol=1e-14)
    else:
        D = 0.0

    w = wn - 1j * h
    S = np.sqrt(w * w + D * D)
    S = np.where(np.real(S) < 0, -S, S)
    a = (S - w) / D if D > 1e-12 else np.zeros_like(w)
    dOm = float(C_T * D * D + np.sum(ww * (D * D * inv_S0 - np.real(2.0 * D * a))))
    rho_bulk = float(np.sum(ww * np.real((D * D) / (S ** 3)))) if D > 1e-12 else 0.0
    return D, dOm, rho_bulk


def _tree_reduce_mobius(p00, p01, p10, p11):
    a00, a01, a10, a11 = p00, p01, p10, p11
    while a00.shape[0] > 1:
        n_cur = a00.shape[0]
        n_pairs = n_cur // 2
        l00, l01, l10, l11 = a00[1:2*n_pairs:2], a01[1:2*n_pairs:2], a10[1:2*n_pairs:2], a11[1:2*n_pairs:2]
        r00, r01, r10, r11 = a00[0:2*n_pairs:2], a01[0:2*n_pairs:2], a10[0:2*n_pairs:2], a11[0:2*n_pairs:2]
        c00 = l00 * r00 + l01 * r10
        c01 = l00 * r01 + l01 * r11
        c10 = l10 * r00 + l11 * r10
        c11 = l10 * r01 + l11 * r11
        sc = np.maximum(np.maximum(np.abs(c00), np.abs(c01)), np.maximum(np.abs(c10), np.abs(c11)))
        c00, c01, c10, c11 = c00 / sc, c01 / sc, c10 / sc, c11 / sc
        if n_cur % 2 == 1:
            a00 = np.concatenate([c00, a00[-1:]], axis=0)
            a01 = np.concatenate([c01, a01[-1:]], axis=0)
            a10 = np.concatenate([c10, a10[-1:]], axis=0)
            a11 = np.concatenate([c11, a11[-1:]], axis=0)
        else:
            a00, a01, a10, a11 = c00, c01, c10, c11
    return a00[0], a01[0], a10[0], a11[0]


def riccati_antiperiodic_complex(Delta_grid, dz, om_tilde, vz_arr, twist_phase=0.0):
    N = len(Delta_grid)
    Nw, Nc = om_tilde.shape
    D_col = Delta_grid[:, None, None]
    Dc_col = np.conj(D_col)
    w = om_tilde[None, :, :]
    vz = vz_arr[None, :, :]
    S = np.sqrt(w * w + np.abs(D_col) ** 2)
    S = np.where(np.real(S) < 0, -S, S)
    tf = np.tanh(S * (dz / vz))
    th = np.tanh(S * (0.5 * dz / vz))

    m00 = S - w * tf
    m01 = D_col * tf
    m10 = Dc_col * tf
    m11 = S + w * tf
    sc = np.maximum(np.maximum(np.abs(m00), np.abs(m01)), np.maximum(np.abs(m10), np.abs(m11)))
    p, q, r, s = _tree_reduce_mobius(m00 / sc, m01 / sc, m10 / sc, m11 / sc)

    lam = -np.exp(1j * twist_phase)
    A_q, B_q, C_q = lam * r, lam * s - p, -q
    disc = np.sqrt(B_q * B_q - 4.0 * A_q * C_q)
    sgn = np.where(np.real(np.conj(B_q) * disc) >= 0, 1.0, -1.0)
    dbig = B_q + sgn * disc
    ar1 = -2.0 * C_q / dbig
    ar2 = np.where(np.abs(A_q) > 1e-30, -dbig / (2.0 * A_q), ar1)
    a0 = np.where(np.abs(r * ar1 + s) >= np.abs(r * ar2 + s), ar1, ar2)

    a_mid = np.empty((N, Nw, Nc), dtype=np.complex128)
    a_cur = a0
    for j in range(N):
        Dj, Dcj, Sj, thj, tfj = Delta_grid[j], np.conj(Delta_grid[j]), S[j], th[j], tf[j]
        wth, wtf = om_tilde * thj, om_tilde * tfj
        a_mid[j] = (a_cur * (Sj - wth) + Dj * thj) / (a_cur * Dcj * thj + (Sj + wth))
        a_cur = (a_cur * (Sj - wtf) + Dj * tfj) / (a_cur * Dcj * tfj + (Sj + wtf))

    if twist_phase == 0.0 and np.isrealobj(Delta_grid) and np.allclose(Delta_grid, Delta_grid[::-1], atol=1e-13):
        return a_mid, a_mid[::-1]

    bm00, bm01, bm10, bm11 = m00[::-1], m10[::-1], m01[::-1], m11[::-1]
    scb = np.maximum(np.maximum(np.abs(bm00), np.abs(bm01)), np.maximum(np.abs(bm10), np.abs(bm11)))
    pb, qb, rb, sb = _tree_reduce_mobius(bm00 / scb, bm01 / scb, bm10 / scb, bm11 / scb)
    Ab, Bb, Cb = lam * rb, lam * sb - pb, -qb
    discb = np.sqrt(Bb * Bb - 4.0 * Ab * Cb)
    sgnb = np.where(np.real(np.conj(Bb) * discb) >= 0, 1.0, -1.0)
    dbigb = Bb + sgnb * discb
    br1 = -2.0 * Cb / dbigb
    br2 = np.where(np.abs(Ab) > 1e-30, -dbigb / (2.0 * Ab), br1)
    bL = np.where(np.abs(rb * br1 + sb) >= np.abs(rb * br2 + sb), br1, br2)

    b_mid = np.empty((N, Nw, Nc), dtype=np.complex128)
    b_cur = bL
    for j in range(N - 1, -1, -1):
        Dj, Dcj, Sj, thj, tfj = Delta_grid[j], np.conj(Delta_grid[j]), S[j], th[j], tf[j]
        wth, wtf = om_tilde * thj, om_tilde * tfj
        b_mid[j] = (b_cur * (Sj - wth) + Dcj * thj) / (b_cur * Dj * thj + (Sj + wth))
        b_cur = (b_cur * (Sj - wtf) + Dcj * tfj) / (b_cur * Dj * tfj + (Sj + wtf))
    return a_mid, b_mid


def solve_LO_fixed_dz(L, h, T=0.0, dz_target=0.05, dim=3, Nc=28, Nw=40, tol=1e-9, max_iter=80, init_mode="tanh"):
    Nz = int(round(L / dz_target))
    dz = L / Nz
    z = (np.arange(Nz) + 0.5) * dz
    wn, ww = get_omega_quadrature(T, Nw=Nw)
    if dim == 1:
        c_arr, wc_arr = np.array([1.0]), np.array([1.0])
    else:
        x_gl, w_gl = leggauss(Nc)
        c_arr, wc_arr = 0.5 * (x_gl + 1.0), 0.5 * w_gl

    gamma_E = 0.5772156649015329
    Tc0 = np.exp(gamma_E) / np.pi
    C_T = 0.0 if T == 0.0 else (np.log(T / Tc0) + np.sum(ww * (1.0 / wn - 1.0 / np.sqrt(wn**2 + 1.0))))
    inv_S0 = 1.0 / np.sqrt(wn**2 + 1.0)
    inv_g_num = C_T + np.sum(ww * inv_S0)

    om_tilde = wn[:, None] - 1j * h + 0.0 * c_arr[None, :]
    vz_arr = c_arr[None, :]

    if init_mode == "sin":
        Delta = 0.80 * np.sin(np.pi * z / L)
    else:
        Delta = np.tanh(z / 0.8) * np.tanh((L - z) / 0.8)

    hist_x, hist_r = [], []
    err = 1.0
    for it in range(max_iter):
        a_mid, b_mid = riccati_antiperiodic_complex(Delta, dz, om_tilde, vz_arr)
        f_sym = (a_mid + b_mid) / (1.0 + a_mid * b_mid)
        f_c = np.tensordot(np.real(f_sym), wc_arr, axes=([2], [0]))
        Delta_fp = (f_c @ ww) / inv_g_num
        Delta_fp = 0.5 * (Delta_fp + Delta_fp[::-1])
        rv = Delta_fp - Delta
        err = float(np.max(np.abs(rv)))
        if err < tol:
            Delta = Delta_fp
            break
        if init_mode == "sin" and it < 12:
            Delta = 0.5 * Delta_fp + 0.5 * Delta
            continue
        hist_x.append(Delta.copy()); hist_r.append(rv.copy())
        if len(hist_x) > 5:
            hist_x.pop(0); hist_r.pop(0)
        if len(hist_r) >= 2:
            R = np.column_stack(hist_r)
            mh = R.shape[1]
            A = np.zeros((mh + 1, mh + 1))
            A[:mh, :mh] = R.T @ R + 1e-15 * np.eye(mh)
            A[:mh, mh] = 1.0; A[mh, :mh] = 1.0
            rhs = np.zeros(mh + 1); rhs[mh] = 1.0
            try:
                cc = np.linalg.solve(A, rhs)[:mh]
                cand = sum(c * x for c, x in zip(cc, hist_x)) + 0.85 * sum(c * r for c, r in zip(cc, hist_r))
                if np.min(cand) < -0.05 or np.max(cand) > 1.2:
                    Delta = 0.5 * Delta_fp + 0.5 * Delta
                    hist_x.clear(); hist_r.clear()
                else:
                    Delta = cand
            except np.linalg.LinAlgError:
                Delta = 0.6 * Delta_fp + 0.4 * Delta
        else:
            Delta = 0.6 * Delta_fp + 0.4 * Delta

    a_mid, b_mid = riccati_antiperiodic_complex(Delta, dz, om_tilde, vz_arr)
    ab_c = np.tensordot(np.real(a_mid + b_mid), wc_arr, axes=([2], [0]))
    dOm_z = C_T * Delta**2 + (Delta[:, None]**2 * inv_S0[None, :] - Delta[:, None] * ab_c) @ ww
    dOm = float(np.mean(dOm_z))

    g_mid = (1.0 - a_mid * b_mid) / (1.0 + a_mid * b_mid)
    g_c = np.tensordot(np.imag(g_mid), wc_arr, axes=([2], [0]))
    m_avg = float(2.0 * h + 2.0 * np.mean(g_c @ ww))

    dh = 2e-4
    om_p = wn[:, None] - 1j * (h + dh) + 0.0 * c_arr[None, :]
    om_m = wn[:, None] - 1j * (h - dh) + 0.0 * c_arr[None, :]
    ap, bp = riccati_antiperiodic_complex(Delta, dz, om_p, vz_arr)
    am, bm = riccati_antiperiodic_complex(Delta, dz, om_m, vz_arr)
    om_ch_0 = -np.mean(np.tensordot(Delta[:, None, None] * np.real(a_mid + b_mid), ww, axes=([1], [0])), axis=0)
    om_ch_p = -np.mean(np.tensordot(Delta[:, None, None] * np.real(ap + bp), ww, axes=([1], [0])), axis=0)
    om_ch_m = -np.mean(np.tensordot(Delta[:, None, None] * np.real(am + bm), ww, axes=([1], [0])), axis=0)
    d2om_dh2 = (om_ch_p - 2.0 * om_ch_0 + om_ch_m) / (dh ** 2)
    if dim == 3:
        rho_perp = float(0.75 * np.sum(wc_arr * (1.0 - c_arr**2) * d2om_dh2))
        rho_par_u = float(1.5 * np.sum(wc_arr * (c_arr**2) * d2om_dh2))
    else:
        rho_perp, rho_par_u = 0.0, float(0.5 * d2om_dh2[0])

    return {
        "z": z, "dz": dz, "Delta": Delta, "dOm": dOm, "m": m_avg,
        "rho_perp": rho_perp, "rho_par_unif": rho_par_u,
        "err": err, "C_T": C_T, "wn": wn, "ww": ww, "c_arr": c_arr, "wc_arr": wc_arr
    }


def compute_current_conserving_rho_par(res, h, Phi=2e-3):
    z, dz = res["z"], res["dz"]
    L = len(z) * dz
    wn, ww = res["wn"], res["ww"]
    c_arr, wc_arr = res["c_arr"], res["wc_arr"]
    C_T = res["C_T"]
    inv_S0 = 1.0 / np.sqrt(wn**2 + 1.0)
    inv_g_num = C_T + np.sum(ww * inv_S0)
    om_tilde = wn[:, None] - 1j * h + 0.0 * c_arr[None, :]
    vz_arr = c_arr[None, :]
    Delta = res["Delta"].astype(np.complex128) * np.exp(1j * Phi * z / L)

    hist_x, hist_r = [], []
    for _ in range(45):
        ap, bp = riccati_antiperiodic_complex(Delta, dz, om_tilde, vz_arr, twist_phase=Phi)
        am_r, bm_r = riccati_antiperiodic_complex(Delta[::-1], dz, om_tilde, vz_arr, twist_phase=-Phi)
        am, bm = am_r[::-1], bm_r[::-1]
        fp, fm = 2.0 * ap / (1.0 + ap * bp), 2.0 * am / (1.0 + am * bm)
        fdp, fdm = 2.0 * bp / (1.0 + ap * bp), 2.0 * bm / (1.0 + am * bm)
        f_tot = 0.25 * (fp + np.conj(fdp) + fm + np.conj(fdm))
        f_c = np.tensordot(f_tot, wc_arr, axes=([2], [0]))
        Delta_fp = (f_c @ ww) / inv_g_num
        rv = Delta_fp - Delta
        if np.max(np.abs(rv)) < 1e-10:
            Delta = Delta_fp
            break
        xr = np.concatenate([Delta.real, Delta.imag])
        rr = np.concatenate([rv.real, rv.imag])
        hist_x.append(xr); hist_r.append(rr)
        if len(hist_x) > 6:
            hist_x.pop(0); hist_r.pop(0)
        if len(hist_r) >= 2:
            R = np.column_stack(hist_r)
            mh = R.shape[1]
            A = np.zeros((mh + 1, mh + 1))
            A[:mh, :mh] = R.T @ R + 1e-15 * np.eye(mh)
            A[:mh, mh] = 1.0; A[mh, :mh] = 1.0
            rhs = np.zeros(mh + 1); rhs[mh] = 1.0
            try:
                cc = np.linalg.solve(A, rhs)[:mh]
                xn = sum(c * x for c, x in zip(cc, hist_x)) + 0.8 * sum(c * r for c, r in zip(cc, hist_r))
                Delta = xn[:len(z)] + 1j * xn[len(z):]
            except np.linalg.LinAlgError:
                Delta = 0.6 * Delta_fp + 0.4 * Delta
        else:
            Delta = 0.6 * Delta_fp + 0.4 * Delta

    ap, bp = riccati_antiperiodic_complex(Delta, dz, om_tilde, vz_arr, twist_phase=Phi)
    am_r, bm_r = riccati_antiperiodic_complex(Delta[::-1], dz, om_tilde, vz_arr, twist_phase=-Phi)
    am, bm = am_r[::-1], bm_r[::-1]
    I_raw = 0.5 * (np.conj(Delta[:, None, None]) * (ap + am) + Delta[:, None, None] * (bp + bm))
    I_c = np.tensordot(np.real(I_raw), wc_arr, axes=([2], [0]))
    dOm_Phi = float(np.mean(C_T * np.abs(Delta)**2 + (np.abs(Delta[:, None])**2 * inv_S0[None, :] - I_c) @ ww))
    gp, gm = (1.0 - ap * bp) / (1.0 + ap * bp), (1.0 - am * bm) / (1.0 + am * bm)
    jz = np.tensordot(np.imag(gp - gm), wc_arr * c_arr, axes=([2], [0])) @ ww
    jz_var = float((np.max(jz) - np.min(jz)) / (np.abs(np.mean(jz)) + 1e-30))
    return float(12.0 * (L**2) * (dOm_Phi - res["dOm"]) / (Phi**2)), jz_var


# =============================================================================
# MODULE 2 CORE: 3D EILENBERGER LINEAR-RESPONSE HESSIAN FOR K(L, h, T)
# =============================================================================

def build_hessian_Lk(res, h, k_val, M_basis=24, Nphi=8):
    z, dz, Delta = res["z"], res["dz"], res["Delta"]
    N = len(z)
    L = N * dz
    wn, ww = res["wn"], res["ww"]
    c_arr, wc_arr = res["c_arr"], res["wc_arr"]
    C_T = res["C_T"]
    Nw, Nc = len(wn), len(c_arr)

    inv_S0 = 1.0 / np.sqrt(wn**2 + 1.0)
    inv_g_num = C_T + np.sum(ww * inv_S0)
    om_tilde = wn[:, None] - 1j * h + 0.0 * c_arr[None, :]
    vz_arr = c_arr[None, :]
    a0, b0 = riccati_antiperiodic_complex(Delta, dz, om_tilde, vz_arr)

    m_idx = np.arange(M_basis)
    Phi = np.sqrt(2.0) * np.cos(np.outer(z, (2 * m_idx + 1) * np.pi / L))
    xh, wh = leggauss(Nphi // 2)
    phi_h = 0.25 * np.pi * (xh + 1.0)
    wphi_h = 0.5 * wh
    sin_th = np.sqrt(1.0 - c_arr**2)

    sig_a, sig_b = 1.0 - a0 * a0, 1.0 - b0 * b0
    den_f = (1.0 + a0 * b0) ** 2
    two_Da0 = 2.0 * Delta[:, None, None] * a0
    two_w = 2.0 * om_tilde[None, :, :]
    vz = vz_arr[None, :, :]

    def solve_a1(vx_arr):
        gam = two_w + 1j * k_val * vx_arr + two_Da0
        u_full = gam * (dz / vz)
        u_half = 0.5 * u_full
        ef, eh = np.exp(-u_full), np.exp(-u_half)
        bf = -np.expm1(-u_full) / gam * sig_a
        bh = -np.expm1(-u_half) / gam * sig_a
        y = np.zeros((Nw, Nc, M_basis), dtype=np.complex128)
        y_edges = np.empty((N, Nw, Nc, M_basis), dtype=np.complex128)
        for j in range(N):
            y_edges[j] = y
            y = ef[j, :, :, None] * y + bf[j, :, :, None] * Phi[j, None, None, :]
        P_tot = np.exp(-np.sum(u_full, axis=0))
        h_cur = -y / (1.0 + P_tot[:, :, None])
        a_mid = np.empty((N, Nw, Nc, M_basis), dtype=np.complex128)
        for j in range(N):
            a_mid[j] = eh[j, :, :, None] * (y_edges[j] + h_cur) + bh[j, :, :, None] * Phi[j, None, None, :]
            h_cur = ef[j, :, :, None] * h_cur
        return a_mid

    K_mat = np.zeros((M_basis, M_basis), dtype=np.float64)
    wt_wc = ww[:, None] * wc_arr[None, :]
    for p_idx in range(len(phi_h)):
        vx = (sin_th * np.cos(phi_h[p_idx]))[None, None, :]
        if k_val == 0.0:
            a1_avg = solve_a1(vx)
            w_pair = 1.0
        else:
            a1_avg = 0.5 * (solve_a1(vx) + solve_a1(-vx))
            w_pair = wphi_h[p_idx]
        df_sym = (sig_b[:, :, :, None] * a1_avg - sig_a[:, :, :, None] * a1_avg[::-1]) / den_f[:, :, :, None]
        df_z = np.tensordot(np.real(df_sym), wt_wc, axes=([1, 2], [0, 1]))
        K_mat += w_pair * (dz / L) * (Phi.T @ df_z)
        if k_val == 0.0:
            break
    L_mat = 2.0 * (inv_g_num * np.eye(M_basis) - K_mat)
    return 0.5 * (L_mat + L_mat.T)


def compute_K_small_k(res, h, M_basis=24, ks=(0.01, 0.02)):
    z, dz, Delta = res["z"], res["dz"], res["Delta"]
    L = len(z) * dz
    m_idx = np.arange(M_basis)
    q_m = (2 * m_idx + 1) * np.pi / L
    S_b = np.sqrt(2.0) * np.sin(np.outer(z, q_m))
    eta0 = -q_m * ((dz / L) * (S_b.T @ Delta))
    e0 = eta0 / np.linalg.norm(eta0)
    _, vecs = np.linalg.eigh(np.eye(M_basis) - np.outer(e0, e0))
    U = vecs[:, 1:]

    def ev(kv):
        Lm = build_hessian_Lk(res, h, kv, M_basis=M_basis, Nphi=8)
        Er = float(eta0 @ (Lm @ eta0))
        Lpp = U.T @ Lm @ U
        vp = U.T @ (Lm @ eta0)
        return Er + float(vp @ (-np.linalg.solve(Lpp, vp))), Er

    E0e, E0r = ev(0.0)
    e1e, e1r = ev(ks[0])
    e2e, e2r = ev(ks[1])
    y1e, y2e = (e1e - E0e) / (ks[0]**2), (e2e - E0e) / (ks[1]**2)
    y1r, y2r = (e1r - E0r) / (ks[0]**2), (e2r - E0r) / (ks[1]**2)
    Ke = (y2e - y1e) / (ks[1]**2 - ks[0]**2)
    Kr = (y2r - y1r) / (ks[1]**2 - ks[0]**2)
    Cp = y1e - Ke * (ks[0]**2)
    return E0e, Cp, Ke, Kr, L * Ke, L * Kr


def _worker_mod1_LO(args):
    tag, Lv, hh, Tv, dim, Nc, Nw = args
    r = solve_LO_fixed_dz(Lv, h=hh, T=Tv, dz_target=0.05, dim=dim, Nc=Nc, Nw=Nw)
    if tag == "3d05_4":
        om_t = r["wn"][:, None] - 1j * hh + 0.0 * r["c_arr"][None, :]
        a_f, b_f = riccati_antiperiodic_complex(r["Delta"], r["dz"], om_t, r["c_arr"][None, :])
        a_g, b_g = riccati_antiperiodic_complex(r["Delta"].astype(np.complex128), r["dz"], om_t, r["c_arr"][None, :])
        assert np.max(np.abs(b_f - b_g)) < 1e-14
        rho_par_cc, jvar = compute_current_conserving_rho_par(r, h=hh, Phi=2e-3)
        return tag, r["dOm"], r["m"], r["rho_perp"], r["rho_par_unif"], rho_par_cc, jvar
    return tag, r["dOm"], r["m"], r["rho_perp"], r["rho_par_unif"], None, None


def _worker_eq_point(args):
    hh, Leq, dL, imode, T10 = args
    _, dOm_bcs, _ = solve_uniform_bcs(hh, T=T10, Nw=40)
    r0 = solve_LO_fixed_dz(Leq,      h=hh, T=T10, dz_target=0.05, dim=3, Nc=32, Nw=40, tol=1e-9, max_iter=80, init_mode=imode)
    rp = solve_LO_fixed_dz(Leq + dL, h=hh, T=T10, dz_target=0.05, dim=3, Nc=32, Nw=40, tol=1e-9, max_iter=80, init_mode=imode)
    rm = solve_LO_fixed_dz(Leq - dL, h=hh, T=T10, dz_target=0.05, dim=3, Nc=32, Nw=40, tol=1e-9, max_iter=80, init_mode=imode)
    assert r0["err"] < 1e-7 and rp["err"] < 1e-7 and rm["err"] < 1e-7, f"Convergence failed at h={hh}: {r0['err']}"
    assert r0["dOm"] < rp["dOm"] and r0["dOm"] < rm["dOm"], f"Not a local minimum at h={hh}, L={Leq}"
    assert r0["dOm"] < dOm_bcs and r0["dOm"] < 0.0, f"LO not lower than uniform BCS and normal at h={hh}"
    B_m = (Leq**2) * (rp["dOm"] - 2.0 * r0["dOm"] + rm["dOm"]) / (dL**2)
    E0, Cp, K_m, _, LK, _ = compute_K_small_k(r0, hh, M_basis=24)
    q0 = np.pi / Leq
    B_tilde = B_m / (q0 * q0)
    rKB = (K_m * q0 * q0) / B_m
    rho_perp_phys = r0["rho_perp"] / 6.0
    if hh in (0.6587, 0.715):
        rho_par_cc, jvar = compute_current_conserving_rho_par(r0, h=hh, Phi=2e-3)
        rho_par_phys = rho_par_cc / 6.0
        rho_par_norm = rho_par_cc
    else:
        rho_par_phys = r0["rho_par_unif"] / 6.0
        rho_par_norm = r0["rho_par_unif"]
        jvar = None
    rho_bar = (rho_par_phys * (rho_perp_phys ** 2)) ** (1.0 / 3.0)
    r4B = (0.25 * rho_perp_phys) / B_tilde
    return hh, {
        "L": Leq, "q0": q0, "B": B_m, "B_tilde": B_tilde, "K": K_m, "LK": LK,
        "rho_par": rho_par_phys, "rho_perp": rho_perp_phys, "rho_bar": rho_bar,
        "rho_par_norm": rho_par_norm, "rho_perp_norm": r0["rho_perp"],
        "rKB": rKB, "r4B": r4B, "Cp": Cp, "dOm_vs_BCS": r0["dOm"] - dOm_bcs, "jvar": jvar,
    }


def _worker_LK_point(args):
    Lv, hh, T10 = args
    r = solve_LO_fixed_dz(Lv, h=hh, T=T10, dz_target=0.05, dim=3, Nc=32, Nw=40, tol=1e-9, max_iter=80)
    E0, Cp, Ke, Kr, LK, LKr = compute_K_small_k(r, hh, M_basis=24)
    return Lv, E0, Ke, LK, r["rho_perp"], r["rho_par_unif"]


# =============================================================================
# MODULE 3 CORE: 3D SPHERICAL WALL RAY SOLVER FOR GAUSSIAN MODULUS kappa_bar_dw
# =============================================================================

def solve_flat_isolated_wall(h, T=0.12, L_w=8.0, dz=0.025, Nw=44):
    N_half = int(round(L_w / dz))
    dz = L_w / N_half
    n_grid = (np.arange(-N_half, N_half) + 0.5) * dz
    N = len(n_grid)
    wn, ww = get_omega_quadrature(T, Nw=Nw)
    c_arr, wc_arr = get_clustered_c_quad(N_low=20, N_high=20, c_split=0.25)
    D_bcs, dOm_bcs, rho_bulk = solve_uniform_bcs(h, T=T, Nw=Nw)

    gamma_E = 0.5772156649015329
    Tc0 = np.exp(gamma_E) / np.pi
    C_T = np.log(T / Tc0) + np.sum(ww * (1.0 / wn - 1.0 / np.sqrt(wn**2 + 1.0)))
    inv_S0 = 1.0 / np.sqrt(wn**2 + 1.0)
    inv_g_num = C_T + np.sum(ww * inv_S0)

    om = wn[:, None] - 1j * h + 0.0 * c_arr[None, :]
    vz = c_arr[None, :]
    S_bcs = np.sqrt(om * om + D_bcs * D_bcs)
    S_bcs = np.where(np.real(S_bcs) < 0, -S_bcs, S_bcs)
    a_bulk = (S_bcs - om) / D_bcs

    def solve_ab(D_arr):
        S = np.sqrt(om[None, :, :] ** 2 + D_arr[:, None, None] ** 2)
        S = np.where(np.real(S) < 0, -S, S)
        tf = np.tanh(S * (dz / vz[None, :, :]))
        th = np.tanh(S * (0.5 * dz / vz[None, :, :]))
        a_mid = np.empty((N, len(wn), len(c_arr)), dtype=np.complex128)
        a_cur = -a_bulk.copy()
        for j in range(N):
            Dj, Sj, thj, tfj = D_arr[j], S[j], th[j], tf[j]
            wth, wtf = om * thj, om * tfj
            a_mid[j] = (a_cur * (Sj - wth) + Dj * thj) / (a_cur * Dj * thj + (Sj + wth))
            a_cur = (a_cur * (Sj - wtf) + Dj * tfj) / (a_cur * Dj * tfj + (Sj + wtf))
        return a_mid, -a_mid[::-1]

    Delta = D_bcs * np.tanh(n_grid / 0.65)
    hist_x, hist_r = [], []
    err = 1.0
    for _ in range(70):
        a_mid, b_mid = solve_ab(Delta)
        f_c = np.tensordot(np.real((a_mid + b_mid) / (1.0 + a_mid * b_mid)), wc_arr, axes=([2], [0]))
        D_fp = 0.5 * (((f_c @ ww) / inv_g_num) - ((f_c @ ww) / inv_g_num)[::-1])
        rv = D_fp - Delta
        err = float(np.max(np.abs(rv)))
        if err < 1e-9:
            Delta = D_fp
            break
        hist_x.append(Delta.copy()); hist_r.append(rv.copy())
        if len(hist_x) > 6:
            hist_x.pop(0); hist_r.pop(0)
        if len(hist_r) >= 2:
            R_m = np.column_stack(hist_r)
            mh = R_m.shape[1]
            A = np.zeros((mh + 1, mh + 1))
            A[:mh, :mh] = R_m.T @ R_m + 1e-15 * np.eye(mh)
            A[:mh, mh] = 1.0; A[mh, :mh] = 1.0
            rhs = np.zeros(mh + 1); rhs[mh] = 1.0
            try:
                cc = np.linalg.solve(A, rhs)[:mh]
                Delta = sum(c * x for c, x in zip(cc, hist_x)) + 0.8 * sum(c * r for c, r in zip(cc, hist_r))
            except np.linalg.LinAlgError:
                Delta = 0.6 * D_fp + 0.4 * Delta
        else:
            Delta = 0.6 * D_fp + 0.4 * Delta

    a_mid, b_mid = solve_ab(Delta)
    ab_c = np.tensordot(np.real(a_mid + b_mid), wc_arr, axes=([2], [0]))
    dOm_z = C_T * Delta**2 + (Delta[:, None]**2 * inv_S0[None, :] - Delta[:, None] * ab_c) @ ww
    sigma_flat = float(np.sum(dOm_z - dOm_bcs) * dz)
    g_mid = (1.0 - a_mid * b_mid) / (1.0 + a_mid * b_mid)
    g_c = np.tensordot(np.imag(g_mid), wc_arr, axes=([2], [0]))
    g_bulk = np.imag((1.0 - a_bulk * a_bulk) / (1.0 + a_bulk * a_bulk))
    g_bulk_c = np.tensordot(g_bulk, wc_arr, axes=([1], [0]))
    m_dw = float(2.0 * np.sum((g_c - g_bulk_c[None, :]) @ ww) * dz)
    mid = N // 2
    xi_dw = float(D_bcs / ((Delta[mid] - Delta[mid - 1]) / dz))
    return {
        "n": n_grid, "L_w": L_w, "Delta": Delta, "D_bcs": D_bcs, "dOm_bcs": dOm_bcs,
        "rho_bulk": rho_bulk, "sigma_flat": sigma_flat, "m_dw": m_dw, "xi_dw": xi_dw,
        "err": err, "C_T": C_T, "wn": wn, "ww": ww, "inv_S0": inv_S0
    }


def integrate_ray_excess(D_vals, om, ds_vec, D_start, D_end, ww, C_T, inv_S0, dOm_bcs):
    M = D_vals.shape[0]
    D_3 = D_vals[:, None, :]
    w_3 = om[None, :, None]
    S = np.sqrt(w_3 * w_3 + D_3 * D_3)
    S = np.where(np.real(S) < 0, -S, S)
    dt = ds_vec[None, None, :]
    tf, th = np.tanh(S * dt), np.tanh(S * (0.5 * dt))

    S_st = np.sqrt(om[:, None]**2 + D_start**2)
    S_st = np.where(np.real(S_st) < 0, -S_st, S_st)
    a_cur = np.sign(D_start) * (S_st - om[:, None]) / np.abs(D_start)
    S_en = np.sqrt(om[:, None]**2 + D_end**2)
    S_en = np.where(np.real(S_en) < 0, -S_en, S_en)
    b_cur = np.sign(D_end) * (S_en - om[:, None]) / np.abs(D_end)

    a_mid = np.empty_like(S)
    for j in range(M):
        Dj, Sj, thj, tfj = D_3[j], S[j], th[j], tf[j]
        wth, wtf = om[:, None] * thj, om[:, None] * tfj
        a_mid[j] = (a_cur * (Sj - wth) + Dj * thj) / (a_cur * Dj * thj + (Sj + wth))
        a_cur = (a_cur * (Sj - wtf) + Dj * tfj) / (a_cur * Dj * tfj + (Sj + wtf))

    b_mid = np.empty_like(S)
    for j in range(M - 1, -1, -1):
        Dj, Sj, thj, tfj = D_3[j], S[j], th[j], tf[j]
        wth, wtf = om[:, None] * thj, om[:, None] * tfj
        b_mid[j] = (b_cur * (Sj - wth) + Dj * thj) / (b_cur * Dj * thj + (Sj + wth))
        b_cur = (b_cur * (Sj - wtf) + Dj * tfj) / (b_cur * Dj * tfj + (Sj + wtf))

    dOm_s = C_T * (D_vals**2) + np.tensordot(
        (D_3**2) * inv_S0[None, :, None] - D_3 * np.real(a_mid + b_mid), ww, axes=([1], [0])
    )
    return np.sum(dOm_s - dOm_bcs, axis=0) * ds_vec


def eval_sphere_energy(flat, h, R, ds_target=0.06, Nb_in=56, Nb_gr=36, Nb_out=24):
    L_w, D_bcs, dOm_bcs = flat["L_w"], flat["D_bcs"], flat["dOm_bcs"]
    wn, ww, C_T, inv_S0 = flat["wn"], flat["ww"], flat["C_T"], flat["inv_S0"]
    om = wn - 1j * h
    n_ext = np.concatenate([[-L_w - 1.0, -L_w], flat["n"], [L_w, L_w + 1.0]])
    D_ext = np.concatenate([[-D_bcs, -D_bcs], flat["Delta"], [D_bcs, D_bcs]])
    cs = CubicSpline(n_ext, D_ext)
    def eval_D(arr):
        return np.where(arr <= -L_w, -D_bcs, np.where(arr >= L_w, D_bcs, cs(np.clip(arr, -L_w, L_w))))

    R_in, R_out = R - L_w, R + L_w
    c_min = np.sqrt(1.0 - (R_in / R)**2)
    x1, w1 = leggauss(Nb_in)
    c_arr = c_min + 0.5 * (1.0 - c_min) * (x1 + 1.0)
    wc_arr = 0.5 * (1.0 - c_min) * w1
    b1 = R * np.sqrt(1.0 - c_arr**2)
    s1 = np.sqrt(np.maximum(0.0, R_in**2 - b1**2))
    s2 = np.sqrt(R_out**2 - b1**2)
    L1 = s2 - s1
    M1 = max(180, int(np.ceil(np.max(L1) / ds_target)))
    s_g1 = s1[None, :] + ((np.arange(M1) + 0.5) / M1)[:, None] * L1[None, :]
    D1 = eval_D(np.sqrt(b1[None, :]**2 + s_g1**2) - R)
    E1 = integrate_ray_excess(D1, om, L1 / M1, -D_bcs * np.ones(Nb_in), +D_bcs * np.ones(Nb_in), ww, C_T, inv_S0, dOm_bcs)
    Om1 = 4.0 * np.pi * (R**2) * np.sum(wc_arr * c_arr * E1)

    x2, w2 = leggauss(Nb_gr)
    b2, wb2 = R_in + 0.5 * L_w * (x2 + 1.0), 0.5 * L_w * w2
    s2m = np.sqrt(R_out**2 - b2**2)
    L2 = 2.0 * s2m
    M2 = max(240, int(np.ceil(np.max(L2) / ds_target)))
    s_g2 = -s2m[None, :] + ((np.arange(M2) + 0.5) / M2)[:, None] * L2[None, :]
    D2 = eval_D(np.sqrt(b2[None, :]**2 + s_g2**2) - R)
    E2 = integrate_ray_excess(D2, om, L2 / M2, +D_bcs * np.ones(Nb_gr), +D_bcs * np.ones(Nb_gr), ww, C_T, inv_S0, dOm_bcs)
    Om2 = np.sum(2.0 * np.pi * b2 * wb2 * E2)

    x3, w3 = leggauss(Nb_out)
    b3, wb3 = R + 0.5 * L_w * (x3 + 1.0), 0.5 * L_w * w3
    s3m = np.sqrt(np.maximum(0.0, R_out**2 - b3**2))
    L3 = 2.0 * s3m
    M3 = max(160, int(np.ceil(np.max(L3) / ds_target)))
    s_g3 = -s3m[None, :] + ((np.arange(M3) + 0.5) / M3)[:, None] * L3[None, :]
    D3 = eval_D(np.sqrt(b3[None, :]**2 + s_g3**2) - R)
    E3 = integrate_ray_excess(D3, om, L3 / M3, +D_bcs * np.ones(Nb_out), +D_bcs * np.ones(Nb_out), ww, C_T, inv_S0, dOm_bcs)
    Om3 = np.sum(2.0 * np.pi * b3 * wb3 * E3)
    return float(Om1 + Om2 + Om3)


def _worker_sphere_R(args):
    flat, hc1_v, R = args
    e1 = eval_sphere_energy(flat, hc1_v, R, ds_target=0.06, Nb_in=56, Nb_gr=36, Nb_out=24)
    e2 = eval_sphere_energy(flat, hc1_v, R, ds_target=0.03, Nb_in=56, Nb_gr=36, Nb_out=24)
    return R, ((4.0 * e2 - e1) / 3.0) / (4.0 * np.pi)


def _worker_hes_or_flat(args):
    kind, Tv, hc1_v, Lw = args
    if kind == "hes":
        r_hes = solve_LO_fixed_dz(max(10.0, Lw + 2.0), h=hc1_v, T=Tv, dz_target=0.05, dim=3, Nc=36, Nw=44, tol=1e-9, max_iter=80)
        _, _, _, _, kap_ex, kap_rig = compute_K_small_k(r_hes, hc1_v, M_basis=24)
        return kind, Tv, hc1_v, Lw, (kap_ex, kap_rig)
    else:
        flat = solve_flat_isolated_wall(hc1_v, T=Tv, L_w=Lw, dz=0.025, Nw=44)
        return kind, Tv, hc1_v, Lw, flat


# =============================================================================
# MODULE 5 CORE: MICROSCOPICALLY MAPPED 3D MONTE CARLO
# =============================================================================

def _masks(L):
    x, y, z = np.meshgrid(np.arange(L), np.arange(L), np.arange(L), indexing="ij")
    even = ((x + y + z) % 2) == 0
    return even, ~even


def map_micro_to_A(rho_par, rho_perp, B_tilde, K, K1_factor=1.0, scale_to_K2=1.0, q_lat=0.5*np.pi):
    """Exact continuum-to-lattice mapping for Model A:
       2*J_par  + 4*J4_par  = rho_par  * a_lat,   2*J_par  + 4*Jc_par  = B_tilde * a_lat
       2*J_perp + 4*J4_perp = rho_perp * a_lat,   2*J_perp + 4*Jc_perp = B_tilde * a_lat
       K_{2,lat} = K_{3,lat} = K * a_lat / q_lat^2,   K_{1,lat} = K1_factor * K_{2,lat}."""
    a = scale_to_K2 * (q_lat ** 2) / K
    return {
        "J_par":   0.5 * min(rho_par,  B_tilde) * a,
        "J_perp":  0.5 * min(rho_perp, B_tilde) * a,
        "J4_par":  0.25 * max(rho_par  - B_tilde, 0.0) * a,
        "J4_perp": 0.25 * max(rho_perp - B_tilde, 0.0) * a,
        "Jc_par":  0.25 * max(B_tilde - rho_par,  0.0) * a,
        "Jc_perp": 0.25 * max(B_tilde - rho_perp, 0.0) * a,
        "K1": K1_factor * scale_to_K2, "K2": scale_to_K2, "K3": scale_to_K2,
    }


def map_micro_to_B(rho_bar, B_tilde, K, scale_to_KLL=1.0, q0=0.5*np.pi):
    """Exact continuum-to-lattice mapping for Model B:
       2*J + 4*J4 = rho_bar * a_lat,   2*J + 4*Jc = B_tilde * a_lat,   3*K_LL = K * a_lat."""
    a = 3.0 * scale_to_KLL / K
    return {
        "J":    0.5 * min(rho_bar, B_tilde) * a,
        "J4":   0.25 * max(rho_bar - B_tilde, 0.0) * a,
        "Jc":   0.25 * max(B_tilde - rho_bar, 0.0) * a,
        "K_LL": scale_to_KLL,
        "q0":   q0,
        "rho_a": rho_bar * a,
        "Bt_a":  B_tilde * a,
    }


def mcA_energy(phi_p, phi_m, Ax, Ay, p):
    Jp, Jt = p["J_par"], p["J_perp"]
    J4p, J4t = p["J4_par"], p["J4_perp"]
    Jcp, Jct = p["Jc_par"], p["Jc_perp"]
    K1, K2, K3 = p["K1"], p["K2"], p["K3"]
    phi4 = phi_p + phi_m
    phid = phi_p - phi_m
    Ep = -(Jp * np.sum(np.cos(np.roll(phi_p, -1, 2) - phi_p) + np.cos(np.roll(phi_m, -1, 2) - phi_m))
           + Jt * np.sum(np.cos(np.roll(phi_p, -1, 0) - phi_p - Ax) + np.cos(np.roll(phi_m, -1, 0) - phi_m + Ax)
                         + np.cos(np.roll(phi_p, -1, 1) - phi_p - Ay) + np.cos(np.roll(phi_m, -1, 1) - phi_m + Ay)))
    if J4p != 0.0:
        Ep -= J4p * np.sum(np.cos(np.roll(phi4, -1, 2) - phi4))
    if J4t != 0.0:
        Ep -= J4t * np.sum(np.cos(np.roll(phi4, -1, 0) - phi4) + np.cos(np.roll(phi4, -1, 1) - phi4))
    if Jcp != 0.0:
        Ep -= Jcp * np.sum(np.cos(np.roll(phid, -1, 2) - phid))
    if Jct != 0.0:
        Ep -= Jct * np.sum(np.cos(np.roll(phid, -1, 0) - phid - 2.0 * Ax) + np.cos(np.roll(phid, -1, 1) - phid - 2.0 * Ay))
    div = (Ax - np.roll(Ax, 1, 0)) + (Ay - np.roll(Ay, 1, 1))
    curl = (np.roll(Ay, -1, 0) - Ay) - (np.roll(Ax, -1, 1) - Ax)
    Ef = 0.5 * K1 * np.sum(div**2) + 0.5 * K2 * np.sum(curl**2) + 0.5 * K3 * np.sum((np.roll(Ax, -1, 2) - Ax)**2 + (np.roll(Ay, -1, 2) - Ay)**2)
    return float(Ep + Ef)


def _mcA_site_E_from_nb(ppi, pmi, nb, p):
    Jp, Jt, J4p, J4t, Jcp, Jct = p["J_par"], p["J_perp"], p["J4_par"], p["J4_perp"], p["Jc_par"], p["Jc_perp"]
    pp_pz, pp_mz, pm_pz, pm_mz, pp_px, pp_mx, pm_px, pm_mx, pp_py, pp_my, pm_py, pm_my, Axp, Axm, Ayp, Aym = nb
    p4i, pdi = ppi + pmi, ppi - pmi
    Eloc = -(Jp * (np.cos(pp_pz - ppi) + np.cos(ppi - pp_mz) + np.cos(pm_pz - pmi) + np.cos(pmi - pm_mz))
             + Jt * (np.cos(pp_px - ppi - Axp) + np.cos(ppi - pp_mx - Axm)
                     + np.cos(pm_px - pmi + Axp) + np.cos(pmi - pm_mx + Axm)
                     + np.cos(pp_py - ppi - Ayp) + np.cos(ppi - pp_my - Aym)
                     + np.cos(pm_py - pmi + Ayp) + np.cos(pmi - pm_my + Aym)))
    if J4p != 0.0:
        Eloc -= J4p * (np.cos(pp_pz + pm_pz - p4i) + np.cos(p4i - (pp_mz + pm_mz)))
    if J4t != 0.0:
        Eloc -= J4t * (np.cos(pp_px + pm_px - p4i) + np.cos(p4i - (pp_mx + pm_mx))
                       + np.cos(pp_py + pm_py - p4i) + np.cos(p4i - (pp_my + pm_my)))
    if Jcp != 0.0:
        Eloc -= Jcp * (np.cos(pp_pz - pm_pz - pdi) + np.cos(pdi - (pp_mz - pm_mz)))
    if Jct != 0.0:
        Eloc -= Jct * (np.cos(pp_px - pm_px - pdi - 2.0 * Axp) + np.cos(pdi - (pp_mx - pm_mx) - 2.0 * Axm)
                       + np.cos(pp_py - pm_py - pdi - 2.0 * Ayp) + np.cos(pdi - (pp_my - pm_my) - 2.0 * Aym))
    return Eloc


def _block_jackknife(obs, stat_fn, n_blk=10):
    b = len(obs) // n_blk
    blks = obs[:n_blk * b].reshape(n_blk, b, -1).mean(axis=1)
    tot = blks.sum(axis=0)
    full = np.asarray(stat_fn(tot / n_blk), dtype=np.float64)
    jk = np.array([stat_fn((tot - blks[k]) / (n_blk - 1)) for k in range(n_blk)], dtype=np.float64)
    se = np.sqrt(((n_blk - 1.0) / n_blk) * np.sum((jk - jk.mean(axis=0)) ** 2, axis=0))
    return full, se


def mcA_sweep(phi_p, phi_m, Ax, Ay, beta, p, masks, rng):
    Jt, Jct = p["J_perp"], p["Jc_perp"]
    K1, K2, K3 = p["K1"], p["K2"], p["K3"]
    qc = K1 + K2 + K3
    st_phi = min(np.pi, max(0.08, 1.2 / np.sqrt(max(0.1, beta * (p["J_perp"] + 2.0 * p["J4_perp"] + p["J_par"] + 2.0 * p["J4_par"])))))
    st_th  = min(np.pi, max(0.08, 1.2 / np.sqrt(max(0.1, beta * (p["J_perp"] + 2.0 * Jct + p["J_par"] + 2.0 * p["Jc_par"])))))
    st_s   = min(np.pi, max(0.12, 0.9 / np.sqrt(max(0.1, beta * (p["J_perp"] + p["J4_perp"] + Jct)))))

    for color in masks:
        nb = (
            np.roll(phi_p, -1, 2)[color], np.roll(phi_p, 1, 2)[color],
            np.roll(phi_m, -1, 2)[color], np.roll(phi_m, 1, 2)[color],
            np.roll(phi_p, -1, 0)[color], np.roll(phi_p, 1, 0)[color],
            np.roll(phi_m, -1, 0)[color], np.roll(phi_m, 1, 0)[color],
            np.roll(phi_p, -1, 1)[color], np.roll(phi_p, 1, 1)[color],
            np.roll(phi_m, -1, 1)[color], np.roll(phi_m, 1, 1)[color],
            Ax[color], np.roll(Ax, 1, 0)[color],
            Ay[color], np.roll(Ay, 1, 1)[color],
        )
        ppi, pmi = phi_p[color].copy(), phi_m[color].copy()
        E0 = _mcA_site_E_from_nb(ppi, pmi, nb, p)

        dth = rng.uniform(-st_th, st_th, size=ppi.shape)
        np_p, np_m = (ppi + dth) % (2.0 * np.pi), (pmi - dth) % (2.0 * np.pi)
        E1 = _mcA_site_E_from_nb(np_p, np_m, nb, p)
        acc = (E1 <= E0) | (rng.random(ppi.shape) < np.exp(-beta * np.maximum(E1 - E0, 0.0)))
        ppi, pmi, E0 = np.where(acc, np_p, ppi), np.where(acc, np_m, pmi), np.where(acc, E1, E0)

        dph = rng.uniform(-st_phi, st_phi, size=ppi.shape)
        np_p, np_m = (ppi + dph) % (2.0 * np.pi), (pmi + dph) % (2.0 * np.pi)
        E1 = _mcA_site_E_from_nb(np_p, np_m, nb, p)
        acc = (E1 <= E0) | (rng.random(ppi.shape) < np.exp(-beta * np.maximum(E1 - E0, 0.0)))
        ppi, pmi, E0 = np.where(acc, np_p, ppi), np.where(acc, np_m, pmi), np.where(acc, E1, E0)

        np_p = (ppi + rng.uniform(-st_s, st_s, size=ppi.shape)) % (2.0 * np.pi)
        E1 = _mcA_site_E_from_nb(np_p, pmi, nb, p)
        acc = (E1 <= E0) | (rng.random(ppi.shape) < np.exp(-beta * np.maximum(E1 - E0, 0.0)))
        ppi, E0 = np.where(acc, np_p, ppi), np.where(acc, E1, E0)

        np_m = (pmi + rng.uniform(-st_s, st_s, size=pmi.shape)) % (2.0 * np.pi)
        E1 = _mcA_site_E_from_nb(ppi, np_m, nb, p)
        acc = (E1 <= E0) | (rng.random(pmi.shape) < np.exp(-beta * np.maximum(E1 - E0, 0.0)))
        pmi, E0 = np.where(acc, np_m, pmi), np.where(acc, E1, E0)

        np_p, np_m = (ppi + np.pi) % (2.0 * np.pi), (pmi + np.pi) % (2.0 * np.pi)
        E1 = _mcA_site_E_from_nb(np_p, np_m, nb, p)
        acc = (E1 <= E0) | (rng.random(ppi.shape) < np.exp(-beta * np.maximum(E1 - E0, 0.0)))
        phi_p[color] = np.where(acc, np_p, ppi)
        phi_m[color] = np.where(acc, np_m, pmi)

    dpx, dmx = np.roll(phi_p, -1, 0) - phi_p, np.roll(phi_m, -1, 0) - phi_m
    dpy, dmy = np.roll(phi_p, -1, 1) - phi_p, np.roll(phi_m, -1, 1) - phi_m
    ddx, ddy = dpx - dmx, dpy - dmy
    sig_A = 1.0 / np.sqrt(2.0 * beta * qc)
    # 1 exact Gaussian heat-bath + 2 exact Gaussian overrelaxation sweeps (with exact cosine Metropolis filter)
    for mode in ("hb", "or", "or"):
        for color in masks:
            div = (Ax - np.roll(Ax, 1, 0)) + (Ay - np.roll(Ay, 1, 1))
            curl = (np.roll(Ay, -1, 0) - Ay) - (np.roll(Ax, -1, 1) - Ax)
            gAx = K1 * (div - np.roll(div, -1, 0)) + K2 * (curl - np.roll(curl, 1, 1)) + K3 * (2.0 * Ax - np.roll(Ax, -1, 2) - np.roll(Ax, 1, 2))
            old = Ax[color]
            prop = (old - gAx[color] / (2.0 * qc) + rng.normal(0.0, sig_A, size=old.shape)) if mode == "hb" else (old - gAx[color] / qc)
            dE = -Jt * ((np.cos(dpx[color] - prop) + np.cos(dmx[color] + prop)) - (np.cos(dpx[color] - old) + np.cos(dmx[color] + old)))
            if Jct != 0.0:
                dE -= Jct * (np.cos(ddx[color] - 2.0 * prop) - np.cos(ddx[color] - 2.0 * old))
            Ax[color] = np.where((dE <= 0.0) | (rng.random(old.shape) < np.exp(-beta * np.maximum(dE, 0.0))), prop, old)
        for color in masks:
            div = (Ax - np.roll(Ax, 1, 0)) + (Ay - np.roll(Ay, 1, 1))
            curl = (np.roll(Ay, -1, 0) - Ay) - (np.roll(Ax, -1, 1) - Ax)
            gAy = K1 * (div - np.roll(div, -1, 1)) + K2 * (np.roll(curl, 1, 0) - curl) + K3 * (2.0 * Ay - np.roll(Ay, -1, 2) - np.roll(Ay, 1, 2))
            old = Ay[color]
            prop = (old - gAy[color] / (2.0 * qc) + rng.normal(0.0, sig_A, size=old.shape)) if mode == "hb" else (old - gAy[color] / qc)
            dE = -Jt * ((np.cos(dpy[color] - prop) + np.cos(dmy[color] + prop)) - (np.cos(dpy[color] - old) + np.cos(dmy[color] + old)))
            if Jct != 0.0:
                dE -= Jct * (np.cos(ddy[color] - 2.0 * prop) - np.cos(ddy[color] - 2.0 * old))
            Ay[color] = np.where((dE <= 0.0) | (rng.random(old.shape) < np.exp(-beta * np.maximum(dE, 0.0))), prop, old)
    Ax -= 2.0 * np.pi * np.round(np.mean(Ax) / (2.0 * np.pi))
    Ay -= 2.0 * np.pi * np.round(np.mean(Ay) / (2.0 * np.pi))


def run_mcA(L, T, p, n_therm=160, n_meas=180, n_skip=2, seed=42):
    rng = np.random.default_rng(seed)
    masks = _masks(L)
    beta = 1.0 / T
    phi_p = np.zeros((L, L, L)); phi_m = np.zeros((L, L, L))
    Ax = np.zeros((L, L, L)); Ay = np.zeros((L, L, L))
    q_min = 2.0 * np.pi / L
    qp = np.exp(1j * q_min * np.arange(L))
    qhat2 = 4.0 * np.sin(0.5 * q_min)**2
    for _ in range(n_therm):
        mcA_sweep(phi_p, phi_m, Ax, Ay, beta, p, masks, rng)
    V = float(L**3)
    Jp, Jt, J4t, Jcp = p["J_par"], p["J_perp"], p["J4_perp"], p["Jc_par"]
    obs = np.empty((n_meas, 7))
    for k in range(n_meas):
        for _ in range(n_skip):
            mcA_sweep(phi_p, phi_m, Ax, Ay, beta, p, masks, rng)
        phi4 = phi_p + phi_m
        dpz, dmz = np.roll(phi_p, -1, 2) - phi_p, np.roll(phi_m, -1, 2) - phi_m
        dpx, dmx = np.roll(phi_p, -1, 0) - phi_p - Ax, np.roll(phi_m, -1, 0) - phi_m + Ax
        dpy, dmy = np.roll(phi_p, -1, 1) - phi_p - Ay, np.roll(phi_m, -1, 1) - phi_m + Ay
        d4x, d4y = np.roll(phi4, -1, 0) - phi4, np.roll(phi4, -1, 1) - phi4
        I4x = np.sum(0.5 * Jt * (np.sin(dpx) + np.sin(dmx)) + J4t * np.sin(d4x))
        E4x = np.sum(0.25 * Jt * (np.cos(dpx) + np.cos(dmx)) + J4t * np.cos(d4x))
        I4y = np.sum(0.5 * Jt * (np.sin(dpy) + np.sin(dmy)) + J4t * np.sin(d4y))
        E4y = np.sum(0.25 * Jt * (np.cos(dpy) + np.cos(dmy)) + J4t * np.cos(d4y))
        Ith = np.sum(Jp * (np.sin(dpz) - np.sin(dmz)) + 2.0 * Jcp * np.sin(dpz - dmz))
        Eth = np.sum(Jp * (np.cos(dpz) + np.cos(dmz)) + 4.0 * Jcp * np.cos(dpz - dmz))
        GT = 0.5 * (np.abs(np.sum(Ay * qp[:, None, None]))**2 + np.abs(np.sum(Ax * qp[None, :, None]))**2) / V
        m4sq = (np.abs(np.sum(np.exp(1j * phi4)))**2) / (V * V)
        obs[k] = [0.5*(E4x+E4y)/V, 0.5*(I4x**2+I4y**2)/V, Eth/V, Ith**2/V, GT, m4sq, m4sq**2]
    val, se = _block_jackknife(obs, lambda m: (m[0] - beta * m[1], m[2] - beta * m[3], qhat2 * beta * m[4], 1.0 - m[6] / (3.0 * m[5]**2 + 1e-30)))
    return {
        "Y4_perp": float(val[0]), "se_Y4_perp": float(se[0]),
        "Yth_z":   float(val[1]), "se_Yth_z":   float(se[1]),
        "inv_K2":  float(val[2]), "se_inv_K2":  float(se[2]),
        "U4":      float(val[3]), "se_U4":      float(se[3]),
    }


def mcB_energy(Psi_p, Psi_m, n, p):
    J, J4, Jc, K_LL, q0 = p["J"], p["J4"], p["Jc"], p["K_LL"], p["q0"]
    tot = 0.0
    for ax in (0, 1, 2):
        ppj, pmj, nj = np.roll(Psi_p, -1, ax), np.roll(Psi_m, -1, ax), np.roll(n, -1, ax)
        dot = np.sum(n * nj, axis=-1)
        s = np.where(dot >= 0.0, 1.0, -1.0)
        sh = q0 * (n[..., ax] + s * nj[..., ax]) / np.sqrt(2.0 + 2.0 * np.abs(dot))
        pp, mp = np.where(s > 0.0, ppj, pmj), np.where(s > 0.0, pmj, ppj)
        El = -J * (np.cos(pp - Psi_p - sh) + np.cos(mp - Psi_m + sh)) - K_LL * (1.5 * dot * dot - 0.5)
        if J4 != 0.0:
            El = El - J4 * np.cos((ppj + pmj) - (Psi_p + Psi_m))
        if Jc != 0.0:
            El = El - Jc * np.cos((pp - mp) - (Psi_p - Psi_m) - 2.0 * sh)
        tot += np.sum(El)
    return float(tot)


def _mcB_phase_E_precomp(ppi, pmi, pp_sh, mp_sh, p4n, pd_sh, J, J4, Jc):
    E = -J * np.sum(np.cos(pp_sh - ppi[None, :]) + np.cos(mp_sh - pmi[None, :]), axis=0)
    if J4 != 0.0:
        E -= J4 * np.sum(np.cos(p4n - (ppi + pmi)[None, :]), axis=0)
    if Jc != 0.0:
        E -= Jc * np.sum(np.cos(pd_sh - (ppi - pmi)[None, :]), axis=0)
    return E


def _mcB_dir_E_precomp(ni, ppi, pmi, ppn_all, pmn_all, nn_all, J, Jc, K_LL, q0):
    ax_idx = (0, 0, 1, 1, 2, 2)
    ss_val = (1.0, -1.0, 1.0, -1.0, 1.0, -1.0)
    Eloc = np.zeros(len(ppi))
    pdi = ppi - pmi
    for k in range(6):
        ax, ss = ax_idx[k], ss_val[k]
        nn, ppn, pmn = nn_all[k], ppn_all[k], pmn_all[k]
        dot = np.sum(ni * nn, axis=-1)
        s = np.where(dot >= 0.0, 1.0, -1.0)
        sh = ss * q0 * (ni[:, ax] + s * nn[:, ax]) / np.sqrt(2.0 + 2.0 * np.abs(dot))
        pp, mp = np.where(s > 0.0, ppn, pmn), np.where(s > 0.0, pmn, ppn)
        Eloc -= J * (np.cos(pp - ppi - sh) + np.cos(mp - pmi + sh)) + K_LL * (1.5 * dot * dot - 0.5)
        if Jc != 0.0:
            Eloc -= Jc * np.cos((pp - mp) - pdi - 2.0 * sh)
    return Eloc


def run_mcB(L, T, p, n_therm=220, n_meas=220, n_skip=2, seed=42, hot_start=False):
    rng = np.random.default_rng(seed)
    masks = _masks(L)
    beta = 1.0 / T
    J, J4, Jc, K_LL, q0 = p["J"], p["J4"], p["Jc"], p["K_LL"], p["q0"]
    if hot_start:
        Psi_p = rng.uniform(0.0, 2.0 * np.pi, (L, L, L))
        Psi_m = rng.uniform(0.0, 2.0 * np.pi, (L, L, L))
        n = rng.normal(0.0, 1.0, (L, L, L, 3)); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    else:
        _, _, z = np.meshgrid(np.arange(L), np.arange(L), np.arange(L), indexing="ij")
        Psi_p, Psi_m = (q0 * z) % (2.0 * np.pi), (-q0 * z) % (2.0 * np.pi)
        n = np.zeros((L, L, L, 3)); n[..., 2] = 1.0

    st_phi = min(np.pi, max(0.08, 1.2 / np.sqrt(max(0.1, beta * (2.0 * J + 4.0 * J4)))))
    st_th  = min(np.pi, max(0.08, 1.2 / np.sqrt(max(0.1, beta * (2.0 * J + 4.0 * Jc)))))
    st_s   = min(np.pi, max(0.15, 0.9 / np.sqrt(max(0.1, beta * (J + J4 + Jc)))))
    st_n   = min(1.5, max(0.08, 0.55 / np.sqrt(max(0.1, beta * (K_LL + 0.5 * J)))))
    ax_dirs = ((0, -1, 1.0), (0, 1, -1.0), (1, -1, 1.0), (1, 1, -1.0), (2, -1, 1.0), (2, 1, -1.0))

    def sweep():
        for color in masks:
            ppi, pmi, ni = Psi_p[color].copy(), Psi_m[color].copy(), n[color].copy()
            nh = len(ppi)
            ppn_all = np.empty((6, nh)); pmn_all = np.empty((6, nh)); nn_all = np.empty((6, nh, 3))
            pp_sh = np.empty((6, nh)); mp_sh = np.empty((6, nh)); p4n = np.empty((6, nh)); pd_sh = np.empty((6, nh))
            for k, (ax, d, ss) in enumerate(ax_dirs):
                ppn, pmn, nn = np.roll(Psi_p, d, ax)[color], np.roll(Psi_m, d, ax)[color], np.roll(n, d, ax)[color]
                ppn_all[k] = ppn; pmn_all[k] = pmn; nn_all[k] = nn
                dot = np.sum(ni * nn, axis=-1)
                s = np.where(dot >= 0.0, 1.0, -1.0)
                sh = ss * q0 * (ni[:, ax] + s * nn[:, ax]) / np.sqrt(2.0 + 2.0 * np.abs(dot))
                pp, mp = np.where(s > 0.0, ppn, pmn), np.where(s > 0.0, pmn, ppn)
                pp_sh[k] = pp - sh; mp_sh[k] = mp + sh; p4n[k] = ppn + pmn; pd_sh[k] = (pp - mp) - 2.0 * sh

            E0 = _mcB_phase_E_precomp(ppi, pmi, pp_sh, mp_sh, p4n, pd_sh, J, J4, Jc)
            dth = rng.uniform(-st_th, st_th, size=nh)
            np_p, np_m = (ppi + dth) % (2.0 * np.pi), (pmi - dth) % (2.0 * np.pi)
            E1 = _mcB_phase_E_precomp(np_p, np_m, pp_sh, mp_sh, p4n, pd_sh, J, J4, Jc)
            acc = (E1 <= E0) | (rng.random(nh) < np.exp(-beta * np.maximum(E1 - E0, 0.0)))
            ppi, pmi, E0 = np.where(acc, np_p, ppi), np.where(acc, np_m, pmi), np.where(acc, E1, E0)

            dph = rng.uniform(-st_phi, st_phi, size=nh)
            np_p, np_m = (ppi + dph) % (2.0 * np.pi), (pmi + dph) % (2.0 * np.pi)
            E1 = _mcB_phase_E_precomp(np_p, np_m, pp_sh, mp_sh, p4n, pd_sh, J, J4, Jc)
            acc = (E1 <= E0) | (rng.random(nh) < np.exp(-beta * np.maximum(E1 - E0, 0.0)))
            ppi, pmi, E0 = np.where(acc, np_p, ppi), np.where(acc, np_m, pmi), np.where(acc, E1, E0)

            np_p = (ppi + rng.uniform(-st_s, st_s, size=nh)) % (2.0 * np.pi)
            E1 = _mcB_phase_E_precomp(np_p, pmi, pp_sh, mp_sh, p4n, pd_sh, J, J4, Jc)
            acc = (E1 <= E0) | (rng.random(nh) < np.exp(-beta * np.maximum(E1 - E0, 0.0)))
            ppi, E0 = np.where(acc, np_p, ppi), np.where(acc, E1, E0)

            np_m = (pmi + rng.uniform(-st_s, st_s, size=nh)) % (2.0 * np.pi)
            E1 = _mcB_phase_E_precomp(ppi, np_m, pp_sh, mp_sh, p4n, pd_sh, J, J4, Jc)
            acc = (E1 <= E0) | (rng.random(nh) < np.exp(-beta * np.maximum(E1 - E0, 0.0)))
            pmi, E0 = np.where(acc, np_m, pmi), np.where(acc, E1, E0)

            np_p, np_m = (ppi + np.pi) % (2.0 * np.pi), (pmi + np.pi) % (2.0 * np.pi)
            E1 = _mcB_phase_E_precomp(np_p, np_m, pp_sh, mp_sh, p4n, pd_sh, J, J4, Jc)
            acc = (E1 <= E0) | (rng.random(nh) < np.exp(-beta * np.maximum(E1 - E0, 0.0)))
            ppi, pmi = np.where(acc, np_p, ppi), np.where(acc, np_m, pmi)
            Psi_p[color], Psi_m[color] = ppi, pmi

            Ed0 = _mcB_dir_E_precomp(ni, ppi, pmi, ppn_all, pmn_all, nn_all, J, Jc, K_LL, q0)
            pn = ni + rng.normal(0.0, st_n, size=ni.shape)
            pn /= np.linalg.norm(pn, axis=-1, keepdims=True)
            Ed1 = _mcB_dir_E_precomp(pn, ppi, pmi, ppn_all, pmn_all, nn_all, J, Jc, K_LL, q0)
            acc = (Ed1 <= Ed0) | (rng.random(nh) < np.exp(-beta * np.maximum(Ed1 - Ed0, 0.0)))
            n[color] = np.where(acc[:, None], pn, ni)

    for _ in range(n_therm):
        sweep()
    V = float(L**3)
    obs = np.empty((n_meas, 4))
    for k in range(n_meas):
        for _ in range(n_skip):
            sweep()
        nf = n.reshape(-1, 3)
        S_nem = 1.5 * np.linalg.eigvalsh((nf.T @ nf) / V - np.eye(3) / 3.0)[-1]
        E4s, I4s = 0.0, 0.0
        phi4 = Psi_p + Psi_m
        for ax in (0, 1, 2):
            ppj, pmj, nj = np.roll(Psi_p, -1, ax), np.roll(Psi_m, -1, ax), np.roll(n, -1, ax)
            dot = np.sum(n * nj, axis=-1)
            s = np.where(dot >= 0.0, 1.0, -1.0)
            sh = q0 * (n[..., ax] + s * nj[..., ax]) / np.sqrt(2.0 + 2.0 * np.abs(dot))
            pp, mp = np.where(s > 0.0, ppj, pmj), np.where(s > 0.0, pmj, ppj)
            dp, dm, d4 = pp - Psi_p - sh, mp - Psi_m + sh, (ppj + pmj) - phi4
            I4 = np.sum(0.5 * J * (np.sin(dp) + np.sin(dm)) + J4 * np.sin(d4))
            E4 = np.sum(0.25 * J * (np.cos(dp) + np.cos(dm)) + J4 * np.cos(d4))
            E4s += E4; I4s += I4 * I4
        Sk = np.abs(np.fft.fftn(np.exp(1j * Psi_p) + np.exp(1j * Psi_m)) / V) ** 2
        Sk[0, 0, 0] = 0.0
        obs[k] = [E4s / (3.0 * V), I4s / (3.0 * V), S_nem, float(np.max(Sk))]
    val, se = _block_jackknife(obs, lambda m: (m[0] - beta * m[1], m[2], m[3]))
    return {
        "Y4": float(val[0]), "se_Y4": float(se[0]),
        "S_nem": float(val[1]), "se_S_nem": float(se[1]),
        "S_peak": float(val[2]), "se_S_peak": float(se[2]),
    }


def _theta1d_exact_vec(x, c):
    """Exact 1D Jacobi theta_3 log-sum and derivatives to <1e-14 for ALL c > 0 via self-dual Poisson/direct hybrid."""
    xw = (x + np.pi) % (2.0 * np.pi) - np.pi
    if c < (0.5 / np.pi):
        mmax = 6
        ms = np.arange(-mmax, mmax + 1, dtype=np.float64)
        w = np.exp(-0.5 * (ms * ms) / c)
        ang = xw[..., None] * ms
        cos_a, sin_a = np.cos(ang), np.sin(ang)
        pf = 1.0 / np.sqrt(2.0 * np.pi * c)
        Z = pf * np.sum(cos_a * w, axis=-1)
        dZ = pf * np.sum(sin_a * (-ms * w), axis=-1)
        d2Z = pf * np.sum(cos_a * (-(ms * ms) * w), axis=-1)
        mu1 = dZ / Z
        return np.log(Z), mu1, d2Z / Z - mu1 * mu1
    js = np.arange(-6, 7, dtype=np.float64)
    u = xw[..., None] - (2.0 * np.pi) * js
    arg = -0.5 * c * (u * u)
    amax = np.max(arg, axis=-1, keepdims=True)
    w = np.exp(arg - amax)
    Z = np.sum(w, axis=-1)
    p = w / Z[..., None]
    mu1 = np.sum(p * (-c * u), axis=-1)
    mu2 = np.sum(p * ((-c * u)**2 - c), axis=-1)
    return amax[..., 0] + np.log(Z), mu1, mu2 - mu1 * mu1


def _make_theta1d_lut(c, npts=2048):
    xs = np.linspace(-np.pi, np.pi, npts, endpoint=False)
    logZ, mu1, d2 = _theta1d_exact_vec(xs, c)
    return np.append(logZ, logZ[0]), np.append(mu1, mu1[0]), np.append(d2, d2[0]), npts


def _interp_lut(x, tab, npts):
    t = (((x + np.pi) % (2.0 * np.pi)) / (2.0 * np.pi)) * npts
    i0 = np.minimum(t.astype(np.int64), npts - 1)
    f = t - i0
    return tab[i0] + f * (tab[i0 + 1] - tab[i0])


def villain_link_E_exact(dp, dm, beta, rho_a, Bt_a):
    x, y = 0.5 * (dp + dm), 0.5 * (dp - dm)
    lze_x, d1e_x, d2e_x = _theta1d_exact_vec(x, beta * rho_a)
    lzo_x, d1o_x, d2o_x = _theta1d_exact_vec(x - np.pi, beta * rho_a)
    le = lze_x + _theta1d_exact_vec(y, beta * Bt_a)[0]
    lo = lzo_x + _theta1d_exact_vec(y - np.pi, beta * Bt_a)[0]
    lmax = np.maximum(le, lo)
    we, wo = np.exp(le - lmax), np.exp(lo - lmax)
    wtot = we + wo
    pe, po = we / wtot, wo / wtot
    d1x = pe * d1e_x + po * d1o_x
    d2x = pe * (d2e_x + d1e_x**2) + po * (d2o_x + d1o_x**2) - d1x**2
    return -(lmax + np.log(wtot)) / beta, -(0.5 / beta) * d1x, -(0.25 / beta) * d2x


def mcB_villain_energy(Psi_p, Psi_m, n, beta, rho_a, Bt_a, K_LL, q0=0.5*np.pi):
    tot = 0.0
    for ax in (0, 1, 2):
        ppj, pmj, nj = np.roll(Psi_p, -1, ax), np.roll(Psi_m, -1, ax), np.roll(n, -1, ax)
        dot = np.sum(n * nj, axis=-1)
        s = np.where(dot >= 0.0, 1.0, -1.0)
        sh = q0 * (n[..., ax] + s * nj[..., ax]) / np.sqrt(2.0 + 2.0 * np.abs(dot))
        pp, mp = np.where(s > 0.0, ppj, pmj), np.where(s > 0.0, pmj, ppj)
        Hv, _, _ = villain_link_E_exact(pp - Psi_p - sh, mp - Psi_m + sh, beta, rho_a, Bt_a)
        tot += np.sum(Hv - K_LL * (1.5 * dot * dot - 0.5))
    return float(tot)


def run_mcB_villain(L, T, rho_a, Bt_a, K_LL, q0=0.5*np.pi, n_therm=160, n_meas=160, n_skip=2, seed=42):
    rng = np.random.default_rng(seed)
    masks = _masks(L)
    beta = 1.0 / T
    lz_r, d1_r, d2_r, nr = _make_theta1d_lut(beta * rho_a)
    lz_b, _, _, nb = _make_theta1d_lut(beta * Bt_a)
    _, _, z = np.meshgrid(np.arange(L), np.arange(L), np.arange(L), indexing="ij")
    Psi_p, Psi_m = (q0 * z) % (2.0 * np.pi), (-q0 * z) % (2.0 * np.pi)
    n = np.zeros((L, L, L, 3)); n[..., 2] = 1.0
    ax_dirs = ((0, -1, 1.0), (0, 1, -1.0), (1, -1, 1.0), (1, 1, -1.0), (2, -1, 1.0), (2, 1, -1.0))

    def phase_E(ppi, pmi, pp_sh, mp_sh):
        dp = pp_sh - ppi[None, :]
        dm = mp_sh - pmi[None, :]
        x, y = 0.5 * (dp + dm), 0.5 * (dp - dm)
        le = _interp_lut(x, lz_r, nr) + _interp_lut(y, lz_b, nb)
        lo = _interp_lut(x - np.pi, lz_r, nr) + _interp_lut(y - np.pi, lz_b, nb)
        lmax = np.maximum(le, lo)
        return np.sum(-(lmax + np.log(np.exp(le - lmax) + np.exp(lo - lmax))) / beta, axis=0)

    def dir_E(ni, ppi, pmi, ppn_all, pmn_all, nn_all):
        Eloc = np.zeros(len(ppi))
        for k, (ax, _, ss) in enumerate(ax_dirs):
            nn, ppn, pmn = nn_all[k], ppn_all[k], pmn_all[k]
            dot = np.sum(ni * nn, axis=-1)
            s = np.where(dot >= 0.0, 1.0, -1.0)
            sh = ss * q0 * (ni[:, ax] + s * nn[:, ax]) / np.sqrt(2.0 + 2.0 * np.abs(dot))
            pp, mp = np.where(s > 0.0, ppn, pmn), np.where(s > 0.0, pmn, ppn)
            dp, dm = pp - ppi - sh, mp - pmi + sh
            x, y = 0.5 * (dp + dm), 0.5 * (dp - dm)
            le = _interp_lut(x, lz_r, nr) + _interp_lut(y, lz_b, nb)
            lo = _interp_lut(x - np.pi, lz_r, nr) + _interp_lut(y - np.pi, lz_b, nb)
            lmax = np.maximum(le, lo)
            Eloc += -(lmax + np.log(np.exp(le - lmax) + np.exp(lo - lmax))) / beta - K_LL * (1.5 * dot * dot - 0.5)
        return Eloc

    st_phi = min(np.pi, max(0.08, 1.2 / np.sqrt(max(0.1, beta * rho_a))))
    st_th  = min(np.pi, max(0.08, 1.2 / np.sqrt(max(0.1, beta * Bt_a))))
    st_n   = min(1.5, max(0.08, 0.55 / np.sqrt(max(0.1, beta * (K_LL + 0.25 * Bt_a)))))

    def sweep():
        for color in masks:
            ppi, pmi, ni = Psi_p[color].copy(), Psi_m[color].copy(), n[color].copy()
            nh = len(ppi)
            ppn_all = np.empty((6, nh)); pmn_all = np.empty((6, nh)); nn_all = np.empty((6, nh, 3))
            pp_sh = np.empty((6, nh)); mp_sh = np.empty((6, nh))
            for k, (ax, d, ss) in enumerate(ax_dirs):
                ppn, pmn, nn = np.roll(Psi_p, d, ax)[color], np.roll(Psi_m, d, ax)[color], np.roll(n, d, ax)[color]
                ppn_all[k] = ppn; pmn_all[k] = pmn; nn_all[k] = nn
                dot = np.sum(ni * nn, axis=-1)
                s = np.where(dot >= 0.0, 1.0, -1.0)
                sh = ss * q0 * (ni[:, ax] + s * nn[:, ax]) / np.sqrt(2.0 + 2.0 * np.abs(dot))
                pp, mp = np.where(s > 0.0, ppn, pmn), np.where(s > 0.0, pmn, ppn)
                pp_sh[k] = pp - sh; mp_sh[k] = mp + sh

            E0 = phase_E(ppi, pmi, pp_sh, mp_sh)
            dth = rng.uniform(-st_th, st_th, size=nh)
            np_p, np_m = (ppi + dth) % (2.0 * np.pi), (pmi - dth) % (2.0 * np.pi)
            E1 = phase_E(np_p, np_m, pp_sh, mp_sh)
            acc = (E1 <= E0) | (rng.random(nh) < np.exp(-beta * np.maximum(E1 - E0, 0.0)))
            ppi, pmi, E0 = np.where(acc, np_p, ppi), np.where(acc, np_m, pmi), np.where(acc, E1, E0)

            dph = rng.uniform(-st_phi, st_phi, size=nh)
            np_p, np_m = (ppi + dph) % (2.0 * np.pi), (pmi + dph) % (2.0 * np.pi)
            E1 = phase_E(np_p, np_m, pp_sh, mp_sh)
            acc = (E1 <= E0) | (rng.random(nh) < np.exp(-beta * np.maximum(E1 - E0, 0.0)))
            ppi, pmi, E0 = np.where(acc, np_p, ppi), np.where(acc, np_m, pmi), np.where(acc, E1, E0)

            np_p, np_m = (ppi + np.pi) % (2.0 * np.pi), (pmi + np.pi) % (2.0 * np.pi)
            E1 = phase_E(np_p, np_m, pp_sh, mp_sh)
            acc = (E1 <= E0) | (rng.random(nh) < np.exp(-beta * np.maximum(E1 - E0, 0.0)))
            ppi, pmi = np.where(acc, np_p, ppi), np.where(acc, np_m, pmi)
            Psi_p[color], Psi_m[color] = ppi, pmi

            Ed0 = dir_E(ni, ppi, pmi, ppn_all, pmn_all, nn_all)
            pn = ni + rng.normal(0.0, st_n, size=ni.shape)
            pn /= np.linalg.norm(pn, axis=-1, keepdims=True)
            Ed1 = dir_E(pn, ppi, pmi, ppn_all, pmn_all, nn_all)
            acc = (Ed1 <= Ed0) | (rng.random(nh) < np.exp(-beta * np.maximum(Ed1 - Ed0, 0.0)))
            n[color] = np.where(acc[:, None], pn, ni)

    for _ in range(n_therm):
        sweep()
    V = float(L**3)
    obs = np.empty((n_meas, 4))
    for k in range(n_meas):
        for _ in range(n_skip):
            sweep()
        nf = n.reshape(-1, 3)
        S_nem = 1.5 * np.linalg.eigvalsh((nf.T @ nf) / V - np.eye(3) / 3.0)[-1]
        E4s, I4s = 0.0, 0.0
        for ax in (0, 1, 2):
            ppj, pmj, nj = np.roll(Psi_p, -1, ax), np.roll(Psi_m, -1, ax), np.roll(n, -1, ax)
            dot = np.sum(n * nj, axis=-1)
            s = np.where(dot >= 0.0, 1.0, -1.0)
            sh = q0 * (n[..., ax] + s * nj[..., ax]) / np.sqrt(2.0 + 2.0 * np.abs(dot))
            pp, mp = np.where(s > 0.0, ppj, pmj), np.where(s > 0.0, pmj, ppj)
            dp, dm = pp - Psi_p - sh, mp - Psi_m + sh
            x, y = 0.5 * (dp + dm), 0.5 * (dp - dm)
            lze_x, d1e_x, d2e_x = _interp_lut(x, lz_r, nr), _interp_lut(x, d1_r, nr), _interp_lut(x, d2_r, nr)
            lzo_x, d1o_x, d2o_x = _interp_lut(x - np.pi, lz_r, nr), _interp_lut(x - np.pi, d1_r, nr), _interp_lut(x - np.pi, d2_r, nr)
            le = lze_x + _interp_lut(y, lz_b, nb)
            lo = lzo_x + _interp_lut(y - np.pi, lz_b, nb)
            lmax = np.maximum(le, lo)
            we, wo = np.exp(le - lmax), np.exp(lo - lmax)
            wtot = we + wo
            pe, po = we / wtot, wo / wtot
            d1x = pe * d1e_x + po * d1o_x
            d2x = pe * (d2e_x + d1e_x**2) + po * (d2o_x + d1o_x**2) - d1x**2
            dH, d2H = -(0.5 / beta) * d1x, -(0.25 / beta) * d2x
            E4s += np.sum(d2H); I4s += (np.sum(dH)) ** 2
        Sk = np.abs(np.fft.fftn(np.exp(1j * Psi_p) + np.exp(1j * Psi_m)) / V) ** 2
        Sk[0, 0, 0] = 0.0
        obs[k] = [E4s / (3.0 * V), I4s / (3.0 * V), S_nem, float(np.max(Sk))]
    val, se = _block_jackknife(obs, lambda m: (m[0] - beta * m[1], m[2], m[3]))
    return {
        "Y4": float(val[0]), "se_Y4": float(se[0]),
        "S_nem": float(val[1]), "se_S_nem": float(se[1]),
        "S_peak": float(val[2]), "se_S_peak": float(se[2]),
    }


def _worker_mc(task):
    kind = task[0]
    if kind == "A":
        _, key, L, Tv, p, nth, nms, seed = task
        return key, L, Tv, run_mcA(L, Tv, p, n_therm=nth, n_meas=nms, n_skip=2, seed=seed)
    elif kind == "B":
        _, key, L, Tv, p, nth, nms, seed, hot = task
        return key, L, Tv, run_mcB(L, Tv, p, n_therm=nth, n_meas=nms, n_skip=2, seed=seed, hot_start=hot)
    else:
        _, key, L, Tv, rho_a, Bt_a, K_LL, nth, nms, seed = task
        return key, L, Tv, run_mcB_villain(L, Tv, rho_a, Bt_a, K_LL, n_therm=nth, n_meas=nms, n_skip=2, seed=seed)


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t0 = time.time()
    print("========================================================================")
    print(f"  PC-008880 VERIFICATION SUITE (stdlib + numpy + scipy ONLY, workers={N_WORKERS})")
    print("========================================================================", flush=True)

    with ProcessPoolExecutor(max_workers=N_WORKERS) as pool:
        # --- MODULE 1: 1D Machida-Nakanishi benchmark & 3D h_c1, V(L), rho_s ---
        t1 = time.time()
        print("\n[Module 1] 1D Machida-Nakanishi benchmark & 3D soliton-lattice moduli", flush=True)
        h1d = 0.65
        _, dOm_b1, _ = solve_uniform_bcs(h1d, T=0.0, Nw=44)
        g_ex = brentq(lambda x: ellipe(x*x)/x - 0.5*np.pi*h1d, 1e-6, 1.0 - 1e-12)
        L_ex_1d = g_ex * ellipk(g_ex*g_ex)
        sig_1d_ex = 2.0 - np.pi * h1d
        E_1d = []
        for Lv in [3.0, 3.7, 5.0, 8.0]:
            r1 = solve_LO_fixed_dz(Lv, h=h1d, T=0.0, dz_target=0.05, dim=1, Nw=44)
            E_1d.append((r1["dOm"] - dOm_b1) * Lv)
        assert E_1d[0] > E_1d[1] > E_1d[2] > E_1d[3] and abs(E_1d[-1] - sig_1d_ex) < 1e-3
        print(f"  1D h={h1d}: analytic L_eq={L_ex_1d:.4f}, sigma_1D={sig_1d_ex:+.6f}, num(L=8)={E_1d[-1]:+.6f} (strictly repulsive OK)")

        _, dOb665, _ = solve_uniform_bcs(0.665, T=0.0, Nw=40)
        _, dOb666, _ = solve_uniform_bcs(0.666, T=0.0, Nw=40)
        _, dOb05, _  = solve_uniform_bcs(0.675, T=0.05, Nw=40)
        m1_jobs = [
            ("t0_665", 12.0, 0.665, 0.0,  3, 20, 40),
            ("t0_666", 12.0, 0.666, 0.0,  3, 20, 40),
            ("3d05_3",  3.0, 0.675, 0.05, 3, 20, 40),
            ("3d05_4",  4.0, 0.675, 0.05, 3, 20, 40),
            ("3d05_6",  6.0, 0.675, 0.05, 3, 20, 40),
        ]
        m1_out = {res[0]: res for res in pool.map(_worker_mod1_LO, m1_jobs)}
        s665 = (m1_out["t0_665"][1] - dOb665) * 12.0
        s666 = (m1_out["t0_666"][1] - dOb666) * 12.0
        hc1_0 = 0.665 + s665 / (s665 - s666) * 0.001
        m_dw_0 = m1_out["t0_665"][2] * 12.0
        assert 0.664 < hc1_0 < 0.667 and 1.65 < m_dw_0 < 1.72
        print(f"  3D T=0: h_c1(0)={hc1_0:.5f} Delta_0 (Matsuo/Yoshida-Yip: 0.665), m_dw(0)={m_dw_0:.4f} N_0 v_F")

        Ew_3d = [(m1_out[k][1] - dOb05) * Lv for k, Lv in [("3d05_3", 3.0), ("3d05_4", 4.0), ("3d05_6", 6.0)]]
        _, _, _, rp05, rpar_u05, rho_par_cc, jvar = m1_out["3d05_4"]
        print(f"  3D T=0.05, h=0.675, L=4.0: rho_perp/rho_BCS={rp05:.4f}, rho_par_unif={rpar_u05:.4f}, rho_par_cc={rho_par_cc:.4f} (j_var={jvar:.2e})")
        assert 0.80 < rp05 < 0.86 and 0.97 < rho_par_cc < 1.00 and Ew_3d[0] > Ew_3d[1] > Ew_3d[2]
        print(f"  3D T=0.05 E_wall(L=3,4,6) = {[round(float(x), 6) for x in Ew_3d]} (strictly repulsive OK) [{time.time()-t1:.1f}s]")

        # --- MODULE 2: 3D Eilenberger Hessian for K(L, h, T) across h_c1^+ -> h_c2^- ---
        t2 = time.time()
        print("\n[Module 2] 3D Smectic Bend Modulus K(L) = kappa_dw/L (Radzihovsky Sec. IV.2.2) & Verified Equilibrium Sweep (T=0.10)", flush=True)
        T10 = 0.10
        _, dOb10_a, _ = solve_uniform_bcs(0.658, T=T10, Nw=40)
        _, dOb10_b, _ = solve_uniform_bcs(0.659, T=T10, Nw=40)
        hc1_10_jobs = [("t10_a", 12.0, 0.658, T10, 3, 32, 40), ("t10_b", 12.0, 0.659, T10, 3, 32, 40)]
        h_pts = [
            (0.6587, 5.10, 0.10, "tanh", T10),
            (0.6600, 4.05, 0.10, "tanh", T10),
            (0.6650, 3.30, 0.10, "tanh", T10),
            (0.6850, 2.45, 0.05, "tanh", T10),
            (0.6950, 2.25, 0.05, "tanh", T10),
            (0.7150, 2.00, 0.05, "sin",  T10),
        ]
        fut_eq = [pool.submit(_worker_eq_point, hp) for hp in h_pts]
        fut_lk = [pool.submit(_worker_LK_point, (Lv, 0.665, T10)) for Lv in (6.0, 8.0, 12.0)]
        fut_hc1_10 = [pool.submit(_worker_mod1_LO, j) for j in hc1_10_jobs]
        s10_a = (fut_hc1_10[0].result()[1] - dOb10_a) * 12.0
        s10_b = (fut_hc1_10[1].result()[1] - dOb10_b) * 12.0
        hc1_10 = 0.658 + s10_a / (s10_a - s10_b) * 0.001
        assert s10_a > 0.0 > s10_b and 0.6584 < hc1_10 < 0.6587
        print(f"  3D T=0.10 (dz=0.05): h_c1(0.10)={hc1_10:.5f} Delta_0 (sigma(0.658)={s10_a:+.2e}, sigma(0.659)={s10_b:+.2e})")
        LKs = []
        for f in fut_lk:
            Lv, E0, Ke, LK, rp, rpar = f.result()
            LKs.append(LK)
            assert abs(E0) < 2e-4
            print(f"  L={Lv:4.1f} (h=0.665): E0={E0:+.2e}, K={Ke:.6f}, L*K={LK:.5f}, rho_perp={rp:.4f}, rho_par={rpar:.4f}")
        assert abs(LKs[0] - LKs[2]) < 5e-4 and 0.080 < LKs[-1] < 0.083

        eq_moduli = dict(f.result() for f in fut_eq)
        for hh, Leq, _, _, _ in h_pts:
            m = eq_moduli[hh]
            print(f"  Eq h={hh:.4f}, L={Leq:4.2f}: dOm-BCS={m['dOm_vs_BCS']:+.2e}, B={m['B']:.6f}, Bt={m['B_tilde']:.6f}, K={m['K']:.6f}, L*K={m['LK']:.5f}, "
                  f"Kq2/B={m['rKB']:5.3f}, rp={m['rho_par_norm']:.4f}, rt={m['rho_perp_norm']:.4f}, "
                  f"rbar/Bt={m['rho_bar']/m['B_tilde']:5.2f}, r4p/Bt={m['r4B']:5.2f}, Cp={m['Cp']:+.1e}")
        assert eq_moduli[0.6587]["rKB"] > 9.0 and eq_moduli[0.7150]["rKB"] < 0.36
        assert eq_moduli[0.6587]["rho_bar"] > 70.0 * eq_moduli[0.6587]["B_tilde"]
        assert eq_moduli[0.7150]["rho_bar"] < eq_moduli[0.7150]["B_tilde"]
        print(f"  Module 2 OK [{time.time()-t2:.1f}s]")

        # --- MODULE 3: 3D Spherical Wall Gaussian Modulus kappa_bar_dw at T=0.12, 0.16, 0.18, 0.20 ---
        t3 = time.time()
        print("\n[Module 3] 3D Spherical pi-Wall Gaussian Saddle-Splay Modulus kappa_bar_dw(T) at T=0.12, 0.16, 0.18, 0.20", flush=True)
        T_specs = [
            (0.12, 0.6555343, 8.0),
            (0.16, 0.6490604, 9.0),
            (0.18, 0.6452241, 10.0),
            (0.20, 0.6409430, 11.0),
        ]
        hf_jobs = [("hes", Tv, hc1_v, Lw) for Tv, hc1_v, Lw in T_specs] + [("flat", Tv, hc1_v, Lw) for Tv, hc1_v, Lw in T_specs]
        hes_map, flat_map = {}, {}
        for kind, Tv, hc1_v, Lw, payload in pool.map(_worker_hes_or_flat, hf_jobs):
            if kind == "hes":
                hes_map[Tv] = payload
            else:
                flat_map[Tv] = payload

        sphere_jobs = []
        meta_T = {}
        for Tv, hc1_v, Lw in T_specs:
            kap_ex, kap_rig = hes_map[Tv]
            flat = flat_map[Tv]
            assert abs(flat["sigma_flat"]) < 1e-6 and abs(flat["Delta"][-1] - flat["D_bcs"]) < 1e-6
            Rs = np.array([Lw + 10.0, Lw + 14.0, Lw + 20.0, Lw + 28.0])
            meta_T[Tv] = (hc1_v, Lw, kap_ex, kap_rig, flat, Rs)
            for R in Rs:
                sphere_jobs.append((flat, hc1_v, float(R)))
        sphere_out = list(pool.map(_worker_sphere_R, sphere_jobs))
        curv_T = {}
        idx_s = 0
        for Tv, _, _ in T_specs:
            hc1_v, Lw, kap_ex, kap_rig, flat, Rs = meta_T[Tv]
            ys = np.array([sphere_out[idx_s + k][1] for k in range(len(Rs))])
            idx_s += len(Rs)
            A2 = np.column_stack([np.ones_like(Rs), Rs**2])
            p2, *_ = np.linalg.lstsq(A2, ys, rcond=None)
            max_res = float(np.max(np.abs(ys - A2 @ p2)))
            kbar = float(p2[0] - 2.0 * kap_rig)
            gamma_G = -kbar / kap_ex
            curv_T[Tv] = {
                "hc1": hc1_v, "kap": kap_ex, "kap_rig": kap_rig, "kbar": kbar, "gamma_G": gamma_G,
                "m_dw": flat["m_dw"], "xi_dw": flat["xi_dw"], "rho_bulk": flat["rho_bulk"], "res": max_res,
            }
            print(f"  T={Tv:.2f}, h_c1={hc1_v:.6f}: kap_dw={kap_ex:.5f}, 2*kap_rig={2*kap_rig:.5f}, 2*kr+kb={p2[0]:.5f} (res={max_res:.2e})")
            print(f"    => kappa_bar_dw={kbar:+.5f}, gamma_G={gamma_G:.4f} in (0, 10/9), m_dw={flat['m_dw']:.4f}, xi_dw={flat['xi_dw']:.4f}, rho_bulk={flat['rho_bulk']:.4f}")
            assert -0.040 < kbar < -0.008 and 0.20 < gamma_G < 0.50 and gamma_G < 10.0 / 9.0
        print(f"  Module 3 OK [{time.time()-t3:.1f}s]")

        # --- MODULE 4: Cold-Atom Window Strictly Inside 1/(k_F a) <= -0.845 & 3D Duality ---
        t4 = time.time()
        print("\n[Module 4] Cold-Atom SF4-Nm Window Strictly Inside 1/(k_F a) <= -0.845 (T=0.12..0.20) & 3D Duality Check", flush=True)
        def bcs_xover(d):
            f_n = lambda x: 1.5 * x*x * (1.0 - (x*x - 1.0) / np.sqrt((x*x - 1.0)**2 + d*d))
            def f_n_tail(u):
                a = 1.0 - u*u; r = np.sqrt(a*a + (d*u*u)**2)
                return 1.5 * d*d / (r * (r + a))
            f_g = lambda x: (2.0 / np.pi) * (1.0 - x*x / np.sqrt((x*x - 1.0)**2 + d*d))
            def f_g_tail(u):
                a = 1.0 - u*u; r = np.sqrt(a*a + (d*u*u)**2)
                return (2.0 / np.pi) * (-2.0 + (1.0 + d*d) * u*u) / (r * (r + 1.0))
            n_rat = quad(f_n, 0.0, 1.0)[0] + quad(f_n, 1.0, 5.0)[0] + quad(f_n_tail, 0.0, 0.2)[0]
            ig = quad(f_g, 0.0, 1.0)[0] + quad(f_g, 1.0, 5.0)[0] + quad(f_g_tail, 0.0, 0.2)[0]
            kFr = n_rat ** (1.0 / 3.0)
            return ig / kFr, (n_rat ** (2.0 / 3.0)) / d

        ikfa_yy, _ = bcs_xover(0.20)
        dm_edge = brentq(lambda d: bcs_xover(d)[0] - (-0.845), 0.15, 0.35)
        assert -1.08 < ikfa_yy < -1.04 and 0.270 < dm_edge < 0.285
        print(f"  Yoshida-Yip benchmarks: D0/mu=0.20 => 1/(k_F a)={ikfa_yy:.4f} (published -1.0676); LO edge 1/(k_F a)=-0.845 => D0/mu={dm_edge:.4f}")

        c_H = 0.10
        helfrich_mc_pt = None
        for Tv in (0.12, 0.16, 0.18, 0.20):
            ct = curv_T[Tv]
            print(f"  --- T = {Tv:.2f} Delta_0 (kap_dw={ct['kap']:.5f}, kbar={ct['kbar']:+.5f}, gamma_G={ct['gamma_G']:.4f}, rho_bulk={ct['rho_bulk']:.4f}) ---")
            for ikfa_target in (-1.500, -1.0676, -0.900, -0.850):
                assert ikfa_target <= -0.845
                dm = brentq(lambda d: bcs_xover(d)[0] - ikfa_target, 0.05, 0.32)
                _, efd = bcs_xover(dm)
                pref = (2.0 / np.pi**2) * (efd**2)
                kap_T = ct["kap"] * pref / Tv
                kbar_T = abs(ct["kbar"]) * pref / Tv
                xi_top = np.exp(6.0 * np.pi * kbar_T / 5.0)
                xi_K = np.exp(4.0 * np.pi * kap_T / 3.0)
                dh_melt = 3.0 * c_H * (Tv**2) / (ct["kap"] * ct["m_dw"] * (pref**2) * (ct["xi_dw"] * xi_top)**2)
                dh_NI   = 3.0 * c_H * (Tv**2) / (ct["kap"] * ct["m_dw"] * (pref**2) * (ct["xi_dw"] * xi_K)**2)
                T4e_T   = 2.2 * (ct["rho_bulk"] / 4.0) * (pref / 6.0) / Tv
                assert xi_top < xi_K and dh_melt > dh_NI > 0.0
                if Tv == 0.12 or (Tv == 0.16 and ikfa_target <= -0.900) or (Tv == 0.18 and ikfa_target <= -1.0676):
                    assert T4e_T > 1.0
                if (Tv == 0.16 and ikfa_target == -0.850) or (Tv >= 0.18 and ikfa_target >= -0.900):
                    assert T4e_T < 1.0
                status = "SF4-Nm" if T4e_T > 1.0 else "T4e<T (depaired)"
                print(f"    1/kFa={ikfa_target:+.4f} (D0/mu={dm:.4f}, EF/D0={efd:.3f}): kap/T={kap_T:5.2f}, "
                      f"xi_top/xi={xi_top:9.2e}, xi_K/xi={xi_K:9.2e}, dh_melt/D0={dh_melt:.2e}, T4e/T={T4e_T:5.2f} [{status}]")
                if Tv == 0.16 and abs(ikfa_target - (-0.900)) < 1e-6:
                    L_top = xi_top * ct["xi_dw"]
                    K_H = ct["kap"] / L_top
                    Kq2_BH = (np.pi**2 / (6.0 * c_H)) * (kap_T ** 2)
                    Bt_H = K_H / Kq2_BH
                    rho_H = ct["rho_bulk"] / 6.0
                    helfrich_mc_pt = {"L_top": L_top, "K": K_H, "B_tilde": Bt_H, "rho_bar": rho_H, "Kq2_B": Kq2_BH}

        B_t, K1_t = 0.05, 0.20
        qp, qz = 0.3, 0.15
        Pi_T_lim = (qp**2) / B_t + (qz**2) / (K1_t * qp**2)
        Hd_radz = (K1_t * qp**2) / (qz**2 + (K1_t / B_t) * qp**4)
        assert abs(1.0 / Pi_T_lim - Hd_radz) < 1e-14
        print("  3D anisotropic Frank dual propagator Pi_T^-1 matches Radzihovsky Eq. (Hd) to < 1e-14.")
        print(f"  Dilute Helfrich MC point (T=0.16, 1/kFa=-0.90, L=xi_top={helfrich_mc_pt['L_top']:.2f}): "
              f"Kq2/B_H={helfrich_mc_pt['Kq2_B']:.2f}, rho_bar/Bt_H={helfrich_mc_pt['rho_bar']/helfrich_mc_pt['B_tilde']:.1f} [{time.time()-t4:.1f}s]")

        # --- MODULE 5: Microscopically Mapped 3D Lattice Monte Carlo ---
        t5 = time.time()
        print("\n[Module 5] Microscopically Mapped Nonperturbative 3D Monte Carlo (Models A, B & Exact Villain)", flush=True)
        # 5a. Exact Unit Tests
        rng_t = np.random.default_rng(123)
        pA_t = {"J_par": 0.4, "J_perp": 0.8, "J4_par": 1.2, "J4_perp": 1.1, "Jc_par": 0.2, "Jc_perp": 0.3, "K1": 0.7, "K2": 0.5, "K3": 0.6}
        pp, pm = rng_t.uniform(0, 2*np.pi, (4, 4, 4)), rng_t.uniform(0, 2*np.pi, (4, 4, 4))
        Ax_t, Ay_t = rng_t.normal(0, 0.5, (4, 4, 4)), rng_t.normal(0, 0.5, (4, 4, 4))
        E0_A = mcA_energy(pp, pm, Ax_t, Ay_t, pA_t)
        div = (Ax_t - np.roll(Ax_t, 1, 0)) + (Ay_t - np.roll(Ay_t, 1, 1))
        curl = (np.roll(Ay_t, -1, 0) - Ay_t) - (np.roll(Ax_t, -1, 1) - Ax_t)
        qc_t = pA_t["K1"] + pA_t["K2"] + pA_t["K3"]
        gAx = pA_t["K1"]*(div - np.roll(div, -1, 0)) + pA_t["K2"]*(curl - np.roll(curl, 1, 1)) + pA_t["K3"]*(2*Ax_t - np.roll(Ax_t, -1, 2) - np.roll(Ax_t, 1, 2))
        gAy = pA_t["K1"]*(div - np.roll(div, -1, 1)) + pA_t["K2"]*(np.roll(curl, 1, 0) - curl) + pA_t["K3"]*(2*Ay_t - np.roll(Ay_t, -1, 2) - np.roll(Ay_t, 1, 2))
        idx, dA = (1, 2, 3), 0.37
        dpx0, dmx0 = (np.roll(pp, -1, 0) - pp)[idx], (np.roll(pm, -1, 0) - pm)[idx]
        dE_pred_x = (qc_t*dA**2 + dA*gAx[idx]
                     - pA_t["J_perp"]*((np.cos(dpx0-(Ax_t[idx]+dA))+np.cos(dmx0+(Ax_t[idx]+dA)))-(np.cos(dpx0-Ax_t[idx])+np.cos(dmx0+Ax_t[idx])))
                     - pA_t["Jc_perp"]*(np.cos((dpx0-dmx0)-2*(Ax_t[idx]+dA)) - np.cos((dpx0-dmx0)-2*Ax_t[idx])))
        Ax_t2 = Ax_t.copy(); Ax_t2[idx] += dA
        assert abs(dE_pred_x - (mcA_energy(pp, pm, Ax_t2, Ay_t, pA_t) - E0_A)) < 1e-12
        dpy0, dmy0 = (np.roll(pp, -1, 1) - pp)[idx], (np.roll(pm, -1, 1) - pm)[idx]
        dE_pred_y = (qc_t*dA**2 + dA*gAy[idx]
                     - pA_t["J_perp"]*((np.cos(dpy0-(Ay_t[idx]+dA))+np.cos(dmy0+(Ay_t[idx]+dA)))-(np.cos(dpy0-Ay_t[idx])+np.cos(dmy0+Ay_t[idx])))
                     - pA_t["Jc_perp"]*(np.cos((dpy0-dmy0)-2*(Ay_t[idx]+dA)) - np.cos((dpy0-dmy0)-2*Ay_t[idx])))
        Ay_t2 = Ay_t.copy(); Ay_t2[idx] += dA
        assert abs(dE_pred_y - (mcA_energy(pp, pm, Ax_t, Ay_t2, pA_t) - E0_A)) < 1e-12
        # Overrelaxation Frank invariance check (zero J_perp, Jc_perp)
        pA_pureF = dict(pA_t, J_par=0.0, J_perp=0.0, J4_par=0.0, J4_perp=0.0, Jc_par=0.0, Jc_perp=0.0)
        even4, _ = _masks(4)
        Ax_or = Ax_t.copy(); Ax_or[even4] = Ax_t[even4] - gAx[even4] / qc_t
        assert abs(mcA_energy(pp, pm, Ax_or, Ay_t, pA_pureF) - mcA_energy(pp, pm, Ax_t, Ay_t, pA_pureF)) < 1e-12

        pB_t = {"J": 0.35, "J4": 1.0, "Jc": 0.25, "K_LL": 0.6, "q0": 0.5*np.pi}
        n_t = rng_t.normal(0, 1, (4, 4, 4, 3)); n_t /= np.linalg.norm(n_t, axis=-1, keepdims=True)
        E0_B = mcB_energy(pp, pm, n_t, pB_t)
        fl = rng_t.random((4, 4, 4)) < 0.5
        assert abs(mcB_energy(np.where(fl, pm, pp), np.where(fl, pp, pm), np.where(fl[..., None], -n_t, n_t), pB_t) - E0_B) < 1e-11
        # Model B local batch dE (phase + director) vs global mcB_energy with random s_ij = +-1
        ax_dirs_t = ((0, -1, 1.0), (0, 1, -1.0), (1, -1, 1.0), (1, 1, -1.0), (2, -1, 1.0), (2, 1, -1.0))
        ppi_t, pmi_t, ni_t = pp[even4].copy(), pm[even4].copy(), n_t[even4].copy()
        nh_t = len(ppi_t)
        ppn_t, pmn_t, nn_t = np.empty((6, nh_t)), np.empty((6, nh_t)), np.empty((6, nh_t, 3))
        pps_t, mps_t, p4n_t, pds_t = np.empty((6, nh_t)), np.empty((6, nh_t)), np.empty((6, nh_t)), np.empty((6, nh_t))
        for k, (ax, d, ss) in enumerate(ax_dirs_t):
            ppn_t[k], pmn_t[k], nn_t[k] = np.roll(pp, d, ax)[even4], np.roll(pm, d, ax)[even4], np.roll(n_t, d, ax)[even4]
            dot_t = np.sum(ni_t * nn_t[k], axis=-1); s_t = np.where(dot_t >= 0.0, 1.0, -1.0)
            sh_t = ss * pB_t["q0"] * (ni_t[:, ax] + s_t * nn_t[k][:, ax]) / np.sqrt(2.0 + 2.0 * np.abs(dot_t))
            pp_v, mp_v = np.where(s_t > 0.0, ppn_t[k], pmn_t[k]), np.where(s_t > 0.0, pmn_t[k], ppn_t[k])
            pps_t[k], mps_t[k], p4n_t[k], pds_t[k] = pp_v - sh_t, mp_v + sh_t, ppn_t[k] + pmn_t[k], (pp_v - mp_v) - 2.0 * sh_t
        ppi_t2, pmi_t2 = (ppi_t + rng_t.uniform(-1, 1, nh_t)) % (2*np.pi), (pmi_t + rng_t.uniform(-1, 1, nh_t)) % (2*np.pi)
        dE_Bp = np.sum(_mcB_phase_E_precomp(ppi_t2, pmi_t2, pps_t, mps_t, p4n_t, pds_t, pB_t["J"], pB_t["J4"], pB_t["Jc"])
                       - _mcB_phase_E_precomp(ppi_t, pmi_t, pps_t, mps_t, p4n_t, pds_t, pB_t["J"], pB_t["J4"], pB_t["Jc"]))
        pp_b2, pm_b2 = pp.copy(), pm.copy(); pp_b2[even4], pm_b2[even4] = ppi_t2, pmi_t2
        assert abs(dE_Bp - (mcB_energy(pp_b2, pm_b2, n_t, pB_t) - E0_B)) < 1e-12
        pn_t = ni_t + rng_t.normal(0, 0.5, ni_t.shape); pn_t /= np.linalg.norm(pn_t, axis=-1, keepdims=True)
        dE_Bd = np.sum(_mcB_dir_E_precomp(pn_t, ppi_t, pmi_t, ppn_t, pmn_t, nn_t, pB_t["J"], pB_t["Jc"], pB_t["K_LL"], pB_t["q0"])
                       - _mcB_dir_E_precomp(ni_t, ppi_t, pmi_t, ppn_t, pmn_t, nn_t, pB_t["J"], pB_t["Jc"], pB_t["K_LL"], pB_t["q0"]))
        n_b2 = n_t.copy(); n_b2[even4] = pn_t
        assert abs(dE_Bd - (mcB_energy(pp, pm, n_b2, pB_t) - E0_B)) < 1e-12

        # Villain Z_2 gauge invariance, Poisson/direct crossover continuity, derivatives, and LUT
        EV0 = mcB_villain_energy(pp, pm, n_t, 1.3, 15.58, 0.1037, 1.0)
        EV_fl = mcB_villain_energy(np.where(fl, pm, pp), np.where(fl, pp, pm), np.where(fl[..., None], -n_t, n_t), 1.3, 15.58, 0.1037, 1.0)
        assert abs(EV_fl - EV0) < 1e-11
        x_chk = np.linspace(-np.pi, np.pi, 32, endpoint=False)
        c_sd = 0.5 / np.pi
        lz_lo, d1_lo, d2_lo = _theta1d_exact_vec(x_chk, c_sd - 1e-13)
        lz_hi, d1_hi, d2_hi = _theta1d_exact_vec(x_chk, c_sd + 1e-13)
        assert np.max(np.abs(lz_lo - lz_hi)) < 1e-11 and np.max(np.abs(d1_lo - d1_hi)) < 1e-11 and np.max(np.abs(d2_lo - d2_hi)) < 1e-11
        dp_u, dm_u = np.array([0.31]), np.array([-0.47])
        Hv0, dHv, d2Hv = villain_link_E_exact(dp_u, dm_u, 1.3, 4.0, 0.01)
        eps = 1e-4
        Hvp, _, _ = villain_link_E_exact(dp_u + 0.5*eps, dm_u + 0.5*eps, 1.3, 4.0, 0.01)
        Hvm, _, _ = villain_link_E_exact(dp_u - 0.5*eps, dm_u - 0.5*eps, 1.3, 4.0, 0.01)
        assert abs((Hvp - Hvm)/(2*eps) - dHv) < 1e-9 and abs((Hvp - 2*Hv0 + Hvm)/eps**2 - d2Hv) < 1e-7
        lz_r_t, _, _, nr_t = _make_theta1d_lut(1.3 * 4.0)
        lz_b_t, _, _, nb_t = _make_theta1d_lut(1.3 * 0.01)
        x_u, y_u = 0.5*(dp_u+dm_u), 0.5*(dp_u-dm_u)
        le_u = _interp_lut(x_u, lz_r_t, nr_t) + _interp_lut(y_u, lz_b_t, nb_t)
        lo_u = _interp_lut(x_u - np.pi, lz_r_t, nr_t) + _interp_lut(y_u - np.pi, lz_b_t, nb_t)
        lm_u = np.maximum(le_u, lo_u)
        Hv_lut = -(lm_u + np.log(np.exp(le_u - lm_u) + np.exp(lo_u - lm_u))) / 1.3
        assert abs(Hv_lut - Hv0) < 1e-5
        print("  MC unit tests PASSED (Model A Ax/Ay/OR <1e-12; Model B phase/dir/Z2 <1e-11; Villain Z2/Poisson/d2H/LUT OK).")

        # Build ALL mapped parameter dictionaries strictly from verified equilibrium microscopic moduli
        m_lo = eq_moduli[0.6587]
        m_hi = eq_moduli[0.7150]
        pA_frank = map_micro_to_A(m_lo["rho_par"], m_lo["rho_perp"], m_lo["B_tilde"], m_lo["K"], K1_factor=1.0, scale_to_K2=1.0)
        pA_maxw  = map_micro_to_A(m_lo["rho_par"], m_lo["rho_perp"], m_lo["B_tilde"], m_lo["K"], K1_factor=0.0, scale_to_K2=1.0)
        pA_hi    = map_micro_to_A(m_hi["rho_par"], m_hi["rho_perp"], m_hi["B_tilde"], m_hi["K"], K1_factor=1.0, scale_to_K2=m_hi["rKB"])
        pB_low   = map_micro_to_B(m_lo["rho_bar"], m_lo["B_tilde"], m_lo["K"], scale_to_KLL=1.0)
        pB_dil   = map_micro_to_B(helfrich_mc_pt["rho_bar"], helfrich_mc_pt["B_tilde"], helfrich_mc_pt["K"], scale_to_KLL=1.0)
        scale_KLL_hi = (2.0 / 3.0) * (m_hi["K"] / m_hi["rho_bar"])
        pB_hi    = map_micro_to_B(m_hi["rho_bar"], m_hi["B_tilde"], m_hi["K"], scale_to_KLL=scale_KLL_hi)
        assert pA_hi["J4_perp"] == 0.0 and pA_hi["Jc_perp"] > 0.0
        assert abs(pB_hi["J"] - 1.0) < 1e-12 and pB_hi["J4"] == 0.0 and pB_hi["Jc"] > 0.0

        # Dispatch all independent MC jobs across worker pool (deterministic fixed seeds!)
        mc_jobs = []
        for L in (8, 12):
            for Tv in (0.35, 1.00, 8.00, 14.0):
                mc_jobs.append(("A", "A_frank", L, Tv, pA_frank, 200, 220, 1000 + L + int(10*Tv)))
                mc_jobs.append(("A", "A_maxw",  L, Tv, pA_maxw,  200, 220, 1200 + L + int(10*Tv)))
            for Tv in (0.80, 1.40, 1.55, 1.70, 2.00):
                mc_jobs.append(("A", "A_hi",    L, Tv, pA_hi,    200, 220, 1500 + L + int(100*Tv)))
            for Tv in (0.50, 0.80, 0.95, 1.25):
                mc_jobs.append(("B", "B_low",   L, Tv, pB_low,   220, 220, 2000 + L + int(100*Tv), False))
            for Tv in (0.15, 0.55, 0.85, 1.30, 10.0):
                mc_jobs.append(("B", "B_dil",   L, Tv, pB_dil,   220, 220, 2500 + L + int(10*Tv), False))
            for Tv in (1.05, 1.18, 1.26, 1.32):
                mc_jobs.append(("B", "B_hi",    L, Tv, pB_hi,    220, 220, 3000 + L + int(100*Tv), False))
            for Tv in (0.15, 0.80, 1.30, 14.0):
                mc_jobs.append(("V", "V_dil",   L, Tv, pB_dil["rho_a"], pB_dil["Bt_a"], pB_dil["K_LL"], 180, 180, 4000 + L + int(10*Tv)))
            for Tv in (1.35, 1.85, 2.25):
                mc_jobs.append(("V", "V_hi",    L, Tv, pB_hi["rho_a"],  pB_hi["Bt_a"],  pB_hi["K_LL"],  180, 180, 4500 + L + int(100*Tv)))
        mc_jobs.append(("B", "B_low_hot", 12, 0.80, pB_low, 280, 220, 2077, True))
        mc_jobs.append(("B", "B_dil_hot", 12, 0.85, pB_dil, 280, 220, 2777, True))

        mc_out = {}
        for key, L, Tv, res in pool.map(_worker_mc, mc_jobs):
            mc_out.setdefault(key, {}).setdefault(L, {})[Tv] = res

        # Print and assert Mapped Model A (with 10-block jackknife SEs!)
        for key, label, pA in [("A_frank", "Mapped Model A Low-h (h=0.6587) Physical Frank (K1=K2=K3=1.0)", pA_frank),
                               ("A_maxw",  "Mapped Model A Low-h (h=0.6587) Maxwell Control (K1=0.0)", pA_maxw)]:
            res_A = mc_out[key]
            print(f"  {label}: Jp={pA['J_par']:.4f}, Jt={pA['J_perp']:.4f}, J4p={pA['J4_par']:.3f}, J4t={pA['J4_perp']:.3f}")
            for Tv, ph in [(0.35, "LO    "), (1.00, "SF4-Nm"), (8.00, "SF4-Nm"), (14.0, "FL_N  ")]:
                r8, r12 = res_A[8][Tv], res_A[12][Tv]
                print(f"    T={Tv:5.2f} [{ph}]: Yth_z=({r8['Yth_z']:+.3f}±{r8['se_Yth_z']:.3f}, {r12['Yth_z']:+.3f}±{r12['se_Yth_z']:.3f}), "
                      f"L*Y4p=({8*r8['Y4_perp']:5.2f}±{8*r8['se_Y4_perp']:.2f}, {12*r12['Y4_perp']:6.2f}±{12*r12['se_Y4_perp']:.2f}), "
                      f"inv_K2=({r8['inv_K2']:.2f}±{r8['se_inv_K2']:.2f}, {r12['inv_K2']:.2f}±{r12['se_inv_K2']:.2f}), U4={r12['U4']:.4f}±{r12['se_U4']:.4f}")
            assert res_A[12][0.35]["Yth_z"] > 0.14 and res_A[12][0.35]["inv_K2"] < 0.85 * res_A[8][0.35]["inv_K2"]
            assert abs(res_A[12][1.00]["Yth_z"]) < 0.02 and res_A[12][1.00]["inv_K2"] > 1.30 * res_A[12][0.35]["inv_K2"]
            assert res_A[12][8.00]["inv_K2"] > 1.40 * res_A[12][0.35]["inv_K2"]
            assert 12 * res_A[12][1.00]["Y4_perp"] > 1.45 * (8 * res_A[8][1.00]["Y4_perp"]) and res_A[12][1.00]["U4"] > 0.66
            assert 12 * res_A[12][8.00]["Y4_perp"] > 1.35 * (8 * res_A[8][8.00]["Y4_perp"]) and res_A[12][8.00]["U4"] > 0.65
            assert res_A[12][14.0]["Y4_perp"] < 0.15 and res_A[12][14.0]["U4"] < 0.50

        res_A_hi = mc_out["A_hi"]
        print(f"  Mapped Model A High-h Control (h=0.715, SAME mapping): Jp={pA_hi['J_par']:.3f}, Jt={pA_hi['J_perp']:.3f}, J4p={pA_hi['J4_par']:.3f}, J4t={pA_hi['J4_perp']:.3f}, Jct={pA_hi['Jc_perp']:.3f}, K={pA_hi['K1']:.3f}")
        for Tv in (0.80, 1.40, 1.55, 1.70, 2.00):
            r8, r12 = res_A_hi[8][Tv], res_A_hi[12][Tv]
            print(f"    T={Tv:5.2f}: Yth_z=({r8['Yth_z']:+.3f}±{r8['se_Yth_z']:.3f}, {r12['Yth_z']:+.3f}±{r12['se_Yth_z']:.3f}), "
                  f"L*Y4p=({8*r8['Y4_perp']:5.2f}±{8*r8['se_Y4_perp']:.2f}, {12*r12['Y4_perp']:5.2f}±{12*r12['se_Y4_perp']:.2f}), "
                  f"inv_K2=({r8['inv_K2']:.2f}±{r8['se_inv_K2']:.2f}, {r12['inv_K2']:.2f}±{r12['se_inv_K2']:.2f}), U4={r12['U4']:.4f}±{r12['se_U4']:.4f}")
        assert res_A_hi[12][1.40]["Yth_z"] > 1.2 and res_A_hi[12][1.40]["U4"] > 0.65
        assert res_A_hi[12][1.70]["Y4_perp"] < 0.05 and res_A_hi[12][1.70]["U4"] < 0.55
        assert abs(res_A_hi[12][2.00]["Yth_z"]) < 0.20 and abs(res_A_hi[12][2.00]["Y4_perp"]) < 0.05 and res_A_hi[12][2.00]["U4"] < 0.45

        # Print and assert Mapped Model B (with 10-block jackknife SEs!)
        res_Blow = mc_out["B_low"]
        r12_low_hot = mc_out["B_low_hot"][12][0.80]
        print(f"  Mapped Model B Bare Low-h (h=0.6587): J={pB_low['J']:.4f}, J4={pB_low['J4']:.3f}, Jc={pB_low['Jc']:.4f}, K_LL={pB_low['K_LL']:.3f}")
        for Tv, ph in [(0.50, "LO    "), (0.80, "SF4-Nm"), (0.95, "SF4-Nm"), (1.25, "SF4-I ")]:
            r8, r12 = res_Blow[8][Tv], res_Blow[12][Tv]
            print(f"    T={Tv:.2f} [{ph}]: S_peak=({r8['S_peak']:.4f}±{r8['se_S_peak']:.4f}, {r12['S_peak']:.4f}±{r12['se_S_peak']:.4f}), "
                  f"S_nem=({r8['S_nem']:.3f}±{r8['se_S_nem']:.3f}, {r12['S_nem']:.3f}±{r12['se_S_nem']:.3f}), "
                  f"L*Y4=({8*r8['Y4']:.2f}±{8*r8['se_Y4']:.2f}, {12*r12['Y4']:.2f}±{12*r12['se_Y4']:.2f})")
        print(f"    Hot-start check T=0.80 L=12: S_peak={r12_low_hot['S_peak']:.4f}±{r12_low_hot['se_S_peak']:.4f}, "
              f"S_nem={r12_low_hot['S_nem']:.3f}±{r12_low_hot['se_S_nem']:.3f}, L*Y4={12*r12_low_hot['Y4']:.2f}±{12*r12_low_hot['se_Y4']:.2f} (matches cold start!)")
        assert res_Blow[12][0.50]["S_peak"] > 0.45 and res_Blow[12][0.50]["S_nem"] > 0.80
        assert res_Blow[12][0.80]["S_peak"] < 0.45 * res_Blow[8][0.80]["S_peak"] and res_Blow[12][0.80]["S_peak"] < 0.02
        assert res_Blow[12][0.80]["S_nem"] > 0.72 and 12 * res_Blow[12][0.80]["Y4"] > 1.45 * (8 * res_Blow[8][0.80]["Y4"])
        assert abs(r12_low_hot["S_nem"] - res_Blow[12][0.80]["S_nem"]) < 0.03 and abs(r12_low_hot["Y4"] - res_Blow[12][0.80]["Y4"]) < 0.05
        assert res_Blow[12][0.95]["S_peak"] < 0.45 * res_Blow[8][0.95]["S_peak"] and res_Blow[12][0.95]["S_nem"] > 0.62
        assert res_Blow[12][1.25]["S_nem"] < 0.65 * res_Blow[8][1.25]["S_nem"] and res_Blow[12][1.25]["Y4"] > 5.0

        res_Bdil = mc_out["B_dil"]
        r12_hot = mc_out["B_dil_hot"][12][0.85]
        print(f"  Mapped Model B Dilute Helfrich (T=0.16, 1/kFa=-0.90, L=xi_top): J={pB_dil['J']:.4f}, J4={pB_dil['J4']:.3f}, Jc={pB_dil['Jc']:.4f}, K_LL={pB_dil['K_LL']:.3f}")
        for Tv, ph in [(0.15, "LO    "), (0.55, "SF4-Nm"), (0.85, "SF4-Nm"), (1.30, "SF4-I "), (10.0, "FL_I  ")]:
            r8, r12 = res_Bdil[8][Tv], res_Bdil[12][Tv]
            print(f"    T={Tv:5.2f} [{ph}]: S_peak=({r8['S_peak']:.4f}±{r8['se_S_peak']:.4f}, {r12['S_peak']:.4f}±{r12['se_S_peak']:.4f}), "
                  f"S_nem=({r8['S_nem']:.3f}±{r8['se_S_nem']:.3f}, {r12['S_nem']:.3f}±{r12['se_S_nem']:.3f}), "
                  f"L*Y4=({8*r8['Y4']:.2f}±{8*r8['se_Y4']:.2f}, {12*r12['Y4']:.2f}±{12*r12['se_Y4']:.2f})")
        print(f"    Hot-start check T=0.85 L=12: S_peak={r12_hot['S_peak']:.4f}±{r12_hot['se_S_peak']:.4f}, "
              f"S_nem={r12_hot['S_nem']:.3f}±{r12_hot['se_S_nem']:.3f}, L*Y4={12*r12_hot['Y4']:.2f}±{12*r12_hot['se_Y4']:.2f} (matches cold start!)")
        assert res_Bdil[12][0.15]["S_peak"] > 0.50 and res_Bdil[12][0.15]["S_nem"] > 0.90
        assert res_Bdil[12][0.55]["S_peak"] < 0.45 * res_Bdil[8][0.55]["S_peak"] and res_Bdil[12][0.55]["S_peak"] < 0.015
        assert res_Bdil[12][0.85]["S_peak"] < 0.45 * res_Bdil[8][0.85]["S_peak"] and res_Bdil[12][0.85]["S_nem"] > 0.70
        assert abs(r12_hot["S_nem"] - res_Bdil[12][0.85]["S_nem"]) < 0.03 and abs(r12_hot["Y4"] - res_Bdil[12][0.85]["Y4"]) < 0.05
        assert res_Bdil[12][1.30]["S_nem"] < 0.65 * res_Bdil[8][1.30]["S_nem"] and 12 * res_Bdil[12][1.30]["Y4"] > 1.45 * (8 * res_Bdil[8][1.30]["Y4"])
        assert res_Bdil[12][10.0]["Y4"] < 0.15 and res_Bdil[12][10.0]["S_nem"] < 0.04

        res_Bhi = mc_out["B_hi"]
        print(f"  Mapped Model B High-h Control (h=0.715, SAME mapping => J4=0): J={pB_hi['J']:.4f}, J4={pB_hi['J4']:.4f}, Jc={pB_hi['Jc']:.4f}, K_LL={pB_hi['K_LL']:.4f}")
        for Tv, ph in [(1.05, "LO  "), (1.18, "crit"), (1.26, "iso "), (1.32, "FL_I")]:
            r8, r12 = res_Bhi[8][Tv], res_Bhi[12][Tv]
            print(f"    T={Tv:.2f} [{ph}]: S_peak=({r8['S_peak']:.4f}±{r8['se_S_peak']:.4f}, {r12['S_peak']:.4f}±{r12['se_S_peak']:.4f}), "
                  f"S_nem=({r8['S_nem']:.3f}±{r8['se_S_nem']:.3f}, {r12['S_nem']:.3f}±{r12['se_S_nem']:.3f}), "
                  f"Y4=({r8['Y4']:+.3f}±{r8['se_Y4']:.3f}, {r12['Y4']:+.3f}±{r12['se_Y4']:.3f})")
        assert res_Bhi[12][1.05]["S_peak"] > 0.55 and res_Bhi[12][1.05]["S_nem"] > 0.40 and res_Bhi[12][1.05]["Y4"] > 0.28
        assert res_Bhi[12][1.26]["S_nem"] < 0.07 and res_Bhi[12][1.32]["S_peak"] < 0.05 and res_Bhi[12][1.32]["S_nem"] < 0.05 and res_Bhi[12][1.32]["Y4"] < 0.05

        # Print and assert Exact Villain Model B Cross-Check (Poisson-exact for all c > 0!)
        res_Vdil = mc_out["V_dil"]
        print(f"  Exact Villain Model B (ZERO cosine J4!) Dilute Helfrich (rho_a={pB_dil['rho_a']:.2f}, Bt_a={pB_dil['Bt_a']:.4f}, K_LL=1.0):")
        for Tv, ph in [(0.15, "LO    "), (0.80, "SF4-Nm"), (1.30, "SF4-I "), (14.0, "FL_I  ")]:
            r8, r12 = res_Vdil[8][Tv], res_Vdil[12][Tv]
            print(f"    T={Tv:5.2f} [{ph}]: S_peak=({r8['S_peak']:.4f}±{r8['se_S_peak']:.4f}, {r12['S_peak']:.4f}±{r12['se_S_peak']:.4f}), "
                  f"S_nem=({r8['S_nem']:.3f}±{r8['se_S_nem']:.3f}, {r12['S_nem']:.3f}±{r12['se_S_nem']:.3f}), "
                  f"L*Y4=({8*r8['Y4']:.2f}±{8*r8['se_Y4']:.2f}, {12*r12['Y4']:.2f}±{12*r12['se_Y4']:.2f})")
        assert res_Vdil[12][0.15]["S_peak"] > 0.65 and res_Vdil[12][0.15]["S_nem"] > 0.92
        assert res_Vdil[12][0.80]["S_peak"] < 0.45 * res_Vdil[8][0.80]["S_peak"] and res_Vdil[12][0.80]["S_nem"] > 0.72
        assert 12 * res_Vdil[12][0.80]["Y4"] > 1.45 * (8 * res_Vdil[8][0.80]["Y4"])
        assert res_Vdil[12][1.30]["S_nem"] < 0.65 * res_Vdil[8][1.30]["S_nem"] and res_Vdil[12][1.30]["Y4"] > 3.5
        assert res_Vdil[12][14.0]["Y4"] < 0.15 and res_Vdil[12][14.0]["S_nem"] < 0.04

        res_Vhi = mc_out["V_hi"]
        print(f"  Exact Villain Model B (ZERO cosine J4!) High-h Control (rho_a={pB_hi['rho_a']:.3f}, Bt_a={pB_hi['Bt_a']:.3f}, K_LL={pB_hi['K_LL']:.4f}):")
        for Tv, ph in [(1.35, "LO  "), (1.85, "crit"), (2.25, "FL_I")]:
            r8, r12 = res_Vhi[8][Tv], res_Vhi[12][Tv]
            print(f"    T={Tv:.2f} [{ph}]: S_peak=({r8['S_peak']:.4f}±{r8['se_S_peak']:.4f}, {r12['S_peak']:.4f}±{r12['se_S_peak']:.4f}), "
                  f"S_nem=({r8['S_nem']:.3f}±{r8['se_S_nem']:.3f}, {r12['S_nem']:.3f}±{r12['se_S_nem']:.3f}), "
                  f"Y4=({r8['Y4']:+.3f}±{r8['se_Y4']:.3f}, {r12['Y4']:+.3f}±{r12['se_Y4']:.3f})")
        assert res_Vhi[12][1.35]["S_peak"] > 0.55 and res_Vhi[12][1.35]["S_nem"] > 0.42 and res_Vhi[12][1.35]["Y4"] > 0.45
        assert res_Vhi[12][1.85]["S_nem"] < 0.15
        assert res_Vhi[12][2.25]["S_peak"] < 0.05 and res_Vhi[12][2.25]["S_nem"] < 0.04 and abs(res_Vhi[12][2.25]["Y4"]) < 0.08

        print(f"  Module 5 OK [{time.time()-t5:.1f}s]")

    print(f"\n========================================================================")
    print(f"  ALL ASSERTIONS PASSED! Total elapsed: {time.time() - t0:.2f} s")
    print(f"========================================================================", flush=True)


if __name__ == "__main__":
    main()
