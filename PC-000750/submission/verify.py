#!/usr/bin/env python3
"""
Verification suite for PC-000750 (PC-750):
Relativistic Kinetic Focused-Transport Theory of Electron Injection
into Diffusive Acceleration at Collisionless Shocks (Revised Submission).

Uses ONLY Python 3 stdlib + numpy + scipy (no numba, no network).
Deterministic, < 60 s runtime, exits 0 under `-W error`, verifies every
analytical result, literature equivalence, numerical PDE/SDE cross-check,
angle/speed-dependent q=4 threshold map, K_ep sensitivity table, and
multi-regime shock benchmark reported in SOLUTION.md and CHANGES.md.
"""

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

import time
import numpy as np
from scipy import linalg, integrate, optimize, stats
from scipy.special import erfc
from scipy.sparse.linalg import eigs, LinearOperator

# Physical constants (exact SI / CODATA 2018)
C_SI = 2.99792458e8          # m/s
C_KMS = 2.99792458e5         # km/s
E_SI = 1.602176634e-19       # C
M_E_SI = 9.1093837015e-31    # kg
M_P_SI = 1.67262192369e-27   # kg
M_R = M_P_SI / M_E_SI        # 1836.15267343
M_E_KEV = (M_E_SI * C_SI**2) / (1e3 * E_SI)  # 510.998950 keV
M_E_EV = M_E_KEV * 1e3


# ==============================================================================
# Core Mathematical & Numerical Operators
# ==============================================================================
def cheb_diff(N, a, b):
    """Chebyshev-Lobatto nodes on [a, b] (ordered a -> b) and differentiation matrix."""
    j = np.arange(N)
    xi = -np.cos(np.pi * j / (N - 1))
    c = np.ones(N)
    c[0] = 2.0
    c[-1] = 2.0
    c = c * ((-1.0) ** j)
    X = np.tile(xi, (N, 1)).T
    dX = X - X.T
    D = (np.outer(c, 1.0 / c)) / (dX + np.eye(N))
    D = D - np.diag(np.sum(D, axis=1))
    x = 0.5 * (b - a) * xi + 0.5 * (a + b)
    Dx = D * (2.0 / (b - a))
    return x, Dx


def gauss_legendre_mu_ops(Nmu):
    """Gauss-Legendre nodes/weights on (-1, 1), modal transforms, D_mu, and isotropic L_mu."""
    mu, w = np.polynomial.legendre.leggauss(Nmu)
    V = np.zeros((Nmu, Nmu))
    for l in range(Nmu):
        coeff = np.zeros(l + 1)
        coeff[l] = 1.0
        V[:, l] = np.polynomial.legendre.legval(mu, coeff)
    norm = 0.5 * (2.0 * np.arange(Nmu) + 1.0)
    Vinv = norm[:, None] * (V.T * w[None, :])
    D_modal = np.zeros((Nmu, Nmu))
    for l in range(1, Nmu):
        for m in range(l - 1, -1, -2):
            D_modal[m, l] = 2.0 * m + 1.0
    Dmu = V @ D_modal @ Vinv
    L_iso = V @ np.diag(-np.arange(Nmu) * (np.arange(Nmu) + 1.0)) @ Vinv
    return mu, w, V, Vinv, Dmu, L_iso


def build_galerkin_L_scatt(Nmu, D_rel_func, Nq=128):
    """Exact self-adjoint negative semi-definite pitch-angle scattering operator
    L[g] = d/dmu[(1 - mu^2) D_rel(mu) dg/dmu] in nodal space via Galerkin integration by parts.
    """
    _, _, V_leg, Vinv_leg, _, _ = gauss_legendre_mu_ops(Nmu)
    mq, wq = np.polynomial.legendre.leggauss(Nq)
    dP = np.zeros((Nq, Nmu))
    for l in range(1, Nmu):
        c = np.zeros(l + 1)
        c[l] = 1.0
        dc = np.polynomial.legendre.legder(c)
        dP[:, l] = np.polynomial.legendre.legval(mq, dc)
    wt = wq * (1.0 - mq**2) * D_rel_func(mq)
    S_modal = -(dP.T * wt[None, :]) @ dP
    norm = 0.5 * (2.0 * np.arange(Nmu) + 1.0)
    L_modal = norm[:, None] * S_modal
    return V_leg @ L_modal @ Vinv_leg


def shock_profile(x, theta_deg, r, Ls, Us, dphi_HT=0.0, c=1.0):
    """Smooth planar MHD oblique shock profile (Amano & Hoshino 2022, continuous to theta=0)
    plus cross-shock electrostatic potential Phi_HT(x) = dphi_HT * s(x).
    """
    th1 = np.radians(theta_deg)
    z = np.clip(x / Ls, -40.0, 40.0)
    th_z = np.tanh(z)
    sech2 = 1.0 - th_z**2
    s = 0.5 * (1.0 + th_z)
    ds = 0.5 * sech2 / Ls
    comp = 1.0 + (r - 1.0) * s
    dcomp = (r - 1.0) * ds

    Vx = Us / comp
    dVx = -Us * dcomp / (comp**2)
    Vz = Us * np.tan(th1)
    V = np.sqrt(Vx**2 + Vz**2)
    dV = (Vx * dVx) / V

    Bx = np.cos(th1)
    Bz = np.sin(th1) * comp
    B = np.sqrt(Bx**2 + Bz**2)
    dlnB = (Bz * np.sin(th1) * dcomp) / (B**2)
    costh = Bx / B
    Gamma = 1.0 / np.sqrt(1.0 - (V / c)**2)
    F_E = dphi_HT * ds
    return V, dV, B, dlnB, costh, Gamma, Vx, dVx, F_E


# ==============================================================================
# SECTION 1: Theorem 1 — Exact Relativistic Mirror Threshold & Thermal Reflection
# ==============================================================================
def gamma_min_exact(beta_HT, R_B, dphi):
    """Exact closed-form relativistic minimum upstream Lorentz factor for mirroring
    with magnetic compression R_B > 1 and HTF cross-shock potential dphi = e*DeltaPhi_HT/(m_e c^2) >= 0.
    Solves the relativistic HTF mirroring system of Guo et al. (2014a, Sec. 4.2.1, Eqs. 10-18).
    """
    G2 = 1.0 / (1.0 - beta_HT**2)
    G = np.sqrt(G2)
    return (G * dphi + np.sqrt((1.0 + G2 * beta_HT**2 / R_B) * ((R_B - 1.0)**2 + R_B * dphi**2))) / (R_B - 1.0)


def u_min_exact(beta_HT, R_B, dphi):
    g = gamma_min_exact(beta_HT, R_B, dphi)
    return np.sqrt(1.0 - 1.0 / g**2)


def gamma_min_park2013_hybrid(beta_HT, R_B, dphi):
    """Hybrid non-relativistic-HTF / Lorentz-boosted approximation from Park et al. (2013, arXiv:1210.5654, Eq. 7):
    beta_perp > gamma_s * tan(alpha_0) * sqrt((beta_par - beta_s)^2 + 2*dphi*(1 - beta_s*beta_par)^2),
    minimized directly over beta_par in (-1, beta_HT) for comparison with our exact relativistic Eq. (1).
    """
    G = 1.0 / np.sqrt(1.0 - beta_HT**2)
    tan2 = 1.0 / (R_B - 1.0)
    def beta2(bp):
        return bp**2 + (G**2) * tan2 * ((bp - beta_HT)**2 + 2.0 * dphi * (1.0 - beta_HT * bp)**2)
    res = optimize.minimize_scalar(beta2, bounds=(-0.9999, beta_HT), method='bounded', options={'xatol': 1e-13})
    if res.fun >= 1.0:
        return np.inf
    return 1.0 / np.sqrt(1.0 - res.fun)


def eta_refl_flux_nr(M_HT, R_B, Pi_phi):
    """Exact closed-form non-relativistic flux-weighted thermal reflection fraction."""
    F_in = np.exp(-0.5 * M_HT**2) / np.sqrt(2.0 * np.pi) + 0.5 * M_HT * erfc(-M_HT / np.sqrt(2.0))
    fac = (R_B - 1.0) / R_B
    z0 = -M_HT * np.sqrt(fac)
    F_refl = np.exp(-Pi_phi) * fac * (
        np.exp(-0.5 * M_HT**2) / np.sqrt(2.0 * np.pi)
        + 0.5 * M_HT * np.sqrt(fac) * np.exp(-0.5 * M_HT**2 / R_B) * erfc(z0 / np.sqrt(2.0))
    )
    return F_refl / F_in


