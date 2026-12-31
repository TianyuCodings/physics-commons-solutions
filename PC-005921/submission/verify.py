#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-005921 (Revision Round 2, Issue #11959):
Kinetic-Alfven-wave cascade versus collisionless tearing-mediated sheet disruption
in sub-ion-Larmor plasma turbulence across arbitrary (beta_i, tau = T_i/T_e).

Offline, stdlib + numpy + scipy only, zero warnings under `python3 -W error`.
"""
import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import fft as sfft
from scipy.special import erfcx, j0, j1, ive, wofz, gamma as gamma_fn
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize_scalar, root

T_START = time.time()
MAX_WORKERS = min(5, os.cpu_count() or 1)


# ============================================================================
# SHARED EXACT SOLVERS (Blocks 1-4)
# ============================================================================

def M0_func(z):
    return np.sqrt(np.pi) * z * erfcx(z)


def G_adiab(s):
    z = 1.0 / s
    if z > 50.0:
        return 3.0 - 3.0 / (z**2)
    return 1.0 / (1.0 - M0_func(z)) - 2.0 * (z**2)


def J_regime_I(tau):
    val, _ = quad(lambda s: 1.0 / (1.0 + 0.5 * (s**2) * (tau + G_adiab(s))),
                  0.0, np.inf, epsabs=1e-12, epsrel=1e-12)
    return np.sqrt((1.0 + tau) / 2.0) * val


def solve_harris_ermhd_shoot(k, de):
    """Exact 2nd-order shooting solver for ERMHD (alpha_beta=0) Harris tearing
    (f^2 + Lam^2*de^2)*psi'' = [k^2*(f^2 + Lam^2*de^2) + f*f'' + Lam^2]*psi."""
    def residual(Lam):
        kap = np.sqrt(k**2 + (Lam**2) / (1.0 + (Lam * de)**2))
        ld2 = (Lam * de)**2
        Xm = min(15.0, max(8.0, 8.0 / max(kap, 0.3)))

        def rhs(x, y):
            th = np.tanh(x)
            sech2 = 1.0 - th**2
            fpp = -2.0 * th * sech2
            q = k**2 + (th * fpp + Lam**2) / (th**2 + ld2)
            return [y[1], q * y[0]]

        sol = solve_ivp(rhs, [0.0, Xm], [1.0, 0.0], rtol=1e-11, atol=1e-13,
                        method="DOP853", max_step=0.1)
        return float(sol.y[1, -1] + kap * sol.y[0, -1])

    L0 = (2.0 / np.pi) * de / k
    lo, hi = 0.2 * L0, 2.0 * L0
    while residual(lo) * residual(hi) > 0.0:
        lo *= 0.5
        hi *= 1.5
    return float(brentq(residual, lo, hi, xtol=1e-12, rtol=1e-11))


def compute_C_QHO(a, N=120, Ymax=20.0):
    """Chebyshev spectral BVP for -u'' + (a + y^2) u = y, u(0)=0, u(inf)~1/y.
    Returns C(a) = int_0^inf (1 - y u(y)) dy so J_QHO(mu) = mu^(1/4) C(mu^(-1/2))."""
    j = np.arange(N + 1, dtype=np.float64)
    z = np.cos(np.pi * j / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c *= (-1.0)**j
    X = np.tile(z[:, None], (1, N + 1))
    D = np.outer(c, 1.0 / c) / (X - X.T + np.eye(N + 1))
    D -= np.diag(np.sum(D, axis=1))
    y = 0.5 * Ymax * (1.0 - z)
    D1 = -(2.0 / Ymax) * D
    D2 = D1 @ D1
    A = -D2 + np.diag(a + y**2)
    u_N = Ymax / (a + Ymax**2)
    u = np.zeros(N + 1)
    u[1:N] = np.linalg.solve(A[1:N, 1:N], y[1:N] - A[1:N, N] * u_N)
    u[N] = u_N
    integrand = 1.0 - y * u
    theta = np.pi * j / N
    w_cc = np.zeros(N + 1)
    ii = np.arange(1, N)
    v = np.ones(N - 1)
    for k_cc in range(1, N // 2):
        v -= 2.0 * np.cos(2.0 * k_cc * theta[ii]) / (4.0 * (k_cc**2) - 1.0)
    v -= np.cos(N * theta[ii]) / (N**2 - 1.0)
    w_cc[ii] = 2.0 * v / N
    w_cc[0] = 1.0 / (N**2 - 1.0)
    w_cc[N] = 1.0 / (N**2 - 1.0)
    val_fin = 0.5 * Ymax * np.sum(w_cc * integrand)
    tail_a = np.sqrt(a) * (0.5 * np.pi - np.arctan(Ymax / np.sqrt(a))) if a > 0.0 else 0.0
    tail_2 = -2.0 / (3.0 * (Ymax**3))
    return float(val_fin + tail_a + tail_2)


def fullgf_Do(k2, de, beta_i, tau):
    """Exact Hamiltonian 2-field arbitrary-(beta_i, tau) Full-FLR Isothermal
    Gyrofluid Fourier multiplier D(k^2), normalized to D(0) = 1."""
    beta_e = beta_i / tau
    b_e = 0.5 * beta_e * (de**2) * k2
    G0 = ive(0, b_e)
    G1 = ive(1, b_e)
    G10 = np.sqrt(np.maximum(G0, 1e-300))
    G01 = G0 - G1
    two_G20 = G01 / G10
    m00 = (1.0 / tau) + (1.0 - G0)
    m01 = G01
    m11 = -((2.0 / beta_e) + (two_G20**2))
    det = m00 * m11 - m01**2
    phi_r = (m11 * (-G10) - m01 * two_G20) / det
    B_r = (-m01 * (-G10) + m00 * two_G20) / det
    L_gf = 1.0 - G10 * phi_r + two_G20 * B_r
    L_gf0 = 2.0 * (1.0 + tau) / (2.0 + beta_i * (1.0 + 1.0 / tau))
    return L_gf / L_gf0


def make_Do(model, k2, de, alpha_beta=0.0, beta_i=1.0, tau=1.0):
    if model == "ERMHD":
        return np.ones_like(k2)
    if model == "IKAW":
        return 1.0 / (1.0 + alpha_beta * (de**2) * k2)
    if model == "FullGF":
        return fullgf_Do(k2, de, beta_i, tau)
    raise ValueError(model)


def solve_sin_cf(k, de, Do_fn, M=20000, include_eq_de2=False):
    """Exact O(M) continued-fraction Schur solver for sinusoidal sheet f(x)=sin(x)."""
    m_e = 2.0 * np.arange(M, dtype=np.float64)
    m_o = 2.0 * np.arange(M, dtype=np.float64) + 1.0
    ke2 = m_e**2 + k**2
    ko2 = m_o**2 + k**2
    Do = Do_fn(ko2)
    if include_eq_de2:
        Do = Do * (1.0 + de**2)
    diagT = np.empty(M, dtype=np.float64)
    diagT[0] = 0.5 * Do[0]
    diagT[1:] = 0.25 * (Do[:-1] + Do[1:])
    offT = np.empty(M - 1, dtype=np.float64)
    offT[0] = -Do[0] / (2.0 * np.sqrt(2.0))
    offT[1:] = -0.25 * Do[1:-1]

    def det_sign(Lam):
        d = diagT + (Lam**2) * (1.0 + (de**2) * ke2) / (ke2 - 1.0)
        val = d[-1]
        for i in range(M - 2, -1, -1):
            val = d[i] - (offT[i]**2) / val
        return val

    return brentq(det_sign, 1e-7, 1.5, xtol=1e-12)


def solve_harris_ikaw_cheb(k, de, alpha_beta, N=100, beta_map=7.0, L_dom=15.0):
    """Sinh-mapped Chebyshev solver for Harris sheet f(x)=tanh(x) with exact
    outer radiation BC psi'(L) + kappa*psi(L) = 0, kappa = sqrt(k^2 + Lambda^2)."""
    j = np.arange(N + 1, dtype=np.float64)
    z_c = np.cos(np.pi * j / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c *= (-1.0)**j
    X = np.tile(z_c[:, None], (1, N + 1))
    D_z = np.outer(c, 1.0 / c) / (X - X.T + np.eye(N + 1))
    D_z -= np.diag(np.sum(D_z, axis=1))
    t = 0.5 * (1.0 - z_c)
    D_t = -2.0 * D_z
    shb = np.sinh(beta_map)
    x = L_dom * np.sinh(beta_map * t) / shb
    xp = L_dom * beta_map * np.cosh(beta_map * t) / shb
    xpp = L_dom * (beta_map**2) * np.sinh(beta_map * t) / shb
    D1 = (1.0 / xp)[:, None] * D_t
    D2 = (1.0 / (xp**2))[:, None] * (D_t @ D_t) - (xpp / (xp**3))[:, None] * D_t

    f = np.tanh(x)
    ex = np.exp(-2.0 * np.abs(x))
    sech2 = 4.0 * ex / ((1.0 + ex)**2)
    fpp = -2.0 * f * sech2

    I = np.eye(N + 1)
    L_op = D2 - (k**2) * I
    A_psi = np.diag(f) @ L_op - np.diag(fpp)
    M_phi = I - alpha_beta * (de**2) * L_op
    M_psi = I - (de**2) * L_op
    F_op = np.diag(f)
    idx_in = np.arange(1, N)
    idx_bc = np.array([0, N])

    Lam = 0.5 * k
    for _ in range(5):
        s = (Lam**2) / (1.0 + (1.0 + alpha_beta) * (de**2) * (Lam**2))
        kappa = np.sqrt(k**2 + s)
        C_psi = np.vstack([D1[0, idx_bc], D1[N, idx_bc] + np.array([0.0, kappa])])
        R_psi = np.vstack([D1[0, idx_in], D1[N, idx_in]])
        E_psi = np.zeros((N + 1, N - 1))
        E_psi[idx_in, :] = np.eye(N - 1)
        E_psi[idx_bc, :] = -np.linalg.solve(C_psi, R_psi)

        C_phi = np.vstack([np.array([1.0, 0.0]), D1[N, idx_bc] + np.array([0.0, kappa])])
        R_phi = np.vstack([np.zeros(N - 1), D1[N, idx_in]])
        E_phi = np.zeros((N + 1, N - 1))
        E_phi[idx_in, :] = np.eye(N - 1)
        E_phi[idx_bc, :] = -np.linalg.solve(C_phi, R_phi)

        K_mat = np.linalg.solve(
            M_psi[idx_in, :] @ E_psi,
            (F_op[idx_in, :] @ E_phi) @ np.linalg.solve(
                M_phi[idx_in, :] @ E_phi, A_psi[idx_in, :] @ E_psi
            ),
        )
        eigs = np.linalg.eigvals(K_mat)
        pos = eigs[(eigs.real > 0) & (np.abs(eigs.imag) < 1e-6 * np.maximum(1e-12, eigs.real))].real
        Lam_new = float(np.sqrt(np.max(pos)))
        if abs(Lam_new - Lam) < 1e-8 * Lam:
            Lam = Lam_new
            break
        Lam = Lam_new
    return Lam


def solve_granier_porcelli(k, de, di, beta_i, N=96, beta_map=4.0):
    """Exact IKAW linear tearing solver for Porcelli et al. (2002) equilibrium
    f(x) = a_bar * sinh(x)/cosh^3(x) used in Granier et al. (2024, PoP 31, 032115, 2311.01539)."""
    alpha_beta = beta_i / (2.0 + beta_i)
    L_dom = 2.2 * np.pi
    j = np.arange(N + 1, dtype=np.float64)
    z_c = np.cos(np.pi * j / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c *= (-1.0)**j
    X = np.tile(z_c[:, None], (1, N + 1))
    D_z = np.outer(c, 1.0 / c) / (X - X.T + np.eye(N + 1))
    D_z -= np.diag(np.sum(D_z, axis=1))
    t = 0.5 * (1.0 - z_c)
    D_t = -2.0 * D_z
    shb = np.sinh(beta_map)
    x = L_dom * np.sinh(beta_map * t) / shb
    xp = L_dom * beta_map * np.cosh(beta_map * t) / shb
    xpp = L_dom * (beta_map**2) * np.sinh(beta_map * t) / shb
    D1 = (1.0 / xp)[:, None] * D_t
    D2 = (1.0 / (xp**2))[:, None] * (D_t @ D_t) - (xpp / (xp**3))[:, None] * D_t

    a_bar = 2.598
    ch = np.cosh(x)
    sh = np.sinh(x)
    f = sh / (ch**3)
    fpp = sh * (4.0 * (ch**2) - 12.0) / (ch**5)
    f_eff = f - (de**2) * fpp

    I = np.eye(N + 1)
    L_op = D2 - (k**2) * I
    A_psi = np.diag(f) @ L_op - np.diag(fpp)
    M_phi = I - alpha_beta * (de**2) * L_op
    M_psi = I - (de**2) * L_op
    F_op = np.diag(f_eff)
    idx_in = np.arange(1, N)
    idx_bc = np.array([0, N])
    C_psi = np.vstack([D1[0, idx_bc], D1[N, idx_bc]])
    R_psi = np.vstack([D1[0, idx_in], D1[N, idx_in]])
    E_psi = np.zeros((N + 1, N - 1))
    E_psi[idx_in, :] = np.eye(N - 1)
    E_psi[idx_bc, :] = -np.linalg.solve(C_psi, R_psi)
    E_phi = np.zeros((N + 1, N - 1))
    E_phi[idx_in, :] = np.eye(N - 1)
    K_mat = np.linalg.solve(
        M_psi[idx_in, :] @ E_psi,
        (F_op[idx_in, :] @ E_phi) @ np.linalg.solve(
            M_phi[idx_in, :] @ E_phi, A_psi[idx_in, :] @ E_psi
        ),
    )
    eigs = np.linalg.eigvals(K_mat)
    pos = eigs[(eigs.real > 0) & (np.abs(eigs.imag) < 1e-6 * np.maximum(1e-12, eigs.real))].real
    Lam = float(np.sqrt(np.max(pos)))
    return k * a_bar * di * np.sqrt(alpha_beta) * Lam


def solve_exact_gk(k, de, beta_i, tau, M=128, N_v=28):
    """Exact zero-closure real-symmetric collisionless linear gyrokinetic tearing
    eigensolver for f(x)=sin(x), sub-ion Boltzmann ions (b_i >> 1), exact v_par
    plasma dispersion function M0(z), exact v_perp gyroaveraging (J0, J1), exact dB_par.
    Uses alias-free 3-panel Gauss-Legendre x-quadrature scaled to M."""
    beta_e = beta_i / tau
    rho_e = np.sqrt(beta_e) * de
    af_drive = -(de**2)
    th_fac = np.sqrt((1.0 + tau) / (2.0 + beta_i * (1.0 + 1.0 / tau)))

    m_e = 2.0 * np.arange(M, dtype=np.float64)
    m_o = 2.0 * np.arange(M, dtype=np.float64) + 1.0
    k_e = np.sqrt(m_e**2 + k**2)
    k_o = np.sqrt(m_o**2 + k**2)
    b_o = 0.5 * ((k_o * rho_e)**2)
    G0_o = ive(0, b_o)
    G1_o = ive(1, b_o)

    B00_const = np.diag((1.0 / tau) + (1.0 - G0_o))
    B02_const = np.diag(G0_o - G1_o)
    B22_const = -np.diag((2.0 / beta_e) + 2.0 * (G0_o - G1_o))
    B11_const = np.diag(0.5 * (de**2) * (k_e**2))

    # Alias-free 3-panel Gauss-Legendre on [0, pi/2] resolving delta_th, rho_e, and 2*M harmonics
    d_est = max(1e-7, 0.05 * de * th_fac)
    x1 = min(3e-3, max(1e-6, 15.0 * d_est))
    x2 = min(0.08, max(5.0 * x1, 3.0 * rho_e, 1.5 * de))
    n_out = max(96, int(1.35 * M))
    xs, ws = [], []
    for a, b, n in [(0.0, x1, 48), (x1, x2, 56), (x2, 0.5 * np.pi, n_out)]:
        t, w = np.polynomial.legendre.leggauss(n)
        xs.append(0.5 * (b - a) * t + 0.5 * (b + a))
        ws.append(0.5 * (b - a) * w)
    x = np.concatenate(xs)
    wx = np.concatenate(ws)
    sin_x = np.sin(x)
    sqw = np.sqrt(wx)

    E = np.cos(np.outer(x, m_e)) * (2.0 / np.sqrt(np.pi)) * sqw[:, None]
    E[:, 0] /= np.sqrt(2.0)
    O = np.sin(np.outer(x, m_o)) * (2.0 / np.sqrt(np.pi)) * sqw[:, None]

    tv, wv = np.polynomial.legendre.leggauss(N_v)
    v = 2.75 * (tv + 1.0)
    w_v = 2.75 * wv * 2.0 * v * np.exp(-(v**2))
    a_o = np.outer(v, k_o * rho_e)
    a_e = np.outer(v, k_e * rho_e)
    J0_o = j0(a_o)
    J0_e = j0(a_e)
    J1_o = np.where(a_o > 1e-10, 2.0 * (v[:, None]**2) * j1(a_o) / np.where(a_o > 1e-10, a_o, 1.0), v[:, None]**2)

    EO_0 = [np.ascontiguousarray(O * J0_o[l, None, :]) for l in range(N_v)]
    EO_1 = [np.ascontiguousarray(O * J1_o[l, None, :]) for l in range(N_v)]
    EE_0 = [np.ascontiguousarray(E * J0_e[l, None, :]) for l in range(N_v)]

    def eval_min_eig(Lambda):
        delta_th = Lambda * de * th_fac
        z = delta_th / sin_x
        M0 = np.sqrt(np.pi) * z * erfcx(z)
        z_safe = np.where(z > 30.0, z, 30.0)
        one_m_M0 = np.where(
            z > 30.0,
            0.5 / (z_safe**2) - 0.75 / (z_safe**4) + 1.875 / (z_safe**6) - 6.5625 / (z_safe**8),
            1.0 - M0,
        )
        K1 = z * one_m_M0
        K2 = 0.5 * af_drive + (z**2) * one_m_M0

        B00 = B00_const.copy()
        B01 = np.zeros((M, M))
        B02 = B02_const.copy()
        B11 = B11_const.copy()
        B12 = np.zeros((M, M))
        B22 = B22_const.copy()
        for l in range(N_v):
            wl = w_v[l]
            o0 = EO_0[l]
            o1 = EO_1[l]
            e0 = EE_0[l]
            w_om = wl * one_m_M0
            w_K1 = wl * K1
            w_K2 = wl * K2
            B00 += (o0 * w_om[:, None]).T @ o0
            B01 -= (o0 * w_K1[:, None]).T @ e0
            B02 -= (o0 * w_om[:, None]).T @ o1
            B11 += (e0 * w_K2[:, None]).T @ e0
            B12 += (e0 * w_K1[:, None]).T @ o1
            B22 += (o1 * w_om[:, None]).T @ o1

        S02 = np.block([[B00, B02], [B02.T, B22]])
        C1 = np.vstack([B01, B12.T])
        H_eff = B11 - C1.T @ np.linalg.solve(S02, C1)
        H_eff = 0.5 * (H_eff + H_eff.T)
        return float(np.linalg.eigvalsh(H_eff)[0])

    lo, hi = 1e-6, 0.15
    while eval_min_eig(hi) < 0.0 and hi < 5.0:
        hi *= 2.0
    return float(brentq(eval_min_eig, lo, hi, xtol=1e-6, rtol=1e-5))


def kaw_damping_gk(kde, beta_i, tau):
    """Exact sub-ion collisionless gyrokinetic KAW Landau damping ratio -gamma_KAW/omega_KAW."""
    beta_e = beta_i / tau
    b_e = 0.5 * beta_e * (kde**2)
    G0 = ive(0, b_e)
    G1 = ive(1, b_e)
    G01 = G0 - G1

    def disp(vec):
        zeta = vec[0] + 1j * vec[1]
        Ae = 1.0 + zeta * (1j * np.sqrt(np.pi) * wofz(zeta))
        B00 = 1.0 / tau + (1.0 - G0) + G0 * Ae
        B01 = 1j * zeta * G0 * Ae
        B02 = G01 * (1.0 - Ae)
        B11 = 0.5 * (kde**2) - (zeta**2) * G0 * Ae
        B12 = -1j * zeta * G01 * Ae
        B22 = -2.0 / beta_e - 2.0 * G01 * (1.0 - Ae)
        det = (B11 * (B00 * B22 - B02**2)
               - B01 * (B01 * B22 - B12 * B02)
               + B12 * (B01 * B02 - B12 * B00))
        return [det.real, det.imag]

    z0 = kde * np.sqrt((1.0 + tau) / (2.0 + beta_i * (1.0 + 1.0 / tau)))
    sol = root(disp, [z0, -0.05 * z0], tol=1e-12)
    zeta = sol.x[0] + 1j * sol.x[1]
    return float(-zeta.imag / zeta.real)


# ============================================================================
# SHARED EXACT HAMILTONIAN 2D & 3D NONLINEAR SOLVERS (Blocks 5-7)
# Single-threaded batched scipy.fft inside each worker gives bit-identical transforms.
# ============================================================================

class FastKAW2D:
    def __init__(self, Nx, Ny, Lx, Ly, de, model="ERMHD", alpha_beta=0.0, beta_i=1.0, tau=1.0, nu_H=0.0, p_hyp=4):
        self.Nx, self.Ny = Nx, Ny
        self.Lx, self.Ly = Lx, Ly
        self.de = de
        self.x = np.linspace(0.0, Lx, Nx, endpoint=False)
        self.y = np.linspace(0.0, Ly, Ny, endpoint=False)
        kx = 2.0 * np.pi * np.fft.fftfreq(Nx, d=Lx / Nx)
        ky = 2.0 * np.pi * np.fft.rfftfreq(Ny, d=Ly / Ny)
        self.KX, self.KY = np.meshgrid(kx, ky, indexing="ij")
        self.K2 = self.KX**2 + self.KY**2
        self.Kperp = np.sqrt(self.K2)
        self.ikx = 1j * self.KX
        self.iky = 1j * self.KY
        kx_cut = (Nx // 3) * (2.0 * np.pi / Lx)
        ky_cut = (Ny // 3) * (2.0 * np.pi / Ly)
        self.dealias = (np.abs(self.KX) < kx_cut) & (self.KY < ky_cut)
        self.k_max = max(kx_cut, ky_cut)
        self.inv_Mpsi = 1.0 / (1.0 + (de**2) * self.K2)
        self.Do = make_Do(model, self.K2, de, alpha_beta=alpha_beta, beta_i=beta_i, tau=tau)
        self.Do_max = float(np.max(self.Do[self.dealias]))
        self.diss = nu_H * (self.K2**p_hyp)
        self.has_diss = bool(nu_H != 0.0)
        self._dt_cache = None
        self._E_cache = None
        self.w_rfft = np.full(self.K2.shape, 2.0)
        self.w_rfft[:, 0] = 1.0
        if Ny % 2 == 0:
            self.w_rfft[:, -1] = 1.0
        self.norm = 1.0 / ((Nx * Ny)**2)
        self.shape_r = (Nx, Ny)
        self.ax = (0, 1)
        self._buf_k = np.empty((10,) + self.K2.shape, dtype=np.complex128)
        self._buf_r = np.empty((2, Nx, Ny), dtype=np.float64)

    def rhs_nl(self, psi_e_hat, ne_hat):
        s = self.shape_r
        psi_hat = self.inv_Mpsi * psi_e_hat
        phi_hat = self.Do * ne_hat
        lap_psi_hat = -self.K2 * psi_hat
        bk = self._buf_k
        bk[0] = self.ikx * phi_hat
        bk[1] = self.iky * phi_hat
        bk[2] = self.ikx * psi_e_hat
        bk[3] = self.iky * psi_e_hat
        bk[4] = self.ikx * ne_hat
        bk[5] = self.iky * ne_hat
        bk[6] = self.ikx * psi_hat
        bk[7] = self.iky * psi_hat
        bk[8] = self.ikx * lap_psi_hat
        bk[9] = self.iky * lap_psi_hat
        r = sfft.irfft2(bk, s=s, axes=(1, 2), workers=1)
        br = self._buf_r
        br[0] = -(r[0] * r[3] - r[1] * r[2])
        br[1] = -((r[0] * r[5] - r[1] * r[4]) + (r[6] * r[9] - r[7] * r[8]))
        out = sfft.rfft2(br, axes=(1, 2), workers=1)
        return out[0] * self.dealias, out[1] * self.dealias

    def cfl_dt(self, psi_e_hat, ne_hat, cfl=0.9, dt_max=0.04):
        s, ax = self.shape_r, self.ax
        psi_hat = self.inv_Mpsi * psi_e_hat
        phi_hat = self.Do * ne_hat
        u_max = (np.max(np.abs(sfft.irfft2(-self.iky * phi_hat, s=s, axes=ax)))
                 + np.max(np.abs(sfft.irfft2(self.ikx * phi_hat, s=s, axes=ax))))
        B_max = (np.max(np.abs(sfft.irfft2(self.iky * psi_hat, s=s, axes=ax)))
                 + np.max(np.abs(sfft.irfft2(-self.ikx * psi_hat, s=s, axes=ax))))
        v_w = np.sqrt(self.Do_max / (1.0 + (self.de * self.k_max)**2)) * self.k_max * B_max
        return float(min(dt_max, cfl / (self.k_max * (u_max + 0.5 * v_w) + 1e-6)))

    def step_rk4(self, psi_e_hat, ne_hat, dt):
        if not self.has_diss:
            k1p, k1n = self.rhs_nl(psi_e_hat, ne_hat)
            k2p, k2n = self.rhs_nl(psi_e_hat + 0.5 * dt * k1p, ne_hat + 0.5 * dt * k1n)
            k3p, k3n = self.rhs_nl(psi_e_hat + 0.5 * dt * k2p, ne_hat + 0.5 * dt * k2n)
            k4p, k4n = self.rhs_nl(psi_e_hat + dt * k3p, ne_hat + dt * k3n)
            return ((psi_e_hat + (dt / 6.0) * (k1p + 2.0 * (k2p + k3p) + k4p)) * self.dealias,
                    (ne_hat + (dt / 6.0) * (k1n + 2.0 * (k2n + k3n) + k4n)) * self.dealias)
        if self._dt_cache != dt:
            E_half = np.exp(-0.5 * dt * self.diss)
            self._E_cache = (E_half, E_half * E_half)
            self._dt_cache = dt
        E_half, E_full = self._E_cache
        k1p, k1n = self.rhs_nl(psi_e_hat, ne_hat)
        k2p, k2n = self.rhs_nl(E_half * (psi_e_hat + 0.5 * dt * k1p), E_half * (ne_hat + 0.5 * dt * k1n))
        k3p, k3n = self.rhs_nl(E_half * psi_e_hat + 0.5 * dt * k2p, E_half * ne_hat + 0.5 * dt * k2n)
        k4p, k4n = self.rhs_nl(E_full * psi_e_hat + dt * E_half * k3p, E_full * ne_hat + dt * E_half * k3n)
        return ((E_full * psi_e_hat + (dt / 6.0) * (E_full * k1p + 2.0 * E_half * (k2p + k3p) + k4p)) * self.dealias,
                (E_full * ne_hat + (dt / 6.0) * (E_full * k1n + 2.0 * E_half * (k2n + k3n) + k4n)) * self.dealias)

    def invariants(self, psi_e_hat, ne_hat):
        psi_hat = self.inv_Mpsi * psi_e_hat
        E_mag = 0.5 * self.norm * np.sum(self.w_rfft * self.K2 * (np.abs(psi_hat)**2))
        E_kin = 0.5 * self.norm * np.sum(self.w_rfft * (self.de**2) * (self.K2**2) * (np.abs(psi_hat)**2))
        E_phi = 0.5 * self.norm * np.sum(self.w_rfft * self.Do * (np.abs(ne_hat)**2))
        H = self.norm * np.sum(self.w_rfft * np.real(np.conj(ne_hat) * psi_e_hat))
        return float(E_mag + E_kin + E_phi), float(H)

    def diagnostics(self, psi_e_hat, ne_hat, ell_filter):
        s, ax = self.shape_r, self.ax
        psi_hat = self.inv_Mpsi * psi_e_hat
        phi_hat = self.Do * ne_hat
        lap_psi_hat = -self.K2 * psi_hat
        N_psi, N_ne = self.rhs_nl(psi_e_hat, ne_hat)
        G = np.exp(-0.5 * self.K2 * (ell_filter**2))
        R_psi, R_ne = self.rhs_nl(G * psi_e_hat, G * ne_hat)
        pi_x = -(sfft.irfft2(G * phi_hat, s=s, axes=ax) * sfft.irfft2(G * N_ne - R_ne, s=s, axes=ax)
                 - sfft.irfft2(G * lap_psi_hat, s=s, axes=ax) * sfft.irfft2(G * N_psi - R_psi, s=s, axes=ax))
        Pi_net = float(np.mean(pi_x))
        Pi_pos = float(np.mean(np.maximum(pi_x, 0.0)))
        Pi_neg = float(np.mean(np.maximum(-pi_x, 0.0)))
        Pi_spec = float(-self.norm * np.sum(self.w_rfft * (G**2) * np.real(
            np.conj(phi_hat) * N_ne + self.K2 * np.conj(psi_hat) * N_psi)))
        J = sfft.irfft2(-lap_psi_hat, s=s, axes=ax)
        J2 = float(np.mean(J**2))
        kurt_J = float(np.mean(J**4) / (J2**2)) if J2 > 1e-30 else 0.0
        Bx = sfft.irfft2(self.iky * psi_hat, s=s, axes=ax)
        return dict(Pi_net=Pi_net, Pi_pos=Pi_pos, Pi_neg=Pi_neg, Pi_err=abs(Pi_net - Pi_spec),
                    kurt_J=kurt_J, E_Bx=0.5 * float(np.mean(Bx**2)))


class FastKAW3D:
    def __init__(self, Nx, Ny, Nz, Lx, Ly, Lz, de, model="ERMHD", alpha_beta=0.0, beta_i=1.0, tau=1.0,
                 nu_H=0.0, p_hyp=4, nu_z=0.0):
        self.Nx, self.Ny, self.Nz = Nx, Ny, Nz
        self.Lx, self.Ly, self.Lz = Lx, Ly, Lz
        self.de = de
        self.x = np.linspace(0.0, Lx, Nx, endpoint=False)
        self.y = np.linspace(0.0, Ly, Ny, endpoint=False)
        self.z = np.linspace(0.0, Lz, Nz, endpoint=False)
        kx = 2.0 * np.pi * np.fft.fftfreq(Nx, d=Lx / Nx)
        ky = 2.0 * np.pi * np.fft.fftfreq(Ny, d=Ly / Ny)
        kz = 2.0 * np.pi * np.fft.rfftfreq(Nz, d=Lz / Nz)
        self.KX, self.KY, self.KZ = np.meshgrid(kx, ky, kz, indexing="ij")
        self.K2 = self.KX**2 + self.KY**2
        self.Kperp = np.sqrt(self.K2)
        self.ikx = 1j * self.KX
        self.iky = 1j * self.KY
        kx_cut = (Nx // 3) * (2.0 * np.pi / Lx)
        ky_cut = (Ny // 3) * (2.0 * np.pi / Ly)
        kz_cut = (Nz // 3) * (2.0 * np.pi / Lz)
        self.dealias = (np.abs(self.KX) < kx_cut) & (np.abs(self.KY) < ky_cut) & (self.KZ < kz_cut)
        self.k_max = max(kx_cut, ky_cut)
        self.inv_Mpsi = 1.0 / (1.0 + (de**2) * self.K2)
        self.Do = make_Do(model, self.K2, de, alpha_beta=alpha_beta, beta_i=beta_i, tau=tau)
        self.Do_max = float(np.max(self.Do[self.dealias]))
        self.ra = self.Do
        self.rb = self.K2 * self.inv_Mpsi
        self.omega = np.abs(self.KZ) * np.sqrt(self.ra * self.rb)
        mpos = self.K2 > 0
        self.sq_ab = np.zeros_like(self.K2)
        self.sq_ba = np.zeros_like(self.K2)
        self.sq_ab[mpos] = np.sqrt(self.ra[mpos] / self.rb[mpos])
        self.sq_ba[mpos] = np.sqrt(self.rb[mpos] / self.ra[mpos])
        self.sgn_kz = np.sign(self.KZ)
        self.diss = nu_H * (self.K2**p_hyp) + nu_z * (self.KZ**4)
        self._dt_cache = None
        self._op_cache = None
        self.w_rfft = np.full(self.K2.shape, 2.0)
        self.w_rfft[:, :, 0] = 1.0
        if Nz % 2 == 0:
            self.w_rfft[:, :, -1] = 1.0
        self.norm = 1.0 / ((Nx * Ny * Nz)**2)
        self.ax = (0, 1, 2)
        self.shape_r = (Nx, Ny, Nz)
        self._buf_k = np.empty((10,) + self.K2.shape, dtype=np.complex128)
        self._buf_r = np.empty((2, Nx, Ny, Nz), dtype=np.float64)

    def _make_op(self, h):
        decay = np.exp(-h * self.diss)
        c = np.cos(self.omega * h) * decay
        s = np.sin(self.omega * h) * decay
        return c, -1j * self.sgn_kz * self.sq_ab * s, -1j * self.sgn_kz * self.sq_ba * s

    @staticmethod
    def _apply_op(op, p, n):
        c, u12, u21 = op
        return c * p + u12 * n, u21 * p + c * n

    def rhs_nl(self, psi_e_hat, ne_hat):
        s = self.shape_r
        psi_hat = self.inv_Mpsi * psi_e_hat
        phi_hat = self.Do * ne_hat
        lap_psi_hat = -self.K2 * psi_hat
        bk = self._buf_k
        bk[0] = self.ikx * phi_hat
        bk[1] = self.iky * phi_hat
        bk[2] = self.ikx * psi_e_hat
        bk[3] = self.iky * psi_e_hat
        bk[4] = self.ikx * ne_hat
        bk[5] = self.iky * ne_hat
        bk[6] = self.ikx * psi_hat
        bk[7] = self.iky * psi_hat
        bk[8] = self.ikx * lap_psi_hat
        bk[9] = self.iky * lap_psi_hat
        r = sfft.irfftn(bk, s=s, axes=(1, 2, 3), workers=1)
        br = self._buf_r
        br[0] = -(r[0] * r[3] - r[1] * r[2])
        br[1] = -((r[0] * r[5] - r[1] * r[4]) + (r[6] * r[9] - r[7] * r[8]))
        out = sfft.rfftn(br, axes=(1, 2, 3), workers=1)
        return out[0] * self.dealias, out[1] * self.dealias

    def cfl_dt(self, psi_e_hat, ne_hat, cfl=0.9, dt_max=0.04):
        s, ax = self.shape_r, self.ax
        psi_hat = self.inv_Mpsi * psi_e_hat
        phi_hat = self.Do * ne_hat
        u_max = (np.max(np.abs(sfft.irfftn(-self.iky * phi_hat, s=s, axes=ax)))
                 + np.max(np.abs(sfft.irfftn(self.ikx * phi_hat, s=s, axes=ax))))
        B_max = (np.max(np.abs(sfft.irfftn(self.iky * psi_hat, s=s, axes=ax)))
                 + np.max(np.abs(sfft.irfftn(-self.ikx * psi_hat, s=s, axes=ax))))
        v_w = np.sqrt(self.Do_max / (1.0 + (self.de * self.k_max)**2)) * self.k_max * B_max
        return float(min(dt_max, cfl / (self.k_max * (u_max + 0.5 * v_w) + 1e-6)))

    def step_rk4(self, psi_e_hat, ne_hat, dt):
        if self._dt_cache != dt:
            self._op_cache = (self._make_op(0.5 * dt), self._make_op(dt))
            self._dt_cache = dt
        half, full = self._op_cache
        k1p, k1n = self.rhs_nl(psi_e_hat, ne_hat)
        p2, n2 = self._apply_op(half, psi_e_hat + 0.5 * dt * k1p, ne_hat + 0.5 * dt * k1n)
        k2p, k2n = self.rhs_nl(p2, n2)
        ph, nh = self._apply_op(half, psi_e_hat, ne_hat)
        k3p, k3n = self.rhs_nl(ph + 0.5 * dt * k2p, nh + 0.5 * dt * k2n)
        pf, nf = self._apply_op(full, psi_e_hat, ne_hat)
        k3ph, k3nh = self._apply_op(half, k3p, k3n)
        k4p, k4n = self.rhs_nl(pf + dt * k3ph, nf + dt * k3nh)
        k1pf, k1nf = self._apply_op(full, k1p, k1n)
        k23ph, k23nh = self._apply_op(half, k2p + k3p, k2n + k3n)
        return ((pf + (dt / 6.0) * (k1pf + 2.0 * k23ph + k4p)) * self.dealias,
                (nf + (dt / 6.0) * (k1nf + 2.0 * k23nh + k4n)) * self.dealias)

    def invariants(self, psi_e_hat, ne_hat):
        psi_hat = self.inv_Mpsi * psi_e_hat
        E_mag = 0.5 * self.norm * np.sum(self.w_rfft * self.K2 * (np.abs(psi_hat)**2))
        E_kin = 0.5 * self.norm * np.sum(self.w_rfft * (self.de**2) * (self.K2**2) * (np.abs(psi_hat)**2))
        E_phi = 0.5 * self.norm * np.sum(self.w_rfft * self.Do * (np.abs(ne_hat)**2))
        H = self.norm * np.sum(self.w_rfft * np.real(np.conj(ne_hat) * psi_e_hat))
        return float(E_mag + E_kin + E_phi), float(H)

    def diagnostics(self, psi_e_hat, ne_hat, ell_filter):
        s, ax = self.shape_r, self.ax
        psi_hat = self.inv_Mpsi * psi_e_hat
        phi_hat = self.Do * ne_hat
        lap_psi_hat = -self.K2 * psi_hat
        N_psi, N_ne = self.rhs_nl(psi_e_hat, ne_hat)
        G = np.exp(-0.5 * self.K2 * (ell_filter**2))
        R_psi, R_ne = self.rhs_nl(G * psi_e_hat, G * ne_hat)
        pi_x = -(sfft.irfftn(G * phi_hat, s=s, axes=ax) * sfft.irfftn(G * N_ne - R_ne, s=s, axes=ax)
                 - sfft.irfftn(G * lap_psi_hat, s=s, axes=ax) * sfft.irfftn(G * N_psi - R_psi, s=s, axes=ax))
        Pi_net = float(np.mean(pi_x))
        Pi_pos = float(np.mean(np.maximum(pi_x, 0.0)))
        Pi_neg = float(np.mean(np.maximum(-pi_x, 0.0)))
        Pi_spec = float(-self.norm * np.sum(self.w_rfft * (G**2) * np.real(
            np.conj(phi_hat) * N_ne + self.K2 * np.conj(psi_hat) * N_psi)))
        J = sfft.irfftn(-lap_psi_hat, s=s, axes=ax)
        J2 = float(np.mean(J**2))
        kurt_J = float(np.mean(J**4) / (J2**2)) if J2 > 1e-30 else 0.0
        f_vol = float(np.mean(np.abs(J) > np.sqrt(J2))) if J2 > 1e-30 else 0.0
        Bx = sfft.irfftn(self.iky * psi_hat, s=s, axes=ax)
        return dict(Pi_net=Pi_net, Pi_pos=Pi_pos, Pi_neg=Pi_neg, Pi_err=abs(Pi_net - Pi_spec),
                    kurt_J=kurt_J, f_vol=f_vol, E_Bx=0.5 * float(np.mean(Bx**2)))


# ============================================================================
# TOP-LEVEL WORKER FUNCTIONS FOR PARALLEL EXECUTION (Blocks 5-7)
# ============================================================================

def _run_block5_linear(spec):
    model, kwargs = spec
    de_lin = 0.14
    g_ex = 0.5 * solve_sin_cf(0.5, de_lin, lambda ko2: make_Do(model, ko2, de_lin, **kwargs), M=6000, include_eq_de2=True)
    Nx_lin = 512 if model == "FullGF" else 384
    sim = FastKAW2D(Nx_lin, 8, 2.0 * np.pi, 4.0 * np.pi, de=de_lin, model=model, nu_H=0.0, **kwargs)
    psi0 = np.cos(sim.x[:, None]) + 1e-11 * np.cos(0.5 * sim.y[None, :])
    psie_h = (1.0 + (sim.de**2) * sim.K2) * (sfft.rfft2(psi0, axes=sim.ax) * sim.dealias)
    ne_h = np.zeros_like(psie_h)
    t1, t2 = (28.0, 42.0) if model == "FullGF" else (55.0, 75.0)
    dt = 0.005 if model == "FullGF" else 0.015
    t_cur = 0.0
    a1 = None
    while t_cur < t2 - 1e-12:
        h = min(dt, (t1 - t_cur) if (a1 is None and t_cur < t1) else (t2 - t_cur))
        psie_h, ne_h = sim.step_rk4(psie_h, ne_h, h)
        t_cur += h
        if a1 is None and abs(t_cur - t1) < 1e-9:
            a1 = float(np.sqrt(np.sum(np.abs(psie_h[:, 1])**2)))
    a2 = float(np.sqrt(np.sum(np.abs(psie_h[:, 1])**2)))
    g_pde = float(np.log(a2 / a1) / (t2 - t1))
    tag = f"{model}({list(kwargs.values())[0]})"
    return tag, g_pde, float(g_ex)


def _run_block6_2d(spec):
    label, model, kwargs = spec
    nu_H2 = 12.0 / (21.0**8)
    sim = FastKAW2D(64, 32, 2.0 * np.pi, 4.0 * np.pi, de=0.14, model=model, nu_H=nu_H2, p_hyp=4, **kwargs)
    pert = 3e-3 * np.cos(0.5 * sim.y[None, :]) + 9e-4 * np.cos(1.0 * sim.y[None, :] + 1.1)
    psie_h = (1.0 + (sim.de**2) * sim.K2) * (sfft.rfft2(np.cos(sim.x[:, None]) + pert, axes=sim.ax) * sim.dealias)
    ne_h = np.zeros_like(psie_h)
    E0, _ = sim.invariants(psie_h, ne_h)
    t_cur = 0.0
    t_next = 0.5
    t_dis = None
    pk_EBx = 0.0
    pk_Ppos = 0.0
    pk_Pneg = 0.0
    pk_kJ = 0.0
    steps = 0
    dt = sim.cfl_dt(psie_h, ne_h, cfl=0.9, dt_max=0.04)
    while t_cur < 80.0 - 1e-12:
        if steps % 15 == 0:
            dt = sim.cfl_dt(psie_h, ne_h, cfl=0.9, dt_max=0.04)
        h = min(dt, t_next - t_cur)
        psie_h, ne_h = sim.step_rk4(psie_h, ne_h, h)
        t_cur += h
        steps += 1
        if abs(t_cur - t_next) < 1e-9:
            d = sim.diagnostics(psie_h, ne_h, ell_filter=0.65)
            if t_dis is None and d["E_Bx"] > 0.03 * E0:
                t_dis = t_cur
            pk_EBx = max(pk_EBx, d["E_Bx"])
            pk_Ppos = max(pk_Ppos, d["Pi_pos"])
            pk_Pneg = max(pk_Pneg, d["Pi_neg"])
            pk_kJ = max(pk_kJ, d["kurt_J"])
            if t_dis is not None and t_cur >= t_dis + 6.0:
                break
            t_next += 0.5
    E_end, _ = sim.invariants(psie_h, ne_h)
    return label, t_dis, pk_EBx / E0, pk_Ppos, pk_Pneg, pk_kJ, E_end / E0


def _make_3d_ic(sim, ic_type, E_target=0.25, seed=2026):
    rng = np.random.default_rng(seed)
    X, Y, Z = np.meshgrid(sim.x, sim.y, sim.z, indexing="ij")
    if ic_type == "isotropic_KAW":
        psi_h = np.zeros_like(sim.K2, dtype=np.complex128)
        ne_h = np.zeros_like(sim.K2, dtype=np.complex128)
        mask = (sim.Kperp >= 0.9) & (sim.Kperp <= 2.2) & (sim.KZ >= 0.3) & (sim.KZ <= 0.8) & sim.dealias
        for i, j, k in np.argwhere(mask):
            amp = 1.0 / (sim.Kperp[i, j, k]**1.5)
            psi_h[i, j, k] = amp * np.exp(1j * rng.uniform(0.0, 2.0 * np.pi))
            ne_h[i, j, k] = amp * sim.Kperp[i, j, k] * np.exp(1j * rng.uniform(0.0, 2.0 * np.pi))
        psi_r = sfft.irfftn(psi_h, s=sim.shape_r, axes=sim.ax)
        ne_r = sfft.irfftn(ne_h, s=sim.shape_r, axes=sim.ax)
    else:
        psi_r = np.cos(X)
        ne_r = np.zeros_like(X)
        kz1 = 2.0 * np.pi / sim.Lz
        for ky_m in [0.5, 1.0]:
            for kz_m in [0.0, kz1]:
                amp = 7e-2 if kz_m == 0.0 else 4e-2
                psi_r += amp * np.cos(ky_m * Y + kz_m * Z + rng.uniform(0.0, 2.0 * np.pi)) * (1.0 + 0.2 * np.cos(2 * X))
                ne_r += amp * np.sin(ky_m * Y + kz_m * Z + rng.uniform(0.0, 2.0 * np.pi)) * np.sin(X)
    psie_h = (1.0 + (sim.de**2) * sim.K2) * (sfft.rfftn(psi_r, axes=sim.ax) * sim.dealias)
    ne_h = sfft.rfftn(ne_r, axes=sim.ax) * sim.dealias
    E_cur, _ = sim.invariants(psie_h, ne_h)
    sc = np.sqrt(E_target / E_cur)
    return psie_h * sc, ne_h * sc


def _run_block7_3d(spec):
    label, ic_type, model, kwargs = spec
    Nx, Ny, Nz = 32, 32, 8
    Lx, Ly, Lz = 2.0 * np.pi, 4.0 * np.pi, 6.0 * np.pi
    nu_H3 = 8.0 / (10.5**8)
    sim = FastKAW3D(Nx, Ny, Nz, Lx, Ly, Lz, de=0.20, model=model, nu_H=nu_H3, p_hyp=4, nu_z=1e-3, **kwargs)
    psie_h, ne_h = _make_3d_ic(sim, ic_type, E_target=0.25)
    E0, _ = sim.invariants(psie_h, ne_h)
    t_cur = 0.0
    t_next = 2.0
    rec = []
    steps = 0
    dt = sim.cfl_dt(psie_h, ne_h, cfl=0.9, dt_max=0.04)
    while t_cur < 20.0 - 1e-12:
        if steps % 15 == 0:
            dt = sim.cfl_dt(psie_h, ne_h, cfl=0.9, dt_max=0.04)
        h = min(dt, t_next - t_cur)
        psie_h, ne_h = sim.step_rk4(psie_h, ne_h, h)
        t_cur += h
        steps += 1
        if abs(t_cur - t_next) < 1e-9:
            d = sim.diagnostics(psie_h, ne_h, ell_filter=0.75)
            E_c, _ = sim.invariants(psie_h, ne_h)
            rec.append((t_cur, E_c / E0, d))
            t_next += 2.0
    pk_neg = max(rec, key=lambda r: r[2]["Pi_neg"])
    pk_pos = max(rec, key=lambda r: r[2]["Pi_pos"])
    act = [r[2] for r in rec if r[0] >= 4.0]
    m_pos = float(np.mean([a["Pi_pos"] for a in act]))
    m_neg = float(np.mean([a["Pi_neg"] for a in act]))
    m_kJ = float(np.max([a["kurt_J"] for a in act]))
    return (label, pk_pos[2]["Pi_pos"], pk_neg[2]["Pi_neg"], pk_neg[0],
            m_pos, m_neg, m_kJ, rec[-1][1])


# ============================================================================
# MAIN VERIFICATION EXECUTION
# ============================================================================

def main():
    print("=" * 78, flush=True)
    print("PC-005921 VERIFICATION SUITE (offline stdlib + numpy + scipy)", flush=True)
    print("=" * 78, flush=True)

    # ------------------------------------------------------------------------
    # BLOCK 1: Regime I exact low-beta kinetic inner-layer integral J_I(tau)
    # ------------------------------------------------------------------------
    print("\n[BLOCK 1] Theorem 1 — Regime I Low-beta Kinetic Inner Layer J_I(tau)", flush=True)
    j0_val = J_regime_I(0.0)
    j1_val = J_regime_I(1.0)
    j100_val = J_regime_I(100.0)
    jinf_val = J_regime_I(1e5)
    assert abs(j0_val - np.sqrt(0.5 * np.pi)) < 1e-11
    assert abs(jinf_val - 0.5 * np.pi) < 1e-4
    sin_boost_tau1 = ((0.5 * np.pi) / j1_val)**(2.0 / 3.0)
    har_boost_tau1 = (0.5 * np.pi) / j1_val
    sin_boost_tau0 = ((0.5 * np.pi) / j0_val)**(2.0 / 3.0)
    har_boost_tau0 = (0.5 * np.pi) / j0_val
    dl_enh_tau1 = np.sqrt(np.pi) / j1_val
    pref_sin_D7 = np.sqrt(6.0) / ((2.0 * np.pi)**(2.0 / 3.0))
    ermhd_sin_pref = pref_sin_D7 * ((0.5 * np.pi)**(-2.0 / 3.0))
    assert abs(ermhd_sin_pref - np.sqrt(6.0) / (np.pi**(4.0 / 3.0))) < 1e-15
    print(f"  J_I(tau=0)   = {j0_val:.10f}  (exact sqrt(pi/2) = {np.sqrt(0.5*np.pi):.10f}, err={abs(j0_val-np.sqrt(0.5*np.pi)):.2e})", flush=True)
    print(f"  J_I(tau=1)   = {j1_val:.10f}  -> sin boost = {sin_boost_tau1:.6f} (+{100*(sin_boost_tau1-1):.2f}%), Harris boost = {har_boost_tau1:.6f} (+{100*(har_boost_tau1-1):.2f}%)", flush=True)
    print(f"  J_I(tau=100) = {j100_val:.10f}  (approaches isothermal pi/2 = {0.5*np.pi:.10f})", flush=True)
    print(f"  J_I(tau=0)   -> Drake-Lee limit: sin boost = {sin_boost_tau0:.6f} (+{100*(sin_boost_tau0-1):.2f}%), Harris boost = {har_boost_tau0:.6f} (+{100*(har_boost_tau0-1):.2f}%)", flush=True)
    print(f"  Eq. (D7) sin prefactor sqrt(6)/(2*pi)^(2/3) = {pref_sin_D7:.6f} (at J=pi/2: {ermhd_sin_pref:.6f}); tau=1 Boltzmann-phi/DL ratio = {dl_enh_tau1:.5f}", flush=True)

    J_iso = 0.5 * np.pi
    for de_h in [0.003, 0.001, 0.0003]:
        eps_h = de_h / J_iso
        k0_h = eps_h**(1.0 / 3.0)
        res_h = minimize_scalar(lambda kk: -kk * solve_harris_ermhd_shoot(kk, de_h),
                                bounds=(0.5 * k0_h, 2.0 * k0_h), method="bounded", options={"xatol": 1e-5})
        k_oh, g_oh = res_h.x, -res_h.fun
        sub_c = (1.0 - g_oh / eps_h) / (eps_h**(2.0 / 3.0))
        print(f"  Eq. (D7) Harris shooting (J=pi/2, de={de_h:.4f}): k_max/(de/J)^(1/3)={k_oh/k0_h:.4f}, subleading coeff={sub_c:.4f} (asympt. 3/2 = 1.5000)", flush=True)
    assert abs(sub_c - 1.5) < 0.15

    # ------------------------------------------------------------------------
    # BLOCK 2: Regime II exact QHO + Fredholm IKAW/EMHD theorems, Attico+00
    #          / 1511.00035 Eq. (9) identity, finite-alpha_beta, & Granier+24
    # ------------------------------------------------------------------------
    print("\n[BLOCK 2] Theorem 2 — Regime II Finite-beta_i Low-beta_e (IKAW/EMHD) Tearing", flush=True)
    c0 = np.pi * gamma_fn(0.75) / gamma_fn(0.25)
    c0_num = compute_C_QHO(0.0, N=120, Ymax=20.0)
    assert abs(c0_num - c0) < 2e-6
    print(f"  QHO universal constant c0 = pi*Gamma(3/4)/Gamma(1/4) = {c0:.10f} (Cheb BVP: {c0_num:.10f}, err={abs(c0_num-c0):.2e})", flush=True)

    # Exact Euler-reflection identities with Bulanov+92 C1 and Attico+00 / arXiv:1511.00035 Eq. (9) C2
    C1_attico = gamma_fn(0.25) / (2.0 * np.pi * gamma_fn(0.75))
    C2_attico = (2.0 * (gamma_fn(0.75)**4))**(-1.0 / 3.0)
    L2_har = (2.0 * c0)**(-2.0 / 3.0)
    err_C1 = abs(C1_attico - 1.0 / (2.0 * c0))
    err_C2 = abs(L2_har - C2_attico)
    err_C1_C2 = abs(C1_attico**(2.0 / 3.0) - C2_attico)
    assert err_C1 < 1e-15 and err_C2 < 1e-15 and err_C1_C2 < 1e-15
    print(f"  Attico+00 / 1511.00035 Eq. (9) identities: C1=1/(2*c0)={C1_attico:.10f} (err={err_C1:.2e}), "
          f"Harris Lambda_max(ab=1) prefactor (2*c0)^(-2/3)={L2_har:.10f} === C2=(2*Gamma(3/4)^4)^(-1/3) (err={err_C2:.2e})", flush=True)

    L2_sin = (3.0 / (4.0 * np.pi * c0))**(2.0 / 5.0)
    k2_sin = np.sqrt(10.0 / 3.0) * L2_sin
    g2_sin = np.sqrt(10.0 / 3.0) * (L2_sin**2)
    k2_har = np.sqrt(3.0) * L2_har
    g2_har = np.sqrt(3.0) * (L2_har**2)
    assert abs(k2_har - np.sqrt(3.0) * C2_attico) < 1e-15 and abs(g2_har - np.sqrt(3.0) * (C2_attico**2)) < 1e-15
    print(f"  Theorem 2 Sinusoidal: k_max/(ab^-1/10 de^2/5) = {k2_sin:.6f}, g_max/(ab^-1/5 de^4/5) = {g2_sin:.6f} -> E_B ~ k^-43/15 (-2.8667)", flush=True)
    print(f"  Theorem 2 Harris    : k_max/(ab^-1/6  de^2/3) = {k2_har:.6f} (=sqrt(3)*C2), g_max/(ab^-1/3 de^4/3) = {g2_har:.6f} (=sqrt(3)*C2^2) -> E_B ~ k^-29/9  (-3.2222)", flush=True)

    res_10552 = minimize_scalar(lambda kk: -kk * solve_sin_cf(kk, 0.01, lambda ko2: np.ones_like(ko2), M=10000),
                                bounds=(0.15, 0.35), method="bounded", options={"xatol": 1e-4})
    k_10552, g_10552 = res_10552.x, -res_10552.fun
    g_rev1_samek = k_10552 * solve_sin_cf(k_10552, 0.01, lambda ko2: 1.0 / (1.0 + 0.5 * (0.01**2) * ko2), M=10000)
    res_rev1_opt = minimize_scalar(lambda kk: -kk * solve_sin_cf(kk, 0.01, lambda ko2: 1.0 / (1.0 + 0.5 * (0.01**2) * ko2), M=10000),
                                   bounds=(0.10, 0.30), method="bounded", options={"xatol": 1e-4})
    ratio_samek = g_rev1_samek / g_10552
    ratio_reopt = (-res_rev1_opt.fun) / g_10552
    assert 0.43 < ratio_samek < 0.46 and 0.58 < ratio_reopt < 0.61
    print(f"  Issue #10552 review test (de=0.01, ab=0.5 vs #10552): same-k (k={k_10552:.4f}) ratio={ratio_samek:.5f} "
          f"({g_rev1_samek:.6f}/{g_10552:.6f}); re-opt (k={res_rev1_opt.x:.4f}) ratio={ratio_reopt:.5f}", flush=True)

    print("  Sinusoidal Regime II convergence (alpha_beta=1.0, pure EMHD):", flush=True)
    for de, M_cf in [(0.01, 12000), (0.003, 25000), (0.001, 50000)]:
        k0 = k2_sin * (de**0.4)
        res = minimize_scalar(lambda kk: -kk * solve_sin_cf(kk, de, lambda ko2: 1.0 / (1.0 + (de**2) * ko2), M=M_cf),
                              bounds=(0.75 * k0, 1.25 * k0), method="bounded", options={"xatol": 2e-4})
        k_o, g_o = res.x, -res.fun
        print(f"    de={de:6.4f} (M={M_cf:5d}): k_max/de^(2/5)={k_o/de**0.4:.6f} ({100*(k_o/de**0.4/k2_sin-1):+.2f}%), "
              f"g_max/de^(4/5)={g_o/de**0.8:.6f} ({100*(g_o/de**0.8/g2_sin-1):+.2f}%)", flush=True)
    assert abs((g_o / (de**0.8)) / g2_sin - 1.0) < 0.06
    Lam_sin_LD_th = (2.0 / (np.pi * c0))**(2.0 / 5.0)
    Lam_sin_LD_num = solve_sin_cf(1e-3 * (0.001**0.4), 0.001, lambda ko2: 1.0 / (1.0 + (0.001**2) * ko2), M=50000)
    assert abs((Lam_sin_LD_num / (0.001**0.4)) / Lam_sin_LD_th - 1.0) < 0.05
    print(f"    Sinusoidal deep-LD (k->0, de=0.001, ab=1): Lam/de^(2/5)={Lam_sin_LD_num/0.001**0.4:.6f} "
          f"(asympt. (2/(pi*c0))^(2/5)={Lam_sin_LD_th:.6f}, err={100*(Lam_sin_LD_num/0.001**0.4/Lam_sin_LD_th-1):+.2f}%)", flush=True)

    print("  Sinusoidal finite-alpha_beta IKAW scaling check (de=0.001, M=50000):", flush=True)
    for ab in [0.25, 0.50]:
        k0 = k2_sin * (ab**(-0.1)) * (0.001**0.4)
        res = minimize_scalar(lambda kk: -kk * solve_sin_cf(kk, 0.001, lambda ko2, a=ab: 1.0 / (1.0 + a * (0.001**2) * ko2), M=50000),
                              bounds=(0.75 * k0, 1.25 * k0), method="bounded", options={"xatol": 2e-4})
        k_o, g_o = res.x, -res.fun
        kn = k_o / ((ab**(-0.1)) * (0.001**0.4))
        gn = g_o / ((ab**(-0.2)) * (0.001**0.8))
        assert abs(kn / k2_sin - 1.0) < 0.02 and abs(gn / g2_sin - 1.0) < 0.08
        print(f"    ab={ab:4.2f}: k_max/(ab^-1/10 de^2/5)={kn:.6f} ({100*(kn/k2_sin-1):+.2f}%), "
              f"g_max/(ab^-1/5 de^4/5)={gn:.6f} ({100*(gn/g2_sin-1):+.2f}%)", flush=True)

    print("  Harris Regime II convergence (alpha_beta=1.0, exact radiation BC):", flush=True)
    for de, bmap, N_c in [(0.01, 6.0, 95), (0.003, 7.0, 105), (0.001, 8.0, 115)]:
        k0 = k2_har * (de**(2.0 / 3.0))
        res = minimize_scalar(lambda kk: -kk * solve_harris_ikaw_cheb(kk, de, 1.0, N=N_c, beta_map=bmap),
                              bounds=(0.75 * k0, 1.25 * k0), method="bounded", options={"xatol": 3e-4})
        k_o, g_o = res.x, -res.fun
        print(f"    de={de:6.4f} (N={N_c:3d}):   k_max/de^(2/3)={k_o/de**(2/3):.6f} ({100*(k_o/de**(2/3)/k2_har-1):+.2f}%), "
              f"g_max/de^(4/3)={g_o/de**(4/3):.6f} ({100*(g_o/de**(4/3)/g2_har-1):+.2f}%)", flush=True)
    assert abs((g_o / (de**(4.0 / 3.0))) / g2_har - 1.0) < 0.03

    print("  Harris finite-alpha_beta IKAW scaling check (de=0.001, N=115):", flush=True)
    for ab in [0.25, 0.50]:
        k0 = k2_har * (ab**(-1.0 / 6.0)) * (0.001**(2.0 / 3.0))
        res = minimize_scalar(lambda kk: -kk * solve_harris_ikaw_cheb(kk, 0.001, ab, N=115, beta_map=8.0),
                              bounds=(0.75 * k0, 1.25 * k0), method="bounded", options={"xatol": 3e-4})
        k_o, g_o = res.x, -res.fun
        kn = k_o / ((ab**(-1.0 / 6.0)) * (0.001**(2.0 / 3.0)))
        gn = g_o / ((ab**(-1.0 / 3.0)) * (0.001**(4.0 / 3.0)))
        assert abs(kn / k2_har - 1.0) < 0.01 and abs(gn / g2_har - 1.0) < 0.03
        print(f"    ab={ab:4.2f}: k_max/(ab^-1/6  de^2/3)={kn:.6f} ({100*(kn/k2_har-1):+.2f}%), "
              f"g_max/(ab^-1/3 de^4/3)={gn:.6f} ({100*(gn/g2_har-1):+.2f}%)", flush=True)

    g_gr1 = solve_granier_porcelli(0.55, 0.22, 10.0, 2.0, N=96)
    g_gr2 = solve_granier_porcelli(0.55, 0.44, 20.0, 0.5, N=96)
    rat_gr = g_gr2 / g_gr1
    assert abs(rat_gr - 6.60 / 3.61) / (6.60 / 3.61) < 0.01
    print(f"  Granier+24 IKAW solver benchmark (Porcelli eq., k_y=0.55, tau=100; bi=2.0->0.5, ab=0.5->0.2, de=0.22->0.44):", flush=True)
    print(f"    g1={g_gr1:.4f} (pub 3.61), g2={g_gr2:.4f} (pub 6.60), ratio={rat_gr:.4f} vs pub {6.60/3.61:.4f}", flush=True)

    # ------------------------------------------------------------------------
    # BLOCK 3: Regime III — Sub-rho_e Gyrokinetic Recovery of Drake & Lee (1977)
    # ------------------------------------------------------------------------
    print("\n[BLOCK 3] Regime III — Sub-rho_e Gyrokinetic Recovery of Drake & Lee (1977) & FullGF", flush=True)

    max_dl_err = 0.0
    for bi_a, tau_a in [(0.01, 1.0), (1.0, 1.0), (10.0, 1.0), (64.0, 1.0), (4.0, 8.0), (4.0, 100.0)]:
        be_a = bi_a / tau_a
        vA_a, By0_B0_a, di_a = 1.0, 0.05, 1.0
        de_a = di_a / np.sqrt(1836.15267)
        vthe_a = vA_a * np.sqrt(be_a) * (di_a / de_a)
        rho_i_a = np.sqrt(bi_a) * di_a
        rho_eff_a = rho_i_a * np.sqrt((1.0 + 1.0 / tau_a) / (2.0 + bi_a * (1.0 + 1.0 / tau_a)))
        lam_a = 0.1 * rho_i_a
        ky_a, Dp_a = 0.3 / lam_a, 4.0 / lam_a
        J_III_a = np.sqrt(np.pi * (1.0 + tau_a) / (2.0 + bi_a * (1.0 + 1.0 / tau_a)))
        Lam_a = (0.5 * Dp_a * lam_a) * (de_a / lam_a) / J_III_a
        gamma_D13 = (ky_a * By0_B0_a * vA_a * rho_eff_a / lam_a) * Lam_a
        gamma_DL = ky_a * By0_B0_a * vthe_a * (de_a**2) * Dp_a / (2.0 * np.sqrt(np.pi) * lam_a)
        max_dl_err = max(max_dl_err, abs(gamma_D13 - gamma_DL) / gamma_DL)
    assert max_dl_err < 1e-14
    print(f"  Algebraic identity Eq. (D13) === Drake & Lee (1977) / 1712.09599 Eq. 38 across (bi,tau): max_rel_err={max_dl_err:.2e}", flush=True)

    tv, wv = np.polynomial.legendre.leggauss(64)
    v_q = 3.0 * (tv + 1.0)
    wt_v = 3.0 * wv * 2.0 * v_q * np.exp(-(v_q**2))
    max_bess_err = 0.0
    for b_t in [1.7, 10.0, 50.0]:
        a_t = np.sqrt(2.0 * b_t) * v_q
        J0_t = j0(a_t)
        J1_t = 2.0 * (v_q**2) * j1(a_t) / a_t
        max_bess_err = max(max_bess_err,
                           abs(np.sum(wt_v * J0_t**2) - ive(0, b_t)),
                           abs(np.sum(wt_v * J0_t * J1_t) - (ive(0, b_t) - ive(1, b_t))),
                           abs(np.sum(wt_v * J1_t**2) - 2.0 * (ive(0, b_t) - ive(1, b_t))))
    assert max_bess_err < 1e-14
    print(f"  Exact v-quadrature Bessel moment error (b_e up to 50): {max_bess_err:.2e}", flush=True)

    d0_chk = float(fullgf_Do(np.array([1e-12]), 0.01, 1.0, 1.0)[0])
    dinf_chk = float(fullgf_Do(np.array([1e12]), 0.01, 10.0, 1.0)[0])
    dikaw_chk = float(fullgf_Do(np.array([1.0 / (0.01**2)]), 0.01, 2.0, 1e5)[0])
    assert abs(d0_chk - 1.0) < 1e-12 and abs(dinf_chk - 5.5) < 1e-4 and abs(dikaw_chk - 2.0 / 3.0) < 1e-4
    print(f"  FullGF identities: D(0)={d0_chk:.6f}, D(inf;be=10,tau=1)={dinf_chk:.5f} (c_inf=5.5), IKAW limit={dikaw_chk:.6f} (2/3)", flush=True)

    k_t, be_t, tau_t = 0.50, 64.0, 1.0
    bi_t = be_t * tau_t
    s_t = np.sqrt(1.0 - k_t**2)
    dp_half = s_t * np.tan(s_t * 0.5 * np.pi)
    J_th_sqb = np.sqrt(np.pi * be_t * (1.0 + tau_t) / (2.0 + bi_t * (1.0 + 1.0 / tau_t)))
    th_fac_t = np.sqrt((1.0 + tau_t) / (2.0 + bi_t * (1.0 + 1.0 / tau_t)))
    print(f"  Sub-rho_e exact GK convergence to Drake-Lee Eq. (D13) (k={k_t}, beta_e={be_t}, tau={tau_t}, J_III*sqrt(be)={J_th_sqb:.5f}):", flush=True)
    j_last = None
    for rho_e_t in [0.02, 0.01, 0.005, 0.0025]:
        de_t = rho_e_t / np.sqrt(be_t)
        L_gk = solve_exact_gk(k_t, de_t, bi_t, tau_t, M=128, N_v=28)
        dth_over_re = L_gk * de_t * th_fac_t / rho_e_t
        psi_rat = 1.0 / (0.5 * np.pi * (L_gk**2) + 1.0 / dp_half)
        J_sqb = psi_rat * rho_e_t / L_gk
        j_last = J_sqb
        print(f"    rho_e={rho_e_t:.4f} (de={de_t:.6f}): dth/rho_e={dth_over_re:.2e}, L/rho_e={L_gk/rho_e_t:.5f}, "
              f"J_eff*sqrt(be)={J_sqb:.5f} (DL/D13: {J_th_sqb:.5f}, err={100*(J_sqb/J_th_sqb-1):+.2f}%)", flush=True)
    assert abs(j_last / J_th_sqb - 1.0) < 0.025

    print("  4-Model Comparison Table (#10552 vs IKAW(II) vs FullGF vs EXACT-GK):", flush=True)
    print(f"    {'Case':<22} {'bi':>5} {'tau':>5} {'be':>6} | {'#10552':>8} {'IKAW(II)':>8} {'FullGF':>8} {'EXACT-GK':>8} | {'GK/#10552':>9}", flush=True)
    bench_cases = [
        ("Corona/PSP (de=.03)",  0.03, 0.35, 0.01,   1.0),
        ("SW 1 AU (de=.03)",     0.03, 0.35, 1.00,   1.0),
        ("High-b ICM (de=.03)",  0.03, 0.35, 10.0,   1.0),
        ("MSheath (de=.03)",     0.03, 0.35, 4.00,   8.0),
        ("Hot-ion (de=.03)",     0.03, 0.35, 4.00, 100.0),
        ("Rev#1 SW (de=.01)",    0.01, 0.24, 1.00,   1.0),
        ("Rev#1 Highb (de=.01)", 0.01, 0.24, 10.0,   1.0),
    ]
    for name, de_c, k_c, bi_c, tau_c in bench_cases:
        be_c = bi_c / tau_c
        # No-FLR fluid dB_par-inertia coefficient: total-beta (bi+be)/(2+bi+be)
        # (matching #10552's review test alpha_beta_tot=0.5 at bi=be=1), reducing
        # to hot-ion Regime II alpha_beta = bi/(2+bi) for tau >> 1.
        ab_c = bi_c / (2.0 + bi_c) if tau_c > 10.0 else (bi_c + be_c) / (2.0 + bi_c + be_c)
        g1 = k_c * solve_sin_cf(k_c, de_c, lambda ko2: np.ones_like(ko2), M=6000)
        g2 = k_c * solve_sin_cf(k_c, de_c, lambda ko2, a=ab_c, d=de_c: 1.0 / (1.0 + a * (d**2) * ko2), M=6000)
        g3 = k_c * solve_sin_cf(k_c, de_c, lambda ko2, bi=bi_c, t=tau_c, d=de_c: fullgf_Do(ko2, d, bi, t), M=8000)
        g4 = k_c * solve_exact_gk(k_c, de_c, bi_c, tau_c, M=128 if de_c >= 0.02 else 160, N_v=28)
        assert 0.3 * g1 < g4 < 2.0 * g1
        print(f"    {name:<22} {bi_c:5.2f} {tau_c:5.1f} {be_c:6.3f} | {g1:8.5f} {g2:8.5f} {g3:8.5f} {g4:8.5f} | {g4/g1:9.4f}", flush=True)

    # ------------------------------------------------------------------------
    # BLOCK 4: Exact GK KAW Landau damping & Unified Hydrogen Phase Map
    # ------------------------------------------------------------------------
    print("\n[BLOCK 4] Exact GK KAW Landau Damping & Astrophysical Hydrogen Phase Map (m_i/m_e=1836.15)", flush=True)
    mi_me = 1836.15267
    print(f"  {'Environment':<20} {'bi':>5} {'tau':>5} {'be':>6} | {'ri/de':>5} {'ri/re':>5} {'de_mid':>6} | {'Regime':<10} | {'A_crit_GK':>9} {'-gKAW/wKAW':>10}", flush=True)
    envs = [
        ("Fast SW (0.2 AU)",    0.10,   1.0, "I (KREHM)"),
        ("Solar Wind (1 AU)",   1.00,   1.0, "II-III tr."),
        ("High-b SW (1 AU)",    5.00,   1.0, "III (DL)"),
        ("ICM / Galaxy Cl.",   20.00,   1.0, "III (DL)"),
        ("Earth MSheath",       4.00,   8.0, "II-III tr."),
        ("Hot-ion MSheath",     5.00,  20.0, "II-III tr."),
        ("Hot-ion Cor./RIAF",   2.00, 100.0, "II (IKAW)"),
    ]
    for name, bi_e, tau_e, reg in envs:
        be_e = bi_e / tau_e
        ri_de = np.sqrt(bi_e * mi_me)
        ri_re = np.sqrt(tau_e * mi_me)
        ri_le = min(ri_de, ri_re)
        de_mid = np.sqrt(ri_le) / ri_de
        res_gk = minimize_scalar(lambda kk: -kk * solve_exact_gk(kk, de_mid, bi_e, tau_e, M=84, N_v=24),
                                 bounds=(0.35, 0.62), method="bounded", options={"xatol": 1.5e-2})
        Ac_gk = 1.0 / (-res_gk.fun)
        damp = kaw_damping_gk(de_mid, bi_e, tau_e)
        print(f"  {name:<20} {bi_e:5.2f} {tau_e:5.1f} {be_e:6.3f} | {ri_de:5.1f} {ri_re:5.1f} {de_mid:6.3f} | {reg:<10} | {Ac_gk:9.2f} {damp:10.4f}", flush=True)

    # ------------------------------------------------------------------------
    # BLOCK 5-7: Shared process pool (max_workers <= 5, 1 thread/worker)
    # ------------------------------------------------------------------------
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as pool:
        # BLOCK 5: 2D Exact Hamiltonian Conservation & Sub-0.4% Linear Benchmark
        print("\n[BLOCK 5] 2D Exact Hamiltonian PDE Validation (Conservation + Linear Tearing Benchmark)", flush=True)
        for model, kwargs in [("ERMHD", dict(alpha_beta=0.0)), ("IKAW", dict(alpha_beta=1.0)), ("FullGF", dict(beta_i=10.0, tau=1.0))]:
            sim = FastKAW2D(64, 64, 2.0 * np.pi, 2.0 * np.pi, de=0.08, model=model, nu_H=0.0, **kwargs)
            psi0 = np.cos(sim.x[:, None]) + 0.15 * np.sin(sim.x[:, None]) * np.cos(sim.y[None, :]) + 0.08 * np.cos(2 * sim.x[:, None] + sim.y[None, :])
            ne0 = 0.2 * np.sin(sim.x[:, None] - sim.y[None, :]) + 0.1 * np.cos(sim.x[:, None] + 2 * sim.y[None, :])
            psie_h = (1.0 + (sim.de**2) * sim.K2) * (sfft.rfft2(psi0, axes=sim.ax) * sim.dealias)
            ne_h = sfft.rfft2(ne0, axes=sim.ax) * sim.dealias
            E0, H0 = sim.invariants(psie_h, ne_h)
            for _ in range(80):
                psie_h, ne_h = sim.step_rk4(psie_h, ne_h, dt=0.002)
            E1, H1 = sim.invariants(psie_h, ne_h)
            d_c = sim.diagnostics(psie_h, ne_h, ell_filter=0.5)
            dE = abs(E1 - E0) / E0
            dH = abs(H1 - H0) / max(abs(H0), 1e-12)
            assert dE < 1e-11 and dH < 1e-11 and d_c["Pi_err"] < 1e-14
            print(f"  2D Ideal {model:<6}: |dE/E0|={dE:.2e}, |dH/H0|={dH:.2e}, |<pi_ell>-Pi_spec|={d_c['Pi_err']:.2e}", flush=True)

        b5_specs = [
            ("ERMHD", dict(alpha_beta=0.0)),
            ("IKAW", dict(alpha_beta=0.5)),
            ("IKAW", dict(alpha_beta=1.0)),
            ("FullGF", dict(beta_i=10.0, tau=1.0)),
        ]
        for tag, g_pde, g_ex in pool.map(_run_block5_linear, b5_specs):
            assert abs(g_pde / g_ex - 1.0) < 0.005
            print(f"  2D Linear {tag:<13}: g_PDE={g_pde:.6f}, g_exact={g_ex:.6f}, err={100*(g_pde/g_ex-1):+.3f}%", flush=True)

        # BLOCK 6: 2D Linear-to-Nonlinear Sheet Disruption across Regimes I-III
        print("\n[BLOCK 6] 2D Nonlinear Sheet Disruption Onset (64x32, de=0.14, seed=3e-3, w_0 < d_e)", flush=True)
        b6_specs = [
            ("Reg III FullGF(be=10,t=1)", "FullGF", dict(beta_i=10.0, tau=1.0)),
            ("Reg III FullGF(be=1, t=1)", "FullGF", dict(beta_i=1.0, tau=1.0)),
            ("Reg I   ERMHD(ab=0.0)    ", "ERMHD", dict(alpha_beta=0.0)),
            ("Reg II  IKAW(ab=0.5)     ", "IKAW", dict(alpha_beta=0.5)),
            ("Reg II  EMHD(ab=1.0)     ", "IKAW", dict(alpha_beta=1.0)),
        ]
        t_dis_map = {}
        for label, t_dis, ebx_r, pk_Ppos, pk_Pneg, pk_kJ, e_rat in pool.map(_run_block6_2d, b6_specs):
            t_dis_map[label.strip()] = t_dis
            print(f"  {label}: t_dis={t_dis:5.1f}, EBx_pk/E0={ebx_r:.4f}, pk_Pi+={pk_Ppos:.3e}, "
                  f"pk_Pi-={pk_Pneg:.3e}, pk_kJ={pk_kJ:.2f}, E/E0={e_rat:.3f}", flush=True)
        assert t_dis_map["Reg III FullGF(be=10,t=1)"] < t_dis_map["Reg I   ERMHD(ab=0.0)"] < t_dis_map["Reg II  IKAW(ab=0.5)"] < t_dis_map["Reg II  EMHD(ab=1.0)"]

        # BLOCK 7: 3D Ideal Conservation & Matched-Energy 3D KAW vs 3D Sheets
        print("\n[BLOCK 7] 3D Ideal Conservation & Matched-Energy 3D KAW vs 3D Sheets (32x32x8, de=0.20)", flush=True)
        for model, kwargs in [("ERMHD", dict(alpha_beta=0.0)), ("IKAW", dict(alpha_beta=1.0)), ("FullGF", dict(beta_i=10.0, tau=1.0))]:
            sim = FastKAW3D(24, 24, 12, 2.0 * np.pi, 2.0 * np.pi, 2.0 * np.pi, de=0.15, model=model, nu_H=0.0, **kwargs)
            X, Y, Z = np.meshgrid(sim.x, sim.y, sim.z, indexing="ij")
            psi0 = np.cos(X) + 0.15 * np.sin(X + Z) * np.cos(Y) + 0.1 * np.cos(2 * X - Y + Z)
            ne0 = 0.2 * np.sin(X - Y + Z) + 0.12 * np.cos(X + 2 * Y - Z)
            psie_h = (1.0 + (sim.de**2) * sim.K2) * (sfft.rfftn(psi0, axes=sim.ax) * sim.dealias)
            ne_h = sfft.rfftn(ne0, axes=sim.ax) * sim.dealias
            E0, H0 = sim.invariants(psie_h, ne_h)
            for _ in range(30):
                psie_h, ne_h = sim.step_rk4(psie_h, ne_h, dt=0.005)
            E1, H1 = sim.invariants(psie_h, ne_h)
            d3 = sim.diagnostics(psie_h, ne_h, ell_filter=0.6)
            dE = abs(E1 - E0) / E0
            dH = abs(H1 - H0) / max(abs(H0), 1e-12)
            assert dE < 1e-9 and dH < 1e-9 and d3["Pi_err"] < 1e-15
            print(f"  3D Ideal {model:<6}: |dE/E0|={dE:.2e}, |dH/H0|={dH:.2e}, |<pi_ell>-Pi_spec|={d3['Pi_err']:.2e}", flush=True)

        b7_specs = [
            ("3D Iso-KAW ERMHD(ab=0)  ", "isotropic_KAW", "ERMHD", dict(alpha_beta=0.0)),
            ("3D Sheet   ERMHD(ab=0)  ", "aligned_sheet", "ERMHD", dict(alpha_beta=0.0)),
            ("3D Sheet   IKAW(ab=0.5) ", "aligned_sheet", "IKAW", dict(alpha_beta=0.5)),
            ("3D Sheet   EMHD(ab=1.0) ", "aligned_sheet", "IKAW", dict(alpha_beta=1.0)),
            ("3D Sheet   FullGF(be=10)", "aligned_sheet", "FullGF", dict(beta_i=10.0, tau=1.0)),
        ]
        res_3d = {}
        for label, pk_pos, pk_neg, t_pk_neg, m_pos, m_neg, m_kJ, e_end in pool.map(_run_block7_3d, b7_specs):
            res_3d[label.strip()] = (pk_neg, m_neg, m_pos)
            print(f"  {label}: pk_Pi+={pk_pos:.3e}, pk_Pi-={pk_neg:.3e}(@t={t_pk_neg:4.1f}), "
                  f"<Pi+>={m_pos:.3e}, <Pi->={m_neg:.3e}, <Pi->/<Pi+>={m_neg/m_pos:.3f}, max_kJ={m_kJ:.2f}, E/E0={e_end:.3f}", flush=True)

    pk_iso, avg_iso, _ = res_3d["3D Iso-KAW ERMHD(ab=0)"]
    pk_erm, avg_erm, _ = res_3d["3D Sheet   ERMHD(ab=0)"]
    pk_ika, avg_ika, _ = res_3d["3D Sheet   IKAW(ab=0.5)"]
    pk_emh, avg_emh, _ = res_3d["3D Sheet   EMHD(ab=1.0)"]
    pk_fgf, avg_fgf, _ = res_3d["3D Sheet   FullGF(be=10)"]
    print("  3D Raw Inverse-Transfer Ratios (isolating model vs. initial condition):", flush=True)
    print(f"    Same IC (Sheet)  FullGF(be=10) / ERMHD(ab=0) : peak = {pk_fgf/pk_erm:.2f}x ({pk_fgf:.3e}/{pk_erm:.3e}), avg = {avg_fgf/avg_erm:.2f}x ({avg_fgf:.3e}/{avg_erm:.3e})", flush=True)
    print(f"    Same IC (Sheet)  EMHD(ab=1.0)  / ERMHD(ab=0) : peak = {pk_emh/pk_erm:.2f}x ({pk_emh:.3e}/{pk_erm:.3e}), avg = {avg_emh/avg_erm:.2f}x ({avg_emh:.3e}/{avg_erm:.3e})", flush=True)
    print(f"    Same IC (Sheet)  FullGF(be=10) / EMHD(ab=1.0): peak = {pk_fgf/pk_emh:.2f}x ({pk_fgf:.3e}/{pk_emh:.3e}), avg = {avg_fgf/avg_emh:.2f}x ({avg_fgf:.3e}/{avg_emh:.3e})", flush=True)
    print(f"    Same Model(ERMHD) Sheet        / Iso-KAW     : peak = {pk_erm/pk_iso:.2f}x ({pk_erm:.3e}/{pk_iso:.3e}), avg = {avg_erm/avg_iso:.2f}x ({avg_erm:.3e}/{avg_iso:.3e})", flush=True)
    print(f"    Diff IC & Model  FullGF Sheet  / Iso-KAW ERMHD: peak = {pk_fgf/pk_iso:.2f}x ({pk_fgf:.3e}/{pk_iso:.3e}), avg = {avg_fgf/avg_iso:.2f}x ({avg_fgf:.3e}/{avg_iso:.3e})", flush=True)

    assert pk_fgf > pk_erm > pk_ika > pk_emh
    assert avg_fgf > avg_erm > avg_ika > avg_emh
    assert pk_erm > pk_iso and avg_erm > avg_iso
    assert 1.75 < pk_fgf / pk_erm < 1.88 and 1.48 < avg_fgf / avg_erm < 1.58

    print("\n" + "=" * 78, flush=True)
    print(f"ALL 7 VERIFICATION BLOCKS PASSED (elapsed: {time.time() - T_START:.1f} s)", flush=True)
    print("=" * 78, flush=True)


if __name__ == "__main__":
    main()
