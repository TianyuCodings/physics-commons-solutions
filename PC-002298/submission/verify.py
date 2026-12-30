#!/usr/bin/env python3
"""
PC-002298 Verification & Reproduction Script (Revision Round 2 for Issue #11702)
================================================================================
Magnetic field strength, multipole geometry, and accretion regime of
ultraluminous X-ray pulsars (ULXPs).

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network calls.
Reproduces:
  - Module 1: Quantized-Landau LTE e+/- thermodynamics, QED vs RelEc Rosseland
    opacities, exact 8x8 Dirac-Landau 2nd-order QED ground-to-ground X-mode
    scattering resolvent check (proving sigma_X ~ B^-2 up to b=100), and
    quantitative comparison with vector-digitized Suleimanov et al. (2022)
    Fig. 1 left (ross_op.pdf).
  - Module 2: Coupled implicit 1-zone asymptotic scaling (non-zero zeta and
    B_surf temperature coupling along L_max), exact separable horizontal ODE
    (linear_x) vs converged Picard, 2D numerical zeta-sensitivity & local slope
    tables with explicit ranges of validity, AND a controlled pure-dipole +
    multipolar ablation reconciling Mushtukov+15/Brice+21 (linear_x + QED)
    with Suleimanov et al. (2022) (tau_beta horizontal flux profile + RelEc
    super-Schwinger opacity) against digitized fig2.pdf.
  - Module 3: Deterministic Fredholm-integral axisymmetric funnel bounds
    (#10106 K_max=250 diagnosis, partial-albedo monotonicity, conical funnels,
    LTT suppression, viewing probabilities, O(dz^2) convergence).
  - Module 4: Chashkina et al. (2019) supercritical disk-magnetosphere &
    5-model torque envelope benchmarks.
  - Module 5: Joint 12-ULXP x 16-scenario (11 linear_x + 5 Suleimanov+22
    reconciliation variants, plus M82 X-2 Pdot_orb test & Swift J0243.6+6124
    full-range CRSF consistency check) feasibility audit with direct high-res
    un-interpolated boundary verifications.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import time
import numpy as np
from scipy.linalg import toeplitz
from scipy.optimize import brentq
from scipy.special import roots_legendre

# ==============================================================================
# PHYSICAL CONSTANTS (CGS)
# ==============================================================================
G = 6.67430e-8
c = 2.99792458e10
h_P = 6.62607015e-27
hbar = h_P / (2.0 * np.pi)
k_B = 1.380649e-16
sigma_SB = 5.670374419e-5
a_rad = 4.0 * sigma_SB / c
m_e = 9.1093837015e-28
m_p = 1.67262192369e-24
e_esu = 4.80320471257e-10
sigma_T = 6.6524587321e-25
M_sun = 1.98847e33
keV_erg = 1.602176634e-9
mec2_erg = m_e * c**2
mec2_keV = mec2_erg / keV_erg
B_Q = m_e**2 * c**3 / (e_esu * hbar)  # 4.4140e13 G
alpha_f = e_esu**2 / (hbar * c)
lambda_C = hbar / (m_e * c)
PREF_N = (1.0 / lambda_C)**3 / (4.0 * np.pi**2)
KAPPA_T_SOLAR = sigma_T / (1.17 * m_p)  # 0.3399 cm^2/g (solar mix, mu_e0=1.17)

_GL4_X = np.array([-0.8611363115940526, -0.3399810435848563, 0.3399810435848563, 0.8611363115940526])
_GL4_W = np.array([0.3478548451374538, 0.6521451548625461, 0.6521451548625461, 0.3478548451374538])

_UN, _UW = roots_legendre(40)
_X = 0.5 * (_UN + 1.0); _W = 0.5 * _UW
_UN80, _UW80 = roots_legendre(80)
_X80 = 0.5 * (_UN80 + 1.0); _W80 = 0.5 * _UW80
_EU, _EW = roots_legendre(64)
_MU, _MW = roots_legendre(20)
_MU_POS = 0.5 * (_MU + 1.0); _MW_POS = 0.5 * _MW

# 16-point Gauss-Legendre quadrature on t in [0, 10] for exact tau_beta integral
_GL16_X, _GL16_W = roots_legendre(16)
_T_GL = 5.0 * (_GL16_X + 1.0)
_W_GL = 5.0 * _GL16_W
_OM_EM = 1.0 - np.exp(-_T_GL)

# ==============================================================================
# MODULE 1: QUANTIZED-LANDAU e+/- THERMODYNAMICS, OPACITY & EXACT QED RESOLVENT
# ==============================================================================
_S_GRID = np.concatenate([np.geomspace(1.0 + 1e-6, 10.0, 150), np.geomspace(10.0, 1e4, 150)[1:]])
def _sigma_gg_over_T(s):
    b2 = np.maximum(1.0 - 1.0 / s, 0.0); b = np.sqrt(b2)
    w = (1.0 + b) / np.maximum(1.0 - b, 1e-15)
    return (3.0 / 16.0) * (1.0 - b2) * ((3.0 - b2**2) * np.log(w) - 2.0 * b * (2.0 - b2))

_PHI_GS = np.zeros_like(_S_GRID)
for _idx in range(1, len(_S_GRID)):
    _s0, _s1 = _S_GRID[_idx - 1], _S_GRID[_idx]
    _sm = 0.5 * (_s0 + _s1) + 0.5 * (_s1 - _s0) * _GL4_X
    _sw = 0.5 * (_s1 - _s0) * _GL4_W
    _PHI_GS[_idx] = _PHI_GS[_idx - 1] + np.sum(_sw * _sm * _sigma_gg_over_T(_sm))

def sigma_KN_over_T(k):
    """Exact unpolarized Klein-Nishina / Thomson cross-section ratio."""
    k = np.asarray(k, dtype=float)
    small = k < 1e-3
    ks = np.where(small, 1.0, k)
    ln1 = np.log(1.0 + 2.0 * ks)
    res = 0.75 * (((1.0 + ks) / ks**3) * (2.0 * ks * (1.0 + ks) / (1.0 + 2.0 * ks) - ln1)
                  + ln1 / (2.0 * ks) - (1.0 + 3.0 * ks) / (1.0 + 2.0 * ks)**2)
    return np.where(small, 1.0 - 2.0 * k + 5.2 * k**2, res)

def exact_qed_dipole_X_total(b, k):
    """
    Exact 2nd-order QED ground-to-ground (n=0, s=-1/2 -> n=0, s=-1/2) total X-mode
    Compton scattering cross-section ratio sigma_X(E, theta=pi/2) / sigma_T via the
    exact 8x8 Dirac-Landau Hamiltonian resolvent including BOTH positive-energy
    electron (+E_1) and negative-energy positron (-E_1) intermediate states.
    """
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = np.eye(2, dtype=complex); Z2 = np.zeros((2, 2), dtype=complex)
    ax = np.block([[Z2, s1], [s1, Z2]])
    ay = np.block([[Z2, s2], [s2, Z2]])
    az = np.block([[Z2, s3], [s3, Z2]])
    bt = np.block([[I2, Z2], [Z2, -I2]])
    ap = ax + 1j * ay; am = ax - 1j * ay
    H = np.zeros((8, 8), dtype=complex)
    H[0:4, 0:4] = bt; H[4:8, 4:8] = bt
    H[0:4, 4:8] = 0.5 * math.sqrt(2.0 * b) * ap
    H[4:8, 0:4] = 0.5 * math.sqrt(2.0 * b) * am
    vals, vecs = np.linalg.eigh(H)
    psi0 = np.zeros(8, dtype=complex); psi0[1] = 1.0
    Ax = np.block([[ax, np.zeros((4, 4))], [np.zeros((4, 4)), ax]])
    Ay = np.block([[ay, np.zeros((4, 4))], [np.zeros((4, 4)), ay]])
    Az = np.block([[az, np.zeros((4, 4))], [np.zeros((4, 4)), az]])
    p_y = vecs.conj().T @ (Ay @ psi0)
    tot = 0.0
    for Af in (Ax, Ay, Az):
        p_f = vecs.conj().T @ (Af @ psi0)
        M_fy = np.sum(p_f.conj() * p_y / (1.0 + k - vals) + p_y.conj() * p_f / (1.0 - k - vals))
        tot += abs(M_fy)**2
    return float(tot)

def alpha_gg_exact(E_keV_arr, T_keV):
    """Gould & Schreder (1967) blackbody two-photon pair absorption coefficient (cm^-1)."""
    eps = E_keV_arr / mec2_keV; t = T_keV / mec2_keV
    pref = 2.0 * sigma_T / (np.pi**2 * lambda_C**3)
    out = np.zeros_like(eps)
    omx = np.maximum(1.0 - _X, 1e-15); y = -np.log(omx); dy = _W / omx
    for i, ep in enumerate(eps):
        if ep <= 0 or 1.0 / (ep * t) > 80.0:
            continue
        x = (1.0 / ep) + t * y
        denom = np.expm1(np.clip(x / t, 1e-12, 500.0))
        out[i] = (pref / ep**2) * np.sum(t * dy * np.interp(ep * x, _S_GRID, _PHI_GS) / denom)
    return out

def alpha_1g_exact(E_keV_arr, mu_arr, B_G):
    """Daugherty & Harding (1983) magnetic one-photon pair absorption (O-mode 2 mc^2, X-mode (1+sqrt(1+2b))mc^2)."""
    eps = (E_keV_arr / mec2_keV)[:, None]
    sin_th = np.sqrt(np.maximum(1.0 - mu_arr[None, :]**2, 0.0))
    ep = eps * sin_th; b = B_G / B_Q
    sin_rep = np.broadcast_to(sin_th, ep.shape)
    a_O = np.zeros_like(ep)
    mO = ep > 2.001
    if np.any(mO):
        epm = ep[mO]; chi = 0.5 * epm * b
        t00 = (alpha_f / lambda_C) * (2.0 * b / (epm**2 * np.sqrt(epm**2 - 4.0))) * np.exp(-np.minimum(epm**2 / (2.0 * b), 500.0))
        thi = (0.5 * alpha_f / lambda_C) * b * sin_rep[mO] * 0.46 * np.exp(-4.0 / (3.0 * np.maximum(chi, 1e-6))) / (1.0 + 0.46 * chi**(1.0 / 3.0))
        a_O[mO] = np.maximum(t00, thi)
    a_X = np.zeros_like(ep)
    mX = ep > (1.0 + np.sqrt(1.0 + 2.0 * b)) * 1.001
    if np.any(mX):
        epm = ep[mX]; chi = 0.5 * epm * b
        a_X[mX] = (0.5 * alpha_f / lambda_C) * b * sin_rep[mX] * 0.23 * np.exp(-4.0 / (3.0 * np.maximum(chi, 1e-6))) / (1.0 + 0.46 * chi**(1.0 / 3.0))
    return a_X, a_O

def pair_thermo_batch_ne(T_keV, B_G, ne0_arr):
    """Quantized-Landau LTE e+/- pair density n_+ and longitudinal pressure P_e+/- (Mushtukov+19 Eqs. 4-11)."""
    t = T_keV / mec2_keV
    if t < 0.018:
        return np.zeros_like(ne0_arr), ne0_arr * T_keV * keV_erg
    b = B_G / B_Q
    p_scale = np.sqrt(t * (t + 2.0))
    omx = np.maximum(1.0 - _X, 1e-15); pz = p_scale * (-np.log(omx)); dpz = _W * p_scale / omx
    if b < 0.05 * t:
        E = np.sqrt(1.0 + pz**2); pref0 = (1.0 / lambda_C)**3 / (np.pi**2)
        w_n = pref0 * dpz * pz**2; w_p = (mec2_erg * pref0 / 3.0) * dpz * (pz**4 / E)
    else:
        E_cap = max(1.0 + 30.0 * t, 4.0 + 20.0 * t)
        n_max = int(min(400, max(1, np.ceil((E_cap**2 - 1.0) / (2.0 * b)))))
        ns = np.arange(n_max + 1); gn = np.where(ns == 0, 1.0, 2.0)
        E = np.sqrt(1.0 + pz[None, :]**2 + 2.0 * b * ns[:, None])
        w_n = 2.0 * PREF_N * b * gn[:, None] * dpz[None, :]
        w_p = mec2_erg * w_n * (pz[None, :]**2 / E)
    mu_max = max(2.0, 1.0 + 15.0 * t)
    mu_grid = np.concatenate([np.array([0.0]), np.geomspace(1e-6 * t, 0.5 * t, 18), np.linspace(0.55 * t, mu_max, 70)])
    diff_g = np.zeros(len(mu_grid)); np_g = np.zeros(len(mu_grid)); P_g = np.zeros(len(mu_grid))
    for idx, mu in enumerate(mu_grid):
        fm = 1.0 / (np.exp(np.clip((E - mu) / t, -500, 500)) + 1.0)
        fp = 1.0 / (np.exp(np.clip((E + mu) / t, -500, 500)) + 1.0)
        diff_g[idx] = np.sum(w_n * (fm - fp)); np_g[idx] = np.sum(w_n * fp); P_g[idx] = np.sum(w_p * (fm + fp))
    mask = diff_g > 0
    ld = np.log10(diff_g[mask]); lnp = np.log10(np.maximum(np_g[mask], 1e-300)); lP = np.log10(np.maximum(P_g[mask], 1e-300))
    lne = np.log10(ne0_arr)
    np_out = np.where(lne < ld[0], np_g[0], 10.0**np.interp(lne, ld, lnp))
    P_out = np.where(lne < ld[0], P_g[0], 10.0**np.interp(lne, ld, lP))
    return np_out, P_out

def trilinear(tbl, x0, dx, n0, y0, dy, n1, z0, dz, n2, x, y, z):
    fx = np.clip((x - x0) / dx, 0.0, n0 - 1.000001); ix = fx.astype(np.intp); tx = fx - ix
    fy = np.clip((y - y0) / dy, 0.0, n1 - 1.000001); iy = fy.astype(np.intp); ty = fy - iy
    fz = np.clip((z - z0) / dz, 0.0, n2 - 1.000001); iz = fz.astype(np.intp); tz = fz - iz
    c00 = tbl[ix, iy, iz] * (1 - tz) + tbl[ix, iy, iz + 1] * tz
    c01 = tbl[ix, iy + 1, iz] * (1 - tz) + tbl[ix, iy + 1, iz + 1] * tz
    c10 = tbl[ix + 1, iy, iz] * (1 - tz) + tbl[ix + 1, iy, iz + 1] * tz
    c11 = tbl[ix + 1, iy + 1, iz] * (1 - tz) + tbl[ix + 1, iy + 1, iz + 1] * tz
    return (c00 * (1 - ty) + c01 * ty) * (1 - tx) + (c10 * (1 - ty) + c11 * ty) * tx

def bilinear(tbl, x0, dx, n0, y0, dy, n1, x, y):
    fx = np.clip((x - x0) / dx, 0.0, n0 - 1.000001); ix = fx.astype(np.intp); tx = fx - ix
    fy = np.clip((y - y0) / dy, 0.0, n1 - 1.000001); iy = fy.astype(np.intp); ty = fy - iy
    c0 = tbl[ix, iy] * (1 - ty) + tbl[ix, iy + 1] * ty
    c1 = tbl[ix + 1, iy] * (1 - ty) + tbl[ix + 1, iy + 1] * ty
    return c0 * (1 - tx) + c1 * tx

def eval_single_rosseland(B_G, T_keV, rho=None, mode='qed_full', fX=1.0):
    """Direct Rosseland opacity evaluator (mode: bare_nr, rel_10106, qed_bare, qed_full, sul_rel_full)."""
    u_min, u_max = 0.05, 25.0
    u = 0.5 * (u_max - u_min) * _EU + 0.5 * (u_max + u_min); wu = 0.5 * (u_max - u_min) * _EW
    eu = np.exp(np.clip(u, 0, 500)); dBdT = (u**4 * eu) / ((eu - 1.0)**2); norm_u = np.sum(wu * dBdT)
    mu = _MU_POS[None, :]; sin2 = np.maximum(1.0 - mu**2, 1e-12)
    w_perp = _MW_POS[None, :] * 1.5 * (1.0 - mu**2); w_par = _MW_POS[None, :] * 3.0 * mu**2
    E = u * T_keV; k2d = (E / mec2_keV)[:, None]; b = B_G / B_Q
    wr_nr = k2d / max(b, 1e-12)
    bv = sin2 / np.maximum(2.0 * mu * wr_nr, 1e-30); sq = np.sqrt(bv**2 + 1.0)
    K1 = -1.0 / (bv + sq); K2 = bv + sq
    gth = np.sqrt(2.0 * T_keV / mec2_keV) * 0.25 * mu
    if mode in ('bare_nr', 'rel_10106'):
        b_eff = b if mode == 'bare_nr' else (math.sqrt(1.0 + 2.0 * b) - 1.0)
        wr = k2d / max(b_eff, 1e-12)
        gnat = (4.0 / 3.0) * (e_esu**2 / (m_e * c**3)) * (mec2_erg * b_eff / hbar)
        gam = np.maximum(gnat, gth)
        def sfn(K):
            d = 1.0 + K**2
            return (K**2 * sin2) / d + 0.5 * (K * mu - 1)**2 / d * wr**2 / ((wr - 1)**2 + gam**2) + 0.5 * (K * mu + 1)**2 / d * wr**2 / (wr + 1)**2
        s1, s2 = sfn(K1), sfn(K2)
        k1 = KAPPA_T_SOLAR * s1; k2 = KAPPA_T_SOLAR * s2
    else:
        if mode == 'sul_rel_full':
            b_rel = math.sqrt(1.0 + 2.0 * b) - 1.0
            wr_r = k2d / max(b_rel, 1e-12)
            gnat_r = (4.0 / 3.0) * (e_esu**2 / (m_e * c**3)) * (mec2_erg * b_rel / hbar)
            gam_r = np.maximum(gnat_r, gth)
            fKN_all = sigma_KN_over_T(k2d)
            sp = 0.5 * wr_r**2 / ((wr_r - 1.0)**2 + gam_r**2) + 0.5 * wr_r**2 / (wr_r + 1.0)**2
            s1 = sp * fKN_all; s2 = (sin2 + (mu**2) * sp) * fKN_all
        else:
            k_res_mat = (np.sqrt(1.0 + 2.0 * b * sin2) - 1.0) / sin2
            d_res = (2.0 * b - 2.0 * k2d - (k2d**2) * sin2) / (2.0 * max(b, 1e-12))
            d_pls = (2.0 * b + 2.0 * k2d - (k2d**2) * sin2) / (2.0 * max(b, 1e-12))
            gnat_q = (4.0 / 3.0) * (e_esu**2 / (m_e * c**3)) * (mec2_erg * k_res_mat / hbar)
            gam_q = np.maximum(gnat_q, gth)
            fKN = np.where(wr_nr > 1.5, sigma_KN_over_T(k2d), 1.0)
            def sqed(K):
                d = 1.0 + K**2
                return ((K**2 * sin2) / d + 0.5 * (K * mu - 1)**2 / d * wr_nr**2 / (d_res**2 + gam_q**2)
                        + 0.5 * (K * mu + 1)**2 / d * wr_nr**2 / np.maximum(d_pls**2, 1e-6)) * fKN
            s1, s2 = sqed(K1), sqed(K2)
        if mode == 'qed_bare':
            k1 = KAPPA_T_SOLAR * s1; k2 = KAPPA_T_SOLAR * s2
        else:
            ne0 = rho / (1.17 * m_p)
            np_v, _ = pair_thermo_batch_ne(T_keV, B_G, np.array([ne0]))
            ne_tot = ne0 + 2.0 * np_v[0]
            k_es = (ne_tot / rho) * sigma_T
            T_K = T_keV * keV_erg / k_B; nu = E * keV_erg / (2.0 * np.pi * hbar)
            gff = np.maximum(1.0, (np.sqrt(3.0) / np.pi) * np.log(np.maximum(4.0 / u, 1.0)))
            k_ff = (3.692e8 * (T_K**(-0.5)) * 1.15 * (nu**(-3)) * (-np.expm1(-np.clip(u, 1e-12, 500.0))) * gff)[:, None] * (ne_tot * ne0 / rho)
            agg = alpha_gg_exact(E, T_keV)[:, None]
            a1x, a1o = alpha_1g_exact(E, _MU_POS, B_G)
            k1 = (k_es + k_ff) * s1 + (agg + a1x) / rho
            k2 = (k_es + k_ff) * s2 + (agg + a1o) / rho
    i1_t = np.sum(wu * dBdT * np.sum(w_perp / k1, axis=1)) / norm_u
    i2_t = np.sum(wu * dBdT * np.sum(w_perp / k2, axis=1)) / norm_u
    i1_p = np.sum(wu * dBdT * np.sum(w_par / k1, axis=1)) / norm_u
    i2_p = np.sum(wu * dBdT * np.sum(w_par / k2, axis=1)) / norm_u
    return 1.0 / (fX * i1_t + (1.0 - fX) * i2_t), 1.0 / (fX * i1_p + (1.0 - fX) * i2_p)

def build_opacity_and_pair_tables():
    t0 = time.time()
    logB = np.linspace(11.0, 16.0, 26)
    logT = np.linspace(0.0, 3.0, 37)
    logrho = np.linspace(-3.0, 5.0, 17)
    ne0_grid = (10.0**logrho) / (1.17 * m_p)

    Fpair_tbl = np.zeros((len(logB), len(logT), len(logrho)))
    Pee_tbl = np.zeros((len(logB), len(logT), len(logrho)))
    for i, lB in enumerate(logB):
        B_G = 10.0**lB
        for j, lT in enumerate(logT):
            T_keV = 10.0**lT
            P_rad = a_rad * (T_keV * keV_erg / k_B)**4 / 3.0
            np_arr, Pee_arr = pair_thermo_batch_ne(T_keV, B_G, ne0_grid)
            Fpair_tbl[i, j, :] = np.log10(1.0 + 2.0 * np_arr / ne0_grid)
            Pee_tbl[i, j, :] = np.log10(np.maximum(Pee_arr / P_rad, 1e-12))

    u_min, u_max = 0.05, 25.0
    u = 0.5 * (u_max - u_min) * _EU + 0.5 * (u_max + u_min); wu = 0.5 * (u_max - u_min) * _EW
    eu = np.exp(np.clip(u, 0, 500)); dBdT = (u**4 * eu) / ((eu - 1.0)**2); norm_u = np.sum(wu * dBdT)
    mu = _MU_POS[None, :]; sin2 = np.maximum(1.0 - mu**2, 1e-12)
    w_perp = _MW_POS[None, :] * 1.5 * (1.0 - mu**2)

    kt_bare_f1 = np.zeros((len(logB), len(logT)))
    kt_bare_f07 = np.zeros((len(logB), len(logT)))
    kt_full_f1 = np.zeros((len(logB), len(logT), len(logrho)))
    kt_full_f07 = np.zeros((len(logB), len(logT), len(logrho)))
    kt_full_f05 = np.zeros((len(logB), len(logT), len(logrho)))
    kt_sul_f05 = np.zeros((len(logB), len(logT), len(logrho)))
    agg_T = [alpha_gg_exact(u * (10.0**lT), 10.0**lT) for lT in logT]

    for i, lB in enumerate(logB):
        B_G = 10.0**lB; b = B_G / B_Q
        b_rel = math.sqrt(1.0 + 2.0 * b) - 1.0
        k_res_mat = (np.sqrt(1.0 + 2.0 * b * sin2) - 1.0) / sin2
        for j, lT in enumerate(logT):
            T_keV = 10.0**lT; E = u * T_keV; k2d = (E / mec2_keV)[:, None]
            wr_nr = k2d / max(b, 1e-12)
            gnat = (4.0 / 3.0) * (e_esu**2 / (m_e * c**3)) * (mec2_erg * b / hbar)
            gth = np.sqrt(2.0 * T_keV / mec2_keV) * 0.25 * mu
            gam = np.maximum(gnat, gth)
            bv = sin2 / np.maximum(2.0 * mu * wr_nr, 1e-30); sq = np.sqrt(bv**2 + 1.0)
            K1 = -1.0 / (bv + sq); K2 = bv + sq
            def snr(K):
                d = 1.0 + K**2
                return (K**2 * sin2) / d + 0.5 * (K * mu - 1)**2 / d * wr_nr**2 / ((wr_nr - 1)**2 + gam**2) + 0.5 * (K * mu + 1)**2 / d * wr_nr**2 / (wr_nr + 1)**2
            s1_nr, s2_nr = snr(K1), snr(K2)
            inv1_t = np.sum(wu * dBdT * np.sum(w_perp / (KAPPA_T_SOLAR * s1_nr), axis=1)) / norm_u
            inv2_t = np.sum(wu * dBdT * np.sum(w_perp / (KAPPA_T_SOLAR * s2_nr), axis=1)) / norm_u
            kt_bare_f1[i, j] = np.log10(1.0 / inv1_t)
            kt_bare_f07[i, j] = np.log10(1.0 / (0.7 * inv1_t + 0.3 * inv2_t))

            d_res = (2.0 * b - 2.0 * k2d - (k2d**2) * sin2) / (2.0 * max(b, 1e-12))
            d_pls = (2.0 * b + 2.0 * k2d - (k2d**2) * sin2) / (2.0 * max(b, 1e-12))
            gnat_q = (4.0 / 3.0) * (e_esu**2 / (m_e * c**3)) * (mec2_erg * k_res_mat / hbar)
            gam_q = np.maximum(gnat_q, gth)
            fKN = np.where(wr_nr > 1.5, sigma_KN_over_T(k2d), 1.0)
            def sqed(K):
                d = 1.0 + K**2
                return ((K**2 * sin2) / d + 0.5 * (K * mu - 1)**2 / d * wr_nr**2 / (d_res**2 + gam_q**2)
                        + 0.5 * (K * mu + 1)**2 / d * wr_nr**2 / np.maximum(d_pls**2, 1e-6)) * fKN
            s1_q, s2_q = sqed(K1), sqed(K2)

            # Suleimanov+22 RelEc proxy (vacuum linear modes + E_cyc,rel = mc^2(sqrt(1+2b)-1) + KN)
            wr_r = k2d / max(b_rel, 1e-12)
            gnat_r = (4.0 / 3.0) * (e_esu**2 / (m_e * c**3)) * (mec2_erg * b_rel / hbar)
            gam_r = np.maximum(gnat_r, gth)
            fKN_all = sigma_KN_over_T(k2d)
            sp_r = 0.5 * wr_r**2 / ((wr_r - 1.0)**2 + gam_r**2) + 0.5 * wr_r**2 / (wr_r + 1.0)**2
            s1_s = sp_r * fKN_all; s2_s = (sin2 + (mu**2) * sp_r) * fKN_all

            a1x, a1o = alpha_1g_exact(E, _MU_POS, B_G)
            agg_col = agg_T[j][:, None]
            T_K = T_keV * keV_erg / k_B; nu = E * keV_erg / (2.0 * np.pi * hbar)
            gff = np.maximum(1.0, (np.sqrt(3.0) / np.pi) * np.log(np.maximum(4.0 / u, 1.0)))
            ff_base = (3.692e8 * (T_K**(-0.5)) * 1.15 * (nu**(-3)) * (-np.expm1(-np.clip(u, 1e-12, 500.0))) * gff)[:, None]

            for k_r, lrho in enumerate(logrho):
                rho = 10.0**lrho; ne0 = ne0_grid[k_r]
                ne_tot = ne0 * (10.0**Fpair_tbl[i, j, k_r])
                k_es_p = (ne_tot / rho) * sigma_T
                k_ff_p = ff_base * (ne_tot * ne0 / rho)
                k1_tot = (k_es_p + k_ff_p) * s1_q + (agg_col + a1x) / rho
                k2_tot = (k_es_p + k_ff_p) * s2_q + (agg_col + a1o) / rho
                i1 = np.sum(wu * dBdT * np.sum(w_perp / k1_tot, axis=1)) / norm_u
                i2 = np.sum(wu * dBdT * np.sum(w_perp / k2_tot, axis=1)) / norm_u
                kt_full_f1[i, j, k_r] = np.log10(1.0 / i1)
                kt_full_f07[i, j, k_r] = np.log10(1.0 / (0.7 * i1 + 0.3 * i2))
                kt_full_f05[i, j, k_r] = np.log10(1.0 / (0.5 * i1 + 0.5 * i2))

                k1_s = (k_es_p + k_ff_p) * s1_s + (agg_col + a1x) / rho
                k2_s = (k_es_p + k_ff_p) * s2_s + (agg_col + a1o) / rho
                i1s = np.sum(wu * dBdT * np.sum(w_perp / k1_s, axis=1)) / norm_u
                i2s = np.sum(wu * dBdT * np.sum(w_perp / k2_s, axis=1)) / norm_u
                kt_sul_f05[i, j, k_r] = np.log10(1.0 / (0.5 * i1s + 0.5 * i2s))

    print(f"[Module 1] Opacity & pair tables (QED + RelEc) built in {time.time() - t0:.2f}s", flush=True)
    return dict(logB=logB, logT=logT, logrho=logrho, Fpair=Fpair_tbl, Pee=Pee_tbl,
                kt_bare_f1=kt_bare_f1, kt_bare_f07=kt_bare_f07,
                kt_full_f1=kt_full_f1, kt_full_f07=kt_full_f07,
                kt_full_f05=kt_full_f05, kt_sul_f05=kt_sul_f05)

# ==============================================================================
# MODULE 2: COUPLED ASYMPTOTIC SCALING & 2D PAIR-LOADED MULTIPOLAR COLUMN SOLVER
# ==============================================================================
def Phi_P_ground_FD(t):
    """Exact n=0 Landau-level dimensionless longitudinal pair pressure integral (mu=0)."""
    ps = math.sqrt(t * (t + 2.0)); omx = np.maximum(1.0 - _X80, 1e-15)
    pz = ps * (-np.log(omx)); dpz = _W80 * ps / omx; E = np.sqrt(1.0 + pz**2)
    return float(2.0 * np.sum(dpz * (pz**2 / E) / (np.exp(np.clip(E / t, -500, 500)) + 1.0)))

def Phi_n_ground_FD(t):
    """Exact n=0 Landau-level dimensionless pair number density integral (mu=0)."""
    ps = math.sqrt(t * (t + 2.0)); omx = np.maximum(1.0 - _X80, 1e-15)
    pz = ps * (-np.log(omx)); dpz = _W80 * ps / omx; E = np.sqrt(1.0 + pz**2)
    return float(2.0 * np.sum(dpz / (np.exp(np.clip(E / t, -500, 500)) + 1.0)))

def solve_coupled_asymptotic_system(PhiP_fn, g_fn, t0_at_z02):
    z0 = 0.2
    C1 = PhiP_fn(t0_at_z02) * z0
    C2 = 1.0 / g_fn(t0_at_z02)
    def solve_Lt(B_rel, zeta):
        eq = lambda t: math.log((zeta / C1) * PhiP_fn(t)) - 0.5 * math.log(C2 * B_rel * g_fn(t))
        ts = brentq(eq, 0.01, 5.0, xtol=1e-13)
        return (zeta / C1) * PhiP_fn(ts), ts
    L02, t02 = solve_Lt(1.0, 0.2)
    L01, t01 = solve_Lt(1.0, 0.1)
    eps = 1e-5
    Lp, tp = solve_Lt(math.exp(eps), 0.2); Lm, tm = solve_Lt(math.exp(-eps), 0.2)
    dlnL_dlnB_loc = (math.log(Lp) - math.log(Lm)) / (2.0 * eps)
    dlnt_dlnB_loc = (math.log(tp) - math.log(tm)) / (2.0 * eps)
    Lzp, _ = solve_Lt(1.0, 0.2 * math.exp(eps)); Lzm, _ = solve_Lt(1.0, 0.2 * math.exp(-eps))
    dlnL_dlnz_loc = (math.log(Lzp) - math.log(Lzm)) / (2.0 * eps)
    L2B, _ = solve_Lt(2.0, 0.2)
    dlnL_dlnB_2x = math.log(L2B / L02) / math.log(2.0)
    L67B, t67B = solve_Lt(20.0 / 3.0, 0.2)
    dlnL_dlnB_67x = math.log(L67B / L02) / math.log(20.0 / 3.0)
    etaP = (math.log(PhiP_fn(t0_at_z02 * math.exp(eps))) - math.log(PhiP_fn(t0_at_z02 * math.exp(-eps)))) / (2.0 * eps)
    return dict(t0=t0_at_z02, etaP=etaP, L_ratio=L01 / L02, t01=t01,
                dlnL_dlnB_loc=dlnL_dlnB_loc, dlnt_dlnB_loc=dlnt_dlnB_loc,
                dlnL_dlnz_loc=dlnL_dlnz_loc, dlnL_dlnB_2x=dlnL_dlnB_2x,
                dlnL_dlnB_67x=dlnL_dlnB_67x, t67B=t67B)

def psi_func(r, th, Bd, Bm, R_star, ell=3):
    s2 = np.sin(th)**2
    pd = 0.5 * Bd * R_star**2 * (R_star / r) * s2
    if ell == 3: return pd + 0.125 * Bm * R_star**2 * (R_star / r)**3 * s2 * (5.0 * np.cos(th)**2 - 1.0)
    if ell == 2: return pd + 0.5 * Bm * R_star**2 * (R_star / r)**2 * s2 * np.cos(th)
    return pd

def B_vec(r, th, Bd, Bm, R_star, ell=3):
    st, ct = np.sin(th), np.cos(th)
    Br = Bd * (R_star / r)**3 * ct; Bt = 0.5 * Bd * (R_star / r)**3 * st
    if ell == 3:
        Br += 0.5 * Bm * (R_star / r)**5 * ct * (5.0 * ct**2 - 3.0)
        Bt += 0.375 * Bm * (R_star / r)**5 * st * (5.0 * ct**2 - 1.0)
    elif ell == 2:
        Br += 0.5 * Bm * (R_star / r)**4 * (3.0 * ct**2 - 1.0)
        Bt += Bm * (R_star / r)**4 * st * ct
    return Br, Bt

def check_div_B(Bd, Bm, R_star=1e6, ell=3):
    r0, th0 = 1.35 * R_star, 0.42
    dr, dt = 1e-5 * r0, 1e-5
    Br_p, _ = B_vec(r0 + dr, th0, Bd, Bm, R_star, ell)
    Br_m, _ = B_vec(r0 - dr, th0, Bd, Bm, R_star, ell)
    _, Bt_p = B_vec(r0, th0 + dt, Bd, Bm, R_star, ell)
    _, Bt_m = B_vec(r0, th0 - dt, Bd, Bm, R_star, ell)
    Br0, Bt0 = B_vec(r0, th0, Bd, Bm, R_star, ell)
    d1 = ((r0 + dr)**2 * Br_p - (r0 - dr)**2 * Br_m) / (2.0 * dr * r0**2)
    d2 = (math.sin(th0 + dt) * Bt_p - math.sin(th0 - dt) * Bt_m) / (2.0 * dt * r0 * math.sin(th0))
    return r0 * abs(d1 + d2) / math.hypot(Br0, Bt0)

_GEOM_CACHE = {}
def col_geom(h_arr, Bd, Bm, RM, R_star=1e6, zeta=0.2, ell=3):
    key = (len(h_arr), round(math.log10(Bd), 6), round(Bm / Bd, 6), round(RM / R_star, 5), R_star, zeta, ell)
    if key in _GEOM_CACHE:
        return _GEOM_CACHE[key]
    RM_eff = RM
    if ell == 3 and Bm > 0:
        r_null = R_star * math.sqrt(Bm / (4.0 * Bd))
        RM_eff = max(RM, math.sqrt(3.0) * r_null * 1.05 / (1.0 - zeta))
    psi1 = psi_func(RM_eff, 0.5 * np.pi, Bd, Bm, R_star, ell)
    psi2 = psi_func(RM_eff * (1.0 - zeta), 0.5 * np.pi, Bd, Bm, R_star, ell)
    l_a, d_a, B_a = np.zeros_like(h_arr), np.zeros_like(h_arr), np.zeros_like(h_arr)
    th_hi = 0.45 * np.pi if ell == 2 else 0.32 * np.pi
    for i, h in enumerate(h_arr):
        r = R_star + h
        th1 = brentq(lambda th: psi_func(r, th, Bd, Bm, R_star, ell) - psi1, 0.0, th_hi, xtol=1e-12)
        th2 = brentq(lambda th: psi_func(r, th, Bd, Bm, R_star, ell) - psi2, 0.0, th_hi, xtol=1e-12)
        thm = 0.5 * (th1 + th2); Br, Bt = B_vec(r, thm, Bd, Bm, R_star, ell)
        Bv = math.hypot(Br, Bt)
        l_a[i] = 2.0 * np.pi * r * np.sin(thm); d_a[i] = abs(r * (th2 - th1) * (abs(Br) / Bv)); B_a[i] = Bv
    res = (l_a, d_a, l_a * d_a, B_a)
    _GEOM_CACHE[key] = res
    return res

def solve_column_Lmax_given_RM(tbl, Bd, Bm, RM_cm, pairs=True, fX=1.0, zeta=0.2, ell=3,
                               xi=1.0, M_ns=1.4 * M_sun, R_star=1e6, Nz=40, Nint=32,
                               cap_energy=False, lL_guess=None, return_profile=False,
                               opacity_key=None, flux_mode='linear_x', beta_tau=0.1,
                               rect_dh=False, l_fac=1.0, include_Pe_hydro=True):
    """
    2D sinking accretion-column BVP supporting:
      - flux_mode='linear_x': Mushtukov+15 / Brice+21 exact separable horizontal ODE
        int_{P1}^{Pc} dP/kappa_perp = (3/8)*rho*dh*P1, F_esc = (3/2)*c*P1.
      - flux_mode='tau_beta': Suleimanov+22 F(tau_x) = F0*(1 - tau_x/tau_0)^(1/beta),
        exact transformed integral (2/3)*(Pc - P1)*int_0^inf exp(-beta/(1+beta)*t)/kappa_perp dt = (1/2)*rho*dh*P1.
      - flux_mode='const_Tc': Zero cool-skin bypass core-opacity limit tau_0 = 0.5*rho*dh*kappa_perp(Tc).
    """
    B0, dB, nB = tbl['logB'][0], tbl['logB'][1] - tbl['logB'][0], len(tbl['logB'])
    T0, dT, nT = tbl['logT'][0], tbl['logT'][1] - tbl['logT'][0], len(tbl['logT'])
    R0, dR, nR = tbl['logrho'][0], tbl['logrho'][1] - tbl['logrho'][0], len(tbl['logrho'])
    if opacity_key is not None:
        kt_full = tbl[opacity_key]
    else:
        kt_full = tbl['kt_full_f1'] if fX > 0.85 else (tbl['kt_full_f07'] if fX > 0.6 else tbl['kt_full_f05'])
    kt_bare = tbl['kt_bare_f1'] if fX > 0.85 else tbl['kt_bare_f07']

    H = R_star
    h_arr = H * (np.linspace(0.02, 1.0, Nz)**1.5)
    l_a, d_a, S_a, B_a = col_geom(h_arr, Bd, Bm, RM_cm, R_star, zeta, ell)
    if l_fac != 1.0:
        l_a = l_a * l_fac; S_a = S_a * l_fac
    v_a = (np.sqrt(2.0 * G * M_ns / (R_star + H)) / 7.0) * (h_arr / H)**xi
    g_a = G * M_ns / (R_star + h_arr)**2
    M = Nz - 1
    dh_a = d_a[:M] if rect_dh else d_a[:M] * np.sqrt(np.maximum(1.0 - h_arr[:M] / H, 1e-6))
    lB_a = np.log10(np.maximum(B_a, 1e11))
    lB_2d = np.broadcast_to(lB_a[:M, None], (M, Nint))
    beta_all = np.sqrt(2.0 * G * M_ns / ((R_star + h_arr) * c**2))
    gam_all = 1.0 / np.sqrt(np.maximum(1.0 - beta_all**2, 1e-6))
    Fcap_1d = 1.0 + (m_p / m_e) * (gam_all[:M] - 1.0)

    rho_unit = (R_star / (G * M_ns)) / (2.0 * S_a * v_a)
    integ_u = rho_unit * g_a
    Phyd_unit = np.zeros(Nz)
    Phyd_unit[:-1] = np.cumsum((0.5 * (integ_u[:-1] + integ_u[1:]) * np.diff(h_arr))[::-1])[::-1]

    u_T = np.linspace(0.01, 1.0, Nint)**1.5
    if flux_mode == 'tau_beta':
        al_b = beta_tau / (1.0 + beta_tau)
        wt_b = _W_GL * np.exp(-al_b * _T_GL)
        tail_b = ((1.0 + beta_tau) / beta_tau) * math.exp(-al_b * 10.0)
        lB_q = np.broadcast_to(lB_a[:M, None], (M, len(_T_GL)))

    def eval_Lout(L_acc):
        rho_a = L_acc * rho_unit
        ne0_a = rho_a / (1.17 * m_p)
        P_tot_c = L_acc * Phyd_unit + 1e14
        T_rad = ((3.0 * P_tot_c / a_rad)**0.25) * k_B / keV_erg
        lrho_a = np.log10(np.maximum(rho_a, 1e-3))
        if (not pairs) or (not include_Pe_hydro):
            T_c = T_rad; P_rad_c = P_tot_c
            if pairs:
                lTc = np.log10(np.maximum(T_c, 1.0))
                Fp_c = np.where(T_c < 7.0, 1.0, 10.0**trilinear(tbl['Fpair'], B0, dB, nB, T0, dT, nT, R0, dR, nR, lB_a, lTc, lrho_a))
                Prat_c = np.where(T_c < 7.0, 0.0, 10.0**trilinear(tbl['Pee'], B0, dB, nB, T0, dT, nT, R0, dR, nR, lB_a, lTc, lrho_a))
            else:
                Fp_c = np.ones(Nz); Prat_c = np.zeros(Nz)
        else:
            lT_hi = np.log10(np.maximum(T_rad, 1.0)) + 0.05
            lT_lo = np.maximum(0.0, lT_hi - 2.5)
            for _ in range(16):
                lm = 0.5 * (lT_lo + lT_hi); Tk = 10.0**lm
                Pr = a_rad * (Tk * keV_erg / k_B)**4 / 3.0
                Prat = np.where(Tk < 7.0, (ne0_a * Tk * keV_erg) / np.maximum(Pr, 1e-30),
                                10.0**trilinear(tbl['Pee'], B0, dB, nB, T0, dT, nT, R0, dR, nR, lB_a, lm, lrho_a))
                above = (Pr * (1.0 + Prat) + ne0_a * Tk * keV_erg) > P_tot_c
                lT_hi = np.where(above, lm, lT_hi); lT_lo = np.where(above, lT_lo, lm)
            T_c = 10.0**(0.5 * (lT_lo + lT_hi))
            P_rad_c = a_rad * (T_c * keV_erg / k_B)**4 / 3.0
            lTc = np.log10(np.maximum(T_c, 1.0))
            Fp_c = np.where(T_c < 7.0, 1.0, 10.0**trilinear(tbl['Fpair'], B0, dB, nB, T0, dT, nT, R0, dR, nR, lB_a, lTc, lrho_a))
            Prat_c = np.where(T_c < 7.0, 0.0, 10.0**trilinear(tbl['Pee'], B0, dB, nB, T0, dT, nT, R0, dR, nR, lB_a, lTc, lrho_a))

        Tc_m = T_c[:M]; Pc_m = P_rad_c[:M]
        if flux_mode == 'linear_x':
            T_2d = np.maximum(Tc_m[:, None] * u_T[None, :], 1.0)
            P_2d = a_rad * (T_2d * keV_erg / k_B)**4 / 3.0
            lT_2d = np.log10(T_2d)
            lrho_2d = np.broadcast_to(lrho_a[:M, None], (M, Nint))
            if pairs:
                kt_2d = 10.0**trilinear(kt_full, B0, dB, nB, T0, dT, nT, R0, dR, nR, lB_2d, lT_2d, lrho_2d)
                if cap_energy:
                    Fp_2d = 10.0**trilinear(tbl['Fpair'], B0, dB, nB, T0, dT, nT, R0, dR, nR, lB_2d, lT_2d, lrho_2d)
                    kt_2d = kt_2d * np.minimum(1.0, Fcap_1d[:, None] / np.maximum(Fp_2d, 1.0))
            else:
                kt_2d = 10.0**bilinear(kt_bare, B0, dB, nB, T0, dT, nT, lB_2d, lT_2d)
            inv_k = 1.0 / kt_2d
            seg = 0.5 * (inv_k[:, :-1] + inv_k[:, 1:]) * np.diff(P_2d, axis=1)
            J_2d = np.zeros((M, Nint))
            J_2d[:, :-1] = np.cumsum(seg[:, ::-1], axis=1)[:, ::-1]
            coef = 0.375 * rho_a[:M] * dh_a
            g_2d = J_2d - coef[:, None] * P_2d
            pos = g_2d > 0.0
            k_idx = np.clip(np.sum(pos, axis=1) - 1, 0, Nint - 2)
            rows = np.arange(M)
            g0 = g_2d[rows, k_idx]; g1 = g_2d[rows, k_idx + 1]
            frac = np.clip(g0 / np.maximum(g0 - g1, 1e-30), 0.0, 1.0)
            P1_interp = P_2d[rows, k_idx] + frac * (P_2d[rows, k_idx + 1] - P_2d[rows, k_idx])
            P1 = np.where(g_2d[:, 0] <= 0.0, J_2d[:, 0] / (coef + 1.0 / kt_2d[:, 0]), P1_interp)
            F_esc = np.zeros(Nz); F_esc[:M] = 1.5 * c * P1
            J1 = coef * P1
            s_2d = np.sqrt(np.clip(J_2d / np.maximum(J1[:, None], 1e-30), 0.0, 1.0))
            q_2d = 4.0e24 * (T_2d / 861.73)**9
            ds_pos = np.maximum(-np.diff(s_2d, axis=1), 0.0)
            Q_nu_line = np.zeros(Nz)
            Q_nu_line[:M] = dh_a * np.sum(0.5 * (q_2d[:, :-1] + q_2d[:, 1:]) * ds_pos, axis=1)
            L_nu = 2.0 * np.trapezoid(l_a * Q_nu_line, h_arr)
        elif flux_mode == 'const_Tc':
            lTc_m = np.log10(np.maximum(Tc_m, 1.0))
            kt_c = 10.0**trilinear(kt_full, B0, dB, nB, T0, dT, nT, R0, dR, nR, lB_a[:M], lTc_m, lrho_a[:M])
            F_esc = np.zeros(Nz)
            F_esc[:M] = c * Pc_m / ((beta_tau / (1.0 + beta_tau)) * 0.5 * rho_a[:M] * dh_a * kt_c + 2.0 / 3.0)
            L_nu = 2.0 * np.trapezoid(l_a[:M] * dh_a * 4.0e24 * (Tc_m / 861.73)**9, h_arr[:M])
        else:
            lrho_q = np.broadcast_to(lrho_a[:M, None], (M, len(_T_GL)))
            lTc_m = np.log10(np.maximum(Tc_m, 1.0))
            kt_c = 10.0**trilinear(kt_full, B0, dB, nB, T0, dT, nT, R0, dR, nR, lB_a[:M], lTc_m, lrho_a[:M])
            rhs_coef = 0.75 * rho_a[:M] * dh_a
            ly_lo = np.full(M, -10.0); ly_hi = np.full(M, -1e-6)
            for _ in range(16):
                lym = 0.5 * (ly_lo + ly_hi); ym = 10.0**lym
                P_q = Pc_m[:, None] * (ym[:, None] + (1.0 - ym[:, None]) * _OM_EM[None, :])
                T_q = np.maximum(((3.0 * P_q / a_rad)**0.25) * k_B / keV_erg, 1.0)
                lT_q = np.log10(T_q)
                kt_q = 10.0**trilinear(kt_full, B0, dB, nB, T0, dT, nT, R0, dR, nR, lB_q, lT_q, lrho_q)
                I_int = np.sum(wt_b[None, :] / kt_q, axis=1) + tail_b / kt_c
                f_val = (1.0 - ym) * I_int - rhs_coef * ym
                ly_lo = np.where(f_val > 0.0, lym, ly_lo)
                ly_hi = np.where(f_val > 0.0, ly_hi, lym)
            P1 = Pc_m * (10.0**(0.5 * (ly_lo + ly_hi)))
            F_esc = np.zeros(Nz); F_esc[:M] = 1.5 * c * P1
            L_nu = 2.0 * np.trapezoid(l_a[:M] * dh_a * 4.0e24 * (Tc_m / 861.73)**9, h_arr[:M])

        L_out = 4.0 * np.trapezoid(l_a * F_esc, h_arr)
        conf = float(np.max(P_tot_c / (B_a**2 / (8.0 * np.pi))))
        capr = float(np.max((Fp_c - 1.0) / ((m_p / m_e) * (gam_all - 1.0))))
        if return_profile:
            dL = 4.0 * l_a * F_esc
            cumL = np.zeros(Nz)
            cumL[1:] = np.cumsum(0.5 * (dL[:-1] + dL[1:]) * np.diff(h_arr))
            prof = dict(h_over_R=h_arr / R_star, B=B_a, T_c=T_c, Prat=Prat_c, Fp=Fp_c,
                        rho=rho_a, P_tot=P_tot_c, fracL=cumL / max(L_out, 1e-30))
            return L_out, L_nu, float(np.max(T_c)), float(np.max(Fp_c)), conf, capr, prof
        return L_out, L_nu, float(np.max(T_c)), float(np.max(Fp_c)), conf, capr

    def f(lL):
        res = eval_Lout(10.0**lL)
        return np.log10(max(res[0], 1e30)) - lL

    lo_b, hi_b = None, None
    if lL_guess is not None and np.isfinite(lL_guess):
        fg = f(lL_guess); step = 0.25
        if fg >= 0:
            x0 = lL_guess
            for _ in range(15):
                x1 = x0 + step
                if f(x1) < 0: lo_b, hi_b = x0, x1; break
                x0 = x1; step *= 1.35
        else:
            x1 = lL_guess
            for _ in range(15):
                x0 = x1 - step
                if f(x0) >= 0: lo_b, hi_b = x0, x1; break
                x1 = x0; step *= 1.35
    if lo_b is None:
        grid = np.linspace(37.5, 43.0, 12)
        vals = [f(x) for x in grid]
        for i in range(len(grid) - 1):
            if vals[i] >= 0 and vals[i + 1] < 0:
                lo_b, hi_b = grid[i], grid[i + 1]; break
    if lo_b is not None:
        sol = brentq(f, lo_b, hi_b, xtol=1e-3)
        Lsol = 10.0**sol
        out = eval_Lout(Lsol)
        if return_profile:
            return Lsol, out[1] / Lsol, out[2], out[3], out[4], out[5], out[6]
        return Lsol, out[1] / Lsol, out[2], out[3], out[4], out[5]
    return (np.nan,) * (7 if return_profile else 6)

def verify_exact_ode_vs_picard(tbl, Bd, Bm, RM_cm, L_acc, zeta=0.2, ell=3, Nz=64, Nx=64):
    """Independent verification of the exact separable horizontal ODE against heavily damped Picard (err < 1e-6)."""
    B0, dB, nB = tbl['logB'][0], tbl['logB'][1] - tbl['logB'][0], len(tbl['logB'])
    T0, dT, nT = tbl['logT'][0], tbl['logT'][1] - tbl['logT'][0], len(tbl['logT'])
    R0, dR, nR = tbl['logrho'][0], tbl['logrho'][1] - tbl['logrho'][0], len(tbl['logrho'])
    H = 1e6; R_star = 1e6; M_ns = 1.4 * M_sun
    h_arr = H * (np.linspace(0.02, 1.0, Nz)**1.5)
    l_a, d_a, S_a, B_a = col_geom(h_arr, Bd, Bm, RM_cm, R_star, zeta, ell)
    v_a = (np.sqrt(2.0 * G * M_ns / (R_star + H)) / 7.0) * (h_arr / H)
    g_a = G * M_ns / (R_star + h_arr)**2
    rho_a = L_acc * (R_star / (G * M_ns)) / (2.0 * S_a * v_a)
    ne0_a = rho_a / (1.17 * m_p)
    integ = rho_a * g_a
    P_tot_c = np.zeros(Nz); P_tot_c[:-1] = np.cumsum((0.5 * (integ[:-1] + integ[1:]) * np.diff(h_arr))[::-1])[::-1]
    P_tot_c += 1e14
    lB_a = np.log10(np.maximum(B_a, 1e11)); lrho_a = np.log10(np.maximum(rho_a, 1e-3))
    T_rad = ((3.0 * P_tot_c / a_rad)**0.25) * k_B / keV_erg
    lT_hi = np.log10(np.maximum(T_rad, 1.0)) + 0.05; lT_lo = np.maximum(0.0, lT_hi - 2.5)
    for _ in range(16):
        lm = 0.5 * (lT_lo + lT_hi); Tk = 10.0**lm; Pr = a_rad * (Tk * keV_erg / k_B)**4 / 3.0
        Prat = np.where(Tk < 7.0, (ne0_a * Tk * keV_erg) / np.maximum(Pr, 1e-30),
                        10.0**trilinear(tbl['Pee'], B0, dB, nB, T0, dT, nT, R0, dR, nR, lB_a, lm, lrho_a))
        above = (Pr * (1.0 + Prat) + ne0_a * Tk * keV_erg) > P_tot_c
        lT_hi = np.where(above, lm, lT_hi); lT_lo = np.where(above, lT_lo, lm)
    T_c = 10.0**(0.5 * (lT_lo + lT_hi)); P_rad_c = a_rad * (T_c * keV_erg / k_B)**4 / 3.0
    M = Nz - 1; s_nodes = np.linspace(0.0, 1.0, Nx); ds = s_nodes[1] - s_nodes[0]
    dh_a = d_a[:M] * np.sqrt(np.maximum(1.0 - h_arr[:M] / H, 1e-6))
    lB_2d = np.broadcast_to(lB_a[:M, None], (M, Nx)); lrho_2d = np.broadcast_to(lrho_a[:M, None], (M, Nx))
    Pr0 = P_rad_c[:M]; rho_1d = rho_a[:M]
    Pr_s = Pr0[:, None] * (1.0 - 0.95 * s_nodes[None, :]**2)
    err = 1.0; it = 0
    for it in range(400):
        T_s = ((3.0 * np.maximum(Pr_s, 1e-10) / a_rad)**0.25) * k_B / keV_erg
        lT_2d = np.log10(np.maximum(T_s, 1.0))
        kt_s = 10.0**trilinear(tbl['kt_full_f1'], B0, dB, nB, T0, dT, nT, R0, dR, nR, lB_2d, lT_2d, lrho_2d)
        itg = kt_s * s_nodes[None, :]
        I_s = np.zeros((M, Nx))
        I_s[:, :-1] = np.cumsum((0.5 * (itg[:, :-1] + itg[:, 1:]) * ds)[:, ::-1], axis=1)[:, ::-1]
        F_esc_m = c * Pr0 / (0.5 * rho_1d * dh_a * I_s[:, 0] + 2.0 / 3.0)
        Pr_new = (F_esc_m[:, None] / c) * (0.5 * (rho_1d * dh_a)[:, None] * I_s + 2.0 / 3.0)
        err = float(np.max(np.abs(Pr_new - Pr_s) / np.maximum(Pr0[:, None], 1e-30)))
        if err < 1e-6:
            break
        Pr_s = 0.85 * Pr_s + 0.15 * Pr_new
    F_esc = np.zeros(Nz); F_esc[:M] = F_esc_m
    return float(4.0 * np.trapezoid(l_a * F_esc, h_arr)), it, err

def solve_column_selfcons_RM(tbl, Bd, Bm, disk_mode='0.5RA', pairs=True, fX=1.0, zeta=0.2, ell=3, xi=1.0,
                             M_ns=1.4 * M_sun, R_star=1e6, Nz=64, Nint=40, cap_energy=False, **kw):
    """Self-consistent R_M(Bd, L) column solve (0.5*R_A or Chashkina+19)."""
    mu = 0.5 * Bd * R_star**3
    L_cur = 3e39 if kw.get('flux_mode', 'linear_x') == 'linear_x' else 2e40
    for _ in range(8):
        Mdot = L_cur * R_star / (G * M_ns)
        if disk_mode == '0.5RA':
            RM = 0.5 * (mu**2 / (2.0 * Mdot * math.sqrt(2.0 * G * M_ns)))**(2.0 / 7.0)
        else:
            RM = float(chashkina_disk_vec(np.array([Bd]), np.array([Mdot]), 100.0, M_ns, R_star)[0][0])
        res = solve_column_Lmax_given_RM(tbl, Bd, Bm, max(RM, 3.0 * R_star), pairs=pairs, fX=fX, zeta=zeta,
                                         ell=ell, xi=xi, M_ns=M_ns, R_star=R_star, Nz=Nz, Nint=Nint,
                                         cap_energy=cap_energy, lL_guess=math.log10(L_cur), **kw)
        if abs(res[0] - L_cur) / L_cur < 5e-3:
            return res + (RM / R_star,)
        L_cur = res[0]
    return res + (RM / R_star,)

def build_column_Lmax_table(tbl, pairs=True, fX=1.0, zeta=0.2, ell=3, xi=1.0, M_ns=1.4 * M_sun, R_star=1e6, **kw):
    lBd_g = np.linspace(11.0, 14.5, 13)
    lRm_g = np.linspace(0.0, 2.3, 8)
    lRM_g = np.linspace(1.0, 2.8, 3)
    Ltbl = np.zeros((len(lBd_g), len(lRm_g), len(lRM_g)))
    Nz_t = 28 if kw.get('flux_mode', 'linear_x') == 'tau_beta' else 32
    for i, lBd in enumerate(lBd_g):
        Bd = 10.0**lBd; last_lL = 39.5
        for j, lR in enumerate(lRm_g):
            Bm = (10.0**lR - 1.0) * Bd
            for k, lRM in enumerate(lRM_g):
                Lsol, *_ = solve_column_Lmax_given_RM(
                    tbl, Bd, Bm, (10.0**lRM) * R_star, pairs=pairs, fX=fX, zeta=zeta, ell=ell,
                    xi=xi, M_ns=M_ns, R_star=R_star, Nz=Nz_t, Nint=28, lL_guess=last_lL, **kw
                )
                last_lL = math.log10(Lsol) if np.isfinite(Lsol) else 38.0
                Ltbl[i, j, k] = last_lL
    return dict(lBd=lBd_g, lRm=lRm_g, lRM=lRM_g, logL=Ltbl)

# ==============================================================================
# MODULE 3: DETERMINISTIC FREDHOLM AXISYMMETRIC FUNNEL SOLVER (TOEPLITZ + CONE)
# ==============================================================================
def F0_antideriv(s):
    return 0.5 * (s - np.sign(s) * ((s**2 + 2.0) / np.sqrt(s**2 + 4.0) - 1.0))

def beam_intensity(mu_m, beam_type, u_gr=0.0):
    if beam_type == 'iso': return np.ones_like(mu_m)
    if beam_type == 'pencil2': return 3.0 * mu_m**2
    if beam_type == 'pencil4': return 5.0 * mu_m**4
    if beam_type == 'fan2':
        if u_gr <= 1e-6: return 1.5 * (1.0 - mu_m**2)
        cN = u_gr + (1.0 - u_gr) * mu_m; cS = u_gr - (1.0 - u_gr) * mu_m
        I_raw = np.where((cN >= 0) & (cN <= 1), 1.0 - cN**2, 0.0) + np.where((cS >= 0) & (cS <= 1), 1.0 - cS**2, 0.0)
        return I_raw * (1.0 - u_gr) * 1.5
    raise ValueError(beam_type)

def build_cyl_toeplitz(H, dz_target=0.5, M_max=3, Nphi=512, tau_lt=0.0):
    N_half = max(12, int(round(H / dz_target)))
    edges = np.linspace(-H, H, 2 * N_half + 1)
    zL, zR = edges[:-1], edges[1:]; zc = 0.5 * (zL + zR); dz = zR[0] - zL[0]; Nz = len(zc)
    lags = np.arange(Nz) * dz
    s_tab = np.concatenate([np.linspace(0.0, 2.0, 251), np.geomspace(2.0, max(4.0, 2.0 * H + 1.0), 250)[1:]])
    dphi = np.linspace(0.0, np.pi, Nphi, endpoint=False) + 0.5 * np.pi / Nphi; wphi = 2.0 * np.pi / Nphi
    u_phi = 1.0 - np.cos(dphi); D2 = 2.0 * u_phi[None, :] + s_tab[:, None]**2; D = np.sqrt(D2)
    K_base = (u_phi[None, :]**2) / (np.pi * D2**2)
    sq = lags[:, None] + 0.5 * dz * _GL4_X[None, :]; wq = 0.5 * dz * _GL4_W[None, :]
    s0 = 0.25 * dz * (_GL4_X + 1.0); w0 = 0.5 * dz * _GL4_W
    Mats = []
    for mm in range(M_max + 1):
        if mm == 0 and tau_lt == 0.0:
            row0 = F0_antideriv(lags + 0.5 * dz) - F0_antideriv(lags - 0.5 * dz)
            Mats.append(toeplitz(row0).astype(np.complex128))
        else:
            cosm = np.cos(mm * dphi)[None, :]
            if tau_lt > 0.0:
                k_harm = 1 if mm == 0 else mm
                phase = np.exp(1j * 2.0 * np.pi * k_harm * (tau_lt / H) * D)
                Km = np.sum(K_base * cosm * phase, axis=1) * wphi
                r_re = np.sum(np.interp(np.abs(sq), s_tab, np.real(Km)) * wq, axis=1)
                r_im = np.sum(np.interp(np.abs(sq), s_tab, np.imag(Km)) * wq, axis=1)
                r_re[0] = np.sum(np.interp(s0, s_tab, np.real(Km)) * w0)
                r_im[0] = np.sum(np.interp(s0, s_tab, np.imag(Km)) * w0)
                Mats.append(toeplitz(r_re + 1j * r_im))
            else:
                Km = np.sum(K_base * cosm, axis=1) * wphi
                row0 = np.sum(np.interp(np.abs(sq), s_tab, Km) * wq, axis=1)
                row0[0] = np.sum(np.interp(s0, s_tab, Km) * w0)
                Mats.append(toeplitz(row0).astype(np.complex128))
    return H, zc, zL, zR, np.full(Nz, dz), Mats

def eval_cylinder_obs(H, zc, zL, zR, dzp, ops, btype, ugr, xi_deg, al_deg, th_list, n_phase=16, Nphi_src=192):
    xi_r, al_r = np.deg2rad(xi_deg), np.deg2rad(al_deg)
    sh = np.array([np.sin(xi_r), 0.0, np.cos(xi_r)])
    e1 = np.array([np.cos(xi_r), 0.0, -np.sin(xi_r)]); e2 = np.array([0.0, 1.0, 0.0])
    phases = np.linspace(0.0, 2.0 * np.pi, n_phase, endpoint=False)
    mhs = [np.cos(al_r) * sh + np.sin(al_r) * (np.cos(P) * e1 + np.sin(P) * e2) for P in phases]
    Nz = len(zc); phi = np.linspace(0.0, 2.0 * np.pi, Nphi_src, endpoint=False)
    zq = 0.5 * (zL[:, None] + zR[:, None]) + 0.5 * dzp[:, None] * _GL4_X[None, :]
    Jms = []
    for mh in mhs:
        J0p = np.zeros((Nz, len(phi)))
        for q in range(4):
            zz = zq[:, q:q + 1]; Rd = np.sqrt(1.0 + zz**2)
            mu_m = np.abs((np.cos(phi)[None, :] * mh[0] + np.sin(phi)[None, :] * mh[1] + zz * mh[2]) / Rd)
            J0p += (0.5 * _GL4_W[q]) * (beam_intensity(mu_m, btype, ugr) / (1.0 + zz**2)**1.5)
        Jm = np.zeros((len(ops), Nz), dtype=np.complex128)
        for m in range(len(ops)):
            Jm[m] = ops[m] @ np.mean(J0p * np.exp(-1j * m * phi)[None, :], axis=1)
        Jms.append(Jm)
    out = []
    for th in th_list:
        if th >= 0.49 * np.pi:
            continue
        st, ct = math.sin(th), math.cos(th); tan_th = st / ct
        z_cut = H - 2.0 / tan_th; vis = zR > z_cut
        if np.any(vis):
            a_p = np.maximum(zL[vis], z_cut); b_p = zR[vis]; dp = b_p - a_p
            zqv = 0.5 * (a_p[:, None] + b_p[:, None]) + 0.5 * dp[:, None] * _GL4_X[None, :]
            wqv = 0.5 * dp[:, None] * _GL4_W[None, :]
            psi = np.arccos(np.clip(0.5 * (H - zqv) * tan_th, 0.0, 1.0))
            Cs = [np.sum(wqv * 2.0 * np.sin(psi), axis=1),
                  np.sum(wqv * (-(psi + 0.5 * np.sin(2.0 * psi))), axis=1),
                  np.sum(wqv * (np.sin(psi) + np.sin(3.0 * psi) / 3.0), axis=1),
                  np.sum(wqv * (-(np.sin(2.0 * psi) / 2.0 + np.sin(4.0 * psi) / 4.0)), axis=1)]
        F = np.zeros(len(mhs))
        for k, mh in enumerate(mhs):
            Id = float(beam_intensity(np.array([abs(st * mh[0] + ct * mh[2])]), btype, ugr)[0]) if st < ct / H else 0.0
            Ir = 0.0
            if np.any(vis):
                Ir += (st / np.pi) * np.sum(np.real(Jms[k][0, vis]) * Cs[0])
                for m in range(1, len(ops)):
                    Ir += (st / np.pi) * np.sum(2.0 * np.real(Jms[k][m, vis]) * Cs[m])
            F[k] = Id + Ir
        a_m = float(np.mean(F)); pf = float((F.max() - F.min()) / max(F.max() + F.min(), 1e-30))
        out.append((th, a_m, pf))
    return out

def calc_iso_f_esc(H, zL, zR, dzp, op0):
    zq = 0.5 * (zL[:, None] + zR[:, None]) + 0.5 * dzp[:, None] * _GL4_X[None, :]
    J0 = np.sum(0.5 * _GL4_W[None, :] / (1.0 + zq**2)**1.5, axis=1)
    J = np.real(op0 @ J0)
    th_g = np.concatenate([np.linspace(1e-4, min(4.0 / H, 0.4 * np.pi), 80),
                           np.linspace(min(4.0 / H, 0.4 * np.pi), 0.5 * np.pi - 1e-4, 140)[1:]])
    F = np.zeros_like(th_g)
    for i, th in enumerate(th_g):
        st, ct = math.sin(th), math.cos(th); tan_th = st / ct
        Id = 1.0 if st < ct / H else 0.0
        z_cut = H - 2.0 / tan_th; vis = zR > z_cut
        Ir = 0.0
        if np.any(vis):
            a_p = np.maximum(zL[vis], z_cut); b_p = zR[vis]; dp = b_p - a_p
            zqv = 0.5 * (a_p[:, None] + b_p[:, None]) + 0.5 * dp[:, None] * _GL4_X[None, :]
            wqv = 0.5 * dp[:, None] * _GL4_W[None, :]
            psi = np.arccos(np.clip(0.5 * (H - zqv) * tan_th, 0.0, 1.0))
            Ir = (st / np.pi) * np.sum(J[vis] * np.sum(wqv * 2.0 * np.sin(psi), axis=1))
        F[i] = Id + Ir
    return float(np.trapezoid(F * np.sin(th_g), th_g))

def check_conical_funnel(H_over_R=40.0, tan_tf=0.20, N_half=32, M_max=2, Nphi=72):
    H = float(H_over_R); n1 = N_half // 2; n2 = N_half - n1
    e1 = np.linspace(0.0, 3.0, n1 + 1); e2 = 3.0 + (H - 3.0) * (np.linspace(0.0, 1.0, n2 + 1)**1.5)
    ep = np.concatenate([e1[:-1], e2]); edges = np.concatenate([-ep[::-1][:-1], ep])
    zL, zR = edges[:-1], edges[1:]; zc = 0.5 * (zL + zR); dzp = zR - zL; Nz = len(zc)
    sec_tf = math.sqrt(1.0 + tan_tf**2); cos_tf = 1.0 / sec_tf; sin_tf = tan_tf * cos_tf
    dphi = np.linspace(0.0, np.pi, Nphi, endpoint=False) + 0.5 * np.pi / Nphi; wphi = 2.0 * np.pi / Nphi
    cphi = np.cos(dphi); cosm_arr = np.array([np.cos(m * dphi) for m in range(M_max + 1)])
    zq = 0.5 * (zL[:, None] + zR[:, None]) + 0.5 * dzp[:, None] * _GL4_X[None, :]
    wq = 0.5 * dzp[:, None] * _GL4_W[None, :]
    Mats = [np.zeros((Nz, Nz)) for _ in range(M_max + 1)]
    for i in range(Nz):
        zi = zc[i]; Ri = 1.0 + abs(zi) * tan_tf; si = 1.0 if zi >= 0 else -1.0
        for j in range(Nz):
            if i == j:
                z_sub = np.concatenate([0.5 * (zL[i] + zc[i]) + 0.5 * (zc[i] - zL[i]) * _GL4_X,
                                        0.5 * (zc[i] + zR[i]) + 0.5 * (zR[i] - zc[i]) * _GL4_X])
                w_sub = np.concatenate([0.5 * (zc[i] - zL[i]) * _GL4_W, 0.5 * (zR[i] - zc[i]) * _GL4_W])
            else:
                z_sub = zq[j]; w_sub = wq[j]
            zp = z_sub[:, None]; Rp = 1.0 + np.abs(zp) * tan_tf; sp = np.where(zp >= 0, 1.0, -1.0)
            dz = zi - zp; D2 = Ri**2 + Rp**2 - 2.0 * Ri * Rp * cphi[None, :] + dz**2
            dn_p = (Rp - Ri * cphi[None, :]) * cos_tf + dz * sp * sin_tf
            mdn = (Ri - Rp * cphi[None, :]) * cos_tf - dz * si * sin_tf
            vis = (dn_p > 0.0) & (mdn > 0.0)
            if si * (1.0 if zc[j] >= 0 else -1.0) < 0:
                t0 = -zp / (zi - zp)
                r0_sq = (1.0 - t0)**2 * Rp**2 + t0**2 * Ri**2 + 2.0 * t0 * (1.0 - t0) * Ri * Rp * cphi[None, :]
                vis = vis & (r0_sq <= 1.0)
            K_phi = np.sum(np.where(vis, (dn_p * mdn) / (np.pi * np.maximum(D2, 1e-24)**2) * Rp * sec_tf, 0.0) * w_sub[:, None], axis=0)
            for m in range(M_max + 1):
                Mats[m][i, j] = np.sum(K_phi * cosm_arr[m]) * wphi
    inv_ops = [np.linalg.inv(np.eye(Nz) - Mats[m]) for m in range(M_max + 1)]
    phi = np.linspace(0.0, 2.0 * np.pi, 64, endpoint=False)
    R_top = 1.0 + H * tan_tf
    def solve_eval_cone(btype, xi_d, al_d, th_obs):
        xi_r, al_r = np.deg2rad(xi_d), np.deg2rad(al_d)
        sh = np.array([math.sin(xi_r), 0.0, math.cos(xi_r)])
        e1v = np.array([math.cos(xi_r), 0.0, -math.sin(xi_r)]); e2v = np.array([0.0, 1.0, 0.0])
        mhs = [math.cos(al_r) * sh + math.sin(al_r) * (math.cos(P) * e1v + math.sin(P) * e2v) for P in np.linspace(0, 2 * np.pi, 12, endpoint=False)]
        st, ct = math.sin(th_obs), math.cos(th_obs)
        dph = np.linspace(0.0, 2.0 * np.pi, 72, endpoint=False); wdp = 2.0 * np.pi / 72
        cd, sd = np.cos(dph)[None, :], np.sin(dph)[None, :]
        zz = zc[:, None]; Rz = 1.0 + np.abs(zz) * tan_tf; sz = np.where(zz >= 0, 1.0, -1.0)
        dot_n = -st * cos_tf * cd + ct * sz * sin_tf
        s_top = (H - zz) / max(ct, 1e-12); r_top_sq = (Rz * cd + s_top * st)**2 + (Rz * sd)**2
        s_0 = -zz / max(ct, 1e-12); r_0_sq = (Rz * cd + s_0 * st)**2 + (Rz * sd)**2
        vis = (dot_n > 0.0) & (r_top_sq <= R_top**2 + 1e-10) & np.where(zz < 0, r_0_sq <= 1.0 + 1e-10, True)
        F = np.zeros(len(mhs))
        for k, mh in enumerate(mhs):
            J0p = np.zeros((Nz, len(phi)))
            for q in range(4):
                zqq = zq[:, q:q + 1]; Rqq = 1.0 + np.abs(zqq) * tan_tf; D2 = Rqq**2 + zqq**2; D = np.sqrt(D2)
                mu_m = np.abs(((Rqq / D) * np.cos(phi)[None, :] * mh[0] + (Rqq / D) * np.sin(phi)[None, :] * mh[1] + (zqq / D) * mh[2]))
                J0p += (0.5 * _GL4_W[q]) * (beam_intensity(mu_m, btype, 0.0) * cos_tf / (D2 * D))
            Jval = np.real(inv_ops[0] @ np.mean(J0p, axis=1))[:, None] * np.ones((1, 72))
            for m in range(1, M_max + 1):
                Jm = inv_ops[m] @ np.mean(J0p * np.exp(-1j * m * phi)[None, :], axis=1)
                Jval += 2.0 * np.real(Jm[:, None] * np.exp(1j * m * dph[None, :]))
            I_dir = float(beam_intensity(np.array([abs(st * mh[0] + ct * mh[2])]), btype, 0.0)[0]) if st / max(ct, 1e-12) < R_top / H else 0.0
            I_refl = (1.0 / np.pi) * np.sum(np.sum(np.where(vis, Jval * dot_n * Rz * sec_tf, 0.0), axis=1) * wdp * dzp)
            F[k] = I_dir + I_refl
        return float(F.mean()), float((F.max() - F.min()) / max(F.max() + F.min(), 1e-30))
    th_g = np.linspace(1e-4, 0.5 * np.pi - 1e-4, 60)
    f_esc_cone = float(np.trapezoid([solve_eval_cone('iso', 0, 0, t)[0] * math.sin(t) for t in th_g], th_g))
    max_p2 = max(a * pf for xi_d, al_d in [(20, 60), (45, 45), (90, 90)]
                 for th in [0.02, 0.10, 0.18, 0.22] for a, pf in [solve_eval_cone('pencil2', xi_d, al_d, th)])
    max_f2 = max(a * pf for xi_d, al_d in [(20, 60), (45, 45), (90, 90)]
                 for th in [0.02, 0.10, 0.18, 0.22] for a, pf in [solve_eval_cone('fan2', xi_d, al_d, th)])
    a_axis_cone, _ = solve_eval_cone('iso', 0, 0, 0.01)
    return dict(f_esc=f_esc_cone, a_axis=a_axis_cone, max_aPF_p2=max_p2, max_aPF_f2=max_f2)

def compute_fredholm_pareto_bounds():
    t0 = time.time()
    s_i = np.concatenate([np.linspace(0.0, 2.0, 400), np.geomspace(2.0, 200.0, 400)[1:]])
    dphi = np.linspace(0.0, np.pi, 512, endpoint=False) + 0.5 * np.pi / 512; wphi = 2.0 * np.pi / 512
    u_phi = 1.0 - np.cos(dphi); D2 = 2.0 * u_phi[None, :] + s_i[:, None]**2
    K_base = (u_phi[None, :]**2) / (np.pi * D2**2)
    int_Km = {m: float(2.0 * np.trapezoid(np.sum(K_base * np.cos(m * dphi)[None, :], axis=1) * wphi, s_i)) for m in (0, 1, 2)}

    HR_list = [1.0, 3.0, 8.0, 20.0, 40.0, 80.0]
    cyl_cache = {hr: build_cyl_toeplitz(hr, dz_target=min(0.5, hr / 16.0), M_max=3) for hr in HR_list}
    inv_cache = {hr: [np.linalg.inv(np.eye(len(cyl_cache[hr][1])) - M) for M in cyl_cache[hr][5]] for hr in HR_list}
    orientations = [(0, 45), (0, 90), (20, 60), (45, 45), (45, 90), (90, 90)]

    results = {'int_Km': int_Km}
    for bname, btype, ugr in [('fan_gr', 'fan2', 0.25), ('fan_newt', 'fan2', 0.0), ('pencil2', 'pencil2', 0.0), ('pencil4', 'pencil4', 0.0)]:
        mu_t = np.linspace(0.0, 1.0, 1001)
        Imax = float(np.max(beam_intensity(mu_t, btype, ugr)))
        max_prod = 0.0
        max_a_by_HR = {0.0: Imax}
        for hr in HR_list:
            H, zc, zL, zR, dzp, _ = cyl_cache[hr]
            inv_ops = inv_cache[hr]
            th_list = [0.05 / hr, 0.2 / hr, 0.6 / hr, 0.96 / hr, 1.05 / hr, 1.5 / hr, 3.0 / hr]
            max_a_hr = 0.0
            for xi_d, al_d in orientations:
                for _, a_m, pf in eval_cylinder_obs(H, zc, zL, zR, dzp, inv_ops, btype, ugr, xi_d, al_d, th_list):
                    max_a_hr = max(max_a_hr, a_m)
                    if a_m >= 2.0:
                        max_prod = max(max_prod, a_m * pf)
            max_a_by_HR[hr] = max_a_hr
        results[bname] = dict(Imax=Imax, half_Imax=0.5 * Imax, sup_a_PF=max_prod, max_a_by_HR=max_a_by_HR)

    H40, zc, zL, zR, dzp, Mats40 = cyl_cache[40.0]
    Nz = len(zc); inv_inf = inv_cache[40.0]
    def neumann_sum(M, K):
        I = np.eye(M.shape[0], dtype=M.dtype)
        return (I - np.linalg.matrix_power(M, K)) @ np.linalg.inv(I - M)
    op_250 = [neumann_sum(M, 250) for M in Mats40]
    th_rev = [0.6 / 40.0]
    res_inf = eval_cylinder_obs(H40, zc, zL, zR, dzp, inv_inf, 'pencil2', 0.0, 20, 60, th_rev)[0]
    res_250 = eval_cylinder_obs(H40, zc, zL, zR, dzp, op_250, 'pencil2', 0.0, 20, 60, th_rev)[0]
    f_esc_inf = calc_iso_f_esc(H40, zL, zR, dzp, inv_inf[0])
    f_esc_250 = calc_iso_f_esc(H40, zL, zR, dzp, op_250[0])
    albedo_sweep = []
    for om0 in [1.0, 0.98, 0.90, 0.70, 0.50]:
        ops_om = [np.linalg.inv(np.eye(Nz) - om0 * M) for M in Mats40]
        _, a_om, pf_om = eval_cylinder_obs(H40, zc, zL, zR, dzp, ops_om, 'pencil2', 0.0, 20, 60, th_rev)[0]
        f_om = calc_iso_f_esc(H40, zL, zR, dzp, ops_om[0])
        albedo_sweep.append(dict(omega0=om0, f_esc=f_om, a_int=a_om, PF=pf_om, a_int_PF=a_om * pf_om, a_esc=a_om / f_om, a_esc_PF=(a_om / f_om) * pf_om))

    ltt_supp = {}
    lip_ref = None
    for tau_lt in [0.0, 0.1, 0.5, 1.0]:
        _, zc_l, _, _, _, Mats_l = build_cyl_toeplitz(40.0, dz_target=0.5, M_max=0, tau_lt=tau_lt)
        J0_l = (1.0 / (1.0 + zc_l**2)**1.5) * np.exp(1j * 2.0 * np.pi * (tau_lt / 40.0) * np.sqrt(1.0 + zc_l**2))
        J_l = np.linalg.solve(np.eye(len(zc_l)) - Mats_l[0], J0_l)
        if tau_lt == 0.0:
            lip_ref = abs(J_l[-1])
        ltt_supp[tau_lt] = float(abs(J_l[-1]) / lip_ref)

    th_c = np.concatenate([np.linspace(1e-4, math.atan(1.0 / 40.0) * 0.999, 14),
                           np.linspace(math.atan(1.0 / 40.0) * 1.001, 5.0 / 40.0, 14),
                           np.linspace(5.0 / 40.0, 0.499 * np.pi, 12)[1:]])
    dmu = np.abs(np.diff(np.cos(th_c))); th_m = 0.5 * (th_c[:-1] + th_c[1:])
    view_probs = {}
    for lbl, xi_d, al_d in [('xi20_al60', 20, 60), ('xi90_al90', 90, 90)]:
        obs = eval_cylinder_obs(H40, zc, zL, zR, dzp, inv_inf, 'pencil2', 0.0, xi_d, al_d, th_m)
        p10 = sum(dmu[i] for i, (_, a, _) in enumerate(obs) if a >= 10.0)
        p10_10 = sum(dmu[i] for i, (_, a, pf) in enumerate(obs) if a >= 10.0 and pf >= 0.10)
        p5_15 = sum(dmu[i] for i, (_, a, pf) in enumerate(obs) if a >= 5.0 and pf >= 0.15)
        view_probs[lbl] = dict(P_a10=p10, P_a10_PF10=p10_10, P_a5_PF15=p5_15)

    cyl_conv = []
    for dz_t in [1.0, 0.5, 0.25]:
        H_c, zc_c, zL_c, zR_c, dzp_c, Mats_c = build_cyl_toeplitz(40.0, dz_target=dz_t, M_max=1)
        inv_c = [np.linalg.inv(np.eye(len(zc_c)) - M) for M in Mats_c]
        fe_c = calc_iso_f_esc(H_c, zL_c, zR_c, dzp_c, inv_c[0])
        _, a_c, pf_c = eval_cylinder_obs(H_c, zc_c, zL_c, zR_c, dzp_c, inv_c, 'pencil2', 0.0, 20, 60, [0.96 / 40.0])[0]
        cyl_conv.append((dz_t, len(zc_c), fe_c, a_c, pf_c, a_c * pf_c))

    cone_res = check_conical_funnel(40.0, tan_tf=0.20)

    results.update(
        diagnosis_10106=dict(
            inf=dict(f_esc=f_esc_inf, a_int=res_inf[1], PF=res_inf[2], a_int_PF=res_inf[1] * res_inf[2]),
            K250=dict(f_esc=f_esc_250, a_int=res_250[1], PF=res_250[2], a_int_PF=res_250[1] * res_250[2],
                      a_esc=res_250[1] / f_esc_250, a_esc_PF=(res_250[1] / f_esc_250) * res_250[2]),
            albedo_sweep=albedo_sweep,
        ),
        ltt_supp=ltt_supp, view_probs=view_probs, cyl_conv=cyl_conv, cone_res=cone_res
    )
    print(f"[Module 3] Deterministic Fredholm funnel suite finished in {time.time() - t0:.2f}s", flush=True)
    return results

# ==============================================================================
# MODULE 4: CHASHKINA+19 & THIN/SS73 SUPERCRITICAL DISK + 5-MODEL TORQUE
# ==============================================================================
def chashkina_disk_vec(B_dip, Mdot_in, P_spin, M_ns=1.4 * M_sun, R_star=1e6, alpha=0.1, disk_mode='chashkina'):
    mu = 0.5 * B_dip * R_star**3; mu30 = mu / 1e30; m14 = M_ns / (1.4 * M_sun)
    Rg = G * M_ns / c**2
    R_co = (G * M_ns * (P_spin / (2.0 * np.pi))**2)**(1.0 / 3.0)
    Mdot_Edd_Ch = 4.0 * np.pi * G * M_ns / (c * KAPPA_T_SOLAR)
    mdot_in = Mdot_in / Mdot_Edd_Ch
    R_A = (mu**2 / (2.0 * Mdot_in * math.sqrt(2.0 * G * M_ns)))**(2.0 / 7.0)
    if disk_mode == 'thin_ss73':
        R_M = 0.5 * R_A; omega_s = (R_M / R_co)**1.5
        R_sph_in = 1.5 * mdot_in * Rg
        Mdot_0 = np.where(R_sph_in <= R_M, Mdot_in, Mdot_in * (R_sph_in / R_M))
        R_sph = 1.5 * (Mdot_0 / Mdot_Edd_Ch) * Rg
        return R_M, R_co, omega_s, R_sph, Mdot_0
    R_plat = 170.0 * ((alpha / 0.1)**(2.0 / 9.0)) * (mu30**(4.0 / 9.0)) * (m14**(-10.0 / 9.0)) * Rg
    R_M_slow = np.maximum(0.5 * R_A, np.minimum(R_plat, 1.11 * R_A))
    R_M = R_M_slow.copy(); is_sup = R_M_slow > 0.55 * R_A
    for _ in range(6):
        ws_try = np.minimum((R_M / R_co)**1.5, 1.0)
        R_M = np.where(is_sup, R_M_slow * (1.0 + 0.38 * ws_try**2), R_M_slow)
    omega_s = (R_M / R_co)**1.5
    R_sph_in = 0.575 * mdot_in * Rg
    Mdot_0 = np.where(R_sph_in <= R_M, Mdot_in, Mdot_in * np.maximum(R_sph_in / R_M, 1.0)**0.10)
    R_sph = 0.575 * (Mdot_0 / Mdot_Edd_Ch) * Rg
    return R_M, R_co, omega_s, R_sph, Mdot_0

def torque_envelope_vec(omega_s):
    ws = np.clip(omega_s, 0.0, 0.975); omw = np.maximum(1.0 - ws, 0.025)
    n_GL = 1.39 * (1.0 - ws * (4.03 * (omw**0.173) - 0.878)) / omw
    n_W95 = np.where(ws < 0.92, (7.0 / 6.0 - (4.0 / 3.0) * ws + (1.0 / 9.0) * ws**2) / np.maximum(1.0 - ws, 0.08), 1.0 - ws / 0.95)
    n_KR = 1.0 - (ws / 0.95)**2
    n_lo = 1.0 - ws / 0.95
    n_hi = 1.40 * (1.0 - ws / 0.98)
    n_min = np.where(omega_s >= 0.98, -10.0, np.minimum.reduce([n_GL, n_W95, n_KR, n_lo]))
    n_max = np.where(omega_s >= 0.98, -1e-6, np.maximum.reduce([np.minimum(n_GL, 1.45), np.minimum(n_W95, 1.45), n_KR, n_hi]))
    return n_min, n_max

# ==============================================================================
# MODULE 5: VERIFIED 2026 12-ULXP CATALOG & JOINT FEASIBILITY ENGINE
# ==============================================================================
ULXP_CATALOG = [
    dict(name="NGC 5907 ULX-1", P=1.137, Pdot_range=(-5.0e-9, -0.8e-9), L_range=(60e39, 220e39),
         PF_min=0.15, prop_L_range=(1.0e39, 2.5e39), Pdot_off=1.2e-9, non_prop_Lmin=None, has_intrinsic_Pdot=True),
    dict(name="M82 X-2", P=1.372, Pdot_range=(-3.0e-10, -0.5e-10), L_range=(8e39, 20e39),
         PF_min=0.10, prop_L_range=(0.25e39, 10e39), Pdot_off=None, non_prop_Lmin=None, has_intrinsic_Pdot=True),
    dict(name="NGC 7793 P13", P=0.417, Pdot_range=(-4.5e-11, -2.0e-11), L_range=(5e39, 10e39),
         PF_min=0.18, prop_L_range=None, Pdot_off=None, non_prop_Lmin=None, has_intrinsic_Pdot=True),
    dict(name="M51 ULX-7", P=2.798, Pdot_range=(-1.0e-9, -1.5e-10), L_range=(5e39, 10e39),
         PF_min=0.05, prop_L_range=(0.2e39, 1.0e39), Pdot_off=None, non_prop_Lmin=None, has_intrinsic_Pdot=True),
    dict(name="NGC 300 ULX-1", P=31.6, Pdot_range=(-6.0e-7, -1.75e-7), L_range=(3e39, 5e39),
         PF_min=0.50, prop_L_range=None, Pdot_off=None, non_prop_Lmin=1e37, has_intrinsic_Pdot=True),
    dict(name="NGC 1313 X-2", P=1.458, Pdot_range=None, L_range=(10e39, 20e39),
         PF_min=0.04, prop_L_range=None, Pdot_off=None, non_prop_Lmin=None, has_intrinsic_Pdot=False),
    dict(name="Swift J0243.6+6124 (DR3)", P=9.833, Pdot_range=(-2.5e-8, -1.8e-8), L_range=(1.8e39, 2.5e39),
         PF_min=0.25, prop_L_range=None, Pdot_off=None, non_prop_Lmin=3.45e35, has_intrinsic_Pdot=True),
    dict(name="Swift J0243.6+6124 (DR2)", P=9.833, Pdot_range=(-2.5e-8, -1.8e-8), L_range=(1.5e39, 2.2e39),
         PF_min=0.25, prop_L_range=None, Pdot_off=None, non_prop_Lmin=6.0e35, has_intrinsic_Pdot=True),
    dict(name="SMC X-3", P=7.80, Pdot_range=(-8.0e-9, -5.0e-9), L_range=(1.2e39, 2.5e39),
         PF_min=0.50, prop_L_range=(3e34, 7e35), Pdot_off=None, non_prop_Lmin=None, has_intrinsic_Pdot=True),
    dict(name="RX J0209.6-7427", P=9.29, Pdot_range=(-1.75e-8, -0.9e-8), L_range=(1.0e39, 2.0e39),
         PF_min=0.30, prop_L_range=None, Pdot_off=None, non_prop_Lmin=1e36, has_intrinsic_Pdot=True),
    dict(name="NGC 4631 X-8", P=9.665, Pdot_range=None, L_range=(2.5e39, 4.5e39),
         PF_min=0.25, prop_L_range=None, Pdot_off=None, non_prop_Lmin=None, has_intrinsic_Pdot=False),
    dict(name="NGC 7456 ULX-1", P=4.51, Pdot_range=None, L_range=(10e39, 15e39),
         PF_min=0.10, prop_L_range=None, Pdot_off=None, non_prop_Lmin=None, has_intrinsic_Pdot=False),
    dict(name="NGC 7793 ULX-4", P=0.397, Pdot_range=None, L_range=(2.5e39, 4.0e39),
         PF_min=0.09, prop_L_range=None, Pdot_off=None, non_prop_Lmin=None, has_intrinsic_Pdot=False),
]

def absolute_torque_beaming_ceiling(src, M_ns=1.4 * M_sun, R_star=1e6, I_ns=1e45, n_max=1.40):
    if not src['has_intrinsic_Pdot'] or src['Pdot_range'] is None:
        return float('inf')
    P = src['P']
    Pdot_lo = min(abs(src['Pdot_range'][0]), abs(src['Pdot_range'][1]))
    L_hi = src['L_range'][1]
    R_co = (G * M_ns * (P / (2.0 * np.pi))**2)**(1.0 / 3.0)
    Mdot_hi_iso = L_hi * R_star / (G * M_ns)
    return ((P**2 / (2.0 * np.pi * I_ns)) * n_max * Mdot_hi_iso * math.sqrt(G * M_ns * R_co)) / Pdot_lo

def analyze_source_vec(src, col_tbl, funnel_C_beam, max_a_by_HR, disk_mode='chashkina',
                       use_propeller=True, M_ns=1.4 * M_sun, R_star=1e6, I_ns=1e45, Mdot0_min=None):
    lBd_1d = np.linspace(11.0, 14.5, 141)
    la_1d = np.linspace(0.0, 2.0, 101)
    lBd_2d, la_2d = np.meshgrid(lBd_1d, la_1d, indexing='ij')
    Bd_2d = 10.0**lBd_2d; a_2d = 10.0**la_2d

    L_lo, L_hi = src['L_range']; P = src['P']; PF_min = src['PF_min']
    R_co = (G * M_ns * (P / (2.0 * np.pi))**2)**(1.0 / 3.0)
    L_int_lo = L_lo / a_2d; Mdot_lo = L_int_lo * R_star / (G * M_ns)
    L_int_hi = L_hi / a_2d; Mdot_hi = L_int_hi * R_star / (G * M_ns)

    RM_hi, _, ws_hi, Rsph_hi, Mdot0_hi = chashkina_disk_vec(Bd_2d, Mdot_hi, P, M_ns, R_star, disk_mode=disk_mode)
    RM_lo, _, ws_lo, Rsph_lo, Mdot0_lo = chashkina_disk_vec(Bd_2d, Mdot_lo, P, M_ns, R_star, disk_mode=disk_mode)

    ok = (ws_hi < 0.98)
    if Mdot0_min is not None:
        ok &= (Mdot0_hi >= Mdot0_min)

    if src['has_intrinsic_Pdot'] and src['Pdot_range'] is not None:
        Pdot_obs_hi = max(abs(src['Pdot_range'][0]), abs(src['Pdot_range'][1]))
        Pdot_obs_lo = min(abs(src['Pdot_range'][0]), abs(src['Pdot_range'][1]))
        _, n_max_hi = torque_envelope_vec(ws_hi)
        n_min_lo, _ = torque_envelope_vec(np.minimum(ws_lo, 0.97))
        Pdot_mod_max = (P**2 / (2.0 * np.pi * I_ns)) * np.maximum(0.0, n_max_hi) * Mdot_hi * np.sqrt(G * M_ns * RM_hi)
        Pdot_mod_min = (P**2 / (2.0 * np.pi * I_ns)) * np.maximum(0.0, n_min_lo) * Mdot_lo * np.sqrt(G * M_ns * RM_lo)
        ok &= (Pdot_mod_max >= Pdot_obs_lo) & (Pdot_mod_min <= Pdot_obs_hi)

    if use_propeller:
        if src['Pdot_off'] is not None:
            N_off = 2.0 * np.pi * I_ns * src['Pdot_off'] / (P**2)
            ok &= (Bd_2d >= 2.0 * math.sqrt(N_off * R_co**3) / (R_star**3))
        if src['non_prop_Lmin'] is not None:
            Mdot_min = src['non_prop_Lmin'] * R_star / (G * M_ns)
            mu_max_np = math.sqrt(((R_co / 0.5)**3.5) * 2.0 * Mdot_min * math.sqrt(2.0 * G * M_ns))
            ok &= (Bd_2d <= 2.0 * mu_max_np / (R_star**3))
        if src['prop_L_range'] is not None:
            Lp_lo, Lp_hi = src['prop_L_range']
            _, _, ws_p_lo, _, _ = chashkina_disk_vec(Bd_2d, (Lp_lo / a_2d) * R_star / (G * M_ns), P, M_ns, R_star, disk_mode=disk_mode)
            _, _, ws_p_hi, _, _ = chashkina_disk_vec(Bd_2d, np.full_like(Bd_2d, Lp_hi * R_star / (G * M_ns)), P, M_ns, R_star, disk_mode=disk_mode)
            ok &= (ws_p_lo >= 0.70) & (ws_p_hi <= 1.25)

    a_max_PF = max(1.0, funnel_C_beam / PF_min)
    pf_ok = (a_2d <= a_max_PF)
    HR_keys = np.array(sorted(max_a_by_HR.keys()))
    aHR_vals = np.array([max_a_by_HR[k] for k in HR_keys])
    Hf_over_RM = np.where(Rsph_hi > RM_hi, 1.5 * (Rsph_hi / RM_hi), 0.0)
    funnel_ok = (a_2d <= np.interp(Hf_over_RM, HR_keys, aHR_vals))

    cB0, cdB, cnB = col_tbl['lBd'][0], col_tbl['lBd'][1] - col_tbl['lBd'][0], len(col_tbl['lBd'])
    cR0, cdR, cnR = col_tbl['lRm'][0], col_tbl['lRm'][1] - col_tbl['lRm'][0], len(col_tbl['lRm'])
    cM0, cdM, cnM = col_tbl['lRM'][0], col_tbl['lRM'][1] - col_tbl['lRM'][0], len(col_tbl['lRM'])
    cL = col_tbl['logL']; lRm_nodes = col_tbl['lRm']
    lRM_lo = np.log10(np.maximum(RM_lo / R_star, 5.0))
    lRM_hi = np.log10(np.maximum(RM_hi / R_star, 5.0))

    def eval_stack(lRM_2d):
        s = np.empty((cnR,) + lBd_2d.shape)
        for idx_r, lr_val in enumerate(lRm_nodes):
            s[idx_r] = trilinear(cL, cB0, cdB, cnB, cR0, cdR, cnR, cM0, cdM, cnM, lBd_2d, np.full_like(lBd_2d, lr_val), lRM_2d)
        return s

    def invert_R(logL_stack, logL_req):
        lR_req = np.where(logL_stack[0] >= logL_req, 0.0, np.inf)
        for k in range(cnR - 1):
            y0, y1 = logL_stack[k], logL_stack[k + 1]
            in_seg = (lR_req > lRm_nodes[-1]) & (y0 < logL_req) & (y1 >= logL_req)
            frac = np.clip((logL_req - y0) / np.maximum(y1 - y0, 1e-12), 0.0, 1.0)
            lR_req = np.where(in_seg, lRm_nodes[k] + frac * (lRm_nodes[k + 1] - lRm_nodes[k]), lR_req)
        return 10.0**lR_req

    st_lo = eval_stack(lRM_lo); st_hi = eval_stack(lRM_hi)
    D_lo_2d = L_int_lo / (10.0**st_lo[0]); D_pk_2d = L_int_hi / (10.0**st_hi[0])
    R_lo_2d = invert_R(st_lo, np.log10(L_int_lo)); R_pk_2d = invert_R(st_hi, np.log10(L_int_hi))
    Bs_lo_2d = R_lo_2d * Bd_2d; Bs_pk_2d = R_pk_2d * Bd_2d

    # Exact supremum over ALL allowed surface fields B_dip <= B_surf <= Bcap
    # (essential when multipoles do not monotonically increase L_max, e.g., tau_beta beta=0.01)
    cap_lo = {}; cap_pk = {}
    for Bcap in (3e14, 1e15, 2e15):
        lR_cap = np.clip(np.log10(np.maximum(Bcap / Bd_2d, 1.0)), 0.0, lRm_nodes[-1])
        L_cap_lo = 10.0**trilinear(cL, cB0, cdB, cnB, cR0, cdR, cnR, cM0, cdM, cnM, lBd_2d, lR_cap, lRM_lo)
        L_cap_hi = 10.0**trilinear(cL, cB0, cdB, cnB, cR0, cdR, cnR, cM0, cdM, cnM, lBd_2d, lR_cap, lRM_hi)
        for idx_r, lr_val in enumerate(lRm_nodes):
            ok_r = lr_val <= lR_cap
            L_cap_lo = np.where(ok_r, np.maximum(L_cap_lo, 10.0**st_lo[idx_r]), L_cap_lo)
            L_cap_hi = np.where(ok_r, np.maximum(L_cap_hi, 10.0**st_hi[idx_r]), L_cap_hi)
        cap_lo[Bcap] = (Bd_2d <= Bcap) & (L_cap_lo >= L_int_lo)
        cap_pk[Bcap] = (Bd_2d <= Bcap) & (L_cap_hi >= L_int_hi)

    a_max_torque = float(np.max(a_2d[ok])) if np.any(ok) else 0.0
    modes_out = {}
    for m, mask in [('FULL', ok & pf_ok & funnel_ok), ('FREE_FUNNEL', ok & pf_ok), ('TORQUE_ONLY', ok)]:
        if not np.any(mask):
            modes_out[m] = dict(feasible_any=False, D_dip_lo=1e9, D_dip_pk=1e9, min_Rmult_lo=1e9, min_Rmult_pk=1e9,
                                min_Bsurf_lo=1e30, min_Bsurf_pk=1e30, Bd_min=1e30, Bd_max=0.0, a_min=1e9, a_max=0.0,
                                a_min_lo_Bcap={3e14: np.inf, 1e15: np.inf, 2e15: np.inf},
                                a_min_pk_Bcap={3e14: np.inf, 1e15: np.inf, 2e15: np.inf},
                                best_pk_pt=None)
            continue
        idx_pk = np.argmin(np.where(mask, D_pk_2d, np.inf))
        i_pk, j_pk = np.unravel_index(idx_pk, Bd_2d.shape)
        d = dict(
            feasible_any=True,
            D_dip_lo=float(np.min(D_lo_2d[mask])), D_dip_pk=float(np.min(D_pk_2d[mask])),
            min_Rmult_lo=float(np.min(R_lo_2d[mask])), min_Rmult_pk=float(np.min(R_pk_2d[mask])),
            min_Bsurf_lo=float(np.min(Bs_lo_2d[mask])), min_Bsurf_pk=float(np.min(Bs_pk_2d[mask])),
            Bd_min=float(np.min(Bd_2d[mask])), Bd_max=float(np.max(Bd_2d[mask])),
            a_min=float(np.min(a_2d[mask])), a_max=float(np.max(a_2d[mask])),
            a_min_lo_Bcap={Bc: float(np.min(a_2d[mask & cap_lo[Bc]])) if np.any(mask & cap_lo[Bc]) else float('inf') for Bc in (3e14, 1e15, 2e15)},
            a_min_pk_Bcap={Bc: float(np.min(a_2d[mask & cap_pk[Bc]])) if np.any(mask & cap_pk[Bc]) else float('inf') for Bc in (3e14, 1e15, 2e15)},
            best_pk_pt=(float(Bd_2d[i_pk, j_pk]), float(a_2d[i_pk, j_pk]), float(RM_hi[i_pk, j_pk])),
        )
        modes_out[m] = d
    return dict(name=src['name'], a_max_torque_abs=absolute_torque_beaming_ceiling(src, M_ns, R_star, I_ns),
                a_max_torque=a_max_torque, a_max_PF=a_max_PF, modes=modes_out)

# ==============================================================================
# MAIN EXECUTION & COMPREHENSIVE ASSERTIONS
# ==============================================================================
def main():
    T_start = time.time()
    print("=" * 124)
    print("PC-002298 VERIFICATION SUITE (REV. 2): SULEIMANOV+22 RECONCILIATION + MULTIPOLAR COLUMNS + FREDHOLM FUNNELS + 12-ULXP AUDIT")
    print("=" * 124)

    # --- 1A. Build opacity/pair tables & run Module 1 standard benchmarks ---
    tbl = build_opacity_and_pair_tables()
    print("\n--- SECTION 1A: MODULE 1 BENCHMARKS (OPACITIES, PAIR THERMO, QED PROPAGATOR VS #10106) ---")
    kt_p92, kp_p92 = eval_single_rosseland(1e14, 1.0, mode='bare_nr')
    p92_perp_an = (np.pi**2) * (1.0 / (11.577 * 100.0))**2
    p92_par_an = 2.0 * p92_perp_an
    kt_zf, kp_zf = eval_single_rosseland(1e9, 1.0, mode='bare_nr')
    print(f"  Paczynski (1992) 1e14 G, 1 keV: k_perp/k_T = {kt_p92/KAPPA_T_SOLAR:.4e} (analytic {p92_perp_an:.4e}), "
          f"k_par/k_T = {kp_p92/KAPPA_T_SOLAR:.4e} (analytic {p92_par_an:.4e})")
    print(f"  Zero-field Thomson 1e9 G, 1 keV: k_perp/k_T = {kt_zf/KAPPA_T_SOLAR:.5f}, k_par/k_T = {kp_zf/KAPPA_T_SOLAR:.5f}")
    assert abs(kt_p92 / KAPPA_T_SOLAR - p92_perp_an) / p92_perp_an < 0.03
    assert abs(kt_zf / KAPPA_T_SOLAR - 1.0) < 0.01

    ne0_10 = np.array([10.0 / (1.17 * m_p)])
    np14, P14 = pair_thermo_batch_ne(150.0, 1e14, ne0_10)
    np15, P15 = pair_thermo_batch_ne(150.0, 1e15, ne0_10)
    Prad150 = a_rad * (150.0 * keV_erg / k_B)**4 / 3.0
    print(f"  Mushtukov+19 pair thermo (rho=10, T=150 keV): B=1e14 -> n+/ne0={np14[0]/ne0_10[0]:.3e}, P_e/Prad={P14[0]/Prad150:.3f}; "
          f"B=1e15 -> n+/ne0={np15[0]/ne0_10[0]:.3e}, P_e/Prad={P15[0]/Prad150:.2f} (B-scaling ratio {P15[0]/P14[0]:.2f} vs 10.0)")
    assert 0.8 < P14[0] / Prad150 < 1.3 and 9.0 < P15[0] / P14[0] < 10.2

    k_qed100_f1, _ = eval_single_rosseland(1e14, 100.0, rho=10.0, mode='qed_full', fX=1.0)
    k_qed100_f05, _ = eval_single_rosseland(1e14, 100.0, rho=10.0, mode='qed_full', fX=0.5)
    k_sul100_f05, _ = eval_single_rosseland(1e14, 100.0, rho=10.0, mode='sul_rel_full', fX=0.5)
    agg_400 = alpha_gg_exact(np.array([400.0, 1000.0]), 100.0) / 10.0
    print(f"  Opacity at 1e14 G, 100 keV, rho=10: QED(fX=1.0)={k_qed100_f1:.2f}, QED(fX=0.5)={k_qed100_f05:.2f}, "
          f"RelEc(fX=0.5)={k_sul100_f05:.2f} vs digitized ross_op.pdf=228 cm^2/g; k_gg(400, 1000 keV)=({agg_400[0]:.2f}, {agg_400[1]:.2f})")
    assert 200.0 < k_sul100_f05 < 260.0 and 1.5 < agg_400[0] < 4.0 and 60.0 < agg_400[1] < 130.0

    for B_chk, T_chk in [(1e14, 20.0), (5e14, 20.0), (1e15, 50.0)]:
        k_q, _ = eval_single_rosseland(B_chk, T_chk, mode='qed_bare')
        k_10106, _ = eval_single_rosseland(B_chk, T_chk, mode='rel_10106')
        print(f"  QED propagator vs #10106 rel_landau_BQ ({B_chk:.0e} G, {T_chk:.0f} keV): k_QED={k_q:.3e}, k_10106={k_10106:.3e} (ratio {k_10106/k_q:.2f}x)")
        assert k_10106 / k_q > 2.0

    # --- 1B. Exact 8x8 Dirac-Landau QED Proof & Digitized Suleimanov+22 ross_op.pdf Comparison ---
    print("\n--- SECTION 1B: EXACT 8x8 DIRAC-LANDAU QED PROOF (sigma_X ~ B^-2) vs SULEIMANOV+22 ross_op.pdf (RelEc ~ B^-1) ---")
    k10 = 10.0 / mec2_keV
    sig_zf = exact_qed_dipole_X_total(1e-6, 1e-4)
    print(f"  Zero-field Thomson limit (b=1e-6, k=1e-4): exact 8x8 Dirac resolvent = {sig_zf:.6f} (exact 1.000000)")
    assert abs(sig_zf - 1.0) < 1e-3
    for B_G in [1e13, B_Q, 1e14, 3e14, 1e15, 100.0 * B_Q]:
        b = B_G / B_Q; b_rel = math.sqrt(1.0 + 2.0 * b) - 1.0
        sig_q = exact_qed_dipole_X_total(b, k10)
        an_q = (k10**2 * (b**2 + k10**2)) / (b**2 - k10**2)**2
        sig_r = (k10 / b_rel)**2
        print(f"  B={B_G:8.2e} G (b={b:6.2f}): exact QED={sig_q:.5e} | k^2(b^2+k^2)/(b^2-k^2)^2={an_q:.5e} (rat {sig_q/an_q:.6f}) | RelEc=(k/b_rel)^2={sig_r:.3e} ({sig_r/sig_q:5.2f}x)")
        assert abs(sig_q / an_q - 1.0) < 0.003

    print("  Digitized Suleimanov+22 Fig. 1 left (ross_op.pdf) vs RelEc(fX=0.5) & exact QED(fX=0.5):")
    sul_ross_pts = [
        (1e13, 3.0,  0.1, 5.75e-3),
        (1e14, 3.0,  0.1, 1.19e-4),
        (1e13, 10.0, 0.1, 5.37e-2),
        (1e14, 10.0, 0.1, 1.10e-3),
        (1e14, 10.0, 10., 1.24e-3),
        (1e14, 50.0, 10., 2.29e-1),
        (1e14, 100., 10., 2.28e+2),
        (1e14, 150., 10., 3.43e+3),
    ]
    k_r13_10 = eval_single_rosseland(1e13, 10.0, rho=0.1, mode='sul_rel_full', fX=0.5)[0]
    k_r14_10 = eval_single_rosseland(1e14, 10.0, rho=0.1, mode='sul_rel_full', fX=0.5)[0]
    k_q13_10 = eval_single_rosseland(1e13, 10.0, rho=0.1, mode='qed_full', fX=0.5)[0]
    k_q14_10 = eval_single_rosseland(1e14, 10.0, rho=0.1, mode='qed_full', fX=0.5)[0]
    for B_G, T_k, rh, ref in sul_ross_pts:
        ks, _ = eval_single_rosseland(B_G, T_k, rho=rh, mode='sul_rel_full', fX=0.5)
        kq, _ = eval_single_rosseland(B_G, T_k, rho=rh, mode='qed_full', fX=0.5)
        print(f"    B={B_G:.0e}, T={T_k:5.1f} keV, rho={rh:4.1f}: ross_op.pdf={ref:9.2e} | RelEc(f0.5)={ks:9.2e} (rat {ks/ref:.2f}) | QED(f0.5)={kq:9.2e} (rat {kq/ref:.2f})")
    print(f"  Pair-free ratio kappa(1e13)/kappa(1e14) at T=10 keV, rho=0.1: ross_op.pdf={5.37e-2/1.10e-3:.1f} | RelEc={k_r13_10/k_r14_10:.1f} | QED={k_q13_10/k_q14_10:.1f}")
    assert 40.0 < k_r13_10 / k_r14_10 < 55.0 and 95.0 < k_q13_10 / k_q14_10 < 110.0

    # --- 2A. Coupled Implicit Asymptotic Scaling ---
    print("\n--- SECTION 2A: COUPLED IMPLICIT ASYMPTOTIC SCALING (NO EXACT CANCELLATION ALONG L_max) ---")
    for lbl, PhiP_fn, g_fn in [
        ("Asymptotic Phi_P = t^(3/2) exp(-1/t), g = t^3", lambda t: (t**1.5) * math.exp(-1.0 / t), lambda t: t**3),
        ("Exact n=0 Landau FD Phi_P, g = t^2*(Phi_P/Phi_n)", Phi_P_ground_FD, lambda t: (t**2) * Phi_P_ground_FD(t) / Phi_n_ground_FD(t)),
    ]:
        print(f"  [{lbl}]")
        for t0 in [0.20, 0.25, 0.30]:
            r = solve_coupled_asymptotic_system(PhiP_fn, g_fn, t0)
            print(f"    t(z=0.2)={t0:.2f} ({t0*mec2_keV:5.1f} keV): eta_P={r['etaP']:.3f} | "
                  f"L(0.1)/L(0.2)={r['L_ratio']:.4f} (t-> {r['t01']:.4f}) | "
                  f"local dlnL/dlnB={r['dlnL_dlnB_loc']:.4f}, 2x-step={r['dlnL_dlnB_2x']:.4f}, 6.67x-step={r['dlnL_dlnB_67x']:.4f}")
            if t0 == 0.20:
                assert 1.24 < r['L_ratio'] < 1.26 and 0.64 < r['dlnL_dlnB_loc'] < 0.67
            if t0 == 0.30:
                assert 1.41 < r['L_ratio'] < 1.43 and 0.72 < r['dlnL_dlnB_loc'] < 0.75

    # --- 2B. 2D Multipolar Column Benchmarks (linear_x + QED) ---
    print("\n--- SECTION 2B: 2D LINEAR-X + QED MULTIPOLAR COLUMN BENCHMARKS, NUMERICAL SCALING & VALIDITY RANGE ---")
    div2 = check_div_B(1e13, 1e14, ell=2); div3 = check_div_B(1e13, 1e14, ell=3)
    print(f"  Multipolar div(B)=0 check: l=2 -> {div2:.2e}, l=3 -> {div3:.2e}")
    assert div2 < 1e-8 and div3 < 1e-8

    print("  Pure-dipole L_max(B) under linear_x + QED (0.5*R_A, zeta=0.2; note Brice+21 fixed zeta=0.2 vs M15 Fig.5 zeta~1):")
    dip_pf_12, *_ = solve_column_selfcons_RM(tbl, 1e12, 0.0, disk_mode='0.5RA', pairs=False, Nz=64, Nint=40)
    dip_pf_14, *_ = solve_column_selfcons_RM(tbl, 1e14, 0.0, disk_mode='0.5RA', pairs=False, Nz=64, Nint=40)
    dip_pl_14, *_ = solve_column_selfcons_RM(tbl, 1e14, 0.0, disk_mode='0.5RA', pairs=True, Nz=64, Nint=40)
    dip_pf_3e14, *_ = solve_column_selfcons_RM(tbl, 3e14, 0.0, disk_mode='0.5RA', pairs=False, Nz=64, Nint=40)
    dip_pl_3e14, *_ = solve_column_selfcons_RM(tbl, 3e14, 0.0, disk_mode='0.5RA', pairs=True, Nz=64, Nint=40)
    dip_pf_15, *_ = solve_column_selfcons_RM(tbl, 1e15, 0.0, disk_mode='0.5RA', pairs=False, Nz=64, Nint=40)
    dip_pl_15, *_ = solve_column_selfcons_RM(tbl, 1e15, 0.0, disk_mode='0.5RA', pairs=True, Nz=64, Nint=40)
    print(f"    1e12 G: pair-free={dip_pf_12:.3e} (M15 Fig.5 ~1.0e39, Brice+21 Fig.12 ~1.3e39)")
    print(f"    1e14 G: pair-free={dip_pf_14:.3e} (Brice+21 zeta=0.2 ~2.5e40; M15 zeta~1 is 1.1e40) | linear_x+QED pair={dip_pl_14:.3e} (rat {dip_pl_14/dip_pf_14:.3f})")
    print(f"    3e14 G: pair-free={dip_pf_3e14:.3e} | linear_x+QED pair={dip_pl_3e14:.3e} (rat {dip_pl_3e14/dip_pf_3e14:.3f})")
    print(f"    1e15 G: pair-free={dip_pf_15:.3e} | linear_x+QED pair={dip_pl_15:.3e} (rat {dip_pl_15/dip_pf_15:.3f}; rises ~B^1.02, does NOT reproduce Sul22 plateau -- see Sec. 2C!)")
    assert 0.9e39 < dip_pf_12 < 1.8e39 and 2.0e40 < dip_pf_14 < 3.1e40

    Bd_ref = 2e13; RM_ref = 100.0 * 1e6
    print("  Multipolar B_surf scaling & self-consistency at B_dip=2e13 G, R_M=100 R_* (octupole l=3, linear_x+QED, zeta=0.2):")
    L_pf_vals = {}; L_pl_vals = {}
    for Bs in [5e13, 1e14, 2e14, 3e14, 5e14, 1e15, 2e15]:
        r_pf = solve_column_Lmax_given_RM(tbl, Bd_ref, Bs - Bd_ref, RM_ref, pairs=False, Nz=64, Nint=40)
        r_pl = solve_column_Lmax_given_RM(tbl, Bd_ref, Bs - Bd_ref, RM_ref, pairs=True, Nz=64, Nint=40)
        rp = solve_column_Lmax_given_RM(tbl, Bd_ref, Bs * 1.05 - Bd_ref, RM_ref, pairs=True, Nz=64, Nint=40)
        rm = solve_column_Lmax_given_RM(tbl, Bd_ref, Bs * 0.95 - Bd_ref, RM_ref, pairs=True, Nz=64, Nint=40)
        loc_slL = math.log(rp[0] / rm[0]) / math.log(1.05 / 0.95)
        loc_slT = math.log(rp[2] / rm[2]) / math.log(1.05 / 0.95)
        L_pf_vals[Bs] = r_pf[0]; L_pl_vals[Bs] = r_pl[0]
        print(f"    Bs={Bs:7.1e} G: free L={r_pf[0]:.3e} (T={r_pf[2]:5.1f}) | "
              f"pair L={r_pl[0]:.3e} (T={r_pl[2]:5.1f} keV, t={r_pl[2]/mec2_keV:.3f}, Fp={r_pl[3]:5.1f}, "
              f"n+/n+max={r_pl[5]:.3f}, P/PB={r_pl[4]:.2e}, Lnu/L={r_pl[1]:.2e}) | "
              f"loc dlnL/dlnB={loc_slL:.3f}, dlnT/dlnB={loc_slT:.3f}")
        assert r_pl[5] < 1.0 and r_pl[4] < 1e-2 and r_pl[1] < 1e-6
    slope_pf = math.log(L_pf_vals[2e15] / L_pf_vals[3e14]) / math.log(2e15 / 3e14)
    slope_pl = math.log(L_pl_vals[2e15] / L_pl_vals[3e14]) / math.log(2e15 / 3e14)
    print(f"  Mean d(ln L_max)/d(ln B_surf) in [3e14, 2e15] G: pair-free = {slope_pf:.3f} vs pair-loaded = {slope_pl:.3f}")
    assert slope_pf > 0.90 and 0.55 < slope_pl < 0.70

    print("  Numerical zeta-sensitivity sweep across B_surf (B_dip=2e13 G, R_M=100 R_*, l=3, linear_x+QED):")
    h_g = 1e6 * (np.linspace(0.02, 1.0, 64)**1.5)
    l02, d02, S02, _ = col_geom(h_g, Bd_ref, 1e15 - Bd_ref, RM_ref, 1e6, 0.2, 3)
    l01, d01, S01, _ = col_geom(h_g, Bd_ref, 1e15 - Bd_ref, RM_ref, 1e6, 0.1, 3)
    geom_prod_ratio = float(((l01[0] / d01[0]) * S01[0]) / ((l02[0] / d02[0]) * S02[0]))
    print(f"    Finite-zeta geometry ratio [(l/d)*S_D](z=0.1)/[(l/d)*S_D](z=0.2) = {geom_prod_ratio:.4f}")
    z_ratios_pl = {}
    for Bs in [2e13, 5e13, 1e14, 3e14, 1e15, 2e15]:
        r05 = solve_column_Lmax_given_RM(tbl, Bd_ref, Bs - Bd_ref, RM_ref, pairs=True, zeta=0.05, Nz=64, Nint=40)
        r01 = solve_column_Lmax_given_RM(tbl, Bd_ref, Bs - Bd_ref, RM_ref, pairs=True, zeta=0.10, Nz=64, Nint=40)
        r02 = solve_column_Lmax_given_RM(tbl, Bd_ref, Bs - Bd_ref, RM_ref, pairs=True, zeta=0.20, Nz=64, Nint=40)
        r04 = solve_column_Lmax_given_RM(tbl, Bd_ref, Bs - Bd_ref, RM_ref, pairs=True, zeta=0.40, Nz=64, Nint=40)
        rf01 = solve_column_Lmax_given_RM(tbl, Bd_ref, Bs - Bd_ref, RM_ref, pairs=False, zeta=0.10, Nz=64, Nint=40)
        rf02 = solve_column_Lmax_given_RM(tbl, Bd_ref, Bs - Bd_ref, RM_ref, pairs=False, zeta=0.20, Nz=64, Nint=40)
        z_ratios_pl[Bs] = r01[0] / r02[0]
        print(f"    Bs={Bs:7.1e} G: L(0.1)/L(0.2) = {r01[0]/r02[0]:.4f} (free {rf01[0]/rf02[0]:.4f}), "
              f"L(0.05)/L(0.40) = {r05[0]/r04[0]:.4f} | T(0.2->0.1) = {r02[2]:5.1f}->{r01[2]:5.1f} keV ({r01[2]/r02[2]:.3f}x)")
    assert z_ratios_pl[2e13] > 1.25 and z_ratios_pl[1e14] > 1.12 and 1.05 < z_ratios_pl[1e15] < 1.12

    print("  Lower-field zeta-sensitivity breakdown (Swift J0243 & NGC 7793 P13 regimes):")
    for lbl, Bd_t, RM_t, Bs_list in [
        ("Swift J0243 (Bd=6.31e12, RM=70.5 R*)", 6.31e12, 70.5e6, [6.31e12, 1.5e13, 1e14]),
        ("NGC 7793 P13 (Bd=1.41e13, RM=86.9 R*)", 1.41e13, 86.9e6, [1.41e13, 3e13, 1e14]),
    ]:
        for Bs in Bs_list:
            r02 = solve_column_Lmax_given_RM(tbl, Bd_t, Bs - Bd_t, RM_t, pairs=True, zeta=0.2, Nz=64, Nint=40)
            r01 = solve_column_Lmax_given_RM(tbl, Bd_t, Bs - Bd_t, RM_t, pairs=True, zeta=0.1, Nz=64, Nint=40)
            print(f"    {lbl} Bs={Bs:7.2e}: L(0.1)/L(0.2)={r01[0]/r02[0]:.3f}, T(0.2->0.1)={r02[2]:4.1f}->{r01[2]:4.1f} keV, Fp(0.2)={r02[3]:.1f}")

    _, _, _, _, _, _, p02 = solve_column_Lmax_given_RM(tbl, Bd_ref, 1e15 - Bd_ref, RM_ref, pairs=True, zeta=0.2, Nz=64, Nint=40, return_profile=True)
    _, _, _, _, _, _, p01 = solve_column_Lmax_given_RM(tbl, Bd_ref, 1e15 - Bd_ref, RM_ref, pairs=True, zeta=0.1, Nz=64, Nint=40, return_profile=True)
    print("  Vertical stratification at Bd=2e13 G, Bs=1e15 G, RM=100 R*:")
    for idx in [0, 24, 32, 40, 48]:
        print(f"    h/R*={p02['h_over_R'][idx]:.3f} (B={p02['B'][idx]:.2e}, cumL={p02['fracL'][idx]:.2f}): "
              f"z=0.2 [Tc={p02['T_c'][idx]:5.1f}, Pe/Pr={p02['Prat'][idx]:4.2f}, Fp={p02['Fp'][idx]:5.1f}] | "
              f"z=0.1 [Tc={p01['T_c'][idx]:5.1f}, Pe/Pr={p01['Prat'][idx]:4.2f}, Fp={p01['Fp'][idx]:5.1f}]")

    print("  6-variant sensitivity at B_dip=2e13 G, R_M=100 R_*, B_surf=1e15 & 2e15 G (linear_x+QED):")
    for vname, kw in [
        ('fiducial (z=0.2,fX=1,xi=1,l=3)', dict(zeta=0.2, fX=1.0, xi=1.0, ell=3, cap_energy=False)),
        ('energy_cap (Mushtukov+19 Eq.9)', dict(zeta=0.2, fX=1.0, xi=1.0, ell=3, cap_energy=True)),
        ('thin_wall (zeta=0.1)',           dict(zeta=0.1, fX=1.0, xi=1.0, ell=3, cap_energy=False)),
        ('mixed_pol (fX=0.7)',             dict(zeta=0.2, fX=0.7, xi=1.0, ell=3, cap_energy=False)),
        ('vel_prof (xi=0.5)',              dict(zeta=0.2, fX=1.0, xi=0.5, ell=3, cap_energy=False)),
        ('quadrupole (l=2)',               dict(zeta=0.2, fX=1.0, xi=1.0, ell=2, cap_energy=False)),
    ]:
        l15 = solve_column_Lmax_given_RM(tbl, Bd_ref, 1e15 - Bd_ref, RM_ref, pairs=True, Nz=64, Nint=40, **kw)[0]
        l20 = solve_column_Lmax_given_RM(tbl, Bd_ref, 2e15 - Bd_ref, RM_ref, pairs=True, Nz=64, Nint=40, **kw)[0]
        print(f"    {vname:32s}: L(1e15) = {l15:.3e}, L(2e15) = {l20:.3e} erg/s")
        assert l15 < 6.5e40 and l20 < 9.5e40

    print("  Column convergence & exact separable ODE vs converged Picard (Bd=2e13 G, Bs=1e15 G, RM=100 R*):")
    conv_cols = []
    for nz, nint in [(32, 24), (64, 40), (96, 64), (128, 80)]:
        Lc, _, Tc, *_ = solve_column_Lmax_given_RM(tbl, Bd_ref, 1e15 - Bd_ref, RM_ref, pairs=True, Nz=nz, Nint=nint)
        conv_cols.append((nz, nint, Lc, Tc))
        print(f"    (Nz={nz:3d}, Nint={nint:2d}): L_max = {Lc:.4e} erg/s, T_max = {Tc:.2f} keV")
    L_ex64 = solve_column_Lmax_given_RM(tbl, Bd_ref, 1e15 - Bd_ref, RM_ref, pairs=True, Nz=64, Nint=80)[0]
    L_pic, it_pic, err_pic = verify_exact_ode_vs_picard(tbl, Bd_ref, 1e15 - Bd_ref, RM_ref, L_ex64, Nz=64, Nx=64)
    print(f"    Exact ODE (64x80) L={L_ex64:.5e} vs converged Picard (64x64, it={it_pic}, err={err_pic:.2e}) L_out={L_pic:.5e} (ratio {L_pic/L_ex64:.5f})")
    assert abs(conv_cols[0][2] - conv_cols[-1][2]) / conv_cols[-1][2] < 0.015
    assert abs(L_pic / L_ex64 - 1.0) < 0.005

    print("  Direct NGC 5907 ULX-1 comparison at Brice+21 Sec. 3.6.1 point (Bd=2.8e13 G, b=0.1475) & our FF optimum:")
    for lbl, Bd_c, a_c, L_pk_c in [
        ("Brice+21 (Bd=2.8e13, b=0.1475, Lpk=2.2e41)", 2.8e13, 1.0 / 0.1475, 2.2e41),
        ("Brice+21 (Bd=2.8e13, b=0.1475, Lpk=2.3e41)", 2.8e13, 1.0 / 0.1475, 2.3e41),
        ("Opt FF   (Bd=3.76e13, a=10.0,  Lpk=2.2e41)", 3.76e13, 10.0,        2.2e41),
    ]:
        L_int = L_pk_c / a_c
        Mdot = L_int * 1e6 / (G * 1.4 * M_sun)
        RM_ch, *_ = chashkina_disk_vec(np.array([Bd_c]), np.array([Mdot]), 1.137)
        RM_th, *_ = chashkina_disk_vec(np.array([Bd_c]), np.array([Mdot]), 1.137, disk_mode='thin_ss73')
        for dm_lbl, RM_v in [("Chashkina", RM_ch[0]), ("Thin/0.5RA", RM_th[0])]:
            R_pf = brentq(lambda R: solve_column_Lmax_given_RM(tbl, Bd_c, (R - 1.0) * Bd_c, RM_v, pairs=False, Nz=64, Nint=40)[0] - L_int, 1.0, 100.0, xtol=1e-2)
            R_pl = brentq(lambda R: solve_column_Lmax_given_RM(tbl, Bd_c, (R - 1.0) * Bd_c, RM_v, pairs=True,  Nz=64, Nint=40)[0] - L_int, 1.0, 100.0, xtol=1e-2)
            print(f"    {lbl} [{dm_lbl:10s}, RM={RM_v/1e6:5.1f} R*]: pair-free Bs={R_pf*Bd_c:.2e} (R={R_pf:.2f}) | pair-loaded Bs={R_pl*Bd_c:.2e} (R={R_pl:.2f}, {R_pl/R_pf:.2f}x)")

    # --- 2C. SULEIMANOV ET AL. (2022) RECONCILIATION ABLATION (REQUEST 1) ---
    print("\n--- SECTION 2C: SULEIMANOV ET AL. (2022) RECONCILIATION ABLATION & MULTIPOLAR LEVERAGE ---")
    B_abl = [1e12, 1e13, 1e14, 3.16e14, 1e15]
    abl_configs = [
        ("A0. Fiducial linear_x + QED (0.5RA, f1, z0.2, xi1)",       dict(disk_mode='0.5RA',     opacity_key='kt_full_f1',  flux_mode='linear_x', rect_dh=False, l_fac=1.0, zeta=0.2, xi=1.0)),
        ("A1. + Chashkina RM only (linear_x + QED, f1, z0.2, xi1)", dict(disk_mode='chashkina', opacity_key='kt_full_f1',  flux_mode='linear_x', rect_dh=False, l_fac=1.0, zeta=0.2, xi=1.0)),
        ("A2. + Sul22 geom/vel/pol only (Ch, f0.5, z0.1, xi0.5, l0.5)", dict(disk_mode='chashkina', opacity_key='kt_full_f05', flux_mode='linear_x', rect_dh=False, l_fac=0.5, zeta=0.1, xi=0.5)),
        ("A3. + drop Pe in hydrostat (still linear_x + QED)",       dict(disk_mode='chashkina', opacity_key='kt_full_f05', flux_mode='linear_x', rect_dh=False, l_fac=0.5, zeta=0.1, xi=0.5, include_Pe_hydro=False)),
        ("B1. Mech 1 only: QED f1 + tau_beta(0.1) + rect (vpy geom)", dict(disk_mode='chashkina', opacity_key='kt_full_f1', flux_mode='tau_beta', beta_tau=0.1, rect_dh=True, l_fac=1.0, zeta=0.2, xi=1.0)),
        ("B2. Mech 1 only: QED f0.5 + tau_beta(0.1) + rect (Sul22 geom)", dict(disk_mode='chashkina', opacity_key='kt_full_f05', flux_mode='tau_beta', beta_tau=0.1, rect_dh=True, l_fac=0.5, zeta=0.1, xi=0.5)),
        ("B3. Mech 1 core-limit: QED f0.5 + const_Tc(0.1) + rect",  dict(disk_mode='chashkina', opacity_key='kt_full_f05', flux_mode='const_Tc', beta_tau=0.1, rect_dh=True, l_fac=0.5, zeta=0.1, xi=0.5)),
        ("B4. Mech 1 only: QED f0.5 + tau_beta(0.01) + rect",       dict(disk_mode='chashkina', opacity_key='kt_full_f05', flux_mode='tau_beta', beta_tau=0.01, rect_dh=True, l_fac=0.5, zeta=0.1, xi=0.5)),
        ("C1. Mech 2 only: RelEc f0.5 + linear_x (Sul22 geom)",     dict(disk_mode='chashkina', opacity_key='kt_sul_f05',  flux_mode='linear_x', rect_dh=False, l_fac=0.5, zeta=0.1, xi=0.5)),
        ("D1. BOTH (Sul22 b=0.1, l0.5): RelEc + tau_beta(0.1) + rect", dict(disk_mode='chashkina', opacity_key='kt_sul_f05', flux_mode='tau_beta', beta_tau=0.1, rect_dh=True, l_fac=0.5, zeta=0.1, xi=0.5)),
        ("D2. BOTH (Sul22 b=0.1, l1.0): RelEc + tau_beta(0.1) + rect", dict(disk_mode='chashkina', opacity_key='kt_sul_f05', flux_mode='tau_beta', beta_tau=0.1, rect_dh=True, l_fac=1.0, zeta=0.1, xi=0.5)),
        ("D3. BOTH core-limit (b=0.1, l0.5): RelEc + const_Tc",     dict(disk_mode='chashkina', opacity_key='kt_sul_f05',  flux_mode='const_Tc', beta_tau=0.1, rect_dh=True, l_fac=0.5, zeta=0.1, xi=0.5)),
        ("D4. BOTH (Sul22 b=0.01, l0.5): RelEc + tau_beta(0.01)",   dict(disk_mode='chashkina', opacity_key='kt_sul_f05',  flux_mode='tau_beta', beta_tau=0.01, rect_dh=True, l_fac=0.5, zeta=0.1, xi=0.5)),
    ]
    print(f"  {'Pure-Dipole Ablation Variant':62s} | {'1e12':>8s} {'1e13':>8s} {'1e14':>8s} {'3.16e14':>8s} {'1e15':>8s} | sl[14-15]")
    abl_results = {}
    for nm, kw in abl_configs:
        vals = [solve_column_selfcons_RM(tbl, B, 0.0, Nz=48, Nint=32, **kw)[0] for B in B_abl]
        sl = math.log10(vals[-1] / vals[2])
        abl_results[nm[:2]] = (vals, sl)
        print(f"  {nm:62s} | " + " ".join(f"{v:8.2e}" for v in vals) + f" | {sl:6.3f}")
    print(f"  {'Digitized Suleimanov+22 fig2.pdf (beta=0.1, thick solid)':62s} | 6.92e+39 7.16e+39 3.42e+40 6.72e+40 5.99e+40 |  0.243")
    print(f"  {'Digitized Suleimanov+22 fig2.pdf (beta=0.01, thick dashed)':62s} | 7.42e+40 3.31e+40 5.33e+40 5.55e+40 6.43e+40 |  0.082")
    assert abl_results['A0'][1] > 0.95 and abl_results['A1'][1] > 0.90
    assert abl_results['B2'][1] < 0.70 and abl_results['D1'][1] < 0.46 and abl_results['D4'][1] < 0.36
    assert 5.5e40 < abl_results['D2'][0][-1] < 7.2e40 and 5.8e40 < abl_results['D4'][0][-1] < 7.5e40

    # Cool-skin bypass quantitative diagnostic at B=1e15 G (Chashkina pure dipole, linear_x QED f1)
    L_d15, _, T_d15, _, _, _, prof_d15, RM_d15 = solve_column_selfcons_RM(
        tbl, 1e15, 0.0, disk_mode='chashkina', opacity_key='kt_full_f1', flux_mode='linear_x', Nz=48, Nint=32, return_profile=True
    )
    idx_cs = int(np.argmin(np.abs(prof_d15['h_over_R'] - 0.31)))
    B_cs = prof_d15['B'][idx_cs]; rho_cs = prof_d15['rho'][idx_cs]; Tc_cs = prof_d15['T_c'][idx_cs]
    B0, dB, nB = tbl['logB'][0], tbl['logB'][1] - tbl['logB'][0], len(tbl['logB'])
    T0, dT, nT = tbl['logT'][0], tbl['logT'][1] - tbl['logT'][0], len(tbl['logT'])
    R0, dR, nR = tbl['logrho'][0], tbl['logrho'][1] - tbl['logrho'][0], len(tbl['logrho'])
    Ts_g = np.linspace(5.0, Tc_cs, 300)
    Ps_g = a_rad * (Ts_g * keV_erg / k_B)**4 / 3.0
    kt_cs = 10.0**trilinear(tbl['kt_full_f1'], B0, dB, nB, T0, dT, nT, R0, dR, nR,
                            np.full_like(Ts_g, math.log10(B_cs)), np.log10(Ts_g), np.full_like(Ts_g, math.log10(rho_cs)))
    Fp_cs = 10.0**trilinear(tbl['Fpair'], B0, dB, nB, T0, dT, nT, R0, dR, nR,
                            np.full_like(Ts_g, math.log10(B_cs)), np.log10(Ts_g), np.full_like(Ts_g, math.log10(rho_cs)))
    J_tot_cs = np.trapezoid(1.0 / kt_cs, Ps_g)
    f45 = float(np.trapezoid(1.0 / kt_cs[Ts_g <= 45.0], Ps_g[Ts_g <= 45.0]) / J_tot_cs)
    f50 = float(np.trapezoid(1.0 / kt_cs[Ts_g <= 50.0], Ps_g[Ts_g <= 50.0]) / J_tot_cs)
    f60 = float(np.trapezoid(1.0 / kt_cs[Ts_g <= 60.0], Ps_g[Ts_g <= 60.0]) / J_tot_cs)
    ipk = int(np.argmax(Ps_g / kt_cs))
    pk_ratio = float((Ps_g[ipk] / kt_cs[ipk]) / (Ps_g[-1] / kt_cs[-1]))
    print(f"  Cool-skin bypass diagnostic (Chashkina 1e15 G dipole, h/R*={prof_d15['h_over_R'][idx_cs]:.2f}, B={B_cs:.2e}, Tc={Tc_cs:.1f} keV, Fp_core={Fp_cs[-1]:.1f}):")
    print(f"    linear_x J(P1) frac from T<=45/50/60 keV = {f45:.3f}/{f50:.3f}/{f60:.3f} (Fp at 45 keV = {Fp_cs[Ts_g<=45.0][-1]:.2f}); "
          f"peak P/k at T={Ts_g[ipk]:.1f} keV is {pk_ratio:.1f}x core value")
    print(f"    tau_beta exact weight frac in hot half P>0.5*Pc: linear_x=0.500 | beta=1 -> {0.5**0.5:.3f} | beta=0.1 -> {0.5**(0.1/1.1):.3f} | beta=0.01 -> {0.5**(0.01/1.01):.3f}")
    assert f45 > 0.70 and f60 > 0.94 and pk_ratio > 25.0

    # Multipolar B_surf-leverage ablation at B_dip=2e13 G, R_M=100 R_* (octupole l=3)
    print("  Multipolar B_surf-leverage ablation at B_dip=2e13 G, R_M=100 R_* (octupole l=3):")
    Bs_abl = [2e13, 1e14, 3e14, 1e15, 2e15]
    print(f"  {'Model':38s} | {'2e13 (dip)':>10s} {'1e14':>9s} {'3e14':>9s} {'1e15':>9s} {'2e15':>9s} | Gain(1e15/dip)")
    for m_nm, kw in [
        ("fiducial_pair (QED f1, lin_x, z0.2)",   dict(opacity_key='kt_full_f1',  flux_mode='linear_x', rect_dh=False, l_fac=1.0, zeta=0.2, xi=1.0)),
        ("qed_tau_b01   (QED f1, tau0.1, z0.2)",  dict(opacity_key='kt_full_f1',  flux_mode='tau_beta', beta_tau=0.1, rect_dh=True, l_fac=1.0, zeta=0.2, xi=1.0)),
        ("qed_tau_b01_s22 (QED f0.5, tau0.1)",    dict(opacity_key='kt_full_f05', flux_mode='tau_beta', beta_tau=0.1, rect_dh=True, l_fac=0.5, zeta=0.1, xi=0.5)),
        ("sul22_b01_l05 (RelEc f0.5, tau0.1)",    dict(opacity_key='kt_sul_f05',  flux_mode='tau_beta', beta_tau=0.1, rect_dh=True, l_fac=0.5, zeta=0.1, xi=0.5)),
        ("sul22_b01_l10 (RelEc f0.5, tau0.1, l1)",dict(opacity_key='kt_sul_f05',  flux_mode='tau_beta', beta_tau=0.1, rect_dh=True, l_fac=1.0, zeta=0.1, xi=0.5)),
        ("sul22_b001_l05(RelEc f0.5, tau0.01)",   dict(opacity_key='kt_sul_f05',  flux_mode='tau_beta', beta_tau=0.01, rect_dh=True, l_fac=0.5, zeta=0.1, xi=0.5)),
    ]:
        lv = [solve_column_Lmax_given_RM(tbl, Bd_ref, Bs - Bd_ref, RM_ref, pairs=True, Nz=48, Nint=32, **kw)[0] for Bs in Bs_abl]
        print(f"  {m_nm:38s} | {lv[0]:10.2e} {lv[1]:9.2e} {lv[2]:9.2e} {lv[3]:9.2e} {lv[4]:9.2e} | {lv[3]/lv[0]:6.2f}x")

    # Build all 12 multipolar column tables (7 linear_x + 5 Suleimanov-reconciliation variants)
    t_col = time.time()
    col_tables = {
        'fiducial_pair':   build_column_Lmax_table(tbl, pairs=True,  fX=1.0, zeta=0.2, ell=3, xi=1.0),
        'pair_free':       build_column_Lmax_table(tbl, pairs=False, fX=1.0, zeta=0.2, ell=3, xi=1.0),
        'pair_z01':        build_column_Lmax_table(tbl, pairs=True,  fX=1.0, zeta=0.1, ell=3, xi=1.0),
        'pair_f07':        build_column_Lmax_table(tbl, pairs=True,  fX=0.7, zeta=0.2, ell=3, xi=1.0),
        'pair_l2':         build_column_Lmax_table(tbl, pairs=True,  fX=1.0, zeta=0.2, ell=2, xi=1.0),
        'pair_xi05':       build_column_Lmax_table(tbl, pairs=True,  fX=1.0, zeta=0.2, ell=3, xi=0.5),
        'pair_2Msun':      build_column_Lmax_table(tbl, pairs=True,  fX=1.0, zeta=0.2, ell=3, xi=1.0, M_ns=2.0 * M_sun, R_star=1.2e6),
        'qed_tau_b01':     build_column_Lmax_table(tbl, pairs=True,  opacity_key='kt_full_f1',  flux_mode='tau_beta', beta_tau=0.1,  rect_dh=True, l_fac=1.0, zeta=0.2, ell=3, xi=1.0),
        'qed_tau_b01_s22': build_column_Lmax_table(tbl, pairs=True,  opacity_key='kt_full_f05', flux_mode='tau_beta', beta_tau=0.1,  rect_dh=True, l_fac=0.5, zeta=0.1, ell=3, xi=0.5),
        'sul22_b01_l05':   build_column_Lmax_table(tbl, pairs=True,  opacity_key='kt_sul_f05',  flux_mode='tau_beta', beta_tau=0.1,  rect_dh=True, l_fac=0.5, zeta=0.1, ell=3, xi=0.5),
        'sul22_b01_l10':   build_column_Lmax_table(tbl, pairs=True,  opacity_key='kt_sul_f05',  flux_mode='tau_beta', beta_tau=0.1,  rect_dh=True, l_fac=1.0, zeta=0.1, ell=3, xi=0.5),
        'sul22_b001_l05':  build_column_Lmax_table(tbl, pairs=True,  opacity_key='kt_sul_f05',  flux_mode='tau_beta', beta_tau=0.01, rect_dh=True, l_fac=0.5, zeta=0.1, ell=3, xi=0.5),
    }
    print(f"[Module 2] Built 12 multipolar column tables in {time.time() - t_col:.2f}s", flush=True)

    # --- 3. Module 3: Deterministic Fredholm funnel suite ---
    print("\n--- SECTION 3: DETERMINISTIC FREDHOLM FUNNEL BOUNDS, #10106 DIAGNOSIS, ALBEDO, CONE & LTT ---")
    funnel_res = compute_fredholm_pareto_bounds()
    ik = funnel_res['int_Km']
    print(f"  Analytic azimuthal kernel integrals int K_m(s) ds: m=0 -> {ik[0]:.5f} (1.0), m=1 -> {ik[1]:.5f} (-1/3=-0.33333), m=2 -> {ik[2]:.5f} (-1/15=-0.06667)")
    assert abs(ik[0] - 1.0) < 1e-3 and abs(ik[1] + 1.0 / 3.0) < 1e-3 and abs(ik[2] + 1.0 / 15.0) < 1e-3

    for bname in ('fan_newt', 'fan_gr', 'pencil2', 'pencil4'):
        r = funnel_res[bname]
        print(f"  Beam {bname:8s}: I_max={r['Imax']:.3f}, I_max/2={r['half_Imax']:.3f}, sup(a_int*PF)={r['sup_a_PF']:.4f}, a_max(H/R=80)={r['max_a_by_HR'][80.0]:.2f}")
        assert r['sup_a_PF'] <= r['half_Imax'] * 1.12

    d106 = funnel_res['diagnosis_10106']
    print(f"  #10106 H/R=40 (pencil2, xi=20, al=60) N_scat=inf : f_esc={d106['inf']['f_esc']:.4f}, a_int={d106['inf']['a_int']:.2f}, PF={d106['inf']['PF']:.4f}, a_int*PF={d106['inf']['a_int_PF']:.4f}")
    print(f"  #10106 H/R=40 (pencil2, xi=20, al=60) K_max=250  : f_esc={d106['K250']['f_esc']:.4f} ({100*(1-d106['K250']['f_esc']):.1f}% killed!), a_int={d106['K250']['a_int']:.2f}, a_esc={d106['K250']['a_esc']:.2f}, PF={d106['K250']['PF']:.4f}, a_esc*PF={d106['K250']['a_esc_PF']:.4f}")
    assert abs(d106['inf']['f_esc'] - 1.0) < 0.015 and d106['K250']['f_esc'] < 0.25 and d106['K250']['a_esc_PF'] > 3.0 * d106['inf']['a_int_PF']

    print("  Partial-albedo monotonicity at H/R=40 (pencil2, xi=20, al=60):")
    prev_apf = 1e9
    for row in d106['albedo_sweep']:
        print(f"    omega0={row['omega0']:.2f}: f_esc={row['f_esc']:.4f}, a_int={row['a_int']:5.2f}, PF={row['PF']:.4f}, a_int*PF={row['a_int_PF']:.4f} | a_esc={row['a_esc']:6.2f}, a_esc*PF={row['a_esc_PF']:.4f}")
        assert row['a_int_PF'] <= prev_apf + 1e-4
        prev_apf = row['a_int_PF']

    ltt = funnel_res['ltt_supp']
    print(f"  LTT suppression of m=0 breathing mode (H/R=40): tau=0 -> {ltt[0.0]:.3f}, tau=0.1 -> {ltt[0.1]:.3e}, tau=0.5 -> {ltt[0.5]:.3e}, tau=1.0 -> {ltt[1.0]:.3e}")
    assert ltt[0.1] < 0.40 and ltt[0.5] < 0.03 and ltt[1.0] < 2e-3

    vp = funnel_res['view_probs']
    print(f"  Isotropic viewing prob at H/R=40 (pencil2): (xi=20,al=60) P(a>=10,PF>=10%)={vp['xi20_al60']['P_a10_PF10']:.2e} | (xi=90,al=90) P(a>=10,PF>=10%)={vp['xi90_al90']['P_a10_PF10']:.2e}")
    assert vp['xi20_al60']['P_a10_PF10'] == 0.0 and vp['xi90_al90']['P_a10_PF10'] < 1e-3

    cr = funnel_res['cone_res']
    print(f"  Conical funnel (H/R=40, tan_tf=0.20): f_esc={cr['f_esc']:.4f}, a(axis)={cr['a_axis']:.2f}, max(a*PF) pencil2={cr['max_aPF_p2']:.3f}, fan2={cr['max_aPF_f2']:.3f}")
    assert abs(cr['f_esc'] - 1.0) < 0.03 and cr['max_aPF_p2'] <= 1.55 and cr['max_aPF_f2'] <= 0.85

    print("  Cylinder Fredholm O(dz^2) convergence (H/R=40, pencil2, xi=20, al=60, th=0.96/H):")
    for dz_t, nz_c, fe_c, a_c, pf_c, ap_c in funnel_res['cyl_conv']:
        print(f"    dz={dz_t:4.2f} (N={nz_c:3d}): f_esc={fe_c:.5f}, a_int={a_c:.3f}, PF={pf_c:.4f}, a*PF={ap_c:.4f}")
    assert abs(funnel_res['cyl_conv'][-1][2] - 1.0) < 0.005

    # --- 4. Module 4 benchmark: Chashkina+19 supercritical R_M ---
    print("\n--- SECTION 4: CHASHKINA+19 SUPERCRITICAL DISK BENCHMARK ---")
    Rg14 = G * (1.4 * M_sun) / c**2
    Mdot_Ch14 = 4.0 * np.pi * G * (1.4 * M_sun) / (c * KAPPA_T_SOLAR)
    for mu30, md0, ref_r, lbl in [(1.0, 200.0, 170.0, "Eq.29 RPD plateau"), (1.0, 3000.0, 109.4, "Table 1 advective"), (10.0, 5000.0, 351.8, "High-B advective")]:
        Bd_t = 2.0 * mu30 * 1e30 / (1e6**3)
        RM_t, *_ = chashkina_disk_vec(np.array([Bd_t]), np.array([md0 * Mdot_Ch14]), 100.0)
        r_in_Rg = RM_t[0] / Rg14
        print(f"  {lbl:20s} (mu30={mu30:4.1f}, mdot={md0:5.0f}): r_in={r_in_Rg:6.2f} Rg (ref {ref_r:6.2f} Rg, rel diff {abs(r_in_Rg-ref_r)/ref_r:.3%})")
        assert abs(r_in_Rg - ref_r) / ref_r < 0.07

    # --- 5. Module 5: Full 12-ULXP x 16-scenario + M82 Pdot_orb analysis ---
    print("\n--- SECTION 5: JOINT 12-ULXP x 16-SCENARIO (11 LINEAR_X + 5 SULEIMANOV+22 RECONCILIATION) MATRIX ---")
    C_p2 = max(1.50, funnel_res['pencil2']['sup_a_PF']); aHR_p2 = funnel_res['pencil2']['max_a_by_HR']
    C_p4 = max(2.50, funnel_res['pencil4']['sup_a_PF']); aHR_p4 = funnel_res['pencil4']['max_a_by_HR']
    C_fg = max(1.06, funnel_res['fan_gr']['sup_a_PF']);  aHR_fg = funnel_res['fan_gr']['max_a_by_HR']

    scenarios = [
        ('fiducial_pair',      'fiducial_pair',   C_p2, aHR_p2, 'chashkina', True,  1.4 * M_sun, 1.0e6),
        ('pair_free_baseline', 'pair_free',       C_p2, aHR_p2, 'chashkina', True,  1.4 * M_sun, 1.0e6),
        ('pair_fan_gr',        'fiducial_pair',   C_fg, aHR_fg, 'chashkina', True,  1.4 * M_sun, 1.0e6),
        ('pair_pencil4',       'fiducial_pair',   C_p4, aHR_p4, 'chashkina', True,  1.4 * M_sun, 1.0e6),
        ('pair_z01',           'pair_z01',        C_p2, aHR_p2, 'chashkina', True,  1.4 * M_sun, 1.0e6),
        ('pair_f07',           'pair_f07',        C_p2, aHR_p2, 'chashkina', True,  1.4 * M_sun, 1.0e6),
        ('pair_l2',            'pair_l2',         C_p2, aHR_p2, 'chashkina', True,  1.4 * M_sun, 1.0e6),
        ('pair_xi05',          'pair_xi05',       C_p2, aHR_p2, 'chashkina', True,  1.4 * M_sun, 1.0e6),
        ('pair_thin_ss73',     'fiducial_pair',   C_p2, aHR_p2, 'thin_ss73', True,  1.4 * M_sun, 1.0e6),
        ('pair_no_propeller',  'fiducial_pair',   C_p2, aHR_p2, 'chashkina', False, 1.4 * M_sun, 1.0e6),
        ('pair_2Msun',         'pair_2Msun',      C_p2, aHR_p2, 'chashkina', True,  2.0 * M_sun, 1.2e6),
        ('qed_tau_b01',        'qed_tau_b01',     C_p2, aHR_p2, 'chashkina', True,  1.4 * M_sun, 1.0e6),
        ('qed_tau_b01_s22',    'qed_tau_b01_s22', C_p2, aHR_p2, 'chashkina', True,  1.4 * M_sun, 1.0e6),
        ('sul22_b01_l05',      'sul22_b01_l05',   C_p2, aHR_p2, 'chashkina', True,  1.4 * M_sun, 1.0e6),
        ('sul22_b01_l10',      'sul22_b01_l10',   C_p2, aHR_p2, 'chashkina', True,  1.4 * M_sun, 1.0e6),
        ('sul22_b001_l05',     'sul22_b001_l05',  C_p2, aHR_p2, 'chashkina', True,  1.4 * M_sun, 1.0e6),
    ]

    all_out = {sn: {src['name']: analyze_source_vec(src, col_tables[ck], Cb, aHR, dm, up, Mn, Rs)
                    for src in ULXP_CATALOG}
               for sn, ck, Cb, aHR, dm, up, Mn, Rs in scenarios}

    L_Edd_NS = 4.0 * np.pi * G * (1.4 * M_sun) * c / KAPPA_T_SOLAR
    Mdot_Edd_acc = L_Edd_NS * 1e6 / (G * 1.4 * M_sun)
    m82_src = [s for s in ULXP_CATALOG if s['name'] == 'M82 X-2'][0]
    m82_porb_ch = analyze_source_vec(m82_src, col_tables['fiducial_pair'], C_p2, aHR_p2, 'chashkina', True, Mdot0_min=100.0 * Mdot_Edd_acc)
    m82_porb_ss = analyze_source_vec(m82_src, col_tables['fiducial_pair'], C_p2, aHR_p2, 'thin_ss73', True, Mdot0_min=100.0 * Mdot_Edd_acc)

    print("\n  TABLE A: FIDUCIAL LINEAR-X + QED PAIR-LOADED (pencil2 C=1.50) ACROSS 12 ULXPs (13 ENTRIES)")
    print(f"  {'Source':26s} | {'a_abs':5s} | {'a_trq':5s} | {'a_PF':4s} | {'a_FULL':7s} | {'Bd_FULL (1e13 G)':16s} | {'D_lo(F/FF/T)':14s} | {'D_pk(F/FF)':10s} | {'Bs_lo/pk(e13)':14s} | {'a_pk(1e15,F/FF)':15s}")
    print("  " + "-" * 138)
    for src in ULXP_CATALOG:
        nm = src['name']
        rp = all_out['fiducial_pair'][nm]
        mF = rp['modes']['FULL']; mFF = rp['modes']['FREE_FUNNEL']; mT = rp['modes']['TORQUE_ONLY']
        aa = f"{rp['a_max_torque_abs']:5.1f}" if rp['a_max_torque_abs'] < 999.0 else "  INF"
        at = f"{rp['a_max_torque']:5.1f}" if rp['a_max_torque'] < 99.5 else " >100"
        ap = f"{rp['a_max_PF']:4.1f}"
        af = f"{mF['a_min']:3.1f}-{mF['a_max']:3.1f}"
        bd = f"{mF['Bd_min']/1e13:6.3f}-{mF['Bd_max']/1e13:6.2f}"
        dlo = f"{mF['D_dip_lo']:4.2f}/{mFF['D_dip_lo']:4.2f}/{mT['D_dip_lo']:4.2f}"
        dpk = f"{mF['D_dip_pk']:4.2f}/{mFF['D_dip_pk']:4.2f}"
        bs = f"{mF['min_Bsurf_lo']/1e13:5.2f}/{mF['min_Bsurf_pk']/1e13:6.2f}"
        apkF = mF['a_min_pk_Bcap'][1e15]; apkFF = mFF['a_min_pk_Bcap'][1e15]
        sF = f"{apkF:5.2f}" if np.isfinite(apkF) else "  INF"
        sFF = f"{apkFF:5.2f}" if np.isfinite(apkFF) else "  INF"
        print(f"  {nm:26s} | {aa} | {at} | {ap} | {af:7s} | {bd:16s} | {dlo:14s} | {dpk:10s} | {bs:14s} | {sF}/{sFF}")

    print("\n  TABLE B: 16-SCENARIO SENSITIVITY MATRIX (11 LINEAR_X + 5 SULEIMANOV+22 RECONCILIATION VARIANTS)")
    sw3_Bs_lin = []; sw3_Bs_all = []
    for sname, *_ in scenarios:
        n59 = all_out[sname]["NGC 5907 ULX-1"]['modes']
        n77 = all_out[sname]["NGC 7793 P13"]['modes']
        sw3 = all_out[sname]["Swift J0243.6+6124 (DR3)"]['modes']
        smc = all_out[sname]["SMC X-3"]['modes']
        sw3_Bs_all.append((sname, sw3['FULL']['min_Bsurf_pk']))
        if not (sname.startswith('qed_tau') or sname.startswith('sul22')):
            sw3_Bs_lin.append((sname, sw3['FULL']['min_Bsurf_pk']))
        a15F = n59['FULL']['a_min_pk_Bcap'][1e15]; a15FF = n59['FREE_FUNNEL']['a_min_pk_Bcap'][1e15]
        a20FF = n59['FREE_FUNNEL']['a_min_pk_Bcap'][2e15]
        s15F = f"{a15F:4.2f}" if np.isfinite(a15F) else " INF"
        s15FF = f"{a15FF:4.2f}" if np.isfinite(a15FF) else " INF"
        s20FF = f"{a20FF:4.2f}" if np.isfinite(a20FF) else " INF"
        bsFF = n59['FREE_FUNNEL']['min_Bsurf_pk']
        sBs = f"{bsFF/1e14:5.2f}e14" if bsFF < 1e20 else "    INF "
        print(f"  {sname:19s} | N5907 D_lo={n59['FULL']['D_dip_lo']:4.2f}/{n59['FREE_FUNNEL']['D_dip_lo']:4.2f} D_pk={n59['FULL']['D_dip_pk']:5.2f}/{n59['FREE_FUNNEL']['D_dip_pk']:4.2f} "
              f"aF<={n59['FULL']['a_max']:4.1f} a15pk={s15F}/{s15FF} a20pkFF={s20FF} BsFF={sBs} "
              f"| P13 D_pk={n77['FULL']['D_dip_pk']:4.2f}/{n77['FREE_FUNNEL']['D_dip_pk']:4.2f} "
              f"| J0243 D_pk={sw3['FULL']['D_dip_pk']:4.2f} Bs_pk={sw3['FULL']['min_Bsurf_pk']/1e13:4.2f}e13 "
              f"| SMCX3 D_pk={smc['FULL']['D_dip_pk']:4.2f}")

    sw_min_s, sw_min_v = min(sw3_Bs_all, key=lambda x: x[1])
    sw_max_s, sw_max_v = max(sw3_Bs_all, key=lambda x: x[1])
    print(f"\n  Swift J0243.6+6124 (DR3) lower-bound sensitivity range (consistency check vs Kong+22 CRSF >= 1.60e13 G):")
    print(f"    Full 16-scenario range: {sw_min_v:.2e} G ({sw_min_s}) to {sw_max_v:.2e} G ({sw_max_s}) "
          f"[all pair-loaded: {sw_min_v:.2e} to {max(v for s, v in sw3_Bs_all if s != 'pair_free_baseline'):.2e} G]")

    print(f"\n  M82 X-2 orbital decay test (Mdot_0 >= 100 Mdot_Edd,acc = {100*Mdot_Edd_acc:.2e} g/s):")
    print(f"    Chashkina+19 FULL/FREE/TORQUE feasible: {[m82_porb_ch['modes'][m]['feasible_any'] for m in ('FULL','FREE_FUNNEL','TORQUE_ONLY')]}")
    print(f"    Thin/SS73    FULL/FREE/TORQUE feasible: {[m82_porb_ss['modes'][m]['feasible_any'] for m in ('FULL','FREE_FUNNEL','TORQUE_ONLY')]}")

    # Direct un-interpolated high-resolution (Nz=80, Nint=48) boundary verifications
    print("\n  DIRECT HIGH-RES (Nz=80, Nint=48) UN-INTERPOLATED BOUNDARY VERIFICATION:")
    for nm, sc_name, mode_name, kw_dir in [
        ("NGC 5907 ULX-1", "fiducial_pair", "FULL",        dict(pairs=True)),
        ("NGC 5907 ULX-1", "fiducial_pair", "FREE_FUNNEL", dict(pairs=True)),
        ("NGC 5907 ULX-1", "qed_tau_b01",   "FREE_FUNNEL", dict(pairs=True, opacity_key='kt_full_f1', flux_mode='tau_beta', beta_tau=0.1, rect_dh=True, l_fac=1.0, zeta=0.2, xi=1.0)),
        ("NGC 5907 ULX-1", "sul22_b001_l05","FREE_FUNNEL", dict(pairs=True, opacity_key='kt_sul_f05', flux_mode='tau_beta', beta_tau=0.01, rect_dh=True, l_fac=0.5, zeta=0.1, xi=0.5)),
        ("NGC 7793 P13",   "fiducial_pair", "FULL",        dict(pairs=True)),
        ("Swift J0243.6+6124 (DR3)", "fiducial_pair", "FULL", dict(pairs=True)),
    ]:
        src = [s for s in ULXP_CATALOG if s['name'] == nm][0]
        md = all_out[sc_name][nm]['modes'][mode_name]
        Bd_b, a_b, RM_b = md['best_pk_pt']
        L_dir, *_ = solve_column_Lmax_given_RM(tbl, Bd_b, 0.0, RM_b, Nz=80, Nint=48, **kw_dir)
        D_dir = (src['L_range'][1] / a_b) / L_dir
        print(f"    {nm:26s} [{sc_name:14s}, {mode_name:11s}] Bd={Bd_b:.2e}, a={a_b:.2f}, RM={RM_b/1e6:.1f} R*: "
              f"D_pk(tbl)={md['D_dip_pk']:.3f} vs D_pk(dir 80x48)={D_dir:.3f} (rel diff {abs(D_dir-md['D_dip_pk'])/D_dir:.2%})")
        assert abs(D_dir - md['D_dip_pk']) / D_dir < 0.12
    sw_md = all_out['fiducial_pair']["Swift J0243.6+6124 (DR3)"]['modes']['FULL']
    Bd_sw, a_sw, RM_sw = sw_md['best_pk_pt']
    L_req_sw = 2.5e39 / a_sw
    R_sw_dir = brentq(lambda R: solve_column_Lmax_given_RM(tbl, Bd_sw, (R - 1.0) * Bd_sw, RM_sw, pairs=True, Nz=80, Nint=48)[0] - L_req_sw, 1.0, 5.0, xtol=1e-2)
    print(f"    Swift J0243 (DR3) direct 80x48 fiducial lower bound B_surf,min = {R_sw_dir*Bd_sw:.2e} G (R_mult={R_sw_dir:.2f}; consistency check vs Kong+22 CRSF >= 1.60e+13 G)")
    assert 0.05e13 <= sw_min_v <= 0.10e13 and 1.4e13 <= sw_max_v <= 1.7e13 and R_sw_dir * Bd_sw <= 1.7e13

    # Core scientific assertions across all 16 scenarios:
    # (1) All 11 linear_x scenarios exclude pure dipoles at peak for NGC 5907 ULX-1 in BOTH FULL and FREE_FUNNEL.
    # (2) All 15/15 pair-loaded scenarios (including ALL 5 Suleimanov+22 tau_beta variants!) exclude unbeamed peak emission
    #     in NGC 5907 ULX-1 (requiring a_beam >= 2.63 in SS73, >= 3.31 in Chashkina linear_x, and >= 4.79 in all tau_beta variants!).
    # (3) Under sul22_b001_l05 (beta=0.01), pure dipoles become viable in FREE_FUNNEL (D_pk < 1) with a_beam >= 4.79,
    #     proving pure-dipole exclusion is conditional on beta >= 0.1 while the beaming floor is universal across all 15 pair-loaded models.
    for sn, *_ in scenarios:
        n59 = all_out[sn]["NGC 5907 ULX-1"]['modes']
        assert n59['FULL']['D_dip_pk'] > 1.0, f"N5907 FULL peak failed in {sn}"
        if sn != 'sul22_b001_l05':
            assert n59['FREE_FUNNEL']['D_dip_pk'] > 1.0, f"N5907 FREE_FUNNEL peak failed in {sn}"
        else:
            assert n59['FREE_FUNNEL']['D_dip_pk'] < 0.60, f"N5907 sul22_b001_l05 should allow pure dipole in FREE_FUNNEL"
        if sn != 'pair_free_baseline':
            assert n59['FREE_FUNNEL']['a_min_pk_Bcap'][1e15] >= 2.5, f"N5907 pair beaming floor failed in {sn}"
    assert all_out['fiducial_pair']["NGC 7793 P13"]['modes']['FULL']['D_dip_pk'] > 1.2
    assert all_out['sul22_b01_l10']["NGC 7793 P13"]['modes']['FULL']['D_dip_pk'] < 0.5
    assert not m82_porb_ch['modes']['TORQUE_ONLY']['feasible_any']
    assert m82_porb_ss['modes']['FULL']['feasible_any']

    print("\nALL BENCHMARKS, RECONCILIATION ABLATIONS, CONVERGENCE CHECKS, AND SCIENTIFIC ASSERTIONS PASSED (EXIT 0).")
    print(f"Total runtime: {time.time() - T_start:.2f}s")

if __name__ == '__main__':
    main()
