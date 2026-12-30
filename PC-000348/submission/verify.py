#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000348 (PC-348, Issue #11547, Revision 2):
"What tunnelling delay does a strong-field attoclock measure?"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Verifies all analytical identities, numerical tables, benchmarks, and 1D/2D/3D TDSE checks
reported in SOLUTION.md and README.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import time
import numpy as np
from scipy import integrate, linalg, optimize, special, sparse
from scipy.fft import fft, ifft, fft2, ifft2, fftshift
from scipy.interpolate import RegularGridInterpolator
from scipy.linalg import eigh_tridiagonal
from scipy.linalg.lapack import zgttrf, zgttrs, zgbtrf, zgbtrs
from scipy.sparse.linalg import eigs, eigsh, splu, LinearOperator

AU_TO_AS = 24.188843265857
I_AU_WCM2 = 3.5094452e16
EV_TO_AU = 1.0 / 27.211386245988
Z_YUKAWA = 1.90831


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
    exc_map = {}
    print(f"\n1D Spatial-phase excess tau_phase(x) - t_cl(x) at F={F:.6f} au (x0={x0:.3f} au, ell_F={ell_F:.3f} au, tau_L^y={ty_inf*AU_TO_AS:.2f} as):")
    for rel in [-1.0, 0.0, 0.5, 1.0, 2.0, 5.0, 50.0]:
        xv = x0 + rel * ell_F
        chi = (x0 - xv) / ell_F
        ai, _, bi, _ = special.airy(chi)
        tau_ph = 1.0 / (np.pi * beta * (ai ** 2 + bi ** 2))
        t_cl = np.sqrt(2.0 * F * (xv - x0)) / F if xv > x0 else 0.0
        exc = tau_ph - t_cl
        exc_map[rel] = exc
        print(f"  x = x0 {rel:+5.1f}*ell_F ({xv:6.2f} au): tau_phase={tau_ph*AU_TO_AS:7.2f} as, excess={exc*AU_TO_AS:+7.2f} as (excess/tau_L^y={exc/ty_inf:+.4f})")

    drop_1d_1lF = 100.0 * (1.0 - exc_map[1.0] / exc_map[0.0])
    # Exact universal Airy collapse fraction at chi = -1 (independent of F and Ip):
    ai_m1, _, bi_m1, _ = special.airy(-1.0)
    drop_1d_univ = 100.0 * (1.0 - (1.0 / (np.pi * (ai_m1 ** 2 + bi_m1 ** 2)) - 1.0) / (1.0 / (4.0 * np.pi * (ai0 ** 2))))
    assert abs(drop_1d_1lF - drop_1d_univ) < 1e-12
    assert abs(drop_1d_1lF - 89.00) < 0.05
    assert abs((1.0 / (np.pi * beta * (ai0 ** 2 + bi0 ** 2))) / ty_inf - 3.0) < 1e-13
    print(f"Universal 1D Airy collapse within +1*ell_F: (3.0000 -> 0.3300)*tau_L^y = {drop_1d_1lF:.2f}% drop [PASS]")
    print("Section 1 assertions: ALL PASSED.")
    return drop_1d_1lF


# ==============================================================================
# SECTION 2: Strictly Like-for-Like 3D Parabolic Coulomb vs 3D Yukawa,
#            Non-Adiabatic 6-Channel 3D Gamow-Siegert Variational Check,
#            Matched 1D Axial Diagnostic, and 3D Near-Exit Spatial-Phase Decay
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


def solve_xi_basis(E, F, N=44, s_max=7.0, n_ch=6):
    """
    Solve the exact 3D parabolic transverse eigenproblem (weight 1/xi):
      (-d^2/dxi^2 - 1/(4*xi^2) + F*xi/4 - E/2) chi_{1,n} = (beta_{1,n} / xi) chi_{1,n}.
    Works identically for both 3D Coulomb and 3D Yukawa (same asymptotic xi operator).
    """
    s, D1_even, D2_even = cheb_even_ops(N, s_max)
    H = -D2_even - (D1_even / s[:, None]) + np.diag(-2.0 * E * (s ** 2) + F * (s ** 4))
    eigvals, eigvecs = np.linalg.eig(H)
    order = np.argsort(eigvals.real)
    betas = eigvals[order[:n_ch]] / 4.0
    R_vecs = eigvecs[:, order[:n_ch]]

    M = 2 * N - 1
    j_all = np.arange(0, N)
    m_vals = np.arange(0, N)
    V = np.cos(np.outer(2 * m_vals, np.pi * j_all / M)).T
    gl_u, gl_w = np.polynomial.legendre.leggauss(2 * N + 20)
    u01 = 0.5 * (gl_u + 1.0)
    w01 = 0.5 * gl_w
    s_gl = u01 * s_max
    T_gl = np.cos(np.outer(np.arccos(u01), 2 * m_vals))
    R_full = np.vstack([np.zeros((1, n_ch), dtype=R_vecs.dtype), R_vecs])
    R_gl = T_gl @ np.linalg.solve(V, R_full)
    w_s = 2.0 * s_gl * w01 * s_max
    for j in range(n_ch):
        nrm = np.sqrt(np.sum(w_s * (R_gl[:, j] ** 2)))
        R_gl[:, j] /= nrm
        if R_gl[0, j].real < 0:
            R_gl[:, j] *= -1.0
    X_mat = (R_gl.T * (w_s * (s_gl ** 2))) @ R_gl
    C_mat = (R_gl.T * (w_s * np.exp(-0.5 * (s_gl ** 2)))) @ R_gl
    return betas, X_mat, C_mat


def solve_xi_exact(E, F, N=48, s_max=7.0):
    betas, X_mat, _ = solve_xi_basis(E, F, N=N, s_max=s_max, n_ch=1)
    return betas[0], float(X_mat[0, 0].real)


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


def solve_3d_stark(V_func, F, M_func=None, dV=0.0, Nr=55, Lmax=14, r_max=38.0, phi=0.22, E_target=-0.5):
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


def make_3d_robin_solver(is_coulomb, F, n_ch=6, N_eta=110, eta_R=45.0):
    """
    Exact real-space 3D axisymmetric coupled-channel parabolic Gamow-Siegert BVP solver
    on eta in [0, eta_R] with exact outgoing radiation Robin boundary condition at eta_R.
    Zero adiabatic approximation, zero complex scaling of spatial probe M(xi, eta).
    """
    s_R = np.sqrt(eta_R)
    M = 2 * N_eta - 1
    k_idx = np.arange(M + 1)
    x = np.cos(np.pi * k_idx / M)
    c = np.ones(M + 1)
    c[0] = 2.0
    c[M] = 2.0
    c *= (-1.0) ** k_idx
    dX = x[:, None] - x[None, :]
    D = np.outer(c, 1.0 / c) / (dX + np.eye(M + 1))
    D -= np.diag(np.sum(D, axis=1))
    D2 = D @ D
    idx_pos = np.arange(0, N_eta)
    idx_neg = M - idx_pos
    s = x[idx_pos] * s_R
    D1_ev = (D[np.ix_(idx_pos, idx_pos)] + D[np.ix_(idx_pos, idx_neg)]) / s_R
    D2_ev = (D2[np.ix_(idx_pos, idx_pos)] + D2[np.ix_(idx_pos, idx_neg)]) / (s_R ** 2)
    s_int = s[1:]
    ni = len(s_int)
    eta_int = s_int ** 2

    N_xi = 40
    s_max_xi = 7.0
    s_x, D1_x, D2_x = cheb_even_ops(N_xi, s_max_xi)
    Mx = 2 * N_xi - 1
    ja = np.arange(0, N_xi)
    mv = np.arange(0, N_xi)
    Vx = np.cos(np.outer(2 * mv, np.pi * ja / Mx)).T
    gu, gw = np.polynomial.legendre.leggauss(2 * N_xi + 16)
    u01 = 0.5 * (gu + 1.0)
    w01 = 0.5 * gw
    s_gl = u01 * s_max_xi
    T_gl = np.cos(np.outer(np.arccos(u01), 2 * mv))
    w_s = 2.0 * s_gl * w01 * s_max_xi
    T_Vinv = T_gl @ np.linalg.inv(Vx)

    V_eta = np.cos(np.outer(2 * np.arange(N_eta), np.pi * np.arange(N_eta) / M)).T
    w_s0_eta = np.cos(np.outer(0.5 * np.pi, 2 * np.arange(N_eta)))[0] @ np.linalg.inv(V_eta)
    w_s0_xi = np.cos(np.outer(0.5 * np.pi, 2 * mv))[0] @ np.linalg.inv(Vx)
    gu2, gw2 = np.polynomial.legendre.leggauss(64)
    u2 = 0.5 * (gu2 + 1.0)

    def build_H(E, M_func=None, dV=0.0):
        Hx = -D2_x - (D1_x / s_x[:, None]) + np.diag(-2.0 * E * (s_x ** 2) + F * (s_x ** 4))
        ev, evec = np.linalg.eig(Hx)
        ordx = np.argsort(ev.real)
        betas = ev[ordx[:n_ch]] / 4.0
        Rv = evec[:, ordx[:n_ch]]
        R_full = np.vstack([np.zeros((1, n_ch), dtype=Rv.dtype), Rv])
        R_gl = T_Vinv @ R_full
        R_0 = w_s0_xi @ R_full
        for j in range(n_ch):
            nrm = np.sqrt(np.sum(w_s * (R_gl[:, j] ** 2)))
            R_gl[:, j] /= nrm
            R_0[j] /= nrm
            if R_0[j].real < 0:
                R_gl[:, j] *= -1.0
                R_0[j] *= -1.0
        C_mat = (R_gl.T * (w_s * np.exp(-0.5 * (s_gl ** 2)))) @ R_gl

        H_tot = np.zeros((n_ch * ni, n_ch * ni), dtype=np.complex128)
        S_bdr = np.zeros((n_ch, ni), dtype=np.complex128)
        kR_list = []
        exp_eta = np.exp(-0.5 * eta_int)
        for m in range(n_ch):
            z2_m = (1.0 if is_coulomb else 0.0) - betas[m]
            k2R = 0.5 * E + z2_m / eta_R + 0.25 / (eta_R ** 2) + 0.25 * F * eta_R
            kR = np.sqrt(k2R)
            if kR.real < 0:
                kR = -kR
            kR_list.append(kR)
            dkR = (-z2_m / (eta_R ** 2) - 0.5 / (eta_R ** 3) + 0.25 * F) / (2.0 * kR)
            alpha_m = 2.0 * s_R * (1j * kR - dkR / (2.0 * kR)) - 1.0 / s_R
            b_vec = -D1_ev[0, 1:] / (D1_ev[0, 0] - alpha_m)
            S_bdr[m] = b_vec
            D1_eff = D1_ev[1:, 1:] + np.outer(D1_ev[1:, 0], b_vec)
            D2_eff = D2_ev[1:, 1:] + np.outer(D2_ev[1:, 0], b_vec)
            sl_m = slice(m * ni, (m + 1) * ni)
            H_tot[sl_m, sl_m] = -D2_eff - (D1_eff / s_int[:, None]) + np.diag(-2.0 * E * (s_int ** 2) - F * (s_int ** 4) + 4.0 * betas[m])
            if is_coulomb:
                H_tot[sl_m, sl_m] += np.diag(-4.0 * np.ones(ni))
            else:
                for n in range(n_ch):
                    sl_n = slice(n * ni, (n + 1) * ni)
                    H_tot[sl_m, sl_n] += np.diag(-4.0 * Z_YUKAWA * C_mat[m, n] * exp_eta)
            if M_func is not None and dV != 0.0:
                M_grid = M_func(s_gl[:, None] ** 2, eta_int[None, :])
                fac_grid = 2.0 * (s_gl[:, None] ** 2 + eta_int[None, :]) * M_grid * w_s[:, None]
                for n in range(n_ch):
                    sl_n = slice(n * ni, (n + 1) * ni)
                    diag_mn = (R_gl[:, m] * R_gl[:, n]) @ fac_grid
                    H_tot[sl_m, sl_n] += dV * np.diag(diag_mn)
        return H_tot, S_bdr, R_0, betas, kR_list

    def solve_res(E_guess, M_func=None, dV=0.0, v_init=None):
        if v_init is None:
            v = np.zeros(n_ch * ni, dtype=np.complex128)
            v[:ni] = np.exp(-0.5 * eta_int)
            v /= np.linalg.norm(v)
        else:
            v = v_init.copy()

        def smallest_eig(E):
            nonlocal v
            H_tot, S_bdr, R_0, betas, kR_list = build_H(E, M_func, dV)
            lu = linalg.lu_factor(H_tot)
            for _ in range(4):
                v = linalg.lu_solve(lu, v)
                v /= np.linalg.norm(v)
            mu = np.vdot(v, H_tot @ v)
            return mu, v, S_bdr, R_0, betas, kR_list

        E0 = E_guess
        E1 = E_guess + 1e-5
        mu0, *_ = smallest_eig(E0)
        for _ in range(12):
            mu1, v, S_bdr, R_0, betas, kR_list = smallest_eig(E1)
            if abs(mu1) < 1e-11:
                break
            dE = -mu1 * (E1 - E0) / (mu1 - mu0)
            E0, mu0 = E1, mu1
            E1 = E1 + dE
        E_res = E1
        G = v.reshape(n_ch, ni)
        G_bdr = np.array([np.dot(S_bdr[m], G[m]) for m in range(n_ch)])
        G_0 = np.array([w_s0_eta[0] * G_bdr[m] + np.dot(w_s0_eta[1:], G[m]) for m in range(n_ch)])
        psi_origin = np.sum(R_0 * G_0)
        f_bdr = s_R * G_bdr / psi_origin
        fluxes = np.abs(f_bdr) ** 2 * np.real(kR_list)
        flux_fracs = fluxes / np.sum(fluxes)

        z2_0 = (1.0 if is_coulomb else 0.0) - betas[0]
        k2_0 = lambda e: 0.5 * E_res + z2_0 / e + 0.25 / (e ** 2) + 0.25 * F * e
        es = np.linspace(5.0, 30.0, 1500)
        idx_tp = np.where([k2_0(e).real < 0 for e in es])[0][-1]
        e2 = optimize.brentq(lambda e: k2_0(e).real, es[idx_tp], es[idx_tp + 1])
        e_pts = e2 + (eta_R - e2) * (u2 ** 2)
        phi_wkb = np.sum(0.5 * gw2 * 2.0 * (eta_R - e2) * u2 * np.sqrt(k2_0(e_pts)))
        A_exit = f_bdr[0] * np.sqrt(np.sqrt(k2_0(eta_R))) * np.exp(-1j * phi_wkb)
        return E_res, A_exit, v, flux_fracs, e2

    return solve_res


