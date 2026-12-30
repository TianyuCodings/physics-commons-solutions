#!/usr/bin/env python3
"""
Verification script for PC-000774 (PC-774) — Revision Round 2:
Multiscale Regime-Dependent Onset Criteria for Fast Magnetic Reconnection.

Independently verifies all four theorems and every numerical claim in SOLUTION.md
and CHANGES.md:
  Part 1 (Theorem 1): Exact 4th-order two-fluid Chebyshev spectral PDE vs. scale-free
          Riccati master ODE across all 4 regimes (8 asymptotic prefactors to 5-6 digits),
          NEW profile-generalized (p=1, p=2) semi-collisional ideal-tearing scaling
          (a/L)_c^SC = C_SC(p) * (rho_tau/L)^(1/3) * S_L^(-(p+2)/(6(2p+1))), direct PDE
          invariance gamma_max * tau_L = const across 4 decades of S_L, algebraic &
          numerical verification of Del Sarto et al. (2016, arXiv:1511.00035, Sec. IV.2,
          Eqs. 18-19) collisionless law Eq. (1.12), and exact p-invariance of both static
          boundaries S_L = (L/rho_tau)^2 and S_L = (L/d_e)^2.
  Part 2 (Theorem 2): Closed-form Lambert-W_{-1} dynamical least-time disruption theory
          with outflow advection vs. direct characteristic PDE integration in Resistive MHD,
          Semi-Collisional KAW, and Collisionless KAW regimes, plus exact dynamical downward
          shift of the RMHD -> SC crossover S_cr below the static (L/rho_tau)^2 boundary.
  Part 3 (Theorem 3): Exact 1-line self-adjoint Sturm-Liouville 3D oblique guide-field
          gyrotropic-MHD outer theorem, exact small-k Delta', closed-form pitchfork
          bifurcation curve kappa_c(b_g), and full 5-variable Chebyshev spectral PDE
          verification of spontaneous 3D oblique symmetry breaking at both b_g=0 and b_g=1.
  Part 4 (Theorem 4):
          (4A-i) Frozen-Harris normal-field midplane term-balance diagnostic (NOT an onset
                 or stability-breakdown criterion): reproduces gamma(xi=0)=0.006005 vs
                 gamma(xi_bal)=0.006025 at Sa=1e4, Pr_m=0.01 and high-Sa invariance at
                 Sa=1e6, N=200; verifies corrected MHD scalings at true k_max
                 (xi_bal^inv ~ 1.11 A^(-3/8) S_a^(-3/4), xi_bal^visc ~ 1.01 A^(-3/8) Pr_m^(3/8) S_a^(-3/4))
                 and the exact KAW Fourier identity xi_bal^KAW = gamma^2 d_eff^2 / (k rho_tau^2)
                 (unit prefactor 1.0000) across SC and CL regimes;
          (4A-ii) Genuine dynamical growth-rate suppression in the self-consistently broadening
                 normal-field sheet w(t) = sqrt(A) xi V_A t (generalizing Kowal & Falceta-Goncalves 2026
                 to anisotropy A and viscosity Pr_m: >19x drop in gamma_max(w) by w/a=2,
                 N_max(2) ~ A^(-1/4) scaling to <0.2%, and viscous suppression of N_max);
          (4B-i) Exact isotropic (Theta_i = 1) collisionless magnetotail variational stability:
                 curved-field bounce-averaged cutoff mu_c = 2.1979 vs WKB 1.8006 (+22.1%),
                 and 1D Sturm-Liouville FEM vs closed-form Rayleigh-Ritz B_z-hump threshold h_crit;
          (4B-ii) First-principles kinetic ion-anisotropy analysis (replacing withdrawn local Eq. 4.9):
                 (a) exact unmagnetized straight-orbit static response (Theta_i - 1) kx^2/(kx^2 + Theta_i kz^2),
                     small-kx linear vanishing G_sym(kx) ~ kx/sqrt(Theta_i), recomputed nonlocal nu_eff(kx),
                     uniform-Bz mu_c(Bz0/B0), and B_z(x)-hump h_crit (spectral + quadratic RR bound) plus
                     stretched-tail suppression as Bz0/B0 -> 0;
                 (b) exact 1D (Bz = 0) bounded-orbit (meandering + magnetized) bi-Maxwellian Harris-sheet
                     kinetic energy principle with exact quasineutrality phi_1 and n != 0 orbit harmonics,
                     recomputed nu_eff^orb(Theta_i, Lz/di0, tau), and exact scale-free meandering-layer
                     stabilization constant C_stab = sqrt(2)*Lambda_stab = 1.080 matching Quest+ (2010).
  Part 5: Quantitative regime classification of published benchmark plasma systems
          (MRX / Shi+ 2026, FLARE, Tokamak Sawtooth, Solar Corona, Earth Magnetotail).

Requirements: Python 3 stdlib, numpy, scipy only. No network access.
"""

import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import time
import numpy as np
from scipy.linalg import eig, eigh
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq, minimize_scalar
from scipy.special import gamma as gamma_fn, lambertw, wofz

t_start = time.time()


