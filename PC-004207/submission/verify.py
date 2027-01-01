#!/usr/bin/env python3
"""
Verification & Reproducibility Suite for PC-4207 (PC-004207):
Parallel scattering of energetic protons in critically balanced solar-wind turbulence.

Self-contained Python 3 script using ONLY the standard library, numpy, and scipy.
Zero network access. Reproduces every benchmark, theorem, numerical table, convergence
check, sensitivity envelope, finite-nu0 analysis, and D_mumu(0) diagnostic reported
in SOLUTION.md, and exits 0 on success.
"""

import time
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve, splu
from scipy.special import wofz, jv, jvp, gamma as gamma_fn
from scipy.integrate import quad
from scipy.optimize import root, brentq, minimize

# ==============================================================================
# PHYSICAL CONSTANTS (CODATA / IAU SI)
# ==============================================================================
E_CHARGE = 1.602176634e-19
M_P = 1.67262192369e-27
M_E = 9.1093837015e-31
C_LIGHT = 2.99792458e8
MU0 = 4.0e-7 * np.pi
EPS0 = 8.8541878128e-12
AU_M = 1.495978707e11
MEV_J = 1.0e6 * E_CHARGE
MP_ME = M_P / M_E


def proton_kinematics(E_MeV, B0_nT):
    """Return (v [m/s], gamma, R_MV [MV], Omega [rad/s], r_g [m]) for a proton."""
    E_J = E_MeV * MEV_J
    gamma = 1.0 + E_J / (M_P * C_LIGHT**2)
    v = np.sqrt(1.0 - 1.0 / gamma**2) * C_LIGHT
    p = gamma * M_P * v
    R_MV = (p * C_LIGHT / E_CHARGE) / 1.0e6
    Omega = E_CHARGE * (B0_nT * 1.0e-9) / (gamma * M_P)
    r_g = v / Omega
    return v, gamma, R_MV, Omega, r_g


# ==============================================================================
# BENCHMARK A: Lang et al. (2024, arXiv:2406.05765) Eq. 10 & Table 5
# ==============================================================================
def lang24_eq10_au(E_MeV, B0_nT=6.27, dB_slab2_nT2=3.18, s=1.69, k_min_m=2.28e-10):
    """Piecewise 3-part slab QLT proton pMFP (Lang et al. 2024 Eq. 10, K=0)."""
    B0 = B0_nT * 1.0e-9
    dB_slab2 = dB_slab2_nT2 * 1.0e-18
    _, _, _, _, r_g = proton_kinematics(E_MeV, B0_nT)
    R = r_g * k_min_m
    pref = (3.0 * s * (r_g**2) * k_min_m) / (4.0 * np.pi * (s - 1.0)) * (B0**2 / dB_slab2)
    bracket = 1.0 + (8.0 / ((2.0 - s) * (4.0 - s))) * (R**(-s))
    return (pref * bracket) / AU_M


def chen24_empirical_mfp_au(E_MeV, r_au):
    """Chen et al. (2024, arXiv:2403.08141) PSP Orbits 5-13 empirical scaling (fitted 0.062-0.8 AU)."""
    v, *_ = proton_kinematics(E_MeV, 6.27)
    E_keV = E_MeV * 1.0e3
    # kappa_par = 5.16e18 * r_au^1.17 * E_keV^0.71 cm^2/s = 5.16e14 * ... m^2/s
    kappa_m2s = 5.16e14 * (r_au**1.17) * (E_keV**0.71)
    return (3.0 * kappa_m2s / v) / AU_M


# ==============================================================================
# BENCHMARK B: Exact 3D Critically Balanced GS95 QLT (Chandran 2000; YL02/08)
# ==============================================================================
def gs95_qlt_Dmumu(E_MeV, B0_nT, n_cm3, L_m, M_A, mu_grid, f_shear=0.80, f_pseudo=0.20,
                   n_harm=(1, 2), kmax_di=0.5):
    """
    Exact 3D axisymmetric Goldreich-Sridhar (1995) / CLV02 QLT with Alfven dispersion
    omega = +- k_par v_A and exponential critical-balance envelope:
      I^A(k) = f_shear * (M_A^{2/3} B0^2 L^{-1/3} / (6*pi)) * k_perp^{-10/3} * exp(-L^{1/3}|k_par|/(M_A^{4/3} k_perp^{2/3}))
    Normalized so int_{k_perp>=1/L} d^3k (I^A + I^P) = M_A^2 B0^2.
    """
    v, _, _, _, r_g = proton_kinematics(E_MeV, B0_nT)
    B0_T = B0_nT * 1.0e-9
    n_m3 = n_cm3 * 1.0e6
    v_A = B0_T / np.sqrt(MU0 * n_m3 * M_P)
    R_dim = r_g / L_m
    d_i = C_LIGHT / np.sqrt(n_m3 * E_CHARGE**2 / (EPS0 * M_P))
    x_p_max = max(kmax_di * L_m / d_i, 10.0)

    lnxp = np.linspace(0.0, np.log(x_p_max), 320)
    dlnxp = lnxp[1] - lnxp[0]
    xp = np.exp(lnxp)

    D_s = np.zeros_like(mu_grid)
    D_p = np.zeros_like(mu_grid)
    for idx_m, mu in enumerate(mu_grid):
        mu_abs = abs(mu)
        sin_a = np.sqrt(max(1.0 - mu**2, 0.0))
        vs, vp = 0.0, 0.0
        for n in n_harm:
            for sgn_w in (-1.0, 1.0):
                mu_eff = abs(mu_abs - sgn_w * (v_A / v))
                if mu_eff < 1e-6:
                    continue
                x_par = n / (R_dim * mu_eff)
                arg_exp = x_par / ((M_A**(4.0 / 3.0)) * (xp**(2.0 / 3.0)))
                mask = arg_exp < 300.0
                if not np.any(mask):
                    continue
                em = np.exp(-arg_exp[mask])
                xpm = xp[mask]
                Wm = xpm * R_dim * sin_a
                pref = (np.pi / 3.0) * (v / L_m) * (M_A**(2.0 / 3.0)) * (1.0 - mu**2) / (R_dim**2 * mu_eff)
                jsq_s = (n**2) * (jv(n, Wm)**2) / np.maximum(Wm**2, 1e-30)
                jsq_p = (x_par**2 / (x_par**2 + xpm**2)) * (jvp(n, Wm, 1)**2)
                vs += pref * f_shear * np.sum((xpm**(-4.0 / 3.0)) * em * jsq_s) * dlnxp
                vp += pref * f_pseudo * np.sum((xpm**(-4.0 / 3.0)) * em * jsq_p) * dlnxp
        D_s[idx_m] = vs
        D_p[idx_m] = vp
    return D_s, D_p


# ==============================================================================
# PILLAR 1: Exact Dual Variational Theorem, Mirror-Bottleneck Limit, & VFP Solver
# ==============================================================================
def harmonic_face_D(D_func_mu, mu_left, mu_right, p_sing=0.0):
    """Exact harmonic average of D(mu) across [mu_left, mu_right]."""
    if mu_left < 0.0 < mu_right:
        if p_sing >= 1.0:
            return 0.0
        i1, _ = quad(lambda m: 1.0 / D_func_mu(m), mu_left, 0.0, points=[0.0], epsabs=1e-13, epsrel=1e-11)
        i2, _ = quad(lambda m: 1.0 / D_func_mu(m), 0.0, mu_right, points=[0.0], epsabs=1e-13, epsrel=1e-11)
        return (mu_right - mu_left) / (i1 + i2)
    i0, _ = quad(lambda m: 1.0 / D_func_mu(m), mu_left, mu_right, epsabs=1e-13, epsrel=1e-11)
    return (mu_right - mu_left) / i0


def precompute_harmonic_faces(D_func_mu, Nmu, p_sing=0.0):
    """Precompute unit harmonic face conductances D_face[0..Nmu-2] once per (D_shape, Nmu)."""
    dmu = 2.0 / Nmu
    mu_c = -1.0 + (np.arange(Nmu) + 0.5) * dmu
    return np.array([harmonic_face_D(D_func_mu, mu_c[j], mu_c[j + 1], p_sing=p_sing)
                     for j in range(Nmu - 1)])


