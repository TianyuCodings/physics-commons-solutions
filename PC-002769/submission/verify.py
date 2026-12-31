#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-002769 (PC-2769):
"A common physical explanation for large-angle CMB temperature anomalies"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (zero network calls).
Local data:   published_masks.npz (SHA-256 verified, co-located with this script),
              containing the exact published Planck 2018 PR3 common temperature mask
              (downgraded per Planck 2018 VII / Herold et al. 2026 to Nside=128 and 16),
              the published Nofi/Herold et al. (2026) 1% ELC mask (Nside=128 and 16),
              and the Nside=16 northern ecliptic hemisphere mask.

Reproduces every analytical identity, bound, Boltzmann (T, E) transfer curve,
compact topology covariance E1-E6 (l<=15 for all 13 configs + l<=24 odd-parity decay
check for E5/E6 generic), polarization KL cross-test, and full-resolution
(Nside=128, lmax=256, 60' FWHM) published-mask CMB-only Monte Carlo table across all
20 physical models (including all 11 valid topologies with Haar-random SO(3) orientations
plus explicit fixed-orientation sensitivity tests) reported in SOLUTION.md.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import base64
import hashlib
import json
import math
import multiprocessing as mp
import time
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.fft import irfft as _sp_irfft, rfft as _sp_rfft
from scipy.integrate import cumulative_trapezoid, solve_ivp
from scipy.linalg import expm
from scipy.optimize import brentq, minimize
from scipy.sparse import csr_matrix
from scipy.special import eval_legendre, gammaln, roots_legendre, sph_harm_y, spherical_jn
from scipy.stats import spearmanr

# =============================================================================
# 0. Embedded Official Planck 2018 PLA Spectra & Co-Located Published Masks
#    Spectra sources:
#      COM_PowerSpect_CMB-base-plikHM-TTTEEE-lowl-lowE-lensing-minimum-theory_R3.01.txt
#      COM_PowerSpect_CMB-TT-full_R3.01.txt
#      COM_PowerSpect_CMB-EE-full_R3.01.txt
#      COM_PowerSpect_CMB-TE-full_R3.01.txt
#    Masks source (packed in published_masks.npz):
#      COM_Mask_CMB-common-Mask-Int_2048_R3.00.fits (NASA/IPAC IRSA PR3)
#      LauraHerold/CMBanom/data/masks/{1percent_mask,com_mask_cutoff_0.9_nside_128,
#        1percent_mask_cutoff_0.9_nside_16,com_mask_cutoff_0.9_nside_16,
#        mask_south_ecl_nside_16}.fits (verified pixel-for-pixel vs PR3 & ELC_Paper1)
# =============================================================================
PLANCK_PLA_SHA256 = "dd702a00f044abeb5b7a180f7d656cf00742ef801e899f4281db62000c1f8bfa"
PUBLISHED_MASKS_SHA256 = "2cf0fa7950bded12ac828310ffea1da0dbad92719358c402994c9bbd7a676f0c"

PLANCK_PLA_B64 = (
    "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"
    "9QgdrpMiZtrrh/7553/+H2og+Yo="
)


def load_embedded_planck():
    raw = zlib.decompress(base64.b64decode(PLANCK_PLA_B64))
    got_sha = hashlib.sha256(raw).hexdigest()
    assert got_sha == PLANCK_PLA_SHA256, f"PLA SHA-256 mismatch: {got_sha}"
    d = json.loads(raw.decode("ascii"))
    return (
        np.array(d["th_TT"], dtype=np.float64),
        np.array(d["th_TE"], dtype=np.float64),
        np.array(d["th_EE"], dtype=np.float64),
        np.array(d["obs_TT"], dtype=np.float64),
        np.array(d["obs_EE"], dtype=np.float64),
        np.array(d["obs_TE"], dtype=np.float64),
    )


def load_published_masks():
    mask_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "published_masks.npz")
    assert os.path.exists(mask_path), f"Missing published_masks.npz at {mask_path}"
    with open(mask_path, "rb") as f:
        got_sha = hashlib.sha256(f.read()).hexdigest()
    assert got_sha == PUBLISHED_MASKS_SHA256, f"Masks SHA-256 mismatch: {got_sha}"
    with np.load(mask_path) as d:
        return (
            np.unpackbits(d["mask_1pct_128"])[:12 * 128 * 128].astype(bool),
            np.unpackbits(d["mask_com_128"])[:12 * 128 * 128].astype(bool),
            np.unpackbits(d["mask_1pct_16"])[:12 * 16 * 16].astype(bool),
            np.unpackbits(d["mask_com_16"])[:12 * 16 * 16].astype(bool),
            np.unpackbits(d["mask_north_ecl_16"])[:12 * 16 * 16].astype(bool),
        )


def get_mp_context():
    try:
        return mp.get_context("fork")
    except ValueError:
        return mp.get_context()


def effective_cpu_count():
    n_sys = os.cpu_count() or 8
    try:
        with open("/sys/fs/cgroup/cpu.max", "r", encoding="ascii") as f:
            parts = f.read().strip().split()
        if parts[0] != "max":
            n_cg = max(1, int(round(int(parts[0]) / int(parts[1]))))
            n_sys = min(n_sys, n_cg)
    except OSError:
        pass
    return min(12, max(1, n_sys))


# =============================================================================
# 1. Coupled Linear Einstein-Boltzmann (T, E) Transfer Functions
# =============================================================================
def _boltz_k_chunk(args):
    k_sub, x_init, x_star, x_los, a_grid, eta_grid, params = args
    H0_Mpc, Or, Om, OL, Ob, Oc, Ogam, Onu, a_star, phi0, psi0, eta0_init = params

    def rhs_pre(x, yv, k):
        phi, dc, tc, db, dg, tg, dnu, tnu, snu, f3nu = yv
        a = math.exp(x)
        Hc = a * H0_Mpc * math.sqrt(Or / a**4 + Om / a**3 + OL)
        Rb = 0.75 * (Ob / Ogam) * a
        psi = phi - (6.0 * H0_Mpc**2 * Onu / (a**2 * k**2)) * snu
        rhs_rho = -1.5 * H0_Mpc**2 * (Oc / a * dc + Ob / a * db + Ogam / a**2 * dg + Onu / a**2 * dnu)
        dphi_dx = (rhs_rho - k**2 * phi) / (3.0 * Hc**2) - psi
        eta_a = float(np.interp(a, a_grid, eta_grid))
        return [
            dphi_dx,
            -tc / Hc + 3.0 * dphi_dx,
            -tc + (k**2 / Hc) * psi,
            -tg / Hc + 3.0 * dphi_dx,
            -(4.0 / 3.0) * tg / Hc + 4.0 * dphi_dx,
            -(Rb / (1.0 + Rb)) * tg + (k**2 / Hc) * (dg / (4.0 * (1.0 + Rb)) + psi),
            -(4.0 / 3.0) * tnu / Hc + 4.0 * dphi_dx,
            (k**2 / Hc) * (0.25 * dnu - snu + psi),
            (4.0 / 15.0) * tnu / Hc - (3.0 / 10.0) * (k / Hc) * f3nu,
            (k / Hc) * (12.0 / 7.0 * snu) - (4.0 / (Hc * eta_a)) * f3nu,
        ]

    def rhs_post(x, yv, k):
        phi, dm, tm, dr, tr, sr = yv
        a = math.exp(x)
        Hc = a * H0_Mpc * math.sqrt(Or / a**4 + Om / a**3 + OL)
        psi = phi - (6.0 * H0_Mpc**2 * Or / (a**2 * k**2)) * sr
        rhs_rho = -1.5 * H0_Mpc**2 * (Om / a * dm + Or / a**2 * dr)
        dphi_dx = (rhs_rho - k**2 * phi) / (3.0 * Hc**2) - psi
        eta_a = float(np.interp(a, a_grid, eta_grid))
        return [
            dphi_dx,
            -tm / Hc + 3.0 * dphi_dx,
            -tm + (k**2 / Hc) * psi,
            -(4.0 / 3.0) * tr / Hc + 4.0 * dphi_dx,
            (k**2 / Hc) * (0.25 * dr - sr + psi),
            (4.0 / 15.0) * tr / Hc - (3.0 / (Hc * eta_a)) * sr,
        ]

    n_sub = len(k_sub)
    n_los = len(x_los)
    a_los = np.exp(x_los)
    SW = np.zeros(n_sub)
    Dop = np.zeros(n_sub)
    dPhiPsi = np.zeros((n_sub, n_los))
    v_b = np.zeros((n_sub, n_los))

    for i, k in enumerate(k_sub):
        ke = k * eta0_init
        y0 = [
            phi0, -1.5 * psi0, 0.5 * k**2 * eta0_init * psi0, -1.5 * psi0,
            -2.0 * psi0, 0.5 * k**2 * eta0_init * psi0, -2.0 * psi0,
            0.5 * k**2 * eta0_init * psi0, (1.0 / 15.0) * (ke**2) * psi0, 0.0,
        ]
        sol1 = solve_ivp(rhs_pre, (x_init, x_star), y0, args=(k,), rtol=1e-6, atol=1e-9)
        phi_s, dc_s, tc_s, db_s, dg_s, tg_s, dnu_s, tnu_s, snu_s, _ = sol1.y[:, -1]
        psi_s = phi_s - (6.0 * H0_Mpc**2 * Onu / (a_star**2 * k**2)) * snu_s
        SW[i] = 0.25 * dg_s + psi_s
        Dop[i] = tg_s / k
        y1 = [
            phi_s, (Oc * dc_s + Ob * db_s) / Om, (Oc * tc_s + Ob * tg_s) / Om,
            (Ogam * dg_s + Onu * dnu_s) / Or, (Ogam * tg_s + Onu * tnu_s) / Or,
            (Onu / Or) * snu_s,
        ]
        sol2 = solve_ivp(rhs_post, (x_star, -1e-4), y1, args=(k,), t_eval=x_los, rtol=1e-6, atol=1e-9)
        phi_arr = sol2.y[0]
        sr_arr = sol2.y[5]
        psi_arr = phi_arr - (6.0 * H0_Mpc**2 * Or / (a_los**2 * k**2)) * sr_arr
        dPhiPsi[i] = np.gradient(phi_arr + psi_arr, x_los)
        v_b[i] = sol2.y[2] / k
    return SW, Dop, dPhiPsi, v_b


def build_transfer_functions(lmax=24, n_k=220, k_max=0.018, n_workers=8):
    # Planck 2018 VI base-LCDM cosmological parameters
    h = 0.6736
    H0_Mpc = (100.0 * h) / 299792.458
    Obh2, Och2 = 0.02237, 0.1200
    Om = (Obh2 + Och2) / h**2
    Ob, Oc = Obh2 / h**2, Och2 / h**2
    T_CMB = 2.7255e6
    Ogam = 2.4728e-5 / h**2
    Onu = Ogam * 3.046 * (7.0 / 8.0) * (4.0 / 11.0)**(4.0 / 3.0)
    Or = Ogam + Onu
    OL = 1.0 - Om - Or
    As, ns, k_pivot = 2.100e-9, 0.9649, 0.05
    tau_reio, z_reio, dz_reio, z_star = 0.0544, 7.67, 0.5, 1089.9
    a_star = 1.0 / (1.0 + z_star)

    a_grid = np.geomspace(1e-7, 1.0, 5000)
    H_grid = H0_Mpc * np.sqrt(Or / a_grid**4 + Om / a_grid**3 + OL)
    eta_grid = np.concatenate([[0.0], cumulative_trapezoid(1.0 / (a_grid**2 * H_grid), a_grid)]) + a_grid[0] / (H0_Mpc * np.sqrt(Or))
    eta_0 = eta_grid[-1]
    eta_star = float(np.interp(a_star, a_grid, eta_grid))
    chi_LSS = eta_0 - eta_star
    chi_reio = eta_0 - float(np.interp(1.0 / (1.0 + z_reio), a_grid, eta_grid))

    k_vals = np.geomspace(1e-5, k_max, n_k)
    x_init, x_star = math.log(1e-6), math.log(a_star)
    n_los = 350
    x_los = np.linspace(x_star, -1e-4, n_los)
    a_los = np.exp(x_los)
    z_los = 1.0 / a_los - 1.0
    eta_los = np.interp(a_los, a_grid, eta_grid)
    chi_los = eta_0 - eta_los

    y = (1.0 + z_los)**1.5
    y_re = (1.0 + z_reio)**1.5
    dy = 1.5 * math.sqrt(1.0 + z_reio) * dz_reio
    xe = 0.5 * (1.0 + np.tanh((y_re - y) / dy))
    raw = (1.0 + z_los)**2 * xe
    dtau = raw * (tau_reio / np.trapezoid(raw, eta_los))
    tau_los = np.trapezoid(dtau, eta_los) - np.concatenate([[0.0], cumulative_trapezoid(dtau, eta_los)])
    g_reio_los = dtau * np.exp(-tau_los)

    f_nu = Onu / Or
    psi0 = 1.0 / (1.5 + 0.4 * f_nu)
    phi0 = (1.0 + 0.4 * f_nu) * psi0
    eta0_init = math.exp(x_init) / (H0_Mpc * math.sqrt(Or))
    params = (H0_Mpc, Or, Om, OL, Ob, Oc, Ogam, Onu, a_star, phi0, psi0, eta0_init)

    chunks = np.array_split(k_vals, n_workers)
    tasks = [(kc, x_init, x_star, x_los, a_grid, eta_grid, params) for kc in chunks]
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=get_mp_context()) as ex:
        outs = list(ex.map(_boltz_k_chunk, tasks))
    SW = np.concatenate([o[0] for o in outs])
    Dop = np.concatenate([o[1] for o in outs])
    dPhiPsi_dx = np.vstack([o[2] for o in outs])
    v_b_los = np.vstack([o[3] for o in outs])

    idx_reio = np.where(g_reio_los > 1e-5 * np.max(g_reio_los))[0]
    eta_r = eta_los[idx_reio]
    chi_r = chi_los[idx_reio]
    g_r = g_reio_los[idx_reio]
    Theta0_r = np.zeros((n_k, len(idx_reio)))
    Theta2_r = np.zeros((n_k, len(idx_reio)))
    for j, ir in enumerate(idx_reio):
        kd = k_vals * (eta_los[ir] - eta_star)
        deta_sub = eta_los[ir] - eta_los[:ir + 1]
        isw0 = np.trapezoid(dPhiPsi_dx[:, :ir + 1] * spherical_jn(0, np.outer(k_vals, deta_sub)), x_los[:ir + 1], axis=1)
        isw2 = np.trapezoid(dPhiPsi_dx[:, :ir + 1] * spherical_jn(2, np.outer(k_vals, deta_sub)), x_los[:ir + 1], axis=1)
        Theta0_r[:, j] = SW * spherical_jn(0, kd) + Dop * spherical_jn(0, kd, derivative=True) + isw0
        Theta2_r[:, j] = SW * spherical_jn(2, kd) + Dop * spherical_jn(2, kd, derivative=True) + isw2

    ells = np.arange(2, lmax + 1)
    Delta_T = np.zeros((len(ells), n_k))
    Delta_E = np.zeros((len(ells), n_k))
    e_mtau = math.exp(-tau_reio)
    vis_trans = np.exp(-tau_los)
    for idx, l in enumerate(ells):
        xL = k_vals * chi_LSS
        jl = spherical_jn(l, xL)
        jlp = spherical_jn(l, xL, derivative=True)
        isw_term = np.trapezoid(dPhiPsi_dx * vis_trans[None, :] * spherical_jn(l, np.outer(k_vals, chi_los)), x_los, axis=1)
        jl_r = spherical_jn(l, np.outer(k_vals, chi_r))
        jlp_r = spherical_jn(l, np.outer(k_vals, chi_r), derivative=True)
        reio_T = np.trapezoid(g_r[None, :] * (Theta0_r * jl_r + v_b_los[:, idx_reio] * jlp_r), eta_r, axis=1)
        Delta_T[idx] = (e_mtau * (SW * jl + Dop * jlp) * np.exp(-0.5 * (k_vals * 12.0)**2) + isw_term + reio_T) * T_CMB
        pref_l = math.sqrt((l + 2) * (l + 1) * l * (l - 1))
        E_reio = pref_l * 0.75 * np.trapezoid(g_r[None, :] * Theta2_r * jl_r / (np.outer(k_vals, chi_r)**2), eta_r, axis=1)
        E_rec = pref_l * 0.75 * e_mtau * (0.31 * 14.0 * k_vals * Dop) * jl / (xL**2) * np.exp(-0.5 * (k_vals * 12.0)**2)
        Delta_E[idx] = (E_reio + E_rec) * T_CMB

    Pk = As * (k_vals / k_pivot)**(ns - 1.0)
    return k_vals, Pk, ells, Delta_T, Delta_E, chi_LSS, chi_reio


# =============================================================================
# 2. Exact Mathematical Primitives (I_{ll'}, Majorana S_QO, Shape-KL, Wigner-D)
# =============================================================================
def compute_I_matrix(lmax, mu=0.5):
    x, w = roots_legendre(lmax + 5)
    t = 0.5 * (mu + 1.0) * x + 0.5 * (mu - 1.0)
    wt = 0.5 * (mu + 1.0) * w
    el = np.arange(2, lmax + 1)
    P = np.array([eval_legendre(l, t) for l in el])
    return np.outer((2 * el + 1) / (4.0 * np.pi), (2 * el + 1) / (4.0 * np.pi)) * ((P * wt) @ P.T)


def pmax_from_kl(q, dkl):
    if dkl <= 1e-12:
        return q
    f = lambda p: p * math.log(p / q) + (1.0 - p) * math.log((1.0 - p) / (1.0 - q)) - dkl
    if f(1.0 - 1e-12) <= 0.0:
        return 1.0
    return float(brentq(f, q, 1.0 - 1e-12, xtol=1e-12))


def shape_kl_23(G):
    G22, G33, G23 = G[:5, :5], G[5:, 5:], G[:5, 5:]
    c2 = np.trace(G22) / 5.0
    c3 = np.trace(G33) / 7.0
    H22, H33, H23 = G22 / c2, G33 / c3, G23 / math.sqrt(c2 * c3)
    H = np.block([[H22, H23], [H23.T, H33]])
    H = 0.5 * (H + H.T)
    D2 = -0.5 * float(np.linalg.slogdet(H22)[1])
    D3 = -0.5 * float(np.linalg.slogdet(H33)[1])
    Dt = -0.5 * float(np.linalg.slogdet(H)[1])
    return Dt, D2, D3, max(0.0, Dt - D2 - D3)


def kl_div_gauss(C_p, C_q):
    eq, Vq = np.linalg.eigh(C_q)
    isq = Vq @ np.diag(1.0 / np.sqrt(eq)) @ Vq.T
    M = isq @ C_p @ isq
    M = 0.5 * (M + M.T)
    lam = np.maximum(np.linalg.eigvalsh(M), 1e-15)
    return float(0.5 * np.sum(lam - 1.0 - np.log(lam)))


def build_c2r_block(l):
    U_l = np.zeros((2 * l + 1, 2 * l + 1), dtype=np.complex128)
    U_l[l, l] = 1.0
    for m in range(1, l + 1):
        ip, im = l + m, l - m
        U_l[ip, ip] = 1.0 / math.sqrt(2.0)
        U_l[ip, im] = ((-1.0)**m) / math.sqrt(2.0)
        U_l[im, ip] = -1j / math.sqrt(2.0)
        U_l[im, im] = 1j * ((-1.0)**m) / math.sqrt(2.0)
    return U_l


def build_real_wigner_block_diag(lmax, alpha, beta, gamma, U_blocks):
    """Exact real-SH block-diagonal active SO(3) rotation R(alpha, beta, gamma) for l=2..lmax."""
    N_lm = (lmax + 1)**2 - 4
    R = np.zeros((N_lm, N_lm), dtype=np.float64)
    pos = 0
    for l in range(2, lmax + 1):
        dim = 2 * l + 1
        m = np.arange(-l, l + 1, dtype=np.float64)
        off = 0.5 * np.sqrt((l - m[:-1]) * (l + m[:-1] + 1.0))
        Jy = np.zeros((dim, dim), dtype=np.complex128)
        Jy[np.arange(1, dim), np.arange(0, dim - 1)] = -1j * off
        Jy[np.arange(0, dim - 1), np.arange(1, dim)] = +1j * off
        D_c = (np.exp(-1j * alpha * m)[:, None] * expm(-1j * beta * Jy)) * np.exp(-1j * gamma * m)[None, :]
        U_l = U_blocks[l]
        R[pos:pos + dim, pos:pos + dim] = np.real(U_l @ D_c @ U_l.conj().T)
        pos += dim
    return R


