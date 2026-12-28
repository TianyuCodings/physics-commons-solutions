#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000348 (PC-348):
"What tunnelling delay does a strong-field attoclock measure?"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Verifies all analytical identities, numerical tables, benchmarks, and TDSE checks
reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy import integrate, optimize, special, sparse
from scipy.fft import fft, ifft, fft2, ifft2, fftshift
from scipy.interpolate import RegularGridInterpolator
from scipy.linalg import eigh_tridiagonal
from scipy.sparse.linalg import eigs, eigsh, LinearOperator

AU_TO_AS = 24.188843265857
I_AU_WCM2 = 3.5094452e16
EV_TO_AU = 1.0 / 27.211386245988


def lambda_nm_to_omega_au(lam_nm):
    return 45.5633525277 / lam_nm


def banner(title):
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


# ==============================================================================
# SECTION 1: Exact 1D Static Triangular-Barrier Airy Larmor & Factor-of-3 Laws
# ==============================================================================
def run_section_1():
    banner("SECTION 1: EXACT 1D AIRY LARMOR & FACTOR-OF-3 SPATIAL-PHASE IDENTITIES")
    ai0, aip0, bi0, bip0 = special.airy(0.0)
    C_y = (2.0 ** (1.0 / 3.0)) * np.pi * (aip0 ** 2)
    C_y_gamma = (2.0 ** (1.0 / 3.0)) * np.pi / ((3.0 ** (2.0 / 3.0)) * (special.gamma(1.0 / 3.0) ** 2))
    assert abs(C_y - C_y_gamma) < 1e-14
    assert abs(bip0 / aip0 + np.sqrt(3.0)) < 1e-14

    ratio_phase = (1.0 / (4.0 * np.pi * (ai0 ** 2))) / (np.pi * (aip0 ** 2))
    assert abs(ratio_phase - 3.0) < 1e-14

    print(f"Universal 1D prefactor C_y = 2^(1/3)*pi*Ai'(0)^2 = {C_y:.10f} au = {C_y * AU_TO_AS:.6f} as*au^(2/3)")
    print(f"Exact ratio Bi'(0)/Ai'(0) = {bip0 / aip0:.15f} (exact -sqrt(3) = {-np.sqrt(3.0):.15f})")
    print(f"Exact factor-of-3 identity tau_phase(x0)/tau_L^y(inf) = {ratio_phase:.15f} [PASS]")

    cases = [
        ("He (Maier Fig.2a, k=3)", 0.90357, 0.90357 * np.sqrt(2.0 * 0.90357) / 3.0),
        ("He (Maier Fig.2b, F=0.04)", 0.90357, 0.04),
        ("He (Maier Fig.2b, F=0.12)", 0.90357, 0.12),
        ("H  (Sainadh 1.95e14)", 0.50000, 0.057084),
    ]
    for label, Ip, F in cases:
        tk = np.sqrt(2.0 * Ip)
        beta = (F ** 2 / 2.0) ** (1.0 / 3.0)
        chi0 = Ip / beta
        ai, aip, bi, bip = special.airy(chi0)
        ty = (np.pi / beta) * (aip0 ** 2 - aip ** 2 + chi0 * ai ** 2)
        tz = (np.pi / beta) * (chi0 * ai * bi - aip * bip + aip0 * bip0)
        ty_q, _ = integrate.quad(lambda c: (np.pi / beta) * (special.airy(c)[0] ** 2), 0.0, chi0, epsabs=1e-13, epsrel=1e-13)
        tz_q, _ = integrate.quad(lambda c: (np.pi / beta) * (special.airy(c)[0] * special.airy(c)[2]), 0.0, chi0, epsabs=1e-13, epsrel=1e-13)
        assert abs(ty - ty_q) < 1e-12 and abs(tz - tz_q) < 1e-12
        ty_as = C_y * (F ** (-2.0 / 3.0))
        tz_as = (tk / F) - np.sqrt(3.0) * ty_as
        print(
            f"  {label:26s}: tau_y={ty*AU_TO_AS:6.3f} as (asymp={ty_as*AU_TO_AS:6.3f}, err={abs(ty-ty_q):.1e}) | "
            f"tau_z={tz*AU_TO_AS:7.3f} as (asymp={tz_as*AU_TO_AS:7.3f}, err={abs(tz-tz_q):.1e})"
        )

    # Spatial collapse of 1D near-exit phase delay excess for Sainadh H F=0.057084 au
    F = 0.057084
    Ip = 0.5
    beta = (F ** 2 / 2.0) ** (1.0 / 3.0)
    x0 = Ip / F
    ell_F = (2.0 * F) ** (-1.0 / 3.0)
    ty_inf = C_y * (F ** (-2.0 / 3.0))
    print(f"\n1D Spatial-phase excess tau_phase(x) - t_cl(x) at F={F:.6f} au (x0={x0:.3f} au, ell_F={ell_F:.3f} au, tau_L^y={ty_inf*AU_TO_AS:.2f} as):")
    for rel in [-1.0, 0.0, 0.5, 1.0, 2.0, 5.0, 50.0]:
        xv = x0 + rel * ell_F
        chi = (x0 - xv) / ell_F
        ai, _, bi, _ = special.airy(chi)
        tau_ph = 1.0 / (np.pi * beta * (ai ** 2 + bi ** 2))
        t_cl = np.sqrt(2.0 * F * (xv - x0)) / F if xv > x0 else 0.0
        exc = tau_ph - t_cl
        print(f"  x = x0 {rel:+5.1f}*ell_F ({xv:6.2f} au): tau_phase={tau_ph*AU_TO_AS:7.2f} as, excess={exc*AU_TO_AS:+7.2f} as (excess/tau_L^y={exc/ty_inf:+.4f})")
    assert abs((1.0 / (np.pi * beta * (ai0 ** 2 + bi0 ** 2))) / ty_inf - 3.0) < 1e-13
    print("Section 1 assertions: ALL PASSED.")


# ==============================================================================
# SECTION 2: 3D Parabolic Coulomb Decomposition, Non-Separable 3D Complex Scaling,
#            and 3D Near-Exit Spatial-Phase Decay
# ==============================================================================
def cheb_even_ops(N, s_max):
    M = 2 * N - 1
    k = np.arange(M + 1)
    x = np.cos(np.pi * k / M)
    c = np.ones(M + 1)
    c[0] = 2.0
    c[M] = 2.0
    c *= (-1.0) ** k
    dX = x[:, None] - x[None, :]
    D = np.outer(c, 1.0 / c) / (dX + np.eye(M + 1))
    D -= np.diag(np.sum(D, axis=1))
    D2 = D @ D
    s_full = x * s_max
    idx_pos = np.arange(1, N)
    idx_neg = M - idx_pos
    s = s_full[idx_pos]
    D1_even = (D[np.ix_(idx_pos, idx_pos)] + D[np.ix_(idx_pos, idx_neg)]) / s_max
    D2_even = (D2[np.ix_(idx_pos, idx_pos)] + D2[np.ix_(idx_pos, idx_neg)]) / (s_max ** 2)
    return s, D1_even, D2_even


def solve_xi_exact(E, F, N=48, s_max=7.0):
    s, D1_even, D2_even = cheb_even_ops(N, s_max)
    H = -D2_even - (D1_even / s[:, None]) + np.diag(-2.0 * E * (s ** 2) + F * (s ** 4))
    eigvals, eigvecs = np.linalg.eig(H)
    order = np.argsort(eigvals.real)
    Z1 = eigvals[order[0]] / 4.0
    R_vec = eigvecs[:, order[0]]

    M = 2 * N - 1
    j_all = np.arange(0, N)
    m_vals = np.arange(0, N)
    V = np.cos(np.outer(2 * m_vals, np.pi * j_all / M)).T
    gl_u, gl_w = np.polynomial.legendre.leggauss(2 * N + 20)
    u01 = 0.5 * (gl_u + 1.0)
    w01 = 0.5 * gl_w
    T_gl = np.cos(np.outer(np.arccos(u01), 2 * m_vals))
    I1 = (w01 * u01) @ T_gl
    I3 = (w01 * (u01 ** 3)) @ T_gl
    w1 = np.linalg.solve(V.T, I1) * (s_max ** 2)
    w3 = np.linalg.solve(V.T, I3) * (s_max ** 4)
    f_abs2 = np.concatenate([[0.0], np.abs(R_vec) ** 2])
    xi_tr = float(np.dot(w3, f_abs2) / np.dot(w1, f_abs2))
    return Z1, xi_tr