def solve_vfp_periodic(B_func, D_func_mu, p_sing=0.0, L=1.0, v=1.0, Ns=64, Nmu=128,
                       scheme="mimetic", D_face_pre=None, return_residuals=False):
    """
    Vectorized flux-tube-conserving finite-volume solver for the periodic steady-state 1D+mu VFP cell problem:
        d/ds( (v*mu/B) * chi ) + d/dmu( -(v*(1-mu^2)*B'/(2*B^2))*chi - (D/B)*dchi/dmu ) = v*mu/B.
    scheme="mimetic":   exact discrete skew-symmetric central differencing (zero numerical viscosity).
    scheme="sg":        central-s + Scharfetter-Gummel in mu (captures p>=1 boundary layer as nu->inf).
    scheme="upwind_sg": monotone upwind-s + Scharfetter-Gummel in mu (oscillation-free on sharp B(s)).
    """
    ds = L / Ns
    dmu = 2.0 / Nmu
    s_f = np.arange(Ns) * ds
    mu_c = -1.0 + (np.arange(Nmu) + 0.5) * dmu
    mu_f = -1.0 + np.arange(Nmu + 1) * dmu

    invB_f = 1.0 / B_func(s_f)
    invB_fp = np.roll(invB_f, -1)
    invB_c = 0.5 * (invB_f + invB_fp)
    alpha_c = (invB_f - invB_fp) / ds

    if D_face_pre is None:
        D_face = precompute_harmonic_faces(D_func_mu, Nmu, p_sing=p_sing)
    else:
        D_face = D_face_pre

    N = Ns * Nmu
    I, J = np.meshgrid(np.arange(Ns), np.arange(Nmu), indexing="ij")
    row_id = (I * Nmu + J).ravel()
    ip_id = (((I + 1) % Ns) * Nmu + J).ravel()
    im_id = (((I - 1) % Ns) * Nmu + J).ravel()

    if scheme == "upwind_sg":
        mu_2d = np.broadcast_to(mu_c[None, :], (Ns, Nmu))
        invB_fp_2d = np.broadcast_to(invB_fp[:, None], (Ns, Nmu))
        invB_f_2d = np.broadcast_to(invB_f[:, None], (Ns, Nmu))
        pos = (mu_2d > 0).ravel()
        neg = ~pos
        diag = np.zeros(N)
        diag[pos] += (v * mu_2d.ravel()[pos] * invB_fp_2d.ravel()[pos]) / ds
        diag[neg] += (-v * mu_2d.ravel()[neg] * invB_f_2d.ravel()[neg]) / ds
        rows_l = [row_id[pos], row_id[neg]]
        cols_l = [im_id[pos], ip_id[neg]]
        vals_l = [(-v * mu_2d.ravel()[pos] * invB_f_2d.ravel()[pos]) / ds,
                  (v * mu_2d.ravel()[neg] * invB_fp_2d.ravel()[neg]) / ds]
    else:
        c_p = (0.5 * v * mu_c[None, :] * invB_fp[:, None] / ds).ravel()
        c_m = (0.5 * v * mu_c[None, :] * invB_f[:, None] / ds).ravel()
        diag = c_p - c_m
        rows_l = [row_id, row_id]
        cols_l = [ip_id, im_id]
        vals_l = [c_p, -c_m]

    I_f, J_f = np.meshgrid(np.arange(Ns), np.arange(Nmu - 1), indexing="ij")
    id_lo = (I_f * Nmu + J_f).ravel()
    id_hi = (I_f * Nmu + (J_f + 1)).ravel()
    one_m_mu2 = (1.0 - mu_f[1:Nmu]**2)[None, :]

    if scheme == "mimetic":
        m_face = (-0.25 * v * one_m_mu2 * alpha_c[:, None] / dmu).ravel()
        De_face = (D_face[None, :] * invB_c[:, None] / (dmu**2)).ravel()
        np.add.at(diag, id_lo, m_face + De_face)
        np.add.at(diag, id_hi, -m_face + De_face)
        rows_l.extend([id_lo, id_hi])
        cols_l.extend([id_hi, id_lo])
        vals_l.extend([m_face - De_face, -m_face - De_face])
    else:
        u_face = (-0.5 * v * one_m_mu2 * alpha_c[:, None]).ravel()
        De = (D_face[None, :] * invB_c[:, None]).ravel()

        def bern_vec(x):
            out = np.empty_like(x)
            small = np.abs(x) < 1e-8
            big_p = x > 500.0
            big_m = x < -500.0
            mid = ~(small | big_p | big_m)
            out[small] = 1.0 - 0.5 * x[small] + (x[small]**2) / 12.0
            out[big_p] = 0.0
            out[big_m] = -x[big_m]
            out[mid] = x[mid] / np.expm1(x[mid])
            return out

        zero_D = De <= 1e-35
        a_lo = np.empty_like(u_face)
        a_hi = np.empty_like(u_face)
        a_lo[zero_D] = np.maximum(u_face[zero_D], 0.0) / dmu
        a_hi[zero_D] = np.minimum(u_face[zero_D], 0.0) / dmu
        nz = ~zero_D
        Pe = u_face[nz] * dmu / De[nz]
        a_lo[nz] = (De[nz] / (dmu**2)) * bern_vec(-Pe)
        a_hi[nz] = -(De[nz] / (dmu**2)) * bern_vec(Pe)
        np.add.at(diag, id_lo, a_lo)
        np.add.at(diag, id_hi, -a_hi)
        rows_l.extend([id_lo, id_hi])
        cols_l.extend([id_hi, id_lo])
        vals_l.extend([a_hi, -a_lo])

    rows_l.append(row_id); cols_l.append(row_id); vals_l.append(diag)
    A = sparse.csc_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))), shape=(N, N))
    rhs = (v * mu_c[None, :] * invB_c[:, None]).ravel()

    w = np.repeat(invB_c, Nmu) * (ds * dmu)
    w /= np.sum(w)
    A_aug = sparse.bmat([[A, w[:, None]], [w[None, :], None]], format="csc")
    sol = spsolve(A_aug, np.concatenate([rhs, [0.0]]))
    chi = sol[:N].reshape(Ns, Nmu)

    chi_ip = np.roll(chi, -1, axis=0)
    if scheme == "upwind_sg":
        chi_face = np.where(mu_c[None, :] > 0, chi, chi_ip)
    else:
        chi_face = 0.5 * (chi + chi_ip)
    J_face = np.sum(v * mu_c[None, :] * invB_fp[:, None] * chi_face, axis=1) * (dmu / 2.0)
    D_eff = np.mean(J_face) / np.mean(invB_c)
    ferr = (np.max(J_face) - np.min(J_face)) / max(abs(np.mean(J_face)), 1e-30)

    chi_plus = 0.5 * (chi + chi[:, ::-1])
    chi_minus = 0.5 * (chi - chi[:, ::-1])
    dp = (chi_plus[:, 1:] - chi_plus[:, :-1]) / dmu
    dm = (chi_minus[:, 1:] - chi_minus[:, :-1]) / dmu
    w_face = invB_c[:, None] * D_face[None, :] * ds * dmu
    norm_tot = np.sum(invB_c) * ds * 2.0
    D_plus = np.sum(w_face * dp**2) / norm_tot
    D_minus = np.sum(w_face * dm**2) / norm_tot
    eerr = abs((D_plus + D_minus) - D_eff) / max(abs(D_eff), 1e-30)
    if not return_residuals:
        return D_eff, D_plus, D_minus, ferr, eerr
    # Compute exact finite-nu0 hemispheric residuals R_+ and R_- from Theorem 1B'
    j0p = Nmu // 2
    j0m = j0p - 1
    mu_p = mu_c[j0p:]
    mu_m = mu_c[:j0p]
    chibar_p = 2.0 * np.sum(mu_p[None, :] * chi[:, j0p:], axis=1) * dmu
    chibar_m = 2.0 * np.sum(np.abs(mu_m)[None, :] * chi[:, :j0p], axis=1) * dmu
    Bp_gt = alpha_c > 0
    chi0 = np.where(Bp_gt, chi[:, j0p], chi[:, j0m])
    Bp_over_B = alpha_c / invB_c
    R_plus = np.sum(Bp_over_B[Bp_gt] * (chibar_p[Bp_gt] - chi0[Bp_gt])) * ds / L
    R_minus = np.sum(np.abs(Bp_over_B[~Bp_gt]) * (chi0[~Bp_gt] - chibar_m[~Bp_gt])) * ds / L
    return D_eff, D_plus, D_minus, ferr, eerr, R_plus, R_minus


def compute_exact_vfp_bounds(B_func, D_func_mu, p_sing=0.0, L=1.0, v=1.0, Ns=1024):
    """Compute exact lower bound D_BA, upper bound D_harm, local D_loc, and singular limit D_ceil."""
    s_edge = np.linspace(0.0, L, Ns + 1)
    s_c = 0.5 * (s_edge[:-1] + s_edge[1:])
    B = B_func(s_c)
    Bmax = np.max(B)
    mean_invB = np.mean(1.0 / B)
    mean_B = np.mean(B)
    TV_B = np.sum(np.abs(np.diff(B_func(s_edge))))
    D_ceil = (v * L) / (2.0 * mean_invB * TV_B)

    if p_sing >= 1.0:
        D_loc = np.inf
        D_harm = np.inf
    else:
        I_loc, _ = quad(lambda m: (1.0 - m**2)**2 / D_func_mu(m), 0.0, 1.0, epsabs=1e-13, epsrel=1e-11)
        D_loc = 0.25 * (v**2) * I_loc
        D_harm = D_loc / (mean_invB * mean_B)

    def integ_BA(M):
        mu_s = np.sqrt(np.maximum(1.0 - M * B, 1e-30))
        return M**2 / np.mean(mu_s * D_func_mu(mu_s) / (B**2))

    I_BA, _ = quad(integ_BA, 0.0, 1.0 / Bmax, epsabs=1e-13, epsrel=1e-11, limit=200)
    D_BA = (v**2 / (8.0 * mean_invB)) * I_BA
    return D_BA, D_harm, D_loc, D_ceil


def solve_thin_mirror_exact(M, p_exp, nu0, Nmu=250):
    """
    Exact eigenfunction solution for the periodic single-mirror (thin-mirror) array (Theorem 1B'):
      D_par(nu0) = (v*L/2)*<e0, (R - E(nu0))^{-1} e0> + v*L/4,   E(nu0) = exp(-nu0*L*M_tilde),
      dD_par/dnu0 = -(v*L^2/2)*<w, M_tilde E(nu0) w> < 0  for all nu0 in (0, inf).
    Returns (D_eff, D_ceil_grid, dD_dnu_exact) in units of v*L = 1.
    """
    mu_c = np.sqrt(1.0 - 1.0 / M)
    dmu = 1.0 / Nmu
    mu = (np.arange(Nmu) + 0.5) * dmu
    mu_f = np.arange(Nmu + 1) * dmu
    D_f = (1.0 - mu_f[1:Nmu]**2) * (mu_f[1:Nmu]**p_exp)
    diag = np.zeros(Nmu)
    diag[:-1] += D_f / (dmu**2)
    diag[1:] += D_f / (dmu**2)
    S = np.diag(diag) + np.diag(-D_f / (dmu**2), 1) + np.diag(-D_f / (dmu**2), -1)
    inv_sm = 1.0 / np.sqrt(mu)
    M_op = (inv_sm[:, None] * S) * inv_sm[None, :]
    evals, evecs = np.linalg.eigh(M_op)
    evals = np.maximum(evals, 0.0)
    e0 = np.sqrt(2.0 * mu * dmu)
    e0 /= np.linalg.norm(e0)
    R = np.where(mu > mu_c, 1.0, -1.0)
    r0 = np.sum(R * e0**2)
    D_ceil_grid = 0.5 * (r0 / (1.0 - r0)) + 0.25
    ex = np.exp(-nu0 * evals)
    E = (evecs * ex[None, :]) @ evecs.T
    w = np.linalg.solve(np.diag(R) - E, e0)
    D_eff = 0.5 * np.dot(e0, w) + 0.25
    w_v = evecs.T @ w
    dD_dnu_exact = -0.5 * np.sum(evals * ex * (w_v**2))
    return D_eff, D_ceil_grid, dD_dnu_exact


def solve_nonlocal_counterexample(nu0):
    """
    Exact 4-state spatially uniform two-mirror ring with nested mirrors and non-local
    symmetric PSD jump scattering S0 (0<->2 and 1<->3 rate 100; 0<->1 rate 0.01):
    satisfies all abstract (A, S0) hypotheses of Theorem 1A (nu0*D strictly increasing)
    and has the exact same Theorem 1B nu0->inf limit D_inf = 0.018653, yet dips to
    0.6130 * D_inf at nu0 = 0.01 (0.6438 * D_inf at nu0 = 1.0) before rising back to D_inf.
    """
    mu = np.array([0.2, 0.4, 0.6, 0.8])
    w_mu = np.array([0.05, 0.70, 0.20, 0.05])
    Ls = [0.5, 0.5]
    P_masks = [np.array([False, False, True, True]), np.array([False, False, False, True])]
    W = np.array([
        [0.0, 0.01, 100.0, 0.0],
        [0.01, 0.0, 0.0, 100.0],
        [100.0, 0.0, 0.0, 0.0],
        [0.0, 100.0, 0.0, 0.0],
    ])
    S0 = nu0 * (np.diag(W.sum(1)) - W)
    K, Ltot, Nmu = 2, 1.0, 4
    wm = w_mu * mu
    sm = np.sqrt(wm)
    inv_sm = 1.0 / sm
    wm_tot = np.sum(wm)
    R_tot = sum((1.0 - np.sum(wm[p]) / wm_tot) / (np.sum(wm[p]) / wm_tot) for p in P_masks)
    D_inf = wm_tot * Ltot / (2.0 * R_tot)

    M_op = (inv_sm[:, None] * S0) * inv_sm[None, :]
    evals, evecs = np.linalg.eigh(M_op)
    evals = np.maximum(evals, 0.0)
    sm_v = evecs.T @ sm
    Ntot = 2 * K * Nmu
    A = np.zeros((Ntot, Ntot))
    rhs = np.zeros(Ntot)
    x = 0.5 * evals
    ex = np.exp(-x)
    p1 = np.where(x > 1e-10, (1.0 - ex) / np.maximum(x, 1e-30), 1.0 - 0.5 * x + x**2 / 6.0)
    p2 = np.where(x > 1e-7, (x - 1.0 + ex) / np.maximum(x**2, 1e-30), 0.5 - x / 6.0 + x**2 / 24.0)
    Ek = (evecs * ex[None, :]) @ evecs.T
    bk = 0.5 * (evecs @ (p1 * sm_v))
    I_m = np.eye(Nmu)
    for k in range(K):
        kp = (k + 1) % K
        Pk = P_masks[k].astype(float)[:, None]
        Qk = 1.0 - Pk
        rp, rm = 2 * kp * Nmu, (2 * k + 1) * Nmu
        cp_k, cp_kp = 2 * k * Nmu, 2 * kp * Nmu
        cm_k, cm_kp = (2 * k + 1) * Nmu, (2 * kp + 1) * Nmu
        A[rp:rp + Nmu, cp_kp:cp_kp + Nmu] += I_m
        A[rp:rp + Nmu, cp_k:cp_k + Nmu] -= Pk * Ek
        A[rp:rp + Nmu, cm_kp:cm_kp + Nmu] -= Qk * Ek
        rhs[rp:rp + Nmu] += Pk[:, 0] * bk - Qk[:, 0] * bk
        A[rm:rm + Nmu, cm_k:cm_k + Nmu] += I_m
        A[rm:rm + Nmu, cm_kp:cm_kp + Nmu] -= Pk * Ek
        A[rm:rm + Nmu, cp_k:cp_k + Nmu] -= Qk * Ek
        rhs[rm:rm + Nmu] += -Pk[:, 0] * bk + Qk[:, 0] * bk
    A_aug = np.zeros((Ntot + 1, Ntot + 1))
    A_aug[:Ntot, :Ntot] = A
    g = np.zeros(Ntot)
    g[:Nmu] = sm
    A_aug[:Ntot, Ntot] = g
    A_aug[Ntot, :Ntot] = g
    sol = np.linalg.solve(A_aug, np.concatenate([rhs, [0.0]]))[:Ntot]
    tot = 0.0
    for k in range(K):
        up0 = sol[2 * k * Nmu:(2 * k + 1) * Nmu]
        umL = sol[(2 * k + 1) * Nmu:(2 * k + 2) * Nmu]
        int_p = 0.5 * (p1 * (evecs.T @ up0)) + 0.25 * (p2 * sm_v)
        int_m = 0.5 * (p1 * (evecs.T @ umL)) - 0.25 * (p2 * sm_v)
        tot += np.sum(sm_v * (int_p - int_m))
    return tot / (2.0 * Ltot), D_inf


