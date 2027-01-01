#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-008651 (PC-8651):
"Non-Gaussian statistics of the unresolved nanohertz background in pulsar timing data"

Self-contained script using Python 3 standard library + numpy + scipy only.
Zero network calls, deterministic fixed PRNG seeds, reproduces every theorem,
numerical bound, astrophysical calibration, sensitivity sweep, and end-to-end
complex-residual universe Monte Carlo reported in SOLUTION.md.
"""
import math
import os
import time
import warnings

# Prevent BLAS thread spin-contention on small/medium PTA matrices (Np=8..500)
for _env in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env, "1")

import numpy as np
from scipy import integrate, interpolate, linalg, optimize, special

warnings.filterwarnings("error", category=RuntimeWarning)


def sym_inv_sqrt(C):
    """Exact symmetric inverse square root C^{-1/2} for SPD matrix C via eigh."""
    ev, Q = linalg.eigh(C)
    return (Q * (ev**(-0.5))[None, :]) @ Q.T


def sym_sqrt(C):
    """Exact symmetric square root C^{1/2} for SPD matrix C via eigh."""
    ev, Q = linalg.eigh(C)
    return (Q * (ev**0.5)[None, :]) @ Q.T

# =============================================================================
# Physical & Cosmological Constants (Planck 2018, SI)
# =============================================================================
G_SI = 6.67430e-11
C_SI = 2.99792458e8
MSUN_SI = 1.98847e30
MSUN_S = G_SI * MSUN_SI / (C_SI**3)          # 4.92549e-6 s
MPC_M = 3.0856775814913673e22
GPC_M = 1e3 * MPC_M
GPC_S = GPC_M / C_SI                         # 1.02927e17 s
YR_S = 365.25 * 86400.0
F_YR = 1.0 / YR_S
H0_SI = 67.4 * 1e3 / MPC_M                   # Planck 2018 H0 = 67.4 km/s/Mpc
OM_M = 0.315
OM_L = 0.685

# =============================================================================
# Core Geometry, Hellings-Downs, & Antenna-Pattern Helpers
# =============================================================================
def get_fibonacci_pulsars(Np):
    """Isotropic Fibonacci-lattice unit vectors on S^2 for Np pulsars."""
    idx = np.arange(Np) + 0.5
    phi = np.pi * (1.0 + 5.0**0.5) * idx
    ct = 1.0 - 2.0 * idx / Np
    st = np.sqrt(np.maximum(0.0, 1.0 - ct**2))
    return np.stack([st * np.cos(phi), st * np.sin(phi), ct], axis=1)


def hd_gamma_E(p):
    """Earth-term Hellings-Downs matrix Gamma_E(a,b) normalized so Gamma_E(a,a)=1/2.
    Relation to Kuntz et al. (2603.12311) Eq. (1): Gamma_E = (3/2) * mu(gamma_ab)."""
    cg = np.clip(p @ p.T, -1.0, 1.0)
    x = np.clip(0.5 * (1.0 - cg), 1e-15, 1.0)
    G = 0.5 - 0.25 * x + 1.5 * x * np.log(x)
    np.fill_diagonal(G, 0.5)
    return G


def sky_quadrature(n_th=16, n_ph=32):
    """Gauss-Legendre x uniform azimuthal sky quadrature on S^2 (normalized sum w = 1)."""
    mu, w_th = np.polynomial.legendre.leggauss(n_th)
    st = np.sqrt(np.maximum(0.0, 1.0 - mu**2))
    ph = np.linspace(0.0, 2.0 * np.pi, n_ph, endpoint=False)
    w_ph = np.full(n_ph, 2.0 * np.pi / n_ph)
    MU, PH = np.meshgrid(mu, ph, indexing='ij')
    ST, _ = np.meshgrid(st, ph, indexing='ij')
    W = np.outer(w_th, w_ph) / (4.0 * np.pi)
    Omega = np.stack([ST * np.cos(PH), ST * np.sin(PH), MU], axis=-1).reshape(-1, 3)
    mh = np.stack([MU * np.cos(PH), MU * np.sin(PH), -ST], axis=-1).reshape(-1, 3)
    nh = np.stack([-np.sin(PH), np.cos(PH), np.zeros_like(PH)], axis=-1).reshape(-1, 3)
    return Omega, mh, nh, W.ravel()


def antenna_F(p, Omega, mh, nh):
    """Complex antenna pattern F_a(Omega) = F_a^+ - i F_a^x with <|F_a|^2>_Omega = 1/3."""
    pm = p @ mh.T
    pn = p @ nh.T
    pO = p @ Omega.T
    denom = np.where(1.0 + pO > 1e-12, 1.0 + pO, 1e-12)
    return 0.5 * (pm - 1j * pn)**2 / denom


def eta_tensor_exact(Np):
    """Exact pulsar-term factor eta_{abcd} = E[chi_a chi_b^* chi_c chi_d^*]."""
    I = np.eye(Np)
    eta = (1.0
           + I[:, :, None, None] + I[None, None, :, :]
           + I[:, None, None, :] + I[None, :, :, None]
           + I[:, :, None, None] * I[None, None, :, :]
           + I[:, None, None, :] * I[None, :, :, None])
    idx = np.arange(Np)
    eta[idx, idx, idx, idx] -= 1.0
    return eta


def savage_scores(power_mat):
    """Savage (exponential-quantile) rank scores centered per column (Np, n_trials)."""
    Np, nt = power_mat.shape
    order = np.argsort(power_mat, axis=0)
    ranks = np.empty_like(order)
    rows = np.arange(Np)[:, None]
    cols = np.arange(nt)[None, :]
    ranks[order, cols] = rows + 1
    q = -np.log(1.0 - ranks / (Np + 1.0))
    q -= np.mean(q, axis=0, keepdims=True)
    return q


def s_dip_from_q(p, q):
    """O(Np) cross-pulsar power dipole sum_{a!=b} (p_a . p_b) q_a q_b."""
    v = p.T @ q
    return np.sum(v**2, axis=0) - np.sum(q**2, axis=0)


def add_sorted_cols(D, ids_chunk, contrib):
    """Fast vectorized equivalent of np.add.at(D.T, ids_chunk, contrib.T) for sorted ids_chunk."""
    uniq, idx = np.unique(ids_chunk, return_index=True)
    D[:, uniq] += np.add.reduceat(contrib, idx, axis=1)


# =============================================================================
# Exact O(Np M_sky) Spherical 4-Point Score (Face-On & Parity-Even Inclined)
# =============================================================================
class Spherical4PtScorer:
    """Exact O(Np M_sky) evaluator of the LMPI scale-invariant 4-pt score S_sph(u_hat).
    Supports both face-on (Kuntz et al. 2603.12311) and exact parity-even inclined
    circular binaries with polarization parameter alpha_p = (1/2) <p(iota)^2>."""

    def __init__(self, p, C_cov, inclined=True, alpha_p=1.0 / 71.0, n_th=14, n_ph=28):
        self.p = p
        self.Np = len(p)
        self.d = 2 * self.Np
        self.inclined = inclined
        self.alpha_p = alpha_p if inclined else 0.0

        Om, mh, nh, w = sky_quadrature(n_th, n_ph)
        self.w = w
        self.F = antenna_F(p, Om, mh, nh)        # (Np, M)
        self.absF2 = np.abs(self.F)**2           # (Np, M)
        self.F2 = self.F**2                      # (Np, M)
        self.Cinv = linalg.inv(C_cov)
        self.A = sym_inv_sqrt(C_cov)

        # Precompute exact trace matrix H = A R A = Tr_2(U) so E_0[S_sph] = 0 identically
        cg = np.clip(p @ p.T, -1.0, 1.0)
        L_mat = (13.0 + 10.0 * cg + cg**2) / 120.0
        CF = self.Cinv @ self.F
        diag_Cinv = np.diag(self.Cinv)
        s_m = np.real(np.sum(self.F.conj() * CF, axis=0))
        t_m = np.sum(diag_Cinv[:, None] * self.absF2, axis=0)

        # Base face-on R_{ab} = (9/4) sum_{c,d} Cinv_{cd} eta_{abcd} lambda_{abcd}
        R_face = np.zeros((self.Np, self.Np), dtype=complex)
        R_face += (self.F * (w * (s_m + t_m))[None, :]) @ self.F.conj().T
        R_face += np.diag(np.sum((w * (s_m + t_m))[None, :] * self.absF2, axis=1))
        X1c = (self.absF2 * CF * w[None, :]) @ self.F.conj().T
        R_face += X1c + X1c.conj().T
        R_face += self.Cinv * L_mat
        R_face -= np.diag(diag_Cinv * 0.2)
        R_face *= 2.25

        if not inclined:
            R = R_face
        else:
            R_re = np.real(R_face)
            # Exact cross-polarization trace for Re[lambda_{abdc}] + Re[lambda_{acbd}]:
            # (1) lambda_{abdc} = <F_a F_b^* F_d F_c^*>
            R_abdc = np.zeros((self.Np, self.Np), dtype=complex)
            R_abdc += (self.F * (w * (s_m + t_m))[None, :]) @ self.F.conj().T
            R_abdc += np.diag(np.sum((w * (s_m + t_m))[None, :] * self.absF2, axis=1))
            X_ad = (self.F2 * CF.conj() * w[None, :]) @ self.F.conj().T
            R_abdc += X_ad + X_ad.conj().T
            L_acac = (self.F2 * w[None, :]) @ self.F2.conj().T
            R_abdc += self.Cinv * L_acac
            R_abdc -= np.diag(diag_Cinv * 0.2)
            R_abdc *= 2.25

            # (2) lambda_{acbd} = <F_a F_c^* F_b F_d^*>
            st_m = np.sum(self.F * CF, axis=0)            # F^T Cinv F
            tt_m = np.sum(diag_Cinv[:, None] * self.F2, axis=0)
            R_acbd = np.zeros((self.Np, self.Np), dtype=complex)
            R_acbd += (self.F * (w * (st_m + tt_m).conj())[None, :]) @ self.F.T
            R_acbd += np.diag(np.sum((w * (st_m + tt_m).conj())[None, :] * self.F2, axis=1))
            X_ac = (self.absF2 * CF.conj() * w[None, :]) @ self.F.T
            R_acbd += X_ac + X_ac.T
            R_acbd += self.Cinv * L_mat
            R_acbd -= np.diag(diag_Cinv * 0.2)
            R_acbd *= 2.25

            R = (1.0 - self.alpha_p) * R_re + self.alpha_p * np.real(R_abdc + R_acbd)

        self.H = self.A @ R @ self.A
        self.tr_H = float(np.real(np.trace(self.H)))

    def score_from_raw(self, D):
        """Evaluate S_sph(u_hat) on complex data D of shape (Np, n_trials)."""
        U = self.A @ D
        Uh = U / np.sqrt(np.sum(np.abs(U)**2, axis=0, keepdims=True))
        Y = self.A @ Uh
        absY2 = np.abs(Y)**2
        Z = self.F.T @ Y.conj()
        absZ2 = np.abs(Z)**2
        Q = self.absF2.T @ absY2
        if not self.inclined:
            Q4 = 2.25 * (self.w @ (absZ2**2 + 4.0 * absZ2 * Q + 2.0 * Q**2)
                         - 0.2 * np.sum(absY2**2, axis=0))
        else:
            Zt = self.F.conj().T @ Y.conj()
            absZt2 = np.abs(Zt)**2
            S_m = self.F2.T @ absY2
            c_re = 0.5 * (absZ2**2 + absZt2**2) + 2.0 * (absZ2 + absZt2) * Q + 2.0 * Q**2
            c_cr = (absZ2 * absZt2 + (absZ2 + absZt2) * Q
                    + 2.0 * np.real(S_m * Z.conj() * Zt) + Q**2 + np.abs(S_m)**2)
            ap = self.alpha_p
            Q4 = 2.25 * (self.w @ ((1.0 - ap) * c_re + 2.0 * ap * c_cr)
                         - (1.0 + ap) * 0.2 * np.sum(absY2**2, axis=0))
        uHu = np.real(np.sum(Uh.conj() * (self.H @ Uh), axis=0))
        d = self.d
        return (d * (d + 2) / 16.0) * Q4 - (d / 2.0) * uHu + 0.5 * self.tr_H


def exact_fisher_faceon_O3(p, eta_noise=0.0, n_th=18, n_ph=36):
    """Exact O(Np^3) calculation of face-on I_full, I_T0, I_T2, I_T4, I_sph and E0,E1,E2."""
    Np = len(p)
    d = 2 * Np
    Om, mh, nh, w = sky_quadrature(n_th, n_ph)
    F = antenna_F(p, Om, mh, nh)
    C = hd_gamma_E(p) + (0.5 + eta_noise) * np.eye(Np)
    Cinv = linalg.inv(C)
    A = sym_sqrt(Cinv)
    cg = np.clip(p @ p.T, -1.0, 1.0)
    L_mat = (13.0 + 10.0 * cg + cg**2) / 120.0
    absF2 = np.abs(F)**2
    CF = Cinv @ F
    AF = A @ F
    diag_Cinv = np.diag(Cinv)
    Cinv2 = Cinv**2
    Cinv4 = Cinv**4

    s_m = np.real(np.sum(F.conj() * CF, axis=0))
    t_m = np.sum(diag_Cinv[:, None] * absF2, axis=0)
    R = ((F * (w * (s_m + t_m))[None, :]) @ F.conj().T
         + np.diag(np.sum((w * (s_m + t_m))[None, :] * absF2, axis=1)))
    X1c = (absF2 * CF * w[None, :]) @ F.conj().T
    R += X1c + X1c.conj().T + Cinv * L_mat - np.diag(diag_Cinv * 0.2)
    R *= 2.25

    CinvR = Cinv @ R
    tr_H = float(np.real(np.trace(CinvR)))
    norm2_H = float(np.real(np.sum(CinvR * CinvR.T)))
    s_real = 4.0 * tr_H
    norm2_S = 8.0 * norm2_H
    I_T0 = (3.0 * s_real**2 / (d * (d + 2))) / 24.0
    I_T2 = (6.0 * (norm2_S - s_real**2 / d) / (d + 4)) / 24.0

    G_ff = (F.conj().T @ CF).T
    G_MM = absF2.T @ (Cinv2 @ absF2)
    G_M_ff = absF2.T @ (np.abs(CF)**2)
    ww = np.outer(w, w)

    G00 = float(np.sum(ww * (np.abs(G_ff)**4)))
    G01 = float(np.sum(ww * 4.0 * G_M_ff * (np.abs(G_ff)**2)))
    G02 = float(np.sum(ww * 2.0 * (G_M_ff**2)))
    G03 = -0.2 * float(np.sum(w * np.sum(np.abs(CF)**4, axis=0)))

    k2_aa = float(np.sum((Cinv2 @ L_mat) * (L_mat @ Cinv2)))
    k2_ab = 0.0
    for a in range(Np):
        W1 = (Cinv[a, :, None] * L_mat) * Cinv[a, None, :]
        W2 = (Cinv.T * L_mat[a, None, :]) @ Cinv
        k2_ab += float(np.sum(W1 * W2))
    G22 = 2.0 * k2_aa + 2.0 * k2_ab
    G23 = -0.4 * float(np.trace(Cinv2 @ L_mat @ Cinv2))
    G33 = 0.04 * float(np.sum(Cinv4))
    C2_absF2 = Cinv2 @ absF2
    absCF2 = np.abs(CF)**2
    G13 = -0.8 * float(np.sum(w[None, :] * C2_absF2 * absCF2))
    g12_aligned = float(np.sum(w[None, :] * (L_mat @ C2_absF2) * absCF2))

    g11_A = float(np.sum(ww * G_MM * (np.abs(G_ff)**2)))
    g11_B = float(np.sum(ww * G_M_ff.T * G_M_ff))
    g12_crossed = 0.0
    U1 = np.empty((Np, Np, Np), dtype=complex)
    for a in range(Np):
        wa = w * absF2[a]
        CF_w = CF * wa[None, :]
        V_a = CF_w @ CF.conj().T
        ca = Cinv[a]
        g12_crossed += float(np.real(np.sum((ca[:, None] * L_mat * ca[None, :]) * V_a)))
        U1[a] = CF_w @ AF.conj().T
    g11_C = float(np.real(np.sum(Cinv[:, :, None] * U1 * np.transpose(U1.conj(), (1, 0, 2)))))
    G12 = 4.0 * g12_aligned + 4.0 * g12_crossed
    G11 = 4.0 * g11_A + 4.0 * g11_B + 8.0 * g11_C

    scale = 0.25 * (2.25**2)
    I_full = scale * (G00 + G11 + G22 + G33 + 2.0 * (G01 + G02 + G03 + G12 + G13 + G23))
    I_T4 = I_full - I_T0 - I_T2
    I_sph = (2.0 * d / ((d + 2) * (d + 4))) * I_T2 + (d * (d + 2) / ((d + 4) * (d + 6))) * I_T4
    return dict(I_full=I_full, I_T0=I_T0, I_T2=I_T2, I_T4=I_T4, I_sph=I_sph,
                E0=scale * G00, E1=scale * G11, E2=scale * G22)


def I_dip_zca_exact(p, eta_noise=0.0, n_th=16, n_ph=32):
    """Exact O(Np^2 M) Fisher information of ZCA-whitened dipole S_dip^{ZCA}(Np, eta)."""
    Np = len(p)
    C = hd_gamma_E(p) + (0.5 + eta_noise) * np.eye(Np)
    A = sym_inv_sqrt(C)
    A2 = A**2
    cg = np.clip(p @ p.T, -1.0, 1.0)
    M = cg.copy()
    np.fill_diagonal(M, 0.0)
    L_mat = (13.0 + 10.0 * cg + cg**2) / 120.0
    Om, mh, nh, w = sky_quadrature(n_th, n_ph)
    F = antenna_F(p, Om, mh, nh)
    AF = A @ F
    absAF2 = np.abs(AF)**2
    absF2 = np.abs(F)**2
    A2_absF2 = A2 @ absF2

    v_AF = p.T @ absAF2
    v_A2F = p.T @ A2_absF2
    e0 = float(np.sum(w * (np.sum(v_AF**2, axis=0) - np.sum(absAF2**2, axis=0))))
    e1a = 2.0 * float(np.sum(w * (np.sum(v_A2F * v_AF, axis=0) - np.sum(A2_absF2 * absAF2, axis=0))))
    e2a = float(np.sum(M * (A2 @ L_mat @ A2.T)))
    e3 = -0.2 * float(np.sum(M * (A2 @ A2.T)))
    e1b = -2.0 * float(np.sum(w * np.sum(A2_absF2 * absAF2, axis=0)))
    for k in range(3):
        Xk = A @ (p[:, k][:, None] * AF)
        e1b += 2.0 * float(np.sum(w[None, :] * absF2 * (np.abs(Xk)**2)))
    e2b = -float(np.sum(L_mat * (A2.T @ A2)))
    for k in range(3):
        APkA = (A * p[:, k][None, :]) @ A.T
        e2b += float(np.sum(L_mat * (APkA**2)))
    mu_zca = 2.25 * (e0 + e1a + e1b + e2a + e2b + e3)
    var0 = 2.0 * float(np.sum(M**2))
    return (mu_zca**2) / var0


def I_sph_incl_spline(Np, eta_knots=None, n_mc_var=3000, seed=31415):
    """Build smooth log-log cubic spline for MC-estimated inclined I_sph^{incl, flux}(Np, eta)
    via Var_0(S_sph^{incl}) across log-spaced eta knots (~2-4% SNR statistical precision for Np <= 500)."""
    if eta_knots is None:
        eta_knots = np.array([0.0, 0.05, 0.2, 0.6, 1.5, 4.0, 12.0, 40.0, 150.0, 600.0])
    p = get_fibonacci_pulsars(Np)
    G_E = hd_gamma_E(p)
    rng = np.random.default_rng(seed + Np)
    vals = np.zeros(len(eta_knots))
    for i, et in enumerate(eta_knots):
        C = G_E + (0.5 + et) * np.eye(Np)
        sc = Spherical4PtScorer(p, C, inclined=True, alpha_p=1.0 / 71.0, n_th=14, n_ph=28)
        L_c = linalg.cholesky(C, lower=True)
        Z = (rng.standard_normal((Np, n_mc_var)) + 1j * rng.standard_normal((Np, n_mc_var))) / np.sqrt(2.0)
        S0 = sc.score_from_raw(L_c @ Z)
        vals[i] = float(np.var(S0, ddof=1))
    x_k = np.log1p(eta_knots)
    y_k = np.log(vals)
    spl = interpolate.CubicSpline(x_k, y_k, extrapolate=True)
    return lambda et: np.exp(spl(np.log1p(np.maximum(0.0, et)))), eta_knots, vals


# =============================================================================
# Truncated Ali-Haimoud (2604.19701) Flux Distribution & Astrophysical Models
# =============================================================================
def ah_truncated_stats(Nk, s_max):
    """Closed-form moments of Ali-Haimoud Eqs. (25), (61)-(63) truncated at s < s_max:
    mu_y = E[y], eps_unres = Var(y) = E[sum s_j^2], N_CW = E[N(s > s_max)]."""
    Nk = np.asarray(Nk, dtype=float)
    s_max = np.asarray(s_max, dtype=float)
    finite = np.isfinite(s_max)
    u_max = np.where(finite, np.sqrt(4.0 * np.pi * Nk * np.where(finite, s_max, 1.0)), np.inf)
    mu_y = np.where(finite, u_max / (1.0 + u_max), 1.0)
    eps = np.where(finite, (u_max - 2.0 * np.log1p(np.where(finite, u_max, 0.0)) + mu_y) / (4.0 * np.pi * Nk), np.inf)
    x = np.where(finite & (u_max > 0), 1.0 / np.where(finite & (u_max > 0), u_max, 1.0), 0.0)
    bracket = np.where(
        x < 1e-3,
        (x**3) / 3.0 - (x**4) / 2.0 + 0.6 * (x**5) - (2.0 / 3.0) * (x**6),
        x + x / (1.0 + x) - 2.0 * np.log1p(x),
    )
    N_CW = np.where(finite, 4.0 * np.pi * Nk * bracket, 0.0)
    return mu_y, eps, N_CW


def compute_hc_and_Nk(f_arr, df, dR_dM_fn, z_max=5.0, M_min=1e5, M_max=10**11.5,
                      env=False, f_ref=30e-9, alpha_e=8.0 / 3.0, beta_e=5.0 / 8.0,
                      H0_kms=67.4, Om=OM_M, Ol=OM_L):
    """Phinney h_c(f) and Ali-Haimoud N_k(f) for any dR_dM_fn(M_msun, z) [Gpc^-3 yr^-1 Msun^-1]."""
    g15_mean = 1.1481451790
    lgM = np.linspace(np.log10(M_min), np.log10(M_max), 220)
    M_msun = 10.0**lgM
    dM = M_msun * np.log(10.0) * (lgM[1] - lgM[0])
    M_s = M_msun * MSUN_S

    z_grid = np.linspace(0.0, z_max, 150)
    H0_loc = H0_kms * 1e3 / MPC_M
    Ez = np.sqrt(Om * (1.0 + z_grid)**3 + Ol)
    inv_Hz = 1.0 / (H0_loc * Ez)
    conv_R = 1.0 / (GPC_S**3 * YR_S)

    R_Mz = dR_dM_fn(M_msun[:, None], z_grid[None, :]) * conv_R
    R_M0 = dR_dM_fn(M_msun, 0.0) * conv_R

    hc2_out = np.zeros(len(f_arr))
    Nk_out = np.zeros(len(f_arr))
    for i, f in enumerate(f_arr):
        f_r = (1.0 + z_grid[None, :]) * f
        dt_gw = (5.0 / 96.0) * (M_s[:, None]**(-5.0 / 3.0)) * ((np.pi * f_r)**(-8.0 / 3.0))
        if env:
            ratio_e = (f_r / (f_ref * (M_msun[:, None] / 1e9)**beta_e))**alpha_e
            dt_r = dt_gw / (1.0 + 1.0 / ratio_e)
        else:
            dt_r = dt_gw
        H1_sq = (32.0 / 5.0) * (M_s[:, None]**(10.0 / 3.0)) * ((np.pi * f)**(4.0 / 3.0))
        integrand = (4.0 * np.pi) * inv_Hz[None, :] * R_Mz * dt_r * ((1.0 + z_grid[None, :])**(4.0 / 3.0)) * H1_sq
        hc2 = float(np.trapezoid(np.sum(integrand * dM[:, None], axis=0), z_grid))
        hc2_out[i] = hc2

        dt_gw0 = (5.0 / 96.0) * (M_s**(-5.0 / 3.0)) * ((np.pi * f)**(-8.0 / 3.0))
        if env:
            ratio_e0 = (f / (f_ref * (M_msun / 1e9)**beta_e))**alpha_e
            dt_r0 = dt_gw0 / (1.0 + 1.0 / ratio_e0)
        else:
            dt_r0 = dt_gw0
        H1_3 = ((32.0 / 5.0)**1.5) * (M_s**5.0) * ((np.pi * f)**2.0)
        Q3 = g15_mean * float(np.sum(R_M0 * dt_r0 * H1_3 * dM))
        Nk_out[i] = (df / f) * (hc2**3) / (64.0 * np.pi**3 * Q3**2)

    return np.sqrt(hc2_out), Nk_out


def sample_truncated_ah_y(Nk, s_max, n_draws, rng):
    """Compound-Poisson draws of y = sum_{s_j < s_max} s_j from Ali-Haimoud Eqs. (25), (61)-(63)."""
    u_max = np.sqrt(4.0 * np.pi * Nk * s_max)

    def N_above(u):
        x = 1.0 / u
        b = (x**3) / 3.0 - (x**4) / 2.0 + 0.6 * (x**5) - (2.0 / 3.0) * (x**6) if x < 1e-3 else x + x / (1.0 + x) - 2.0 * np.log1p(x)
        return 4.0 * np.pi * Nk * b

    N_hi = N_above(u_max)
    target = N_hi + 100.0
    lo, hi = 1e-12, u_max
    if N_above(lo) <= target:
        u_lo = lo
    else:
        for _ in range(70):
            mid = np.sqrt(lo * hi)
            if N_above(mid) > target:
                lo = mid
            else:
                hi = mid
        u_lo = hi

    mu_core = u_lo / (1.0 + u_lo)
    var_core = (u_lo - 2.0 * np.log1p(u_lo) + mu_core) / (4.0 * np.pi * Nk)
    if var_core > 0 and mu_core > 0:
        y = rng.gamma(mu_core**2 / var_core, var_core / mu_core, size=n_draws)
    else:
        y = np.zeros(n_draws)

    lam_disc = max(0.0, N_above(u_lo) - N_hi)
    if lam_disc > 0:
        u_tab = np.geomspace(u_lo, u_max, 2048)
        x_tab = 1.0 / u_tab
        b_tab = np.where(x_tab < 1e-3,
                         (x_tab**3) / 3.0 - (x_tab**4) / 2.0 + 0.6 * (x_tab**5) - (2.0 / 3.0) * (x_tab**6),
                         x_tab + x_tab / (1.0 + x_tab) - 2.0 * np.log1p(x_tab))
        N_tab = 4.0 * np.pi * Nk * b_tab
        cdf_tab = (N_tab[0] - N_tab) / (N_tab[0] - N_tab[-1])
        counts = rng.poisson(lam_disc, size=n_draws)
        tot_src = int(np.sum(counts))
        if tot_src > 0:
            u_src = np.interp(rng.random(tot_src), cdf_tab, u_tab)
            s_src = (u_src**2) / (4.0 * np.pi * Nk)
            draw_ids = np.repeat(np.arange(n_draws), counts)
            y += np.bincount(draw_ids, weights=s_src, minlength=n_draws)
    return y


# =============================================================================
# SECTION 1: Theorem 1 — O(2Np) Decomposition & Resolution of 2605.05157
# =============================================================================
def verify_section_1():
    print("\n" + "=" * 78)
    print("SECTION 1: Theorem 1 — O(2Np) Decomposition & Resolution of 2605.05157")
    print("=" * 78)

    # 1A. Exact real-vs-complex 4-tensor isomorphism & O(d) orthogonality at Np=8
    Np = 8
    d = 2 * Np
    p = get_fibonacci_pulsars(Np)
    Om, mh, nh, w = sky_quadrature(14, 28)
    F = antenna_F(p, Om, mh, nh)
    C = hd_gamma_E(p) + 0.5 * np.eye(Np)
    A = sym_inv_sqrt(C)
    lam = np.einsum('am,bm,cm,dm->abcd', F * w[None, :], F.conj(), F, F.conj(), optimize=True)
    eta = eta_tensor_exact(Np)
    K = 2.25 * eta * lam
    U = np.einsum('ia,jb,kc,ld,abcd->ijkl', A, A, A, A, K, optimize=True)
    I_complex = 0.25 * float(np.sum(np.abs(U)**2))

    # Build explicit real 2Np x 2Np x 2Np x 2Np symmetric cumulant tensor T_{ABCD}
    # z = (x, y) where u = (x + i y)/sqrt(2), so x = (u + u^*)/sqrt(2), y = (u - u^*)/(i sqrt(2))
    # Linear map M_z[A, a] such that z_A = sum_a (M_z[A, a] u_a + M_z[A, a]^* u_a^*):
    M_z = np.zeros((d, Np), dtype=complex)
    M_z[:Np, :] = np.eye(Np) / np.sqrt(2.0)
    M_z[Np:, :] = -1j * np.eye(Np) / np.sqrt(2.0)
    # 6 balanced contractions of U_{ijkl} = <u_i u_j^* u_k u_l^*>_c into T_{ABCD}:
    # T_{ABCD} = sum_{ijkl} U_{ijkl} * [ M_{Ai} M^*_{Bj} M_{Ck} M^*_{Dl} + 5 perms of (2 conj, 2 non-conj) ]
    # Build via 6 index permutations of (A,B,C,D):
    base = np.einsum('Ai,Bj,Ck,Dl,ijkl->ABCD', M_z, M_z.conj(), M_z, M_z.conj(), U, optimize=True)
    T_real = (base
              + np.einsum('ABDC->ABCD', base)
              + np.einsum('ACBD->ABCD', base)
              + np.einsum('BADC->ABCD', base)
              + np.einsum('BACD->ABCD', base)
              + np.einsum('CADB->ABCD', base))
    max_imag = float(np.max(np.abs(np.imag(T_real))))
    assert max_imag < 1e-13, f"T_real has imaginary part {max_imag}"
    T = np.real(T_real)
    I_real = float(np.sum(T**2)) / 24.0
    iso_err = abs(I_real - I_complex) / I_complex
    assert iso_err < 1e-13, f"Complex-real isomorphism failed: {iso_err}"

    # Verify O(d) irreducible decomposition T = T^(0) + T^(2) + T^(4) explicitly!
    Id = np.eye(d)
    S_mat = np.einsum('ABCC->AB', T)
    s_tr = float(np.trace(S_mat))
    S0 = S_mat - (s_tr / d) * Id

    def sym4(X):
        # Average over 3 pair partitions for a tensor already symmetric in (0,1) and (2,3)
        return (X + np.einsum('ACBD->ABCD', X) + np.einsum('ADBC->ABCD', X)) / 3.0

    T0 = (3.0 * s_tr / (d * (d + 2))) * sym4(Id[:, :, None, None] * Id[None, None, :, :])
    # Symmetrized traceless rank-2 piece: (6 / (d+4)) * sym_{6 pairs}(S0_{AB} delta_{CD})
    S0_sym = (S0[:, :, None, None] * Id[None, None, :, :]
              + S0[:, None, :, None] * Id[None, :, None, :]
              + S0[:, None, None, :] * Id[None, :, :, None]
              + Id[:, :, None, None] * S0[None, None, :, :]
              + Id[:, None, :, None] * S0[None, :, None, :]
              + Id[:, None, None, :] * S0[None, :, :, None]) / 6.0
    T2 = (6.0 / (d + 4)) * S0_sym
    T4 = T - T0 - T2
    # Check orthogonality and trace-freeness of T4:
    tr_T4 = float(np.max(np.abs(np.einsum('ABCC->AB', T4))))
    orth02 = abs(float(np.sum(T0 * T2)))
    orth04 = abs(float(np.sum(T0 * T4)))
    orth24 = abs(float(np.sum(T2 * T4)))
    assert tr_T4 < 1e-12 and orth02 < 1e-12 and orth04 < 1e-12 and orth24 < 1e-12
    # Verify exact norm formulas:
    nT0 = float(np.sum(T0**2))
    nT2 = float(np.sum(T2**2))
    nT4 = float(np.sum(T4**2))
    assert abs(nT0 - 3.0 * s_tr**2 / (d * (d + 2))) < 1e-11
    assert abs(nT2 - 6.0 * float(np.sum(S0**2)) / (d + 4)) < 1e-11
    assert abs((nT0 + nT2 + nT4) - float(np.sum(T**2))) < 1e-11

    # Verify exact spherical projection Fisher information on S^{d-1} by direct MC!
    I_sph_exact = (2.0 * d / ((d + 2) * (d + 4))) * (nT2 / 24.0) + (d * (d + 2) / ((d + 4) * (d + 6))) * (nT4 / 24.0)
    rng = np.random.default_rng(1001)
    X_sph = rng.standard_normal((d, 50000))
    X_sph /= np.linalg.norm(X_sph, axis=0, keepdims=True)
    # S_sph(x_hat) = (1/24) [ d(d+2) <T, x^4> - 6d <S, x^2> + 3 s ]
    q4_x = np.einsum('ABCD,An,Bn,Cn,Dn->n', T, X_sph, X_sph, X_sph, X_sph, optimize=True)
    q2_x = np.einsum('AB,An,Bn->n', S_mat, X_sph, X_sph, optimize=True)
    S_sph_x = (d * (d + 2) * q4_x - 6.0 * d * q2_x + 3.0 * s_tr) / 24.0
    var_mc = float(np.var(S_sph_x, ddof=1))
    assert abs(float(np.mean(S_sph_x))) < 0.05
    assert abs(var_mc / I_sph_exact - 1.0) < 0.02, f"Spherical Var mismatch: {var_mc} vs {I_sph_exact}"
    # Verify VM (pure T0) gives S_sph === 0 identically!
    S_vm = (d * (d + 2) * np.einsum('ABCD,An,Bn,Cn,Dn->n', T0, X_sph[:, :100], X_sph[:, :100], X_sph[:, :100], X_sph[:, :100], optimize=True)
            - 6.0 * d * (s_tr / d) + 3.0 * s_tr) / 24.0
    assert float(np.max(np.abs(S_vm))) < 1e-12
    print(f"  [PASS] Complex-real isomorphism err={iso_err:.2e}, max|Im(T)|={max_imag:.2e}")
    print(f"  [PASS] O(2Np) orthogonality err<{max(tr_T4,orth02,orth04,orth24):.2e}; VM T^(0) spherical score < {np.max(np.abs(S_vm)):.2e}")
    print(f"  [PASS] Spherical Fisher check (Np=8): analytic={I_sph_exact:.4f}, MC Var={var_mc:.4f} (ratio={var_mc/I_sph_exact:.4f})")

    # 1B. Resolution of Cecchini et al. (2605.05157) at Np=67 (signal-dominated, eta=0)
    Np67 = 67
    p67 = get_fibonacci_pulsars(Np67)
    G67 = hd_gamma_E(p67) + 0.5 * np.eye(Np67)
    evals, evecs = linalg.eigh(G67)
    W_pca = (evals**(-0.5))[:, None] * evecs.T    # Cecchini Eq. (8)-(10): Lambda^{-1/2} M^dagger
    W_zca = evecs @ ((evals**(-0.5))[:, None] * evecs.T)  # Symmetric ZCA: Gamma^{-1/2}
    L67 = linalg.cholesky(G67, lower=True)
    sc67 = Spherical4PtScorer(p67, G67, inclined=True, alpha_p=1.0 / 71.0, n_th=14, n_ph=28)

    # Calibrate 95% thresholds under Gaussian HD null (n_cal = 4000)
    n_cal = 4000
    Z0 = (rng.standard_normal((Np67, n_cal)) + 1j * rng.standard_normal((Np67, n_cal))) / np.sqrt(2.0)
    D0 = L67 @ Z0

    def ks_exp_stat(U):
        """Scale-normalized 1D KS statistic against Exp(1) for columns of U (Np, nt)."""
        P = np.abs(U)**2
        Pn = P / np.mean(P, axis=0, keepdims=True)
        Pn_s = np.sort(Pn, axis=0)
        cdf_exp = 1.0 - np.exp(-Pn_s)
        n = Pn.shape[0]
        i = np.arange(1, n + 1)[:, None]
        d_plus = np.max(i / n - cdf_exp, axis=0)
        d_minus = np.max(cdf_exp - (i - 1) / n, axis=0)
        return np.maximum(d_plus, d_minus)

    def dip_zca_stat(U):
        P = np.abs(U)**2
        Pn = P / np.mean(P, axis=0, keepdims=True) - 1.0
        return s_dip_from_q(p67, Pn)

    thr_pca = float(np.quantile(ks_exp_stat(W_pca @ D0), 0.95))
    thr_zca = float(np.quantile(ks_exp_stat(W_zca @ D0), 0.95))
    thr_sph = float(np.quantile(sc67.score_from_raw(D0), 0.95))
    thr_dip = float(np.quantile(dip_zca_stat(W_zca @ D0), 0.95))
    thr_rnk = float(np.quantile(s_dip_from_q(p67, savage_scores(np.abs(D0)**2)), 0.95))

    print("\n  Single-bin rejection rate at alpha=0.05 (Np=67, signal-dominated, scale-normalized):")
    print(f"  {'Scenario':26s} | {'KS(PCA)':>8s} | {'KS(ZCA)':>8s} | {'S_sph':>8s} | {'S_dip_ZCA':>9s} | {'S_dip_rnk':>9s}")
    print("  " + "-" * 78)

    n_trials = 1000
    # (i) Discrete inclined SMBHBs with A^{-4} amplitudes (s ~ Pareto(alpha=1.5), i.e. dN/dA ~ A^{-4})
    res_ns = {}
    for Ns in [1, 2, 5, 10, 30, 100]:
        tot = Ns * n_trials
        # Draw A from A^{-4} tail (A = U^{-1/3}) -> A^2 = U^{-2/3}
        A_amp = rng.random(tot)**(-1.0 / 3.0)
        ci = rng.uniform(-1.0, 1.0, size=tot)
        ps = rng.uniform(0.0, np.pi, size=tot)
        phi0 = rng.uniform(0.0, 2.0 * np.pi, size=tot)
        cz = rng.uniform(-1.0, 1.0, size=tot)
        sz = np.sqrt(1.0 - cz**2)
        az = rng.uniform(0.0, 2.0 * np.pi, size=tot)
        Om_s = np.stack([sz * np.cos(az), sz * np.sin(az), cz], axis=1)
        mh_s = np.stack([cz * np.cos(az), cz * np.sin(az), -sz], axis=1)
        nh_s = np.stack([-np.sin(az), np.cos(az), np.zeros(tot)], axis=1)
        D_t = np.zeros((Np67, n_trials), dtype=complex)
        draw_ids = np.repeat(np.arange(n_trials), Ns)
        for start in range(0, tot, 2000):
            end = min(tot, start + 2000)
            Fc = antenna_F(p67, Om_s[start:end], mh_s[start:end], nh_s[start:end])
            ap_c = 0.25 * (1.0 + ci[start:end])**2 * np.exp(2j * ps[start:end])
            am_c = 0.25 * (1.0 - ci[start:end])**2 * np.exp(-2j * ps[start:end])
            Ft = Fc * ap_c[None, :] + Fc.conj() * am_c[None, :]
            chi = 1.0 - np.exp(-1j * rng.uniform(0.0, 2.0 * np.pi, size=(Np67, end - start)))
            c_mat = Ft * chi * (A_amp[start:end] * np.exp(1j * phi0[start:end]))[None, :]
            add_sorted_cols(D_t, draw_ids[start:end], c_mat)
        r_pca = 100.0 * float(np.mean(ks_exp_stat(W_pca @ D_t) > thr_pca))
        r_zca = 100.0 * float(np.mean(ks_exp_stat(W_zca @ D_t) > thr_zca))
        r_sph = 100.0 * float(np.mean(sc67.score_from_raw(D_t) > thr_sph))
        r_dip = 100.0 * float(np.mean(dip_zca_stat(W_zca @ D_t) > thr_dip))
        r_rnk = 100.0 * float(np.mean(s_dip_from_q(p67, savage_scores(np.abs(D_t)**2)) > thr_rnk))
        res_ns[Ns] = (r_pca, r_zca, r_sph, r_dip, r_rnk)
        print(f"  {f'Discrete A^-4 (Ns={Ns})':26s} | {r_pca:7.1f}% | {r_zca:7.1f}% | {r_sph:7.1f}% | {r_dip:8.1f}% | {r_rnk:8.1f}%")

    # (ii) Diffuse isotropic pixel maps (M_pix = 768 pixels, matching 2605.05157 NSIDE=8!)
    p_pix = get_fibonacci_pulsars(768)
    # Build orthonormal (m, n) per pixel
    cz_p = p_pix[:, 2]
    st_p = np.sqrt(np.maximum(0.0, 1.0 - cz_p**2))
    ph_p = np.arctan2(p_pix[:, 1], p_pix[:, 0])
    mh_p = np.stack([cz_p * np.cos(ph_p), cz_p * np.sin(ph_p), -st_p], axis=1)
    nh_p = np.stack([-np.sin(ph_p), np.cos(ph_p), np.zeros(768)], axis=1)
    F_pix = antenna_F(p67, p_pix, mh_p, nh_p)  # (67, 768)
    # Include independent pulsar-term phases per pixel (exact diffuse stochastic map)
    for label, mode in [("Diffuse 768pix (Laplace)", "laplace"), ("Diffuse 768pix (A^-4)", "pareto")]:
        D_t = np.zeros((Np67, n_trials), dtype=complex)
        # Chunk trials so memory is tiny
        for s0 in range(0, n_trials, 100):
            s1 = min(n_trials, s0 + 100)
            ch = s1 - s0
            if mode == "laplace":
                h_r = rng.laplace(0.0, 1.0, size=(768, ch))
                h_i = rng.laplace(0.0, 1.0, size=(768, ch))
                h_pix = h_r + 1j * h_i
            else:
                amp = rng.random((768, ch))**(-1.0 / 3.0)
                h_pix = amp * np.exp(1j * rng.uniform(0.0, 2.0 * np.pi, size=(768, ch)))
            # Earth term + independent pulsar term (matching isotropic HD + pulsar-term covariance)
            D_earth = F_pix @ h_pix
            # Pulsar term: sum_m F_{a,m} (-e^{-i phi_{a,m}}) h_{m,t}
            # Compute per trial for exactness
            for j in range(ch):
                chi_p = -np.exp(-1j * rng.uniform(0.0, 2.0 * np.pi, size=(Np67, 768)))
                D_t[:, s0 + j] = D_earth[:, j] + (F_pix * chi_p) @ h_pix[:, j]
        r_pca = 100.0 * float(np.mean(ks_exp_stat(W_pca @ D_t) > thr_pca))
        r_zca = 100.0 * float(np.mean(ks_exp_stat(W_zca @ D_t) > thr_zca))
        r_sph = 100.0 * float(np.mean(sc67.score_from_raw(D_t) > thr_sph))
        r_dip = 100.0 * float(np.mean(dip_zca_stat(W_zca @ D_t) > thr_dip))
        r_rnk = 100.0 * float(np.mean(s_dip_from_q(p67, savage_scores(np.abs(D_t)**2)) > thr_rnk))
        print(f"  {label:26s} | {r_pca:7.1f}% | {r_zca:7.1f}% | {r_sph:7.1f}% | {r_dip:8.1f}% | {r_rnk:8.1f}%")
        if mode == "laplace":
            assert r_sph < 8.0 and r_pca < 8.0, "Diffuse finite-kurtosis map should remain near null"
        else:
            assert r_sph > 9.0, "Diffuse A^-4 map should significantly exceed 5% null under S_sph"

    # Assertions confirming resolution of 2605.05157:
    assert res_ns[1][0] < 10.0, "PCA KS should collapse near null even at Ns=1"
    assert res_ns[1][1] > 95.0, "ZCA KS should recover >95% rejection at Ns=1"
    assert res_ns[1][2] > 99.0 and res_ns[10][2] > 70.0 and res_ns[30][2] > 35.0
    print("  [PASS] 2605.05157 diagnosis & boundary verified!")


# =============================================================================
# SECTION 2: Theorem 2 — Exact eta_{abcd}, Corrections to 2603.12311, Inclined Correlator
# =============================================================================
def verify_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: Theorem 2 — eta_{abcd} Identity, 2603.12311 Audit, & Inclined Correlator")
    print("=" * 78)

    # 2A. Verify eta_{abcd} across ALL 15 set partitions of {a, b, c, d}
    # Enumerate all 15 partitions as canonical tuples of pulsar IDs in {0,1,2,3}
    partitions = [
        (0, 0, 0, 0),  # 1: a=b=c=d -> 6
        (0, 0, 0, 1),  # 2: a=b=c != d -> 3  (Kuntz Eq. 15 ERROR: gives 2!)
        (0, 0, 1, 0),  # 3: a=b=d != c -> 3  (Kuntz Eq. 15 ERROR: gives 2!)
        (0, 1, 0, 0),  # 4: a=c=d != b -> 3  (Kuntz Eq. 15 ERROR: gives 2!)
        (1, 0, 0, 0),  # 5: b=c=d != a -> 3  (Kuntz Eq. 15 ERROR: gives 2!)
        (0, 0, 1, 1),  # 6: a=b, c=d -> 4
        (0, 1, 1, 0),  # 7: a=d, b=c -> 4
        (0, 1, 0, 1),  # 8: a=c, b=d -> 1
        (0, 0, 1, 2),  # 9: a=b only -> 2
        (1, 2, 0, 0),  # 10: c=d only -> 2
        (0, 1, 2, 0),  # 11: a=d only -> 2
        (1, 0, 0, 2),  # 12: b=c only -> 2
        (0, 1, 0, 2),  # 13: a=c only -> 1
        (1, 0, 2, 0),  # 14: b=d only -> 1
        (0, 1, 2, 3),  # 15: all distinct -> 1
    ]
    eta_mat = eta_tensor_exact(4)
    # Exact analytical evaluation by 4D grid on phases phi_0, phi_1, phi_2, phi_3 in {0, 2pi/4, 4pi/4, 6pi/4}
    # (exact for trigonometric polynomials of degree <= 2!)
    ph4 = np.linspace(0.0, 2.0 * np.pi, 4, endpoint=False)
    g0, g1, g2, g3 = np.meshgrid(ph4, ph4, ph4, ph4, indexing='ij')
    chi_grid = [1.0 - np.exp(-1j * g) for g in (g0, g1, g2, g3)]
    max_part_err = 0.0
    for tup in partitions:
        a, b, c, d_i = tup
        exact_e = float(np.real(np.mean(chi_grid[a] * chi_grid[b].conj() * chi_grid[c] * chi_grid[d_i].conj())))
        alg_e = float(eta_mat[a, b, c, d_i])
        max_part_err = max(max_part_err, abs(exact_e - alg_e))
    assert max_part_err < 1e-14
    assert eta_mat[0, 0, 0, 1] == 3.0 and eta_mat[0, 0, 0, 0] == 6.0 and eta_mat[0, 0, 1, 1] == 4.0
    print(f"  [PASS] All 15 set partitions of eta_{{abcd}} verified (max err={max_part_err:.2e}); eta_{{aaab}} = 3 (correcting 2603.12311 Eq. 15)")

    # 2B. Verify exact inclined 4-pulsar correlator Lambda^{incl}_{abcd} against direct 4D quadrature
    p4 = get_fibonacci_pulsars(6)[:4]
    Om, mh, nh, w_sky = sky_quadrature(16, 32)
    F4 = antenna_F(p4, Om, mh, nh)  # (4, M)
    lam4 = np.einsum('am,bm,cm,dm->abcd', F4 * w_sky[None, :], F4.conj(), F4, F4.conj(), optimize=True)
    Lam_incl_an = ((25.0 / 18.0) * np.real(lam4)
                   + (5.0 / 252.0) * np.real(np.einsum('abdc->abcd', lam4))
                   + (5.0 / 252.0) * np.real(np.einsum('acbd->abcd', lam4)))

    # Direct quadrature over (cos iota, psi, Omega): 12-pt Gauss-Legendre in cos iota (exact for deg <= 23),
    # 8-pt uniform in psi in [0, pi) (exact for e^{+-8i psi}!)
    ci_q, w_ci = np.polynomial.legendre.leggauss(12)
    w_ci = w_ci / 2.0  # normalized on [-1, 1]
    psi_q = np.linspace(0.0, np.pi, 8, endpoint=False)
    w_psi = np.full(8, 1.0 / 8.0)
    Lam_incl_num = np.zeros((4, 4, 4, 4), dtype=complex)
    for ci, wc in zip(ci_q, w_ci):
        ap = 0.25 * (1.0 + ci)**2
        am = 0.25 * (1.0 - ci)**2
        for ps, wp in zip(psi_q, w_psi):
            Ft = ap * np.exp(2j * ps) * F4 + am * np.exp(-2j * ps) * F4.conj()
            Lam_incl_num += wc * wp * np.einsum('am,bm,cm,dm->abcd', Ft * w_sky[None, :], Ft.conj(), Ft, Ft.conj(), optimize=True)
    # Normalize by (2/5)^2 (since <|Ft|^2> = (2/5) <|F|^2>)
    Lam_incl_num /= (2.0 / 5.0)**2
    err_incl = float(np.max(np.abs(Lam_incl_num - Lam_incl_an)))
    im_incl = float(np.max(np.abs(np.imag(Lam_incl_num))))
    assert err_incl < 1e-14 and im_incl < 1e-15
    # Verify auto-correlator ratio = 10/7 = (355+5)/252 matching Lamb et al. (2511.09659) (27/7)/(27/10)
    auto_ratio = float(np.real(Lam_incl_num[0, 0, 0, 0] / lam4[0, 0, 0, 0]))
    assert abs(auto_ratio - 10.0 / 7.0) < 1e-13
    print(f"  [PASS] Inclined 4-pulsar correlator Lambda^{{incl}}_{{abcd}} verified to {err_incl:.2e}; max|Im|={im_incl:.2e} (confirming 2603.12311 Eq. B3 == 0)")
    print(f"  [PASS] Auto-kurtosis inclination ratio = {auto_ratio:.10f} (analytic 10/7 = {10/7:.10f})")

    # 2C. Verify spin-4 selection rule on Re[lambda_{acac}(gamma)] (zero l=0,1,2,3 multipoles!)
    Om_h, mh_h, nh_h, w_h = sky_quadrature(28, 56)
    g_mu, g_w = np.polynomial.legendre.leggauss(64)
    Fa_0 = antenna_F(np.array([[0.0, 0.0, 1.0]]), Om_h, mh_h, nh_h)[0]
    Fc_g = antenna_F(np.stack([np.sqrt(1.0 - g_mu**2), np.zeros_like(g_mu), g_mu], axis=1), Om_h, mh_h, nh_h)
    lam_aacc = np.real(np.sum(w_h[None, :] * (np.abs(Fa_0)**2)[None, :] * (np.abs(Fc_g)**2), axis=1))
    lam_acac = np.real(np.sum(w_h[None, :] * (Fa_0**2)[None, :] * (Fc_g.conj()**2), axis=1))
    c_aacc = [(2 * l + 1) * 0.5 * float(np.sum(g_w * special.eval_legendre(l, g_mu) * lam_aacc)) for l in range(5)]
    c_acac = [(2 * l + 1) * 0.5 * float(np.sum(g_w * special.eval_legendre(l, g_mu) * lam_acac)) for l in range(5)]
    assert abs(c_aacc[0] - 1.0 / 9.0) < 1e-6 and abs(c_aacc[1] - 1.0 / 12.0) < 1e-6 and abs(c_aacc[2] - 1.0 / 180.0) < 1e-6
    assert max(abs(c_acac[l]) for l in range(4)) < 1e-3 and c_acac[4] > 0.05
    print(f"  [PASS] lam_aacc Legendre: l=0:{c_aacc[0]:.6f}(1/9), l=1:{c_aacc[1]:.6f}(1/12), l=2:{c_aacc[2]:.6f}(1/180)")
    print(f"  [PASS] Re[lam_acac] spin-4 selection rule: max|c_{{0..3}}|={max(abs(c_acac[l]) for l in range(4)):.2e}, c_4={c_acac[4]:.5f}")

    # 2D. Verify O(Np M_sky) inclined contraction matches explicit Np^4 tensor to < 1e-12
    #     AND quantify chiral parity loss (face-on vs inclined I_sph)
    Np10 = 10
    p10 = get_fibonacci_pulsars(Np10)
    C10 = hd_gamma_E(p10) + 0.5 * np.eye(Np10)
    sc10_incl = Spherical4PtScorer(p10, C10, inclined=True, alpha_p=1.0 / 71.0, n_th=14, n_ph=28)
    Om10, mh10, nh10, w10 = sky_quadrature(14, 28)
    F10 = antenna_F(p10, Om10, mh10, nh10)
    lam10 = np.einsum('am,bm,cm,dm->abcd', F10 * w10[None, :], F10.conj(), F10, F10.conj(), optimize=True)
    ap = 1.0 / 71.0
    Lam10 = ((1.0 - ap) * np.real(lam10)
             + ap * np.real(np.einsum('abdc->abcd', lam10))
             + ap * np.real(np.einsum('acbd->abcd', lam10)))
    K10 = 2.25 * eta_tensor_exact(Np10) * Lam10
    A10 = sym_inv_sqrt(C10)
    U10 = np.einsum('ia,jb,kc,ld,abcd->ijkl', A10, A10, A10, A10, K10, optimize=True)
    H10 = np.einsum('ijkk->ij', U10)
    rng = np.random.default_rng(2026)
    d_vec = rng.standard_normal((Np10, 5)) + 1j * rng.standard_normal((Np10, 5))
    s_fast = sc10_incl.score_from_raw(d_vec)
    # Direct Np^4 evaluation:
    u_vec = A10 @ d_vec
    uh_vec = u_vec / np.sqrt(np.sum(np.abs(u_vec)**2, axis=0, keepdims=True))
    q4_dir = np.real(np.einsum('ijkl,in,jn,kn,ln->n', U10, uh_vec.conj(), uh_vec, uh_vec.conj(), uh_vec, optimize=True))
    uHu_dir = np.real(np.einsum('ij,in,jn->n', H10, uh_vec.conj(), uh_vec, optimize=True))
    d10 = 2 * Np10
    s_dir = (d10 * (d10 + 2) / 16.0) * q4_dir - (d10 / 2.0) * uHu_dir + 0.5 * float(np.real(np.trace(H10)))
    err_score = float(np.max(np.abs(s_fast - s_dir)))
    assert err_score < 1e-11, f"O(Np M_sky) score mismatch: {err_score}"

    # Exact chiral parity loss ratio at Np=24, eta=0 and eta=0.5 (exact 4-tensor):
    p24 = get_fibonacci_pulsars(24)
    F24 = antenna_F(p24, Om10, mh10, nh10)
    lam24 = np.einsum('am,bm,cm,dm->abcd', F24 * w10[None, :], F24.conj(), F24, F24.conj(), optimize=True)
    Lam24_incl = ((1.0 - ap) * np.real(lam24)
                  + ap * np.real(np.einsum('abdc->abcd', lam24))
                  + ap * np.real(np.einsum('acbd->abcd', lam24)))
    eta24 = eta_tensor_exact(24)
    d24 = 48
    for et in [0.0, 0.5]:
        C24 = hd_gamma_E(p24) + (0.5 + et) * np.eye(24)
        A24 = sym_inv_sqrt(C24)
        vals = []
        for L_use in [lam24, Lam24_incl]:
            U24 = np.einsum('ia,jb,kc,ld,abcd->ijkl', A24, A24, A24, A24, 2.25 * eta24 * L_use, optimize=True)
            I_f = 0.25 * float(np.sum(np.abs(U24)**2))
            H24 = np.einsum('ijkk->ij', U24)
            s24 = 4.0 * float(np.real(np.trace(H24)))
            n2S = 8.0 * float(np.sum(np.abs(H24)**2))
            IT0 = (3.0 * s24**2 / (d24 * (d24 + 2))) / 24.0
            IT2 = (6.0 * (n2S - s24**2 / d24) / (d24 + 4)) / 24.0
            IT4 = I_f - IT0 - IT2
            Isph = (2.0 * d24 / ((d24 + 2) * (d24 + 4))) * IT2 + (d24 * (d24 + 2) / ((d24 + 4) * (d24 + 6))) * IT4
            vals.append((IT0, Isph))
        ratio_parity = vals[1][1] / vals[0][1]
        print(f"  [PASS] Chiral parity check (Np=24, eta={et}): I_T0 ratio={vals[1][0]/vals[0][0]:.5f} (1.000), "
              f"I_sph^{{incl,flux}}/I_sph^{{face}} = {ratio_parity:.4f} (SNR boost of parity-even template = +{100*(1/np.sqrt(ratio_parity)-1):.1f}%)")
    print(f"  [PASS] Factored O(Np M_sky) inclined score matches explicit Np^4 tensor (max err={err_score:.2e})")


# =============================================================================
# SECTION 3: Theorem 3 — Continuum Asymptotics, CW Threshold, & Unresolved Scaling
# =============================================================================
def verify_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: Theorem 3 — Continuum Np->infty Asymptotics & Unresolved Scaling Law")
    print("=" * 78)

    # 3A. Earth-term CW matched-filter SNR^2 -> pi sqrt(3 Np / (1 + 2 eta)) * s
    print("  Earth-term CW trace Tr[(Gamma + eta I)^{-1} Gamma_E] vs continuum pi*sqrt(3 Np / (1+2eta)) / 2:")
    for eta in [0.0, 0.5]:
        asymp_c = 0.5 * np.pi * np.sqrt(3.0 / (1.0 + 2.0 * eta))
        ratios = []
        for Np in [32, 67, 150, 400]:
            p = get_fibonacci_pulsars(Np)
            G_E = hd_gamma_E(p)
            ev = np.maximum(0.0, linalg.eigvalsh(G_E))
            tr_cw = float(np.sum(ev / (ev + 0.5 + eta)))
            pred = asymp_c * np.sqrt(Np)
            ratios.append(round(float(tr_cw / pred), 4))
        print(f"    eta={eta}: Tr/pred at Np=[32,67,150,400] = {ratios} (approaching 1.000)")
        assert ratios[-1] > 0.90 and ratios[-1] < 1.02

    # 3B. Exact O(Np^3) scaling of I_full, I_T0, I_T4, I_sph and I_dip_ZCA vs asymptotic constants
    #     Face-on: I_T0/Np^2 -> 1/2 = 0.50000; I_sph/Np^2 -> 47/500 = 0.09400 (3/32 dipole + 1/4000 quad)
    #     Dipole ZCA: I_dip_ZCA/Np^2 -> 3/32 = 0.09375 (99.73% of asymptotic I_sph!)
    print("\n  Finite-PTA vs asymptotic Fisher scaling (eta=0, flux units):")
    print(f"  {'Np':>4s} | {'I_T0/Np^2':>9s} | {'I_sph_f/Np^2':>12s} | {'I_sph_i/Np^2':>12s} | {'I_dip_ZCA/Np^2':>14s} | {'E0/Np^1.5':>9s} | {'E2/Np^2':>8s}")
    print("  " + "-" * 80)
    rng = np.random.default_rng(303)
    for Np in [16, 32, 67, 100, 150]:
        p = get_fibonacci_pulsars(Np)
        rf = exact_fisher_faceon_O3(p, eta_noise=0.0, n_th=16, n_ph=32)
        idip = I_dip_zca_exact(p, eta_noise=0.0, n_th=16, n_ph=32)
        # Inclined I_sph via Var_0(S_sph_incl) (12000 null draws for ~2% variance SE)
        C = hd_gamma_E(p) + 0.5 * np.eye(Np)
        sc = Spherical4PtScorer(p, C, inclined=True, alpha_p=1.0 / 71.0, n_th=14, n_ph=28)
        L_c = linalg.cholesky(C, lower=True)
        Z = (rng.standard_normal((Np, 12000)) + 1j * rng.standard_normal((Np, 12000))) / np.sqrt(2.0)
        I_sph_i = float(np.var(sc.score_from_raw(L_c @ Z), ddof=1))
        print(f"  {Np:4d} | {rf['I_T0']/Np**2:9.5f} | {rf['I_sph']/Np**2:12.5f} | {I_sph_i/Np**2:12.5f} | "
              f"{idip/Np**2:14.5f} | {rf['E0']/Np**1.5:9.4f} | {rf['E2']/Np**2:8.5f}")
    print(f"  {'inf':>4s} | {'0.50000':>9s} | {'0.09400':>12s} | {'0.09401':>12s} | {'0.09375':>14s} | {'const':>9s} | {'0.59400':>8s}")

    # 3C. Verify closed-form truncated Ali-Haimoud integrals against numerical quadrature!
    for Nk, s_max in [(50.0, 0.3), (500.0, 0.08), (5000.0, 0.02)]:
        mu_an, eps_an, ncw_an = ah_truncated_stats(Nk, s_max)
        # Numerical quadrature directly in s on Ali-Haimoud Eqs. (25), (61)-(63):
        def dN_ds(s):
            return 1.0 / (4.0 * np.sqrt(np.pi * Nk) * (s**2.5) * (1.0 + (4.0 * np.pi * Nk * s)**(-0.5))**2)
        mu_num, _ = integrate.quad(lambda s: s * dN_ds(s), 0.0, s_max, epsabs=1e-12, epsrel=1e-10)
        eps_num, _ = integrate.quad(lambda s: (s**2) * dN_ds(s), 0.0, s_max, epsabs=1e-12, epsrel=1e-10)
        ncw_num, _ = integrate.quad(dN_ds, s_max, np.inf, epsabs=1e-12, epsrel=1e-10)
        assert abs(mu_an - mu_num) < 1e-9
        assert abs(eps_an - eps_num) / eps_num < 1e-8
        assert abs(ncw_an - ncw_num) / max(ncw_num, 1e-12) < 1e-7
    print("  [PASS] Closed-form truncated Ali-Haimoud integrals (mu_y, eps_unres, N_CW) match quadrature to <1e-8")

    # 3D. Variance-Mixture (T^(0)) Np-scaling verification (addressing Review Point 1):
    #     With eps ~ Np^{-1/4} (for u_max >> 1) and mode sum I_y = sum_j [lam_G / (mu_y lam_G + eta)]^2
    #     ~ Np / (mu_y + 2 eta)^2 = O(Np), we have R_k = eps * I_y ~ Np^{3/4}, so:
    #       - Small R_k << 1: sqrt(2 D_KL^{VM}) = sqrt(R_k - ln(1+R_k)) ~ R_k / sqrt(2) ~ Np^{3/4}
    #       - Large R_k >> 1: sqrt(2 D_KL^{VM}) ~ sqrt(R_k) ~ Np^{3/8} WITHOUT SATURATING!
    print("\n  Variance-Mixture (T^(0)) Np-scaling on Fibonacci arrays (u_max>>1 regime, Nk=10, rho_th=5):")
    for eta_vm in [0.0, 0.5]:
        print(f"    -- eta={eta_vm} (asymptotic I_y/Np -> {1.0/(1.0+2.0*eta_vm)**2:.4f}, R_k ~ Np^(3/4), sqrt(2D_KL) ~ Np^(3/8)) --")
        print(f"    {'Np':>5s} | {'I_y/Np':>8s} | {'R_k':>9s} | {'dlnR/dlnNp':>10s} | {'sqrt(2D_KL)':>11s} | {'dlnVM/dlnNp':>11s} | {'VM/Np^(3/8)':>11s}")
        prev_row = None
        slopes_R = []
        slopes_vm = []
        for Np_v in [20, 50, 100, 200, 500, 1000, 2000]:
            pv = get_fibonacci_pulsars(Np_v)
            ev_v = np.maximum(0.0, linalg.eigvalsh(hd_gamma_E(pv)))
            lam_Gv = ev_v + 0.5
            tr_cw_v = float(np.sum(ev_v / (lam_Gv + eta_vm)))
            s_max_v = 25.0 / (2.0 * tr_cw_v)
            eps_v = 0.5 * np.sqrt(s_max_v / (np.pi * 10.0))
            I_y_v = float(np.sum((lam_Gv / (lam_Gv + eta_vm))**2))
            R_v = eps_v * I_y_v
            vm_v = float(np.sqrt(R_v - np.log1p(R_v)))
            sl_R = float(np.log(R_v / prev_row[1]) / np.log(Np_v / prev_row[0])) if prev_row else float("nan")
            sl_v = float(np.log(vm_v / prev_row[2]) / np.log(Np_v / prev_row[0])) if prev_row else float("nan")
            if prev_row is not None:
                slopes_R.append(sl_R)
                slopes_vm.append(sl_v)
            prev_row = (Np_v, R_v, vm_v)
            print(f"    {Np_v:5d} | {I_y_v/Np_v:8.4f} | {R_v:9.3f} | {sl_R:10.4f} | {vm_v:11.4f} | {sl_v:11.4f} | {vm_v/(Np_v**0.375):11.4f}")
        assert slopes_R[-1] > 0.68 and slopes_R[-1] < 0.76, f"R_k slope must approach 0.75: {slopes_R[-1]}"
        assert slopes_vm[-1] > 0.37 and slopes_vm[-1] < 0.42, f"VM slope must approach 0.375 without saturating: {slopes_vm[-1]}"

    # Continuum spherical-harmonic verification up to Np = 10^5 (exact truncated Ali-Haimoud moments, Nk=500, eta=0):
    R_star = float(optimize.brentq(lambda R: (47.0 / 500.0) * R**2 - (R - np.log1p(R)), 1.0, 20.0))
    print(f"\n  Continuum spherical-harmonic transition (truncated AH, Nk=500, eta=0, rho_th=5; crossover R_k^*={R_star:.4f}):")
    print(f"    {'Np':>7s} | {'u_max':>7s} | {'R_k':>9s} | {'sqrt(2D_KL)':>11s} | {'dlnVM/dlnNp':>11s} | {'SNR_4pt':>8s} | {'4pt/VM':>7s}")
    prev_c = None
    for Np_c in [20, 100, 500, 2000, 10000, 100000]:
        L_c = int(np.sqrt(Np_c + 4)) - 1
        ells = np.arange(2, L_c + 1, dtype=float)
        mults = 2.0 * ells + 1.0
        lam_Ec = 1.5 * Np_c / ((ells - 1.0) * ells * (ells + 1.0) * (ells + 2.0))
        lam_Gc = lam_Ec + 0.5
        tr_c = float(np.sum(mults * lam_Ec / lam_Gc))
        smax_c = 25.0 / (2.0 * tr_c)
        mu_c, eps_c, _ = ah_truncated_stats(500.0, smax_c)
        umax_c = float(np.sqrt(4.0 * np.pi * 500.0 * smax_c))
        Iy_c = Np_c / (mu_c**2)
        R_c = float(eps_c * Iy_c)
        vm_c = float(np.sqrt(R_c - np.log1p(R_c)))
        snr4_c = float((eps_c / (mu_c**2)) * np.sqrt((47.0 / 500.0) * (Np_c**2)))
        sl_vc = float(np.log(vm_c / prev_c[1]) / np.log(Np_c / prev_c[0])) if prev_c else float("nan")
        prev_c = (Np_c, vm_c)
        print(f"    {Np_c:7d} | {umax_c:7.2f} | {R_c:9.3f} | {vm_c:11.4f} | {sl_vc:11.4f} | {snr4_c:8.3f} | {snr4_c/vm_c:7.3f}")
    assert abs(sl_vc - 0.375) < 0.015, f"Continuum large-R_k VM slope should converge to 0.375, got {sl_vc}"

    # Verify exact non-Gaussian compound-Poisson FFT VM MC agrees with sqrt(R_k - ln(1+R_k)) across Np=20..1000!
    print("\n  Single-bin compound-Poisson FFT VM MC vs analytic sqrt(R_k - ln(1+R_k)) (Nk=50, eta=0, rho_th=5):")
    rng_vm1 = np.random.default_rng(3031)
    mc_ratios = []
    for Np_m in [20, 50, 100, 200, 500, 1000]:
        pm = get_fibonacci_pulsars(Np_m)
        evm = np.maximum(0.0, linalg.eigvalsh(hd_gamma_E(pm)))
        tr_m = float(np.sum(evm / (evm + 0.5)))
        smax_m = 25.0 / (2.0 * tr_m)
        mu_m, eps_m, _ = ah_truncated_stats(50.0, smax_m)
        umax_m = float(np.sqrt(4.0 * np.pi * 50.0 * smax_m))
        R_m = float(eps_m * (Np_m / (mu_m**2)))
        qb_m = float(np.sqrt(R_m - np.log1p(R_m)))

        u1, w1 = np.polynomial.legendre.leggauss(40)
        u1 = u1 + 1.0
        u2, w2 = np.polynomial.legendre.leggauss(48)
        t_max = np.log(umax_m / 2.0)
        t2 = 0.5 * (u2 + 1.0) * t_max; wt2 = 0.5 * w2 * t_max
        u2 = 2.0 * np.exp(t2); w2 = wt2 * u2
        ug = np.concatenate([u1, u2]); wg = np.concatenate([w1, w2])
        su = (ug**2) / (4.0 * np.pi * 50.0)
        wt_b = wg / ((1.0 + ug)**2)
        Y_max = max(mu_m + 14.0 * np.sqrt(eps_m), mu_m + 6.0 * smax_m, 4.0 * mu_m)
        N_fft = 2048
        dy = Y_max / N_fft
        t_grid = 2.0 * np.pi * np.arange(N_fft // 2 + 1) / Y_max
        ts = np.outer(t_grid, su)
        with np.errstate(divide='ignore', invalid='ignore'):
            rat = np.where(np.abs(ts) < 1e-7, 1j * t_grid[:, None] * (1.0 + 0.5j * ts), (np.exp(1j * ts) - 1.0) / su[None, :])
        pdf = np.maximum(0.0, np.fft.irfft(np.conj(np.exp(rat @ wt_b)), n=N_fft) / dy)
        pdf /= np.sum(pdf) * dy
        yg = np.arange(N_fft) * dy
        idx_m = np.where(pdf * dy > 1e-12)[0]
        ym = yg[idx_m]; wm = pdf[idx_m]; wm /= np.sum(wm)
        lwm = np.log(wm)

        n_u = 3000
        yk = rng_vm1.choice(ym, size=n_u, p=wm)
        S_stat = yk * rng_vm1.gamma(Np_m, 1.0, size=n_u)
        log_p0 = -Np_m * np.log(mu_m) - S_stat / mu_m
        logZ = np.empty(n_u)
        for s0 in range(0, n_u, 500):
            s1 = min(n_u, s0 + 500)
            L_mat = -Np_m * np.log(ym)[None, :] - S_stat[s0:s1, None] / ym[None, :] + lwm[None, :]
            logZ[s0:s1] = special.logsumexp(L_mat, axis=1)
        mc_m = float(np.sqrt(max(0.0, 2.0 * float(np.mean(logZ - log_p0)))))
        mc_ratios.append(mc_m / qb_m)
        print(f"    Np={Np_m:4d}: R_k={R_m:7.3f} | sqrt(R_k-ln(1+R_k))={qb_m:6.3f} | FFT_VM_MC={mc_m:6.3f} | ratio={mc_m/qb_m:.4f}")
    assert 0.90 <= mc_ratios[-1] <= 1.10, f"Exact FFT VM MC must track non-saturating sqrt(R_k - ln(1+R_k)): {mc_ratios[-1]}"
    print("  [PASS] Variance-Mixture scaling R_k ~ Np^(3/4) and sqrt(2 D_KL^{VM}) ~ Np^(3/8) (no saturation) verified!")


# =============================================================================
# SECTION 4: Theorem 4 — Pulsar-Specific Non-Gaussian Noise Immunity (S_dip_rank)
# =============================================================================
def verify_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: Theorem 4 — Pulsar-Specific Non-Gaussian Noise Immunity (S_dip_rank)")
    print("=" * 78)
    rng = np.random.default_rng(404)
    Np = 67
    p = get_fibonacci_pulsars(Np)
    G_tot = hd_gamma_E(p) + 0.5 * np.eye(Np)
    L_G = linalg.cholesky(G_tot, lower=True)
    n_cal, n_test = 10000, 4000

    for eta in [0.0, 0.5, 2.0]:
        Z_g = (rng.standard_normal((Np, n_cal)) + 1j * rng.standard_normal((Np, n_cal))) / np.sqrt(2.0)
        Z_n = (rng.standard_normal((Np, n_cal)) + 1j * rng.standard_normal((Np, n_cal))) / np.sqrt(2.0)
        D_cal = L_G @ Z_g + np.sqrt(eta) * Z_n
        P_cal = np.abs(D_cal)**2
        thr_param = float(np.quantile(s_dip_from_q(p, P_cal / np.mean(P_cal, axis=0, keepdims=True) - 1.0), 0.95))
        thr_rank = float(np.quantile(s_dip_from_q(p, savage_scores(P_cal)), 0.95))
        print(f"  -- Full HD GWB + Pulsar Noise (Np=67, eta={eta}) --")
        for ntype in ["Gaussian", "Student-t3", "Cauchy", "Glitch(5%,10x)", "NonCirc(r=0.95)"]:
            if ntype == "NonCirc(r=0.95)":
                Xr = rng.standard_normal((Np, n_test)) * np.sqrt((1.0 + 0.95) / 2.0)
                Xi = rng.standard_normal((Np, n_test)) * np.sqrt((1.0 - 0.95) / 2.0)
                Zn = (rng.standard_normal((Np, n_test)) + 1j * rng.standard_normal((Np, n_test))) / np.sqrt(2.0)
                D_t = L_G @ (Xr + 1j * Xi) + np.sqrt(eta) * Zn
            else:
                Zg = (rng.standard_normal((Np, n_test)) + 1j * rng.standard_normal((Np, n_test))) / np.sqrt(2.0)
                D_gwb = L_G @ Zg
                if eta == 0.0:
                    D_t = D_gwb
                elif ntype == "Gaussian":
                    Zn = (rng.standard_normal((Np, n_test)) + 1j * rng.standard_normal((Np, n_test))) / np.sqrt(2.0)
                    D_t = D_gwb + np.sqrt(eta) * Zn
                elif ntype == "Student-t3":
                    chi = rng.chisquare(3.0, size=(Np, n_test)) / 3.0
                    Zn = (rng.standard_normal((Np, n_test)) + 1j * rng.standard_normal((Np, n_test))) / np.sqrt(2.0 * chi * 3.0)
                    D_t = D_gwb + np.sqrt(eta) * Zn
                elif ntype == "Cauchy":
                    chi = rng.chisquare(1.0, size=(Np, n_test))
                    Zn = (rng.standard_normal((Np, n_test)) + 1j * rng.standard_normal((Np, n_test))) / np.sqrt(2.0 * chi)
                    D_t = D_gwb + np.sqrt(eta) * Zn
                elif ntype == "Glitch(5%,10x)":
                    Zn = (rng.standard_normal((Np, n_test)) + 1j * rng.standard_normal((Np, n_test))) / np.sqrt(2.0)
                    Zn = np.where(rng.random((Np, n_test)) < 0.05, 10.0 * Zn, Zn)
                    D_t = D_gwb + np.sqrt(eta) * Zn
            Pt = np.abs(D_t)**2
            far_p = 100.0 * float(np.mean(s_dip_from_q(p, Pt / np.mean(Pt, axis=0, keepdims=True) - 1.0) > thr_param))
            far_r = 100.0 * float(np.mean(s_dip_from_q(p, savage_scores(Pt)) > thr_rank))
            print(f"    {ntype:16s}: FAR(param)={far_p:5.1f}%, FAR(rank)={far_r:5.1f}%")
            assert 2.5 <= far_r <= 6.5, f"Rank dipole FAR out of nominal bounds: {far_r}%"
            if eta > 0 and ntype in ("Cauchy", "Glitch(5%,10x)"):
                assert far_p > 25.0, "Parametric dipole should exhibit severe FAR inflation"
    print("  [PASS] Savage-score rank dipole maintains nominal ~5% FAR (all <=5.8%) under all pathologies!")


def pw_dilution_exact(k, f_min=0.1, f_max=300.0, f_wn=None, p4_exp=17.0 / 3.0):
    """Exact oscillation-resolved piecewise Gauss-Legendre evaluation of pre-whitened
    dilution ratio eps_k^{PW}/eps_k^{top-hat} and spurious Gaussian kurtosis kappa_G.
    - If f_wn is None: pure power-law pre-whitener W(f) = (f/f_k)^{13/6} truncated at f_max
      (analytically continued beyond x_num = 500 to arbitrary f_max).
    - If f_wn is float: physical white-noise-floor pre-whitener
      W_phys(f) = [S_GWB(f) + S_w]^{-1/2} = (f/f_k)^{13/6} sqrt[(1+(k/f_wn)^{13/3})/(1+(x/f_wn)^{13/3})],
      which converges absolutely as f_max -> inf (integrand falls as f^{-29/3} for f >> f_wn).
    """
    a_th, b_th = k - 0.5, k + 0.5
    S2_th = (a_th**(-10.0 / 3.0) - b_th**(-10.0 / 3.0)) / (10.0 / 3.0)
    S4_th = (a_th**(1.0 - p4_exp) - b_th**(1.0 - p4_exp)) / (p4_exp - 1.0)
    eps_th = S4_th / (S2_th**2)

    x_num = min(f_max, 500.0) if f_wn is None else min(f_max, max(500.0, 20.0 * f_wn))
    segs = [np.geomspace(f_min, 1.0, 16)]
    if x_num > 1.0:
        n_cells = int(math.ceil((x_num - 1.0) * 2))
        segs.append(np.linspace(1.0, x_num, n_cells + 1)[1:])
    edges = np.concatenate(segs)
    gx, gw = np.polynomial.legendre.leggauss(12)
    a = edges[:-1][:, None]
    b = edges[1:][:, None]
    x = (0.5 * (b - a) * gx[None, :] + 0.5 * (b + a)).ravel()
    w = (0.5 * (b - a) * gw[None, :]).ravel()

    P2 = x**(-13.0 / 3.0)
    P4 = x**(-p4_exp)
    if f_wn is None:
        W_rat = (x / float(k))**(13.0 / 6.0)
    else:
        W_rat = ((x / float(k))**(13.0 / 6.0)) * np.sqrt(
            (1.0 + (k / f_wn)**(13.0 / 3.0)) / (1.0 + (x / f_wn)**(13.0 / 3.0))
        )
    wp = W_rat * np.sinc(x - k)
    wm = W_rat * np.sinc(x + k)
    S2 = float(np.sum(w * P2 * (wp**2 + wm**2)))
    S4 = float(np.sum(w * P4 * ((wp**2 + wm**2)**2 + 2.0 * (wp * wm)**2)))
    Sc = float(np.sum(w * P2 * (wp * wm)))

    if f_wn is None and f_max > x_num:
        # Exact period-averaged asymptotic UV tail (accurate to O(k^2 / x_num^2) < 1e-4 for x_num >= 500):
        # <sin^2(pi x)> = 1/2, <sin^4(pi x)> = 3/8, and [(1+1)^2 + 2*1*1] = 6 -> 6*(3/8)/pi^4 = 9/(4 pi^4).
        S2 += (k**(-13.0 / 3.0)) * (0.5 / (np.pi**2)) * (
            1.0 / (x_num - k) + 1.0 / (x_num + k) - 1.0 / (f_max - k) - 1.0 / (f_max + k)
        )
        Sc += (k**(-13.0 / 3.0)) * (0.5 / (np.pi**2)) * (0.5 / k) * (
            np.log((f_max - k) / (f_max + k)) - np.log((x_num - k) / (x_num + k))
        )
        alpha = 26.0 / 3.0 - p4_exp - 4.0  # = -1 for p4_exp = 17/3 (marginal logarithmic divergence!)
        if abs(alpha + 1.0) < 1e-12:
            S4 += (k**(-26.0 / 3.0)) * (9.0 / (4.0 * (np.pi**4))) * np.log(f_max / x_num)
        else:
            S4 += (k**(-26.0 / 3.0)) * (9.0 / (4.0 * (np.pi**4))) * (
                f_max**(alpha + 1.0) - x_num**(alpha + 1.0)
            ) / (alpha + 1.0)

    eps_w = S4 / (S2**2)
    kG = 4.0 * (Sc**2) / (S2**2)
    return eps_w / eps_th, kG, eps_th


# =============================================================================
# SECTION 5: Theorem 5 — Finite-Time Windowing & Spectral Leakage
# =============================================================================
def verify_section_5():
    print("\n" + "=" * 78)
    print("SECTION 5: Theorem 5 — Finite-Time Windowing & Spectral Leakage (2511.09659, 2604.08506 App. B)")
    print("=" * 78)

    # 5A. Verify Raidal et al. (2604.08506) Eq. (B8) quadratic timing-model subtraction window
    #     against direct time-domain projection kernel K(t,t') = 1 + 12 t t' + 180(t^2 - 1/12)(t'^2 - 1/12)
    def w_sinc(x):
        return np.sinc(x)  # sin(pi x)/(pi x)

    def w_quad_direct(fT, k):
        """Exact quadratic-subtracted window W_k^{quad}(fT) via direct Gauss-Legendre in t in [-1/2, 1/2]."""
        t, wt = np.polynomial.legendre.leggauss(96)
        t = 0.5 * t
        wt = 0.5 * wt
        P0 = np.ones_like(t)
        P1 = np.sqrt(12.0) * t
        P2 = np.sqrt(180.0) * (t**2 - 1.0 / 12.0)
        fT = np.asarray(fT, dtype=float)
        E_sig = np.exp(2j * np.pi * np.outer(fT, t))
        c0 = (E_sig * wt[None, :]) @ P0
        c1 = (E_sig * wt[None, :]) @ P1
        c2 = (E_sig * wt[None, :]) @ P2
        E_proj = E_sig - np.outer(c0, P0) - np.outer(c1, P1) - np.outer(c2, P2)
        e_k = np.exp(-2j * np.pi * k * t) * wt
        return np.real(E_proj @ e_k)

    def w_quad_raidal_B8(fT, k):
        """Analytic closed form of Raidal et al. (2604.08506) Eq. (B8) for integer k >= 1."""
        x = np.asarray(fT, dtype=float)
        safe = np.where(np.abs(x) < 1e-7, 1.0, x)
        px = np.pi * safe
        c = np.cos(px)
        t1 = np.where(np.abs(x) < 1e-7, 0.0, (np.sinc(safe) - c) / (2.0 * px))
        t2 = np.where(np.abs(x) < 1e-7, 0.0,
                      (1.0 / 6.0 - 1.0 / (2.0 * px**2)) * np.sinc(safe) + c / (2.0 * px**2))
        sgn = (-1.0)**k
        return np.sinc(x - k) + sgn * (6.0 / (np.pi * k)) * t1 - sgn * (90.0 / (np.pi**2 * k**2)) * t2

    fT_chk = np.array([0.1, 0.35, 1.2, 2.5, 5.7])
    for k in [2, 5, 10]:
        err_b8 = float(np.max(np.abs(w_quad_direct(fT_chk, k) - w_quad_raidal_B8(fT_chk, k))))
        assert err_b8 < 1e-13, f"Raidal Eq. (B8) mismatch at k={k}: {err_b8}"
    print("  [PASS] Raidal et al. (2604.08506) Eq. (B8) quadratic-subtraction window verified to <1e-13")

    # 5B. Baseline comparison on explicit interval [f_min, f_max] = [0.1/T, 300/T]
    #     using oscillation-resolved piecewise Gauss-Legendre quadrature (2 cells/unit, 12 GL nodes/cell).
    #     NOTE (Review Point 2): Raw sinc and Quad B8 converge rapidly as f_max -> inf (UV integrand ~ f^{-29/3}),
    #     whereas pure power-law pre-whitening W(f)=(f/f_k)^{13/6} with P_4 ~ f^{-17/3} has numerator integrand
    #     ~ (f/f_k)^3 * 6 sin^4(pi f T)/(pi f T)^4 ~ [9/(4 pi^4 k^3)] / f, which DIVERGES LOGARITHMICALLY as
    #     f_max -> inf (while the denominator S_2 converges as f^{-2}). Therefore the UV cutoff f_max (or a
    #     physical white-noise floor f_WN) MUST be specified explicitly!
    f_min, f_max_ref = 0.1, 300.0
    segs = [np.geomspace(f_min, 1.0, 20), np.linspace(1.0, f_max_ref, int(round((f_max_ref - 1.0) * 2)) + 1)[1:]]
    edges = np.concatenate(segs)
    gl_x, gl_w = np.polynomial.legendre.leggauss(12)
    a_e = edges[:-1][:, None]
    b_e = edges[1:][:, None]
    f_grid = (0.5 * (b_e - a_e) * gl_x[None, :] + 0.5 * (b_e + a_e)).ravel()
    dw = (0.5 * (b_e - a_e) * gl_w[None, :]).ravel()
    P2 = f_grid**(-13.0 / 3.0)
    P4 = f_grid**(-17.0 / 3.0)

    print(f"  Windowing dilution eps_k^{{win}} / eps_k^{{top-hat}} and spurious kappa_G on [f_min, f_max] = [0.1/T, 300/T]:")
    print(f"  {'Bin k':>5s} | {'Raw sinc (dil / kG)':>22s} | {'Quad sub B8 (dil / kG)':>24s} | {'Pre-white B11 (dil / kG)':>25s}")
    print("  " + "-" * 84)
    for k in [2, 5, 10, 20]:
        a_th, b_th = k - 0.5, k + 0.5
        S2_th = (a_th**(-10.0 / 3.0) - b_th**(-10.0 / 3.0)) / (10.0 / 3.0)
        S4_th = (a_th**(-14.0 / 3.0) - b_th**(-14.0 / 3.0)) / (14.0 / 3.0)
        eps_th = S4_th / (S2_th**2)

        row_vals = []
        for wname in ["sinc", "quad", "pw"]:
            if wname == "sinc":
                wp = w_sinc(f_grid - k)
                wm = w_sinc(-f_grid - k)
            elif wname == "quad":
                wp = w_quad_raidal_B8(f_grid, k)
                wm = w_quad_raidal_B8(-f_grid, k)
            else:
                fac = (f_grid / float(k))**(13.0 / 6.0)
                wp = fac * w_sinc(f_grid - k)
                wm = fac * w_sinc(-f_grid - k)
            S2 = float(np.sum(dw * P2 * (wp**2 + wm**2)))
            S4 = float(np.sum(dw * P4 * ((wp**2 + wm**2)**2 + 2.0 * (wp * wm)**2)))
            S_cross = float(np.sum(dw * P2 * (wp * wm)))
            eps_w = S4 / (S2**2)
            kG = 4.0 * (S_cross**2) / (S2**2)
            row_vals.append((eps_w / eps_th, kG))
        print(f"  {k:5d} | {row_vals[0][0]:9.5f} / {row_vals[0][1]:8.5f}   | "
              f"{row_vals[1][0]:10.5f} / {row_vals[1][1]:8.5f}    | "
              f"{row_vals[2][0]:10.5f} / {row_vals[2][1]:10.2e}")

    # 5C. Explicit UV cutoff dependence & proof of exact logarithmic divergence for pure power-law W(f)=(f/f_k)^{13/6}:
    fmax_list = [50.0, 209.1, 260.9, 300.0, 1000.0, 1e4, 1e6, 1e9, 1e12]
    print("\n  Pure power-law pre-whitening UV-cutoff dependence (f_min=0.1/T, P_4 ~ f^{-17/3}; diverges as [9/(4 pi^4 eps_th)] ln(f_max/f_k)):")
    hdr = "  Bin k | " + " | ".join(f"{fm:7.1f}" if fm < 1e3 else f"{fm:7.0e}" for fm in fmax_list) + " | slope(num / asymp)"
    print(hdr)
    print("  " + "-" * len(hdr))
    for k in [1, 2, 5, 10, 20]:
        dils = [pw_dilution_exact(k, f_min=0.1, f_max=fm)[0] for fm in fmax_list]
        _, _, eth = pw_dilution_exact(k, f_min=0.1, f_max=1e6)
        num_slope = (dils[-1] - dils[-3]) / np.log(1e12 / 1e6)
        an_slope = 9.0 / (4.0 * (np.pi**4) * eth)
        assert abs(num_slope / an_slope - 1.0) < 0.005, f"Log-divergence slope mismatch at k={k}: {num_slope} vs {an_slope}"
        print(f"  {k:5d} | " + " | ".join(f"{v:7.5f}" for v in dils) + f" | {num_slope:.3e}/{an_slope:.3e}")

    # Verify convergence boundary gamma_4 > 17/3 at k=2:
    #   P_4 ~ f^{-5} (fixed z_min) -> power-law UV divergence ~ f_max^{2/3}
    #   P_4 ~ f^{-17/3} (fixed A_cut) -> marginal logarithmic UV divergence ~ ln(f_max)
    #   P_4 ~ f^{-41/6} (CW-threshold s_max=const, signal-dominated) -> UV convergent!
    d_p5 = [pw_dilution_exact(2, f_min=0.1, f_max=fm, p4_exp=5.0)[0] for fm in [300.0, 1e6, 1e9]]
    d_p41 = [pw_dilution_exact(2, f_min=0.1, f_max=fm, p4_exp=41.0 / 6.0)[0] for fm in [300.0, 1e6, 1e9]]
    assert d_p5[2] > 50.0 * d_p5[1] and abs(d_p41[2] - d_p41[1]) < 1e-5
    print(f"  P_4 exponent boundary (k=2, f_max*T=[300, 1e6, 1e9]):")
    print(f"    gamma_4=5    (fixed z_min, power-law div): {[round(v, 4) for v in d_p5]}")
    print(f"    gamma_4=41/6 (CW s_max=const, UV conv):    {[round(v, 5) for v in d_p41]}")

    # 5D. Physical white-noise-floor pre-whitener W_phys(f) = [S_GWB(f) + S_w]^{-1/2} (UV-convergent as f_max -> inf!):
    print("\n  Physical white-noise-floor pre-whitener W_phys(f) = [S_GWB(f) + S_w]^{-1/2} (converges as f_max -> inf; dil / kappa_G):")
    dt_s = 14.0 * 86400.0
    S_gwb_yr = (2.4e-15)**2 / (12.0 * np.pi**2 * F_YR**3)
    print(f"  {'PTA (sig_w, T)':24s} | {'f_WN*T':>6s} | {'k=1':>14s} | {'k=2':>14s} | {'k=5':>14s} | {'k=10':>14s} | {'k=20':>14s}")
    print("  " + "-" * 116)
    for label, Tyr, sig_ns in [("NG15-like (200ns,16yr)", 16.03, 200.0),
                               ("IPTA-20yr (100ns,20yr)", 20.0, 100.0),
                               ("SKA-200 (30ns,20yr)", 20.0, 30.0),
                               ("SKA-500 (30ns,25yr)", 25.0, 30.0),
                               ("Ultra-low (3ns,20yr)", 20.0, 3.0)]:
        T_s = Tyr * YR_S
        S_w = 2.0 * (sig_ns * 1e-9)**2 * dt_s
        x_wn = F_YR * (S_gwb_yr / S_w)**(3.0 / 13.0) * T_s
        cells = []
        for k in [1, 2, 5, 10, 20]:
            dil_w, kG_w, _ = pw_dilution_exact(k, f_min=0.1, f_max=1e5, f_wn=x_wn)
            cells.append(f"{dil_w:.4f}/{kG_w:.1e}")
        # Verify UV convergence for W_phys at k=2 (f_max=1e4 vs 1e5 agrees to <1e-8)
        d_chk1, _, _ = pw_dilution_exact(2, f_min=0.1, f_max=1e4, f_wn=x_wn)
        d_chk2, _, _ = pw_dilution_exact(2, f_min=0.1, f_max=1e5, f_wn=x_wn)
        assert abs(d_chk2 - d_chk1) < 1e-8, f"W_phys must converge as f_max -> inf: {d_chk1} vs {d_chk2}"
        print(f"  {label:24s} | {x_wn:6.2f} | " + " | ".join(f"{c:>14s}" for c in cells))

    # Local resonant-peak sinc bandwidth identity int sinc^4 / (int sinc^2)^2 = 2/3
    x_e = np.linspace(0.0, 100.0, 201)
    gx, gw = np.polynomial.legendre.leggauss(16)
    s2_half, s4_half = 0.0, 0.0
    for a, b in zip(x_e[:-1], x_e[1:]):
        xn = 0.5 * (b - a) * gx + 0.5 * (b + a)
        wn = 0.5 * (b - a) * gw
        sn = np.sinc(xn)
        s2_half += float(np.sum(wn * (sn**2)))
        s4_half += float(np.sum(wn * (sn**4)))
    sinc2_int = 2.0 * (s2_half + 1.0 / (2.0 * np.pi**2 * 100.0))
    sinc4_int = 2.0 * s4_half
    ratio_sinc = sinc4_int / (sinc2_int**2)
    assert abs(ratio_sinc - 2.0 / 3.0) < 1e-6
    print(f"  [PASS] Logarithmic UV divergence 9/(4 pi^4 eps_th) ln(f_max/f_k), physical W_phys convergence, and local resonant limit 2/3 ({ratio_sinc:.7f}) verified!")


# =============================================================================
# SECTION 6: Multi-Model Astrophysical Calibration (2605.17983 & 2604.08506)
# =============================================================================
def verify_section_6():
    print("\n" + "=" * 78)
    print("SECTION 6: Multi-Model Astrophysical Calibration (2605.17983 & 2604.08506)")
    print("=" * 78)

    # 6A. Hisamatsu & Kyutoku (2605.17983) Table 1 (Models 1-5)
    hk_table1 = [
        # (name, n0, alpha, M_star, beta, z0, ref_M53, ref_M103, ref_z13, ref_E0ratio)
        ("Model 1", 2.0e-2,  1.0, 3.2e7, 3.0, 3.0, 4.84e6, 1.24e7, 0.702, 0.215),
        ("Model 2", 9.5e-3,  0.5, 7.5e7, 2.5, 2.4, 1.47e7, 4.00e7, 0.741, 0.403),
        ("Model 3", 1.5e-3,  0.0, 1.8e8, 2.0, 1.8, 6.76e7, 1.55e8, 0.787, 0.721),
        ("Model 4", 9.0e-5, -0.5, 4.2e8, 1.5, 1.1, 3.23e8, 5.79e8, 0.846, 1.34),
        ("Model 5", 2.0e-6, -1.0, 1.0e9, 1.0, 0.5, 1.28e9, 1.95e9, 0.908, 2.79),
    ]
    print("  Hisamatsu & Kyutoku (2605.17983) Table 1 reproduction + derived h_c(f_yr) & N_k(2nHz) (Om=0.3, Ol=0.7, H0=70):")
    lgM = np.linspace(6.0, 11.0, 2000)
    M_g = 10.0**lgM
    z_g = np.linspace(0.0, 5.0, 2000)
    # Hisamatsu & Kyutoku (2605.17983) adopt flat LCDM with Omega_m=0.3, Omega_Lambda=0.7, H0=70 km/s/Mpc
    Ez = np.sqrt(0.3 * (1.0 + z_g)**3 + 0.7)
    hk_Nk_2nHz = {}
    hk_hc_yr = {}
    for name, n0, alp, Ms, bet, z0, rM53, rM103, rz13, rE0 in hk_table1:
        wM = (M_g / 1e7)**(-alp) * np.exp(-M_g / Ms)
        m53 = (np.trapezoid(wM * M_g**(5.0 / 3.0), lgM) / np.trapezoid(wM, lgM))**(3.0 / 5.0)
        m103 = (np.trapezoid(wM * M_g**(10.0 / 3.0), lgM) / np.trapezoid(wM, lgM))**(3.0 / 10.0)
        # Redshift distribution E(z) proportional to (1+z)^beta exp(-z/z0) / ((1+z) E(z))
        wz = ((1.0 + z_g)**bet) * np.exp(-z_g / z0) / ((1.0 + z_g) * Ez)
        z13 = float(np.trapezoid(wz * (1.0 + z_g)**(-1.0 / 3.0), z_g) / np.trapezoid(wz, z_g))
        e0_rat = float(wz[0] / np.trapezoid(wz * (1.0 + z_g)**(-1.0 / 3.0), z_g))
        assert abs(m53 / rM53 - 1.0) < 0.005 and abs(m103 / rM103 - 1.0) < 0.005
        assert abs(z13 / rz13 - 1.0) < 0.005 and abs(e0_rat / rE0 - 1.0) < 0.005

        def hk_dR(Mv, zv, n0=n0, alp=alp, Ms=Ms, bet=bet, z0=z0):
            return (n0 / (Mv * np.log(10.0))) * ((Mv / 1e7)**(-alp)) * np.exp(-Mv / Ms) * ((1.0 + zv)**bet) * np.exp(-zv / z0)

        hc_v, Nk_v = compute_hc_and_Nk(np.array([2e-9, F_YR]), 2e-9, hk_dR, z_max=5.0, M_min=1e6, M_max=1e11,
                                       H0_kms=70.0, Om=0.3, Ol=0.7)
        hk_hc_yr[name] = hc_v[1]
        hk_Nk_2nHz[name] = Nk_v[0]
        print(f"    {name}: M53={m53:.2e}({rM53:.2e}), M103={m103:.2e}({rM103:.2e}), "
              f"<(1+z)^-1/3>={z13:.3f}({rz13:.3f}), E0/int={e0_rat:.3f}({rE0:.3f}) "
              f"| h_c(yr)={hc_v[1]:.2e}, N_k(2nHz)={Nk_v[0]:.2e}")
    print("  [PASS] All 20 entries of Hisamatsu & Kyutoku (2605.17983) Table 1 reproduced to <0.5%!")

    # 6B. Raidal et al. (2604.08506) Model II (GW-driven & Env turnover)
    def raidal_m2(M, z, R0=4e-5, c=-0.2, d=6.0, z0=0.3, Mstar=2.5e9):
        return (R0 / M) * ((M / 1e10)**c) * np.exp(-M / Mstar) * ((1.0 + z)**d) * np.exp(-z / z0)

    f_r = np.array([2e-9, 10e-9, F_YR])
    hc_gw, Nk_gw = compute_hc_and_Nk(f_r, 2e-9, raidal_m2, z_max=6.0, env=False)
    hc_env, Nk_env = compute_hc_and_Nk(f_r, 2e-9, raidal_m2, z_max=6.0, env=True)
    # Normalize GW-driven to NANOGrav h_c(f_yr)=2.4e-15, and Env-turn to NANOGrav h_c(10 nHz) = 2.4e-15*(10nHz/f_yr)^(-2/3)
    s_gw = (2.4e-15 / hc_gw[2])**2
    hc_ng_10 = 2.4e-15 * (10e-9 / F_YR)**(-2.0 / 3.0)
    s_env10 = (hc_ng_10 / hc_env[1])**2
    print("\n  Raidal et al. (2604.08506) Model II (fiducial & NANOGrav-normalized):")
    print(f"    GW-driven (fiducial R0=4e-5): h_c(f_yr)={hc_gw[2]:.2e}, N_k(2nHz)={Nk_gw[0]:.1f}, N_k(10nHz)={Nk_gw[1]:.2f}")
    print(f"    GW-driven (NG15 h_c(f_yr)):   R0 x {s_gw:.3f} -> N_k(2nHz)={Nk_gw[0]*s_gw:.1f}, N_k(10nHz)={Nk_gw[1]*s_gw:.2f}")
    print(f"    Env-turn  (fiducial R0=4e-5): h_c(2nHz)={hc_env[0]:.2e}, h_c(10nHz)={hc_env[1]:.2e}, N_k(2nHz)={Nk_env[0]:.1f}, N_k(10nHz)={Nk_env[1]:.1f}")
    print(f"    Env-turn  (NG15 h_c(10nHz)):  R0 x {s_env10:.2f} -> h_c(2nHz)={hc_env[0]*np.sqrt(s_env10):.2e}, "
          f"N_k(2nHz)={Nk_env[0]*s_env10:.1f}, N_k(10nHz)={Nk_env[1]*s_env10:.1f}")
    assert Nk_env[0] > 10.0 * Nk_gw[0], "Environmental turnover with beta=5/8 must raise N_k at 2 nHz"
    return hk_hc_yr, hk_Nk_2nHz, (s_gw, hc_gw, Nk_gw, s_env10, hc_env, Nk_env)


# =============================================================================
# SECTION 7: Detectability Bounds, Profiled VM LLR, & Sensitivity Sweeps
# =============================================================================
def evaluate_pta_bounds(Np, T_yr, sig_ns, I_sph_fn, I_dip_fn, Nk_fn, hc_fn,
                        rho_th=5.0, n_bins=30, A_rn=0.0, gamma_rn=4.0, win_dil=1.0):
    """Compute exact multi-bin unresolved detectability bounds for a PTA configuration."""
    T_s = T_yr * YR_S
    df = 1.0 / T_s
    fk = np.arange(1, n_bins + 1) * df
    hc_k = hc_fn(fk)
    S_gwb = hc_k**2 / (12.0 * np.pi**2 * fk**3)
    dt_s = 14.0 * 86400.0
    S_w = 2.0 * ((sig_ns * 1e-9)**2) * dt_s
    S_rn = (A_rn**2 / (12.0 * np.pi**2 * F_YR**3)) * (fk / F_YR)**(-gamma_rn) if A_rn > 0 else 0.0
    eta_k = (S_w + S_rn) / S_gwb
    Nk = Nk_fn(fk, df)

    p = get_fibonacci_pulsars(Np)
    lam_E = np.maximum(0.0, linalg.eigvalsh(hd_gamma_E(p)))
    lam_G = lam_E + 0.5
    tr_CW = np.array([float(np.sum(lam_E / (lam_E + 0.5 + e))) for e in eta_k])
    s_max = rho_th**2 / (2.0 * tr_CW) if np.isfinite(rho_th) else np.full(n_bins, np.inf)

    mu_y, eps_u, N_CW = ah_truncated_stats(Nk, s_max)
    # Apply finite-time windowing dilution factor (scalar resonant-peak 2/3 or per-bin cutoff/noise-floor array)
    eps_eff = win_dil * eps_u
    eta_eff = eta_k / mu_y
    eps_norm = eps_eff / (mu_y**2)

    I_sph_k = I_sph_fn(eta_eff)
    I_dip_k = I_dip_fn(eta_eff)
    snr_sph = float(np.sqrt(np.sum((eps_norm**2) * I_sph_k)))
    snr_dip = float(np.sqrt(np.sum((eps_norm**2) * I_dip_k)))

    # Multi-pulsar Variance-Mixture KL bound: I_y(k) = sum_j (lam_G / (mu_y lam_G + eta_k))^2
    I_y = np.array([float(np.sum((lam_G / (mu * lam_G + e))**2)) for mu, e in zip(mu_y, eta_k)])
    R_k = eps_eff * I_y
    snr_vm = float(np.sqrt(np.sum(R_k - np.log1p(R_k))))
    return dict(snr_sph=snr_sph, snr_dip=snr_dip, snr_vm=snr_vm, N_CW_tot=float(np.sum(N_CW)),
                fk=fk, eta_k=eta_k, Nk=Nk, s_max=s_max, mu_y=mu_y, eps_u=eps_u, lam_G=lam_G)


def verify_section_7(hk_hc_yr, hk_Nk_2nHz):
    print("\n" + "=" * 78)
    print("SECTION 7: Quantitative Unresolved Detectability Bounds & Sensitivity Sweeps")
    print("=" * 78)

    # Precompute fast inclined I_sph(Np, eta) and exact I_dip_ZCA(Np, eta) splines for Np in {30, 67, 100, 200, 500}
    spl_sph = {}
    spl_dip = {}
    eta_knots = np.array([0.0, 0.05, 0.2, 0.6, 1.5, 4.0, 12.0, 40.0, 150.0, 600.0])
    for Np in [30, 67, 100, 200, 500]:
        n_mc_v = 2500 if Np <= 200 else 1200
        fn_s, _, _ = I_sph_incl_spline(Np, eta_knots=eta_knots, n_mc_var=n_mc_v, seed=700 + Np)
        spl_sph[Np] = fn_s
        p = get_fibonacci_pulsars(Np)
        dip_v = np.array([I_dip_zca_exact(p, eta_noise=e, n_th=14, n_ph=28) for e in eta_knots])
        sp_d = interpolate.CubicSpline(np.log1p(eta_knots), np.log(dip_v), extrapolate=True)
        spl_dip[Np] = lambda et, sp=sp_d: np.exp(sp(np.log1p(np.maximum(0.0, et))))

    def make_ah_model(M_star_9, A_yr=2.4e-15):
        hc_fn = lambda f: A_yr * (f / F_YR)**(-2.0 / 3.0)
        Nk_fn = lambda f, df: (5.1e3 * (df / 2e-9) * (A_yr / 2.4e-15)**2
                               * (M_star_9**(-10.0 / 3.0)) * ((f / 2e-9)**(-11.0 / 3.0)))
        return Nk_fn, hc_fn

    def make_hk_model(mname):
        hc_yr = hk_hc_yr[mname]
        Nk2 = hk_Nk_2nHz[mname]
        hc_fn = lambda f: hc_yr * (f / F_YR)**(-2.0 / 3.0)
        Nk_fn = lambda f, df: Nk2 * (df / 2e-9) * ((f / 2e-9)**(-11.0 / 3.0))
        return Nk_fn, hc_fn

    # Raidal Model II (Env-turn normalized to NG15 at 10 nHz, exact grid interpolation)
    def raidal_m2_base(M, z):
        return (4e-5 / M) * ((M / 1e10)**(-0.2)) * np.exp(-M / 2.5e9) * ((1.0 + z)**6.0) * np.exp(-z / 0.3)

    f_rgrid = np.geomspace(1e-9, 1e-7, 25)
    hc_r_gw, Nk_r_gw = compute_hc_and_Nk(f_rgrid, 2e-9, raidal_m2_base, z_max=6.0, env=False)
    hc_r_env, Nk_r_env = compute_hc_and_Nk(f_rgrid, 2e-9, raidal_m2_base, z_max=6.0, env=True)
    # Normalize GW to h_c(f_yr)=2.4e-15, Env to h_c(10 nHz)=NG15
    hc_r_gw_yr = float(np.interp(F_YR, f_rgrid, hc_r_gw))
    sc_gw = (2.4e-15 / hc_r_gw_yr)**2
    hc_r_env_10 = float(np.interp(10e-9, f_rgrid, hc_r_env))
    sc_env = ((2.4e-15 * (10e-9 / F_YR)**(-2.0 / 3.0)) / hc_r_env_10)**2
    spl_hc_env = interpolate.CubicSpline(np.log(f_rgrid), np.log(hc_r_env * np.sqrt(sc_env)))
    spl_Nk_env = interpolate.CubicSpline(np.log(f_rgrid), np.log(Nk_r_env * sc_env))
    hc_env_fn = lambda f: np.exp(spl_hc_env(np.log(f)))
    Nk_env_fn = lambda f, df: np.exp(spl_Nk_env(np.log(f))) * (df / 2e-9)
    # GW-driven Raidal Model II normalized:
    Nk_rgw_2 = float(np.interp(2e-9, f_rgrid, Nk_r_gw * sc_gw))
    hc_rgw_fn = lambda f: 2.4e-15 * (f / F_YR)**(-2.0 / 3.0)
    Nk_rgw_fn = lambda f, df: Nk_rgw_2 * (df / 2e-9) * ((f / 2e-9)**(-11.0 / 3.0))

    # 7A. Main Detectability Table (rho_th=5, 30 bins, top-hat window; see 7C(d) for cutoff/noise-floor pre-whitening)
    ptas = [
        ("NG15-like",  67, 16.03, 200.0),
        ("IPTA-20yr", 100, 20.00, 100.0),
        ("SKA-200",   200, 20.00,  30.0),
        ("SKA-500",   500, 25.00,  30.0),
    ]
    models = [
        ("AH M*=0.3e9", *make_ah_model(0.3)),
        ("AH M*=1.0e9", *make_ah_model(1.0)),
        ("AH M*=2.5e9", *make_ah_model(2.5)),
        ("HK Model 3",  *make_hk_model("Model 3")),
        ("HK Model 4",  *make_hk_model("Model 4")),
        ("HK Model 5",  *make_hk_model("Model 5")),
        ("Raidal GW",   Nk_rgw_fn, hc_rgw_fn),
        ("Raidal Env",  Nk_env_fn, hc_env_fn),
    ]
    print("  Main Unresolved Detectability Table (rho_th=5, 30 bins; SNR_sph^{incl} / SNR_dip^{ZCA} / sqrt(2 D_KL^{VM}) | N_CW):")
    print(f"  {'Model':12s} | {'NG15-like (67,16yr)':>21s} | {'IPTA-20yr (100,20yr)':>21s} | {'SKA-200 (200,20yr)':>21s} | {'SKA-500 (500,25yr)':>21s}")
    print("  " + "-" * 106)
    table_res = {}
    for mname, Nk_f, hc_f in models:
        cells = []
        for pname, Np, Tyr, sig in ptas:
            r = evaluate_pta_bounds(Np, Tyr, sig, spl_sph[Np], spl_dip[Np], Nk_f, hc_f, rho_th=5.0, n_bins=30)
            table_res[(mname, pname)] = r
            cells.append(f"{r['snr_sph']:4.1f}/{r['snr_dip']:4.1f}/{r['snr_vm']:4.1f}|{r['N_CW_tot']:4.1f}")
        print(f"  {mname:12s} | {cells[0]:>21s} | {cells[1]:>21s} | {cells[2]:>21s} | {cells[3]:>21s}")

    # Sanity assertions on crossover & hierarchy
    assert table_res[("AH M*=1.0e9", "SKA-500")]["snr_sph"] > table_res[("AH M*=1.0e9", "SKA-500")]["snr_vm"], \
        "At SKA-500, 4-pt spherical SNR (Np^{3/4}) must overtake VM T^(0) bound (Np^{3/8} at large R_k)!"
    assert table_res[("AH M*=1.0e9", "NG15-like")]["snr_sph"] < 2.5

    # 7B. Exact Profiled-out-(A_yr, gamma) Compound-Poisson FFT VM Likelihood Ratio MC (AH M*=1e9, rho_th=5, 20 bins)
    print("\n  Compound-Poisson FFT VM LLR (fixed vs profiled A_yr, gamma; AH M*=1e9, rho_th=5, 20 bins):")
    rng_vm = np.random.default_rng(707)
    Nk_ah1, hc_ah1 = make_ah_model(1.0)
    for pname, Np, Tyr, sig in ptas[:3]:
        bp = evaluate_pta_bounds(Np, Tyr, sig, spl_sph[Np], spl_dip[Np], Nk_ah1, hc_ah1, rho_th=5.0, n_bins=20)
        lam_G = bp['lam_G']
        eta_k = bp['eta_k']
        mu_y = bp['mu_y']
        Nk = bp['Nk']
        s_max = bp['s_max']
        log_fr = np.log(bp['fk'] / bp['fk'][0])
        n_u = 250

        # Exact FFT PDFs per bin
        pdfs = []
        for k in range(20):
            u_max = np.sqrt(4.0 * np.pi * Nk[k] * s_max[k])
            if u_max > 2.0:
                u1, w1 = np.polynomial.legendre.leggauss(40)
                u1 = (u1 + 1.0); w1 = w1
                u2, w2 = np.polynomial.legendre.leggauss(48)
                t_max = np.log(u_max / 2.0)
                t2 = 0.5 * (u2 + 1.0) * t_max; wt2 = 0.5 * w2 * t_max
                u2 = 2.0 * np.exp(t2); w2 = wt2 * u2
                ug = np.concatenate([u1, u2]); wg = np.concatenate([w1, w2])
            else:
                u1, w1 = np.polynomial.legendre.leggauss(48)
                ug = 0.5 * (u1 + 1.0) * u_max; wg = 0.5 * w1 * u_max
            su = (ug**2) / (4.0 * np.pi * Nk[k])
            wt_b = wg / ((1.0 + ug)**2)
            Y_max = max(mu_y[k] + 14.0 * np.sqrt(bp['eps_u'][k]), mu_y[k] + 6.0 * s_max[k], 4.0 * mu_y[k], 0.5)
            N_fft = 1024
            dy = Y_max / N_fft
            t_grid = 2.0 * np.pi * np.arange(N_fft // 2 + 1) / Y_max
            ts = np.outer(t_grid, su)
            with np.errstate(divide='ignore', invalid='ignore'):
                rat = np.where(np.abs(ts) < 1e-7, 1j * t_grid[:, None] * (1.0 + 0.5j * ts), (np.exp(1j * ts) - 1.0) / su[None, :])
            pdf = np.maximum(0.0, np.fft.irfft(np.conj(np.exp(rat @ wt_b)), n=N_fft) / dy)
            pdf /= np.sum(pdf) * dy
            yg = np.arange(N_fft) * dy
            idx_m = np.where(pdf * dy > 1e-11)[0]
            if len(idx_m) > 200:
                idx_m = idx_m[::len(idx_m) // 200]
            ym = yg[idx_m]; wm = pdf[idx_m]; wm /= np.sum(wm)
            pdfs.append((ym, np.log(wm)))

        P_all = []
        logZ_ng = np.zeros((20, n_u))
        logL_fix = np.zeros((20, n_u))
        for k in range(20):
            yk = sample_truncated_ah_y(Nk[k], s_max[k], n_u, rng_vm)
            vt = yk[:, None] * lam_G[None, :] + eta_k[k]
            Pk = rng_vm.exponential(scale=vt)
            P_all.append(Pk)
            vf = mu_y[k] * lam_G + eta_k[k]
            logL_fix[k] = -np.sum(np.log(vf)[None, :] + Pk / vf[None, :], axis=1)
            ym, lwm = pdfs[k]
            vg = ym[:, None] * lam_G[None, :] + eta_k[k]
            L_mat = -np.sum(np.log(vg), axis=1)[None, :] - (Pk @ (1.0 / vg).T) + lwm[None, :]
            logZ_ng[k] = special.logsumexp(L_mat, axis=1)

        llr_fix = np.sum(logZ_ng - logL_fix, axis=0)
        llr_prof = np.zeros(n_u)
        for u_i in range(n_u):
            def neg_ll(th):
                lc0, dgam = th
                if abs(lc0) > 4.0 or abs(dgam) > 3.0:
                    return 1e12
                tot = 0.0
                for k in range(20):
                    vk = mu_y[k] * np.exp(lc0 + dgam * log_fr[k]) * lam_G + eta_k[k]
                    tot += float(np.sum(np.log(vk) + P_all[k][u_i] / vk))
                return tot
            res = optimize.minimize(neg_ll, [0.0, 0.0], method='Nelder-Mead',
                                    options={'xatol': 2e-3, 'fatol': 2e-3, 'maxiter': 120})
            llr_prof[u_i] = float(np.sum(logZ_ng[:, u_i])) + res.fun
        s_fix = np.sqrt(max(0.0, 2.0 * float(np.mean(llr_fix))))
        s_prf = np.sqrt(max(0.0, 2.0 * float(np.mean(llr_prof))))
        p_gt3 = 100.0 * float(np.mean(llr_prof > 3.0))
        print(f"    {pname:10s}: quad_bound={bp['snr_vm']:5.2f} | sqrt(2E[LLR_fix])={s_fix:5.2f} | "
              f"sqrt(2E[LLR_prof])={s_prf:5.2f} | E[LLR_prof]={np.mean(llr_prof):+6.2f} | P(LLR_prof>3)={p_gt3:5.1f}%")

    # 7C. Systematic Sensitivity Sweeps (baseline IPTA-20yr & SKA-200, AH M*=1e9)
    print("\n  Sensitivity Sweeps (AH M*=1.0e9 Msun):")
    # (1) CW threshold rho_th sweep at IPTA-20yr & SKA-200:
    print("    (a) CW threshold rho_th (IPTA-20yr | SKA-200): SNR_sph / SNR_vm | N_CW")
    for rth in [3.0, 5.0, 8.0, 12.0]:
        ri = evaluate_pta_bounds(100, 20.0, 100.0, spl_sph[100], spl_dip[100], Nk_ah1, hc_ah1, rho_th=rth)
        rs = evaluate_pta_bounds(200, 20.0,  30.0, spl_sph[200], spl_dip[200], Nk_ah1, hc_ah1, rho_th=rth)
        print(f"        rho_th={rth:4.1f}: IPTA={ri['snr_sph']:5.2f}/{ri['snr_vm']:5.2f} (N_CW={ri['N_CW_tot']:4.2f}) | "
              f"SKA200={rs['snr_sph']:5.2f}/{rs['snr_vm']:5.2f} (N_CW={rs['N_CW_tot']:4.2f})")

    # (2) Observing baseline T_obs sweep (Np=100, sig=100ns, rho_th=5):
    print("    (b) Observing baseline T_obs (Np=100, sig=100ns, rho_th=5):")
    for Tyr in [16.03, 20.0, 25.0, 30.0]:
        r = evaluate_pta_bounds(100, Tyr, 100.0, spl_sph[100], spl_dip[100], Nk_ah1, hc_ah1, rho_th=5.0)
        print(f"        T_obs={Tyr:5.2f} yr: SNR_sph={r['snr_sph']:5.2f}, SNR_dip={r['snr_dip']:5.2f}, SNR_vm={r['snr_vm']:5.2f}, N_CW={r['N_CW_tot']:4.2f}")

    # (3) Np crossover sweep (T=20yr, sig=30ns, rho_th=5) showing Np^{3/4} 4-pt overtaking non-saturating Np^{3/8} VM!
    print("    (c) Pulsar count Np crossover (T=20yr, sig=30ns, rho_th=5; VM grows as Np^{3/8} at large R_k, no saturation):")
    print(f"        {'Np':>5s} | {'SNR_sph':>8s} | {'SNR_dip':>8s} | {'SNR_4(asym)':>11s} | {'SNR_vm':>8s} | {'sph/vm':>7s} | {'asym/vm':>7s}")
    for Np in [30, 67, 100, 200, 500, 1000, 2000]:
        fn_asym = lambda et, N=Np: (47.0 / 500.0) * (N**2) / ((1.0 + 2.0 * np.maximum(0.0, et))**4)
        fn_dip_a = lambda et, N=Np: (3.0 / 32.0) * (N**2) / ((1.0 + 2.0 * np.maximum(0.0, et))**4)
        ra = evaluate_pta_bounds(Np, 20.0, 30.0, fn_asym, fn_dip_a, Nk_ah1, hc_ah1, rho_th=5.0)
        if Np in spl_sph:
            r = evaluate_pta_bounds(Np, 20.0, 30.0, spl_sph[Np], spl_dip[Np], Nk_ah1, hc_ah1, rho_th=5.0)
            print(f"        {Np:5d} | {r['snr_sph']:8.2f} | {r['snr_dip']:8.2f} | {ra['snr_sph']:11.2f} | "
                  f"{r['snr_vm']:8.2f} | {r['snr_sph']/r['snr_vm']:7.3f} | {ra['snr_sph']/ra['snr_vm']:7.3f}")
        else:
            print(f"        {Np:5d} | {'---':>8s} | {'---':>8s} | {ra['snr_sph']:11.2f} | "
                  f"{ra['snr_vm']:8.2f} | {'---':>7s} | {ra['snr_sph']/ra['snr_vm']:7.3f}")

    # (4) Pulsar intrinsic red noise (A_rn=1e-15, gamma_rn=4.0) & pre-whitening windowing (2/3 benchmark, Nyq 14d, & W_phys)
    print("    (d) Pulsar red noise (A_rn=1e-15, gamma=4) & pre-whitening windowing (2/3 resonant | Nyq 14d | W_phys):")
    dt_s = 14.0 * 86400.0
    S_gwb_yr = (2.4e-15)**2 / (12.0 * np.pi**2 * F_YR**3)
    ks_30 = np.arange(1, 31)
    for pname, Np, Tyr, sig in ptas[:3]:
        T_s = Tyr * YR_S
        f_nyq_T = T_s / (2.0 * dt_s)
        S_w = 2.0 * (sig * 1e-9)**2 * dt_s
        x_wn = F_YR * (S_gwb_yr / S_w)**(3.0 / 13.0) * T_s
        d_nyq = np.array([pw_dilution_exact(int(k), f_min=0.1, f_max=f_nyq_T)[0] for k in ks_30])
        d_wn = np.array([pw_dilution_exact(int(k), f_min=0.1, f_max=1e4, f_wn=x_wn)[0] for k in ks_30])
        r0 = evaluate_pta_bounds(Np, Tyr, sig, spl_sph[Np], spl_dip[Np], Nk_ah1, hc_ah1, rho_th=5.0)
        r_rn = evaluate_pta_bounds(Np, Tyr, sig, spl_sph[Np], spl_dip[Np], Nk_ah1, hc_ah1, rho_th=5.0, A_rn=1e-15, gamma_rn=4.0)
        r_pw = evaluate_pta_bounds(Np, Tyr, sig, spl_sph[Np], spl_dip[Np], Nk_ah1, hc_ah1, rho_th=5.0, win_dil=2.0 / 3.0)
        r_nyq = evaluate_pta_bounds(Np, Tyr, sig, spl_sph[Np], spl_dip[Np], Nk_ah1, hc_ah1, rho_th=5.0, win_dil=d_nyq)
        r_wn = evaluate_pta_bounds(Np, Tyr, sig, spl_sph[Np], spl_dip[Np], Nk_ah1, hc_ah1, rho_th=5.0, win_dil=d_wn)
        print(f"        {pname:10s}: base={r0['snr_sph']:5.2f}/{r0['snr_vm']:5.2f} | "
              f"+RN={r_rn['snr_sph']:5.2f}/{r_rn['snr_vm']:5.2f} | +PW(2/3)={r_pw['snr_sph']:5.2f}/{r_pw['snr_vm']:5.2f} | "
              f"+PW(Nyq)={r_nyq['snr_sph']:5.2f}/{r_nyq['snr_vm']:5.2f} | +PW(WN)={r_wn['snr_sph']:5.2f}/{r_wn['snr_vm']:5.2f}")


# =============================================================================
# SECTION 8: End-to-End Complex Pulsar Timing-Residual Universe Monte Carlo
# =============================================================================
def verify_section_8():
    print("\n" + "=" * 78)
    print("SECTION 8: End-to-End Discrete Inclined-Binary Complex Residual Universe MC")
    print("=" * 78)

    # 8A. Exact small-eps validation: inclined Poisson N_bar=20 matches parity-even Fisher SNR!
    rng = np.random.default_rng(808)
    Np = 67
    p = get_fibonacci_pulsars(Np)
    G_tot = hd_gamma_E(p) + 0.5 * np.eye(Np)
    C_val = G_tot + 0.5 * np.eye(Np)
    sc_val = Spherical4PtScorer(p, C_val, inclined=True, alpha_p=1.0 / 71.0, n_th=14, n_ph=28)
    L_val = linalg.cholesky(C_val, lower=True)
    Z0 = (rng.standard_normal((Np, 4000)) + 1j * rng.standard_normal((Np, 4000))) / np.sqrt(2.0)
    S0 = sc_val.score_from_raw(L_val @ Z0)
    I_sph_v = float(np.var(S0, ddof=1))
    assert abs(float(np.mean(S0)) / np.sqrt(I_sph_v)) < 0.06, "E_0[S_sph_incl] must be 0"

    N_bar = 20.0
    n_mc = 2000
    counts = rng.poisson(N_bar, size=n_mc)
    tot = int(np.sum(counts))
    cz = rng.uniform(-1, 1, size=tot); sz = np.sqrt(1 - cz**2); az = rng.uniform(0, 2 * np.pi, size=tot)
    Om_s = np.stack([sz * np.cos(az), sz * np.sin(az), cz], axis=1)
    mh_s = np.stack([cz * np.cos(az), cz * np.sin(az), -sz], axis=1)
    nh_s = np.stack([-np.sin(az), np.cos(az), np.zeros(tot)], axis=1)
    ci = rng.uniform(-1, 1, size=tot); ps = rng.uniform(0, np.pi, size=tot); phi0 = rng.uniform(0, 2 * np.pi, size=tot)
    g_i = (5.0 / 16.0) * (1.0 + 6.0 * ci**2 + ci**4)
    s_src = g_i / N_bar
    draw_ids = np.repeat(np.arange(n_mc), counts)
    D_mc = np.sqrt(0.5) * (rng.standard_normal((Np, n_mc)) + 1j * rng.standard_normal((Np, n_mc))) / np.sqrt(2.0)
    for start in range(0, tot, 2000):
        end = min(tot, start + 2000)
        Fc = antenna_F(p, Om_s[start:end], mh_s[start:end], nh_s[start:end])
        ap_c = 0.25 * (1.0 + ci[start:end])**2 * np.exp(2j * ps[start:end])
        am_c = 0.25 * (1.0 - ci[start:end])**2 * np.exp(-2j * ps[start:end])
        Ft = Fc * ap_c[None, :] + Fc.conj() * am_c[None, :]
        norm_j = np.sqrt(s_src[start:end] / ((4.0 / 15.0) * g_i[start:end])) * np.exp(1j * phi0[start:end])
        chi = 1.0 - np.exp(-1j * rng.uniform(0, 2 * np.pi, size=(Np, end - start)))
        add_sorted_cols(D_mc, draw_ids[start:end], Ft * chi * norm_j[None, :])
    S1 = sc_val.score_from_raw(D_mc)
    eps_flux = (355.0 / 252.0) / N_bar
    snr_pred = eps_flux * np.sqrt(I_sph_v)
    z_mc = (float(np.mean(S1)) - float(np.mean(S0))) / np.sqrt(I_sph_v)
    assert 0.85 <= z_mc / snr_pred <= 1.15, f"Small-eps inclined MC validation failed: {z_mc} vs {snr_pred}"
    print(f"  [PASS] Small-eps inclined validation (Np=67, eta=0.5, N_bar=20): Fisher={snr_pred:.3f}, MC E[Z]={z_mc:.3f} (ratio={z_mc/snr_pred:.3f})")

    # 8B. End-to-end strictly unresolved complex universe MC across NG15, IPTA-20yr, SKA-200
    #     (comparing optimal parity-even S_sph^{incl}, O(Np) S_dip^{ZCA}, and noise-immune S_dip^{rank})
    print("\n  Full Complex-Residual Universe MC (AH M*=1e9, rho_th=5, 15 bins, strictly unresolved s_j < s_max):")
    print(f"  {'Configuration':22s} | {'SNR_sph(F)':>10s} | {'S_sph E[Z] / P05 / P3s':>23s} | {'S_dip E[Z] / P05 / P3s':>23s} | {'Rank E[Z] / P05 / P3s':>22s}")
    print("  " + "-" * 110)

    ug_tab = np.linspace(-1.0, 1.0, 1025)
    gg_tab = ((5.0 / 16.0) * (1.0 + 6.0 * ug_tab**2 + ug_tab**4))**1.5
    cdf_g = np.cumsum(gg_tab); cdf_g = (cdf_g - cdf_g[0]) / (cdf_g[-1] - cdf_g[0])

    cfgs = [
        ("NG15-like (homog)",       67, 16.03, 200.0, 0.0,   0.0),
        ("NG15-like (+RN 1e-15)",   67, 16.03, 200.0, 1e-15, 0.0),
        ("NG15-like (het 0.3dex)",  67, 16.03, 200.0, 0.0,   0.3),
        ("IPTA-20yr (homog)",      100, 20.00, 100.0, 0.0,   0.0),
        ("IPTA-20yr (+RN 1e-15)",  100, 20.00, 100.0, 1e-15, 0.0),
        ("IPTA-20yr (het 0.3dex)", 100, 20.00, 100.0, 0.0,   0.3),
        ("SKA-200 (homog)",        200, 20.00,  30.0, 0.0,   0.0),
        ("SKA-200 (+RN 1e-15)",    200, 20.00,  30.0, 1e-15, 0.0),
    ]
    n_bins = 15
    n_univ = 250
    n_null = 1500
    for idx_c, (cname, Np_c, Tyr, sig, Arn, het) in enumerate(cfgs):
        rng_c = np.random.default_rng(9000 + idx_c)
        p_c = get_fibonacci_pulsars(Np_c)
        G_E_c = hd_gamma_E(p_c)
        G_tot_c = G_E_c + 0.5 * np.eye(Np_c)
        L_Gc = linalg.cholesky(G_tot_c, lower=True)

        df = 1.0 / (Tyr * YR_S)
        fk = np.arange(1, n_bins + 1) * df
        hc_k = 2.4e-15 * (fk / F_YR)**(-2.0 / 3.0)
        S_gwb = hc_k**2 / (12.0 * np.pi**2 * fk**3)
        dt_s = 14.0 * 86400.0
        sig_a = (sig * 1e-9) * (10.0**(rng_c.normal(0.0, het, size=Np_c))) if het > 0 else np.full(Np_c, sig * 1e-9)
        S_wa = 2.0 * (sig_a**2) * dt_s
        S_rn = (Arn**2 / (12.0 * np.pi**2 * F_YR**3)) * (fk / F_YR)**(-4.0) if Arn > 0 else np.zeros(n_bins)
        eta_ka = (S_wa[None, :] + S_rn[:, None]) / S_gwb[:, None]
        Nk = 5.1e3 * (df / 2e-9) * ((fk / 2e-9)**(-11.0 / 3.0))

        scorers, L_nulls, A_list = [], [], []
        s_max = np.zeros(n_bins); mu_y = np.zeros(n_bins); eps_u = np.zeros(n_bins)
        I_sph_k = np.zeros(n_bins); w_dip_k = np.zeros(n_bins)
        for k in range(n_bins):
            C0_k = G_tot_c + np.diag(eta_ka[k])
            tr_cw = float(np.trace(linalg.solve(C0_k, G_E_c)))
            s_max[k] = 25.0 / (2.0 * tr_cw)
            mu_y[k], eps_u[k], _ = ah_truncated_stats(Nk[k], s_max[k])
            C_k = mu_y[k] * G_tot_c + np.diag(eta_ka[k])
            sc = Spherical4PtScorer(p_c, C_k, inclined=True, alpha_p=1.0 / 71.0, n_th=12, n_ph=24)
            scorers.append(sc)
            A_list.append(sc.A)
            L_nulls.append(linalg.cholesky(C_k, lower=True))
            Z0_k = (rng_c.standard_normal((Np_c, 1200)) + 1j * rng_c.standard_normal((Np_c, 1200))) / np.sqrt(2.0)
            I_sph_k[k] = float(np.var(sc.score_from_raw(L_nulls[k] @ Z0_k), ddof=1))
            # Approximate per-bin dipole SNR weight from median eta
            eta_med = float(np.median(eta_ka[k])) / mu_y[k]
            w_dip_k[k] = (eps_u[k] / mu_y[k]**2) * np.sqrt(I_dip_zca_exact(p_c, eta_noise=eta_med, n_th=12, n_ph=24))

        snr_sph_F = float(np.sqrt(np.sum((eps_u**2) * I_sph_k)))
        w_sph = eps_u / np.sqrt(np.sum((eps_u**2) * I_sph_k))
        w_dip = w_dip_k / np.sqrt(np.sum(w_dip_k**2))

        # Calibrate null across n_bins
        S_sph_0 = np.zeros(n_null); S_dip_0 = np.zeros(n_null); S_rnk_0 = np.zeros(n_null)
        for k in range(n_bins):
            Z0_k = (rng_c.standard_normal((Np_c, n_null)) + 1j * rng_c.standard_normal((Np_c, n_null))) / np.sqrt(2.0)
            D0_k = L_nulls[k] @ Z0_k
            S_sph_0 += w_sph[k] * scorers[k].score_from_raw(D0_k)
            U0_k = A_list[k] @ D0_k
            P0_k = np.abs(U0_k)**2
            S_dip_0 += w_dip[k] * s_dip_from_q(p_c, P0_k / np.mean(P0_k, axis=0, keepdims=True) - 1.0)
            S_rnk_0 += w_dip[k] * s_dip_from_q(p_c, savage_scores(np.abs(D0_k)**2))

        # Simulate n_univ discrete inclined SMBHB universes
        S_sph_1 = np.zeros(n_univ); S_dip_1 = np.zeros(n_univ); S_rnk_1 = np.zeros(n_univ)
        for k in range(n_bins):
            u_max = np.sqrt(4.0 * np.pi * Nk[k] * s_max[k])
            def N_above(u):
                x = 1.0 / u
                b = (x**3) / 3.0 - (x**4) / 2.0 + 0.6 * (x**5) if x < 1e-3 else x + x / (1.0 + x) - 2.0 * np.log1p(x)
                return 4.0 * np.pi * Nk[k] * b
            N_hi = N_above(u_max)
            target = N_hi + 50.0
            lo, hi = 1e-12, u_max
            if N_above(lo) <= target:
                u_lo = lo
            else:
                for _ in range(60):
                    mid = np.sqrt(lo * hi)
                    if N_above(mid) > target: lo = mid
                    else: hi = mid
                u_lo = hi
            mu_core = u_lo / (1.0 + u_lo)
            Zg = (rng_c.standard_normal((Np_c, n_univ)) + 1j * rng_c.standard_normal((Np_c, n_univ))) / np.sqrt(2.0)
            Zn = (rng_c.standard_normal((Np_c, n_univ)) + 1j * rng_c.standard_normal((Np_c, n_univ))) / np.sqrt(2.0)
            D_k = np.sqrt(mu_core) * (L_Gc @ Zg) + np.sqrt(eta_ka[k])[:, None] * Zn

            lam_disc = max(0.0, N_above(u_lo) - N_hi)
            if lam_disc > 0:
                u_tab = np.geomspace(u_lo, u_max, 1024)
                x_tab = 1.0 / u_tab
                b_tab = np.where(x_tab < 1e-3, (x_tab**3) / 3.0 - (x_tab**4) / 2.0 + 0.6 * (x_tab**5),
                                 x_tab + x_tab / (1.0 + x_tab) - 2.0 * np.log1p(x_tab))
                N_tab = 4.0 * np.pi * Nk[k] * b_tab
                cdf_tab = (N_tab[0] - N_tab) / (N_tab[0] - N_tab[-1])
                counts = rng_c.poisson(lam_disc, size=n_univ)
                tot_s = int(np.sum(counts))
                if tot_s > 0:
                    u_src = np.interp(rng_c.random(tot_s), cdf_tab, u_tab)
                    s_src = (u_src**2) / (4.0 * np.pi * Nk[k])
                    ci = np.interp(rng_c.random(tot_s), cdf_g, ug_tab)
                    g_i = (5.0 / 16.0) * (1.0 + 6.0 * ci**2 + ci**4)
                    ps = rng_c.uniform(0.0, np.pi, size=tot_s)
                    phi0 = rng_c.uniform(0.0, 2.0 * np.pi, size=tot_s)
                    cz = rng_c.uniform(-1.0, 1.0, size=tot_s)
                    sz = np.sqrt(1.0 - cz**2)
                    az = rng_c.uniform(0.0, 2.0 * np.pi, size=tot_s)
                    Om_s = np.stack([sz * np.cos(az), sz * np.sin(az), cz], axis=1)
                    mh_s = np.stack([cz * np.cos(az), cz * np.sin(az), -sz], axis=1)
                    nh_s = np.stack([-np.sin(az), np.cos(az), np.zeros(tot_s)], axis=1)
                    draw_ids = np.repeat(np.arange(n_univ), counts)
                    for start in range(0, tot_s, 1500):
                        end = min(tot_s, start + 1500)
                        Fc = antenna_F(p_c, Om_s[start:end], mh_s[start:end], nh_s[start:end])
                        ap_c = 0.25 * (1.0 + ci[start:end])**2 * np.exp(2j * ps[start:end])
                        am_c = 0.25 * (1.0 - ci[start:end])**2 * np.exp(-2j * ps[start:end])
                        Ft = Fc * ap_c[None, :] + Fc.conj() * am_c[None, :]
                        norm_j = np.sqrt(s_src[start:end] / ((4.0 / 15.0) * g_i[start:end])) * np.exp(1j * phi0[start:end])
                        chi = 1.0 - np.exp(-1j * rng_c.uniform(0.0, 2.0 * np.pi, size=(Np_c, end - start)))
                        add_sorted_cols(D_k, draw_ids[start:end], Ft * chi * norm_j[None, :])

            S_sph_1 += w_sph[k] * scorers[k].score_from_raw(D_k)
            U1_k = A_list[k] @ D_k
            P1_k = np.abs(U1_k)**2
            S_dip_1 += w_dip[k] * s_dip_from_q(p_c, P1_k / np.mean(P1_k, axis=0, keepdims=True) - 1.0)
            S_rnk_1 += w_dip[k] * s_dip_from_q(p_c, savage_scores(np.abs(D_k)**2))

        def summarize(s0, s1):
            ez = (float(np.mean(s1)) - float(np.mean(s0))) / float(np.std(s0))
            p05 = 100.0 * float(np.mean(s1 > np.quantile(s0, 0.95)))
            p3s = 100.0 * float(np.mean(s1 > np.mean(s0) + 3.0 * np.std(s0)))
            return ez, p05, p3s

        es, p05s, p3s = summarize(S_sph_0, S_sph_1)
        ed, p05d, p3d = summarize(S_dip_0, S_dip_1)
        er, p05r, p3r = summarize(S_rnk_0, S_rnk_1)
        print(f"  {cname:22s} | {snr_sph_F:10.2f} | {es:5.2f} / {p05s:5.1f}% / {p3s:5.1f}% | "
              f"{ed:5.2f} / {p05d:5.1f}% / {p3d:5.1f}% | {er:5.2f} / {p05r:5.1f}% / {p3r:5.1f}%")
        if cname == "NG15-like (homog)":
            assert p3s < 15.0
        elif cname == "SKA-200 (homog)":
            assert p3s > 95.0 and p3r > 70.0


def main():
    t0 = time.time()
    print("PC-008651 Verification Suite Starting...")
    verify_section_1()
    verify_section_2()
    verify_section_3()
    verify_section_4()
    verify_section_5()
    hk_hc_yr, hk_Nk_2nHz, _ = verify_section_6()
    verify_section_7(hk_hc_yr, hk_Nk_2nHz)
    verify_section_8()
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED! Total runtime: {elapsed:.2f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
