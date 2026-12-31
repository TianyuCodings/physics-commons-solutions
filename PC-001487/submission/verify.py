#!/usr/bin/env python3
"""
Independent, self-contained verification script for PC-001487 (PC-1487):
  "Pseudoscalar-Exchange (pi + eta_8) Left-Hand-Cut Analysis, Chiral Extrapolation,
   and Radiative Decay Signatures of the Near-Threshold BB* System from Lattice QCD"

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no network, < 2 min runtime).

Encodes all 16 finite-volume B^{(*)}B^* levels extracted from the vector-graphics
streams of A. Stump (arXiv:2611.37496, Figs. 6.13-6.14), verifies round-trip Luscher
consistency to < 5e-5, verifies exact 144-dim spin x SU(3)_f algebra (yielding the
SU(3)-symmetric pi + eta_8 light-flavour factor -8/3 = (8/9) * (-3) on CLS ensembles
B450 and N202), and reproduces every analytical identity, fit, pole location,
conditional bootstrap distribution, 3D finite-volume plane-wave check, illustrative
two-pole sensitivity scan, chiral extrapolation, physical threshold comparison, and
LO XEFT M1 radiative decay width reported in SOLUTION.md and CHANGES.md.
"""
import json
import os
import time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import numpy as np
from scipy.optimize import least_squares, brentq, root
from scipy.interpolate import CubicSpline
from scipy.integrate import quad
from scipy.stats import chi2 as chi2_dist

t_start = time.time()
HBARC = 0.1973269804  # GeV fm (CODATA / PDG 2024 exact)
ALPHA_EM = 1.0 / 137.035999084
SU3_OCTET_RATIO = 8.0 / 9.0  # (-8/3) / (-3) for I=0 (3bar_A) pi + eta_8 at SU(3)_f point

# ==============================================================================
# 1. VERIFIED PRIMARY DATA (A. Stump, arXiv:2611.37496, Tables 6.1, 6.4, Figs. 6.13-6.14)
# ==============================================================================
# Primary 8 first-excited BB* levels entering Stump's s-wave Luscher fit:
# Tuple: (ensemble, d_vec, L_fm, mB_GeV, mBs_GeV, q2_obs_GeV2, stat_GeV2, sys_GeV2, q2_stump_fit_GeV2)
DATA8 = [
    ('B450', (0, 0, 0), 32 * 0.0749, 5.398, 5.435, -0.010472, 0.009789, 0.006836, -0.019356),
    ('B450', (0, 0, 1), 32 * 0.0749, 5.398, 5.435, +0.025132, 0.008507, 0.002716, +0.029420),
    ('B450', (0, 1, 1), 32 * 0.0749, 5.398, 5.435, +0.067191, 0.011239, 0.002826, +0.067715),
    ('B450', (1, 1, 1), 32 * 0.0749, 5.398, 5.435, +0.099552, 0.023614, 0.001189, +0.096218),
    ('N202', (0, 0, 0), 48 * 0.0633, 5.385, 5.424, -0.001948, 0.005256, 0.003022, -0.011009),
    ('N202', (0, 0, 1), 48 * 0.0633, 5.385, 5.424, +0.017964, 0.002956, 0.004428, +0.019704),
    ('N202', (0, 1, 1), 48 * 0.0633, 5.385, 5.424, +0.049561, 0.002982, 0.008097, +0.043652),
    ('N202', (1, 1, 1), 48 * 0.0633, 5.385, 5.424, +0.063357, 0.004390, 0.015021, +0.061222),
]

# All 8 second-excited B^{(*)}B^* levels extracted from Fig. 6.13:
DATA8_LVL2 = [
    ('B450', (0, 0, 0), 32 * 0.0749, 5.398, 5.435, +0.191890, 0.011587, 0.000000),
    ('B450', (0, 0, 1), 32 * 0.0749, 5.398, 5.435, +0.032584, 0.011479, 0.016968),
    ('B450', (0, 1, 1), 32 * 0.0749, 5.398, 5.435, +0.085293, 0.011450, 0.044136),
    ('B450', (1, 1, 1), 32 * 0.0749, 5.398, 5.435, +0.169693, 0.026664, 0.010193),
    ('N202', (0, 0, 0), 48 * 0.0633, 5.385, 5.424, +0.177190, 0.006357, 0.000538),
    ('N202', (0, 0, 1), 48 * 0.0633, 5.385, 5.424, +0.034205, 0.005143, 0.008241),
    ('N202', (0, 1, 1), 48 * 0.0633, 5.385, 5.424, +0.062222, 0.002945, 0.013488),
    ('N202', (1, 1, 1), 48 * 0.0633, 5.385, 5.424, +0.097978, 0.002626, 0.012271),
]

# Independently extracted (q/m_pi)^2 and (q/m_pi)*cot(delta_0) from Fig. 6.14 (7 on-scale points):
FIG614_POINTS = {
    0: (-0.059363, +0.998666),
    1: (+0.142476, +0.239136),
    2: (+0.380896, +0.425616),
    3: (+0.564345, +0.552181),
    5: (+0.101833, +0.261087),
    6: (+0.280964, +0.552021),
    7: (+0.359166, +0.463267),
}

# ==============================================================================
# 2. EXACT MOVING-FRAME UNEQUAL-MASS EWALD LUSCHER ZETA FUNCTION
# ==============================================================================
_RNG_N = np.arange(-7, 8)
_NX, _NY, _NZ = np.meshgrid(_RNG_N, _RNG_N, _RNG_N, indexing='ij')
_N_VEC = np.stack([_NX.ravel(), _NY.ravel(), _NZ.ravel()], axis=1).astype(float)

_RNG_M = np.arange(-4, 5)
_MX, _MY, _MZ = np.meshgrid(_RNG_M, _RNG_M, _RNG_M, indexing='ij')
_M_ALL = np.stack([_MX.ravel(), _MY.ravel(), _MZ.ravel()], axis=1).astype(float)
_M_VEC = _M_ALL[np.sum(_M_ALL**2, axis=1) > 0]
_UG, _WG = np.polynomial.legendre.leggauss(36)


def luscher_qcot_exact(q2, d_vec, L_fm, m1, m2, lam=1.0):
    """Exact moving-frame unequal-mass Luscher q_cm * cot(delta_0) [GeV] via Ewald summation."""
    L = L_fm / HBARC
    E_cm = np.sqrt(m1**2 + q2) + np.sqrt(m2**2 + q2)
    d = np.array(d_vec, dtype=float)
    d2 = np.dot(d, d)
    P2 = (2.0 * np.pi / L)**2 * d2
    gamma = np.sqrt(E_cm**2 + P2) / E_cm
    alpha = 0.5 * (1.0 + (m1**2 - m2**2) / (E_cm**2))
    q2_t = q2 * (L / (2.0 * np.pi))**2

    if d2 > 0:
        dhat = d / np.sqrt(d2)
        n_par = (_N_VEC @ dhat)[:, None] * dhat[None, :]
        r = (_N_VEC - n_par) + (n_par - alpha * d[None, :]) / gamma
    else:
        r = _N_VEC
    arg = np.sum(r**2, axis=1) - q2_t
    term1 = np.sum(np.exp(-lam * arg) / arg)

    u = 0.5 * np.sqrt(lam) * (_UG + 1.0)
    du = 0.5 * np.sqrt(lam) * _WG
    x = q2_t * u**2
    f2 = np.where(np.abs(x) < 1e-8, 2.0 * q2_t * (1.0 + 0.5 * x + x * x / 6.0), 2.0 * np.expm1(x) / (u**2))
    term2 = gamma * (np.pi**1.5) * (np.sum(f2 * du) - 2.0 / np.sqrt(lam))

    if d2 > 0:
        m_par = (_M_VEC @ dhat)[:, None] * dhat[None, :]
        w2 = np.sum((_M_VEC - m_par)**2, axis=1) + (gamma**2) * np.sum(m_par**2, axis=1)
        phase = np.cos(2.0 * np.pi * alpha * (_M_VEC @ d))
    else:
        w2 = np.sum(_M_VEC**2, axis=1)
        phase = np.ones(len(_M_VEC))
    keep = w2 <= 16.0
    w2 = w2[keep]
    phase = phase[keep]
    t = u**2
    ex = q2_t * t[None, :] - (np.pi**2) * w2[:, None] / t[None, :]
    integrand = np.where(ex > -700, np.exp(np.maximum(ex, -700)) * (2.0 / (u[None, :]**2)), 0.0)
    term3 = gamma * (np.pi**1.5) * np.sum(phase * (integrand @ du))

    Z00 = (term1 + term2 + term3) / np.sqrt(4.0 * np.pi)
    return (2.0 / (np.sqrt(np.pi) * gamma * L)) * Z00


def nonint_poles(d_vec, L_fm, m1, m2):
    L = L_fm / HBARC
    d = np.array(d_vec, dtype=float)
    d2 = np.dot(d, d)
    vals = set()
    for nx in range(-2, 3):
        for ny in range(-2, 3):
            for nz in range(-2, 3):
                p1 = (2.0 * np.pi / L) * np.array([nx, ny, nz])
                p2 = (2.0 * np.pi / L) * (d - np.array([nx, ny, nz]))
                Elab = np.sqrt(m1**2 + np.dot(p1, p1)) + np.sqrt(m2**2 + np.dot(p2, p2))
                s = Elab**2 - (2.0 * np.pi / L)**2 * d2
                if s > (m1 + m2)**2 - 1e-9:
                    q2 = (s - (m1 + m2)**2) * (s - (m1 - m2)**2) / (4.0 * s)
                    if q2 < 0.25:
                        vals.add(round(q2, 7))
    return sorted(vals)


def build_luscher_splines():
    splines = []
    for d in DATA8:
        _, dv, L_fm, m1, m2, _, _, _, q2_fit_i = d
        poles = nonint_poles(dv, L_fm, m1, m2)
        if dv == (0, 0, 0):
            p_lo, p_hi = -0.0435, 0.0
            xg = np.linspace(p_lo, p_hi - 5e-5, 45)
            yg = np.array([(p_hi - x) * luscher_qcot_exact(x, dv, L_fm, m1, m2) for x in xg])
            splines.append(('one_pole', p_lo, p_hi, CubicSpline(xg, yg)))
        else:
            p_lo, p_hi = -0.0435, poles[0]
            for k in range(len(poles)):
                if q2_fit_i < poles[k]:
                    p_hi = poles[k]
                    p_lo = poles[k - 1] if k > 0 else -0.0435
                    break
            if p_lo < -0.04:
                xg = np.linspace(p_lo, p_hi - 5e-5, 50)
                yg = np.array([(p_hi - x) * luscher_qcot_exact(x, dv, L_fm, m1, m2) for x in xg])
                splines.append(('one_pole', p_lo, p_hi, CubicSpline(xg, yg)))
            else:
                xg = np.linspace(p_lo + 5e-5, p_hi - 5e-5, 50)
                yg = np.array([(x - p_lo) * (p_hi - x) * luscher_qcot_exact(x, dv, L_fm, m1, m2) for x in xg])
                splines.append(('two_pole', p_lo, p_hi, CubicSpline(xg, yg)))
    return splines


def solve_fv_fast(splines, idx, qcot_func, q2_guess):
    kind, p_lo, p_hi, sp = splines[idx]
    a, b = p_lo + 2e-4, p_hi - 1e-4
    xs = np.linspace(a, b, 28)
    qc_vals = np.real(qcot_func(xs))
    lu_vals = sp(xs) / (p_hi - xs) if kind == 'one_pole' else sp(xs) / ((xs - p_lo) * (p_hi - xs))
    diff = lu_vals - qc_vals
    roots = []
    for i in range(len(xs) - 1):
        if np.isfinite(diff[i]) and np.isfinite(diff[i + 1]) and diff[i] * diff[i + 1] < 0 and abs(qc_vals[i + 1] - qc_vals[i]) < 15.0:
            def f1(x):
                lv = float(sp(x)) / (p_hi - x) if kind == 'one_pole' else float(sp(x)) / ((x - p_lo) * (p_hi - x))
                return lv - float(np.real(qcot_func(np.array([x]))[0]))
            roots.append(brentq(f1, xs[i], xs[i + 1], xtol=1e-9))
    return min(roots, key=lambda r: abs(r - q2_guess)) if roots else q2_guess


def build_cov(rho_sys=0.5, within_ensemble=True, rho_stat=0.0):
    stat = np.array([d[6] for d in DATA8])
    sys_ = np.array([d[7] for d in DATA8])
    C_stat = np.zeros((8, 8))
    C_sys = np.zeros((8, 8))
    for i in range(8):
        for j in range(8):
            same = (DATA8[i][0] == DATA8[j][0])
            if i == j:
                C_stat[i, j] = stat[i]**2
                C_sys[i, j] = sys_[i]**2
            else:
                if same:
                    C_stat[i, j] = rho_stat * stat[i] * stat[j]
                if (not within_ensemble) or same:
                    C_sys[i, j] = rho_sys * sys_[i] * sys_[j]
    return C_stat, C_sys, C_stat + C_sys


