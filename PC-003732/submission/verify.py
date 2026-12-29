#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-003732 (Revised):
"Model dependence of quark-interaction constraints under hadron-quark continuity."

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Verifies:
  1. Exact 72x72 Nambu-Gorkov block reduction, HK vacuum calibration & vacuum stability,
     Hellmann-Feynman gradients, exact g_V decoupling theorem with K'>0 vs direct 10D solve,
     analytic T=0 2SC check, and benchmarks against QHC18 (1707.04966), Kojo et al. (1412.1108),
     and QHC21 (2111.11919).
  2. From-scratch refined 3-phase (NQ, 2SC, CFL) HK-NJL table (18x5 grid, dual-seed 2SC tracing,
     0.05 n_0 density mesh), off-grid accuracy checks in BOTH CFL and 2SC phases, exact 2-domain
     TOV + Damour-Nagar tidal jump benchmark across a 2SC->CFL transition, local K' sensitivity
     Jacobians in both CFL and 2SC phases, global absorption-residual test, and 2SC->CFL shift.
  3. Full multi-messenger Bayesian inference on the EXACT 3-phase thermodynamic quark ground state
     across all 4 crossover prescriptions (P1, P2, P3, P4) + CFL-only diagnostic (P1_CFL) x 3 K'
     modes (K'=0, K'=K, K' in [0,2K]), reporting BOTH accepted-prior astronomical evidence
     ln Z_data = ln <L>_acc and prior-box admissibility fraction f_acc (with ln Z_raw = ln f_acc
     + ln Z_data), prior-box sensitivity test, phase-resolved microscopic diagnostics, dataset
     (Filter, NICER2, NICER4+GW, +pQCD), and nuclear-EOS (L, K_sym) sensitivity analyses.
"""

import os

# Keep BLAS single-threaded inside multiprocessing workers for optimal throughput
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
from multiprocessing import Pool
import numpy as np
from scipy.optimize import root, brentq, minimize
from scipy.special import erf
from scipy.stats import qmc

# ==============================================================================
# 0. Physical Constants & Hatsuda-Kunihiro (HK) Vacuum NJL Calibration
#    (Baym et al. 1707.04966 Table I; Kojo et al. 2111.11919; Huang & Gao 2609.22450)
# ==============================================================================
HBARC = 197.3269804        # MeV fm
ME = 0.51099895            # MeV
MMU = 105.6583755          # MeV
MN = 938.9187              # MeV (average nucleon mass, 1707.04966)
N0 = 0.16                  # fm^-3 (nuclear saturation density)
MEVFM3_TO_KM2 = 1.32379005e-6
MSUN_KM = 1.476625038      # G M_sun / c^2 in km

LAMBDA = 631.4             # MeV
M_U0 = 5.5                 # MeV
M_D0 = 5.5                 # MeV
M_S0 = 135.7               # MeV
G_COUP = 1.835 / (LAMBDA ** 2)   # MeV^-2
K_COUP = 9.29 / (LAMBDA ** 5)    # MeV^-5

# Shared Bayesian Priors
PRIOR_GV = (0.05, 1.75)
PRIOR_H = (0.60, 1.85)
PRIOR_KP = (0.00, 2.00)
PRIOR_L = (38.0, 68.0)
PRIOR_KSYM = (-180.0, -20.0)
PRIOR_J0 = (-150.0, 250.0)
PRIOR_P2_NL = (1.30, 2.00)
PRIOR_P2_NU = (3.50, 5.50)
PRIOR_P3_NBAR = (2.00, 6.50)
PRIOR_P3_GAMMA = (2.00, 8.00)
PRIOR_P4_EBAR = (350.0, 900.0)
PRIOR_P4_GE = (50.0, 350.0)

# Observational Data (verbatim from Grundler & Li 2602.06696 Table II, Antoniadis 2013, Abbott 2019)
NICER_4 = [
    ("PSR J0740+6620", 2.073, 0.069, 12.49, 1.080, 0.272),
    ("PSR J0030+0451", 1.400, 0.125, 11.71, 0.855, 0.878),
    ("PSR J0437-4715", 1.418, 0.037, 11.36, 0.790, 0.261),
    ("PSR J0614-3329", 1.440, 0.065, 10.29, 0.935, 0.376),
]
NICER_2 = NICER_4[:2]
PULSAR_J0348 = (2.01, 0.04)

GW170817_MCHIRP = 1.186
GW170817_Q_GRID = np.linspace(0.73, 1.0, 13)
GW170817_L0 = 300.0
GW170817_SIG_MINUS = 230.0 / 1.6448536
GW170817_SIG_PLUS = 420.0 / 1.6448536
_Z_GW = (
    np.sqrt(np.pi / 2.0) * GW170817_SIG_MINUS * erf(GW170817_L0 / (np.sqrt(2.0) * GW170817_SIG_MINUS))
    + np.sqrt(np.pi / 2.0) * GW170817_SIG_PLUS
)


def _make_gl(n_gl):
    x, w = np.polynomial.legendre.leggauss(n_gl)
    p = 0.5 * LAMBDA * (x + 1.0)
    wp = 0.5 * LAMBDA * w * (p ** 2) / (2.0 * np.pi ** 2)
    return p, wp


P48, W48 = _make_gl(48)
P192, W192 = _make_gl(192)


def _compute_hk_vacuum():
    def vac_sigma(M):
        E = np.sqrt(LAMBDA ** 2 + M ** 2)
        return -3.0 / (np.pi ** 2) * M * 0.5 * (LAMBDA * E - M ** 2 * np.arcsinh(LAMBDA / M))

    def vac_om_s(M):
        E = np.sqrt(LAMBDA ** 2 + M ** 2)
        return -3.0 / (np.pi ** 2) * 0.125 * (LAMBDA * E * (2 * LAMBDA ** 2 + M ** 2) - M ** 4 * np.arcsinh(LAMBDA / M))

    sol = root(
        lambda v: [
            v[0] - (M_U0 - 4 * G_COUP * vac_sigma(v[0]) + 2 * K_COUP * vac_sigma(v[0]) * vac_sigma(v[1])),
            v[1] - (M_S0 - 4 * G_COUP * vac_sigma(v[1]) + 2 * K_COUP * vac_sigma(v[0]) ** 2),
        ],
        [335.5, 528.1],
        tol=1e-14,
    )
    Mu, Ms = float(sol.x[0]), float(sol.x[1])
    su, ss = vac_sigma(Mu), vac_sigma(Ms)
    om_s = 2 * vac_om_s(Mu) + vac_om_s(Ms)
    om_c = 2 * G_COUP * (2 * su ** 2 + ss ** 2) - 4 * K_COUP * su ** 2 * ss
    om_m = 2 * vac_om_s(M_U0) + vac_om_s(M_S0)
    B_njl = (om_m - (om_s + om_c)) / (HBARC ** 3)
    return {"Mu": Mu, "Ms": Ms, "su": su, "ss": ss, "Omega_vac": om_s + om_c, "B_njl": B_njl}


VAC = _compute_hk_vacuum()
OMEGA_VAC = VAC["Omega_vac"]


# ==============================================================================
# 1. Exact 3-Flavor NJL Solver (72x72 Block Reduction + Exact Hellmann-Feynman)
# ==============================================================================
def build_full_72x72(p, M_u, M_d, M_s, D1, D2, D3, mu_q_star, mu3, mu8, muQ):
    I2 = np.eye(2, dtype=complex)
    Z2 = np.zeros((2, 2), dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    alpha3 = np.block([[Z2, s3], [s3, Z2]])
    beta = np.block([[I2, Z2], [Z2, -I2]])
    g0g5 = np.block([[Z2, I2], [-I2, Z2]])

    l2 = np.array([[0, -1j, 0], [1j, 0, 0], [0, 0, 0]], dtype=complex)
    l3 = np.array([[1, 0, 0], [0, -1, 0], [0, 0, 0]], dtype=complex)
    l5 = np.array([[0, 0, -1j], [0, 0, 0], [1j, 0, 0]], dtype=complex)
    l7 = np.array([[0, 0, 0], [0, 0, -1j], [0, 1j, 0]], dtype=complex)
    l8 = np.diag([1.0, 1.0, -2.0]) / np.sqrt(3.0)
    Qmat = np.diag([2.0 / 3.0, -1.0 / 3.0, -1.0 / 3.0])
    Mmat = np.diag([M_u, M_d, M_s])
    I3 = np.eye(3, dtype=complex)

    M_cf = np.kron(I3, Mmat)
    mu_cf = (mu_q_star * np.eye(9, dtype=complex)
             + mu3 * np.kron(l3, I3) + mu8 * np.kron(l8, I3) + muQ * np.kron(I3, Qmat))
    Delta_cf = D1 * np.kron(l7, l7) + D2 * np.kron(l5, l5) + D3 * np.kron(l2, l2)

    I9 = np.eye(9, dtype=complex)
    H11 = np.kron(I9, alpha3 * p) + np.kron(M_cf, beta) - np.kron(mu_cf, np.eye(4))
    H22 = np.kron(I9, alpha3 * p) + np.kron(M_cf, beta) + np.kron(mu_cf, np.eye(4))
    H12 = -np.kron(Delta_cf, g0g5)
    H21 = np.kron(Delta_cf.conj().T, g0g5)
    return np.block([[H11, H12], [H21, H22]])


def lepton_thermo(muQ):
    mu_l = -muQ
    om = 0.0
    nQ_l = 0.0
    sgn = 1.0 if mu_l >= 0.0 else -1.0
    amu = abs(mu_l)
    for m in (ME, MMU):
        if amu > m:
            pF = np.sqrt(amu * amu - m * m)
            om += -(1.0 / (24.0 * np.pi ** 2)) * (
                amu * pF * (2.0 * amu ** 2 - 5.0 * m ** 2) + 3.0 * m ** 4 * np.arcsinh(pF / m)
            )
            nQ_l += -sgn * (pF ** 3) / (3.0 * np.pi ** 2)
    return om, nQ_l


def omega_single_and_grads(M_u, M_d, M_s, D1, D2, D3, mu_q_star, mu3, mu8, muQ, T=0.2, p_arr=P48, w_arr=W48):
    N = len(p_arr)
    s3_inv = 1.0 / np.sqrt(3.0)
    mu_r = mu_q_star + mu3 + mu8 * s3_inv
    mu_g = mu_q_star - mu3 + mu8 * s3_inv
    mu_b = mu_q_star - 2.0 * mu8 * s3_inv

    mu_cf = np.array([
        mu_r + 2.0 / 3.0 * muQ, mu_r - 1.0 / 3.0 * muQ, mu_r - 1.0 / 3.0 * muQ,
        mu_g + 2.0 / 3.0 * muQ, mu_g - 1.0 / 3.0 * muQ, mu_g - 1.0 / 3.0 * muQ,
        mu_b + 2.0 / 3.0 * muQ, mu_b - 1.0 / 3.0 * muQ, mu_b - 1.0 / 3.0 * muQ,
    ])
    M_f = np.array([M_u, M_d, M_s])

    dOm_dM = np.zeros(3)
    dOm_dD = np.zeros(3)
    dOm_dmucf = np.zeros(9)
    Om_s = 0.0

    # Three 4x4 blocks: (rd,gu), (rs,bu), (gs,bd)
    pairs = [(1, 3, 1, 0, D3, 2), (2, 6, 2, 0, D2, 1), (5, 7, 2, 1, D1, 0)]
    H4 = np.zeros((3, N, 4, 4), dtype=np.float64)
    for idx, (cfa, cfb, fa, fb, D, didx) in enumerate(pairs):
        Ma, Mb = M_f[fa], M_f[fb]
        mua, mub = mu_cf[cfa], mu_cf[cfb]
        H4[idx, :, 0, 0] = Ma - mua
        H4[idx, :, 1, 1] = -Ma - mua
        H4[idx, :, 0, 1] = p_arr
        H4[idx, :, 1, 0] = p_arr
        H4[idx, :, 2, 2] = Mb + mub
        H4[idx, :, 3, 3] = -Mb + mub
        H4[idx, :, 2, 3] = p_arr
        H4[idx, :, 3, 2] = p_arr
        H4[idx, :, 0, 3] = -D
        H4[idx, :, 3, 0] = -D
        H4[idx, :, 1, 2] = D
        H4[idx, :, 2, 1] = D

    evals4, evecs4 = np.linalg.eigh(H4)
    if T > 0.0:
        ae4 = np.abs(evals4)
        f4 = ae4 + 2.0 * T * np.log1p(np.exp(-ae4 / T))
        df4 = np.tanh(evals4 / (2.0 * T))
    else:
        f4 = np.abs(evals4)
        df4 = np.sign(evals4)

    Om_s -= np.einsum("p,ipn->", w_arr, f4)
    W4 = -w_arr[None, :, None] * df4
    diag4 = np.einsum("ipn,iprn->ir", W4, evecs4 * evecs4)
    dD4 = 2.0 * np.einsum(
        "ipn,ipn->i", W4,
        evecs4[:, :, 1, :] * evecs4[:, :, 2, :] - evecs4[:, :, 0, :] * evecs4[:, :, 3, :],
    )
    for idx, (cfa, cfb, fa, fb, D, didx) in enumerate(pairs):
        dOm_dM[fa] += diag4[idx, 0] - diag4[idx, 1]
        dOm_dM[fb] += diag4[idx, 2] - diag4[idx, 3]
        dOm_dmucf[cfa] += -(diag4[idx, 0] + diag4[idx, 1])
        dOm_dmucf[cfb] += (diag4[idx, 2] + diag4[idx, 3])
        dOm_dD[didx] += dD4[idx]

    # One 12x12 block: (ru, gd, bs)
    H12 = np.zeros((N, 12, 12), dtype=np.float64)
    cf12 = [0, 4, 8]
    for a in range(3):
        i0, j0 = 2 * a, 6 + 2 * a
        Ma, mua = M_f[a], mu_cf[cf12[a]]
        H12[:, i0, i0] = Ma - mua
        H12[:, i0 + 1, i0 + 1] = -Ma - mua
        H12[:, i0, i0 + 1] = p_arr
        H12[:, i0 + 1, i0] = p_arr
        H12[:, j0, j0] = Ma + mua
        H12[:, j0 + 1, j0 + 1] = -Ma + mua
        H12[:, j0, j0 + 1] = p_arr
        H12[:, j0 + 1, j0] = p_arr

    for a, b, val in ((0, 1, -D3), (1, 0, -D3), (0, 2, -D2), (2, 0, -D2), (1, 2, -D1), (2, 1, -D1)):
        H12[:, 2 * a, 6 + 2 * b + 1] = -val
        H12[:, 6 + 2 * b + 1, 2 * a] = -val
        H12[:, 2 * a + 1, 6 + 2 * b] = val
        H12[:, 6 + 2 * b, 2 * a + 1] = val

    evals12, evecs12 = np.linalg.eigh(H12)
    if T > 0.0:
        ae12 = np.abs(evals12)
        f12 = ae12 + 2.0 * T * np.log1p(np.exp(-ae12 / T))
        df12 = np.tanh(evals12 / (2.0 * T))
    else:
        f12 = np.abs(evals12)
        df12 = np.sign(evals12)

    Om_s -= 0.5 * np.einsum("p,pn->", w_arr, f12)
    W12 = -0.5 * w_arr[:, None] * df12
    diag12 = np.einsum("pn,prn->r", W12, evecs12 * evecs12)
    for a in range(3):
        i0, j0 = 2 * a, 6 + 2 * a
        dOm_dM[a] += (diag12[i0] - diag12[i0 + 1]) + (diag12[j0] - diag12[j0 + 1])
        dOm_dmucf[cf12[a]] += -(diag12[i0] + diag12[i0 + 1]) + (diag12[j0] + diag12[j0 + 1])

    for didx, (a, b) in ((2, (0, 1)), (1, (0, 2)), (0, (1, 2))):
        term = (
            evecs12[:, 2 * a, :] * evecs12[:, 6 + 2 * b + 1, :]
            + evecs12[:, 2 * b, :] * evecs12[:, 6 + 2 * a + 1, :]
            - evecs12[:, 2 * a + 1, :] * evecs12[:, 6 + 2 * b, :]
            - evecs12[:, 2 * b + 1, :] * evecs12[:, 6 + 2 * a, :]
        )
        dOm_dD[didx] += 2.0 * np.einsum("pn,pn->", W12, term)

    c_l3 = np.array([1, 1, 1, -1, -1, -1, 0, 0, 0], dtype=np.float64)
    c_l8 = np.array([1, 1, 1, 1, 1, 1, -2, -2, -2], dtype=np.float64) * s3_inv
    c_Q = np.array([2, -1, -1, 2, -1, -1, 2, -1, -1], dtype=np.float64) / 3.0
    return (
        Om_s, dOm_dM, dOm_dD,
        float(np.sum(dOm_dmucf)), float(np.dot(c_l3, dOm_dmucf)),
        float(np.dot(c_l8, dOm_dmucf)), float(np.dot(c_Q, dOm_dmucf)),
    )


def eval_njl_point(x9, mu_q_star, H_g, Kp_k, T=0.2, p_arr=P48, w_arr=W48):
    L3 = LAMBDA ** 3
    su, sd, ss = x9[0] * L3, x9[1] * L3, x9[2] * L3
    d1, d2, d3 = x9[3] * L3, x9[4] * L3, x9[5] * L3
    mu3, mu8, muQ = x9[6] * LAMBDA, x9[7] * LAMBDA, x9[8] * LAMBDA
    H, Kp = H_g * G_COUP, Kp_k * K_COUP

    M_u = M_U0 - 4.0 * G_COUP * su + 2.0 * K_COUP * sd * ss + 0.25 * Kp * d1 * d1
    M_d = M_D0 - 4.0 * G_COUP * sd + 2.0 * K_COUP * ss * su + 0.25 * Kp * d2 * d2
    M_s = M_S0 - 4.0 * G_COUP * ss + 2.0 * K_COUP * su * sd + 0.25 * Kp * d3 * d3
    D1 = -2.0 * d1 * (H - 0.25 * Kp * su)
    D2 = -2.0 * d2 * (H - 0.25 * Kp * sd)
    D3 = -2.0 * d3 * (H - 0.25 * Kp * ss)

    Om_s, dOm_dM, dOm_dD, dOm_dmuq, dOm_dmu3, dOm_dmu8, dOm_dmuQ = omega_single_and_grads(
        M_u, M_d, M_s, D1, D2, D3, mu_q_star, mu3, mu8, muQ, T=T, p_arr=p_arr, w_arr=w_arr
    )
    Om_l, nQ_l = lepton_thermo(muQ)
    res = np.array([
        (dOm_dM[0] - su) / L3, (dOm_dM[1] - sd) / L3, (dOm_dM[2] - ss) / L3,
        (dOm_dD[0] - d1) / L3, (dOm_dD[1] - d2) / L3, (dOm_dD[2] - d3) / L3,
        (-dOm_dmu3) / L3, (-dOm_dmu8) / L3, (-dOm_dmuQ + nQ_l) / L3,
    ])
    Om_c = (
        2.0 * G_COUP * (su * su + sd * sd + ss * ss)
        + (H - 0.5 * Kp * su) * d1 * d1
        + (H - 0.5 * Kp * sd) * d2 * d2
        + (H - 0.5 * Kp * ss) * d3 * d3
        - 4.0 * K_COUP * su * sd * ss
    )
    Om_tot = (Om_s + Om_c - OMEGA_VAC) + Om_l
    n_q = -dOm_dmuq
    return res, {
        "P0": -Om_tot / (HBARC ** 3), "nq": n_q / (HBARC ** 3), "nB": n_q / (3.0 * HBARC ** 3),
        "M": (M_u, M_d, M_s), "Delta": (D1, D2, D3),
    }


def solve_njl_direct_10d(mu_q, gV_g, H_g, Kp_k, x0_9=None, nq0=0.10, T=0.2):
    L3 = LAMBDA ** 3
    gV = gV_g * G_COUP

    def res_10d(x10):
        nq_m3 = x10[9] * L3
        r9, info = eval_njl_point(x10[:9], mu_q - 2.0 * gV * nq_m3, H_g, Kp_k, T=T)
        return np.concatenate([r9, [(info["nq"] * (HBARC ** 3) - nq_m3) / L3]])

    if x0_9 is not None:
        seeds = [np.concatenate([x0_9, [nq0]])]
    else:
        d_base = -0.025 * (max(0.3, H_g / 1.4) ** 1.4)
        seeds = [
            np.array([-0.002, -0.002, -0.030, sc * d_base, sc * d_base, 1.08 * sc * d_base, 0.0, -0.025, 0.0, nq_try])
            for sc in (1.6, 1.0, 2.2, 0.7) for nq_try in (0.09, 0.13)
        ]

    best = None
    for x0_10 in seeds:
        sol = root(res_10d, x0_10, method="hybr", tol=1e-11)
        nq_m3 = sol.x[9] * L3
        r9, info = eval_njl_point(sol.x[:9], mu_q - 2.0 * gV * nq_m3, H_g, Kp_k, T=T)
        mres = float(np.max(np.abs(res_10d(sol.x))))
        P = info["P0"] + (gV * nq_m3 ** 2) / (HBARC ** 3)
        nB = nq_m3 / (3.0 * HBARC ** 3)
        cand = {
            "P": P, "eps": 3.0 * mu_q * nB - P, "nB": nB,
            "M": info["M"], "Delta": info["Delta"], "max_res": mres,
        }
        if mres < 1e-10 and min(abs(d) for d in info["Delta"]) > 10.0:
            return cand
        if best is None or mres < best["max_res"]:
            best = cand
    return best


def _I_energy(a, b, M):
    def F(p):
        E = np.sqrt(p * p + M * M)
        return 0.125 * (p * E * (2 * p * p + M * M) - (M ** 4) * np.arcsinh(p / M)) if M > 1e-12 else 0.25 * (p ** 4)
    return F(b) - F(a)


def _I_scalar(a, b, M):
    def F(p):
        E = np.sqrt(p * p + M * M)
        return 0.5 * (p * E - (M * M) * np.arcsinh(p / M)) if M > 1e-12 else 0.5 * (p * p)
    return F(b) - F(a)


def unpaired_one_mode(M, mu):
    amu = abs(mu)
    sgn = 1.0 if mu >= 0.0 else -1.0
    pF = min(LAMBDA, np.sqrt(max(0.0, amu * amu - M * M))) if (amu > M and M >= 0.0) else 0.0
    Mp = abs(M)
    Om = -(1.0 / (np.pi ** 2)) * (_I_energy(pF, LAMBDA, Mp) + amu * (pF ** 3) / 3.0)
    dOm_dM = -(M / (np.pi ** 2)) * _I_scalar(pF, LAMBDA, Mp)
    dOm_dmu = -sgn * (pF ** 3) / (3.0 * np.pi ** 2)
    return Om, dOm_dM, dOm_dmu


def eval_nq_exact(y4, mu_q_star):
    L3 = LAMBDA ** 3
    su, sd, ss, muQ = y4[0] * L3, y4[1] * L3, y4[2] * L3, y4[3] * LAMBDA
    Mu = M_U0 - 4.0 * G_COUP * su + 2.0 * K_COUP * sd * ss
    Md = M_D0 - 4.0 * G_COUP * sd + 2.0 * K_COUP * ss * su
    Ms = M_S0 - 4.0 * G_COUP * ss + 2.0 * K_COUP * su * sd
    om_u, dm_u, dmu_u = unpaired_one_mode(Mu, mu_q_star + 2.0 / 3.0 * muQ)
    om_d, dm_d, dmu_d = unpaired_one_mode(Md, mu_q_star - 1.0 / 3.0 * muQ)
    om_s, dm_s, dmu_s = unpaired_one_mode(Ms, mu_q_star - 1.0 / 3.0 * muQ)
    Om_s = 3.0 * (om_u + om_d + om_s)
    n_u, n_d, n_s = -3.0 * dmu_u, -3.0 * dmu_d, -3.0 * dmu_s
    n_q = n_u + n_d + n_s
    nQ_q = (2.0 / 3.0) * n_u - (1.0 / 3.0) * (n_d + n_s)
    Om_l, nQ_l = lepton_thermo(muQ)
    Om_c = 2.0 * G_COUP * (su * su + sd * sd + ss * ss) - 4.0 * K_COUP * su * sd * ss
    Om_tot = (Om_s + Om_c - OMEGA_VAC) + Om_l
    res = np.array([(3 * dm_u - su) / L3, (3 * dm_d - sd) / L3, (3 * dm_s - ss) / L3, (nQ_q + nQ_l) / L3])
    return res, {"P0": -Om_tot / (HBARC ** 3), "nq": n_q / (HBARC ** 3), "nB": n_q / (3.0 * HBARC ** 3), "M": (Mu, Md, Ms)}


def eval_2sc_exact(y6, mu_q_star, H_g, Kp_k):
    L3 = LAMBDA ** 3
    su, sd, ss, d3 = y6[0] * L3, y6[1] * L3, y6[2] * L3, y6[3] * L3
    mu8, muQ = y6[4] * LAMBDA, y6[5] * LAMBDA
    H, Kp = H_g * G_COUP, Kp_k * K_COUP
    Mu = M_U0 - 4.0 * G_COUP * su + 2.0 * K_COUP * sd * ss
    Md = M_D0 - 4.0 * G_COUP * sd + 2.0 * K_COUP * ss * su
    Ms = M_S0 - 4.0 * G_COUP * ss + 2.0 * K_COUP * su * sd + 0.25 * Kp * d3 * d3
    D3 = -2.0 * d3 * (H - 0.25 * Kp * ss)

    s3_inv = 1.0 / np.sqrt(3.0)
    mu_rg = mu_q_star + mu8 * s3_inv
    mu_b = mu_q_star - 2.0 * mu8 * s3_inv
    om_rgs, dm_rgs, dmu_rgs = unpaired_one_mode(Ms, mu_rg - muQ / 3.0)
    om_bs, dm_bs, dmu_bs = unpaired_one_mode(Ms, mu_b - muQ / 3.0)
    om_bu, dm_bu, dmu_bu = unpaired_one_mode(Mu, mu_b + 2.0 * muQ / 3.0)
    om_bd, dm_bd, dmu_bd = unpaired_one_mode(Md, mu_b - muQ / 3.0)
    Om_s = 2.0 * om_rgs + om_bs + om_bu + om_bd
    dOm_dM = np.array([dm_bu, dm_bd, 2.0 * dm_rgs + dm_bs])
    n_rgs, n_bs, n_bu, n_bd = -2.0 * dmu_rgs, -dmu_bs, -dmu_bu, -dmu_bd

    mu_rgu, mu_rgd = mu_rg + 2.0 * muQ / 3.0, mu_rg - muQ / 3.0
    N = len(P48)
    H4 = np.zeros((N, 4, 4), dtype=np.float64)
    H4[:, 0, 0] = Md - mu_rgd; H4[:, 1, 1] = -Md - mu_rgd
    H4[:, 0, 1] = P48; H4[:, 1, 0] = P48
    H4[:, 2, 2] = Mu + mu_rgu; H4[:, 3, 3] = -Mu + mu_rgu
    H4[:, 2, 3] = P48; H4[:, 3, 2] = P48
    H4[:, 0, 3] = -D3; H4[:, 3, 0] = -D3; H4[:, 1, 2] = D3; H4[:, 2, 1] = D3
    evals, evecs = np.linalg.eigh(H4)
    T = 0.2
    ae = np.abs(evals)
    f = ae + 2.0 * T * np.log1p(np.exp(-ae / T))
    df = np.tanh(evals / (2.0 * T))
    Om_s -= 2.0 * np.einsum("p,pn->", W48, f)
    W = -2.0 * W48[:, None] * df
    diag = np.einsum("pn,prn->r", W, evecs * evecs)
    dOm_dD3 = 2.0 * np.einsum("pn,pn->", W, evecs[:, 1, :] * evecs[:, 2, :] - evecs[:, 0, :] * evecs[:, 3, :])
    dOm_dM[1] += diag[0] - diag[1]
    dOm_dM[0] += diag[2] - diag[3]
    n_rgd = diag[0] + diag[1]
    n_rgu = -(diag[2] + diag[3])

    n_q = n_rgu + n_rgd + n_rgs + n_bu + n_bd + n_bs
    n_8 = s3_inv * (n_rgu + n_rgd + n_rgs - 2.0 * (n_bu + n_bd + n_bs))
    nQ_q = (2.0 / 3.0) * (n_rgu + n_bu) - (1.0 / 3.0) * (n_rgd + n_rgs + n_bd + n_bs)
    Om_l, nQ_l = lepton_thermo(muQ)
    Om_c = 2.0 * G_COUP * (su * su + sd * sd + ss * ss) + (H - 0.5 * Kp * ss) * d3 * d3 - 4.0 * K_COUP * su * sd * ss
    Om_tot = (Om_s + Om_c - OMEGA_VAC) + Om_l
    res = np.array([
        (dOm_dM[0] - su) / L3, (dOm_dM[1] - sd) / L3, (dOm_dM[2] - ss) / L3,
        (dOm_dD3 - d3) / L3, n_8 / L3, (nQ_q + nQ_l) / L3,
    ])
    return res, {
        "P0": -Om_tot / (HBARC ** 3), "nq": n_q / (HBARC ** 3), "nB": n_q / (3.0 * HBARC ** 3),
        "M": (Mu, Md, Ms), "Delta": (0.0, 0.0, D3),
    }


def solve_2sc_direct_7d(mu_q, gV_g, H_g, Kp_k, nB_guess):
    L3 = LAMBDA ** 3
    gV = gV_g * G_COUP

    def res_7d(z7):
        nq_m3 = z7[6] * L3
        r6, info = eval_2sc_exact(z7[:6], mu_q - 2.0 * gV * nq_m3, H_g, Kp_k)
        return np.concatenate([r6, [(info["nq"] * (HBARC ** 3) - nq_m3) / L3]])

    z0 = np.array([-0.008, -0.008, -0.055, -0.03, -0.02, -0.14, 3.0 * nB_guess * (HBARC ** 3) / L3])
    sol = root(res_7d, z0, method="hybr", tol=1e-11)
    nq_m3 = sol.x[6] * L3
    _, info = eval_2sc_exact(sol.x[:6], mu_q - 2.0 * gV * nq_m3, H_g, Kp_k)
    mres = float(np.max(np.abs(res_7d(sol.x))))
    P = info["P0"] + gV * (nq_m3 ** 2) / (HBARC ** 3)
    nB = nq_m3 / (3.0 * HBARC ** 3)
    return {"P": P, "nB": nB, "D3": abs(info["Delta"][2]), "max_res": mres}


def solve_cfl_5d(mu_q_star, H_g, Kp_k, x5_0=None, T=0.2):
    if x5_0 is None:
        d_g = -0.025 * (max(0.25, H_g / 1.4) ** 1.4)
        x5_0 = np.array([-0.004, -0.035, d_g, d_g * 1.1, -0.025])

    def f5(y):
        x9 = np.array([y[0], y[0], y[1], y[2], y[2], y[3], 0.0, y[4], 0.0])
        r, _ = eval_njl_point(x9, mu_q_star, H_g, Kp_k, T=T)
        return np.array([r[0], r[2], r[3], r[5], r[7]])

    sol = root(f5, x5_0, method="hybr", tol=1e-9, options={"maxfev": 200})
    y = sol.x
    x9 = np.array([y[0], y[0], y[1], y[2], y[2], y[3], 0.0, y[4], 0.0])
    r9, info = eval_njl_point(x9, mu_q_star, H_g, Kp_k, T=T)
    max_r9 = float(np.max(np.abs(r9)))
    if max_r9 > 1e-6 and min(abs(d) for d in info["Delta"]) > 2.0 and max_r9 < 0.02:
        sol9 = root(lambda x: eval_njl_point(x, mu_q_star, H_g, Kp_k, T=T)[0], x9,
                    method="hybr", tol=1e-8, options={"maxfev": 100})
        r9b, infob = eval_njl_point(sol9.x, mu_q_star, H_g, Kp_k, T=T)
        if float(np.max(np.abs(r9b))) < max_r9:
            x9, info, max_r9 = sol9.x, infob, float(np.max(np.abs(r9b)))
            y = np.array([0.5 * (x9[0] + x9[1]), x9[2], 0.5 * (x9[3] + x9[4]), x9[5], x9[7]])
    info["x5"] = y
    info["x9"] = x9
    info["max_res"] = max_r9
    info["success"] = bool(max_r9 < 1e-6 and min(abs(d) for d in info["Delta"]) > 1.5)
    return info


def _trace_nq(mu_grid):
    y_hi = np.array([-0.002, -0.002, -0.03, -0.15])
    hi_sols = {}
    for ms in mu_grid[::-1]:
        sol = root(lambda y: eval_nq_exact(y, ms)[0], y_hi, method="hybr", tol=1e-11)
        r, info = eval_nq_exact(sol.x, ms)
        if np.max(np.abs(r)) < 1e-8:
            y_hi = sol.x
            hi_sols[ms] = info
    y_lo = np.array([-0.059, -0.059, -0.075, 0.0])
    lo_sols = {}
    for ms in mu_grid:
        sol = root(lambda y: eval_nq_exact(y, ms)[0], y_lo, method="hybr", tol=1e-11)
        r, info = eval_nq_exact(sol.x, ms)
        if np.max(np.abs(r)) < 1e-8:
            y_lo = sol.x
            lo_sols[ms] = info
    out = []
    for ms in mu_grid:
        best = max([d for d in (hi_sols.get(ms), lo_sols.get(ms)) if d is not None], key=lambda d: d["P0"])
        out.append([ms, best["P0"], best["nq"], best["nB"], best["M"][0], best["M"][1], best["M"][2], 0.0, 0.0, 0.0])
    return np.array(out)


def _solve_table_point(args):
    H_g, Kp_k, mu_grid = args
    n_mu = len(mu_grid)
    cfl_arr = np.full((n_mu, 10), np.nan)
    sc2_arr = np.full((n_mu, 10), np.nan)

    # 1. CFL branch
    seed_mus = [500.0, 530.0, 460.0] if H_g >= 0.80 else [540.0, 520.0, 500.0]
    i0, s0 = None, None
    for m_try in seed_mus:
        idx_try = int(np.argmin(np.abs(mu_grid - m_try)))
        for d_scale in (1.0, 0.5, 1.5, 0.25):
            d_g = -0.025 * (max(0.3, H_g / 1.4) ** 1.3) * d_scale
            s = solve_cfl_5d(mu_grid[idx_try], H_g, Kp_k, x5_0=np.array([-0.003, -0.028, d_g, d_g * 1.08, -0.025]))
            if s["success"]:
                i0, s0 = idx_try, s
                break
        if s0 is not None:
            break

    if s0 is not None:
        def fill_cfl(k, ms, info):
            cfl_arr[k] = [ms, info["P0"], info["nq"], info["nB"], info["M"][0], info["M"][1], info["M"][2],
                          abs(info["Delta"][0]), abs(info["Delta"][1]), abs(info["Delta"][2])]

        fill_cfl(i0, mu_grid[i0], s0)
        x_prev = s0["x5"]
        for k in range(i0 + 1, n_mu):
            s = solve_cfl_5d(mu_grid[k], H_g, Kp_k, x5_0=x_prev)
            if s["success"]:
                x_prev = s["x5"]; fill_cfl(k, mu_grid[k], s)
            else:
                break
        x_prev = s0["x5"]
        for k in range(i0 - 1, -1, -1):
            s = solve_cfl_5d(mu_grid[k], H_g, Kp_k, x5_0=x_prev)
            if not s["success"]:
                s_mid = solve_cfl_5d(0.5 * (mu_grid[k + 1] + mu_grid[k]), H_g, Kp_k, x5_0=x_prev)
                if s_mid["success"]:
                    s = solve_cfl_5d(mu_grid[k], H_g, Kp_k, x5_0=s_mid["x5"])
            if s["success"]:
                x_prev = s["x5"]; fill_cfl(k, mu_grid[k], s)
            else:
                break

    # 2. 2SC branch: dual-seed tracing (mid-mu + high-mu) prevents chiral-restoration gaps at low H
    def trace_2sc_from(seed_list):
        arr = np.full((n_mu, 10), np.nan)
        idx_2, s2, y2 = None, None, None
        for m_try in seed_list:
            idx_try = int(np.argmin(np.abs(mu_grid - m_try)))
            for d_scale in (1.0, 0.4, 1.6, 0.2):
                d3_g = -0.025 * (max(0.3, H_g / 1.4) ** 1.3) * d_scale
                y_init = np.array([-0.008, -0.008, -0.055 if m_try < 450 else -0.028, d3_g, -0.02, -0.14])
                sol = root(lambda y: eval_2sc_exact(y, mu_grid[idx_try], H_g, Kp_k)[0],
                           y_init, method="hybr", tol=1e-9, options={"maxfev": 200})
                r, info = eval_2sc_exact(sol.x, mu_grid[idx_try], H_g, Kp_k)
                if np.max(np.abs(r)) < 1e-6 and abs(info["Delta"][2]) > 1.5:
                    idx_2, s2, y2 = idx_try, info, sol.x
                    break
            if s2 is not None:
                break
        if s2 is None:
            return arr

        def fill(k, ms, info):
            arr[k] = [ms, info["P0"], info["nq"], info["nB"], info["M"][0], info["M"][1], info["M"][2],
                      0.0, 0.0, abs(info["Delta"][2])]

        fill(idx_2, mu_grid[idx_2], s2)
        yp = y2
        for k in range(idx_2 + 1, n_mu):
            sol = root(lambda y: eval_2sc_exact(y, mu_grid[k], H_g, Kp_k)[0], yp,
                       method="hybr", tol=1e-9, options={"maxfev": 200})
            r, info = eval_2sc_exact(sol.x, mu_grid[k], H_g, Kp_k)
            if np.max(np.abs(r)) < 1e-6 and abs(info["Delta"][2]) > 1.5:
                yp = sol.x; fill(k, mu_grid[k], info)
            else:
                break
        yp = y2
        for k in range(idx_2 - 1, -1, -1):
            sol = root(lambda y: eval_2sc_exact(y, mu_grid[k], H_g, Kp_k)[0], yp,
                       method="hybr", tol=1e-9, options={"maxfev": 200})
            r, info = eval_2sc_exact(sol.x, mu_grid[k], H_g, Kp_k)
            if np.max(np.abs(r)) < 1e-6 and abs(info["Delta"][2]) > 1.5:
                yp = sol.x; fill(k, mu_grid[k], info)
            else:
                break
        return arr

    s_mid = trace_2sc_from((420.0, 380.0, 460.0))
    s_hi = trace_2sc_from((520.0, 500.0, 480.0))
    for k in range(n_mu):
        f_m, f_h = np.isfinite(s_mid[k, 1]), np.isfinite(s_hi[k, 1])
        if f_m and f_h:
            sc2_arr[k] = s_mid[k] if s_mid[k, 1] >= s_hi[k, 1] else s_hi[k]
        elif f_m:
            sc2_arr[k] = s_mid[k]
        elif f_h:
            sc2_arr[k] = s_hi[k]

    return cfl_arr, sc2_arr


class NJLQuarkModel:
    """Fixed-nB-interpolated 3-phase HK-NJL EOS (0.05 n0 mesh) with exact g_V decoupling and exact ground-state envelope."""

    def __init__(self, H_grid, Kp_grid, mu_grid, nq_table, cfl_table, sc2_table):
        self.H_grid = np.asarray(H_grid, dtype=np.float64)
        self.Kp_grid = np.asarray(Kp_grid, dtype=np.float64)
        self.mu_grid = np.asarray(mu_grid, dtype=np.float64)
        self.nq_table = nq_table
        self.cfl_table = cfl_table
        self.sc2_table = sc2_table
        self.H_min, self.H_max = float(self.H_grid[0]), float(self.H_grid[-1])
        self.Kp_min, self.Kp_max = float(self.Kp_grid[0]), float(self.Kp_grid[-1])

        self.xi_grid = np.linspace(1.5, 11.5, 201)
        self.nB_grid = self.xi_grid * N0
        NH, NK, NXI = len(self.H_grid), len(self.Kp_grid), len(self.xi_grid)
        self.cfl_nB = np.full((NH, NK, NXI, 6), np.nan)
        self.sc2_nB = np.full((NH, NK, NXI, 6), np.nan)

        for ih in range(NH):
            for ik in range(NK):
                for raw, dst in ((self.cfl_table[ih, ik], self.cfl_nB[ih, ik]),
                                 (self.sc2_table[ih, ik], self.sc2_nB[ih, ik])):
                    fin = np.isfinite(raw[:, 1]) & np.isfinite(raw[:, 3])
                    if np.sum(fin) < 4:
                        continue
                    r = raw[fin]
                    keep = np.ones(len(r), dtype=bool)
                    for j in range(1, len(r)):
                        if r[j, 3] <= r[j - 1, 3] + 1e-6:
                            keep[j] = False
                    r = r[keep]
                    if len(r) < 4:
                        continue
                    in_r = (self.nB_grid >= r[0, 3]) & (self.nB_grid <= r[-1, 3])
                    if not np.any(in_r):
                        continue
                    nb_q = self.nB_grid[in_r]
                    dst[in_r, 0] = np.interp(nb_q, r[:, 3], r[:, 0])
                    dst[in_r, 1] = np.interp(nb_q, r[:, 3], r[:, 1])
                    dst[in_r, 2] = np.interp(nb_q, r[:, 3], r[:, 6])
                    dst[in_r, 3] = np.interp(nb_q, r[:, 3], r[:, 7])
                    dst[in_r, 4] = np.interp(nb_q, r[:, 3], r[:, 8])
                    dst[in_r, 5] = np.interp(nb_q, r[:, 3], r[:, 9])

        fin = np.isfinite(nq_table[:, 1]) & np.isfinite(nq_table[:, 3])
        self._nq_clean = nq_table[fin]

    def _interp_nB_table(self, table_nB, H_g, Kp_k):
        H_c = min(max(H_g, self.H_min), self.H_max)
        K_c = min(max(Kp_k, self.Kp_min), self.Kp_max)
        ih = int(np.searchsorted(self.H_grid, H_c, side="right")) - 1
        ik = int(np.searchsorted(self.Kp_grid, K_c, side="right")) - 1
        ih = min(max(ih, 0), len(self.H_grid) - 2)
        ik = min(max(ik, 0), len(self.Kp_grid) - 2)

        th = (H_c - self.H_grid[ih]) / (self.H_grid[ih + 1] - self.H_grid[ih])
        tk = (K_c - self.Kp_grid[ik]) / (self.Kp_grid[ik + 1] - self.Kp_grid[ik])

        weights = [
            ((1.0 - th) * (1.0 - tk), table_nB[ih, ik]),
            (th * (1.0 - tk), table_nB[ih + 1, ik]),
            ((1.0 - th) * tk, table_nB[ih, ik + 1]),
            (th * tk, table_nB[ih + 1, ik + 1]),
        ]
        active = [(w, arr) for w, arr in weights if w > 1e-12]
        valid = np.ones(len(self.nB_grid), dtype=bool)
        for _, arr in active:
            valid &= np.isfinite(arr[:, 0])
        if np.sum(valid) < 4:
            return None
        res = np.zeros((int(np.sum(valid)), 6), dtype=np.float64)
        for w, arr in active:
            res += w * arr[valid]
        return self.nB_grid[valid], res

    @staticmethod
    def _map_nB_branch_gv(nB, cols, gV_g):
        gV = gV_g * G_COUP
        nq_m3 = (3.0 * nB) * (HBARC ** 3)
        muB = 3.0 * (cols[:, 0] + 2.0 * gV * nq_m3)
        P = cols[:, 1] + gV * (nq_m3 ** 2) / (HBARC ** 3)
        if np.all(np.diff(muB) > 1e-6):
            return {
                "muB": muB, "P": P, "nB": nB,
                "Ms": cols[:, 2], "D1": cols[:, 3], "D2": cols[:, 4], "D3": cols[:, 5],
            }
        keep = np.ones(len(muB), dtype=bool)
        last = muB[0]
        for i in range(1, len(muB)):
            if muB[i] <= last + 1e-6:
                keep[i] = False
            else:
                last = muB[i]
        if np.sum(keep) < 4:
            return None
        return {
            "muB": muB[keep], "P": P[keep], "nB": nB[keep],
            "Ms": cols[keep, 2], "D1": cols[keep, 3], "D2": cols[keep, 4], "D3": cols[keep, 5],
        }

    def _map_nq_gv(self, gV_g):
        arr = self._nq_clean
        gV = gV_g * G_COUP
        nq_m3 = arr[:, 2] * (HBARC ** 3)
        muB = 3.0 * (arr[:, 0] + 2.0 * gV * nq_m3)
        P = arr[:, 1] + gV * (nq_m3 ** 2) / (HBARC ** 3)
        nB = arr[:, 3]
        if np.all(np.diff(muB) > 1e-6) and np.all(np.diff(nB) >= -1e-5):
            return {
                "muB": muB, "P": P, "nB": nB,
                "Ms": arr[:, 6], "D1": arr[:, 7], "D2": arr[:, 8], "D3": arr[:, 9],
            }
        keep = np.ones(len(muB), dtype=bool)
        for i in range(1, len(muB)):
            if muB[i] <= muB[i - 1] + 1e-6 or nB[i] < nB[i - 1] - 1e-5:
                keep[i] = False
        return {
            "muB": muB[keep], "P": P[keep], "nB": nB[keep],
            "Ms": arr[keep, 6], "D1": arr[keep, 7], "D2": arr[keep, 8], "D3": arr[keep, 9],
        }

    def get_cfl_branch(self, gV_g, H_g, Kp_k):
        res = self._interp_nB_table(self.cfl_nB, H_g, Kp_k)
        return None if res is None else self._map_nB_branch_gv(res[0], res[1], gV_g)

    def get_2sc_branch(self, gV_g, H_g, Kp_k):
        res = self._interp_nB_table(self.sc2_nB, H_g, Kp_k)
        return None if res is None else self._map_nB_branch_gv(res[0], res[1], gV_g)

    def get_branches(self, gV_g, H_g, Kp_k):
        branches = {1: self._map_nq_gv(gV_g)}
        br_2sc = self.get_2sc_branch(gV_g, H_g, Kp_k)
        br_cfl = self.get_cfl_branch(gV_g, H_g, Kp_k)
        if br_2sc is not None:
            branches[2] = br_2sc
        if br_cfl is not None:
            branches[3] = br_cfl
        return branches

    @staticmethod
    def exact_ground_state_segments(branches, n_scan=300):
        """Exact thermodynamic upper envelope P_Q(mu_B) = max(0, P_NQ, P_2SC, P_CFL) with exact Maxwell crossings."""
        hi_mus = [b["muB"][-1] for b in branches.values() if b["nB"][-1] >= 10.0 * N0]
        mu_max = min(min(hi_mus) if hi_mus else max(b["muB"][-1] for b in branches.values()), 3600.0)
        mu_min = min(b["muB"][0] for b in branches.values())
        mu_scan = np.linspace(max(600.0, mu_min), mu_max, n_scan)

        pids = list(branches.keys())
        P_mat = np.full((len(pids), len(mu_scan)), -1e9)
        for i, pid in enumerate(pids):
            b = branches[pid]
            in_d = (mu_scan >= b["muB"][0]) & (mu_scan <= b["muB"][-1])
            if np.any(in_d):
                P_mat[i, in_d] = np.interp(mu_scan[in_d], b["muB"], b["P"])

        best_idx = np.argmax(P_mat, axis=0)
        best_P = P_mat[best_idx, np.arange(len(mu_scan))]
        win_pid = np.where(best_P > 0.0, np.array(pids)[best_idx], 0)

        pos = np.where(win_pid > 0)[0]
        if len(pos) < 5:
            return None

        def eval_P(pid, mu_val):
            b = branches[pid]
            if mu_val < b["muB"][0] or mu_val > b["muB"][-1]:
                return -1e9
            return float(np.interp(mu_val, b["muB"], b["P"]))

        i0, i1 = int(pos[0]), int(pos[-1])
        w_sub = win_pid[i0:i1 + 1]
        changes = np.where(w_sub[1:] != w_sub[:-1])[0] + i0 + 1

        cur_pid = int(win_pid[i0])
        if i0 > 0 and branches[cur_pid]["muB"][0] <= mu_scan[i0 - 1]:
            p0, p1 = eval_P(cur_pid, mu_scan[i0 - 1]), eval_P(cur_pid, mu_scan[i0])
            mu_start = mu_scan[i0 - 1] + (0.0 - p0) / max(p1 - p0, 1e-12) * (mu_scan[i0] - mu_scan[i0 - 1])
        else:
            mu_start = max(float(mu_scan[i0]), float(branches[cur_pid]["muB"][0]))

        raw_segs = []
        for k in changes:
            p_new = int(win_pid[k])
            m_lo, m_hi = float(mu_scan[k - 1]), float(mu_scan[k])
            if p_new == 0:
                if cur_pid > 0:
                    raw_segs.append((cur_pid, mu_start, m_lo))
                cur_pid = 0
                continue
            if cur_pid == 0:
                cur_pid = p_new
                mu_start = m_hi
                continue
            for _ in range(26):
                m_mid = 0.5 * (m_lo + m_hi)
                if eval_P(cur_pid, m_mid) >= eval_P(p_new, m_mid):
                    m_lo = m_mid
                else:
                    m_hi = m_mid
            mu_tr = 0.5 * (m_lo + m_hi)
            if mu_tr > mu_start + 1e-4:
                raw_segs.append((cur_pid, mu_start, mu_tr))
            cur_pid = p_new
            mu_start = mu_tr
        if cur_pid > 0 and mu_scan[i1] > mu_start + 1e-4:
            raw_segs.append((cur_pid, mu_start, float(mu_scan[i1])))

        segs = []
        for pid, ms, me in raw_segs:
            b = branches[pid]
            ms_c = max(ms, float(b["muB"][0]))
            me_c = min(me, float(b["muB"][-1]))
            if me_c <= ms_c + 1e-3:
                continue
            ns = float(np.interp(ms_c, b["muB"], b["nB"]))
            ne = float(np.interp(me_c, b["muB"], b["nB"]))
            if ne <= ns + 1e-6:
                continue
            segs.append({
                "pid": pid, "mu_lo": ms_c, "mu_hi": me_c,
                "n_lo": ns, "n_hi": ne,
                "P_lo": float(np.interp(ms_c, b["muB"], b["P"])),
                "P_hi": float(np.interp(me_c, b["muB"], b["P"])),
                "br": b,
            })
        return segs if segs else None

    def get_quark_eos_exact(self, gV_g, H_g, Kp_k):
        """Exact ground-state EOS arrays (preserving exact constant-P Maxwell plateaus)."""
        branches = self.get_branches(gV_g, H_g, Kp_k)
        segs = self.exact_ground_state_segments(branches)
        if not segs:
            return None
        n_l, e_l, P_l, mu_l = [], [], [], []
        for s in segs:
            b = s["br"]
            m_int = (b["muB"] > s["mu_lo"] + 1e-5) & (b["muB"] < s["mu_hi"] - 1e-5)
            mus = np.concatenate([[s["mu_lo"]], b["muB"][m_int], [s["mu_hi"]]])
            ns = np.interp(mus, b["muB"], b["nB"])
            Ps = np.interp(mus, b["muB"], b["P"])
            n_l.append(ns); P_l.append(Ps); mu_l.append(mus); e_l.append(mus * ns - Ps)
        return {
            "nB": np.concatenate(n_l), "P": np.concatenate(P_l),
            "muB": np.concatenate(mu_l), "eps": np.concatenate(e_l), "segs": segs,
        }

    @staticmethod
    def eval_gs_micro(segs, n_target):
        """Evaluate exact ground-state (phase_id, Ms, D1, D2, D3, muB, P) at density n_target."""
        for s in segs:
            if s["n_lo"] - 1e-9 <= n_target <= s["n_hi"] + 1e-9:
                b = s["br"]
                return (
                    s["pid"],
                    float(np.interp(n_target, b["nB"], b["Ms"])),
                    float(np.interp(n_target, b["nB"], b["D1"])),
                    float(np.interp(n_target, b["nB"], b["D2"])),
                    float(np.interp(n_target, b["nB"], b["D3"])),
                    float(np.interp(n_target, b["nB"], b["muB"])),
                    float(np.interp(n_target, b["nB"], b["P"])),
                )
        for k in range(len(segs) - 1):
            if segs[k]["n_hi"] < n_target < segs[k + 1]["n_lo"]:
                s_hi = segs[k + 1]
                b = s_hi["br"]
                return (
                    -1,
                    float(np.interp(s_hi["mu_lo"], b["muB"], b["Ms"])),
                    float(np.interp(s_hi["mu_lo"], b["muB"], b["D1"])),
                    float(np.interp(s_hi["mu_lo"], b["muB"], b["D2"])),
                    float(np.interp(s_hi["mu_lo"], b["muB"], b["D3"])),
                    float(s_hi["mu_lo"]),
                    float(s_hi["P_lo"]),
                )
        return None

    @staticmethod
    def quark_eos_on_n_grid(qeos, n_grid):
        """Exact lever-rule interpolation of (eps_Q, P_Q, mu_Q) onto density grid n_grid."""
        n_knots = np.concatenate([[0.0], qeos["nB"]])
        eps_knots = np.concatenate([[0.0], qeos["eps"]])
        P_knots = np.concatenate([[0.0], qeos["P"]])
        keep = np.ones(len(n_knots), dtype=bool)
        for i in range(1, len(n_knots)):
            if n_knots[i] <= n_knots[i - 1] + 1e-9:
                keep[i] = False
        n_k, e_k, P_k = n_knots[keep], eps_knots[keep], P_knots[keep]
        if n_grid[-1] > n_k[-1]:
            return None
        e_out = np.interp(n_grid, n_k, e_k)
        P_out = np.interp(n_grid, n_k, P_k)
        mu_out = (e_out + P_out) / np.maximum(n_grid, 1e-12)
        return e_out, P_out, mu_out


# ==============================================================================
# 2. Crust, Beta-Equilibrated Nuclear Meta-Model, & 4 Crossover Prescriptions
# ==============================================================================
def build_togashi_crust():
    segments = [
        (1e-9, 5e-7, 149.9, 0.0, -7.112e-2, 9.168, -1.522, 1.271, 0.97508),
        (5e-7, 1.5e-3, 148.2, 0.0, -3.391e-2, 6.922, -3.591e-9, 1.224, 1.0e-2),
        (1.5e-3, 5e-2, 150.9, 0.0, 9.940e-2, 3.941, -6.422e-4, 2.205, 9.353e-2),
        (5e-2, 0.26, 150.1, 0.0, 0.9845, 1.443, 1.861, 5.059, 0.7864),
    ]
    xi_a, e_a, P_a, m_a, c_a = [], [], [], [], []
    for i, (x0, x1, a, d0, d1, d2, d3, l2, l3) in enumerate(segments):
        xi = np.geomspace(x0, x1, 45, endpoint=(i == len(segments) - 1))
        eps = a * xi + d0 + d1 * xi * np.log(xi) + d2 * (xi ** l2) + d3 * (xi ** l3)
        P = -d0 + d1 * xi + (l2 - 1.0) * d2 * (xi ** l2) + (l3 - 1.0) * d3 * (xi ** l3)
        mu = (a + d1 * (1.0 + np.log(xi)) + l2 * d2 * (xi ** (l2 - 1.0)) + l3 * d3 * (xi ** (l3 - 1.0))) / N0
        dP = d1 + l2 * (l2 - 1.0) * d2 * (xi ** (l2 - 1.0)) + l3 * (l3 - 1.0) * d3 * (xi ** (l3 - 1.0))
        xi_a.append(xi); e_a.append(eps); P_a.append(P); m_a.append(mu); c_a.append(dP / (mu * N0))
    xi_c = np.concatenate(xi_a); e_c = np.concatenate(e_a); P_c = np.concatenate(P_a)
    m_c = np.concatenate(m_a); c_c = np.concatenate(c_a)
    keep = np.ones(len(P_c), dtype=bool)
    for k in range(1, len(P_c)):
        if P_c[k] <= P_c[k - 1] or e_c[k] <= e_c[k - 1]:
            keep[k] = False
    return xi_c[keep] * N0, e_c[keep], P_c[keep], m_c[keep], np.clip(c_c[keep], 1e-6, 1.0)


_CRUST = build_togashi_crust()


def _lepton_npe(mu_e):
    n_l = eps_l = P_l = 0.0
    for m in (ME, MMU):
        if mu_e > m:
            pF = np.sqrt(mu_e * mu_e - m * m)
            n_l += (pF ** 3) / (3.0 * np.pi ** 2 * HBARC ** 3)
            eps_l += (mu_e * pF * (2.0 * mu_e ** 2 - m ** 2) - m ** 4 * np.arcsinh(pF / m)) / (8.0 * np.pi ** 2 * HBARC ** 3)
            P_l += (mu_e * pF * (2.0 * mu_e ** 2 - 5.0 * m ** 2) + 3.0 * m ** 4 * np.arcsinh(pF / m)) / (24.0 * np.pi ** 2 * HBARC ** 3)
    return n_l, eps_l, P_l


def build_nuclear_metamodel(n_grid, E0=-16.0, K0=240.0, J0=-180.0, Esym0=31.7, L=54.0, Ksym=-100.0, Jsym=200.0):
    n_arr = np.asarray(n_grid, dtype=np.float64)
    x = (n_arr - N0) / (3.0 * N0)
    dx = 1.0 / (3.0 * N0)
    E_snm = E0 + 0.5 * K0 * x ** 2 + (J0 / 6.0) * x ** 3
    dE_snm = (K0 * x + 0.5 * J0 * x ** 2) * dx
    E_sym = Esym0 + L * x + 0.5 * Ksym * x ** 2 + (Jsym / 6.0) * x ** 3
    dE_sym = (L + Ksym * x + 0.5 * Jsym * x ** 2) * dx

    eps_tot = np.zeros_like(n_arr)
    P_tot = np.zeros_like(n_arr)
    mu_B = np.zeros_like(n_arr)
    max_beta_err = 0.0
    max_charge_err = 0.0
    for i, n in enumerate(n_arr):
        es = E_sym[i]
        if es <= 0.5:
            d, me_v = 1.0, 0.0
        else:
            def qres(yp):
                mue = 4.0 * es * (1.0 - 2.0 * yp)
                return n * yp - _lepton_npe(mue)[0]
            yp = 0.0 if qres(0.0) >= 0.0 else brentq(qres, 0.0, 0.5, xtol=1e-13, rtol=1e-13)
            d = 1.0 - 2.0 * yp
            me_v = 4.0 * es * d
            nl_chk = _lepton_npe(me_v)[0]
            max_charge_err = max(max_charge_err, abs(n * yp - nl_chk) / n)
            max_beta_err = max(max_beta_err, abs(4.0 * es * d - me_v))
        _, eps_l, P_l = _lepton_npe(me_v)
        eps_i = n * (MN + E_snm[i] + es * d * d) + eps_l
        P_i = (n * n) * (dE_snm[i] + dE_sym[i] * d * d) + P_l
        eps_tot[i] = eps_i
        P_tot[i] = P_i
        mu_B[i] = (eps_i + P_i) / n

    cs2 = np.gradient(P_tot, n_arr, edge_order=2) / np.gradient(eps_tot, n_arr, edge_order=2)
    chi_B = 1.0 / np.gradient(mu_B, n_arr, edge_order=2)
    return {
        "n": n_arr, "eps": eps_tot, "P": P_tot, "mu": mu_B, "cs2": cs2, "chi_B": chi_B,
        "max_charge_err": max_charge_err, "max_beta_err": max_beta_err,
    }


def attach_crust_to_nuclear(nuc, n_join=0.5 * N0):
    n_cr, e_cr, P_cr, mu_cr, c2_cr = _CRUST
    m_co = nuc["n"] >= n_join - 1e-12
    mu2, P2, n2 = nuc["mu"][m_co][0], nuc["P"][m_co][0], nuc["n"][m_co][0]
    m_cr = (n_cr <= 0.22 * N0) & (P_cr < 0.85 * P2)
    mu1, P1, n1 = mu_cr[m_cr][-1], P_cr[m_cr][-1], n_cr[m_cr][-1]
    dmu = mu2 - mu1
    t = np.linspace(0.0, 1.0, 24)[1:-1]
    P_br = (2*t**3-3*t**2+1)*P1 + (t**3-2*t**2+t)*dmu*n1 + (-2*t**3+3*t**2)*P2 + (t**3-t**2)*dmu*n2
    n_br = ((6*t**2-6*t)*P1 + (3*t**2-4*t+1)*dmu*n1 + (-6*t**2+6*t)*P2 + (3*t**2-2*t)*dmu*n2) / dmu
    chi_br = ((12*t-6)*P1 + (6*t-4)*dmu*n1 + (-12*t+6)*P2 + (6*t-2)*dmu*n2) / (dmu ** 2)
    mu_br = mu1 + t * dmu
    e_br = mu_br * n_br - P_br
    c2_br = n_br / np.maximum(mu_br * chi_br, 1e-12)
    if (np.any(chi_br <= 0) or np.any(c2_br > 1.0) or np.any(n_br <= n1) or np.any(n_br >= n2)
            or np.any(P_br <= P1) or np.any(P_br >= P2) or np.any(np.diff(P_br) <= 0)):
        n_br = np.geomspace(n1, n2, 24)[1:-1]
        P_br = np.exp(np.interp(np.log(n_br), [np.log(n1), np.log(n2)], [np.log(P1), np.log(P2)]))
        e_br = np.interp(n_br, [n1, n2], [e_cr[m_cr][-1], nuc["eps"][m_co][0]])
        mu_br = (e_br + P_br) / n_br
        c2_br = np.gradient(P_br, e_br)
    return {
        "n": np.concatenate([n_cr[m_cr], n_br, nuc["n"][m_co]]),
        "eps": np.concatenate([e_cr[m_cr], e_br, nuc["eps"][m_co]]),
        "P": np.concatenate([P_cr[m_cr], P_br, nuc["P"][m_co]]),
        "mu": np.concatenate([mu_cr[m_cr], mu_br, nuc["mu"][m_co]]),
        "cs2": np.concatenate([c2_cr[m_cr], c2_br, nuc["cs2"][m_co]]),
    }


def poly5_bridge(mu_L, P_L, n_L, chi_L, mu_U, P_U, n_U, chi_U, n_pts=70):
    dmu = mu_U - mu_L
    if dmu <= 1e-6 or P_U <= P_L or n_U <= n_L:
        return False, None
    nbar_cubic = 0.5 * (n_L + n_U) + (dmu / 12.0) * (chi_L - chi_U)
    delta_n = (P_U - P_L) / dmu - nbar_cubic
    x = np.linspace(0.0, 1.0, n_pts)
    n_I = (
        n_L * (1 - 3 * x ** 2 + 2 * x ** 3) + n_U * (3 * x ** 2 - 2 * x ** 3)
        + dmu * chi_L * (x * (1 - x) ** 2) - dmu * chi_U * (x ** 2 * (1 - x))
        + delta_n * 30.0 * (x ** 2) * ((1 - x) ** 2)
    )
    chi_I = (
        n_L * (-6 * x + 6 * x ** 2) + n_U * (6 * x - 6 * x ** 2)
        + dmu * chi_L * (1 - 4 * x + 3 * x ** 2) + dmu * chi_U * (-2 * x + 3 * x ** 2)
        + delta_n * 60.0 * x * (1 - x) * (1 - 2 * x)
    ) / dmu
    if np.any(chi_I <= 0.0) or np.any(n_I <= 0.0):
        return False, None
    mu_I = mu_L + x * dmu
    cs2_I = n_I / (mu_I * chi_I)
    if np.any(cs2_I <= 0.0) or np.any(cs2_I > 1.0):
        return False, None
    P_I = P_L + dmu * (
        n_L * (x - x ** 3 + 0.5 * x ** 4) + n_U * (x ** 3 - 0.5 * x ** 4)
        + dmu * chi_L * (0.5 * x ** 2 - (2.0 / 3.0) * x ** 3 + 0.25 * x ** 4)
        + dmu * chi_U * (-(1.0 / 3.0) * x ** 3 + 0.25 * x ** 4)
        + delta_n * 30.0 * ((1.0 / 3.0) * x ** 3 - 0.5 * x ** 4 + 0.2 * x ** 5)
    )
    return True, {"mu": mu_I, "P": P_I, "n": n_I, "eps": mu_I * n_I - P_I, "cs2": cs2_I, "delta_n": delta_n}


def build_eos_poly5_ground_state(nuc_full, nuc_core, qm, gV_g, H_g, Kp_k, nL_r, nU_r, cfl_only=False):
    """
    C^2 fifth-order polynomial interpolation in P(mu_B) between hadronic matter at n_L
    and the TRUE thermodynamic quark ground state (NQ, 2SC, or CFL) at n_U, following
    any subsequent first-order phase transition (e.g., 2SC -> CFL) above n_U.
    Uses convex-envelope uniqueness at n_U to reject non-viable bridges before tracing segments.
    """
    nL, nU = nL_r * N0, nU_r * N0
    muL = float(np.interp(nL, nuc_core["n"], nuc_core["mu"]))
    PL = float(np.interp(nL, nuc_core["n"], nuc_core["P"]))
    chiL = float(np.interp(nL, nuc_core["n"], nuc_core["chi_B"]))
    if chiL <= 0.0 or nL / (muL * chiL) > 1.0:
        return None

    branches = qm.get_branches(gV_g, H_g, Kp_k)
    check_pids = (3,) if cfl_only else (3, 2, 1)
    win_pid = None
    muU = PU = 0.0
    for pid in check_pids:
        b = branches.get(pid)
        if b is None or nU < b["nB"][0] - 1e-9 or nU > b["nB"][-1] + 1e-9:
            continue
        mu_c = float(np.interp(nU, b["nB"], b["muB"]))
        P_c = float(np.interp(nU, b["nB"], b["P"]))
        if P_c <= 0.0:
            continue
        dominated = False
        for opid, ob in branches.items():
            if opid == pid:
                continue
            if ob["muB"][0] <= mu_c <= ob["muB"][-1]:
                if float(np.interp(mu_c, ob["muB"], ob["P"])) > P_c + 1e-6:
                    dominated = True
                    break
        if not dominated:
            win_pid, muU, PU = pid, mu_c, P_c
            break
    if win_pid is None:
        return None

    b0 = branches[win_pid]
    chi0_arr = np.gradient(b0["nB"], b0["muB"], edge_order=2)
    chiU = float(np.interp(nU, b0["nB"], chi0_arr))
    if chiU <= 0.0 or nU / (muU * chiU) > 1.0:
        return None

    ok, br = poly5_bridge(muL, PL, nL, chiL, muU, PU, nU, chiU, n_pts=70)
    if not ok:
        return None

    segs = qm.exact_ground_state_segments(branches)
    if not segs:
        return None
    seg_idx = None
    for idx, s in enumerate(segs):
        if s["pid"] == win_pid and s["n_lo"] - 1e-7 <= nU <= s["n_hi"] + 1e-7:
            seg_idx = idx
            break
    if seg_idx is None:
        return None

    n_parts, mu_parts, P_parts, eps_parts, cs2_parts = [], [], [], [], []
    jumps = []
    n_top = 10.5 * N0

    for j in range(seg_idx, len(segs)):
        sj = segs[j]
        bj = sj["br"]
        chi_j = np.gradient(bj["nB"], bj["muB"], edge_order=2)
        mu_start = muU if j == seg_idx else sj["mu_lo"]
        mu_end = sj["mu_hi"]
        m_int = (bj["muB"] > mu_start + 1e-5) & (bj["muB"] < mu_end - 1e-5) & (bj["nB"] <= n_top)
        mu_seg_list = []
        if j > seg_idx:
            mu_seg_list.append(sj["mu_lo"])
        mu_seg_list.extend(bj["muB"][m_int].tolist())
        if sj["n_hi"] <= n_top:
            if mu_end > mu_start + 1e-5:
                mu_seg_list.append(mu_end)
        else:
            mu_at_top = float(np.interp(n_top, bj["nB"], bj["muB"]))
            if ((len(mu_seg_list) == 0 or mu_at_top > mu_seg_list[-1] + 1e-5)
                    and mu_at_top > mu_start + 1e-5 and mu_at_top <= mu_end):
                mu_seg_list.append(mu_at_top)
        if not mu_seg_list:
            if sj["n_hi"] >= n_top:
                break
            continue

        mu_s = np.array(mu_seg_list, dtype=np.float64)
        n_s = np.interp(mu_s, bj["muB"], bj["nB"])
        P_s = np.interp(mu_s, bj["muB"], bj["P"])
        chi_s = np.interp(mu_s, bj["muB"], chi_j)
        if np.any(chi_s <= 0.0):
            return None
        cs2_s = n_s / (mu_s * chi_s)
        if np.any(cs2_s <= 0.0) or np.any(cs2_s > 1.0):
            return None
        eps_s = mu_s * n_s - P_s

        if j > seg_idx and len(P_parts) > 0:
            P_tr = P_s[0]
            eps_minus = eps_parts[-1][-1]
            eps_plus = eps_s[0]
            if eps_plus > eps_minus + 1e-5:
                jumps.append((float(P_tr), float(eps_plus - eps_minus), float(n_parts[-1][-1] / N0), float(n_s[0] / N0)))

        n_parts.append(n_s); mu_parts.append(mu_s); P_parts.append(P_s)
        eps_parts.append(eps_s); cs2_parts.append(cs2_s)
        if sj["n_hi"] >= n_top:
            break

    if not n_parts:
        return None
    n_hi = np.concatenate(n_parts)
    if len(n_hi) < 4 or n_hi[-1] < 5.0 * N0:
        return None

    m_lo = nuc_full["n"] < nL - 1e-6
    n_eos = np.concatenate([nuc_full["n"][m_lo], br["n"], n_hi])
    eps_eos = np.concatenate([nuc_full["eps"][m_lo], br["eps"], np.concatenate(eps_parts)])
    P_eos = np.concatenate([nuc_full["P"][m_lo], br["P"], np.concatenate(P_parts)])
    mu_eos = np.concatenate([nuc_full["mu"][m_lo], br["mu"], np.concatenate(mu_parts)])
    cs2_eos = np.concatenate([nuc_full["cs2"][m_lo], br["cs2"], np.concatenate(cs2_parts)])

    if np.any(np.diff(P_eos) < -1e-7) or np.any(np.diff(eps_eos) <= 0.0) or np.any(cs2_eos > 1.0):
        return None
    gd_err = float(np.max(np.abs(P_eos + eps_eos - mu_eos * n_eos) / np.maximum(eps_eos, 1.0)))
    return {
        "n": n_eos, "eps": eps_eos, "P": P_eos, "mu": mu_eos, "cs2": cs2_eos,
        "gd_err": gd_err, "jumps": [(j[0], j[1]) for j in jumps],
        "jump_n": jumps[0][2:] if jumps else (np.nan, np.nan),
        "phase_nU": win_pid, "segs": segs,
    }


def build_eos_masuda_bf(nuc_full, nuc_core, qmodel, gV_g, H_g, Kp_k, nbar_r, Gamma):
    nbar = nbar_r * N0
    if float(np.exp(-min((nbar / N0) ** Gamma, 700.0))) > 0.02:
        return None
    qeos = qmodel.get_quark_eos_exact(gV_g, H_g, Kp_k)
    if qeos is None:
        return None
    n_top = min(9.5 * N0, float(qeos["nB"][-1]) * 0.98, float(nuc_core["n"][-1]) * 0.99)
    if n_top < 5.0 * N0:
        return None
    n_grid = np.linspace(0.5 * N0, n_top, 240)
    eH = np.interp(n_grid, nuc_core["n"], nuc_core["eps"])
    PH = np.interp(n_grid, nuc_core["n"], nuc_core["P"])
    muH = (eH + PH) / n_grid
    q_res = qmodel.quark_eos_on_n_grid(qeos, n_grid)
    if q_res is None:
        return None
    eQ, PQ, muQ = q_res
    u = nbar / n_grid
    w = np.exp(-np.minimum(u ** Gamma, 700.0))
    wp = (Gamma / nbar) * (u ** (Gamma + 1.0)) * w
    eps_I = (1.0 - w) * eH + w * eQ
    mu_I = (1.0 - w) * muH + w * muQ + wp * (eQ - eH)
    P_I = (1.0 - w) * PH + w * PQ + n_grid * wp * (eQ - eH)
    dP_dn = np.gradient(P_I, n_grid, edge_order=2)
    cs2_I = dP_dn / np.maximum(np.gradient(eps_I, n_grid, edge_order=2), 1e-12)
    bad = np.where((dP_dn <= 0.0) | (cs2_I <= 0.0) | (cs2_I > 1.0) | (P_I <= 0.0))[0]
    if len(bad) > 0:
        fb = int(bad[0])
        if n_grid[fb] < 4.5 * N0:
            return None
        n_grid, eps_I, P_I, mu_I, cs2_I = n_grid[:fb], eps_I[:fb], P_I[:fb], mu_I[:fb], cs2_I[:fb]
    m_lo = nuc_full["n"] < 0.5 * N0 - 1e-6
    n_eos = np.concatenate([nuc_full["n"][m_lo], n_grid])
    eps_eos = np.concatenate([nuc_full["eps"][m_lo], eps_I])
    P_eos = np.concatenate([nuc_full["P"][m_lo], P_I])
    mu_eos = np.concatenate([nuc_full["mu"][m_lo], mu_I])
    cs2_eos = np.concatenate([nuc_full["cs2"][m_lo], cs2_I])
    if np.any(np.diff(P_eos) <= 0.0) or np.any(np.diff(eps_eos) <= 0.0) or np.any(cs2_eos > 1.0):
        return None
    gd_err = float(np.max(np.abs(P_eos + eps_eos - mu_eos * n_eos) / np.maximum(eps_eos, 1.0)))
    return {
        "n": n_eos, "eps": eps_eos, "P": P_eos, "mu": mu_eos, "cs2": cs2_eos,
        "gd_err": gd_err, "jumps": [], "jump_n": (np.nan, np.nan), "phase_nU": 0, "segs": qeos["segs"],
    }


def build_eos_tanh_Pe(nuc_full, nuc_core, qmodel, gV_g, H_g, Kp_k, eps_bar, Gamma_e):
    eps_n0 = float(np.interp(N0, nuc_core["n"], nuc_core["eps"]))
    if (eps_bar - 2.0 * Gamma_e) < eps_n0:
        return None
    qeos = qmodel.get_quark_eos_exact(gV_g, H_g, Kp_k)
    if qeos is None:
        return None
    q_res = qmodel.quark_eos_on_n_grid(qeos, np.linspace(0.0, float(qeos["nB"][-1]) * 0.98, 200))
    if q_res is None:
        return None
    eQ_arr, PQ_arr, _ = q_res
    eps_start = float(np.interp(0.5 * N0, nuc_core["n"], nuc_core["eps"]))
    eps_top = min(1800.0, float(eQ_arr[-1]) * 0.98, float(nuc_core["eps"][-1]) * 0.99)
    if eps_top < 900.0:
        return None
    eps_grid = np.linspace(eps_start, eps_top, 240)
    PH = np.interp(eps_grid, nuc_core["eps"], nuc_core["P"])
    in_c = (eps_grid >= eps_bar - 2.0 * Gamma_e) & (eps_grid <= eps_bar + 2.0 * Gamma_e)
    if np.any(PH[in_c] <= 0.0):
        return None
    PQ = np.interp(eps_grid, eQ_arr, PQ_arr)
    fp = 0.5 * (1.0 + np.tanh(np.clip((eps_grid - eps_bar) / Gamma_e, -40.0, 40.0)))
    P_I = PH * (1.0 - fp) + PQ * fp
    cs2_I = np.gradient(P_I, eps_grid, edge_order=2)
    bad = np.where((cs2_I <= 0.0) | (cs2_I > 1.0) | (P_I <= 0.0))[0]
    if len(bad) > 0:
        fb = int(bad[0])
        if eps_grid[fb] < 800.0:
            return None
        eps_grid, P_I, cs2_I = eps_grid[:fb], P_I[:fb], cs2_I[:fb]
    integrand = 1.0 / (eps_grid + P_I)
    cum = np.zeros_like(eps_grid)
    cum[1:] = np.cumsum(0.5 * (integrand[:-1] + integrand[1:]) * np.diff(eps_grid))
    n_grid = (0.5 * N0) * np.exp(cum)
    mu_grid = (eps_grid + P_I) / n_grid
    m_lo = nuc_full["n"] < 0.5 * N0 - 1e-6
    n_eos = np.concatenate([nuc_full["n"][m_lo], n_grid])
    eps_eos = np.concatenate([nuc_full["eps"][m_lo], eps_grid])
    P_eos = np.concatenate([nuc_full["P"][m_lo], P_I])
    mu_eos = np.concatenate([nuc_full["mu"][m_lo], mu_grid])
    cs2_eos = np.concatenate([nuc_full["cs2"][m_lo], cs2_I])
    if np.any(np.diff(P_eos) <= 0.0) or np.any(np.diff(eps_eos) <= 0.0) or np.any(cs2_eos > 1.0):
        return None
    gd_err = float(np.max(np.abs(P_eos + eps_eos - mu_eos * n_eos) / np.maximum(eps_eos, 1.0)))
    return {
        "n": n_eos, "eps": eps_eos, "P": P_eos, "mu": mu_eos, "cs2": cs2_eos,
        "gd_err": gd_err, "jumps": [], "jump_n": (np.nan, np.nan), "phase_nU": 0, "segs": qeos["segs"],
    }


# ==============================================================================
# 3. 2-Zone Vectorized RK4 TOV + Hinderer Tidal Solver (with Damour-Nagar Jump)
# ==============================================================================
def solve_tov_tidal_2zone(eps_tab, P_tab, cs2_tab, P_c_arr, jumps=None, r0=1e-3, P_surf=1e-9):
    """
    Vectorized 2-zone RK4 TOV + Hinderer tidal solver incorporating the exact
    Damour-Nagar / Postnikov-Prakash-Lattimer jump dy = -4*pi*r_d^3*Delta_eps / (m + 4*pi*r_d^3*P_tr)
    across any first-order phase transition (P_tr, Delta_eps).
    """
    P_g = np.asarray(P_tab, dtype=np.float64) * MEVFM3_TO_KM2
    E_g = np.asarray(eps_tab, dtype=np.float64) * MEVFM3_TO_KM2
    C2 = np.asarray(cs2_tab, dtype=np.float64)
    if jumps:
        P_g = P_g.copy()
        for k in range(1, len(P_g)):
            if P_g[k] <= P_g[k - 1]:
                P_g[k] = P_g[k - 1] * (1.0 + 1e-10)
    logP_g = np.log(np.maximum(P_g, 1e-40))
    logE_g = np.log(np.maximum(E_g, 1e-40))
    P_c = np.asarray(P_c_arr, dtype=np.float64) * MEVFM3_TO_KM2
    P_s = P_surf * MEVFM3_TO_KM2
    P_crust_thr = 0.2 * MEVFM3_TO_KM2
    n_stars = len(P_c)
    jumps_g = [(Pt * MEVFM3_TO_KM2, de * MEVFM3_TO_KM2) for Pt, de in (jumps or [])]

    def eos_eval(P):
        lp = np.log(np.maximum(P, 1e-40))
        return np.exp(np.interp(lp, logP_g, logE_g)), np.maximum(np.interp(lp, logP_g, C2), 1e-3)

    e_c, c2_c = eos_eval(P_c)
    rv = np.full(n_stars, r0)
    mv = (4.0 / 3.0) * np.pi * (r0 ** 3) * e_c
    Pv = P_c - (2.0 * np.pi / 3.0) * (e_c + P_c) * (e_c + 3.0 * P_c) * (r0 ** 2)
    yv = 2.0 - (4.0 * np.pi / 7.0) * (r0 ** 2) * (e_c / 3.0 + 11.0 * P_c + (e_c + P_c) / c2_c)
    idx = np.arange(n_stars)
    fp = 4.0 * np.pi
    p_floor = P_s * 0.1

    def rhs(r_, m_, P_, y_):
        ev, c2v = eos_eval(P_)
        denom = np.maximum(r_ - 2.0 * m_, 1e-15)
        fp2 = fp * r_ * r_
        dm = fp2 * ev
        nump = m_ + fp2 * r_ * P_
        inv_rd = 1.0 / (r_ * denom)
        dP = -(ev + P_) * nump * inv_rd
        F = (r_ - fp2 * r_ * (ev - P_)) / denom
        Q = (fp * r_ * (5.0 * ev + 9.0 * P_ + (ev + P_) / c2v) - 6.0 / r_) / denom - 4.0 * (nump * inv_rd) ** 2
        dy = -(y_ * y_ + y_ * F) / r_ - r_ * Q
        return dm, dP, dy

    R_out = np.zeros(n_stars); M_out = np.zeros(n_stars); y_out = np.zeros(n_stars)
    for _ in range(900):
        if len(idx) == 0:
            break
        h = np.where(rv < 0.15, 0.025, np.where(Pv > P_crust_thr, 0.10, 0.025))
        hh = 0.5 * h
        k1m, k1P, k1y = rhs(rv, mv, Pv, yv)
        k2m, k2P, k2y = rhs(rv + hh, mv + hh * k1m, np.maximum(Pv + hh * k1P, p_floor), yv + hh * k1y)
        k3m, k3P, k3y = rhs(rv + hh, mv + hh * k2m, np.maximum(Pv + hh * k2P, p_floor), yv + hh * k2y)
        k4m, k4P, k4y = rhs(rv + h, mv + h * k3m, np.maximum(Pv + h * k3P, p_floor), yv + h * k3y)
        h6 = h * (1.0 / 6.0)
        mn = mv + h6 * (k1m + 2.0 * (k2m + k3m) + k4m)
        Pn = Pv + h6 * (k1P + 2.0 * (k2P + k3P) + k4P)
        yn = yv + h6 * (k1y + 2.0 * (k2y + k3y) + k4y)
        rn = rv + h

        if jumps_g:
            for Pt, de in jumps_g:
                crossed = (Pv > Pt) & (Pn <= Pt)
                if crossed.any():
                    fr = (Pv[crossed] - Pt) / np.maximum(Pv[crossed] - Pn[crossed], 1e-40)
                    rd = rv[crossed] + fr * h[crossed]
                    md = mv[crossed] + fr * (mn[crossed] - mv[crossed])
                    fp3 = fp * (rd ** 3)
                    yn[crossed] -= (fp3 * de) / np.maximum(md + fp3 * Pt, 1e-30)

        done = Pn <= P_s
        if done.any():
            di = idx[done]
            frac = np.clip((Pv[done] - P_s) / np.maximum(Pv[done] - Pn[done], 1e-40), 0.0, 1.0)
            R_out[di] = rv[done] + frac * h[done]
            M_out[di] = mv[done] + frac * (mn[done] - mv[done])
            y_out[di] = yv[done] + frac * (yn[done] - yv[done])
            keep = ~done
            idx = idx[keep]
            rv, mv, Pv, yv = rn[keep], mn[keep], Pn[keep], yn[keep]
        else:
            rv, mv, Pv, yv = rn, mn, Pn, yn

    C = M_out / np.maximum(R_out, 1e-12)
    om2C = np.maximum(1.0 - 2.0 * C, 1e-12)
    num = (8.0 / 5.0) * (C ** 5) * (om2C ** 2) * (2.0 + 2.0 * C * (y_out - 1.0) - y_out)
    den = (
        2.0 * C * (6.0 - 3.0 * y_out + 3.0 * C * (5.0 * y_out - 8.0))
        + 4.0 * (C ** 3) * (13.0 - 11.0 * y_out + C * (3.0 * y_out - 2.0) + 2.0 * (C ** 2) * (1.0 + y_out))
        + 3.0 * (om2C ** 2) * (2.0 - y_out + 2.0 * C * (y_out - 1.0)) * np.log(om2C)
    )
    k2 = np.where(R_out > 0, num / np.where(np.abs(den) > 1e-30, den, 1e-30), 0.0)
    Lambda = np.where(C > 0, (2.0 / 3.0) * k2 / (C ** 5), 0.0)
    return M_out / MSUN_KM, R_out, k2, Lambda


def _tov_exact_2domain_ref(eos_d, Pc_MeV):
    """High-resolution (h=0.005 km) exact 2-domain TOV+tidal benchmark for verifying first-order jumps."""
    P_g = eos_d["P"] * MEVFM3_TO_KM2
    E_g = eos_d["eps"] * MEVFM3_TO_KM2
    C2 = eos_d["cs2"]
    Pt_g = eos_d["jumps"][0][0] * MEVFM3_TO_KM2
    de_g = eos_d["jumps"][0][1] * MEVFM3_TO_KM2
    j_idx = int(np.where(np.abs(eos_d["P"] - eos_d["jumps"][0][0]) < 1e-4)[0][0])
    lP_lo, lE_lo, C2_lo = np.log(np.maximum(P_g[:j_idx + 1], 1e-40)), np.log(np.maximum(E_g[:j_idx + 1], 1e-40)), C2[:j_idx + 1]
    lP_hi, lE_hi, C2_hi = np.log(np.maximum(P_g[j_idx + 1:], 1e-40)), np.log(np.maximum(E_g[j_idx + 1:], 1e-40)), C2[j_idx + 1:]

    def ev_br(P, hi):
        lp = np.log(max(P, 1e-40))
        if hi:
            return float(np.exp(np.interp(lp, lP_hi, lE_hi))), max(float(np.interp(lp, lP_hi, C2_hi)), 1e-4)
        return float(np.exp(np.interp(lp, lP_lo, lE_lo))), max(float(np.interp(lp, lP_lo, C2_lo)), 1e-4)

    def rhs1(r, m, P, y, hi):
        e, c2 = ev_br(P, hi)
        den = max(r - 2.0 * m, 1e-15)
        fp2 = 4.0 * np.pi * r * r
        dm = fp2 * e
        nump = m + fp2 * r * P
        dP = -(e + P) * nump / (r * den)
        F = (r - fp2 * r * (e - P)) / den
        Q = (4.0 * np.pi * r * (5.0 * e + 9.0 * P + (e + P) / c2) - 6.0 / r) / den - 4.0 * (nump / (r * den)) ** 2
        dy = -(y * y + y * F) / r - r * Q
        return dm, dP, dy

    Pc = Pc_MeV * MEVFM3_TO_KM2
    Ps = 1e-9 * MEVFM3_TO_KM2
    in_hi = Pc > Pt_g
    r = 1e-4
    ec, c2c = ev_br(Pc, in_hi)
    m = (4.0 / 3.0) * np.pi * r ** 3 * ec
    P = Pc - (2.0 * np.pi / 3.0) * (ec + Pc) * (ec + 3.0 * Pc) * r ** 2
    y = 2.0 - (4.0 * np.pi / 7.0) * r ** 2 * (ec / 3.0 + 11.0 * Pc + (ec + Pc) / c2c)
    h = 0.005
    while P > Ps:
        k1 = rhs1(r, m, P, y, in_hi)
        k2 = rhs1(r + 0.5 * h, m + 0.5 * h * k1[0], max(P + 0.5 * h * k1[1], Ps * 0.1), y + 0.5 * h * k1[2], in_hi)
        k3 = rhs1(r + 0.5 * h, m + 0.5 * h * k2[0], max(P + 0.5 * h * k2[1], Ps * 0.1), y + 0.5 * h * k2[2], in_hi)
        k4 = rhs1(r + h, m + h * k3[0], max(P + h * k3[1], Ps * 0.1), y + h * k3[2], in_hi)
        mn = m + (h / 6.0) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        Pn = P + (h / 6.0) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        yn = y + (h / 6.0) * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
        if in_hi and Pn <= Pt_g:
            hs = ((P - Pt_g) / (P - Pn)) * h
            k1 = rhs1(r, m, P, y, True)
            k2 = rhs1(r + 0.5 * hs, m + 0.5 * hs * k1[0], P + 0.5 * hs * k1[1], y + 0.5 * hs * k1[2], True)
            k3 = rhs1(r + 0.5 * hs, m + 0.5 * hs * k2[0], P + 0.5 * hs * k2[1], y + 0.5 * hs * k2[2], True)
            k4 = rhs1(r + hs, m + hs * k3[0], P + hs * k3[1], y + hs * k3[2], True)
            r += hs
            m += (hs / 6.0) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
            P = Pt_g
            y += (hs / 6.0) * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
            y -= (4.0 * np.pi * r ** 3 * de_g) / (m + 4.0 * np.pi * r ** 3 * Pt_g)
            in_hi = False
            continue
        if Pn <= Ps:
            fr = (P - Ps) / (P - Pn)
            r += fr * h; m += fr * (mn - m); y += fr * (yn - y)
            break
        r, m, P, y = r + h, mn, Pn, yn
    C = m / r
    om2C = 1.0 - 2.0 * C
    num = (8.0 / 5.0) * (C ** 5) * (om2C ** 2) * (2.0 + 2.0 * C * (y - 1.0) - y)
    den = (2.0 * C * (6.0 - 3.0 * y + 3.0 * C * (5.0 * y - 8.0))
           + 4.0 * (C ** 3) * (13.0 - 11.0 * y + C * (3.0 * y - 2.0) + 2.0 * (C ** 2) * (1.0 + y))
           + 3.0 * (om2C ** 2) * (2.0 - y + 2.0 * C * (y - 1.0)) * np.log(om2C))
    k2 = num / den
    return m / MSUN_KM, r, k2, (2.0 / 3.0) * k2 / (C ** 5)


def _norm_cdf(x):
    return 0.5 * (1.0 + erf(x / np.sqrt(2.0)))


def log_lik_pulsar_mass(M_max, M_obs=PULSAR_J0348[0], sigma_M=PULSAR_J0348[1], M_min=1.0):
    if M_max <= M_min:
        return -np.inf
    p = _norm_cdf((M_max - M_obs) / sigma_M) - _norm_cdf((M_min - M_obs) / sigma_M)
    return float(np.log(p)) if p > 1e-300 else -np.inf


def log_lik_nicer_one(M_arr, R_arr, mu_M, sig_M, mu_R, sig_R, rho, M_min=1.0):
    M_max = float(M_arr[-1])
    lo = max(M_min, mu_M - 5.0 * sig_M, float(M_arr[0]))
    hi = min(M_max, mu_M + 5.0 * sig_M)
    if hi <= lo:
        return -np.inf
    mg = np.linspace(lo, hi, 49)
    rg = np.interp(mg, M_arr, R_arr)
    dm, dr = (mg - mu_M) / sig_M, (rg - mu_R) / sig_R
    omr2 = 1.0 - rho * rho
    quad = (dm * dm - 2.0 * rho * dm * dr + dr * dr) / (2.0 * omr2)
    qmin = float(np.min(quad))
    integ = float(np.trapezoid(np.exp(-(quad - qmin)), mg))
    if integ <= 0.0:
        return -np.inf
    return float(-np.log(2.0 * np.pi * sig_M * sig_R * np.sqrt(omr2)) - qmin + np.log(integ))


def log_lik_gw170817(M_arr, L_arr):
    M_max, M_min = float(M_arr[-1]), float(M_arr[0])
    q = GW170817_Q_GRID
    M1 = GW170817_MCHIRP * ((1.0 + q) ** 0.2) / (q ** 0.6)
    M2 = q * M1
    if np.any(M1 > M_max) or np.any(M2 < M_min):
        return -np.inf
    L1, L2 = np.interp(M1, M_arr, L_arr), np.interp(M2, M_arr, L_arr)
    Lt = (16.0 / 13.0) * ((M1 + 12.0 * M2) * (M1 ** 4) * L1 + (12.0 * M1 + M2) * (M2 ** 4) * L2) / ((M1 + M2) ** 5)
    if np.any(Lt <= 0.0):
        return -np.inf
    sig = np.where(Lt < GW170817_L0, GW170817_SIG_MINUS, GW170817_SIG_PLUS)
    lp = -0.5 * ((Lt - GW170817_L0) / sig) ** 2 - np.log(_Z_GW)
    lp_max = float(np.max(lp))
    avg = float(np.trapezoid(np.exp(lp - lp_max), q) / (q[-1] - q[0]))
    return lp_max + np.log(max(avg, 1e-300))


def pqcd_scale_averaged_weight(mu_L_MeV, P_L, n_L, Delta_rms_MeV=0.0, mu_H_GeV=2.6, n_X=15):
    mu_H_MeV = mu_H_GeV * 1000.0
    if mu_L_MeV >= mu_H_MeV:
        return 0.0
    Nf, beta0, beta1 = 3.0, 9.0, 32.0
    c1, c2, Lambda_MS = 18.0 - 11.0 * np.log(2.0), 0.535832, 0.378871

    def P_eval(mu_G, X):
        Lbar = 2.0 * X * mu_G / 3.0
        L = np.log((Lbar / Lambda_MS) ** 2)
        a_s = (4.0 * np.pi / (beta0 * L)) * (1.0 - (2.0 * beta1 / (beta0 ** 2)) * np.log(L) / L)
        mu_q = (mu_G * 1000.0) / 3.0
        P_free = Nf * (mu_q ** 4) / (12.0 * np.pi ** 2)
        corr = (
            1.0 - (2.0 / np.pi) * a_s - (Nf / (np.pi ** 2)) * (a_s ** 2) * np.log(a_s)
            - ((a_s ** 2) / (np.pi ** 2)) * (c1 + Nf * (np.log(Nf / np.pi) - c2) + 9.0 * np.log(X))
        )
        P_cfl = (1.0 / (3.0 * np.pi ** 2)) * (Delta_rms_MeV ** 2) * ((mu_G * 1000.0) ** 2)
        return (P_free * corr + P_cfl) / (HBARC ** 3)

    Xs = np.exp(np.linspace(np.log(0.5), np.log(2.0), n_X))
    ok = 0.0
    dmu = 1e-4
    for X in Xs:
        P_H = P_eval(mu_H_GeV, X)
        n_H = (P_eval(mu_H_GeV + dmu, X) - P_eval(mu_H_GeV - dmu, X)) / (2.0 * dmu * 1000.0)
        dP_min = 0.5 * (n_L / mu_L_MeV) * (mu_H_MeV ** 2 - mu_L_MeV ** 2)
        dP_max = 0.5 * (n_H / mu_H_MeV) * (mu_H_MeV ** 2 - mu_L_MeV ** 2)
        if dP_min <= (P_H - P_L) <= dP_max:
            ok += 1.0
    return ok / n_X


# ==============================================================================
# 4. Bayesian Sobol Importance Sampling Worker & Dual-Normalization Summaries
# ==============================================================================
_QM = None
_NUC_BANK = None


def build_nuclear_bank(n_bank=128, seed=2026):
    sampler = qmc.Sobol(d=3, scramble=True, seed=seed)
    u = sampler.random(n_bank)
    L_a = PRIOR_L[0] + u[:, 0] * (PRIOR_L[1] - PRIOR_L[0])
    K_a = PRIOR_KSYM[0] + u[:, 1] * (PRIOR_KSYM[1] - PRIOR_KSYM[0])
    J_a = PRIOR_J0[0] + u[:, 2] * (PRIOR_J0[1] - PRIOR_J0[0])
    n_grid = np.linspace(0.05, 1.60, 311)
    bank = []
    for i in range(n_bank):
        core = build_nuclear_metamodel(n_grid, E0=-16.0, K0=240.0, J0=float(J_a[i]),
                                       Esym0=31.7, L=float(L_a[i]), Ksym=float(K_a[i]), Jsym=200.0)
        full = attach_crust_to_nuclear(core, n_join=0.5 * N0)
        m_lo = full["n"] < 0.5 * N0 - 1e-6
        assert full["P"][m_lo][-1] < float(np.interp(0.5 * N0, core["n"], core["P"])), f"Crust stitch failed {i}"
        bank.append((float(L_a[i]), float(K_a[i]), float(J_a[i]), core, full))
    return bank


def _eval_chunk(args):
    presc, samples = args
    qm, nuc_bank = _QM, _NUC_BANK
    n_bank = len(nuc_bank)
    out = []
    for i in range(len(samples)):
        gV_g, H_g, Kp_k, u_nuc, psi1, psi2 = samples[i]
        L_v, Ks_v, J0_v, nuc_c, nuc_f = nuc_bank[min(int(u_nuc * n_bank), n_bank - 1)]
        if presc == "P1":
            eos = build_eos_poly5_ground_state(nuc_f, nuc_c, qm, gV_g, H_g, Kp_k, 1.5, 3.5, cfl_only=False)
        elif presc == "P1_CFL":
            eos = build_eos_poly5_ground_state(nuc_f, nuc_c, qm, gV_g, H_g, Kp_k, 1.5, 3.5, cfl_only=True)
        elif presc == "P2":
            eos = build_eos_poly5_ground_state(nuc_f, nuc_c, qm, gV_g, H_g, Kp_k, psi1, psi2, cfl_only=False)
        elif presc == "P3":
            eos = build_eos_masuda_bf(nuc_f, nuc_c, qm, gV_g, H_g, Kp_k, psi1, psi2)
        elif presc == "P4":
            eos = build_eos_tanh_Pe(nuc_f, nuc_c, qm, gV_g, H_g, Kp_k, psi1, psi2)
        else:
            raise ValueError(presc)

        if eos is None or float(eos["P"][-1]) < 120.0:
            continue

        jumps = eos["jumps"]
        segs = eos["segs"]
        P_max = float(eos["P"][-1])
        Pc_grid = np.geomspace(18.0, min(P_max * 0.98, 1200.0), 18)
        Ms, Rs, _, Ls = solve_tov_tidal_2zone(eos["eps"], eos["P"], eos["cs2"], Pc_grid, jumps=jumps)
        imax = int(np.argmax(Ms))
        if imax == len(Pc_grid) - 1 and P_max > 1250.0:
            Pc_grid = np.geomspace(18.0, min(P_max * 0.98, 2000.0), 22)
            Ms, Rs, _, Ls = solve_tov_tidal_2zone(eos["eps"], eos["P"], eos["cs2"], Pc_grid, jumps=jumps)
            imax = int(np.argmax(Ms))
        if imax < 4 or imax >= len(Pc_grid) - 1:
            continue

        M_st, R_st, L_st, Pc_st = Ms[:imax + 1], Rs[:imax + 1], Ls[:imax + 1], Pc_grid[:imax + 1]
        if not (np.all(np.isfinite(M_st)) and np.all(np.isfinite(R_st)) and np.all(np.isfinite(L_st))):
            continue
        if np.any(np.diff(M_st) <= 0.0):
            k_turn = int(np.where(np.diff(M_st) <= 0.0)[0][0])
            if k_turn >= 4:
                M_st, R_st, L_st, Pc_st = M_st[:k_turn + 1], R_st[:k_turn + 1], L_st[:k_turn + 1], Pc_st[:k_turn + 1]
            else:
                continue
        if len(M_st) < 5:
            continue

        M_max = float(M_st[-1])
        nc_max = float(np.interp(Pc_st[-1], eos["P"], eos["n"])) / N0
        R14 = float(np.interp(1.4, M_st, R_st)) if (M_max > 1.4 and M_st[0] < 1.4) else np.nan
        L14 = float(np.interp(1.4, M_st, L_st)) if (M_max > 1.4 and M_st[0] < 1.4) else np.nan
        R208 = float(np.interp(2.08, M_st, R_st)) if M_max >= 2.08 else np.nan

        ll_j = log_lik_pulsar_mass(M_max)
        ll_n2 = sum(log_lik_nicer_one(M_st, R_st, *x[1:]) for x in NICER_2)
        ll_n4 = ll_n2 + sum(log_lik_nicer_one(M_st, R_st, *x[1:]) for x in NICER_4[2:])
        ll_gw = log_lik_gw170817(M_st, L_st)

        m5 = qm.eval_gs_micro(segs, 5.0 * N0)
        m7 = qm.eval_gs_micro(segs, 7.0 * N0)
        n_pq = min(7.0, max(5.5, nc_max)) * N0
        mpq = qm.eval_gs_micro(segs, n_pq)

        if m5 is not None:
            ph5, Ms5, D1_5, D2_5, D3_5 = m5[0], m5[1], m5[2], m5[3], m5[4]
            Dc5 = (D1_5 + D2_5 + D3_5) / 3.0 if ph5 == 3 else np.nan
            Dspl5 = (D3_5 - 0.5 * (D1_5 + D2_5)) if ph5 == 3 else np.nan
        else:
            ph5, Ms5, Dc5, Dspl5 = 0, np.nan, np.nan, np.nan
        if m7 is not None:
            ph7 = m7[0]
            Dc7 = (m7[2] + m7[3] + m7[4]) / 3.0 if ph7 == 3 else np.nan
        else:
            ph7, Dc7 = 0, np.nan
        if mpq is not None:
            d_rms = np.sqrt((mpq[2] ** 2 + mpq[3] ** 2 + mpq[4] ** 2) / 3.0)
            w_pqcd = pqcd_scale_averaged_weight(mpq[5], mpq[6], n_pq, d_rms, n_X=15)
        else:
            w_pqcd = 0.0

        in_s = eos["n"] <= nc_max * N0
        max_cs2 = float(np.max(eos["cs2"][in_s]))
        n_peak = float(eos["n"][in_s][np.argmax(eos["cs2"][in_s])]) / N0
        tr_in_star = 1.0 if (len(jumps) > 0 and Pc_st[-1] > jumps[0][0]) else 0.0
        jn0, jn1 = eos["jump_n"]

        out.append([
            gV_g, H_g, Kp_k, L_v, Ks_v, psi1, psi2,
            M_max, R14, R208, L14, nc_max, max_cs2, n_peak,
            Dc5, Dspl5, Ms5, Dc7,
            float(eos["phase_nU"]), float(ph5), float(ph7), tr_in_star, jn0, jn1,
            ll_j, ll_n2, ll_n4, ll_gw, w_pqcd, eos["gd_err"],
        ])
    return np.array(out, dtype=np.float64) if out else np.empty((0, 30))


def weighted_quantiles(vals, weights, qs=(0.05, 0.16, 0.50, 0.84, 0.95)):
    m = np.isfinite(vals) & np.isfinite(weights) & (weights > 0)
    v, w = vals[m], weights[m]
    if len(v) == 0:
        return [np.nan] * len(qs)
    order = np.argsort(v)
    v, w = v[order], w[order]
    cdf = np.cumsum(w)
    cdf = (cdf - 0.5 * w) / cdf[-1]
    return [float(np.interp(q, cdf, v)) for q in qs]


def summarize(n_prior, data, ll_fn=None):
    """
    Compute BOTH:
      - lnZ_data = ln <L>_acc  (normalized over the accepted physical prior pi_acc)
      - f_acc    = N_acc / N_prior  (fraction of raw uniform prior box passing construction/causality filters)
      - lnZ_raw  = ln f_acc + lnZ_data  (unconditional raw-box integral, reflecting filters + prior box)
    """
    n_acc = len(data)
    if n_acc == 0:
        return {"n_prior": int(n_prior), "n_acc": 0, "f_acc": 0.0, "ess": 0.0,
                "lnZ_data": -np.inf, "se_data": np.nan, "lnZ_raw": -np.inf, "se_raw": np.nan}
    ll = (data[:, 24] + data[:, 26] + data[:, 27]) if ll_fn is None else ll_fn(data)
    ok = np.isfinite(ll)
    ll_v, d_v = ll[ok], data[ok]
    if len(ll_v) == 0:
        return {"n_prior": int(n_prior), "n_acc": n_acc, "f_acc": n_acc / n_prior, "ess": 0.0,
                "lnZ_data": -np.inf, "se_data": np.nan, "lnZ_raw": -np.inf, "se_raw": np.nan}

    ll_max = float(np.max(ll_v))
    w = np.exp(ll_v - ll_max)
    f_acc = float(n_acc / n_prior)
    # Exact normalization over ALL physically admissible EOSs (including those with L_data = 0)
    mean_acc = float(np.sum(w) / n_acc)
    mean2_acc = float(np.sum(w * w) / n_acc)
    lnZ_data = ll_max + float(np.log(max(mean_acc, 1e-300)))
    se_data = float(np.sqrt(max(mean2_acc - mean_acc ** 2, 0.0) / n_acc) / max(mean_acc, 1e-300))

    mean_raw = float(np.sum(w) / n_prior)
    mean2_raw = float(np.sum(w * w) / n_prior)
    lnZ_raw = ll_max + float(np.log(max(mean_raw, 1e-300)))
    se_raw = float(np.sqrt(max(mean2_raw - mean_raw ** 2, 0.0) / n_prior) / max(mean_raw, 1e-300))

    # +pQCD accepted-prior evidence
    w_pq = w * d_v[:, 28]
    mean_acc_pq = float(np.sum(w_pq) / n_acc)
    lnZ_data_pq = (ll_max + float(np.log(mean_acc_pq))) if mean_acc_pq > 0.0 else -np.inf

    wn = w / np.sum(w)
    ess = float(1.0 / np.sum(wn * wn))

    def qd(c):
        q05, q16, q50, q84, q95 = weighted_quantiles(d_v[:, c], wn)
        return {"q05": q05, "q16": q16, "q50": q50, "q84": q84, "q95": q95}

    def wc(a, b):
        ma, mb = np.sum(wn * a), np.sum(wn * b)
        sa, sb = np.sqrt(np.sum(wn * (a - ma) ** 2)), np.sqrt(np.sum(wn * (b - mb) ** 2))
        return 0.0 if (sa < 1e-12 or sb < 1e-12) else float(np.sum(wn * (a - ma) * (b - mb)) / (sa * sb))

    return {
        "n_prior": int(n_prior), "n_acc": int(n_acc), "f_acc": f_acc, "ln_f_acc": float(np.log(f_acc)),
        "ess": ess, "lnZ_data": lnZ_data, "se_data": se_data, "lnZ_raw": lnZ_raw, "se_raw": se_raw,
        "lnZ_data_pq": lnZ_data_pq,
        "gV": qd(0), "H": qd(1), "Kp": qd(2), "L": qd(3), "Ksym": qd(4), "psi1": qd(5), "psi2": qd(6),
        "Mmax": qd(7), "R14": qd(8), "R208": qd(9), "L14": qd(10), "nc_max": qd(11),
        "max_cs2": qd(12), "n_peak": qd(13), "D_cfl_5": qd(14), "D_spl_5": qd(15), "Ms_5": qd(16), "D_cfl_7": qd(17),
        "f_2sc_nU": float(np.sum(wn[d_v[:, 18] == 2])), "f_cfl_nU": float(np.sum(wn[d_v[:, 18] == 3])),
        "f_cfl_5": float(np.sum(wn[d_v[:, 19] == 3])), "f_cfl_7": float(np.sum(wn[d_v[:, 20] == 3])),
        "f_tr_star": float(np.sum(wn[d_v[:, 21] > 0.5])),
        "n_tr_lo": qd(22), "n_tr_hi": qd(23),
        "pqcd_avg": float(np.sum(wn * d_v[:, 28])), "max_gd_err": float(np.max(d_v[:, 29])),
        "r_gV_H": wc(d_v[:, 0], d_v[:, 1]), "r_gV_Kp": wc(d_v[:, 0], d_v[:, 2]), "r_H_Kp": wc(d_v[:, 1], d_v[:, 2]),
    }


def make_sobol_samples(presc, kp_mode, n_prior, seed):
    sampler = qmc.Sobol(d=6, scramble=True, seed=seed)
    u = sampler.random_base2(int(np.ceil(np.log2(n_prior))))[:n_prior]
    samples = np.zeros((n_prior, 6), dtype=np.float64)
    samples[:, 0] = PRIOR_GV[0] + u[:, 0] * (PRIOR_GV[1] - PRIOR_GV[0])
    samples[:, 1] = PRIOR_H[0] + u[:, 1] * (PRIOR_H[1] - PRIOR_H[0])
    samples[:, 2] = 0.0 if kp_mode == "Kp0" else (1.0 if kp_mode == "Kp1" else PRIOR_KP[0] + u[:, 2] * (PRIOR_KP[1] - PRIOR_KP[0]))
    samples[:, 3] = u[:, 3]
    if presc in ("P1", "P1_CFL"):
        samples[:, 4] = 1.5; samples[:, 5] = 3.5
    elif presc == "P2":
        samples[:, 4] = PRIOR_P2_NL[0] + u[:, 4] * (PRIOR_P2_NL[1] - PRIOR_P2_NL[0])
        samples[:, 5] = PRIOR_P2_NU[0] + u[:, 5] * (PRIOR_P2_NU[1] - PRIOR_P2_NU[0])
    elif presc == "P3":
        samples[:, 4] = PRIOR_P3_NBAR[0] + u[:, 4] * (PRIOR_P3_NBAR[1] - PRIOR_P3_NBAR[0])
        samples[:, 5] = PRIOR_P3_GAMMA[0] + u[:, 5] * (PRIOR_P3_GAMMA[1] - PRIOR_P3_GAMMA[0])
    elif presc == "P4":
        samples[:, 4] = PRIOR_P4_EBAR[0] + u[:, 4] * (PRIOR_P4_EBAR[1] - PRIOR_P4_EBAR[0])
        samples[:, 5] = PRIOR_P4_GE[0] + u[:, 5] * (PRIOR_P4_GE[1] - PRIOR_P4_GE[0])
    return samples


# ==============================================================================
# 5. Main Verification Suite
# ==============================================================================
def main():
    t0_all = time.perf_counter()
    n_workers = min(10, os.cpu_count() or 4)
    print("=" * 96)
    print(f"PC-003732 REVISED VERIFICATION SUITE (workers={n_workers})")
    print("=" * 96)

    # --- CHECK 1: 72x72 Nambu-Gorkov Block Reduction ---
    p_chk = np.array([150.0, 420.0, 610.0])
    test_pars = (80.0, 95.0, 340.0, 110.0, 125.0, 145.0, 460.0, -7.3, -18.5, -42.1)
    om_blk = omega_single_and_grads(*test_pars, T=0.0, p_arr=p_chk, w_arr=np.ones(3))[0]
    om_72 = 0.0
    for pk in p_chk:
        H72 = build_full_72x72(pk, *test_pars)
        assert np.allclose(H72, H72.conj().T, atol=1e-13)
        om_72 -= 0.25 * float(np.sum(np.abs(np.linalg.eigvalsh(H72))))
    diff_72 = abs(om_blk - om_72)
    print(f"[PASS] 72x72 Nambu-Gorkov block reduction diff = {diff_72:.2e}")
    assert diff_72 < 1e-10

    # --- CHECK 2: HK Vacuum Calibration & Vacuum Stability ---
    print(f"[PASS] HK Vacuum: M_u,d={VAC['Mu']:.2f} MeV, M_s={VAC['Ms']:.2f} MeV, "
          f"B_NJL={VAC['B_njl']:.2f} MeV/fm^3 = ({(VAC['B_njl']*HBARC**3)**0.25:.2f} MeV)^4")
    assert abs(VAC["Mu"] - 335.51) < 0.1 and abs(VAC["Ms"] - 528.07) < 0.1 and abs(VAC["B_njl"] - 295.48) < 1.0
    for Kp_v in (0.0, 1.0, 2.0):
        sv = solve_cfl_5d(0.0, 1.85, Kp_v, x5_0=np.array([-0.04, -0.06, -0.03, -0.03, 0.0]))
        assert not (sv["success"] and sv["P0"] > 1e-3), f"Vacuum diquark instability at Kp/K={Kp_v}!"
    print("[PASS] Vacuum diquark stability (d_i=0 at mu=0) verified up to H/G=1.85, K'/K=2.0")

    # --- CHECK 3: Hellmann-Feynman Analytical Gradients ---
    Om0, dM, dD, dmuq, dmu3, dmu8, dmuQ = omega_single_and_grads(*test_pars, T=0.2, p_arr=P48, w_arr=W48)
    ana = np.concatenate([dM, dD, [dmuq, dmu3, dmu8, dmuQ]])
    fd = np.zeros(10)
    h_fd = 2e-3
    for k in range(10):
        ap, am = list(test_pars), list(test_pars)
        ap[k] += h_fd; am[k] -= h_fd
        fd[k] = (omega_single_and_grads(*ap, T=0.2, p_arr=P48, w_arr=W48)[0]
                 - omega_single_and_grads(*am, T=0.2, p_arr=P48, w_arr=W48)[0]) / (2.0 * h_fd)
    hf_err = float(np.max(np.abs(ana - fd) / np.maximum(1e6, np.abs(fd))))
    print(f"[PASS] Hellmann-Feynman gradients vs central FD (h={h_fd}) max rel err = {hf_err:.2e}")
    assert hf_err < 1e-7

    # --- CHECK 4: Exact g_V Decoupling Theorem with K' = K > 0 vs Direct Unreduced 10D Solve ---
    s9 = solve_cfl_5d(460.0, 1.5, 1.0, T=0.2)
    nq_m3 = s9["nq"] * (HBARC ** 3)
    muq_map = 460.0 + 2.0 * (1.0 * G_COUP) * nq_m3
    P_map = s9["P0"] + (1.0 * G_COUP) * (nq_m3 ** 2) / (HBARC ** 3)
    eps_map = 3.0 * muq_map * s9["nB"] - P_map
    s10 = solve_njl_direct_10d(muq_map, 1.0, 1.5, 1.0, x0_9=s9["x9"], nq0=nq_m3 / (LAMBDA ** 3), T=0.2)
    print(f"[PASS] g_V decoupling (gV=G, H=1.5G, K'=K) vs direct 10D solve: "
          f"|dP|={abs(P_map-s10['P']):.2e}, |deps|={abs(eps_map-s10['eps']):.2e}, |dnB|={abs(s9['nB']-s10['nB']):.2e}")
    assert abs(P_map - s10["P"]) < 1e-7 and abs(eps_map - s10["eps"]) < 1e-7 and s10["max_res"] < 1e-10

    # --- CHECK 5: Analytic 2SC vs Full 72x72 GL192 ---
    sol2 = root(lambda y: eval_2sc_exact(y, 400.0, 1.3, 1.0)[0],
                np.array([-0.008, -0.008, -0.055, -0.03, -0.02, -0.14]), method="hybr", tol=1e-11)
    _, info2 = eval_2sc_exact(sol2.x, 400.0, 1.3, 1.0)
    y = sol2.x
    _, info2_full = eval_njl_point(np.array([y[0], y[1], y[2], 0.0, 0.0, y[3], 0.0, y[4], y[5]]),
                                   400.0, 1.3, 1.0, T=0.1, p_arr=P192, w_arr=W192)
    diff_2sc = abs(info2["P0"] - info2_full["P0"])
    print(f"[PASS] Analytic T=0 2SC vs 72x72 GL192: P0={info2['P0']:.4f} vs {info2_full['P0']:.4f} (diff={diff_2sc:.2e})")
    assert diff_2sc < 0.02

    # --- CHECK 6: Build Refined 3-Phase HK-NJL Table From Scratch (18 x 5 = 90 pts, dual-seed 2SC) ---
    t_tab = time.perf_counter()
    H_grid = np.array([0.60, 0.75, 0.90, 1.05, 1.13, 1.20, 1.26, 1.32, 1.38, 1.44, 1.48, 1.52, 1.56, 1.60, 1.66, 1.72, 1.78, 1.85])
    Kp_grid = np.array([0.0, 0.5, 1.0, 1.5, 2.0])
    mu_grid = np.concatenate([
        np.arange(200.0, 240.0, 15.0),
        np.arange(240.0, 405.0, 6.0),
        np.arange(410.0, 565.0, 12.0),
    ])
    nq_table = _trace_nq(mu_grid)
    jobs = [(float(h), float(kp), mu_grid) for h in H_grid for kp in Kp_grid]
    with Pool(n_workers) as pool:
        res_tab = pool.map(_solve_table_point, jobs, chunksize=1)
    cfl_tab = np.zeros((len(H_grid), len(Kp_grid), len(mu_grid), 10))
    sc2_tab = np.zeros((len(H_grid), len(Kp_grid), len(mu_grid), 10))
    for idx, (ca, sa) in enumerate(res_tab):
        cfl_tab[idx // len(Kp_grid), idx % len(Kp_grid)] = ca
        sc2_tab[idx // len(Kp_grid), idx % len(Kp_grid)] = sa
    qm = NJLQuarkModel(H_grid, Kp_grid, mu_grid, nq_table, cfl_tab, sc2_tab)
    print(f"[PASS] Built refined 3-phase HK-NJL table ({len(H_grid)}x{len(Kp_grid)}={len(jobs)} pts, 0.05 n0 mesh) in {time.perf_counter()-t_tab:.1f} s")

    # --- CHECK 7: Off-Grid Table Accuracy in BOTH CFL and 2SC Phases ---
    cfl_errs = []
    for gV_t, H_t, Kp_t, muB_t in [(0.83, 1.47, 0.35, 1650.0), (1.12, 1.53, 1.25, 1750.0), (0.95, 1.34, 1.75, 1700.0)]:
        br = qm.get_cfl_branch(gV_t, H_t, Kp_t)
        P_tab = float(np.interp(muB_t, br["muB"], br["P"]))
        n_tab = float(np.interp(muB_t, br["muB"], br["nB"]))
        s10 = solve_njl_direct_10d(muB_t / 3.0, gV_t, H_t, Kp_t, T=0.2)
        assert s10["max_res"] < 1e-10 and min(abs(d) for d in s10["Delta"]) > 10.0
        cfl_errs.append((abs(P_tab / s10["P"] - 1.0) * 100.0, abs(n_tab / s10["nB"] - 1.0) * 100.0))
    sc2_errs = []
    for gV_t, H_t, Kp_t, xi_t in [(0.61, 1.28, 1.00, 3.5), (0.55, 1.22, 1.30, 3.5), (0.65, 1.15, 1.60, 4.0)]:
        br2 = qm.get_2sc_branch(gV_t, H_t, Kp_t)
        muB_tab = float(np.interp(xi_t * N0, br2["nB"], br2["muB"]))
        P_tab = float(np.interp(xi_t * N0, br2["nB"], br2["P"]))
        s7 = solve_2sc_direct_7d(muB_tab / 3.0, gV_t, H_t, Kp_t, xi_t * N0)
        assert s7["max_res"] < 1e-10 and s7["D3"] > 10.0
        sc2_errs.append((abs(P_tab / s7["P"] - 1.0) * 100.0, abs((xi_t * N0) / s7["nB"] - 1.0) * 100.0))
    print(f"[PASS] Off-grid table accuracy: CFL max |dP/P|={max(e[0] for e in cfl_errs):.3f}%, |dn/n|={max(e[1] for e in cfl_errs):.3f}% | "
          f"2SC max |dP/P|={max(e[0] for e in sc2_errs):.3f}%, |dn/n|={max(e[1] for e in sc2_errs):.3f}%")
    assert max(e[0] for e in cfl_errs) < 0.3 and max(e[0] for e in sc2_errs) < 0.3

    # --- CHECK 8: Exact 2-Domain TOV + Damour-Nagar Tidal Jump Benchmark on 2SC->CFL P1_Kp1 EOS ---
    nuc_ref_c = build_nuclear_metamodel(np.linspace(0.05, 1.60, 311), L=44.0, Ksym=-125.0, J0=50.0)
    nuc_ref_f = attach_crust_to_nuclear(nuc_ref_c, n_join=0.5 * N0)
    eos_tr = build_eos_poly5_ground_state(nuc_ref_f, nuc_ref_c, qm, 0.61, 1.28, 1.0, 1.5, 3.5)
    assert eos_tr is not None and eos_tr["phase_nU"] == 2 and len(eos_tr["jumps"]) == 1
    Pt_ref, de_ref = eos_tr["jumps"][0]
    Pc_chk = np.array([80.0, 320.0])  # below and above 2SC->CFL transition (P_tr ~ 210 MeV/fm^3)
    Mv, Rv, _, Lv = solve_tov_tidal_2zone(eos_tr["eps"], eos_tr["P"], eos_tr["cs2"], Pc_chk, jumps=eos_tr["jumps"])
    Mr, Rr, _, Lr = _tov_exact_2domain_ref(eos_tr, 320.0)
    err_M_tr = abs(Mv[1] - Mr)
    err_L_tr = abs(Lv[1] / Lr - 1.0) * 100.0
    print(f"[PASS] 2SC->CFL 2-domain TOV+tidal jump benchmark (gV=0.61, H=1.28, K'=K, P_tr={Pt_ref:.1f}, d_eps={de_ref:.1f} MeV/fm^3):")
    print(f"       Pc=320 MeV/fm^3 (CFL core): M={Mv[1]:.5f} (ref {Mr:.5f}), R={Rv[1]:.4f} (ref {Rr:.4f}), Lam={Lv[1]:.2f} (ref {Lr:.2f}, err={err_L_tr:.2f}%)")
    assert err_M_tr < 5e-3 and err_L_tr < 3.0

    # --- CHECK 9: Published Literature Benchmarks ---
    print("\n--- Published Literature Benchmarks ---")
    qhc18_max_Perr = 0.0
    for gV_g, H_g, a_c, d0_c, d1_c, d2_c in [
        (0.7, 1.4, 116.0, 54.31, -2.020, 12.06),
        (0.8, 1.5, 102.0, 55.85, 0.6177, 13.15),
        (1.0, 1.6, 87.28, 54.58, 3.640, 15.03),
    ]:
        br = qm.get_cfl_branch(gV_g, H_g, 0.0)
        for xi in (5.0, 7.0, 9.0):
            P_pub = -d0_c + d1_c * xi + d2_c * xi ** 2
            P_our = float(np.interp(xi * N0, br["nB"], br["P"]))
            qhc18_max_Perr = max(qhc18_max_Perr, abs(P_our / P_pub - 1.0) * 100.0)
    print(f"[PASS] QHC18 Table IV (1707.04966, K'=0, xi=5,7,9): max |dP/P| = {qhc18_max_Perr:.2f}%")
    assert qhc18_max_Perr < 1.5

    br_k0 = qm.get_cfl_branch(1.0, 1.5, 0.0)
    br_k1 = qm.get_cfl_branch(1.0, 1.5, 1.0)
    e0 = (br_k0["muB"] * br_k0["nB"] - br_k0["P"]) / 1000.0
    e1 = (br_k1["muB"] * br_k1["nB"] - br_k1["P"]) / 1000.0
    P10_k0, P10_k1 = float(np.interp(1.0, e0, br_k0["P"] / 1000.0)), float(np.interp(1.0, e1, br_k1["P"] / 1000.0))
    P14_k0, P14_k1 = float(np.interp(1.4, e0, br_k0["P"] / 1000.0)), float(np.interp(1.4, e1, br_k1["P"] / 1000.0))
    print(f"[PASS] Kojo et al. (1412.1108) Figs. 6-7 (H=1.5G): eps=1.0->P={P10_k0:.4f}(K'=0) vs {P10_k1:.4f}(K'=K); "
          f"eps=1.4->P={P14_k0:.4f} vs {P14_k1:.4f} GeV/fm^3 (dP={P14_k1-P14_k0:+.4f})")
    assert abs(P14_k0 - 0.606) < 0.015 and abs((P14_k1 - P14_k0) - 0.025) < 0.005

    cheft_c = build_nuclear_metamodel(np.linspace(0.05, 0.50, 200), E0=-16.0, K0=240.0, J0=-180.0,
                                      Esym0=31.7, L=56.0, Ksym=-80.0, Jsym=200.0)
    assert cheft_c["max_charge_err"] < 1e-11 and cheft_c["max_beta_err"] < 1e-11
    cheft_f = attach_crust_to_nuclear(cheft_c, n_join=0.5 * N0)
    for lbl, gV_g, H_g, Mp, R14p, R208p in [
        ("A_chi", 1.0, 1.50, 2.19, 12.4, 12.0),
        ("B_chi", 1.1, 1.52, 2.25, 12.4, 12.2),
        ("C_chi", 1.2, 1.54, 2.31, 12.4, 12.4),
        ("D_chi", 1.3, 1.56, 2.37, 12.3, 12.5),
    ]:
        eos = build_eos_poly5_ground_state(cheft_f, cheft_c, qm, gV_g, H_g, 0.0, 1.5, 3.5)
        assert eos is not None and eos["phase_nU"] == 3 and eos["gd_err"] < 1e-12
        Pc = np.geomspace(18.0, min(eos["P"][-1] * 0.98, 1100.0), 26)
        Ms, Rs, _, _ = solve_tov_tidal_2zone(eos["eps"], eos["P"], eos["cs2"], Pc)
        im = int(np.argmax(Ms))
        R14 = float(np.interp(1.4, Ms[:im + 1], Rs[:im + 1]))
        R208 = float(np.interp(2.08, Ms[:im + 1], Rs[:im + 1]))
        print(f"  QHC21 {lbl} ({gV_g:.1f},{H_g:.2f}): Mmax={Ms[im]:.3f} (pub {Mp:.2f}), "
              f"R14={R14:.2f} (pub {R14p:.1f}), R208={R208:.2f} (pub {R208p:.1f}), @3.5n0=CFL, gd_err={eos['gd_err']:.1e}")
        assert abs(Ms[im] - Mp) < 0.025 and abs(R14 - R14p) < 0.25 and abs(R208 - R208p) < 0.25
    print("[PASS] QHC21 Table I benchmark (all 4 sets A_chi..D_chi on true ground state) verified!")

    # --- CHECK 10: K' Sensitivity Jacobians (CFL AND 2SC), Global Absorption Residual, & 2SC->CFL Shift ---
    print("\n--- K' Sensitivity Jacobians (CFL & 2SC) & Absorption-Residual Analysis ---")
    gV0, H0, Kp0 = 1.10, 1.55, 0.60
    dg, dH, dK = 0.02, 0.02, 0.15
    for xi in (3.8, 5.0, 7.0):
        def _pt(g, h, k):
            br = qm.get_cfl_branch(g, h, k)
            nt = xi * N0
            mu = float(np.interp(nt, br["nB"], br["muB"]))
            P = float(np.interp(nt, br["nB"], br["P"]))
            chi = float(np.interp(nt, br["nB"], np.gradient(br["nB"], br["muB"], edge_order=2)))
            Ms = float(np.interp(nt, br["nB"], br["Ms"]))
            Sp = float(np.interp(nt, br["nB"], br["D3"] - 0.5 * (br["D1"] + br["D2"])))
            return mu, P, nt / (mu * chi), Ms, Sp
        gp, gm = _pt(gV0 + dg, H0, Kp0), _pt(gV0 - dg, H0, Kp0)
        hp, hm = _pt(gV0, H0 + dH, Kp0), _pt(gV0, H0 - dH, Kp0)
        kp, km = _pt(gV0, H0, Kp0 + dK), _pt(gV0, H0, Kp0 - dK)
        d_dg = (np.array(gp) - np.array(gm)) / (2 * dg)
        d_dH = (np.array(hp) - np.array(hm)) / (2 * dH)
        d_dK = (np.array(kp) - np.array(km)) / (2 * dK)
        comp = np.linalg.solve(np.array([[d_dg[0], d_dH[0]], [d_dg[1], d_dH[1]]]), -np.array([d_dK[0], d_dK[1]]))
        res_cs2 = d_dK[2] + comp[0] * d_dg[2] + comp[1] * d_dH[2]
        res_Ms = d_dK[3] + comp[0] * d_dg[3] + comp[1] * d_dH[3]
        res_Sp = d_dK[4] + comp[0] * d_dg[4] + comp[1] * d_dH[4]
        print(f"  CFL nB={xi:.1f}n0: (dgV, dH)/d(K'/K)|_(mu,P) = ({comp[0]:+.4f}, {comp[1]:+.4f}) | "
              f"residuals: d(cs2)={res_cs2:+.4f}, d(Ms)={res_Ms:+.1f} MeV, d(D_ud-D_ds)={res_Sp:+.1f} MeV")
        assert comp[0] < 0 and comp[1] < 0 and res_Ms > 10.0 and res_Sp > 5.0

    # 2SC local sensitivity Jacobian at nB = 3.0, 3.5, 4.0 n0 around (gV=0.65, H=1.28, K'=1.0K)
    gV2, H2, Kp2 = 0.65, 1.28, 1.00
    for xi in (3.0, 3.5, 4.0):
        def _pt2(g, h, k):
            br = qm.get_2sc_branch(g, h, k)
            nt = xi * N0
            mu = float(np.interp(nt, br["nB"], br["muB"]))
            P = float(np.interp(nt, br["nB"], br["P"]))
            chi = float(np.interp(nt, br["nB"], np.gradient(br["nB"], br["muB"], edge_order=2)))
            Ms = float(np.interp(nt, br["nB"], br["Ms"]))
            D3 = float(np.interp(nt, br["nB"], br["D3"]))
            return mu, P, nt / (mu * chi), Ms, D3
        gp, gm = _pt2(gV2 + dg, H2, Kp2), _pt2(gV2 - dg, H2, Kp2)
        hp, hm = _pt2(gV2, H2 + dH, Kp2), _pt2(gV2, H2 - dH, Kp2)
        kp, km = _pt2(gV2, H2, Kp2 + dK), _pt2(gV2, H2, Kp2 - dK)
        d_dg = (np.array(gp) - np.array(gm)) / (2 * dg)
        d_dH = (np.array(hp) - np.array(hm)) / (2 * dH)
        d_dK = (np.array(kp) - np.array(km)) / (2 * dK)
        comp = np.linalg.solve(np.array([[d_dg[0], d_dH[0]], [d_dg[1], d_dH[1]]]), -np.array([d_dK[0], d_dK[1]]))
        res_cs2 = d_dK[2] + comp[0] * d_dg[2] + comp[1] * d_dH[2]
        res_Ms = d_dK[3] + comp[0] * d_dg[3] + comp[1] * d_dH[3]
        print(f"  2SC nB={xi:.1f}n0: (dgV, dH)/d(K'/K)|_(mu,P) = ({comp[0]:+.4f}, {comp[1]:+.4f}) | "
              f"residuals: d(cs2)={res_cs2:+.4f}, d(Ms)={res_Ms:+.1f} MeV (Ms={_pt2(gV2,H2,Kp2)[3]:.1f} MeV)")
        assert comp[1] < -0.08 and res_Ms > 9.0

    xis_fit = np.linspace(4.0, 8.0, 17)
    for Kp_t in (1.0, 2.0):
        ref_br = qm.get_cfl_branch(1.10, 1.50, Kp_t)
        mu_r = np.interp(xis_fit * N0, ref_br["nB"], ref_br["muB"])
        P_r = np.interp(xis_fit * N0, ref_br["nB"], ref_br["P"])
        c2_r = (xis_fit * N0) / (mu_r * np.interp(xis_fit * N0, ref_br["nB"], np.gradient(ref_br["nB"], ref_br["muB"], edge_order=2)))
        Ms_r = float(np.interp(5.0 * N0, ref_br["nB"], ref_br["Ms"]))
        Sp_r = float(np.interp(5.0 * N0, ref_br["nB"], ref_br["D3"] - 0.5 * (ref_br["D1"] + ref_br["D2"])))
        Dc_r = float(np.interp(5.0 * N0, ref_br["nB"], (ref_br["D1"] + ref_br["D2"] + ref_br["D3"]) / 3.0))

        def _loss(x):
            if not (0.1 < x[0] < 1.75 and 0.8 < x[1] < 1.84):
                return 1e9
            br = qm.get_cfl_branch(x[0], x[1], 0.0)
            if br is None or br["nB"][0] > 4.0 * N0 or br["nB"][-1] < 8.0 * N0:
                return 1e9
            return float(np.mean(((np.interp(xis_fit * N0, br["nB"], br["P"]) - P_r) / P_r) ** 2
                                 + ((np.interp(xis_fit * N0, br["nB"], br["muB"]) - mu_r) / mu_r) ** 2))

        opt = minimize(_loss, [1.10 + 0.03 * Kp_t, 1.50 + 0.05 * Kp_t], method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-11})
        gVb, Hb = float(opt.x[0]), float(opt.x[1])
        br = qm.get_cfl_branch(gVb, Hb, 0.0)
        P_b = np.interp(xis_fit * N0, br["nB"], br["P"])
        mu_b = np.interp(xis_fit * N0, br["nB"], br["muB"])
        c2_b = (xis_fit * N0) / (mu_b * np.interp(xis_fit * N0, br["nB"], np.gradient(br["nB"], br["muB"], edge_order=2)))
        Ms_b = float(np.interp(5.0 * N0, br["nB"], br["Ms"]))
        Sp_b = float(np.interp(5.0 * N0, br["nB"], br["D3"] - 0.5 * (br["D1"] + br["D2"])))
        Dc_b = float(np.interp(5.0 * N0, br["nB"], (br["D1"] + br["D2"] + br["D3"]) / 3.0))
        print(f"  Global [4,8]n0 fit (1.10,1.50,K'={Kp_t:.0f}K) <-> K'=0 ({gVb:.4f},{Hb:.4f}): "
              f"shift=(dgV={1.10-gVb:+.4f}, dH={1.50-Hb:+.4f}) | "
              f"tilt dP/P: 4n0={(P_b[0]/P_r[0]-1)*100:+.2f}% to 8n0={(P_b[-1]/P_r[-1]-1)*100:+.2f}%, max|dcs2|={np.max(np.abs(c2_b-c2_r)):.4f} | "
              f"@5n0: dMs={Ms_r-Ms_b:+.1f}, d(Dud-Dds)={Sp_r-Sp_b:+.1f}, dDcfl={Dc_r-Dc_b:+.1f} MeV")

    print("  2SC->CFL transition density n_CFL^tr (gV=1.1G, H=1.52G):")
    n_tr_vals = []
    for Kp_t in (0.0, 0.5, 1.0, 1.5, 2.0):
        segs_t = qm.exact_ground_state_segments(qm.get_branches(1.1, 1.52, Kp_t), n_scan=400)
        s_2sc = next(s for s in segs_t if s["pid"] == 2)
        s_cfl = next(s for s in segs_t if s["pid"] == 3)
        n_lo, n_hi = s_2sc["n_hi"] / N0, s_cfl["n_lo"] / N0
        n_tr_vals.append(n_hi)
        print(f"    K'/K={Kp_t:.1f}: mu_B={s_cfl['mu_lo']:.1f} MeV, nB jumps {n_lo:.2f} -> {n_hi:.2f} n0")
    assert n_tr_vals[0] < 3.50 and n_tr_vals[2] > 3.65 and n_tr_vals[4] > 4.05

    # --- CHECK 11: Likelihood Normalization Check ---
    xs = np.linspace(0.0, 4000.0, 40001)
    sig = np.where(xs < GW170817_L0, GW170817_SIG_MINUS, GW170817_SIG_PLUS)
    gw_norm = float(np.trapezoid(np.exp(-0.5 * ((xs - GW170817_L0) / sig) ** 2) / _Z_GW, xs))
    M_flat = np.linspace(0.5, 3.5, 200)
    R_vals = np.linspace(6.0, 19.0, 261)
    n_int = float(np.trapezoid([np.exp(log_lik_nicer_one(M_flat, np.full_like(M_flat, rv), *NICER_4[0][1:], M_min=0.5))
                                for rv in R_vals], R_vals))
    print(f"\n[PASS] Likelihood normalizations: GW170817 int={gw_norm:.8f}, NICER J0740 marginal int={n_int:.6f}")
    assert abs(gw_norm - 1.0) < 1e-6 and abs(n_int - 1.0) < 1e-3

    # --- CHECK 12: Full Multi-Messenger Bayesian Inference Across P1, P2, P3, P4 (+ P1_CFL Diagnostic) ---
    print("\n--- Full Multi-Messenger Bayesian Inference (Exact 3-Phase Ground State; J0348 + 4 NICER + GW170817) ---")
    global _QM, _NUC_BANK
    _QM = qm
    _NUC_BANK = build_nuclear_bank(n_bank=128, seed=2026)

    plan = [
        ("P1",     "Kp0",    32768, 101),
        ("P1",     "Kp1",    32768, 102),
        ("P1",     "KpFree", 32768, 103),
        ("P1_CFL", "Kp0",    16384, 111),
        ("P1_CFL", "Kp1",   131072, 112),
        ("P1_CFL", "KpFree", 32768, 113),
        ("P2",     "Kp0",    16384, 201),
        ("P2",     "Kp1",    16384, 202),
        ("P2",     "KpFree", 32768, 203),
        ("P3",     "Kp0",     4096, 301),
        ("P3",     "Kp1",     4096, 302),
        ("P3",     "KpFree",  4096, 303),
        ("P4",     "Kp0",     2048, 401),
        ("P4",     "Kp1",     2048, 402),
        ("P4",     "KpFree",  4096, 403),
    ]

    summaries = {}
    raw_data = {}
    with Pool(n_workers) as pool:
        for presc, kp_mode, n_p, seed in plan:
            tag = f"{presc}_{kp_mode}"
            t1 = time.perf_counter()
            samples = make_sobol_samples(presc, kp_mode, n_p, seed)
            chunks = [(presc, c) for c in np.array_split(samples, n_workers * 4) if len(c) > 0]
            parts = pool.map(_eval_chunk, chunks)
            nonempty = [p for p in parts if len(p) > 0]
            arr = np.vstack(nonempty) if nonempty else np.empty((0, 30))
            dt = time.perf_counter() - t1
            raw_data[tag] = (n_p, samples, arr)
            s = summarize(n_p, arr)
            summaries[tag] = s
            assert s["max_gd_err"] < 1e-11, f"Gibbs-Duhem error too large in {tag}: {s['max_gd_err']}"
            g, h, k = s["gV"], s["H"], s["Kp"]
            print(
                f"[{tag:13s}] {dt:4.1f}s | acc={s['n_acc']:4d}({s['f_acc']*100:4.1f}%) ESS={s['ess']:4.0f} | "
                f"lnZ_data={s['lnZ_data']:+7.3f}+/-{s['se_data']:.3f} lnZ_raw={s['lnZ_raw']:+7.3f} | "
                f"gV={g['q50']:.3f}[{g['q16']:.3f},{g['q84']:.3f}] H={h['q50']:.3f}[{h['q16']:.3f},{h['q84']:.3f}] "
                f"Kp={k['q50']:.2f} r(gV,H)={s['r_gV_H']:+.2f} r(H,Kp)={s['r_H_Kp']:+.2f}",
                flush=True,
            )

    print("\n--- 90% Credible Intervals, Phase Diagnostics, & Observables ---")
    for presc, kp_mode, _, _ in plan:
        tag = f"{presc}_{kp_mode}"
        s = summaries[tag]
        g, h, k = s["gV"], s["H"], s["Kp"]
        tr_str = (f"tr={s['n_tr_lo']['q50']:.2f}->{s['n_tr_hi']['q50']:.2f}n0"
                  if np.isfinite(s["n_tr_lo"]["q50"]) else "tr=none")
        print(
            f"  {tag:13s} | gV 90%:[{g['q05']:.3f},{g['q95']:.3f}] H 90%:[{h['q05']:.3f},{h['q95']:.3f}] "
            f"Kp 68%:[{k['q16']:.2f},{k['q84']:.2f}] | Mmax={s['Mmax']['q50']:.2f}[{s['Mmax']['q16']:.2f},{s['Mmax']['q84']:.2f}] "
            f"R14={s['R14']['q50']:.2f}[{s['R14']['q16']:.2f},{s['R14']['q84']:.2f}] R208={s['R208']['q50']:.2f} "
            f"L14={s['L14']['q50']:.0f}[{s['L14']['q16']:.0f},{s['L14']['q84']:.0f}] "
            f"cs2max={s['max_cs2']['q50']:.2f}@{s['n_peak']['q50']:.1f}n0 pQCD={s['pqcd_avg']:.2f}"
        )
        print(
            f"                | @nU:2SC={s['f_2sc_nU']*100:5.1f}% CFL={s['f_cfl_nU']*100:5.1f}% tr_star={s['f_tr_star']*100:5.1f}% ({tr_str}) "
            f"CFL@5n0={s['f_cfl_5']*100:5.1f}% CFL@7n0={s['f_cfl_7']*100:5.1f}% | "
            f"Dc5(CFL)={s['D_cfl_5']['q50']:5.1f}[{s['D_cfl_5']['q16']:5.1f},{s['D_cfl_5']['q84']:5.1f}] "
            f"Dc7(CFL)={s['D_cfl_7']['q50']:5.1f} "
            f"Dspl5(CFL)={s['D_spl_5']['q50']:4.1f}[{s['D_spl_5']['q16']:4.1f},{s['D_spl_5']['q84']:4.1f}] "
            f"Ms5={s['Ms_5']['q50']:5.1f}[{s['Ms_5']['q16']:5.1f},{s['Ms_5']['q84']:5.1f}]"
        )

    print("\n--- P1 Subpopulation Diagnostic (2SC vs CFL at n_U = 3.5 n0) ---")
    for tag in ("P1_Kp0", "P1_Kp1", "P1_KpFree"):
        n_p, _, arr = raw_data[tag]
        ll = arr[:, 24] + arr[:, 26] + arr[:, 27]
        for pid, pname in ((2, "2SC"), (3, "CFL")):
            m = arr[:, 18] == pid
            if not np.any(m):
                continue
            sub = arr[m]
            ll_s = ll[m]
            ok_s = np.isfinite(ll_s)
            m20 = float(np.mean(sub[:, 7] >= 2.0) * 100.0)
            mean_L_sub = float(np.mean(np.where(ok_s, np.exp(np.clip(ll_s, -700.0, 0.0)), 0.0)))
            lnZ_sub = float(np.log(mean_L_sub)) if mean_L_sub > 0.0 else -np.inf
            print(f"  {tag:9s} @nU={pname}: n_acc={int(np.sum(m)):4d} ({np.sum(m)/n_p*100:4.2f}%), "
                  f"prior Mmax med={np.median(sub[:,7]):.2f} (>=2.0Msun: {m20:5.1f}%), "
                  f"prior (gV,H)=({np.median(sub[:,0]):.2f},{np.median(sub[:,1]):.2f}), ln<L>_sub={lnZ_sub:+7.3f}")

    # --- CHECK 13: Bayes Factor Decomposition (lnZ_data vs ln(f_acc) vs lnZ_raw) & Prior-Box Sensitivity ---
    print("\n--- Bayes Factor Factorization: lnZ_raw = ln(f_acc) + lnZ_data ---")
    for kp in ("Kp0", "Kp1", "KpFree"):
        print(f"  Mode {kp}:")
        for p in ("P1", "P2", "P3", "P4", "P1_CFL"):
            s = summaries[f"{p}_{kp}"]
            print(f"    {p:6s}: f_acc={s['f_acc']*100:5.2f}% (ln f_acc={s['ln_f_acc']:+6.3f}) | "
                  f"lnZ_data={s['lnZ_data']:+7.3f}+/-{s['se_data']:.3f} | "
                  f"lnZ_data(+pQCD)={s['lnZ_data_pq']:+7.3f} | lnZ_raw={s['lnZ_raw']:+7.3f}+/-{s['se_raw']:.3f}")
        s1, s2, s3, s4 = (summaries[f"{p}_{kp}"] for p in ("P1", "P2", "P3", "P4"))
        print(f"    Deltas (P4-P2): dlnZ_data={s4['lnZ_data']-s2['lnZ_data']:+.3f}, dln_f={s4['ln_f_acc']-s2['ln_f_acc']:+.3f}, "
              f"dlnZ_raw={s4['lnZ_raw']-s2['lnZ_raw']:+.3f}, dlnZ_pq={s4['lnZ_data_pq']-s2['lnZ_data_pq']:+.3f}")
        print(f"    Deltas (P3-P2): dlnZ_data={s3['lnZ_data']-s2['lnZ_data']:+.3f}, dln_f={s3['ln_f_acc']-s2['ln_f_acc']:+.3f}, "
              f"dlnZ_raw={s3['lnZ_raw']-s2['lnZ_raw']:+.3f}, dlnZ_pq={s3['lnZ_data_pq']-s2['lnZ_data_pq']:+.3f}")
        print(f"    Deltas (P4-P1): dlnZ_data={s4['lnZ_data']-s1['lnZ_data']:+.3f}, dln_f={s4['ln_f_acc']-s1['ln_f_acc']:+.3f}, "
              f"dlnZ_raw={s4['lnZ_raw']-s1['lnZ_raw']:+.3f}, dlnZ_pq={s4['lnZ_data_pq']-s1['lnZ_data_pq']:+.3f}")

    print("\n--- Within-Prescription K' Evidence Comparison (Kp1 - Kp0, KpFree - Kp0) ---")
    for p in ("P1", "P1_CFL", "P2", "P3", "P4"):
        s0, s1, sf = summaries[f"{p}_Kp0"], summaries[f"{p}_Kp1"], summaries[f"{p}_KpFree"]
        print(f"  {p:6s}: Kp1-Kp0: dlnZ_data={s1['lnZ_data']-s0['lnZ_data']:+.3f}, dlnZ_raw={s1['lnZ_raw']-s0['lnZ_raw']:+.3f}, "
              f"dlnZ_pq={(s1['lnZ_data_pq']-s0['lnZ_data_pq']) if (np.isfinite(s1['lnZ_data_pq']) and np.isfinite(s0['lnZ_data_pq'])) else -np.inf:+.3f} | "
              f"Free-Kp0: dlnZ_data={sf['lnZ_data']-s0['lnZ_data']:+.3f}, dlnZ_raw={sf['lnZ_raw']-s0['lnZ_raw']:+.3f}")

    print("\n--- Prior-Box Sensitivity Test (Sub-box gV in [0.40, 1.40], H in [1.15, 1.65]) ---")
    for kp in ("Kp0", "KpFree"):
        sub_res = {}
        for p in ("P1", "P2", "P3", "P4"):
            n_p, samples, arr = raw_data[f"{p}_{kp}"]
            in_p = (samples[:, 0] >= 0.40) & (samples[:, 0] <= 1.40) & (samples[:, 1] >= 1.15) & (samples[:, 1] <= 1.65)
            in_a = (arr[:, 0] >= 0.40) & (arr[:, 0] <= 1.40) & (arr[:, 1] >= 1.15) & (arr[:, 1] <= 1.65)
            ss = summarize(int(np.sum(in_p)), arr[in_a])
            sub_res[p] = ss
        print(f"  Sub-box {kp:6s} | f_acc: P1={sub_res['P1']['f_acc']*100:4.1f}%, P2={sub_res['P2']['f_acc']*100:4.1f}%, "
              f"P3={sub_res['P3']['f_acc']*100:4.1f}%, P4={sub_res['P4']['f_acc']*100:4.1f}% | "
              f"P4-P2: dlnZ_raw={sub_res['P4']['lnZ_raw']-sub_res['P2']['lnZ_raw']:+.3f} (full: "
              f"{summaries[f'P4_{kp}']['lnZ_raw']-summaries[f'P2_{kp}']['lnZ_raw']:+.3f}), "
              f"dlnZ_data={sub_res['P4']['lnZ_data']-sub_res['P2']['lnZ_data']:+.3f}")

    # --- CHECK 14: Dataset & Nuclear-EOS Sensitivity Summary (P1, P2, P3, P4) ---
    print("\n--- Dataset & Nuclear-EOS Sensitivity Summary ---")
    for tag in ("P1_Kp0", "P1_Kp1", "P1_KpFree", "P2_Kp0", "P2_KpFree", "P3_Kp0", "P3_KpFree", "P4_Kp0", "P4_KpFree"):
        n_p, _, arr = raw_data[tag]
        s_flt = summarize(n_p, arr, ll_fn=lambda d: np.zeros(len(d)))
        s_n2 = summarize(n_p, arr, ll_fn=lambda d: d[:, 24] + d[:, 25] + d[:, 27])
        s_pq = summarize(n_p, arr, ll_fn=lambda d: np.where(d[:, 28] > 0, d[:, 24] + d[:, 26] + d[:, 27] + np.log(np.maximum(d[:, 28], 1e-300)), -np.inf))
        ll = arr[:, 24] + arr[:, 26] + arr[:, 27]
        ok = np.isfinite(ll)
        w = np.exp(ll[ok] - np.max(ll[ok]))
        av = arr[ok]
        m_lo, m_hi = av[:, 3] < 48.0, av[:, 3] > 56.0
        h_lo = weighted_quantiles(av[m_lo, 1], w[m_lo], (0.50,))[0]
        h_hi = weighted_quantiles(av[m_hi, 1], w[m_hi], (0.50,))[0]
        g_lo = weighted_quantiles(av[m_lo, 0], w[m_lo], (0.50,))[0]
        g_hi = weighted_quantiles(av[m_hi, 0], w[m_hi], (0.50,))[0]
        print(
            f"  {tag:10s} | Filter: gV={s_flt['gV']['q50']:.3f} H={s_flt['H']['q50']:.3f} | "
            f"NICER2: gV={s_n2['gV']['q50']:.3f} H={s_n2['H']['q50']:.3f} | "
            f"+pQCD: gV={s_pq['gV']['q50']:.3f}[{s_pq['gV']['q16']:.3f},{s_pq['gV']['q84']:.3f}] "
            f"H={s_pq['H']['q50']:.3f}[{s_pq['H']['q16']:.3f},{s_pq['H']['q84']:.3f}] | "
            f"L<48 vs L>56: dH={h_hi-h_lo:+.3f}, dgV={g_hi-g_lo:+.3f}"
        )

    print("\n--- Crossover & Nuclear Posteriors ---")
    for tag in ("P1_Kp0", "P1_Kp1", "P1_KpFree", "P2_Kp0", "P2_KpFree", "P3_Kp0", "P3_KpFree", "P4_Kp0", "P4_KpFree"):
        s = summaries[tag]
        print(f"  {tag:10s}: psi1={s['psi1']['q50']:.2f}[{s['psi1']['q16']:.2f},{s['psi1']['q84']:.2f}], "
              f"psi2={s['psi2']['q50']:.2f}[{s['psi2']['q16']:.2f},{s['psi2']['q84']:.2f}], "
              f"L={s['L']['q50']:.1f}[{s['L']['q16']:.1f},{s['L']['q84']:.1f}], "
              f"Ksym={s['Ksym']['q50']:.0f}[{s['Ksym']['q16']:.0f},{s['Ksym']['q84']:.0f}]")

    # --- CHECK 15: Revised Headline Scientific Assertions ---
    # 1. Astronomical data evidence lnZ_data shows NO strong preference between P4, P3, and P2 (|dlnZ_data| < 0.6),
    #    whereas raw-box lnZ_raw differences (>1.8) are dominated by the filter survival fraction ln(f_acc).
    for kp in ("Kp0", "KpFree"):
        d_data_42 = abs(summaries[f"P4_{kp}"]["lnZ_data"] - summaries[f"P2_{kp}"]["lnZ_data"])
        d_data_32 = abs(summaries[f"P3_{kp}"]["lnZ_data"] - summaries[f"P2_{kp}"]["lnZ_data"])
        d_raw_42 = summaries[f"P4_{kp}"]["lnZ_raw"] - summaries[f"P2_{kp}"]["lnZ_raw"]
        d_f_42 = summaries[f"P4_{kp}"]["ln_f_acc"] - summaries[f"P2_{kp}"]["ln_f_acc"]
        assert d_data_42 < 0.6 and d_data_32 < 0.6, f"Unexpected strong data preference in {kp}: {d_data_42}, {d_data_32}"
        assert d_f_42 > 1.4 and d_raw_42 > 1.7, f"Expected filter volume dominance in {kp}: {d_f_42}, {d_raw_42}"
    # 2. Fixed-window P1 on the TRUE ground state has NO evidence collapse at K'=K (|dlnZ_raw| < 0.4, |dlnZ_data| < 0.5),
    #    in stark contrast to CFL-only diagnostic P1_CFL (dlnZ_raw < -3.0).
    assert abs(summaries["P1_Kp1"]["lnZ_raw"] - summaries["P1_Kp0"]["lnZ_raw"]) < 0.4
    assert abs(summaries["P1_Kp1"]["lnZ_data"] - summaries["P1_Kp0"]["lnZ_data"]) < 0.5
    assert (summaries["P1_CFL_Kp1"]["lnZ_raw"] - summaries["P1_CFL_Kp0"]["lnZ_raw"]) < -3.0
    # 3. P1 undergoes a phase-regime switch from CFL-dominated at K'=0 (>90% CFL) to 2SC-dominated at K'=K (>90% 2SC),
    #    shifting (gV/G, H/G) strongly downward (~0.63, ~1.28), raising K'/K median above 1.0 when free, and boosting pQCD > 0.9.
    assert summaries["P1_Kp0"]["f_cfl_nU"] > 0.90 and summaries["P1_Kp1"]["f_2sc_nU"] > 0.90
    assert 0.55 < summaries["P1_Kp1"]["gV"]["q50"] < 0.72 and 1.22 < summaries["P1_Kp1"]["H"]["q50"] < 1.34
    assert summaries["P1_KpFree"]["Kp"]["q50"] > 1.05 and summaries["P1_Kp1"]["pqcd_avg"] > 0.90
    # 4. In P2, admitting K' opens a substantial 2SC-matched tail (>10% in KpFree), broadening H/G CI downward.
    assert summaries["P2_KpFree"]["f_2sc_nU"] > 0.10
    assert summaries["P2_KpFree"]["H"]["q16"] < summaries["P2_Kp0"]["H"]["q16"] - 0.10
    # 5. Systematic downward shift of bare H/G under K'=K vs K'=0 across ALL FOUR prescriptions P1..P4.
    for p in ("P1", "P2", "P3", "P4"):
        dH_med = summaries[f"{p}_Kp1"]["H"]["q50"] - summaries[f"{p}_Kp0"]["H"]["q50"]
        assert dH_med < -0.02, f"Expected downward H/G shift in {p}, got {dH_med}"
    # 6. Sign reversal of r(gV, H): strongly positive in Poly5 (P1, P2) and Masuda (P3), negative in tanh P(eps) (P4).
    assert summaries["P1_Kp0"]["r_gV_H"] > 0.75 and summaries["P2_Kp0"]["r_gV_H"] > 0.70 and summaries["P4_Kp0"]["r_gV_H"] < -0.20
    # 7. Broadening of H/G 68% CI width from P1_Kp0 -> P2_Kp0 -> P3_Kp0 -> P4_Kp0.
    w_p1 = summaries["P1_Kp0"]["H"]["q84"] - summaries["P1_Kp0"]["H"]["q16"]
    w_p3 = summaries["P3_Kp0"]["H"]["q84"] - summaries["P3_Kp0"]["H"]["q16"]
    w_p4 = summaries["P4_Kp0"]["H"]["q84"] - summaries["P4_Kp0"]["H"]["q16"]
    assert w_p3 > 5.0 * w_p1 and w_p4 > 8.0 * w_p1
    # 8. Non-absorbable microscopic shifts in CFL phase (P2): flavor gap splitting and M_s increase under K'=K.
    assert summaries["P2_Kp1"]["D_spl_5"]["q50"] - summaries["P2_Kp0"]["D_spl_5"]["q50"] > 6.0
    assert summaries["P2_Kp1"]["Ms_5"]["q50"] - summaries["P2_Kp0"]["Ms_5"]["q50"] > 12.0

    elapsed = time.perf_counter() - t0_all
    print("\n" + "=" * 96)
    print(f"ALL VERIFICATION CHECKS PASSED! Total runtime: {elapsed:.1f} s")
    print("=" * 96)
    assert elapsed < 300.0, f"Runtime {elapsed:.1f}s exceeded 300s limit!"


if __name__ == "__main__":
    main()
