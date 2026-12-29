#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-7085 (PC-007085):
"Warping, tearing and emission of tilted accretion disks in active galactic nuclei"

Dependencies: Python 3 stdlib + numpy + scipy only. Zero network calls.
Reproduces all analytical identities, literature benchmarks, nonlinear magnetized
warp-tearing phase diagrams (Avenue A, H/R in [0.001, 0.05]), and strictly
fixed-Mdot 3D radiative transfer / variability / BLR+torus reprocessing tables
(Avenue B) reported in submission/PC-007085/SOLUTION.md.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy.linalg import eig, solve
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import spsolve
from scipy.integrate import solve_ivp, solve_bvp
from scipy.optimize import root
from scipy.interpolate import CubicSpline
from scipy.special import kv, gamma

# Exact CGS physical constants (CODATA / IAU)
G_CGS = 6.67430e-8
C_CGS = 2.99792458e10
MSUN_CGS = 1.98841e33
H_PLANCK = 6.62607015e-27
K_BOLTZ = 1.380649e-16
SIGMA_SB = 5.670374419e-5
KAPPA_T = 0.40  # Thomson opacity (pure H; cm^2/g)
EV_ERG = 1.602176634e-12


# ============================================================================
# SECTION 1: KERR GEODESICS & PAGE-THORNE (1974) RELATIVISTIC FLUX
# ============================================================================
def r_isco_kerr(a):
    """Exact Bardeen-Press-Teukolsky (1972) prograde ISCO radius in r_g = GM/c^2."""
    z1 = 1.0 + (1.0 - a**2)**(1.0/3.0) * ((1.0 + a)**(1.0/3.0) + (1.0 - a)**(1.0/3.0))
    z2 = np.sqrt(3.0*a**2 + z1**2)
    return float(3.0 + z2 - np.sign(a + 1e-30) * np.sqrt((3.0 - z1)*(3.0 + z1 + 2.0*z2)))


def kerr_geodesic_funcs(r, a):
    """Circular equatorial Kerr geodesic quantities (G=M=c=1)."""
    r = np.asarray(r, dtype=float)
    x = np.sqrt(r)
    Om = 1.0 / (x**3 + a)
    C = np.maximum(1.0 - 3.0/r + 2.0*a/(x**3), 1e-14)
    E_dag = (1.0 - 2.0/r + a/(x**3)) / np.sqrt(C)
    L_dag = (x**4 - 2.0*a*x + a**2) / (x**3 * np.sqrt(C))
    arg_z = np.maximum(1.0 - 4.0*a/(x**3) + 3.0*a**2/(r**2), 1e-14)
    om_LT = Om * (1.0 - np.sqrt(arg_z))
    # Epicyclic-frequency-equivalent shear rate: kappa^2/Omega^2 = 2*(2 - q_eff)
    q_eff = 1.5 + 3.0/r - 4.0*a/(x**3) + 1.5*a**2/(r**2)
    return Om, E_dag, L_dag, q_eff, om_LT


def novikov_thorne_flux_dimless(r_arr, a):
    """
    Exact Page & Thorne (1974) closed-form local & redshifted flux (dimless):
      4*pi * int_{r_isco}^{inf} r * F_inf_dimless(r) dr = eta_NT(a) = 1 - E_dag(r_isco).
    """
    r_in = r_isco_kerr(a)
    r_arr = np.asarray(r_arr, dtype=float)
    x = np.sqrt(r_arr)
    x0 = np.sqrt(r_in)
    th = np.arccos(np.clip(a, -1.0, 1.0))
    x1 = 2.0 * np.cos((th - np.pi) / 3.0)
    x2 = 2.0 * np.cos((th + np.pi) / 3.0)
    x3 = -2.0 * np.cos(th / 3.0)

    def term(xi, xj, xk):
        return (3.0*(xi - a)**2 / (xi*(xi - xj)*(xi - xk))) * np.log((x - xi)/(x0 - xi))

    bracket = (x - x0 - 1.5*a*np.log(x/x0)
               - term(x1, x2, x3) - term(x2, x3, x1) - term(x3, x1, x2))
    f_PT = (3.0 / (2.0 * x**2 * (x**3 - 3.0*x + 2.0*a))) * bracket
    _, E_dag, _, _, _ = kerr_geodesic_funcs(r_arr, a)
    F_local = f_PT / (4.0 * np.pi * r_arr)
    F_inf = E_dag * F_local
    eta_nt = float(1.0 - kerr_geodesic_funcs(r_in, a)[1])
    return F_local, F_inf, eta_nt


# ============================================================================
# SECTION 2: LOCAL WARPED-DISK SOLVERS (HYDRO OL13, LINEAR MHD, NONLINEAR MHD)
# ============================================================================
def solve_OL13_shoot(psi, alpha_h, alpha_xz=None, alpha_yz=None, alpha_zz=None,
                     alpha_b=0.0, q=1.5, init=None, rtol=1e-8, atol=1e-10):
    """Adaptive RK45 shooting solver for Ogilvie & Latter (2013) + anisotropic viscosity."""
    if alpha_xz is None: alpha_xz = alpha_h
    if alpha_yz is None: alpha_yz = alpha_h
    if alpha_zz is None: alpha_zz = alpha_h
    ab_h = alpha_b - (2.0/3.0)*alpha_h
    ab_z = alpha_b - (2.0/3.0)*alpha_zz

    def rhs(tau, y):
        U, V, W, lnH = y
        H = np.exp(np.clip(lnH, -10.0, 10.0))
        invH = 1.0 / H
        u = U * invH; v = V * invH; w = W * invH
        ct = np.cos(tau); st = np.sin(tau)
        pct = psi * ct; pst = psi * st
        div_u = w + pct * u
        Txx = 2.0*alpha_h*pct*u + ab_h*div_u
        Tzz = 2.0*alpha_zz*w + ab_z*div_u
        Txy = alpha_h*(-q + pct*v)
        Txz = alpha_xz*(pst + pct*w + u)
        Tyz = alpha_yz*v
        dU = 2.0*V + pct*invH - invH*(pct*Txx + Txz)
        dV = -(2.0 - q)*U - invH*(pct*Txy + Tyz)
        dW = -pst*U + (invH - H) - invH*(pct*Txz + Tzz)
        dlnH = div_u
        return [dU, dV, dW, dlnH]

    def shoot_res(y0):
        sol = solve_ivp(rhs, (0.0, np.pi), y0, method='RK45', rtol=rtol, atol=atol, max_step=0.25)
        if not sol.success:
            return np.full(4, 1e6)
        yf = sol.y[:, -1]
        return np.array([yf[0] + y0[0], yf[1] + y0[1], yf[2] - y0[2], yf[3] - y0[3]])

    if init is None:
        A = np.array([[alpha_xz - 1j, -2.0], [2.0 - q, alpha_yz - 1j]], dtype=complex)
        b = np.array([1.0 - 1j*alpha_xz, alpha_h*q], dtype=complex)
        UV = solve(A, b)
        y0 = np.array([np.real(UV[0])*psi, np.real(UV[1])*psi, 0.0, 0.0])
    else:
        y0 = init.copy()

    res = root(shoot_res, y0, method='hybr', tol=1e-9)
    ok = res.success and (np.max(np.abs(res.fun)) < 1e-6)
    if not ok:
        return dict(Q1=np.nan, Q2=np.nan, Q3=np.nan, y0=y0, ok=False, Hmin=np.nan)

    t_eval = np.linspace(0.0, np.pi, 192, endpoint=False)
    sol = solve_ivp(rhs, (0.0, np.pi), res.x, method='RK45', t_eval=t_eval, rtol=1e-9, atol=1e-11)
    U, V, W, lnH = sol.y
    H = np.exp(lnH); u = U / H; v = V / H; w = W / H
    ct = np.cos(t_eval); st = np.sin(t_eval)
    Txy = alpha_h*(-q + psi*ct*v)
    Txz = alpha_xz*(psi*st + psi*ct*w + u)
    Q1 = float(np.mean(-U*V + Txy))
    Q4 = np.mean(np.exp(1j*t_eval) * (U*(H + 1j*W) - 1j*Txz)) / psi
    return dict(Q1=Q1, Q2=float(np.real(Q4)), Q3=float(np.imag(Q4)),
                y0=res.x, ok=True, Hmin=float(np.min(H)))