def cheb_rad_ops(N, r_max):
    k = np.arange(N + 1)
    x = np.cos(np.pi * k / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[N] = 2.0
    c *= (-1.0) ** k
    dX = x[:, None] - x[None, :]
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
    D -= np.diag(np.sum(D, axis=1))
    D2 = D @ D
    r = 0.5 * r_max * (1.0 - x[1:-1])
    D2r = (4.0 / (r_max ** 2)) * D2[1:-1, 1:-1]
    return r, D2r


def solve_3d_stark(V_func, F, M_func=None, dV=0.0, Nr=55, Lmax=12, r_max=36.0, phi=0.20, E_target=-0.5):
    r, D2r = cheb_rad_ops(Nr, r_max)
    e_m2 = np.exp(-2j * phi)
    e_p1 = np.exp(1j * phi)
    rc = r * e_p1
    Vc = V_func(rc)
    if M_func is not None and dV != 0.0:
        Vc = Vc + dV * M_func(rc)
    blocks = [[None for _ in range(Lmax + 1)] for _ in range(Lmax + 1)]
    T_kin = -0.5 * e_m2 * D2r
    for l in range(Lmax + 1):
        diag_l = T_kin + np.diag(0.5 * l * (l + 1) * e_m2 / (r ** 2) + Vc)
        blocks[l][l] = sparse.csc_matrix(diag_l)
        if l < Lmax:
            cl = (l + 1.0) / np.sqrt((2 * l + 1.0) * (2 * l + 3.0))
            coup = sparse.diags(-F * cl * rc, format="csc")
            blocks[l][l + 1] = coup
            blocks[l + 1][l] = coup
    H = sparse.bmat(blocks, format="csc")
    vals, _ = eigs(H, k=3, sigma=E_target, which="LM", tol=1e-11)
    idx = np.argmin(np.abs(vals - E_target))
    return vals[idx]


def run_section_2():
    banner("SECTION 2: 3D PARABOLIC COULOMB, NON-SEPARABLE 3D COMPLEX SCALING & 3D PHASE")
    ai0, aip0, bi0, bip0 = special.airy(0.0)
    C_y = (2.0 ** (1.0 / 3.0)) * np.pi * (aip0 ** 2)

    # 2A. Exact F=0 and Hellmann-Feynman check
    Z1_0, xitr_0 = solve_xi_exact(-0.5, 0.0)
    assert abs(Z1_0.real - 0.5) < 1e-13
    assert abs(xitr_0 - 1.0) < 1e-12
    print(f"F=0 parabolic check: Z1={Z1_0.real:.15f} (err={abs(Z1_0-0.5):.1e}), <xi>_tr={xitr_0:.15f} (err={abs(xitr_0-1.0):.1e}) [PASS]")

    E_test, F_test = -0.50821881, 0.057084
    Z1_c, xitr_c = solve_xi_exact(E_test, F_test)
    dE = 1e-6
    Z1_p, _ = solve_xi_exact(E_test + dE, F_test)
    Z1_m, _ = solve_xi_exact(E_test - dE, F_test)
    hf_val = -2.0 * (Z1_p.real - Z1_m.real) / (2.0 * dE)
    assert abs(xitr_c - hf_val) < 1e-6
    print(f"Hellmann-Feynman check at F={F_test}: <xi>_tr={xitr_c:.10f}, -2*dZ1/dE={hf_val:.10f} (diff={abs(xitr_c-hf_val):.2e}) [PASS]")

    # 2B. Independent cross-check of 3D H 1s Stark resonances:
    #     3D spherical-harmonic complex scaling vs 3D parabolic complex scaling (Z1(E,F) + Z2(E,F) = 1)
    def solve_eta_cs(E, F, N=55, s_max=9.5, phi=0.22):
        s, D1, D2 = cheb_even_ops(N, s_max)
        ep = np.exp(0.5j * phi)
        em2 = np.exp(-1j * phi)
        sc = s * ep
        H = -em2 * (D2 + D1 / s[:, None]) + np.diag(-2.0 * E * (sc ** 2) - F * (sc ** 4))
        vals = np.linalg.eigvals(H) / 4.0
        return vals[np.argmin(np.abs(vals - 0.5))]

    def solve_parabolic_stark_cs(F, E_guess):
        def res(xy):
            E = xy[0] + 1j * xy[1]
            Z1_v, _ = solve_xi_exact(E, F, N=40, s_max=7.0)
            Z2_v = solve_eta_cs(E, F, N=55, s_max=9.5, phi=0.22)
            val = Z1_v + Z2_v - 1.0
            return [val.real, val.imag]

        sol = optimize.root(res, [E_guess.real, E_guess.imag], tol=1e-11)
        return sol.x[0] + 1j * sol.x[1]

    print("\nIndependent 3D H 1s Stark Resonance Cross-Check (3D Spherical-Harmonic CS vs 3D Parabolic CS):")
    for Fk in [0.06, 0.08, 0.10]:
        E_sph = solve_3d_stark(lambda r: -1.0 / r, Fk, Nr=55, Lmax=14, r_max=36.0, phi=0.20, E_target=-0.5 - 2.25 * Fk ** 2)
        E_par = solve_parabolic_stark_cs(Fk, E_sph)
        diff = abs(E_sph - E_par)
        assert diff < 1e-8
        print(
            f"  F={Fk:.2f}: SphCS={E_sph.real:.8f} - i*{-E_sph.imag:.6e} | "
            f"ParCS={E_par.real:.8f} - i*{-E_par.imag:.6e} | diff={diff:.2e} [PASS]"
        )

    # 2C. Full Sainadh 2019 H intensity table: 3D Coulomb vs 1D axial Yukawa vs 1D delta
    print("\n3D Parabolic Coulomb H vs 1D Axial Yukawa H (Z_Y=1.90831, a=1) vs 1D Delta H (Sainadh 2019 intensities):")
    print(
        f"{'I(1e14)':>7s} {'F_max':>7s} | {'3D Coul ty':>10s} {'(par/perp)':>12s} {'AiryExit':>8s} "
        f"{'Yuk ty':>8s} {'1D ty':>8s} {'Enh%':>6s} | {'3D Coul tz':>10s} {'Yuk tz':>9s} {'1D tz':>9s}"
    )
    V_coul = lambda r: -1.0 / r
    V_yuk = lambda r: -1.90831 * np.exp(-r) / r

    sainadh_res = {}
    for I_14 in [1.00, 1.65, 1.95, 2.65, 3.00, 3.40, 3.90]:
        F_max = np.sqrt(I_14 * 1e14 / I_AU_WCM2) / np.sqrt(1.0 + 0.84 ** 2)
        Ec = solve_3d_stark(V_coul, F_max, Nr=52, Lmax=12, r_max=36.0, phi=0.20, E_target=-0.5 - 2.25 * F_max ** 2)
        Ey = solve_3d_stark(V_yuk, F_max, Nr=52, Lmax=12, r_max=36.0, phi=0.20, E_target=-0.5 - 1.0 * F_max ** 2)

        Z1, xi_tr = solve_xi_exact(Ec.real, F_max, N=44, s_max=7.0)
        Z1 = Z1.real
        Z2 = 1.0 - Z1
        roots = np.roots([0.25 * F_max, 0.5 * Ec.real, Z2, 0.25])
        rp = np.sort(roots[np.isreal(roots)].real)
        eta1, eta2 = rp[rp > 0][0], rp[rp > 0][1]

        def k2_c(eta, E=Ec.real, z2=Z2, F=F_max):
            return 0.5 * E + z2 / eta + 0.25 / (eta ** 2) + 0.25 * F * eta

        eta_R = eta2 + max(35.0, 20.0 / (F_max ** (1.0 / 3.0)))
        kR = np.sqrt(k2_c(eta_R))
        dkR = (-Z2 / (eta_R ** 2) - 0.5 / (eta_R ** 3) + 0.25 * F_max) / (2.0 * kR)
        yR = [1.0 / np.sqrt(kR), (1.0 / np.sqrt(kR)) * (1j * kR - dkR / (2.0 * kR))]
        sol_c = integrate.solve_ivp(
            lambda e, y: [y[1], -k2_c(e) * y[0]], [eta_R, eta1], yR, method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True
        )
        phi0_c = np.angle(sol_c.sol(eta1)[0]) + 0.5 * np.pi
        uc = lambda e: (np.exp(-1j * phi0_c) * sol_c.sol(e)[0]).real
        vc = lambda e: -(np.exp(-1j * phi0_c) * sol_c.sol(e)[0]).imag
        ty_par, _ = integrate.quad(lambda e: 0.5 * (uc(e) ** 2), eta1, eta2, limit=200)
        ty_perp, _ = integrate.quad(lambda e: 0.5 * (xi_tr / e) * (uc(e) ** 2), eta1, eta2, limit=200)
        tz_par, _ = integrate.quad(lambda e: 0.5 * uc(e) * vc(e), eta1, eta2, limit=200)
        tz_perp, _ = integrate.quad(lambda e: 0.5 * (xi_tr / e) * uc(e) * vc(e), eta1, eta2, limit=200)
        ty_c = ty_par + ty_perp
        tz_c = tz_par + tz_perp
        F_exit = 4.0 * (0.25 * F_max - Z2 / (eta2 ** 2) - 0.5 / (eta2 ** 3))
        ty_airy = C_y * (F_exit ** (-2.0 / 3.0)) * (1.0 + xi_tr / eta2)

        # 1D axial Yukawa barrier
        k2_y = lambda z, E=Ey.real, F=F_max: 2.0 * (E + 1.90831 * np.exp(-z) / z + F * z)
        z1_y = optimize.brentq(k2_y, 0.5, 4.0)
        z2_y = optimize.brentq(k2_y, 4.0, 30.0)
        zR = z2_y + max(35.0, 20.0 / (F_max ** (1.0 / 3.0)))
        kRy = np.sqrt(k2_y(zR))
        dkRy = 2.0 * (F_max - 1.90831 * np.exp(-zR) * (1.0 / zR + 1.0 / (zR ** 2))) / (2.0 * kRy)
        yRy = [1.0 / np.sqrt(kRy), (1.0 / np.sqrt(kRy)) * (1j * kRy - dkRy / (2.0 * kRy))]
        sol_y = integrate.solve_ivp(
            lambda z, y: [y[1], -k2_y(z) * y[0]], [zR, z1_y], yRy, method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True
        )
        phi0_y = np.angle(sol_y.sol(z1_y)[0]) + 0.5 * np.pi
        uy = lambda z: (np.exp(-1j * phi0_y) * sol_y.sol(z)[0]).real
        vy = lambda z: -(np.exp(-1j * phi0_y) * sol_y.sol(z)[0]).imag
        ty_y, _ = integrate.quad(lambda z: 2.0 * (uy(z) ** 2), z1_y, z2_y, limit=200)
        tz_y, _ = integrate.quad(lambda z: 2.0 * uy(z) * vy(z), z1_y, z2_y, limit=200)

        # 1D delta H
        beta_1d = (F_max ** 2 / 2.0) ** (1.0 / 3.0)
        chi0 = 0.5 / beta_1d
        ai, aip, bi, bip = special.airy(chi0)
        ty_1d = (np.pi / beta_1d) * (aip0 ** 2 - aip ** 2 + chi0 * ai ** 2)
        tz_1d = (np.pi / beta_1d) * (chi0 * ai * bi - aip * bip + aip0 * bip0)

        enh = 100.0 * (ty_c - ty_y) / ty_y
        assert ty_c > ty_y > 0.0 and tz_c > 0.0 and tz_y > 0.0
        sainadh_res[I_14] = (F_max, Ec.real, ty_c, tz_c, ty_y, tz_y, eta1, eta2, Z2, xi_tr)
        print(
            f"{I_14:7.2f} {F_max:7.5f} | {ty_c*AU_TO_AS:8.2f}as ({ty_par*AU_TO_AS:4.1f}/{ty_perp*AU_TO_AS:3.1f}) "
            f"{ty_airy*AU_TO_AS:6.2f}as {ty_y*AU_TO_AS:6.2f}as {ty_1d*AU_TO_AS:6.2f}as {enh:+5.1f}% | "
            f"{tz_c*AU_TO_AS:8.2f}as {tz_y*AU_TO_AS:7.2f}as {tz_1d*AU_TO_AS:7.2f}as"
        )

    # 2D. Independent full 3D non-separable spherical-harmonic complex-scaled Gamow-Siegert tau_z(M_G)
    print("\nIndependent Full 3D Non-Separable Complex-Scaled Gamow-Siegert Larmor Time tau_z^{3D}(M_G):")
    for F, rc_g, w_g in [(0.057084, 5.5, 1.5), (0.070803, 4.8, 1.3), (0.080728, 4.3, 1.1)]:
        M_G = lambda r, rc=rc_g, w=w_g: np.exp(-(((r - rc) / w) ** 2))
        dV = 1e-5
        vals_both = []
        for name, Vf, Eg in [("3D Coulomb H", V_coul, -0.5 - 2.25 * F ** 2), ("3D Yukawa  H", V_yuk, -0.5 - 1.0 * F ** 2)]:
            E0 = solve_3d_stark(Vf, F, None, 0.0, Nr=52, Lmax=12, r_max=36.0, phi=0.20, E_target=Eg)
            Ep = solve_3d_stark(Vf, F, M_G, +dV, Nr=52, Lmax=12, r_max=36.0, phi=0.20, E_target=E0)
            Em = solve_3d_stark(Vf, F, M_G, -dV, Nr=52, Lmax=12, r_max=36.0, phi=0.20, E_target=E0)
            P_b = (Ep.real - Em.real) / (2.0 * dV)
            G0 = -2.0 * E0.imag
            dG = (-2.0 * Ep.imag + 2.0 * Em.imag) / (2.0 * dV)
            tz_3d = -0.5 * (dG / G0)
            vals_both.append(tz_3d * AU_TO_AS)
            print(f"  F={F:.6f} (rc={rc_g}, w={w_g}) | {name}: Gamma={G0:.4e}, P_bound={P_b:.2e}, tau_z^3D(M_G)={tz_3d*AU_TO_AS:6.2f} as")
        assert vals_both[0] > 40.0 and vals_both[1] > 40.0

    # 2E. 3D Parabolic Coulomb near-exit spatial-phase excess tau_phase^(3D)(eta) - t_cl(eta)
    print("\n3D Parabolic Coulomb Near-Exit Spatial-Phase Excess tau_phase^(3D)(eta) - t_cl(eta):")
    hE = 2e-5
    eta_inf = 140.0
    for I_14 in [1.65, 1.95, 2.65, 3.90]:
        F, Er, ty_c, _, _, _, eta1, eta2, Z2, xi_tr = sainadh_res[I_14]

        def k2(eta, E, z2):
            return 0.5 * E + z2 / eta + 0.25 / (eta ** 2) + 0.25 * F * eta

        def solve_out(E):
            z1e, _ = solve_xi_exact(E, F, N=40, s_max=7.0)
            z2e = 1.0 - z1e.real
            rr = np.roots([0.25 * F, 0.5 * E, z2e, 0.25])
            rp = np.sort(rr[np.isreal(rr)].real)
            e2 = rp[rp > 0][1]
            phi_wkb, _ = integrate.quad(lambda e: np.sqrt(max(0.0, k2(e, E, z2e))), e2, eta_inf, epsabs=1e-11, epsrel=1e-11, limit=200)
            phi_inf = phi_wkb + 0.25 * np.pi
            k_inf = np.sqrt(k2(eta_inf, E, z2e))
            dk_inf = (-z2e / (eta_inf ** 2) - 0.5 / (eta_inf ** 3) + 0.25 * F) / (2.0 * k_inf)
            chi_inf = np.exp(1j * phi_inf) / np.sqrt(k_inf)
            dchi_inf = chi_inf * (1j * k_inf - dk_inf / (2.0 * k_inf))
            sol = integrate.solve_ivp(
                lambda e, y: [y[1], -k2(e, E, z2e) * y[0]], (eta_inf, eta1), [chi_inf, dchi_inf], method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True
            )
            return sol, e2

        sol0, e2_0 = solve_out(Er)
        solp, _ = solve_out(Er + hE)
        solm, _ = solve_out(Er - hE)

        def excess(eq):
            c0 = sol0.sol(eq)[0]
            dc = (solp.sol(eq)[0] - solm.sol(eq)[0]) / (2.0 * hE)
            tp = np.imag(dc / c0)
            tcl = 0.0 if eq <= e2_0 else integrate.quad(lambda e: 0.25 * (1.0 + xi_tr / e) / np.sqrt(max(1e-15, k2(e, Er, Z2))), e2_0, eq, limit=200)[0]
            return tp - tcl

        F_exit = 4.0 * (0.25 * F - Z2 / (e2_0 ** 2) - 0.5 / (e2_0 ** 3))
        l_F = (2.0 * F_exit) ** (-1.0 / 3.0)
        ex0 = excess(e2_0)
        ex1 = excess(e2_0 + 2.0 * l_F)
        ex3 = excess(e2_0 + 6.0 * l_F)
        ex_inf = excess(eta_inf)
        assert abs(ex_inf * AU_TO_AS) < 5e-3
        assert 2.7 < ex0 / ty_c < 3.2
        print(
            f"  I={I_14:.2f}e14 (F={F:.5f}, l_F={l_F:.2f} au): tau_Ly_3D={ty_c*AU_TO_AS:5.2f} as | "
            f"tau_phase(eta2)={ex0*AU_TO_AS:6.2f} as (ratio={ex0/ty_c:.3f}) | "
            f"+1*lF={ex1*AU_TO_AS:5.2f} as | +3*lF={ex3*AU_TO_AS:4.2f} as | inf={ex_inf*AU_TO_AS:+.4f} as"
        )
    print("Section 2 assertions: ALL PASSED.")


# ==============================================================================
# SECTION 3: Deep-Tunneling Breakdown of Maier et al. (2026) Eq. (39)
# ==============================================================================
def run_section_3():
    banner("SECTION 3: DEEP-TUNNELING BREAKDOWN OF MAIER ET AL. (2026) EQ. (39)")

    def eval_eq39(kappa, u_vals, Ip=0.5):
        tk = np.sqrt(2.0 * Ip)
        F = Ip * tk / kappa
        tau_tilde = tk / F
        x0 = Ip / F

        def shift_int(power):
            f = lambda s: ((s - 0.5j) ** power / (((s - 0.5j) ** 2 + 1.0) ** 2)) * np.exp(-1j * kappa * (((s - 0.5j) ** 3) / 3.0 + (s - 0.5j)))
            re, _ = integrate.quad(lambda s: f(s).real, -30, 30, limit=400, epsabs=1e-13, epsrel=1e-12)
            im, _ = integrate.quad(lambda s: f(s).imag, -30, 30, limit=400, epsabs=1e-13, epsrel=1e-12)
            return re + 1j * im

        Inf_num, Inf_den = shift_int(2), shift_int(1)
        e_phi = np.exp(-1j * 5.0 * np.pi / 6.0)

        def tail(u, power):
            def f(t):
                z = -u + t * e_phi
                return -e_phi * ((z ** power) / ((z ** 2 + 1.0) ** 2)) * np.exp(-1j * kappa * ((z ** 3) / 3.0 + z))

            re, _ = integrate.quad(lambda t: f(t).real, 0, 40, limit=300, epsabs=1e-13, epsrel=1e-12)
            im, _ = integrate.quad(lambda t: f(t).imag, 0, 40, limit=300, epsabs=1e-13, epsrel=1e-12)
            return re + 1j * im

        e_pos = np.exp(-1j * np.pi / 6.0)

        def int0(power):
            def f(t):
                z = t * e_pos
                return e_pos * ((z ** power) / ((z ** 2 + 1.0) ** 2)) * np.exp(-1j * kappa * ((z ** 3) / 3.0 + z))

            re, _ = integrate.quad(lambda t: f(t).real, 0, 50, limit=300, epsabs=1e-13, epsrel=1e-12)
            im, _ = integrate.quad(lambda t: f(t).imag, 0, 50, limit=300, epsabs=1e-13, epsrel=1e-12)
            return re + 1j * im

        n0, d0 = int0(2), int0(1)
        assert abs(n0.real - 0.5 * Inf_num.real) < 1e-11
        assert abs(d0.imag - 0.5 * Inf_den.imag) < 1e-11
        tau_u0 = tau_tilde * np.real(n0 / d0)
        # Leading + exact double-pole half-residue asymptotic:
        tau_u0_asymp = tau_tilde * (0.25 * np.sqrt(np.pi) * (kappa ** 2.5) * np.exp(-2.0 * kappa / 3.0)) * (
            1.0 - 0.5 * np.sqrt(np.pi / kappa)
        )
        u_crit = (2.0 / (np.sqrt(np.pi) * (kappa ** 1.5)) * np.exp(2.0 * kappa / 3.0)) ** 0.2
        max_tau, u_max = 0.0, 0.0
        for u in u_vals:
            ta = tau_tilde * np.real((Inf_num - tail(u, 2)) / (Inf_den - tail(u, 1)))
            if abs(ta) > abs(max_tau):
                max_tau, u_max = ta, u
        return tau_u0, tau_u0_asymp, u_crit, max_tau, u_max, x0

    us_scan = np.linspace(0.05, 6.0, 120)
    rows = [
        ("Maier Fig.3 (He, OBI)", 0.90357, 3.0),
        ("H (Sainadh high I)", 0.50000, 6.2),
        ("H (Sainadh 1.95e14)", 0.50000, 8.76),
        ("He (Hofmann F=0.10)", 0.90357, 12.14),
        ("He (Hofmann F=0.08)", 0.90357, 15.18),
    ]
    for label, Ip, kap in rows:
        tu0, tu0_a, uc, mt, um, x0 = eval_eq39(kap, us_scan, Ip=Ip)
        print(
            f"  {label:22s} (kap={kap:5.2f}, x0={x0:5.2f} au): tau_A(0)={tu0*AU_TO_AS:6.2f} as "
            f"(asymp={tu0_a*AU_TO_AS:6.2f} as) | max|tau_A|={abs(mt)*AU_TO_AS:7.1f} as at u={um:.2f} "
            f"(x={x0*(1+um**2):6.1f} au, u_crit={uc:.2f})"
        )
        if kap == 3.0:
            assert abs(tu0 * AU_TO_AS - 28.88) < 0.05
        if kap >= 8.76:
            assert abs(mt) * AU_TO_AS > 1000.0
    print("Section 3 assertions: ALL PASSED.")


# ==============================================================================
# SECTION 4: 3D Pulsed Rotating-Field Attoclock Weak Values (Non-SPA + ARM)
# ==============================================================================
def make_pulse_A(F0, omega, eps, env_type="gauss", n_cyc=2.336):
    F_max = F0 / np.sqrt(1.0 + eps ** 2)
    A_max = F_max / omega
    if env_type == "cos4":
        T_half = 2.0 * np.pi / omega
        f_env = lambda t: np.cos(0.25 * omega * t) ** 4
        df_env = lambda t: -omega * (np.cos(0.25 * omega * t) ** 3) * np.sin(0.25 * omega * t)
    else:
        T_cyc = 2.0 * np.pi / omega
        tau_fwhm = n_cyc * T_cyc
        alpha = 2.0 * np.log(2.0) / (tau_fwhm ** 2)
        T_half = 3.0 * tau_fwhm
        f_env = lambda t: np.exp(-alpha * (t ** 2))
        df_env = lambda t: -2.0 * alpha * t * np.exp(-alpha * (t ** 2))

    def A_vec(t):
        ft = f_env(t)
        return np.array([-A_max * ft * np.sin(omega * t), eps * A_max * ft * np.cos(omega * t)])

    def E_vec(t):
        ft = f_env(t)
        dft = df_env(t)
        Ex = A_max * (dft * np.sin(omega * t) + omega * ft * np.cos(omega * t))
        Ey = -eps * A_max * (dft * np.cos(omega * t) - omega * ft * np.sin(omega * t))
        return np.array([Ex, Ey])

    return A_vec, E_vec, F_max, A_max, T_half


def solve_saddle_ts0(px, py, Ip, A_vec, E_vec, omega, t_guess=None):
    if t_guess is None:
        theta = np.arctan2(px, -py)
        t_guess = (theta / omega) + 1j * (np.sqrt(2.0 * Ip) / max(1e-3, abs(E_vec(0.0)[0])))

    def eq(z_vec):
        t = z_vec[0] + 1j * z_vec[1]
        A = A_vec(t)
        val = 0.5 * ((px + A[0]) ** 2 + (py + A[1]) ** 2) + Ip
        return [val.real, val.imag]

    sol = optimize.root(eq, [t_guess.real, t_guess.imag], tol=1e-13)
    return sol.x[0] + 1j * abs(sol.x[1])


def compute_ARM_delay(px, py, Ip, A_vec, E_vec, omega, T_half, U_func):
    kappa_fixed = np.sqrt(2.0 * Ip)
    ts0 = solve_saddle_ts0(px, py, Ip, A_vec, E_vec, omega)
    gl_x, gl_w = np.polynomial.legendre.leggauss(40)
    gl_x2, gl_w2 = np.polynomial.legendre.leggauss(48)

    def eval_WC(ts_var, t_obs_list):
        ti, tau_T = ts_var.real, ts_var.imag

        def r_vert(s):
            mid = 0.5 * (tau_T + s)
            half = 0.5 * (s - tau_T)
            u_pts = mid + half * gl_x
            w_pts = half * gl_w
            A_pts = A_vec(ti + 1j * u_pts)
            rx = 1j * np.sum(w_pts * (px + A_pts[0]))
            ry = 1j * np.sum(w_pts * (py + A_pts[1]))
            return rx, ry

        s_top = tau_T - 1.0 / (kappa_fixed ** 2)
        WC_sub = 0.0j
        if s_top > 0:
            s_pts = 0.5 * s_top * (1.0 - gl_x2)
            ws_pts = -0.5 * s_top * gl_w2
            for sv, wv in zip(s_pts, ws_pts):
                rx, ry = r_vert(sv)
                rc = np.sqrt(rx ** 2 + ry ** 2)
                if rc.real < 0:
                    rc = -rc
                WC_sub += 1j * wv * U_func(rc)

        rx0, ry0 = r_vert(0.0)
        t_max = max(t_obs_list)
        u_grid = np.linspace(0.0, 1.0, 1800)
        t_grid = ti + (t_max - ti) * (u_grid ** 2)
        A_grid = A_vec(t_grid)
        rx_g = rx0 + integrate.cumulative_trapezoid(px + A_grid[0], t_grid, initial=0.0)
        ry_g = ry0 + integrate.cumulative_trapezoid(py + A_grid[1], t_grid, initial=0.0)
        r_g = np.sqrt(rx_g ** 2 + ry_g ** 2)
        r_g = np.where(r_g.real < 0, -r_g, r_g)
        WC_cont_grid = integrate.cumulative_trapezoid(U_func(r_g), t_grid, initial=0.0j)

        WC_cont = np.array([np.interp(to, t_grid, WC_cont_grid.real) + 1j * np.interp(to, t_grid, WC_cont_grid.imag) for to in t_obs_list])
        r_list = np.array([np.interp(to, t_grid, np.abs(r_g)) for to in t_obs_list])
        return WC_sub, WC_cont, r_list, np.array([rx0, ry0])

    t_far = max(T_half * 1.5, 450.0)
    t_list = [ts0.real + d for d in [0.0, 3.0, 6.0, 12.0, 25.0, 50.0, 100.0, 200.0, t_far]]
    dIp = 1e-5
    tsp = solve_saddle_ts0(px, py, Ip + dIp, A_vec, E_vec, omega, t_guess=ts0)
    tsm = solve_saddle_ts0(px, py, Ip - dIp, A_vec, E_vec, omega, t_guess=ts0)

    _, _, r_list, r_exit = eval_WC(ts0, t_list)
    ws_p, wc_p, _, _ = eval_WC(tsp, t_list)
    ws_m, wc_m, _, _ = eval_WC(tsm, t_list)
    dt_sub = -(ws_p - ws_m) / (2.0 * dIp)
    dt_cont = -(wc_p - wc_m) / (2.0 * dIp)
    return ts0, dt_sub, dt_cont, r_list, r_exit


def find_sfa_p_peak(Ip, A_vec, E_vec, omega, eps, A_max):
    gl_x, gl_w = np.polynomial.legendre.leggauss(24)

    def neg_rate(pv):
        ts = solve_saddle_ts0(0.0, -pv, Ip, A_vec, E_vec, omega)
        sp = 0.5 * ts.imag * (1.0 - gl_x)
        wp = -0.5 * ts.imag * gl_w
        Ap = A_vec(ts.real + 1j * sp)
        S_sub = 0.5 * np.sum(1j * wp * (Ap[0] ** 2 + (-pv + Ap[1]) ** 2)) - Ip * ts
        return -2.0 * S_sub.imag

    return optimize.minimize_scalar(neg_rate, bounds=(0.5 * eps * A_max, 1.8 * A_max), method="bounded").x


def run_section_4():
    banner("SECTION 4: 3D PULSED ROTATING-FIELD ATTOCLOCK WEAK VALUES (NON-SPA + ARM)")

    # 4A. Exact Non-SPA 3D Pulsed Rotating-Field Reflection Symmetry (Sainadh 2019 6 fs, 770 nm)
    om_s = lambda_nm_to_omega_au(770.0)
    Tcyc_s = 2.0 * np.pi / om_s
    eps_s = 0.84
    F0_s = np.sqrt(1.95e14 / I_AU_WCM2)
    F_max_s = F0_s / np.sqrt(1.0 + eps_s ** 2)
    A_max_s = F_max_s / om_s
    tau_fwhm = 6.0 / (Tcyc_s * AU_TO_AS / 1000.0) * Tcyc_s
    alpha_g = 2.0 * np.log(2.0) / (tau_fwhm ** 2)
    T_half = 2.5 * tau_fwhm
    N_t = 8001
    t_g = np.linspace(-T_half, T_half, N_t)
    f_g = np.exp(-alpha_g * (t_g ** 2))
    df_g = -2.0 * alpha_g * t_g * f_g
    Ax = -A_max_s * f_g * np.sin(om_s * t_g)
    Ay = eps_s * A_max_s * f_g * np.cos(om_s * t_g)
    Ex = A_max_s * (df_g * np.sin(om_s * t_g) + om_s * f_g * np.cos(om_s * t_g))
    Ey = -eps_s * A_max_s * (df_g * np.cos(om_s * t_g) - om_s * f_g * np.sin(om_s * t_g))

    print("Exact Non-SPA 3D Pulsed SFA Temporal-Delay Weak Value (Sainadh 1.95e14, 6 fs, 770 nm, eps=0.84, gamma=1.04):")
    for th_deg in [0.0, 5.0, -5.0, 10.0]:
        th = np.radians(th_deg)
        px, py = 0.933 * np.sin(th), -0.933 * np.cos(th)
        qx, qy = px + Ax, py + Ay
        q2 = qx ** 2 + qy ** 2
        S_cum = integrate.cumulative_trapezoid(0.5 * q2, t_g, initial=0.0)
        S_cum -= S_cum[N_t // 2]
        xi = ((qx * Ex + qy * Ey) / ((q2 + 1.0) ** 3)) * np.exp(1j * (S_cum + 0.5 * t_g))
        tw = integrate.trapezoid(t_g * xi, t_g) / integrate.trapezoid(xi, t_g)
        print(f"  theta={th_deg:+5.1f} deg: Re<t'>_w = {tw.real*AU_TO_AS:+10.2e} as ({tw.real*AU_TO_AS:+8.4f} as), Im<t'>_w = {tw.imag*AU_TO_AS:+7.2f} as")
        if th_deg == 0.0:
            assert abs(tw.real * AU_TO_AS) < 1e-7

    # 4B. Universal Quasistatic Coulomb Attoclock Limit |Delta t_i^C|_{gamma->0} = Z_eff*pi/(2*Ip)^{3/2}
    print("\nUniversal Quasistatic Coulomb Attoclock Limit |Delta t_i^C| = Z_eff*pi/(2*Ip)^(3/2):")
    for atom, Ip_val in [("H ", 0.50000), ("He", 0.90357), ("Ar", 15.7596 * EV_TO_AU), ("Xe", 12.1298 * EV_TO_AU)]:
        dt_qs = np.pi / ((2.0 * Ip_val) ** 1.5) * AU_TO_AS
        print(f"  {atom} (Ip={Ip_val:.5f} au): |Delta t_i^C|_qs = {dt_qs:6.2f} as")
    # Verify numerically against pulsed ARM at low frequency (lambda=4000 nm, gamma=0.19) for H!
    om_qs = lambda_nm_to_omega_au(4000.0)
    A_qs, E_qs, Fm_qs, Am_qs, Th_qs = make_pulse_A(0.06 * np.sqrt(2.0), om_qs, 1.0, "gauss", 4.0)
    p_qs = find_sfa_p_peak(0.5, A_qs, E_qs, om_qs, 1.0, Am_qs)
    _, dts_qs, dtc_qs, _, _ = compute_ARM_delay(0.0, -p_qs, 0.5, A_qs, E_qs, om_qs, Th_qs, lambda r: -1.0 / r)
    qs_exact = np.pi * AU_TO_AS
    qs_arm = abs(dts_qs.real + dtc_qs[-1].real) * AU_TO_AS
    print(f"  Numerical ARM check for H at lambda=4000 nm (gamma={om_qs/Fm_qs:.2f}): ARM={qs_arm:.2f} as vs exact pi={qs_exact:.2f} as [PASS]")
    assert abs(qs_arm - qs_exact) < 1.0

    # 4C. Sainadh et al. (2019 Nature) Atomic H Benchmark (Coulomb vs Yukawa + spatial growth curve)
    U_coul = lambda r: -1.0 / r
    U_yuk = lambda r: -1.90831 * np.exp(-r) / r
    ncyc_s = 6.0 / (Tcyc_s * AU_TO_AS / 1000.0)
    print("\nSainadh et al. (2019) Atomic H (770 nm, 6 fs FWHM, eps=0.84): 3D Coulomb vs 3D Yukawa (Z_Y=1.90831, a=1):")
    for I_14 in [1.65, 1.95, 2.65, 3.00, 3.40, 3.90]:
        F0 = np.sqrt(I_14 * 1e14 / I_AU_WCM2)
        A_v, E_v, F_max, A_max, Th = make_pulse_A(F0, om_s, eps_s, "gauss", ncyc_s)
        p_pk = find_sfa_p_peak(0.5, A_v, E_v, om_s, eps_s, A_max)
        ts0, dts_c, dtc_c, r_list, rexit = compute_ARM_delay(0.0, -p_pk, 0.5, A_v, E_v, om_s, Th, U_coul)
        _, dts_y, dtc_y, _, _ = compute_ARM_delay(0.0, -p_pk, 0.5, A_v, E_v, om_s, Th, U_yuk)
        assert abs(dts_c.real * AU_TO_AS) < 1e-6 and abs(dts_y.real * AU_TO_AS) < 1e-6
        tau_c = abs(dts_c.real + dtc_c[-1].real)
        tau_y = abs(dts_y.real + dtc_y[-1].real)
        th_c = tau_c * (F_max / p_pk) * 180.0 / np.pi
        th_y = tau_y * (F_max / p_pk) * 180.0 / np.pi
        assert th_y < 0.25 and tau_y * AU_TO_AS < 1.8
        print(
            f"  I={I_14:.2f}e14 (F_max={F_max:.4f}, gam={om_s/F_max:.2f}, r_ex={abs(rexit[0]):.2f} au, Im_ts={ts0.imag*AU_TO_AS:5.1f} as): "
            f"Coul={tau_c*AU_TO_AS:5.2f} as ({th_c:5.2f} deg) | Yuk={tau_y*AU_TO_AS:5.3f} as ({th_y:5.3f} deg)"
        )
        if I_14 == 1.95:
            assert abs(th_c - 10.87) < 1.42
            print("    Spatial growth curve tau_A(r) for H Coulomb at I=1.95e14 (exp 10.87 +- 1.42 deg):")
            for rr, dc in zip(r_list, dtc_c):
                tv = abs(dts_c.real + dc.real)
                print(f"      r={rr:6.1f} au: tau_A(r)={tv*AU_TO_AS:6.2f} as ({tv*(F_max/p_pk)*180/np.pi:5.2f} deg, {100*tv/tau_c:5.1f}%)")

    # 4D. Torlina et al. (2015) Single-Cycle Circular H Benchmark (800 nm, cos^4)
    om_t = lambda_nm_to_omega_au(800.0)
    print("\nTorlina et al. (2015) Single-Cycle Circular H (800 nm, eps=1.0, cos^4):")
    for I_14 in [1.0, 1.5, 2.0, 3.0]:
        F0 = np.sqrt(I_14 * 1e14 / I_AU_WCM2)
        A_v, E_v, F_max, A_max, Th = make_pulse_A(F0, om_t, 1.0, "cos4")
        p_pk = find_sfa_p_peak(0.5, A_v, E_v, om_t, 1.0, A_max)
        ts0, dts_c, dtc_c, _, rexit = compute_ARM_delay(0.0, -p_pk, 0.5, A_v, E_v, om_t, Th, U_coul)
        print(f"  I={I_14:.1f}e14 (F_max={F_max:.4f}, r_ex={abs(rexit[0]):.2f} au): sub={dts_c.real*AU_TO_AS:+.2f} as, |dt_cont|={abs(dtc_c[-1].real)*AU_TO_AS:5.2f} as")

    # 4E. Hofmann et al. (2019) Helium Benchmark (735 nm, 6 fs, eps=0.87)
    om_he = lambda_nm_to_omega_au(735.0)
    ncyc_he = 6.0 / (2.0 * np.pi / om_he * AU_TO_AS / 1000.0)
    Ip_he = 0.90357
    _, aip0, _, _ = special.airy(0.0)
    C_y = (2.0 ** (1.0 / 3.0)) * np.pi * (aip0 ** 2)
    print("\nHofmann et al. (2019) Helium (735 nm, 6 fs, eps=0.87, Ip=0.90357 au):")
    for F_max in [0.05, 0.06, 0.08, 0.10, 0.12]:
        F0 = F_max * np.sqrt(1.0 + 0.87 ** 2)
        A_v, E_v, _, A_max, Th = make_pulse_A(F0, om_he, 0.87, "gauss", ncyc_he)
        p_pk = find_sfa_p_peak(Ip_he, A_v, E_v, om_he, 0.87, A_max)
        ts0, dts_c, dtc_c, _, rexit = compute_ARM_delay(0.0, -p_pk, Ip_he, A_v, E_v, om_he, Th, U_coul)
        ty_1d = C_y * (F_max ** (-2.0 / 3.0)) * AU_TO_AS
        print(
            f"  F_max={F_max:.2f} au (gam={om_he*np.sqrt(2*Ip_he)/F_max:.2f}, r_ex={abs(rexit[0]):.2f} au): "
            f"ARM |dt_C|={abs(dtc_c[-1].real)*AU_TO_AS:5.2f} as (sub={dts_c.real*AU_TO_AS:+.2f}), "
            f"Im_ts={ts0.imag*AU_TO_AS:5.1f} as, 1D tau_L^y={ty_1d:5.2f} as"
        )

    # 4F. Wang et al. (2021) Xenon Energy-Resolved ATI Rings (800 nm, 40 fs, eps=0.79, 45 TW/cm^2)
    om_xe = lambda_nm_to_omega_au(800.0)
    ncyc_xe = 40.0 / (2.0 * np.pi / om_xe * AU_TO_AS / 1000.0)
    Ip_xe = 12.13 * EV_TO_AU
    F0_xe = np.sqrt(45e12 / I_AU_WCM2)
    A_xe, E_xe, Fm_xe, Am_xe, Th_xe = make_pulse_A(F0_xe, om_xe, 0.79, "gauss", ncyc_xe)
    print(f"\nWang et al. (2021) Xenon ATI Rings (800 nm, 40 fs, eps=0.79, 45 TW/cm^2 => F_max={Fm_xe:.4f} au, gamma={om_xe*np.sqrt(2*Ip_xe)/Fm_xe:.2f}):")
    for E_ev in [1.5, 3.0, 4.5, 6.0, 7.5, 9.0]:
        pv = np.sqrt(2.0 * E_ev * EV_TO_AU)
        ts0, dts_c, dtc_c, _, rexit = compute_ARM_delay(0.0, -pv, Ip_xe, A_xe, E_xe, om_xe, Th_xe, U_coul)
        assert abs(dts_c.real * AU_TO_AS) < 1e-6
        tau_c = abs(dtc_c[-1].real)
        print(
            f"  ATI E={E_ev:4.1f} eV (p={pv:.3f} au, r_ex={abs(rexit[0]):5.2f} au): Im_ts={ts0.imag*AU_TO_AS:5.1f} as | "
            f"dt_sub={dts_c.real*AU_TO_AS:+.2f} as, |dt_cont|={tau_c*AU_TO_AS:6.2f} as ({tau_c*(Fm_xe/pv)*180/np.pi:5.2f} deg)"
        )
    print("Section 4 assertions: ALL PASSED.")


# ==============================================================================
# SECTION 5: Exact 1D Pulsed Broad-Bandwidth TDSE (TSV vs Direct Pauli-TDSE)
# ==============================================================================
def run_section_5():
    banner("SECTION 5: EXACT 1D PULSED BROAD-BANDWIDTH TDSE (TSV == PAULI-TDSE)")
    Nx = 1024
    L = 440.0
    x = np.linspace(-L / 2.0, L / 2.0, Nx, endpoint=False)
    dx = x[1] - x[0]
    k = 2.0 * np.pi * np.fft.fftfreq(Nx, d=dx)

    def exact_1d_gs(V_arr):
        def mv(v):
            return ifft(0.5 * (k ** 2) * fft(v)).real + V_arr * v

        op = LinearOperator((Nx, Nx), matvec=mv, dtype=np.float64)
        vals, vecs = eigsh(op, k=1, which="SA", v0=np.exp(-np.abs(x)), tol=1e-12)
        psi = vecs[:, 0]
        if psi[Nx // 2] < 0:
            psi = -psi
        psi /= np.sqrt(np.sum(psi ** 2) * dx)
        return float(vals[0]), psi.astype(np.complex128)

    V_sr = -1.0 / (np.cosh(x) ** 2)
    V_sc = -1.0 / np.sqrt(x ** 2 + 2.0)
    E0_sr, psi0_sr = exact_1d_gs(V_sr)
    E0_sc, psi0_sc = exact_1d_gs(V_sc)
    print(f"1D Exact FFT-Lanczos Ground States (L={L}, Nx={Nx}): Poschl-Teller E0={E0_sr:.10f}, Soft-Coulomb E0={E0_sc:.10f}")

    omega = 0.05917  # 770 nm
    T_cyc = 2.0 * np.pi / omega
    T_p = 2.0 * T_cyc
    t_mid = 0.5 * T_p
    dt = 0.10
    nt = int(round(T_p / dt))
    dt = T_p / nt
    times = (np.arange(nt) + 0.5) * dt
    f_env = np.sin(np.pi * times / T_p) ** 4
    df_env = 4.0 * (np.pi / T_p) * (np.sin(np.pi * times / T_p) ** 3) * np.cos(np.pi * times / T_p)
    F0 = 0.055
    F_t = F0 * f_env * np.cos(omega * (times - t_mid)) + (F0 / omega) * df_env * np.sin(omega * (times - t_mid))
    exp_T = np.exp(-0.5j * (k ** 2) * dt)
    exp_T_b = np.conj(exp_T)
    mask_ion = 1.0 - np.exp(-((x / 10.0) ** 6))

    for name, V_at, psi0, E0 in [("1D Short-Range (Poschl-Teller)", V_sr, psi0_sr, E0_sr), ("1D Soft-Coulomb", V_sc, psi0_sc, E0_sc)]:
        V_pk = V_at - F0 * x
        pos_b = np.where((x > 0) & (V_pk > E0))[0]
        x1_ad, x2_ad = x[pos_b[0]], x[pos_b[-1]]
        x_c = 0.5 * (x1_ad + x2_ad)
        sig = 0.25 * (x2_ad - x1_ad)
        M_x = np.exp(-0.5 * (((x - x_c) / sig) ** 2))
        P_b = float(np.sum(np.abs(psi0) ** 2 * M_x) * dx)

        # Unitary forward propagation (ZERO absorber -> exact discrete-Strang TSV!)
        psi_0 = psi0.copy()
        psi_hist = np.empty((nt + 1, Nx), dtype=np.complex128)
        psi_hist[0] = psi_0
        OmL = 1e-4
        psi_p = psi0.copy()
        psi_m = psi0.copy()
        for n in range(nt):
            Vt = V_at - F_t[n] * x
            eV0 = np.exp(-0.5j * Vt * dt)
            eVp = np.exp(-0.5j * (Vt + 0.5 * OmL * M_x) * dt)
            eVm = np.exp(-0.5j * (Vt - 0.5 * OmL * M_x) * dt)
            psi_0 = ifft(fft(psi_0 * eV0) * exp_T) * eV0
            psi_hist[n + 1] = psi_0
            psi_p = ifft(fft(psi_p * eVp) * exp_T) * eVp
            psi_m = ifft(fft(psi_m * eVm) * exp_T) * eVm

        a0_k = fft(psi_0 * mask_ion) * dx / np.sqrt(2.0 * np.pi)
        ap_k = fft(psi_p * mask_ion) * dx / np.sqrt(2.0 * np.pi)
        am_k = fft(psi_m * mask_ion) * dx / np.sqrt(2.0 * np.pi)
        k_pos = np.where((k > 0.15) & (k < 1.3))[0]
        k_pk = k[k_pos[np.argmax(np.abs(a0_k[k_pos]) ** 2)]]
        p_targets = [0.25, 0.45, k_pk, 0.75, 1.00]
        sel_idx = [int(np.argmin(np.abs(k - pt))) for pt in p_targets]

        print(f"\n  {name} (F0={F0}, 770 nm, 2 cyc, barrier=[{x1_ad:.2f},{x2_ad:.2f}], P_bound={P_b:.2e}):")
        for ki in sel_idx:
            pv = k[ki]
            rat = am_k[ki] / ap_k[ki]  # H_m = H_0 - 0.5*OmL*M -> a_m = a_0*(1 + i*(OmL/2)*T_L)
            ty_p = np.angle(rat) / OmL
            tz_p = np.log(abs(rat)) / OmL

            phi_b = (mask_ion * np.exp(1j * pv * x) / np.sqrt(2.0 * np.pi)).astype(np.complex128)
            denom = np.sum(np.conj(phi_b) * psi_hist[nt]) * dx
            T_tsv = 0.0j
            max_sr = 0.0
            for n in range(nt, -1, -1):
                wt = 0.5 if (n == 0 or n == nt) else 1.0
                w_d = np.conj(phi_b) * psi_hist[n] * dx / denom
                max_sr = max(max_sr, abs(np.sum(w_d) - 1.0))
                T_tsv += wt * np.sum(w_d * M_x) * dt
                if n > 0:
                    Vt = V_at - F_t[n - 1] * x
                    eVb = np.exp(+0.5j * Vt * dt)
                    phi_b = ifft(fft(phi_b * eVb) * exp_T_b) * eVb

            err_y = abs(T_tsv.real - ty_p) * AU_TO_AS
            err_z = abs(-T_tsv.imag - tz_p) * AU_TO_AS
            assert max_sr < 1e-11
            assert err_y < 1e-3 and err_z < 1e-3
            print(
                f"    p={pv:.3f} (E={0.5*pv**2:.3f} au, P={abs(denom)**2:.2e}): "
                f"TSV=({T_tsv.real*AU_TO_AS:7.3f}, {-T_tsv.imag*AU_TO_AS:7.3f}) as | "
                f"Pauli=({ty_p*AU_TO_AS:7.3f}, {tz_p*AU_TO_AS:7.3f}) as | "
                f"diff=({err_y:.1e}, {err_z:.1e}) as | SR_err={max_sr:.1e}"
            )
    print("Section 5 assertions: ALL PASSED.")


# ==============================================================================
# SECTION 6: Unitary 2D Rotating Elliptical Attoclock TDSE Reconciliation
# ==============================================================================
def run_section_6():
    banner("SECTION 6: UNITARY 2D ROTATING-FIELD ATTOCLOCK TDSE RECONCILIATION")
    t0 = time.time()
    N = 256
    L = 256.0
    x1d = np.linspace(-L / 2.0, L / 2.0, N, endpoint=False)
    dx = x1d[1] - x1d[0]
    k1d = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)
    ks = fftshift(k1d)
    X, Y = np.meshgrid(x1d, x1d, indexing="ij")
    R = np.sqrt(X ** 2 + Y ** 2)
    K2 = k1d[:, None] ** 2 + k1d[None, :] ** 2

    def exact_2d_gs(V_2d, v0=None):
        nn = V_2d.shape[0]
        kl = 2.0 * np.pi * np.fft.fftfreq(nn, d=dx)
        K2l = kl[:, None] ** 2 + kl[None, :] ** 2
        op = LinearOperator(
            (nn * nn, nn * nn),
            matvec=lambda v: (ifft2(0.5 * K2l * fft2(v.reshape(nn, nn))).real + V_2d * v.reshape(nn, nn)).ravel(),
            dtype=np.float64,
        )
        vals, vecs = eigsh(op, k=1, which="SA", v0=v0, tol=1e-11)
        psi = vecs[:, 0].reshape(nn, nn)
        if psi[nn // 2, nn // 2] < 0:
            psi = -psi
        psi /= np.sqrt(np.sum(psi ** 2) * dx * dx)
        Hpsi = ifft2(0.5 * K2l * fft2(psi)).real + V_2d * psi
        res = float(np.sqrt(np.sum((Hpsi - vals[0] * psi) ** 2) * dx * dx))
        return float(vals[0]), psi.astype(np.complex128), res

    m64 = slice(N // 2 - 32, N // 2 + 32)
    R64 = R[m64, m64]
    v0_64 = np.exp(-R64).ravel()
    ac = optimize.brentq(lambda s: exact_2d_gs(-1.0 / np.sqrt(R64 ** 2 + s ** 2), v0_64)[0] + 0.5, 0.5, 1.3, xtol=1e-6)
    zy = optimize.brentq(lambda z: exact_2d_gs(-z * np.exp(-R64) / np.sqrt(R64 ** 2 + 1.0), v0_64)[0] + 0.5, 1.5, 3.5, xtol=1e-6)
    Vc = -1.0 / np.sqrt(R ** 2 + ac ** 2)
    Vy = -zy * np.exp(-R) / np.sqrt(R ** 2 + 1.0)
    E0c, psi0c, resc = exact_2d_gs(Vc, np.exp(-R).ravel())
    E0y, psi0y, resy = exact_2d_gs(Vy, np.exp(-R).ravel())
    assert resc < 1e-11 and resy < 1e-11
    print(
        f"Init ({time.time()-t0:.2f}s, N={N}, L={L}, dx={dx}): "
        f"2D Coul a_c={ac:.6f} (E0={E0c:.8f}, res={resc:.1e}) | 2D Yuk Z_y={zy:.6f} (E0={E0y:.8f}, res={resy:.1e})"
    )

    omega = lambda_nm_to_omega_au(770.0)
    T_cyc = 2.0 * np.pi / omega
    eps = 0.84
    F_max = 0.050
    A_max = F_max / omega
    T_p = 1.4 * T_cyc
    t_mid = 0.5 * T_p
    dt = 0.10
    nt = int(round(T_p / dt))
    dt = T_p / nt
    times = (np.arange(nt) + 0.5) * dt
    tau_rel = times - t_mid
    f_env = np.cos(np.pi * tau_rel / T_p) ** 4
    df_env = -4.0 * (np.pi / T_p) * (np.cos(np.pi * tau_rel / T_p) ** 3) * np.sin(np.pi * tau_rel / T_p)
    Ex_t = A_max * (df_env * np.sin(omega * tau_rel) + omega * f_env * np.cos(omega * tau_rel))
    Ey_t = -eps * A_max * (df_env * np.cos(omega * tau_rel) - omega * f_env * np.sin(omega * tau_rel))
    t_vert = np.arange(nt + 1) * dt - t_mid
    f2_vert = (np.cos(np.pi * t_vert / T_p) ** 4) * np.cos(2.0 * omega * t_vert)
    exp_T = np.exp(-0.5j * K2 * dt)
    exp_T_b = np.conj(exp_T)
    mask_ion = 1.0 - np.exp(-((R / 12.0) ** 6))
    # Identical fixed spatial barrier probe M_fixed for apples-to-apples Yukawa vs Coulomb comparison
    M_fixed = np.exp(-(((X + 5.5) / 1.5) ** 2) - ((Y / 4.0) ** 2))

    def run_2d_case(name, V_2d, psi0, E0):
        t1 = time.time()
        V_ax = V_2d[:, N // 2] + F_max * x1d
        neg_b = np.where((x1d < 0) & (V_ax > E0))[0]
        r_in, r_out = abs(x1d[neg_b[-1]]), abs(x1d[neg_b[0]])
        r_cut = max(r_in, 3.0)
        M_bar = ((V_2d + F_max * X > E0) & (X < 0) & (R >= r_cut)).astype(float)
        M_loc = np.exp(-(((X + 0.5 * (r_cut + r_out)) / (0.35 * (r_out - r_cut))) ** 2) - ((Y / 4.0) ** 2))
        m_core = (R < r_cut).astype(float)
        m_cont = 1.0 - m_core - M_bar

        psi = psi0.copy()
        psi_hist = np.empty((nt + 1, N, N), dtype=np.complex128)
        psi_hist[0] = psi
        for n in range(nt):
            eV = np.exp(-0.5j * (V_2d + Ex_t[n] * X + Ey_t[n] * Y) * dt)
            psi = ifft2(fft2(psi * eV) * exp_T) * eV
            psi_hist[n + 1] = psi

        norm_end = float(np.sum(np.abs(psi) ** 2) * dx * dx)
        edge_p = float(np.sum(np.abs(psi[(np.abs(X) > 116) | (np.abs(Y) > 116)]) ** 2) * dx * dx)
        psi_ion = psi * mask_ion
        yld = float(np.sum(np.abs(psi_ion) ** 2) * dx * dx)
        pmd = fftshift(np.abs(fft2(psi_ion) * dx * dx / (2.0 * np.pi)) ** 2)
        interp = RegularGridInterpolator((ks, ks), pmd, bounds_error=False, fill_value=0.0)
        ps = np.linspace(0.25, 1.5, 126)
        ths = np.linspace(-np.pi / 2.0, np.pi / 2.0, 361)
        PP, TT = np.meshgrid(ps, ths, indexing="ij")
        P_pol = interp(np.stack([(PP * np.sin(TT)).ravel(), (-PP * np.cos(TT)).ravel()], axis=-1)).reshape(PP.shape)
        ang = np.trapezoid(P_pol * PP, ps, axis=0)
        i_pk = int(np.argmax(ang))
        sl = slice(max(0, i_pk - 5), min(len(ths), i_pk + 6))
        c_fit = np.polyfit(ths[sl], np.log(ang[sl] + 1e-30), 2)
        th_off_rad = -c_fit[1] / (2.0 * c_fit[0])
        ip, it = np.unravel_index(np.argmax(P_pol), P_pol.shape)
        p_pk, th_pk = ps[ip], ths[it]
        px_pk, py_pk = p_pk * np.sin(th_pk), -p_pk * np.cos(th_pk)
        P_rad = P_pol[:, i_pk]
        pm = np.trapezoid(ps * P_rad * ps, ps) / np.trapezoid(P_rad * ps, ps)
        pvar = np.trapezoid(((ps - pm) ** 2) * P_rad * ps, ps) / np.trapezoid(P_rad * ps, ps)
        tau_sq = 1.0 / (2.0 * pvar)

        phi_b = (mask_ion * np.exp(1j * (px_pk * X + py_pk * Y)) / (2.0 * np.pi)).astype(np.complex128)
        denom = np.sum(np.conj(phi_b) * psi_hist[nt]) * dx * dx
        T_loc = 0.0j
        T_fix = 0.0j
        D2_core = 0.0j
        D2_bar = 0.0j
        D2_cont = 0.0j
        max_sr = 0.0
        for n in range(nt, -1, -1):
            wt = 0.5 if (n == 0 or n == nt) else 1.0
            w = np.conj(phi_b) * psi_hist[n] * (dx * dx) / denom
            max_sr = max(max_sr, abs(np.sum(w) - 1.0))
            T_loc += wt * np.sum(w * M_loc) * dt
            T_fix += wt * np.sum(w * M_fixed) * dt
            wx = wt * w * X * f2_vert[n] * dt
            D2_core += np.sum(wx * m_core)
            D2_bar += np.sum(wx * M_bar)
            D2_cont += np.sum(wx * m_cont)
            if n > 0:
                eVb = np.exp(+0.5j * (V_2d + Ex_t[n - 1] * X + Ey_t[n - 1] * Y) * dt)
                phi_b = ifft2(fft2(phi_b * eVb) * exp_T_b) * eVb

        # Direct 2-component Pauli-TDSE check on M_loc
        wL = 2e-4
        a_pm = []
        phi_f = mask_ion * np.exp(1j * (px_pk * X + py_pk * Y)) / (2.0 * np.pi)
        for sgn in (-1.0, +1.0):
            psi_s = psi0.copy()
            Vs = V_2d + 0.5 * sgn * wL * M_loc
            for n in range(nt):
                eV = np.exp(-0.5j * (Vs + Ex_t[n] * X + Ey_t[n] * Y) * dt)
                psi_s = ifft2(fft2(psi_s * eV) * exp_T) * eV
            a_pm.append(np.sum(np.conj(phi_f) * psi_s) * dx * dx)
        rat = a_pm[0] / a_pm[1]
        ty_p = np.angle(rat) / wL
        tz_p = np.log(abs(rat)) / wL

        err_y = abs(T_loc.real - ty_p) * AU_TO_AS
        err_z = abs(-T_loc.imag - tz_p) * AU_TO_AS
        assert abs(norm_end - 1.0) < 1e-11
        assert max_sr < 1e-11
        assert err_y < 1e-4 and err_z < 1e-4

        D2_tot = D2_core + D2_bar + D2_cont
        print(
            f"\n  === {name} ({time.time()-t1:.1f}s) | barrier=[{r_in:.0f},{r_out:.0f}], Norm={norm_end:.12f}, "
            f"yield={yld:.3e}, edge/yld={edge_p/yld:.2e}, SR_err={max_sr:.2e} ==="
        )
        print(
            f"    ATTOCLOCK: theta_off={np.degrees(th_off_rad):+6.2f} deg (tau_A={th_off_rad/omega*AU_TO_AS:+6.2f} as) | "
            f"SQUEEZING: tau_sq={tau_sq*AU_TO_AS:5.1f} as"
        )
        print(
            f"    LARMOR (M_loc):   TSV=({T_loc.real*AU_TO_AS:7.4f}, {-T_loc.imag*AU_TO_AS:8.4f}) as | "
            f"Pauli=({ty_p*AU_TO_AS:7.4f}, {tz_p*AU_TO_AS:8.4f}) as | diff=({err_y:.2e}, {err_z:.2e}) as"
        )
        print(f"    LARMOR (M_fixed): TSV=({T_fix.real*AU_TO_AS:7.4f}, {-T_fix.imag*AU_TO_AS:8.4f}) as (identical Gaussian at x=-5.5, w=1.5)")
        print(
            f"    2w PROBE: Core=({D2_core.real:+.1f},{D2_core.imag:+.1f}), Bar=({D2_bar.real:+.1f},{D2_bar.imag:+.1f}), "
            f"Cont=({D2_cont.real:+.1f},{D2_cont.imag:+.1f}), Tot=({D2_tot.real:+.1f},{D2_tot.imag:+.1f})"
        )
        return np.degrees(th_off_rad), T_loc, T_fix

    th_y, Tl_y, Tf_y = run_2d_case("2D Short-Range Yukawa (a=1)", Vy, psi0y, E0y)
    th_c, Tl_c, Tf_c = run_2d_case("2D Long-Range Coulomb", Vc, psi0c, E0c)
    assert abs(th_y) < 0.5 and th_c > 15.0
    assert Tl_y.real * AU_TO_AS > 40.0 and Tl_c.real * AU_TO_AS > 40.0
    assert Tf_c.real > Tf_y.real > 0.0  # Fixed-region Coulomb enhancement in 2D too!
    print("\nSection 6 assertions: ALL PASSED.")


def main():
    t_start = time.time()
    run_section_1()
    run_section_2()
    run_section_3()
    run_section_4()
    run_section_5()
    run_section_6()
    elapsed = time.time() - t_start
    banner(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY (Total wall time: {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
