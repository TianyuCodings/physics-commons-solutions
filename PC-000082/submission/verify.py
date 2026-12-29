#!/usr/bin/env python3
"""
Verification script for PC-000082 (Revised Submission):
"Origin of the Magnetic Flux in Magnetically Arrested Black-Hole Accretion:
Finite-Thickness Flux-Transport Bounds, In-Situ MRI Dynamo Closures, and
Radiation-Battery Limits"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network access).
Reproduces every analytical identity, BVP solution, unclipped wind-BVP audit,
3-run arXiv:2610.37758 dynamo calibration, consistent-f_vert timescale and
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

PHI_MAD = 50.0        # Thick-disk MAD saturation (Gaussian units; Narayan et al. 2022)
PHI_MAD_THIN = 20.0   # Thin-disk MAD saturation adopted in arXiv:2610.37758 at h/r=0.1
PM_MAD = 3.0          # Turbulent magnetic Prandtl number nu/eta (Jacquemin-Ide+2025/26, arXiv:2510.25842)
ETA_RAD = 0.1         # Standard radiative efficiency convention for Mdot_Edd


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
      - 2nd-order centered finite-difference operators (D1_c, D2_c) [open radial BCs]
      - 1st-order upwind advection operator (D1_up) + conservative finite-volume
        radial diffusion operator (L_rd) [zero radial diffusive flux BCs; M-matrix].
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

    # 2nd-order centered operators (open one-sided boundary stencils)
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

    # 1st-order upwind advection + conservative finite-volume radial diffusion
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
    print("PC-000082 VERIFICATION SUITE (REVISED)")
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
    print("  Duality K(q)*K(2-q) = 1 verified to < 1e-14 on q in [0.25, 1.50].")
    print(f"  K(1) = {K_1:.8f}, K(5/4) = {K_54:.8f}")

    # Closed-form critical aspect ratio h_crit(Pm, f_vert, s)
    hc_cases = [
        (3.0, 1.0, 0.0), (3.0, 1.0, 0.3), (3.0, 1.0, 0.5),
        (3.0, 2.0, 0.0), (3.0, 2.0, 0.3), (3.0, 2.0, 0.5),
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
    print("  Bessel reduction verified to < 1e-10 for x in [0.01, 100].")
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
    # BLOCK 3: Unclipped Audit of Constant-Mdot Wind-Coupled Thin-Disk BVP
    #          (Demonstrating Withdrawal of Spurious Wind-Locked MAD Branch)
    # -----------------------------------------------------------------------
    print("\n[BLOCK 3] UNCLIPPED AUDIT OF WIND-COUPLED THIN-DISK BVP (EQ. 22 BREAKDOWN)")
    c_alpha_w, alpha_0_w, kp_w, h_thin = 2.0, 0.02, 1.0, 0.03
    tani_c = 1.0 / np.sqrt(3.0)
    beta_wind_crit = (4.0 * kp_w * PM_MAD / (c_alpha_w * K_54))**2
    assert abs(beta_wind_crit - 17.650) < 0.01
    print(f"  Local wind-ignition scale beta_(z,crit)^wind = {beta_wind_crit:.2f} (local scaling only)")

    R_nl, M_nl, _, _, D1_nl, Lrd_nl = build_biot_savart_operators(1.0, 1e3, N=100)
    invR_nl = 1.0 / R_nl
    N_nl = len(R_nl)

    # 3a. Verify that the previously clipped upper branch violates Eq. (22) in all 100/100 cells
    print("  [3a] Audit of previously clipped upper-branch operator (N=100):")
    g_hi_old = np.full(N_nl, 5.80)
    for b_val in [200.0, 300.0, 500.0]:
        RHS_R = (1.5 * h_thin * alpha_0_w * b_val) * (R_nl / R_nl[-1])**(-2.5)
        def res_clipped(R_loc):
            R_pos = np.maximum(R_loc, 1e-4)
            L_psi = R_pos[:, None] * (invR_nl[:, None] * D1_nl) + h_thin * Lrd_nl
            Brs = np.linalg.solve(np.diag(R_nl) - L_psi @ M_nl, R_pos * R_nl)
            psi_tot = 0.5 * R_nl**2 + M_nl @ Brs
            Bz = np.maximum((invR_nl**2) * (D1_nl @ psi_tot), 1e-12)
            tani = np.maximum(Brs / Bz, 0.0)
            kp_eff = kp_w * (tani / tani_c)**4 / (1.0 + (tani / tani_c)**4)
            raw = RHS_R / (Bz**2) - 4.0 * kp_eff
            rem = 0.5 * (raw + np.sqrt(raw**2 + 1e-8))
            u = (-1.5 * h_thin * c_alpha_w + np.sqrt((1.5 * h_thin * c_alpha_w)**2 + 6.0 * h_thin * alpha_0_w * rem)) / (3.0 * h_thin * alpha_0_w)
            bz = np.sqrt(u**4 + 1.0)
            al = alpha_0_w + c_alpha_w / np.sqrt(bz)
            return R_loc - PM_MAD * (1.5 * h_thin + 4.0 * kp_eff / (al * bz))
        sol_c = root(res_clipped, g_hi_old, method="hybr", tol=1e-12)
        g_hi_old = sol_c.x
        L_psi = sol_c.x[:, None] * (invR_nl[:, None] * D1_nl) + h_thin * Lrd_nl
        Brs = np.linalg.solve(np.diag(R_nl) - L_psi @ M_nl, sol_c.x * R_nl)
        psi_tot = 0.5 * R_nl**2 + M_nl @ Brs
        Bz = (invR_nl**2) * (D1_nl @ psi_tot)
        tani = np.maximum(Brs / Bz, 0.0)
        kp_eff = kp_w * (tani / tani_c)**4 / (1.0 + (tani / tani_c)**4)
        raw = RHS_R / (Bz**2) - 4.0 * kp_eff
        rem = 0.5 * (raw + np.sqrt(raw**2 + 1e-8))
        u = (-1.5 * h_thin * c_alpha_w + np.sqrt((1.5 * h_thin * c_alpha_w)**2 + 6.0 * h_thin * alpha_0_w * rem)) / (3.0 * h_thin * alpha_0_w)
        bz = np.sqrt(u**4 + 1.0)
        al = alpha_0_w + c_alpha_w / np.sqrt(bz)
        LHS_22 = (Bz**2) * (1.5 * h_thin * (alpha_0_w * bz + c_alpha_w * np.sqrt(bz)) + 4.0 * kp_eff)
        ratio_22 = LHS_22 / RHS_R
        n_neg = int(np.sum(raw < 0.0))
        assert n_neg == N_nl and np.allclose(bz, 1.0, atol=1e-4) and np.allclose(al, 2.02, atol=1e-4)
        assert ratio_22.min() > 1.04 and ratio_22.max() > 2.0e4
        print(f"    beta_visc={b_val:4.0f}: clipped in {n_neg}/{N_nl} cells, bz=1.000, alpha=2.020, "
              f"LHS_22/RHS_22 in [{ratio_22.min():.3f}, {ratio_22.max():.3e}] (INVALID)")

    # 3b. True unclipped 2N solve (no clipping, no beta_z >= 1 floor) verifying exact Eq. (22) residual
    def solve_unclipped_2N(R_g, M_g, D1_g, Lrd_g, beta_visc, y0):
        Ng = len(R_g)
        invRg = 1.0 / R_g
        RHS_R = (1.5 * h_thin * alpha_0_w * beta_visc) * (R_g / R_g[-1])**(-2.5)
        def res_2N(y):
            R_loc = np.exp(np.clip(y[:Ng], -30.0, 30.0))
            bz = np.exp(np.clip(y[Ng:], -40.0, 40.0))
            L_psi = R_loc[:, None] * (invRg[:, None] * D1_g) + h_thin * Lrd_g
            Brs = np.linalg.solve(np.diag(R_g) - L_psi @ M_g, R_loc * R_g)
            psi_tot = 0.5 * R_g**2 + M_g @ Brs
            Bz = (invRg**2) * (D1_g @ psi_tot)
            if np.any(Bz <= 0.0):
                return np.full(2 * Ng, 1e6)
            tani = np.maximum(Brs / Bz, 0.0)
            kp_eff = kp_w * (tani / tani_c)**4 / (1.0 + (tani / tani_c)**4)
            al = alpha_0_w + c_alpha_w / np.sqrt(bz)
            R_rhs = PM_MAD * (1.5 * h_thin + 4.0 * kp_eff / (al * bz))
            LHS_22 = (Bz**2) * (1.5 * h_thin * (alpha_0_w * bz + c_alpha_w * np.sqrt(bz)) + 4.0 * kp_eff)
            return np.concatenate([np.log(R_loc / R_rhs), np.log(LHS_22 / RHS_R)])
        sol = root(res_2N, y0, method="hybr", options={"maxfev": 80000})
        R_loc = np.exp(sol.x[:Ng])
        bz = np.exp(sol.x[Ng:])
        L_psi = R_loc[:, None] * (invRg[:, None] * D1_g) + h_thin * Lrd_g
        Brs = np.linalg.solve(np.diag(R_g) - L_psi @ M_g, R_loc * R_g)
        psi_tot = 0.5 * R_g**2 + M_g @ Brs
        Bz = (invRg**2) * (D1_g @ psi_tot)
        tani = np.maximum(Brs / Bz, 0.0)
        kp_eff = kp_w * (tani / tani_c)**4 / (1.0 + (tani / tani_c)**4)
        al = alpha_0_w + c_alpha_w / np.sqrt(bz)
        LHS_22 = (Bz**2) * (1.5 * h_thin * (alpha_0_w * bz + c_alpha_w * np.sqrt(bz)) + 4.0 * kp_eff)
        eq22_err = np.max(np.abs(LHS_22 - RHS_R) / RHS_R)
        # Verify analytical upper bound 4*kp_eff*Bz^2 < RHS_R everywhere
        assert np.all(4.0 * kp_eff * (Bz**2) < RHS_R * (1.0 + 1e-6))
        vr_vk_max = np.max(1.5 * al * h_thin**2 + 4.0 * kp_eff * h_thin / bz)
        denom = np.sqrt(0.5 * RHS_R[0]) * (R_g[0]**2) * (2.0**(-0.75))
        phi_BH = (2.0 * np.pi * psi_tot[0]) / denom
        return sol.x, eq22_err, phi_BH, R_loc, bz, al, tani, vr_vk_max

    print("  [3b] Genuine UNCLIPPED 2N solve (max |LHS_22 - RHS_22|/RHS_22 < 1e-7):")
    # Lower SANE branch (valid thin disk)
    y_lo = np.concatenate([np.log(np.full(N_nl, 0.14)), np.log(np.full(N_nl, 1000.0))])
    for b_val in [1000.0, 500.0, 300.0]:
        y_lo, eq22_e, phi_lo, R_lo, bz_lo, al_lo, _, vr_lo = solve_unclipped_2N(R_nl, M_nl, D1_nl, Lrd_nl, b_val, y_lo)
        assert eq22_e < 1e-7 and phi_lo < 0.01 and bz_lo.min() > 5.0 and vr_lo < 2e-3
        print(f"    SANE  beta_visc={b_val:4.0f}: phi={phi_lo:.5f}, bz_min={bz_lo.min():5.2f}, "
              f"max(vr/vk)={vr_lo:.2e}, eq22_err={eq22_e:.1e} [VALID]")

    # Formal unclipped upper branch (physically invalid: beta_z << 1, vr/vk >> 1, alpha >> 1)
    bz_init = np.full(N_nl, 18.0)
    al_init = alpha_0_w + c_alpha_w / np.sqrt(bz_init)
    R_init = PM_MAD * (1.5 * h_thin + 4.0 * kp_w / (al_init * bz_init))
    y_hi = np.concatenate([np.log(R_init), np.log(bz_init)])
    upper_100 = {}
    for b_val in [300.0, 500.0, 1000.0]:
        y_hi, eq22_e, phi_hi, R_hi, bz_hi, al_hi, tani_hi, vr_hi = solve_unclipped_2N(R_nl, M_nl, D1_nl, Lrd_nl, b_val, y_hi)
        assert eq22_e < 1e-7
        assert bz_hi.min() < 2e-4 and al_hi.max() > 180.0 and vr_hi > 1e3
        upper_100[b_val] = (phi_hi, R_hi.max(), bz_hi.min(), vr_hi)
        print(f"    UPPER beta_visc={b_val:4.0f}: phi={phi_hi:7.1f}, bz_min={bz_hi.min():.2e}, alpha_max={al_hi.max():6.1f}, "
              f"max(vr/vk)={vr_hi:.2e}, eq22_err={eq22_e:.1e} [UNPHYSICAL]")

    # Grid-non-convergence check of unclipped upper branch at N=140, beta_visc=300
    R140, M140, _, _, D1_140, Lrd_140 = build_biot_savart_operators(1.0, 1e3, N=140)
    bz_i140 = np.full(140, 18.0)
    al_i140 = alpha_0_w + c_alpha_w / np.sqrt(bz_i140)
    R_i140 = PM_MAD * (1.5 * h_thin + 4.0 * kp_w / (al_i140 * bz_i140))
    y_hi140 = np.concatenate([np.log(R_i140), np.log(bz_i140)])
    _, eq22_140, phi_140, R_hi140, bz_140, _, _, vr_140 = solve_unclipped_2N(R140, M140, D1_140, Lrd_140, 300.0, y_hi140)
    assert eq22_140 < 1e-7 and abs(R_hi140.max() / upper_100[300.0][1] - 1.0) > 0.20
    print(f"    Grid sensitivity (beta_visc=300): N=100 R_max={upper_100[300.0][1]:.1f} (vr/vk={upper_100[300.0][3]:.2e}) "
          f"vs N=140 R_max={R_hi140.max():.1f} (vr/vk={vr_140:.2e}) -> non-converged; wind-locked MAD WITHDRAWN.")

    # -----------------------------------------------------------------------
    # BLOCK 4: In-Situ MRI Dynamo Closure (All 3 Runs of arXiv:2610.37758),
    #          Consistent-f_vert Timescales, Strictly Positive Green's Function
    #          & Cyclic Dynamo-Wave Diffusive Attenuation
    # -----------------------------------------------------------------------
    print("\n[BLOCK 4] IN-SITU MRI DYNAMO (ALL 3 RUNS OF arXiv:2610.37758), GREEN'S FUNCTION & WAVE DAMPING")
    # Exact values from arXiv:2610.37758:
    #   Sec 3.2/3.3: (h=0.3: alpha=0.13, beta_p=300), (h=0.2: alpha=0.02, beta_p=7e3), (h=0.1: alpha=0.008, beta_p=4e4)
    #   Sec 6.1:     (h=0.2: alpha=0.03, beta_p^-1=1e-4; using Sec 3.2 beta_p=7e3 gives C_dyn=0.1992)
    C_03 = (300.0**(-0.5)) / (np.sqrt(PM_MAD * 0.13) * 0.3)
    C_02_a02 = (7000.0**(-0.5)) / (np.sqrt(PM_MAD * 0.02) * 0.2)
    C_02_a03 = (7000.0**(-0.5)) / (np.sqrt(PM_MAD * 0.03) * 0.2)
    C_02_sec6 = (10000.0**(-0.5)) / (np.sqrt(PM_MAD * 0.03) * 0.2)
    C_01 = (40000.0**(-0.5)) / (np.sqrt(PM_MAD * 0.008) * 0.1)

    assert abs(C_03 - 0.3082) < 5e-4 and abs(C_01 - 0.3227) < 5e-4
    assert abs(C_02_a02 - 0.2440) < 5e-4 and abs(C_02_a03 - 0.1992) < 5e-4
    print(f"  C_dyn(h=0.3, a=0.13,  bp=300)   = {C_03:.4f}")
    print(f"  C_dyn(h=0.2, a=0.02,  bp=7e3)   = {C_02_a02:.4f}  [Sec 3.2/3.3]")
    print(f"  C_dyn(h=0.2, a=0.03,  bp=7e3)   = {C_02_a03:.4f}  [Sec 6.1 alpha=0.03, Sec 3.2 bp=7e3]")
    print(f"  C_dyn(h=0.2, a=0.03,  bp=1e4)   = {C_02_sec6:.4f}  [Sec 6.1 rounded bp^-1=1e-4]")
    print(f"  C_dyn(h=0.1, a=0.008, bp=4e4)   = {C_01:.4f}")

    # 4a. Out-of-sample test when (C_dyn, c_alpha) are fitted ONLY to h=0.3 and h=0.1
    C_2fit = 0.5 * (C_03 + C_01)
    ca_2fit_050 = 0.5 * (0.13 * np.sqrt(300.0) + 0.008 * np.sqrt(40000.0))
    ca_2fit_053 = ca_2fit_050 * (300.0**0.03)
    bp02_pred_050 = (C_2fit * np.sqrt(PM_MAD * ca_2fit_050) * 0.2)**(-4.0)
    bp02_pred_053 = (C_2fit * np.sqrt(PM_MAD * ca_2fit_053) * 0.2)**(-2.0 / 0.47)
    assert 3.5 < 7000.0 / bp02_pred_050 < 3.9
    assert 3.1 < 7000.0 / bp02_pred_053 < 3.5
    print(f"  2-run fit (h=0.3, 0.1; C_dyn={C_2fit:.4f}, c_alpha={ca_2fit_050:.4f}) out-of-sample test at h=0.2:")
    print(f"    gamma_alpha=0.50: pred beta_p={bp02_pred_050:.1f} vs sim 7000 (factor {7000.0/bp02_pred_050:.2f}x too low)")
    print(f"    gamma_alpha=0.53: pred beta_p={bp02_pred_053:.1f} vs sim 7000 (factor {7000.0/bp02_pred_053:.2f}x too low)")

    # 4b. Full 3-run empirical calibration (geometric mean in log space on Sec 3.2/3.3 dataset)
    C_3arr = np.array([C_03, C_02_a02, C_01])
    ca_3arr_050 = np.array([0.13 * np.sqrt(300.0), 0.02 * np.sqrt(7000.0), 0.008 * np.sqrt(40000.0)])
    ca_3arr_053 = np.array([0.13 * (300.0**0.53), 0.02 * (7000.0**0.53), 0.008 * (40000.0**0.53)])
    C_dyn_3g = np.exp(np.mean(np.log(C_3arr)))
    c_alpha_3g_050 = np.exp(np.mean(np.log(ca_3arr_050)))
    c_alpha_3g_053 = np.exp(np.mean(np.log(ca_3arr_053)))
    spread_3_a02 = (C_3arr.max() - C_3arr.min()) / np.mean(C_3arr) * 100.0
    C_3arr_a03 = np.array([C_03, C_02_a03, C_01])
    spread_3_a03 = (C_3arr_a03.max() - C_3arr_a03.min()) / np.mean(C_3arr_a03) * 100.0
    assert 25.0 < spread_3_a02 < 30.0 and 42.0 < spread_3_a03 < 47.0
    print(f"  3-run calibration (Sec 3.2/3.3): C_dyn_geom={C_dyn_3g:.4f} (mean={np.mean(C_3arr):.4f}, "
          f"peak-to-peak spread={spread_3_a02:.1f}% [a02=0.02] / {spread_3_a03:.1f}% [a02=0.03])")
    print(f"    c_alpha_geom(gamma=0.50)={c_alpha_3g_050:.4f}, c_alpha_geom(gamma=0.53)={c_alpha_3g_053:.4f}")

    # 4c. Self-consistent 3-run closure predictions & CONSISTENT f_vert timescale comparison
    #     Baseline f_vert = 1.0 uniformly; Sensitivity f_vert = 2.0 uniformly.
    #     Note: arXiv:2610.37758 measured MAD only at h=0.3 (t ~ 2e4, phi_MAD=50);
    #           h=0.2 (t ~ 7e5, phi_MAD=50) and h=0.1 (t ~ 1e8, phi_MAD=20) are extrapolated estimates!
    sim_runs = [
        (0.3, 0.130,   300.0, 50.0, 2.0e4, "measured MAD (phi=50)"),
        (0.2, 0.020,  7000.0, 50.0, 7.0e5, "extrapolated (phi=50)"),
        (0.1, 0.008, 40000.0, 20.0, 1.0e8, "extrapolated (phi=20)"),
    ]
    R0_d, r_in_d = 20.0, 2.0
    for label, ga, ca_fit in [
        ("gamma_alpha=0.50 [3-run log-fit]", 0.50, c_alpha_3g_050),
        ("gamma_alpha=0.53 [3-run log-fit]", 0.53, c_alpha_3g_053),
    ]:
        print(f"  3-run closure [{label}]:")
        for h_v, a_s, bp_s, phi_tgt, t_ref, status in sim_runs:
            bp_p = (C_dyn_3g * np.sqrt(PM_MAD * ca_fit) * h_v)**(-2.0 / (1.0 - ga))
            a_p = ca_fit * (bp_p**(-ga))
            q_f1 = solve_q(1.5 * PM_MAD * 1.0 * h_v, h_v)
            q_f2 = solve_q(1.5 * PM_MAD * 2.0 * h_v, h_v)
            t_f1_tgt = (phi_tgt / (2.0 * np.pi * np.sqrt(3.0) * 1.0)) * (np.sqrt(bp_p) / (np.sqrt(a_p) * h_v**1.5)) * (R0_d**0.75) * ((R0_d / r_in_d)**(2.0 - q_f1))
            t_f2_tgt = (phi_tgt / (2.0 * np.pi * np.sqrt(3.0) * 2.0)) * (np.sqrt(bp_p) / (np.sqrt(a_p) * h_v**1.5)) * (R0_d**0.75) * ((R0_d / r_in_d)**(2.0 - q_f2))
            t_f1_50 = t_f1_tgt * (50.0 / phi_tgt)
            t_f2_50 = t_f2_tgt * (50.0 / phi_tgt)
            Gw_f1 = (4.0 / 9.0) * 0.1 / (PM_MAD * (1.0**2) * a_p * h_v**3)
            Gw_f2 = (4.0 / 9.0) * 0.1 / (PM_MAD * (2.0**2) * a_p * h_v**3)
            # Check order-of-magnitude (within factor 2.5x) fit across all 3 runs for beta_p
            assert 0.40 < bp_p / bp_s < 2.5
            extra = f" [phi=50: f1={t_f1_50:.2e}, f2={t_f2_50:.2e}]" if phi_tgt != 50.0 else ""
            print(f"    h={h_v:.1f}: alpha={a_p:.4f} (sim={a_s:.3f}), beta_p={bp_p:7.1f} (sim={bp_s:7.1f}, ratio={bp_p/bp_s:.2f}) | "
                  f"t_MAD(f=1)={t_f1_tgt:.2e}, t_MAD(f=2)={t_f2_tgt:.2e} vs {t_ref:.1e} [{status}]{extra} | "
                  f"Gamma_w(f=1/2)={Gw_f1:.1f}/{Gw_f2:.1f}")

    # 4d. Strict positivity of conservative upwind-FV Green's function G_psi(r_in; R_0) > 0
    Rd, Md, D1cd, D2cd, D1upd, Lrdd = build_biot_savart_operators(2.0, 2000.0, N=150)
    invRd = 1.0 / Rd
    for R_eff, h_v in [(0.135, 0.03), (0.45, 0.10), (1.35, 0.30), (2.70, 0.30), (1.80, 0.40)]:
        L_up = R_eff * (invRd[:, None] * D1upd) + h_v * Lrdd
        A_up = np.diag(Rd) - L_up @ Md
        G_row0 = np.linalg.solve(A_up.T, Md[0, :])
        assert np.all(G_row0 > 0.0)
    print("  Strict positivity of conservative upwind-FV Green's function G_psi(r_in; R_0) > 0 verified.")

    # 4e. Localized ring capture test at R0 = 30 r_in
    R_ring, M_ring, D1c_r, D2c_r, _, _ = build_biot_savart_operators(1.0, 1e3, N=160)
    invR_r = 1.0 / R_ring
    R0_r = 30.0
    idx0_r = np.argmin(np.abs(R_ring - R0_r))
    rhs_ring = np.exp(-0.5 * ((np.log(R_ring) - np.log(R0_r)) / 0.15)**2)
    for R_eff, h_v in [(0.45, 0.1), (1.35, 0.3), (2.00, 0.3)]:
        q_ex = solve_q(R_eff, h_v)
        L_r = R_eff * (invR_r[:, None] * D1c_r) + h_v * (invR_r[:, None] * (D2c_r - 2.0 * D1c_r))
        psi_ring = M_ring @ np.linalg.solve(np.diag(R_ring) - L_r @ M_ring, rhs_ring)
        T_num = psi_ring[0] / psi_ring[idx0_r]
        T_pow = (R_ring[0] / R_ring[idx0_r])**(2.0 - q_ex)
        ratio = T_num / T_pow
        assert 0.5 < ratio < 1.0
        print(f"  Ring capture (R_eff={R_eff:4.2f}, h={h_v:3.1f}, q={q_ex:.3f}): "
              f"psi(r_in)/psi(R0)={T_num:.4e}, (r_in/R0)^(2-q)={T_pow:.4e}, ratio={ratio:.3f}")

    # 4f. Distributed coherent dynamo ceiling phi_BH^dyn,max(h) on [2, 2000] r_g
    #     Computed with BOTH strictly positive upwind-FV (exact upper bound, zero inner leakage)
    #     and centered open-boundary operator, uniformly at baseline f_vert=1 and sensitivity f_vert=2.
    #     Note: alpha_nu and c_alpha cancel identically: sqrt(4/(3*alpha*beta_p*h)) = 2*C_dyn*sqrt(Pm*h/3).
    print("  Distributed coherent dynamo ceiling phi_BH^dyn,max(h) on [2, 2000] r_g (3-run C_dyn=0.2895):")
    for fv, sv in [(1.0, 0.0), (1.0, 0.3), (1.0, 0.5), (2.0, 0.0), (2.0, 0.4), (2.0, 0.5)]:
        vals_open, vals_fv = [], []
        for h_v in [0.03, 0.10, 0.20, 0.30, 0.35]:
            bp = (C_dyn_3g * np.sqrt(PM_MAD * c_alpha_3g_050) * h_v)**(-4.0)
            a_d = c_alpha_3g_050 / np.sqrt(bp)
            pref = np.sqrt(4.0 / (3.0 * a_d * bp * h_v))
            assert abs(pref - 2.0 * C_dyn_3g * np.sqrt(PM_MAD * h_v / 3.0)) < 1e-12
            R_eff = 1.5 * PM_MAD * fv * h_v
            Lc = R_eff * (invRd[:, None] * D1cd) + h_v * (invRd[:, None] * (D2cd - 2.0 * D1cd))
            Lu = R_eff * (invRd[:, None] * D1upd) + h_v * Lrdd
            rhs_d = pref * (Rd**(-0.25)) * ((Rd / Rd[0])**(0.5 * sv))
            phi_open = 2.0 * np.pi * (Md @ np.linalg.solve(np.diag(Rd) - Lc @ Md, rhs_d))[0]
            phi_fv = 2.0 * np.pi * (Md @ np.linalg.solve(np.diag(Rd) - Lu @ Md, rhs_d))[0]
            if h_v <= 0.10:
                assert phi_open < 5.0 and phi_fv < 6.0  # Strictly far below phi_MAD = 20 or 50
            vals_open.append(f"h={h_v:.2f}:{phi_open:5.2f}")
            vals_fv.append(f"h={h_v:.2f}:{phi_fv:5.2f}")
        print(f"    (f_vert={fv:.0f}, s={sv:.1f}, h_crit={h_crit_exact(PM_MAD, fv, sv):.4f}) open: " + ", ".join(vals_open))
        print(f"    (f_vert={fv:.0f}, s={sv:.1f}, h_crit={h_crit_exact(PM_MAD, fv, sv):.4f}) FV>0: " + ", ".join(vals_fv))

    # 4g. Complex frequency-domain Biot-Savart BVP for cyclic dynamo waves (f_vert=1 baseline & f_vert=2)
    Rw, Mw, D1cw, D2cw, _, _ = build_biot_savart_operators(2.0, 200.0, N=140)
    invRw = 1.0 / Rw
    R0_w = 20.0
    idx0_w = np.argmin(np.abs(Rw - R0_w))
    rhs_w = np.exp(-0.5 * ((np.log(Rw) - np.log(R0_w)) / 0.15)**2)
    print("  Cyclic dynamo-wave BVP (R0=20 r_g, P_dyn=10 P_orb [omega=0.1 Omega_K]; plus 1.6 P_orb note at h=0.3):")
    for fv in [1.0, 2.0]:
        ratios = {}
        for h_v, a_v, om_r, tag in [
            (0.3, 0.130, 0.100, "h=0.3,a=0.13,10Porb"),
            (0.3, 0.130, 0.625, "h=0.3,a=0.13,1.6Porb"),
            (0.2, 0.020, 0.100, "h=0.2,a=0.02,10Porb"),
            (0.2, 0.030, 0.100, "h=0.2,a=0.03,10Porb"),
            (0.1, 0.008, 0.100, "h=0.1,a=0.008,10Porb"),
        ]:
            R_eff = 1.5 * PM_MAD * fv * h_v
            omega_val = om_r * (R0_w**(-1.5))
            coeff_freq = -1j * omega_val * PM_MAD / (a_v * h_v * Rw * (Rw**(-1.5)))
            L_w = R_eff * (invRw[:, None] * D1cw) + h_v * (invRw[:, None] * (D2cw - 2.0 * D1cw))
            psi_dc = Mw @ np.linalg.solve(np.diag(Rw) - L_w @ Mw, rhs_w)
            psi_ac = Mw @ np.linalg.solve(np.diag(Rw) + (np.diag(coeff_freq) - L_w) @ Mw, rhs_w)
            T_dc = abs(psi_dc[0] / psi_dc[idx0_w])
            T_ac = abs(psi_ac[0] / psi_ac[idx0_w])
            ratios[tag] = T_ac / T_dc
            print(f"    f_vert={fv:.0f} [{tag:20s}]: DC={T_dc:.3e}, AC={T_ac:.3e}, AC/DC={T_ac/T_dc:.3e}")
        assert ratios["h=0.3,a=0.13,10Porb"] > 0.7
        assert ratios["h=0.2,a=0.02,10Porb"] < 0.01 and ratios["h=0.1,a=0.008,10Porb"] < 0.01
        assert ratios["h=0.3,a=0.13,10Porb"] / ratios["h=0.1,a=0.008,10Porb"] > 100.0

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
    assert 1.10e7 < M_crit_salp < 1.15e7
    assert 5.05e8 < M_crit_hubb < 5.20e8
    print("  Ideal zero-diffusion Eddington mass cutoffs (r_bat=6 r_g):")
    print(f"    Salpeter time (45 Myr): M_crit = {M_crit_salp:.3e} M_sun")
    print(f"    Hubble time (13.8 Gyr): M_crit = {M_crit_hubb:.3e} M_sun")

    # Direct comparison against Vyas & Pe'er (2026, arXiv:2602.01097): 10 Msun, l_Edd=1, r_bat=3 rg, t=1 s
    M10 = 10.0 * M_SUN
    rg10 = G_CGS * M10 / C_CGS**2
    L_edd10 = 4.0 * np.pi * G_CGS * M10 * M_P * C_CGS / SIGMA_T
    Phi_1s_vp = Phi_dot_0 * (3.0**(-1.5)) * 1.0
    Bp_1s_vp = Phi_1s_vp / (np.pi * (3.0 * rg10)**2)
    Phi_MAD_vp01 = PHI_MAD * np.sqrt((0.1 * L_edd10 / (ETA_RAD * C_CGS**2)) * rg10**2 * C_CGS)
    assert 1e3 < Bp_1s_vp < 3e3 and Phi_1s_vp / Phi_MAD_vp01 < 1e-5
    print(f"  Vyas & Pe'er (2026) check (10 Msun, l_Edd=1, r=3 r_g, t=1 s): "
          f"<B_p>={Bp_1s_vp:.2e} G, Phi(1s)/Phi_MAD(mdot=0.1)={Phi_1s_vp/Phi_MAD_vp01:.2e}")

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
    for name, h_v, a_v, M_msun, mdot, l_edd in pr_cases:
        M_g = M_msun * M_SUN
        rg = G_CGS * M_g / C_CGS**2
        tg = rg / C_CGS
        L_edd = 4.0 * np.pi * G_CGS * M_g * M_P * C_CGS / SIGMA_T
        Mdot = mdot * (L_edd / (ETA_RAD * C_CGS**2))
        Phi_MAD = PHI_MAD * np.sqrt(Mdot * rg**2 * C_CGS)
        t_min_s = Phi_MAD / (Phi_dot_0 * l_edd * r_bat**(-1.5))
        t_min_cf = tg * (PHI_MAD / np.pi) * np.sqrt(3.0 / (8.0 * ETA_RAD)) * np.sqrt(M_E / M_P) * np.sqrt(rg / R_E) * (np.sqrt(mdot) / l_edd) * r_bat**1.5
        assert abs(t_min_s / t_min_cf - 1.0) < 1e-12

        res_fv = {}
        for fv in [1.0, 2.0]:
            R_eff = 1.5 * PM_MAD * fv * h_v
            L_pr = R_eff * (invR_pr[:, None] * D1c_pr) + h_v * (invR_pr[:, None] * (D2c_pr - 2.0 * D1c_pr))
            psi_in = (M_pr @ np.linalg.solve(np.diag(R_pr) - L_pr @ M_pr, 1.0 / R_pr))[0]
            Phi_eq_PR = psi_in * (PM_MAD * l_edd / (a_v * h_v)) * Phi_dot_0 * tg
            res_fv[fv] = (psi_in, Phi_eq_PR / Phi_MAD)
            assert res_fv[fv][1] < 1e-6
        print(f"  {name:26s}: psi(2rg)[f1/f2]={res_fv[1.0][0]:.3f}/{res_fv[2.0][0]:.3f}, "
              f"phi_eq/phi_MAD[f1/f2]={res_fv[1.0][1]:.2e}/{res_fv[2.0][1]:.2e}, t_min_ideal={t_min_s/YR_SEC:.2e} yr")

    # -----------------------------------------------------------------------
    # BLOCK 6: Unified Self-Consistent Astrophysical Benchmarks
    #          Baseline f_vert = 1.0 uniformly; Sensitivity f_vert = 2.0 uniformly
    # -----------------------------------------------------------------------
    print("\n[BLOCK 6] UNIFIED ASTROPHYSICAL BENCHMARKS (BASELINE f_vert=1.0; SENSITIVITY f_vert=2.0)")

    # 6a. M87* and Sgr A* full-range BVP (external advection + dynamo ceiling + timescale)
    for name, rout_rg, h_v, s_v, M_msun, Mdot_yr, B_obs, ell_rat in [
        ("M87*",   5.5e5, 0.40, 0.5, 6.5e9, 5.0e-4, 1.0e-4, 0.3),
        ("Sgr A*", 3.7e5, 0.40, 0.5, 4.0e6, 3.0e-9, 2.0e-3, 0.3),
    ]:
        r_in_rg = 2.0
        Rb, Mb, D1cb, D2cb, D1upb, Lrdb = build_biot_savart_operators(r_in_rg, rout_rg, N=200)
        invRb = 1.0 / Rb
        M_g = M_msun * M_SUN
        rg = G_CGS * M_g / C_CGS**2
        tg = rg / C_CGS
        Mdot_BH = Mdot_yr * M_SUN / YR_SEC
        Phi_MAD = PHI_MAD * np.sqrt(Mdot_BH * rg**2 * C_CGS)
        f_coh = ell_rat**1.5
        bp_d = (C_dyn_3g * np.sqrt(PM_MAD * c_alpha_3g_050) * h_v)**(-4.0)
        a_d = c_alpha_3g_050 / np.sqrt(bp_d)
        pref_d = np.sqrt(4.0 / (3.0 * a_d * bp_d * h_v))
        rhs_d = pref_d * (Rb**(-0.25)) * ((Rb / Rb[0])**(0.5 * s_v))
        print(f"  {name} (Phi_MAD={Phi_MAD:.2e} G cm^2, B_obs={B_obs:.1e} G, ell_Phi={ell_rat}*r_B, r_B={rout_rg:.1e} r_g):")
        for fv in [1.0, 2.0]:
            R_eff = 1.5 * PM_MAD * fv * h_v
            q_ex = solve_q(R_eff, h_v)
            Delta = q_ex - (1.25 - 0.5 * s_v)
            Lb_c = R_eff * (invRb[:, None] * D1cb) + h_v * (invRb[:, None] * (D2cb - 2.0 * D1cb))
            Lb_u = R_eff * (invRb[:, None] * D1upb) + h_v * Lrdb
            psi_ext = 0.5 * Rb**2 + Mb @ np.linalg.solve(np.diag(Rb) - Lb_c @ Mb, R_eff * Rb)
            f_cap = 2.0 * psi_ext[0] / (rout_rg**2)
            C_bvp = f_cap / ((r_in_rg / rout_rg)**(2.0 - q_ex))
            B_crit_u = Phi_MAD / (np.pi * (rout_rg * rg)**2 * f_cap)
            B_crit_t = B_crit_u / f_coh
            phi_dyn_open = 2.0 * np.pi * (Mb @ np.linalg.solve(np.diag(Rb) - Lb_c @ Mb, rhs_d))[0]
            phi_dyn_fv = 2.0 * np.pi * (Mb @ np.linalg.solve(np.diag(Rb) - Lb_u @ Mb, rhs_d))[0]
            t_dyn_yr = ((PHI_MAD / (2.0 * np.pi * np.sqrt(3.0) * fv)) * (np.sqrt(bp_d) / (np.sqrt(a_d) * h_v**1.5)) * (20.0**0.75) * ((20.0 / r_in_rg)**(2.0 - q_ex - 0.5 * s_v))) * tg / YR_SEC
            Gamma_w = (4.0 / 9.0) * 0.1 / (PM_MAD * (fv**2) * a_d * h_v**3)
            # Strict assertions matching verdicts!
            assert Delta > 0.15 and phi_dyn_open > PHI_MAD and phi_dyn_fv > PHI_MAD
            if name == "M87*" and fv == 1.0:
                assert B_crit_u < B_obs < B_crit_t  # 38.8 uG < 100 uG < 236 uG!
                ell_crit_m87 = (B_crit_u / B_obs)**(2.0 / 3.0)
                assert 0.50 < ell_crit_m87 < 0.56
            if name == "M87*" and fv == 2.0:
                assert B_crit_t < B_obs
            if name == "Sgr A*":
                assert B_crit_t < B_obs
            tag = "BASELINE" if fv == 1.0 else "SENSITIV"
            print(f"    [{tag} f_vert={fv:.1f}]: q={q_ex:.3f}, Delta={Delta:+.3f}, C_BVP={C_bvp:.3f} | "
                  f"B_crit(unif)={B_crit_u:.2e} G, B_crit(tang)={B_crit_t:.2e} G | "
                  f"phi_dyn(open/FV)={phi_dyn_open:.1f}/{phi_dyn_fv:.1f}, t_dyn={t_dyn_yr:.2e} yr, Gamma_w={Gamma_w:.2f}")
        if name == "M87*":
            def B_t_m87(fv_try):
                Re = 1.5 * PM_MAD * fv_try * h_v
                Lb = Re * (invRb[:, None] * D1cb) + h_v * (invRb[:, None] * (D2cb - 2.0 * D1cb))
                pe = 0.5 * Rb**2 + Mb @ np.linalg.solve(np.diag(Rb) - Lb @ Mb, Re * Rb)
                fc = 2.0 * pe[0] / (rout_rg**2)
                return (Phi_MAD / (np.pi * (rout_rg * rg)**2 * fc)) / f_coh
            fv_req = brentq(lambda fv_try: B_t_m87(fv_try) - B_obs, 1.0, 1.5)
            assert 1.08 < fv_req < 1.11
            print(f"    M87* external advection threshold at B_obs=100 uG: needs f_vert >= {fv_req:.3f} (at ell=0.3 r_B) or ell_Phi >= 0.532 r_B (at f_vert=1.0).")

    # 6b. GX 339-4 Hard, GX 339-4 Soft, Luminous Thin-Disk Quasar (consistent f_vert=1.0 & 2.0)
    other_cases = [
        ("GX 339-4 Hard (inner)", 8.0,   0.02, 0.35, 0.3, 50.0,  0.10),
        ("GX 339-4 Soft (thin)",  8.0,   0.20, 0.03, 0.0, 1e5,   0.03),
        ("Luminous Quasar",       1e8,   0.30, 0.03, 0.0, 1e4,   0.03),
    ]
    for name, M_msun, mdot, h_v, s_v, rout_rg, a_std in other_cases:
        r_in_rg = 2.0
        Rb, Mb, D1cb, D2cb, D1upb, Lrdb = build_biot_savart_operators(r_in_rg, rout_rg, N=180)
        invRb = 1.0 / Rb
        M_g = M_msun * M_SUN
        rg = G_CGS * M_g / C_CGS**2
        tg = rg / C_CGS
        L_edd = 4.0 * np.pi * G_CGS * M_g * M_P * C_CGS / SIGMA_T
        Mdot_BH = mdot * (L_edd / (ETA_RAD * C_CGS**2))
        Phi_MAD = PHI_MAD * np.sqrt(Mdot_BH * rg**2 * C_CGS)
        Mdot_out = Mdot_BH * (rout_rg / r_in_rg)**s_v
        eps_v = min(1.5 * a_std * h_v**2, 0.3)
        P_out = Mdot_out * h_v * (C_CGS * rout_rg**(-0.5)) / (4.0 * np.pi * eps_v * (rout_rg * rg)**2)
        bp_d = (C_dyn_3g * np.sqrt(PM_MAD * c_alpha_3g_050) * h_v)**(-4.0)
        a_d = c_alpha_3g_050 / np.sqrt(bp_d)
        pref_d = np.sqrt(4.0 / (3.0 * a_d * bp_d * h_v))
        rhs_d = pref_d * (Rb**(-0.25)) * ((Rb / Rb[0])**(0.5 * s_v))
        f_vert_crit = (K_hankel(1.25 - 0.5 * s_v) + (1.25 - 0.5 * s_v) * h_v) / (1.5 * PM_MAD * h_v)
        print(f"  {name} (Phi_MAD={Phi_MAD:.2e} G cm^2, h={h_v}, s={s_v}, r_out={rout_rg:.1e} r_g, f_vert_crit={f_vert_crit:.2f}):")
        for fv in [1.0, 2.0]:
            R_eff = 1.5 * PM_MAD * fv * h_v
            q_ex = solve_q(R_eff, h_v)
            Delta = q_ex - (1.25 - 0.5 * s_v)
            Lb_c = R_eff * (invRb[:, None] * D1cb) + h_v * (invRb[:, None] * (D2cb - 2.0 * D1cb))
            Lb_u = R_eff * (invRb[:, None] * D1upb) + h_v * Lrdb
            psi_ext = 0.5 * Rb**2 + Mb @ np.linalg.solve(np.diag(Rb) - Lb_c @ Mb, R_eff * Rb)
            f_cap = 2.0 * psi_ext[0] / (rout_rg**2)
            B_crit_u = Phi_MAD / (np.pi * (rout_rg * rg)**2 * f_cap)
            beta_crit_u = 8.0 * np.pi * P_out / (B_crit_u**2)
            phi_dyn_open = 2.0 * np.pi * (Mb @ np.linalg.solve(np.diag(Rb) - Lb_c @ Mb, rhs_d))[0]
            phi_dyn_fv = 2.0 * np.pi * (Mb @ np.linalg.solve(np.diag(Rb) - Lb_u @ Mb, rhs_d))[0]
            R0_loc = min(20.0, 0.5 * rout_rg)
            t_dyn_s = ((PHI_MAD / (2.0 * np.pi * np.sqrt(3.0) * fv)) * (np.sqrt(bp_d) / (np.sqrt(a_d) * h_v**1.5)) * (R0_loc**0.75) * ((R0_loc / r_in_rg)**(2.0 - q_ex - 0.5 * s_v))) * tg
            Gamma_w = (4.0 / 9.0) * 0.1 / (PM_MAD * (fv**2) * a_d * h_v**3)
            if "Hard" in name:
                # Explicitly assert that on [2, 50] r_g the dynamo ceiling is FAR below 50!
                assert Delta > 0.0 and phi_dyn_open < 10.0 and phi_dyn_fv < 15.0
                if fv == 1.0:
                    assert 3.5 < phi_dyn_open < 4.5 and beta_crit_u < 1.0
            else:
                assert Delta < -0.95 and beta_crit_u < 1e-5 and phi_dyn_open < 1.0 and phi_dyn_fv < 1.0 and Gamma_w > 1e5
            tag = "BASELINE" if fv == 1.0 else "SENSITIV"
            print(f"    [{tag} f_vert={fv:.1f}]: q={q_ex:.3f}, Delta={Delta:+.3f}, B_crit(u)={B_crit_u:.2e} G (beta_crit={beta_crit_u:.2e}) | "
                  f"phi_dyn(open/FV)={phi_dyn_open:.2f}/{phi_dyn_fv:.2f}, t_dyn={t_dyn_s:.2e} s, Gamma_w={Gamma_w:.2e}")

    # 6c. Minimum radial extent r_tr^min for GX 339-4 Hard (h=0.35, s=0.3) dynamo ceiling to reach phi_MAD=50
    h_gx, s_gx = 0.35, 0.3
    bp_gx = (C_dyn_3g * np.sqrt(PM_MAD * c_alpha_3g_050) * h_gx)**(-4.0)
    a_gx = c_alpha_3g_050 / np.sqrt(bp_gx)
    pref_gx = np.sqrt(4.0 / (3.0 * a_gx * bp_gx * h_gx))
    def gx_ceiling(rout_try, fv, use_fv_op=False):
        Rx, Mx, D1cx, D2cx, D1ux, Lrdx = build_biot_savart_operators(2.0, rout_try, N=180)
        invRx = 1.0 / Rx
        Re = 1.5 * PM_MAD * fv * h_gx
        rhsx = pref_gx * (Rx**(-0.25)) * ((Rx / Rx[0])**(0.5 * s_gx))
        if use_fv_op:
            Lx = Re * (invRx[:, None] * D1ux) + h_gx * Lrdx
        else:
            Lx = Re * (invRx[:, None] * D1cx) + h_gx * (invRx[:, None] * (D2cx - 2.0 * D1cx))
        return 2.0 * np.pi * (Mx @ np.linalg.solve(np.diag(Rx) - Lx @ Mx, rhsx))[0]
    phi_gx_f1_5e5_open = gx_ceiling(5e5, 1.0, False)
    phi_gx_f1_5e5_fv = gx_ceiling(5e5, 1.0, True)
    rtr_f2_open = brentq(lambda r: gx_ceiling(r, 2.0, False) - PHI_MAD, 50.0, 1e4, rtol=1e-3)
    rtr_f2_fv = brentq(lambda r: gx_ceiling(r, 2.0, True) - PHI_MAD, 50.0, 5e3, rtol=1e-3)
    assert phi_gx_f1_5e5_open < PHI_MAD and phi_gx_f1_5e5_fv < PHI_MAD
    assert 1500.0 < rtr_f2_open < 2200.0 and 450.0 < rtr_f2_fv < 750.0
    print(f"  GX 339-4 Hard radial-extent requirement for phi_dyn=50 (h=0.35, s=0.3):")
    print(f"    f_vert=1.0: even r_tr=5e5 r_g gives only phi_dyn(open/FV)={phi_gx_f1_5e5_open:.1f}/{phi_gx_f1_5e5_fv:.1f} < 50.")
    print(f"    f_vert=2.0: requires r_tr >= {rtr_f2_open:.0f} r_g (open) or {rtr_f2_fv:.0f} r_g (upwind-FV).")

    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
