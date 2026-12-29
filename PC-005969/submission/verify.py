#!/usr/bin/env python3
"""
Verification script for PC-005969 (Revision of Issue #11819):
Simultaneous electronic spin coherence and indistinguishable photons from one hBN defect.

Reproduces and asserts all analytical theorems and numerical Lindblad / heralded-entanglement
results in SOLUTION.md using only Python 3 stdlib, numpy, and scipy (no network access).

Addresses all three reviewer points from Issue #11819:
  1. Explicit Delta_opt sweep from 0 (Gilardoni et al. arXiv:2408.10348 equal-ZFS assumption)
     through 3.0 GHz, plus exact minimum-splitting thresholds Delta_opt^min.
  2. Corrected White et al. (arXiv:2105.11687) phonon linewidth law Gamma(T) = (36 + (220+-29)*T) MHz,
     exact continuous phonon-dephasing tolerance thresholds, corrected exact bad-emitter detuned
     Purcell formula (0.25 factor, verified against 3-state Jaynes-Cummings Lindblad ME), and
     explicit hardware-gap ratios (Q = 3e5 vs measured 5,000; T2_req vs RT T_DD = 1.08 us).
  3. Narrowed V_B^- Proposition 2: separates cavity-dominated extraction (beta_cav >= 0.5) from
     heralded entanglement necessity, quantifying exact heralding rates, dark-count-limited
     probabilistic fidelities, and deterministic link efficiencies across demonstrated and ideal
     cavities and both RT T2 = 4.204 us and 4 K T1 = 4.7 ms ceilings.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp, quad, dblquad
from scipy.linalg import expm
from scipy.optimize import minimize_scalar, brentq
from scipy.special import erf, wofz


# ============================================================================
# Shared Exact Physical Models & Published Parameters
# ============================================================================

# Gilardoni et al., Nat. Commun. 16, 4947 (2025) [arXiv:2408.10348], Table 1 & SI Table 1.
# Units in s^-1 directly from rate matrix M in SI Eqs. (2)-(5).
DEFECTS_S1 = {
    "DefJ19":  dict(G_EG=163.4e6, k_Ez=5.4e6,   k_Ey=190.0e6, k_Sz=2.0e3,   k_Sy=675.0e3,  g_T1=3.2e3,  contrast=22.0),
    "Def3981": dict(G_EG=138.0e6, k_Ez=10.0e6,  k_Ey=253.0e6, k_Sz=166.0e3, k_Sy=5200.0e3, g_T1=0.23e3, contrast=9.5),
    "Def12":   dict(G_EG=168.0e6, k_Ez=21.0e6,  k_Ey=529.0e6, k_Sz=35.0e3,  k_Sy=2605.0e3, g_T1=1.3e3,  contrast=30.0),
    "Def15":   dict(G_EG=143.0e6, k_Ez=34.0e6,  k_Ey=388.0e6, k_Sz=5.0e3,   k_Sy=856.0e3,  g_T1=0.3e3,  contrast=9.3),
    "Def3744": dict(G_EG=220.0e6, k_Ez=149.0e6, k_Ey=456.0e6, k_Sz=633.0e3, k_Sy=2661.0e3, g_T1=8.3e3,  contrast=4.0),
    "Def4":    dict(G_EG=118.0e6, k_Ez=114.0e6, k_Ey=220.0e6, k_Sz=26.0e3,  k_Sy=248.0e3,  g_T1=1.0e3,  contrast=3.7),
}

# Published hardware & coherence benchmarks
Q_MEAS_MAX = 5000.0        # Fröch et al. [arXiv:2108.05268] Fig. 1g highest measured monolithic hBN Q
Q_MEAS_COUPLED = 2500.0    # Fröch et al. [arXiv:2108.05268] Fig. 2a coupled cavity Q (measured F_P ~ 15)
Q_NB_TARGET = 3.0e5        # Narrowband target design (60x measured Q_max, below FDTD Q ~ 5e5)
T_DD_RT_US = 1.08          # Stern et al. [Nat. Mater. 23, 1379 (2024); arXiv:2306.13025] RT T_DD (N_pi=10)
T1_4K_S = 0.60e-3          # Gilardoni et al. [arXiv:2408.10348] SI Fig. 6: 4 K T_1 = 0.55-0.62 ms


def white_linewidth_MHz(T_K, slope=220.0, intercept=36.0):
    """
    White et al., Optica 8, 1153 (2021) [arXiv:2105.11687], p. 5, Fig. 2c (T < 20 K):
    Gamma(T) = (36 + (220 +- 29) * T) MHz, where 36 MHz is the FT lifetime limit of
    their tau_0 = 4.4 ns emitter.
    """
    return intercept + slope * T_K


def V_hom_kb(tau_r, Gamma_star, sigma_prime):
    """Kambs & Becher, NJP 20, 115003 (2018) [arXiv:1806.08213], Eq. (24)."""
    theta_pd = 1.0 + 2.0 * Gamma_star * tau_r
    theta_sd = sigma_prime * tau_r
    if theta_sd < 1e-12:
        return 1.0 / theta_pd
    z = 1j * np.sqrt(np.log(2.0) / (2.0 * np.pi**2)) * (theta_pd / theta_sd)
    return float(np.sqrt(2.0 * np.log(2.0) / np.pi) * np.real(wofz(z)) / (2.0 * theta_sd))


def horodecki_S(rho):
    """Exact Horodecki CHSH maximum S = 2*sqrt(M(rho)) for any 2-qubit density matrix."""
    sx = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
    sy = np.array([[0.0, -1j], [1j, 0.0]], dtype=complex)
    sz = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)
    paulis = (sx, sy, sz)
    T = np.array(
        [[np.real(np.trace(rho @ np.kron(paulis[i], paulis[j]))) for j in range(3)] for i in range(3)],
        dtype=float,
    )
    eigs = np.sort(np.linalg.eigvalsh(T.T @ T))
    return float(2.0 * np.sqrt(max(0.0, eigs[-1] + eigs[-2])))


def F_det_max(F0, eta_link):
    """Generalized Humphreys et al. (Nature 558, 268, 2018; SI Eq. 5) for imperfect F0 in (0.5, 1]."""
    fac = np.exp(-1.0) if abs(eta_link - 1.0) < 1e-9 else eta_link ** (1.0 / (1.0 - eta_link))
    return float(0.25 + (F0 - 0.25) * fac)


def eta_link_crit(F0):
    """Critical quantum link efficiency for F_det^max(F0, eta_link) = 1/2."""
    if F0 <= 0.5:
        return float("inf")
    return float(brentq(lambda x: F_det_max(F0, x) - 0.5, 1e-6, 1e5))


def vec_lindbladian(H, L_list):
    """Superoperator L in column-stacking convention vec(A X B) = (B^T kron A) vec(X)."""
    d = H.shape[0]
    I = np.eye(d, dtype=complex)
    L_sup = -1j * (np.kron(I, H) - np.kron(H.T, I))
    for L in L_list:
        LdL = L.conj().T @ L
        L_sup += np.kron(L.conj(), L) - 0.5 * (np.kron(I, LdL) + np.kron(LdL.T, I))
    return L_sup


def bright_lindblad_ns(G_rad_z, k_isc_z, G_star, sigma_t, shape="gauss", area=np.pi):
    """
    Exact number-resolved Lindblad master equation on {|G_z>, |E_z>} + ISC sink |S_0>.
    Integrates pulse window numerically and adds exact analytical post-pulse exponential decay.
    Units: rates in ns^-1, times in ns.
    """
    G_tot = G_rad_z + k_isc_z
    g2 = 0.5 * G_tot + G_star
    if shape == "gauss":
        Om0 = area / (np.sqrt(2.0 * np.pi) * sigma_t)
        t0, t1 = -5.0 * sigma_t, 5.0 * sigma_t
        def Om(t):
            return Om0 * np.exp(-0.5 * (t / sigma_t) ** 2)
    elif shape == "sech":
        lam = 1.0 / sigma_t
        c_area = area / np.pi
        t0, t1 = -8.5 * sigma_t, 8.5 * sigma_t
        def Om(t):
            return c_area * lam / np.cosh(lam * t)
    elif shape == "opt_theta":
        a = np.tan(0.25 * area)
        mu = 1.0 / sigma_t
        t0, t1 = -8.5 * sigma_t, 8.5 * sigma_t
        def Om(t):
            th = np.tanh(mu * t)
            return 2.0 * a * mu * (1.0 - th * th) / (1.0 + (a * th) ** 2)
    else:
        raise ValueError(f"Unknown pulse shape: {shape}")

    def rhs(t, y):
        om = Om(t)
        g0, e0, v0, g1, e1, v1, g2p, e2p, v2p = y
        return [
            -om * v0,
            om * v0 - G_tot * e0,
            -0.5 * om * (e0 - g0) - g2 * v0,
            -om * v1 + G_rad_z * e0,
            om * v1 - G_tot * e1,
            -0.5 * om * (e1 - g1) - g2 * v1,
            -om * v2p + G_rad_z * (e1 + e2p),
            om * v2p - G_tot * e2p,
            -0.5 * om * (e2p - g2p) - g2 * v2p,
        ]

    sol = solve_ivp(
        rhs, (t0, t1), [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        method="RK45", rtol=1e-7, atol=1e-9, max_step=0.25 * sigma_t,
    )
    g0, e0, _, g1, e1, _, g2p, e2p, _ = sol.y[:, -1]
    fr = G_rad_z / G_tot
    P0 = float(g0)
    P1 = float(g1 + fr * e0)
    P2p = float(g2p + fr * (e1 + e2p))
    P_isc = max(0.0, 1.0 - (P0 + P1 + P2p))
    p_emit = P1 + P2p
    p_de = P2p / p_emit if p_emit > 1e-15 else 0.0
    return P0, P1, P2p, P_isc, p_emit, p_de


def dark_lindblad_ns(G_rad_y, k_isc_y, G_star, delta_opt, sigma_t, shape="gauss", area=np.pi):
    """
    Exact optical Bloch integration on detuned dark transition |G_y> <-> |E_y> + ISC sink |S_0>,
    with exact analytical post-pulse decay. Units: rates in ns^-1, times in ns.
    """
    G_tot = G_rad_y + k_isc_y
    g2 = 0.5 * G_tot + G_star
    if shape == "gauss":
        Om0 = area / (np.sqrt(2.0 * np.pi) * sigma_t)
        t0, t1 = -5.0 * sigma_t, 5.0 * sigma_t
        def Om(t):
            return Om0 * np.exp(-0.5 * (t / sigma_t) ** 2)
    elif shape == "sech":
        lam = 1.0 / sigma_t
        c_area = area / np.pi
        t0, t1 = -8.5 * sigma_t, 8.5 * sigma_t
        def Om(t):
            return c_area * lam / np.cosh(lam * t)
    elif shape == "opt_theta":
        a = np.tan(0.25 * area)
        mu = 1.0 / sigma_t
        t0, t1 = -8.5 * sigma_t, 8.5 * sigma_t
        def Om(t):
            th = np.tanh(mu * t)
            return 2.0 * a * mu * (1.0 - th * th) / (1.0 + (a * th) ** 2)
    else:
        raise ValueError(f"Unknown pulse shape: {shape}")

    def rhs(t, y):
        rgg, ree, u, v, p_ph, p_isc = y
        om = Om(t)
        return [
            G_rad_y * ree - om * v,
            -G_tot * ree + om * v,
            -g2 * u - delta_opt * v,
            -g2 * v + delta_opt * u - 0.5 * om * (ree - rgg),
            G_rad_y * ree,
            k_isc_y * ree,
        ]

    sol = solve_ivp(
        rhs, (t0, t1), [1.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        method="RK45", rtol=1e-7, atol=1e-10, max_step=0.4 * sigma_t,
    )
    _, ree, _, _, p_ph, p_isc = sol.y[:, -1]
    P_ph = float(p_ph + (G_rad_y / G_tot) * ree)
    P_isc = float(p_isc + (k_isc_y / G_tot) * ree)
    return P_ph, P_isc, P_ph + P_isc


# ============================================================================
# Module 1: Theorem 1 — OSDP / Metastable-Spin Separability No-Go & Purcell ISC
# ============================================================================
def verify_module1_osdp():
    print("=== MODULE 1: Theorem 1 (OSDP 6-Level Separability No-Go & Purcell ISC Quenching) ===")
    # Whitefield et al., ACS Nano 20, 6200 (2026) [arXiv:2512.07067], Table 1 (rates in ns^-1)
    kr0 = 0.200
    isc23 = 0.002
    isc24 = 0.200
    k35 = 0.050
    k46 = 2e-4
    k51 = 0.100
    k61 = 4e-5
    w34 = 5.6e-5
    w56 = 5.6e-5
    DW = 0.5

    d_e, d_p = 6, 2
    d = d_e * d_p
    def ket(e, p):
        v = np.zeros(d, dtype=complex)
        v[e * d_p + p] = 1.0
        return v
    def op(e1, p1, e0, p0):
        return np.outer(ket(e1, p1), ket(e0, p0).conj())

    P_S = sum(op(e, p, e, p) for e in (0, 1) for p in (0, 1))
    P_M = np.eye(d, dtype=complex) - P_S

    g_jc = 0.5
    Om_opt = 0.7
    Om_mw1 = 0.3
    Om_mw2 = 0.4
    H = g_jc * (op(1, 0, 0, 1) + op(0, 1, 1, 0))
    for p in (0, 1):
        H += 0.5 * Om_opt * (op(0, p, 1, p) + op(1, p, 0, p))
        H += 0.5 * Om_mw1 * (op(2, p, 3, p) + op(3, p, 2, p)) + 0.2 * op(3, p, 3, p)
        H += 0.5 * Om_mw2 * (op(4, p, 5, p) + op(5, p, 4, p)) + 0.15 * op(5, p, 5, p)

    L_list = [
        *[np.sqrt(kr0) * op(0, p, 1, p) for p in (0, 1)],
        *[np.sqrt(isc23) * op(2, p, 1, p) for p in (0, 1)],
        *[np.sqrt(isc24) * op(3, p, 1, p) for p in (0, 1)],
        *[np.sqrt(k35) * op(4, p, 2, p) for p in (0, 1)],
        *[np.sqrt(k46) * op(5, p, 3, p) for p in (0, 1)],
        *[np.sqrt(k51) * op(0, p, 4, p) for p in (0, 1)],
        *[np.sqrt(k61) * op(0, p, 5, p) for p in (0, 1)],
        *[np.sqrt(w34) * op(3, p, 2, p) for p in (0, 1)],
        *[np.sqrt(w34) * op(2, p, 3, p) for p in (0, 1)],
        *[np.sqrt(w56) * op(5, p, 4, p) for p in (0, 1)],
        *[np.sqrt(w56) * op(4, p, 5, p) for p in (0, 1)],
    ]
    L_sup = vec_lindbladian(H, L_list)

    psi_S = (ket(0, 0) + 1j * ket(1, 0)) / np.sqrt(2.0)
    psi_M = (ket(2, 0) + ket(3, 0) + 1j * ket(4, 0) - ket(5, 0)) / 2.0
    rho0 = 0.5 * np.outer(psi_S, psi_S.conj()) + 0.5 * np.outer(psi_M, psi_M.conj())

    rho_mid = (expm(L_sup * 3.0) @ rho0.ravel(order="F")).reshape((d, d), order="F")
    cross_norm = float(np.linalg.norm(P_S @ rho_mid @ P_M))
    rho_4 = rho_mid.reshape(6, 2, 6, 2)
    coh_S = float(np.linalg.norm(rho_4[:2, 0, :2, 1]))
    rho_M = rho_4[2:, :, 2:, :]
    coh_M = float(np.linalg.norm(rho_M[:, 0, :, 1]))
    p_M = float(np.real(np.trace(rho_M.reshape(8, 8))))
    rho_M_pt = np.transpose(rho_M, (0, 3, 2, 1)).reshape(8, 8) / p_M
    neg_M = float(np.sum(np.maximum(0.0, -np.linalg.eigvalsh(0.5 * (rho_M_pt + rho_M_pt.conj().T)))))

    H_off = np.zeros((d, d), dtype=complex)
    for p in (0, 1):
        H_off += 0.5 * Om_mw1 * (op(2, p, 3, p) + op(3, p, 2, p)) + 0.2 * op(3, p, 3, p)
        H_off += 0.5 * Om_mw2 * (op(4, p, 5, p) + op(5, p, 4, p)) + 0.15 * op(5, p, 5, p)
    rho_end = (expm(vec_lindbladian(H_off, L_list) * 35.0) @ rho_mid.ravel(order="F")).reshape((d, d), order="F")
    rho_end_pt = np.transpose(rho_end.reshape(6, 2, 6, 2), (0, 3, 2, 1)).reshape(12, 12)
    neg_end = float(np.sum(np.maximum(0.0, -np.linalg.eigvalsh(0.5 * (rho_end_pt + rho_end_pt.conj().T)))))

    print(f"  12D Unitary JC test (t=3ns): ||P_S rho P_M||={cross_norm:.2e}, "
          f"||rho_01||_S={coh_S:.4f}, ||rho_01||_M={coh_M:.2e}, Neg(H_M:H_ph)={neg_M:.2e}")
    print(f"  Post-decay (+35ns): Full Neg(H_emit:H_ph)={neg_end:.2e}")
    assert cross_norm < 1e-13
    assert coh_S > 0.05
    assert coh_M < 1e-13
    assert neg_M < 1e-13
    assert neg_end < 1e-6

    def osdp_cw_contrast(Fp, k_pump=10e6, mw_rate=10e6):
        kr = (1.0 + Fp * DW) * (kr0 * 1e9)
        isc3, isc4 = isc23 * 1e9, isc24 * 1e9
        def pl(mw):
            M = np.zeros((6, 6))
            M[1, 0] += k_pump; M[0, 0] -= k_pump
            M[0, 1] += kr;     M[1, 1] -= kr
            M[2, 1] += isc3;   M[1, 1] -= isc3
            M[3, 1] += isc4;   M[1, 1] -= isc4
            M[4, 2] += k35*1e9; M[2, 2] -= k35*1e9
            M[5, 3] += k46*1e9; M[3, 3] -= k46*1e9
            M[0, 4] += k51*1e9; M[4, 4] -= k51*1e9
            M[0, 5] += k61*1e9; M[5, 5] -= k61*1e9
            r34 = w34*1e9 + mw; r56 = w56*1e9 + mw
            M[3, 2] += r34; M[2, 2] -= r34; M[2, 3] += r34; M[3, 3] -= r34
            M[5, 4] += r56; M[4, 4] -= r56; M[4, 5] += r56; M[5, 5] -= r56
            A = M.copy(); A[-1, :] = 1.0
            b = np.zeros(6); b[-1] = 1.0
            p = np.linalg.solve(A, b)
            return float(kr * p[1])
        p0, p1 = pl(0.0), pl(mw_rate)
        eta_isc = (isc3 + isc4) / (kr + isc3 + isc4)
        return eta_isc, (p1 - p0) / p0

    eta0, c0 = osdp_cw_contrast(0.0)
    for Fp in (0.0, 5.0, 15.0, 50.0, 100.0):
        eta_i, c_i = osdp_cw_contrast(Fp)
        eta_ana = eta0 / (1.0 + (1.0 - eta0) * Fp * DW)
        assert abs(eta_i - eta_ana) < 1e-12
        print(f"  OSDP Purcell Fp={Fp:5.1f} (DW=0.5): eta_ISC={eta_i:.4f}, contrast_ratio={c_i/c0:.4f}")
    assert abs(eta0 - 0.502488) < 1e-5
    eta15, c15 = osdp_cw_contrast(15.0)
    assert abs(eta15 - 0.106204) < 1e-5
    assert c15 / c0 < 0.35


# ============================================================================
# Module 2: Proposition 2 — Narrowed V_B^- 4 K Rate & Deterministic Bottleneck
# ============================================================================
def verify_module2_vb():
    print("\n=== MODULE 2: Proposition 2 (V_B^- 4 K Rate & Deterministic-Delivery Bottleneck) ===")
    # Clua-Provost et al., PRB 110, 014104 (2024) [arXiv:2404.14155], Table 1 & text at T = 4 K:
    kr = 1.0e5
    gamma0 = 2.2e8
    DW = 0.01  # upper bound for symmetry-forbidden ZPL (Ivady 2020 S=3.5 -> e^-S=0.030; Libbi 2022)
    nu0 = 3.0e8 / 773.0e-9  # ~388.1 THz
    T2_rizzato = 4.204e-6   # Rizzato et al. [arXiv:2212.12826] RT CPMG-1000
    T1_4K = 4.7e-3          # Clua-Provost et al. [arXiv:2404.14155] 4 K T_1 = 4.7(2) ms
    eta_ext = 0.40
    alpha = 0.10
    p_d = 1e-6
    f_rep = 1.0e6
    eta_crit_ideal = eta_link_crit(1.0)

    eta_qe0 = kr / (kr + gamma0)
    Fp_half_bare = (kr + gamma0) / (DW * kr)
    Q_half_bare = (4.0 * np.pi**2 / 3.0) * Fp_half_bare

    def solve_Q_for_beta(beta_target):
        def resid(Q):
            Fp_q = (3.0 / (4.0 * np.pi**2)) * Q
            kap = 2.0 * np.pi * nu0 / Q
            G_cav = (Fp_q * DW * kr) / (1.0 + (kr + gamma0) / kap)
            return G_cav / (G_cav + kr + gamma0) - beta_target
        return float(brentq(resid, 1.0, 1e9))

    Q_half_be = solve_Q_for_beta(0.5)
    kappa_half_MHz = (nu0 / Q_half_be) / 1e6
    print(f"  eta_QE(0, 4K) = {eta_qe0:.4e}, DW*eta_QE = {DW*eta_qe0:.4e}")
    print(f"  Cavity-dominated ZPL extraction (beta_cav=0.5, NOT required for probabilistic heralding):")
    print(f"    Bare F_P = {Fp_half_bare:.3e} -> Q(V=1) = {Q_half_bare:.3e}; bad-emitter Q(V=1) = {Q_half_be:.3e} "
          f"(kappa/2pi={kappa_half_MHz:.1f} MHz, {Q_half_be/Q_MEAS_MAX:.0f}x measured Q=5000)")

    # Rates, dark-count-limited probabilistic fidelity, and deterministic link efficiencies
    print("  Rate, ideal dark-count-limited probabilistic fidelity (V=1, p_d=1e-6), & deterministic link efficiency:")
    bench = [
        ("Fröch measured coupled (Fp=15)",           15.0),
        ("Fröch ideal Q=2500, V=1 (Fp=190)",         (3.0 / (4.0 * np.pi**2)) * 2500.0),
        ("Benchmark Fp=200",                         200.0),
        ("Fröch ideal Q=5000, V=1 (Fp=380)",         (3.0 / (4.0 * np.pi**2)) * 5000.0),
        ("Fröch FDTD Q=5e5, V=1 (Fp=3.80e4)",        (3.0 / (4.0 * np.pi**2)) * 5.0e5),
    ]
    out_vb = {}
    for lbl, Fp in bench:
        Q_v1 = (4.0 * np.pi**2 / 3.0) * Fp
        kap = 2.0 * np.pi * nu0 / Q_v1
        Fp_eff = Fp / (1.0 + (kr + gamma0) / kap)
        G_cav = Fp_eff * DW * kr
        G_tot = (1.0 + Fp_eff * DW) * kr + gamma0
        beta = G_cav / G_tot
        p_isc = gamma0 / G_tot
        p_det = eta_ext * beta
        # Ideal (V=1, F_init=1, no double-exc) dark-count-limited fidelities confirm probabilistic
        # heralded entanglement is NOT excluded solely by beta_cav < 0.5:
        sig_sc = 2.0 * alpha * (1.0 - alpha) * p_det
        F_sc_dc = sig_sc / (sig_sc + 2.0 * alpha**2 * p_det + 2.0 * p_d)
        F_bk_dc = 0.5 * (1.0 + (p_det / (p_det + 2.0 * p_d)) ** 2)
        r_sc = 2.0 * alpha * p_det * f_rep
        r_bk = 0.5 * (p_det**2) * f_rep
        eta_rt = r_sc * T2_rizzato / 2.0
        eta_4k_sc = r_sc * T1_4K / 2.0
        eta_4k_bk = r_bk * T1_4K / 2.0
        out_vb[lbl] = (beta, p_isc, r_sc, r_bk, F_sc_dc, F_bk_dc, eta_rt, eta_4k_sc, eta_4k_bk)
        print(f"    {lbl:36s}: beta={beta:.3e}, p_ISC={p_isc:.5f} | "
              f"SC r={r_sc:8.2e} Hz (F_dc<={F_sc_dc:.3f}), eta_RT={eta_rt:.2e}, eta_4KT1={eta_4k_sc:.2e} | "
              f"BK r={r_bk:8.2e} Hz (F_dc<={F_bk_dc:.3f}), eta_4KT1={eta_4k_bk:.2e}")

    # Exact deterministic-delivery requirements (eta_link >= 0.8260 at ideal F0=1)
    beta_req_rt_1M = eta_crit_ideal / (alpha * eta_ext * 1.0e6 * T2_rizzato)
    beta_req_rt_10M = eta_crit_ideal / (alpha * eta_ext * 10.0e6 * T2_rizzato)
    Q_req_rt_10M = solve_Q_for_beta(beta_req_rt_10M)
    beta_req_4k_sc = eta_crit_ideal / (alpha * eta_ext * 1.0e6 * T1_4K)
    Q_req_4k_sc = solve_Q_for_beta(beta_req_4k_sc)
    beta_req_4k_bk = np.sqrt(eta_crit_ideal / (0.25 * eta_ext**2 * 1.0e6 * T1_4K))
    Q_req_4k_bk = solve_Q_for_beta(beta_req_4k_bk)
    print(f"  Deterministic delivery (eta_link >= {eta_crit_ideal:.4f} at ideal F0=1, eta_ext=0.40, alpha=0.10):")
    print(f"    RT T2=4.204us, 1 MHz : beta_req = {beta_req_rt_1M:.3f} > 1 (impossible even at beta_cav=1)")
    print(f"    RT T2=4.204us, 10 MHz: beta_req = {beta_req_rt_10M:.4f} -> Q_be(V=1) = {Q_req_rt_10M:.3e} ({Q_req_rt_10M/Q_MEAS_MAX:.0f}x meas Q=5000)")
    print(f"    4K T1=4.7ms, 1 MHz SC: beta_req = {beta_req_4k_sc:.5f} -> Q_be(V=1) = {Q_req_4k_sc:.3e} ({Q_req_4k_sc/Q_MEAS_MAX:.1f}x meas Q=5000)")
    print(f"    4K T1=4.7ms, 1 MHz BK: beta_req = {beta_req_4k_bk:.5f} -> Q_be(V=1) = {Q_req_4k_bk:.3e} ({Q_req_4k_bk/Q_MEAS_MAX:.1f}x meas Q=5000)")

    assert abs(eta_qe0 - 4.5434e-4) < 1e-7
    assert abs(Fp_half_bare - 2.201e5) < 5e2
    assert Q_half_bare > 2.89e6
    assert Q_half_be > 3.90e6
    assert out_vb["Fröch measured coupled (Fp=15)"][4] > 0.5   # Confirms probabilistic F>0.5 not excluded by beta<0.5!
    assert out_vb["Fröch measured coupled (Fp=15)"][6] < 2e-5  # Severe deterministic deficit at RT T2
    assert out_vb["Fröch ideal Q=5000, V=1 (Fp=380)"][7] < 0.35 < eta_crit_ideal
    assert beta_req_rt_1M > 1.0


# ============================================================================
# Module 3: Theorem 2 — Generalized Cauchy-Schwarz Pulse-Selectivity Bound
# ============================================================================
def verify_module3_pulse_bound():
    print("\n=== MODULE 3: Theorem 2 (Generalized Pulse-Selectivity Uncertainty Bound) ===")
    c_de_gauss, _ = quad(lambda u: 0.25 * np.sin(0.5 * np.pi * (1.0 + erf(u / np.sqrt(2.0)))) ** 2, -10.0, 10.0)
    K_sech = 4.0
    K_gauss = (4.0 * c_de_gauss) * (0.5 * np.pi**1.5)
    K_sq = 0.5 * np.pi**2
    c_de_fwhm = c_de_gauss / (2.0 * np.sqrt(np.log(2.0)))

    # Humphreys et al. (2018) NV benchmark: tau = 12 ns, Gaussian intensity FWHM = 2.26 ns (paper: p_2ph = 0.04)
    sig_nv = 2.26 / (2.0 * np.sqrt(np.log(2.0)))
    _, _, _, _, _, pde_nv = bright_lindblad_ns(1.0 / 12.0, 0.0, 0.0, sig_nv, shape="gauss")
    print(f"  c_de(Gauss) = {c_de_gauss:.8f}, K_Gauss/K_sech = {K_gauss/K_sech:.5f}, K_sq/K_sech = {K_sq/K_sech:.5f}")
    print(f"  Humphreys NV benchmark: analytic = {c_de_fwhm*2.26/12.0:.4f}, exact ODE p_de = {pde_nv:.4f} (paper: 0.04)")
    assert abs(c_de_gauss - 0.36430432) < 1e-7
    assert abs(K_gauss / K_sech - 1.01428) < 1e-4
    assert abs(K_sq / K_sech - 1.23370) < 1e-4
    assert abs(pde_nv - 0.0367) < 0.001

    G_r = 0.01
    k_y = 0.02
    delta = 2.0 * np.pi * 5.0
    g2y = 0.5 * (G_r + k_y)
    sig = 0.5
    for theta_f in (np.pi, 0.75 * np.pi, 0.5 * np.pi, 0.25 * np.pi):
        fac = (np.sin(0.5 * theta_f) - 0.5 * theta_f * np.cos(0.5 * theta_f)) ** 2
        cs_bound = (G_r * g2y / (2.0 * (delta**2 + g2y**2))) * fac
        _, _, P2_opt, _, _, _ = bright_lindblad_ns(G_r, 0.0, 0.0, sig, "opt_theta", theta_f)
        _, _, Poff_opt = dark_lindblad_ns(G_r, k_y, 0.0, delta, sig, "opt_theta", theta_f)
        _, _, P2_g, _, _, _ = bright_lindblad_ns(G_r, 0.0, 0.0, sig, "gauss", theta_f)
        _, _, Poff_g = dark_lindblad_ns(G_r, k_y, 0.0, delta, sig, "gauss", theta_f)
        r_opt = (P2_opt * Poff_opt) / cs_bound
        r_g = (P2_g * Poff_g) / cs_bound
        print(f"  theta_f={theta_f/np.pi:.2f}*pi: CS={cs_bound:.4e} | opt ratio={r_opt:.4f}, gauss ratio={r_g:.4f}")
        assert 1.0 <= r_opt < 1.01
        assert r_opt < r_g

    G_rad_y, k_isc_y, G_star = 0.1634, 0.190, 0.50
    delta_chk = 2.0 * np.pi * 1.5
    sig_chk = 0.5
    Om0 = np.pi / (np.sqrt(2.0 * np.pi) * sig_chk)
    def rhs_3lvl(t, y):
        r = y.reshape(3, 3)
        om = Om0 * np.exp(-0.5 * (t / sig_chk) ** 2) if abs(t) < 7.0 * sig_chk else 0.0
        H = np.array([[0.0, 0.0, 0.0], [0.0, 0.0, 0.5 * om], [0.0, 0.5 * om, delta_chk]], dtype=complex)
        dr = -1j * (H @ r - r @ H)
        L = np.zeros((3, 3), dtype=complex); L[1, 2] = np.sqrt(G_rad_y)
        dr += L @ r @ L.conj().T - 0.5 * (L.conj().T @ L @ r + r @ L.conj().T @ L)
        P_e = np.zeros((3, 3), dtype=complex); P_e[2, 2] = 1.0
        dr += -0.5 * k_isc_y * (P_e @ r + r @ P_e)
        dr += 2.0 * G_star * (P_e @ r @ P_e - 0.5 * (P_e @ r + r @ P_e))
        return dr.ravel()
    psi0 = np.array([1.0, 1.0, 0.0], dtype=complex) / np.sqrt(2.0)
    sol3 = solve_ivp(rhs_3lvl, (-5.5 * sig_chk, 5.5 * sig_chk + 14.0 / (G_rad_y + k_isc_y)),
                     np.outer(psi0, psi0.conj()).ravel(), method="RK45", rtol=1e-8, atol=1e-11, max_step=0.05)
    coh_ret = float(np.abs(sol3.y[:, -1].reshape(3, 3)[0, 1]) / 0.5)
    _, _, Poff_chk = dark_lindblad_ns(G_rad_y, k_isc_y, G_star, delta_chk, sig_chk)
    print(f"  3-level spin coherence check: exact |rho_zy|/0.5 = {coh_ret:.6f} vs sqrt(1-P_off) = {np.sqrt(1.0-Poff_chk):.6f}")
    assert abs(coh_ret - np.sqrt(1.0 - Poff_chk)) < 5e-4

    P_fast = dark_lindblad_ns(0.1634, 0.190, 0.35, 2.0 * np.pi * 3.0, 0.4)[2]
    Om0_t = np.pi / (np.sqrt(2.0 * np.pi) * 0.4)
    sol_ref = solve_ivp(
        lambda t, y: [
            0.1634 * y[1] - Om0_t * np.exp(-0.5 * (t / 0.4) ** 2) * y[3],
            -0.3534 * y[1] + Om0_t * np.exp(-0.5 * (t / 0.4) ** 2) * y[3],
            -(0.1767 + 0.35) * y[2] - 2.0 * np.pi * 3.0 * y[3],
            -(0.1767 + 0.35) * y[3] + 2.0 * np.pi * 3.0 * y[2] - 0.5 * Om0_t * np.exp(-0.5 * (t / 0.4) ** 2) * (y[1] - y[0]),
            0.1634 * y[1], 0.190 * y[1],
        ],
        (-2.0, 2.0), [1.0, 0.0, 0.0, 0.0, 0.0, 0.0], method="RK45", rtol=1e-10, atol=1e-12, max_step=0.01,
    )
    P_ref = float(sol_ref.y[4, -1] + sol_ref.y[5, -1] + sol_ref.y[1, -1])
    print(f"  Post-pulse analytical tail check: diff = {abs(P_fast - P_ref):.2e}")
    assert abs(P_fast - P_ref) < 1e-8


# ============================================================================
# Module 4: Theorem 3 — Protocol Optical Coherence & Generalized Humphreys Threshold
# ============================================================================
def verify_module4_coherence_and_humphreys():
    print("\n=== MODULE 4: Theorem 3 (C_SC = V_HOM, C_BK = V_HOM/theta_PD, & Generalized Humphreys) ===")
    for tau_ns, pd_MHz, sd_MHz in ((6.0, 0.0, 100.0), (6.0, 50.0, 0.0), (2.0, 100.0, 200.0), (0.5, 500.0, 300.0)):
        tau_r = tau_ns * 1e-9
        Gstar = np.pi * pd_MHz * 1e6
        sigp = sd_MHz * 1e6
        sigma = sigp / (2.0 * np.sqrt(2.0 * np.log(2.0)))
        Sigma2 = 2.0 * sigma**2
        theta_pd = 1.0 + 2.0 * Gstar * tau_r
        a = 2.0 * np.pi**2 * Sigma2 * tau_r**2

        V_kb = V_hom_kb(tau_r, Gstar, sigp)
        C_sc_1d, _ = quad(lambda u: np.exp(-theta_pd * u - a * u**2), 0.0, np.inf)
        C_bk_2d, _ = dblquad(
            lambda u2, u1: np.exp(-theta_pd * (u1 + u2) - a * (u1 - u2) ** 2),
            0.0, 30.0 / theta_pd, 0.0, 30.0 / theta_pd, epsabs=1e-9, epsrel=1e-8,
        )
        C_bk_ana = V_kb / theta_pd
        print(f"  tau={tau_ns}ns, PD={pd_MHz}MHz, SD={sd_MHz}MHz: "
              f"V_KB={V_kb:.6f} (1D={C_sc_1d:.6f}) | C_BK={C_bk_ana:.6f} (2D={C_bk_2d:.6f})")
        assert abs(V_kb - C_sc_1d) < 1e-7
        assert abs(C_bk_ana - C_bk_2d) < 1e-6

    expected = [(1.00, 0.8260), (0.95, 0.9430), (0.90, 1.0945), (0.85, 1.2974),
                (0.80, 1.5808), (0.75, 2.0000), (0.70, 2.6722), (0.60, 6.6153)]
    for F0, ref in expected:
        ec = eta_link_crit(F0)
        print(f"  Generalized Humphreys: F0={F0:.2f} -> eta_link^crit={ec:.4f}")
        assert abs(ec - ref) < 1e-3
    assert abs(F_det_max(0.75, 2.0) - 0.5) < 1e-15


# ============================================================================
# Module 5: Theorem 4 — Exact Bad-Emitter Purcell, Delta_opt Sweep, White+21 Law,
#                       Phonon Tolerance, 6-Defect Frontier & Hardware Gaps
# ============================================================================
def gilardoni_init_exact(d, Fp_z_eff, Fp_y_eff, Fp_x_eff, DW=0.5, k_pump=100e6, omega_mw_fc=0.0, T1_4K=T1_4K_S):
    g_T1 = 1.0 / (3.0 * T1_4K)
    G_rad = [
        (1.0 + Fp_z_eff * DW) * d["G_EG"],
        (1.0 + Fp_y_eff * DW) * d["G_EG"],
        (1.0 + Fp_x_eff * DW) * d["G_EG"],
    ]
    k_isc = [d["k_Ez"], d["k_Ey"], d["k_Ez"]]
    k_rev = [d["k_Sz"], d["k_Sy"], d["k_Sz"]]
    M = np.zeros((7, 7))
    for i in range(3):
        for j in range(3):
            if i != j:
                M[i, j] += g_T1
                M[j, j] -= g_T1
    if omega_mw_fc > 0.0:
        M[0, 2] += omega_mw_fc; M[2, 2] -= omega_mw_fc
        M[2, 0] += omega_mw_fc; M[0, 0] -= omega_mw_fc
    for i in range(3):
        M[i + 3, i] += k_pump;   M[i, i] -= k_pump
        M[i, i + 3] += G_rad[i]; M[i + 3, i + 3] -= G_rad[i]
        M[6, i + 3] += k_isc[i]; M[i + 3, i + 3] -= k_isc[i]
        M[i, 6] += k_rev[i];     M[6, 6] -= k_rev[i]
    A = M.copy(); A[-1, :] = 1.0
    b = np.zeros(7); b[-1] = 1.0
    p_ss = np.linalg.solve(A, b)
    evals = np.sort(np.real(np.linalg.eigvals(M)))
    tau_init = float(-1.0 / evals[-2])
    S0_eff = p_ss[6] + sum(p_ss[i + 3] * k_isc[i] / (G_rad[i] + k_isc[i]) for i in range(3))
    k_rev_tot = sum(k_rev)
    p_g = [
        float(p_ss[i] + p_ss[i + 3] * (G_rad[i] / (G_rad[i] + k_isc[i])) + S0_eff * (k_rev[i] / k_rev_tot))
        for i in range(3)
    ]
    return p_g[0], p_g[1], p_g[2], tau_init


def detuned_purcell_eff(Fp, kappa, G0, G_star, delta_opt, legacy_factor=0.25):
    """
    Exact bad-emitter detuned Purcell factor (legacy_factor=0.25):
      F_P^eff(delta) = F_P * [0.25 * kappa * (kappa + G0 + 2*G*)] / [delta^2 + (0.5*(kappa + G0 + 2*G*))^2],
    which reduces identically to F_P / (1 + (G0 + 2*G*)/kappa) at delta = 0.
    Passing legacy_factor=0.5 reproduces the prior Issue #11819 script solely for regression audit.
    """
    gamma_sum = kappa + G0 + 2.0 * G_star
    return Fp * (legacy_factor * kappa * gamma_sum) / (delta_opt**2 + (0.5 * gamma_sum) ** 2)


def eval_full_exact(d, Fp, dnu_pd_MHz=0.0, sig_sd_MHz=100.0, Delta_opt_GHz=1.45,
                    DW=0.5, Q_cav=Q_NB_TARGET, eta_ext=0.40, p_d=1e-6, alpha=0.10,
                    shape="gauss", mw_assist=True, T_se_ns=None, t_bk_sep_ns=60.0,
                    legacy_factor=0.25):
    G_EG = d["G_EG"] * 1e-9
    k_Ez = d["k_Ez"] * 1e-9
    k_Ey = d["k_Ey"] * 1e-9
    G_star = np.pi * dnu_pd_MHz * 1e-3

    nu0_GHz = 500e3
    dnu_cav_GHz = nu0_GHz / Q_cav
    kappa = 2.0 * np.pi * dnu_cav_GHz

    G0_z = G_EG + k_Ez
    G0_y = G_EG + k_Ey
    Fp_z_eff = Fp / (1.0 + (G0_z + 2.0 * G_star) / kappa)
    delta_opt = 2.0 * np.pi * Delta_opt_GHz
    Fp_y_eff = detuned_purcell_eff(Fp, kappa, G0_y, G_star, delta_opt, legacy_factor=legacy_factor)
    Fp_x_eff = Fp_y_eff

    four_g_sq = kappa * Fp * DW * G_EG
    wc_ratio = float(2.0 * np.sqrt(four_g_sq) / (kappa + G0_z + 2.0 * G_star))

    p_Gz, p_Gy, p_Gx, tau_init = gilardoni_init_exact(
        d, Fp_z_eff, Fp_y_eff, Fp_x_eff, DW=DW,
        omega_mw_fc=(20e6 if mw_assist else 0.0), T1_4K=T1_4K_S,
    )
    tau_S0 = 1.0 / (d["k_Sy"] + 2.0 * d["k_Sz"])
    t_init_s = 3.0 * tau_init + 3.0 * tau_S0
    t_rep_sc = t_init_s + 50e-9 + 20e-9
    t_rep_bk = t_init_s + 100e-9 + 60e-9

    G_rad_z = (1.0 + Fp_z_eff * DW) * G_EG
    G_tot_z = G_rad_z + k_Ez
    tau_z_ns = 1.0 / G_tot_z
    f_cav_z = (Fp_z_eff * DW) / (1.0 + Fp_z_eff * DW)

    G_rad_y = (1.0 + Fp_y_eff * DW) * G_EG
    f_cav_y = (Fp_y_eff * DW) / (1.0 + Fp_y_eff * DW)

    V_hom = V_hom_kb(tau_z_ns * 1e-9, G_star * 1e9, sig_sd_MHz * 1e6)
    theta_pd = 1.0 + 2.0 * G_star * tau_z_ns
    C_sc = V_hom
    C_bk = V_hom / theta_pd
    if T_se_ns is not None:
        C_bk *= float(np.exp(-2.0 * (t_bk_sep_ns / T_se_ns) ** 1.81))

    sig_max = tau_z_ns / (2.0 * np.sqrt(np.log(2.0)))
    sig_min = min(0.015, 0.1 * sig_max)
    cache = {}

    def eval_sig(sig_ns):
        key = round(sig_ns, 6)
        if key in cache:
            return cache[key]
        P0, P1, P2p, Pisc_z, p_emit, p_de = bright_lindblad_ns(G_rad_z, k_Ez, G_star, sig_ns, shape)
        Pph_y, Pisc_y, Poff = dark_lindblad_ns(G_rad_y, k_Ey, G_star, delta_opt, sig_ns, shape)
        p_b = p_emit * f_cav_z * eta_ext
        p_b1 = P1 * f_cav_z * eta_ext
        p_dk = Pph_y * f_cav_y * eta_ext

        def click_C(pA, pB, Vp):
            return (1.0 - p_d) * (
                0.5 * pA * (1.0 - pB) + 0.5 * (1.0 - pA) * pB + 0.25 * (1.0 + Vp) * pA * pB
            ) + p_d * (1.0 - p_d) * (1.0 - pA) * (1.0 - pB)

        def sc_tot(pA, pB, Vp):
            return 2.0 * click_C(pA, pB, Vp)

        branches_sc = (
            ("+", p_Gy, alpha, 1.0 - alpha, +1.0),
            ("-", p_Gz, 1.0 - alpha, alpha, -1.0),
            ("x", p_Gx, 0.0, 0.0, 0.0),
        )
        a00 = a01 = a10 = a11 = a12 = p_leak_sc = 0.0
        for tA, wA, bA, dA, sA in branches_sc:
            for tB, wB, bB, dB, sB in branches_sc:
                w = wA * wB
                if w == 0.0:
                    continue
                if tA != "x" and tB != "x":
                    a00 += w * (bA * bB) * click_C(p_b, p_b, V_hom)
                    a01 += w * (bA * dB) * click_C(p_b, p_dk, 0.0)
                    a10 += w * (dA * bB) * click_C(p_dk, p_b, 0.0)
                    a11 += w * (dA * dB) * click_C(p_dk, p_dk, 0.0)
                    a12 += w * (sA * sB * np.sqrt(bA * dA * bB * dB)) * 0.5 * p_b1 * (1.0 - p_d) * (1.0 - Poff) * C_sc
                elif tA == "x" and tB != "x":
                    p_leak_sc += w * (bB * click_C(0.0, p_b, 0.0) + dB * click_C(0.0, p_dk, 0.0))
                elif tA != "x" and tB == "x":
                    p_leak_sc += w * (bA * click_C(p_b, 0.0, 0.0) + dA * click_C(p_dk, 0.0, 0.0))
                else:
                    p_leak_sc += w * click_C(0.0, 0.0, 0.0)
        p_c = a00 + a01 + a10 + a11 + p_leak_sc
        F_sc = float(0.5 * (a01 + a10 + 2.0 * a12) / p_c)
        rho_sc = np.array([[a00, 0, 0, 0], [0, a01, a12, 0], [0, a12, a10, 0], [0, 0, 0, a11 + p_leak_sc]], dtype=complex) / p_c
        S_sc = horodecki_S(rho_sc)
        p_succ_sc = 2.0 * p_c

        branches_bk = (
            ("+", p_Gy, 0.5, 0.5, +1.0),
            ("-", p_Gz, 0.5, 0.5, -1.0),
            ("x", p_Gx, 0.0, 0.0, 0.0),
        )
        w00 = w01 = w10 = w11 = w12 = p_leak_bk = 0.0
        p_R1_01 = sc_tot(p_b, p_dk, 0.0)
        p_R2_10 = (1.0 - Pisc_y) * sc_tot(p_dk, p_b, 0.0) + Pisc_y * sc_tot(p_dk, 0.0, 0.0)
        p_00_R1R2 = sc_tot(p_b, p_b, V_hom) * sc_tot(p_dk, p_dk, 0.0)
        p_x_b = sc_tot(p_b, 0.0, 0.0) * sc_tot(p_dk, 0.0, 0.0)
        for tA, wA, bA, dA, sA in branches_bk:
            for tB, wB, bB, dB, sB in branches_bk:
                w = wA * wB
                if w == 0.0:
                    continue
                if tA != "x" and tB != "x":
                    w00 += w * 0.25 * p_00_R1R2
                    w11 += w * 0.25 * p_00_R1R2
                    w10 += w * 0.25 * p_R1_01 * p_R2_10
                    w01 += w * 0.25 * p_R1_01 * p_R2_10
                    w12 += w * (sA * sB) * 0.25 * (p_b1**2) * ((1.0 - p_d) ** 2) * ((1.0 - Poff) ** 2) * C_bk
                elif (tA == "x") ^ (tB == "x"):
                    p_leak_bk += w * p_x_b
                else:
                    p_leak_bk += w * (sc_tot(0.0, 0.0, 0.0) ** 2)
        p_succ_bk = w00 + w01 + w10 + w11 + p_leak_bk
        F_bk = float(0.5 * (w01 + w10 + 2.0 * w12) / p_succ_bk)
        rho_bk = np.array([[w00, 0, 0, 0], [0, w01, w12, 0], [0, w12, w10, 0], [0, 0, 0, w11 + p_leak_bk]], dtype=complex) / p_succ_bk
        S_bk = horodecki_S(rho_bk)
        out = (F_sc, S_sc, p_succ_sc, F_bk, S_bk, p_succ_bk)
        cache[key] = out
        return out

    res_sc = minimize_scalar(lambda x: -eval_sig(10.0**x)[0], bounds=(np.log10(sig_min), np.log10(sig_max)),
                             method="bounded", options={"xatol": 2.5e-2})
    res_bk = minimize_scalar(lambda x: -eval_sig(10.0**x)[3], bounds=(np.log10(sig_min), np.log10(sig_max)),
                             method="bounded", options={"xatol": 2.5e-2})
    os_ = eval_sig(10.0**res_sc.x)
    ob_ = eval_sig(10.0**res_bk.x)
    return dict(
        Fp=Fp, Fp_z_eff=Fp_z_eff, Fp_y_eff=Fp_y_eff, wc_ratio=wc_ratio, V_hom=V_hom, theta_pd=theta_pd,
        F_init=p_Gy, t_init_us=t_init_s * 1e6,
        F_sc=os_[0], S_sc=os_[1], p_sc=os_[2], r_sc=os_[2] / t_rep_sc, sig_sc=10.0**res_sc.x,
        F_bk=ob_[3], S_bk=ob_[4], p_bk=ob_[5], r_bk=ob_[5] / t_rep_bk, sig_bk=10.0**res_bk.x,
    )


def scan_fp_window(d, Fp_grid, **kwargs):
    pts = [eval_full_exact(d, fp, **kwargs) for fp in Fp_grid]
    pb = pts[int(np.argmax([p["F_bk"] for p in pts]))]
    ps = pts[int(np.argmax([p["F_sc"] for p in pts]))]
    S_bk_max = max(p["S_bk"] for p in pts)
    S_sc_max = max(p["S_sc"] for p in pts)
    def win(key, thr):
        idx = [i for i, p in enumerate(pts) if p[key] > thr]
        return f"[{Fp_grid[idx[0]]:.1f},{Fp_grid[idx[-1]]:.1f}]" if idx else "CLOSED"
    return dict(
        pb=pb, ps=ps, S_bk_max=S_bk_max, S_sc_max=S_sc_max,
        w_bk5=win("F_bk", 0.5), w_bkS=win("S_bk", 2.0), w_bk9=win("F_bk", 0.9),
        w_sc5=win("F_sc", 0.5), w_scS=win("S_sc", 2.0),
    )


def verify_module5a_cavity_and_init():
    print("\n=== MODULE 5A: Exact 3-State Bad-Emitter Purcell Check & 7-Level f_C Initialization ===")
    # 1. Verify exact detuned bad-emitter Purcell formula (0.25 factor) against 3-state Lindblad ME
    kappa, Gamma0, Gamma_star, g = 10.0, 0.35, 0.8, 0.05
    Fp_equiv = (4.0 * g**2) / kappa
    for delta in (0.0, 2.0, 5.0, 9.1):
        H = np.array([[0, 0, 0], [0, delta, g], [0, g, 0]], dtype=complex)
        L_kap = np.zeros((3, 3), dtype=complex); L_kap[0, 2] = np.sqrt(kappa)
        L_em  = np.zeros((3, 3), dtype=complex); L_em[0, 1]  = np.sqrt(Gamma0)
        L_pd  = np.zeros((3, 3), dtype=complex); L_pd[1, 1]  = np.sqrt(2.0 * Gamma_star)
        L = vec_lindbladian(H, [L_kap, L_em, L_pd])
        idx = [4, 8, 7, 5]
        y_int = -np.linalg.solve(L[np.ix_(idx, idx)], np.array([1.0, 0.0, 0.0, 0.0], dtype=complex))
        beta = float(np.real(kappa * y_int[1]))
        G_eff_me = Gamma0 * beta / (1.0 - beta)
        G_eff_ana = detuned_purcell_eff(Fp_equiv, kappa, Gamma0, Gamma_star, delta, legacy_factor=0.25)
        rel_err = abs(G_eff_me - G_eff_ana) / G_eff_me
        print(f"  3-state JC check delta={delta:4.1f}: ME={G_eff_me:.6e}, exact_0.25={G_eff_ana:.6e} (rel_err={rel_err:.2e})")
        assert rel_err < 2e-4
    # Confirm delta=0 symmetry: Fp_eff(0) == Fp / (1 + (G0 + 2*G*)/kappa)
    assert abs(detuned_purcell_eff(20.0, kappa, Gamma0, Gamma_star, 0.0) - 20.0 / (1.0 + (Gamma0 + 2.0 * Gamma_star) / kappa)) < 1e-14

    # 2. Bright-state inversion & self-consistent f_C MW-assisted initialization (Fp=20, Q=3e5, Dopt=1.45 GHz)
    nu0_GHz = 500e3
    kap_nb = 2.0 * np.pi * (nu0_GHz / Q_NB_TARGET)
    delta_145 = 2.0 * np.pi * 1.45
    print("  Self-consistent 7-level initialization at Fp=20, Q=3e5, Delta_opt=1.45 GHz (DW=0.5):")
    for name, d in DEFECTS_S1.items():
        lam_z0 = d["G_EG"] / d["k_Ez"]
        lam_y0 = d["G_EG"] / d["k_Ey"]
        G0_z = (d["G_EG"] + d["k_Ez"]) * 1e-9
        G0_y = (d["G_EG"] + d["k_Ey"]) * 1e-9
        Fp_z = 20.0 / (1.0 + G0_z / kap_nb)
        Fp_y = detuned_purcell_eff(20.0, kap_nb, G0_y, 0.0, delta_145)
        _, F0, _, t0 = gilardoni_init_exact(d, 0.0, 0.0, 0.0)
        _, F_bb, _, t_bb = gilardoni_init_exact(d, 20.0, 20.0, 20.0)
        _, F_nb, _, t_nb = gilardoni_init_exact(d, Fp_z, Fp_y, Fp_y, omega_mw_fc=0.0)
        _, F_mw, _, t_mw = gilardoni_init_exact(d, Fp_z, Fp_y, Fp_y, omega_mw_fc=20e6)
        _, F_asym, _, t_asym = gilardoni_init_exact(d, 20.0, 0.05, 0.05, omega_mw_fc=20e6)
        print(f"    {name:7s}: Lam_z={lam_z0:5.2f}, Lam_y={lam_y0:.2f} | Bare={t0*1e6:.2f}us | "
              f"BB={t_bb*1e6:.2f}us | NB+fC(D=1.45) F={F_mw:.4f} ({t_mw*1e6:.2f}us, {t_bb/t_mw:.2f}x) | "
              f"Asymp(Fp_x->0) {t_bb/t_asym:.2f}x")
        assert t_bb / t_mw > 1.6
        if name == "DefJ19":
            assert abs(lam_z0 / lam_y0 - 35.185) < 0.05
            assert 1.90 < t_bb / t_mw < 2.00
            assert t_bb / t_asym > 4.4


def verify_module5b_delta_opt_sweep():
    print("\n=== MODULE 5B: Explicit Delta_opt Sweep [0, 3.0 GHz] (DefJ19, PD=0, SD=100 MHz) ===")
    dJ = DEFECTS_S1["DefJ19"]
    Fp_scan = np.geomspace(1.0, 120.0, 24)
    Fp_scan60 = np.geomspace(1.0, 60.0, 20)

    # 1. Explicit Delta_opt = 0 check on F_P in [1, 60] (Gilardoni et al. equal-ZFS assumption)
    r0_exact = scan_fp_window(dJ, Fp_scan60, dnu_pd_MHz=0.0, sig_sd_MHz=100.0, Delta_opt_GHz=0.0, Q_cav=Q_NB_TARGET, mw_assist=True)
    r0_legacy = scan_fp_window(dJ, Fp_scan60, dnu_pd_MHz=0.0, sig_sd_MHz=100.0, Delta_opt_GHz=0.0, Q_cav=Q_NB_TARGET, mw_assist=True, legacy_factor=0.5)
    print(f"  Delta_opt=0 (Fp in [1,60], Q=3e5): exact_0.25 BK={r0_exact['pb']['F_bk']:.4f}, SC={r0_exact['ps']['F_sc']:.4f} | "
          f"legacy_0.5 BK={r0_legacy['pb']['F_bk']:.4f}, SC={r0_legacy['ps']['F_sc']:.4f}")
    assert r0_exact["pb"]["F_bk"] < 0.24
    assert r0_exact["ps"]["F_sc"] < 0.12
    assert abs(r0_legacy["pb"]["F_bk"] - 0.2339) < 0.002
    assert abs(r0_legacy["ps"]["F_sc"] - 0.0978) < 0.002

    # Verify Delta_opt=0 single-click stays < 0.25 across all alpha in [0.05, 0.50]
    sc_alpha_max = max(
        eval_full_exact(dJ, 10.0, dnu_pd_MHz=0.0, sig_sd_MHz=100.0, Delta_opt_GHz=0.0, Q_cav=Q_NB_TARGET, alpha=a)["F_sc"]
        for a in (0.05, 0.10, 0.20, 0.35, 0.50)
    )
    print(f"  Delta_opt=0 (Fp=10, Q=3e5) max SC fidelity over alpha in [0.05,0.50]: {sc_alpha_max:.4f} (< 0.25)")
    assert sc_alpha_max < 0.25

    # 2. Full Delta_opt sweep for BOTH NB Q=3e5 (60x measured) and measured max BB Q=5000
    dopt_grid = (0.0, 0.15, 0.25, 0.50, 0.75, 0.955, 1.45, 1.91, 3.00)
    Fp_sweep = np.geomspace(1.0, 120.0, 18)
    dopt_cache = {}
    for label_q, qcav, mwa in (
        ("Narrowband Q=3e5 (60x measured Q=5000)", Q_NB_TARGET, True),
        ("Measured Record Q=5000 (Fröch et al.)", Q_MEAS_MAX, False),
    ):
        print(f"  -- {label_q} --")
        for dopt in dopt_grid:
            grid = Fp_scan if dopt in (0.955, 1.45, 3.00) else Fp_sweep
            r = scan_fp_window(dJ, grid, dnu_pd_MHz=0.0, sig_sd_MHz=100.0, Delta_opt_GHz=dopt, Q_cav=qcav, mw_assist=mwa)
            dopt_cache[(qcav, dopt)] = r
            pb, ps = r["pb"], r["ps"]
            print(f"    Dopt={dopt:5.3f} GHz | BK Fmax={pb['F_bk']:.4f} (Smax={r['S_bk_max']:.3f}, V={pb['V_hom']:.2f}, Fp*={pb['Fp']:4.1f}) "
                  f"F>.5:{r['w_bk5']:11s} S>2:{r['w_bkS']:11s} | SC Fmax={ps['F_sc']:.4f} (Smax={r['S_sc_max']:.3f}, Fp*={ps['Fp']:4.1f}) F>.5:{r['w_sc5']}")
            if dopt == 0.0:
                assert r["w_bk5"] == "CLOSED" and r["w_sc5"] == "CLOSED"
            if dopt == 1.45 and qcav == Q_NB_TARGET:
                assert pb["F_bk"] > 0.83 and r["S_bk_max"] > 2.34
            if dopt == 1.45 and qcav == Q_MEAS_MAX:
                assert pb["F_bk"] > 0.78 and r["S_bk_max"] > 2.20

    # 3. Critical minimum optical splittings Delta_opt^min (tight brackets, exact brentq)
    def root_dopt(pd, sd, qcav, mwa, key, thr, lo, hi, fp_root):
        def f(dopt):
            r = scan_fp_window(dJ, fp_root, dnu_pd_MHz=pd, sig_sd_MHz=sd, Delta_opt_GHz=dopt, Q_cav=qcav, mw_assist=mwa)
            return (r["pb"]["F_bk"] if key == "F_bk" else r["S_bk_max"] if key == "S_bk"
                    else r["ps"]["F_sc"] if key == "F_sc" else r["S_sc_max"]) - thr
        return float(brentq(f, lo, hi, xtol=1e-2))

    thresholds = [
        ("NB Q=3e5, SD=100, PD=0  -> F_BK > 0.5", 0.0,   100.0, Q_NB_TARGET, True,  "F_bk", 0.5, 0.13, 0.19, np.array([1.0, 1.5, 2.5])),
        ("NB Q=3e5, SD=100, PD=0  -> F_SC > 0.5", 0.0,   100.0, Q_NB_TARGET, True,  "F_sc", 0.5, 0.20, 0.28, np.array([1.0, 1.5, 2.5])),
        ("NB Q=3e5, SD=100, PD=0  -> S_BK > 2.0", 0.0,   100.0, Q_NB_TARGET, True,  "S_bk", 2.0, 0.36, 0.48, np.array([1.0, 1.5, 2.2, 3.5])),
        ("NB Q=3e5, SD=100, PD=0  -> S_SC > 2.0", 0.0,   100.0, Q_NB_TARGET, True,  "S_sc", 2.0, 1.40, 1.65, np.array([6.0, 8.5, 11.0, 14.0])),
        ("NB Q=3e5, SD=50,  PD=0  -> F_BK > 0.9", 0.0,   50.0,  Q_NB_TARGET, True,  "F_bk", 0.9, 1.75, 2.05, np.array([4.0, 6.0, 8.5, 12.0])),
        ("BB Q=5k,  SD=100, PD=0  -> F_BK > 0.5", 0.0,   100.0, Q_MEAS_MAX,  False, "F_bk", 0.5, 0.13, 0.20, np.array([1.0, 1.5, 2.5])),
        ("BB Q=5k,  SD=100, PD=0  -> S_BK > 2.0", 0.0,   100.0, Q_MEAS_MAX,  False, "S_bk", 2.0, 0.40, 0.52, np.array([1.0, 1.5, 2.2, 3.5])),
        ("NB Q=3e5, SD=100, PD=256-> F_BK > 0.5", 256.0, 100.0, Q_NB_TARGET, True,  "F_bk", 0.5, 1.20, 1.38, np.array([6.0, 10.0, 14.0, 18.0])),
    ]
    print("  Critical minimum optical splittings Delta_opt^min:")
    for lbl, pd, sd, qcav, mwa, key, thr, lo, hi, fpg in thresholds:
        val = root_dopt(pd, sd, qcav, mwa, key, thr, lo, hi, fpg)
        print(f"    {lbl:42s}: {val:.3f} GHz")
        if "PD=0  -> F_BK > 0.5" in lbl and qcav == Q_NB_TARGET:
            assert 0.14 < val < 0.18
        if "PD=0  -> S_BK > 2.0" in lbl and qcav == Q_NB_TARGET:
            assert 0.38 < val < 0.45
        if "PD=256-> F_BK > 0.5" in lbl:
            assert 1.20 < val < 1.38
    return dopt_cache


def verify_module5c_white_phonon_law(dopt_cache=None):
    print("\n=== MODULE 5C: Corrected White et al. (36 + 220 T) MHz Law & Phonon-Dephasing Tolerance ===")
    dJ = DEFECTS_S1["DefJ19"]
    Fp_scan = np.geomspace(1.0, 120.0, 24)
    dopt_cache = dopt_cache or {}

    # 1. Regression check on legacy_0.5 code at White+21 1K (36+220 = 256 MHz) confirming reviewer's 0.50 / 0.48
    r1k_leg = scan_fp_window(dJ, np.geomspace(1.0, 60.0, 16), dnu_pd_MHz=white_linewidth_MHz(1.0), sig_sd_MHz=100.0,
                             Delta_opt_GHz=1.45, Q_cav=Q_NB_TARGET, mw_assist=True, legacy_factor=0.5)
    print(f"  Legacy_0.5 regression at White 1K (256 MHz, NB Q=3e5): "
          f"BK Fmax={r1k_leg['pb']['F_bk']:.4f} ({r1k_leg['w_bk5']}), SC Fmax={r1k_leg['ps']['F_sc']:.4f} ({r1k_leg['w_sc5']})")
    assert r1k_leg["pb"]["F_bk"] < 0.50 and r1k_leg["ps"]["F_sc"] < 0.49

    # 2. Exact_0.25 evaluation across White et al. (36 + (220+-29) T) MHz regimes + zero-PD reference
    scenarios = [
        ("5K White (36+220*5=1136 MHz), SD=100, D=1.45, BB Q=5k",    white_linewidth_MHz(5.0),        100.0, 1.45, Q_MEAS_MAX,  False),
        ("5K White (1136 MHz),          SD=100, D=1.45, NB Q=3e5",   white_linewidth_MHz(5.0),        100.0, 1.45, Q_NB_TARGET, True),
        ("1K White (36+220*1=256 MHz),  SD=100, D=1.45, BB Q=5k",    white_linewidth_MHz(1.0),        100.0, 1.45, Q_MEAS_MAX,  False),
        ("1K White (256 MHz),           SD=100, D=1.45, NB Q=3e5",   white_linewidth_MHz(1.0),        100.0, 1.45, Q_NB_TARGET, True),
        ("1K White +1sig (285 MHz),     SD=100, D=1.45, NB Q=3e5",   white_linewidth_MHz(1.0, 249.0), 100.0, 1.45, Q_NB_TARGET, True),
        ("1K White (256 MHz),           SD=100, D=0.955,NB Q=3e5",   white_linewidth_MHz(1.0),        100.0, 0.955,Q_NB_TARGET, True),
        ("1K lifetime-sub (220 MHz),    SD=100, D=1.45, BB Q=5k",    220.0,                           100.0, 1.45, Q_MEAS_MAX,  False),
        ("1K lifetime-sub (220 MHz),    SD=100, D=1.45, NB Q=3e5",   220.0,                           100.0, 1.45, Q_NB_TARGET, True),
        ("0.3K White (36+220*.3=102MHz),SD=100, D=1.45, NB Q=3e5",   white_linewidth_MHz(0.3),        100.0, 1.45, Q_NB_TARGET, True),
        ("T->0 White floor (36 MHz),    SD=100, D=1.45, BB Q=5k",    white_linewidth_MHz(0.0),        100.0, 1.45, Q_MEAS_MAX,  False),
        ("T->0 White floor (36 MHz),    SD=100, D=1.45, NB Q=3e5",   white_linewidth_MHz(0.0),        100.0, 1.45, Q_NB_TARGET, True),
        ("PD=0 (unshown), SD=950(B-ctr),D=1.45, NB Q=3e5",           0.0,                             950.0, 1.45, Q_NB_TARGET, True),
        ("PD=0 (unshown), SD=100,       D=1.45, BB Q=5k",            0.0,                             100.0, 1.45, Q_MEAS_MAX,  False),
        ("PD=0 (unshown), SD=100,       D=1.45, NB Q=3e5",           0.0,                             100.0, 1.45, Q_NB_TARGET, True),
        ("PD=0 (unshown), SD=50,        D=1.45, NB Q=3e5",           0.0,                             50.0,  1.45, Q_NB_TARGET, True),
        ("PD=0 (unshown), SD=50,        D=3.00, NB Q=3e5",           0.0,                             50.0,  3.00, Q_NB_TARGET, True),
    ]
    res = {}
    for lbl, pd, sd, dopt, qcav, mwa in scenarios:
        if pd == 0.0 and sd == 100.0 and (qcav, dopt) in dopt_cache:
            r = dopt_cache[(qcav, dopt)]
        else:
            r = scan_fp_window(dJ, Fp_scan, dnu_pd_MHz=pd, sig_sd_MHz=sd, Delta_opt_GHz=dopt, Q_cav=qcav, mw_assist=mwa)
        res[lbl] = r
        pb, ps = r["pb"], r["ps"]
        print(f"  {lbl}")
        print(f"    BK: Fmax={pb['F_bk']:.4f} (Smax={r['S_bk_max']:.3f}, V={pb['V_hom']:.2f}, Fp*={pb['Fp']:4.1f}, 4g/k={pb['wc_ratio']:.2f}) "
              f"F>.5:{r['w_bk5']:11s} S>2:{r['w_bkS']:11s} F>.9:{r['w_bk9']} | "
              f"SC: Fmax={ps['F_sc']:.4f} (Smax={r['S_sc_max']:.3f}, Fp*={ps['Fp']:4.1f}) F>.5:{r['w_sc5']}")

    assert res["5K White (36+220*5=1136 MHz), SD=100, D=1.45, BB Q=5k"]["w_bk5"] == "CLOSED"
    assert res["5K White (1136 MHz),          SD=100, D=1.45, NB Q=3e5"]["w_bk5"] == "CLOSED"
    assert res["1K White (36+220*1=256 MHz),  SD=100, D=1.45, BB Q=5k"]["w_bk5"] == "CLOSED"
    assert res["1K White (256 MHz),           SD=100, D=1.45, NB Q=3e5"]["w_bkS"] == "CLOSED"
    assert res["1K White +1sig (285 MHz),     SD=100, D=1.45, NB Q=3e5"]["w_sc5"] == "CLOSED"
    assert res["1K White (256 MHz),           SD=100, D=0.955,NB Q=3e5"]["w_bk5"] == "CLOSED"
    assert res["T->0 White floor (36 MHz),    SD=100, D=1.45, BB Q=5k"]["w_bkS"] == "CLOSED"
    assert res["PD=0 (unshown), SD=100,       D=1.45, NB Q=3e5"]["pb"]["F_bk"] > 0.83
    assert res["PD=0 (unshown), SD=50,        D=3.00, NB Q=3e5"]["pb"]["F_bk"] > 0.92

    # 3. Exact maximum tolerable pure phonon dephasing dnu_PD^max (tight brackets)
    def root_pd(dopt, qcav, mwa, key, thr, lo, hi, fpg, tse=None):
        def f(pd):
            r = scan_fp_window(dJ, fpg, dnu_pd_MHz=pd, sig_sd_MHz=100.0, Delta_opt_GHz=dopt,
                               Q_cav=qcav, mw_assist=mwa, T_se_ns=tse)
            return (r["pb"]["F_bk"] if key == "F_bk" else r["S_bk_max"] if key == "S_bk" else r["ps"]["F_sc"]) - thr
        return float(brentq(f, lo, hi, xtol=2.0))

    pd_cuts = [
        ("NB Q=3e5, D=1.45 -> F_BK > 0.5",            1.45, Q_NB_TARGET, True,  "F_bk", 0.5, 270.0, 320.0, np.array([6.0, 10.0, 14.0, 18.0]), None),
        ("NB Q=3e5, D=1.45 -> F_SC > 0.5",            1.45, Q_NB_TARGET, True,  "F_sc", 0.5, 250.0, 300.0, np.array([5.0, 8.0, 12.0, 16.0]), None),
        ("NB Q=3e5, D=1.45 -> S_BK > 2.0 (CHSH)",     1.45, Q_NB_TARGET, True,  "S_bk", 2.0, 50.0,  85.0,  np.array([6.0, 10.0, 14.0, 18.0]), None),
        ("NB Q=3e5, D=1.45 (Tse=228ns) -> S_BK > 2",  1.45, Q_NB_TARGET, True,  "S_bk", 2.0, 38.0,  68.0,  np.array([6.0, 10.0, 14.0, 18.0]), 228.0),
        ("BB Q=5k,  D=1.45 -> F_BK > 0.5",            1.45, Q_MEAS_MAX,  False, "F_bk", 0.5, 190.0, 235.0, np.array([4.0, 7.0, 10.0, 14.0]), None),
        ("BB Q=5k,  D=1.45 -> F_SC > 0.5",            1.45, Q_MEAS_MAX,  False, "F_sc", 0.5, 170.0, 210.0, np.array([3.5, 6.0, 9.0, 12.0]), None),
        ("BB Q=5k,  D=1.45 -> S_BK > 2.0 (CHSH)",     1.45, Q_MEAS_MAX,  False, "S_bk", 2.0, 22.0,  46.0,  np.array([4.0, 7.0, 10.0, 14.0]), None),
        ("NB Q=3e5, D=0.955 -> S_BK > 2.0 (CHSH)",    0.955,Q_NB_TARGET, True,  "S_bk", 2.0, 20.0,  46.0,  np.array([5.0, 8.0, 12.0, 16.0]), None),
    ]
    print("  Maximum tolerable pure phonon dephasing dnu_PD^max (SD=100 MHz):")
    for lbl, dopt, qcav, mwa, key, thr, lo, hi, fpg, tse in pd_cuts:
        val = root_pd(dopt, qcav, mwa, key, thr, lo, hi, fpg, tse)
        print(f"    {lbl:44s}: {val:5.1f} MHz")
        if "BB Q=5k,  D=1.45 -> S_BK > 2.0" in lbl:
            assert val < 36.0
        if "NB Q=3e5, D=1.45 -> S_BK > 2.0" in lbl:
            assert 60.0 < val < 75.0


def verify_module5d_six_defects_and_gaps():
    print("\n=== MODULE 5D: Six-Defect Frontier vs Delta_opt, Hardware Gap Ratios, Hahn Echo & alpha ===")
    q_gap = Q_NB_TARGET / Q_MEAS_MAX
    print(f"  Hardware cavity-Q gap: Q_NB / Q_meas_max = {Q_NB_TARGET:.0e} / {Q_MEAS_MAX:.0f} = {q_gap:.1f}x "
          f"({Q_NB_TARGET/Q_MEAS_COUPLED:.0f}x vs coupled Q=2500)")
    assert abs(q_gap - 60.0) < 1e-12

    for lbl, dopt, qcav, mwa, eta_ext in (
        ("NB Q=3e5, Dopt=0.000 GHz (Gilardoni equal-ZFS), eta=0.40", 0.0,   Q_NB_TARGET, True,  0.40),
        ("NB Q=3e5, Dopt=0.955 GHz (D_ES=0.5 D_GS),       eta=0.40", 0.955, Q_NB_TARGET, True,  0.40),
        ("NB Q=3e5, Dopt=1.450 GHz (NV/VB- benchmark),    eta=0.40", 1.45,  Q_NB_TARGET, True,  0.40),
        ("NB Q=3e5, Dopt=1.910 GHz (D_ES=0),              eta=0.40", 1.91,  Q_NB_TARGET, True,  0.40),
        ("BB Q=5k,  Dopt=1.450 GHz (measured Q=5000),     eta=0.40", 1.45,  Q_MEAS_MAX,  False, 0.40),
        ("NB Q=3e5, Dopt=1.450 GHz (remote lossy link),   eta=0.05", 1.45,  Q_NB_TARGET, True,  0.05),
    ):
        print(f"  -- {lbl} (Fp=10, PD=0 [unshown], SD=100 MHz) --")
        for name, d in DEFECTS_S1.items():
            p = eval_full_exact(d, 10.0, dnu_pd_MHz=0.0, sig_sd_MHz=100.0, Delta_opt_GHz=dopt,
                                Q_cav=qcav, eta_ext=eta_ext, mw_assist=mwa)
            ec_sc = eta_link_crit(p["F_sc"])
            ec_bk = eta_link_crit(p["F_bk"])
            t2_sc = 2.0 * ec_sc / p["r_sc"] * 1e6 if np.isfinite(ec_sc) else float("inf")
            t2_bk = 2.0 * ec_bk / p["r_bk"] * 1e6 if np.isfinite(ec_bk) else float("inf")
            gap_bk = t2_bk / T_DD_RT_US if np.isfinite(t2_bk) else float("inf")
            print(f"    {name:7s}: F_init={p['F_init']:.3f} (t={p['t_init_us']:4.1f}us) | "
                  f"SC F={p['F_sc']:.3f} (S={p['S_sc']:.2f}, r={p['r_sc']/1e3:6.2f}kHz, T2={t2_sc:7.1f}us) | "
                  f"BK F={p['F_bk']:.3f} (S={p['S_bk']:.2f}, r={p['r_bk']/1e3:6.2f}kHz, T2={t2_bk:7.1f}us, {gap_bk:6.1f}x RT T_DD)")
            if dopt == 0.0:
                assert p["F_bk"] < 0.25 and p["F_sc"] < 0.20
            if dopt == 1.45 and qcav == Q_NB_TARGET and eta_ext == 0.40:
                if name in ("Def3981", "Def3744", "Def4"):
                    assert p["F_sc"] < 0.50
                if name == "Def12":
                    assert 130.0 < t2_bk < 155.0
                    assert t2_bk / T_DD_RT_US > 120.0
                if name == "Def15":
                    assert p["F_bk"] > 0.82

    # Hahn-echo intra-round decoherence (DefJ19, Fp=10, Q=3e5, Dopt=1.45, PD=0)
    dJ = DEFECTS_S1["DefJ19"]
    print("  -- Barrett-Kok Intra-Round Hahn-Echo Decoherence (DefJ19, Fp=10, Q=3e5, Dopt=1.45, PD=0) --")
    for lbl, tse, tsep in (
        ("Ideal", None, 60.0),
        ("Nat hBN (T_SE=228ns), t_sep=60ns", 228.0, 60.0),
        ("Nat hBN (T_SE=228ns), t_sep=25ns", 228.0, 25.0),
        ("h10B15N (T_SE=488ns), t_sep=60ns", 488.0, 60.0),
        ("h10B15N (T_SE=488ns), t_sep=25ns", 488.0, 25.0),
    ):
        p = eval_full_exact(dJ, 10.0, dnu_pd_MHz=0.0, sig_sd_MHz=100.0, Delta_opt_GHz=1.45,
                            Q_cav=Q_NB_TARGET, T_se_ns=tse, t_bk_sep_ns=tsep)
        print(f"    {lbl:34s}: F_BK={p['F_bk']:.4f} (S={p['S_bk']:.3f})")
        if tse == 228.0 and tsep == 60.0:
            assert p["F_bk"] < 0.785
        if tse == 488.0 and tsep == 25.0:
            assert p["F_bk"] > 0.825

    # Single-click non-monotonic alpha-amplification (DefJ19 & Def12)
    print("  -- Single-Click Non-Monotonic alpha-Amplification (Fp=10, Q=3e5, Dopt=1.45, PD=0, eta=0.40) --")
    f_sc_alpha = {}
    t2_12_min = float("inf")
    for alpha in (0.03, 0.05, 0.10, 0.15, 0.20, 0.25):
        pJ = eval_full_exact(dJ, 10.0, dnu_pd_MHz=0.0, sig_sd_MHz=100.0, Delta_opt_GHz=1.45, Q_cav=Q_NB_TARGET, alpha=alpha)
        p12 = eval_full_exact(DEFECTS_S1["Def12"], 10.0, dnu_pd_MHz=0.0, sig_sd_MHz=100.0, Delta_opt_GHz=1.45, Q_cav=Q_NB_TARGET, alpha=alpha)
        t2_12 = 2.0 * eta_link_crit(p12["F_sc"]) / p12["r_sc"] * 1e6
        t2_12_min = min(t2_12_min, t2_12)
        f_sc_alpha[alpha] = pJ["F_sc"]
        print(f"    alpha={alpha:.2f}: DefJ19 F={pJ['F_sc']:.4f} (r={pJ['r_sc']/1e3:.2f}kHz) | "
              f"Def12 F={p12['F_sc']:.4f} (r={p12['r_sc']/1e3:.2f}kHz, T2_req={t2_12:.1f}us, {t2_12/T_DD_RT_US:.1f}x RT T_DD)")
    assert f_sc_alpha[0.10] > f_sc_alpha[0.03] + 0.03
    assert f_sc_alpha[0.10] > f_sc_alpha[0.20] + 0.04
    assert 110.0 < t2_12_min < 130.0  # Still > 100x measured RT T_DD = 1.08 us!


def main():
    t0 = time.time()
    verify_module1_osdp()
    verify_module2_vb()
    verify_module3_pulse_bound()
    verify_module4_coherence_and_humphreys()
    verify_module5a_cavity_and_init()
    dopt_cache = verify_module5b_delta_opt_sweep()
    verify_module5c_white_phonon_law(dopt_cache)
    verify_module5d_six_defects_and_gaps()
    elapsed = time.time() - t0
    print(f"\nALL ASSERTIONS PASSED in {elapsed:.2f} s.")


if __name__ == "__main__":
    main()