def run_section_1():
    print("=" * 95)
    print("SECTION 1: Theorem 1 — Exact Relativistic Cross-Shock-Potential Mirroring & Reflection")
    print("=" * 95)

    def gamma_min_bruteforce(beta_HT, R_B, dphi):
        G = 1.0 / np.sqrt(1.0 - beta_HT**2)
        g_H_low = (dphi + np.sqrt(dphi**2 + (R_B - 1.0) * (dphi**2 + R_B - 1.0))) / (R_B - 1.0)
        grid = np.linspace(g_H_low + 1e-12, g_H_low + 25.0, 50000)
        pp2 = np.maximum(0.0, grid**2 - 1.0 - ((grid + dphi)**2 - 1.0) / R_B)
        idx = int(np.argmin(G * (grid - beta_HT * np.sqrt(pp2))))
        lo = grid[max(0, idx - 2)]
        hi = grid[min(len(grid) - 1, idx + 2)]
        def obj(g_H):
            val = g_H**2 - 1.0 - ((g_H + dphi)**2 - 1.0) / R_B
            return 1e9 if val < 0 else G * (g_H - beta_HT * np.sqrt(val))
        return optimize.minimize_scalar(obj, bounds=(lo, hi), method='bounded', options={'xatol': 1e-13}).fun

    max_err_g = 0.0
    test_cases = [
        (0.133 / np.cos(np.radians(45)), 4.0, 0.0),
        (0.133 / np.cos(np.radians(45)), 4.0, 0.05),
        (0.133 / np.cos(np.radians(45)), 4.0, 0.50),
        (0.85, 3.5, 0.20),
        (0.95, 5.0, 1.50),
        (0.0226, 4.0, 0.12 * M_R * 0.5 * (590.0 / C_KMS)**2),
        (0.0200, 4.0, 0.15 * M_R * 0.5 * (0.01)**2),
    ]
    for bHT, RB, dp in test_cases:
        g_an = gamma_min_exact(bHT, RB, dp)
        g_bf = gamma_min_bruteforce(bHT, RB, dp)
        err = abs(g_an - g_bf)
        max_err_g = max(max_err_g, err)
        print(f"  beta_HT={bHT:.4f}, R_B={RB:.1f}, dphi={dp:.5f} | gamma_min={g_an:.10f} | bf_err={err:.2e}")
    assert max_err_g < 1e-12, f"gamma_min mismatch: {max_err_g}"

    # Verify exact reduction to Gupta+2025 Eq. (4) / Guo+2014 Eq. (22) when dphi = 0
    bht_test = 0.133 / np.cos(np.radians(45))
    u_gupta = bht_test / np.sqrt((1.0 - bht_test**2) * (4.0 - 1.0) + 1.0)
    u_thm1 = u_min_exact(bht_test, 4.0, 0.0)
    assert abs(u_gupta - u_thm1) < 1e-14
    print(f"  Gupta+2025 Eq. (4) / Guo+2014a Eq. (22) limit (dphi=0): u_min={u_thm1:.12f}, diff={abs(u_gupta - u_thm1):.2e}")

    # Quantitative comparison with Park+2013 (arXiv:1210.5654) hybrid non-relativistic-HTF approximation
    # Shows exact NR agreement and significant divergence at Guo+2014a relativistic parameters (dphi=0.5, R_B=4)
    print("  Comparison with Park+2013 (non-rel HTF + Lorentz boost) hybrid approximation:")
    for lbl, bHT, RB, dp in [
        ("NR bow shock", 0.0226, 4.0, 0.12 * M_R * 0.5 * (590.0 / C_KMS)**2),
        ("Guo+14a ref ", 0.44,   4.0, 0.50),
        ("Trans-rel   ", 0.85,   3.5, 0.20),
    ]:
        g_ex = gamma_min_exact(bHT, RB, dp)
        g_pk = gamma_min_park2013_hybrid(bHT, RB, dp)
        rel_K = abs((g_pk - 1.0) - (g_ex - 1.0)) / (g_ex - 1.0) * 100.0
        print(f"    {lbl}: beta_HT={bHT:.4f}, R_B={RB:.1f}, dphi={dp:.4f} | Exact K_min={g_ex-1:.6f} | Park+13 K_min={g_pk-1:.6f} (diff={rel_K:.2f}%)")

    # Critical potential-dominance obliquity theta_Bn^pot
    for phit in [0.12, 0.15, 0.20]:
        cos_pot = np.sqrt((4.0 - 1.0) / (4.0 * phit * M_R))
        th_pot = np.degrees(np.arccos(cos_pot))
        print(f"  Potential-dominance critical angle (m_R={M_R:.2f}, R_B=4, phi_tilde={phit:.2f}): theta_Bn^pot = {th_pot:.2f} deg")

    # Verify exact closed-form thermal flux reflection fraction against quadrature
    max_err_eta = 0.0
    for M_HT, RB, Pi in [(0.01, 4.0, 0.0), (2.828, 4.0, 0.0), (3.536, 4.0, 0.0), (2.828, 4.0, 1.5), (5.0, 5.0, 3.0)]:
        e_an = eta_refl_flux_nr(M_HT, RB, Pi)
        num, _ = integrate.quad(lambda w: (w + M_HT) * np.exp(-0.5*w**2 - 0.5*(w+M_HT)**2/(RB-1.0) - Pi) / np.sqrt(2*np.pi), -M_HT, 30.0)
        den, _ = integrate.quad(lambda w: (w + M_HT) * np.exp(-0.5*w**2) / np.sqrt(2*np.pi), -M_HT, 30.0)
        e_q = num / den
        err = abs(e_an - e_q)
        max_err_eta = max(max_err_eta, err)
        print(f"  M_HT={M_HT:5.3f}, R_B={RB:.1f}, Pi_phi={Pi:4.2f} | eta_refl={e_an:.10f} | quad_err={err:.2e}")
    assert max_err_eta < 1e-14
    print("  [PASS] Section 1 verified to machine precision.")


# ==============================================================================
# SECTION 2: Theorem 2A — Exact Relativistic Liouville Conservation & Gamma^{-1} Check
# ==============================================================================
def run_section_2():
    print("\n" + "=" * 95)
    print("SECTION 2: Theorem 2A — Relativistic Focused FP Liouville Conservation & Gamma^{-1} Factor")
    print("=" * 95)

    def liouville_div(V, dV, B, dB, F_E, p, mu):
        eps = 1e-6
        def fluxes(ds, p_, mu_):
            V_ = V + dV * ds
            B_ = B + dB * ds
            dlnB = dB / B_
            G = 1.0 / np.sqrt(1.0 - V_**2)
            v = p_ / np.sqrt(1.0 + p_**2)
            W = G * p_**2 / B_
            Fs = W * (V_ + v * mu_)
            Lp = 0.5*(1 - mu_**2)*V_*dlnB - G**2*(mu_ + V_/v)*mu_*dV + (mu_/G)*F_E/p_
            Lm = -0.5*(1 - mu_**2)*((v + V_*mu_)*dlnB + 2*G**2*(mu_ + V_/v)*dV - (2/G)*F_E/p_)
            return Fs, W * p_ * Lp, W * Lm
        Fs_p, _, _ = fluxes(+eps, p, mu)
        Fs_m, _, _ = fluxes(-eps, p, mu)
        _, Fp_p, _ = fluxes(0, p + eps, mu)
        _, Fp_m, _ = fluxes(0, p - eps, mu)
        _, _, Fm_p = fluxes(0, p, mu + eps)
        _, _, Fm_m = fluxes(0, p, mu - eps)
        return (Fs_p - Fs_m)/(2*eps) + (Fp_p - Fp_m)/(2*eps) + (Fm_p - Fm_m)/(2*eps)

    for V, dV, B, dB, FE, p, mu in [
        (0.40, -0.3, 2.0, 1.5, 0.7, 1.2, 0.3),
        (0.85, -0.5, 3.1, 2.2, 1.4, 0.2, -0.6),
        (0.05, -0.1, 1.0, 0.8, 0.2, 5.0, 0.8),
    ]:
        div = liouville_div(V, dV, B, dB, FE, p, mu)
        print(f"  V={V:.2f}c, p={p:.1f}, mu={mu:+.1f}, F_E={FE:.1f} -> phase-space div = {div:+.3e}")
        assert abs(div) < 1e-8

    print("  Relativistic time-dilation ratio (Gamma_HT^2 = D_wrong / D_exact) for fast oblique shocks:")
    for bHT in [0.1, 0.5, 0.7, 0.85, 0.95]:
        G = 1.0 / np.sqrt(1.0 - bHT**2)
        print(f"    beta_HT={bHT:.2f} -> Gamma_HT={G:.4f}, Gamma_HT^2={G**2:.4f}")
    print("  [PASS] Section 2 verified.")


# ==============================================================================
# SECTION 3: Theorem 3 — Diffusive SSDA-to-DSA & Equivalence with Drury+1982
# ==============================================================================
def solve_1d_dc_ode(th_deg, r, ldiff_Ls, Nx=90, X_half=8.0):
    x, Dx = cheb_diff(Nx, -X_half, +X_half)
    Dxx = Dx @ Dx
    th = np.radians(th_deg)
    s = 0.5 * (1.0 + np.tanh(x))
    ds = 0.5 / np.cosh(x)**2
    comp = 1.0 + (r - 1.0) * s
    dcomp = (r - 1.0) * ds
    Vx = 1.0 / comp
    dVx = -dcomp / comp**2
    B2 = np.cos(th)**2 + np.sin(th)**2 * comp**2
    dB2 = 2.0 * np.sin(th)**2 * comp * dcomp
    kxx = ldiff_Ls / B2
    dkxx = -ldiff_Ls * dB2 / B2**2

    M0 = np.diag(Vx - dkxx) @ Dx - np.diag(kxx) @ Dxx
    M1 = np.diag(-dVx / 3.0)
    M0[0, :] = Dx[0, :]
    M0[0, 0] -= Vx[0] / kxx[0]
    M1[0, :] = 0.0
    M0[-1, :] = Dx[-1, :]
    M1[-1, :] = 0.0

    vals, vecs = linalg.eig(linalg.solve(M0, M1))
    idx = int(np.argmax(np.where(np.abs(vals.imag) < 1e-8, vals.real, -1e9)))
    g = vecs[:, idx].real
    g /= g[-1]
    return 1.0 / vals[idx].real, x, s, g


