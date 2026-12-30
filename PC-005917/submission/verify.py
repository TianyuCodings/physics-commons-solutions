#!/usr/bin/env python3
"""
Standalone verification script for PC-005917:
  Outer-scale versus tearing-reversal-scale localization of magnetic energy
  in the saturated small-scale MHD dynamo.

Uses Python 3 stdlib, numpy, and scipy only; requires no network access.
Verifies:
  1. Theorem 1 (Exact Wiener-Khinchin / Bochner structure-function-localization
     bounds, sharpness/attainability, exact k^{-1} logarithmic asymptotics with
     Euler-Mascheroni constant gamma_E - 1, and exact 3D shell-integrated spectra
     of divergence-free single-reversal-scale folded geometries).
  2. Theorem 2 (Exact intermittency-free Bernstein-Parseval bounds on symmetric
     outer-scale strain, single-mode and total outer-scale Lorentz force/work,
     and total outer-scale induction flux [stretching + advection], directly
     tested on 3D periodic divergence-free Fourier fields including Gaussian
     fields, an extremal shear mode attaining exact equality, and razor-thin
     intermittent current sheets with flatness kappa_B > 15).
  3. Theorem 3 (Exact global resistive dissipation identity, pre-tearing bound,
     exact all-n tearing-cascade exponent cancellation, break-wavenumber shift
     k_break(alpha, n), exact elimination of the tearing subrange for alpha >= 5/3
     for all n > 0, and the forced asymptotic trilemma).
  4. Theorem 4 (Exact moment-hierarchy bias theorem proving algebraic UV
     divergence of k_ec = int k M(k) dk / int M(k) dk for all outer-scale-localized
     spectra with 1 < alpha < 2, finite-Rm model comparison across Rm in [1e3, 1e10],
     and direct quantile/moment reanalysis of the published GKS22 280^3-2240^3
     spectra cross-checked against GKS22 Table 1, Fig. 10, and Fig. 11).
  5. Theorem 5 (Exact steady-state high-pass Ohmic budget with c_g = 8/27 for
     g_P^lin and c_{g,3} = 0.369297 / C_{psi,3} = 33.8784 for the C^3 radial
     Hermite filter; 3D de-aliased Fourier MHD verification of all multi-scale
     nonlocal bounds and the exact sub-scale cancellation/residual velocity-
     gradient lower bound at arbitrary intermediate cutoffs K <= P/4; and exact
     unconditional spectral-moment Jensen/Cauchy-Schwarz broadness hierarchy
     k_int <= k_geo <= k_ec <= k_J across all GKS22 runs).
  6. Joint E(k) & M(k) Reanalysis of GKS22 Figs. 5(b), 6(b), and 11(a) (matched-
     range cross-panel validation of E(k) on d2, exact scale-by-scale crossover
     k_eq where M(k) = E(k), M(k)/E(k) at k_peak(kM) and k_*, sub-scale kinetic
     spectrum shallowing and enstrophy check of Theorem 5, and direct spectral
     viscous-to-Ohmic dissipation ratio Pm*sum(k^2 E)/sum(k^2 M) cross-checked
     against GKS22 Fig. 11(a)).
"""

import os
for _env in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ.setdefault(_env, "1")

import math
import time
import numpy as np
from scipy import integrate, optimize, special

t0 = time.perf_counter()

# =============================================================================
# PART 1: THEOREM 1 — WIENER-KHINCHIN LOCALIZATION BOUNDS & FOLDED GEOMETRIES
# =============================================================================
print("=" * 78)
print("PART 1: Theorem 1 — Wiener-Khinchin Localization Bounds & Folded Geometries")
print("=" * 78)