# ==============================================================================
# 3. EXACT 16-DIM SPIN & 9-DIM SU(3)_f FLAVOR ALGEBRA + ANALYTIC CHIRAL EFT LSE
# ==============================================================================
def verify_hqss_ope_and_su3_algebra():
    """Verify 16-dim Pauli HQSS/OPE spin algebra and 9-dim SU(3)_f Gell-Mann flavor algebra."""
    up = np.array([1.0, 0.0], dtype=complex)
    dn = np.array([0.0, 1.0], dtype=complex)
    I2 = np.eye(2, dtype=complex)
    pauli = [
        np.array([[0, 1], [1, 0]], dtype=complex),
        np.array([[0, -1j], [1j, 0]], dtype=complex),
        np.array([[1, 0], [0, -1]], dtype=complex),
    ]

    def op_site(mat, site):
        ops = [I2, I2, I2, I2]
        ops[site] = mat
        return np.kron(np.kron(np.kron(ops[0], ops[1]), ops[2]), ops[3])

    B0 = (np.kron(up, dn) - np.kron(dn, up)) / np.sqrt(2.0)
    Bsz = (np.kron(up, dn) + np.kron(dn, up)) / np.sqrt(2.0)
    Bsx = (-np.kron(up, up) + np.kron(dn, dn)) / np.sqrt(2.0)
    Bsy = 1j * (np.kron(up, up) + np.kron(dn, dn)) / np.sqrt(2.0)
    Bs = [Bsx, Bsy, Bsz]
    psi_BBs = [(np.kron(B0, Bs[a]) - np.kron(Bs[a], B0)) / np.sqrt(2.0) for a in range(3)]
    eps3 = np.zeros((3, 3, 3))
    eps3[0, 1, 2] = eps3[1, 2, 0] = eps3[2, 0, 1] = 1.0
    eps3[0, 2, 1] = eps3[2, 1, 0] = eps3[1, 0, 2] = -1.0
    psi_BsBs = [sum((1j / np.sqrt(2.0)) * eps3[a, i, j] * np.kron(Bs[i], Bs[j])
                    for i in range(3) for j in range(3)) for a in range(3)]

    sigl1_sigl2 = sum(op_site(p, 1) @ op_site(p, 3) for p in pauli)
    basis = [psi_BBs[2], psi_BsBs[2]]
    M_sl = np.array([[np.vdot(a, sigl1_sigl2 @ b) for b in basis] for a in basis]).real
    assert np.max(np.abs(M_sl - np.array([[-1.0, 2.0], [2.0, -1.0]]))) < 1e-14

    k_vec = np.array([0.3, -0.7, 0.5])
    O_k = sum(k_vec[i] * op_site(pauli[i], 1) for i in range(3)) @ sum(k_vec[i] * op_site(pauli[i], 3) for i in range(3))
    k2 = np.dot(k_vec, k_vec)
    kk = np.outer(k_vec, k_vec)
    T11 = np.array([[np.vdot(psi_BBs[a], O_k @ psi_BBs[b]) for b in range(3)] for a in range(3)])
    T12 = np.array([[np.vdot(psi_BBs[a], O_k @ psi_BsBs[b]) for b in range(3)] for a in range(3)])
    T22 = np.array([[np.vdot(psi_BsBs[a], O_k @ psi_BsBs[b]) for b in range(3)] for a in range(3)])
    spin_err = float(max(
        np.max(np.abs(T11 - (-kk))),
        np.max(np.abs(T12 - (k2 * np.eye(3) - kk))),
        np.max(np.abs(T22 - (-kk))),
    ))
    assert spin_err < 1e-14

    # 9-dim SU(3)_f Gell-Mann flavor algebra for pseudoscalar-octet (pi, K, eta_8) exchange:
    lam = [
        np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], dtype=complex),
        np.array([[0, -1j, 0], [1j, 0, 0], [0, 0, 0]], dtype=complex),
        np.array([[1, 0, 0], [0, -1, 0], [0, 0, 0]], dtype=complex),
        np.array([[0, 0, 1], [0, 0, 0], [1, 0, 0]], dtype=complex),
        np.array([[0, 0, -1j], [0, 0, 0], [1j, 0, 0]], dtype=complex),
        np.array([[0, 0, 0], [0, 0, 1], [0, 1, 0]], dtype=complex),
        np.array([[0, 0, 0], [0, 0, -1j], [0, 1j, 0]], dtype=complex),
        np.array([[1, 0, 0], [0, 1, 0], [0, 0, -2]], dtype=complex) / np.sqrt(3.0),
    ]
    u = np.array([1, 0, 0], dtype=complex)
    d = np.array([0, 1, 0], dtype=complex)
    phi_I0 = (np.kron(u, d) - np.kron(d, u)) / np.sqrt(2.0)  # 3bar_A (I=0)
    phi_I1 = (np.kron(u, d) + np.kron(d, u)) / np.sqrt(2.0)  # 6_S (I=1)

    op_pi = sum(np.kron(lam[a], lam[a]) for a in range(3))
    op_K = sum(np.kron(lam[a], lam[a]) for a in range(3, 7))
    op_eta8 = np.kron(lam[7], lam[7])
    op_oct = op_pi + op_K + op_eta8
    # Antiparticle representation (3bar x 3bar -> 3_A for bb ubar dbar): generator -lambda^T
    op_oct_bar = sum(np.kron(-lam[a].T, -lam[a].T) for a in range(8))

    c_pi_0 = np.vdot(phi_I0, op_pi @ phi_I0).real
    c_K_0 = np.vdot(phi_I0, op_K @ phi_I0).real
    c_eta_0 = np.vdot(phi_I0, op_eta8 @ phi_I0).real
    c_oct_0 = np.vdot(phi_I0, op_oct @ phi_I0).real
    c_oct_0_bar = np.vdot(phi_I0, op_oct_bar @ phi_I0).real
    c_oct_1 = np.vdot(phi_I1, op_oct @ phi_I1).real

    flav_err = float(max(
        abs(c_pi_0 - (-3.0)),
        abs(c_K_0 - 0.0),
        abs(c_eta_0 - (1.0 / 3.0)),
        abs(c_oct_0 - (-8.0 / 3.0)),
        abs(c_oct_0_bar - (-8.0 / 3.0)),
        abs(c_oct_1 - (4.0 / 3.0)),
        abs(c_oct_0 / c_pi_0 - SU3_OCTET_RATIO),
    ))
    assert flav_err < 1e-14
    return spin_err, flav_err


def analytic_Im(p_arr, q_arr, m_eff):
    P = p_arr[:, None].astype(np.complex128)
    Q = q_arr[None, :].astype(np.complex128)
    A = P * P + Q * Q + m_eff * m_eff
    B = 2.0 * P * Q
    w = B / A
    small = np.abs(w) < 0.25
    I0 = np.empty_like(A)
    I1 = np.empty_like(A)
    I2 = np.empty_like(A)
    I3 = np.empty_like(A)
    if np.any(small):
        ws, As = w[small], A[small]
        w2 = ws * ws
        s0 = np.zeros_like(ws); s1 = np.zeros_like(ws)
        s2 = np.zeros_like(ws); s3 = np.zeros_like(ws)
        wp = np.ones_like(ws)
        for k in range(14):
            s0 += wp / (2 * k + 1)
            s1 += wp / (2 * k + 3)
            s2 += wp / (2 * k + 3)
            s3 += wp / (2 * k + 5)
            wp = wp * w2
        I0[small] = s0 / As
        I1[small] = -(ws * s1) / As
        I2[small] = s2 / As
        I3[small] = -(ws * s3) / As
    if np.any(~small):
        Al, Bl = A[~small], B[~small]
        i0 = np.log((Al + Bl) / (Al - Bl)) / (2.0 * Bl)
        i1 = (1.0 - Al * i0) / Bl
        i2 = -Al * i1 / Bl
        i3 = (1.0 / 3.0 - Al * i2) / Bl
        I0[~small] = i0; I1[~small] = i1; I2[~small] = i2; I3[~small] = i3
    return I0, I1, I2, I3


def analytic_ope_blocks(p_arr, q_arr, m_eff, gP, Lam, is_offdiag=False, include_D=True):
    P = p_arr[:, None].astype(np.complex128)
    Q = q_arr[None, :].astype(np.complex128)
    reg = np.exp(-((P * P)**3 + (Q * Q)**3) / (Lam**6))
    I0, I1, I2, I3 = analytic_Im(p_arr, q_arr, m_eff)
    m2 = m_eff * m_eff
    Vss = (+gP * m2 if not is_offdiag else -2.0 * gP * m2) * I0 * reg
    if not include_D:
        z0 = np.zeros_like(Vss)
        return Vss, z0, z0, z0
    c_sd = 3.0 * gP / np.sqrt(2.0)
    Vsd = c_sd * ((2.0 / 3.0) * Q * Q * I0 + (4.0 / 3.0) * P * Q * I1 + P * P * (I2 - I0 / 3.0)) * reg
    Vds = c_sd * ((2.0 / 3.0) * P * P * I0 + (4.0 / 3.0) * P * Q * I1 + Q * Q * (I2 - I0 / 3.0)) * reg
    dd_core = 1.5 * ((P * P + Q * Q) * ((2.0 / 3.0) * I2 - (2.0 / 9.0) * I0) + P * Q * (I3 - I1 / 9.0))
    if not is_offdiag:
        Vdd = (-3.0 * gP) * dd_core * reg
    else:
        Vdd = (+3.0 * gP) * (-1.5 * m2 * (I2 - I0 / 3.0) - dd_core) * reg
    return Vss, Vsd, Vds, Vdd


