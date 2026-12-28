#!/usr/bin/env python3
"""
Verification script for PC-000082:
"Origin of the Magnetic Flux in Magnetically Arrested Black-Hole Accretion:
Unified Non-Local Flux-Transport, In-Situ MRI Dynamo, and Radiation-Battery Bounds"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network access).
Reproduces every analytical identity, BVP solution, scaling law, and
astrophysical benchmark number reported in SOLUTION.md, asserting all
quantitative claims. Exits 0 on success.
"""

import time
import numpy as np
from scipy.special import gamma, ellipk, ellipe, j0, j1, jv, jn_zeros
from scipy.optimize import brentq, root
from scipy.integrate import quad

# ---------------------------------------------------------------------------
# Fundamental constants (Gaussian cgs, CODATA 2018; sigma_T derived from r_e)
# ---------------------------------------------------------------------------
G_CGS = 6.67430e-8
C_CGS = 2.99792458e10
M_SUN = 1.98847e33
M_P = 1.67262192369e-24
M_E = 9.1093837015e-28
E_ESU = 4.80320471257e-10
R_E = E_ESU**2 / (M_E * C_CGS**2)
SIGMA_T = (8.0 * np.pi / 3.0) * R_E**2
YR_SEC = 365.25 * 86400.0
T_SALPETER = 4.5e7 * YR_SEC
T_HUBBLE = 13.8e9 * YR_SEC

PHI_MAD = 50.0     # Gaussian units (Narayan et al. 2022, MNRAS 511, 3795)
PM_MAD = 3.0       # Turbulent magnetic Prandtl number in MADs (Jacquemin-Ide+2025/26, arXiv:2510.25842)
ETA_RAD = 0.1      # Standard radiative efficiency convention for Mdot_Edd


# ---------------------------------------------------------------------------
# Core mathematical operators
# ---------------------------------------------------------------------------
def K_hankel(q):
    """Exact vacuum potential-field ratio B_{R,s}/B_z for B_z(R) ~ R^{-q}, 0 < q < 2."""
    return (gamma(0.5 * (q + 1.0)) * gamma(1.0 - 0.5 * q)) / (
        gamma(0.5 * q) * gamma(0.5 * (3.0 - q))
    )


def solve_q(R_eff, h=0.0):
    """Solve finite-thickness dispersion relation K(q) + q*h = R_eff for q in (0, 2)."""
    if R_eff <= 0.0:
        return 0.0
    return brentq(lambda q: K_hankel(q) + q * h - R_eff, 1e-12, 2.0 - 1e-12, xtol=1e-14, rtol=1e-14)


def h_crit_exact(Pm, f_vert, s):
    """Closed-form critical aspect ratio h_crit where Delta = q - (5/4 - s/2) = 0."""
    q_c = 1.25 - 0.5 * s
    denom = 1.5 * Pm * f_vert - q_c
    if denom <= 0.0:
        return np.inf
    return K_hankel(q_c) / denom


def build_biot_savart_operators(r_in, r_out, N=180):
    """
    Build finite-domain Biot-Savart elliptic-integral matrix M on a logarithmic
    grid R in [r_in, r_out] (with analytic diagonal log-singularity integration
    + 8-point Gauss-Legendre smooth remainder), together with:
      - 2nd-order centered finite-difference operators (D1_c, D2_c)
      - 1st-order upwind advection operator (D1_up) + conservative finite-volume
        radial diffusion operator (L_rd).
    """
    x_edges = np.linspace(np.log(r_in), np.log(r_out), N + 1)
    R_edges = np.exp(x_edges)
    R = np.sqrt(R_edges[:-1] * R_edges[1:])
    dR = np.diff(R_edges)
    dx = x_edges[1] - x_edges[0]

    M = np.zeros((N, N), dtype=float)
    xg, wg = np.polynomial.legendre.leggauss(8)
    for i in range(N):
        Ri = R[i]
        for j in range(N):
            Rj = R[j]
            dRj = dR[j]
            if i != j:
                m = min(4.0 * Ri * Rj / (Ri + Rj)**2, 1.0 - 1e-15)
                M[i, j] = (2.0 / np.pi) * (Ri * Rj / (Ri + Rj)) * (
                    (2.0 / m - 1.0) * ellipk(m) - (2.0 / m) * ellipe(m)
                ) * dRj
            else:
                half = 0.5 * dRj
                val = (Ri * dRj / np.pi) * (np.log(16.0 * Ri / dRj) - 1.0)
                for sign in (-1.0, 1.0):
                    u = 0.5 * half * (xg + 1.0)
                    wu = 0.5 * half * wg
                    rp = Ri + sign * u
                    m = 4.0 * Ri * rp / (Ri + rp)**2
                    G_ex = (2.0 / np.pi) * (Ri * rp / (Ri + rp)) * (
                        (2.0 / m - 1.0) * ellipk(m) - (2.0 / m) * ellipe(m)
                    )
                    G_sg = (Ri / np.pi) * (np.log(8.0 * Ri / u) - 2.0)
                    val += np.sum((G_ex - G_sg) * wu)
                M[i, i] = val

    # 2nd-order centered operators
    D1_c = np.zeros((N, N))
    D2_c = np.zeros((N, N))
    for i in range(1, N - 1):
        D1_c[i, i + 1] = 0.5 / dx
        D1_c[i, i - 1] = -0.5 / dx
        D2_c[i, i + 1] = 1.0 / dx**2
        D2_c[i, i] = -2.0 / dx**2
        D2_c[i, i - 1] = 1.0 / dx**2
    D1_c[0, 0], D1_c[0, 1], D1_c[0, 2] = -1.5 / dx, 2.0 / dx, -0.5 / dx
    D1_c[-1, -1], D1_c[-1, -2], D1_c[-1, -3] = 1.5 / dx, -2.0 / dx, 0.5 / dx
    D2_c[0, 0], D2_c[0, 1], D2_c[0, 2], D2_c[0, 3] = 2.0/dx**2, -5.0/dx**2, 4.0/dx**2, -1.0/dx**2
    D2_c[-1, -1], D2_c[-1, -2], D2_c[-1, -3], D2_c[-1, -4] = 2.0/dx**2, -5.0/dx**2, 4.0/dx**2, -1.0/dx**2

    # Upwind advection + conservative finite-volume radial diffusion
    D1_up = np.zeros((N, N))
    for i in range(N - 1):
        D1_up[i, i + 1] = 1.0 / dx
        D1_up[i, i] = -1.0 / dx
    D1_up[-1, -1] = 1.0 / dx
    D1_up[-1, -2] = -1.0 / dx

    L_rd = np.zeros((N, N))
    for i in range(1, N - 1):
        Rp = np.sqrt(R[i] * R[i + 1])
        Rm = np.sqrt(R[i] * R[i - 1])
        L_rd[i, i + 1] = R[i] / (Rp**2 * dx**2)
        L_rd[i, i] = -R[i] * (1.0 / Rp**2 + 1.0 / Rm**2) / dx**2
        L_rd[i, i - 1] = R[i] / (Rm**2 * dx**2)
    Rp0 = np.sqrt(R[0] * R[1])
    L_rd[0, 1] = R[0] / (Rp0**2 * dx**2)
    L_rd[0, 0] = -R[0] / (Rp0**2 * dx**2)
    RmN = np.sqrt(R[-1] * R[-2])
    L_rd[-1, -1] = -R[-1] / (RmN**2 * dx**2)
    L_rd[-1, -2] = R[-1] / (RmN**2 * dx**2)

    return R, M, D1_c, D2_c, D1_up, L_rd


