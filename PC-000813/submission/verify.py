#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-000813 (PC-813):
"Physical origin of candidate earthquake lights" (Revision 1)

Requirements verified:
  - Python 3 standard library, numpy, scipy only (no network, no external file I/O).
  - Reproduces every analytical bound, layered-overburden Lyapunov proof check,
    numerical integral, PDE check, published-model audit, and empirical catalog
    statistic reported in SOLUTION.md and CHANGES.md.
  - Asserts all quantitative claims and exits with status 0 on complete verification.

Pillars verified:
  1. Universal Overburden Joule-Dissipation Theorem for arbitrary horizontally
     stratified (layered) profiles sigma(z) >= sigma_min (exact C^{1,1} Lyapunov /
     HJB monotonicity proof + multi-layer & 3D checks + full shallow/resistive/corona
     and deep/conductive power tables + topographic-immune-for-small-tips voltage
     bound Delta V(R)) + Exact Bortnik et al. (2010) Eqs. (A14)-(A19) Sommerfeld
     half-space Maxwell & |E|/|B| verification.
  2. Positive-hole (p-hole) thermodynamic/streamer impossibility bounds, exact 1D
     Poisson-Boltzmann interface theorem, 1D coupled PNP-Poisson PDE check of the
     Scoville, Heraud & Freund (2015) drift sign reversal & wet crustal shunting,
     piriform volume & Biot-Savart charge-conservation audit, and strictly
     closed-circuit Ohm/Joule/inductance/dipole audit of Scoville, Sornette &
     Freund (2015) (removing the invalid uncompensated-sphere electrostatic check).
  3. 3D Helmholtz-decomposition conductive piezoelectricity: exact sigma_c^|| = alpha*eta_c
     relation auditing Pech-Perez et al. (2026) Eq. (26) + strict dispersive field
     reduction theorem auditing Yamanaka, Matsumoto & Asahara (2016) Table 1 (and
     Lockner & Byerlee 1985's low-frequency fault-gouge permittivity argument).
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
E_COR_HI    = 1.0e5           # V/m, upper ambient corona-onset field (100 kV/m)
E_COR_LO    = 1.0e4           # V/m, lower ambient corona-onset field (10 kV/m, sharp tips)
D_MIN_STR   = 2.0e-4          # m, minimal positive streamer diameter at 1 bar (0.20 mm)
U_INCEP_POS = 5.0e3           # V, experimental positive streamer inception voltage


# =============================================================================
# PILLAR 1: LAYERED OVERBURDEN JOULE-DISSIPATION THEOREM & SOMMERFELD BOUNDS
# =============================================================================
def verify_layered_overburden_lemma():
    """
    Verify the exact C^{1,1} Lyapunov/HJB proof of the layered overburden lemma:
      For any horizontally stratified conductivity sigma(z) >= sigma_min > 0 on [0, h],
      the modal solution u_k(z) of (sigma(z) u_k')' = k^2 sigma(z) u_k with u_k(0)=1,
      sigma(0) u_k'(0)=0 satisfies:
        W_sigma(k) = int_0^h sigma(z) (|u_k'(z)|^2 + k^2 |u_k(z)|^2) dz
                   = u_k(h) * (sigma * u_k')(h-)
                   >= sigma_min * (k / 2) * sinh(2 k h),
      with equality iff sigma(z) = sigma_min a.e. on [0, h].
    """
    print("\n--- Layered Conductivity Lemma (C^{1,1} Lyapunov/HJB Proof Verification) ---")

    def phi_val(u, Jt, tau, k):
        w_pos = max(u - Jt, 0.0)
        return u * Jt * np.exp(2.0 * k * tau) + 0.5 * (w_pos**2) * np.sinh(2.0 * k * tau)

    def phi_deriv_exact(u, Jt, tau, k, lam):
        if u >= Jt:
            return k * ((lam - 1.0) / lam) * (
                (lam - 1.0) * u * Jt * np.sinh(2.0 * k * tau)
                + (lam * u**2 - Jt**2) * np.cosh(2.0 * k * tau)
            )
        return k * np.exp(2.0 * k * tau) * (np.sqrt(lam) * u - Jt / np.sqrt(lam))**2

    def exact_piecewise_W_and_integral(sigmas, thicknesses, k):
        """
        Exact analytical transfer-matrix propagation and exact analytical energy
        integral on each constant-conductivity layer (comparing W = u(h)*J(h)
        against direct quadrature of sigma*(u'^2 + k^2 u^2)).
        """
        u, J = 1.0, 0.0
        energy_int = 0.0
        for s, dz in zip(sigmas, thicknesses):
            # Inside layer: u(x) = u0 cosh(kx) + (J0/(ks)) sinh(kx)
            # Direct numerical quadrature of s*(u'^2 + k^2 u^2) on [0, dz]
            def integrand(x, u0=u, J0=J, sig=s):
                ux = u0 * np.cosh(k * x) + (J0 / (k * sig)) * np.sinh(k * x)
                dux = u0 * k * np.sinh(k * x) + (J0 / sig) * np.cosh(k * x)
                return sig * (dux**2 + (k * ux)**2)
            e_layer, _ = integrate.quad(integrand, 0.0, dz, epsabs=1e-14, epsrel=1e-12)
            energy_int += e_layer
            c, sh = np.cosh(k * dz), np.sinh(k * dz)
            u_new = u * c + (J / (k * s)) * sh
            J_new = u * (k * s * sh) + J * c
            u, J = u_new, J_new
        return u * J, energy_int

    # (a) Check why the old Dirichlet-minimization argument fails:
    #     Unconstrained Dirichlet infimum over psi(0)=1 is k*tanh(kh), NOT (k/2)*sinh(2kh)
    kh_demo = 2.0
    w_dirichlet_inf = kh_demo * np.tanh(kh_demo)
    w_pde_exact     = 0.5 * kh_demo * np.sinh(2.0 * kh_demo)
    ratio_gap       = w_pde_exact / w_dirichlet_inf
    assert abs(w_dirichlet_inf - 1.92805516) < 1e-6
    assert abs(w_pde_exact - 27.28991720) < 1e-6
    assert ratio_gap > 14.15

    # (b) Verify W_sigma(k) = int_0^h sigma*(u'^2 + k^2 u^2) dz = u(h)*J(h) to <1e-12
    #     on discontinuous multi-layer profiles
    test_layers = [
        ([1.0, 10.0],               [0.4, 0.6]),
        ([10.0, 1.0],               [0.4, 0.6]),
        ([5.0, 1.0, 20.0],          [1.0/3, 1.0/3, 1.0/3]),
        ([1.0, 50.0, 1.0, 50.0],    [0.2, 0.2, 0.3, 0.3]),
    ]
    max_id_err = 0.0
    for sigs, dzs in test_layers:
        for k_val in [0.5, 1.5, 3.0]:
            W_end, W_int = exact_piecewise_W_and_integral(sigs, dzs, k_val)
            rel_err = abs(W_end - W_int) / W_end
            max_id_err = max(max_id_err, rel_err)
            W_unif = 0.5 * k_val * np.sinh(2.0 * k_val * sum(dzs))
            assert rel_err < 1e-11, f"Modal energy identity mismatch: {rel_err}"
            assert W_end > W_unif, f"Layered bound violated: {W_end} <= {W_unif}"

    # (c) Verify C^{1,1} seam continuity and F'(z) >= 0 along smooth, oscillatory,
    #     and discontinuous profiles (including seam-crossing trajectories u < Jt)
    profiles = [
        ("uniform lam=1",                lambda z: 1.0),
        ("exponential increase",         lambda z: np.exp(3.0 * z)),
        ("exponential decrease (min=1)", lambda z: 1.0 + 10.0 * np.exp(-5.0 * z)),
        ("Gaussian high bump",           lambda z: 1.0 + 20.0 * np.exp(-30.0 * (z - 0.15)**2)),
        ("oscillatory multi-crossing",   lambda z: 1.0 + 5.0 * (1.0 + np.sin(25.0 * z))**2),
        ("step high->low (100->1)",      lambda z: 100.0 if z < 0.2 else 1.0),
        ("step low->high (1->100)",      lambda z: 1.0 if z < 0.5 else 100.0),
        ("sandwich 1->50->1->50",        lambda z: 50.0 if (0.2 < z < 0.4 or z > 0.7) else 1.0),
    ]
    h = 1.0
    N_steps = 800
    dz = h / N_steps
    max_dF_rel_err = 0.0
    n_crossed = 0
    for k_val in [0.3, 1.0, 2.5]:
        W0_norm = 0.5 * np.sinh(2.0 * k_val * h)
        for name, lam_fn in profiles:
            u, Jt = 1.0, 0.0
            F_prev = phi_val(u, Jt, h, k_val)
            assert abs(F_prev - W0_norm) < 1e-13 * W0_norm
            crossed = False
            for i in range(N_steps):
                z0 = i * dz
                z_mid = z0 + 0.5 * dz
                lam = lam_fn(z_mid)
                c, sh = np.cosh(k_val * dz), np.sinh(k_val * dz)
                u_n = u * c + (Jt / lam) * sh
                Jt_n = u * (lam * sh) + Jt * c
                F_next = phi_val(u_n, Jt_n, h - (z0 + dz), k_val)
                assert F_next >= F_prev - 1e-12 * max(1.0, abs(F_next))
                u_m = u * np.cosh(0.5 * k_val * dz) + (Jt / lam) * np.sinh(0.5 * k_val * dz)
                Jt_m = u * (lam * np.sinh(0.5 * k_val * dz)) + Jt * np.cosh(0.5 * k_val * dz)
                if u_m < Jt_m:
                    crossed = True
                dF_ex = phi_deriv_exact(u_m, Jt_m, h - z_mid, k_val, lam)
                assert dF_ex >= -1e-15
                if abs(u_m - Jt_m) > 1e-3 * max(u_m, Jt_m):
                    eps_d = 1e-6
                    ce, se = np.cosh(k_val * eps_d), np.sinh(k_val * eps_d)
                    Fp = phi_val(u_m * ce + (Jt_m / lam) * se, u_m * (lam * se) + Jt_m * ce, h - z_mid - eps_d, k_val)
                    Fm = phi_val(u_m * ce - (Jt_m / lam) * se, -u_m * (lam * se) + Jt_m * ce, h - z_mid + eps_d, k_val)
                    dF_num = (Fp - Fm) / (2.0 * eps_d)
                    max_dF_rel_err = max(max_dF_rel_err, abs(dF_num - dF_ex) / max(1.0, abs(dF_ex), abs(Fp)))
                u, Jt, F_prev = u_n, Jt_n, F_next
            if crossed:
                n_crossed += 1
            assert abs(F_prev - u * Jt) < 1e-13 * max(1.0, u * Jt)
            assert (u * Jt) / W0_norm >= 1.0 - 1e-12

    assert max_dF_rel_err < 1e-8, f"Analytical dF/dz mismatch: {max_dF_rel_err}"

    # (d) Randomized stress test over 500 extreme piecewise-constant profiles
    rng = np.random.default_rng(20261229)
    min_rand_ratio = np.inf
    for k_val in [0.1, 0.5, 1.0, 2.0, 5.0]:
        W0 = 0.5 * k_val * np.sinh(2.0 * k_val)
        for N_lay in [2, 5, 10, 25]:
            dz_l = 1.0 / N_lay
            c, sh = np.cosh(k_val * dz_l), np.sinh(k_val * dz_l)
            for _ in range(25):
                sigs = np.where(rng.random(N_lay) < 0.45, 1.0, 10.0**rng.uniform(0.0, 6.0, N_lay))
                u, J = 1.0, 0.0
                for s in sigs:
                    u, J = u * c + (J / (k_val * s)) * sh, u * (k_val * s * sh) + J * c
                r = (u * J) / W0
                min_rand_ratio = min(min_rand_ratio, r)
                assert r >= 1.0 - 1e-12, f"Random stress test failed: r={r}"

    # (e) Full 3D layered-slab check for Theorems 1A & 1B
    #     3-layer overburden: sigma = [5, 1, 20] * sigma_min on [0, h/3, 2h/3, h]
    #     with surface potential V0_hat(k) = exp(-2 k h) (same V0 as buried VED at d=2h)
    h_3 = 1.0
    d_3 = 2.0
    sigs_3 = [5.0, 1.0, 20.0]
    dzs_3  = [h_3 / 3.0] * 3

    def W_3layer(k):
        if k < 1e-12:
            return 0.0
        u, J = 1.0, 0.0
        for s, dz_i in zip(sigs_3, dzs_3):
            c, sh = np.cosh(k * dz_i), np.sinh(k * dz_i)
            u, J = u * c + (J / (k * s)) * sh, u * (k * s * sh) + J * c
        return u * J

    P_ob_3lay, _ = integrate.quad(
        lambda k: (1.0 / (2.0 * np.pi)) * k * W_3layer(k) * np.exp(-2.0 * k * d_3),
        0.0, 30.0, epsabs=1e-14, epsrel=1e-11
    )
    P_ob_unif = (1.0 / (32.0 * np.pi)) * ((d_3 - h_3)**(-3) - (d_3 + h_3)**(-3))
    Ez_3 = 1.0 / (np.pi * d_3**3)
    C_E_loc = 16.0 * np.pi / (7.0 * special.zeta(3.0))
    P_bound_1A = C_E_loc * (h_3**3) * (Ez_3**2)
    # Also check Theorem 1B at R = 10 h_3 on the same 3-layer slab
    g10_loc = (
        integrate.quad(lambda u: (1.0 - special.j0(5.0 * u)) / np.sinh(u), 0.0, 1.0, epsabs=1e-13, epsrel=1e-12)[0]
        + integrate.quad(lambda u: 2.0 * (1.0 - special.j0(5.0 * u)) * np.exp(-u) / (1.0 - np.exp(-2.0 * u)), 1.0, 60.0, epsabs=1e-13, epsrel=1e-12, limit=200)[0]
    )
    CV10_loc = np.pi / g10_loc
    dV_3 = (1.0 / (2.0 * np.pi)) * (d_3 / (d_3**3) - d_3 / ((10.0 * h_3)**2 + d_3**2)**1.5)
    P_bound_1B = CV10_loc * h_3 * (dV_3**2)
    assert P_ob_3lay > P_ob_unif > P_bound_1A
    assert P_ob_3lay > P_ob_unif > P_bound_1B

    print(f"  Dirichlet infimum vs PDE weight at kh=2: k*tanh(2)={w_dirichlet_inf:.4f} vs (k/2)*sinh(4)={w_pde_exact:.4f} ({ratio_gap:.2f}x gap)")
    print(f"  Modal identity W_sigma(k) = int sigma(|u'|^2+k^2|u|^2)dz = u(h)(sigma u')(h-): max rel err = {max_id_err:.2e}")
    print(f"  Lyapunov F'(z) >= 0 across 8 profiles x 3 wavenumbers ({n_crossed} seam-crossing trajectories): max dF/dz rel err = {max_dF_rel_err:.2e}")
    print(f"  500 random multi-layer stress tests (sigma/sigma_min in [1, 1e6]): min W_sigma/W_min = {min_rand_ratio:.12f} (>= 1)")
    print(f"  3D 3-layer slab [5,1,20]*sigma_min (V0_hat=e^(-2kh)): P_3lay/P_unif = {P_ob_3lay/P_ob_unif:.3f}x, "
          f"P_3lay/P_bound_1A = {P_ob_3lay/P_bound_1A:.3f}x, P_3lay/P_bound_1B = {P_ob_3lay/P_bound_1B:.3f}x")


def verify_pillar_1():
    print("=" * 78)
    print("PILLAR 1: OVERBURDEN JOULE-DISSIPATION THEOREM & BORTNIK (2010) SOMMERFELD")
    print("=" * 78)

    # --- 1A. Analytical constant C_E = 16*pi / (7*zeta(3)) ---
    zeta3 = special.zeta(3.0)
    C_E_exact = 16.0 * np.pi / (7.0 * zeta3)
    C_E_horiz = 2.0 * C_E_exact  # factor 2 from <cos^2(theta)> = 1/2 in E_x = -i k_x V0

    # Numerical check of int_0^inf u^2 / sinh(u) du
    I_u2_sinh, _ = integrate.quad(
        lambda u: 2.0 * u * u * np.exp(-u) / (1.0 - np.exp(-2.0 * u)),
        0.0, np.inf, epsabs=1e-14, epsrel=1e-13
    )
    assert abs(I_u2_sinh - 3.5 * zeta3) < 1e-13, f"Integral mismatch: {I_u2_sinh} vs {3.5*zeta3}"

    # Verify tightness on the Cauchy-Schwarz extremal V0_hat(k) = 1 / sinh(2 k h)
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

    # Verify inequality on exact buried VED at depth d > h in uniform half-space
    ved_ratios = {}
    for frac in [0.25, 0.50, 0.75, 0.90]:
        d_val = 1.0
        h_val = frac * d_val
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

    print(f"Theorem 1A (planar layered overburden E_z bound): C_E = 16*pi/(7*zeta(3)) = {C_E_exact:.6f}")
    print(f"  Horizontal field constant:    C_H = 32*pi/(7*zeta(3)) = {C_E_horiz:.6f}")
    print(f"  Extremal tightness rel error: {rel_err_ext:.2e}")
    print(f"  Buried VED P_ob / P_bound:    " +
          ", ".join(f"h/d={f:.2f}: {r:.4f}x" for f, r in ved_ratios.items()))
    assert ved_ratios[0.50] < 1.02

    # Verify layered conductivity lemma rigorously
    verify_layered_overburden_lemma()

    # Full parameter-regime power bounds across flat-ground E_st+ and ambient corona fields (10-100 kV/m)
    red_100 = (E_ST_POS / E_COR_HI)**2
    red_10  = (E_ST_POS / E_COR_LO)**2
    assert abs(red_100 - 21.855625) < 1e-5
    assert abs(red_10 - 2185.5625) < 1e-3

    print(f"\nOverburden Joule power lower bounds P_ob >= C_E * sigma_min * h^3 * E^2:")
    print(f"  Corona reduction vs E_st+ ({E_ST_POS:.3e} V/m): {red_100:.2f}x at 100 kV/m, {red_10:.1f}x at 10 kV/m")
    p_cases = [
        ("Near-surface resistive (h=1 m, sig=1e-4)",        1.0,    1.0e-4),
        ("Shallow lab-dry rock (h=10 m, sig=1e-6)",        10.0,    1.0e-6),
        ("Shallow wet topsoil (h=10 m, sig=1e-2)",         10.0,    1.0e-2),
        ("Resistive cap (h=100 m, sig=1e-4)",             100.0,    1.0e-4),
        ("Sedimentary cap (h=100 m, sig=1e-2)",           100.0,    1.0e-2),
        ("Shallow fault zone (h=1 km, sig=1e-3)",        1.0e3,     1.0e-3),
        ("Moderate hypocenter (h=5 km, sig=2.5e-3)",     5.0e3,     2.5e-3),
        ("Deep resistive crust (h=10 km, sig=1e-4)",     1.0e4,     1.0e-4),
    ]
    P_solar = 1.73e17  # W, Earth's total intercepted solar power
    P_results = {}
    for label, h, sig in p_cases:
        p_st  = C_E_exact * sig * (h**3) * (E_ST_POS**2)
        p_100 = C_E_exact * sig * (h**3) * (E_COR_HI**2)
        p_10  = C_E_exact * sig * (h**3) * (E_COR_LO**2)
        P_results[label] = (p_st, p_100, p_10)
        print(f"  {label:42s}: E_st+={p_st:.3e} W | 100kV/m={p_100:.3e} W | 10kV/m={p_10:.3e} W")

    # Assert exact reviewer-checked shallow/resistive values and deep exclusion values
    assert 1.30e8 < P_results["Near-surface resistive (h=1 m, sig=1e-4)"][0] < 1.31e8
    assert 5.97e6 < P_results["Near-surface resistive (h=1 m, sig=1e-4)"][1] < 5.98e6
    assert 5.97e4 < P_results["Near-surface resistive (h=1 m, sig=1e-4)"][2] < 5.98e4
    assert 1.30e9 < P_results["Shallow lab-dry rock (h=10 m, sig=1e-6)"][0] < 1.31e9
    assert 5.97e7 < P_results["Shallow lab-dry rock (h=10 m, sig=1e-6)"][1] < 5.98e7
    assert 5.97e5 < P_results["Shallow lab-dry rock (h=10 m, sig=1e-6)"][2] < 5.98e5
    assert P_results["Shallow wet topsoil (h=10 m, sig=1e-2)"][0] > 1.30e13
    assert P_results["Sedimentary cap (h=100 m, sig=1e-2)"][0] > 1.30e16
    assert P_results["Shallow fault zone (h=1 km, sig=1e-3)"][0] > 1.30e18
    assert P_results["Moderate hypocenter (h=5 km, sig=2.5e-3)"][0] > 4.07e20
    assert P_results["Moderate hypocenter (h=5 km, sig=2.5e-3)"][2] > 1.86e17  # > Earth solar even at 10 kV/m!

    # Seismic radiated energy & power benchmarks (Gutenberg-Richter E_s = 10^(1.5 M + 4.8) J)
    E_M54 = 10.0**(1.5 * 5.4 + 4.8)
    E_M64 = 10.0**(1.5 * 6.4 + 4.8)
    E_M72 = 10.0**(1.5 * 7.2 + 4.8)
    E_M80 = 10.0**(1.5 * 8.0 + 4.8)
    # Critical exclusion product sigma_min * h^3 > P_avail / (C_E * E_s^2)
    sh3_1TW_st  = 1.0e12 / (C_E_exact * E_ST_POS**2)
    sh3_1PW_st  = 1.0e15 / (C_E_exact * E_ST_POS**2)
    sh3_1PW_100 = 1.0e15 / (C_E_exact * E_COR_HI**2)
    sh3_1PW_10  = 1.0e15 / (C_E_exact * E_COR_LO**2)
    print(f"  Seismic benchmarks: M5.4={E_M54:.2e} J (~{E_M54/2.0:.1e} W over 2s), M6.4={E_M64:.2e} J, "
          f"M7.2={E_M72:.2e} J (~{E_M72/10.0:.1e} W over 10s), M8.0={E_M80:.2e} J")
    print(f"  Exclusion threshold sigma_min*h^3 (P_avail=1 PW): >{sh3_1PW_st:.2e} (E_st+), "
          f">{sh3_1PW_100:.2e} (100 kV/m), >{sh3_1PW_10:.2e} (10 kV/m) S*m^2")
    assert 760.0 < sh3_1PW_st < 770.0
    assert 1.67e6 < sh3_1PW_10 < 1.68e6

    # --- 1B. Planar-Overburden Voltage-Difference Bound Delta V(R) ---
    def g_func(x):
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
    d_v, h_v, R_v = 2.0, 1.0, 10.0
    P_ved_2 = (1.0 / (32.0 * np.pi)) * ((d_v - h_v)**(-3) - (d_v + h_v)**(-3))
    dV_ved_2 = (1.0 / (2.0 * np.pi)) * (d_v / (d_v**3) - d_v / (R_v**2 + d_v**2)**1.5)
    bound_dV = CV10 * h_v * (dV_ved_2**2)
    assert P_ved_2 > bound_dV, "Voltage overburden bound violated on VED!"

    P_5kV_10m_dry = CV10 * 1.0e-6 * 10.0 * (5.0e3)**2
    P_5kV_1m_res  = CV10 * 1.0e-4 * 1.0  * (5.0e3)**2
    P_1MV_10m_dry = CV10 * 1.0e-6 * 10.0 * (1.0e6)**2
    P_1MV_100m    = CV10 * 1.0e-2 * 100.0 * (1.0e6)**2
    P_100MV_100m  = CV10 * 1.0e-2 * 100.0 * (1.0e8)**2
    print(f"\nTheorem 1B (planar-overburden voltage-difference bound at R = 10 h):")
    print(f"  g(10) = {g10:.5f}, C_V(10) = pi/g(10) = {CV10:.5f}")
    print(f"  Buried VED check (d=2h, R=10h): P_ob / P_bound = {P_ved_2/bound_dV:.3f}x (>= 1)")
    print(f"  Delta V = 5 kV (streamer incep):  P >= {P_5kV_10m_dry:.1f} W (h=10m,1e-6), {P_5kV_1m_res:.1f} W (h=1m,1e-4)")
    print(f"  Delta V = 1 MV (2.1 m streamer):  P >= {P_1MV_10m_dry:.3e} W (h=10m,1e-6), {P_1MV_100m:.3e} W (h=100m,1e-2)")
    print(f"  Delta V = 100 MV (214 m disch):   P >= {P_100MV_100m:.3e} W (h=100m,1e-2; exhausts M6.4 in {E_M64/P_100MV_100m:.4f} s)")
    assert abs(g10 - 2.18665) < 1e-4
    assert abs(CV10 - 1.43671) < 1e-4
    assert 359.0 < P_5kV_10m_dry < 360.0
    assert 3590.0 < P_5kV_1m_res < 3600.0
    assert P_1MV_100m > 1.43e12
    assert P_100MV_100m > 1.43e16

    # --- 1C. Exact Bortnik et al. (2010) Eqs. (A14)-(A19) Sommerfeld Verification ---
    mu1, mu2 = MU0, MU0
    eps1_r = 5.0  # Bortnik et al. (2010) p. 1618: eps1 = 5*eps0, mu1 = mu0
    eps2 = EPS0

    def spectral_air(xi, eta, sig1, f_hz=1.0):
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
        E2x = -(mu1 * g1 * (k2sq - xi**2) + mu2 * g2 * (k1sq - xi**2)) / (w_loc * M * N)
        E2y = (xi * eta) * (mu1 * g1 + mu2 * g2) / (w_loc * M * N)
        E2z = -xi * g1 / (w_loc * N)
        B2x = -mu2 * xi * eta * (mu1 * e1t - mu2 * e2t) / (M * N)
        B2y = mu2 * (mu1 * g2 / M + (xi**2) * (mu1 * e1t - mu2 * e2t) / (M * N))
        B2z = mu2 * eta * mu1 / M
        return np.array([E2x, E2y, E2z]), np.array([B2x, B2y, B2z]), g1, g2, e1t, e2t, M, N, w_loc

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
            Ex_int = -(lam / (2.0 * np.pi * w * M * N)) * (
                (MU0 * g1 * k2sq + MU0 * g2 * k1sq) * j0
                - (MU0 * g1 + MU0 * g2) * (lam**2) * j1_over_u
            ) * fac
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
    print(f"  Max relative residual (Faraday, Ampere, div E, div B, D_z cont.): {max_res_wc:.2e}")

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

    Ex_ep, By_ep = bortnik_broadside_z0(2.5e-3, d=1.0e4, rho=0.0, f_hz=1.0)
    print(f"  Alum Rock epicenter check (Idl=1e8 A*m, sig=2.5e-3): |By|={abs(By_ep)*1e8*1e9:.2f} nT, |Ex|={abs(Ex_ep)*1e8*1e3:.2f} mV/m")
    assert 30.0 < abs(somm_table[2.5e-3][1]) * 1e8 * 1e9 < 35.0
    assert 6.0 < abs(Ex_ep) * 1e8 * 1e3 < 10.0
    assert somm_table[2.5e-3][3] < 0.05
    assert somm_table[1.0e-6][3] < 70.0


# =============================================================================
# PILLAR 2: POSITIVE-HOLE (p-HOLE) THERMODYNAMICS, PNP PDE & SCOVILLE AUDIT
# =============================================================================
def torus_inductance_polar(R, a, nr=16, nt=32):
    """Exact self-inductance of a uniform-current circular torus (major radius R, minor radius a)."""
    u = (np.arange(nr) + 0.5) / nr
    r_c = a * np.sqrt(u)
    th = (np.arange(nt) + 0.5) * (2.0 * np.pi / nt)
    rr, tt = np.meshgrid(r_c, th, indexing="ij")
    rho = (R + rr * np.cos(tt)).ravel()
    z   = (rr * np.sin(tt)).ravel()
    a_cell = a / np.sqrt(nr * nt)
    r1 = rho[:, None]
    r2 = rho[None, :]
    dz2 = (z[:, None] - z[None, :])**2
    k2 = 4.0 * r1 * r2 / ((r1 + r2)**2 + dz2)
    mask = np.eye(len(rho), dtype=bool)
    k2[mask] = 0.5
    k = np.sqrt(k2)
    M = MU0 * np.sqrt(r1 * r2) * ((2.0 / k - k) * special.ellipk(k2) - (2.0 / k) * special.ellipe(k2))
    np.fill_diagonal(M, MU0 * rho * (np.log(8.0 * rho / a_cell) - 1.75))
    return float(np.mean(M))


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
    n_O = 5.0e28
    ln_ratio = np.log(n_O)
    dV_300 = VT_300 * ln_ratio
    dV_873 = VT_873 * ln_ratio
    dV_SHF = VT_SHF * ln_ratio
    dV_lab = 3.0

    Rmax_873 = dV_873 / E_K
    Lmax_873 = dV_873 / E_ST_POS
    Lmax_lab = dV_lab / E_ST_POS
    U_matsu  = E_ST_POS * 2000.0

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
    def run_1d_pnp(drift_sign=+1.0, sigma_wet=0.0, t_end=0.020, N=161, L_half=0.012, dt=1.0e-5):
        z = np.linspace(-L_half, L_half, N)
        dz = z[1] - z[0]
        n_imm = np.where(z <= 0.0, p0, 0.0)
        p = n_imm.copy()
        rho_bg = np.zeros(N)
        ab_pois = np.zeros((3, N))
        ab_pois[1, :] = -2.0 / (dz**2)
        ab_pois[0, 1:] = 1.0 / (dz**2)
        ab_pois[2, :-1] = 1.0 / (dz**2)
        ab_pois[1, 0] = 1.0
        ab_pois[0, 1] = 0.0
        ab_pois[2, N - 2] = 2.0 / (dz**2)

        r_diff = dt * D_p / (dz**2)
        ab_diff = np.zeros((3, N))
        ab_diff[1, :] = 1.0 + 2.0 * r_diff
        ab_diff[0, 1:] = -r_diff
        ab_diff[2, :-1] = -r_diff
        ab_diff[1, 0] = 1.0 + r_diff
        ab_diff[1, -1] = 1.0 + r_diff

        n_steps = int(round(t_end / dt))
        for _ in range(n_steps):
            rho = p - n_imm + rho_bg
            rhs = -rho / eps_g
            rhs[0] = 0.0
            V = linalg.solve_banded((1, 1), ab_pois, rhs)
            dV = (V[1:] - V[:-1]) / dz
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
                rho_tot_old = p - n_imm + rho_bg
                rho_tot_new = (rho_tot_old + (p_new - p)) / (1.0 + dt * sigma_wet / eps_g)
                rho_bg = rho_tot_new - (p_new - n_imm)
            p = p_new
            if np.max(np.abs(p)) > 1e3 * p0 or not np.all(np.isfinite(p)):
                break
        rho = p - n_imm + rho_bg
        rhs = -rho / eps_g
        rhs[0] = 0.0
        V = linalg.solve_banded((1, 1), ab_pois, rhs)
        E = -np.gradient(V, dz)
        return z, p, V, E

    z1, p1, V1, E1 = run_1d_pnp(drift_sign=+1.0, sigma_wet=0.0, t_end=0.020, N=161, L_half=0.012, dt=1.0e-5)
    z2, p2, V2, E2 = run_1d_pnp(drift_sign=-1.0, sigma_wet=0.0, t_end=0.002, N=161, L_half=0.012, dt=1.0e-5)
    z3, p3, V3, E3 = run_1d_pnp(drift_sign=+1.0, sigma_wet=1.0e-3, t_end=0.020, N=161, L_half=0.012, dt=1.0e-5)

    E1_max = np.max(np.abs(E1))
    E2_max = np.max(np.abs(E2))
    E3_max = np.max(np.abs(E3))
    dz3 = z3[1] - z3[0]
    E3_qs = np.max(np.abs(D_p * np.gradient(p3, dz3) / (1.0e-3 + mu_p * p3)))
    V1_mid = V1[len(z1) // 2]
    print(f"\n1D Time-Dependent Coupled PNP-Poisson PDE Verification:")
    print(f"  Run 1 (Correct Eq. 1, t=20 ms):       max|E|={E1_max:.3f} V/m (exact {E0_ana:.3f} V/m), V(0)={V1_mid:.5f} V (exact {VT_SHF:.5f} V), max(p)/p0={np.max(p1)/p0:.3f}")
    print(f"  Run 2 (Scoville Eq. 2-3 sign, 2 ms):  max|E|={E2_max:.2f} V/m, max|V|={np.max(np.abs(V2)):.3f} V, max(p)/p0={np.max(p2)/p0:.2f} (anti-Coulomb runaway!)")
    print(f"  Run 3 (Wet crust sig=1e-3 S/m, 20ms): max|E|={E3_max:.4e} V/m (quasi-steady {E3_qs:.4e} V/m; shunted by {E1_max/E3_max:.0f}x!)")
    assert abs(E1_max - E0_ana) / E0_ana < 0.04
    assert np.max(p1) / p0 <= 1.001
    assert np.max(p2) / p0 > 2.5 and E2_max > 5.0 * E0_ana
    assert E3_max > 0.0 and abs(E3_max - E3_qs) / E3_qs < 0.05
    assert E1_max / E3_max > 5000.0

    # --- 2D. Audit of Scoville, Heraud & Freund (2015) Piriform Volume, Biot-Savart & Parameters ---
    V_piri_exact = 0.4 * np.pi * 1.0e9
    V_piri_num, _ = integrate.quad(lambda z: np.pi * 2000.0 * 1000.0 * ((z / 4000.0)**3 - (z / 4000.0)**4), 0.0, 4000.0)
    assert abs(V_piri_num - V_piri_exact) / V_piri_exact < 1e-13
    Q_piri = p0 * V_piri_exact
    B_fig3 = 34.0e-9
    r_fig3 = 1.0e4
    Idl_min = 4.0 * np.pi * (r_fig3**2) * B_fig3 / MU0
    v_cm_min = Idl_min / Q_piri
    dr_cm_2s = v_cm_min * 2.0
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

    # --- 2E. Strictly Closed-Circuit Audit of Scoville, Sornette & Freund (2015, arXiv:1502.02300) ---
    # Note: Uncompensated-sphere electrostatic energy estimate is REMOVED because
    # Scoville, Sornette & Freund (2015) measure current in a closed circuit and
    # discuss field circuit closure (pp. 6-9, 13, 27-28). All bounds below hold
    # strictly for a neutral closed circuit.
    Q_ssf = 1.0e6      # C / km^3 claimed
    I_ssf = 1.0e9      # A / km^3 claimed (drop-tower 1-1.5 ms extrapolation)
    L_km  = 1.0e3      # m
    V_km3 = 1.0e9      # m^3
    mu_sh = 3.0e10     # Pa, crustal shear modulus
    U_el_10 = (10.0e6)**2 / (2.0 * mu_sh) * V_km3
    U_el_60 = (60.0e6)**2 / (2.0 * mu_sh) * V_km3
    W_closed_slow = Q_ssf * 5.0  # J, slow closed-circuit work at 5 V (<< U_el)

    # (1) Closed-circuit Ohm's-law conductance scaling G ~ sigma * L (their own p. 13 rule)
    sig_dry = 2.5e-6   # S/m
    sig_wet = 1.0e-2   # S/m
    I_ohm_dry_5V  = 5.0 * sig_dry * L_km
    I_ohm_wet_5V  = 5.0 * sig_wet * L_km
    I_ohm_dry_20mV = 0.02 * sig_dry * L_km
    I_ohm_wet_20mV = 0.02 * sig_wet * L_km
    t_Q_dry_5V = Q_ssf / I_ohm_dry_5V
    t_Q_wet_5V = Q_ssf / I_ohm_wet_5V

    # (2) Closed-circuit Ohmic Joule dissipation to force I = 1e9 A through R_int = 1/(sigma*L)
    R_int_dry = 1.0 / (sig_dry * L_km)
    R_int_wet = 1.0 / (sig_wet * L_km)
    V_req_wet = I_ssf * R_int_wet
    V_req_dry = I_ssf * R_int_dry
    P_ohm_wet = (I_ssf**2) * R_int_wet
    P_ohm_dry = (I_ssf**2) * R_int_dry
    E_ohm_wet_5ms = P_ohm_wet * 5.0e-3
    E_ohm_dry_5ms = P_ohm_dry * 5.0e-3

    # (3) Exact closed-loop thick-torus self-inductance, magnetic energy, Faraday back-EMF,
    #     zero-resistance inductive current limit, and far-field closed-loop magnetic dipole
    #     (a) Compact torus fitting strictly inside a 1 km^3 cube: R=300 m, a=200 m (OD = 1.0 km)
    #     (b) Mean-1 km loop: R=500 m, a=250 m
    dt_rise = 1.5e-3   # s (p. 28: 1-1.5 ms)
    r_obs   = 1.0e4    # 10 km
    B_chichi = 250.0e-9  # 250 nT anomaly cited on p. 28

    L_comp = torus_inductance_polar(300.0, 200.0, nr=16, nt=32)
    U_mag_comp = 0.5 * L_comp * (I_ssf**2)
    V_ind_comp = L_comp * I_ssf / dt_rise
    I_ind_lim_comp = 5.0 * dt_rise / L_comp
    m_comp = np.pi * I_ssf * (300.0**2 + 0.25 * 200.0**2)
    B_eq_comp = MU0 * m_comp / (4.0 * np.pi * r_obs**3)
    B_ax_comp = 2.0 * B_eq_comp

    L_mean = torus_inductance_polar(500.0, 250.0, nr=16, nt=32)
    U_mag_mean = 0.5 * L_mean * (I_ssf**2)
    V_ind_mean = L_mean * I_ssf / dt_rise
    I_ind_lim_mean = 5.0 * dt_rise / L_mean
    m_mean = np.pi * I_ssf * (500.0**2 + 0.25 * 250.0**2)
    B_eq_mean = MU0 * m_mean / (4.0 * np.pi * r_obs**3)
    B_ax_mean = 2.0 * B_eq_mean

    print(f"\nStrictly Closed-Circuit Audit of Scoville, Sornette & Freund (2015, arXiv:1502.02300):")
    print(f"  Elastic strain energy (1 km^3): {U_el_10:.3e} J (10 MPa) to {U_el_60:.3e} J (60 MPa)")
    print(f"  Slow closed-circuit work (1e6 C @ 5 V): {W_closed_slow:.2e} J (benign; uncompensated-sphere bound removed)")
    print(f"  Closed-circuit Ohm's law (G ~ sigma*L, L=1 km):")
    print(f"    At 5 V ceiling: I <= {I_ohm_dry_5V:.4f} A (dry), {I_ohm_wet_5V:.1f} A (wet) [at 20 mV: {I_ohm_dry_20mV:.1e} A dry, {I_ohm_wet_20mV:.2f} A wet]")
    print(f"    Min time to circulate 1e6 C at 5 V: {t_Q_wet_5V/3600:.2f} hr (wet) to {t_Q_dry_5V/(86400*365.25):.2f} yr (dry)")
    print(f"  Closed-circuit Ohmic dissipation for I=1e9 A (5 ms pulse):")
    print(f"    Wet (1e-2 S/m): V_req={V_req_wet:.2e} V, P_ohm={P_ohm_wet:.2e} W, E_ohm={E_ohm_wet_5ms:.2e} J ({E_ohm_wet_5ms/U_el_60:.2f}x U_el60)")
    print(f"    Dry (2.5e-6):   V_req={V_req_dry:.2e} V, P_ohm={P_ohm_dry:.2e} W, E_ohm={E_ohm_dry_5ms:.2e} J ({E_ohm_dry_5ms/U_el_60:.2e}x U_el60)")
    print(f"  Closed-loop compact torus inside 1 km^3 (R=300 m, a=200 m, OD=1 km):")
    print(f"    L={L_comp*1e3:.4f} mH => U_mag={U_mag_comp:.3e} J ({U_mag_comp/U_el_60:.2f}x U_el60), V_L(1.5ms)={V_ind_comp:.3e} V, I_lim(R=0,5V)={I_ind_lim_comp:.1f} A")
    print(f"    Dipole B(10 km): B_eq={B_eq_comp*1e9:.0f} nT ({B_eq_comp/B_chichi:.0f}x 250 nT), B_ax={B_ax_comp*1e9:.0f} nT ({B_ax_comp/B_chichi:.0f}x 250 nT)")
    print(f"  Closed-loop mean-1 km torus (R=500 m, a=250 m):")
    print(f"    L={L_mean*1e3:.4f} mH => U_mag={U_mag_mean:.3e} J ({U_mag_mean/U_el_60:.2f}x U_el60), V_L(1.5ms)={V_ind_mean:.3e} V, I_lim(R=0,5V)={I_ind_lim_mean:.1f} A")
    print(f"    Dipole B(10 km): B_eq={B_eq_mean*1e9:.0f} nT ({B_eq_mean/B_chichi:.0f}x 250 nT), B_ax={B_ax_mean*1e9:.0f} nT ({B_ax_mean/B_chichi:.0f}x 250 nT)")

    assert W_closed_slow < 1e-6 * U_el_60
    assert I_ohm_dry_5V < 0.02 and abs(I_ohm_wet_5V - 50.0) < 1e-9
    assert E_ohm_wet_5ms / U_el_60 > 8.3
    assert 0.335e-3 < L_comp < 0.338e-3 and U_mag_comp / U_el_60 > 2.80
    assert 0.702e-3 < L_mean < 0.706e-3 and U_mag_mean / U_el_60 > 5.85
    assert I_ind_lim_comp < 25.0 and I_ind_lim_mean < 12.0
    assert B_eq_comp / B_chichi > 125.0 and B_eq_mean / B_chichi > 330.0


# =============================================================================
# PILLAR 3: 3D HELMHOLTZ CONDUCTIVE PIEZOELECTRICITY & COLE-COLE AUDIT
# =============================================================================
def verify_pillar_3():
    print("\n" + "=" * 78)
    print("PILLAR 3: 3D HELMHOLTZ PIEZOELECTRICITY & PECH-PEREZ / YAMANAKA AUDITS")
    print("=" * 78)

    # Pech-Perez et al. (2026, doi:10.21203/rs.3.rs-10132069/v1) Table 1 exact parameters
    v_PP    = 3000.0
    epsr_PP = 10.0
    chi_PP  = epsr_PP * EPS0
    zeta_PP = MU0
    lam_PP  = 1000.0
    c_PP    = 1.0 / np.sqrt(zeta_PP * chi_PP)
    alpha_PP = (v_PP / c_PP)**2
    f_PP    = v_PP / lam_PP
    w_PP    = 2.0 * np.pi * f_PP

    eta_c_PP   = 2.0 * np.pi / (v_PP * zeta_PP * lam_PP)
    sigma_c_PP = w_PP * chi_PP
    ratio_cut  = sigma_c_PP / eta_c_PP
    assert abs(ratio_cut - alpha_PP) / alpha_PP < 1e-14

    print(f"Theorem 3A (3D Helmholtz Decomposition vs Pech-Perez et al. 2026 Table 1):")
    print(f"  At lambda=1 km, v=3000 m/s (f={f_PP:.1f} Hz), eps_r=10: alpha = v^2/c^2 = {alpha_PP:.5e}")
    print(f"  Pech-Perez Eq. (26) transverse cutoff:  eta_c       = {eta_c_PP:.4f} S/m")
    print(f"  True longitudinal Maxwell cutoff:       sigma_c^||  = {sigma_c_PP:.4e} S/m")
    print(f"  Exact identity sigma_c^|| / eta_c = alpha: rel err  = {abs(ratio_cut - alpha_PP)/alpha_PP:.2e}")

    d11 = 2.31e-12
    f_qtz = 0.30
    eps_gran = 8.0 * EPS0
    d_sig = 10.0e6
    f_hz = 10.0
    w10 = 2.0 * np.pi * f_hz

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
    assert piezo_mylonite_1e4 < 0.05

    # --- 3B. Yamanaka, Matsumoto & Asahara (2016) & Lockner & Byerlee (1985) Dispersive Permittivity Audit ---
    print(f"\nTheorem 3B (Strict dispersive field reduction auditing Yamanaka et al. 2016 Table 1 & Lockner & Byerlee 1985):")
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
            assert np.all(Y_cc > Y_inf)
        w1 = 2.0 * np.pi * 1.0
        eps_c1 = eps_inf + (eps_s - eps_inf) / (1.0 + (1j * w1 * tau_2)**(1.0 - beta))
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

    # --- 4A. Electrokinetic Streaming Potential Ceiling ---
    eps_w = 78.3 * EPS0
    eta_w = 0.8903e-3
    dp_max = 100.0e6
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
        assert dpsi < 800.0

    # --- 4B. Quantitative Solution to Enomoto (2024, Sec. 5, p. 9) Open Rn-222 Budget ---
    Y_RL     = 19.0
    E_alpha  = 5.49 + 6.00 + 7.69
    E_ph_380 = H_PL * C0 / 380.0e-9
    P_per_Bq = Y_RL * E_alpha * E_ph_380

    K_ultra = 1700.0
    K_real  = 6.8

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

    t_half_Rn = 3.8235 * 86400.0
    lam_Rn    = np.log(2.0) / t_half_Rn
    M_Rn      = 0.222
    V_matsu = (2.0 / 3.0) * np.pi * (4000.0**2) * 2500.0
    mass_matsu_dim_ultra = (C_matsu_dim_ultra * V_matsu / lam_Rn) * (M_Rn / N_AVO)
    mass_matsu_read_ultra = (C_matsu_read_ultra * V_matsu / lam_Rn) * (M_Rn / N_AVO)

    P_atm = 101325.0
    n_air_293 = P_atm / (KB * 293.15)
    n_Rn_eno  = 1.35e-6 * n_air_293
    C_Rn_eno  = lam_Rn * n_Rn_eno
    V_kobe_100m = (4.0 / 3.0) * np.pi * (50.0**3)
    A_kobe_eno  = C_Rn_eno * V_kobe_100m
    mass_Rn_eno = (n_Rn_eno * V_kobe_100m) * (M_Rn / N_AVO)
    t_half_Ra = 1600.0 * 365.25 * 86400.0
    spec_act_Ra = (np.log(2.0) / t_half_Ra) * (N_AVO / 0.226025)
    mass_Ra_eno_tons = (A_kobe_eno / spec_act_Ra) / 1000.0
    act_per_km3_granite = 3.0e-6 * 2700.0 * 1.244e7 * 1.0e9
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

    # --- 4C. Fractoluminescence Audit of Kadono et al. (2022) ---
    E_V_gran = 7.4e-9
    L_fault  = 3000.0
    h_offset = 1.0
    A_fault_cm2 = L_fault * h_offset * 1.0e4
    H_cloud  = 100.0
    P_tot_gran = E_V_gran * A_fault_cm2 / 1.0

    I_pt_100m   = P_tot_gran / (4.0 * np.pi * H_cloud**2)
    I_line_ana  = P_tot_gran / (2.0 * np.pi * H_cloud * np.sqrt(L_fault**2 + 4.0 * H_cloud**2))
    I_line_num, _ = integrate.quad(
        lambda x: (P_tot_gran / L_fault) * H_cloud / (4.0 * np.pi * (x**2 + H_cloud**2)**1.5),
        -0.5 * L_fault, 0.5 * L_fault, epsabs=1e-16, epsrel=1e-13
    )
    assert abs(I_line_num - I_line_ana) / I_line_ana < 1e-12
    geom_overest = I_pt_100m / I_line_ana

    V_prime_650 = 6.77e-4
    V_photo_650 = 0.107
    K_scot_650  = 1700.0 * V_prime_650
    K_phot_650  = 683.0  * V_photo_650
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
THERIAULT_65 = [
    # Americas (27 events)
    ("Am",  1, 1988, 1, 1, 0, 0, 0, 0, 0),
    ("Am",  2, 1979, 0, 0, 0, 0, 0, 0, 0),
    ("Am",  3, 1663, 0, 0, 0, 0, 0, 0, 0),
    ("Am",  4, 1727, 1, 1, 0, 0, 0, 0, 0),
    ("Am",  5, 1848, 0, 0, 0, 0, 0, 0, 0),
    ("Am",  6, 1998, 0, 0, 0, 0, 0, 0, 0),
    ("Am",  7, 1916, 0, 0, 0, 0, 0, 0, 0),
    ("Am",  8, 1874, 0, 0, 0, 0, 0, 0, 0),
    ("Am",  9, 1975, 0, 0, 0, 0, 0, 0, 0),
    ("Am", 10, 1886, 1, 1, 0, 0, 0, 0, 0),
    ("Am", 11, 1811, 0, 0, 0, 0, 1, 0, 0),
    ("Am", 12, 1895, 0, 0, 0, 0, 0, 0, 0),
    ("Am", 13, 2003, 1, 0, 0, 0, 0, 0, 0),
    ("Am", 14, 1906, 1, 1, 0, 0, 1, 0, 0),
    ("Am", 15, 1961, 0, 0, 0, 0, 0, 0, 0),
    ("Am", 16, 1872, 1, 1, 0, 0, 1, 0, 0),
    ("Am", 17, 1894, 0, 0, 0, 0, 1, 0, 0),
    ("Am", 18, 1973, 0, 0, 1, 0, 0, 1, 0),
    ("Am", 19, 1907, 0, 0, 0, 0, 0, 0, 0),
    ("Am", 20, 1843, 1, 1, 0, 0, 0, 0, 0),
    ("Am", 21, 1797, 1, 1, 0, 0, 0, 0, 0),
    ("Am", 22, 1766, 1, 1, 0, 0, 0, 0, 0),
    ("Am", 23, 1968, 0, 0, 0, 0, 0, 1, 0),
    ("Am", 24, 2007, 0, 0, 0, 0, 0, 0, 0),
    ("Am", 25, 1861, 0, 0, 0, 0, 0, 0, 0),
    ("Am", 26, 1851, 0, 0, 0, 0, 1, 0, 0),
    ("Am", 27, 1960, 0, 0, 0, 0, 1, 0, 0),
    # Europe (38 events)
    ("Eu",  1, 1996, 0, 0, 0, 0, 0, 0, 0),
    ("Eu",  2, 1966, 0, 0, 0, 0, 0, 0, 0),
    ("Eu",  3, 1769, 0, 0, 0, 0, 0, 0, 0),
    ("Eu",  4, 2008, 0, 0, 0, 0, 0, 1, 0),
    ("Eu",  5, 1992, 0, 0, 0, 0, 0, 0, 0),
    ("Eu",  6, 1755, 0, 0, 0, 0, 0, 0, 0),
    ("Eu",  7, 1756, 0, 0, 0, 0, 0, 0, 0),
    ("Eu",  8, 1737, 0, 0, 0, 0, 0, 0, 0),
    ("Eu",  9, 1843, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 10, 1682, 1, 1, 0, 0, 0, 0, 0),
    ("Eu", 11, 1911, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 12, 1823, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 13, 1876, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 14, 2006, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 15, 1873, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 16, 1848, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 17, 1817, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 18, 1946, 1, 1, 0, 0, 0, 0, 0),
    ("Eu", 19, 1755, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 20, 1887, 1, 0, 0, 0, 0, 0, 0),
    ("Eu", 21, 1832, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 22, 1898, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 23, 1779, 1, 1, 0, 0, 0, 0, 0),
    ("Eu", 24, 1799, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 25, 1873, 1, 1, 0, 0, 0, 0, 0),
    ("Eu", 26, 2009, 1, 1, 0, 0, 0, 0, 0),
    ("Eu", 27, 1461, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 28, 1805, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 29, 1930, 1, 1, 0, 0, 0, 0, 0),
    ("Eu", 30, 1895, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 31, 1810, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 32, 1995, 1, 1, 0, 0, 0, 0, 0),
    ("Eu", 33, 1932, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 34, 1968, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 35, 1940, 1, 0, 0, 0, 0, 0, 1),
    ("Eu", 36, 1977, 0, 0, 0, 0, 0, 0, 1),
    ("Eu", 37, 1759, 0, 0, 0, 0, 0, 0, 0),
    ("Eu", 38, 1931, 0, 0, 0, 0, 0, 0, 0),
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

    f_arc_max = 120.0
    f_fps_min = 500.0
    assert f_fps_min > 4.0 * f_arc_max
    t_S_150km = 150.0e3 / 3500.0
    t_EM_150km = 150.0e3 / C0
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