def verify_bell25_single_mirror(Bmax_B0=4.0, h_over_L=0.25, Ns=120, Nmu=160, nu_small=1e-4):
    """Benchmark C: Bell et al. (2025, 2504.06140) Eq. (21) single mirror between isotropic plates."""
    L, v = 1.0, 1.0
    dx, dmu = (2.0 * L) / Ns, 2.0 / Nmu
    x_f = -L + np.arange(Ns + 1) * dx
    mu_c = -1.0 + (np.arange(Nmu) + 0.5) * dmu
    mu_f = -1.0 + np.arange(Nmu + 1) * dmu

    B_fn = lambda x: 1.0 + (Bmax_B0 - 1.0) / np.cosh(x / (h_over_L * L))
    B_plate = B_fn(L)
    invB_f = 1.0 / B_fn(x_f)
    invB_c = 0.5 * (invB_f[:-1] + invB_f[1:])
    alpha_c = (invB_f[:-1] - invB_f[1:]) / dx

    N = Ns * Nmu
    rows, cols, vals = [], [], []
    rhs = np.zeros(N)

    def idx(i, j):
        return i * Nmu + j

    for i in range(Ns):
        for j in range(Nmu):
            row = idx(i, j)
            diag = 0.0
            if mu_c[j] > 0.0:
                diag += v * mu_c[j] * invB_f[i + 1] / dx
                if i > 0:
                    rows.append(row); cols.append(idx(i - 1, j)); vals.append(-v * mu_c[j] * invB_f[i] / dx)
                else:
                    rhs[row] += v * mu_c[j] * invB_f[0] / dx
            else:
                diag += (-v * mu_c[j]) * invB_f[i] / dx
                if i < Ns - 1:
                    rows.append(row); cols.append(idx(i + 1, j)); vals.append(v * mu_c[j] * invB_f[i + 1] / dx)
            if j < Nmu - 1:
                u_p = -0.5 * v * (1.0 - mu_f[j + 1]**2) * alpha_c[i]
                D_p = 0.5 * nu_small * (1.0 - mu_f[j + 1]**2) * invB_c[i] / (dmu**2)
                diag += max(u_p, 0.0) / dmu + D_p
                rows.append(row); cols.append(idx(i, j + 1)); vals.append(min(u_p, 0.0) / dmu - D_p)
            if j > 0:
                u_m = -0.5 * v * (1.0 - mu_f[j]**2) * alpha_c[i]
                D_m = 0.5 * nu_small * (1.0 - mu_f[j]**2) * invB_c[i] / (dmu**2)
                diag += -min(u_m, 0.0) / dmu + D_m
                rows.append(row); cols.append(idx(i, j - 1)); vals.append(-max(u_m, 0.0) / dmu - D_m)
            rows.append(row); cols.append(row); vals.append(diag)

    f = spsolve(sparse.csc_matrix((vals, (rows, cols)), shape=(N, N)), rhs).reshape(Ns, Nmu)
    n_L = 0.5 * np.sum(f[0, :]) * dmu
    n_R = 0.5 * np.sum(f[-1, :]) * dmu
    j_L = 0.5 * np.sum(v * mu_c * f[0, :]) * dmu
    j_R = 0.5 * np.sum(v * mu_c * f[-1, :]) * dmu
    D_m_num = 0.5 * (j_L + j_R) * (2.0 * L) / (n_L - n_R)
    r_ex = B_plate / Bmax_B0
    D_m_exact = 0.5 * v * L * r_ex / np.sqrt(1.0 - r_ex)
    return D_m_num, D_m_exact, abs(j_L - j_R) / j_L


# ==============================================================================
# PILLAR 2: Exact Linear Kinetic Vlasov TTD & Quasi-Slab Fast Modes
# ==============================================================================
def Z_disp(z):
    return 1j * np.sqrt(np.pi) * wofz(z)


_VLASOV_CACHE = {}


def fast_mode_vlasov_table(beta_p, tau=1.0, Nth=120):
    """Exact drift-kinetic Vlasov (Barnes 1966) least-damped compressive fast-mode branch."""
    key = (round(float(beta_p), 6), round(float(tau), 4), Nth)
    if key in _VLASOV_CACHE:
        return _VLASOV_CACHE[key]
    th = np.linspace(0.005, 0.5 * np.pi - 0.005, Nth)
    vph, gam = np.zeros(Nth), np.zeros(Nth)
    for k_i, t in enumerate(th):
        st2, ct = np.sin(t)**2, np.cos(t)

        def resid(x):
            w = x[0] + 1j * x[1]
            zp = w / (ct * np.sqrt(beta_p))
            ze = w / (ct * np.sqrt((beta_p / tau) * MP_ME))
            xip, xie = 1.0 + zp * Z_disp(zp), 1.0 + ze * Z_disp(ze)
            denom = xip + tau * xie
            M_num = (-2.0 * (xip - 1.0) - (2.0 / tau) * (xie - 1.0)) * denom + (xie - xip)**2
            F = (w**2 - 1.0) * denom - st2 * (beta_p / 2.0) * M_num
            return [F.real, F.imag]

        guesses = [(1.0, -1e-4), (1.05, -0.02), (np.sqrt(1.0 + beta_p * (1.0 + 1.0 / tau)), -0.02)]
        if k_i > 0:
            guesses.insert(0, (vph[k_i - 1], -gam[k_i - 1] * vph[k_i - 1]))
        best_w, best_r = None, 1e9
        for wr, wi in guesses:
            sol = root(resid, [wr, wi], method="hybr")
            if sol.success and sol.x[0] > 0.5 and sol.x[1] <= 1e-7 and np.hypot(*resid(sol.x)) < 1e-8:
                r = -sol.x[1] / sol.x[0]
                if r < best_r:
                    best_r, best_w = r, sol.x[0] + 1j * sol.x[1]
        vph[k_i], gam[k_i] = best_w.real, max(-best_w.imag / best_w.real, 0.0)
    _VLASOV_CACHE[key] = (th, vph, gam)
    return th, vph, gam


def gamma_hou25_kvph(theta, beta_p, mp_me=MP_ME):
    """Low-beta collisionless TTD damping rate (Ginzburg 1962; Hou+25 Eq. 3)."""
    st, ct = np.sin(theta), np.cos(theta)
    return (np.sqrt(np.pi * beta_p) / 4.0) * (st**2 / ct) * (
        np.sqrt(1.0 / mp_me) * np.exp(-1.0 / (mp_me * beta_p * ct**2)) + 5.0 * np.exp(-1.0 / (beta_p * ct**2))
    )


def fast_mode_Dmumu_and_mfp(E_MeV, B0_nT, n_cm3, L_m, M_Atot, f_fast, beta_p,
                            damping_mode="vlasov", C_hou=1.1, include_wandering=True,
                            kmax_di=0.5, tau=1.0, mu_grid=None):
    """
    Compute exact TTD-damped quasi-slab fast-mode pitch-angle diffusion D_G(mu) + D_T(mu)
    and parallel mean free path lambda_par [AU] (Hou+25 cascade-damping spectrum + YL08/Yan+26
    NLT TTD/mirroring + exact Bessel gyroresonance n=1,2 + optional YL08 field-line wandering).
    """
    M_Af = M_Atot * np.sqrt(f_fast)
    v, _, _, _, r_g = proton_kinematics(E_MeV, B0_nT)
    B0_T = B0_nT * 1.0e-9
    n_m3 = n_cm3 * 1.0e6
    v_A = B0_T / np.sqrt(MU0 * n_m3 * M_P)
    d_i = C_LIGHT / np.sqrt(n_m3 * E_CHARGE**2 / (EPS0 * M_P))
    x_max = (kmax_di / d_i) * L_m
    R_dim = r_g / L_m
    th_tab, vph_tab, gam_tab = fast_mode_vlasov_table(beta_p, tau=tau, Nth=120)

    def damp_ratio(x, theta):
        if damping_mode == "undamped":
            return np.zeros_like(theta)
        if include_wandering:
            td = np.sqrt((M_Atot**2) * np.cos(theta) / (27.0 * np.sqrt(x)) +
                         ((M_Atot**2) * (np.sin(theta)**2) / x)**(1.0 / 3.0))
            dth = np.arctan(td)
            th_eff = np.minimum(np.sqrt(theta**2 + dth**2), 0.5 * np.pi - 0.005)
        else:
            th_eff = theta
        if damping_mode == "vlasov":
            vph_vA = np.interp(th_eff, th_tab, vph_tab)
            g_kvph = np.interp(th_eff, th_tab, gam_tab)
        else:
            vph_vA = np.ones_like(th_eff)
            g_kvph = gamma_hou25_kvph(th_eff, beta_p)
        if C_hou > 0.0:
            ang_fac = C_hou * (1.0 + 2.0 * np.sin(th_eff)**2) / np.maximum(np.sin(th_eff), 1e-4)
        else:
            ang_fac = 1.0
        return (x**0.5) * (vph_vA**2) * g_kvph / (ang_fac * M_Af**2)

    if mu_grid is None:
        mu_grid = np.linspace(0.01, 0.99, 55)
    th_q = np.linspace(1e-4, 0.5 * np.pi - 1e-3, 140)
    dth_q = th_q[1] - th_q[0]
    u_q, sec_q = np.tan(th_q), 1.0 / np.cos(th_q)
    vph_q = np.interp(th_q, th_tab, vph_tab) if damping_mode == "vlasov" else np.ones_like(th_q)

    D_G = np.zeros_like(mu_grid)
    D_T = np.zeros_like(mu_grid)
    lnx = np.linspace(0.0, np.log(max(x_max, 1.01)), 65)
    dlnx = lnx[1] - lnx[0]
    X2, TH2 = np.meshgrid(np.exp(lnx), th_q, indexing="ij")
    XI2, ST2 = np.cos(TH2), np.sin(TH2)
    EXP_D2 = np.exp(-np.minimum(damp_ratio(X2, TH2), 200.0))
    VPH2 = np.interp(TH2, th_tab, vph_tab) if damping_mode == "vlasov" else np.ones_like(TH2)
    act = EXP_D2 > 1e-30
    base_T = ((X2**(-1.5)) * XI2 * ST2 * EXP_D2)[act]
    w2_base = (X2 * ST2 * R_dim)[act]
    vph_shift = ((VPH2 * v_A / v) / np.maximum(XI2, 1e-6))[act]
    pref_G_base = 0.25 * np.pi * (v / L_m) * (M_Af**2) / (R_dim**2) * dth_q
    pref_T_base = 0.5 * np.sqrt(np.pi) * (v / L_m) * (M_Af**1.5) / (R_dim**2) * dlnx * dth_q

    for idx_m, mu in enumerate(mu_grid):
        sin_a = np.sqrt(max(1.0 - mu**2, 0.0))
        val_G = 0.0
        for n in (1, 2):
            for sgn_w in (-1.0, 1.0):
                mu_eff = np.abs(mu - sgn_w * (vph_q * v_A / v) * sec_q)
                valid = mu_eff > 1e-6
                x_par = np.where(valid, n / (R_dim * np.maximum(mu_eff, 1e-12)), 1e30)
                x = x_par * sec_q
                valid = valid & (x >= 1.0) & (x <= x_max)
                if not np.any(valid):
                    continue
                dr = damp_ratio(x[valid], th_q[valid])
                v2 = dr < 40.0
                if not np.any(v2):
                    continue
                xv, xpv, mev, uv = x[valid][v2], x_par[valid][v2], mu_eff[valid][v2], u_q[valid][v2]
                W = (xpv * uv) * R_dim * sin_a
                jnp = jvp(n, W, 1)
                val_G += pref_G_base * (1.0 - mu**2) * np.sum((xpv**2) * (xv**(-3.5)) / mev * uv * (jnp**2) * np.exp(-dr[v2]))
        D_G[idx_m] = val_G
        if sin_a > 1e-6 and base_T.size > 0:
            denom_m = (1.0 - mu**2) * M_Af
            arg_p = (mu - vph_shift)**2 / denom_m
            arg_m = (mu + vph_shift)**2 / denom_m
            m2 = (arg_p < 40.0) | (arg_m < 40.0)
            if np.any(m2):
                gauss = 0.5 * (np.exp(-np.minimum(arg_p[m2], 200.0)) + np.exp(-np.minimum(arg_m[m2], 200.0)))
                j1 = jv(1, w2_base[m2] * sin_a)
                D_T[idx_m] = pref_T_base * sin_a * np.sum(base_T[m2] * (j1**2) * gauss)

    lam_au = 0.75 * v * np.trapezoid((1.0 - mu_grid**2)**2 / np.maximum(D_G + D_T, 1e-40), mu_grid) / AU_M
    return mu_grid, D_G, D_T, lam_au