def run_section_2(drop_1d_1lF):
    banner("SECTION 2: LIKE-FOR-LIKE 3D PARABOLIC COULOMB VS 3D YUKAWA, 3D VARIATIONAL & 3D PHASE")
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
    #     3D spherical-harmonic CS vs 3D parabolic CS (Coulomb) + 6-ch Robin vs SphCS (Yukawa)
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

    # 2C. Strictly like-for-like 3D Parabolic Coulomb H vs 3D Parabolic Coupled-Channel Yukawa H vs 1D Delta
    V_coul = lambda r: -1.0 / r
    V_yuk = lambda r: -Z_YUKAWA * np.exp(-r) / r

    print("\nStrictly Like-for-Like 3D Parabolic Coulomb H vs 3D Parabolic Yukawa H (Z_Y=1.90831, a=1) vs 1D Delta H:")
    print(
        f"{'I(1e14)':>7s} {'F_max':>7s} | {'3D Coul ty':>10s} {'(par/perp)':>12s} {'F_exC/F':>7s} | "
        f"{'3D Yuk ty':>10s} {'F_exY/F':>7s} {'Diff%':>6s} {'1D ty':>7s} | {'3D C tz':>8s} {'3D Y tz':>8s} {'1D tz':>8s}"
    )

    sainadh_res = {}
    es_grid = np.linspace(0.2, 40.0, 4000)
    for I_14 in [1.00, 1.65, 1.95, 2.65, 3.00, 3.40, 3.90]:
        F_max = np.sqrt(I_14 * 1e14 / I_AU_WCM2) / np.sqrt(1.0 + 0.84 ** 2)
        Ec = solve_3d_stark(V_coul, F_max, Nr=52, Lmax=14, r_max=38.0, phi=0.22, E_target=-0.5 - 2.25 * F_max ** 2)
        Ey = solve_3d_stark(V_yuk, F_max, Nr=55, Lmax=16, r_max=38.0, phi=0.22, E_target=-0.5 - 1.0 * F_max ** 2)

        # --- 3D Parabolic Coulomb (exact 1-channel) ---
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
        F_exit_c = 4.0 * (0.25 * F_max - Z2 / (eta2 ** 2) - 0.5 / (eta2 ** 3))

        # --- 3D Parabolic Coupled-Channel Adiabatic Yukawa (EXACT SAME 3D parabolic definition!) ---
        betas_y, X_mat_y, C_mat_y = solve_xi_basis(Ey.real, F_max, N=44, s_max=7.0, n_ch=6)
        betas_y = betas_y.real
        X_mat_y = X_mat_y.real
        C_mat_y = C_mat_y.real

        def k2_y_ad(e, E=Ey.real, F=F_max, bs=betas_y, Cm=C_mat_y):
            U = np.diag(-0.5 * E - 0.25 / (e ** 2) - 0.25 * F * e + bs / e) - (Z_YUKAWA * np.exp(-0.5 * e) / e) * Cm
            return -np.linalg.eigvalsh(U)[0]

        def xi_y_ad(e, E=Ey.real, F=F_max, bs=betas_y, Cm=C_mat_y, Xm=X_mat_y):
            U = np.diag(-0.5 * E - 0.25 / (e ** 2) - 0.25 * F * e + bs / e) - (Z_YUKAWA * np.exp(-0.5 * e) / e) * Cm
            _, vecs = np.linalg.eigh(U)
            c0 = vecs[:, 0]
            return float(c0 @ Xm @ c0)

        vals_y = np.array([k2_y_ad(e) for e in es_grid])
        neg_y = np.where(vals_y < 0)[0]
        eta1_y = optimize.brentq(k2_y_ad, es_grid[neg_y[0] - 1], es_grid[neg_y[0]])
        eta2_y = optimize.brentq(k2_y_ad, es_grid[neg_y[-1]], es_grid[neg_y[-1] + 1])
        eta_Ry = eta2_y + max(35.0, 20.0 / (F_max ** (1.0 / 3.0)))
        kRy = np.sqrt(k2_y_ad(eta_Ry))
        b0_y = betas_y[0]
        zc_y = Z_YUKAWA * C_mat_y[0, 0]
        dkRy = (b0_y / (eta_Ry ** 2) - zc_y * np.exp(-0.5 * eta_Ry) * (0.5 / eta_Ry + 1.0 / (eta_Ry ** 2)) - 0.5 / (eta_Ry ** 3) + 0.25 * F_max) / (2.0 * kRy)
        yRy = [1.0 / np.sqrt(kRy), (1.0 / np.sqrt(kRy)) * (1j * kRy - dkRy / (2.0 * kRy))]
        sol_y = integrate.solve_ivp(
            lambda e, y: [y[1], -k2_y_ad(e) * y[0]], [eta_Ry, eta1_y], yRy, method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True
        )
        phi0_y = np.angle(sol_y.sol(eta1_y)[0]) + 0.5 * np.pi
        uy = lambda e: (np.exp(-1j * phi0_y) * sol_y.sol(e)[0]).real
        vy = lambda e: -(np.exp(-1j * phi0_y) * sol_y.sol(e)[0]).imag
        ty_y, _ = integrate.quad(lambda e: 0.5 * (1.0 + xi_y_ad(e) / e) * (uy(e) ** 2), eta1_y, eta2_y, limit=200)
        tz_y, _ = integrate.quad(lambda e: 0.5 * (1.0 + xi_y_ad(e) / e) * uy(e) * vy(e), eta1_y, eta2_y, limit=200)
        F_exit_y = 4.0 * (0.25 * F_max + b0_y / (eta2_y ** 2) - zc_y * np.exp(-0.5 * eta2_y) * (0.5 / eta2_y + 1.0 / (eta2_y ** 2)) - 0.5 / (eta2_y ** 3))

        # --- 1D delta H ---
        beta_1d = (F_max ** 2 / 2.0) ** (1.0 / 3.0)
        chi0 = 0.5 / beta_1d
        ai, aip, bi, bip = special.airy(chi0)
        ty_1d = (np.pi / beta_1d) * (aip0 ** 2 - aip ** 2 + chi0 * ai ** 2)
        tz_1d = (np.pi / beta_1d) * (chi0 * ai * bi - aip * bip + aip0 * bip0)

        diff_pct = 100.0 * (ty_c - ty_y) / ty_y
        assert ty_c > ty_y > 0.0 and tz_c > 0.0 and tz_y > 0.0
        if I_14 >= 1.65:
            assert tz_y > tz_c  # True 3D Yukawa barrier is thicker/taller -> larger tau_z than 3D Coulomb
        sainadh_res[I_14] = (F_max, Ec, Ey, ty_c, tz_c, ty_y, tz_y, eta1, eta2, eta1_y, eta2_y, Z2, xi_tr)
        print(
            f"{I_14:7.2f} {F_max:7.5f} | {ty_c*AU_TO_AS:8.2f}as ({ty_par*AU_TO_AS:4.1f}/{ty_perp*AU_TO_AS:3.1f}) {F_exit_c/F_max:7.4f} | "
            f"{ty_y*AU_TO_AS:8.2f}as {F_exit_y/F_max:7.4f} {diff_pct:+5.1f}% {ty_1d*AU_TO_AS:5.2f}as | "
            f"{tz_c*AU_TO_AS:6.2f}as {tz_y*AU_TO_AS:6.2f}as {tz_1d*AU_TO_AS:6.2f}as"
        )

    # 2C-bis. Diagnostic: Matched 1D axial barrier V(0,0,z) - F*z (reproducing reviewer check)
    print("\nDiagnostic: Matched 1D Axial Barrier V(0,0,z) - F*z (omitting 3D transverse zero-point confinement):")
    dV_c = lambda z: 1.0 / (z ** 2)
    dV_y = lambda z: Z_YUKAWA * np.exp(-z) * (1.0 / z + 1.0 / (z ** 2))
    zs_1d = np.linspace(0.1, 30.0, 3000)

    def solve_1d_ax(Vf, dVf, E_r, F):
        k2 = lambda z: 2.0 * (E_r - Vf(z) + F * z)
        vals = np.array([k2(z) for z in zs_1d])
        neg = np.where(vals < 0)[0]
        if len(neg) == 0:
            return None
        z1 = optimize.brentq(k2, zs_1d[neg[0] - 1], zs_1d[neg[0]])
        z2 = optimize.brentq(k2, zs_1d[neg[-1]], zs_1d[neg[-1] + 1])
        zR = z2 + max(35.0, 20.0 / (F ** (1.0 / 3.0)))
        kR = np.sqrt(k2(zR))
        dkR = 2.0 * (F - dVf(zR)) / (2.0 * kR)
        yR = [1.0 / np.sqrt(kR), (1.0 / np.sqrt(kR)) * (1j * kR - dkR / (2.0 * kR))]
        sol = integrate.solve_ivp(lambda z, y: [y[1], -k2(z) * y[0]], [zR, z1], yR, method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True)
        phi0 = np.angle(sol.sol(z1)[0]) + 0.5 * np.pi
        u = lambda z: (np.exp(-1j * phi0) * sol.sol(z)[0]).real
        v = lambda z: -(np.exp(-1j * phi0) * sol.sol(z)[0]).imag
        ty, _ = integrate.quad(lambda z: 2.0 * (u(z) ** 2), z1, z2, limit=200)
        tz, _ = integrate.quad(lambda z: 2.0 * u(z) * v(z), z1, z2, limit=200)
        return z1, z2, ty * AU_TO_AS, tz * AU_TO_AS

    for I_14 in [1.00, 1.65, 1.95, 2.65]:
        F_max, Ec, Ey, *_ = sainadh_res[I_14]
        rc = solve_1d_ax(V_coul, dV_c, Ec.real, F_max)
        ry = solve_1d_ax(V_yuk, dV_y, Ey.real, F_max)
        if rc is not None:
            pct = 100.0 * (rc[2] - ry[2]) / ry[2]
            print(
                f"  I={I_14:.2f}e14 (F={F_max:.5f}): 1D-ax Coul=[{rc[0]:.2f},{rc[1]:.2f}] ty={rc[2]:5.2f}as tz={rc[3]:6.2f}as | "
                f"1D-ax Yuk=[{ry[0]:.2f},{ry[1]:.2f}] ty={ry[2]:5.2f}as tz={ry[3]:6.2f}as | diff={pct:+5.1f}%"
            )
            if I_14 == 1.95:
                assert -21.0 < pct < -18.5
        else:
            print(f"  I={I_14:.2f}e14 (F={F_max:.5f}): 1D-ax Coul OVER THE BARRIER (2*sqrt(F)={2*np.sqrt(F_max):.4f} > |E_c|={-Ec.real:.4f})")

    # 2D. Independent Full Non-Adiabatic 6-Channel 3D Real-Space Robin Gamow-Siegert Variational Cross-Check
    #     at Sainadh benchmark I=1.95e14 (F=0.057084 au) + converged 3D Spherical-Harmonic CS check
    print("\nIndependent Non-Adiabatic 3D Real-Space Robin Gamow-Siegert Variational Check (I=1.95e14, F=0.057084 au):")
    F_ref = sainadh_res[1.95][0]
    Ec_ref, Ey_ref = sainadh_res[1.95][1], sainadh_res[1.95][2]
    ty_c_ref, ty_y_ref = sainadh_res[1.95][3] * AU_TO_AS, sainadh_res[1.95][5] * AU_TO_AS

    sol_c_rob = make_3d_robin_solver(True, F_ref, n_ch=1, N_eta=110, eta_R=45.0)
    sol_y_rob = make_3d_robin_solver(False, F_ref, n_ch=6, N_eta=110, eta_R=45.0)
    Ec_r, Ac_r, vc_r, _, e2c_r = sol_c_rob(Ec_ref)
    Ey_r, Ay_r, vy_r, fracs_y, e2y_r = sol_y_rob(Ey_ref)
    assert abs(Ec_r - Ec_ref) < 1e-6 and abs(Ey_r - Ey_ref) < 1e-5
    assert fracs_y[0] > 0.9998
    print(f"  3D Coulomb Robin vs SphCS: E={Ec_r.real:.9f}-i*{-Ec_r.imag:.6e} (diff={abs(Ec_r-Ec_ref):.2e}, eta2={e2c_r:.3f})")
    print(f"  3D Yukawa  Robin vs SphCS: E={Ey_r.real:.9f}-i*{-Ey_r.imag:.6e} (diff={abs(Ey_r-Ey_ref):.2e}, eta2={e2y_r:.3f}, m=0 flux={100*fracs_y[0]:.4f}%)")

    def eval_rob_var(label, solver, E0, v0, M_func, dV=1e-5):
        Ep, Ap, *_ = solver(E0, M_func, +dV, v_init=v0)
        Em, Am, *_ = solver(E0, M_func, -dV, v_init=v0)
        P_b = (Ep.real - Em.real) / (2.0 * dV)
        G0 = -2.0 * E0.imag
        tz_gam = -0.5 * ((-2.0 * Ep.imag + 2.0 * Em.imag) / (2.0 * dV)) / G0 * AU_TO_AS
        dlnA = (np.log(Ap) - np.log(Am)) / (2.0 * dV)
        ty_a, tz_a = -dlnA.imag * AU_TO_AS, -dlnA.real * AU_TO_AS
        print(f"  {label:32s}: P_b={P_b:+.2e} | tz(Gamma)={tz_gam:6.2f} as | A_exit: ty={ty_a:6.2f} as, tz={tz_a:6.2f} as")
        return ty_a, tz_a, tz_gam

    sbox = lambda eta, a, b, w=0.15: 0.25 * (1.0 + np.tanh((eta - a) / w)) * (1.0 + np.tanh((b - eta) / w))
    ty_c_var, _, _ = eval_rob_var("Own 3D outer bar Coul [6,15.62]", sol_c_rob, Ec_r, vc_r, lambda xi, eta: sbox(eta, 6.0, e2c_r))
    ty_y_var, _, _ = eval_rob_var("Own 3D outer bar Yuk  [6,19.42]", sol_y_rob, Ey_r, vy_r, lambda xi, eta: sbox(eta, 6.0, e2y_r))
    assert abs(ty_c_var - ty_c_ref) / ty_c_ref < 0.025
    assert abs(ty_y_var - ty_y_ref) / ty_y_ref < 0.01

    # Identical fixed 3D radial Gaussian probes M_G(r) = exp(-((r - r_c)/1.5)^2):
    # Explicitly quantify strong probe-location dependence of tau_y (localized in exit Airy layer) vs bulk tau_z!
    print("  Identical fixed 3D radial Gaussian probes M_G(r) = exp(-((r - r_c)/1.5)^2):")
    fixed_ty = {}
    tz_y_rc55_rob = None
    for rc_g in [5.5, 7.5, 9.5]:
        M_G_par = lambda xi, eta, rc=rc_g: np.exp(-(((0.5 * (xi + eta) - rc) / 1.5) ** 2))
        ty_c_g, _, _ = eval_rob_var(f"  r_c={rc_g:.1f} | 3D Coulomb H", sol_c_rob, Ec_r, vc_r, M_G_par)
        ty_y_g, _, tzg_y = eval_rob_var(f"  r_c={rc_g:.1f} | 3D Yukawa  H", sol_y_rob, Ey_r, vy_r, M_G_par)
        fixed_ty[rc_g] = (ty_c_g, ty_y_g)
        if rc_g == 5.5:
            tz_y_rc55_rob = tzg_y
    assert fixed_ty[5.5][1] < 2.0 and fixed_ty[7.5][1] < 20.0 and fixed_ty[9.5][1] > 70.0
    print(
        f"  Fixed-probe location dependence (tau_y localized near each exit z_ex=eta2/2: Coul 7.81 vs Yuk 9.71 au): "
        f"r_c=5.5 -> Yuk {fixed_ty[5.5][1]:.2f} vs Coul {fixed_ty[5.5][0]:.2f} as; "
        f"r_c=7.5 -> Yuk {fixed_ty[7.5][1]:.2f} vs Coul {fixed_ty[7.5][0]:.2f} as; "
        f"r_c=9.5 -> Yuk {fixed_ty[9.5][1]:.2f} vs Coul {fixed_ty[9.5][0]:.2f} as [PASS]"
    )

    # Cross-check r_c=5.5, w=1.5 against converged 3D spherical-harmonic CS (Nr=70, Lmax=22, phi=0.25):
    M_G_r = lambda r: np.exp(-(((r - 5.5) / 1.5) ** 2))
    dV = 1e-5
    E0_y22 = solve_3d_stark(V_yuk, F_ref, None, 0.0, Nr=70, Lmax=22, r_max=42.0, phi=0.25, E_target=Ey_ref)
    Ep_y22 = solve_3d_stark(V_yuk, F_ref, M_G_r, +dV, Nr=70, Lmax=22, r_max=42.0, phi=0.25, E_target=E0_y22)
    Em_y22 = solve_3d_stark(V_yuk, F_ref, M_G_r, -dV, Nr=70, Lmax=22, r_max=42.0, phi=0.25, E_target=E0_y22)
    tz_y_sph22 = -0.5 * ((-2.0 * Ep_y22.imag + 2.0 * Em_y22.imag) / (2.0 * dV)) / (-2.0 * E0_y22.imag) * AU_TO_AS
    E0_c16 = solve_3d_stark(V_coul, F_ref, None, 0.0, Nr=60, Lmax=16, r_max=40.0, phi=0.20, E_target=Ec_ref)
    Ep_c16 = solve_3d_stark(V_coul, F_ref, M_G_r, +dV, Nr=60, Lmax=16, r_max=40.0, phi=0.20, E_target=E0_c16)
    Em_c16 = solve_3d_stark(V_coul, F_ref, M_G_r, -dV, Nr=60, Lmax=16, r_max=40.0, phi=0.20, E_target=E0_c16)
    tz_c_sph16 = -0.5 * ((-2.0 * Ep_c16.imag + 2.0 * Em_c16.imag) / (2.0 * dV)) / (-2.0 * E0_c16.imag) * AU_TO_AS
    assert abs(tz_y_sph22 - tz_y_rc55_rob) / tz_y_rc55_rob < 0.002
    print(f"  Converged 3D SphCS cross-check (r_c=5.5, w=1.5): Coul tz={tz_c_sph16:.2f} as, Yuk tz={tz_y_sph22:.2f} as (vs Robin {tz_y_rc55_rob:.2f} as, diff={abs(tz_y_sph22-tz_y_rc55_rob):.2f} as) [PASS]")

    # 2E. 3D Parabolic Coulomb near-exit spatial-phase excess tau_phase^(3D)(eta) - t_cl(eta)
    print(f"\n3D Parabolic Coulomb Near-Exit Spatial-Phase Excess vs Universal 1D Airy ({drop_1d_1lF:.2f}% at +1*ell_F):")
    hE = 2e-5
    eta_inf = 140.0
    for I_14 in [1.65, 1.95, 2.65, 3.90]:
        F, Ec, _, ty_c, _, _, _, eta1, eta2, _, _, Z2, xi_tr = sainadh_res[I_14]
        Er = Ec.real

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
        drop_3d = 100.0 * (1.0 - ex1 / ex0)
        assert abs(ex_inf * AU_TO_AS) < 5e-3
        assert 2.7 < ex0 / ty_c < 3.2
        assert abs(drop_3d - drop_1d_1lF) < 1.0  # Both ~89% (within 1% of universal Airy 89.00%)
        print(
            f"  I={I_14:.2f}e14 (F={F:.5f}, l_F={l_F:.2f} au): tau_Ly_3D={ty_c*AU_TO_AS:5.2f} as | "
            f"tau_phase(eta2)={ex0*AU_TO_AS:6.2f} as (ratio={ex0/ty_c:.3f}) | "
            f"+1*lF={ex1*AU_TO_AS:5.2f} as (drop={drop_3d:.2f}%) | +3*lF={ex3*AU_TO_AS:4.2f} as | inf={ex_inf*AU_TO_AS:+.4f} as"
        )
    print("Section 2 assertions: ALL PASSED.")