def w_kernel(x):
    x = np.asarray(x, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        val = np.where(np.abs(x) < 1e-8, x**2 / 6.0 - x**4 / 120.0, 1.0 - np.sin(x) / x)
    return val

# Exact first positive root of tan(x) = x (global maximum of w(x) = 1 - sin(x)/x)
x1 = optimize.brentq(lambda x: np.tan(x) - x, 4.4, 4.6, xtol=1e-15, rtol=1e-15)
c2 = float(w_kernel(x1))
assert abs(np.tan(x1) - x1) < 1e-13
assert abs(c2 - (1.0 - np.cos(x1))) < 1e-14
print(f"Global maximum of w(x)=1-sin(x)/x: x1 = {x1:.12f}, c2 = {c2:.12f}")

# Verify strict monotonicity on [0, x1] and global bound w(x) <= c2 on [0, 1e4]
x_check = np.concatenate([np.linspace(1e-6, x1, 20000), np.geomspace(x1, 1e4, 20000)])
dw_check = (np.sin(x_check[:19999]) - x_check[:19999] * np.cos(x_check[:19999])) / (x_check[:19999]**2)
assert np.all(dw_check >= -1e-15), "w(x) must be strictly increasing on (0, x1)"
assert np.max(w_kernel(x_check)) <= c2 + 1e-15, "c2 must be global maximum"

# Verify sharpness (attainability) of F_{>= kappa/r} >= (S(r) - w(kappa)) / (c2 - w(kappa))
print("\nSharp lower bounds F(k >= kappa/lambda_*) >= (S(lambda_*) - w(kappa)) / (c2 - w(kappa)):")
for S0 in (1.0, 0.75, 0.5):
    row_str = []
    for kappa in (0.5, 1.0, 1.5, 2.0):
        wk = float(w_kernel(kappa))
        lb = max(0.0, (S0 - wk) / (c2 - wk))
        if S0 >= wk:
            # Verify exact attainment by two-shell spectrum (1-lb)*delta(k-kappa/r) + lb*delta(k-x1/r)
            S_attained = (1.0 - lb) * wk + lb * c2
            assert abs(S_attained - S0) < 1e-14
        row_str.append(f"kappa={kappa:.1f}: >={lb:.4f}")
    print(f"  S(lambda_*)={S0:.2f} -> " + " | ".join(row_str))

# Exact asymptotic constant for M(k) ~ k^-1: int_0^R (1 - sin(x)/x)/x dx = ln(R) + gamma_E - 1 + O(1/R)
gamma_E = float(np.euler_gamma)
I0, _ = integrate.quad(lambda x: float(w_kernel(x)) / x, 0.0, 1.0, epsabs=1e-14, epsrel=1e-14)
# Exact identity: int_0^R (1 - sin(x)/x)/x dx = (gamma_E + ln(R) - Ci(R)) + (sin(R)/R - 1)
for R in (10.0, 100.0, 1000.0):
    si, ci = special.sici(R)
    I_exact_analytic = gamma_E + math.log(R) - ci + math.sin(R) / R - 1.0
    # Cross-check by direct numerical quadrature on subintervals of length pi
    n_sub = int(math.ceil(R / math.pi))
    edges = np.linspace(0.0, R, n_sub + 1)
    I_num = sum(integrate.quad(lambda x: float(w_kernel(x)) / x, edges[j], edges[j+1], epsabs=1e-12, epsrel=1e-12)[0]
                for j in range(n_sub))
    assert abs(I_exact_analytic - I_num) < 1e-10
print(f"\nExact k^-1 integral identity verified to <1e-10:")
print(f"  I0 = int_0^1 (1-sin(x)/x)/x dx = {I0:.10f}")
print(f"  lim_{{R->inf}} [I(R) - ln(R)] = gamma_E - 1 = {gamma_E - 1.0:.10f}")

# Verify exact S(r) for M(k) ~ k^-1 on [kp, k*] with p=2, beta=19/9, k*/kp = 1e4
kp_t, kstar_t, p_ir_t, beta_t = 1.0, 1e4, 2.0, 19.0 / 9.0
EM_t = kp_t / (p_ir_t + 1.0) + kp_t * math.log(kstar_t / kp_t) + kp_t / (beta_t - 1.0)
print(f"\nExact vs asymptotic S(r) for M(k) ~ k^-1 on [kp, k*] (k*/kp={kstar_t:.0e}, p={p_ir_t:.0f}, beta=19/9):")
for rk in (1.0, 10.0, 100.0, 1000.0):
    r = rk / kstar_t
    # Piecewise exact integral using sici for the k^-1 segment!
    # int_{a}^{b} (1 - sin(kr)/(kr)) dk/k = [ln(x) - Ci(x) + sin(x)/x]_{ar}^{br}
    a, b = kp_t * r, kstar_t * r
    _, ci_a = special.sici(a)
    _, ci_b = special.sici(b)
    I_mid = (math.log(b) - ci_b + math.sin(b) / b) - (math.log(a) - ci_a + math.sin(a) / a)
    I_ir, _ = integrate.quad(lambda k: (k / kp_t)**p_ir_t * float(w_kernel(k * r)), 0.0, kp_t, epsabs=1e-13, epsrel=1e-13)
    # UV tail: k >= k* -> substitute x = k*r >= rk
    I_uv_1, _ = integrate.quad(lambda x: (rk / x)**beta_t * float(w_kernel(x)) / rk, rk, rk + 200.0, limit=500, epsabs=1e-12, epsrel=1e-12)
    # Remainder from rk+200 to inf: w(x) ~ 1, error < 1/(rk+200)
    I_uv_rem = (rk**(beta_t - 1.0)) * ((rk + 200.0)**(1.0 - beta_t)) / (beta_t - 1.0)
    S_exact = (I_ir + I_mid + I_uv_1 + I_uv_rem) / EM_t
    S_asym = (math.log(rk) + gamma_E - 1.0 + 1.0 / (beta_t - 1.0)) / (math.log(kstar_t / kp_t) + 1.0 / (p_ir_t + 1.0) + 1.0 / (beta_t - 1.0))
    if rk >= 10.0:
        assert abs(S_exact - S_asym) < 2e-3
    print(f"  r*k* = {rk:6.1f} | S_exact = {S_exact:.5f} | S_asym = {S_asym:.5f} | F(k >= k*) = {(kp_t/(beta_t-1.0))/EM_t:.5f}")

# Proposition 1c: Exact 3D shell-integrated spectra of single-reversal-scale folded geometries
lam = 1.0
L_fold = 1e4
# (i) Random-telegraph sheets: M_sheet(k) = (lam/pi) k^2 [1/(k^2 + 1/L^2) - 1/(k^2 + (2/lam + 1/L)^2)]
M_sheet = lambda k: (lam / np.pi) * k**2 * (1.0 / (k**2 + L_fold**(-2)) - 1.0 / (k**2 + (2.0 / lam + 1.0 / L_fold)**2))
norm_sheet, _ = integrate.quad(M_sheet, 0.0, np.inf, limit=500, epsabs=1e-11, epsrel=1e-11)
assert abs(norm_sheet - 1.0) < 1e-8
# Verify slope of M_sheet on [10/L, 0.1/lam] is 0.000 and compute F_sheet(k >= 1/lam) once
k_mid = np.geomspace(10.0 / L_fold, 0.1 / lam, 200)
slope_sheet = float(np.polyfit(np.log(k_mid), np.log(M_sheet(k_mid)), 1)[0])
assert abs(slope_sheet) < 0.01
F_sheet_ge1, _ = integrate.quad(M_sheet, 1.0 / lam, np.inf, limit=300, epsabs=1e-12, epsrel=1e-12)
# Verify sine transform directly reproduces exact spherical average C_sheet(r) = exp(-r/L) * (1 - exp(-2r/lam)) / (2r/lam)
for r_test in (0.5, 1.0, 5.0):
    C_exact = math.exp(-r_test / L_fold) * (1.0 - math.exp(-2.0 * r_test / lam)) / (2.0 * r_test / lam)
    # Cancel k algebraically in M_sheet(k)/k so integrand is smooth at k=0 for QUADPACK dqawfe
    M_sheet_over_k = lambda k: (lam / np.pi) * k * (1.0 / (k**2 + L_fold**(-2)) - 1.0 / (k**2 + (2.0 / lam + 1.0 / L_fold)**2))
    C_num, _ = integrate.quad(lambda k: M_sheet_over_k(k) / r_test, 0.0, np.inf,
                              weight="sin", wvar=r_test, limit=500, epsabs=1e-11)
    assert abs(C_exact - C_num) < 1e-10
    S_sheet_exact = 1.0 - C_exact
    lb_sheet = (S_sheet_exact - float(w_kernel(1.0))) / (c2 - float(w_kernel(1.0)))
    assert F_sheet_ge1 >= lb_sheet - 1e-12

# (ii) Random-Gaussian flux ropes: M_rope(k) = (lam^2/2) * k * exp(-k^2 lam^2 / 4)
M_rope = lambda k: 0.5 * lam**2 * k * np.exp(-0.25 * k**2 * lam**2)
norm_rope, _ = integrate.quad(M_rope, 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
assert abs(norm_rope - 1.0) < 1e-12
for r_test in (0.5, 1.0, 5.0):
    C_rope_exact = (lam / r_test) * float(special.dawsn(r_test / lam))
    C_rope_num, _ = integrate.quad(lambda k: M_rope(k) * np.sin(k * r_test) / (k * r_test), 0.0, 40.0 / lam, epsabs=1e-12, epsrel=1e-12)
    assert abs(C_rope_exact - C_rope_num) < 1e-11

S_sheet_1 = 1.0 - (1.0 - math.exp(-2.0)) / 2.0
S_rope_1 = 1.0 - float(special.dawsn(1.0))
F_sheet_1 = 1.0 - (2.0 / np.pi) * math.atan(0.5)  # exact int_{1/lam}^inf (lam/pi)/(1+(k*lam/2)^2) dk
F_rope_1 = math.exp(-0.25)                         # exact int_{1/lam}^inf M_rope(k) dk
print(f"\nProposition 1c — Exact 3D single-reversal-scale folded geometries (L >> lambda_*):")
print(f"  Random-telegraph sheets: M(k)~k^0 (slope={slope_sheet:+.4f}), peak(kM)=2/lambda_*, S(lambda_*)={S_sheet_1:.4f}, F(>=1/lambda_*)={F_sheet_1:.4f}")
print(f"  Gaussian flux ropes    : M(k)~k^1 (exact),           peak(kM)=2/lambda_*, S(lambda_*)={S_rope_1:.4f}, F(>=1/lambda_*)={F_rope_1:.4f}")
print("  [PASS] All Theorem 1 & Proposition 1c identities and bounds verified.")

# =============================================================================
# PART 2: THEOREM 2 — BERNSTEIN-PARSEVAL NONLOCAL BOUNDS (3D FOURIER PDE TEST)
# =============================================================================
print("\n" + "=" * 78)
print("PART 2: Theorem 2 — 3D Incompressible MHD Bernstein-Parseval Nonlocal Bounds")
print("=" * 78)

N = 32
L_box = 1.0
k0 = 2.0 * np.pi / L_box
freqs = np.fft.fftfreq(N, d=L_box / N) * 2.0 * np.pi
kx, ky, kz = np.meshgrid(freqs, freqs, freqs, indexing="ij")
kmag = np.sqrt(kx**2 + ky**2 + kz**2)

def project_divfree(f_hat):
    k2 = kmag**2
    k2_safe = np.where(k2 == 0.0, 1.0, k2)
    kdotf = (kx * f_hat[0] + ky * f_hat[1] + kz * f_hat[2]) / k2_safe
    out = np.empty_like(f_hat)
    out[0] = f_hat[0] - kx * kdotf
    out[1] = f_hat[1] - ky * kdotf
    out[2] = f_hat[2] - kz * kdotf
    out[:, 0, 0, 0] = 0.0
    return out

K_cut = 2.0 * k0  # GKS22 forcing band |k| <= 2 k0
P_cut = 8.0 * k0  # P >= 4 K
mask_K = (kmag > 0.0) & (kmag <= K_cut + 1e-9)
N_K = int(mask_K.sum())
Lambda_K = float(np.sqrt(np.sum(kmag[mask_K]**2)))
assert N_K == 32
assert abs(Lambda_K * L_box - 2.0 * np.pi * math.sqrt(78.0)) < 1e-11
print(f"GKS22 forcing band |k| <= 2 k0 on T_L^3: N_K = {N_K}, Lambda_K * L = 2*pi*sqrt(78) = {Lambda_K * L_box:.6f}")

# 2a. Sharpness test of symmetric-strain lemma: single shear mode u = sqrt(2)*U*sin(k0*x)*e_y
x_lin = np.linspace(0.0, L_box, N, endpoint=False)
X, Y, Z = np.meshgrid(x_lin, x_lin, x_lin, indexing="ij")
u_shear = np.zeros((3, N, N, N))
u_shear[1] = math.sqrt(2.0) * np.sin(k0 * X)
u_shear_hat = np.fft.fftn(u_shear, axes=(1, 2, 3)) / (N**3)
grad_us = np.zeros((3, 3, N, N, N))
for i in range(3):
    for j, kj in enumerate((kx, ky, kz)):
        grad_us[i, j] = np.fft.ifftn(1j * kj * u_shear_hat[i] * (N**3)).real
S_shear = 0.5 * (grad_us + np.swapaxes(grad_us, 0, 1))
max_eig_shear = float(np.max(np.abs(np.linalg.eigvalsh(S_shear.reshape(3, 3, -1).transpose(2, 0, 1)))))
exact_sum_shear = 0.5 * float(np.sum(kmag * np.sqrt(np.sum(np.abs(u_shear_hat)**2, axis=0))))
assert abs(max_eig_shear - exact_sum_shear) < 1e-12
assert abs(max_eig_shear - k0 / math.sqrt(2.0)) < 1e-12
print(f"Sharpness check (single shear mode): ||S||_op = {max_eig_shear:.8f} == 0.5*sum|k||u_k| = {exact_sum_shear:.8f} (EXACT EQUALITY)")

# 2b. Test Theorems 2a, 2b (single-mode & total Lorentz force + work), and 2c (stretching + advection flux)
# across 3 field classes: (i) Gaussian random B, (ii) razor-thin intermittent current sheet, (iii) localized flux rope
rng = np.random.default_rng(2026)

def compute_bdotgrad_f(B_field, F_hat):
    out = np.zeros_like(B_field)
    for i in range(3):
        for j, kj in enumerate((kx, ky, kz)):
            dF = np.fft.ifftn(1j * kj * F_hat[i] * (N**3)).real
            out[i] += B_field[j] * dF
    return out

for case_name in ("Gaussian random B", "Intermittent current sheet", "Intermittent flux rope"):
    u_raw = rng.standard_normal((3, N, N, N))
    u_hat = project_divfree(np.fft.fftn(u_raw, axes=(1, 2, 3)) / (N**3))
    u_hat[:, ~mask_K] = 0.0
    u = np.fft.ifftn(u_hat * (N**3), axes=(1, 2, 3)).real
    U_leK = float(np.sqrt(np.mean(np.sum(u**2, axis=0))))

    grad_u = np.zeros((3, 3, N, N, N))
    for i in range(3):
        for j, kj in enumerate((kx, ky, kz)):
            grad_u[i, j] = np.fft.ifftn(1j * kj * u_hat[i] * (N**3)).real
    S_ten = 0.5 * (grad_u + np.swapaxes(grad_u, 0, 1))
    max_eig = float(np.max(np.abs(np.linalg.eigvalsh(S_ten.reshape(3, 3, -1).transpose(2, 0, 1)))))
    bound_S = 0.5 * Lambda_K * U_leK
    assert max_eig <= bound_S + 1e-12

    if case_name == "Gaussian random B":
        B_raw = rng.standard_normal((3, N, N, N))
    elif case_name == "Intermittent current sheet":
        env = np.exp(-((X - 0.5) / (L_box / 24.0))**2)
        Bz = env * np.tanh((X - 0.5) / (L_box / 48.0)) * (1.0 + 0.4 * np.cos(k0 * Y))
        By = 0.3 * env * np.sin(k0 * Z)
        B_raw = np.stack([np.zeros_like(Bz), By, Bz], axis=0)
    else:
        r2 = (X - 0.5)**2 + (Y - 0.5)**2
        env = np.exp(-r2 / (L_box / 16.0)**2)
        modz = 1.0 + 0.6 * np.sin(k0 * Z) + 0.4 * np.cos(2.0 * k0 * Z)
        Bz = env * modz * (1.0 - 2.0 * r2 / (L_box / 16.0)**2)
        Bx = -env * modz * (Y - 0.5) * 10.0
        By = env * modz * (X - 0.5) * 10.0
        B_raw = np.stack([Bx, By, Bz], axis=0)

    B_hat = project_divfree(np.fft.fftn(B_raw, axes=(1, 2, 3)) / (N**3))
    B = np.fft.ifftn(B_hat * (N**3), axes=(1, 2, 3)).real
    B2 = np.sum(B**2, axis=0)
    flatness = float(np.mean(B2**2) / (np.mean(B2)**2))

    # Theorem 2b: single-mode and total outer-scale Lorentz force & work from |p| >= P_cut
    mask_ltP = kmag < P_cut - 1e-9
    mask_geP = kmag >= P_cut - 1e-9
    mask_gePK = kmag >= (P_cut - K_cut) - 1e-9
    B_ltP_hat = np.where(mask_ltP[None], B_hat, 0.0)
    B_ltP = np.fft.ifftn(B_ltP_hat * (N**3), axes=(1, 2, 3)).real

    dF_real = compute_bdotgrad_f(B, B_hat) - compute_bdotgrad_f(B_ltP, B_ltP_hat)
    dF_hat = project_divfree(np.fft.fftn(dF_real, axes=(1, 2, 3)) / (N**3))
    dF_leK_hat = np.where(mask_K[None], dF_hat, 0.0)
    norm_dF_leK = float(np.sqrt(np.sum(np.abs(dF_leK_hat)**2)))
    dT_bu = float(np.real(np.sum(np.conj(u_hat) * dF_leK_hat)))

    EM_geP = 0.5 * float(np.sum(np.abs(B_hat[:, mask_geP])**2))
    EM_gePK = 0.5 * float(np.sum(np.abs(B_hat[:, mask_gePK])**2))
    EM_b1 = 0.5 * float(np.sum(np.abs(B_hat[:, (kmag >= P_cut - 1e-9) & (kmag <= P_cut + K_cut + 1e-9)])**2))
    EM_b2 = 0.5 * float(np.sum(np.abs(B_hat[:, (kmag >= P_cut - K_cut - 1e-9) & (kmag < P_cut - 1e-9)])**2))

    # Check single-mode bound for EVERY wavevector 0 < |k| <= K_cut!
    k_idx = np.argwhere(mask_K)
    max_single_ratio = 0.0
    for ix, iy, iz in k_idx:
        k_len = float(kmag[ix, iy, iz])
        Fk_mag = float(np.linalg.norm(dF_hat[:, ix, iy, iz]))
        em_b1_k = 0.5 * float(np.sum(np.abs(B_hat[:, (kmag >= P_cut - 1e-9) & (kmag <= P_cut + k_len + 1e-9)])**2))
        em_b2_k = 0.5 * float(np.sum(np.abs(B_hat[:, (kmag >= P_cut - k_len - 1e-9) & (kmag < P_cut - 1e-9)])**2))
        Fk_bound = k_len * (EM_geP + 2.0 * math.sqrt(em_b1_k * em_b2_k))
        assert Fk_mag <= Fk_bound + 1e-12
        if Fk_bound > 0:
            max_single_ratio = max(max_single_ratio, Fk_mag / Fk_bound)

    bound_F_tight = Lambda_K * (EM_geP + 2.0 * math.sqrt(EM_b1 * EM_b2))
    bound_F_simple = 2.0 * Lambda_K * EM_gePK
    assert norm_dF_leK > 1e-10, f"non-trivial Lorentz force check failed for {case_name}"
    assert norm_dF_leK <= bound_F_tight + 1e-12 <= bound_F_simple + 1e-12
    assert abs(dT_bu) <= bound_F_tight * U_leK + 1e-12

    # Theorem 2c: total induction flux Pi_M^(g) = Pi_str + Pi_adv with piecewise-linear ramp g_P
    gP = np.clip(2.0 * kmag / P_cut - 1.0, 0.0, 1.0)
    str_real = compute_bdotgrad_f(B, u_hat)
    adv_real = -compute_bdotgrad_f(u, B_hat)
    str_hat = np.fft.fftn(str_real, axes=(1, 2, 3)) / (N**3)
    adv_hat = np.fft.fftn(adv_real, axes=(1, 2, 3)) / (N**3)
    Pi_str = float(np.real(np.sum(gP[None] * np.conj(B_hat) * str_hat)))
    Pi_adv = float(np.real(np.sum(gP[None] * np.conj(B_hat) * adv_hat)))
    Pi_tot = Pi_str + Pi_adv

    EM_geP2 = 0.5 * float(np.sum(np.abs(B_hat[:, kmag >= P_cut / 2.0 - 1e-9])**2))
    EM_geP2K = 0.5 * float(np.sum(np.abs(B_hat[:, kmag >= P_cut / 2.0 - K_cut - 1e-9])**2))
    EM_shell = 0.5 * float(np.sum(np.abs(B_hat[:, (kmag >= P_cut / 2.0 - K_cut - 1e-9) & (kmag <= P_cut + K_cut + 1e-9)])**2))
    bound_Pi_str = 2.0 * Lambda_K * U_leK * math.sqrt(EM_geP2 * EM_geP2K)
    bound_Pi_adv = 2.0 * (1.0 + K_cut / P_cut) * Lambda_K * U_leK * EM_shell
    bound_Pi_simple = 4.5 * Lambda_K * U_leK * EM_geP2K
    assert abs(Pi_str) <= bound_Pi_str + 1e-12
    assert abs(Pi_adv) <= bound_Pi_adv + 1e-12
    assert abs(Pi_tot) <= bound_Pi_str + bound_Pi_adv + 1e-12 <= bound_Pi_simple + 1e-12

    print(f"  [{case_name:26s}] kappa_B={flatness:6.2f} | "
          f"max(|F_k|/bnd)={max_single_ratio:.4f}, "
          f"||dF||/bnd={norm_dF_leK/bound_F_tight:.4f}, "
          f"|dT_bu|/bnd={abs(dT_bu)/(bound_F_tight*U_leK):.4f}, "
          f"|Pi_tot|/bnd={abs(Pi_tot)/bound_Pi_simple:.4f} (PASS)")

print("  [PASS] All Theorem 2 bounds verified across Gaussian & intermittent fields.")

# =============================================================================
# PART 3: THEOREM 3 — RESISTIVE DISSIPATION & TEARING-CASCADE TRILEMMA
# =============================================================================
print("\n" + "=" * 78)
print("PART 3: Theorem 3 — Exact All-n Exponent Cancellation & Forced Trilemma")
print("=" * 78)

# Verify exact all-n cancellation: gamma_*(n)*(beta_n - 1) + (3/4)*(3 - beta_n) - 1 == 0
# exact Pm exponent: p_*(n)*(beta_n - 1) - (3/4)*(3 - beta_n) == -2n/(4n+1)
# exact break-wavenumber shift k_break(alpha, n) reaching Rm^{3/4} at alpha = 5/3 for all n > 0
# and exact Branch (iii) cutoff exponent 3/4 + (alpha-1)*(n+1)*(4n+1)/(8*n*(2n+1))
for n_val in (0.5, 1.0, 2.0, 3.0, 5.0):
    gamma_star = (n_val + 1.0) / (2.0 * (2.0 * n_val + 1.0))
    p_star = n_val / (2.0 * (2.0 * n_val + 1.0))
    beta_n = 1.0 + 2.0 * (2.0 * n_val + 1.0) / (4.0 * n_val + 1.0)

    rm_exp = gamma_star * (beta_n - 1.0) + 0.75 * (3.0 - beta_n) - 1.0
    pm_exp = p_star * (beta_n - 1.0) - 0.75 * (3.0 - beta_n)
    pm_exp_exact = -2.0 * n_val / (4.0 * n_val + 1.0)
    assert abs(rm_exp) < 1e-15
    assert abs(pm_exp - pm_exp_exact) < 1e-15

    # Break wavenumber exponents when matching outer-scale M(k) ~ k^-alpha to O(1)-flux tearing cascade
    # k_break * L ~ Rm^{a_Rm} * Pm^{a_Pm}
    a_Rm_32 = ((n_val + 1.0) / (4.0 * n_val + 1.0)) / (beta_n - 1.5)
    a_Pm_32 = (n_val / (4.0 * n_val + 1.0)) / (beta_n - 1.5)
    a_Rm_53 = ((n_val + 1.0) / (4.0 * n_val + 1.0)) / (beta_n - 5.0 / 3.0)
    a_Pm_53 = (n_val / (4.0 * n_val + 1.0)) / (beta_n - 5.0 / 3.0)
    assert abs(a_Rm_53 - 0.75) < 1e-15, "At alpha=5/3, Rm exponent must equal 3/4 identically for all n!"
    assert abs(a_Pm_53 - 3.0 * n_val / (4.0 * (n_val + 1.0))) < 1e-15

    # Branch (iii) resistive cutoff exponent if break stays at k_* with slope -beta_n and f_M = Theta(1)
    kd_exp_32_direct = (1.0 - gamma_star * (beta_n - 1.5)) / (3.0 - beta_n)
    kd_exp_32_formula = 0.75 + 0.5 * (n_val + 1.0) * (4.0 * n_val + 1.0) / (8.0 * n_val * (2.0 * n_val + 1.0))
    assert abs(kd_exp_32_direct - kd_exp_32_formula) < 1e-15

    print(f"  n={n_val:3.1f}: beta_n={beta_n:.4f}, gamma_*={gamma_star:.4f}, p_*={p_star:.4f} | "
          f"Rm_cancel={rm_exp:+.1e}, Pm_exp={pm_exp:+.4f} | "
          f"k_break(alpha=3/2): Rm^{a_Rm_32:.4f} Pm^{a_Pm_32:.4f} | "
          f"k_break(alpha=5/3): Rm^{a_Rm_53:.4f} Pm^{a_Pm_53:+.4f} (>= k_nu) | "
          f"k_d(iii,3/2): Rm^{kd_exp_32_formula:.4f}")

# Verify exact fractions for n=1 and n=2 (both Branch ii and Branch iii)
assert abs(((1.0+1)/(4*1+1)) / (11/5 - 3/2) - 4/7) < 1e-15
assert abs((1.0/(4*1+1)) / (11/5 - 3/2) - 2/7) < 1e-15
assert abs(((2.0+1)/(4*2+1)) / (19/9 - 3/2) - 6/11) < 1e-15
assert abs((2.0/(4*2+1)) / (19/9 - 3/2) - 4/11) < 1e-15
assert abs((0.75 + 0.5 * (1.0+1)*(4*1+1)/(8*1*(2*1+1))) - 23/24) < 1e-15
assert abs((0.75 + 0.5 * (2.0+1)*(4*2+1)/(8*2*(2*2+1))) - 147/160) < 1e-15
print("  [PASS] Exact all-n cancellation (Rm^0), MLB recovery (Rm^{4/7}Pm^{2/7} for n=1,alpha=3/2),")
print("         new n=2 break (Rm^{6/11}Pm^{4/11}), universal alpha>=5/3 elimination, and")
print("         Branch (iii) cutoff exponents (Rm^{23/24} for n=1, Rm^{147/160} for n=2) verified.")

# =============================================================================
# PART 4: THEOREM 4 — MOMENT-BIAS ASYMPTOTICS & GKS22 PUBLISHED DATA REANALYSIS
# =============================================================================
print("\n" + "=" * 78)
print("PART 4: Theorem 4 — Moment-Bias Asymptotics & GKS22 Spectral Reanalysis")
print("=" * 78)

def model_scales(alpha, beta, p_ir, Rm_list, Pm=10.0, kp=5.0, C_star=1.0, C_d=0.5):
    rows = []
    for Rm in Rm_list:
        kstar = max(kp * 1.1, C_star * (Rm**0.3) * (Pm**0.2))
        kd = max(kstar * 1.5, C_d * (Rm / Pm)**0.75)
        k = np.geomspace(1.0, 10.0 * kd, 40000)
        M = np.where(k < kp, (k / kp)**p_ir,
                     np.where(k < kstar, (k / kp)**(-alpha),
                              (kstar / kp)**(-alpha) * (k / kstar)**(-beta))) * np.exp(-(k / kd)**2)
        EM = float(np.trapezoid(M, k))
        k_int = EM / float(np.trapezoid(M / k, k))
        k_ec = float(np.trapezoid(k * M, k)) / EM
        k_geo = math.exp(float(np.trapezoid(np.log(k) * M, k)) / EM)
        cdf = integrate.cumulative_trapezoid(M, k, initial=0.0) / EM
        k_med = float(np.interp(0.5, cdf, k))
        kpkM = float(k[np.argmax(k * M)])
        F_ge = float(np.trapezoid(M[k >= kstar], k[k >= kstar])) / EM
        kec_ge = float(np.trapezoid((k * M)[k >= kstar], k[k >= kstar])) / float(np.trapezoid(k * M, k))
        rows.append((Rm, kstar, kd, kpkM, k_int, k_geo, k_med, k_ec, F_ge, kec_ge))
    return rows

Rm_scan = [1e3, 1e4, 5e4, 1e6, 1e8, 1e10]
for lbl, al, be in [
    ("Outer-scale alpha=3/2, beta=19/9", 1.5, 19.0 / 9.0),
    ("Outer-scale alpha=5/3, beta=19/9", 5.0 / 3.0, 19.0 / 9.0),
    ("Log-flat    alpha=1,   beta=19/9", 1.0, 19.0 / 9.0),
    ("Tearing-loc alpha=0,   beta=19/9", 0.0, 19.0 / 9.0),
    ("Pure IK     alpha=3/2, beta=3/2 ", 1.5, 1.5),
]:
    rows = model_scales(al, be, 1.5, Rm_scan)
    r1e4, r5e4, r1e8, r1e10 = rows[1], rows[2], rows[4], rows[5]
    e_gks = lambda i: math.log(r5e4[i] / r1e4[i]) / math.log(5.0)
    e_asy = lambda i: math.log(r1e10[i] / r1e8[i]) / math.log(100.0)
    print(f"\nModel: {lbl}")
    print(f"  Rm=5e4 : kp(kM)={r5e4[3]:5.1f}, k_int={r5e4[4]:5.2f}, k_geo={r5e4[5]:5.2f}, k_med={r5e4[6]:5.2f}, k_ec={r5e4[7]:6.2f} | F>=k*={r5e4[8]:.3f}, kec>=k*={r5e4[9]:.3f}")
    print(f"  Rm=1e10: kp(kM)={r1e10[3]:5.1f}, k_int={r1e10[4]:5.2f}, k_geo={r1e10[5]:5.2f}, k_med={r1e10[6]:5.2f}, k_ec={r1e10[7]:6.2f} | F>=k*={r1e10[8]:.3f}, kec>=k*={r1e10[9]:.3f}")
    print(f"  Exponents [1e4->5e4]:  k_int={e_gks(4):+.3f}, k_geo={e_gks(5):+.3f}, k_med={e_gks(6):+.3f}, k_ec={e_gks(7):+.3f}")
    print(f"  Exponents [1e8->1e10]: k_int={e_asy(4):+.3f}, k_geo={e_asy(5):+.3f}, k_med={e_asy(6):+.3f}, k_ec={e_asy(7):+.3f}")

# Verify asymptotic divergence of k_ec while k_med, k_int saturate for outer-scale alpha=3/2, 5/3!
r_32 = model_scales(1.5, 19.0 / 9.0, 1.5, [1e8, 1e10])
assert math.log(r_32[1][6] / r_32[0][6]) / math.log(100.0) < 0.02  # k_med saturates
assert math.log(r_32[1][7] / r_32[0][7]) / math.log(100.0) > 0.15  # k_ec still diverges (> (2-3/2)*0.3 = 0.15)!

# Digitized published spectra from GKS22 (arXiv:2201.07757) Figs. 5(b) and 6(b)
# Format: key: (Rm_sat, Pm, [k/(2*pi)], [M(k) normalized by rho0 u_rms,sat^2]); k_star = Rm_sat^0.3 * Pm^0.2
# Strictly truncated before frame borders and verified strictly decreasing for k >= 12.
# Matched-range (k <= 254) cross-panel agreement on d2 (fig5b vs fig6b) is <= 0.20% on all 5 moments.
GKS22_SPECTRA = {
    'fig5b:a2_280_Pm10': (760, 10, [1, 2, 3, 4, 5, 6, 7, 9, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 34, 35, 36, 38, 39, 41, 43, 44, 46, 48, 50, 52, 54], [2.8710e-02, 3.2638e-02, 2.7162e-02, 3.3027e-02, 3.2063e-02, 2.5448e-02, 2.2471e-02, 1.8155e-02, 1.0779e-02, 9.6890e-03, 6.6315e-03, 5.6179e-03, 5.1402e-03, 4.5120e-03, 3.6889e-03, 3.2962e-03, 2.8089e-03, 2.5099e-03, 2.1772e-03, 1.8554e-03, 1.5905e-03, 1.3554e-03, 1.1969e-03, 1.1147e-03, 9.0063e-04, 7.6296e-04, 6.4252e-04, 5.6068e-04, 4.2190e-04, 3.7476e-04, 3.3886e-04, 2.2784e-04, 1.9648e-04, 1.4438e-04, 1.0801e-04, 9.1497e-05, 6.7638e-05, 4.9411e-05, 3.5883e-05, 2.6842e-05, 2.1945e-05]),
    'fig5b:b2_560_Pm10': (1890, 10, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 28, 29, 31, 32, 34, 36, 37, 39, 41, 43, 46, 48, 50, 53, 56, 58, 61, 65, 68, 71, 75], [1.1584e-02, 1.6909e-02, 2.1815e-02, 2.5448e-02, 1.9263e-02, 1.9960e-02, 1.7111e-02, 1.4240e-02, 1.4240e-02, 1.2876e-02, 1.1236e-02, 9.9213e-03, 9.0241e-03, 7.9213e-03, 7.1624e-03, 6.3245e-03, 5.7186e-03, 5.2947e-03, 4.7874e-03, 4.2778e-03, 3.8224e-03, 3.4357e-03, 3.1250e-03, 2.8934e-03, 2.6789e-03, 2.4223e-03, 1.9803e-03, 1.8013e-03, 1.4990e-03, 1.3879e-03, 1.1214e-03, 9.1136e-04, 8.3387e-04, 6.9396e-04, 5.6401e-04, 4.8637e-04, 3.6382e-04, 2.9395e-04, 2.4318e-04, 1.7977e-04, 1.3608e-04, 1.1258e-04, 8.2731e-05, 5.6290e-05, 4.3890e-05, 3.3421e-05, 2.2471e-05]),
    'fig5b:c2_1120_Pm10': (9400, 10, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 23, 24, 26, 28, 30, 32, 34, 37, 40, 42, 46, 49, 52, 56, 60, 65, 69, 74, 80, 85, 91, 98, 105, 113, 121, 130, 139], [9.0296e-03, 1.5472e-02, 1.9037e-02, 2.1815e-02, 1.8263e-02, 2.0439e-02, 1.8155e-02, 1.5472e-02, 1.5843e-02, 1.3989e-02, 1.2353e-02, 1.1711e-02, 1.0403e-02, 9.4621e-03, 8.6064e-03, 7.9213e-03, 7.0781e-03, 6.5923e-03, 5.6848e-03, 5.1098e-03, 4.2525e-03, 3.9373e-03, 3.4357e-03, 3.1250e-03, 2.6631e-03, 2.3239e-03, 2.0520e-03, 1.7281e-03, 1.4553e-03, 1.2699e-03, 1.0444e-03, 8.9531e-04, 7.6750e-04, 6.3121e-04, 5.2530e-04, 4.1941e-04, 3.5321e-04, 2.8537e-04, 2.1988e-04, 1.7977e-04, 1.3934e-04, 1.0059e-04, 7.7972e-05, 5.6624e-05, 4.1121e-05, 2.8650e-05, 2.1687e-05]),
    'fig5b:d2_2240_Pm10': (48000, 10, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19, 21, 23, 25, 27, 30, 33, 36, 39, 43, 47, 51, 56, 61, 67, 73, 80, 87, 95, 104, 114, 124, 136, 149, 163, 178, 194, 213, 232, 254], [9.9186e-03, 1.8591e-02, 1.7213e-02, 2.3702e-02, 2.5149e-02, 2.1815e-02, 2.0318e-02, 1.8701e-02, 1.9843e-02, 1.6223e-02, 1.5199e-02, 1.3825e-02, 1.2353e-02, 1.1992e-02, 1.0040e-02, 9.6317e-03, 8.7089e-03, 7.4216e-03, 6.7105e-03, 5.6512e-03, 4.9022e-03, 4.2024e-03, 3.5601e-03, 2.9628e-03, 2.5248e-03, 2.1516e-03, 1.8227e-03, 1.5441e-03, 1.3004e-03, 1.0822e-03, 9.2222e-04, 7.6750e-04, 6.3873e-04, 5.2843e-04, 4.3977e-04, 3.5742e-04, 2.9395e-04, 2.3609e-04, 1.9074e-04, 1.4961e-04, 1.1735e-04, 9.1497e-05, 7.0085e-05, 5.3684e-05, 3.8986e-05, 2.8650e-05, 2.1687e-05]),
    'fig6b:d1_2240_Pm1': (50000, 1, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22, 24, 27, 30, 33, 37, 41, 45, 50, 56, 62, 69, 76, 84, 94, 104, 115, 128, 142, 158, 175, 194, 215, 239, 265, 294, 327, 362, 402], [5.1237e-03, 1.4336e-02, 1.3467e-02, 1.8093e-02, 1.9902e-02, 1.6913e-02, 1.5990e-02, 1.4766e-02, 1.5888e-02, 1.2776e-02, 1.2378e-02, 1.1018e-02, 9.9729e-03, 9.7733e-03, 8.1099e-03, 7.8298e-03, 6.7914e-03, 5.6792e-03, 5.0380e-03, 4.2284e-03, 3.4752e-03, 2.9491e-03, 2.5033e-03, 2.0342e-03, 1.7225e-03, 1.4229e-03, 1.1441e-03, 9.2168e-04, 7.5478e-04, 6.1793e-04, 5.0123e-04, 4.0916e-04, 3.2033e-04, 2.5741e-04, 2.0395e-04, 1.5665e-04, 1.2071e-04, 9.0947e-05, 6.8836e-05, 5.0299e-05, 3.6051e-05, 2.5138e-05, 1.7064e-05, 1.1023e-05, 6.9646e-06, 4.3355e-06, 2.7169e-06]),
    'fig6b:d2_2240_Pm10': (48000, 10, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22, 24, 27, 30, 33, 36, 40, 45, 50, 55, 61, 68, 75, 83, 92, 102, 113, 126, 139, 154, 171, 190, 210, 233, 258, 283, 317, 352, 390], [1.0059e-02, 1.8769e-02, 1.7545e-02, 2.3922e-02, 2.5179e-02, 2.2036e-02, 2.0428e-02, 1.8680e-02, 2.0002e-02, 1.6242e-02, 1.5281e-02, 1.3871e-02, 1.2433e-02, 1.2006e-02, 1.0110e-02, 9.7134e-03, 8.4252e-03, 6.9426e-03, 6.2499e-03, 5.2199e-03, 4.2275e-03, 3.5875e-03, 2.9861e-03, 2.5309e-03, 2.0958e-03, 1.6890e-03, 1.3648e-03, 1.1305e-03, 9.2867e-04, 7.5532e-04, 6.0588e-04, 4.8914e-04, 3.8851e-04, 3.0851e-04, 2.4398e-04, 1.8523e-04, 1.4214e-04, 1.0861e-04, 8.0803e-05, 5.8050e-05, 4.2337e-05, 2.9576e-05, 2.0104e-05, 1.3999e-05, 7.3987e-06, 4.5025e-06, 2.8005e-06]),
    'fig6b:d3_2240_Pm50': (43000, 50, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22, 24, 27, 29, 32, 36, 40, 44, 49, 54, 60, 66, 73, 81, 89, 99, 109, 121, 134, 148, 164, 181, 200, 221, 246, 271, 300, 332, 367], [1.7268e-02, 2.8048e-02, 2.4602e-02, 2.7574e-02, 2.7500e-02, 2.3600e-02, 2.2093e-02, 2.0502e-02, 2.1110e-02, 1.8090e-02, 1.6689e-02, 1.4855e-02, 1.3646e-02, 1.3242e-02, 1.1042e-02, 1.0609e-02, 9.2471e-03, 7.8857e-03, 7.2041e-03, 6.0760e-03, 4.9209e-03, 4.5368e-03, 3.7095e-03, 3.0043e-03, 2.5370e-03, 2.1535e-03, 1.7619e-03, 1.4354e-03, 1.1944e-03, 1.0040e-03, 8.0703e-04, 6.4664e-04, 5.2068e-04, 4.1210e-04, 3.3115e-04, 2.5130e-04, 1.9210e-04, 1.4510e-04, 1.0659e-04, 7.6714e-05, 5.4077e-05, 3.7379e-05, 2.1084e-05, 1.3988e-05, 8.4969e-06, 4.8682e-06, 2.9760e-06]),
    'fig6b:d4_2240_Pm100': (43000, 100, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 13, 17, 19, 21, 23, 25, 28, 33, 37, 41, 45, 49, 54, 60, 66, 72, 80, 88, 97, 107, 117, 129, 142, 157, 173, 189, 216, 231, 254, 280, 309, 340], [3.6467e-03, 9.2695e-03, 1.1345e-02, 1.9858e-02, 2.0902e-02, 1.8746e-02, 1.8612e-02, 1.7357e-02, 1.8860e-02, 1.7225e-02, 1.3057e-02, 9.1869e-03, 7.9039e-03, 7.3285e-03, 6.3092e-03, 5.4463e-03, 4.4306e-03, 3.7409e-03, 3.0849e-03, 2.6122e-03, 2.2114e-03, 1.9055e-03, 1.5600e-03, 1.2982e-03, 1.0966e-03, 9.1583e-04, 7.3642e-04, 5.9230e-04, 4.7773e-04, 3.7757e-04, 3.0104e-04, 2.3001e-04, 1.7517e-04, 1.2897e-04, 8.4705e-05, 6.2194e-05, 3.3342e-05, 2.5504e-05, 1.5906e-05, 9.3296e-06, 5.2050e-06, 3.2123e-06]),
}