def batch_majorana_vectors(ampos, l):
    N = ampos.shape[0]
    M = 2 * l
    coeffs = np.empty((N, M + 1), dtype=np.complex128)
    for idx in range(M + 1):
        m = l - idx
        val = ampos[:, m] if m >= 0 else ((-1)**(-m)) * np.conj(ampos[:, -m])
        coeffs[:, idx] = ((-1)**m) * math.sqrt(math.comb(M, l + m)) * val
    lead = coeffs[:, 0]
    small = np.abs(lead) < 1e-12 * np.max(np.abs(coeffs), axis=1)
    if np.any(small):
        lead = np.where(small, 1e-12, lead)
    C = np.zeros((N, M, M), dtype=np.complex128)
    C[:, 1:, :-1] = np.eye(M - 1)
    C[:, 0, :] = -coeffs[:, 1:] / lead[:, None]
    roots = np.linalg.eigvals(C)
    abs2 = roots.real**2 + roots.imag**2
    denom = 1.0 + abs2
    V = np.stack([2.0 * roots.real / denom, 2.0 * roots.imag / denom, (1.0 - abs2) / denom], axis=-1)
    order = np.argsort(V[:, :, 2] + 1e-7 * V[:, :, 0] + 1e-13 * V[:, :, 1], axis=1)[:, -l:]
    return np.take_along_axis(V, order[:, :, None], axis=1)


def batch_SQO_from_a23(a2, a3):
    V2 = batch_majorana_vectors(a2, 2)
    V3 = batch_majorana_vectors(a3, 3)
    w2 = np.cross(V2[:, 0], V2[:, 1])
    sqo = (
        np.abs(np.sum(w2 * np.cross(V3[:, 0], V3[:, 1]), axis=1))
        + np.abs(np.sum(w2 * np.cross(V3[:, 1], V3[:, 2]), axis=1))
        + np.abs(np.sum(w2 * np.cross(V3[:, 2], V3[:, 0]), axis=1))
    ) / 3.0
    w2_hat = w2 / np.linalg.norm(w2, axis=1, keepdims=True)
    return sqo, np.abs(w2_hat[:, 2])


def batch_SQO_from_real12(r12):
    N = r12.shape[0]
    s2 = math.sqrt(2.0)
    a2 = np.zeros((N, 3), dtype=np.complex128)
    a2[:, 0] = r12[:, 0]
    a2[:, 1] = (r12[:, 1] + 1j * r12[:, 2]) / s2
    a2[:, 2] = (r12[:, 3] + 1j * r12[:, 4]) / s2
    a3 = np.zeros((N, 4), dtype=np.complex128)
    a3[:, 0] = r12[:, 5]
    a3[:, 1] = (r12[:, 6] + 1j * r12[:, 7]) / s2
    a3[:, 2] = (r12[:, 8] + 1j * r12[:, 9]) / s2
    a3[:, 3] = (r12[:, 10] + 1j * r12[:, 11]) / s2
    return batch_SQO_from_a23(a2, a3)[0]


# =============================================================================
# 3. Module 3: Exact COMPACT Part IIa E1-E6 Topology Covariance Workers
# =============================================================================
_TOPO_CTX = {}
_TOPO_HI_CTX = {}


def _eval_Ylm_star_fast(k_vecs, lmax, idx_map, N_lm):
    kmag = np.linalg.norm(k_vecs, axis=1)
    ct = np.clip(k_vecs[:, 2] / kmag, -1.0, 1.0)
    st = np.sqrt(np.maximum(0.0, 1.0 - ct * ct))
    phi = np.arctan2(k_vecs[:, 1], k_vecs[:, 0])
    eim = np.empty((lmax + 1, len(kmag)), dtype=np.complex128)
    eim[0] = 1.0
    em1 = np.exp(-1j * phi)
    for m in range(1, lmax + 1):
        eim[m] = eim[m - 1] * em1
    out = np.empty((N_lm, len(kmag)), dtype=np.complex128)
    P_mm = np.full(len(kmag), 1.0 / math.sqrt(4.0 * math.pi))
    for m in range(0, lmax + 1):
        if m > 0:
            P_mm = -math.sqrt((2.0 * m + 1.0) / (2.0 * m)) * st * P_mm
        P_lm2 = P_mm
        if m >= 2:
            out[idx_map[(m, m)]] = P_lm2 * eim[m]
            out[idx_map[(m, -m)]] = ((-1.0)**m) * P_lm2 * np.conj(eim[m])
        if m + 1 <= lmax:
            P_lm1 = math.sqrt(2.0 * m + 3.0) * ct * P_mm
            if m + 1 >= 2:
                out[idx_map[(m + 1, m)]] = P_lm1 * eim[m]
                if m > 0:
                    out[idx_map[(m + 1, -m)]] = ((-1.0)**m) * P_lm1 * np.conj(eim[m])
            for l in range(m + 2, lmax + 1):
                a_lm = math.sqrt(((2.0 * l - 1.0) * (2.0 * l + 1.0)) / ((l - m) * (l + m)))
                b_lm = math.sqrt(((2.0 * l + 1.0) * (l + m - 1.0) * (l - m - 1.0)) / ((2.0 * l - 3.0) * (l - m) * (l + m)))
                P_l = a_lm * ct * P_lm1 - b_lm * P_lm2
                if l >= 2:
                    out[idx_map[(l, m)]] = P_l * eim[m]
                    if m > 0:
                        out[idx_map[(l, -m)]] = ((-1.0)**m) * P_l * np.conj(eim[m])
                P_lm2, P_lm1 = P_lm1, P_l
    return out, kmag


def _build_topo_cov_general(topo, params, ctx, need_pol=True):
    lmax = ctx["lmax"]; L_LSS = ctx["L_LSS"]; k_disc = ctx["k_disc"]
    k_vals = ctx["k_vals"]; Delta_T = ctx["Delta_T"]; Delta_E = ctx["Delta_E"]
    ells = ctx["ells"]; lm_l = ctx["lm_l"]; lm_m = ctx["lm_m"]
    idx_map = ctx["idx_map"]; N_lm = ctx["N_lm"]; U_c2r = ctx["U_c2r"]
    neg_m_idx = ctx["neg_m_idx"]
    cTT_tail = ctx["cTT_tail"]; cTE_tail = ctx["cTE_tail"]; cEE_tail = ctx["cEE_tail"]
    il = (1j)**lm_l[:, None]
    l_idx = lm_l - 2

    def accum_chunked(k_fn_list, V, chunk=20000):
        CTT_c = np.zeros((N_lm, N_lm), dtype=np.complex128)
        CTE_c = np.zeros((N_lm, N_lm), dtype=np.complex128) if need_pol else None
        CEE_c = np.zeros((N_lm, N_lm), dtype=np.complex128) if need_pol else None
        for k_arr, xi_fn in k_fn_list:
            for i0 in range(0, len(k_arr), chunk):
                kc = k_arr[i0:i0 + chunk]
                xi, kmag = xi_fn(kc)
                DT = np.array([np.interp(kmag, k_vals, Delta_T[i], left=0.0, right=0.0) for i in range(len(ells))])
                PR = 2.100e-9 * (kmag / 0.05)**(0.9649 - 1.0)
                sw = np.sqrt(((4.0 * np.pi)**2 / V) * (2.0 * np.pi**2 * PR / (kmag**3)))
                WT = (DT[l_idx] * sw[None, :]) * xi
                CTT_c += WT @ WT.conj().T
                if need_pol:
                    DE = np.array([np.interp(kmag, k_vals, Delta_E[i], left=0.0, right=0.0) for i in range(len(ells))])
                    WE = (DE[l_idx] * sw[None, :]) * xi
                    CTE_c += WT @ WE.conj().T
                    CEE_c += WE @ WE.conj().T
        CTT_c += np.diag(cTT_tail[l_idx])
        if need_pol:
            CTE_c += np.diag(cTE_tail[l_idx])
            CEE_c += np.diag(cEE_tail[l_idx])
        return CTT_c, CTE_c, CEE_c

    if topo == "E1":
        L1, L2, L3 = [params[k] * L_LSS for k in ("L1", "L2", "L3")]
        beta = math.radians(params.get("beta", 90.0))
        alpha = math.radians(params.get("alpha", 90.0))
        V = L1 * L2 * L3 * abs(math.sin(alpha) * math.sin(beta))
        T1 = np.array([L1, 0.0, 0.0])
        T2 = np.array([L2 * math.cos(alpha), L2 * math.sin(alpha), 0.0])
        T3 = np.array([L3 * math.cos(beta), 0.0, L3 * math.sin(beta)])
        A = np.column_stack([T1, T2, T3])
        B = 2.0 * np.pi * np.linalg.inv(A).T
        nmax = np.ceil(k_disc * np.linalg.norm(A, axis=0) / (2.0 * np.pi)).astype(int) + 1
        g1, g2, g3 = np.mgrid[-nmax[0]:nmax[0] + 1, -nmax[1]:nmax[1] + 1, -nmax[2]:nmax[2] + 1]
        ns = np.column_stack([g1.ravel(), g2.ravel(), g3.ravel()])
        ns = ns[np.any(ns != 0, axis=1)]
        k_vecs = ns @ B.T
        k_vecs = k_vecs[np.linalg.norm(k_vecs, axis=1) <= k_disc]
        m1, m2, m3 = np.mgrid[-3:4, -3:4, -3:4]
        ms = np.column_stack([m1.ravel(), m2.ravel(), m3.ravel()])
        ms = ms[np.any(ms != 0, axis=1)]
        d_NC = float(np.min(np.linalg.norm(ms @ A.T, axis=1)) / L_LSS)
        CTT_c, CTE_c, CEE_c = accum_chunked([(k_vecs, lambda kc: (il * _eval_Ylm_star_fast(kc, lmax, idx_map, N_lm)[0], np.linalg.norm(kc, axis=1)))], V)

    elif topo in ("E2", "E3", "E4", "E5"):
        q_rot = {"E2": 2, "E3": 4, "E4": 3, "E5": 6}[topo]
        LA = params["LA"] * L_LSS; LB = params["LB"] * L_LSS
        x0 = np.array(params.get("x0", [0.0, 0.0, 0.0])) * L_LSS
        if topo in ("E2", "E3"):
            T1 = np.array([LA, 0.0, 0.0]); T2 = np.array([0.0, LA, 0.0]); V = LA * LA * LB
        else:
            T1 = np.array([LA, 0.0, 0.0]); T2 = np.array([-0.5 * LA, 0.5 * math.sqrt(3.0) * LA, 0.0]); V = 0.5 * math.sqrt(3.0) * LA * LA * LB
        TB = np.array([0.0, 0.0, LB]); T3 = np.array([0.0, 0.0, q_rot * LB])
        A = np.column_stack([T1, T2, T3]); B = 2.0 * np.pi * np.linalg.inv(A).T
        ang = 2.0 * np.pi / q_rot
        M = np.array([[math.cos(ang), -math.sin(ang), 0.0], [math.sin(ang), math.cos(ang), 0.0], [0.0, 0.0, 1.0]])
        dists = []
        for r in range(q_rot):
            Mr = np.linalg.matrix_power(M, r); dx_rot = (Mr @ x0) - x0
            for n1 in range(-3, 4):
                for n2 in range(-3, 4):
                    for n3 in range(-3, 4):
                        if r == 0 and n1 == 0 and n2 == 0 and n3 == 0:
                            continue
                        dists.append(np.linalg.norm(dx_rot + n1 * T1 + n2 * T2 + (r + q_rot * n3) * TB))
        d_NC = float(min(dists) / L_LSS)
        nmax = np.ceil(k_disc * np.linalg.norm(A, axis=0) / (2.0 * np.pi)).astype(int) + 1
        n3_1 = np.arange(-nmax[2], nmax[2] + 1); n3_1 = n3_1[(n3_1 != 0) & (n3_1 % q_rot == 0)]
        k_1 = np.column_stack([np.zeros_like(n3_1), np.zeros_like(n3_1), n3_1]) @ B.T
        k_1 = k_1[np.linalg.norm(k_1, axis=1) <= k_disc]
        g1, g2 = np.mgrid[-nmax[0]:nmax[0] + 1, -nmax[1]:nmax[1] + 1]
        pts2 = np.column_stack([g1.ravel(), g2.ravel()]); pts2 = pts2[np.any(pts2 != 0, axis=1)]
        B2 = B[:2, :2]; R_int = np.rint(np.linalg.inv(B2) @ M[:2, :2].T @ B2).astype(int)
        seen = set(); reps = []
        for p in pts2:
            pt = (int(p[0]), int(p[1]))
            if pt in seen:
                continue
            cur = np.array(pt)
            for _ in range(q_rot):
                seen.add((int(cur[0]), int(cur[1])))
                cur = R_int @ cur
            reps.append(pt)
        reps = np.array(reps)
        n3_all = np.arange(-nmax[2], nmax[2] + 1)
        ns_q = np.column_stack([np.repeat(reps[:, 0], len(n3_all)), np.repeat(reps[:, 1], len(n3_all)), np.tile(n3_all, len(reps))])
        k_q = ns_q @ B.T; k_q = k_q[np.linalg.norm(k_q, axis=1) <= k_disc]
        m_vals = np.arange(-lmax, lmax + 1)
        Mj_x0_list = [np.linalg.matrix_power(M, j) @ x0 for j in range(q_rot)]

        def xi_1(kc):
            Y, km = _eval_Ylm_star_fast(kc, lmax, idx_map, N_lm)
            return il * Y * np.exp(-1j * (kc @ x0))[None, :], km

        def xi_q(kc):
            Y, km = _eval_Ylm_star_fast(kc, lmax, idx_map, N_lm)
            ph = np.zeros((len(m_vals), len(km)), dtype=np.complex128)
            for j in range(q_rot):
                ph += np.exp(1j * m_vals * j * ang)[:, None] * np.exp(-1j * (kc @ Mj_x0_list[j]) + 1j * j * (kc @ TB))[None, :]
            ph /= math.sqrt(q_rot)
            return il * Y * ph[lm_m + lmax], km

        CTT_c, CTE_c, CEE_c = accum_chunked([(k_1, xi_1), (k_q, xi_q)], V)

    elif topo == "E6":
        L = params["L"] * L_LSS; x0 = np.array(params.get("x0", [0.0, 0.0, 0.0])) * L_LSS
        rx, ry, rz = params.get("r", [0.5, 0.5, 0.5]); V = 2.0 * L**3
        TA = np.array([L, (ry + 0.5) * L, (rz - 0.5) * L])
        TB = np.array([(rx - 0.5) * L, L, (rz + 0.5) * L])
        TC = np.array([(rx + 0.5) * L, (ry - 0.5) * L, L])
        MA, MB, MC, I3 = np.diag([1.0, -1.0, -1.0]), np.diag([-1.0, 1.0, -1.0]), np.diag([-1.0, -1.0, 1.0]), np.eye(3)
        dists = []
        for idx_g, (Mg, Tg) in enumerate([(I3, np.zeros(3)), (MA, TA), (MB, TB), (MC, TC)]):
            dx0 = (Mg @ x0) - x0 + Tg
            for n1 in range(-3, 4):
                for n2 in range(-3, 4):
                    for n3 in range(-3, 4):
                        if idx_g == 0 and n1 == 0 and n2 == 0 and n3 == 0:
                            continue
                        dists.append(np.linalg.norm(dx0 + np.array([2 * n1 * L, 2 * n2 * L, 2 * n3 * L])))
        d_NC = float(min(dists) / L_LSS)
        nmax = int(math.ceil(k_disc * L / np.pi)) + 1; f_k = np.pi / L
        # Positive even integers only: make_1a pairs +k and -k into one standing wave (corrects COMPACT IIa Eq. 4.62 2Z^{\neq 0} typo)
        ev = np.arange(2, nmax + 1, 2)
        k1A = np.column_stack([ev * f_k, np.zeros_like(ev), np.zeros_like(ev)]); k1A = k1A[np.linalg.norm(k1A, axis=1) <= k_disc]
        k1B = np.column_stack([np.zeros_like(ev), ev * f_k, np.zeros_like(ev)]); k1B = k1B[np.linalg.norm(k1B, axis=1) <= k_disc]
        k1C = np.column_stack([np.zeros_like(ev), np.zeros_like(ev), ev * f_k]); k1C = k1C[np.linalg.norm(k1C, axis=1) <= k_disc]
        g1, g2, g3 = np.mgrid[1:nmax + 1, 1:nmax + 1, -nmax:nmax + 1]
        p_a = np.column_stack([g1.ravel(), g2.ravel(), g3.ravel()])
        g2b, g3b = np.mgrid[1:nmax + 1, 1:nmax + 1]
        p_b = np.column_stack([np.zeros(g2b.size, dtype=int), g2b.ravel(), g3b.ravel()])
        p_c = np.column_stack([g2b.ravel(), np.zeros(g2b.size, dtype=int), g3b.ravel()])
        k2 = np.vstack([p_a, p_b, p_c]) * f_k; k2 = k2[np.linalg.norm(k2, axis=1) <= k_disc]
        ml_par = ((-1.0)**lm_l)[:, None]; mm_par = ((-1.0)**lm_m)[:, None]

        def make_1a(Ts):
            def fn(kc):
                Y, km = _eval_Ylm_star_fast(kc, lmax, idx_map, N_lm)
                ph = np.exp(-1j * (kc @ x0))[None, :] + ml_par * np.exp(1j * (kc @ x0) + 1j * (kc @ Ts))[None, :]
                return il * Y * ph / math.sqrt(2.0), km
            return fn

        def xi_2(kc):
            Y2, km = _eval_Ylm_star_fast(kc, lmax, idx_map, N_lm)
            Y2_neg = Y2[neg_m_idx]
            p0 = np.exp(-1j * (kc @ x0))
            pA = np.exp(-1j * (kc @ (MA @ x0)) + 1j * (kc @ TA))
            pB = np.exp(-1j * (kc @ (MB @ x0)) + 1j * (kc @ TB))
            pC = np.exp(-1j * (kc @ (MC @ x0)) + 1j * (kc @ TC))
            return (il / 2.0) * (Y2 * (p0[None, :] + mm_par * pC[None, :]) + ml_par * Y2_neg * (pA[None, :] + mm_par * pB[None, :])), km

        CTT_c, CTE_c, CEE_c = accum_chunked([(k1A, make_1a(TB)), (k1B, make_1a(TC)), (k1C, make_1a(TA)), (k2, xi_2)], V)

    CTT_r = np.real(U_c2r @ CTT_c @ U_c2r.conj().T); CTT_r = 0.5 * (CTT_r + CTT_r.T)
    CTE_r = np.real(U_c2r @ CTE_c @ U_c2r.conj().T) if need_pol else None
    CEE_r = np.real(U_c2r @ CEE_c @ U_c2r.conj().T) if need_pol else None
    if need_pol:
        CEE_r = 0.5 * (CEE_r + CEE_r.T)
    return CTT_r, CTE_r, CEE_r, d_NC