# ==============================================================================
# SECTION 3: Deep-Tunneling Breakdown of Maier et al. (2026) Eq. (27) / arXiv Eq. (39)
# ==============================================================================
def run_section_3():
    banner("SECTION 3: DEEP-TUNNELING BREAKDOWN OF MAIER ET AL. (2026) EQ. (27) / ARXIV EQ. (39)")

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
    U_yuk = lambda r: -Z_YUKAWA * np.exp(-r) / r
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
            rat = am_k[ki] / ap_k[ki]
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
    eEx_all = np.exp(-0.5j * Ex_t[:, None] * x1d[None, :] * dt)
    eEy_all = np.exp(-0.5j * Ey_t[:, None] * x1d[None, :] * dt)
    eEx_pair = eEx_all[:-1] * eEx_all[1:]
    eEy_pair = eEy_all[:-1] * eEy_all[1:]
    mask_ion = 1.0 - np.exp(-((R / 12.0) ** 6))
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

        exp_V = np.exp(-0.5j * V_2d * dt)
        psi = psi0.copy()
        psi_hist = np.empty((nt + 1, N, N), dtype=np.complex128)
        psi_hist[0] = psi
        for n in range(nt):
            eV = exp_V * (eEx_all[n][:, None] * eEy_all[n][None, :])
            psi = psi * eV
            psi = fft2(psi, overwrite_x=True)
            psi *= exp_T
            psi = ifft2(psi, overwrite_x=True)
            psi *= eV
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
        inv_den = (dx * dx) / denom
        exp_Vb = np.conj(exp_V)
        M5_2d = np.ascontiguousarray(np.stack([M_loc, M_fixed, X * m_core, X * M_bar, X * m_cont], axis=0).reshape(5, N * N))
        T_loc = 0.0j
        T_fix = 0.0j
        D2_core = 0.0j
        D2_bar = 0.0j
        D2_cont = 0.0j
        max_sr = 0.0
        for n in range(nt, -1, -1):
            wt = 0.5 if (n == 0 or n == nt) else 1.0
            w_flat = np.conj(phi_b.ravel()) * psi_hist[n].ravel()
            max_sr = max(max_sr, abs(np.sum(w_flat) * inv_den - 1.0))
            dots = (M5_2d @ w_flat) * (wt * dt * inv_den)
            T_loc += dots[0]
            T_fix += dots[1]
            f2n = f2_vert[n]
            D2_core += f2n * dots[2]
            D2_bar += f2n * dots[3]
            D2_cont += f2n * dots[4]
            if n > 0:
                eVb = exp_Vb * (np.conj(eEx_all[n - 1])[:, None] * np.conj(eEy_all[n - 1])[None, :])
                phi_b = phi_b * eVb
                phi_b = fft2(phi_b, overwrite_x=True)
                phi_b *= exp_T_b
                phi_b = ifft2(phi_b, overwrite_x=True)
                phi_b *= eVb

        wL = 2e-4
        a_pm = []
        phi_f = mask_ion * np.exp(1j * (px_pk * X + py_pk * Y)) / (2.0 * np.pi)
        eM_half = np.exp(-0.25j * wL * M_loc * dt)
        for sgn in (-1.0, +1.0):
            eV_s = exp_V * (eM_half if sgn > 0 else np.conj(eM_half))
            eV_s2 = eV_s * eV_s
            psi_s = psi0 * (eV_s * (eEx_all[0][:, None] * eEy_all[0][None, :]))
            for n in range(nt):
                psi_s = fft2(psi_s, overwrite_x=True)
                psi_s *= exp_T
                psi_s = ifft2(psi_s, overwrite_x=True)
                if n < nt - 1:
                    psi_s *= eV_s2 * (eEx_pair[n][:, None] * eEy_pair[n][None, :])
                else:
                    psi_s *= eV_s * (eEx_all[nt - 1][:, None] * eEy_all[nt - 1][None, :])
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
    assert Tf_c.real > Tf_y.real > 0.0 and Tl_y.real > Tl_c.real > 0.0
    print(
        f"\n  2D Pulsed Probe-Dependence Summary: M_loc (barrier-adapted) Coul/Yuk = {Tl_c.real/Tl_y.real:.3f} "
        f"vs M_fixed (x=-5.5, w=1.5) Coul/Yuk = {Tf_c.real/Tf_y.real:.3f} (ordering depends on probe placement)."
    )
    print("Section 6 assertions: ALL PASSED.")