# Verify strict monotonic decay of M(k) for k >= 12 (zero off-curve digitization artifacts)
for key, (Rm, Pm, ks, Ms) in GKS22_SPECTRA.items():
    for i in range(1, len(ks)):
        if ks[i] >= 12:
            assert Ms[i] < Ms[i - 1], f"Non-monotonic tail glitch in {key} at k={ks[i]}"

def analyze_gks(ks, Ms, kstar, kmax_override=None):
    ks = np.asarray(ks, dtype=float)
    Ms = np.asarray(Ms, dtype=float)
    k_hi = int(ks[-1]) if kmax_override is None else int(kmax_override)
    k = np.arange(1, k_hi + 1, dtype=float)
    M = np.exp(np.interp(np.log(k), np.log(ks), np.log(Ms)))
    kM = k * M
    EM = float(np.sum(M))
    k_int = EM / float(np.sum(M / k))
    k_ec = float(np.sum(k * M)) / EM
    k_geo = math.exp(float(np.sum(np.log(k) * M)) / EM)
    k_J = math.sqrt(float(np.sum(k**2 * M)) / EM)
    cdf = np.cumsum(M) / EM
    q25, q50, q75, q90 = [float(np.interp(q, cdf, k)) for q in (0.25, 0.50, 0.75, 0.90)]
    kpM = float(k[np.argmax(M)])
    kpkM = float(k[np.argmax(kM)])
    F_ge = float(np.sum(M[k >= kstar])) / EM
    kec_ge = float(np.sum((k * M)[k >= kstar])) / float(np.sum(k * M))
    m_10_40 = (k >= 10.0) & (k <= 40.0)
    alpha_10_40 = float(-np.polyfit(np.log10(k[m_10_40]), np.log10(M[m_10_40]), 1)[0]) if m_10_40.sum() >= 3 else float("nan")
    hi = min(kstar, 40.0)
    m_kstar = (k >= 10.0) & (k <= hi)
    alpha_kstar = float(-np.polyfit(np.log10(k[m_kstar]), np.log10(M[m_kstar]), 1)[0]) if m_kstar.sum() >= 3 else float("nan")
    # Exact Wiener-Khinchin S(r) at r = lambda_* = 1/(2*pi*kstar) (i.e. kr = k/kstar)
    S_lam = float(np.sum(M * w_kernel(k / kstar))) / EM
    return dict(kpM=kpM, kpkM=kpkM, k_int=k_int, k_geo=k_geo, q25=q25, q50=q50, q75=q75, q90=q90,
                k_ec=k_ec, k_J=k_J, F_ge=F_ge, kec_ge=kec_ge, alpha_10_40=alpha_10_40,
                alpha_kstar=alpha_kstar, S_lam=S_lam)