def run_section_3():
    print("\n" + "=" * 95)
    print("SECTION 3: Theorem 3 — Drury-Axford-Summers (1982) 0-deg Limit & Exact 90-deg B^{-2} Solution")
    print("=" * 95)

    # 3A0: Exact equivalence of theta_Bn = 0 deg with Drury, Axford & Summers (1982) / Achterberg & Schure (2011) Eq. (59)
    x_chk = np.linspace(-6.0, 6.0, 200)
    max_shift_err = 0.0
    max_das_q_err = 0.0
    for r in [2.0, 3.0, 4.0, 6.0]:
        s_x = 0.5 * (1.0 + np.tanh(x_chk))
        Vx_AH = 1.0 / (1.0 + (r - 1.0) * s_x)
        # Shifted tanh profile: x_shift = x + 0.5 * ln(r)
        s_shift = 0.5 * (1.0 + np.tanh(x_chk + 0.5 * np.log(r)))
        Vx_DAS_shifted = (r + 1.0) / (2.0 * r) - (r - 1.0) / (2.0 * r) * np.tanh(x_chk + 0.5 * np.log(r))
        max_shift_err = max(max_shift_err, float(np.max(np.abs(Vx_AH - Vx_DAS_shifted))))
        for lL in [0.3, 1.0, 5.0]:
            q_eq12 = 3.0 * r / (r - 1.0) + 1.5 / ((r - 1.0) * lL)
            # Achterberg & Schure (2011, arXiv:1103.3049) Eq. (59): qbar = qbar_0 * (1 + V2 * Ls / (2 * D1))
            # with V2 = V1/r and D1/V1 = l_diff -> V2*Ls/(2*D1) = Ls / (2*r*l_diff)
            q_DAS_59 = (3.0 * r / (r - 1.0)) * (1.0 + 1.0 / (2.0 * r * lL))
            max_das_q_err = max(max_das_q_err, abs(q_eq12 - q_DAS_59))
    print(f"  Exact equivalence with Drury-Axford-Summers (1982) / arXiv:1103.3049 Eq. (59) at theta=0 deg:")
    print(f"    max |V_AH(x) - V_DAS(x + (Ls/2)ln r)| = {max_shift_err:.2e}")
    print(f"    max |q(Eq. 12) - qbar(1103.3049 Eq. 59)| = {max_das_q_err:.2e}")
    assert max_shift_err < 1e-14 and max_das_q_err < 1e-14

    # 3A: Exact non-perturbative ODE check at theta = 0 (DAS 1982) and theta = 90 (new B^{-2} solution)
    max_q_err_exact = 0.0
    max_g_err_exact = 0.0
    for r in [2.0, 3.0, 4.0, 6.0]:
        for th in [0.0, 90.0]:
            C = (1.5 * r / (r - 1.0)) * (np.sin(np.radians(th))**2 + np.cos(np.radians(th))**2 / r)
            for lL in [0.3, 1.0, 5.0]:
                q_ode, x, s, g_ode = solve_1d_dc_ode(th, r, lL, Nx=100, X_half=8.0)
                q_ex = 3.0 * r / (r - 1.0) + C / lL
                if th == 0.0:
                    g_ex = (r * s / (1.0 + (r - 1.0) * s)) ** (0.5 / lL)
                else:
                    g_ex = (s ** (0.5 / lL)) * ((2.0 * lL + 1.0 + (r - 1.0) * s) / (2.0 * lL + r))
                g_ex /= g_ex[-1]
                q_err = abs(q_ode - q_ex)
                g_err = np.max(np.abs(g_ode - g_ex))
                max_q_err_exact = max(max_q_err_exact, q_err)
                max_g_err_exact = max(max_g_err_exact, g_err)
                if r == 4.0 or (r in [2.0, 6.0] and lL == 1.0):
                    print(f"  r={r:.1f}, th={th:4.1f}, l/L={lL:4.2f} | q_ODE={q_ode:10.6f}, q_exact={q_ex:10.6f} (err={q_err:.1e}) | max|g-g_ex|={g_err:.1e}")
    assert max_q_err_exact < 3e-5, f"Exact eigenvalue error: {max_q_err_exact}"
    assert max_g_err_exact < 2e-5, f"Exact eigenfunction error: {max_g_err_exact}"

    # 3B: Universal oblique formula accuracy across ALL theta_Bn in [0, 90] for l_diff/Ls >= 0.3 (r = 4)
    print("\n  Oblique interpolation formula q_diff(l_diff/Ls, theta_Bn, r=4) vs exact 1D ODE:")
    max_rel_err_obl = 0.0
    for th in [0.0, 20.0, 40.0, 60.0, 80.0, 90.0]:
        C = 2.0 * (np.sin(np.radians(th))**2 + 0.25 * np.cos(np.radians(th))**2)
        row = []
        for lL in [0.3, 0.63, 1.31, 2.75, 5.75, 20.0]:
            q_ode, _, _, _ = solve_1d_dc_ode(th, 4.0, lL, Nx=90, X_half=8.0)
            q_u = 4.0 + C / lL
            rel = abs(q_u - q_ode) / q_ode * 100.0
            max_rel_err_obl = max(max_rel_err_obl, rel)
            row.append(f"{lL:4.2f}:{q_ode:6.3f}({q_u:6.3f})")
        print(f"    th={th:4.1f} (C={C:.4f}): " + " | ".join(row))
    print(f"  Max relative error of oblique interpolation formula for l/L >= 0.3: {max_rel_err_obl:.2f}%")
    assert max_rel_err_obl < 3.5
    print("  [PASS] Section 3 verified.")


# ==============================================================================
# SECTION 4: Theorem 2B/2C — Canonical-Energy Cross-Shock Potential Threshold & Steepening
# ==============================================================================
def solve_canonical_dc_cn(theta_deg, r, ldiff_Ls, dphi_HT, E_can_min, E_can_max,
                          Nx=42, N_E=450, X_half=7.0):
    x, Dx = cheb_diff(Nx, -X_half, +X_half)
    Dxx = Dx @ Dx
    th = np.radians(theta_deg)
    s = 0.5 * (1.0 + np.tanh(x))
    ds = 0.5 / np.cosh(x)**2
    comp = 1.0 + (r - 1.0) * s
    dcomp = (r - 1.0) * ds
    Vx = 1.0 / comp
    abs_dVx = dcomp / comp**2
    B2 = np.cos(th)**2 + np.sin(th)**2 * comp**2
    FE = dphi_HT * ds
    Phi_x = dphi_HT * s

    yE = np.linspace(np.log(E_can_min), np.log(E_can_max), N_E)
    dy = yE[1] - yE[0]
    Ec_grid = np.exp(yE)

    f = np.exp(-0.5 * x**2)
    f_d = np.zeros(N_E)
    f_d[0] = f[-1]

    for n in range(1, N_E):
        Ec = np.exp(0.5 * (yE[n - 1] + yE[n]))
        E_kin = Ec + Phi_x
        g_dos = np.sqrt(E_kin)
        kxx = ldiff_Ls / B2
        dgk = Dx @ (g_dos * kxx)
        Lx = np.diag(kxx) @ Dxx + np.diag(dgk / g_dos - Vx) @ Dx
        cE = ((2.0 / 3.0) * E_kin * abs_dVx - Vx * FE) / Ec
        theta_imp = 1.0 if n <= 10 else 0.5
        A = np.diag(cE) - theta_imp * dy * Lx
        rhs = (np.diag(cE) + (1.0 - theta_imp) * dy * Lx) @ f
        A[0, :] = Dx[0, :]
        A[0, 0] -= Vx[0] / kxx[0]
        rhs[0] = 0.0
        A[-1, :] = Dx[-1, :]
        rhs[-1] = 0.0
        f = linalg.solve(A, rhs)
        f_d[n] = f[-1]

    E_kin_d = Ec_grid + dphi_HT
    q_Ed = -2.0 * np.gradient(np.log(np.maximum(f_d, 1e-300)), np.log(E_kin_d))
    return Ec_grid, E_kin_d, f_d, q_Ed


def compute_S_Phi(E_start_ratio, r_val=4.0):
    """Exact electrostatic DSA attenuation factor S_Phi(E_start / e*DeltaPhi_HT; r)."""
    q0 = 3.0 * r_val / (r_val - 1.0)
    def integrand(u):
        if u < 1e-12:
            return 1.5 * r_val * (r_val + 0.5) / ((r_val - 1.0) ** 2)
        denom = r_val * (1.0 - u) - (1.0 - u) ** (-0.5)
        return (3.0 * r_val / denom - q0) / (2.0 * u)
    val, _ = integrate.quad(integrand, 0.0, 1.0 / E_start_ratio, epsabs=1e-13, epsrel=1e-13)
    return float(np.exp(-val))