class AnalyticChiralEFT:
    """Momentum-space ChEFT Lippmann-Schwinger solver supporting SU(3) pi+eta_8 and physical eta."""

    def __init__(self, m1, m2, mpi, g_b, f_pi, Lam=0.9, include_ope=True, include_D=False,
                 include_BsBs=False, N_gl=44, flav_scale=1.0, m_eta=None, f_eta=None, eta_scale=-1.0 / 9.0):
        self.m1, self.m2, self.mpi = m1, m2, mpi
        self.g_b_val, self.f_pi_val = g_b, f_pi
        self.flav_scale = flav_scale
        self.m_eta = m_eta
        self.f_eta = f_eta if f_eta is not None else f_pi
        self.eta_scale = eta_scale
        self.mu1 = m1 * m2 / (m1 + m2)
        self.mu2_red = 0.5 * m2
        self.Delta = m2 - m1
        self.mu_ex = np.sqrt(mpi**2 - self.Delta**2)
        self.mu12 = np.sqrt(mpi**2 - 0.25 * self.Delta**2)
        self.gP = (g_b**2 / (4.0 * f_pi**2)) if include_ope else 0.0
        self.Lam = Lam
        self.include_ope = include_ope
        self.include_D = include_D
        self.include_BsBs = include_BsBs
        self.N_gl = N_gl
        self.kmax = 2.5 * Lam
        xg, wg = np.polynomial.legendre.leggauss(N_gl)
        self.k = 0.5 * self.kmax * (xg + 1.0)
        self.dk = 0.5 * self.kmax * wg
        self.channels = [('BB*', 'S')]
        if include_D:
            self.channels.append(('BB*', 'D'))
        if include_BsBs:
            self.channels.append(('B*B*', 'S'))
            if include_D:
                self.channels.append(('B*B*', 'D'))
        self.nch = len(self.channels)
        self.Vope_kk = self._build_ope(self.k, self.k)
        self._spline_cache = None

    def _place(self, V, M, N, r0, c0, blks):
        Vss, Vsd, Vds, Vdd = blks
        V[r0 * M:(r0 + 1) * M, c0 * N:(c0 + 1) * N] = Vss
        if self.include_D:
            V[r0 * M:(r0 + 1) * M, (c0 + 1) * N:(c0 + 2) * N] = Vsd
            V[(r0 + 1) * M:(r0 + 2) * M, c0 * N:(c0 + 1) * N] = Vds
            V[(r0 + 1) * M:(r0 + 2) * M, (c0 + 1) * N:(c0 + 2) * N] = Vdd

    def _build_ope(self, p_arr, q_arr):
        M, N = len(p_arr), len(q_arr)
        V = np.zeros((self.nch * M, self.nch * N), dtype=np.complex128)
        if not self.include_ope or self.gP == 0.0:
            return V
        gP_pi = self.gP * self.flav_scale
        b11 = analytic_ope_blocks(p_arr, q_arr, self.mu_ex, gP_pi, self.Lam, False, self.include_D)
        self._place(V, M, N, 0, 0, b11)
        if self.include_BsBs:
            b2 = 2 if self.include_D else 1
            b22 = analytic_ope_blocks(p_arr, q_arr, self.mpi, gP_pi, self.Lam, False, self.include_D)
            b12 = analytic_ope_blocks(p_arr, q_arr, self.mu12, gP_pi, self.Lam, True, self.include_D)
            self._place(V, M, N, b2, b2, b22)
            self._place(V, M, N, 0, b2, b12)
            self._place(V, M, N, b2, 0, b12)
        if self.m_eta is not None:
            gP_eta = (self.g_b_val**2 / (4.0 * self.f_eta**2)) * self.eta_scale
            mu_ex_eta = np.sqrt(self.m_eta**2 - self.Delta**2)
            mu12_eta = np.sqrt(self.m_eta**2 - 0.25 * self.Delta**2)
            V_eta = np.zeros_like(V)
            e11 = analytic_ope_blocks(p_arr, q_arr, mu_ex_eta, gP_eta, self.Lam, False, self.include_D)
            self._place(V_eta, M, N, 0, 0, e11)
            if self.include_BsBs:
                b2 = 2 if self.include_D else 1
                e22 = analytic_ope_blocks(p_arr, q_arr, self.m_eta, gP_eta, self.Lam, False, self.include_D)
                e12 = analytic_ope_blocks(p_arr, q_arr, mu12_eta, gP_eta, self.Lam, True, self.include_D)
                self._place(V_eta, M, N, b2, b2, e22)
                self._place(V_eta, M, N, 0, b2, e12)
                self._place(V_eta, M, N, b2, 0, e12)
            V = V + V_eta
        return V

    def _add_ct(self, V, p_arr, q_arr, params):
        M, N = len(p_arr), len(q_arr)
        P = p_arr[:, None]; Q = q_arr[None, :]
        reg = np.exp(-((P * P)**3 + (Q * Q)**3) / (self.Lam**6))
        if not self.include_BsBs:
            C0, C2 = params
            V[:M, :N] += (C0 + C2 * (P * P + Q * Q)) * reg
        else:
            Cd, C2d, Cf = params
            b2 = 2 if self.include_D else 1
            Vd = (Cd + C2d * (P * P + Q * Q)) * reg
            Vo = Cf * reg
            V[:M, :N] += Vd
            V[b2 * M:(b2 + 1) * M, b2 * N:(b2 + 1) * N] += Vd
            V[:M, b2 * N:(b2 + 1) * N] += Vo
            V[b2 * M:(b2 + 1) * M, :N] += Vo

    def _weights_for_E(self, E_rel):
        q1 = np.sqrt(complex(2.0 * self.mu1 * E_rel))
        if q1.imag < 0:
            q1 = -q1
        q2 = None
        if self.include_BsBs:
            q2 = np.sqrt(complex(2.0 * self.mu2_red * (E_rel - self.Delta)))
            if q2.imag < 0:
                q2 = -q2
        q_ch = [q1 if c[0] == 'BB*' else q2 for c in self.channels]
        mu_ch = [self.mu1 if c[0] == 'BB*' else self.mu2_red for c in self.channels]
        wk_list, wq_list = [], []
        for qc, muc in zip(q_ch, mu_ch):
            qc2 = qc * qc
            denom = qc2 - self.k**2
            wk_c = self.dk * (self.k**2) * (muc / (np.pi**2)) / denom
            if abs(qc) < 1e-9:
                int_sub = -1.0 / self.kmax
            elif abs(qc.imag) < 1e-12 and 0 < qc.real < self.kmax:
                int_sub = (np.log((self.kmax + qc.real) / (self.kmax - qc.real)) - 1j * np.pi) / (2.0 * qc.real)
            else:
                int_sub = np.log((qc + self.kmax) / (qc - self.kmax)) / (2.0 * qc)
            wq_c = (muc / (np.pi**2)) * qc2 * (int_sub - np.sum(self.dk / denom))
            wk_list.append(wk_c)
            wq_list.append(wq_c)
        return q1, q2, np.concatenate(wk_list), np.array(wq_list, dtype=np.complex128)

    def _ope_at_q(self, q1, q2):
        if not self.include_BsBs:
            qa = np.array([q1], dtype=np.complex128)
            return self._build_ope(self.k, qa), self._build_ope(qa, self.k), self._build_ope(qa, qa)
        q1a = np.array([q1], dtype=np.complex128)
        q2a = np.array([q2], dtype=np.complex128)
        b2 = 2 if self.include_D else 1
        Vkq1 = self._build_ope(self.k, q1a); Vkq2 = self._build_ope(self.k, q2a)
        Vqk1 = self._build_ope(q1a, self.k); Vqk2 = self._build_ope(q2a, self.k)
        Vqq11 = self._build_ope(q1a, q1a);   Vqq22 = self._build_ope(q2a, q2a)
        Vqq12 = self._build_ope(q1a, q2a);   Vqq21 = self._build_ope(q2a, q1a)
        V_kq = np.hstack([Vkq1[:, :b2], Vkq2[:, b2:]])
        V_qk = np.vstack([Vqk1[:b2, :], Vqk2[b2:, :]])
        V_qq = np.block([[Vqq11[:b2, :b2], Vqq12[:b2, b2:]], [Vqq21[b2:, :b2], Vqq22[b2:, b2:]]])
        return V_kq, V_qk, V_qq

    def bound_states_exact(self, params):
        V_kk = np.real(self.Vope_kk.copy())
        self._add_ct(V_kk, self.k, self.k, params)
        V_kk = np.real(V_kk)
        w = self.dk * (self.k**2) / (2.0 * np.pi**2)
        sw = np.tile(np.sqrt(w), self.nch)
        T_diag = [(self.k**2) / (2.0 * self.mu1) if c[0] == 'BB*' else self.Delta + (self.k**2) / (2.0 * self.mu2_red)
                  for c in self.channels]
        H = np.diag(np.concatenate(T_diag)) + (sw[:, None] * V_kk * sw[None, :])
        evals = np.linalg.eigvalsh(H)
        return [float(e * 1000.0) for e in evals if e < -1e-6]

    def t_onshell_E(self, E_rel, params, sheet1=1, sheet2=1):
        q1, q2, wk, wq = self._weights_for_E(E_rel)
        N, nch = self.N_gl, self.nch
        V_kk = self.Vope_kk.copy()
        self._add_ct(V_kk, self.k, self.k, params)
        V_kq, V_qk, V_qq = self._ope_at_q(q1, q2)
        if not self.include_BsBs:
            qa = np.array([q1], dtype=np.complex128)
            self._add_ct(V_kq, self.k, qa, params)
            self._add_ct(V_qk, qa, self.k, params)
            self._add_ct(V_qq, qa, qa, params)
        else:
            q1a = np.array([q1], dtype=np.complex128); q2a = np.array([q2], dtype=np.complex128)
            b2 = 2 if self.include_D else 1
            z_kq1 = np.zeros((nch * N, nch), dtype=np.complex128); self._add_ct(z_kq1, self.k, q1a, params)
            z_kq2 = np.zeros((nch * N, nch), dtype=np.complex128); self._add_ct(z_kq2, self.k, q2a, params)
            z_qk1 = np.zeros((nch, nch * N), dtype=np.complex128); self._add_ct(z_qk1, q1a, self.k, params)
            z_qk2 = np.zeros((nch, nch * N), dtype=np.complex128); self._add_ct(z_qk2, q2a, self.k, params)
            z_qq11 = np.zeros((nch, nch), dtype=np.complex128);    self._add_ct(z_qq11, q1a, q1a, params)
            z_qq22 = np.zeros((nch, nch), dtype=np.complex128);    self._add_ct(z_qq22, q2a, q2a, params)
            z_qq12 = np.zeros((nch, nch), dtype=np.complex128);    self._add_ct(z_qq12, q1a, q2a, params)
            z_qq21 = np.zeros((nch, nch), dtype=np.complex128);    self._add_ct(z_qq21, q2a, q1a, params)
            V_kq += np.hstack([z_kq1[:, :b2], z_kq2[:, b2:]])
            V_qk += np.vstack([z_qk1[:b2, :], z_qk2[b2:, :]])
            V_qq += np.block([[z_qq11[:b2, :b2], z_qq12[:b2, b2:]], [z_qq21[b2:, :b2], z_qq22[b2:, b2:]]])

        dim_k = nch * N
        M = np.zeros((dim_k + nch, dim_k + nch), dtype=np.complex128)
        M[:dim_k, :dim_k] = np.eye(dim_k) - V_kk * wk[None, :]
        M[:dim_k, dim_k:] = -V_kq * wq[None, :]
        M[dim_k:, :dim_k] = -V_qk * wk[None, :]
        M[dim_k:, dim_k:] = np.eye(nch) - V_qq * wq[None, :]
        T_11 = np.linalg.solve(M, np.vstack([V_kq, V_qq]))[dim_k:, :]
        if sheet1 == 1 and sheet2 == 1:
            return T_11
        T_inv = np.linalg.inv(T_11)
        for c, (ch_name, _) in enumerate(self.channels):
            if ch_name == 'BB*' and sheet1 == 2:
                T_inv[c, c] -= 1j * q1 * (self.mu1 / np.pi)
            if ch_name == 'B*B*' and sheet2 == 2:
                T_inv[c, c] -= 1j * q2 * (self.mu2_red / np.pi)
        return np.linalg.inv(T_inv)

    def _init_spline_cache(self):
        """Cache parameter-independent OPE blocks and Green weights at the 18 fixed q2 nodes."""
        q2_nodes = np.linspace(-0.0425, 0.120, 18)
        nn = len(q2_nodes)
        N, nch = self.N_gl, self.nch
        dim = nch * N + nch
        dim_k = nch * N
        Vope_all = np.zeros((nn, dim, dim), dtype=np.complex128)
        w_all = np.zeros((nn, dim), dtype=np.complex128)
        q1_all = np.zeros(nn, dtype=np.complex128)
        q2_all = np.zeros(nn, dtype=np.complex128)
        for j, q2 in enumerate(q2_nodes):
            q1, q2c, wk, wq = self._weights_for_E(q2 / (2.0 * self.mu1))
            V_kq, V_qk, V_qq = self._ope_at_q(q1, q2c)
            Vope_all[j, :dim_k, :dim_k] = self.Vope_kk
            Vope_all[j, :dim_k, dim_k:] = V_kq
            Vope_all[j, dim_k:, :dim_k] = V_qk
            Vope_all[j, dim_k:, dim_k:] = V_qq
            w_all[j, :dim_k] = wk
            w_all[j, dim_k:] = wq
            q1_all[j] = q1
            q2_all[j] = 0.0 if q2c is None else q2c
        # Precompute contact-term basis matrices (C0, C2[, Cf]) over the 18 nodes:
        eye_all = np.broadcast_to(np.eye(dim, dtype=np.complex128), (nn, dim, dim))
        reg_k = np.exp(-((self.k**2)**3) / (self.Lam**6))
        reg_q1 = np.exp(-((q1_all**2)**3) / (self.Lam**6))
        if not self.include_BsBs:
            B0 = np.zeros((nn, dim, dim), dtype=np.complex128)
            B2 = np.zeros((nn, dim, dim), dtype=np.complex128)
            r_kk = np.outer(reg_k, reg_k)
            k2_kk = self.k[:, None]**2 + self.k[None, :]**2
            B0[:, :N, :N] = r_kk[None, :, :]
            B2[:, :N, :N] = (k2_kk * r_kk)[None, :, :]
            r_kq = reg_k[None, :, None] * reg_q1[:, None, None]
            k2_kq = self.k[None, :, None]**2 + (q1_all[:, None, None]**2)
            B0[:, :N, dim_k:dim_k + 1] = r_kq
            B2[:, :N, dim_k:dim_k + 1] = k2_kq * r_kq
            B0[:, dim_k:dim_k + 1, :N] = np.swapaxes(r_kq, 1, 2)
            B2[:, dim_k:dim_k + 1, :N] = np.swapaxes(k2_kq * r_kq, 1, 2)
            r_qq = reg_q1 * reg_q1
            B0[:, dim_k, dim_k] = r_qq
            B2[:, dim_k, dim_k] = 2.0 * (q1_all**2) * r_qq
            ct_basis = (B0, B2)
        else:
            b2 = 2 if self.include_D else 1
            reg_q2 = np.exp(-((q2_all**2)**3) / (self.Lam**6))
            B0 = np.zeros((nn, dim, dim), dtype=np.complex128)
            B2 = np.zeros((nn, dim, dim), dtype=np.complex128)
            Bf = np.zeros((nn, dim, dim), dtype=np.complex128)
            r_kk = np.outer(reg_k, reg_k)
            k2_kk = self.k[:, None]**2 + self.k[None, :]**2
            # Diagonal S-wave blocks (channel 0 = BB* S, channel b2 = B*B* S):
            s0, s1 = 0, b2 * N
            q0i, q1i = dim_k, dim_k + b2
            B0[:, s0:s0 + N, s0:s0 + N] = r_kk[None, :, :]
            B0[:, s1:s1 + N, s1:s1 + N] = r_kk[None, :, :]
            B2[:, s0:s0 + N, s0:s0 + N] = (k2_kk * r_kk)[None, :, :]
            B2[:, s1:s1 + N, s1:s1 + N] = (k2_kk * r_kk)[None, :, :]
            Bf[:, s0:s0 + N, s1:s1 + N] = r_kk[None, :, :]
            Bf[:, s1:s1 + N, s0:s0 + N] = r_kk[None, :, :]
            # k-q and q-k blocks:
            rkq1 = reg_k[None, :] * reg_q1[:, None]
            rkq2 = reg_k[None, :] * reg_q2[:, None]
            k2q1 = self.k[None, :]**2 + q1_all[:, None]**2
            k2q2 = self.k[None, :]**2 + q2_all[:, None]**2
            B0[:, s0:s0 + N, q0i] = rkq1; B0[:, q0i, s0:s0 + N] = rkq1
            B0[:, s1:s1 + N, q1i] = rkq2; B0[:, q1i, s1:s1 + N] = rkq2
            B2[:, s0:s0 + N, q0i] = k2q1 * rkq1; B2[:, q0i, s0:s0 + N] = k2q1 * rkq1
            B2[:, s1:s1 + N, q1i] = k2q2 * rkq2; B2[:, q1i, s1:s1 + N] = k2q2 * rkq2
            Bf[:, s0:s0 + N, q1i] = rkq2; Bf[:, q1i, s0:s0 + N] = rkq2
            Bf[:, s1:s1 + N, q0i] = rkq1; Bf[:, q0i, s1:s1 + N] = rkq1
            # q-q block:
            B0[:, q0i, q0i] = reg_q1**2; B0[:, q1i, q1i] = reg_q2**2
            B2[:, q0i, q0i] = 2.0 * (q1_all**2) * (reg_q1**2)
            B2[:, q1i, q1i] = 2.0 * (q2_all**2) * (reg_q2**2)
            Bf[:, q0i, q1i] = reg_q1 * reg_q2; Bf[:, q1i, q0i] = reg_q1 * reg_q2
            ct_basis = (B0, B2, Bf)
        self._spline_cache = (q2_nodes, q1_all, Vope_all, w_all, eye_all, ct_basis, dim_k)

    def make_qcot_spline(self, params):
        if self._spline_cache is None:
            self._init_spline_cache()
        q2_nodes, q1_all, Vope_all, w_all, eye_all, ct_basis, dim_k = self._spline_cache
        if not self.include_BsBs:
            C0, C2 = params
            V_all = Vope_all + C0 * ct_basis[0] + C2 * ct_basis[1]
        else:
            Cd, C2d, Cf = params
            V_all = Vope_all + Cd * ct_basis[0] + C2d * ct_basis[1] + Cf * ct_basis[2]
        M_all = eye_all - V_all * w_all[:, None, :]
        rhs_all = V_all[:, :, dim_k:]
        sol_all = np.linalg.solve(M_all, rhs_all)
        T_vals = sol_all[:, dim_k, 0]
        K_vals = np.real(T_vals / (-(2.0 * np.pi / self.mu1) + 1j * q1_all * T_vals))
        sp_K = CubicSpline(q2_nodes, K_vals)
        return lambda x: 1.0 / sp_K(x)

    def det_inv_T_E(self, E_rel, params, sheet1=2, sheet2=1):
        T_11 = self.t_onshell_E(E_rel, params, 1, 1)
        T_inv = np.linalg.inv(T_11)
        q1 = np.sqrt(complex(2.0 * self.mu1 * E_rel))
        if q1.imag < 0:
            q1 = -q1
        if self.include_BsBs:
            q2 = np.sqrt(complex(2.0 * self.mu2_red * (E_rel - self.Delta)))
            if q2.imag < 0:
                q2 = -q2
        for c, (ch_name, _) in enumerate(self.channels):
            if ch_name == 'BB*' and sheet1 == 2:
                T_inv[c, c] -= 1j * q1 * (self.mu1 / np.pi)
            if ch_name == 'B*B*' and sheet2 == 2:
                T_inv[c, c] -= 1j * q2 * (self.mu2_red / np.pi)
        return np.linalg.det(T_inv)