def _eval_one_topology(item):
    idx_cfg, name, topo, params = item
    ctx = _TOPO_CTX
    ells = ctx["ells"]; lm_l = ctx["lm_l"]; idx_map = ctx["idx_map"]; N_lm = ctx["N_lm"]
    CTT0 = ctx["CTT0"]; CTE0 = ctx["CTE0"]; CEE0 = ctx["CEE0"]; C_TE0 = ctx["C_TE0"]
    cTT_0 = ctx["cTT_0"]; cEE_0 = ctx["cEE_0"]; I15 = ctx["I15"]
    Yb_fib = ctx["Yb_fib"]; fib_v = ctx["fib_v"]; fib_w = ctx["fib_w"]

    if topo is None:
        CTT_r, CTE_r, CEE_r, d_NC = CTT0.copy(), CTE0.copy(), CEE0.copy(), np.inf
    else:
        CTT_r, CTE_r, CEE_r, d_NC = _build_topo_cov_general(topo, params, ctx, need_pol=True)

    ord23 = [
        idx_map[(2, 0)], idx_map[(2, 1)], idx_map[(2, -1)], idx_map[(2, 2)], idx_map[(2, -2)],
        idx_map[(3, 0)], idx_map[(3, 1)], idx_map[(3, -1)], idx_map[(3, 2)], idx_map[(3, -2)],
        idx_map[(3, 3)], idx_map[(3, -3)],
    ]
    Dsh, D2, D3, I23 = shape_kl_23(CTT_r[np.ix_(ord23, ord23)])
    pmax_sqo = pmax_from_kl(0.00092, Dsh)
    dklT = kl_div_gauss(CTT_r, CTT0)
    C_TE = np.block([[CTT_r, CTE_r], [CTE_r.T, CEE_r]]); C_TE = 0.5 * (C_TE + C_TE.T)
    dklTE = kl_div_gauss(C_TE, C_TE0)

    var_map = np.einsum("ij,ik,kj->j", Yb_fib, CTT_r, Yb_fib)
    mean_v = float(np.sum(fib_w * var_map))
    A_var_dip = float(np.linalg.norm(3.0 * np.sum((fib_w * (var_map - mean_v) / mean_v)[:, None] * fib_v, axis=0)))

    inv_sd = 1.0 / np.sqrt(np.diag(CTT0))
    Xi = CTT_r * np.outer(inv_sd, inv_sd)
    odd_mask = ((lm_l[:, None] + lm_l[None, :]) % 2 == 1) & (lm_l[:, None] <= 10) & (lm_l[None, :] <= 10)
    odd_rms = float(np.sqrt(np.mean(Xi[odd_mask]**2)))

    rng = np.random.default_rng(70000 + idx_cfg * 137)
    N_mc = 40000
    evals, evecs = np.linalg.eigh(CTT_r)
    L_fac = evecs * np.sqrt(np.maximum(evals, 0.0))[None, :]
    r_alm = rng.normal(size=(N_mc, N_lm)) @ L_fac.T
    C_sims = np.zeros((N_mc, len(ells)))
    pos = 0
    for i, l in enumerate(ells):
        C_sims[:, i] = np.mean(r_alm[:, pos:pos + 2 * l + 1]**2, axis=1)
        pos += 2 * l + 1
    S12_s = np.einsum("ni,ij,nj->n", C_sims, I15, C_sims)
    SQO_s = batch_SQO_from_real12(r_alm[:, ord23])
    c2T_rat = float(np.trace(CTT_r[:5, :5]) / (5.0 * cTT_0[0]))
    c2E_rat = float(np.trace(CEE_r[:5, :5]) / (5.0 * cEE_0[0]))

    # Keep covariance for ALL 11 valid topologies (for full-resolution masked-sky Module 4)!
    keep_cov = CTT_r if name not in ("E18 (LCDM)", "E1 sub-circ .70") else None
    return (
        name, d_NC, Dsh, D2, D3, I23, pmax_sqo, dklT, dklTE, c2T_rat, c2E_rat,
        odd_rms, A_var_dip,
        float(np.mean(S12_s <= 5965.0)), float(np.mean(SQO_s >= 0.8048)),
        float(np.mean((S12_s <= 5965.0) & (SQO_s >= 0.8048))),
        keep_cov,
    )


def _eval_high_l_topo_diag(item):
    name, topo, params = item
    ctx = _TOPO_HI_CTX
    CTT_r, _, _, _ = _build_topo_cov_general(topo, params, ctx, need_pol=False)
    lm_l = ctx["lm_l"]; cTT_0 = ctx["cTT_0"]; Cl_PLA = ctx["Cl_PLA"]
    Yb = ctx["Yb"]; Yb_disk = ctx["Yb_disk"]; fw = ctx["fw"]; fv = ctx["fv"]
    W1 = ctx["W1"]; E_sig8_tot = ctx["E_sig8_tot"]

    inv_sd = 1.0 / np.sqrt(cTT_0[lm_l - 2])
    Xi = CTT_r * np.outer(inv_sd, inv_sd)
    band_rms = {}
    for a, b in ((2, 10), (11, 15), (16, 20), (21, 24)):
        m_adj = (np.abs(lm_l[:, None] - lm_l[None, :]) == 1) & (lm_l[:, None] >= a) & (lm_l[:, None] <= b)
        band_rms[(a, b)] = float(np.sqrt(np.mean(Xi[m_adj]**2)))

    svec = np.sqrt(Cl_PLA / cTT_0)[lm_l - 2]
    C_sc = CTT_r * np.outer(svec, svec)
    dip_frac = {}
    for lcut in (15, 20, 24):
        sel = lm_l <= lcut
        v_pt = np.einsum("ij,ik,kj->j", Yb[sel], C_sc[np.ix_(sel, sel)], Yb[sel])
        v_dm = np.einsum("ij,ik,kj->j", Yb_disk[sel], C_sc[np.ix_(sel, sel)], Yb_disk[sel])
        dip_net = 3.0 * np.sum((fw * v_pt)[:, None] * fv, axis=0) * W1 - 3.0 * np.sum((fw * v_dm)[:, None] * fv, axis=0)
        dip_frac[lcut] = float(np.linalg.norm(dip_net) / E_sig8_tot)
    return name, band_rms, dip_frac


# =============================================================================
# 4. Module 4: Exact Full-Resolution (Nside=128, lmax=256) Fast Separable SHT
# =============================================================================
def healpix_ring_info(nside):
    npix = 12 * nside * nside
    nrings = 4 * nside - 1
    z_ring = np.empty(nrings, dtype=np.float64)
    nphi_ring = np.empty(nrings, dtype=np.int64)
    phi0_ring = np.empty(nrings, dtype=np.float64)
    start_ring = np.empty(nrings, dtype=np.int64)
    pix_start = 0
    for r in range(1, nrings + 1):
        if r < nside:
            z = 1.0 - (r * r) / (3.0 * nside * nside)
            nphi = 4 * r
            phi0 = np.pi / (4.0 * r)
        elif r <= 3 * nside:
            z = (2 * nside - r) / (1.5 * nside)
            nphi = 4 * nside
            fodd = 0.5 * (1 + ((r + nside) & 1))
            phi0 = (1.0 - fodd) * np.pi / (2.0 * nside)
        else:
            rs = 4 * nside - r
            z = -1.0 + (rs * rs) / (3.0 * nside * nside)
            nphi = 4 * rs
            phi0 = np.pi / (4.0 * rs)
        z_ring[r - 1] = z; nphi_ring[r - 1] = nphi; phi0_ring[r - 1] = phi0; start_ring[r - 1] = pix_start
        pix_start += nphi
    vecs = np.empty((npix, 3), dtype=np.float64)
    for r in range(nrings):
        z = z_ring[r]; st = math.sqrt(max(0.0, 1.0 - z * z))
        nphi = int(nphi_ring[r]); phi = phi0_ring[r] + np.arange(nphi) * (2.0 * np.pi / nphi)
        s = int(start_ring[r])
        vecs[s:s + nphi, 0] = st * np.cos(phi)
        vecs[s:s + nphi, 1] = st * np.sin(phi)
        vecs[s:s + nphi, 2] = z
    return z_ring, nphi_ring, phi0_ring, start_ring, vecs


class FastHealpixSHT:
    def __init__(self, nside, lmax, lmax_ana=80):
        self.nside = nside; self.lmax = lmax; self.lmax_ana = lmax_ana
        self.npix = 12 * nside * nside; self.nrings = 4 * nside - 1
        self.dOmega = 4.0 * np.pi / self.npix
        self.z_ring, self.nphi_ring, self.phi0_ring, self.start_ring, self.vecs = healpix_ring_info(nside)
        self.nhalf = 2 * nside
        z_n = self.z_ring[:self.nhalf]; st_n = np.sqrt(np.maximum(0.0, 1.0 - z_n * z_n))

        self.P_even, self.P_odd, self.l_even, self.l_odd = [], [], [], []
        self.P_even_a, self.P_odd_a, self.l_even_a, self.l_odd_a = [], [], [], []
        P_mm = np.full(self.nhalf, 1.0 / math.sqrt(4.0 * math.pi))
        for m in range(lmax + 1):
            if m > 0:
                P_mm = -math.sqrt((2.0 * m + 1.0) / (2.0 * m)) * st_n * P_mm
            ce, le, co, lo = [], [], [], []
            cea, lea, coa, loa = [], [], [], []
            P_lm2 = P_mm
            if m >= 2:
                ce.append(P_lm2); le.append(m)
            if m <= lmax_ana:
                cea.append(P_lm2); lea.append(m)
            if m + 1 <= lmax:
                P_lm1 = math.sqrt(2.0 * m + 3.0) * z_n * P_mm
                if m + 1 >= 2:
                    co.append(P_lm1); lo.append(m + 1)
                if m + 1 <= lmax_ana:
                    coa.append(P_lm1); loa.append(m + 1)
                for l in range(m + 2, lmax + 1):
                    a_lm = math.sqrt(((2.0 * l - 1.0) * (2.0 * l + 1.0)) / ((l - m) * (l + m)))
                    b_lm = math.sqrt(((2.0 * l + 1.0) * (l + m - 1.0) * (l - m - 1.0)) / ((2.0 * l - 3.0) * (l - m) * (l + m)))
                    P_l = a_lm * z_n * P_lm1 - b_lm * P_lm2
                    if l >= 2:
                        if ((l - m) & 1) == 0:
                            ce.append(P_l); le.append(l)
                        else:
                            co.append(P_l); lo.append(l)
                    if l <= lmax_ana:
                        if ((l - m) & 1) == 0:
                            cea.append(P_l); lea.append(l)
                        else:
                            coa.append(P_l); loa.append(l)
                    P_lm2, P_lm1 = P_lm1, P_l
            self.P_even.append(np.column_stack(ce) if ce else np.zeros((self.nhalf, 0)))
            self.P_odd.append(np.column_stack(co) if co else np.zeros((self.nhalf, 0)))
            self.l_even.append(np.array(le, dtype=np.int64)); self.l_odd.append(np.array(lo, dtype=np.int64))
            if m <= lmax_ana:
                self.P_even_a.append(np.column_stack(cea) if cea else np.zeros((self.nhalf, 0)))
                self.P_odd_a.append(np.column_stack(coa) if coa else np.zeros((self.nhalf, 0)))
                self.l_even_a.append(np.array(lea, dtype=np.int64)); self.l_odd_a.append(np.array(loa, dtype=np.int64))

        # Flush subnormal polar Legendre entries (|P_lm| < 1e-150 -> 0.0; rel err 0.0)
        # to eliminate x86/OpenBLAS denormal microcode stalls, and trim exact zero polar rows/m-modes
        for m in range(lmax + 1):
            self.P_even[m][np.abs(self.P_even[m]) < 1e-150] = 0.0
            self.P_odd[m][np.abs(self.P_odd[m]) < 1e-150] = 0.0
        for m in range(lmax_ana + 1):
            self.P_even_a[m][np.abs(self.P_even_a[m]) < 1e-150] = 0.0
            self.P_odd_a[m][np.abs(self.P_odd_a[m]) < 1e-150] = 0.0
        self.rmin_e, self.rmin_o = [], []
        self.Pe_trim, self.Po_trim = [], []
        for m in range(lmax + 1):
            pe, po = self.P_even[m], self.P_odd[m]
            nz_e = np.nonzero(np.any(np.abs(pe) > 1e-18, axis=1))[0] if pe.shape[1] > 0 else np.empty(0, dtype=np.int64)
            nz_o = np.nonzero(np.any(np.abs(po) > 1e-18, axis=1))[0] if po.shape[1] > 0 else np.empty(0, dtype=np.int64)
            re = int(nz_e[0]) if len(nz_e) else self.nhalf
            ro = int(nz_o[0]) if len(nz_o) else self.nhalf
            self.rmin_e.append(re); self.rmin_o.append(ro)
            self.Pe_trim.append(np.ascontiguousarray(pe[re:]))
            self.Po_trim.append(np.ascontiguousarray(po[ro:]))
        self.polar_mmax = []
        for r in range(nside - 1):
            mm = 0
            for m in range(lmax + 1):
                pe, po = self.P_even[m], self.P_odd[m]
                if (pe.shape[1] > 0 and np.any(np.abs(pe[r]) > 1e-18)) or (po.shape[1] > 0 and np.any(np.abs(po[r]) > 1e-18)):
                    mm = m
            self.polar_mmax.append(mm + 1)

        m_arr = np.arange(lmax + 1)
        self.phase_r = np.exp(1j * np.outer(self.phi0_ring, m_arr))
        self.phase_r_a_conj = np.conj(self.phase_r[:, :lmax_ana + 1])
        self.eq_r0 = nside - 1; self.eq_r1 = 3 * nside; self.nphi_eq = 4 * nside
        self.polar_Er, self.polar_Ei = [], []
        self.polar_Er_a, self.polar_Ei_a = [], []
        for r in range(nside - 1):
            nphi = int(self.nphi_ring[r])
            phi = self.phi0_ring[r] + np.arange(nphi) * (2.0 * np.pi / nphi)
            E = np.exp(1j * np.outer(phi, m_arr))
            self.polar_Er.append(np.ascontiguousarray(E.real))
            self.polar_Ei.append(np.ascontiguousarray(E.imag))
            Ec = np.conj(E[:, :lmax_ana + 1]).T
            self.polar_Er_a.append(np.ascontiguousarray(Ec.real))
            self.polar_Ei_a.append(np.ascontiguousarray(Ec.imag))
        self.P_even_T = [np.ascontiguousarray(P.T) for P in self.P_even_a]
        self.P_odd_T = [np.ascontiguousarray(P.T) for P in self.P_odd_a]
        self.sl_even = [slice(int(self.l_even[m][0] - max(2, m)), None, 2) if len(self.l_even[m]) else None for m in range(lmax + 1)]
        self.sl_odd = [slice(int(self.l_odd[m][0] - max(2, m)), None, 2) if len(self.l_odd[m]) else None for m in range(lmax + 1)]
        self.polar_fold = []
        for r in range(nside - 1):
            nphi = int(self.nphi_ring[r])
            if nphi >= 96:
                nf = nphi // 2 + 1
                mm_r = self.polar_mmax[r]
                pm, pk, nm, nk, dcm, nyqm = [], [], [], [], [], []
                for m2 in range(nf, mm_r):
                    k = m2 % nphi
                    if k == 0:
                        dcm.append(m2)
                    elif k == nf - 1:
                        nyqm.append(m2)
                    elif k < nf - 1:
                        pm.append(m2); pk.append(k)
                    else:
                        nm.append(m2); nk.append(nphi - k)
                self.polar_fold.append((
                    nf, np.array(pm, dtype=np.int64), np.array(pk, dtype=np.int64),
                    np.array(nm, dtype=np.int64), np.array(nk, dtype=np.int64),
                    np.array(dcm, dtype=np.int64), np.array(nyqm, dtype=np.int64),
                ))
            else:
                self.polar_fold.append(None)

    def syn_batch(self, a_list, lmax_eff=None):
        B = a_list[0].shape[1]
        nh = self.nhalf
        full_lmax = lmax_eff is None or lmax_eff >= self.lmax
        lmax_u = self.lmax if full_lmax else lmax_eff
        Fr = np.zeros((self.nrings, lmax_u + 1, B), dtype=np.float64)
        Fi = np.zeros((self.nrings, lmax_u + 1, B), dtype=np.float64)
        rs0 = self.nrings - 1 - (nh - 2)
        for m in range(lmax_u + 1):
            am = a_list[m]
            Pe, Po = self.Pe_trim[m], self.Po_trim[m]
            re, ro = self.rmin_e[m], self.rmin_o[m]
            if full_lmax:
                if Pe.shape[1] > 0 and re < nh:
                    ae = np.ascontiguousarray(am[self.sl_even[m]]).view(np.float64).reshape(-1, 2 * B)
                    Fe = (Pe @ ae).reshape(nh - re, B, 2)
                    Fr[re:nh, m, :] = Fe[:, :, 0]; Fi[re:nh, m, :] = Fe[:, :, 1]
                    if nh - 1 > re:
                        rs1 = self.nrings - re
                        Fr[rs0:rs1, m, :] = Fe[:-1, :, 0][::-1]
                        Fi[rs0:rs1, m, :] = Fe[:-1, :, 1][::-1]
                if Po.shape[1] > 0 and ro < nh:
                    ao = np.ascontiguousarray(am[self.sl_odd[m]]).view(np.float64).reshape(-1, 2 * B)
                    Fo = (Po @ ao).reshape(nh - ro, B, 2)
                    Fr[ro:nh, m, :] += Fo[:, :, 0]; Fi[ro:nh, m, :] += Fo[:, :, 1]
                    if nh - 1 > ro:
                        rs1 = self.nrings - ro
                        Fr[rs0:rs1, m, :] -= Fo[:-1, :, 0][::-1]
                        Fi[rs0:rs1, m, :] -= Fo[:-1, :, 1][::-1]
            else:
                l0 = max(2, m)
                le, lo = self.l_even[m], self.l_odd[m]
                me = le <= lmax_u; mo = lo <= lmax_u
                Pe = Pe[:, me]; le = le[me]
                Po = Po[:, mo]; lo = lo[mo]
                if Pe.shape[1] > 0 and re < nh:
                    ae = np.ascontiguousarray(am[le - l0]).view(np.float64).reshape(-1, 2 * B)
                    Fe = (Pe @ ae).reshape(nh - re, B, 2)
                    Fr[re:nh, m, :] = Fe[:, :, 0]; Fi[re:nh, m, :] = Fe[:, :, 1]
                    if nh - 1 > re:
                        rs1 = self.nrings - re
                        Fr[rs0:rs1, m, :] = Fe[:-1, :, 0][::-1]
                        Fi[rs0:rs1, m, :] = Fe[:-1, :, 1][::-1]
                if Po.shape[1] > 0 and ro < nh:
                    ao = np.ascontiguousarray(am[lo - l0]).view(np.float64).reshape(-1, 2 * B)
                    Fo = (Po @ ao).reshape(nh - ro, B, 2)
                    Fr[ro:nh, m, :] += Fo[:, :, 0]; Fi[ro:nh, m, :] += Fo[:, :, 1]
                    if nh - 1 > ro:
                        rs1 = self.nrings - ro
                        Fr[rs0:rs1, m, :] -= Fo[:-1, :, 0][::-1]
                        Fi[rs0:rs1, m, :] -= Fo[:-1, :, 1][::-1]
        T = np.empty((self.npix, B), dtype=np.float64)
        nphi_eq = self.nphi_eq; nfreq = nphi_eq // 2 + 1
        eq_slice = slice(self.eq_r0, self.eq_r1); n_eq = self.eq_r1 - self.eq_r0
        pr = self.phase_r[eq_slice, :lmax_u + 1].real[:, :, None]
        pi = self.phase_r[eq_slice, :lmax_u + 1].imag[:, :, None]
        Fr_e = Fr[eq_slice]; Fi_e = Fi[eq_slice]
        Dr = Fr_e * pr - Fi_e * pi
        Di = Fr_e * pi + Fi_e * pr
        X = np.zeros((B, n_eq, nfreq), dtype=np.complex128)
        m_hi = min(lmax_u, nfreq - 1)
        X[:, :, 0] = nphi_eq * Dr[:, 0, :].T
        if m_hi > 1:
            X[:, :, 1:min(m_hi + 1, nfreq - 1)] = (0.5 * nphi_eq) * (
                Dr[:, 1:min(m_hi + 1, nfreq - 1), :].transpose(2, 0, 1)
                + 1j * Di[:, 1:min(m_hi + 1, nfreq - 1), :].transpose(2, 0, 1)
            )
        if lmax_u >= nfreq - 1:
            X[:, :, nfreq - 1] = nphi_eq * Dr[:, nfreq - 1, :].T
        if lmax_u > nfreq - 1:
            for m in range(nfreq, lmax_u + 1):
                X[:, :, nphi_eq - m] += (0.5 * nphi_eq) * (Dr[:, m, :].T - 1j * Di[:, m, :].T)
        T_eq = _sp_irfft(X, n=nphi_eq, axis=-1)
        s0 = int(self.start_ring[self.eq_r0]); s1 = int(self.start_ring[self.eq_r1 - 1]) + nphi_eq
        T[s0:s1, :] = T_eq.reshape(B, -1).T
        for r in range(self.nside - 1):
            mm = min(self.polar_mmax[r], lmax_u + 1)
            nphi = int(self.nphi_ring[r])
            rs = self.nrings - 1 - r
            sn = int(self.start_ring[r]); ss = int(self.start_ring[rs])
            if nphi < 96:
                Er = self.polar_Er[r][:, :mm]; Ei = self.polar_Ei[r][:, :mm]
                out = Er @ np.hstack((Fr[r, :mm], Fr[rs, :mm])) - Ei @ np.hstack((Fi[r, :mm], Fi[rs, :mm]))
                T[sn:sn + nphi, :] = out[:, :B]; T[ss:ss + nphi, :] = out[:, B:]
            elif full_lmax:
                nf, pm, pk, nm, nk, dcm, nyqm = self.polar_fold[r]
                ph = self.phase_r[r, :mm]
                D = (np.hstack((Fr[r, :mm], Fr[rs, :mm])) + 1j * np.hstack((Fi[r, :mm], Fi[rs, :mm]))) * ph[:, None]
                Xp = np.zeros((2 * B, nf), dtype=np.complex128)
                mh = min(mm, nf - 1)
                Xp[:, 0] = nphi * D[0].real
                if mh > 1:
                    Xp[:, 1:mh] = (0.5 * nphi) * D[1:mh].T
                if mm >= nf:
                    Xp[:, nf - 1] = nphi * D[nf - 1].real
                if len(dcm):
                    Xp[:, 0] += nphi * D[dcm].real.sum(axis=0)
                if len(nyqm):
                    Xp[:, nf - 1] += nphi * D[nyqm].real.sum(axis=0)
                if len(pm):
                    np.add.at(Xp.T, pk, (0.5 * nphi) * D[pm])
                if len(nm):
                    np.add.at(Xp.T, nk, (0.5 * nphi) * np.conj(D[nm]))
                out = _sp_irfft(Xp, n=nphi, axis=-1).T
                T[sn:sn + nphi, :] = out[:, :B]; T[ss:ss + nphi, :] = out[:, B:]
            else:
                nf = nphi // 2 + 1
                ph = self.phase_r[r, :mm]
                D = (np.hstack((Fr[r, :mm], Fr[rs, :mm])) + 1j * np.hstack((Fi[r, :mm], Fi[rs, :mm]))) * ph[:, None]
                Xp = np.zeros((2 * B, nf), dtype=np.complex128)
                mh = min(mm, nf - 1)
                Xp[:, 0] = nphi * D[0].real
                if mh > 1:
                    Xp[:, 1:mh] = (0.5 * nphi) * D[1:mh].T
                if mm >= nf:
                    Xp[:, nf - 1] = nphi * D[nf - 1].real
                if mm > nf:
                    for m in range(nf, mm):
                        k = m % nphi
                        if k == 0:
                            Xp[:, 0] += nphi * D[m].real
                        elif k == nf - 1:
                            Xp[:, nf - 1] += nphi * D[m].real
                        elif k < nf - 1:
                            Xp[:, k] += (0.5 * nphi) * D[m]
                        else:
                            Xp[:, nphi - k] += (0.5 * nphi) * np.conj(D[m])
                out = _sp_irfft(Xp, n=nphi, axis=-1).T
                T[sn:sn + nphi, :] = out[:, :B]; T[ss:ss + nphi, :] = out[:, B:]
        return T

    def map2alm_raw_batch(self, T, lmax_out=40):
        B = T.shape[1]
        Gr = np.empty((self.nrings, lmax_out + 1, B), dtype=np.float64)
        Gi = np.empty((self.nrings, lmax_out + 1, B), dtype=np.float64)
        nphi_eq = self.nphi_eq; eq_slice = slice(self.eq_r0, self.eq_r1); n_eq = self.eq_r1 - self.eq_r0
        s0 = int(self.start_ring[self.eq_r0]); s1 = int(self.start_ring[self.eq_r1 - 1]) + nphi_eq
        T_eq = T[s0:s1, :].T.reshape(B, n_eq, nphi_eq)
        G_eq = np.transpose(_sp_rfft(T_eq, axis=-1)[:, :, :lmax_out + 1], (1, 2, 0)) * self.phase_r_a_conj[eq_slice, :lmax_out + 1, None]
        Gr[eq_slice] = G_eq.real; Gi[eq_slice] = G_eq.imag
        nphi_fft_thr = max(96, 2 * lmax_out + 2)
        for r in range(self.nside - 1):
            nphi = int(self.nphi_ring[r])
            rs = self.nrings - 1 - r
            sn = int(self.start_ring[r]); ss = int(self.start_ring[rs])
            tb = np.hstack((T[sn:sn + nphi, :], T[ss:ss + nphi, :]))
            if nphi < nphi_fft_thr:
                Er = self.polar_Er_a[r][:lmax_out + 1, :]; Ei = self.polar_Ei_a[r][:lmax_out + 1, :]
                gr = Er @ tb; gi = Ei @ tb
                Gr[r] = gr[:, :B]; Gr[rs] = gr[:, B:]
                Gi[r] = gi[:, :B]; Gi[rs] = gi[:, B:]
            else:
                G_ns = _sp_rfft(tb.T, axis=-1)[:, :lmax_out + 1].T * self.phase_r_a_conj[r, :lmax_out + 1, None]
                Gr[r] = G_ns[:, :B].real; Gr[rs] = G_ns[:, B:].real
                Gi[r] = G_ns[:, :B].imag; Gi[rs] = G_ns[:, B:].imag
        nh = self.nhalf
        Gpr = Gr[:nh].copy(); Gpr[:-1] += Gr[nh:][::-1]
        Gpi = Gi[:nh].copy(); Gpi[:-1] += Gi[nh:][::-1]
        Gmr = Gr[:nh].copy(); Gmr[:-1] -= Gr[nh:][::-1]; Gmr[-1] = 0.0
        Gmi = Gi[:nh].copy(); Gmi[:-1] -= Gi[nh:][::-1]; Gmi[-1] = 0.0
        out = []
        for m in range(lmax_out + 1):
            le = self.l_even_a[m]; me = le <= lmax_out
            if np.any(me):
                PeT = self.P_even_T[m][me]
                aer, aei = PeT @ Gpr[:, m, :], PeT @ Gpi[:, m, :]
            else:
                aer = aei = None
            lo = self.l_odd_a[m]; mo = lo <= lmax_out
            if np.any(mo):
                PoT = self.P_odd_T[m][mo]
                aor, aoi = PoT @ Gmr[:, m, :], PoT @ Gmi[:, m, :]
            else:
                aor = aoi = None
            out.append((le[me], aer, aei, lo[mo], aor, aoi))
        return out

    def map2alm_Cl_batch(self, T, lmax_out=40):
        B = T.shape[1]
        raw = self.map2alm_raw_batch(T, lmax_out=lmax_out)
        Cl = np.zeros((B, lmax_out + 1), dtype=np.float64)
        dO2 = self.dOmega * self.dOmega
        for m in range(lmax_out + 1):
            w_m = dO2 if m == 0 else 2.0 * dO2
            le, aer, aei, lo, aor, aoi = raw[m]
            if aer is not None:
                Cl[:, le] += (w_m * (aer * aer + aei * aei)).T
            if aor is not None:
                Cl[:, lo] += (w_m * (aor * aor + aoi * aoi)).T
        Cl /= (2.0 * np.arange(lmax_out + 1) + 1.0)[None, :]
        return Cl

    def map2alm_Cl_batch_dual_md(self, Tm2, c1, cc, aX1, aXc, lmax_out=40):
        B2 = Tm2.shape[1]
        B = B2 // 2
        raw = self.map2alm_raw_batch(Tm2, lmax_out=lmax_out)
        Cl = np.zeros((B2, lmax_out + 1), dtype=np.float64)
        dO2 = self.dOmega * self.dOmega
        for m in range(lmax_out + 1):
            w_m = dO2 if m == 0 else 2.0 * dO2
            le, aer, aei, lo, aor, aoi = raw[m]
            _, x1er, x1ei, _, x1or, x1oi = aX1[m]
            _, xcer, xcei, _, xcor, xcoi = aXc[m]
            if aer is not None:
                aer[:, :B] -= x1er @ c1; aei[:, :B] -= x1ei @ c1
                aer[:, B:] -= xcer @ cc; aei[:, B:] -= xcei @ cc
                Cl[:, le] += (w_m * (aer * aer + aei * aei)).T
            if aor is not None:
                aor[:, :B] -= x1or @ c1; aoi[:, :B] -= x1oi @ c1
                aor[:, B:] -= xcor @ cc; aoi[:, B:] -= xcoi @ cc
                Cl[:, lo] += (w_m * (aor * aor + aoi * aoi)).T
        Cl /= (2.0 * np.arange(lmax_out + 1) + 1.0)[None, :]
        return Cl


