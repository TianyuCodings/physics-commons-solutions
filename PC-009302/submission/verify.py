#!/usr/bin/env python3
"""
Independent Verification Suite for PC-009302 (PC-9302):
Effects of Temperature Fluctuations on Anomalous Transport in Radiation-Era Chiral MHD.

Uses Python 3 standard library, NumPy, and SciPy ONLY (no numba, no network calls).
Verifies every analytical theorem, transport correction, physical early-Universe benchmark
(Lark & Schober 2026, arXiv:2607.22816; Armstrong et al. 2026, arXiv:2605.06795),
and 1D + 2.5D full nonlinear relativistic chiral MHD PDE simulation with convergence checks.
"""
import time
import numpy as np
from scipy.linalg import eigvals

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
    # Benchmark ALSS (2605.06795 Sec. 4.1.2): QED plasma g*=11/2, sigma=100*T, mu5_0=1e-2
    p_alss = exact_chiral_params(5.5)
    etak_alss = 2.0 * ALPHA / (100.0 * np.pi)
    mu5_alss = 1e-2
    Om_alss = C_S / (4.0 * etak_alss * mu5_alss)  # at q = 4 * k_CPI
    w_alss = Om_alss ** 2 / (1.0 + Om_alss ** 2)
    dTh_alss = (15.0 / (4.0 * np.pi ** 2 * 5.5)) * (mu5_alss ** 2) * 0.5 * (1.0 + 0.5 / 3.0)
    B_fixed_alss = np.sqrt((20.0 / (np.pi ** 2 * 5.5)) * (mu5_alss ** 2) * 0.25)

    # Benchmark LS (2607.22816 Sec. IV.A): EW SM plasma g*=106.75, eta*k_mu = alpha^2/(2*pi), mu5_0=1e-2
    p_ls = exact_chiral_params(106.75)
    etak_ls = (ALPHA ** 2) / (2.0 * np.pi)
    mu5_ls = 1e-2
    Om_ls = C_S / (4.0 * etak_ls * mu5_ls)
    w_ls = Om_ls ** 2 / (1.0 + Om_ls ** 2)
    dTh_ls = (15.0 / (4.0 * np.pi ** 2 * 106.75)) * (mu5_ls ** 2) * 0.5 * (1.0 + 0.5 / 3.0)
    B_fixed_ls = np.sqrt((20.0 / (np.pi ** 2 * 106.75)) * (mu5_ls ** 2) * 0.25)
    # Sub-EW viscous acoustic damping crossover temperature T_ac_damp where gamma_nu = (2/3)*nu*q^2 = c_s*q:
    # Pr_M = 1e12 * (1 GeV / T)^4 => (2/3)*Pr_M*(eta*k_mu)*mu5*(q/k_CPI)/c_s = 1
    T_ac_damp_1e2 = ((2.0 / 3.0) * 1e12 * etak_ls * 1e-2 / C_S) ** 0.25  # q = k_CPI, mu5=1e-2
    T_ac_damp_1e1 = ((2.0 / 3.0) * 1e12 * etak_ls * 1e-1 / C_S) ** 0.25  # q = k_CPI, mu5=1e-1

    # Verify thermodynamic first-law cancellation: (2/3)*chi2 * (2*Lambda_H/k_mu) == 1
    for name, p in [("ALSS (g*=5.5)", p_alss), ("LS (g*=106.75)", p_ls)]:
        lam_ratio = 2.0 * (p['C5'] ** 2) / p['C_omega']  # = 2*Lambda_H / k_mu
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
    ev = eigvals(L)
    return ev


def suite_2_static_bloch():
    print("=" * 78)
    print("SUITE 2: STATIC-T0 1D FINITE-q BLOCH, BRAGG RESONANCE, & 3D HOMOGENIZATION")
    print("=" * 78)
    k_cpi, eta, eps = 1.0, 1.0, 0.005
    sig2 = 0.5 * eps ** 2

    # 2a. Exact 1D finite-q formula: dg/(eta*k^2*sig2) = (k_cpi - k)^2 / (q^2 - (k_cpi - 2k)^2)
    print("2a. 1D static Bloch finite-q verification (Prescription A):")
    for k, q in [(0.25, 1.0), (0.50, 1.0), (0.50, 2.0), (2.0 / 3.0, 8.0 / 3.0)]:
        ev = static_bloch_3d(k, 0.0, k_cpi, eta, q, eps, N_modes=6)
        g0 = eta * k * (k_cpi - k)
        idx = np.argmin(np.abs(ev - g0))
        meas = (ev[idx].real - g0) / (eta * k ** 2 * sig2)
        pred = ((k_cpi - k) ** 2) / (q ** 2 - (k_cpi - 2.0 * k) ** 2)
        err = abs(meas - pred)
        print(f"  k={k:.4f}, q={q:.4f} | meas={meas:+.6f} | exact={pred:+.6f} | err={err:.2e}")
        assert err < 2e-3

    # 2b. First-order Bragg degeneracy splitting at q = |k_cpi - 2k|: gamma_+- = gamma_0 * (1 +- eps/2)
    k_br, q_br = 0.25, 0.50
    g0_br = eta * k_br * (k_cpi - k_br)
    ev_br = static_bloch_3d(k_br, 0.0, k_cpi, eta, q_br, eps, N_modes=6)
    near = sorted([e.real for e in ev_br if abs(e.real - g0_br) < 0.05 * g0_br])
    split_meas = 0.5 * (near[-1] - near[0]) / (g0_br * eps)
    print(f"2b. Bragg resonance (k=0.25, q=0.50): first-order splitting/(g0*eps) = {split_meas:.6f} (exact 0.500000)")
    assert abs(split_meas - 0.5) < 1e-4

    # 2c. 3D static homogenization at q >> k: dg/(eta*k^2*sig2) = -(1/2)*sin^2(theta) -> -1/3 isotropic
    print("2c. 3D static effective-medium homogenization (k=0.5, q=40 >> k):")
    iso_accum = []
    for deg in [0, 30, 45, 60, 90]:
        th = np.deg2rad(deg)
        ev = static_bloch_3d(0.5, th, k_cpi, eta, 40.0, eps, N_modes=5)
        g0 = eta * 0.5 * (k_cpi - 0.5)
        idx = np.argmin(np.abs(ev - g0))
        meas = (ev[idx].real - g0) / (eta * 0.25 * sig2)
        pred = -0.5 * (np.sin(th) ** 2)
        iso_accum.append(meas)
        print(f"  theta={deg:2d} deg | meas={meas:+.6f} | exact -0.5*sin^2={pred:+.6f} | err={abs(meas-pred):.2e}")
        assert abs(meas - pred) < 2e-3
    print("SUITE 2 PASSED.\n")


