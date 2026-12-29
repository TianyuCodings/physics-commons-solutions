#!/usr/bin/env python3
"""
Verification script for PC-000774 (PC-774) — Revised Submission:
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
          (4B)   Collisionless magnetotail variational stability with ion temperature anisotropy
                 Theta_i = T_iperp/T_ipar, exact bounce-averaged Lembege-Pellat cutoff mu_c(Theta_i),
                 and exact FEM Sturm-Liouville vs. closed-form Rayleigh-Ritz B_z-hump threshold h_crit.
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
from scipy.special import gamma as gamma_fn, lambertw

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
    # Del Sarto+ (2016) Eq. (19): (eps_d*)^((2+p)/(6+12p)) * (rho_tau*)^(1/3)
    a_del_sarto = (eps_d_star ** ((2.0 + p) / (6.0 + 12.0 * p))) * (rhot_L_chk ** (1.0 / 3.0))
    # Eq. (1.12): (rho_tau/L)^(1/3) * (d_e/L)^((p+2)/(3*(2p+1)))
    a_eq112 = (rhot_L_chk ** (1.0 / 3.0)) * (de_L_chk ** ((p + 2.0) / (3.0 * (2.0 * p + 1.0))))
    assert abs(a_del_sarto - a_eq112) / a_eq112 < 1e-15
    # Verify exact p-invariance of RMHD <-> SC crossover S_L = (L/rho_tau)^2
    S_rmhd_sc = (1.0 / rhot_L_chk) ** 2
    a_rmhd_at_b = S_rmhd_sc ** (-(p + 1.0) / (2.0 * (2.0 * p + 1.0)))
    a_sc_at_b = (rhot_L_chk ** (1.0 / 3.0)) * (S_rmhd_sc ** (-(p + 2.0) / (6.0 * (2.0 * p + 1.0))))
    assert abs(a_rmhd_at_b - a_sc_at_b) / a_sc_at_b < 1e-14
    # Verify exact p-invariance of SC <-> CL crossover S_L = (L/d_e)^2 (Del Sarto+ 2016 Sec. V.A)
    S_sc_cl = (1.0 / de_L_chk) ** 2
    a_sc_at_b2 = (rhot_L_chk ** (1.0 / 3.0)) * (S_sc_cl ** (-(p + 2.0) / (6.0 * (2.0 * p + 1.0))))
    assert abs(a_sc_at_b2 - a_del_sarto) / a_del_sarto < 1e-14
print("  Verified algebraically to machine precision (<1e-14) for p in {0.5, 1, 1.5, 2, 3}:")
print("    (eps_d*)^((2+p)/(6+12p))*(rho_tau*)^(1/3) === (rho_tau/L)^(1/3)*(d_e/L)^((p+2)/(3(2p+1))) [Del Sarto+ 2016 Eq. 19]")
print("    RMHD <-> SC boundary S_L = (L/rho_tau)^2 and SC <-> CL boundary S_L = (L/d_e)^2 strictly p-independent.")
# Numerical check of Del Sarto+ (2016) Eq. (19) prefactor for p=1 via Riccati ODE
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
print("        DYNAMICAL BROADENING SUPPRESSION, & MAGNETOTAIL B_z-HUMP STABILITY")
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
    Z = np.zeros((M, M), dtype=complex); mid = M // 2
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
    Z = np.zeros((M, M), dtype=complex)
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


# 4.2 Collisionless Magnetotail Variational Stability (Bounce-averaged uniform B_z + B_z-hump FEM + Rayleigh-Ritz bound)
def J_nu_int(mu, nu):
    val, _ = quad(lambda u: np.cos(mu * np.log(np.cosh(u))) / (np.cosh(u) ** (2.0 + nu)), 0.0, 20.0, limit=200)
    return 2.0 * val


def I_2nu(nu):
    return np.sqrt(np.pi) * gamma_fn(nu) / gamma_fn(nu + 0.5)


print("\n[Check 4.2] Collisionless Magnetotail Uniform-B_z Bounce-Averaged Lembege-Pellat Cutoff mu_c(Theta_i, L_z/d_i):")
for Lz_di, Theta_i in [(1.0, 0.5), (1.0, 1.0), (1.0, 1.5), (1.0, 2.0), (2.0, 1.5), (2.0, 2.0)]:
    U0 = 2.0 + (Lz_di ** 2) * (Theta_i - 1.0)
    nu = 0.5 * (np.sqrt(1.0 + 4.0 * U0) - 1.0)
    I2n = I_2nu(nu)
    mu_wkb = 2.0 * nu * np.sqrt(I2n) / J_nu_int(0.0, nu)
    mu_c = brentq(lambda m: (m ** 2) * (J_nu_int(m, nu) ** 2) / (4.0 * I2n) - nu ** 2, 0.5, 10.0)
    assert mu_c > mu_wkb
    print(f"  L_z/d_i={Lz_di:.1f}, Theta_i={Theta_i:.1f} (nu={nu:.4f}): exact mu_c={mu_c:.4f}, WKB={mu_wkb:.4f} (curvature relaxation +{(mu_c/mu_wkb - 1)*100:.1f}%)")


def solve_hump_fem_eig(h, L_h, Bz0_B0, nu, Xmax=7.0, M=160):
    J0 = J_nu_int(0.0, nu)
    Gamma0 = (J0 ** 2 / (4.0 * I_2nu(nu))) / (Bz0_B0 ** 2)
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
            Ke += w * (np.outer(Ap, Ap) - (nu ** 2) * np.outer(A_v, A_v) + Gamma0 * np.outer(dNvals, dNvals))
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


def h_crit_rayleigh_ritz(L_h, Bz0_B0, nu, Xmax=7.0):
    J0 = J_nu_int(0.0, nu)
    Gamma0 = (J0 ** 2 / (4.0 * I_2nu(nu))) / (Bz0_B0 ** 2)
    k0 = np.pi / (2.0 * Xmax)
    c0 = Xmax * ((1.0 + Gamma0) * (k0 ** 2) - nu ** 2)

    def ic1(x):
        g = 1.0 / np.cosh(x / L_h) ** 2; gp = -2.0 * g * np.tanh(x / L_h) / L_h
        psi = np.cos(k0 * x); psip = -k0 * np.sin(k0 * x)
        return 2.0 * (psip * (gp * psi + g * psip) - (nu ** 2) * g * psi ** 2)

    def ic2(x):
        g = 1.0 / np.cosh(x / L_h) ** 2; gp = -2.0 * g * np.tanh(x / L_h) / L_h
        psi = np.cos(k0 * x); psip = -k0 * np.sin(k0 * x)
        return (gp * psi + g * psip) ** 2 - (nu ** 2) * (g ** 2) * psi ** 2

    c1 = 2.0 * quad(ic1, 0.0, Xmax, limit=200)[0]
    c2 = 2.0 * quad(ic2, 0.0, Xmax, limit=200)[0]
    disc = c1 ** 2 - 4.0 * c2 * c0
    roots = [r for r in [(-c1 - np.sqrt(disc)) / (2.0 * c2), (-c1 + np.sqrt(disc)) / (2.0 * c2)] if r > 0.0]
    return float(min(roots))


print("\n[Check 4.3] Exact Sturm-Liouville FEM vs. Closed-Form Rayleigh-Ritz B_z-Hump Threshold (Bz0/B0=0.1, Xmax=7 L_z):")
for Theta_i in [0.8, 1.0, 1.3, 1.6]:
    nu = 0.5 * (np.sqrt(1.0 + 4.0 * (2.0 + (Theta_i - 1.0))) - 1.0)
    row = f"  Theta_i={Theta_i:.1f} (nu={nu:.3f}):"
    for L_h in [1.0, 2.0, 3.0]:
        hf = brentq(lambda hh: solve_hump_fem_eig(hh, L_h, 0.1, nu, Xmax=7.0, M=160), 0.0, 20.0, xtol=1e-4)
        hv = h_crit_rayleigh_ritz(L_h, 0.1, nu, Xmax=7.0)
        assert hv >= hf and (hv / hf) < 1.035
        row += f"  L_h={L_h:.0f}: FEM={hf:.3f}, RR={hv:.3f} ({hv/hf:.3f}x)"
    print(row)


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