# ==============================================================================
# SHARED SPECTRAL UTILITIES
# ==============================================================================
def cheb_diff(N):
    """Chebyshev-Lobatto nodes x_j = cos(pi j / N) and differentiation matrix D."""
    x = np.cos(np.pi * np.arange(N + 1) / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[N] = 2.0
    c *= (-1.0) ** np.arange(N + 1)
    X = np.tile(x, (N + 1, 1)).T
    dX = X - X.T
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
    D -= np.diag(np.sum(D, axis=1))
    return x, D


def build_half_sinh_ops(N, Lc, Ymax):
    """Half-domain [0, Ymax] sinh-clustered Chebyshev operators."""
    alpha = np.arcsinh(Ymax / Lc)
    x, Dx = cheb_diff(N)
    s = 0.5 * (1.0 - x)
    Ds = -2.0 * Dx
    Dss = Ds @ Ds
    y = Lc * np.sinh(alpha * s)
    dy_ds = Lc * alpha * np.cosh(alpha * s)
    d2y_ds2 = Lc * (alpha ** 2) * np.sinh(alpha * s)
    ds_dy = 1.0 / dy_ds
    d2s_dy2 = -d2y_ds2 / (dy_ds ** 3)
    Dy = np.diag(ds_dy) @ Ds
    Dyy = np.diag(ds_dy ** 2) @ Dss + np.diag(d2s_dy2) @ Ds
    return y, Dy, Dyy


def build_full_sinh_ops(N, Lc, Zmax, center=0.0):
    """Full-domain [center - Zmax, center + Zmax] interior sinh-clustered operators."""
    alpha = np.arcsinh(Zmax / Lc)
    x, Dx = cheb_diff(N)
    Dxx = Dx @ Dx
    u = Lc * np.sinh(alpha * x)
    du_dx = Lc * alpha * np.cosh(alpha * x)
    d2u_dx2 = Lc * (alpha ** 2) * np.sinh(alpha * x)
    dx_du = 1.0 / du_dx
    d2x_du2 = -d2u_dx2 / (du_dx ** 3)
    ii = slice(1, N)
    z = center + u[ii]
    Dz = np.diag(dx_du[ii]) @ Dx[ii, ii]
    Dzz = np.diag(dx_du[ii] ** 2) @ Dxx[ii, ii] + np.diag(d2x_du2[ii]) @ Dx[ii, ii]
    return z, Dz, Dzz


# ==============================================================================
# PART 1: THEOREM 1 — UNIFIED TWO-FLUID TEARING & SEMI-COLLISIONAL IDEAL TEARING
# ==============================================================================
print("=" * 78)
print("PART 1: THEOREM 1 — UNIFIED TWO-FLUID MASTER RICCATI ODE, FULL SPECTRAL PDE,")
print("        NEW SEMI-COLLISIONAL IDEAL TEARING & DEL SARTO+ (2016) EQUIVALENCE")
print("=" * 78)

# Verify spectral derivative accuracy
y_chk, Dy_chk, Dyy_chk = build_half_sinh_ops(60, 0.05, 15.0)
f_chk = np.exp(-y_chk)
err_d1 = np.max(np.abs(Dy_chk @ f_chk + f_chk))
err_d2 = np.max(np.abs(Dyy_chk @ f_chk - f_chk))
assert err_d1 < 1e-10 and err_d2 < 1e-7, f"Derivative check failed: {err_d1}, {err_d2}"
print(f"[Check 1.0] Spectral derivative accuracy: err(d/dy)={err_d1:.2e}, err(d2/dy2)={err_d2:.2e}")


def solve_twofluid_pde(k, Sa, rhot=0.0, de=0.0, N=85, Lc=0.02, Ymax=None):
    """Exact 4th-order linearized two-fluid tearing PDE via half-domain Chebyshev collocation."""
    if Ymax is None:
        Ymax = min(max(12.0, 12.0 / max(k, 1e-4)), 800.0)
    y, Dy, Dyy = build_half_sinh_ops(N, Lc, Ymax)
    M = N + 1
    I = np.eye(M)
    Lap = Dyy - (k ** 2) * I
    F = np.tanh(y)
    Fpp = -2.0 * (1.0 - F ** 2) * F
    Z = np.zeros((M, M))

    A = np.block([
        [Z, -k * (np.diag(F) @ Lap) + k * np.diag(Fpp)],
        [k * (np.diag(F) @ (I - (rhot ** 2) * Lap)), (1.0 / Sa) * Lap if np.isfinite(Sa) else Z],
    ])
    B = np.block([
        [Lap, Z],
        [Z, I - (de ** 2) * Lap],
    ])
    # Exact parity & Robin far-field BCs
    A[0, :] = 0.0; B[0, :] = 0.0; A[0, 0] = 1.0
    A[N, :] = 0.0; B[N, :] = 0.0; A[N, N] = 1.0
    A[M, :] = 0.0; B[M, :] = 0.0; A[M, M:] = Dy[0, :]
    A[M + N, :] = 0.0; B[M + N, :] = 0.0; A[M + N, M:] = Dy[N, :]; A[M + N, M + N] += k

    vals = eig(A, B, right=False)
    mask = (
        np.isfinite(vals)
        & (np.abs(vals.imag) < 1e-5 * (1.0 + np.abs(vals.real)))
        & (vals.real > 1e-13)
        & (vals.real < 10.0)
    )
    return float(np.max(vals[mask].real)) if np.any(mask) else 0.0


def solve_master_riccati(k, Sa, rhot, de, Delta_p=None):
    """
    Exact scale-free 1-line Fourier-space Riccati master ODE:
      dY/dq = -d_eff^2 + (g/k)^2 * (1 + q Y)^2 / (1 + rhot^2 q^2),  Y(0) = pi / Delta',
    with d_eff^2(g) = de^2 + 1 / (g * Sa).
    """
    if Delta_p is None:
        Delta_p = 2.0 * (1.0 / k - k)
    if Delta_p <= 0.0:
        return 0.0

    def residual(logg):
        g = np.exp(logg)
        d_eff2 = de ** 2 + (1.0 / (g * Sa) if np.isfinite(Sa) else 0.0)
        d_eff = np.sqrt(d_eff2)
        mu = g / k
        mu2 = mu ** 2
        if rhot > 0.0:
            q_decay = max(k * rhot / (g * d_eff), np.sqrt(k / (g * d_eff)), 1.0 / rhot, 1.0 / max(d_eff, 1e-18))
            q_max = 25.0 * q_decay
        else:
            q_decay = max(np.sqrt(k / (g * d_eff)), 1.0 / max(d_eff, 1e-18))
            q_max = 16.0 * q_decay
        Y_init = ((d_eff / mu) * np.sqrt(1.0 + (rhot * q_max) ** 2) - 1.0) / q_max
        q_min = min(1e-5, 1e-4 / max(q_decay, 1.0), 1e-4 * mu / max(d_eff, 1e-18))

        def rhs(u, y_arr):
            q = np.exp(u)
            Y = y_arr[0]
            return [q * (-d_eff2 + mu2 * (1.0 + q * Y) ** 2 / (1.0 + (rhot * q) ** 2))]

        sol = solve_ivp(rhs, [np.log(q_max), np.log(q_min)], [Y_init], method="BDF", rtol=1e-7, atol=1e-10)
        return sol.y[0, -1] - (np.pi / Delta_p)

    g_est = []
    if np.isfinite(Sa):
        g_est.append(min(0.55 * (Delta_p ** 0.8) * (k ** 0.4) * Sa ** (-0.6), (k ** 2 / Sa) ** (1.0 / 3.0)))
        if rhot > 0.0:
            g_est.append(min(((k * Delta_p * rhot / np.pi) ** 2 / Sa) ** (1.0 / 3.0), 0.85 * k ** (6.0 / 7.0) * rhot ** (4.0 / 7.0) * Sa ** (-1.0 / 7.0)))
    if de > 0.0:
        g_est.append(min(k * de, 0.22 * k * (Delta_p ** 2) * (de ** 3)))
        if rhot > 0.0:
            g_est.append(min(k * Delta_p * de * rhot / np.pi, 0.86 * k * de ** (1.0 / 3.0) * rhot ** (2.0 / 3.0)))
    g0 = max(g_est) if g_est else 1e-4
    lo, hi = np.log(max(g0 * 0.2, 1e-30)), np.log(min(g0 * 5.0, 10.0))
    flo, fhi = residual(lo), residual(hi)
    for _ in range(12):
        if flo * fhi <= 0.0:
            break
        lo -= 1.5; hi += 1.5
        flo, fhi = residual(lo), residual(hi)
    return float(np.exp(brentq(residual, lo, hi, xtol=1e-7)))


# 1.1 Exact 8 asymptotic prefactors from Riccati ODE
C_FKR = (gamma_fn(0.25) / (2.0 * np.pi * gamma_fn(0.75))) ** 0.8
C_INERT_S = (gamma_fn(0.25) / (2.0 * np.pi * gamma_fn(0.75))) ** 2
C_SC_S = (1.0 / np.pi) ** (2.0 / 3.0)
C_SC_L = (2.0 / np.pi) ** (2.0 / 7.0)
C_CL_S = 1.0 / np.pi
C_CL_L = (2.0 / np.pi) ** (1.0 / 3.0)
C_SC_PEAK = (2.0 / np.pi) ** (2.0 / 3.0)
C_CL_PEAK = 2.0 / np.pi

branch_checks = [
    ("Resistive small-D'",  solve_master_riccati(0.2, 1e12, 0.0, 0.0, 1.0) / (0.2**0.4 * 1e12**(-0.6)), C_FKR, 1e-4),
    ("Resistive large-D'",  solve_master_riccati(1e-4, 1e10, 0.0, 0.0, 1e10) / (1e-4**(2/3) * 1e10**(-1/3)), 1.0, 1e-4),
    ("Inertial  small-D'",  solve_master_riccati(0.2, np.inf, 0.0, 1e-4, 1.0) / (0.2 * 1e-12), C_INERT_S, 1e-4),
    ("Inertial  large-D'",  solve_master_riccati(1e-4, np.inf, 0.0, 1e-3, 1e10) / (1e-4 * 1e-3), 1.0, 1e-4),
    ("Semi-coll small-D'",  solve_master_riccati(0.2, 1e14, 0.1, 0.0, 1.0) / ((0.2*0.1)**(2/3) * 1e14**(-1/3)), C_SC_S, 1e-4),
    ("Semi-coll large-D'",  solve_master_riccati(1e-8, 1e18, 0.1, 0.0, 1e12) / (1e-8**(6/7) * 0.1**(4/7) * 1e18**(-1/7)), C_SC_L, 0.035),
    ("Coll-less small-D'",  solve_master_riccati(0.2, np.inf, 0.1, 1e-5, 1.0) / (0.2 * 0.1 * 1e-5), C_CL_S, 1e-4),
    ("Coll-less large-D'",  solve_master_riccati(1e-7, np.inf, 0.1, 1e-7, 1e12) / (1e-7 * 1e-7**(1/3) * 0.1**(2/3)), C_CL_L, 2e-3),
]
print("\n[Check 1.1] All 8 asymptotic branch prefactors (Master Riccati ODE vs. exact analytic):")
for name, num, exact, tol in branch_checks:
    rel = abs(num - exact) / exact
    assert rel < tol, f"Branch {name} failed: {num} vs {exact} (rel={rel})"
    print(f"  {name:20s}: num={num:.6f}, exact={exact:.6f}, rel_err={rel:.4%}")

# 1.2 Full Chebyshev spectral PDE vs. Riccati ODE across all 4 regimes + hybrid
print("\n[Check 1.2] Full 4th-order Chebyshev spectral PDE vs. Master Riccati ODE:")
pde_cases = [
    ("Resistive MHD (peak)",    0.043,  1e6,    0.0, 0.0,  0.04,  85),
    ("Semi-collisional (peak)", 0.050,  1e8,    0.1, 0.0,  0.005, 85),
    ("Hybrid SC + de",          0.050,  1e8,    0.1, 1e-3, 0.002, 90),
    ("Collisionless KAW",       0.150,  np.inf, 0.1, 1e-3, 2e-4,  105),
    ("Purely Inertial RMHD",    0.005,  np.inf, 0.0, 5e-3, 0.004, 85),
]
for name, k, Sa, rhot, de, Lc, N in pde_cases:
    g_ode = solve_master_riccati(k, Sa, rhot, de)
    g_pde = solve_twofluid_pde(k, Sa, rhot=rhot, de=de, N=N, Lc=Lc)
    rel = abs(g_ode - g_pde) / g_pde
    assert rel < 5e-3, f"PDE vs ODE mismatch in {name}: {g_ode} vs {g_pde}"
    print(f"  {name:26s}: g_ODE={g_ode:.6e}, g_PDE={g_pde:.6e}, rel_diff={rel:.3%}")

# 1.3 Direct PDE verification of NEW Semi-Collisional Ideal Tearing scaling (Eq. 1.11)
print("\n[Check 1.3] Direct Full-PDE Proof of NEW Semi-Collisional Ideal Tearing (Eq. 1.11):")
print("  Harris (p=1): a/L = (rho_tau/L)^(1/3) * S_L^(-1/6), fixed rho_tau/L = 1e-4:")
rhot_L = 1e-4
g_sc_ideals = []
for S_L in [1e9, 1e10, 1e11, 1e12, 1e13]:
    a_L = (rhot_L ** (1.0 / 3.0)) * (S_L ** (-1.0 / 6.0))
    S_a = S_L * a_L
    rhot_a = rhot_L / a_L
    res = minimize_scalar(lambda lk: -solve_master_riccati(np.exp(lk), S_a, rhot_a, 0.0),
                          bounds=(np.log(5e-3), np.log(0.4)), method="bounded", options={"xatol": 1e-2})
    kmax_a = np.exp(res.x)
    gL_ode = (-res.fun) / a_L
    Lc = max(2e-4, 1.8 * (S_a ** (-1.0 / 3.0)) * (rhot_a ** (1.0 / 9.0)))
    gL_pde = solve_twofluid_pde(kmax_a, S_a, rhot=rhot_a, de=0.0, N=85, Lc=Lc) / a_L
    g_sc_ideals.append(gL_pde)
    assert abs(gL_pde - C_SC_PEAK) / C_SC_PEAK < 0.03
    print(f"    S_L={S_L:.0e}: a/L={a_L:.4e}, kmax*a={kmax_a:.4f}, gmax*tau_L(ODE)={gL_ode:.5f}, gmax*tau_L(PDE)={gL_pde:.5f} [exact (2/pi)^(2/3)={C_SC_PEAK:.5f}]")

print("  Sinusoidal/double-sheet (p=2, Delta'*a = 2/(k*a)^2): a/L = (rho_tau/L)^(1/3) * S_L^(-2/15):")
g_p2_vals = []
for S_L in [1e12, 1e14, 1e16]:
    a_L = (rhot_L ** (1.0 / 3.0)) * (S_L ** (-2.0 / 15.0))
    S_a = S_L * a_L
    rhot_a = rhot_L / a_L
    res = minimize_scalar(lambda lk: -solve_master_riccati(np.exp(lk), S_a, rhot_a, 0.0, Delta_p=2.0 / np.exp(lk) ** 2),
                          bounds=(np.log(1e-3), np.log(0.2)), method="bounded", options={"xatol": 1e-2})
    kmax_a = np.exp(res.x)
    gL_p2 = (-res.fun) / a_L
    g_p2_vals.append(gL_p2)
    print(f"    S_L={S_L:.0e}: a/L={a_L:.4e}, kmax*a={kmax_a:.4e}, gmax*tau_L(ODE)={gL_p2:.5f}")
assert np.std(g_p2_vals) / np.mean(g_p2_vals) < 0.04

# 1.4 Explicit verification of Del Sarto et al. (2016, Sec. IV.2, Eqs. 18-19) identity with Eq. (1.12)
#     and exact p-invariance of static boundaries S_L = (L/rho_tau)^2 and S_L = (L/d_e)^2
print("\n[Check 1.4] Del Sarto et al. (2016, Eqs. 18-19) Identity with Eq. (1.12) & p-Invariant Crossovers:")
de_L_chk, rhot_L_chk = 1e-6, 1e-4
eps_d_star = de_L_chk ** 2
for p in [0.5, 1.0, 1.5, 2.0, 3.0]:
    a_del_sarto = (eps_d_star ** ((2.0 + p) / (6.0 + 12.0 * p))) * (rhot_L_chk ** (1.0 / 3.0))
    a_eq112 = (rhot_L_chk ** (1.0 / 3.0)) * (de_L_chk ** ((p + 2.0) / (3.0 * (2.0 * p + 1.0))))
    assert abs(a_del_sarto - a_eq112) / a_eq112 < 1e-15
    S_rmhd_sc = (1.0 / rhot_L_chk) ** 2
    a_rmhd_at_b = S_rmhd_sc ** (-(p + 1.0) / (2.0 * (2.0 * p + 1.0)))
    a_sc_at_b = (rhot_L_chk ** (1.0 / 3.0)) * (S_rmhd_sc ** (-(p + 2.0) / (6.0 * (2.0 * p + 1.0))))
    assert abs(a_rmhd_at_b - a_sc_at_b) / a_sc_at_b < 1e-14
    S_sc_cl = (1.0 / de_L_chk) ** 2
    a_sc_at_b2 = (rhot_L_chk ** (1.0 / 3.0)) * (S_sc_cl ** (-(p + 2.0) / (6.0 * (2.0 * p + 1.0))))
    assert abs(a_sc_at_b2 - a_del_sarto) / a_del_sarto < 1e-14
print("  Verified algebraically to machine precision (<1e-14) for p in {0.5, 1, 1.5, 2, 3}:")
print("    (eps_d*)^((2+p)/(6+12p))*(rho_tau*)^(1/3) === (rho_tau/L)^(1/3)*(d_e/L)^((p+2)/(3(2p+1))) [Del Sarto+ 2016 Eq. 19]")
print("    RMHD <-> SC boundary S_L = (L/rho_tau)^2 and SC <-> CL boundary S_L = (L/d_e)^2 strictly p-independent.")
g_cl_p1 = []
for de_L in [1e-7, 1e-8, 1e-9]:
    a_L = (rhot_L_chk ** (1.0 / 3.0)) * (de_L ** (1.0 / 3.0))
    res = minimize_scalar(lambda lk: -solve_master_riccati(np.exp(lk), np.inf, rhot_L_chk / a_L, de_L / a_L),
                          bounds=(np.log(1e-4), np.log(0.2)), method="bounded", options={"xatol": 1e-2})
    gL_cl = (-res.fun) / a_L
    g_cl_p1.append(gL_cl)
    assert abs(gL_cl - C_CL_PEAK) / C_CL_PEAK < 0.02
print(f"  Del Sarto+ (2016) p=1 Harris exact prefactor check (de/L=1e-7..1e-9): gmax*tau_L={[round(float(v), 5) for v in g_cl_p1]} [exact 2/pi={C_CL_PEAK:.5f}]")


# ==============================================================================
# PART 2: THEOREM 2 — DYNAMICAL LEAST-TIME DISRUPTION WITH OUTFLOW ADVECTION
# ==============================================================================
print("\n" + "=" * 78)
print("PART 2: THEOREM 2 — DYNAMICAL LEAST-TIME DISRUPTION (LAMBERT W_{-1} THEORY")
print("        VS. DIRECT CHARACTERISTIC PDE INTEGRATION & S_cr DOWNWARD SHIFT)")
print("=" * 78)


def gamma_unified_smooth(k, Sa, rhot, de):
    if k <= 1e-14 or k >= 0.9999:
        return 0.0
    Dp = 2.0 * (1.0 / k - k)
    g_rmhd = (
        ((C_FKR * (Dp ** 0.8) * (k ** 0.4) * (Sa ** (-0.6))) ** (-2.5)
         + ((k ** (2.0 / 3.0)) * (Sa ** (-1.0 / 3.0))) ** (-2.5)) ** (-0.4)
        if np.isfinite(Sa) else 0.0
    )
    g_inert = (
        ((C_INERT_S * k * (Dp ** 2) * (de ** 3)) ** (-2.0) + (k * de) ** (-2.0)) ** (-0.5)
        if de > 0.0 else 0.0
    )
    g_sc = (
        ((C_SC_S * ((k * Dp * rhot) ** (2.0 / 3.0)) * (Sa ** (-1.0 / 3.0))) ** (-3.0)
         + (C_SC_L * (k ** (6.0 / 7.0)) * (rhot ** (4.0 / 7.0)) * (Sa ** (-1.0 / 7.0))) ** (-3.0)) ** (-1.0 / 3.0)
        if (np.isfinite(Sa) and rhot > 0.0) else 0.0
    )
    g_cl = (
        ((C_CL_S * k * Dp * de * rhot) ** (-3.0)
         + (C_CL_L * k * (de ** (1.0 / 3.0)) * (rhot ** (2.0 / 3.0))) ** (-3.0)) ** (-1.0 / 3.0)
        if (de > 0.0 and rhot > 0.0) else 0.0
    )
    g_mhd_tot = np.hypot(g_rmhd, g_inert)
    if g_sc > 0.0 and g_cl > 0.0:
        g_kaw = max(g_cl, g_sc)
        for _ in range(5):
            g_kaw -= (g_kaw ** 3 - (g_cl ** 2) * g_kaw - g_sc ** 3) / (3.0 * g_kaw ** 2 - g_cl ** 2)
    else:
        g_kaw = max(g_sc, g_cl)
    return float(np.hypot(g_mhd_tot, g_kaw))


def integrate_advection_pde(S_L, rhot_L, de_L, tau_hat, eps, n_k=24):
    def ghat(k_hat, a_hat):
        ka = k_hat * a_hat
        if ka >= 0.999 or ka <= 1e-13:
            return 0.0
        Sa = S_L * a_hat if np.isfinite(S_L) else np.inf
        return gamma_unified_smooth(ka, Sa, rhot_L / a_hat, de_L / a_hat) / a_hat

    def max_excess(log_ad):
        a_d = np.exp(log_ad)
        k_grid = np.geomspace(5e-4 / a_d, 0.7 / a_d, n_k)
        best = -1e9; best_k = k_grid[0]; best_g = 0.0
        ds = min(0.03 * tau_hat, 0.05)
        for k_d in k_grid:
            g_d = ghat(k_d, a_d)
            if g_d <= 0.5:
                continue
            s = 0.0; integral = 0.0; g_prev = g_d - 0.5
            for _ in range(1200):
                s_next = s + ds
                a_s = a_d * np.exp(s_next / tau_hat)
                k_s = k_d * np.exp(s_next)
                g_next = -0.5 if (k_s * a_s >= 0.999 or a_s >= 1.0) else (ghat(k_s, a_s) - 0.5)
                if g_next <= 0.0:
                    integral += 0.5 * g_prev * (g_prev / (g_prev - g_next)) * ds
                    break
                integral += 0.5 * (g_prev + g_next) * ds
                s = s_next; g_prev = g_next
            d_eff_hat = np.sqrt(de_L ** 2 + (1.0 / (g_d * S_L) if np.isfinite(S_L) else 0.0))
            req = np.log(g_d * d_eff_hat / (4.0 * eps))
            exc = integral - req
            if exc > best:
                best = exc; best_k = k_d; best_g = g_d
        return best, best_k, best_g

    a_c_est = max(
        (S_L ** (-1.0 / 3.0) if np.isfinite(S_L) else 0.0),
        ((rhot_L ** (1.0 / 3.0) * S_L ** (-1.0 / 6.0)) if (np.isfinite(S_L) and rhot_L > 0.0) else 0.0),
        ((de_L * rhot_L) ** (1.0 / 3.0) if (de_L > 0.0 and rhot_L > 0.0) else 0.0),
    )
    hi = np.log(min(0.95, 3.0 * a_c_est))
    lo = np.log(max(1e-9, 0.01 * a_c_est))
    while max_excess(lo)[0] < 0.0: lo -= 1.0
    while max_excess(hi)[0] > 0.0 and hi < np.log(0.98): hi = min(np.log(0.99), hi + 0.5)
    root = brentq(lambda x: max_excess(x)[0], lo, hi, xtol=1e-4)
    a_d = np.exp(root)
    _, k_d, g_d = max_excess(root)
    return a_d, k_d, g_d


def analytic_lambert(regime, S_L, rhot_L, de_L, tau_hat, eps):
    if regime == "RMHD":
        m = 1.5; C_g = 0.6235; P = S_L ** (-0.5); r = 0.5; D0 = S_L ** (-0.5)
    elif regime == "SC":
        m = 2.0; C_g = C_SC_PEAK; P = (S_L ** (-1.0 / 3.0)) * (rhot_L ** (2.0 / 3.0)); r = 0.5; D0 = S_L ** (-0.5)
    elif regime == "CL":
        m = 3.0; C_g = C_CL_PEAK; P = de_L * rhot_L; r = 1.0; D0 = de_L
    else:
        raise ValueError(regime)
    beta = tau_hat / (2.0 * m) + r
    Lam0 = (tau_hat / (2.0 * m)) * (1.0 + np.log(2.0)) + np.log(D0 / (4.0 * eps))
    arg = -(tau_hat / (m * beta)) * np.exp(-Lam0 / beta)
    X = 0.5 + 1e-6 if arg < -np.exp(-1.0) else float(np.real(-(m * beta / tau_hat) * lambertw(arg, k=-1)))
    a_d = (C_g * P / X) ** (1.0 / m)
    return a_d, X


print("[Check 2.1] Closed-form Lambert-W_{-1} theory vs. direct advection-growth PDE:")
dyn_tests = [
    ("RMHD (S=1e10, tau=1.0)",        "RMHD", 1e10,   0.0,  0.0,  1.0, 1e-9),
    ("RMHD (S=1e12, tau=0.3)",        "RMHD", 1e12,   0.0,  0.0,  0.3, 1e-9),
    ("SC   (S=1e10, r=1e-4, tau=1.0)","SC",   1e10,   1e-4, 0.0,  1.0, 1e-9),
    ("SC   (S=1e12, r=1e-4, tau=1.0)","SC",   1e12,   1e-4, 0.0,  1.0, 1e-9),
    ("SC   (S=1e10, r=1e-4, tau=0.3)","SC",   1e10,   1e-4, 0.0,  0.3, 1e-9),
    ("SC   (S=1e10, r=1e-4, tau=3.0)","SC",   1e10,   1e-4, 0.0,  3.0, 1e-9),
    ("CL   (de=1e-6, r=1e-4, tau=1.0)","CL",  np.inf, 1e-4, 1e-6, 1.0, 1e-10),
    ("CL   (de=1e-6, r=1e-4, tau=0.3)","CL",  np.inf, 1e-4, 1e-6, 0.3, 1e-10),
]
for lbl, reg, S_L, r_L, de_L, tau, eps in dyn_tests:
    a_th, X_th = analytic_lambert(reg, S_L, r_L, de_L, tau, eps)
    a_num, _, g_num = integrate_advection_pde(S_L, r_L, de_L, tau, eps)
    ratio = a_num / a_th
    assert 0.90 < ratio < 1.06, f"Theorem 2 mismatch for {lbl}: ratio={ratio}"
    print(f"  {lbl:33s}: a_d th={a_th:.4e}, PDE={a_num:.4e} (ratio={ratio:.3f}) | g_d th={X_th:6.2f}, PDE={g_num:6.2f}")

print("\n[Check 2.2] Dynamical downward shift of RMHD -> SC crossover S_cr below (L/rho_tau)^2 = 1e8 (eps=1e-10):")
for tau in [0.1, 0.3, 1.0, 3.0, 10.0]:
    S_cr = np.exp(brentq(
        lambda lS: np.log(analytic_lambert("SC", np.exp(lS), 1e-4, 0.0, tau, 1e-10)[0]
                          / analytic_lambert("RMHD", np.exp(lS), 0.0, 0.0, tau, 1e-10)[0]),
        np.log(1e4), np.log(1e10),
    ))
    a_mhd_st, _, _ = integrate_advection_pde(1e8, 0.0, 0.0, tau, 1e-10)
    a_tot_st, _, _ = integrate_advection_pde(1e8, 1e-4, 0.0, tau, 1e-10)
    _, g_cr = analytic_lambert("RMHD", S_cr, 0.0, 0.0, tau, 1e-10)
    assert S_cr < 0.25e8 and a_tot_st / a_mhd_st > 1.5
    print(f"  tau={tau:4.1f}: S_cr={S_cr:.3e} ({S_cr/1e8:.4f}x static), g_d(S_cr)={g_cr:6.1f} | at S=1e8: a_d(SC)/a_d(MHD)={a_tot_st/a_mhd_st:.3f}")


# ==============================================================================
# PART 3: THEOREM 3 — 3D OBLIQUE GUIDE-FIELD GYROTROPIC-MHD TEARING &
#         SPONTANEOUS OBLIQUE SYMMETRY BREAKING
# ==============================================================================
print("\n" + "=" * 78)
print("PART 3: THEOREM 3 — 3D OBLIQUE GUIDE-FIELD GYROTROPIC-MHD TEARING,")
print("        EXACT STURM-LIOUVILLE OUTER THEOREM & OBLIQUE SYMMETRY BREAKING")
print("=" * 78)


def profile_FG(z, bg, theta):
    cphi = 1.0 / np.sqrt(1.0 + bg ** 2)
    sphi = bg * cphi
    ct, st = np.cos(theta), np.sin(theta)
    th = np.tanh(z)
    sech = 1.0 / np.cosh(np.clip(z, -300.0, 300.0))
    sech2 = sech ** 2
    Bx = cphi * th; Bxp = cphi * sech2; Bxpp = -2.0 * cphi * sech2 * th
    if bg == 0.0:
        By = sech; Byp = -sech * th; Bypp = sech * (2.0 * th ** 2 - 1.0)
    else:
        By = np.sqrt(sphi ** 2 + (cphi ** 2) * sech2)
        Byp = -(cphi ** 2) * sech2 * th / By
        Bypp = (-(cphi ** 2) * sech2 * (sech2 - 2.0 * th ** 2) - Byp ** 2) / By
    return ct * Bx + st * By, -st * Bx + ct * By, ct * Bxp + st * Byp, -st * Bxp + ct * Byp, ct * Bxpp + st * Bypp


def gyro_far_field(k, bg, theta, beta0, dbeta0, gpar=3.0, gperp=2.0):
    phi_s = np.arctan(bg)
    bbar = 0.5 * ((gpar + gperp - 2.0) * beta0 + (gpar - 1.0) * dbeta0)
    A = 1.0 - 0.5 * dbeta0
    R0 = A + bbar + dbeta0
    Rp = A + (bbar + dbeta0) * np.sin(phi_s - theta) ** 2
    Rm = A + (bbar + dbeta0) * np.sin(phi_s + theta) ** 2
    return k * np.sqrt(Rp / R0), k * np.sqrt(Rm / R0), A, R0, Rp, Rm, bbar


def outer_Delta_p_sturm_liouville(k, bg, theta, beta0, dbeta0, gpar=3.0, gperp=2.0):
    """Exact 1-line self-adjoint Sturm-Liouville outer ODE: d/dz[(R0/R)(F Bz' - F' Bz)] - k^2 F Bz = 0."""
    zs = np.arctanh(-np.sin(theta) * np.sqrt(1.0 + bg ** 2))
    lp, lm, A_fac, R0, _, _, bbar = gyro_far_field(k, bg, theta, beta0, dbeta0, gpar, gperp)
    db = dbeta0

    def shoot(side):
        lam = lp if side > 0 else lm
        Zfar = min(max(18.0, 14.0 / max(lam, 1e-4)), 400.0)
        z_start, z_end = zs + side * Zfar, zs + side * 1e-6
        F0, G0, Fp0, _, _ = profile_FG(z_start, bg, theta)
        R_s = A_fac + (bbar + db) * G0 ** 2
        W0 = (R0 / R_s) * (F0 * (-side * lam) - Fp0)

        def rhs(z, y):
            F, G, Fp, _, _ = profile_FG(z, bg, theta)
            R = A_fac + (bbar + db) * G ** 2
            return [(Fp * y[0] + (R / R0) * y[1]) / F, (k ** 2) * F * y[0]]

        sol = solve_ivp(rhs, [z_start, z_end], [1.0, W0], method="DOP853", rtol=1e-10, atol=1e-12)
        Bz_e, W_e = sol.y[:, -1]
        F_e, G_e, Fp_e, _, _ = profile_FG(z_end, bg, theta)
        R_e = A_fac + (bbar + db) * G_e ** 2
        return ((Fp_e * Bz_e + (R_e / R0) * W_e) / F_e) / Bz_e

    return float(shoot(+1) - shoot(-1))


print("[Check 3.1] Exact 1-line Sturm-Liouville Outer Theorem vs. Small-k Analytic Delta' & Marginal alpha_c:")
outer_cases = [
    ("Isotropic (bg=0, th=0)",       0.0,  0.0, 0.0,  0.0),
    ("Kowal+26 (bg=0, b0=1, db=0.8)",0.0,  0.0, 1.0,  0.8),
    ("Guide    (bg=1, th=0, b0=2)",  1.0,  0.0, 2.0,  0.0),
    ("Oblique  (bg=1, th=20, b0=2)", 1.0, 20.0, 2.0,  0.0),
    ("Oblique  (bg=1, th=20, db=1.2)",1.0,20.0, 1.0,  1.2),
]
for lbl, bg, th_d, b0, db in outer_cases:
    th = np.radians(th_d)
    zs = np.arctanh(-np.sin(th) * np.sqrt(1.0 + bg ** 2))
    _, _, Fp_s, _, _ = profile_FG(zs, bg, th)
    phi_s = np.arctan(bg)
    Fp_inf, Fm_inf = np.cos(th - phi_s), -np.cos(th + phi_s)
    _, _, _, R0, Rp, Rm, _ = gyro_far_field(0.01, bg, th, b0, db)
    Dp_num = outer_Delta_p_sturm_liouville(0.01, bg, th, b0, db)
    Dp_ana = (Fp_s ** 2 / 0.01) * (np.sqrt(Rp / R0) / Fp_inf ** 2 + np.sqrt(Rm / R0) / Fm_inf ** 2)
    ac = brentq(lambda kk: outer_Delta_p_sturm_liouville(kk, bg, th, b0, db), 0.05, 5.0)
    assert abs(Dp_num - Dp_ana) / Dp_ana < 0.025
    print(f"  {lbl:31s}: D'(0.01) SL={Dp_num:7.3f}, ana={Dp_ana:7.3f} (ratio={Dp_num/Dp_ana:.4f}) | alpha_c={ac:.4f}")


# 3.2 Closed-form pitchfork bifurcation curve kappa_c(b_g)
print("\n[Check 3.2] Exact Closed-Form 3D Oblique Bifurcation Curve kappa_c(b_g):")
for bg in [0.0, 0.5, 1.0, 2.0, 5.0]:
    def C2(kap):
        c2 = 1.0 / (1.0 + bg ** 2); s2 = bg ** 2 * c2; w0 = 1.0 - kap * c2
        return 0.5 * (-1.0 + kap * ((c2 - s2) * w0 - 2.0 * kap * c2 * s2) / w0 ** 2
                      + (bg ** 2) * (4.0 * kap * c2 / w0 + (kap * c2 / w0) ** 2))
    kc_num = brentq(C2, 0.1, 0.999)
    kc_ana = (1.0 + bg ** 2) * (3.0 * (1.0 + bg ** 2) - np.sqrt(1.0 + 2.0 * bg ** 2 + 9.0 * bg ** 4)) / (4.0 * (1.0 + 2.0 * bg ** 2))
    assert abs(kc_num - kc_ana) < 1e-12
    print(f"  b_g={bg:4.1f}: kappa_c(formula)={kc_ana:.6f}, kappa_c(root)={kc_num:.6f} (diff={abs(kc_num-kc_ana):.1e})")


# 3.3 Full 5-variable Chebyshev spectral PDE proof of spontaneous 3D oblique symmetry breaking
def solve_gyro_5var_pde(k, S, bg, theta, beta0, dbeta0, gpar=3.0, gperp=2.0, N=74, Lc=0.04, Zmax_cap=4000.0):
    s_arg = -np.sin(theta) * np.sqrt(1.0 + bg ** 2)
    if abs(s_arg) >= 0.9995:
        return 0.0
    zs = np.arctanh(s_arg)
    lp, lm, A_fac, R0, _, _, bbar = gyro_far_field(k, bg, theta, beta0, dbeta0, gpar, gperp)
    lmin = min(lp, lm)
    Zmax = min(max(30.0, 12.0 / max(lmin, 5e-4)), Zmax_cap)
    z, Dz, Dzz = build_full_sinh_ops(N, Lc, Zmax, center=zs)
    M = N - 1; I = np.eye(M); Lap = Dzz - (k ** 2) * I; Z = np.zeros((M, M))
    F, G, Fp, Gp, Fpp = profile_FG(z, bg, theta)
    dF = np.diag(F); dGp = np.diag(Gp); dFpp = np.diag(Fpp)
    eta = 1.0 / S; db = dbeta0

    A13 = np.diag(-k * F * (1.0 - 0.5 * db * (1.0 - 2.0 * G ** 2)))
    A14 = np.diag(Gp * A_fac) - np.diag(db * (F ** 2) * G) @ Dz
    A15 = np.diag(k * F * G)
    A23 = db * (k ** 2) * (np.diag((F ** 2) * G) @ Dz + np.diag(F * (F * Gp + 2.0 * Fp * G)))
    A24 = A_fac * k * (dF @ Lap - dFpp) + db * k * (np.diag(F ** 3) @ Dzz + np.diag(3.0 * (F ** 2) * Fp) @ Dz)
    A25 = -(k ** 2) * (np.diag(2.0 * F * Fp) + np.diag(F ** 2) @ Dz)

    A = np.block([
        [Z, Z, A13, A14, A15],
        [Z, Z, A23, A24, A25],
        [k * dF, -dGp, eta * Lap, Z, Z],
        [Z, -k * dF, Z, eta * Lap, Z],
        [np.diag(-bbar * k * F * G), np.diag(bbar * (F ** 2)) @ Dz, Z, Z, Z],
    ])
    A[M:2 * M, 2 * M:] = np.linalg.solve(Lap, A[M:2 * M, 2 * M:])
    vals, vecs = np.linalg.eig(A)
    best_g = 0.0
    for i, v in enumerate(vals):
        if not np.isfinite(v) or v.real <= 1e-10 or v.real > 0.1:
            continue
        if abs(v.imag) > 1e-5 * v.real:
            continue
        bz = vecs[3 * M:4 * M, i].real
        vy = vecs[:M, i].real
        m_bz, m_vy = np.max(np.abs(bz)), np.max(np.abs(vy))
        if m_bz < 1e-20 or m_vy < 1e-20:
            continue
        osc_bz = np.mean(np.abs(np.diff(bz))) / m_bz
        osc_vy = np.mean(np.abs(np.diff(vy))) / m_vy
        edge = max(abs(bz[0]), abs(bz[-1])) / m_bz
        if osc_bz > 0.12 or osc_vy > 0.20 or edge > 0.12:
            continue
        if v.real > best_g:
            best_g = float(v.real)
    return best_g


def peak_gyro_pde(S, bg, theta, b0, db, gpar=3.0, gperp=2.0, N=64):
    Lc = max(0.018, 1.8 * S ** (-0.25))
    zs = np.arctanh(-np.sin(theta) * np.sqrt(1.0 + bg ** 2))
    _, _, Fp_s, _, _ = profile_FG(zs, bg, theta)
    phi_s = np.arctan(bg)
    Fp_inf, Fm_inf = np.cos(theta - phi_s), -np.cos(theta + phi_s)
    _, _, A_fac, R0, Rp, Rm, _ = gyro_far_field(0.01, bg, theta, b0, db, gpar, gperp)
    D0 = (Fp_s ** 2) * (np.sqrt(Rp / R0) / Fp_inf ** 2 + np.sqrt(Rm / R0) / Fm_inf ** 2)
    k_est = 1.3 * (Fp_s ** (-0.25)) * (A_fac ** (-0.125)) * ((D0 / 2.0) ** 0.75) * (S ** (-0.25))
    res = minimize_scalar(lambda lk: -solve_gyro_5var_pde(np.exp(lk), S, bg, theta, b0, db, gpar, gperp, N=N, Lc=Lc),
                          bounds=(np.log(max(5e-3, 0.55 * k_est)), np.log(min(0.4, 1.65 * k_est))),
                          method="bounded", options={"xatol": 3e-2})
    return -res.fun, np.exp(res.x)


def M_ang_factor(theta, bg, kappa):
    phi_s = np.arctan(bg)
    cphi = np.cos(phi_s)
    Fp_s = (cphi ** 2 - np.sin(theta) ** 2) / (cphi * np.cos(theta))
    return 0.5 * (Fp_s ** 3) * (
        np.sqrt(1.0 - kappa * np.cos(phi_s - theta) ** 2) / np.cos(phi_s - theta) ** 2
        + np.sqrt(1.0 - kappa * np.cos(phi_s + theta) ** 2) / np.cos(phi_s + theta) ** 2
    )


print("\n[Check 3.3] Full 5-variable Chebyshev Spectral PDE Proof of 3D Oblique Symmetry Breaking (S=1e6):")
S_p3 = 1e6
oblique_cases = [
    ("Sub-crit CGL b0=0.5, db=0 (bg=0)",     0.0,  0.5,  0.0, 3.0, 2.0),
    ("Super-crit CGL b0=2.0, db=0 (bg=0)",   0.0,  2.0,  0.0, 3.0, 2.0),
    ("High-beta CGL b0=10, db=0 (bg=0)",     0.0, 10.0,  0.0, 3.0, 2.0),
    ("High-beta CGL b0=50, db=0 (bg=0)",     0.0, 50.0,  0.0, 3.0, 2.0),
    ("Firehose CGL b0=1, db=+1.5 (bg=0)",    0.0,  1.0,  1.5, 3.0, 2.0),
    ("Dbl-Isoth Firehose db=+1.6 (bg=0)",    0.0,  1.0,  1.6, 1.0, 1.0),
    ("Finite-guide CGL b0=10, db=0 (bg=1)",  1.0, 10.0,  0.0, 3.0, 2.0),
]
for lbl, bg, b0, db, gpar, gperp in oblique_cases:
    bbar = 0.5 * ((gpar + gperp - 2.0) * b0 + (gpar - 1.0) * db)
    A_fac = 1.0 - 0.5 * db
    R0 = A_fac + bbar + db
    kappa = (bbar + db) / R0
    if bg == 0.0:
        th_star = np.arccos(1.0 / np.sqrt(2.0 * kappa)) if kappa > 0.5 else 0.0
        enh_th = (1.0 / (4.0 * kappa * (1.0 - kappa))) ** 0.25 if kappa > 0.5 else 1.0
    else:
        res_t = minimize_scalar(lambda t: -M_ang_factor(t, bg, kappa),
                                bounds=(0.0, np.arctan(1.0 / bg) - 0.02), method="bounded")
        th_star = res_t.x
        enh_th = np.sqrt(M_ang_factor(th_star, bg, kappa) / M_ang_factor(0.0, bg, kappa))
    g0, k0 = peak_gyro_pde(S_p3, bg, 0.0, b0, db, gpar, gperp, N=64)
    gs, ks = (g0, k0) if th_star == 0.0 else peak_gyro_pde(S_p3, bg, th_star, b0, db, gpar, gperp, N=64)
    enh_pde = gs / g0
    rel = abs(enh_pde - enh_th) / enh_th
    assert rel < 0.09, f"Oblique symmetry breaking mismatch for {lbl}: PDE={enh_pde:.4f}, th={enh_th:.4f}"
    print(f"  {lbl:36s} (kap={kappa:.3f}, th*={np.degrees(th_star):5.2f}d): g(0)={g0:.4e}, g(th*)={gs:.4e} | enh PDE={enh_pde:.4f} vs TH={enh_th:.4f} (rel={rel:.2%}) | g(th*)S^0.5={gs*S_p3**0.5:.4f}")


# ==============================================================================
# PART 4: THEOREM 4 — NORMAL-FIELD (B_n) TERM-BALANCE DIAGNOSTIC, DYNAMICAL
#         BROADENING SUPPRESSION, & COLLISIONLESS MAGNETOTAIL STABILITY
# ==============================================================================
print("\n" + "=" * 78)
print("PART 4: THEOREM 4 — NORMAL-FIELD MIDPLANE TERM-BALANCE (NON-ONSET PROOF),")
print("        DYNAMICAL BROADENING SUPPRESSION, & MAGNETOTAIL KINETIC STABILITY")
print("=" * 78)


def solve_bn_frozen(Sa, A_fac, Prm, xi, k, N=85, Lc=None, Ymax=None):
    """Frozen-Harris complex spectral PDE with normal field xi = B_n/B_0, anisotropy A, viscosity Pr_m."""
    if Lc is None:
        Lc = max(0.03, 1.5 * (max(Prm, 1.0) ** 0.125) * (A_fac ** -0.125) * (Sa ** -0.25))
    if Ymax is None:
        Ymax = max(25.0, 10.0 / k)
    y, Dy, Dyy = build_full_sinh_ops(N, Lc, Ymax, center=0.0)
    M = N - 1; I = np.eye(M); Lap = Dyy - (k ** 2) * I; Lap2 = Lap @ Lap
    F = np.tanh(y); Fpp = -2.0 * (1.0 - F ** 2) * F
    mid = M // 2
    L_B = 1j * k * np.diag(F) + xi * Dy
    A00 = (Prm / Sa) * Lap2
    A01 = A_fac * (-(L_B @ Lap) + 1j * k * np.diag(Fpp))
    A_std = np.block([
        [np.linalg.solve(Lap, A00), np.linalg.solve(Lap, A01)],
        [-L_B, (1.0 / Sa) * Lap],
    ])
    vals, vecs = np.linalg.eig(A_std)
    best_i, best_g, best_w = -1, -1.0, 0.0
    for i, v in enumerate(vals):
        if not np.isfinite(v) or v.real <= 1e-10 or v.real > 1.0:
            continue
        psi = vecs[M:, i]; ap = np.abs(psi); m = np.max(ap)
        if m < 1e-20 or max(ap[0], ap[-1]) > 0.25 * m:
            continue
        if np.mean(np.abs(np.diff(psi))) / m > 0.25:
            continue
        even_err = np.linalg.norm(psi - psi[::-1]) / np.linalg.norm(psi)
        if even_err > 1e-2:
            continue
        if v.real > best_g:
            best_g = v.real; best_w = v.imag; best_i = i
    if best_i < 0:
        return 0.0, 0.0, np.nan
    phi, psi = vecs[:M, best_i], vecs[M:, best_i]
    ratio = abs(xi * (Dy @ phi)[mid]) / abs((1.0 / Sa) * (Lap @ psi)[mid])
    return float(best_g), float(best_w), float(ratio)


def solve_bn_half_inviscid(Sa, xi, k, N=200, Lc=0.05):
    """High-resolution half-domain solver (exact tearing parity) for inviscid normal-field PDE."""
    Ymax = max(30.0, 12.0 / k)
    y, Dy, Dyy = build_half_sinh_ops(N, Lc, Ymax)
    M = N + 1; I = np.eye(M); Lap = Dyy - (k ** 2) * I
    F = np.tanh(y); Fpp = -2.0 * (1.0 - F ** 2) * F
    Z = np.zeros((M, M), dtype=complex)
    L_B = 1j * k * np.diag(F) + xi * Dy
    A = np.block([[Z, L_B @ Lap - 1j * k * np.diag(Fpp)], [L_B, (1.0 / Sa) * Lap]])
    B = np.block([[Lap.astype(complex), Z], [Z, I.astype(complex)]])
    A[0, :] = 0; B[0, :] = 0; A[0, 0] = 1.0
    A[N, :] = 0; B[N, :] = 0; A[N, N] = 1.0
    A[M, :] = 0; B[M, :] = 0; A[M, M:] = Dy[0, :]
    A[M + N, :] = 0; B[M + N, :] = 0; A[M + N, M + N] = 1.0
    vals, vecs = eig(A, B)
    best_i, best_g, best_w = -1, -1.0, 0.0
    for i, v in enumerate(vals):
        if not np.isfinite(v) or v.real <= 1e-10 or v.real > 1.0:
            continue
        bz = vecs[M:, i]; ap = np.abs(bz); m = np.max(ap)
        if m < 1e-20 or ap[-1] > 0.2 * m:
            continue
        if np.mean(np.abs(np.diff(bz))) / m > 0.25:
            continue
        if v.real > best_g:
            best_g = v.real; best_w = v.imag; best_i = i
    uz, bz = vecs[:M, best_i], vecs[M:, best_i]
    ratio = abs(xi * (Dy @ uz)[0]) / abs((1.0 / Sa) * (Lap @ bz)[0])
    return float(best_g), float(best_w), float(ratio)


# Check 4.1a: Explicit eigenvalue scan proving xi_bal is NOT a stability breakdown or onset threshold
print("[Check 4.1a] Frozen-Harris Eigenvalue Invariance Across xi_bal (NOT an Onset/Breakdown Criterion):")
k_rev = 1.3 * (1e4 ** -0.25)
xi_bal_rev = brentq(lambda xv: solve_bn_frozen(1e4, 1.0, 0.01, xv, k_rev, N=85, Lc=0.15)[2] - 1.0, 1e-4, 5e-3, xtol=1e-7)
g_rev_0, _, r_rev_0 = solve_bn_frozen(1e4, 1.0, 0.01, 0.0, k_rev, N=85, Lc=0.15)
g_rev_c, _, r_rev_c = solve_bn_frozen(1e4, 1.0, 0.01, xi_bal_rev, k_rev, N=85, Lc=0.15)
g_rev_2, _, r_rev_2 = solve_bn_frozen(1e4, 1.0, 0.01, 2e-3, k_rev, N=85, Lc=0.15)
g_rev_5, _, r_rev_5 = solve_bn_frozen(1e4, 1.0, 0.01, 5e-3, k_rev, N=120, Lc=0.15)
assert abs(g_rev_0 - 0.006005) < 1e-5 and abs(g_rev_c - 0.006025) < 1e-5 and g_rev_5 > g_rev_2 > g_rev_c > g_rev_0
print(f"  Sa=1e4, A=1, Pr_m=0.01, k={k_rev:.3f} (reproducing reviewer check):")
print(f"    xi=0.0000e+00: gamma={g_rev_0:.6f}, midplane_ratio={r_rev_0:.4f}")
print(f"    xi=xi_bal={xi_bal_rev:.4e}: gamma={g_rev_c:.6f} ({(g_rev_c/g_rev_0-1)*100:+.2f}%), midplane_ratio={r_rev_c:.4f}")
print(f"    xi=2.0000e-03: gamma={g_rev_2:.6f} ({(g_rev_2/g_rev_0-1)*100:+.2f}%), midplane_ratio={r_rev_2:.4f}")
print(f"    xi=5.0000e-03: gamma={g_rev_5:.6f} ({(g_rev_5/g_rev_0-1)*100:+.2f}%), midplane_ratio={r_rev_5:.4f} (smooth rise, NO stabilization)")

k_s6 = 1.3 * (1e6 ** -0.25)
g6_0, _, r6_0 = solve_bn_half_inviscid(1e6, 0.0, k_s6, N=200, Lc=0.05)
g6_1, _, r6_1 = solve_bn_half_inviscid(1e6, 1e6 ** -0.75, k_s6, N=200, Lc=0.05)
g6_2, _, r6_2 = solve_bn_half_inviscid(1e6, 2.0 * (1e6 ** -0.75), k_s6, N=200, Lc=0.05)
assert abs(g6_1 / g6_0 - 1.0) < 1e-3 and abs(g6_2 / g6_0 - 1.0) < 2e-3
print(f"  Sa=1e6, A=1, Pr_m=0, k={k_s6:.5f} (N=200 half-domain, confirming Fourier gauge-invariance corollary):")
print(f"    xi=0: gamma={g6_0:.6e} | xi=S^(-3/4)={1e6**-0.75:.3e}: gamma={g6_1:.6e} ({(g6_1/g6_0-1)*100:+.3f}%, r={r6_1:.2f}) | xi=2*S^(-3/4): gamma={g6_2:.6e} ({(g6_2/g6_0-1)*100:+.3f}%, r={r6_2:.2f})")


# Check 4.1b: Corrected MHD midplane term-balance scaling at TRUE k_max + Exact KAW identity
print("\n[Check 4.1b] Corrected Midplane Term-Balance Scale xi_bal at TRUE k_max (MHD & Exact Two-Fluid KAW):")
inv_consts_A = []
for A_fac in [0.25, 0.5, 1.0, 2.0]:
    res = minimize_scalar(lambda lk: -solve_bn_frozen(1e5, A_fac, 0.0, 0.0, np.exp(lk), N=80)[0],
                          bounds=(np.log(0.03), np.log(0.25)), method="bounded", options={"xatol": 5e-3})
    kmax = np.exp(res.x)
    guess = (A_fac ** -0.375) * (1e5 ** -0.75)
    xb = brentq(lambda xv: solve_bn_frozen(1e5, A_fac, 0.0, xv, kmax, N=85)[2] - 1.0, 0.1 * guess, 10.0 * guess, xtol=1e-4 * guess)
    c_inv = xb * (A_fac ** 0.375) * (1e5 ** 0.75)
    inv_consts_A.append(c_inv)
    print(f"  Inviscid (Sa=1e5, Pr_m=0) A={A_fac:4.2f}: true k_max={kmax:.5f} (k*A^(1/8)*S^(1/4)={kmax*A_fac**0.125*1e5**0.25:.4f}), xi_bal={xb:.4e}, xi_bal*A^(3/8)*S^(3/4)={c_inv:.4f}")
assert np.std(inv_consts_A) / np.mean(inv_consts_A) < 0.01

visc_consts_Pr = []
for Prm in [100.0, 1000.0, 10000.0]:
    res = minimize_scalar(lambda lk: -solve_bn_frozen(1e6, 1.0, Prm, 0.0, np.exp(lk), N=85)[0],
                          bounds=(np.log(0.015), np.log(0.25)), method="bounded", options={"xatol": 5e-3})
    kmax = np.exp(res.x)
    guess = (Prm ** 0.375) * (1e6 ** -0.75)
    xb = brentq(lambda xv: solve_bn_frozen(1e6, 1.0, Prm, xv, kmax, N=85)[2] - 1.0, 0.1 * guess, 10.0 * guess, xtol=1e-4 * guess)
    c_visc = xb * (Prm ** -0.375) * (1e6 ** 0.75)
    visc_consts_Pr.append(c_visc)
    print(f"  Viscous  (Sa=1e6, A=1.0)  Pr_m={Prm:7.1f}: true k_max={kmax:.5f}, xi_bal={xb:.4e}, xi_bal*Pr^(-3/8)*S^(3/4)={c_visc:.4f}")
assert np.std(visc_consts_Pr) / np.mean(visc_consts_Pr) < 0.025


def exact_fourier_xi_bal(k, Sa, rhot, de):
    """Exact perturbative midplane balance xi_bal = k*d_eff^2 * |int W dq| / |int q U dq| from Eq. (1.5)."""
    g = solve_master_riccati(k, Sa, rhot, de)
    d_eff2 = de ** 2 + (1.0 / (g * Sa) if np.isfinite(Sa) else 0.0)
    d_eff = np.sqrt(d_eff2); mu = g / k; mu2 = mu ** 2
    q_decay = max(k * rhot / (g * d_eff), np.sqrt(k / (g * d_eff)), (1.0 / rhot if rhot > 0 else 0.0), 1.0 / max(d_eff, 1e-18))
    q_max = 20.0 * q_decay
    q_min = min(1e-5, 1e-4 / max(q_decay, 1.0), 1e-4 * mu / max(d_eff, 1e-18))
    Y_init = ((d_eff / mu) * np.sqrt(1.0 + (rhot * q_max) ** 2) - 1.0) / q_max
    us = np.linspace(np.log(q_min), np.log(q_max), 3000)

    def rhs_Y(u, y_arr):
        q = np.exp(u); Y = y_arr[0]
        return [q * (-d_eff2 + mu2 * (1.0 + q * Y) ** 2 / (1.0 + (rhot * q) ** 2))]

    solY = solve_ivp(rhs_Y, [us[-1], us[0]], [Y_init], method="BDF", t_eval=us[::-1], rtol=1e-9, atol=1e-12)
    Ys = solY.y[0, ::-1]; qs = np.exp(us)
    dlnqU = 1.0 - (1.0 + d_eff2 * qs ** 2) / (1.0 + qs * Ys)
    lnqU = np.zeros_like(us)
    lnqU[1:] = np.cumsum(0.5 * (dlnqU[:-1] + dlnqU[1:]) * np.diff(us))
    qU = np.exp(lnqU)
    W = -qU / (1.0 + qs * Ys)
    int_W = np.trapezoid(W * qs, us)
    int_qU = np.trapezoid(qU * qs, us)
    return g, float(k * d_eff2 * abs(int_W) / abs(int_qU)), d_eff2


print("  Exact Two-Fluid KAW Midplane Balance Identity xi_bal^KAW = gamma^2 d_eff^2 / (k rho_tau^2) [prefactor = 1.0000]:")
for lbl, Sa, rhot, de, k in [
    ("SC (Sa=1e8,  rhot=0.10)",  1e8,    0.10, 0.0,  0.10**(1/9) * 1e8**(-2/9)),
    ("SC (Sa=1e10, rhot=0.10)",  1e10,   0.10, 0.0,  0.10**(1/9) * 1e10**(-2/9)),
    ("SC (Sa=1e12, rhot=0.10)",  1e12,   0.10, 0.0,  0.10**(1/9) * 1e12**(-2/9)),
    ("SC (Sa=1e10, rhot=0.05)",  1e10,   0.05, 0.0,  0.05**(1/9) * 1e10**(-2/9)),
    ("SC (Sa=1e10, rhot=0.20)",  1e10,   0.20, 0.0,  0.20**(1/9) * 1e10**(-2/9)),
    ("CL (de=1e-3, rhot=0.10)",  np.inf, 0.10, 1e-3, 1e-3**(2/3) * 0.10**(1/3)),
    ("CL (de=1e-4, rhot=0.10)",  np.inf, 0.10, 1e-4, 1e-4**(2/3) * 0.10**(1/3)),
    ("CL (de=1e-5, rhot=0.10)",  np.inf, 0.10, 1e-5, 1e-5**(2/3) * 0.10**(1/3)),
    ("CL (de=1e-4, rhot=0.20)",  np.inf, 0.20, 1e-4, 1e-4**(2/3) * 0.20**(1/3)),
]:
    g, xb, deff2 = exact_fourier_xi_bal(k, Sa, rhot, de)
    exact_id = (g ** 2) * deff2 / (k * rhot ** 2)
    rel = abs(xb - exact_id) / exact_id
    assert rel < 2e-3, f"KAW midplane balance identity failed for {lbl}: {xb} vs {exact_id}"
    print(f"    {lbl:25s}: xi_bal={xb:.4e}, exact g^2*d_eff^2/(k*rhot^2)={exact_id:.4e} (ratio={xb/exact_id:.6f})")


# Check 4.1c: Genuine growth-rate suppression in the self-consistently broadening normal-field sheet
def solve_broadened_bn(Sa, A_fac, Prm, xi, k, w, N=95):
    """Self-consistently broadened normal-field sheet F(y,w), G(y,w) with w(t) = sqrt(A)*xi*V_A*t."""
    Lc = max(0.05, 0.35 * max(w, 0.3))
    Ymax = max(30.0, 12.0 / k)
    y, Dy, Dyy = build_full_sinh_ops(N, Lc, Ymax, center=0.0)
    M = N - 1; I = np.eye(M); Lap = Dyy - (k ** 2) * I; Lap2 = Lap @ Lap
    tp = np.tanh(y + w); tm = np.tanh(y - w)
    F = 0.5 * (tp + tm); Fpp = -((1.0 - tp ** 2) * tp + (1.0 - tm ** 2) * tm)
    G = 0.5 * np.sqrt(A_fac) * (tp - tm); Gpp = -np.sqrt(A_fac) * ((1.0 - tp ** 2) * tp - (1.0 - tm ** 2) * tm)
    L_B = 1j * k * np.diag(F) + xi * Dy
    A00 = (Prm / Sa) * Lap2 - 1j * k * (np.diag(G) @ Lap - np.diag(Gpp))
    A01 = A_fac * (L_B @ Lap - 1j * k * np.diag(Fpp))
    A_std = np.block([
        [np.linalg.solve(Lap, A00), np.linalg.solve(Lap, A01)],
        [L_B, -1j * k * np.diag(G) + (1.0 / Sa) * Lap],
    ])
    vals, vecs = np.linalg.eig(A_std)
    best_g = 0.0
    for i, v in enumerate(vals):
        if not np.isfinite(v) or v.real <= 1e-10 or v.real > 0.1:
            continue
        bz = vecs[M:, i]; ap = np.abs(bz); m = np.max(ap)
        if m < 1e-20 or max(ap[0], ap[-1]) > 0.25 * m:
            continue
        if np.mean(np.abs(np.diff(bz))) / m > 0.25:
            continue
        even_err = np.linalg.norm(bz - bz[::-1]) / np.linalg.norm(bz)
        if even_err > 1e-2:
            continue
        if v.real > best_g:
            best_g = float(v.real)
    return best_g


print("\n[Check 4.1c] Genuine Growth-Rate Suppression in Self-Consistently Broadening Sheet (Sa=1e5, xi=5e-5):")
ws_broad = [0.0, 0.5, 1.0, 1.5, 2.0]
N_inv_scaled = []
N_iso = None
for A_fac, Prm in [(0.25, 0.0), (1.0, 0.0), (2.0, 0.0), (1.0, 2.0)]:
    gs = []
    for w in ws_broad:
        k_lo = 0.005 if w >= 1.2 else 0.015
        res = minimize_scalar(lambda lk: -solve_broadened_bn(1e5, A_fac, Prm, 5e-5, np.exp(lk), w, N=95),
                              bounds=(np.log(k_lo), np.log(0.25)), method="bounded", options={"xatol": 2e-2})
        gs.append(-res.fun)
    N_int = float(np.trapezoid(gs, ws_broad) / (np.sqrt(A_fac) * 5e-5))
    drop = gs[0] / gs[-1]
    assert drop > 18.0, f"Expected >18x suppression by w/a=2, got {drop}"
    if Prm == 0.0:
        N_inv_scaled.append(N_int * (A_fac ** 0.25))
        if A_fac == 1.0:
            N_iso = N_int
    else:
        assert N_int < 0.8 * N_iso, f"Expected viscous reduction of N_max(2): {N_int} vs {N_iso}"
    print(f"  A={A_fac:4.2f}, Pr_m={Prm:3.1f}: g_max(0)={gs[0]:.3e} -> g_max(2)={gs[-1]:.3e} ({drop:4.1f}x drop) | N_max(2)={N_int:5.2f} | N*A^(1/4)={N_int*A_fac**0.25:5.2f}")
assert np.std(N_inv_scaled) / np.mean(N_inv_scaled) < 0.005


# ==============================================================================
# PART 4B: COLLISIONLESS MAGNETOTAIL VARIATIONAL STABILITY
#   - 4B-i: Exact Isotropic (Theta_i = 1) Uniform-Bz Cutoff & Bz(x)-Hump Theory
#   - 4B-ii(a): First-Principles Unmagnetized Straight-Orbit Nonlocal Correction
#   - 4B-ii(b): Exact 1D (Bz=0) Bounded-Orbit Bi-Maxwellian Energy Principle
# ==============================================================================
def J1_int(mu):
    val, _ = quad(lambda u: np.cos(mu * np.log(np.cosh(u))) / (np.cosh(u) ** 3), 0.0, 20.0, limit=200)
    return 2.0 * val


def solve_iso_hump_fem_eig(h, L_h, Bz0_B0, Xmax=7.0, M=160):
    """Exact 1D self-adjoint Sturm-Liouville FEM for isotropic (Theta_i=1, nu=1) B_z(x)-hump."""
    Gamma0 = ((np.pi ** 2) / 32.0) / (Bz0_B0 ** 2)
    Lc = 0.5 * L_h
    alpha = np.arcsinh(Xmax / Lc)
    s = np.linspace(-1.0, 1.0, M + 2)
    x = Lc * np.sinh(alpha * s)
    K = np.zeros((M, M)); MM = np.zeros((M, M))
    gp = np.array([-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)])
    for e in range(M + 1):
        xa, xb = x[e], x[e + 1]; h_e = xb - xa
        Ke = np.zeros((2, 2)); Me = np.zeros((2, 2))
        for t in gp:
            xg = 0.5 * (xa + xb) + 0.5 * h_e * t
            w = 0.5 * h_e
            sech2_g = 1.0 / np.cosh(xg / L_h) ** 2
            fg = 1.0 + h * sech2_g
            fpg = -2.0 * (h / L_h) * sech2_g * np.tanh(xg / L_h)
            Nvals = np.array([0.5 * (1.0 - t), 0.5 * (1.0 + t)])
            dNvals = np.array([-1.0 / h_e, 1.0 / h_e])
            Ap = fpg * Nvals + fg * dNvals
            A_v = fg * Nvals
            Ke += w * (np.outer(Ap, Ap) - np.outer(A_v, A_v) + Gamma0 * np.outer(dNvals, dNvals))
            Me += w * np.outer(A_v, A_v)
        nodes = [e - 1, e]
        for a in range(2):
            ia = nodes[a]
            if 0 <= ia < M:
                for b in range(2):
                    ib = nodes[b]
                    if 0 <= ib < M:
                        K[ia, ib] += Ke[a, b]; MM[ia, ib] += Me[a, b]
    return float(eigh(K, MM, eigvals_only=True, subset_by_index=[0, 0])[0])