def find_poles_clean(eft, params):
    s1 = eft.bound_states_exact(params)
    E_lhc = -(0.5 * eft.mu_ex)**2 / (2.0 * eft.mu1)
    s2v = []
    Evs = np.linspace(E_lhc + 5e-5, -5e-6, 26)
    dvs = [eft.det_inv_T_E(E, params, 2, 1).real for E in Evs]
    for i in range(len(Evs) - 1):
        if np.isfinite(dvs[i]) and np.isfinite(dvs[i + 1]) and dvs[i] * dvs[i + 1] < 0 and abs(dvs[i]) < 1e4 and abs(dvs[i + 1]) < 1e4:
            rt = brentq(lambda E: eft.det_inv_T_E(E, params, 2, 1).real, Evs[i], Evs[i + 1])
            if abs(eft.det_inv_T_E(rt, params, 2, 1)) < 1e-4:
                s2v.append(rt * 1000.0)
    s2r = []
    seeds = [(-0.0023, -0.0040), (-0.0031, -0.0031), (-0.0010, -0.0010),
             (-0.0005, -0.0008), (-0.0055, -0.0020), (0.0010, -0.0030)]
    for Er0, Ei0 in seeds:
        sol = root(lambda xy: [eft.det_inv_T_E(xy[0] + 1j * xy[1], params, 2, 1).real,
                               eft.det_inv_T_E(xy[0] + 1j * xy[1], params, 2, 1).imag],
                   [Er0, Ei0], tol=1e-10)
        if sol.success and sol.x[1] < -1e-5:
            Ec = sol.x[0] + 1j * sol.x[1]
            if abs(eft.det_inv_T_E(Ec, params, 2, 1)) < 1e-6:
                s2r.append(Ec * 1000.0)
                break
    qz = []
    if eft.include_ope:
        Es_z = np.linspace(E_lhc + 5e-5, -1e-5, 22)
        Ts = [eft.t_onshell_E(E, params, 1, 1)[0, 0].real for E in Es_z]
        for i in range(len(Es_z) - 1):
            if Ts[i] * Ts[i + 1] < 0 and abs(Ts[i]) < 1e3 and abs(Ts[i + 1]) < 1e3:
                Ez = brentq(lambda E: eft.t_onshell_E(E, params, 1, 1)[0, 0].real, Es_z[i], Es_z[i + 1])
                qz.append(Ez * 1000.0)
    return s1, s2v, s2r, qz


# ==============================================================================
# 4. N/D ERE WITH u-CHANNEL PSEUDOSCALAR LHC (Du-Wu-Guo 2502.19774 / 2601.04989)
# ==============================================================================
def L_u(k2, mu_plus, eta):
    k2 = np.asarray(k2, dtype=np.complex128)
    out = np.empty_like(k2)
    small = np.abs(k2) < 1e-8 * mu_plus**2
    if np.any(small):
        z = k2[small] / (0.25 * mu_plus**2)
        out[small] = -(1.0 / mu_plus**2) * ((1 - eta**2) - 0.5 * (1 - eta**4) * z + (1 - eta**6) * z**2 / 3.0)
    if np.any(~small):
        ks = k2[~small]
        out[~small] = -(1.0 / (4.0 * ks)) * np.log((0.25 * mu_plus**2 + ks) / (0.25 * mu_plus**2 + (eta**2) * ks))
    return out


def dR_u(k2, mu_plus, eta):
    k2 = np.asarray(k2, dtype=np.complex128)
    k = np.sqrt(k2)
    out = np.empty_like(k2)
    small = np.abs(k2) < 1e-8 * mu_plus**2
    if np.any(small):
        ks2 = k2[small]
        out[small] = -(1.0 - eta) / mu_plus + (4.0 / (3.0 * mu_plus**3)) * (1.0 - eta**3) * ks2
    if np.any(~small):
        kk = k[~small]
        out[~small] = (1j / (4.0 * kk)) * (
            np.log((0.5 * mu_plus + 1j * kk) / (0.5 * mu_plus - 1j * kk))
            - np.log((0.5 * mu_plus + 1j * eta * kk) / (0.5 * mu_plus - 1j * eta * kk))
        )
    return out


def f_pi_chiral(mpi):
    f0, fph, mph = 0.085, 0.0921, 0.135
    xi, xil = mpi / mph, 0.420 / mph
    ll = (mph**2 / (8.0 * np.pi**2 * f0**2)) * (xil**2) * np.log(xil)
    cf = ((0.1055 / fph - 1.0) + ll) / (xil**2 - 1.0)
    return fph * (1.0 + cf * (xi**2 - 1.0) - (mph**2 / (8.0 * np.pi**2 * f0**2)) * (xi**2) * np.log(xi))


# ==============================================================================
# 5. DIRECT 3D CUBIC-BOX PLANE-WAVE FINITE-VOLUME HAMILTONIAN (Meng et al. 2312.01930)
# ==============================================================================
def fv_pw_000_ground_scattering(L_fm, m1, m2, mpi, g_b, f_pi, C0, C2, Lam=0.9, flav_scale=SU3_OCTET_RATIO):
    L = L_fm / HBARC
    mu_red = m1 * m2 / (m1 + m2)
    mu_ex2 = mpi**2 - (m2 - m1)**2
    gP = (g_b**2 / (4.0 * f_pi**2)) * flav_scale
    p0 = 2.0 * np.pi / L
    p_cut = 1.9 * Lam
    nmax = int(np.ceil(p_cut / p0))
    shells = {}
    for nx in range(-nmax, nmax + 1):
        for ny in range(-nmax, nmax + 1):
            for nz in range(-nmax, nmax + 1):
                pm = p0 * np.sqrt(nx * nx + ny * ny + nz * nz)
                if pm <= p_cut:
                    key = tuple(sorted((abs(nx), abs(ny), abs(nz))))
                    shells.setdefault(key, []).append(np.array([nx, ny, nz], dtype=float) * p0)
    keys = sorted(shells.keys(), key=lambda k: k[0]**2 + k[1]**2 + k[2]**2)
    ns = len(keys)
    mult = np.array([len(shells[k]) for k in keys], dtype=float)
    pmag = np.array([np.linalg.norm(shells[k][0]) for k in keys])
    reg = np.exp(-((pmag**2)**3) / (Lam**6))
    H = np.zeros((ns, ns))
    for i, ki in enumerate(keys):
        pi_vec = shells[ki][0]
        H[i, i] = (pmag[i]**2) / (2.0 * mu_red)
        for j in range(i, ns):
            pjs = np.array(shells[keys[j]])
            v_ct = (C0 + C2 * (pmag[i]**2 + pmag[j]**2)) * reg[i] * reg[j]
            k2s = np.sum((pi_vec[None, :] + pjs)**2, axis=1)
            v_ope = gP * mu_ex2 * np.mean(1.0 / (k2s + mu_ex2)) * reg[i] * reg[j]
            val = (np.sqrt(mult[i] * mult[j]) / (L**3)) * (v_ct + v_ope)
            H[i, j] += val
            if i != j:
                H[j, i] += val
    evals = np.linalg.eigvalsh(H)
    return 2.0 * mu_red * evals[0], ns


# ==============================================================================
# 6. ILLUSTRATIVE TWO-POLE COUPLED-CHANNEL MODEL (BARE COMPACT LEVEL + BB* CONTINUUM)
# ==============================================================================
class TwoPoleIllustrative(AnalyticChiralEFT):
    def t_onshell_2p(self, E_rel, C0, C2, gT, E0, sheet1=1):
        return self.t_onshell_E(E_rel, [C0 + (gT**2) / (E_rel - E0), C2], sheet1=sheet1, sheet2=1)

    def make_qcot_spline_2p(self, C0, C2, gT, E0):
        if self._spline_cache is None:
            self._init_spline_cache()
        q2_nodes, q1_all, Vope_all, w_all, eye_all, ct_basis, dim_k = self._spline_cache
        E_nodes = q2_nodes / (2.0 * self.mu1)
        C0_eff = C0 + (gT**2) / (E_nodes - E0)
        V_all = Vope_all + C0_eff[:, None, None] * ct_basis[0] + C2 * ct_basis[1]
        M_all = eye_all - V_all * w_all[:, None, :]
        sol_all = np.linalg.solve(M_all, V_all[:, :, dim_k:])
        T_vals = sol_all[:, dim_k, 0]
        K_vals = np.real(T_vals / (-(2.0 * np.pi / self.mu1) + 1j * q1_all * T_vals))
        sp_K = CubicSpline(q2_nodes, K_vals)
        return lambda x: 1.0 / sp_K(x)

    def bound_states_2p(self, C0, C2, gT, E0):
        N = self.N_gl
        V_kk = np.real(self.Vope_kk.copy())
        self._add_ct(V_kk, self.k, self.k, [C0, C2])
        V_kk = np.real(V_kk)
        sw = np.sqrt(self.dk * (self.k**2) / (2.0 * np.pi**2))
        H_bb = np.diag((self.k**2) / (2.0 * self.mu1)) + (sw[:, None] * V_kk * sw[None, :])
        fT = gT * np.exp(-((self.k**2)**3) / (self.Lam**6)) * sw
        H = np.zeros((N + 1, N + 1))
        H[:N, :N] = H_bb
        H[:N, N] = fT
        H[N, :N] = fT
        H[N, N] = E0
        evals, evecs = np.linalg.eigh(H)
        return [(float(e * 1000.0), float(evecs[N, i]**2), 1.0 - float(evecs[N, i]**2))
                for i, e in enumerate(evals) if e < -1e-6]