print("\n" + "-" * 78)
print("GKS22 Published Spectra Reanalysis (Figs. 5b & 6b, wavenumbers in units of 2*pi/L):")
print("-" * 78)
print(f"{'Run':20s} {'Rm':>6s} {'k*':>5s} | {'kpM':>3s} {'kpkM':>4s} {'k_int':>5s} {'k_geo':>5s} {'k_med':>5s} {'Q75':>5s} {'k_ec':>5s} {'k_J':>5s} | {'F>=k*':>5s} {'kec>=k*':>7s} {'a[10,40]':>8s}")
res_gks = {}
for key, (Rm, Pm, ks, Ms) in GKS22_SPECTRA.items():
    kstar = (Rm**0.3) * (Pm**0.2)
    m = analyze_gks(ks, Ms, kstar)
    res_gks[key] = (Rm, m)
    print(f"{key:20s} {Rm:6d} {kstar:5.1f} | {m['kpM']:3.0f} {m['kpkM']:4.0f} "
          f"{m['k_int']:5.2f} {m['k_geo']:5.2f} {m['q50']:5.2f} {m['q75']:5.1f} {m['k_ec']:5.2f} {m['k_J']:5.2f} | "
          f"{m['F_ge']:5.3f} {m['kec_ge']:7.3f} {m['alpha_10_40']:8.2f}")