def h_crit_iso_rr(L_h, Bz0_B0, Xmax=7.0):
    """Closed-form quadratic Rayleigh-Ritz upper bound at Theta_i = 1 (nu = 1)."""
    Gamma0 = ((np.pi ** 2) / 32.0) / (Bz0_B0 ** 2)
    k0 = np.pi / (2.0 * Xmax)
    c0 = Xmax * ((1.0 + Gamma0) * (k0 ** 2) - 1.0)

    def ic1(x):
        g = 1.0 / np.cosh(x / L_h) ** 2; gp = -2.0 * g * np.tanh(x / L_h) / L_h
        psi = np.cos(k0 * x); psip = -k0 * np.sin(k0 * x)
        return 2.0 * (psip * (gp * psi + g * psip) - g * psi ** 2)

    def ic2(x):
        g = 1.0 / np.cosh(x / L_h) ** 2; gp = -2.0 * g * np.tanh(x / L_h) / L_h
        psi = np.cos(k0 * x); psip = -k0 * np.sin(k0 * x)
        return (gp * psi + g * psip) ** 2 - (g ** 2) * psi ** 2

    c1 = 2.0 * quad(ic1, 0.0, Xmax, limit=200)[0]
    c2 = 2.0 * quad(ic2, 0.0, Xmax, limit=200)[0]
    disc = c1 ** 2 - 4.0 * c2 * c0
    roots = [r for r in [(-c1 - np.sqrt(disc)) / (2.0 * c2), (-c1 + np.sqrt(disc)) / (2.0 * c2)] if r > 0.0]
    return float(min(roots))