def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-000082 VERIFICATION SUITE")
    print("=" * 78)

    # -----------------------------------------------------------------------
    # BLOCK 1: Hankel Duality, Finite-Thickness Dispersion, and Linear BVP
    # -----------------------------------------------------------------------
    print("\n[BLOCK 1] HANKEL DUALITY, FINITE-THICKNESS DISPERSION & LINEAR BIOT-SAVART BVP")
    for q_val in [0.25, 0.50, 0.75, 1.00, 1.25, 1.50]:
        prod = K_hankel(q_val) * K_hankel(2.0 - q_val)
        assert abs(prod - 1.0) < 1e-14, f"Duality failed at q={q_val}: {prod}"
    K_54 = K_hankel(1.25)
    K_1 = K_hankel(1.0)
    assert abs(K_1 - 1.0) < 1e-15
    assert abs(K_54 - 1.42812529) < 1e-7
    print(f"  Duality K(q)*K(2-q) = 1 verified to < 1e-14 on q in [0.25, 1.50].")
    print(f"  K(1) = {K_1:.8f}, K(5/4) = {K_54:.8f}")

    # Closed-form critical aspect ratio h_crit(Pm, f_vert, s)
    hc_cases = [
        (3.0, 1.0, 0.0), (3.0, 1.0, 0.5),
        (3.0, 2.0, 0.0), (3.0, 2.0, 0.4), (3.0, 2.0, 0.5),
    ]
    for Pm_c, fv_c, s_c in hc_cases:
        hc = h_crit_exact(Pm_c, fv_c, s_c)
        q_chk = solve_q(1.5 * Pm_c * fv_c * hc, hc)
        assert abs(q_chk - (1.25 - 0.5 * s_c)) < 1e-12
        print(f"  h_crit(Pm={Pm_c:.1f}, f_vert={fv_c:.1f}, s={s_c:.1f}) = {hc:.4f} (q={q_chk:.6f})")

    # Verify finite-thickness Prandtl floor Pm*f_vert > (5 - 2*s)/6
    assert h_crit_exact(0.8, 1.0, 0.0) == np.inf
    assert h_crit_exact(0.65, 1.0, 0.5) == np.inf
    print("  Finite-thickness Prandtl floor verified: h_crit = inf when Pm*f_vert <= (5-2s)/6.")

    # Finite-domain Biot-Savart BVP vs Hankel dispersion on [1, 1e4]
    R4, M4, D1c4, D2c4, _, _ = build_biot_savart_operators(1.0, 1e4, N=180)
    invR4 = 1.0 / R4
    mask4 = (R4 > 15.0) & (R4 < 700.0)
    bvp_tests = [
        (0.30, 0.0), (0.70, 0.0), (1.00, 0.0), (1.50, 0.0),
        (2.00, 0.0), (0.45, 0.1), (1.35, 0.3),
    ]
    for R_eff, h in bvp_tests:
        q_ex = solve_q(R_eff, h)
        L_psi = R_eff * (invR4[:, None] * D1c4)
        if h > 0.0:
            L_psi = L_psi + h * (invR4[:, None] * (D2c4 - 2.0 * D1c4))
        A = np.diag(R4) - L_psi @ M4
        Brs = np.linalg.solve(A, R_eff * R4)
        res = np.linalg.norm(A @ Brs - R_eff * R4) / np.linalg.norm(R_eff * R4)
        assert res < 1e-12
        psi_tot = 0.5 * R4**2 + M4 @ Brs
        Bz = (invR4**2) * (D1c4 @ psi_tot)
        q_num = -np.polyfit(np.log(R4[mask4]), np.log(np.abs(Bz[mask4])), 1)[0]
        ratio_mid = np.median(Brs[mask4] / Bz[mask4])
        f_cap = 2.0 * psi_tot[0] / (1e4**2)
        C_bvp = f_cap / ((1.0 / 1e4)**(2.0 - q_ex))
        assert abs(q_num - q_ex) < 2e-3, f"q mismatch: {q_num} vs {q_ex}"
        assert abs(ratio_mid - K_hankel(q_ex)) < 2e-3
        print(f"  BVP(R_eff={R_eff:4.2f}, h={h:3.1f}): q_ex={q_ex:.4f}, q_BVP={q_num:.4f} (err={abs(q_num-q_ex):.4f}), "
              f"Brs/Bz={ratio_mid:.4f} (K={K_hankel(q_ex):.4f}), C_BVP={C_bvp:.3f}")

    # Grid convergence check at R_eff=1.35, h=0.3
    q_ref = solve_q(1.35, 0.3)
    errs = []
    for N_g in [80, 140, 220]:
        Rg, Mg, D1g, D2g, _, _ = build_biot_savart_operators(1.0, 1e4, N=N_g)
        invRg = 1.0 / Rg
        Lg = 1.35 * (invRg[:, None] * D1g) + 0.3 * (invRg[:, None] * (D2g - 2.0 * D1g))
        Brsg = np.linalg.solve(np.diag(Rg) - Lg @ Mg, 1.35 * Rg)
        Bzg = (invRg**2) * (D1g @ (0.5 * Rg**2 + Mg @ Brsg))
        mg = (Rg > 15.0) & (Rg < 700.0)
        qn = -np.polyfit(np.log(Rg[mg]), np.log(np.abs(Bzg[mg])), 1)[0]
        errs.append(abs(qn - q_ref))
    assert errs[2] < errs[1] < errs[0] < 2e-3, f"Grid convergence not monotone: {errs}"
    print(f"  Grid convergence (N=80,140,220) |q_BVP - q_ex|: {errs[0]:.2e} -> {errs[1]:.2e} -> {errs[2]:.2e}")

    # -----------------------------------------------------------------------
    # BLOCK 2: Solenoidal (div B = 0) Flux Coherence Theorem
    # -----------------------------------------------------------------------
    print("\n[BLOCK 2] SOLENOIDAL (div B = 0) FLUX COHERENCE THEOREM")
    for x in [0.01, 0.1, 1.0, 5.0, 20.0, 100.0]:
        lhs, _ = quad(lambda th: np.sin(th) * j1(x * np.sin(th))**2, 0.0, np.pi, limit=300)
        rhs_j2, _ = quad(lambda t: jv(2, t), 0.0, 2.0 * x, limit=300)
        rhs_j2 /= x
        int_j0, _ = quad(j0, 0.0, 2.0 * x, limit=300)
        rhs_j0 = (int_j0 - 2.0 * j1(2.0 * x)) / x
        assert abs(lhs - rhs_j2) / lhs < 1e-10
        assert abs(lhs - rhs_j0) / lhs < 1e-10
    j2_1 = jn_zeros(2, 1)[0]
    M_2, _ = quad(lambda t: jv(2, t), 0.0, j2_1, limit=200)
    sqrt_M2 = np.sqrt(M_2)
    for u in np.linspace(0.05, 40.0, 160):
        val_u, _ = quad(lambda t: jv(2, t), 0.0, u, limit=200)
        assert val_u <= M_2 + 1e-9
    for x in np.logspace(-3, 2, 100):
        val_x, _ = quad(lambda t: jv(2, t), 0.0, 2.0 * x, limit=200)
        assert (val_x / x) <= (x**2 / 3.0) * (1.0 + 1e-9)
    print(f"  Bessel reduction verified to < 1e-10 for x in [0.01, 100].")
    print(f"  j_(2,1) = {j2_1:.10f}, M_2 = {M_2:.10f}, sqrt(M_2) = {sqrt_M2:.10f}")

    for k0R in [0.1, 1.0, 5.0, 20.0, 100.0]:
        def integrand_kolm(u):
            xv = u * k0R
            Ith = (quad(lambda t: jv(2, t), 0.0, 2.0 * xv, limit=200)[0] / xv) if xv < 80.0 else (1.0 / xv)
            return 2.0 * u**(-5.0 / 3.0) * Ith / (xv**2)
        f2, _ = quad(integrand_kolm, 1.0, np.inf, limit=200)
        f_ex = np.sqrt(f2)
        ell_over_R = (6.0 / 11.0)**(1.0 / 3.0) / k0R
        f_asymp = ell_over_R**1.5
        assert f_ex <= min(1.0, sqrt_M2 * f_asymp) * (1.0 + 1e-9)
        if k0R >= 20.0:
            assert abs(f_ex / f_asymp - 1.0) < 2e-3
        print(f"  Kolmogorov k0*R={k0R:5.1f}: f_coh={f_ex:.5e}, (ell_Phi/R)^(3/2)={f_asymp:.5e}, ratio={f_ex/f_asymp:.4f}")

    # -----------------------------------------------------------------------
    # BLOCK 3: Nonlinear Blandford-Payne Wind-Coupled Thin-Disk Bistability
    # -----------------------------------------------------------------------
    print("\n[BLOCK 3] NONLINEAR BLANDFORD-PAYNE WIND-COUPLED THIN-DISK BVP BISTABILITY")
    c_alpha_w, alpha_0_w, kp_w, h_thin = 2.0, 0.02, 1.0, 0.03
    beta_wind_crit = (4.0 * kp_w * PM_MAD / (c_alpha_w * K_54))**2
    print(f"  Analytical wind-ignition barrier beta_(z,crit)^wind = {beta_wind_crit:.2f}")
    assert abs(beta_wind_crit - 17.650) < 0.01

    R_nl, M_nl, _, _, D1_nl, Lrd_nl = build_biot_savart_operators(1.0, 1e3, N=100)
    invR_nl = 1.0 / R_nl
    tani_c = 1.0 / np.sqrt(3.0)

    def solve_wind_bvp(beta_visc, guess):
        RHS_R = (1.5 * h_thin * alpha_0_w * beta_visc) * (R_nl / R_nl[-1])**(-2.5)
        def residual(R_loc):
            R_pos = np.maximum(R_loc, 1e-4)
            L_psi = R_pos[:, None] * (invR_nl[:, None] * D1_nl) + h_thin * Lrd_nl
            Brs = np.linalg.solve(np.diag(R_nl) - L_psi @ M_nl, R_pos * R_nl)
            psi_tot = 0.5 * R_nl**2 + M_nl @ Brs
            Bz = np.maximum((invR_nl**2) * (D1_nl @ psi_tot), 1e-12)
            tani = np.maximum(Brs / Bz, 0.0)
            w_bp = (tani / tani_c)**4 / (1.0 + (tani / tani_c)**4)
            kp_eff = kp_w * w_bp
            raw = RHS_R / (Bz**2) - 4.0 * kp_eff
            rem = 0.5 * (raw + np.sqrt(raw**2 + 1e-8))
            u = (-1.5 * h_thin * c_alpha_w + np.sqrt((1.5 * h_thin * c_alpha_w)**2 + 6.0 * h_thin * alpha_0_w * rem)) / (3.0 * h_thin * alpha_0_w)
            bz = np.sqrt(u**4 + 1.0)
            al = alpha_0_w + c_alpha_w / np.sqrt(bz)
            return R_loc - PM_MAD * (1.5 * h_thin + 4.0 * kp_eff / (al * bz))
        sol = root(residual, guess, method="hybr", tol=1e-12)
        err = np.max(np.abs(residual(sol.x)))
        L_psi = sol.x[:, None] * (invR_nl[:, None] * D1_nl) + h_thin * Lrd_nl
        Brs = np.linalg.solve(np.diag(R_nl) - L_psi @ M_nl, sol.x * R_nl)
        psi0 = (0.5 * R_nl**2 + M_nl @ Brs)[0]
        denom = np.sqrt(0.5 * RHS_R[0]) * (R_nl[0]**2) * (2.0**(-0.75))
        phi_BH = (2.0 * np.pi * psi0) / denom
        return phi_BH, sol.x, err

    g_lo = np.full(len(R_nl), 0.14)
    g_hi = np.full(len(R_nl), 5.80)
    for b_val in [200.0, 300.0, 400.0, 500.0]:
        p_lo, g_lo, e_lo = solve_wind_bvp(b_val, g_lo)
        p_hi, g_hi, e_hi = solve_wind_bvp(b_val, g_hi)
        assert e_lo < 1e-14 and e_hi < 1e-14
        assert p_lo < 0.02 and p_hi > 1000.0
        print(f"  beta_visc={b_val:5.0f}: SANE phi={p_lo:.4f} (Rmax={np.max(g_lo):.2f}, res={e_lo:.1e}) | "
              f"WIND-MAD phi_uncapped={p_hi:7.1f} [>=50] (Rmax={np.max(g_hi):.2f}, res={e_hi:.1e})")

    # Grid-robustness check at N=140, beta_visc=300
    R140, M140, _, _, D1_140, Lrd_140 = build_biot_savart_operators(1.0, 1e3, N=140)
    invR140 = 1.0 / R140
    RHS140 = (1.5 * h_thin * alpha_0_w * 300.0) * (R140 / R140[-1])**(-2.5)
    def res140(R_loc):
        R_pos = np.maximum(R_loc, 1e-4)
        L_psi = R_pos[:, None] * (invR140[:, None] * D1_140) + h_thin * Lrd_140
        Brs = np.linalg.solve(np.diag(R140) - L_psi @ M140, R_pos * R140)
        psi_tot = 0.5 * R140**2 + M140 @ Brs
        Bz = np.maximum((invR140**2) * (D1_140 @ psi_tot), 1e-12)
        tani = np.maximum(Brs / Bz, 0.0)
        kp_eff = kp_w * (tani / tani_c)**4 / (1.0 + (tani / tani_c)**4)
        raw = RHS140 / (Bz**2) - 4.0 * kp_eff
        rem = 0.5 * (raw + np.sqrt(raw**2 + 1e-8))
        u = (-1.5 * h_thin * c_alpha_w + np.sqrt((1.5 * h_thin * c_alpha_w)**2 + 6.0 * h_thin * alpha_0_w * rem)) / (3.0 * h_thin * alpha_0_w)
        bz = np.sqrt(u**4 + 1.0)
        al = alpha_0_w + c_alpha_w / np.sqrt(bz)
        return R_loc - PM_MAD * (1.5 * h_thin + 4.0 * kp_eff / (al * bz))
    sol140_lo = root(res140, np.full(140, 0.14), method="hybr", tol=1e-12)
    sol140_hi = root(res140, np.full(140, 5.80), method="hybr", tol=1e-12)
    e140_lo = np.max(np.abs(res140(sol140_lo.x)))
    e140_hi = np.max(np.abs(res140(sol140_hi.x)))
    assert e140_lo < 1e-14 and e140_hi < 1e-14
    print(f"  Grid-robustness check (N=140, beta_visc=300): SANE res={e140_lo:.1e} (Rmax={np.max(sol140_lo.x):.2f}), "
          f"WIND-MAD res={e140_hi:.1e} (Rmax={np.max(sol140_hi.x):.2f})")

    # -----------------------------------------------------------------------
    # BLOCK 4: In-Situ MRI Dynamo Scaling, Green's Function & Wave Attenuation
    # -----------------------------------------------------------------------
    print("\n[BLOCK 4] IN-SITU MRI DYNAMO SCALING (vs arXiv:2610.37758), GREEN'S FUNCTION & WAVE DAMPING")
    C_dyn_03 = (300.0**(-0.5)) / (np.sqrt(PM_MAD * 0.13) * 0.3)
    C_dyn_01 = (40000.0**(-0.5)) / (np.sqrt(PM_MAD * 0.008) * 0.1)
    C_dyn_mean = 0.5 * (C_dyn_03 + C_dyn_01)
    spread_pct = abs(C_dyn_03 - C_dyn_01) / C_dyn_mean * 100.0
    c_alpha_sim = 0.5 * (0.13 * np.sqrt(300.0) + 0.008 * np.sqrt(40000.0))
    assert spread_pct < 5.0
    print(f"  C_dyn(h=0.3) = {C_dyn_03:.4f}, C_dyn(h=0.1) = {C_dyn_01:.4f} (mean={C_dyn_mean:.4f}, spread={spread_pct:.2f}%)")
    print(f"  c_alpha = alpha*beta_p^(1/2): {0.13*np.sqrt(300):.4f} (h=0.3), {0.008*np.sqrt(40000):.4f} (h=0.1), mean={c_alpha_sim:.4f}")

    for label, ga, ca in [
        ("gamma_alpha=0.50", 0.50, c_alpha_sim),
        ("gamma_alpha=0.53 (Salvesen+16)", 0.53, c_alpha_sim * (300.0**0.03)),
    ]:
        print(f"  Self-consistent dynamo scaling [{label}]:")
        for h_val, a_sim, bp_sim, t_sim in [(0.3, 0.13, 300.0, 2e4), (0.2, 0.02, None, None), (0.1, 0.008, 4e4, 1e8)]:
            bp_p = (C_dyn_mean * np.sqrt(PM_MAD * ca) * h_val)**(-2.0 / (1.0 - ga))
            a_p = ca * bp_p**(-ga)
            q_1 = solve_q(1.5 * PM_MAD * h_val, h_val)
            q_2 = solve_q(3.0 * PM_MAD * h_val, h_val)
            R0, r_in = 20.0, 2.0
            t_mad_f1 = (PHI_MAD / (2.0 * np.pi * np.sqrt(3.0))) * (np.sqrt(bp_p) / (np.sqrt(a_p) * h_val**1.5)) * (R0**0.75) * ((R0 / r_in)**(2.0 - q_1))
            t_mad_f2 = (PHI_MAD / (4.0 * np.pi * np.sqrt(3.0))) * (np.sqrt(bp_p) / (np.sqrt(a_p) * h_val**1.5)) * (R0**0.75) * ((R0 / r_in)**(2.0 - q_2))
            Gamma_w = (4.0 / 9.0) * 0.1 / (PM_MAD * a_p * h_val**3)
            print(f"    h={h_val:.1f}: alpha={a_p:.4f} (sim={a_sim}), beta_p={bp_p:8.1f} (sim={bp_sim}), "
                  f"t_MAD(f=1)={t_mad_f1:.2e}, t_MAD(f=2)={t_mad_f2:.2e} (sim={t_sim}), Gamma_wave={Gamma_w:.1f}")

    # Strict positivity of discrete upwind Green's function G_psi(r_in; R_0) > 0
    Rd, Md, D1cd, D2cd, D1upd, Lrdd = build_biot_savart_operators(2.0, 2000.0, N=150)
    invRd = 1.0 / Rd
    for R_eff, h_val in [(0.135, 0.03), (0.45, 0.10), (1.35, 0.30), (2.70, 0.30)]:
        L_up = R_eff * (invRd[:, None] * D1upd) + h_val * Lrdd
        A_up = np.diag(Rd) - L_up @ Md
        G_row0 = np.linalg.solve(A_up.T, Md[0, :])
        assert np.all(G_row0 > 0.0)
    print("  Strict positivity of discrete Green's function G_psi(r_in; R_0) > 0 verified for all tested (R_eff, h).")

    # Localized ring capture test at R0 = 30 r_in
    R_ring, M_ring, D1c_r, D2c_r, _, _ = build_biot_savart_operators(1.0, 1e3, N=160)
    invR_r = 1.0 / R_ring
    R0_r = 30.0
    idx0_r = np.argmin(np.abs(R_ring - R0_r))
    rhs_ring = np.exp(-0.5 * ((np.log(R_ring) - np.log(R0_r)) / 0.15)**2)
    for R_eff, h_val in [(0.45, 0.1), (1.35, 0.3), (2.00, 0.3)]:
        q_ex = solve_q(R_eff, h_val)
        L_r = R_eff * (invR_r[:, None] * D1c_r) + h_val * (invR_r[:, None] * (D2c_r - 2.0 * D1c_r))
        psi_ring = M_ring @ np.linalg.solve(np.diag(R_ring) - L_r @ M_ring, rhs_ring)
        T_num = psi_ring[0] / psi_ring[idx0_r]
        T_pow = (R_ring[0] / R_ring[idx0_r])**(2.0 - q_ex)
        ratio = T_num / T_pow
        assert 0.5 < ratio < 1.0
        print(f"  Ring capture (R_eff={R_eff:4.2f}, h={h_val:3.1f}, q={q_ex:.3f}): "
              f"psi(r_in)/psi(R0)={T_num:.4e}, (r_in/R0)^(2-q)={T_pow:.4e}, ratio={ratio:.3f}")

    # Distributed coherent dynamo BVP steady-state upper bound phi_BH^dyn,max(h)
    print("  Distributed coherent dynamo BVP upper bound phi_BH^dyn,max(h) on [2, 2000] r_g:")
    for f_vert, s_val in [(1.0, 0.0), (2.0, 0.0), (2.0, 0.4)]:
        vals_str = []
        for h_val in [0.03, 0.10, 0.20, 0.30, 0.35]:
            bp = (C_dyn_mean * np.sqrt(PM_MAD * c_alpha_sim) * h_val)**(-4.0)
            a_d = c_alpha_sim / np.sqrt(bp)
            R_eff = 1.5 * PM_MAD * f_vert * h_val
            L_c = R_eff * (invRd[:, None] * D1cd) + h_val * (invRd[:, None] * (D2cd - 2.0 * D1cd))
            pref = np.sqrt(4.0 / (3.0 * a_d * bp * h_val))
            rhs_d = pref * (Rd**(-0.25)) * ((Rd / Rd[0])**(0.5 * s_val))
            phi_max = 2.0 * np.pi * (Md @ np.linalg.solve(np.diag(Rd) - L_c @ Md, rhs_d))[0]
            if h_val <= 0.10:
                assert phi_max < 5.0
            if f_vert == 2.0 and s_val == 0.4 and h_val >= 0.30:
                assert phi_max >= PHI_MAD
            vals_str.append(f"h={h_val:.2f}:{phi_max:5.2f}")
        print(f"    (f_vert={f_vert:.1f}, s={s_val:.1f}, h_crit={h_crit_exact(PM_MAD, f_vert, s_val):.4f}): " + ", ".join(vals_str))

    # Complex frequency-domain Biot-Savart BVP for cyclic dynamo waves
    Rw, Mw, D1cw, D2cw, _, _ = build_biot_savart_operators(2.0, 200.0, N=140)
    invRw = 1.0 / Rw
    R0_w = 20.0
    idx0_w = np.argmin(np.abs(Rw - R0_w))
    rhs_w = np.exp(-0.5 * ((np.log(Rw) - np.log(R0_w)) / 0.15)**2)
    ac_dc_ratios = {}
    for h_val, a_val in [(0.3, 0.13), (0.2, 0.02), (0.1, 0.008)]:
        R_eff = 1.5 * PM_MAD * h_val
        omega_val = 0.1 * (R0_w**(-1.5))
        coeff_freq = -1j * omega_val * PM_MAD / (a_val * h_val * Rw * (Rw**(-1.5)))
        L_w = R_eff * (invRw[:, None] * D1cw) + h_val * (invRw[:, None] * (D2cw - 2.0 * D1cw))
        psi_dc = Mw @ np.linalg.solve(np.diag(Rw) - L_w @ Mw, rhs_w)
        psi_ac = Mw @ np.linalg.solve(np.diag(Rw) + (np.diag(coeff_freq) - L_w) @ Mw, rhs_w)
        T_dc = abs(psi_dc[0] / psi_dc[idx0_w])
        T_ac = abs(psi_ac[0] / psi_ac[idx0_w])
        ac_dc_ratios[h_val] = T_ac / T_dc
        print(f"  Cyclic wave BVP (h={h_val:.1f}, alpha={a_val:.3f}): DC={T_dc:.3e}, AC={T_ac:.3e}, AC/DC={T_ac/T_dc:.3e}")
    assert ac_dc_ratios[0.3] > 0.5 and ac_dc_ratios[0.2] < 0.01 and ac_dc_ratios[0.1] < 0.01
    assert ac_dc_ratios[0.3] / ac_dc_ratios[0.1] > 100.0

    # -----------------------------------------------------------------------
    # BLOCK 5: Radiation-Driven (Poynting-Robertson) Battery Poloidal Bounds
    # -----------------------------------------------------------------------
    print("\n[BLOCK 5] RADIATION-DRIVEN (POYNTING-ROBERTSON) BATTERY POLOIDAL MAD BOUNDS")
    Phi_dot_0 = 2.0 * np.pi * M_P * C_CGS**3 / E_ESU
    print(f"  Universal PR flux rate Phi_dot_0 = 2*pi*m_p*c^3/e = {Phi_dot_0:.4e} G cm^2 s^-1")

    r_bat = 6.0
    pref_pr = (PHI_MAD / np.pi) * np.sqrt(3.0 / (8.0 * ETA_RAD)) * np.sqrt(M_E / M_P) * (r_bat**1.5) / (np.sqrt(R_E) * C_CGS)
    M_crit_salp = ((T_SALPETER / pref_pr)**(2.0 / 3.0) * C_CGS**2 / G_CGS) / M_SUN
    M_crit_hubb = ((T_HUBBLE / pref_pr)**(2.0 / 3.0) * C_CGS**2 / G_CGS) / M_SUN
    assert 1.0e7 < M_crit_salp < 1.2e7
    assert 5.0e8 < M_crit_hubb < 5.3e8
    print(f"  Ideal zero-diffusion Eddington mass cutoffs (r_bat=6 r_g):")
    print(f"    Salpeter time (45 Myr): M_crit = {M_crit_salp:.3e} M_sun")
    print(f"    Hubble time (13.8 Gyr): M_crit = {M_crit_hubb:.3e} M_sun")

    R_pr, M_pr, D1c_pr, D2c_pr, _, _ = build_biot_savart_operators(2.0, 2000.0, N=160)
    invR_pr = 1.0 / R_pr
    pr_cases = [
        ("BHXRB (10 Msun, Edd thin)", 0.05, 0.05, 10.0,  1.0,    1.0),
        ("GX 339-4 Soft (8 Msun)",    0.03, 0.03,  8.0,  0.20,   0.20),
        ("GX 339-4 Hard (8 Msun)",    0.35, 0.10,  8.0,  0.02,   0.02),
        ("Quasar (1e8 Msun, 0.3Edd)", 0.03, 0.03, 1e8,   0.30,   0.30),
        ("Quasar (1e8 Msun, Edd)",    0.03, 0.05, 1e8,   1.0,    1.0),
        ("Sgr A* (4e6 Msun)",         0.40, 0.10, 4e6,   3.4e-8, 1e-9),
        ("M87* (6.5e9 Msun)",         0.40, 0.10, 6.5e9, 3.5e-6, 1e-6),
    ]
    for name, h_val, a_val, M_msun, mdot, l_edd in pr_cases:
        R_eff = 1.5 * PM_MAD * h_val
        L_pr = R_eff * (invR_pr[:, None] * D1c_pr) + h_val * (invR_pr[:, None] * (D2c_pr - 2.0 * D1c_pr))
        psi_t = M_pr @ np.linalg.solve(np.diag(R_pr) - L_pr @ M_pr, 1.0 / R_pr)
        psi_in = psi_t[0]
        assert 0.35 < psi_in < 0.65

        M_g = M_msun * M_SUN
        rg = G_CGS * M_g / C_CGS**2
        tg = rg / C_CGS
        L_edd = 4.0 * np.pi * G_CGS * M_g * M_P * C_CGS / SIGMA_T
        Mdot = mdot * (L_edd / (ETA_RAD * C_CGS**2))
        Phi_MAD = PHI_MAD * np.sqrt(Mdot * rg**2 * C_CGS)
        t_min_s = Phi_MAD / (Phi_dot_0 * l_edd * r_bat**(-1.5))
        t_min_cf = tg * (PHI_MAD / np.pi) * np.sqrt(3.0 / (8.0 * ETA_RAD)) * np.sqrt(M_E / M_P) * np.sqrt(rg / R_E) * (np.sqrt(mdot) / l_edd) * r_bat**1.5
        assert abs(t_min_s / t_min_cf - 1.0) < 1e-12
        Phi_eq_PR = psi_in * (PM_MAD * l_edd / (a_val * h_val)) * Phi_dot_0 * tg
        ratio_ss = Phi_eq_PR / Phi_MAD
        assert ratio_ss < 1e-6
        print(f"  {name:26s}: psi_tilde(2rg)={psi_in:.3f}, phi_eq_PR/phi_MAD={ratio_ss:.2e}, t_min_ideal={t_min_s/YR_SEC:.2e} yr")

    # -----------------------------------------------------------------------
    # BLOCK 6: Full-Range Astrophysical Benchmarks & Unified Regime Map
    # -----------------------------------------------------------------------
    print("\n[BLOCK 6] FULL-RANGE ASTROPHYSICAL BENCHMARKS & UNIFIED REGIME CLASSIFICATION")
    # 1 & 2: M87* and Sgr A* full-range Biot-Savart BVP
    for name, rout_rg, h_val, s_val, M_msun, Mdot_yr, B_obs, ell_rat in [
        ("M87*",   5.5e5, 0.40, 0.5, 6.5e9, 5.0e-4, 1.0e-4, 0.3),
        ("Sgr A*", 3.7e5, 0.40, 0.5, 4.0e6, 3.0e-9, 2.0e-3, 0.3),
    ]:
        r_in_rg = 2.0
        Rb, Mb, D1cb, D2cb, _, _ = build_biot_savart_operators(r_in_rg, rout_rg, N=200)
        invRb = 1.0 / Rb
        M_g = M_msun * M_SUN
        rg = G_CGS * M_g / C_CGS**2
        tg = rg / C_CGS
        Mdot_BH = Mdot_yr * M_SUN / YR_SEC
        Phi_MAD = PHI_MAD * np.sqrt(Mdot_BH * rg**2 * C_CGS)
        f_coh = ell_rat**1.5
        bp_dyn = (C_dyn_mean * np.sqrt(PM_MAD * c_alpha_sim) * h_val)**(-4.0)
        a_dyn = c_alpha_sim / np.sqrt(bp_dyn)
        q_1 = solve_q(1.5 * PM_MAD * h_val, h_val)
        t_dyn_yr = ((PHI_MAD / (2.0 * np.pi * np.sqrt(3.0))) * (np.sqrt(bp_dyn) / (np.sqrt(a_dyn) * h_val**1.5)) * (20.0**0.75) * ((20.0 / r_in_rg)**(2.0 - q_1 - 0.5 * s_val))) * tg / YR_SEC
        Gamma_w = (4.0 / 9.0) * 0.1 / (PM_MAD * a_dyn * h_val**3)
        print(f"  {name} (Phi_MAD={Phi_MAD:.2e} G cm^2, Delta(f=1)={q_1 - 1.25 + 0.5*s_val:+.3f}, t_MAD^dyn={t_dyn_yr:.2e} yr, Gamma_wave={Gamma_w:.2f}):")
        assert (q_1 - 1.25 + 0.5 * s_val) > 0.15 and t_dyn_yr < 100.0 and Gamma_w < 2.0
        for fv in [1.0, 1.5, 2.0]:
            R_eff = 1.5 * PM_MAD * fv * h_val
            q_ex = solve_q(R_eff, h_val)
            Lb = R_eff * (invRb[:, None] * D1cb) + h_val * (invRb[:, None] * (D2cb - 2.0 * D1cb))
            psi_tot = 0.5 * Rb**2 + Mb @ np.linalg.solve(np.diag(Rb) - Lb @ Mb, R_eff * Rb)
            f_cap = 2.0 * psi_tot[0] / (rout_rg**2)
            C_bvp = f_cap / ((r_in_rg / rout_rg)**(2.0 - q_ex))
            B_crit_u = Phi_MAD / (np.pi * (rout_rg * rg)**2 * f_cap)
            B_crit_t = B_crit_u / f_coh
            if fv >= 1.5:
                assert B_obs > B_crit_t
            print(f"    f_vert={fv:.1f}: q={q_ex:.3f}, C_BVP={C_bvp:.3f}, B_crit(uniform)={B_crit_u:.2e} G, "
                  f"B_crit(ell=0.3 r_B)={B_crit_t:.2e} G (obs={B_obs:.1e} G)")

    # 3, 4, 5: GX 339-4 Hard, GX 339-4 Soft, Luminous Thin-Disk Quasar (full-range BVP)
    other_cases = [
        ("GX 339-4 Hard (inner)", 8.0,   0.02, 0.35, 0.3, 50.0,  0.10),
        ("GX 339-4 Soft (thin)",  8.0,   0.20, 0.03, 0.0, 1e5,   0.03),
        ("Luminous Quasar",       1e8,   0.30, 0.03, 0.0, 1e4,   0.03),
    ]
    for name, M_msun, mdot, h_val, s_val, rout_rg, a_std in other_cases:
        r_in_rg = 2.0
        Rb, Mb, D1cb, D2cb, _, _ = build_biot_savart_operators(r_in_rg, rout_rg, N=180)
        invRb = 1.0 / Rb
        M_g = M_msun * M_SUN
        rg = G_CGS * M_g / C_CGS**2
        tg = rg / C_CGS
        L_edd = 4.0 * np.pi * G_CGS * M_g * M_P * C_CGS / SIGMA_T
        Mdot_BH = mdot * (L_edd / (ETA_RAD * C_CGS**2))
        Phi_MAD = PHI_MAD * np.sqrt(Mdot_BH * rg**2 * C_CGS)
        R_eff = 1.5 * PM_MAD * h_val
        q_ex = solve_q(R_eff, h_val)
        Delta = q_ex - 1.25 + 0.5 * s_val
        Lb = R_eff * (invRb[:, None] * D1cb) + h_val * (invRb[:, None] * (D2cb - 2.0 * D1cb))
        psi_tot = 0.5 * Rb**2 + Mb @ np.linalg.solve(np.diag(Rb) - Lb @ Mb, R_eff * Rb)
        f_cap = 2.0 * psi_tot[0] / (rout_rg**2)
        B_crit_u = Phi_MAD / (np.pi * (rout_rg * rg)**2 * f_cap)
        Mdot_out = Mdot_BH * (rout_rg / r_in_rg)**s_val
        eps_v = min(1.5 * a_std * h_val**2, 0.3)
        P_out = Mdot_out * h_val * (C_CGS * rout_rg**(-0.5)) / (4.0 * np.pi * eps_v * (rout_rg * rg)**2)
        beta_crit_u = 8.0 * np.pi * P_out / (B_crit_u**2)
        bp_dyn = (C_dyn_mean * np.sqrt(PM_MAD * c_alpha_sim) * h_val)**(-4.0)
        a_dyn = c_alpha_sim / np.sqrt(bp_dyn)
        Gamma_w = (4.0 / 9.0) * 0.1 / (PM_MAD * a_dyn * h_val**3)
        R0_d = min(20.0, 0.5 * rout_rg)
        t_dyn_s = ((PHI_MAD / (2.0 * np.pi * np.sqrt(3.0))) * (np.sqrt(bp_dyn) / (np.sqrt(a_dyn) * h_val**1.5)) * (R0_d**0.75) * ((R0_d / r_in_rg)**(2.0 - q_ex - 0.5 * s_val))) * tg
        f_vert_crit = (K_hankel(1.25 - 0.5 * s_val) + (1.25 - 0.5 * s_val) * h_val) / (1.5 * PM_MAD * h_val)
        if h_val >= 0.3:
            assert Delta > 0.0 and t_dyn_s < 10.0 and Gamma_w < 5.0
        else:
            assert Delta < -1.0 and beta_crit_u < 1e-6 and f_vert_crit > 10.0 and Gamma_w > 1e5
        print(f"  {name:22s}: Phi_MAD={Phi_MAD:.2e} G cm^2, q={q_ex:.3f}, Delta={Delta:+.3f}, "
              f"B_crit(u)={B_crit_u:.2e} G (beta_crit={beta_crit_u:.2e}), f_vert_crit={f_vert_crit:.2f}, "
              f"t_MAD^dyn={t_dyn_s:.2e} s, Gamma_wave={Gamma_w:.2e}")

    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
