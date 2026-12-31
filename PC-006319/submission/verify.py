#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-006319 (PC-6319):
"Contribution of sling events to collision speeds of settling cloud droplets"

Uses ONLY Python standard library, numpy, and scipy. Zero network calls, zero external files.
Strictly separates:
  - Part I:   Mathematically proved theorems (Theorems 1A, 1B, 1C, 2, 3) verified numerically.
  - Part II:  Six indirect/ancillary DNS benchmark comparisons (explicitly noting that NONE
              of these six benchmarks directly measures the isolated sling share of the
              contact inward relative speed for settling droplets).
  - Part III: Untested model estimates for warm-rain onset phase diagrams, full Low-Base-High
              uncertainty bands across ALL regime boundaries, K62 parcel intermittency bands,
              and one-at-a-time sensitivity audit of ALL closure constants.
"""

import time
import numpy as np
from scipy.integrate import quad, dblquad, solve_ivp
from scipy.special import erf, erfc
from scipy.optimize import brentq

t0_global = time.perf_counter()

# Precomputed quadrature nodes (deterministic, zero external state)
_MU_GL, _W_GL = np.polynomial.legendre.leggauss(24)
_MU_GL = 0.5 * (_MU_GL + 1.0)
_W_GL = 0.5 * _W_GL
_X_LAG, _W_LAG = np.polynomial.laguerre.laggauss(24)

# Warm cloud air/water physical constants (Grabowski & Wang 2013)
NU_AIR = 1.6e-5        # m^2/s (air kinematic viscosity at ~10 C, ~850-900 hPa)
RHO_RATIO = 833.0      # rho_water / rho_air
G_ACC = 9.81           # m/s^2
C2_KOLM = 2.13         # universal Kolmogorov second-order longitudinal constant
R_STAR = (15.0 * C2_KOLM) ** 0.75  # Batchelor crossover scale = 13.385 eta

# Batge, Fouxon & Wilczek (2023) PRL 131, 054001 Eq. (S22) DNS-fitted constants (Fr = inf)
# Published +/-1 sigma errors (SI Sec. S3): b=2.55+/-0.04, mu0=-0.006+/-0.005,
# Hpp=18.6+/-0.8, a0=0.41+/-0.01, beta=0.022+/-0.003, delta=1.30+/-0.05, gamma=8.8+/-1.2
BFW_B = 2.55
BFW_MU0 = -0.006
BFW_HPP = 18.6
BFW_A0 = 0.41
BFW_BETA = 0.022
BFW_DELTA = 1.30
BFW_GAMMA = 8.8


def cloud_params(r_um, eps_cgs):
    """Map droplet radius r [um] and dissipation eps [cm^2/s^3] to dimensionless groups."""
    r = r_um * 1e-6
    eps = eps_cgs * 1e-4
    tau = (2.0 / 9.0) * RHO_RATIO * (r ** 2) / NU_AIR
    tau_eta = np.sqrt(NU_AIR / eps)
    eta = (NU_AIR ** 3 / eps) ** 0.25
    u_eta = (NU_AIR * eps) ** 0.25
    a_eta = (eps ** 3 / NU_AIR) ** 0.25
    St = tau / tau_eta
    Fr = a_eta / G_ACC
    Sv = St / Fr
    Fp = (tau ** 3) * (G_ACC ** 2) / NU_AIR
    return tau, St, Fr, Sv, Fp, eta * 1e6, u_eta * 1e2, tau_eta, r / eta


# ==============================================================================
# PART I: MATHEMATICALLY PROVED THEOREMS (THEOREMS 1, 2, 3)
# ==============================================================================
print("=" * 78)
print("PART I: VERIFICATION OF MATHEMATICALLY PROVED THEOREMS")
print("=" * 78)

# ------------------------------------------------------------------------------
# THEOREM 1A: 4-Way Decomposition & Axisymmetric/Isotropic Spherical Flux Integral
# ------------------------------------------------------------------------------
print("\n[Theorem 1A] Closed-form isotropic & axisymmetric Gaussian+settling flux:")


def S_axisym_quad(sig_perp, sig_par, dW):
    """Inward flux S_{-par} = (1/2) <|w_r|> for w ~ N(-dW e_3, diag(s_p^2, s_p^2, s_z^2))."""
    dW = abs(dW)
    if sig_perp == 0.0 and sig_par == 0.0:
        return 0.25 * dW

    def integrand(mu):
        s = np.sqrt(sig_perp ** 2 * (1.0 - mu ** 2) + sig_par ** 2 * mu ** 2)
        if s < 1e-15:
            return dW * mu
        x = dW * mu / (np.sqrt(2.0) * s)
        return s * np.sqrt(2.0 / np.pi) * np.exp(-x ** 2) + dW * mu * erf(x)

    val, _ = quad(integrand, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
    return 0.5 * val


def S_iso_closed(sig, dW):
    """Closed-form spherical flux for isotropic Gaussian + vertical settling drift."""
    dW = abs(dW)
    if dW == 0.0:
        return sig / np.sqrt(2.0 * np.pi)
    if sig == 0.0:
        return 0.25 * dW
    a = dW / (np.sqrt(2.0) * sig)
    return (sig / np.sqrt(2.0)) * ((0.5 * a + 0.25 / a) * erf(a) + np.exp(-a ** 2) / (2.0 * np.sqrt(np.pi)))


max_iso_err = 0.0
for sig, dW in [(1.0, 0.0), (1.0, 0.1), (1.0, 1.0), (1.0, 3.0), (1.0, 10.0), (0.2, 5.0)]:
    q_val = S_axisym_quad(sig, sig, dW)
    c_val = S_iso_closed(sig, dW)
    max_iso_err = max(max_iso_err, abs(q_val - c_val))
assert max_iso_err < 1e-13, f"Isotropic closed-form error {max_iso_err}"

sig_p_t, sig_z_t = 2.0, 1.0
k_ecc = np.sqrt(1.0 - (sig_z_t / sig_p_t) ** 2)
S_oblate_closed = (sig_p_t / np.sqrt(2.0 * np.pi)) * 0.5 * (np.sqrt(1.0 - k_ecc ** 2) + np.arcsin(k_ecc) / k_ecc)
S_oblate_quad = S_axisym_quad(sig_p_t, sig_z_t, 0.0)
assert abs(S_oblate_closed - S_oblate_quad) < 1e-13

err_hi = abs(S_iso_closed(0.2, 5.0) - (0.25 * 5.0 + 0.2 ** 2 / (4.0 * 5.0)))
assert err_hi < 1e-14
print(f"  Max quadrature-vs-closed-form error (6 isotropic cases): {max_iso_err:.2e}")
print(f"  Oblate closed-form (sig_perp=2, sig_par=1, dW=0): {S_oblate_closed:.12f} (err {abs(S_oblate_closed-S_oblate_quad):.2e})")
print(f"  Large-drift expansion error at dW/sig=25: {err_hi:.2e}")

# ------------------------------------------------------------------------------
# THEOREM 1B: Exact k_3=0 Spectral Projection, Fouxon (2022) Eq. (70) Correction,
#             Spherical Harmonic Ratios (C_2^0/C_0^0, C_4^0/C_0^0), & Strain Ratios
# ------------------------------------------------------------------------------
print("\n[Theorem 1B] Exact k_3=0 spectral projection, Fouxon (2022) Eq. (70) correction, & strain ratios:")
phis = np.linspace(0.0, 2.0 * np.pi, 10000, endpoint=False)
n_vec = np.stack([np.cos(phis), np.sin(phis), np.zeros_like(phis)], axis=-1)
T_k30 = np.zeros((3, 3, 3, 3))
for i in range(3):
    for j in range(3):
        for k in range(3):
            for l in range(3):
                T_k30[i, j, k, l] = np.mean(n_vec[:, j] * n_vec[:, l] * ((1.0 if i == k else 0.0) - n_vec[:, i] * n_vec[:, k]))

max_vert_deriv = max(np.max(np.abs(T_k30[:, 2, :, :])), np.max(np.abs(T_k30[:, :, :, 2])))
assert max_vert_deriv < 1e-15
for i in range(2):
    for j in range(2):
        for k in range(2):
            for l in range(2):
                expected = 3 * (i == k) * (j == l) - (i == j) * (k == l) - (i == l) * (j == k)
                assert abs(8.0 * T_k30[i, j, k, l] - expected) < 1e-13
assert abs(8.0 * T_k30[2, 0, 2, 0] - 4.0) < 1e-13
assert abs(8.0 * T_k30[2, 1, 2, 1] - 4.0) < 1e-13
assert abs(8.0 * T_k30[0, 0, 2, 0]) < 1e-15


def T_strain(i, j, k, l):
    return 0.25 * (T_k30[i, j, k, l] + T_k30[j, i, k, l] + T_k30[i, j, l, k] + T_k30[j, i, l, k])


base_L = T_strain(0, 0, 0, 0) / (1.0 / 15.0)
L_ratios = {
    "S33S33": (T_strain(2, 2, 2, 2) / (1.0 / 15.0)) / base_L,
    "S11S33": (T_strain(0, 0, 2, 2) / (-1.0 / 30.0)) / base_L,
    "S11S11": 1.0,
    "S12S12": (T_strain(0, 1, 0, 1) / (1.0 / 20.0)) / base_L,
    "S13S13": (T_strain(0, 2, 0, 2) / (1.0 / 20.0)) / base_L,
    "S11S22": (T_strain(0, 0, 1, 1) / (-1.0 / 30.0)) / base_L,
}
assert abs(L_ratios["S33S33"] - 0.0) < 1e-14
assert abs(L_ratios["S11S33"] - 0.0) < 1e-14
assert abs(L_ratios["S12S12"] - 4.0 / 3.0) < 1e-13
assert abs(L_ratios["S13S13"] - 4.0 / 3.0) < 1e-13
assert abs(L_ratios["S11S22"] - 2.0) < 1e-13
sum_TS = sum(T_strain(i, j, i, j) for i in range(3) for j in range(3))
assert abs(8.0 * sum_TS - 8.0) < 1e-13  # Exact L^(3)_SS / eta = 8 * c_0

f_exact_ang = lambda mu: np.sqrt((1.0 - mu ** 2) * (1.0 + 3.0 * mu ** 2))
f_foux_ang = lambda mu: 1.0 - mu ** 2
P2 = lambda mu: 0.5 * (3.0 * mu ** 2 - 1.0)
P4 = lambda mu: (35.0 * mu ** 4 - 30.0 * mu ** 2 + 3.0) / 8.0
I_exact, _ = quad(f_exact_ang, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
I_foux = 2.0 / 3.0
boost_foux = I_exact / I_foux
C20_exact = np.sqrt(5.0) * quad(lambda m: P2(m) * f_exact_ang(m), 0.0, 1.0, epsabs=1e-13)[0] / I_exact
C20_foux = np.sqrt(5.0) * quad(lambda m: P2(m) * f_foux_ang(m), 0.0, 1.0, epsabs=1e-13)[0] / I_foux
C40_exact = np.sqrt(9.0) * quad(lambda m: P4(m) * f_exact_ang(m), 0.0, 1.0, epsabs=1e-13)[0] / I_exact
C40_foux = np.sqrt(9.0) * quad(lambda m: P4(m) * f_foux_ang(m), 0.0, 1.0, epsabs=1e-13)[0] / I_foux
theta_peak_deg = np.degrees(np.arccos(1.0 / np.sqrt(3.0)))
peak_ratio = (2.0 / np.sqrt(3.0)) / I_exact
eq_ratio = 1.0 / I_exact
assert abs(C20_foux - (-1.0 / np.sqrt(5.0))) < 1e-13
assert abs(C40_foux) < 1e-13
assert abs(boost_foux - 1.52620917) < 1e-6
assert abs(C20_exact - (-0.106871)) < 1e-5
assert abs(C40_exact - (-0.134196)) < 1e-5

print(f"  Vertical-derivative diffusion max|T_i3kl, T_ijk3| = {max_vert_deriv:.2e} (exact 0)")
print(f"  Horizontal-gradient vertical-velocity 8*T_3131 = {8.0*T_k30[2,0,2,0]:.6f} (exact 4; 4x larger than 8*T_1111=1)")
print(f"  Exact strain-timescale ratios: S33={L_ratios['S33S33']:.1f}, S11S33={L_ratios['S11S33']:.1f}, "
      f"S11={L_ratios['S11S11']:.1f}, S12={L_ratios['S12S12']:.4f}, S13={L_ratios['S13S13']:.4f}, S11S22={L_ratios['S11S22']:.1f}")
print(f"  Exact total scalar strain lengthscale: L^(3)_SS / eta = {8.0*sum_TS:.6f} * c_0")
print(f"  Exact smooth-flow boost over Fouxon (2022) Eq. (70): I_exact/I_foux = {boost_foux:.6f} (+{100*(boost_foux-1):.2f}%)")
print(f"  Exact quadrupole C_2^0/C_0^0: exact k3=0 = {C20_exact:+.5f} vs Fouxon = {C20_foux:+.5f} [Ireland DNS St=3: -0.100]")
print(f"  Exact hexadecapole C_4^0/C_0^0: exact k3=0 = {C40_exact:+.5f} vs Fouxon = {C40_foux:+.5f} [Ireland DNS St=3: -0.065..-0.085]")
print(f"  Exact angular peak at theta = {theta_peak_deg:.2f} deg (f/I = {peak_ratio:.4f} vs equator {eq_ratio:.4f})")

# ------------------------------------------------------------------------------
# THEOREM 1C: Exact 1D Structure-Function Reduction
# ------------------------------------------------------------------------------
print("\n[Theorem 1C] Exact 1D reduction of bidisperse linear-filter structure-function double integral:")


def D_LL_batch(r):
    return (r ** 2 / 15.0) * (1.0 + (r / R_STAR) ** 2) ** (-2.0 / 3.0)


def D_NN_batch(r):
    q = (r / R_STAR) ** 2
    return D_LL_batch(r) * (2.0 - (2.0 / 3.0) * q / (1.0 + q))


t1_chk, t2_chk, v_chk = 0.7, 0.3, 4.0
K12 = lambda s: (1.0 / t2_chk) * np.exp(-s / t2_chk) - (1.0 / t1_chk) * np.exp(-s / t1_chk)
val_2d, _ = dblquad(lambda sp, s: -0.5 * K12(s) * K12(sp) * D_LL_batch(v_chk * abs(s - sp)),
                    0.0, 12.0, lambda s: 0.0, lambda s: 12.0, epsabs=1e-8, epsrel=1e-8)
val_1d = ((t1_chk - t2_chk) / (2.0 * (t1_chk + t2_chk))) * quad(
    lambda x: np.exp(-x) * (D_LL_batch(v_chk * t1_chk * x) - D_LL_batch(v_chk * t2_chk * x)),
    0.0, np.inf, epsabs=1e-11, epsrel=1e-11)[0]
assert abs(val_2d - val_1d) / val_1d < 1e-6
print(f"  2D double integral = {val_2d:.9f}, exact 1D reduction = {val_1d:.9f} (rel diff {abs(val_2d-val_1d)/val_1d:.2e})")


# ------------------------------------------------------------------------------
# THEOREM 2: Exact 3D-to-2D Fast-Settling Caustic Reduction & Exact 2D Instanton
#            Action S_2D = 1/3 (verified via positive-det QR SDE)
# ------------------------------------------------------------------------------
print("\n[Theorem 2] 3D-to-2D Fast-Settling Caustic Reduction & 2D Horizontal Riccati Rate:")

rng_alg = np.random.default_rng(1)
P_2 = rng_alg.standard_normal((2, 2))
p_3 = rng_alg.standard_normal((1, 2))
P_3 = np.block([[P_2, np.zeros((2, 1))], [p_3, np.zeros((1, 1))]])
eig_3 = np.sort_complex(np.linalg.eigvals(P_3))
eig_2 = np.sort_complex(np.concatenate([np.linalg.eigvals(P_2), [0.0]]))
assert np.max(np.abs(eig_3 - eig_2)) < 1e-14
print(f"  Exact 3x3 block lower-triangular eigenvalue decoupling residual: {np.max(np.abs(eig_3-eig_2)):.2e}")


def J_1D_exact(D):
    """Exact 1D Wilkinson-Mehlig / Halperin caustic rate for dz/ds = -z - z^2 + sqrt(D) xi(s)."""
    if D <= 1e-4:
        return 0.0
    if D < 0.025:
        return (1.0 / (2.0 * np.pi)) * np.exp(-1.0 / (3.0 * D))
    val, _ = quad(lambda t: 2.0 * np.exp((0.5 * t ** 2 - t ** 6 / 6.0 - 1.0 / 3.0) / D),
                  0.0, 5.0, epsabs=1e-11, epsrel=1e-11)
    return np.exp(-1.0 / (3.0 * D)) / (np.sqrt(2.0 * np.pi / D) * val)


def Phi_2D_approx(D):
    """Smooth numerical fit to QR-SDE solution of Theorem 2 2D horizontal Riccati rate."""
    if D <= 1e-4:
        return 0.0
    return (1.45 ** 3.5 + (0.74 / np.sqrt(D)) ** 3.5) ** (1.0 / 3.5) * J_1D_exact(D)


def simulate_2d_riccati_qr(D_vals, T_total=350.0, dt=0.005, n_ens=192, w_scale=1.0, seed=42):
    """Positive-determinant QR-stabilized SDE solver for 2x2 horizontal Riccati system."""
    rng = np.random.default_rng(seed)
    n_steps = int(T_total / dt)
    n_warm = int(25.0 / dt)
    sqrt_dt = np.sqrt(dt)
    e_dt = np.exp(-dt)
    e_hdt = np.exp(-0.5 * dt)
    out = []
    for D in D_vals:
        X = np.broadcast_to(np.eye(2), (n_ens, 2, 2)).copy()
        V = np.zeros((n_ens, 2, 2))
        prev_sign = np.ones(n_ens)
        caustics = np.zeros(n_ens, dtype=np.int64)
        sD = np.sqrt(D)
        s2D = np.sqrt(2.0 * D) * w_scale
        for step in range(n_warm + n_steps):
            a = sD * sqrt_dt * rng.standard_normal(n_ens)
            b = sD * sqrt_dt * rng.standard_normal(n_ens)
            w = s2D * sqrt_dt * rng.standard_normal(n_ens)
            Xh = X + 0.5 * dt * V
            dV0 = a[:, None] * Xh[:, 0, :] + (b + w)[:, None] * Xh[:, 1, :]
            dV1 = (b - w)[:, None] * Xh[:, 0, :] - a[:, None] * Xh[:, 1, :]
            V = e_dt * V + e_hdt * np.stack([dV0, dV1], axis=1)
            X = Xh + 0.5 * dt * V
            det = X[:, 0, 0] * X[:, 1, 1] - X[:, 0, 1] * X[:, 1, 0]
            sign = np.where(det >= 0.0, 1.0, -1.0)
            if step >= n_warm:
                caustics += (sign != prev_sign)
            prev_sign = sign
            if (step % 20) == 19:
                r00 = np.sqrt(X[:, 0, 0] ** 2 + X[:, 1, 0] ** 2) + 1e-300
                q00 = X[:, 0, 0] / r00
                q10 = X[:, 1, 0] / r00
                r01 = q00 * X[:, 0, 1] + q10 * X[:, 1, 1]
                u0 = X[:, 0, 1] - r01 * q00
                u1 = X[:, 1, 1] - r01 * q10
                r11 = np.sqrt(u0 ** 2 + u1 ** 2) + 1e-300
                ok = r11 > 1e-6 * r00
                if np.any(ok):
                    inv00 = 1.0 / r00[ok]
                    inv11 = 1.0 / r11[ok]
                    inv01 = -r01[ok] * inv00 * inv11
                    Vo = V[ok]
                    X[ok, 0, 0] = q00[ok]
                    X[ok, 1, 0] = q10[ok]
                    X[ok, 0, 1] = u0[ok] * inv11
                    X[ok, 1, 1] = u1[ok] * inv11
                    V[ok, 0, 0] = Vo[:, 0, 0] * inv00
                    V[ok, 1, 0] = Vo[:, 1, 0] * inv00
                    V[ok, 0, 1] = Vo[:, 0, 0] * inv01 + Vo[:, 0, 1] * inv11
                    V[ok, 1, 1] = Vo[:, 1, 0] * inv01 + Vo[:, 1, 1] * inv11
        rate = float(np.mean(caustics) / T_total)
        err = float(np.std(caustics) / (np.sqrt(n_ens) * T_total))
        out.append((D, rate, err))
    return out


t_sde = time.perf_counter()
D_test = [0.10, 0.12, 0.15, 0.20, 0.40, 0.60, 1.00, 2.00]
sde_res = simulate_2d_riccati_qr(D_test, T_total=350.0, dt=0.005, n_ens=192, w_scale=1.0, seed=123)
sde_now = simulate_2d_riccati_qr([0.20], T_total=350.0, dt=0.005, n_ens=192, w_scale=0.0, seed=999)[0][1]
print(f"  QR-stabilized 2D horizontal Riccati SDE ({time.perf_counter()-t_sde:.1f}s):")
print(f"  {'D=c0*Fr':>7s} | {'Phi_2D(SDE)':>11s} {'+/-err':>8s} | {'J_1D_exact':>10s} | {'Phi/J_1D':>8s} | {'sqrt(D)*Phi/J1D':>15s} | {'Fit_err':>7s}")
max_fit_err = 0.0
for D, r, e in sde_res:
    j1 = J_1D_exact(D)
    pf = Phi_2D_approx(D)
    fe = (pf - r) / r
    max_fit_err = max(max_fit_err, abs(fe))
    print(f"  {D:7.2f} | {r:11.4e} {e:8.1e} | {j1:10.4e} | {r/j1:8.3f} | {np.sqrt(D)*r/j1:15.4f} | {fe:+7.2%}")

Ds_lo = np.array([x[0] for x in sde_res[:4]])
Rs_lo = np.array([x[1] for x in sde_res[:4]])
slope_S, _ = np.polyfit(1.0 / Ds_lo, np.log(np.sqrt(Ds_lo) * Rs_lo), 1)
S_2D_measured = -slope_S
assert abs(S_2D_measured - 1.0 / 3.0) < 0.03, f"Measured S_2D = {S_2D_measured} far from 1/3"
assert max_fit_err < 0.06, f"Phi_2D fit error {max_fit_err}"
assert sde_now > 2.2 * sde_res[3][1], "Vorticity must suppress 2D caustic prefactor"
print(f"  Measured small-D instanton action S_2D (with Goldstone sqrt(D)): {S_2D_measured:.4f} [exact theorem: 1/3 = 0.3333]")
print(f"  Vorticity ablation at D=0.20: full (w=1) = {sde_res[3][1]:.4e}, zero-vorticity (w=0) = {sde_now:.4e} ({sde_now/sde_res[3][1]:.2f}x)")


# ------------------------------------------------------------------------------
# THEOREM 3: Tilted Localized Viscous Strain-Sheet Cutoff & Ballistic Theorem
# ------------------------------------------------------------------------------
print("\n[Theorem 3] Tilted Localized Viscous Strain-Sheet Caustic Cutoff & Ballistic Theorem:")


def check_sheet_caustic(alpha, beta, xi0=-6.0, v0_mode="terminal", profile="gauss"):
    G = np.sqrt(beta / alpha) if beta > 0 else 0.0
    if profile == "gauss":
        phi = lambda x: x * np.exp(-0.5 * x * x)
        dphi = lambda x: (1.0 - x * x) * np.exp(-0.5 * x * x)
    else:
        phi = lambda x: np.tanh(x)
        dphi = lambda x: 1.0 / (np.cosh(x) ** 2)
    v0 = alpha * (G - phi(xi0)) if v0_mode == "terminal" else alpha * G

    def rhs(s, y):
        xi, v, J, dJ = y
        return [v, -v - alpha * phi(xi) + alpha * G, dJ, -dJ - alpha * dphi(xi) * J]

    def ev_zero(s, y):
        return y[2]
    ev_zero.terminal = True
    ev_zero.direction = -1

    s_max = max(45.0, 22.0 / max(alpha * G, 0.15))
    sol = solve_ivp(rhs, (0.0, s_max), [xi0, v0, 1.0, 0.0], events=ev_zero,
                    rtol=1e-9, atol=1e-11, max_step=0.05)
    return len(sol.t_events[0]) > 0, float(np.min(sol.y[2]))


phi_g = lambda x: x * np.exp(-0.5 * x * x)
dphi_g = lambda x: (1.0 - x * x) * np.exp(-0.5 * x * x)
errs_ball = []
for alpha_b in [100.0, 400.0, 1600.0]:
    beta_b = 1.0
    G_b = np.sqrt(beta_b / alpha_b)
    xi0_b = -6.5
    v0_b = alpha_b * (G_b - phi_g(xi0_b))
    s_end = 13.0 / v0_b
    sol_b = solve_ivp(lambda s, y: [y[1], -y[1] - alpha_b * phi_g(y[0]) + alpha_b * G_b,
                                    y[3], -y[3] - alpha_b * dphi_g(y[0]) * y[2]],
                      (0.0, s_end), [xi0_b, v0_b, 1.0, 0.0], rtol=1e-10, atol=1e-12, max_step=s_end / 400.0)
    J_ex = np.sqrt(1.0 + (2.0 / beta_b) * np.exp(-0.5 * sol_b.y[0] ** 2))
    rel_e = float(np.max(np.abs(sol_b.y[2] - J_ex) / J_ex))
    errs_ball.append(rel_e)
    assert np.min(sol_b.y[2]) > 0.75
assert errs_ball[1] < 0.6 * errs_ball[0] and errs_ball[2] < 0.6 * errs_ball[1]
print(f"  Ballistic Jacobian convergence to sqrt(1+(2/beta)e^(-xi^2/2)) at beta=1 (alpha=100,400,1600): "
      f"{errs_ball[0]:.3e} -> {errs_ball[1]:.3e} -> {errs_ball[2]:.3e} (ratio {errs_ball[0]/errs_ball[1]:.2f}, {errs_ball[1]/errs_ball[2]:.2f}; exact 2.00)")

BETA_BRACKETS = [
    (0.05, (0.28, 0.38), None),
    (0.10, (0.35, 0.46), None),
    (0.20, (0.50, 0.65), None),
    (0.30, (0.74, 0.92), None),
    (0.40, (1.15, 1.40), (42.0, 54.0)),
    (0.45, (1.55, 1.85), (24.0, 32.0)),
    (0.50, (2.30, 2.75), (12.0, 17.0)),
    (0.52, (3.00, 3.55), (8.5, 12.5)),
]
BETA_GRID_LIST = [x[0] for x in BETA_BRACKETS]
AMIN_EXACT = [0.250]
print("  Localized Gaussian strain sheet caustic windows [alpha_min, alpha_max] vs beta = F_p cos^2(psi) / c_l^2:")
for b_val, (lo, hi), up_br in BETA_BRACKETS:
    assert not check_sheet_caustic(lo, b_val, -6.0, "terminal", "gauss")[0]
    assert check_sheet_caustic(hi, b_val, -6.0, "terminal", "gauss")[0]
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        if check_sheet_caustic(mid, b_val, -6.0, "terminal", "gauss")[0]:
            hi = mid
        else:
            lo = mid
    a_min = 0.5 * (lo + hi)
    AMIN_EXACT.append(a_min)
    if up_br is not None:
        lo_u, hi_u = up_br
        assert check_sheet_caustic(lo_u, b_val, -6.0, "terminal", "gauss")[0]
        assert not check_sheet_caustic(hi_u, b_val, -6.0, "terminal", "gauss")[0]
        for _ in range(12):
            mid = 0.5 * (lo_u + hi_u)
            if check_sheet_caustic(mid, b_val, -6.0, "terminal", "gauss")[0]:
                lo_u = mid
            else:
                hi_u = mid
        a_max_str = f"{0.5*(lo_u+hi_u):6.2f}"
    else:
        a_max_str = " >50.0"
    print(f"    beta={b_val:4.2f}: alpha_min={a_min:6.3f}, alpha_max={a_max_str}")

for b_no in [0.55, 0.70, 1.00, 2.00]:
    for a_t in [0.5, 1.5, 4.0, 8.0, 15.0, 40.0, 100.0]:
        c_flag, _ = check_sheet_caustic(a_t, b_no, -6.0, "terminal", "gauss")
        assert not c_flag, f"Unexpected caustic at beta={b_no}, alpha={a_t}"
print("  Verified NO caustic at any alpha in [0.5, 100] for beta in {0.55, 0.70, 1.00, 2.00} (saddle-node cutoff beta_crit ~ 0.531).")

for b_sud in [2.05, 3.0]:
    for a_t in [1.0, 5.0, 20.0, 60.0]:
        c_flag, _ = check_sheet_caustic(a_t, b_sud, 0.0, "still", "gauss")
        assert not c_flag
print("  Verified NO caustic for sudden in-sheet release above exact undamped ceiling beta_max = 2.0.")

BETA_GRID = np.array([0.00] + BETA_GRID_LIST + [0.531])
AMIN_GRID = np.array(AMIN_EXACT + [5.50])
BETA_CRIT = 0.531


# ==============================================================================
# PART II: 4-WAY CLOSURE MODEL & 6 INDIRECT/ANCILLARY DNS BENCHMARKS
# NOTE: None of [DNS-1]..[DNS-6] directly measures the isolated sling share
#       f_sling = Delta_S_sling / S_total for settling droplets!
# ==============================================================================
print("\n" + "=" * 78)
print("PART II: SIX INDIRECT/ANCILLARY DNS BENCHMARKS (NOT SETTLING SLING SHARE)")
print("=" * 78)


def F_bfw_1d(St, Re_l, bfw_shift=0.0, include_bg=False):
    if St <= 1e-6:
        return 0.0
    b = BFW_B - (0.04 * bfw_shift if include_bg else 0.0)
    a0 = BFW_A0 + 0.01 * bfw_shift
    Hpp = BFW_HPP - 0.8 * bfw_shift
    mu0 = BFW_MU0 + 0.005 * bfw_shift
    beta = BFW_BETA - 0.003 * bfw_shift
    delta = BFW_DELTA + 0.05 * bfw_shift
    gamma = BFW_GAMMA - (1.2 * bfw_shift if include_bg else 0.0)
    lnRe = np.log(Re_l)
    arg = np.sqrt(Hpp / (2.0 * lnRe)) * (np.log(Re_l ** beta / (4.0 * a0 * St)) - mu0 * lnRe)
    return (delta / (4.0 * b * np.sqrt(1.0 + gamma * St ** 2))) * erfc(arg)


def F_3d_corr(St, f3d_A=0.55, f3d_p=1.15, f3d_B=0.12):
    return 1.0 + f3d_A * (St ** f3d_p) / (1.0 + f3d_B * (St ** f3d_p))


def F_sling_channels(St, Fr, Re_l, c_ell=3.8, Lambda=4.0, c0_spec=1.55, bfw_shift=0.0,
                     include_bg=False, f3d_A=0.55, rg_cross=4.0, d_eff_k=7.5):
    F_nog = F_bfw_1d(St, Re_l, bfw_shift, include_bg) * F_3d_corr(St, f3d_A=f3d_A)
    if np.isinf(Fr):
        return F_nog, 0.0, F_nog, 1.0 / 3.0
    Fp = St ** 3 / (Fr ** 2)
    F_sh = 0.0
    mu2_wt = 0.0
    for mu, w in zip(_MU_GL, _W_GL):
        beta_eff = Fp * (mu ** 2 + (1.0 - mu ** 2) / (Lambda ** 2)) / (c_ell ** 2)
        if beta_eff < BETA_CRIT:
            am = float(np.interp(beta_eff, BETA_GRID, AMIN_GRID))
            St_eff = St / (4.0 * am)
            f_loc = F_bfw_1d(St_eff, Re_l, bfw_shift, include_bg) * F_3d_corr(St_eff, f3d_A=f3d_A)
            F_sh += w * f_loc
            mu2_wt += w * f_loc * (mu ** 2)
    r_g = St ** 2 / Fr
    w_fast = (r_g ** 2) / (r_g ** 2 + rg_cross ** 2)
    D_eff = (c0_spec * Fr) * (St ** 2) / (St ** 2 + d_eff_k * c0_spec * Fr)
    F_2d = w_fast * Phi_2D_approx(D_eff) / max(St, 1e-6)
    F_tot = min(F_nog, F_sh + F_2d)
    sc = F_tot / max(F_sh + F_2d, 1e-30)
    return F_sh * sc, F_2d * sc, F_tot, mu2_wt / max(F_sh + F_2d, 1e-30)


def rdf_c1_c0(St, Fr, c0_spec=1.55):
    c1_nog = 2.65 * (St ** 1.35) / (1.0 + 2.75 * (St ** 2.15))
    c0_nog = 1.0 + 11.5 * (St ** 1.35) / (1.0 + 0.85 * (St ** 2.05))
    if np.isinf(Fr):
        return c1_nog, c0_nog
    alpha_foux = (12.0 * c0_spec * Fr) / (1.0 + 0.9 * (12.0 * c0_spec * Fr))
    Sv = St / Fr
    w_g = (Sv ** 2) / (Sv ** 2 + 64.0)
    c1 = (1.0 - w_g) * c1_nog + w_g * min(alpha_foux, 0.68)
    c0_g = 1.0 + 8.0 * alpha_foux * (St / (0.6 + St))
    return c1, (1.0 - w_g) * c0_nog + w_g * c0_g


def rdf_monodisperse(r_eta, St, Fr, c0_spec=1.55):
    c1, c_pref = rdf_c1_c0(St, Fr, c0_spec)
    if r_eta >= 1.0:
        return 1.0 + (c_pref - 1.0) * np.exp(-(r_eta - 1.0) / 3.0)
    return max(1.0, c_pref * (r_eta ** (-c1)))


def rdf_bidisperse(r_eta, St1, St2, Fr, c0_spec=1.55, rdf_scale=1.0):
    if abs(St1 - St2) < 1e-12:
        g = rdf_monodisperse(r_eta, St1, Fr, c0_spec)
    else:
        g1 = rdf_monodisperse(r_eta, St1, Fr, c0_spec)
        g2 = rdf_monodisperse(r_eta, St2, Fr, c0_spec)
        theta = abs(St1 - St2) / (St1 + St2)
        rho = min(1.0, 0.77 * np.exp(-27.9 * theta) + 1.96 * np.exp(-4.67 * theta) * 0.5 * (1.0 + np.tanh(theta - 1.0)))
        g = 1.0 + rho * np.sqrt(max(0.0, g1 - 1.0) * max(0.0, g2 - 1.0))
    return max(1.0, 1.0 + rdf_scale * (g - 1.0))


def sigma_shear_sq(mu, R_eta, St1, St2, Fr, c0_spec=1.55, shear_Sv0=7.0):
    base = (R_eta ** 2) / 15.0
    if np.isinf(Fr):
        return base
    s2 = 1.0 - mu ** 2
    c2 = mu ** 2
    St_p = max(St1 * St2, 1e-12)
    Sv_g = np.sqrt(St_p) / Fr
    return base * (
        (c2 ** 2) / (1.0 + (Sv_g / shear_Sv0) ** 2)
        + (s2 ** 2) / (1.0 + 2.0 * St_p / (15.0 * c0_spec * Fr))
        + (2.0 * s2 * c2) / (1.0 + St_p / (15.0 * c0_spec * Fr))
    )


def sigma_acc_sq(St1, St2, Fr, Re_l):
    if abs(St1 - St2) < 1e-12:
        return 0.0, 0.0
    a0 = (11.0 + 7.0 * Re_l) / (205.0 + Re_l) * 0.82
    C0_lag = 6.2 / (1.0 + 25.0 / np.sqrt(Re_l))
    D_Lag = lambda t: a0 * (t ** 2) / (1.0 + (a0 / C0_lag) * t)
    pref = (St1 - St2) / (2.0 * (St1 + St2))
    v_lag = max(0.0, pref * float(np.sum(_W_LAG * (D_Lag(St1 * _X_LAG) - D_Lag(St2 * _X_LAG)))))
    if np.isinf(Fr):
        return v_lag, v_lag
    Sv_avg = 0.5 * (St1 + St2) / Fr
    L_g = 0.5 * (St1 + St2) * Sv_avg
    w_t = 1.0 / (1.0 + L_g / R_STAR)
    vp = max(0.0, pref * float(np.sum(_W_LAG * (D_NN_batch(Sv_avg * St1 * _X_LAG) - D_NN_batch(Sv_avg * St2 * _X_LAG)))))
    vz = max(0.0, pref * float(np.sum(_W_LAG * (D_LL_batch(Sv_avg * St1 * _X_LAG) - D_LL_batch(Sv_avg * St2 * _X_LAG)))))
    return w_t * v_lag + vp, w_t * v_lag + vz


def sling_flux_single(St, Fr, Re_l, C_sl=4.2, c_ell=3.8, Lambda=4.0, c0_spec=1.55,
                      Delta_int=0.0, bfw_shift=0.0, include_bg=False,
                      f3d_A=0.55, rg_cross=4.0, d_eff_k=7.5, ell_sh_k=1.2, ell_2d_k=2.0):
    F_sh, F_2d, F_tot, m2 = F_sling_channels(
        St, Fr, Re_l, c_ell, Lambda, c0_spec, bfw_shift, include_bg, f3d_A, rg_cross, d_eff_k
    )
    c1, _ = rdf_c1_c0(St, Fr, c0_spec)
    ell_sh = (St ** 0.5) * np.sqrt(1.0 + ell_sh_k * St ** 2) * ((Re_l / 400.0) ** (-Delta_int))
    g_sh = (1.0 / ell_sh) ** c1 if ell_sh < 1.0 else 1.0
    ell_2d = np.sqrt(1.0 + ell_2d_k * c0_spec * min(Fr, 2.0) * St)
    return C_sl * (F_sh * ell_sh * g_sh + F_2d * ell_2d), m2, F_tot


def decompose_speed(R_eta, St1, St2, Fr, Re_l, C_sl=4.2, c_ell=3.8, Lambda=4.0, c0_spec=1.55,
                    Delta_int=0.0, bfw_shift=0.0, include_bg=False,
                    f3d_A=0.55, rg_cross=4.0, d_eff_k=7.5, ell_sh_k=1.2, ell_2d_k=2.0,
                    sig2_a=2.0, sig2_b=1.5, shear_Sv0=7.0, rdf_scale=1.0):
    dW = 0.0 if np.isinf(Fr) else abs(St1 - St2) / Fr
    S_sh_only = 0.5 * sum(w * np.sqrt(2.0 / np.pi) * np.sqrt(max(sigma_shear_sq(mu, R_eta, St1, St2, Fr, c0_spec, shear_Sv0), 1e-30))
                          for mu, w in zip(_MU_GL, _W_GL))
    S_g_only = 0.25 * dW
    v_ap, v_az = sigma_acc_sq(St1, St2, Fr, Re_l)
    S_acc_only = 0.5 * sum(w * np.sqrt(2.0 / np.pi) * np.sqrt(max(v_ap * (1.0 - mu ** 2) + v_az * (mu ** 2), 1e-30))
                           for mu, w in zip(_MU_GL, _W_GL))
    S_non_sl = 0.0
    for mu, w in zip(_MU_GL, _W_GL):
        s = np.sqrt(max(sigma_shear_sq(mu, R_eta, St1, St2, Fr, c0_spec, shear_Sv0) + v_ap * (1.0 - mu ** 2) + v_az * (mu ** 2), 1e-30))
        m = dW * mu
        x = m / (np.sqrt(2.0) * s)
        S_non_sl += 0.5 * w * (s * np.sqrt(2.0 / np.pi) * np.exp(-x ** 2) + m * erf(x))
    f1, m1, F1 = sling_flux_single(St1, Fr, Re_l, C_sl, c_ell, Lambda, c0_spec, Delta_int, bfw_shift, include_bg, f3d_A, rg_cross, d_eff_k, ell_sh_k, ell_2d_k)
    f2, m2, F2 = sling_flux_single(St2, Fr, Re_l, C_sl, c_ell, Lambda, c0_spec, Delta_int, bfw_shift, include_bg, f3d_A, rg_cross, d_eff_k, ell_sh_k, ell_2d_k)
    g12 = rdf_bidisperse(R_eta, St1, St2, Fr, c0_spec, rdf_scale)
    dS_raw = 0.5 * (f1 + f2) / g12
    if dS_raw <= 1e-18:
        dS_sl = 0.0
    else:
        m_avg = (f1 * m1 + f2 * m2) / max(f1 + f2, 1e-30)
        sig2 = sig2_a + sig2_b * max(St1, St2)
        vsp = 1.5 * (1.0 - m_avg) * sig2
        vsz = 3.0 * m_avg * sig2
        S_sl_p = 0.5 * sum(w * np.sqrt(2.0 / np.pi) * np.sqrt(max(vsp * (1.0 - mu ** 2) + vsz * (mu ** 2), 1e-30))
                           for mu, w in zip(_MU_GL, _W_GL))
        S_pair = 0.0
        for mu, w in zip(_MU_GL, _W_GL):
            s = np.sqrt(max(sigma_shear_sq(mu, R_eta, St1, St2, Fr, c0_spec, shear_Sv0) + (v_ap + vsp) * (1.0 - mu ** 2) + (v_az + vsz) * (mu ** 2), 1e-30))
            m = dW * mu
            x = m / (np.sqrt(2.0) * s)
            S_pair += 0.5 * w * (s * np.sqrt(2.0 / np.pi) * np.exp(-x ** 2) + m * erf(x))
        p_sl = min(1.0, dS_raw / max(S_sl_p, 1e-12))
        dS_sl = max(0.0, p_sl * (S_pair - S_non_sl))
    S_tot = S_non_sl + dS_sl
    return {
        "S_shear": S_sh_only, "S_settling": S_g_only, "S_acc": S_acc_only,
        "S_non_sling": S_non_sl, "Delta_S_sling": dS_sl, "S_total": S_tot,
        "f_sling": dS_sl / max(S_tot, 1e-30), "g12": g12, "F1": F1, "F2": F2,
    }


# 1. Ireland (2016) R_lambda=398 acceleration variances (tests Theorem 1C smooth acceleration, NOT slings)
ire_St = [0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.5, 2.0, 3.0]
ire_a_nog = [3.22, 2.75, 2.26, 1.99, 1.80, 1.67, 1.56, 1.47, 1.39, 1.32, 1.26, 1.03, 0.86, 0.65]
ire_a1_g = [3.37, 3.39, 4.39, 5.75, 6.67, 7.41, 7.86, 8.01, 8.00, 7.92, 7.74, 6.65, 5.76, 4.53]
ire_a3_g = [3.30, 3.16, 3.64, 4.40, 4.92, 5.35, 5.62, 5.71, 5.70, 5.65, 5.53, 4.73, 4.03, 3.03]
ea1, ea3 = [], []
for St, anog, a1d, a3d in zip(ire_St, ire_a_nog, ire_a1_g, ire_a3_g):
    L_g = St ** 2 / 0.052
    w_t = 1.0 / (1.0 + L_g / R_STAR)
    a1_m = anog * w_t + (0.5 / St ** 2) * float(np.sum(_W_LAG * D_NN_batch(L_g * _X_LAG)))
    a3_m = anog * w_t + (0.5 / St ** 2) * float(np.sum(_W_LAG * D_LL_batch(L_g * _X_LAG)))
    ea1.append(abs(a1_m - a1d) / a1d)
    ea3.append(abs(a3_m - a3d) / a3d)
assert np.mean(ea1) < 0.07 and np.mean(ea3) < 0.07
print(f"\n[DNS-1] Ireland et al. (2016) R_l=398, Fr=0.052 single-particle acceleration variances (0 free params):")
print(f"        MAE horiz = {100*np.mean(ea1):.1f}%, vert = {100*np.mean(ea3):.1f}% (14 St points) [tests smooth accel; NOT slings]")

# 2. Ireland (2016) R_lambda=398 T_SS^p/tau_eta (tests Theorem 1B L^(3)_SS = 8*c0*eta, NOT slings)
ire_T_nog = [2.075, 2.124, 2.205, 2.267, 2.304, 2.357, 2.397, 2.435, 2.453, 2.487, 2.511, 2.597, 2.622, 2.568]
ire_T_g = [2.016, 1.901, 1.684, 1.450, 1.242, 0.988, 0.802, 0.679, 0.590, 0.519, 0.469, 0.331, 0.263, 0.197]
eT = [abs(1.0 / (1.0 / T0 + (St / 0.052) / (8.0 * 1.55)) - Td) / Td for St, T0, Td in zip(ire_St, ire_T_nog, ire_T_g)]
assert np.mean(eT) < 0.13 and np.mean(eT[10:]) < 0.08
print(f"[DNS-2] Ireland et al. (2016) R_l=398, Fr=0.052 strain timescale T_SS^p (L=8*c0*eta, c0=1.55):")
print(f"        MAE(all 14) = {100*np.mean(eT):.1f}%, MAE(St>=1) = {100*np.mean(eT[10:]):.1f}% [constrains c0; NOT slings]")

# 3. Ireland (2016) R_lambda=398 TOTAL S_{-par}^p (Fr=inf & Fr=0.052; does NOT separate sling share)
R_ire = 0.0353 * np.sqrt(30.0 * np.pi)  # 0.3427 eta (effective radius of [0, 0.5 eta] bin matching St->0)
ire_nog = [0.0354, 0.0361, 0.0376, 0.0390, 0.0406, 0.0427, 0.0450, 0.0478, 0.0508, 0.0544, 0.0586, 0.0850, 0.1232, 0.2290]
ire_g = [0.0353, 0.0364, 0.0370, 0.0364, 0.0354, 0.0341, 0.0326, 0.0309, 0.0291, 0.0276, 0.0260, 0.0197, 0.0152, 0.0102]
e_ire0, e_ireg, fsl_ireg = [], [], []
for St, d0, dg in zip(ire_St, ire_nog, ire_g):
    r0 = decompose_speed(R_ire, St, St, np.inf, 398.0)
    rg = decompose_speed(R_ire, St, St, 0.052, 398.0)
    e_ire0.append(abs(r0["S_total"] - d0) / d0)
    e_ireg.append(abs(rg["S_total"] - dg) / dg)
    fsl_ireg.append(rg["f_sling"])
assert np.mean(e_ire0) < 0.15 and np.mean(e_ireg) < 0.12
print(f"[DNS-3] Ireland et al. (2016) R_l=398 TOTAL S_-par(0.25 eta bin, R_eff={R_ire:.4f} eta):")
print(f"        MAE(Fr=inf) = {100*np.mean(e_ire0):.1f}%, MAE(Fr=0.052) = {100*np.mean(e_ireg):.1f}%")
print(f"        Model f_sling at Fr=0.052 is only {100*max(fsl_ireg[:11]):.1f}% max for St<=1 ({100*fsl_ireg[-1]:.1f}% at St=3),")
print(f"        smaller than/comparable to the 10.8% total-speed MAE -> tests smooth baseline, NOT settling sling share.")

# 4. Batge et al. (2023) Fig. 4 (Re_lambda=271, Fr=inf; non-settling 1D blowup rate)
bfw_St = [0.1, 0.2, 0.3, 0.5]
bfw_dns = [3.736e-5, 2.297e-3, 1.077e-2, 3.483e-2]
e_bfw = [abs(F_bfw_1d(s, 271.0) - d) / d for s, d in zip(bfw_St, bfw_dns)]
assert np.mean(e_bfw) < 0.10
print(f"[DNS-4] Batge et al. (2023) Re_l=271, Fr=inf 1D sling rate F*tau_K: MAE = {100*np.mean(e_bfw):.1f}% (St=0.1..0.5) [zero gravity]")

# 5. Falkovich & Pumir (2007) Fig. 3 (R_l=105, Fr=5 vs Fr=0.4; single-particle blowup ratio, NOT contact speed share)
fp_St = [0.40, 0.80, 1.20, 1.60, 2.40, 3.60, 5.00, 7.00]
fp_Fr5 = [0.0222, 0.0729, 0.0850, 0.0846, 0.0772, 0.0672, 0.0597, 0.0533]
fp_Fr04 = [0.0186, 0.0553, 0.0606, 0.0574, 0.0486, 0.0399, 0.0335, 0.0291]
e_fp_rat, fp_rats_dns, fp_rats_mod = [], [], []
for St, f5, f04 in zip(fp_St, fp_Fr5, fp_Fr04):
    m5 = F_sling_channels(St, 5.0, 105.0)[2]
    m04 = F_sling_channels(St, 0.4, 105.0)[2]
    fp_rats_dns.append(f04 / f5)
    fp_rats_mod.append(m04 / m5)
    e_fp_rat.append(abs((m04 / m5) - (f04 / f5)) / (f04 / f5))
assert np.mean(e_fp_rat) < 0.25
print(f"[DNS-5] Falkovich & Pumir (2007) R_l=105 single-particle blowup gravity ratio f_bu(0.4)/f_bu(5):")
print(f"        DNS={fp_rats_dns[0]:.2f}->{fp_rats_dns[-1]:.2f}, Mod={fp_rats_mod[0]:.2f}->{fp_rats_mod[-1]:.2f} (MAE={100*np.mean(e_fp_rat):.1f}%) [moderate Fr=0.4, NOT contact speed share]")

# 6. Vosskuhle et al. (2014) (Fr=inf) & Codispoti et al. (2026) Table II (Fr=inf) + qualitative Fr=0.173 sign check
R_voss = 2.0 * np.sqrt(4.5e-3 * 0.30)
rv = decompose_speed(R_voss, 0.30, 0.30, np.inf, 130.0)
gam_voss = 4.0 * np.pi * rv["g12"] * rv["S_total"]
assert abs(gam_voss - 1.30) / 1.30 < 0.10
codi_bi = [
    (0.10, 0.30, 1.7601), (0.10, 0.50, 3.0826), (0.10, 1.00, 5.7105),
    (0.30, 0.50, 3.4719), (0.30, 1.00, 6.9447), (0.50, 1.00, 8.0723), (1.00, 2.00, 14.2314),
]
e_cb = []
for s1, s2, gd in codi_bi:
    rc = 0.075 * (np.sqrt(s1) + np.sqrt(s2))
    r0 = decompose_speed(rc, s1, s2, np.inf, 418.0)
    gm = 4.0 * np.pi * r0["g12"] * r0["S_total"]
    e_cb.append(abs(gm - gd) / gd)
assert np.mean(e_cb) < 0.18
r_diag0 = decompose_speed(0.15, 1.0, 1.0, np.inf, 418.0)
r_diagg = decompose_speed(0.15, 1.0, 1.0, 0.173, 418.0)
r_off0 = decompose_speed(0.075 * (np.sqrt(0.3) + 1.0), 0.3, 1.0, np.inf, 418.0)
r_offg = decompose_speed(0.075 * (np.sqrt(0.3) + 1.0), 0.3, 1.0, 0.173, 418.0)
diag_rat = (r_diagg["g12"] * r_diagg["S_total"]) / (r_diag0["g12"] * r_diag0["S_total"])
off_rat = (r_offg["g12"] * r_offg["S_total"]) / (r_off0["g12"] * r_off0["S_total"])
assert diag_rat < 0.8 and off_rat > 2.0
print(f"[DNS-6] Vosskuhle (2014) St=0.30, Fr=inf: Gamma/(u_eta R^2) = {gam_voss:.2f} [DNS: 1.30] (model f_sling={100*rv['f_sling']:.1f}% at Fr=inf)")
print(f"        Codispoti (2026) Table II (7 bidisp pairs, Fr=inf, rho_p/rho_f=800): MAE = {100*np.mean(e_cb):.1f}%")
print(f"        Codispoti Fr=0.173/Fr=inf total kernel ratio (qualitative direction check): diag(1,1)={diag_rat:.2f} (<1), off(0.3,1)={off_rat:.2f} (>1)")


# ==============================================================================
# PART III: UNTESTED MODEL ESTIMATES FOR WARM-RAIN ONSET, FULL BAND BOUNDARIES,
#           K62 INTERMITTENCY BANDS, & COMPLETE PARAMETER SENSITIVITY AUDIT
# ==============================================================================
print("\n" + "=" * 78)
print("PART III: UNTESTED MODEL ESTIMATES FOR SETTLING SLING SHARE (Re_l = 10^4)")
print("=" * 78)

# Low, Base, High closure parameter configurations (identical to Table 5 definition)
CFG_LOW = dict(C_sl=3.2, c_ell=2.8, Lambda=3.0, Delta_int=0.10, bfw_shift=-1.0)
CFG_BASE = dict(C_sl=4.2, c_ell=3.8, Lambda=4.0, Delta_int=0.00, bfw_shift=0.0)
CFG_HIGH = dict(C_sl=5.2, c_ell=4.8, Lambda=6.0, Delta_int=0.00, bfw_shift=+1.0)
CFGS = [CFG_LOW, CFG_BASE, CFG_HIGH]

print("\n[Table 1] Baseline (untested model estimate) monodisperse f_sling at Re_lambda = 10^4:")
r_cols = [10, 12, 15, 18, 20, 22, 25, 30, 35, 40]
print(f"  {'eps':>5s} {'Fr':>6s} | " + " ".join([f"{r:2d}um " for r in r_cols]))
for eps in [10, 50, 100, 200, 400, 700, 1000, 2000]:
    _, _, Fr_e, _, _, _, _, _, _ = cloud_params(20.0, eps)
    vals = []
    for r in r_cols:
        _, St, Fr, _, _, _, _, _, r_eta = cloud_params(r, eps)
        vals.append(f"{100*decompose_speed(2.0*r_eta, St, St, Fr, 1e4)['f_sling']:4.1f}%")
    print(f"  {eps:5d} {Fr_e:6.3f} | " + " ".join(vals))

print("\n[Table 2] Full Low / Base / High monodisperse >=10% radius windows inside [10, 40] um (Re_l = 10^4):")


def mono_window_10(eps, cfg):
    r_grid = np.linspace(10.0, 40.0, 151)
    fs = [decompose_speed(2.0 * cloud_params(r, eps)[8], cloud_params(r, eps)[1],
                          cloud_params(r, eps)[1], cloud_params(r, eps)[2], 1e4, **cfg)["f_sling"] for r in r_grid]
    pk = float(max(fs))
    r_pk = float(r_grid[int(np.argmax(fs))])
    crossings = []
    for i in range(len(r_grid) - 1):
        if (fs[i] - 0.10) * (fs[i + 1] - 0.10) <= 0.0 and fs[i] != fs[i + 1]:
            root = brentq(lambda r: decompose_speed(2.0 * cloud_params(r, eps)[8], cloud_params(r, eps)[1],
                                                    cloud_params(r, eps)[1], cloud_params(r, eps)[2], 1e4, **cfg)["f_sling"] - 0.10,
                          r_grid[i], r_grid[i + 1])
            crossings.append(root)
    if pk < 0.10:
        return pk, r_pk, "NONE (<10% everywhere)", crossings
    if len(crossings) == 2 and fs[0] < 0.10 and fs[-1] < 0.10:
        return pk, r_pk, f"[{crossings[0]:.1f}, {crossings[1]:.1f}] um (bounded)", crossings
    if len(crossings) == 1 and fs[-1] >= 0.10:
        return pk, r_pk, f"[{crossings[0]:.1f}, 40.0+] um", crossings
    if len(crossings) == 3 and fs[-1] >= 0.10:
        return pk, r_pk, f"[{crossings[0]:.1f}, {crossings[1]:.1f}] U [{crossings[2]:.1f}, 40.0+] um", crossings
    return pk, r_pk, f"crossings={[round(c,1) for c in crossings]}", crossings


for eps in [10, 50, 100, 200, 400, 700, 1000]:
    print(f"  eps={eps:4d} cm^2/s^3 (Fr={cloud_params(20, eps)[2]:.3f}):")
    for lbl, cfg in zip(["Low ", "Base", "High"], CFGS):
        pk, r_pk, wstr, cr = mono_window_10(eps, cfg)
        print(f"    {lbl}: peak={100*pk:4.1f}% at r={r_pk:4.1f}um | f_sling>=10%: {wstr}")
        if eps == 100 and lbl == "Low ":
            assert pk < 0.03, f"Expected eps=100 Low peak ~2.4%, got {pk}"
        if eps == 100 and lbl == "Base":
            assert len(cr) == 2 and abs(cr[0] - 22.2) < 0.2 and abs(cr[1] - 34.1) < 0.2
        if eps == 200 and lbl == "Low ":
            assert pk < 0.10
        if eps == 200 and lbl == "Base":
            assert len(cr) == 2 and abs(cr[0] - 17.5) < 0.2 and abs(cr[1] - 37.4) < 0.2
        if eps == 400 and lbl == "Low ":
            assert len(cr) == 2 and cr[0] < 19.0 and cr[1] > 25.0
        if eps == 1000 and lbl == "Low ":
            assert len(cr) == 1 and cr[0] < 14.5


def max_f_mono(eps, cfg):
    rs = np.linspace(10.0, 40.0, 121)
    return max(decompose_speed(2.0 * cloud_params(r, eps)[8], cloud_params(r, eps)[1],
                               cloud_params(r, eps)[1], cloud_params(r, eps)[2], 1e4, **cfg)["f_sling"] for r in rs)


eps_hi_10 = brentq(lambda e: max_f_mono(e, CFG_HIGH) - 0.10, 10.0, 50.0)
eps_ba_10 = brentq(lambda e: max_f_mono(e, CFG_BASE) - 0.10, 40.0, 100.0)
eps_lo_10 = brentq(lambda e: max_f_mono(e, CFG_LOW) - 0.10, 200.0, 400.0)
eps_lo_25 = brentq(lambda e: max_f_mono(e, CFG_LOW) - 0.25, 900.0, 1500.0)
print("\n  Global monodisperse onset dissipation over r in [10, 40] um (Re_l = 10^4):")
print(f"    Entire band stays <10% everywhere for eps <= {eps_hi_10:6.1f} cm^2/s^3 (Fr = {cloud_params(20, eps_hi_10)[2]:.3f}) [High edge hits 10%]")
print(f"    Base case first reaches 10% at        eps =  {eps_ba_10:6.1f} cm^2/s^3 (Fr = {cloud_params(20, eps_ba_10)[2]:.3f})")
print(f"    Entire band reaches >=10% (Low>=10%)  eps >= {eps_lo_10:6.1f} cm^2/s^3 (Fr = {cloud_params(20, eps_lo_10)[2]:.3f})")
print(f"    Entire band reaches >=25% (Low>=25%)  eps >= {eps_lo_25:6.1f} cm^2/s^3 (Fr = {cloud_params(20, eps_lo_25)[2]:.3f})")

print("\n[Table 3] Monodisperse critical dissipation eps_crit [cm^2/s^3] (Re_l=400 Base vs Re_l=10^4 [High-edge, Base, Low-edge]):")
print(f"  {'r[um]':>5s} {'Fp':>6s} | {'eps10(400)':>10s} {'eps25(400)':>10s} | {'eps10(1e4) [Hi, Base, Lo]':>29s} | {'eps25(1e4)':>10s} {'eps50(1e4)':>10s}")


def find_eps_crit(r, Re_l, f_star, cfg):
    def fn_e(le):
        _, St, Fr, _, _, _, _, _, re = cloud_params(r, 10.0 ** le)
        return decompose_speed(2.0 * re, St, St, Fr, Re_l, **cfg)["f_sling"] - f_star
    g_le = np.linspace(0.5, 4.5, 161)
    vs = [fn_e(x) for x in g_le]
    for i in range(len(g_le) - 1):
        if vs[i] < 0 <= vs[i + 1]:
            return 10.0 ** brentq(fn_e, g_le[i], g_le[i + 1])
    return None


for r in [10, 12, 15, 18, 20, 25, 30, 35, 40]:
    _, _, _, _, Fp, _, _, _, _ = cloud_params(r, 100.0)
    e10_4 = find_eps_crit(r, 400.0, 0.10, CFG_BASE)
    e25_4 = find_eps_crit(r, 400.0, 0.25, CFG_BASE)
    e10_hi = find_eps_crit(r, 1e4, 0.10, CFG_HIGH)
    e10_ba = find_eps_crit(r, 1e4, 0.10, CFG_BASE)
    e10_lo = find_eps_crit(r, 1e4, 0.10, CFG_LOW)
    e25_ba = find_eps_crit(r, 1e4, 0.25, CFG_BASE)
    e50_ba = find_eps_crit(r, 1e4, 0.50, CFG_BASE)
    fmt = lambda v: f"{v:8.1f}" if v is not None else "  >31600"
    fmt10 = lambda v: f"{v:10.1f}" if v is not None else "    >31600"
    print(f"  {r:5d} {Fp:6.3f} | {fmt10(e10_4)} {fmt10(e25_4)} | [{fmt(e10_hi)}, {fmt(e10_ba)}, {fmt(e10_lo)}] | {fmt10(e25_ba)} {fmt10(e50_ba)}")

print("\n[Table 4] Bidisperse 4-way speed breakdown & critical size mismatch |Delta r|_crit [Low, Base, High] (Re_l=10^4):")
print(f"  {'r1':>3s} {'eps':>4s} {'Fr':>5s} | {'f_mono[Lo,Ba,Hi]':>17s} | {'dr_10 [Lo, Ba, Hi] um':>23s} | {'dr25(Ba)':>8s} | {'At dr=2um [cm/s] Ba(sh/set/acc/sl) & f_sl[Lo,Ba,Hi]':>52s}")


def find_dr_crit(r1, eps, f_star, cfg):
    _, St1, Fr, _, _, _, _, _, r1e = cloud_params(r1, eps)
    if decompose_speed(2.0 * r1e, St1, St1, Fr, 1e4, **cfg)["f_sling"] < f_star:
        return 0.0
    def fn_d(dr):
        _, St2, _, _, _, _, _, _, r2e = cloud_params(r1 + dr, eps)
        return decompose_speed(r1e + r2e, St1, St2, Fr, 1e4, **cfg)["f_sling"] - f_star
    if fn_d(20.0) >= 0.0:
        return 20.0
    hi = 20.0
    for g in [0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0]:
        if fn_d(g) < 0.0:
            hi = g
            break
    return brentq(fn_d, 0.0, hi)


for r1, eps in [(15, 100), (15, 400), (15, 1000), (20, 100), (20, 400), (20, 1000),
                (25, 100), (25, 400), (25, 1000), (30, 400), (30, 1000), (35, 1000)]:
    _, St1, Fr, _, _, _, u_eta, _, r1e = cloud_params(r1, eps)
    _, St2, _, _, _, _, _, _, r2e = cloud_params(r1 + 2.0, eps)
    fm = [100.0 * decompose_speed(2.0 * r1e, St1, St1, Fr, 1e4, **c)["f_sling"] for c in CFGS]
    d10 = [find_dr_crit(r1, eps, 0.10, c) for c in CFGS]
    d25 = find_dr_crit(r1, eps, 0.25, CFG_BASE)
    r2_ba = decompose_speed(r1e + r2e, St1, St2, Fr, 1e4, **CFG_BASE)
    f2 = [100.0 * decompose_speed(r1e + r2e, St1, St2, Fr, 1e4, **c)["f_sling"] for c in CFGS]
    d25_s = f"{d25:6.2f}um" if d25 > 0.0 else "    --- "
    print(f"  {r1:3d} {eps:4d} {Fr:5.3f} | [{fm[0]:4.1f},{fm[1]:4.1f},{fm[2]:4.1f}]% | "
          f"[{d10[0]:5.2f}, {d10[1]:5.2f}, {d10[2]:5.2f}] um | {d25_s} | "
          f"{r2_ba['S_shear']*u_eta:5.3f}/{r2_ba['S_settling']*u_eta:4.2f}/{r2_ba['S_acc']*u_eta:5.3f}/{r2_ba['Delta_S_sling']*u_eta:5.3f} "
          f"[{f2[0]:4.1f},{f2[1]:4.1f},{f2[2]:4.1f}]%")

# Global worst-case High-edge bidisperse check at eps = 100 cm^2/s^3 across r1 in [10, 38] um
max_dr100_hi = max(find_dr_crit(r1, 100.0, 0.10, CFG_HIGH) for r1 in np.linspace(10.0, 38.0, 57))
max_f2_100_hi = max(
    decompose_speed(cloud_params(r1, 100.0)[8] + cloud_params(r1 + 2.0, 100.0)[8],
                    cloud_params(r1, 100.0)[1], cloud_params(r1 + 2.0, 100.0)[1],
                    cloud_params(r1, 100.0)[2], 1e4, **CFG_HIGH)["f_sling"]
    for r1 in np.linspace(10.0, 38.0, 57)
)
assert max_dr100_hi < 0.50 and max_f2_100_hi < 0.04
print(f"  Global High-edge worst case at eps=100 over r1 in [10,38]um: max |dr|_crit(10%) = {max_dr100_hi:.2f} um, max f_sling(dr=2um) = {100*max_f2_100_hi:.1f}%")

print("\n[Table 5] Full Monodisperse Uncertainty Bands [Low, Base, High] at Re_lambda = 10^4:")
# Low:  C_sl=3.2, c_ell=2.8, Lambda=3.0, Delta_int=0.10, bfw_shift=-1.0
# Base: C_sl=4.2, c_ell=3.8, Lambda=4.0, Delta_int=0.00, bfw_shift= 0.0
# High: C_sl=5.2, c_ell=4.8, Lambda=6.0, Delta_int=0.00, bfw_shift=+1.0
for eps in [10, 50, 100, 200, 400, 1000]:
    parts = []
    for r in [15, 20, 25, 30, 40]:
        _, St, Fr, _, _, _, _, _, re = cloud_params(r, eps)
        vs = [100.0 * decompose_speed(2.0 * re, St, St, Fr, 1e4, **kw)["f_sling"] for kw in CFGS]
        assert vs[0] <= vs[1] + 1e-9 and vs[1] <= vs[2] + 1e-9
        parts.append(f"r={r}:[{vs[0]:4.1f},{vs[1]:4.1f},{vs[2]:4.1f}]%")
    print(f"  eps={eps:4d}: " + "  ".join(parts))

print("\n[Table 6] Scale-Separated K62 Log-Normal Cloud-Parcel Intermittency [Low, Base, High] (ZERO double-counting):")
zs, w_gh = np.polynomial.hermite.hermgauss(25)
zs = np.sqrt(2.0) * zs
w_gh = w_gh / np.sqrt(np.pi)
sigma_ln = np.sqrt(0.25 * np.log(170.0))
for eps_bar in [50, 100, 400]:
    print(f"  Mean eps_bar = {eps_bar:3d} cm^2/s^3 (outer sigma^2={sigma_ln**2:.2f}, inner Re_l,parcel=400):")
    for r1, dr in [(20, 0.0), (25, 0.0), (20, 1.0), (20, 2.0), (25, 2.0)]:
        _, St1, Fr0, _, _, _, _, _, r1e = cloud_params(r1, eps_bar)
        _, St2, _, _, _, _, _, _, r2e = cloud_params(r1 + dr, eps_bar)
        f_hom = [100.0 * decompose_speed(r1e + r2e, St1, St2, Fr0, 1e4, **c)["f_sling"] for c in CFGS]
        f_sp, f_fl = [], []
        for cfg in CFGS:
            nS = dS = nK = dK = 0.0
            for z, wz in zip(zs, w_gh):
                el = float(np.clip(eps_bar * np.exp(sigma_ln * z - 0.5 * sigma_ln ** 2), 0.5, 5e4))
                _, s1, fl, _, _, _, ul, _, r1l = cloud_params(r1, el)
                _, s2, _, _, _, _, _, _, r2l = cloud_params(r1 + dr, el)
                rl = decompose_speed(r1l + r2l, s1, s2, fl, 400.0, **cfg)
                nS += wz * rl["Delta_S_sling"] * ul
                dS += wz * rl["S_total"] * ul
                nK += wz * rl["g12"] * rl["Delta_S_sling"] * ul
                dK += wz * rl["g12"] * rl["S_total"] * ul
            f_sp.append(100.0 * nS / dS)
            f_fl.append(100.0 * nK / dK)
        print(f"    r1={r1}um, dr={dr:.1f}um: hom=[{f_hom[0]:4.1f},{f_hom[1]:4.1f},{f_hom[2]:4.1f}]% | "
              f"K62 speed=[{f_sp[0]:4.1f},{f_sp[1]:4.1f},{f_sp[2]:4.1f}]% | "
              f"K62 flux=[{f_fl[0]:4.1f},{f_fl[1]:4.1f},{f_fl[2]:4.1f}]%")

print("\n[Table 7] One-at-a-Time Sensitivity Audit of ALL Secondary & Primary Closure Constants (Re_l = 10^4):")
audit_pts = [
    ("A:(100,25,25)", 25.0, 25.0, 100.0),
    ("B:(400,20,20)", 20.0, 20.0, 400.0),
    ("C:(1000,40,40)", 40.0, 40.0, 1000.0),
    ("D:(400,20,22)", 20.0, 22.0, 400.0),
    ("E:(1000,20,22)", 20.0, 22.0, 1000.0),
]


def eval_pt(r1, r2, eps, **kw):
    _, s1, Fr, _, _, _, _, _, re1 = cloud_params(r1, eps)
    _, s2, _, _, _, _, _, _, re2 = cloud_params(r2, eps)
    return 100.0 * decompose_speed(re1 + re2, s1, s2, Fr, 1e4, **kw)["f_sling"]


base_p = [eval_pt(r1, r2, eps) for _, r1, r2, eps in audit_pts]
print("  Baseline: " + "  ".join(f"{n}={v:4.1f}%" for (n, *_), v in zip(audit_pts, base_p)))
print(f"  {'Perturbation':26s} | " + " | ".join(f"{n:14s}" for n, *_ in audit_pts))
audit_tests = [
    ("C_sl [3.2, 5.2]", dict(C_sl=3.2), dict(C_sl=5.2)),
    ("c_ell [2.8, 4.8]", dict(c_ell=2.8), dict(c_ell=4.8)),
    ("Lambda [3.0, 6.0]", dict(Lambda=3.0), dict(Lambda=6.0)),
    ("Delta_int [0.10, 0.00]", dict(Delta_int=0.10), dict(Delta_int=0.00)),
    ("BFW 5-param [-1, +1]sig", dict(bfw_shift=-1.0), dict(bfw_shift=+1.0)),
    ("BFW all 7-param [-1,+1]s", dict(bfw_shift=-1.0, include_bg=True), dict(bfw_shift=+1.0, include_bg=True)),
    ("c0_spec [1.35, 1.75]", dict(c0_spec=1.35), dict(c0_spec=1.75)),
    ("F_3d_A [0.35, 0.75]", dict(f3d_A=0.35), dict(f3d_A=0.75)),
    ("rg_cross [6.0, 2.0]", dict(rg_cross=6.0), dict(rg_cross=2.0)),
    ("d_eff_k [12.0, 4.0]", dict(d_eff_k=12.0), dict(d_eff_k=4.0)),
    ("ell_sh_k [0.5, 2.0]", dict(ell_sh_k=0.5), dict(ell_sh_k=2.0)),
    ("ell_2d_k [1.0, 3.0]", dict(ell_2d_k=1.0), dict(ell_2d_k=3.0)),
    ("sig2_a [1.0, 4.0]", dict(sig2_a=1.0), dict(sig2_a=4.0)),
    ("sig2_b [0.75, 3.0]", dict(sig2_b=0.75), dict(sig2_b=3.0)),
    ("shear_Sv0 [4.0, 12.0]", dict(shear_Sv0=4.0), dict(shear_Sv0=12.0)),
    ("RDF (g-1)x[1.5, 0.6]", dict(rdf_scale=1.5), dict(rdf_scale=0.6)),
]
for label, kw_lo, kw_hi in audit_tests:
    cols = [f"[{eval_pt(r1, r2, eps, **kw_lo):4.1f}, {eval_pt(r1, r2, eps, **kw_hi):4.1f}]%" for _, r1, r2, eps in audit_pts]
    print(f"  {label:26s} | " + " | ".join(f"{c:14s}" for c in cols))

# Verify how adding b+/-0.04 and gamma+/-1.2 affects full Low/High at (100,25,25) and (400,20,20)
lo_7_100 = eval_pt(25.0, 25.0, 100.0, **CFG_LOW, include_bg=True)
hi_7_100 = eval_pt(25.0, 25.0, 100.0, **CFG_HIGH, include_bg=True)
lo_7_400 = eval_pt(20.0, 20.0, 400.0, **CFG_LOW, include_bg=True)
hi_7_400 = eval_pt(20.0, 20.0, 400.0, **CFG_HIGH, include_bg=True)
print(f"  Full band including BFW b+/-0.04 & gamma+/-1.2: A(100,25)=[{lo_7_100:.1f},{hi_7_100:.1f}]%, B(400,20)=[{lo_7_400:.1f},{hi_7_400:.1f}]%")

# Final integrity assertions on BAND-WIDE conclusions (hold across ALL Low..High configs)
# 1. Quiet stratocumulus (eps=10 cm^2/s^3): even HIGH edge < 5% for all r in [10, 40] um
for r in [10, 15, 20, 25, 30, 35, 40]:
    _, St, Fr, _, _, _, _, _, re = cloud_params(r, 10.0)
    assert decompose_speed(2.0 * re, St, St, Fr, 1e4, **CFG_HIGH)["f_sling"] < 0.05
# 2. Small droplets (r=10 um): even HIGH edge < 10% for all eps <= 1000 cm^2/s^3
_, St10, Fr1000, _, _, _, _, _, re10 = cloud_params(10.0, 1000.0)
assert decompose_speed(2.0 * re10, St10, St10, Fr1000, 1e4, **CFG_HIGH)["f_sling"] < 0.10
# 3. Moderate cumulus (eps=100, dr=2 um): even HIGH edge < 4% for all r1 in [10, 38] um
assert max_f2_100_hi < 0.04 and max_dr100_hi < 0.50
# 4. Vigorous cumulus (eps=400, r=20,25 um; eps=1000, r in [15..40] um): even LOW edge >= 10%
for r in [20, 25]:
    _, St, Fr, _, _, _, _, _, re = cloud_params(r, 400.0)
    assert decompose_speed(2.0 * re, St, St, Fr, 1e4, **CFG_LOW)["f_sling"] >= 0.10
for r in [15, 20, 25, 30, 40]:
    _, St, Fr, _, _, _, _, _, re = cloud_params(r, 1000.0)
    assert decompose_speed(2.0 * re, St, St, Fr, 1e4, **CFG_LOW)["f_sling"] >= 0.10

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.perf_counter() - t0_global:.2f} s.")
print("=" * 78)