# =============================================================================
# SUITE 3: UNIVERSAL 3D (Omega, theta, k) CROSSOVER MASTER FORMULA & RS PROOF
# =============================================================================
def master_formula_lin(k, theta, k_cpi, Omega):
    """Exact universal 3D linear-acoustic dispersion shift per (eta * sigma_rms^2)."""
    w = Omega ** 2 / (1.0 + Omega ** 2)
    c2 = np.cos(theta) ** 2
    s2 = np.sin(theta) ** 2
    return 1.5 * (1.0 + c2) * w * (4.0 * w - 1.0) * k_cpi * k + (
        -0.5 * s2 + 2.5 * (1.0 + c2) * w - 24.0 * c2 * (w ** 2)
    ) * (k ** 2)


def rs_perturbation_exact_sum(k, theta, k_cpi, eta, q):
    """Exact 2nd-order Rayleigh-Schrodinger perturbation sum in comoving traveling-wave frame."""
    kx, kz = k * np.sin(theta), k * np.cos(theta)
    K0 = np.array([kx, 0.0, kz])
    e1_0 = np.array([kz / k, 0.0, -kx / k])
    e2_0 = np.array([0.0, 1.0, 0.0])
    ep_0 = (e1_0 + 1j * e2_0) / np.sqrt(2.0)
    Lam_0 = eta * k * (k_cpi - k)
    zhat = np.array([0.0, 0.0, 1.0])
    total = -eta * k ** 2
    for s in (+1, -1):
        Ks = np.array([kx, 0.0, kz + s * q])
        km = np.linalg.norm(Ks)
        e1_s = np.array([(kz + s * q) / km, 0.0, -kx / km])
        for lam in (+1, -1):
            es = (e1_s + 1j * lam * e2_0) / np.sqrt(2.0)
            Lam_s = 1j * s * C_S * q - eta * km ** 2 + lam * eta * k_cpi * km
            F_s = 3.0 * C_S * np.cross(zhat, es) + eta * (lam * km) * es
            M_0s = k * np.vdot(ep_0, F_s)
            F_0 = 3.0 * C_S * np.cross(zhat, ep_0) + eta * k * ep_0
            M_s0 = lam * km * np.vdot(es, F_0)
            total += 0.5 * (M_0s * M_s0 / (Lam_0 - Lam_s)).real
    return total / eta


def traveling_bloch_3d(k, theta, k_cpi, eta, q, eps, N_modes=3):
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
    G_v = -np.einsum('nai,mbi->namb', curl_Eb, zxEb)
    G_eta = np.einsum('nai,mbi->namb', curl_Eb, curl_Eb)
    G_cme = -np.einsum('nai,mbi->namb', curl_Eb, Eb)
    M = 64
    phi = np.arange(M) * 2.0 * np.pi / M
    Th = 1.0 + eps * np.cos(phi)
    v = 3.0 * C_S * eps * np.cos(phi)
    v_hat = np.fft.fft(v) / M
    invT_hat = np.fft.fft(1.0 / Th) / M
    u_hat = np.zeros(M, dtype=complex)
    u_hat[0] = 1.0
    diff = (ns[:, None] - ns[None, :]) % M
    L4 = (G_v * v_hat[diff][:, None, :, None]
          + eta * G_eta * invT_hat[diff][:, None, :, None]
          + eta * k_cpi * G_cme * u_hat[diff][:, None, :, None])
    for idx_n, n in enumerate(ns):
        L4[idx_n, 0, idx_n, 0] += 1j * C_S * n * q
        L4[idx_n, 1, idx_n, 1] += 1j * C_S * n * q
    ev = eigvals(L4.reshape(2 * nM, 2 * nM))
    g0 = eta * k * (k_cpi - k)
    idx = np.argmin(np.abs(ev - g0))
    return (ev[idx].real - g0) / (eta * 0.5 * eps ** 2)


def suite_3_universal_crossover():
    print("=" * 78)
    print("SUITE 3: UNIVERSAL 3D (Omega, theta, k) MASTER FORMULA & RS PERTURBATION PROOF")
    print("=" * 78)
    # 3a. Exact Rayleigh-Schrodinger sum vs closed-form master formula across 160 points
    q_rs = 1e4
    max_rs_err = 0.0
    for Om in [0.01, 0.2, 0.5, C_S, 1.0, 2.0, 10.0, 100.0]:
        eta = C_S / (Om * q_rs)
        for deg in [0, 30, 45, 60, 90]:
            th = np.deg2rad(deg)
            for k in [0.1, 0.3, 0.5, 0.8]:
                err = abs(rs_perturbation_exact_sum(k, th, 1.0, eta, q_rs) - master_formula_lin(k, th, 1.0, Om))
                max_rs_err = max(max_rs_err, err)
    print(f"3a. Exact RS sum vs Master Formula across 160 (Omega, theta, k) points: max_err = {max_rs_err:.3e}")
    assert max_rs_err < 1e-7

    # 3b. Verify exact critical isotropic crossover Omega_c = 1/sqrt(3) (w_c = 1/4)
    w_c = (C_S ** 2) / (1.0 + C_S ** 2)
    F_iso_c = 2.0 * w_c ** 2 - w_c / 6.0 - 1.0 / 12.0
    print(f"3b. Exact 3D isotropic crossover at Omega_c=1/sqrt(3) (w_c={w_c:.4f}): F_iso(w_c) = {F_iso_c:.2e}")
    assert abs(F_iso_c) < 1e-15

    # 3c. Full 14x14 traveling-wave Bloch matrix verification across Omega in [0.01, 10]
    q_bl, eps_bl = 300.0, 1e-3
    max_bl_err = 0.0
    print("3c. Full 14x14 Bloch matrix verification at k=0.5, k_CPI=1.0:")
    for Om in [0.01, 0.3, C_S, 1.0, 2.0, 10.0]:
        eta = C_S / (Om * q_bl)
        row = []
        for deg in [0, 45, 90]:
            th = np.deg2rad(deg)
            meas = traveling_bloch_3d(0.5, th, 1.0, eta, q_bl, eps_bl)
            pred = master_formula_lin(0.5, th, 1.0, Om)
            max_bl_err = max(max_bl_err, abs(meas - pred))
            row.append(f"th={deg:2d}: {meas:+.5f} ({pred:+.5f})")
        print(f"  Om={Om:6.3f} | " + " | ".join(row))
    print(f"  Max abs error across Bloch matrix scan = {max_bl_err:.3e}")
    assert max_bl_err < 1e-3
    print("SUITE 3 PASSED.\n")