# Verify internal cross-panel consistency of d2 (fig5b vs fig6b) on matched range k <= 254 within <= 0.5%!
m5d2 = res_gks['fig5b:d2_2240_Pm10'][1]
m6d2 = res_gks['fig6b:d2_2240_Pm10'][1]
Rm_d2, Pm_d2, ks6_d2, Ms6_d2 = GKS22_SPECTRA['fig6b:d2_2240_Pm10']
m6d2_254 = analyze_gks(ks6_d2, Ms6_d2, (Rm_d2**0.3) * (Pm_d2**0.2), kmax_override=254)
for kname in ("k_int", "k_geo", "q50", "k_ec", "k_J"):
    assert abs(m5d2[kname] - m6d2_254[kname]) / m6d2_254[kname] < 0.005
assert abs(m5d2['F_ge'] - m6d2['F_ge']) < 0.005
print(f"\nMatched-range (k <= 254) cross-panel check on d2 (fig5b vs fig6b): "
      f"k_int={abs(m5d2['k_int']-m6d2_254['k_int'])/m6d2_254['k_int']*100:.2f}%, "
      f"k_geo={abs(m5d2['k_geo']-m6d2_254['k_geo'])/m6d2_254['k_geo']*100:.2f}%, "
      f"k_med={abs(m5d2['q50']-m6d2_254['q50'])/m6d2_254['q50']*100:.2f}%, "
      f"k_ec={abs(m5d2['k_ec']-m6d2_254['k_ec'])/m6d2_254['k_ec']*100:.2f}%, "
      f"k_J={abs(m5d2['k_J']-m6d2_254['k_J'])/m6d2_254['k_J']*100:.2f}%")

# Verify scaling exponents for Pm=10 from c2 (Rm=9400) -> d2 (Rm=48000)
# Show both fig6b:d2 (resolving full UV tail to k=390) and fig5b:d2 (truncated at Fig. 5b floor k=254)
Rm_c, mc = res_gks['fig5b:c2_1120_Pm10']
Rm_d, md6 = res_gks['fig6b:d2_2240_Pm10']
_, md5 = res_gks['fig5b:d2_2240_Pm10']
dl = math.log(Rm_d / Rm_c)
print("\nEffective Rm-scaling exponents in GKS22 Pm=10 (c2 1120^3 -> d2 2240^3, Rm=9400 -> 48000):")
for kname in ("kpkM", "k_int", "k_geo", "q50", "q75", "k_ec", "k_J"):
    exp6 = math.log(md6[kname] / mc[kname]) / dl
    exp5 = math.log(md5[kname] / mc[kname]) / dl
    print(f"  {kname:6s}: {mc[kname]:5.2f} -> {md6[kname]:5.2f} (fig6b, exp={exp6:+.3f}) | {md5[kname]:5.2f} (fig5b k<=254, exp={exp5:+.3f})")

# Verify Theorem 3 global resistive dissipation consistency between Table 1, Fig. 11(a), and k_J (c2 -> d2):
# From GKS22 Table 1: c2 (u_sat=0.15, B_sat=0.13, Rm=9400), d2 (u_sat=0.18, B_sat=0.17, Rm=48000)
# From GKS22 Fig. 11(a): epsK/epsM = 1.31 (fM=0.433) for c2; 2.61 (fM=0.277) for d2
chi_c2, chi_d2 = (0.13 / 0.15)**2, (0.17 / 0.18)**2
fM_c2, fM_d2 = 1.0 / (1.0 + 1.31), 1.0 / (1.0 + 2.61)
kJ_ratio_pred = math.sqrt((fM_d2 / fM_c2) * (chi_c2 / chi_d2) * (48000.0 / 9400.0))
kJ_ratio_meas6 = md6['k_J'] / mc['k_J']
kJ_ratio_meas5 = md5['k_J'] / mc['k_J']
fM_exp = math.log(fM_d2 / fM_c2) / dl
print(f"\nTheorem 3 consistency check (c2 -> d2, Pm=10):")
print(f"  f_M = eps_M/eps drops {fM_c2:.3f} -> {fM_d2:.3f} (effective exponent {fM_exp:+.3f})")
print(f"  Predicted k_J(d2)/k_J(c2) from sqrt((fM/chi)*Rm)  = {kJ_ratio_pred:.3f}")
print(f"  Measured  k_J(d2)/k_J(c2) [fig6b d2, k<=390]      = {kJ_ratio_meas6:.3f} (rel diff {abs(kJ_ratio_meas6-kJ_ratio_pred)/kJ_ratio_pred*100:.1f}%)")
print(f"  Measured  k_J(d2)/k_J(c2) [fig5b d2, k<=254]      = {kJ_ratio_meas5:.3f} (rel diff {abs(kJ_ratio_meas5-kJ_ratio_pred)/kJ_ratio_pred*100:.1f}%)")
assert abs(kJ_ratio_meas6 - kJ_ratio_pred) / kJ_ratio_pred < 0.05
assert abs(kJ_ratio_meas5 - kJ_ratio_pred) / kJ_ratio_pred < 0.05

# Verify Theorem 1a lower bound on all digitized GKS22 spectra!
for key, (Rm, Pm, ks, Ms) in GKS22_SPECTRA.items():
    m = res_gks[key][1]
    lb = (m['S_lam'] - float(w_kernel(1.0))) / (c2 - float(w_kernel(1.0)))
    assert m['F_ge'] >= lb - 1e-12

# =============================================================================
# PART 5: THEOREM 5 — MULTI-SCALE NONLOCAL-TO-LOCAL INDUCTION-FLUX THEOREM
#         & UNCONDITIONAL SPECTRAL-MOMENT BROADNESS HIERARCHY
# =============================================================================
print("\n" + "=" * 78)
print("PART 5: Theorem 5 — Multi-Scale Nonlocal-to-Local Flux & Moment Hierarchy")
print("=" * 78)

# 5a. Exact high-pass Ohmic-budget constants c_g = max_{s in [0,1]} (1 - g(s)) * s^2
#     and exact C^3 radial Hermite filter kernel constant C_{psi,3} = int |y| |grad K_1(y)| d^3y
res_lin = optimize.minimize_scalar(
    lambda s: -((1.0 - max(0.0, min(1.0, 2.0 * s - 1.0))) * s**2),
    bounds=(0.5, 1.0), method="bounded", options={"xatol": 1e-14}
)
cg_lin = -res_lin.fun
assert abs(cg_lin - 8.0 / 27.0) < 1e-14
assert abs(res_lin.x - 2.0 / 3.0) < 1e-7

t_poly = np.poly1d([2.0, -1.0])  # t = 2s - 1
psi3_poly = 1.0 - (t_poly**4) * (35.0 - 84.0 * t_poly + 70.0 * (t_poly**2) - 20.0 * (t_poly**3))
res_h3 = optimize.minimize_scalar(
    lambda s: -(float(psi3_poly(s)) * s**2),
    bounds=(0.5, 1.0), method="bounded", options={"xatol": 1e-14}
)
cg_h3 = -res_h3.fun

# Exact 3D radial inverse Fourier transform K_1(r) = (1/(2*pi^2*r)) int_0^1 s psi_3(s) sin(s r) ds
f3_poly = np.poly1d([1.0, 0.0]) * psi3_poly
p3_derivs = [np.polyder(f3_poly, m) for m in range(9)]
jumps05 = [float(p3_derivs[m](0.5)) - (0.5 if m == 0 else (1.0 if m == 1 else 0.0)) for m in range(9)]
jumps10 = [-float(p3_derivs[m](1.0)) for m in range(9)]
for m in range(4):
    assert abs(jumps05[m]) < 1e-12 and abs(jumps10[m]) < 1e-12, "C^3 filter jumps m=0..3 must vanish!"

xi_gl, wi_gl = np.polynomial.legendre.leggauss(96)
xs_gl = np.concatenate([0.25 + 0.25 * xi_gl, 0.75 + 0.25 * xi_gl])
ws_gl = np.concatenate([0.25 * wi_gl, 0.25 * wi_gl])
ps_gl = np.concatenate([np.ones_like(xi_gl), psi3_poly(0.75 + 0.25 * xi_gl)])

def K1_dK1_quad(r_arr):
    xr = r_arr[:, None] * xs_gl[None, :]
    F = np.sum((ws_gl * xs_gl * ps_gl)[None, :] * np.sin(xr), axis=1)
    dF = np.sum((ws_gl * (xs_gl**2) * ps_gl)[None, :] * np.cos(xr), axis=1)
    c = 1.0 / (2.0 * np.pi**2)
    return c * F / r_arr, c * (r_arr * dF - F) / (r_arr**2)

def K1_dK1_closed(r_arr):
    F = np.zeros_like(r_arr)
    dF = np.zeros_like(r_arr)
    for k_ord in range(4, 9):
        if k_ord % 2 == 0:
            m = k_ord // 2
            sgn = (-1)**(m + 1)
            c10, c05 = -sgn * jumps10[k_ord], -sgn * jumps05[k_ord]
            F += (c10 * np.cos(r_arr) + c05 * np.cos(0.5 * r_arr)) / (r_arr**(k_ord + 1))
            dF += ((-c10 * np.sin(r_arr) - 0.5 * c05 * np.sin(0.5 * r_arr)) / (r_arr**(k_ord + 1))
                   - (k_ord + 1) * (c10 * np.cos(r_arr) + c05 * np.cos(0.5 * r_arr)) / (r_arr**(k_ord + 2)))
        else:
            m = (k_ord - 1) // 2
            sgn = (-1)**m
            c10, c05 = -sgn * jumps10[k_ord], -sgn * jumps05[k_ord]
            F += (c10 * np.sin(r_arr) + c05 * np.sin(0.5 * r_arr)) / (r_arr**(k_ord + 1))
            dF += ((c10 * np.cos(r_arr) + 0.5 * c05 * np.cos(0.5 * r_arr)) / (r_arr**(k_ord + 1))
                   - (k_ord + 1) * (c10 * np.sin(r_arr) + c05 * np.sin(0.5 * r_arr)) / (r_arr**(k_ord + 2)))
    c = 1.0 / (2.0 * np.pi**2)
    return c * F / r_arr, c * (r_arr * dF - F) / (r_arr**2)

