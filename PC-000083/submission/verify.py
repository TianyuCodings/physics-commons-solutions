#!/usr/bin/env python3
"""Standalone verification suite for PC-000083 (Seed fields for magnetism in
galaxies and galaxy clusters) — Revised submission addressing Issue #11483
reviewer requests 1 and 2.

Verifies all analytical identities, numerical bounds, counterexamples,
convergence checks, full parameter-grid robustness sweeps, and observational
benchmark tables for Theorems 1-3 and the unified synthesis (Theorem 4)
reported in SOLUTION.md.

Dependencies: Python 3 standard library + numpy + scipy only. No network or
external file I/O.
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import math
import time
import numpy as np
from scipy import integrate, linalg, optimize, special

t_start = time.perf_counter()

# ==============================================================================
# 0. FUNDAMENTAL PHYSICAL & COSMOLOGICAL CONSTANTS (CODATA 2018 / CGS)
# ==============================================================================
KPC_CM = 3.085677581491367e21   # cm / kpc
MPC_CM = 1.0e3 * KPC_CM         # cm / Mpc
YR_S = 3.15576e7                # s / yr
MYR_S = 1.0e6 * YR_S            # s / Myr
GYR_S = 1.0e9 * YR_S            # s / Gyr
M_E = 9.1093837015e-28          # g
M_P = 1.67262192369e-24         # g
K_B = 1.380649e-16              # erg / K
KEV_ERG = 1.602176634e-9        # erg / keV
E_CHG = 4.80320471257e-10       # statC
C_LIGHT = 2.99792458e10         # cm / s
K_RM_KPC = (E_CHG ** 3 / (2.0 * math.pi * (M_E ** 2) * (C_LIGHT ** 4))) * 1.0e4 * 1.0e-6 * KPC_CM

# Planck 2018 / Jedamzik, Pogosian & Abel (2026, arXiv:2503.09599) fiducial flat LCDM
H0_FID = 67.4                   # km s^-1 Mpc^-1
OMEGA_M = 0.315
OMEGA_L = 0.685
OMEGA_B_H2 = 0.0224
Y_P = 0.24
RHO_B0 = 1.87834e-29 * OMEGA_B_H2               # g cm^-3
N_E0 = (RHO_B0 / M_P) * (1.0 - 0.5 * Y_P)       # mean free electron density at z=0 [cm^-3]


def cosmic_age_gyr(z: float) -> float:
    """Exact flat-LambdaCDM age of the Universe t(z) in Gyr."""
    H0_s = H0_FID * 1.0e5 / MPC_CM
    val, _ = integrate.quad(
        lambda zp: 1.0 / ((1.0 + zp) * math.sqrt(OMEGA_M * (1.0 + zp) ** 3 + OMEGA_L)),
        z, np.inf, epsrel=1e-12
    )
    return val / (H0_s * GYR_S)


print("=" * 78)
print("0. COSMOLOGICAL & FUNDAMENTAL CONSTANT CHECKS")
print("=" * 78)
ages = {z: cosmic_age_gyr(z) for z in (0.0, 0.023, 0.058, 0.439, 1.72, 2.553, 5.565)}
assert abs(K_RM_KPC - 811.901164) < 1e-4
assert abs(N_E0 - 2.2136e-7) / 2.2136e-7 < 1e-3
assert abs(ages[0.0] - 13.796) < 0.01
assert abs(ages[1.72] - 3.775) < 0.01
assert abs(ages[2.553] - 2.553) < 0.01
assert abs(ages[5.565] - 1.023) < 0.01

# Verify Braginskii dynamic viscosity coefficient vs Spitzer 2.21e-15 T_K^(5/2)/lnL
_T_K = 1.0e8
_kT = K_B * _T_K
_nu_ii = (4.0 * math.sqrt(math.pi) / 3.0) * (1.0e-3 / 1.158) * (E_CHG ** 4) * 40.0 / (math.sqrt(M_P) * _kT ** 1.5)
_mu_par = 0.96 * (1.0e-3 / 1.158) * _kT / _nu_ii
_mu_Sp = 2.21e-15 * (_T_K ** 2.5) / 40.0
assert abs(_mu_par - _mu_Sp) / _mu_Sp < 5e-4

print(f"K_RM = {K_RM_KPC:.6f} rad m^-2 cm^3 uG^-1 kpc^-1")
print(f"n_e0 = {N_E0:.4e} cm^-3")
print(f"Braginskii vs Spitzer dynamic viscosity rel diff = {100*abs(_mu_par-_mu_Sp)/_mu_Sp:.3f}%")
for z, age in ages.items():
    print(f"  z = {z:5.3f} -> t(z) = {age:6.3f} Gyr")

# ==============================================================================
# 1. THEOREM 1: CAUCHY-LAGRANGIAN FIELD & SOLENOIDAL FARADAY-RM BOUNDS
#    (NON-STRETCHING CEILINGS, SIGMA-BOUNDED EXTENSION, & STRETCHING COUNTEREXAMPLE)
# ==============================================================================
print("\n" + "=" * 78)
print("1. THEOREM 1: CAUCHY-LAGRANGIAN FIELD & SOLENOIDAL FARADAY-RM BOUNDS")
print("=" * 78)


def G_exact(F: np.ndarray, n_hat: np.ndarray) -> float:
    """Exact solenoidal Cauchy-Lagrangian Faraday-RM variance factor G(F, n_hat)."""
    detF = float(np.linalg.det(F))
    Delta = 1.0 / detF
    Finv_n = np.linalg.solve(F, n_hat)
    FT_n = F.T @ n_hat
    n_Finv = float(np.linalg.norm(Finv_n))
    n_FT = float(np.linalg.norm(FT_n))
    return (Delta ** 2 / (2.0 * n_Finv)) * (n_FT ** 2 + 1.0 / (n_Finv ** 2))


def G_bar_RF(s1: float, s2: float, s3: float) -> float:
    """Exact closed-form triaxial sky average of G(F, n_hat) via Carlson R_F."""
    Delta = 1.0 / (s1 * s2 * s3)
    RF = float(special.elliprf(s1 ** -2, s2 ** -2, s3 ** -2))
    return 0.25 * Delta + 0.25 * (Delta ** 2) * (s1 ** 2 + s2 ** 2 + s3 ** 2) * RF


def G_bar_1D(Delta: float) -> float:
    """Exact closed-form sky average of G(F_1D, n_hat) for 1D pancake collapse."""
    if Delta <= 1.0 + 1e-12:
        return 1.0
    a = math.sqrt(Delta ** 2 - 1.0)
    return 0.5 * (Delta ** 2) * (((2.0 * Delta ** 2 + 1.0) / (2.0 * Delta ** 2)) * (math.asinh(a) / a) + 0.5 / Delta)


def G_bar_2D(Delta: float) -> float:
    """Exact closed-form sky average of G(F_fil, n_hat) for 2D filament collapse."""
    if Delta <= 1.0 + 1e-12:
        return 1.0
    c = Delta - 1.0
    return 0.5 * (Delta ** 2) * ((1.0 / Delta + 0.5) * (math.asin(math.sqrt(c / Delta)) / math.sqrt(c)) + 0.5 / Delta)


def G_bar_gl(s1: float, s2: float, s3: float, n: int = 80):
    """High-order Gauss-Legendre sky average of G(diag(s1,s2,s3), n_hat) and ellipsoid volume term."""
    Delta = 1.0 / (s1 * s2 * s3)
    t_pts, t_wts = np.polynomial.legendre.leggauss(n)
    t = 0.5 * (t_pts + 1.0)
    wt = 0.5 * t_wts
    u = t ** 2
    wu = 2.0 * t * wt
    p_pts, p_wts = np.polynomial.legendre.leggauss(n)
    phi = 0.25 * math.pi * (p_pts + 1.0)
    wp = 0.25 * math.pi * p_wts
    U, P = np.meshgrid(u, phi, indexing="ij")
    W = np.outer(wu, wp) / (0.5 * math.pi)
    st = np.sqrt(1.0 - U ** 2)
    nx, ny, nz = st * np.cos(P), st * np.sin(P), U
    finv2 = (nx / s1) ** 2 + (ny / s2) ** 2 + (nz / s3) ** 2
    ft2 = (nx * s1) ** 2 + (ny * s2) ** 2 + (nz * s3) ** 2
    vol_term = float(np.sum(W * finv2 ** (-1.5)))
    G = 0.5 * (Delta ** 2) * (ft2 / np.sqrt(finv2) + finv2 ** (-1.5))
    return float(np.sum(W * G)), vol_term


def sigma_min_from_A(A_req: float, Delta: float) -> float:
    """Exact minimum largest singular value Sigma_min >= Delta^(-1/3) required
    to achieve A_rms(F) >= A_req at fixed overdensity Delta, solving
    sqrt((2 * Sigma^2 * Delta^2 + Sigma^(-4)) / 3) = A_req.
    """
    if A_req <= Delta ** (2.0 / 3.0):
        return Delta ** (-1.0 / 3.0)
    lo = Delta ** (-1.0 / 3.0)
    hi = max(2.0, math.sqrt(1.5) * A_req / Delta + 1.0)
    return optimize.brentq(
        lambda S: math.sqrt((2.0 * (S ** 2) * (Delta ** 2) + S ** (-4)) / 3.0) - A_req,
        lo, hi, xtol=1e-13
    )


# 1(a) Verify singular-value convexity bounds for non-stretching (Sigma=1)
#      AND general Sigma-bounded deformations (sigma_max(F) <= Sigma)
rng = np.random.default_rng(20260083)
for Delta in (10.0, 215.0, 1565.0, 14515.0):
    A_iso = Delta ** (2.0 / 3.0)
    A_1D = math.sqrt((2.0 * Delta ** 2 + 1.0) / 3.0)
    A_2D = math.sqrt((Delta ** 2 + 2.0 * Delta) / 3.0)
    assert A_iso < A_2D < A_1D
    for Sigma in (1.0, 2.0, 5.0, 10.0):
        A_ceil = math.sqrt((2.0 * (Sigma ** 2) * (Delta ** 2) + Sigma ** (-4)) / 3.0)
        G_ceil = (Sigma ** 3) * (Delta ** 2)
        w = rng.exponential(size=(500, 3))
        w /= np.sum(w, axis=1, keepdims=True)
        u = -2.0 * math.log((Sigma ** 3) * Delta) * w
        sig = Sigma * np.exp(0.5 * u)
        A_rand = Delta * np.sqrt(np.mean(sig ** 2, axis=1))
        assert np.all(A_rand >= A_iso - 1e-11) and np.all(A_rand <= A_ceil + 1e-11)
        vecs = rng.normal(size=(500, 3))
        vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)
        finv2 = np.sum((vecs / sig) ** 2, axis=1)
        ft2 = np.sum((vecs * sig) ** 2, axis=1)
        G_vals = 0.5 * (Delta ** 2) * (ft2 / np.sqrt(finv2) + finv2 ** (-1.5))
        assert np.all(G_vals <= G_ceil * (1.0 + 1e-12))
print("1(a) Singular-value convexity bounds verified for Sigma=1 (non-stretching) and Sigma in {2,5,10}.")

# 1(a-ce) Explicit stretching/shear counterexample at fixed Delta: F_N = diag(N, 1/(N*Delta), 1)
print("1(a-ce) Stretching/shear counterexample F_N = diag(N, 1/(N*Delta), 1) at fixed Delta:")
for Delta in (10.0, 215.0, 14515.0):
    A_nonstretch = math.sqrt((2.0 * Delta ** 2 + 1.0) / 3.0)
    for N in (1.0, 2.0, 10.0, 100.0, 1000.0, 1.0e5):
        s1, s2, s3 = N, 1.0 / (N * Delta), 1.0
        F_N = np.diag([s1, s2, s3])
        assert abs(float(np.linalg.det(F_N)) - 1.0 / Delta) / (1.0 / Delta) < 1e-13
        A_N = Delta * math.sqrt((s1 ** 2 + s2 ** 2 + s3 ** 2) / 3.0)
        G_e1 = G_exact(F_N, np.array([1.0, 0.0, 0.0]))
        G_bar = G_bar_RF(s1, s2, s3)
        assert abs(G_e1 - (N ** 3) * (Delta ** 2)) / ((N ** 3) * (Delta ** 2)) < 1e-13
        if N >= 2.0:
            assert A_N > A_nonstretch
            assert G_e1 > Delta ** 2
        if N >= 1000.0:
            assert abs(A_N / (N * Delta / math.sqrt(3.0)) - 1.0) < 1e-5
            G_bar_asymp = 0.25 * N * Delta * math.log(4.0 * N * Delta)
            assert abs(G_bar / G_bar_asymp - 1.0) < 2e-5
    # Print concise summary at N=2, 100, 1000
    A2 = Delta * math.sqrt((4.0 + 1.0 + (2.0 * Delta) ** -2) / 3.0)
    A100 = Delta * math.sqrt((1.0e4 + 1.0 + (100.0 * Delta) ** -2) / 3.0)
    gb100 = G_bar_RF(100.0, 1.0 / (100.0 * Delta), 1.0)
    print(f"  Delta={Delta:7.1f}: Sigma<=1 ceil A_1D={A_nonstretch:8.2f}; "
          f"F_N(N=2) -> A={A2:9.2f} (> A_1D!), F_N(N=100) -> A={A100:10.2f}, "
          f"G(e1)={1e6*Delta**2:.2e}, G_bar={gb100:.2e}")

# 1(b) Verify 3D solenoidal Fourier angular contraction (including helical cancellation)
U_mat, _ = np.linalg.qr(rng.normal(size=(3, 3)))
V_mat, _ = np.linalg.qr(rng.normal(size=(3, 3)))
if np.linalg.det(U_mat) < 0:
    U_mat[:, 0] *= -1
if np.linalg.det(V_mat) < 0:
    V_mat[:, 0] *= -1
F_rand = U_mat @ np.diag([0.85, 0.35, 0.12]) @ V_mat.T
n_test = np.array([0.3, -0.5, math.sqrt(1.0 - 0.09 - 0.25)])
Finv_n = np.linalg.solve(F_rand, n_test)
n_Finv = float(np.linalg.norm(Finv_n))
m_hat = Finv_n / n_Finv
w_vec = F_rand.T @ n_test
e1 = np.cross(m_hat, np.array([1.0, 0.0, 0.0]))
e1 /= np.linalg.norm(e1)
e2 = np.cross(m_hat, e1)
ang_num, _ = integrate.quad(
    lambda ph: float(np.dot(w_vec, w_vec) - (np.dot(w_vec, math.cos(ph) * e1 + math.sin(ph) * e2)) ** 2),
    0.0, 2.0 * math.pi, epsrel=1e-12
)
ang_num /= (2.0 * math.pi)
ang_ana = 0.5 * (float(np.dot(w_vec, w_vec)) + 1.0 / (n_Finv ** 2))
assert abs(ang_num - ang_ana) < 1e-13
Delta_rand = 1.0 / float(np.linalg.det(F_rand))
assert G_exact(F_rand, n_test) <= Delta_rand ** 2 + 1e-12
print(f"1(b) 3D solenoidal Fourier contraction verified: |num - ana| = {abs(ang_num - ang_ana):.2e}")

# 1(c) Verify exact triaxial Carlson R_F identity, ellipsoid volume identity, global lower bound, 1D/2D limits & Delta*
max_rf_err = 0.0
for s in [(1.0, 1.0, 1.0), (1.0, 1.0, 0.01), (1.0, 0.1, 0.1), (0.8, 0.5, 0.25), (1.0, 0.4, 0.05), (1.5, 0.8, 0.2), (5.0, 1.0, 0.02)]:
    gb_gl, vt = G_bar_gl(*s, n=100)
    gb_rf = G_bar_RF(*s)
    detF = s[0] * s[1] * s[2]
    rel_rf = abs(gb_gl - gb_rf) / gb_rf
    max_rf_err = max(max_rf_err, rel_rf)
    assert abs(vt - detF) / detF < 1e-10
    assert rel_rf < 1e-12, (s, gb_gl, gb_rf, rel_rf)
    assert gb_rf >= (1.0 / detF) - 1e-12
print(f"1(c) Exact triaxial Carlson R_F sky-average identity verified: max relerr vs GL100 = {max_rf_err:.2e}")

for D in (2.0, 10.0, 29.32249144, 215.0, 1565.0, 14515.0):
    F1 = np.diag([1.0, 1.0, 1.0 / D])
    num1, _ = integrate.quad(lambda x: G_exact(F1, np.array([math.sqrt(1 - x * x), 0.0, x])), 0.0, 1.0, epsrel=1e-12)
    ana1 = G_bar_1D(D)
    rf1 = G_bar_RF(1.0, 1.0, 1.0 / D)
    F2 = np.diag([1.0, 1.0 / math.sqrt(D), 1.0 / math.sqrt(D)])
    num2, _ = integrate.quad(lambda x: G_exact(F2, np.array([x, math.sqrt(1 - x * x), 0.0])), 0.0, 1.0, epsrel=1e-12)
    ana2 = G_bar_2D(D)
    rf2 = G_bar_RF(1.0, 1.0 / math.sqrt(D), 1.0 / math.sqrt(D))
    assert abs(num1 - ana1) / ana1 < 1e-11 and abs(rf1 - ana1) / ana1 < 1e-14
    assert abs(num2 - ana2) / ana2 < 1e-11 and abs(rf2 - ana2) / ana2 < 1e-14

Delta_star = optimize.brentq(lambda D: G_bar_1D(D) - G_bar_2D(D), 2.0, 100.0, xtol=1e-13)
assert abs(Delta_star - 29.32249144) < 1e-6
print(f"1(c) Exact 1D-to-2D sky-averaged RM crossover: Delta_b* = {Delta_star:.6f}, "
      f"G_bar(Delta_b*) = {G_bar_1D(Delta_star):.4f}")

# Dense 61x61 non-stretching simplex global maximization certification via exact Carlson R_F
for Delta in (2.0, 10.0, 29.32249144, 50.0, 215.0, 1565.0, 14515.0):
    lD = math.log(Delta)
    bound = max(G_bar_1D(Delta), G_bar_2D(Delta))
    max_seen = 0.0
    for f1 in np.linspace(0.0, 1.0 / 3.0, 61):
        for f2 in np.linspace(f1, 0.5 * (1.0 - f1), 61):
            f3 = 1.0 - f1 - f2
            gb = G_bar_RF(math.exp(-f1 * lD), math.exp(-f2 * lD), math.exp(-f3 * lD))
            if gb > max_seen:
                max_seen = gb
    assert max_seen <= bound * (1.0 + 1e-12), (Delta, max_seen, bound)
print("1(c) Dense 61x61 non-stretching simplex maximization certified to 1e-12: max_{s_i<=1} G_bar(F) = max(G_bar_1D, G_bar_2D).")

# Cross-check Issue #9631 Theorem 5(1) isotropic compression-only benchmark (5-10 pG)
b_9631_gal_lo = 5.0e-3 * (1.0e6 ** (2.0 / 3.0))   # nG
b_9631_gal_hi = 10.0e-3 * (1.0e6 ** (2.0 / 3.0))  # nG
b_9631_cl_lo = 5.0e-3 * (200.0 ** (2.0 / 3.0))    # nG
b_9631_cl_hi = 10.0e-3 * (1000.0 ** (2.0 / 3.0))  # nG
assert abs(b_9631_gal_lo - 50.0) < 0.1 and abs(b_9631_gal_hi - 100.0) < 0.1
assert abs(b_9631_cl_lo - 0.171) < 0.01 and abs(b_9631_cl_hi - 1.0) < 0.01
print(f"1(d-ref) Issue #9631 Theorem 5(1) isotropic benchmarks reproduced: "
      f"galaxies={b_9631_gal_lo:.1f}-{b_9631_gal_hi:.1f} nG, clusters={b_9631_cl_lo:.2f}-{b_9631_cl_hi:.2f} nG.")

# 1(d) Non-stretching (Sigma<=1) compression ceilings & minimum required stretch Sigma_min
#      for 2503.09599 Batchelor PMF across 4 benchmarks
n0_coma, rc_coma, beta_coma, z_coma = 3.44e-3, 291.0, 0.75, 0.023
ne_bar_coma = N_E0 * (1.0 + z_coma) ** 3
Delta0_coma = n0_coma / ne_bar_coma


def coma_ne(r_kpc: float) -> float:
    return n0_coma * (1.0 + (r_kpc / rc_coma) ** 2) ** (-1.5 * beta_coma)


def coma_sigma_rm(r_perp_kpc: float, b0_uG: float, Lpar0_kpc: float, half_path: bool = True):
    s_min = 0.0 if half_path else -10.0 * rc_coma
    s_max = 10.0 * rc_coma
    pref = (2.0 / 3.0) * (K_RM_KPC ** 2) * ((1.0 + z_coma) ** 3) * (b0_uG ** 2) * Lpar0_kpc
    out = {}
    for mode in ("iso", "bar1D", "bar2D", "max1D"):
        def f(s):
            r = math.hypot(r_perp_kpc, s)
            ne = coma_ne(r)
            D = max(ne / ne_bar_coma, 1.0)
            if mode == "iso":
                G = D
            elif mode == "bar1D":
                G = G_bar_1D(D)
            elif mode == "bar2D":
                G = G_bar_2D(D)
            else:
                G = D ** 2
            return (ne ** 2) * G
        val, _ = integrate.quad(f, s_min, s_max, epsrel=1e-10)
        out[mode] = math.sqrt(pref * val)
    return out


print("\n1(d) Non-Stretching (Sigma<=1) Ceilings & Minimum Stretching Factors Sigma_min (2503.09599 PMF):")
# Coma
for lbl, b0_pG, Lpar0 in [("PL+DESI (3.49 pG, L=4 kpc)", 3.486, 4.0),
                          ("PL+DESI+PP+Mb (7.97 pG, L=8 kpc)", 7.968, 8.0),
                          ("95% CL upper (13.28 pG, L=16 kpc)", 13.280, 16.0)]:
    b0_uG = b0_pG * 1e-6
    B_iso = (1 + z_coma) ** 2 * b0_uG * Delta0_coma ** (2.0 / 3.0)
    B_2D = (1 + z_coma) ** 2 * b0_uG * math.sqrt((Delta0_coma ** 2 + 2.0 * Delta0_coma) / 3.0)
    B_1D = (1 + z_coma) ** 2 * b0_uG * math.sqrt((2.0 * Delta0_coma ** 2 + 1.0) / 3.0)
    Smin_B = sigma_min_from_A(4.7 / ((1 + z_coma) ** 2 * b0_uG), Delta0_coma)
    rm_51 = coma_sigma_rm(51.0, b0_uG, Lpar0, half_path=True)
    rm_1250 = coma_sigma_rm(1250.0, b0_uG, Lpar0, half_path=False)
    Smin_51 = (299.0 / rm_51["max1D"]) ** (2.0 / 3.0)
    Smin_1250 = (36.0 / rm_1250["max1D"]) ** (2.0 / 3.0)
    print(f"  Coma [{lbl}]: Delta_0={Delta0_coma:.1f}")
    print(f"    Core B [uG]: iso={B_iso:.4e}, 2D={B_2D:.4f}, max1D={B_1D:.4f} (obs 4.7 uG -> non-stretch shortfall {4.7/B_1D:.1f}x, Sigma_min^(B)={Smin_B:.1f})")
    print(f"    5C4.85 (51 kpc, obs 299 rad/m^2):   iso={rm_51['iso']:.4f}, bar1D={rm_51['bar1D']:.4f}, bar2D={rm_51['bar2D']:.4f}, max1D={rm_51['max1D']:.3f} ({299/rm_51['max1D']:.1f}x short, Limber Sigma_min^(RM)={Smin_51:.2f})")
    print(f"    5C4.42 (1250 kpc, obs 36 rad/m^2):  iso={rm_1250['iso']:.5f}, bar1D={rm_1250['bar1D']:.5f}, bar2D={rm_1250['bar2D']:.5f}, max1D={rm_1250['max1D']:.4f} ({36/rm_1250['max1D']:.0f}x short, Limber Sigma_min^(RM)={Smin_1250:.1f})")
    assert rm_51["max1D"] < 299.0 / 15.0
    assert rm_1250["max1D"] < 36.0 / 450.0
    assert abs(Smin_B - 4.7 / B_1D) / Smin_B < 1e-6

# CARLA J1510+5958 (z=1.72, obs sigma_RM > 155 rad/m^2, B_phys >= 0.4 uG)
z_carla = 1.72
ne_bar_carla = N_E0 * (1.0 + z_carla) ** 3
print(f"  CARLA J1510+5958 (z=1.72, n_e,bar={ne_bar_carla:.3e} cm^-3, obs sigma_RM > 155 rad/m^2, B_phys >= 0.4 uG):")
for L_kpc, ne_c in [(170.0, 1.052e-2), (340.0, 6.973e-3), (600.0, 4.716e-3)]:
    D_c = ne_c / ne_bar_carla
    for lbl, b0_pG, Lpar0 in [("PL+DESI (4.2 pG, L=4 kpc)", 4.2, 4.0),
                              ("PL+DESI+PP+Mb (9.6 pG, L=8 kpc)", 9.6, 8.0),
                              ("95% CL upper (16.0 pG, L=16 kpc)", 16.0, 16.0)]:
        b0_uG = b0_pG * 1e-6
        B_iso = (1 + z_carla) ** 2 * b0_uG * D_c ** (2.0 / 3.0)
        B_1D = (1 + z_carla) ** 2 * b0_uG * math.sqrt((2.0 * D_c ** 2 + 1.0) / 3.0)
        Smin_B = sigma_min_from_A(0.4 / ((1 + z_carla) ** 2 * b0_uG), D_c)
        s_base = K_RM_KPC * ne_c * ((1 + z_carla) ** 1.5) * b0_uG * math.sqrt((2.0 / 3.0) * L_kpc * Lpar0)
        s_iso = s_base * math.sqrt(D_c)
        s_b2d = s_base * math.sqrt(G_bar_2D(D_c))
        s_m1d = s_base * D_c
        Smin_RM = (155.0 / s_m1d) ** (2.0 / 3.0)
        print(f"    L={L_kpc:3.0f} kpc (D={D_c:4.0f}) [{lbl}]: B_iso={B_iso:.4f}, B_1D={B_1D:.4f} uG (Sigma_min^B={Smin_B:.2f}) | "
              f"s_iso={s_iso:.3f}, s_bar2D={s_b2d:.3f}, s_max1D={s_m1d:.2f} rad/m^2 ({155/s_m1d:.2f}x short, Sigma_min^RM={Smin_RM:.2f})")
        assert s_m1d < 155.0 / 2.5
        assert B_1D < 0.4 / 1.7

# A3667-A3651 filament (z=0.058, central ne=5.5e-5, Delta=215, L=4000 kpc; inc=60 deg to sky => theta=30 deg to axis)
z_fil, ne_fil, D_fil, L_fil = 0.058, 5.5e-5, 215.0, 4000.0
F_fil_215 = np.diag([1.0, 1.0 / math.sqrt(D_fil), 1.0 / math.sqrt(D_fil)])
n_fil_obs = np.array([math.cos(math.radians(30.0)), math.sin(math.radians(30.0)), 0.0])
print(f"  A3667-A3651 Filament (z=0.058, ne=5.5e-5, Delta={D_fil:.0f}, L=4 Mpc, inc=60° to sky -> theta=30° to axis):")
for lbl, b0_pG, Lpar0 in [("PL+DESI (3.49 pG, L=4 kpc)", 3.486, 4.0),
                          ("PL+DESI+PP+Mb (7.97 pG, L=8 kpc)", 7.968, 8.0),
                          ("95% CL upper (13.28 pG, L=16 kpc)", 13.280, 16.0)]:
    b0_uG = b0_pG * 1e-6
    B_iso = (1 + z_fil) ** 2 * b0_uG * D_fil ** (2.0 / 3.0)
    B_2D = (1 + z_fil) ** 2 * b0_uG * math.sqrt((D_fil ** 2 + 2.0 * D_fil) / 3.0)
    B_1D = (1 + z_fil) ** 2 * b0_uG * math.sqrt((2.0 * D_fil ** 2 + 1.0) / 3.0)
    Smin_B = sigma_min_from_A(0.1 / ((1 + z_fil) ** 2 * b0_uG), D_fil)
    s_base = K_RM_KPC * ne_fil * ((1 + z_fil) ** 1.5) * b0_uG * math.sqrt((2.0 / 3.0) * L_fil * Lpar0)
    s_iso = s_base * math.sqrt(D_fil)
    s_2d_90 = s_base * math.sqrt(G_exact(F_fil_215, np.array([0.0, 1.0, 0.0])))
    s_2d_obs = s_base * math.sqrt(G_exact(F_fil_215, n_fil_obs))
    s_2d_bar = s_base * math.sqrt(G_bar_2D(D_fil))
    s_m1d = s_base * D_fil
    Smin_RM = (6.9 / s_m1d) ** (2.0 / 3.0)
    print(f"    [{lbl}]: B_iso={B_iso*1e3:.3f}, B_2D={B_2D*1e3:.3f}, B_1D={B_1D*1e3:.3f} nG (obs >100 nG -> {100/(B_1D*1e3):.1f}x short, Sigma_min^B={Smin_B:.1f})")
    print(f"      sigma_RM: iso={s_iso:.5f}, 2D(90°axis)={s_2d_90:.5f}, 2D(30°axis/60°sky)={s_2d_obs:.5f}, 2D(bar)={s_2d_bar:.5f}, max1D={s_m1d:.4f} rad/m^2 ({6.9/s_m1d:.0f}x short, {6.9/s_2d_obs:.0f}x at 60°sky, Limber Sigma_min^RM={Smin_RM:.1f})")
    assert s_m1d < 6.9 / 240.0
    assert B_1D < 0.1 / 38.0

# LOFAR stacked cosmic filaments (z=0, Delta=10, Carretti+24: B_{f,0}^{10} = 4-10 nG)
D_lof = 10.0
print("  LOFAR Cosmic Filaments (z=0, Delta=10, obs B_{f,0}^{10} = 4-10 nG):")
for lbl, b0_pG in [("PL+DESI (3.49 pG)", 3.486),
                   ("PL+DESI+PP+Mb (7.97 pG)", 7.968),
                   ("95% CL upper (13.28 pG)", 13.280)]:
    b0_nG = b0_pG * 1e-3
    B_iso = b0_nG * D_lof ** (2.0 / 3.0)
    B_2D = b0_nG * math.sqrt((D_lof ** 2 + 2.0 * D_lof) / 3.0)
    B_1D = b0_nG * math.sqrt((2.0 * D_lof ** 2 + 1.0) / 3.0)
    Smin_lo = sigma_min_from_A(4.0 / b0_nG, D_lof)
    Smin_hi = sigma_min_from_A(10.0 / b0_nG, D_lof)
    print(f"    [{lbl}]: B_iso={B_iso:.4f}, B_2D={B_2D:.4f}, max1D={B_1D:.4f} nG "
          f"(non-stretch shortfall {4/B_1D:.1f}x-{10/B_1D:.1f}x; Sigma_min^B={Smin_lo:.1f}-{Smin_hi:.1f})")
    assert B_1D < 4.0 / 36.0

# Scale-invariant PMF benchmark (Carretti+24: B_1Mpc = 0.37 nG)
B_si_lof_2D = 0.37 * math.sqrt((10.0 ** 2 + 20.0) / 3.0)
B_si_coma_iso = (1 + z_coma) ** 2 * 0.37e-3 * Delta0_coma ** (2.0 / 3.0)
B_si_coma_1D = (1 + z_coma) ** 2 * 0.37e-3 * math.sqrt((2.0 * Delta0_coma ** 2 + 1.0) / 3.0)
print(f"  Scale-invariant PMF (0.37 nG): LOFAR 2D-fil = {B_si_lof_2D:.2f} nG; "
      f"Coma core iso = {B_si_coma_iso:.3f} uG ({4.7/B_si_coma_iso:.1f}x below 4.7 uG; 1D pancake = {B_si_coma_1D:.2f} uG)")
assert abs(B_si_lof_2D - 2.340) < 0.01

# ==============================================================================
# 2. THEOREM 2: GENERAL-THETA SCALE EQUIVALENCE, SEED-MEMORY DECAY & ICM DIAGRAM
# ==============================================================================
print("\n" + "=" * 78)
print("2. THEOREM 2: GENERAL-THETA WEAKLY-COLLISIONAL SCALE EQUIVALENCE & ICM DIAGRAM")
print("=" * 78)


def secular_exact_x(t_over_tau: float, x0: float, theta: float) -> float:
    """Exact solution x(t) = E_M(t)/E_{M,sat} of dx/dt = (1/tau) x^(1-p)(1-x), p=(1-theta)/(2 theta)."""
    p = (1.0 - theta) / (2.0 * theta)
    y0 = x0 ** p
    if abs(p - 1.0) < 1e-12:
        return 1.0 - (1.0 - x0) * math.exp(-t_over_tau)
    if abs(p - 0.5) < 1e-12:
        y = math.tanh(math.atanh(y0) + 0.5 * t_over_tau)
        return y ** 2
    F = lambda y: y * float(special.hyp2f1(1.0, p, 1.0 + p, y ** (1.0 / p)))
    target = F(y0) + p * t_over_tau
    y_sol = optimize.brentq(lambda y: F(y) - target, y0, 1.0 - 1e-14, xtol=1e-13)
    return y_sol ** (1.0 / p)


for theta in (1.0 / 3.0, 0.40, 0.50):
    p = (1.0 - theta) / (2.0 * theta)
    x0 = 1.0e-4
    t_eval = 1.2
    sol = integrate.solve_ivp(
        lambda t, y: [y[0] ** (1.0 - p) * (1.0 - y[0])],
        (0.0, t_eval), [x0], method="DOP853", rtol=1e-12, atol=1e-15
    )
    x_ode = float(sol.y[0, -1])
    x_ana = secular_exact_x(t_eval, x0, theta)
    assert abs(x_ode - x_ana) / x_ana < 1e-9, (theta, x_ode, x_ana)
    eps = 1e-6
    B_p = math.sqrt(secular_exact_x(t_eval, x0 * (1.0 + eps) ** 2, theta))
    B_m = math.sqrt(secular_exact_x(t_eval, x0 * (1.0 - eps) ** 2, theta))
    S_fd = (math.log(B_p) - math.log(B_m)) / (2.0 * eps)
    S_ana = ((x0 / x_ana) ** p) * (1.0 - x_ana) / (1.0 - x0)
    assert abs(S_fd - S_ana) / max(S_ana, 1e-15) < 1e-6, (theta, S_fd, S_ana)
    print(f"  theta={theta:.4f} (p={p:.3f}): x_ana={x_ana:.8f}, |ode-ana|/ana={abs(x_ode-x_ana)/x_ana:.2e}, "
          f"S_ana={S_ana:.4e}, |S_fd-S_ana|/S_ana={abs(S_fd-S_ana)/S_ana:.2e}")

Re_whole_13 = 6.0 ** ((1.0 + 1.0 / 3.0) / (2.0 / 3.0))
Re_whole_12 = 6.0 ** ((1.0 + 0.5) / 1.0)
assert abs(Re_whole_13 - 36.0) < 1e-12
assert abs(Re_whole_12 - 6.0 ** 1.5) < 1e-12
print(f"  Whole-cluster regulation thresholds (C_lim=1): Re_par <= {Re_whole_13:.1f} (theta=1/3), "
      f"<= {Re_whole_12:.2f} (theta=1/2)")

# 2(b) Radial ICM & Filament Phase Diagram (including exact B_uhb and B_kin floors)
R500_C = 1310.0  # kpc
R200_C = 2000.0  # kpc


def icm_state(ne: float, T_keV: float, u0_kms: float, l0_kpc: float,
              theta: float = 1.0 / 3.0, C_lim: float = 1.0, CE_eff: float = 0.10,
              f_sat: float = 0.304, exact_lnL: bool = False):
    kT = T_keV * KEV_ERG
    T_K = kT / K_B
    lnL = (37.8 + math.log((T_K / 1.0e8) * ((ne / 1.0e-3) ** (-0.5)))) if exact_lnL else 40.0
    rho = ne * 1.16 * M_P
    n_p = ne / 1.158
    nu_ii = (4.0 * math.sqrt(math.pi) / 3.0) * n_p * (E_CHG ** 4) * lnL / (math.sqrt(M_P) * kT ** 1.5)
    v_ti = math.sqrt(2.0 * kT / M_P)
    c_s = math.sqrt((5.0 / 3.0) * kT / (0.59 * M_P))
    nu_par_Sp = 0.96 * (n_p * kT / rho) / nu_ii
    u0 = u0_kms * 1.0e5
    l0 = l0_kpc * KPC_CM
    t0_gyr = (l0 / u0) / GYR_S
    Re_par = u0 * l0 / nu_par_Sp
    Re_red = Re_par / (2.0 * math.pi)  # St-Onge+20 Eq. (2.2) convention l_0^SKSS = L/(2 pi)
    B_eq_G = math.sqrt(4.0 * math.pi * rho) * u0
    B_mag_G = M_P * C_LIGHT * nu_ii / E_CHG
    B_lim_G = B_eq_G * math.sqrt(6.0 / C_lim) * (Re_par ** (-theta / (1.0 + theta)))
    rho_i_eq = v_ti * M_P * C_LIGHT / (E_CHG * B_eq_G)
    # Drift-kinetic gyroradius floor: l_{mu_par,eff}(B_kin) = rho_i(B_kin)
    B_kin_G = B_eq_G * ((rho_i_eq / l0) * (6.0 / C_lim) ** (1.0 / (2.0 * theta))) ** (theta / (1.0 + theta))
    # General-theta ultra-high-beta hard-wall breakdown floor: nu_eff(B_uhb) = Omega_i(B_uhb)
    pref_uhb = ((2.88 / C_lim) * (2.0 * n_p * kT / (rho * (u0 ** 2))) * (u0 / v_ti)
                * (rho_i_eq / l0) * ((6.0 / C_lim) ** ((1.0 - theta) / (2.0 * theta))))
    B_uhb_G = B_eq_G * (pref_uhb ** (theta / (2.0 * theta + 1.0)))
    # Direct self-consistency check: nu_eff(B_uhb) == Omega_i(B_uhb)
    l_mu_uhb = l0 * (math.sqrt(C_lim / 6.0) * (B_uhb_G / B_eq_G)) ** (1.0 / theta)
    S_mu_uhb = (u0 * ((l_mu_uhb / l0) ** theta)) / l_mu_uhb
    nu_eff_uhb = (2.88 / C_lim) * (8.0 * math.pi * n_p * kT / (B_uhb_G ** 2)) * S_mu_uhb
    Om_i_uhb = E_CHG * B_uhb_G / (M_P * C_LIGHT)
    assert abs(nu_eff_uhb / Om_i_uhb - 1.0) < 1e-12
    B_sat_uG = math.sqrt(f_sat) * B_eq_G * 1.0e6
    tau_sec_gyr = (f_sat / CE_eff) * t0_gyr
    return dict(rho=rho, nu_ii=nu_ii, v_ti=v_ti, c_s=c_s, t0_gyr=t0_gyr, Re_par=Re_par, Re_red=Re_red,
                B_eq_uG=B_eq_G * 1.0e6, B_sat_uG=B_sat_uG, B_mag_G=B_mag_G,
                B_lim_uG=B_lim_G * 1.0e6, B_kin_G=B_kin_G, B_uhb_G=B_uhb_G, tau_sec_gyr=tau_sec_gyr)


def coma_point(r_kpc: float, model: str = "2B", M_t: float = 0.25, CE_eff: float = 0.10, exact_lnL: bool = False):
    ne = coma_ne(r_kpc)
    T = 8.2 * (1.0 + (r_kpc / (0.8 * R500_C)) ** 2) ** (-0.32)
    c_s_kms = math.sqrt((5.0 / 3.0) * T * KEV_ERG / (0.59 * M_P)) / 1.0e5
    u0_kms = M_t * c_s_kms
    if model == "2A":
        l0_kpc, t_avail = 200.0, 8.0
    elif model == "2B":
        l0_kpc = math.sqrt(rc_coma ** 2 + r_kpc ** 2) / (3.0 * beta_coma)
        t_avail = 8.0
    elif model == "2B_acc":
        l0_kpc = math.sqrt(rc_coma ** 2 + r_kpc ** 2) / (3.0 * beta_coma)
        t_avail = 8.0 / (1.0 + 0.5 * (r_kpc / R500_C) ** 1.5)
    else:
        raise ValueError(model)
    st = icm_state(ne, T, u0_kms, l0_kpc, theta=1.0 / 3.0, CE_eff=CE_eff, exact_lnL=exact_lnL)
    st["r_kpc"] = r_kpc
    st["ne"] = ne
    st["T_keV"] = T
    st["l0_kpc"] = l0_kpc
    st["t_avail"] = t_avail
    st["N_eddy"] = t_avail / st["t0_gyr"]
    st["B_fin_uG"] = st["B_sat_uG"] * math.sqrt(1.0 - math.exp(-t_avail / st["tau_sec_gyr"]))
    return st


print("\n2(b) Coma Radial Phase Diagram (Models 2A, 2B, 2B_acc + CE_eff & lnL sensitivity):")
for m in ("2A", "2B", "2B_acc"):
    pts = [coma_point(r, model=m) for r in (50.0, 150.0, 300.0, 500.0, 750.0, 1000.0, 1310.0, 1650.0, 2000.0, 2500.0)]
    eta_in = math.log(pts[3]["B_fin_uG"] / pts[0]["B_fin_uG"]) / math.log(pts[3]["ne"] / pts[0]["ne"])
    eta_out = math.log(pts[-1]["B_fin_uG"] / pts[5]["B_fin_uG"]) / math.log(pts[-1]["ne"] / pts[5]["ne"])
    print(f"  Model {m:6s}: r=50 -> Re_par={pts[0]['Re_par']:5.2f}, B_fin={pts[0]['B_fin_uG']:.2f} uG; "
          f"R500 -> Re_par={pts[6]['Re_par']:4.2f}, B_fin={pts[6]['B_fin_uG']:.2f} uG; "
          f"R200 -> Re_par={pts[8]['Re_par']:4.2f}, B_fin={pts[8]['B_fin_uG']:.2f} uG | "
          f"eta_in={eta_in:.3f}, eta_out={eta_out:.3f}")
    if m == "2B":
        print("    Model 2B radial detail (r, l0, Re_par, t0, N_eddy, B_sat, B_fin, B_lim/B_eq, B_kin, B_uhb):")
        for p in (pts[0], pts[3], pts[6], pts[8], pts[9]):
            print(f"      r={p['r_kpc']:4.0f}: l0={p['l0_kpc']:6.1f}, Re_par={p['Re_par']:5.2f}, "
                  f"t0={p['t0_gyr']:.2f}, N_eddy={p['N_eddy']:5.2f}, B_sat={p['B_sat_uG']:.2f}, "
                  f"B_fin={p['B_fin_uG']:.2f}, B_lim/B_eq={p['B_lim_uG']/p['B_eq_uG']:.2f}, "
                  f"B_kin={p['B_kin_G']*1e9:.2f} nG, B_uhb={p['B_uhb_G']*1e9:.2f} nG")
    assert all(p["B_lim_uG"] > p["B_eq_uG"] for p in pts)
    assert pts[0]["Re_par"] < Re_whole_13
    if m == "2B":
        assert 0.50 < eta_in < 0.56 and 0.72 < eta_out < 0.78
    if m == "2B_acc":
        assert 0.50 < eta_in < 0.56 and 0.85 < eta_out < 0.92

# Sensitivity to Vazza+18 CE_eff=0.04, exact lnL(n_e, T), and M_t=0.30 whole-cluster check
pts_v18 = [coma_point(r, model="2B", CE_eff=0.04) for r in (50.0, 500.0, 1000.0, 2500.0)]
eta_in_v18 = math.log(pts_v18[1]["B_fin_uG"] / pts_v18[0]["B_fin_uG"]) / math.log(pts_v18[1]["ne"] / pts_v18[0]["ne"])
eta_out_v18 = math.log(pts_v18[3]["B_fin_uG"] / pts_v18[2]["B_fin_uG"]) / math.log(pts_v18[3]["ne"] / pts_v18[2]["ne"])
re50_2a_lnl = coma_point(50.0, model="2A", M_t=0.25, exact_lnL=True)["Re_par"]
re50_2b_lnl = coma_point(50.0, model="2B", M_t=0.25, exact_lnL=True)["Re_par"]
re50_2a_m30 = coma_point(50.0, model="2A", M_t=0.30, exact_lnL=False)["Re_par"]
re50_2a_m30_lnl = coma_point(50.0, model="2A", M_t=0.30, exact_lnL=True)["Re_par"]
re50_2b_m30 = coma_point(50.0, model="2B", M_t=0.30, exact_lnL=False)["Re_par"]
print(f"  Sensitivity: CE_eff=0.04 (2B) -> B(50)={pts_v18[0]['B_fin_uG']:.2f} uG, eta_in={eta_in_v18:.3f}, eta_out={eta_out_v18:.3f}")
print(f"  Exact lnL (M_t=0.25): Re_par(50 kpc) = {re50_2a_lnl:.2f} (2A), {re50_2b_lnl:.2f} (2B) [both < 36]")
print(f"  M_t=0.30 core check: Re_par(50 kpc) = {re50_2a_m30:.2f} (2A lnL=40, slightly >36), "
      f"{re50_2a_m30_lnl:.2f} (2A exact lnL, <36), {re50_2b_m30:.2f} (2B lnL=40, <36)")
assert eta_out_v18 > 0.80 and re50_2a_lnl < Re_whole_13 and re50_2b_lnl < Re_whole_13
assert re50_2a_m30 > Re_whole_13 and re50_2a_m30_lnl < Re_whole_13 and re50_2b_m30 < Re_whole_13

# 2(b-ext) COMPLETE Coma Stokes-extinction phase boundary across ENTIRE quoted range
#          Re_crit in [2*pi*0.7=4.398, 2*pi*1.0=6.283] and M_t in [0.15, 0.35] for Models 2A & 2B
print("\n2(b-ext) COMPLETE Coma Stokes-Extinction Audit (Models 2A & 2B, Full Re_crit & M_t Grid):")

# Exact Model 2B shallow minimum (because l_0(r) ~ r nearly cancels T^2/n_e ~ r^0.97 => Re_par ~ r^(+0.03))
min_2b = {}
for ex in (False, True):
    res = optimize.minimize_scalar(lambda r: coma_point(r, "2B", 0.25, exact_lnL=ex)["Re_par"],
                                   bounds=(1000.0, 20000.0), method="bounded")
    min_2b[ex] = (res.x, res.fun / 0.25)  # (r_min, Re_min / M_t)
    print(f"  Model 2B shallow minimum (exact_lnL={str(ex):5s}): Re_par/M_t = {res.fun/0.25:.4f} "
          f"(Re_par={res.fun:.4f} at M_t=0.25) at r_min = {res.x:.1f} kpc")

# Exact analytic phase boundary K_1250 = Re_par(1250 kpc; M_t=1) and K_1489 = Re_par(1489 kpc; M_t=1):
# Because Re_par is strictly linear in M_t, r_ext < r_obs iff Re_crit / M_t > K_{r_obs}!
K_bounds = {}
for m in ("2A", "2B"):
    for ex in (False, True):
        K1250 = coma_point(1250.0, m, 1.0, exact_lnL=ex)["Re_par"]
        K1489 = coma_point(1489.0, m, 1.0, exact_lnL=ex)["Re_par"]
        K_bounds[(m, ex)] = (K1250, K1489)
        print(f"  Model {m} (exact_lnL={str(ex):5s}): r_ext < 1250 kpc iff Re_crit/M_t > {K1250:7.4f} "
              f"(at M_t=0.25: Re_crit > {0.25*K1250:.4f}; at Re_crit=4.40/6.28: M_t < {2*math.pi*0.7/K1250:.4f}/{2*math.pi/K1250:.4f})")
        print(f"    r_ext < 1489 kpc iff Re_crit/M_t > {K1489:7.4f} "
              f"(at M_t=0.25: Re_crit > {0.25*K1489:.4f}; at Re_crit=4.40/6.28: M_t < {2*math.pi*0.7/K1489:.4f}/{2*math.pi/K1489:.4f})")

# Full 2 x 2 x 5 x 6 = 120-point grid test & assertion
Re_grid = [
    (2.0 * math.pi * 0.7, "2pi*0.7"),
    (4.40,                "4.400"),
    (5.00,                "5.000"),
    (5.65,                "5.650"),
    (2.0 * math.pi * 0.9, "2pi*0.9"),
    (2.0 * math.pi * 1.0, "2pi*1.0"),
]
Mt_grid = (0.15, 0.20, 0.25, 0.30, 0.35)
grid_count = 0
for m in ("2A", "2B"):
    for ex in (False, True):
        K1250, K1489 = K_bounds[(m, ex)]
        r_hi = 50000.0 if m == "2A" else min_2b[ex][0]
        if not ex:
            print(f"\n  Full (M_t, Re_crit) extinction radius grid [kpc] — Model {m} (lnL=40):")
            print("    M_t   | " + " | ".join(f"{tag:>11s}" for _, tag in Re_grid))
        for Mt in Mt_grid:
            row_strs = []
            re_lo = coma_point(10.0, m, Mt, exact_lnL=ex)["Re_par"]
            re_hi = coma_point(r_hi, m, Mt, exact_lnL=ex)["Re_par"]
            for rc_c, tag in Re_grid:
                grid_count += 1
                if re_lo > rc_c > re_hi:
                    r_ext = optimize.brentq(
                        lambda r: coma_point(r, m, Mt, exact_lnL=ex)["Re_par"] - rc_c,
                        10.0, r_hi, xtol=1e-9
                    )
                    inside_1250 = r_ext < 1250.0
                    inside_1489 = r_ext < 1489.0
                    row_strs.append(f"{r_ext:10.1f}{'*' if inside_1250 else ' '}")
                else:
                    # Never drops below rc_c (for 2B when rc_c <= Re_min)
                    assert m == "2B" and rc_c <= re_hi
                    r_ext = math.inf
                    inside_1250 = False
                    inside_1489 = False
                    row_strs.append(f"{'NONE':>10s} ")
                # Exact analytic boundary assertions across ALL 120 grid points!
                assert inside_1250 == (rc_c / Mt > K1250), (m, ex, Mt, rc_c, r_ext, K1250)
                assert inside_1489 == (rc_c / Mt > K1489), (m, ex, Mt, rc_c, r_ext, K1489)
                # Explicit Model 2A robustness assertion across entire quoted range & M_t<=0.35
                if m == "2A":
                    assert r_ext < 1250.0
            if not ex:
                print(f"    {Mt:.2f}  | " + " | ".join(row_strs))

assert grid_count == 120
# Explicit assertions for reviewer-highlighted Model 2B numbers (M_t=0.25 & M_t=0.30, lnL=40):
r2b_440_skss = optimize.brentq(lambda r: coma_point(r, "2B", 0.25)["Re_par"] - 2.0 * math.pi * 0.7, 10.0, min_2b[False][0])
r2b_440_lit = optimize.brentq(lambda r: coma_point(r, "2B", 0.25)["Re_par"] - 4.40, 10.0, min_2b[False][0])
r2b_500 = optimize.brentq(lambda r: coma_point(r, "2B", 0.25)["Re_par"] - 5.00, 10.0, min_2b[False][0])
r2b_565 = optimize.brentq(lambda r: coma_point(r, "2B", 0.25)["Re_par"] - 5.65, 10.0, min_2b[False][0])
r2b_628 = optimize.brentq(lambda r: coma_point(r, "2B", 0.25)["Re_par"] - 2.0 * math.pi, 10.0, min_2b[False][0])
r2b_628_m30 = optimize.brentq(lambda r: coma_point(r, "2B", 0.30)["Re_par"] - 2.0 * math.pi, 10.0, min_2b[False][0])
r2b_628_m30_lnl = optimize.brentq(lambda r: coma_point(r, "2B", 0.30, exact_lnL=True)["Re_par"] - 2.0 * math.pi, 10.0, min_2b[True][0])
assert abs(r2b_440_skss - 5293.1) < 1.0 and r2b_440_skss > 1250.0
assert abs(r2b_440_lit - 5158.6) < 1.0 and r2b_440_lit > 1250.0
assert abs(r2b_500 - 1718.4) < 1.0 and r2b_500 > 1250.0
assert abs(r2b_565 - 1225.3) < 1.0 and r2b_565 < 1250.0
assert abs(r2b_628 - 989.3) < 1.0 and r2b_628 < 1250.0
assert abs(r2b_628_m30 - 1484.6) < 1.0 and r2b_628_m30 > 1250.0
assert abs(r2b_628_m30_lnl - 1346.6) < 1.0 and r2b_628_m30_lnl > 1250.0
print(f"  Verified all {grid_count} (model, exact_lnL, M_t, Re_crit) grid points (* denotes r_ext < 1250 kpc).")
print(f"  Model 2B (M_t=0.25, lnL=40): r_ext = {r2b_440_skss:.1f} (2pi*0.7) / {r2b_440_lit:.1f} (4.40) / "
      f"{r2b_500:.1f} (5.00) / {r2b_565:.1f} (5.65) / {r2b_628:.1f} kpc (2pi); "
      f"at M_t=0.30 & 2pi: {r2b_628_m30:.1f} kpc (lnL=40), {r2b_628_m30_lnl:.1f} kpc (exact lnL) [both > 1250 kpc].")

# 2(c) CARLA J1510+5958, A3667-A3651, and LOFAR filaments
print("\n2(c) Proto-Cluster & Cosmic-Filament Dynamo Benchmarks:")
carla_st = icm_state(6.973e-3, 4.0, 250.0, 100.0, theta=1.0 / 3.0)
a3667_st = icm_state(5.5e-5, 0.91, 150.0, 500.0, theta=1.0 / 3.0)
lofar_st = icm_state(2.21e-6, 0.20, 100.0, 1000.0, theta=1.0 / 3.0)
for name, st, t_av in [("CARLA J1510 (z=1.72)", carla_st, 2.0),
                       ("A3667-A3651 filament", a3667_st, 6.0),
                       ("LOFAR filament (D=10)", lofar_st, 8.0)]:
    B_sec = st["B_sat_uG"] * math.sqrt(1.0 - math.exp(-t_av / st["tau_sec_gyr"]))
    print(f"  {name:22s}: Re_par={st['Re_par']:6.2f}, t0={st['t0_gyr']:.2f} Gyr, "
          f"N_eddy={t_av/st['t0_gyr']:4.2f}, B_kin={st['B_kin_G']*1e9:.3f} nG, "
          f"B_uhb={st['B_uhb_G']*1e9:.3f} nG, B_eq={st['B_eq_uG']:.3f} uG, B_reg(t)={B_sec:.3f} uG")
# In LOFAR filaments, even the non-stretching 1D-compressed 2503.09599 PL+DESI+PP+Mb field (65.2 pG) lies below B_uhb (217 pG)
B_1D_lofar_G = 7.968e-12 * math.sqrt((2.0 * 10.0 ** 2 + 1.0) / 3.0)
assert B_1D_lofar_G < lofar_st["B_uhb_G"]

# CARLA Spitzer-Braginskii kinematic vs Biermann & 2503.09599 seeds (including T=2-5 keV sensitivity)
D_carla_340 = 6.973e-3 / ne_bar_carla
B_bier_comp_uG = 1.0e-18 * ((1.0 + z_carla) ** 2) * (D_carla_340 ** (2.0 / 3.0)) * 1.0e6
B_pmf_comp_uG = 9.6e-12 * ((1.0 + z_carla) ** 2) * (D_carla_340 ** (2.0 / 3.0)) * 1.0e6
efold_bier = math.log(0.4 / B_bier_comp_uG)
efold_pmf = math.log(0.4 / B_pmf_comp_uG)
for cK in (0.03, 0.05, 0.10):
    gamma_sp = cK * math.sqrt(carla_st["Re_par"]) / carla_st["t0_gyr"]
    t_bier = efold_bier / gamma_sp
    t_pmf = efold_pmf / gamma_sp
    print(f"  CARLA Spitzer (T=4 keV, c_K={cK:.2f}): gamma={gamma_sp:.2f} Gyr^-1 -> "
          f"t_Bier={t_bier:.2f} Gyr (> t(1.72)=3.78!), t_PMF={t_pmf:.2f} Gyr")
    assert t_bier > ages[1.72]

print("  CARLA proto-ICM temperature sensitivity (M_t=0.25, T=2-5 keV):")
for T_car in (2.0, 3.0, 4.0, 5.0):
    cs_kms = math.sqrt((5.0 / 3.0) * T_car * KEV_ERG / (0.59 * M_P)) / 1.0e5
    st_T = icm_state(6.973e-3, T_car, 0.25 * cs_kms, 100.0, theta=1.0 / 3.0)
    t_b05 = efold_bier / (0.05 * math.sqrt(st_T["Re_par"]) / st_T["t0_gyr"])
    t_b10 = efold_bier / (0.10 * math.sqrt(st_T["Re_par"]) / st_T["t0_gyr"])
    print(f"    T={T_car:.1f} keV (u0={0.25*cs_kms:5.1f} km/s): Re_par={st_T['Re_par']:6.1f}, "
          f"t_Bier(c_K=0.05/0.10)={t_b05:.2f}/{t_b10:.2f} Gyr (> t(1.72)={ages[1.72]:.2f})")
    assert t_b10 > ages[1.72]
assert lofar_st["t0_gyr"] > 8.0

# ==============================================================================
# 3. THEOREM 3: 1D ALPHA-OMEGA BVP + 3D LYAPUNOV-CARLSON POLARIZATION THEOREM
# ==============================================================================
print("\n" + "=" * 78)
print("3. THEOREM 3: 1D ALPHA-OMEGA BVP & 3D LYAPUNOV-CARLSON POLARIZATION")
print("=" * 78)


def cheb_diff(N: int):
    x = np.cos(np.pi * np.arange(N + 1) / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c *= (-1.0) ** np.arange(N + 1)
    X = np.tile(x, (N + 1, 1)).T
    dX = X - X.T
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
    D -= np.diag(np.sum(D, axis=1))
    return x, D


def dynamo_bvp_eigs(D_val: float, R_U: float, bc: str = "vacuum", profile: str = "sin", N: int = 48):
    z, D1 = cheb_diff(N)
    D2 = D1 @ D1
    a_full = np.sin(np.pi * z) if profile == "sin" else z.copy()
    L_ad = D2 - R_U * (np.eye(N + 1) + np.diag(z) @ D1)
    L_al = -(D1 @ np.diag(a_full))
    if bc == "vacuum":
        M = np.block([[L_ad[1:-1, 1:-1], L_al[1:-1, 1:-1]],
                      [D_val * np.eye(N - 1), L_ad[1:-1, 1:-1]]])
    elif bc == "mixed":
        B_bb = D1[np.ix_([0, N], [0, N])]
        B_bi = D1[np.ix_([0, N], range(1, N))]
        E_br = np.zeros((N + 1, N - 1))
        E_br[1:-1, :] = np.eye(N - 1)
        E_br[[0, N], :] = -linalg.solve(B_bb, B_bi)
        E_bp = np.zeros((N + 1, N - 1))
        E_bp[1:-1, :] = np.eye(N - 1)
        M = np.block([[L_ad[1:-1, :] @ E_br, L_al[1:-1, :] @ E_bp],
                      [D_val * np.eye(N - 1), L_ad[1:-1, :] @ E_bp]])
    elif bc == "conducting":
        Op = D1 - R_U * np.diag(z)
        B_bb = Op[np.ix_([0, N], [0, N])]
        B_bi = Op[np.ix_([0, N], range(1, N))]
        E = np.zeros((N + 1, N - 1))
        E[1:-1, :] = np.eye(N - 1)
        E[[0, N], :] = -linalg.solve(B_bb, B_bi)
        M = np.block([[L_ad[1:-1, :] @ E, L_al[1:-1, :] @ E],
                      [D_val * np.eye(N - 1), L_ad[1:-1, :] @ E]])
    else:
        raise ValueError(bc)
    ev = linalg.eigvals(M)
    return ev[np.argsort(-np.real(ev))]


def dynamo_bvp_gamma(D_val: float, R_U: float, profile: str = "sin", N: int = 48) -> float:
    return float(np.real(dynamo_bvp_eigs(D_val, R_U, "vacuum", profile, N)[0]))


def find_Dc_bvp(R_U: float, profile: str = "sin", N: int = 48) -> float:
    return -optimize.brentq(lambda D: dynamo_bvp_gamma(D, R_U, profile, N), -400.0, -0.5, xtol=1e-10)


print("3(a) Exact 1D Thin-Disk alpha-Omega Critical |D_c(R_U)| (Chebyshev N=48 vs N=64):")
for RU in (0.0, 1.1, 1.14, 1.36, 1.4, 2.0, 3.0, 5.0):
    dc_s48 = find_Dc_bvp(RU, "sin", 48)
    dc_s64 = find_Dc_bvp(RU, "sin", 64)
    dc_l48 = find_Dc_bvp(RU, "linear", 48)
    assert abs(dc_s48 - dc_s64) < 1e-8
    print(f"  R_U={RU:4.2f}: |D_c|(sin)={dc_s48:7.4f} (|N48-N64|={abs(dc_s48-dc_s64):.1e}), |D_c|(lin)={dc_l48:7.4f}")

g_9io9_0 = dynamo_bvp_gamma(-3.2, 0.0, "sin")
g_9io9_3 = dynamo_bvp_gamma(-3.2, 3.0, "sin")
g_spt_0 = dynamo_bvp_gamma(-2.3, 0.0, "sin")
g_spt_5 = dynamo_bvp_gamma(-2.3, 5.0, "sin")
g_mw8 = dynamo_bvp_gamma(-16.6, 1.4, "sin")
g_mw4 = dynamo_bvp_gamma(-33.9, 1.1, "sin")
g_mw8_t1 = dynamo_bvp_gamma(-16.6, 1.36, "sin")
g_mw4_t1 = dynamo_bvp_gamma(-33.9, 1.14, "sin")
assert g_9io9_0 < -0.89 and g_spt_0 < -1.13 and g_mw8 > 0.62 and g_mw4 > 2.18
ru_max_mw8 = optimize.brentq(lambda ru: dynamo_bvp_gamma(-16.6, ru, "sin"), 0.0, 10.0, xtol=1e-9)
ru_max_mw4 = optimize.brentq(lambda ru: dynamo_bvp_gamma(-33.9, ru, "sin"), 0.0, 15.0, xtol=1e-9)
print(f"  Vacuum BC growth rates gamma*t_diff: 9io9(RU=0)={g_9io9_0:+.4f}, 9io9(RU=3)={g_9io9_3:+.4f}; "
      f"SPT0346(RU=0)={g_spt_0:+.4f}, SPT0346(RU=5)={g_spt_5:+.4f}")
print(f"  MW (Chamandy+14 Table 1/2): r=8 kpc (RU=1.36/1.4)={g_mw8_t1:+.4f}/{g_mw8:+.4f} "
      f"(gamma={g_mw8_t1/0.601:.2f} Gyr^-1, blowout RU_max={ru_max_mw8:.4f}); "
      f"r=4 kpc (RU=1.14/1.1)={g_mw4_t1:+.4f}/{g_mw4:+.4f} "
      f"(gamma={g_mw4_t1/0.425:.2f} Gyr^-1, blowout RU_max={ru_max_mw4:.4f})")

# BC-independence check: mixed and conducting BCs
ev_9_mix0 = dynamo_bvp_eigs(-3.2, 0.0, "mixed")
ev_9_mix1 = dynamo_bvp_eigs(-3.2, 1.0, "mixed")
ev_s_mix0 = dynamo_bvp_eigs(-2.3, 0.0, "mixed")
ev_s_mix1 = dynamo_bvp_eigs(-2.3, 1.0, "mixed")
ev_9_con0 = dynamo_bvp_eigs(-3.2, 0.0, "conducting")
ev_s_con0 = dynamo_bvp_eigs(-2.3, 0.0, "conducting")
assert float(np.real(ev_9_mix0[1])) < -2.1 and float(np.real(ev_9_mix1[0])) < -0.64
assert float(np.real(ev_s_mix0[1])) < -2.2 and float(np.real(ev_s_mix1[0])) < -0.73
assert float(np.real(ev_9_con0[2])) < -2.4 and float(np.real(ev_s_con0[2])) < -2.4
print(f"  BC-independence (non-trivial modes): mixed(RU=0/1) 9io9=({np.real(ev_9_mix0[1]):+.4f}/{np.real(ev_9_mix1[0]):+.4f}), "
      f"SPT=({np.real(ev_s_mix0[1]):+.4f}/{np.real(ev_s_mix1[0]):+.4f}); "
      f"conducting(RU=0) 9io9={np.real(ev_9_con0[2]):+.4f}, SPT={np.real(ev_s_con0[2]):+.4f}")


# 3(b) Exact 3D Lyapunov-Carlson Dust vs Synchrotron Polarization Tensor
def M_carlson(C: np.ndarray) -> np.ndarray:
    """Exact M_ij = E[B_i B_j / |B|^2] for B ~ N(0, C) via Carlson elliptic integral R_D."""
    evals, evecs = np.linalg.eigh(C)
    mu1, mu2, mu3 = float(evals[0]), float(evals[1]), float(evals[2])
    inv1, inv2, inv3 = 1.0 / mu1, 1.0 / mu2, 1.0 / mu3
    pref = 1.0 / (3.0 * math.sqrt(mu1 * mu2 * mu3))
    m = [
        pref * float(special.elliprd(inv2, inv3, inv1)),
        pref * float(special.elliprd(inv1, inv3, inv2)),
        pref * float(special.elliprd(inv1, inv2, inv3)),
    ]
    return evecs @ np.diag(m) @ evecs.T


# Verify Lyapunov stationarity G C + C G^T - 2 C + 2 diag(1, 1, eps_z) = 0
for Sh, ez in [(0.6, 1.0), (1.5, 0.5)]:
    G_sh = np.array([[0.0, 0.0, 0.0], [-Sh, 0.0, 0.0], [0.0, 0.0, 0.0]])
    C_cyl = np.array([[1.0, -0.5 * Sh, 0.0], [-0.5 * Sh, 1.0 + 0.5 * Sh ** 2, 0.0], [0.0, 0.0, ez]])
    res = G_sh @ C_cyl + C_cyl @ G_sh.T - 2.0 * C_cyl + 2.0 * np.diag([1.0, 1.0, ez])
    assert np.max(np.abs(res)) < 1e-14

# Verify Carlson identity against direct quadrature and 400k Monte Carlo samples
C_test = np.array([[1.0, -0.75, 0.0], [-0.75, 2.125, 0.0], [0.0, 0.0, 0.65]])
M_c = M_carlson(C_test)
M_q = np.zeros((3, 3))
for i in range(3):
    for j in range(3):
        M_q[i, j], _ = integrate.quad(
            lambda s: (C_test @ np.linalg.inv(np.eye(3) + 2.0 * s * C_test)
                       / math.sqrt(np.linalg.det(np.eye(3) + 2.0 * s * C_test)))[i, j],
            0.0, np.inf, epsrel=1e-11
        )
L_chol = np.linalg.cholesky(C_test)
B_mc = L_chol @ rng.normal(size=(3, 400000))
B2_mc = np.sum(B_mc ** 2, axis=0)
M_mc = (B_mc / B2_mc) @ B_mc.T / B_mc.shape[1]
assert abs(np.trace(M_c) - 1.0) < 1e-14
assert np.max(np.abs(M_c - M_q)) < 1e-10
assert np.max(np.abs(M_c - M_mc)) < 2.5e-3
print(f"\n3(b) Carlson R_D tensor verified: |Tr-1|={abs(np.trace(M_c)-1):.1e}, "
      f"max|Carlson-Quad|={np.max(np.abs(M_c-M_q)):.2e}, max|Carlson-MC|={np.max(np.abs(M_c-M_mc)):.2e}")

# Verify exact face-on small-Sh dust/sync ratio = 2/5 and quadratic global laws
C_small = np.array([[1.0, -0.005, 0.0], [-0.005, 1.0 + 0.5e-4, 0.0], [0.0, 0.0, 1.0]])
M_sm = M_carlson(C_small)
P_dust_sm = math.hypot(M_sm[0, 0] - M_sm[1, 1], 2.0 * M_sm[0, 1])
P_sync_sm = math.hypot(C_small[0, 0] - C_small[1, 1], 2.0 * C_small[0, 1]) / (C_small[0, 0] + C_small[1, 1])
C_ren_sm = np.array([[1.0, -0.01, 0.0], [-0.01, 1.0 + 1.0e-4, 0.0], [0.0, 0.0, 1.0]])
M_ren_sm = M_carlson(C_ren_sm)
assert abs(P_dust_sm / P_sync_sm - 0.4) < 1e-4
assert abs((1.0 - 3.0 * M_sm[2, 2]) / (0.01 ** 2) - 1.0 / 14.0) < 2e-6
assert abs((1.0 - 3.0 * M_ren_sm[2, 2]) / (0.01 ** 2) - 3.0 / 35.0) < 2e-6
print(f"  Small-Sh limits verified: (P_dust/p0)/(P_sync/p_max) = {P_dust_sm/P_sync_sm:.6f} (exact 2/5=0.4), "
      f"OU (1-3 m_z)/Sh^2 = {(1-3*M_sm[2,2])/1e-4:.7f} (exact 1/14={1/14:.7f}), "
      f"1-step ren (1-3 m_z)/Sh^2 = {(1-3*M_ren_sm[2,2])/1e-4:.7f} (exact 3/35={3/35:.7f})")


def disk_pol_observables(Sh: float, eps_z: float, inc_deg: float, p0: float = 0.15, closure: str = "OU"):
    if closure == "OU":
        C_cyl = np.array([[1.0, -0.5 * Sh, 0.0], [-0.5 * Sh, 1.0 + 0.5 * Sh ** 2, 0.0], [0.0, 0.0, eps_z]])
    elif closure == "ren":
        C_cyl = np.array([[1.0, -Sh, 0.0], [-Sh, 1.0 + Sh ** 2, 0.0], [0.0, 0.0, eps_z]])
    else:
        raise ValueError(closure)
    M_cyl = M_carlson(C_cyl)
    mz = float(M_cyl[2, 2])
    inc = math.radians(inc_deg)
    Q_glob = p0 * 0.5 * (1.0 - 3.0 * mz) * (math.sin(inc) ** 2)
    I_glob = 1.0 - p0 * 0.5 * (1.0 - 3.0 * mz) * (math.cos(inc) ** 2 - 1.0 / 3.0)
    P_glob_ana = Q_glob / I_glob
    Rx = np.array([[1.0, 0.0, 0.0],
                   [0.0, math.cos(inc), -math.sin(inc)],
                   [0.0, math.sin(inc), math.cos(inc)]])
    Qs, Us, Is, Pres = [], [], [], []
    for ph in np.linspace(0.0, 2.0 * math.pi, 72, endpoint=False):
        Rz = np.array([[math.cos(ph), -math.sin(ph), 0.0],
                       [math.sin(ph), math.cos(ph), 0.0],
                       [0.0, 0.0, 1.0]])
        M_sky = (Rx @ Rz) @ M_cyl @ (Rx @ Rz).T
        q = p0 * (M_sky[0, 0] - M_sky[1, 1])
        u = p0 * (2.0 * M_sky[0, 1])
        ii = 1.0 - p0 * (1.0 / 3.0 - M_sky[2, 2])
        Qs.append(q)
        Us.append(u)
        Is.append(ii)
        Pres.append(math.hypot(q, u) / ii)
    P_glob_num = math.hypot(float(np.mean(Qs)), float(np.mean(Us))) / float(np.mean(Is))
    assert abs(P_glob_ana - P_glob_num) < 1e-13
    assert abs(float(np.mean(Us))) < 1e-14
    return P_glob_ana, float(np.median(Pres)), mz


# 3(c) High-z galaxy diagnostics: 9io9 (z=2.553) and SPT0346-52 (z=5.565)
print("\n3(c) High-z Starburst Diagnostics (9io9 & SPT0346-52):")
Sh_max_9io9 = math.sqrt(3.2) / 3.0
Sh_max_spt = math.sqrt(2.3) / 3.0
for cl, cname in [("OU", "Continuous OU"), ("ren", "1-step renovation (Nazareth+25)")]:
    p15, _, _ = disk_pol_observables(Sh_max_9io9, 1.0, 50.0, 0.15, cl)
    p20, _, _ = disk_pol_observables(Sh_max_9io9, 1.0, 50.0, 0.20, cl)
    ez15 = optimize.brentq(lambda ez: disk_pol_observables(Sh_max_9io9, ez, 50.0, 0.15, cl)[0] - 0.006, 0.05, 1.0)
    ez20 = optimize.brentq(lambda ez: disk_pol_observables(Sh_max_9io9, ez, 50.0, 0.20, cl)[0] - 0.006, 0.05, 1.0)
    assert 0.006 / p15 > 4.7 and 0.006 / p20 > 3.5
    print(f"  9io9 [{cname:31s}] (Sh_max={Sh_max_9io9:.4f}, i=50°):")
    print(f"    3D-isotropic (eps_z=1): P_glob <= {100*p15:.3f}% (p0=0.15, {0.006/p15:.2f}x short) / "
          f"{100*p20:.3f}% (p0=0.20, {0.006/p20:.2f}x short) -> RULED OUT!")
    print(f"    Required flattening: eps_z <= {ez15:.4f} (b_z/b_r <= {math.sqrt(ez15):.4f}) [p0=0.15] / "
          f"eps_z <= {ez20:.4f} (b_z/b_r <= {math.sqrt(ez20):.4f}) [p0=0.20]")

for p0 in (0.15, 0.20):
    ez_0 = optimize.brentq(lambda ez: disk_pol_observables(0.0, ez, 50.0, p0, "OU")[0] - 0.006, 0.05, 1.0)
    P_glob_mid, P_res_mid, _ = disk_pol_observables(0.30, 0.68, 50.0, p0, "OU")
    # Holding observed h*Omega/sigma_v = sqrt(3.2)/3 fixed, Keplerian q=1.5 gives Sh_max = 1.5 * Sh_max_9io9 = 0.8944
    P_kep_ou, _, _ = disk_pol_observables(1.5 * Sh_max_9io9, 1.0, 50.0, p0, "OU")
    P_kep_ren, _, _ = disk_pol_observables(1.5 * Sh_max_9io9, 1.0, 50.0, p0, "ren")
    print(f"    OU fiducial (p0={p0:.2f}): eps_z(Sh=0)={ez_0:.4f}; at (Sh=0.30, eps_z=0.68): "
          f"P_glob={100*P_glob_mid:.2f}%, P_res={100*P_res_mid:.2f}%; "
          f"Keplerian q=1.5 iso P_glob={100*P_kep_ou:.3f}% (OU) / {100*P_kep_ren:.3f}% (ren)")
    assert 0.006 / P_kep_ou > 1.9 and 0.006 / P_kep_ren > 1.65

# SPT0346-52: pure 1D merger shock compression ratio Delta_c needed for P_dust = 0.9%
for p0 in (0.15, 0.20):
    def P_1d_shock(Dc: float) -> float:
        M = M_carlson(np.diag([Dc ** 2, 1.0, Dc ** 2]))
        return p0 * (M[0, 0] - M[1, 1]) / (1.0 - p0 * (1.0 / 3.0 - M[2, 2]))
    Dc_req = optimize.brentq(lambda d: P_1d_shock(d) - 0.009, 1.0, 5.0)
    print(f"  SPT0346-52 (D=2.3 -> Sh_max={Sh_max_spt:.4f}, P_obs=0.9%): "
          f"1D merger compression (p0={p0:.2f}) requires only Delta_c = {Dc_req:.4f} ({100*(Dc_req-1):.1f}% compression)")
    assert 1.10 < Dc_req < 1.20

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED CLEANLY in {elapsed:.2f} s.")
print("=" * 78)