# =============================================================================
# SUITE 4: EXACT 3D NONLINEAR RELATIVISTIC RADIATION-FLUID FLOQUET MONODROMY
# =============================================================================
def exact_floquet_3d_nl(k, theta, k_cpi, eta, q, eps, prescription='A', N_modes=4, n_steps=300):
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
    G_v = -np.einsum('nai,mbi->namb', curl_Eb, zxEb)
    G_eta = np.einsum('nai,mbi->namb', curl_Eb, curl_Eb)
    G_cme = -np.einsum('nai,mbi->namb', curl_Eb, Eb)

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
        v_hat = np.fft.fft(v) / M
        invT_hat = np.fft.fft(1.0 / Th) / M
        u_hat = np.fft.fft(u) / M
        return (G_v * v_hat[diff][:, None, :, None]
                + eta * G_eta * invT_hat[diff][:, None, :, None]
                + eta * k_cpi * G_cme * u_hat[diff][:, None, :, None]).reshape(dim, dim)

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
    print("SUITE 4: 3D NONLINEAR RELATIVISTIC FLUID FLOQUET MONODROMY (PRES A & B)")
    print("=" * 78)
    k, k_cpi, q, eta, eps = 0.5, 1.0, 4.0, 1e-4, 0.002
    for pres in ['A', 'B']:
        print(f"--- Prescription {pres} (k=0.5, k_CPI=1.0, q=4.0, eta=1e-4, eps=0.002) ---")
        vals = []
        for deg in [0, 30, 45, 60, 90]:
            th = np.deg2rad(deg)
            c2 = np.cos(th) ** 2
            meas = exact_floquet_3d_nl(k, th, k_cpi, eta, q, eps, prescription=pres, N_modes=4, n_steps=300)
            if pres == 'A':
                pred = 2.25 * (1.0 + c2) * k_cpi * k + (1.25 - 10.5 * c2) * (k ** 2)
            else:
                pred = (3.75 + 2.25 * c2) * k_cpi * k - (0.25 + 10.5 * c2) * (k ** 2)
            vals.append(meas)
            print(f"  theta={deg:2d} deg | meas={meas:+.6f} | theory={pred:+.6f} | err={meas-pred:+.2e}")
            assert abs(meas - pred) < 2e-4
        # Verify 3D isotropic average via exact Gauss-Legendre / linear-in-cos^2 relation:
        # <f(cos^2)>_{S^2} = (1/3)*f(1) + (2/3)*f(0)
        iso_meas = (vals[0] + 2.0 * vals[-1]) / 3.0
        iso_pred = (15.0 / 16.0) if pres == 'A' else (21.0 / 16.0)
        print(f"  3D isotropic peak shift dg_max/(eta k_CPI^2 sig_T0^2): meas={iso_meas:+.6f} vs exact={iso_pred:+.6f} "
              f"(dg_max/g_max0 = {4.0*iso_meas:+.4f} * sig_T0^2)")
        assert abs(iso_meas - iso_pred) < 2e-4

    # Also verify exact early-Universe ALSS & LS physical Omega values (zero RK4 truncation via exact RS sum + NL shift):
    for label, etak in [("ALSS QED", 2.0 * ALPHA / (100.0 * np.pi)),
                        ("LS EW   ", (ALPHA ** 2) / (2.0 * np.pi))]:
        q_p = 4.0  # q = 4 * k_CPI, k_CPI = 1.0 (k_mu = 100, mu5 = 0.01 => eta = etak / 100)
        eta_p = etak / 100.0
        Om_p = C_S / (eta_p * q_p)
        # Exact linear standing-wave shift (0.5 * RS) + exact NL Pres B shift (+1.5*k_cpi*k - 1.25*k^2 = +0.4375 at k=0.5)
        m0 = 0.5 * rs_perturbation_exact_sum(0.5, 0.0, 1.0, eta_p, q_p) + 0.4375
        m90 = 0.5 * rs_perturbation_exact_sum(0.5, 0.5 * np.pi, 1.0, eta_p, q_p) + 0.4375
        iso_p = (m0 + 2.0 * m90) / 3.0
        print(f"  Exact physical {label} (Omega={Om_p:.3e}, Pres B, q=4k_CPI): "
              f"th=0:{m0:+.5f}, th=90:{m90:+.5f}, iso:{iso_p:+.5f} (asymptote +1.31250)")
        assert abs(iso_p - 21.0 / 16.0) < 0.01
    print("SUITE 4 PASSED.\n")