r_chk = np.array([10.0, 20.0, 30.0])
kq_chk, dkq_chk = K1_dK1_quad(r_chk)
kc_chk, dkc_chk = K1_dK1_closed(r_chk)
assert np.max(np.abs(kq_chk - kc_chk)) < 1e-15
assert np.max(np.abs(dkq_chk - dkc_chk)) < 1e-15

r_seg1 = np.linspace(1e-4, 30.0, 4000)
r_seg2 = np.linspace(30.0, 400.0, 15000)
r_seg3 = np.linspace(400.0, 4000.0, 20000)
k1_1, dk1_1 = K1_dK1_quad(r_seg1)
k1_2, dk1_2 = K1_dK1_closed(r_seg2)
k1_3, dk1_3 = K1_dK1_closed(r_seg3)
norm_K1 = float(np.trapezoid(4.0 * np.pi * r_seg1**2 * k1_1, r_seg1)
                + np.trapezoid(4.0 * np.pi * r_seg2**2 * k1_2, r_seg2)
                + np.trapezoid(4.0 * np.pi * r_seg3**2 * k1_3, r_seg3))
C_psi3 = float(np.trapezoid(4.0 * np.pi * r_seg1**3 * np.abs(dk1_1), r_seg1)
               + np.trapezoid(4.0 * np.pi * r_seg2**3 * np.abs(dk1_2), r_seg2)
               + np.trapezoid(4.0 * np.pi * r_seg3**3 * np.abs(dk1_3), r_seg3))
tail_ub_psi3 = (16800.0 / math.pi) / (4000.0**2)
assert abs(norm_K1 - 1.0) < 1e-7
assert C_psi3 + tail_ub_psi3 < 33.88
print(f"High-pass Ohmic-budget constants: c_g(lin) = 8/27 = {cg_lin:.12f}, c_g(C^3) = {cg_h3:.12f}")
print(f"C^3 Hermite radial kernel: norm = {norm_K1:.8f}, C_psi3 = {C_psi3:.4f} (tail r>4000 <= {tail_ub_psi3:.2e} < 33.88)")

# 5b-5c. Direct 3D de-aliased (2/3-rule) Fourier MHD verification of Theorem 5b (b1, b2, b3) & 5c
#        at an intermediate velocity cutoff K_mid = 2.5 k0 <= P_5 / 4 (P_5 = 10 k0) with full multiscale u!
dealias_mask = kmag <= (N / 3.0) * k0 - 1e-9

def proj_dealiased(f_hat):
    out = project_divfree(f_hat)
    out[:, ~dealias_mask] = 0.0
    return out

def grad_tensor(F_hat):
    g = np.zeros((3, 3, N, N, N))
    for i in range(3):
        for j, kj in enumerate((kx, ky, kz)):
            g[i, j] = np.fft.ifftn(1j * kj * F_hat[i] * (N**3)).real
    return g

P_5 = 8.0 * k0
K_5 = 2.0 * k0  # K_5 <= P_5 / 4
t_5 = np.clip(2.0 * kmag / P_5 - 1.0, 0.0, 1.0)
g5_lin = t_5
g5_h3 = (t_5**4) * (35.0 - 84.0 * t_5 + 70.0 * (t_5**2) - 20.0 * (t_5**3))
C_psi3_safe = C_psi3 + tail_ub_psi3

L4_vec = lambda F: float(np.mean(np.sum(F**2, axis=0)**2)**0.25)
L4_ten = lambda G: float(np.mean(np.sum(G**2, axis=(0, 1))**2)**0.25)

rng5 = np.random.default_rng(5917)
u5_raw = rng5.standard_normal((3, N, N, N))
u5_hat = proj_dealiased(np.fft.fftn(u5_raw, axes=(1, 2, 3)) / (N**3))
u5_amp = np.where(kmag > 0.0, (np.maximum(kmag, k0) / k0)**(-11.0 / 6.0), 0.0)
u5_hat *= u5_amp[None]
mask_leK5 = (kmag > 0.0) & (kmag <= K_5 + 1e-9)
mask_gtK5 = (kmag > K_5 + 1e-9) & dealias_mask
u5_le_hat = np.where(mask_leK5[None], u5_hat, 0.0)
u5_gt_hat = np.where(mask_gtK5[None], u5_hat, 0.0)
u5_le = np.fft.ifftn(u5_le_hat * (N**3), axes=(1, 2, 3)).real
u5_gt = np.fft.ifftn(u5_gt_hat * (N**3), axes=(1, 2, 3)).real

grad_u5_le = grad_tensor(u5_le_hat)
grad_u5_gt = grad_tensor(u5_gt_hat)
norm_inf_grad_u5_le = float(np.max(np.linalg.svd(
    grad_u5_le.reshape(3, 3, -1).transpose(2, 0, 1), compute_uv=False
)))
Om5_le = float(np.sqrt(np.mean(np.sum(grad_u5_le**2, axis=(0, 1)))))
Om5_gt = float(np.sqrt(np.mean(np.sum(grad_u5_gt**2, axis=(0, 1)))))
U5_gt = float(np.sqrt(np.mean(np.sum(u5_gt**2, axis=0))))

# Dyadic-shell Bernstein-Parseval constant sum_m N(S_m)^{1/2} Omega(S_m)^{1/2} on 0 < |k| <= K_5
dyadic_sum = 0.0
for lo_s, hi_s in ((0.0, k0), (k0, 2.0 * k0)):
    sm = (kmag > lo_s + 1e-9) & (kmag <= hi_s + 1e-9)
    n_sm = int(sm.sum())
    om_sm = float(np.sqrt(np.sum((kmag[sm]**2)[None] * np.abs(u5_le_hat[:, sm])**2)))
    dyadic_sum += math.sqrt(n_sm) * om_sm
wiener_sum = float(np.sum(kmag[mask_leK5] * np.sqrt(np.sum(np.abs(u5_le_hat[:, mask_leK5])**2, axis=0))))
assert wiener_sum <= dyadic_sum + 1e-12 <= math.sqrt(int(mask_leK5.sum())) * Om5_le + 1e-12

print("\n3D De-aliased Fourier MHD verification of Theorem 5b (nonlocal) & 5c (sub-scale residual):")
for cname in ("Gaussian random B", "Intermittent current sheet", "Intermittent flux rope"):
    if cname == "Gaussian random B":
        B5_raw = rng5.standard_normal((3, N, N, N))
    elif cname == "Intermittent current sheet":
        env5 = np.exp(-((X - 0.5) / (L_box / 20.0))**2)
        Bz5 = env5 * np.tanh((X - 0.5) / (L_box / 40.0)) * (1.0 + 0.5 * np.cos(k0 * Y))
        B5_raw = np.stack([0.2 * env5 * np.sin(k0 * Y), 0.3 * env5 * np.sin(k0 * Z), Bz5], axis=0)
    else:
        r2_5 = (X - 0.5)**2 + (Y - 0.5)**2
        env5 = np.exp(-r2_5 / (L_box / 16.0)**2)
        mod5 = 1.0 + 0.6 * np.sin(k0 * Z) + 0.4 * np.cos(2.0 * k0 * Z)
        B5_raw = np.stack([-env5 * mod5 * (Y - 0.5) * 10.0,
                           env5 * mod5 * (X - 0.5) * 10.0,
                           env5 * mod5 * (1.0 - 2.0 * r2_5 / (L_box / 16.0)**2)], axis=0)
    B5_hat = proj_dealiased(np.fft.fftn(B5_raw, axes=(1, 2, 3)) / (N**3))
    B5 = np.fft.ifftn(B5_hat * (N**3), axes=(1, 2, 3)).real

    # Check Theorem 5b(b1) on g5_lin and 5b(b2, b3) + 5c on g5_h3
    Bg_lin = np.fft.ifftn((g5_lin[None] * B5_hat) * (N**3), axes=(1, 2, 3)).real
    Pi_le_lin = (float(np.mean(np.sum(Bg_lin * compute_bdotgrad_f(B5, u5_le_hat), axis=0)))
                 - float(np.mean(np.sum(Bg_lin * compute_bdotgrad_f(u5_le, B5_hat), axis=0))))
    EM5_geP2K = 0.5 * float(np.sum(np.abs(B5_hat[:, kmag >= P_5 / 2.0 - K_5 - 1e-9])**2))
    bnd_b1 = 4.5 * dyadic_sum * EM5_geP2K
    Bg3 = np.fft.ifftn((g5_h3[None] * B5_hat) * (N**3), axes=(1, 2, 3)).real
    psi5_h3 = 1.0 - g5_h3
    Bpsi3_hat = psi5_h3[None] * B5_hat
    Pi_le_h3 = (float(np.mean(np.sum(Bg3 * compute_bdotgrad_f(B5, u5_le_hat), axis=0)))
                - float(np.mean(np.sum(Bg3 * compute_bdotgrad_f(u5_le, B5_hat), axis=0))))
    bnd_b2 = (2.0 + C_psi3_safe) * norm_inf_grad_u5_le * EM5_geP2K

    mask_A5 = (kmag >= P_5 / 2.0 - K_5 - 1e-9) & (kmag <= P_5 + K_5 + 1e-9)
    B5_A = np.fft.ifftn(np.where(mask_A5[None], B5_hat, 0.0) * (N**3), axes=(1, 2, 3)).real
    B5_geP2K = np.fft.ifftn(np.where((kmag >= P_5 / 2.0 - K_5 - 1e-9)[None], B5_hat, 0.0) * (N**3), axes=(1, 2, 3)).real
    bnd_b3 = Om5_le * (L4_vec(Bg3) * L4_vec(B5_geP2K) + 0.5 * C_psi3_safe * (L4_vec(B5_A)**2))
    assert abs(Pi_le_lin) > 1e-10 and abs(Pi_le_h3) > 1e-10
    assert abs(Pi_le_lin) <= bnd_b1 + 1e-12
    assert abs(Pi_le_h3) <= bnd_b2 + 1e-12
    assert abs(Pi_le_h3) <= bnd_b3 + 1e-12

    # Theorem 5c: exact cancellation identity + (2,4,4) residual bound on u^{[>K]}
    Pi_gt_str = float(np.mean(np.sum(Bg3 * compute_bdotgrad_f(B5, u5_gt_hat), axis=0)))
    Pi_gt_adv = float(-np.mean(np.sum(Bg3 * compute_bdotgrad_f(u5_gt, B5_hat), axis=0)))
    B5_ltP2_hat = np.where((kmag < P_5 / 2.0 - 1e-9)[None], B5_hat, 0.0)
    B5_geP2_hat = np.where((kmag >= P_5 / 2.0 - 1e-9)[None], B5_hat, 0.0)
    B5_mid_hat = np.where(((kmag >= P_5 / 2.0 - 1e-9) & (kmag <= P_5 + 1e-9))[None], Bpsi3_hat, 0.0)
    B5_geP2 = np.fft.ifftn(B5_geP2_hat * (N**3), axes=(1, 2, 3)).real
    B5_mid = np.fft.ifftn(B5_mid_hat * (N**3), axes=(1, 2, 3)).real
    Pi_gt_adv_id = (float(-np.mean(np.sum(B5_geP2 * compute_bdotgrad_f(u5_gt, Bpsi3_hat), axis=0)))
                    + float(np.mean(np.sum(B5_mid * compute_bdotgrad_f(u5_gt, B5_ltP2_hat), axis=0))))
    id_err = abs(Pi_gt_adv - Pi_gt_adv_id)
    assert id_err < 1e-14

    bnd_gt_str = Om5_gt * L4_vec(Bg3) * L4_vec(B5)
    bnd_gt_adv = U5_gt * (L4_vec(B5_geP2) * L4_ten(grad_tensor(Bpsi3_hat))
                          + L4_vec(B5_mid) * L4_ten(grad_tensor(B5_ltP2_hat)))
    assert abs(Pi_gt_str) > 1e-10 and abs(Pi_gt_adv) > 1e-10
    assert abs(Pi_gt_str) <= bnd_gt_str + 1e-12
    assert abs(Pi_gt_adv) <= bnd_gt_adv + 1e-12
    print(f"  [{cname:26s}] id_err={id_err:.1e} | b1={abs(Pi_le_lin)/bnd_b1:.4f}, "
          f"b2={abs(Pi_le_h3)/bnd_b2:.4f}, b3={abs(Pi_le_h3)/bnd_b3:.4f} | "
          f"5c_str={abs(Pi_gt_str)/bnd_gt_str:.4f}, 5c_adv={abs(Pi_gt_adv)/bnd_gt_adv:.4f} (PASS)")