print("\n[Check 4.2a] Exact Isotropic (Theta_i = 1) Magnetotail Uniform-Bz Cutoff & Bz(x)-Hump Stability:")
mu_wkb_iso = 4.0 * np.sqrt(2.0) / np.pi
mu_c_iso = brentq(lambda m: (m ** 2) * (J1_int(m) ** 2) / 8.0 - 1.0, 0.5, 5.0, xtol=1e-10)
assert abs(mu_wkb_iso - 1.8006326) < 1e-5 and abs(mu_c_iso - 2.19788) < 1e-4
print(f"  Uniform B_z (Theta_i=1, nu=1): exact mu_c={mu_c_iso:.4f}, WKB={mu_wkb_iso:.4f} (curvature relaxation +{(mu_c_iso/mu_wkb_iso - 1)*100:.1f}%)")
row_iso = "  B_z-hump (Theta_i=1, Bz0/B0=0.1, Xmax=7 L_z):"
h_iso_fem = {}
for L_h in [1.0, 2.0, 3.0]:
    hf = brentq(lambda hh: solve_iso_hump_fem_eig(hh, L_h, 0.1, Xmax=7.0, M=160), 0.0, 10.0, xtol=1e-5)
    hv = h_crit_iso_rr(L_h, 0.1, Xmax=7.0)
    h_iso_fem[L_h] = hf
    assert hv >= hf and (hv / hf) < 1.025
    row_iso += f"  L_h={L_h:.0f}: FEM={hf:.3f}, RR={hv:.3f} ({hv/hf:.3f}x)"