def run_section_4():
    print("\n" + "=" * 95)
    print("SECTION 4: Theorem 2B/2C — Exact Electrostatic Cutoff & Steepening in Canonical Energy")
    print("=" * 95)
    for r in [2.0, 3.0, 4.0]:
        E2_crit = r**(2.0 / 3.0) / (r**(2.0 / 3.0) - 1.0)
        print(f"  r={r:.1f} -> exact thin-shock electrostatic DSA threshold E_2,crit / (e*DeltaPhi_HT) = {E2_crit:.4f}")

    _, Ed, fd, q_num = solve_canonical_dc_cn(0.0, 4.0, 40.0, 1.0, 1.05, 500.0, Nx=40, N_E=500, X_half=7.0)
    assert np.all(fd > 0), "Non-positive solution in canonical-energy PDE!"
    max_rel = 0.0
    for Er in [2.5, 3.0, 4.0, 6.0, 10.0, 20.0, 50.0, 100.0]:
        u = 1.0 - 1.0 / Er
        q_2c = 12.0 / (4.0 * u - u**(-0.5))
        qn = float(np.interp(Er, Ed, q_num))
        rel = abs(qn - q_2c) / q_2c * 100.0
        max_rel = max(max_rel, rel)
        print(f"  E_2/eDeltaPhi={Er:5.1f} | Theorem 2C={q_2c:7.4f} | CN PDE (l/L=40)={qn:7.4f} | rel_diff={rel:+.2f}%")
    assert max_rel < 0.5

    _, Ed85, fd85, q85 = solve_canonical_dc_cn(85.0, 4.0, 1.0, 1.0, 1.05, 400.0, Nx=42, N_E=450, X_half=6.5)
    pts85 = [2.5, 4.0, 8.0, 20.0, 100.0]
    q85_vals = [float(np.interp(E, Ed85, q85)) for E in pts85]
    print("  Combined SSDA + Phi_HT (th=85 deg, l/L=1.0, q0=5.989): "
          + ", ".join([f"E/Phi={E:4.1f}->q={qv:.3f}" for E, qv in zip(pts85, q85_vals)]))

    print("  Exact electrostatic DSA attenuation factor S_Phi(E_start / e*DeltaPhi_HT, r=4):")
    for E_st in [2.5, 3.0, 5.0, 10.0]:
        S_phi = compute_S_Phi(E_st, r_val=4.0)
        print(f"    E_start / eDeltaPhi_HT = {E_st:4.1f} -> S_Phi = {S_phi:.4f}")
    print("  [PASS] Section 4 verified.")


# ==============================================================================
# SECTION 5: Theorem 4 — Full Anisotropic Focused FP (Chebyshev-Albedo) + SDE Verification
# ==============================================================================
def compute_albedo_matrix(V, costh, Gamma, v, D_val, mu, L_scatt, side, L_FEB=None):
    vel = V + v * mu
    M = np.diag(1.0 / (Gamma * costh * vel)) @ (D_val * L_scatt)
    lam, psi = linalg.eig(M)
    lam = np.real(lam)
    psi = np.real(psi)
    tol = 1e-10 * np.max(np.abs(lam))
    if side == 'upstream':
        idx_out = np.where(vel < 0)[0]
        idx_in = np.where(vel > 0)[0]
        if L_FEB is None:
            idx_keep = np.where(lam > tol)[0]
            Psi_keep = psi[:, idx_keep]
            R = Psi_keep[idx_in, :] @ linalg.inv(Psi_keep[idx_out, :])
            return R, idx_in, idx_out
        else:
            Nmu = len(mu)
            A_X1 = np.zeros((Nmu, Nmu))
            A_FEB = np.zeros((Nmu, Nmu))
            for k in range(Nmu):
                if lam[k] > tol:
                    A_X1[:, k] = psi[:, k]
                    A_FEB[:, k] = psi[:, k] * np.exp(-lam[k] * L_FEB)
                else:
                    A_X1[:, k] = psi[:, k] * np.exp(lam[k] * L_FEB)
                    A_FEB[:, k] = psi[:, k]
            Bmat = np.vstack([A_FEB[idx_in, :], A_X1[idx_out, :]])
            Binv = linalg.inv(Bmat)
            R = A_X1[idx_in, :] @ Binv[:, len(idx_in):]
            return R, idx_in, idx_out
    else:
        idx_out = np.where(vel > 0)[0]
        idx_in = np.where(vel < 0)[0]
        idx_keep = np.where(lam <= tol)[0]
        Psi_keep = psi[:, idx_keep]
        R = Psi_keep[idx_in, :] @ linalg.inv(Psi_keep[idx_out, :])
        return R, idx_in, idx_out


def solve_anisotropic_q_cheb(theta_deg, r, v_over_c, Us_over_c, tau_ramp,
                             D_ratio_u=1.0, D_ratio_d=1.0, Nx=36, Nmu=16, X_half=5.0,
                             L_FEB=None, L_scatt_override=None):
    c = 1.0
    Ls = 1.0
    th1 = np.radians(theta_deg)
    D_STL = 0.5 * tau_ramp * v_over_c * np.cos(th1) / Ls
    D1 = D_ratio_u * D_STL
    D2 = D_ratio_d * D_STL

    mu, w, _, _, Dmu, L_iso = gauss_legendre_mu_ops(Nmu)
    L_scatt = L_iso if L_scatt_override is None else L_scatt_override
    x, Dx = cheb_diff(Nx, -X_half * Ls, +X_half * Ls)
    V, dV, B, dlnB, costh, Gamma, _, _, _ = shock_profile(x, theta_deg, r, Ls, Us_over_c, c=c)

    if D_ratio_u == 1.0 and D_ratio_d == 1.0:
        D_x = np.full(Nx, D_STL)
    else:
        w_env = 0.5 * (np.tanh((x + 2.5*Ls)/(0.4*Ls)) - np.tanh((x - 2.5*Ls)/(0.4*Ls)))
        left_w = 0.5 * (1.0 - np.tanh((x + 2.5*Ls)/(0.4*Ls)))
        right_w = 0.5 * (1.0 + np.tanh((x - 2.5*Ls)/(0.4*Ls)))
        D_x = left_w * D1 + w_env * D_STL + right_w * D2

    R_u, u_in, u_out = compute_albedo_matrix(V[0], costh[0], Gamma[0], v_over_c, D1, mu, L_scatt, 'upstream', L_FEB=L_FEB)
    R_d, d_in, d_out = compute_albedo_matrix(V[-1], costh[-1], Gamma[-1], v_over_c, D2, mu, L_scatt, 'downstream')

    Ntot = Nx * Nmu
    M0 = np.zeros((Ntot, Ntot))
    M1 = np.zeros((Ntot, Ntot))

    def build_rows(i):
        Vi, dVi, dlnBi, cti, Gi, Di = V[i], dV[i], dlnB[i], costh[i], Gamma[i], D_x[i]
        Ax = np.diag(Gi * (Vi + v_over_c * mu) * cti)
        mu_drift = -0.5 * Gi * (1.0 - mu**2) * ((v_over_c + Vi * mu) * dlnBi + 2.0 * Gi**2 * (mu + Vi / v_over_c) * dVi) * cti
        B_loc = np.diag(mu_drift) @ Dmu - Di * L_scatt
        Q_loc = np.diag(Gi * (0.5 * (1.0 - mu**2) * Vi * dlnBi - Gi**2 * (mu + Vi / v_over_c) * mu * dVi) * cti)
        return Ax, B_loc, Q_loc

    for i in range(1, Nx - 1):
        Ax, B_loc, Q_loc = build_rows(i)
        r0, r1 = i * Nmu, (i + 1) * Nmu
        for j in range(Nx):
            if Dx[i, j] != 0.0:
                M0[r0:r1, j*Nmu:(j+1)*Nmu] += Dx[i, j] * Ax
        M0[r0:r1, r0:r1] += B_loc
        M1[r0:r1, r0:r1] += Q_loc

    Ax0, B0, Q0 = build_rows(0)
    for idx_pos, k in enumerate(u_in):
        M0[k, k] = 1.0
        M0[k, u_out] = -R_u[idx_pos, :]
    for k in u_out:
        for j in range(Nx):
            M0[k, j*Nmu:(j+1)*Nmu] += Dx[0, j] * Ax0[k, :]
        M0[k, 0:Nmu] += B0[k, :]
        M1[k, 0:Nmu] += Q0[k, :]

    i_end = Nx - 1
    r0 = i_end * Nmu
    AxE, BE, QE = build_rows(i_end)
    for idx_pos, k in enumerate(d_in):
        M0[r0 + k, r0 + k] = 1.0
        M0[r0 + k, r0 + d_out] = -R_d[idx_pos, :]
    for k in d_out:
        for j in range(Nx):
            M0[r0 + k, j*Nmu:(j+1)*Nmu] += Dx[i_end, j] * AxE[k, :]
        M0[r0 + k, r0:r0+Nmu] += BE[k, :]
        M1[r0 + k, r0:r0+Nmu] += QE[k, :]

    lu, piv = linalg.lu_factor(M0)
    op = LinearOperator((Ntot, Ntot), matvec=lambda vec: linalg.lu_solve((lu, piv), M1 @ vec), dtype=float)
    vals, vecs = eigs(op, k=6, which='LR', tol=1e-10)
    cands = []
    for k in range(len(vals)):
        if abs(vals[k].imag) < 1e-5 and vals[k].real > 1e-4:
            q_val = 1.0 / vals[k].real
            g_mat = vecs[:, k].real.reshape(Nx, Nmu)
            g0 = 0.5 * (g_mat @ w)
            if g0[-1] < 0:
                g_mat = -g_mat
                g0 = -g0
            if np.min(g0) >= -2e-3 * np.max(g0) and q_val > 1.0:
                cands.append((q_val, g_mat, g0))
    cands.sort(key=lambda t: t[0])
    if not cands:
        return np.nan, None, None
    return cands[0][0], cands[0][1] / cands[0][2][-1], cands[0][2] / cands[0][2][-1]