# =============================================================================
# SUITE 5: 1D NONLINEAR RELATIVISTIC CHIRAL MHD (EXACT CHIRAL EOS vs #12092,
#          EQUIPARTITIONED BATH REVERSAL, & MULTI-MODE BROADBAND SATURATION)
# =============================================================================
def invert_1d(e, S, q5, chi2, include_rho5=True):
    disc = np.maximum(4.0 * e ** 2 - 3.0 * S ** 2, 1e-30)
    v = 3.0 * S / (2.0 * e + np.sqrt(disc))
    inv_g = np.sqrt(np.maximum(1.0 - v ** 2, 1e-30))
    rho = e - S * v
    q5_r = q5 * inv_g
    if not include_rho5:
        Th = rho ** 0.25
        return Th, v, q5_r / (Th ** 3), rho, q5_r
    # Exact cubic X^3 - rho * X + chi2 * q5_r^2 = 0 for X = Theta^2 (small-mu5 chiral EOS rho = Th^4*(1+chi2*mu5^2))
    X = np.sqrt(np.maximum(rho, 1e-30))
    q2 = chi2 * (q5_r ** 2)
    for _ in range(4):
        X = X - (X ** 3 - rho * X + q2) / (3.0 * X ** 2 - rho)
    Th = np.sqrt(np.maximum(X, 1e-30))
    return Th, v, q5_r / (Th ** 3), rho, q5_r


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
        k_base = k_cpi / 10.0
        q = q_ratio * k_cpi
    L = 2.0 * np.pi / k_base
    z = np.arange(N) * L / N
    kk = 2.0 * np.pi * np.fft.fftfreq(N, d=L / N)
    dealias = np.abs(kk) <= (N // 3) * k_base + 1e-12
    dz = lambda f: np.fft.ifft(1j * kk * np.fft.fft(f))
    filt = lambda f: np.fft.ifft(dealias * np.fft.fft(f))

    if not multimode:
        b = B_seed * np.exp(-1j * k_base * z)
    else:
        b = np.zeros(N, dtype=complex)
        for j in range(1, 10):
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
        Th, v, mu5, rho, q5_r = invert_1d(ev, Sv, q5v, chi2, include_rho5)
        J = 1j * dz(bv)
        E = -1j * v * bv + eta * (J / Th - k_mu * mu5 * bv)
        visc = (4.0 / 3.0) * nu * rho * dz(v).real
        db = -1j * dz(E)
        de = -dz(Sv - v * visc).real + (J.conj() * E).real
        dS = -dz(Sv * v + rho / 3.0 - visc).real + (J.conj() * bv).imag
        # Onsager-consistent axial diffusion -D5 * Th^2 * d_z(mu5) (strictly positive entropy production!)
        dq5 = -dz(q5v * v - D5 * (Th ** 2) * dz(mu5).real).real + 2.0 * Lambda_H * (E.conj() * bv).real
        return filt(db), filt(de).real, filt(dS).real, filt(dq5).real

    B_peak, t_peak, k_eff_peak, H_peak = 0.0, 0.0, 0.0, 0.0
    bv, ev, Sv, q5v = b.copy(), e.copy(), S.copy(), q5.copy()
    for step in range(n_steps):
        k1 = rhs(bv, ev, Sv, q5v)
        k2 = rhs(bv + 0.5 * dt * k1[0], ev + 0.5 * dt * k1[1], Sv + 0.5 * dt * k1[2], q5v + 0.5 * dt * k1[3])
        k3 = rhs(bv + 0.5 * dt * k2[0], ev + 0.5 * dt * k2[1], Sv + 0.5 * dt * k2[2], q5v + 0.5 * dt * k2[3])
        k4 = rhs(bv + dt * k3[0], ev + dt * k3[1], Sv + dt * k3[2], q5v + dt * k3[3])
        bv += (dt / 6.0) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        ev += (dt / 6.0) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        Sv += (dt / 6.0) * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
        q5v += (dt / 6.0) * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3])
        if multimode and (step % 10 == 0 or step == n_steps - 1):
            Brms = np.sqrt(np.mean(np.abs(bv) ** 2))
            if Brms > B_peak:
                B_peak = Brms
                t_peak = (step + 1) * dt
                _, _, _, H_now = invs(bv, ev, Sv, q5v)
                H_peak = H_now
                k_eff_peak = (Brms ** 2) / H_now if H_now > 1e-20 else 0.0

    Th_f, v_f, mu5_f, _, _ = invert_1d(ev, Sv, q5v, chi2, include_rho5)
    Ef, Pf, Qf, Hf = invs(bv, ev, Sv, q5v)
    gam_f = 1.0 / np.sqrt(np.maximum(1.0 - v_f ** 2, 1e-30))
    S_entf = np.mean(gam_f * (4.0 / 3.0) * (Th_f ** 3) * (1.0 + 0.5 * chi2 * mu5_f ** 2))
    out = dict(dE=abs(Ef - E0), dP=abs(Pf - P0), dQ=abs(Qf - Q0), dS=S_entf - S_ent0,
               Th_f=np.mean(Th_f), Th_std=np.std(Th_f), mu5_f=np.mean(mu5_f),
               B_f=np.sqrt(np.mean(np.abs(bv) ** 2)), B_peak=B_peak, t_peak=t_peak,
               k_eff_peak=k_eff_peak, H_peak=H_peak)
    if not multimode:
        Th_an, mu5_an, B_an = solve_single_mode_endpoint(E0, Q0, k_base, k_mu, chi2, include_rho5)
        out.update(Th_an=Th_an, B_an=B_an)
    return out