_SHT_CTX = {}


def _modulate_lowl_exact(a_list, A_l_arr):
    ctx = _SHT_CTX
    n_gl_th = ctx["n_gl_th"]; n_gl_ph = ctx["n_gl_ph"]; lmax_gl = ctx["lmax_gl"]
    lmax_pcl = ctx["lmax_pcl"]; P_gl = ctx["P_gl"]; ndotp_gl = ctx["ndotp_gl"]; w_gl = ctx["w_gl"]
    B = a_list[0].shape[1]
    F_iso = np.zeros((n_gl_th, lmax_gl + 1, B), dtype=np.complex128)
    F_flt = np.zeros((n_gl_th, lmax_gl + 1, B), dtype=np.complex128)
    for m in range(lmax_gl + 1):
        l0 = max(2, m); nl = lmax_gl - l0 + 1
        am = a_list[m][:nl]
        Am = A_l_arr[l0 - 2:lmax_gl - 1][:, None]
        F_iso[:, m, :] = P_gl[m] @ am
        F_flt[:, m, :] = P_gl[m] @ (am * Am)

    def to_grid(F):
        X = np.zeros((B, n_gl_th, n_gl_ph // 2 + 1), dtype=np.complex128)
        X[:, :, 0] = n_gl_ph * F[:, 0, :].real.T
        X[:, :, 1:lmax_gl + 1] = (0.5 * n_gl_ph) * np.transpose(F[:, 1:lmax_gl + 1, :], (2, 0, 1))
        return np.fft.irfft(X, n=n_gl_ph, axis=-1)

    T_mod = to_grid(F_iso) + ndotp_gl[None, :, :] * to_grid(F_flt)
    G = np.fft.rfft(T_mod, axis=-1)[:, :, :lmax_pcl + 1] * (2.0 * np.pi / n_gl_ph)
    G = np.transpose(G, (1, 2, 0))
    a_out = []
    for m in range(lmax_pcl + 1):
        l0 = max(2, m); nl = lmax_pcl - l0 + 1
        am_std = (P_gl[m][:, :nl] * w_gl[:, None]).T @ G[:, m, :]
        a_out.append(am_std.real.astype(np.complex128) if m == 0 else 2.0 * am_std)
    return a_out


def _fullres_worker(args):
    base_seed, batch_ids, A_l_arr, Cl_mult_arr, is_modulated, lv_cal, topo_Lfac, topo_rot_mode = args
    ctx = _SHT_CTX
    sht = ctx["sht"]; lmax = ctx["lmax"]; lmax_pcl = ctx["lmax_pcl"]; lmax16 = ctx["lmax16"]
    Cl_TT = ctx["Cl_TT"]; w_beam = ctx["w_beam"]; inv_w2_40 = ctx["inv_w2_40"]
    mask_1pct = ctx["mask_1pct"]; mask_com = ctx["mask_com"]
    P_both_md = ctx["P_both_md"]; aX1_md = ctx["aX1_md"]; aXc_md = ctx["aXc_md"]
    Minv_1pct = ctx["Minv_1pct"]; Minv_com = ctx["Minv_com"]; I40 = ctx["I40"]
    Dc = ctx["Dc"]; D_diff_both = ctx["D_diff_both"]; D_only1 = ctx["D_only1"]
    both_idx = ctx["both_idx"]; only1_idx = ctx["only1_idx"]; n_d1_rows = ctx["n_d1_rows"]
    invN1 = ctx["invN1"]; invNc = ctx["invNc"]
    pinv1 = ctx["pinv1"]; pinvc = ctx["pinvc"]; ndotp_128 = ctx["ndotp_128"]
    Y16_n_full = ctx["Y16_n_full"]; idx16_1pct = ctx["idx16_1pct"]; idx16_com = ctx["idx16_com"]
    el40 = ctx["el40"]; fac27 = ctx["fac27"]; ev27 = ctx["ev27"]; od27 = ctx["od27"]
    topo_idx_map = ctx["topo_idx_map"]; U_blocks_15 = ctx["U_blocks_15"]

    B = 50
    B_sub = 10
    n_batches = len(batch_ids)
    n_skies = n_batches * B
    std_raw = np.sqrt(Cl_TT * Cl_mult_arr)
    is_const_dm = bool(is_modulated and np.all(A_l_arr == A_l_arr[0]))
    lmax_dm = int(np.max(np.nonzero(A_l_arr != 0.0)[0]) + 2) if (is_modulated and not is_const_dm and np.any(A_l_arr != 0.0)) else lmax
    not_mask_1pct = ~mask_1pct
    not_mask_com = ~mask_com
    Tm2 = np.empty((sht.npix, 2 * B_sub), dtype=np.float64)
    T_both32 = np.empty((sht.npix, 2 * B_sub), dtype=np.float32)
    s1_both = np.empty((n_d1_rows, 2 * B_sub), dtype=np.float64)

    S12_fs = np.empty(n_skies); S12_1p = np.empty(n_skies); S12_cm = np.empty(n_skies)
    SQO = np.empty(n_skies); cosTh2 = np.empty(n_skies); R27_1p = np.empty(n_skies)
    sig16_fs = np.empty(n_skies); sig16_1p = np.empty(n_skies); sig16_cm = np.empty(n_skies)
    lv1_store = np.empty((n_d1_rows, n_skies), dtype=np.float64) if lv_cal is None else None
    lvc_store = np.empty((Dc.shape[0], n_skies), dtype=np.float64) if lv_cal is None else None
    ALV_1p = np.empty(n_skies) if lv_cal is not None else None
    ALV_cm = np.empty(n_skies) if lv_cal is not None else None

    R_fixed = None
    if topo_Lfac is not None and isinstance(topo_rot_mode, tuple) and topo_rot_mode[0] == "fixed":
        _, a_f, b_f, g_f = topo_rot_mode
        if abs(a_f) + abs(b_f) + abs(g_f) > 1e-12:
            R_fixed = build_real_wigner_block_diag(15, a_f, b_f, g_f, U_blocks_15)

    s2 = math.sqrt(2.0)
    for ib, bid in enumerate(batch_ids):
        rng = np.random.default_rng(base_seed + bid * 1009)
        s0, s1 = ib * B, (ib + 1) * B
        a_raw, a_b, a_bA = [], [], []
        for m in range(lmax + 1):
            l0 = max(2, m); nl = lmax - l0 + 1
            sd = std_raw[l0 - 2:lmax - 1][:, None]
            wb = w_beam[l0 - 2:lmax - 1][:, None]
            if m == 0:
                ar = (rng.normal(size=(nl, B)) * sd).astype(np.complex128)
            else:
                ar = s2 * (rng.normal(size=(nl, B)) - 1j * rng.normal(size=(nl, B))) * sd
            a_raw.append(ar)
            a_b.append(ar * wb)
            if is_modulated and not is_const_dm:
                a_bA.append(ar * (wb * A_l_arr[l0 - 2:lmax - 1][:, None]))

        # Inject exact topological low-l (l<=15) realization with chosen SO(3) orientation relative to mask
        if topo_Lfac is not None:
            r_topo = rng.normal(size=(B, topo_Lfac.shape[1])) @ topo_Lfac.T  # (B, 252)
            if topo_rot_mode == "random_so3":
                alpha = float(rng.uniform(0.0, 2.0 * np.pi))
                beta = math.acos(float(rng.uniform(-1.0, 1.0)))
                gamma = float(rng.uniform(0.0, 2.0 * np.pi))
                R_rot = build_real_wigner_block_diag(15, alpha, beta, gamma, U_blocks_15)
                r_topo = r_topo @ R_rot.T
            elif R_fixed is not None:
                r_topo = r_topo @ R_fixed.T
            for m in range(16):
                l0 = max(2, m)
                for l in range(l0, 16):
                    row = l - l0
                    if m == 0:
                        val = r_topo[:, topo_idx_map[(l, 0)]].astype(np.complex128)
                    else:
                        val = s2 * (r_topo[:, topo_idx_map[(l, m)]] + 1j * r_topo[:, topo_idx_map[(l, -m)]])
                    a_raw[m][row, :] = val
                    a_b[m][row, :] = val * w_beam[l - 2]

        a_low = _modulate_lowl_exact(a_raw, A_l_arr) if is_modulated else a_raw[:lmax_pcl + 1]
        a2 = np.zeros((B, 3), dtype=np.complex128)
        a2[:, 0] = a_low[0][0].real; a2[:, 1] = 0.5 * a_low[1][0]; a2[:, 2] = 0.5 * a_low[2][0]
        a3 = np.zeros((B, 4), dtype=np.complex128)
        a3[:, 0] = a_low[0][1].real; a3[:, 1] = 0.5 * a_low[1][1]; a3[:, 2] = 0.5 * a_low[2][1]; a3[:, 3] = 0.5 * a_low[3][0]
        sqo, cth2 = batch_SQO_from_a23(a2, a3)
        SQO[s0:s1] = sqo; cosTh2[s0:s1] = cth2

        C_fs = np.zeros((B, lmax_pcl - 1), dtype=np.float64)
        for m in range(lmax_pcl + 1):
            l0 = max(2, m); nl = lmax_pcl - l0 + 1
            am = a_low[m][:nl]
            if m == 0:
                C_fs[:, l0 - 2:lmax_pcl - 1] += (am.real**2).T
            else:
                C_fs[:, l0 - 2:lmax_pcl - 1] += (0.5 * (am.real**2 + am.imag**2)).T
        C_fs /= (2 * el40 + 1)[None, :]
        S12_fs[s0:s1] = np.einsum("bi,ij,bj->b", C_fs, I40, C_fs)

        T16_f = np.zeros((Y16_n_full[0].shape[0], B), dtype=np.float64)
        for m in range(lmax16 + 1):
            l0 = max(2, m); nl = lmax16 - l0 + 1
            T16_f += np.real(Y16_n_full[m] @ a_low[m][:nl])
        sig16_fs[s0:s1] = np.var(T16_f, axis=0)
        sig16_1p[s0:s1] = np.var(T16_f[idx16_1pct], axis=0)
        sig16_cm[s0:s1] = np.var(T16_f[idx16_com], axis=0)

        # Cache-friendly B_sub=10 pixel-space SHT + combined 2-mask map2alm + subset-differenced SpMM
        for k0 in range(0, B, B_sub):
            k1 = k0 + B_sub
            o0, o1 = s0 + k0, s0 + k1
            T128 = sht.syn_batch([arr[:, k0:k1] for arr in a_b])
            if is_const_dm:
                T128 *= (1.0 + float(A_l_arr[0]) * ndotp_128[:, None])
            elif is_modulated:
                T128 += ndotp_128[:, None] * sht.syn_batch([arr[:, k0:k1] for arr in a_bA], lmax_eff=lmax_dm)

            # Combined single-pass masked harmonic monopole/dipole removal & MASTER C_l for both masks (exact by SHT linearity)
            Tm1 = Tm2[:, :B_sub]; Tmc = Tm2[:, B_sub:]
            Tm1[:] = T128; Tm1[not_mask_1pct] = 0.0
            Tmc[:] = T128; Tmc[not_mask_com] = 0.0
            c_both = P_both_md @ T128
            Cl_both = sht.map2alm_Cl_batch_dual_md(Tm2, c_both[:4], c_both[4:], aX1_md, aXc_md, lmax_out=lmax_pcl)[:, 2:]
            Cl_1p = (Cl_both[:B_sub] @ Minv_1pct.T) * inv_w2_40[None, :]
            S12_1p[o0:o1] = np.einsum("bi,ij,bj->b", Cl_1p, I40, Cl_1p)
            D27 = Cl_1p[:, :26] * fac27[None, :]
            R27_1p[o0:o1] = np.mean(D27[:, ev27], axis=1) / np.mean(D27[:, od27], axis=1)
            Cl_cm = (Cl_both[B_sub:] @ Minv_com.T) * inv_w2_40[None, :]
            S12_cm[o0:o1] = np.einsum("bi,ij,bj->b", Cl_cm, I40, Cl_cm)

            # Single-pass float32 SpMM exploiting exact subset mask_com <= mask_1pct (-43% nnz)
            T_both32[:, :B_sub] = T128
            T_both32[:, B_sub:] = T128 * T128
            sc_both = (Dc @ T_both32).astype(np.float64)
            s1_both[both_idx] = sc_both + (D_diff_both @ T_both32).astype(np.float64)
            s1_both[only1_idx] = (D_only1 @ T_both32).astype(np.float64)
            m1 = s1_both[:, :B_sub] * invN1[:, None]; lv1 = s1_both[:, B_sub:] * invN1[:, None] - m1 * m1
            mc = sc_both[:, :B_sub] * invNc[:, None]; lvc = sc_both[:, B_sub:] * invNc[:, None] - mc * mc
            if lv_cal is None:
                lv1_store[:, o0:o1] = lv1
                lvc_store[:, o0:o1] = lvc
            else:
                (mu1, w1, wb1), (muc, wc, wbc) = lv_cal
                ALV_1p[o0:o1] = np.linalg.norm(pinv1[1:4] @ ((wb1 / w1)[:, None] * (lv1 - mu1[:, None]) / mu1[:, None]), axis=0)
                ALV_cm[o0:o1] = np.linalg.norm(pinvc[1:4] @ ((wbc / wc)[:, None] * (lvc - muc[:, None]) / muc[:, None]), axis=0)

    return (S12_fs, S12_1p, S12_cm, SQO, cosTh2, R27_1p, sig16_fs, sig16_1p, sig16_cm, lv1_store, lvc_store, ALV_1p, ALV_cm)


def run_fullres_ensemble(N_tot, A_l_arr, Cl_mult_arr, is_modulated, lv_cal, base_seed, topo_Lfac=None, topo_rot_mode=None, n_workers=12, executor=None):
    assert N_tot % 50 == 0
    n_batches = N_tot // 50
    nw = min(n_workers, n_batches)
    splits = [list(arr) for arr in np.array_split(np.arange(n_batches), nw)]
    tasks = [(base_seed, b_ids, A_l_arr, Cl_mult_arr, is_modulated, lv_cal, topo_Lfac, topo_rot_mode) for b_ids in splits]
    if executor is not None:
        outs = list(executor.map(_fullres_worker, tasks))
    else:
        with ProcessPoolExecutor(max_workers=nw, mp_context=get_mp_context()) as ex:
            outs = list(ex.map(_fullres_worker, tasks))
    res = {}
    keys = ["S12_fs", "S12_1p", "S12_cm", "SQO", "cosTh2", "R27_1p", "sig16_fs", "sig16_1p", "sig16_cm"]
    for idx, k in enumerate(keys):
        res[k] = np.concatenate([o[idx] for o in outs])
    if lv_cal is None:
        lv1_all = np.hstack([o[9] for o in outs])
        lvc_all = np.hstack([o[10] for o in outs])
        pinv1, pinvc = _SHT_CTX["pinv1"], _SHT_CTX["pinvc"]

        def cal_lv(lv_all, pinv):
            mu = np.mean(lv_all, axis=1)
            rel = (lv_all - mu[:, None]) / mu[:, None]
            w = np.mean(rel * rel, axis=1)
            wb = float(np.mean(w))
            ALV = np.linalg.norm(pinv[1:4] @ ((wb / w)[:, None] * rel), axis=0)
            return ALV, (mu, w, wb)

        res["ALV_1p"], c1 = cal_lv(lv1_all, pinv1)
        res["ALV_cm"], cc = cal_lv(lvc_all, pinvc)
        return res, (c1, cc)
    res["ALV_1p"] = np.concatenate([o[11] for o in outs])
    res["ALV_cm"] = np.concatenate([o[12] for o in outs])
    return res, lv_cal


def _thm1_mc_worker(args):
    seed, G, N_sqo = args
    rng = np.random.default_rng(seed)
    ev, V = np.linalg.eigh(G)
    x = rng.normal(size=(N_sqo, 12)) @ (V * np.sqrt(np.maximum(ev, 0.0))[None, :]).T
    return float(np.mean(batch_SQO_from_real12(x) >= 0.8048))


_THM3_CTX = {}


def _thm3_rho_worker(rho):
    ctx = _THM3_CTX
    alm23 = ctx["alm23_base"] + rho * ctx["f_unit"][None, :]
    C_all = np.column_stack([np.mean(alm23[:, :5]**2, axis=1), np.mean(alm23[:, 5:]**2, axis=1), ctx["C_hi_base"]])
    S12 = np.einsum("ni,ij,nj->n", C_all, ctx["I40"], C_all)
    SQO = batch_SQO_from_real12(alm23)
    return rho, float(np.mean(S12)), float(np.mean(SQO >= 0.8048)), float(np.mean(S12 <= 5965.0)), float(np.mean((SQO >= 0.8048) & (S12 <= 5965.0)))


def _topo_combined_worker(task):
    kind, payload = task
    if kind == "hi":
        return ("hi", _eval_high_l_topo_diag(payload))
    return ("lo", _eval_one_topology(payload))


def _model_chunk_worker(args):
    tag, chunk_idx, worker_args = args
    return tag, chunk_idx, _fullres_worker(worker_args)


# =============================================================================
# MAIN VERIFICATION DRIVER
# =============================================================================
def main():
    t_all = time.time()
    n_workers = effective_cpu_count()
    print("=" * 108, flush=True)
    print(f"PC-002769 VERIFICATION SUITE: LARGE-ANGLE CMB ANOMALIES (workers={n_workers})", flush=True)
    print("=" * 108, flush=True)

    th_TT, th_TE, th_EE, obs_TT, obs_EE, obs_TE = load_embedded_planck()
    mask_1pct, mask_com, mask16_1pct, mask16_com, north_ecl16 = load_published_masks()
    print(f"[0] Embedded Planck 2018 PLA spectra verified (SHA-256={PLANCK_PLA_SHA256[:16]}...).", flush=True)
    print(
        f"    Published masks loaded & verified (SHA-256={PUBLISHED_MASKS_SHA256[:16]}...): "
        f"N128 masked 1%={(1-mask_1pct.mean())*100:.2f}%, com={(1-mask_com.mean())*100:.2f}%; "
        f"N16 masked 1%={(1-mask16_1pct.mean())*100:.2f}%, com={(1-mask16_com.mean())*100:.2f}% "
        f"(f_sky={mask16_com.mean()*100:.2f}%, north_unmasked={(mask16_com & north_ecl16).mean()*100:.2f}%).",
        flush=True,
    )

    # -------------------------------------------------------------------------
    # MODULE 1: First-Principles Boltzmann (T, E) + IR-Cutoff Polarization Test
    # -------------------------------------------------------------------------
    t1 = time.time()
    lmax_b = 15
    lmax_hi = 24
    k_vals, Pk, ells_hi, Delta_T_hi, Delta_E_hi, chi_LSS, chi_reio = build_transfer_functions(
        lmax=lmax_hi, n_k=220, k_max=0.018, n_workers=min(8, n_workers)
    )
    ells_b = ells_hi[:lmax_b - 1]
    Delta_T = Delta_T_hi[:lmax_b - 1]
    Delta_E = Delta_E_hi[:lmax_b - 1]
    L_LSS = 2.0 * chi_LSS
    ratio_reio = chi_reio / chi_LSS
    cTT_0 = np.array([4.0 * np.pi * np.trapezoid((Pk / k_vals) * Delta_T[i]**2, k_vals) for i in range(len(ells_b))])
    cTE_0 = np.array([4.0 * np.pi * np.trapezoid((Pk / k_vals) * Delta_T[i] * Delta_E[i], k_vals) for i in range(len(ells_b))])
    cEE_0 = np.array([4.0 * np.pi * np.trapezoid((Pk / k_vals) * Delta_E[i]**2, k_vals) for i in range(len(ells_b))])
    cTT_0_hi = np.array([4.0 * np.pi * np.trapezoid((Pk / k_vals) * Delta_T_hi[i]**2, k_vals) for i in range(len(ells_hi))])
    fac_b = ells_b * (ells_b + 1) / (2.0 * np.pi)
    rel_TT_err = np.max(np.abs(cTT_0 * fac_b - th_TT[:lmax_b - 1]) / th_TT[:lmax_b - 1])
    rel_EE_bump = np.max(np.abs(cEE_0[:5] * fac_b[:5] - th_EE[:5]) / th_EE[:5])
    assert rel_TT_err < 0.035, f"Boltzmann TT mismatch: {rel_TT_err}"
    assert rel_EE_bump < 0.05, f"Boltzmann EE bump mismatch: {rel_EE_bump}"

    print(f"\n[1] COUPLED LINEAR BOLTZMANN (T, E) & IR-CUTOFF POLARIZATION TEST ({time.time()-t1:.2f}s)", flush=True)
    print(f"    chi_LSS={chi_LSS:.1f} Mpc, chi_reio={chi_reio:.1f} Mpc, chi_reio/chi_LSS={ratio_reio:.4f}", flush=True)
    print(f"    Max rel err vs Planck 2018 PLA: TT(l=2..15)={rel_TT_err*100:.2f}%, EE_reio(l=2..6)={rel_EE_bump*100:.2f}%", flush=True)

    I15 = compute_I_matrix(lmax_b, mu=0.5)
    I10 = compute_I_matrix(10, mu=0.5)
    el10 = np.arange(2, 11)
    spin_fac = (el10 + 2) * (el10 + 1) * el10 * (el10 - 1)
    I10_Ehat = I10 * np.outer(spin_fac, spin_fac)

    rng_ir = np.random.default_rng(777)
    N_ir = 50000
    C0_E_mc = np.column_stack([rng_ir.chisquare(2 * l + 1, size=N_ir) * cEE_0[i] / (2 * l + 1) for i, l in enumerate(el10)])
    q05_Eh = float(np.quantile(np.einsum("ni,ij,nj->n", C0_E_mc, I10_Ehat, C0_E_mc), 0.005))
    es12_E0 = float(cEE_0[:9] @ I10_Ehat @ cEE_0[:9] + np.sum((2.0 / (2 * el10 + 1)) * cEE_0[:9]**2 * np.diag(I10_Ehat)))
    D_EE_obs, sig_EE_obs = obs_EE[:7, 0], obs_EE[:7, 1]
    D_TE_obs, sig_TE_obs = obs_TE[:7, 0], obs_TE[:7, 1]

    def dkl_iso_TE(cT, cTE, cE):
        dT = dE = dTE = 0.0
        for i, l in enumerate(ells_b):
            m = 2 * l + 1
            rT = cT[i] / cTT_0[i]; dT += 0.5 * m * (rT - 1.0 - math.log(rT))
            rE = cE[i] / cEE_0[i]; dE += 0.5 * m * (rE - 1.0 - math.log(rE))
            C = np.array([[cT[i], cTE[i]], [cTE[i], cE[i]]])
            C0 = np.array([[cTT_0[i], cTE_0[i]], [cTE_0[i], cEE_0[i]]])
            M = np.linalg.solve(C0, C)
            dTE += 0.5 * m * (np.trace(M) - 2.0 - math.log(max(float(np.linalg.det(M)), 1e-30)))
        return dT, dE, dTE

    print(f"    {'IR model':21s} | {'C2T/0':>5s} {'C3T/0':>5s} {'C2E/0':>5s} {'C3E/0':>5s} | {'p(S12<6k)':>9s} {'E[SEh]/0':>8s} {'p(SEh)':>7s} | {'dchi2_E':>7s} {'dchi2_TE':>8s} | {'DKL_T':>5s} {'DKL_E':>5s} {'DKL_TE':>6s}", flush=True)
    print("    " + "-" * 116, flush=True)
    chi2_0_E = chi2_0_TE = None
    ir_mult_325 = np.ones(255, dtype=np.float64)
    for label, W_fn in [
        ("LCDM (no cutoff)",      lambda k: np.ones_like(k)),
        ("Step k_min=2.0e-4",     lambda k: (k >= 2.0e-4).astype(float)),
        ("Step k_min=2.5e-4",     lambda k: (k >= 2.5e-4).astype(float)),
        ("Step k_min=3.0e-4",     lambda k: (k >= 3.0e-4).astype(float)),
        ("Step k_min=3.25e-4",    lambda k: (k >= 3.25e-4).astype(float)),
        ("Step k_min=3.5e-4",     lambda k: (k >= 3.5e-4).astype(float)),
        ("Step k_min=4.0e-4",     lambda k: (k >= 4.0e-4).astype(float)),
        ("Step k_min=5.0e-4",     lambda k: (k >= 5.0e-4).astype(float)),
        ("Contaldi kc=3e-4,q=3",  lambda k: 1.0 - np.exp(-(k / 3.0e-4)**3)),
        ("Contaldi kc=4e-4,q=3",  lambda k: 1.0 - np.exp(-(k / 4.0e-4)**3)),
    ]:
        W = W_fn(k_vals)
        cT = np.array([4.0 * np.pi * np.trapezoid((Pk * W / k_vals) * Delta_T[i]**2, k_vals) for i in range(len(ells_b))])
        cTE = np.array([4.0 * np.pi * np.trapezoid((Pk * W / k_vals) * Delta_T[i] * Delta_E[i], k_vals) for i in range(len(ells_b))])
        cE = np.array([4.0 * np.pi * np.trapezoid((Pk * W / k_vals) * Delta_E[i]**2, k_vals) for i in range(len(ells_b))])
        if label == "Step k_min=3.25e-4":
            ir_mult_325[:len(ells_b)] = cT / cTT_0
        Cs = np.column_stack([rng_ir.chisquare(2 * l + 1, size=N_ir) * cT[i] / (2 * l + 1) for i, l in enumerate(ells_b)])
        p6k = float(np.mean(np.einsum("ni,ij,nj->n", Cs, I15, Cs) <= 5965.0))
        es_E = float(cE[:9] @ I10_Ehat @ cE[:9] + np.sum((2.0 / (2 * el10 + 1)) * cE[:9]**2 * np.diag(I10_Ehat)))
        CmE = np.column_stack([rng_ir.chisquare(2 * l + 1, size=N_ir) * cE[i] / (2 * l + 1) for i, l in enumerate(el10)])
        p_eh = float(np.mean(np.einsum("ni,ij,nj->n", CmE, I10_Ehat, CmE) <= q05_Eh))
        D_EE_mod = th_EE[:7] * (cE[:7] / cEE_0[:7])
        D_TE_mod = th_TE[:7] * (cTE[:7] / cTE_0[:7])
        chi2_E = float(np.sum(((D_EE_obs - D_EE_mod) / sig_EE_obs)**2))
        chi2_TE = float(np.sum(((D_TE_obs - D_TE_mod) / sig_TE_obs)**2))
        if chi2_0_E is None:
            chi2_0_E, chi2_0_TE = chi2_E, chi2_TE
        dT, dE, dTE = dkl_iso_TE(cT, cTE, cE)
        print(f"    {label:21s} | {cT[0]/cTT_0[0]:5.3f} {cT[1]/cTT_0[1]:5.3f} {cE[0]/cEE_0[0]:5.3f} {cE[1]/cEE_0[1]:5.3f} | {p6k:9.4f} {es_E/es12_E0:8.3f} {p_eh:7.4f} | {chi2_E-chi2_0_E:+7.2f} {chi2_TE-chi2_0_TE:+8.2f} | {dT:5.2f} {dE:5.2f} {dTE:6.2f}", flush=True)

    # -------------------------------------------------------------------------
    # MODULE 2: Exact Analytical Theorems 1 & 3, Multipole Variance Budgets, & Pol KL
    # -------------------------------------------------------------------------
    t2 = time.time()
    print(f"\n[2] ANALYTICAL THEOREMS 1 & 3, MULTIPOLE VARIANCE BUDGETS, & 3D POLARIZATION KL", flush=True)
    lmax_40 = 40
    el40 = np.arange(2, lmax_40 + 1)
    Cl_TT40 = th_TT[:lmax_40 - 1] * (2.0 * np.pi / (el40 * (el40 + 1)))
    I40 = compute_I_matrix(lmax_40, mu=0.5)

    # Exact multipole-band contribution breakdown for S_1/2, sigma_16^2, and 8-deg disk sigma_8^2
    ells_256 = np.arange(2, 257)
    Cl_TT_256 = th_TT[:255] * (2.0 * np.pi / (ells_256 * (ells_256 + 1)))
    sig_60 = math.radians(1.0) / math.sqrt(8.0 * math.log(2.0))
    theta_pix128 = math.sqrt(4.0 * np.pi / (12 * 128 * 128))
    w_beam = np.exp(-0.5 * ells_256 * (ells_256 + 1) * (sig_60**2 + theta_pix128**2 / 12.0))
    c8 = math.cos(math.radians(8.0))
    Wl_8 = np.array([(eval_legendre(l - 1, c8) - eval_legendre(l + 1, c8)) / ((2 * l + 1) * (1.0 - c8)) for l in ells_256])
    sig8_contrib = ((2 * ells_256 + 1) / (4.0 * np.pi)) * (Cl_TT_256 * w_beam**2) * (1.0 - Wl_8**2)
    E_sig8_tot = float(np.sum(sig8_contrib))
    f_sig8_15 = float(np.sum(sig8_contrib[ells_256 <= 15]) / E_sig8_tot)
    f_sig8_24 = float(np.sum(sig8_contrib[ells_256 <= 24]) / E_sig8_tot)
    f_sig8_64 = float(np.sum(sig8_contrib[ells_256 <= 64]) / E_sig8_tot)

    sig_640 = math.radians(640.0 / 60.0) / math.sqrt(8.0 * math.log(2.0))
    theta_pix16 = math.sqrt(4.0 * np.pi / (12 * 16 * 16))
    w16_256 = np.exp(-0.5 * ells_256 * (ells_256 + 1) * (sig_640**2 + theta_pix16**2 / 12.0))
    sig16_contrib = ((2 * ells_256 + 1) / (4.0 * np.pi)) * Cl_TT_256 * w16_256**2
    f_sig16_15 = float(np.sum(sig16_contrib[ells_256 <= 15]) / np.sum(sig16_contrib))

    ES12_0 = float(Cl_TT40 @ I40 @ Cl_TT40 + np.sum((2.0 / (2 * el40 + 1)) * Cl_TT40**2 * np.diag(I40)))
    ES12_15 = float(Cl_TT40[:14] @ I15 @ Cl_TT40[:14] + np.sum((2.0 / (2 * ells_b + 1)) * Cl_TT40[:14]**2 * np.diag(I15)))
    print(
        f"    Multipole budget (l<=15 share): E[S12(l<=15)]/E[S12(l<=40)]={ES12_15/ES12_0*100:.2f}%, "
        f"sigma_16^2={f_sig16_15*100:.2f}%, 8-deg disk E[sigma_8^2]={f_sig8_15*100:.2f}% "
        f"(l<=24: {f_sig8_24*100:.2f}%, l<=64: {f_sig8_64*100:.2f}%, l=16..256: {(1-f_sig8_15)*100:.2f}%; total={E_sig8_tot:.1f} uK^2)",
        flush=True,
    )

    def f_cg(l, m):
        return 0.0 if abs(m) > l else math.sqrt(((l + 1)**2 - m**2) / ((2 * l + 1) * (2 * l + 3)))

    for l_chk in (2, 3, 10, 40):
        s_cg = sum(f_cg(l_chk, m)**2 for m in range(-l_chk, l_chk + 1))
        assert abs(s_cg - (l_chk + 1) / 3.0) < 1e-14

    def dm_cov_23(Af):
        G = np.zeros((12, 12))
        C2, C3, C4 = Cl_TT40[0], Cl_TT40[1], Cl_TT40[2]
        A2, A3, A4 = float(Af(2)), float(Af(3)), float(Af(4))
        idx2 = {0: [0], 1: [1, 2], 2: [3, 4]}
        idx3 = {0: [5], 1: [6, 7], 2: [8, 9], 3: [10, 11]}
        for m in range(4):
            f2, f3 = f_cg(2, m), f_cg(3, m)
            v33 = C3 + (f2 * A2)**2 * C2 + (f3 * A4)**2 * C4
            for j in idx3[m]:
                G[j, j] = v33
            if m <= 2:
                v22 = C2 + (f2 * A3)**2 * C3
                v23 = f2 * (A2 * C2 + A3 * C3)
                for i, j in zip(idx2[m], idx3[m]):
                    G[i, i] = v22; G[i, j] = v23; G[j, i] = v23
        return G

    G_chk = dm_cov_23(lambda l: 0.240 * (5.0 / l)**0.93)
    Dsh_analytic = shape_kl_23(G_chk)[0]
    res_opt = minimize(
        lambda x: kl_div_gauss(G_chk, np.diag(np.repeat([math.exp(x[0]), math.exp(x[1])], [5, 7]))),
        [math.log(Cl_TT40[0]), math.log(Cl_TT40[1])],
        method="BFGS",
        options={"gtol": 1e-12},
    )
    assert abs(Dsh_analytic - res_opt.fun) < 1e-11, f"Shape-KL opt mismatch: {Dsh_analytic} vs {res_opt.fun}"
    print(f"    Theorem 1 identity check: |D_sh_analytic - inf_{{s2,s3}} D_KL| = {abs(Dsh_analytic - res_opt.fun):.2e} (verified < 1e-11)", flush=True)

    rng_t = np.random.default_rng(12345)
    N_sqo = 100000
    C_full41 = th_TT[:lmax_40] * (2.0 * np.pi / (np.arange(2, lmax_40 + 2) * np.arange(3, lmax_40 + 3)))

    print(f"    {'DM Model (Theorem 1)':24s} | {'A2':>5s} {'A3':>5s} | {'D_sh23':>6s} {'I23':>6s} | {'pmax_KL':>8s} {'MC p(SQO)':>9s} | {'dE[S12]%':>8s}", flush=True)
    print("    " + "-" * 92, flush=True)
    dm_table = [
        ("Isotropic null",          lambda l: 0.0),
        ("Const DM A=0.07",         lambda l: 0.07),
        ("Sanyal26 A(10)=.086,.30", lambda l: 0.086 * (10.0 / l)**0.30),
        ("MC19 BF A(5)=.172,.59",   lambda l: 0.172 * (5.0 / l)**0.59),
        ("MC19 Mean A(5)=.240,.93", lambda l: 0.240 * (5.0 / l)**0.93),
        ("Strong A=0.50",           lambda l: 0.50),
        ("Extreme A=0.80",          lambda l: 0.80),
        ("Maximal A=1.00",          lambda l: 1.00),
    ]
    dm_covs = [dm_cov_23(Af) for _, Af in dm_table]
    with ProcessPoolExecutor(max_workers=min(n_workers, len(dm_table)), mp_context=get_mp_context()) as ex:
        p_mc_list = list(ex.map(_thm1_mc_worker, [(12345 + i * 97, dm_covs[i], N_sqo) for i in range(len(dm_table))]))
    p_sqo_null_100k = p_mc_list[0]
    def dm_exact_ES12(Af):
        """Exact full-sky E[S_1/2] under dipolar modulation via full block-tridiagonal Wick covariance."""
        A_arr = np.array([float(Af(l)) for l in range(2, lmax_40 + 2)])
        n40 = lmax_40 - 1
        C_mean = np.zeros(n40)
        Cov_C = np.zeros((n40, n40))
        for m in range(lmax_40 + 1):
            w_m = 1.0 if m == 0 else 2.0
            l0 = max(2, m)
            nl = lmax_40 - l0 + 1
            if nl <= 0:
                continue
            l_in0 = max(2, l0 - 1)
            nl_in = (lmax_40 + 1) - l_in0 + 1
            M = np.zeros((nl, nl_in))
            for i in range(nl):
                l = l0 + i
                j_eq = l - l_in0
                M[i, j_eq] = 1.0
                if l - 1 >= l_in0:
                    M[i, j_eq - 1] = math.sqrt((l * l - m * m) / ((2 * l - 1) * (2 * l + 1))) * A_arr[l - 3]
                M[i, j_eq + 1] = math.sqrt(((l + 1)**2 - m * m) / ((2 * l + 1) * (2 * l + 3))) * A_arr[l - 1]
            sl_in = slice(l_in0 - 2, lmax_40)
            Sig = (M * C_full41[sl_in][None, :]) @ M.T
            sl_out = slice(l0 - 2, lmax_40 - 1)
            C_mean[sl_out] += w_m * np.diag(Sig)
            Cov_C[sl_out, sl_out] += 2.0 * w_m * (Sig * Sig)
        deg = 2.0 * el40 + 1.0
        C_mean /= deg
        Cov_C /= np.outer(deg, deg)
        return C_mean, float(C_mean @ I40 @ C_mean + np.sum(I40 * Cov_C))

    for idx_d, (name, Af) in enumerate(dm_table):
        G = dm_covs[idx_d]
        Dsh, D2, D3, I23 = shape_kl_23(G)
        pmax = pmax_from_kl(0.00092, Dsh)
        p_mc = p_mc_list[idx_d]
        if name != "Isotropic null":
            assert p_mc <= pmax + 5e-4, f"KL bound violated for {name}: {p_mc} > {pmax}"
        Cm = np.array([
            C_full41[i] + ((l * Af(l - 1)**2 * C_full41[i - 1] if l >= 3 else 0.0) + (l + 1) * Af(l + 1)**2 * C_full41[i + 1]) / (3.0 * (2 * l + 1))
            for i, l in enumerate(el40)
        ])
        C_mean_ex, es_dm = dm_exact_ES12(Af)
        assert np.max(np.abs(C_mean_ex - Cm)) < 1e-13 * np.max(Cm), f"C_mean mismatch for {name}"
        if name == "Isotropic null":
            assert abs(es_dm - ES12_0) < 1e-10 * ES12_0
        assert es_dm >= ES12_0 - 1e-9
        print(f"    {name:24s} | {Af(2):5.3f} {Af(3):5.3f} | {Dsh:6.4f} {I23:6.4f} | {pmax:8.5f} {p_mc:9.5f} | {(es_dm/ES12_0 - 1)*100:+7.2f}%", flush=True)
    # Explicit counterexample showing E[C_l^mod] >= C_l does NOT imply E[S_1/2] >= E[S_1/2^iso] for arbitrary localized A_l
    _, es_dm_ce = dm_exact_ES12(lambda l: 0.3 if l == 5 else 0.0)
    ce_pct = (es_dm_ce / ES12_0 - 1.0) * 100.0
    assert ce_pct < -0.05, f"Expected negative dE[S12] for localized A_5=0.3 counterexample, got {ce_pct}%"
    print(f"    Localized-l counterexample (A_l = 0.3 delta_{{l,5}}): exact dE[S12] = {ce_pct:+.4f}% < 0 (monotonicity restricted to C_l)", flush=True)

    # Theorem 3: Exact Additive-Template S_1/2 Trade-Off Theorem
    g_vec = I40 @ Cl_TT40
    d_vec = (2.0 / (2 * el40 + 1)) * np.diag(I40) * Cl_TT40
    lin_vec = g_vec + d_vec
    assert lin_vec[0] > 0.0 and lin_vec[1] > 0.0
    res_qp = minimize(
        lambda c: float(c @ I40 @ c + 2.0 * (lin_vec @ c)),
        np.zeros(len(el40)),
        jac=lambda c: 2.0 * (I40 @ c + lin_vec),
        bounds=[(0.0, None)] * len(el40),
        method="L-BFGS-B",
        options={"ftol": 1e-15, "gtol": 1e-12},
    )
    min_rel_pct = 100.0 * res_qp.fun / ES12_0
    assert -12.0 < min_rel_pct < -11.0
    print(f"\n    Theorem 3 (Additive-Template S_1/2 Trade-Off):", flush=True)
    print(f"      g2+d2 = {lin_vec[0]:+.2f} > 0, g3+d3 = {lin_vec[1]:+.2f} > 0; E[S12_CMB] = {ES12_0:.1f} uK^4", flush=True)
    print(f"      Global convex-QP inf_{{C_fg>=0}} Delta E[S12] = {res_qp.fun:.1f} uK^4 ({min_rel_pct:+.2f}%), requiring unphysical D_16^fg = {res_qp.x[14]*16*17/(2*np.pi):.0f} uK^2", flush=True)

    f_unit = np.zeros(12)
    f_unit[3] = math.sqrt(5.0 * Cl_TT40[0])
    f_unit[10] = math.sqrt(7.0 * Cl_TT40[1])
    sqo_max_f = float(batch_SQO_from_real12(f_unit[None, :])[0])
    assert abs(sqo_max_f - math.sqrt(3.0) / 2.0) < 1e-12
    N_fg = 50000
    alm23_base = rng_t.normal(size=(N_fg, 12)) * np.sqrt(np.repeat([Cl_TT40[0], Cl_TT40[1]], [5, 7]))[None, :]
    C_hi_base = np.column_stack([rng_t.chisquare(2 * l + 1, size=N_fg) * Cl_TT40[l - 2] / (2 * l + 1) for l in range(4, lmax_40 + 1)])
    print(f"      Aligned planar template (S_QO = sqrt(3)/2 = {sqo_max_f:.6f}) Pareto frontier:", flush=True)
    print(f"      {'rho':>5s} | {'E[S12] th':>10s} {'E[S12] MC':>10s} | {'p(SQO>.805)':>11s} {'p(S12<6k)':>10s} {'p(jnt 6k)':>10s}", flush=True)
    _THM3_CTX.update({"alm23_base": alm23_base, "C_hi_base": C_hi_base, "f_unit": f_unit, "I40": I40})
    rho_vals = (0.0, 0.25, 0.50, 0.75, 1.00, 1.50, 2.00, 3.00)
    with ProcessPoolExecutor(max_workers=min(n_workers, len(rho_vals)), mp_context=get_mp_context()) as ex:
        rho_outs = list(ex.map(_thm3_rho_worker, rho_vals))
    _THM3_CTX.clear()
    for rho, es_mc, p_sqo_r, p_s12_r, pj in rho_outs:
        c_fg = np.zeros(len(el40)); c_fg[0] = (rho**2) * Cl_TT40[0]; c_fg[1] = (rho**2) * Cl_TT40[1]
        es_th = ES12_0 + float(c_fg @ I40 @ c_fg + 2.0 * (lin_vec @ c_fg))
        assert abs(es_mc - es_th) / es_th < 0.025
        assert pj < 0.0005
        print(f"      {rho:5.2f} | {es_th:10.1f} {es_mc:10.1f} | {p_sqo_r:11.5f} {p_s12_r:10.5f} {pj:10.6f}", flush=True)

    # Exact 3D Super-Horizon Dipolar Modulation Polarization KL (l<=64 and l<=220)
    def dm_kl_TE_fast(A_T_fn, A_E_fn, lmax_k):
        ls = np.arange(2, lmax_k + 2)
        fac = 2.0 * np.pi / (ls * (ls + 1))
        CT = th_TT[:lmax_k] * fac; CTE = th_TE[:lmax_k] * fac; CE = th_EE[:lmax_k] * fac
        AT = np.array([A_T_fn(l) for l in ls]); AE = np.array([A_E_fn(l) for l in ls])
        dT = dE = dTE = 0.0
        for m in range(lmax_k + 1):
            w_m = 1.0 if m == 0 else 2.0
            l0 = max(2, m); nl = lmax_k - l0 + 1
            if nl < 2:
                continue
            l_in0 = max(2, l0 - 1); nl_in = (lmax_k + 1) - l_in0 + 1

            def build_M(A_arr, spin=0):
                M = np.zeros((nl, nl_in))
                for i in range(nl):
                    l = l0 + i; j_eq = l - l_in0
                    M[i, j_eq] = 1.0
                    if l - 1 >= l_in0:
                        s_dn = math.sqrt(l * l - 4.0) / l if spin == 2 else 1.0
                        M[i, j_eq - 1] = s_dn * math.sqrt((l * l - m * m) / ((2 * l - 1) * (2 * l + 1))) * A_arr[l - 3]
                    s_up = math.sqrt((l + 1)**2 - 4.0) / (l + 1) if spin == 2 else 1.0
                    M[i, j_eq + 1] = s_up * math.sqrt(((l + 1)**2 - m * m) / ((2 * l + 1) * (2 * l + 3))) * A_arr[l - 1]
                return M

            MT, ME = build_M(AT, spin=0), build_M(AE, spin=2)
            sl_in = slice(l_in0 - 2, lmax_k); sl_out = slice(l0 - 2, lmax_k - 1)
            SigT = (MT * CT[sl_in][None, :]) @ MT.T
            SigE = (ME * CE[sl_in][None, :]) @ ME.T
            SigTE = (MT * CTE[sl_in][None, :]) @ ME.T
            ct0, ce0, cte0 = CT[sl_out], CE[sl_out], CTE[sl_out]
            dT += w_m * 0.5 * (np.sum(np.diag(SigT) / ct0) - nl - float(np.linalg.slogdet(SigT)[1]) + np.sum(np.log(ct0)))
            dE += w_m * 0.5 * (np.sum(np.diag(SigE) / ce0) - nl - float(np.linalg.slogdet(SigE)[1]) + np.sum(np.log(ce0)))
            det0 = ct0 * ce0 - cte0 * cte0
            tr_all = np.sum((ce0 * np.diag(SigT) + ct0 * np.diag(SigE) - 2.0 * cte0 * np.diag(SigTE)) / det0)
            S_all = np.block([[SigT, SigTE], [SigTE.T, SigE]])
            dTE += w_m * 0.5 * (tr_all - 2 * nl - float(np.linalg.slogdet(S_all)[1]) + np.sum(np.log(det0)))
        return dT, dE, dTE

    print(f"\n    3D Super-Horizon Dipolar Modulation Polarization KL (chi_reio/chi_LSS={ratio_reio:.4f}):", flush=True)
    print(f"    {'DM Model':24s} | {'A_T(200)':>8s} | {'l<=64: D_T':>10s} {'D_E':>6s} {'D_TE':>6s} | {'l<=220: D_T':>11s} {'D_E':>6s} {'D_TE':>6s}", flush=True)
    for name, AT_fn in [
        ("Const DM A=0.07",         lambda l: 0.07),
        ("Cut64 A=0.07 (l<=64)",    lambda l: 0.07 if l <= 64 else 0.0),
        ("Sanyal26 .086(10/l)^.30", lambda l: 0.086 * (10.0 / l)**0.30),
        ("MC19 BF .172(5/l)^.59",   lambda l: 0.172 * (5.0 / l)**0.59),
        ("MC19 Mn .240(5/l)^.93",   lambda l: 0.240 * (5.0 / l)**0.93),
    ]:
        AE_3d = lambda l, f=AT_fn: f(l) * (ratio_reio if l <= 10 else 1.0)
        dT64, dE64, dTE64 = dm_kl_TE_fast(AT_fn, AE_3d, 64)
        dT220, dE220, dTE220 = dm_kl_TE_fast(AT_fn, AE_3d, 220)
        print(f"    {name:24s} | {AT_fn(200):8.4f} | {dT64:10.2f} {dE64:6.2f} {dTE64:6.2f} | {dT220:11.2f} {dE220:6.2f} {dTE220:6.2f}", flush=True)
    print(f"    Module 2 completed in {time.time()-t2:.2f}s.", flush=True)

    # -------------------------------------------------------------------------
    # MODULE 3: Exact COMPACT Part IIa E1-E6 Topology Scan & Theorem 2 + l<=24 Check
    # -------------------------------------------------------------------------
    t3 = time.time()
    k_disc = 0.0055
    lm_list = [(l, m) for l in range(2, lmax_b + 1) for m in range(-l, l + 1)]
    N_lm = len(lm_list)
    lm_l = np.array([x[0] for x in lm_list])
    lm_m = np.array([x[1] for x in lm_list])
    idx_map = {lm: i for i, lm in enumerate(lm_list)}
    U_blocks_15 = {l: build_c2r_block(l) for l in range(2, lmax_b + 1)}
    U_c2r = np.zeros((N_lm, N_lm), dtype=np.complex128)
    pos = 0
    for l in range(2, lmax_b + 1):
        dim = 2 * l + 1
        U_c2r[pos:pos + dim, pos:pos + dim] = U_blocks_15[l]
        pos += dim

    # Verify fast Ylm recurrence vs scipy.special.sph_harm_y
    test_k = np.array([[0.3, -0.7, 0.5], [-0.2, 0.4, -0.8]])
    Yf, _ = _eval_Ylm_star_fast(test_k, lmax_b, idx_map, N_lm)
    th_t = np.arccos(test_k[:, 2] / np.linalg.norm(test_k, axis=1)); ph_t = np.arctan2(test_k[:, 1], test_k[:, 0])
    ylm_err = max(float(np.max(np.abs(Yf[i] - np.conj(sph_harm_y(l, m, th_t, ph_t))))) for i, (l, m) in enumerate(lm_list))
    assert ylm_err < 1e-13

    # Verify real-SH Wigner-D SO(3) orthogonality & exact active rotation
    R_test = build_real_wigner_block_diag(lmax_b, 0.7, 1.1, -0.4, U_blocks_15)
    wigner_orth_err = float(np.max(np.abs(R_test @ R_test.T - np.eye(N_lm))))
    assert wigner_orth_err < 1e-13, f"Wigner-D orthogonality error: {wigner_orth_err}"

    # Exact 16x32 Gauss-Legendre sphere quadrature (integrates l+l'+1 <= 31 to machine precision)
    z_q, w_q = roots_legendre(16)
    ph_q = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
    st_q = np.sqrt(1.0 - z_q**2)
    fib_v = np.column_stack([
        np.outer(st_q, np.cos(ph_q)).ravel(),
        np.outer(st_q, np.sin(ph_q)).ravel(),
        np.outer(z_q, np.ones(32)).ravel(),
    ])
    fib_w = np.outer(w_q / 2.0, np.full(32, 1.0 / 32.0)).ravel()
    Y_fib_c, _ = _eval_Ylm_star_fast(fib_v, lmax_b, idx_map, N_lm)
    _Y_fib_tmp = U_c2r @ Y_fib_c
    assert np.max(np.abs(np.imag(_Y_fib_tmp))) < 1e-13
    Y_fib_r = np.real(_Y_fib_tmp)
    Yb_fib = Y_fib_r * np.exp(-0.5 * lm_l * (lm_l + 1) * sig_640**2)[:, None]

    m_tail = k_vals >= k_disc
    cTT_tail = np.array([4.0 * np.pi * np.trapezoid((Pk[m_tail] / k_vals[m_tail]) * Delta_T[i, m_tail]**2, k_vals[m_tail]) for i in range(len(ells_b))])
    cTE_tail = np.array([4.0 * np.pi * np.trapezoid((Pk[m_tail] / k_vals[m_tail]) * Delta_T[i, m_tail] * Delta_E[i, m_tail], k_vals[m_tail]) for i in range(len(ells_b))])
    cEE_tail = np.array([4.0 * np.pi * np.trapezoid((Pk[m_tail] / k_vals[m_tail]) * Delta_E[i, m_tail]**2, k_vals[m_tail]) for i in range(len(ells_b))])
    CTT0 = np.diag(cTT_0[lm_l - 2]); CTE0 = np.diag(cTE_0[lm_l - 2]); CEE0 = np.diag(cEE_0[lm_l - 2])

    _TOPO_CTX.update({
        "lmax": lmax_b, "L_LSS": L_LSS, "k_disc": k_disc, "k_vals": k_vals,
        "Delta_T": Delta_T, "Delta_E": Delta_E, "ells": ells_b, "lm_l": lm_l, "lm_m": lm_m,
        "idx_map": idx_map, "N_lm": N_lm, "U_c2r": U_c2r,
        "neg_m_idx": np.array([lm_list.index((l, -m)) for (l, m) in lm_list]),
        "cTT_tail": cTT_tail, "cTE_tail": cTE_tail, "cEE_tail": cEE_tail,
        "CTT0": CTT0, "CTE0": CTE0, "CEE0": CEE0, "C_TE0": np.block([[CTT0, CTE0], [CTE0, CEE0]]),
        "cTT_0": cTT_0, "cEE_0": cEE_0, "I15": I15,
        "Yb_fib": Yb_fib, "fib_v": fib_v, "fib_w": fib_w,
    })

    topo_configs = [
        (0,  "E18 (LCDM)",      None, {}),
        (1,  "E1 sub-circ .70", "E1", {"L1": 0.70, "L2": 0.70, "L3": 0.70}),
        (2,  "E1 cubic 1.0",    "E1", {"L1": 1.00, "L2": 1.00, "L3": 1.00}),
        (3,  "E1 slab 1.4/1.0", "E1", {"L1": 1.40, "L2": 1.40, "L3": 1.00}),
        (4,  "E2 on-ax 1.0",    "E2", {"LA": 1.40, "LB": 1.00, "x0": [0.0, 0.0, 0.0]}),
        (5,  "E2 Wyckoff .505", "E2", {"LA": 1.42, "LB": 0.505, "x0": [0.355, 0.355, 0.0]}),
        (6,  "E2 generic .55",  "E2", {"LA": 1.50, "LB": 0.55, "x0": [0.43, 0.27, 0.0]}),
        (7,  "E3 on-ax 1.0",    "E3", {"LA": 1.40, "LB": 1.00, "x0": [0.0, 0.0, 0.0]}),
        (8,  "E3 generic .30",  "E3", {"LA": 2.05, "LB": 0.30, "x0": [0.68, 0.45, 0.0]}),
        (9,  "E4 generic .35",  "E4", {"LA": 2.20, "LB": 0.35, "x0": [0.64, 0.12, 0.0]}),
        (10, "E5 generic .30",  "E5", {"LA": 2.80, "LB": 0.30, "x0": [0.70, 0.95, 0.0]}),
        (11, "E6 on-ax .707",   "E6", {"L": 0.707, "x0": [0.0, 0.0, 0.0]}),
        (12, "E6 generic .90",  "E6", {"L": 0.90,  "x0": [-0.35, 0.22, 0.08]}),
    ]
    # Prepare Module 3b (extended l<=24 diagnostic) BEFORE pool so Modules 3 + 3b run concurrently in ONE pool
    lm_hi = [(l, m) for l in range(2, lmax_hi + 1) for m in range(-l, l + 1)]
    N_lm_hi = len(lm_hi)
    lm_l_hi = np.array([x[0] for x in lm_hi]); lm_m_hi = np.array([x[1] for x in lm_hi])
    idx_map_hi = {lm: i for i, lm in enumerate(lm_hi)}
    U_c2r_hi = np.zeros((N_lm_hi, N_lm_hi), dtype=np.complex128)
    pos = 0
    for l in range(2, lmax_hi + 1):
        dim = 2 * l + 1
        U_c2r_hi[pos:pos + dim, pos:pos + dim] = build_c2r_block(l)
        pos += dim
    cTT_tail_hi = np.array([4.0 * np.pi * np.trapezoid((Pk[m_tail] / k_vals[m_tail]) * Delta_T_hi[i, m_tail]**2, k_vals[m_tail]) for i in range(len(ells_hi))])
    zq2, wq2 = roots_legendre(26); ph2 = np.linspace(0.0, 2.0 * np.pi, 52, endpoint=False); st2 = np.sqrt(1.0 - zq2**2)
    fv2 = np.column_stack([np.outer(st2, np.cos(ph2)).ravel(), np.outer(st2, np.sin(ph2)).ravel(), np.outer(zq2, np.ones(52)).ravel()])
    fw2 = np.outer(wq2 / 2.0, np.full(52, 1.0 / 52.0)).ravel()
    Yc2, _ = _eval_Ylm_star_fast(fv2, lmax_hi, idx_map_hi, N_lm_hi)
    _Yr2_tmp = U_c2r_hi @ Yc2
    assert np.max(np.abs(np.imag(_Yr2_tmp))) < 1e-13
    Yr2 = np.real(_Yr2_tmp)
    wb_hi = w_beam[:lmax_hi - 1][lm_l_hi - 2]
    Wl8_hi = Wl_8[:lmax_hi - 1][lm_l_hi - 2]
    _TOPO_HI_CTX.update({
        "lmax": lmax_hi, "L_LSS": L_LSS, "k_disc": k_disc, "k_vals": k_vals,
        "Delta_T": Delta_T_hi, "Delta_E": Delta_E_hi, "ells": ells_hi,
        "lm_l": lm_l_hi, "lm_m": lm_m_hi, "idx_map": idx_map_hi, "N_lm": N_lm_hi,
        "U_c2r": U_c2r_hi, "neg_m_idx": np.array([lm_hi.index((l, -m)) for (l, m) in lm_hi]),
        "cTT_tail": cTT_tail_hi, "cTE_tail": None, "cEE_tail": None,
        "cTT_0": cTT_0_hi, "Cl_PLA": Cl_TT_256[:lmax_hi - 1],
        "Yb": Yr2 * wb_hi[:, None], "Yb_disk": Yr2 * (wb_hi * Wl8_hi)[:, None],
        "fw": fw2, "fv": fv2, "W1": 0.5 * (1.0 + c8), "E_sig8_tot": E_sig8_tot,
    })
    hi_tasks = [
        ("E5 generic .30", "E5", {"LA": 2.80, "LB": 0.30, "x0": [0.70, 0.95, 0.0]}),
        ("E6 generic .90", "E6", {"L": 0.90,  "x0": [-0.35, 0.22, 0.08]}),
    ]
    combined_topo_tasks = [("hi", ht) for ht in hi_tasks] + [("lo", tc) for tc in topo_configs]
    with ProcessPoolExecutor(max_workers=min(n_workers, len(combined_topo_tasks)), mp_context=get_mp_context()) as ex:
        comb_outs = list(ex.map(_topo_combined_worker, combined_topo_tasks))
    hi_outs = [payload for kind, payload in comb_outs if kind == "hi"]
    topo_res = [payload for kind, payload in comb_outs if kind == "lo"]

    print(f"\n[3] EXACT COMPACT IIa E1-E6 TOPOLOGY SCAN & THEOREM 2 SELECTION RULES ({time.time()-t3:.2f}s, Ylm_err={ylm_err:.2e}, Wigner_orth={wigner_orth_err:.2e})", flush=True)
    print(f"    {'Config':16s} | {'d_NC':>5s} | {'D_sh23':>6s} {'I23':>5s} {'pmaxQ':>6s} | {'DKL_T':>5s} {'DKLTE':>5s} | {'C2T/0':>5s} {'C2E/0':>5s} {'odd':>6s} {'E[dV]':>6s} | {'p(S<6k)':>7s} {'p(SQO)':>7s} {'p(jnt)':>8s}", flush=True)
    print("    " + "-" * 134, flush=True)
    saved_topo_cov = {}
    valid_topo_names = []
    for row in topo_res:
        name, dNC, Dsh, D2, D3, I23, pmaxQ, dT, dTE, c2T, c2E, odd, dV, pS, pQ, pJ, cov = row
        print(f"    {name:16s} | {dNC:5.3f} | {Dsh:6.4f} {I23:5.3f} {pmaxQ:6.4f} | {dT:5.2f} {dTE:5.2f} | {c2T:5.3f} {c2E:5.3f} {odd:6.4f} {dV:6.4f} | {pS:7.4f} {pQ:7.5f} {pJ:8.6f}", flush=True)
        if name in ("E1 cubic 1.0", "E1 slab 1.4/1.0", "E2 on-ax 1.0", "E2 Wyckoff .505", "E6 on-ax .707"):
            assert odd < 1e-13 and dV < 1e-13 and I23 < 1e-12
        if name == "E3 on-ax 1.0":
            assert odd > 0.015 and I23 > 0.05 and dV < 1e-12
        if name not in ("E18 (LCDM)", "E1 sub-circ .70"):
            assert dNC >= 0.985
            assert pQ <= pmaxQ + 5e-4
            assert dTE >= dT
            valid_topo_names.append(name)
        if cov is not None:
            saved_topo_cov[name] = cov
    assert len(saved_topo_cov) == 11, f"Expected 11 valid topology covariances, got {len(saved_topo_cov)}"

    # Verify Wigner-D rotational invariance of D_KL on E6 generic .90
    C_e6_rot = R_test @ saved_topo_cov["E6 generic .90"] @ R_test.T
    assert abs(kl_div_gauss(C_e6_rot, CTT0) - kl_div_gauss(saved_topo_cov["E6 generic .90"], CTT0)) < 1e-11

    print(f"\n    [3b] High-l (l<=24) Odd-Parity Decay & 8-deg Disk Expected Dipole Diagnostic (concurrent with [3]):", flush=True)
    for hname, brms, dfrac in hi_outs:
        print(
            f"      {hname:15s}: adj(|dl|=1) RMS [2-10]={brms[(2,10)]:.4f}, [11-15]={brms[(11,15)]:.4f}, "
            f"[16-20]={brms[(16,20)]:.4f}, [21-24]={brms[(21,24)]:.4f} | "
            f"8-deg frac ||E[dip]||/E[sig8]: l<=15:{dfrac[15]:.5f}, l<=20:{dfrac[20]:.5f}, l<=24:{dfrac[24]:.5f}",
            flush=True,
        )
        assert brms[(21, 24)] < brms[(11, 15)] < brms[(2, 10)], f"Expected odd-parity decay for {hname}"
        assert dfrac[24] < 0.005, f"Unexpectedly large 8-deg dipole at l<=24 for {hname}: {dfrac[24]}"

    # -------------------------------------------------------------------------
    # MODULE 4: Full-Resolution (Nside=128, lmax=256, 60' FWHM) Published-Mask Suite
    # -------------------------------------------------------------------------
    t4 = time.time()
    nside = 128; lmax_s = 256; lmax_pcl = 40; lmax16 = 40
    sht = FastHealpixSHT(nside, lmax_s, lmax_ana=2 * lmax_pcl)
    inv_w2_40 = 1.0 / (w_beam[:lmax_pcl - 1]**2)

    # Spot-check FastHealpixSHT accuracy vs scipy.special.sph_harm_y
    rng_chk = np.random.default_rng(42)
    a_chk = [
        rng_chk.normal(size=(lmax_s - max(2, m) + 1, 1)).astype(np.complex128) if m == 0
        else math.sqrt(2.0) * (rng_chk.normal(size=(lmax_s - max(2, m) + 1, 1)) - 1j * rng_chk.normal(size=(lmax_s - max(2, m) + 1, 1)))
        for m in range(lmax_s + 1)
    ]
    T_chk = sht.syn_batch(a_chk)[:, 0]
    sht_err = 0.0
    for ip in (5, 1000, 98304, 196600):
        v = sht.vecs[ip]; th_p = math.acos(v[2]); ph_p = math.atan2(v[1], v[0]) % (2.0 * np.pi)
        val = sum(float(np.real(np.sum(a_chk[m][:, 0] * sph_harm_y(np.arange(max(2, m), lmax_s + 1), m, th_p, ph_p)))) for m in range(lmax_s + 1))
        sht_err = max(sht_err, abs(T_chk[ip] - val))
    assert sht_err < 1e-9

    _, _, _, _, vec16 = healpix_ring_info(16)

    def w3j_000_sq(l1, l2, l3):
        s = l1 + l2 + l3
        if (s & 1) or (l3 < abs(l1 - l2)) or (l3 > l1 + l2):
            return 0.0
        g = s // 2
        return float(math.exp(
            gammaln(2 * g - 2 * l1 + 1) + gammaln(2 * g - 2 * l2 + 1) + gammaln(2 * g - 2 * l3 + 1)
            - gammaln(2 * g + 2) + 2.0 * (gammaln(g + 1) - gammaln(g - l1 + 1) - gammaln(g - l2 + 1) - gammaln(g - l3 + 1))
        ))

    def build_master_inv(mask_bool):
        Wl = sht.map2alm_Cl_batch(mask_bool.astype(np.float64)[:, None], lmax_out=2 * lmax_pcl)[0]
        M = np.zeros((lmax_pcl + 1, lmax_pcl + 1))
        for l1 in range(lmax_pcl + 1):
            for l2 in range(lmax_pcl + 1):
                acc = sum((2 * l3 + 1) * Wl[l3] * w3j_000_sq(l1, l2, l3) for l3 in range(abs(l1 - l2), l1 + l2 + 1, 2))
                M[l1, l2] = ((2 * l2 + 1) / (4.0 * np.pi)) * acc
        return np.linalg.inv(M[2:, 2:])

    Minv_1pct = build_master_inv(mask_1pct)
    Minv_com = build_master_inv(mask_com)

    # Sparse 8-deg disk operators on Nside=128 using exact published masks (exploiting mask_com <= mask_1pct)
    assert not np.any(mask_com & ~mask_1pct), "Expected published Planck common mask to be a subset of 1% ELC mask"
    diff_mask = mask_1pct & ~mask_com
    rows_c, cols_c, rows_db, cols_db, rows_o1, cols_o1 = [], [], [], [], [], []
    n_tot = np.zeros(3072, dtype=np.int64); n_u1 = np.zeros(3072, dtype=np.int64); n_uc = np.zeros(3072, dtype=np.int64)
    in_d_blocks = []
    for i0 in range(0, 3072, 128):
        i1 = min(3072, i0 + 128)
        in_d = (vec16[i0:i1] @ sht.vecs.T) >= c8
        n_tot[i0:i1] = in_d.sum(axis=1)
        m1 = in_d & mask_1pct[None, :]; mc = in_d & mask_com[None, :]
        n_u1[i0:i1] = m1.sum(axis=1); n_uc[i0:i1] = mc.sum(axis=1)
        in_d_blocks.append((i0, i1, in_d, mc))
    keep1 = (n_u1 / n_tot) > 0.10; keepc = (n_uc / n_tot) > 0.10
    mapc = np.full(3072, -1, dtype=np.int32); mapc[keepc] = np.arange(keepc.sum())
    only1_full = keep1 & ~keepc
    map_o1 = np.full(3072, -1, dtype=np.int32); map_o1[only1_full] = np.arange(only1_full.sum())
    both_idx = np.nonzero(keepc[keep1])[0]
    only1_idx = np.nonzero(~keepc[keep1])[0]
    for i0, i1, in_d, mc in in_d_blocks:
        rc, cc = np.nonzero(mc); okc = mapc[rc + i0] >= 0
        rows_c.append(mapc[rc[okc] + i0]); cols_c.append(cc[okc])
        mdb = in_d & diff_mask[None, :]
        rdb, cdb = np.nonzero(mdb); okdb = mapc[rdb + i0] >= 0
        rows_db.append(mapc[rdb[okdb] + i0]); cols_db.append(cdb[okdb])
        if np.any(only1_full[i0:i1]):
            mo1 = in_d & mask_1pct[None, :]
            ro1, co1 = np.nonzero(mo1); oko1 = map_o1[ro1 + i0] >= 0
            rows_o1.append(map_o1[ro1[oko1] + i0]); cols_o1.append(co1[oko1])
    del in_d_blocks
    rca, cca = np.concatenate(rows_c), np.concatenate(cols_c)
    Dc = csr_matrix((np.ones(len(rca), dtype=np.float32), (rca, cca)), shape=(int(keepc.sum()), sht.npix))
    rdba, cdba = np.concatenate(rows_db), np.concatenate(cols_db)
    D_diff_both = csr_matrix((np.ones(len(rdba), dtype=np.float32), (rdba, cdba)), shape=(int(keepc.sum()), sht.npix))
    ro1a = np.concatenate(rows_o1) if rows_o1 else np.empty(0, dtype=np.int32)
    co1a = np.concatenate(cols_o1) if cols_o1 else np.empty(0, dtype=np.int32)
    D_only1 = csr_matrix((np.ones(len(ro1a), dtype=np.float32), (ro1a, co1a)), shape=(int(only1_full.sum()), sht.npix))
    n_d1_rows = int(keep1.sum())
    invN1 = 1.0 / n_u1[keep1]; invNc = 1.0 / n_uc[keepc]
    pinv1 = np.linalg.pinv(np.column_stack([np.ones(int(keep1.sum())), vec16[keep1]]))
    pinvc = np.linalg.pinv(np.column_stack([np.ones(int(keepc.sum())), vec16[keepc]]))

    def make_md_rem(mask_bool):
        v = sht.vecs[mask_bool]
        X = np.column_stack([np.ones(len(v)), v])
        P = np.linalg.solve(X.T @ X, X.T)
        Xf = np.zeros((sht.npix, 4), dtype=np.float64); Xf[mask_bool] = X
        Pf = np.zeros((4, sht.npix), dtype=np.float64); Pf[:, mask_bool] = P
        return Xf, Pf

    X1_md, P1_md = make_md_rem(mask_1pct)
    Xc_md, Pc_md = make_md_rem(mask_com)
    P_both_md = np.ascontiguousarray(np.vstack([P1_md, Pc_md]))
    aX1_md = sht.map2alm_raw_batch(X1_md, lmax_out=lmax_pcl)
    aXc_md = sht.map2alm_raw_batch(Xc_md, lmax_out=lmax_pcl)

    # Nside=16 northern ecliptic synthesis operator including 640' beam AND Nside=16 pixel window p_l^(16)
    th16 = np.arccos(np.clip(vec16[:, 2], -1.0, 1.0)); ph16 = np.arctan2(vec16[:, 1], vec16[:, 0]) % (2.0 * np.pi)
    th_nf, ph_nf = th16[north_ecl16], ph16[north_ecl16]
    Y16_n_full = []
    for m in range(lmax16 + 1):
        l0 = max(2, m); ls_m = np.arange(l0, lmax16 + 1)
        b_m = np.exp(-0.5 * ls_m * (ls_m + 1) * (sig_640**2 + theta_pix16**2 / 12.0))
        Y16_n_full.append(np.column_stack([sph_harm_y(l, m, th_nf, ph_nf) * b_m[i] for i, l in enumerate(ls_m)]))
    idx16_1pct = mask16_1pct[north_ecl16]
    idx16_com = mask16_com[north_ecl16]

    # Exact 45x90 Gauss-Legendre low-l harmonic modulator along observed (l,b) = (221, -22) deg
    n_gl_th, n_gl_ph, lmax_gl = 45, 90, 42
    z_gl, w_gl = roots_legendre(n_gl_th)
    ph_gl = np.linspace(0.0, 2.0 * np.pi, n_gl_ph, endpoint=False)
    st_gl = np.sqrt(1.0 - z_gl**2)
    gl_vecs = np.stack([np.outer(st_gl, np.cos(ph_gl)), np.outer(st_gl, np.sin(ph_gl)), np.outer(z_gl, np.ones(n_gl_ph))], axis=-1)
    l_dm, b_dm = math.radians(221.0), math.radians(-22.0)
    p_dm = np.array([math.cos(b_dm) * math.cos(l_dm), math.cos(b_dm) * math.sin(l_dm), math.sin(b_dm)])
    ndotp_128 = sht.vecs @ p_dm
    ndotp_gl = np.einsum("ijk,k->ij", gl_vecs, p_dm)
    P_gl = []
    P_mm = np.full(n_gl_th, 1.0 / math.sqrt(4.0 * math.pi))
    for m in range(lmax_gl + 1):
        if m > 0:
            P_mm = -math.sqrt((2.0 * m + 1.0) / (2.0 * m)) * st_gl * P_mm
        cols = []
        P_lm2 = P_mm
        if m >= 2:
            cols.append(P_lm2)
        if m + 1 <= lmax_gl:
            P_lm1 = math.sqrt(2.0 * m + 3.0) * z_gl * P_mm
            if m + 1 >= 2:
                cols.append(P_lm1)
            for l in range(m + 2, lmax_gl + 1):
                a_lm = math.sqrt(((2 * l - 1) * (2 * l + 1)) / ((l - m) * (l + m)))
                b_lm = math.sqrt(((2 * l + 1) * (l + m - 1) * (l - m - 1)) / ((2 * l - 3) * (l - m) * (l + m)))
                P_l = a_lm * z_gl * P_lm1 - b_lm * P_lm2
                if l >= 2:
                    cols.append(P_l)
                P_lm2, P_lm1 = P_lm1, P_l
        P_gl.append(np.column_stack(cols) if cols else np.zeros((n_gl_th, 0)))

    el27 = np.arange(2, 28)
    _SHT_CTX.update({
        "sht": sht, "lmax": lmax_s, "lmax_pcl": lmax_pcl, "lmax16": lmax16,
        "Cl_TT": Cl_TT_256, "w_beam": w_beam, "inv_w2_40": inv_w2_40,
        "mask_1pct": mask_1pct, "mask_com": mask_com,
        "P_both_md": P_both_md, "aX1_md": aX1_md, "aXc_md": aXc_md,
        "Minv_1pct": Minv_1pct, "Minv_com": Minv_com, "I40": I40,
        "Dc": Dc, "D_diff_both": D_diff_both, "D_only1": D_only1,
        "both_idx": both_idx, "only1_idx": only1_idx, "n_d1_rows": n_d1_rows,
        "invN1": invN1, "invNc": invNc, "pinv1": pinv1, "pinvc": pinvc,
        "ndotp_128": ndotp_128, "Y16_n_full": Y16_n_full, "idx16_1pct": idx16_1pct, "idx16_com": idx16_com,
        "el40": el40, "fac27": el27 * (el27 + 1) / (2.0 * np.pi),
        "ev27": (el27 % 2 == 0), "od27": (el27 % 2 == 1),
        "n_gl_th": n_gl_th, "n_gl_ph": n_gl_ph, "lmax_gl": lmax_gl,
        "P_gl": P_gl, "ndotp_gl": ndotp_gl, "w_gl": w_gl,
        "topo_idx_map": idx_map, "U_blocks_15": U_blocks_15,
    })

    print(f"\n[4] FULL-RESOLUTION (Nside=128, lmax=256, 60' FWHM) PUBLISHED-MASK, CMB-ONLY SUITE", flush=True)
    print(f"    SHT setup in {time.time()-t4:.2f}s (max spot err={sht_err:.2e}; disks >90% masked: 1%={(1-keep1.mean())*100:.2f}%, com={(1-keepc.mean())*100:.2f}%)", flush=True)

    # Calibrate isotropic LCDM null (N=10,000 full-res skies on exact published masks)
    t_null = time.time()
    N_null = 10000
    ones256 = np.ones_like(ells_256, dtype=np.float64)
    zeros256 = np.zeros_like(ells_256, dtype=np.float64)
    null, lv_cal = run_fullres_ensemble(N_null, zeros256, ones256, False, None, base_seed=2026, n_workers=n_workers)
    print(f"    Null calibrated (N={N_null:,} published-mask CMB-only skies) in {time.time()-t_null:.2f}s:", flush=True)

    cal_checks = [
        ("S12 full (<=6561)",    null["S12_fs"]   <= 6561.0,  0.0740, N_null),
        ("S12 1%   (<=5965)",    null["S12_1p"]   <= 5965.0,  0.0628, N_null),
        ("S12 com  (<=1511)",    null["S12_cm"]   <= 1511.0,  0.0020, N_null),
        ("SQO full (>=0.8048)*", null["SQO"]      >= 0.8048,  0.00092, N_null),
        ("R27 1%   (<=0.79)",    null["R27_1p"]   <= 0.79,    0.0306, N_null),
        ("sig16 fs (<=730.40)",  null["sig16_fs"] <= 730.40,  0.0060, N_null),
        ("sig16 1% (<=693.62)",  null["sig16_1p"] <= 693.62,  0.0035, N_null),
        ("sig16 cm (<=586.51)",  null["sig16_cm"] <= 586.51,  0.0017, N_null),
        ("ALV 1%   (>=0.09)",    null["ALV_1p"]   >= 0.09,    0.0218, N_null),
        ("ALV com  (>=0.13)",    null["ALV_cm"]   >= 0.13,    0.0013, N_null),
    ]
    for lbl, cond, pub, nn in cal_checks:
        p = float(np.mean(cond))
        se = math.sqrt(pub * (1.0 - pub) / nn)
        z = (p - pub) / se
        print(f"      {lbl:22s}: p = {p:.5f} +/- {se:.5f}  (Herold25/Jones23: {pub:.5f}, z = {z:+.2f} sigma)", flush=True)
        assert abs(z) < 2.6, f"Null calibration z-score > 2.6 for {lbl}: p={p}, pub={pub}, z={z}"
    z_sqo_100k = (p_sqo_null_100k - 0.00092) / math.sqrt(0.00092 * (1.0 - 0.00092) / 100000)
    print(f"      *Module 2 N=100,000 SQO (>=0.8048): p = {p_sqo_null_100k:.5f} (Jones23: 0.00092, z = {z_sqo_100k:+.2f} sigma)", flush=True)
    assert abs(z_sqo_100k) < 2.0

    # Spearman correlations & joint null probabilities
    R1, _ = spearmanr(np.column_stack([null["S12_1p"], null["SQO"], null["ALV_1p"], null["sig16_1p"], null["R27_1p"]]))
    Rc, _ = spearmanr(np.column_stack([null["S12_cm"], null["SQO"], null["ALV_cm"], null["sig16_cm"], null["R27_1p"]]))
    print("    Spearman correlations (published 1% mask | published Planck PR3 common mask):", flush=True)
    print(f"      r(S12, sig16) = {R1[0,3]:+.4f} | {Rc[0,3]:+.4f}   r(S12, R27) = {R1[0,4]:+.4f} | {Rc[0,4]:+.4f}", flush=True)
    print(f"      r(S12, SQO)   = {R1[0,1]:+.4f} | {Rc[0,1]:+.4f}   r(S12, ALV) = {R1[0,2]:+.4f} | {Rc[0,2]:+.4f}", flush=True)
    print(f"      r(SQO, ALV)   = {R1[1,2]:+.4f} | {Rc[1,2]:+.4f}   r(ALV,sig16)= {R1[2,3]:+.4f} | {Rc[2,3]:+.4f}", flush=True)
    assert R1[0, 3] > 0.55 and abs(R1[0, 1]) < 0.05 and abs(R1[0, 2]) < 0.05 and abs(R1[1, 2]) < 0.05

    # Masking + Quadrupole Galactic Inclination (Theta_2) Coupling
    th2_deg = np.degrees(np.arccos(np.clip(null["cosTh2"], 0.0, 1.0)))
    print("    Masking + Quadrupole Galactic Inclination (Theta_2) Coupling (1% ELC -> 25.7% Planck common mask):", flush=True)
    dS_bins, dA_bins = [], []
    for lo, hi in ((0, 35), (35, 55), (55, 90)):
        m = (th2_deg >= lo) & (th2_deg < hi)
        dS = float(np.median((null["S12_cm"][m] - null["S12_1p"][m]) / null["S12_1p"][m]))
        dA = float(np.median((null["ALV_cm"][m] - null["ALV_1p"][m]) / np.maximum(null["ALV_1p"][m], 1e-6)))
        dsig = float(np.median((null["sig16_cm"][m] - null["sig16_1p"][m]) / null["sig16_1p"][m]))
        dS_bins.append(dS); dA_bins.append(dA)
        print(f"      Theta_2 in [{lo:2d},{hi:2d}] deg (n={m.sum():4d}): med dS12={dS:+.3f}, med dALV={dA:+.3f}, med dsig16={dsig:+.3f}", flush=True)
    assert dS_bins[0] < -0.25 and dS_bins[2] > 0.10
    assert abs(dA_bins[0] - dA_bins[2]) < 0.03

    # Build seamlessly rescaled eigen-factors for ALL 11 valid topologies (l<=15)
    scale_l = np.sqrt(Cl_TT_256[:len(ells_b)] / cTT_0)
    s_vec = scale_l[lm_l - 2]
    topo_L_map = {}
    for tname, C_t in saved_topo_cov.items():
        C_sc = C_t * np.outer(s_vec, s_vec)
        C_sc = 0.5 * (C_sc + C_sc.T)
        ev, V = np.linalg.eigh(C_sc)
        topo_L_map[tname] = V * np.sqrt(np.maximum(ev, 0.0))[None, :]

    # Evaluate ALL 20 physical models (9 non-topology + ALL 11 valid topologies, Haar-random SO(3) orientation)
    t_mod = time.time()
    models = [
        ("Const DM A=0.07",          0.07 * ones256,                   ones256,     True,  None, None),
        ("Cut64 DM A=0.07(l<=64)",   np.where(ells_256 <= 64, 0.07, 0.0), ones256,  True,  None, None),
        ("Sanyal26 .086(10/l)^.30",  0.086 * (10.0 / ells_256)**0.30,  ones256,     True,  None, None),
        ("MC19 BF .172(5/l)^.59",    0.172 * (5.0 / ells_256)**0.59,   ones256,     True,  None, None),
        ("MC19 Mn .240(5/l)^.93",    0.240 * (5.0 / ells_256)**0.93,   ones256,     True,  None, None),
        ("IR-cut kmin=3.25e-4",      zeros256,                         ir_mult_325, False, None, None),
        ("IR-cut + Const A=0.07",    0.07 * ones256,                   ir_mult_325, True,  None, None),
        ("IR-cut + Sanyal26",        0.086 * (10.0 / ells_256)**0.30,  ir_mult_325, True,  None, None),
        ("IR-cut + MC19 BF",         0.172 * (5.0 / ells_256)**0.59,   ir_mult_325, True,  None, None),
    ]
    for tname in valid_topo_names:
        models.append((f"Topo {tname}", zeros256, ones256, False, topo_L_map[tname], "random_so3"))

    print(f"\n    JOINT PUBLISHED-MASK, CMB-ONLY MODEL COMPARISON (Nside=128, lmax=256, N=2,400/model; all 11 topologies Haar-SO(3) averaged, l<=15 spliced):", flush=True)
    print(f"    {'Model':24s} | {'1%: S12':>7s} {'SQO':>7s} {'ALV':>7s} {'sig16':>7s} | {'jnt1% SA':>8s} {'Ssig':>7s} {'QA':>7s} | {'cm: S12':>7s} {'ALV':>7s} {'sig16':>7s} | {'jntcm SA':>8s} | {'C1-3(SA)':>8s}", flush=True)
    print("    " + "-" * 138, flush=True)

    p0_s1 = float(np.mean(null["S12_1p"] <= 5965.0))
    p0_a1 = float(np.mean(null["ALV_1p"] >= 0.09))

    def summarize_row(name, d, show_crit=True):
        s1 = d["S12_1p"] <= 5965.0; q = d["SQO"] >= 0.8048; a1 = d["ALV_1p"] >= 0.09; g1 = d["sig16_1p"] <= 693.62
        sc = d["S12_cm"] <= 1511.0; ac = d["ALV_cm"] >= 0.13; gc = d["sig16_cm"] <= 586.51
        ps1, pq, pa1, pg1 = float(s1.mean()), float(q.mean()), float(a1.mean()), float(g1.mean())
        pj_sa, pj_sg, pj_qa = float((s1 & a1).mean()), float((s1 & g1).mean()), float((q & a1).mean())
        psc, pac, pgc, pj_cm = float(sc.mean()), float(ac.mean()), float(gc.mean()), float((sc & ac).mean())
        # Criterion C1-C3 on 1% mask for (S12, ALV): both marginals >= 2*null AND >= 5%, joint >= 5%
        pass_c1 = (ps1 >= 2.0 * p0_s1) and (pa1 >= 2.0 * p0_a1)
        pass_c2 = (ps1 >= 0.05) and (pa1 >= 0.05)
        pass_c3 = (pj_sa >= 0.05)
        tag = "PASS" if (pass_c1 and pass_c2 and pass_c3) else ("1-ANOM" if (pa1 >= 2.0 * p0_a1 and pj_sa >= 0.04) else "FAIL")
        if not show_crit:
            tag = "NULL"
        print(
            f"    {name:24s} | {ps1:7.4f} {pq:7.4f} {pa1:7.4f} {pg1:7.4f} | "
            f"{pj_sa:8.5f} {pj_sg:7.4f} {pj_qa:7.5f} | "
            f"{psc:7.4f} {pac:7.4f} {pgc:7.4f} | {pj_cm:8.5f} | {tag:>8s}",
            flush=True,
        )
        return {
            "s1": ps1, "q": pq, "a1": pa1, "g1": pg1,
            "j_sa": pj_sa, "j_sg": pj_sg, "j_qa": pj_qa,
            "sc": psc, "ac": pac, "gc": pgc, "j_cm": pj_cm,
            "pass_123": pass_c1 and pass_c2 and pass_c3,
        }

    null_row = summarize_row("Isotropic LCDM null", null, show_crit=False)
    ori_specs = [
        ("E1 slab 1.4/1.0", ("fixed", 0.0, 0.0, 0.0),          "canon b=0"),
        ("E1 slab 1.4/1.0", ("fixed", 0.0, 0.5 * np.pi, 0.0),  "equat b=90"),
        ("E2 generic .55",  ("fixed", 0.0, 0.0, 0.0),          "canon b=0"),
        ("E2 generic .55",  ("fixed", 0.0, 0.5 * np.pi, 0.0),  "equat b=90"),
        ("E6 on-ax .707",   ("fixed", 0.0, 0.0, 0.0),          "canon b=0"),
        ("E6 on-ax .707",   ("fixed", 0.0, 0.5 * np.pi, 0.0),  "equat b=90"),
    ]
    # Barrier-free dynamic dispatch of ALL 20 physical models + 6 fixed-orientation runs in ONE pool
    all_chunks = []
    chunk_sz = 4  # 4 x 50 = 200 skies per task for smooth dynamic load balancing
    for idx_m, (name, A_arr, C_mult, is_m, L_topo, rot_m) in enumerate(models):
        n_b = 2400 // 50
        for ci, b0 in enumerate(range(0, n_b, chunk_sz)):
            b_ids = list(range(b0, min(n_b, b0 + chunk_sz)))
            all_chunks.append((("m", idx_m), ci, (50000 + idx_m * 10000, b_ids, A_arr, C_mult, is_m, lv_cal, L_topo, rot_m)))
    for idx_o, (tname, rot_spec, rlbl) in enumerate(ori_specs):
        n_b = 1200 // 50
        for ci, b0 in enumerate(range(0, n_b, chunk_sz)):
            b_ids = list(range(b0, min(n_b, b0 + chunk_sz)))
            all_chunks.append((("o", idx_o), ci, (300000 + idx_o * 10000, b_ids, zeros256, ones256, False, lv_cal, topo_L_map[tname], rot_spec)))

    grouped = {}
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=get_mp_context()) as pool4:
        for tag, ci, out in pool4.map(_model_chunk_worker, all_chunks):
            grouped.setdefault(tag, []).append((ci, out))

    def assemble_group(tag):
        outs = [o for _, o in sorted(grouped[tag], key=lambda x: x[0])]
        keys = ["S12_fs", "S12_1p", "S12_cm", "SQO", "cosTh2", "R27_1p", "sig16_fs", "sig16_1p", "sig16_cm"]
        d = {k: np.concatenate([o[idx] for o in outs]) for idx, k in enumerate(keys)}
        d["ALV_1p"] = np.concatenate([o[11] for o in outs])
        d["ALV_cm"] = np.concatenate([o[12] for o in outs])
        return d

    stats_out = {}
    for idx_m, (name, *_rest) in enumerate(models):
        stats_out[name] = summarize_row(name, assemble_group(("m", idx_m)))

    # Module 4b: Explicit orientation-sensitivity check relative to Galactic mask (N=1,200 per fixed orientation)
    print(f"\n    [4b] Topology Orientation-Sensitivity Check (N=1,200/fixed orientation vs N=2,400 Haar-SO(3)):", flush=True)
    print(f"    {'Topology & Orientation':32s} | {'1%: S12':>7s} {'ALV':>7s} {'sig16':>7s} {'jnt SA':>8s} | {'cm: S12':>7s} {'ALV':>7s} {'sig16':>7s}", flush=True)
    print("    " + "-" * 100, flush=True)
    for idx_o, (tname, rot_spec, rlbl) in enumerate(ori_specs):
        d_o = assemble_group(("o", idx_o))
        s1 = d_o["S12_1p"] <= 5965.0; a1 = d_o["ALV_1p"] >= 0.09; g1 = d_o["sig16_1p"] <= 693.62
        sc = d_o["S12_cm"] <= 1511.0; ac = d_o["ALV_cm"] >= 0.13; gc = d_o["sig16_cm"] <= 586.51
        print(
            f"    {tname + ' (' + rlbl + ')':32s} | {s1.mean():7.4f} {a1.mean():7.4f} {g1.mean():7.4f} {(s1&a1).mean():8.5f} | "
            f"{sc.mean():7.4f} {ac.mean():7.4f} {gc.mean():7.4f}",
            flush=True,
        )

    # Summarize all-11-topology maxima cleanly
    topo_keys = [f"Topo {t}" for t in valid_topo_names]
    max_s1_topo = max(stats_out[k]["s1"] for k in topo_keys)
    max_q_topo  = max(stats_out[k]["q"]  for k in topo_keys)
    max_a1_topo = max(stats_out[k]["a1"] for k in topo_keys)
    max_jsa_topo = max(stats_out[k]["j_sa"] for k in topo_keys)
    max_sc_topo = max(stats_out[k]["sc"] for k in topo_keys)
    max_ac_topo = max(stats_out[k]["ac"] for k in topo_keys)
    max_jcm_topo = max(stats_out[k]["j_cm"] for k in topo_keys)
    print(
        f"\n    All 11 valid topologies (Haar-SO(3) averaged, l<=15 spliced) full-res envelope:\n"
        f"      1% mask:  max p(S12)={max_s1_topo:.4f}, max p(SQO)={max_q_topo:.4f}, max p(ALV)={max_a1_topo:.4f}, max p(S12&ALV)={max_jsa_topo:.5f}\n"
        f"      Com mask: max p(S12)={max_sc_topo:.4f}, max p(ALV)={max_ac_topo:.4f}, max p(S12&ALV)={max_jcm_topo:.5f}",
        flush=True,
    )

    # Core scientific assertions across all 20 models
    assert stats_out["IR-cut kmin=3.25e-4"]["s1"] > 0.25 and stats_out["IR-cut kmin=3.25e-4"]["a1"] < 0.04
    assert stats_out["Const DM A=0.07"]["a1"] > 0.90 and stats_out["Const DM A=0.07"]["s1"] < p0_s1 + 0.015
    assert stats_out["Cut64 DM A=0.07(l<=64)"]["ac"] < 0.20
    assert stats_out["IR-cut + Sanyal26"]["pass_123"] and stats_out["IR-cut + MC19 BF"]["pass_123"]
    assert stats_out["IR-cut + Sanyal26"]["q"] < 0.005
    # Verify NO single-mechanism tested model passes Criterion C1-C3 for (S12, ALV)
    for mname in ["Const DM A=0.07", "Cut64 DM A=0.07(l<=64)", "Sanyal26 .086(10/l)^.30", "MC19 BF .172(5/l)^.59", "MC19 Mn .240(5/l)^.93", "IR-cut kmin=3.25e-4"] + topo_keys:
        assert not stats_out[mname]["pass_123"], f"Single-mechanism model unexpectedly passed C1-C3: {mname}"
    for k in topo_keys:
        assert stats_out[k]["q"] < 0.005 and stats_out[k]["a1"] < 0.04 and stats_out[k]["j_sa"] < 0.006

    print(f"    20 physical models + 6 fixed-orientation runs simulated in {time.time()-t_mod:.2f}s.", flush=True)
    print(f"\nALL ASSERTIONS PASSED. Total wall-clock runtime: {time.time()-t_all:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
