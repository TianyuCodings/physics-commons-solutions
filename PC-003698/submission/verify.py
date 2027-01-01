#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-003698 (PC-3698) — Revised Submission:
"Physical norm and stability of scalar-singlet Kaluza-Klein modes in a Type IIB flux interval"

Uses ONLY Python standard library, numpy, and scipy (zero network, zero external packages).
Verifies every analytic identity, no-go obstruction theorem, domain/functional-analytic theorem,
orthogonality matrix, variational bound, and self-adjoint spectrum reported in SOLUTION.md.
"""
import time
import numpy as np
from numpy.polynomial import Polynomial, Legendre
from scipy.integrate import solve_ivp, quad
from scipy.linalg import eig, eigh, eigvalsh, svd, null_space
from scipy.optimize import brentq, minimize_scalar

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
K5_BLK = KMAT_PHYS[np.ix_([0, 2, 3, 4, 5], [0, 2, 3, 4, 5])]


# ============================================================================
# CORE 6D EINSTEIN-FRAME BACKGROUND, 6x6 ODE, NORM, WRONSKIAN, & Q-FORM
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
    mu = dzdr  # e^{3 At + Ct} = e^{Bt - At} = dz/dr
    return dict(r=r, A=A, B=B, C=C, At=At, Bt=Bt, Ct=Ct,
                az=az, cz=cz, W5=W5, K=K, mu=mu, dzdr=dzdr, drdz=drdz, coth_r=coth_r)


def ode_M(r, xi, m2):
    """6x6 matrix M(z; xi, m^2) in dY/dz = M Y for Y = [psi, psi_z, gr, wry, dphi, chih]."""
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


def W_from_derivs(bg, Y2, Y2_z, Y1, Y1_z):
    """Closed-form 8-term Lagrange-Green boundary Wronskian W(z; Y2^*, Y1)."""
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


def W_analytic(r, Y2, Y1, m2_sq, m1_sq, xi):
    M1, bg = ode_M(r, xi, m1_sq)
    M2, _  = ode_M(r, xi, m2_sq)
    return W_from_derivs(bg, Y2, M2 @ Y2, Y1, M1 @ Y1)


def inner_density_z(r, Y2, Y1, xi):
    bg = bg_6d(r, xi)
    return bg['mu'] * (np.conj(Y2) @ KMAT_PHYS @ Y1)


def M_qsym_full_iib(r, xi):
    """
    Manifestly symmetric 8x8 first-derivative quadratic-form matrix M_qsym(r; xi) for
    V = [psi, gr, wry, dphi, chih, psi_z, dphi_z, chih_z], satisfying
      int V_2^T M_qsym V_1 dz == <Y_2, A_diff Y_1>_phys
    on D_1 = C_c^inf(0, z_m) + C * Y_tail (zero 3rd derivatives, symmetric to machine precision).
    """
    M0, bg = ode_M(r, xi, 0.0); M0 = M0.real
    az, cz, K, W5, mu = bg['az'], bg['cz'], bg['K'], bg['W5'], bg['mu']
    cz_z = -8.0 * W5**2 - (3.0 * az + cz) * cz
    W5z_W5 = az - 3.0 * cz
    E6 = np.zeros((6, 8))
    E6[0, 0] = 1.0; E6[1, 5] = 1.0; E6[2, 1] = 1.0; E6[3, 2] = 1.0; E6[4, 3] = 1.0; E6[5, 4] = 1.0
    M0E = M0 @ E6

    p1z = np.zeros(8); p1z[5] = 1.0
    res4 = np.zeros(8); res4[6] = 1.0; res4 -= M0E[4]
    res5 = np.zeros(8); res5[7] = 1.0; res5 -= M0E[5]

    Cp2 = np.zeros(8); Cp2[0] = 8.0; Cp2[1] = 4.0; Cp2[3] = 2.0; Cp2[4] = -K / W5
    g2z = M0E[2]
    mu_Cp2_z = mu * ((3.0 * az + cz) * Cp2 + 4.0 * g2z)
    mu_Cp2_z[5] += mu * 8.0
    mu_Cp2_z[6] += mu * 2.0
    mu_Cp2_z[4] += mu * (-2.0 * cz * K / W5)
    mu_Cp2_z[7] += mu * (-K / W5)

    c_r4 = np.zeros(8)
    c_r4[0] = -2.0 * cz; c_r4[1] = -2.0 * cz
    c_r4[3] = -0.5 * (cz_z / cz + 2.0 * az + 2.0 * cz) + 0.5 * (3.0 * az + cz)
    c_r4[4] = 0.5 * K * cz / (2.0 * W5)
    c_r4[6] = 0.5
    c_r4 *= mu

    c_r5 = np.zeros(8)
    c_r5[2] = -2.0 * W5
    c_r5[3] = 0.5 * (2.0 * K * W5 / cz)
    c_r5[4] = -0.5 * (W5z_W5 + 2.0 * az + 2.0 * cz) + 0.5 * (3.0 * az + cz)
    c_r5[7] = 0.5
    c_r5 *= mu

    Mq = np.outer(mu_Cp2_z, p1z) + mu * np.outer(Cp2, M0E[1]) + np.outer(c_r4, res4) + np.outer(c_r5, res5)
    return 0.5 * (Mq + Mq.T), bg


def M_qsym_kasner(tau):
    """Exact W5 -> 0 limit of M_qsym_full_iib for V6 = [psi, gr, wry, dphi, psi_z, dphi_z]."""
    az = A_K / tau; cz = C_K_EXP / tau; K = tau ** GAMMA_K; mu = tau
    cz_z = cz / tau
    grz = np.array([2.0 * (az - cz), -2.0 * (az + cz), 0.5 * K, cz, 1.0, 0.0])
    m0_1 = 2.0 * az * grz + np.array([K**2, 0.0, -az * K, 0.0, -(5.0 * az + cz), 0.0])
    e_pz = np.array([0.0, 0.0, 0.0, 0.0, 1.0, 0.0])
    m0_4 = (-8.0 * az * (grz + 2.0 * e_pz)
            + np.array([-8.0 * K**2, 0.0, 8.0 * K * az, 0.0, 24.0 * az + 8.0 * cz, 0.0])) / (2.0 * cz)
    res4 = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 1.0]) - m0_4
    gw_vec = 2.0 * K * np.array([4.0 * (cz - az), 4.0 * az, 0.0, -cz, -4.0, 0.0])
    Cp2 = np.array([8.0, 4.0, 0.0, 2.0, 0.0, 0.0])
    mu_Cp2_z = mu * ((3.0 * az + cz) * Cp2 + 4.0 * grz + np.array([0.0, 0.0, 0.0, 0.0, 8.0, 2.0]))
    c_r4 = mu * np.array([-2.0 * cz, -2.0 * cz, 0.0,
                          -0.5 * (cz_z / cz + 2.0 * az + 2.0 * cz) + 0.5 * (3.0 * az + cz),
                          0.0, 0.5])
    c_gw = mu * np.array([0.0, 0.0, 0.5, -0.25 * K / cz, 0.0, 0.0])
    Mq = np.outer(mu_Cp2_z, e_pz) + mu * np.outer(Cp2, m0_1) + np.outer(c_r4, res4) + np.outer(c_gw, gw_vec)
    return 0.5 * (Mq + Mq.T)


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
    """Quadrature weights on N Gauss-Chebyshev nodes mapped to an interval of half-width `half`."""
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
    print("[1/8] Standalone 10D nonlinear Type IIB Einstein + self-dual 5-form check...")
    r0 = 0.85; dr = 5.0e-3; eps = 5.0e-4
    rng = np.random.default_rng(123)
    Y_rand = rng.normal(size=6) + 0j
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
            g = g_arr[3]; g_inv = np.linalg.inv(g)

            d1 = np.zeros((10, 10, 10), dtype=complex)
            d2 = np.zeros((10, 10, 10, 10), dtype=complex)
            d1[4] = np.tensordot(w1, g_arr, axes=1)
            d2[4, 4] = np.tensordot(w2, g_arr, axes=1)
            dg_r = np.tensordot(w1, dg_arr, axes=1)
            dg0 = dg_arr[3]
            d1[0] = -1j * omega * dg0; d1[5] = 1j * xi * dg0
            d2[0, 0] = (-omega**2) * dg0; d2[5, 5] = (-xi**2) * dg0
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
                gk = g_arr[kpt]; g3 = gk[np.ix_(idx3, idx3)]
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
        Rp1, Tp1, bp1 = eval_nl(+eps); Rm1, Tm1, bm1 = eval_nl(-eps)
        Rp2, Tp2, bp2 = eval_nl(+2 * eps); Rm2, Tm2, bm2 = eval_nl(-2 * eps)
        dR = (8.0 * (Rp1 - Rm1) - (Rp2 - Rm2)) / (12.0 * eps)
        dT = (8.0 * (Tp1 - Tm1) - (Tp2 - Tm2)) / (12.0 * eps)
        dbi = (8.0 * (bp1 - bm1) - (bp2 - bm2)) / (12.0 * eps)
        bg_err = np.max(np.abs(R0 - T0)) / np.max(np.abs(R0))
        lin_err = np.max(np.abs(dR - dT)) / np.max(np.abs(dR))
        bi_err = abs(dbi) / max(np.max(np.abs(dR)), 1.0)
        return bg_err, lin_err, bi_err

    for label, xi, m2 in [
        ("Negative m^2=-2.0 (xi=1.5)", 1.5, -2.0),
        ("Positive m^2=+2.5 (xi=1.5)", 1.5, +2.5),
        ("High-xi  m^2=-11.679 (xi=12)", 12.0, -11.679),
    ]:
        bg_e, lin_e, bi_e = eval_10d_eom(xi, m2, m2)
        print(f"    {label:30s}: bg_err={bg_e:.2e}, lin_10D_Einstein={lin_e:.2e}, lin_Bianchi={bi_e:.2e}")
        assert bg_e < 1e-10 and lin_e < 2e-8 and bi_e < 1e-8

    _, lin_bad, _ = eval_10d_eom(1.5, -2.0, +2.0)
    print(f"    Negative control (m^2 sign flip): lin_10D_Einstein={lin_bad:.2e} (O(1) mismatch)")
    assert lin_bad > 0.1


# ============================================================================
# CHECK 2: POSITIVE-DEFINITE NORM, GREEN'S IDENTITY, NON-SYMMETRIZABILITY,
#          AND xi=0 NORM IDENTITY VS MOURAD-SAGNOTTI (2309.04026) EQ (11.8)
# ============================================================================
def check_2_norm_green_and_ms_link():
    print("[2/8] Positive-definite norm, Green's identity, non-symmetrizability, & xi=0 MS norm link...")
    eigs_K5 = eigvalsh(K5_BLK)
    print(f"    Eigenvalues of physical kinetic metric K_5: {np.round(eigs_K5, 6)}")
    assert np.all(eigs_K5 > 0.49)

    # Complex (m1^2, m2^2) integral Lagrange-Green identity:
    xi = 1.7; m1_sq = 1.4 + 0.8j; m2_sq = -0.3 + 0.5j
    rng = np.random.default_rng(777)
    Y1_0 = rng.normal(size=6) + 1j * rng.normal(size=6)
    Y2_0 = rng.normal(size=6) + 1j * rng.normal(size=6)
    def rhs(r, st):
        Y1, Y2 = st[:6], st[6:12]
        M1, bg = ode_M(r, xi, m1_sq); M2, _ = ode_M(r, xi, m2_sq)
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

    # Non-existence of any m^2-independent skew-symmetric 6x6 pointwise symplectic matrix Omega(z):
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
        Pinv = np.linalg.inv(sol_phi.y[:, k].reshape(6, 6))
        M0k, _ = ode_M(rk, xi, 0.0)
        M1k = (ode_M(rk, xi, 1.0)[0] - M0k).real
        for a in range(6):
            for b in range(a, 6):
                rows.append([(M1k.T @ (Pinv.T @ E @ Pinv) + (Pinv.T @ E @ Pinv) @ M1k)[a, b] for E in skew_basis])
    s_symp = svd(np.array(rows), compute_uv=False)
    print(f"    Pointwise m^2-indep 6x6 Omega(z) obstruction: s_min/s_max = {s_symp[-1]/s_symp[0]:.3e} (>> 1e-15)")
    assert s_symp[-1] / s_symp[0] > 1e-6

    # xi = 0 identity linking physical norm of (wry, chih) to MS Schrodinger variable f_MS = e^{(A+15C)/2} wry:
    m2_t = 3.7
    def rhs_w(r, y):
        bg = bg_6d(r, 0.0); w, ch = y
        wz = -2.0 * (bg['az'] + bg['cz']) * w + 4.0 * bg['W5'] * ch
        chz = ((8.0 * bg['W5']**2 - 0.5 * m2_t) / (2.0 * bg['W5'])) * w - 2.0 * bg['cz'] * ch
        return bg['dzdr'] * np.array([wz, chz])
    sol_w = solve_ivp(rhs_w, (0.3, 2.5), [1.0, 0.4], method='DOP853', rtol=1e-13, atol=1e-14, dense_output=True)
    # Verify MS potential eq (11.8) of 2309.04026 at r0 = 1.2:
    r0 = 1.2; hh = 1e-4
    w1 = np.array([1.0, -8.0, 0.0, 8.0, -1.0]) / (12.0 * hh)
    w2 = np.array([-1.0, 16.0, -30.0, 16.0, -1.0]) / (12.0 * hh**2)
    fs = np.array([np.exp(0.5 * bg_6d(r0 + k*hh, 0.0)['A'] + 7.5 * bg_6d(r0 + k*hh, 0.0)['C']) * sol_w.sol(r0 + k*hh)[0]
                   for k in (-2, -1, 0, 1, 2)])
    bg0 = bg_6d(r0, 0.0)
    fzz = (np.dot(w2, fs) - (0.5 * bg0['coth_r'] - 0.25 * SQ10) * np.dot(w1, fs)) * (bg0['drdz']**2)
    V_num = fzz / fs[2] + m2_t
    V_ms = (np.exp(np.sqrt(2.5) * r0) / (320.0 * np.sinh(r0)**3)) * (18*SQ10*np.sinh(2*r0) + 9*np.cosh(2*r0) + 131.0)
    err_V = abs(V_num - V_ms) / abs(V_ms)
    # Verify integral norm identity 0.5 int mu (w^2 + ch^2) dz == 0.5 m^2 int f_MS^2 dz + [mu w ch / (8 W5)]:
    def rhs_id(r, st):
        w, ch = st[:2]; bg = bg_6d(r, 0.0)
        fms = np.exp(0.5 * bg['A'] + 7.5 * bg['C']) * w
        d_phys = bg['dzdr'] * 0.5 * bg['mu'] * (w**2 + ch**2)
        d_ms   = bg['dzdr'] * 0.5 * m2_t * (fms**2)
        return np.concatenate([rhs_w(r, [w, ch]), [d_phys, d_ms]])
    sol_id = solve_ivp(rhs_id, (0.3, 2.5), [1.0, 0.4, 0.0, 0.0], method='DOP853', rtol=1e-13, atol=1e-14)
    def bdy(r, y):
        bg = bg_6d(r, 0.0); return (bg['mu'] / (8.0 * bg['W5'])) * y[0] * y[1]
    I_phys = sol_id.y[2, -1]
    I_rhs  = sol_id.y[3, -1] + (bdy(2.5, sol_id.y[:2, -1]) - bdy(0.3, [1.0, 0.4]))
    err_id = abs(I_phys - I_rhs) / abs(I_phys)
    print(f"    xi=0 MS eq.(11.8) V_MS match rel_err = {err_V:.2e}; norm identity rel_err = {err_id:.2e}")
    assert err_V < 1e-6 and err_id < 1e-11


# ============================================================================
# CHECK 3: ENDPOINT FROBENIUS STRUCTURE, CLOSED-FORM W_4 AND W_R (m1 != m2)
# ============================================================================
def check_3_endpoint_wronskians():
    print("[3/8] Endpoint Frobenius structure, closed-form W_4 (Pf=+16*xi), & W_R (m1 != m2)...")
    uL = 1e-3; rL = uL**2
    bgL = bg_6d(rL, 1.5); dzduL = 2.0 * uL * bgL['dzdr']
    M0_L, _ = ode_M(rL, 1.5, 0.0)
    S = np.diag([1.0, dzduL, 1.0, 1.0, 1.0, 1.0]); Sinv = np.diag([1.0, 1.0 / dzduL, 1.0, 1.0, 1.0, 1.0])
    dlog_dzdu = 1.0 / uL + 2.0 * uL * (0.5 * bgL['coth_r'] - 0.25 * SQ10)
    B_L = uL * (dzduL * (S @ M0_L.real @ Sinv)); B_L[1, 1] += uL * dlog_dzdu
    eigs_B0 = np.sort(np.linalg.eigvals(B_L).real)
    print(f"    Left-endpoint B_0 eigenvalues: {np.round(eigs_B0, 5)} (analytic: [-4, -4, 0, 0, 0, +1])")
    assert np.max(np.abs(eigs_B0 - np.array([-4, -4, 0, 0, 0, 1]))) < 1e-3

    B_L0 = np.zeros((6, 4), dtype=complex)
    B_L0[:, 0] = [1, 0, 0, 0, 2, 0]; B_L0[:, 1] = [0, 0, 1, 0, 2, 0]
    B_L0[:, 2] = [0, 0, 0, 1, 0, 1]; B_L0[:, 3] = [0, uL / dzduL, 0, 0, 0, 0]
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
    print("    Closed-form W_4 and Pf(W_4) = +16*xi verified across xi in {0, 1.5, 4}, m^2 in [-2, 5] (err < 2e-4).")

    # Right-endpoint W_R verified for BOTH m1^2 = m2^2 AND m1^2 != m2^2!
    rR = 20.0; xi_t = 1.5; bgR = bg_6d(rR, xi_t)
    J2 = np.array([[0.0, 1.0], [-1.0, 0.0]])
    def get_VR_TR(m2_val):
        M, _ = ode_M(rR, xi_t, m2_val)
        c1 = M[5, :].copy(); c1[5] += 2.0 * bgR['cz']
        c2 = M[0, :] - M[2, :]
        _, _, Vh = svd(np.vstack([c1, c2]))
        VR = Vh[2:, :].conj().T
        TR = np.zeros((2, 4))
        for k in range(4):
            Y = VR[:, k].real; Yr = bgR['dzdr'] * (M.real @ Y)
            f1 = 4*Y[0] + 2*Y[2] + Y[4]; f1_r = 4*Yr[0] + 2*Yr[2] + Yr[4]
            # Since t ~ (sqrt(2)*C_R)^{-1} exp(-C_R * r), ln(t) = -C_R * r - ln(sqrt(2)*C_R),
            # so f1 = C13 + C14*ln(t) => C14 = -f1_r/C_R, C13 = f1 - (r + ln(sqrt(2)*C_R)/C_R)*f1_r.
            TR[0, k] = f1 - (rR + np.log(np.sqrt(2.0) * C_R) / C_R) * f1_r
            TR[1, k] = -f1_r / C_R
        return VR, TR
    for m1_t, m2_t in [(1.0, 1.0), (1.0, 2.5)]:
        VR1, TR1 = get_VR_TR(m1_t); VR2, TR2 = get_VR_TR(m2_t)
        WR_num = np.array([[W_analytic(rR, VR2[:, i], VR1[:, j], m2_t, m1_t, xi_t).real for j in range(4)] for i in range(4)])
        WR_pred = W_R_EXACT * (TR2.T @ J2 @ TR1)
        rel_e = np.linalg.norm(WR_num - WR_pred) / np.linalg.norm(WR_num)
        s_wr = svd(WR_num, compute_uv=False)
        print(f"    Right W_R (m1^2={m1_t}, m2^2={m2_t}): rel_err = {rel_e:.2e}, svals = [{s_wr[0]:.3e}, {s_wr[1]:.3e}, {s_wr[2]:.2e}, {s_wr[3]:.2e}]")
        assert rel_e < 3e-3 and s_wr[2] / s_wr[0] < 3e-3


# ============================================================================
# CHECK 4: NO-GO OBSTRUCTION, OVERDETERMINED SHOOTING, c_bdy BOUNDEDNESS (IIB &
#          KASNER), DENSE MINIMAL DOMAIN D_1, AND L_2 ZERO MODE h_0
# ============================================================================
def check_4_obstruction_domains_and_cbdy():
    print("[4/8] Rank-6 no-go obstruction, 6x5 shooting, c_bdy boundedness, D_1 density & h_0...")
    xi = 1.5; uL = 1e-3; rL = uL**2; r_a = 0.2; r_b = 0.9

    # 4a) Full 4x4 smooth cutoff pairing matrix P4 == -W4 on D(A_max) \cap H_0:
    dzduL = 2.0 * uL * bg_6d(rL, xi)['dzdr']
    B_L0 = np.zeros((6, 4))
    B_L0[:, 0] = [1, 0, 0, 0, 2, 0]; B_L0[:, 1] = [0, 0, 1, 0, 2, 0]
    B_L0[:, 2] = [0, 0, 0, 1, 0, 1]; B_L0[:, 3] = [0, uL / dzduL, 0, 0, 0, 0]
    def rhs_m1(r, y):
        M, bg = ode_M(r, xi, 1.0); return bg['dzdr'] * (M.real @ y)
    sols = [solve_ivp(rhs_m1, (rL, r_b), B_L0[:, j], method='DOP853', rtol=1e-13, atol=1e-14, dense_output=True)
            for j in range(4)]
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
            Y = Ys[2]; bg = bg_6d(rr, xi); Yz = bg['drdz'] * np.tensordot(w2, Ys, axes=1)
            M0, _ = ode_M(rr, xi, 0.0); res = Yz - M0.real @ Y
            gp = -res[1]; ggr = gp - bg['cz'] * res[4]; gw = -4.0 * bg['W5'] * res[5]
            return Y, np.array([gp, ggr, gw])
        outs = [get_g3(x) for x in [r-2*hh, r-hh, r, r+hh, r+2*hh]]
        Y = outs[2][0]; g3s = np.array([o[1] for o in outs]); gp, ggr, gw = g3s[2]
        bg = bg_6d(r, xi); az, cz, K, W5, drdz = bg['az'], bg['cz'], bg['K'], bg['W5'], bg['drdz']
        gpz, ggrz, gwz = drdz * np.tensordot(ww, g3s, axes=1)
        gdphi = (ggrz - (2*(az-cz)*gp + gpz - 2*(az+cz)*ggr + 0.5*K*gw)) / cz
        gchih = (gwz - (6*K*gp + 2*K*ggr - 2*(az+cz)*gw)) / (4*W5)
        return Y, np.array([gp, gpz, ggr, gw, gdphi, gchih])
    rs = np.linspace(r_a + 0.002, r_b - 0.002, 100); dr_s = rs[1] - rs[0]
    P4 = np.zeros((4, 4))
    for r in rs:
        dzdr = bg_6d(r, xi)['dzdr']
        Ygs = [eval_g_cut(r, sols[j]) for j in range(4)]
        for i in range(4):
            for j in range(4):
                P4[i, j] += dzdr * dr_s * (inner_density_z(r, Ygs[i][0], Ygs[j][1], xi).real
                                           - inner_density_z(r, Ygs[i][1], Ygs[j][0], xi).real)
    W4_ex = np.array([
        [0.0, -2.0*SQ10/5.0, +4.0*xi, -6.0],
        [+2.0*SQ10/5.0, 0.0, 0.0, -4.0],
        [-4.0*xi, 0.0, 0.0, 0.0],
        [+6.0, +4.0, 0.0, 0.0],
    ])
    err_P4 = np.max(np.abs(P4 - (-W4_ex)))
    print(f"    4a) 4x4 cutoff pairing max|P4 - (-W4)| = {err_P4:.2e} (rank 4, Pf = {+16*xi:+.1f})")
    assert err_P4 < 5e-4

    # 4b) Direct overdetermined 6x5 shooting check on source-free 6th-order ODE with Lagrangian 3-BC:
    #     {3*psi(0)+2*gr(0)=0, wry(0)=0} (W_4=0) + {C14=0} (W_R=0) + 4 L^2 conditions = 7 conditions!
    eA = np.array([2.0, 0.0, -3.0, 0.0, -2.0, 0.0]); eB = np.array([0.0, uL/dzduL, 0.0, 0.0, 0.0, 0.0])
    assert abs(W_analytic(rL, eA, eB, 1.0, 1.0, xi).real) < 1e-12
    r_mid = 2.0; rR = 14.0
    s5_min = 1e9
    for m2 in np.linspace(-4.0, 12.0, 17):
        def rhs_s(r, y):
            M, bg = ode_M(r, xi, m2); return bg['dzdr'] * (M.real @ y)
        cols = []
        for y0 in [eA, eB]:
            v_e = solve_ivp(rhs_s, (rL, r_mid), y0, method='DOP853', rtol=1e-11, atol=1e-12).y[:, -1]
            cols.append(v_e / np.linalg.norm(v_e))
        M_R, bgR = ode_M(rR, xi, m2)
        c1 = M_R[5, :].copy(); c1[5] += 2.0 * bgR['cz']
        c2 = M_R[0, :] - M_R[2, :]
        c3 = 4.0 * M_R[0, :] + 2.0 * M_R[2, :] + M_R[4, :]
        C = np.vstack([c1/np.linalg.norm(c1), c2/np.linalg.norm(c2), c3/np.linalg.norm(c3)])
        BR3 = svd(C)[2][3:, :].conj().T.real
        for j in range(3):
            v_e = solve_ivp(rhs_s, (rR, r_mid), BR3[:, j], method='DOP853', rtol=1e-11, atol=1e-12).y[:, -1]
            cols.append(v_e / np.linalg.norm(v_e))
        s5 = svd(np.column_stack(cols), compute_uv=False)[-1]
        s5_min = min(s5_min, float(s5))
    print(f"    4b) Overdetermined 6x5 Lagrangian shooting (xi=1.5, m^2 in [-4,12]): min s_5 = {s5_min:.4f} (>> 0, no eigenvalues)")
    assert s5_min > 0.04

    # 4c) Full 6x6 boundary Schur complement in full 10D IIB (xi=0 and 1.5) & c_bdy boundedness in pure Kasner:
    for xi_s, exp_min in [(0.0, 0.32), (1.5, 0.105)]:
        N = 50; uR = 4.0
        xL, xG, I_LG, D_LG = cheb_lobatto_to_gauss(N)
        half = 0.5 * (uR - uL); u_G = 0.5 * (uL + uR) + half * xG
        Du_LG = D_LG / half; wG = fejer1_weights(N, half)
        n_u = 3 * (N + 1); L = np.zeros((6 * N, n_u))
        for k, u in enumerate(u_G):
            bg = bg_6d(u * u, xi_s)
            az, cz, K, W5, mu, dzdr = bg['az'], bg['cz'], bg['K'], bg['W5'], bg['mu'], bg['dzdr']
            dzdu = 2.0 * u * dzdr; wt = np.sqrt(wG[k] * dzdu * mu)
            Ik = I_LG[k, :]; Dzk = Du_LG[k, :] / dzdu
            L[6*k+0, 0::3] = wt * np.sqrt(2.0) * Ik
            L[6*k+1, 1::3] = wt * Ik
            L[6*k+2, 0::3] = -2.0 * wt * Ik; L[6*k+2, 1::3] = -wt * Ik
            L[6*k+3, 2::3] = wt * np.sqrt(0.5) * Ik
            L[6*k+4, 0::3] = wt * np.sqrt(0.5) * (-Dzk - 2*(az-cz)*Ik) / cz
            L[6*k+4, 1::3] = wt * np.sqrt(0.5) * ( Dzk + 2*(az+cz)*Ik) / cz
            L[6*k+4, 2::3] = wt * np.sqrt(0.5) * (-0.5*K*Ik) / cz
            L[6*k+5, 0::3] = wt * np.sqrt(0.5) * (-6*K*Ik) / (4*W5)
            L[6*k+5, 1::3] = wt * np.sqrt(0.5) * (-2*K*Ik) / (4*W5)
            L[6*k+5, 2::3] = wt * np.sqrt(0.5) * (Dzk + 2*(az+cz)*Ik) / (4*W5)
        H = L.T @ L + 1e-14 * np.eye(n_u)
        t_R = bg_6d(uR**2, xi_s)['dzdr'] / C_R
        B = np.zeros((6, n_u))
        B[0, 0] = 1.0; B[1, 1] = 1.0; B[2, 2] = 1.0
        B[3, 3*N+0] = 1.0; B[4, 3*N+1] = 1.0; B[5, 3*N+2] = t_R ** (-GAMMA_W)
        S_bdy = np.linalg.inv(B @ np.linalg.solve(H, B.T))
        evS = eigvalsh(S_bdy)
        print(f"    4c) Full IIB 6x6 bdy Schur (xi={xi_s:.1f}): largest={evS[-1]:.5f} (c_bdy), 2nd={evS[-2]:.2e}, smallest={evS[0]:.2e}")
        assert evS[-1] > exp_min and evS[-2] < 1e-3

    # Pure Kasner c_bdy boundedness:
    N_k = 50; tau_L = 1e-5; tau_R = 12.0
    sL, sR = np.sqrt(tau_L), np.sqrt(tau_R)
    _, xG_k, I_k, D_k = cheb_lobatto_to_gauss(N_k)
    half_k = 0.5*(sR - sL); sG_k = 0.5*(sL + sR) + half_k*xG_k; Ds_k = D_k / half_k
    wG_k = fejer1_weights(N_k, half_k); n_uk = 3*(N_k + 1)
    Lk = np.zeros((5*N_k, n_uk)); Cy = np.zeros((N_k + 2, n_uk))
    for k, s in enumerate(sG_k):
        tau = s*s; dtau_ds = 2.0*s; wt = np.sqrt(wG_k[k] * dtau_ds * tau)
        az = A_K/tau; cz = C_K_EXP/tau; K = tau**GAMMA_K
        Ik = I_k[k, :]; Dzk = -Ds_k[k, :] / dtau_ds
        Lk[5*k+0, 0::3] = wt*np.sqrt(2.0)*Ik; Lk[5*k+1, 1::3] = wt*Ik
        Lk[5*k+2, 0::3] = -2*wt*Ik; Lk[5*k+2, 1::3] = -wt*Ik
        Lk[5*k+3, 2::3] = wt*np.sqrt(0.5)*Ik
        Lk[5*k+4, 0::3] = wt*np.sqrt(0.5)*(-Dzk - 2*(az-cz)*Ik)/cz
        Lk[5*k+4, 1::3] = wt*np.sqrt(0.5)*( Dzk + 2*(az+cz)*Ik)/cz
        Lk[5*k+4, 2::3] = wt*np.sqrt(0.5)*(-0.5*K*Ik)/cz
        Cy[k, 0::3] = -6*K*Ik; Cy[k, 1::3] = -2*K*Ik; Cy[k, 2::3] = Dzk + 2*(az+cz)*Ik
    Cy[N_k, 3*N_k + 2] = 1.0; Cy[N_k + 1, 2] = tau_L ** (-GAMMA_W)
    Hk = Lk.T @ Lk + 1e-15*np.eye(n_uk)
    sol_k = np.linalg.solve(np.block([[Hk, Cy.T], [Cy, np.zeros((N_k+2, N_k+2))]]),
                            np.concatenate([np.zeros(n_uk + N_k + 1), [1.0]]))
    mn_kas = float(np.dot(Lk @ sol_k[:n_uk], Lk @ sol_k[:n_uk]))
    print(f"        Pure Kasner c_bdy boundedness: min||Y||_Kasner^2(c_bdy=1) = {mn_kas:.5f} (> 0)")
    assert mn_kas > 0.25

    # 4d) Verify Y_tail in D(A_diff) \cap H_phys has W(V_R, Y_tail) -> 0 exponentially & xi=0 zero mode obeys L_2 h_0 = 0!
    max_w_tail = []
    for rR_t in [12.0, 16.0, 20.0]:
        M, bg = ode_M(rR_t, xi, 1.0)
        c1 = M[5, :].copy(); c1[5] += 2.0 * bg['cz']; c2 = M[0, :] - M[2, :]
        VR = svd(np.vstack([c1, c2]))[2][2:, :].conj().T
        h = 1e-4; w5 = np.array([1.0, -8.0, 0.0, 8.0, -1.0]) / (12.0 * h)
        def Yt(rr):
            b = bg_6d(rr, xi); w = np.exp(-2.0*(b['At'] + b['Ct']))
            return np.array([0.0, 0.0, 0.0, w, -0.5*b['K']*w/b['cz'], 0.0])
        Yts = np.array([Yt(rR_t + k*h) for k in (-2, -1, 0, 1, 2)])
        Yt_z = bg['drdz'] * np.tensordot(w5, Yts, axes=1)
        max_w_tail.append(max(abs(W_from_derivs(bg, VR[:, j].real, M.real @ VR[:, j].real, Yts[2], Yt_z)) for j in range(4)))
    print(f"    4d) max|W(V_R, Y_tail)| at r=12,16,20: {[f'{x:.2e}' for x in max_w_tail]} (-> 0 exponentially)")
    assert max_w_tail[-1] < 2e-6 and max_w_tail[-1] < 0.02 * max_w_tail[0]

    # Verify xi = 0 zero mode h_0 obeys L_2 h_0 = 0:
    def rhs_w0(r, y):
        bg = bg_6d(r, 0.0); w, ch = y
        return bg['dzdr'] * np.array([-2*(bg['az']+bg['cz'])*w + 4*bg['W5']*ch, 4*bg['W5']*w - 2*bg['cz']*ch])
    sol_h0 = solve_ivp(rhs_w0, (1e-6, 15.0), [1.0, 1.0], method='DOP853', rtol=1e-13, atol=1e-14, dense_output=True)
    h = 1e-4; w5 = np.array([1.0, -8.0, 0.0, 8.0, -1.0]) / (12.0 * h)
    r_chk = 2.0; bg_c = bg_6d(r_chk, 0.0)
    Ays = [bg_6d(r_chk+k*h, 0.0)['mu']/(8*bg_6d(r_chk+k*h, 0.0)['W5']) * sol_h0.sol(r_chk+k*h)[1] for k in (-2,-1,0,1,2)]
    res_L2_h0 = abs(0.5*bg_c['mu']*sol_h0.sol(r_chk)[0] - bg_c['drdz']*np.dot(w5, Ays) + 2*(bg_c['az']+bg_c['cz'])*Ays[2])
    print(f"        xi=0 zero mode L_2(h_0) residual at r=2.0: {res_L2_h0:.2e} (h_0 is Riesz representer of c_bdy)")
    assert res_L2_h0 < 1e-9


# ============================================================================
# STAGGERED CHEBYSHEV SOLVER FOR FULL 10D IIB (xi=0 SA & xi>0 DIAGNOSTIC)
# ============================================================================
def solve_full_iib(xi, left_bc='friedrichs', theta_R=0.0, N=60, uL=1e-3, uR=4.2):
    xL, xG, I_LG, D_LG = cheb_lobatto_to_gauss(N)
    half = 0.5 * (uR - uL); u_G = 0.5 * (uL + uR) + half * xG; Du_LG = D_LG / half
    n_tot = 6 * (N + 1)
    A = np.zeros((n_tot, n_tot)); Bm = np.zeros((n_tot, n_tot))
    for k, u in enumerate(u_G):
        r = u * u
        M0, bg = ode_M(r, xi, 0.0)
        M1 = (ode_M(r, xi, 1.0)[0] - M0).real; M0 = M0.real
        dzdu = 2.0 * u * bg['dzdr']
        dlog_dzdu = 1.0 / u + 2.0 * u * (0.5 * bg['coth_r'] - 0.25 * SQ10)
        S = np.diag([1.0, dzdu, 1.0, 1.0, 1.0, 1.0]); Sinv = np.diag([1.0, 1.0 / dzdu, 1.0, 1.0, 1.0, 1.0])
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
    Du_N[N] = -np.sum(Du_N); Du_N /= half

    r_bc = 6 * N; rR = uR**2; coth_R = bg_6d(rR, xi)['coth_r']
    A[r_bc + 0, 0] = 2.0; A[r_bc + 0, 2] = 2.0; A[r_bc + 0, 4] = -1.0
    A[r_bc + 1, 3] = 1.0; A[r_bc + 1, 5] = -1.0
    A[r_bc + 2, 5::6] = Du_N; A[r_bc + 2, 6 * N + 5] += 2.0 * uR * (coth_R - SQ10 / 5.0)
    A[r_bc + 3, 0::6] = Du_N; A[r_bc + 3, 2::6] = -Du_N

    if left_bc == 'friedrichs':
        A[r_bc + 4, 0] = 3.0; A[r_bc + 4, 2] = 2.0
    elif left_bc == 'gr0':
        A[r_bc + 4, 2] = 1.0

    # Right-endpoint BC: cos(theta_R)*C14 + sin(theta_R)*C13 = 0, using
    # C14 = -f1_u/(2*uR*C_R), C13 = f1 - (uR^2 + ln(sqrt(2)*C_R)/C_R)/(2*uR) * f1_u.
    coeff_val = np.sin(theta_R)
    coeff_du  = -np.cos(theta_R) / (2.0 * uR * C_R) - np.sin(theta_R) * (uR**2 + np.log(np.sqrt(2.0) * C_R) / C_R) / (2.0 * uR)
    for comp, wt in [(0, 4.0), (2, 2.0), (4, 1.0)]:
        A[r_bc + 5, 6 * N + comp] += wt * coeff_val
        A[r_bc + 5, comp::6]      += wt * coeff_du * Du_N

    ev, vec = eig(A, Bm)
    mask = np.isfinite(ev) & (np.abs(ev) < 120.0)
    ev = ev[mask]; vec = vec[:, mask]
    idx = np.argsort(ev.real)
    return ev[idx], vec[:, idx], xG, I_LG, Du_N, half


def overlap_matrix_iib(vec, xi, N, uL, uR, xG, I_LG, half, n_chk=6):
    wG = fejer1_weights(N, half); u_G = 0.5 * (uL + uR) + half * xG
    Zs = [I_LG @ vec[:, i].reshape(N + 1, 6) for i in range(n_chk)]
    G = np.zeros((n_chk, n_chk), dtype=complex)
    for k, u in enumerate(u_G):
        bg = bg_6d(u * u, xi); wt = wG[k] * (2.0 * u * bg['dzdr']) * bg['mu']
        for i in range(n_chk):
            for j in range(n_chk):
                G[i, j] += wt * (Zs[i][k].conj() @ KMAT_PHYS @ Zs[j][k])
    d = np.sqrt(np.real(np.diag(G)))
    Gn = G / np.outer(d, d)
    return np.max(np.abs(Gn - np.eye(n_chk)))


# ============================================================================
# CHECK 5: xi=0 SELF-ADJOINT BENCHMARK VS FINITE-xi NON-ORTHOGONALITY & COMPLEX m^2
# ============================================================================
def check_5_xi0_and_non_sa_diagnostics():
    print("[5/8] xi=0 self-adjoint orthogonality vs finite-xi non-SA overlap & complex m^2...")
    # Self-adjoint benchmark at xi = 0:
    N0 = 75; uL0 = 1e-4; uR0 = 4.8
    ev0, vec0, xG0, I0, _, h0 = solve_full_iib(0.0, left_bc='friedrichs', theta_R=0.0, N=N0, uL=uL0, uR=uR0)
    low6 = ev0[:6]
    orth0 = overlap_matrix_iib(vec0, 0.0, N0, uL0, uR0, xG0, I0, h0, n_chk=6)
    print(f"    xi=0 (self-adjoint): low6 = {np.round(low6.real, 5)}, max|Im|={np.max(np.abs(low6.imag)):.1e}, max off-diag |<i|j>|={orth0:.2e}")
    expected0 = np.array([0.0, 1.00384, 1.20719, 5.57975, 6.88330, 8.88221])
    assert np.max(np.abs(low6.imag)) < 1e-8 and np.max(np.abs(low6.real - expected0)) < 2e-3 and orth0 < 1e-5

    # Explicit confirmation of non-orthogonality for the withdrawn 2-BC finite-xi runs:
    for xi_t, exp_ov in [(0.5, 0.2586), (1.5, 0.2223)]:
        N = 60; uL = 1e-3; uR = 4.2
        ev, vec, xG, I_LG, _, half = solve_full_iib(xi_t, left_bc='friedrichs', theta_R=0.0, N=N, uL=uL, uR=uR)
        ov = overlap_matrix_iib(vec, xi_t, N, uL, uR, xG, I_LG, half, n_chk=6)
        print(f"    xi={xi_t:.1f} (withdrawn 2-BC 3psi+2gr=0, C14=0): max off-diag |<i|j>| = {ov:.5f} (non-orthogonal, W_L != 0!)")
        assert abs(ov - exp_ov) < 0.01

    # Complex conjugate pair under non-SA BC gr(0)=0, C14=0 at xi=1.5:
    N = 60; uL = 1e-3; uR = 4.2
    ev, vec, xG, I_LG, Du_N, half = solve_full_iib(1.5, left_bc='gr0', theta_R=0.0, N=N, uL=uL, uR=uR)
    i0 = [i for i, z in enumerate(ev) if abs(z) < 20.0 and z.imag > 0.1][0]
    m2_c = ev[i0]; Z = vec[:, i0].reshape(N + 1, 6); ZG = I_LG @ Z
    wG = fejer1_weights(N, half); u_G = 0.5 * (uL + uR) + half * xG
    norm_sq = sum(wG[k] * (2 * u * bg_6d(u*u, 1.5)['dzdr']) * bg_6d(u*u, 1.5)['mu']
                  * np.real(ZG[k].conj() @ KMAT_PHYS @ ZG[k]) for k, u in enumerate(u_G))
    W4 = np.array([
        [0.0, -2.0 * SQ10 / 5.0, +6.0, -6.0],
        [+2.0 * SQ10 / 5.0, 0.0, 0.0, -4.0],
        [-6.0, 0.0, 0.0, 0.0],
        [+6.0, +4.0, 0.0, 0.0],
    ])
    c_vec = np.array([Z[0, 0], Z[0, 2], Z[0, 3], Z[0, 1] / uL])
    W_L = c_vec.conj() @ W4 @ c_vec
    f1_v = 4 * Z[:, 0] + 2 * Z[:, 2] + Z[:, 4]; f1_uR = np.dot(Du_N, f1_v)
    C14 = -f1_uR / (2.0 * uR * C_R)
    C13 = f1_v[-1] - (uR**2 + np.log(np.sqrt(2.0) * C_R) / C_R) / (2.0 * uR) * f1_uR
    W_R = W_R_EXACT * (np.conj(C13) * C14 - np.conj(C14) * C13)
    rhs = (m2_c - np.conj(m2_c)) * norm_sq
    rel_err = abs((W_R - W_L) - rhs) / abs(rhs)
    print(f"    gr(0)=0, xi=1.5 complex pair: m^2 = {m2_c.real:+.6f} +- {m2_c.imag:.6f}i; Green rel_err = {rel_err:.2e} (|W_R|={abs(W_R):.1e})")
    assert abs(m2_c.real - 5.206260) < 1e-4 and abs(m2_c.imag - 0.686615) < 1e-4 and rel_err < 1e-4 and abs(W_R) < 1e-12


# ============================================================================
# CHECK 6: UNIVERSAL PURE 6D KASNER SELF-ADJOINT SPECTRUM (3 METHODS + LOG-X)
# ============================================================================
def solve_kasner_logx(theta_R=0.0, N=75, tau_L=1e-5, tau_R=6.2):
    """Staggered Lobatto-to-Gauss Chebyshev solver in x = ln(tau) for pure 6D Kasner (resolves ln(tau) exactly)."""
    xL_end, xR_end = np.log(tau_L), np.log(tau_R)
    xL, xG, I_LG, D_LG = cheb_lobatto_to_gauss(N)
    half = 0.5 * (xR_end - xL_end); x_G = 0.5 * (xL_end + xR_end) + half * xG; Dx_LG = D_LG / half
    n_tot = 5 * (N + 1)
    A = np.zeros((n_tot, n_tot)); Bm = np.zeros((n_tot, n_tot))
    AK, CK = A_K, C_K_EXP
    for k, xv in enumerate(x_G):
        tau = np.exp(xv); K = tau ** GAMMA_K; tK = tau * K
        r0 = 5*k + 0
        A[r0, 0::5] = Dx_LG[k, :]; A[r0, 1::5] = -I_LG[k, :]
        r2 = 5*k + 2
        A[r2, 2::5] = Dx_LG[k, :] - 2*(AK+CK)*I_LG[k, :]
        A[r2, 0::5] += 2*(AK-CK)*I_LG[k, :]; A[r2, 1::5] += -I_LG[k, :]
        A[r2, 3::5] += 0.5*tK*I_LG[k, :]; A[r2, 4::5] += CK*I_LG[k, :]
        r1 = 5*k + 1
        A[r1, 1::5] = Dx_LG[k, :] - (1.0 + 3*AK + CK)*I_LG[k, :]
        A[r1, 0::5] -= (4*AK*(AK-CK) + tK**2)*I_LG[k, :]
        A[r1, 2::5] -= (-4*AK*(AK+CK))*I_LG[k, :]
        A[r1, 4::5] -= (2*AK*CK)*I_LG[k, :]
        Bm[r1, 0::5] = -(tau**2)*I_LG[k, :]
        r4 = 5*k + 4; fac = 1.0 / (2.0 * CK)
        A[r4, 4::5] = Dx_LG[k, :] + fac*(-8*AK*CK)*I_LG[k, :]
        A[r4, 0::5] += fac*(-16*AK*(AK-CK) - 8*tK**2)*I_LG[k, :]
        A[r4, 1::5] += fac*(-8*CK)*I_LG[k, :]
        A[r4, 2::5] += fac*(16*AK*(AK+CK))*I_LG[k, :]
        A[r4, 3::5] += fac*(4*AK*tK)*I_LG[k, :]
        Bm[r4, 0::5] = -fac*2*(tau**2)*I_LG[k, :]
        Bm[r4, 2::5] = +fac*2*(tau**2)*I_LG[k, :]
        r3 = 5*k + 3; cw = tau ** GAMMA_W
        A[r3, 0::5] = cw*4*(CK-AK)*I_LG[k, :]; A[r3, 1::5] = cw*4.0*I_LG[k, :]
        A[r3, 2::5] = cw*4*AK*I_LG[k, :]; A[r3, 4::5] = cw*(-CK)*I_LG[k, :]
        Bm[r3, 3::5] = 0.5*I_LG[k, :]
    j_arr = np.arange(N + 1); w = (-1.0)**j_arr; w[0] *= 0.5; w[-1] *= 0.5
    Dx_0 = np.zeros(N + 1)
    for m in range(1, N + 1): Dx_0[m] = (w[m]/w[0]) / (xL[0] - xL[m])
    Dx_0[0] = -np.sum(Dx_0); Dx_0 /= half
    r_bc = 5 * N
    A[r_bc + 0, 0::5] = Dx_0; A[r_bc + 0, 2::5] = -Dx_0
    coeff_val = np.sin(theta_R); coeff_dx = np.cos(theta_R) - np.sin(theta_R) * xL_end
    for comp, wt in [(0, 4.0), (2, 2.0), (4, 1.0)]:
        A[r_bc + 1, comp] += wt * coeff_val; A[r_bc + 1, comp::5] += wt * coeff_dx * Dx_0
    A[r_bc + 2, 5*N + 0] = 1.0; A[r_bc + 3, 5*N + 2] = 1.0
    cwL = tau_L ** GAMMA_W
    A[r_bc + 4, 0] = cwL*4*(CK-AK); A[r_bc + 4, 1] = cwL*4.0; A[r_bc + 4, 2] = cwL*4*AK; A[r_bc + 4, 4] = cwL*(-CK)
    Bm[r_bc + 4, 3] = 0.5
    ev, vec = eig(A, Bm)
    mask = np.isfinite(ev) & (np.abs(ev) > 1e-4) & (np.abs(ev) < 1e4)
    ev = ev[mask]; vec = vec[:, mask]
    idx = np.argsort(ev.real)
    return ev[idx], vec[:, idx], xG, I_LG, half, xL_end, xR_end


def check_6_universal_kasner():
    print("[6/8] Universal pure 6D Einstein-dilaton Kasner spectrum (3 independent methods)...")
    K5_k = np.array([[6,0,2,0,0],[0,0,0,0,0],[2,0,2,0,0],[0,0,0,0.5,0],[0,0,0,0,0.5]])

    # Method A: Log-x Chebyshev across theta_R in [0, pi) verifying Krein monotonicity & orthogonality!
    N_k = 82
    prev_m0 = 1e9; max_orth_all = 0.0; max_im_all = 0.0
    scan_angles = [0, 30, 45, 60, 84, 90, 120, 135, 150, 165]
    ev_by_deg = {}
    for deg in scan_angles:
        ev, vec, xG, I_LG, half, xLe, xRe = solve_kasner_logx(np.deg2rad(deg), N=N_k, tau_L=1e-5, tau_R=6.2)
        ev_low = ev[np.abs(ev) < 30.0]
        max_im_all = max(max_im_all, float(np.max(np.abs(ev_low.imag))))
        ev_by_deg[deg] = ev[:3].real
        # Orthogonality of lowest 5 modes with m^2 in [-200, 30]:
        sel = np.where((ev.real > -200.0) & (ev.real < 30.0) & (np.abs(ev.imag) < 1e-4))[0][:5]
        wG = fejer1_weights(N_k, half); x_G = 0.5*(xLe + xRe) + half*xG
        Zs = [I_LG @ vec[:, i].reshape(N_k + 1, 5).real for i in sel]
        G_o = np.zeros((len(sel), len(sel)))
        for k, xv in enumerate(x_G):
            wt = wG[k] * (np.exp(xv)**2)
            for i in range(len(sel)):
                for j in range(len(sel)):
                    G_o[i, j] += wt * (Zs[i][k] @ K5_k @ Zs[j][k])
        d = np.sqrt(np.diag(G_o)); Gn = G_o / np.outer(d, d)
        orth = float(np.max(np.abs(Gn - np.eye(len(sel)))))
        max_orth_all = max(max_orth_all, orth)
        # Verify strict Krein monotonicity of m_hat_0^2(theta_R) on [0, 165 deg]:
        assert ev[0].real < prev_m0
        prev_m0 = ev[0].real
    print(f"    Method A (log-x Chebyshev, 10 angles in [0,165 deg]):")
    print(f"      theta_R=0 deg: m_hat_0^2 = {ev_by_deg[0][0]:+.8f}, m_hat_1^2 = {ev_by_deg[0][1]:+.8f}")
    print(f"      theta_R=90 deg: [{ev_by_deg[90][0]:+.5f}, {ev_by_deg[90][1]:+.5f}]; 135 deg: [{ev_by_deg[135][0]:+.5f}, {ev_by_deg[135][1]:+.5f}]; 165 deg: [{ev_by_deg[165][0]:+.2f}, {ev_by_deg[165][1]:+.5f}]")
    print(f"      Krein monotonicity verified (sup m_hat_0^2 = m_hat_0^2(0) = {ev_by_deg[0][0]:+.8f}); max|Im|={max_im_all:.1e}, max orth err={max_orth_all:.2e}")
    assert max_im_all < 1e-8 and max_orth_all < 1e-6

    # Method B: Independent DOP853 shooting at theta_R = 0, 45, 90, 135, 165 deg!
    def kasner_ode_4(tau, y, m2):
        psi, psit, gr, dphi = y
        az = A_K / tau; cz = C_K_EXP / tau; K = tau ** GAMMA_K
        wry = (2.0 * K / m2) * (4.0 * (cz - az) * psi + 4.0 * psit + 4.0 * az * gr - cz * dphi)
        gr_z = 2*(az - cz)*psi - psit - 2*(az + cz)*gr + 0.5*K*wry + cz*dphi
        psi_zz = 2*az*gr_z + (K**2 - m2)*psi + (5*az + cz)*psit - az*K*wry
        dphi_z = (8*az*(-gr_z + 2*psit) + (2*m2 - 8*K**2)*psi - (24*az + 8*cz)*psit - 2*m2*gr + 8*K*az*wry) / (2*cz)
        return np.array([psit, psi_zz, -gr_z, -dphi_z])

    d_e2 = 2.0 * (A_K + C_K_EXP) / C_K_EXP
    v0 = np.array([1.0, 0.0, 1.0, 4.0])
    eA = 0.1 * v0; eB = np.array([0.0, 0.0, 1.0, d_e2]) - ((2.0 + d_e2) / 10.0) * v0
    tau0, tau_mid, tau_inf = 1e-5, 1.0, 5.5

    def shoot_smin(theta_R, m2):
        yC0 = 0.1 * (v0 * np.log(tau0) + np.array([0.0, 1.0/tau0, 0.0, 0.0]))
        yL = [np.cos(theta_R) * eA - np.sin(theta_R) * yC0, eB.copy()]
        solL = [solve_ivp(lambda t, y: kasner_ode_4(t, y, m2), (tau0, tau_mid), y0,
                          method='DOP853', rtol=1e-12, atol=1e-13).y[:, -1] for y0 in yL]
        M_inf = np.column_stack([kasner_ode_4(tau_inf, np.eye(4)[:, j], m2) for j in range(4)])
        ev_i, V_i = eig(M_inf); idx_d = np.argsort(ev_i.real)[:2]
        yR = [V_i[:, idx_d[0]].real, V_i[:, idx_d[1]].real]
        if np.max(np.abs(V_i[:, idx_d[0]].imag)) > 1e-8:
            yR = [V_i[:, idx_d[0]].real, V_i[:, idx_d[0]].imag]
        solR = [solve_ivp(lambda t, y: kasner_ode_4(t, y, m2), (tau_inf, tau_mid), y0,
                          method='DOP853', rtol=1e-12, atol=1e-13).y[:, -1] for y0 in yR]
        QL, _ = np.linalg.qr(np.column_stack(solL)); QR, _ = np.linalg.qr(np.column_stack(solR))
        return svd(np.hstack([QL, QR]), compute_uv=False)[-1]

    # Exact brentq on normalized 4x4 shooting determinant at theta_R = 0 + bounded s_min verification at 45, 90, 135 deg:
    def shoot_det0(m2):
        solL = [solve_ivp(lambda t, y: kasner_ode_4(t, y, m2), (tau0, tau_mid), y0,
                          method='DOP853', rtol=1e-13, atol=1e-14).y[:, -1] for y0 in [eA, eB]]
        M_inf = np.column_stack([kasner_ode_4(tau_inf, np.eye(4)[:, j], m2) for j in range(4)])
        ev_i, V_i = eig(M_inf); idx_d = np.argsort(ev_i.real)[:2]
        yR = [V_i[:, idx_d[0]].real, V_i[:, idx_d[1]].real]
        if np.max(np.abs(V_i[:, idx_d[0]].imag)) > 1e-8:
            yR = [V_i[:, idx_d[0]].real, V_i[:, idx_d[0]].imag]
        solR = [solve_ivp(lambda t, y: kasner_ode_4(t, y, m2), (tau_inf, tau_mid), y0,
                          method='DOP853', rtol=1e-13, atol=1e-14).y[:, -1] for y0 in yR]
        M4 = np.column_stack(solL + solR)
        M4 /= np.linalg.norm(M4, axis=0)
        return float(np.linalg.det(M4))

    m0_shoot = brentq(shoot_det0, -2.27, -2.26, xtol=1e-12)
    m1_shoot = brentq(shoot_det0, +2.065, +2.075, xtol=1e-12)
    diffs_sh = [abs(m0_shoot - ev_by_deg[0][0]), abs(m1_shoot - ev_by_deg[0][1])]
    for deg in [45, 90, 135]:
        est = ev_by_deg[deg][0]
        r_sh = minimize_scalar(lambda m: shoot_smin(np.deg2rad(deg), m), bounds=(est - 0.02, est + 0.02),
                               method='bounded', options={'xatol': 1e-9})
        diffs_sh.append(abs(r_sh.x - est))
    print(f"    Method B (DOP853 shooting): theta_R=0 -> {m0_shoot:+.10f}, {m1_shoot:+.10f}; max diff vs Method A across 0,45,90,135 deg = {max(diffs_sh):.2e}")
    assert abs(m0_shoot - (-2.2650107824)) < 1e-7 and abs(m1_shoot - (+2.0711057089)) < 1e-7 and max(diffs_sh) < 1e-5

    # Exact Weinstein-Aronszajn ground state of H_0^Kasner = ker(c_bdy) at theta_R = 0 (Friedrichs):
    ev0_wa, vec0_wa, xG_wa, I_wa, half_wa, xLe_wa, xRe_wa = solve_kasner_logx(0.0, N=N_k, tau_L=1e-5, tau_R=6.2)
    sel_wa = np.where((ev0_wa.real > -10.0) & (ev0_wa.real < 300.0) & (np.abs(ev0_wa.imag) < 1e-4))[0]
    wG_wa = fejer1_weights(N_k, half_wa); x_G_wa = 0.5*(xLe_wa + xRe_wa) + half_wa*xG_wa
    m2_wa = []; cb2_wa = []
    for idx in sel_wa:
        ZG = I_wa @ vec0_wa[:, idx].reshape(N_k + 1, 5).real
        nrm2 = sum(wG_wa[k]*(np.exp(xv)**2)*(ZG[k] @ K5_k @ ZG[k]) for k, xv in enumerate(x_G_wa))
        cbi = sum(wG_wa[k]*(np.exp(xv)**2)*(6.0*ZG[k, 0] + 2.0*ZG[k, 2]) for k, xv in enumerate(x_G_wa)) / np.sqrt(nrm2)
        m2_wa.append(ev0_wa[idx].real); cb2_wa.append(cbi**2)
    m2_wa = np.array(m2_wa); cb2_wa = np.array(cb2_wa)
    lam0_H0_kas = brentq(lambda l: np.sum(cb2_wa / (m2_wa - l)), m2_wa[0] + 1e-4, m2_wa[1] - 1e-4)
    print(f"    Weinstein-Aronszajn exact H_0^Kasner = ker(c_bdy) Friedrichs ground state: {lam0_H0_kas:+.6f} (> 0; Parseval sum |c_bdy|^2 = {np.sum(cb2_wa):.4f})")
    assert abs(lam0_H0_kas - 0.783) < 0.01 and np.sum(cb2_wa) > 3.40

    # Method C: Exact 1st-derivative Kasner Q-form Rayleigh-Ritz on D_1^Kasner vs D_0^Kasner (incl. exact (0, tau_a) tail)!
    tau_a, tau_b, n_modes, n_quad = 0.05, 8.0, 14, 180
    half_r = 0.5*(tau_b - tau_a); mid_r = 0.5*(tau_a + tau_b)
    s_q, w_q = np.polynomial.legendre.leggauss(n_quad)
    t_q = mid_r + half_r*s_q; dt_q = half_r*w_q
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
        c_bdy_vec[n] = 6.0 * float(Qp(-1.0)); c_bdy_vec[n_modes + n] = 2.0 * float(Qp(-1.0))

    K4_k = np.array([[6, 2, 0, 0], [2, 2, 0, 0], [0, 0, 0.5, 0], [0, 0, 0, 0.5]])
    G = np.zeros((n_b, n_b)); H = np.zeros((n_b, n_b))
    for i in range(n_quad):
        tau = t_q[i]; s = s_q[i]
        az = A_K/tau; cz = C_K_EXP/tau; K = tau**GAMMA_K
        az_z = az/tau; cz_z = cz/tau; K_z = -GAMMA_K * tau**(GAMMA_K - 1)
        p = np.zeros(n_b); pt = np.zeros(n_b); ptt = np.zeros(n_b)
        g = np.zeros(n_b); gt = np.zeros(n_b); gtt = np.zeros(n_b); w = np.zeros(n_b)
        for n in range(n_modes):
            f0, f1, f2 = float(polys[n][0](s)), float(polys[n][1](s)), float(polys[n][2](s))
            Qv = float(Qpolys[n](s))
            p[n] = f0; pt[n] = f1; ptt[n] = f2; w[n] = (tau**GAMMA_W)*6.0*Qv
            g[n_modes+n] = f0; gt[n_modes+n] = f1; gtt[n_modes+n] = f2; w[n_modes+n] = (tau**GAMMA_W)*2.0*Qv
        pz = -pt; gz = -gt
        dp = (gz - pz - 2*(az-cz)*p + 2*(az+cz)*g - 0.5*K*w) / cz
        wz = 6*K*p + 2*K*g - 2*(az+cz)*w
        dpz = (gtt - ptt - 2*(az_z-cz_z)*p - 2*(az-cz)*pz + 2*(az_z+cz_z)*g + 2*(az+cz)*gz
               - 0.5*K_z*w - 0.5*K*wz - cz_z*dp) / cz
        V = np.vstack([p, g, w, dp, pz, dpz])
        G += (dt_q[i] * tau) * (V[:4].T @ K4_k @ V[:4])
        H += dt_q[i] * (V.T @ M_qsym_kasner(tau) @ V)

    st, wt_q = np.polynomial.legendre.leggauss(40)
    tt = 0.5*tau_a*(1.0 + st); dtt = 0.5*tau_a*wt_q
    tG = 0.0; tH = 0.0
    for tau, dtw in zip(tt, dtt):
        w = tau**GAMMA_W
        dp = -0.5 * (tau**(2.0 + 2.0*GAMMA_W)) / C_K_EXP
        dpz = +0.5 * (2.0 + 2.0*GAMMA_W) * (tau**(1.0 + 2.0*GAMMA_W)) / C_K_EXP
        Vt = np.array([0.0, 0.0, w, dp, 0.0, dpz])
        tG += dtw * tau * (Vt[:4] @ K4_k @ Vt[:4])
        tH += dtw * (Vt @ M_qsym_kasner(tau) @ Vt)
    G += tG * np.outer(c_bdy_vec, c_bdy_vec)
    H += tH * np.outer(c_bdy_vec, c_bdy_vec)
    sym_err = np.linalg.norm(H - H.T) / np.linalg.norm(H)
    evA = eigh(H, G, eigvals_only=True)
    Zn = null_space(c_bdy_vec[None, :])
    evB = eigh(Zn.T @ H @ Zn, Zn.T @ G @ Zn, eigvals_only=True)
    print(f"    Method C (Kasner Q-form RR, sym={sym_err:.1e}): D_1^Kasner (free c_bdy) -> {evA[0]:+.6f} (< 0); D_0^Kasner (c_bdy=0) -> {evB[0]:+.6f} (> 0)")
    assert sym_err < 1e-14 and evA[0] < -0.72 and evB[0] > +2.74
    return m0_shoot


# ============================================================================
# CHECK 7: FULL 10D IIB QUADRATIC-FORM RAYLEIGH-RITZ ON D_1 VS D_0 (ALL xi)
# ============================================================================
def check_7_full_iib_variational():
    print("[7/8] Full 10D IIB Q-form Rayleigh-Ritz on D_1 (H_phys) vs D_0 (H_0 = ker c_bdy)...")
    # 7a) Cross-check M_qsym_full_iib directly against <Y2, A_diff Y1>_phys on compactly supported bumps:
    xi_c = 1.5
    def bump_Y(r, coeffs):
        def u3(rr):
            t = (rr - 0.5) / 2.0
            if t <= 0 or t >= 1: return np.zeros(3)
            b = (t*(1-t))**5
            return b * np.array([coeffs[0] + coeffs[1]*t, coeffs[2] + coeffs[3]*t, coeffs[4] + coeffs[5]*t])
        h = 1e-4; w5 = np.array([1,-8,0,8,-1])/(12*h)
        bg = bg_6d(r, xi_c); vals = np.array([u3(r + k*h) for k in (-2,-1,0,1,2)])
        p, g, w = vals[2]; pr, grr, wr = np.tensordot(w5, vals, axes=1)
        pz, gz, wz = pr*bg['drdz'], grr*bg['drdz'], wr*bg['drdz']
        dp = (gz - (2*(bg['az']-bg['cz'])*p + pz - 2*(bg['az']+bg['cz'])*g + 0.5*bg['K']*w)) / bg['cz']
        ch = (wz - (6*bg['K']*p + 2*bg['K']*g - 2*(bg['az']+bg['cz'])*w)) / (4*bg['W5'])
        return np.array([p, pz, g, w, dp, ch])
    def bump_g(r, coeffs):
        h1 = 1e-3; w1 = np.array([1,-8,0,8,-1])/(12*h1)
        h2 = 2e-4; w2 = np.array([1,-8,0,8,-1])/(12*h2)
        def g3_at(rr):
            Ys = np.array([bump_Y(rr + k*h2, coeffs) for k in (-2,-1,0,1,2)])
            Y = Ys[2]; bg = bg_6d(rr, xi_c); Yz = bg['drdz'] * np.tensordot(w2, Ys, axes=1)
            M0, _ = ode_M(rr, xi_c, 0.0); res = Yz - M0.real @ Y
            gp = -res[1]; ggr = gp - bg['cz']*res[4]; gw = -4.0*bg['W5']*res[5]
            return Y, Yz, np.array([gp, ggr, gw])
        outs = [g3_at(r + k*h1) for k in (-2,-1,0,1,2)]
        Y, Yz, g3 = outs[2]; g3s = np.array([o[2] for o in outs]); bg = bg_6d(r, xi_c)
        gp, ggr, gw = g3; gpz, ggrz, gwz = bg['drdz'] * np.tensordot(w1, g3s, axes=1)
        gdp = (ggrz - (2*(bg['az']-bg['cz'])*gp + gpz - 2*(bg['az']+bg['cz'])*ggr + 0.5*bg['K']*gw)) / bg['cz']
        gch = (gwz - (6*bg['K']*gp + 2*bg['K']*ggr - 2*(bg['az']+bg['cz'])*gw)) / (4*bg['W5'])
        return Y, Yz, np.array([gp, gpz, ggr, gw, gdp, gch])
    c1 = [1.0, 0.5, -0.7, 1.2, 0.4, -0.9]; c2 = [-0.6, 1.1, 0.8, -0.4, 1.3, 0.2]
    rs = np.linspace(0.55, 2.45, 90); dr_s = rs[1] - rs[0]
    I_ip = 0.0; I_q = 0.0
    for r in rs:
        Y1, Y1z, g1 = bump_g(r, c1); Y2, Y2z, _ = bump_g(r, c2)
        Mq, bg = M_qsym_full_iib(r, xi_c)
        V1 = np.array([Y1[0], Y1[2], Y1[3], Y1[4], Y1[5], Y1[1], Y1z[4], Y1z[5]])
        V2 = np.array([Y2[0], Y2[2], Y2[3], Y2[4], Y2[5], Y2[1], Y2z[4], Y2z[5]])
        wt = bg['dzdr'] * dr_s
        I_ip += wt * inner_density_z(r, Y2, g1, xi_c).real
        I_q  += wt * (V2 @ Mq @ V1)
    err_q = abs(I_q - I_ip) / abs(I_ip)
    print(f"    7a) Q-form M_qsym_full_iib vs <Y2, A_diff Y1>_phys on compact bumps: rel_err = {err_q:.2e}")
    assert err_q < 5e-6

    # 7b) No-W5-division exact Rayleigh-Ritz on D_1 (H_phys) vs D_0 (H_0 = ker c_bdy) across xi in [0, 12]:
    def run_iib_rr(xi, n_modes=14, r_a=1e-4, r_b=24.0, n_quad=120):
        u_a, u_b = np.sqrt(r_a), np.sqrt(r_b)
        half = 0.5*(u_b - u_a); mid = 0.5*(u_a + u_b)
        sq, wq = np.polynomial.legendre.leggauss(n_quad)
        uq = mid + half*sq; duq = half*wq
        w3 = Polynomial([1.0, 0.0, -1.0]) ** 3
        polys = []
        for n in range(n_modes):
            p = w3 * Legendre.basis(n).convert(kind=Polynomial)
            polys.append((p, p.deriv(1)/half, p.deriv(2)/(half**2)))
        n_b = 3 * n_modes
        s8, w8 = np.polynomial.legendre.leggauss(8)
        u_edges = np.concatenate([[u_a], uq, [u_b]])
        def integrand_vec(u):
            s = (u - mid)/half; r = u*u; bg = bg_6d(r, xi)
            fac_pg = 2.0*u*xi*(bg['mu']**2); fac_ch = 2.0*u*np.exp(-0.3*SQ10*r)
            out = np.zeros(n_b)
            for n in range(n_modes):
                fv = float(polys[n][0](s))
                out[n] = 6.0*fac_pg*fv; out[n_modes+n] = 2.0*fac_pg*fv; out[2*n_modes+n] = fac_ch*fv
            return out
        I_at_q = np.zeros((n_quad, n_b)); I_acc = np.zeros(n_b)
        for k in range(n_quad):
            ua_k, ub_k = u_edges[k], u_edges[k+1]; hm = 0.5*(ub_k-ua_k); md = 0.5*(ua_k+ub_k)
            for sj, wj in zip(s8, w8): I_acc += (hm*wj) * integrand_vec(md + hm*sj)
            I_at_q[k] = I_acc.copy()
        ua_k, ub_k = u_edges[n_quad], u_edges[n_quad+1]; hm = 0.5*(ub_k-ua_k); md = 0.5*(ua_k+ub_k)
        for sj, wj in zip(s8, w8): I_acc += (hm*wj) * integrand_vec(md + hm*sj)
        c_bdy_vec = I_acc.copy()

        G = np.zeros((n_b, n_b)); H = np.zeros((n_b, n_b))
        for k, (u, duw) in enumerate(zip(uq, duq)):
            s = (u - mid)/half; r = u*u
            Mq, bg = M_qsym_full_iib(r, xi)
            az, cz, K, W5, mu, dzdr = bg['az'], bg['cz'], bg['K'], bg['W5'], bg['mu'], bg['dzdr']
            dzdu = 2.0*u*dzdr; dlog_dzdu = 1.0/u + 2.0*u*(0.5*bg['coth_r'] - 0.25*SQ10)
            az_z = -(3*az+cz)*az; cz_z = -8*W5**2 - (3*az+cz)*cz; K_z = (az-cz)*K
            p = np.zeros(n_b); pz = np.zeros(n_b); pzz = np.zeros(n_b)
            g = np.zeros(n_b); gz = np.zeros(n_b); gzz = np.zeros(n_b)
            ch = np.zeros(n_b); chz = np.zeros(n_b)
            for n in range(n_modes):
                f0, f1, f2 = float(polys[n][0](s)), float(polys[n][1](s)), float(polys[n][2](s))
                fz = f1/dzdu; fzz = (f2 - dlog_dzdu*f1)/(dzdu**2)
                p[n] = f0; pz[n] = fz; pzz[n] = fzz
                g[n_modes+n] = f0; gz[n_modes+n] = fz; gzz[n_modes+n] = fzz
                ch[2*n_modes+n] = f0; chz[2*n_modes+n] = fz
            w = np.exp(-2.0*(bg['At'] + bg['Ct'])) * I_at_q[k]
            wz = 6*K*p + 2*K*g - 2*(az+cz)*w + 4*W5*ch
            dp = (gz - pz - 2*(az-cz)*p + 2*(az+cz)*g - 0.5*K*w) / cz
            dpz = (gzz - pzz - 2*(az_z-cz_z)*p - 2*(az-cz)*pz + 2*(az_z+cz_z)*g + 2*(az+cz)*gz
                   - 0.5*K_z*w - 0.5*K*wz - cz_z*dp) / cz
            V = np.vstack([p, g, w, dp, ch, pz, dpz, chz])
            wt_z = duw * dzdu
            G += (wt_z * mu) * (V[:5].T @ K5_BLK @ V[:5])
            H += wt_z * (V.T @ Mq @ V)
        sq2, wq2 = np.polynomial.legendre.leggauss(50)
        r_tail = 0.5*(r_b + 55.0) + 0.5*(55.0 - r_b)*sq2; dr_tail = 0.5*(55.0 - r_b)*wq2
        tG = 0.0; tH = 0.0
        for r, drw in zip(r_tail, dr_tail):
            Mq, bg = M_qsym_full_iib(r, xi)
            w = np.exp(-2.0*(bg['At'] + bg['Ct'])); dp = -0.5*bg['K']*w/bg['cz']
            cz_z = -8.0*bg['W5']**2 - (3.0*bg['az']+bg['cz'])*bg['cz']
            dpz = dp * ((bg['az']-bg['cz']) - cz_z/bg['cz'] - 2.0*(bg['az']+bg['cz']))
            Vt = np.array([0.0, 0.0, w, dp, 0.0, 0.0, dpz, 0.0])
            wt_z = drw * bg['dzdr']
            tG += (wt_z * bg['mu']) * (Vt[:5] @ K5_BLK @ Vt[:5])
            tH += wt_z * (Vt @ Mq @ Vt)
        G += tG * np.outer(c_bdy_vec, c_bdy_vec)
        H += tH * np.outer(c_bdy_vec, c_bdy_vec)
        ev_f, vec_f = eigh(H, G)
        orth_f = float(np.max(np.abs(vec_f[:, :5].T @ G @ vec_f[:, :5] - np.eye(5))))
        Z0 = null_space(c_bdy_vec[None, :])
        ev_0, vec_0 = eigh(Z0.T @ H @ Z0, Z0.T @ G @ Z0)
        orth_0 = float(np.max(np.abs(vec_0[:, :5].T @ (Z0.T @ G @ Z0) @ vec_0[:, :5] - np.eye(5))))
        return ev_f, ev_0, orth_f, orth_0, vec_f[:, 0], uq, I_at_q, polys, mid, half, u_a, s8, w8, integrand_vec

    print("    7b) Extension-independent full-IIB Rayleigh-Ritz bounds on D_1 (H_phys) vs D_0 (H_0):")
    for xi_t in [0.0, 0.5, 0.9, 1.0, 1.5, 3.0, 6.0, 12.0]:
        ev_f, ev_0, of, o0, c0_f, uq, I_at_q, polys, mid, half, u_a, s8, w8, int_fn = run_iib_rr(xi_t)
        print(f"        xi={xi_t:5.1f}: D_1 (free c_bdy) <= {ev_f[0]:+9.5f} (orth={of:.1e}) | D_0 (c_bdy=0) = {ev_0[0]:+8.5f} (orth={o0:.1e})")
        assert of < 1e-9 and o0 < 1e-9 and ev_0[0] > 1.0
        if xi_t >= 0.9:
            assert ev_f[0] < 0.0
        # At xi = 1.5, also verify that the A_1^F eigenfunction has a nonzero bulk source-free defect h = A_diff Y - m^2 Y:
        if xi_t == 1.5:
            n_modes = len(polys); n_b = 3 * n_modes
            def eval_mode(r):
                ur = np.sqrt(r); idx = np.searchsorted(uq, ur) - 1
                I0 = np.zeros(n_b) if idx < 0 else I_at_q[idx].copy()
                ua_l = u_a if idx < 0 else uq[idx]
                hm = 0.5*(ur - ua_l); md = 0.5*(ur + ua_l)
                Iv = float(np.dot(c0_f, I0)) + sum((hm*wj)*float(np.dot(c0_f, int_fn(md+hm*sj))) for sj, wj in zip(s8, w8))
                s = (ur - mid)/half; bg = bg_6d(r, 1.5); dzdu = 2.0*ur*bg['dzdr']
                p = sum(c0_f[n]*float(polys[n][0](s)) for n in range(n_modes))
                pu = sum(c0_f[n]*float(polys[n][1](s)) for n in range(n_modes))
                g = sum(c0_f[n_modes+n]*float(polys[n][0](s)) for n in range(n_modes))
                gu = sum(c0_f[n_modes+n]*float(polys[n][1](s)) for n in range(n_modes))
                ch = sum(c0_f[2*n_modes+n]*float(polys[n][0](s)) for n in range(n_modes))
                w = np.exp(-2.0*(bg['At']+bg['Ct'])) * Iv; pz, gz = pu/dzdu, gu/dzdu
                dp = (gz - pz - 2*(bg['az']-bg['cz'])*p + 2*(bg['az']+bg['cz'])*g - 0.5*bg['K']*w) / bg['cz']
                return np.array([p, pz, g, w, dp, ch])
            h1 = 1e-3; w5 = np.array([1,-8,0,8,-1])/(12*h1)
            h2 = 2e-4; w5_2 = np.array([1,-8,0,8,-1])/(12*h2)
            def get_R(rr):
                def g3_at(x):
                    Ys = np.array([eval_mode(x + k*h2) for k in (-2,-1,0,1,2)])
                    b = bg_6d(x, 1.5); Y = Ys[2]; Yz = b['drdz'] * np.tensordot(w5_2, Ys, axes=1)
                    M0, _ = ode_M(x, 1.5, 0.0); res = Yz - M0.real @ Y
                    gp = -res[1]; ggr = gp - b['cz']*res[4]; gw = -4.0*b['W5']*res[5]
                    return Y, np.array([gp, ggr, gw])
                outs = [g3_at(rr + k*h1) for k in (-2,-1,0,1,2)]
                Y = outs[2][0]; g3s = np.array([o[1] for o in outs]); b = bg_6d(rr, 1.5)
                gp, ggr, gw = g3s[2]; gpz, ggrz, gwz = b['drdz']*np.tensordot(w5, g3s, axes=1)
                gdp = (ggrz - (2*(b['az']-b['cz'])*gp + gpz - 2*(b['az']+b['cz'])*ggr + 0.5*b['K']*gw))/b['cz']
                gch = (gwz - (6*b['K']*gp + 2*b['K']*ggr - 2*(b['az']+b['cz'])*gw))/(4*b['W5'])
                g = np.array([gp, gpz, ggr, gw, gdp, gch])
                return g, g - ev_f[0] * Y
            g_m, R_m = get_R(1.8)
            rel_def = np.linalg.norm(R_m[[0,2,3,4,5]]) / np.linalg.norm(g_m[[0,2,3,4,5]])
            print(f"        A_1^F (xi=1.5) bulk defect ||A_diff Y_0 - m_0^2 Y_0||/||A_diff Y_0|| at r=1.8: {rel_def:.4f} (O(1) h in ker L_2)")
            assert rel_def > 0.3


# ============================================================================
# CHECK 8: LARGE-xi EXPONENTIAL DECOUPLING OF z=0 & ASYMPTOTIC KASNER LAW
# ============================================================================
def check_8_large_xi_decoupling_and_scaling(m0_kasner):
    print("[8/8] Exponential z=0 decoupling & universal large-xi asymptotic Kasner law...")
    z_m, _ = quad(lambda r: bg_6d(r, 1.0)['dzdr'], 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    asymp_coeff = m0_kasner * (C_K_AMP ** ALPHA_K)
    print(f"    z_m/z_0 = {z_m:.8f}, c_K = {C_K_AMP:.8f}, alpha_K = {ALPHA_K:.8f}, m_hat_0^2*c_K^alpha = {asymp_coeff:+.6f}")
    assert abs(z_m - 2.24106396) < 1e-6 and abs(asymp_coeff - (-1.19069052)) < 1e-5

    # Show exponential decay of left-endpoint traces |psi(0)|, |wry(0)| and convergence to Kasner limit at large xi:
    amps_w = []
    for xi_t in [3.0, 6.0, 10.0, 15.0]:
        N = 60; uL = 1e-3; uR = 4.3
        ev, vec, xG, I_LG, _, half = solve_full_iib(xi_t, left_bc='friedrichs', theta_R=0.0, N=N, uL=uL, uR=uR)
        Z0 = vec[:, 0].reshape(N + 1, 6).real
        wG = fejer1_weights(N, half); u_G = 0.5*(uL + uR) + half*xG; ZG0 = I_LG @ Z0
        nrm = np.sqrt(sum(wG[k]*(2*u*bg_6d(u*u, xi_t)['dzdr'])*bg_6d(u*u, xi_t)['mu']*(ZG0[k]@KMAT_PHYS@ZG0[k])
                          for k, u in enumerate(u_G)))
        Z0 /= nrm
        m0 = ev[0].real; ratio = m0 / (xi_t ** ALPHA_K)
        amps_w.append(abs(Z0[0, 3]))
        print(f"    xi={xi_t:5.1f}: m_0^2/xi^alpha = {ratio:+.6f} (Kasner: {asymp_coeff:+.6f}), |psi(0)|={abs(Z0[0,0]):.2e}, |wry(0)|={abs(Z0[0,3]):.2e}")
        if xi_t >= 10.0:
            assert abs(ratio - asymp_coeff) / abs(asymp_coeff) < 2e-3
    assert amps_w[-1] < 1e-7 and amps_w[-1] < 1e-6 * amps_w[0]


if __name__ == '__main__':
    print("=========================================================================")
    print("VERIFYING REVISED SOLUTION FOR PHYSICS COMMONS PC-003698 (PC-3698)")
    print("=========================================================================")
    check_1_standalone_10d_iib()
    check_2_norm_green_and_ms_link()
    check_3_endpoint_wronskians()
    check_4_obstruction_domains_and_cbdy()
    check_5_xi0_and_non_sa_diagnostics()
    m0_k = check_6_universal_kasner()
    check_7_full_iib_variational()
    check_8_large_xi_decoupling_and_scaling(m0_k)
    elapsed = time.perf_counter() - T_START
    print("=========================================================================")
    print(f"ALL 8 VERIFICATION SUITES PASSED! Total runtime: {elapsed:.2f}s")
    print("=========================================================================")