# ==============================================================================
# PILLAR 3: Double-Pareto Curvature + Collisionless PIC (gamma_B=3/4) + Levy Walk
# ==============================================================================
def double_pareto_norm(a0, alpha):
    m = a0 + alpha
    return 1.0 / ((np.pi / m) / np.sin(np.pi * (a0 + 1.0) / m))


def curvature_mfp_all_kernels(r_g, L_c, M_A, s_kappa=2.5, gamma_B=0.5, a0_x=1.0,
                              zeta=2.0 / 3.0, ma_exp=1.67, cal_factor=4.17, x_max=np.inf):
    """
    Exact evaluation of ALL curvature kernels on the transformed double-Pareto PDF of
    renormalized curvature x = kappa_hat_l * l:
      alpha_x = (s_kappa + gamma_B) / (1 + gamma_B),
      x0 = (M_A^ma_exp) * (r_g / L_c)^zeta.
    cal_factor = 4.17 calibrates the MHD step kernel (s_kappa=2.5, gamma_B=0.5, M_A=1)
    to Lemoine (2023, 2304.03023 Sec. 4) Boris test-particle result lambda_s = 2.5 * L_c
    at 2*pi*r_g/L_c = 0.1 (where raw l/P(x>1) = 0.60 * L_c, ratio 2.5/0.60 = 4.17).
    """
    alpha_x = (s_kappa + gamma_B) / (1.0 + gamma_B)
    x0 = (M_A**ma_exp) * ((r_g / L_c)**zeta)
    C_norm = double_pareto_norm(a0_x, alpha_x)
    m = a0_x + alpha_x

    def px(x):
        u = x / x0
        if u > 1e6:
            return (C_norm / x0) * (u**(-alpha_x))
        return (C_norm / x0) * (u**a0_x) / (1.0 + u**m)

    if np.isfinite(x_max):
        Z_tr, _ = quad(px, 0.0, x_max, points=[x0], epsabs=1e-13, epsrel=1e-11, limit=200)
    else:
        Z_tr = 1.0

    if x_max <= 1.0:
        P_step = 0.0
    else:
        P_step, _ = quad(px, 1.0, x_max, epsabs=1e-15, epsrel=1e-11, limit=200)
        P_step /= Z_tr

    def birm_expect(beta_B):
        t_lo = np.log(min(x0 * 1e-4, 1e-6))
        t_hi = np.log(x_max) if np.isfinite(x_max) else np.log(max(x0, 1.0) * 1e8)

        def integ(t):
            x = np.exp(t)
            arg = 2.0 * beta_B / x
            if arg > 700.0:
                return 0.0
            return x * px(x) * np.exp(-arg)

        pts = [p for p in [np.log(x0), np.log(2.0 * beta_B)] if t_lo < p < t_hi]
        val, _ = quad(integ, t_lo, t_hi, points=pts, epsabs=1e-15, epsrel=1e-11, limit=300)
        return val / Z_tr

    P_b10 = birm_expect(1.0)
    P_b05 = birm_expect(0.5)

    lam_step = cal_factor * r_g / P_step if P_step > 1e-30 else np.inf
    lam_b10 = cal_factor * r_g / P_b10 if P_b10 > 1e-30 else np.inf
    lam_b05 = cal_factor * r_g / P_b05 if P_b05 > 1e-30 else np.inf
    levy_fac = 0.5 * (0.65**2)
    rat_10_ana = (2.0 * 1.0)**(alpha_x - 1.0) / gamma_fn(alpha_x)
    rat_05_ana = (2.0 * 0.5)**(alpha_x - 1.0) / gamma_fn(alpha_x)
    return {
        "alpha_x": alpha_x,
        "delta_R": 1.0 - zeta * (alpha_x - 1.0),
        "x0": x0,
        "lam_step_au": lam_step / AU_M,
        "lam_b10_au": lam_b10 / AU_M,
        "lam_b05_au": lam_b05 / AU_M,
        "lam_levy_step_au": (levy_fac * lam_step) / AU_M,
        "lam_levy_b10_au": (levy_fac * lam_b10) / AU_M,
        "rat_b10_ana": rat_10_ana,
        "rat_b05_ana": rat_05_ana,
        "rat_b10_num": lam_b10 / lam_step if np.isfinite(lam_step) else np.nan,
        "rat_b05_num": lam_b05 / lam_step if np.isfinite(lam_step) else np.nan,
    }


# ==============================================================================
# PILLAR 4: 1D Parker-Spiral Focused Transport Equation (0.05 -> 1.0 AU)
# ==============================================================================
def parker_geometry(r_au, V_sw_kms=400.0, omega_sun=2.86533e-6):
    r = r_au * AU_M
    a = omega_sun / (V_sw_kms * 1e3)
    ar = a * r
    sec_psi = np.sqrt(1.0 + ar**2)
    s_p = (0.5 / a) * (ar * sec_psi + np.arcsinh(ar))
    L_foc = r * (sec_psi**3) / (2.0 + ar**2)
    return s_p, 1.0 / sec_psi, L_foc


def fte_impulse_response(lam_func_r, E_MeV, r_min_au=0.05, r_max_au=2.5, r_obs_au=1.0,
                         V_sw_kms=400.0, Ns=120, Nmu=24, t_max_hr=16.0, Nt=320):
    v, *_ = proton_kinematics(E_MeV, 6.27)
    s_min, _, _ = parker_geometry(r_min_au, V_sw_kms)
    s_max, _, _ = parker_geometry(r_max_au, V_sw_kms)
    s_obs, _, _ = parker_geometry(r_obs_au, V_sw_kms)
    r_tab = np.linspace(r_min_au * 0.9, r_max_au * 1.1, 4000)
    s_tab, _, L_tab = parker_geometry(r_tab, V_sw_kms)

    ds = (s_max - s_min) / Ns
    s_c = s_min + (np.arange(Ns) + 0.5) * ds
    r_c = np.interp(s_c, s_tab, r_tab)
    L_c = np.interp(s_c, s_tab, L_tab)
    lam_c = np.array([lam_func_r(r) * AU_M for r in r_c])
    dmu = 2.0 / Nmu
    mu_c = -1.0 + (np.arange(Nmu) + 0.5) * dmu
    mu_f = -1.0 + np.arange(Nmu + 1) * dmu
    shape_bw = lambda m: (np.abs(m)**(2.0 / 3.0) + 0.05) * (1.0 - m**2)
    I_bw, _ = quad(lambda m: (1.0 - m**2)**2 / shape_bw(m), 0.0, 1.0)
    D0_c = 0.75 * v * I_bw / lam_c
    shape_f = shape_bw(mu_f)

    N = Ns * Nmu
    I, J = np.meshgrid(np.arange(Ns), np.arange(Nmu), indexing="ij")
    row_id = (I * Nmu + J).ravel()
    vel = (v * mu_c[None, :] * np.ones((Ns, 1))).ravel()
    diag = np.abs(vel) / ds
    rows_l, cols_l, vals_l = [], [], []
    pos = (vel >= 0.0) & (I.ravel() > 0)
    neg = (vel < 0.0) & (I.ravel() < Ns - 1)
    rows_l.extend([row_id[pos], row_id[neg]])
    cols_l.extend([((I.ravel()[pos] - 1) * Nmu + J.ravel()[pos]), ((I.ravel()[neg] + 1) * Nmu + J.ravel()[neg])])
    vals_l.extend([-vel[pos] / ds, vel[neg] / ds])

    I_f, J_f = np.meshgrid(np.arange(Ns), np.arange(Nmu - 1), indexing="ij")
    id_lo = (I_f * Nmu + J_f).ravel()
    id_hi = (I_f * Nmu + (J_f + 1)).ravel()
    u_f = (v * (1.0 - mu_f[1:Nmu]**2)[None, :] / (2.0 * L_c[:, None])).ravel()
    D_f = (D0_c[:, None] * shape_f[1:Nmu][None, :]).ravel()
    np.add.at(diag, id_lo, u_f / dmu + D_f / (dmu**2))
    np.add.at(diag, id_hi, D_f / (dmu**2))
    rows_l.extend([id_lo, id_hi, row_id])
    cols_l.extend([id_hi, id_lo, row_id])
    vals_l.extend([-D_f / (dmu**2), -u_f / dmu - D_f / (dmu**2), diag])
    M = sparse.csc_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))), shape=(N, N))
    dt = (t_max_hr * 3600.0) / Nt
    lu = splu(sparse.eye(N, format="csc") + dt * M)
    i_hi = int(np.searchsorted(s_c, s_obs))
    i_hi = min(max(i_hi, 1), Ns - 1)
    i_lo = i_hi - 1
    w_hi = (s_obs - s_c[i_lo]) / (s_c[i_hi] - s_c[i_lo])
    w_lo = 1.0 - w_hi

    F = np.zeros(N)
    mu_pos = np.where(mu_c > 0)[0]
    for j in mu_pos:
        F[j] = (v * mu_c[j] / ds) * dt
    G_I, G_J = np.zeros(Nt), np.zeros(Nt)
    for n_t in range(Nt):
        F = lu.solve(F)
        f_obs = w_lo * F[i_lo * Nmu:(i_lo + 1) * Nmu] + w_hi * F[i_hi * Nmu:(i_hi + 1) * Nmu]
        G_I[n_t] = 0.5 * np.sum(f_obs) * dmu
        G_J[n_t] = 0.5 * np.sum(mu_c * f_obs) * dmu
    t_hr = np.arange(1, Nt + 1) * dt / 3600.0
    return t_hr, G_I, G_J


