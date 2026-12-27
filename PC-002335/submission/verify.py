#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-002335:
  Quantitative measurement of quenched superfluid fraction via sound propagation
  in dipolar supersolids.

Uses ONLY Python standard library, numpy, and scipy (no network access).
Reproduces every analytical theorem (Theorems 1-6), sharp bound, Jacobian,
microscopic quasi-1D and 2D (x,z) 164Dy eGPE + Lima-Pelster LHY + Hermitian
Bloch-BdG benchmark, finite-T phonon thermal budget, finite annular ring 3-way
comparison (sound vs. NCRI vs. real-time Josephson), harmonically trapped
in-situ LDA + parity-blocked trapped BdG benchmark, direct real-time nonlinear
eGPE sound-propagation blind extraction experiment, and finite 2D (x,z)
harmonically trapped single-shot magic-point visualization reported in
SOLUTION.md, with explicit assertions across all 11 verification blocks.
"""

import os
import time

for _env_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

import numpy as np
from scipy import constants as C
from scipy.special import exp1, erfcx
from scipy.optimize import minimize, minimize_scalar, curve_fit, least_squares
from scipy.linalg import cholesky, eigh, solve, qr
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.signal import windows

# =============================================================================
# Standard CODATA + 164Dy atomic constants (via scipy.constants)
# =============================================================================
A0_SI = C.physical_constants["Bohr radius"][0]
MUB_SI = C.physical_constants["Bohr magneton"][0]
M_DY_SI = 163.9291748 * C.atomic_mass
MU_DY_SI = 9.93 * MUB_SI  # ground-state 5I8 magnetic moment (9.93 mu_B)
A_DD_SI = C.mu_0 * MU_DY_SI**2 * M_DY_SI / (12.0 * np.pi * C.hbar**2)
A_DD_A0 = A_DD_SI / A0_SI  # 130.7568 a_0


# =============================================================================
# Part 1: Exact T=0 1D Supersolid Hydrodynamics (forward, inverse, bounds)
# =============================================================================
def forward_hydro(rho0, kappa_w_inv, gamma, B_rho, f_s):
    """Forward map from thermodynamically stable (kappa_w^{-1}, gamma, B_rho, f_s) to observables."""
    assert 0.0 < f_s < 1.0
    assert kappa_w_inv > 0.0 and B_rho > 0.0 and (kappa_w_inv * B_rho - gamma**2) > 0.0
    f_n = 1.0 - f_s
    kappa_bulk_inv = kappa_w_inv - gamma**2 / B_rho
    B_mu = B_rho - gamma**2 / kappa_w_inv
    c_kappa = np.sqrt(kappa_bulk_inv / rho0)
    eta = -gamma / B_rho
    zeta = gamma**2 / (kappa_w_inv * B_rho)

    M_inv = np.array([[1.0, -1.0], [-1.0, 1.0 / f_n]])
    K = np.array([[kappa_w_inv, gamma], [gamma, B_rho]]) / rho0
    evals, evecs = np.linalg.eig(M_inv @ K)
    idx = np.argsort(evals.real)
    c_minus, c_plus = np.sqrt(evals[idx].real)
    v_minus, v_plus = evecs[:, idx[0]].real, evecs[:, idx[1]].real
    R_minus = v_minus[1] / v_minus[0]
    R_plus = v_plus[1] / v_plus[0]

    c0_sq = (f_s / f_n) * (B_rho / rho0)
    Z_plus = (c_plus**2 - c0_sq) / (c_plus**2 - c_minus**2)
    Z_minus = (c0_sq - c_minus**2) / (c_plus**2 - c_minus**2)
    # Bragg-satellite f-sum weight ratio Y_- / Y_+ = (Z_- R_-^2) / (Z_+ R_+^2)
    Y_ratio = (Z_minus * R_minus**2) / (Z_plus * R_plus**2)
    return {
        "c_plus": c_plus,
        "c_minus": c_minus,
        "c_kappa": c_kappa,
        "c0_sq": c0_sq,
        "B_mu": B_mu,
        "eta": eta,
        "zeta": zeta,
        "Z_plus": Z_plus,
        "Z_minus": Z_minus,
        "R_plus": R_plus,
        "R_minus": R_minus,
        "Y_ratio": Y_ratio,
    }


def inverse_hydro(rho0, c_plus, c_minus, c_kappa, eta):
    """Exact closed-form inverse map (c_+, c_-, c_kappa; eta) -> (f_s, B_rho, B_mu, gamma, kappa_w_inv, zeta)."""
    assert 0.0 < c_minus < c_kappa < c_plus
    c0_sq = (c_plus**2 * c_minus**2) / (c_kappa**2)
    cB0_sq = (c_plus**2 - c_kappa**2) * (c_kappa**2 - c_minus**2) / (c_kappa**2)
    Lambda = cB0_sq / c0_sq
    r = cB0_sq / (c_kappa**2)
    nu = 1.0 + eta
    f_s = nu**2 / (nu**2 + Lambda)
    B_rho = rho0 * cB0_sq / (nu**2)
    gamma = -eta * B_rho
    kappa_w_inv = rho0 * c_kappa**2 + eta**2 * B_rho
    B_mu = rho0 * cB0_sq / (nu**2 + (eta**2) * r)
    zeta = gamma**2 / (kappa_w_inv * B_rho)
    return {
        "f_s": f_s,
        "B_rho": B_rho,
        "B_mu": B_mu,
        "gamma": gamma,
        "kappa_w_inv": kappa_w_inv,
        "zeta": zeta,
        "Lambda": Lambda,
        "r": r,
        "c0_sq": c0_sq,
        "cB0_sq": cB0_sq,
    }


def verify_algebraic_theorems():
    print("=" * 88)
    print("BLOCK 1: EXACT HYDRODYNAMIC THEOREMS, BOUNDS, NO-GO & JACOBIANS (5,000 RANDOM TRIALS)")
    print("=" * 88)
    rng = np.random.default_rng(42)
    max_inv_err = 0.0
    max_Z_err = 0.0
    max_R_err = 0.0
    max_Y_err = 0.0
    max_Bmu_viol = -np.inf
    max_alpha_viol = -np.inf

    for _ in range(5000):
        rho0 = rng.uniform(0.5, 5.0)
        kappa_w_inv = rng.uniform(1.0, 100.0)
        B_rho = rng.uniform(0.5, 50.0)
        gamma = rng.uniform(-0.98, 0.98) * np.sqrt(kappa_w_inv * B_rho)
        f_s = rng.uniform(0.01, 0.99)

        fwd = forward_hydro(rho0, kappa_w_inv, gamma, B_rho, f_s)
        cp, cm, ck = fwd["c_plus"], fwd["c_minus"], fwd["c_kappa"]
        assert cm < ck < cp

        # 1. Exact inverse round-trip
        inv = inverse_hydro(rho0, cp, cm, ck, fwd["eta"])
        max_inv_err = max(
            max_inv_err,
            abs(inv["f_s"] - f_s),
            abs(inv["B_rho"] - B_rho) / B_rho,
            abs(inv["B_mu"] - fwd["B_mu"]) / fwd["B_mu"],
            abs(inv["gamma"] - gamma) / (abs(gamma) + 1e-12),
            abs(inv["kappa_w_inv"] - kappa_w_inv) / kappa_w_inv,
        )

        # 2. Spectral weights Z_pm (gamma-independent)
        Zp_th = cp**2 * (ck**2 - cm**2) / (ck**2 * (cp**2 - cm**2))
        Zm_th = cm**2 * (cp**2 - ck**2) / (ck**2 * (cp**2 - cm**2))
        max_Z_err = max(max_Z_err, abs(fwd["Z_plus"] - Zp_th), abs(fwd["Z_minus"] - Zm_th))

        # 3. Mode eigenvector ratios R_pm & Bragg-satellite ratio Y_-/Y_+
        c0_sq = inv["c0_sq"]
        Rp_th = -(cp**2 + fwd["eta"] * c0_sq) / (cp**2 - c0_sq)
        Rm_th = -(cm**2 + fwd["eta"] * c0_sq) / (cm**2 - c0_sq)
        max_R_err = max(
            max_R_err,
            abs(fwd["R_plus"] - Rp_th) / (abs(Rp_th) + 1.0),
            abs(fwd["R_minus"] - Rm_th) / (abs(Rm_th) + 1.0),
        )
        Y_th = (Zp_th / Zm_th) * ((cm**2 + fwd["eta"] * c0_sq) / (cp**2 + fwd["eta"] * c0_sq)) ** 2
        max_Y_err = max(max_Y_err, abs(fwd["Y_ratio"] - Y_th) / (Y_th + 1.0))

        # 4. Universal model-independent bounds on B_mu and (d ln rho / d ln d)_mu
        Bmu_max = rho0 * (cp**2 + cm**2 - c0_sq)
        max_Bmu_viol = max(max_Bmu_viol, (fwd["B_mu"] - Bmu_max) / Bmu_max)

        r = inv["r"]
        alpha_over_rho = -gamma / kappa_w_inv
        lo_a = -0.5 * (np.sqrt(1.0 + r) + 1.0)
        hi_a = 0.5 * (np.sqrt(1.0 + r) - 1.0)
        max_alpha_viol = max(max_alpha_viol, lo_a - alpha_over_rho, alpha_over_rho - hi_a)

        # 5. Conditional sharp bounds from zeta
        z = fwd["zeta"]
        delta = np.sqrt(z / (r * (1.0 - z)))
        Lam = inv["Lambda"]
        fs_lo_z = 1.0 / (1.0 + Lam * (1.0 + delta) ** 2)
        fs_hi_z = 1.0 / (1.0 + Lam * (1.0 - delta) ** 2) if delta < 1.0 else 1.0
        assert fs_lo_z - 1e-9 <= f_s <= fs_hi_z + 1e-9

    assert max_inv_err < 1e-7
    assert max_Z_err < 1e-12
    assert max_R_err < 1e-7
    assert max_Y_err < 1e-7
    assert max_Bmu_viol <= 1e-12
    assert max_alpha_viol <= 1e-12

    # 6. Constructive No-Go theorem + saturation checks for fixed (c_+, c_-, c_kappa)
    rho0, cp, cm, ck = 1.0, 1.828, 0.595, 1.486
    c0_sq = cp**2 * cm**2 / ck**2
    cB0_sq = (cp**2 - ck**2) * (ck**2 - cm**2) / ck**2
    Lam = cB0_sq / c0_sq
    r = cB0_sq / ck**2
    nogo_max_err = 0.0
    for target_fs in [0.01, 0.25, 0.50, 0.75, 0.99]:
        eta_sol = np.sqrt(Lam * target_fs / (1.0 - target_fs)) - 1.0
        inv_s = inverse_hydro(rho0, cp, cm, ck, eta_sol)
        fwd_s = forward_hydro(rho0, inv_s["kappa_w_inv"], inv_s["gamma"], inv_s["B_rho"], inv_s["f_s"])
        nogo_max_err = max(
            nogo_max_err,
            abs(fwd_s["c_plus"] - cp),
            abs(fwd_s["c_minus"] - cm),
            abs(fwd_s["c_kappa"] - ck),
            abs(inv_s["f_s"] - target_fs),
        )
    assert nogo_max_err < 1e-12

    # Saturation of universal bounds B_mu^max and (d ln rho / d ln d)_mu extrema
    eta_Bmu = -1.0 / (1.0 + r)
    inv_Bmu = inverse_hydro(rho0, cp, cm, ck, eta_Bmu)
    Bmu_max_exact = rho0 * (cp**2 + cm**2 - c0_sq)
    sat_Bmu_err = abs(inv_Bmu["B_mu"] - Bmu_max_exact) / Bmu_max_exact
    assert sat_Bmu_err < 1e-14

    eta_a_lo = -1.0 / np.sqrt(1.0 + r)
    eta_a_hi = +1.0 / np.sqrt(1.0 + r)
    inv_alo = inverse_hydro(rho0, cp, cm, ck, eta_a_lo)
    inv_ahi = inverse_hydro(rho0, cp, cm, ck, eta_a_hi)
    sat_a_err = max(
        abs((-inv_alo["gamma"] / inv_alo["kappa_w_inv"]) - (-0.5 * (np.sqrt(1.0 + r) + 1.0))),
        abs((-inv_ahi["gamma"] / inv_ahi["kappa_w_inv"]) - (+0.5 * (np.sqrt(1.0 + r) - 1.0))),
    )
    assert sat_a_err < 1e-14

    # Stationary-crystal zero-displacement points eta = -c_pm^2 / c0^2
    eta_stat_m = -(cm**2) / c0_sq
    inv_sm = inverse_hydro(rho0, cp, cm, ck, eta_stat_m)
    fwd_sm = forward_hydro(rho0, inv_sm["kappa_w_inv"], inv_sm["gamma"], inv_sm["B_rho"], inv_sm["f_s"])
    assert abs(fwd_sm["R_minus"]) < 1e-13 and abs(fwd_sm["Y_ratio"]) < 1e-24

    # 7. Analytical Jacobians and compressibility-blind sweet spots
    eta_t = -0.15
    base = inverse_hydro(rho0, cp, cm, ck, eta_t)
    fs0, Br0 = base["f_s"], base["B_rho"]
    eps = 1e-7
    S_fs_cp = -(1.0 - fs0) * 2.0 * ck**2 / (cp**2 - ck**2)
    S_fs_cm = +(1.0 - fs0) * 2.0 * ck**2 / (ck**2 - cm**2)
    S_fs_ck = -(1.0 - fs0) * 2.0 * ck**2 * (cp**2 + cm**2 - 2.0 * ck**2) / ((cp**2 - ck**2) * (ck**2 - cm**2))
    S_fs_eta = +(1.0 - fs0) * 2.0 / (1.0 + eta_t)
    fd_fs = [
        (inverse_hydro(rho0, cp * (1 + eps), cm, ck, eta_t)["f_s"] - inverse_hydro(rho0, cp * (1 - eps), cm, ck, eta_t)["f_s"]) / (2 * eps * fs0),
        (inverse_hydro(rho0, cp, cm * (1 + eps), ck, eta_t)["f_s"] - inverse_hydro(rho0, cp, cm * (1 - eps), ck, eta_t)["f_s"]) / (2 * eps * fs0),
        (inverse_hydro(rho0, cp, cm, ck * (1 + eps), eta_t)["f_s"] - inverse_hydro(rho0, cp, cm, ck * (1 - eps), eta_t)["f_s"]) / (2 * eps * fs0),
        (inverse_hydro(rho0, cp, cm, ck, eta_t + eps)["f_s"] - inverse_hydro(rho0, cp, cm, ck, eta_t - eps)["f_s"]) / (2 * eps * fs0),
    ]
    jac_fs_err = max(abs(a - b) for a, b in zip([S_fs_cp, S_fs_cm, S_fs_ck, S_fs_eta], fd_fs))

    S_B_cp = 2.0 * cp**2 / (cp**2 - ck**2)
    S_B_cm = -2.0 * cm**2 / (ck**2 - cm**2)
    S_B_ck = 2.0 * (cp**2 * cm**2 - ck**4) / ((cp**2 - ck**2) * (ck**2 - cm**2))
    S_B_eta = -2.0 / (1.0 + eta_t)
    fd_B = [
        (inverse_hydro(rho0, cp * (1 + eps), cm, ck, eta_t)["B_rho"] - inverse_hydro(rho0, cp * (1 - eps), cm, ck, eta_t)["B_rho"]) / (2 * eps * Br0),
        (inverse_hydro(rho0, cp, cm * (1 + eps), ck, eta_t)["B_rho"] - inverse_hydro(rho0, cp, cm * (1 - eps), ck, eta_t)["B_rho"]) / (2 * eps * Br0),
        (inverse_hydro(rho0, cp, cm, ck * (1 + eps), eta_t)["B_rho"] - inverse_hydro(rho0, cp, cm, ck * (1 - eps), eta_t)["B_rho"]) / (2 * eps * Br0),
        (inverse_hydro(rho0, cp, cm, ck, eta_t + eps)["B_rho"] - inverse_hydro(rho0, cp, cm, ck, eta_t - eps)["B_rho"]) / (2 * eps * Br0),
    ]
    jac_B_err = max(abs(a - b) for a, b in zip([S_B_cp, S_B_cm, S_B_ck, S_B_eta], fd_B))
    assert jac_fs_err < 1e-8 and jac_B_err < 1e-8

    # Sweet spots: d fs / d ck = 0 at ck^2 = (cp^2+cm^2)/2; d B_rho / d ck = 0 at ck = sqrt(cp*cm)
    ck_sw_fs = np.sqrt(0.5 * (cp**2 + cm**2))
    df_sw = (inverse_hydro(rho0, cp, cm, ck_sw_fs * (1 + eps), eta_t)["f_s"] - inverse_hydro(rho0, cp, cm, ck_sw_fs * (1 - eps), eta_t)["f_s"]) / (2 * eps)
    ck_sw_B = np.sqrt(cp * cm)
    dB_sw = (inverse_hydro(rho0, cp, cm, ck_sw_B * (1 + eps), eta_t)["B_rho"] - inverse_hydro(rho0, cp, cm, ck_sw_B * (1 - eps), eta_t)["B_rho"]) / (2 * eps)
    assert abs(df_sw) < 1e-9 and abs(dB_sw) < 1e-9

    print(f"  Max inverse round-trip error (5000 trials):     {max_inv_err:.3e}")
    print(f"  Max spectral weight Z_pm error:                 {max_Z_err:.3e}")
    print(f"  Max eigenvector ratio R_pm error:               {max_R_err:.3e}")
    print(f"  Max Bragg-satellite ratio Y-/Y+ error:          {max_Y_err:.3e}")
    print(f"  Max universal B_mu bound violation:             {max_Bmu_viol:.3e} (saturation err: {sat_Bmu_err:.2e})")
    print(f"  Max universal (d ln rho / d ln d)_mu violation: {max_alpha_viol:.3e} (saturation err: {sat_a_err:.2e})")
    print(f"  Constructive No-Go (f_s in [0.01..0.99]) err:   {nogo_max_err:.3e}")
    print(f"  Stationary-crystal point |R_-| at eta=-c-^2/c0^2: {abs(fwd_sm['R_minus']):.3e}")
    print(f"  Analytical Jacobian FD errors (f_s, B_rho):     {jac_fs_err:.3e}, {jac_B_err:.3e}")
    print(f"  Sweet-spot derivatives |df_s/dln ck|, |dB/dln ck|: {abs(df_sw):.3e}, {abs(dB_sw):.3e}")
    print("  [PASS] Block 1 passed.\n")


# =============================================================================
# Lima-Pelster LHY function Q_5(eps_dd)
# =============================================================================
def Q5_exact(eps_dd):
    if eps_dd <= 1.0:
        u, w = np.polynomial.legendre.leggauss(64)
        u = 0.5 * (u + 1.0)
        w = 0.5 * w
        return float(np.sum(w * (1.0 - eps_dd + 3.0 * eps_dd * u**2) ** 2.5))
    u0 = np.sqrt((eps_dd - 1.0) / (3.0 * eps_dd))
    u, w = np.polynomial.legendre.leggauss(64)
    u_s = 0.5 * (1.0 - u0) * u + 0.5 * (1.0 + u0)
    w_s = 0.5 * (1.0 - u0) * w
    val = 1.0 - eps_dd + 3.0 * eps_dd * u_s**2
    return float(np.sum(w_s * np.maximum(val, 0.0) ** 2.5))


# =============================================================================
# Part 2: Quasi-1D Tubular 164Dy Dipolar eGPE + LHY + Hermitian Bloch-BdG
# =============================================================================
def U_dd_kernel_1d(k, g_dd):
    k = np.asarray(k, dtype=float)
    scalar = k.ndim == 0
    k = np.atleast_1d(k)
    q = 0.5 * k**2
    out = np.empty_like(q)
    s0 = q == 0.0
    sm = (q > 0.0) & (q <= 500.0)
    sl = q > 500.0
    out[s0] = 0.5
    qm = q[sm]
    out[sm] = 0.5 - 1.5 * qm * np.exp(qm) * exp1(qm)
    if np.any(sl):
        ql = q[sl]
        out[sl] = 0.5 - 1.5 * (1.0 - 1.0/ql + 2.0/ql**2 - 6.0/ql**3 + 24.0/ql**4 - 120.0/ql**5)
    res = g_dd * out
    return float(res[0]) if scalar else res


class Dipolar1DTube:
    def __init__(self, a_s_a0, l_perp_um=2.0, N_grid=64):
        self.a_s_a0 = a_s_a0
        self.l_perp = l_perp_um * 1e-6
        self.N = N_grid
        a_s_SI = a_s_a0 * A0_SI
        self.eps_dd = A_DD_SI / a_s_SI
        self.g = 2.0 * a_s_SI / self.l_perp
        self.g_dd = 2.0 * A_DD_SI / self.l_perp
        self.Q5 = Q5_exact(self.eps_dd)
        self.gamma_qf = (256.0 / (15.0 * np.pi)) * (a_s_SI / self.l_perp) ** 2.5 * self.Q5

    def U_eff_k(self, k):
        return self.g + U_dd_kernel_1d(k, self.g_dd)

    def _eval(self, psi, d):
        N = self.N
        dx = d / N
        k_r = 2.0 * np.pi * np.fft.rfftfreq(N, d=dx)
        U_kr = self.U_eff_k(k_r)
        psi_k = np.fft.rfft(psi) / N
        n = psi**2
        V_H = np.fft.irfft(U_kr * (np.fft.rfft(n) / N) * N, n=N)
        mult = np.full(len(k_r), 2.0)
        mult[0] = 1.0
        if N % 2 == 0:
            mult[-1] = 1.0
        eps = float(
            0.5 * np.sum(mult * (k_r**2) * (np.abs(psi_k) ** 2))
            + 0.5 * np.mean(n * V_H)
            + 0.4 * self.gamma_qf * np.mean(np.abs(psi) ** 5)
        )
        Tpsi = np.fft.irfft(0.5 * (k_r**2) * psi_k * N, n=N)
        Hpsi = Tpsi + (V_H + self.gamma_qf * np.abs(psi) ** 3) * psi
        nbar = float(np.mean(n))
        mu = float(np.mean(psi * Hpsi) / nbar)
        r_vec = Hpsi - mu * psi
        resid = float(np.linalg.norm(r_vec) / np.linalg.norm(psi))
        return eps, mu, V_H, r_vec, resid

    def solve_ground_state(self, nbar, d, psi_init=None):
        N = self.N
        M = N // 2 + 1
        dx = d / N
        x = np.arange(N) * dx
        k_r = 2.0 * np.pi * np.fft.rfftfreq(N, d=dx)
        U_kr = self.U_eff_k(k_r)
        mult = np.full(M, 2.0)
        mult[0] = 1.0
        if N % 2 == 0:
            mult[-1] = 1.0

        if psi_init is None:
            psi0 = np.sqrt(nbar) * (1.0 + 0.5 * np.cos(2.0 * np.pi * x / d))
            psi0 = np.maximum(psi0, 1e-4 * np.sqrt(nbar))
            psi0 *= np.sqrt(nbar / np.mean(psi0**2))
            c_init = np.fft.rfft(psi0).real / N
        else:
            psi0 = psi_init * np.sqrt(nbar / np.mean(psi_init**2))
            c_init = np.fft.rfft(psi0).real / N

        def unpack(c):
            scale = np.sqrt(nbar / np.sum(mult * c**2))
            cn = c * scale
            return cn, np.fft.irfft(cn * N, n=N), scale

        def e_and_g(c):
            cn, psi, scale = unpack(c)
            n = psi**2
            V_H = np.fft.irfft(U_kr * (np.fft.rfft(n) / N) * N, n=N)
            E = 0.5 * np.sum(mult * (k_r**2) * cn**2) + 0.5 * np.mean(n * V_H) + 0.4 * self.gamma_qf * np.mean(np.abs(psi) ** 5)
            Hpsi_k = np.fft.rfft((V_H + self.gamma_qf * np.abs(psi) ** 3) * psi).real / N + 0.5 * (k_r**2) * cn
            mu = np.sum(mult * cn * Hpsi_k) / nbar
            return E, 2.0 * mult * (Hpsi_k - mu * cn) * scale

        _, _, _, _, r0 = self._eval(np.fft.irfft(c_init * N, n=N), d)
        if r0 > 1e-3:
            res = minimize(e_and_g, c_init, jac=True, method="BFGS", options={"gtol": 1e-7, "maxiter": 500})
            _, psi, _ = unpack(res.x)
        else:
            _, psi, _ = unpack(c_init)
        if np.mean(psi) < 0:
            psi = -psi

        E_mat = np.cos(np.outer(x, k_r)) * mult[None, :]
        P_mat = np.cos(np.outer(k_r, x)) / N
        G_full = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)
        F = np.exp(-1j * np.outer(G_full, np.arange(N) * dx)) / np.sqrt(N)
        Fh = F.conj().T
        T0 = ((Fh * (0.5 * G_full**2)) @ F).real
        W0 = ((Fh * self.U_eff_k(G_full)) @ F).real

        c = P_mat @ psi
        eps, mu, V_H, r_vec, resid = self._eval(psi, d)
        for _ in range(15):
            if resid < 1e-13 and abs(np.mean(psi**2) - nbar) / nbar < 1e-14:
                break
            M0 = T0 + np.diag(V_H + 4.0 * self.gamma_qf * np.abs(psi) ** 3 - mu) + 2.0 * (psi[:, None] * W0 * psi[None, :])
            M_even = P_mat @ M0 @ E_mat
            J = np.zeros((M + 1, M + 1))
            J[:M, :M] = M_even
            J[:M, M] = -c
            J[M, :M] = 2.0 * mult * c
            rhs = np.zeros(M + 1)
            rhs[:M] = -(P_mat @ r_vec)
            rhs[M] = -(np.sum(mult * c**2) - nbar)
            step = solve(J, rhs)
            dc = step[:M]
            alpha_s = 1.0
            for _ in range(10):
                c_t = c + alpha_s * dc
                psi_t = E_mat @ c_t
                eps_t, mu_t, V_Ht, r_t, resid_t = self._eval(psi_t, d)
                if resid_t < resid or alpha_s < 1e-3:
                    c, psi, eps, mu, V_H, r_vec, resid = c_t, psi_t, eps_t, mu_t, V_Ht, r_t, resid_t
                    break
                alpha_s *= 0.5

        if np.mean(psi) < 0:
            psi = -psi
        n = psi**2
        return {
            "psi": psi,
            "n": n,
            "V_H": V_H,
            "eps": eps,
            "mu": mu,
            "resid": resid,
            "f_s_leggett": float(1.0 / (nbar * np.mean(1.0 / np.maximum(n, 1e-300)))),
            "contrast": float((np.max(n) - np.min(n)) / (np.max(n) + np.min(n))),
            "d": d,
            "nbar": nbar,
        }

    def find_equilibrium_d(self, nbar, d_bracket, psi_init=None):
        cache = {"psi": psi_init}

        def obj(d):
            s = self.solve_ground_state(nbar, d, psi_init=cache["psi"])
            if s["contrast"] > 1e-3:
                cache["psi"] = s["psi"]
            return s["eps"]

        opt = minimize_scalar(obj, bounds=d_bracket, method="bounded", options={"xatol": 1e-11})
        d0 = float(opt.x)
        return d0, self.solve_ground_state(nbar, d0, psi_init=cache["psi"])

    def compute_fs_twist(self, sol):
        N, d, nbar, psi0 = self.N, sol["d"], sol["nbar"], sol["psi"]
        dx = d / N
        G = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)
        F = np.exp(-1j * np.outer(G, np.arange(N) * dx)) / np.sqrt(N)
        L0 = ((F.conj().T * (0.5 * G**2)) @ F).real + np.diag(sol["V_H"] + self.gamma_qf * psi0**3 - sol["mu"])
        psi0_p = np.fft.ifft(1j * G * np.fft.fft(psi0)).real
        L0_reg = L0 + np.outer(psi0, psi0) / np.sum(psi0**2)
        chi1 = solve(L0_reg, psi0_p)
        return float(1.0 - (2.0 / nbar) * np.mean(psi0_p * chi1))

    def compute_thermodynamics(self, nbar, d0, sol0, check_direct_eta=False):
        psi0 = sol0["psi"]
        dn, dd = nbar * 1e-4, d0 * 1e-4
        s_np = self.solve_ground_state(nbar + dn, d0, psi_init=psi0)
        s_nm = self.solve_ground_state(nbar - dn, d0, psi_init=psi0)
        s_dp = self.solve_ground_state(nbar, d0 + dd, psi_init=psi0)
        s_dm = self.solve_ground_state(nbar, d0 - dd, psi_init=psi0)
        s_2dp = self.solve_ground_state(nbar, d0 + 2 * dd, psi_init=psi0)
        s_2dm = self.solve_ground_state(nbar, d0 - 2 * dd, psi_init=psi0)

        kw = nbar**2 * (s_np["mu"] - s_nm["mu"]) / (2.0 * dn)
        gam = nbar * d0 * (s_dp["mu"] - s_dm["mu"]) / (2.0 * dd)
        Br = d0**2 * (-s_2dp["eps"] + 16.0 * s_dp["eps"] - 30.0 * sol0["eps"] + 16.0 * s_dm["eps"] - s_2dm["eps"]) / (12.0 * dd**2)
        kb = kw - gam**2 / Br
        B_mu = Br - gam**2 / kw
        out = {
            "kappa_w_inv": kw,
            "gamma": gam,
            "B_rho": Br,
            "kappa_bulk_inv": kb,
            "c_kappa": np.sqrt(kb / nbar),
            "B_mu": B_mu,
            "eta": -gam / Br,
            "zeta": gam**2 / (kw * Br),
        }
        if check_direct_eta:
            d_p, _ = self.find_equilibrium_d(nbar + dn, (d0 * 0.995, d0 * 1.005), psi_init=psi0)
            d_m, _ = self.find_equilibrium_d(nbar - dn, (d0 * 0.995, d0 * 1.005), psi_init=psi0)
            out["eta_direct"] = (nbar / d0) * (d_p - d_m) / (2.0 * dn)
        return out

    def solve_bdg(self, sol, k_bloch):
        N, d, nbar, psi0 = self.N, sol["d"], sol["nbar"], sol["psi"]
        dx = d / N
        x = np.arange(N) * dx
        q0 = 2.0 * np.pi / d
        G = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)
        q_modes = G + k_bloch
        F = np.exp(-1j * np.outer(G, x)) / np.sqrt(N)
        Fh = F.conj().T

        L0 = (Fh * (0.5 * q_modes**2)) @ F + np.diag(sol["V_H"] + self.gamma_qf * psi0**3 - sol["mu"])
        L0 = 0.5 * (L0 + L0.conj().T)
        W_mat = (Fh * self.U_eff_k(q_modes)) @ F
        M_mat = L0 + 2.0 * (psi0[:, None] * W_mat * psi0[None, :]) + np.diag(3.0 * self.gamma_qf * psi0**3)
        M_mat = 0.5 * (M_mat + M_mat.conj().T)

        U = cholesky(L0, lower=False)
        H_sym = U @ M_mat @ U.conj().T
        H_sym = 0.5 * (H_sym + H_sym.conj().T)
        evals, evecs = eigh(H_sym)

        n0 = psi0**2
        n0_prime = np.fft.ifft(1j * G * np.fft.fft(n0)).real
        n1 = float(np.mean(n0 * np.cos(q0 * x)))
        modes = []
        for idx in range(2):
            w = float(np.sqrt(max(evals[idx], 0.0)))
            f = (U.conj().T @ evecs[:, idx]) * np.sqrt(N / w)
            M_k = np.mean(psi0 * f)
            M_q0k = np.mean(np.exp(-1j * q0 * x) * psi0 * f)
            Z = float(2.0 * w * (np.abs(M_k) ** 2) / (nbar * k_bloch**2))
            W_bragg = float(2.0 * w * (np.abs(M_q0k) ** 2))
            I_bragg = float(2.0 * (k_bloch**2) * (np.abs(M_q0k) ** 2) / w)
            dn_amp = 2.0 * psi0 * f
            u0 = -np.mean(n0_prime * dn_amp) / np.mean(n0_prime**2)
            R = float(((1j * k_bloch * u0) / (np.mean(dn_amp) / nbar)).real)
            modes.append({"c": w / k_bloch, "Z": Z, "R": R, "W_bragg": W_bragg, "I_bragg": I_bragg, "n1": n1})
        return modes


def verify_1d_benchmark():
    print("=" * 88)
    print("BLOCK 2: QUASI-1D TUBULAR 164Dy DIPOLAR eGPE + LHY + BLOCH-BdG BENCHMARK")
    print("=" * 88)
    l_um = 2.0
    nbar = 10000.0
    print(f"  164Dy constants: a_dd = {A_DD_A0:.4f} a_0, l_perp = {l_um} um, n_1D = {nbar/l_um:.0f}/um (nbar={nbar:.0f})")
    print(f"  {'a_s':>5} {'d0':>6} {'C':>6} {'fs_tw':>7} {'fs(0)':>7} {'bias%':>7} {'fs(eta)':>7} "
          f"{'eta':>7} {'zeta':>6} {'r':>6} {'c+':>6} {'c-':>6} {'ck':>6} {'err_sum(k)':>10} {'err_Z+':>8}")

    psi_p, d_p = None, None
    sol_85, th_85, solver_85 = None, None, None
    saved_1d = {}
    for a_s in [87.0, 86.5, 86.0, 85.0, 84.0, 82.0, 80.0, 78.0, 75.0]:
        solver = Dipolar1DTube(a_s, l_perp_um=l_um, N_grid=64)
        br = (1.05, 1.55) if d_p is None else (d_p * 0.90, d_p * 1.15)
        d0, sol0 = solver.find_equilibrium_d(nbar, br, psi_init=psi_p)
        psi_p, d_p = sol0["psi"], d0
        assert sol0["resid"] < 1e-11

        fs_tw = solver.compute_fs_twist(sol0)
        assert abs(fs_tw - sol0["f_s_leggett"]) < 1e-10
        th = solver.compute_thermodynamics(nbar, d0, sol0, check_direct_eta=(a_s == 85.0))
        if a_s == 85.0:
            assert abs(th["eta"] - th["eta_direct"]) < 5e-4
            sol_85, th_85, solver_85 = sol0, th, solver
        saved_1d[a_s] = {"solver": solver, "d0": d0, "sol": sol0, "th": th, "fs_tw": fs_tw}

        k_b = 1e-3 * (2.0 * np.pi / d0)
        modes = solver.solve_bdg(sol0, k_b)
        cm, cp = modes[0]["c"], modes[1]["c"]
        Zp = modes[1]["Z"]

        # Nonlocal k-renormalized compressibility at k_b
        dU = solver.U_eff_k(k_b) - solver.U_eff_k(0.0)
        kw_k = th["kappa_w_inv"] + nbar**2 * dU
        kb_k = kw_k - th["gamma"] ** 2 / th["B_rho"]
        ck_k = np.sqrt(kb_k / nbar)
        fn = 1.0 - fs_tw
        sum_hk = (kw_k - 2.0 * th["gamma"] + th["B_rho"] / fn) / nbar
        err_sum_k = abs((cp**2 + cm**2) - sum_hk) / sum_hk
        assert err_sum_k < 5e-4

        Lam = (cp**2 - ck_k**2) * (ck_k**2 - cm**2) / (cp**2 * cm**2)
        r_val = (cp**2 - ck_k**2) * (ck_k**2 - cm**2) / (ck_k**4)
        fs_0 = 1.0 / (1.0 + Lam)
        fs_e = (1.0 + th["eta"]) ** 2 / ((1.0 + th["eta"]) ** 2 + Lam)
        bias_pct = 100.0 * (fs_0 - fs_tw) / fs_tw
        Zp_h = cp**2 * (ck_k**2 - cm**2) / (ck_k**2 * (cp**2 - cm**2))
        err_Zp = abs(Zp - Zp_h)
        assert abs(fs_e - fs_tw) < 2e-4 and err_Zp < 1e-4

        print(f"  {a_s:5.1f} {d0:6.4f} {sol0['contrast']:6.3f} {fs_tw:7.4f} {fs_0:7.4f} {bias_pct:+7.1f} {fs_e:7.4f} "
              f"{th['eta']:+7.4f} {th['zeta']:6.4f} {r_val:6.4f} {cp:6.3f} {cm:6.3f} {th['c_kappa']:6.3f} "
              f"{err_sum_k:10.2e} {err_Zp:8.2e}")

    # Verify q0 + k Bragg-satellite sum rules & calibration-free Y-/Y+ inversion at a_s = 85.0 a_0
    q0 = 2.0 * np.pi / sol_85["d"]
    k_b = 1e-3 * q0
    m85 = solver_85.solve_bdg(sol_85, k_b)
    n1 = m85[0]["n1"]
    fn = 1.0 - sol_85["f_s_leggett"]
    fsum_bdg = m85[0]["W_bragg"] + m85[1]["W_bragg"]
    fsum_th = (q0**2 * n1**2) / (nbar * fn)
    inv_bdg = m85[0]["I_bragg"] + m85[1]["I_bragg"]
    inv_th = (q0**2 * n1**2) / th_85["B_mu"]
    Y_rat_bdg = m85[0]["W_bragg"] / m85[1]["W_bragg"]
    cm, cp = m85[0]["c"], m85[1]["c"]
    Zm, Zp = m85[0]["Z"], m85[1]["Z"]
    dU = solver_85.U_eff_k(k_b) - solver_85.U_eff_k(0.0)
    ck_k = np.sqrt(th_85["c_kappa"] ** 2 + nbar * dU)
    c0_sq = cp**2 * cm**2 / ck_k**2
    Y_rat_exact = (Zp / Zm) * ((cm**2 + th_85["eta"] * c0_sq) / (cp**2 + th_85["eta"] * c0_sq)) ** 2
    Y_rat_naive = (Zp / Zm) * (cm**2 / cp**2) ** 2
    rho_Y = np.sqrt(Y_rat_bdg * Zm / Zp)
    eta_from_Y = (rho_Y * cp**2 - cm**2) / ((1.0 - rho_Y) * c0_sq)
    assert abs(fsum_bdg / fsum_th - 1.0) < 1e-3
    assert abs(inv_bdg / inv_th - 1.0) < 2e-3
    assert abs(Y_rat_bdg - Y_rat_exact) / Y_rat_exact < 5e-3
    assert abs(eta_from_Y - th_85["eta"]) < 2e-3

    print(f"\n  Bragg-satellite (q0+k) check at a_s=85.0 a_0 (eta_true={th_85['eta']:.5f}, eta_dir={th_85['eta_direct']:.5f}):")
    print(f"    Bragg f-sum ratio (BdG / theory):       {fsum_bdg/fsum_th:.6f}")
    print(f"    Bragg static-sum ratio (BdG / theory):  {inv_bdg/inv_th:.6f}")
    print(f"    Y-/Y+ ratio: BdG={Y_rat_bdg:.5f}, exact(eta)={Y_rat_exact:.5f}, naive(eta=0)={Y_rat_naive:.5f}")
    print(f"    Calibration-free eta inferred from Y-/Y+: {eta_from_Y:.5f} (abs err {abs(eta_from_Y - th_85['eta']):.2e})")
    print("  [PASS] Block 2 passed.\n")

    # Block 3: Finite-k nonlocal dipolar k^2 ln(1/k) renormalization in 1D
    print("=" * 88)
    print("BLOCK 3: UNIVERSAL NONLOCAL DIPOLAR k^2 ln(1/k) FINITE-WAVEVECTOR RENORMALIZATION (1D)")
    print("=" * 88)
    fs_true = sol_85["f_s_leggett"]
    eta_t = th_85["eta"]
    ck0 = th_85["c_kappa"]
    print(f"  At a_s=85.0 a_0 (true f_s={fs_true:.5f}, eta={eta_t:.5f}, ck(0)={ck0:.4f}):")
    print(f"  {'k/q0':>6} {'L/d':>5} {'cp(k)':>7} {'cm(k)':>7} {'ck(k)':>7} {'dU/kw':>9} | {'fs(ck0,0)':>9} {'fs(ck0,e)':>9} {'fs(ckk,e)':>9} | {'err_ckk':>9}")
    for k_rel in [0.10, 0.07, 0.05, 0.03, 0.02, 0.01, 0.003]:
        k_b = k_rel * q0
        ms = solver_85.solve_bdg(sol_85, k_b)
        cm, cp = ms[0]["c"], ms[1]["c"]
        dU = solver_85.U_eff_k(k_b) - solver_85.U_eff_k(0.0)
        ckk = np.sqrt(ck0**2 + nbar * dU)
        dU_frac = (nbar**2 * dU) / th_85["kappa_w_inv"]

        def inv_f(cp_, cm_, ck_, eta_):
            if not (cm_ < ck_ < cp_):
                return np.nan
            L_ = (cp_**2 - ck_**2) * (ck_**2 - cm_**2) / (cp_**2 * cm_**2)
            return (1.0 + eta_) ** 2 / ((1.0 + eta_) ** 2 + L_)

        f_ck0_0 = inv_f(cp, cm, ck0, 0.0)
        f_ck0_e = inv_f(cp, cm, ck0, eta_t)
        f_ckk_e = inv_f(cp, cm, ckk, eta_t)
        err_k = abs(f_ckk_e - fs_true)
        assert err_k < 5e-3  # < 1% relative error even at L/d = 5 droplets!
        if k_rel >= 0.05:
            assert np.isnan(f_ck0_e)  # Demonstrates c_+(k) < c_kappa(0) failure without renormalization!
        print(f"  {k_rel:6.3f} {0.5/k_rel:5.1f} {cp:7.4f} {cm:7.4f} {ckk:7.4f} {dU_frac:+9.4f} | "
              f"{f_ck0_0:9.5f} {f_ck0_e:9.5f} {f_ckk_e:9.5f} | {err_k:9.2e}")
    print("  [PASS] Block 3 passed.\n")
    return saved_1d


# =============================================================================
# Part 3: Full 2D (x, z) Harmonically Trapped 164Dy Dipolar eGPE + 2D Bloch-BdG
# =============================================================================
class Dipolar2DTube:
    def __init__(self, a_s_a0, omega_z_Hz=100.0, omega_y_Hz=150.0, Nx=36, Nz=36, Lz=16.0):
        self.a_s_a0 = a_s_a0
        self.omega_z = 2.0 * np.pi * omega_z_Hz
        self.omega_y = 2.0 * np.pi * omega_y_Hz
        self.l_z = np.sqrt(C.hbar / (M_DY_SI * self.omega_z))
        self.l_y = np.sqrt(C.hbar / (M_DY_SI * self.omega_y))
        self.alpha_y = self.l_y / self.l_z
        self.Nx, self.Nz, self.Lz = Nx, Nz, Lz
        self.dz = Lz / Nz

        iz = np.arange(Nz)
        self.z = np.where(iz <= Nz // 2, iz * self.dz, (iz - Nz) * self.dz)
        self.V_trap = 0.5 * self.z**2
        self.kz = 2.0 * np.pi * np.fft.fftfreq(Nz, d=self.dz)

        a_s_SI = a_s_a0 * A0_SI
        self.eps_dd = A_DD_SI / a_s_SI
        self.g2d = np.sqrt(8.0 * np.pi) * (a_s_SI / self.l_y)
        self.gdd2d = np.sqrt(8.0 * np.pi) * (A_DD_SI / self.l_y)
        self.Q5 = Q5_exact(self.eps_dd)
        self.gamma_qf2d = (
            (128.0 / 3.0) * np.sqrt(0.4) * (np.pi ** (-0.25))
            * ((a_s_SI / self.l_z) ** 2.5) * (self.alpha_y ** (-1.5)) * self.Q5
        )

        self.Mz = Nz // 2 + 1
        self.kz_r = 2.0 * np.pi * np.fft.rfftfreq(Nz, d=self.dz)
        self.mult_z = np.full(self.Mz, 2.0)
        self.mult_z[0] = 1.0
        if Nz % 2 == 0:
            self.mult_z[-1] = 1.0
        self.Ez = np.cos(np.outer(self.z, self.kz_r)) * self.mult_z[None, :]
        self.Pz = np.cos(np.outer(self.kz_r, self.z)) / Nz
        self.Bz = np.cos(np.outer(self.z, self.kz_r)) * np.sqrt(self.mult_z / Nz)[None, :]

    def U_eff_2d(self, kx_grid, kz_grid):
        K2 = kx_grid**2 + kz_grid**2
        a = np.sqrt(0.5 * K2) * self.alpha_y
        ratio = np.where(K2 > 0.0, kz_grid**2 / np.maximum(K2, 1e-300), 0.0)
        return self.g2d + self.gdd2d * (3.0 * ratio * np.sqrt(np.pi) * a * erfcx(a) - 1.0)

    def _x_ops(self, d):
        Nx = self.Nx
        dx = d / Nx
        x = np.arange(Nx) * dx
        kx = 2.0 * np.pi * np.fft.fftfreq(Nx, d=dx)
        Mx = Nx // 2 + 1
        kx_r = 2.0 * np.pi * np.fft.rfftfreq(Nx, d=dx)
        mult_x = np.full(Mx, 2.0)
        mult_x[0] = 1.0
        if Nx % 2 == 0:
            mult_x[-1] = 1.0
        Ex = np.cos(np.outer(x, kx_r)) * mult_x[None, :]
        Px = np.cos(np.outer(kx_r, x)) / Nx
        return dx, x, kx, Mx, kx_r, mult_x, Ex, Px

    def _eval(self, psi, d):
        Nx, Nz = self.Nx, self.Nz
        dx = d / Nx
        kx = 2.0 * np.pi * np.fft.fftfreq(Nx, d=dx)
        U_k = self.U_eff_2d(kx[:, None], self.kz[None, :])
        T_k = 0.5 * (kx[:, None] ** 2 + self.kz[None, :] ** 2)
        psi_k = np.fft.fft2(psi) / (Nx * Nz)
        Tpsi = np.fft.ifft2(T_k * psi_k * (Nx * Nz)).real
        n = psi**2
        V_H = np.fft.ifft2(U_k * (np.fft.fft2(n) / (Nx * Nz)) * (Nx * Nz)).real
        wt = self.Lz / (Nx * Nz)
        nbar = float(wt * np.sum(n))
        eps = float(
            self.Lz * np.sum(T_k * (np.abs(psi_k) ** 2))
            + wt * np.sum(self.V_trap[None, :] * n)
            + 0.5 * wt * np.sum(n * V_H)
            + 0.4 * self.gamma_qf2d * wt * np.sum(np.abs(psi) ** 5)
        )
        Hpsi = Tpsi + (self.V_trap[None, :] + V_H + self.gamma_qf2d * np.abs(psi) ** 3) * psi
        mu = float(wt * np.sum(psi * Hpsi) / nbar)
        r_vec = Hpsi - mu * psi
        resid = float(np.linalg.norm(r_vec) / np.linalg.norm(psi))
        return eps, mu, V_H, r_vec, resid

    def solve_ground_state(self, nbar, d, psi_init=None):
        Nx, Nz, Mz = self.Nx, self.Nz, self.Mz
        dx, x, kx, Mx, kx_r, mult_x, Ex, Px = self._x_ops(d)
        U_k = self.U_eff_2d(kx[:, None], self.kz[None, :])
        T_k = 0.5 * (kx[:, None] ** 2 + self.kz[None, :] ** 2)
        wt = self.Lz / (Nx * Nz)
        mult_2d = mult_x[:, None] * self.mult_z[None, :]

        if psi_init is None:
            gz = np.exp(-0.5 * (self.z / 2.2) ** 2)
            fx = 1.0 + 0.5 * np.cos(2.0 * np.pi * x / d)
            psi0 = np.outer(fx, gz)
            psi0 *= np.sqrt(nbar / (wt * np.sum(psi0**2)))
        else:
            psi0 = psi_init * np.sqrt(nbar / (wt * np.sum(psi_init**2)))

        c0 = (Px @ psi0 @ self.Pz.T).ravel()

        def unpack(c_flat):
            c = c_flat.reshape(Mx, Mz)
            scale = np.sqrt(nbar / (self.Lz * np.sum(mult_2d * c**2)))
            cn = c * scale
            return cn, Ex @ cn @ self.Ez.T, scale

        def e_and_g(c_flat):
            cn, psi, scale = unpack(c_flat)
            psi_k = np.fft.fft2(psi) / (Nx * Nz)
            n = psi**2
            V_H = np.fft.ifft2(U_k * (np.fft.fft2(n) / (Nx * Nz)) * (Nx * Nz)).real
            E = (
                self.Lz * np.sum(T_k * np.abs(psi_k) ** 2)
                + wt * np.sum(self.V_trap[None, :] * n)
                + 0.5 * wt * np.sum(n * V_H)
                + 0.4 * self.gamma_qf2d * wt * np.sum(np.abs(psi) ** 5)
            )
            Tpsi = np.fft.ifft2(T_k * psi_k * (Nx * Nz)).real
            Hpsi = Tpsi + (self.V_trap[None, :] + V_H + self.gamma_qf2d * np.abs(psi) ** 3) * psi
            mu = wt * np.sum(psi * Hpsi) / nbar
            grad_c = (2.0 * self.Lz * mult_2d * (Px @ (Hpsi - mu * psi) @ self.Pz.T) * scale).ravel()
            return float(E), grad_c

        _, _, _, _, r0 = self._eval(Ex @ c0.reshape(Mx, Mz) @ self.Ez.T, d)
        if r0 > 5e-3:
            res = minimize(e_and_g, c0, jac=True, method="L-BFGS-B", options={"gtol": 1e-6, "ftol": 1e-13, "maxiter": 400})
            _, psi, _ = unpack(res.x)
        else:
            _, psi, _ = unpack(c0)
        if np.sum(psi) < 0:
            psi = -psi

        N_ee = Mx * Mz
        T_ee_diag = (0.5 * (kx_r[:, None] ** 2 + self.kz_r[None, :] ** 2)).ravel()
        E_2d = np.kron(Ex, self.Ez)
        P_2d = np.kron(Px, self.Pz)
        U_r_flat = self.U_eff_2d(kx_r[:, None], self.kz_r[None, :]).ravel()
        mult_flat = mult_2d.ravel()

        eps, mu, V_H, r_vec, resid = self._eval(psi, d)
        c_vec = (Px @ psi @ self.Pz.T).ravel()
        for _ in range(15):
            if resid < 1e-12 and abs(self.Lz * np.sum(mult_flat * c_vec**2) - nbar) / nbar < 1e-13:
                break
            psi_flat = psi.ravel()
            V_diag = (self.V_trap[None, :] + V_H + 4.0 * self.gamma_qf2d * np.abs(psi) ** 3 - mu).ravel()
            Q_psi = P_2d @ (psi_flat[:, None] * E_2d)
            M_ee = np.diag(T_ee_diag) + P_2d @ (V_diag[:, None] * E_2d) + 2.0 * (Q_psi @ (U_r_flat[:, None] * Q_psi))

            J = np.zeros((N_ee + 1, N_ee + 1))
            J[:N_ee, :N_ee] = M_ee
            J[:N_ee, N_ee] = -c_vec
            J[N_ee, :N_ee] = 2.0 * self.Lz * mult_flat * c_vec
            rhs = np.zeros(N_ee + 1)
            rhs[:N_ee] = -(P_2d @ r_vec.ravel())
            rhs[N_ee] = -(self.Lz * np.sum(mult_flat * c_vec**2) - nbar)
            step = solve(J, rhs)
            dc = step[:N_ee]
            alpha_s = 1.0
            for _ in range(8):
                c_t = c_vec + alpha_s * dc
                psi_t = (E_2d @ c_t).reshape(Nx, Nz)
                eps_t, mu_t, V_Ht, r_t, resid_t = self._eval(psi_t, d)
                if resid_t < resid or alpha_s < 1e-2:
                    c_vec, psi, eps, mu, V_H, r_vec, resid = c_t, psi_t, eps_t, mu_t, V_Ht, r_t, resid_t
                    break
                alpha_s *= 0.5

        if np.sum(psi) < 0:
            psi = -psi
        n = psi**2
        n_1d = self.dz * np.sum(n, axis=1)
        f_s_leg_upper = float(1.0 / (nbar * np.mean(1.0 / np.maximum(n_1d, 1e-300))))
        f_s_leg_lower = float((self.dz / nbar) * np.sum(1.0 / np.mean(1.0 / np.maximum(n, 1e-300), axis=0)))
        contrast = float((np.max(n_1d) - np.min(n_1d)) / (np.max(n_1d) + np.min(n_1d)))
        sigma_z_rms = float(np.sqrt(np.sum(self.z[None, :] ** 2 * n) / np.sum(n)))
        return {
            "psi": psi,
            "n": n,
            "n_1d": n_1d,
            "V_H": V_H,
            "eps": eps,
            "mu": mu,
            "resid": resid,
            "f_s_leg_lower": f_s_leg_lower,
            "f_s_leg_upper": f_s_leg_upper,
            "contrast": contrast,
            "sigma_z_rms": sigma_z_rms,
            "d": d,
            "nbar": nbar,
        }

    def find_equilibrium_d(self, nbar, d_bracket, psi_init=None, xatol=1e-9):
        cache = {"psi": psi_init}

        def obj(d):
            s = self.solve_ground_state(nbar, d, psi_init=cache["psi"])
            if s["contrast"] > 1e-3:
                cache["psi"] = s["psi"]
            return s["eps"]

        opt = minimize_scalar(obj, bounds=d_bracket, method="bounded", options={"xatol": xatol})
        d0 = float(opt.x)
        return d0, self.solve_ground_state(nbar, d0, psi_init=cache["psi"])

    def compute_fs_twist_2d(self, sol):
        Nx, Nz, Mz = self.Nx, self.Nz, self.Mz
        d, nbar, psi0 = sol["d"], sol["nbar"], sol["psi"]
        dx = d / Nx
        kx = 2.0 * np.pi * np.fft.fftfreq(Nx, d=dx)
        dpsi_dx = np.fft.ifft(1j * kx[:, None] * np.fft.fft(psi0, axis=0), axis=0).real

        Fx = np.exp(-1j * np.outer(kx, np.arange(Nx) * dx)) / np.sqrt(Nx)
        Tx = ((Fx.conj().T * (0.5 * kx**2)) @ Fx).real
        Tz_ze = np.diag(0.5 * self.kz_r**2)
        V_eff = self.V_trap[None, :] + sol["V_H"] + self.gamma_qf2d * np.abs(psi0) ** 3 - sol["mu"]
        L0_ze = np.kron(Tx, np.eye(Mz)) + np.kron(np.eye(Nx), Tz_ze)
        for ix in range(Nx):
            blk = self.Bz.T @ (V_eff[ix, :, None] * self.Bz)
            L0_ze[ix * Mz : (ix + 1) * Mz, ix * Mz : (ix + 1) * Mz] += blk

        psi0_ze = (psi0 @ self.Bz).ravel()
        dpsi_ze = (dpsi_dx @ self.Bz).ravel()
        L0_reg = L0_ze + np.outer(psi0_ze, psi0_ze) / np.dot(psi0_ze, psi0_ze)
        chi1_ze = solve(L0_reg, dpsi_ze)
        wt = self.Lz / (Nx * Nz)
        return float(1.0 - (2.0 / nbar) * wt * np.dot(dpsi_ze, chi1_ze))

    def compute_thermodynamics(self, nbar, d0, sol0, check_direct_eta=False):
        psi0 = sol0["psi"]
        dn, dd = nbar * 2e-4, d0 * 2e-4
        s_np = self.solve_ground_state(nbar + dn, d0, psi_init=psi0)
        s_nm = self.solve_ground_state(nbar - dn, d0, psi_init=psi0)
        s_dp = self.solve_ground_state(nbar, d0 + dd, psi_init=psi0)
        s_dm = self.solve_ground_state(nbar, d0 - dd, psi_init=psi0)
        s_2dp = self.solve_ground_state(nbar, d0 + 2 * dd, psi_init=psi0)
        s_2dm = self.solve_ground_state(nbar, d0 - 2 * dd, psi_init=psi0)

        kw = nbar**2 * (s_np["mu"] - s_nm["mu"]) / (2.0 * dn)
        gam = nbar * d0 * (s_dp["mu"] - s_dm["mu"]) / (2.0 * dd)
        Br = d0**2 * (-s_2dp["eps"] + 16.0 * s_dp["eps"] - 30.0 * sol0["eps"] + 16.0 * s_dm["eps"] - s_2dm["eps"]) / (12.0 * dd**2)
        kb = kw - gam**2 / Br
        dsz_dn = (nbar / sol0["sigma_z_rms"]) * (s_np["sigma_z_rms"] - s_nm["sigma_z_rms"]) / (2.0 * dn)
        out = {
            "kappa_w_inv": kw,
            "gamma": gam,
            "B_rho": Br,
            "kappa_bulk_inv": kb,
            "c_kappa": np.sqrt(kb / nbar),
            "B_mu": Br - gam**2 / kw,
            "eta": -gam / Br,
            "zeta": gam**2 / (kw * Br),
            "dln_sz_dln_n": dsz_dn,
        }
        if check_direct_eta:
            d_p, _ = self.find_equilibrium_d(nbar + dn, (d0 * 0.992, d0 * 1.008), psi_init=psi0, xatol=1e-9)
            d_m, _ = self.find_equilibrium_d(nbar - dn, (d0 * 0.992, d0 * 1.008), psi_init=psi0, xatol=1e-9)
            out["eta_direct"] = (nbar / d0) * (d_p - d_m) / (2.0 * dn)
        return out

    def solve_bdg_2d(self, sol, k_bloch):
        Nx, Nz, Mz = self.Nx, self.Nz, self.Mz
        d, nbar, psi0 = sol["d"], sol["nbar"], sol["psi"]
        dx = d / Nx
        Gx = 2.0 * np.pi * np.fft.fftfreq(Nx, d=dx)
        qx = Gx + k_bloch
        Fx = np.exp(-1j * np.outer(Gx, np.arange(Nx) * dx)) / np.sqrt(Nx)
        Phi = np.kron(Fx, self.Bz.T)
        Phih = Phi.conj().T

        T_diag = (0.5 * (qx[:, None] ** 2 + self.kz_r[None, :] ** 2)).ravel()
        V_L0 = (self.V_trap[None, :] + sol["V_H"] + self.gamma_qf2d * np.abs(psi0) ** 3 - sol["mu"]).ravel()
        L0 = np.diag(T_diag) + Phi @ (V_L0[:, None] * Phih)
        L0 = 0.5 * (L0 + L0.conj().T)

        V_Kloc = (3.0 * self.gamma_qf2d * np.abs(psi0) ** 3).ravel()
        U_diag = self.U_eff_2d(qx[:, None], self.kz_r[None, :]).ravel()
        Q = Phi @ (psi0.ravel()[:, None] * Phih)
        M_mat = L0 + Phi @ (V_Kloc[:, None] * Phih) + 2.0 * (Q @ (U_diag[:, None] * Q))
        M_mat = 0.5 * (M_mat + M_mat.conj().T)

        U = cholesky(L0, lower=False)
        H_sym = U @ M_mat @ U.conj().T
        H_sym = 0.5 * (H_sym + H_sym.conj().T)
        evals, evecs = eigh(H_sym)

        wt = self.Lz / (Nx * Nz)
        modes = []
        for idx in range(2):
            w = float(np.sqrt(max(evals[idx], 0.0)))
            f_real = (Phih @ (U.conj().T @ evecs[:, idx])).reshape(Nx, Nz) / np.sqrt(wt * w)
            M_nk = wt * np.sum(psi0 * f_real)
            Z = float(2.0 * w * (np.abs(M_nk) ** 2) / (nbar * k_bloch**2))
            modes.append({"c": w / k_bloch, "Z": Z})
        return modes


def verify_2d_benchmarks():
    print("=" * 88)
    print("BLOCK 4: FULL 2D (x, z) HARMONICALLY TRAPPED 164Dy eGPE + LHY + 2D BLOCH-BdG")
    print("=" * 88)
    wz, wy, nbar = 100.0, 150.0, 2000.0
    s_ref = Dipolar2DTube(94.0, omega_z_Hz=wz, omega_y_Hz=wy, Nx=36, Nz=36, Lz=16.0)
    v_unit_mm_s = s_ref.l_z * s_ref.omega_z * 1e3
    print(f"  Trap: omega_z=2pi*{wz:.0f} Hz (l_z={s_ref.l_z*1e6:.3f} um), omega_y=2pi*{wy:.0f} Hz (l_y={s_ref.l_y*1e6:.3f} um)")
    print(f"  Density: nbar={nbar:.0f} (n_1D={nbar/(s_ref.l_z*1e6):.0f}/um); velocity unit l_z*omega_z = {v_unit_mm_s:.4f} mm/s")
    print(f"  {'a_s':>5} {'d_um':>5} {'sz':>5} {'C':>6} {'LegL':>6} {'fs_tw':>6} {'LegU':>6} | "
          f"{'fs(0)':>6} {'bias%':>6} {'fs(e)':>6} {'eta':>7} {'zeta':>6} | {'c+':>6} {'c-':>6} {'ck':>6} {'err_sum':>8} {'err_Z+':>8}")

    psi_p, d_p = None, None
    saved_2d = {}
    for a_s in [95.0, 94.0, 93.0, 92.0, 90.0]:
        solver = Dipolar2DTube(a_s, omega_z_Hz=wz, omega_y_Hz=wy, Nx=36, Nz=36, Lz=16.0)
        br = (4.1, 4.7) if d_p is None else (d_p * 0.92, d_p * 1.14)
        d0, sol0 = solver.find_equilibrium_d(nbar, br, psi_init=psi_p)
        psi_p, d_p = sol0["psi"], d0
        assert sol0["resid"] < 1e-11

        fs_tw = solver.compute_fs_twist_2d(sol0)
        # Strict two-sided Leggett sandwich
        assert sol0["f_s_leg_lower"] - 1e-12 <= fs_tw <= sol0["f_s_leg_upper"] + 1e-12

        th = solver.compute_thermodynamics(nbar, d0, sol0, check_direct_eta=(a_s == 93.0))
        if a_s == 93.0:
            assert abs(th["eta"] - th["eta_direct"]) < 5e-4

        k_b = 2e-3 * (2.0 * np.pi / d0)
        modes = solver.solve_bdg_2d(sol0, k_b)
        cm, cp = modes[0]["c"], modes[1]["c"]
        Zp = modes[1]["Z"]
        ck = th["c_kappa"]
        fn = 1.0 - fs_tw
        sum_h = (th["kappa_w_inv"] - 2.0 * th["gamma"] + th["B_rho"] / fn) / nbar
        prod_h = (fs_tw / fn) * (th["kappa_bulk_inv"] * th["B_rho"]) / (nbar**2)
        err_sum = abs((cp**2 + cm**2) - sum_h) / sum_h
        err_prd = abs((cp**2 * cm**2) - prod_h) / prod_h
        assert err_sum < 1e-4 and err_prd < 2e-4

        Lam = (cp**2 - ck**2) * (ck**2 - cm**2) / (cp**2 * cm**2)
        fs_0 = 1.0 / (1.0 + Lam)
        fs_e = (1.0 + th["eta"]) ** 2 / ((1.0 + th["eta"]) ** 2 + Lam)
        bias_pct = 100.0 * (fs_0 - fs_tw) / fs_tw
        Zp_h = cp**2 * (ck**2 - cm**2) / (ck**2 * (cp**2 - cm**2))
        err_Zp = abs(Zp - Zp_h)
        assert abs(fs_e - fs_tw) < 2e-4 and err_Zp < 1e-4

        saved_2d[a_s] = {"solver": solver, "sol": sol0, "th": th, "fs_tw": fs_tw, "cp": cp, "cm": cm}
        print(f"  {a_s:5.1f} {d0*solver.l_z*1e6:5.2f} {sol0['sigma_z_rms']:5.2f} {sol0['contrast']:6.4f} "
              f"{sol0['f_s_leg_lower']:6.4f} {fs_tw:6.4f} {sol0['f_s_leg_upper']:6.4f} | "
              f"{fs_0:6.4f} {bias_pct:+6.1f} {fs_e:6.4f} {th['eta']:+7.4f} {th['zeta']:6.4f} | "
              f"{cp:6.3f} {cm:6.3f} {ck:6.3f} {err_sum:8.2e} {err_Zp:8.2e}")

    print(f"  Direct eta cross-check at a_s=93.0 a_0: eta(-gamma/B)={saved_2d[93.0]['th']['eta']:+.5f}, "
          f"eta_direct(d ln d0/d ln n)={saved_2d[93.0]['th']['eta_direct']:+.5f}")
    print("  [PASS] Block 4 passed.\n")

    # Block 5: 2D finite-k matched static response + Magnetostrictive zero-coupling (eta=0) regime
    print("=" * 88)
    print("BLOCK 5: 2D FINITE-k MATCHED-c_kappa(k) RECOVERY & MAGNETOSTRICTIVE eta=0 MAGIC REGIME")
    print("=" * 88)
    s93 = saved_2d[93.0]["solver"]
    sol93 = saved_2d[93.0]["sol"]
    th93 = saved_2d[93.0]["th"]
    fs93 = saved_2d[93.0]["fs_tw"]
    q0_93 = 2.0 * np.pi / sol93["d"]
    print(f"  (a) 2D finite-k matched-c_kappa(k) at a_s=93.0 a_0 (true fs_tw={fs93:.5f}, eta={th93['eta']:+.5f}):")
    print(f"      {'k/q0':>6} {'L/d':>5} {'cp(k)':>7} {'cm(k)':>7} {'ck_sr':>7} | {'fs(ck0,0)':>9} {'fs(ck0,e)':>9} {'fs(ck_sr,e)':>11} {'rel_err%':>9}")
    for k_rel in [0.10, 0.05, 0.02, 0.002]:
        ms = s93.solve_bdg_2d(sol93, k_rel * q0_93)
        cm, cp = ms[0]["c"], ms[1]["c"]
        Zm, Zp = ms[0]["Z"], ms[1]["Z"]
        ck_sr = 1.0 / np.sqrt(Zp / cp**2 + Zm / cm**2)
        ck0 = th93["c_kappa"]
        f_0 = 1.0 / (1.0 + (cp**2 - ck0**2) * (ck0**2 - cm**2) / (cp**2 * cm**2))
        f_e0 = (1.0 + th93["eta"]) ** 2 / ((1.0 + th93["eta"]) ** 2 + (cp**2 - ck0**2) * (ck0**2 - cm**2) / (cp**2 * cm**2))
        f_sr = (1.0 + th93["eta"]) ** 2 / ((1.0 + th93["eta"]) ** 2 + (cp**2 - ck_sr**2) * (ck_sr**2 - cm**2) / (cp**2 * cm**2))
        rel_err_pct = 100.0 * (f_sr - fs93) / fs93
        assert abs(rel_err_pct) < 1.0  # < 1% even at L/d = 5 droplets!
        print(f"      {k_rel:6.3f} {0.5/k_rel:5.1f} {cp:7.4f} {cm:7.4f} {ck_sr:7.4f} | "
              f"{f_0:9.5f} {f_e0:9.5f} {f_sr:11.5f} {rel_err_pct:+8.2f}%")

    print(f"\n  (b) Magnetostrictive zero-coupling (eta=0) sign-change scan (omega_z=100 Hz, omega_y=150 Hz, nbar=1200):")
    print(f"      {'a_s':>5} {'d_um':>5} {'sz':>5} {'dln_sz':>7} {'C':>6} {'fs_tw':>7} {'eta':>8} {'zeta':>9}")
    psi_m, d_m = None, None
    etas_magic = []
    for a_s in [93.0, 92.0, 90.0, 89.0]:
        sm = Dipolar2DTube(a_s, omega_z_Hz=100.0, omega_y_Hz=150.0, Nx=28, Nz=32, Lz=16.0)
        br = (4.3, 5.0) if d_m is None else (d_m * 0.92, d_m * 1.18)
        d0m, solm = sm.find_equilibrium_d(1200.0, br, psi_init=psi_m, xatol=1e-8)
        psi_m, d_m = solm["psi"], d0m
        fs_m = sm.compute_fs_twist_2d(solm)
        thm = sm.compute_thermodynamics(1200.0, d0m, solm, check_direct_eta=False)
        etas_magic.append(thm["eta"])
        print(f"      {a_s:5.1f} {d0m*sm.l_z*1e6:5.2f} {solm['sigma_z_rms']:5.2f} {thm['dln_sz_dln_n']:+7.3f} "
              f"{solm['contrast']:6.3f} {fs_m:7.4f} {thm['eta']:+8.4f} {thm['zeta']:9.2e}")
    # Verify explicit sign change eta > 0 -> eta < 0!
    assert etas_magic[0] > 0.0 and etas_magic[-1] < 0.0
    print(f"      Confirmed sign change: eta = {etas_magic[0]:+.4f} (a_s=93 a_0) -> {etas_magic[-1]:+.4f} (a_s=89 a_0)!")
    print("  [PASS] Block 5 passed.\n")

    # Block 6: Quantitative experimental uncertainty propagation & sharp bounds benchmark
    print("=" * 88)
    print("BLOCK 6: EXPERIMENTAL UNCERTAINTY PROPAGATION & SHARP CONDITIONAL BOUNDS (2D 164Dy)")
    print("=" * 88)
    rng = np.random.default_rng(123)
    for a_s in [94.0, 90.0]:
        rec = saved_2d[a_s]
        cp, cm, ck = rec["cp"], rec["cm"], rec["th"]["c_kappa"]
        eta_t = rec["th"]["eta"]
        fs_t = rec["fs_tw"]
        inv = inverse_hydro(nbar, cp, cm, ck, eta_t)
        Lam, r = inv["Lambda"], inv["r"]

        # Exact analytical Jacobian sensitivities
        S_cp = -(1.0 - fs_t) * 2.0 * ck**2 / (cp**2 - ck**2)
        S_cm = +(1.0 - fs_t) * 2.0 * ck**2 / (ck**2 - cm**2)
        S_ck = -(1.0 - fs_t) * 2.0 * ck**2 * (cp**2 + cm**2 - 2.0 * ck**2) / ((cp**2 - ck**2) * (ck**2 - cm**2))
        S_eta = +(1.0 - fs_t) * 2.0 / (1.0 + eta_t)

        # Realistic 3% relative uncertainties on c+, c-, c_kappa and +/-0.03 on eta
        sig_rel = 0.03
        sig_eta = 0.03
        sig_fs_lin = fs_t * np.sqrt((S_cp * sig_rel) ** 2 + (S_cm * sig_rel) ** 2 + (S_ck * sig_rel) ** 2 + (S_eta * sig_eta) ** 2)

        # Cross-check with 50,000-sample small-noise Monte Carlo (0.5% noise for linear check, 3% for realistic)
        cp_mc = cp * (1.0 + rng.normal(0.0, 0.005, 50000))
        cm_mc = cm * (1.0 + rng.normal(0.0, 0.005, 50000))
        ck_mc = ck * (1.0 + rng.normal(0.0, 0.005, 50000))
        et_mc = eta_t + rng.normal(0.0, 0.005, 50000)
        L_mc = (cp_mc**2 - ck_mc**2) * (ck_mc**2 - cm_mc**2) / (cp_mc**2 * cm_mc**2)
        fs_mc = (1.0 + et_mc) ** 2 / ((1.0 + et_mc) ** 2 + L_mc)
        sig_lin_005 = fs_t * np.sqrt((S_cp * 0.005) ** 2 + (S_cm * 0.005) ** 2 + (S_ck * 0.005) ** 2 + (S_eta * 0.005) ** 2)
        assert abs(np.std(fs_mc) - sig_lin_005) / sig_lin_005 < 0.02

        # Sharp conditional bounds under |eta| <= 0.15 and under zeta <= 0.02
        eps_b = 0.15
        fs_lo_eta = (1.0 - eps_b) ** 2 / ((1.0 - eps_b) ** 2 + Lam)
        fs_hi_eta = (1.0 + eps_b) ** 2 / ((1.0 + eps_b) ** 2 + Lam)
        z_max = 0.02
        z_crit = r / (1.0 + r)
        d_z = np.sqrt(z_max / (r * (1.0 - z_max)))
        fs_lo_z = 1.0 / (1.0 + Lam * (1.0 + d_z) ** 2)
        fs_hi_z = 1.0 / (1.0 + Lam * (1.0 - d_z) ** 2) if d_z < 1.0 else 1.0
        Bmu_max = nbar * (cp**2 + cm**2 - inv["c0_sq"])
        assert fs_lo_eta <= fs_t <= fs_hi_eta
        assert fs_lo_z <= fs_t <= fs_hi_z
        assert inv["B_mu"] <= Bmu_max

        print(f"  a_s={a_s:4.1f} a_0 (f_s={fs_t:.4f}, eta={eta_t:+.4f}, r={r:.4f}, zeta_crit={z_crit:.4f}):")
        print(f"    Sensitivities d ln f_s / d(ln c+, ln c-, ln ck, eta): ({S_cp:+.3f}, {S_cm:+.3f}, {S_ck:+.3f}, {S_eta:+.3f})")
        print(f"    3% sound/ck + 0.03 eta budget: f_s = {fs_t:.4f} +/- {sig_fs_lin:.4f} (rel {100*sig_fs_lin/fs_t:.1f}%)")
        print(f"    Sharp |eta|<=0.15 bound on f_s: [{fs_lo_eta:.4f}, {fs_hi_eta:.4f}]")
        print(f"    Sharp zeta<=0.02 bound on f_s:  [{fs_lo_z:.4f}, {fs_hi_z:.4f}] (delta={d_z:.3f})")
        print(f"    Universal B_mu <= {Bmu_max:.1f} (actual B_mu={inv['B_mu']:.1f}, B_rho={inv['B_rho']:.1f})")
    print("  [PASS] Block 6 passed.\n")


# =============================================================================
# Part 4 (Block 7): Exact Finite-Temperature (T > 0) Three-Mode Hydrodynamics
# =============================================================================
def _full_5x5_finite_T(rho0, f_s, kw_T_inv, gamma_T, B_rho_T, T0, s0, c_rw, alpha_rho, alpha_w):
    """Exact 5x5 linearized collisional Andreev-Lifshitz hydrodynamic matrix for (drho/rho0, w, ds/s0, v_s, v_n=v_L)."""
    f_n = 1.0 - f_s
    dT_vec = (T0 / c_rw) * np.array([-rho0 * alpha_rho, -alpha_w, s0])
    dmu_vec = np.array([kw_T_inv / rho0, gamma_T / rho0, 0.0]) - alpha_rho * dT_vec
    dsig_vec = np.array([gamma_T / rho0, B_rho_T / rho0, 0.0]) - (alpha_w / rho0) * dT_vec
    force_vec = (dsig_vec - (s0 / rho0) * dT_vec) / f_n

    A5 = np.zeros((5, 5))
    A5[0, 3] = f_s
    A5[0, 4] = f_n
    A5[1, 4] = -1.0
    A5[2, 4] = +1.0
    A5[3, :3] = dmu_vec
    A5[4, :3] = dmu_vec - force_vec
    evals = np.linalg.eigvals(A5)
    assert np.max(np.abs(evals.imag)) < 1e-11
    return np.sort(evals.real)


def _reduced_2x2_finite_T(rho0, f_s, kw_T_inv, gamma_T, B_rho_T, T0, s0, c_rw, alpha_rho, alpha_w):
    """Exact 2x2 cell-adiabatic reduction along conserved cell entropy S_cell = s*d (ds = -s0*w)."""
    f_n = 1.0 - f_s
    v = np.array([rho0 * alpha_rho, s0 + alpha_w])
    H_T = np.array([[kw_T_inv, gamma_T], [gamma_T, B_rho_T]])
    H_eff = H_T + (T0 / c_rw) * np.outer(v, v)
    M_inv = np.array([[1.0, -1.0], [-1.0, 1.0 / f_n]])
    c2 = np.sort(np.linalg.eigvals(M_inv @ (H_eff / rho0)).real)
    cm, cp = float(np.sqrt(c2[0])), float(np.sqrt(c2[1]))

    kb_T_inv = kw_T_inv - gamma_T**2 / B_rho_T
    ck_T = float(np.sqrt(kb_T_inv / rho0))
    eta_T = float(-gamma_T / B_rho_T)
    beta_cell = float(rho0 * alpha_rho + eta_T * (s0 + alpha_w))
    theta_B = float((T0 * (s0 + alpha_w) ** 2) / (c_rw * B_rho_T))
    theta_k = float((T0 * beta_cell**2) / (c_rw * kb_T_inv))
    B_eff = float(B_rho_T * (1.0 + theta_B))
    ck_eff = float(ck_T * np.sqrt(1.0 + theta_k / (1.0 + theta_B)))
    eta_eff = float(eta_T - (T0 * beta_cell * (s0 + alpha_w)) / (c_rw * B_rho_T * (1.0 + theta_B)))
    return {
        "c_minus": cm,
        "c_plus": cp,
        "c_kappa_T": ck_T,
        "c_kappa_eff": ck_eff,
        "eta_T": eta_T,
        "eta_eff": eta_eff,
        "B_eff": B_eff,
        "theta_B": theta_B,
        "theta_k": theta_k,
        "beta_cell": beta_cell,
    }


def verify_finite_T_theorem(saved_1d):
    print("=" * 88)
    print("BLOCK 7: EXACT FINITE-T (T > 0) THREE-MODE HYDRODYNAMICS & 164Dy PHONON THERMAL BUDGET")
    print("=" * 88)
    rng = np.random.default_rng(2026)
    max_zero_mode = 0.0
    max_5x5_err = 0.0
    max_inv_eff_err = 0.0
    max_eta_bound_viol = -np.inf
    max_X_err_pos = 0.0
    max_X_err_neg = 0.0
    n_pos_branch = 0
    n_neg_branch = 0
    max_bnd_viol_lo = -np.inf
    max_bnd_viol_hi = -np.inf

    for _ in range(5000):
        rho0 = rng.uniform(0.5, 4.0)
        f_s = rng.uniform(0.02, 0.98)
        kw_T_inv = rng.uniform(2.0, 80.0)
        B_rho_T = rng.uniform(0.5, 40.0)
        gamma_T = rng.uniform(-0.9, 0.9) * np.sqrt(kw_T_inv * B_rho_T)
        T0 = rng.uniform(0.05, 2.0)
        s0 = rng.uniform(0.01, 2.0)
        c_rw = rng.uniform(0.5, 10.0)
        alpha_rho = rng.uniform(-1.5, 1.5)
        alpha_w = rng.uniform(-1.5, 1.5)

        ev5 = _full_5x5_finite_T(rho0, f_s, kw_T_inv, gamma_T, B_rho_T, T0, s0, c_rw, alpha_rho, alpha_w)
        red = _reduced_2x2_finite_T(rho0, f_s, kw_T_inv, gamma_T, B_rho_T, T0, s0, c_rw, alpha_rho, alpha_w)
        cm, cp = red["c_minus"], red["c_plus"]
        ck_T, ck_e = red["c_kappa_T"], red["c_kappa_eff"]
        eta_T, eta_e = red["eta_T"], red["eta_eff"]
        th_k = red["theta_k"]

        max_zero_mode = max(max_zero_mode, abs(ev5[2]))
        max_5x5_err = max(max_5x5_err, abs(ev5[3] - cm), abs(ev5[4] - cp), abs(ev5[1] + cm), abs(ev5[0] + cp))

        Lam_e = (cp**2 - ck_e**2) * (ck_e**2 - cm**2) / (cp**2 * cm**2)
        fs_rec = (1.0 + eta_e) ** 2 / ((1.0 + eta_e) ** 2 + Lam_e)
        max_inv_eff_err = max(max_inv_eff_err, abs(fs_rec - f_s))

        kb_T_inv = kw_T_inv - gamma_T**2 / B_rho_T
        eta_shift_bnd = 0.5 * np.sqrt(th_k * kb_T_inv / B_rho_T)
        max_eta_bound_viol = max(max_eta_bound_viol, abs(eta_e - eta_T) - eta_shift_bnd)

        # Verify exact non-perturbative X-identity on BOTH sign branches s = sgn((eta_eff - eta_T)/(1 + eta_eff))
        if abs(1.0 + eta_T) > 0.05 and abs(1.0 + eta_e) > 0.05:
            X = ck_e**2
            X_max = ck_T**2 * (1.0 + th_k)
            sgn = -np.sign(red["beta_cell"] * (s0 + alpha_w) * (1.0 + eta_e))
            lhs_sq = np.sqrt((1.0 - f_s) / f_s)
            t1 = np.sqrt(max(0.0, (cp**2 - X) * (X - cm**2)))
            t2 = np.sqrt(max(0.0, X * (X_max - X)))
            rhs_sq = abs(t1 - sgn * t2) / (abs(1.0 + eta_T) * cp * cm)
            rel_err = abs(lhs_sq - rhs_sq) / (1.0 + lhs_sq)
            if sgn > 0:
                n_pos_branch += 1
                max_X_err_pos = max(max_X_err_pos, rel_err)
            elif sgn < 0:
                n_neg_branch += 1
                max_X_err_neg = max(max_X_err_neg, rel_err)

            # Sharp non-perturbative bounds for arbitrary unknown theta_B >= 0 given theta_k <= 1.2 * th_k
            th_max = max(1.2 * th_k, 1e-8)
            X_hi_max = ck_T**2 * (1.0 + th_max)
            X_grid = np.linspace(max(cm**2, ck_T**2), min(cp**2, X_hi_max), 121)
            A_g = np.sqrt(np.maximum(0.0, (cp**2 - X_grid) * (X_grid - cm**2)))
            B_g = np.sqrt(np.maximum(0.0, X_grid * (X_hi_max - X_grid)))
            S_hi = np.max(A_g + B_g) / (abs(1.0 + eta_T) * cp * cm)
            S_lo = np.min(np.maximum(0.0, A_g - B_g)) / (abs(1.0 + eta_T) * cp * cm)
            fs_lo = 1.0 / (1.0 + S_hi**2)
            fs_hi = 1.0 / (1.0 + S_lo**2)
            max_bnd_viol_lo = max(max_bnd_viol_lo, fs_lo - f_s)
            max_bnd_viol_hi = max(max_bnd_viol_hi, f_s - fs_hi)

    assert max_zero_mode < 1e-12 and max_5x5_err < 1e-11 and max_inv_eff_err < 1e-7
    assert max_eta_bound_viol <= 1e-13 and n_pos_branch > 1500 and n_neg_branch > 1500
    assert max_X_err_pos < 1e-8 and max_X_err_neg < 1e-8
    assert max_bnd_viol_lo <= 1e-5 and max_bnd_viol_hi <= 1e-5

    # Exact Landau two-fluid superfluid limit (B_rho,T = gamma_T = alpha_w = 0)
    rho0, f_s, kT_inv, T0, s0, c_v, a_r = 2.1, 0.73, 18.5, 0.8, 1.1, 3.4, 0.45
    ev5_sf = _full_5x5_finite_T(rho0, f_s, kT_inv, 0.0, 0.0, T0, s0, c_v, a_r, 0.0)
    cm_sf, cp_sf = ev5_sf[3], ev5_sf[4]
    c_T_sq = kT_inv / rho0
    c_2_sq = (f_s / (1.0 - f_s)) * (T0 * s0**2) / (rho0 * c_v)
    c_s_sq = c_T_sq + (T0 / (rho0 * c_v)) * (rho0 * a_r - s0) ** 2
    err_landau_sum = abs((cp_sf**2 + cm_sf**2) - (c_s_sq + c_2_sq))
    err_landau_prod = abs((cp_sf**2 * cm_sf**2) - (c_T_sq * c_2_sq))
    assert err_landau_sum < 1e-12 and err_landau_prod < 1e-12

    # Exact zero-bias thermal cancellation at theta_kappa = 0 with HUGE theta_B = 10.0
    rho0, f_s, kw_inv, B_T, gam_T = 1.5, 0.42, 25.0, 2.0, 0.6
    eta_T0 = -gam_T / B_T
    T0, s0, c_rw, a_w = 1.0, 3.0, 0.45, 0.0
    a_r0 = -eta_T0 * (s0 + a_w) / rho0
    red0 = _reduced_2x2_finite_T(rho0, f_s, kw_inv, gam_T, B_T, T0, s0, c_rw, a_r0, a_w)
    Lam0 = (red0["c_plus"] ** 2 - red0["c_kappa_T"] ** 2) * (red0["c_kappa_T"] ** 2 - red0["c_minus"] ** 2) / (
        red0["c_plus"] ** 2 * red0["c_minus"] ** 2
    )
    fs_cancel = (1.0 + eta_T0) ** 2 / ((1.0 + eta_T0) ** 2 + Lam0)
    assert abs(fs_cancel - f_s) < 1e-13

    print(f"  5,000 random T > 0 supersolids:")
    print(f"    Max |zero-mode permeation c|:             {max_zero_mode:.3e}")
    print(f"    Max |5x5 - 2x2 cell-adiabatic| c_pm:      {max_5x5_err:.3e}")
    print(f"    Max |f_s(c_k,eff, eta_eff) - f_s(T)|:     {max_inv_eff_err:.3e}")
    print(f"    Exact X-identity (s=+1: {n_pos_branch} trials):  max rel err = {max_X_err_pos:.3e}")
    print(f"    Exact X-identity (s=-1: {n_neg_branch} trials):  max rel err = {max_X_err_neg:.3e}")
    print(f"    Non-perturbative finite-T bound viol:     lo={max_bnd_viol_lo:.3e}, hi={max_bnd_viol_hi:.3e}")
    print(f"    Landau two-fluid limit err (sum / prod):  {err_landau_sum:.3e} / {err_landau_prod:.3e}")
    print(f"    Exact theta_k=0 cancellation (theta_B={red0['theta_B']:.1f}): |f_s^iso - f_s| = {abs(fs_cancel - f_s):.3e}")

    # Microscopic 164Dy quasi-1D two-Goldstone phonon thermal budget (reusing Block 2 ground states)
    l_perp = 2.0e-6
    T_perp_nK = (C.hbar**2 / (M_DY_SI * l_perp**2) / C.k) * 1e9
    nbar = 10000.0
    print(f"\n  Microscopic 164Dy 1D two-Goldstone phonon thermal budget (T_perp = {T_perp_nK:.3f} nK):")
    for a_s in [85.0, 82.0]:
        rec = saved_1d[a_s]
        solver, d0, sol0, th = rec["solver"], rec["d0"], rec["sol"], rec["th"]
        k_s = 1e-3 * (2.0 * np.pi / d0)
        m0 = solver.solve_bdg(sol0, k_s)
        cm0, cp0 = m0[0]["c"], m0[1]["c"]
        T_bzm = (cm0 * np.pi / d0) * T_perp_nK
        T_bzp = (cp0 * np.pi / d0) * T_perp_nK

        dn_r, dd_r = 2e-3, 2e-3
        s_np = solver.solve_ground_state(nbar * (1 + dn_r), d0, psi_init=sol0["psi"])
        s_nm = solver.solve_ground_state(nbar * (1 - dn_r), d0, psi_init=sol0["psi"])
        s_dp = solver.solve_ground_state(nbar, d0 * (1 + dd_r), psi_init=sol0["psi"])
        s_dm = solver.solve_ground_state(nbar, d0 * (1 - dd_r), psi_init=sol0["psi"])
        m_np, m_nm = solver.solve_bdg(s_np, k_s), solver.solve_bdg(s_nm, k_s)
        m_dp, m_dm = solver.solve_bdg(s_dp, k_s), solver.solve_bdg(s_dm, k_s)
        G_mr = (np.log(m_np[0]["c"]) - np.log(m_nm[0]["c"])) / (2 * dn_r)
        G_pr = (np.log(m_np[1]["c"]) - np.log(m_nm[1]["c"])) / (2 * dn_r)
        G_mw = (np.log(m_dp[0]["c"]) - np.log(m_dm[0]["c"])) / (2 * dd_r)
        G_pw = (np.log(m_dp[1]["c"]) - np.log(m_dm[1]["c"])) / (2 * dd_r)

        print(f"    a_s={a_s:.1f} a_0 (f_s(0)={sol0['f_s_leggett']:.4f}, T_BZ-={T_bzm:.2f} nK, T_BZ+={T_bzp:.2f} nK; "
              f"Gamma=({G_mr:+.3f},{G_pr:+.3f},{G_mw:+.3f},{G_pw:+.3f})):")
        print(f"      {'T(nK)':>5} {'fn_th':>10} {'theta_B':>10} {'theta_k':>10} {'fs(T)':>8} {'bias_ex':>11} {'bias_1st':>11} {'bnd_hw':>10}")
        for T_nK in [0.5, 1.0, 2.0, 5.0]:
            Tt = T_nK / T_perp_nK
            fn_th = (np.pi * Tt**2 / (3.0 * nbar)) * (1.0 / cm0**3 + 1.0 / cp0**3)
            fs_T = sol0["f_s_leggett"] - fn_th
            s0_ph = (np.pi * Tt / 3.0) * (1.0 / cm0 + 1.0 / cp0)
            c_rw_ph = s0_ph
            ar_ph = -(np.pi * Tt / (3.0 * nbar)) * (G_mr / cm0 + G_pr / cp0)
            aw_ph = -(np.pi * Tt / 3.0) * (G_mw / cm0 + G_pw / cp0)
            red = _reduced_2x2_finite_T(
                nbar, fs_T, th["kappa_w_inv"], th["gamma"], th["B_rho"], Tt, s0_ph, c_rw_ph, ar_ph, aw_ph
            )
            cp, cm, ck_T, eta_T = red["c_plus"], red["c_minus"], red["c_kappa_T"], red["eta_T"]
            Lam_T = (cp**2 - ck_T**2) * (ck_T**2 - cm**2) / (cp**2 * cm**2)
            fs_iso = (1.0 + eta_T) ** 2 / ((1.0 + eta_T) ** 2 + Lam_T)
            bias_ex = fs_iso - fs_T
            t_ck = (ck_T**2 * (cp**2 + cm**2 - 2 * ck_T**2) / ((cp**2 - ck_T**2) * (ck_T**2 - cm**2))) * (
                red["theta_k"] / (1.0 + red["theta_B"])
            )
            t_eta = (2.0 / (1.0 + eta_T)) * (Tt * red["beta_cell"] * (s0_ph + aw_ph)) / (
                c_rw_ph * th["B_rho"] * (1.0 + red["theta_B"])
            )
            bias_1st = fs_T * (1.0 - fs_T) * (t_ck + t_eta)
            assert abs(bias_ex - bias_1st) / abs(bias_ex) < 2e-3
            X_hi_max = ck_T**2 * (1.0 + red["theta_k"])
            Xg = np.linspace(max(cm**2, ck_T**2), min(cp**2, X_hi_max), 81)
            Ag = np.sqrt(np.maximum(0.0, (cp**2 - Xg) * (Xg - cm**2)))
            Bg = np.sqrt(np.maximum(0.0, Xg * (X_hi_max - Xg)))
            S_hi = np.max(Ag + Bg) / (abs(1.0 + eta_T) * cp * cm)
            S_lo = np.min(np.maximum(0.0, Ag - Bg)) / (abs(1.0 + eta_T) * cp * cm)
            hw = 0.5 * (1.0 / (1.0 + S_lo**2) - 1.0 / (1.0 + S_hi**2))
            print(f"      {T_nK:5.1f} {fn_th:10.3e} {red['theta_B']:10.3e} {red['theta_k']:10.3e} {fs_T:8.5f} "
                  f"{bias_ex:+11.3e} {bias_1st:+11.3e} {hw:10.3e}")
    print("  [PASS] Block 7 passed.\n")


# =============================================================================
# Part 5 (Block 8): Finite Annular Ring 164Dy — 3-Way Comparison (Sound vs NCRI vs Josephson)
# =============================================================================
def _ring_bdg_and_ck(solver, sol, k_bloch):
    N, d, nbar, psi0 = solver.N, sol["d"], sol["nbar"], sol["psi"]
    dx = d / N
    G = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)
    q_m = G + k_bloch
    F = np.exp(-1j * np.outer(G, np.arange(N) * dx)) / np.sqrt(N)
    Fh = F.conj().T
    L0 = (Fh * (0.5 * q_m**2)) @ F + np.diag(sol["V_H"] + solver.gamma_qf * (psi0**3) - sol["mu"])
    L0 = 0.5 * (L0 + L0.conj().T)
    W = (Fh * solver.U_eff_k(q_m)) @ F
    M = L0 + 2.0 * (psi0[:, None] * W * psi0[None, :]) + np.diag(3.0 * solver.gamma_qf * (psi0**3))
    M = 0.5 * (M + M.conj().T)
    U_c = cholesky(L0, lower=False)
    H_s = 0.5 * (U_c @ M @ U_c.conj().T + (U_c @ M @ U_c.conj().T).conj().T)
    ev, _ = eigh(H_s)
    cm, cp = float(np.sqrt(max(ev[0], 0.0)) / k_bloch), float(np.sqrt(max(ev[1], 0.0)) / k_bloch)
    dpsi_k = solve(M, psi0.astype(np.complex128))
    chi_k = float(2.0 * np.mean(psi0 * dpsi_k).real)
    return cm, cp, float(np.sqrt(nbar / chi_k))


def _solve_rotating_ring_ncri(solver, psi_cell, d0, N_d, v_rot=1e-5):
    N = len(psi_cell)
    dx = d0 / N
    x = np.arange(N) * dx
    G = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)
    F = np.exp(-1j * np.outer(G, x)) / np.sqrt(N)
    Fh = F.conj().T
    T0 = ((Fh * (0.5 * G**2)) @ F).real
    D_x = (((Fh * G) @ F) * 1j).real
    W0 = ((Fh * solver.U_eff_k(G)) @ F).real

    u = psi_cell.copy()
    w = np.zeros(N)
    N_cell_atoms = float(np.sum(psi_cell**2) * dx)
    dpsi0 = D_x @ psi_cell
    V_H = W0 @ (u**2)
    mu = float(np.dot(u, T0 @ u + (V_H + solver.gamma_qf * (np.abs(u) ** 3)) * u) / np.dot(u, u))

    for _ in range(10):
        n = u**2 + w**2
        r = np.sqrt(n)
        V_tot = W0 @ n + solver.gamma_qf * (r**3) - mu
        ru = T0 @ u + V_tot * u - v_rot * (D_x @ w)
        rw = T0 @ w + V_tot * w + v_rot * (D_x @ u)
        if np.hypot(np.linalg.norm(ru), np.linalg.norm(rw)) / np.hypot(np.linalg.norm(u), np.linalg.norm(w)) < 1e-13:
            break
        J = np.zeros((2 * N + 3, 2 * N + 3))
        Ld = T0 + np.diag(V_tot)
        J[:N, :N] = Ld + 2.0 * (u[:, None] * W0 * u[None, :]) + np.diag(3.0 * solver.gamma_qf * r * u * u)
        J[:N, N:2*N] = 2.0 * (u[:, None] * W0 * w[None, :]) + np.diag(3.0 * solver.gamma_qf * r * u * w) - v_rot * D_x
        J[N:2*N, :N] = 2.0 * (w[:, None] * W0 * u[None, :]) + np.diag(3.0 * solver.gamma_qf * r * w * u) + v_rot * D_x
        J[N:2*N, N:2*N] = Ld + 2.0 * (w[:, None] * W0 * w[None, :]) + np.diag(3.0 * solver.gamma_qf * r * w * w)
        J[:N, 2*N], J[N:2*N, 2*N] = -u, -w
        J[2*N, :N], J[2*N, N:2*N] = 2.0 * dx * u, 2.0 * dx * w
        J[N:2*N, 2*N+1] = J[2*N+1, N:2*N] = psi_cell
        J[:N, 2*N+2] = J[2*N+2, :N] = dpsi0
        rhs = np.concatenate([-ru, -rw, [-(np.sum(n) * dx - N_cell_atoms), -np.dot(psi_cell, w), -np.dot(dpsi0, u)]])
        step = solve(J, rhs)
        u += step[:N]
        w += step[N:2*N]
        mu += step[2*N]

    psi_ring = np.tile(u + 1j * w, N_d)
    M = N_d * N
    k_ring = 2.0 * np.pi * np.fft.fftfreq(M, d=dx)
    n_ring = np.abs(psi_ring) ** 2
    V_H_ring = np.fft.ifft(solver.U_eff_k(k_ring) * np.fft.fft(n_ring)).real
    psi_k = np.fft.fft(psi_ring)
    H_rot_psi = np.fft.ifft((0.5 * k_ring**2 - v_rot * k_ring) * psi_k) + (
        V_H_ring + solver.gamma_qf * (n_ring ** 1.5) - mu
    ) * psi_ring
    res_full = float(np.linalg.norm(H_rot_psi) / np.linalg.norm(psi_ring))
    N_tot = float(np.sum(n_ring) * dx)
    P_lab = float(np.real(np.sum(k_ring * (np.abs(psi_k) ** 2)) * dx / M))
    return float(1.0 - P_lab / (N_tot * v_rot)), res_full


def _compute_ring_josephson(solver, psi_cell, d0, N_d, run_realtime=True):
    N_cell = len(psi_cell)
    M2 = 2 * N_cell
    dx = d0 / N_cell
    x2 = np.arange(M2) * dx
    k2 = 2.0 * np.pi * np.fft.fftfreq(M2, d=dx)
    psi2 = np.tile(psi_cell, 2)
    nbar = float(np.mean(psi_cell**2))
    q0 = 2.0 * np.pi / d0

    F2 = np.exp(-1j * np.outer(k2, x2)) / np.sqrt(M2)
    Fh2 = F2.conj().T
    T2 = ((Fh2 * (0.5 * k2**2)) @ F2).real
    W2 = ((Fh2 * solver.U_eff_k(k2)) @ F2).real
    V_H2 = W2 @ (psi2**2)
    mu = float(np.dot(psi2, T2 @ psi2 + (V_H2 + solver.gamma_qf * (np.abs(psi2) ** 3)) * psi2) / np.dot(psi2, psi2))
    L0_2 = T2 + np.diag(V_H2 + solver.gamma_qf * (np.abs(psi2) ** 3) - mu)
    M0_2 = L0_2 + 2.0 * (psi2[:, None] * W2 * psi2[None, :]) + np.diag(3.0 * solver.gamma_qf * (np.abs(psi2) ** 3))

    P_stag = np.vstack([np.eye(N_cell), -np.eye(N_cell)]) / np.sqrt(2.0)
    L0_s = 0.5 * (P_stag.T @ L0_2 @ P_stag + (P_stag.T @ L0_2 @ P_stag).T)
    M0_s = 0.5 * (P_stag.T @ M0_2 @ P_stag + (P_stag.T @ M0_2 @ P_stag).T)
    U_c = cholesky(L0_s, lower=False)
    H_s = 0.5 * (U_c @ M0_s @ U_c.T + (U_c @ M0_s @ U_c.T).T)
    ev_s, vec_s = eigh(H_s)
    w_s = np.sqrt(np.maximum(ev_s, 0.0))

    x_peak = int(np.argmax(psi_cell)) * dx
    dist0 = np.abs(((x2 - x_peak + d0) % (2.0 * d0)) - d0)
    s2 = np.where(dist0 < 0.5 * d0, 1.0, -1.0)
    s2[np.isclose(dist0, 0.5 * d0, atol=1e-12)] = 0.0
    x_rel0 = ((x2 - x_peak + d0) % (2.0 * d0)) - d0

    omega_J_bdg = None
    for m_idx in range(min(8, len(w_s))):
        dpsi_m = P_stag @ (U_c.T @ vec_s[:, m_idx])
        dn_m = 2.0 * psi2 * dpsi_m
        dN_m = abs(0.5 * float(np.sum(s2 * dn_m) * dx))
        du_m = abs(float(np.sum(np.where(s2 > 0, x_rel0, 0.0) * dn_m) * dx))
        if dN_m > 1e-6 * (dN_m + du_m):
            omega_J_bdg = float(w_s[m_idx])
            break

    # Exact static staggered droplet charging energy E_C^stag
    dpsi_2_step = P_stag @ (-solve(M0_s, P_stag.T @ (s2 * psi2)))
    dN_per_eps = 0.5 * float(np.sum(s2 * (2.0 * psi2 * dpsi_2_step)) * dx)
    E_C_stag = float(-1.0 / dN_per_eps)

    # Smooth optical superlattice V_opt = eps * cos(q_0*(x-x_peak)/2) release
    cos2 = np.cos(0.5 * q0 * (x2 - x_peak))
    dpsi_2_cos = P_stag @ (-solve(M0_s, P_stag.T @ (cos2 * psi2)))
    dN_per_eps_cos = 0.5 * float(np.sum(s2 * (2.0 * psi2 * dpsi_2_cos)) * dx)

    omega_J_rt, rt_r2 = np.nan, np.nan
    if run_realtime:
        N_rt = 20
        N_d_sim = N_d if omega_J_bdg > 2.5 else 2
        M = N_d_sim * N_rt
        dx_rt = d0 / N_rt

        def _resample(arr, n_old, n_new):
            fo = np.fft.rfft(arr)
            fn = np.zeros(n_new // 2 + 1, dtype=np.complex128)
            nc = min(len(fo), len(fn))
            fn[:nc] = fo[:nc] * (n_new / n_old)
            return np.fft.irfft(fn, n=n_new)

        psi0_ring = np.tile(_resample(psi_cell, N_cell, N_rt), N_d_sim)
        dpsi_ring = np.tile(_resample(dpsi_2_cos, M2, 2 * N_rt), N_d_sim // 2)
        x2_rt = np.arange(2 * N_rt) * dx_rt
        d0_rt = np.abs(((x2_rt - x_peak + d0) % (2.0 * d0)) - d0)
        s2_rt = np.where(d0_rt < 0.5 * d0, 1.0, -1.0)
        s2_rt[np.isclose(d0_rt, 0.5 * d0, atol=1e-12)] = 0.0
        s_ring = np.tile(s2_rt, N_d_sim // 2)

        k_ring = 2.0 * np.pi * np.fft.fftfreq(M, d=dx_rt)
        U_ring = solver.U_eff_k(k_ring)
        eps_init = 1e-3 * (nbar * d0) / abs(dN_per_eps_cos)
        psi_t = (psi0_ring + eps_init * dpsi_ring).astype(np.complex128)
        psi_t *= np.sqrt(np.sum(psi0_ring**2) / np.sum(np.abs(psi_t) ** 2))

        T_per = 2.0 * np.pi / omega_J_bdg
        T_tot = 2.5 * T_per
        T_max = 0.5 * float(np.max(k_ring**2))
        dt_max = min(T_per / 120.0, 1.5 / max(T_max, abs(mu), 1.0))
        n_steps = int(np.ceil(T_tot / dt_max))
        dt = T_tot / n_steps
        sample_every = max(1, n_steps // 250)

        exp_Th = np.exp(-0.5j * (0.5 * k_ring**2) * dt)
        ts, dNs = [], []
        N0_tot = float(np.sum(np.abs(psi_t) ** 2) * dx_rt)
        for st in range(n_steps + 1):
            if st % sample_every == 0:
                nt = np.abs(psi_t) ** 2
                ts.append(st * dt)
                dNs.append(float(np.sum(s_ring * nt) * dx_rt) / N_d_sim)
            if st == n_steps:
                break
            psi_t = np.fft.ifft(np.fft.fft(psi_t) * exp_Th)
            nt = np.abs(psi_t) ** 2
            Vt = np.fft.ifft(U_ring * np.fft.fft(nt)).real + solver.gamma_qf * (nt ** 1.5)
            psi_t *= np.exp(-1j * Vt * dt)
            psi_t = np.fft.ifft(np.fft.fft(psi_t) * exp_Th)
        assert abs(float(np.sum(np.abs(psi_t) ** 2) * dx_rt) - N0_tot) / N0_tot < 1e-9

        ts, dNs = np.array(ts), np.array(dNs)
        freqs = np.fft.rfftfreq(len(ts), d=ts[1] - ts[0])
        spec = np.abs(np.fft.rfft(dNs - np.mean(dNs)))
        w_g = 2.0 * np.pi * freqs[np.argmax(spec[1:len(spec)//2]) + 1]
        popt, _ = curve_fit(lambda t, A, w, ph, C0: A * np.cos(w * t + ph) + C0, ts, dNs, p0=[dNs[0], w_g, 0.0, 0.0], maxfev=5000)
        omega_J_rt = abs(float(popt[1]))
        rt_r2 = 1.0 - float(np.var(dNs - (popt[0] * np.cos(popt[1] * ts + popt[2]) + popt[3])) / np.var(dNs))
        assert abs(omega_J_rt / omega_J_bdg - 1.0) < 2e-3 and rt_r2 > 0.998

    return {
        "omega_J_bdg": omega_J_bdg,
        "omega_J_rt": float(omega_J_rt),
        "rt_r2": float(rt_r2),
        "E_C_stag": E_C_stag,
        "f_s_jos_stag": float(d0 * omega_J_bdg**2 / (4.0 * nbar * E_C_stag)),
        "f_s_jos_rt": float(d0 * omega_J_rt**2 / (4.0 * nbar * E_C_stag)) if run_realtime else np.nan,
    }


def verify_annular_ring_comparison(saved_1d):
    print("=" * 88)
    print("BLOCK 8: FINITE ANNULAR RING 164Dy — 3-WAY COMPARISON (SOUND vs NCRI vs JOSEPHSON)")
    print("=" * 88)
    nbar = 10000.0
    print(f"  {'a_s':>5} {'N_d':>3} {'f_s^NCRI':>9} {'f_s^snd(k1)':>11} {'f_s^naive':>10} "
          f"{'f_s^Jos(RT)':>11} {'f_s^Jos(blk)':>12} {'wJ_RT/BdG':>10} {'R^2':>7} {'EC_st/bk':>8}")
    for a_s in [87.0, 86.0, 85.0, 84.0, 82.0, 80.0, 78.0]:
        rec = saved_1d[a_s]
        solver, d0, sol, th = rec["solver"], rec["d0"], rec["sol"], rec["th"]
        eta = th["eta"]
        q0 = 2.0 * np.pi / d0
        E_C_bulk = th["c_kappa"] ** 2 / (nbar * d0)
        Nd_vals = [6, 8, 10] if a_s in (85.0, 82.0) else [8]
        for N_d in Nd_vals:
            cm1, cp1, ck1 = _ring_bdg_and_ck(solver, sol, q0 / N_d)
            if cm1 < ck1 < cp1:
                Lam1 = (cp1**2 - ck1**2) * (ck1**2 - cm1**2) / (cp1**2 * cm1**2)
                fs_snd = (1.0 + eta) ** 2 / ((1.0 + eta) ** 2 + Lam1)
                fs_naive = 1.0 / (1.0 + Lam1)
            else:
                fs_snd, fs_naive = np.nan, np.nan

            fs_ncri, res_ncri = _solve_rotating_ring_ncri(solver, sol["psi"], d0, N_d, v_rot=1e-5)
            assert res_ncri < 1e-9 and abs(fs_ncri - sol["f_s_leggett"]) < 1e-5

            jos = _compute_ring_josephson(solver, sol["psi"], d0, N_d, run_realtime=(N_d == 8))
            fs_jos_blk = d0 * (jos["omega_J_bdg"] ** 2) / (4.0 * nbar * E_C_bulk)
            fs_jos_show = jos["f_s_jos_rt"] if N_d == 8 else jos["f_s_jos_stag"]
            w_rat = jos["omega_J_rt"] / jos["omega_J_bdg"] if N_d == 8 else np.nan
            if a_s <= 86.0:
                assert abs(fs_snd - fs_ncri) / fs_ncri < 0.025
            if a_s <= 80.0 and N_d == 8:
                assert abs(fs_jos_show - fs_ncri) / fs_ncri < 0.015
            print(f"  {a_s:5.1f} {N_d:3d} {fs_ncri:9.5f} {fs_snd:11.5f} {fs_naive:10.5f} "
                  f"{fs_jos_show:11.5f} {fs_jos_blk:12.5f} {w_rat:10.6f} {jos['rt_r2']:7.5f} {jos['E_C_stag']/E_C_bulk:8.4f}")
    print("  [PASS] Block 8 passed.\n")


# =============================================================================
# Part 6 (Block 9): Finite Harmonically Trapped 164Dy — In-Situ LDA eta & BdG
# =============================================================================
class TrappedDipolar1DTube:
    def __init__(self, base_solver, omega_x, L_box, N_grid):
        self.base = base_solver
        self.omega_x = omega_x
        self.L = L_box
        self.N = N_grid
        self.dx = L_box / N_grid
        self.x = (np.arange(N_grid) - 0.5 * (N_grid - 1)) * self.dx
        self.V_trap = 0.5 * (omega_x**2) * (self.x**2)
        self.gamma_qf = base_solver.gamma_qf
        self.k_N = 2.0 * np.pi * np.fft.fftfreq(N_grid, d=self.dx)
        idx = np.arange(N_grid)
        F = np.exp(-1j * np.outer(self.k_N, idx * self.dx)) / np.sqrt(N_grid)
        self.T_mat = 0.5 * (((F.conj().T * (0.5 * self.k_N**2)) @ F).real + ((F.conj().T * (0.5 * self.k_N**2)) @ F).real.T)
        self.U_N_k = base_solver.U_eff_k(self.k_N)
        W = ((F.conj().T * self.U_N_k) @ F).real
        self.W_mat = 0.5 * (W + W.T)

        Nh = N_grid // 2
        E_even = np.zeros((N_grid, Nh))
        E_odd = np.zeros((N_grid, Nh))
        inv_s2 = 1.0 / np.sqrt(2.0)
        for j in range(Nh):
            E_even[j, j] = E_even[N_grid - 1 - j, j] = inv_s2
            E_odd[j, j] = inv_s2
            E_odd[N_grid - 1 - j, j] = -inv_s2
        self.E_even, self.E_odd = E_even, E_odd

    def solve_ground_state(self, mu_target, d0_guess, nbar0_guess, parity_center="peak", psi_init=None, n_itp=2000):
        if psi_init is not None:
            psi = psi_init.copy()
        else:
            R_tf = np.sqrt(2.0 * mu_target) / self.omega_x
            env = np.maximum(1.0 - (self.x / (1.05 * R_tf)) ** 2, 0.0)
            ph = 0.0 if parity_center == "peak" else np.pi
            n_init = nbar0_guess * env * np.maximum(1.0 + 0.65 * np.cos(2.0 * np.pi * self.x / d0_guess + ph), 0.05) + 1e-10
            psi = np.sqrt(n_init)
        psi = 0.5 * (psi + psi[::-1])

        dt = 0.0005
        exp_Th = np.exp(-0.5 * (0.5 * self.k_N**2) * dt)
        for _ in range(n_itp):
            psi = np.fft.ifft(np.fft.fft(psi) * exp_Th).real
            n = psi**2
            V_tot = self.V_trap + np.fft.ifft(self.U_N_k * np.fft.fft(n)).real + self.gamma_qf * (n ** 1.5) - mu_target
            psi = psi * np.exp(-np.clip(V_tot * dt, -0.20, 0.20))
            psi = np.fft.ifft(np.fft.fft(psi) * exp_Th).real
            psi = 0.5 * (psi + psi[::-1])

        c = self.E_even.T @ psi
        for _ in range(35):
            psi = self.E_even @ c
            n = psi**2
            V_H = self.W_mat @ n
            V_tot = self.V_trap + V_H + self.gamma_qf * (np.abs(psi) ** 3) - mu_target
            r_full = self.T_mat @ psi + V_tot * psi
            resid = float(np.linalg.norm(r_full) / np.linalg.norm(psi))
            if resid < 1e-12:
                break
            L0_f = self.T_mat + np.diag(V_tot)
            M0_f = L0_f + 2.0 * (psi[:, None] * self.W_mat * psi[None, :]) + np.diag(3.0 * self.gamma_qf * (np.abs(psi) ** 3))
            dc = solve(self.E_even.T @ M0_f @ self.E_even, -(self.E_even.T @ r_full))
            alpha = 1.0
            for _ in range(12):
                c_try = c + alpha * dc
                psi_t = self.E_even @ c_try
                nt = psi_t**2
                Vt = self.V_trap + self.W_mat @ nt + self.gamma_qf * (np.abs(psi_t) ** 3) - mu_target
                if float(np.linalg.norm(self.T_mat @ psi_t + Vt * psi_t) / np.linalg.norm(psi_t)) < resid or alpha < 1e-4:
                    c = c_try
                    break
                alpha *= 0.5

        psi = self.E_even @ c
        if psi[self.N // 2] < 0:
            psi = -psi
        n = psi**2
        V_H = self.W_mat @ n
        V_tot = self.V_trap + V_H + self.gamma_qf * (np.abs(psi) ** 3) - mu_target
        resid = float(np.linalg.norm(self.T_mat @ psi + V_tot * psi) / np.linalg.norm(psi))
        N_tot = float(np.sum(n) * self.dx)
        E_tot = (
            0.5 * float(np.dot(psi, self.T_mat @ psi) * self.dx)
            + float(np.sum(self.V_trap * n) * self.dx)
            + 0.5 * float(np.sum(n * V_H) * self.dx)
            + 0.4 * self.gamma_qf * float(np.sum(np.abs(psi) ** 5) * self.dx)
        )
        return {
            "psi": psi,
            "n": n,
            "V_H": V_H,
            "mu": mu_target,
            "N_tot": N_tot,
            "Omega": E_tot - mu_target * N_tot,
            "resid": resid,
            "edge_ratio": float(max(abs(psi[0]), abs(psi[-1])) / np.max(psi)),
        }

    def extract_insitu_lda(self, sol):
        x, n = self.x, sol["n"]
        cs = CubicSpline(x, n)
        n_max = float(np.max(n))
        roots = cs.derivative().roots()
        peaks = []
        for i in range(2, self.N - 2):
            if n[i] > n[i - 1] and n[i] >= n[i + 1] and n[i] > 0.08 * n_max:
                loc = roots[(roots >= x[i - 1]) & (roots <= x[i + 1])]
                for r in loc:
                    if cs.derivative(2)(r) < 0:
                        peaks.append(float(r))
                        break
        peaks = np.array(sorted(peaks))
        d_pairs, nbar_pairs, x_mids, c_pairs = [], [], [], []
        for p in range(len(peaks) - 1):
            xa, xb = peaks[p], peaks[p + 1]
            dp = xb - xa
            nb = float(cs.integrate(xa, xb)) / dp
            xs = np.linspace(xa, xb, 41)
            n_pk = 0.5 * (cs(xa) + cs(xb))
            n_mn = float(np.min(cs(xs)))
            d_pairs.append(dp)
            nbar_pairs.append(nb)
            x_mids.append(0.5 * (xa + xb))
            c_pairs.append((n_pk - n_mn) / (n_pk + n_mn))
        d_pairs, nbar_pairs, x_mids, c_pairs = map(np.array, (d_pairs, nbar_pairs, x_mids, c_pairs))
        nbar_c = float(np.max(nbar_pairs))
        R_cl = float(np.max(np.abs(peaks)))
        mask = (np.abs(x_mids) <= 0.75 * R_cl) & (c_pairs > 0.25) & (nbar_pairs > 0.45 * nbar_c)
        ln_n = np.log(nbar_pairs[mask] / nbar_c)
        ln_d = np.log(d_pairs[mask])
        eta_lin = float(np.polyfit(ln_n, ln_d, 1)[0])
        eta_quad = float(np.polyfit(ln_n, ln_d, 2)[1]) if len(np.unique(np.round(ln_n, 6))) >= 3 else eta_lin
        return {
            "n_droplets": len(peaks),
            "peaks": peaks,
            "x_mids": x_mids,
            "d_pairs": d_pairs,
            "nbar_pairs": nbar_pairs,
            "nbar_center": nbar_c,
            "eta_lda_lin": eta_lin,
            "eta_lda_quad": eta_quad,
        }

    def solve_trapped_bdg(self, sol):
        psi, n, V_H, mu = sol["psi"], sol["n"], sol["V_H"], sol["mu"]
        dx, x, N_tot = self.dx, self.x, sol["N_tot"]
        I_tot = float(np.sum((x**2) * n) * dx)
        L0 = self.T_mat + np.diag(self.V_trap + V_H + self.gamma_qf * (np.abs(psi) ** 3) - mu)
        L0 = 0.5 * (L0 + L0.T)
        M0 = L0 + 2.0 * (psi[:, None] * self.W_mat * psi[None, :]) + np.diag(3.0 * self.gamma_qf * (np.abs(psi) ** 3))
        M0 = 0.5 * (M0 + M0.T)

        # Odd parity: Kohn dipole + out-of-phase Goldstone dipole
        L0_o = 0.5 * (self.E_odd.T @ L0 @ self.E_odd + (self.E_odd.T @ L0 @ self.E_odd).T)
        M0_o = 0.5 * (self.E_odd.T @ M0 @ self.E_odd + (self.E_odd.T @ M0 @ self.E_odd).T)
        U_o = cholesky(L0_o, lower=False)
        ev_o, vec_o = eigh(0.5 * (U_o @ M0_o @ U_o.T + (U_o @ M0_o @ U_o.T).T))
        w_odd = np.sqrt(np.maximum(ev_o, 0.0))
        x_psi_o = self.E_odd.T @ (x * psi)
        Z_D = np.array([
            w_odd[m] * (float(np.dot(x_psi_o, (U_o.T @ vec_o[:, m]) / np.sqrt(w_odd[m] * dx)) * dx) ** 2) / (0.5 * N_tot)
            for m in range(len(w_odd))
        ])
        idx_k = int(np.argmax(Z_D))
        non_k = [i for i in range(len(w_odd)) if i != idx_k]

        # Even parity: deflate exact phase zero-mode psi_0 -> compressional Goldstone breathing modes
        L0_e = 0.5 * (self.E_even.T @ L0 @ self.E_even + (self.E_even.T @ L0 @ self.E_even).T)
        M0_e = 0.5 * (self.E_even.T @ M0 @ self.E_even + (self.E_even.T @ M0 @ self.E_even).T)
        psi_e = self.E_even.T @ psi
        Q_full, _ = qr((psi_e / np.linalg.norm(psi_e))[:, None], mode="full")
        Q_perp = Q_full[:, 1:]
        L0_ep = 0.5 * (Q_perp.T @ L0_e @ Q_perp + (Q_perp.T @ L0_e @ Q_perp).T)
        M0_ep = 0.5 * (Q_perp.T @ M0_e @ Q_perp + (Q_perp.T @ M0_e @ Q_perp).T)
        U_e = cholesky(L0_ep, lower=False)
        ev_e, vec_e = eigh(0.5 * (U_e @ M0_ep @ U_e.T + (U_e @ M0_ep @ U_e.T).T))
        w_even = np.sqrt(np.maximum(ev_e, 0.0))

        q_psi_ep = Q_perp.T @ (self.E_even.T @ ((x**2) * psi))
        m1_Q = 2.0 * I_tot
        Z_Q = np.zeros(len(w_even))
        mm1_terms = np.zeros(len(w_even))
        n_prime = np.fft.ifft(1j * self.k_N * np.fft.fft(n)).real
        R_low = []
        for m in range(len(w_even)):
            da_ep = (U_e.T @ vec_e[:, m]) / np.sqrt(w_even[m] * dx)
            me = float(np.dot(q_psi_ep, da_ep) * dx)
            Z_Q[m] = w_even[m] * (me**2) / m1_Q
            mm1_terms[m] = (me**2) / w_even[m]
            if m < 4:
                dn_m = 2.0 * psi * (self.E_even @ (Q_perp @ da_ep))
                a_rho = float(np.sum((x**2) * dn_m) * dx) / (2.0 * I_tot)
                xnp = x * n_prime
                a_L = -float(np.sum(xnp * dn_m) / np.sum(xnp**2))
                R_low.append(-a_L / a_rho if abs(a_rho) > 1e-12 else np.nan)

        mm1_dir = float(dx * np.dot(q_psi_ep, solve(M0_ep, q_psi_ep)))
        return {
            "I_tot": I_tot,
            "fsum_D": float(np.sum(Z_D)),
            "w_kohn": float(w_odd[idx_k]),
            "Z_kohn": float(Z_D[idx_k]),
            "w_D_minus": float(w_odd[non_k[0]]),
            "Z_D_minus": float(Z_D[non_k[0]]),
            "fsum_Q": float(np.sum(Z_Q)),
            "m_minus1_err": abs(float(np.sum(mm1_terms)) - mm1_dir) / mm1_dir,
            "omega_Q": float(np.sqrt(m1_Q / mm1_dir)),
            "w_even_low": w_even[:4],
            "Z_Q_low": Z_Q[:4],
            "Z_Qm1_low": mm1_terms[:4] / mm1_dir,
            "R_trap_low": R_low,
        }


def _build_bulk_eos_interp(a_s_a0, n_knots):
    """Precompute bulk 1D supersolid EOS & thermodynamic moduli on density knots for fast LDA integration."""
    solver = Dipolar1DTube(a_s_a0, l_perp_um=2.0, N_grid=48)
    knots = sorted(n_knots, reverse=True)
    psi_p, d_p = None, 1.32
    vals = []
    for nb in knots:
        br = (max(0.95, d_p * 0.88), d_p * 1.15)
        d_eq, sol_l = solver.find_equilibrium_d(nb, br, psi_init=psi_p)
        if sol_l["contrast"] > 1e-3:
            psi_p, d_p = sol_l["psi"], d_eq
            th_l = solver.compute_thermodynamics(nb, d_eq, sol_l, check_direct_eta=False)
            vals.append((nb, sol_l["f_s_leggett"], th_l["kappa_w_inv"], th_l["gamma"], th_l["B_rho"], th_l["kappa_bulk_inv"]))
        else:
            s_p = solver.solve_ground_state(nb * 1.001, d_p)
            s_m = solver.solve_ground_state(nb * 0.999, d_p)
            kb = nb**2 * (s_p["mu"] - s_m["mu"]) / (0.002 * nb)
            vals.append((nb, 1.0, kb, 0.0, 0.0, kb))
    vals.sort(key=lambda t: t[0])
    ns = np.array([v[0] for v in vals])
    return {
        "fs": PchipInterpolator(ns, [v[1] for v in vals]),
        "kw": PchipInterpolator(ns, [v[2] for v in vals]),
        "gam": PchipInterpolator(ns, [v[3] for v in vals]),
        "B": PchipInterpolator(ns, [v[4] for v in vals]),
        "kb": PchipInterpolator(ns, [v[5] for v in vals]),
    }


def verify_trapped_supersolid(saved_1d):
    print("=" * 88)
    print("BLOCK 9: FINITE HARMONICALLY TRAPPED 164Dy — IN-SITU LDA eta & TRAPPED GOLDSTONE BdG")
    print("=" * 88)
    nbar_ref = 10000.0
    eos_cache = {
        85.0: _build_bulk_eos_interp(85.0, [4400, 5000, 5800, 6600, 7600, 8800, 9800, 10800]),
        84.0: _build_bulk_eos_interp(84.0, [4400, 5200, 6200, 7400, 8600, 9600, 10800]),
    }

    configs = [
        (85.0, 11, 512, "both"),
        (85.0, 15, 640, "peak"),
        (85.0, 21, 768, "neck"),
        (84.0, 15, 640, "warm85"),
    ]
    saved_85_15 = None
    eta_errs_85 = []

    for a_s, n_tgt, N_grid, mode in configs:
        rec = saved_1d[a_s]
        bulk_fast = Dipolar1DTube(a_s, l_perp_um=2.0, N_grid=48)
        d0_b, mu_b = rec["d0"], rec["sol"]["mu"]
        R_tgt = 0.52 * n_tgt * d0_b
        omega_x = float(np.sqrt(2.0 * mu_b) / R_tgt)
        L_box = 2.0 * (2.0 * R_tgt)

        if mode == "warm85":
            omega_x, L_box, psi_w, tag_w = saved_85_15
            trapped = TrappedDipolar1DTube(bulk_fast, omega_x, L_box, N_grid)
            sol = trapped.solve_ground_state(mu_b, d0_b, nbar_ref, parity_center=tag_w, psi_init=psi_w, n_itp=4000)
            tag = tag_w
        elif mode == "both":
            trapped = TrappedDipolar1DTube(bulk_fast, omega_x, L_box, N_grid)
            sp = trapped.solve_ground_state(mu_b, d0_b, nbar_ref, parity_center="peak", n_itp=2000)
            sn = trapped.solve_ground_state(mu_b, d0_b, nbar_ref, parity_center="neck", n_itp=2000)
            cands = [(sp, "peak"), (sn, "neck")]
            conv = [c for c in cands if c[0]["resid"] < 1e-8]
            sol, tag = min(conv if conv else cands, key=lambda c: c[0]["Omega"])
        else:
            trapped = TrappedDipolar1DTube(bulk_fast, omega_x, L_box, N_grid)
            sol = trapped.solve_ground_state(mu_b, d0_b, nbar_ref, parity_center=mode, n_itp=2000)
            tag = mode
            if a_s == 85.0 and n_tgt == 15:
                saved_85_15 = (omega_x, L_box, sol["psi"], tag)

        assert sol["resid"] < 1e-9 and sol["edge_ratio"] < 1e-12
        lda = trapped.extract_insitu_lda(sol)
        d0_c, sol_c = bulk_fast.find_equilibrium_d(lda["nbar_center"], (d0_b * 0.92, d0_b * 1.08))
        th_c = bulk_fast.compute_thermodynamics(lda["nbar_center"], d0_c, sol_c, check_direct_eta=False)
        bdg = trapped.solve_trapped_bdg(sol)

        # Verify exact Kohn theorem and sum rules
        assert abs(bdg["w_kohn"] / omega_x - 1.0) < 1e-6
        assert abs(bdg["Z_kohn"] - 1.0) < 1e-6 and abs(bdg["fsum_D"] - 1.0) < 1e-6
        assert bdg["Z_D_minus"] < 1e-12
        assert abs(bdg["fsum_Q"] - 1.0) < 1e-6 and bdg["m_minus1_err"] < 1e-9

        # Evaluate full-cloud 2-mode trapped hydrodynamic scaling theory (inner modulated core + outer f_s=1 BEC wings)
        eos = eos_cache[a_s]
        I_n = Kw_i = gam_i = B_i = Kb_i = 0.0
        for nb, dp, xm in zip(lda["nbar_pairs"], lda["d_pairs"], lda["x_mids"]):
            fs_l = float(np.clip(eos["fs"](nb), 0.0, 1.0))
            Ic = nb * dp * (xm**2 + dp**2 / 12.0)
            I_n += (1.0 - fs_l) * Ic
            Kw_i += float(eos["kw"](nb)) * dp
            gam_i += float(eos["gam"](nb)) * dp
            B_i += float(eos["B"](nb)) * dp
            Kb_i += float(eos["kb"](nb)) * dp

        # Outer f_s = 1 unmodulated BEC wings (|x| > outermost droplet peaks): B_rho = gamma = 0,
        # exact homogeneous compressibility kappa_bulk^{-1}(n) = U_eff(0) * n^2 + (3/2) * gamma_qf * n^(5/2)
        peaks = lda["peaks"]
        mask_wing = (trapped.x < peaks[0]) | (trapped.x > peaks[-1])
        n_w = sol["n"][mask_wing]
        U0_hom = float(bulk_fast.U_eff_k(0.0))
        Kb_wing = float(np.sum(U0_hom * (n_w**2) + 1.5 * bulk_fast.gamma_qf * (n_w**2.5)) * trapped.dx)
        Kb_i += Kb_wing
        Kw_i += Kb_wing

        I_tot = bdg["I_tot"]
        I_s = I_tot - I_n
        fs_trap = I_s / I_tot
        fn_trap = 1.0 - fs_trap
        M_inv = np.array([[1.0, -1.0], [-1.0, 1.0 / fn_trap]]) / I_tot
        w_Q_lda = np.sqrt(omega_x**2 + Kb_i / I_tot)
        # w_Q-matched 2-mode scaling (incorporating Theorem 5 finite-cloud dipolar softening of w_Q)
        Kb_eff = (bdg["omega_Q"] ** 2) * I_tot
        Kw_eff = Kb_eff + (gam_i**2) / B_i
        ev_g = np.sort(np.linalg.eigvals(M_inv @ np.array([[Kw_eff, gam_i], [gam_i, B_i]])).real)
        ev_0 = np.sort(np.linalg.eigvals(M_inv @ np.array([[Kb_eff, 0.0], [0.0, B_i]])).real)
        wBm_g, wBp_g = np.sqrt(ev_g[0]), np.sqrt(ev_g[1])
        wBm_0, wBp_0 = np.sqrt(ev_0[0]), np.sqrt(ev_0[1])

        rel_eta = 100.0 * (lda["eta_lda_quad"] - th_c["eta"]) / abs(th_c["eta"])
        if a_s == 85.0:
            eta_errs_85.append(abs(rel_eta))
        idx_dom = int(np.argmax(bdg["Z_Q_low"]))
        w_Bp_bdg = bdg["w_even_low"][idx_dom]
        w_Bm_bdg = bdg["w_even_low"][0]

        print(f"  a_s={a_s:.1f} a_0 | w_x={omega_x:.3f} | N_drop={lda['n_droplets']:2d} ({tag}) | "
              f"nbar(0)={lda['nbar_center']:.0f} | f_s(0)={sol_c['f_s_leggett']:.4f}, f_s^trap={fs_trap:.4f} | resid={sol['resid']:.1e}")
        print(f"    In-situ LDA eta: lin={lda['eta_lda_lin']:+.4f}, quad={lda['eta_lda_quad']:+.4f} vs bulk={th_c['eta']:+.4f} ({rel_eta:+.2f}%)")
        print(f"    Odd BdG:  Kohn w_D/w_x={bdg['w_kohn']/omega_x:.9f} (Z={bdg['Z_kohn']:.7f}), "
              f"Goldstone w_{{D-}}/w_x={bdg['w_D_minus']/omega_x:.5f} (Z={bdg['Z_D_minus']:.1e})")
        print(f"    Even BdG: w_Q/w_x={bdg['omega_Q']/omega_x:.4f} (LDA {w_Q_lda/omega_x:.4f}, {100*(bdg['omega_Q']/w_Q_lda - 1):+.1f}%) | "
              f"w_B-/w_x={w_Bm_bdg/omega_x:.4f} (Z={bdg['Z_Q_low'][0]:.4f}, R={bdg['R_trap_low'][0]:+.2f}) | "
              f"w_B+/w_x={w_Bp_bdg/omega_x:.4f} (Z={bdg['Z_Q_low'][idx_dom]:.4f}, R={bdg['R_trap_low'][idx_dom]:+.2f})")
        print(f"    2-mode w_Q-matched hydro: gamma!=0 -> ({wBm_g/omega_x:.4f}, {wBp_g/omega_x:.4f}) | "
              f"naive gamma=0 -> ({wBm_0/omega_x:.4f}, {wBp_0/omega_x:.4f})")

    # Verify trap-curvature convergence at a_s=85.0 (18 droplets < 5% error) and 84.0 (< 5% error)
    assert eta_errs_85[-1] < 5.0 and eta_errs_85[-1] < 0.4 * eta_errs_85[0]
    assert abs(rel_eta) < 5.0
    print("  [PASS] Block 9 passed.\n")


# =============================================================================
# Part 9: Direct Real-Time Nonlinear eGPE Sound-Propagation Experiment (Block 10)
# =============================================================================
def _resample_periodic_1d(arr, n_new):
    n_old = len(arr)
    fo = np.fft.rfft(arr)
    fn = np.zeros(n_new // 2 + 1, dtype=np.complex128)
    nc = min(len(fo), len(fn))
    fn[:nc] = fo[:nc] * (n_new / n_old)
    return np.fft.irfft(fn, n=n_new)


def _solve_ring_gs_with_V(solver, psi0_ring, V_ext, dx):
    """Find exact nonlinear eGPE ground state on the periodic ring in external potential V_ext(x)."""
    M = len(psi0_ring)
    k = 2.0 * np.pi * np.fft.fftfreq(M, d=dx)
    T_k = 0.5 * k**2
    U_k = solver.U_eff_k(k)
    N_tot = float(np.sum(psi0_ring**2) * dx)

    def energy_and_grad(psi):
        norm = np.sum(psi**2) * dx
        s = np.sqrt(N_tot / norm)
        p = psi * s
        pk = np.fft.fft(p)
        n = p**2
        V_H = np.fft.ifft(U_k * np.fft.fft(n)).real
        T_p = np.fft.ifft(T_k * pk).real
        E = float(
            np.sum(
                p * T_p
                + V_ext * n
                + 0.5 * n * V_H
                + 0.4 * solver.gamma_qf * (np.abs(p) ** 5)
            )
            * dx
        )
        H_p = T_p + (V_ext + V_H + solver.gamma_qf * (np.abs(p) ** 3)) * p
        mu = float(np.sum(p * H_p) * dx / N_tot)
        g = 2.0 * dx * s * (H_p - mu * p)
        return E, g

    res = minimize(
        energy_and_grad,
        psi0_ring.copy(),
        jac=True,
        method="L-BFGS-B",
        options={"gtol": 1e-13, "ftol": 1e-16, "maxiter": 800, "maxcor": 25},
    )
    psi = res.x
    psi *= np.sqrt(N_tot / (np.sum(psi**2) * dx))
    pk = np.fft.fft(psi)
    n = psi**2
    V_H = np.fft.ifft(U_k * np.fft.fft(n)).real
    T_p = np.fft.ifft(T_k * pk).real
    H_p = T_p + (V_ext + V_H + solver.gamma_qf * (np.abs(psi) ** 3)) * psi
    mu = float(np.sum(psi * H_p) * dx / N_tot)
    resid = float(np.linalg.norm(H_p - mu * psi) / np.linalg.norm(psi))
    return psi, mu, resid


def _track_droplet_peaks_fourier(n_arr, x_eq_peaks, dx, L):
    """
    Exact trigonometric-interpolant droplet-peak tracker solving n'(x_j) = 0
    purely from the real-space density map n(x, t).
    """
    M = len(n_arr)
    nf = np.fft.rfft(n_arr) / M
    km = 2.0 * np.pi * np.fft.rfftfreq(M, d=dx)
    wt = np.full(len(km), 2.0)
    wt[0] = 1.0
    if M % 2 == 0:
        wt[-1] = 1.0
    c1 = wt * (1j * km) * nf
    c2 = wt * (-(km**2)) * nf

    x_pk = x_eq_peaks.copy()
    for _ in range(4):
        E = np.exp(1j * np.outer(x_pk, km))
        x_pk -= np.real(E @ c1) / np.real(E @ c2)
    return ((x_pk - x_eq_peaks + 0.5 * L) % L) - 0.5 * L


def _track_droplet_com_voronoi(n_arr, x, x_eq_peaks, d0, L):
    """Fixed-Voronoi-cell droplet center-of-mass tracker (diagnostic baseline)."""
    N_d = len(x_eq_peaks)
    u = np.zeros(N_d)
    for j, x0 in enumerate(x_eq_peaks):
        s = ((x - x0 + 0.5 * L) % L) - 0.5 * L
        mask = np.abs(s) <= 0.5 * d0 + 1e-10
        w = np.where(np.isclose(np.abs(s), 0.5 * d0, atol=1e-10), 0.5, 1.0) * mask
        u[j] = np.sum(w * s * n_arr) / np.sum(w * n_arr)
    return u


def verify_rt_sound_experiment(saved_1d):
    print("=" * 88)
    print("BLOCK 10: DIRECT REAL-TIME NONLINEAR eGPE SOUND-PROPAGATION EXPERIMENT (BLIND EXTRACTION)")
    print("=" * 88)
    nbar = 10000.0
    N_cell_rt = 24
    sigma_d = 2.0

    # Cache exact 1-cell RT-resolution symmetric ground states per a_s
    cell_cache = {}
    cases = [
        (85.0, 16, 2e-3),
        (85.0, 16, 2e-2),
        (85.0, 12, 2e-3),
        (82.0, 16, 2e-3),
        (82.0, 16, 2e-2),
        (80.0, 16, 2e-3),
    ]
    print(f"  {'a_s':>4} {'N_d':>3} {'amp%':>4} | {'c+_RT':>7} {'c-_RT':>7} {'ck_RT':>7} | "
          f"{'R-_pk':>7} {'R-_br':>7} {'cR-/cR+':>10} | {'eta_pk':>7} {'eta_cm':>7} | "
          f"{'fs_pk':>7} {'err%':>6} {'fs_br':>7} {'fs_0':>7} {'B_err%':>6}")

    com_bias_checked = 0
    saved_rt_frames = {}
    for a_s, N_d, eps_amp in cases:
        rec = saved_1d[a_s]
        solver, d0, sol, th = rec["solver"], rec["d0"], rec["sol"], rec["th"]
        q0 = 2.0 * np.pi / d0
        k1 = q0 / N_d

        # Reference BdG + NCRI values on the identical finite ring
        cm_bdg, cp_bdg, ck_bdg = _ring_bdg_and_ck(solver, sol, k1)
        fs_ncri, res_ncri = _solve_rotating_ring_ncri(solver, sol["psi"], d0, N_d, v_rot=1e-5)
        assert res_ncri < 1e-9

        if a_s not in cell_cache:
            s_rt_cell = Dipolar1DTube(a_s, N_grid=N_cell_rt)
            psi_c = np.roll(sol["psi"], -int(np.argmax(sol["psi"])))
            psi_init = _resample_periodic_1d(psi_c, N_cell_rt)
            psi_init = 0.5 * (psi_init + psi_init[np.r_[0, N_cell_rt - np.arange(1, N_cell_rt)]])
            sol_c = s_rt_cell.solve_ground_state(nbar, d0, psi_init=psi_init)
            assert sol_c["resid"] < 1e-11
            psi_cell_rt = np.roll(sol_c["psi"], -int(np.argmax(sol_c["psi"])))
            cell_cache[a_s] = (psi_cell_rt, sol_c["mu"])
        psi_cell_rt, mu0 = cell_cache[a_s]

        M = N_d * N_cell_rt
        L = N_d * d0
        dx = d0 / N_cell_rt
        x = np.arange(M) * dx
        k = 2.0 * np.pi * np.fft.fftfreq(M, d=dx)
        U_k = solver.U_eff_k(k)
        psi0_ring = np.tile(psi_cell_rt, N_d)
        n0_ring = psi0_ring**2
        N_tot = float(np.sum(n0_ring) * dx)
        x_eq_peaks = np.arange(N_d) * d0
        assert np.max(np.abs(_track_droplet_peaks_fourier(n0_ring, x_eq_peaks, dx, L))) < 1e-12
        assert np.max(np.abs(_track_droplet_com_voronoi(n0_ring, x, x_eq_peaks, d0, L))) < 1e-12

        # Step 1: Imprint localized periodic Gaussian optical dimple at x = L/2 & solve nonlinear static eGPE
        sigma = sigma_d * d0
        d_wrap = (L / np.pi) * np.sin(np.pi * (x - 0.5 * L) / L)
        V_shape = np.exp(-0.5 * (d_wrap / sigma) ** 2)
        V_shape -= np.mean(V_shape)
        V_ext = (eps_amp * (th["c_kappa"] ** 2)) * V_shape

        psi_pert, _, res_pert = _solve_ring_gs_with_V(solver, psi0_ring, V_ext, dx)
        assert res_pert < 5e-6
        n_init = psi_pert**2
        dn_init = n_init - n0_ring

        # Blind pre-release static indentation extraction of c_kappa(k1) and static eta
        exp_mk1 = np.exp(-1j * k1 * x)
        exp_pk_k1 = np.exp(-1j * k1 * x_eq_peaks)
        dn_k1_0 = np.mean(dn_init * exp_mk1)
        V_k1 = np.mean(V_ext * exp_mk1)
        ck_rt = float(np.sqrt(nbar / np.real(-dn_k1_0 / V_k1)))

        n1_eq = float(np.real(np.mean(n0_ring * np.exp(-1j * q0 * x))))

        def _bragg_u_k1(n_arr):
            nf = np.fft.fft(n_arr) / M
            # Exact antisymmetric Bragg combination cancels O(k^0) density-amplitude & contrast leakage
            return (nf[N_d + 1] - nf[-N_d + 1]) / (-2j * q0 * n1_eq)

        u0_pk = _track_droplet_peaks_fourier(n_init, x_eq_peaks, dx, L)
        u0_cm = _track_droplet_com_voronoi(n_init, x, x_eq_peaks, d0, L)
        drho_k1_0 = dn_k1_0 / nbar
        eta_stat_pk = float(np.real((1j * k1 * np.mean(u0_pk * exp_pk_k1)) / drho_k1_0))
        eta_stat_cm = float(np.real((1j * k1 * np.mean(u0_cm * exp_pk_k1)) / drho_k1_0))

        # Step 2: Sudden switch-off V_ext -> 0; full nonlinear Strang split-step real-time eGPE evolution
        T_minus = 2.0 * np.pi / (cm_bdg * k1)
        T_tot = 2.5 * T_minus
        T_max = 0.5 * float(np.max(k**2))
        dt_max = min(T_minus / 250.0, 2.0 / max(T_max, abs(mu0), 1.0))
        n_steps = int(np.ceil(T_tot / dt_max))
        dt = T_tot / n_steps
        sample_every = max(1, n_steps // 320)

        exp_Th = np.exp(-0.5j * (0.5 * k**2) * dt)
        psi_t = psi_pert.astype(np.complex128)
        save_this = (N_d == 16 and abs(eps_amp - 2e-2) < 1e-12 and a_s in (85.0, 82.0))
        raw_frames = [] if save_this else None
        ts, rho1_t, w_pk1_t, w_br1_t = [], [], [], []
        for st in range(n_steps + 1):
            if st % sample_every == 0:
                nt = np.abs(psi_t) ** 2
                if save_this:
                    raw_frames.append(nt)
                ts.append(st * dt)
                rho1_t.append(float(np.real(np.mean((nt - n0_ring) * exp_mk1) / nbar)))
                ut = _track_droplet_peaks_fourier(nt, x_eq_peaks, dx, L)
                w_pk1_t.append(float(np.real(1j * k1 * np.mean(ut * exp_pk_k1))))
                w_br1_t.append(float(np.real(1j * k1 * _bragg_u_k1(nt))))
            if st == n_steps:
                break
            psi_t = np.fft.ifft(np.fft.fft(psi_t) * exp_Th)
            nt = np.abs(psi_t) ** 2
            Vt = np.fft.ifft(U_k * np.fft.fft(nt)).real + solver.gamma_qf * (nt ** 1.5)
            psi_t *= np.exp(-1j * Vt * dt)
            psi_t = np.fft.ifft(np.fft.fft(psi_t) * exp_Th)

        norm_err = abs(float(np.sum(np.abs(psi_t) ** 2) * dx) - N_tot) / N_tot
        assert norm_err < 1e-10

        ts = np.array(ts)
        rho1_t = np.array(rho1_t)
        w_pk1_t = np.array(w_pk1_t)
        w_br1_t = np.array(w_br1_t)

        # Blind Hann-windowed FFT peak discovery + joint 2-cosine LM least-squares fit
        dt_s = ts[1] - ts[0]
        win = windows.hann(len(ts))
        freqs = 2.0 * np.pi * np.fft.rfftfreq(len(ts) * 8, d=dt_s)
        spec_r = np.abs(np.fft.rfft(rho1_t * win, n=len(ts) * 8))
        spec_w = np.abs(np.fft.rfft(w_pk1_t * win, n=len(ts) * 8))

        def _lpks(sp):
            out = [(sp[i], freqs[i]) for i in range(3, len(sp) - 1) if sp[i] > sp[i - 1] and sp[i] >= sp[i + 1]]
            out.sort(reverse=True)
            return out

        pr, pw = _lpks(spec_r), _lpks(spec_w)
        wa = pr[0][1]
        wb = next(fc for _, fc in pw + pr[1:] if abs(fc - wa) / max(fc, wa) > 0.25 and fc < 3.0 * wa)
        wm0, wp0 = sorted([wa, wb])

        def _fit_joint(w_ser):
            sr, sw = np.sqrt(np.mean(rho1_t**2)), np.sqrt(np.mean(w_ser**2))

            def _res(p):
                Cmat = np.column_stack([np.cos(p[0] * ts), np.cos(p[1] * ts)])
                A, _, _, _ = np.linalg.lstsq(Cmat, rho1_t, rcond=None)
                B, _, _, _ = np.linalg.lstsq(Cmat, w_ser, rcond=None)
                return np.concatenate([(Cmat @ A - rho1_t) / sr, (Cmat @ B - w_ser) / sw])

            opt = least_squares(_res, [wp0, wm0], method="lm")
            wp, wm = sorted([abs(opt.x[0]), abs(opt.x[1])], reverse=True)
            Cmat = np.column_stack([np.cos(wp * ts), np.cos(wm * ts)])
            A, _, _, _ = np.linalg.lstsq(Cmat, rho1_t, rcond=None)
            B, _, _, _ = np.linalg.lstsq(Cmat, w_ser, rcond=None)
            r2_r = 1.0 - float(np.var(rho1_t - Cmat @ A) / np.var(rho1_t))
            r2_w = 1.0 - float(np.var(w_ser - Cmat @ B) / np.var(w_ser))
            return wp / k1, wm / k1, float(B[0] / A[0]), float(B[1] / A[1]), r2_r, r2_w

        cp_pk, cm_pk, Rp_pk, Rm_pk, r2_r, r2_w = _fit_joint(w_pk1_t)
        cp_br, cm_br, _, Rm_br, _, r2_wb = _fit_joint(w_br1_t)
        assert r2_r > 0.9998 and r2_w > 0.9998 and r2_wb > 0.9998

        # Blind Theorem 1 & 4 inversion purely from real-time observables
        c0_rt = cp_pk * cm_pk / ck_rt
        Lam_rt = (cp_pk**2 - ck_rt**2) * (ck_rt**2 - cm_pk**2) / (cp_pk**2 * cm_pk**2)
        eta_pk = (1.0 + Rm_pk) * (1.0 - cm_pk**2 / c0_rt**2) - 1.0
        eta_br = (1.0 + Rm_br) * (1.0 - cm_br**2 / c0_rt**2) - 1.0
        fs_pk = (1.0 + eta_pk) ** 2 / ((1.0 + eta_pk) ** 2 + Lam_rt)
        fs_br = (1.0 + eta_br) ** 2 / ((1.0 + eta_br) ** 2 + Lam_rt)
        fs_0 = 1.0 / (1.0 + Lam_rt)
        cB0_sq = (cp_pk**2 - ck_rt**2) * (ck_rt**2 - cm_pk**2) / (ck_rt**2)
        Br_pk = nbar * cB0_sq / ((1.0 + eta_pk) ** 2)
        cond_m = abs(1.0 - cm_pk**2 / c0_rt**2)
        cond_p = abs(1.0 - cp_pk**2 / c0_rt**2)

        assert abs(cp_pk / cp_bdg - 1.0) < 2e-3
        assert abs(cm_pk / cm_bdg - 1.0) < 4e-3
        assert abs(ck_rt / ck_bdg - 1.0) < 1e-3
        assert abs(fs_pk / fs_ncri - 1.0) < 0.025
        assert abs(fs_br / fs_ncri - 1.0) < 0.025
        assert abs(Br_pk / th["B_rho"] - 1.0) < 0.025
        assert abs(fs_pk - fs_ncri) < 0.1 * abs(fs_0 - fs_ncri)
        assert cond_p / cond_m > 50.0
        # Verify analytical fixed-Voronoi COM pedestal bias eta_cm ~ eta_pk*(1 - n_min/nbar) - k1^2*<s^2>
        n_min_frac = float(np.min(psi_cell_rt**2)) / nbar
        s_cell = ((np.arange(N_cell_rt) * dx + 0.5 * d0) % d0) - 0.5 * d0
        s2_avg = float(np.sum((s_cell**2) * (psi_cell_rt**2)) / np.sum(psi_cell_rt**2))
        eta_cm_th = eta_stat_pk * (1.0 - n_min_frac) - (k1**2) * s2_avg
        assert abs(eta_stat_cm - eta_cm_th) < 0.015
        if a_s == 85.0:
            assert abs(eta_stat_cm - eta_stat_pk) > 0.05
            com_bias_checked += 1

        err_fs_pct = 100.0 * (fs_pk / fs_ncri - 1.0)
        err_Br_pct = 100.0 * (Br_pk / th["B_rho"] - 1.0)
        cond_str = f"{cond_m:.3f}/{cond_p:.1f}"
        print(f"  {a_s:4.1f} {N_d:3d} {100*eps_amp:4.1f} | {cp_pk:7.4f} {cm_pk:7.4f} {ck_rt:7.4f} | "
              f"{Rm_pk:+7.4f} {Rm_br:+7.4f} {cond_str:>10} | {eta_pk:+7.4f} {eta_stat_cm:+7.4f} | "
              f"{fs_pk:7.5f} {err_fs_pct:+6.2f} {fs_br:7.5f} {fs_0:7.5f} {err_Br_pct:+6.2f}")
        if save_this:
            saved_rt_frames[a_s] = {
                "ts": ts, "frames": np.array(raw_frames), "n0": n0_ring, "V_ext": V_ext,
                "x": x, "x_eq_peaks": x_eq_peaks, "dx": dx, "d0": d0, "L": L,
                "q0": q0, "k1": k1, "N_d": N_d, "nbar": nbar,
                "cp_bdg": cp_bdg, "cm_bdg": cm_bdg, "fs_ncri": fs_ncri, "eta_bulk": th["eta"],
                "fs_br_24px": fs_br, "fs_pk_24px": fs_pk,
            }

    assert com_bias_checked == 3
    print("  [PASS] Block 10 passed.\n")
    return saved_rt_frames


# =============================================================================
# Part 10: Finite 2D (x, z) Harmonically Trapped 164Dy Supersolids (Block 11)
# =============================================================================
class Trapped2DSupersolid:
    """
    Full finite 2D (x, z) harmonically trapped 164Dy dipolar eGPE + Lima-Pelster LHY solver.
    Uses the identical y-Gaussian transverse reduction and units (l_z, hbar*omega_z) as
    Dipolar2DTube (Blocks 4-5) with axial trap V_x(x) = 0.5 * (omega_x/omega_z)^2 * x^2
    and exact even-even (x, z) reflection parity.
    """

    def __init__(self, a_s_a0, omega_x_Hz, omega_z_Hz=100.0, omega_y_Hz=150.0,
                 Lx=160.0, Lz=20.0, Nx=384, Nz=36):
        self.a_s_a0 = a_s_a0
        self.omega_x_Hz = omega_x_Hz
        self.bulk = Dipolar2DTube(a_s_a0, omega_z_Hz=omega_z_Hz, omega_y_Hz=omega_y_Hz,
                                  Nx=32, Nz=Nz, Lz=Lz)
        self.l_z = self.bulk.l_z
        self.wx_rel = omega_x_Hz / omega_z_Hz
        self.Lx, self.Lz = Lx, Lz
        self.Nx, self.Nz = Nx, Nz
        self.dx = Lx / Nx
        self.dz = Lz / Nz
        self.x = (np.arange(Nx) - Nx // 2) * self.dx
        self.z = (np.arange(Nz) - Nz // 2) * self.dz
        self.V_trap = 0.5 * (self.wx_rel * self.x[:, None]) ** 2 + 0.5 * (self.z[None, :]) ** 2

        kx = 2.0 * np.pi * np.fft.fftfreq(Nx, d=self.dx)
        kz = 2.0 * np.pi * np.fft.fftfreq(Nz, d=self.dz)
        self.T_k = 0.5 * (kx[:, None] ** 2 + kz[None, :] ** 2)
        self.U_k = self.bulk.U_eff_2d(kx[:, None], kz[None, :])
        self.gamma_qf2d = self.bulk.gamma_qf2d
        self.dA = self.dx * self.dz

        self.mx = Nx // 2 + 1
        self.mz = Nz // 2 + 1
        wx = np.full(self.mx, 2.0)
        wx[0] = wx[-1] = 1.0
        wz = np.full(self.mz, 2.0)
        wz[0] = wz[-1] = 1.0
        self.w_ee = np.outer(wx, wz)

    def unpack_ee(self, p_ee):
        p_x = np.empty((self.Nx, self.mz))
        p_x[:self.mx, :] = p_ee
        p_x[self.mx:, :] = p_ee[-2:0:-1, :]
        psi = np.empty((self.Nx, self.Nz))
        psi[:, :self.mz] = p_x
        psi[:, self.mz:] = p_x[:, -2:0:-1]
        return psi

    def eval_state(self, psi):
        n = psi**2
        N_tot = float(np.sum(n) * self.dA)
        psi_k = np.fft.fft2(psi)
        T_psi = np.fft.ifft2(self.T_k * psi_k).real
        V_H = np.fft.ifft2(self.U_k * np.fft.fft2(n)).real
        E = float(
            (
                np.sum(psi * T_psi)
                + np.sum(self.V_trap * n)
                + 0.5 * np.sum(n * V_H)
                + 0.4 * self.gamma_qf2d * np.sum(np.abs(psi) ** 5)
            )
            * self.dA
        )
        H_psi = T_psi + (self.V_trap + V_H + self.gamma_qf2d * (np.abs(psi) ** 3)) * psi
        mu = float(np.sum(psi * H_psi) * self.dA / N_tot)
        resid = float(np.linalg.norm(H_psi - mu * psi) / np.linalg.norm(psi))
        return E, mu, H_psi, resid

    def solve_ground_state(self, N_tot, d_guess, parity_center="peak", n_itp=550, maxiter_bfgs=1500):
        R_x = min(0.32 * self.Lx, max(12.0, 0.55 * N_tot / 1500.0))
        env_x = np.exp(-0.5 * (self.x / (0.62 * R_x)) ** 2)
        env_z = np.exp(-0.5 * (self.z / 2.3) ** 2)
        phase = 1.0 if parity_center == "peak" else -1.0
        mod_x = 1.0 + 0.55 * phase * np.cos(2.0 * np.pi * self.x / d_guess) * np.exp(-0.5 * (self.x / (0.8 * R_x)) ** 2)
        psi = np.outer(env_x * np.maximum(mod_x, 0.05), env_z)
        psi *= np.sqrt(N_tot / (np.sum(psi**2) * self.dA))

        # Stage 1: Strang split-step imaginary-time propagation
        dt = 0.04
        exp_Th = np.exp(-0.5 * dt * self.T_k)
        ix_mir = np.r_[0, self.Nx - np.arange(1, self.mx)]
        iz_mir = np.r_[0, self.Nz - np.arange(1, self.mz)]
        for st in range(n_itp):
            psi = np.fft.ifft2(np.fft.fft2(psi) * exp_Th).real
            n = psi**2
            V_H = np.fft.ifft2(self.U_k * np.fft.fft2(n)).real
            V_tot = self.V_trap + V_H + self.gamma_qf2d * (np.abs(psi) ** 3)
            psi *= np.exp(-dt * (V_tot - np.min(V_tot)))
            psi = np.fft.ifft2(np.fft.fft2(psi) * exp_Th).real
            p_ee = 0.25 * (
                psi[:self.mx, :self.mz]
                + psi[ix_mir, :self.mz]
                + psi[:self.mx, iz_mir]
                + psi[ix_mir[:, None], iz_mir[None, :]]
            )
            psi = self.unpack_ee(p_ee)
            psi *= np.sqrt(N_tot / (np.sum(psi**2) * self.dA))
            if st == n_itp // 2:
                dt = 0.02
                exp_Th = np.exp(-0.5 * dt * self.T_k)

        # Stage 2: Two-stage L-BFGS-B polish in even-even coordinates
        def _obj(p_flat):
            p_ee = p_flat.reshape(self.mx, self.mz)
            norm = float(np.sum(self.w_ee * (p_ee**2)) * self.dA)
            s = np.sqrt(N_tot / norm)
            psi_full = self.unpack_ee(p_ee * s)
            E, mu, H_psi, _ = self.eval_state(psi_full)
            r_ee = (H_psi - mu * psi_full)[:self.mx, :self.mz]
            return E, (2.0 * self.dA * s * self.w_ee * r_ee).ravel()

        p0_ee = psi[:self.mx, :self.mz].ravel()
        res = minimize(_obj, p0_ee, jac=True, method="L-BFGS-B",
                       options={"gtol": 1e-11, "ftol": 1e-15, "maxiter": maxiter_bfgs, "maxcor": 25})
        p_ee = res.x.reshape(self.mx, self.mz)
        psi = self.unpack_ee(p_ee * np.sqrt(N_tot / (np.sum(self.w_ee * (p_ee**2)) * self.dA)))
        E, mu, _, resid = self.eval_state(psi)
        if resid > 1e-8:
            res2 = minimize(_obj, psi[:self.mx, :self.mz].ravel(), jac=True, method="L-BFGS-B",
                            options={"gtol": 1e-12, "ftol": 0.0, "maxiter": 1500, "maxcor": 30})
            p_ee = res2.x.reshape(self.mx, self.mz)
            psi = self.unpack_ee(p_ee * np.sqrt(N_tot / (np.sum(self.w_ee * (p_ee**2)) * self.dA)))
            E, mu, _, resid = self.eval_state(psi)

        if np.sum(psi) < 0:
            psi = -psi
        n = psi**2
        n_1d = np.sum(n, axis=1) * self.dz
        return {
            "psi": psi, "n": n, "n_1d": n_1d, "E": E, "mu": mu, "resid": resid,
            "edge_x": float(np.max(np.abs(psi[0, :])) / np.max(np.abs(psi))),
            "edge_z": float(np.max(np.abs(psi[:, 0])) / np.max(np.abs(psi))),
        }

    def analyze_2d_image(self, sol):
        """Extract single-shot 2D in-situ droplet spacings, densities, sigma_z, and 2D LDA eta."""
        n = sol["n"]
        n_1d = sol["n_1d"]
        n_max = float(np.max(n_1d))

        raw_pks = []
        for i in range(2, self.Nx - 2):
            if n_1d[i] > n_1d[i - 1] and n_1d[i] >= n_1d[i + 1] and n_1d[i] > 0.08 * n_max:
                ym, y0, yp = n_1d[i - 1], n_1d[i], n_1d[i + 1]
                delta = 0.5 * (ym - yp) / (ym - 2.0 * y0 + yp)
                raw_pks.append(self.x[i] + delta * self.dx)
        peaks = np.array(raw_pks)

        # Refine peaks using exact trigonometric interpolant of n_1d(x)
        nf = np.fft.rfft(n_1d) / self.Nx
        km = 2.0 * np.pi * np.fft.rfftfreq(self.Nx, d=self.dx)
        wt = np.full(len(km), 2.0)
        wt[0] = wt[-1] = 1.0
        c1 = wt * (1j * km) * nf
        c2 = wt * (-(km**2)) * nf
        s_pk = peaks - self.x[0]
        for _ in range(5):
            E = np.exp(1j * np.outer(s_pk, km))
            s_pk -= np.real(E @ c1) / np.real(E @ c2)
        peaks = self.x[0] + s_pk

        z2_1d = np.sum((self.z[None, :] ** 2) * n, axis=1) * self.dz
        d_pairs, nbar_pairs, sz_pairs = [], [], []
        for p in range(len(peaks) - 1):
            xL, xR = peaks[p], peaks[p + 1]
            dp = xR - xL
            mask = (self.x >= xL) & (self.x <= xR)
            nL, nR = np.interp(xL, self.x, n_1d), np.interp(xR, self.x, n_1d)
            xs_seg = np.concatenate([[xL], self.x[mask], [xR]])
            ns_seg = np.concatenate([[nL], n_1d[mask], [nR]])
            cell_atoms = float(np.trapezoid(ns_seg, xs_seg))
            C_loc = (0.5 * (nL + nR) - float(np.min(ns_seg))) / (0.5 * (nL + nR) + float(np.min(ns_seg)))
            z2_seg = np.concatenate([[np.interp(xL, self.x, z2_1d)], z2_1d[mask], [np.interp(xR, self.x, z2_1d)]])
            sz_loc = float(np.sqrt(np.trapezoid(z2_seg, xs_seg) / cell_atoms))
            if C_loc > 0.15:
                d_pairs.append(dp)
                nbar_pairs.append(cell_atoms / dp)
                sz_pairs.append(sz_loc)

        d_pairs = np.array(d_pairs)
        nbar_pairs = np.array(nbar_pairs)
        sz_pairs = np.array(sz_pairs)
        nbar_c = float(np.max(nbar_pairs))

        u_all = np.log(nbar_pairs / nbar_c)
        eta_full_lin = float(np.polyfit(u_all, np.log(d_pairs), 1)[0])
        eta_full_quad = float(np.polyfit(u_all, np.log(d_pairs), 2)[1])
        dln_sz_quad = float(np.polyfit(u_all, np.log(sz_pairs), 2)[1])

        dp_in, nbp_in = d_pairs[1:-1], nbar_pairs[1:-1]
        u_in = np.log(nbp_in / np.max(nbp_in))
        eta_in_lin = float(np.polyfit(u_in, np.log(dp_in), 1)[0])
        eta_in_quad = float(np.polyfit(u_in, np.log(dp_in), 2)[1])

        mid = len(d_pairs) // 2
        sl = slice(mid - 2, mid + 3) if len(d_pairs) % 2 == 1 else slice(mid - 2, mid + 2)
        c_d_span = 100.0 * float((np.max(d_pairs[sl]) - np.min(d_pairs[sl])) / np.mean(d_pairs[sl]))
        c_sz_span = 100.0 * float((np.max(sz_pairs[sl]) - np.min(sz_pairs[sl])) / np.mean(sz_pairs[sl]))

        return {
            "N_drop": len(peaks),
            "N_pairs": len(d_pairs),
            "d_pairs_um": d_pairs * self.l_z * 1e6,
            "nbar_pairs": nbar_pairs,
            "sz_pairs": sz_pairs,
            "nbar_center": nbar_c,
            "eta_full_lin": eta_full_lin,
            "eta_full_quad": eta_full_quad,
            "eta_in_lin": eta_in_lin,
            "eta_in_quad": eta_in_quad,
            "dln_sz_quad": dln_sz_quad,
            "c_d_span": c_d_span,
            "c_sz_span": c_sz_span,
            "n_cent_bonds": len(d_pairs[sl]),
        }


def verify_2d_trapped_magic():
    print("=" * 88)
    print("BLOCK 11: FINITE 2D (x, z) HARMONICALLY TRAPPED 164Dy — IN-SITU MAGIC-POINT VISUALIZATION")
    print("=" * 88)
    print("  Trap: omega_z=2pi*100 Hz (l_z=0.785 um), omega_y=2pi*150 Hz; grid Lx=160, Lz=20 (384x36)")
    configs = [
        ("90 High-n", 90.0, 6.5, 145000.0, 5.05, "peak"),
        ("90 Magic ", 90.0, 5.2,  65000.0, 5.25, "neck"),
        ("90 Low-n ", 90.0, 5.0,  55000.0, 5.18, "peak"),
        ("92 High-n", 92.0, 6.5, 145000.0, 4.72, "peak"),
        ("92 Magic ", 92.0, 5.5,  76000.0, 4.81, "neck"),
    ]
    res_map = {}
    for label, a_s, wx_Hz, N_tot, d_g, par in configs:
        tr = Trapped2DSupersolid(a_s, omega_x_Hz=wx_Hz, omega_z_Hz=100.0, omega_y_Hz=150.0,
                                 Lx=160.0, Lz=20.0, Nx=384, Nz=36)
        sol = tr.solve_ground_state(N_tot, d_g, parity_center=par, n_itp=550, maxiter_bfgs=1500)
        assert sol["resid"] < 1e-6 and sol["edge_x"] < 1e-5 and sol["edge_z"] < 1e-4
        img = tr.analyze_2d_image(sol)

        d0_b, sol_b = tr.bulk.find_equilibrium_d(img["nbar_center"], (d_g * 0.88, d_g * 1.15), xatol=1e-8)
        th_b = tr.bulk.compute_thermodynamics(img["nbar_center"], d0_b, sol_b, check_direct_eta=False)
        fs_tw = tr.bulk.compute_fs_twist_2d(sol_b)
        eta_b = th_b["eta"]
        Lam_b = ((1.0 - fs_tw) / fs_tw) * ((1.0 + eta_b) ** 2)
        naive_bias_pct = 100.0 * (1.0 / (1.0 + Lam_b) - fs_tw) / fs_tw
        assert abs(img["dln_sz_quad"] - th_b["dln_sz_dln_n"]) < 0.035

        dp = img["d_pairs_um"]
        d_mid = float(dp[len(dp) // 2])
        d_max = float(np.max(dp))
        d_edge = float(dp[0])
        res_map[label.strip()] = {
            "d_mid": d_mid, "d_max": d_max, "d_edge": d_edge,
            "c_d_span": img["c_d_span"], "eta_b": eta_b, "zeta_b": th_b["zeta"],
            "eta_in_q": img["eta_in_quad"], "eta_full_q": img["eta_full_quad"],
            "naive_bias": naive_bias_pct,
        }

        print(f"  [{label}] a_s={a_s:.1f}, wx={wx_Hz:.1f} Hz, N={N_tot:6.0f} ({par}, {img['N_drop']:2d}d/{img['N_pairs']:2d}p) | "
              f"nbar(0)={img['nbar_center']:4.0f} ({img['nbar_center']/(tr.l_z*1e6):4.0f}/um), fs(0)={fs_tw:.4f} | resid={sol['resid']:.1e}")
        print(f"    Profile d(um): ctr={d_mid:.3f}, max={d_max:.3f}, edge={d_edge:.3f} (bulk {d0_b*tr.l_z*1e6:.3f}) | "
              f"cent-{img['n_cent_bonds']} span: d={img['c_d_span']:.2f}%, sz={img['c_sz_span']:.2f}%")
        print(f"    2D LDA eta: in(lin={img['eta_in_lin']:+.4f}, quad={img['eta_in_quad']:+.4f}), "
              f"full_q={img['eta_full_quad']:+.4f} vs bulk={eta_b:+.4f} (zeta={th_b['zeta']:.2e}, naive_bias={naive_bias_pct:+.2f}%) | "
              f"dln_sz: img={img['dln_sz_quad']:+.3f} vs bulk={th_b['dln_sz_dln_n']:+.3f}")

    # Verify M-shaped neg-eta -> flat-top magic -> dome-shaped pos-eta taxonomy
    assert res_map["90 High-n"]["d_max"] > res_map["90 High-n"]["d_mid"] * 1.05
    assert res_map["92 High-n"]["d_max"] > res_map["92 High-n"]["d_mid"] * 1.02
    assert res_map["90 Magic"]["c_d_span"] < 0.15 and abs(res_map["90 Magic"]["eta_b"]) < 0.01
    assert res_map["92 Magic"]["c_d_span"] < 0.15 and abs(res_map["92 Magic"]["eta_b"]) < 0.002
    assert abs(res_map["92 Magic"]["naive_bias"]) < 0.15 and res_map["92 Magic"]["zeta_b"] < 1e-6
    assert res_map["90 Low-n"]["eta_b"] > 0.05 and res_map["90 Low-n"]["eta_in_q"] > 0.10
    assert res_map["90 Low-n"]["naive_bias"] < -10.0
    assert res_map["90 Low-n"]["c_d_span"] > 10.0 * res_map["90 Magic"]["c_d_span"]

    # Explicit box/grid convergence cross-check on 92 Magic (Lx=240, Nx=576 vs Lx=160, Nx=384)
    tr_big = Trapped2DSupersolid(92.0, omega_x_Hz=5.5, omega_z_Hz=100.0, omega_y_Hz=150.0,
                                 Lx=240.0, Lz=20.0, Nx=576, Nz=36)
    sol_big = tr_big.solve_ground_state(76000.0, 4.81, parity_center="neck", n_itp=500, maxiter_bfgs=1200)
    img_big = tr_big.analyze_2d_image(sol_big)
    d_mid_big = float(img_big["d_pairs_um"][len(img_big["d_pairs_um"]) // 2])
    assert sol_big["resid"] < 1e-6
    assert abs(d_mid_big - res_map["92 Magic"]["d_mid"]) < 1e-4
    assert abs(img_big["eta_full_quad"] - res_map["92 Magic"]["eta_full_q"]) < 1e-4
    print(f"  Box-convergence check (92 Magic, Lx=240 Nx=576 vs Lx=160 Nx=384): "
          f"d_ctr={d_mid_big:.4f} vs {res_map['92 Magic']['d_mid']:.4f} um, "
          f"eta_full_q={img_big['eta_full_quad']:+.4f} vs {res_map['92 Magic']['eta_full_q']:+.4f}")
    print("  [PASS] Block 11 passed.\n")


# =============================================================================
# Part 11: Full 2D (x, z) Real-Time Sound & Magnetostriction + CCD Shot-Noise MC (Block 12)
# =============================================================================
def _solve_2d_perturbed_ring_gs(solver_2d, psi0_ring, V_ext_x, dx, dz, z_grid):
    """
    Solve exact nonlinear 2D (x, z) static eGPE on the periodic ring in external potential
    V_ext_x(x) exploiting exact even-even (x, z) parity around (0, 0).
    """
    Mx, Nz = psi0_ring.shape
    kx = 2.0 * np.pi * np.fft.fftfreq(Mx, d=dx)
    kz = 2.0 * np.pi * np.fft.fftfreq(Nz, d=dz)
    T_k = 0.5 * (kx[:, None] ** 2 + kz[None, :] ** 2)
    U_k = solver_2d.U_eff_2d(kx[:, None], kz[None, :])
    V_tot_ext = V_ext_x[:, None] + 0.5 * (z_grid[None, :] ** 2)
    dA = dx * dz
    N_tot = float(np.sum(psi0_ring**2) * dA)

    mx, mz = Mx // 2 + 1, Nz // 2 + 1
    wx = np.full(mx, 2.0)
    wx[0] = wx[-1] = 1.0
    wz = np.full(mz, 2.0)
    wz[0] = wz[-1] = 1.0
    w_ee = np.outer(wx, wz)

    def _unpack(p_ee):
        px = np.empty((Mx, mz))
        px[:mx, :] = p_ee
        px[mx:, :] = p_ee[-2:0:-1, :]
        psi = np.empty((Mx, Nz))
        psi[:, :mz] = px
        psi[:, mz:] = px[:, -2:0:-1]
        return psi

    def _eval_eg(p_flat):
        p_ee = p_flat.reshape(mx, mz)
        norm = float(np.sum(w_ee * (p_ee**2)) * dA)
        s = np.sqrt(N_tot / norm)
        psi = _unpack(p_ee * s)
        n = psi**2
        T_p = np.fft.ifft2(T_k * np.fft.fft2(psi)).real
        V_H = np.fft.ifft2(U_k * np.fft.fft2(n)).real
        E = float(
            (
                np.sum(psi * T_p)
                + np.sum(V_tot_ext * n)
                + 0.5 * np.sum(n * V_H)
                + 0.4 * solver_2d.gamma_qf2d * np.sum(np.abs(psi) ** 5)
            )
            * dA
        )
        H_p = T_p + (V_tot_ext + V_H + solver_2d.gamma_qf2d * (np.abs(psi) ** 3)) * psi
        mu = float(np.sum(psi * H_p) * dA / N_tot)
        g_ee = 2.0 * dA * s * w_ee * (H_p - mu * psi)[:mx, :mz]
        return E, g_ee.ravel()

    res = minimize(
        _eval_eg,
        psi0_ring[:mx, :mz].ravel(),
        jac=True,
        method="L-BFGS-B",
        options={"gtol": 1e-12, "ftol": 1e-16, "maxiter": 600, "maxcor": 25},
    )
    p_ee = res.x.reshape(mx, mz)
    psi = _unpack(p_ee * np.sqrt(N_tot / (np.sum(w_ee * (p_ee**2)) * dA)))
    n = psi**2
    T_p = np.fft.ifft2(T_k * np.fft.fft2(psi)).real
    V_H = np.fft.ifft2(U_k * np.fft.fft2(n)).real
    H_p = T_p + (V_tot_ext + V_H + solver_2d.gamma_qf2d * (np.abs(psi) ** 3)) * psi
    mu = float(np.sum(psi * H_p) * dA / N_tot)
    resid = float(np.linalg.norm(H_p - mu * psi) / np.linalg.norm(psi))
    return psi, mu, resid


def _fit_2cos_fast(ts, rho_t, y_ser, wp0, wm0, tol=1e-6):
    """Variable-projection 2-cosine LM fit using closed-form 2x2 normal equations."""
    sr = float(np.sqrt(np.mean(rho_t * rho_t)))
    sy = float(np.sqrt(np.mean(y_ser * y_ser)))
    if sr < 1e-12 or sy < 1e-12:
        return None
    inv_sr, inv_sy = 1.0 / sr, 1.0 / sy

    def _solve_ab(w1, w2):
        c1 = np.cos(w1 * ts)
        c2 = np.cos(w2 * ts)
        g11 = float(np.dot(c1, c1))
        g12 = float(np.dot(c1, c2))
        g22 = float(np.dot(c2, c2))
        det = g11 * g22 - g12 * g12
        if det < 1e-18:
            return c1, c2, 0.0, 0.0, 0.0, 0.0
        inv_d = 1.0 / det
        r1, r2 = float(np.dot(c1, rho_t)), float(np.dot(c2, rho_t))
        y1, y2 = float(np.dot(c1, y_ser)), float(np.dot(c2, y_ser))
        a1 = (g22 * r1 - g12 * r2) * inv_d
        a2 = (-g12 * r1 + g11 * r2) * inv_d
        b1 = (g22 * y1 - g12 * y2) * inv_d
        b2 = (-g12 * y1 + g11 * y2) * inv_d
        return c1, c2, a1, a2, b1, b2

    def _rf(p):
        c1, c2, a1, a2, b1, b2 = _solve_ab(p[0], p[1])
        return np.concatenate([(a1 * c1 + a2 * c2 - rho_t) * inv_sr,
                               (b1 * c1 + b2 * c2 - y_ser) * inv_sy])

    opt = least_squares(_rf, [wp0, wm0], method="lm", xtol=tol, ftol=tol, gtol=tol, max_nfev=60)
    w1, w2 = abs(float(opt.x[0])), abs(float(opt.x[1]))
    if w1 < w2:
        w1, w2 = w2, w1
    c1, c2, a1, a2, b1, b2 = _solve_ab(w1, w2)
    r2_r = 1.0 - float(np.var(rho_t - (a1 * c1 + a2 * c2)) / np.var(rho_t))
    r2_y = 1.0 - float(np.var(y_ser - (b1 * c1 + b2 * c2)) / np.var(y_ser))
    return w1, w2, a1, a2, b1, b2, r2_r, r2_y


def verify_block12_2d_rt_and_noise(saved_rt_frames):
    print("=" * 88)
    print("BLOCK 12: 2D (x, z) REAL-TIME SOUND & MAGNETOSTRICTION + CCD SHOT-NOISE ROBUSTNESS MC")
    print("=" * 88)

    # --- Part 12a: Full 2D (x, z) Nonlinear Real-Time Sound & Live Magnetostriction ---
    print("  [Part 12a] Full 2D (x, z) nonlinear Strang split-step RT sound (omega_z=100, omega_y=150 Hz):")
    print(f"    {'Regime':>11} {'grid':>7} | {'c+/c- err%':>12} {'ck err%':>7} | {'fs_tw':>7} "
          f"{'fs_pk':>7} {'fs_br':>7} {'fs_sz':>7} {'fs_0':>7} {'B_err%':>6} | "
          f"{'sz(c+)/sz(c-)':>14} {'pred(c+/c-)':>14}")

    rt_2d_cases = [
        ("90 Neg-eta ", 90.0, 2000.0, (4.8, 5.3), 10, 20, 28, 1.6),
        ("92 Mod-eta ", 92.0, 2000.0, (4.5, 5.0), 10, 16, 28, 1.8),
        ("92 Magic   ", 92.0, 1311.0, (4.6, 5.0), 12, 16, 28, 1.8),
    ]
    Lz = 16.0
    eps_amp = 5e-3
    rt2d_summary = {}

    for label, a_s, nbar, d_br, N_d, N_cx, Nz, n_per in rt_2d_cases:
        s_ref = Dipolar2DTube(a_s, omega_z_Hz=100.0, omega_y_Hz=150.0, Nx=36, Nz=36, Lz=Lz)
        d0, sol_ref = s_ref.find_equilibrium_d(nbar, d_br, xatol=1e-8)
        th = s_ref.compute_thermodynamics(nbar, d0, sol_ref, check_direct_eta=False)
        fs_tw = s_ref.compute_fs_twist_2d(sol_ref)
        q0 = 2.0 * np.pi / d0
        k1 = q0 / N_d
        modes_bdg = s_ref.solve_bdg_2d(sol_ref, k1)
        cm_bdg, cp_bdg = modes_bdg[0]["c"], modes_bdg[1]["c"]
        Zm_bdg, Zp_bdg = modes_bdg[0]["Z"], modes_bdg[1]["Z"]
        ck_bdg = 1.0 / np.sqrt(Zp_bdg / cp_bdg**2 + Zm_bdg / cm_bdg**2)

        # Exact static 2D magnetostriction partial derivatives alpha_{sigma,rho} and alpha_{sigma,w}
        def _get_sz(sl):
            n2d = sl["psi"] ** 2
            return float(np.sqrt(np.sum((s_ref.z[None, :] ** 2) * n2d) / np.sum(n2d)))

        dn, dd = 1e-3 * nbar, 1e-3 * d0
        sp_n = s_ref.solve_ground_state(nbar + dn, d0, psi_init=sol_ref["psi"])
        sm_n = s_ref.solve_ground_state(nbar - dn, d0, psi_init=sol_ref["psi"])
        sp_d = s_ref.solve_ground_state(nbar, d0 + dd, psi_init=sol_ref["psi"])
        sm_d = s_ref.solve_ground_state(nbar, d0 - dd, psi_init=sol_ref["psi"])
        alpha_rho = float((np.log(_get_sz(sp_n)) - np.log(_get_sz(sm_n))) / (np.log(nbar + dn) - np.log(nbar - dn)))
        alpha_w = float((np.log(_get_sz(sp_d)) - np.log(_get_sz(sm_d))) / (np.log(d0 + dd) - np.log(d0 - dd)))

        # 1-cell RT-resolution exact ground state & periodic ring tile
        s_rt = Dipolar2DTube(a_s, omega_z_Hz=100.0, omega_y_Hz=150.0, Nx=N_cx, Nz=Nz, Lz=Lz)
        sol_c = s_rt.solve_ground_state(nbar, d0)
        assert sol_c["resid"] < 1e-11
        n1d_c = np.sum(sol_c["psi"] ** 2, axis=1) * s_rt.dz
        psi_c = np.roll(sol_c["psi"], -int(np.argmax(n1d_c)), axis=0)
        psi0_ring = np.tile(psi_c, (N_d, 1))
        mu0 = sol_c["mu"]

        Mx = N_d * N_cx
        L = N_d * d0
        dx, dz = d0 / N_cx, s_rt.dz
        x, z = np.arange(Mx) * dx, s_rt.z
        kx = 2.0 * np.pi * np.fft.fftfreq(Mx, d=dx)
        kz = 2.0 * np.pi * np.fft.fftfreq(Nz, d=dz)
        T_k = 0.5 * (kx[:, None] ** 2 + kz[None, :] ** 2)
        U_k = s_rt.U_eff_2d(kx[:, None], kz[None, :])
        V_z = 0.5 * (z[None, :] ** 2)
        n0_ring = psi0_ring**2
        n0_1d = np.sum(n0_ring, axis=1) * dz
        z2_0 = np.sum((z[None, :] ** 2) * n0_ring, axis=1) * dz
        sz0_bar = float(np.sqrt(np.sum((z[None, :] ** 2) * n0_ring) / np.sum(n0_ring)))
        N_tot = float(np.sum(n0_ring) * dx * dz)
        x_eq_peaks = np.arange(N_d) * d0
        assert np.max(np.abs(_track_droplet_peaks_fourier(n0_1d, x_eq_peaks, dx, L))) < 1e-12

        # Step 1: Imprint weak cos(k1 x) potential -> exact nonlinear 2D equilibrium
        V_ext_x = (eps_amp * (th["c_kappa"] ** 2)) * np.cos(k1 * x)
        psi_pert, _, res_pert = _solve_2d_perturbed_ring_gs(s_rt, psi0_ring, V_ext_x, dx, dz, z)
        assert res_pert < 1e-5
        n_init = psi_pert**2
        n1d_init = np.sum(n_init, axis=1) * dz
        exp_mk1 = np.exp(-1j * k1 * x)
        exp_pk_k1 = np.exp(-1j * k1 * x_eq_peaks)
        dn_k1_0 = np.mean((n1d_init - n0_1d) * exp_mk1)
        V_k1 = np.mean(V_ext_x * exp_mk1)
        ck_rt = float(np.sqrt(nbar / np.real(-dn_k1_0 / V_k1)))
        n1_eq = float(np.real(np.mean(n0_1d * np.exp(-1j * q0 * x))))

        # Step 2: Sudden release V_ext -> 0; fused symplectic 2D Strang split-step evolution
        T_minus = 2.0 * np.pi / (cm_bdg * k1)
        T_tot = n_per * T_minus
        V_max = float(np.max(V_z)) + abs(mu0) + 10.0
        dt_max = min(T_minus / 240.0, 1.5 / (float(np.max(T_k)) + V_max))
        n_steps = int(np.ceil(T_tot / dt_max))
        dt = T_tot / n_steps
        sample_every = max(1, n_steps // 260)

        exp_Th = np.exp(-0.5j * T_k * dt)
        exp_Tf = exp_Th * exp_Th
        psi_t = psi_pert.astype(np.complex128)
        ts, rho1_t, w_pk1_t, w_br1_t, dsz_t = [], [], [], [], []

        def _rec(t_c, p_c):
            nt = p_c.real**2 + p_c.imag**2
            n1d = np.sum(nt, axis=1) * dz
            z2 = np.sum((z[None, :] ** 2) * nt, axis=1) * dz
            dr = float(np.real(np.mean((n1d - n0_1d) * exp_mk1) / nbar))
            ts.append(t_c)
            rho1_t.append(dr)
            ut = _track_droplet_peaks_fourier(n1d, x_eq_peaks, dx, L)
            w_pk1_t.append(float(np.real(1j * k1 * np.mean(ut * exp_pk_k1))))
            nf = np.fft.fft(n1d) / Mx
            u_br = (nf[N_d + 1] - nf[-N_d + 1]) / (-2j * q0 * n1_eq)
            w_br1_t.append(float(np.real(1j * k1 * u_br)))
            dz2 = float(np.real(np.mean((z2 - z2_0) * exp_mk1) / (nbar * sz0_bar**2)))
            dsz_t.append(0.5 * (dz2 - dr))

        _rec(0.0, psi_t)
        psi_t = np.fft.ifft2(np.fft.fft2(psi_t) * exp_Th)
        for st in range(n_steps):
            nt = psi_t.real**2 + psi_t.imag**2
            V_H = np.fft.ifft2(U_k * np.fft.fft2(nt)).real
            Vt = V_z + V_H + s_rt.gamma_qf2d * (nt ** 1.5)
            psi_t *= np.exp(-1j * Vt * dt)
            if st == n_steps - 1:
                psi_t = np.fft.ifft2(np.fft.fft2(psi_t) * exp_Th)
                _rec((st + 1) * dt, psi_t)
            elif (st + 1) % sample_every == 0:
                psi_t = np.fft.ifft2(np.fft.fft2(psi_t) * exp_Th)
                _rec((st + 1) * dt, psi_t)
                psi_t = np.fft.ifft2(np.fft.fft2(psi_t) * exp_Th)
            else:
                psi_t = np.fft.ifft2(np.fft.fft2(psi_t) * exp_Tf)

        norm_err = abs(float(np.sum(psi_t.real**2 + psi_t.imag**2) * dx * dz) - N_tot) / N_tot
        assert norm_err < 1e-10
        ts = np.array(ts)
        rho1_t = np.array(rho1_t)
        w_pk1_t = np.array(w_pk1_t)
        w_br1_t = np.array(w_br1_t)
        dsz_t = np.array(dsz_t)

        # Blind Hann-windowed FFT peak discovery (works from (rho, w_pk) AND from (rho, dsz) alone!)
        dt_s = ts[1] - ts[0]
        win = windows.hann(len(ts))
        freqs = 2.0 * np.pi * np.fft.rfftfreq(len(ts) * 8, d=dt_s)

        def _blind_init(y_ser):
            sp_r = np.abs(np.fft.rfft(rho1_t * win, n=len(ts) * 8))
            sp_y = np.abs(np.fft.rfft(y_ser * win, n=len(ts) * 8))

            def _lp(sp):
                out = [(sp[i], freqs[i]) for i in range(3, len(sp) - 1) if sp[i] > sp[i - 1] and sp[i] >= sp[i + 1]]
                out.sort(reverse=True)
                return out

            pr, py = _lp(sp_r), _lp(sp_y)
            wa = pr[0][1]
            wb = next(fc for _, fc in py + pr[1:] if abs(fc - wa) / max(fc, wa) > 0.25 and fc < 4.0 * max(wa, py[0][1]))
            return max(wa, wb), min(wa, wb)

        wp0_pk, wm0_pk = _blind_init(w_pk1_t)
        wp0_sz, wm0_sz = _blind_init(dsz_t)

        wp_pk, wm_pk, ap_pk, am_pk, bp_pk, bm_pk, r2r_pk, r2w_pk = _fit_2cos_fast(ts, rho1_t, w_pk1_t, wp0_pk, wm0_pk, tol=1e-10)
        wp_br, wm_br, ap_br, am_br, _, bm_br, _, r2w_br = _fit_2cos_fast(ts, rho1_t, w_br1_t, wp0_pk, wm0_pk, tol=1e-10)
        wp_sz, wm_sz, ap_sz, am_sz, sp_sz, sm_sz, r2r_sz, r2_sz = _fit_2cos_fast(ts, rho1_t, dsz_t, wp0_sz, wm0_sz, tol=1e-10)
        assert r2r_pk > 0.9999 and r2w_pk > 0.9999 and r2w_br > 0.9999 and r2r_sz > 0.9999 and r2_sz > 0.9999

        cp_pk, cm_pk = wp_pk / k1, wm_pk / k1
        cp_br, cm_br = wp_br / k1, wm_br / k1
        cp_sz, cm_sz = wp_sz / k1, wm_sz / k1
        Rp_pk, Rm_pk = bp_pk / ap_pk, bm_pk / am_pk
        Rm_br = bm_br / am_br
        sz_p, sz_m = sp_sz / ap_sz, sm_sz / am_sz

        # Check exact 2D dynamical magnetostriction chain rule: (d ln sz / d ln rho)_nu = alpha_rho + alpha_w * R_nu
        pred_sz_p = alpha_rho + alpha_w * Rp_pk
        pred_sz_m = alpha_rho + alpha_w * Rm_pk
        assert abs(sz_m / pred_sz_m - 1.0) < 0.015
        assert abs(sz_p - pred_sz_p) < 0.015
        assert sz_m / sz_p > 2.0

        # Zero-droplet-resolution inversion purely from coarse (rho_k1, dln_sz_k1)!
        Rm_sz = (sz_m - alpha_rho) / alpha_w
        assert abs(Rm_sz / Rm_pk - 1.0) < 0.025

        def _inv_2d(cp_v, cm_v, Rm_v):
            c0_v = cp_v * cm_v / ck_rt
            Lam_v = (cp_v**2 - ck_rt**2) * (ck_rt**2 - cm_v**2) / (cp_v**2 * cm_v**2)
            eta_v = (1.0 + Rm_v) * (1.0 - cm_v**2 / c0_v**2) - 1.0
            fs_v = (1.0 + eta_v) ** 2 / ((1.0 + eta_v) ** 2 + Lam_v)
            fs0_v = 1.0 / (1.0 + Lam_v)
            cB0_sq = (cp_v**2 - ck_rt**2) * (ck_rt**2 - cm_v**2) / (ck_rt**2)
            Br_v = nbar * cB0_sq / ((1.0 + eta_v) ** 2)
            return fs_v, fs0_v, eta_v, Br_v

        fs_pk, fs_0, eta_pk, Br_pk = _inv_2d(cp_pk, cm_pk, Rm_pk)
        fs_br, _, eta_br, _ = _inv_2d(cp_br, cm_br, Rm_br)
        fs_sz, _, eta_sz, Br_sz = _inv_2d(cp_sz, cm_sz, Rm_sz)

        ecp = 100.0 * (cp_pk / cp_bdg - 1.0)
        ecm = 100.0 * (cm_pk / cm_bdg - 1.0)
        eck = 100.0 * (ck_rt / ck_bdg - 1.0)
        eBr = 100.0 * (Br_pk / th["B_rho"] - 1.0)
        assert abs(ecp) < 0.2 and abs(ecm) < 0.9 and abs(eck) < 0.7
        assert abs(fs_pk / fs_tw - 1.0) < 0.05 and abs(fs_br / fs_tw - 1.0) < 0.05 and abs(fs_sz / fs_tw - 1.0) < 0.05
        assert abs(eBr) < 1.5
        rt2d_summary[label.strip()] = {
            "fs_tw": fs_tw, "fs_pk": fs_pk, "fs_br": fs_br, "fs_sz": fs_sz, "fs_0": fs_0,
            "sz_ratio": sz_m / sz_p, "Rm_pk": Rm_pk, "Rm_sz": Rm_sz,
        }
        sp_err_s = f"{ecp:+.2f}/{ecm:+.2f}"
        sz_obs_s = f"{sz_p:+.4f}/{sz_m:+.4f}"
        sz_prd_s = f"{pred_sz_p:+.4f}/{pred_sz_m:+.4f}"
        print(f"    {label} {Mx:3d}x{Nz:2d} | {sp_err_s:>12} {eck:+6.2f}% | {fs_tw:7.5f} "
              f"{fs_pk:7.5f} {fs_br:7.5f} {fs_sz:7.5f} {fs_0:7.5f} {eBr:+6.2f} | "
              f"{sz_obs_s:>14} {sz_prd_s:>14}")

    # Verify strong negative-eta bias removal (incl. zero-droplet sz channel) & magic-point accuracy
    s90 = rt2d_summary["90 Neg-eta"]
    s92m = rt2d_summary["92 Magic"]
    assert abs(s90["fs_0"] / s90["fs_tw"] - 1.0) > 0.22
    assert abs(s90["fs_pk"] - s90["fs_tw"]) < 0.2 * abs(s90["fs_0"] - s90["fs_tw"])
    assert abs(s90["fs_sz"] - s90["fs_tw"]) < 0.22 * abs(s90["fs_0"] - s90["fs_tw"])
    assert abs(s92m["fs_0"] / s92m["fs_tw"] - 1.0) < 0.008

    # --- Part 12b: Realistic 8 px/droplet CCD Binning & Shot-Noise Monte Carlo (200 trials) ---
    print("\n  [Part 12b] Experimental CCD binning (24->8 px/drop) & hybrid readout+photon noise MC (200 trials):")
    rng = np.random.default_rng(20261226)
    n_trials = 200
    N_bin = 3

    for a_s in (85.0, 82.0):
        rec = saved_rt_frames[a_s]
        ts = rec["ts"]
        frames = rec["frames"]
        n0 = rec["n0"]
        V_ext = rec["V_ext"]
        x_eq_peaks = rec["x_eq_peaks"]
        dx, d0, L = rec["dx"], rec["d0"], rec["L"]
        q0, k1, N_d, nbar = rec["q0"], rec["k1"], rec["N_d"], rec["nbar"]
        fs_ncri = rec["fs_ncri"]
        wp0, wm0 = rec["cp_bdg"] * k1, rec["cm_bdg"] * k1
        N_snap, M = frames.shape
        M_ccd = M // N_bin
        dx_ccd = dx * N_bin
        x_ccd = np.arange(M_ccd) * dx_ccd

        def _bin_ccd(arr):
            ar = np.roll(arr, 1, axis=-1)
            return ar.reshape(*arr.shape[:-1], M_ccd, N_bin).mean(axis=-1)

        frames_ccd = _bin_ccd(frames)
        n0_ccd = _bin_ccd(n0)
        V_ext_ccd = _bin_ccd(V_ext)
        n1_ccd = float(np.real(np.mean(n0_ccd * np.exp(-1j * q0 * x_ccd))))
        V_k1_ccd = float(np.real(np.mean(V_ext_ccd * np.exp(-1j * k1 * x_ccd))))
        exp_mk1_ccd = np.exp(-1j * k1 * x_ccd)
        exp_pk_k1 = np.exp(-1j * k1 * x_eq_peaks)

        km_c = 2.0 * np.pi * np.fft.rfftfreq(M_ccd, d=dx_ccd)
        wt_c = np.full(len(km_c), 2.0)
        wt_c[0] = wt_c[-1] = 1.0
        act_c = km_c <= 3.5 * q0
        km_ca, wt_ca = km_c[act_c], wt_c[act_c]
        E_eq_ca = np.exp(1j * np.outer(x_eq_peaks, km_ca))
        idx_eq_c = np.round(x_eq_peaks / dx_ccd).astype(int) % M_ccd
        offs_c = np.arange(-1, 2)
        win_c = (idx_eq_c[:, None] + offs_c[None, :]) % M_ccd
        row_ix = np.arange(N_snap)[:, None]

        def _eval_ccd(fr_n):
            rho_t = np.real(((fr_n - n0_ccd[None, :]) @ exp_mk1_ccd) / (M_ccd * nbar))
            nf = np.fft.fft(fr_n, axis=1) / M_ccd
            w_br = np.real(1j * k1 * (nf[:, N_d + 1] - nf[:, -N_d + 1]) / (-2j * q0 * n1_ccd))

            nfr = (np.fft.rfft(fr_n, axis=1) / M_ccd)[:, act_c]
            c1 = nfr * (wt_ca * (1j * km_ca))[None, :]
            c2 = nfr * (wt_ca * (-(km_ca**2)))[None, :]
            fp1, fpp1 = np.real(c1 @ E_eq_ca.T), np.real(c2 @ E_eq_ca.T)
            u_lp = np.clip(np.where(fpp1 < -1e-3, -fp1 / fpp1, 0.0), -0.25 * d0, 0.25 * d0)
            E2 = np.exp(1j * (x_eq_peaks[None, :] + u_lp)[:, :, None] * km_ca[None, None, :])
            fp2 = np.real(np.einsum("sf,sdf->sd", c1, E2))
            fpp2 = np.real(np.einsum("sf,sdf->sd", c2, E2))
            u_lp = u_lp + np.clip(np.where(fpp2 < -1e-3, -fp2 / fpp2, 0.0), -0.1 * d0, 0.1 * d0)
            w_lp = np.real(1j * k1 * (u_lp @ exp_pk_k1) / N_d)

            vals = fr_n[:, win_c]
            bi = (idx_eq_c[None, :] + offs_c[np.argmax(vals, axis=2)]) % M_ccd
            ym = fr_n[row_ix, (bi - 1) % M_ccd]
            y0 = fr_n[row_ix, bi]
            yp = fr_n[row_ix, (bi + 1) % M_ccd]
            den = ym - 2.0 * y0 + yp
            delta = np.clip(np.where(np.abs(den) > 1e-12, 0.5 * (ym - yp) / den, 0.0), -0.5, 0.5)
            u_p = ((((bi + delta) * dx_ccd) % L) - x_eq_peaks[None, :] + 0.5 * L) % L - 0.5 * L
            w_par = np.real(1j * k1 * (u_p @ exp_pk_k1) / N_d)

            chi_1s = -rho_t[0] / V_k1_ccd
            ck_1s = np.sqrt(1.0 / chi_1s) if chi_1s > 0 else np.nan

            def _inv(fit_res, ck_ov=None):
                if fit_res is None:
                    return np.nan
                wp, wm, ap, am, _, bm, _, _ = fit_res
                cp, cm = wp / k1, wm / k1
                if ck_ov is None:
                    chi_tr = -(ap + am) / V_k1_ccd
                    ck = np.sqrt(1.0 / chi_tr) if chi_tr > 0 else np.nan
                else:
                    ck = ck_ov
                if not (np.isfinite(ck) and cm < ck < cp):
                    return np.nan
                Rm = bm / am
                c0 = cp * cm / ck
                Lam = (cp**2 - ck**2) * (ck**2 - cm**2) / (cp**2 * cm**2)
                eta = (1.0 + Rm) * (1.0 - cm**2 / c0**2) - 1.0
                return float((1.0 + eta) ** 2 / ((1.0 + eta) ** 2 + Lam))

            r_br = _fit_2cos_fast(ts, rho_t, w_br, wp0, wm0, tol=1e-6)
            r_lp = _fit_2cos_fast(ts, rho_t, w_lp, wp0, wm0, tol=1e-6)
            r_pa = _fit_2cos_fast(ts, rho_t, w_par, wp0, wm0, tol=1e-6)
            return _inv(r_br), _inv(r_lp), _inv(r_pa), _inv(r_br, ck_ov=ck_1s)

        # Apples-to-apples 24px noiseless traj-ck reference for Bragg and Raw-3pt binning shift
        exp_mk1_24 = np.exp(-1j * k1 * rec["x"])
        V_k1_24 = float(np.real(np.mean(V_ext * exp_mk1_24)))
        n1_24 = float(np.real(np.mean(n0 * np.exp(-1j * q0 * rec["x"]))))
        rho_24 = np.real(((frames - n0[None, :]) @ exp_mk1_24) / (M * nbar))
        nf_24 = np.fft.fft(frames, axis=1) / M
        w_br_24 = np.real(1j * k1 * (nf_24[:, N_d + 1] - nf_24[:, -N_d + 1]) / (-2j * q0 * n1_24))
        idx_24 = np.round(x_eq_peaks / dx).astype(int) % M
        offs_24 = np.arange(-2, 3)
        win_24 = (idx_24[:, None] + offs_24[None, :]) % M
        bi_24 = (idx_24[None, :] + offs_24[np.argmax(frames[:, win_24], axis=2)]) % M
        ym24, y024, yp24 = frames[row_ix, (bi_24 - 1) % M], frames[row_ix, bi_24], frames[row_ix, (bi_24 + 1) % M]
        d24 = np.clip(0.5 * (ym24 - yp24) / (ym24 - 2.0 * y024 + yp24), -0.5, 0.5)
        u_24 = ((((bi_24 + d24) * dx) % L) - x_eq_peaks[None, :] + 0.5 * L) % L - 0.5 * L
        w_pa_24 = np.real(1j * k1 * (u_24 @ exp_pk_k1) / N_d)

        def _inv_ref(fit_r):
            wp, wm, ap, am, _, bm, _, _ = fit_r
            cp, cm = wp / k1, wm / k1
            ck = np.sqrt(-V_k1_24 / (ap + am))
            c0 = cp * cm / ck
            Lam = (cp**2 - ck**2) * (ck**2 - cm**2) / (cp**2 * cm**2)
            eta = (1.0 + bm / am) * (1.0 - cm**2 / c0**2) - 1.0
            return float((1.0 + eta) ** 2 / ((1.0 + eta) ** 2 + Lam))

        fb0_24 = _inv_ref(_fit_2cos_fast(ts, rho_24, w_br_24, wp0, wm0, tol=1e-8))
        fp0_24 = _inv_ref(_fit_2cos_fast(ts, rho_24, w_pa_24, wp0, wm0, tol=1e-8))

        fb0, fl0, fp0, _ = _eval_ccd(frames_ccd)
        bin_shift_br = 100.0 * (fb0 / fb0_24 - 1.0)
        bin_shift_raw = 100.0 * (fp0 / fp0_24 - 1.0)
        assert abs(bin_shift_br) < 0.5
        assert abs(bin_shift_raw) > 15.0

        print(f"    a_s={a_s:.1f} a_0 (true NCRI={fs_ncri:.5f}): 0%-noise 8px CCD shift vs 24px: "
              f"Bragg={fb0:.5f} ({bin_shift_br:+.2f}%), LP={fl0:.5f}, Raw-3pt={fp0:.5f} ({bin_shift_raw:+.2f}%)")
        print(f"      {'sig%':>5} | {'Bragg(traj ck) RMSE%':>22} | {'LP-Peak(traj) RMSE%':>21} | "
              f"{'Raw-3pt(traj) RMSE%':>21} | {'Bragg(1-shot ck) RMSE%':>24} | {'Traj Gain':>9}")

        noise_wt = np.sqrt(0.5 + 0.5 * np.maximum(frames_ccd, 0.0) / nbar)
        for sig_pct in (0.5, 1.0, 2.0, 5.0):
            sig = (sig_pct / 100.0) * nbar
            arr = np.empty((n_trials, 4))
            for ti in range(n_trials):
                fr_n = frames_ccd + rng.normal(0.0, 1.0, size=frames_ccd.shape) * (sig * noise_wt)
                arr[ti, :] = _eval_ccd(fr_n)

            def _fmt(col):
                v_col = arr[:, col]
                ok = np.isfinite(v_col)
                fr = 100.0 * float(np.mean(ok))
                r = 100.0 * float(np.sqrt(np.mean((v_col[ok] - fs_ncri) ** 2))) / fs_ncri
                return r, fr, f"{r:6.2f}% ({fr:3.0f}% ok)"

            rb, fb_ok, sb = _fmt(0)
            rl, _, sl = _fmt(1)
            rp, _, sp = _fmt(2)
            r1, f1_ok, s1 = _fmt(3)
            gain = r1 / rb
            if sig_pct <= 2.0:
                assert fb_ok == 100.0
                assert rb < rp * 0.70
                assert gain > 2.8
            if sig_pct == 2.0:
                assert f1_ok < 85.0
            print(f"      {sig_pct:4.1f}% | {sb:>22} | {sl:>21} | {sp:>21} | {s1:>24} | {gain:7.2f}x")

    print("  [PASS] Block 12 passed.\n")


if __name__ == "__main__":
    t0 = time.time()
    verify_algebraic_theorems()
    saved_1d = verify_1d_benchmark()
    verify_2d_benchmarks()
    verify_finite_T_theorem(saved_1d)
    verify_annular_ring_comparison(saved_1d)
    verify_trapped_supersolid(saved_1d)
    saved_rt_frames = verify_rt_sound_experiment(saved_1d)
    verify_2d_trapped_magic()
    verify_block12_2d_rt_and_noise(saved_rt_frames)
    elapsed = time.time() - t0
    print("=" * 88)
    print(f"ALL 12 VERIFICATION BLOCKS PASSED SUCCESSFULLY in {elapsed:.1f} s (exit 0).")
    print("=" * 88)