print(row_iso)


# Check 4.2b: Exact Unmagnetized Straight-Orbit Bi-Maxwellian Anisotropy Correction
print("\n[Check 4.2b] First-Principles Unmagnetized Straight-Orbit Nonlocal Anisotropy Correction:")
# (1) Verify exact 2D static velocity-space integral I(kx, kz; Theta_i) = kx^2 / (kx^2 + Theta_i kz^2)
max_I_err = 0.0
for kx_t, kz_t, Th_t in [(0.2, 1.0, 1.5), (1.0, 1.0, 2.0), (5.0, 1.0, 1.3), (0.2, 1.0, 0.7)]:
    I_ana = (kx_t ** 2) / (kx_t ** 2 + Th_t * kz_t ** 2)
    az_ax = kz_t * np.sqrt(Th_t) / kx_t
    # Integrate over u_z numerically using adaptive quad and exact Faddeeva Z(w) over u_x:
    def iz_integrand(uz):
        w = -az_ax * uz / np.sqrt(2.0)
        Z = 1j * np.sqrt(np.pi) * wofz(w)
        return (np.exp(-0.5 * uz ** 2) / np.sqrt(2.0 * np.pi)) * float((1.0 + w * Z).real)
    I_num = 2.0 * quad(iz_integrand, 0.0, 12.0, epsabs=1e-13, epsrel=1e-13, limit=200)[0]
    err_I = abs(I_num - I_ana)
    max_I_err = max(max_I_err, err_I)
    assert err_I < 1e-11, f"Straight-orbit integral mismatch: {I_num} vs {I_ana}"