# 5d. Exact unconditional spectral-moment Jensen / Cauchy-Schwarz broadness hierarchy on GKS22
print("\nTheorem 5d — Unconditional Spectral-Moment Broadness Hierarchy (k_int <= k_geo <= k_ec <= k_J):")
print(f"{'Run':20s} {'Rm':>5s} | {'geo/int':>7s} {'ec/geo':>6s} {'ec/int':>6s} {'J/ec':>5s} | {'sig_lnk':>7s} {'1+sig2':>6s} {'CV_k':>5s}")
broad_gks = {}
for key, (Rm, Pm, ks_M, Ms_M) in GKS22_SPECTRA.items():
    kM = np.arange(1, int(ks_M[-1]) + 1, dtype=float)
    M = np.exp(np.interp(np.log(kM), np.log(ks_M), np.log(Ms_M)))
    mu = M / float(np.sum(M))
    k_int_v = 1.0 / float(np.sum(mu / kM))
    k_geo_v = math.exp(float(np.sum(mu * np.log(kM))))
    k_ec_v = float(np.sum(mu * kM))
    k_J_v = math.sqrt(float(np.sum(mu * (kM**2))))
    sig_lnk = math.sqrt(float(np.sum(mu * (np.log(kM / k_geo_v)**2))))
    cv_k = math.sqrt(float(np.sum(mu * ((kM - k_ec_v)**2)))) / k_ec_v
    assert k_int_v < k_geo_v < k_ec_v < k_J_v
    assert k_ec_v / k_int_v >= 1.0 + sig_lnk**2 - 1e-12
    assert (k_ec_v / k_geo_v + k_geo_v / k_int_v) >= 2.0 + sig_lnk**2 - 1e-12
    assert abs((k_J_v / k_ec_v)**2 - (1.0 + cv_k**2)) < 1e-12
    broad_gks[key] = (k_geo_v / k_int_v, k_ec_v / k_geo_v, k_ec_v / k_int_v, k_J_v / k_ec_v, sig_lnk)
    print(f"{key:20s} {Rm:5d} | {k_geo_v/k_int_v:7.3f} {k_ec_v/k_geo_v:6.3f} {k_ec_v/k_int_v:6.3f} "
          f"{k_J_v/k_ec_v:5.3f} | {sig_lnk:7.3f} {1.0+sig_lnk**2:6.3f} {cv_k:5.3f}")

b_c2 = broad_gks['fig5b:c2_1120_Pm10']
b_d2 = broad_gks['fig6b:d2_2240_Pm10']
exp_gi = math.log(b_d2[0] / b_c2[0]) / dl
exp_eg = math.log(b_d2[1] / b_c2[1]) / dl
assert exp_eg > 1.5 * exp_gi, "Outer-scale localization predicts ec/geo grows faster than geo/int!"
print(f"Asymmetric broadness exponents (c2 -> d2): geo/int={exp_gi:+.3f} vs ec/geo={exp_eg:+.3f} (ec/geo grows {exp_eg/exp_gi:.2f}x faster)")
print("  [PASS] All Theorem 5 identities, multi-scale flux bounds, and broadness inequalities verified.")

# =============================================================================
# PART 6: JOINT E(k) & M(k) REANALYSIS OF GKS22 FIGS. 5(b), 6(b), AND 11(a)
# =============================================================================
print("\n" + "=" * 78)
print("PART 6: Joint E(k) & M(k) Reanalysis of GKS22 Figs. 5(b), 6(b), and 11(a)")
print("=" * 78)

# Digitized published kinetic spectra E(k) from GKS22 (arXiv:2201.07757) Figs. 5(b) and 6(b)
# Format: key: (Rm_sat, Pm, [k/(2*pi)], [E(k) normalized by rho0 u_rms,sat^2])
# Strictly truncated before frame borders and verified strictly decreasing for k >= 12.
GKS22_EK_SPECTRA = {
    'fig5b:a2_280_Pm10': (760, 10, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27], [2.8419e-01, 1.2051e-01, 2.8297e-02, 1.7029e-02, 1.0403e-02, 5.6050e-03, 4.2900e-03, 3.0400e-03, 2.4996e-03, 1.6223e-03, 1.2606e-03, 9.6818e-04, 7.8080e-04, 5.6221e-04, 4.4103e-04, 3.2494e-04, 2.5512e-04, 2.0205e-04, 1.5073e-04, 1.1945e-04, 9.6716e-05, 7.5663e-05, 6.2590e-05, 4.7343e-05, 3.9233e-05, 2.9481e-05, 2.3718e-05]),
    'fig5b:b2_560_Pm10': (1890, 10, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37], [2.9663e-01, 8.6234e-02, 2.1864e-02, 1.5333e-02, 7.7475e-03, 6.8934e-03, 4.5453e-03, 3.2859e-03, 2.8381e-03, 2.3377e-03, 1.8828e-03, 1.5288e-03, 1.2694e-03, 1.0335e-03, 8.5644e-04, 6.9777e-04, 5.7558e-04, 4.9063e-04, 4.0463e-04, 3.4083e-04, 2.7704e-04, 2.4164e-04, 2.0080e-04, 1.7576e-04, 1.5245e-04, 1.2740e-04, 1.0929e-04, 8.9354e-05, 7.7946e-05, 6.6981e-05, 5.7381e-05, 5.0268e-05, 4.1416e-05, 3.5912e-05, 3.1826e-05, 2.5668e-05, 2.3134e-05]),
    'fig5b:c2_1120_Pm10': (9400, 10, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 27, 28, 30, 31, 33, 34, 36, 38, 40, 42, 44, 47, 49, 52, 55, 57, 60, 64, 67, 70, 74, 78], [2.7645e-01, 8.0550e-02, 1.9037e-02, 1.3647e-02, 7.2177e-03, 6.5950e-03, 4.7378e-03, 3.7655e-03, 3.6185e-03, 3.0518e-03, 2.6485e-03, 2.4541e-03, 2.1897e-03, 1.9686e-03, 1.7920e-03, 1.6312e-03, 1.4389e-03, 1.3315e-03, 1.2593e-03, 1.1481e-03, 1.0204e-03, 9.1930e-04, 8.4494e-04, 7.6772e-04, 7.1924e-04, 6.2991e-04, 5.9293e-04, 5.0396e-04, 4.6111e-04, 3.9764e-04, 3.6327e-04, 3.1509e-04, 2.7470e-04, 2.3885e-04, 2.0859e-04, 1.8074e-04, 1.4882e-04, 1.2898e-04, 1.0607e-04, 8.5707e-05, 7.6670e-05, 6.2708e-05, 4.8545e-05, 4.0953e-05, 3.3811e-05, 2.6665e-05, 2.2108e-05]),
    'fig5b:d2_2240_Pm10': (48000, 10, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20, 22, 23, 25, 27, 29, 31, 34, 36, 39, 42, 45, 49, 53, 57, 61, 66, 71, 76, 82, 88, 95, 102, 110, 119, 128, 138, 149, 160], [2.7366e-01, 1.0641e-01, 1.7251e-02, 1.2649e-02, 8.5324e-03, 6.0180e-03, 5.0796e-03, 4.3804e-03, 4.3545e-03, 3.4767e-03, 3.2733e-03, 2.9106e-03, 2.6474e-03, 2.5742e-03, 2.1423e-03, 2.0509e-03, 1.9225e-03, 1.7019e-03, 1.6055e-03, 1.4943e-03, 1.3741e-03, 1.2256e-03, 1.0822e-03, 1.0259e-03, 8.8278e-04, 7.8328e-04, 7.2765e-04, 6.5143e-04, 5.9387e-04, 5.2843e-04, 4.6085e-04, 3.9493e-04, 3.5133e-04, 3.1155e-04, 2.7149e-04, 2.3932e-04, 2.0286e-04, 1.7154e-04, 1.4688e-04, 1.2221e-04, 1.0346e-04, 8.4201e-05, 6.7066e-05, 5.3581e-05, 4.2528e-05, 3.2939e-05, 2.4858e-05]),
    'fig6b:d1_2240_Pm1': (50000, 1, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22, 25, 28, 31, 35, 39, 43, 48, 54, 60, 67, 75, 84, 93, 104, 116, 130, 145, 162, 181, 202, 226, 252, 281, 314, 351, 391, 437, 488], [2.6781e-01, 1.0208e-01, 2.1335e-02, 1.4700e-02, 9.3131e-03, 5.9333e-03, 4.8574e-03, 4.0864e-03, 3.8772e-03, 3.1519e-03, 2.8535e-03, 2.5950e-03, 2.2873e-03, 2.2568e-03, 1.9999e-03, 1.8715e-03, 1.6539e-03, 1.4243e-03, 1.3115e-03, 1.0889e-03, 9.3589e-04, 8.1011e-04, 7.0222e-04, 6.1468e-04, 5.5241e-04, 4.7240e-04, 3.9222e-04, 3.4053e-04, 2.9178e-04, 2.4127e-04, 1.9863e-04, 1.6404e-04, 1.3351e-04, 1.0494e-04, 8.0188e-05, 6.0781e-05, 4.4825e-05, 3.1682e-05, 2.1885e-05, 1.4332e-05, 9.2296e-06, 5.6588e-06, 3.3385e-06, 1.8913e-06, 1.0221e-06, 5.6536e-07, 3.0922e-07]),
    'fig6b:d2_2240_Pm10': (48000, 10, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22, 25, 28, 31, 35, 39, 43, 48, 54, 60, 67, 75, 84, 93, 104, 116, 130, 145, 162, 181, 202, 226, 252, 281, 314, 351, 391, 437, 488], [2.7888e-01, 1.0932e-01, 1.8278e-02, 1.2613e-02, 8.5467e-03, 5.9902e-03, 5.0614e-03, 4.3766e-03, 4.3804e-03, 3.5704e-03, 3.2253e-03, 2.9045e-03, 2.6773e-03, 2.5627e-03, 2.1568e-03, 2.1231e-03, 1.8694e-03, 1.5942e-03, 1.4903e-03, 1.2162e-03, 1.0556e-03, 8.8640e-04, 7.5443e-04, 6.5387e-04, 5.5946e-04, 4.7748e-04, 3.7480e-04, 3.1796e-04, 2.6197e-04, 2.0669e-04, 1.6263e-04, 1.2720e-04, 9.7305e-05, 7.1768e-05, 5.0865e-05, 3.5897e-05, 2.4400e-05, 1.5887e-05, 1.0128e-05, 6.1107e-06, 3.6208e-06, 2.0526e-06, 1.1178e-06, 5.8218e-07, 3.0233e-07, 1.4377e-07, 7.6539e-08]),
    'fig6b:d3_2240_Pm50': (43000, 50, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22, 25, 28, 31, 35, 39, 43, 48, 54, 60, 67, 75, 83, 93, 104, 116, 130, 145, 162, 180, 201, 225, 251, 280, 313, 349, 390, 435, 486], [2.4420e-01, 9.5036e-02, 2.0120e-02, 1.5801e-02, 1.0682e-02, 6.6033e-03, 5.3616e-03, 4.8404e-03, 4.5054e-03, 3.4439e-03, 3.0529e-03, 2.7521e-03, 2.4737e-03, 2.3708e-03, 2.0891e-03, 1.8178e-03, 1.5627e-03, 1.2788e-03, 1.1515e-03, 8.9599e-04, 7.1994e-04, 5.7492e-04, 4.5548e-04, 3.6213e-04, 2.9375e-04, 2.2376e-04, 1.6452e-04, 1.2514e-04, 9.1958e-05, 6.4202e-05, 4.6186e-05, 3.1426e-05, 2.1332e-05, 1.3961e-05, 8.8738e-06, 5.5704e-06, 3.4661e-06, 2.1096e-06, 1.2680e-06, 7.1953e-07, 4.0139e-07, 2.1491e-07, 1.1214e-07, 5.7804e-08, 2.7742e-08, 1.4586e-08, 8.1590e-09]),
    'fig6b:d4_2240_Pm100': (43000, 100, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22, 24, 27, 30, 33, 37, 41, 45, 50, 56, 62, 69, 77, 85, 94, 105, 116, 129, 143, 159, 177, 196, 218, 241, 268, 298, 330, 367, 407], [2.6427e-01, 5.5172e-02, 1.1838e-02, 9.2892e-03, 7.5811e-03, 5.2237e-03, 4.4561e-03, 3.6371e-03, 3.1970e-03, 2.5002e-03, 2.2469e-03, 1.9723e-03, 1.6588e-03, 1.5701e-03, 1.3514e-03, 1.2170e-03, 9.9086e-04, 7.9768e-04, 6.6108e-04, 5.3575e-04, 4.0853e-04, 3.3649e-04, 2.6059e-04, 1.9682e-04, 1.5214e-04, 1.1812e-04, 8.7670e-05, 6.1981e-05, 4.4596e-05, 3.2271e-05, 2.2059e-05, 1.5600e-05, 1.0764e-05, 7.0312e-06, 4.6862e-06, 2.9834e-06, 1.9004e-06, 1.1721e-06, 7.1039e-07, 4.2385e-07, 2.4124e-07, 1.3289e-07, 7.2208e-08, 3.7909e-08, 1.8687e-08, 9.6478e-09, 5.2847e-09]),
}

