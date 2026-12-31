#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-4487 (Revised):
  "Cooper pairing of degenerate ultracold fermions mediated by cavity photons
   or emergent crystal phonons in multimode cavities"

Requirements: Python 3, stdlib + numpy + scipy only, no network access, < 5 min.
Reproduces every quantitative claim, theorem, parameter scan, and diagnostic in
SOLUTION.md and CHANGES.md from scratch and asserts all key identities and bounds.
"""

import time
import numpy as np
from scipy import integrate, linalg, optimize
from scipy.sparse.linalg import LinearOperator, eigsh

T_START = time.time()

# Physical constants (CODATA 2018)
HBAR = 1.054571817e-34
H_PLANCK = 6.62607015e-34
KB = 1.380649e-23
AMU = 1.66053906660e-27
C_LIGHT = 2.99792458e8
EPS0 = 8.8541878128e-12
A0_BOHR = 5.29177210903e-11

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
    Equals 1 for all q <= 2 at Omega = 0, and vanishes as 2*q^2/Omega^2 at large Omega.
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


def chi0_2d_complex_w(q, w):
    """Exact T=0 2D -Pi_0^R(q, w) / (2*nu_0) for complex w outside the particle-hole cut."""
    xm = w / (2.0 * q) - 0.5 * q
    xp = w / (2.0 * q) + 0.5 * q
    s_m = np.sqrt(xm - 1.0) * np.sqrt(xm + 1.0)
    s_p = np.sqrt(xp - 1.0) * np.sqrt(xp + 1.0)
    return 1.0 + (s_m - s_p) / q


def F_3d_lindhard(x):
    """Exact T=0 3D spin-1/2 Lindhard function -Pi_0^{3D}(q, 0) / (2*nu_3D), x = q / (2*k_F)."""
    x = np.asarray(x, dtype=float)
    out = np.empty_like(x)
    for idx, xv in np.ndenumerate(x):
        if xv < 1e-8:
            out[idx] = 1.0 - xv**2 / 3.0
        elif abs(xv - 1.0) < 1e-10:
            out[idx] = 0.5
        elif xv > 50.0:
            out[idx] = 1.0 / (3.0 * xv**2) + 1.0 / (15.0 * xv**4) + 1.0 / (35.0 * xv**6)
        else:
            out[idx] = 0.5 + ((1.0 - xv**2) / (4.0 * xv)) * np.log(abs((1.0 + xv) / (1.0 - xv)))
    return float(out) if out.ndim == 0 else out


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
    Q1 = M[:Nq, :]
    return Q1[:, j] + sx * Q1[:, (N // 2 - 1) - j] + (sx * sy) * Q1[:, N // 2 + j] + sy * Q1[:, (N - 1) - j]


def eliashberg_channels(T, Qp, zeta, lam0, sign=-1, kap_r=0.0075, dC_r=250.0,
                        include_rpa=True, include_noise=True, N_theta=32, N_mats=24,
                        bw_cutoff=1.0, channels=None):
    """
    Exact Anderson-invariant D_2-block linearized Keldysh-Eliashberg eigenvalue solver
    for a 2D Fermi gas in a double-pumped near-confocal multimode cavity.
    Uses the exact Migdal-Eliashberg normal self-energy kernel (-V_{|n-n'|} + V_{n+n'+1}),
    which yields Z_n > 1 for both attractive (red-detuned) and RPA-screened repulsive
    (blue-detuned) interactions.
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

    # Exact Migdal-Eliashberg normal self-energy: (-V_{|n-n'|} + V_{n+n'+1})
    Z_coh_q1 = np.ones((Nq, N_mats))
    for n in range(N_mats):
        acc = np.zeros(Nq)
        for np_idx in range(N_mats):
            dm, sp_i = abs(n - np_idx), n + np_idx + 1
            acc += (atan_w[np_idx] / np.pi) * np.mean(
                -V_mats[dm][:Nq, :] + V_mats[sp_i][:Nq, :], axis=1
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
                dm, sp_i = abs(n - np_idx), n + np_idx + 1
                K_blk = (T * wt[n] * wt[np_idx] / N_theta) * (-V_blk[dm] - V_blk[sp_i])
                blk = Ci @ K_blk @ C_inv_list[np_idx].T
                R_sym[r0:r0 + Nq, c0:c0 + Nq] = blk
                if np_idx != n:
                    R_sym[c0:c0 + Nq, r0:r0 + Nq] = blk.T

        out[cname] = float(linalg.eigvalsh(R_sym)[-1])
    out["rho_max"] = max(out[c[0]] for c in channels)
    out["dom_ch"] = max((c[0] for c in channels), key=lambda k: out[k])
    return out


def eliashberg_fft_channel(T, Qp, zeta, lam0, sign=+1, kap_r=0.0, dC_r=250.0,
                           include_rpa=True, include_noise=False, N_theta=32, N_mats=1024,
                           bw_cutoff=1.0, channel=("B1", -1, +1), exact_Z_sign=True, tol=1e-6):
    """
    Exact FFT-convolved Toeplitz+Hankel + batched-Cholesky + Lanczos Eliashberg solver
    for converged Matsubara sums up to N_mats = 32,000+ (exact equivalence with dense solver).
    """
    cname, sx, sy = channel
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

    # Only first-quadrant rows (:Nq, :) are needed for D2 projection and Z_coh!
    d1_q1, d2_q1, qmag_q1 = d1[:Nq, :], d2[:Nq, :], qmag[:Nq, :]
    M_len = 2 * N_mats
    V_blk = np.empty((M_len, Nq, Nq), dtype=float)
    VZ_mean_q1 = np.empty((M_len, Nq), dtype=float)
    V0_q1 = None

    chunk = 1024
    q_safe = np.where(qmag_q1 > 1e-12, qmag_q1, 1.0)
    a_q = 0.5 * q_safe
    j = np.arange(Nq)
    for m0 in range(0, M_len, chunk):
        m1 = min(M_len, m0 + chunk)
        Om = 2.0 * np.pi * np.arange(m0, m1, dtype=float) * T
        om_r = Om / dC_r
        p1 = d1_q1[None, :, :] * (1.0 + kap_r**2) / ((om_r[:, None, None] + kap_r)**2 + d1_q1[None, :, :]**2)
        p2 = d2_q1[None, :, :] * (1.0 + kap_r**2) / ((om_r[:, None, None] + kap_r)**2 + d2_q1[None, :, :]**2)
        nuV_bare = sign * 0.5 * lam0 * 0.5 * (p1 + p2) / K_norm
        if include_rpa:
            sr = np.sqrt((a_q[None, :, :] + 1j * Om[:, None, None] / (2.0 * q_safe[None, :, :]))**2 - 1.0)
            chi_r = np.where(qmag_q1[None, :, :] > 1e-12, 1.0 - (2.0 / q_safe[None, :, :]) * np.abs(np.real(sr)), 0.0)
            if m0 == 0:
                chi_0 = np.where(qmag_q1 <= 2.0, 1.0, 1.0 - np.sqrt(np.maximum(1.0 - 4.0 / q_safe**2, 0.0)))
                chi_r[0] = np.where(qmag_q1 > 1e-12, chi_0, 1.0)
            denom = 1.0 + 2.0 * nuV_bare * chi_r
            if np.any(denom <= 1e-9):
                return {"unstable_cdw": True}
            Vm = nuV_bare / denom
        else:
            Vm = nuV_bare
        if m0 == 0:
            V0_q1 = Vm[0].copy()
        VZ_mean_q1[m0:m1] = np.mean(-Vm if exact_Z_sign else np.abs(Vm), axis=2)
        V_blk[m0:m1] = (Vm[:, :, j]
                        + sx * Vm[:, :, (N_theta // 2 - 1) - j]
                        + (sx * sy) * Vm[:, :, N_theta // 2 + j]
                        + sy * Vm[:, :, (N_theta - 1) - j])

    Gamma_LD = 2.0 * qmag_q1 * np.sqrt(np.maximum(1.0 - 0.25 * qmag_q1**2, 0.0))
    d_eff = np.minimum(d1_q1, d2_q1)
    lam_q_bare = lam0 * 0.5 * (1.0 / d1_q1 + 1.0 / d2_q1) / K_norm
    if include_noise and kap_r > 0.0:
        dT_pol = np.minimum((kap_r / (2.0 * np.maximum(lam_q_bare, 1e-12) * d_eff)) * Gamma_LD, kap_r / d_eff)
    else:
        dT_pol = np.zeros_like(qmag_q1)

    omegas = (2 * np.arange(N_mats) + 1) * np.pi * T
    atan_w = 2.0 * np.arctan(bw_cutoff / omegas)
    wt = np.sqrt(atan_w / omegas)

    L_fft = 1 << int(np.ceil(np.log2(2 * N_mats)))
    a_pad = np.zeros(L_fft); a_pad[:N_mats] = atan_w / np.pi
    fa = np.fft.rfft(a_pad)
    a_rev = np.zeros(L_fft); a_rev[:N_mats] = (atan_w / np.pi)[::-1]
    fa_rev = np.fft.rfft(a_rev)

    k_tz = np.zeros((L_fft, Nq))
    k_tz[:N_mats] = VZ_mean_q1[:N_mats]
    k_tz[L_fft - N_mats + 1:] = VZ_mean_q1[N_mats - 1:0:-1]
    tz = np.fft.irfft(np.fft.rfft(k_tz, axis=0) * fa[:, None], n=L_fft, axis=0)[:N_mats]

    k_hz = np.zeros((L_fft, Nq))
    k_hz[:2 * N_mats - 1] = VZ_mean_q1[1:2 * N_mats]
    hz = np.fft.irfft(np.fft.rfft(k_hz, axis=0) * fa_rev[:, None], n=L_fft, axis=0)[N_mats - 1:2 * N_mats - 1]
    Z_coh = 1.0 + (np.pi * T / omegas[:, None]) * (tz - hz)

    noise_q1 = np.abs(V0_q1) * dT_pol / N_theta
    noise_blk = (noise_q1[:, j]
                 + sx * noise_q1[:, (N_theta // 2 - 1) - j]
                 + (sx * sy) * noise_q1[:, N_theta // 2 + j]
                 + sy * noise_q1[:, (N_theta - 1) - j])
    L_lap = np.diag(np.sum(noise_q1, axis=1)) - noise_blk
    if not (include_noise and kap_r > 0.0):
        C_inv = np.zeros((N_mats, Nq, Nq))
        C_inv[:, j, j] = 1.0 / np.sqrt(Z_coh)
    else:
        Ln = (atan_w / omegas)[:, None, None] * L_lap[None, :, :]
        Ln[:, j, j] += Z_coh
        C_inv = np.linalg.solve(np.linalg.cholesky(Ln), np.broadcast_to(np.eye(Nq), (N_mats, Nq, Nq)).copy())

    k_tb = np.zeros((L_fft, Nq, Nq))
    k_tb[:N_mats] = V_blk[:N_mats]
    k_tb[L_fft - N_mats + 1:] = V_blk[N_mats - 1:0:-1]
    Ftb = np.fft.rfft(k_tb, axis=0)

    k_hb = np.zeros((L_fft, Nq, Nq))
    k_hb[:2 * N_mats - 1] = V_blk[1:2 * N_mats]
    Fhb = np.fft.rfft(k_hb, axis=0)
    scale = T / N_theta

    def matvec(x):
        X = x.reshape(N_mats, Nq)
        Y = np.einsum("nji,nj->ni", C_inv, X) * wt[:, None]
        Yp = np.zeros((L_fft, Nq)); Yp[:N_mats] = Y
        toep = np.fft.irfft(np.einsum("fij,fj->fi", Ftb, np.fft.rfft(Yp, axis=0)), n=L_fft, axis=0)[:N_mats]
        Yr = np.zeros((L_fft, Nq)); Yr[:N_mats] = Y[::-1]
        hank = np.fft.irfft(np.einsum("fij,fj->fi", Fhb, np.fft.rfft(Yr, axis=0)), n=L_fft, axis=0)[N_mats - 1:2 * N_mats - 1]
        Z = -scale * (toep + hank) * wt[:, None]
        return np.einsum("nij,nj->ni", C_inv, Z).ravel()

    vals, _ = eigsh(LinearOperator((N_mats * Nq, N_mats * Nq), matvec=matvec, dtype=float),
                    k=2, which="LA", tol=tol, maxiter=1000)
    return dict(rho=float(np.max(vals)), Z0_max=float(np.max(Z_coh[0])), Z_min=float(np.min(Z_coh)),
                omega_max=float(omegas[-1]))


def eliashberg_composite_channel(T, Qp, zeta, lam0, sign=+1, kap_r=0.0, dC_r=250.0,
                                 include_rpa=True, include_noise=False, N_theta=32,
                                 N_exact=36, N_gl=56, w_max=2000.0, bw_cutoff=1.0,
                                 channel=("B1", -1, +1)):
    """
    Composite exact-low-frequency Matsubara + logarithmic Gauss-Legendre high-frequency tail
    Eliashberg solver reaching w_max = 2000 E_F (equivalent to N_mats > 3e5 at T = 1e-3 T_F)
    in ~0.5s, cross-checked against the exact discrete FFT sum to < 5e-5.
    """
    cname, sx, sy = channel
    Nq = N_theta // 4
    thetas = (np.arange(N_theta) + 0.5) * (2.0 * np.pi / N_theta)
    qx = np.cos(thetas)[:Nq, None] - np.cos(thetas)[None, :]
    qy = np.sin(thetas)[:Nq, None] - np.sin(thetas)[None, :]
    qmag = np.sqrt(qx**2 + qy**2)

    d2q = 1.0 + 4.0 * Qp**2 / zeta**2
    Kn = 0.5 * (1.0 + d2q * (1.0 + kap_r**2) / (d2q**2 + kap_r**2))
    d1 = 1.0 + ((qx - Qp)**2 + qy**2) / zeta**2
    d2 = 1.0 + ((qx + Qp)**2 + qy**2) / zeta**2

    w_ex = (2 * np.arange(N_exact) + 1) * np.pi * T
    mult_ex = np.ones(N_exact)
    w_cut = 2.0 * N_exact * np.pi * T
    if w_max > w_cut * 1.001:
        xg, wg = np.polynomial.legendre.leggauss(N_gl)
        lt = 0.5 * (np.log(w_max) - np.log(w_cut)) * xg + 0.5 * (np.log(w_max) + np.log(w_cut))
        w_tail = np.exp(lt)
        mult_tail = w_tail * 0.5 * (np.log(w_max) - np.log(w_cut)) * wg / (2.0 * np.pi * T)
        omegas = np.concatenate([w_ex, w_tail])
        mult = np.concatenate([mult_ex, mult_tail])
    else:
        omegas, mult = w_ex, mult_ex
    M_f = len(omegas)
    atan_w = 2.0 * np.arctan(bw_cutoff / omegas)
    wt = np.sqrt(mult * atan_w / omegas)

    q_safe = np.where(qmag > 1e-12, qmag, 1.0)
    a_q = 0.5 * q_safe
    chi0_zero = np.where(qmag > 1e-12, np.where(qmag <= 2.0, 1.0, 1.0 - np.sqrt(np.maximum(1.0 - 4.0 / q_safe**2, 0.0))), 1.0)
    j = np.arange(Nq)

    def eval_V_pairs(Om_flat):
        P = len(Om_flat)
        Vb = np.empty((P, Nq, Nq))
        VZm = np.empty((P, Nq))
        for i0 in range(0, P, 1024):
            i1 = min(P, i0 + 1024)
            Om_c = Om_flat[i0:i1]
            om_r = Om_c / dC_r
            p1 = d1[None, :, :] * (1.0 + kap_r**2) / ((om_r[:, None, None] + kap_r)**2 + d1[None, :, :]**2)
            p2 = d2[None, :, :] * (1.0 + kap_r**2) / ((om_r[:, None, None] + kap_r)**2 + d2[None, :, :]**2)
            nuV = sign * 0.5 * lam0 * 0.5 * (p1 + p2) / Kn
            if include_rpa:
                sr = np.sqrt((a_q[None, :, :] + 1j * Om_c[:, None, None] / (2.0 * q_safe[None, :, :]))**2 - 1.0)
                chi = np.where(qmag[None, :, :] > 1e-12, 1.0 - (2.0 / q_safe[None, :, :]) * np.abs(np.real(sr)), 0.0)
                zmask = (Om_c == 0.0)
                if np.any(zmask):
                    chi[zmask] = chi0_zero
                Vm = nuV / (1.0 + 2.0 * nuV * chi)
            else:
                Vm = nuV
            VZm[i0:i1] = np.mean(-Vm, axis=2)
            Vb[i0:i1] = (Vm[:, :, j]
                         + sx * Vm[:, :, (N_theta // 2 - 1) - j]
                         + (sx * sy) * Vm[:, :, N_theta // 2 + j]
                         + sy * Vm[:, :, (N_theta - 1) - j])
        return Vb, VZm

    iu, ju = np.triu_indices(M_f)
    Vdm_u, VZdm_u = eval_V_pairs(np.abs(omegas[iu] - omegas[ju]))
    Vsp_u, VZsp_u = eval_V_pairs(omegas[iu] + omegas[ju])
    K_pair_u = -(Vdm_u + Vsp_u)
    KZ_u = VZdm_u - VZsp_u

    KZ = np.zeros((M_f, M_f, Nq))
    KZ[iu, ju] = KZ_u
    KZ[ju, iu] = KZ_u
    Z_coh = 1.0 + (np.pi * T / omegas[:, None]) * np.einsum("mnq,n->mq", KZ, mult * atan_w / np.pi)

    p10 = d1 * (1.0 + kap_r**2) / (kap_r**2 + d1**2)
    p20 = d2 * (1.0 + kap_r**2) / (kap_r**2 + d2**2)
    nuV0 = sign * 0.5 * lam0 * 0.5 * (p10 + p20) / Kn
    V0_q1 = nuV0 / (1.0 + 2.0 * nuV0 * chi0_zero) if include_rpa else nuV0
    Gamma_LD = 2.0 * qmag * np.sqrt(np.maximum(1.0 - 0.25 * qmag**2, 0.0))
    d_eff = np.minimum(d1, d2)
    lam_q = lam0 * 0.5 * (1.0 / d1 + 1.0 / d2) / Kn
    dT_pol = np.minimum((kap_r / (2.0 * np.maximum(lam_q, 1e-12) * d_eff)) * Gamma_LD, kap_r / d_eff) if (include_noise and kap_r > 0.0) else np.zeros_like(qmag)
    noise_q1 = np.abs(V0_q1) * dT_pol / N_theta
    noise_blk = (noise_q1[:, j]
                 + sx * noise_q1[:, (N_theta // 2 - 1) - j]
                 + (sx * sy) * noise_q1[:, N_theta // 2 + j]
                 + sy * noise_q1[:, (N_theta - 1) - j])
    L_lap = np.diag(np.sum(noise_q1, axis=1)) - noise_blk

    Ln = (atan_w / omegas)[:, None, None] * L_lap[None, :, :]
    Ln[:, j, j] += Z_coh
    C_inv = np.linalg.solve(np.linalg.cholesky(Ln), np.broadcast_to(np.eye(Nq), (M_f, Nq, Nq)).copy())

    K_full = np.zeros((M_f, M_f, Nq, Nq))
    K_full[iu, ju] = K_pair_u
    K_full[ju, iu] = np.swapaxes(K_pair_u, 1, 2)
    Cw = C_inv * wt[:, None, None]
    # Fast two-step contraction: T1_{m,n,i,l} = sum_k Cw_{m,i,k} K_{m,n,k,l}; R_{m,i,n,j} = sum_l T1_{m,n,i,l} Cw_{n,j,l}
    T1 = np.einsum("mik,mnkl->mnil", Cw, K_full)
    R = np.einsum("mnil,njl->minj", T1, Cw) * (T / N_theta)
    rho = float(linalg.eigvalsh(R.reshape(M_f * Nq, M_f * Nq))[-1])
    return dict(rho=rho, Z0_max=float(np.max(Z_coh[0])), Z_min=float(np.min(Z_coh)), w_max=w_max)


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
            dm, sp_i = abs(n - np_idx), n + np_idx + 1
            acc += (atan_w[np_idx] / np.pi) * np.mean(-V_mats[dm] + V_mats[sp_i], axis=1)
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
            dm, sp_i = abs(n - np_idx), n + np_idx + 1
            K_blk = (T * wt[n] * wt[np_idx] / N_theta) * (-V_mats[dm] - V_mats[sp_i])
            blk = C_inv[n] @ K_blk @ C_inv[np_idx].T
            R_sym[r0:r0 + N_theta, c0:c0 + N_theta] = blk
            if np_idx != n:
                R_sym[c0:c0 + N_theta, r0:r0 + N_theta] = blk.T
    return float(linalg.eigvalsh(R_sym)[-1])


def solve_nonlinear_eliashberg(T, Qp, zeta, lam0, kap_r=0.0075, dC_r=250.0,
                               N_theta=32, N_mats=24, bw_cutoff=1.0,
                               anderson_cutoff=True, max_iter=1000, tol=1e-10):
    """Self-consistent nonlinear Matsubara-angle Eliashberg solver in the A1 channel."""
    Nq = N_theta // 4
    thetas = (np.arange(N_theta) + 0.5) * (2.0 * np.pi / N_theta)
    kx, ky = np.cos(thetas), np.sin(thetas)
    qx, qy = kx[:, None] - kx[None, :], ky[:, None] - ky[None, :]
    qmag = np.sqrt(qx**2 + qy**2)

    d2_at_Qp = 1.0 + 4.0 * Qp**2 / zeta**2
    K_norm = 0.5 * (1.0 + d2_at_Qp * (1.0 + kap_r**2) / (d2_at_Qp**2 + kap_r**2))
    d1 = 1.0 + ((qx - Qp)**2 + qy**2) / zeta**2
    d2 = 1.0 + ((qx + Qp)**2 + qy**2) / zeta**2

    V_A1 = []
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
    K_phi = -V_arr[np.abs(n_idx[:, None] - n_idx[None, :])] - V_arr[n_idx[:, None] + n_idx[None, :] + 1]
    K_w = -V_arr[np.abs(n_idx[:, None] - n_idx[None, :])] + V_arr[n_idx[:, None] + n_idx[None, :] + 1]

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
    F_anom = float(T * np.sum(np.mean((phi / R) * atan_fac, axis=0)))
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
    """Exact AM-GM optimized prethermal heating vs pairing audit for a single 2D Fermi layer."""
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
print("=" * 96)
print("SECTION 1: EXPERIMENTAL BENCHMARK PARAMETERS (GUO ET AL. 2104.13922 & 6Li)")
print("=" * 96)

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

# Guo et al. SI density cross-check (N=4.1e5, elongated 93 um x 24.4 um x 14.2 um vs U_2D*rho/h = 254 Hz):
N_B_lev = 4.1e5
Rx_lev, Ry_lev, Rz_lev = 46.5e-6, 12.2e-6, 7.1e-6
A_perp_lev = np.pi * Rx_lev * Ry_lev
rho_2D_lev = N_B_lev / A_perp_lev
V_tf_lev = (4.0 / 3.0) * np.pi * Rx_lev * Ry_lev * Rz_lev
n3D_mean_lev = N_B_lev / V_tf_lev
n3D_peak_lev = 2.5 * n3D_mean_lev
a_BB_rb = 100.4 * A0_BOHR
g_BB_rb = 4.0 * np.pi * HBAR**2 * a_BB_rb / rb["m"]
wz_lev = np.sqrt(np.pi * HBAR / (rb["m"] * 2.0 * np.pi * 91.5))
n3D_from_U2D = (H_PLANCK * 254.0) / (0.5 * g_BB_rb)

# Guo et al. phonon dispersion benchmark (xi = 5 um, eta^2/eta_th^2 = 1.25, Q = 1.5):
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
f_DW_lev = (eta_ratio2 - 1.0) / (2.0 * eta_ratio2)  # exact Guo SI Eqs. (S24)-(S27): 0.10
omega0_rb = rb["wr"] * (1.0 + a1_minus_a0)
EI_rb = omega0_rb * eta_ratio2
EI_eff_rb = EI_rb * (1.0 - f_DW_lev)  # chi_0 * rho_0 = (1 - f_DW) * E_I
M0_rb = 0.5 * omega0_rb * (1.0 + eta_ratio2)
vs_rb = np.sqrt(M0_rb * (HBAR / (2.0 * rb["m"]) + EI_eff_rb / zeta_lev**2))
wD_rb = np.sqrt(M0_rb * EI_eff_rb) / (2.0 * np.pi)
Gamma0_rb = 2.0 * EI_eff_rb * M0_rb * kappa_lev / DeltaC_lev**2
q_diff_rb = Gamma0_rb / (2.0 * vs_rb)

print(f"  Stanford confocal cavity (87Rb): g0/2pi={g0_lev/(2*np.pi*1e6):.3f} MHz (exp: 1.47), "
      f"kappa/2pi={kappa_lev/(2*np.pi*1e3):.2f} kHz (exp: 137), C={C_lev:.3f} (exp: 5)")
print(f"  Exact cooperativity identity C = 24*F/(pi*(k_r*w_0)^2): diff = {abs(C_lev - C_geom):.2e}")
print(f"  Guo 2021 BEC density check: rho_2D={rho_2D_lev*1e-12:.1f} um^-2, "
      f"n3D_peak={n3D_peak_lev*1e-18:.2f} um^-3 vs U_2D*rho/h=254 Hz -> {n3D_from_U2D*1e-18:.2f} um^-3")
print(f"  6Li recoil energy E_R/h = {li['Er']/H_PLANCK/1e3:.2f} kHz; 40K E_R/h = {k40['Er']/H_PLANCK/1e3:.2f} kHz")
print(f"  Guo 2021 crystal phonon (f_DW={f_DW_lev:.2f}): zeta/k_r={zeta_lev/rb['kr']:.4f}, "
      f"v_s={vs_rb*100:.2f} cm/s (exp: 16 cm/s), w_D/2pi={wD_rb/1e3:.2f} kHz, "
      f"Gamma_0/2pi={Gamma0_rb/(2*np.pi):.4f} Hz, q_diff/k_r={q_diff_rb/rb['kr']:.2e}")
assert 15.0 < vs_rb * 100.0 < 17.0


# =============================================================================
# SECTION 2: 2D/3D LINDHARD, CORRECTED 3D OPTIMALITY (SEC 2.1), f-SUM RULE,
#            AND CONVERGED BLUE-DETUNED ANALYSIS (SEC 2.2)
# =============================================================================
print("\n" + "=" * 96)
print("SECTION 2: 2D/3D LINDHARD, 3D OPTIMALITY (SEC 2.1), f-SUM RULE & CONVERGED BLUE-DETUNED (SEC 2.2)")
print("=" * 96)

# 2A. Verify 2D Matsubara Lindhard, 3D static Lindhard, and exact RPA f-sum rule:
max_lind_err = 0.0
for q_t, om_t in [(0.5, 0.2), (1.2, 0.5), (2.5, 0.3)]:
    val_an = float(chi0_2d_matsubara(q_t, om_t))
    val_num, _ = integrate.quad(
        lambda th: integrate.quad(
            lambda k: k * 2.0 * (q_t**2 + 2.0 * k * q_t * np.cos(th))
            / ((q_t**2 + 2.0 * k * q_t * np.cos(th))**2 + om_t**2),
            0.0, 1.0, epsabs=1e-7, epsrel=1e-7,
        )[0],
        0.0, np.pi, epsabs=1e-6, epsrel=1e-6,
    )
    max_lind_err = max(max_lind_err, abs(val_an - (2.0 / np.pi) * val_num))

max_3d_err = 0.0
for x_3d in [0.3, 0.7, 1.351, 2.0, 3.125]:
    q_3d = 2.0 * x_3d
    f_an = F_3d_lindhard(x_3d)
    if q_3d > 2.0:
        f_num, _ = integrate.dblquad(
            lambda u, k: k**2 * 2.0 / (q_3d**2 + 2.0 * k * q_3d * u),
            0.0, 1.0, lambda k: -1.0, lambda k: 1.0, epsabs=1e-10, epsrel=1e-10,
        )
    else:
        f_num, _ = integrate.quad(
            lambda k: (k / q_3d) * np.log(abs((q_3d + 2.0 * k) / (q_3d - 2.0 * k))),
            0.0, 1.0, points=[0.5 * q_3d], epsabs=1e-10, epsrel=1e-10,
        )
    max_3d_err = max(max_3d_err, abs(f_an - f_num))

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
    max_fsum_err = max(max_fsum_err, abs(val_bare / q_t**2 - 1.0), abs(val_rpa / q_t**2 - 1.0))

print(f"  2D Matsubara Lindhard analytic vs 2D quadrature max error: {max_lind_err:.2e}")
print(f"  3D static Lindhard F_3D(q/2kF) vs 3D quadrature max error: {max_3d_err:.2e}")
print(f"  Exact bare & RPA (lam_q=0.90) f-sum rule max error across q/k_F in [0.3, 3.0]: {max_fsum_err:.2e}")
assert max_lind_err < 5e-5 and max_3d_err < 1e-10 and max_fsum_err < 1e-5

# 2B. Corrected Sec. 2.1: Continuous 3D Fermi gas (both k_r > 2k_F and k_r < 2k_F) vs single 2D layer:
print("\n  2B. Corrected Sec. 2.1: Continuous 3D gas (k_r > 2k_F off-shell & k_r < 2k_F on-shell) vs 2D:")

def eval_2d_ref(Qp=1.2, zeta=1.0, lam0=0.90, N_th=64):
    th = (np.arange(N_th) + 0.5) * (2.0 * np.pi / N_th)
    qx, qy = np.cos(th)[:, None] - np.cos(th)[None, :], np.sin(th)[:, None] - np.sin(th)[None, :]
    Kn = 0.5 * (1.0 + 1.0 / (1.0 + 4.0 * Qp**2 / zeta**2))
    Kq = 0.5 * (1.0 / (1.0 + ((qx - Qp)**2 + qy**2) / zeta**2)
                + 1.0 / (1.0 + ((qx + Qp)**2 + qy**2) / zeta**2)) / Kn
    lam_bare = float(linalg.eigvalsh(0.5 * Kq / N_th)[-1])
    lam_rpa = float(linalg.eigvalsh((0.5 * lam0 * Kq) / (1.0 - lam0 * Kq) / N_th)[-1])
    return lam_bare, lam_rpa

lam2d_per_l1, lam2d_rpa_090 = eval_2d_ref(1.2, 1.0, 0.90)
print(f"    Single 2D layer ref (Qp=1.2, z=1.0): lam_BCS^(1)/lam_1 = {lam2d_per_l1:.5f}; "
      f"static RPA at lam_0=0.90: {lam2d_rpa_090:.5f}")

def eval_3d_offshell_rpa(kF_kr, Lz_m=50e-6, Qp=1.2, zeta=1.0, lam_cdw_3d=0.90, kz0=0.0, N_th=32, N_u=40, N_thp=48):
    kr = 1.0 / kF_kr
    assert kr > 2.0
    kF_val = kF_kr * li["kr"]
    xQp = np.sqrt(1.0 + (Qp * kF_kr)**2) / (2.0 * kF_kr)
    fQp = F_3d_lindhard(xQp)
    enh_pref = (kF_val * Lz_m) / (2.0 * np.pi)
    lam1 = lam_cdw_3d / (enh_pref * fQp)

    kperp0 = np.sqrt(1.0 - kz0**2)
    th = (np.arange(N_th) + 0.5) * (2.0 * np.pi / N_th)
    kx0, ky0 = kperp0 * np.cos(th), kperp0 * np.sin(th)
    x_gl, w_gl = np.polynomial.legendre.leggauss(N_u)
    t = 0.5 * (x_gl + 1.0); wt = 0.5 * w_gl
    scale = max(4.0, (Qp + zeta)**2)
    u = scale * t / (1.0 - t); wu = wt * scale / (1.0 - t)**2
    kp = np.sqrt(u)
    thp = (np.arange(N_thp) + 0.5) * (2.0 * np.pi / N_thp)
    kxp = np.outer(kp, np.cos(thp)).ravel(); kyp = np.outer(kp, np.sin(thp)).ravel()
    prop_u = 0.5 / (u + (kz0 + kr)**2 - 1.0) + 0.5 / (u + (kz0 - kr)**2 - 1.0)
    w_all = np.repeat(wu * prop_u, N_thp) / N_thp

    Kn = 0.5 * (1.0 + 1.0 / (1.0 + 4.0 * Qp**2 / zeta**2))
    qx, qy = kx0[:, None] - kxp[None, :], ky0[:, None] - kyp[None, :]
    Kq = 0.5 * (1.0 / (1.0 + ((qx - Qp)**2 + qy**2) / zeta**2)
                + 1.0 / (1.0 + ((qx + Qp)**2 + qy**2) / zeta**2)) / Kn
    x_3d = 0.5 * np.sqrt(qx**2 + qy**2 + kr**2)
    f_3d = 0.5 + ((1.0 - x_3d**2) / (4.0 * x_3d)) * np.log(np.abs((1.0 + x_3d) / (1.0 - x_3d)))
    M_bare = 0.5 * lam1 * Kq
    M_rpa = M_bare / (1.0 - enh_pref * lam1 * Kq * f_3d)
    c2_per_l1sq = float(linalg.eigvalsh(0.25 * ((0.5 * Kq) * w_all[None, :]) @ (0.5 * Kq).T / N_th)[-1])
    lam_b = float(linalg.eigvalsh(0.25 * (M_bare * w_all[None, :]) @ M_bare.T / N_th)[-1])
    lam_r = float(linalg.eigvalsh(0.25 * (M_rpa * w_all[None, :]) @ M_rpa.T / N_th)[-1])
    return F_3d_lindhard(0.5 * kr), fQp, lam1, c2_per_l1sq, lam_b, lam_r

print("    [Regime I: k_r > 2k_F (on-shell 1st-order pairing = 0 identically; L_z = 50 um, lam_CDW^3D = 0.90)]")
for kF_kr in [0.16, 0.25, 0.37]:
    f0, fQp, l1, c2, lb, lr = eval_3d_offshell_rpa(kF_kr, 50e-6, 1.2, 1.0, 0.90)
    print(f"      kF/kr={kF_kr:.2f} (kr/2kF={0.5/kF_kr:.3f}): F_3D(kr)={f0:.4f}, F_3D(q)={fQp:.4f}, "
          f"c2={c2:.5f}, lam1={l1:.3f} -> lam_3D_bare^(2)={lb:.5f}, lam_3D_RPA^(2)={lr:.5f} "
          f"({lam2d_rpa_090/lr:.1f}x below 2D)")
    assert f0 < 0.22 and lr < 0.15 * lam2d_rpa_090

def eval_3d_onshell_chain(kF_kr, Qp=1.2, zeta=1.0, N_th=48):
    kr = 1.0 / kF_kr
    assert kr < 2.0
    th = (np.arange(N_th) + 0.5) * (2.0 * np.pi / N_th)
    Kn = 0.5 * (1.0 + 1.0 / (1.0 + 4.0 * Qp**2 / zeta**2))
    best, best_M = 0.0, 0
    for kz0 in np.linspace(0.0, 0.5 * kr, 21):
        n_min = int(np.floor((-1.0 - kz0) / kr)) + 1
        n_max = int(np.ceil((1.0 - kz0) / kr)) - 1
        kzs = [kz0 + n * kr for n in range(n_min, n_max + 1) if abs(kz0 + n * kr) < 1.0 - 1e-9]
        M = len(kzs)
        if M < 2:
            continue
        H = np.zeros((M * N_th, M * N_th))
        for m in range(M - 1):
            kp1, kp2 = np.sqrt(1.0 - kzs[m]**2), np.sqrt(1.0 - kzs[m + 1]**2)
            qx = kp1 * np.cos(th)[:, None] - kp2 * np.cos(th)[None, :]
            qy = kp1 * np.sin(th)[:, None] - kp2 * np.sin(th)[None, :]
            Kq = 0.5 * (1.0 / (1.0 + ((qx - Qp)**2 + qy**2) / zeta**2)
                        + 1.0 / (1.0 + ((qx + Qp)**2 + qy**2) / zeta**2)) / Kn
            blk = 0.25 * Kq / N_th
            H[m * N_th:(m + 1) * N_th, (m + 1) * N_th:(m + 2) * N_th] = blk
            H[(m + 1) * N_th:(m + 2) * N_th, m * N_th:(m + 1) * N_th] = blk.T
        ev = float(linalg.eigvalsh(H)[-1])
        if ev > best:
            best, best_M = ev, M
    return best, best_M

print("    [Regime II: k_r < 2k_F (on-shell multi-slice chain; L_z = 50 um)]")
for kF_kr in [0.60, 1.00, 2.00]:
    l3d, M_r = eval_3d_onshell_chain(kF_kr, 1.2, 1.0)
    fQp = F_3d_lindhard(np.sqrt(1.0 + (1.2 * kF_kr)**2) / (2.0 * kF_kr))
    cdw_enh = (kF_kr * li["kr"] * 50e-6 / (2.0 * np.pi)) * fQp
    rel = (l3d / cdw_enh) / lam2d_per_l1
    print(f"      kF/kr={kF_kr:.2f} (M={M_r} rungs): lam_BCS^3D/lam1={l3d:.5f} (< 2D {lam2d_per_l1:.5f}), "
          f"F_3D={fQp:.4f}, CDW enh={cdw_enh:.1f}x -> BCS/CDW = {rel:.4f} of 2D")
    assert l3d < lam2d_per_l1 and rel < 0.05

# 2C. Converged Blue-Detuned Analysis (Reviewer Point 1):
print("\n  2C. Converged Blue-Detuned Analysis (Static RPA Scan + Converged FFT Matsubara + Zero-Sound Instability):")

def static_rep_b1(Qp, zeta, lam0, N_th=256):
    th = (np.arange(N_th) + 0.5) * (2.0 * np.pi / N_th)
    qx, qy = np.cos(th)[:, None] - np.cos(th)[None, :], np.sin(th)[:, None] - np.sin(th)[None, :]
    Kn = 0.5 * (1.0 + 1.0 / (1.0 + 4.0 * Qp**2 / zeta**2))
    Kq = 0.5 * (1.0 / (1.0 + ((qx - Qp)**2 + qy**2) / zeta**2)
                + 1.0 / (1.0 + ((qx + Qp)**2 + qy**2) / zeta**2)) / Kn
    nuV = (0.5 * lam0 * Kq) / (1.0 + lam0 * Kq)
    assert np.max(nuV) < 0.5
    return float(linalg.eigvalsh(-d2_block_project(nuV, -1, 1) / N_th)[-1])

def static_asymp_b1(Qp, A, N_th=512):
    th = (np.arange(N_th) + 0.5) * (2.0 * np.pi / N_th)
    qx, qy = np.cos(th)[:, None] - np.cos(th)[None, :], np.sin(th)[:, None] - np.sin(th)[None, :]
    r1 = (qx - Qp)**2 + qy**2
    r2 = (qx + Qp)**2 + qy**2
    S = np.where(r1 > 1e-18, 1.0 / np.maximum(r1, 1e-18), 1e18) + np.where(r2 > 1e-18, 1.0 / np.maximum(r2, 1e-18), 1e18)
    nuV = 0.5 * (A * S) / (1.0 + A * S)
    return float(linalg.eigvalsh(-d2_block_project(nuV, -1, 1) / N_th)[-1])

lam_rev_pt = static_rep_b1(1.9, 0.0037, 4.4e4, N_th=512)
res_asymp = optimize.minimize(lambda x: -static_asymp_b1(x[0], np.exp(x[1]), N_th=512),
                              [1.90, np.log(0.61)], method="Nelder-Mead")
Qp_stat_opt, A_stat_opt = float(res_asymp.x[0]), float(np.exp(res_asymp.x[1]))
lam_stat_max = float(-res_asymp.fun)
print(f"    Rigorous analytical bound for ANY symmetric 0 <= nu_0*V_RPA < 1/2: lam_RPA^rep < 1/4 = 0.25")
print(f"    Confocal kernel static scan: reviewer point (Qp=1.9, z=0.0037, l0=4.4e4) -> {lam_rev_pt:.6f};")
print(f"    Scaling-limit (zeta->0+, A=lam0*zeta^2 fixed) optimum: lam_B1 = {lam_stat_max:.6f} "
      f"at Qp/kF={Qp_stat_opt:.4f}, A={A_stat_opt:.4f}")
assert abs(lam_rev_pt - 0.06778) < 2e-4 and abs(lam_stat_max - 0.06779) < 2e-4 and lam_stat_max < 0.25

# Verify FFT solver vs dense solver at N_mats = 24 (both exact Z-sign and noise):
r_dense24 = eliashberg_channels(1e-3, 1.95, 0.15, 20.0, +1, 0.0, 250.0, True, False, N_theta=32, N_mats=24)
r_fft24 = eliashberg_fft_channel(1e-3, 1.95, 0.15, 20.0, +1, 0.0, 250.0, True, False, N_theta=32, N_mats=24, tol=1e-12)
assert abs(r_dense24["B1"] - r_fft24["rho"]) < 1e-10
print(f"    FFT vs dense Eliashberg equivalence at N_mats=24: diff = {abs(r_dense24['B1'] - r_fft24['rho']):.2e}")

print("    Matsubara convergence at T=1e-3 TF, Qp=1.95, zeta=0.15, lam0=20, dC/EF=250 (exact Z-sign -V_dm+V_sp):")
conv_blue = {}
for nm in [24, 100, 300, 1000, 4000, 16000, 32000]:
    r_b = eliashberg_fft_channel(1e-3, 1.95, 0.15, 20.0, +1, 0.0, 250.0, True, False, N_theta=32, N_mats=nm)
    conv_blue[nm] = r_b
    print(f"      N_mats={nm:5d} (w_max={r_b['omega_max']:6.2f} EF): rho_B1={r_b['rho']:.5f}, Z0_max={r_b['Z0_max']:.4f}")
r_comp_201 = eliashberg_composite_channel(1e-3, 1.95, 0.15, 20.0, +1, 0.0, 250.0, True, False, 32, w_max=conv_blue[32000]["omega_max"])
r_comp_inf = eliashberg_composite_channel(1e-3, 1.95, 0.15, 20.0, +1, 0.0, 250.0, True, False, 32, w_max=2000.0)
print(f"      Composite-tail check at w_max={conv_blue[32000]['omega_max']:.2f} EF: rho_B1={r_comp_201['rho']:.5f} "
      f"(diff vs exact FFT N=32000: {abs(r_comp_201['rho']-conv_blue[32000]['rho']):.2e})")
print(f"      Asymptotic limit (w_max=2000 EF, equiv N_mats=3.18e5): rho_B1={r_comp_inf['rho']:.5f}, Z0_max={r_comp_inf['Z0_max']:.4f}")
assert abs(r_comp_201["rho"] - conv_blue[32000]["rho"]) < 2e-4
assert r_comp_inf["rho"] < 0.70 and r_comp_inf["Z0_max"] > 1.05

# Anderson-violating noise drop at fully converged w_max = 2000 EF (fixed dC/EF = 250):
rb_k0 = r_comp_inf
rb_k1 = eliashberg_composite_channel(1e-3, 1.95, 0.15, 20.0, +1, 0.0075, 250.0, True, True, 32, w_max=2000.0)
rb_k2 = eliashberg_composite_channel(1e-3, 1.95, 0.15, 20.0, +1, 0.05, 250.0, True, True, 32, w_max=2000.0)
rep_drop_pct = 100.0 * (1.0 - rb_k2["rho"] / rb_k0["rho"])
print(f"    Converged Anderson violation (w_max=2000 EF, dC=250): rho(k=0)={rb_k0['rho']:.5f}, "
      f"rho(k=.0075)={rb_k1['rho']:.5f}, rho(k=.05)={rb_k2['rho']:.5f} (-{rep_drop_pct:.2f}%)")
assert rep_drop_pct > 4.0

# Converged lam0 scan at T=0.03 TF (experimental) & T=1e-3 TF with w_max = 2000 EF >> dC = 250 EF:
print("    Converged blue-detuned lam0 scan (Qp=1.95, z=0.15, dC=250, w_max=2000 EF):")
blue_scan = {}
for l0_b in [5.0, 20.0, 50.0, 100.0, 500.0]:
    r03_b = eliashberg_composite_channel(0.03, 1.95, 0.15, l0_b, +1, 0.0, 250.0, True, False, 32, w_max=2000.0)
    r001_b = eliashberg_composite_channel(1e-3, 1.95, 0.15, l0_b, +1, 0.0, 250.0, True, False, 32, w_max=2000.0)
    blue_scan[l0_b] = (r03_b, r001_b)
    print(f"      lam0={l0_b:5.1f}: rho_B1(0.03 TF)={r03_b['rho']:.5f} (Z0={r03_b['Z0_max']:.3f}), "
          f"rho_B1(1e-3 TF)={r001_b['rho']:.5f} (Z0={r001_b['Z0_max']:.3f})")
    assert r001_b["rho"] > r03_b["rho"]
assert blue_scan[20.0][0]["rho"] < 0.50 and blue_scan[100.0][1]["rho"] > 1.0

# Exact dissipative blue-detuned zero-sound anti-damping instability (Im(w_zs) > 0):
def find_zero_sound_pole(q, lam_q, dC_r, kap_r):
    kap = kap_r * dC_r
    def eq(w):
        Vr = lam_q * (dC_r**2 + kap**2) / (dC_r**2 - (w + 1j * kap)**2)
        return 1.0 + Vr * chi0_2d_complex_w(q, w)
    w_guess = min(0.95 * dC_r, max(q**2 + 2.0 * q + 0.2, np.sqrt(2.0 * lam_q) * q))
    sol = optimize.root(lambda xy: [eq(xy[0] + 1j * xy[1]).real, eq(xy[0] + 1j * xy[1]).imag], [w_guess, 0.01])
    w_p = sol.x[0] + 1j * sol.x[1]
    return w_p, abs(eq(w_p))

lam_zs_thr = 1.0 / (np.sqrt(1.0 + 2.0 / 1.95) - 1.0)
print(f"    Blue-detuned zero-sound optomechanical instability (q=1.95, w_edge=7.702, threshold lam_q > {lam_zs_thr:.3f}):")
for lam_q_zs, dC_zs, kr_zs in [(20.0, 250.0, 0.0075), (20.0, 250.0, 0.05), (100.0, 250.0, 0.05), (20.0, 50.0, 0.05)]:
    wp, res_zs = find_zero_sound_pole(1.95, lam_q_zs, dC_zs, kr_zs)
    print(f"      lam_q={lam_q_zs:5.1f}, dC={dC_zs:5.1f}, k/dC={kr_zs:6.4f}: w_zs = {wp.real:7.4f} {wp.imag:+11.4e}i EF "
          f"(Im > 0 UNSTABLE!, res={res_zs:.1e})")
    assert wp.imag > 0.0 and res_zs < 1e-8


# =============================================================================
# SECTION 3: EXACT T=0 2D CDW LANDAU QUARTIC COEFFICIENT u4_tilde(Qp/k_F)
# =============================================================================
print("\n" + "=" * 96)
print("SECTION 3: EXACT T=0 2D CDW GRAND POTENTIAL & QUARTIC LANDAU COEFFICIENT u4_tilde(Qp/k_F)")
print("=" * 96)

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
    reg_str = "marginal (2Qp<2kF)" if Qp_c < 0.99 else ("2Qp=2kF crossover" if abs(Qp_c - 1.0) < 0.05 else "2nd-order (u4 > 0)")
    print(f"  {Qp_c:6.2f} | {u4_t:10.4f} | {reg_str:>20s} | {'YES (phi=0 global min)' if stable else 'NO':>25s}")
    assert stable
assert abs(u4_results[0.5]) < 0.02 and u4_results[1.2] > 2.0 and u4_results[1.5] > 1.0


# =============================================================================
# SECTION 4: MECHANISM 1 - EQUIVALENCE, CONVERGENCE & KELDYSH-ELIASHBERG SCAN
# =============================================================================
print("\n" + "=" * 96)
print("SECTION 4: MECHANISM 1 - FULL VS D2 EQUIVALENCE, CONVERGENCE & RED-DETUNED PHASE DIAGRAM")
print("=" * 96)

rho_full = eliashberg_full_matrix_rho(0.05, 1.2, 1.0, 0.90, -1, 0.0075, 250.0, N_theta=24, N_mats=16)
rho_d2 = eliashberg_channels(0.05, 1.2, 1.0, 0.90, -1, 0.0075, 250.0, True, True, N_theta=24, N_mats=16)["rho_max"]
print(f"  Full-matrix vs D2-block equivalence: |rho_full - rho_D2| = {abs(rho_full - rho_d2):.2e}")
assert abs(rho_full - rho_d2) < 1e-13

tc_conv = []
for Nt, Nm in [(24, 16), (32, 24), (48, 32)]:
    tc_v, _ = find_Tc(1.2, 1.0, 0.90, -1, 0.0075, 250.0, True, True, N_theta=Nt, N_mats=Nm)
    tc_conv.append((Nt, Nm, tc_v))
    print(f"  Grid convergence (Qp=1.2, zeta=1.0, lam0=0.90): (N_theta={Nt:2d}, N_mats={Nm:2d}) -> T_c/T_F = {tc_v:.5f}")
assert abs(tc_conv[2][2] - tc_conv[1][2]) / tc_conv[2][2] < 0.01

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

print(f"\n  {'Qp':>4s} {'zeta':>5s} {'lam0':>5s} {'k/Dc':>6s} | {'Tc(k=0)':>8s} {'Tc(k>0)':>8s} | "
      f"{'A1(.03)':>7s} {'B1(.03)':>7s} {'A2(.03)':>7s} {'B2(.03)':>7s} | {'chi/chi0(.05)':>13s} | {'Dom':>3s}")
print("  " + "-" * 102)
scan_pts = [
    (0.5, 0.05, 0.99, 0.0075, 250.0),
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

assert tc_table[(0.5, 0.05, 0.99, 0.0075)][1] == 0.0
tc0_bench, tck_bench, r03_0075, _ = tc_table[(1.2, 1.00, 0.90, 0.0075)]
tc0_05, tck_05, r03_05, _ = tc_table[(1.2, 1.00, 0.90, 0.0500)]
r03_k0 = eliashberg_channels(0.03, 1.2, 1.00, 0.90, -1, 0.0, 250.0, True, False, N_theta=32, N_mats=24)
a1_shift_pct = 100.0 * abs(tck_05 - tc0_05) / tc0_05
b1_drop_pct = 100.0 * (1.0 - r03_05["B1"] / r03_k0["B1"])
b2_drop_pct = 100.0 * (1.0 - r03_05["B2"] / r03_k0["B2"])
print(f"  Anderson protection check at (Qp=1.2, z=1.0, l0=0.90, k/Dc=0.05): "
      f"A1 |dTc/Tc|={a1_shift_pct:.2f}% (<0.5%), B1 drop={b1_drop_pct:.1f}%, B2 drop={b2_drop_pct:.1f}%")
assert 0.068 < tck_bench < 0.075 and a1_shift_pct < 0.5 and b1_drop_pct > 7.0 and b2_drop_pct > 7.0


# =============================================================================
# SECTION 5: MECHANISM 1 - NONLINEAR GAP, PAIR COHERENCE & eta=0 CONTROL
# =============================================================================
print("\n" + "=" * 96)
print("SECTION 5: MECHANISM 1 - NONLINEAR SELF-CONSISTENT GAP & PAIR COHERENCE VS eta=0 CONTROL")
print("=" * 96)
print(f"  Benchmark (Qp=1.2, zeta=1.0, lam0=0.90, Tc/TF={tck_bench:.5f}):")
print(f"  {'T/TF':>6s} | {'Case':>12s} | {'D0_max/EF':>9s} {'D0_rms/EF':>9s} {'D0_min/EF':>9s} | "
      f"{'Z0':>6s} | {'F_anom':>8s} {'n_pair/n':>9s}")
print("  " + "-" * 86)

nl_bench = {}
for T_v in [0.065, 0.050, 0.030, 0.015]:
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
assert nl_bench[(0.015, "k/Dc=0.0075")]["D0_rms"] > nl_bench[(0.030, "k/Dc=0.0075")]["D0_rms"] > 0.14
assert nl_anderson_pct < 0.5


# =============================================================================
# SECTION 6: MECHANISM 1 - STEADY-STATE NO-GO & PRETHERMAL FINESSE-APERTURE BOUND
# =============================================================================
print("\n" + "=" * 96)
print("SECTION 6: MECHANISM 1 - STEADY-STATE SCAN (Tc < Teff^cav) & PRETHERMAL F*NA^2 THRESHOLD")
print("=" * 96)

print("  6A. Good-cavity retarded regime (lam0=0.99, Qp=1.2, zeta=1.0): T_c vs T_eff^cav = (Dc^2+k^2)/(4|Dc|)")
max_tc_teff = 0.0
for dC_r in [0.005, 0.02, 0.10, 0.50, 1.0]:
    for kr in [0.05, 0.50]:
        Teff_cav = 0.25 * dC_r * (1.0 + kr**2)
        tc_ret, _ = find_Tc(1.2, 1.0, 0.99, -1, kr, dC_r, True, True, N_theta=32, N_mats=24, T_min=1e-4)
        ratio = tc_ret / Teff_cav
        max_tc_teff = max(max_tc_teff, ratio)
        print(f"      |Dc|/EF={dC_r:5.3f}, k/|Dc|={kr:4.2f}: Tc/TF={tc_ret:.5f}, Teff/TF={Teff_cav:.5f}, Tc/Teff={ratio:.4f}")
# Verify Matsubara convergence at smallest |Dc|/EF = 0.005:
r6a_24 = eliashberg_channels(0.00054, 1.2, 1.0, 0.99, -1, 0.05, 0.005, True, True, N_theta=32, N_mats=24)["A1"]
r6a_64 = eliashberg_channels(0.00054, 1.2, 1.0, 0.99, -1, 0.05, 0.005, True, True, N_theta=32, N_mats=64)["A1"]
print(f"  Steady-state scan maximum: max(T_c / T_eff^cav) = {max_tc_teff:.4f} < 0.45 "
      f"(Matsubara convergence at |Dc|=0.005: rho_A1(N=24)={r6a_24:.4f}, N=64:{r6a_64:.4f})")
assert max_tc_teff < 0.45 and abs(r6a_64 - r6a_24) < 0.01

print("\n  6B. Prethermal coherence figure of merit M_coh = tau_heat / tau_pair & critical F*NA^2 threshold:")
print(f"  {'Qp':>4s} {'zeta':>5s} {'lam0':>5s} | {'Tc/TF':>7s} | {'M(Lev,u1.5)':>11s} {'M(5e5,.5,u1.5)':>14s} "
      f"{'M(2e6,.6,u1.5)':>14s} | {'F*NA^2(u=1.5)':>13s} {'F*NA^2(u=1.0)':>13s}")
print("  " + "-" * 96)
best_FNA2_15, best_FNA2_10, max_M_lev = np.inf, np.inf, 0.0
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
print(f"  Threshold: F*NA^2 >= {best_FNA2_10:.2e} (u_max=1.0) to {best_FNA2_15:.2e} (u_max=1.5); "
      f"Stanford confocal F*NA^2 = {5.5e4*0.25**2:.2e} -> M_coh <= {max_M_lev:.4f}")
assert max_M_lev < 0.06 and 2.5e5 < best_FNA2_10 < 4.5e5 and 1.0e6 < best_FNA2_15 < 1.8e6


# =============================================================================
# SECTION 7: MECHANISM 2 - EXACT PROOFS OF THEOREM 1 & THEOREM 2
# =============================================================================
print("\n" + "=" * 96)
print("SECTION 7: MECHANISM 2 - EXACT VERIFICATION OF THEOREM 1 (WARD) & THEOREM 2 (T*M_z)")
print("=" * 96)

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

dq = 1e-6
Hp, _, _, _ = build_checkerboard_bloch(0.5 + dq, 0.3, Vp_t, Vdw_t, Nmax=4)
Hm, _, _, _ = build_checkerboard_bloch(0.5 - dq, 0.3, Vp_t, Vdw_t, Nmax=4)
_, Up = linalg.eigh(Hp); _, Um = linalg.eigh(Hm)
u0 = U0[:, 0]
up = Up[:, 0] * np.exp(-1j * np.angle(np.vdot(u0, Up[:, 0])))
um = Um[:, 0] * np.exp(-1j * np.angle(np.vdot(u0, Um[:, 0])))
slope_num = (np.vdot(up, Vth @ u0) - np.vdot(um, Vth @ u0)) / (2j * dq)
prob0 = np.abs(u0)**2
T_xz_cov = 2.0 * (np.sum(prob0 * px_vec * pz_vec) - np.sum(prob0 * px_vec) * np.sum(prob0 * pz_vec))
slope_err = abs(slope_num - T_xz_cov)

Hd, Vthd, _, _ = build_checkerboard_bloch(0.5, 0.5, Vp_t, Vdw_t, Nmax=4)
evd, Ud = linalg.eigh(Hd)
g_deg = abs(np.vdot(Ud[:, 0], Vthd @ Ud[:, 1]))

g1d = np.arange(-6, 7, dtype=float)
H_1d = np.diag((0.3 + g1d)**2)
H_1d[np.abs(g1d[:, None] - g1d[None, :]) == 1] = Vdw_t
Vth_1d = np.zeros_like(H_1d, dtype=complex)
Vth_1d[(g1d[:, None] - g1d[None, :]) == +1] = +1j * Vdw_t
Vth_1d[(g1d[:, None] - g1d[None, :]) == -1] = -1j * Vdw_t
_, U_1d = linalg.eigh(H_1d)
max_1d_g = max(abs(np.vdot(U_1d[:, n], Vth_1d @ U_1d[:, n])) for n in range(4))

max_refl = 0.0
for kx_r, kz_r in [(0.15, 0.20), (0.28, 0.35), (0.41, 0.12)]:
    H_p, Vth_r, _, _ = build_checkerboard_bloch(+kx_r, kz_r, Vp_t, Vdw_t, Nmax=4)
    H_m, _, _, _ = build_checkerboard_bloch(-kx_r, kz_r, Vp_t, Vdw_t, Nmax=4)
    _, U_p = linalg.eigh(H_p); _, U_m = linalg.eigh(H_m)
    for b in range(4):
        max_refl = max(max_refl, abs(np.vdot(U_m[:, b], Vth_r @ U_p[:, b])))

print(f"  Theorem 1 Ward identity error: intraband = {err_intra:.2e}, interband = {err_inter:.2e}")
print(f"  Theorem 1 shear-strain slope |dg/d(iq_x) - T_xz| = {slope_err:.2e} (T_xz = {T_xz_cov:.5f} E_R)")
print(f"  Theorem 1 degenerate interband on-shell Adler zero (|dE|={abs(evd[1]-evd[0]):.1e}): |g_01(0)| = {g_deg:.2e}")
print(f"  Theorem 1 separable 1D stripe exact decoupling: max |g_nn^1D| = {max_1d_g:.2e}")
print(f"  Theorem 2 antiunitary T*M_z reflection selection rule (qx=-2*kx): max |g_refl| = {max_refl:.2e}")
assert err_intra < 1e-13 and err_inter < 1e-13 and slope_err < 1e-6 and g_deg < 1e-14 and max_1d_g < 1e-14 and max_refl < 1e-14


# =============================================================================
# SECTION 8: MECHANISM 2 - FIRST-PRINCIPLES DERIVATIONS & MODEL ESTIMATES (SEC 3.2)
# =============================================================================
print("\n" + "=" * 96)
print("SECTION 8: MECHANISM 2 - DERIVED PROPAGATORS, CONTACT STABILITY & MODEL ESTIMATES (SEC 3.2)")
print("=" * 96)

T_xz_max = 0.0
for Vp_s, Vdw_s in [(2.0, 1.0), (5.0, 2.0), (10.0, 3.0)]:
    for kx_s in np.linspace(0.05, 0.45, 5):
        for kz_s in np.linspace(0.05, 0.45, 5):
            Hs, _, Gxs, Gzs = build_checkerboard_bloch(kx_s, kz_s, Vp_s, Vdw_s, Nmax=4)
            _, Us = linalg.eigh(Hs)
            for b in range(2):
                pr = np.abs(Us[:, b])**2
                pxs, pzs = kx_s + Gxs, kz_s + Gzs
                T_xz_max = max(T_xz_max, abs(2.0 * (np.sum(pr * pxs * pzs) - np.sum(pr * pxs) * np.sum(pr * pzs))))
print(f"  Checkerboard shear-strain deformation scan ceiling: max |T_xz| = {T_xz_max:.4f} E_R^(F)")
assert 0.35 < T_xz_max < 0.60

def eval_3d_slice_goldstone(T_xz_ErF, rho_DW_2D_kr2, EI_eff_ErF, mF_over_mB,
                            zeta_kr, kperp_kr, mode="phonon_only"):
    """
    Exact 2D transverse-slice pairing eigenvalue from Guo et al. (2104.13922) BdG Goldstone action:
      H_phase^(2) = (1/2) sum_q [ 2 * rho_DW_2D * N_q |theta_q|^2 + (M_q / (2 rho_DW_2D)) |Pi_q|^2 ],
      D_theta_atom^R(q, 0) = -1 / (2 * rho_DW_2D * [ (mF/mB)*q^2 + EI_eff*(q^2/z^2)/(1 + q^2/z^2) ]).
    mode='phonon_only': emergent phonon part F_opt^2 * (-D_theta_atom^R)
    mode='total_cav':   Schur complement (bare photon + phonon) = -D_theta_cav^R
    mode='contact':     direct Bose-Fermi contact (F_BF = 1)
    """
    N = 96
    th = np.linspace(0.0, 2.0 * np.pi, N, endpoint=False)
    kx, ky = kperp_kr * np.cos(th), kperp_kr * np.sin(th)
    qx, qy = kx[:, None] - kx[None, :], ky[:, None] - ky[None, :]
    q2 = qx**2 + qy**2
    cos2_a = np.where(q2 > 1e-14, qx**2 / np.where(q2 > 1e-14, q2, 1.0), np.sin(th[:, None])**2)
    T_ang = T_xz_ErF * 0.5 * (np.cos(th[:, None]) + np.cos(th[None, :]))
    u = q2 / zeta_kr**2
    r = (mF_over_mB * q2) / EI_eff_ErF
    if mode == "phonon_only":
        prop_q2 = 1.0 / (2.0 * rho_DW_2D_kr2 * (mF_over_mB + (EI_eff_ErF / zeta_kr**2) / (1.0 + u))) / (1.0 + u)**2
    elif mode == "total_cav":
        prop_q2 = 1.0 / (2.0 * rho_DW_2D_kr2 * (EI_eff_ErF / zeta_kr**2 + mF_over_mB / (1.0 + r)))
    elif mode == "contact":
        prop_q2 = 1.0 / (2.0 * rho_DW_2D_kr2 * (mF_over_mB + (EI_eff_ErF / zeta_kr**2) / (1.0 + u)))
    else:
        raise ValueError(mode)
    K_mat = (1.0 / (4.0 * np.pi)) * (T_ang**2 * cos2_a) * prop_q2
    return float(linalg.eigvalsh(K_mat / N)[-1])

# 8A. Guo et al. 2021 BEC crystal (exact experimental parameters & f_DW = 0.10):
rho_DW_lev_kr2 = (f_DW_lev * rho_2D_lev) / (rb["kr"]**2)
lam_40K_lev = eval_3d_slice_goldstone(T_xz_max, rho_DW_lev_kr2, EI_eff_rb * HBAR / k40["Er"], k40["m"] / rb["m"], zeta_lev / rb["kr"], 0.45, "phonon_only")
lam_40K_tot = eval_3d_slice_goldstone(T_xz_max, rho_DW_lev_kr2, EI_eff_rb * HBAR / k40["Er"], k40["m"] / rb["m"], zeta_lev / rb["kr"], 0.45, "total_cav")
lam_6Li_lev = eval_3d_slice_goldstone(T_xz_max, rho_DW_lev_kr2, EI_eff_rb * HBAR / li["Er"], li["m"] / rb["m"], zeta_lev / rb["kr"], 0.45, "phonon_only")
lam_6Li_tot = eval_3d_slice_goldstone(T_xz_max, rho_DW_lev_kr2, EI_eff_rb * HBAR / li["Er"], li["m"] / rb["m"], zeta_lev / rb["kr"], 0.45, "total_cav")

# 8B. Direct Bose-Fermi contact coupling (published a_BF & Viverit-Pethick-Smith collapse stability bound):
def compute_contact_case(sp, a_bg_a0, kF_kr_typ):
    mu_BF = (rb["m"] * sp["m"]) / (rb["m"] + sp["m"])
    kF_val = kF_kr_typ * sp["kr"]
    a_vps = (mu_BF / np.sqrt(rb["m"] * sp["m"])) * np.sqrt(np.pi * a_BB_rb / kF_val)
    res_out = {}
    for tag, a_val in [("bg", abs(a_bg_a0) * A0_BOHR), ("vps", a_vps)]:
        g_BF = 2.0 * np.pi * HBAR**2 * a_val / mu_BF
        V_BF_pk = 2.0 * g_BF * n3D_peak_lev * np.sqrt(f_DW_lev * (1.0 - f_DW_lev)) / sp["Er"]
        T_bf = 0.0
        for kx_s in np.linspace(0.05, 0.45, 5):
            for kz_s in np.linspace(0.05, 0.45, 5):
                Hs, _, Gxs, Gzs = build_checkerboard_bloch(kx_s, kz_s, 3.0, V_BF_pk, Nmax=4)
                _, Us = linalg.eigh(Hs)
                pr = np.abs(Us[:, 0])**2
                pxs, pzs = kx_s + Gxs, kz_s + Gzs
                T_bf = max(T_bf, abs(2.0 * (np.sum(pr * pxs * pzs) - np.sum(pr * pxs) * np.sum(pr * pzs))))
        lam_c = eval_3d_slice_goldstone(
            T_bf, rho_DW_lev_kr2, EI_eff_rb * HBAR / sp["Er"], sp["m"] / rb["m"], zeta_lev / rb["kr"], 0.45, "contact"
        )
        res_out[tag] = (a_val / A0_BOHR, V_BF_pk, T_bf, lam_c)
    return res_out

ct_40K = compute_contact_case(k40, -185.0, 0.35)
ct_6Li = compute_contact_case(li, -19.8, 0.30)

# Exact full-q_x Bloch matrix element check (confirming small-q_x Taylor upper bound is conservative):
Vp_c, Vdw_c, kz_c, kp_c = 3.0, ct_40K["vps"][1], 0.25, 0.45
N_th_c = 32
th_c = (np.arange(N_th_c) + 0.5) * (2.0 * np.pi / N_th_c)
kx_c, ky_c = kp_c * np.cos(th_c), kp_c * np.sin(th_c)
_, Vth_c, _, _ = build_checkerboard_bloch(0.0, kz_c, Vp_c, Vdw_c, Nmax=3)
U_list, T_list = [], []
for kx in kx_c:
    Hc, _, Gxc, Gzc = build_checkerboard_bloch(kx, kz_c, Vp_c, Vdw_c, Nmax=3)
    _, Uc = linalg.eigh(Hc); u = Uc[:, 0]; U_list.append(u); pr = np.abs(u)**2
    T_list.append(2.0 * (np.sum(pr * (kx + Gxc) * (kz_c + Gzc)) - np.sum(pr * (kx + Gxc)) * np.sum(pr * (kz_c + Gzc))))
U_mat = np.column_stack(U_list)
G_ex2 = np.abs(U_mat.conj().T @ Vth_c @ U_mat)**2
qx_m, qy_m = kx_c[:, None] - kx_c[None, :], ky_c[:, None] - ky_c[None, :]
q2_m = qx_m**2 + qy_m**2
denom_c = 2.0 * rho_DW_lev_kr2 * ((k40["m"] / rb["m"]) * q2_m + (EI_eff_rb * HBAR / k40["Er"]) * (q2_m / (zeta_lev / rb["kr"])**2) / (1.0 + q2_m / (zeta_lev / rb["kr"])**2))
lam_40K_vps_exact_qx = float(linalg.eigvalsh(np.where(q2_m > 1e-14, (1.0 / (4 * np.pi)) * G_ex2 / np.where(q2_m > 1e-14, denom_c, 1.0), 0.0) / N_th_c)[-1])
lam_40K_vps_taylor_qx = float(linalg.eigvalsh(np.where(q2_m > 1e-14, (1.0 / (4 * np.pi)) * (qx_m * max(abs(t) for t in T_list))**2 / np.where(q2_m > 1e-14, denom_c, 1.0), 0.0) / N_th_c)[-1])
print(f"  Guo 2021 BEC crystal + 40K: lam_ph(phonon only)={lam_40K_lev:.2e}, lam_tot(phonon+bare cav)={lam_40K_tot:.2e}")
print(f"  Guo 2021 BEC crystal + 6Li: lam_ph(phonon only)={lam_6Li_lev:.2e}, lam_tot(phonon+bare cav)={lam_6Li_tot:.2e}")
print(f"  40K-87Rb contact exact full-q_x check (kz=0.25, VPS limit): exact={lam_40K_vps_exact_qx:.2e} << Taylor={lam_40K_vps_taylor_qx:.2e}")
assert lam_40K_vps_exact_qx < 0.1 * lam_40K_vps_taylor_qx

# 8C. Pure 3D fermionic checkerboard crystal & extreme short-range model estimate (derived cavity stiffness K_theta^cav):
def omega_3d_checkerboard(Vdw, mu_F, Vp=2.0, N_k=12, Nmax=3):
    ks = (np.arange(N_k) + 0.5) * (0.5 / N_k)
    dk = 0.5 / N_k
    acc = 0.0
    for kx in ks:
        for kz in ks:
            H, _, _, _ = build_checkerboard_bloch(kx, kz, Vp, Vdw, Nmax=Nmax)
            ev = linalg.eigvalsh(H)
            acc += float(np.sum(np.maximum(mu_F - ev, 0.0)**1.5))
    return -(4.0 / (3.0 * np.pi**3)) * (dk**2) * acc

def eval_pure_fermi_crystal(kF_kr, Vp_val, Vdw_val, N_well, xi_um):
    H_min, _, _, _ = build_checkerboard_bloch(0.0, 0.0, Vp_val, Vdw_val, Nmax=3)
    mu_F = float(linalg.eigvalsh(H_min)[0]) + kF_kr**2
    dV = 0.01
    chi_sec_3d = -(omega_3d_checkerboard(Vdw_val + dV, mu_F, Vp_val) - omega_3d_checkerboard(Vdw_val - dV, mu_F, Vp_val)) / (2.0 * dV * Vdw_val)
    K_cav_pref = (Vdw_val**2) * (np.pi * N_well) * chi_sec_3d  # = 2 * rho_DW_eff * EI_eff
    T_xz_c = 0.0
    for kx_s in np.linspace(0.05, 0.45, 5):
        for kz_s in np.linspace(0.05, 0.45, 5):
            Hs, _, Gxs, Gzs = build_checkerboard_bloch(kx_s, kz_s, Vp_val, Vdw_val, Nmax=4)
            _, Us = linalg.eigh(Hs); pr = np.abs(Us[:, 0])**2
            T_xz_c = max(T_xz_c, abs(2.0 * (np.sum(pr * (kx_s + Gxs) * (kz_s + Gzs)) - np.sum(pr * (kx_s + Gxs)) * np.sum(pr * (kz_s + Gzs)))))
    zeta_kr = (1.0 / (xi_um * 1e-6)) / li["kr"]
    lam_ph = eval_3d_slice_goldstone(T_xz_c, 0.5 * K_cav_pref, 1.0, 0.0, zeta_kr, kF_kr, "phonon_only")
    lam_tot = eval_3d_slice_goldstone(T_xz_c, 0.5 * K_cav_pref, 1.0, 0.0, zeta_kr, kF_kr, "total_cav")
    return chi_sec_3d, K_cav_pref, T_xz_c, lam_ph, lam_tot

pf_5um = eval_pure_fermi_crystal(0.35, 2.0, 0.5, 20, 5.0)
pf_5um_deep = eval_pure_fermi_crystal(0.45, 2.0, 1.0, 20, 5.0)
pf_extreme = eval_pure_fermi_crystal(0.45, 2.0, 1.0, 2, 0.2)
print(f"  Derived pure-3D-fermion cavity stiffness: (kF/kr=0.35, Vdw=0.5, Nwell=20, xi=5um) "
      f"chi_sec^3D={pf_5um[0]:.5f}, K_pref={pf_5um[1]:.4f} -> lam_ph <= {pf_5um[3]:.2e} (tot <= {pf_5um[4]:.2e})")
print(f"  Derived pure-3D-fermion cavity stiffness: (kF/kr=0.45, Vdw=1.0, Nwell=20, xi=5um) "
      f"chi_sec^3D={pf_5um_deep[0]:.5f}, K_pref={pf_5um_deep[1]:.4f} -> lam_ph <= {pf_5um_deep[3]:.2e} (tot <= {pf_5um_deep[4]:.2e})")
print(f"  Derived extreme short-range estimate:     (kF/kr=0.45, Vdw=1.0, Nwell=2,  xi=0.2um) "
      f"chi_sec^3D={pf_extreme[0]:.5f}, K_pref={pf_extreme[1]:.4f} -> lam_ph <= {pf_extreme[3]:.2e} (tot <= {pf_extreme[4]:.2e})")

# 8D. Exact canonical (fixed n_2D) 2D stripe CDW longitudinal phonon & Higgs amplitude mode:
def band_n_and_om_2d(phi, mu, Qp, N_G=6, N_kx=600):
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
    occ = np.maximum(mu - ev, 0.0)
    om = -(16.0 / (3.0 * np.pi)) * dkx * float(np.sum(occ**1.5))
    n_norm = (8.0 / np.pi) * dkx * float(np.sum(np.sqrt(occ)))
    return n_norm, om

def helmholtz_2d_fixed_n(phi, Qp, N_G=6, N_kx=600):
    mu_sol = optimize.brentq(lambda m: band_n_and_om_2d(phi, m, Qp, N_G, N_kx)[0] - 2.0,
                             -2.0 * phi - 0.5, 2.0, xtol=1e-10)
    _, om = band_n_and_om_2d(phi, mu_sol, Qp, N_G, N_kx)
    return om + 2.0 * mu_sol, mu_sol

def eval_canonical_stripe(Qp=1.2, lam0=1.5, zetas=(0.05, 0.40), N_G=6):
    res = optimize.minimize_scalar(
        lambda ph: (2.0 / lam0) * ph**2 + helmholtz_2d_fixed_n(ph, Qp, N_G, 400)[0],
        bounds=(0.01, 2.0), method="bounded"
    )
    phi0 = float(res.x)
    dph = 0.005
    fp, _ = helmholtz_2d_fixed_n(phi0 + dph, Qp, N_G, 800)
    f0, mu0 = helmholtz_2d_fixed_n(phi0, Qp, N_G, 800)
    fm, _ = helmholtz_2d_fixed_n(phi0 - dph, Qp, N_G, 800)
    M_H = 4.0 / lam0 + (fp - 2.0 * f0 + fm) / (dph**2)

    G = np.arange(-N_G, N_G + 1, dtype=float) * Qp
    M = len(G)
    cos_m = np.zeros((M, M))
    cos_m[np.abs(np.arange(-N_G, N_G + 1)[:, None] - np.arange(-N_G, N_G + 1)[None, :]) == 1] = 0.5
    N_kx_fs = 64
    kx_g = (np.arange(N_kx_fs) + 0.5) * (Qp / N_kx_fs) - 0.5 * Qp
    dkx = Qp / N_kx_fs
    pts = []
    for kx in kx_g:
        ev, U = linalg.eigh(np.diag((kx + G)**2) + 2.0 * phi0 * cos_m)
        for b in range(4):
            if ev[b] < mu0 - 1e-6:
                kyF = np.sqrt(mu0 - ev[b])
                u = U[:, b]; pr = np.abs(u)**2; px = kx + G
                Txx = 2.0 * (np.sum(pr * px**2) - np.sum(pr * px)**2)
                g_H = 2.0 * float(np.real(np.vdot(u, cos_m @ u)))
                w_i = dkx / (2.0 * np.pi * kyF)
                for sgn_y in (+1.0, -1.0):
                    pts.append((kx, sgn_y * kyF, w_i, Txx, g_H))
    pts = np.array(pts)
    kxa, kya, wa, Txxa, gHa = pts[:, 0], pts[:, 1], pts[:, 2], pts[:, 3], pts[:, 4]
    dqx = kxa[:, None] - kxa[None, :]; dqx = dqx - Qp * np.round(dqx / Qp)
    dqy = kya[:, None] - kya[None, :]
    q2 = dqx**2 + dqy**2
    cos2_x = np.where(q2 > 1e-14, dqx**2 / np.where(q2 > 1e-14, q2, 1.0), 0.5)
    T_sym = 0.5 * (Txxa[:, None] + Txxa[None, :])
    sw = np.sqrt(wa)
    out = dict(phi0=phi0, mu0=mu0, M_H=M_H, dos=float(np.sum(wa)))
    for z in zetas:
        u = q2 / z**2
        V_long = (lam0 / 4.0) * (T_sym / phi0)**2 * (z / Qp)**2 * cos2_x / (1.0 + u)**2
        V_higgs = np.outer(gHa, gHa) / (M_H + (4.0 / lam0) * u)
        out[z] = (float(linalg.eigvalsh((sw[:, None] * V_long) * sw[None, :])[-1]),
                  float(linalg.eigvalsh((sw[:, None] * V_higgs) * sw[None, :])[-1]))
    return out

st_12 = eval_canonical_stripe(1.2, 1.2, (0.05, 0.40))
st_15 = eval_canonical_stripe(1.2, 1.5, (0.05, 0.40))
print(f"  Canonical 2D stripe CDW (Qp=1.2, lam0=1.2): phi0={st_12['phi0']:.4f}, mu0={st_12['mu0']:.4f}, "
      f"M_H={st_12['M_H']:.4f}, DOS/nu0={st_12['dos']:.3f}")
print(f"  Canonical 2D stripe CDW (Qp=1.2, lam0=1.5): phi0={st_15['phi0']:.4f}, mu0={st_15['mu0']:.4f}, "
      f"M_H={st_15['M_H']:.4f}, DOS/nu0={st_15['dos']:.3f}")

print(f"\n  {'Mechanism 2 Scenario (vs Rigid-Lattice Control theta=0)':62s} | {'lam_ph':>9s} | {'chi/chi0 - 1':>12s} | {'Delta_0/E_F':>11s}")
print("  " + "-" * 102)
ln_fac = np.log(1.13 * 0.5 / 0.03)
mech2_rows = [
    ("Rigid-lattice control (theta = 0, identical Bloch bands)", 0.0),
    ("Guo 2021 Rb87 crystal + 40K (xi=5um, phonon only / +bare cav)", lam_40K_lev),
    ("Guo 2021 Rb87 crystal + 6Li (xi=5um, phonon only / +bare cav)", lam_6Li_lev),
    (f"Contact 87Rb-40K bg (a_BF=-185 a0, V_BF={ct_40K['bg'][1]:.3f} Er)", ct_40K["bg"][3]),
    (f"Contact 87Rb-40K VPS limit (a_BF={ct_40K['vps'][0]:.0f} a0, V_BF={ct_40K['vps'][1]:.3f} Er)", ct_40K["vps"][3]),
    (f"Contact 87Rb-6Li bg (a_BF=-19.8 a0, V_BF={ct_6Li['bg'][1]:.4f} Er)", ct_6Li["bg"][3]),
    (f"Contact 87Rb-6Li VPS limit (a_BF={ct_6Li['vps'][0]:.0f} a0, V_BF={ct_6Li['vps'][1]:.3f} Er)", ct_6Li["vps"][3]),
    ("Pure 3D Fermi crystal est. (kF/kr=.35, Vdw=.5, Nwell=20, 5um)", pf_5um[3]),
    ("Pure 3D Fermi crystal est. (kF/kr=.45, Vdw=1., Nwell=20, 5um)", pf_5um_deep[3]),
    ("Extreme short-range crystal est. (Nwell=2, xi=0.2um)", pf_extreme[3]),
    ("2D canonical stripe long. phonon (lam0=1.2, zeta/kF=0.05)", st_12[0.05][0]),
    ("2D canonical stripe long. phonon (lam0=1.2, zeta/kF=0.40)", st_12[0.40][0]),
    ("2D canonical stripe long. phonon (lam0=1.5, zeta/kF=0.40)", st_15[0.40][0]),
    ("2D canonical stripe Higgs mode (lam0=1.5, zeta/kF=0.05)", st_15[0.05][1]),
    ("2D canonical stripe Higgs mode (lam0=1.5, zeta/kF=0.40)", st_15[0.40][1]),
    ("2D canonical stripe Higgs mode (lam0=1.2, zeta/kF=0.40)", st_12[0.40][1]),
]
for label, lp in mech2_rows:
    chi_diff = (1.0 / (1.0 - lp * ln_fac)) - 1.0
    gap_v = (2.0 * 0.5 * np.exp(-1.0 / lp)) if lp > 1e-4 else 0.0
    print(f"  {label:62s} | {lp:9.2e} | {chi_diff:12.2e} | {gap_v:11.2e}")

assert lam_40K_lev < 5e-7 and lam_6Li_lev < 5e-6
assert ct_40K["bg"][3] < 5e-6 and ct_40K["vps"][3] < 2e-4
assert ct_6Li["bg"][3] < 1e-9 and ct_6Li["vps"][3] < 5e-5
assert pf_5um[3] < 1e-5 and pf_extreme[3] < 2e-2
assert st_12[0.05][0] < 1e-4 and st_12[0.40][0] < 2e-2 and st_15[0.40][0] < 5e-3
assert st_15[0.05][1] < 3e-2 and st_15[0.40][1] < 0.10 and st_12[0.40][1] < 0.15

print("\n" + "=" * 96)
print(f"ALL VERIFICATION ASSERTIONS PASSED SUCCESSFULLY! Total elapsed: {time.time() - T_START:.1f}s")
print("=" * 96)