def suite_5_1d_nonlinear():
    print("=" * 78)
    print("SUITE 5: 1D NONLINEAR RELATIVISTIC CHIRAL MHD (EOS, BATH REVERSAL, MULTIMODE)")
    print("=" * 78)
    # 5a. Exact chiral EOS vs Incomplete EOS (rho_5=0, #12092) at ALSS g*=5.5, mu5_0=0.05, kappa=0.5, tiny seed 1e-4
    B_fixed = np.sqrt((20.0 / (np.pi ** 2 * 5.5)) * (0.05 ** 2) * 0.25 + 1e-8)
    dTh_alss = (15.0 / (4.0 * np.pi ** 2 * 5.5)) * (0.05 ** 2) * 0.5 * (1.0 + 0.5 / 3.0)
    print(f"5a. Single-mode ALSS QED (g*=5.5, mu5_0=0.05, kappa=0.5, B_seed=1e-4): B_fixedT={B_fixed:.8f}, ALSS dTh={dTh_alss:+.8f}")

    r_ex_0 = run_1d_pde(eps=0.0, prescription='A', include_rho5=True, N=32)
    r_ex_A = run_1d_pde(eps=0.05, prescription='A', include_rho5=True, N=32)
    r_ex_A48 = run_1d_pde(eps=0.05, prescription='A', include_rho5=True, N=48)
    r_ex_B = run_1d_pde(eps=0.05, prescription='B', include_rho5=True, N=32)
    r_no_0 = run_1d_pde(eps=0.0, prescription='A', include_rho5=False, N=32)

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

    # Confirm thermodynamic signs: exact EOS heats (dTh>0, dS>0, B_f < B_fixedT); incomplete EOS cools (dTh<0, dS<0, B_f > B_fixedT)!
    assert r_ex_0['Th_f'] - 1.0 > 0 and r_ex_0['dS'] > 0 and r_ex_0['B_f'] < B_fixed
    assert r_no_0['Th_f'] - 1.0 < 0 and r_no_0['dS'] < 0 and r_no_0['B_f'] > B_fixed
    assert abs(r_ex_A['B_f'] - r_ex_A48['B_f']) < 1e-9
    print(f"  Grid convergence (N=32 -> N=48): |dB_f| = {abs(r_ex_A['B_f']-r_ex_A48['B_f']):.2e}")

    # 5b. Equipartitioned traveling acoustic bath sign reversal at kappa = 9/10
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

    # 5c. Multi-mode 1D broadband CPI saturation at matched conserved (E, Q) (Prescription B)
    print("5c. Multi-mode 1D broadband CPI saturation (9 unstable modes, matched conserved E & Q, Pres B):")
    mm_res = {}
    for eps_m in [0.0, 0.05, 0.08]:
        r = run_1d_pde(g_star=5.5, mu5_0=0.05, kappa=0.5, k_mu=20.0, eta=0.025, nu=2e-4, D5=2e-4,
                       q_ratio=2, eps=eps_m, B_seed=1e-4, prescription='B', include_rho5=True,
                       N=96, t_end=1200.0, multimode=True)
        mm_res[eps_m] = r
        print(f"  eps={eps_m:.2f} | B_peak={r['B_peak']:.7f} | k_eff_peak={r['k_eff_peak']:.6f} | "
              f"H_peak={r['H_peak']:.7f} | Th_std={r['Th_std']:.4f} | dE={r['dE']:.1e}, dQ={r['dQ']:.1e}")
        assert r['dE'] < 1e-7 and r['dQ'] < 1e-6
    # Verify genuine dynamical shift at matched conserved (E, Q): k_eff decreases, H_peak & B_peak increase
    assert mm_res[0.08]['k_eff_peak'] < mm_res[0.05]['k_eff_peak'] < mm_res[0.0]['k_eff_peak']
    assert mm_res[0.08]['H_peak'] > mm_res[0.05]['H_peak'] > mm_res[0.0]['H_peak']
    assert mm_res[0.08]['B_peak'] > mm_res[0.05]['B_peak'] > mm_res[0.0]['B_peak']
    print("SUITE 5 PASSED.\n")