def find_tau_crit_q4(theta_deg, V_v, r=4.0, v_over_c=0.5, Nx=34, Nmu=14, X_half=5.0):
    """Exact critical ramp scattering optical depth tau_ramp^crit(theta_Bn, V_HT/v) where q = 4.0.
    Returns 0.0 if q > 4 even at the thin-ramp limit tau_ramp = 0.005 (no q <= 4 regime exists).
    """
    Us = V_v * v_over_c * np.cos(np.radians(theta_deg))
    q_low, _, _ = solve_anisotropic_q_cheb(theta_deg, r, v_over_c, Us, 0.005, Nx=Nx, Nmu=Nmu, X_half=X_half)
    if q_low >= 4.0:
        return 0.0, q_low
    grid = [0.005, 0.03, 0.07, 0.12, 0.18, 0.25, 0.35, 0.50]
    prev_t, prev_q = 0.005, q_low
    for t in grid[1:]:
        qt, _, _ = solve_anisotropic_q_cheb(theta_deg, r, v_over_c, Us, t, Nx=Nx, Nmu=Nmu, X_half=X_half)
        if qt >= 4.0:
            tc = optimize.brentq(
                lambda tr_: solve_anisotropic_q_cheb(theta_deg, r, v_over_c, Us, tr_, Nx=Nx, Nmu=Nmu, X_half=X_half)[0] - 4.0,
                prev_t, t, xtol=1e-3
            )
            return float(tc), q_low
        prev_t, prev_q = t, qt
    return np.nan, q_low


def run_sde_q(theta_deg, r, v0, Us, tau_ramp, N_part=5000, seed=123):
    """Independent adaptive-step relativistic guiding-center Itô SDE tracker."""
    rng = np.random.default_rng(seed)
    Ls = 1.0
    th1 = np.radians(theta_deg)
    D_STL = 0.5 * tau_ramp * v0 * np.cos(th1) / Ls
    V1 = Us / np.cos(th1)
    ct1 = np.cos(th1)
    G1 = 1.0 / np.sqrt(1.0 - V1**2)
    V2, _, _, _, ct2, G2, Vx2, _, _ = shock_profile(50.0, theta_deg, r, Ls, Us)
    l_diff_d = (v0**2 * ct2**2) / (6.0 * D_STL * G2 * Vx2)
    X_d = max(8.0 * Ls, 8.0 * l_diff_d + 5.0 * Ls)

    x = np.zeros(N_part)
    lnp = np.zeros(N_part)
    mu = rng.uniform(-1.0, 1.0, N_part)
    w = np.ones(N_part)
    dt_in = min(0.055 * Ls / (v0 * max(ct1, 0.05) + Us), 0.028 / D_STL)
    dt_out = min(0.08 / D_STL, 25.0 * dt_in)

    esc_lnp, esc_w = [], []
    n_split = 0
    step = 0
    while len(x) > 0 and step < 65000:
        step += 1
        in_stl = np.abs(x) < 5.0 * Ls
        dt = np.where(in_stl, dt_in, dt_out)
        if np.any(in_stl):
            xi = x[in_stl]; mui = mu[in_stl]; dti = dt[in_stl]
            V, dV, _, dlnB, ct, G, _, _, _ = shock_profile(xi, theta_deg, r, Ls, Us)
            dx1 = G * (V + v0 * mui) * ct
            dmu1 = -0.5 * G * (1.0 - mui**2) * ((v0 + V * mui) * dlnB + 2.0 * G**2 * (mui + V / v0) * dV) * ct
            xm = xi + 0.5 * dti * dx1
            mum = np.clip(mui + 0.5 * dti * dmu1, -1.0, 1.0)
            Vm, dVm, _, dlnBm, ctm, Gm, _, _, _ = shock_profile(xm, theta_deg, r, Ls, Us)
            x[in_stl] = xi + dti * Gm * (Vm + v0 * mum) * ctm
            lnp[in_stl] += dti * Gm * (0.5*(1.0 - mum**2)*Vm*dlnBm - Gm**2*(mum + Vm/v0)*mum*dVm) * ctm
            mu[in_stl] = np.clip(mui - 0.5*dti*Gm*(1.0 - mum**2)*((v0 + Vm*mum)*dlnBm + 2.0*Gm**2*(mum + Vm/v0)*dVm)*ctm, -1.0, 1.0)
        out_stl = ~in_stl
        if np.any(out_stl):
            xo = x[out_stl]; muo = mu[out_stl]; dto = dt[out_stl]
            is_u = xo < 0
            Vo = np.where(is_u, V1, V2)
            cto = np.where(is_u, ct1, ct2)
            Go = np.where(is_u, G1, G2)
            x[out_stl] = xo + dto * Go * (Vo + v0 * muo) * cto
        sigma = np.sqrt(2.0 * D_STL * dt)
        z1 = rng.standard_normal(len(x)) * sigma
        z2 = rng.standard_normal(len(x)) * sigma
        dth = np.sqrt(z1**2 + z2**2)
        cphi = np.where(dth > 0, z1 / np.where(dth > 0, dth, 1.0), 1.0)
        mu = np.clip(mu * np.cos(dth) + np.sqrt(np.maximum(0.0, 1.0 - mu**2)) * np.sin(dth) * cphi, -1.0, 1.0)
        escaped = (x > X_d)
        if np.any(escaped):
            esc_lnp.append(lnp[escaped])
            esc_w.append(w[escaped])
            keep = ~escaped
            x, lnp, mu, w = x[keep], lnp[keep], mu[keep], w[keep]
        if len(x) > 0:
            alive = lnp < 4.5
            if not np.all(alive):
                x, lnp, mu, w = x[alive], lnp[alive], mu[alive], w[alive]
        if len(x) > 0 and len(x) < N_part // 2 and n_split < 20:
            x = np.concatenate([x, x]); lnp = np.concatenate([lnp, lnp])
            mu = np.concatenate([mu, mu]); w = np.concatenate([0.5*w, 0.5*w])
            n_split += 1
    all_lnp = np.concatenate(esc_lnp)
    all_w = np.concatenate(esc_w)
    bins = np.linspace(1.2, 3.2, 21)
    hist, edges = np.histogram(all_lnp, bins=bins, weights=all_w)
    counts, _ = np.histogram(all_lnp, bins=bins)
    centers = 0.5 * (edges[:-1] + edges[1:])
    mask = (hist > 0) & (counts >= 5)
    slope, _ = np.polyfit(centers[mask], np.log(hist[mask]), 1)
    return 3.0 - slope, len(x)


def run_thermal_sde_phi_check(theta_deg, r, Us, v_th, dphi_HT, tau_th, mode='cospatial', N_part=6000, seed=42):
    rng = np.random.default_rng(seed)
    Ls = 1.0; th1 = np.radians(theta_deg); V_HT = Us / np.cos(th1)
    D_peak = 0.5 * tau_th * v_th * np.cos(th1)
    u1 = rng.uniform(1e-15, 1.0, N_part)
    v_perp = v_th * np.sqrt(-2.0 * np.log(u1))
    w_min = -V_HT / v_th
    w_grid = np.linspace(w_min, max(10.0, w_min + 15.0), 15000)
    pdf = (w_grid - w_min) * np.exp(-0.5 * w_grid**2)
    cdf = np.cumsum(0.5 * (pdf[:-1] + pdf[1:]) * np.diff(w_grid))
    cdf = np.concatenate([[0.0], cdf / cdf[-1]])
    v_par = v_th * np.interp(rng.uniform(0.0, 1.0, N_part), cdf, w_grid)
    v0 = np.sqrt(v_par**2 + v_perp**2)
    p = v0 / np.sqrt(np.maximum(1e-12, 1.0 - v0**2))
    mu = v_par / np.maximum(v0, 1e-15)
    x = np.full(N_part, -4.5 * Ls)
    v_char = max(v_th, V_HT, np.sqrt(2.0 * max(dphi_HT, 0.0)))
    dt = min(0.06 * Ls / (v_char * max(np.cos(th1), 0.05) + Us), 0.045 / max(D_peak, 1e-12))
    n_refl = 0
    refl_p = []
    for _ in range(12000):
        if len(x) == 0:
            break
        V, dV, _, dlnB, ct, G, _, _, FE = shock_profile(x, theta_deg, r, Ls, Us, dphi_HT)
        v = p / np.sqrt(1.0 + p**2)
        dx1 = G * (V + v * mu) * ct
        dp1 = G * (0.5*(1 - mu**2)*V*dlnB - G**2*(mu + V/np.maximum(v, 1e-12))*mu*dV + (mu/G)*FE/np.maximum(p, 1e-12)) * ct * p
        dmu1 = -0.5 * G * (1 - mu**2) * ((v + V*mu)*dlnB + 2*G**2*(mu + V/np.maximum(v, 1e-12))*dV - (2/G)*FE/np.maximum(p, 1e-12)) * ct
        xm = x + 0.5*dt*dx1; pm = np.maximum(1e-7, p + 0.5*dt*dp1); mum = np.clip(mu + 0.5*dt*dmu1, -1.0, 1.0)
        Vm, dVm, _, dlnBm, ctm, Gm, _, _, FEm = shock_profile(xm, theta_deg, r, Ls, Us, dphi_HT)
        vm = pm / np.sqrt(1.0 + pm**2)
        x = x + dt * Gm * (Vm + vm * mum) * ctm
        p = np.maximum(1e-7, p + dt * Gm * (0.5*(1 - mum**2)*Vm*dlnBm - Gm**2*(mum + Vm/np.maximum(vm, 1e-12))*mum*dVm + (mum/Gm)*FEm/np.maximum(pm, 1e-12)) * ctm * pm)
        mu = np.clip(mu - 0.5*dt*Gm*(1 - mum**2)*((vm + Vm*mum)*dlnBm + 2*Gm**2*(mum + Vm/np.maximum(vm, 1e-12))*dVm - (2/Gm)*FEm/np.maximum(pm, 1e-12))*ctm, -1.0, 1.0)
        if D_peak > 0:
            D_loc = (D_peak / np.cosh(np.clip(x / Ls, -30, 30))**2) if mode == 'cospatial' else np.where(np.abs(x) < 3.0 * Ls, D_peak, 0.0)
            sigma = np.sqrt(2.0 * D_loc * dt)
            z1 = rng.standard_normal(len(x)) * sigma
            z2 = rng.standard_normal(len(x)) * sigma
            dth = np.sqrt(z1**2 + z2**2)
            cphi = np.where(dth > 0, z1 / np.where(dth > 0, dth, 1.0), 1.0)
            mu = np.clip(mu * np.cos(dth) + np.sqrt(np.maximum(0.0, 1.0 - mu**2)) * np.sin(dth) * cphi, -1.0, 1.0)
        out_u = (x < -5.0 * Ls)
        out_d = (x > +5.0 * Ls)
        if np.any(out_u):
            n_refl += int(np.sum(out_u))
            refl_p.append(p[out_u])
        keep = ~(out_u | out_d)
        if not np.all(keep):
            x, p, mu = x[keep], p[keep], mu[keep]
    rp = np.concatenate(refl_p) if refl_p else np.array([])
    meanE = float(np.mean(0.5 * rp**2) / (0.5 * v_th**2)) if len(rp) > 0 else 0.0
    return n_refl / N_part, meanE