print(f"  (1) Verified exact static straight-orbit integral I(kx,kz;Th) = kx^2/(kx^2 + Th*kz^2) across 4 cases (max_err={max_I_err:.2e}).")


def G_sym_exact(kx, Th):
    """Exact 1D Fourier projection of sech(z) K(kx,kz;Th) sech(z) onto chi_0=sech(z), divided by I_2=2."""
    if kx <= 0.0:
        return 0.0
    def integrand(kz):
        ft = 2.0 if kz < 1e-7 else (np.pi * kz / np.sinh(0.5 * np.pi * kz))
        return (ft ** 2) * (kx ** 2 / (kx ** 2 + Th * kz ** 2))
    return float(quad(integrand, 0.0, 35.0, limit=200)[0] / (2.0 * np.pi))


def straight_orbit_z_eig(kx, Lz_di, Th, Z=18.0, N=144):
    """Exact nonlocal straight-orbit z-eigenproblem: (-d^2/dz^2 - 2 sech^2 - (Lz/di)^2(Th-1) sech K sech) chi = lam0 chi."""
    dz = 2.0 * Z / N
    z = -Z + dz * np.arange(N)
    kz = 2.0 * np.pi * np.fft.fftfreq(N, d=dz)
    K_kz = (kx ** 2) / (kx ** 2 + Th * kz ** 2) if kx > 0.0 else np.zeros_like(kz)
    U = np.exp(-1j * np.outer(kz, z)) / np.sqrt(N)
    Udag = U.conj().T
    T_mat = ((Udag * (kz ** 2)) @ U).real
    sech = 1.0 / np.cosh(z)
    K_op = ((Udag * K_kz) @ U).real
    H = T_mat - 2.0 * np.diag(sech ** 2) - (Lz_di ** 2) * (Th - 1.0) * (np.diag(sech) @ K_op @ np.diag(sech))
    H = 0.5 * (H + H.T)
    vals, vecs = eigh(H, subset_by_index=[0, 0])
    lam0 = float(vals[0])
    chi = vecs[:, 0]
    i_mid = np.argmin(np.abs(z))
    if chi[i_mid] < 0.0:
        chi = -chi
    chi = chi / chi[i_mid]
    I_chi = float(np.sum(chi ** 2) * dz)
    return lam0, I_chi, z, dz, chi


def J_chi_grid(mu, z, dz, chi):
    lnc = np.abs(z) + np.log(0.5 * (1.0 + np.exp(-2.0 * np.abs(z))))
    s2 = 1.0 / np.cosh(np.clip(z, -300.0, 300.0)) ** 2
    return float(np.sum(np.cos(mu * lnc) * s2 * chi) * dz)


# (2) Small-kx linear vanishing of straight-orbit drive vs naive local Eq. (4.9)
print("  (2) Nonlocal straight-orbit nu_eff(kx*Lz) at Lz/di0=1.0, Theta_i=1.5 (naive local: nu=1.1583, nu^2=1.3417; isotropic: 1.0000):")
for kx_s in [0.05, 0.10, 0.20, 0.50, 1.00, 5.00]:
    lam_s, _, _, _, _ = straight_orbit_z_eig(kx_s, 1.0, 1.5, Z=20.0, N=192)
    gs_val = G_sym_exact(kx_s, 1.5)
    print(f"      kx*Lz={kx_s:4.2f}: nu_eff={np.sqrt(-lam_s):.5f}, nu_eff^2={-lam_s:.5f} (shift={-lam_s-1.0:+.5f}), G_sym={gs_val:.5f} [small-kx asymp={kx_s/np.sqrt(1.5):.5f}]")
assert abs(G_sym_exact(0.01, 1.5) / (0.01 / np.sqrt(1.5)) - 1.0) < 0.01

# (3) Recomputed straight-orbit uniform-Bz cutoff mu_c(Bz0/B0, Lz/di0, Theta_i)
print("  (3) Recomputed uniform-Bz straight-orbit mu_c (solving kx^2 + lam0(kx) + J^2*mu^2/(4*I) = 0, kx=mu*Bz0/B0):")
for Bz0_B0 in [0.02, 0.05, 0.10]:
    row_m = f"      Bz0/B0={Bz0_B0:.2f}:"
    for Lz_di, Th in [(1.0, 1.0), (1.0, 1.3), (1.0, 1.6), (1.0, 2.0), (2.0, 2.0)]:
        def W_mu_st(mu):
            kx = mu * Bz0_B0
            lam0, I_chi, z, dz, chi = straight_orbit_z_eig(kx, Lz_di, Th, Z=18.0, N=128)
            Jv = J_chi_grid(mu, z, dz, chi)
            return kx ** 2 + lam0 + (Jv ** 2 / (4.0 * I_chi)) * (mu ** 2)
        mc = brentq(W_mu_st, 0.3, 10.0, xtol=1e-4)
        row_m += f"  ({Lz_di:.0f},{Th:.1f})->{mc:.4f}"
    print(row_m)

