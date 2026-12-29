#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-003698 (PC-3698):
"Physical norm and stability of scalar-singlet Kaluza-Klein modes in a Type IIB flux interval"

Uses ONLY Python standard library, numpy, and scipy (zero network, zero external packages).
Verifies every analytic identity, obstruction theorem, variational bound, and numerical
eigenvalue reported in SOLUTION.md using independent cross-checks.
"""
import time
import numpy as np
from numpy.polynomial import Polynomial, Legendre
from scipy.integrate import solve_ivp, quad
from scipy.linalg import eig, eigh, svd, null_space
from scipy.optimize import brentq

T_START = time.perf_counter()
SQ10 = np.sqrt(10.0)
C_R = 0.25 * SQ10 - 0.5                     # (sqrt(10) - 2)/4 = 0.290569415042...
W_R_EXACT = 0.2 * C_R                        # (sqrt(10) - 2)/20 = 0.058113883008...
A_K = -(5.0 + SQ10) / 15.0                   # Kasner A_tilde_z * tau
C_K_EXP = SQ10 / 5.0                         # Kasner C_tilde_z * tau
GAMMA_K = (5.0 + 4.0 * SQ10) / 15.0          # 1.176607376045...
GAMMA_W = (4.0 * SQ10 - 10.0) / 15.0         # 0.176607376045...
ALPHA_K = 2.0 / (1.0 + GAMMA_K)              # (5 - sqrt(10))/2 = 0.918861169916...
C_K_AMP = np.sqrt(2.0) * (np.sqrt(2.0) * C_R) ** GAMMA_K

KMAT_PHYS = np.zeros((6, 6), dtype=float)
KMAT_PHYS[0, 0] = 6.0; KMAT_PHYS[0, 2] = 2.0; KMAT_PHYS[2, 0] = 2.0; KMAT_PHYS[2, 2] = 2.0
KMAT_PHYS[3, 3] = 0.5; KMAT_PHYS[4, 4] = 0.5; KMAT_PHYS[5, 5] = 0.5


# ============================================================================
# CORE 6D EINSTEIN-FRAME BACKGROUND, EXACT 6x6 ODE, NORM, AND WRONSKIAN
# ============================================================================
def bg_6d(r, xi=1.0):
    """Overflow-safe 6D Einstein-frame background in dimensionless units (rho=1, h=1, z_0=1)."""
    if r > 20.0:
        log_sh = r - np.log(2.0) + np.log1p(-np.exp(-2.0 * r))
        coth_r = 1.0 + 2.0 * np.exp(-2.0 * r) / (1.0 - np.exp(-2.0 * r))
    else:
        sh = np.sinh(r)
        log_sh = np.log(sh)
        coth_r = np.cosh(r) / sh

    A = -0.25 * log_sh
    C =  0.25 * log_sh - (SQ10 / 20.0) * r
    B =  4.0 * A + 5.0 * C
    At, Ct, Bt = A + C, 2.0 * C, B + C

    log_dzdr = Bt - At  # = 3A + 5C = 0.5*log(sinh r) - (sqrt(10)/4)*r
    dzdr = np.exp(log_dzdr) if log_dzdr > -700.0 else 0.0
    drdz = np.exp(-log_dzdr) if log_dzdr > -700.0 else np.inf

    Atp = -SQ10 / 20.0
    Ctp = 0.5 * coth_r - SQ10 / 10.0
    az = Atp * drdz
    cz = Ctp * drdz

    W5 = 0.25 * np.exp(-1.5 * log_sh + (SQ10 / 4.0) * r)
    K  = xi * np.exp(-0.5 * log_sh + (SQ10 / 20.0) * r)
    mu = dzdr  # exact identity e^{3 At + Ct} = e^{Bt - At} = dz/dr
    return dict(r=r, A=A, B=B, C=C, At=At, Bt=Bt, Ct=Ct,
                az=az, cz=cz, W5=W5, K=K, mu=mu, dzdr=dzdr, drdz=drdz, coth_r=coth_r)


def ode_M(r, xi, m2):
    """Exact 6x6 matrix M(z; xi, m^2) in dY/dz = M Y for Y = [psi, psi_z, gr, wry, dphi, chih]."""
    bg = bg_6d(r, xi)
    az, cz, K, W5 = bg['az'], bg['cz'], bg['K'], bg['W5']

    M = np.zeros((6, 6), dtype=complex)
    M[0, 1] = 1.0
    M[2, 0] = 2.0 * (az - cz); M[2, 1] = 1.0; M[2, 2] = -2.0 * (az + cz)
    M[2, 3] = 0.5 * K; M[2, 4] = cz
    M[3, 0] = 6.0 * K; M[3, 2] = 2.0 * K; M[3, 3] = -2.0 * (az + cz); M[3, 5] = 4.0 * W5

    M[1, :] = 2.0 * az * M[2, :]
    M[1, 0] += K**2 - m2; M[1, 1] += -(5.0 * az + cz); M[1, 3] += -az * K

    M[5, 0] = 4.0 * K * (cz - az) / (2.0 * W5)
    M[5, 1] = -4.0 * K / (2.0 * W5)
    M[5, 2] = 4.0 * K * az / (2.0 * W5)
    M[5, 3] = (8.0 * W5**2 - 0.5 * m2) / (2.0 * W5)
    M[5, 4] = -K * cz / (2.0 * W5)
    M[5, 5] = -2.0 * cz

    gy_z_row = -M[2, :].copy(); gy_z_row[1] -= 2.0
    rhs = 8.0 * az * gy_z_row
    rhs[0] += (4.0 * m2 - 8.0 * K**2) + 2.0 * (16.0 * W5**2 - m2)
    rhs[1] += 24.0 * az + 8.0 * cz
    rhs[2] += 2.0 * (16.0 * W5**2 - m2)
    rhs[3] += 8.0 * K * az
    rhs[4] += -16.0 * W5**2
    rhs[5] += -4.0 * K * W5
    M[4, :] = rhs / (2.0 * cz)
    return M, bg


def W_analytic(r, Y2, Y1, m2_sq, m1_sq, xi):
    """Exact closed-form boundary Wronskian W(z; Y2^*, Y1) satisfying dW/dz = (m1^2 - conj(m2^2)) <Y2, Y1>_phys."""
    M1, bg = ode_M(r, xi, m1_sq)
    M2, _  = ode_M(r, xi, m2_sq)
    Y1_z = M1 @ Y1
    Y2_z = M2 @ Y2
    return W_from_derivs(bg, Y2, Y2_z, Y1, Y1_z)


def W_from_derivs(bg, Y2, Y2_z, Y1, Y1_z):
    cz, K, W5, mu = bg['cz'], bg['K'], bg['W5'], bg['mu']
    psi1, psi1_z, gr1, wry1, dphi1, chih1 = Y1
    psi2, psi2_z, gr2, wry2, dphi2, chih2 = Y2
    _, _, gr1_z, _, dphi1_z, chih1_z = Y1_z
    _, _, gr2_z, _, dphi2_z, chih2_z = Y2_z
    p2c, p2zc = np.conj(psi2), np.conj(psi2_z)
    gr2c, gr2zc = np.conj(gr2), np.conj(gr2_z)
    wry2c, dp2c, dp2zc = np.conj(wry2), np.conj(dphi2), np.conj(dphi2_z)
    ch2c, ch2zc = np.conj(chih2), np.conj(chih2_z)

    val = (
        -4.0 * (p2c * psi1_z - p2zc * psi1)
        -4.0 * (p2c * gr1_z + gr2c * psi1_z - p2zc * gr1 - gr2zc * psi1)
        -0.5 * (dp2c * dphi1_z - dp2zc * dphi1)
        -0.5 * (ch2c * chih1_z - ch2zc * chih1)
        -8.0 * cz * (p2c * gr1 - gr2c * psi1)
        +4.0 * K  * (p2c * wry1 - wry2c * psi1)
        +2.0 * cz * ((p2c - gr2c) * dphi1 - dp2c * (psi1 - gr1))
        -2.0 * W5 * (wry2c * chih1 - ch2c * wry1)
    )
    return mu * val


def inner_density_z(r, Y2, Y1, xi):
    """Exact strictly positive-definite physical inner-product density in dz."""
    bg = bg_6d(r, xi)
    return bg['mu'] * (np.conj(Y2) @ KMAT_PHYS @ Y1)


def cheb_lobatto_to_gauss(N):
    """Staggered Lobatto (N+1 pts) to Gauss (N pts) interpolation I_LG and differentiation D_LG on [-1, 1]."""
    j = np.arange(N + 1)
    xL = -np.cos(np.pi * j / N)
    k = np.arange(N)
    xG = -np.cos(np.pi * (2 * k + 1) / (2 * N))
    w = (-1.0) ** j; w[0] *= 0.5; w[-1] *= 0.5
    diff = xG[:, None] - xL[None, :]
    inv_d = 1.0 / diff
    W_d = w[None, :] * inv_d
    S0 = np.sum(W_d, axis=1, keepdims=True)
    I_LG = W_d / S0
    S1 = np.sum(W_d * inv_d, axis=1, keepdims=True)
    D_LG = I_LG * (S1 / S0 - inv_d)
    return xL, xG, I_LG, D_LG


def fejer1_weights(N, half):
    """Exact quadrature weights on N Gauss-Chebyshev nodes mapped to an interval of half-width `half`."""
    th = np.pi * (2 * np.arange(N) + 1) / (2 * N)
    wG = np.ones(N)
    for m in range(1, N // 2 + 1):
        if 2 * m < N:
            wG -= 2.0 * np.cos(2 * m * th) / (4 * m * m - 1.0)
    return (2.0 / N) * half * wG


# ============================================================================
# CHECK 1: STANDALONE 10D NONLINEAR TYPE IIB VERIFICATION
# ============================================================================
def check_1_standalone_10d_iib():
    print("[1/7] Standalone 10D nonlinear Type IIB Einstein + self-dual 5-form check...")
    r0 = 0.85
    dr = 5.0e-3
    eps = 5.0e-4
    rng = np.random.default_rng(123)
    Y_rand = rng.normal(size=6) + 0j
    # 7-point centered finite-difference weights (O(dr^6) accuracy -> < 1e-11!)
    w1 = np.array([-1.0, 9.0, -45.0, 0.0, 45.0, -9.0, 1.0]) / (60.0 * dr)
    w2 = np.array([2.0, -27.0, 270.0, -490.0, 270.0, -27.0, 2.0]) / (180.0 * dr**2)
    idx3 = [0, 4, 5]

    def build_10d(r, Y, Y_r, xi, m2, ep):
        bg = bg_6d(r, xi)
        At, Bt, Ct, C = bg['At'], bg['Bt'], bg['Ct'], bg['C']
        psi, _, gr, wry, dphi, chih = Y
        gy = -2.0 * psi - gr
        omega = np.sqrt(complex(m2))
        g6 = np.zeros((6, 6), dtype=complex)
        g6[0, 0] = -np.exp(2 * At) * (1.0 + 2.0 * ep * psi)
        for a in (1, 2, 3):
            g6[a, a] = np.exp(2 * At) * (1.0 + 2.0 * ep * psi)
        g6[4, 4] = np.exp(2 * Bt) * (1.0 + 2.0 * ep * gr)
        g6[4, 5] = g6[5, 4] = np.exp(Bt + Ct) * (1j * ep * wry)
        g6[5, 5] = np.exp(2 * Ct) * (1.0 + 2.0 * ep * gy)

        e2a = np.exp(2.0 * C + 0.5 * ep * dphi)
        g10 = np.zeros((10, 10), dtype=complex)
        g10[:6, :6] = g6 / e2a
        for a in (6, 7, 8, 9):
            g10[a, a] = e2a

        Cp = 0.25 * bg['coth_r'] - SQ10 / 20.0
        u_chi = np.exp(4.0 * C) * chih
        u_chi_r = np.exp(4.0 * C) * (4.0 * Cp * chih + Y_r[5])
        H_t = (-1j * omega) * (0.5j * ep * u_chi)
        H_r = 0.5j * ep * u_chi_r
        H_y = 0.5 + (1j * xi) * (0.5j * ep * u_chi)
        return g10, np.array([H_t, H_r, H_y], dtype=complex)

    def eval_10d_eom(xi, m2_ode, m2_10d):
        def rhs(r, y):
            M, bg = ode_M(r, xi, m2_ode)
            return bg['dzdr'] * (M @ y)
        pts = [r0 + k * dr for k in (-3, -2, -1, 0, 1, 2, 3)]
        sol_b = solve_ivp(rhs, (r0, r0 - 3 * dr), Y_rand, t_eval=[r0, r0 - dr, r0 - 2 * dr, r0 - 3 * dr],
                          method='DOP853', rtol=1e-13, atol=1e-14)
        sol_f = solve_ivp(rhs, (r0, r0 + 3 * dr), Y_rand, t_eval=[r0, r0 + dr, r0 + 2 * dr, r0 + 3 * dr],
                          method='DOP853', rtol=1e-13, atol=1e-14)
        Ys = [sol_b.y[:, 3], sol_b.y[:, 2], sol_b.y[:, 1], Y_rand, sol_f.y[:, 1], sol_f.y[:, 2], sol_f.y[:, 3]]
        Yrs = [rhs(rr, yy) for rr, yy in zip(pts, Ys)]
        omega = np.sqrt(complex(m2_10d))

        g0_arr = np.array([build_10d(rr, yy, yyr, xi, m2_10d, 0.0)[0] for rr, yy, yyr in zip(pts, Ys, Yrs)])
        H0_c = build_10d(pts[3], Ys[3], Yrs[3], xi, m2_10d, 0.0)[1]
        g3_0 = g0_arr[3][np.ix_(idx3, idx3)]
        sqrt_mg0 = np.sqrt(-np.linalg.det(g3_0)) * (g0_arr[3][1, 1] ** 1.5) * (g0_arr[3][6, 6] ** 2)
        H0_01234 = sqrt_mg0 * (np.linalg.inv(g3_0) @ H0_c)[2] / (g0_arr[3][6, 6] ** 4)

        def eval_nl(ep):
            pairs = [build_10d(rr, yy, yyr, xi, m2_10d, ep) for rr, yy, yyr in zip(pts, Ys, Yrs)]
            g_arr = np.array([p[0] for p in pairs])
            Hmag = np.array([p[1] for p in pairs])
            dg_arr = g_arr - g0_arr
            g = g_arr[3]
            g_inv = np.linalg.inv(g)

            d1 = np.zeros((10, 10, 10), dtype=complex)
            d2 = np.zeros((10, 10, 10, 10), dtype=complex)
            d1[4] = np.tensordot(w1, g_arr, axes=1)
            d2[4, 4] = np.tensordot(w2, g_arr, axes=1)
            dg_r = np.tensordot(w1, dg_arr, axes=1)
            dg0 = dg_arr[3]
            d1[0] = -1j * omega * dg0
            d1[5] =  1j * xi * dg0
            d2[0, 0] = (-omega**2) * dg0
            d2[5, 5] = (-xi**2) * dg0
            d2[0, 5] = d2[5, 0] = (omega * xi) * dg0
            d2[0, 4] = d2[4, 0] = (-1j * omega) * dg_r
            d2[5, 4] = d2[4, 5] = ( 1j * xi) * dg_r

            Gam_low = 0.5 * (np.einsum('man->amn', d1) + np.einsum('nam->amn', d1) - d1)
            Gam = np.einsum('ab,bmn->amn', g_inv, Gam_low)
            dg_inv = -np.einsum('ac,pcd,db->pab', g_inv, d1, g_inv)
            dGam_low = 0.5 * (np.einsum('pmbn->pbmn', d2) + np.einsum('pnbm->pbmn', d2) - d2)
            dGam = np.einsum('pab,bmn->pamn', dg_inv, Gam_low) + np.einsum('ab,pbmn->pamn', g_inv, dGam_low)
            R = (np.einsum('ppmn->mn', dGam) - np.einsum('npmp->mn', dGam)
                 + np.einsum('ppq,qmn->mn', Gam, Gam) - np.einsum('pnq,qmp->mn', Gam, Gam))

            He_arr = np.zeros((7, 3), dtype=complex)
            for kpt in range(7):
                gk = g_arr[kpt]
                g3 = gk[np.ix_(idx3, idx3)]
                sqrt_mg = np.sqrt(-np.linalg.det(g3)) * (gk[1, 1] ** 1.5) * (gk[6, 6] ** 2)
                Hup = (np.linalg.inv(g3) @ Hmag[kpt]) / (gk[6, 6] ** 4)
                He_arr[kpt] = [sqrt_mg * Hup[2], -sqrt_mg * Hup[1], -sqrt_mg * Hup[0]]

            bianchi = (-1j * omega) * He_arr[3, 2] + np.dot(w1, He_arr[:, 1]) - (1j * xi) * (He_arr[3, 0] - H0_01234)

            T = np.zeros((10, 10), dtype=complex)
            Hm, He = Hmag[3], He_arr[3]
            g3 = g[np.ix_(idx3, idx3)]; g3_inv = np.linalg.inv(g3)
            g_perp, g11 = g[6, 6], g[1, 1]
            for ia, a in enumerate(idx3):
                for ib, b in enumerate(idx3):
                    T[a, b] += Hm[ia] * Hm[ib] / (g_perp**4)
            mag_s = np.einsum('a,ab,b->', Hm, g3_inv, Hm) / (g_perp**3)
            for p in (6, 7, 8, 9):
                T[p, p] += mag_s
            E = np.array([[0, -He[0], -He[1]], [He[0], 0, He[2]], [He[1], -He[2], 0]], dtype=complex)
            T3 = (E @ g3_inv @ E.T) / (g11**3)
            for ia, a in enumerate(idx3):
                for ib, b in enumerate(idx3):
                    T[a, b] += T3[ia, ib]
            e123 = 0.5 * np.einsum('ab,ac,bd,cd->', E, g3_inv, g3_inv, E) / (g11**2)
            for a in (1, 2, 3):
                T[a, a] += e123
            return R, T, bianchi

        R0, T0, _ = eval_nl(0.0)
        Rp1, Tp1, bp1 = eval_nl(+eps)
        Rm1, Tm1, bm1 = eval_nl(-eps)
        Rp2, Tp2, bp2 = eval_nl(+2 * eps)
        Rm2, Tm2, bm2 = eval_nl(-2 * eps)
        dR = (8.0 * (Rp1 - Rm1) - (Rp2 - Rm2)) / (12.0 * eps)
        dT = (8.0 * (Tp1 - Tm1) - (Tp2 - Tm2)) / (12.0 * eps)
        dbi = (8.0 * (bp1 - bm1) - (bp2 - bm2)) / (12.0 * eps)
        bg_err = np.max(np.abs(R0 - T0)) / np.max(np.abs(R0))
        lin_err = np.max(np.abs(dR - dT)) / np.max(np.abs(dR))
        bi_err = abs(dbi) / max(np.max(np.abs(dR)), 1.0)
        return bg_err, lin_err, bi_err

    for label, xi, m2 in [
        ("Tachyon m^2=-1.6627 (xi=1.5)", 1.5, -1.66272),
        ("Positive m^2=+2.5   (xi=1.5)", 1.5, +2.5),
        ("High-xi tachyon     (xi=12) ", 12.0, -11.679),
    ]:
        bg_e, lin_e, bi_e = eval_10d_eom(xi, m2, m2)
        print(f"    {label}: bg_err={bg_e:.2e}, lin_10D_Einstein={lin_e:.2e}, lin_Bianchi={bi_e:.2e}")
        assert bg_e < 1e-10 and lin_e < 2e-8 and bi_e < 1e-8

    _, lin_bad, _ = eval_10d_eom(1.5, -1.66272, +1.66272)
    print(f"    Negative control (m^2 sign flip): lin_10D_Einstein={lin_bad:.2e} (O(1) mismatch!)")
    assert lin_bad > 0.1


# ============================================================================
# CHECK 2: POSITIVE-DEFINITE NORM, EXACT GREEN'S IDENTITY & NON-SYMMETRIZABILITY
# ============================================================================
def check_2_norm_and_green():
    print("[2/7] Physical inner-product positivity, exact Green's identity, & non-symmetrizability...")
    # Positivity of 5x5 kinetic metric on [psi, gr, wry, dphi, chih]:
    K5 = KMAT_PHYS[np.ix_([0, 2, 3, 4, 5], [0, 2, 3, 4, 5])]
    eigs_K5 = np.linalg.eigvalsh(K5)
    print(f"    Eigenvalues of physical kinetic metric K_5: {np.round(eigs_K5, 6)}")
    assert np.all(eigs_K5 > 0.4)

    # Integral Green's identity for complex m1^2, m2^2:
    xi = 1.7; m1_sq = 1.4 + 0.8j; m2_sq = -0.3 + 0.5j
    rng = np.random.default_rng(777)
    Y1_0 = rng.normal(size=6) + 1j * rng.normal(size=6)
    Y2_0 = rng.normal(size=6) + 1j * rng.normal(size=6)

    def rhs(r, st):
        Y1, Y2 = st[:6], st[6:12]
        M1, bg = ode_M(r, xi, m1_sq)
        M2, _  = ode_M(r, xi, m2_sq)
        dI = bg['dzdr'] * inner_density_z(r, Y2, Y1, xi)
        return np.concatenate([bg['dzdr'] * (M1 @ Y1), bg['dzdr'] * (M2 @ Y2), [dI]])

    r_a, r_b = 0.4, 1.8
    sol = solve_ivp(rhs, (r_a, r_b), np.concatenate([Y1_0, Y2_0, [0j]]),
                    method='DOP853', rtol=1e-13, atol=1e-14)
    W_diff = W_analytic(r_b, sol.y[6:12, -1], sol.y[:6, -1], m2_sq, m1_sq, xi) - W_analytic(r_a, Y2_0, Y1_0, m2_sq, m1_sq, xi)
    rhs_val = (m1_sq - np.conj(m2_sq)) * sol.y[12, -1]
    rel_err = abs(W_diff - rhs_val) / abs(rhs_val)
    print(f"    Integral Green's identity (complex m1^2, m2^2): rel_err = {rel_err:.2e}")
    assert rel_err < 1e-12

    # Derivative-free proof of non-existence of any m^2-independent skew-symmetric 6x6 symplectic matrix Omega(z):
    # Any solution of Omega_z + M_0^T Omega + Omega M_0 = 0 obeys Omega(r) = Phi(r)^{-T} Omega(r_0) Phi(r)^{-1},
    # where dPhi/dz = M_0 Phi, Phi(r_0) = I. Imposing M_1(r)^T Omega(r) + Omega(r) M_1(r) = 0 at 5 points r_k
    # yields an exact linear system for the 15 independent entries of skew-symmetric Omega(r_0)!
    skew_basis = []
    for i in range(6):
        for j in range(i + 1, 6):
            E = np.zeros((6, 6)); E[i, j] = 1.0; E[j, i] = -1.0
            skew_basis.append(E)

    r_pts = [0.6, 0.8, 1.0, 1.2, 1.4]
    def rhs_phi(r, y):
        M0, bg = ode_M(r, xi, 0.0)
        return (bg['dzdr'] * (M0.real @ y.reshape(6, 6))).ravel()
    sol_phi = solve_ivp(rhs_phi, (r_pts[0], r_pts[-1]), np.eye(6).ravel(),
                        t_eval=r_pts, method='DOP853', rtol=1e-13, atol=1e-14)
    rows = []
    for k, rk in enumerate(r_pts):
        Phi_k = sol_phi.y[:, k].reshape(6, 6)
        Pinv = np.linalg.inv(Phi_k)
        M0k, _ = ode_M(rk, xi, 0.0)
        M1k = (ode_M(rk, xi, 1.0)[0] - M0k).real
        for a in range(6):
            for b in range(a, 6):
                row = []
                for E in skew_basis:
                    Om_k = Pinv.T @ E @ Pinv
                    row.append((M1k.T @ Om_k + Om_k @ M1k)[a, b])
                rows.append(row)
    s_symp = svd(np.array(rows), compute_uv=False)
    print(f"    Pointwise m^2-indep symplectic form obstruction (5-pt exact flow): s_min/s_max = {s_symp[-1]/s_symp[0]:.3e} (>> 1e-15!)")
    assert s_symp[-1] / s_symp[0] > 1e-6


# ============================================================================
# CHECK 3: EXACT ENDPOINT FROBENIUS STRUCTURE, CLOSED-FORM W_4 AND W_R
# ============================================================================
def check_3_endpoint_wronskians():
    print("[3/7] Exact endpoint Frobenius analysis, closed-form W_4 (Pf=+16*xi), & W_R...")
    uL = 1e-3; rL = uL**2
    bgL = bg_6d(rL, 1.5)
    dzduL = 2.0 * uL * bgL['dzdr']
    # Leading Frobenius matrix B_0 in u dZ/du = B(u) Z:
    M0_L, _ = ode_M(rL, 1.5, 0.0)
    S = np.diag([1.0, dzduL, 1.0, 1.0, 1.0, 1.0])
    Sinv = np.diag([1.0, 1.0 / dzduL, 1.0, 1.0, 1.0, 1.0])
    dlog_dzdu = 1.0 / uL + 2.0 * uL * (0.5 * bgL['coth_r'] - 0.25 * SQ10)
    B_L = uL * (dzduL * (S @ M0_L.real @ Sinv))
    B_L[1, 1] += uL * dlog_dzdu
    eigs_B0 = np.sort(np.linalg.eigvals(B_L).real)
    print(f"    Left-endpoint B_0 eigenvalues: {np.round(eigs_B0, 5)} (exact: [-4, -4, 0, 0, 0, +1])")
    assert np.max(np.abs(eigs_B0 - np.array([-4, -4, 0, 0, 0, 1]))) < 1e-3

    # Exact closed-form W_4 on V_4 across multiple (xi, m^2):
    B_L0 = np.zeros((6, 4), dtype=complex)
    B_L0[:, 0] = [1, 0, 0, 0, 2, 0]
    B_L0[:, 1] = [0, 0, 1, 0, 2, 0]
    B_L0[:, 2] = [0, 0, 0, 1, 0, 1]
    B_L0[:, 3] = [0, uL / dzduL, 0, 0, 0, 0]

    for xi_t, m1_t, m2_t in [(0.0, 1.0, 2.5), (1.5, 1.0, 1.0), (1.5, -2.0, 5.0), (4.0, 0.5, -1.5)]:
        W4_num = np.array([[W_analytic(rL, B_L0[:, i], B_L0[:, j], m2_t, m1_t, xi_t).real
                            for j in range(4)] for i in range(4)])
        W4_exact = np.array([
            [0.0, -2.0 * SQ10 / 5.0, +4.0 * xi_t, -6.0],
            [+2.0 * SQ10 / 5.0, 0.0, 0.0, -4.0],
            [-4.0 * xi_t, 0.0, 0.0, 0.0],
            [+6.0, +4.0, 0.0, 0.0],
        ])
        err = np.max(np.abs(W4_num - W4_exact))
        pf_num = W4_num[0, 1] * W4_num[2, 3] - W4_num[0, 2] * W4_num[1, 3] + W4_num[0, 3] * W4_num[1, 2]
        assert err < 2e-4 and abs(pf_num - 16.0 * xi_t) < 2e-4
    print("    Exact W_4 and Pf(W_4) = +16*xi verified across xi in {0, 1.5, 4.0}, m^2 in {-2..5} (err < 2e-4).")

    # Verify right-endpoint W_R coefficient w_R = (sqrt(10)-2)/20 on f1 = 4*psi + 2*gr + dphi ~ C13 + C14 ln(t):
    rR = 20.0; xi_t = 1.5
    M_R, bgR = ode_M(rR, xi_t, 1.0)
    # Build the two f1 modes at rR (C13=1, C14=0 and C13=0, C14=1) via exact 4D nullspace of right L^2 constraints:
    c1 = M_R[5, :].copy(); c1[5] += 2.0 * bgR['cz']
    c2 = M_R[0, :] - M_R[2, :]
    _, _, Vh = svd(np.vstack([c1, c2]))
    VR = Vh[2:, :].conj().T  # (6, 4)
    WR_4 = np.array([[W_analytic(rR, VR[:, i], VR[:, j], 1.0, 1.0, xi_t).real for j in range(4)] for i in range(4)])
    # Extract (C13, C14) on VR:
    TR = np.zeros((2, 4))
    for k in range(4):
        Y = VR[:, k].real; Yr = bgR['dzdr'] * (M_R.real @ Y)
        f1 = 4 * Y[0] + 2 * Y[2] + Y[4]; f1_r = 4 * Yr[0] + 2 * Yr[2] + Yr[4]
        TR[0, k] = f1 + rR * f1_r
        TR[1, k] = -f1_r / C_R
    J2 = np.array([[0.0, 1.0], [-1.0, 0.0]])
    WR_pred = W_R_EXACT * (TR.T @ J2 @ TR)
    err_R = np.linalg.norm(WR_4 - WR_pred) / np.linalg.norm(WR_4)
    print(f"    Right-endpoint W_R == ((sqrt(10)-2)/20)*(C13^* C14 - C14^* C13): rel_err = {err_R:.2e}, rank(W_R) = 2")
    assert err_R < 2e-3


# ============================================================================
# CHECK 4: RANK-6 OBSTRUCTION, DEFICIENCY INDICES, & CODIMENSION-1 TRACE c_bdy
# ============================================================================
def check_4_obstruction_and_codim1():
    print("[4/7] Rank-6 obstruction on D(A_max), inward deficiency dim=2, & codim-1 trace c_bdy...")
    xi = 1.5; uL = 1e-3; rL = uL**2; r_a = 0.2; r_b = 0.9

    # 4a) Explicit cutoff proof that <Y_m2, A Y_m0> - <A Y_m2, Y_m0> == +4*xi (proving rank(Omega_6) = 6):
    def rhs_m1(r, y):
        M, bg = ode_M(r, xi, 1.0)
        return bg['dzdr'] * (M.real @ y)
    sol0 = solve_ivp(rhs_m1, (rL, r_b), [1, 0, 0, 0, 2, 0], method='DOP853', rtol=1e-13, atol=1e-14, dense_output=True)
    sol2 = solve_ivp(rhs_m1, (rL, r_b), [0, 0, 0, 1, 0, 1], method='DOP853', rtol=1e-13, atol=1e-14, dense_output=True)

    def chi_cut(r):
        if r <= r_a: return 1.0
        if r >= r_b: return 0.0
        t = (r - r_a) / (r_b - r_a)
        return 1.0 - (t**5) * (126.0 - 420.0*t + 540.0*t**2 - 315.0*t**3 + 70.0*t**4)

    def eval_Y_cut(r, sol):
        if r <= r_a: return sol.sol(r)
        if r >= r_b: return np.zeros(6)
        hh = 1e-4; ww = np.array([1.0, -8.0, 0.0, 8.0, -1.0]) / (12.0 * hh)
        vals = np.array([chi_cut(rr) * sol.sol(rr)[[0, 2, 3]] for rr in [r-2*hh, r-hh, r, r+hh, r+2*hh]])
        p, gr, w = vals[2]; pr, grr, wr = np.tensordot(ww, vals, axes=1)
        bg = bg_6d(r, xi); az, cz, K, W5, drdz = bg['az'], bg['cz'], bg['K'], bg['W5'], bg['drdz']
        pz, grz, wz = pr * drdz, grr * drdz, wr * drdz
        dphi = (grz - (2*(az-cz)*p + pz - 2*(az+cz)*gr + 0.5*K*w)) / cz
        chih = (wz - (6*K*p + 2*K*gr - 2*(az+cz)*w)) / (4*W5)
        return np.array([p, pz, gr, w, dphi, chih])

    def eval_g_cut(r, sol):
        hh = 1e-3; ww = np.array([1.0, -8.0, 0.0, 8.0, -1.0]) / (12.0 * hh)
        h2 = 2e-4; w2 = np.array([1.0, -8.0, 0.0, 8.0, -1.0]) / (12.0 * h2)
        def get_g3(rr):
            Ys = np.array([eval_Y_cut(x, sol) for x in [rr-2*h2, rr-h2, rr, rr+h2, rr+2*h2]])
            Y = Ys[2]; bg = bg_6d(rr, xi)
            Yz = bg['drdz'] * np.tensordot(w2, Ys, axes=1)
            M0, _ = ode_M(rr, xi, 0.0)
            res = Yz - M0.real @ Y
            gp = -res[1]; ggr = gp - bg['cz'] * res[4]; gw = -4.0 * bg['W5'] * res[5]
            return Y, np.array([gp, ggr, gw])
        outs = [get_g3(x) for x in [r-2*hh, r-hh, r, r+hh, r+2*hh]]
        Y = outs[2][0]; g3s = np.array([o[1] for o in outs]); gp, ggr, gw = g3s[2]
        bg = bg_6d(r, xi); az, cz, K, W5, drdz = bg['az'], bg['cz'], bg['K'], bg['W5'], bg['drdz']
        gpz, ggrz, gwz = drdz * np.tensordot(ww, g3s, axes=1)
        gdphi = (ggrz - (2*(az-cz)*gp + gpz - 2*(az+cz)*ggr + 0.5*K*gw)) / cz
        gchih = (gwz - (6*K*gp + 2*K*ggr - 2*(az+cz)*gw)) / (4*W5)
        return Y, np.array([gp, gpz, ggr, gw, gdphi, gchih])

    rs = np.linspace(r_a + 0.002, r_b - 0.002, 160); dr_s = rs[1] - rs[0]
    diff_int = 0.0
    for r in rs:
        Y1, g1 = eval_g_cut(r, sol0); Y2, g2 = eval_g_cut(r, sol2)
        dzdr = bg_6d(r, xi)['dzdr']
        diff_int += dzdr * dr_s * (inner_density_z(r, Y2, g1, xi).real - inner_density_z(r, g2, Y1, xi).real)
    rel_4xi = abs(diff_int - 4.0 * xi) / (4.0 * xi)
    print(f"    Cutoff pairing <Y_m2, A Y_m0> - <A Y_m2, Y_m0> = {diff_int:+.6f} vs +4*xi = {+4*xi:+.6f} (rel_err={rel_4xi:.2e})")
    assert rel_4xi < 1e-5

    # 4b) Exact codimension-1 right-endpoint functional c_bdy(Y) = lim_{t->0} t^{-gamma_w} wry(t):
    N = 45; uR = 4.0
    xL, xG, I_LG, D_LG = cheb_lobatto_to_gauss(N)
    half = 0.5 * (uR - uL); u_G = 0.5 * (uL + uR) + half * xG
    Du_LG = D_LG / half; wG = fejer1_weights(N, half)
    n_u = 3 * (N + 1)
    L = np.zeros((6 * N, n_u))
    for k, u in enumerate(u_G):
        bg = bg_6d(u * u, xi)
        az, cz, K, W5, mu, dzdr = bg['az'], bg['cz'], bg['K'], bg['W5'], bg['mu'], bg['dzdr']
        dzdu = 2.0 * u * dzdr; wt = np.sqrt(wG[k] * dzdu * mu)
        I_k = I_LG[k, :]; Dz_k = Du_LG[k, :] / dzdu
        L[6*k+0, 0::3] = wt * np.sqrt(2.0) * I_k
        L[6*k+1, 1::3] = wt * I_k
        L[6*k+2, 0::3] = -2.0 * wt * I_k; L[6*k+2, 1::3] = -wt * I_k
        L[6*k+3, 2::3] = wt * np.sqrt(0.5) * I_k
        L[6*k+4, 0::3] = wt * np.sqrt(0.5) * (-Dz_k - 2*(az-cz)*I_k) / cz
        L[6*k+4, 1::3] = wt * np.sqrt(0.5) * ( Dz_k + 2*(az+cz)*I_k) / cz
        L[6*k+4, 2::3] = wt * np.sqrt(0.5) * (-0.5*K*I_k) / cz
        L[6*k+5, 0::3] = wt * np.sqrt(0.5) * (-6*K*I_k) / (4*W5)
        L[6*k+5, 1::3] = wt * np.sqrt(0.5) * (-2*K*I_k) / (4*W5)
        L[6*k+5, 2::3] = wt * np.sqrt(0.5) * (Dz_k + 2*(az+cz)*I_k) / (4*W5)

    H = L.T @ L + 1e-14 * np.eye(n_u)
    t_R = bg_6d(uR**2, xi)['dzdr'] / C_R
    def min_norm_sq(c_row):
        KKT = np.block([[H, c_row[:, None]], [c_row[None, :], np.zeros((1, 1))]])
        sol = np.linalg.solve(KKT, np.concatenate([np.zeros(n_u), [1.0]]))
        v = L @ sol[:n_u]
        return float(np.dot(v, v))
    c_wry_R = np.zeros(n_u); c_wry_R[3*N + 2] = t_R ** (-GAMMA_W)
    c_psi_L = np.zeros(n_u); c_psi_L[0] = 1.0
    mn_R = min_norm_sq(c_wry_R)
    mn_L = min_norm_sq(c_psi_L)
    print(f"    Boundedness of c_bdy: min||Y||^2(c_bdy=1) = {mn_R:.5f} (> 0!), vs min||Y||^2(psi(0)=1) = {mn_L:.2e} (-> 0)")
    assert mn_R > 0.09 and mn_L < 1e-8


# ============================================================================
# STAGGERED CHEBYSHEV SOLVER FOR FULL 10D IIB
# ============================================================================
def solve_full_iib(xi, left_bc='friedrichs', theta_R=0.0, N=55, uL=1e-3, uR=4.2):
    xL, xG, I_LG, D_LG = cheb_lobatto_to_gauss(N)
    half = 0.5 * (uR - uL)
    u_G = 0.5 * (uL + uR) + half * xG
    Du_LG = D_LG / half
    n_tot = 6 * (N + 1)
    A = np.zeros((n_tot, n_tot)); Bm = np.zeros((n_tot, n_tot))
    for k, u in enumerate(u_G):
        r = u * u
        M0, bg = ode_M(r, xi, 0.0)
        M1 = (ode_M(r, xi, 1.0)[0] - M0).real; M0 = M0.real
        dzdu = 2.0 * u * bg['dzdr']
        dlog_dzdu = 1.0 / u + 2.0 * u * (0.5 * bg['coth_r'] - 0.25 * SQ10)
        S = np.diag([1.0, dzdu, 1.0, 1.0, 1.0, 1.0])
        Sinv = np.diag([1.0, 1.0 / dzdu, 1.0, 1.0, 1.0, 1.0])
        B0 = dzdu * (S @ M0 @ Sinv); B0[1, 1] += dlog_dzdu
        B1 = dzdu * (S @ M1 @ Sinv)
        for row in range(6):
            r_idx = 6 * k + row
            A[r_idx, row::6] += Du_LG[k, :]
            for col in range(6):
                A[r_idx, col::6] -= B0[row, col] * I_LG[k, :]
                Bm[r_idx, col::6] += B1[row, col] * I_LG[k, :]

    j_arr = np.arange(N + 1); w = (-1.0) ** j_arr; w[0] *= 0.5; w[-1] *= 0.5
    Du_N = np.zeros(N + 1)
    for m in range(N):
        Du_N[m] = (w[m] / w[N]) / (xL[N] - xL[m])
    Du_N[N] = -np.sum(Du_N)
    Du_N /= half

    r_bc = 6 * N; rR = uR**2
    coth_R = bg_6d(rR, xi)['coth_r']

    # 4 L^2_cov BCs:
    A[r_bc + 0, 0] = 2.0; A[r_bc + 0, 2] = 2.0; A[r_bc + 0, 4] = -1.0
    A[r_bc + 1, 3] = 1.0; A[r_bc + 1, 5] = -1.0
    A[r_bc + 2, 5::6] = Du_N; A[r_bc + 2, 6 * N + 5] += 2.0 * uR * (coth_R - SQ10 / 5.0)
    A[r_bc + 3, 0::6] = Du_N; A[r_bc + 3, 2::6] = -Du_N

    if left_bc == 'friedrichs':
        A[r_bc + 4, 0] = 3.0; A[r_bc + 4, 2] = 2.0
    elif left_bc == 'gr0':
        A[r_bc + 4, 2] = 1.0
    elif left_bc == 'psi0':
        A[r_bc + 4, 0] = 1.0
    elif left_bc == 'wry0':
        A[r_bc + 4, 3] = 1.0

    coeff_val = np.sin(theta_R)
    coeff_du  = -np.cos(theta_R) / (2.0 * uR * C_R) + np.sin(theta_R) * (0.5 * uR)
    for comp, wt in [(0, 4.0), (2, 2.0), (4, 1.0)]:
        A[r_bc + 5, 6 * N + comp] += wt * coeff_val
        A[r_bc + 5, comp::6]      += wt * coeff_du * Du_N

    ev, vec = eig(A, Bm)
    mask = np.isfinite(ev) & (np.abs(ev) < 120.0)
    ev = ev[mask]; vec = vec[:, mask]
    idx = np.argsort(ev.real)
    return ev[idx], vec[:, idx], xG, I_LG, Du_N, half


# ============================================================================
# CHECK 5: xi=0 BENCHMARK & COMPLEX CONJUGATE EIGENVALUES FROM W_L != 0
# ============================================================================
def check_5_xi0_and_complex_modes():
    print("[5/7] xi=0 benchmark vs 2309.04026 & complex conjugate modes from non-SA W_L != 0...")
    ev0, *_ = solve_full_iib(0.0, left_bc='friedrichs', theta_R=0.0, N=55)
    low6 = ev0[:6]
    print(f"    xi=0 lowest 6 (max|Im|={np.max(np.abs(low6.imag)):.1e}): {np.round(low6.real, 5)}")
    expected0 = np.array([0.0, 1.00398, 1.20719, 5.58157, 6.88330, 8.88221])
    assert np.max(np.abs(low6.imag)) < 1e-8
    assert np.max(np.abs(low6.real - expected0)) < 2e-3

    # Complex conjugate pair under gr(0)=0, theta_R=0 at xi=1.5:
    N = 60; uL = 1e-3; uR = 4.2
    ev, vec, xG, I_LG, Du_N, half = solve_full_iib(1.5, left_bc='gr0', theta_R=0.0, N=N, uL=uL, uR=uR)
    i0 = [i for i, z in enumerate(ev) if abs(z) < 20.0 and z.imag > 0.1][0]
    m2_c = ev[i0]
    Z = vec[:, i0].reshape(N + 1, 6)
    ZG = I_LG @ Z
    wG = fejer1_weights(N, half)
    u_G = 0.5 * (uL + uR) + half * xG
    norm_sq = sum(wG[k] * (2 * u * bg_6d(u*u, 1.5)['dzdr']) * bg_6d(u*u, 1.5)['mu']
                  * np.real(ZG[k].conj() @ KMAT_PHYS @ ZG[k]) for k, u in enumerate(u_G))
    W4 = np.array([
        [0.0, -2.0 * SQ10 / 5.0, +6.0, -6.0],
        [+2.0 * SQ10 / 5.0, 0.0,  0.0, -4.0],
        [-6.0, 0.0, 0.0, 0.0],
        [+6.0, +4.0, 0.0, 0.0],
    ])
    c_vec = np.array([Z[0, 0], Z[0, 2], Z[0, 3], Z[0, 1] / uL])
    W_L = c_vec.conj() @ W4 @ c_vec
    f1_v = 4 * Z[:, 0] + 2 * Z[:, 2] + Z[:, 4]
    f1_uR = np.dot(Du_N, f1_v)
    C14 = -f1_uR / (2.0 * uR * C_R); C13 = f1_v[-1] + 0.5 * uR * f1_uR
    W_R = W_R_EXACT * (np.conj(C13) * C14 - np.conj(C14) * C13)
    rhs = (m2_c - np.conj(m2_c)) * norm_sq
    rel_err = abs((W_R - W_L) - rhs) / abs(rhs)
    print(f"    gr(0)=0, xi=1.5 complex pair: m^2 = {m2_c.real:+.6f} +- {m2_c.imag:.6f}i")
    print(f"    Green's balance (W_R - W_L) == 2i Im(m^2) ||Y||^2: rel_err = {rel_err:.2e} (|W_R|={abs(W_R):.1e})")
    assert abs(m2_c.real - 5.206260) < 1e-4 and abs(m2_c.imag - 0.686615) < 1e-4
    assert rel_err < 1e-4 and abs(W_R) < 1e-12


# ============================================================================
# CHECK 6: UNIVERSAL PURE 6D KASNER TACHYON VIA 3 INDEPENDENT METHODS
# ============================================================================
def solve_pure_kasner_cheb(theta_R=0.0, N=50, tau_L=1e-4, tau_R=6.0):
    """
    Staggered Chebyshev solver for the exact scale-invariant pure 6D Einstein-dilaton Kasner
    5-variable system (Y_K = [psi, tau*psi_tau, gr, wry, dphi], W5=0):
      4 ODE rows (psi, tau*psi_tau, gr, dphi) + 1 algebraic row (m^2 wry = 2 K (...))!
    Wait: use 5 variables [psi, psi_tau, gr, wry, dphi] with Lobatto-to-Gauss on the 4 differential
    equations and collocation of the algebraic m^2 wry = 2 K (...) at Gauss nodes -> ZERO division by m^2!
    Better yet: use s = sqrt(tau) in [sqrt(tau_L), sqrt(tau_R)] for high resolution near tau -> 0!
    """
    sL, sR = np.sqrt(tau_L), np.sqrt(tau_R)
    xL, xG, I_LG, D_LG = cheb_lobatto_to_gauss(N)
    half = 0.5 * (sR - sL)
    s_G = 0.5 * (sL + sR) + half * xG
    Ds_LG = D_LG / half

    # 5 variables on Lobatto grid: [psi, tau*psit, gr, wry, dphi] -> wait: 5*(N+1) unknowns!
    # 4*N differential rows (rows 0,1,2,4) + N algebraic rows (row 3: 2K(...) = 0.5*m2*wry) = 5*N Gauss rows!
    # Plus 5 BCs:
    #   Wait: algebraic variable wry has NO derivative in the 5 equations (after using row 3 algebraically),
    #   so wry is determined at the N Gauss nodes AND obeys row 3 at s=sL (1 BC? No, wry has 1st-order ODE
    #   wry_z = 6K psi + 2K gr - 2(az+cz) wry! USE THAT ODE TOO — wait, that's 5 ODEs + 1 algebraic? No,
    #   the algebraic equation M[5,:]=0 is a FIRST INTEGRAL of the 5 ODEs!).
    #   EVEN CLEANER: Keep the EXACT 5 ODEs for [psi, psi_tau, gr, wry, dphi] with m^2 linear in
    #   rows 1, 4, AND replace row 3 (wry_tau) by the EXACT algebraic equation (0.5 m^2 wry = 2K(...))
    #   at N Gauss nodes + 1 boundary node sL (leaving 4 BCs for the 4 ODEs: 2 at sL + 2 at sR)!!
    n_tot = 5 * (N + 1)
    A = np.zeros((n_tot, n_tot)); Bm = np.zeros((n_tot, n_tot))
    for k, s in enumerate(s_G):
        tau = s * s
        az = A_K / tau; cz = C_K_EXP / tau; K = tau ** GAMMA_K
        # Variables: Z = [psi, q=tau*psi_tau, gr, wry, dphi]
        # d/ds = 2*s * d/dtau = -2*s * d/dz  =>  d/dtau = (1/(2s)) d/ds, d/dz = -(1/(2s)) d/ds
        # Equation 0: s * d(psi)/ds = 2 * q
        r0 = 5 * k + 0
        A[r0, 0::5] = s * Ds_LG[k, :]
        A[r0, 1::5] = -2.0 * I_LG[k, :]

        # Helper for tau * gr_z = 2(a_c - c_c) psi - q - 2(a_c + c_c) gr + 0.5*tau*K wry + c_c dphi:
        # Since gr_s = -2*s * gr_z = -(2/s) * (tau * gr_z):
        # Equation 2: s * d(gr)/ds + 2 * (tau * gr_z) = 0
        r2 = 5 * k + 2
        A[r2, 2::5] = s * Ds_LG[k, :]
        A[r2, 0::5] += 2.0 * 2.0 * (A_K - C_K_EXP) * I_LG[k, :]
        A[r2, 1::5] += 2.0 * (-1.0) * I_LG[k, :]
        A[r2, 2::5] += 2.0 * (-2.0 * (A_K + C_K_EXP)) * I_LG[k, :]
        A[r2, 3::5] += 2.0 * (0.5 * tau * K) * I_LG[k, :]
        A[r2, 4::5] += 2.0 * C_K_EXP * I_LG[k, :]

        # Equation 1: s * d(q)/ds = 2 * (q + tau^2 * psi_zz)
        # tau^2 psi_zz = 2 a_c (tau gr_z) + tau^2 (K^2 - m^2) psi + (5 a_c + c_c) q - a_c tau K wry
        r1 = 5 * k + 1
        A[r1, 1::5] = s * Ds_LG[k, :] - 2.0 * (1.0 + 5.0 * A_K + C_K_EXP) * I_LG[k, :]
        # subtract 2 * 2 a_c * (tau gr_z):
        A[r1, 0::5] -= 4.0 * A_K * (2.0 * (A_K - C_K_EXP)) * I_LG[k, :]
        A[r1, 1::5] -= 4.0 * A_K * (-1.0) * I_LG[k, :]
        A[r1, 2::5] -= 4.0 * A_K * (-2.0 * (A_K + C_K_EXP)) * I_LG[k, :]
        A[r1, 3::5] -= 4.0 * A_K * (0.5 * tau * K) * I_LG[k, :]
        A[r1, 4::5] -= 4.0 * A_K * C_K_EXP * I_LG[k, :]
        A[r1, 0::5] -= 2.0 * (tau**2 * K**2) * I_LG[k, :]
        A[r1, 3::5] -= 2.0 * (-A_K * tau * K) * I_LG[k, :]
        # RHS m^2 term: -2 * tau^2 * m^2 * psi  =>  Bm[r1, psi] = -2 * tau^2
        Bm[r1, 0::5] = -2.0 * (tau**2) * I_LG[k, :]

        # Equation 4: s * d(dphi)/ds + 2 * (tau * dphi_z) = 0
        # 2 c_c (tau dphi_z) = -8 a_c (tau gr_z) + (-8 a_c - 8 c_c) q + (2 tau^2 m^2 - 8 tau^2 K^2) psi
        #                      - 2 tau^2 m^2 gr + 8 a_c tau K wry
        # Wait: check coeff of q (= -tau psi_z):
        #   8 az (-gr_z - 2 psi_z) + (24 az + 8 cz) psi_z = -8 az gr_z + (8 az + 8 cz) psi_z = -8 az gr_z - (8 az + 8 cz)(q/tau)!
        #   EXACT!
        r4 = 5 * k + 4
        A[r4, 4::5] = s * Ds_LG[k, :]
        fac = 1.0 / C_K_EXP  # 2 * (1 / (2 c_c)) = 1 / c_c
        # add fac * (2 c_c tau dphi_z):
        A[r4, 0::5] += fac * (-8.0 * A_K * 2.0 * (A_K - C_K_EXP) - 8.0 * tau**2 * K**2) * I_LG[k, :]
        A[r4, 1::5] += fac * (-8.0 * A_K * (-1.0) - (8.0 * A_K + 8.0 * C_K_EXP)) * I_LG[k, :]
        A[r4, 2::5] += fac * (-8.0 * A_K * (-2.0 * (A_K + C_K_EXP))) * I_LG[k, :]
        A[r4, 3::5] += fac * (-8.0 * A_K * 0.5 * tau * K + 8.0 * A_K * tau * K) * I_LG[k, :]
        A[r4, 4::5] += fac * (-8.0 * A_K * C_K_EXP) * I_LG[k, :]
        # RHS m^2 term: A + m^2(...) = 0 => A = m^2 B => B = -coeff_of_m2_in_LHS
        # In LHS: + fac * 2 * tau^2 * m^2 * (psi - gr)  =>  RHS = -fac * 2 * tau^2 * m^2 * (psi - gr)
        Bm[r4, 0::5] = -fac * 2.0 * (tau**2) * I_LG[k, :]
        Bm[r4, 2::5] = +fac * 2.0 * (tau**2) * I_LG[k, :]

        # Equation 3 (EXACT algebraic W5=0 relation):
        # 2 * tau * K * [4(c_c - a_c) psi + 4 q + 4 a_c gr - c_c dphi] = 0.5 * tau * m^2 * wry
        # Wait: divide by tau (avoid tau->0 stiffness!):
        # 2 * (K / tau) * [4(c_c - a_c) psi + 4 q + 4 a_c gr - c_c dphi] = 0.5 * m^2 * wry!
        # Since K / tau = tau^{gamma_K - 1} = tau^{gamma_w} = tau^{+0.1766} -> 0 smoothly!!
        r3 = 5 * k + 3
        c_alg = tau ** GAMMA_W
        A[r3, 0::5] = c_alg * 4.0 * (C_K_EXP - A_K) * I_LG[k, :]
        A[r3, 1::5] = c_alg * 4.0 * I_LG[k, :]
        A[r3, 2::5] = c_alg * 4.0 * A_K * I_LG[k, :]
        A[r3, 4::5] = c_alg * (-C_K_EXP) * I_LG[k, :]
        Bm[r3, 3::5] = 0.5 * I_LG[k, :]

    # Lobatto derivative row at j = 0 (s = sL)
    j_arr = np.arange(N + 1); w = (-1.0) ** j_arr; w[0] *= 0.5; w[-1] *= 0.5
    Ds_0 = np.zeros(N + 1)
    for m in range(1, N + 1):
        Ds_0[m] = (w[m] / w[0]) / (xL[0] - xL[m])
    Ds_0[0] = -np.sum(Ds_0)
    Ds_0 /= half

    # 5 Boundary conditions:
    r_bc = 5 * N
    # BC 0 (tau -> 0): kill psi - gr ~ tau^{-1} -> (psi - gr)_s(sL) = 0
    A[r_bc + 0, 0::5] = Ds_0; A[r_bc + 0, 2::5] = -Ds_0
    # BC 1 (tau -> 0): cos(theta_R)*C14 + sin(theta_R)*C13 = 0 for f1 = 4*psi + 2*gr + dphi ~ C13 + C14 ln(tau)
    #   tau df1/dtau = 0.5 * sL * df1/ds = C14
    #   C13 = f1(sL) - ln(tau_L) * C14
    ln_tL = np.log(tau_L)
    coeff_val = np.sin(theta_R)
    coeff_ds  = (np.cos(theta_R) - np.sin(theta_R) * ln_tL) * (0.5 * sL)
    for comp, wt in [(0, 4.0), (2, 2.0), (4, 1.0)]:
        A[r_bc + 1, comp]    += wt * coeff_val
        A[r_bc + 1, comp::5] += wt * coeff_ds * Ds_0
    # BC 2, 3 (tau -> inf): decay of both growing modes -> psi(sR) = 0, gr(sR) = 0
    A[r_bc + 2, 5 * N + 0] = 1.0
    A[r_bc + 3, 5 * N + 2] = 1.0
    # BC 4 (algebraic variable wry at boundary sL): wry(sL) = 0 (since wry ~ tau^{+0.1766} -> 0?
    #   Wait: NO! At tau_L=1e-4, tau_L^{0.1766} = 0.197 != 0! Impose exact algebraic equation at sL instead!)
    c_alg_L = tau_L ** GAMMA_W
    A[r_bc + 4, 0] = c_alg_L * 4.0 * (C_K_EXP - A_K)
    A[r_bc + 4, 1] = c_alg_L * 4.0
    A[r_bc + 4, 2] = c_alg_L * 4.0 * A_K
    A[r_bc + 4, 4] = c_alg_L * (-C_K_EXP)
    Bm[r_bc + 4, 3] = 0.5

    ev, vec = eig(A, Bm)
    # Exclude trivial m^2 = 0 algebraic kernel (psi=gr=dphi=0) and infinite generalized eigenvalues:
    mask = np.isfinite(ev) & (np.abs(ev) > 1e-4) & (np.abs(ev) < 100.0)
    ev = ev[mask]; vec = vec[:, mask]
    idx = np.argsort(ev.real)
    return ev[idx], vec[:, idx], xG, I_LG, half, sL, sR


def check_6_universal_kasner_tachyon():
    print("[6/7] Universal pure 6D Einstein-dilaton Kasner tachyon (3 independent methods)...")
    # Method A: Staggered Chebyshev on pure Kasner across ALL theta_R in [0, pi)
    ev0, vec0, xG, I_LG, half, sL, sR = solve_pure_kasner_cheb(0.0, N=50)
    print(f"    Method A (Chebyshev, theta_R=0): m_hat_0^2 = {ev0[0].real:+.8f}, m_hat_1^2 = {ev0[1].real:+.8f}, max|Im|={np.max(np.abs(ev0[:8].imag)):.1e}")
    assert abs(ev0[0].real - (-2.265011)) < 1e-4 and abs(ev0[1].real - 2.071106) < 1e-4

    # Check mutual orthogonality <Y_i, Y_j>_phys == delta_ij on lowest 5 Kasner modes:
    N = 50; wG = fejer1_weights(N, half); s_G = 0.5 * (sL + sR) + half * xG
    K5 = np.array([[6, 0, 2, 0, 0], [0, 0, 0, 0, 0], [2, 0, 2, 0, 0], [0, 0, 0, 0.5, 0], [0, 0, 0, 0, 0.5]])
    n_chk = 5
    G_orth = np.zeros((n_chk, n_chk))
    Zs = [I_LG @ vec0[:, i].reshape(N + 1, 5).real for i in range(n_chk)]
    for k, s in enumerate(s_G):
        tau = s * s; dtau_ds = 2.0 * s
        wt = wG[k] * dtau_ds * tau  # mu * dtau = tau * dtau
        for i in range(n_chk):
            for j in range(n_chk):
                G_orth[i, j] += wt * (Zs[i][k] @ K5 @ Zs[j][k])
    d_norm = np.sqrt(np.diag(G_orth))
    G_norm = G_orth / np.outer(d_norm, d_norm)
    orth_err = np.max(np.abs(G_norm - np.eye(n_chk)))
    print(f"    Pure Kasner mutual orthogonality max|<Y_i,Y_j> - delta_ij| (5 modes) = {orth_err:.2e}")
    assert orth_err < 1e-4

    # Scan ALL theta_R in [0, pi) (36 angles):
    max_im = 0.0
    sup_m0 = -1e9
    min_n_tach = 99
    for deg in range(0, 180, 5):
        ev_t, *_ = solve_pure_kasner_cheb(np.deg2rad(deg), N=42)
        ev_low = ev_t[np.abs(ev_t) < 40.0]
        max_im = max(max_im, float(np.max(np.abs(ev_low.imag))))
        negs = ev_low[ev_low.real < -1e-4].real
        min_n_tach = min(min_n_tach, len(negs))
        if len(negs) > 0:
            sup_m0 = max(sup_m0, float(np.min(negs)))
    print(f"    Scan ALL theta_R in [0, pi) (36 BCs): max|Im|={max_im:.1e}, min #tachyons={min_n_tach}, sup m_hat_0^2={sup_m0:+.5f} (< 0!)")
    assert max_im < 1e-6 and min_n_tach >= 1 and sup_m0 < -2.0

    # Method B: Independent DOP853 shooting at theta_R = 0!
    def kasner_ode_4(tau, y, m2):
        psi, psit, gr, dphi = y
        az = A_K / tau; cz = C_K_EXP / tau; K = tau ** GAMMA_K
        wry = (2.0 * K / m2) * (4.0 * (cz - az) * psi + 4.0 * psit + 4.0 * az * gr - cz * dphi)
        gr_z = 2*(az - cz)*psi - psit - 2*(az + cz)*gr + 0.5*K*wry + cz*dphi
        psi_zz = 2*az*gr_z + (K**2 - m2)*psi + (5*az + cz)*psit - az*K*wry
        dphi_z = (8*az*(-gr_z + 2*psit) + (2*m2 - 8*K**2)*psi - (24*az + 8*cz)*psit - 2*m2*gr + 8*K*az*wry) / (2*cz)
        return np.array([psit, psi_zz, -gr_z, -dphi_z])

    A_lead = np.zeros((4, 4)); A_lead[0, 1] = 1.0
    r_grz = np.array([2*(A_K - C_K_EXP), -1.0, -2*(A_K + C_K_EXP), C_K_EXP])
    A_lead[2, :] = -r_grz
    A_lead[1, :] = 2*A_K*r_grz + np.array([0, 1 + 5*A_K + C_K_EXP, 0, 0])
    A_lead[3, :] = -(8*A_K*(-r_grz + np.array([0, 2, 0, 0])) - (24*A_K + 8*C_K_EXP)*np.array([0, 1, 0, 0])) / (2*C_K_EXP)
    _, _, Vh_L = svd(A_lead)
    K2 = Vh_L[2:, :].T  # exact 2D regular subspace at tau -> 0 for Friedrichs (C14 = 0)!
    tau0, tau_mid, tau_inf = 1e-4, 1.0, 5.2

    def shoot_det(m2):
        yL = [np.array([K2[0, j], K2[1, j]/tau0, K2[2, j], K2[3, j]]) for j in range(2)]
        solL = [solve_ivp(lambda t, y: kasner_ode_4(t, y, m2), (tau0, tau_mid), y0,
                          method='DOP853', rtol=1e-12, atol=1e-13).y[:, -1] for y0 in yL]
        M_inf = np.column_stack([kasner_ode_4(tau_inf, np.eye(4)[:, j], m2) for j in range(4)])
        ev_i, V_i = eig(M_inf)
        idx_d = np.argsort(ev_i.real)[:2]
        yR = [V_i[:, idx_d[0]].real, V_i[:, idx_d[1]].real]
        if np.max(np.abs(V_i[:, idx_d[0]].imag)) > 1e-8:
            yR = [V_i[:, idx_d[0]].real, V_i[:, idx_d[0]].imag]
        solR = [solve_ivp(lambda t, y: kasner_ode_4(t, y, m2), (tau_inf, tau_mid), y0,
                          method='DOP853', rtol=1e-12, atol=1e-13).y[:, -1] for y0 in yR]
        M4 = np.column_stack([v / np.linalg.norm(v) for v in (solL + solR)])
        return np.linalg.det(M4)

    m0_shoot = brentq(shoot_det, -2.35, -2.18, xtol=1e-10)
    m1_shoot = brentq(shoot_det, +1.95, +2.20, xtol=1e-10)
    print(f"    Method B (DOP853 shooting, theta_R=0): m_hat_0^2 = {m0_shoot:+.10f}, m_hat_1^2 = {m1_shoot:+.10f}")
    assert abs(m0_shoot - ev0[0].real) < 1e-5 and abs(m1_shoot - ev0[1].real) < 1e-5

    # Method C: Exact Rayleigh-Ritz variational upper bound on compactly supported (psi, gr) in pure Kasner!
    tau_a, tau_b, n_modes, n_quad = 0.05, 8.0, 14, 180
    half_r = 0.5 * (tau_b - tau_a); mid_r = 0.5 * (tau_a + tau_b)
    s_q, w_q = np.polynomial.legendre.leggauss(n_quad)
    t_q = mid_r + half_r * s_q; dt_q = half_r * w_q
    w3 = Polynomial([1.0, 0.0, -1.0]) ** 3
    tau_poly = Polynomial([mid_r, half_r])
    n_b = 2 * n_modes
    polys = []; Qpolys = []; c_bdy_vec = np.zeros(n_b)
    for n in range(n_modes):
        p = w3 * Legendre.basis(n).convert(kind=Polynomial)
        anti = ((tau_poly * p) * half_r).integ()
        Qp = anti(1.0) - anti
        polys.append((p, p.deriv(1)/half_r, p.deriv(2)/(half_r**2)))
        Qpolys.append(Qp)
        c_bdy_vec[n] = 6.0 * float(Qp(-1.0))
        c_bdy_vec[n_modes + n] = 2.0 * float(Qp(-1.0))

    def eval_kasner_basis(t_arr):
        s_a = (t_arr - mid_r) / half_r; M = len(t_arr)
        pv = np.zeros((M, n_b)); pt = np.zeros((M, n_b)); ptt = np.zeros((M, n_b))
        gv = np.zeros((M, n_b)); gt = np.zeros((M, n_b)); gtt = np.zeros((M, n_b))
        wv = np.zeros((M, n_b))
        for n in range(n_modes):
            p, p1, p2 = polys[n]; Qv = Qpolys[n](s_a)
            pv[:, n] = p(s_a); pt[:, n] = p1(s_a); ptt[:, n] = p2(s_a)
            wv[:, n] = (t_arr ** GAMMA_W) * 6.0 * Qv
            gv[:, n_modes+n] = pv[:, n]; gt[:, n_modes+n] = pt[:, n]; gtt[:, n_modes+n] = ptt[:, n]
            wv[:, n_modes+n] = (t_arr ** GAMMA_W) * 2.0 * Qv
        az = A_K/t_arr; cz = C_K_EXP/t_arr; K = t_arr**GAMMA_K
        az_z = A_K/t_arr**2; cz_z = C_K_EXP/t_arr**2; K_z = -GAMMA_K * t_arr**(GAMMA_K-1)
        pz = -pt; gz = -gt
        dp = (gz - pz - 2*(az-cz)[:,None]*pv + 2*(az+cz)[:,None]*gv - 0.5*K[:,None]*wv) / cz[:,None]
        wz = 6*K[:,None]*pv + 2*K[:,None]*gv - 2*(az+cz)[:,None]*wv
        nz = (gtt - ptt - 2*(az_z-cz_z)[:,None]*pv - 2*(az-cz)[:,None]*pz
              + 2*(az_z+cz_z)[:,None]*gv + 2*(az+cz)[:,None]*gz
              - 0.5*K_z[:,None]*wv - 0.5*K[:,None]*wz)
        dpz = (nz - cz_z[:,None]*dp) / cz[:,None]
        gp = -ptt + 2*az[:,None]*gz + (K**2)[:,None]*pv - (5*az+cz)[:,None]*pz - (az*K)[:,None]*wv
        gw = 2*K[:,None]*(4*(cz-az)[:,None]*pv - 4*pz + 4*az[:,None]*gv - cz[:,None]*dp)
        ggr = gp - (cz[:,None]*dpz + 4*az[:,None]*(gz + 2*pz) + 4*(K**2)[:,None]*pv - (12*az+4*cz)[:,None]*pz - 4*(az*K)[:,None]*wv)
        return pv, gv, wv, dp, gp, ggr, gw

    h_d = 2e-4; wd = np.array([1.0, -8.0, 0.0, 8.0, -1.0]) / (12.0 * h_d)
    pv, gv, wv, dp, gp, ggr, gw = eval_kasner_basis(t_q)
    gp_t = np.zeros_like(gp); ggr_t = np.zeros_like(ggr)
    for c, sh in zip(wd, [-2*h_d, -h_d, 0.0, +h_d, +2*h_d]):
        if c != 0.0:
            _, _, _, _, gp_s, ggr_s, _ = eval_kasner_basis(t_q + sh)
            gp_t += c * gp_s; ggr_t += c * ggr_s
    az = A_K/t_q; cz = C_K_EXP/t_q; K = t_q**GAMMA_K
    gdp = (-ggr_t + gp_t - 2*(az-cz)[:,None]*gp + 2*(az+cz)[:,None]*ggr - 0.5*K[:,None]*gw) / cz[:,None]

    G = np.zeros((n_b, n_b)); H = np.zeros((n_b, n_b))
    for i in range(n_quad):
        wt = dt_q[i] * t_q[i]
        G += wt * (6*np.outer(pv[i], pv[i]) + 2*np.outer(gv[i], gv[i])
                   + 2*(np.outer(pv[i], gv[i]) + np.outer(gv[i], pv[i]))
                   + 0.5*np.outer(wv[i], wv[i]) + 0.5*np.outer(dp[i], dp[i]))
        H += wt * (6*np.outer(pv[i], gp[i]) + 2*np.outer(gv[i], ggr[i])
                   + 2*(np.outer(pv[i], ggr[i]) + np.outer(gv[i], gp[i]))
                   + 0.5*np.outer(wv[i], gw[i]) + 0.5*np.outer(dp[i], gdp[i]))
    G += 0.5 * (tau_a**(2.0 + 2.0*GAMMA_W)) / (2.0 + 2.0*GAMMA_W) * np.outer(c_bdy_vec, c_bdy_vec)
    sym_err = np.linalg.norm(H - H.T) / np.linalg.norm(H)
    H_s = 0.5 * (H + H.T); G_s = 0.5 * (G + G.T)
    evA = eigh(H_s, G_s, eigvals_only=True)
    Zn = null_space(c_bdy_vec[None, :])
    evB = eigh(Zn.T @ H_s @ Zn, Zn.T @ G_s @ Zn, eigvals_only=True)
    print(f"    Method C (Rayleigh-Ritz, sym_err={sym_err:.1e}): free c_bdy -> lambda_min={evA[0]:+.6f} (< 0!); c_bdy=0 -> lambda_min={evB[0]:+.6f} (> 0!)")
    assert sym_err < 1e-10 and evA[0] < -0.70 and evB[0] > +2.0
    return m0_shoot


# ============================================================================
# CHECK 7: FULL 10D IIB STABILITY SCAN & UNIVERSAL LARGE-xi ASYMPTOTIC LAW
# ============================================================================
def check_7_full_iib_stability(m0_kasner):
    print("[7/7] Full 10D IIB stability scan across xi in [0.01, 20.0] & asymptotic law...")
    z_m, _ = quad(lambda r: bg_6d(r, 1.0)['dzdr'], 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    asymp_coeff = m0_kasner * (C_K_AMP ** ALPHA_K)
    print(f"    z_m/z_0 = {z_m:.8f}, c_K = {C_K_AMP:.8f}, alpha_K = {ALPHA_K:.8f}, m_hat_0^2*c_K^alpha = {asymp_coeff:+.6f}")
    assert abs(z_m - 2.24106396) < 1e-6 and abs(asymp_coeff - (-1.19069052)) < 1e-5

    # Small-xi onset (m_0^2 ~ -2.739 xi^2) and large-xi convergence to -1.190691 * xi^0.918861:
    for xi in [0.02, 0.1, 0.5, 1.5, 6.0, 12.0, 20.0]:
        ev, *_ = solve_full_iib(xi, left_bc='friedrichs', theta_R=0.0, N=55, uL=1e-3, uR=4.2)
        m0 = ev[0].real
        if xi <= 0.1:
            print(f"    xi={xi:5.2f}: m_0^2 = {m0:+.7f}, m_0^2/xi^2 = {m0/xi**2:+.5f}")
            assert m0 < 0 and abs(m0 / xi**2 - (-2.73)) < 0.1
        else:
            ratio = m0 / (xi ** ALPHA_K)
            print(f"    xi={xi:5.2f}: m_0^2 = {m0:+.5f}, m_0^2/xi^alpha = {ratio:+.6f} (Kasner limit: {asymp_coeff:+.6f})")
            assert m0 < 0
            if xi >= 12.0:
                assert abs(ratio - asymp_coeff) / abs(asymp_coeff) < 2e-3


if __name__ == '__main__':
    print("=========================================================================")
    print("VERIFYING SOLUTION FOR PHYSICS COMMONS PC-003698 (PC-3698)")
    print("=========================================================================")
    check_1_standalone_10d_iib()
    check_2_norm_and_green()
    check_3_endpoint_wronskians()
    check_4_obstruction_and_codim1()
    check_5_xi0_and_complex_modes()
    m0_k = check_6_universal_kasner_tachyon()
    check_7_full_iib_stability(m0_k)
    elapsed = time.perf_counter() - T_START
    print("=========================================================================")
    print(f"ALL 7 VERIFICATION SUITES PASSED! Total runtime: {elapsed:.2f}s")
    print("=========================================================================")