# ==============================================================================
# SECTION 7: Converged Exact Unitary 3D Pulsed Axisymmetric TDSE
#            (7A: Plane-Wave Aliasing Diagnosis; 7B: Exact Hermitian 4th-Order
#             Muller-Numerov 3D TDSE with Exact Incoming Scattering States
#             psi_{p zhat}^{(-)}, dr/Lmax Convergence, T_free, & 3D Pauli Checks)
# ==============================================================================
def make_3d_quad_grid(Nr, R_max, dr0=0.015):
    ds = 1.0 / (Nr + 1)
    c1 = dr0 / ds
    c2 = R_max - c1
    s = (np.arange(Nr) + 1.0) * ds
    r = c1 * s + c2 * (s ** 2)
    rp = c1 + 2.0 * c2 * s
    s_half = (np.arange(Nr + 1) + 0.5) * ds
    rp_half = c1 + 2.0 * c2 * s_half
    inv_sqrt_rp = 1.0 / np.sqrt(rp)
    w_half = 0.5 / (rp_half * (ds ** 2))
    T_diag = (w_half[:-1] + w_half[1:]) * (inv_sqrt_rp ** 2)
    T_off = -w_half[1:-1] * inv_sqrt_rp[:-1] * inv_sqrt_rp[1:]
    return ds, r, rp, T_diag, T_off


def make_3d_ang_ops(Lmax):
    nL = Lmax + 1
    xq, wq = np.polynomial.legendre.leggauss(nL)
    T_f = np.empty((nL, nL), dtype=np.float64)
    for l in range(nL):
        T_f[l, :] = np.sqrt(wq * (2 * l + 1) / 2.0) * special.eval_legendre(l, xq)
    assert np.max(np.abs(T_f @ T_f.T - np.eye(nL))) < 1e-13
    return nL, xq, wq, np.ascontiguousarray(T_f, dtype=np.float64), np.ascontiguousarray(T_f.T, dtype=np.float64)


def exact_s_cusp_gamma(dr, V_fn, Z):
    """
    Energy-independent exact E=0 s-wave cusp parameter gamma0 for Muller-Numerov 4th-order
    radial discretization H_l = M_l^{-1} D_l + V_l with M_l = I - (dr^2 / 6) D_l.
    Preserves [M_l, D_l] = 0 identically => H_l is exact real symmetric (unitarity to 1e-15).
    """
    r0 = 1e-5
    C0 = V_fn(1e-6) + Z / 1e-6
    c2 = (Z * Z + C0) / 3.0
    u0 = r0 - Z * (r0 ** 2) + c2 * (r0 ** 3)
    du0 = 1.0 - 2.0 * Z * r0 + 3.0 * c2 * (r0 ** 2)
    sol = integrate.solve_ivp(
        lambda rr, y: [y[1], 2.0 * V_fn(rr) * y[0]],
        [r0, 2.0 * dr], [u0, du0], method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True
    )
    u1, u2 = sol.sol(dr)[0], sol.sol(2.0 * dr)[0]
    V1, V2 = V_fn(dr), V_fn(2.0 * dr)
    inv2 = 0.5 / (dr * dr)
    return float(((2.0 * inv2 + (10.0 / 12.0) * V1) * u1 + (-inv2 + V2 / 12.0) * u2) / ((inv2 - V1 / 12.0) * u1))