# (4) Recomputed 1D-projected nonlocal straight-orbit Bz(x)-hump h_crit (spectral + 1-mode RR bound)
def solve_straight_hump_spec_rr(L_h, Bz0_B0, Lz_di, Th, Xmax=7.0, Mx=64):
    Gamma0 = ((np.pi ** 2) / 32.0) / (Bz0_B0 ** 2)
    km = (np.arange(Mx) + 0.5) * np.pi / Xmax
    Gvals = np.array([G_sym_exact(k, Th) for k in km])
    nx_q = max(180, 4 * Mx)
    xq, wx = np.polynomial.legendre.leggauss(nx_q)
    xq = 0.5 * Xmax * (xq + 1.0); wx = 0.5 * Xmax * wx
    Phix = np.cos(np.outer(xq, km)) / np.sqrt(Xmax)
    dPhix = -np.sin(np.outer(xq, km)) * (km / np.sqrt(Xmax))
    gx = 1.0 / np.cosh(xq / L_h) ** 2
    gpx = -2.0 * (1.0 / L_h) * gx * np.tanh(xq / L_h)
    pref = (Lz_di ** 2) * (Th - 1.0)

    def eig_of_h(h):
        fx = 1.0 + h * gx; fpx = h * gpx
        Ax = fx[:, None] * Phix; dAx = fpx[:, None] * Phix + fx[:, None] * dPhix
        M_f2 = 2.0 * (Ax.T * wx) @ Ax
        K_f2 = 2.0 * (dAx.T * wx) @ dAx
        P_f = 2.0 * (Phix.T * wx) @ Ax
        H = K_f2 - M_f2 + Gamma0 * np.diag(km ** 2) - pref * ((P_f.T * Gvals) @ P_f)
        H = 0.5 * (H + H.T); M_f2 = 0.5 * (M_f2 + M_f2.T)
        return float(eigh(H, M_f2, eigvals_only=True, subset_by_index=[0, 0])[0])

    h_spec = brentq(eig_of_h, 0.0, 10.0, xtol=1e-5)
    phi0 = Phix[:, 0]; dphi0 = dPhix[:, 0]
    b_m = 2.0 * (Phix.T @ (wx * gx * phi0))
    c0 = (1.0 + Gamma0) * (km[0] ** 2) - 1.0 - pref * Gvals[0]
    c1 = 2.0 * (2.0 * np.sum(wx * (dphi0 * (gpx * phi0 + gx * dphi0) - gx * phi0 ** 2))) - 2.0 * pref * Gvals[0] * b_m[0]
    c2 = 2.0 * np.sum(wx * ((gpx * phi0 + gx * dphi0) ** 2 - (gx ** 2) * phi0 ** 2)) - pref * float(np.sum(Gvals * (b_m ** 2)))
    disc = c1 ** 2 - 4.0 * c2 * c0
    roots = [r for r in [(-c1 - np.sqrt(disc)) / (2.0 * c2), (-c1 + np.sqrt(disc)) / (2.0 * c2)] if r > 0.0]
    return h_spec, float(min(roots))


print("  (4) Recomputed 1D-projected straight-orbit Bz(x)-hump h_crit (Lz/di0=1.0, Bz0/B0=0.1, Xmax=7 L_z):")
h_spec_iso = {L_h: solve_straight_hump_spec_rr(L_h, 0.1, 1.0, 1.0, Xmax=7.0, Mx=64)[0] for L_h in [1.0, 2.0, 3.0]}
for Th in [0.8, 1.0, 1.3, 1.6, 2.0]:
    row_h = f"      Theta_i={Th:.1f}:"
    for L_h in [1.0, 2.0, 3.0]:
        hs, hrr = solve_straight_hump_spec_rr(L_h, 0.1, 1.0, Th, Xmax=7.0, Mx=64)
        assert hrr >= hs and (hrr / hs) < 1.026
        if Th == 1.0:
            assert abs(hs - h_iso_fem[L_h]) < 1e-3
        pct = (hs / h_spec_iso[L_h] - 1.0) * 100.0
        row_h += f"  Lh={L_h:.0f}: {hs:.3f} ({pct:+5.1f}%, RR={hrr:.3f})"
    print(row_h)

print("  (5) Stretched-tail vanishing of straight-orbit shift (Xmax=0.7*B0/Bz0, Lh=0.2*B0/Bz0, Lz/di0=1.0):")
for Bz0_B0 in [0.10, 0.05, 0.02]:
    Xmax_s = 0.7 / Bz0_B0; Lh_s = 0.2 / Bz0_B0
    h10, _ = solve_straight_hump_spec_rr(Lh_s, Bz0_B0, 1.0, 1.0, Xmax=Xmax_s, Mx=64)
    h13, _ = solve_straight_hump_spec_rr(Lh_s, Bz0_B0, 1.0, 1.3, Xmax=Xmax_s, Mx=64)
    h16, _ = solve_straight_hump_spec_rr(Lh_s, Bz0_B0, 1.0, 1.6, Xmax=Xmax_s, Mx=64)
    print(f"      Bz0/B0={Bz0_B0:.2f} (Xmax={Xmax_s:4.1f}, Lh={Lh_s:4.1f}): h(1.0)={h10:.4f} | h(1.3)={h13:.4f} ({(h13/h10-1)*100:+.1f}%) | h(1.6)={h16:.4f} ({(h16/h10-1)*100:+.1f}%)")


# Check 4.2c: Exact 1D (Bz = 0) Bounded-Orbit Bi-Maxwellian Harris-Sheet Kinetic Energy Principle
def build_exact_bounded_orbit_fem(eps_i, Zmax=16.0, K=40, n_v=26, n_p=26, n_orb=24, neumann=False, n_harm=0, kx=0.0, Th_harm=1.5):
    """
    Exact 1D (B_z = 0) bi-Maxwellian Harris-sheet Vlasov-Maxwell bounded-orbit FEM on [0, Zmax].
    Integrates over ALL exact crossing (meandering/Speiser) and non-crossing (magnetized) orbits
    in B_x(z) = B_0 tanh(z/L_z), returning M_vv, M_v1, M_11 (n=0) and optional M_vv_harm (n!=0).
    """
    Lc = min(0.45, max(0.02, 0.65 * np.sqrt(eps_i)))
    alpha = np.arcsinh(Zmax / Lc)
    s_grid = np.linspace(0.0, 1.0, K + 1)
    zg = Lc * np.sinh(alpha * s_grid)
    M = (K + 1) if neumann else K

    def eval_hats(z_arr):
        out = np.zeros((len(z_arr), M))
        idx = np.searchsorted(zg, z_arr, side="right") - 1
        idx = np.clip(idx, 0, K - 1)
        dz_e = zg[idx + 1] - zg[idx]
        t = np.clip((z_arr - zg[idx]) / dz_e, 0.0, 1.0)
        rows = np.arange(len(z_arr))
        mask = z_arr <= Zmax if neumann else (z_arr < Zmax)
        out[rows[mask], idx[mask]] = 1.0 - t[mask]
        m2 = mask & (idx + 1 < M)
        out[rows[m2], idx[m2] + 1] = t[m2]
        if neumann:
            out[rows[~mask], K] = 1.0
        return out

    K_grad = np.zeros((M, M)); M_mass = np.zeros((M, M)); M_sech2 = np.zeros((M, M))
    gp, gw = np.polynomial.legendre.leggauss(4)
    for e in range(K):
        za, zb = zg[e], zg[e + 1]; h = zb - za
        zq = 0.5 * (za + zb) + 0.5 * h * gp; wq = 0.5 * h * gw
        Nv = [0.5 * (1.0 - gp), 0.5 * (1.0 + gp)]
        dNv = [-1.0 / h, 1.0 / h]
        s2 = 1.0 / np.cosh(zq) ** 2
        for a in range(2):
            ia = e + a
            if ia >= M:
                continue
            for b in range(2):
                ib = e + b
                if ib >= M:
                    continue
                K_grad[ia, ib] += 2.0 * np.sum(wq * dNv[a] * dNv[b])
                M_mass[ia, ib] += 2.0 * np.sum(wq * Nv[a] * Nv[b])
                M_sech2[ia, ib] += 2.0 * np.sum(wq * s2 * Nv[a] * Nv[b])

    M_vv = np.zeros((M, M)); M_v1 = np.zeros((M, M)); M_11 = np.zeros((M, M))
    M_vv_harm = np.zeros((M, M))
    phi_q, w_phi = np.polynomial.legendre.leggauss(n_orb)
    phi_q = 0.25 * np.pi * (phi_q + 1.0); w_phi = 0.25 * np.pi * w_phi; s_phi = np.sin(phi_q)
    th_q, w_th = np.polynomial.legendre.leggauss(n_orb)
    th_q = 0.5 * np.pi * (th_q + 1.0); w_th = 0.5 * np.pi * w_th; c_th = np.cos(th_q)

    v_max = 7.5 + 2.5 * eps_i
    vs, wv = np.polynomial.legendre.leggauss(n_v)
    vs = 0.5 * v_max * (vs + 1.0); wv = 0.5 * v_max * wv
    us, wu = np.polynomial.legendre.leggauss(n_p)
    xs, wx = np.polynomial.legendre.leggauss(n_p)
    ts = 25.0 * (0.5 * (xs + 1.0)) ** 2; wt = 25.0 * 0.5 * (xs + 1.0) * wx

    v_par = 1.0 / np.sqrt(Th_harm)

    def Lambda_n_val(n_idx, Omega_b):
        if kx <= 1e-12:
            return 0.0
        zeta = abs(n_idx) * Omega_b / (np.sqrt(2.0) * kx * v_par)
        if zeta > 30.0:
            return -0.5 / (zeta ** 2) - 0.75 / (zeta ** 4)
        Zval = 1j * np.sqrt(np.pi) * wofz(zeta)
        return float((1.0 + zeta * Zval).real)

    norm_tot = 0.0
    for iv, v in enumerate(vs):
        for iu, u in enumerate(us):
            p = v * u
            Lmax = eps_i * (v - p); L = Lmax * (s_phi ** 2)
            em1 = np.expm1(L); ch = 1.0 + em1; sh = np.sqrt(em1 * (2.0 + em1))
            z = np.arcsinh(sh); thz = sh / ch
            ratio = np.where(L > 1e-12, s_phi / thz, 1.0 / np.sqrt(2.0 * Lmax))
            denom = np.sqrt((v - p) * ((v + p) + (v - p) * (s_phi ** 2)))
            dt = w_phi * (2.0 * eps_i * (v - p) * ratio / denom)
            Tq = np.sum(dt); vy = p + (v - p) * (s_phi ** 2)
            H_vals = eval_hats(z)
            avg_B = (dt @ H_vals) / Tq; avg_vyB = ((dt * vy) @ H_vals) / Tq
            f0 = (1.0 / (2.0 * np.pi)) * np.exp(-0.5 * (v ** 2 - 4.0 * eps_i * p + 4.0 * eps_i ** 2))
            wt_orb = wv[iv] * wu[iu] * (v * v) * (4.0 * Tq) * f0
            norm_tot += wt_orb
            M_vv += wt_orb * np.outer(avg_vyB, avg_vyB)
            M_v1 += wt_orb * np.outer(avg_vyB, avg_B)
            M_11 += wt_orb * np.outer(avg_B, avg_B)
            if n_harm > 0 and kx > 0.0:
                t_cum = np.cumsum(dt) - 0.5 * dt
                Omega_eff = np.pi / Tq
                for m in range(1, n_harm + 1):
                    cm = ((dt * vy * np.cos(m * Omega_eff * t_cum)) @ H_vals) / Tq
                    M_vv_harm += wt_orb * (2.0 * Lambda_n_val(m, Omega_eff)) * np.outer(cm, cm)
        for it, t in enumerate(ts):
            p = -v - t / (2.0 * eps_i); vy = v * c_th; L = eps_i * (vy - p)
            em1 = np.expm1(L); ch = 1.0 + em1; sh = np.sqrt(em1 * (2.0 + em1))
            z = np.arcsinh(sh); thz = sh / ch
            dt = w_th * (eps_i / thz); Thalf = np.sum(dt)
            H_vals = eval_hats(z)
            avg_B = (dt @ H_vals) / Thalf; avg_vyB = ((dt * vy) @ H_vals) / Thalf
            f0 = (1.0 / (2.0 * np.pi)) * np.exp(-0.5 * (v ** 2 - 4.0 * eps_i * p + 4.0 * eps_i ** 2))
            wt_orb = wv[iv] * wt[it] * (v / (2.0 * eps_i)) * (4.0 * Thalf) * f0
            norm_tot += wt_orb
            M_vv += wt_orb * np.outer(avg_vyB, avg_vyB)
            M_v1 += wt_orb * np.outer(avg_vyB, avg_B)
            M_11 += wt_orb * np.outer(avg_B, avg_B)
            if n_harm > 0 and kx > 0.0:
                t_cum = np.cumsum(dt) - 0.5 * dt
                Omega_eff = np.pi / Thalf
                for m in range(1, n_harm + 1):
                    cm = ((dt * vy * np.cos(m * Omega_eff * t_cum)) @ H_vals) / Thalf
                    M_vv_harm += wt_orb * (2.0 * Lambda_n_val(m, Omega_eff)) * np.outer(cm, cm)
    return zg, K_grad, M_mass, M_sech2, M_vv, M_v1, M_11, M_vv_harm, norm_tot


