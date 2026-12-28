#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-000813 (PC-813):
"Physical origin of candidate earthquake lights"

Requirements verified:
  - Python 3 standard library, numpy, scipy only (no network, no external file I/O).
  - Reproduces every analytical bound, numerical integral, PDE check, published-model
    audit, and empirical catalog statistic reported in SOLUTION.md.
  - Asserts all quantitative claims and exits with status 0 on complete verification.

Pillars verified:
  1. Universal Overburden Joule-Dissipation Theorem (Dirichlet-Parseval bounds on
     both surface E-field and topographic-immune Delta V(R)) + Exact Bortnik et al.
     (2010) Eqs. (A14)-(A19) Sommerfeld half-space Maxwell & |E|/|B| verification.
  2. Positive-hole (p-hole) thermodynamic/streamer impossibility bounds, exact 1D
     Poisson-Boltzmann interface theorem, 1D coupled PNP-Poisson PDE check of the
     Scoville, Heraud & Freund (2015) drift sign reversal & wet crustal shunting,
     piriform volume & Biot-Savart charge-conservation audit, and Scoville, Sornette
     & Freund (2015) L^3 energy/inductance/conductance audit.
  3. 3D Helmholtz-decomposition conductive piezoelectricity: exact sigma_c^|| = alpha*eta_c
     relation auditing Pech-Perez et al. (2026) Eq. (26) + strict dispersive field
     reduction theorem auditing Yamanaka, Matsumoto & Asahara (2016) Table 1.
  4. Electrokinetic streaming potential ceiling (Li et al. 2016), quantitative solution
     to Enomoto (2024, Sec. 5) open Rn-222 radioluminescence budget (using Olaru et al.
     2023), and fractoluminescence geometry + CIE 650 nm photometric audit of Kadono
     et al. (2022, Sec. 4.5.3).
  5. Complete 65-event empirical audit of Theriault et al. (2014) Electronic Supplement
     (embedded verified metadata table; SHA-256 provenance recorded) and multi-sensor
     attribution criteria.