def convolve_reid_axford(t_hr, G_I, G_J, tau_a_hr, tau_e_hr, need_A=True):
    dt = t_hr[1] - t_hr[0]
    inj = (1.0 / t_hr) * np.exp(-tau_a_hr / t_hr - t_hr / tau_e_hr)
    I_t = np.convolve(inj, G_I)[:len(t_hr)] * dt
    if not need_A:
        return I_t, None
    J_t = np.convolve(inj, G_J)[:len(t_hr)] * dt
    A_t = 3.0 * J_t / np.maximum(I_t, 1e-30)
    return I_t, A_t


# ==============================================================================
# MAIN VERIFICATION RUNNER
# ==============================================================================
def main():
    t0 = time.time()
    print("=" * 88)
    print("PC-4207 (PC-004207) COMPLETE VERIFICATION SUITE (REVISED)")
    print("=" * 88)

    # --------------------------------------------------------------------------
    # SECTION 0: PUBLISHED BENCHMARKS
    # --------------------------------------------------------------------------
    print("\n[SECTION 0] PUBLISHED BENCHMARK VERIFICATIONS")
    print("-" * 88)
    print("Benchmark A: Lang et al. (2024, 2406.05765) Eq. 10 (Table 5 mean 1 AU 20/80 slab)")
    lang_ref = [(1.0, 0.465), (10.0, 0.665), (100.0, 0.958), (1000.0, 1.459)]
    for E, pub in lang_ref:
        val = lang24_eq10_au(E)
        rel = abs(val - pub) / pub
        print(f"  E={E:6.1f} MeV: Eq.10={val:.4f} AU  ref={pub:.4f} AU  rel_err={rel:.4%}")
        assert rel < 0.002, f"Lang+24 benchmark failed at {E} MeV: {rel}"

    print("\nBenchmark B: Exact 3D GS95 QLT (Chandran 2000; Lang+24 Table 5, |mu|>0.05)")
    mu_gs = np.linspace(0.05, 0.99, 60)
    for E in [0.01, 0.1, 1.0, 10.0, 100.0, 1000.0, 5000.0]:
        v, _, R_MV, _, rg = proton_kinematics(E, 6.27)
        Ds, Dp = gs95_qlt_Dmumu(E, 6.27, 5.95, 2.81e9, 0.636, mu_gs)
        lam_gs = 0.75 * v * np.trapezoid((1.0 - mu_gs**2)**2 / np.maximum(Ds + Dp, 1e-60), mu_gs) / AU_M
        lam_slab = lang24_eq10_au(E)
        print(f"  E={E:7.2f} MeV (R={R_MV:6.1f} MV): lam_GS95={lam_gs:10.3e} AU | "
              f"lam_slab20={lam_slab:.3f} AU | shortfall={lam_gs/lam_slab:9.2e}x")
        assert lam_gs / lam_slab > 10.0, f"GS95 should fall short at {E} MeV"

    print("\nBenchmark C: Bell et al. (2025, 2504.06140) Eq. 21 single-mirror VFP")
    for M in [2.0, 4.0, 8.0]:
        d_num, d_ex, jerr = verify_bell25_single_mirror(Bmax_B0=M, Ns=120, Nmu=160)
        rel = abs(d_num - d_ex) / d_ex
        print(f"  M={M:.0f}: D_m(VFP)={d_num:.5f}, D_m(Bell+25 Eq.21)={d_ex:.5f}, "
              f"rel_diff={(d_num-d_ex)/d_ex:+.3%}, j_cons={jerr:.2e}")
        assert rel < 0.005 and jerr < 1e-13

    print("\nBenchmark D: Hou+25 (2508.03443 Eq. 3) TTD peak & exact Vlasov vs low-beta & small-W YL08")
    th_scan = np.linspace(0.01, 0.5 * np.pi - 0.005, 5000)
    th_pk_20 = np.degrees(th_scan[np.argmax(gamma_hou25_kvph(th_scan, 0.2, mp_me=20.0))])
    th_pk_real = np.degrees(th_scan[np.argmax(gamma_hou25_kvph(th_scan, 0.2, mp_me=MP_ME))])
    print(f"  Hou+25 peak TTD angle: mp/me=20 -> {th_pk_20:.2f} deg; mp/me=1836 -> {th_pk_real:.2f} deg")
    assert 55.0 < th_pk_20 < 60.0 and 85.0 < th_pk_real < 86.5
    th_01, vph_01, gam_01 = fast_mode_vlasov_table(0.1)
    th_10, vph_10, gam_10 = fast_mode_vlasov_table(1.0)
    r_01_25 = np.interp(np.radians(25), th_01, gam_01) / gamma_hou25_kvph(np.radians(25), 0.1)
    r_10_45 = np.interp(np.radians(45), th_10, gam_10) / gamma_hou25_kvph(np.radians(45), 1.0)
    print(f"  Vlasov / Hou+25 ratio: beta=0.1,25deg={r_01_25:.4f} (low-beta match); "
          f"beta=1.0,45deg={r_10_45:.4f} (8.2x kinetic correction!)")
    assert abs(r_01_25 - 1.0) < 0.02 and r_10_45 < 0.15
    mu_test = np.array([0.5])
    _, DG_u, _, _ = fast_mode_Dmumu_and_mfp(10.0, 6.27, 5.95, 2.81e9, 0.636, 0.125, 0.1,
                                            damping_mode="undamped", include_wandering=False,
                                            kmax_di=50.0, mu_grid=mu_test)
    v10, _, _, _, rg10 = proton_kinematics(10.0, 6.27)
    R10 = rg10 / 2.81e9
    M_Af_test = 0.636 * np.sqrt(0.125)
    D_yl08_smallW = (np.pi / 28.0) * (M_Af_test**2) * (v10 / 2.81e9) * (R10**(-0.5)) * (0.5**0.5) * 0.75
    print(f"  Undamped fast-mode D_G(mu=0.5, 10MeV): exact Bessel={DG_u[0]:.4e} s^-1 vs small-W YL08={D_yl08_smallW:.4e} s^-1 (ratio={DG_u[0]/D_yl08_smallW:.3f})")
    assert 0.3 < DG_u[0] / D_yl08_smallW < 1.05

    print("\nDiagnostic 0E: MHD Inertial-Range Validity Window (10 keV - 5 GeV at 1.0 AU & 0.075 AU)")
    for loc_lbl, B0_d, n_d, L_d in [
        ("Wind 1.00 AU (Lang+24 Table 5)", 6.27, 5.95, 2.81e9),
        ("PSP  0.075 AU (inner heliosphere)", 790.4, 1057.8, 5.94e8),
    ]:
        n_m3 = n_d * 1e6
        d_i = C_LIGHT / np.sqrt(n_m3 * E_CHARGE**2 / (EPS0 * M_P))
        v_A = (B0_d * 1e-9) / np.sqrt(MU0 * n_m3 * M_P)
        print(f"  --- {loc_lbl}: d_i={d_i/1e3:.1f} km, L={L_d/1e6:.0f} Mm, v_A={v_A/1e3:.1f} km/s, L/d_i={L_d/d_i:.1e} ---")
        for E in [0.01, 0.1, 1.0, 10.0, 100.0, 1000.0, 5000.0]:
            v, gam, R_MV, Om, rg = proton_kinematics(E, B0_d)
            mu_kin = min(2.0 * d_i / rg, 1.0)
            mu_inj = min(L_d / rg, 1.0)
            w_over_Om = (v_A / v) / 0.5
            in_ir = "FULL-IR" if (mu_kin < 0.15 and mu_inj >= 0.99) else ("PARTIAL-KIN" if mu_kin >= 0.15 else "PARTIAL-INJ")
            print(f"    E={E:7.2f}MeV (R={R_MV:6.1f}MV): r_g/d_i={rg/d_i:8.1f}, r_g/L={rg/L_d:8.2e}, "
                  f"mu_IR in [{mu_kin:.3f}, {mu_inj:.3f}], w/Om(0.5)={w_over_Om:.3f} [{in_ir}]")

    # --------------------------------------------------------------------------
    # SECTION 1: PILLAR 1 — DUAL VARIATIONAL SANDWICH, FLOOR LIMIT, FINITE-nu0, SLAB INFLATION
    # --------------------------------------------------------------------------
    print("\n[SECTION 1] PILLAR 1: EXACT VARIATIONAL BOUNDS, MIRROR LIMIT, FINITE-nu0 & SLAB INFLATION")
    print("-" * 88)
    Bf_m3 = lambda s: 1.0 + 0.5 * np.cos(2.0 * np.pi * s)
    D_BA_s, D_harm_s, D_loc_s, D_ceil_m3 = compute_exact_vfp_bounds(
        Bf_m3, lambda m: (1.0 - m**2) * abs(m)**(2.0 / 3.0), p_sing=2.0 / 3.0
    )
    print(f"Theorem 1A (M=3, Slab q=5/3): D_BA={D_BA_s:.6f}, D_harm={D_harm_s:.6f}, "
          f"D_loc={D_loc_s:.6f}, harm/BA={D_harm_s/D_BA_s:.4f}x")
    nu_list = [0.01, 0.05, 0.2, 1.0, 5.0, 20.0, 100.0]
    Dhat_prev = 0.0
    for nu0 in nu_list:
        D_eff, Dp, Dm, ferr, eerr = solve_vfp_periodic(
            Bf_m3, lambda m, n=nu0: n * (1.0 - m**2) * abs(m)**(2.0 / 3.0),
            p_sing=2.0 / 3.0, Ns=64, Nmu=128, scheme="mimetic"
        )
        Dhat = nu0 * D_eff
        print(f"  nu0={nu0:6.2f}: nu*D_eff={Dhat:.6f} (ratio/BA={Dhat/D_BA_s:6.3f}x), "
              f"Dp/D={Dp/D_eff:.4f}, ferr={ferr:.1e}, eerr={eerr:.1e}")
        assert D_BA_s * 0.999 <= Dhat <= D_harm_s * 1.001
        assert Dhat > Dhat_prev
        assert ferr < 1e-10 and eerr < 1e-10
        Dhat_prev = Dhat

    D_BA_iso, D_harm_iso, _, _ = compute_exact_vfp_bounds(Bf_m3, lambda m: 0.5 * (1.0 - m**2), p_sing=0.0)
    d_n1, *_ = solve_vfp_periodic(Bf_m3, lambda m: 0.5 * 0.020 * (1.0 - m**2), Ns=96, Nmu=192, scheme="mimetic")
    d_n2, *_ = solve_vfp_periodic(Bf_m3, lambda m: 0.5 * 0.050 * (1.0 - m**2), Ns=96, Nmu=192, scheme="mimetic")
    bl_exp = np.log((0.050 * d_n2 - D_BA_iso) / (0.020 * d_n1 - D_BA_iso)) / np.log(2.5)
    print(f"  Separatrix boundary-layer exponent d(ln(nu*D - D_BA))/d(ln nu) [M=3 iso, nu=0.02..0.05]: {bl_exp:.4f} (sublinear ~0.5+log corr, vs naive 1.0)")
    assert 0.48 < bl_exp < 0.62
    d_c1, *_ = solve_vfp_periodic(Bf_m3, lambda m: (1.0 - m**2) * abs(m)**(2.0 / 3.0), p_sing=2.0 / 3.0, Ns=64, Nmu=128, scheme="mimetic")
    d_c2, *_ = solve_vfp_periodic(Bf_m3, lambda m: (1.0 - m**2) * abs(m)**(2.0 / 3.0), p_sing=2.0 / 3.0, Ns=128, Nmu=256, scheme="mimetic")
    vfp_gconv = abs(d_c2 - d_c1) / d_c2
    print(f"  Pillar 1 VFP grid convergence (64x128 -> 128x256, M=3, q=5/3, nu0=1): D={d_c1:.6f} -> {d_c2:.6f} (rel_diff={vfp_gconv:.4%})")
    assert vfp_gconv < 0.002

    print("\nTheorem 1B (Exact Infinite-Scattering Limit lim_{nu0->inf} D_VFP = D_ceil = vL / (2*<B^-1>*TV(B)) for p >= 1, D_mumu(0)=0):")
    print(f"  Phase transition across p at M=3 sinusoid (exact D_ceil = sqrt(3)/8 = {np.sqrt(3)/8:.6f}, nu0=200):")
    for p in [0.667, 0.90, 1.0, 1.5, 2.0, 3.5, 5.5]:
        D_eff, _, _, ferr, _ = solve_vfp_periodic(
            Bf_m3, lambda m, p=p: 200.0 * (1.0 - m**2) * (abs(m)**p),
            p_sing=p, Ns=64, Nmu=192, scheme="sg"
        )
        rel = (D_eff - D_ceil_m3) / D_ceil_m3
        print(f"    p={p:5.3f}: D_VFP={D_eff:.6f}  (rel vs D_ceil: {rel:+.3%}, ferr={ferr:.1e})")
        if p < 1.0:
            assert D_eff < 0.1 * D_ceil_m3
        elif p <= 3.5:
            assert abs(rel) < 0.005

    print("  Geometry-independence check (p=3.5, nu0=200, 4 distinct B(s) profiles):")
    profiles = [
        ("Sinusoid M=3", lambda s: 1.0 + 0.5 * np.cos(2 * np.pi * s)),
        ("Gaussian peak M=5", lambda s: 1.0 + 4.0 * np.exp(-((s - 0.5) / 0.12)**2)),
        ("Asym double-peak", lambda s: 1.0 + 0.4 * np.cos(2 * np.pi * s) + 0.3 * np.sin(4 * np.pi * s)),
        ("Multi-mode SW", lambda s: np.exp(0.35 * np.cos(2 * np.pi * s) + 0.25 * np.sin(6 * np.pi * s + 0.7) + 0.15 * np.cos(10 * np.pi * s - 0.4))),
    ]
    for pname, Bf in profiles:
        _, _, _, D_c_ex = compute_exact_vfp_bounds(Bf, lambda m: (1.0 - m**2) * abs(m)**3.5, p_sing=3.5)
        D_eff, _, _, ferr, _ = solve_vfp_periodic(
            Bf, lambda m: 200.0 * (1.0 - m**2) * abs(m)**3.5, p_sing=3.5, Ns=96, Nmu=192, scheme="sg"
        )
        rel = (D_eff - D_c_ex) / D_c_ex
        print(f"    {pname:18s}: D_ceil_exact={D_c_ex:.6f}, D_VFP={D_eff:.6f}, rel_diff={rel:+.3%}, lam_floor/L={3*D_c_ex:.4f}")
        assert abs(rel) < 0.005

    print("\nTheorem 1B' (Finite-nu0 Analysis: Exact Thin-Mirror Proof, Non-Local Counterexample, & Smooth-Profile Sweep):")
    print("  (i) Periodic single-mirror (thin-mirror) array exact proof: dD/dnu0 = -(vL^2/2)<w, M_tilde E w> < 0:")
    for M in [2.0, 3.0, 5.0, 8.0]:
        D_ceil_ana = 1.0 / (4.0 * (M - 1.0))
        d05, dc_g, dd_ex = solve_thin_mirror_exact(M, 2.0, 0.5, Nmu=250)
        d05p, _, _ = solve_thin_mirror_exact(M, 2.0, 0.5 * (1.0 + 1e-5), Nmu=250)
        dd_fd = (d05p - d05) / (0.5 * 1e-5)
        rel_dd = abs(dd_ex - dd_fd) / abs(dd_ex)
        nu_tm = [0.01, 0.1, 0.5, 2.0, 10.0, 100.0]
        rats = [solve_thin_mirror_exact(M, 2.0, nv, Nmu=250)[0] / dc_g for nv in nu_tm]
        print(f"    M={M:.0f} (D_ceil={D_ceil_ana:.5f}): dD/dnu(0.5)={dd_ex:.5e} vs FD={dd_fd:.5e} (rel={rel_dd:.1e}) | "
              f"D/D_ceil[0.01..100]={[round(float(r), 4) for r in rats]}")
        assert dd_ex < 0.0 and rel_dd < 1e-4
        assert all(rats[i] >= rats[i + 1] - 1e-9 for i in range(len(rats) - 1)) and rats[-1] >= 1.0 - 1e-9

    print("  (ii) Non-local jump-scattering counterexample (same abstract (A, S0) & D_inf, dips below D_inf at finite nu0):")
    Dhat_nl_prev = 0.0
    min_nl_rat = 1e9
    for nu0 in [0.01, 0.1, 1.0, 5.0, 20.0, 100.0, 500.0, 5000.0]:
        D_nl, D_nl_inf = solve_nonlocal_counterexample(nu0)
        rat_nl = D_nl / D_nl_inf
        Dhat_nl = nu0 * D_nl
        print(f"    nu0={nu0:7.2f}: D_eff={D_nl:.6f} ({rat_nl:.5f}x D_inf={D_nl_inf:.6f}), nu0*D={Dhat_nl:.5f}")
        assert Dhat_nl > Dhat_nl_prev  # Theorem 1A (nu0*D strictly increasing) holds!
        Dhat_nl_prev = Dhat_nl
        min_nl_rat = min(min_nl_rat, rat_nl)
    assert min_nl_rat < 0.65, f"Expected non-local counterexample to dip below 0.65*D_inf, got {min_nl_rat}"

    print("  (iii) Finite-nu0 sweep for smooth continuous profiles (p=2.0, local 1D diffusion, exact residual R_+ + R_-):")
    D_p2_unit = lambda m: (1.0 - m**2) * (m**2)
    D_face_p2_192 = precompute_harmonic_faces(D_p2_unit, 192, p_sing=2.0)
    for pname, Bf in [
        ("Sinusoid M=3", lambda s: 1.0 + 0.5 * np.cos(2 * np.pi * s)),
        ("Sinusoid M=8", lambda s: 1.0 + (7.0 / 9.0) * np.cos(2 * np.pi * s)),
        ("Asym double-peak", lambda s: 1.0 + 0.4 * np.cos(2 * np.pi * s) + 0.3 * np.sin(4 * np.pi * s)),
        ("Multi-mode SW", lambda s: np.exp(0.35 * np.cos(2 * np.pi * s) + 0.25 * np.sin(6 * np.pi * s + 0.7) + 0.15 * np.cos(10 * np.pi * s - 0.4))),
    ]:
        _, _, _, D_c_p = compute_exact_vfp_bounds(Bf, D_p2_unit, p_sing=2.0)
        parts = []
        prev_r = 1e9
        for nu0 in [0.05, 0.2, 1.0, 5.0, 20.0, 200.0]:
            Dv, _, _, ferr, _, Rp, Rm = solve_vfp_periodic(
                Bf, None, p_sing=2.0, Ns=96, Nmu=192, scheme="sg",
                D_face_pre=nu0 * D_face_p2_192, return_residuals=True
            )
            rat = Dv / D_c_p
            parts.append(f"nu={nu0:g}:{rat:.4f}x(1+R={1+Rp+Rm:.3f})")
            assert rat >= 0.998 and (Rp + Rm) >= -1e-4 and rat <= prev_r + 2e-3
            assert abs(rat - (1.0 + Rp + Rm)) / rat < 0.0025
            prev_r = rat
        print(f"    {pname:16s} (D_ceil={D_c_p:.5f}): " + " | ".join(parts))

    print("\nTheorem 1C (Finite-collisionality slab fraction inflation f_slab^VFP / f_slab^BA, q=5/3):")
    D_slab_unit = lambda m: (1.0 - m**2) * abs(m)**(2.0 / 3.0)
    for M_mir, (Ns_g, Nmu_g) in [(2.0, (64, 128)), (3.0, (64, 128)), (5.0, (80, 160)), (8.0, (96, 192))]:
        a = (M_mir - 1.0) / (M_mir + 1.0)
        Bf = lambda s, a=a: 1.0 + a * np.cos(2.0 * np.pi * s)
        D_BA1, D_harm1, _, D_c1 = compute_exact_vfp_bounds(Bf, D_slab_unit, p_sing=2.0 / 3.0)
        D_face_u = precompute_harmonic_faces(D_slab_unit, Nmu_g, p_sing=2.0 / 3.0)
        lam_BA1, lam_harm1 = 3.0 * D_BA1, 3.0 * D_harm1
        entries = []
        for lam_t in [0.05, 0.20, 0.50, 1.0, 5.0, 20.0]:
            nu_BA = lam_BA1 / lam_t
            nu_VFP = np.exp(brentq(
                lambda ln_n: np.log(3.0 * solve_vfp_periodic(
                    Bf, None, p_sing=2.0 / 3.0, Ns=Ns_g, Nmu=Nmu_g, scheme="mimetic", D_face_pre=np.exp(ln_n) * D_face_u
                )[0]) - np.log(lam_t),
                np.log(nu_BA * 0.9), np.log((lam_harm1 / lam_t) * 1.2), xtol=1e-4
            ))
            infl = nu_VFP / nu_BA
            entries.append((lam_t, infl))
            assert 1.0 <= infl <= (lam_harm1 / lam_BA1) * 1.01
        print(f"  M={M_mir:.0f} (max={lam_harm1/lam_BA1:5.2f}x, floor/L={3*D_c1:.3f}): " +
              "  ".join([f"lam/L={lt:4.2f}->{inf:5.2f}x" for lt, inf in entries]))

    print("\n  Physical PSP (r=0.13 AU, L_mir=0.03 AU, M=4) vs 1 AU (L_mir=0.02 AU, M=3) slab inflation:")
    D_face_160 = precompute_harmonic_faces(D_slab_unit, 160, p_sing=2.0 / 3.0)
    for loc_name, r_au, L_mir, M_mir in [("PSP 0.13 AU", 0.13, 0.03, 4.0), ("Wind 1.0 AU", 1.00, 0.02, 3.0)]:
        a = (M_mir - 1.0) / (M_mir + 1.0)
        Bf = lambda s, a=a: 1.0 + a * np.cos(2.0 * np.pi * s)
        D_BA1, D_harm1, _, _ = compute_exact_vfp_bounds(Bf, D_slab_unit, p_sing=2.0 / 3.0)
        lam_BA1, lam_harm1 = 3.0 * D_BA1, 3.0 * D_harm1
        parts = []
        for E in [0.1, 1.0, 10.0, 100.0]:
            lam_tgt = chen24_empirical_mfp_au(E, r_au) if r_au < 0.5 else lang24_eq10_au(E)
            lt = lam_tgt / L_mir
            nu_BA = lam_BA1 / lt
            nu_VFP = np.exp(brentq(
                lambda ln_n: np.log(3.0 * solve_vfp_periodic(
                    Bf, None, p_sing=2.0 / 3.0, Ns=80, Nmu=160, scheme="mimetic", D_face_pre=np.exp(ln_n) * D_face_160
                )[0]) - np.log(lt),
                np.log(nu_BA * 0.9), np.log((lam_harm1 / lt) * 1.2), xtol=1e-4
            ))
            parts.append(f"{E:g}MeV(lam/L={lt:.2f})->{nu_VFP/nu_BA:.2f}x")
        print(f"    {loc_name}: " + " | ".join(parts))

    # --------------------------------------------------------------------------
    # SECTION 2: PILLAR 2 — TTD-DAMPED QUASI-SLAB FAST MODES
    # --------------------------------------------------------------------------
    print("\n[SECTION 2] PILLAR 2: TTD-DAMPED QUASI-SLAB FAST MODES (10 keV - 5 GeV)")
    print("-" * 88)
    E_grid = [0.01, 0.1, 1.0, 10.0, 100.0, 1000.0, 5000.0]
    print("2A. Lang+24 Table 5 mean 1 AU (B0=6.27nT, n=5.95, M_A=0.636, L=2.81e6km; assumed f_fast=0.125):")
    for tag, dmode, C_h, flw in [
        ("Vlasov + Galtier(C=1.1) + FLW", "vlasov", 1.1, True),
        ("Vlasov + Isotropic YL08 + FLW", "vlasov", 0.0, True),
    ]:
        print(f"  --- {tag} ---")
        lam_low = None
        lam_high = None
        for beta in [0.10, 0.20, 0.35, 0.50, 1.00, 2.00]:
            ls = [fast_mode_Dmumu_and_mfp(E, 6.27, 5.95, 2.81e9, 0.636, 0.125, beta,
                                          damping_mode=dmode, C_hou=C_h, include_wandering=flw)[3]
                  for E in E_grid]
            slope_1_100 = np.log10(ls[4] / ls[2]) / np.log10(444.58 / 43.32)
            print(f"    beta={beta:4.2f}: " +
                  " ".join([f"{E:g}M:{l:.3g}" for E, l in zip(E_grid, ls)]) +
                  f" [AU] | dln(lam)/dln(P)[1-100MeV]={slope_1_100:+.2f}")
            if beta == 0.10:
                lam_low = ls[3]
            if beta == 2.00:
                lam_high = ls[3]
        assert lam_high / lam_low > 15.0, "Expected strong beta-controlled bifurcation"

    print("\n2B. Sensitivity to f_fast (0.05, 0.125, 0.25) and k_max*d_i (0.3, 0.5, 1.0) at 10 MeV:")
    for beta in [0.15, 0.50, 1.00]:
        f_vals = [fast_mode_Dmumu_and_mfp(10.0, 6.27, 5.95, 2.81e9, 0.636, ff, beta)[3] for ff in [0.05, 0.125, 0.25]]
        k_vals = [fast_mode_Dmumu_and_mfp(10.0, 6.27, 5.95, 2.81e9, 0.636, 0.125, beta, kmax_di=kd)[3] for kd in [0.3, 0.5, 1.0]]
        print(f"  beta={beta:.2f}: f_fast[5%,12.5%,25%]=[{f_vals[0]:.3f}, {f_vals[1]:.3f}, {f_vals[2]:.3f}] AU | "
              f"kmax*di[0.3,0.5,1.0]=[{k_vals[0]:.3f}, {k_vals[1]:.3f}, {k_vals[2]:.3f}] AU")

    print("\n2C. Cluster 6 pristine solar-wind intervals (Zhao+25, 2510.25636 Table 1; L=1.5e6 km):")
    cluster_events = [
        ("C1 2004-01-27",  9.7,  6.3, 0.18, 0.13, 0.302),
        ("C2 2003-12-31", 11.3, 18.9, 0.34, 0.19, 0.233),
        ("C3 2005-01-12", 13.9, 27.4, 0.48, 0.23, 0.223),
        ("C4 2006-03-19",  6.7,  2.5, 0.31, 0.08, 0.246),
        ("C5 2003-02-18", 15.5,  5.9, 0.33, 0.28, 0.240),
        ("C6 2004-02-29",  9.6,  2.7, 0.54, 0.34, 0.265),
    ]
    for cname, B0, n, beta, dB_B, fC in cluster_events:
        l_full = [fast_mode_Dmumu_and_mfp(E, B0, n, 1.5e9, dB_B, fC, beta)[3] for E in [0.1, 10.0, 100.0]]
        l_half = [fast_mode_Dmumu_and_mfp(E, B0, n, 1.5e9, dB_B, 0.5 * fC, beta)[3] for E in [0.1, 10.0, 100.0]]
        l_125 = [fast_mode_Dmumu_and_mfp(E, B0, n, 1.5e9, dB_B, 0.125, beta)[3] for E in [0.1, 10.0, 100.0]]
        print(f"  {cname} (beta={beta:.2f}, dB/B={dB_B:.2f}, fC={fC:.3f}): "
              f"fC->[{l_full[0]:.2f},{l_full[1]:.2f},{l_full[2]:.2f}] | "
              f"0.5fC->[{l_half[0]:.2f},{l_half[1]:.2f},{l_half[2]:.2f}] | "
              f"12.5%->[{l_125[0]:.2f},{l_125[1]:.2f},{l_125[2]:.2f}] AU")
        if cname.startswith("C1"):
            assert 2.5 < l_full[0] < 2.8 and 6.4 < l_full[2] < 6.8 and l_125[0] > 15.0

    print("\n2D. Full PSP radial profile (0.075-1.0 AU, M_A=0.65, assumed f_fast=0.125) vs Chen+24 & Ulysses:")
    for r_au, beta_r in [(0.075, 0.08), (0.13, 0.12), (0.25, 0.20), (0.50, 0.40), (1.0, 0.80)]:
        B0_r = 6.27 / (r_au**2) * np.sqrt((1.0 + r_au**2) / 2.0)
        n_r = 5.95 / (r_au**2)
        L_r = 2.81e9 * (r_au**0.6)
        l01 = fast_mode_Dmumu_and_mfp(0.1, B0_r, n_r, L_r, 0.65, 0.125, beta_r)[3]
        l1 = fast_mode_Dmumu_and_mfp(1.0, B0_r, n_r, L_r, 0.65, 0.125, beta_r)[3]
        l10 = fast_mode_Dmumu_and_mfp(10.0, B0_r, n_r, L_r, 0.65, 0.125, beta_r)[3]
        l100 = fast_mode_Dmumu_and_mfp(100.0, B0_r, n_r, L_r, 0.65, 0.125, beta_r)[3]
        c01, c1, c10, c100 = [chen24_empirical_mfp_au(E, r_au) for E in [0.1, 1.0, 10.0, 100.0]]
        print(f"  r={r_au:5.3f} AU (B={B0_r:6.1f} nT, beta={beta_r:.2f}): "
              f"0.1M={l01:.4f}/{c01:.4f}({l01/c01:5.2f}x) | "
              f"1M={l1:.4f}/{c1:.4f}({l1/c1:4.2f}x) | "
              f"10M={l10:.4f}/{c10:.4f}({l10/c10:4.2f}x) | "
              f"100M={l100:.4f}/{c100:.4f}({l100/c100:4.2f}x)")
        if abs(r_au - 0.50) < 1e-6:
            assert 2.4 < l10 / c10 < 2.7 and 4.9 < l01 / c01 < 5.3
        if abs(r_au - 1.00) < 1e-6:
            assert 5.9 < l10 / c10 < 6.4 and 14.8 < l01 / c01 < 15.6
    u_gal = [fast_mode_Dmumu_and_mfp(E, 1.5, 0.5, 6.0e9, 0.70, 0.125, 1.6, C_hou=1.1)[3] for E in [1.0, 10.0, 100.0]]
    u_yl = [fast_mode_Dmumu_and_mfp(E, 1.5, 0.5, 6.0e9, 0.70, 0.125, 1.6, C_hou=0.0)[3] for E in [1.0, 10.0, 100.0]]
    print(f"  Ulysses 2.14 AU (Wicks+12, beta=1.6): Galtier+FLW=[{u_gal[0]:.2f}, {u_gal[1]:.2f}, {u_gal[2]:.2f}] AU | "
          f"YL08+FLW=[{u_yl[0]:.1f}, {u_yl[1]:.1f}, {u_yl[2]:.1f}] AU")

    print("\n2E. Coupling TTD-damped fast modes into Pillar 1 VFP mirroring & D_mumu(0) > 0 Floor-Bypass Check:")
    for beta in [0.20, 0.50, 1.00]:
        mu_f, DG_f, DT_f, lam_raw = fast_mode_Dmumu_and_mfp(10.0, 6.27, 5.95, 2.81e9, 0.636, 0.125, beta)
        D_tot_tab = DG_f + DT_f
        v10, *_ = proton_kinematics(10.0, 6.27)
        def D_interp(m, mg=mu_f, dt=D_tot_tab):
            ma = abs(m)
            if ma >= 1.0:
                return 0.0
            if ma < mg[0]:
                return float(dt[0]) * (1.0 - ma**2) / (1.0 - mg[0]**2)
            return float(np.interp(ma, mg, dt))
        L_mir_m = 0.02 * AU_M
        D_vfp, _, _, ferr, _ = solve_vfp_periodic(
            lambda s: 1.0 + 0.5 * np.cos(2.0 * np.pi * s / L_mir_m),
            D_interp, p_sing=0.0, L=L_mir_m, v=v10, Ns=48, Nmu=96, scheme="mimetic"
        )
        lam_vfp = (3.0 * D_vfp / v10) / AU_M
        print(f"  10 MeV, beta={beta:.2f}: fast-only={lam_raw:.3f} AU -> fast+VFP(M=3)={lam_vfp:.3f} AU "
              f"(suppression={lam_raw/lam_vfp:.2f}x, ferr={ferr:.1e})")
        assert lam_vfp < lam_raw and ferr < 1e-10

    # Explicit D_mumu(0) diagnostic: broadened n=0 TTD gives D_T(0) > 0, violating Theorem 1B's D(0)=0 hypothesis!
    L_mir_m = 0.02 * AU_M
    lam_floor_au = 3.0 * (np.sqrt(3.0) / 8.0) * 0.02
    mu_z = np.linspace(0.0, 0.99, 60)
    _, DG_z, DT_z, _ = fast_mode_Dmumu_and_mfp(10.0, 6.27, 5.95, 2.81e9, 0.636, 0.125, 0.20, mu_grid=mu_z)
    print(f"  Pillar 2 D_mumu(mu=0) check (10 MeV, beta=0.20, M=3, L_mir=0.02 AU, lam_floor={lam_floor_au:.5f} AU):")
    print(f"    D_G(0) = {DG_z[0]:.3e} s^-1 (vanishes: 90-deg gap) | D_T(0) = {DT_z[0]:.3e} s^-1 (>0: broadened n=0 TTD)")
    assert DG_z[0] == 0.0 and DT_z[0] > 1e-4
    v10, *_ = proton_kinematics(10.0, 6.27)
    Bf_mir = lambda s: 1.0 + 0.5 * np.cos(2.0 * np.pi * s / L_mir_m)
    for tag, Dtab, p_s, sch in [
        ("Full Pillar 2 (D_G+D_T, D(0)>0)", DG_z + DT_z, 0.0, "mimetic"),
        ("Gyro-only (D_G, D(0)=0)", DG_z, 2.0, "sg"),
    ]:
        out_sc = []
        for sc in [1.0, 10.0, 100.0, 1000.0]:
            def D_sc(m, mg=mu_z, dt=Dtab, sc=sc):
                ma = abs(m)
                if ma >= 1.0:
                    return 0.0
                return sc * float(np.interp(ma, mg, dt))
            Dv, _, _, _, _ = solve_vfp_periodic(Bf_mir, D_sc, p_sing=p_s, L=L_mir_m, v=v10, Ns=48, Nmu=128, scheme=sch)
            lv = (3.0 * Dv / v10) / AU_M
            out_sc.append((sc, lv, lv / lam_floor_au))
        print(f"    {tag:32s}: " + " | ".join([f"{sc:g}x->{lv:.5f}AU({r:.4f}x floor)" for sc, lv, r in out_sc]))
        if p_s == 0.0:
            assert out_sc[-1][2] < 0.05, "Full D_G+D_T with D_T(0)>0 must bypass Theorem 1B floor!"
        else:
            assert abs(out_sc[-1][2] - 1.0) < 0.01, "Gyro-only D_G with D(0)=0 must lock onto Theorem 1B floor!"

    # --------------------------------------------------------------------------
    # SECTION 3: PILLAR 3 — CURVATURE + COLLISIONLESS PIC + MIRRORING LEVY WALK
    # --------------------------------------------------------------------------
    print("\n[SECTION 3] PILLAR 3: CURVATURE PDF TRANSFORMATION (MHD vs PIC) & ALL KERNELS")
    print("-" * 88)
    for sk in [2.0, 2.5, 3.25, 3.625, 4.0]:
        am = (sk + 0.5) / 1.5
        ap = (sk + 0.75) / 1.75
        diff_ex = 2.0 * (sk - 1.0) / 21.0
        assert abs((am - ap) - diff_ex) < 1e-14
        print(f"  s_kappa={sk:5.3f}: alpha_MHD={am:.4f} (delta_R={1-(2/3)*(am-1):+.3f}) | "
              f"alpha_PIC={ap:.4f} (delta_R={1-(2/3)*(ap-1):+.3f}) | shift={diff_ex:.4f}")

    print("\n  Calibrated 1 AU solar-wind curvature envelopes (Lemoine Boris cal=4.17, YL20 M_A^1.67, L_c=1.10e6 km):")
    scenarios_p3 = [
        ("MHD strong (s=2.5, gB=0.50, M_A=0.64)", 0.636, 2.50, 0.50, np.inf),
        ("PIC strong (s=2.5, gB=0.75, M_A=0.64)", 0.636, 2.50, 0.75, np.inf),
        ("MHD flat   (s=3.25, gB=0.50, M_A=0.64)", 0.636, 3.25, 0.50, np.inf),
        ("PIC flat   (s=3.625,gB=0.75, M_A=0.64)", 0.636, 3.625, 0.75, np.inf),
        ("Quiet steep(s=3.5, gB=0.50, M_A=0.30)", 0.300, 3.50, 0.50, np.inf),
        ("Truncated  (s=2.5, gB=0.50, x_max=0.8)", 0.636, 2.50, 0.50, 0.8),
    ]
    for label, ma, sk, gb, xm in scenarios_p3:
        print(f"  --- {label} ---")
        for E in [0.1, 1.0, 10.0, 100.0, 1000.0]:
            _, _, _, _, rg = proton_kinematics(E, 6.27)
            r = curvature_mfp_all_kernels(rg, 1.10e9, ma, s_kappa=sk, gamma_B=gb, x_max=xm)
            print(f"    E={E:6.1f}MeV: step={r['lam_step_au']:7.3g} | b1.0={r['lam_b10_au']:7.3g} | "
                  f"b0.5={r['lam_b05_au']:7.3g} | Levy(b1.0)={r['lam_levy_b10_au']:7.3g} AU "
                  f"[b1/step={r['rat_b10_num']:.3f} vs ana={r['rat_b10_ana']:.3f}]")
            if np.isfinite(xm) is False and E <= 10.0:
                assert abs(r["rat_b10_num"] - r["rat_b10_ana"]) / r["rat_b10_ana"] < 0.02

    # --------------------------------------------------------------------------
    # SECTION 4: PILLAR 4 — 1D PARKER-SPIRAL FTE RADIAL WEIGHTING INVERSION
    # --------------------------------------------------------------------------
    print("\n[SECTION 4] PILLAR 4: 1D PARKER-SPIRAL FTE RADIAL INVERSION (0.05 -> 1.0 AU)")
    print("-" * 88)
    lam_grid = np.geomspace(0.05, 4.0, 30)

    def run_fte_inversion_suite(E_MeV, t_max_hr, Ns=120, Nmu=24, Nt=300, cases_subset=None, lam_sub=None):
        l_eval = lam_grid if lam_sub is None else lam_sub
        t_hr, _, _ = fte_impulse_response(lambda r: 0.3, E_MeV, Ns=Ns, Nmu=Nmu, t_max_hr=t_max_hr, Nt=Nt)
        G_lib = {lv: fte_impulse_response(lambda r, lv=lv: lv, E_MeV, Ns=Ns, Nmu=Nmu, t_max_hr=t_max_hr, Nt=Nt)[1:]
                 for lv in l_eval}
        all_cases = [
            ("Const 0.30 AU (control)", lambda r: 0.30),
            ("Chen+24 r^1.17 (lam1=0.30)", lambda r: 0.30 * (r**1.17)),
            ("Chen+24 r^1.17 (lam1=0.60)", lambda r: 0.60 * (r**1.17)),
            ("Subash+25 r^1.40 (lam1=0.60)", lambda r: 0.60 * (r**1.40)),
            ("Inner 0.03(r<0.4)+Quiet 2.0", lambda r: 0.03 if r < 0.4 else 2.0),
            ("Inner 0.03(r<0.5)+Quiet 1.0", lambda r: 0.03 if r < 0.5 else 1.0),
        ]
        cases = [c for c in all_cases if cases_subset is None or c[0] in cases_subset]
        results = {}
        for cname, lfn in cases:
            _, gi_tr, gj_tr = fte_impulse_response(lfn, E_MeV, Ns=Ns, Nmu=Nmu, t_max_hr=t_max_hr, Nt=Nt)
            I_tr, A_tr = convolve_reid_axford(t_hr, gi_tr, gj_tr, 0.5, 1.0)
            I_tr_n = I_tr / np.max(I_tr)
            t_pk = t_hr[np.argmax(I_tr_n)]
            mask = (t_hr >= 0.4 * t_pk) & (I_tr_n > 1e-3)
            log_I_tr = np.log10(np.maximum(I_tr_n[mask], 1e-10))
            A_tr_m = A_tr[mask]
            row_res = {}
            for fit_A, tag in [(False, "I"), (True, "IA")]:
                best = (1e9, None)
                for lv in l_eval:
                    gi, gj = G_lib[lv]
                    def obj(p):
                        ta, te = np.exp(p[0]), np.exp(p[1])
                        if ta < 0.05 or ta > 15.0 or te < 0.05 or te > 20.0:
                            return 1e6
                        Im, Am = convolve_reid_axford(t_hr, gi, gj, ta, te, need_A=fit_A)
                        Im_n = Im / np.max(Im)
                        eI = np.mean((np.log10(np.maximum(Im_n[mask], 1e-10)) - log_I_tr)**2)
                        eA = 0.05 * np.mean((Am[mask] - A_tr_m)**2) if fit_A else 0.0
                        return eI + eA
                    r0 = minimize(obj, [np.log(0.5), np.log(1.0)], method="Nelder-Mead",
                                  options={"maxiter": 300, "xatol": 1e-4, "fatol": 1e-6})
                    if r0.fun < best[0]:
                        best = (r0.fun, (lv, np.exp(r0.x[0]), np.exp(r0.x[1])))
                lv, ta, te = best[1]
                row_res[tag] = (lv, lv / lfn(1.0), ta, te, np.sqrt(best[0]))
            results[cname] = row_res
            rI, rIA = row_res["I"], row_res["IA"]
            print(f"  {cname:29s} | I-only: {rI[0]:.3f}AU({rI[1]:.2f}x) ta={rI[2]:.2f}h te={rI[3]:.2f}h rms={rI[4]:.3f} | "
                  f"I+A: {rIA[0]:.3f}AU({rIA[1]:.2f}x) ta={rIA[2]:.2f}h te={rIA[3]:.2f}h")
        return results

    print("4A. Fixed 16-hr spacecraft window across E = 2, 20, 100 MeV:")
    res_by_E = {}
    for E_val in [2.0, 20.0, 100.0]:
        print(f"  --- E = {E_val:.0f} MeV (t_max = 16 hr) ---")
        res_by_E[E_val] = run_fte_inversion_suite(E_val, t_max_hr=16.0, Ns=120, Nmu=24, Nt=280)
        assert abs(res_by_E[E_val]["Const 0.30 AU (control)"]["IA"][1] - 1.0) < 0.12
        assert abs(res_by_E[E_val]["Const 0.30 AU (control)"]["I"][1] - 1.0) < 0.12
        assert res_by_E[E_val]["Inner 0.03(r<0.4)+Quiet 2.0"]["IA"][1] >= 0.90

    print("\n4B. Velocity-scaled transit window check (v*t_max = const, Chen+24 r^1.17 lam1=0.30 AU):")
    v20, *_ = proton_kinematics(20.0, 6.27)
    for E_val in [2.0, 20.0, 100.0]:
        vE, *_ = proton_kinematics(E_val, 6.27)
        t_scaled = 16.0 * (v20 / vE)
        if abs(E_val - 20.0) < 1e-6:
            c_row = res_by_E[20.0]["Chen+24 r^1.17 (lam1=0.30)"]
        else:
            r_sc = run_fte_inversion_suite(E_val, t_max_hr=t_scaled, Ns=120, Nmu=24, Nt=280,
                                           cases_subset={"Const 0.30 AU (control)", "Chen+24 r^1.17 (lam1=0.30)"})
            c_row = r_sc["Chen+24 r^1.17 (lam1=0.30)"]
        print(f"  [Scaled summary E={E_val:3.0f}MeV, t_max={t_scaled:4.1f}h]: I-only={c_row['I'][1]:.2f}x, I+A={c_row['IA'][1]:.2f}x")
        assert c_row["IA"][1] >= 1.4

    print("\n4C. Pillar 4 FTE grid convergence check (E=20 MeV, Chen+24 r^1.17 lam1=0.30 AU):")
    t1, gi1, gj1 = fte_impulse_response(lambda r: 0.30 * r**1.17, 20.0, Ns=120, Nmu=24, t_max_hr=16.0, Nt=280)
    t2, gi2, gj2 = fte_impulse_response(lambda r: 0.30 * r**1.17, 20.0, Ns=180, Nmu=36, t_max_hr=16.0, Nt=420)
    I1, A1 = convolve_reid_axford(t1, gi1, gj1, 0.5, 1.0)
    I2, A2 = convolve_reid_axford(t2, gi2, gj2, 0.5, 1.0)
    I1_n, I2_n = I1 / np.max(I1), I2 / np.max(I2)
    I2_on_1 = np.interp(t1, t2, I2_n)
    t_pk1 = t1[np.argmax(I1_n)]
    m_decay = (t1 >= t_pk1) & (I1_n > 1e-2)
    decay_rms_dex = np.sqrt(np.mean((np.log10(I1_n[m_decay]) - np.log10(I2_on_1[m_decay]))**2))
    lam_sub_4c = lam_grid[(lam_grid >= 0.25) & (lam_grid <= 1.50)]
    r_fine = run_fte_inversion_suite(20.0, t_max_hr=16.0, Ns=180, Nmu=36, Nt=420,
                                     cases_subset={"Chen+24 r^1.17 (lam1=0.30)"}, lam_sub=lam_sub_4c)
    lam_coarse = res_by_E[20.0]["Chen+24 r^1.17 (lam1=0.30)"]["IA"][0]
    lam_fine = r_fine["Chen+24 r^1.17 (lam1=0.30)"]["IA"][0]
    inv_diff = abs(lam_fine - lam_coarse) / lam_fine
    lam_coarse_I = res_by_E[20.0]["Chen+24 r^1.17 (lam1=0.30)"]["I"][0]
    lam_fine_I = r_fine["Chen+24 r^1.17 (lam1=0.30)"]["I"][0]
    inv_diff_I = abs(lam_fine_I - lam_coarse_I) / lam_fine_I
    print(f"  FTE decay-phase RMS (120x24x280 vs 180x36x420) = {decay_rms_dex:.4f} dex; "
          f"inverted lam_I = {lam_coarse_I:.3f} vs {lam_fine_I:.3f} AU (diff={inv_diff_I:.2%}), "
          f"lam_IA = {lam_coarse:.3f} vs {lam_fine:.3f} AU (diff={inv_diff:.2%})")
    assert decay_rms_dex < 0.05 and inv_diff < 0.05 and inv_diff_I < 0.05

    elapsed = time.time() - t0
    print("\n" + "=" * 88)
    print(f"ALL BENCHMARKS, THEOREMS, CONVERGENCE CHECKS & ASSERTIONS PASSED in {elapsed:.1f} s!")
    print("=" * 88)


if __name__ == "__main__":
    main()