def solve_scalefree_Cstab(Xi_max=20.0, K=56, n_v=30, n_p=30, n_orb=26):
    """Exact scale-free meandering-layer stabilization eigenvalue Lambda_stab & C_stab = sqrt(2)*Lambda_stab."""
    Lc = 1.5
    alpha = np.arcsinh(Xi_max / Lc)
    s_grid = np.linspace(0.0, 1.0, K + 1)
    xg = Lc * np.sinh(alpha * s_grid)
    M = K + 1

    def eval_hats(x_arr):
        out = np.zeros((len(x_arr), M))
        idx = np.searchsorted(xg, x_arr, side="right") - 1
        idx = np.clip(idx, 0, K - 1)
        dx = xg[idx + 1] - xg[idx]
        t = np.clip((x_arr - xg[idx]) / dx, 0.0, 1.0)
        rows = np.arange(len(x_arr))
        mask = x_arr <= Xi_max
        out[rows[mask], idx[mask]] = 1.0 - t[mask]
        out[rows[mask], idx[mask] + 1] = t[mask]
        out[rows[~mask], K] = 1.0
        return out

    K_robin = np.zeros((M, M))
    for e in range(K):
        h = xg[e + 1] - xg[e]
        dNv = [-1.0 / h, 1.0 / h]
        for a in range(2):
            for b in range(2):
                K_robin[e + a, e + b] += 2.0 * h * dNv[a] * dNv[b]
    K_robin[K, K] -= 2.0 / Xi_max

    M_vv = np.zeros((M, M))
    phi_q, w_phi = np.polynomial.legendre.leggauss(n_orb)
    phi_q = 0.25 * np.pi * (phi_q + 1.0); w_phi = 0.25 * np.pi * w_phi; s_phi = np.sin(phi_q)
    th_q, w_th = np.polynomial.legendre.leggauss(n_orb)
    th_q = 0.5 * np.pi * (th_q + 1.0); w_th = 0.5 * np.pi * w_th; c_th = np.cos(th_q)

    vs, wv = np.polynomial.legendre.leggauss(n_v)
    vs = 0.5 * 7.5 * (vs + 1.0); wv = 0.5 * 7.5 * wv
    us, wu = np.polynomial.legendre.leggauss(n_p)
    ys, wy = np.polynomial.legendre.leggauss(n_p)
    ys = 0.5 * Xi_max * (ys + 1.0); wy = 0.5 * Xi_max * wy

    for iv, v in enumerate(vs):
        f0 = (1.0 / (2.0 * np.pi)) * np.exp(-0.5 * v ** 2)
        for iu, u in enumerate(us):
            p = v * u
            xi = np.sqrt(2.0 * (v - p)) * s_phi
            dt = w_phi * np.sqrt(2.0) / np.sqrt((v + p) + (v - p) * (s_phi ** 2))
            Tq = np.sum(dt); vy = p + (v - p) * (s_phi ** 2)
            avg_vyB = ((dt * vy) @ eval_hats(xi)) / Tq
            M_vv += (wv[iv] * wu[iu] * (v * v) * (4.0 * Tq) * f0) * np.outer(avg_vyB, avg_vyB)
        for iy, y in enumerate(ys):
            p = -v - 0.5 * (y ** 2); vy = v * c_th
            xi = np.sqrt(2.0 * (vy - p)); dt = w_th / xi; Thalf = np.sum(dt)
            avg_vyB = ((dt * vy) @ eval_hats(xi)) / Thalf
            M_vv += (wv[iv] * wy[iy] * (v * y) * (4.0 * Thalf) * f0) * np.outer(avg_vyB, avg_vyB)

    lam_stab = brentq(lambda L: float(eigh(K_robin + L * M_vv, eigvals_only=True, subset_by_index=[0, 0])[0]), 0.1, 5.0, xtol=1e-7)
    return lam_stab, np.sqrt(2.0) * lam_stab


print("\n[Check 4.2c] Exact 1D (Bz=0) Bounded-Orbit Bi-Maxwellian Harris-Sheet Kinetic Energy Principle:")
# (1) Recomputed nu_eff^orb(Theta_i, Lz/di0, tau) with exact quasineutrality phi_1 vs naive Eq. (4.9)
print("  (1) Exact n=0 bounded-orbit nu_eff^orb (with exact quasineutrality phi_1) vs. withdrawn naive Eq. (4.9):")
for tau in [1.0, 5.0]:
    beta_i = tau / (1.0 + tau)
    for Lz_di in [1.0, 2.0, 5.0]:
        eps_i = np.sqrt(beta_i / 2.0) / Lz_di
        _, Kg, Mm, Ms2, Mvv, Mv1, M11, _, ntot = build_exact_bounded_orbit_fem(eps_i, Zmax=14.0, K=36, n_v=24, n_p=24, n_orb=22)
        assert abs(ntot - 2.0) < 5e-4, f"Phase-space norm error: {ntot}"
        row_b = f"      tau={tau:.0f}, Lz/di0={Lz_di:.0f} (eps_i={eps_i:.4f}, norm={ntot:.5f}):"
        for Th in [0.8, 1.0, 1.3, 1.6, 2.0]:
            dTh = Th - 1.0
            Q_phi = (1.0 + tau) * Ms2 + dTh * M11 + 1e-12 * Mm
            M_eff = dTh * Mvv - (dTh ** 2) * (Mv1 @ np.linalg.solve(Q_phi, Mv1.T))
            H = Kg - 2.0 * Ms2 - (Lz_di ** 2) * M_eff
            lam0 = float(eigh(0.5 * (H + H.T), Mm, eigvals_only=True, subset_by_index=[0, 0])[0])
            nu_eff = np.sqrt(max(0.0, -lam0))
            if Th == 1.0:
                assert abs(nu_eff - 1.0) < 1e-3
            row_b += f"  Th={Th:.1f}->{nu_eff:.4f}"
        print(row_b)

# (2) Verify n != 0 bounce/gyro harmonics are negligible at small kx*Lz
print("  (2) Exact n != 0 bounce/gyro harmonic shift at Lz/di0=1.0, tau=5.0, Theta_i=1.5:")
eps_h = np.sqrt((5.0 / 6.0) / 2.0) / 1.0
for kx_h in [0.05, 0.20, 1.00, 2.00]:
    _, Kg, Mm, Ms2, Mvv, Mv1, M11, Mvv_h, _ = build_exact_bounded_orbit_fem(
        eps_h, Zmax=12.0, K=30, n_v=22, n_p=22, n_orb=22, n_harm=4, kx=kx_h, Th_harm=1.5
    )
    dTh = 0.5
    Q_phi = 6.0 * Ms2 + dTh * M11 + 1e-12 * Mm
    M_eff0 = dTh * Mvv - (dTh ** 2) * (Mv1 @ np.linalg.solve(Q_phi, Mv1.T))
    H0 = Kg - 2.0 * Ms2 - M_eff0
    Hf = H0 - dTh * Mvv_h
    l0 = float(eigh(0.5 * (H0 + H0.T), Mm, eigvals_only=True, subset_by_index=[0, 0])[0])
    lf = float(eigh(0.5 * (Hf + Hf.T), Mm, eigvals_only=True, subset_by_index=[0, 0])[0])
    rel_h = abs((-lf) - (-l0)) / (-l0)
    assert rel_h < 3e-3
    print(f"      kx*Lz={kx_h:4.2f}: nu_eff^2(n=0)={-l0:.5f}, nu_eff^2(n<=4)={-lf:.5f} (shift {((-lf)-(-l0))/(-l0)*100:+.3f}%)")

# (3) Exact thick-sheet stabilization threshold vs Quest, Karimabadi & Daughton (2010) (0.6*sqrt(pi) = 1.0635)
print("  (3) Exact thick-sheet stabilization law 1 - Theta_i^crit = C_stab*(1 + T_e/T_iperp)*(rho_Li/L_z):")
for tau in [1.0, 5.0]:
    beta_i = tau / (1.0 + tau)
    row_s = f"      tau={tau:.0f}:"
    for Lz_di in [3.0, 6.0, 12.0, 20.0]:
        eps_i = np.sqrt(beta_i / 2.0) / Lz_di
        _, Kg, Mm, Ms2, Mvv, Mv1, M11, _, _ = build_exact_bounded_orbit_fem(eps_i, Zmax=16.0, K=44, n_v=26, n_p=26, n_orb=24, neumann=True)
        def lam_Th(Th):
            dTh = Th - 1.0
            Q_phi = (1.0 + tau) * Ms2 + dTh * M11 + 1e-12 * Mm
            M_eff = dTh * Mvv - (dTh ** 2) * (Mv1 @ np.linalg.solve(Q_phi, Mv1.T))
            H = Kg - 2.0 * Ms2 - (Lz_di ** 2) * M_eff
            return float(eigh(0.5 * (H + H.T), Mm, eigvals_only=True, subset_by_index=[0, 0])[0])
        Th_c = brentq(lam_Th, 0.05, 0.99999, xtol=1e-6)
        rhoLi_Lz = np.sqrt(2.0) * eps_i
        c_val = (1.0 - Th_c) / (rhoLi_Lz * (1.0 + 1.0 / tau))
        row_s += f"  Lz/di={Lz_di:2.0f}->C={c_val:.4f} (Th_c={Th_c:.4f})"
    print(row_s)
lam_sf, C_stab_sf = solve_scalefree_Cstab(Xi_max=20.0, K=56, n_v=30, n_p=30, n_orb=26)
C_quest = 0.6 * np.sqrt(np.pi)
assert abs(C_stab_sf - C_quest) / C_quest < 0.02
print(f"      Exact scale-free limit (eps_i -> 0): Lambda_stab={lam_sf:.6f}, C_stab=sqrt(2)*Lambda_stab={C_stab_sf:.5f} [Quest+2010: 0.6*sqrt(pi)={C_quest:.5f}, diff={(C_stab_sf/C_quest-1)*100:+.2f}%]")
# Check finite-Bz ion demagnetization parameter k_x * rho_{iz,par} = mu * sqrt(2) * eps_i / sqrt(Theta_i)
kx_rho_iz_1 = 2.1979 * np.sqrt(2.0) * np.sqrt((5.0 / 6.0) / 2.0)
kx_rho_iz_2 = 2.1979 * np.sqrt(2.0) * np.sqrt((5.0 / 6.0) / 2.0) / 2.0
print(f"      Finite-Bz Speiser turning check (tau=5, Theta_i=1, mu=2.198): k_x*rho_iz = {kx_rho_iz_1:.2f} (Lz/di0=1), {kx_rho_iz_2:.2f} (Lz/di0=2) [O(1) => full 2D Speiser orbits needed at Bz != 0]")


# ==============================================================================
# PART 5: QUANTITATIVE APPLICATION TABLE FOR BENCHMARK PLASMA SYSTEMS
# ==============================================================================
print("\n" + "=" * 78)
print("PART 5: QUANTITATIVE REGIME CLASSIFICATION FOR BENCHMARK PLASMA SYSTEMS")
print("=" * 78)
S_mrx, L_di_mrx = 200.0, 15.0
di_over_dSP_mrx = np.sqrt(S_mrx) / L_di_mrx
print(f"  MRX (Shi+ 2026, B_g=0, S={S_mrx:.0f}, L/d_i={L_di_mrx:.0f}): d_i/delta_SP = {di_over_dSP_mrx:.2f} (~1: Cassak-Shi direct Hall onset; S < S_c~1e4)")

systems = [
    ("FLARE (Ji+ 2022, guide-field)",    1.0e5,  1.0e2,  6.0e3,  1.0, 1e-7),
    ("Tokamak Sawtooth (JET/ITER-like)", 1.0e8,  3.0e2,  3.0e4,  1.0, 1e-8),
    ("Solar Corona (Cassak+05 / Pucci)", 1.0e13, 1.0e7,  4.0e8,  1.0, 1e-10),
    ("Solar Corona (stronger guide B)",  1.0e14, 1.0e6,  1.0e8,  1.0, 1e-10),
    ("Earth Magnetotail (guide-field)",  1.0e16, 2.0e2,  1.0e4,  1.0, 1e-8),
]
for name, S_L, L_rhot, L_de, tau, eps in systems:
    rhot_L = 1.0 / L_rhot
    de_L = 1.0 / L_de
    a_RMHD_it = (0.6235 ** (2.0 / 3.0)) * (S_L ** (-1.0 / 3.0))
    a_SC_it = (C_SC_PEAK ** 0.5) * (rhot_L ** (1.0 / 3.0)) * (S_L ** (-1.0 / 6.0))
    a_CL_it = (C_CL_PEAK ** (1.0 / 3.0)) * ((de_L * rhot_L) ** (1.0 / 3.0))
    if S_L < L_rhot ** 2:
        a_c_stat = a_RMHD_it; reg_stat = "RMHD-IT"
    elif S_L < L_de ** 2:
        a_c_stat = a_SC_it; reg_stat = "Semi-Coll-IT" if a_c_stat > rhot_L else "Direct-Kinetic"
    else:
        a_c_stat = a_CL_it; reg_stat = "Coll-less-IT" if a_c_stat > rhot_L else "Direct-Kinetic"
    a_d, k_d, g_d = integrate_advection_pde(S_L, rhot_L, de_L, tau, eps, n_k=24)
    d_eta = (g_d * S_L) ** (-0.5)
    d_eff = np.hypot(de_L, d_eta)
    din = np.sqrt((a_d * g_d / k_d) * d_eff)
    if a_d <= rhot_L:
        reg_dyn = "Direct-Kinetic"
    elif din >= rhot_L:
        reg_dyn = "RMHD-Dyn"
    elif de_L < d_eta:
        reg_dyn = "Semi-Coll-Dyn"
    else:
        reg_dyn = "Coll-less-Dyn"
    print(
        f"  {name:34s} | stat: {a_c_stat:.2e} ({reg_stat:12s}) "
        f"| dyn: a_d/L={a_d:.2e}, a_d/rhot={a_d*L_rhot:5.1f}, rhot/din={rhot_L/din:5.1f}, de/d_eta={de_L/d_eta:5.2f} -> {reg_dyn}"
    )

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED CLEANLY in {elapsed:.1f}s!")
print("=" * 78)
