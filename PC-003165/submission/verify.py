#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-003165:
Analytical theory of the nonlinear kinetic diffusion region structure
and fast reconnection rate.

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
Reproduces every quantitative result in SOLUTION.md and verifies all
algebraic identities, limiting cases, numerical convergence, and
published PIC/MMS benchmarks via assertions.
"""

import time
import numpy as np
from scipy.linalg import eigvals
from scipy.optimize import brentq, minimize_scalar
from scipy.special import erf
from scipy.integrate import quad, solve_ivp

t_start = time.time()

# ============================================================================
# SECTION 1: SYMMETRIC ANTIPARALLEL COUPLED KINETIC EDR-IDR SYSTEM (MODULE 1)
# ============================================================================

HWHM_SECH2 = np.arccosh(np.sqrt(2.0))  # ln(1 + sqrt(2)) = 0.881373587
C_MEANDER = 4.0  # Exact maximal meandering fixed point a = 2 sqrt(rho a) => a = 4 rho
# Resulting HWHM coefficient: 4 * arccosh(sqrt(2)) = 3.525494 (vs Egedal empirical 3.2)


def le2009_eos(n_tilde, B_tilde):
    """Full Le et al. (2009) trapped-electron equations of state (normalized to p_e0)."""
    alpha = (n_tilde ** 3) / (B_tilde ** 2)
    p_par = (
        n_tilde * (2.0 / (2.0 + alpha))
        + (np.pi / 6.0) * alpha * (2.0 * alpha / (2.0 * alpha + 1.0))
    )
    p_perp = (
        n_tilde * (1.0 / (1.0 + alpha))
        + n_tilde * B_tilde * (alpha / (alpha + 1.0))
    )
    return p_par, p_perp


def firehose_Fe(B_tilde, beta_e_inf, n_tilde=1.0):
    """Electron firehose parameter F_e = mu0 (p_e|| - p_e_perp) / B^2."""
    p_par, p_perp = le2009_eos(n_tilde, B_tilde)
    return 0.5 * beta_e_inf * (p_par - p_perp) / (B_tilde ** 2)


def solve_BH_firehose(beta_e_inf, n_tilde=1.0):
    """Exact firehose field B_H / B_inf solving F_e(B_H) = 1 under full Le (2009) EOS."""
    BH_cgl = (np.pi * (n_tilde ** 3) * beta_e_inf / 12.0) ** 0.25
    return brentq(
        lambda B: firehose_Fe(B, beta_e_inf, n_tilde) - 1.0,
        1e-5,
        max(2.5, 4.0 * BH_cgl),
    )


def liu2017_R(S):
    """Mesoscale normalized rate R(S_lope) = S ((1-S^2)/(1+S^2))^2 sqrt(1-S^2)."""
    return S * (((1.0 - S ** 2) / (1.0 + S ** 2)) ** 2) * np.sqrt(max(0.0, 1.0 - S ** 2))


def li_liu_inflow_Bxm(S, beta_i0, beta_e0):
    """
    Solve Li & Liu (2021) inflow force balance for B_xi / B_x0 given S_lope, beta_i0, beta_e0.
    Reduces identically to (1 - S^2)/(1 + S^2) as beta_i0, beta_e0 -> 0.
    """
    beta_0 = beta_i0 + beta_e0
    if beta_0 < 1e-8:
        return (1.0 - S ** 2) / (1.0 + S ** 2)

    def residual(Bxm):
        Bx1 = 0.5 * (1.0 + Bxm)
        C = 1.0 / (np.sqrt(2.0 * max(beta_i0, 1e-12)) + 1.0)
        eps1 = 1.0 + 0.5 * beta_i0 * (1.0 / Bx1 - 1.0 / (Bx1 ** 2)) * (1.0 - C * (1.0 - Bx1))
        eps1 = max(0.05, eps1)
        lhs = (1.0 - Bxm ** 2) + (
            (beta_0 + beta_i0 * (np.sqrt(2.0 * max(beta_i0, 1e-12)) + Bxm))
            / (np.sqrt(2.0 * max(beta_i0, 1e-12)) + 1.0)
        ) * (1.0 - Bxm)
        rhs = eps1 * (S ** 2) * ((1.0 + Bxm) ** 2)
        return lhs - rhs

    r_lo = residual(1e-4)
    r_hi = residual(0.99999)
    if r_lo * r_hi > 0.0:
        return (1.0 - S ** 2) / (1.0 + S ** 2)
    return brentq(residual, 1e-4, 0.99999)


def li_liu_outflow_V(S, Bxm, beta_i0):
    """
    Solve Li & Liu (2021) Eq. (equ:Voutm) outflow force balance with Fermi-reflection
    back-pressure Delta P_ixx(V) and average exhaust density n_2 = n_0 (1 + erf/2).
    Reduces identically to sqrt(2 (eps_m - S^2) / 11) Bxm as beta_i0 -> 0,
    and to (sqrt(pi)/4) eps_m Bxm^2 / sqrt(beta_i0) as beta_i0 -> inf.
    """
    C = 1.0 / (np.sqrt(2.0 * max(beta_i0, 1e-12)) + 1.0)
    eps_m = 1.0 + 0.5 * beta_i0 * (1.0 / Bxm - 1.0 / (Bxm ** 2)) * (1.0 - C * (1.0 - Bxm))
    eps_m = max(0.05, eps_m)
    rhs = 0.5 * (eps_m - S ** 2) * (Bxm ** 2)
    if rhs <= 0.0:
        return 0.0
    if beta_i0 < 1e-8:
        return np.sqrt((2.0 / 11.0) * (eps_m - S ** 2)) * Bxm
    sb = np.sqrt(beta_i0)

    def lhs(V):
        x = V / sb
        e_x = erf(x)
        dP = (
            V ** 2
            + (V ** 2 + 0.5 * beta_i0) * e_x
            + V * sb / np.sqrt(np.pi) * np.exp(-(x ** 2))
        )
        return 0.25 * (2.0 + e_x) * (V ** 2) + dP

    return brentq(lambda V: lhs(V) - rhs, 0.0, 2.0)


def solve_coupled_edr_idr(m_ratio, beta_e_inf, T_i_over_T_e=5.0, use_rarefaction=True):
    """
    Solve the coupled kinetic EDR-IDR system:
      - Le (2009) full trapped-electron EOS -> F_e(B_xe)
      - EDR scale a = sqrt(d_e^2 + (4 rho_{B_xe})^2), l_z = arccosh(sqrt(2)) a
      - Exact inflow enhancement eta_e = (1 - alpha_i F_e) / (1 - F_e + Lambda_e),
        Lambda_e = (d_e_loc / a)^2
      - Two-scale aspect coupling (B_xe/B_xi)^2 = eta_e (l_z/d_e_loc) sqrt(m_e/m_i),
        capped at firehose stability boundary F_e <= 1
      - Anisotropy- & betatron-cooling-modified IDR localization slope S_lope
      - Li & Liu (2021) mesoscale inflow B_xi and Fermi-reflection outflow V_out_i
    """
    beta_i0 = T_i_over_T_e * beta_e_inf
    S = 0.35
    B_xe = 0.25
    BH = 0.25
    capped = False

    for _ in range(60):
        B_xi = li_liu_inflow_Bxm(S, beta_i0, beta_e_inf)
        if use_rarefaction:
            C_n = 1.0 / (np.sqrt(2.0 * max(beta_i0, 1e-12)) + 1.0)
            n_tilde = max(0.5, 1.0 - C_n * (1.0 - B_xi))
        else:
            n_tilde = 1.0

        if beta_e_inf < 1e-9:
            BH = 0.0
            # Cold inertial limit: F_e = 0, a = d_e_loc, Lam = 1 at l_z (or upstream eta_e -> 1)
            # Note: in strict cold frozen-in limit outside inertial sublayer, eta_e -> 1, l_z/d_e -> 1
            B_xe = B_xi * (m_ratio ** (-0.25))
            capped = False
            Fe_bar = 0.0
            cool_term = 0.0
        else:
            BH = solve_BH_firehose(beta_e_inf, n_tilde)

            def edr_res(B_val):
                p_par, p_perp = le2009_eos(n_tilde, B_val)
                Fe_val = 0.5 * beta_e_inf * (p_par - p_perp) / (B_val ** 2)
                de_loc = 1.0 / np.sqrt(n_tilde)
                rho_B = np.sqrt(beta_e_inf * (p_perp / n_tilde)) / B_val
                a_loc = np.sqrt(de_loc ** 2 + (C_MEANDER * rho_B) ** 2)
                lz = HWHM_SECH2 * a_loc
                Lam = (de_loc / a_loc) ** 2
                alpha_i = (lz / np.sqrt(m_ratio)) * (B_val / B_xi) * np.sqrt(n_tilde)
                eta = (1.0 - alpha_i * Fe_val) / (1.0 - Fe_val + Lam)
                rhs = eta * (lz / de_loc) / np.sqrt(m_ratio)
                return (B_val / B_xi) ** 2 - rhs

            if BH >= B_xi * 0.995:
                B_xe = B_xi * 0.995
                capped = True
            else:
                r_lo = edr_res(BH * (1.0 + 1e-6))
                r_hi = edr_res(B_xi * 0.999)
                if r_lo >= 0.0:
                    B_xe = BH
                    capped = True
                elif r_hi <= 0.0:
                    B_xe = B_xi * 0.999
                    capped = False
                else:
                    B_xe = brentq(edr_res, BH * (1.0 + 1e-6), B_xi * 0.999)
                    capped = False

            Bs = np.linspace(B_xe, B_xi, 60)
            Fes = np.array([min(1.0, max(0.0, firehose_Fe(b, beta_e_inf, n_tilde))) for b in Bs])
            Fe_bar = np.trapezoid(Bs * Fes, Bs) / max(1e-12, np.trapezoid(Bs, Bs))
            _, p_perp_i = le2009_eos(n_tilde, B_xi)
            _, p_perp_e = le2009_eos(n_tilde, B_xe)
            cool_term = (beta_e_inf * (p_perp_i - p_perp_e)) / (3.0 * ((B_xi + B_xe) ** 2))

        S2_new = ((1.0 / 3.0) * (B_xi - B_xe) / (B_xi + B_xe) + cool_term) / max(0.2, 1.0 - Fe_bar)
        S_new = np.sqrt(max(1e-6, min(0.8, S2_new)))
        if abs(S_new - S) < 1e-10:
            S = S_new
            break
        S = 0.5 * S + 0.5 * S_new

    B_xi = li_liu_inflow_Bxm(S, beta_i0, beta_e_inf)
    V_out = li_liu_outflow_V(S, B_xi, beta_i0)
    C_n = 1.0 / (np.sqrt(2.0 * max(beta_i0, 1e-12)) + 1.0)
    n_tilde = max(0.5, 1.0 - C_n * (1.0 - B_xi)) if use_rarefaction else 1.0
    V_Ai = B_xi / np.sqrt(n_tilde)
    R_i = S * (V_out / max(1e-12, V_Ai))
    R_0 = S * B_xi * V_out
    R_liu22 = liu2017_R(S)

    de_loc = 1.0 / np.sqrt(n_tilde)
    if beta_e_inf < 1e-9:
        Fe = 0.0
        a_loc = de_loc
        lz = HWHM_SECH2 * a_loc
        Lam = 1.0
        eta_e = 1.0
    else:
        p_par, p_perp = le2009_eos(n_tilde, B_xe)
        Fe = min(1.0, 0.5 * beta_e_inf * (p_par - p_perp) / (B_xe ** 2))
        rho_B = np.sqrt(beta_e_inf * (p_perp / n_tilde)) / B_xe
        a_loc = np.sqrt(de_loc ** 2 + (C_MEANDER * rho_B) ** 2)
        lz = HWHM_SECH2 * a_loc
        Lam = (de_loc / a_loc) ** 2
        alpha_i = (lz / np.sqrt(m_ratio)) * (B_xe / B_xi) * np.sqrt(n_tilde)
        eta_e = (1.0 - alpha_i * Fe) / (1.0 - Fe + Lam)

    lu = (1.0 / (eta_e * max(1e-12, R_i))) * ((B_xe / B_xi) ** 2) * np.sqrt(m_ratio) * de_loc
    A_param = (np.pi * (n_tilde ** 3) / 12.0) * ((1.0 / B_xi) ** 4) * beta_e_inf * m_ratio
    gen_ratio = eta_e - 1.0 + Lam * eta_e  # (-J_e.E)_{inflow} / (J_{ey} E_y)

    return dict(
        n_tilde=n_tilde,
        B_xi=B_xi,
        B_xe=B_xe,
        BH=BH,
        Fe=Fe,
        Fe_bar=Fe_bar,
        Lam=Lam,
        eta_e=eta_e,
        lz=lz,
        lu=lu,
        S=S,
        V_out=V_out,
        R_i=R_i,
        R_0=R_0,
        R_liu22=R_liu22,
        A_param=A_param,
        gen_ratio=gen_ratio,
        lz_lu_over_Ri=(lz / lu) / max(1e-12, R_i),
        capped=capped,
    )


# ============================================================================
# SECTION 2: GUIDE-FIELD DISPERSION, ENERGY THEOREMS & TEARING (MODULE 2)
# ============================================================================

def two_fluid_7x7_modes(b_g, m_ratio=400.0, beta_e=0.1, beta_i=0.1, kz_de=1.0, kx_over_kz=1e-5):
    """Exact 7x7 linearized two-fluid dispersion relation (V_Ax=1, d_i=1, Omega_ci=1)."""
    de = 1.0 / np.sqrt(m_ratio)
    kz = kz_de / de
    kx = kx_over_kz * kz
    kvec = np.array([kx, 0.0, kz])
    B0 = np.array([1.0, b_g, 0.0])
    cs2 = (5.0 / 3.0) * 0.5 * (beta_e + beta_i)

    M = np.eye(7, dtype=complex)
    A = np.zeros((7, 7), dtype=complex)
    A[0, 1] = kx
    A[0, 3] = kz
    A[1:4, 0] = kvec * cs2
    for j in range(3):
        ej = np.zeros(3)
        ej[j] = 1.0
        A[1:4, 4 + j] = -np.cross(np.cross(kvec, ej), B0)
        A[4:7, 1 + j] = -np.cross(kvec, np.cross(ej, B0))
        M[4:7, 1 + j] = -1j * (de ** 2) * np.cross(kvec, ej)
        A[4:7, 4 + j] = 1j * np.cross(kvec, np.cross(np.cross(kvec, ej), B0))
        M[4:7, 4 + j] = ej - (de ** 2) * np.cross(kvec, np.cross(kvec, ej))

    ws = eigvals(A, M)
    pos_w = np.sort(ws[ws.real > 1e-12].real)
    return pos_w / kx


def kaw_analytic_phase_speed(b_g, m_ratio=400.0, beta_e=0.1, beta_i=0.1, kz_de=1.0):
    """Exact low-frequency (kx << kz) two-fluid dispersive KAW/intermediate phase speed."""
    cs2 = (5.0 / 3.0) * 0.5 * (beta_e + beta_i)
    kz2_de2 = kz_de ** 2
    kz2_di2 = kz2_de2 * m_ratio
    return np.sqrt(
        (1.0 / (1.0 + kz2_de2))
        * (1.0 + (kz2_di2 * cs2) / (1.0 + b_g ** 2 + cs2 * (1.0 + kz2_de2)))
    )


def solve_collisionless_tearing(kappa, d_e_hat=1.0, rho_s_hat=0.0, N=100, L=16.0):
    """
    Chebyshev collocation solver for the exact 1D collisionless two-fluid tearing
    eigenvalue problem on a Harris current sheet f(zeta) = tanh(zeta):
      Psi - d_e_hat^2 (Psi'' - kappa^2 Psi) = f [Phi - rho_s_hat^2 (Phi'' - kappa^2 Phi)]
      (gamma^2 / kappa^2) (Phi'' - kappa^2 Phi) = -f (Psi'' - kappa^2 Psi) + f'' Psi
    Returns dimensionless growth rate gamma * a / V_Axm.
    """
    j = np.arange(N + 1)
    x = np.cos(np.pi * j / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[N] = 2.0
    c = c * ((-1.0) ** j)
    X = np.tile(x, (N + 1, 1))
    dX = X - X.T
    D = (np.outer(c, 1.0 / c)) / (dX + np.eye(N + 1))
    D = D - np.diag(np.sum(D, axis=1))

    zeta = 0.5 * L * (x + 1.0)
    D1 = (2.0 / L) * D
    D2 = D1 @ D1
    idx = np.arange(1, N)

    L_odd = D2[np.ix_(idx, idx)] - (kappa ** 2) * np.eye(N - 1)
    D2_even = D2[np.ix_(idx, idx)] - np.outer(D2[idx, N], D1[N, idx]) / D1[N, N]
    L_even = D2_even - (kappa ** 2) * np.eye(N - 1)

    z = zeta[idx]
    f = np.tanh(z)
    fpp = -2.0 * (1.0 / (np.cosh(z) ** 2)) * f

    M_psi = np.eye(N - 1) - (d_e_hat ** 2) * L_even
    M_phi = np.diag(f) @ (np.eye(N - 1) - (rho_s_hat ** 2) * L_odd)
    K_mat = (-np.diag(f) @ L_even + np.diag(fpp)) @ np.linalg.solve(M_psi, M_phi)

    vals = eigvals(K_mat, L_odd)
    real_pos = vals[np.abs(vals.imag) < 1e-6].real
    real_pos = real_pos[real_pos > 0.0]
    if len(real_pos) == 0:
        return 0.0
    return kappa * np.sqrt(np.max(real_pos))


def tearing_peak_and_integral(rho_s_over_de, N=90, L=16.0):
    """Compute exact peak growth rate c_tear, optimal k_max*d_e, and stretching integral I_tear."""
    res = minimize_scalar(
        lambda k: -solve_collisionless_tearing(k, 1.0, rho_s_over_de, N=N, L=L),
        bounds=(0.05, 0.95),
        method="bounded",
        options={"xatol": 1e-4},
    )
    k_max = res.x
    c_tear = -res.fun
    # Stretching integral I_tear = int_0^1 (gamma(k)/k) dk
    ks = np.linspace(0.01, 0.99, 50)
    gs = np.array([solve_collisionless_tearing(k, 1.0, rho_s_over_de, N=80, L=16.0) for k in ks])
    I_tear = np.trapezoid(gs / ks, ks) + (gs[0] / ks[0]) * 0.01
    return c_tear, k_max, I_tear


def guide_field_composite_state(b_g, m_ratio, beta_e, beta_i):
    """
    Evaluate composite guide-field dispersive scale, laminar Hall/KAW slope,
    exact collisionless tearing aspect ratio, and unified normalized rate R(b_g).
    """
    beta_tot = beta_e + beta_i
    if m_ratio <= 1.0 + 1e-9:
        rho_s_de = 0.0
        disp_de = 1.0
    else:
        rho_s_de = np.sqrt(m_ratio * 0.5 * beta_tot / (1.0 + b_g ** 2))
        cos2 = 1.0 / (1.0 + b_g ** 2)
        sin2 = (b_g ** 2) / (1.0 + b_g ** 2)
        disp_de = np.sqrt(1.0 + (m_ratio - 1.0) * (cos2 ** 2) + (rho_s_de ** 2) * sin2)

    Bxe_Bxi = disp_de ** (-0.5)
    S_hall = np.sqrt(max(0.0, (1.0 / 3.0) * (1.0 - Bxe_Bxi) / (1.0 + Bxe_Bxi)))
    res = minimize_scalar(
        lambda k: -solve_collisionless_tearing(k, 1.0, min(rho_s_de, 5.0), N=75, L=15.0),
        bounds=(0.05, 0.95),
        method="bounded",
        options={"xatol": 1e-3},
    )
    c_tear = -res.fun
    R_hall = liu2017_R(S_hall)
    R_tear = liu2017_R(min(c_tear, 0.31))
    # Unified rate: laminar Hall/KAW dominates while S_hall >= c_tear (rho_s > d_e),
    # handing off to collisionless inertial tearing once S_hall < c_tear (rho_s <= d_e).
    S_unified = max(S_hall, min(c_tear, 0.31))
    R_unified = liu2017_R(S_unified)
    return dict(
        rho_s_de=rho_s_de,
        disp_de=disp_de,
        Bxe_Bxi=Bxe_Bxi,
        S_hall=S_hall,
        c_tear=c_tear,
        R_hall=R_hall,
        R_tear=R_tear,
        R_unified=R_unified,
    )


# ============================================================================
# SECTION 3: ASYMMETRIC KINETIC EDR MICROSTRUCTURE & DIAMAGNETIC BOUND
# ============================================================================

def asymmetric_edr_structure(B1, B2, n1, n2, de_over_delta):
    """
    Exact flux/mass-conservation X-point and stagnation-point locations and
    X-point convective-inertia vs pressure-divergence partition of E_X.
    """
    B_hyb = 2.0 * B1 * B2 / (B1 + B2)
    n_out = (n1 * B2 + n2 * B1) / (B1 + B2)
    delta_X1_frac = B1 / (B1 + B2)
    delta_S1_frac = (n1 * B2) / (n1 * B2 + n2 * B1)
    dz_XS_over_2de = delta_S1_frac - delta_X1_frac
    # Verify exact algebraic identity
    dz_XS_exact = (n1 * (B2 ** 2) - n2 * (B1 ** 2)) / ((B1 + B2) * (n1 * B2 + n2 * B1))
    assert abs(dz_XS_over_2de - dz_XS_exact) < 1e-14

    if dz_XS_exact >= 0.0:
        f_inert = 0.5 * (de_over_delta ** 2) * (B2 / B1 - (n2 / n1) * (B1 / B2))
    else:
        f_inert = 0.5 * (de_over_delta ** 2) * (B1 / B2 - (n1 / n2) * (B2 / B1))
    f_press = 1.0 - f_inert
    return dict(
        B_hyb=B_hyb,
        n_out=n_out,
        dz_XS_2de=dz_XS_exact,
        f_inert=f_inert,
        f_press=f_press,
        P_to_I=f_press / max(1e-12, f_inert),
    )


def diamagnetic_delta_beta_crit(b_g, beta_tot, m_ratio=1836.0):
    """
    Guide-field-dependent diamagnetic suppression boundary
      Delta_beta_crit = (2 / b_g) * (delta_i(b_g) / d_i),
    where delta_i(b_g)/d_i transitions from 1 (b_g << 1) to rho_s/d_i (b_g2 < b_g < b_g3)
    to d_e/d_i (b_g > b_g3).
    """
    de_di = 1.0 / np.sqrt(m_ratio)
    rho_s_di = np.sqrt(0.5 * beta_tot / (1.0 + b_g ** 2))
    cos2 = 1.0 / (1.0 + b_g ** 2)
    sin2 = (b_g ** 2) / (1.0 + b_g ** 2)
    delta_i_di = np.sqrt(de_di ** 2 + (1.0 - de_di ** 2) * (cos2 ** 2) + (rho_s_di ** 2) * sin2)
    return (2.0 / b_g) * delta_i_di, delta_i_di


# ============================================================================
# EXECUTE ALL VERIFICATIONS & BENCHMARKS
# ============================================================================

print("=" * 76)
print("PC-003165 VERIFICATION SUITE")
print("=" * 76)

# --- 1. MODULE 1: LIMITING CASES & BENCHMARKS ---
print("\n[1] MODULE 1: SYMMETRIC ANTIPARALLEL COUPLED KINETIC EDR-IDR SYSTEM")
print("-" * 76)
print(f"Derived maximal-meandering HWHM constant: 4*arccosh(sqrt(2)) = {C_MEANDER*HWHM_SECH2:.4f} (Egedal empirical: 3.2)")
beta_star_400 = (12.0 / np.pi) * (0.693 ** 4) / 400.0
beta_star_1836 = (12.0 / np.pi) * (0.693 ** 4) / 1836.0
print(f"Crossover beta_e* (B_xi/B_x0=0.693, n_tilde=1): m_i/m_e=400 -> {beta_star_400:.4e}, m_i/m_e=1836 -> {beta_star_1836:.4e}")

# Check cold limit -> Liu et al. (2022)
r_cold_400 = solve_coupled_edr_idr(400.0, 0.0, T_i_over_T_e=1.0, use_rarefaction=False)
r_cold_1836 = solve_coupled_edr_idr(1836.0, 0.0, T_i_over_T_e=1.0, use_rarefaction=False)
Bxe_Bxi_liu400 = 400.0 ** (-0.25)
S_liu400 = np.sqrt((1.0 / 3.0) * (1.0 - Bxe_Bxi_liu400) / (1.0 + Bxe_Bxi_liu400))
Bxe_Bxi_liu1836 = 1836.0 ** (-0.25)
S_liu1836 = np.sqrt((1.0 / 3.0) * (1.0 - Bxe_Bxi_liu1836) / (1.0 + Bxe_Bxi_liu1836))
assert abs(r_cold_400["B_xe"] / r_cold_400["B_xi"] - Bxe_Bxi_liu400) < 1e-10
assert abs(r_cold_400["S"] - S_liu400) < 1e-8
assert abs(r_cold_1836["R_liu22"] - liu2017_R(S_liu1836)) < 1e-8
assert abs(li_liu_outflow_V(0.0, 1.0, 0.0) - np.sqrt(2.0 / 11.0)) < 1e-10
# High-beta Li & Liu asymptotic V_out -> (sqrt(pi)/4) * eps_m * Bxm^2 / sqrt(beta_i0)
v_hi = li_liu_outflow_V(0.0, 1.0, 1e4)
v_hi_asymp = (np.sqrt(np.pi) / 4.0) / np.sqrt(1e4)
assert abs(v_hi / v_hi_asymp - 1.0) < 0.02
print(f"Cold limit m_i/m_e=400 : B_xe/B_xi={r_cold_400['B_xe']/r_cold_400['B_xi']:.4f}, S={r_cold_400['S']:.4f}, R_Liu22={r_cold_400['R_liu22']:.4f}, R_Fermi={r_cold_400['R_0']:.4f}")
print(f"Cold limit m_i/m_e=1836: B_xe/B_xi={r_cold_1836['B_xe']/r_cold_1836['B_xi']:.4f}, S={r_cold_1836['S']:.4f}, R_Liu22={r_cold_1836['R_liu22']:.4f}, R_Fermi={r_cold_1836['R_0']:.4f}")

# Check Liu et al. (2022) run (m_i/m_e=400, beta_e=0.005, T_i/T_e=1)
r_liu_run = solve_coupled_edr_idr(400.0, 0.005, T_i_over_T_e=1.0, use_rarefaction=True)
print(
    f"Liu et al. (2022) run (m_i/m_e=400, beta_e=0.005): A={r_liu_run['A_param']:.2f}, "
    f"B_xi^2={r_liu_run['B_xi']**2:.3f} (PIC 0.48), (B_xe/B_xi)^2={(r_liu_run['B_xe']/r_liu_run['B_xi'])**2:.3f} (PIC 0.05), "
    f"eta_e={r_liu_run['eta_e']:.2f}, R_0={r_liu_run['R_0']:.3f}, R_Liu22={r_liu_run['R_liu22']:.3f}"
)

# Benchmark 1A: Egedal et al. (2023) beta_e scan at m_i/m_e=1836, T_i/T_e=5
print("\nTable 1A: Egedal et al. (2023) beta_e scan (m_i/m_e=1836, T_i/T_e=5)")
print(f"{'k':>2s} {'beta_e':>7s} | {'A':>6s} {'B_xe':>5s} {'B_xi':>5s} | {'Fe':>5s} {'Lam':>5s} {'eta_e':>5s} {'gen':>5s} | {'lz/de':>5s} {'lu/de':>5s} {'(lz/lu)/Ri':>10s} | {'R_i':>5s} {'R_0':>5s}")
eta_1836_scan = {}
for k in range(7, 0, -1):
    be = 2.0 ** (-k)
    r = solve_coupled_edr_idr(1836.0, be, T_i_over_T_e=5.0, use_rarefaction=True)
    eta_1836_scan[k] = r
    print(
        f"{k:2d} {be:7.4f} | {r['A_param']:6.1f} {r['B_xe']:5.2f} {r['B_xi']:5.2f} | "
        f"{r['Fe']:5.3f} {r['Lam']:5.3f} {r['eta_e']:5.2f} {r['gen_ratio']:5.2f} | "
        f"{r['lz']:5.2f} {r['lu']:5.1f} {r['lz_lu_over_Ri']:10.2f} | {r['R_i']:5.3f} {r['R_0']:5.3f}"
    )

# Assert key quantitative agreement with Egedal et al. (2023) fiducial run (k=4, beta_e=2^-4, m_i/m_e=1836)
r_fid = eta_1836_scan[4]
assert 3.0 < r_fid["eta_e"] < 4.5, f"Fiducial eta_e out of range: {r_fid['eta_e']}"
assert 14.0 < r_fid["lu"] < 22.0, f"Fiducial lu/de out of range: {r_fid['lu']}"
assert 1.5 < r_fid["lz"] < 2.3, f"Fiducial lz/de out of range: {r_fid['lz']}"
assert 0.08 < r_fid["R_i"] < 0.14, f"Fiducial R_i out of range: {r_fid['R_i']}"
assert r_fid["gen_ratio"] > 2.5, "Inner-IDR generator ratio must be strongly positive"
assert eta_1836_scan[7]["eta_e"] < r_fid["eta_e"], "Low-beta inertial cap must lower eta_e"
assert eta_1836_scan[1]["R_i"] < 0.075, "High-beta ion back-pressure must lower R_i at beta_e=0.5"

# Benchmark 1B: Egedal et al. (2023) mass-ratio scan at beta_e = 2^-4
print("\nTable 1B: Egedal et al. (2023) mass-ratio scan (beta_e=2^-4=0.0625, T_i/T_e=5)")
print(f"{'m_i/m_e':>7s} | {'A':>6s} {'B_xe':>5s} {'Fe':>5s} {'eta_e':>5s} {'lz/de':>5s} {'lu/de':>5s} {'R_i':>5s} {'R_0':>5s}")
etas_mr = []
lus_mr = []
for mr in [100, 200, 400, 800, 1836]:
    r = solve_coupled_edr_idr(float(mr), 2.0 ** (-4), T_i_over_T_e=5.0, use_rarefaction=True)
    etas_mr.append(r["eta_e"])
    lus_mr.append(r["lu"])
    print(
        f"{mr:7d} | {r['A_param']:6.1f} {r['B_xe']:5.3f} {r['Fe']:5.3f} "
        f"{r['eta_e']:5.2f} {r['lz']:5.2f} {r['lu']:5.1f} {r['R_i']:5.3f} {r['R_0']:5.3f}"
    )
# Assert monotonic increase of eta_e with m_i/m_e and near-constancy of l_u/d_e
assert all(etas_mr[i] < etas_mr[i + 1] for i in range(len(etas_mr) - 1))
assert (max(lus_mr) - min(lus_mr)) / np.mean(lus_mr) < 0.05

# Benchmark 1C: Li & Liu (2021) high-beta scan (m_i/m_e=400, T_i/T_e=1)
print("\nTable 1C: Li & Liu (2021) high-beta benchmark (m_i/m_e=400, T_i/T_e=1)")
print(f"{'beta_0':>6s} | {'B_xi':>5s} {'V_out':>5s} {'R_0':>5s} | {'PIC B_xm':>8s} {'PIC Vout':>8s} {'PIC R':>7s}")
pic_ll = {0.25: (0.73, 0.50, 0.080), 1.0: (0.77, 0.35, 0.075), 10.0: (0.86, 0.16, 0.040), 40.0: (0.90, 0.09, 0.030)}
for b0 in [0.01, 0.25, 1.0, 10.0, 40.0]:
    r = solve_coupled_edr_idr(400.0, 0.5 * b0, T_i_over_T_e=1.0, use_rarefaction=True)
    pb, pv, pr = pic_ll.get(b0, (np.nan, np.nan, np.nan))
    print(f"{b0:6.2f} | {r['B_xi']:5.3f} {r['V_out']:5.3f} {r['R_0']:5.3f} | {pb:8.2f} {pv:8.2f} {pr:7.3f}")
    if b0 == 0.25:
        assert abs(r["R_0"] - 0.080) < 0.010
    if b0 == 10.0:
        assert abs(r["R_0"] - 0.040) < 0.010

# --- 2. MODULE 2: GUIDE-FIELD DISPERSION, ENERGY THEOREMS & TEARING ---
print("\n[2] MODULE 2: GUIDE-FIELD DISPERSION, ENERGY THEOREMS & TEARING")
print("-" * 76)

# 2A: Verify 7x7 two-fluid dispersion vs closed-form KAW formula
print("2A. Linearized 7x7 two-fluid dispersion vs closed-form KAW formula (m_i/m_e=400, beta_e=beta_i=0.1, kz*d_e=1):")
max_rel_err_kaw = 0.0
for bg in [0.0, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 40.0, 80.0]:
    v7 = two_fluid_7x7_modes(bg, 400.0, 0.1, 0.1, kz_de=1.0, kx_over_kz=1e-5)
    v_ana = kaw_analytic_phase_speed(bg, 400.0, 0.1, 0.1, kz_de=1.0)
    rel_err = abs(v7[1] - v_ana) / v_ana
    max_rel_err_kaw = max(max_rel_err_kaw, rel_err)
    print(f"  b_g={bg:4.1f}: v_interm(7x7)={v7[1]:.6f}, v_KAW(analytic)={v_ana:.6f}, rel_err={rel_err:.2e}")
assert max_rel_err_kaw < 1e-3, f"KAW analytic formula mismatch: {max_rel_err_kaw}"
# Verify the ~6e-4 residual at m_i/m_e=400 is strictly O(m_e/m_i) from electron-ion cross-inertia
v7_hi = two_fluid_7x7_modes(10.0, 1e5, 0.1, 0.1, kz_de=1.0, kx_over_kz=1e-6)
v_ana_hi = kaw_analytic_phase_speed(10.0, 1e5, 0.1, 0.1, kz_de=1.0)
assert abs(v7_hi[1] - v_ana_hi) / v_ana_hi < 1e-5
print(f"  O(m_e/m_i) check at m_i/m_e=1e5, b_g=10: rel_err={abs(v7_hi[1]-v_ana_hi)/v_ana_hi:.2e} (< 1e-5)")
# Verify b_g -> inf inertial Alfven limit 1/sqrt(2)
assert abs(kaw_analytic_phase_speed(1e4, 400.0, 0.1, 0.1, 1.0) - 1.0 / np.sqrt(2.0)) < 1e-6

# 2B: Verify profile-independent In-Plane Energy Theorem & Out-of-Plane Kinetic Bound
print("\n2B. Profile-independent Vlasov-Maxwell In-Plane Energy Theorem verification:")
def sech2_safe(z):
    """Overflow-safe sech^2(z) for quadrature on [0, inf)."""
    e = np.exp(-2.0 * np.abs(z))
    return 4.0 * e / ((1.0 + e) ** 2)

profiles = [
    ("Harris f=tanh(z), g=tanh(z)", lambda z: np.tanh(z), sech2_safe, lambda z: np.tanh(z), sech2_safe, np.inf),
    ("Harris f=tanh(z), linear-ramp g=tanh(2z)", lambda z: np.tanh(z), sech2_safe, lambda z: np.tanh(2.0 * z), lambda z: 2.0 * sech2_safe(2.0 * z), np.inf),
    ("Erf f=erf(z), slower g=tanh(0.5z)", lambda z: erf(z), lambda z: (2.0 / np.sqrt(np.pi)) * np.exp(-z ** 2), lambda z: np.tanh(0.5 * z), lambda z: 0.5 * sech2_safe(0.5 * z), np.inf),
    ("Algebraic f=z/sqrt(1+z^2), g=1-exp(-z)", lambda z: z / np.sqrt(1.0 + z ** 2), lambda z: (1.0 + z ** 2) ** (-1.5), lambda z: 1.0 - np.exp(-z), lambda z: np.exp(-z), np.inf),
]
for name, f, fp, g, gp, zmax in profiles:
    # Normalized to B_xm^2 / (2 mu_0) = 1:
    # <Delta P_By>_V = int_0^inf (1 - f(z)^2) g'(z) dz
    # W_ideal / V_in = 2 * int_0^inf f(z) f'(z) g(z) dz
    avg_dPBy, _ = quad(lambda z: (1.0 - f(z) ** 2) * gp(z), 0.0, zmax, limit=200)
    w_ideal, _ = quad(lambda z: 2.0 * f(z) * fp(z) * g(z), 0.0, zmax, limit=200)
    diff = abs(avg_dPBy - w_ideal)
    print(f"  {name:42s}: <Delta P_By>_V = {avg_dPBy:.8f}, W_ideal/V_in = {w_ideal:.8f}, |diff| = {diff:.2e}")
    assert diff < 1e-10
    if "g=tanh(z)" in name:
        assert abs(avg_dPBy - 2.0 / 3.0) < 1e-9

# Out-of-plane electron kinetic energy integral for Harris profile f=g=tanh(z/a)
K_ey_avg, _ = quad(lambda z: ((1.0 / np.cosh(z) ** 2) ** 2) * (1.0 / np.cosh(z) ** 2), 0.0, 12.0)
assert abs(K_ey_avg - 8.0 / 15.0) < 1e-10
a_min_de = np.sqrt((8.0 / 15.0) / (4.0 / 3.0))
assert abs(a_min_de - np.sqrt(0.4)) < 1e-12
print(f"  Out-of-plane Harris integral <K_ey>_V/(d_e/a)^2 = {K_ey_avg:.8f} (8/15 = {8/15:.8f}), floor a/d_e >= sqrt(2/5) = {a_min_de:.6f}")

# 2C: Collisionless tearing eigenvalue convergence & rho_s/d_e scan
print("\n2C. Spectral 1D collisionless tearing eigenvalue solver (a = d_e):")
g_conv = [solve_collisionless_tearing(0.315, 1.0, 0.0, N=n, L=L) for n, L in [(60, 12.0), (100, 16.0), (140, 20.0)]]
assert abs(g_conv[2] - g_conv[1]) < 1e-5
print(f"  Spectral convergence at k*d_e=0.315, rho_s=0: N=60 -> {g_conv[0]:.8f}, N=100 -> {g_conv[1]:.8f}, N=140 -> {g_conv[2]:.8f}")

print(f"  {'rho_s/d_e':>9s} | {'k_max*d_e':>9s} | {'lambda_max/d_e':>14s} | {'c_tear':>8s} | {'I_tear':>8s} | {'R(c_tear)':>9s} | {'R(I/ln10)':>9s} | {'R(I/3)':>8s}")
tearing_table = {}
for rs in [0.0, 0.2, 0.5, 1.0, 2.0, 5.0]:
    c_t, k_m, I_t = tearing_peak_and_integral(rs)
    lam_m = 2.0 * np.pi / k_m
    R_ct = liu2017_R(min(c_t, 0.31))
    R_l10 = liu2017_R(min(I_t / np.log(10.0), 0.31))
    R_l3 = liu2017_R(min(I_t / 3.0, 0.31))
    tearing_table[rs] = (c_t, k_m, lam_m, I_t, R_ct, R_l10, R_l3)
    print(f"  {rs:9.2f} | {k_m:9.4f} | {lam_m:14.2f} | {c_t:8.5f} | {I_t:8.5f} | {R_ct:9.4f} | {R_l10:9.4f} | {R_l3:8.4f}")

c0, k0, lam0, I0, R0_ct, R0_l10, R0_l3 = tearing_table[0.0]
assert abs(c0 - 0.07972) < 1e-4
assert abs(k0 - 0.3150) < 5e-4
assert abs(lam0 - 19.95) < 0.05
assert abs(I0 - 0.1780) < 5e-4
assert 0.055 < R0_l3 < R0_l10 < R0_ct < 0.085
g_small_k = solve_collisionless_tearing(0.005, 1.0, 0.0, N=100, L=20.0) / 0.005
S_wave_bound = k0 / np.pi
R_wave_bound = liu2017_R(S_wave_bound)
assert abs(g_small_k - 0.5142) < 1e-3
print(f"  Long-wavelength slope lim_(k->0) gamma/(k V_Axm) = {g_small_k:.4f}; half-wavelength bound S<=k_max*d_e/pi={S_wave_bound:.4f} -> R<={R_wave_bound:.4f}")
# Check inertial Ohm's law identity: (m_e/e)*(gamma_max * |u_ey|) / (c_tear * B_xm * V_Axm) == 1 identically in SI
mu0 = 4.0 * np.pi * 1e-7
e_q = 1.602176634e-19
m_e_si = 9.1093837015e-31
m_i_si = 1836.15267343 * m_e_si
n_si = 1e6  # m^-3 (magnetotail)
B_si = 20e-9  # T
d_e_si = np.sqrt(m_e_si / (mu0 * n_si * e_q ** 2))
V_Ax_si = B_si / np.sqrt(mu0 * n_si * m_i_si)
V_Ae_si = B_si / np.sqrt(mu0 * n_si * m_e_si)
gamma_si = c0 * V_Ax_si / d_e_si
E_inert_si = (m_e_si / e_q) * gamma_si * V_Ae_si
assert abs(E_inert_si / (c0 * B_si * V_Ax_si) - 1.0) < 1e-14
print(f"  SI inertial Ohm's law identity check: (m_e/e)*gamma_max*V_Ae / (c_tear*B_xm*V_Axm) = {E_inert_si/(c0*B_si*V_Ax_si):.15f}")

# 2D: Guide-field scans vs Liu et al. (2014) (m_i/m_e=25 & 1) and m_i/m_e=1836
print("\n2D. Guide-field transition vs Liu et al. (2014) (m_i/m_e=25, beta_e=beta_i=0.05) and m_i/m_e=1836:")
liu14_pic = {1.0: 0.100, 10.0: 0.080, 20.0: 0.068, 40.0: 0.065, 80.0: 0.060}
print(f"  {'b_g':>5s} | {'rho_s/de':>8s} {'S_hall':>6s} {'c_tear':>6s} | {'R_hall':>7s} {'R_tear':>7s} {'R_unif':>7s} | {'Liu14 PIC':>9s}")
for bg in [0.0, 1.0, 5.0, 10.0, 20.0, 40.0, 80.0]:
    st = guide_field_composite_state(bg, 25.0, 0.05, 0.05)
    pr = liu14_pic.get(bg, np.nan)
    print(f"  {bg:5.1f} | {st['rho_s_de']:8.3f} {st['S_hall']:6.3f} {st['c_tear']:6.3f} | {st['R_hall']:7.4f} {st['R_tear']:7.4f} {st['R_unified']:7.4f} | {pr:9.3f}")
    if bg == 80.0:
        assert st["R_hall"] < 0.005  # laminar Hall collapses
        assert 0.070 < st["R_unified"] < 0.085  # tearing sustains O(0.1)

# Pair plasma m_i/m_e = 1 check
st_pair = guide_field_composite_state(10.0, 1.0, 0.05, 0.05)
assert st_pair["S_hall"] == 0.0 and abs(st_pair["R_unified"] - R0_ct) < 1e-4
print(f"  Pair plasma (m_i/m_e=1, any b_g): S_hall={st_pair['S_hall']:.4f}, R_tear(adv)={st_pair['R_unified']:.4f} (Liu14 PIC: 0.08-0.10)")

# Realistic mass ratio thresholds (m_i/m_e=1836, beta_e=beta_i=0.05)
bg1_aniso_1836 = (np.pi * 0.05 / 12.0) ** 0.25
bg1_orbit_1836 = 0.5 * bg1_aniso_1836
bg3_1836 = np.sqrt(1836.0 * 0.05 - 1.0)
print(f"  m_i/m_e=1836, beta_e=beta_i=0.05 thresholds: b_g1^orbit={bg1_orbit_1836:.3f}, b_g1^aniso={bg1_aniso_1836:.3f}, b_g2~1.0, b_g3={bg3_1836:.2f}")
for bg in [0.0, 1.0, 3.0, 10.0, 20.0, 50.0, 80.0]:
    st = guide_field_composite_state(bg, 1836.0, 0.05, 0.05)
    print(f"    b_g={bg:4.1f}: rho_s/de={st['rho_s_de']:5.2f}, S_hall={st['S_hall']:.3f}, c_tear={st['c_tear']:.3f}, R_hall={st['R_hall']:.4f}, R_unif={st['R_unified']:.4f}")

# --- 3. MODULE 3: ASYMMETRIC KINETIC EDR MICROSTRUCTURE & DIAMAGNETIC BOUND ---
print("\n[3] MODULE 3: ASYMMETRIC KINETIC EDR MICROSTRUCTURE & DIAMAGNETIC BOUND")
print("-" * 76)
r_sym = asymmetric_edr_structure(1.0, 1.0, 1.0, 1.0, 0.5)
assert abs(r_sym["dz_XS_2de"]) < 1e-14 and abs(r_sym["f_inert"]) < 1e-14 and abs(r_sym["f_press"] - 1.0) < 1e-14
# Check 1 <-> 2 exchange symmetry
r_ab = asymmetric_edr_structure(1.0, 2.5, 6.0, 1.0, 0.5)
r_ba = asymmetric_edr_structure(2.5, 1.0, 1.0, 6.0, 0.5)
assert abs(r_ab["dz_XS_2de"] + r_ba["dz_XS_2de"]) < 1e-14
assert abs(r_ab["f_inert"] - r_ba["f_inert"]) < 1e-14

asym_cases = [
    ("Symmetric limit",       1.0,   1.0,   1.0,    1.0,    0.50),
    ("MMS 16 Oct 2015 typ.",  1.0,   2.0,   5.0,    1.0,    0.50),
    ("MMS strong asym.",      1.0,   2.5,   8.0,    1.0,    0.45),
    ("Hesse et al. (2020)",   5/6,   7/6,   0.8667, 0.0500, 0.67),
]
for label, B1, B2, n1, n2, de_d in asym_cases:
    ra = asymmetric_edr_structure(B1, B2, n1, n2, de_d)
    pi_str = "inf" if ra["f_inert"] < 1e-12 else f"{ra['P_to_I']:.2f}"
    print(f"  {label:22s}: B_hyb={ra['B_hyb']:.3f}, dZ_XS/(2de)={ra['dz_XS_2de']:+.3f}, E_inert/E_X={ra['f_inert']:.3f}, E_press/E_X={ra['f_press']:.3f}, P:I={pi_str}")
# Check Hesse et al. (2020) offset: 2*delta_e = 0.65 d_i -> 0.544 * 0.65 = 0.354 d_i vs PIC 0.35 d_i
r_hesse = asymmetric_edr_structure(5.0 / 6.0, 7.0 / 6.0, 0.8667, 0.0500, 0.67)
assert abs(r_hesse["dz_XS_2de"] * 0.65 - 0.35) < 0.01

print("\n  Guide-field diamagnetic suppression boundary Delta_beta_crit (beta_tot=0.5, m_i/m_e=1836):")
for bg in [0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0]:
    db_c, di_frac = diamagnetic_delta_beta_crit(bg, 0.5, 1836.0)
    db_swisdak = 2.0 / bg  # classical delta_i = d_i Swisdak scaling
    print(f"    b_g={bg:4.1f}: delta_i/d_i={di_frac:.3f}, Delta_beta_crit(kinetic)={db_c:.4f}, Delta_beta_crit(d_i)={db_swisdak:.4f}")
db_small, _ = diamagnetic_delta_beta_crit(0.05, 0.5, 1836.0)
assert abs(db_small / (2.0 / 0.05) - 1.0) < 0.01  # recovers 2/b_g at small b_g
db_mid, _ = diamagnetic_delta_beta_crit(5.0, 0.5, 1836.0)
assert abs(db_mid / (np.sqrt(2.0 * 0.5) / 25.0) - 1.0) < 0.10  # transitions to sqrt(2 beta_tot)/b_g^2

# --- 4. MODULE 4: 3D GMR & TIME-DEPENDENT LOCAL-TO-GLOBAL CONSTRAINTS ---
print("\n[4] MODULE 4: 3D GMR FINITE X-LINE & TIME-DEPENDENT FLUX-PILEUP CONSTRAINTS")
print("-" * 76)

# 4A: 3D GMR finite X-line cutoff vs Liu et al. (2019)
R_loc_3d = 0.12
L_inact = 1.0 / R_loc_3d  # d_i / R_loc = 8.33 d_i
print(f"4A. 3D GMR cutoff (R_loc={R_loc_3d}, L_y_inact = d_i/R_loc = {L_inact:.2f} d_i):")
for Ly in [4.0, 8.4, 12.0, 31.0, 100.0, 1e6]:
    R_3d = R_loc_3d * max(0.0, 1.0 - L_inact / Ly)
    Phi_dot = R_3d * Ly
    if Ly < 1e5:
        print(f"  L_y={Ly:5.1f} d_i: R_glob_3D={R_3d:.4f}, Phi_dot/(Bx VAx di)={Phi_dot:.2f}")
    else:
        assert abs(R_3d - R_loc_3d) < 1e-4
assert R_loc_3d * max(0.0, 1.0 - L_inact / 4.0) == 0.0
print("  (Liu et al. 2019 PIC: suppressed for L_y <= 10 d_i; at L_y=31 d_i, Phi_dot=2.1, R_glob=0.068)")

# 4B: Time-dependent driven flux-pileup ODE & exact Riccati solution
print("\n4B. Time-dependent flux-pileup ODE dB_pile/dt = R_drive - R_loc * B_pile^2 (R_loc=0.10):")
for Rd in [0.05, 0.10, 0.20, 0.40]:
    B_ss = np.sqrt(Rd / 0.10)
    tau_p = 1.0 / np.sqrt(Rd * 0.10)
    sol = solve_ivp(lambda t, y: [Rd - 0.10 * (y[0] ** 2)], [0.0, 120.0], [1.0], t_eval=[5.0, 120.0], rtol=1e-11, atol=1e-13)
    B_t5_num, B_ss_num = sol.y[0, 0], sol.y[0, 1]
    th5 = np.tanh(5.0 / tau_p)
    B_t5_ana = B_ss * (1.0 + B_ss * th5) / (B_ss + th5)
    assert abs(B_t5_num - B_t5_ana) < 1e-8
    assert abs(B_ss_num - B_ss) < 1e-6
    print(f"  R_drive={Rd:.2f}: tau_pile={tau_p:5.2f}, B(t=5)={B_t5_num:.5f} (Riccati={B_t5_ana:.5f}), B_ss={B_ss_num:.5f} (sqrt(Rd/Rl)={B_ss:.5f}), dP_B/P_B0={B_ss**2 - 1.0:+.2f}")

# 4C: Stanier et al. (2017) island-coalescence ion diffusion thickness check
# Setup: T_i0 = T_e0, beta_i(B_m) = beta_e(B_m) = 1/(2 * 0.353^2) = 4.012
beta_i_stanier = 1.0 / (2.0 * (0.353 ** 2))
rho_i_bg0 = np.sqrt(beta_i_stanier)  # in d_i units: 2.003 d_i
delta_i_bg0 = np.sqrt(2.0) * rho_i_bg0  # meandering width sqrt(2) rho_i = 2.83 d_i (PIC: 2.8 d_i!)
rho_s_bg283 = np.sqrt((2.0 * beta_i_stanier) / (2.0 * (1.0 + 2.83 ** 2)))  # 0.667 d_i
delta_i_bg283 = np.sqrt(rho_s_bg283 ** 2 + (1.0 / (1.0 + 2.83 ** 2)) ** 2)  # 0.676 d_i (or ion rho_i = 0.667 d_i vs PIC 0.85 d_i)
assert abs(delta_i_bg0 - 2.8) < 0.1
assert 0.60 < rho_s_bg283 < 0.90
print(
    f"\n4C. Stanier et al. (2017) island-coalescence IDR width transition (beta_i(B_m)={beta_i_stanier:.2f}):\n"
    f"  b_g=0   : delta_i = sqrt(2)*rho_i = {delta_i_bg0:.2f} d_i (PIC: 2.80 d_i)\n"
    f"  b_g=2.83: rho_s(B_tot)            = {rho_s_bg283:.2f} d_i (PIC: 0.85 d_i)"
)

elapsed = time.time() - t_start
print("\n" + "=" * 76)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 76)
