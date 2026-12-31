#!/usr/bin/env python3
"""
Independent Verification Suite for PC-009302 (PC-9302, Revised):
Effects of Temperature Fluctuations on Anomalous Transport in Radiation-Era Chiral MHD.

Uses Python 3 standard library, NumPy, and SciPy ONLY (no numba, no network calls).
100% deterministic. Caps worker parallelism to <= 4 processes with OMP_NUM_THREADS=1.

Verifies every analytical theorem, physical early-Universe benchmark
(Lark & Schober 2026, arXiv:2607.22816; Armstrong et al. 2026, arXiv:2605.06795),
and full covariant 1D + 2.5D nonlinear relativistic chiral MHD PDE simulations:
  - Suite 1: Physical benchmarks (ALSS QED & LS EW), thermodynamic first-law identities,
             and sub-EW viscous acoustic damping crossover.
  - Suite 2: Static-T0 1D finite-q Bloch spectrum, Bragg splitting, & 3D homogenization.
  - Suite 3: Full covariant universal 3D (Omega, theta, k) master law retaining all O(v^2)
             relativistic factors in Ohm's law, CME current, and Gauss-law charge-flow.
  - Suite 4: Full covariant 3D nonlinear relativistic-fluid Floquet monodromy for
             Prescriptions A (+2.50 sigma^2) and B (+4.00 sigma^2) + exact O(v^2) breakdown.
  - Suite 5: Full covariant 1D nonlinear chiral MHD (exact chiral EOS vs #12092,
             equipartitioned bath reversal at kappa=9/10, & resolved multi-mode saturation).
  - Suite 6: Full covariant 2.5D nonlinear chiral MHD (Darwin / Helmholtz-split solver
             with ALL 6 currents + FULL Ohmic current in Eq. (3) + exact covariant AVE
             cancellation theorem, viscous & Lorentz-force AVE sources, thermo-Cflow/CVE
             batteries, direct Ohmic Eq. (3) Gauss-law relaxation, and competing-angle
             nonlinear saturation with N=24 -> 32 grid convergence).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.linalg import eigvals
from scipy import fft as sfft

ALPHA = 1.0 / 137.035999084
C_S = 1.0 / np.sqrt(3.0)


def exact_chiral_params(g_star):
    """Exact dimensionless couplings from Lark & Schober (2607.22816) & Armstrong et al. (2605.06795)."""
    C5 = np.sqrt(3.0 * ALPHA * g_star / (10.0 * np.pi))
    C_flow = 1.0 / C5
    C_omega = 6.0 * ALPHA / (np.pi ** 3)
    chi2 = 15.0 / (np.pi ** 2 * g_star)
    chi4 = 15.0 / (2.0 * np.pi ** 4 * g_star)
    assert abs(chi2 - 3.0 * C_omega / (4.0 * C5 ** 2)) < 1e-15
    return dict(g_star=g_star, C5=C5, C_flow=C_flow, C_omega=C_omega, chi2=chi2, chi4=chi4)


# =============================================================================
# SUITE 1: EXACT PHYSICAL BENCHMARKS & THERMODYNAMIC IDENTITIES
# =============================================================================
def suite_1_benchmarks():
    print("=" * 78)
    print("SUITE 1: EXACT PHYSICAL BENCHMARKS (2607.22816 LS & 2605.06795 ALSS)")
    print("=" * 78)
    p_alss = exact_chiral_params(5.5)
    etak_alss = 2.0 * ALPHA / (100.0 * np.pi)
    mu5_alss = 1e-2
    Om_alss = C_S / (4.0 * etak_alss * mu5_alss)
    w_alss = Om_alss ** 2 / (1.0 + Om_alss ** 2)
    dTh_alss = (15.0 / (4.0 * np.pi ** 2 * 5.5)) * (mu5_alss ** 2) * 0.5 * (1.0 + 0.5 / 3.0)
    B_fixed_alss = np.sqrt((20.0 / (np.pi ** 2 * 5.5)) * (mu5_alss ** 2) * 0.25)

    p_ls = exact_chiral_params(106.75)
    etak_ls = (ALPHA ** 2) / (2.0 * np.pi)
    mu5_ls = 1e-2
    Om_ls = C_S / (4.0 * etak_ls * mu5_ls)
    w_ls = Om_ls ** 2 / (1.0 + Om_ls ** 2)
    dTh_ls = (15.0 / (4.0 * np.pi ** 2 * 106.75)) * (mu5_ls ** 2) * 0.5 * (1.0 + 0.5 / 3.0)
    B_fixed_ls = np.sqrt((20.0 / (np.pi ** 2 * 106.75)) * (mu5_ls ** 2) * 0.25)
    T_ac_damp_1e2 = ((2.0 / 3.0) * 1e12 * etak_ls * 1e-2 / C_S) ** 0.25
    T_ac_damp_1e1 = ((2.0 / 3.0) * 1e12 * etak_ls * 1e-1 / C_S) ** 0.25

    for p in (p_alss, p_ls):
        lam_ratio = 2.0 * (p['C5'] ** 2) / p['C_omega']
        assert abs((2.0 / 3.0) * p['chi2'] * lam_ratio - 1.0) < 1e-15
        assert abs(lam_ratio - np.pi ** 2 * p['g_star'] / 10.0) < 1e-13

    print(f"ALSS QED (g*=5.5):    C5={p_alss['C5']:.6f}, C_flow={p_alss['C_flow']:.4f}, "
          f"C_omega={p_alss['C_omega']:.6e}, chi2={p_alss['chi2']:.6f}")
    print(f"  eta*k_mu={etak_alss:.6e}, Omega(q=4k_CPI)={Om_alss:.4e}, 1-w={1.0-w_alss:.3e}")
    print(f"  kappa=0.5, mu5=1e-2: dTh_heat={dTh_alss:+.6e}, B'_fixedT={B_fixed_alss:.6e}")
    print(f"LS EW   (g*=106.75):  C5={p_ls['C5']:.6f}, C_flow={p_ls['C_flow']:.4f}, "
          f"C_omega={p_ls['C_omega']:.6e}, chi2={p_ls['chi2']:.6f}")
    print(f"  eta*k_mu={etak_ls:.6e}, Omega(q=4k_CPI)={Om_ls:.4e}, 1-w={1.0-w_ls:.3e}")
    print(f"  kappa=0.5, mu5=1e-2: dTh_heat={dTh_ls:+.6e}, B'_fixedT={B_fixed_ls:.6e}")
    print(f"  Sub-EW viscous acoustic crossover T_ac,damp (q=k_CPI): "
          f"{T_ac_damp_1e2:.2f} GeV (mu5=1e-2), {T_ac_damp_1e1:.2f} GeV (mu5=0.1)")
    assert abs(p_ls['C5'] - 0.272742) < 1e-5
    assert abs(p_ls['C_omega'] - 1.412105e-3) < 1e-7
    assert abs(dTh_alss - 4.029820e-6) < 1e-10
    print("SUITE 1 PASSED.\n")


# =============================================================================
# SUITE 2: STATIC-T0 1D & 3D BLOCH SPECTRUM AND BRAGG DEGENERACY
# =============================================================================
def static_bloch_3d(k, theta, k_cpi, eta, q, eps, N_modes=6):
    ns = np.arange(-N_modes, N_modes + 1)
    nM = len(ns)
    kx, kz = k * np.sin(theta), k * np.cos(theta)
    Kvec = np.stack([np.full(nM, kx), np.zeros(nM), kz + ns * q], axis=-1)
    Kmag = np.linalg.norm(Kvec, axis=-1)
    e1 = np.stack([(kz + ns * q) / Kmag, np.zeros(nM), -kx / Kmag], axis=-1)
    e2 = np.tile(np.array([0.0, 1.0, 0.0]), (nM, 1))
    Eb = np.stack([e1, e2], axis=1)
    curl_Eb = np.zeros((nM, 2, 3), dtype=complex)
    curl_Eb[:, 0, :] = 1j * Kmag[:, None] * e2
    curl_Eb[:, 1, :] = -1j * Kmag[:, None] * e1
    G_eta = np.einsum('nai,mbi->namb', curl_Eb, curl_Eb)
    G_cme = -np.einsum('nai,mbi->namb', curl_Eb, Eb)
    M = 128
    phi = np.arange(M) * 2.0 * np.pi / M
    Th = 1.0 + eps * np.cos(phi)
    invT_hat = np.fft.fft(1.0 / Th) / M
    u_hat = np.zeros(M, dtype=complex)
    u_hat[0] = 1.0
    diff = (ns[:, None] - ns[None, :]) % M
    L = (eta * G_eta * invT_hat[diff][:, None, :, None]
         + eta * k_cpi * G_cme * u_hat[diff][:, None, :, None]).reshape(2 * nM, 2 * nM)
    return eigvals(L)


def suite_2_static_bloch():
    print("=" * 78)
    print("SUITE 2: STATIC-T0 1D FINITE-q BLOCH, BRAGG RESONANCE, & 3D HOMOGENIZATION")
    print("=" * 78)
    k_cpi, eta, eps = 1.0, 1.0, 0.005
    sig2 = 0.5 * eps ** 2

    print("2a. 1D static Bloch finite-q verification (v=0, gamma=1 identically, Pres A):")
    for k, q in [(0.25, 1.0), (0.50, 1.0), (0.50, 2.0), (2.0 / 3.0, 8.0 / 3.0)]:
        ev = static_bloch_3d(k, 0.0, k_cpi, eta, q, eps, N_modes=6)
        g0 = eta * k * (k_cpi - k)
        idx = np.argmin(np.abs(ev - g0))
        meas = (ev[idx].real - g0) / (eta * k ** 2 * sig2)
        pred = ((k_cpi - k) ** 2) / (q ** 2 - (k_cpi - 2.0 * k) ** 2)
        err = abs(meas - pred)
        print(f"  k={k:.4f}, q={q:.4f} | meas={meas:+.6f} | exact={pred:+.6f} | err={err:.2e}")
        assert err < 2e-3

    k_br, q_br = 0.25, 0.50
    g0_br = eta * k_br * (k_cpi - k_br)
    ev_br = static_bloch_3d(k_br, 0.0, k_cpi, eta, q_br, eps, N_modes=6)
    near = sorted([e.real for e in ev_br if abs(e.real - g0_br) < 0.05 * g0_br])
    split_meas = 0.5 * (near[-1] - near[0]) / (g0_br * eps)
    print(f"2b. Bragg resonance (k=0.25, q=0.50): first-order splitting/(g0*eps) = {split_meas:.6f} (exact 0.500000)")
    assert abs(split_meas - 0.5) < 1e-4

    print("2c. 3D static effective-medium homogenization (k=0.5, q=40 >> k):")
    for deg in [0, 30, 45, 60, 90]:
        th = np.deg2rad(deg)
        ev = static_bloch_3d(0.5, th, k_cpi, eta, 40.0, eps, N_modes=5)
        g0 = eta * 0.5 * (k_cpi - 0.5)
        idx = np.argmin(np.abs(ev - g0))
        meas = (ev[idx].real - g0) / (eta * 0.25 * sig2)
        pred = -0.5 * (np.sin(th) ** 2)
        print(f"  theta={deg:2d} deg | meas={meas:+.6f} | exact -0.5*sin^2={pred:+.6f} | err={abs(meas-pred):.2e}")
        assert abs(meas - pred) < 2e-3
    print("SUITE 2 PASSED.\n")


# =============================================================================
# SUITE 3: EXACT COVARIANT UNIVERSAL 3D (Omega, theta, k) MASTER LAW & RS PROOF
# =============================================================================
def master_formula_cov_lin(k, theta, k_cpi, Omega):
    """
    Exact covariant universal 3D linear-acoustic dispersion shift per (eta * sigma_rms^2)
    for a traveling radiation acoustic wave (v = 3*c_s*delta*zhat, <v^2> = 3*sigma_rms^2),
    retaining ALL O(v^2) relativistic factors in Ohm's law, CME current, and Gauss-law charge-flow.
    """
    w = Omega ** 2 / (1.0 + Omega ** 2)
    c2 = np.cos(theta) ** 2
    s2 = np.sin(theta) ** 2
    return 3.0 * (1.0 + c2) * w * (2.0 * w - 1.0) * k_cpi * k + (
        1.5 - 0.5 * s2 + 2.5 * (1.0 + c2) * w - 24.0 * c2 * (w ** 2)
    ) * (k ** 2)


def exact_covariant_rs_traveling(k, theta, k_cpi, eta, q):
    """
    Exact 2nd-order Rayleigh-Schrodinger expansion of the full covariant quasi-static
    chiral MHD system (2607.22816 Eq. 24 + exact covariant Gauss law J^0 = div E)
    in the comoving traveling-wave frame, solving M_E * E = M_B * B without O(eta) truncation.
    """
    ns = np.array([-1, 0, 1])
    nM = 3
    kx, kz = k * np.sin(theta), k * np.cos(theta)
    Kvec = np.stack([np.full(nM, kx), np.zeros(nM), kz + ns * q], axis=-1)
    Kmag = np.linalg.norm(Kvec, axis=-1)
    e1 = np.stack([(kz + ns * q) / Kmag, np.zeros(nM), -kx / Kmag], axis=-1)
    e2 = np.tile(np.array([0.0, 1.0, 0.0]), (nM, 1))
    Eb = np.stack([e1, e2], axis=1)
    curl_Eb = np.zeros((nM, 2, 3), dtype=complex)
    curl_Eb[:, 0, :] = 1j * Kmag[:, None] * e2
    curl_Eb[:, 1, :] = -1j * Kmag[:, None] * e1

    v1 = 3.0 * C_S
    C0 = np.eye(nM, dtype=complex)
    C1 = np.zeros((nM, nM), dtype=complex)
    C1[0, 1] = C1[1, 0] = C1[1, 2] = C1[2, 1] = 0.5
    C2 = np.zeros((nM, nM), dtype=complex)
    for i in range(nM):
        C2[i, i] = 0.5
    C2[0, 2] = C2[2, 0] = 0.25

    def build_ME_MB(order):
        ME = np.zeros((nM, 3, nM, 3), dtype=complex)
        MB = np.zeros((nM, 3, nM, 2), dtype=complex)
        if order == 0:
            for i in range(3):
                ME[:, i, :, i] += (1.0 / eta) * C0
            for m in range(nM):
                for b in range(2):
                    for i in range(3):
                        MB[m, i, m, b] += curl_Eb[m, b, i] - k_cpi * Eb[m, b, i]
        elif order == 1:
            for i in range(3):
                ME[:, i, :, i] += (1.0 / eta) * C1
            ME[:, 0, :, 1] += k_cpi * v1 * C1
            ME[:, 1, :, 0] -= k_cpi * v1 * C1
            for m in range(nM):
                ME[:, 2, m, 0] += v1 * C1[:, m] * (1j * Kvec[m, 0])
                ME[:, 2, m, 2] += v1 * C1[:, m] * (1j * Kvec[m, 2])
                for b in range(2):
                    MB[:, 0, m, b] -= (1.0 / eta) * v1 * C1[:, m] * (-Eb[m, b, 1])
                    MB[:, 1, m, b] -= (1.0 / eta) * v1 * C1[:, m] * (Eb[m, b, 0])
                    for i in range(3):
                        MB[:, i, m, b] -= k_cpi * C1[:, m] * Eb[m, b, i]
        elif order == 2:
            for i in range(3):
                ME[:, i, :, i] += (1.0 / eta) * 1.5 * C2
            ME[:, 0, :, 1] += k_cpi * v1 * C2
            ME[:, 1, :, 0] -= k_cpi * v1 * C2
            for m in range(nM):
                for b in range(2):
                    MB[:, 2, m, b] += (v1 ** 2) * C2[:, m] * curl_Eb[m, b, 2]
                    MB[:, 0, m, b] -= (1.0 / eta) * v1 * C2[:, m] * (-Eb[m, b, 1])
                    MB[:, 1, m, b] -= (1.0 / eta) * v1 * C2[:, m] * (Eb[m, b, 0])
                    for i in range(3):
                        MB[:, i, m, b] -= k_cpi * 1.5 * C2[:, m] * Eb[m, b, i]
        return ME.reshape(3 * nM, 3 * nM), MB.reshape(3 * nM, 2 * nM)

    ME0, MB0 = build_ME_MB(0)
    ME1, MB1 = build_ME_MB(1)
    ME2, MB2 = build_ME_MB(2)
    E0 = np.linalg.solve(ME0, MB0)
    E1 = np.linalg.solve(ME0, MB1 - ME1 @ E0)
    E2 = np.linalg.solve(ME0, MB2 - ME2 @ E0 - ME1 @ E1)

    P = np.zeros((2 * nM, 3 * nM), dtype=complex)
    for n in range(nM):
        for a in range(2):
            P[2 * n + a, 3 * n:3 * n + 3] = curl_Eb[n, a, :]

    L0 = P @ E0
    for idx_n, n in enumerate(ns):
        L0[2 * idx_n, 2 * idx_n] += 1j * C_S * n * q
        L0[2 * idx_n + 1, 2 * idx_n + 1] += 1j * C_S * n * q
    L1, L2 = P @ E1, P @ E2

    U = np.zeros((2 * nM, 2 * nM), dtype=complex)
    for idx_n in range(nM):
        U[2 * idx_n, 2 * idx_n] = 1.0 / np.sqrt(2.0)
        U[2 * idx_n + 1, 2 * idx_n] = 1j / np.sqrt(2.0)
        U[2 * idx_n, 2 * idx_n + 1] = 1.0 / np.sqrt(2.0)
        U[2 * idx_n + 1, 2 * idx_n + 1] = -1j / np.sqrt(2.0)
    L0h, L1h, L2h = U.conj().T @ L0 @ U, U.conj().T @ L1 @ U, U.conj().T @ L2 @ U

    i0 = 2
    Lam0 = L0h[i0, i0]
    shift = L2h[i0, i0]
    for j in range(2 * nM):
        if j in (2, 3):
            continue
        shift += L1h[i0, j] * L1h[j, i0] / (Lam0 - L0h[j, j])
    return (2.0 * shift.real) / eta


def exact_covariant_bloch_traveling(k, theta, k_cpi, eta, q, eps, N_modes=3):
    """Full (2*nM)x(2*nM) covariant traveling-wave Bloch matrix solving M_E * E = M_B * B exactly."""
    ns = np.arange(-N_modes, N_modes + 1)
    nM = len(ns)
    kx, kz = k * np.sin(theta), k * np.cos(theta)
    Kvec = np.stack([np.full(nM, kx), np.zeros(nM), kz + ns * q], axis=-1)
    Kmag = np.linalg.norm(Kvec, axis=-1)
    e1 = np.stack([(kz + ns * q) / Kmag, np.zeros(nM), -kx / Kmag], axis=-1)
    e2 = np.tile(np.array([0.0, 1.0, 0.0]), (nM, 1))
    Eb = np.stack([e1, e2], axis=1)
    curl_Eb = np.zeros((nM, 2, 3), dtype=complex)
    curl_Eb[:, 0, :] = 1j * Kmag[:, None] * e2
    curl_Eb[:, 1, :] = -1j * Kmag[:, None] * e1

    M = 64
    phi = np.arange(M) * 2.0 * np.pi / M
    Th = 1.0 + eps * np.cos(phi)
    v = 3.0 * C_S * eps * np.cos(phi)
    gam = 1.0 / np.sqrt(1.0 - v ** 2)
    u = np.ones_like(phi)
    diff = (ns[:, None] - ns[None, :]) % M

    def fhat(arr):
        return (np.fft.fft(arr) / M)[diff]

    C_Thg = fhat(Th * gam)
    C_Thgv = fhat(Th * gam * v)
    C_Thug = fhat(Th * u * gam)
    C_Thugv = fhat(Th * u * gam * v)
    C_g2v = fhat((gam ** 2) * v)
    C_g2v2 = fhat((gam ** 2) * (v ** 2))

    ME = np.zeros((nM, 3, nM, 3), dtype=complex)
    MB = np.zeros((nM, 3, nM, 2), dtype=complex)
    for i in range(3):
        ME[:, i, :, i] += (1.0 / eta) * C_Thg
    ME[:, 0, :, 1] += k_cpi * C_Thugv
    ME[:, 1, :, 0] -= k_cpi * C_Thugv
    for m in range(nM):
        ME[:, 2, m, 0] += C_g2v[:, m] * (1j * Kvec[m, 0])
        ME[:, 2, m, 2] += C_g2v[:, m] * (1j * Kvec[m, 2])
        for b in range(2):
            for i in range(3):
                MB[m, i, m, b] += curl_Eb[m, b, i]
            MB[:, 2, m, b] += C_g2v2[:, m] * curl_Eb[m, b, 2]
            MB[:, 0, m, b] -= (1.0 / eta) * C_Thgv[:, m] * (-Eb[m, b, 1])
            MB[:, 1, m, b] -= (1.0 / eta) * C_Thgv[:, m] * (Eb[m, b, 0])
            for i in range(3):
                MB[:, i, m, b] -= k_cpi * C_Thug[:, m] * Eb[m, b, i]

    E_of_B = np.linalg.solve(ME.reshape(3 * nM, 3 * nM), MB.reshape(3 * nM, 2 * nM)).reshape(nM, 3, nM, 2)
    L = np.einsum('nai,nimb->namb', curl_Eb, E_of_B)
    for idx_n, n in enumerate(ns):
        L[idx_n, 0, idx_n, 0] += 1j * C_S * n * q
        L[idx_n, 1, idx_n, 1] += 1j * C_S * n * q
    ev = eigvals(L.reshape(2 * nM, 2 * nM))
    g0 = eta * k * (k_cpi - k)
    idx = np.argmin(np.abs(ev - g0))
    return (ev[idx].real - g0) / (eta * 0.5 * eps ** 2)


def suite_3_universal_crossover():
    print("=" * 78)
    print("SUITE 3: FULL COVARIANT UNIVERSAL 3D (Omega, theta, k) MASTER LAW & RS PROOF")
    print("=" * 78)
    q_rs = 1e5
    max_rs_err = 0.0
    for Om in [0.05, 0.2, 0.5, C_S, 1.0, 2.0, 10.0, 100.0]:
        eta = C_S / (Om * q_rs)
        for deg in [0, 30, 45, 60, 90]:
            th = np.deg2rad(deg)
            for k in [0.1, 0.3, 0.5, 0.8]:
                val = exact_covariant_rs_traveling(k, th, 1.0, eta, q_rs)
                pred = master_formula_cov_lin(k, th, 1.0, Om)
                max_rs_err = max(max_rs_err, abs(val - pred))
    print(f"3a. Exact covariant RS vs Master Formula across 160 (Omega, theta, k) pts: max_err = {max_rs_err:.3e}")
    assert max_rs_err < 1e-8

    # 3b. Isotropic kernel F_iso^cov(w) = 2*w^2 - (7/6)*w + 7/24: strictly positive for undamped traveling waves!
    w_min = 7.0 / 24.0
    F_min = 2.0 * w_min ** 2 - (7.0 / 6.0) * w_min + 7.0 / 24.0
    assert abs(F_min - 35.0 / 288.0) < 1e-15 and F_min > 0.0
    print(f"3b. Covariant 3D isotropic traveling-wave kernel F_iso^cov(w) = 2w^2 - (7/6)w + 7/24:")
    print(f"    F_iso^cov(0)={7/24:.6f}, min at w=7/24 is {F_min:.6f} (35/288 > 0), F_iso^cov(1)={9/8:.6f}")

    # 3c. Full 14x14 exact covariant traveling-wave Bloch matrix verification across Omega in [0.05, 10]
    q_bl, eps_bl = 300.0, 1e-3
    max_bl_err = 0.0
    print("3c. Full 14x14 exact covariant Bloch matrix verification at k=0.5, k_CPI=1.0:")
    for Om in [0.05, 0.3, C_S, 1.0, 2.0, 10.0]:
        eta = C_S / (Om * q_bl)
        row = []
        for deg in [0, 45, 90]:
            th = np.deg2rad(deg)
            meas = exact_covariant_bloch_traveling(0.5, th, 1.0, eta, q_bl, eps_bl)
            pred = master_formula_cov_lin(0.5, th, 1.0, Om)
            max_bl_err = max(max_bl_err, abs(meas - pred))
            row.append(f"th={deg:2d}: {meas:+.5f} ({pred:+.5f})")
        print(f"  Om={Om:6.3f} | " + " | ".join(row))
    print(f"  Max abs error across covariant Bloch matrix scan = {max_bl_err:.3e}")
    assert max_bl_err < 1.5e-3
    print("SUITE 3 PASSED.\n")


# =============================================================================
# SUITE 4: FULL COVARIANT 3D NONLINEAR RELATIVISTIC-FLUID FLOQUET MONODROMY
# =============================================================================
def exact_floquet_3d_nl_cov(k, theta, k_cpi, eta, q, eps, prescription='A',
                            N_modes=4, n_steps=300, use_exact_ME_solve=True):
    """
    Full covariant 3D Floquet monodromy solver over one exact nonlinear relativistic
    radiation-fluid acoustic period, keeping ALL O(v^2) terms in Ohm's law, CME current,
    and covariant Gauss-law charge-flow (2607.22816 Eq. 24 + J^0 = div E).
    """
    ns = np.arange(-N_modes, N_modes + 1)
    nM = len(ns)
    kx, kz = k * np.sin(theta), k * np.cos(theta)
    Kvec = np.stack([np.full(nM, kx), np.zeros(nM), kz + ns * q], axis=-1)
    Kmag = np.linalg.norm(Kvec, axis=-1)
    e1 = np.stack([(kz + ns * q) / Kmag, np.zeros(nM), -kx / Kmag], axis=-1)
    e2 = np.tile(np.array([0.0, 1.0, 0.0]), (nM, 1))
    Eb = np.stack([e1, e2], axis=1)
    curl_Eb = np.zeros((nM, 2, 3), dtype=complex)
    curl_Eb[:, 0, :] = 1j * Kmag[:, None] * e2
    curl_Eb[:, 1, :] = -1j * Kmag[:, None] * e1
    zhat = np.array([0.0, 0.0, 1.0])
    zxEb = np.cross(zhat[None, None, :], Eb)
    Eb_perp = Eb - Eb[:, :, 2:3] * zhat[None, None, :]
    G_v = -np.einsum('nai,mbi->namb', curl_Eb, zxEb)
    G_eta = np.einsum('nai,mbi->namb', curl_Eb, curl_Eb)
    G_cme = -np.einsum('nai,mbi->namb', curl_Eb, Eb)
    G_cme_perp = -np.einsum('nai,mbi->namb', curl_Eb, Eb_perp)

    dim = 2 * nM
    w_s = C_S * q
    T_ac = 2.0 * np.pi / w_s
    dt = T_ac / n_steps
    M = 64
    phi = np.arange(M) * 2.0 * np.pi / M
    diff = (ns[:, None] - ns[None, :]) % M

    km = np.fft.fftfreq(M, d=1.0 / M)
    dealias = np.abs(km) <= M // 3
    dphi = lambda f: np.fft.ifft(1j * km * np.fft.fft(f))
    filt = lambda f: np.fft.ifft(dealias * np.fft.fft(f))
    raw = 1.0 + eps * np.cos(phi)
    if prescription == 'A':
        Th0 = raw
        u0 = np.ones_like(phi)
    else:
        c0 = np.mean(raw ** 4) ** (-0.25)
        Th0 = c0 * raw
        u0 = np.ones_like(phi) / np.mean(Th0 ** 3)
    ev, Sv, q5v = Th0 ** 4, np.zeros_like(phi), (Th0 ** 3) * u0

    def prim(e_v, S_v, q5_v):
        v = 3.0 * S_v / (2.0 * e_v + np.sqrt(4.0 * e_v ** 2 - 3.0 * S_v ** 2))
        rho = e_v - S_v * v
        Th = rho ** 0.25
        u = q5_v * np.sqrt(1.0 - v ** 2) / (Th ** 3)
        return Th, v, u

    def frhs(e_v, S_v, q5_v):
        Th, v, _ = prim(e_v, S_v, q5_v)
        rho = Th ** 4
        return (filt(-q * dphi(S_v)).real,
                filt(-q * dphi(S_v * v + rho / 3.0)).real,
                filt(-q * dphi(q5_v * v)).real)

    fluid_states = [prim(ev, Sv, q5v)]
    dh = 0.5 * dt
    for _ in range(2 * n_steps):
        k1 = frhs(ev, Sv, q5v)
        k2 = frhs(ev + 0.5 * dh * k1[0], Sv + 0.5 * dh * k1[1], q5v + 0.5 * dh * k1[2])
        k3 = frhs(ev + 0.5 * dh * k2[0], Sv + 0.5 * dh * k2[1], q5v + 0.5 * dh * k2[2])
        k4 = frhs(ev + dh * k3[0], Sv + dh * k3[1], q5v + dh * k3[2])
        ev += (dh / 6.0) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        Sv += (dh / 6.0) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        q5v += (dh / 6.0) * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
        fluid_states.append(prim(ev, Sv, q5v))

    def build_L(hidx):
        Th, v, u = fluid_states[hidx]
        gam = 1.0 / np.sqrt(1.0 - v ** 2)
        if not use_exact_ME_solve:
            return (G_v * (np.fft.fft(v) / M)[diff][:, None, :, None]
                    + eta * G_eta * (np.fft.fft(1.0 / (gam * Th)) / M)[diff][:, None, :, None]
                    + eta * k_cpi * G_cme * (np.fft.fft(u) / M)[diff][:, None, :, None]
                    - eta * k_cpi * G_cme_perp * (np.fft.fft(u * (v ** 2)) / M)[diff][:, None, :, None]).reshape(dim, dim)
        # Exact 3*nM x 3*nM matrix inversion of covariant Eq. (24) + Gauss law J^0 = div E (NO O(eta) approx!)
        C_Thg = (np.fft.fft(Th * gam) / M)[diff]
        C_Thgv = (np.fft.fft(Th * gam * v) / M)[diff]
        C_Thug = (np.fft.fft(Th * u * gam) / M)[diff]
        C_Thugv = (np.fft.fft(Th * u * gam * v) / M)[diff]
        C_g2v = (np.fft.fft((gam ** 2) * v) / M)[diff]
        C_g2v2 = (np.fft.fft((gam ** 2) * (v ** 2)) / M)[diff]
        ME = np.zeros((nM, 3, nM, 3), dtype=complex)
        MB = np.zeros((nM, 3, nM, 2), dtype=complex)
        for i in range(3):
            ME[:, i, :, i] += (1.0 / eta) * C_Thg
        ME[:, 0, :, 1] += k_cpi * C_Thugv
        ME[:, 1, :, 0] -= k_cpi * C_Thugv
        for m in range(nM):
            ME[:, 2, m, 0] += C_g2v[:, m] * (1j * Kvec[m, 0])
            ME[:, 2, m, 2] += C_g2v[:, m] * (1j * Kvec[m, 2])
            for b in range(2):
                for i in range(3):
                    MB[m, i, m, b] += curl_Eb[m, b, i]
                MB[:, 2, m, b] += C_g2v2[:, m] * curl_Eb[m, b, 2]
                MB[:, 0, m, b] -= (1.0 / eta) * C_Thgv[:, m] * (-Eb[m, b, 1])
                MB[:, 1, m, b] -= (1.0 / eta) * C_Thgv[:, m] * (Eb[m, b, 0])
                for i in range(3):
                    MB[:, i, m, b] -= k_cpi * C_Thug[:, m] * Eb[m, b, i]
        E_of_B = np.linalg.solve(ME.reshape(3 * nM, 3 * nM), MB.reshape(3 * nM, 2 * nM)).reshape(nM, 3, nM, 2)
        return np.einsum('nai,nimb->namb', curl_Eb, E_of_B).reshape(dim, dim)

    Phi = np.eye(dim, dtype=complex)
    for step in range(n_steps):
        L0, L1, L2 = build_L(2 * step), build_L(2 * step + 1), build_L(2 * step + 2)
        K1 = L0 @ Phi
        K2 = L1 @ (Phi + 0.5 * dt * K1)
        K3 = L1 @ (Phi + 0.5 * dt * K2)
        K4 = L2 @ (Phi + dt * K3)
        Phi = Phi + (dt / 6.0) * (K1 + 2 * K2 + 2 * K3 + K4)
    gammas = np.log(np.abs(eigvals(Phi))) / T_ac
    g0 = eta * k * (k_cpi - k)
    idx = np.argmin(np.abs(gammas - g0))
    return (gammas[idx] - g0) / (eta * 0.5 * eps ** 2)


def suite_4_nl_floquet():
    print("=" * 78)
    print("SUITE 4: FULL COVARIANT 3D NONLINEAR FLUID FLOQUET MONODROMY (PRES A & B)")
    print("=" * 78)
    k, k_cpi, q, eta, eps = 0.5, 1.0, 4.0, 1e-4, 0.002
    for pres in ['A', 'B']:
        print(f"--- Prescription {pres} (k=0.5, k_CPI=1.0, q=4.0, eta=1e-4, eps=0.002; EXACT M_E solve) ---")
        vals = []
        for deg in [0, 30, 45, 60, 90]:
            th = np.deg2rad(deg)
            c2 = np.cos(th) ** 2
            meas = exact_floquet_3d_nl_cov(k, th, k_cpi, eta, q, eps, prescription=pres,
                                           N_modes=4, n_steps=300, use_exact_ME_solve=True)
            if pres == 'A':
                pred = 1.5 * (1.0 + c2) * k_cpi * k + (2.0 - 10.5 * c2) * (k ** 2)
            else:
                pred = (3.0 + 1.5 * c2) * k_cpi * k + (0.5 - 10.5 * c2) * (k ** 2)
            vals.append(meas)
            print(f"  theta={deg:2d} deg | meas={meas:+.6f} | theory={pred:+.6f} | err={meas-pred:+.2e}")
            assert abs(meas - pred) < 2e-4
        iso_meas = (vals[0] + 2.0 * vals[-1]) / 3.0
        iso_pred = (5.0 / 8.0) if pres == 'A' else 1.0
        print(f"  3D isotropic peak shift dg_max/(eta k_CPI^2 sig_T0^2): meas={iso_meas:+.6f} vs exact={iso_pred:+.6f} "
              f"(dg_max/g_max0 = {4.0*iso_meas:+.4f} * sig_T0^2)")
        assert abs(iso_meas - iso_pred) < 2e-4

    # Cross-check exact M_E solve vs O(eta) analytical pullback form at theta=0 and 90 (Pres B):
    m0_an = exact_floquet_3d_nl_cov(k, 0.0, k_cpi, eta, q, eps, 'B', use_exact_ME_solve=False)
    m90_an = exact_floquet_3d_nl_cov(k, 0.5 * np.pi, k_cpi, eta, q, eps, 'B', use_exact_ME_solve=False)
    print(f"  Cross-check O(eta) covariant form vs full M_E solve (Pres B): "
          f"th=0 {m0_an:+.6f}, th=90 {m90_an:+.6f}, iso/g0={4.0*(m0_an+2*m90_an)/3.0:+.5f}")
    assert abs(4.0 * (m0_an + 2.0 * m90_an) / 3.0 - 4.0) < 1e-3

    # Exact early-Universe ALSS & LS physical Omega values (exact covariant RS + NL Pres B shift):
    for label, etak in [("ALSS QED", 2.0 * ALPHA / (100.0 * np.pi)),
                        ("LS EW   ", (ALPHA ** 2) / (2.0 * np.pi))]:
        q_p = 4.0
        eta_p = etak / 100.0
        Om_p = C_S / (eta_p * q_p)
        m0 = 0.5 * exact_covariant_rs_traveling(0.5, 0.0, 1.0, eta_p, q_p) + 0.4375
        m90 = 0.5 * exact_covariant_rs_traveling(0.5, 0.5 * np.pi, 1.0, eta_p, q_p) + 0.4375
        iso_p = (m0 + 2.0 * m90) / 3.0
        print(f"  Exact physical {label} (Omega={Om_p:.3e}, Pres B, q=4k_CPI): "
              f"th=0:{m0:+.5f}, th=90:{m90:+.5f}, iso:{iso_p:+.5f} (asymptote +1.00000 -> +4.000*sig_T0^2)")
        assert abs(iso_p - 1.0) < 0.01
    print("SUITE 4 PASSED.\n")


# =============================================================================
# SUITE 5: FULL COVARIANT 1D NONLINEAR RELATIVISTIC CHIRAL MHD
# =============================================================================
def invert_1d(e, S, q5, chi2, include_rho5=True):
    disc = np.maximum(4.0 * e ** 2 - 3.0 * S ** 2, 1e-30)
    v = 3.0 * S / (2.0 * e + np.sqrt(disc))
    inv_g = np.sqrt(np.maximum(1.0 - v ** 2, 1e-30))
    gam = 1.0 / inv_g
    rho = e - S * v
    q5_r = q5 * inv_g
    if not include_rho5:
        Th = rho ** 0.25
        return Th, v, gam, q5_r / (Th ** 3), rho, q5_r
    X = np.sqrt(np.maximum(rho, 1e-30))
    q2 = chi2 * (q5_r ** 2)
    for _ in range(4):
        X = X - (X ** 3 - rho * X + q2) / (3.0 * X ** 2 - rho)
    Th = np.sqrt(np.maximum(X, 1e-30))
    return Th, v, gam, q5_r / (Th ** 3), rho, q5_r


def solve_single_mode_endpoint(E_tot, Q_tot, k, k_mu, chi2, include_rho5=True):
    Lambda_H = 3.0 * k_mu / (4.0 * chi2)
    Th = E_tot ** 0.25
    for _ in range(30):
        mu5 = k / (k_mu * Th)
        B2 = (k / Lambda_H) * (Q_tot - (Th ** 3) * mu5)
        rho_f = (Th ** 4) * (1.0 + chi2 * mu5 ** 2) if include_rho5 else Th ** 4
        res = rho_f + 0.5 * B2 - E_tot
        dTh = 1e-8
        mu5_2 = k / (k_mu * (Th + dTh))
        B2_2 = (k / Lambda_H) * (Q_tot - ((Th + dTh) ** 3) * mu5_2)
        rho_2 = ((Th + dTh) ** 4) * (1.0 + chi2 * mu5_2 ** 2) if include_rho5 else (Th + dTh) ** 4
        dres = (rho_2 + 0.5 * B2_2 - E_tot - res) / dTh
        Th -= res / dres
    mu5 = k / (k_mu * Th)
    B2 = (k / Lambda_H) * (Q_tot - (Th ** 3) * mu5)
    return Th, mu5, np.sqrt(max(B2, 0.0))


def run_1d_pde(g_star=5.5, mu5_0=0.05, kappa=0.5, k_mu=20.0, eta=0.25, nu=0.05, D5=0.05,
               q_ratio=4, eps=0.05, B_seed=1e-4, prescription='A', include_rho5=True,
               N=32, t_end=None, multimode=False):
    p = exact_chiral_params(g_star)
    chi2 = p['chi2']
    Lambda_H = 3.0 * k_mu / (4.0 * chi2)
    k_cpi = k_mu * mu5_0
    if not multimode:
        k_base = kappa * k_cpi
        q = q_ratio * k_base
    else:
        k_base = 0.2 * k_cpi
        q = 1.0 * k_cpi
    L = 2.0 * np.pi / k_base
    z = np.arange(N) * L / N
    kk = 2.0 * np.pi * np.fft.fftfreq(N, d=L / N)
    kr = 2.0 * np.pi * np.fft.rfftfreq(N, d=L / N)
    dealias = (np.abs(kk) <= (N // 3) * k_base + 1e-12).astype(float)
    dealias_r = (kr <= (N // 3) * k_base + 1e-12).astype(float)
    iK_r = 1j * kr
    db_mult = dealias * kk  # filt(-1j * dz(E)) = ifft(dealias * (-1j)*(1j*kk) * fft(E))
    J_mult = -kk            # 1j * dz(b) = ifft(1j * (1j*kk) * fft(b))

    if not multimode:
        b = B_seed * np.exp(-1j * k_base * z)
    else:
        b = np.zeros(N, dtype=complex)
        for j in range(1, 5):
            b += B_seed * np.exp(-1j * (j * k_base) * z + 1j * (0.7 * j ** 2))

    raw = 1.0 + eps * np.cos(q * z)
    if prescription == 'A':
        Th0 = raw
        mu5_init = np.full(N, mu5_0)
    else:
        e_target = 1.0 + (chi2 * mu5_0 ** 2 if include_rho5 else 0.0)
        c0 = np.mean(raw ** 4) ** (-0.25)
        u_s = mu5_0
        for _ in range(12):
            Th = c0 * raw
            u_s = mu5_0 / np.mean(Th ** 3)
            efac = 1.0 + (chi2 * u_s ** 2 if include_rho5 else 0.0)
            c0 = (e_target / (np.mean(raw ** 4) * efac)) ** 0.25
        Th0 = c0 * raw
        mu5_init = np.full(N, u_s)

    e = (Th0 ** 4) * (1.0 + (chi2 * mu5_init ** 2 if include_rho5 else 0.0))
    S = np.zeros(N, dtype=float)
    q5 = (Th0 ** 3) * mu5_init

    def invs(bv, ev, Sv, q5v):
        bf = np.fft.fft(bv) / N
        nz = np.abs(kk) > 1e-14
        H = -np.sum((np.abs(bf[nz]) ** 2) / kk[nz]).real
        return np.mean(ev) + 0.5 * np.mean(np.abs(bv) ** 2), np.mean(Sv), np.mean(q5v) + Lambda_H * H, H

    E0, P0, Q0, _ = invs(b, e, S, q5)
    S_ent0 = np.mean((4.0 / 3.0) * (Th0 ** 3) * (1.0 + 0.5 * chi2 * mu5_init ** 2))

    gamma0 = eta * (0.5 * k_cpi) ** 2 if multimode else eta * k_base * (k_cpi - k_base)
    if t_end is None:
        t_end = 22.0 / gamma0
    k_max = (N // 3) * k_base
    dt = min(0.22 * (L / N) / C_S, 0.16 / (max(eta, nu, D5) * k_max ** 2 + 1e-15), t_end / 400.0)
    n_steps = int(np.ceil(t_end / dt))
    dt = t_end / n_steps

    def rhs(bv, ev, Sv, q5v):
        Th, v, gam, mu5, rho, _ = invert_1d(ev, Sv, q5v, chi2, include_rho5)
        J = sfft.ifft(J_mult * sfft.fft(bv, workers=1), workers=1)
        dv_dmu5 = sfft.irfft(
            iK_r * sfft.rfft(np.stack((v, mu5), axis=0), axis=-1, workers=1),
            n=N, axis=-1, workers=1,
        )
        # Exact covariant 1D Ohm + CME inversion (2607.22816 Eq. 24):
        #   J = (Th/eta)*gam*(E + i*v*b) + k_mu*Th*mu5*gam*(b - i*v*E)
        E = (-1j * v * bv + eta * (J / (gam * Th) - k_mu * mu5 * bv)) / (1.0 - 1j * eta * k_mu * mu5 * v)
        visc = (4.0 / 3.0) * nu * rho * dv_dmu5[0]
        db = sfft.ifft(db_mult * sfft.fft(E, workers=1), workers=1)
        F_h = sfft.rfft(np.stack((
            Sv - v * visc,
            Sv * v + rho / 3.0 - visc,
            q5v * v - D5 * (Th * Th) * dv_dmu5[1],
            (J.conj() * E).real,
            (J.conj() * bv).imag,
            2.0 * Lambda_H * (E.conj() * bv).real,
        ), axis=0), axis=-1, workers=1)
        d_real = sfft.irfft(dealias_r * (-iK_r * F_h[:3] + F_h[3:]), n=N, axis=-1, workers=1)
        return db, d_real[0], d_real[1], d_real[2]

    bv, ev, Sv, q5v = b.copy(), e.copy(), S.copy(), q5.copy()
    for _ in range(n_steps):
        k1 = rhs(bv, ev, Sv, q5v)
        k2 = rhs(bv + 0.5 * dt * k1[0], ev + 0.5 * dt * k1[1], Sv + 0.5 * dt * k1[2], q5v + 0.5 * dt * k1[3])
        k3 = rhs(bv + 0.5 * dt * k2[0], ev + 0.5 * dt * k2[1], Sv + 0.5 * dt * k2[2], q5v + 0.5 * dt * k2[3])
        k4 = rhs(bv + dt * k3[0], ev + dt * k3[1], Sv + dt * k3[2], q5v + dt * k3[3])
        bv += (dt / 6.0) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        ev += (dt / 6.0) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        Sv += (dt / 6.0) * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
        q5v += (dt / 6.0) * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3])

    Th_f, v_f, gam_f, mu5_f, _, _ = invert_1d(ev, Sv, q5v, chi2, include_rho5)
    Ef, Pf, Qf, Hf = invs(bv, ev, Sv, q5v)
    S_entf = np.mean(gam_f * (4.0 / 3.0) * (Th_f ** 3) * (1.0 + 0.5 * chi2 * mu5_f ** 2))
    B_f = np.sqrt(np.mean(np.abs(bv) ** 2))
    k_eff_f = (B_f ** 2) / Hf if Hf > 1e-20 else 0.0
    bf = np.fft.fft(bv) / N
    E04_E06 = (abs(bf[-2]) ** 2) / (abs(bf[-3]) ** 2) if (multimode and abs(bf[-3]) > 1e-20) else 0.0
    out = dict(dE=abs(Ef - E0), dP=abs(Pf - P0), dQ=abs(Qf - Q0), dS=S_entf - S_ent0,
               Th_f=np.mean(Th_f), Th_std=np.std(Th_f), mu5_f=np.mean(mu5_f),
               B_f=B_f, H_f=Hf, k_eff_f=k_eff_f, E04_E06=E04_E06)
    if not multimode:
        Th_an, mu5_an, B_an = solve_single_mode_endpoint(E0, Q0, k_base, k_mu, chi2, include_rho5)
        out.update(Th_an=Th_an, B_an=B_an)
    return out


def _run_5a_worker(args):
    eps_a, pres_a, inc_rho5, N_a = args
    return run_1d_pde(eps=eps_a, prescription=pres_a, include_rho5=inc_rho5, N=N_a)


def _run_5c_worker(args):
    eps_m, N_m = args
    return (eps_m, N_m, run_1d_pde(
        g_star=5.5, mu5_0=0.05, kappa=0.5, k_mu=20.0, eta=0.06, nu=0.003, D5=0.001,
        eps=eps_m, B_seed=1e-4, prescription='B', include_rho5=True,
        N=N_m, t_end=450.0, multimode=True
    ))


def suite_5_1d_nonlinear():
    print("=" * 78)
    print("SUITE 5: FULL COVARIANT 1D NONLINEAR CHIRAL MHD (EOS, BATH, & MULTIMODE)")
    print("=" * 78)
    B_fixed = np.sqrt((20.0 / (np.pi ** 2 * 5.5)) * (0.05 ** 2) * 0.25 + 1e-8)
    dTh_alss = (15.0 / (4.0 * np.pi ** 2 * 5.5)) * (0.05 ** 2) * 0.5 * (1.0 + 0.5 / 3.0)
    print(f"5a. Single-mode ALSS QED (g*=5.5, mu5_0=0.05, kappa=0.5, B_seed=1e-4): B_fixedT={B_fixed:.8f}, ALSS dTh={dTh_alss:+.8f}")

    jobs_5a = [(0.0, 'A', True, 32), (0.05, 'A', True, 32), (0.05, 'A', True, 48),
               (0.05, 'B', True, 32), (0.0, 'A', False, 32)]
    jobs_5c = [(0.0, 96), (0.06, 64), (0.06, 96), (0.10, 96)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        futs_5a = [ex.submit(_run_5a_worker, j) for j in jobs_5a]
        futs_5c = [ex.submit(_run_5c_worker, j) for j in jobs_5c]
        r_ex_0, r_ex_A, r_ex_A48, r_ex_B, r_no_0 = [f.result() for f in futs_5a]
        res_5c = [f.result() for f in futs_5c]

    for tag, r in [("Exact EOS, eps=0.00 (N=32)", r_ex_0),
                   ("Exact EOS, Pres A eps=0.05 (N=32)", r_ex_A),
                   ("Exact EOS, Pres A eps=0.05 (N=48)", r_ex_A48),
                   ("Exact EOS, Pres B eps=0.05 (N=32)", r_ex_B),
                   ("Incomplete EOS (rho5=0), eps=0.00", r_no_0)]:
        dB_rel = (r['B_f'] - B_fixed) / B_fixed
        print(f"  {tag:34s} | dTh={r['Th_f']-1:+.8f} (an={r['Th_an']-1:+.8f}) | "
              f"B_f={r['B_f']:.8f} (an={r['B_an']:.8f}, vs fixedT {dB_rel:+.5%}) | "
              f"dS={r['dS']:+.2e} | dE={r['dE']:.1e}, dQ={r['dQ']:.1e}")
        assert abs(r['B_f'] - r['B_an']) < 1e-7
        assert r['dE'] < 1e-11 and r['dQ'] < 1e-11

    assert r_ex_0['Th_f'] - 1.0 > 0 and r_ex_0['dS'] > 0 and r_ex_0['B_f'] < B_fixed
    assert r_no_0['Th_f'] - 1.0 < 0 and r_no_0['dS'] < 0 and r_no_0['B_f'] > B_fixed
    assert abs(r_ex_A['B_f'] - r_ex_A48['B_f']) < 1e-9
    print(f"  Grid convergence (N=32 -> N=48): |dB_f| = {abs(r_ex_A['B_f']-r_ex_A48['B_f']):.2e}")

    print("5b. Equipartitioned traveling acoustic bath saturation reversal (ALSS g*=5.5, mu5=0.01, eps=0.04):")
    p_alss = exact_chiral_params(5.5)
    mu5_t, eps_t = 0.01, 0.04
    sig_rms2 = 0.5 * eps_t ** 2
    M = 512
    z = np.arange(M) * 2.0 * np.pi / M
    Th_tr = 1.0 + eps_t * np.cos(z)
    v_tr = np.sqrt(3.0) * eps_t * np.cos(z)
    gam_tr = 1.0 / np.sqrt(1.0 - v_tr ** 2)
    E_tr = np.mean((Th_tr ** 4) * (1.0 + p_alss['chi2'] * mu5_t ** 2) * (3.0 + v_tr ** 2) / (3.0 * (1.0 - v_tr ** 2)))
    Q_tr = np.mean(gam_tr * (Th_tr ** 3) * mu5_t)
    E_u, Q_u = 1.0 + p_alss['chi2'] * mu5_t ** 2, mu5_t
    for kap in [0.50, 0.85, 0.90, 0.95]:
        _, _, Bu = solve_single_mode_endpoint(E_u, Q_u, kap * mu5_t, 1.0, p_alss['chi2'], True)
        _, _, Bt = solve_single_mode_endpoint(E_tr, Q_tr, kap * mu5_t, 1.0, p_alss['chi2'], True)
        dB_num = (Bt - Bu) / (Bu * sig_rms2)
        dB_th = (4.5 - 5.0 * kap) / (2.0 * (1.0 - kap))
        print(f"  kappa={kap:.2f} | (dB/B)/sig_rms^2 = {dB_num:+.5f} | theory = {dB_th:+.5f}")
        assert abs(dB_num - dB_th) < 0.05

    print("5c. Resolved 1D multi-mode CPI saturation (k=0.2,0.4,0.6,0.8, q=1.0, Pres B, exact covariant):")
    mm = {(eps_m, N_m): r for eps_m, N_m, r in res_5c}
    for eps_m, N_m in jobs_5c:
        r = mm[(eps_m, N_m)]
        print(f"  eps={eps_m:.2f}, N={N_m:2d} | B_f={r['B_f']:.7f} | k_eff={r['k_eff_f']:.6f} | "
              f"H_f={r['H_f']:.7f} | E(0.4)/E(0.6)={r['E04_E06']:.5f} | dE={r['dE']:.1e}, dQ={r['dQ']:.1e}")
        assert r['dE'] < 1e-10 and r['dQ'] < 1e-9
    assert mm[(0.10, 96)]['k_eff_f'] < mm[(0.06, 96)]['k_eff_f'] < mm[(0.0, 96)]['k_eff_f']
    assert mm[(0.10, 96)]['H_f'] > mm[(0.06, 96)]['H_f'] > mm[(0.0, 96)]['H_f']
    assert mm[(0.10, 96)]['B_f'] > mm[(0.06, 96)]['B_f'] > mm[(0.0, 96)]['B_f']
    assert mm[(0.10, 96)]['E04_E06'] > mm[(0.06, 96)]['E04_E06'] > mm[(0.0, 96)]['E04_E06']
    conv_5c = abs(mm[(0.06, 96)]['B_f'] - mm[(0.06, 64)]['B_f'])
    print(f"  Grid convergence at eps=0.06 (N=64 -> N=96): |dB_f|={conv_5c:.2e}, "
          f"|dk_eff|={abs(mm[(0.06, 96)]['k_eff_f']-mm[(0.06, 64)]['k_eff_f']):.2e}")
    assert conv_5c < 1e-5
    print("SUITE 5 PASSED.\n")


# =============================================================================
# SUITE 6: FULL COVARIANT 2.5D NONLINEAR CHIRAL MHD (ALL 6 CURRENTS + OHMIC EQ. 3)
# =============================================================================
class ChiralMHD25D:
    """
    Full covariant Darwin / Helmholtz-split 2.5D pseudo-spectral conservative solver
    for non-uniform-T0 relativistic chiral MHD:
      - Exact covariant electric current (2607.22816 Eq. 24) with gamma factors,
        -v x E in CME, charge-flow, and CVE (with omega' = omega + v x d_tau v);
      - Exact Gauss-law longitudinal field div(E'_L) = J'^0 - <J'^0>;
      - Exact transverse Ampere law P_T[J'(E'_T + E'_L)] = curl(B');
      - Exact electric-charge equation (Eq. 3) INCLUDING the FULL ohmic current via -div(J');
      - Exact axial-charge equation (Eq. 4) INCLUDING d_tau(gam^2 Th^2 omega.v), v x d_tau v,
        CSE, CESE, and AVE;
      - Exact relativistic radiation + chiral EOS and covariant Lorentz force J'^0 E' + J' x B'.
    """
    def __init__(self, Nx, Nz, Lx, Lz, g_star=5.5, k_mu=20.0, eta=0.06, nu=0.0025,
                 D5=0.002, D_el=0.002,
                 enable_cflow=True, enable_cve=True, enable_ave=True,
                 enable_cse_cme_q=True, enable_cese=True, enable_ave_gamma2=True,
                 solve_tol=1e-11, max_iter=20):
        self.Nx, self.Nz, self.Lx, self.Lz = Nx, Nz, Lx, Lz
        p = exact_chiral_params(g_star)
        self.g_star, self.C5, self.C_flow, self.C_omega, self.chi2 = (
            g_star, p['C5'], p['C_flow'], p['C_omega'], p['chi2']
        )
        self.k_mu = k_mu
        self.Lambda_H = 3.0 * k_mu / (4.0 * self.chi2)
        self.C_CESE = 6.0 * self.C5 / (np.pi ** 2 * k_mu * eta)
        self.eta, self.nu, self.D5, self.D_el = eta, nu, D5, D_el
        self.enable_cflow = enable_cflow
        self.enable_cve = enable_cve
        self.enable_ave = enable_ave
        self.enable_cse_cme_q = enable_cse_cme_q
        self.enable_cese = enable_cese
        self.enable_ave_gamma2 = enable_ave_gamma2
        self.solve_tol = solve_tol
        self.max_iter = max_iter

        x = np.arange(Nx) * Lx / Nx
        z = np.arange(Nz) * Lz / Nz
        self.X, self.Z = np.meshgrid(x, z, indexing='ij')
        kx_1d = 2.0 * np.pi * np.fft.fftfreq(Nx, d=Lx / Nx)
        kz_1d = 2.0 * np.pi * np.fft.rfftfreq(Nz, d=Lz / Nz)
        self.KX, self.KZ = np.meshgrid(kx_1d, kz_1d, indexing='ij')
        self.iKX = 1j * self.KX
        self.iKZ = 1j * self.KZ
        self.K2 = self.KX ** 2 + self.KZ ** 2
        self.invK2 = np.where(self.K2 > 1e-14, 1.0 / np.where(self.K2 > 1e-14, self.K2, 1.0), 0.0)
        self.non_nyq = np.ones_like(self.KX)
        if Nx % 2 == 0:
            self.non_nyq[Nx // 2, :] = 0.0
            self.iKX[Nx // 2, :] = 0.0
        if Nz % 2 == 0:
            self.non_nyq[:, Nz // 2] = 0.0
            self.iKZ[:, Nz // 2] = 0.0
        self.dealias = ((np.abs(self.KX) <= (Nx // 3) * (2.0 * np.pi / Lx) + 1e-12) &
                        (np.abs(self.KZ) <= (Nz // 3) * (2.0 * np.pi / Lz) + 1e-12)).astype(float)
        self._ET_cache = None

    def rfft(self, f): return sfft.rfft2(f, axes=(-2, -1), workers=1)
    def irfft(self, fh): return sfft.irfft2(fh, s=(self.Nx, self.Nz), axes=(-2, -1), workers=1)

    def proj_T_xz(self, Fx, Fz):
        Fh = self.rfft(np.stack((Fx, Fz), axis=0)) * self.non_nyq
        kd = (self.KX * Fh[0] + self.KZ * Fh[1]) * self.invK2
        Fh[0] -= self.KX * kd
        Fh[1] -= self.KZ * kd
        out = self.irfft(Fh)
        return out[0], out[1]

    def solve_EL(self, J0):
        J0h = self.rfft(J0)
        EL = self.irfft(np.stack((-self.iKX * J0h * self.invK2, -self.iKZ * J0h * self.invK2), axis=0))
        return EL[0], EL[1]

    def solve_fields(self, state):
        Bx, By, Bz, e, Sx, Sy, Sz, q_el_tot, q5_tot = state
        S2 = Sx * Sx + Sy * Sy + Sz * Sz
        D = np.sqrt(np.maximum(4.0 * e * e - 3.0 * S2, 1e-30))
        denom = 2.0 * e + D
        fac = 3.0 / denom
        vx, vy, vz = fac * Sx, fac * Sy, fac * Sz
        v2 = vx * vx + vy * vy + vz * vz
        inv_g = np.sqrt(np.maximum(1.0 - v2, 1e-30))
        gam = 1.0 / inv_g
        rho = e - (Sx * vx + Sy * vy + Sz * vz)

        J0 = (self.k_mu / self.C5) * q_el_tot
        spec = self.rfft(np.stack((Bx, By, Bz, vx, vy, vz, J0), axis=0))
        Bh, vh, J0h = spec[:3], spec[3:6], spec[6]

        deriv_h = np.empty((11, self.Nx, self.Nz // 2 + 1), dtype=complex)
        deriv_h[0] = -self.iKZ * Bh[1]
        deriv_h[1] = self.iKZ * Bh[0] - self.iKX * Bh[2]
        deriv_h[2] = self.iKX * Bh[1]
        deriv_h[3:6] = self.iKX * vh
        deriv_h[6:9] = self.iKZ * vh
        deriv_h[9] = -self.iKX * J0h * self.invK2
        deriv_h[10] = -self.iKZ * J0h * self.invK2
        d_out = self.irfft(deriv_h)
        JTx, JTy, JTz = d_out[0], d_out[1], d_out[2]
        dvx_dx, dvy_dx, dvz_dx = d_out[3], d_out[4], d_out[5]
        dvx_dz, dvy_dz, dvz_dz = d_out[6], d_out[7], d_out[8]
        ELx, ELz = d_out[9], d_out[10]
        wx, wy, wz = -dvy_dz, dvx_dz - dvz_dx, dvy_dx

        div_v = dvx_dx + dvz_dz
        fv = 2.0 * self.nu * rho
        Pixx = fv * (dvx_dx - div_v / 3.0)
        Pizz = fv * (dvz_dz - div_v / 3.0)
        Pixz = fv * 0.5 * (dvx_dz + dvz_dx)
        Pixy = fv * 0.5 * dvy_dx
        Pizy = fv * 0.5 * dvy_dz
        vPix = Pixx * vx + Pixy * vy + Pixz * vz
        vPiz = Pixz * vx + Pizy * vy + Pizz * vz
        p_fl = rho / 3.0
        fl_h = self.rfft(np.stack((
            Sx - vPix, Sx * vx + p_fl - Pixx, Sy * vx - Pixy, Sz * vx - Pixz,
            Sz - vPiz, Sx * vz - Pixz, Sy * vz - Pizy, Sz * vz + p_fl - Pizz
        ), axis=0))
        div_fl = self.irfft(self.iKX * fl_h[:4] + self.iKZ * fl_h[4:])
        de_fl, dSx_fl, dSy_fl, dSz_fl = -div_fl[0], -div_fl[1], -div_fl[2], -div_fl[3]

        wdotv = wx * vx + wy * vy + wz * vz
        vdotB = vx * Bx + vy * By + vz * Bz
        vxBx, vxBy, vxBz = vy * Bz - vz * By, vz * Bx - vx * Bz, vx * By - vy * Bx

        q5r0 = q5_tot * inv_g
        X = np.sqrt(np.maximum(rho, 1e-30))
        for _ in range(2):
            X = X - (X ** 3 - rho * X + self.chi2 * q5r0 * q5r0) / (3.0 * X * X - rho)
        Th = np.sqrt(np.maximum(X, 1e-30))
        mu5 = q5r0 / (Th ** 3)
        mu = np.zeros_like(Th)

        if self._ET_cache is not None and self._ET_cache[0].shape == Bx.shape:
            ETx, ETy, ETz = self._ET_cache[0].copy(), self._ET_cache[1].copy(), self._ET_cache[2].copy()
        else:
            ETx, ETz = self.proj_T_xz(
                -vxBx + (self.eta / (gam * Th)) * JTx - self.eta * self.k_mu * mu5 * Bx,
                -vxBz + (self.eta / (gam * Th)) * JTz - self.eta * self.k_mu * mu5 * Bz,
            )
            ETy = -vxBy + (self.eta / (gam * Th)) * JTy - self.eta * self.k_mu * mu5 * By

        wpx, wpy, wpz = wx.copy(), wy.copy(), wz.copy()
        ave_pref = np.pi ** 2 * self.C_omega / (6.0 * self.k_mu)
        g_ave = (gam * gam) if self.enable_ave_gamma2 else np.ones_like(gam)
        inv_d2 = 3.0 / (denom * denom)
        pf0 = self.eta / np.mean(gam * Th)

        for _ in range(self.max_iter):
            Ex, Ey, Ez = ETx + ELx, ETy, ETz + ELz
            vdotE = vx * Ex + vy * Ey + vz * Ez
            vxEx, vxEy, vxEz = vy * Ez - vz * Ey, vz * Ex - vx * Ez, vx * Ey - vy * Ex

            c_ohm = (Th / self.eta) * gam
            c_cme = self.k_mu * Th * mu5 * gam
            Jx = c_ohm * (Ex - vdotE * vx + vxBx) + c_cme * (Bx - vdotB * vx - vxEx)
            Jy = c_ohm * (Ey - vdotE * vy + vxBy) + c_cme * (By - vdotB * vy - vxEy)
            Jz = c_ohm * (Ez - vdotE * vz + vxBz) + c_cme * (Bz - vdotB * vz - vxEz)
            if self.enable_cflow:
                Jx += J0 * vx; Jy += J0 * vy; Jz += J0 * vz
            else:
                Jx += c_ohm * vdotE * vx + c_cme * vdotB * vx
                Jy += c_ohm * vdotE * vy + c_cme * vdotB * vy
                Jz += c_ohm * vdotE * vz + c_cme * vdotB * vz
            if self.enable_cve:
                c_cve = (self.C_omega / self.C5) * (gam * gam) * (Th * Th) * mu * mu5
                Jx += c_cve * (wpx - wdotv * vx)
                Jy += c_cve * (wpy - wdotv * vy)
                Jz += c_cve * (wpz - wdotv * vz)

            Rx, Rz = self.proj_T_xz(JTx - Jx, JTz - Jz)
            Ry = JTy - Jy
            res_eta = max(np.max(np.abs(Rx)), np.max(np.abs(Ry)), np.max(np.abs(Rz))) * self.eta
            ETx += pf0 * Rx; ETy += pf0 * Ry; ETz += pf0 * Rz

            vdotJ = vx * Jx + vy * Jy + vz * Jz
            rho_el_p = gam * (J0 - vdotJ) if self.enable_cflow else J0 * inv_g
            mu_r = (self.C5 / self.k_mu) * rho_el_p
            mu_est = mu_r / (Th ** 3)

            q5_extra = np.zeros_like(q5_tot)
            if self.enable_cese:
                q5_extra += self.C_CESE * gam * Th * mu_est * mu5 * vdotE
            if self.enable_cse_cme_q:
                q5_extra += self.C5 * gam * Th * mu_est * vdotB
            if self.enable_ave:
                q5_extra += ave_pref * g_ave * (Th * Th) * (
                    1.0 + 3.0 * (mu_est * mu_est + mu5 * mu5) / (np.pi ** 2)
                ) * wdotv
            q5_r = (q5_tot - q5_extra) * inv_g
            Q2 = mu_r * mu_r + q5_r * q5_r
            X = Th * Th
            for _ in range(2):
                X = X - (X ** 3 - rho * X + self.chi2 * Q2) / (3.0 * X * X - rho)
            Th_new = np.sqrt(np.maximum(X, 1e-30))
            invTh3 = 1.0 / (Th_new ** 3)
            mu5_new, mu_new = q5_r * invTh3, mu_r * invTh3

            if self.enable_cve:
                de_i = de_fl + (Ex * Jx + Ey * Jy + Ez * Jz)
                dSx_i = dSx_fl + J0 * Ex + (Jy * Bz - Jz * By)
                dSy_i = dSy_fl + J0 * Ey + (Jz * Bx - Jx * Bz)
                dSz_i = dSz_fl + J0 * Ez + (Jx * By - Jy * Bx)
                dS2 = 2.0 * (Sx * dSx_i + Sy * dSy_i + Sz * dSz_i)
                ddenom = 2.0 * de_i + (8.0 * e * de_i - 3.0 * dS2) / (2.0 * D)
                dvx_dt = (dSx_i * denom - Sx * ddenom) * inv_d2
                dvy_dt = (dSy_i * denom - Sy * ddenom) * inv_d2
                dvz_dt = (dSz_i * denom - Sz * ddenom) * inv_d2
                wpx = wx + (vy * dvz_dt - vz * dvy_dt)
                wpy = wy + (vz * dvx_dt - vx * dvz_dt)
                wpz = wz + (vx * dvy_dt - vy * dvx_dt)

            dprim = max(np.max(np.abs(Th_new - Th)), np.max(np.abs(mu_new - mu)), np.max(np.abs(mu5_new - mu5)))
            Th, mu, mu5 = Th_new, mu_new, mu5_new
            if res_eta < self.solve_tol and dprim < self.solve_tol:
                break

        self._ET_cache = (ETx.copy(), ETy.copy(), ETz.copy())
        if not self.enable_cve:
            Ex, Ey, Ez = ETx + ELx, ETy, ETz + ELz
            vdotE = vx * Ex + vy * Ey + vz * Ez
            vxEx, vxEy, vxEz = vy * Ez - vz * Ey, vz * Ex - vx * Ez, vx * Ey - vy * Ex
            c_ohm = (Th / self.eta) * gam
            c_cme = self.k_mu * Th * mu5 * gam
            Jx = c_ohm * (Ex - vdotE * vx + vxBx) + c_cme * (Bx - vdotB * vx - vxEx)
            Jy = c_ohm * (Ey - vdotE * vy + vxBy) + c_cme * (By - vdotB * vy - vxEy)
            Jz = c_ohm * (Ez - vdotE * vz + vxBz) + c_cme * (Bz - vdotB * vz - vxEz)
            if self.enable_cflow:
                Jx += J0 * vx; Jy += J0 * vy; Jz += J0 * vz
            else:
                Jx += c_ohm * vdotE * vx + c_cme * vdotB * vx
                Jy += c_ohm * vdotE * vy + c_cme * vdotB * vy
                Jz += c_ohm * vdotE * vz + c_cme * vdotB * vz
            de = de_fl + (Ex * Jx + Ey * Jy + Ez * Jz)
            dSx = dSx_fl + J0 * Ex + (Jy * Bz - Jz * By)
            dSy = dSy_fl + J0 * Ey + (Jz * Bx - Jx * Bz)
            dSz = dSz_fl + J0 * Ez + (Jx * By - Jy * Bx)
            dS2 = 2.0 * (Sx * dSx + Sy * dSy + Sz * dSz)
            ddenom = 2.0 * de + (8.0 * e * de - 3.0 * dS2) / (2.0 * D)
            dvx_dt = (dSx * denom - Sx * ddenom) * inv_d2
            dvy_dt = (dSy * denom - Sy * ddenom) * inv_d2
            dvz_dt = (dSz * denom - Sz * ddenom) * inv_d2
            wpx = wx + (vy * dvz_dt - vz * dvy_dt)
            wpy = wy + (vz * dvx_dt - vx * dvz_dt)
            wpz = wz + (vx * dvy_dt - vy * dvx_dt)
        else:
            de, dSx, dSy, dSz = de_i, dSx_i, dSy_i, dSz_i

        return dict(Th=Th, vx=vx, vy=vy, vz=vz, gam=gam, rho=rho, mu=mu, mu5=mu5,
                    Ex=Ex, Ey=Ey, Ez=Ez, Jx=Jx, Jy=Jy, Jz=Jz, J0=J0,
                    wpx=wpx, wpy=wpy, wpz=wpz, de=de, dSx=dSx, dSy=dSy, dSz=dSz)

    def rhs(self, state):
        Bx, By, Bz, e, Sx, Sy, Sz, q_el_tot, q5_tot = state
        f = self.solve_fields(state)
        Th, vx, vy, vz, gam, mu, mu5 = f['Th'], f['vx'], f['vy'], f['vz'], f['gam'], f['mu'], f['mu5']
        Ex, Ey, Ez = f['Ex'], f['Ey'], f['Ez']
        Jx, Jy, Jz = f['Jx'], f['Jy'], f['Jz']
        wpx, wpy, wpz = f['wpx'], f['wpy'], f['wpz']

        spec = self.rfft(np.stack((Ex, Ey, Ez, mu, mu5), axis=0))
        Eh, muh, mu5h = spec[:3], spec[3], spec[4]
        out_h = np.empty((7, self.Nx, self.Nz // 2 + 1), dtype=complex)
        out_h[0] = self.iKZ * Eh[1]
        out_h[1] = self.iKX * Eh[2] - self.iKZ * Eh[0]
        out_h[2] = -self.iKX * Eh[1]
        out_h[3] = self.iKX * muh
        out_h[4] = self.iKZ * muh
        out_h[5] = self.iKX * mu5h
        out_h[6] = self.iKZ * mu5h
        out = self.irfft(out_h)
        dBx, dBy, dBz = out[0], out[1], out[2]
        dmu_dx, dmu_dz, dmu5_dx, dmu5_dz = out[3], out[4], out[5], out[6]

        Th2 = Th * Th
        # Exact Eq. (3) INCLUDING the FULL ohmic current inside J'!
        jel_x = (self.C5 / self.k_mu) * Jx - self.D_el * Th2 * dmu_dx
        jel_z = (self.C5 / self.k_mu) * Jz - self.D_el * Th2 * dmu_dz

        vxBx, vxBz = vy * Bz - vz * By, vx * By - vy * Bx
        vxEx, vxEz = vy * Ez - vz * Ey, vx * Ey - vy * Ex
        q5_flow = gam * (Th ** 3) * mu5
        j5_x = q5_flow * vx - self.D5 * Th2 * dmu5_dx
        j5_z = q5_flow * vz - self.D5 * Th2 * dmu5_dz
        if self.enable_cese:
            j5_x += self.C_CESE * gam * Th * mu * mu5 * (Ex + vxBx)
            j5_z += self.C_CESE * gam * Th * mu * mu5 * (Ez + vxBz)
        if self.enable_cse_cme_q:
            j5_x += self.C5 * gam * Th * mu * (Bx - vxEx)
            j5_z += self.C5 * gam * Th * mu * (Bz - vxEz)
        if self.enable_ave:
            g_ave = (gam * gam) if self.enable_ave_gamma2 else np.ones_like(gam)
            ac = (np.pi ** 2 * self.C_omega / (6.0 * self.k_mu)) * g_ave * Th2 * (
                1.0 + 3.0 * (mu * mu + mu5 * mu5) / (np.pi ** 2)
            )
            j5_x += ac * wpx
            j5_z += ac * wpz

        jh = self.rfft(np.stack((jel_x, j5_x, jel_z, j5_z), axis=0))
        div_q = self.irfft(self.iKX * jh[:2] + self.iKZ * jh[2:])
        dq_el_tot = -div_q[0]
        dq5_tot = -div_q[1] + 2.0 * self.Lambda_H * (Ex * Bx + Ey * By + Ez * Bz)

        arr = np.stack((dBx, dBy, dBz, f['de'], f['dSx'], f['dSy'], f['dSz'], dq_el_tot, dq5_tot), axis=0)
        arr = self.irfft(self.dealias * self.rfft(arr))
        return tuple(arr[i] for i in range(9))

    def step_rk4(self, state, dt):
        k1 = self.rhs(state)
        k2 = self.rhs(tuple(s + 0.5 * dt * a for s, a in zip(state, k1)))
        k3 = self.rhs(tuple(s + 0.5 * dt * a for s, a in zip(state, k2)))
        k4 = self.rhs(tuple(s + dt * a for s, a in zip(state, k3)))
        return tuple(s + (dt / 6.0) * (a1 + 2.0 * a2 + 2.0 * a3 + a4)
                     for s, a1, a2, a3, a4 in zip(state, k1, k2, k3, k4))

    def invariants(self, state):
        Bx, By, Bz, e, Sx, Sy, Sz, q_el_tot, q5_tot = state
        Bh = self.rfft(np.stack((Bx, By, Bz), axis=0))
        Ah = np.empty_like(Bh)
        Ah[0] = -self.iKZ * Bh[1] * self.invK2
        Ah[1] = (self.iKZ * Bh[0] - self.iKX * Bh[2]) * self.invK2
        Ah[2] = self.iKX * Bh[1] * self.invK2
        A = self.irfft(Ah)
        H_mag = np.mean(A[0] * Bx + A[1] * By + A[2] * Bz)
        E_B = 0.5 * np.mean(Bx * Bx + By * By + Bz * Bz)
        ELx, ELz = self.solve_EL((self.k_mu / self.C5) * q_el_tot)
        E_EL = 0.5 * np.mean(ELx * ELx + ELz * ELz)
        divB = self.irfft(self.iKX * Bh[0] + self.iKZ * Bh[2])
        return dict(E_tot=np.mean(e) + E_B + E_EL, B_rms=np.sqrt(2.0 * E_B), E_EL=E_EL,
                    H_mag=H_mag, Q_tot=np.mean(q5_tot) + self.Lambda_H * H_mag,
                    Q_el=np.mean(q_el_tot), divB=np.sqrt(np.mean(divB * divB)))


def make_helical_mode_25d(sim, kx, kz, B0):
    k = np.hypot(kx, kz)
    arg = kx * sim.X + kz * sim.Z
    c, s = np.cos(arg), np.sin(arg)
    return B0 * (kz / k) * c, -B0 * s, B0 * (-kx / k) * c


def _run_6a_worker(args):
    cname, c2 = args
    k_cpi, k_mode, q_mode, mu5_0 = 1.0, 0.5, 1.0, 0.05
    L = 2.0 * np.pi / k_mode
    eps_lin, eta_lin = 0.002, 0.02
    sig2_lin = 0.5 * eps_lin ** 2
    g0 = eta_lin * k_mode * (k_cpi - k_mode)
    Om_lin = C_S / (eta_lin * q_mode)
    T_ac = 2.0 * np.pi / (C_S * q_mode)
    N = 24
    sim = ChiralMHD25D(N, N, L, L, g_star=5.5, k_mu=20.0, eta=eta_lin, nu=0.0, D5=0.0, D_el=0.0,
                       enable_cflow=True, enable_cve=False, enable_ave=False,
                       enable_cse_cme_q=False, enable_cese=False)
    raw = (1.0 + eps_lin * np.cos(q_mode * sim.Z) if cname != "iso2d"
           else 1.0 + (eps_lin / np.sqrt(2.0)) * (np.cos(q_mode * sim.X) + np.cos(q_mode * sim.Z)))
    e_target = 1.0 + sim.chi2 * mu5_0 ** 2
    c0 = np.mean(raw ** 4) ** (-0.25)
    u_s = mu5_0
    for _ in range(10):
        Th = c0 * raw
        u_s = mu5_0 / np.mean(Th ** 3)
        c0 = (e_target / (np.mean(raw ** 4) * (1.0 + sim.chi2 * u_s ** 2))) ** 0.25
    Th0 = c0 * raw
    mu5_init = np.full_like(sim.X, u_s)
    B0 = 1e-5
    if cname == "theta0":
        Zbar = sim.Z + (3.0 * eps_lin / q_mode) * np.sin(q_mode * sim.Z)
        Ax, Ay, Az = (B0 / k_mode) * np.cos(k_mode * Zbar), -(B0 / k_mode) * np.sin(k_mode * Zbar), np.zeros_like(sim.X)
    elif cname == "theta90":
        gz = (Th0 ** 3) / np.mean(Th0 ** 3)
        Ax, Ay, Az = np.zeros_like(sim.X), -(B0 / k_mode) * np.sin(k_mode * sim.X), -gz * (B0 / k_mode) * np.cos(k_mode * sim.X)
    else:
        e2 = eps_lin / np.sqrt(2.0)
        Zbar = sim.Z + (3.0 * e2 / q_mode) * np.sin(q_mode * sim.Z)
        gx = 1.0 + 3.0 * e2 * np.cos(q_mode * sim.X)
        Ax, Ay, Az = gx * (B0 / k_mode) * np.cos(k_mode * Zbar), -(B0 / k_mode) * np.sin(k_mode * Zbar), np.zeros_like(sim.X)
    Ah = sim.rfft(np.stack((Ax, Ay, Az), axis=0))
    Bh = np.empty_like(Ah)
    Bh[0] = -sim.iKZ * Ah[1]
    Bh[1] = sim.iKZ * Ah[0] - sim.iKX * Ah[2]
    Bh[2] = sim.iKX * Ah[1]
    B_init = sim.irfft(Bh)
    z0 = np.zeros_like(sim.X)
    state = (B_init[0], B_init[1], B_init[2], (Th0 ** 4) * (1.0 + sim.chi2 * mu5_init ** 2),
             z0.copy(), z0.copy(), z0.copy(), z0.copy(), (Th0 ** 3) * mu5_init)
    dt_max = min(0.18 * (L / N) / C_S, 1.5 * eta_lin)
    steps_per = int(np.ceil(T_ac / dt_max))
    dt = T_ac / steps_per
    amps = []
    for per in range(3):
        Bxh = np.fft.fft2(state[0]) / (N * N)
        Byh = np.fft.fft2(state[1]) / (N * N)
        Bzh = np.fft.fft2(state[2]) / (N * N)
        i_m, j_m = (1, 0) if cname == "theta90" else (0, 1)
        amps.append(np.sqrt(2.0 * (abs(Bxh[i_m, j_m]) ** 2 + abs(Byh[i_m, j_m]) ** 2 + abs(Bzh[i_m, j_m]) ** 2)))
        if per < 2:
            for _ in range(steps_per):
                state = sim.step_rk4(state, dt)
    gm = np.mean([np.log(amps[i + 1] / amps[i]) / T_ac for i in range(2)])
    dg = (gm - g0) / (eta_lin * sig2_lin)
    pred = 0.5 * master_formula_cov_lin(k_mode, np.arccos(np.sqrt(c2)), k_cpi, Om_lin) + (1.5 * k_cpi * k_mode - 1.25 * k_mode ** 2)
    return cname, dg, pred


def _run_6b_worker(args):
    eps_c, N_c = args
    k_mode, q_mode, mu5_0 = 0.5, 1.0, 0.05
    L = 2.0 * np.pi / k_mode
    eta_c, nu_c = 0.06, 0.0025
    sim = ChiralMHD25D(N_c, N_c, L, L, g_star=5.5, k_mu=20.0, eta=eta_c, nu=nu_c, D5=0.002, D_el=0.002,
                       enable_cflow=True, enable_cve=True, enable_ave=True,
                       enable_cse_cme_q=True, enable_cese=True, solve_tol=1e-10)
    raw = 1.0 + eps_c * np.cos(q_mode * sim.Z)
    e_target = 1.0 + sim.chi2 * mu5_0 ** 2
    c0 = np.mean(raw ** 4) ** (-0.25)
    u_s = mu5_0
    for _ in range(10):
        Th = c0 * raw
        u_s = mu5_0 / np.mean(Th ** 3)
        c0 = (e_target / (np.mean(raw ** 4) * (1.0 + sim.chi2 * u_s ** 2))) ** 0.25
    Th0 = c0 * raw
    mu5_init = np.full_like(sim.X, u_s)
    Bx1, By1, Bz1 = make_helical_mode_25d(sim, k_mode, 0.0, 5e-4 / np.sqrt(2.0))
    Bx2, By2, Bz2 = make_helical_mode_25d(sim, 0.0, k_mode, 5e-4 / np.sqrt(2.0))
    z0 = np.zeros_like(sim.X)
    state = (Bx1 + Bx2, By1 + By2, Bz1 + Bz2, (Th0 ** 4) * (1.0 + sim.chi2 * mu5_init ** 2),
             z0.copy(), z0.copy(), z0.copy(), z0.copy(), (Th0 ** 3) * mu5_init)
    inv0 = sim.invariants(state)
    t_end = 360.0
    dt = min(0.20 * (L / N_c) / C_S, 2.0 * eta_c)
    n_steps = int(np.ceil(t_end / dt))
    dt = t_end / n_steps
    for _ in range(n_steps):
        state = sim.step_rk4(state, dt)
    invf = sim.invariants(state)
    Bxh = np.fft.fft2(state[0]) / (N_c * N_c)
    Byh = np.fft.fft2(state[1]) / (N_c * N_c)
    Bzh = np.fft.fft2(state[2]) / (N_c * N_c)
    Ek = np.abs(Bxh) ** 2 + np.abs(Byh) ** 2 + np.abs(Bzh) ** 2
    E_perp, E_para = 2.0 * Ek[1, 0], 2.0 * Ek[0, 1]
    return dict(eps=eps_c, N=N_c, B_f=invf['B_rms'], E_perp=E_perp, E_para=E_para,
                ratio=E_perp / E_para, dE=abs(invf['E_tot'] - inv0['E_tot']),
                dQ=abs(invf['Q_tot'] - inv0['Q_tot']), dQ_el=abs(invf['Q_el'] - inv0['Q_el']),
                E_EL=invf['E_EL'], divB=invf['divB'])


def _run_6c_ave_worker(args):
    tag, use_g2, nu_v, D5_v, N_v, eps_a = args
    L_a = 2.0 * np.pi
    sim = ChiralMHD25D(N_v, N_v, L_a, L_a, g_star=106.75, k_mu=10.0, eta=0.02, nu=nu_v,
                       D5=D5_v, D_el=D5_v, enable_cflow=True, enable_cve=True, enable_ave=True,
                       enable_cse_cme_q=True, enable_cese=True, enable_ave_gamma2=use_g2)
    qx, qz, v0 = 1.0, 2.0, 0.05
    Th0 = 1.0 + eps_a * np.cos(qz * sim.Z)
    vy0 = v0 * np.sin(qx * sim.X)
    gam0 = 1.0 / np.sqrt(1.0 - vy0 ** 2)
    z0 = np.zeros_like(sim.X)
    st = (z0.copy(), z0.copy(), z0.copy(),
          (Th0 ** 4) * (3.0 + vy0 ** 2) / (3.0 * (1.0 - vy0 ** 2)),
          z0.copy(), (4.0 / 3.0) * (gam0 ** 2) * (Th0 ** 4) * vy0, z0.copy(),
          z0.copy(), z0.copy())
    t_qtr = np.pi / (2.0 * C_S * qz)
    n_q = 80 if N_v == 24 else 90
    dt_q = t_qtr / n_q
    for _ in range(n_q):
        st = sim.step_rk4(st, dt_q)
    f = sim.solve_fields(st)
    mu5_max = np.max(np.abs(f['mu5']))
    mu5_old = (2.0 * ALPHA / (np.pi * sim.k_mu)) * eps_a * np.sqrt(3.0) * qx * v0
    mu5_visc = (2.0 * ALPHA / (np.pi * sim.k_mu)) * 3.0 * nu_v * qz * eps_a * qx * v0
    return dict(tag=tag, eps=eps_a, mu5_max=mu5_max, ratio=mu5_max / mu5_old,
                visc_pred=mu5_visc, mean_q5=np.mean(st[8]))


def suite_6_25d_full():
    print("=" * 78)
    print("SUITE 6: FULL COVARIANT 2.5D NONLINEAR CHIRAL MHD (ALL 6 CURRENTS + OHMIC EQ. 3)")
    print("=" * 78)

    # Dispatch all independent 2.5D PDE jobs (6a, 6b, 6c AVE) concurrently across 4 workers
    jobs_6a = [("theta0", 1.0), ("iso2d", 0.5), ("theta90", 0.0)]
    jobs_6b = [(0.0, 24), (0.06, 24), (0.06, 32), (0.10, 24)]
    ave_jobs = [
        ("NoGam2_visc", False, 1e-3, 1e-4, 24, 0.05),
        ("NoGam2_visc", False, 1e-3, 1e-4, 24, 0.025),
        ("NoGam2_visc", False, 1e-3, 1e-4, 24, 0.0125),
        ("Cov_visc",    True,  1e-3, 1e-4, 24, 0.05),
        ("Cov_visc",    True,  1e-3, 1e-4, 24, 0.025),
        ("Cov_visc",    True,  1e-3, 1e-4, 24, 0.0125),
        ("Cov_ideal",   True,  0.0,  0.0,  48, 0.05),
        ("Cov_ideal",   True,  0.0,  0.0,  48, 0.025),
        ("Cov_ideal",   True,  0.0,  0.0,  48, 0.0125),
    ]
    with ProcessPoolExecutor(max_workers=4) as ex:
        futs_6b = [ex.submit(_run_6b_worker, j) for j in jobs_6b]
        futs_6a = [ex.submit(_run_6a_worker, j) for j in jobs_6a]
        futs_6c = [ex.submit(_run_6c_ave_worker, j) for j in ave_jobs]
        res_6a = [f.result() for f in futs_6a]
        res_6b = [f.result() for f in futs_6b]
        ave_res = [f.result() for f in futs_6c]

    # 6a. 2.5D nonlinear PDE linear-growth check
    print("6a. 2.5D full covariant PDE linear growth (Pres B, q=2k, eps=0.002, eta=0.02):")
    meas_25d = {}
    for cname, dg, pred in res_6a:
        meas_25d[cname] = dg
        # Note: Darwin closure (retaining d_tau E_L = -J_L for exact Ohmic Eq. 7) adds +0.050*sin^2(theta) in finite-q linear RS at q=2k
        print(f"  {cname:8s} | 2.5D Darwin PDE dg/(eta*sig2)={dg:+.5f} | 3D QS cov theory={pred:+.5f} | diff={dg-pred:+.5f}")
    assert abs(meas_25d['theta0'] - (-0.24895)) < 0.015 and meas_25d['theta0'] < 0.0
    assert abs(meas_25d['theta90'] - 1.62193) < 0.04  # includes positive Darwin longitudinal-displacement shift at q=2k
    add_err = abs(meas_25d['iso2d'] - 0.5 * (meas_25d['theta0'] + meas_25d['theta90']))
    print(f"  Linear additivity check |iso2d - (theta0+theta90)/2| = {add_err:.5f}")
    assert add_err < 0.01

    # 6b. 2.5D full 6-current nonlinear competing-angle saturation with FULL Ohmic Eq. (3)
    print("6b. 2.5D Nonlinear competing-angle saturation (ALL 6 currents + FULL Ohmic Eq. (3), Pres B):")
    comp = {}
    for r in res_6b:
        comp[(r['eps'], r['N'])] = r
        print(f"  eps={r['eps']:.2f}, N={r['N']:2d} | B_f={r['B_f']:.6f} | E_perp/E_para={r['ratio']:.6f} "
              f"(E_perp={r['E_perp']:.4e}, E_para={r['E_para']:.4e}) | "
              f"dE={r['dE']:.1e}, dQ={r['dQ']:.1e}, dQ_el={r['dQ_el']:.1e}, divB={r['divB']:.1e}")
        assert r['dE'] < 1e-8 and r['dQ'] < 1e-8 and r['dQ_el'] < 1e-14 and r['divB'] < 1e-14
    assert abs(comp[(0.0, 24)]['ratio'] - 1.0) < 1e-12
    assert comp[(0.10, 24)]['ratio'] > comp[(0.06, 24)]['ratio'] > 1.05
    conv_6b = abs(comp[(0.06, 32)]['ratio'] - comp[(0.06, 24)]['ratio'])
    print(f"  Grid convergence at eps=0.06 (N=24 -> N=32): |Delta(E_perp/E_para)| = {conv_6b:.2e}")
    assert conv_6b < 2e-3

    # 6c. Exact covariant barotropic AVE cancellation, viscous & Lorentz-force AVE, thermo-batteries, & Ohmic Eq.(3)
    print("6c. Exact covariant AVE cancellation theorem, non-ideal AVE sources, batteries, & Ohmic Eq. (3) (EW g*=106.75):")
    for tag, header in [
        ("NoGam2_visc", "  [Restored Eq.(4) w/o gamma^2, nu=1e-3, D5=1e-4, N=24] (reviewer O(eps) drop check):"),
        ("Cov_visc",    "  [Full covariant gamma^2, nu=1e-3, D5=1e-4, N=24] (exact viscous AVE theorem 3*nu*qz):"),
        ("Cov_ideal",   "  [Full covariant gamma^2, ideal nu=0, D5=0, N=48] (exact all-orders barotropic cancellation):"),
    ]:
        print(header)
        for r in [x for x in ave_res if x['tag'] == tag]:
            print(f"    eps={r['eps']:.4f}: max|mu5|={r['mu5_max']:.4e} | ratio_to_old_claim={r['ratio']:.4%} "
                  f"| visc_pred={r['visc_pred']:.4e} | <q5>={r['mean_q5']:+.2e}")
            assert abs(r['mean_q5']) < 1e-15
            if tag == "NoGam2_visc":
                if r['eps'] == 0.05: assert 0.05 < r['ratio'] < 0.065
                if r['eps'] == 0.025: assert 0.025 < r['ratio'] < 0.035
                if r['eps'] == 0.0125: assert 0.012 < r['ratio'] < 0.020
            elif tag == "Cov_visc":
                assert abs(r['mu5_max'] - r['visc_pred']) / r['visc_pred'] < 0.025
            elif tag == "Cov_ideal":
                assert r['mu5_max'] < 1e-14

    # Instantaneous thermo-C-flow, thermo-CVE, Lorentz-force AVE, & Ohmic Eq.(3) Gauss-law relaxation:
    N_a, L_a = 24, 2.0 * np.pi
    sim_ew = ChiralMHD25D(N_a, N_a, L_a, L_a, g_star=106.75, k_mu=10.0, eta=0.02, nu=0.0,
                          D5=0.0, D_el=0.0, enable_cflow=True, enable_cve=True, enable_ave=True,
                          enable_cse_cme_q=True, enable_cese=True, solve_tol=1e-14, max_iter=30)
    qx, qz, v0, eps_a = 1.0, 2.0, 0.05, 0.05
    mu_bg, mu5_bg = 0.01, 0.01
    Th0 = 1.0 + eps_a * np.cos(qz * sim_ew.Z)
    vy0 = v0 * np.sin(qx * sim_ew.X)
    gam0 = 1.0 / np.sqrt(1.0 - vy0 ** 2)
    rho0 = (Th0 ** 4) * (1.0 + sim_ew.chi2 * (mu_bg ** 2 + mu5_bg ** 2))
    z0 = np.zeros_like(sim_ew.X)
    st0 = (z0.copy(), z0.copy(), z0.copy(),
           rho0 * (3.0 + vy0 ** 2) / (3.0 * (1.0 - vy0 ** 2)),
           z0.copy(), (4.0 / 3.0) * (gam0 ** 2) * rho0 * vy0, z0.copy(),
           gam0 * (Th0 ** 3) * mu_bg, gam0 * (Th0 ** 3) * mu5_bg)
    rhs_all = sim_ew.rhs(st0)
    sim_ew.enable_cve = False; sim_ew._ET_cache = None
    rhs_no_cve = sim_ew.rhs(st0)
    sim_ew.enable_cve = True; sim_ew._ET_cache = None
    f0 = sim_ew.solve_fields(st0)
    dBx_an = sim_ew.irfft(sim_ew.iKZ * sim_ew.rfft(-sim_ew.eta * sim_ew.C_flow * sim_ew.k_mu * (Th0 ** 2) * f0['mu'] * vy0))
    err_cf = np.max(np.abs(rhs_no_cve[0] - dBx_an))
    dBy_cve_num = rhs_all[1] - rhs_no_cve[1]
    c_cve_E = -sim_ew.eta * (sim_ew.C_omega / sim_ew.C5) * gam0 * Th0 * f0['mu'] * f0['mu5']
    dBy_cve_an = sim_ew.irfft(sim_ew.iKX * sim_ew.rfft(c_cve_E * f0['wpz']) - sim_ew.iKZ * sim_ew.rfft(c_cve_E * f0['wpx']))
    err_cve = np.max(np.abs(dBy_cve_num - dBy_cve_an))
    print(f"  Instantaneous O(delta) batteries (EW g*=106.75, eps=0.05):")
    print(f"    Thermo-Cflow max|dBx|={np.max(np.abs(rhs_no_cve[0])):.6e}, err={err_cf:.2e}")
    print(f"    Thermo-CVE   max|dBy|={np.max(np.abs(dBy_cve_num)):.6e}, err={err_cve:.2e}")
    assert err_cf < 1e-11 and err_cve < 1e-12

    # Lorentz-force-driven non-barotropic AVE (B = (0, B0*cos(qz*Z), 0) || v => E.B = 0, CSE isolated off):
    sim_L = ChiralMHD25D(N_a, N_a, L_a, L_a, g_star=106.75, k_mu=10.0, eta=0.02, nu=0.0,
                         D5=0.0, D_el=0.0, enable_cflow=True, enable_cve=True, enable_ave=True,
                         enable_cse_cme_q=False, enable_cese=False, solve_tol=1e-15, max_iter=30)
    By_t = 0.02 * np.cos(qz * sim_L.Z)
    st_L = (z0.copy(), By_t, z0.copy(), (3.0 + vy0 ** 2) / (3.0 * (1.0 - vy0 ** 2)),
            z0.copy(), (4.0 / 3.0) * (gam0 ** 2) * vy0, z0.copy(), z0.copy(), z0.copy())
    dt_L = 1e-5
    st_L1 = sim_L.step_rk4(st_L, dt_L)
    fL0, fL1 = sim_L.solve_fields(st_L), sim_L.solve_fields(st_L1)
    dq5_L_num = (fL1['gam'] * (fL1['Th'] ** 3) * fL1['mu5']) / dt_L
    wz0 = qx * v0 * np.cos(qx * sim_L.X)
    dq5_L_an = -(2.0 * ALPHA / (np.pi * sim_L.k_mu)) * (3.0 / 4.0) * (gam0 ** 2) * wz0 * (fL0['Jx'] * By_t)
    rel_L = np.max(np.abs(dq5_L_num - dq5_L_an)) / np.max(np.abs(dq5_L_an))
    print(f"    Lorentz-force AVE (B=(0,By(z),0), E.B=0): max|dq5/dt|={np.max(np.abs(dq5_L_num)):.6e}, "
          f"an={np.max(np.abs(dq5_L_an)):.6e}, rel_err={rel_L:.3e}")
    assert rel_L < 1e-3

    # Direct Ohmic Eq.(3) relaxation to thermo-resistive Gauss-law space charge (static vs free acoustic):
    sim_g = ChiralMHD25D(N_a, N_a, L_a, L_a, g_star=106.75, k_mu=10.0, eta=0.002, nu=0.0,
                         D5=0.0, D_el=0.0, enable_cflow=True, enable_cve=True, enable_ave=True,
                         enable_cse_cme_q=True, enable_cese=True, solve_tol=1e-14, max_iter=30)
    B0_g = 1e-5
    Th_g = 1.0 + 0.02 * np.cos(qz * sim_g.Z)
    By_g, Bz_g = B0_g * np.sin(qx * sim_g.X), B0_g * np.cos(qx * sim_g.X)
    st_st = (z0.copy(), By_g.copy(), Bz_g.copy(), Th_g ** 4, z0.copy(), z0.copy(), z0.copy(), z0.copy(), z0.copy())
    st_fr = tuple(a.copy() for a in st_st)
    dt_scr = 15.0 * sim_g.eta / 40.0
    for _ in range(40):
        k1 = sim_g.rhs(st_st); k1 = (k1[0], k1[1], k1[2], z0, z0, z0, z0, k1[7], k1[8])
        k2 = sim_g.rhs(tuple(s + 0.5 * dt_scr * a for s, a in zip(st_st, k1))); k2 = (k2[0], k2[1], k2[2], z0, z0, z0, z0, k2[7], k2[8])
        k3 = sim_g.rhs(tuple(s + 0.5 * dt_scr * a for s, a in zip(st_st, k2))); k3 = (k3[0], k3[1], k3[2], z0, z0, z0, z0, k3[7], k3[8])
        k4 = sim_g.rhs(tuple(s + dt_scr * a for s, a in zip(st_st, k3))); k4 = (k4[0], k4[1], k4[2], z0, z0, z0, z0, k4[7], k4[8])
        st_st = tuple(s + (dt_scr / 6.0) * (a1 + 2 * a2 + 2 * a3 + a4) for s, a1, a2, a3, a4 in zip(st_st, k1, k2, k3, k4))
        st_fr = sim_g.step_rk4(st_fr, dt_scr)
    fg_st, fg_fr = sim_g.solve_fields(st_st), sim_g.solve_fields(st_fr)
    dTh_dz = sim_g.irfft(sim_g.iKZ * sim_g.rfft(fg_st['Th']))
    mu_gauss_st = -(sim_g.C5 * sim_g.eta / sim_g.k_mu) * (fg_st['Th'] ** -5) * dTh_dz * fg_st['Jz']
    rel_st = np.max(np.abs(fg_st['mu'] - mu_gauss_st)) / np.max(np.abs(mu_gauss_st))
    ratio_fr = np.max(np.abs(fg_fr['mu'])) / np.max(np.abs(mu_gauss_st))
    print(f"    Ohmic Eq.(3) Gauss relaxation (static fluid): max|mu|={np.max(np.abs(fg_st['mu'])):.6e}, "
          f"an={np.max(np.abs(mu_gauss_st)):.6e}, rel_err={rel_st:.3e}")
    print(f"    Ohmic Eq.(3) free acoustic O(eta*delta) cancel: max|mu|={np.max(np.abs(fg_fr['mu'])):.6e} "
          f"(ratio to static={ratio_fr:.4f})")
    assert rel_st < 1e-4 and ratio_fr < 0.15
    print("SUITE 6 PASSED.\n")


if __name__ == "__main__":
    t_start = time.time()
    suite_1_benchmarks()
    suite_2_static_bloch()
    suite_3_universal_crossover()
    suite_4_nl_floquet()
    suite_5_1d_nonlinear()
    suite_6_25d_full()
    print("=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED SUCCESSFULLY in {time.time() - t_start:.2f}s!")
    print("=" * 78)