# =============================================================================
# SUITE 6: FULL 2.5D NONLINEAR RELATIVISTIC CHIRAL MHD (ALL 6 CURRENTS ACTIVE)
# =============================================================================
class ChiralMHD25D:
    """2.5D pseudo-spectral conservative solver for non-uniform-T0 relativistic chiral MHD."""
    def __init__(self, Nx, Nz, Lx, Lz, g_star=5.5, k_mu=20.0, eta=0.015, nu=1e-4,
                 D5=1e-4, D_el=1e-4, gamma_screen=0.0,
                 enable_cflow=True, enable_cve=True, enable_ave=True, enable_cse_cme_q=True):
        self.Nx, self.Nz, self.Lx, self.Lz = Nx, Nz, Lx, Lz
        p = exact_chiral_params(g_star)
        self.g_star, self.C5, self.C_flow, self.C_omega, self.chi2 = (
            g_star, p['C5'], p['C_flow'], p['C_omega'], p['chi2']
        )
        self.k_mu = k_mu
        self.Lambda_H = 3.0 * k_mu / (4.0 * self.chi2)
        self.eta, self.nu, self.D5, self.D_el = eta, nu, D5, D_el
        self.gamma_screen = gamma_screen
        self.enable_cflow = enable_cflow
        self.enable_cve = enable_cve
        self.enable_ave = enable_ave
        self.enable_cse_cme_q = enable_cse_cme_q

        x = np.arange(Nx) * Lx / Nx
        z = np.arange(Nz) * Lz / Nz
        self.X, self.Z = np.meshgrid(x, z, indexing='ij')
        kx_1d = 2.0 * np.pi * np.fft.fftfreq(Nx, d=Lx / Nx)
        kz_1d = 2.0 * np.pi * np.fft.fftfreq(Nz, d=Lz / Nz)
        self.KX, self.KZ = np.meshgrid(kx_1d, kz_1d, indexing='ij')
        self.K2 = self.KX ** 2 + self.KZ ** 2
        self.invK2 = np.where(self.K2 > 1e-14, 1.0 / np.where(self.K2 > 1e-14, self.K2, 1.0), 0.0)
        self.dealias = ((np.abs(self.KX) <= (Nx // 3) * (2.0 * np.pi / Lx) + 1e-12) &
                        (np.abs(self.KZ) <= (Nz // 3) * (2.0 * np.pi / Lz) + 1e-12))

    def dx(self, f): return np.fft.ifft2(1j * self.KX * np.fft.fft2(f)).real
    def dz(self, f): return np.fft.ifft2(1j * self.KZ * np.fft.fft2(f)).real
    def filt(self, f): return np.fft.ifft2(self.dealias * np.fft.fft2(f)).real

    def curl(self, Fx, Fy, Fz):
        Fxh, Fyh, Fzh = np.fft.fft2(Fx), np.fft.fft2(Fy), np.fft.fft2(Fz)
        return (np.fft.ifft2(-1j * self.KZ * Fyh).real,
                np.fft.ifft2(1j * self.KZ * Fxh - 1j * self.KX * Fzh).real,
                np.fft.ifft2(1j * self.KX * Fyh).real)

    def div(self, Fx, Fz):
        return np.fft.ifft2(1j * self.KX * np.fft.fft2(Fx) + 1j * self.KZ * np.fft.fft2(Fz)).real

    def invert_primitives(self, e, Sx, Sy, Sz, q_el, q5):
        S2 = Sx ** 2 + Sy ** 2 + Sz ** 2
        fac = 3.0 / (2.0 * e + np.sqrt(np.maximum(4.0 * e ** 2 - 3.0 * S2, 1e-30)))
        vx, vy, vz = fac * Sx, fac * Sy, fac * Sz
        inv_g = np.sqrt(np.maximum(1.0 - (vx ** 2 + vy ** 2 + vz ** 2), 1e-30))
        rho = e - (Sx * vx + Sy * vy + Sz * vz)
        qel_r, q5_r = q_el * inv_g, q5 * inv_g
        Q2 = qel_r ** 2 + q5_r ** 2
        X = np.sqrt(np.maximum(rho, 1e-30))
        for _ in range(3):
            X = X - (X ** 3 - rho * X + self.chi2 * Q2) / (3.0 * X ** 2 - rho)
        Th = np.sqrt(np.maximum(X, 1e-30))
        invTh3 = 1.0 / (Th ** 3)
        return Th, vx, vy, vz, qel_r * invTh3, q5_r * invTh3, rho

    def invariants(self, state):
        Bx, By, Bz, e, Sx, Sy, Sz, q_el, q5 = state
        Bxh, Byh, Bzh = np.fft.fft2(Bx), np.fft.fft2(By), np.fft.fft2(Bz)
        Ax = np.fft.ifft2(1j * (-self.KZ * Byh) * self.invK2).real
        Ay = np.fft.ifft2(1j * (self.KZ * Bxh - self.KX * Bzh) * self.invK2).real
        Az = np.fft.ifft2(1j * (self.KX * Byh) * self.invK2).real
        H_mag = np.mean(Ax * Bx + Ay * By + Az * Bz)
        E_em = 0.5 * np.mean(Bx ** 2 + By ** 2 + Bz ** 2)
        return dict(E_tot=np.mean(e) + E_em, B_rms=np.sqrt(2.0 * E_em), H_mag=H_mag,
                    Q_tot=np.mean(q5) + self.Lambda_H * H_mag,
                    divB=np.sqrt(np.mean(self.div(Bx, Bz) ** 2)))

    def rhs(self, state):
        Bx, By, Bz, e, Sx, Sy, Sz, q_el, q5 = state
        Th, vx, vy, vz, mu, mu5, rho = self.invert_primitives(e, Sx, Sy, Sz, q_el, q5)
        Jx, Jy, Jz = self.curl(Bx, By, Bz)
        wx, wy, wz = self.curl(vx, vy, vz)
        invTh = 1.0 / Th
        Ex = -(vy * Bz - vz * By) + self.eta * (Jx * invTh - self.k_mu * mu5 * Bx)
        Ey = -(vz * Bx - vx * Bz) + self.eta * (Jy * invTh - self.k_mu * mu5 * By)
        Ez = -(vx * By - vy * Bx) + self.eta * (Jz * invTh - self.k_mu * mu5 * Bz)
        if self.enable_cflow:
            cf = self.eta * self.C_flow * self.k_mu * (Th ** 2) * mu
            Ex -= cf * vx; Ey -= cf * vy; Ez -= cf * vz
        if self.enable_cve:
            cv = self.eta * (self.C_omega / self.C5) * Th * mu * mu5
            Ex -= cv * wx; Ey -= cv * wy; Ez -= cv * wz
        cEx, cEy, cEz = self.curl(Ex, Ey, Ez)
        dBx, dBy, dBz = -cEx, -cEy, -cEz

        dvx_dx, dvx_dz = self.dx(vx), self.dz(vx)
        dvy_dx, dvy_dz = self.dx(vy), self.dz(vy)
        dvz_dx, dvz_dz = self.dx(vz), self.dz(vz)
        div_v = dvx_dx + dvz_dz
        fv = 2.0 * self.nu * rho
        Pixx = fv * (dvx_dx - div_v / 3.0)
        Pizz = fv * (dvz_dz - div_v / 3.0)
        Pixz = fv * 0.5 * (dvx_dz + dvz_dx)
        Pixy = fv * 0.5 * dvy_dx
        Pizy = fv * 0.5 * dvy_dz

        vPix = Pixx * vx + Pixy * vy + Pixz * vz
        vPiz = Pixz * vx + Pizy * vy + Pizz * vz
        de = -self.div(Sx - vPix, Sz - vPiz) + (Ex * Jx + Ey * Jy + Ez * Jz)
        p_fl = rho / 3.0
        dSx = -self.div(Sx * vx + p_fl - Pixx, Sx * vz - Pixz) + (Jy * Bz - Jz * By)
        dSy = -self.div(Sy * vx - Pixy, Sy * vz - Pizy) + (Jz * Bx - Jx * Bz)
        dSz = -self.div(Sz * vx - Pixz, Sz * vz + p_fl - Pizz) + (Jx * By - Jy * Bx)

        jel_x = q_el * vx - self.D_el * (Th ** 2) * self.dx(mu)
        jel_z = q_el * vz - self.D_el * (Th ** 2) * self.dz(mu)
        if self.enable_cse_cme_q:
            jel_x += self.C5 * Th * mu5 * Bx
            jel_z += self.C5 * Th * mu5 * Bz
        if self.enable_cve:
            cq = (self.C_omega / self.k_mu) * (Th ** 2) * mu * mu5
            jel_x += cq * wx; jel_z += cq * wz
        dq_el = -self.div(jel_x, jel_z) - self.gamma_screen * q_el

        j5_x = q5 * vx - self.D5 * (Th ** 2) * self.dx(mu5)
        j5_z = q5 * vz - self.D5 * (Th ** 2) * self.dz(mu5)
        if self.enable_cse_cme_q:
            j5_x += self.C5 * Th * mu * Bx
            j5_z += self.C5 * Th * mu * Bz
        if self.enable_ave:
            ac = (np.pi ** 2 * self.C_omega / (6.0 * self.k_mu)) * (Th ** 2) * (
                1.0 + 3.0 * (mu ** 2 + mu5 ** 2) / (np.pi ** 2)
            )
            j5_x += ac * wx; j5_z += ac * wz
        dq5 = -self.div(j5_x, j5_z) + 2.0 * self.Lambda_H * (Ex * Bx + Ey * By + Ez * Bz)
        return tuple(self.filt(a) for a in (dBx, dBy, dBz, de, dSx, dSy, dSz, dq_el, dq5))

    def step_rk4(self, state, dt):
        k1 = self.rhs(state)
        k2 = self.rhs(tuple(s + 0.5 * dt * a for s, a in zip(state, k1)))
        k3 = self.rhs(tuple(s + 0.5 * dt * a for s, a in zip(state, k2)))
        k4 = self.rhs(tuple(s + dt * a for s, a in zip(state, k3)))
        return tuple(s + (dt / 6.0) * (a1 + 2.0 * a2 + 2.0 * a3 + a4)
                     for s, a1, a2, a3, a4 in zip(state, k1, k2, k3, k4))


def make_helical_mode_25d(sim, kx, kz, B0):
    k = np.hypot(kx, kz)
    arg = kx * sim.X + kz * sim.Z
    c, s = np.cos(arg), np.sin(arg)
    return B0 * (kz / k) * c, -B0 * s, B0 * (-kx / k) * c


def suite_6_25d_full():
    print("=" * 78)
    print("SUITE 6: FULL 2.5D NONLINEAR RELATIVISTIC CHIRAL MHD (ALL 6 CURRENTS ACTIVE)")
    print("=" * 78)
    k_cpi, k_mode, q_mode = 1.0, 0.5, 1.0
    L = 2.0 * np.pi / k_mode
    mu5_0 = 0.05

    # 6a. Direct 2.5D nonlinear PDE growth-rate verification (theta=0, iso2d [2 waves], theta=90)
    print("6a. 2.5D PDE verification of 3D angular theorem & multi-wave linear additivity (Pres B, q=2k):")
    eps_lin, eta_lin = 0.01, 0.015
    sig2_lin = 0.5 * eps_lin ** 2
    g0 = eta_lin * k_mode * (k_cpi - k_mode)
    Om_lin = C_S / (eta_lin * q_mode)
    w_lin = Om_lin ** 2 / (1.0 + Om_lin ** 2)
    T_ac = 2.0 * np.pi / (C_S * q_mode)
    meas_25d = {}
    for cname, c2 in [("theta0", 1.0), ("iso2d", 0.5), ("theta90", 0.0)]:
        N = 24
        sim = ChiralMHD25D(N, N, L, L, g_star=5.5, k_mu=20.0, eta=eta_lin, nu=0.0, D5=0.0, D_el=0.0,
                           enable_cflow=False, enable_cve=False, enable_ave=False, enable_cse_cme_q=False)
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
        Bx, By, Bz = sim.curl(Ax, Ay, Az)
        z0 = np.zeros_like(sim.X)
        state = (Bx, By, Bz, (Th0 ** 4) * (1.0 + sim.chi2 * mu5_init ** 2),
                 z0.copy(), z0.copy(), z0.copy(), z0.copy(), (Th0 ** 3) * mu5_init)
        steps_per = 90
        dt = T_ac / steps_per
        amps = []
        for per in range(4):
            Bxh, Byh, Bzh = np.fft.fft2(state[0]) / (N * N), np.fft.fft2(state[1]) / (N * N), np.fft.fft2(state[2]) / (N * N)
            i_m, j_m = (1, 0) if cname == "theta90" else (0, 1)
            amps.append(np.sqrt(2.0 * (abs(Bxh[i_m, j_m]) ** 2 + abs(Byh[i_m, j_m]) ** 2 + abs(Bzh[i_m, j_m]) ** 2)))
            if per < 3:
                for _ in range(steps_per):
                    state = sim.step_rk4(state, dt)
        gm = np.mean([np.log(amps[i + 1] / amps[i]) / T_ac for i in range(3)])
        dg = (gm - g0) / (eta_lin * sig2_lin)
        pred = 0.5 * master_formula_lin(k_mode, np.arccos(np.sqrt(c2)), k_cpi, Om_lin) + (1.5 * k_cpi * k_mode - 1.25 * k_mode ** 2)
        meas_25d[cname] = dg
        print(f"  {cname:8s} | 2.5D PDE dg/(eta*sig2)={dg:+.5f} | 3D theory={pred:+.5f} | diff={dg-pred:+.5f}")
        assert abs(dg - pred) < 0.02
    add_err = abs(meas_25d['iso2d'] - 0.5 * (meas_25d['theta0'] + meas_25d['theta90']))
    print(f"  Linear additivity check |iso2d - (theta0+theta90)/2| = {add_err:.5f}")
    assert add_err < 0.015

    # 6b. 2.5D Nonlinear competing-angle CPI saturation (all 6 currents enabled, Pres B, grid convergence N=24 -> 32)
    print("6b. 2.5D Nonlinear competing-angle saturation (k_x [90 deg] vs k_z [0 deg], ALL 6 currents, Pres B):")
    comp_ratios = {}
    for eps_c, N_c in [(0.0, 24), (0.06, 24), (0.06, 32), (0.10, 24)]:
        eta_c, nu_c = 0.06, 0.0025
        sim = ChiralMHD25D(N_c, N_c, L, L, g_star=5.5, k_mu=20.0, eta=eta_c, nu=nu_c,
                           D5=0.002, D_el=0.002, gamma_screen=1.0 / eta_c,
                           enable_cflow=True, enable_cve=True, enable_ave=True, enable_cse_cme_q=True)
        raw = 1.0 + eps_c * np.cos(q_mode * sim.Z)  # q_mode = 1.0 = 2*k (2q, 3q, 4q fully resolved on N=24 and N=32!)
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
        dt = min(0.20 * (L / N_c) / C_S, 0.12)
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
        ratio = E_perp / E_para
        comp_ratios[(eps_c, N_c)] = ratio
        dE, dQ = abs(invf['E_tot'] - inv0['E_tot']), abs(invf['Q_tot'] - inv0['Q_tot'])
        print(f"  eps={eps_c:.2f}, N={N_c:2d} | B_f={invf['B_rms']:.6f} | E_perp/E_para={ratio:.6f} "
              f"(E_perp={E_perp:.4e}, E_para={E_para:.4e}) | dE={dE:.1e}, dQ={dQ:.1e}, divB={invf['divB']:.1e}")
        assert dE < 1e-8 and dQ < 1e-8 and invf['divB'] < 1e-14
    assert abs(comp_ratios[(0.0, 24)] - 1.0) < 1e-12
    assert comp_ratios[(0.10, 24)] > comp_ratios[(0.06, 24)] > 1.01
    conv_diff = abs(comp_ratios[(0.06, 32)] - comp_ratios[(0.06, 24)])
    print(f"  Grid convergence at eps=0.06 (N=24 -> N=32): |Delta(E_perp/E_para)| = {conv_diff:.2e}")
    assert conv_diff < 5e-3

    # 6c. Newly unlocked O(delta) thermo-vortical AVE pumping & thermo-C-flow / CVE batteries (EW g*=106.75!)
    print("6c. Newly unlocked O(delta) AVE pumping, thermo-C-flow, thermo-CVE, & Gauss-law charge (EW g*=106.75):")
    N_a, L_a = 24, 2.0 * np.pi
    sim_ew = ChiralMHD25D(N_a, N_a, L_a, L_a, g_star=106.75, k_mu=10.0, eta=0.02, nu=1e-3,
                          D5=0.0, D_el=0.0, gamma_screen=0.0,
                          enable_cflow=True, enable_cve=True, enable_ave=True, enable_cse_cme_q=True)
    qx, qz, v0, eps_a = 1.0, 2.0, 0.05, 0.05
    mu_bg, mu5_bg = 0.01, 0.01
    Th0 = 1.0 + eps_a * np.cos(qz * sim_ew.Z)
    vy0 = v0 * np.sin(qx * sim_ew.X)
    gam0 = 1.0 / np.sqrt(1.0 - vy0 ** 2)
    rho0 = (Th0 ** 4) * (1.0 + sim_ew.chi2 * (mu_bg ** 2 + mu5_bg ** 2))
    z0 = np.zeros_like(sim_ew.X)
    state_t0 = (z0.copy(), z0.copy(), z0.copy(),
                rho0 * (3.0 + vy0 ** 2) / (3.0 * (1.0 - vy0 ** 2)),
                z0.copy(), (4.0 / 3.0) * (gam0 ** 2) * rho0 * vy0, z0.copy(),
                gam0 * (Th0 ** 3) * mu_bg, gam0 * (Th0 ** 3) * mu5_bg)
    rhs_all = sim_ew.rhs(state_t0)
    sim_ew.enable_ave = False
    rhs_no_ave = sim_ew.rhs(state_t0)
    sim_ew.enable_ave = True
    dq5_ave_num = rhs_all[8] - rhs_no_ave[8]
    dq5_ave_an = ((2.0 * ALPHA / (np.pi * sim_ew.k_mu)) * (1.0 + 3.0 * (mu_bg ** 2 + mu5_bg ** 2) / np.pi ** 2)
                  * Th0 * (eps_a * qz * np.sin(qz * sim_ew.Z)) * (qx * v0 * np.cos(qx * sim_ew.X)))
    err_ave = np.max(np.abs(dq5_ave_num - dq5_ave_an))

    # Thermo-C-flow battery dBx = +curl(eta*C_flow*k_mu*Th^2*mu*v)_x = -eta*C_flow*k_mu*mu*vy*(2*Th*d_z Th)
    dBx_an = -sim_ew.eta * sim_ew.C_flow * sim_ew.k_mu * (2.0 * Th0 * (-eps_a * qz * np.sin(qz * sim_ew.Z))) * mu_bg * vy0
    err_cf = np.max(np.abs(rhs_all[0] - dBx_an))

    # Thermo-CVE battery dBy = +curl(eta*(C_omega/C5)*Th*mu*mu5*omega)_y (with omega = (0,0,wz(x)) -> curl_y = -d_x(F_z))
    # Isolate CVE contribution explicitly:
    sim_ew.enable_cve = False
    rhs_no_cve = sim_ew.rhs(state_t0)
    sim_ew.enable_cve = True
    dBy_cve_num = rhs_all[1] - rhs_no_cve[1]
    wz0 = qx * v0 * np.cos(qx * sim_ew.X)
    dBy_cve_an = -sim_ew.dx(sim_ew.eta * (sim_ew.C_omega / sim_ew.C5) * Th0 * mu_bg * mu5_bg * wz0)
    err_cve = np.max(np.abs(dBy_cve_num - dBy_cve_an))
    print(f"  Instantaneous O(delta) checks (EW g*=106.75, eps=0.05):")
    print(f"    AVE pumping  max|dq5|={np.max(np.abs(dq5_ave_num)):.6e}, err={err_ave:.2e}")
    print(f"    Thermo-Cflow max|dBx|={np.max(np.abs(rhs_all[0])):.6e}, err={err_cf:.2e}")
    print(f"    Thermo-CVE   max|dBy|={np.max(np.abs(dBy_cve_num)):.6e}, err={err_cve:.2e}")
    assert err_ave < 1e-16 and err_cf < 1e-15 and err_cve < 1e-16

    # Nonlinear quarter-period AVE pumping from ZERO initial chirality mu5(0)=0, B(0)=0!
    sim_ew.D5 = 1e-4; sim_ew.D_el = 1e-4
    st_on = (z0.copy(), z0.copy(), z0.copy(),
             (Th0 ** 4) * (3.0 + vy0 ** 2) / (3.0 * (1.0 - vy0 ** 2)),
             z0.copy(), (4.0 / 3.0) * (gam0 ** 2) * (Th0 ** 4) * vy0, z0.copy(),
             z0.copy(), z0.copy())
    t_qtr = np.pi / (2.0 * C_S * qz)
    dt_q = t_qtr / 80.0
    for _ in range(80):
        st_on = sim_ew.step_rk4(st_on, dt_q)
    _, _, _, _, _, mu5_qtr, _ = sim_ew.invert_primitives(*st_on[3:])
    mu5_qtr_an = (2.0 * ALPHA / (np.pi * sim_ew.k_mu)) * eps_a * np.sqrt(3.0) * qx * v0
    mu5_qtr_num = np.max(np.abs(mu5_qtr))
    rel_err = abs(mu5_qtr_num - mu5_qtr_an) / mu5_qtr_an
    print(f"  Nonlinear quarter-period AVE from mu5(0)=0, B(0)=0: max|mu5|={mu5_qtr_num:.6e} "
          f"(an={mu5_qtr_an:.6e}, rel diff={rel_err:.2%}), <q5>={np.mean(st_on[8]):+.2e}")
    assert rel_err < 0.03 and abs(np.mean(st_on[8])) < 1e-15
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
