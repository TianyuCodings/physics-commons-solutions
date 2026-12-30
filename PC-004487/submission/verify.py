#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-4487:
  "Cooper pairing of degenerate ultracold fermions mediated by cavity photons
   or emergent crystal phonons in multimode cavities"

Requirements: Python 3, stdlib + numpy + scipy only, no network access, < 5 min.
Reproduces every quantitative claim, theorem, and diagnostic in SOLUTION.md from scratch
and asserts all key analytical identities and numerical bounds.
"""

import time
import numpy as np
from scipy import integrate, linalg, optimize

T_START = time.time()

# Physical constants (CODATA 2018)
HBAR = 1.054571817e-34
H_PLANCK = 6.62607015e-34
KB = 1.380649e-23
AMU = 1.66053906660e-27
C_LIGHT = 2.99792458e8
EPS0 = 8.8541878128e-12

SPECIES = {
    "6Li":  dict(m=6.015123 * AMU,  lam=670.977e-9, gamma=2 * np.pi * 5.872e6),
    "40K":  dict(m=39.963998 * AMU, lam=766.701e-9, gamma=2 * np.pi * 6.035e6),
    "87Rb": dict(m=86.909181 * AMU, lam=780.241e-9, gamma=2 * np.pi * 6.065e6),
}
for sp in SPECIES.values():
    sp["kr"] = 2.0 * np.pi / sp["lam"]
    sp["Er"] = HBAR**2 * sp["kr"]**2 / (2.0 * sp["m"])
    sp["wr"] = sp["Er"] / HBAR


# =============================================================================
# SHARED NUMERICAL KERNELS (MECHANISM 1)
# =============================================================================
def chi0_2d_matsubara(q, Omega):
    """
    Exact T=0 2D spin-1/2 Lindhard polarization Pi_0(q, i*Omega) / (-2*nu_0),
    dimensionless (units k_F = 1, E_F = 1 => v_F = 2, E_rec(q) = q^2).
    Equals 1 for all q <= 2 at Omega = 0, and vanishes as (q^2 + Omega^2/q^2)^{-1} at large Omega.
    """
    q = np.asarray(q, dtype=float)
    q_safe = np.where(q > 1e-12, q, 1.0)
    if Omega == 0.0:
        res = np.where(q <= 2.0, 1.0, 1.0 - np.sqrt(np.maximum(1.0 - 4.0 / q_safe**2, 0.0)))
        return np.where(q > 1e-12, res, 1.0)
    a = 0.5 * q_safe
    b = Omega / (2.0 * q_safe)
    z = (a + 1j * b)**2 - 1.0
    sr = np.sqrt(z)
    re_sr = np.where(np.real(sr) >= 0.0, np.real(sr), -np.real(sr))
    res = 1.0 - (2.0 / q_safe) * re_sr
    return np.where(q > 1e-12, res, 0.0)


def im_chi0_2d_real(q, w):
    """Exact T=0 Im[-Pi_0^R(q, w)] / (2*nu_0) for w > 0 (units k_F = 1, E_F = 1)."""
    xm = w / (2.0 * q) - 0.5 * q
    xp = w / (2.0 * q) + 0.5 * q
    return (np.sqrt(max(1.0 - xm * xm, 0.0)) - np.sqrt(max(1.0 - xp * xp, 0.0))) / q


def re_chi0_2d_real(q, w):
    """Exact T=0 Re[-Pi_0^R(q, w)] / (2*nu_0) (units k_F = 1, E_F = 1)."""
    xm = w / (2.0 * q) - 0.5 * q
    xp = w / (2.0 * q) + 0.5 * q
    f = lambda x: 0.0 if abs(x) <= 1.0 else np.sign(x) * np.sqrt(x * x - 1.0)
    return 1.0 + (f(xm) - f(xp)) / q


def d2_block_project(M, sx, sy):
    """
    Exact D_2 symmetry-block projection of an (N_theta x N_theta) Fermi-surface matrix
    onto the first quadrant (Nq = N_theta // 4), with parity sx (x -> -x) and sy (y -> -y):
      A1 (+1,+1): spin-singlet s / d_{x^2-y^2}
      B1 (-1,+1): spin-triplet p_x
      A2 (+1,-1): spin-triplet p_y
      B2 (-1,-1): spin-singlet d_{xy}
    """
    N = M.shape[0]
    Nq = N // 4
    j = np.arange(Nq)
    j1 = j
    j2 = (N // 2 - 1) - j
    j3 = N // 2 + j
    j4 = (N - 1) - j
    Q1 = M[:Nq, :]
    return Q1[:, j1] + sx * Q1[:, j2] + (sx * sy) * Q1[:, j3] + sy * Q1[:, j4]


def eliashberg_channels(T, Qp, zeta, lam0, sign=-1, kap_r=0.0075, dC_r=250.0,
                        include_rpa=True, include_noise=True, N_theta=32, N_mats=24,
                        bw_cutoff=1.0, channels=None):
    """
    Exact Anderson-invariant D_2-block linearized Keldysh-Eliashberg eigenvalue solver
    for a 2D Fermi gas in a double-pumped near-confocal multimode cavity.
    Moves the positive semi-definite dissipative noise graph Laplacian L_lap to the LHS
    so that isotropic s-wave pairing is strictly invariant under classical noise (Anderson's theorem)
    at all temperatures T, and chi_pair(T) / chi_pair^{(0)}(T) = (1 - rho_max)^{-1}.
    """
    if channels is None:
        channels = [("A1", +1, +1), ("B1", -1, +1), ("A2", +1, -1), ("B2", -1, -1)]
    Nq = N_theta // 4
    thetas = (np.arange(N_theta) + 0.5) * (2.0 * np.pi / N_theta)
    kx, ky = np.cos(thetas), np.sin(thetas)
    qx = kx[:, None] - kx[None, :]
    qy = ky[:, None] - ky[None, :]
    qmag = np.sqrt(qx**2 + qy**2)

    d2_at_Qp = 1.0 + 4.0 * Qp**2 / zeta**2
    K_norm = 0.5 * (1.0 + d2_at_Qp * (1.0 + kap_r**2) / (d2_at_Qp**2 + kap_r**2))
    d1 = 1.0 + ((qx - Qp)**2 + qy**2) / zeta**2
    d2 = 1.0 + ((qx + Qp)**2 + qy**2) / zeta**2

    V_mats = []
    for m in range(2 * N_mats + 1):
        om_r = (2.0 * np.pi * m * T) / dC_r
        p1 = d1 * (1.0 + kap_r**2) / ((om_r + kap_r)**2 + d1**2)
        p2 = d2 * (1.0 + kap_r**2) / ((om_r + kap_r)**2 + d2**2)
        Kq_om = 0.5 * (p1 + p2) / K_norm
        nuV_bare = sign * 0.5 * lam0 * Kq_om
        if include_rpa:
            chi_r = chi0_2d_matsubara(qmag, 2.0 * np.pi * m * T)
            denom = 1.0 + 2.0 * nuV_bare * chi_r
            if np.any(denom <= 1e-9):
                return {"unstable_cdw": True}
            Vm = nuV_bare / denom
        else:
            Vm = nuV_bare
        V_mats.append(Vm)

    Gamma_LD = 2.0 * qmag * np.sqrt(np.maximum(1.0 - 0.25 * qmag**2, 0.0))
    d_eff = np.minimum(d1, d2)
    lam_q_bare = lam0 * 0.5 * (1.0 / d1 + 1.0 / d2) / K_norm
    if include_noise and kap_r > 0.0:
        dT_raw = (kap_r / (2.0 * np.maximum(lam_q_bare, 1e-12) * d_eff)) * Gamma_LD
        dT_cap = kap_r / d_eff
        dT_pol = np.minimum(dT_raw, dT_cap)
    else:
        dT_pol = np.zeros_like(qmag)

    omegas = (2 * np.arange(N_mats) + 1) * np.pi * T
    atan_w = 2.0 * np.arctan(bw_cutoff / omegas)
    wt = np.sqrt(atan_w / omegas)

    Z_coh_q1 = np.ones((Nq, N_mats))
    for n in range(N_mats):
        acc = np.zeros(Nq)
        for np_idx in range(N_mats):
            dm, sp = abs(n - np_idx), n + np_idx + 1
            acc += (atan_w[np_idx] / np.pi) * np.mean(
                np.abs(V_mats[dm][:Nq, :]) - np.abs(V_mats[sp][:Nq, :]), axis=1
            )
        Z_coh_q1[:, n] = 1.0 + (np.pi * T / omegas[n]) * acc

    noise_full = np.abs(V_mats[0]) * dT_pol / N_theta
    noise_diag_q1 = np.sum(noise_full[:Nq, :], axis=1)

    out = {"unstable_cdw": False, "Z_coh_max": float(np.max(Z_coh_q1[:, 0]))}
    for cname, sx, sy in channels:
        noise_blk = d2_block_project(noise_full, sx, sy)
        L_lap = np.diag(noise_diag_q1) - noise_blk
        V_blk = [d2_block_project(Vm, sx, sy) for Vm in V_mats]

        C_inv_list = []
        for n in range(N_mats):
            Ln = np.diag(Z_coh_q1[:, n]) + (atan_w[n] / omegas[n]) * L_lap
            C = linalg.cholesky(Ln, lower=True)
            C_inv_list.append(linalg.solve_triangular(C, np.eye(Nq), lower=True))

        dim = Nq * N_mats
        R_sym = np.zeros((dim, dim))
        for n in range(N_mats):
            r0 = n * Nq
            Ci = C_inv_list[n]
            for np_idx in range(n, N_mats):
                c0 = np_idx * Nq
                dm, sp = abs(n - np_idx), n + np_idx + 1
                K_blk = (T * wt[n] * wt[np_idx] / N_theta) * (-V_blk[dm] - V_blk[sp])
                blk = Ci @ K_blk @ C_inv_list[np_idx].T
                R_sym[r0:r0 + Nq, c0:c0 + Nq] = blk
                if np_idx != n:
                    R_sym[c0:c0 + Nq, r0:r0 + Nq] = blk.T

        out[cname] = float(linalg.eigvalsh(R_sym)[-1])
    out["rho_max"] = max(out[c[0]] for c in channels)
    out["dom_ch"] = max((c[0] for c in channels), key=lambda k: out[k])
    return out


def find_Tc(Qp, zeta, lam0, sign=-1, kap_r=0.0075, dC_r=250.0,
            include_rpa=True, include_noise=True, N_theta=32, N_mats=24,
            bw_cutoff=1.0, T_min=1e-3):
    r_lo = eliashberg_channels(T_min, Qp, zeta, lam0, sign, kap_r, dC_r,
                               include_rpa, include_noise, N_theta, N_mats, bw_cutoff)
    if r_lo.get("unstable_cdw"):
        return None, r_lo
    if r_lo["rho_max"] < 1.0:
        return 0.0, r_lo
    T_hi = max(0.2, 2.0 * T_min)
    while T_hi < 2.0:
        r_hi = eliashberg_channels(T_hi, Qp, zeta, lam0, sign, kap_r, dC_r,
                                   include_rpa, include_noise, N_theta, N_mats, bw_cutoff)
        if r_hi.get("unstable_cdw") or r_hi["rho_max"] < 1.0:
            break
        T_hi *= 2.0
    Tc = float(np.exp(optimize.brentq(
        lambda lT: eliashberg_channels(np.exp(lT), Qp, zeta, lam0, sign, kap_r, dC_r,
                                       include_rpa, include_noise, N_theta, N_mats, bw_cutoff)["rho_max"] - 1.0,
        np.log(T_min), np.log(T_hi), xtol=1e-3,
    )))
    r_tc = eliashberg_channels(Tc, Qp, zeta, lam0, sign, kap_r, dC_r,
                               include_rpa, include_noise, N_theta, N_mats, bw_cutoff)
    return Tc, r_tc


def eliashberg_full_matrix_rho(T, Qp, zeta, lam0, sign=-1, kap_r=0.0075, dC_r=250.0,
                               N_theta=24, N_mats=16, bw_cutoff=1.0):
    """Unprojected full (N_theta*N_mats) eigenvalue solver for exact D_2 equivalence check."""
    thetas = (np.arange(N_theta) + 0.5) * (2.0 * np.pi / N_theta)
    kx, ky = np.cos(thetas), np.sin(thetas)
    qx, qy = kx[:, None] - kx[None, :], ky[:, None] - ky[None, :]
    qmag = np.sqrt(qx**2 + qy**2)

    d2_at_Qp = 1.0 + 4.0 * Qp**2 / zeta**2
    K_norm = 0.5 * (1.0 + d2_at_Qp * (1.0 + kap_r**2) / (d2_at_Qp**2 + kap_r**2))
    d1 = 1.0 + ((qx - Qp)**2 + qy**2) / zeta**2
    d2 = 1.0 + ((qx + Qp)**2 + qy**2) / zeta**2

    V_mats = []
    for m in range(2 * N_mats + 1):
        om_r = (2.0 * np.pi * m * T) / dC_r
        Kq = 0.5 * (d1 * (1.0 + kap_r**2) / ((om_r + kap_r)**2 + d1**2)
                    + d2 * (1.0 + kap_r**2) / ((om_r + kap_r)**2 + d2**2)) / K_norm
        nuV = sign * 0.5 * lam0 * Kq
        V_mats.append(nuV / (1.0 + 2.0 * nuV * chi0_2d_matsubara(qmag, 2.0 * np.pi * m * T)))

    Gamma_LD = 2.0 * qmag * np.sqrt(np.maximum(1.0 - 0.25 * qmag**2, 0.0))
    d_eff = np.minimum(d1, d2)
    lam_q = lam0 * 0.5 * (1.0 / d1 + 1.0 / d2) / K_norm
    dT_pol = np.minimum((kap_r / (2.0 * np.maximum(lam_q, 1e-12) * d_eff)) * Gamma_LD,
                        kap_r / d_eff) if kap_r > 0.0 else np.zeros_like(qmag)

    omegas = (2 * np.arange(N_mats) + 1) * np.pi * T
    atan_w = 2.0 * np.arctan(bw_cutoff / omegas)
    wt = np.sqrt(atan_w / omegas)

    Z_coh = np.ones((N_theta, N_mats))
    for n in range(N_mats):
        acc = np.zeros(N_theta)
        for np_idx in range(N_mats):
            dm, sp = abs(n - np_idx), n + np_idx + 1
            acc += (atan_w[np_idx] / np.pi) * np.mean(np.abs(V_mats[dm]) - np.abs(V_mats[sp]), axis=1)
        Z_coh[:, n] = 1.0 + (np.pi * T / omegas[n]) * acc

    noise_full = np.abs(V_mats[0]) * dT_pol / N_theta
    L_lap = np.diag(np.sum(noise_full, axis=1)) - noise_full

    C_inv = []
    for n in range(N_mats):
        Ln = np.diag(Z_coh[:, n]) + (atan_w[n] / omegas[n]) * L_lap
        C = linalg.cholesky(Ln, lower=True)
        C_inv.append(linalg.solve_triangular(C, np.eye(N_theta), lower=True))

    dim = N_theta * N_mats
    R_sym = np.zeros((dim, dim))
    for n in range(N_mats):
        r0 = n * N_theta
        for np_idx in range(n, N_mats):
            c0 = np_idx * N_theta
            dm, sp = abs(n - np_idx), n + np_idx + 1
            K_blk = (T * wt[n] * wt[np_idx] / N_theta) * (-V_mats[dm] - V_mats[sp])
            blk = C_inv[n] @ K_blk @ C_inv[np_idx].T
            R_sym[r0:r0 + N_theta, c0:c0 + N_theta] = blk
            if np_idx != n:
                R_sym[c0:c0 + N_theta, r0:r0 + N_theta] = blk.T
    return float(linalg.eigvalsh(R_sym)[-1])


def solve_nonlinear_eliashberg(T, Qp, zeta, lam0, kap_r=0.0075, dC_r=250.0,
                               N_theta=32, N_mats=24, bw_cutoff=1.0,
                               anderson_cutoff=True, max_iter=1000, tol=1e-10):
    """
    Self-consistent nonlinear Matsubara-angle Eliashberg equations in the A1 (singlet) channel.
    When anderson_cutoff=True, uses the bare-frequency Matsubara cutoff 2*atan(bw/omega_n),
    matching the linearized Anderson-invariant Eliashberg equation identically as Delta -> 0+.
    When anderson_cutoff=False, uses 2*atan(bw/sqrt(w_tilde^2 + phi^2)) to quantify the
    small finite-bandwidth band-edge broadening shift.
    """
    Nq = N_theta // 4
    thetas = (np.arange(N_theta) + 0.5) * (2.0 * np.pi / N_theta)
    kx, ky = np.cos(thetas), np.sin(thetas)
    qx, qy = kx[:, None] - kx[None, :], ky[:, None] - ky[None, :]
    qmag = np.sqrt(qx**2 + qy**2)

    d2_at_Qp = 1.0 + 4.0 * Qp**2 / zeta**2
    K_norm = 0.5 * (1.0 + d2_at_Qp * (1.0 + kap_r**2) / (d2_at_Qp**2 + kap_r**2))
    d1 = 1.0 + ((qx - Qp)**2 + qy**2) / zeta**2
    d2 = 1.0 + ((qx + Qp)**2 + qy**2) / zeta**2

    V_A1, Vabs_A1 = [], []
    V0_full = None
    for m in range(2 * N_mats + 1):
        om_r = (2.0 * np.pi * m * T) / dC_r
        Kq = 0.5 * (d1 * (1.0 + kap_r**2) / ((om_r + kap_r)**2 + d1**2)
                    + d2 * (1.0 + kap_r**2) / ((om_r + kap_r)**2 + d2**2)) / K_norm
        nuV = -0.5 * lam0 * Kq
        Vm = nuV / (1.0 + 2.0 * nuV * chi0_2d_matsubara(qmag, 2.0 * np.pi * m * T))
        if m == 0:
            V0_full = Vm
        V_A1.append(d2_block_project(Vm, +1, +1) / N_theta)
        Vabs_A1.append(d2_block_project(np.abs(Vm), +1, +1) / N_theta)

    Gamma_LD = 2.0 * qmag * np.sqrt(np.maximum(1.0 - 0.25 * qmag**2, 0.0))
    d_eff = np.minimum(d1, d2)
    lam_q = lam0 * 0.5 * (1.0 / d1 + 1.0 / d2) / K_norm
    dT_pol = np.minimum((kap_r / (2.0 * np.maximum(lam_q, 1e-12) * d_eff)) * Gamma_LD,
                        kap_r / d_eff) if kap_r > 0.0 else np.zeros_like(qmag)
    M_noise_A1 = d2_block_project(np.abs(V0_full) * dT_pol, +1, +1) / N_theta

    omegas = (2 * np.arange(N_mats) + 1) * np.pi * T
    atan_bare = 2.0 * np.arctan(bw_cutoff / omegas)[None, :]
    w_t = np.tile(omegas[None, :], (Nq, 1))
    phi = np.full((Nq, N_mats), 0.08 if lam0 > 0 else 0.0)

    n_idx = np.arange(N_mats)
    V_arr = np.array(V_A1)
    Va_arr = np.array(Vabs_A1)
    K_phi = -V_arr[np.abs(n_idx[:, None] - n_idx[None, :])] - V_arr[n_idx[:, None] + n_idx[None, :] + 1]
    K_w = Va_arr[np.abs(n_idx[:, None] - n_idx[None, :])] - Va_arr[n_idx[:, None] + n_idx[None, :] + 1]

    diff = 0.0
    for it in range(max_iter):
        R = np.sqrt(w_t**2 + phi**2)
        atan_fac = atan_bare if anderson_cutoff else 2.0 * np.arctan(bw_cutoff / R)
        gw = (w_t / R) * atan_fac
        gp = (phi / R) * atan_fac
        wn = omegas[None, :] + T * np.einsum("mnij,jn->im", K_w, gw) + M_noise_A1 @ gw
        pn = T * np.einsum("mnij,jn->im", K_phi, gp) + M_noise_A1 @ gp
        diff = max(float(np.max(np.abs(wn - w_t))), float(np.max(np.abs(pn - phi))))
        w_t = 0.7 * wn + 0.3 * w_t
        phi = 0.7 * pn + 0.3 * phi
        if diff < tol:
            break

    Z = w_t / omegas[None, :]
    Delta = phi / Z
    D0 = Delta[:, 0]
    R = np.sqrt(w_t**2 + phi**2)
    atan_fac = atan_bare if anderson_cutoff else 2.0 * np.arctan(bw_cutoff / R)
    # Dimensionless anomalous pair amplitude (1/N) sum_k <c_{-k,down} c_{k,up}>
    F_anom = float(T * np.sum(np.mean((phi / R) * atan_fac, axis=0)))
    # Off-diagonal pair condensate fraction n_pair / n_2D = (1/n_2D) int d^2k/(2pi)^2 |<c_{-k} c_k>|^2
    xi_grid = np.linspace(-bw_cutoff, bw_cutoff, 401)
    dxi = xi_grid[1] - xi_grid[0]
    denom_xi = w_t[:, :, None]**2 + phi[:, :, None]**2 + xi_grid[None, None, :]**2
    F_k = 2.0 * T * np.sum(phi[:, :, None] / denom_xi, axis=1)
    n_pair_frac = float(0.5 * np.mean(np.sum(F_k**2, axis=1) * dxi))
    return dict(
        D0_max=float(np.max(D0)), D0_rms=float(np.sqrt(np.mean(D0**2))),
        D0_min=float(np.min(D0)), Z0_avg=float(np.mean(Z[:, 0])),
        F_anom=F_anom, n_pair_frac=n_pair_frac, res=diff, iters=it + 1,
    )


def calc_prethermal_Mcoh(Qp_r, zeta_r, lam0, Tc_r, F_finesse, NA_mirror, kF_over_kr,
                         T0_r=0.03, alpha_sp=0.5, gap_ratio=1.764):
    """
    Exact AM-GM optimized prethermal heating vs pairing audit for a single 2D Fermi layer
    in a double-pumped near-confocal cavity (running-wave balanced pumps).
    """
    K_norm = 0.5 * (1.0 + 1.0 / (1.0 + 4.0 * Qp_r**2 / zeta_r**2))
    u_max = NA_mirror / (zeta_r * kF_over_kr)
    if u_max < 1.0 - 1e-12 or Tc_r <= T0_r:
        return None
    s2 = u_max**2

    def rates(x):
        a = 1.0 / x
        I0 = (1.0 / a) * (np.arctan((1.0 + s2) / a) - np.arctan(1.0 / a))
        I1 = 0.5 * np.log(((1.0 + s2)**2 + a**2) / (1.0 + a**2)) - I0
        I_heat = (Qp_r**2) * I0 + (zeta_r**2) * I1
        G_cav = (lam0 / (2.0 * K_norm)) * (1.0 + 1.0 / x**2) * (1.0 / x) * (zeta_r**2) * I_heat
        R_gam = ((2.0 * np.pi / 3.0) * lam0 / (K_norm * F_finesse * kF_over_kr**2)) * (x + 1.0 / x)
        G_sp = alpha_sp * R_gam
        return G_cav, G_sp

    res = optimize.minimize_scalar(lambda lx: sum(rates(np.exp(lx))),
                                   bounds=(np.log(1.5), np.log(1e7)), method="bounded")
    x_opt = float(np.exp(res.x))
    G_cav, G_sp = rates(x_opt)
    G_tot = G_cav + G_sp
    Delta_u = (np.pi**2 / 6.0) * (Tc_r**2 - T0_r**2)
    tau_heat = Delta_u / G_tot
    tau_pair = 1.0 / (gap_ratio * Tc_r)
    return dict(M_coh=tau_heat / tau_pair, x_opt=x_opt, G_cav=G_cav, G_sp=G_sp,
                G_tot=G_tot, tau_heat=tau_heat, tau_pair=tau_pair, u_max=u_max)


# =============================================================================
# SECTION 1: EXPERIMENTAL BENCHMARK VERIFICATION (GUO ET AL. 2021 & 6Li)
# =============================================================================
print("=" * 95)
print("SECTION 1: EXPERIMENTAL BENCHMARK PARAMETERS (GUO ET AL. 2104.13922 & 6Li)")
print("=" * 95)

rb = SPECIES["87Rb"]
li = SPECIES["6Li"]
k40 = SPECIES["40K"]

L_lev = 1.0e-2
w0_lev = 35.0e-6
F_lev = 5.5e4
Vm_lev = (np.pi / 4.0) * w0_lev**2 * L_lev
w_opt_rb = 2.0 * np.pi * C_LIGHT / rb["lam"]
d2_rb = rb["gamma"] * 3.0 * np.pi * EPS0 * HBAR * C_LIGHT**3 / w_opt_rb**3
E0_lev = np.sqrt(HBAR * w_opt_rb / (2.0 * EPS0 * Vm_lev))
g0_lev = np.sqrt(d2_rb) * E0_lev / HBAR
kappa_lev = np.pi * C_LIGHT / (2.0 * L_lev * F_lev)
C_lev = 2.0 * g0_lev**2 / (kappa_lev * rb["gamma"])
C_geom = 24.0 * F_lev / (np.pi * (rb["kr"] * w0_lev)**2)

assert abs(C_lev - C_geom) / C_lev < 1e-12
assert abs(g0_lev / (2 * np.pi * 1e6) - 1.47) < 0.02
assert abs(kappa_lev / (2 * np.pi * 1e3) - 137.0) < 1.5
assert abs(li["Er"] / H_PLANCK / 1e3 - 73.67) < 0.1

# Guo et al. phonon dispersion benchmark (xi = 5 um, eta^2/eta_th^2 = 1.25, Delta_C = -2pi*50 MHz):
# Eq. (S25): omega_0 = omega_r * [1 + a_1(Q) - a_0(Q)], where a_n(Q) are Mathieu eigenvalues
# of -d^2 u / dphi^2 + 2 Q cos(2 phi) u = a_n u (pump lattice depth V_p = 4 Q E_r).
# Evaluate exact Mathieu eigenvalues at Q = 1.5 (V_p = 6 E_r, typical Guo et al. deep pump lattice):
Q_pump = 1.5
m_idx = np.arange(-8, 9, dtype=float)
H_mathieu = np.diag(m_idx**2)
H_mathieu[np.abs(m_idx[:, None] - m_idx[None, :]) == 2] = Q_pump
ev_mathieu = linalg.eigvalsh(H_mathieu)
a1_minus_a0 = float(ev_mathieu[1] - ev_mathieu[0])
xi_lev = 5.0e-6
zeta_lev = 1.0 / xi_lev
DeltaC_lev = -2.0 * np.pi * 50.0e6
eta_ratio2 = 1.25
omega0_rb = rb["wr"] * (1.0 + a1_minus_a0)
EI_rb = omega0_rb * eta_ratio2
M0_rb = 0.5 * omega0_rb * (1.0 + eta_ratio2)
vs_rb = np.sqrt(M0_rb * (HBAR / (2.0 * rb["m"]) + EI_rb / zeta_lev**2))
wD_rb = np.sqrt(M0_rb * EI_rb) / (2.0 * np.pi)
Gamma0_rb = 2.0 * EI_rb * M0_rb * kappa_lev / DeltaC_lev**2
q_diff_rb = Gamma0_rb / (2.0 * vs_rb)

print(f"  Stanford confocal cavity (87Rb): g0/2pi={g0_lev/(2*np.pi*1e6):.3f} MHz (exp: 1.47), "
      f"kappa/2pi={kappa_lev/(2*np.pi*1e3):.2f} kHz (exp: 137), C={C_lev:.3f} (exp: 5)")
print(f"  Exact cooperativity identity C = 24*F/(pi*(k_r*w_0)^2): diff = {abs(C_lev - C_geom):.2e}")
print(f"  6Li recoil energy E_R/h = {li['Er']/H_PLANCK/1e3:.2f} kHz; 40K E_R/h = {k40['Er']/H_PLANCK/1e3:.2f} kHz")
print(f"  Guo 2021 crystal phonon: zeta/k_r={zeta_lev/rb['kr']:.4f}, v_s={vs_rb*100:.2f} cm/s (exp: 16 cm/s), "
      f"w_D/2pi={wD_rb/1e3:.2f} kHz, Gamma_0/2pi={Gamma0_rb/(2*np.pi):.4f} Hz, q_diff/k_r={q_diff_rb/rb['kr']:.2e}")
assert 14.0 < vs_rb * 100.0 < 18.0


# =============================================================================
# SECTION 2: 2D LINDHARD, EXACT RPA f-SUM RULE, AND BLUE-DETUNED RPA CEILING
# =============================================================================
print("\n" + "=" * 95)
print("SECTION 2: 2D LINDHARD BENCHMARK, EXACT RPA f-SUM RULE & BLUE-DETUNED NO-GO CEILING")
print("=" * 95)

# Verify closed-form 2D Matsubara Lindhard vs direct 2D integration:
max_lind_err = 0.0
for q_t, om_t in [(0.5, 0.2), (1.2, 0.5), (2.5, 0.3)]:
    val_an = float(chi0_2d_matsubara(q_t, om_t))
    def integrand_th(th):
        # int_0^1 k dk [2 * (q^2 + 2 k q cos th) / ((q^2 + 2 k q cos th)^2 + om^2)]
        # Wait: exact Pi_0 = 2 int_{k<1} d^2k/(2pi)^2 * 2(E_{k+q}-E_k) / ((E_{k+q}-E_k)^2 + om^2)
        # Divided by 2 nu_0 = 1/(2pi) => (2/pi) int_0^1 k dk int_0^pi dth * 2*de / (de^2 + om^2)
        return integrate.quad(
            lambda k: k * 2.0 * (q_t**2 + 2.0 * k * q_t * np.cos(th))
            / ((q_t**2 + 2.0 * k * q_t * np.cos(th))**2 + om_t**2),
            0.0, 1.0, epsabs=1e-7, epsrel=1e-7,
        )[0]
    val_num, _ = integrate.quad(integrand_th, 0.0, np.pi, epsabs=1e-6, epsrel=1e-6)
    val_num *= 2.0 / np.pi
    max_lind_err = max(max_lind_err, abs(val_an - val_num))
print(f"  2D Matsubara Lindhard analytic vs direct 2D quadrature max error: {max_lind_err:.2e}")
assert max_lind_err < 5e-5

# Verify exact RPA f-sum rule:
max_fsum_err = 0.0
for q_t in [0.3, 0.8, 1.2, 2.0, 3.0]:
    w_max = q_t**2 + 2.0 * q_t + 1e-6
    lam_q = 0.90 if q_t <= 2.0 else 0.30
    val_bare, _ = integrate.quad(lambda w: (w / np.pi) * im_chi0_2d_real(q_t, w),
                                 0.0, w_max, points=[abs(q_t**2 - 2.0 * q_t)], limit=200)
    def im_rpa(w):
        ch = re_chi0_2d_real(q_t, w) + 1j * im_chi0_2d_real(q_t, w)
        return np.imag(ch / (1.0 - lam_q * ch))
    val_rpa, _ = integrate.quad(lambda w: (w / np.pi) * im_rpa(w),
                                0.0, w_max, points=[abs(q_t**2 - 2.0 * q_t)], limit=200)
    err = max(abs(val_bare / q_t**2 - 1.0), abs(val_rpa / q_t**2 - 1.0))
    max_fsum_err = max(max_fsum_err, err)
print(f"  Exact bare & RPA (lam_q=0.90) f-sum rule max error across q/k_F in [0.3, 3.0]: {max_fsum_err:.2e}")
assert max_fsum_err < 1e-5

# Verify blue-detuned (repulsive, Delta_C > 0) universal RPA ceiling & Anderson violation:
th_rep = np.linspace(0, 2 * np.pi, 128, endpoint=False)
qx_rep = np.cos(th_rep)[:, None] - np.cos(th_rep)[None, :]
qy_rep = np.sin(th_rep)[:, None] - np.sin(th_rep)[None, :]
max_rep_static = 0.0
for Qp_r, z_r in [(1.5, 0.30), (1.8, 0.20), (1.95, 0.15), (2.0, 0.10)]:
    Kn = 0.5 * (1.0 + 1.0 / (1.0 + 4.0 * Qp_r**2 / z_r**2))
    Kq = 0.5 * (1.0 / (1.0 + ((qx_rep - Qp_r)**2 + qy_rep**2) / z_r**2)
                + 1.0 / (1.0 + ((qx_rep + Qp_r)**2 + qy_rep**2) / z_r**2)) / Kn
    for l0_r in [2.0, 5.0, 10.0, 20.0, 50.0, 200.0, 1e4]:
        nuV_rpa = (0.5 * l0_r * Kq) / (1.0 + l0_r * Kq)  # since chi0(q <= 2, 0) == 1 identically!
        assert np.max(nuV_rpa) < 0.5
        lam_p = float(linalg.eigvalsh(-nuV_rpa / len(th_rep))[-1])
        max_rep_static = max(max_rep_static, lam_p)

rep_k0 = eliashberg_channels(1e-3, 1.95, 0.15, 20.0, +1, 0.0, 250.0, True, False, N_theta=32, N_mats=24)
rep_k1 = eliashberg_channels(1e-3, 1.95, 0.15, 20.0, +1, 0.0075, 250.0, True, True, N_theta=32, N_mats=24)
rep_k2 = eliashberg_channels(1e-3, 1.95, 0.15, 20.0, +1, 0.05, 100.0, True, True, N_theta=32, N_mats=24)
rep_drop_pct = 100.0 * (1.0 - rep_k2["rho_max"] / rep_k0["rho_max"])
print(f"  Blue-detuned universal RPA ceiling: static lam_RPA^rep <= {max_rep_static:.4f} (< 0.07)")
print(f"  Blue-detuned Eliashberg (T=1e-3 TF, Qp=1.95, z=0.15, l0=20, dom={rep_k0['dom_ch']}): "
      f"rho(k=0)={rep_k0['rho_max']:.4f}, rho(k/D=.0075)={rep_k1['rho_max']:.4f}, "
      f"rho(k/D=.05)={rep_k2['rho_max']:.4f} (Anderson violation: -{rep_drop_pct:.1f}%)")
assert 0.05 < max_rep_static < 0.07
assert rep_k0["rho_max"] < 0.40
assert rep_k0["dom_ch"] == "B1"
assert rep_drop_pct > 8.0


# =============================================================================
# SECTION 3: EXACT T=0 2D CDW LANDAU QUARTIC COEFFICIENT u4_tilde(Qp/k_F)
# =============================================================================
print("\n" + "=" * 95)
print("SECTION 3: EXACT T=0 2D CDW GRAND POTENTIAL & QUARTIC LANDAU COEFFICIENT u4_tilde(Qp/k_F)")
print("=" * 95)

def cdw_grand_potential_2d(phi, Qp, N_G=6, N_kx=2000):
    """Exact T=0 grand potential Omega(phi)/(nu_0 E_F^2) for 2D Fermi gas in 2*phi*cos(Qp*x)."""
    G = np.arange(-N_G, N_G + 1, dtype=float) * Qp
    M = len(G)
    cos_m = np.zeros((M, M))
    cos_m[np.abs(np.arange(-N_G, N_G + 1)[:, None] - np.arange(-N_G, N_G + 1)[None, :]) == 1] = 0.5
    kx = (np.arange(N_kx) + 0.5) * (0.5 * Qp / N_kx)
    dkx = 0.5 * Qp / N_kx
    H = np.zeros((N_kx, M, M))
    H[:, :, :] = 2.0 * phi * cos_m[None, :, :]
    idx = np.arange(M)
    H[:, idx, idx] += (kx[:, None] + G[None, :])**2
    ev = np.linalg.eigvalsh(H)
    occ = np.maximum(1.0 - ev, 0.0)
    return -(16.0 / (3.0 * np.pi)) * dkx * float(np.sum(occ**1.5))

print(f"  {'Qp/k_F':>6s} | {'u4_tilde':>10s} | {'CDW Regime':>20s} | {'Global min at lam0=0.95?':>25s}")
print("  " + "-" * 70)
u4_results = {}
for Qp_c in [0.5, 0.8, 1.0, 1.2, 1.5, 1.8]:
    om0 = cdw_grand_potential_2d(0.0, Qp_c)
    p_val = 0.03
    u4_t = (cdw_grand_potential_2d(p_val, Qp_c) - om0 + 2.0 * p_val**2) * 4.0 / (p_val**4)
    u4_results[Qp_c] = u4_t
    f_vals = [cdw_grand_potential_2d(ph, Qp_c) - om0 + (2.0 / 0.95) * ph**2 for ph in [0.05, 0.15, 0.30, 0.50]]
    stable = min(f_vals) > 0.0
    if Qp_c < 0.99:
        reg_str = "marginal (2Qp<2kF)"
    elif abs(Qp_c - 1.0) < 0.05:
        reg_str = "2Qp=2kF crossover"
    else:
        reg_str = "2nd-order (u4 > 0)"
    print(f"  {Qp_c:6.2f} | {u4_t:10.4f} | {reg_str:>20s} | {'YES (phi=0 global min)' if stable else 'NO':>25s}")
    assert stable
assert abs(u4_results[0.5]) < 0.02
assert u4_results[1.2] > 2.0
assert u4_results[1.5] > 1.0


# =============================================================================
# SECTION 4: MECHANISM 1 - EQUIVALENCE, CONVERGENCE & KELDYSH-ELIASHBERG SCAN
# =============================================================================
print("\n" + "=" * 95)
print("SECTION 4: MECHANISM 1 - FULL VS D2 EQUIVALENCE, CONVERGENCE & PHASE DIAGRAM")
print("=" * 95)

rho_full = eliashberg_full_matrix_rho(0.05, 1.2, 1.0, 0.90, -1, 0.0075, 250.0, N_theta=24, N_mats=16)
rho_d2 = eliashberg_channels(0.05, 1.2, 1.0, 0.90, -1, 0.0075, 250.0, True, True, N_theta=24, N_mats=16)["rho_max"]
print(f"  Full-matrix vs D2-block equivalence: |rho_full - rho_D2| = {abs(rho_full - rho_d2):.2e}")
assert abs(rho_full - rho_d2) < 1e-13

# Convergence check:
tc_conv = []
for Nt, Nm in [(24, 16), (32, 24), (48, 32)]:
    tc_v, _ = find_Tc(1.2, 1.0, 0.90, -1, 0.0075, 250.0, True, True, N_theta=Nt, N_mats=Nm)
    tc_conv.append((Nt, Nm, tc_v))
    print(f"  Grid convergence (Qp=1.2, zeta=1.0, lam0=0.90): (N_theta={Nt:2d}, N_mats={Nm:2d}) -> T_c/T_F = {tc_v:.5f}")
assert abs(tc_conv[2][2] - tc_conv[1][2]) / tc_conv[2][2] < 0.01

# Full 2D k-space static BCS benchmark (confirming bw_cutoff = 1.0 E_F is conservative):
def full_2d_kspace_bw_eff(Qp, zeta, lam0, N_xi=64, N_th=24):
    x1, w1 = np.polynomial.legendre.leggauss(N_xi // 2)
    xi_lo, wt_lo = 0.5 * (x1 - 1.0), 0.5 * w1
    x2, w2 = np.polynomial.legendre.leggauss(N_xi // 2)
    t, wt_t = 0.5 * (x2 + 1.0), 0.5 * w2
    xi_hi, wt_hi = 15.0 * t**2, 30.0 * t * wt_t
    xi = np.concatenate([xi_lo, xi_hi])
    wxi = np.concatenate([wt_lo, wt_hi])
    kr = np.sqrt(1.0 + xi)
    th = (np.arange(N_th) + 0.5) * (2.0 * np.pi / N_th)
    kx, ky = np.outer(kr, np.cos(th)).ravel(), np.outer(kr, np.sin(th)).ravel()
    xi_all, wt_all = np.repeat(xi, N_th), np.repeat(wxi, N_th) / N_th
    qx, qy = kx[:, None] - kx[None, :], ky[:, None] - ky[None, :]
    Kn = 0.5 * (1.0 + 1.0 / (1.0 + 4.0 * Qp**2 / zeta**2))
    M0 = 0.25 * lam0 * (1.0 / (1.0 + ((qx - Qp)**2 + qy**2) / zeta**2)
                        + 1.0 / (1.0 + ((qx + Qp)**2 + qy**2) / zeta**2)) / Kn
    def rho(T):
        sw = np.sqrt(wt_all * np.tanh(xi_all / (2.0 * T)) / (2.0 * xi_all))
        return float(linalg.eigvalsh((sw[:, None] * M0) * sw[None, :])[-1])
    Tc_full = float(np.exp(optimize.brentq(lambda lT: rho(np.exp(lT)) - 1.0, np.log(1e-4), np.log(1.0))))
    qxf = np.cos(th)[:, None] - np.cos(th)[None, :]
    qyf = np.sin(th)[:, None] - np.sin(th)[None, :]
    Kqf = 0.5 * (1.0 / (1.0 + ((qxf - Qp)**2 + qyf**2) / zeta**2)
                 + 1.0 / (1.0 + ((qxf + Qp)**2 + qyf**2) / zeta**2)) / Kn
    lam_fs = float(linalg.eigvalsh(0.5 * lam0 * Kqf / N_th)[-1])
    return Tc_full, lam_fs, Tc_full * np.exp(1.0 / lam_fs) / 1.1339

Tc_2dk, lam_fs_2dk, bw_eff_2dk = full_2d_kspace_bw_eff(1.2, 1.0, 0.90)
print(f"  Full 2D k-space static BCS (Qp=1.2, z=1.0, l0=0.90, xi in [-1,15]): "
      f"Tc/TF={Tc_2dk:.5f}, lam_FS={lam_fs_2dk:.4f} -> bw_eff/E_F={bw_eff_2dk:.3f} (> 1.0 conservative!)")
assert bw_eff_2dk > 1.5

# Red-detuned Keldysh-Eliashberg representative operating points (N_theta=32, N_mats=24):
print(f"\n  {'Qp':>4s} {'zeta':>5s} {'lam0':>5s} {'k/Dc':>6s} | {'Tc(k=0)':>8s} {'Tc(k>0)':>8s} | "
      f"{'A1(.03)':>7s} {'B1(.03)':>7s} {'A2(.03)':>7s} {'B2(.03)':>7s} | {'chi/chi0(.05)':>13s} | {'Dom':>3s}")
print("  " + "-" * 102)
scan_pts = [
    (0.5, 0.05, 0.99, 0.0075, 250.0),  # Current Stanford confocal range
    (0.5, 0.45, 0.90, 0.0075, 250.0),
    (0.5, 0.65, 0.90, 0.0075, 250.0),
    (0.5, 1.00, 0.90, 0.0075, 250.0),
    (0.8, 1.00, 0.90, 0.0075, 250.0),
    (1.2, 1.00, 0.90, 0.0075, 250.0),
    (1.2, 1.00, 0.90, 0.0500, 100.0),
    (1.2, 1.50, 0.90, 0.0075, 250.0),
    (1.2, 1.50, 0.95, 0.0075, 250.0),
    (1.2, 2.00, 0.95, 0.0075, 250.0),
    (0.0, 1.50, 0.90, 0.0075, 250.0),
]
tc_table = {}
for Qp, z, l0, kr, dC in scan_pts:
    tc0, _ = find_Tc(Qp, z, l0, -1, 0.0, dC, True, False, N_theta=32, N_mats=24)
    tck, _ = find_Tc(Qp, z, l0, -1, kr, dC, True, True, N_theta=32, N_mats=24)
    r03 = eliashberg_channels(0.03, Qp, z, l0, -1, kr, dC, True, True, N_theta=32, N_mats=24)
    r05 = eliashberg_channels(0.05, Qp, z, l0, -1, kr, dC, True, True, N_theta=32, N_mats=24)
    chi_e = 1.0 / (1.0 - r05["rho_max"]) if r05["rho_max"] < 1.0 else np.inf
    tc_table[(Qp, z, l0, kr)] = (tc0, tck, r03, r05)
    t0_s = f"{tc0:.5f}" if tc0 > 0 else "<0.001"
    tk_s = f"{tck:.5f}" if tck > 0 else "<0.001"
    chi_s = f"{chi_e:.2f}x" if np.isfinite(chi_e) else "DIV (SF)"
    print(f"  {Qp:4.1f} {z:5.2f} {l0:5.2f} {kr:6.4f} | {t0_s:>8s} {tk_s:>8s} | "
          f"{r03['A1']:7.4f} {r03['B1']:7.4f} {r03['A2']:7.4f} {r03['B2']:7.4f} | {chi_s:>13s} | {r03['dom_ch']:>3s}")

# Assert key Mechanism 1 phase-diagram & Anderson-protection claims:
assert tc_table[(0.5, 0.05, 0.99, 0.0075)][1] == 0.0  # Current confocal range: Tc < 1e-3 TF
tc0_bench, tck_bench, r03_0075, _ = tc_table[(1.2, 1.00, 0.90, 0.0075)]
tc0_05, tck_05, r03_05, _ = tc_table[(1.2, 1.00, 0.90, 0.0500)]
r03_k0 = eliashberg_channels(0.03, 1.2, 1.00, 0.90, -1, 0.0, 250.0, True, False, N_theta=32, N_mats=24)
a1_shift_pct = 100.0 * abs(tck_05 - tc0_05) / tc0_05
b1_drop_pct = 100.0 * (1.0 - r03_05["B1"] / r03_k0["B1"])
b2_drop_pct = 100.0 * (1.0 - r03_05["B2"] / r03_k0["B2"])
print(f"  Anderson protection check at (Qp=1.2, z=1.0, l0=0.90, k/Dc=0.05): "
      f"A1 |dTc/Tc|={a1_shift_pct:.2f}% (<0.5%), B1 drop={b1_drop_pct:.1f}%, B2 drop={b2_drop_pct:.1f}%")
assert 0.068 < tck_bench < 0.075
assert a1_shift_pct < 0.5
assert b1_drop_pct > 7.0 and b2_drop_pct > 7.0


# =============================================================================
# SECTION 5: MECHANISM 1 - NONLINEAR GAP, PAIR COHERENCE & eta=0 CONTROL
# =============================================================================
print("\n" + "=" * 95)
print("SECTION 5: MECHANISM 1 - NONLINEAR SELF-CONSISTENT GAP & PAIR COHERENCE VS eta=0 CONTROL")
print("=" * 95)
print(f"  Benchmark (Qp=1.2, zeta=1.0, lam0=0.90, Tc/TF={tck_bench:.5f}):")
print(f"  {'T/TF':>6s} | {'Case':>12s} | {'D0_max/EF':>9s} {'D0_rms/EF':>9s} {'D0_min/EF':>9s} | "
      f"{'Z0':>6s} | {'F_anom':>8s} {'n_pair/n':>9s}")
print("  " + "-" * 86)

nl_bench = {}
for T_v in [0.065, 0.050, 0.030, 0.015]:
    # Keep Matsubara frequency ceiling omega_max >= 5.0 E_F constant across all T:
    nm_T = max(24, int(np.ceil(5.0 / (2.0 * np.pi * T_v))))
    for label, l0_v, kr_v in [("k/Dc=0", 0.90, 0.0), ("k/Dc=0.0075", 0.90, 0.0075), ("k/Dc=0.05", 0.90, 0.05)]:
        o = solve_nonlinear_eliashberg(T_v, 1.2, 1.0, l0_v, kap_r=kr_v, dC_r=250.0,
                                       N_theta=32, N_mats=nm_T, bw_cutoff=1.0, anderson_cutoff=True)
        nl_bench[(T_v, label)] = o
        print(f"  {T_v:6.3f} | {label:>12s} | {o['D0_max']:9.5f} {o['D0_rms']:9.5f} {o['D0_min']:9.5f} | "
              f"{o['Z0_avg']:6.3f} | {o['F_anom']:8.5f} {o['n_pair_frac']:9.5f}")
nm_03 = max(24, int(np.ceil(5.0 / (2.0 * np.pi * 0.030))))
o_ctrl = solve_nonlinear_eliashberg(0.030, 1.2, 1.0, 0.0, kap_r=0.0, dC_r=250.0,
                                    N_theta=32, N_mats=nm_03, bw_cutoff=1.0, anderson_cutoff=True)
o_fbw = solve_nonlinear_eliashberg(0.030, 1.2, 1.0, 0.90, kap_r=0.0075, dC_r=250.0,
                                   N_theta=32, N_mats=nm_03, bw_cutoff=1.0, anderson_cutoff=False)
print(f"  {0.030:6.3f} | {'CTRL(eta=0)':>12s} | {o_ctrl['D0_max']:9.5f} {o_ctrl['D0_rms']:9.5f} {o_ctrl['D0_min']:9.5f} | "
      f"{o_ctrl['Z0_avg']:6.3f} | {o_ctrl['F_anom']:8.5f} {o_ctrl['n_pair_frac']:9.5f}")
print(f"  {0.030:6.3f} | {'FinBW(0075)':>12s} | {o_fbw['D0_max']:9.5f} {o_fbw['D0_rms']:9.5f} {o_fbw['D0_min']:9.5f} | "
      f"{o_fbw['Z0_avg']:6.3f} | {o_fbw['F_anom']:8.5f} {o_fbw['n_pair_frac']:9.5f}")

gap_ratio_sc = 2.0 * nl_bench[(0.015, "k/Dc=0.0075")]["D0_rms"] / tck_bench
nl_anderson_pct = 100.0 * abs(nl_bench[(0.030, "k/Dc=0.05")]["D0_rms"] - nl_bench[(0.030, "k/Dc=0")]["D0_rms"]) / nl_bench[(0.030, "k/Dc=0")]["D0_rms"]
print(f"  Strong-coupling ratio 2*Delta_rms(0.015)/T_c = {gap_ratio_sc:.3f} (weak BCS: 3.528); "
      f"nonlinear Anderson shift at k/Dc=0.05: {nl_anderson_pct:.2f}%")
assert o_ctrl["D0_rms"] == 0.0 and o_ctrl["n_pair_frac"] == 0.0 and abs(o_ctrl["Z0_avg"] - 1.0) < 1e-12
assert nl_bench[(0.015, "k/Dc=0.0075")]["D0_rms"] > nl_bench[(0.030, "k/Dc=0.0075")]["D0_rms"] > nl_bench[(0.050, "k/Dc=0.0075")]["D0_rms"] > nl_bench[(0.065, "k/Dc=0.0075")]["D0_rms"] > 0.05
assert nl_bench[(0.030, "k/Dc=0.0075")]["n_pair_frac"] > 0.03
assert nl_anderson_pct < 0.5


# =============================================================================
# SECTION 6: MECHANISM 1 - STEADY-STATE NO-GO & PRETHERMAL FINESSE-APERTURE BOUND
# =============================================================================
print("\n" + "=" * 95)
print("SECTION 6: MECHANISM 1 - STEADY-STATE NO-GO (Tc < Teff^cav) & PRETHERMAL F*NA^2 BOUND")
print("=" * 95)

print("  6A. Good-cavity retarded regime (lam0=0.99, Qp=1.2, zeta=1.0): T_c vs T_eff^cav = (Dc^2+k^2)/(4|Dc|)")
max_tc_teff = 0.0
for dC_r in [0.005, 0.02, 0.10, 0.50, 1.0]:
    for kr in [0.05, 0.50]:
        Teff_cav = 0.25 * dC_r * (1.0 + kr**2)
        tc_ret, _ = find_Tc(1.2, 1.0, 0.99, -1, kr, dC_r, True, True, N_theta=32, N_mats=24, T_min=1e-4)
        ratio = tc_ret / Teff_cav
        max_tc_teff = max(max_tc_teff, ratio)
        print(f"      |Dc|/EF={dC_r:5.3f}, k/|Dc|={kr:4.2f}: Tc/TF={tc_ret:.5f}, Teff/TF={Teff_cav:.5f}, Tc/Teff={ratio:.4f}")
print(f"  Universal steady-state bound verified: max(T_c / T_eff^cav) = {max_tc_teff:.4f} < 0.45 (< 1!)")
assert max_tc_teff < 0.45

print("\n  6B. Prethermal coherence figure of merit M_coh = tau_heat / tau_pair & critical F*NA^2 threshold:")
print(f"  {'Qp':>4s} {'zeta':>5s} {'lam0':>5s} | {'Tc/TF':>7s} | {'M(Lev,u1.5)':>11s} {'M(5e5,.5,u1.5)':>14s} "
      f"{'M(2e6,.6,u1.5)':>14s} | {'F*NA^2(u=1.5)':>13s} {'F*NA^2(u=1.0)':>13s}")
print("  " + "-" * 96)
best_FNA2_15 = np.inf
best_FNA2_10 = np.inf
max_M_lev = 0.0
for Qp, z, l0 in [(1.2, 1.00, 0.90), (1.2, 1.50, 0.90), (1.2, 1.50, 0.95), (1.2, 2.00, 0.95), (0.0, 1.50, 0.90)]:
    Tc_v = tc_table[(Qp, z, l0, 0.0075)][1]
    def eval_M(F_val, NA_val, u_min):
        kFr = min(NA_val / (z * u_min), 1.0 / Qp if Qp > 0 else 10.0)
        o = calc_prethermal_Mcoh(Qp, z, l0, Tc_v, F_val, NA_val, kFr, T0_r=0.03, alpha_sp=0.5)
        return o["M_coh"] if o else 0.0
    m_lev = eval_M(5.5e4, 0.25, 1.5)
    m_5e5 = eval_M(5.0e5, 0.50, 1.5)
    m_2e6 = eval_M(2.0e6, 0.60, 1.5)
    m_1e6_u10 = eval_M(1.0e6, 0.50, 1.0)
    FNA2_15 = (5.0e5 * 0.50**2) / (m_5e5**2) if m_5e5 > 0 else np.inf
    FNA2_10 = (1.0e6 * 0.50**2) / (m_1e6_u10**2) if m_1e6_u10 > 0 else np.inf
    best_FNA2_15 = min(best_FNA2_15, FNA2_15)
    best_FNA2_10 = min(best_FNA2_10, FNA2_10)
    max_M_lev = max(max_M_lev, m_lev)
    print(f"  {Qp:4.1f} {z:5.2f} {l0:5.2f} | {Tc_v:7.4f} | {m_lev:11.4f} {m_5e5:14.4f} {m_2e6:14.4f} | "
          f"{FNA2_15:13.2e} {FNA2_10:13.2e}")
print(f"  Sharp threshold: F*NA^2 >= {best_FNA2_10:.2e} (u_max=1.0) to {best_FNA2_15:.2e} (u_max=1.5); "
      f"Stanford confocal F*NA^2 = {5.5e4*0.25**2:.2e} -> M_coh <= {max_M_lev:.4f}")
assert max_M_lev < 0.06
assert 2.5e5 < best_FNA2_10 < 4.5e5
assert 1.0e6 < best_FNA2_15 < 1.8e6


# =============================================================================
# SECTION 7: MECHANISM 2 - EXACT PROOFS OF THEOREM 1 & THEOREM 2
# =============================================================================
print("\n" + "=" * 95)
print("SECTION 7: MECHANISM 2 - EXACT VERIFICATION OF THEOREM 1 (WARD) & THEOREM 2 (T*M_z)")
print("=" * 95)

def build_checkerboard_bloch(kx, kz, Vp, Vdw, Nmax=4):
    """2D (x,z) Bloch Hamiltonian H = (kx+Gx)^2 + (kz+Gz)^2 + Vp cos^2(x) + 2 Vdw cos(x) cos(z) (k_r=1, E_R=1)."""
    g = np.arange(-Nmax, Nmax + 1, dtype=float)
    Gx, Gz = np.meshgrid(g, g, indexing="ij")
    Gx, Gz = Gx.ravel(), Gz.ravel()
    M = len(Gx)
    dGx, dGz = Gx[:, None] - Gx[None, :], Gz[:, None] - Gz[None, :]
    H = np.diag((kx + Gx)**2 + (kz + Gz)**2 + 0.5 * Vp)
    H[(np.abs(dGx) == 2) & (dGz == 0)] += 0.25 * Vp
    H[(np.abs(dGx) == 1) & (np.abs(dGz) == 1)] += 0.5 * Vdw
    Vth = np.zeros((M, M), dtype=complex)
    Vth[(np.abs(dGx) == 1) & (dGz == +1)] = +0.5j * Vdw
    Vth[(np.abs(dGx) == 1) & (dGz == -1)] = -0.5j * Vdw
    return H, Vth, Gx, Gz

# 7A. Theorem 1: exact Ward identity (intraband + interband) & on-shell degenerate interband Adler zero
Vp_t, Vdw_t, qx_t = 3.0, 1.5, 0.05
H0, Vth, Gx, Gz = build_checkerboard_bloch(0.5, 0.3, Vp_t, Vdw_t, Nmax=4)
ev0, U0 = linalg.eigh(H0)
H1, _, _, _ = build_checkerboard_bloch(0.5 + qx_t, 0.3, Vp_t, Vdw_t, Nmax=4)
ev1, U1 = linalg.eigh(H1)
px_vec, pz_vec = 0.5 + Gx, 0.3 + Gz

err_intra, err_inter = 0.0, 0.0
for m in range(5):
    for n in range(5):
        g_dir = np.vdot(U1[:, m], Vth @ U0[:, n])
        pz_mn = np.vdot(U1[:, m], pz_vec * U0[:, n])
        pxpz_mn = np.vdot(U1[:, m], (2.0 * qx_t * px_vec + qx_t**2) * pz_vec * U0[:, n])
        g_ward = 1j * ((ev0[n] - ev1[m]) * pz_mn + pxpz_mn)
        if m == n:
            err_intra = max(err_intra, abs(g_dir - g_ward))
        else:
            err_inter = max(err_inter, abs(g_dir - g_ward))

# Exact shear-strain slope d g_{nn} / d(i q_x) == T_xz = 2 * Cov(p_x, p_z) (in E_R units):
dq = 1e-6
Hp, _, _, _ = build_checkerboard_bloch(0.5 + dq, 0.3, Vp_t, Vdw_t, Nmax=4)
Hm, _, _, _ = build_checkerboard_bloch(0.5 - dq, 0.3, Vp_t, Vdw_t, Nmax=4)
_, Up = linalg.eigh(Hp)
_, Um = linalg.eigh(Hm)
# Fix gauge of Up[:,0], Um[:,0] relative to U0[:,0]:
u0 = U0[:, 0]
up = Up[:, 0] * np.exp(-1j * np.angle(np.vdot(u0, Up[:, 0])))
um = Um[:, 0] * np.exp(-1j * np.angle(np.vdot(u0, Um[:, 0])))
slope_num = (np.vdot(up, Vth @ u0) - np.vdot(um, Vth @ u0)) / (2j * dq)
prob0 = np.abs(u0)**2
T_xz_cov = 2.0 * (np.sum(prob0 * px_vec * pz_vec) - np.sum(prob0 * px_vec) * np.sum(prob0 * pz_vec))
slope_err = abs(slope_num - T_xz_cov)

# On-shell degenerate interband Adler zero at (0.5, 0.5):
Hd, Vthd, _, _ = build_checkerboard_bloch(0.5, 0.5, Vp_t, Vdw_t, Nmax=4)
evd, Ud = linalg.eigh(Hd)
g_deg = abs(np.vdot(Ud[:, 0], Vthd @ Ud[:, 1]))

# Separable 1D stripe crystal V(z) = 2*Vdw*cos(z) exact decoupling (all q_x):
g1d = np.arange(-6, 7, dtype=float)
H_1d = np.diag((0.3 + g1d)**2)
H_1d[np.abs(g1d[:, None] - g1d[None, :]) == 1] = Vdw_t
Vth_1d = np.zeros_like(H_1d, dtype=complex)
Vth_1d[(g1d[:, None] - g1d[None, :]) == +1] = +1j * Vdw_t
Vth_1d[(g1d[:, None] - g1d[None, :]) == -1] = -1j * Vdw_t
_, U_1d = linalg.eigh(H_1d)
max_1d_g = max(abs(np.vdot(U_1d[:, n], Vth_1d @ U_1d[:, n])) for n in range(4))

# 7B. Theorem 2: Exact antiunitary A = T*M_z reflection-scattering selection rule (qx = -2*kx)
max_refl = 0.0
for kx_r, kz_r in [(0.15, 0.20), (0.28, 0.35), (0.41, 0.12)]:
    H_p, Vth_r, _, _ = build_checkerboard_bloch(+kx_r, kz_r, Vp_t, Vdw_t, Nmax=4)
    H_m, _, _, _ = build_checkerboard_bloch(-kx_r, kz_r, Vp_t, Vdw_t, Nmax=4)
    _, U_p = linalg.eigh(H_p)
    _, U_m = linalg.eigh(H_m)
    for b in range(4):
        max_refl = max(max_refl, abs(np.vdot(U_m[:, b], Vth_r @ U_p[:, b])))

print(f"  Theorem 1 Ward identity error: intraband = {err_intra:.2e}, interband = {err_inter:.2e}")
print(f"  Theorem 1 shear-strain slope |dg/d(iq_x) - T_xz| = {slope_err:.2e} (T_xz = {T_xz_cov:.5f} E_R)")
print(f"  Theorem 1 degenerate interband on-shell Adler zero (|dE|={abs(evd[1]-evd[0]):.1e}): |g_01(0)| = {g_deg:.2e}")
print(f"  Theorem 1 separable 1D stripe exact decoupling: max |g_nn^1D| = {max_1d_g:.2e}")
print(f"  Theorem 2 antiunitary T*M_z reflection selection rule (qx=-2*kx): max |g_refl| = {max_refl:.2e}")
assert err_intra < 1e-13 and err_inter < 1e-13
assert slope_err < 1e-6
assert g_deg < 1e-14
assert max_1d_g < 1e-14
assert max_refl < 1e-14


# =============================================================================
# SECTION 8: MECHANISM 2 - 3D BLOCH PAIRING COUPLING, LOOPHOLES & RIGID CONTROL
# =============================================================================
print("\n" + "=" * 95)
print("SECTION 8: MECHANISM 2 - QUANTITATIVE NO-GO BOUNDS & RIGID-LATTICE CONTROL (theta = 0)")
print("=" * 95)

# Compute max shear-strain deformation potential |T_xz| / E_R directly from 2D checkerboard Bloch bands:
T_xz_max = 0.0
for Vp_s, Vdw_s in [(2.0, 1.0), (5.0, 2.0), (10.0, 3.0)]:
    for kx_s in np.linspace(0.05, 0.45, 5):
        for kz_s in np.linspace(0.05, 0.45, 5):
            Hs, _, Gxs, Gzs = build_checkerboard_bloch(kx_s, kz_s, Vp_s, Vdw_s, Nmax=4)
            _, Us = linalg.eigh(Hs)
            for b in range(2):
                pr = np.abs(Us[:, b])**2
                pxs, pzs = kx_s + Gxs, kz_s + Gzs
                T_val = abs(2.0 * (np.sum(pr * pxs * pzs) - np.sum(pr * pxs) * np.sum(pr * pzs)))
                T_xz_max = max(T_xz_max, T_val)
print(f"  Computed checkerboard shear-strain deformation ceiling: max |T_xz| = {T_xz_max:.4f} E_R^(F)")
assert 0.35 < T_xz_max < 0.60

def eval_mech2_3d_slice_lambda(T_xz_ErF, rho_DW_2D_kr2, EI_ErF, mF_over_mB,
                               zeta_kr, kperp_kr, optical_cutoff=True):
    """Exact 2D transverse-slice pairing eigenvalue lambda_ph for checkerboard acoustic phonons."""
    N = 96
    th = np.linspace(0.0, 2.0 * np.pi, N, endpoint=False)
    kx, ky = kperp_kr * np.cos(th), kperp_kr * np.sin(th)
    qx, qy = kx[:, None] - kx[None, :], ky[:, None] - ky[None, :]
    q2 = qx**2 + qy**2
    cos2_a = np.where(q2 > 1e-14, qx**2 / np.where(q2 > 1e-14, q2, 1.0), np.sin(th[:, None])**2)
    T_ang = T_xz_ErF * 0.5 * (np.cos(th[:, None]) + np.cos(th[None, :]))
    denom_q = (mF_over_mB) + (EI_ErF / zeta_kr**2) / (1.0 + q2 / zeta_kr**2)
    F_opt2 = (1.0 / (1.0 + q2 / zeta_kr**2))**2 if optical_cutoff else 1.0
    # nu_2D = 1/(4*pi) in k_r=1, E_R^(F)=1 units:
    K_mat = (1.0 / (4.0 * np.pi)) * (T_ang**2 * cos2_a * F_opt2) / (rho_DW_2D_kr2 * denom_q)
    return float(linalg.eigvalsh(K_mat / N)[-1])

# Guo et al. 2021 BEC crystal column density: N_B = 4.1e5, A_perp ~ pi*(93/2)*(24/2) um^2 ~ 1753 um^2,
# DW fraction f_DW ~ 0.125 at eta^2/eta_th^2 = 1.25 -> rho_DW_2D = 0.125 * 4.1e5 / 1753 um^-2 ~ 29.2 um^-2
rho_DW_lev_kr2 = (0.125 * 4.1e5 / (np.pi * 46.5 * 12.0)) / (rb["kr"] * 1e-6)**2  # in units of k_r^2
lam_40K_lev = eval_mech2_3d_slice_lambda(
    T_xz_max, rho_DW_lev_kr2, EI_rb * HBAR / k40["Er"], k40["m"] / rb["m"], zeta_lev / rb["kr"], 0.45, True
)
lam_6Li_lev = eval_mech2_3d_slice_lambda(
    T_xz_max, rho_DW_lev_kr2, EI_rb * HBAR / li["Er"], li["m"] / rb["m"], zeta_lev / rb["kr"], 0.45, True
)
# Pure fermionic crystal (same xi = 5 um, N_well ~ 20 wells along z, E_I ~ E_R^(F), rho_DW_2D ~ N_well * 0.05 k_r^2):
lam_fermi_5um = eval_mech2_3d_slice_lambda(T_xz_max, 1.0, 1.0, 1.0, 0.025, 0.45, True)
# Extreme short-range crystal (xi = 0.2 um -> zeta/k_r = 0.60, N_well = 2 -> rho_DW_2D ~ 0.10 k_r^2):
lam_extreme = eval_mech2_3d_slice_lambda(T_xz_max, 0.10, 1.0, 1.0, 0.60, 0.45, True)
# Direct Bose-Fermi contact coupling loophole (F_opt = 1, Guo 2021 density, g_BF * rho_DW ~ 0.5 E_R^(F)):
lam_contact_lev = eval_mech2_3d_slice_lambda(
    0.5, rho_DW_lev_kr2, EI_rb * HBAR / li["Er"], li["m"] / rb["m"], zeta_lev / rb["kr"], 0.45, False
)

# Longitudinal compressional phonon (2D stripe V(x) = 2*Vdw*cos(Qp*x), T_xx = 2*Var(p_x)) & Higgs mode:
def audit_longitudinal_and_higgs():
    G = np.arange(-6, 7, dtype=float)
    M = len(G)
    cos_m = np.zeros((M, M))
    cos_m[np.abs(G[:, None] - G[None, :]) == 1] = 0.5
    kx_g = np.linspace(-0.5, 0.5, 48, endpoint=False) + 0.5 / 48
    max_lam_l05, max_lam_l40, max_lam_h40 = 0.0, 0.0, 0.0
    for Vdw in [0.15, 0.30, 0.60, 1.00]:
        for mu_F in [0.8, 1.5]:
            Txx_l, c2_l, w_l = [], [], []
            for kx in kx_g:
                ev, U = linalg.eigh(np.diag((kx + G)**2) + 2.0 * Vdw * cos_m)
                for b in range(4):
                    if ev[b] < mu_F:
                        kyF = np.sqrt(mu_F - ev[b])
                        u = U[:, b]
                        pr = np.abs(u)**2
                        px = kx + G
                        Txx = 2.0 * (np.sum(pr * px**2) - np.sum(pr * px)**2)
                        ce = float(np.real(np.vdot(u, cos_m @ u)))
                        Txx_l.append(Txx); c2_l.append(ce**2); w_l.append(1.0 / max(kyF, 0.05))
            ratio = np.average(Txx_l, weights=w_l) / Vdw
            c2_avg = np.average(c2_l, weights=w_l)
            kF_v = np.sqrt(mu_F)
            max_lam_l05 = max(max_lam_l05, (1.2 / 4.0) * ratio**2 * 0.05**2 * 0.5 * min(0.05 / (np.pi * kF_v), 1.0))
            max_lam_l40 = max(max_lam_l40, (1.2 / 4.0) * ratio**2 * 0.40**2 * 0.5 * min(0.40 / (np.pi * kF_v), 1.0))
            max_lam_h40 = max(max_lam_h40, (1.5 / 2.0) * c2_avg * min(0.40 / (np.pi * kF_v), 1.0))
    return max_lam_l05, max_lam_l40, max_lam_h40

lam_long_05, lam_long_40, lam_higgs_40 = audit_longitudinal_and_higgs()

print(f"\n  {'Mechanism 2 Scenario (vs Rigid-Lattice Control theta=0)':56s} | {'lam_ph':>9s} | {'chi/chi0 - 1':>12s} | {'Delta_0/E_F':>11s}")
print("  " + "-" * 96)
ln_fac = np.log(1.13 * 0.5 / 0.03)
mech2_rows = [
    ("Rigid-lattice control (theta = 0, identical Bloch bands)", 0.0),
    ("Guo 2021 Rb87 crystal + 40K Fermi gas (xi = 5 um)", lam_40K_lev),
    ("Guo 2021 Rb87 crystal + 6Li Fermi gas (xi = 5 um)", lam_6Li_lev),
    ("Pure fermionic self-organized crystal (xi = 5 um)", lam_fermi_5um),
    ("Extreme short-range crystal (xi = 0.2 um, N_well = 2)", lam_extreme),
    ("2D longitudinal compressional phonon (zeta/Qp = 0.05)", lam_long_05),
    ("2D longitudinal compressional phonon (zeta/Qp = 0.40)", lam_long_40),
    ("Gapped Higgs amplitude mode (away from threshold, l=1.5)", lam_higgs_40),
    ("Direct Bose-Fermi contact coupling g_BF (Guo density)", lam_contact_lev),
]
for label, lp in mech2_rows:
    chi_diff = (1.0 / (1.0 - lp * ln_fac)) - 1.0
    gap_v = (2.0 * 0.5 * np.exp(-1.0 / lp)) if lp > 1e-4 else 0.0
    print(f"  {label:56s} | {lp:9.2e} | {chi_diff:12.2e} | {gap_v:11.2e}")

assert lam_40K_lev < 1e-6 and lam_6Li_lev < 1e-5
assert lam_fermi_5um < 1e-5
assert lam_extreme < 2e-2
assert lam_long_40 < 2e-2
assert lam_higgs_40 < 0.05
assert lam_contact_lev < 1e-2

print("\n" + "=" * 95)
print(f"ALL VERIFICATION ASSERTIONS PASSED SUCCESSFULLY! Total elapsed: {time.time() - T_START:.1f}s")
print("=" * 95)