# ==============================================================================
# 7. LO XEFT M1 RADIATIVE DECAY WIDTH Gamma(T_bb'^- -> B^- Bbar^0 gamma)
# ==============================================================================
def gamma_rad_Tbb_prime(E_B_MeV, g_Bd=+0.86, g_Bu=-1.44, interference=True):
    m_Bm, m_B0, m_Bst = 5.27934, 5.27965, 5.32471
    m_B_avg = 0.5 * (m_Bm + m_B0)
    mu_BB = m_Bm * m_B0 / (m_Bm + m_B0)
    mu_BBs = m_B_avg * m_Bst / (m_B_avg + m_Bst)
    Delta_phys = m_Bst - m_B_avg
    E_B = E_B_MeV / 1000.0
    gam = np.sqrt(2.0 * mu_BBs * E_B)
    E_g_top = 2.0 * m_B_avg * (np.sqrt(1.0 + (Delta_phys - E_B) / m_B_avg) - 1.0)

    def dG(Eg):
        p2 = 2.0 * mu_BB * (Delta_phys - E_B - Eg - Eg * Eg / (4.0 * m_B_avg))
        if p2 <= 0:
            return 0.0
        p = np.sqrt(p2)
        A = p2 + 0.25 * Eg * Eg + gam * gam
        B = p * Eg
        Id = 1.0 / (A * A - B * B)
        Ic = 1.0 / (A * A) if B < 1e-10 * A else np.log((A + B) / (A - B)) / (2.0 * A * B)
        ang = 4.0 * np.pi * gam * ((g_Bd**2 + g_Bu**2) * Id - (2.0 * g_Bd * g_Bu * Ic if interference else 0.0))
        return (ALPHA_EM / 3.0) * (Eg**3) * (mu_BB * p / (2.0 * np.pi**2)) * ang

    pts = [max(0.0, E_g_top - c * E_B) for c in [10.0, 2.0, 0.5, 0.1]]
    val, _ = quad(dG, 0.0, E_g_top, points=pts, epsabs=1e-13, epsrel=1e-10, limit=300)
    return float(val * 1e6)


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    summary = {}
    print("=" * 84)
    print("PC-001487 INDEPENDENT VERIFICATION SUITE (REVISED: SU(3) pi + eta_8 EXCHANGE)")
    print("=" * 84)

    # --- PILLAR 1: Exact Data Extraction, Round-Trip Luscher, & Spin x SU(3)_f Algebra ---
    print("\n[1] EWALD LUSCHER ROUND-TRIP & 144-DIM SPIN x SU(3)_f ALGEBRA VERIFICATION")
    ew_vals = [luscher_qcot_exact(0.05, (0, 1, 1), 32 * 0.0749, 5.398, 5.435, lam=L) for L in [0.6, 1.0, 1.6]]
    ew_spread = max(ew_vals) - min(ew_vals)
    assert ew_spread < 1e-12
    print(f"  Ewald lambda-invariance (0.6, 1.0, 1.6): max spread = {ew_spread:.2e} GeV [PASS]")

    mpi_deduced = []
    max_fig14_diff = 0.0
    for idx, (q2m_14, qcotm_14) in FIG614_POINTS.items():
        d = DATA8[idx]
        mpi_deduced.append(np.sqrt(d[5] / q2m_14))
        qcot_lu = luscher_qcot_exact(d[5], d[1], d[2], d[3], d[4])
        max_fig14_diff = max(max_fig14_diff, abs(qcot_lu / 0.420 - qcotm_14))
    mpi_mean = float(np.mean(mpi_deduced))
    assert abs(mpi_mean - 0.420) < 2e-5 and max_fig14_diff < 5e-5
    print(f"  Deduced m_pi = {mpi_mean:.6f} GeV; Fig.6.13 -> Fig.6.14 round-trip max diff = {max_fig14_diff:.2e} [PASS]")

    q2_red = np.array([d[8] for d in DATA8])
    qc_red = np.array([luscher_qcot_exact(d[8], d[1], d[2], d[3], d[4]) for d in DATA8])
    c1_st, c0_st = np.polyfit(q2_red, qc_red, 1)
    max_red_resid = float(np.max(np.abs(c0_st + c1_st * q2_red - qc_red)))
    a0_st, r0_st = -HBARC / c0_st, 2.0 * c1_st * HBARC
    assert max_red_resid < 2e-5 and abs(a0_st - (-1.6835)) < 0.002 and abs(r0_st - 0.3828) < 0.002
    print(f"  Stump 8 red squares linear ERE: a0 = {a0_st:.4f} fm, r0 = {r0_st:+.4f} fm (max resid = {max_red_resid:.2e} GeV) [PASS]")

    splines = build_luscher_splines()
    max_sp_err = 0.0
    for idx, d in enumerate(DATA8):
        kind, p_lo, p_hi, sp = splines[idx]
        for x in [d[5], d[8]]:
            ex = luscher_qcot_exact(x, d[1], d[2], d[3], d[4])
            ap = float(sp(x)) / (p_hi - x) if kind == 'one_pole' else float(sp(x)) / ((x - p_lo) * (p_hi - x))
            max_sp_err = max(max_sp_err, abs(ex - ap))
    assert max_sp_err < 1e-7
    print(f"  Pole-factored Luscher splines max error: {max_sp_err:.2e} GeV [PASS]")

    spin_err, flav_err = verify_hqss_ope_and_su3_algebra()
    p_chk = np.array([0.0, 0.15, 0.55, 0.12j, -0.05 + 0.11j])
    q_chk = np.array([0.0, 0.25, 0.42, 0.08j, 0.04 + 0.09j])
    za, wa = np.polynomial.legendre.leggauss(64)
    P, Q, Z, W = p_chk[:, None, None], q_chk[None, :, None], za[None, None, :], 0.5 * wa
    reg6 = np.exp(-((p_chk[:, None]**2)**3 + (q_chk[None, :]**2)**3) / (0.9**6))
    k2 = P**2 + Q**2 + 2 * P * Q * Z
    prop = 1.0 / (k2 + 0.418**2)
    gP_su3_chk = 7.25 * SU3_OCTET_RATIO
    Vss_an, Vsd_an, _, _ = analytic_ope_blocks(p_chk, q_chk, 0.418, gP_su3_chk, 0.9, False, True)
    Vss_q = (-3.0 * gP_su3_chk) * np.tensordot((k2 / 3.0 * prop - 1.0 / 3.0), W, ([-1], [0])) * reg6
    Vsd_q = (-3.0 * gP_su3_chk) * np.tensordot((-(1.0 / np.sqrt(2.0)) * ((Q + P * Z)**2 - k2 / 3.0) * prop), W, ([-1], [0])) * reg6
    an_err = float(max(np.max(np.abs(Vss_an - Vss_q)), np.max(np.abs(Vsd_an - Vsd_q))))
    assert an_err < 1e-13
    print(f"  16-dim spin err = {spin_err:.2e}; 9-dim SU(3)_f octet err = {flav_err:.2e} (C_I0 = -3 + 1/3 = -8/3 -> ratio 8/9) [PASS]")
    print(f"  Analytic partial-wave OPE+eta vs 64-pt quadrature max err = {an_err:.2e} [PASS]")

    # Verify batched spline cache matches direct uncached t_onshell_E across all 18 nodes to machine precision:
    e_chk = AnalyticChiralEFT(5.3915, 5.4295, 0.420, 0.568, 0.1055, Lam=0.9, include_D=True, include_BsBs=True, N_gl=28, flav_scale=SU3_OCTET_RATIO)
    sp_batched = e_chk.make_qcot_spline([-4.0, 0.5, 2.0])
    cache_err = 0.0
    for q2t in np.linspace(-0.0425, 0.120, 18):
        T_dir = e_chk.t_onshell_E(q2t / (2.0 * e_chk.mu1), [-4.0, 0.5, 2.0], 1, 1)[0, 0]
        q_c = np.sqrt(complex(q2t))
        K_dir = float(np.real(T_dir / (-(2.0 * np.pi / e_chk.mu1) + 1j * q_c * T_dir)))
        cache_err = max(cache_err, abs(1.0 / K_dir - float(sp_batched(q2t))))
    assert cache_err < 1e-13
    print(f"  Batched LSE spline check (4-ch coupled, 18 nodes) vs direct t_onshell_E: max diff = {cache_err:.2e} GeV [PASS]")
    summary.update({
        "ewald_lambda_spread_GeV": ew_spread,
        "fig613_fig614_roundtrip_max_diff": max_fig14_diff,
        "stump_unrounded_a0_fm": round(a0_st, 4),
        "stump_unrounded_r0_fm": round(r0_st, 4),
        "su3_flavor_algebra_err": flav_err,
    })

    # --- PILLAR 2: Dimensionless LHC Strength (with SU(3) pi+eta_8 at 420 MeV) & Du et al. Bound ---
    print("\n[2] DIMENSIONLESS LHC STRENGTH (SU(3) pi+eta_8 AT 420 MeV) & DU ET AL. VIRTUAL-POLE BOUND")
    xi_table = {}
    for key, m1, m2, mpi, g, fpi, scale in [
        ("DDstar_280_pi",          1.927,  2.049,   0.280,     0.517, 0.1053, 1.0),
        ("BBstar_420_pi_only_ref", 5.3915, 5.4295,  0.420,     0.568, 0.1055, 1.0),
        ("BBstar_420_gb568_su3",   5.3915, 5.4295,  0.420,     0.568, 0.1055, SU3_OCTET_RATIO),
        ("BBstar_420_gb500_su3",   5.3915, 5.4295,  0.420,     0.500, 0.1055, SU3_OCTET_RATIO),
        ("BBstar_phys_pi0",        5.2795, 5.32471, 0.1349768, 0.560, 0.0921, 1.0),
        ("BBstar_phys_pip",        5.2795, 5.32471, 0.1395704, 0.560, 0.0921, 1.0),
    ]:
        mu_r = m1 * m2 / (m1 + m2)
        Delta = m2 - m1
        mu_ex2 = mpi**2 - Delta**2
        mu_plus = np.sqrt(4.0 * m1 * m2 * mu_ex2 / (m1 + m2)**2)
        q_lhc = 0.5 * mu_plus
        E_lhc = -1000.0 * q_lhc**2 / (2.0 * mu_r)
        gP_eff = (g**2 / (4.0 * fpi**2)) * scale
        xi_ps = mu_r * gP_eff * mu_ex2 / (8.0 * q_lhc)
        xi_table[key] = (xi_ps, E_lhc, q_lhc * 1000.0, gP_eff)
        print(f"  {key:24s}: q_lhc={q_lhc*1000:5.1f} MeV, E_lhc={E_lhc:+6.3f} MeV, gP_eff={gP_eff:5.3f} GeV^-2, xi={xi_ps:.4f}")
    # Secondary physical eta branch point for completeness:
    mu_r_ph = 5.2795 * 5.32471 / (5.2795 + 5.32471)
    Delta_ph = 5.32471 - 5.2795
    mu_eta_ph = np.sqrt(0.547862**2 - Delta_ph**2)
    q_lhc_eta_ph = 0.5 * np.sqrt(4.0 * 5.2795 * 5.32471 * mu_eta_ph**2 / (5.2795 + 5.32471)**2)
    E_lhc_eta_ph = -1000.0 * q_lhc_eta_ph**2 / (2.0 * mu_r_ph)
    print(f"  BBstar_phys_eta_lhc     : q_lhc={q_lhc_eta_ph*1000:5.1f} MeV, E_lhc={E_lhc_eta_ph:+6.3f} MeV (remote secondary cut)")

    ratio_420_vs_DD = xi_table["BBstar_420_gb568_su3"][0] / xi_table["DDstar_280_pi"][0]
    ratio_420_g50_vs_DD = xi_table["BBstar_420_gb500_su3"][0] / xi_table["DDstar_280_pi"][0]
    ratio_phys_vs_DD = xi_table["BBstar_phys_pi0"][0] / xi_table["DDstar_280_pi"][0]
    assert abs(xi_table["BBstar_420_gb568_su3"][0] - 1.8222) < 0.002
    assert ratio_420_vs_DD > 4.5 and ratio_phys_vs_DD > 2.0
    print(f"  Discontinuity strength ratio vs DD*(280): BB*(420, pi+eta) = {ratio_420_vs_DD:.2f}x (g_b=0.500: {ratio_420_g50_vs_DD:.2f}x); BB*(phys pi0) = {ratio_phys_vs_DD:.2f}x [PASS]")
    summary.update({
        "xi_ope_DDstar_280": round(xi_table["DDstar_280_pi"][0], 4),
        "xi_ps_BBstar_420_su3": round(xi_table["BBstar_420_gb568_su3"][0], 4),
        "xi_ps_BBstar_420_g50_su3": round(xi_table["BBstar_420_gb500_su3"][0], 4),
        "xi_ope_BBstar_phys_pi0": round(xi_table["BBstar_phys_pi0"][0], 4),
        "xi_ratio_BB420su3_to_DD280": round(ratio_420_vs_DD, 2),
        "E_lhc_BBstar_420_MeV": round(xi_table["BBstar_420_gb568_su3"][1], 3),
        "E_lhc_BBstar_phys_pi0_MeV": round(xi_table["BBstar_phys_pi0"][1], 3),
        "E_lhc_BBstar_phys_eta_MeV": round(E_lhc_eta_ph, 2),
    })

    # --- PILLAR 3: Multi-Framework Fits at m_pi = m_eta8 = 420 MeV (SU(3) factor 8/9) ---
    print("\n[3] MULTI-FRAMEWORK FITS AT m_pi = m_eta8 = 420 MeV (ERE vs SU(3) pi+eta_8 N/D & ChEFT)")
    q2_obs = np.array([d[5] for d in DATA8])
    Cs0, Cy0, Ct0 = build_cov(0.5, True, 0.0)
    Li0 = np.linalg.inv(np.linalg.cholesky(Ct0))
    Cs5, Cy5, Ct5 = build_cov(0.5, True, 0.50)
    Li5 = np.linalg.inv(np.linalg.cholesky(Ct5))

    # Model 0: Naive linear ERE
    for label, Cs, Cy, Li in [("Baseline (rho_stat=0.00)", Cs0, Cy0, Li0), ("Stump-matched (rho_stat=0.50)", Cs5, Cy5, Li5)]:
        res0 = least_squares(lambda p: Li @ (q2_obs - np.array([solve_fv_fast(splines, i, lambda x: p[0] + p[1] * x, DATA8[i][8]) for i in range(8)])),
                             [0.117, 0.97], diff_step=1e-5)
        chi2_0 = float(np.sum(res0.fun**2))
        pval_0 = float(chi2_dist.sf(chi2_0, 6))
        J = res0.jac
        Mp = np.linalg.inv(J.T @ J) @ J.T @ Li
        c0, c1 = res0.x
        a0, r0 = -HBARC / c0, 2.0 * c1 * HBARC
        da_s = (HBARC / c0**2) * np.sqrt((Mp @ Cs @ Mp.T)[0, 0])
        da_y = (HBARC / c0**2) * np.sqrt((Mp @ Cy @ Mp.T)[0, 0])
        dr_s = 2.0 * HBARC * np.sqrt((Mp @ Cs @ Mp.T)[1, 1])
        dr_y = 2.0 * HBARC * np.sqrt((Mp @ Cy @ Mp.T)[1, 1])
        kv = (-1.0 + np.sqrt(1.0 + 4.0 * c1 * c0)) / (2.0 * c1)
        Ev = -1000.0 * kv**2 / (2.0 * (5.3915 * 5.4295 / (5.3915 + 5.4295)))
        print(f"  Model 0 Naive ERE [{label}]: chi2={chi2_0:.3f}/6 (p={pval_0:.2f}), a0={a0:.3f}({da_s:.3f})({da_y:.3f}) fm, r0={r0:+.3f}({dr_s:.3f})({dr_y:.3f}) fm, E_v={Ev:.2f} MeV")
        if "0.00" in label:
            summary["ere_base_chi2"] = round(chi2_0, 3)
            summary["ere_base_pval"] = round(pval_0, 2)
        else:
            summary["ere_stump_chi2"] = round(chi2_0, 3)
            summary["ere_stump_pval"] = round(pval_0, 2)

    # Model 1: Model-independent N/D [0,1] with SU(3) pi + eta_8 LHC (8/9)
    m1, m2, mpi = 5.3915, 5.4295, 0.420
    Delta = m2 - m1; mu_r = m1 * m2 / (m1 + m2); eta_k = Delta / (m1 + m2)
    mu_ex2 = mpi**2 - Delta**2
    mu_plus = np.sqrt(4.0 * m1 * m2 * mu_ex2 / (m1 + m2)**2)
    L0 = -(1.0 - eta_k**2) / (mu_plus**2)
    gP_420_su3 = SU3_OCTET_RATIO * (0.568**2 / (4.0 * 0.1055**2))
    C_lhc = (mu_r / (2.0 * np.pi)) * gP_420_su3 * mu_ex2
    alpha_lhc = mu_plus / (2.0 * mu_ex2) + np.log(2.0 / (1.0 + eta_k)) / mu_plus

    def fit_nd01(Li):
        def g0_fn(d0, d1):
            return C_lhc * (d0 - 0.25 * d1 * mu_plus**2 + 0.5 * mu_plus) / (1.0 - C_lhc * alpha_lhc)
        def kcot_nd(k2, d0, d1, g0):
            return (d0 + d1 * k2 - g0 * dR_u(k2, mu_plus, eta_k)) / (1.0 + g0 * (L_u(k2, mu_plus, eta_k) - L0))
        r = least_squares(lambda p: Li @ (q2_obs - np.array([solve_fv_fast(splines, i, lambda x: kcot_nd(x, p[0], p[1], g0_fn(p[0], p[1])), DATA8[i][8]) for i in range(8)])),
                          [-0.25, 3.0], diff_step=1e-5)
        d0, d1 = r.x; g0 = g0_fn(d0, d1)
        kc = np.real(kcot_nd(np.array([1e-6, 2e-4]), d0, d1, g0))
        a0, r0 = -HBARC / kc[0], 2.0 * ((kc[1] - kc[0]) / (2e-4 - 1e-6)) * HBARC
        def d_s2(q):
            k2 = q * q
            return (d0 + d1 * k2 - g0 * dR_u(np.array([k2]), mu_plus, eta_k)[0]) + 1j * q * (1.0 + g0 * (L_u(np.array([k2]), mu_plus, eta_k)[0] - L0))
        sol = root(lambda xy: [d_s2(xy[0] + 1j * xy[1]).real, d_s2(xy[0] + 1j * xy[1]).imag], [-0.08, 0.14], tol=1e-12)
        q_res = sol.x[0] + 1j * sol.x[1]
        E_res = 1000.0 * q_res**2 / (2.0 * mu_r)
        k2_z = brentq(lambda x: (1.0 + g0 * (L_u(np.array([x]), mu_plus, eta_k)[0] - L0)).real, -0.25 * mu_plus**2 + 1e-6, -1e-6)
        E_z = 1000.0 * k2_z / (2.0 * mu_r)
        return float(np.sum(r.fun**2)), d0, d1, g0, a0, r0, E_z, E_res

    chi2_nd0, d0_nd0, d1_nd0, g0_nd0, a0_nd0, r0_nd0, Ez_nd0, Eres_nd0 = fit_nd01(Li0)
    chi2_nd5, d0_nd5, d1_nd5, g0_nd5, a0_nd5, r0_nd5, Ez_nd5, Eres_nd5 = fit_nd01(Li5)
    assert chi2_nd0 < summary["ere_base_chi2"] - 0.8 and chi2_nd5 < summary["ere_stump_chi2"] - 1.2
    print(f"  Model 1 N/D [0,1] (rho=0.00): chi2={chi2_nd0:.3f}/6 (dchi2={chi2_nd0-summary['ere_base_chi2']:+.3f}), a0={a0_nd0:+.2f}, r0={r0_nd0:+.2f}, Ez={Ez_nd0:.2f}, S2r={Eres_nd0.real:+.2f}{Eres_nd0.imag:+.2f}i MeV [PASS]")
    print(f"  Model 1 N/D [0,1] (rho=0.50): chi2={chi2_nd5:.3f}/6 (dchi2={chi2_nd5-summary['ere_stump_chi2']:+.3f}), a0={a0_nd5:+.2f}, r0={r0_nd5:+.2f}, Ez={Ez_nd5:.2f}, S2r={Eres_nd5.real:+.2f}{Eres_nd5.imag:+.2f}i MeV [PASS]")
    summary.update({
        "nd01_base_chi2": round(chi2_nd0, 3),
        "nd01_base_Ezero_MeV": round(Ez_nd0, 2),
        "nd01_base_Eres_MeV": [round(Eres_nd0.real, 2), round(Eres_nd0.imag, 2)],
        "nd01_stump_chi2": round(chi2_nd5, 3),
        "nd01_stump_Ezero_MeV": round(Ez_nd5, 2),
        "nd01_stump_Eres_MeV": [round(Eres_nd5.real, 2), round(Eres_nd5.imag, 2)],
    })

    # Model 2: Chiral EFT LSE with SU(3) pi + eta_8 (factor 8/9)
    def fit_eft_model(eft, q2_tgt, Li, inits):
        def rf(p):
            sp = eft.make_qcot_spline(p)
            return Li @ (q2_tgt - np.array([solve_fv_fast(splines, i, sp, DATA8[i][8]) for i in range(8)]))
        best = None
        for init in inits:
            r = least_squares(rf, init, diff_step=1e-4, max_nfev=70)
            c2 = float(np.sum(r.fun**2))
            if best is None or c2 < best[0]:
                best = (c2, r)
        return best

    eft_models = {}
    for name, use_D, Lam, gb, Li, inits in [
        ("3S1_L07_base",  False, 0.7, 0.568, Li0, [[-8.5, 3.0]]),
        ("3S1_L09_base",  False, 0.9, 0.568, Li0, [[-8.0, 4.0]]),
        ("3S1_L11_base",  False, 1.1, 0.568, Li0, [[-7.7, 4.0]]),
        ("3S1_L13_base",  False, 1.3, 0.568, Li0, [[-7.5, 4.0]]),
        ("3S1_L09_stump", False, 0.9, 0.568, Li5, [[-8.5, 4.5]]),
        ("3SD_L07_base",  True,  0.7, 0.568, Li0, [[-7.0, 1.0]]),
        ("3SD_L09_base",  True,  0.9, 0.568, Li0, [[-5.2, 1.0]]),
        ("3SD_L11_base",  True,  1.1, 0.568, Li0, [[-3.2, 0.5], [-2.5, 1.0]]),
        ("3SD_L09_g50",   True,  0.9, 0.500, Li0, [[-5.2, 1.0]]),
        ("3SD_L09_stump", True,  0.9, 0.568, Li5, [[-5.6, 1.7]]),
    ]:
        eft = AnalyticChiralEFT(5.3915, 5.4295, 0.420, gb, 0.1055, Lam=Lam, include_ope=True,
                                include_D=use_D, N_gl=44, flav_scale=SU3_OCTET_RATIO)
        c2, r = fit_eft_model(eft, q2_obs, Li, inits)
        sp = eft.make_qcot_spline(r.x)
        qc0, qc1 = float(sp(1e-5)), float(sp(2e-4))
        a0, r0 = -HBARC / qc0, 2.0 * ((qc1 - qc0) / (2e-4 - 1e-5)) * HBARC
        s1, s2v, s2r, qz = find_poles_clean(eft, r.x)
        eft_models[name] = (eft, r.x, c2, a0, r0, s1, s2v, s2r, qz)
        assert len(s2r) >= 1 and len(qz) >= 1 and c2 < 4.0
        print(f"  {name:15s}: chi2={c2:.3f}/6, a0={a0:+.2f}, r0={r0:+.2f}, E_z={qz[0]:.2f}, S2r={s2r[0].real:+.2f}{s2r[0].imag:+.2f}i MeV [PASS]")

    # 4-channel Coupled BB*(3S1,3D1) - B*B*(3S1,3D1) with SU(3) pi + eta_8 (factor 8/9)
    eft_cc = AnalyticChiralEFT(5.3915, 5.4295, 0.420, 0.568, 0.1055, Lam=0.9, include_ope=True,
                               include_D=True, include_BsBs=True, N_gl=40, flav_scale=SU3_OCTET_RATIO)
    c2_cc0, r_cc0 = fit_eft_model(eft_cc, q2_obs, Li0, [[-2.5, -2.2, 5.5], [-5.0, 1.0, -1.0]])
    c2_cc5, r_cc5 = fit_eft_model(eft_cc, q2_obs, Li5, [r_cc0.x, [-2.9, -1.5, 5.6]])
    _, _, s2r_cc0, qz_cc0 = find_poles_clean(eft_cc, r_cc0.x)
    _, _, s2r_cc5, qz_cc5 = find_poles_clean(eft_cc, r_cc5.x)
    assert len(s2r_cc0) >= 1 and len(s2r_cc5) >= 1 and len(qz_cc0) >= 1 and len(qz_cc5) >= 1
    print(f"  Coupled BB*-B*B* (rho=0.00): chi2={c2_cc0:.3f}/5, E_z={qz_cc0[0]:.2f}, S2r={s2r_cc0[0].real:+.2f}{s2r_cc0[0].imag:+.2f}i MeV [PASS]")
    print(f"  Coupled BB*-B*B* (rho=0.50): chi2={c2_cc5:.3f}/5, E_z={qz_cc5[0]:.2f}, S2r={s2r_cc5[0].real:+.2f}{s2r_cc5[0].imag:+.2f}i MeV [PASS]")
    summary.update({
        "eft_3S1_L09_base_chi2": round(eft_models["3S1_L09_base"][2], 3),
        "eft_3S1_L09_base_Eres_MeV": [round(eft_models["3S1_L09_base"][7][0].real, 2), round(eft_models["3S1_L09_base"][7][0].imag, 2)],
        "eft_3S1_L09_stump_chi2": round(eft_models["3S1_L09_stump"][2], 3),
        "eft_3S1_L09_stump_Eres_MeV": [round(eft_models["3S1_L09_stump"][7][0].real, 2), round(eft_models["3S1_L09_stump"][7][0].imag, 2)],
        "eft_3SD_L09_base_chi2": round(eft_models["3SD_L09_base"][2], 3),
        "eft_3SD_L09_base_Eres_MeV": [round(eft_models["3SD_L09_base"][7][0].real, 2), round(eft_models["3SD_L09_base"][7][0].imag, 2)],
        "eft_3SD_L09_stump_chi2": round(eft_models["3SD_L09_stump"][2], 3),
        "eft_3SD_L09_stump_Eres_MeV": [round(eft_models["3SD_L09_stump"][7][0].real, 2), round(eft_models["3SD_L09_stump"][7][0].imag, 2)],
        "eft_coupled_base_chi2": round(c2_cc0, 3),
        "eft_coupled_base_Eres_MeV": [round(s2r_cc0[0].real, 2), round(s2r_cc0[0].imag, 2)],
        "eft_coupled_stump_chi2": round(c2_cc5, 3),
        "eft_coupled_stump_Eres_MeV": [round(s2r_cc5[0].real, 2), round(s2r_cc5[0].imag, 2)],
    })

    # --- PILLAR 4: Direct 3D Plane-Wave Finite-Volume Exponential Bias Check (8/9 pi+eta) ---
    print("\n[4] DIRECT 3D CUBIC-BOX PLANE-WAVE FINITE-VOLUME vs LUSCHER QC (SU(3) pi+eta_8)")
    C0_s, C2_s = eft_models["3S1_L09_base"][1]
    fv_diffs = {}
    for idx, ens, L_fm, me1, me2 in [(0, 'B450', 32 * 0.0749, 5.398, 5.435), (4, 'N202', 48 * 0.0633, 5.385, 5.424)]:
        q2_pw, nsh = fv_pw_000_ground_scattering(L_fm, me1, me2, 0.420, 0.568, 0.1055, C0_s, C2_s, Lam=0.9, flav_scale=SU3_OCTET_RATIO)
        eft_e = AnalyticChiralEFT(me1, me2, 0.420, 0.568, 0.1055, Lam=0.9, include_ope=True, include_D=False, N_gl=44, flav_scale=SU3_OCTET_RATIO)
        q2_lu = solve_fv_fast(splines, idx, eft_e.make_qcot_spline([C0_s, C2_s]), DATA8[idx][8])
        dq2 = q2_pw - q2_lu
        dE_keV = 1e6 * dq2 / (2.0 * me1 * me2 / (me1 + me2))
        stat_keV = 1e6 * DATA8[idx][6] / (2.0 * me1 * me2 / (me1 + me2))
        assert abs(dq2) < 2e-4 and abs(dE_keV) < 30.0
        fv_diffs[ens] = (dq2, dE_keV, nsh, stat_keV / abs(dE_keV))
        print(f"  {ens} [000] T1+ ({nsh} O_h shells): q2_PW={q2_pw:+.6f} vs q2_Luscher={q2_lu:+.6f} | diff={dq2:+.6f} GeV^2 ({dE_keV:+.1f} keV, {stat_keV/abs(dE_keV):.0f}x < stat err) [PASS]")
    summary["fv_pw_bias_B450_keV"] = round(fv_diffs['B450'][1], 2)
    summary["fv_pw_bias_N202_keV"] = round(fv_diffs['N202'][1], 2)

    # --- PILLAR 5: Illustrative Two-Pole Coupled-Channel Model & Sensitivity Scan ---
    print("\n[5] ILLUSTRATIVE TWO-POLE COUPLED-CHANNEL MODEL (NOT A DEMONSTRATION; SENSITIVITY SCAN)")
    tp420 = TwoPoleIllustrative(5.3915, 5.4295, 0.420, 0.568, 0.1055, Lam=0.9, include_ope=True,
                                include_D=False, N_gl=44, flav_scale=SU3_OCTET_RATIO)
    tp135_pi = TwoPoleIllustrative(5.2795, 5.32471, 0.1349768, 0.560, 0.0921, Lam=0.9, include_ope=True,
                                   include_D=False, N_gl=44, flav_scale=1.0)
    tp135_pe = TwoPoleIllustrative(5.2795, 5.32471, 0.1349768, 0.560, 0.0921, Lam=0.9, include_ope=True,
                                   include_D=False, N_gl=44, flav_scale=1.0, m_eta=0.547862, f_eta=1.3 * 0.0921)

    for gT_fix in [0.15, 0.25, 0.35]:
        def res_2p(params):
            C0, C2, E0 = params
            sp_2p = tp420.make_qcot_spline_2p(C0, C2, gT_fix, E0)
            preds = np.array([solve_fv_fast(splines, i, sp_2p, DATA8[i][8]) for i in range(8)])
            bs = tp420.bound_states_2p(C0, C2, gT_fix, E0)
            return np.concatenate([Li0 @ (q2_obs - preds), [(bs[0][0] - (-55.0)) / 0.1]])

        r2p = least_squares(res_2p, [C0_s - gT_fix**2 / 0.055, C2_s, -0.055], diff_step=1e-4, max_nfev=60)
        C0_2p, C2_2p, E0_2p = r2p.x
        chi2_2p = float(np.sum(r2p.fun[:8]**2))
        bs_420 = tp420.bound_states_2p(C0_2p, C2_2p, gT_fix, E0_2p)

        def det2p_s2(Ec):
            T1 = tp420.t_onshell_2p(Ec, C0_2p, C2_2p, gT_fix, E0_2p, 1)[0, 0]
            q1 = np.sqrt(complex(2.0 * tp420.mu1 * Ec))
            if q1.imag < 0:
                q1 = -q1
            return 1.0 / T1 - 1j * q1 * (tp420.mu1 / np.pi)

        sol_2p = root(lambda xy: [det2p_s2(xy[0] + 1j * xy[1]).real, det2p_s2(xy[0] + 1j * xy[1]).imag], [-0.002, -0.004], tol=1e-12)
        E_res_2p = (sol_2p.x[0] + 1j * sol_2p.x[1]) * 1000.0
        assert len(bs_420) == 1 and abs(bs_420[0][0] - (-55.0)) < 0.05
        print(f"  gT={gT_fix:.2f} GeV^-1/2 (E0={E0_2p*1000:.2f} MeV): 420 chi2_8={chi2_2p:.3f}/6 | deep={bs_420[0][0]:.2f} MeV (Pc={bs_420[0][1]:.3f}) | S2r={E_res_2p.real:+.2f}{E_res_2p.imag:+.2f}i MeV [PASS]")
        for dE0 in [0.0, -0.030, -0.045]:
            b_pi = tp135_pi.bound_states_2p(C0_2p, C2_2p, gT_fix, E0_2p + dE0)
            b_pe = tp135_pe.bound_states_2p(C0_2p, C2_2p, gT_fix, E0_2p + dE0)
            assert len(b_pi) == 2 and len(b_pe) == 2
            print(f"    dE0={dE0*1000:+4.0f} MeV -> [pi-only] deep={b_pi[0][0]:.2f} (Pc={b_pi[0][1]:.3f}), shallow={b_pi[1][0]:.3f} (Pmol={b_pi[1][2]:.3f}) | [pi+eta] deep={b_pe[0][0]:.2f}, shallow={b_pe[1][0]:.3f} (Pmol={b_pe[1][2]:.3f}) MeV")
            if gT_fix == 0.25 and dE0 == -0.045:
                summary.update({
                    "twopole_420_g25_chi2": round(chi2_2p, 3),
                    "twopole_420_g25_Eres_MeV": [round(E_res_2p.real, 2), round(E_res_2p.imag, 2)],
                    "twopole_135_g25_dE45_pi_deep_MeV": round(b_pi[0][0], 2),
                    "twopole_135_g25_dE45_pi_shallow_MeV": round(b_pi[1][0], 3),
                    "twopole_135_g25_dE45_pi_Pmol": round(b_pi[1][2], 3),
                    "twopole_135_g25_dE45_pe_shallow_MeV": round(b_pe[1][0], 3),
                })

    # --- PILLAR 6: Chiral Extrapolation (420 [pi+eta_8] -> 135 MeV), Unitary Crossing & Bootstraps ---
    print("\n[6] CHIRAL EXTRAPOLATION (420 [SU(3) pi+eta_8] -> 135 MeV), D2 SCAN & CONDITIONAL BOOTSTRAPS")
    for key in ["3S1_L07_base", "3S1_L09_base", "3S1_L11_base", "3S1_L13_base", "3SD_L07_base", "3SD_L09_base", "3SD_L11_base"]:
        eft0, p_opt = eft_models[key][0], eft_models[key][1]
        e135_pi = AnalyticChiralEFT(5.2795, 5.32471, 0.1349768, 0.560, 0.0921, Lam=eft0.Lam,
                                    include_ope=True, include_D=eft0.include_D, N_gl=44, flav_scale=1.0)
        e135_pe = AnalyticChiralEFT(5.2795, 5.32471, 0.1349768, 0.560, 0.0921, Lam=eft0.Lam,
                                    include_ope=True, include_D=eft0.include_D, N_gl=44, flav_scale=1.0,
                                    m_eta=0.547862, f_eta=1.3 * 0.0921)
        s1_pi = e135_pi.bound_states_exact(p_opt)
        s1_pe = e135_pe.bound_states_exact(p_opt)
        T0_pi = e135_pi.t_onshell_E(1e-6 / (2.0 * e135_pi.mu1), p_opt, 1, 1)[0, 0]
        a0_pi = -HBARC / (-(2.0 * np.pi / e135_pi.mu1) / T0_pi + 1j * 1e-3).real
        T0_pe = e135_pe.t_onshell_E(1e-6 / (2.0 * e135_pe.mu1), p_opt, 1, 1)[0, 0]
        a0_pe = -HBARC / (-(2.0 * np.pi / e135_pe.mu1) / T0_pe + 1j * 1e-3).real
        assert len(s1_pi) >= 1 and len(s1_pe) >= 1
        print(f"  {key:13s} -> 135 (D2=0): [pi-only] a0={a0_pi:+5.2f} fm, E_B'={s1_pi[-1]:+.3f} MeV | [pi+phys eta] a0={a0_pe:+5.2f} fm, E_B'={s1_pe[-1]:+.3f} MeV [PASS]")
        if key == "3S1_L09_base":
            assert abs(s1_pi[-1] - (-0.534)) < 0.02
            summary["chiral_3S1_L09_pi_EB_MeV"] = round(s1_pi[-1], 3)
            summary["chiral_3S1_L09_pe_EB_MeV"] = round(s1_pe[-1], 3)
            for dC in [-1.0, -0.5, +0.4, +0.6, +1.0, +1.5]:
                s1_d, s2v_d, s2r_d, _ = find_poles_clean(e135_pi, [p_opt[0] + dC, p_opt[1]])
                st = f"Sheet I E_B'={s1_d[-1]:+.3f} MeV" if s1_d else (
                    f"Sheet II res={s2r_d[0].real:+.2f}{s2r_d[0].imag:+.2f}i MeV" if s2r_d else f"Sheet II virt={s2v_d[0]:+.3f} MeV")
                print(f"    D2 naturalness [3S1_L09 pi-only, dC0={dC:+.1f} GeV^-2]: {st}")
        if key == "3SD_L09_base":
            summary["chiral_3SD_L09_pi_EB_MeV"] = round(s1_pi[-1], 3)
            summary["chiral_3SD_L09_pe_EB_MeV"] = round(s1_pe[-1], 3)
            for dC in [-1.0, +1.0, +2.5, +3.5]:
                s1_d = e135_pi.bound_states_exact([p_opt[0] + dC, p_opt[1]])
                assert len(s1_d) >= 1
                print(f"    D2 naturalness [3SD_L09 pi-only, dC0={dC:+.1f} GeV^-2]: Sheet I E_B'={s1_d[-1]:+.3f} MeV")

    # Unitary crossing (1/a0 = 0) along chiral trajectory:
    for key in ["3S1_L09_base", "3SD_L09_base"]:
        eft0, p_opt = eft_models[key][0], eft_models[key][1]
        def inv_a0_at(mpi_val, with_gmo_eta):
            fpi_val = f_pi_chiral(mpi_val)
            frac = (mpi_val**2 - 0.1349768**2) / (0.420**2 - 0.1349768**2)
            mB_v = 5.2795 + frac * (5.3915 - 5.2795)
            mBs_v = 5.32471 + frac * (5.4295 - 5.32471)
            gb_v = 0.560 + frac * (0.568 - 0.560)
            if with_gmo_eta:
                m_eta_v = np.sqrt(2.0 * 0.420**2 - mpi_val**2)
                f_eta_v = 1.3 * 0.0921 + frac * (0.1055 - 1.3 * 0.0921)
                em = AnalyticChiralEFT(mB_v, mBs_v, mpi_val, gb_v, fpi_val, Lam=eft0.Lam,
                                       include_ope=True, include_D=eft0.include_D, N_gl=36,
                                       flav_scale=1.0, m_eta=m_eta_v, f_eta=f_eta_v)
            else:
                em = AnalyticChiralEFT(mB_v, mBs_v, mpi_val, gb_v, fpi_val, Lam=eft0.Lam,
                                       include_ope=True, include_D=eft0.include_D, N_gl=36, flav_scale=1.0)
            T0 = em.t_onshell_E(1e-6 / (2.0 * em.mu1), p_opt, 1, 1)[0, 0]
            return float((-(2.0 * np.pi / em.mu1) / T0 + 1j * 1e-3).real)
        for mode, flag in [("pi-only", False), ("pi+GMO-eta", True)]:
            ms = np.linspace(0.14, 0.41, 15)
            vals = [inv_a0_at(m, flag) for m in ms]
            cross = None
            for i in range(len(ms) - 1):
                if vals[i] * vals[i + 1] < 0:
                    cross = brentq(lambda m: inv_a0_at(m, flag), ms[i], ms[i + 1])
                    break
            assert cross is not None
            print(f"  Unitary crossing (1/a0=0) [{key}, {mode}]: m_pi* = {cross*1000:.1f} MeV [PASS]")
            summary[f"unitary_mpi_{key[:3]}_{mode.replace('+','_').replace('-','_')}_MeV"] = round(cross * 1000.0, 1)

    # Correlated nonlinear MC bootstraps (N=60, seeded, conditional on imposed pi+eta_8 EFT)
    # Run for BOTH coupled 3S1-3D1 and pure 3S1 at Lambda = 0.9 GeV under both covariance brackets:
    N_MC = 60
    for use_D, mtag, init0 in [(True, "3SD", [-5.2, 1.0]), (False, "3S1", [-8.0, 4.0])]:
        rng = np.random.default_rng(20261228)
        for cov_tag, Ct, Li in [("base", Ct0, Li0), ("stump", Ct5, Li5)]:
            e420 = AnalyticChiralEFT(5.3915, 5.4295, 0.420, 0.568, 0.1055, Lam=0.9, include_ope=True,
                                     include_D=use_D, N_gl=28, flav_scale=SU3_OCTET_RATIO)
            e135_pi = AnalyticChiralEFT(5.2795, 5.32471, 0.1349768, 0.560, 0.0921, Lam=0.9, include_ope=True,
                                        include_D=use_D, N_gl=28, flav_scale=1.0)
            e135_pe = AnalyticChiralEFT(5.2795, 5.32471, 0.1349768, 0.560, 0.0921, Lam=0.9, include_ope=True,
                                        include_D=use_D, N_gl=28, flav_scale=1.0, m_eta=0.547862, f_eta=1.3 * 0.0921)
            _, rc = fit_eft_model(e420, q2_obs, Li, [init0])
            pc = rc.x; Jc = rc.jac
            M_gn = -np.linalg.inv(Jc.T @ Jc) @ Jc.T @ Li
            Lc = np.linalg.cholesky(Ct)
            _, _, s2r_c, _ = find_poles_clean(e420, pc)
            Eres_c = s2r_c[0] / 1000.0
            n_res, n_virt, n_bnd, n_bpi, n_bpe = 0, 0, 0, 0, 0
            re_l, im_l, bpi_l, bpe_l = [], [], [], []
            def _mc_res(p, q2_s=None):
                sp = e420.make_qcot_spline(p)
                return Li @ (q2_s - np.array([solve_fv_fast(splines, i, sp, DATA8[i][8]) for i in range(8)]))
            for _ in range(N_MC):
                dq2 = Lc @ rng.standard_normal(8)
                q2_s = q2_obs + dq2
                p_init = pc + M_gn @ dq2
                rs = least_squares(lambda p: _mc_res(p, q2_s),
                                   p_init, diff_step=1e-4, ftol=1e-3, xtol=1e-3, max_nfev=10)
                ps = rs.x
                s1 = e420.bound_states_exact(ps)
                if len(s1) > 0 and max(s1) > -20.0:
                    n_bnd += 1
                else:
                    found_res = False
                    for g_re, g_im in [(Eres_c.real, Eres_c.imag), (-0.002, -0.004), (-0.004, -0.002), (-0.005, -0.003), (-0.001, -0.002)]:
                        sol = root(lambda xy: [e420.det_inv_T_E(xy[0] + 1j * xy[1], ps, 2, 1).real,
                                               e420.det_inv_T_E(xy[0] + 1j * xy[1], ps, 2, 1).imag],
                                   [g_re, g_im], tol=1e-7)
                        if sol.success and sol.x[1] < -5e-5 and sol.x[0] > -0.015:
                            Ec = sol.x[0] + 1j * sol.x[1]
                            if abs(e420.det_inv_T_E(Ec, ps, 2, 1)) < 1e-4:
                                n_res += 1
                                re_l.append(Ec.real * 1000.0)
                                im_l.append(Ec.imag * 1000.0)
                                found_res = True
                                break
                    if not found_res:
                        Evs = np.linspace(-0.0079, -5e-6, 26)
                        dvs = [e420.det_inv_T_E(E, ps, 2, 1).real for E in Evs]
                        if any(dvs[i] * dvs[i + 1] < 0 for i in range(len(Evs) - 1)):
                            n_virt += 1
                c_pi = e135_pi.bound_states_exact(ps)
                if len(c_pi) > 0:
                    n_bpi += 1; bpi_l.append(max(c_pi))
                c_pe = e135_pe.bound_states_exact(ps)
                if len(c_pe) > 0:
                    n_bpe += 1; bpe_l.append(max(c_pe))
            p_res = 100.0 * n_res / N_MC
            p_virt = 100.0 * n_virt / N_MC
            p_bnd = 100.0 * n_bnd / N_MC
            p_bpi = 100.0 * n_bpi / N_MC
            p_bpe = 100.0 * n_bpe / N_MC
            assert n_res + n_virt + n_bnd == N_MC, f"Unclassified MC sample(s): {N_MC - (n_res + n_virt + n_bnd)}"
            re_q = np.percentile(re_l, [16, 50, 84])
            im_q = np.percentile(im_l, [16, 50, 84])
            bpi_q = np.percentile(bpi_l, [16, 50, 84])
            bpe_q = np.percentile(bpe_l, [16, 50, 84])
            print(f"  Conditional MC [{mtag} {cov_tag}, N={N_MC}]: m_pi=420 P(Res)={p_res:.1f}%, P(Virt)={p_virt:.1f}%, P(Bound)={p_bnd:.1f}%")
            print(f"    E_res(420) = ({re_q[1]:+.2f} +{re_q[2]-re_q[1]:.2f}/-{re_q[1]-re_q[0]:.2f}) + i({im_q[1]:+.2f} +{im_q[2]-im_q[1]:.2f}/-{im_q[1]-im_q[0]:.2f}) MeV")
            print(f"    135 (D2=0) [pi-only]: P(Bnd)={p_bpi:.1f}%, E_B'={bpi_q[1]:+.2f} (+{bpi_q[2]-bpi_q[1]:.2f}/-{bpi_q[1]-bpi_q[0]:.2f}) MeV | [pi+eta]: P(Bnd)={p_bpe:.1f}%, E_B'={bpe_q[1]:+.2f} (+{bpe_q[2]-bpe_q[1]:.2f}/-{bpe_q[1]-bpe_q[0]:.2f}) MeV [PASS]")
            assert p_res >= 75.0 and p_bpi >= 85.0
            summary[f"mc_{mtag}_{cov_tag}_P_res_420_pct"] = round(p_res, 1)
            summary[f"mc_{mtag}_{cov_tag}_P_virt_420_pct"] = round(p_virt, 1)
            summary[f"mc_{mtag}_{cov_tag}_P_bnd_420_pct"] = round(p_bnd, 1)
            summary[f"mc_{mtag}_{cov_tag}_Eres_420_med_MeV"] = [round(re_q[1], 2), round(im_q[1], 2)]
            summary[f"mc_{mtag}_{cov_tag}_P_bnd_135_pi_pct"] = round(p_bpi, 1)
            summary[f"mc_{mtag}_{cov_tag}_EB_135_pi_med_MeV"] = round(bpi_q[1], 2)
            summary[f"mc_{mtag}_{cov_tag}_EB_135_pe_med_MeV"] = round(bpe_q[1], 2)

    # --- PILLAR 7: Physical Strong/Radiative Thresholds & XEFT M1 Radiative Width ---
    print("\n[7] PHYSICAL THRESHOLDS & CONSTRUCTIVE ISOVECTOR XEFT M1 RADIATIVE DECAY WIDTH")
    m_Bm, m_B0, m_Bst, m_Bs, m_Bss = 5279.34, 5279.65, 5324.71, 5366.88, 5415.4
    thr_BBst = m_Bm + m_Bst
    thr_BBgam = m_Bm + m_B0
    thr_BsBst = m_Bs + m_Bst
    thr_BBsst = m_Bm + m_Bss
    thr_BBsgam = m_Bm + m_Bs
    print(f"  bb ubar dbar: strong B^- Bbar^*0 = {thr_BBst:.2f} MeV | rad B^- Bbar^0 gamma = {thr_BBgam:.2f} MeV (gap = {thr_BBgam - thr_BBst:+.2f} MeV)")
    print(f"  bb ubar sbar: strong Bbar_s^0 B*- = {thr_BsBst:.2f} MeV (B^- Bbar_s^*0 = {thr_BBsst:.2f} MeV) | rad B^- Bbar_s^0 gamma = {thr_BBsgam:.2f} MeV (gap = {thr_BBsgam - thr_BsBst:+.2f} MeV)")
    m_Tbbs_alex = thr_BBsst - 30.0
    print(f"  Alexandrou et al. (2404.03588) T_bbs central mass = {m_Tbbs_alex:.2f} MeV -> {m_Tbbs_alex - thr_BBsgam:+.2f} MeV ABOVE B^- Bbar_s^0 gamma (straddling within +11/-31 MeV sys)")

    k_g_free = (5.32471**2 - (0.5 * (5.27934 + 5.27965))**2) / (2.0 * 5.32471)
    G_avg_free = 0.5 * (ALPHA_EM / 3.0) * (k_g_free**3) * (0.86**2 + (-1.44)**2) * 1e6
    G_lim = gamma_rad_Tbb_prime(1e-6, interference=True)
    assert abs(G_lim - G_avg_free) / G_avg_free < 0.01
    print(f"  XEFT M1 free-limit theorem (E_B'=1e-6 MeV): {G_lim:.4f} keV vs 0.5*(G_B*0+G_B*+) = {G_avg_free:.4f} keV (err={100*abs(G_lim-G_avg_free)/G_avg_free:.2f}%) [PASS]")
    rad_out = {}
    for eb in [0.1, 0.5, 1.0, 2.0, 6.0]:
        gf = gamma_rad_Tbb_prime(eb, interference=True)
        gi = gamma_rad_Tbb_prime(eb, interference=False)
        enh = gf / gi
        assert enh > 1.65
        rad_out[eb] = (gf, gi, enh)
        print(f"  E_B' = {eb:4.1f} MeV: Gamma(T_bb'^- -> B^- Bbar^0 gamma) = {gf:.3f} keV (incoherent {gi:.3f} keV, enhancement {enh:.2f}x) [PASS]")
    summary.update({
        "xeft_rad_0p5MeV_keV": round(rad_out[0.5][0], 3),
        "xeft_rad_1MeV_keV": round(rad_out[1.0][0], 3),
        "xeft_rad_2MeV_keV": round(rad_out[2.0][0], 3),
        "xeft_rad_6MeV_keV": round(rad_out[6.0][0], 3),
        "xeft_interference_enh_2MeV": round(rad_out[2.0][2], 3),
        "runtime_s": round(time.time() - t_start, 2),
    })

    print("\n" + "=" * 84)
    print("ALL VERIFICATION ASSERTIONS PASSED!")
    print("SUMMARY_JSON:", json.dumps(summary, sort_keys=True))
    print("=" * 84)


if __name__ == "__main__":
    main()