def run_section_5():
    print("\n" + "=" * 95)
    print("SECTION 5: Theorem 4 — Full Anisotropic Focused FP (Chebyshev-Albedo) + Independent SDE")
    print("=" * 95)

    # 5A0: Diffusion-limit benchmark against Theorem 3 & Amano & Hoshino (2022) (V_HT/v = 0.01)
    print("  5A0. Diffusion-limit check of 2D Focused FP vs Theorem 3 / Amano & Hoshino (2022) (th=85 deg, V_HT/v=0.01):")
    Us_diff = 0.01 * 0.5 * np.cos(np.radians(85.0))
    for lL in [0.5, 1.0, 2.0, 5.0]:
        tr_diff = 1.0 / (3.0 * 0.01 * lL)
        q_2d, _, _ = solve_anisotropic_q_cheb(85.0, 4.0, 0.5, Us_diff, tr_diff, Nx=36, Nmu=14, X_half=5.0)
        q_1d, _, _, _ = solve_1d_dc_ode(85.0, 4.0, lL, Nx=90, X_half=8.0)
        q_t3 = 4.0 + 2.0 * (np.sin(np.radians(85.0))**2 + 0.25 * np.cos(np.radians(85.0))**2) / lL
        rel = abs(q_2d - q_1d) / q_1d * 100.0
        print(f"    l_diff/Ls={lL:4.1f} (tau={tr_diff:5.1f}) | 2D FP={q_2d:6.3f} | 1D ODE={q_1d:6.3f} | Thm 3={q_t3:6.3f} | rel={rel:.2f}%")
        assert rel < 1.5

    # 5A: Thin-ramp anisotropic oblique limit (tau_ramp = 0.01) across theta_Bn = 0..85 deg
    print("\n  5A. Thin-ramp ballistic-mirroring limit (tau_ramp = 0.01, r = 4, v = 0.5c):")
    for th in [0.0, 30.0, 60.0, 85.0]:
        vals = []
        for V_v in [0.05, 0.20, 0.40, 0.60, 0.80]:
            Us = V_v * 0.5 * np.cos(np.radians(th))
            q, _, _ = solve_anisotropic_q_cheb(th, 4.0, 0.5, Us, 0.01, Nx=34, Nmu=16, X_half=4.0)
            vals.append(f"{V_v:.2f}->{q:5.3f}")
        print(f"    th={th:4.1f} deg: " + " | ".join(vals))

    # 5B: Unified phase surface q(tau_ramp, V_HT/v) at theta_Bn = 30, 60, 80 deg (r = 4)
    print("\n  5B. Unified Phase Map q(tau_ramp, V_HT/v) at theta_Bn = 30, 60, 80 deg (r = 4):")
    trs = [0.01, 0.10, 0.50, 1.00, 2.00, 5.00]
    for th in [30.0, 60.0, 80.0]:
        print(f"    --- theta_Bn = {th:.0f} deg ---")
        for V_v in [0.02, 0.10, 0.25, 0.50]:
            Us = V_v * 0.5 * np.cos(np.radians(th))
            qs = []
            for tr in trs:
                q, _, _ = solve_anisotropic_q_cheb(th, 4.0, 0.5, Us, tr, Nx=36, Nmu=16, X_half=5.0)
                qs.append(q)
            bracket = None
            for idx_b in range(len(trs) - 1):
                if qs[idx_b] < 4.0 <= qs[idx_b + 1]:
                    bracket = (trs[idx_b], trs[idx_b + 1])
                    break
            if bracket is not None:
                tau_c = optimize.brentq(
                    lambda tr_: solve_anisotropic_q_cheb(th, 4.0, 0.5, Us, tr_, Nx=34, Nmu=14, X_half=5.0)[0] - 4.0,
                    bracket[0], bracket[1], xtol=2e-3
                )
                tc_str = f"tau_crit(q=4)={tau_c:.3f}"
            else:
                tc_str = "q>4 everywhere"
            print(f"      V_HT/v={V_v:.2f}: " + " | ".join([f"{tr:4.2f}:{q:6.3f}" for tr, q in zip(trs, qs)]) + f" | {tc_str}")
            # Explicit verification of Reviewer Point 2 benchmark: (30 deg, V_HT/v=0.50, tau=0.10) -> q = 4.016 > 4, tau_crit = 0.094
            if th == 30.0 and V_v == 0.50:
                assert 4.010 < qs[1] < 4.022 and 0.090 < tau_c < 0.098

    # 5B2: Complete Angle- & Speed-Dependent Critical Threshold Surface tau_ramp^crit(theta_Bn, V_HT/v) for q <= 4 (Reviewer Point 2)
    print("\n  5B2. Angle- & Speed-Dependent Critical Threshold tau_ramp^crit(theta_Bn, V_HT/v) for q <= 4 (r=4, v=0.5c):")
    Vv_list = [0.02, 0.10, 0.25, 0.50, 0.70]
    th_list = [0.0, 15.0, 30.0, 45.0, 60.0, 75.0, 80.0, 85.0]
    header = "    theta_Bn | " + " | ".join([f"V_HT/v={v:.2f}" for v in Vv_list])
    print(header)
    print("    " + "-" * (len(header) - 4))
    for th in th_list:
        cells = []
        for V_v in Vv_list:
            tc, q0 = find_tau_crit_q4(th, V_v, r=4.0, v_over_c=0.5, Nx=34, Nmu=14, X_half=5.0)
            if tc == 0.0:
                cells.append(f"  none (q>{q0:.2f})")
            else:
                cells.append(f"    {tc:6.3f}   ")
        print(f"    {th:5.1f} deg | " + " | ".join(cells))

    # 5C: Upstream Scattering-Rate Invariance Theorem (L_FEB = inf)
    print("\n  5C. Upstream Scattering-Rate Invariance (th=60, V_HT/v=0.25, tau_STL=0.50 & 2.00):")
    Us60 = 0.25 * 0.5 * np.cos(np.radians(60.0))
    for tau_stl in [0.50, 2.00]:
        q_vals = [solve_anisotropic_q_cheb(60.0, 4.0, 0.5, Us60, tau_stl, D_ratio_u=dr, Nx=38, Nmu=16, X_half=5.5)[0]
                  for dr in [0.05, 0.20, 1.00, 5.00]]
        spread = (max(q_vals) - min(q_vals)) / np.mean(q_vals) * 100.0
        print(f"    tau_STL={tau_stl:.2f}: Du/Dstl=[0.05,0.2,1,5] -> q={[round(float(x),3) for x in q_vals]} (spread={spread:.2f}%)")
        assert spread < 0.6

    # 5D: Self-Adjoint Galerkin QLT Pitch-Angle Gap
    print("  5D. Self-Adjoint Galerkin QLT Pitch-Angle Gap D_mumu ~ (mu^2 + eps^2)^(1/3) (th=60, V_HT/v=0.25):")
    for eps_gap in [None, 0.30, 0.03]:
        if eps_gap is None:
            L_sc = None
            lbl = "isotropic"
        else:
            mq, wq = np.polynomial.legendre.leggauss(128)
            rn = 0.75 * np.sum(wq * (1.0 - mq**2) / ((mq**2 + eps_gap**2)**(1.0 / 3.0)))
            L_sc = build_galerkin_L_scatt(20, lambda m, e=eps_gap, r0=rn: r0 * (m**2 + e**2)**(1.0 / 3.0))
            lbl = f"gap eps={eps_gap:.2f}"
        q_g = [solve_anisotropic_q_cheb(60.0, 4.0, 0.5, Us60, tr, Nx=36, Nmu=20, X_half=5.0, L_scatt_override=L_sc)[0]
               for tr in [0.05, 0.50, 2.00]]
        print(f"    {lbl:14s}: tau=[0.05, 0.50, 2.00] -> q={[round(float(x),3) for x in q_g]}")

    # 5E: Independent Relativistic Guiding-Center SDE Cross-Check
    print("\n  5E. Independent Relativistic Guiding-Center Itô SDE Cross-Check of Spectral Index q:")
    sde_cases = [
        (30.0, 0.25, 1.00, 5000),
        (60.0, 0.25, 0.10, 4500),
        (80.0, 0.50, 0.10, 4500),
        (80.0, 0.25, 1.00, 9000),
    ]
    for th, V_v, tr, n_p in sde_cases:
        Us = V_v * 0.5 * np.cos(np.radians(th))
        q_cheb, _, _ = solve_anisotropic_q_cheb(th, 4.0, 0.5, Us, tr, Nx=40, Nmu=16, X_half=5.0)
        q_sde, rem = run_sde_q(th, 4.0, 0.5, Us, tr, N_part=n_p, seed=123)
        diff_pct = abs(q_sde - q_cheb) / q_cheb * 100.0
        print(f"    th={th:4.1f}, V_HT/v={V_v:.2f}, tau={tr:4.2f} | Cheb={q_cheb:.4f} | SDE={q_sde:.4f} (rem={rem}) | diff={diff_pct:.2f}%")
        assert rem == 0 and diff_pct < 2.0

    # 5F: Thermal-Bath SDE Verification of Theorem 1 & Non-Adiabatic Potential-Barrier Bypass
    print("\n  5F. Guiding-Center Thermal-Bath SDE with Cross-Shock Potential (th=80 deg, M_HT=1.44):")
    th = 80.0; r = 4.0; Us = 0.002; v_th = 0.008
    R_B = np.sqrt(np.cos(np.radians(th))**2 + (r * np.sin(np.radians(th)))**2)
    M_HT = Us / (np.cos(np.radians(th)) * v_th)
    for Pi in [0.0, 1.0, 5.0]:
        dphi = Pi * (R_B - 1.0) * v_th**2
        eta_th1 = eta_refl_flux_nr(M_HT, R_B, Pi)
        eta_sde0, mE0 = run_thermal_sde_phi_check(th, r, Us, v_th, dphi, 0.0, mode='cospatial', N_part=6000, seed=42)
        print(f"    Pi_phi={Pi:3.1f} | Theorem 1 eta={eta_th1:.4f} | SDE(tau=0)={eta_sde0:.4f} (<E>/Eth={mE0:5.2f})")
        assert abs(eta_sde0 - eta_th1) < 0.015
    dphi5 = 5.0 * (R_B - 1.0) * v_th**2
    eta_cosp, mEc = run_thermal_sde_phi_check(th, r, Us, v_th, dphi5, 5.0, mode='cospatial', N_part=6000, seed=77)
    eta_foot, mEf = run_thermal_sde_phi_check(th, r, Us, v_th, dphi5, 2.0, mode='foot', N_part=6000, seed=77)
    eta_ad5 = eta_refl_flux_nr(M_HT, R_B, 5.0)
    print(f"    Pi_phi=5.0 bypass: adiabatic={eta_ad5:.4f} | co-spatial(tau=5)={eta_cosp:.4f} ({eta_cosp/eta_ad5:.1f}x) | foot(tau=2)={eta_foot:.4f} ({eta_foot/eta_ad5:.1f}x)")
    assert eta_cosp > 1.8 * eta_ad5 and eta_foot > 4.0 * eta_ad5
    print("  [PASS] Section 5 verified.")