# Verify strict monotonic decay of E(k) for k >= 12 (zero off-curve digitization artifacts)
for key, (Rm, Pm, ks_E, Es_E) in GKS22_EK_SPECTRA.items():
    for i in range(1, len(ks_E)):
        if ks_E[i] >= 12:
            assert Es_E[i] < Es_E[i - 1], f"Non-monotonic E(k) tail glitch in {key} at k={ks_E[i]}"

# Cross-panel consistency check on d2 E(k) (fig5b vs fig6b) on matched range k <= 160
_, _, ks5E_d2, Es5_d2 = GKS22_EK_SPECTRA['fig5b:d2_2240_Pm10']
_, _, ks6E_d2, Es6_d2 = GKS22_EK_SPECTRA['fig6b:d2_2240_Pm10']
k_160 = np.arange(1, 161, dtype=float)
e5_160 = np.exp(np.interp(np.log(k_160), np.log(ks5E_d2), np.log(Es5_d2)))
e6_160 = np.exp(np.interp(np.log(k_160), np.log(ks6E_d2), np.log(Es6_d2)))
e_med_diff = float(np.median(np.abs(e5_160 - e6_160) / e6_160))
e_d_sumE = abs(float(np.sum(e5_160)) - float(np.sum(e6_160))) / float(np.sum(e6_160))
e_d_kint = abs((float(np.sum(e5_160)) / float(np.sum(e5_160 / k_160))) - (float(np.sum(e6_160)) / float(np.sum(e6_160 / k_160)))) / (float(np.sum(e6_160)) / float(np.sum(e6_160 / k_160)))
e_d_ku = abs(math.sqrt(float(np.sum(k_160**2 * e5_160)) / float(np.sum(e5_160))) - math.sqrt(float(np.sum(k_160**2 * e6_160)) / float(np.sum(e6_160)))) / math.sqrt(float(np.sum(k_160**2 * e6_160)) / float(np.sum(e6_160)))
e_d_Om = abs(math.sqrt(2.0 * float(np.sum(k_160**2 * e5_160))) - math.sqrt(2.0 * float(np.sum(k_160**2 * e6_160)))) / math.sqrt(2.0 * float(np.sum(k_160**2 * e6_160)))
assert e_med_diff < 0.015 and e_d_sumE < 0.02 and e_d_kint < 0.005 and e_d_ku < 0.015 and e_d_Om < 0.005
print(f"Matched-range (k <= 160) cross-panel check on d2 E(k) (fig5b vs fig6b): "
      f"median_pt={e_med_diff*100:.2f}%, sumE={e_d_sumE*100:.2f}%, k_int={e_d_kint*100:.2f}%, "
      f"k_u={e_d_ku*100:.2f}%, Omega^(1/2)={e_d_Om*100:.2f}%")

# Digitized GKS22 Fig. 11(a) eps_K / eps_M errorbar centers and 1-sigma bounds (cross-checked with Fig. 11b)
GKS22_FIG11A = {
    'a2_280_Pm10':   (1.096, 1.03, 1.17),
    'b2_560_Pm10':   (0.896, 0.85, 0.94),
    'c2_1120_Pm10':  (1.364, 1.30, 1.43),
    'd1_2240_Pm1':   (0.396, 0.36, 0.43),
    'd2_2240_Pm10':  (2.606, 2.56, 2.65),
    'd3_2240_Pm50':  (3.093, 2.85, 3.36),
    'd4_2240_Pm100': (3.147, 2.96, 3.35),
}

print("\nJoint E(k) & M(k) Metrics (k_eq crossover, M/E ratios, spectral vs Fig. 11a eps_K/eps_M):")
print(f"{'Run':20s} {'Rm':>5s} {'Pm':>3s} | {'sumE':>5s} {'k_eq':>5s} {'M/E@kpk':>7s} {'M/E@k*':>6s} | {'k_u':>5s} {'k_J':>5s} | {'spec':>5s} {'f11a':>5s} {'[lo,hi]':>11s} {'diff':>6s}")
joint_spec_r = {}
for key in GKS22_SPECTRA:
    Rm, Pm, ks_M, Ms_M = GKS22_SPECTRA[key]
    RmE, PmE, ks_E, Es_E = GKS22_EK_SPECTRA[key]
    assert Rm == RmE and Pm == PmE
    rshort = key.split(":")[1]
    kstar = (Rm**0.3) * (Pm**0.2)
    kM = np.arange(1, int(ks_M[-1]) + 1, dtype=float)
    M = np.exp(np.interp(np.log(kM), np.log(ks_M), np.log(Ms_M)))
    kE = np.arange(1, int(ks_E[-1]) + 1, dtype=float)
    E = np.exp(np.interp(np.log(kE), np.log(ks_E), np.log(Es_E)))

    kpkM = int(kM[np.argmax(kM * M)])
    k_comm = min(len(kM), len(kE))
    kc = np.arange(1, k_comm + 1, dtype=float)
    Mc, Ec = M[:k_comm], E[:k_comm]
    dlog = np.log(Mc[:12] / Ec[:12])
    ic = int(np.where(np.diff(np.sign(dlog)) > 0)[0][0])
    frac = -dlog[ic] / (dlog[ic + 1] - dlog[ic])
    k_eq = math.exp(math.log(kc[ic]) + frac * math.log(kc[ic + 1] / kc[ic]))
    assert np.all(Mc[kc > k_eq + 1e-6] > Ec[kc > k_eq + 1e-6]), f"M(k) must exceed E(k) for all k > k_eq in {key}"

    me_kpk = float(Mc[kpkM - 1] / Ec[kpkM - 1])
    me_ks = float(math.exp(np.interp(math.log(kstar), np.log(kc), np.log(Mc)))
                  / math.exp(np.interp(math.log(kstar), np.log(kc), np.log(Ec))))
    sumE = float(np.sum(E))
    k2E = float(np.sum((kE**2) * E))
    k2M = float(np.sum((kM**2) * M))
    k_u = math.sqrt(k2E / sumE)
    k_J = math.sqrt(k2M / float(np.sum(M)))
    spec_r = Pm * k2E / k2M
    f11, f11_lo, f11_hi = GKS22_FIG11A[rshort]
    rel_pct = (spec_r - f11) / f11 * 100.0
    joint_spec_r[key] = (spec_r, f11, f11_lo, f11_hi)
    print(f"{key:20s} {Rm:5d} {Pm:3d} | {sumE:5.3f} {k_eq:5.2f} {me_kpk:7.2f} {me_ks:6.2f} | "
          f"{k_u:5.2f} {k_J:5.2f} | {spec_r:5.2f} {f11:5.2f} [{f11_lo:4.2f},{f11_hi:4.2f}] {rel_pct:+5.1f}%")

# Assert strict inside-1-sigma (<5%) agreement on fully UV-resolved fig6b:d2 and fig6b:d4!
for k_tight in ('fig6b:d2_2240_Pm10', 'fig6b:d4_2240_Pm100'):
    sr, f11, flo, fhi = joint_spec_r[k_tight]
    assert flo <= sr <= fhi and abs(sr - f11) / f11 < 0.05

# Theorem 5 kinetic-spectrum & high-pass Ohmic-budget check across all 8 GKS22 runs
print("\nTheorem 5 Kinetic-Spectrum & High-Pass Ohmic Budget Check on GKS22 (P = k_*, K = k_*/4):")
print(f"{'Run':20s} {'k*':>4s} | {'epsM_g/epsM':>11s} {'LB(5a)':>6s} | {'a_u[10,40]':>10s} {'k53E_pk':>7s} {'Om>k*/4%':>8s} {'E>k*/4%':>7s} | {'epsMg/cap5c':>11s}")
for key in GKS22_SPECTRA:
    Rm, Pm, ks_M, Ms_M = GKS22_SPECTRA[key]
    _, _, ks_E, Es_E = GKS22_EK_SPECTRA[key]
    kstar = (Rm**0.3) * (Pm**0.2)
    kM = np.arange(1, int(ks_M[-1]) + 1, dtype=float)
    M = np.exp(np.interp(np.log(kM), np.log(ks_M), np.log(Ms_M)))
    kE = np.arange(1, int(ks_E[-1]) + 1, dtype=float)
    E = np.exp(np.interp(np.log(kE), np.log(ks_E), np.log(Es_E)))

    gM = np.clip(2.0 * kM / kstar - 1.0, 0.0, 1.0)
    psiM = 1.0 - gM
    EM = float(np.sum(M))
    kJ = math.sqrt(float(np.sum((kM**2) * M)) / EM)
    epsM = (2.0 / Rm) * float(np.sum((kM**2) * M))
    epsM_g = (2.0 / Rm) * float(np.sum(gM * (kM**2) * M))
    lb_5a = 1.0 - (8.0 / 27.0) * (kstar / kJ)**2
    assert epsM_g / epsM >= lb_5a - 1e-12

    m_u = (kE >= 10.0) & (kE <= min(40.0, kE[-1]))
    a_u = -float(np.polyfit(np.log10(kE[m_u]), np.log10(E[m_u]), 1)[0])
    k53E = (kE**(5.0 / 3.0)) * E
    k53_bump = float(np.max(k53E[kE >= 10.0]) / k53E[5])
    K_mid = kstar / 4.0
    Om_gtK = math.sqrt(2.0 * float(np.sum(((kE**2) * E)[kE > K_mid])))
    U_gtK = math.sqrt(2.0 * float(np.sum(E[kE > K_mid])))
    f_Om_gtK = float(np.sum(((kE**2) * E)[kE > K_mid]) / np.sum((kE**2) * E)) * 100.0
    f_E_gtK = float(np.sum(E[kE > K_mid]) / np.sum(E)) * 100.0

    # Gaussian-flatness (kappa_4 = 5/3) Theorem 5c flux capacity for |k| > k_*/4
    cf = math.sqrt(5.0 / 3.0)
    cap_5c = cf * (Om_gtK * 2.0 * math.sqrt(float(np.sum((gM**2) * M)) * EM)
                   + U_gtK * 2.0 * (math.sqrt(float(np.sum(M[kM >= kstar / 2.0])) * float(np.sum((psiM**2) * (kM**2) * M)))
                                    + math.sqrt(float(np.sum(((psiM**2) * M)[(kM >= kstar / 2.0) & (kM <= kstar)]))
                                                * float(np.sum(((kM**2) * M)[kM < kstar / 2.0])))))
    assert epsM_g < cap_5c
    print(f"{key:20s} {kstar:4.1f} | {epsM_g/epsM:11.4f} {lb_5a:6.4f} | {a_u:10.2f} {k53_bump:6.2f}x "
          f"{f_Om_gtK:7.1f}% {f_E_gtK:6.1f}% | {epsM_g/cap_5c:11.4f}")
print("  [PASS] All Part 6 joint E(k)/M(k) cross-panel, crossover, dissipation, and Theorem 5 checks passed.")

elapsed = time.perf_counter() - t0
print("\n" + "=" * 78)
print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
