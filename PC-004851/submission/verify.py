#!/usr/bin/env python3
"""
Offline numerical and analytical verification suite for PC-004851 (PC-4851):
Self-consistent multiscale reconnection across collisional fluid global scales
and collisionless kinetic local scales in solar flares.

Uses Python 3 stdlib + numpy + scipy ONLY (no network calls).
Verifies five core blocks:
  1. Coronal scale-hierarchy identities and critical-beta Dreicer/kinetic
     ordering across 6 published coronal/solar-flare parameter benchmarks.
  2. 4th-order KREHM/two-fluid spectral tearing eigenvalue solver (stretched
     Chebyshev collocation + asymptotic Robin BCs) vs. depressed cubic,
     asymptotic prefactors across Regimes I-IV (confirming Del Sarto et al.
     2016's inertial peak ~0.39 and proving c_IV = c_I^2), exact 2D-to-1D
     ideal-tearing reduction theorem at S_eff = S/(1 + P_de^2), and full 2D
     verification of the parameter-free composite ideal-tearing law vs.
     piecewise asymptotic limits across all 4 corners, all 4 boundaries, and
     the quadruple point (P_sc, P_de) = (1, 1) at S = 1e8, 1e10, 1e12.
  3. Thermally coupled dynamic thinning (Spitzer resistivity + flux-limited
     Braginskii parallel conduction) + 4-regime Fourier characteristic advection
     (generalizing Huang-Comisso-Bhattacharjee 2017 & Stanier et al. 2019), plus
     an apple-to-apple comparison of 4-regime collisional-kinetic vs. pure
     resistive-MHD (rho_s = d_e = 0 in regime_IT_params) Tenerani & Shibata
     recursive cascades under the SAME kinetic/super-Dreicer switch-on stopping
     criterion across all 6 Check-1 coronal benchmarks (showing identical Tenerani
     generation counts [2,3,3,2,2,2] with 4.5x-3.8e3x faster summed Alfven
     collapse times, and Shibata counts [3,4,5,6,5,5] vs. [3,4,3,3,3,3] in pure
     MHD), alongside the separate S_n <= 1e4 MHD stopping rule for clarity.
  4. Steady-state energy-conserving Collisional-Fermi Fokker-Planck solver
     (conservative log-energy Chang-Cooper discretization with Q_coll(T_th)=0):
     conservation, collisionless incomplete-gamma limit, two-term Kramers-Fermi
     barrier expansion, single-scale collisional obstruction, sensitivity to
     (r_i/L, R_kin), and comparison vs. Yin, Drake & Swisdak (2024,
     arXiv:2407.10933 Table 3): both direct zero-parameter evaluation at the
     paper's stated initial temperature T_0,e = 0.0625 m_i C_A0^2 (18-23% low
     due to omitted macroscale E_par heating) and 1-parameter effective-T_in,e
     fit consistency across guide fields.
  5. 1+1D multiscale inverse-cascade Collisional-Fermi Fokker-Planck PDE along
     self-similar plasmoid coalescence r(tau) = r_0 exp(tau), proving the sharp
     escape-vs-recapture bifurcation at b_g^crit = 1 and verifying grid
     convergence + scale-invariant mesoscale injection (L_sub <= L_CF).
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import time
import numpy as np
from scipy.linalg import eig
from scipy.optimize import minimize_scalar, brentq
from scipy.integrate import solve_ivp, quad
from scipy.special import erf, gammainc, gamma as Gamma
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve

# ------------------------------------------------------------------------------
# Physical constants (CGS)
# ------------------------------------------------------------------------------
E_CHG = 4.80320425e-10       # statC
M_E = 9.1093837e-28          # g
M_P = 1.67262192e-24         # g
C_LIGHT = 2.99792458e10      # cm/s
K_B = 1.380649e-16           # erg/K
EV_ERG = 1.602176634e-12     # erg/eV

C_DE_S_EXACT = (Gamma(0.25) / (np.pi * Gamma(0.75))) ** 2  # Porcelli pure-de small-Delta' constant
C_I_ASYMP = 0.623491          # High-Sa Harris-sheet MHD peak prefactor (c_I^2 = 0.38874 = c_IV)
C_I_IT = C_I_ASYMP ** (2.0 / 3.0)       # 0.72983 (exact asymptotic Regime I & IV ideal-tearing prefactor)
C_II_IT = (2.0 / np.pi) ** (1.0 / 3.0)  # 0.86025 (exact asymptotic Regime II & III ideal-tearing prefactor)

CORONAL_BENCHMARKS = [
    ("Pucci+17 Corona (1 MK, 100G, bg=1.0)",        2e9, 1e9,  100.0, 1.0,  1.0e6),
    ("Uzdensky+16 Pre-Flare (1 MK, 100G, bg=0.3)",  1e9, 1e10, 100.0, 0.3,  1.0e6),
    ("Ji+11 Corona (200 eV, BR=20G, bg=10)",        1e9, 1e9,  20.0,  10.0, 200.0 * EV_ERG / K_B),
    ("Da+26 Hot-Onset (12 MK, 60G, bg=0.8)",        1e9, 1e10, 60.0,  0.8,  1.2e7),
    ("Yin+24/Arnold+21 Core (20 MK, 60G, bg=0.25)", 1e9, 1e10, 60.0,  0.25, 2.0e7),
    ("X8.2 Sept 10 2017 (2.5 keV, 50G, bg=0.3)",    1e9, 1e10, 50.0,  0.3,  2500.0 * EV_ERG / K_B),
]


# ==============================================================================
# BLOCK 1: Coronal Scale Hierarchy & Critical-Beta Ordering Identities
# ==============================================================================
def coronal_plasma(L, n, B0, bg, T_K):
    T_erg = K_B * T_K
    T_eV = T_erg / EV_ERG
    VA = B0 / np.sqrt(4.0 * np.pi * n * M_P)
    tau_A = L / VA
    lnL = max(10.0, 24.0 - np.log(np.sqrt(n) / max(T_eV, 1.0)))
    tau_e = 3.0 * np.sqrt(M_E) * (T_erg ** 1.5) / (
        4.0 * np.sqrt(2.0 * np.pi) * n * (E_CHG ** 4) * lnL
    )
    nu_ei = 1.0 / tau_e
    vTe = np.sqrt(2.0 * T_erg / M_E)
    lam_mfp = vTe * tau_e
    Kn = lam_mfp / L
    di = C_LIGHT / np.sqrt(4.0 * np.pi * n * (E_CHG ** 2) / M_P)
    de = C_LIGHT / np.sqrt(4.0 * np.pi * n * (E_CHG ** 2) / M_E)
    beta_e = 8.0 * np.pi * n * T_erg / (B0 ** 2)
    rho_s = di * np.sqrt(beta_e / 2.0) / np.sqrt(1.0 + bg ** 2)
    a_D = 0.51 * de / np.sqrt(beta_e / 2.0)
    D_eta = 0.51 * (de ** 2) * nu_ei
    S = L * VA / D_eta
    chi_par = (3.16 / 1.5) * (T_erg * tau_e / M_E)
    Pe_par = L * VA / chi_par
    P_sc = (rho_s / L) * (S ** 0.5)
    P_de = (de / L) * (S ** 0.5)
    P_h = (di / L) * (S ** 0.5)
    miVA2_keV = (M_P * VA ** 2) / (1e3 * EV_ERG)
    return dict(
        L=L, n=n, B0=B0, bg=bg, T_K=T_K, T_eV=T_eV, lnL=lnL, VA=VA, tau_A=tau_A,
        tau_e=tau_e, nu_ei=nu_ei, vTe=vTe, lam_mfp=lam_mfp, Kn=Kn,
        di=di, de=de, beta_e=beta_e, rho_s=rho_s, a_D=a_D, D_eta=D_eta,
        S=S, Pe_par=Pe_par, P_sc=P_sc, P_de=P_de, P_h=P_h, miVA2_keV=miVA2_keV
    )


def verify_block1():
    print("=" * 84)
    print("CHECK 1: Coronal Scale Hierarchy & Critical-Beta Dreicer/Kinetic Ordering")
    print("=" * 84)
    max_id_err = 0.0
    max_pde_err = 0.0
    max_beta_err = 0.0
    print(f"{'Benchmark':44s} | {'S':>8} | {'Kn':>8} | {'beta_e':>8} | {'a_D/rho_s':>9} | {'P_sc':>6} | {'P_de':>6} | {'Order'}")
    for name, L, n, B0, bg, T_K in CORONAL_BENCHMARKS:
        p = coronal_plasma(L, n, B0, bg, T_K)
        S_id = (1.0 / (0.51 * np.sqrt(p["beta_e"]))) * np.sqrt(M_P / M_E) * ((L / p["di"]) ** 2) * p["Kn"]
        max_id_err = max(max_id_err, abs(p["S"] - S_id) / p["S"])
        Pde_sq_id = 1.0 / (0.51 * p["nu_ei"] * p["tau_A"])
        max_pde_err = max(max_pde_err, abs(p["P_de"] ** 2 - Pde_sq_id) / Pde_sq_id)
        beta_D_rhos = 1.02 * np.sqrt((M_E / M_P) * (1.0 + bg ** 2))
        max_beta_err = max(max_beta_err, abs((p["a_D"] / p["rho_s"]) - (beta_D_rhos / p["beta_e"])) / (p["a_D"] / p["rho_s"]))
        order = "a_D>rho_s" if p["a_D"] > p["rho_s"] else "rho_s>a_D"
        print(f"{name:44s} | {p['S']:8.2e} | {p['Kn']:8.2e} | {p['beta_e']:8.2e} | {p['a_D']/p['rho_s']:9.3f} | {p['P_sc']:6.3f} | {p['P_de']:6.3f} | {order}")

    beta_D_rhos_0 = 1.02 * np.sqrt(M_E / M_P)
    beta_D_i = 2.0 * (0.51 ** 2) * (M_E / M_P)
    beta_s_e_0 = 2.0 * (M_E / M_P)
    print(f"Exact critical betas (bg=0): beta_e*(a_D=rho_s)={beta_D_rhos_0:.5f}, beta_e*(a_D=d_i)={beta_D_i:.3e}, beta_e*(rho_s=d_e)={beta_s_e_0:.3e}")
    print(f"Max relative errors: S_identity={max_id_err:.2e}, P_de_identity={max_pde_err:.2e}, beta_D_identity={max_beta_err:.2e}")
    assert max_id_err < 1e-13
    assert max_pde_err < 1e-13
    assert max_beta_err < 1e-13
    print("CHECK 1 PASSED.\n")


# ==============================================================================
# BLOCK 2: 4th-Order KREHM/Two-Fluid Spectral Tearing Eigenvalue Solver,
#          2D-to-1D Reduction Theorem & Smooth Composite Ideal-Tearing Law
# ==============================================================================
def cheb_diff(N):
    j = np.arange(N + 1)
    t = np.cos(np.pi * j / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c = c * ((-1.0) ** j)
    X = np.tile(t[:, None], (1, N + 1))
    dX = X - X.T
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
    D = D - np.diag(np.sum(D, axis=1))
    return t, D


def build_stretched_ops(N, x0, Xmax):
    smax = np.arcsinh(Xmax / x0)
    t, Dt = cheb_diff(N)
    s = 0.5 * smax * (1.0 - t)
    Ds = -(2.0 / smax) * Dt
    x = x0 * np.sinh(s)
    dx_ds = x0 * np.cosh(s)
    d2x_ds2 = x0 * np.sinh(s)
    Dx = (1.0 / dx_ds)[:, None] * Ds
    D2x = (1.0 / (dx_ds ** 2))[:, None] * (Ds @ Ds) - (d2x_ds2 / (dx_ds ** 3))[:, None] * Ds
    return x, Dx, D2x


def solve_tearing_ode(Sa, k, rhos=0.0, de=0.0, N=72, x0=None, Xmax=10.0):
    if x0 is None:
        scales = []
        if Sa < 1e20:
            scales.append(Sa ** (-0.25))
            if rhos > 0:
                scales.append(0.5 * (rhos ** (-1.0 / 3.0)) * (Sa ** (-1.0 / 3.0)))
        if de > 0:
            scales.append(0.5 * de)
        x0 = max(min(scales) if scales else 1e-3, 1e-6)
    x, Dx, D2x = build_stretched_ops(N, x0, Xmax)
    M = N - 1
    B_even = np.array([[Dx[0, 0], Dx[0, N]], [Dx[N, 0], Dx[N, N] + k]])
    R_even = -np.vstack([Dx[0, 1:N], Dx[N, 1:N]])
    C_even = np.linalg.solve(B_even, R_even)
    D2_even = D2x[1:N, 1:N] + np.outer(D2x[1:N, 0], C_even[0]) + np.outer(D2x[1:N, N], C_even[1])
    cN_odd = -Dx[N, 1:N] / (Dx[N, N] + k)
    D2_odd = D2x[1:N, 1:N] + np.outer(D2x[1:N, N], cN_odd)
    I_M = np.eye(M)
    L_even = D2_even - (k ** 2) * I_M
    L_odd = D2_odd - (k ** 2) * I_M
    xg = x[1:N]
    F = np.tanh(xg)
    Fpp = -2.0 * np.tanh(xg) / (np.cosh(xg) ** 2)
    W = (F[:, None] * L_even) - np.diag(Fpp)
    Linv_W = np.linalg.solve(L_odd, W)
    A0 = +(k ** 2) * (F[:, None] * (Linv_W - (rhos ** 2) * W))
    A1 = -(1.0 / Sa) * L_even
    A2 = I_M - (de ** 2) * L_even
    Z = np.zeros((M, M))
    LHS = np.block([[Z, I_M], [-A0, -A1]])
    RHS = np.block([[I_M, Z], [Z, A2]])
    vals = eig(LHS, RHS, right=False)
    rp = vals[(np.abs(vals.imag) < 1e-6 * np.maximum(np.abs(vals.real), 1e-12)) & (vals.real > 0) & np.isfinite(vals.real)]
    return float(np.max(rp.real)) if len(rp) > 0 else 0.0


def solve_depressed_cubic_sc_cl(Sa, k, rhos, de):
    """Unique positive root of g^3 - (C_k * de)^2 g - C_k^2 / Sa = 0, C_k = (2/pi)*rhos*(1-k^2)."""
    Ck = (2.0 / np.pi) * rhos * (1.0 - k ** 2)
    pc = (Ck * de) ** 2
    qc = (Ck ** 2) / Sa if Sa < 1e25 else 0.0
    if qc == 0.0:
        return float(np.sqrt(pc))
    if pc == 0.0:
        return float(qc ** (1.0 / 3.0))
    disc = (0.5 * qc) ** 2 - (pc / 3.0) ** 3
    if disc >= 0.0:
        s = np.sqrt(disc)
        return float(np.cbrt(0.5 * qc + s) + np.cbrt(0.5 * qc - s))
    r_c = 2.0 * np.sqrt(pc / 3.0)
    ang = np.arccos(np.clip(3.0 * qc / (pc * r_c), -1.0, 1.0)) / 3.0
    return float(r_c * np.cos(ang))


def gamma_4reg_uniform(Sa, k, rhos, de):
    if k <= 0.0 or k >= 1.0:
        return 0.0
    omk2 = 1.0 - k ** 2
    g_mhd_s = 0.953 * (Sa ** (-0.6)) * (k ** (-0.4)) * (omk2 ** 0.8) if Sa < 1e25 else 0.0
    g_mhd_l = (Sa ** (-1.0 / 3.0)) * (k ** (2.0 / 3.0)) if Sa < 1e25 else 0.0
    g_mhd = (g_mhd_s * g_mhd_l) / ((g_mhd_s ** 1.5 + g_mhd_l ** 1.5) ** (1.0 / 1.5)) if g_mhd_s > 0 else 0.0

    g_de_s = C_DE_S_EXACT * (omk2 ** 2 / k) * (de ** 3) if de > 0 else 0.0
    g_de_l = k * de if de > 0 else 0.0
    g_de = (g_de_s * g_de_l) / ((g_de_s ** 1.5 + g_de_l ** 1.5) ** (1.0 / 1.5)) if de > 0 else 0.0

    g_rhos = 0.0
    if rhos > 0:
        g_sc_s = solve_depressed_cubic_sc_cl(Sa, k, rhos, de)
        g_l_sc = (k ** (6.0 / 7.0)) * (rhos ** (4.0 / 7.0)) * (Sa ** (-1.0 / 7.0)) if Sa < 1e25 else 0.0
        g_l_cl = k * (rhos ** (2.0 / 3.0)) * (de ** (1.0 / 3.0)) if de > 0 else 0.0
        g_sc_l = (g_l_sc ** 2 + g_l_cl ** 2) ** 0.5
        g_rhos = (g_sc_s * g_sc_l) / ((g_sc_s ** 1.5 + g_sc_l ** 1.5) ** (1.0 / 1.5)) if g_sc_l > 0 else 0.0
    return float((g_mhd ** 2 + g_de ** 2 + g_rhos ** 2) ** 0.5)


def eps_IT_composite(S, P_sc, P_de):
    """Parameter-free smooth composite ideal-tearing aspect ratio obeying exact 2D->1D reduction."""
    return float(
        (S ** (-1.0 / 3.0))
        * (((C_I_ASYMP ** 4) * ((1.0 + P_de ** 2) ** 2) + (4.0 / (np.pi ** 2)) * (P_sc ** 2) * (1.0 + P_de ** 2)) ** (1.0 / 6.0))
    )


def eps_IT_piecewise(S, P_sc, P_de):
    """Asymptotic four-quadrant ideal-tearing limits (discontinuous by 17.9% across I/II and III/IV)."""
    if P_sc <= 1.0 and P_de <= 1.0:
        return float(C_I_IT * (S ** (-1.0 / 3.0)))
    if P_sc > 1.0 and P_de <= 1.0:
        return float(C_II_IT * (P_sc ** (1.0 / 3.0)) * (S ** (-1.0 / 3.0)))
    if P_sc > P_de and P_de > 1.0:
        return float(C_II_IT * ((P_sc * P_de) ** (1.0 / 3.0)) * (S ** (-1.0 / 3.0)))
    return float(C_I_IT * (P_de ** (2.0 / 3.0)) * (S ** (-1.0 / 3.0)))


def max_gamma_tauA_ode(eps, S, P_sc, P_de, N=68, k_guess=None):
    """Return (max_k gamma(k)*tau_A, k_m*a) from the full 4th-order spectral eigenvalue solver."""
    Sa = eps * S
    rhos = (P_sc * (S ** -0.5)) / eps
    de = (P_de * (S ** -0.5)) / eps
    if k_guess is None:
        S_eff = S / (1.0 + P_de ** 2)
        km_1 = 1.3596 * ((eps * S_eff) ** -0.25)
        km_2 = 5.0 * ((max(rhos, 1e-12)) ** (1.0 / 9.0)) * ((eps * S_eff) ** (-2.0 / 9.0)) if rhos > 0 else km_1
        lo = max(1e-4, min(km_1, km_2) * 0.2)
        hi = min(0.8, max(km_1, km_2) * 3.0)
    else:
        lo = max(1e-4, k_guess * 0.7)
        hi = min(0.8, k_guess * 1.4)
    res = minimize_scalar(
        lambda lk: -solve_tearing_ode(Sa, np.exp(lk), rhos=rhos, de=de, N=N),
        bounds=(np.log(lo), np.log(hi)),
        method="bounded",
        options={"xatol": 2e-3}
    )
    return (-res.fun) / eps, float(np.exp(res.x))


def solve_eps_IT_ode(S, P_sc, P_de, N=68):
    """Solve max_k gamma(k)*tau_A = 1 directly from the 4th-order spectral ODE via secant iteration."""
    le0 = np.log(eps_IT_composite(S, P_sc, P_de))
    g0, km = max_gamma_tauA_ode(np.exp(le0), S, P_sc, P_de, N=N)
    f0 = np.log(g0)
    le1 = le0 + f0 / 2.0
    g1 = g0
    for _ in range(5):
        g1, km = max_gamma_tauA_ode(np.exp(le1), S, P_sc, P_de, N=N, k_guess=km)
        f1 = np.log(g1)
        if abs(f1) < 1e-4:
            return float(np.exp(le1)), km, float(g1)
        slope = (f1 - f0) / (le1 - le0)
        le0, f0 = le1, f1
        le1 = le1 - f1 / slope
    return float(np.exp(le1)), km, float(g1)


def verify_block2():
    print("=" * 84)
    print("CHECK 2: 4th-Order KREHM/Two-Fluid Spectral ODE, 2D->1D Reduction & Composite Law")
    print("=" * 84)
    # 2a. Asymptotic limits & spectral convergence
    km_I_th = 1.358 * (1e8 ** (-0.25))
    gm_I_th = 0.623 * (1e8 ** (-0.5))
    res_I = minimize_scalar(lambda lk: -solve_tearing_ode(1e8, np.exp(lk), 0.0, 0.0, N=72),
                            bounds=(np.log(0.5 * km_I_th), np.log(2.0 * km_I_th)), method="bounded")
    kI, gI = np.exp(res_I.x), -res_I.fun
    gI_92 = solve_tearing_ode(1e8, kI, 0.0, 0.0, N=92)
    err_I = abs(gI / gm_I_th - 1.0)
    conv_I = abs(gI - gI_92) / gI
    print(f"  Regime I  (MHD, Sa=1e8):         g_ode={gI:.6e} vs 0.623*Sa^-1/2={gm_I_th:.6e} (err={100*err_I:.3f}%, N72/92={conv_I:.2e})")
    assert err_I < 0.003 and conv_I < 1e-6

    # High-Sa asymptotic constant c_I -> c_I^2 = c_IV
    km_I12 = 1.3596 * (1e12 ** (-0.25))
    res_I12 = minimize_scalar(lambda lk: -solve_tearing_ode(1e12, np.exp(lk), 0.0, 0.0, N=88),
                              bounds=(np.log(0.8 * km_I12), np.log(1.2 * km_I12)),
                              method="bounded", options={"xatol": 1e-6})
    kI12, gI12 = np.exp(res_I12.x), -res_I12.fun
    cI_12 = gI12 * (1e12 ** 0.5)
    ckI_12 = kI12 * (1e12 ** 0.25)

    # Regime II (SC rhos)
    gm_II_th = ((2.0 / np.pi) ** (2.0 / 3.0)) * (0.10 ** (2.0 / 3.0)) * (1e9 ** (-1.0 / 3.0))
    res_II = minimize_scalar(lambda lk: -solve_tearing_ode(1e9, np.exp(lk), 0.10, 0.0, N=76),
                             bounds=(np.log(0.01), np.log(0.20)), method="bounded")
    kII = np.exp(res_II.x)
    gII = solve_tearing_ode(1e9, kII, 0.10, 0.0, N=80)
    gII_100 = solve_tearing_ode(1e9, kII, 0.10, 0.0, N=100)
    err_II = abs(gII / gm_II_th - 1.0)
    conv_II = abs(gII - gII_100) / gII
    print(f"  Regime II (SC, Sa=1e9, rs=0.1):  g_ode={gII:.6e} vs (2/pi)^(2/3)={gm_II_th:.6e} (err={100*err_II:.3f}%, N80/100={conv_II:.2e})")
    assert err_II < 0.015 and conv_II < 1e-4

    # Regime II <-> III Transition (gamma ~ nu_ei*): depressed cubic
    res_II_III = minimize_scalar(lambda lk: -solve_tearing_ode(1e8, np.exp(lk), 0.10, 0.005, N=76),
                                 bounds=(np.log(0.03), np.log(0.25)), method="bounded")
    k23, g23 = np.exp(res_II_III.x), -res_II_III.fun
    g23_cubic = solve_depressed_cubic_sc_cl(1e8, k23, 0.10, 0.005)
    g23_uni = gamma_4reg_uniform(1e8, k23, 0.10, 0.005)
    err_23 = abs(g23_uni / g23 - 1.0)
    print(f"  II<->III  (Sa=1e8,rs=0.1,de=5m): g_ode={g23:.6e}, cubic={g23_cubic:.6e}, uniform={g23_uni:.6e} (err={100*err_23:.3f}%)")
    assert err_23 < 0.015

    # Regime III (CL rhos+de)
    gm_III_th = (2.0 / np.pi) * 0.002 * 0.10
    res_III = minimize_scalar(lambda lk: -solve_tearing_ode(1e30, np.exp(lk), 0.10, 0.002, N=80, x0=0.0006),
                              bounds=(np.log(0.02), np.log(0.20)), method="bounded")
    kIII = np.exp(res_III.x)
    gIII = solve_tearing_ode(1e30, kIII, 0.10, 0.002, N=84, x0=0.0006)
    gIII_100 = solve_tearing_ode(1e30, kIII, 0.10, 0.002, N=100, x0=0.0006)
    err_III = abs(gIII / gm_III_th - 1.0)
    conv_III = abs(gIII - gIII_100) / gIII
    kIII_ratio = kIII / ((0.002 ** (1.0 / 3.0)) * (0.10 ** (1.0 / 6.0)))
    print(f"  Regime III(CL, rs=0.1, de=0.002):g_ode={gIII:.6e} vs (2/pi)*de*rs={gm_III_th:.6e} (err={100*err_III:.3f}%, km/(de^1/3 rs^1/6)={kIII_ratio:.3f}, N84/100={conv_III:.2e})")
    assert err_III < 0.015 and conv_III < 5e-5

    # Regime IV (CL pure de, recovering Del Sarto et al. 2016 ~0.39 and verifying c_IV = c_I^2)
    res_IV = minimize_scalar(lambda lk: -solve_tearing_ode(1e30, np.exp(lk), 0.0, 0.005, N=76),
                             bounds=(np.log(0.002), np.log(0.015)), method="bounded")
    kIV, gIV = np.exp(res_IV.x), -res_IV.fun
    cIV = gIV / (0.005 ** 2)
    ckIV = kIV / 0.005
    gIV_small = solve_tearing_ode(1e30, 0.10, 0.0, 0.005, N=76)
    gIV_porcelli = C_DE_S_EXACT * (((1.0 - 0.10 ** 2) ** 2) / 0.10) * (0.005 ** 3)
    err_IV_small = abs(gIV_small / gIV_porcelli - 1.0)
    print(f"  Regime IV (pure de=0.005):       c_IV=g_m/de^2={cIV:.5f} (vs c_I^2={cI_12**2:.5f}, Del Sarto+16 ~0.39), k_m/de={ckIV:.4f} (vs ckI*sqrt(cI)={ckI_12*np.sqrt(cI_12):.4f}) | small-D' err={100*err_IV_small:.3f}%")
    assert abs(cIV - cI_12 ** 2) / cIV < 0.002 and err_IV_small < 0.006

    # 2b. Verify Exact 2D-to-1D Ideal-Tearing Reduction Theorem in full 4th-order spectral BVP
    print("\n  Exact 2D-to-1D Ideal-Tearing Reduction Theorem (fixed S_eff=1e8, x=P_sc/sqrt(1+P_de^2)=1/sqrt(2)):")
    S_eff_fix = 1e8
    x_fix = 1.0 / np.sqrt(2.0)
    phis = []
    kms = []
    for P_de in [0.0, 1.0, 5.0]:
        S_v = S_eff_fix * (1.0 + P_de ** 2)
        P_sc_v = x_fix * np.sqrt(1.0 + P_de ** 2)
        eps_v, km_v, _ = solve_eps_IT_ode(S_v, P_sc_v, P_de, N=68)
        phi_v = eps_v * (S_eff_fix ** (1.0 / 3.0))
        phis.append(phi_v)
        kms.append(km_v)
        print(f"    P_de={P_de:3.1f}, P_sc={P_sc_v:.4f}, S={S_v:.2e}: eps*S^(1/3)={eps_v*(S_v**(1/3)):.6f}, Phi=eps*S_eff^(1/3)={phi_v:.6f}, km*a={km_v:.5f}")
    phi_spread = (max(phis) - min(phis)) / np.mean(phis)
    print(f"    Reduction-theorem invariant spread across P_de in [0, 5]: {phi_spread:.2e}")
    assert phi_spread < 1e-4

    # 2c. Full 2D verification: asymptotic corners, all 4 boundaries, and quadruple point (1, 1)
    jump_pct = (C_II_IT / C_I_IT - 1.0) * 100.0
    print(f"\n  Asymptotic prefactor jump across I/II & III/IV boundaries: {C_II_IT:.5f}/{C_I_IT:.5f} = {C_II_IT/C_I_IT:.4f} (+{jump_pct:.2f}%)")
    print(f"  Full 2D Spectral ODE vs. Parameter-Free Composite vs. Piecewise Asymptotic Limits:")
    print(f"  {'Location':22s} | {'S':>5} | {'P_sc':>5} | {'P_de':>5} | {'ODE':>7} | {'Comp':>7} | {'ErrComp':>7} | {'Piece':>7} | {'ErrPiece':>8}")
    test_pts = [
        ("Regime I corner",      1e10, 0.01,  0.01),
        ("Regime II corner",     1e10, 10.0,  0.01),
        ("Regime III corner",    1e10, 30.0,  3.0),
        ("Regime IV corner",     1e10, 0.01,  10.0),
        ("I/II boundary",        1e10, 1.0,   0.01),
        ("II/III boundary",      1e10, 10.0,  1.0),
        ("III/IV boundary",      1e10, 5.0,   5.0),
        ("I/IV boundary",        1e10, 0.01,  1.0),
        ("Quadruple pt (1,1)",   1e8,  1.0,   1.0),
        ("Quadruple pt (1,1)",   1e10, 1.0,   1.0),
        ("Quadruple pt (1,1)",   1e12, 1.0,   1.0),
    ]
    max_comp_err = 0.0
    quad_vals = {}
    for label, S_val, psc, pde in test_pts:
        e_ode, km_o, gtA = solve_eps_IT_ode(S_val, psc, pde, N=68)
        et_ode = e_ode * (S_val ** (1.0 / 3.0))
        et_cmp = eps_IT_composite(S_val, psc, pde) * (S_val ** (1.0 / 3.0))
        et_pw = eps_IT_piecewise(S_val, psc, pde) * (S_val ** (1.0 / 3.0))
        err_c = (et_cmp / et_ode - 1.0) * 100.0
        err_p = (et_pw / et_ode - 1.0) * 100.0
        max_comp_err = max(max_comp_err, abs(err_c))
        if label.startswith("Quadruple"):
            quad_vals[S_val] = et_ode
        print(f"  {label:22s} | {S_val:5.0e} | {psc:5.2f} | {pde:5.2f} | {et_ode:7.4f} | {et_cmp:7.4f} | {err_c:+6.2f}% | {et_pw:7.4f} | {err_p:+7.2f}%")
        assert abs(gtA - 1.0) < 5e-4

    # Spectral resolution check at quadruple point (1, 1), S=1e10 (N=68 vs N=88)
    e_qp88, _, _ = solve_eps_IT_ode(1e10, 1.0, 1.0, N=88)
    et_qp88 = e_qp88 * (1e10 ** (1.0 / 3.0))
    conv_qp = abs(et_qp88 - quad_vals[1e10]) / et_qp88
    print(f"  Quadruple point S=1e10 convergence (N=68 vs N=88): {quad_vals[1e10]:.5f} vs {et_qp88:.5f} (diff={conv_qp:.2e})")
    print(f"  Max |error| of parameter-free composite law across all 11 2D test points: {max_comp_err:.2f}%")
    assert 1.035 < quad_vals[1e8] < 1.050
    assert 1.042 < quad_vals[1e10] < 1.055
    assert 1.044 < quad_vals[1e12] < 1.055
    assert conv_qp < 5e-4 and max_comp_err < 2.0
    print("CHECK 2 PASSED.\n")


# ==============================================================================
# BLOCK 3: Thermally Coupled Dynamic Thinning & Regime-Switching Cascade
# ==============================================================================
def regime_IT_params(L, S, rho_s, de, use_composite=True):
    P_sc = (rho_s / L) * (S ** 0.5)
    P_de = (de / L) * (S ** 0.5)
    eps = eps_IT_composite(S, P_sc, P_de) if use_composite else eps_IT_piecewise(S, P_sc, P_de)
    if P_sc <= 1.0 and P_de <= 1.0:
        reg = "I:MHD"
        d_in = L * (C_I_ASYMP ** 0.5) * (S ** (-0.5))
        km_L = 1.3596 * ((eps * S) ** (-0.25)) / eps
    elif P_sc > 1.0 and P_de <= 1.0:
        reg = "II:SC(rho_s)"
        d_in = L * (S ** (-0.5))
        km_L = 5.0 * ((rho_s / (eps * L)) ** (1.0 / 9.0)) * ((eps * S) ** (-2.0 / 9.0)) / eps
    elif P_sc > P_de and P_de > 1.0:
        reg = "III:CL(rho_s+de)"
        d_in = de
        km_L = 0.8 * ((de / (eps * L)) ** (1.0 / 3.0)) * ((rho_s / (eps * L)) ** (1.0 / 6.0)) / eps
    else:
        reg = "IV:CL(de)"
        d_in = de
        km_L = 1.0735 * (de / (eps * L)) / eps
    return reg, eps, d_in, km_L, P_sc, P_de


def run_dynamic_disruption(S0, rhos0_L, de_L, beta_e0, bg, eps_noise=1e-7,
                           include_kinetic=True, include_spitzer=True, include_cond=True,
                           Pe_par0=400.0, nt=1600, nk=400, t_max=11.0):
    def rhs(t, y):
        a = max(y[0], 1e-12)
        th = max(y[1], 1.0)
        St = S0 * (th ** 1.5) if include_spitzer else S0
        da_dt = (-a + 1.0 / (St * a)) / np.log(2.0)
        if not include_spitzer:
            return [da_dt, 0.0]
        q_ohm = (2.0 / (3.0 * beta_e0)) / (St * (a ** 2))
        q_adv = th - 1.0
        if include_cond:
            q_cl = (0.5 / (Pe_par0 * (1.0 + bg ** 2))) * (th ** 2.5) * (th - 1.0)
            q_fs = (1.0 / 18.0) * np.sqrt(beta_e0 * (M_P / M_E)) / np.sqrt(1.0 + bg ** 2) * (th ** 1.5) * (1.0 - 1.0 / th)
            q_cond = (q_cl * q_fs) / (q_cl + q_fs + 1e-30)
        else:
            q_cond = 0.0
        return [da_dt, q_ohm - q_cond - q_adv]

    t_grid = np.linspace(0.0, t_max, nt)
    sol = solve_ivp(rhs, (0.0, t_max), [1.0 / np.pi, 1.0], t_eval=t_grid, method="Radau", rtol=1e-9, atol=1e-12)
    a_t, th_t = sol.y[0], sol.y[1]
    dt = t_grid[1] - t_grid[0]
    k0_grid = np.geomspace(np.pi, 1e6 * np.exp(t_max), nk)
    log_amp = np.zeros(nk)

    for i in range(1, nt):
        tm = 0.5 * (t_grid[i - 1] + t_grid[i])
        am = 0.5 * (a_t[i - 1] + a_t[i])
        thm = 0.5 * (th_t[i - 1] + th_t[i])
        Sm = S0 * (thm ** 1.5) if include_spitzer else S0
        rhosm_L = rhos0_L * (thm ** 0.5) if include_kinetic else 0.0
        dem_L = de_L if include_kinetic else 0.0
        Sa_m = am * Sm
        rhos_a = rhosm_L / am
        de_a = dem_L / am

        k_now = k0_grid * np.exp(-tm)
        ka = k_now * am
        g_vec = np.zeros(nk)
        active = (k_now >= np.pi) & (ka < 0.99)
        for j in np.where(active)[0]:
            g_vec[j] = gamma_4reg_uniform(Sa_m, ka[j], rhos_a, de_a) / am
        log_amp += (g_vec - 0.5) * dt
        valid = np.where(active)[0]
        if len(valid) == 0:
            continue
        j_dom = valid[np.argmax(log_amp[valid])]
        kd = k_now[j_dom]
        kad = kd * am
        g_dom = g_vec[j_dom]
        if log_amp[j_dom] < 1.0:
            continue
        lmax = log_amp[j_dom]
        band = (k_now >= kd / 1.5) & (k_now <= kd * 1.5) & (k_now >= np.pi)
        if np.sum(band) >= 2:
            integ = np.trapezoid(np.exp(2.0 * (log_amp[band] - lmax)), k_now[band])
            B_tilde = eps_noise * np.exp(lmax) * np.sqrt(integ / np.pi)
        else:
            B_tilde = eps_noise * np.exp(lmax) * np.sqrt(kd / np.pi)
        w_a = 2.0 * np.sqrt(B_tilde / kad)
        g_bar_d = g_dom * am
        d_mhd = (g_bar_d / ((kad ** 2) * Sa_m)) ** 0.25
        d_eta = (g_bar_d * Sa_m) ** (-0.5)
        d_in_a = max(min(d_mhd, d_eta) if rhos_a > d_eta else d_mhd, de_a)
        if w_a >= d_in_a:
            return dict(td=t_grid[i], ad_L=am, kd_L=kd, gd_tauA=g_dom, theta_d=thm, Sd=Sm)
    raise RuntimeError("Disruption not reached within t_max")


def run_cascade_summary(name, L0, n, B0, bg, T_K, mode="Tenerani", use_composite=True,
                        pure_mhd_growth=False, stop_rule="switch_on", S_c=1e4):
    """Run recursive plasmoid cascade under 4-regime kinetic or pure-MHD (rho_s=d_e=0) growth law."""
    p0 = coronal_plasma(L0, n, B0, bg, T_K)
    L_n = L0
    t_cum = 0.0
    regimes = []
    for step in range(1, 25):
        pn = coronal_plasma(L_n, n, B0, bg, T_K)
        rs_g = 0.0 if pure_mhd_growth else pn["rho_s"]
        de_g = 0.0 if pure_mhd_growth else pn["de"]
        reg, eps, d_in, kmL, P_sc, P_de = regime_IT_params(L_n, pn["S"], rs_g, de_g, use_composite=use_composite)
        a_n = eps * L_n
        E_ED = pn["a_D"] / a_n
        t_cum += pn["tau_A"]
        regimes.append(reg)
        if stop_rule == "switch_on":
            done = (a_n <= max(pn["a_D"], pn["rho_s"], pn["de"]))
        elif stop_rule == "Sc":
            done = (pn["S"] <= S_c)
        else:
            raise ValueError(f"Unknown stop_rule: {stop_rule}")
        if done:
            t_sec = t_cum - p0["tau_A"]
            return dict(
                name=name, mode=mode, pure_mhd_growth=pure_mhd_growth, stop_rule=stop_rule,
                M_kin=step, path=" -> ".join(regimes),
                a_final_cm=a_n, L_final_cm=L_n, S_final=pn["S"], de_cm=pn["de"],
                E_ED=E_ED, Kn_final=pn["Kn"],
                tau_A1=p0["tau_A"], t_casc_s=t_sec, t_casc_over_tauA1=t_sec / p0["tau_A"]
            )
        if mode == "Tenerani":
            def f_next(logL):
                Lx = np.exp(logL)
                Sx = pn["S"] * (Lx / L_n)
                _, epsx, _, _, _, _ = regime_IT_params(Lx, Sx, rs_g, de_g, use_composite=use_composite)
                return epsx * Lx - d_in
            if f_next(np.log(d_in * 1.01)) * f_next(np.log(L_n)) < 0:
                L_n = np.exp(brentq(f_next, np.log(d_in * 1.01), np.log(L_n)))
            else:
                L_n = d_in * 10.0
        else:
            L_n = np.pi * L_n / max(kmL, 2.0)
    raise RuntimeError(f"Cascade did not terminate for {name} (mode={mode}, stop_rule={stop_rule})")


def verify_block3():
    print("=" * 84)
    print("CHECK 3: Dynamic Thinning + Spitzer Feedback & Regime-Switching Plasmoid Cascade")
    print("=" * 84)
    # 3a. Ohmic-to-advective ratio at ideal tearing vs Sweet-Parker
    c_it = 2.0 / (3.0 * (C_I_ASYMP ** (4.0 / 3.0)))
    c_it_hcb = 2.0 / (3.0 * (0.623 ** (4.0 / 3.0)))
    print(f"  Ohmic/Advective ratio at ideal tearing: (Q_ohm/Q_adv)_IT = {c_it:.4f} / (beta_e * S^(1/3)) [0.623 convention: {c_it_hcb:.4f}]")
    assert abs(c_it - 1.2516) < 2e-4 and abs(c_it_hcb - 1.2529) < 1e-4

    # 3b. Dynamic disruption benchmarks (Stanier+19 FLARE, Cool Corona, Hot Impulsive X8.2)
    r_st_sp = run_dynamic_disruption(2010.0, 1.0 / 676.0, 1.0 / 1650.0, 0.02, 0.6, 1e-3,
                                     include_kinetic=False, include_spitzer=True, include_cond=False, nt=1200, nk=300, t_max=10.0)
    r_st_4r = run_dynamic_disruption(2010.0, 1.0 / 676.0, 1.0 / 1650.0, 0.02, 0.6, 1e-3,
                                     include_kinetic=True, include_spitzer=True, include_cond=False, nt=1200, nk=300, t_max=10.0)
    print(f"  Stanier+19 (S0=2010, beta_e=0.02): Spitzer-MHD td={r_st_sp['td']:.3f} (th={r_st_sp['theta_d']:.2f}, Sd={r_st_sp['Sd']:.2e}) | "
          f"Spitzer+4Reg td={r_st_4r['td']:.3f} (th={r_st_4r['theta_d']:.2f}, Sd={r_st_4r['Sd']:.2e})")
    assert r_st_4r["td"] < r_st_sp["td"] and r_st_4r["theta_d"] > 4.0

    r_cool_mhd = run_dynamic_disruption(2.46e13, 9.08e-9, 5.31e-9, 3.47e-3, 0.3, 1e-7,
                                        include_kinetic=False, include_spitzer=False, nt=1600, nk=400, t_max=10.0)
    r_cool_4r = run_dynamic_disruption(2.46e13, 9.08e-9, 5.31e-9, 3.47e-3, 0.3, 1e-7,
                                       include_kinetic=True, include_spitzer=True, Pe_par0=421.0, nt=1600, nk=400, t_max=10.0)
    print(f"  Pre-Flare (1 MK, S0=2.46e13):      HCB17 td={r_cool_mhd['td']:.3f}, ad/L={r_cool_mhd['ad_L']:.3e} | "
          f"Full 4Reg td={r_cool_4r['td']:.3f}, ad/L={r_cool_4r['ad_L']:.3e}, th_d={r_cool_4r['theta_d']:.4f}")
    assert abs(r_cool_4r["theta_d"] - 1.0) < 0.15 and abs(r_cool_4r["td"] - r_cool_mhd["td"]) / r_cool_mhd["td"] < 0.01

    # X8.2 Impulsive Flare + Grid Convergence (nt=1600,nk=400 vs nt=2800,nk=600)
    r_x_mhd = run_dynamic_disruption(1.60e15, 9.79e-8, 5.31e-9, 0.403, 0.3, 1e-7,
                                     include_kinetic=False, include_spitzer=False, nt=1600, nk=400, t_max=11.0)
    r_x_4r = run_dynamic_disruption(1.60e15, 9.79e-8, 5.31e-9, 0.403, 0.3, 1e-7,
                                    include_kinetic=True, include_spitzer=True, Pe_par0=0.056, nt=1600, nk=400, t_max=11.0)
    r_x_4r_hi = run_dynamic_disruption(1.60e15, 9.79e-8, 5.31e-9, 0.403, 0.3, 1e-7,
                                       include_kinetic=True, include_spitzer=True, Pe_par0=0.056, nt=2800, nk=600, t_max=11.0)
    ratio_ad = r_x_4r["ad_L"] / r_x_mhd["ad_L"]
    conv_ad = abs(r_x_4r_hi["ad_L"] - r_x_4r["ad_L"]) / r_x_4r_hi["ad_L"]
    print(f"  X8.2 Flare (2.5 keV, Psc=3.92):    HCB17 td={r_x_mhd['td']:.4f}, ad/L={r_x_mhd['ad_L']:.4e}, kdL={r_x_mhd['kd_L']:.0f}")
    print(f"                                     4Reg  td={r_x_4r['td']:.4f}, ad/L={r_x_4r['ad_L']:.4e}, kdL={r_x_4r['kd_L']:.0f} "
          f"(ad_4Rg/ad_MHD={ratio_ad:.3f}, grid_diff={100*conv_ad:.2f}%)")
    assert ratio_ad > 2.5 and conv_ad < 0.01

    # 3c. Apple-to-apple comparison: 4-regime kinetic vs. pure MHD (rho_s=d_e=0 in regime_IT_params)
    #     under the EXACT SAME switch-on stopping criterion a_n <= max(a_D, rho_s, d_e)
    print("\n  Apple-to-Apple Coronal Cascades under ONE Stopping Rule [a_n <= max(a_D, rho_s, d_e)]:")
    print("  (4-regime collisional-kinetic vs. pure resistive MHD with rho_s=d_e=0 in regime_IT_params)")
    steps_4reg = {"Tenerani": [], "Shibata": []}
    steps_mhd = {"Tenerani": [], "Shibata": []}
    speedups = {"Tenerani": [], "Shibata": []}
    for mode in ["Tenerani", "Shibata"]:
        print(f"  --- Geometry: {mode} ---")
        for nm, L, n, B0, bg, TK in CORONAL_BENCHMARKS:
            c = run_cascade_summary(nm, L, n, B0, bg, TK, mode=mode, use_composite=True, pure_mhd_growth=False)
            c_pw = run_cascade_summary(nm, L, n, B0, bg, TK, mode=mode, use_composite=False, pure_mhd_growth=False)
            cm = run_cascade_summary(nm, L, n, B0, bg, TK, mode=mode, use_composite=True, pure_mhd_growth=True)
            cm_pw = run_cascade_summary(nm, L, n, B0, bg, TK, mode=mode, use_composite=False, pure_mhd_growth=True)
            assert c["M_kin"] == c_pw["M_kin"]
            assert cm["M_kin"] == cm_pw["M_kin"]
            sp = cm["t_casc_s"] / c["t_casc_s"]
            steps_4reg[mode].append(c["M_kin"])
            steps_mhd[mode].append(cm["M_kin"])
            speedups[mode].append(sp)
            print(f"    {c['name']:44s}: M_4reg={c['M_kin']} vs M_MHD={cm['M_kin']} | "
                  f"tau_4reg={c['t_casc_s']:.2e}s vs tau_MHD={cm['t_casc_s']:.2e}s (MHD/4reg={sp:7.2f}x)")
            print(f"      4reg path: {c['path']} | a_kin={c['a_final_cm']:5.1f}cm, E/E_D={c['E_ED']:4.2f}, Kn={c['Kn_final']:.1e}, tau_4reg/tau_A1={c['t_casc_over_tauA1']:.2e}")
            assert c["t_casc_over_tauA1"] < 0.015

    print(f"  Same-stopping-rule step counts (Check-1 order):")
    print(f"    Tenerani: 4-regime={steps_4reg['Tenerani']} vs pure-MHD={steps_mhd['Tenerani']} (identical counts; kinetic Alfven-time speedup {min(speedups['Tenerani']):.2f}x-{max(speedups['Tenerani']):.1f}x)")
    print(f"    Shibata : 4-regime={steps_4reg['Shibata']} vs pure-MHD={steps_mhd['Shibata']} (pure MHD equal/fewer steps; tau_MHD/tau_4reg={min(speedups['Shibata']):.2f}x-{max(speedups['Shibata']):.2f}x)")
    assert steps_4reg["Tenerani"] == [2, 3, 3, 2, 2, 2]
    assert steps_mhd["Tenerani"] == [2, 3, 3, 2, 2, 2]
    assert all(sp > 4.0 for sp in speedups["Tenerani"])
    assert steps_4reg["Shibata"] == [3, 4, 5, 6, 5, 5]
    assert steps_mhd["Shibata"] == [3, 4, 3, 3, 3, 3]
    assert all(m_mhd <= m_4r for m_mhd, m_4r in zip(steps_mhd["Shibata"], steps_4reg["Shibata"]))

    # Separate reference check: pure MHD continued down to S_n <= S_c = 1e4 (DIFFERENT stopping rule)
    m_sc_ten = []
    m_sc_shi = []
    a_sc_all = []
    for nm, L, n, B0, bg, TK in CORONAL_BENCHMARKS:
        ct = run_cascade_summary(nm, L, n, B0, bg, TK, mode="Tenerani", pure_mhd_growth=True, stop_rule="Sc", S_c=1e4)
        cs = run_cascade_summary(nm, L, n, B0, bg, TK, mode="Shibata", pure_mhd_growth=True, stop_rule="Sc", S_c=1e4)
        m_sc_ten.append(ct["M_kin"])
        m_sc_shi.append(cs["M_kin"])
        a_sc_all.extend([ct["a_final_cm"], cs["a_final_cm"]])
        assert ct["a_final_cm"] < ct["de_cm"] and cs["a_final_cm"] < cs["de_cm"]
    print(f"  Different stopping rule (pure MHD down to S_n<=1e4, cf. Singh+19 5-13 steps at S1=1e12):")
    print(f"    Tenerani={m_sc_ten}, Shibata={m_sc_shi} (reaches sub-kinetic a_fin={min(a_sc_all):.2e}-{max(a_sc_all):.2e} cm << d_e)")
    assert m_sc_ten == [6, 6, 6, 6, 6, 6] and m_sc_shi == [10, 10, 10, 10, 10, 10]
    print("CHECK 3 PASSED.\n")


# ==============================================================================
# BLOCK 4: Steady-State Energy-Conserving Collisional-Fermi Fokker-Planck Solver
# ==============================================================================
def D_C_vec(x):
    u = np.sqrt(np.maximum(x, 1e-30))
    small = u < 1e-2
    out = np.empty_like(u)
    us = u[small]
    out[small] = (8.0 / (3.0 * np.sqrt(np.pi))) * (us ** 2) * (1.0 - 0.6 * (us ** 2) + (3.0 / 14.0) * (us ** 4))
    ul = u[~small]
    out[~small] = (2.0 / ul) * (erf(ul) - (2.0 / np.sqrt(np.pi)) * ul * np.exp(-(ul ** 2)))
    return out


def D_C_scalar(x):
    u = np.sqrt(max(x, 1e-30))
    if u < 1e-2:
        return (8.0 / (3.0 * np.sqrt(np.pi))) * (u ** 2) * (1.0 - 0.6 * (u ** 2) + (3.0 / 14.0) * (u ** 4))
    return (2.0 / u) * (erf(u) - (2.0 / np.sqrt(np.pi)) * u * np.exp(-(u ** 2)))


def chang_cooper_delta(w):
    delta = np.empty_like(w)
    ms = np.abs(w) < 1e-4
    delta[ms] = 0.5 - w[ms] / 12.0 + (w[ms] ** 3) / 720.0
    mp_m = (~ms) & (w > 50.0)
    delta[mp_m] = 1.0 / w[mp_m]
    mn = (~ms) & (w < -50.0)
    delta[mn] = 1.0 + 1.0 / w[mn]
    mm = (~ms) & (~mp_m) & (~mn)
    wm = w[mm]
    delta[mm] = 1.0 / wm - 1.0 / np.expm1(wm)
    return delta


def solve_steady_fp(C_th, p_esc, r_in_th, y_min=-7.0, y_max=11.0, N=1800):
    edges = np.linspace(y_min, y_max, N + 1)
    dy = edges[1] - edges[0]
    yc = 0.5 * (edges[:-1] + edges[1:])
    xc = np.exp(yc)
    yf = edges[1:-1]
    xf = np.exp(yf)
    dxc = xc[1:] - xc[:-1]

    Bf = 0.5 * C_th * np.exp(-2.0 * yf) * D_C_vec(xf)
    Af = Bf * (xf - 1.5) - 1.0
    w = dy * Af / np.maximum(Bf, 1e-300)
    delta = chang_cooper_delta(w)
    cL = (Bf / dy) - Af * delta
    cR = -(Bf / dy) - Af * (1.0 - delta)

    main = np.full(N, p_esc)
    upper = np.zeros(N - 1)
    lower = np.zeros(N - 1)
    main[:-1] += cL / dy
    upper += cR / dy
    lower += -cL / dy
    main[1:] += -cR / dy
    M = diags([lower, main, upper], offsets=[-1, 0, 1], format="csc")

    u2 = xc / r_in_th
    G_in = np.where(u2 < 700.0, (2.0 / np.sqrt(np.pi)) * (u2 ** 1.5) * np.exp(-np.minimum(u2, 700.0)), 0.0)
    G_in /= np.sum(G_in) * dy
    G = spsolve(M, p_esc * G_in)
    Gf_cc = delta * G[:-1] + (1.0 - delta) * G[1:]
    J_tot = cL * G[:-1] + cR * G[1:]
    J_coll = J_tot - Gf_cc
    Q_coll = float(np.sum(dxc * J_coll))
    norm = float(np.sum(G) * dy)
    mx = float(np.sum(xc * G) * dy / norm)
    return yc, xc, dy, G, norm, mx, Q_coll


def solve_steady_sc(C_in, p_esc, N=1400):
    def res_Qc(r):
        return solve_steady_fp(C_in * (r ** 1.5), p_esc, r, N=N)[6]
    r_lo = max((p_esc - 1.0) / p_esc * 0.96, 0.05)
    r_hi = 0.999999
    r_sol = brentq(res_Qc, r_lo, r_hi, xtol=1e-6)
    C_th = C_in * (r_sol ** 1.5)
    yc, xc, dy, G, norm, mx, Qc = solve_steady_fp(C_th, p_esc, r_sol, N=N)
    GM = np.where(xc < 700.0, (2.0 / np.sqrt(np.pi)) * (xc ** 1.5) * np.exp(-np.minimum(xc, 700.0)), 0.0)
    core = (xc >= 0.4) & (xc <= 1.5)
    n_th = min(float(np.min(G[core] / GM[core])), 1.0)
    G_nt = np.maximum(G - n_th * GM, 0.0)
    f_nt_n = float(np.sum(G_nt) * dy / norm)
    f_nt_E = float(np.sum(xc * G_nt) * dy / (mx * norm))
    hi = np.where((xc > 1.5) & (G_nt > n_th * GM))[0]
    x_br = float(xc[hi[0]]) if len(hi) > 0 else np.nan
    return dict(T_th_over_Tin=1.0 / r_sol, C_th=C_th, mean_W_over_Tin=mx / r_sol,
                f_nt_n=f_nt_n, f_nt_E=f_nt_E, x_br=x_br, norm=norm, minG=float(np.min(G)))


def verify_block4():
    print("=" * 84)
    print("CHECK 4: Energy-Conserving Collisional-Fermi FP, Kramers Barrier & Flare Benchmarks")
    print("=" * 84)
    # 4a. Detailed balance (Maxwellian) & exact collisionless incomplete-gamma solution
    _, _, _, G_m, norm_m, mx_m, _ = solve_steady_fp(1e4, 1e-3, 1.0, y_min=-7, y_max=6, N=1000)
    print(f"  Maxwellian limit (C=1e4, p=1e-3): norm={norm_m:.12f}, <x>={mx_m:.6f} (exact 1.5), min(G)={np.min(G_m):.2e}")
    assert abs(norm_m - 1.0) < 1e-5 and abs(mx_m - 1.5) < 2e-3 and np.min(G_m) >= 0.0

    for p in [2.3, 3.6]:
        _, xc, dy, G, norm, mx, _ = solve_steady_fp(1e-12, p, 1.0, N=2600)
        G_ex = (2.0 * p / np.sqrt(np.pi)) * (xc ** (-p)) * Gamma(p + 1.5) * gammainc(p + 1.5, xc)
        L1 = float(np.sum(np.abs(G - G_ex)) * dy)
        mx_ex = 1.5 * p / (p - 1.0)
        print(f"  Collisionless exact (p={p:.1f}):     norm={norm:.12f}, L1_err={L1:.3e}, <x>={mx:.5f} (exact {mx_ex:.5f})")
        assert abs(norm - 1.0) < 1e-10 and L1 < 2e-3 and abs(mx - mx_ex) / mx_ex < 3e-3

    # 4b. Global energy invariant <W>/T_in = 1.5*p/(p-1) across 4 decades of C_in
    p_test = 2.3
    W_inv_ex = 1.5 * p_test / (p_test - 1.0)
    print(f"\n  Self-consistent Q_coll=0 partition sweep (p={p_test}, exact invariant <W>/T_in={W_inv_ex:.5f}):")
    prev_E_nt = 1.0
    for C_in in [0.1, 2.0, 10.0, 30.0, 150.0, 500.0]:
        r = solve_steady_sc(C_in, p_test, N=1400)
        rel_inv = abs(r["mean_W_over_Tin"] - W_inv_ex) / W_inv_ex
        print(f"    C_in={C_in:5.1f}: T_th/T_in={r['T_th_over_Tin']:.4f}, <W>/T_in={r['mean_W_over_Tin']:.5f} (err={100*rel_inv:.3f}%), "
              f"E_NT={100*r['f_nt_E']:5.2f}%, W_br/T_th={r['x_br']:5.2f}")
        assert abs(r["norm"] - 1.0) < 1e-10 and r["minG"] >= 0.0 and rel_inv < 6e-3
        assert r["f_nt_E"] < prev_E_nt
        prev_E_nt = r["f_nt_E"]

    # 4c. Two-term Kramers-Fermi barrier expansion Delta U(C) = (3/5) C^(2/3) - K_0 / C
    K0, _ = quad(lambda x: x * (2.0 / D_C_scalar(x) - np.sqrt(x)), 1e-8, 35.0)
    print(f"\n  Universal Kramers-Fermi constant K_0 = {K0:.6f}:")
    for C_th in [25.0, 50.0, 100.0, 500.0]:
        xc_root = brentq(lambda x: 2.0 * x - C_th * D_C_scalar(x), 1e-4, 2.0 * (C_th ** (2.0 / 3.0)) + 5.0)
        dU, _ = quad(lambda x: 1.0 - 2.0 * x / (C_th * D_C_scalar(x)), 1e-8, xc_root)
        dU_2term = 0.6 * (C_th ** (2.0 / 3.0)) - K0 / C_th
        err_2t = abs(dU - dU_2term) / dU
        print(f"    C_th={C_th:5.1f}: Delta_U={dU:7.4f}, (3/5)C^(2/3)-K0/C={dU_2term:7.4f} (rel_err={err_2t:.2e})")
        assert err_2t < 5e-4

    # 4d. Single-scale collisional obstruction + mesoscale L_CF + (r_i/L, R_kin) sensitivity
    print("\n  Macroscale W_crit,e vs. W_crit,p & Mesoscale Injection Scale r_crit(T_th):")
    flare_sets = [
        ("Pucci+17 / Cassak+06 (n=1e9, B=100G, bg=0.25)", 1e9, 1e9,  100.0, 0.25),
        ("Low-n X-flare (n=2e9, B=100G, bg=0.25)",        1e9, 2e9,  100.0, 0.25),
        ("Uzdensky+16 (n=1e10, B=100G, bg=0.25)",         1e9, 1e10, 100.0, 0.25),
        ("Da+26 Hot-Onset (n=1e10, B=60G, bg=0.80)",      1e9, 1e10, 60.0,  0.80),
        ("Yin+24 / X8.2 Core (n=1e10, B=50G, bg=0.25)",   1e9, 1e10, 50.0,  0.25),
    ]
    for nm, L, n, B0, bg in flare_sets:
        VA = B0 / np.sqrt(4.0 * np.pi * n * M_P)
        tau_A = L / VA
        miVA2 = (M_P * VA ** 2) / (1e3 * EV_ERG)
        T_th = 0.10 * miVA2
        lnL = 24.0 - np.log(np.sqrt(n) / (T_th * 1e3))
        p_esc = (0.22 / 0.10) * (1.0 + 2.0 * bg ** 2)
        alpha_m = 1.0 / (p_esc * tau_A)
        W_cr_e = ((4.0 * np.pi * n * (E_CHG ** 4) * lnL) / (np.sqrt(2.0 * M_E) * alpha_m)) ** (2.0 / 3.0) / (1e3 * EV_ERG)
        W_cr_p = W_cr_e * ((M_E / M_P) ** (1.0 / 3.0))
        g_bg = 1.0 / (1.0 + 2.0 * bg ** 2)
        nu_loss = (4.0 * np.pi * n * (E_CHG ** 4) * lnL) / (np.sqrt(2.0 * M_E) * ((T_th * 1e3 * EV_ERG) ** 1.5))
        r_crit_km = (g_bg * 0.10 * VA / nu_loss) / 1e5
        print(f"    {nm:46s} | T_th={T_th:4.1f}keV | W_cr,e={W_cr_e:5.1f}keV, W_cr,p={W_cr_p:4.1f}keV | r_crit={r_crit_km:7.1f}km")
        assert abs(W_cr_p / W_cr_e - (M_E / M_P) ** (1.0 / 3.0)) < 1e-12

    VA_x = 50.0 / np.sqrt(4.0 * np.pi * 1e10 * M_P)
    tauA_x = 1e9 / VA_x
    lnL_x = 20.0
    W_vals = []
    for ri_L in [0.15, 0.22, 0.30]:
        for Rk in [0.05, 0.10, 0.157]:
            p_s = (ri_L / Rk) * (1.0 + 2.0 * (0.25 ** 2))
            W_s = ((4.0 * np.pi * 1e10 * (E_CHG ** 4) * lnL_x * p_s * tauA_x) / np.sqrt(2.0 * M_E)) ** (2.0 / 3.0) / (1e3 * EV_ERG)
            W_vals.append(W_s)
    print(f"  X8.2 sensitivity (r_i/L in [0.15,0.30], R_kin in [0.05,0.157]): W_cr,e in [{min(W_vals):.1f}, {max(W_vals):.1f}] keV")
    assert min(W_vals) > 55.0

    # 4e. Comparison vs. Yin, Drake & Swisdak (2024, arXiv:2407.10933 Table 3):
    #     (a) direct zero-parameter evaluation at stated initial T_0,e = 0.0625 m_i C_A0^2
    #     (b) 1-parameter effective-temperature fit (matching each run by construction;
    #         only consistency test is how close the three fitted T_in,e values are)
    T0_yin = 0.0625  # stated initial isotropic temperature in Yin+24 Sec. 2 (in m_i C_A0^2)
    yin24_tab3 = [
        # (b_g, E_tot, T_th_downstream, delta_prime) from arXiv:2407.10933 Table 3 (electrons)
        (0.25, 0.202, 0.086, 3.3),
        (0.50, 0.158, 0.094, 5.4),
        (0.75, 0.135, 0.087, 8.8),
    ]
    print("\n  Yin, Drake & Swisdak (2024, arXiv:2407.10933 Table 3, electrons) comparison:")
    print(f"    (a) Direct Fermi-only invariant with stated initial T_0,e = {T0_yin:.4f} m_i C_A0^2 (omits macroscale E_par):")
    direct_errs = []
    T_fit_list = []
    for bg, etot, t_th_pub, dp in yin24_tab3:
        w_pred = 1.5 * T0_yin * ((dp - 1.0) / (dp - 2.0))
        rel_err = (w_pred / etot) - 1.0
        direct_errs.append(rel_err)
        t_fit = etot * ((dp - 2.0) / (dp - 1.0)) / 1.5
        T_fit_list.append(t_fit)
        print(f"      bg={bg:.2f} (delta'={dp:.1f}): pred={w_pred:.4f} (~{w_pred:.3f}) vs Table 3={etot:.3f} ({100*rel_err:+.1f}%) | T_th(Tab.3)={t_th_pub:.3f}")
    T_fit_mean = float(np.mean(T_fit_list))
    spread = (max(T_fit_list) - min(T_fit_list)) / T_fit_mean
    res_common = [(1.5 * T_fit_mean * ((dp - 1.0) / (dp - 2.0)) / etot - 1.0) * 100.0 for _, etot, _, dp in yin24_tab3]
    print(f"    (b) Effective-T_in,e fit (energies matched by construction; consistency test = spread across b_g):")
    print(f"      fitted T_in,e = {[round(x, 4) for x in T_fit_list]} m_i C_A0^2 (mean={T_fit_mean:.4f}, spread={100*spread:.2f}%)")
    print(f"      single-parameter residuals using common T_in,e={T_fit_mean:.4f}: {[round(r, 2) for r in res_common]}%")
    assert all(-0.24 < e < -0.17 for e in direct_errs)
    assert spread < 0.07 and max(abs(r) for r in res_common) < 4.0
    print("CHECK 4 PASSED.\n")


# ==============================================================================
# BLOCK 5: Co-Moving Inverse-Cascade Fokker-Planck PDE & Critical Guide Field
#          b_g^crit = 1 + Scale-Invariant Mesoscale Sub-Layer Injection
# ==============================================================================
def exact_collisional_action(K0, r_ratio, bg):
    """Integrated co-moving collisional clock s_max(bg) = K0 * int_0^{ln(r_ratio)} exp((1-3g)*tau) dtau."""
    g = 1.0 / (1.0 + 2.0 * (bg ** 2))
    lam = 1.0 - 3.0 * g  # = 2*(bg^2 - 1)/(1 + 2*bg^2)
    tau_max = np.log(r_ratio)
    if abs(lam) < 1e-12:
        return float(K0 * tau_max)
    return float(K0 * (np.expm1(lam * tau_max) / lam))


def evolve_comoving_cascade_pde(s_max, p_init=2.0, maxwellian_init=False, n_steps=120, N_y=600, y_min=-7.0, y_max=10.0):
    edges = np.linspace(y_min, y_max, N_y + 1)
    dy = edges[1] - edges[0]
    yc = 0.5 * (edges[:-1] + edges[1:])
    xc = np.exp(yc)
    yf = edges[1:-1]
    xf = np.exp(yf)
    dxc = xc[1:] - xc[:-1]

    if maxwellian_init:
        G = np.where(xc < 700.0, (2.0 / np.sqrt(np.pi)) * (xc ** 1.5) * np.exp(-np.minimum(xc, 700.0)), 0.0)
    else:
        G = (2.0 * p_init / np.sqrt(np.pi)) * (xc ** (-p_init)) * Gamma(p_init + 1.5) * gammainc(p_init + 1.5, xc)
    G /= np.sum(G) * dy
    mx0 = float(np.sum(xc * G) * dy)
    theta = (2.0 / 3.0) * mx0

    if s_max <= 0.0:
        n_steps = 0
        s_grid = np.array([0.0])
    else:
        s_grid = np.concatenate([[0.0], np.geomspace(min(1e-4, s_max * 1e-3), s_max, n_steps)])

    for k in range(n_steps):
        ds = s_grid[k + 1] - s_grid[k]

        def step_th(th):
            xhat_f = xf / th
            Bf = (th ** (-1.5)) * (1.0 / (xhat_f ** 2)) * D_C_vec(xhat_f)
            Af = Bf * (xhat_f - 1.5)
            w = dy * Af / np.maximum(Bf, 1e-300)
            delta = chang_cooper_delta(w)
            cL = (Bf / dy) - Af * delta
            cR = -(Bf / dy) - Af * (1.0 - delta)
            main = np.full(N_y, 1.0 / ds)
            upper = np.zeros(N_y - 1)
            lower = np.zeros(N_y - 1)
            main[:-1] += cL / dy
            upper += cR / dy
            lower += -cL / dy
            main[1:] += -cR / dy
            M = diags([lower, main, upper], offsets=[-1, 0, 1], format="csc")
            G_new = spsolve(M, G / ds)
            J_coll = cL * G_new[:-1] + cR * G_new[1:]
            Q_coll = float(np.sum(dxc * J_coll))
            return G_new, Q_coll

        th_lo, th_hi = 0.5, 2.0 * (mx0 / 1.5) + 1.0
        _, Qlo = step_th(th_lo)
        _, Qhi = step_th(th_hi)
        if Qlo * Qhi <= 0:
            for _ in range(22):
                th_m = 0.5 * (th_lo + th_hi)
                _, Qm = step_th(th_m)
                if Qm > 0:
                    th_hi = th_m
                else:
                    th_lo = th_m
                if abs(th_hi - th_lo) < 1e-6 * th_m:
                    break
            theta = 0.5 * (th_lo + th_hi)
            G, _ = step_th(theta)
        else:
            G, _ = step_th(theta)

    norm = float(np.sum(G) * dy)
    mx = float(np.sum(xc * G) * dy / norm)
    xhat = xc / theta
    GM = np.where(xhat < 700.0, (2.0 / np.sqrt(np.pi)) * (xhat ** 1.5) * np.exp(-np.minimum(xhat, 700.0)), 0.0)
    core = (xhat >= 0.4) & (xhat <= 1.5)
    n_th = min(float(np.min(G[core] / GM[core])), 1.0)
    G_nt = np.maximum(G - n_th * GM, 0.0)
    f_nt_n = float(np.sum(G_nt) * dy / norm)
    f_nt_E = float(np.sum(xc * G_nt) * dy / (mx * norm))
    E_tail10 = float(np.sum(xc[xc > 10.0 * (mx / 1.5)] * G[xc > 10.0 * (mx / 1.5)]) * dy / (mx * norm))
    return dict(norm=norm, mx0=mx0, mx=mx, dE_rel=abs(mx - mx0) / mx0, theta=theta,
                f_nt_n=f_nt_n, f_nt_E=f_nt_E, E_tail10=E_tail10, minG=float(np.min(G)))


def verify_block5():
    print("=" * 84)
    print("CHECK 5: Co-Moving Inverse-Cascade Fokker-Planck PDE & Bifurcation at b_g^crit = 1")
    print("=" * 84)
    assert abs(3.0 / (1.0 + 2.0 * (1.0 ** 2)) - 1.0) < 1e-15
    r_maxw = evolve_comoving_cascade_pde(5.0, maxwellian_init=True, n_steps=60, N_y=600)
    print(f"  Maxwellian closed-parcel invariance (s_max=5.0): norm={r_maxw['norm']:.10f}, dE={r_maxw['dE_rel']:.2e}, E_NT={100*r_maxw['f_nt_E']:.6f}%")
    assert abs(r_maxw["norm"] - 1.0) < 1e-10 and r_maxw["dE_rel"] < 1e-6 and r_maxw["f_nt_E"] < 2e-4

    VA = 50.0 / np.sqrt(4.0 * np.pi * 1e10 * M_P)
    T0_erg = 1.5e3 * EV_ERG
    lnL = 24.0 - np.log(np.sqrt(1e10) / 1.5e3)
    nu_th0 = 4.0 * np.pi * 1e10 * (E_CHG ** 4) * lnL / ((M_E ** 2) * ((2.0 * T0_erg / M_E) ** 1.5))
    v_r = 0.5 * np.log(2.0) * 0.10 * VA
    K0 = (2e5 * nu_th0) / v_r
    s_inf_025 = K0 / (3.0 / (1.0 + 2.0 * (0.25 ** 2)) - 1.0)
    print(f"  X8.2 flare K_0(r0=2 km, T0=1.5 keV) = {K0:.4f}, r_max/r_0 = 1000, asymptotic s_inf(bg=0.25) = {s_inf_025:.4f}")

    r_init = evolve_comoving_cascade_pde(0.0, p_init=2.0, n_steps=1, N_y=600)
    print(f"  Initial mesoscale power-law seed (s=0, p=2.0): <x>={r_init['mx0']:.5f}, E_NT={100*r_init['f_nt_E']:.2f}%, E(>10 T_eq)={100*r_init['E_tail10']:.2f}%")

    tail_list = []
    for bg in [0.25, 0.50, 0.75, 1.00, 1.25, 1.50, 2.00]:
        s_m = exact_collisional_action(K0, 1000.0, bg)
        r = evolve_comoving_cascade_pde(s_m, p_init=2.0, n_steps=120, N_y=600)
        exp_bg = 2.0 * (1.0 - bg ** 2) / (1.0 + 2.0 * (bg ** 2))
        print(f"    bg={bg:.2f} (3g-1={exp_bg:+5.2f}, s_max={s_m:7.2f}): norm={r['norm']:.10f}, dE={r['dE_rel']:.2e}, "
              f"th={r['theta']:.4f}, E_NT={100*r['f_nt_E']:5.2f}%, E(>10 T_eq)={100*r['E_tail10']:5.2f}%")
        assert abs(r["norm"] - 1.0) < 1e-9 and r["dE_rel"] < 1e-5 and r["minG"] >= 0.0
        tail_list.append(r["E_tail10"])
    assert all(tail_list[i] > tail_list[i + 1] for i in range(len(tail_list) - 1))
    assert tail_list[0] / r_init["E_tail10"] > 0.98 and tail_list[-1] / r_init["E_tail10"] < 0.35

    s_crit = exact_collisional_action(K0, 1000.0, 1.00)
    r_lo = evolve_comoving_cascade_pde(s_crit, p_init=2.0, n_steps=120, N_y=600)
    r_hi = evolve_comoving_cascade_pde(s_crit, p_init=2.0, n_steps=240, N_y=1200)
    diff_nt = abs(r_hi["f_nt_E"] - r_lo["f_nt_E"])
    diff_t10 = abs(r_hi["E_tail10"] - r_lo["E_tail10"])
    print(f"  Co-moving PDE grid convergence (bg=1.00, s_max={s_crit:.2f}): "
          f"(120,600) E_NT={100*r_lo['f_nt_E']:.3f}% vs (240,1200) E_NT={100*r_hi['f_nt_E']:.3f}% "
          f"(diff_NT={100*diff_nt:.4f}%, diff_t10={100*diff_t10:.4f}%)")
    assert diff_nt < 0.002 and diff_t10 < 0.001

    tau_e = 3.0 * np.sqrt(M_E) * (T0_erg ** 1.5) / (4.0 * np.sqrt(2.0 * np.pi) * 1e10 * (E_CHG ** 4) * lnL)
    p_x = (0.22 / 0.10) * (1.0 + 2.0 * (0.25 ** 2))
    C_macro = 1.5 * np.sqrt(np.pi) * ((1.0 / tau_e) * p_x * (1e9 / VA))
    L_CF_km = (1e9 / C_macro) / 1e5
    r_macro = solve_steady_sc(C_macro, p_x, N=1400)
    r_meso = solve_steady_sc(C_macro * (100e5 / 1e9), p_x, N=1400)
    r_sub = solve_steady_sc(C_macro * (10e5 / 1e9), p_x, N=1400)
    print(f"\n  Scale-invariant sub-layer injection (X8.2, T_in=1.5 keV, L_CF={L_CF_km:.1f} km, p={p_x:.2f}):")
    print(f"    L_sub=10000 km (macro, C={C_macro:6.1f}): T_th={1.5*r_macro['T_th_over_Tin']:.2f}keV, E_NT={100*r_macro['f_nt_E']:5.2f}%, W_br={1.5*r_macro['T_th_over_Tin']*r_macro['x_br']:5.1f}keV")
    print(f"    L_sub=  100 km (meso,  C={C_macro*1e-2:6.2f}): T_th={1.5*r_meso['T_th_over_Tin']:.2f}keV, E_NT={100*r_meso['f_nt_E']:5.2f}%, W_br={1.5*r_meso['T_th_over_Tin']*r_meso['x_br']:5.1f}keV")
    print(f"    L_sub=   10 km (<L_CF, C={C_macro*1e-3:6.2f}): T_th={1.5*r_sub['T_th_over_Tin']:.2f}keV, E_NT={100*r_sub['f_nt_E']:5.2f}%, W_br={1.5*r_sub['T_th_over_Tin']*r_sub['x_br']:5.1f}keV")
    assert r_macro["f_nt_E"] < 0.01 and r_meso["f_nt_E"] > 0.14 and r_sub["f_nt_E"] > 0.20
    print("CHECK 5 PASSED.\n")


def main():
    t0 = time.time()
    verify_block1()
    verify_block2()
    verify_block3()
    verify_block4()
    verify_block5()
    dt = time.time() - t0
    print("=" * 84)
    print(f"ALL 5 VERIFICATION BLOCKS PASSED CLEANLY in {dt:.2f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