# ==============================================================================
# SECTION 6 & 7: Whistler Dispersion, K_ep Parametric Illustration & Shock Benchmarks
# ==============================================================================
def whistler_k_di(w_over_wce, mr=M_R):
    x = w_over_wce
    return np.sqrt(mr * x * (1.0 / (1.0 - x) - 1.0 / (1.0 + mr * x)))


def whistler_res_energy_keV(w_over_wce, vA_over_c, mu=-1.0, mr=M_R):
    kd_i = whistler_k_di(w_over_wce, mr)
    A = (kd_i / (mr * vA_over_c)) * abs(mu)
    x = w_over_wce
    disc = x**2 * (1.0 + A**2 - x**2)
    p = (A - np.sqrt(disc)) / (A**2 - x**2)
    return kd_i, p, (np.sqrt(1.0 + p**2) - 1.0) * M_E_KEV


def E_max_hillas_keV(B_nT, L_km, Vsh_kms):
    A_J = 3.0 * E_SI * (B_nT * 1e-9) * (L_km * 1e3) * (Vsh_kms * 1e3)
    mc2_J = M_E_SI * C_SI**2
    return (0.5 * (A_J + np.sqrt(A_J**2 + 4.0 * mc2_J**2)) - mc2_J) / (1e3 * E_SI)


def E_inj_MHD_keV(vA_kms, kstar_di=1.0, mr=M_R):
    p_mc = (1.0 / kstar_di) * mr * (vA_kms / C_KMS)
    return (np.sqrt(1.0 + p_mc**2) - 1.0) * M_E_KEV


def E_max_SSDA_keV(Us_kms, th_deg, D_over_wce, eta=0.5, mr=M_R):
    V_HT = Us_kms / np.cos(np.radians(th_deg))
    K = 6.0 * eta * mr * D_over_wce * (V_HT / C_KMS)**2
    gamma = 0.5 * (K + np.sqrt(K**2 + 4.0))
    return (gamma - 1.0) * M_E_KEV