"""

import time
import warnings
import numpy as np
from scipy import integrate, linalg, special

warnings.simplefilter("error", integrate.IntegrationWarning)

# =============================================================================
# FUNDAMENTAL CONSTANTS (SI, CODATA 2018/2022 exact definitions)
# =============================================================================
EPS0  = 8.8541878128e-12      # F/m
MU0   = 4.0 * np.pi * 1e-7    # H/m
C0    = 299792458.0           # m/s
E_CHG = 1.602176634e-19       # C
KB    = 1.380649e-23          # J/K
H_PL  = 6.62607015e-34        # J*s
N_AVO = 6.02214076e23         # mol^-1

# =============================================================================
# PUBLISHED AIR-DISCHARGE THRESHOLDS
# Nijdam, Teunissen & Ebert (2020), PSST 29, 103001 (arXiv:2005.14588)
# Francisco, Teunissen, Bagheri & Ebert (2021), PSST (arXiv:2107.06781v2)
# =============================================================================
E_K         = 3.0e6           # V/m, classical STP dry-air breakdown field
E_ST_POS    = 4.675e5         # V/m, positive streamer stability field (4.675 kV/cm)
E_ST_NEG    = 1.1e6           # V/m, negative streamer stability field (10-12 kV/cm)
D_MIN_STR   = 2.0e-4          # m, minimal positive streamer diameter at 1 bar (0.20 mm)
U_INCEP_POS = 5.0e3           # V, experimental positive streamer inception voltage


# =============================================================================
# PILLAR 1: UNIVERSAL OVERBURDEN JOULE-DISSIPATION THEOREM & SOMMERFELD BOUNDS
# =============================================================================
def verify_pillar_1():
    print("=" * 78)
    print("PILLAR 1: OVERBURDEN JOULE-DISSIPATION THEOREM & BORTNIK (2010) SOMMERFELD")
    print("=" * 78)

    # --- 1A. Analytical constant C_E = 16*pi / (7*zeta(3)) ---
    # For source-free conducting overburden 0 < z < h (sigma(z) >= sigma_min) beneath
    # charge-free insulating air (z < 0, J_z(0+) = 0, V continuous at z=0):
    #   V_hat(k, z) = V0_hat(k) * cosh(k z)  in 0 < z < h
    #   P_ob >= sigma_min * (1/(2*pi)^2) * int d^2k |V0_hat(k)|^2 * (k/2) * sinh(2 k h)
    #   |E_z^air(0, 0-)| = (1/(2*pi)^2) |int d^2k k V0_hat(k)|
    # By Cauchy-Schwarz:
    #   |E_z^air(0,0-)|^2 <= (P_ob / sigma_min) * (1/(2*pi)^2) * int_0^inf 2*pi*k * (2*k / sinh(2*k*h)) dk
    # Let u = 2 k h => dk = du/(2h), k^2 dk = u^2 du / (8 h^3):
    #   I_E = (1/(2*pi)) * (2 / (8 h^3)) * int_0^inf (u^2 / sinh(u)) du = (1/(8*pi*h^3)) * (7/2)*zeta(3)
    #Wait: int_0^inf u^2 / sinh(u) du = 2 * sum_{n=0}^inf 2/(2n+1)^3 = 4 * (7/8)*zeta(3) = (7/2)*zeta(3).
    # Wait: check prefactor carefully!
    #   (1/(2*pi)^2) * int_0^inf (2*pi*k) * [ k^2 / ((k/2) sinh(2kh)) ] dk
    #   = (1/(2*pi)) * int_0^inf 2 k^2 / sinh(2kh) dk
    #   = (1/(2*pi)) * 2 / (8 h^3) * int_0^inf u^2 / sinh(u) du
    #   = (1/(8*pi*h^3)) * (7/2)*zeta(3) = 7*zeta(3) / (16*pi*h^3).
    # Therefore: P_ob >= [16*pi / (7*zeta(3))] * sigma_min * h^3 * |E_z^air(0,0-)|^2.
    zeta3 = special.zeta(3.0)
    C_E_exact = 16.0 * np.pi / (7.0 * zeta3)
    C_E_horiz = 2.0 * C_E_exact  # factor 2 from <cos^2(theta)> = 1/2 in E_x = -i k_x V0

    # Numerical check of int_0^inf u^2 / sinh(u) du using overflow-safe form 2*u^2*e^{-u}/(1-e^{-2u})
    I_u2_sinh, err_u2 = integrate.quad(
        lambda u: 2.0 * u * u * np.exp(-u) / (1.0 - np.exp(-2.0 * u)),
        0.0, np.inf, epsabs=1e-14, epsrel=1e-13
    )
    assert abs(I_u2_sinh - 3.5 * zeta3) < 1e-13, f"Integral mismatch: {I_u2_sinh} vs {3.5*zeta3}"

    # Verify tightness on the Cauchy-Schwarz extremal V0_hat(k) = 1 / sinh(2 k h)
    # Using radial Fourier transform with h = 1, sigma = 1:
    #   E_z(0) = (1/(2*pi)) int_0^inf k^2 / sinh(2k) dk
    #   P_ob   = (1/(2*pi)) int_0^inf k * (k/2) * sinh(2k) * [1/sinh(2k)]^2 dk = (1/2) E_z(0)
    #   => P_ob / E_z(0)^2 = 1 / (2 * E_z(0)) = 16*pi / (7*zeta(3))
    Ez_ext, _ = integrate.quad(
        lambda k: (1.0 / (2.0 * np.pi)) * (2.0 * k * k * np.exp(-2.0 * k) / (1.0 - np.exp(-4.0 * k))),
        0.0, np.inf, epsabs=1e-14, epsrel=1e-13
    )
    P_ext, _ = integrate.quad(
        lambda k: (1.0 / (2.0 * np.pi)) * 0.5 * (2.0 * k * k * np.exp(-2.0 * k) / (1.0 - np.exp(-4.0 * k))),
        0.0, np.inf, epsabs=1e-14, epsrel=1e-13
    )
    ratio_ext = P_ext / (Ez_ext**2)
    rel_err_ext = abs(ratio_ext - C_E_exact) / C_E_exact
    assert rel_err_ext < 1e-13, f"Extremal mismatch: {rel_err_ext}"

    # Verify inequality P_ob / (C_E * sigma * h^3 * |E_z|^2) >= 1 on exact buried DC point sources
    # (1) Buried monopole at depth d > h in uniform half-space sigma:
    #     V0(r) = (I / (2*pi*sigma)) / sqrt(r^2 + d^2)  =>  V0_hat(k) = (I / sigma) * exp(-k d) / k
    #     Wait: check 2D FT of 1/sqrt(r^2+d^2): int_0^inf r dr J0(k r) / sqrt(r^2+d^2) = exp(-k d)/k, times 2*pi => (2*pi)*exp(-kd)/k!
    #     So V0_hat(k) = (I / (2*pi*sigma)) * (2*pi * exp(-k d) / k) = (I / sigma) * exp(-k d) / k.
    #     Check E_z^air(0, 0-): in air z<0, V(r,z) = (I/(2*pi*sigma)) / sqrt(r^2 + (d-z)^2) => E_z = -dV/dz|_{0-} = -(I/(2*pi*sigma)) / d^2.
    #     Wait: let's check FT formula: (1/(2*pi)) int_0^inf k^2 * (I/sigma)*(exp(-kd)/k) dk = (I/(2*pi*sigma)) / d^2. EXACT!
    # (2) Buried vertical electric dipole (VED) p = I*dl at depth d > h:
    #     V0(r) = (p / (2*pi*sigma)) * d / (r^2 + d^2)^(3/2) => V0_hat(k) = (p / sigma) * exp(-k d)
    #     E_z^air(0, 0-) = (1/(2*pi)) int_0^inf k^2 * (p/sigma)*exp(-kd) dk = p / (pi*sigma*d^3).
    ved_ratios = {}
    for frac in [0.25, 0.50, 0.75, 0.90]:
        d_val = 1.0
        h_val = frac * d_val
        # For VED with p/sigma = 1: V0_hat(k) = exp(-k d)
        # P_ob = (1/(2*pi)) int_0^inf k * (k/2) * sinh(2 k h) * exp(-2 k d) dk
        #      = (1/(8*pi)) int_0^inf k^2 * [exp(-2k(d-h)) - exp(-2k(d+h))] dk
        #      = (1/(8*pi)) * 2 * [ 1/(2(d-h))^3 - 1/(2(d+h))^3 ]
        #      = (1/(32*pi)) * [ (d-h)^(-3) - (d+h)^(-3) ]
        P_ved_ana = (1.0 / (32.0 * np.pi)) * ((d_val - h_val)**(-3) - (d_val + h_val)**(-3))
        P_ved_num, _ = integrate.quad(
            lambda k: (1.0 / (4.0 * np.pi)) * k * k * 0.5 * (np.exp(-2.0 * k * (d_val - h_val)) - np.exp(-2.0 * k * (d_val + h_val))),
            0.0, np.inf, epsabs=1e-14, epsrel=1e-13
        )
        assert abs(P_ved_num - P_ved_ana) / P_ved_ana < 1e-12
        Ez_ved = 1.0 / (np.pi * d_val**3)
        bound_ved = C_E_exact * (h_val**3) * (Ez_ved**2)
        ratio = P_ved_ana / bound_ved
        ved_ratios[frac] = ratio
        assert ratio >= 1.0, f"Theorem 1 violated at h/d={frac}: ratio={ratio}"

    print(f"Theorem 1A (surface E_z bound): C_E = 16*pi/(7*zeta(3)) = {C_E_exact:.6f}")
    print(f"  Horizontal field constant:    C_H = 32*pi/(7*zeta(3)) = {C_E_horiz:.6f}")
    print(f"  Extremal tightness rel error: {rel_err_ext:.2e}")
    print(f"  Buried VED P_ob / P_bound:    " +
          ", ".join(f"h/d={f:.2f}: {r:.4f}x" for f, r in ved_ratios.items()))
    assert ved_ratios[0.50] < 1.02, "Expected buried VED at h/d=0.50 within 2% of sharp bound"

    # Physical power lower bounds to achieve E_st+ = 4.675e5 V/m at ground surface
    print(f"\nMinimum overburden Joule power P_ob to reach E_st+ = {E_ST_POS:.3e} V/m:")
    p_cases = [
        ("10 m topsoil (sigma=1e-2 S/m)",          10.0,   1.0e-2),
        ("100 m sedimentary cap (sigma=1e-2 S/m)", 100.0,  1.0e-2),
        ("1 km shallow fault (sigma=1e-3 S/m)",    1.0e3,  1.0e-3),
        ("5 km hypocenter (sigma=2.5e-3 S/m)",     5.0e3,  2.5e-3),
        ("10 km hypocenter (sigma=1e-4 S/m)",      1.0e4,  1.0e-4),
    ]
    P_solar = 1.73e17  # W, Earth's total intercepted solar power
    P_results = {}
    for label, h, sig in p_cases:
        P_min = C_E_exact * sig * (h**3) * (E_ST_POS**2)
        P_results[label] = P_min
        print(f"  {label:42s}: P >= {P_min:.3e} W  ({P_min/P_solar:.2e} x Earth solar)")
    assert P_results["10 m topsoil (sigma=1e-2 S/m)"] > 1.3e13
    assert P_results["100 m sedimentary cap (sigma=1e-2 S/m)"] > 1.3e16
    assert P_results["1 km shallow fault (sigma=1e-3 S/m)"] > 1.3e18
    assert P_results["5 km hypocenter (sigma=2.5e-3 S/m)"] > 4.0e20

    # --- 1B. Topographic-immune Voltage-Difference Bound Delta V(R) ---
    # Delta V(R) = V0(0) - V0(R) = (1/(2*pi)^2) int d^2k (1 - e^{i k.R}) V0_hat(k)
    # By Cauchy-Schwarz:
    #   |Delta V(R)|^2 <= (P_ob / sigma_min) * (1/(2*pi)^2) int d^2k |1 - e^{i k.R}|^2 / ((k/2) sinh(2 k h))
    # Angular integral: int_0^{2*pi} |1 - e^{i k R cos(theta)}|^2 dtheta = 4*pi*(1 - J0(k R)).
    # Substituting u = 2 k h (k R = (R/(2h)) u):
    #   (1/(4*pi^2)) * 4*pi * int_0^inf (1 - J0(k R)) / ((1/2) sinh(2 k h)) dk
    #   = (1/(pi*h)) * int_0^inf (1 - J0((R/(2h)) u)) / sinh(u) du = g(R/h) / (pi * h).
    # Therefore: P_ob >= (pi * sigma_min * h / g(R/h)) * [Delta V(R)]^2.
    def g_func(x):
        # Integrate 2 * (1 - J0(x*u/2)) * exp(-u) / (1 - exp(-2u)) over (0, inf)
        # Split at u = 1 to avoid any cancellation near u=0
        val1, _ = integrate.quad(
            lambda u: (1.0 - special.j0(0.5 * x * u)) / np.sinh(u),
            0.0, 1.0, epsabs=1e-13, epsrel=1e-12
        )
        val2, _ = integrate.quad(
            lambda u: 2.0 * (1.0 - special.j0(0.5 * x * u)) * np.exp(-u) / (1.0 - np.exp(-2.0 * u)),
            1.0, 60.0, epsabs=1e-13, epsrel=1e-12, limit=200
        )
        return val1 + val2

    g10 = g_func(10.0)
    CV10 = np.pi / g10
    # Verify Delta V bound on exact buried VED at d = 2 h, R = 10 h
    d_v, h_v, R_v = 2.0, 1.0, 10.0
    P_ved_2 = (1.0 / (32.0 * np.pi)) * ((d_v - h_v)**(-3) - (d_v + h_v)**(-3))
    dV_ved_2 = (1.0 / (2.0 * np.pi)) * (d_v / (d_v**3) - d_v / (R_v**2 + d_v**2)**1.5)
    bound_dV = CV10 * h_v * (dV_ved_2**2)
    assert P_ved_2 > bound_dV, "Voltage overburden bound violated on VED!"

    P_1MV_100m = CV10 * 1.0e-2 * 100.0 * (1.0e6)**2
    P_100MV_100m = CV10 * 1.0e-2 * 100.0 * (1.0e8)**2
    E_seis_M64 = 10.0**(1.5 * 6.4 + 4.8)  # Gutenberg-Richter seismic energy for Matsushiro M6.4 equiv
    print(f"\nTheorem 1B (topographic-immune voltage-difference bound at R = 10 h):")
    print(f"  g(10) = {g10:.5f}, C_V(10) = pi/g(10) = {CV10:.5f}")
    print(f"  Buried VED check (d=2h, R=10h): P_ob / P_bound = {P_ved_2/bound_dV:.3f}x (>= 1)")
    print(f"  Delta V = 1 MV (2.1 m streamer, h=100 m, sig=1e-2):   P >= {P_1MV_100m:.3e} W")
    print(f"  Delta V = 100 MV (214 m discharge, h=100 m, sig=1e-2): P >= {P_100MV_100m:.3e} W")
    print(f"  Matsushiro total swarm seismic energy (M 6.4 equiv):   E_s = {E_seis_M64:.3e} J (exhausted in {E_seis_M64/P_100MV_100m:.4f} s)")
    assert abs(g10 - 2.18665) < 1e-4
    assert abs(CV10 - 1.43671) < 1e-4
    assert P_1MV_100m > 1.4e12
    assert P_100MV_100m > 1.4e16

    # --- 1C. Exact Bortnik et al. (2010) Eqs. (A14)-(A19) Sommerfeld Verification ---
    # Verify algebraically that Bortnik Eqs. (A14)-(A19) satisfy ALL Maxwell equations in air (z<=0)
    # and boundary continuity at z=0 with Eqs. (A2)-(A7) in Earth (0<=z<=d)!
    f_B = 1.0
    w_B = 2.0 * np.pi * f_B
    mu1, mu2 = MU0, MU0
    eps1_r = 5.0  # Bortnik et al. (2010) p. 1618: eps1 = 5*eps0, mu1 = mu0
    eps2 = EPS0

    def spectral_air(xi, eta, sig1, f_hz=1.0):
        """Spectral integrands of Bortnik et al. (2010) Eqs. (A14)-(A19) at z=0- (factor exp(i*g1*d)/(4*pi^2) omitted)."""
        w_loc = 2.0 * np.pi * f_hz
        e1t = eps1_r * EPS0 + 1j * sig1 / w_loc
        e2t = eps2
        k1sq = w_loc**2 * mu1 * e1t
        k2sq = w_loc**2 * mu2 * e2t
        lam2 = xi**2 + eta**2
        g1 = np.sqrt(k1sq - lam2 + 0j)
        if g1.imag < 0:
            g1 = -g1
        g2 = np.sqrt(k2sq - lam2 + 0j)
        if g2.imag < 0:
            g2 = -g2
        M = mu1 * g2 + mu2 * g1
        N = e1t * g2 + e2t * g1
        # Eqs. (A14)-(A19)
        E2x = -(mu1 * g1 * (k2sq - xi**2) + mu2 * g2 * (k1sq - xi**2)) / (w_loc * M * N)
        E2y = (xi * eta) * (mu1 * g1 + mu2 * g2) / (w_loc * M * N)
        E2z = -xi * g1 / (w_loc * N)
        B2x = -mu2 * xi * eta * (mu1 * e1t - mu2 * e2t) / (M * N)
        B2y = mu2 * (mu1 * g2 / M + (xi**2) * (mu1 * e1t - mu2 * e2t) / (M * N))
        B2z = mu2 * eta * mu1 / M
        return np.array([E2x, E2y, E2z]), np.array([B2x, B2y, B2z]), g1, g2, e1t, e2t, M, N, w_loc

    # Test Maxwell equations in spectral space at f=1 Hz and at well-conditioned f=1e5 Hz (where k2 ~ lam, |e1t| ~ |e2t|)
    # curl E = i*w*B  <=>  k_vec x E = w*B;   curl B = -i*w*mu2*eps2*E  <=>  k_vec x B = -w*mu2*eps2*E
    # div E = 0 <=> k_vec . E = 0;  div B = 0 <=> k_vec . B = 0
    for f_test, xi_t, eta_t, tol_cancel in [(1.0, 1.7e-4, 2.9e-4, 1e-7), (1.0e5, 1.7e-3, 2.9e-3, 1e-14)]:
        E_s, B_s, g1_t, g2_t, e1t_t, e2t_t, M_t, N_t, w_t = spectral_air(xi_t, eta_t, 2.5e-3, f_hz=f_test)
        k_vec = np.array([xi_t, eta_t, -g2_t])
        res_faraday = linalg.norm(np.cross(k_vec, E_s) - w_t * B_s) / linalg.norm(w_t * B_s)
        res_ampere  = linalg.norm(np.cross(k_vec, B_s) + w_t * mu2 * e2t_t * E_s) / linalg.norm(w_t * mu2 * e2t_t * E_s)
        res_divE    = abs(np.dot(k_vec, E_s)) / (linalg.norm(k_vec) * linalg.norm(E_s))
        res_divB    = abs(np.dot(k_vec, B_s)) / (linalg.norm(k_vec) * linalg.norm(B_s))
        E1z_0 = xi_t * (g2_t / (w_t * N_t) - 1.0 / (w_t * e1t_t))  # Eq. (A4) at z=0+
        res_Dz = abs(e1t_t * E1z_0 - e2t_t * E_s[2]) / abs(e2t_t * E_s[2])
        assert max(res_faraday, res_divE, res_divB) < 1e-14
        assert max(res_ampere, res_Dz) < tol_cancel
    max_res_wc = max(res_faraday, res_ampere, res_divE, res_divB, res_Dz)

    # Hankel reduction of Bortnik et al. (2010) Eqs. (A14) & (A18) at z=0, x=0, y=rho (broadside, phi=pi/2)
    # Using polar coordinates (xi, eta) = (lam cos alpha, lam sin alpha):
    #   int_0^{2pi} exp(i lam rho sin alpha) dalpha = 2*pi * J0(lam rho)
    #   int_0^{2pi} cos^2(alpha) exp(i lam rho sin alpha) dalpha = 2*pi * J1(lam rho) / (lam rho)  (-> pi at rho=0)
    def bortnik_broadside_z0(sig1, d=1.0e4, rho=2.0e3, f_hz=1.0):
        w = 2.0 * np.pi * f_hz
        e1t = eps1_r * EPS0 + 1j * sig1 / w
        e2t = EPS0
        k1sq = w**2 * MU0 * e1t
        k2sq = w**2 * MU0 * e2t
        k2 = np.sqrt(k2sq.real)
        k1_abs = abs(np.sqrt(k1sq))

        def kernel_Ex_By(lam):
            g1 = np.sqrt(k1sq - lam**2 + 0j)
            if g1.imag < 0:
                g1 = -g1
            g2 = np.sqrt(k2sq - lam**2 + 0j)
            if g2.imag < 0:
                g2 = -g2
            M = MU0 * (g1 + g2)
            N = e1t * g2 + e2t * g1
            fac = np.exp(1j * g1 * d)
            j0 = special.j0(lam * rho)
            j1_over_u = 0.5 if lam * rho < 1e-12 else special.j1(lam * rho) / (lam * rho)
            # Eq. (A14): E2x = -(1/(2*pi)) int lam dlam [ (mu1 g1 k2^2 + mu2 g2 k1^2)*J0 - (mu1 g1 + mu2 g2)*lam^2*(J1/(lam*rho)) ] / (w M N) * exp(i g1 d)
            Ex_int = -(lam / (2.0 * np.pi * w * M * N)) * (
                (MU0 * g1 * k2sq + MU0 * g2 * k1sq) * j0
                - (MU0 * g1 + MU0 * g2) * (lam**2) * j1_over_u
            ) * fac
            # Eq. (A18): B2y = (mu2/(2*pi)) int lam dlam [ (mu1 g2 / M)*J0 + lam^2*(mu1 e1t - mu2 e2t)/(M N) * (J1/(lam*rho)) ] * exp(i g1 d)
            By_int = (MU0 / (2.0 * np.pi)) * lam * (
                (MU0 * g2 / M) * j0
                + (lam**2) * (MU0 * (e1t - e2t) / (M * N)) * j1_over_u
            ) * fac
            return Ex_int, By_int

        lam_max = 50.0 / d
        pts = sorted(set(p for p in [k2, 10.0 * k2, k1_abs, 1.0 / d, 10.0 / d] if 0.0 < p < lam_max))

        def cquad(fn):
            re, _ = integrate.quad(lambda l: fn(l).real, 0.0, lam_max, points=pts, epsabs=1e-22, epsrel=1e-10, limit=300)
            im, _ = integrate.quad(lambda l: fn(l).imag, 0.0, lam_max, points=pts, epsabs=1e-22, epsrel=1e-10, limit=300)
            return re + 1j * im

        Ex = cquad(lambda l: kernel_Ex_By(l)[0])
        By = cquad(lambda l: kernel_Ex_By(l)[1])
        return Ex, By

    print(f"\nBortnik et al. (2010) Eqs. (A14)-(A19) algebraic Maxwell check:")
    print(f"  Max relative residual (Faraday, Ampere, div E, div B, D_z cont. at well-cond. freq): {max_res_wc:.2e}")

    print(f"\nExact Sommerfeld surface fields (d=10 km, y=2 km, f=1 Hz, unit Idl=1 A*m) & 200 nT scaling:")
    B_max_obs = 200.0e-9  # 200 nT max claimed ULF pulse (Scoville et al. 2015, p. 1878, Peru)
    somm_table = {}
    for sig1 in [1.0e-6, 1.0e-4, 2.5e-3, 1.0e-2]:
        Ex_u, By_u = bortnik_broadside_z0(sig1, d=1.0e4, rho=2.0e3, f_hz=1.0)
        ratio_EB = abs(Ex_u) / abs(By_u)
        E_at_200nT = ratio_EB * B_max_obs
        B_for_Est  = E_ST_POS / ratio_EB
        somm_table[sig1] = (abs(Ex_u), abs(By_u), ratio_EB, E_at_200nT, B_for_Est)
        print(f"  sig={sig1:7.1e} S/m: |By|={abs(By_u):.3e} T, |Ex|={abs(Ex_u):.3e} V/m, "
              f"|Ex/By|={ratio_EB:.3e} m/s -> E(200 nT)={E_at_200nT:.3e} V/m, B(E_st+)={B_for_Est:.3e} T")

    # Cross-check Bortnik et al. (2010) Fig. 6b/6c at x=0, y=0, sigma=sigma_delta=2.5e-3, Idl=1e8 A*m
    Ex_ep, By_ep = bortnik_broadside_z0(2.5e-3, d=1.0e4, rho=0.0, f_hz=1.0)
    print(f"  Alum Rock epicenter check (Idl=1e8 A*m, sig=2.5e-3): |By|={abs(By_ep)*1e8*1e9:.2f} nT, |Ex|={abs(Ex_ep)*1e8*1e3:.2f} mV/m")
    assert 30.0 < abs(somm_table[2.5e-3][1]) * 1e8 * 1e9 < 35.0  # matches ~30 nT at y=2 km!
    assert 6.0 < abs(Ex_ep) * 1e8 * 1e3 < 10.0                   # matches Bortnik Fig. 6c ~10 mV/m!
    assert somm_table[2.5e-3][3] < 0.05                          # < 50 mV/m at 200 nT!
    assert somm_table[1.0e-6][3] < 70.0                          # < 70 V/m even at lab-dry 1e-6 S/m (>6000x below E_st+)!


# =============================================================================
# PILLAR 2: POSITIVE-HOLE (p-HOLE) THERMODYNAMICS, PNP PDE & SCOVILLE AUDIT
# =============================================================================
def verify_pillar_2():
    print("\n" + "=" * 78)
    print("PILLAR 2: POSITIVE-HOLE (p-HOLE) BOUNDS & SCOVILLE ET AL. (2015a,b) AUDIT")
    print("=" * 78)

    # Published parameters from Scoville, Heraud & Freund (2015, NHESS 15, 1873-1880, Sec. 4-5)
    p0     = 1.0e-5              # C/m^3
    eps_g  = 16.75 * EPS0        # F/m
    mu_p   = 0.063               # m^2 / (V s)
    D_p    = 8.5e-4              # m^2 / s
    R_coef = 1.0e22              # (C/m^3)^-1 s^-1 in R = 10^22 n p

    VT_SHF = D_p / mu_p
    VT_300 = KB * 300.0 / E_CHG
    VT_673 = KB * 673.15 / E_CHG   # stated T = 400 C = 673.15 K in Scoville et al. (2015, p. 1876)
    VT_873 = KB * 873.15 / E_CHG   # T = 600 C peroxy stability ceiling (Freund & Freund 2015 Part I)

    # --- 2A. Thermodynamic electrochemical ceiling & Nijdam/Francisco streamer bounds ---
    n_O = 5.0e28  # m^-3, silicate oxygen atom density (~5.3e28 m^-3 in quartz)
    ln_ratio = np.log(n_O)  # p_src / p_surf <= n_O / (1 m^-3)
    dV_300 = VT_300 * ln_ratio
    dV_873 = VT_873 * ln_ratio
    dV_SHF = VT_SHF * ln_ratio
    dV_lab = 3.0  # V, upper bound of Freund (2007/2009/2018) measured surface potentials

    Rmax_873 = dV_873 / E_K
    Lmax_873 = dV_873 / E_ST_POS
    Lmax_lab = dV_lab / E_ST_POS
    U_matsu  = E_ST_POS * 2000.0  # 2 km Matsushiro dome minimum streamer voltage

    print(f"Theorem 2A (Electrochemical potential ceiling, ln(5e28) = {ln_ratio:.2f}):")
    print(f"  T=300 K:    Delta V_max = {dV_300:.3f} V  => R_max = {dV_300/E_K*1e6:.2f} um, L_max = {dV_300/E_ST_POS*1e6:.2f} um")
    print(f"  T=600 C:    Delta V_max = {dV_873:.3f} V  => R_max = {Rmax_873*1e6:.2f} um, L_max = {Lmax_873*1e6:.2f} um")
    print(f"  Scoville:   Delta V_max = {dV_SHF:.3f} V  => R_max = {dV_SHF/E_K*1e6:.2f} um, L_max = {dV_SHF/E_ST_POS*1e6:.2f} um")
    print(f"  Lab 3.0 V:  R_max = {dV_lab/E_K*1e6:.2f} um, L_max = {Lmax_lab*1e6:.2f} um (vs d_min = {D_MIN_STR*1e6:.0f} um -> {D_MIN_STR/Lmax_lab:.1f}x smaller!)")
    print(f"  Deficit vs positive streamer inception (5 kV): {U_INCEP_POS/dV_873:.0f}x (600 C) to {U_INCEP_POS/dV_lab:.0f}x (3 V)")
    print(f"  Deficit vs 2 km Matsushiro dome ({U_matsu/1e6:.1f} MV): {U_matsu/dV_873:.2e}x (600 C)")
    assert Lmax_873 < D_MIN_STR / 18.0
    assert U_INCEP_POS / dV_873 > 1000.0

    # --- 2B. Exact 1D Poisson-Boltzmann Interface Solution ---
    sigma_p = mu_p * p0
    tau_M   = eps_g / sigma_p
    lam_D   = np.sqrt(eps_g * VT_SHF / p0)
    L0      = np.sqrt(2.0 * np.e) * lam_D
    E0_ana  = np.sqrt(2.0 * p0 * VT_SHF / (np.e * eps_g))
    E_10km  = 2.0 * VT_SHF / (1.0e4 + L0)
    V_10km  = VT_SHF * (1.0 + 2.0 * np.log(1.0 + 1.0e4 / L0))

    # Numerical ODE verification on z in [0, 1 m] using 8th-order Dormand-Prince
    sol_pos = integrate.solve_ivp(
        lambda z, y: [y[1], -(p0 / eps_g) * np.exp(-y[0] / VT_SHF)],
        [0.0, 1.0], [VT_SHF, E0_ana], method="DOP853", rtol=1e-12, atol=1e-14
    )
    V_exact_pos = VT_SHF * (1.0 + 2.0 * np.log(1.0 + sol_pos.t / L0))
    E_exact_pos = 2.0 * VT_SHF / (sol_pos.t + L0)
    err_V = np.max(np.abs(sol_pos.y[0] - V_exact_pos))
    err_E = np.max(np.abs(sol_pos.y[1] - E_exact_pos))
    assert err_V < 1e-8 and err_E < 1e-8

    print(f"\nTheorem 2B (Exact 1D Poisson-Boltzmann interface, Scoville parameters):")
    print(f"  sigma_p = {sigma_p:.3e} S/m, tau_M = {tau_M*1e3:.4f} ms, lambda_D = {lam_D*1e3:.4f} mm, L0 = {L0*1e3:.4f} mm")
    print(f"  Exact V(0) = V_T = {VT_SHF:.5f} V, E_max = E(0) = {E0_ana:.3f} V/m")
    print(f"  At z = 10 km: E(10 km) = {E_10km:.3e} V/m, V(10 km) = {V_10km:.4f} V")
    print(f"  ODE vs exact formula max errors: |dV| = {err_V:.2e} V, |dE| = {err_E:.2e} V/m")

    # --- 2C. 1D Time-Dependent Coupled PNP-Poisson PDE Verification ---
    # Compare:
    #   Run 1: Physically correct Eq. (1): dp/dt = d/dz (D_p dp/dz + mu_p p dV/dz),  V'' = -(p - n)/eps
    #   Run 2: Scoville Eqs. (2)-(3) reversed drift sign: dp/dt = d/dz (D_p dp/dz - mu_p p dV/dz)
    #   Run 3: Wet crustal shunting (sigma_wet = 1e-3 S/m, Boltzmann/Ohmic electrolyte background):
    #          J_tot = -sigma_wet dV/dz - D_p dp/dz - mu_p p dV/dz, with background charge rho_bg relaxing V'' = -(p - n + rho_bg)/eps
    #          (or equivalently two-species Ohmic ion shunting d(rho_bg)/dt = d/dz(sigma_wet dV/dz)).
    def run_1d_pnp(drift_sign=+1.0, sigma_wet=0.0, t_end=0.020, N=161, L_half=0.012, dt=1.0e-5):
        z = np.linspace(-L_half, L_half, N)
        dz = z[1] - z[0]
        n_imm = np.where(z <= 0.0, p0, 0.0)
        p = n_imm.copy()
        rho_bg = np.zeros(N)
        # Prebuild Poisson tridiagonal matrix for interior nodes with V[0]=0, Neumann V'[N-1]=0 (V[N-1]=V[N-2])
        # Using cell-centered / node-based finite differences:
        #   V[0] = 0
        #   (V[i-1] - 2V[i] + V[i+1]) / dz^2 = -rho[i] / eps_g   for i = 1..N-2
        #   (2V[N-2] - 2V[N-1]) / dz^2 = -rho[N-1] / eps_g       (zero-field insulating air BC V'=0 at z=+L_half)
        ab_pois = np.zeros((3, N))
        ab_pois[1, :] = -2.0 / (dz**2)
        ab_pois[0, 1:] = 1.0 / (dz**2)
        ab_pois[2, :-1] = 1.0 / (dz**2)
        # Row 0: V[0] = 0
        ab_pois[1, 0] = 1.0
        ab_pois[0, 1] = 0.0
        # Row N-1: (2 V[N-2] - 2 V[N-1]) / dz^2 = -rho[N-1] / eps_g
        ab_pois[2, N - 2] = 2.0 / (dz**2)

        # Implicit Backward-Euler matrix for diffusion: (I - dt * D_p * L_neumann)
        r_diff = dt * D_p / (dz**2)
        ab_diff = np.zeros((3, N))
        ab_diff[1, :] = 1.0 + 2.0 * r_diff
        ab_diff[0, 1:] = -r_diff
        ab_diff[2, :-1] = -r_diff
        # Neumann zero-flux BCs at both ends for p:
        ab_diff[1, 0] = 1.0 + r_diff
        ab_diff[1, -1] = 1.0 + r_diff

        n_steps = int(round(t_end / dt))
        V = np.zeros(N)
        for step in range(n_steps):
            rho = p - n_imm + rho_bg
            rhs = -rho / eps_g
            rhs[0] = 0.0
            V = linalg.solve_banded((1, 1), ab_pois, rhs)
            # Interface electric field derivative dV/dz at half-grid points i+1/2
            dV = (V[1:] - V[:-1]) / dz
            # Drift flux on p: F_drift = -drift_sign * mu_p * p * dV/dz
            # (Note: dp/dt = -dF/dz = +drift_sign * d/dz(mu_p p dV/dz) + D_p d^2p/dz^2)
            # Upwind drift velocity v_drift = -drift_sign * mu_p * dV
            v_half = -drift_sign * mu_p * dV
            p_up = np.where(v_half >= 0.0, p[:-1], p[1:])
            F_drift = v_half * p_up
            div_drift = np.zeros(N)
            div_drift[0] = F_drift[0] / dz
            div_drift[1:-1] = (F_drift[1:] - F_drift[:-1]) / dz
            div_drift[-1] = -F_drift[-1] / dz
            p_rhs = p - dt * div_drift
            p_new = linalg.solve_banded((1, 1), ab_diff, p_rhs)
            if sigma_wet > 0.0:
                # Exact semi-implicit total-charge conservation for Ohmic brine background:
                #   d(rho_tot)/dt = -d(J_p)/dz - (sigma_wet/eps_g)*rho_tot
                # Since dp/dt = -d(J_p)/dz, the change in p provides -dt*d(J_p)/dz = (p_new - p).
                # Solving implicitly: rho_tot^{k+1} = (rho_tot^k + (p_new - p)) / (1 + dt*sigma_wet/eps_g),
                # which reduces exactly to rho_tot = p - n_imm at sigma_wet=0 and to the exact
                # quasi-steady shunted field E = D_p*(dp/dz)/(sigma_wet + mu_p*p) for dt >> eps_g/sigma_wet!
                rho_tot_old = p - n_imm + rho_bg
                rho_tot_new = (rho_tot_old + (p_new - p)) / (1.0 + dt * sigma_wet / eps_g)
                rho_bg = rho_tot_new - (p_new - n_imm)
            p = p_new
            if np.max(np.abs(p)) > 1e3 * p0 or not np.all(np.isfinite(p)):
                break
        # Recompute final V, E
        rho = p - n_imm + rho_bg
        rhs = -rho / eps_g
        rhs[0] = 0.0
        V = linalg.solve_banded((1, 1), ab_pois, rhs)
        E = -np.gradient(V, dz)
        return z, p, V, E

    # Run 1: Correct Eq. (1) to t = 20 ms
    z1, p1, V1, E1 = run_1d_pnp(drift_sign=+1.0, sigma_wet=0.0, t_end=0.020, N=161, L_half=0.012, dt=1.0e-5)
    # Run 2: Scoville Eqs. (2)-(3) reversed drift sign (integrate 2 ms to expose runaway)
    z2, p2, V2, E2 = run_1d_pnp(drift_sign=-1.0, sigma_wet=0.0, t_end=0.002, N=161, L_half=0.012, dt=1.0e-5)
    # Run 3: Wet crustal shunting (sigma_wet = 1e-3 S/m, t = 20 ms)
    z3, p3, V3, E3 = run_1d_pnp(drift_sign=+1.0, sigma_wet=1.0e-3, t_end=0.020, N=161, L_half=0.012, dt=1.0e-5)

    E1_max = np.max(np.abs(E1))
    E2_max = np.max(np.abs(E2))
    E3_max = np.max(np.abs(E3))
    # Cross-check Run 3 against exact quasi-steady analytical formula E = D_p * |dp/dz| / (sigma_wet + mu_p*p)
    dz3 = z3[1] - z3[0]
    E3_qs = np.max(np.abs(D_p * np.gradient(p3, dz3) / (1.0e-3 + mu_p * p3)))
    V1_mid = V1[len(z1) // 2]
    print(f"\n1D Time-Dependent Coupled PNP-Poisson PDE Verification:")
    print(f"  Run 1 (Correct Eq. 1, t=20 ms):       max|E|={E1_max:.3f} V/m (exact {E0_ana:.3f} V/m), V(0)={V1_mid:.5f} V (exact {VT_SHF:.5f} V), max(p)/p0={np.max(p1)/p0:.3f}")
    print(f"  Run 2 (Scoville Eq. 2-3 sign, 2 ms):  max|E|={E2_max:.2f} V/m, max|V|={np.max(np.abs(V2)):.3f} V, max(p)/p0={np.max(p2)/p0:.2f} (anti-Coulomb runaway!)")
    print(f"  Run 3 (Wet crust sig=1e-3 S/m, 20ms): max|E|={E3_max:.4e} V/m (quasi-steady {E3_qs:.4e} V/m; shunted by {E1_max/E3_max:.0f}x!)")
    assert abs(E1_max - E0_ana) / E0_ana < 0.04, f"Run 1 did not match exact E(0): {E1_max} vs {E0_ana}"
    assert np.max(p1) / p0 <= 1.001
    assert np.max(p2) / p0 > 2.5 and E2_max > 5.0 * E0_ana, "Run 2 failed to show anti-Coulomb runaway"
    assert E3_max > 0.0 and abs(E3_max - E3_qs) / E3_qs < 0.05, f"Run 3 mismatch vs analytical shunting: {E3_max} vs {E3_qs}"
    assert E1_max / E3_max > 5000.0, "Run 3 failed to show >5000x wet crustal shunting"

    # --- 2D. Audit of Scoville, Heraud & Freund (2015) Piriform Volume, Biot-Savart & Parameters ---
    # Piriform teardrop (Sec. 5, p. 1877): (z/4000)^4 - (z/4000)^3 + (x/2000)^2 + (y/1000)^2 <= 0, z in [0, 4000] m
    # Let u = z/4000 in [0,1]. Cross-section ellipse semi-axes: a(u)=2000*sqrt(u^3 - u^4), b(u)=1000*sqrt(u^3 - u^4).
    # Area(u) = pi * 2000 * 1000 * (u^3 - u^4).
    # Volume = 4000 * 2e6 * pi * int_0^1 (u^3 - u^4) du = 8e9 * pi * (1/4 - 1/5) = 0.4 * pi * 1e9 m^3.
    V_piri_exact = 0.4 * np.pi * 1.0e9
    V_piri_num, _ = integrate.quad(lambda z: np.pi * 2000.0 * 1000.0 * ((z / 4000.0)**3 - (z / 4000.0)**4), 0.0, 4000.0)
    assert abs(V_piri_num - V_piri_exact) / V_piri_exact < 1e-13
    Q_piri = p0 * V_piri_exact
    # Observed/simulated Fig. 3 pulse: B_x = 34 nT at r = 10 km via vacuum Biot-Savart Eq. (4): B <= mu0 * I*dl / (4*pi*r^2)
    B_fig3 = 34.0e-9
    r_fig3 = 1.0e4
    Idl_min = 4.0 * np.pi * (r_fig3**2) * B_fig3 / MU0
    v_cm_min = Idl_min / Q_piri
    dr_cm_2s = v_cm_min * 2.0  # ~2 s FWHM of Fig. 3 pulse
    L_diff_5s = np.sqrt(2.0 * D_p * 5.0)
    tau_rec = 1.0 / (R_coef * p0)
    einstein_ratio = VT_673 / VT_SHF

    print(f"\nAudit of Scoville, Heraud & Freund (2015, NHESS 15, 1873-1880):")
    print(f"  Piriform volume = 0.4*pi*1e9 = {V_piri_exact:.4e} m^3 => total charge Q_tot = {Q_piri:.4e} C")
    print(f"  Fig. 3 (34 nT @ 10 km) requires I*dl >= {Idl_min:.3e} A*m => v_cm >= {v_cm_min:.1f} m/s")
    print(f"  2 s pulse centroid shift >= {dr_cm_2s/1e3:.2f} km (vs 5 s diffusion {L_diff_5s*100:.2f} cm: {dr_cm_2s/L_diff_5s:.2e}x; vs lambda_D: {dr_cm_2s/lam_D:.2e}x)")
    print(f"  Recombination time tau_rec = (1e22 * 1e-5)^-1 = {tau_rec:.1e} s")
    print(f"  Einstein relation mismatch at T=673.15 K: (kT/e)/(D_p/mu_p) = {einstein_ratio:.2f}x")
    assert abs(V_piri_exact - 1.256637e9) < 1e3
    assert v_cm_min > 2700.0
    assert abs(tau_rec - 1e-17) < 1e-30
    assert 4.29 < einstein_ratio < 4.31

    # --- 2E. Audit of Scoville, Sornette & Freund (2015, arXiv:1502.02300) L^3 Scaling ---
    Q_ssf = 1.0e6     # C / km^3 claimed
    I_ssf = 1.0e9     # A / km^3 claimed
    R_km  = 1.0e3     # m
    V_km3 = 1.0e9     # m^3
    mu_sh = 3.0e10    # Pa, crustal shear modulus
    U_el_10 = (10.0e6)**2 / (2.0 * mu_sh) * V_km3
    U_el_60 = (60.0e6)**2 / (2.0 * mu_sh) * V_km3
    U_elec_rock = Q_ssf**2 / (8.0 * np.pi * eps_g * R_km)
    U_elec_air  = Q_ssf**2 / (8.0 * np.pi * EPS0 * R_km)
    L_ind = 0.5 * MU0 * R_km  # conservative self-inductance lower bound for 1 km segment
    U_mag = 0.5 * L_ind * I_ssf**2
    B_1km  = MU0 * I_ssf / (2.0 * np.pi * R_km)
    B_10km = MU0 * I_ssf / (2.0 * np.pi * 1.0e4)
    I_ohm_dry = 5.0 * 2.5e-6 * R_km  # G ~ sigma * L
    I_ohm_wet = 5.0 * 1.0e-2 * R_km

    print(f"\nAudit of Scoville, Sornette & Freund (2015, arXiv:1502.02300) L^3 extrapolation:")
    print(f"  Elastic strain energy (1 km^3): {U_el_10:.3e} J (10 MPa) to {U_el_60:.3e} J (60 MPa)")
    print(f"  Electrostatic energy (1e6 C, R=1 km): {U_elec_rock:.3e} J (rock, {U_elec_rock/U_el_60:.0f}x U_el60), {U_elec_air:.3e} J (air, {U_elec_air/U_el_60:.0f}x U_el60)")
    print(f"  Magnetic energy (1e9 A, L=1 km):      {U_mag:.3e} J ({U_mag/U_el_60:.2f}x U_el60); B(1 km)={B_1km:.2f} T, B(10 km)={B_10km:.3f} T")
    print(f"  Ohm's-law conductance scaling (EMF=5 V, L=1 km): I <= {I_ohm_dry:.4f} A (dry), {I_ohm_wet:.1f} A (wet)")
    assert U_elec_rock / U_el_60 > 4400.0
    assert U_mag / U_el_60 > 5.0
    assert I_ohm_dry < 0.02


# =============================================================================
# PILLAR 3: 3D HELMHOLTZ CONDUCTIVE PIEZOELECTRICITY & COLE-COLE AUDIT
# =============================================================================
def verify_pillar_3():
    print("\n" + "=" * 78)
    print("PILLAR 3: 3D HELMHOLTZ PIEZOELECTRICITY & PECH-PEREZ / YAMANAKA AUDITS")
    print("=" * 78)

    # Pech-Perez et al. (2026, doi:10.21203/rs.3.rs-10132069/v1) Table 1 exact parameters
    v_PP    = 3000.0              # m/s
    epsr_PP = 10.0                # Table 1: chi = 8.854e-11 F/m (eps_r = 10)
    chi_PP  = epsr_PP * EPS0      # F/m
    zeta_PP = MU0                 # H/m
    lam_PP  = 1000.0              # m (1 km)
    c_PP    = 1.0 / np.sqrt(zeta_PP * chi_PP)
    alpha_PP = (v_PP / c_PP)**2
    f_PP    = v_PP / lam_PP       # 3 Hz
    w_PP    = 2.0 * np.pi * f_PP

    # Pech-Perez Eq. (26) transverse magnetic-diffusion cutoff vs true longitudinal Maxwell cutoff
    eta_c_PP   = 2.0 * np.pi / (v_PP * zeta_PP * lam_PP)
    sigma_c_PP = w_PP * chi_PP
    ratio_cut  = sigma_c_PP / eta_c_PP
    assert abs(ratio_cut - alpha_PP) / alpha_PP < 1e-14

    print(f"Theorem 3A (3D Helmholtz Decomposition vs Pech-Perez et al. 2026 Table 1):")
    print(f"  At lambda=1 km, v=3000 m/s (f={f_PP:.1f} Hz), eps_r=10: alpha = v^2/c^2 = {alpha_PP:.5e}")
    print(f"  Pech-Perez Eq. (26) transverse cutoff:  eta_c       = {eta_c_PP:.4f} S/m")
    print(f"  True longitudinal Maxwell cutoff:       sigma_c^||  = {sigma_c_PP:.4e} S/m")
    print(f"  Exact identity sigma_c^|| / eta_c = alpha: rel err  = {abs(ratio_cut - alpha_PP)/alpha_PP:.2e}")

    # Crustal longitudinal piezoelectric field bounds (Serafini et al. 2026; Kadono 2022; Yamanaka 2016)
    d11 = 2.31e-12  # C/N, alpha-quartz
    f_qtz = 0.30    # 30% quartz in granite
    eps_gran = 8.0 * EPS0
    d_sig = 10.0e6  # 10 MPa coseismic stress drop
    f_hz = 10.0
    w10 = 2.0 * np.pi * f_hz

    # Pure single-crystal alpha-quartz check (eps_r = 4.5, f_qtz = 1): Serafini et al. (2026) ~5 MV/m per kbar (100 MPa)
    E0_pure_qtz_1kbar = d11 * 1.0e8 / (4.5 * EPS0)
    print(f"\nPure single-crystal quartz check (100 MPa = 1 kbar, eps_r=4.5): E0 = {E0_pure_qtz_1kbar/1e6:.2f} MV/m (matches Serafini 2026 ~5 MV/m/kbar)")
    print(f"Granite (30% quartz, eps_r=8) longitudinal peak field |E_|| = w*P_eff/sqrt(sig^2+(w*eps)^2)| (10 MPa, 10 Hz):")
    piezo_mylonite_1e4 = None
    for tex_lbl, f_tex in [("Aligned quartz in granite (f_tex=1)", 1.0), ("Sheared mylonite (f_tex=1e-2)", 1e-2), ("Polycrystalline granite (3e-5)", 1.0 / np.sqrt(1e9))]:
        P_eff = d11 * f_qtz * f_tex * d_sig
        E0 = P_eff / eps_gran
        vals = []
        for sig in [1e-10, 1e-6, 1e-4, 2.5e-3, 1e-1]:
            Em = w10 * P_eff / np.sqrt(sig**2 + (w10 * eps_gran)**2)
            vals.append((sig, Em))
            if f_tex == 1e-2 and sig == 1e-4:
                piezo_mylonite_1e4 = Em
        print(f"  {tex_lbl:36s} (E_lossless={E0:.2e} V/m): " +
              ", ".join(f"sig={s:.0e}:{e:.2e}" for s, e in vals))
    assert piezo_mylonite_1e4 < 0.05  # 0.0435 V/m, >1e7x below E_st+

    # --- 3B. Yamanaka, Matsumoto & Asahara (2016, IEEJ Trans. FM 136(5), 310-314) Table 1 Audit ---
    # Exact Table 1 models: eps*(w) = eps_inf + (eps_s - eps_inf) / (1 + (i*w*tau)^(1-beta))
    # Table 1 footnote states f_c ~ 1/tau; verify strict reduction |E_CC(w)| < |E_inf(w)| for BOTH tau=1/f_c and tau=1/(2*pi*f_c),
    # while Yamanaka's apparent-charge transfer function |H(iw)| = alpha * w*eps'*rho / sqrt(1 + (w*eps'*rho)^2) jumps by >10^3x!
    print(f"\nTheorem 3B (Strict dispersive field reduction auditing Yamanaka et al. 2016 Table 1):")
    yamanaka_models = [
        ("Debye (10^3 Ohm*m)",         8.0, 1e6, 1.0e3,  0.00, 1.0),
        ("Granite 0.5 MPa (Table 1)",  8.0, 1e8, 5.4e3,  0.14, 5.0e-4),
        ("Granite 200 MPa (Table 1)",  8.0, 1e8, 8.9e4,  0.10, 1.0e-4),
    ]
    freqs_check = np.logspace(-4, 4, 200)
    for name, eps_inf, eps_s, rho_dc, beta, fc in yamanaka_models:
        sig_dc = 1.0 / rho_dc
        tau_1 = 1.0 / fc
        tau_2 = 1.0 / (2.0 * np.pi * fc)
        for tau_val in [tau_1, tau_2]:
            w_arr = 2.0 * np.pi * freqs_check
            eps_star = eps_inf + (eps_s - eps_inf) / (1.0 + (1j * w_arr * tau_val)**(1.0 - beta))
            assert np.all(eps_star.real > eps_inf)
            assert np.all(-eps_star.imag > 0.0)
            Y_inf = np.abs(sig_dc + 1j * w_arr * EPS0 * eps_inf)
            Y_cc  = np.abs(sig_dc + 1j * w_arr * EPS0 * eps_star)
            assert np.all(Y_cc > Y_inf), f"Strict field reduction failed for {name}!"
        # Print representative |E_CC|/|E_inf| and Yamanaka apparent-charge gain |H_CC|/|H_inf| at f = 1 Hz (tau = 1/(2*pi*fc))
        w1 = 2.0 * np.pi * 1.0
        eps_c1 = eps_inf + (eps_s - eps_inf) / (1.0 + (1j * w1 * tau_2)**(1.0 - beta))
        # Apparent charge transfer function Eq. (11): |H|/alpha = w*eps'*rho / sqrt(1 + (w*eps'*rho)^2)
        H_inf_1 = (w1 * EPS0 * eps_inf * rho_dc) / np.sqrt(1.0 + (w1 * EPS0 * eps_inf * rho_dc)**2)
        H_cc_1  = (w1 * EPS0 * eps_c1.real * rho_dc) / np.sqrt(1.0 + (w1 * EPS0 * eps_c1.real * rho_dc)**2)
        ratios = []
        for f0 in [0.01, 0.1, 1.0, 10.0]:
            w0 = 2.0 * np.pi * f0
            eps_c = eps_inf + (eps_s - eps_inf) / (1.0 + (1j * w0 * tau_2)**(1.0 - beta))
            r_E = abs(sig_dc + 1j * w0 * EPS0 * eps_inf) / abs(sig_dc + 1j * w0 * EPS0 * eps_c)
            ratios.append((f0, r_E))
        print(f"  {name:26s}: |H_CC/H_inf|(1Hz)={H_cc_1/H_inf_1:7.1f}x, YET |E_CC/E_inf| = " +
              ", ".join(f"{f:g}Hz:{r:.3f}" for f, r in ratios))
        assert H_cc_1 / H_inf_1 > 400.0 and ratios[2][1] < 0.98
        if "0.5 MPa" in name:
            assert H_cc_1 / H_inf_1 > 3900.0 and ratios[2][1] < 0.96
        if "200 MPa" in name:
            assert H_cc_1 / H_inf_1 > 490.0 and ratios[2][1] < 0.90


# =============================================================================
# PILLAR 4: ELECTROKINETICS, RADON RADIOLUMINESCENCE & FRACTOLUMINESCENCE
# =============================================================================
def verify_pillar_4():
    print("\n" + "=" * 78)
    print("PILLAR 4: ELECTROKINETICS, RADON-222 BUDGET & FRACTOLUMINESCENCE AUDIT")
    print("=" * 78)

    # --- 4A. Electrokinetic Streaming Potential Ceiling (Li et al. 2016 arXiv:1602.09029) ---
    eps_w = 78.3 * EPS0
    eta_w = 0.8903e-3  # Pa*s at 298 K
    dp_max = 100.0e6   # 100 MPa extreme coseismic pore-pressure drop
    print(f"Electrokinetic ceiling Delta psi <= |C_HS| * Delta p (Delta p = 100 MPa):")
    ek_cases = [
        ("Extreme silica freshwater (10 mS/m, 100 mV)", 0.010, 0.100),
        ("Meteoric 1 mM NaCl (28 mS/m, 50 mV)",         0.028, 0.050),
        ("Brackish 50 mM NaCl (580 mS/m, 25 mV)",       0.580, 0.025),
        ("Crustal brine / seawater (3 S/m, 20 mV)",     3.000, 0.020),
        ("Deep hot brine (10 S/m, 15 mV)",              10.00, 0.015),
    ]
    for lbl, sw, z_v in ek_cases:
        C_HS = eps_w * z_v / (eta_w * sw)
        dpsi = C_HS * dp_max
        print(f"  {lbl:44s}: |C_HS|={C_HS:.2e} V/Pa => dV={dpsi:7.2f} V (L_max={dpsi/E_ST_POS*1e3:.3f} mm)")
        assert dpsi < 800.0  # far below U_incep+ = 5000 V!

    # --- 4B. Quantitative Solution to Enomoto (2024, Sec. 5, p. 9) Open Rn-222 Budget ---
    # Olaru, Ioan & Zadehrafi (2023, arXiv:2310.14601): Y_RL = 19 ph/MeV (280-440 nm, 99% UV)
    # Full Rn-222 -> Po-218 -> Po-214 alpha energy chain: 5.49 + 6.00 + 7.69 = 19.18 MeV
    Y_RL     = 19.0
    E_alpha  = 5.49 + 6.00 + 7.69  # 19.18 MeV (secular equilibrium upper bound)
    E_ph_380 = H_PL * C0 / 380.0e-9  # 5.227e-19 J (violet/UV-A edge)
    P_per_Bq = Y_RL * E_alpha * E_ph_380  # 1.905e-16 W/Bq

    # Effective luminous efficacy bounds:
    #   K_ultra = 1700 lm/W (unphysical absolute ceiling: pretending 100% of UV photons sit at 507 nm scotopic peak)
    #   K_real  = 6.8 lm/W  (generous violet scotopic weighting: 0.20*V'(391.4)=0.00044 + 0.15*V'(405)=0.0028 => <0.004 * 1700 = 6.8 lm/W)
    K_ultra = 1700.0
    K_real  = 6.8

    # Optically thin cloud luminance L_v = K_eff * P_per_Bq * C_Rn * L_los / (4*pi)
    # => C_Rn = 4*pi * L_v / (K_eff * P_per_Bq * L_los)
    def C_rn_req(Lv, L_los, K_eff):
        return 4.0 * np.pi * Lv / (K_eff * P_per_Bq * L_los)

    C_kobe_dim_ultra   = C_rn_req(0.02, 100.0, K_ultra)
    C_kobe_read_ultra  = C_rn_req(0.20, 100.0, K_ultra)
    C_kobe_dim_real    = C_rn_req(0.02, 100.0, K_real)
    C_kobe_read_real   = C_rn_req(0.20, 100.0, K_real)
    C_matsu_dim_ultra  = C_rn_req(0.02, 5000.0, K_ultra)
    C_matsu_read_ultra = C_rn_req(0.20, 5000.0, K_ultra)
    C_matsu_dim_real   = C_rn_req(0.02, 5000.0, K_real)
    C_matsu_read_real  = C_rn_req(0.20, 5000.0, K_real)

    # Rn-222 nuclear constants & audit of Enomoto (2024, Sec. 5, p. 8) 0.135e-3 vol%
    t_half_Rn = 3.8235 * 86400.0
    lam_Rn    = np.log(2.0) / t_half_Rn
    M_Rn      = 0.222  # kg/mol
    # Matsushiro hemispherical dome volume: R = 4 km, H = 2.5 km => V = (2/3)*pi*R^2*H
    V_matsu = (2.0 / 3.0) * np.pi * (4000.0**2) * 2500.0
    mass_matsu_dim_ultra = (C_matsu_dim_ultra * V_matsu / lam_Rn) * (M_Rn / N_AVO)
    mass_matsu_read_ultra = (C_matsu_read_ultra * V_matsu / lam_Rn) * (M_Rn / N_AVO)

    # Enomoto (2024, p. 8) simulated concentration: 0.135e-3 vol% = 1.35e-6 mole fraction
    P_atm = 101325.0
    n_air_293 = P_atm / (KB * 293.15)
    n_Rn_eno  = 1.35e-6 * n_air_293
    C_Rn_eno  = lam_Rn * n_Rn_eno
    V_kobe_100m = (4.0 / 3.0) * np.pi * (50.0**3)
    A_kobe_eno  = C_Rn_eno * V_kobe_100m
    mass_Rn_eno = (n_Rn_eno * V_kobe_100m) * (M_Rn / N_AVO)
    # Secular equilibrium Ra-226 mass (t_half = 1600 yr): specific activity = 3.658e10 Bq/g
    t_half_Ra = 1600.0 * 365.25 * 86400.0
    spec_act_Ra = (np.log(2.0) / t_half_Ra) * (N_AVO / 0.226025)  # Bq/kg
    mass_Ra_eno_tons = (A_kobe_eno / spec_act_Ra) / 1000.0
    # Granite inventory at 3 ppm U (U-238 specific activity 1.244e7 Bq/kg, rho=2700 kg/m^3 => 1.01e14 Bq/km^3)
    act_per_km3_granite = 3.0e-6 * 2700.0 * 1.244e7 * 1.0e9  # Bq/km^3
    V_gran_eno_km3 = A_kobe_eno / act_per_km3_granite

    print(f"\nRn-222 Radioluminescence Budget (Solving Enomoto 2024 Sec. 5, p. 9):")
    print(f"  Optical power per Bq (19 ph/MeV * 19.18 MeV @ 380 nm): {P_per_Bq:.4e} W/Bq")
    print(f"  Kobe 100 m cloud (0.02-0.2 cd/m^2):")
    print(f"    Absolute lower bound (1700 lm/W):  C_Rn >= {C_kobe_dim_ultra:.2e} to {C_kobe_read_ultra:.2e} Bq/m^3")
    print(f"    Realistic violet scotopic (6.8):   C_Rn >= {C_kobe_dim_real:.2e} to {C_kobe_read_real:.2e} Bq/m^3")
    print(f"  Matsushiro 5 km dome (0.02-0.2 cd/m^2):")
    print(f"    Absolute lower bound (1700 lm/W):  C_Rn >= {C_matsu_dim_ultra:.2e} to {C_matsu_read_ultra:.2e} Bq/m^3 (mass >= {mass_matsu_dim_ultra:.2f}-{mass_matsu_read_ultra:.1f} kg Rn-222)")
    print(f"    Realistic violet scotopic (6.8):   C_Rn >= {C_matsu_dim_real:.2e} to {C_matsu_read_real:.2e} Bq/m^3")
    print(f"  Audit of Enomoto (2024, p. 8) assumed 0.135e-3 vol% (1.35 ppmv at 293 K):")
    print(f"    Activity = {C_Rn_eno:.3e} Bq/m^3 ({C_Rn_eno/1e3:.2e}x observed seismic air anomalies <= 1e3 Bq/m^3)")
    print(f"    In 100 m cloud: {mass_Rn_eno:.2f} kg pure Rn-222 ({A_kobe_eno:.2e} Bq), equilibrium with {mass_Ra_eno_tons:.0f} metric tons Ra-226 (~{V_gran_eno_km3:.2e} km^3 granite)")
    assert C_kobe_dim_ultra > 7.7e9 and C_kobe_dim_real > 1.9e12
    assert C_matsu_dim_ultra > 1.5e8 and mass_matsu_dim_ultra > 2.2
    assert C_Rn_eno > 7.0e13 and mass_Ra_eno_tons > 1000.0

    # --- 4C. Fractoluminescence Audit of Kadono et al. (2022, Minerals 12, 778, Sec. 4.5.3) ---
    E_V_gran = 7.4e-9        # J/cm^2 (Table 1 & Sec. 3.2, calibrated for red 0.65 um N2 1P)
    L_fault  = 3000.0        # m
    h_offset = 1.0           # m
    A_fault_cm2 = L_fault * h_offset * 1.0e4  # 3e7 cm^2
    H_cloud  = 100.0         # m
    P_tot_gran = E_V_gran * A_fault_cm2 / 1.0  # 0.222 W over 1 s

    # Exact irradiance on horizontal cloud base directly above midpoint of a 3 km isotropic line source
    I_pt_100m   = P_tot_gran / (4.0 * np.pi * H_cloud**2)
    I_line_ana  = P_tot_gran / (2.0 * np.pi * H_cloud * np.sqrt(L_fault**2 + 4.0 * H_cloud**2))
    I_line_num, _ = integrate.quad(
        lambda x: (P_tot_gran / L_fault) * H_cloud / (4.0 * np.pi * (x**2 + H_cloud**2)**1.5),
        -0.5 * L_fault, 0.5 * L_fault, epsabs=1e-16, epsrel=1e-13
    )
    assert abs(I_line_num - I_line_ana) / I_line_ana < 1e-12
    geom_overest = I_pt_100m / I_line_ana

    # CIE standard luminous efficiency at lambda = 650 nm (CIE 1951 scotopic V', CIE 1924 photopic V)
    V_prime_650 = 6.77e-4    # CIE 1951 scotopic V'(650 nm)
    V_photo_650 = 0.107      # CIE 1924 photopic V(650 nm)
    K_scot_650  = 1700.0 * V_prime_650  # 1.1509 lm/W
    K_phot_650  = 683.0  * V_photo_650  # 73.081 lm/W
    scot_overest = 1700.0 / K_scot_650
    phot_overest = 1700.0 / K_phot_650

    lux_scot_actual = I_line_ana * K_scot_650
    lux_phot_actual = I_line_ana * K_phot_650

    print(f"\nFractoluminescence Audit of Kadono et al. (2022, Minerals 12, 778, Sec. 4.5.3):")
    print(f"  3 km x 1 m granite rupture (1 s): P_tot = {P_tot_gran:.4f} W")
    print(f"  Irradiance at H=100 m cloud: point-source = {I_pt_100m:.3e} W/m^2 vs exact line-source = {I_line_ana:.3e} W/m^2 ({geom_overest:.2f}x overestimate)")
    print(f"  CIE 650 nm efficacy: K'_scot = {K_scot_650:.3f} lm/W ({scot_overest:.0f}x below 1700), K_phot = {K_phot_650:.2f} lm/W ({phot_overest:.1f}x below 1700)")
    print(f"  Actual cloud illuminance: {lux_scot_actual:.3e} scotopic lx ({0.01/lux_scot_actual:.0f}x below 0.01 lx), "
          f"{lux_phot_actual:.3e} photopic lx ({0.01/lux_phot_actual:.0f}x below 0.01 lx)")
    assert 15.0 < geom_overest < 15.1
    assert 1470.0 < scot_overest < 1485.0
    assert lux_scot_actual < 2e-7 and lux_phot_actual < 1e-5


# =============================================================================
# PILLAR 5: COMPLETE 65-EVENT AUDIT OF THERIAULT ET AL. (2014) SUPPLEMENT
# =============================================================================
# Verified directly from theriault_esupp.txt
# (SHA-256: 81d9243a08c27b2ee02e3ed4c81b1240ca4c2dc460315a97b582ea768864b3c8, 138,544 bytes)
# Columns: (region, num, year, flame_gas_lex, ground_flame_gas_pockmark,
#           photo_in_supp, spectroscopy, corliss_ref, ufo_ref, depth_gt_80km)
THERIAULT_65 = [
    # Americas (27 events)
    ("Am",  1, 1988, 1, 1, 0, 0, 0, 0, 0),  # Saguenay: flame-like luminosity from road
    ("Am",  2, 1979, 0, 0, 0, 0, 0, 0, 0),  # Saint-Fidele
    ("Am",  3, 1663, 0, 0, 0, 0, 0, 0, 0),  # Charlevoix
    ("Am",  4, 1727, 1, 1, 0, 0, 0, 0, 0),  # Newbury: bluish flame running on earth
    ("Am",  5, 1848, 0, 0, 0, 0, 0, 0, 0),  # Rockland Lake
    ("Am",  6, 1998, 0, 0, 0, 0, 0, 0, 0),  # Mooresville
    ("Am",  7, 1916, 0, 0, 0, 0, 0, 0, 0),  # Waynesville (Brown Mtn 50 d later)
    ("Am",  8, 1874, 0, 0, 0, 0, 0, 0, 0),  # Asheville
    ("Am",  9, 1975, 0, 0, 0, 0, 0, 0, 0),  # Charleston-Summerville
    ("Am", 10, 1886, 1, 1, 0, 0, 0, 0, 0),  # Charleston SC: earth spew flames, sulphurous fumes
    ("Am", 11, 1811, 0, 0, 0, 0, 1, 0, 0),  # New Madrid (Corliss)
    ("Am", 12, 1895, 0, 0, 0, 0, 0, 0, 0),  # Charleston MO
    ("Am", 13, 2003, 1, 0, 0, 0, 0, 0, 0),  # Merritt (lexical "smoke": checked & found none)
    ("Am", 14, 1906, 1, 1, 0, 0, 1, 0, 0),  # San Francisco (Corliss; Petaluma marsh blue flames + wires/gas main)
    ("Am", 15, 1961, 0, 0, 0, 0, 0, 0, 0),  # Hollister
    ("Am", 16, 1872, 1, 1, 0, 0, 1, 0, 0),  # Lone Pine (Corliss; ground flames like torches)
    ("Am", 17, 1894, 0, 0, 0, 0, 1, 0, 0),  # Pineridge (Corliss)
    ("Am", 18, 1973, 0, 0, 1, 0, 0, 1, 0),  # Cross Sound (Tagish Lake photo Fig. S2, Jasek/ufobc.ca)
    ("Am", 19, 1907, 0, 0, 0, 0, 0, 0, 0),  # Acapulco-Ometepec
    ("Am", 20, 1843, 1, 1, 0, 0, 0, 0, 0),  # Guadeloupe: bluish flame 2.5 m out of earth
    ("Am", 21, 1797, 1, 1, 0, 0, 0, 0, 0),  # Cumana: sulphur smell, flames on Manzanares riverbank
    ("Am", 22, 1766, 1, 1, 0, 0, 0, 0, 0),  # Gulf of Paria: flames Gulf of Cariaco
    ("Am", 23, 1968, 0, 0, 0, 0, 0, 1, 0),  # Pereiro (Creighton 1968 Flying Saucer Review)
    ("Am", 24, 2007, 0, 0, 0, 0, 0, 0, 0),  # Pisco, Peru
    ("Am", 25, 1861, 0, 0, 0, 0, 0, 0, 0),  # Mendoza
    ("Am", 26, 1851, 0, 0, 0, 0, 1, 0, 0),  # Santiago (Corliss)
    ("Am", 27, 1960, 0, 0, 0, 0, 1, 0, 0),  # Valdivia (Corliss)
    # Europe (38 events)
    ("Eu",  1, 1996, 0, 0, 0, 0, 0, 0, 0),  # Penzance
    ("Eu",  2, 1966, 0, 0, 0, 0, 0, 0, 0),  # Helston
    ("Eu",  3, 1769, 0, 0, 0, 0, 0, 0, 0),  # Iclon
    ("Eu",  4, 2008, 0, 0, 0, 0, 0, 1, 0),  # Market Rasen (references Devereux 1989 "ufo" reports)
    ("Eu",  5, 1992, 0, 0, 0, 0, 0, 0, 0),  # Roermond
    ("Eu",  6, 1755, 0, 0, 0, 0, 0, 0, 0),  # Aachen
    ("Eu",  7, 1756, 0, 0, 0, 0, 0, 0, 0),  # Duren
    ("Eu",  8, 1737, 0, 0, 0, 0, 0, 0, 0),  # Karlsruhe-Rastatt
    ("Eu",  9, 1843, 0, 0, 0, 0, 0, 0, 0),  # Giromagny
    ("Eu", 10, 1682, 1, 1, 0, 0, 0, 0, 0),  # Remiremont: ground flames + unpleasant odor
    ("Eu", 11, 1911, 0, 0, 0, 0, 0, 0, 0),  # Ebingen
    ("Eu", 12, 1823, 0, 0, 0, 0, 0, 0, 0),  # Belley
    ("Eu", 13, 1876, 0, 0, 0, 0, 0, 0, 0),  # Saint-Geniez d'Olt
    ("Eu", 14, 2006, 0, 0, 0, 0, 0, 0, 0),  # Argeles-Gazost
    ("Eu", 15, 1873, 0, 0, 0, 0, 0, 0, 0),  # Bagneres-de-Bigorre
    ("Eu", 16, 1848, 0, 0, 0, 0, 0, 0, 0),  # Orihuela del Tremedal
    ("Eu", 17, 1817, 0, 0, 0, 0, 0, 0, 0),  # Chamonix
    ("Eu", 18, 1946, 1, 1, 0, 0, 0, 0, 0),  # Sierre: flames escaping from ground
    ("Eu", 19, 1755, 0, 0, 0, 0, 0, 0, 0),  # Brig
    ("Eu", 20, 1887, 1, 0, 0, 0, 0, 0, 0),  # Imperia (lexical "flame": red sky light looked like flame)
    ("Eu", 21, 1832, 0, 0, 0, 0, 0, 0, 0),  # Reggiano
    ("Eu", 22, 1898, 0, 0, 0, 0, 0, 0, 0),  # Calestano
    ("Eu", 23, 1779, 1, 1, 0, 0, 0, 0, 0),  # Bologna: tongues of flame issuing from ground
    ("Eu", 24, 1799, 0, 0, 0, 0, 0, 0, 0),  # Camerino 1799
    ("Eu", 25, 1873, 1, 1, 0, 0, 0, 0, 0),  # Camerino 1873: flames escaping ground on Monte Primo
    ("Eu", 26, 2009, 1, 1, 0, 0, 0, 0, 0),  # L'Aquila: small flames from stone-paved avenue
    ("Eu", 27, 1461, 0, 0, 0, 0, 0, 0, 0),  # Aquilano
    ("Eu", 28, 1805, 0, 0, 0, 0, 0, 0, 0),  # Molise
    ("Eu", 29, 1930, 1, 1, 0, 0, 0, 0, 0),  # Irpinia: terrifying flame + violet flame-like light from ground
    ("Eu", 30, 1895, 0, 0, 0, 0, 0, 0, 0),  # Ljubljana
    ("Eu", 31, 1810, 0, 0, 0, 0, 0, 0, 0),  # Mor
    ("Eu", 32, 1995, 1, 1, 0, 0, 0, 0, 0),  # Aigion: seafloor gas pockmarks along fault
    ("Eu", 33, 1932, 0, 0, 0, 0, 0, 0, 0),  # Ierissos-Chalkidiki
    ("Eu", 34, 1968, 0, 0, 0, 0, 0, 0, 0),  # Agios Efstratios
    ("Eu", 35, 1940, 1, 0, 0, 0, 0, 0, 1),  # Vrancea 1940 (depth 133 km; lexical "flame" in summary table)
    ("Eu", 36, 1977, 0, 0, 0, 0, 0, 0, 1),  # Vrancea 1977 (depth 94 km)
    ("Eu", 37, 1759, 0, 0, 0, 0, 0, 0, 0),  # North Kattegat
    ("Eu", 38, 1931, 0, 0, 0, 0, 0, 0, 0),  # Central Finland (magnetic disturbance / aurora confounder)
]


def verify_pillar_5():
    print("\n" + "=" * 78)
    print("PILLAR 5: THERIAULT ET AL. (2014) N=65 CATALOG AUDIT & ATTRIBUTION METRICS")
    print("=" * 78)

    N = len(THERIAULT_65)
    n_am = sum(1 for row in THERIAULT_65 if row[0] == "Am")
    n_eu = sum(1 for row in THERIAULT_65 if row[0] == "Eu")
    years = [row[2] for row in THERIAULT_65]
    n_pre1882  = sum(1 for y in years if y < 1882)
    n_1882_1964 = sum(1 for y in years if 1882 <= y <= 1964)
    n_1965_2009 = sum(1 for y in years if y >= 1965)
    n_flame_lex = sum(row[3] for row in THERIAULT_65)
    n_flame_gnd = sum(row[4] for row in THERIAULT_65)
    n_photo     = sum(row[5] for row in THERIAULT_65)
    n_spectro   = sum(row[6] for row in THERIAULT_65)
    n_corliss   = sum(row[7] for row in THERIAULT_65)
    n_ufo       = sum(row[8] for row in THERIAULT_65)
    n_deep      = sum(row[9] for row in THERIAULT_65)

    assert N == 65 and n_am == 27 and n_eu == 38
    assert min(years) == 1461 and max(years) == 2009
    assert n_pre1882 == 31 and n_1882_1964 == 17 and n_1965_2009 == 17
    assert n_pre1882 + n_1882_1964 + n_1965_2009 == 65
    assert n_flame_lex == 18 and n_flame_gnd == 15
    assert n_photo == 1 and n_spectro == 0
    assert n_corliss == 6 and n_ufo == 3 and n_deep == 2

    print(f"Theriault et al. (2014) Electronic Supplement (N={N}: {n_am} Americas, {n_eu} Europe, {min(years)}-{max(years)}):")
    print(f"  Pre-power-grid (<1882):              {n_pre1882}/{N} ({100*n_pre1882/N:.1f}%)")
    print(f"  1882-1964 / 1965-2009:               {n_1882_1964}/{N} ({100*n_1882_1964/N:.1f}%) / {n_1965_2009}/{N} ({100*n_1965_2009/N:.1f}%)")
    print(f"  Optical spectroscopy in supplement:  {n_spectro}/{N} (0.0%)")
    print(f"  Photographs in supplement:           {n_photo}/{N} ({100*n_photo/N:.1f}%) [Am#18 Tagish Lake, ufobc.ca]")
    print(f"  Flame/gas/odor/pockmark lexical:     {n_flame_lex}/{N} ({100*n_flame_lex/N:.1f}%); direct ground/gas/pockmark: {n_flame_gnd}/{N} ({100*n_flame_gnd/N:.1f}%)")
    print(f"  Corliss (2001) / UFO mentions:       {n_corliss}/{N} ({100*n_corliss/N:.1f}%) / {n_ufo}/{N} ({100*n_ufo/N:.1f}%)")
    print(f"  Intermediate-depth mantle (>80 km):  {n_deep}/{N} ({100*n_deep/N:.1f}%) [Vrancea 1940: 133 km, 1977: 94 km]")

    # Nyquist sampling check for 50/60 Hz power-grid arc 2*f_grid modulation (100/120 Hz)
    f_arc_max = 120.0  # Hz (2 * 60 Hz power grid)
    f_fps_min = 500.0  # Hz recommended high-speed photometer/camera (> 4x Nyquist)
    assert f_fps_min > 4.0 * f_arc_max
    # S-wave arrival lag check for Heraud & Lira (2011) Pisco (150 km) vs electromagnetic speed
    t_S_150km = 150.0e3 / 3500.0  # ~42.9 s S-wave travel time at v_S = 3.5 km/s
    t_EM_150km = 150.0e3 / C0     # 0.5 ms EM travel time
    print(f"  Multi-sensor timing benchmark (150 km): t_EM = {t_EM_150km*1e3:.2f} ms vs t_S = {t_S_150km:.1f} s (Nyquist >= {f_fps_min:.0f} fps for 100/120 Hz arc modulation)")


def main():
    t0 = time.perf_counter()
    verify_pillar_1()
    verify_pillar_2()
    verify_pillar_3()
    verify_pillar_4()
    verify_pillar_5()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS AND ASSERTIONS PASSED CLEANLY IN {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