def build_sturm_liouville_basis(Nm=4, zh=7.5, N=90):
    """Exact Paris & Ogilvie (2018) Sturm-Liouville basis u_i'' + mu_i rho0 u_i = 0."""
    k = np.arange(N + 1)
    t = np.cos(np.pi * k / N)[::-1]
    c = np.ones(N + 1); c[0] = 2.0; c[-1] = 2.0
    c = c * ((-1.0) ** k)
    X = np.tile(t, (N + 1, 1)).T
    D = (np.outer(c, 1.0 / c)) / (X - X.T + np.eye(N + 1))
    D = D - np.diag(np.sum(D, axis=1))
    z = 0.5 * zh * (t + 1.0)
    D1 = D * (2.0 / zh)
    D2 = D1 @ D1
    w = np.zeros(N + 1)
    theta = np.pi * np.arange(N + 1) / N
    for j in range(N + 1):
        s_val = 0.0
        for m in range(1, N // 2 + 1):
            fac = 1.0 if (2*m == N) else 2.0
            s_val += fac * np.cos(2*m*theta[j]) / (4*m*m - 1)
        w[j] = (2.0 / N) * (1.0 - s_val)
    w[0] *= 0.5; w[-1] *= 0.5; w = w * 0.5 * zh

    rho0 = np.exp(-0.5*z**2) / np.sqrt(2.0*np.pi)
    A = -D2[1:, 1:].copy(); B = np.diag(rho0[1:])
    A[-1, :] = D1[-1, 1:]; B[-1, :] = 0.0
    vals, vecs = eig(A, B)
    mask = np.isfinite(vals) & (np.real(vals) > 0.1) & (np.abs(np.imag(vals)) < 1e-8)
    vals = np.real(vals[mask]); vecs = np.real(vecs[:, mask])
    order = np.argsort(vals)
    mu = vals[order[:Nm]]
    U = np.zeros((N + 1, Nm)); Up = np.zeros((N + 1, Nm))
    for i in range(Nm):
        u = np.zeros(N + 1); u[1:] = vecs[:, order[i]]
        u /= np.sqrt(2.0 * np.sum(w * rho0 * u * u))
        if np.sum(w * z * rho0 * u) < 0: u = -u
        U[:, i] = u; Up[:, i] = D1 @ u

    d_vec = np.array([2.0 * np.sum(w * z * rho0 * U[:, i]) for i in range(Nm)])
    b_vec = np.array([2.0 * np.sum(w * rho0 * Up[:, i]) for i in range(Nm)])
    K_mat = np.zeros((Nm, Nm)); R_mat = np.zeros((Nm, Nm)); C_ten = np.zeros((Nm, Nm, Nm))
    for i in range(Nm):
        for j in range(Nm):
            K_mat[i, j] = 2.0 * np.sum(w * rho0 * Up[:, i] * Up[:, j])
            R_mat[i, j] = mu[i] * mu[j] * (2.0 * np.sum(w * (rho0**2) * U[:, i] * U[:, j]))
            for kk in range(Nm):
                C_ten[kk, i, j] = 2.0 * np.sum(w * Up[:, kk] * Up[:, i] * Up[:, j])
    return dict(Nm=Nm, mu=mu, d=d_vec, b=b_vec, K=K_mat, R=R_mat, C=C_ten, z=z, w=w, rho0=rho0, U=U, Up=Up)


def fourier_diff_matrix(Nt, antiperiodic=False):
    """Spectral Fourier differentiation matrix on tau in [0, pi)."""
    tau = np.linspace(0.0, np.pi, Nt, endpoint=False)
    D = np.zeros((Nt, Nt))
    if not antiperiodic:
        freqs = 2.0 * np.fft.fftfreq(Nt, d=1.0/Nt)
        freqs[Nt // 2] = 0.0
        for j in range(Nt):
            e = np.zeros(Nt); e[j] = 1.0
            D[:, j] = np.real(np.fft.ifft(1j * freqs * np.fft.fft(e)))
    else:
        e_m = np.exp(-1j * tau); e_p = np.exp(+1j * tau)
        odd_freqs = 2.0 * np.fft.fftfreq(Nt, d=1.0/Nt) + 1.0
        for j in range(Nt):
            e = np.zeros(Nt); e[j] = 1.0
            D[:, j] = np.real(e_p * np.fft.ifft(1j * odd_freqs * np.fft.fft(e * e_m)))
    return tau, D


def solve_MHD_linear_cheb(Bz, alpha, eta_m=0.0, q=1.5, N=70, zh=7.0):
    """Exact well-conditioned Chebyshev linear viscous-resistive MHD BVP extending Paris & Ogilvie (2018)."""
    k = np.arange(N + 1)
    t = np.cos(np.pi * k / N)[::-1]
    c = np.ones(N + 1); c[0] = 2.0; c[-1] = 2.0; c = c * ((-1.0) ** k)
    X = np.tile(t, (N + 1, 1)).T
    D = (np.outer(c, 1.0 / c)) / (X - X.T + np.eye(N + 1))
    D = D - np.diag(np.sum(D, axis=1))
    z = 0.5 * zh * (t + 1.0); D1 = D * (2.0 / zh); D2 = D1 @ D1
    w = np.zeros(N + 1); th = np.pi * np.arange(N + 1) / N
    for j in range(N + 1):
        sv = sum((1.0 if 2*m == N else 2.0)*np.cos(2*m*th[j])/(4*m*m-1) for m in range(1, N//2+1))
        w[j] = (2.0 / N) * (1.0 - sv)
    w[0] *= 0.5; w[-1] *= 0.5; w *= 0.5 * zh

    rho0 = np.exp(-0.5*z**2) / np.sqrt(2.0*np.pi)
    M = N + 1; R = np.diag(rho0); Z = np.diag(z)
    Lv = R @ (D2 - Z @ D1); Bz2 = Bz * Bz

    if eta_m == 0.0:
        A = np.block([
            [-1j*R - 1j*Bz2*D2 - alpha*Lv, -2.0*R],
            [(2.0 - q)*R - q*Bz2*D2, -1j*R - 1j*Bz2*D2 - alpha*Lv]
        ])
        rhs = np.concatenate([rho0*z*(1.0 - 1j*alpha), alpha*q*rho0*z])
        A[0, :] = 0; A[0, 0] = 1.0; rhs[0] = 0.0
        A[M-1, :] = 0; A[M-1, :M] = D1[-1, :]; rhs[M-1] = 0.0
        A[M, :] = 0; A[M, M] = 1.0; rhs[M] = 0.0
        A[2*M-1, :] = 0; A[2*M-1, M:] = D1[-1, :]; rhs[2*M-1] = 0.0
        sol = solve(A, rhs)
        vx = sol[:M]
    else:
        I = np.eye(M, dtype=complex); Z0 = np.zeros((M, M), dtype=complex)
        A = np.block([
            [-1j*R - alpha*Lv, -2.0*R, -Bz2*D1, Z0],
            [(2.0 - q)*R, -1j*R - alpha*Lv, Z0, -Bz2*D1],
            [-D1, Z0, -1j*I - eta_m*D2, Z0],
            [Z0, -D1, q*I, -1j*I - eta_m*D2]
        ])
        rhs = np.concatenate([rho0*z*(1.0 - 1j*alpha), alpha*q*rho0*z, np.zeros(M), np.zeros(M)])
        for row, col_s, vec in [
            (0, slice(0, M), np.eye(1, M, 0)[0]), (M-1, slice(0, M), D1[-1, :]),
            (M, slice(M, 2*M), np.eye(1, M, 0)[0]), (2*M-1, slice(M, 2*M), D1[-1, :]),
            (2*M, slice(2*M, 3*M), D1[0, :]), (3*M-1, slice(2*M, 3*M), np.eye(1, M, M-1)[0]),
            (3*M, slice(3*M, 4*M), D1[0, :]), (4*M-1, slice(3*M, 4*M), np.eye(1, M, M-1)[0]),
        ]:
            A[row, :] = 0.0; A[row, col_s] = vec; rhs[row] = 0.0
        sol = solve(A, rhs)
        vx = sol[:M]

    dvx = D1 @ vx
    Q4 = np.sum(w * rho0 * (z * vx - 1j * alpha * (1j + dvx)))
    return float(np.real(Q4)), float(np.imag(Q4))


def solve_MHD_1D_PDE(psi, Bz, alpha_h, eta_m=0.0, q=1.5, Nz=24, Nt=16, zh=3.5, init=None, max_iter=20, tol=1e-9):
    """
    Unapproximated 1D Lagrangian nonlinear viscous-resistive MHD warped shearing-box PDE solver
    (Paris & Ogilvie 2018 Eqs. 321-356 + Navier-Stokes viscosity + Ohmic resistivity).
    Verifies exact energy dissipation identity W = -q*Q1 + psi^2*Q2 = D_visc + D_res!
    """
    ab = -(2.0/3.0)*alpha_h
    Bz2 = Bz * Bz
    zf = np.linspace(0.0, zh, Nz + 1); dz = zf[1] - zf[0]
    zc = 0.5 * (zf[:-1] + zf[1:])
    rho0_f = np.exp(-0.5*zf**2) / np.sqrt(2.0*np.pi)
    rho0_c = np.exp(-0.5*zc**2) / np.sqrt(2.0*np.pi)
    m_f = rho0_f[1:] * dz; m_f[-1] *= 0.5
    m_c = rho0_c * dz
    tau, D_per = fourier_diff_matrix(Nt, antiperiodic=False)
    _,   D_ant = fourier_diff_matrix(Nt, antiperiodic=True)
    ct = np.cos(tau); st = np.sin(tau); pct = psi*ct; pst = psi*st; gam2 = 1.0 + pct*pct
    nvar = 6 * Nz; Ntot = nvar * Nt
    zf_pos = zf[1:][None, :]

    def div_rho0_g(g_c):
        g_f = np.empty_like(g_c); dg = np.empty_like(g_c)
        g_f[:, :-1] = 0.5 * (g_c[:, :-1] + g_c[:, 1:]); g_f[:, -1] = g_c[:, -1]
        dg[:, :-1] = (g_c[:, 1:] - g_c[:, :-1]) / dz; dg[:, -1] = 0.0
        return -zf_pos * g_f + dg

    def residual(X):
        U = X.reshape((Nt, 6, Nz))
        zp, vzp, vx, vy, bx, by = U[:,0], U[:,1], U[:,2], U[:,3], U[:,4], U[:,5]
        z0 = np.zeros((Nt, 1))
        zp_a = np.hstack([z0, zp]); vzp_a = np.hstack([z0, vzp])
        vx_a = np.hstack([z0, vx]); vy_a = np.hstack([z0, vy])
        J = np.maximum((zp_a[:, 1:] - zp_a[:, :-1]) / dz, 1e-4); invJ = 1.0 / J
        Bx_c = bx * invJ; By_c = by * invJ
        dvzp_dz0 = (vzp_a[:, 1:] - vzp_a[:, :-1]) / dz
        dvx_dz0  = (vx_a[:, 1:]  - vx_a[:, :-1])  / dz
        dvy_dz0  = (vy_a[:, 1:]  - vy_a[:, :-1])  / dz
        dvzp_dzp = dvzp_dz0 * invJ; dvx_dzp = dvx_dz0 * invJ; dvy_dzp = dvy_dz0 * invJ
        pct_c = pct[:, None]; pst_c = pst[:, None]; gam2_c = gam2[:, None]
        sxx = 2.0*alpha_h*pct_c*dvx_dzp + ab*dvzp_dzp
        szz = 2.0*alpha_h*(dvzp_dzp - pct_c*dvx_dzp) + ab*dvzp_dzp
        sxy = alpha_h*(-q + pct_c*dvy_dzp)
        sxz = alpha_h*(pst_c + pct_c*dvzp_dzp + (1.0 - pct_c*pct_c)*dvx_dzp)
        syz = alpha_h*dvy_dzp
        Fx_gv = div_rho0_g((-pct_c + pct_c*sxx + sxz)*invJ)
        Fy_gv = div_rho0_g((pct_c*sxy + syz)*invJ)
        Fz_gv = div_rho0_g((-gam2_c + pct_c**2*sxx + 2.0*pct_c*sxz + szz)*invJ)
        if Bz2 > 0.0:
            P_mag = 0.5*Bz2*(gam2_c*Bx_c**2 + By_c**2)
            Mx = Bz2*gam2_c*Bx_c - pct_c*P_mag
            My = Bz2*By_c
            Mz = Bz2*gam2_c*pct_c*Bx_c - gam2_c*P_mag
            zt = np.zeros((Nt, 1))
            Fx_m = (np.hstack([Mx[:, 1:], zt]) - Mx) / m_f[None, :]
            Fy_m = (np.hstack([My[:, 1:], zt]) - My) / m_f[None, :]
            Fz_m = (np.hstack([Mz[:, 1:], zt]) - Mz) / m_f[None, :]
        else:
            Fx_m = Fy_m = Fz_m = 0.0
        if eta_m > 0.0 and Bz2 > 0.0:
            Jf_i = 0.5*(J[:, :-1] + J[:, 1:])
            dBx = np.zeros((Nt, Nz+1)); dBy = np.zeros((Nt, Nz+1))
            dBx[:, 1:Nz] = (Bx_c[:, 1:] - Bx_c[:, :-1]) / (Jf_i*dz)
            dBy[:, 1:Nz] = (By_c[:, 1:] - By_c[:, :-1]) / (Jf_i*dz)
            dBx[:, Nz] = -Bx_c[:, -1] / (J[:, -1]*0.5*dz)
            dBy[:, Nz] = -By_c[:, -1] / (J[:, -1]*0.5*dz)
            res_bx = eta_m*gam2_c*(dBx[:, 1:] - dBx[:, :-1])/dz
            res_by = eta_m*gam2_c*(dBy[:, 1:] - dBy[:, :-1])/dz
        else:
            res_bx = res_by = 0.0
        R0 = D_per @ zp - vzp
        R1 = D_per @ vzp - (-2.0*pst_c*vx + 2.0*pct_c*vy - zp + Fz_gv + Fz_m)
        R2 = D_ant @ vx - (2.0*vy + Fx_gv + Fx_m)
        R3 = D_ant @ vy - (-(2.0 - q)*vx + Fy_gv + Fy_m)
        R4 = D_ant @ bx - (dvx_dz0 + res_bx)
        R5 = D_ant @ by - (dvy_dz0 - q*bx + res_by)
        return np.stack([R0, R1, R2, R3, R4, R5], axis=1).reshape(Ntot)

    def exact_jacobian(X, R0):
        eps = 1e-7; rows, cols, vals = [], [], []
        t_grid = np.arange(Nt)
        for v in range(6):
            Dv = D_per if v < 2 else D_ant
            for j in range(Nz):
                idx = t_grid*nvar + v*Nz + j
                rows.append(np.repeat(idx, Nt)); cols.append(np.tile(idx, Nt)); vals.append(Dv.ravel())
        X3 = X.reshape((Nt, 6, Nz)); R3 = R0.reshape((Nt, 6, Nz))
        for v in range(6):
            Dv = D_per if v < 2 else D_ant; Dv1 = np.sum(Dv, axis=1)
            for ph in range(5):
                js = np.arange(ph, Nz, 5)
                if len(js) == 0: continue
                Xp = X3.copy(); Xp[:, v, js] += eps
                dR = (residual(Xp.reshape(Ntot)).reshape((Nt, 6, Nz)) - R3) / eps
                dR[:, v, js] -= Dv1[:, None]
                for j in js:
                    c_idx = t_grid*nvar + v*Nz + j
                    for vo in range(6):
                        for jo in range(max(0, j-2), min(Nz, j+3)):
                            val = dR[:, vo, jo]
                            if np.max(np.abs(val)) > 1e-14:
                                rows.append(t_grid*nvar + vo*Nz + jo); cols.append(c_idx); vals.append(val)
        return csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(Ntot, Ntot))

    if init is None:
        X0 = np.zeros((Nt, 6, Nz)); X0[:, 0, :] = zf[1:][None, :]
        X = X0.reshape(Ntot)
    else:
        X = init.copy()

    ok = False
    for _ in range(max_iter):
        R = residual(X); err = float(np.max(np.abs(R)))
        if err < tol: ok = True; break
        dX = spsolve(exact_jacobian(X, R), -R)
        step = 1.0
        for _ in range(10):
            Xn = X + step * dX
            z_a = np.hstack([np.zeros((Nt, 1)), Xn.reshape((Nt, 6, Nz))[:, 0, :]])
            if np.min(z_a[:, 1:] - z_a[:, :-1]) > 1e-4*dz:
                if float(np.max(np.abs(residual(Xn)))) < (1.0 - 0.05*step)*err:
                    X = Xn; break
            step *= 0.5
        else:
            X = X + step * dX
    if not ok and float(np.max(np.abs(residual(X)))) < 1e-6:
        ok = True
    assert ok, f"1D MHD PDE failed at psi={psi}"

    U = X.reshape((Nt, 6, Nz))
    zp, vzp, vx, vy, bx, by = U[:,0], U[:,1], U[:,2], U[:,3], U[:,4], U[:,5]
    z0 = np.zeros((Nt, 1))
    J = (np.hstack([z0, zp])[:, 1:] - np.hstack([z0, zp])[:, :-1]) / dz; invJ = 1.0 / J
    rho_c = rho0_c[None, :] * invJ; Bx_c = bx * invJ; By_c = by * invJ
    dvzp_dzp = ((np.hstack([z0, vzp])[:, 1:] - np.hstack([z0, vzp])[:, :-1]) / dz) * invJ
    dvx_dzp  = ((np.hstack([z0, vx])[:, 1:]  - np.hstack([z0, vx])[:, :-1])  / dz) * invJ
    dvy_dzp  = ((np.hstack([z0, vy])[:, 1:]  - np.hstack([z0, vy])[:, :-1])  / dz) * invJ
    pct_c = pct[:, None]; pst_c = pst[:, None]; gam2_c = gam2[:, None]
    Txx = rho_c*(2.0*alpha_h*pct_c*dvx_dzp + ab*dvzp_dzp)
    Tzz = rho_c*(2.0*alpha_h*(dvzp_dzp - pct_c*dvx_dzp) + ab*dvzp_dzp)
    Txy = rho_c*(alpha_h*(-q + pct_c*dvy_dzp))
    Txz = rho_c*(alpha_h*(pst_c + pct_c*dvzp_dzp + (1.0 - pct_c*pct_c)*dvx_dzp))
    Tyz = rho_c*(alpha_h*dvy_dzp)
    M_c = 2.0 * np.sum(m_c); M_f = 2.0 * (0.5*rho0_f[0]*dz + np.sum(m_f))
    Q1 = (float(np.mean(-2.0*(vx*vy)@m_f))/M_f
          + float(np.mean(2.0*np.sum((Bz2*Bx_c*By_c + Txy)*J*dz, axis=1)))/M_c)
    vz = vzp - pct_c * vx
    adv = 2.0*(vx*(zp + 1j*vz))@m_f / M_f
    mag4 = 2.0*np.sum((+1j*pct_c*Bz2*Bx_c**2)*J*dz, axis=1) / M_c
    vis4 = 2.0*np.sum((-1j*Txz)*J*dz, axis=1) / M_c
    Q4 = np.mean(np.exp(1j*tau)*(adv + mag4 + vis4)) / psi
    Q4_noB2 = np.mean(np.exp(1j*tau)*(adv + vis4)) / psi
    dvx_dx = pct_c*dvx_dzp; dvy_dx = -q + pct_c*dvy_dzp
    dvz_dz = dvzp_dzp - pct_c*dvx_dzp; dvz_dx = pst_c + pct_c*dvz_dz
    D_visc = float(np.mean(2.0*np.sum((Txx*dvx_dx + Tzz*dvz_dz + Txy*dvy_dx + Txz*(dvz_dx+dvx_dzp) + Tyz*dvy_dzp)*J*dz, axis=1))) / M_c
    D_res = 0.0
    if eta_m > 0.0 and Bz2 > 0.0:
        Jf_i = 0.5*(J[:, :-1] + J[:, 1:])
        dBx = np.zeros((Nt, Nz+1)); dBy = np.zeros((Nt, Nz+1)); wf = np.zeros((Nt, Nz+1))
        dBx[:, 1:Nz] = (Bx_c[:, 1:] - Bx_c[:, :-1]) / (Jf_i*dz)
        dBy[:, 1:Nz] = (By_c[:, 1:] - By_c[:, :-1]) / (Jf_i*dz)
        dBx[:, Nz] = -Bx_c[:, -1] / (J[:, -1]*0.5*dz)
        dBy[:, Nz] = -By_c[:, -1] / (J[:, -1]*0.5*dz)
        wf[:, 1:Nz] = Jf_i*dz; wf[:, Nz] = J[:, -1]*0.5*dz
        D_res = float(np.mean(2.0*np.sum(Bz2*eta_m*gam2_c*(gam2_c*dBx**2 + dBy**2)*wf, axis=1))) / M_c
    W = -q*Q1 + psi**2*float(np.real(Q4)); W_noB2 = -q*Q1 + psi**2*float(np.real(Q4_noB2))
    D = D_visc + D_res
    return dict(Q1=Q1, Q2=float(np.real(Q4)), Q3=float(np.imag(Q4)), W=W, D=D,
                err=W-D, err_noB2=W_noB2-D, X=X)


def solve_MHD_fourier(psi, Bz, alpha_h, eta_m=0.0, q=1.5, basis=None, Nt=24, init=None,
                      max_iter=15, tol=1e-8, D_cache=None):
    """Stiff-stable implicit Fourier-Galerkin nonlinear viscous-resistive MHD warp solver."""
    Nm = basis['Nm']; mu = basis['mu'][:, None]; mu_inv = (1.0 / basis['mu'])[:, None]
    d = basis['d'][:, None]; b = basis['b'][:, None]
    K = basis['K']; R = basis['R']; C_flat = basis['C'].reshape(Nm, Nm * Nm)
    Bz2 = Bz * Bz; ab = -(2.0/3.0)*alpha_h; dim = 4*Nm + 2

    if D_cache is not None and Nt in D_cache:
        tau, D_per, D_ant = D_cache[Nt]
    else:
        tau, D_per = fourier_diff_matrix(Nt, antiperiodic=False)
        _,   D_ant = fourier_diff_matrix(Nt, antiperiodic=True)
        if D_cache is not None: D_cache[Nt] = (tau, D_per, D_ant)
    ct = np.cos(tau); st = np.sin(tau); pct = psi*ct; pst = psi*st; gam2 = 1.0 + pct*pct

    def eval_rhs(Y):
        vx, vy, bx, by = Y[0:Nm], Y[Nm:2*Nm], Y[2*Nm:3*Nm], Y[3*Nm:4*Nm]
        Hp, lnH = Y[4*Nm], Y[4*Nm+1]
        H = np.exp(np.clip(lnH, -6.5, 6.5)); invH = 1.0 / H; invH2 = invH*invH; weff = Hp*invH
        if Bz2 > 0.0:
            bx2 = (bx[:, None, :]*bx[None, :, :]).reshape(Nm*Nm, Nt)
            by2 = (by[:, None, :]*by[None, :, :]).reshape(Nm*Nm, Nt)
            M_vec = C_flat @ (gam2[None, :]*bx2 + by2)
            mag_E = np.sum(mu*(gam2[None, :]*bx*bx + by*by), axis=0)
        else:
            M_vec = 0.0; mag_E = 0.0
        Fx_v = -invH[None, :]*(b*(pct*ab*weff + alpha_h*(pst + pct*weff))[None, :]
                               + (invH*alpha_h*(1.0 + pct*pct))[None, :]*(K @ vx))
        Fy_v = -invH[None, :]*(b*(-alpha_h*q*pct)[None, :]
                               + (invH*alpha_h*(1.0 + pct*pct))[None, :]*(K @ vy))
        dvx = 2.0*vy + (pct*invH)[None, :]*d - (Bz2*gam2*invH)[None, :]*(mu*bx) + (0.5*Bz2*pct*invH2)[None, :]*M_vec + Fx_v
        dvy = -(2.0 - q)*vx - (Bz2*invH)[None, :]*(mu*by) + Fy_v
        if eta_m > 0.0 and Bz2 > 0.0:
            rf = (eta_m*gam2*invH2)[None, :]*mu_inv
            dbx = vx - rf*(R @ bx); dby = vy - q*bx - rf*(R @ by)
        else:
            dbx = vx; dby = vy - q*bx
        bvx = (basis['b'] @ vx) * invH
        Txx = 2.0*alpha_h*pct*bvx + ab*weff
        Txz = alpha_h*(pst + pct*weff + (1.0 - pct*pct)*bvx)
        Tzz = 2.0*alpha_h*(weff - pct*bvx) + ab*weff
        Fzp_v = -invH*(pct*pct*Txx + 2.0*pct*Txz + Tzz)
        dHp = (-2.0*pst*(basis['d']@vx) + 2.0*pct*(basis['d']@vy) + gam2*invH - H
               + 0.5*Bz2*gam2*invH2*mag_E - Bz2*gam2*pct*invH*((basis['mu']*basis['d'])@bx) + Fzp_v)
        out = np.empty_like(Y)
        out[0:Nm] = dvx; out[Nm:2*Nm] = dvy; out[2*Nm:3*Nm] = dbx; out[3*Nm:4*Nm] = dby
        out[4*Nm] = dHp; out[4*Nm+1] = weff
        return out

    D_ant_T = D_ant.T; D_per_T = D_per.T
    def residual(Y):
        dY = np.empty_like(Y)
        dY[:4*Nm] = Y[:4*Nm] @ D_ant_T; dY[4*Nm:] = Y[4*Nm:] @ D_per_T
        return dY - eval_rhs(Y)

    if init is None or init.shape != (dim, Nt):
        I = np.eye(Nm, dtype=complex); Z = np.zeros((Nm, Nm), dtype=complex)
        A = np.block([
            [-1j*I + alpha_h*K, -2.0*I, Bz2*np.diag(basis['mu']), Z],
            [(2.0-q)*I, -1j*I + alpha_h*K, Z, Bz2*np.diag(basis['mu'])],
            [-I, Z, -1j*I + (eta_m if Bz2>0 else 0.0)*(mu_inv*R), Z],
            [Z, -I, q*I, -1j*I + (eta_m if Bz2>0 else 0.0)*(mu_inv*R)]
        ])
        rhs_l = np.concatenate([basis['d'] - 1j*alpha_h*basis['b'], alpha_h*q*basis['b'], np.zeros(Nm), np.zeros(Nm)])
        sol_c = solve(A, rhs_l) * psi
        Y = np.zeros((dim, Nt)); Y[:4*Nm] = np.real(sol_c[:, None] * np.exp(-1j*tau[None, :]))
    else:
        Y = init.copy()

    J_dt = np.zeros((dim*Nt, dim*Nt))
    for v in range(dim):
        J_dt[v*Nt:(v+1)*Nt, v*Nt:(v+1)*Nt] = D_ant if v < 4*Nm else D_per
    eps = 1e-7; ok = False; ti = np.arange(Nt)
    for _ in range(max_iter):
        F0 = eval_rhs(Y); Res = np.empty_like(Y)
        Res[:4*Nm] = Y[:4*Nm] @ D_ant_T - F0[:4*Nm]; Res[4*Nm:] = Y[4*Nm:] @ D_per_T - F0[4*Nm:]
        err = float(np.max(np.abs(Res)))
        if err < tol: ok = True; break
        J = J_dt.copy()
        for v in range(dim):
            Yp = Y.copy(); Yp[v] += eps
            dF = (eval_rhs(Yp) - F0) / eps
            for vo in range(dim):
                J[vo*Nt + ti, v*Nt + ti] -= dF[vo]
        try:
            dY = solve(J, -Res.ravel()).reshape((dim, Nt))
        except Exception:
            break
        if not np.all(np.isfinite(dY)): break
        step = 1.0
        for _ in range(10):
            Yn = Y + step*dY; Yn[4*Nm+1] = np.clip(Yn[4*Nm+1], -6.0, 6.0)
            en = float(np.max(np.abs(residual(Yn))))
            if np.isfinite(en) and (en < (1.0 - 0.05*step)*err or en < tol):
                Y = Yn; break
            step *= 0.5
        else:
            Y = Y + 0.2*step*dY
    if not ok and float(np.max(np.abs(residual(Y)))) < 1e-6: ok = True
    if not ok:
        return dict(ok=False, Q1=np.nan, Q2=np.nan, Q3=np.nan, Hmin=np.nan, Y=Y)

    vx, vy, bx, by = Y[0:Nm], Y[Nm:2*Nm], Y[2*Nm:3*Nm], Y[3*Nm:4*Nm]
    Hp = Y[4*Nm]; H = np.exp(Y[4*Nm+1]); invH = 1.0/H; weff = Hp*invH
    Q1 = (float(np.mean(-np.sum(vx*vy, axis=0)))
          + float(np.mean((Bz2*invH)*np.sum(mu*bx*by, axis=0)))
          + float(np.mean(alpha_h*(-q + (pct*invH)*(basis['b']@vy)))))
    dvx = basis['d'] @ vx; bvx = (basis['b'] @ vx)*invH
    vx2 = np.sum(vx*vx, axis=0); bx2_m = (Bz2*invH)*np.sum(mu*bx*bx, axis=0)
    Txz = alpha_h*(pst + pct*weff + (1.0 - pct*pct)*bvx)
    Q4 = np.mean(np.exp(1j*tau)*(dvx*(H + 1j*Hp) - 1j*pct*(vx2 - bx2_m) - 1j*Txz)) / psi
    return dict(ok=True, Q1=Q1, Q2=float(np.real(Q4)), Q3=float(np.imag(Q4)), Hmin=float(np.min(H)), Y=Y)


def dogan_stability(psi_arr, Q1, Q2, Q3, q=1.5):
    """Exact Doğan et al. (2018) / Doğan & Nixon (2020) cubic local instability dispersion relation."""
    valid = np.isfinite(Q1) & np.isfinite(Q2) & np.isfinite(Q3)
    p, q1, q2, q3 = psi_arr[valid], Q1[valid], Q2[valid], Q3[valid]
    if len(p) < 5: return np.nan, np.nan
    a = 1.0 / (2.0 - q)
    dq1 = np.gradient(q1, p, edge_order=2)
    dq2 = np.gradient(q2, p, edge_order=2)
    dq3 = np.gradient(q3, p, edge_order=2)
    s_max = np.zeros_like(p)
    for i in range(len(p)):
        c2 = -(a*q1[i] - 2*q2[i] + p[i]*(a*dq1[i] - dq2[i]))
        c1 = -(2*a*q1[i]*q2[i] - q2[i]**2 - q3[i]**2 + p[i]*(a*q1[i]*dq2[i] - q2[i]*dq2[i] - q3[i]*dq3[i]))
        c0 = -a*(q1[i]*(q2[i]**2 + q3[i]**2) + p[i]*(q1[i]*q2[i]*dq2[i] - dq1[i]*q2[i]**2 + q1[i]*q3[i]*dq3[i] - dq1[i]*q3[i]**2))
        s_max[i] = np.max(np.real(np.roots([1.0, c2, c1, c0])))
    ic = np.where(s_max > 0)[0]
    return (float(p[ic[0]]) if len(ic) > 0 else np.nan), float(np.max(s_max))


# ============================================================================
# SECTION 3: GLOBAL NONLINEAR KERR FIRST-ORDER CONSERVATION BVP SOLVER
# ============================================================================
class TorqueCurve:
    """Smooth polar-angle inversion u = atan2(-Q1, psi*sqrt(Q2^2+Q3^2)) -> psi(u)."""
    def __init__(self, psis, Q1, Q2, Q3, psi_c=np.nan, Hmin=None, include_Q3=True, linear_only=False):
        psis = np.asarray(psis, float); Q1 = np.asarray(Q1, float); Q2 = np.asarray(Q2, float)
        Q3 = np.asarray(Q3, float) if include_Q3 else np.zeros_like(Q2)
        valid = np.isfinite(Q1) & np.isfinite(Q2) & np.isfinite(Q3)
        psis, Q1, Q2, Q3 = psis[valid], Q1[valid], Q2[valid], Q3[valid]
        Hmin = np.asarray(Hmin, float)[valid] if Hmin is not None else np.ones_like(psis)
        if psis[0] > 0:
            r2 = psis[0]**2 / (psis[1]**2 - psis[0]**2)
            psis = np.concatenate([[0.0], psis])
            Q1 = np.concatenate([[Q1[0] - r2*(Q1[1]-Q1[0])], Q1])
            Q2 = np.concatenate([[Q2[0] - r2*(Q2[1]-Q2[0])], Q2])
            Q3 = np.concatenate([[Q3[0] - r2*(Q3[1]-Q3[0])], Q3])
            Hmin = np.concatenate([[1.0], Hmin])
        if linear_only:
            Q1 = np.full_like(Q1, Q1[0]); Q2 = np.full_like(Q2, Q2[0]); Q3 = np.full_like(Q3, Q3[0])
        self.linear_only = bool(linear_only)
        self.psis, self.Q1_arr, self.Q2_arr, self.Q3_arr, self.Hmin_arr = psis, Q1, Q2, Q3, Hmin
        self.psi_c = float(psi_c)
        self.Qperp_arr = np.sqrt(Q2**2 + Q3**2)
        self._Q1_sp = CubicSpline(psis, Q1, extrapolate=True)
        self._Q2_sp = CubicSpline(psis, Q2, extrapolate=True)
        self._Q3_sp = CubicSpline(psis, Q3, extrapolate=True)
        self._Hm_sp = CubicSpline(psis, Hmin, extrapolate=True)
        self.Q1_0, self.Q2_0, self.Q3_0, self.Qperp_0 = float(Q1[0]), float(Q2[0]), float(Q3[0]), float(self.Qperp_arr[0])

        # Dense log+linear psi grid resolving sharp atan2(-Q1, psi*Qperp) transition at psi ~ 6*alpha^2!
        p_dense = np.unique(np.concatenate([[0.0], np.geomspace(1e-6, max(psis[1], 1e-4), 120), np.linspace(psis[1], psis[-1], 300)]))
        q1_d = self._Q1_sp(p_dense); q2_d = self._Q2_sp(p_dense); q3_d = self._Q3_sp(p_dense)
        u_arr = np.arctan2(-q1_d, p_dense * np.sqrt(q2_d**2 + q3_d**2))
        end_idx = len(u_arr)
        for i in range(1, len(u_arr)):
            if u_arr[i] >= u_arr[i-1] - 1e-11:
                end_idx = i; break
        self.psi_turn = float(p_dense[end_idx-1]); self.u_min = float(u_arr[end_idx-1])
        self._psi_of_u = CubicSpline(u_arr[:end_idx][::-1], p_dense[:end_idx][::-1], extrapolate=True)

    def eval_from_g(self, g_par, g_perp):
        if self.linear_only:
            psi = g_perp * (-self.Q1_0) / np.maximum(g_par * self.Qperp_0, 1e-18)
            Q1 = np.full_like(psi, self.Q1_0); Q2 = np.full_like(psi, self.Q2_0); Q3 = np.full_like(psi, self.Q3_0)
            S = np.sqrt(g_par**2 + g_perp**2) / np.maximum(np.sqrt(Q1**2 + psi**2*(Q2**2 + Q3**2)), 1e-12)
            return psi, S, Q1, Q2, Q3, np.zeros_like(psi, dtype=bool)
        u = np.arctan2(g_par, g_perp)
        hit_fold = (u < self.u_min)
        psi = np.maximum(self._psi_of_u(np.maximum(u, self.u_min)), 0.0)
        if np.any(hit_fold):
            psi = np.where(hit_fold, self.psi_turn + 5.0*(self.u_min - u), psi)
        pe = np.minimum(psi, self.psis[-1])
        Q1, Q2, Q3 = self._Q1_sp(pe), self._Q2_sp(pe), self._Q3_sp(pe)
        S = np.sqrt(g_par**2 + g_perp**2) / np.maximum(np.sqrt(Q1**2 + pe**2*(Q2**2 + Q3**2)), 1e-12)
        return psi, S, Q1, Q2, Q3, hit_fold


def solve_kerr_global_warp(theta_deg, a, hr0, tc, r_in=None, r_out=None, kerr_lt=True,
                           eps_in=2e-3, n_mesh=140, init_sol=None, tol=1e-4, max_nodes=1000):
    """Exact 6-component first-order steady-state warped-disk conservation BVP with Q1, Q2, Q3."""
    theta0 = np.deg2rad(theta_deg)
    if r_in is None: r_in = r_isco_kerr(a) * 1.02
    R_warp = (2.0 * max(a, 0.05) / (tc.Qperp_0 * hr0**2))**(2.0/3.0)
    if r_out is None: r_out = min(max(40.0 * R_warp, 25.0 * r_in, 300.0), 5.0e6)
    x_in, x_out = np.log(r_in), np.log(r_out)
    l_out = np.array([np.sin(theta0), 0.0, np.cos(theta0)])

    def get_prof(x):
        r = np.exp(x)
        if kerr_lt:
            Om, _, _, _, om_LT = kerr_geodesic_funcs(r, a)
            lt_ratio = om_LT / (Om * hr0**2)
        else:
            lt_ratio = (2.0 * a / r**1.5) / (hr0**2)
        return r, lt_ratio, np.sqrt(r)

    h_in = float(np.sqrt(r_in))

    def ode(x, y):
        l, F = y[0:3], y[3:6]
        l_hat = l / np.maximum(np.sqrt(np.sum(l*l, axis=0)), 1e-12)
        r, lt_ratio, h_r = get_prof(x)
        g = F + h_r[None, :] * l_hat
        g_par = np.sum(g * l_hat, axis=0)
        g_perp_vec = g - g_par[None, :] * l_hat
        g_perp = np.sqrt(np.sum(g_perp_vec**2, axis=0))
        psi, S, Q1, Q2, Q3, _ = tc.eval_from_g(g_par, g_perp)
        Qperp2 = np.maximum(Q2**2 + Q3**2, 1e-12)
        l_x_gp = np.cross(l_hat, g_perp_vec, axisa=0, axisb=0, axisc=0)
        dl_dx = -(Q2[None, :]*g_perp_vec - Q3[None, :]*l_x_gp) / (np.maximum(S, 1e-12)*Qperp2)[None, :]
        JxL = np.vstack([-l_hat[1], l_hat[0], np.zeros_like(l_hat[0])])
        return np.vstack([dl_dx, (S * lt_ratio)[None, :] * JxL])

    def bc(ya, yb):
        return np.concatenate([ya[3:6] + (1.0 - eps_in)*h_in*ya[0:3], yb[0:3] - l_out])

    x_mesh = np.linspace(x_in, x_out, n_mesh)
    if init_sol is not None:
        y_init = init_sol.sol(np.clip(x_mesh, init_sol.x[0], init_sol.x[-1]))
    else:
        r_m = np.exp(x_mesh)
        th_m = theta0 * np.exp(-np.sqrt(np.maximum(R_warp / r_m, 0.0)))
        ph_m = -0.5 * np.sqrt(np.maximum(R_warp / r_m, 0.0))
        l_m = np.vstack([np.sin(th_m)*np.cos(ph_m), np.sin(th_m)*np.sin(ph_m), np.cos(th_m)])
        y_init = np.vstack([l_m, -(1.0 - eps_in)*h_in*l_m])

    sol = solve_bvp(ode, bc, x_mesh, y_init, tol=tol, max_nodes=max_nodes)
    if not sol.success:
        return dict(ok=False, sol=sol)
    xe = np.linspace(x_in, x_out, 360)
    Y = sol.sol(xe); l, F = Y[0:3], Y[3:6]
    r, _, h_r = get_prof(xe)
    g = F + h_r[None, :] * l
    g_par = np.sum(g*l, axis=0); gp_v = g - g_par[None, :]*l; gp = np.sqrt(np.sum(gp_v**2, axis=0))
    psi, S, Q1, Q2, Q3, hit_fold = tc.eval_from_g(g_par, gp)
    lnorm_err = float(np.max(np.abs(np.sqrt(np.sum(l*l, axis=0)) - 1.0)))
    theta_r = np.rad2deg(np.arccos(np.clip(l[2], -1.0, 1.0)))
    ibp = np.where(theta_r >= 0.5*theta_deg)[0]
    r_bp = float(r[ibp[0]]) if len(ibp) > 0 else float(r_in)
    Hm_r = tc._Hm_sp(np.minimum(psi, tc.psis[-1]))
    return dict(ok=(not bool(np.any(hit_fold))) and (lnorm_err < 1e-3), lnorm_err=lnorm_err,
                r=r, l=l, S=S, psi=psi, psi_max=float(np.max(psi)), r_bp=r_bp,
                theta_in=float(theta_r[0]), min_H=float(np.min(Hm_r)),
                locally_unstable=bool(np.isfinite(tc.psi_c) and (float(np.max(psi)) > tc.psi_c)), sol=sol)


def find_critical_tilts(a, hr0, tc, kerr_lt=True):
    """Smooth linear-seeded continuation in theta_0 in [0.25, 84] deg."""
    tc_lin = TorqueCurve(tc.psis, tc.Q1_arr, tc.Q2_arr, tc.Q3_arr, psi_c=tc.psi_c,
                         Hmin=tc.Hmin_arr, include_Q3=True, linear_only=True)
    r_lin = solve_kerr_global_warp(0.25, a=a, hr0=hr0, tc=tc_lin, kerr_lt=kerr_lt)
    sol_prev = r_lin['sol'] if r_lin['ok'] else None
    for th_seed in [0.25, 0.5, 1.0]:
        rs = solve_kerr_global_warp(th_seed, a=a, hr0=hr0, tc=tc, kerr_lt=kerr_lt, init_sol=sol_prev)
        if rs['ok']: sol_prev = rs['sol']
        else: break

    th_grid = [2, 4, 6, 8, 10, 12, 15, 18, 22, 26, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 84]
    th_inst = np.nan; th_fold = np.nan; th_shock = np.nan
    r_bp_10 = np.nan; psi_10 = np.nan; last_ok = 0.0; last_psi = 0.0
    for th in th_grid:
        rb = solve_kerr_global_warp(th, a=a, hr0=hr0, tc=tc, kerr_lt=kerr_lt, init_sol=sol_prev)
        if not rb['ok'] and sol_prev is not None:
            th_mid = 0.5*(last_ok + th) if last_ok > 0 else 0.5*th
            rm = solve_kerr_global_warp(th_mid, a=a, hr0=hr0, tc=tc, kerr_lt=kerr_lt, init_sol=sol_prev, n_mesh=180, max_nodes=1400)
            if rm['ok']:
                sol_prev = rm['sol']
                rb = solve_kerr_global_warp(th, a=a, hr0=hr0, tc=tc, kerr_lt=kerr_lt, init_sol=sol_prev, n_mesh=180, max_nodes=1400)
        if rb['ok']:
            sol_prev = rb['sol']
            if th == 10: r_bp_10, psi_10 = rb['r_bp'], rb['psi_max']
            if rb['locally_unstable'] and np.isnan(th_inst):
                if last_ok > 0 and np.isfinite(tc.psi_c) and rb['psi_max'] > last_psi:
                    th_inst = last_ok + np.clip((tc.psi_c - last_psi)/(rb['psi_max'] - last_psi), 0.0, 1.0)*(th - last_ok)
                else:
                    th_inst = float(th)
            if rb['min_H'] < 0.35 and np.isnan(th_shock): th_shock = float(th)
            last_ok, last_psi = float(th), rb['psi_max']
        else:
            th_fold = float(th); break
    return dict(th_inst=th_inst, th_fold=th_fold, th_shock=th_shock, r_bp_10=r_bp_10, psi_10=psi_10)


# ============================================================================
# SECTION 4: AVENUE B — EXACT 3D LAMBERTIAN RADIOSITY & AGN REPROCESSING ENGINE
# ============================================================================
def rodrigues_basis(l_vec):
    lx, ly, lz = l_vec
    if lz > -0.999999:
        c = 1.0 / (1.0 + lz)
        return np.array([1.0 - lx*lx*c, -lx*ly*c, -lx]), np.array([-lx*ly*c, 1.0 - ly*ly*c, -ly])
    return np.array([-1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])


def fibonacci_sphere(n_pts):
    idx = np.arange(n_pts, dtype=float) + 0.5
    phi = np.pi * (1.0 + np.sqrt(5.0)) * idx
    ct = 1.0 - 2.0 * idx / n_pts
    st = np.sqrt(np.maximum(1.0 - ct**2, 0.0))
    return np.column_stack([st*np.cos(phi), st*np.sin(phi), ct])


class WarpedDisk3D:
    """Exact two-sided piecewise-annular 3D relativistic NT disk with Lambertian self-irradiation."""
    def __init__(self, r_edges, l_rings, M_bh_msun=1e8, a=0.9375, edd_frac=0.05,
                 n_phi=28, gap_mask=None, shock_ring_idx=None):
        self.M_bh = M_bh_msun * MSUN_CGS; self.a = a
        self.r_g = G_CGS * self.M_bh / C_CGS**2
        self.r_isco = r_isco_kerr(a)
        self.eta_nt = float(1.0 - kerr_geodesic_funcs(self.r_isco, a)[1])
        self.L_edd = 4.0 * np.pi * G_CGS * self.M_bh * C_CGS / KAPPA_T
        self.L_bol_target = edd_frac * self.L_edd
        self.Mdot = self.L_bol_target / (self.eta_nt * C_CGS**2)
        self.r_edges = np.asarray(r_edges, float); self.Nr = len(r_edges) - 1
        self.r_mid = np.sqrt(self.r_edges[:-1]*self.r_edges[1:])
        self.l_rings = np.asarray(l_rings, float)
        self.l_rings /= np.linalg.norm(self.l_rings, axis=1, keepdims=True)
        self.gap_mask = np.zeros(self.Nr, dtype=bool) if gap_mask is None else np.asarray(gap_mask, bool)

        F_ring = np.zeros(self.Nr); L_one = np.zeros(self.Nr)
        scale_F = (self.Mdot * C_CGS**2) / (self.r_g**2)
        for k in range(self.Nr):
            r_sub = np.geomspace(self.r_edges[k], self.r_edges[k+1], 16)
            _, F_inf_sub, _ = novikov_thorne_flux_dimless(r_sub, a)
            L_dim = np.trapezoid(2.0*np.pi*r_sub*F_inf_sub, r_sub)
            F_ring[k] = scale_F * (L_dim / (np.pi*(self.r_edges[k+1]**2 - self.r_edges[k]**2)))
            L_one[k] = self.Mdot * C_CGS**2 * L_dim
        L_gap = 0.0
        for k in range(self.Nr):
            if self.gap_mask[k]:
                L_gap += L_one[k]; F_ring[k] = 0.0; L_one[k] = 0.0
        if shock_ring_idx is not None and L_gap > 0.0:
            a_sh = np.pi*(self.r_edges[shock_ring_idx+1]**2 - self.r_edges[shock_ring_idx]**2)*(self.r_g**2)
            F_ring[shock_ring_idx] += L_gap / a_sh; L_one[shock_ring_idx] += L_gap
        self.L_bol_disk = 2.0 * float(np.sum(L_one))

        phi_mid = (np.arange(n_phi) + 0.5) * (2.0*np.pi / n_phi)
        P_l, N_l, A_l, F_l, rid_l = [], [], [], [], []
        act_lo, act_hi, act_l, act_i = [], [], [], []
        for k in range(self.Nr):
            if self.gap_mask[k]: continue
            r0, r1 = self.r_edges[k], self.r_edges[k+1]; lk = self.l_rings[k]
            um, vm = rodrigues_basis(lk)
            act_lo.append(r0); act_hi.append(r1); act_l.append(lk); act_i.append(k)
            rc = (2.0/3.0)*(r1**3 - r0**3)/(r1**2 - r0**2)
            P_l.append(rc*(np.cos(phi_mid)[:, None]*um[None, :] + np.sin(phi_mid)[:, None]*vm[None, :]))
            N_l.append(np.broadcast_to(lk, (n_phi, 3)).copy())
            A_l.append(np.full(n_phi, np.pi*(r1**2 - r0**2)/n_phi))
            F_l.append(np.full(n_phi, F_ring[k]))
            rid_l.append(np.full(n_phi, k, dtype=int))
        self.P = np.vstack(P_l); self.N_top = np.vstack(N_l); self.A = np.concatenate(A_l)
        self.F_int = np.concatenate(F_l); self.ring_id = np.concatenate(rid_l); self.Np = len(self.A)
        self.act_r_lo = np.array(act_lo); self.act_r_hi = np.array(act_hi)
        self.act_l = np.array(act_l); self.act_idx = np.array(act_i, dtype=int)
        self.F_tot_top = self.F_int.copy(); self.F_tot_bot = self.F_int.copy()
        self.F_irr_top = np.zeros(self.Np); self.F_irr_bot = np.zeros(self.Np)

    def check_rays_occluded(self, P0, dirs, t_max, exclude_a=None, exclude_b=None, chunk=40000):
        M = len(P0); occ = np.zeros(M, dtype=bool)
        r_lo2 = self.act_r_lo**2; r_hi2 = self.act_r_hi**2; l_T = self.act_l.T
        for i0 in range(0, M, chunk):
            i1 = min(i0 + chunk, M)
            p, d, tm = P0[i0:i1], dirs[i0:i1], t_max[i0:i1]
            dl = d @ l_T; vd = np.abs(dl) > 1e-10
            t = np.where(vd, -(p @ l_T) / np.where(vd, dl, 1.0), -1.0)
            in_t = (t > 1e-4*np.minimum(tm, 1e3)[:, None]) & (t < np.where(np.isfinite(tm), tm*(1.0 - 1e-4), np.inf)[:, None])
            if exclude_a is not None: in_t &= (self.act_idx[None, :] != exclude_a[i0:i1][:, None])
            if exclude_b is not None: in_t &= (self.act_idx[None, :] != exclude_b[i0:i1][:, None])
            if not np.any(in_t): continue
            r2 = np.sum(p*p, axis=1)[:, None] + 2.0*t*np.sum(p*d, axis=1)[:, None] + t*t
            occ[i0:i1] = np.any(in_t & (r2 >= r_lo2[None, :]) & (r2 <= r_hi2[None, :]), axis=1)
        return occ

    def solve_self_irradiation(self, n_iter=8, wrong_2501_factor=False, r_emit_max=300.0):
        P, N, A, Np = self.P, self.N_top, self.A, self.Np
        src_idx = np.where(np.linalg.norm(P, axis=1) <= r_emit_max)[0]
        ia_l, ib_l, sa_l, sb_l, w_l = [], [], [], [], []
        for s0 in range(0, len(src_idx), 128):
            si = src_idx[s0:s0+128]
            diff = P[None, :, :] - P[si, None, :]
            d2 = np.sum(diff*diff, axis=2)
            valid = (d2 > 1e-12) & (self.ring_id[None, :] != self.ring_id[si, None])
            dist = np.sqrt(np.where(valid, d2, 1.0)); dh = diff / dist[:, :, None]
            ca = np.einsum('bik,bk->bi', dh, N[si]); cb = -np.einsum('bik,ik->bi', dh, N)
            vf_est = (np.abs(ca)*np.abs(cb) / (np.pi*np.maximum(d2, 1e-12))) * A[None, :]
            la, lb = np.where(valid & (np.abs(ca) > 1e-4) & (np.abs(cb) > 1e-4) & (vf_est > 1e-7))
            if len(la) == 0: continue
            ga, gb = si[la], lb
            occ = self.check_rays_occluded(P[ga], dh[la, lb], dist[la, lb], self.ring_id[ga], self.ring_id[gb])
            kp = ~occ
            if not np.any(kp): continue
            ga, gb = ga[kp], gb[kp]
            cav, cbv, rv = ca[la, lb][kp], cb[la, lb][kp], dist[la, lb][kp]
            geom = (np.abs(cav)*np.abs(cbv)) / (np.pi*rv*rv)
            if wrong_2501_factor: geom *= np.abs(np.sum(N[ga]*N[gb], axis=1))
            ia_l.append(ga); ib_l.append(gb)
            sa_l.append((cav < 0).astype(np.int8)); sb_l.append((cbv < 0).astype(np.int8))
            w_l.append(np.minimum(geom * A[ga], 0.5))
        if not ia_l: return
        fa = np.concatenate(sa_l).astype(int)*Np + np.concatenate(ia_l)
        fb = np.concatenate(sb_l).astype(int)*Np + np.concatenate(ib_l)
        wab = np.concatenate(w_l)
        Fint2 = np.concatenate([self.F_int, self.F_int]); Ftot2 = Fint2.copy()
        for _ in range(n_iter):
            Firr2 = np.zeros(2*Np); np.add.at(Firr2, fb, wab * Ftot2[fa])
            Fn = Fint2 + Firr2
            if np.max(np.abs(Fn - Ftot2)) / np.maximum(np.max(Fn), 1e-30) < 1e-6:
                Ftot2 = Fn; break
            Ftot2 = Fn
        self.F_tot_top, self.F_tot_bot = Ftot2[:Np], Ftot2[Np:]
        self.F_irr_top, self.F_irr_bot = self.F_tot_top - self.F_int, self.F_tot_bot - self.F_int

    def observe_directions(self, dirs, nu_grid=None):
        dirs = np.asarray(dirs, float); dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
        A_cm2 = self.A * (self.r_g**2)
        T_top = (np.maximum(self.F_tot_top, 0.0)/SIGMA_SB)**0.25
        T_bot = (np.maximum(self.F_tot_bot, 0.0)/SIGMA_SB)**0.25
        L_iso = np.zeros(len(dirs))
        nuLnu = np.zeros((len(dirs), len(nu_grid))) if nu_grid is not None else None
        if nu_grid is not None:
            nu = np.asarray(nu_grid, float)
            hnu_k = (H_PLANCK / K_BOLTZ) * nu
            pref = 4.0*np.pi*(2.0*H_PLANCK*nu**4 / C_CGS**2)
        inf_t = np.full(self.Np, np.inf)
        for s, ds in enumerate(dirs):
            cp = self.N_top @ ds; iv = np.where(np.abs(cp) > 1e-8)[0]
            if len(iv) == 0: continue
            occ = self.check_rays_occluded(self.P[iv], np.broadcast_to(ds, (len(iv), 3)), inf_t[:len(iv)], self.ring_id[iv])
            kp = iv[~occ]
            if len(kp) == 0: continue
            cpk = cp[kp]; it = cpk > 0
            Av = A_cm2[kp] * np.abs(cpk)
            L_iso[s] = 4.0 * float(np.sum(Av * np.where(it, self.F_tot_top[kp], self.F_tot_bot[kp])))
            if nu_grid is not None:
                Tv = np.where(it, T_top[kp], T_bot[kp]); pt = Tv > 10.0
                if np.any(pt):
                    x = np.clip(hnu_k[None, :] / Tv[pt, None], 1e-8, 700.0)
                    nuLnu[s] = pref * (Av[pt] @ (1.0 / np.expm1(x)))
        return L_iso, nuLnu

    def half_light_radius(self, d_obs, lams_A):
        d_obs = np.asarray(d_obs, float); d_obs /= np.linalg.norm(d_obs)
        A_cm2 = self.A*(self.r_g**2)
        Tt = (np.maximum(self.F_tot_top, 0.0)/SIGMA_SB)**0.25
        Tb = (np.maximum(self.F_tot_bot, 0.0)/SIGMA_SB)**0.25
        cp = self.N_top @ d_obs; iv = np.where(np.abs(cp) > 1e-8)[0]
        occ = self.check_rays_occluded(self.P[iv], np.broadcast_to(d_obs, (len(iv), 3)), np.full(len(iv), np.inf), self.ring_id[iv])
        kp = iv[~occ]; cpk = cp[kp]
        Tv = np.where(cpk > 0, Tt[kp], Tb[kp]); Av = A_cm2[kp]*np.abs(cpk)
        rv = np.linalg.norm(self.P[kp], axis=1); ord_i = np.argsort(rv)
        ro, To, Ao = rv[ord_i], Tv[ord_i], Av[ord_i]
        out = []
        for lam in lams_A:
            nu = C_CGS / (lam * 1e-8)
            x = np.clip((H_PLANCK*nu/K_BOLTZ)/np.maximum(To, 1.0), 1e-8, 700.0)
            cum = np.cumsum(Ao / np.expm1(x))
            out.append(float(np.interp(0.5*cum[-1], cum, ro)))
        return np.array(out)


def kerr_precession_period_yr(r_in, r_tear, M_bh_msun=1e8, a=0.9375):
    r = np.geomspace(r_in, r_tear, 400)
    _, _, L_dag, _, om_LT = kerr_geodesic_funcs(r, a)
    sig = r**(-0.5) * (1.0 - np.sqrt(r_in / r))
    om_p = np.trapezoid(sig*L_dag*om_LT*r, r) / np.trapezoid(sig*L_dag*r, r)
    t_g = G_CGS * (M_bh_msun * MSUN_CGS) / C_CGS**3
    return (2.0*np.pi / om_p) * t_g / (365.25 * 86400.0)


# ============================================================================
# MAIN VERIFICATION SUITE
# ============================================================================
def main():
    t0 = time.time()
    print("=" * 94)
    print("PC-7085 VERIFICATION SUITE: MAGNETIZED WARPED/TORN AGN DISKS (AVENUE A + AVENUE B)")
    print("=" * 94)

    # ------------------------------------------------------------------------
    # BLOCK 1: LITERATURE BENCHMARKS (PO18, OL13, DOGAN18/20, FS25, PT74)
    # ------------------------------------------------------------------------
    print("\n[BLOCK 1] Literature Benchmarks (Paris & Ogilvie 2018, Dogan+18/20, FS25, Page & Thorne 1974)")
    bas4 = build_sturm_liouville_basis(Nm=4)
    mu4 = bas4['mu']; slow_res = np.sqrt(5.0 / mu4); B_mri = np.sqrt(3.0 / mu4[0])
    c1_frac = float((bas4['d'][0]**2) / 1.0)  # sum_i d_i^2 = int rho0 z^2 dz = 1.0
    print(f"  PO18 Sturm-Liouville mu_1..4 = {np.round(mu4, 4)} (ref: [3.363, 22.30, 57.12, 107.8])")
    print(f"  PO18 slow resonances B_z'    = {np.round(slow_res, 4)} (ref: [1.22, 0.473, 0.296, 0.215])")
    print(f"  PO18 MRI limit B_max         = {B_mri:.4f} (ref: 0.944); ground-mode weight d_1^2 = {c1_frac*100:.2f}%")
    assert abs(mu4[0] - 3.3639) < 2e-3 and abs(B_mri - 0.9444) < 2e-3 and c1_frac > 0.94

    # Page & Thorne (1974) relativistic flux integral check
    max_pt_err = 0.0
    for a_v in [0.0, 0.5, 0.9, 0.9375, 0.998]:
        rin = r_isco_kerr(a_v)
        r_g_arr = np.geomspace(rin*1.0001, 1e6, 4000)
        _, F_inf, eta = novikov_thorne_flux_dimless(r_g_arr, a_v)
        eta_num = float(np.trapezoid(4.0*np.pi*r_g_arr*F_inf, r_g_arr))
        max_pt_err = max(max_pt_err, abs(eta_num/eta - 1.0))
    print(f"  Page & Thorne (1974) 4*pi*int(r F_inf dr)/eta_NT max rel err (a=0..0.998): {max_pt_err:.2e} (PASS)")
    assert max_pt_err < 5e-5

    # Dogan+2018 & Anisotropic MRI/PI (FS25) local breaking thresholds
    psis_d = np.concatenate([np.linspace(0.02, 0.8, 22), np.linspace(0.88, 3.2, 22)])
    aniso_curves = {}
    print("  Dogan+2018 / Anisotropic MRI+PI local thresholds (q=1.5):")
    for label, ah, axz, ayz in [
        ("Hydro iso alpha=0.01", 0.01, 0.01, 0.01),
        ("FS25 aniso (0.01, 0.0108, 0.0336)", 0.01, 0.0108, 0.0336),
        ("Hydro iso alpha=0.03", 0.03, 0.03, 0.03),
        ("Aniso (0.03, av=0.10)", 0.03, 0.10, 0.10),
        ("Hydro iso alpha=0.10", 0.10, 0.10, 0.10),
        ("Hydro iso alpha=0.30", 0.30, 0.30, 0.30),
    ]:
        q1s, q2s, q3s, hms = [], [], [], []
        prev = None
        for p in psis_d:
            r = solve_OL13_shoot(p, ah, alpha_xz=axz, alpha_yz=ayz, alpha_zz=axz, q=1.5, init=prev, rtol=1e-7, atol=1e-9)
            if r['ok']: prev = r['y0']
            q1s.append(r['Q1']); q2s.append(r['Q2']); q3s.append(r['Q3']); hms.append(r['Hmin'])
        q1s, q2s, q3s, hms = map(np.array, (q1s, q2s, q3s, hms))
        pc, ms = dogan_stability(psis_d, q1s, q2s, q3s, q=1.5)
        aniso_curves[label] = (psis_d, q1s, q2s, q3s, hms, pc, ms)
        print(f"    {label:35s} | Q2(0)={q2s[0]:6.2f} | psi_c={pc:6.3f} | max_Re(s)={ms:+6.3f}")
    assert abs(aniso_curves["Hydro iso alpha=0.01"][5] - 0.215) < 0.03
    assert abs(aniso_curves["Hydro iso alpha=0.03"][5] - 0.38) < 0.03
    assert abs(aniso_curves["Hydro iso alpha=0.10"][5] - 2.75) < 0.15
    assert np.isnan(aniso_curves["Hydro iso alpha=0.30"][5])

    # ------------------------------------------------------------------------
    # BLOCK 2: VISCOUS-RESISTIVE MAGNETIC DETUNING + 1D NONLINEAR MHD PDE CHECK
    # ------------------------------------------------------------------------
    print("\n[BLOCK 2] Viscous-Resistive Magnetic Detuning Theorem & Exact 1D Lagrangian MHD PDE Audit")
    kappa1 = float(bas4['K'][0, 0])
    beta_crit_003 = (5.0 * mu4[0] * np.sqrt(2.0/np.pi)) / (2.0 * kappa1 * 0.03)
    print(f"  Analytic ground-mode critical beta_z: beta_z,crit(alpha) = {(5*mu4[0]*np.sqrt(2/np.pi)/(2*kappa1)):.2f} / alpha  (={beta_crit_003:.1f} at alpha=0.03)")
    print("  Exact Chebyshev linear viscous-resistive MHD (alpha=0.03, q=1.5, Pm=1 vs eta=0):")
    for bz in [1e6, 1000, 300, 100, 30, 10, 3]:
        Bz = np.sqrt(np.sqrt(2.0/np.pi) / bz)
        q2_i, q3_i = solve_MHD_linear_cheb(Bz, 0.03, eta_m=0.0, q=1.5)
        q2_p, q3_p = solve_MHD_linear_cheb(Bz, 0.03, eta_m=0.03, q=1.5)
        print(f"    beta_z={bz:7.0f}: Q2(eta=0)={q2_i:6.3f}, Q3(eta=0)={q3_i:+7.3f} | Q2(Pm=1)={q2_p:6.3f}, Q3(Pm=1)={q3_p:+7.3f}")
    q2_hydro_chk, _ = solve_MHD_linear_cheb(0.0, 0.03, eta_m=0.0, q=1.5)
    q2_b30_chk, q3_b30_chk = solve_MHD_linear_cheb(np.sqrt(np.sqrt(2/np.pi)/30.0), 0.03, eta_m=0.03, q=1.5)
    assert abs(q2_hydro_chk - (1.0 + 7*0.03**2)/(0.03*(4 + 0.03**2))) < 1e-5
    assert q2_b30_chk < 0.30 and q3_b30_chk < -0.90

    # Exact 1D Lagrangian nonlinear PDE energy conservation W = -q*Q1 + psi^2*Q2 = D_visc + D_res
    Bz30 = np.sqrt(np.sqrt(2.0/np.pi) / 30.0)
    bas3 = build_sturm_liouville_basis(Nm=3)
    D_cache = {}
    print("  Exact 1D Lagrangian nonlinear MHD PDE vs Comoving-Gaussian Galerkin (beta_z=30, alpha=0.03, Pm=1):")
    X_pde = None; Y_gal = None
    for p_chk in [0.05, 0.15, 0.25]:
        rp = solve_MHD_1D_PDE(p_chk, Bz30, 0.03, eta_m=0.03, Nz=24, Nt=16, zh=3.5, init=X_pde)
        X_pde = rp['X']
        rg = solve_MHD_fourier(p_chk, Bz30, 0.03, eta_m=0.03, basis=bas3, Nt=24, init=Y_gal, D_cache=D_cache)
        Y_gal = rg['Y']
        print(f"    psi={p_chk:.2f} | PDE: Q1={rp['Q1']:+.5f} Q2={rp['Q2']:.5f} Q3={rp['Q3']:+.5f} (W-D={rp['err']:+.2e}, noB2={rp['err_noB2']:+.2e}) | Gal: Q1={rg['Q1']:+.5f} Q2={rg['Q2']:.5f} Q3={rg['Q3']:+.5f}")
        assert abs(rp['err']) < 2e-4
        assert abs(rp['err']) < abs(rp['err_noB2'])  # proves exact +i*psi*cos(tau)*B_x^2 Maxwell term in Q4!
        assert abs(rp['Q1'] - rg['Q1']) / abs(rp['Q1']) < 0.01 and abs(rp['Q3'] - rg['Q3']) / abs(rp['Q3']) < 0.02
    assert rp['Q2'] > 0.29  # coronal magnetosonic compression boosts Q2 with psi in exact 1D PDE!

    # ------------------------------------------------------------------------
    # BLOCK 3: NONLINEAR MAGNETIZED Q1, Q2, Q3 & KERR GR-MAGNETIC CROSSOVER
    # ------------------------------------------------------------------------
    print("\n[BLOCK 3] Nonlinear Magnetized (Q1, Q2, Q3), Local psi_c(alpha, beta_z), Pm Robustness & GR-Mag Crossover")
    psis = np.concatenate([np.linspace(0.02, 0.8, 22), np.linspace(0.88, 3.0, 22)])
    tcurves = {}
    for alp in [0.005, 0.01, 0.03, 0.10]:
        bz_list = [np.inf, 300, 100, 30] if alp == 0.005 else [np.inf, 1000, 300, 100, 30, 10, 3]
        print(f"  --- alpha = {alp:.3f}, q = 1.50, Pm = 1 ---")
        print(f"  {'beta_z':>7s} | {'Q2(0)':>6s} {'Q3(0)':>7s} | {'psi_Q1=0':>8s} {'psi_c':>6s} {'max_s':>7s} | {'Q1(2)':>7s} {'Q2(2)':>6s} {'Q3(2)':>7s} {'Hmin(2)':>7s}")
        for bz in bz_list:
            bstr = "inf" if np.isinf(bz) else f"{bz:.0f}"
            Bz = 0.0 if np.isinf(bz) else np.sqrt(np.sqrt(2.0/np.pi) / bz)
            Q1s, Q2s, Q3s, Hms = [], [], [], []
            prev = None; fail_s = 0
            Nt_c = 24 if (not np.isinf(bz) and bz <= 300) else 32
            for p in psis:
                if fail_s >= 3:
                    Q1s.append(np.nan); Q2s.append(np.nan); Q3s.append(np.nan); Hms.append(np.nan); continue
                if np.isinf(bz):
                    r = solve_OL13_shoot(p, alp, q=1.5, init=prev, rtol=1e-7, atol=1e-9)
                    if r['ok']: prev = r['y0']; fail_s = 0
                    else: fail_s += 1
                else:
                    r = solve_MHD_fourier(p, Bz, alp, eta_m=alp, q=1.5, basis=bas3, Nt=Nt_c, init=prev, D_cache=D_cache)
                    if not r['ok'] and prev is not None:
                        rm = solve_MHD_fourier(0.5*(p+psis[max(0,len(Q1s)-1)]), Bz, alp, eta_m=alp, q=1.5, basis=bas3, Nt=Nt_c, init=prev, D_cache=D_cache)
                        if rm['ok']: r = solve_MHD_fourier(p, Bz, alp, eta_m=alp, q=1.5, basis=bas3, Nt=Nt_c, init=rm['Y'], D_cache=D_cache)
                    if r['ok']: prev = r['Y']; fail_s = 0
                    else: fail_s += 1
                Q1s.append(r['Q1']); Q2s.append(r['Q2']); Q3s.append(r['Q3']); Hms.append(r['Hmin'])
            Q1s, Q2s, Q3s, Hms = map(np.array, (Q1s, Q2s, Q3s, Hms))
            pc, ms = dogan_stability(psis, Q1s, Q2s, Q3s, q=1.5)
            iq1 = np.where(np.isfinite(Q1s) & (Q1s > 0))[0]
            pq1 = float(psis[iq1[0]]) if len(iq1) > 0 else np.nan
            tcurves[(alp, bstr)] = TorqueCurve(psis, Q1s, Q2s, Q3s, psi_c=pc, Hmin=Hms, include_Q3=True)
            i2 = np.argmin(np.abs(psis - 2.0))
            print(f"  {bstr:>7s} | {Q2s[0]:6.2f} {Q3s[0]:+7.2f} | {pq1:8.3f} {pc:6.3f} {ms:+7.3f} | {Q1s[i2]:+7.4f} {Q2s[i2]:6.3f} {Q3s[i2]:+7.3f} {Hms[i2]:7.3f}")
    # Assert key physical trends: Q1 stays negative for beta_z<=30; psi_c increases strongly at low beta_z
    assert np.all(tcurves[(0.03, "30")].Q1_arr < 0) and tcurves[(0.03, "30")].psi_c > 0.60
    assert np.all(tcurves[(0.01, "30")].Q1_arr < 0) and tcurves[(0.01, "30")].psi_c > 0.60

    # Add anisotropic zero-net-flux curves from Block 1
    for tag, key_lbl in [("FS25_a001", "FS25 aniso (0.01, 0.0108, 0.0336)"), ("Aniso_a003", "Aniso (0.03, av=0.10)")]:
        p_d, q1_d, q2_d, q3_d, hm_d, pc_d, _ = aniso_curves[key_lbl]
        tcurves[(tag, "inf")] = TorqueCurve(p_d, q1_d, q2_d, q3_d, psi_c=pc_d, Hmin=hm_d, include_Q3=True)

    # Resistivity Pm robustness check (alpha=0.03, beta_z=30)
    print("  Resistivity (Pm) robustness check at alpha=0.03, beta_z=30:")
    pm_pcs = []
    for plab, eta_v in [("Ideal (eta=0)", 0.0), ("Pm=1 (eta=0.03)", 0.03), ("Pm=0.5 (eta=0.06)", 0.06)]:
        q1p, q2p, q3p = [], [], []; prev = None
        for p in psis[:32]:
            r = solve_MHD_fourier(p, Bz30, 0.03, eta_m=eta_v, q=1.5, basis=bas3, Nt=24, init=prev, D_cache=D_cache)
            if r['ok']: prev = r['Y']
            q1p.append(r['Q1']); q2p.append(r['Q2']); q3p.append(r['Q3'])
        q1p, q2p, q3p = map(np.array, (q1p, q2p, q3p))
        pc_p, ms_p = dogan_stability(psis[:32], q1p, q2p, q3p)
        pm_pcs.append(pc_p)
        print(f"    {plab:18s}: Q2(0)={q2p[0]:.4f}, Q3(0)={q3p[0]:+.4f}, psi_c={pc_p:.3f}, max_s={ms_p:+.4f}, max_Q1={np.max(q1p):+.5f}")
    assert max(pm_pcs) - min(pm_pcs) < 0.15

    # Kerr GR-Magnetic fast-mode resonance crossover radius r_res(a=0.9375, beta_z)
    print("  Kerr GR-Magnetic fast-mode resonance crossover r_res(a=0.9375, beta_z):")
    rs_scan = np.geomspace(r_isco_kerr(0.9375)*1.05, 5000.0, 20000)
    _, _, _, qe_scan, _ = kerr_geodesic_funcs(rs_scan, 0.9375)
    for bz in [10, 30, 100, 300]:
        lam1 = mu4[0] * np.sqrt(2.0/np.pi) / bz
        q_res = (3.0 + 2.0*lam1 - lam1**2) / (2.0*(1.0 - lam1))
        r_res = float(rs_scan[np.argmin(np.abs(qe_scan - q_res))])
        print(f"    beta_z={bz:3d} (lam1={lam1:.4f}): q_res={q_res:.4f}, r_res={r_res:6.2f} r_g")
    # Radial contrast at r=8 r_g (GRMHD zone) vs r=1000 r_g (AGN thin-disk zone) for alpha=0.03, beta_z=30
    for rv in [5.0, 8.0, 20.0, 200.0, 1000.0]:
        qv = float(kerr_geodesic_funcs(rv, 0.9375)[3])
        rm = solve_MHD_fourier(1e-3, Bz30, 0.03, eta_m=0.03, q=qv, basis=bas3, Nt=16, D_cache=D_cache)
        rh = solve_OL13_shoot(1e-3, 0.03, q=qv)
        print(f"    r={rv:6.1f} r_g (q_eff={qv:.4f}): MHD(b=30) Q2={rm['Q2']:5.3f}, Q3={rm['Q3']:+6.3f} | Hydro Q2={rh['Q2']:5.3f}, Q3={rh['Q3']:+6.3f}")

    # ------------------------------------------------------------------------
    # BLOCK 4: ANALYTICAL K_{1/3} PHASE THEOREM & GLOBAL KERR PHASE DIAGRAM
    # ------------------------------------------------------------------------
    print("\n[BLOCK 4] Analytical BP K_{1/3}(z) Phase Theorem & Global Nonlinear Kerr Phase Diagram (H/R=0.001..0.05)")
    # Verify exact K_{1/3} analytical linear BP solution (with Q3=0 and Q3=-2.5)
    alp_b = 0.1; q1_b = -1.5*alp_b; q2_b = (1.0 + 7.0*alp_b**2)/(alp_b*(4.0 + alp_b**2))
    pl = np.linspace(0.0, 3.0, 30)
    for q3_v in [0.0, -2.5]:
        tcl = TorqueCurve(pl, np.full_like(pl, q1_b), np.full_like(pl, q2_b), np.full_like(pl, q3_v), linear_only=True)
        rl = solve_kerr_global_warp(0.05, a=0.9, hr0=0.03, tc=tcl, kerr_lt=False, r_in=1e-4, r_out=5e5, eps_in=1e-5, n_mesh=320, tol=1e-9, max_nodes=2500)
        r_a = rl['r']; W_n = rl['l'][0] + 1j*rl['l'][1]
        z_a = (4.0/3.0)*np.sqrt(-1j*2.0*0.9/((q2_b + 1j*q3_v)*0.03**2))*(r_a**(-0.75))
        W_e = np.deg2rad(0.05)*(z_a**(1/3)*kv(1/3, z_a))/(z_a[-1]**(1/3)*kv(1/3, z_a[-1]))
        msk = (r_a > 1.0) & (r_a < 5e4)
        err_k = float(np.max(np.abs(W_n[msk] - W_e[msk])) / np.deg2rad(0.05))
        print(f"  Kerr BVP vs exact analytical K_{{1/3}}(z) (Q3={q3_v:+4.1f}): max rel err = {err_k:.3e}, |l|_err = {rl['lnorm_err']:.2e} (PASS)")
        assert err_k < 2e-3 and rl['lnorm_err'] < 1e-8

    # Exact universal linear peak warp ratio psi_max / theta_0 vs Q3/Q2
    fac = (3.0/4.0)*(2.0/gamma(1.0/3.0))*(2.0**(-1.0/3.0))
    sg = np.geomspace(1e-3, 30.0, 3000)
    ratios_out = []
    for rat in [-100.0, -4.0, -1.0, 0.0, +2.0, +10.0]:
        ph = np.sqrt(-1j / (1.0 + 1j*rat)); ph /= abs(ph)
        val = float(np.max(fac * np.abs(((sg*ph)**(4.0/3.0)) * kv(2.0/3.0, sg*ph))))
        ratios_out.append((rat, val))
    print("  Universal linear BP peak warp ratio max(psi)/theta_0 vs Q3/Q2: " + ", ".join(f"({r:+.0f}: {v:.4f})" for r, v in ratios_out))
    assert abs(ratios_out[0][1] - 0.2258) < 1e-3 and abs(ratios_out[3][1] - 0.2928) < 1e-3 and ratios_out[-1][1] > 2.5

    # Table A1: Global nonlinear AGN thin-disk phase diagram (H/R = 0.005, a = 0.9375)
    print("\n  TABLE A1: Global Nonlinear Kerr AGN Phase Diagram (H/R = 0.005, a = 0.9375)")
    print(f"  {'Model':>22s} | {'Q2(0)':>5s} {'Q3(0)':>6s} {'psi_c':>5s} | {'r_BP(10d)':>9s} {'psi(10d)':>8s} | {'th_inst':>7s} {'th_fold':>7s} {'th_crit':>7s} | {'Regime'}")
    a1_res = {}
    for key, lbl in [
        ((0.005, "inf"),       "Hydro a=0.005 (Bz=0)"),
        ((0.005, "300"),       "MHD a=0.005 b_z=300"),
        ((0.005, "100"),       "MHD a=0.005 b_z=100"),
        ((0.005, "30"),        "MHD a=0.005 b_z=30"),
        ((0.01, "inf"),        "Hydro a=0.01 (Bz=0)"),
        (("FS25_a001", "inf"), "Aniso FS25 a=0.01"),
        ((0.01, "1000"),       "MHD a=0.01 b_z=1000"),
        ((0.01, "300"),        "MHD a=0.01 b_z=300"),
        ((0.01, "100"),        "MHD a=0.01 b_z=100"),
        ((0.01, "30"),         "MHD a=0.01 b_z=30"),
        ((0.01, "10"),         "MHD a=0.01 b_z=10"),
        ((0.03, "inf"),        "Hydro a=0.03 (Bz=0)"),
        (("Aniso_a003", "inf"),"Aniso a=0.03 av=0.10"),
        ((0.03, "300"),        "MHD a=0.03 b_z=300"),
        ((0.03, "100"),        "MHD a=0.03 b_z=100"),
        ((0.03, "30"),         "MHD a=0.03 b_z=30"),
        ((0.03, "10"),         "MHD a=0.03 b_z=10"),
        ((0.10, "inf"),        "Hydro a=0.10 (Bz=0)"),
        ((0.10, "30"),         "MHD a=0.10 b_z=30"),
    ]:
        tc = tcurves[key]
        res = find_critical_tilts(a=0.9375, hr0=0.005, tc=tc, kerr_lt=True)
        cands = [x for x in [res['th_inst'], res['th_fold']] if np.isfinite(x)]
        th_c = min(cands) if cands else np.nan
        res['th_crit'] = th_c
        a1_res[lbl] = res
        verd = "SMALL-TILT TEAR" if (np.isfinite(th_c) and th_c <= 16.5) else (
               "MOD-TILT TEAR" if (np.isfinite(th_c) and th_c <= 45.0) else (
               "HIGH-TILT ONLY" if np.isfinite(th_c) else "CONNECTED ALL"))
        print(f"  {lbl:>22s} | {tc.Q2_0:5.2f} {tc.Q3_0:+6.2f} {tc.psi_c:5.3f} | {res['r_bp_10']:9.1f} {res['psi_10']:8.4f} | {res['th_inst']:7.1f} {res['th_fold']:7.1f} {th_c:7.1f} | {verd}")

    assert a1_res["Hydro a=0.005 (Bz=0)"]['th_crit'] <= 10.0
    assert np.isnan(a1_res["MHD a=0.005 b_z=30"]['th_crit'])
    assert a1_res["Hydro a=0.01 (Bz=0)"]['th_crit'] <= 15.0
    assert a1_res["Aniso FS25 a=0.01"]['th_crit'] <= 20.0
    assert np.isnan(a1_res["MHD a=0.01 b_z=30"]['th_crit'])
    assert 25.0 <= a1_res["Hydro a=0.03 (Bz=0)"]['th_crit'] <= 42.0
    assert np.isnan(a1_res["MHD a=0.03 b_z=30"]['th_crit'])

    # Table A2: H/R and spin scaling (H/R = 0.05 down to 0.001, a = 0.5, 0.9375, 0.99)
    print("\n  TABLE A2: H/R and Spin Scaling (H/R = 0.001..0.05; a = 0.50, 0.9375, 0.99)")
    print(f"  {'Regime':>22s} | {'a':>6s} {'H/R':>5s} | {'r_BP(10d)':>9s} {'psi(10d)':>8s} | {'th_inst':>7s} {'th_fold':>7s}")
    for key, rlab in [((0.03, "inf"), "Hydro/ZNF a=0.03"), ((0.03, "30"), "Poloidal a=0.03 b=30")]:
        tc = tcurves[key]
        for av, hrv in [(0.9375, 0.05), (0.9375, 0.015), (0.9375, 0.005), (0.9375, 0.001), (0.50, 0.005), (0.99, 0.005)]:
            res = find_critical_tilts(a=av, hr0=hrv, tc=tc, kerr_lt=True)
            print(f"  {rlab:>22s} | {av:6.4f} {hrv:5.3f} | {res['r_bp_10']:9.1f} {res['psi_10']:8.4f} | {res['th_inst']:7.1f} {res['th_fold']:7.1f}")

    # ------------------------------------------------------------------------
    # BLOCK 5, 6, 7: AVENUE B — FIXED-MDOT AGN EMISSION, VARIABILITY & REPROCESSING
    # ------------------------------------------------------------------------
    print("\n[BLOCK 5-7] Avenue B: Fixed-Mdot AGN 3D Radiosity, SEDs, Variability & BLR/Torus Reprocessing")
    M_bh = 1e8; a_b = 0.9375; edd = 0.05
    r_in_b = r_isco_kerr(a_b) * 1.001
    r_edges = np.geomspace(r_in_b, 2500.0, 49); Nr = len(r_edges) - 1
    r_mid = np.sqrt(r_edges[:-1]*r_edges[1:]); n_phi = 28
    sky_dirs = fibonacci_sphere(260)
    band_names = ["1500A", "2550A", "3000A", "g4770", "V5500", "r6231", "K2.2um"]
    band_lams = np.array([1500.0, 2550.0, 3000.0, 4770.0, 5500.0, 6231.0, 22000.0])
    nu_bands = C_CGS / (band_lams * 1e-8)
    nu_euv = np.geomspace(13.6*EV_ERG/H_PLANCK, 400.0*EV_ERG/H_PLANCK, 45)
    nu_all = np.concatenate([nu_bands, nu_euv]); n_b = len(nu_bands); ln_e = np.log(nu_euv)

    def analyze_disk(disk, l_out):
        lo = np.asarray(l_out, float); lo /= np.linalg.norm(lo)
        uo, vo = rodrigues_basis(lo)
        L_iso, nuL = disk.observe_directions(sky_dirs, nu_grid=nu_all)
        L_4pi = float(np.mean(L_iso))
        L_irr = float(np.sum(disk.A*disk.r_g**2*(disk.F_irr_top + disk.F_irr_bot))) / disk.L_bol_disk
        bands_4pi = np.mean(nuL[:, :n_b], axis=0)
        L_ion_4pi = float(np.mean(np.trapezoid(nuL[:, n_b:], ln_e, axis=1)))
        mu_s = np.abs(sky_dirs @ lo)
        ft30 = float(np.mean(L_iso*(mu_s <= np.sin(np.deg2rad(30.0))))) / L_4pi
        ft45 = float(np.mean(L_iso*(mu_s <= np.sin(np.deg2rad(45.0))))) / L_4pi

        # Equatorial BLR (|lat|<=15d symmetric) + Type-1 visible Upper BLR (lat in [+5, +20] deg)
        phi_b = np.linspace(0.0, 2.0*np.pi, 36, endpoint=False)
        lats_sym = np.deg2rad([-10.0, 0.0, 10.0]); ws = np.cos(lats_sym); ws /= np.sum(ws)
        dirs_sym = np.array([np.cos(la)*(np.cos(ph)*uo + np.sin(ph)*vo) + np.sin(la)*lo for ph in phi_b for la in lats_sym])
        _, nuL_sym = disk.observe_directions(dirs_sym, nu_grid=nu_euv)
        F_sym = np.trapezoid(nuL_sym, ln_e, axis=1).reshape(36, 3) @ ws
        L_ion_blr = float(np.sin(np.deg2rad(15.0)) * np.mean(F_sym))

        lats_up = np.deg2rad([5.0, 12.5, 20.0]); wu = np.cos(lats_up); wu /= np.sum(wu)
        dirs_up = np.array([np.cos(la)*(np.cos(ph)*uo + np.sin(ph)*vo) + np.sin(la)*lo for ph in phi_b for la in lats_up])
        _, nuL_up = disk.observe_directions(dirs_up, nu_grid=nu_euv)
        F_up = np.trapezoid(nuL_up, ln_e, axis=1).reshape(36, 3) @ wu
        dv_lin = float(abs(np.sum(F_up*np.exp(1j*phi_b))) / np.maximum(np.sum(F_up), 1e-30))
        dv_sq  = float(abs(np.sum(np.sqrt(np.maximum(F_up, 0.0))*np.exp(1j*phi_b))) / np.maximum(np.sum(np.sqrt(np.maximum(F_up, 0.0))), 1e-30))
        c2_up  = float(abs(np.sum(F_up*np.exp(2j*phi_b))) / np.maximum(np.sum(F_up), 1e-30))

        obs = {}
        for inc in [20.0, 45.0]:
            ir = np.deg2rad(inc); phs = np.linspace(0.0, 2.0*np.pi, 6, endpoint=False)
            do = np.array([np.sin(ir)*(np.cos(p)*uo + np.sin(p)*vo) + np.cos(ir)*lo for p in phs])
            _, nuL_o = disk.observe_directions(do, nu_grid=nu_all)
            Lio = np.trapezoid(nuL_o[:, n_b:], ln_e, axis=1)
            obs[inc] = dict(bands_avg=np.mean(nuL_o[:, :n_b], axis=0), bands_p0=nuL_o[0, :n_b],
                            L_ion_avg=float(np.mean(Lio)), L_ion_p0=float(Lio[0]))
        d_hl = np.sin(np.deg2rad(20.0))*uo + np.cos(np.deg2rad(20.0))*lo
        Rh = disk.half_light_radius(d_hl, [1500.0, 2550.0, 5100.0, 6231.0])
        return dict(L_disk=disk.L_bol_disk, cons_err=(L_4pi/disk.L_bol_disk - 1.0), L_irr=L_irr,
                    bands_4pi=bands_4pi, L_ion_4pi=L_ion_4pi, ft30=ft30, ft45=ft45,
                    L_ion_blr=L_ion_blr, dv_lin=dv_lin, dv_sq=dv_sq, c2_up=c2_up, obs=obs, R_half=Rh)

    # 1. Flat aligned disk
    d_flat = WarpedDisk3D(r_edges, np.tile([0.0, 0.0, 1.0], (Nr, 1)), M_bh_msun=M_bh, a=a_b, edd_frac=edd, n_phi=n_phi)
    d_flat.solve_self_irradiation()
    rf = analyze_disk(d_flat, [0, 0, 1])
    print(f"  [Flat Aligned]    L_disk={rf['L_disk']:.4e} erg/s, 4pi_err={rf['cons_err']*100:+.3f}%, f_tor30={rf['ft30']:.4f}, f_tor45={rf['ft45']:.4f}, R_1/2={np.round(rf['R_half'],1)} r_g")
    assert abs(rf['cons_err']) < 1e-3 and abs(rf['ft30'] - 0.25) < 5e-3 and abs(rf['ft45'] - 0.50) < 5e-3

    # 2. Connected nonlinear 3D BVP-solved warps (strictly equal Mdot!)
    warp_res = {}
    for wname, hr_w, alp_w, b_w, th_w in [
        ("Warp_Mag30_R266", 0.03, 0.03, "100", 30.0),
        ("Warp_Mag45_R399", 0.03, 0.03, "100", 45.0),
        ("Warp_Vis45_R973", 0.01, 0.10, "inf", 45.0),
    ]:
        tc_w = tcurves[(alp_w, b_w)]
        tc_wl = TorqueCurve(tc_w.psis, tc_w.Q1_arr, tc_w.Q2_arr, tc_w.Q3_arr, linear_only=True)
        rlw = solve_kerr_global_warp(0.5, a=a_b, hr0=hr_w, tc=tc_wl, kerr_lt=True)
        sp = rlw['sol']
        for th_s in np.linspace(5.0, th_w, max(2, int(th_w//10))):
            rw_s = solve_kerr_global_warp(th_s, a=a_b, hr0=hr_w, tc=tc_w, kerr_lt=True, init_sol=sp)
            if rw_s['ok']: sp = rw_s['sol']
        rw_f = solve_kerr_global_warp(th_w, a=a_b, hr0=hr_w, tc=tc_w, kerr_lt=True, init_sol=sp, n_mesh=160, tol=1e-5)
        assert rw_f['ok']
        lw = rw_f['sol'].sol(np.clip(np.log(r_mid), rw_f['sol'].x[0], rw_f['sol'].x[-1]))[0:3].T
        lw /= np.linalg.norm(lw, axis=1, keepdims=True)
        dw = WarpedDisk3D(r_edges, lw, M_bh_msun=M_bh, a=a_b, edd_frac=edd, n_phi=n_phi)
        dw.solve_self_irradiation()
        rw = analyze_disk(dw, lw[-1])
        warp_res[wname] = (rw, rw_f['r_bp'])
        print(f"  [{wname:15s}] r_BP={rw_f['r_bp']:6.1f} r_g, L_irr={rw['L_irr']*100:4.2f}%, 4pi_err={rw['cons_err']*100:+.3f}%, f_tor30={rw['ft30']:.4f}, L_BLR/flat={rw['L_ion_blr']/rf['L_ion_blr']:.3f}")
        assert abs(rw['cons_err']) < 5e-3

    # 3. Torn disks over 8 precession phases + 2501.14629 kernel energy-violation audit
    torn_res = {}
    gammas = np.linspace(0.0, 2.0*np.pi, 8, endpoint=False)
    for tname, th_t, R_tear in [("Torn_45_R20", 45.0, 20.0), ("Torn_65_R20", 65.0, 20.0), ("Torn_45_R60", 45.0, 60.0)]:
        thr = np.deg2rad(th_t); lo_t = np.array([np.sin(thr), 0.0, np.cos(thr)])
        prs = []
        for gi in gammas:
            lt = np.zeros((Nr, 3)); gap = np.zeros(Nr, bool)
            li_v = np.array([np.sin(thr)*np.cos(gi), np.sin(thr)*np.sin(gi), np.cos(thr)])
            sh_i = None
            for k in range(Nr):
                if r_mid[k] < R_tear: lt[k] = li_v; sh_i = k
                elif r_mid[k] < 1.15*R_tear: gap[k] = True; lt[k] = lo_t
                else: lt[k] = lo_t
            dt = WarpedDisk3D(r_edges, lt, M_bh_msun=M_bh, a=a_b, edd_frac=edd, n_phi=n_phi, gap_mask=gap, shock_ring_idx=sh_i)
            dt.solve_self_irradiation(wrong_2501_factor=False)
            pr = analyze_disk(dt, lo_t)
            assert abs(pr['cons_err']) < 5e-3
            prs.append(pr)
            if tname == "Torn_45_R20" and abs(gi - np.pi) < 1e-6:
                dt_bad = WarpedDisk3D(r_edges, lt, M_bh_msun=M_bh, a=a_b, edd_frac=edd, n_phi=n_phi, gap_mask=gap, shock_ring_idx=sh_i)
                dt_bad.solve_self_irradiation(wrong_2501_factor=True)
                Lb_bad, _ = dt_bad.observe_directions(sky_dirs)
                err_2501 = float(np.mean(Lb_bad)/dt_bad.L_bol_disk - 1.0)
                print(f"  [2501.14629 Audit] Torn_45_R20 (90d mutual): EXACT err={pr['cons_err']*100:+.3f}% vs |n_a.n_b| kernel err={err_2501*100:+.3f}% (PASS)")
                assert abs(err_2501) > 0.08
        P_yr = kerr_precession_period_yr(r_in_b, R_tear, M_bh_msun=M_bh, a=a_b)
        torn_res[tname] = (prs, P_yr)
        print(f"  [{tname:15s}] P_LT={P_yr:5.2f} yr, <L_irr>={np.mean([p['L_irr'] for p in prs])*100:5.2f}%, max|4pi_err|={max(abs(p['cons_err']) for p in prs)*100:.3f}%, max_dv/vK={max(p['dv_lin'] for p in prs):.3f}(lin)/{max(p['dv_sq'] for p in prs):.3f}(sqrt)")

    # Print Tables B1, B2, B3, B4 cleanly!
    print("\n  TABLE B1: Continuum SED Ratios vs Flat Aligned at Equal Mdot (4pi-avg & Type-1 i_obs=20 deg)")
    hdr = f"  {'Geometry':>18s} | {'L_ion':>6s} " + " ".join(f"{bn:>6s}" for bn in band_names)
    print("  [4pi Sky-Averaged]")
    print(hdr)
    for wn, (rw, _) in warp_res.items():
        print(f"  {wn:>18s} | {rw['L_ion_4pi']/rf['L_ion_4pi']:6.3f} " + " ".join(f"{x:6.3f}" for x in rw['bands_4pi']/rf['bands_4pi']))
    for tn, (prs, _) in torn_res.items():
        print(f"  {tn+' (avg)':>18s} | {np.mean([p['L_ion_4pi'] for p in prs])/rf['L_ion_4pi']:6.3f} " + " ".join(f"{x:6.3f}" for x in np.mean([p['bands_4pi'] for p in prs], axis=0)/rf['bands_4pi']))
        print(f"  {tn+' (180d)':>18s} | {prs[4]['L_ion_4pi']/rf['L_ion_4pi']:6.3f} " + " ".join(f"{x:6.3f}" for x in prs[4]['bands_4pi']/rf['bands_4pi']))
    print("  [Type-1 Observer i_obs = 20 deg from outer-disk pole]")
    print(hdr)
    for wn, (rw, _) in warp_res.items():
        print(f"  {wn:>18s} | {rw['obs'][20.0]['L_ion_avg']/rf['obs'][20.0]['L_ion_avg']:6.3f} " + " ".join(f"{x:6.3f}" for x in rw['obs'][20.0]['bands_avg']/rf['obs'][20.0]['bands_avg']))
    for tn, (prs, _) in torn_res.items():
        print(f"  {tn+' (avg)':>18s} | {np.mean([p['obs'][20.0]['L_ion_avg'] for p in prs])/rf['obs'][20.0]['L_ion_avg']:6.3f} " + " ".join(f"{x:6.3f}" for x in np.mean([p['obs'][20.0]['bands_avg'] for p in prs], axis=0)/rf['obs'][20.0]['bands_avg']))

    print("\n  TABLE B2: Half-Light Radius Inflation R_{1/2}(lambda) / R_{1/2,flat} (i_obs=20 deg)")
    print(f"  {'Geometry':>18s} | {'1500A':>7s} {'2550A':>7s} {'5100A':>7s} {'6231A':>7s}")
    for wn, (rw, _) in warp_res.items():
        rr = rw['R_half']/rf['R_half']; print(f"  {wn:>18s} | {rr[0]:7.3f} {rr[1]:7.3f} {rr[2]:7.3f} {rr[3]:7.3f}")
    for tn, (prs, _) in torn_res.items():
        rr = np.mean([p['R_half'] for p in prs], axis=0)/rf['R_half']
        print(f"  {tn+' (avg)':>18s} | {rr[0]:7.3f} {rr[1]:7.3f} {rr[2]:7.3f} {rr[3]:7.3f}")

    print("\n  TABLE B3: Precession Variability (Fixed Mdot) & Jensen Duty-Cycle Hardening (<Mdot>=Mdot_0)")
    print(f"  {'Torn Model':>14s} {'i_obs':>5s} | {'rms_EUV':>7s} {'mx/mn_E':>7s} | {'rms_FUV':>7s} {'rms_V':>7s} {'rms_K':>7s} | {'lag(V-EUV) deg':>14s}")
    for tn, (prs, _) in torn_res.items():
        for inc in [20.0, 45.0]:
            le = np.array([p['obs'][inc]['L_ion_p0'] for p in prs])
            lf = np.array([p['obs'][inc]['bands_p0'][1] for p in prs])
            lv = np.array([p['obs'][inc]['bands_p0'][4] for p in prs])
            lk = np.array([p['obs'][inc]['bands_p0'][6] for p in prs])
            rms = lambda arr: float(np.std(arr)/np.maximum(np.mean(arr), 1e-30))
            lag = float((np.rad2deg(np.angle(np.sum(lv*np.exp(-1j*gammas))) - np.angle(np.sum(le*np.exp(-1j*gammas)))) + 180.0)%360.0 - 180.0)
            print(f"  {tn:>14s} {inc:5.1f} | {rms(le):7.3f} {np.max(le)/np.maximum(np.min(le),1e-30):7.2f} | {rms(lf):7.3f} {rms(lv):7.3f} {rms(lk):7.3f} | {lag:+14.1f}")
            if inc == 20.0:
                assert abs(abs(lag) - 180.0) < 5.0  # exact 180-deg anti-correlated EUV-Optical precession lag!

    # Jensen duty-cycle hardening check (f_hi=3.5 at 20%, f_lo=0.375 at 80% -> <Mdot>=Mdot_0 strictly!)
    duty, f_hi = 0.20, 3.5; f_lo = (1.0 - duty*f_hi)/(1.0 - duty)
    r_ej = np.geomspace(r_in_b, 2500.0, 55); lf_j = np.tile([0.0, 0.0, 1.0], (54, 1))
    d0 = WarpedDisk3D(r_ej, lf_j, M_bh_msun=M_bh, a=a_b, edd_frac=edd, n_phi=12)
    dh = WarpedDisk3D(r_ej, lf_j, M_bh_msun=M_bh, a=a_b, edd_frac=edd*f_hi, n_phi=12)
    dl = WarpedDisk3D(r_ej, lf_j, M_bh_msun=M_bh, a=a_b, edd_frac=edd*f_lo, n_phi=12)
    df = np.array([[0.0, 0.0, 1.0]])
    Lb0, S0 = d0.observe_directions(df, nu_grid=nu_all)
    Lbh, Sh = dh.observe_directions(df, nu_grid=nu_all)
    Lbl, Sl = dl.observe_directions(df, nu_grid=nu_all)
    S_avg = duty*Sh[0] + (1.0-duty)*Sl[0]
    Lbol_j = float((duty*Lbh[0] + (1.0-duty)*Lbl[0])/Lb0[0])
    Lion_j = float(np.trapezoid(S_avg[n_b:], ln_e) / np.trapezoid(S0[0, n_b:], ln_e))
    m50 = (H_PLANCK*nu_euv/EV_ERG) >= 50.0
    L50_j = float(np.trapezoid(S_avg[n_b:][m50], ln_e[m50]) / np.trapezoid(S0[0, n_b:][m50], ln_e[m50]))
    V_j = float(S_avg[4]/S0[0, 4])
    print(f"  [Jensen Duty-Cycle <Mdot>=Mdot_0]: L_bol/flat={Lbol_j:.6f}, L_ion/flat={Lion_j:.4f} (+{(Lion_j-1)*100:.1f}%), L(>50eV)/flat={L50_j:.4f} (+{(L50_j-1)*100:.1f}%), V5500/flat={V_j:.4f} ({(V_j-1)*100:+.1f}%)")
    assert abs(Lbol_j - 1.0) < 1e-6 and Lion_j > 1.05 and L50_j > 1.9 and V_j < 0.90

    print("\n  TABLE B4: Surrounding Gas Reprocessing — Dusty Torus L_IR/L_bol & BLR Ionizing Mismatch / Velocity Rocking")
    print(f"  {'Geometry':>18s} | {'f_tor30':>7s} {'xFlat':>6s} | {'f_tor45':>7s} {'xFlat':>6s} | {'L_BLR/f':>7s} {'EW_b20':>7s} | {'dv_lin':>6s} {'dv_sq':>6s} {'C2_m2':>6s}")
    print(f"  {'Flat Aligned':>18s} | {rf['ft30']:7.4f} {1.0:6.3f} | {rf['ft45']:7.4f} {1.0:6.3f} | {1.0:7.3f} {1.0:7.3f} | {0.0:6.3f} {0.0:6.3f} {0.0:6.3f}")
    for wn, (rw, _) in warp_res.items():
        br = rw['L_ion_blr']/rf['L_ion_blr']; o20 = rw['obs'][20.0]['L_ion_avg']/rf['obs'][20.0]['L_ion_avg']
        print(f"  {wn:>18s} | {rw['ft30']:7.4f} {rw['ft30']/rf['ft30']:6.3f} | {rw['ft45']:7.4f} {rw['ft45']/rf['ft45']:6.3f} | {br:7.3f} {br/o20:7.3f} | {rw['dv_lin']:6.3f} {rw['dv_sq']:6.3f} {rw['c2_up']:6.3f}")
    for tn, (prs, _) in torn_res.items():
        ft3 = np.mean([p['ft30'] for p in prs]); ft4 = np.mean([p['ft45'] for p in prs])
        br = np.mean([p['L_ion_blr'] for p in prs])/rf['L_ion_blr']
        o20 = np.mean([p['obs'][20.0]['L_ion_avg'] for p in prs])/rf['obs'][20.0]['L_ion_avg']
        print(f"  {tn+' (avg)':>18s} | {ft3:7.4f} {ft3/rf['ft30']:6.3f} | {ft4:7.4f} {ft4/rf['ft45']:6.3f} | {br:7.3f} {br/o20:7.3f} | {max(p['dv_lin'] for p in prs):6.3f} {max(p['dv_sq'] for p in prs):6.3f} {max(p['c2_up'] for p in prs):6.3f}")
        p4 = prs[4]; br4 = p4['L_ion_blr']/rf['L_ion_blr']; o20_4 = p4['obs'][20.0]['L_ion_avg']/rf['obs'][20.0]['L_ion_avg']
        print(f"  {tn+' (180d)':>18s} | {p4['ft30']:7.4f} {p4['ft30']/rf['ft30']:6.3f} | {p4['ft45']:7.4f} {p4['ft45']/rf['ft45']:6.3f} | {br4:7.3f} {br4/o20_4:7.3f} | {p4['dv_lin']:6.3f} {p4['dv_sq']:6.3f} {p4['c2_up']:6.3f}")

    assert max(p['dv_lin'] for p in torn_res['Torn_45_R20'][0]) > 0.25
    assert warp_res['Warp_Mag45_R399'][0]['ft30'] / rf['ft30'] > 1.65

    print("\n" + "=" * 94)
    print(f"ALL VERIFICATION ASSERTIONS PASSED (elapsed: {time.time() - t0:.1f}s)")
    print("=" * 94)


if __name__ == "__main__":
    main()