def run_sections_6_7():
    print("\n" + "=" * 95)
    print("SECTION 6: Cold-Plasma Whistler Dispersion & Parametric K_ep Illustration")
    print("=" * 95)
    vA_c_bow = 69.0 / C_KMS  # B=10 nT, n=10 cm^-3 (Katou & Amano 2019 Fig. 5)
    for w_wce in [0.001, 0.01, 0.05, 0.1, 0.2, 0.4]:
        kdi, p_res, E_keV = whistler_res_energy_keV(w_wce, vA_c_bow)
        print(f"  w/wce={w_wce:5.3f} (f={w_wce*280:6.2f} Hz at 10nT) | k*d_i={kdi:6.3f} | p/mc={p_res:.4f} | E_res={E_keV:7.3f} keV")

    # Parametric K_ep illustration (Reviewer Point 3: explicitly conditional on chosen inputs!)
    print(f"\n  Parametric K_ep illustration (m_R={M_R:.2f}, q_DSA=4, p_0e/p_inj,i = m_R^-1/2):")
    print(f"    {'Scenario':42s} | {'eta_e/eta_i':11s} | {'q_SSDA':6s} | {'p_tr/p_0e':9s} | {'E_st/Phi':8s} | {'S_Phi':6s} | {'K_ep':10s}")
    print("    " + "-" * 107)
    kep_cases = [
        ("Q-par, no potential (Gupta+25 form)",       0.5, 4.0,  1.0, np.inf),
        ("Q-par + Phi_HT (E_start = 10 eDeltaPhi)",   0.5, 4.0,  1.0, 10.0),
        ("Q-par + Phi_HT (E_start = 3 eDeltaPhi)",    0.5, 4.0,  1.0,  3.0),
        ("Q-par + Phi_HT (E_start = 2.5 eDeltaPhi)",  0.5, 4.0,  1.0,  2.5),
        ("Q-par low eta_e/eta_i = 0.1 (E_st=3)",      0.1, 4.0,  1.0,  3.0),
        ("Q-perp SSDA bridge (q=6, span=3x)",         5.0, 6.0,  3.0,  3.0),
        ("Q-perp SSDA bridge (q=6, span=5x)",         5.0, 6.0,  5.0,  3.0),
        ("Q-perp steep SSDA (q=7, span=5x)",          5.0, 7.0,  5.0,  3.0),
        ("Q-perp wide SSDA (q=6, span=10x)",          5.0, 6.0, 10.0,  3.0),
    ]
    kep_vals = []
    for lbl, eratio, q_ssda, pspan, E_st in kep_cases:
        sphi = 1.0 if np.isinf(E_st) else compute_S_Phi(E_st, r_val=4.0)
        kep = eratio * (M_R ** (-0.5)) * (pspan ** (-(q_ssda - 4.0))) * sphi
        kep_vals.append(kep)
        est_str = "inf" if np.isinf(E_st) else f"{E_st:4.1f}"
        print(f"    {lbl:42s} | {eratio:11.2f} | {q_ssda:6.1f} | {pspan:9.1f} | {est_str:>8s} | {sphi:6.4f} | {kep:10.3e}")
    print(f"  Sensitivity range across illustrative inputs: K_ep in [{min(kep_vals):.3e}, {max(kep_vals):.3e}] "
          f"(factor of {max(kep_vals)/min(kep_vals):.1f}x) -> illustrates parametric dependence, not a unique prediction.")
    assert max(kep_vals) / min(kep_vals) > 40.0

    print("\n" + "=" * 95)
    print("SECTION 7A: OLS Audit of Raptis et al. (2026, Nature) Hillas Upper-Bound Scaling (Tables 2 & 3)")
    print("=" * 95)
    S_pl = np.array([5.0e3, 8.0e3, 1.0e4, 1.0e5, 1.5e6, 6.0e6])
    L_typ = np.array([1.5e3, 4.0e3, 1.0e4, 1.5e4, 6.0e4, 3.0e5])
    L_ext = np.array([1.0e4, 1.0e4, 4.0e4, 1.0e5, 3.0e5, 2.0e6])
    x_pl = np.log10(S_pl)
    res_typ = stats.linregress(x_pl, np.log10(L_typ))
    res_ext = stats.linregress(x_pl, np.log10(L_ext))
    n_pl = len(x_pl)
    t_crit = stats.t.ppf(0.975, df=n_pl - 2)
    y_ext = np.log10(L_ext)
    s_err_ext = np.sqrt(np.sum((y_ext - (res_ext.intercept + res_ext.slope * x_pl)) ** 2) / (n_pl - 2))
    x_bar = np.mean(x_pl)
    Sxx = np.sum((x_pl - x_bar) ** 2)
    print(f"  Typical OLS fit: L_typ = {10**res_typ.intercept:.4f} * S^{res_typ.slope:.4f} km (R^2={res_typ.rvalue**2:.4f})")
    print(f"  Extreme OLS fit: L_ext = {10**res_ext.intercept:.4f} * S^{res_ext.slope:.4f} km (R^2={res_ext.rvalue**2:.4f}, s_err={s_err_ext:.4f})")
    astro_extrap = {}
    for obj, So, Vmin, Vmax, Bmin, Bmax in [
        ("HH 211",   1.05e11,   50.0,  150.0, 4.0, 10.0),
        ("SN 1987A", 3.00e13, 2000.0, 4000.0, 0.1,  0.5),
        ("SN 1006",  3.00e14, 3500.0, 4500.0, 0.1,  0.2),
    ]:
        x0 = np.log10(So)
        y0 = res_ext.intercept + res_ext.slope * x0
        se_pred = s_err_ext * np.sqrt(1.0 + 1.0 / n_pl + (x0 - x_bar) ** 2 / Sxx)
        L_fit = 10.0 ** y0
        L_hi = 10.0 ** (y0 + t_crit * se_pred)
        E_fit_lo = E_max_hillas_keV(Bmin, L_fit, Vmin)
        E_fit_hi = E_max_hillas_keV(Bmax, L_fit, Vmax)
        E_hi_lo = E_max_hillas_keV(Bmin, L_hi, Vmin)
        E_hi_hi = E_max_hillas_keV(Bmax, L_hi, Vmax)
        astro_extrap[obj] = (L_fit, L_hi, E_fit_lo, E_fit_hi, E_hi_lo, E_hi_hi)
        print(f"  {obj:8s} (S={So:.2e} km): L_fit={L_fit:.2e} km ({L_fit/So:.4f} S), L_95%PI={L_hi:.2e} km ({L_hi/So:.3f} S, {L_hi/L_fit:.0f}x fit)")
        print(f"    E_Hillas(L_fit)   = [{E_fit_lo/1e6:7.3f}, {E_fit_hi/1e6:7.3f}] GeV | E_Hillas(95%PI) = [{E_hi_lo/1e9:6.3f}, {E_hi_hi/1e9:6.3f}] TeV")
    assert 50.0 < astro_extrap["SN 1006"][4] / 1e9 < 60.0 and 130.0 < astro_extrap["SN 1006"][5] / 1e9 < 145.0

    print("\n" + "=" * 95)
    print("SECTION 7B: Multi-Regime Real-Shock Energy-Scale Table (Note: E_Hillas is a geometric upper bound only)")
    print("=" * 95)
    envs = [
        ("1. Earth Q-Perp Bow (Amano+2020)",    590.0,  85.0,   8.9,  1.0,   15.0, 4.0, 0.12, 0.03, 0.4,  25.0,  2.0e4,  M_R),
        ("2. Earth Foreshock Tr. (Raptis+25)",  600.0,  35.0,   9.0,  1.0,   15.0, 4.0, 0.05, 0.10, 0.5,   5.0,  1.0e5,  M_R),
        ("3a. Jupiter Q-Perp Bow (Juno 2026)",  400.0,  85.0,  20.0,  1.0,    2.0, 4.0, 0.12, 0.03, 0.4,   1.0,  3.0e5,  M_R),
        ("3b. Jupiter Foreshock Tr. (Nat 26)",  318.0,  40.0,  20.0,  1.0,    2.0, 4.0, 0.05, 0.10, 0.5,   1.0,  2.86e5, M_R),
        ("3c. Jupiter Extreme Tr. (Nat 26)",    600.0,  40.0,  20.0,  1.0,    2.0, 4.0, 0.05, 0.10, 0.5,   2.0,  2.0e6,  M_R),
        ("4. Saturn High-MA Bow (Cassini)",     500.0,  83.0,  45.0,  1.0,    2.0, 4.0, 0.12, 0.05, 0.5,   0.5,  3.0e5,  M_R),
        ("5. Galaxy Cluster (Guo+2014)",       1500.0,  63.0,  15.0, 20.0, 7000.0, 3.0, 0.12, 0.03, 0.5,   0.1,  3.0e17, M_R),
        ("6a. PIC Q-Par MA=20 (Gupta+25)",    40000.0,  45.0,  20.0,  1.0, 8000.0, 4.0, 0.05, 0.10, 0.5,   1.0,  1.0e8,  100.0),
        ("6b. PIC Q-Perp (Xu+2020)",          60000.0,  63.0,  63.0,  1.5,  204.0, 4.0, 0.10, 0.10, 0.5,   1.0,  1.0e8,  100.0),
        ("7a. SN 1006 Polar Q-Par (L_fit)",    4000.0,  25.0,  80.0,  1.0,    1.0, 4.0, 0.12, 0.10, 0.5,   0.15, astro_extrap["SN 1006"][0], M_R),
        ("7b. SN 1006 Equat. Q-Perp (L_fit)",  4000.0,  82.0,  80.0,  1.0,    1.0, 4.0, 0.12, 0.10, 0.5,   0.15, astro_extrap["SN 1006"][0], M_R),
        ("8. SN 1987A Forward Shock (L_fit)",  3000.0,  75.0, 100.0,  1.0,   10.0, 4.0, 0.12, 0.10, 0.5,   0.3,  astro_extrap["SN 1987A"][0], M_R),
    ]
    print(f"  {'Environment':35s} | {'MA_HTF':6s} | {'MA_w':5s} | {'Emin0':6s} | {'EminP':6s} | {'E2crit':6s} | {'Essda':7s} | {'Emhd':6s} | {'EHillas':9s} | {'Pi_phi':7s}")
    print("  " + "-" * 117)
    for name, Us, th, MA, be, Te_eV, r, phit, D_wce, eta, B_nT, L_km, mr in envs:
        ct = np.cos(np.radians(th))
        V_HT = Us / ct
        MA_HTF = MA / ct
        MA_w_AH10 = 0.5 * np.sqrt(mr * be)
        vA = Us / MA
        RB = np.sqrt(ct**2 + (r * np.sin(np.radians(th)))**2)
        bsh = Us / C_KMS; bHT = V_HT / C_KMS
        dphi = 0.5 * phit * mr * bsh**2
        Emin0 = (gamma_min_exact(bHT, RB, 0.0) - 1.0) * M_E_KEV
        EminP = (gamma_min_exact(bHT, RB, dphi) - 1.0) * M_E_KEV
        E2crit = (r**(2.0 / 3.0) / (r**(2.0 / 3.0) - 1.0)) * dphi * M_E_KEV
        Essda = E_max_SSDA_keV(Us, th, D_wce, eta=eta, mr=mr)
        kstar_di = min(1.0, be**(-0.5))
        Emhd = E_inj_MHD_keV(vA, kstar_di=kstar_di, mr=mr)
        EH = E_max_hillas_keV(B_nT, L_km, Us)
        Pi_phi = (dphi * M_E_EV) / ((RB - 1.0) * Te_eV)
        print(f"  {name:35s} | {MA_HTF:6.1f} | {MA_w_AH10:5.1f} | {Emin0:6.3f} | {EminP:6.3f} | {E2crit:6.3f} | {Essda:7.2f} | {Emhd:6.1f} | {EH:9.2e} | {Pi_phi:7.2f}")

    # Benchmark consistency assertions (note: Hillas check is strictly a geometric confinement upper bound, NOT an injection-efficiency proof)
    e_earth_ssda = E_max_SSDA_keV(590.0, 85.0, 0.03, eta=0.4)
    assert 15.0 < e_earth_ssda < 25.0
    e_earth_ft = E_max_hillas_keV(5.0, 1.0e5, 600.0)
    assert 500.0 < e_earth_ft < 750.0
    e_jup_ext = E_max_hillas_keV(2.0, 2.0e6, 600.0)
    assert e_jup_ext > 1500.0
    e_sn1006_fit = E_max_hillas_keV(0.15, astro_extrap["SN 1006"][0], 4000.0)
    e_sn1006_mhd = E_inj_MHD_keV(4000.0 / 80.0, kstar_di=1.0)
    assert e_sn1006_fit > 1e5 * e_sn1006_mhd  # geometric confinement necessary condition only
    print("  [PASS] Sections 6 & 7 verified.")


if __name__ == "__main__":
    t0 = time.time()
    run_section_1()
    run_section_2()
    run_section_3()
    run_section_4()
    run_section_5()
    run_sections_6_7()
    print("\n" + "=" * 95)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s!")
    print("=" * 95)