def solve_numerov_bound(Nr, dr, D_d, M_d, V_l, E_guess=-0.5):
    """Solve bound eigenstate of Hermitian H_l = M_l^{-1} D_l + V_l via tridiagonal shift-invert."""
    inv2dr2 = 0.5 / (dr * dr)
    m_off = 1.0 / 12.0
    d_off = -inv2dr2
    Vm = V_l - E_guess
    A = sparse.diags([d_off + m_off * Vm[:-1], D_d + M_d * Vm, d_off + m_off * Vm[1:]], [-1, 0, 1], format="csc")
    lu = splu(A)
    r = (np.arange(Nr) + 1.0) * dr
    u = r * np.exp(-0.5 * r)
    u /= np.sqrt(np.sum(u ** 2) * dr)
    for _ in range(25):
        Mu = M_d * u
        Mu[:-1] += m_off * u[1:]
        Mu[1:] += m_off * u[:-1]
        u_new = lu.solve(Mu)
        u_new /= np.sqrt(np.sum(u_new ** 2) * dr)
        if u_new[0] < 0:
            u_new = -u_new
        if np.linalg.norm(u_new - u) < 1e-14:
            u = u_new
            break
        u = u_new
    M_mat = sparse.diags([np.full(Nr - 1, m_off), M_d, np.full(Nr - 1, m_off)], [-1, 0, 1], format="csc")
    Du = D_d * u
    Du[:-1] += d_off * u[1:]
    Du[1:] += d_off * u[:-1]
    Hu = splu(M_mat).solve(Du) + V_l * u
    E0 = float(np.sum(u * Hu) * dr)
    res = float(np.sqrt(np.sum((Hu - E0 * u) ** 2) * dr))
    return E0, u, res


def build_numerov_3d_scattering_phi_l(p, V_func, Z_asymp, r, dr, D_diags, M_diags, V_ls, nL):
    """
    Construct the exact discrete incoming 3D scattering eigenstate psi_{p zhat}^{(-)}
    of the 4th-order Hermitian Muller-Numerov Hamiltonian H_l = M_l^{-1} D_l + V_l
    directly in partial-wave space (zero angular quadrature aliasing, bound-state
    orthogonality to ~1e-15):
      (D_l + M_l (V_l - p^2/2)) u_{p,l} = 0.
    """
    Nr = len(r)
    E_p = 0.5 * p * p
    eta_C = -Z_asymp / p
    phi_l = np.zeros((nL, Nr), dtype=np.complex128)
    pref = 1.0 / ((2.0 * np.pi) ** 1.5)
    inv2dr2 = 0.5 / (dr * dr)
    d_off = -inv2dr2
    m_off = 1.0 / 12.0
    l_cut = min(nL, int(p * r[-1] + 25))
    for l in range(l_cut):
        Vm = V_ls[l] - E_p
        ad = D_diags[l] + M_diags[l] * Vm
        au = d_off + m_off * Vm[1:]
        al = d_off + m_off * Vm[:-1]
        u = np.zeros(Nr, dtype=np.float64)
        u[0] = 1e-100
        u[1] = -ad[0] * u[0] / au[0]
        for j in range(1, Nr - 1):
            u[j + 1] = -(ad[j] * u[j] + al[j - 1] * u[j - 1]) / au[j]
            if abs(u[j + 1]) > 1e50:
                u[:j + 2] *= 1e-50

        r_tp = np.sqrt(l * (l + 1.0)) / p
        R_need = max(r[-1], 1.5 * r_tp + 25.0)
        if R_need <= r[-1] + 1e-9:
            idx_fit = np.where(r > max(1.5 * r_tp + 5.0, r[-1] - 25.0))[0]
            r_m = r[idx_fit]
            f_m = u[idx_fit]
        else:
            n_ext = int(np.ceil((R_need + 25.0 - r[-1]) / dr)) + 2
            r_ext = r[-1] + (np.arange(n_ext) - 1) * dr
            k2_ext = p * p - 2.0 * V_func(r_ext) - l * (l + 1.0) / (r_ext ** 2)
            g_ext = (dr * dr / 12.0) * k2_ext
            f_ext = np.zeros(n_ext, dtype=np.float64)
            f_ext[0] = u[-2]
            f_ext[1] = u[-1]
            scale_tot = 1.0
            for j in range(1, n_ext - 1):
                f_ext[j + 1] = ((2.0 - 10.0 * g_ext[j]) * f_ext[j] - (1.0 + g_ext[j - 1]) * f_ext[j - 1]) / (1.0 + g_ext[j + 1])
                if abs(f_ext[j + 1]) > 1e50:
                    f_ext[:j + 2] *= 1e-50
                    scale_tot *= 1e-50
            u *= scale_tot
            idx_m = np.where(r_ext > R_need)[0]
            r_m = r_ext[idx_m]
            f_m = f_ext[idx_m]

        if Z_asymp == 0.0:
            jl = p * r_m * special.spherical_jn(l, p * r_m)
            yl = p * r_m * special.spherical_yn(l, p * r_m)
            coef, _, _, _ = np.linalg.lstsq(np.column_stack([jl, -yl]), f_m, rcond=None)
            amp = np.hypot(coef[0], coef[1])
            delta_l = np.arctan2(coef[1], coef[0])
            if amp > 0:
                c_l = pref * np.sqrt(4.0 * np.pi * (2 * l + 1)) * (1j ** l) * np.exp(-1j * delta_l) / p
                phi_l[l] = c_l * (u / amp)
        else:
            sigma_l = float(special.loggamma(l + 1.0 + 1j * eta_C).imag)
            # 4th-order centered derivative on uniform step dr (O(dr^4) ~ 1e-6 accuracy)
            df = (-f_m[4:] + 8.0 * f_m[3:-1] - 8.0 * f_m[1:-3] + f_m[:-4]) / (12.0 * dr)
            rc = r_m[2:-2]
            fc = f_m[2:-2]
            k2 = p * p + 2.0 * Z_asymp / rc - l * (l + 1.0) / (rc ** 2)
            kl = np.sqrt(k2)
            dk_2k = (-Z_asymp / (rc ** 2) + l * (l + 1.0) / (rc ** 3)) / (2.0 * k2)
            amp = np.sqrt(np.median((kl / p) * (fc ** 2) + ((df + dk_2k * fc) ** 2) / (p * kl)))
            # Regular Coulomb F_l(eta, p*r) > 0 strictly on (0, r_tp^C]; lock sign at r_tp^C
            if l == 0:
                j_sgn = 0
            else:
                r_tp_c = (-Z_asymp + np.sqrt(Z_asymp * Z_asymp + (p * p) * l * (l + 1.0))) / (p * p)
                j_sgn = min(Nr - 1, max(0, int(round(r_tp_c / dr)) - 1))
            sgn = 1.0 if u[j_sgn] > 0 else -1.0
            if amp > 0:
                c_l = pref * np.sqrt(4.0 * np.pi * (2 * l + 1)) * (1j ** l) * np.exp(-1j * sigma_l) / p
                phi_l[l] = c_l * ((sgn / amp) * u)
    return phi_l


def build_unaliased_pw_phi_l(p, r, rp, mask_r, nL):
    """Exact unaliased partial-wave expansion of mask_r * exp(i p z) / (2 pi)^(3/2)."""
    pref = 1.0 / ((2.0 * np.pi) ** 1.5)
    sqrt_rp = np.sqrt(rp) if rp is not None else 1.0
    phi_l = np.zeros((nL, len(r)), dtype=np.complex128)
    for l in range(nL):
        phi_l[l] = pref * np.sqrt(4.0 * np.pi * (2 * l + 1)) * (1j ** l) * special.spherical_jn(l, p * r) * r * sqrt_rp * mask_r
    return phi_l


def run_section_7():
    banner("SECTION 7: CONVERGED 3D PULSED AXISYMMETRIC TDSE (EXACT SCATTERING STATES + ALIASING AUDIT)")
    t0 = time.time()

    omega = lambda_nm_to_omega_au(770.0)
    T_cyc = 2.0 * np.pi / omega
    T_p = 1.5 * T_cyc
    t_mid = 0.5 * T_p
    F0 = 0.057084
    A0 = F0 / omega
    dt = 0.10
    nt = int(round(T_p / dt))
    dt_p = T_p / nt
    times = (np.arange(nt) + 0.5) * dt_p
    tau = times - t_mid
    f_env = np.cos(np.pi * tau / T_p) ** 4
    df_env = -4.0 * (np.pi / T_p) * (np.cos(np.pi * tau / T_p) ** 3) * np.sin(np.pi * tau / T_p)
    F_t = A0 * (df_env * np.sin(omega * tau) + omega * f_env * np.cos(omega * tau))
    t_vert = np.arange(nt + 1) * dt_p - t_mid
    g_peak = np.exp(-((t_vert / (0.20 * T_cyc)) ** 6))
    gate_idx = np.where(g_peak > 1e-18)[0]
    n_gate_min, n_gate_max = int(gate_idx[0]), int(gate_idx[-1])

    Vc_fn = lambda rr: -1.0 / rr
    Vy_fn = lambda rr: -Z_YUKAWA * np.exp(-rr) / rr

    # --- 7A. Plane-Wave Aliasing Diagnosis (Reproducing Reviewer's Check on Original R_max=120, Nr=360 Grid) ---
    print("7A. Plane-Wave Aliasing Diagnosis (original R_max=120, Nr=360, unaliased partial-wave j_l at Lmax=48):")
    Nr7a, R_max7a, dr0_7a, Lmax7a = 360, 120.0, 0.025, 48
    ds7a, r7a, rp7a, T_diag7a, T_off7a = make_3d_quad_grid(Nr7a, R_max7a, dr0=dr0_7a)
    nL7a, xq7a, _, T_ang7a, T_angT7a = make_3d_ang_ops(Lmax7a)
    Ntot7a = nL7a * Nr7a
    Z_2d7a = r7a[None, :] * xq7a[:, None]
    Rho_2d7a = r7a[None, :] * np.sqrt(np.maximum(0.0, 1.0 - xq7a[:, None] ** 2))
    M3_flat7a = np.stack([
        np.exp(-(((Z_2d7a - 5.5) / 1.5) ** 2) - ((Rho_2d7a / 4.0) ** 2)),
        np.exp(-(((Z_2d7a - 6.5) / 1.5) ** 2) - ((Rho_2d7a / 4.0) ** 2)),
        np.exp(-(((Z_2d7a - 8.5) / 1.5) ** 2) - ((Rho_2d7a / 4.0) ** 2)),
    ], axis=0).reshape(3, Ntot7a)
    mask_r7a = 1.0 - np.exp(-((r7a / 12.0) ** 6))
    phi_pw90_7a = build_unaliased_pw_phi_l(0.90, r7a, rp7a, mask_r7a, nL7a)
    p_scan7a = np.linspace(0.20, 1.40, 25)
    phi_scan7a = [build_unaliased_pw_phi_l(pv, r7a, rp7a, mask_r7a, nL7a) for pv in p_scan7a]
    eV_fwd7a = np.exp(+0.5j * F_t[:, None, None] * Z_2d7a[None, :, :] * dt_p)

    def run_7a_quad(V_fn):
        V_r = V_fn(r7a)
        _, vec = eigh_tridiagonal(T_diag7a + V_r, T_off7a, select="i", select_range=(0, 0))
        u0 = vec[:, 0]
        u0 = (u0 if u0[0] > 0 else -u0) / np.sqrt(np.sum(u0 ** 2) * ds7a)
        H_diag = np.empty((nL7a, Nr7a), dtype=np.float64)
        dl_f = np.zeros(Ntot7a - 1, dtype=np.complex128)
        dm_f = np.empty(Ntot7a, dtype=np.complex128)
        du_f = np.zeros(Ntot7a - 1, dtype=np.complex128)
        dl_b = np.zeros(Ntot7a - 1, dtype=np.complex128)
        dm_b = np.empty(Ntot7a, dtype=np.complex128)
        du_b = np.zeros(Ntot7a - 1, dtype=np.complex128)
        c = 0.5j * dt_p
        for l in range(nL7a):
            hd = T_diag7a + 0.5 * l * (l + 1) / (r7a ** 2) + V_r
            H_diag[l] = hd
            i0, i1 = l * Nr7a, (l + 1) * Nr7a
            dm_f[i0:i1] = 1.0 + c * hd
            dm_b[i0:i1] = 1.0 - c * hd
            dl_f[i0:i1 - 1] = c * T_off7a
            du_f[i0:i1 - 1] = c * T_off7a
            dl_b[i0:i1 - 1] = -c * T_off7a
            du_b[i0:i1 - 1] = -c * T_off7a
        gt_f = zgttrf(dl_f, dm_f, du_f)
        gt_b = zgttrf(dl_b, dm_b, du_b)

        def step1(u_l, gt, sgn):
            cs = -0.5j * sgn * dt_p
            rhs = (1.0 + cs * H_diag) * u_l
            rhs[:, :-1] += (cs * T_off7a)[None, :] * u_l[:, 1:]
            rhs[:, 1:] += (cs * T_off7a)[None, :] * u_l[:, :-1]
            return zgttrs(gt[0], gt[1], gt[2], gt[3], gt[4], rhs.ravel(), overwrite_b=1)[0].reshape(nL7a, Nr7a)

        u_q = (T_angT7a @ np.vstack([u0[None, :], np.zeros((nL7a - 1, Nr7a), dtype=np.complex128)]).view(np.float64)).view(np.complex128)
        u_q_gate = np.empty((n_gate_max - n_gate_min + 1, nL7a, Nr7a), dtype=np.complex128)
        for n in range(nt):
            eV = eV_fwd7a[n]
            u_l = (T_ang7a @ (u_q * eV).view(np.float64)).view(np.complex128)
            u_q = (T_angT7a @ step1(u_l, gt_f, +1.0).view(np.float64)).view(np.complex128) * eV
            if n_gate_min <= n + 1 <= n_gate_max:
                u_q_gate[n + 1 - n_gate_min] = u_q
        u_q_end = u_q.copy()
        u_l_end = (T_ang7a @ u_q_end.view(np.float64)).view(np.complex128)

        phi_b = (T_angT7a @ phi_pw90_7a.view(np.float64)).view(np.complex128)
        denom = np.sum(np.conj(phi_b) * u_q_end) * ds7a
        Tg_3 = np.zeros(3, dtype=np.complex128)
        for n in range(nt, n_gate_min - 1, -1):
            wt = 0.5 if (n == 0 or n == nt) else 1.0
            g_dt = wt * g_peak[n] * dt_p
            if g_dt > 1e-18:
                Tg_3 += g_dt * (M3_flat7a @ (u_q_gate[n - n_gate_min].ravel() * phi_b.ravel().conj())) * (ds7a / denom)
            if n > n_gate_min:
                eVb = np.conj(eV_fwd7a[n - 1])
                u_l = (T_ang7a @ (phi_b * eVb).view(np.float64)).view(np.complex128)
                phi_b = (T_angT7a @ step1(u_l, gt_b, -1.0).view(np.float64)).view(np.complex128) * eVb
        pw_probs = [abs(np.sum(np.conj(ph) * u_l_end) * ds7a) ** 2 for ph in phi_scan7a]
        return p_scan7a[int(np.argmax(pw_probs))], float(abs(denom) ** 2), Tg_3 * AU_TO_AS

    for name, V_fn in [("3D Coul", Vc_fn), ("3D Yuk ", Vy_fn)]:
        p_pk_pw, P90, Tg3 = run_7a_quad(V_fn)
        assert abs(p_pk_pw - 0.20) < 0.06
        if "Coul" in name:
            assert -26.0 < Tg3[0].real < -23.5 and -22.5 < Tg3[1].real < -20.0 and -14.0 < Tg3[2].real < -11.5
        else:
            assert 24.0 < Tg3[0].real < 26.5 and 21.5 < Tg3[1].real < 24.0 and 19.5 < Tg3[2].real < 22.0
        print(
            f"  {name} unaliased PW (Lmax=48): p_pk([0.2,1.4])={p_pk_pw:.2f}, P(0.90)={P90:.3e} | "
            f"Gated in/mid/out ty=({Tg3[0].real:+6.2f}, {Tg3[1].real:+6.2f}, {Tg3[2].real:+6.2f}) as, "
            f"tz=({-Tg3[0].imag:+6.2f}, {-Tg3[1].imag:+6.2f}, {-Tg3[2].imag:+6.2f}) as"
        )
    del eV_fwd7a, phi_scan7a
    print(f"  [7A reproduced reviewer's converged Lmax=56..140 PW values in {time.time()-t0:.1f}s]")

    # --- 7B. Converged Exact Hermitian 4th-Order Muller-Numerov 3D TDSE + Exact Incoming Scattering States ---
    # Precompute factored exact eV tables per (R_max, dr, Lmax) shared across Coulomb & Yukawa:
    # r_j = (j+1)*dr = r_hi[a] + r_lo[b] => exp(i*c*x*r_j) = exp(i*c*x*r_hi[a]) * exp(i*c*x*r_lo[b]) to 1.5e-16
    # with ~40x less RAM and ~100x fewer complex exponentials than materializing (nt, nL, Nr).
    grid_cache = {}

    def get_numerov_grid(R_max, dr, Lmax):
        key = (R_max, dr, Lmax)
        if key not in grid_cache:
            Nr = int(round(R_max / dr))
            r = (np.arange(Nr) + 1.0) * dr
            nL, xq, _, T_ang, T_angT = make_3d_ang_ops(Lmax)
            B = 40 if (Nr % 40 == 0) else Nr
            A = Nr // B
            r_lo = (np.arange(B) + 1.0) * dr
            r_hi = np.arange(A) * (B * dr)
            fac = (+0.5j * dt_p) * F_t
            p_lo = np.exp(fac[:, None, None] * (xq[None, :, None] * r_lo[None, None, :]))
            p_hi = np.exp(fac[:, None, None] * (xq[None, :, None] * r_hi[None, None, :]))
            R_2d = r[None, :]
            X_2d = xq[:, None]
            Z_2d = R_2d * X_2d
            Rho_2d = R_2d * np.sqrt(np.maximum(0.0, 1.0 - X_2d ** 2))
            Eta_2d = R_2d + Z_2d
            M_in = np.exp(-(((Z_2d - 5.5) / 1.5) ** 2) - ((Rho_2d / 4.0) ** 2))
            M_mid = np.exp(-(((Z_2d - 6.5) / 1.5) ** 2) - ((Rho_2d / 4.0) ** 2))
            M_out = np.exp(-(((Z_2d - 8.5) / 1.5) ** 2) - ((Rho_2d / 4.0) ** 2))
            grid_cache[key] = (Nr, r, nL, xq, T_ang, T_angT, p_lo, p_hi, Eta_2d, M_in, M_mid, M_out)
        return grid_cache[key]

    def solve_3d_numerov_system(R_max, dr, Lmax, V_fn, Z_cusp, eta_out, full_hist=True):
        Nr, r, nL, xq, T_ang, T_angT, p_lo, p_hi, Eta_2d, M_in, M_mid, M_out = get_numerov_grid(R_max, dr, Lmax)
        V_r = V_fn(r)
        inv2dr2 = 0.5 / (dr * dr)
        m_off = 1.0 / 12.0
        d_off = -inv2dr2
        gamma0 = exact_s_cusp_gamma(dr, V_fn, Z_cusp)

        # Pre-scale factored CN matrices by 6:
        # Exact Cayley identity: 2*(M +- cA)^{-1}(M u) - u = (6*(M +- cA))^{-1}(12*M u) - u,
        # where 12*M u = 10*u + u_+ + u_- (+ gamma0*u[0,0]), eliminating 3 full-array multiplies per step.
        D_diags, M_diags, V_ls = [], [], []
        Ntot = nL * Nr
        dl_f = np.zeros(Ntot - 1, dtype=np.complex128)
        dm_f = np.empty(Ntot, dtype=np.complex128)
        du_f = np.zeros(Ntot - 1, dtype=np.complex128)
        ab_f = np.zeros((4, Ntot), dtype=np.complex128, order="F")
        ab_b = np.zeros((4, Ntot), dtype=np.complex128, order="F")
        c = 0.5j * dt_p
        for l in range(nL):
            g = gamma0 if l == 0 else 0.0
            dd = np.full(Nr, 2.0 * inv2dr2, dtype=np.float64)
            dd[0] = (2.0 - g) * inv2dr2
            md = np.full(Nr, 10.0 / 12.0, dtype=np.float64)
            md[0] = (10.0 + g) / 12.0
            Vl = V_r + 0.5 * l * (l + 1.0) / (r ** 2)
            D_diags.append(dd)
            M_diags.append(md)
            V_ls.append(Vl)
            ad = dd + md * Vl
            au = d_off + m_off * Vl[1:]
            al = d_off + m_off * Vl[:-1]
            i0, i1 = l * Nr, (l + 1) * Nr
            dm_f_l = 6.0 * (md + c * ad)
            dm_b_l = 6.0 * (md - c * ad)
            dl_f_l = 6.0 * (m_off + c * al)
            du_f_l = 6.0 * (m_off + c * au)
            dl_b_l = 6.0 * (m_off - c * al)
            du_b_l = 6.0 * (m_off - c * au)
            dm_f[i0:i1] = dm_f_l
            dl_f[i0:i1 - 1] = dl_f_l
            du_f[i0:i1 - 1] = du_f_l
            ab_f[2, i0:i1] = dm_f_l
            ab_f[1, i0 + 1:i1] = du_f_l
            ab_f[3, i0:i1 - 1] = dl_f_l
            ab_b[2, i0:i1] = dm_b_l
            ab_b[1, i0 + 1:i1] = du_b_l
            ab_b[3, i0:i1 - 1] = dl_b_l

        gt_f = zgttrf(dl_f, dm_f, du_f)
        gb_f_lu, gb_f_piv, info_f = zgbtrf(ab_f, 1, 1)
        gb_b_lu, gb_b_piv, info_b = zgbtrf(ab_b, 1, 1)
        assert gt_f[5] == 0 and info_f == 0 and info_b == 0

        E0, u0, res0 = solve_numerov_bound(Nr, dr, D_diags[0], M_diags[0], V_ls[0], E_guess=-0.5)
        assert res0 < 1e-13

        M_own = 0.25 * (1.0 + np.tanh((Eta_2d - 5.0) / 0.4)) * (1.0 + np.tanh((eta_out - Eta_2d) / 0.4))
        M4_flat = np.stack([M_in, M_mid, M_out, M_own], axis=0).reshape(4, Ntot)

        def get_eV(n):
            return (p_hi[n, :, :, None] * p_lo[n, :, None, :]).reshape(nL, Nr)

        def get_eV_pair(n):
            return ((p_hi[n] * p_hi[n + 1])[:, :, None] * (p_lo[n] * p_lo[n + 1])[:, None, :]).reshape(nL, Nr)

        rhs1 = np.empty((nL, Nr), dtype=np.complex128)

        def step_at_1(u_l, gt):
            np.multiply(u_l, 10.0, out=rhs1)
            rhs1[0, 0] += gamma0 * u_l[0, 0]
            rhs1[:, :-1] += u_l[:, 1:]
            rhs1[:, 1:] += u_l[:, :-1]
            sol_v = zgttrs(gt[0], gt[1], gt[2], gt[3], gt[4], rhs1.ravel(), overwrite_b=1)[0].reshape(nL, Nr)
            return sol_v - u_l

        def step_at_batch(u_l_K, gb_lu, gb_piv, rhs_buf=None):
            K = u_l_K.shape[0]
            if rhs_buf is None:
                rhs_buf = np.empty_like(u_l_K)
            np.multiply(u_l_K, 10.0, out=rhs_buf)
            rhs_buf[:, 0, 0] += gamma0 * u_l_K[:, 0, 0]
            rhs_buf[:, :, :-1] += u_l_K[:, :, 1:]
            rhs_buf[:, :, 1:] += u_l_K[:, :, :-1]
            sol_v, _ = zgbtrs(gb_lu, 1, 1, rhs_buf.reshape(K, Ntot).T, gb_piv, overwrite_b=1)
            out = sol_v.T.reshape(K, nL, Nr)
            out -= u_l_K
            return out

        u0_q = (T_angT @ np.vstack([u0[None, :], np.zeros((nL - 1, Nr), dtype=np.complex128)]).view(np.float64)).view(np.complex128)
        u_q = u0_q.copy()
        if full_hist:
            u_q_hist = np.empty((nt + 1, nL, Nr), dtype=np.complex128)
            u_q_hist[0] = u_q
            u_q_gate = None
        else:
            u_q_hist = None
            u_q_gate = np.empty((n_gate_max - n_gate_min + 1, nL, Nr), dtype=np.complex128)
        for n in range(nt):
            eV = get_eV(n)
            u_l = (T_ang @ (u_q * eV).view(np.float64)).view(np.complex128)
            u_q = (T_angT @ step_at_1(u_l, gt_f).view(np.float64)).view(np.complex128) * eV
            if full_hist:
                u_q_hist[n + 1] = u_q
            elif n_gate_min <= n + 1 <= n_gate_max:
                u_q_gate[n + 1 - n_gate_min] = u_q
        u_q_end = u_q.copy()
        u_l_end = (T_ang @ u_q_end.view(np.float64)).view(np.complex128)
        norm_end = float(np.sum(np.abs(u_q_end) ** 2) * dr)
        edge_p = float(np.sum(np.abs(u_q_end[:, r > R_max - 15.0]) ** 2) * dr)
        top_l = float(np.sum(np.abs(u_l_end[-1, r > 12.0]) ** 2) * dr)

        def eval_tsv_batch(phi_l_list, check_full_sr=True, n_sr_keep=None, save_at_gate_max_idx=None):
            K = len(phi_l_list)
            phi_b = np.ascontiguousarray(np.stack(
                [(T_angT @ pl.view(np.float64)).view(np.complex128) for pl in phi_l_list], axis=0
            ))  # (K, nL, Nr)
            denoms = (phi_b.reshape(K, Ntot).conj() @ u_q_end.ravel()) * dr
            topL_ovs = np.array([float(abs(np.sum(np.conj(pl[-1]) * u_l_end[-1]) * dr) / abs(denoms[k])) for k, pl in enumerate(phi_l_list)])
            Tg_4 = np.zeros((4, K), dtype=np.complex128)
            n_sr = K if n_sr_keep is None else n_sr_keep
            max_sr = np.zeros(K, dtype=np.float64)
            inv_den = dr / denoms
            rhs_buf = np.empty_like(phi_b)
            phi_saved = None

            if not check_full_sr:
                # Exact merged-half-step propagation from nt down to n_gate_max (g_peak == 0 for n > n_gate_max)
                phi_b *= np.conj(get_eV(nt - 1))[None, :, :]
                for m in range(nt - 1, n_gate_max - 1, -1):
                    u_l_K = (T_ang @ phi_b.view(np.float64)).view(np.complex128)
                    u_l_K = step_at_batch(u_l_K, gb_b_lu, gb_b_piv, rhs_buf)
                    phi_b = (T_angT @ u_l_K.view(np.float64)).view(np.complex128)
                    if m > n_gate_max:
                        phi_b *= np.conj(get_eV_pair(m - 1))[None, :, :]
                    else:
                        phi_b *= np.conj(get_eV(n_gate_max))[None, :, :]
                n_start = n_gate_max
            else:
                n_start = nt

            n_stop = 0 if check_full_sr else n_gate_min
            K_cur = K
            inv_den_sr = inv_den[:n_sr]
            for n in range(n_start, n_stop - 1, -1):
                if save_at_gate_max_idx is not None and n == n_gate_max:
                    phi_saved = phi_b[save_at_gate_max_idx].copy()
                wt = 0.5 if (n == 0 or n == nt) else 1.0
                un_flat = u_q_hist[n].ravel() if full_hist else u_q_gate[n - n_gate_min].ravel()
                phi_2d = phi_b.reshape(K_cur, Ntot)
                if check_full_sr:
                    ov_tot = (phi_2d[:n_sr] @ un_flat.conj()).conj() * inv_den_sr
                    max_sr[:n_sr] = np.maximum(max_sr[:n_sr], np.abs(ov_tot - 1.0))
                g_dt = wt * g_peak[n] * dt_p
                if g_dt > 1e-18:
                    Tg_4 += g_dt * ((M4_flat * un_flat[None, :]) @ phi_2d.conj().T) * inv_den[None, :]
                if check_full_sr and n == n_gate_min and n_sr < K_cur:
                    # Gate window finished: drop auxiliary states and check full-pulse SR on the n_sr primary states
                    phi_b = np.ascontiguousarray(phi_b[:n_sr])
                    K_cur = n_sr
                    rhs_buf = np.empty_like(phi_b)
                if n > n_stop:
                    eVb = np.conj(get_eV(n - 1))
                    phi_b *= eVb[None, :, :]
                    u_l_K = (T_ang @ phi_b.view(np.float64)).view(np.complex128)
                    u_l_K = step_at_batch(u_l_K, gb_b_lu, gb_b_piv, rhs_buf)
                    phi_b = (T_angT @ u_l_K.view(np.float64)).view(np.complex128)
                    phi_b *= eVb[None, :, :]

            out_list = [
                dict(P=float(abs(denoms[k]) ** 2), topL_ov=float(topL_ovs[k]), max_sr=float(max_sr[k]),
                     p_in=Tg_4[0, k] * AU_TO_AS, p_mid=Tg_4[1, k] * AU_TO_AS,
                     p_out=Tg_4[2, k] * AU_TO_AS, own=Tg_4[3, k] * AU_TO_AS)
                for k in range(K)
            ]
            return (out_list, phi_saved) if save_at_gate_max_idx is not None else out_list

        def pauli_check_both(phi_at_gmax, OmL=2e-4):
            # Batched 4-component forward Pauli-TDSE check: (M_mid-, M_mid+, M_own-, M_own+)
            # Exact unitarity outside the gate (g_peak < 1e-18 for n < n_gate_min and n > n_gate_max):
            #   <psi_p(t_f)|Psi_pm(t_f)> == <Phi_p(t_{n_gate_max})|Psi_pm(t_{n_gate_max})>
            # with merged interior half-steps and 3rd-order Taylor exp(i*th) (err < 1e-21 for |th| <= 1e-5).
            uq_K = np.ascontiguousarray(np.repeat(u_q_hist[n_gate_min][None, :, :], 4, axis=0))
            rhs_buf = np.empty_like(uq_K)
            ph_mid_half = (0.25 * dt_p * OmL) * M_mid
            ph_own_half = (0.25 * dt_p * OmL) * M_own
            ph_mid_full = (0.5 * dt_p * OmL) * M_mid
            ph_own_full = (0.5 * dt_p * OmL) * M_own

            def apply_probe_pair(arr, eV_base, g_val, pm, po):
                if g_val > 1e-18:
                    tm = g_val * pm
                    to = g_val * po
                    tm2 = tm * tm
                    to2 = to * to
                    em = (1.0 - 0.5 * tm2) + 1j * tm * (1.0 - tm2 / 6.0)
                    eo = (1.0 - 0.5 * to2) + 1j * to * (1.0 - to2 / 6.0)
                    arr[0] *= eV_base * em
                    arr[1] *= eV_base * np.conj(em)
                    arr[2] *= eV_base * eo
                    arr[3] *= eV_base * np.conj(eo)
                else:
                    arr *= eV_base[None, :, :]

            apply_probe_pair(uq_K, get_eV(n_gate_min), g_peak[n_gate_min], ph_mid_half, ph_own_half)
            for n in range(n_gate_min, n_gate_max):
                u_l_K = (T_ang @ uq_K.view(np.float64)).view(np.complex128)
                u_l_K = step_at_batch(u_l_K, gb_f_lu, gb_f_piv, rhs_buf)
                uq_K = (T_angT @ u_l_K.view(np.float64)).view(np.complex128)
                if n < n_gate_max - 1:
                    apply_probe_pair(uq_K, get_eV_pair(n), g_peak[n + 1], ph_mid_full, ph_own_full)
                else:
                    apply_probe_pair(uq_K, get_eV(n_gate_max - 1), g_peak[n_gate_max], ph_mid_half, ph_own_half)
            amps = (uq_K.reshape(4, Ntot) @ phi_at_gmax.ravel().conj()) * dr
            rat_mid = amps[0] / amps[1]
            rat_own = amps[2] / amps[3]
            return (
                (np.angle(rat_mid) / OmL * AU_TO_AS, np.log(abs(rat_mid)) / OmL * AU_TO_AS),
                (np.angle(rat_own) / OmL * AU_TO_AS, np.log(abs(rat_own)) / OmL * AU_TO_AS),
            )

        def prep_tfree_states(phi_l_list, T_free=40.0):
            nt_f = int(round(T_free / dt_p))
            u_l_tf = u_l_end.copy()
            K = len(phi_l_list)
            phi_K = np.ascontiguousarray(np.stack(phi_l_list, axis=0))
            buf_a = np.empty_like(phi_K)
            buf_b = np.empty_like(phi_K)
            for step_i in range(nt_f):
                u_l_tf = step_at_1(u_l_tf, gt_f)
                phi_K = step_at_batch(phi_K, gb_b_lu, gb_b_piv, buf_a if (step_i % 2 == 0) else buf_b)
            for k, pl_init in enumerate(phi_l_list):
                denom_tf = np.sum(np.conj(pl_init) * u_l_tf) * dr
                denom_tp = np.sum(np.conj(phi_K[k]) * u_l_end) * dr
                assert abs(denom_tf - denom_tp) / abs(denom_tf) < 1e-11
            return [phi_K[k].copy() for k in range(K)]

        return dict(E0=E0, norm=norm_end, edge=edge_p, top_l=top_l, r=r, dr=dr,
                    D_diags=D_diags, M_diags=M_diags, V_ls=V_ls, nL=nL, u_l_end=u_l_end,
                    eval_tsv_batch=eval_tsv_batch, pauli_check_both=pauli_check_both,
                    prep_tfree_states=prep_tfree_states)

    print("\n7B. Converged 4th-Order Hermitian Muller-Numerov 3D TDSE & Exact Incoming Scattering States (Nr=1000, R_max=160, dr=0.16, Lmax=48):")
    p_eval = [0.25, 0.30, 0.50, 0.60, 0.90]
    p_spec = np.linspace(0.10, 1.00, 19)
    for name, V_fn, Z_a, Z_cusp, eo in [
        ("3D Exact Coulomb H (-1/r)", Vc_fn, 1.0, 1.0, 15.62),
        ("3D Exact Yukawa H (Z_Y=1.90831, a=1)", Vy_fn, 0.0, Z_YUKAWA, 19.42),
    ]:
        ts = time.time()
        sol = solve_3d_numerov_system(160.0, 0.16, 48, V_fn, Z_cusp, eo, full_hist=True)
        assert abs(sol["E0"] + 0.5) < 5e-4
        assert abs(sol["norm"] - 1.0) < 1e-11
        assert sol["edge"] < 1e-8 and sol["top_l"] < 1e-15

        phi_list = [build_numerov_3d_scattering_phi_l(pv, V_fn, Z_a, sol["r"], sol["dr"], sol["D_diags"], sol["M_diags"], sol["V_ls"], sol["nL"]) for pv in p_eval]
        phi30 = phi_list[1]
        if Z_a > 0:
            mask_r160 = 1.0 - np.exp(-((sol["r"] / 12.0) ** 6))
            phi_pw30 = build_unaliased_pw_phi_l(0.30, sol["r"], None, mask_r160, sol["nL"])
            phi30_tf, phi_pw30_tf = sol["prep_tfree_states"]([phi30, phi_pw30], T_free=40.0)
            phi_list_run = phi_list + [phi_pw30, phi30_tf, phi_pw30_tf]
        else:
            phi_pw30 = None
            (phi30_tf,) = sol["prep_tfree_states"]([phi30], T_free=40.0)
            phi_list_run = phi_list + [phi30_tf]

        # Exact bound-state orthogonality check at p=0.30 (1s, 2s, 3s, 2p for Coulomb; 1s for Yukawa)
        max_b_ov = 0.0
        for l_chk, E_gs in ([(0, -0.5), (0, -0.125), (0, -1.0 / 18.0), (1, -0.125)] if Z_a > 0 else [(0, -0.5)]):
            _, bk, _ = solve_numerov_bound(len(sol["r"]), sol["dr"], sol["D_diags"][l_chk], sol["M_diags"][l_chk], sol["V_ls"][l_chk], E_guess=E_gs)
            max_b_ov = max(max_b_ov, abs(np.sum(np.conj(phi30[l_chk]) * bk) * sol["dr"]))
        assert max_b_ov < 1e-13

        # Exact scattering momentum spectrum on p in [0.10, 1.00]
        sp_probs = np.array([
            abs(np.sum(np.conj(build_numerov_3d_scattering_phi_l(pv, V_fn, Z_a, sol["r"], sol["dr"], sol["D_diags"], sol["M_diags"], sol["V_ls"], sol["nL"])) * sol["u_l_end"]) * sol["dr"]) ** 2
            for pv in p_spec
        ])
        p_pk_sc = p_spec[int(np.argmax(sp_probs))]

        res_list, phi30_at_gmax = sol["eval_tsv_batch"](
            phi_list_run, check_full_sr=True, n_sr_keep=len(p_eval), save_at_gate_max_idx=1
        )
        res_map = {pv: rv for pv, rv in zip(p_eval, res_list[:len(p_eval)])}
        if Z_a > 0:
            r_pw0, r_tf_sc, r_pwtf = res_list[len(p_eval):]
        else:
            r_pw0, (r_tf_sc,) = None, res_list[len(p_eval):]

        print(
            f"\n  === {name} | E0={sol['E0']:.7f}, Norm={sol['norm']:.12f}, edge={sol['edge']:.2e}, "
            f"topL={sol['top_l']:.2e}, bound_orth={max_b_ov:.2e}, p_pk={p_pk_sc:.2f} ==="
        )
        for pv in p_eval:
            rv = res_map[pv]
            assert rv["max_sr"] < 1e-11 and rv["topL_ov"] < 1e-6
            print(
                f"    p={pv:.2f} (P={rv['P']:.3e}, topL_ov={rv['topL_ov']:.1e}, SR={rv['max_sr']:.1e}): "
                f"M_own=({rv['own'].real:6.2f}, {-rv['own'].imag:6.2f}) | "
                f"in=({rv['p_in'].real:6.2f}, {-rv['p_in'].imag:6.2f}) | "
                f"mid=({rv['p_mid'].real:6.2f}, {-rv['p_mid'].imag:6.2f}) | "
                f"out=({rv['p_out'].real:6.2f}, {-rv['p_out'].imag:6.2f}) as"
            )

        # Direct 3D two-component Pauli-TDSE check at p=0.30 (M_mid and M_own simultaneously)
        (ty_pm, tz_pm), (ty_po, tz_po) = sol["pauli_check_both"](phi30_at_gmax)
        em = max(abs(res_map[0.30]["p_mid"].real - ty_pm), abs(-res_map[0.30]["p_mid"].imag - tz_pm))
        eo_err = max(abs(res_map[0.30]["own"].real - ty_po), abs(-res_map[0.30]["own"].imag - tz_po))
        assert em < 1e-4 and eo_err < 1e-4
        del sol

        # Independent Lmax=64 angular convergence verification at p=0.30 and p=0.90
        sol64 = solve_3d_numerov_system(160.0, 0.16, 64, V_fn, Z_cusp, eo, full_hist=False)
        phi64_list = [build_numerov_3d_scattering_phi_l(pv, V_fn, Z_a, sol64["r"], sol64["dr"], sol64["D_diags"], sol64["M_diags"], sol64["V_ls"], sol64["nL"]) for pv in (0.30, 0.90)]
        r64_list = sol64["eval_tsv_batch"](phi64_list, check_full_sr=False)
        dL_30 = max(abs(r64_list[0][k] - res_map[0.30][k]) for k in ("p_in", "p_mid", "p_out", "own"))
        dL_90 = max(abs(r64_list[1][k] - res_map[0.90][k]) for k in ("p_in", "p_mid", "p_out", "own"))
        assert dL_30 < 0.05 and dL_90 < 0.25
        del sol64

        # Independent radial convergence verification (dr=0.20 vs 0.16) at p=0.30 and p=0.90
        sol_r = solve_3d_numerov_system(160.0, 0.20, 48, V_fn, Z_cusp, eo, full_hist=False)
        phir_list = [build_numerov_3d_scattering_phi_l(pv, V_fn, Z_a, sol_r["r"], sol_r["dr"], sol_r["D_diags"], sol_r["M_diags"], sol_r["V_ls"], sol_r["nL"]) for pv in (0.30, 0.90)]
        rr_list = sol_r["eval_tsv_batch"](phir_list, check_full_sr=False)
        dr_fix_30 = max(abs(rr_list[0][k] - res_map[0.30][k]) for k in ("p_in", "p_mid", "p_out"))
        dr_fix_90 = max(abs(rr_list[1][k] - res_map[0.90][k]) for k in ("p_in", "p_mid", "p_out"))
        assert dr_fix_30 < 0.20 and dr_fix_90 < 0.20
        del sol_r

        # Post-pulse T_free=40 au stationarity check at p=0.30: exact scattering state vs raw plane wave
        if Z_a > 0:
            dTf_sc = abs(r_tf_sc["p_mid"] - res_map[0.30]["p_mid"])
            dTf_pw = abs(r_pwtf["p_mid"] - r_pw0["p_mid"])
            assert dTf_sc < 0.5 and dTf_pw > 35.0
            pw_note = f" (vs raw Coulomb PW jump {dTf_pw:.2f} as)"
        else:
            dTf_sc = abs(r_tf_sc["p_mid"] - res_map[0.30]["p_mid"])
            assert dTf_sc < 0.5
            pw_note = ""
        print(
            f"    [CHECKS ({time.time()-ts:.1f}s)] 3D Pauli err: M_mid={em:.2e}, M_own={eo_err:.2e} as | "
            f"Lmax=48v64: p=0.30:{dL_30:.2e}, p=0.90:{dL_90:.2e} as | "
            f"dr=0.20v0.16 (fixed): p=0.30:{dr_fix_30:.2e}, p=0.90:{dr_fix_90:.2e} as | "
            f"T_free=40 (p=0.30 M_mid): {dTf_sc:.3f} as{pw_note} [PASS]"
        )

    print(f"\nSection 7 assertions: ALL PASSED ({time.time()-t0:.2f} s).")


def main():
    t_start = time.time()
    drop_1d = run_section_1()
    run_section_2(drop_1d)
    run_section_3()
    run_section_4()
    run_section_5()
    run_section_6()
    run_section_7()
    elapsed = time.time() - t_start
    banner(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY (Total wall time: {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
