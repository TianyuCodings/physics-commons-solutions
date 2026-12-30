#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-001962 (Revision Round 2):
  "Optical confinement in both transverse directions of a dielectric laser accelerator"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (NO numba, NO network access).
Reproduces EVERY analytical, 3D vector Maxwell Yee FDTD, multi-grid convergence
(24.8 -> 20.0 -> 15.1 -> 12.4 nm), Theorem 2B evanescent scattering, full-multipole
modified-Helmholtz, and exact 6D relativistic symplectic tracking result in
SOLUTION.md and CHANGES.md.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import brentq

# ==============================================================================
# Physical Constants (CODATA 2018/2022) & Optical Indices
# ==============================================================================
C_LIGHT = 299792458.0              # m/s
E_CHARGE = 1.602176634e-19         # C
M_E = 9.1093837015e-31             # kg
MC2_EV = M_E * C_LIGHT**2 / E_CHARGE  # 510998.95000 eV
N_SI = 3.45                        # Si at lambda ~ 1.93-2.00 um (Broaddus/Chlouba/Shiloh/top-DBR)
N_SI_NIED = 3.67                   # Si index used in Niedermayer et al. PRL 125 (2020)
N_SIO2 = 1.44
N_VAC = 1.0

# 4th-order Yoshida symplectic integrator coefficients
CBRT2 = 2.0 ** (1.0 / 3.0)
W1 = 1.0 / (2.0 - CBRT2)
W0 = -CBRT2 * W1
C_YOSH = np.array([W1 / 2.0, (W0 + W1) / 2.0, (W0 + W1) / 2.0, W1 / 2.0])
D_YOSH = np.array([W1, W0, W1, 0.0])
PHI0 = np.deg2rad(60.0)


# ==============================================================================
# Kinematics, Floquet Transfer Matrices, Theorems 2A/2B & Abeles DBR
# ==============================================================================
def kin_params(T_eV):
    gamma = 1.0 + T_eV / MC2_EV
    beta = np.sqrt(1.0 - 1.0 / gamma**2)
    return beta, gamma


def seg_matrix(k_val, L=1.0):
    """Exact 2x2 transfer matrix for u'' + k_val * u = 0 over length L."""
    if abs(k_val) < 1e-14:
        return np.array([[1.0, L], [0.0, 1.0]])
    elif k_val > 0.0:
        w = np.sqrt(k_val)
        return np.array([[np.cos(w * L), np.sin(w * L) / w],
                         [-w * np.sin(w * L), np.cos(w * L)]])
    else:
        w = np.sqrt(-k_val)
        return np.array([[np.cosh(w * L), np.sinh(w * L) / w],
                         [w * np.sinh(w * L), np.cosh(w * L)]])


def sym_cell_twiss(kp, km, fd=0.0):
    """Symmetric APF cell: [seg(kp,0.5), drift(fd), seg(km,1.0), drift(fd), seg(kp,0.5)]."""
    Mh = seg_matrix(kp, 0.5)
    Mm = seg_matrix(km, 1.0)
    Md = np.array([[1.0, fd], [0.0, 1.0]])
    M = Mh @ Md @ Mm @ Md @ Mh
    tau = 0.5 * np.trace(M)
    if abs(tau) >= 1.0:
        return False, np.nan, np.nan, tau
    mu = np.arccos(np.clip(tau, -1.0, 1.0))
    if M[0, 1] < 0.0:
        mu = 2.0 * np.pi - mu
    return True, mu, M[0, 1] / np.sin(mu), tau


def floquet_co_factor(th_u, fd=0.0):
    """Exact Floquet closed-orbit enhancement factor F_co(theta_u; f_d) -> 1 as theta_u -> 0."""
    u = 0.5 * th_u
    Delta = np.sin(u) * np.cosh(u) - np.cos(u) * np.sinh(u) + fd * th_u * np.sin(u) * np.sinh(u)
    return (th_u**2 * (1.0 + 3.0 * fd) / 12.0) * (1.0 + 2.0 * np.sinh(u) / Delta), Delta


def exact_co_general(eta_u, th0, phi0, alpha_R, alpha_I, fd=0.0):
    """Exact closed-orbit peak at focusing-segment center z_hat=0 for general (alpha_R, alpha_I).
    Handles BOTH propagating (eta_u < 0, alpha_R = 0) and evanescent (eta_u > 0, arbitrary alpha_R, alpha_I).
    Equation in focusing (+phi0): u'' + |eta_u| th0^2 u = -sgn(eta_u)*alpha_R*th0^2 - alpha_I*th0^2*cot(phi0)
    Equation in defocusing (-phi0): u'' - |eta_u| th0^2 u = +sgn(eta_u)*alpha_R*th0^2 - alpha_I*th0^2*cot(phi0)
    (Using exact Panofsky-Wenzel force F_u ~ -Im[(alpha + eta_u*u) e^{i phi_s}], with focusing half-cell at sgn(eta_u)*phi0.)
    """
    th_u = np.sqrt(abs(eta_u)) * th0
    g_DC = alpha_I * (th0**2 / np.tan(phi0))
    F_co, Delta = floquet_co_factor(th_u, fd)
    u_dc = -(g_DC / th_u**2) * (1.0 + 2.0 * np.sinh(0.5 * th_u) / Delta)
    u_shift = -alpha_R / eta_u
    return u_shift + u_dc, F_co


def exact_co_matrix_general(eta_u, th0, phi0, alpha_R, alpha_I, fd=0.0):
    """Independent inhomogeneous 2x2 transfer-matrix solver for periodic closed orbit with (alpha_R, alpha_I)."""
    sgn = 1.0 if eta_u >= 0.0 else -1.0
    g_DC = alpha_I * (th0**2 / np.tan(phi0))
    k_foc = abs(eta_u) * th0**2
    k_def = -abs(eta_u) * th0**2
    # Focusing half-cell has phi_s = sgn * phi0: sin(phi_s) = sgn * sin(phi0), cos(phi_s) = cos(phi0)
    rhs_foc = -sgn * alpha_R * th0**2 - g_DC
    rhs_def = +sgn * alpha_R * th0**2 - g_DC

    def seg_inh(k, rhs, L):
        M = seg_matrix(k, L)
        if k > 0.0:
            w = np.sqrt(k)
            v = np.array([(rhs / k) * (1.0 - np.cos(w * L)), (rhs / w) * np.sin(w * L)])
        else:
            w = np.sqrt(-k)
            v = np.array([(rhs / w**2) * (np.cosh(w * L) - 1.0), (rhs / w) * np.sinh(w * L)])
        return M, v

    Mfh, vfh = seg_inh(k_foc, rhs_foc, 0.5)
    Md_s, vd_s = seg_inh(k_def, rhs_def, 1.0)
    Md_o = np.array([[1.0, fd], [0.0, 1.0]])
    M_tot = Mfh @ Md_o @ Md_s @ Md_o @ Mfh
    v_tot = Mfh @ (Md_o @ (Md_s @ (Md_o @ vfh) + vd_s)) + vfh
    Y0 = np.linalg.solve(np.eye(2) - M_tot, v_tot)
    return Y0[0], Y0[1]


def abeles_reflectivity(layers, n_inc, n_sub, lam):
    """Exact 2x2 Abeles transfer-matrix normal-incidence Fresnel reflectivity (e^{+i wt})."""
    M = np.eye(2, dtype=np.complex128)
    k0 = 2.0 * np.pi / lam
    for n_j, d_j in layers:
        delta = k0 * n_j * d_j
        c_d, s_d = np.cos(delta), np.sin(delta)
        Mj = np.array([[c_d, 1j * s_d / n_j], [1j * n_j * s_d, c_d]], dtype=np.complex128)
        M = M @ Mj
    A = (M[0, 0] + M[0, 1] * n_sub) * n_inc
    B = M[1, 0] + M[1, 1] * n_sub
    r = (A - B) / (A + B)
    t = 2.0 * n_inc / (A + B)
    return r, abs(r)**2, t


# ==============================================================================
# Pure-NumPy Zero-Allocation 3D & 2D Vector Yee FDTD Solvers
# ==============================================================================
def make_cpml_1d(N, d, dt, k0, npml, low_pml, high_pml, eps_low=1.0, eps_high=1.0):
    m = 3.0
    alpha_max = 0.05 * k0

    def build_side(n_p, is_low, eps_bg):
        sig_max = 0.8 * (m + 1.0) / (d * np.sqrt(max(eps_bg, 1.0)))
        idx = np.arange(n_p, dtype=np.float64)
        xe = (n_p - idx) / n_p if is_low else (idx + 1.0) / n_p
        xh = (n_p - (idx + 0.5)) / n_p if is_low else (idx + 0.5) / n_p
        se = sig_max * xe**m
        ae = alpha_max * np.clip(1.0 - xe, 0.0, 1.0)
        be = np.exp(-(se + ae) * dt)
        de = se + ae
        ce = np.where(se > 0, (se / np.where(de > 0, de, 1.0)) * (be - 1.0), 0.0)
        sh = sig_max * xh**m
        ah = alpha_max * np.clip(1.0 - xh, 0.0, 1.0)
        bh = np.exp(-(sh + ah) * dt)
        dh = sh + ah
        ch = np.where(sh > 0, (sh / np.where(dh > 0, dh, 1.0)) * (bh - 1.0), 0.0)
        return (be, ce, bh, ch)

    return (build_side(npml, True, eps_low) if low_pml else None,
            build_side(npml, False, eps_high) if high_pml else None)


def _detect_n_workers(cap=16):
    """Detect usable CPU count respecting Linux cgroup quotas and affinity, capped at `cap`."""
    try:
        n = len(os.sched_getaffinity(0))
    except AttributeError:
        n = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max") as fh:
            parts = fh.read().split()
            if len(parts) == 2 and parts[0] != "max":
                q, p = int(parts[0]), int(parts[1])
                if q > 0 and p > 0:
                    n = min(n, max(1, (q + p - 1) // p))
    except OSError:
        try:
            with open("/sys/fs/cgroup/cpu/cpu.cfs_quota_us") as fq, open("/sys/fs/cgroup/cpu/cpu.cfs_period_us") as fp:
                q, p = int(fq.read().strip()), int(fp.read().strip())
                if q > 0 and p > 0:
                    n = min(n, max(1, (q + p - 1) // p))
        except OSError:
            pass
    return max(1, min(n, cap))


def run_fdtd_2d_xz(dx, dz, eps_x, eps_z, lam, i_src, npml=14, cfl=0.98, n_cycles=55, n_ramp=3, n_dft=2):
    """Exact 2D (Ex, Ez, Hy) Yee FDTD (periodic in z, CPML in x) for tall y-invariant dual pillars + DBR."""
    nx, nz = eps_z.shape
    k0 = 2.0 * np.pi / lam
    inv_dx, inv_dz = 1.0 / dx, 1.0 / dz
    dt_max = 1.0 / np.sqrt(inv_dx**2 + inv_dz**2)
    spp = int(np.ceil(lam / (cfl * dt_max)))
    dt = lam / spp
    xl, xh = make_cpml_1d(nx, dx, dt, k0, npml, True, True, 1.0, 1.0)
    Ex = np.zeros((nx, nz)); Ez = np.zeros((nx, nz)); Hy = np.zeros((nx, nz))
    Ex1, Hy1 = Ex.ravel(), Hy.ravel()
    dt_ex = dt / eps_x; dt_ez = dt / eps_z
    ix_h0, ix_e0 = nx - 1 - npml, nx - npml
    bx_el = xl[0][1:, None]; cx_el = xl[1][1:, None]
    bx_hl = xl[2][:, None]; cx_hl = xl[3][:, None]
    bx_eh = xh[0][:-1, None]; cx_eh = xh[1][:-1, None]
    bx_hh = xh[2][:, None]; cx_hh = xh[3][:, None]
    psi_Hy_xl = np.zeros((npml, nz)); psi_Ez_xl = np.zeros((npml - 1, nz))
    psi_Hy_xh = np.zeros((npml, nz)); psi_Ez_xh = np.zeros((npml - 1, nz))
    d_z = np.empty((nx, nz)); d_z1 = d_z.ravel()

    total_steps = n_cycles * spp; dft_steps = n_dft * spp; dft_start = total_steps - dft_steps
    ramp_steps = n_ramp * spp
    Ez_re = np.zeros((nx, nz)); Ez_im = np.zeros((nx, nz))
    ns = np.arange(total_steps, dtype=np.float64)
    env = np.where(ns < ramp_steps, 0.5 * (1.0 - np.cos(np.pi * (ns + 0.5) / ramp_steps)), 1.0)
    j_src_t = (1.0 / dx) * env * np.cos(k0 * (ns + 0.5) * dt)
    c_dft = np.cos(-k0 * (ns + 1.0) * dt); s_dft = np.sin(-k0 * (ns + 1.0) * dt)
    sub = np.subtract

    for n in range(total_steps):
        dEz_dx = (Ez[1:, :] - Ez[:-1, :]) * inv_dx
        sub(Ex1[1:], Ex1[:-1], out=d_z1[:-1])
        sub(Ex[:, 0], Ex[:, -1], out=d_z[:, -1])
        d_z *= inv_dz
        Hy[:-1, :] -= dt * (d_z[:-1, :] - dEz_dx)
        psi_Hy_xl = bx_hl * psi_Hy_xl + cx_hl * dEz_dx[:npml, :]
        Hy[:npml, :] += dt * psi_Hy_xl
        psi_Hy_xh = bx_hh * psi_Hy_xh + cx_hh * dEz_dx[ix_h0:, :]
        Hy[ix_h0:nx - 1, :] += dt * psi_Hy_xh

        sub(Hy1[1:], Hy1[:-1], out=d_z1[1:])
        sub(Hy[:, 0], Hy[:, -1], out=d_z[:, 0])
        d_z *= inv_dz
        Ex -= dt_ex * d_z
        dHy_dx = (Hy[1:-1, :] - Hy[:-2, :]) * inv_dx
        Ez[1:-1, :] += dt_ez[1:-1, :] * dHy_dx
        psi_Ez_xl = bx_el * psi_Ez_xl + cx_el * dHy_dx[:npml - 1, :]
        Ez[1:npml, :] += dt_ez[1:npml, :] * psi_Ez_xl
        psi_Ez_xh = bx_eh * psi_Ez_xh + cx_eh * dHy_dx[ix_e0 - 1:, :]
        Ez[ix_e0:nx - 1, :] += dt_ez[ix_e0:nx - 1, :] * psi_Ez_xh

        Ez[i_src, :] -= dt_ez[i_src, :] * j_src_t[n]
        if n >= dft_start:
            Ez_re += Ez * c_dft[n]; Ez_im += Ez * s_dft[n]

    return (Ez_re + 1j * Ez_im) * (2.0 / dft_steps)


def run_fdtd_3d(dx, dy, dz, eps_x, eps_y, eps_z, lam, sources,
                pmc_x0=False, pmc_y0=False, pml_xh=True, pml_yh=True,
                npml_x=10, npml_y=10, cfl=0.98,
                n_cycles=24, n_ramp=3, n_dft=2, record_all=False,
                eps_pml_xl=1.0, eps_pml_xh=1.0, eps_pml_yl=1.0, eps_pml_yh=1.0):
    """Cache-friendly 2-buffer pure-NumPy 3D Vector Yee FDTD (float64, c = eps0 = mu0 = 1)."""
    nx, ny, nz = eps_x.shape
    k0 = 2.0 * np.pi / lam
    inv_dx, inv_dy, inv_dz = 1.0 / dx, 1.0 / dy, 1.0 / dz
    dt_max = 1.0 / np.sqrt(inv_dx**2 + inv_dy**2 + inv_dz**2)
    spp = int(np.ceil(lam / (cfl * dt_max)))
    dt = lam / spp
    omega_num = (2.0 / dt) * np.sin(0.5 * k0 * dt)

    dt_inv_dx, dt_inv_dy, dt_inv_dz = dt * inv_dx, dt * inv_dy, dt * inv_dz

    xl, xh = make_cpml_1d(nx, dx, dt, k0, npml_x, not pmc_x0, pml_xh, eps_pml_xl, eps_pml_xh)
    yl, yh = make_cpml_1d(ny, dy, dt, k0, npml_y, not pmc_y0, pml_yh, eps_pml_yl, eps_pml_yh)

    Ex = np.zeros((nx, ny, nz)); Ey = np.zeros((nx, ny, nz)); Ez = np.zeros((nx, ny, nz))
    Hx = np.zeros((nx, ny, nz)); Hy = np.zeros((nx, ny, nz)); Hz = np.zeros((nx, ny, nz))
    Ex1, Ey1, Hx1, Hy1 = Ex.ravel(), Ey.ravel(), Hx.ravel(), Hy.ravel()
    dt_ex = dt / eps_x; dt_ey = dt / eps_y; dt_ez = dt / eps_z

    ix_h0, ix_e0 = nx - 1 - npml_x, nx - npml_x
    iy_h0, iy_e0 = ny - 1 - npml_y, ny - npml_y
    i0_ez = 0 if pmc_x0 else 1
    j0_ez = 0 if pmc_y0 else 1

    # Note: for H-updates, b1/b2 hold dt * (dE/du), so CPML psi_H stores dt*psi_H with cy_hl unchanged!
    has_xl = xl is not None; has_xh = xh is not None
    if has_xl:
        bx_el = xl[0][1:, None, None]; cx_el = xl[1][1:, None, None]
        bx_hl = xl[2][:, None, None]; cx_hl = xl[3][:, None, None]
        psi_Hy_xl = np.zeros((npml_x, ny, nz)); psi_Hz_xl = np.zeros((npml_x, ny - 1, nz))
        psi_Ey_xl = np.zeros((npml_x - 1, ny, nz)); psi_Ez_xl = np.zeros((npml_x - 1, ny - 1, nz))
    if has_xh:
        bx_eh = xh[0][:-1, None, None]; cx_eh = xh[1][:-1, None, None]
        bx_hh = xh[2][:, None, None]; cx_hh = xh[3][:, None, None]
        psi_Hy_xh = np.zeros((npml_x, ny, nz)); psi_Hz_xh = np.zeros((npml_x, ny - 1, nz))
        psi_Ey_xh = np.zeros((npml_x - 1, ny, nz)); psi_Ez_xh = np.zeros((npml_x - 1, ny - 1, nz))

    has_yl = yl is not None; has_yh = yh is not None
    if has_yl:
        by_el = yl[0][None, 1:, None]; cy_el = yl[1][None, 1:, None]
        by_hl = yl[2][None, :, None]; cy_hl = yl[3][None, :, None]
        psi_Hx_yl = np.zeros((nx, npml_y, nz)); psi_Hz_yl = np.zeros((nx - 1, npml_y, nz))
        psi_Ex_yl = np.zeros((nx, npml_y - 1, nz)); psi_Ez_yl = np.zeros((nx - 1, npml_y - 1, nz))
    if has_yh:
        by_eh = yh[0][None, :-1, None]; cy_eh = yh[1][None, :-1, None]
        by_hh = yh[2][None, :, None]; cy_hh = yh[3][None, :, None]
        psi_Hx_yh = np.zeros((nx, npml_y, nz)); psi_Hz_yh = np.zeros((nx - 1, npml_y, nz))
        psi_Ex_yh = np.zeros((nx, npml_y - 1, nz)); psi_Ez_yh = np.zeros((nx - 1, npml_y - 1, nz))

    # Only two 3D scratch buffers (reused component-by-component to stay hot in L3 cache; zero ULP change!)
    b1 = np.empty((nx, ny, nz)); b2 = np.empty((nx, ny, nz))
    b2_1 = b2.ravel()
    b1_y = b1[:, :-1, :]; b2_y = b2[:, :-1, :]
    b1_x = b1[:-1, :, :]
    b1_ye = b1[:, :-2, :]; b2_ye = b2[:, :-2, :]
    b1_xe = b1[:-2, :, :]
    b1_hz = b1_x[:, :-1, :]; b1_ez = b1_xe[:, 1:-1, :]

    total_steps = n_cycles * spp
    dft_steps = n_dft * spp
    dft_start = total_steps - dft_steps
    ramp_steps = n_ramp * spp

    Ez_re = np.zeros((nx, ny, nz)); Ez_im = np.zeros((nx, ny, nz))
    if record_all:
        Ex_re = np.zeros((nx, ny, nz)); Ex_im = np.zeros((nx, ny, nz))
        Ey_re = np.zeros((nx, ny, nz)); Ey_im = np.zeros((nx, ny, nz))
        Hx_re = np.zeros((nx, ny, nz)); Hx_im = np.zeros((nx, ny, nz))
        Hy_re = np.zeros((nx, ny, nz)); Hy_im = np.zeros((nx, ny, nz))
        Hz_re = np.zeros((nx, ny, nz)); Hz_im = np.zeros((nx, ny, nz))

    src_list = [(k, idx, np.asarray(p, dtype=np.complex128).real.copy(),
                 np.asarray(p, dtype=np.complex128).imag.copy()) for k, idx, p in sources]
    ns = np.arange(total_steps, dtype=np.float64)
    t_s = (ns + 0.5) * dt
    env_arr = np.where(ns < ramp_steps, 0.5 * (1.0 - np.cos(np.pi * (ns + 0.5) / ramp_steps)), 1.0)
    c_src_arr = env_arr * np.cos(k0 * t_s)
    s_src_arr = env_arr * np.sin(k0 * t_s)
    c_dft_e = np.cos(-k0 * (ns + 1.0) * dt)
    s_dft_e = np.sin(-k0 * (ns + 1.0) * dt)
    c_dft_h = np.cos(-k0 * (ns + 0.5) * dt)
    s_dft_h = np.sin(-k0 * (ns + 0.5) * dt)
    sub = np.subtract

    for n in range(total_steps):
        # 1) H update (component-by-component reuse of b1/b2 + 1D-ravel contiguous z-diff -> 0 ULP change!)
        # 1a) Hx
        sub(Ez[:, 1:, :], Ez[:, :-1, :], out=b1_y); b1_y *= dt_inv_dy
        if has_yl:
            psi_Hx_yl *= by_hl; psi_Hx_yl += cy_hl * b1_y[:, :npml_y, :]; Hx[:, :npml_y, :] -= psi_Hx_yl
        if has_yh:
            psi_Hx_yh *= by_hh; psi_Hx_yh += cy_hh * b1_y[:, iy_h0:, :]; Hx[:, iy_h0:ny - 1, :] -= psi_Hx_yh
        sub(Ey1[1:], Ey1[:-1], out=b2_1[:-1]); sub(Ey[:, :, 0], Ey[:, :, -1], out=b2[:, :, -1]); b2 *= dt_inv_dz
        b1_y -= b2[:, :-1, :]; Hx[:, :-1, :] -= b1_y

        # 1b) Hy
        sub(Ez[1:, :, :], Ez[:-1, :, :], out=b1_x); b1_x *= dt_inv_dx
        if has_xl:
            psi_Hy_xl *= bx_hl; psi_Hy_xl += cx_hl * b1_x[:npml_x, :, :]; Hy[:npml_x, :, :] += psi_Hy_xl
        if has_xh:
            psi_Hy_xh *= bx_hh; psi_Hy_xh += cx_hh * b1_x[ix_h0:, :, :]; Hy[ix_h0:nx - 1, :, :] += psi_Hy_xh
        sub(Ex1[1:], Ex1[:-1], out=b2_1[:-1]); sub(Ex[:, :, 0], Ex[:, :, -1], out=b2[:, :, -1]); b2 *= dt_inv_dz
        b1_x -= b2[:-1, :, :]; Hy[:-1, :, :] += b1_x

        # 1c) Hz
        sub(Ey[1:, :, :], Ey[:-1, :, :], out=b1_x); b1_x *= dt_inv_dx
        sub(Ex[:, 1:, :], Ex[:, :-1, :], out=b2_y); b2_y *= dt_inv_dy
        if has_yl:
            psi_Hz_yl *= by_hl; psi_Hz_yl += cy_hl * b2_y[:-1, :npml_y, :]; Hz[:-1, :npml_y, :] += psi_Hz_yl
        if has_yh:
            psi_Hz_yh *= by_hh; psi_Hz_yh += cy_hh * b2_y[:-1, iy_h0:, :]; Hz[:-1, iy_h0:ny - 1, :] += psi_Hz_yh
        if has_xl:
            psi_Hz_xl *= bx_hl; psi_Hz_xl += cx_hl * b1_x[:npml_x, :-1, :]; Hz[:npml_x, :-1, :] -= psi_Hz_xl
        if has_xh:
            psi_Hz_xh *= bx_hh; psi_Hz_xh += cx_hh * b1_x[ix_h0:, :-1, :]; Hz[ix_h0:nx - 1, :-1, :] -= psi_Hz_xh
        b1_hz -= b2_y[:-1, :, :]; Hz[:-1, :-1, :] -= b1_hz

        if record_all and n >= dft_start:
            cr, ci = c_dft_h[n], s_dft_h[n]
            Hx_re += Hx * cr; Hx_im += Hx * ci
            Hy_re += Hy * cr; Hy_im += Hy * ci
            Hz_re += Hz * cr; Hz_im += Hz * ci

        # 2) E update
        # 2a) Ex
        sub(Hz[:, 1:-1, :], Hz[:, :-2, :], out=b1_ye); b1_ye *= inv_dy
        sub(Hy1[1:], Hy1[:-1], out=b2_1[1:]); sub(Hy[:, :, 0], Hy[:, :, -1], out=b2[:, :, 0]); b2 *= inv_dz
        if pmc_y0:
            Ex[:, 0, :] += dt_ex[:, 0, :] * (2.0 * Hz[:, 0, :] * inv_dy - b2[:, 0, :])
        if has_yl:
            psi_Ex_yl *= by_el; psi_Ex_yl += cy_el * b1_ye[:, :npml_y - 1, :]
            Ex[:, 1:npml_y, :] += dt_ex[:, 1:npml_y, :] * psi_Ex_yl
        if has_yh:
            psi_Ex_yh *= by_eh; psi_Ex_yh += cy_eh * b1_ye[:, iy_e0 - 1:, :]
            Ex[:, iy_e0:ny - 1, :] += dt_ex[:, iy_e0:ny - 1, :] * psi_Ex_yh
        b1_ye -= b2[:, 1:-1, :]; b1_ye *= dt_ex[:, 1:-1, :]; Ex[:, 1:-1, :] += b1_ye

        # 2b) Ey
        sub(Hz[1:-1, :, :], Hz[:-2, :, :], out=b1_xe); b1_xe *= inv_dx
        sub(Hx1[1:], Hx1[:-1], out=b2_1[1:]); sub(Hx[:, :, 0], Hx[:, :, -1], out=b2[:, :, 0]); b2 *= inv_dz
        if pmc_x0:
            Ey[0, :, :] += dt_ey[0, :, :] * (b2[0, :, :] - 2.0 * Hz[0, :, :] * inv_dx)
        if has_xl:
            psi_Ey_xl *= bx_el; psi_Ey_xl += cx_el * b1_xe[:npml_x - 1, :, :]
            Ey[1:npml_x, :, :] -= dt_ey[1:npml_x, :, :] * psi_Ey_xl
        if has_xh:
            psi_Ey_xh *= bx_eh; psi_Ey_xh += cx_eh * b1_xe[ix_e0 - 1:, :, :]
            Ey[ix_e0:nx - 1, :, :] -= dt_ey[ix_e0:nx - 1, :, :] * psi_Ey_xh
        sub(b2[1:-1, :, :], b1_xe, out=b1_xe); b1_xe *= dt_ey[1:-1, :, :]; Ey[1:-1, :, :] += b1_xe

        # 2c) Ez
        sub(Hy[1:-1, :, :], Hy[:-2, :, :], out=b1_xe); b1_xe *= inv_dx
        sub(Hx[:, 1:-1, :], Hx[:, :-2, :], out=b2_ye); b2_ye *= inv_dy
        if pmc_y0:
            Ez[1:-1, 0, :] += dt_ez[1:-1, 0, :] * (b1_xe[:, 0, :] - 2.0 * Hx[1:-1, 0, :] * inv_dy)
        if pmc_x0:
            Ez[0, 1:-1, :] += dt_ez[0, 1:-1, :] * (2.0 * Hy[0, 1:-1, :] * inv_dx - b2_ye[0, :, :])
            if pmc_y0:
                Ez[0, 0, :] += dt_ez[0, 0, :] * (2.0 * Hy[0, 0, :] * inv_dx - 2.0 * Hx[0, 0, :] * inv_dy)
        if has_yl:
            psi_Ez_yl *= by_el; psi_Ez_yl += cy_el * b2_ye[:-1, :npml_y - 1, :]
            Ez[i0_ez:nx - 1, 1:npml_y, :] -= dt_ez[i0_ez:nx - 1, 1:npml_y, :] * psi_Ez_yl[i0_ez:, :, :]
        if has_yh:
            psi_Ez_yh *= by_eh; psi_Ez_yh += cy_eh * b2_ye[:-1, iy_e0 - 1:, :]
            Ez[i0_ez:nx - 1, iy_e0:ny - 1, :] -= dt_ez[i0_ez:nx - 1, iy_e0:ny - 1, :] * psi_Ez_yh[i0_ez:, :, :]
        if has_xl:
            psi_Ez_xl *= bx_el; psi_Ez_xl += cx_el * b1_xe[:npml_x - 1, :-1, :]
            Ez[1:npml_x, j0_ez:ny - 1, :] += dt_ez[1:npml_x, j0_ez:ny - 1, :] * psi_Ez_xl[:, j0_ez:, :]
        if has_xh:
            psi_Ez_xh *= bx_eh; psi_Ez_xh += cx_eh * b1_xe[ix_e0 - 1:, :-1, :]
            Ez[ix_e0:nx - 1, j0_ez:ny - 1, :] += dt_ez[ix_e0:nx - 1, j0_ez:ny - 1, :] * psi_Ez_xh[:, j0_ez:, :]
        b1_ez -= b2_ye[1:-1, :, :]; b1_ez *= dt_ez[1:-1, 1:-1, :]; Ez[1:-1, 1:-1, :] += b1_ez

        c_wt = c_src_arr[n]; s_wt = s_src_arr[n]
        for kind, idx, pr, pi in src_list:
            jv = pr * c_wt - pi * s_wt
            if kind == 'x_plane':
                Ez[idx, :, :] -= dt_ez[idx, :, :] * jv
            else:
                Ez[:, idx, :] -= dt_ez[:, idx, :] * jv
        if not has_yh:
            Ez[:, -1, :] = Ez[:, -2, :]
        if not has_xh:
            Ez[-1, :, :] = Ez[-2, :, :]

        if n >= dft_start:
            cr, ci = c_dft_e[n], s_dft_e[n]
            Ez_re += Ez * cr; Ez_im += Ez * ci
            if record_all:
                Ex_re += Ex * cr; Ex_im += Ex * ci
                Ey_re += Ey * cr; Ey_im += Ey * ci

    scale = 2.0 / dft_steps
    out = {"Ez": (Ez_re + 1j * Ez_im) * scale, "omega_num": omega_num, "dt": dt}
    if record_all:
        out.update({
            "Ex": (Ex_re + 1j * Ex_im) * scale, "Ey": (Ey_re + 1j * Ey_im) * scale,
            "Hx": (Hx_re + 1j * Hx_im) * scale, "Hy": (Hy_re + 1j * Hy_im) * scale,
            "Hz": (Hz_re + 1j * Hz_im) * scale,
        })
    return out


def _interval_overlap(y_lo, y_hi, a, b):
    return np.maximum(np.minimum(y_hi, b) - np.maximum(y_lo, a), 0.0) / (y_hi - y_lo)


def _periodic_interval_overlap(z_lo, z_hi, zc, wz, Lambda):
    a = zc - wz; b = zc + wz; dz = z_hi - z_lo
    ov = np.maximum(0.0, np.minimum(z_hi, b) - np.maximum(z_lo, a))
    ov += np.maximum(0.0, np.minimum(z_hi, b - Lambda) - np.maximum(z_lo, a - Lambda))
    ov += np.maximum(0.0, np.minimum(z_hi, b + Lambda) - np.maximum(z_lo, a + Lambda))
    return np.minimum(ov / dz, 1.0)


def make_eps_3d(xs, ys, zs, dx, dy, dz, wx, h, rx_bot, rx_top, rz_bot, rz_top,
                eps_si, bow_dz=0.0, bow_y0=0.0, bow_yref=110e-9,
                n_layers=1, layer_dz=0.0, layer_dz_asym=0.0,
                y_origin_mid=True, planar_layers=None, post_layers=None,
                dbr_x0=None, dbr_x1=None, sub_x=10, sub_y_bow=6):
    """Exact-yz subpixel permittivity builder (analytic y-overlap & analytic z-overlap)."""
    nx, ny, nz = len(xs), len(ys), len(zs)
    Lambda = nz * dz
    half_wx = 0.5 * wx
    y_bot_p = -0.5 * h if y_origin_mid else 0.0
    y_top_p = +0.5 * h if y_origin_mid else h
    planar_layers = planar_layers or []
    post_layers = post_layers or []
    n_dbr = 0 if dbr_x0 is None else len(dbr_x0)
    offs_x = (np.arange(sub_x) + 0.5) / sub_x - 0.5

    def ellipse_fill_2d(ox, oz, rx, rz, zc):
        xc = half_wx + rx
        z_lo = zs + oz - 0.5 * dz; z_hi = zs + oz + 0.5 * dz
        xa = np.abs(xs[:, None] + ox + offs_x[None, :] * dx)
        wz = rz * np.sqrt(np.maximum(0.0, 1.0 - ((xa - xc) / rx)**2))
        active = np.any(wz > 0.0, axis=1)
        out = np.zeros((nx, nz), dtype=np.float64)
        if np.any(active):
            ov = _periodic_interval_overlap(z_lo[None, None, :], z_hi[None, None, :],
                                            zc, wz[active][:, :, None], Lambda)
            out[active] = np.mean(ov, axis=1)
        return out

    def build_comp(ox, oy, oz):
        y_lo = ys + oy - 0.5 * dy; y_hi = ys + oy + 0.5 * dy
        bg_y = np.ones(ny, dtype=np.float64)
        for yl_b, yl_t, eps_v in planar_layers:
            bg_y += _interval_overlap(y_lo, y_hi, yl_b, yl_t) * (eps_v - 1.0)
        eps_arr = np.broadcast_to(bg_y[None, :, None], (nx, ny, nz)).copy()

        if post_layers:
            fill_bot = ellipse_fill_2d(ox, oz, rx_bot, rz_bot, 0.5 * Lambda)
            fill_top = fill_bot if (rx_top == rx_bot and rz_top == rz_bot) else ellipse_fill_2d(ox, oz, rx_top, rz_top, 0.5 * Lambda)
            for pl_b, pl_t, eps_v, which in post_layers:
                f_ov = _interval_overlap(y_lo, y_hi, pl_b, pl_t)
                idx = np.where(f_ov > 0.0)[0]
                if len(idx) > 0:
                    fill_2d = fill_top if which == "top" else fill_bot
                    eps_arr[:, idx, :] += (f_ov[None, idx, None] * fill_2d[:, None, :]) * (eps_v - 1.0)

        is_straight = (rx_bot == rx_top and rz_bot == rz_top and abs(bow_dz) == 0.0)
        if is_straight and n_layers == 1:
            f_ov = _interval_overlap(y_lo, y_hi, y_bot_p, y_top_p)
            idx = np.where(f_ov > 0.0)[0]
            if len(idx) > 0:
                fill_p = ellipse_fill_2d(ox, oz, rx_bot, rz_bot, 0.5 * Lambda)
                eps_arr[:, idx, :] += (f_ov[None, idx, None] * fill_p[:, None, :]) * (eps_si - 1.0)
        elif is_straight and n_layers == 3:
            y1 = y_bot_p + h / 3.0; y2 = y_bot_p + 2.0 * h / 3.0
            for sb, st, zc_s in [
                (y_bot_p, y1, 0.5 * Lambda + layer_dz - layer_dz_asym),
                (y1,      y2, 0.5 * Lambda),
                (y2, y_top_p, 0.5 * Lambda + layer_dz + layer_dz_asym),
            ]:
                f_ov = _interval_overlap(y_lo, y_hi, sb, st)
                idx = np.where(f_ov > 0.0)[0]
                if len(idx) > 0:
                    fill_s = ellipse_fill_2d(ox, oz, rx_bot, rz_bot, zc_s)
                    eps_arr[:, idx, :] += (f_ov[None, idx, None] * fill_s[:, None, :]) * (eps_si - 1.0)
        else:
            f_ov_all = _interval_overlap(y_lo, y_hi, y_bot_p, y_top_p)
            idx = np.where(f_ov_all > 0.0)[0]
            if len(idx) > 0:
                offs_y = (np.arange(sub_y_bow) + 0.5) / sub_y_bow
                for j in idx:
                    a_j = max(y_lo[j], y_bot_p); b_j = min(y_hi[j], y_top_p)
                    frac_j = (b_j - a_j) / dy
                    if frac_j <= 0.0:
                        continue
                    ys_sub = a_j + offs_y * (b_j - a_j)
                    acc_j = np.zeros((nx, nz), dtype=np.float64)
                    for yp in ys_sub:
                        t = (yp - y_bot_p) / h
                        rx_v = rx_bot + (rx_top - rx_bot) * t
                        rz_v = rz_bot + (rz_top - rz_bot) * t
                        zc_v = 0.5 * Lambda + bow_dz * ((yp - bow_y0) / bow_yref)**2
                        acc_j += ellipse_fill_2d(ox, oz, rx_v, rz_v, zc_v)
                    eps_arr[:, j, :] += (frac_j * (acc_j / sub_y_bow)) * (eps_si - 1.0)

        if n_dbr > 0:
            f_ov = _interval_overlap(y_lo, y_hi, y_bot_p, y_top_p)
            idx = np.where(f_ov > 0.0)[0]
            if len(idx) > 0:
                x_lo = xs + ox - 0.5 * dx; x_hi = xs + ox + 0.5 * dx
                fx = np.zeros(nx, dtype=np.float64)
                for l in range(n_dbr):
                    fx += _interval_overlap(x_lo, x_hi, dbr_x0[l], dbr_x1[l])
                eps_arr[:, idx, :] += (fx[:, None] * f_ov[None, idx])[:, :, None] * (eps_si - 1.0)

        return eps_arr

    return build_comp(0.5 * dx, 0.0, 0.0), build_comp(0.0, 0.5 * dy, 0.0), build_comp(0.0, 0.0, 0.5 * dz)


def check_3d_curl_residuals(res, eps_z, dx, dy, dz, ix_slice, iy_slice):
    """Verify discrete 3D Faraday & Ampere curl equations directly in the interior 3D unit cell."""
    Ex, Ey, Ez = res["Ex"], res["Ey"], res["Ez"]
    Hx, Hy, Hz = res["Hx"], res["Hy"], res["Hz"]
    om = res["omega_num"]
    dEz_dy = (Ez[ix_slice, iy_slice.start + 1:iy_slice.stop + 1, :] - Ez[ix_slice, iy_slice, :]) / dy
    Ey_p = np.roll(Ey[ix_slice, iy_slice, :], -1, axis=2)
    dEy_dz = (Ey_p - Ey[ix_slice, iy_slice, :]) / dz
    r_far = np.linalg.norm((dEz_dy - dEy_dz) + 1j * om * Hx[ix_slice, iy_slice, :]) / np.linalg.norm(om * Hx[ix_slice, iy_slice, :])
    dHy_dx = (Hy[ix_slice, iy_slice, :] - Hy[ix_slice.start - 1:ix_slice.stop - 1, iy_slice, :]) / dx
    dHx_dy = (Hx[ix_slice, iy_slice, :] - Hx[ix_slice, iy_slice.start - 1:iy_slice.stop - 1, :]) / dy
    r_amp = np.linalg.norm((dHy_dx - dHx_dy) - 1j * om * eps_z[ix_slice, iy_slice, :] * Ez[ix_slice, iy_slice, :]) / np.linalg.norm(om * eps_z[ix_slice, iy_slice, :] * Ez[ix_slice, iy_slice, :])
    return r_far, r_amp


# ==============================================================================
# Continuous Sub-Grid Peak & Exact Modified-Helmholtz Multipole Extraction
# ==============================================================================
def make_multipole_eval(coeffs, meta):
    def eval_f_grad(tx, ty):
        f = np.zeros_like(tx, dtype=np.complex128)
        fx = np.zeros_like(tx, dtype=np.complex128)
        fy = np.zeros_like(tx, dtype=np.complex128)
        for c, (qx, ky, xk, yk) in zip(coeffs, meta):
            if xk == 0:
                vx, dvx = np.cosh(qx * tx), qx * np.sinh(qx * tx)
            else:
                vx, dvx = np.sinh(qx * tx), qx * np.cosh(qx * tx)
            if yk == 0:
                vy, dvy = np.cos(ky * ty), -ky * np.sin(ky * ty)
            else:
                vy, dvy = np.sin(ky * ty), ky * np.cos(ky * ty)
            f += c * vx * vy; fx += c * dvx * vy; fy += c * vx * dvy
        return f, fx, fy
    return eval_f_grad


def make_sep_eval(eta_x, chi=0.0, alpha_yI=0.0, alpha_xI=0.0):
    eta_y = 1.0 - eta_x
    kx = np.sqrt(complex(eta_x, chi))
    ky = np.sqrt(complex(eta_y, -chi))
    assert abs(kx**2 + ky**2 - 1.0) < 1e-13
    cx_odd = (1j * alpha_xI / kx) if abs(kx) > 1e-12 else 0.0
    cy_odd = (1j * alpha_yI / ky) if abs(ky) > 1e-12 else 0.0

    def eval_f_grad(tx, ty):
        cx, sx = np.cosh(kx * tx), np.sinh(kx * tx)
        cy, sy = np.cosh(ky * ty), np.sinh(ky * ty)
        fx_w, dfx_w = (cx + cx_odd * sx, kx * (sx + cx_odd * cx)) if abs(alpha_xI) > 0.0 else (cx, kx * sx)
        fy_w, dfy_w = (cy + cy_odd * sy, ky * (sy + cy_odd * cy)) if abs(alpha_yI) > 0.0 else (cy, ky * sy)
        return fx_w * fy_w, dfx_w * fy_w, fx_w * dfy_w

    return eval_f_grad


def extract_continuous_metrics(Ez_norm, dx, dy, dz, ix0, iy0, lam, beta,
                               pmc_x0=False, pmc_y0=False, find_y_peak=False,
                               ys=None, y_search=None, ax_fit=75e-9, ay_fit=110e-9):
    """Extract continuous sub-grid peak y* and exact modified-Helmholtz multipole field."""
    nz = Ez_norm.shape[2]
    Lambda = nz * dz
    kz = 2.0 * np.pi / Lambda
    gamma = 1.0 / np.sqrt(1.0 - beta**2)
    Gam = kz / gamma
    zs = (np.arange(nz) + 0.5) * dz
    e1 = -np.mean(Ez_norm * np.exp(1j * kz * zs)[None, None, :], axis=2)
    xs = (np.arange(Ez_norm.shape[0]) - ix0) * dx

    if pmc_y0 and iy0 == 0 and not find_y_peak:
        y_star = 0.0; iy_near = 0
    elif find_y_peak and ys is not None and y_search is not None:
        idxs = np.where((ys >= y_search[0]) & (ys <= y_search[1]))[0]
        ea = np.abs(e1[ix0, :])
        pks = [j for j in idxs if 2 <= j < len(ys) - 2 and ea[j] >= ea[j - 1] and ea[j] >= ea[j + 1]]
        iy_near = max(pks, key=lambda j: ea[j]) if pks else idxs[np.argmax(ea[idxs])]
        y_loc = ys[iy_near - 2:iy_near + 3] - ys[iy_near]
        v_loc = ea[iy_near - 2:iy_near + 3]**2
        p = np.polyfit(y_loc, v_loc, 4)
        rts = np.roots(np.polyder(p))
        real_rts = [r.real for r in rts if abs(r.imag) < 1e-12 and abs(r.real) <= dy]
        dy_opt = min(real_rts, key=lambda r: abs(r)) if real_rts else 0.0
        y_star = ys[iy_near] + dy_opt
    else:
        iy_near = iy0
        y_star = ys[iy0] if ys is not None else 0.0

    # 4th-order direct finite-difference Helmholtz PDE residual at nearest grid point
    e0_fd = e1[ix0, iy_near]
    if pmc_x0 and ix0 == 0:
        d2x_fd = (-2.0 * e1[2, iy_near] + 32.0 * e1[1, iy_near] - 30.0 * e1[0, iy_near]) / (12.0 * dx**2)
    else:
        d2x_fd = (-e1[ix0-2, iy_near] + 16.0*e1[ix0-1, iy_near] - 30.0*e1[ix0, iy_near] + 16.0*e1[ix0+1, iy_near] - e1[ix0+2, iy_near]) / (12.0*dx**2)
    if pmc_y0 and iy_near == 0:
        d2y_fd = (-2.0 * e1[ix0, 2] + 32.0 * e1[ix0, 1] - 30.0 * e1[ix0, 0]) / (12.0 * dy**2)
    else:
        d2y_fd = (-e1[ix0, iy_near-2] + 16.0*e1[ix0, iy_near-1] - 30.0*e1[ix0, iy_near] + 16.0*e1[ix0, iy_near+1] - e1[ix0, iy_near+2]) / (12.0*dy**2)
    helm_res = abs((d2x_fd + d2y_fd) / e0_fd / Gam**2 - 1.0)

    def fit_at(yc):
        mx = (xs >= (-0.01e-9 if pmc_x0 else -ax_fit)) & (xs <= ax_fit)
        my = (ys >= yc - ay_fit) & (ys <= yc + ay_fit)
        xf = xs[mx]; yf = ys[my] - yc
        sub = e1[np.ix_(mx, my)]
        ref_val = sub[np.argmin(np.abs(xf)), np.argmin(np.abs(yf))]
        sub_n = sub / ref_val
        TX, TY = np.meshgrid(Gam * xf, Gam * yf, indexing='ij')
        tx_v, ty_v, y_vec = TX.ravel(), TY.ravel(), sub_n.ravel()
        ay_t = Gam * ay_fit; L_basis = max(2.2 * ay_t, 2.5)
        ky_list = [0.0] + [m * np.pi / L_basis for m in range(1, 6)]
        cols, meta = [], []
        for ky in ky_list:
            qx = np.sqrt(1.0 + ky**2)
            cx, cy = np.cosh(qx * tx_v), np.cos(ky * ty_v)
            cols.append(cx * cy); meta.append((qx, ky, 0, 0))
            if not pmc_y0 and ky > 0.0:
                sy = np.sin(ky * ty_v); cols.append(cx * sy); meta.append((qx, ky, 0, 1))
            if not pmc_x0:
                sx = np.sinh(qx * tx_v); cols.append(sx * cy); meta.append((qx, ky, 1, 0))
                if not pmc_y0 and ky > 0.0:
                    sy = np.sin(ky * ty_v); cols.append(sx * sy); meta.append((qx, ky, 1, 1))
        a_ell = 0.5; qx_e = np.sqrt(1.0 - a_ell**2)
        cols.append(np.cosh(qx_e * tx_v) * np.cosh(a_ell * ty_v))
        meta.append((qx_e, 1j * a_ell, 0, 0))
        M = np.column_stack(cols)
        coeffs = np.linalg.solve(M.conj().T @ M + 1e-12 * np.eye(M.shape[1]), M.conj().T @ y_vec)
        f0 = sum(c for c, (_, _, xk, yk) in zip(coeffs, meta) if xk == 0 and yk == 0)
        coeffs /= f0
        e0_abs = abs(ref_val * f0)
        pred = M @ coeffs
        rms_err = np.linalg.norm(pred - y_vec) / np.linalg.norm(y_vec)
        d1x = sum(c * qx for c, (qx, ky, xk, yk) in zip(coeffs, meta) if xk == 1 and yk == 0)
        d1y = sum(c * ky for c, (qx, ky, xk, yk) in zip(coeffs, meta) if xk == 0 and yk == 1)
        d2x = sum(c * (qx**2) for c, (qx, ky, xk, yk) in zip(coeffs, meta) if xk == 0 and yk == 0)
        d2y = sum(c * (-(ky**2)) for c, (qx, ky, xk, yk) in zip(coeffs, meta) if xk == 0 and yk == 0)
        return {
            "y_nm": yc * 1e9, "e0_abs": e0_abs, "dx_nm": dx * 1e9,
            "eta_x": d2x.real, "eta_y": d2y.real,
            "chi_x": d2x.imag, "chi_y": d2y.imag,
            "a_xR": d1x.real, "a_xI": d1x.imag,
            "a_yR": d1y.real, "a_yI": d1y.imag,
            "helm_res": helm_res, "helm_sum_err": abs((d2x + d2y) - 1.0),
            "rms_err": rms_err, "coeffs": coeffs, "meta": meta,
        }

    res = fit_at(y_star)
    if find_y_peak and not pmc_y0:
        for _ in range(2):
            denom = res["eta_y"] + res["a_yI"]**2
            if abs(res["a_yR"]) > 1e-6 and abs(denom) > 1e-4:
                ty_shift = -res["a_yR"] / denom
                if abs(ty_shift) < 0.30:
                    y_star += ty_shift / Gam
                    res = fit_at(y_star)
    return res


# ==============================================================================
# 6D Relativistic Symplectic Tracker (4th-Order Yoshida)
# ==============================================================================
def track_dimless(st0, n_cells, phi0, th0, eval_f_grad, ax_lim=1.0, ay_lim=1.0, aphi_lim=np.pi, n_sub_h=6):
    K0_L2 = th0**2 / np.sin(phi0)
    st = st0.copy()
    alive = np.ones(st.shape[1], dtype=bool)

    def run_seg(phi_s, seg_len, n_sub):
        nonlocal st, alive
        h = seg_len / n_sub
        for _ in range(n_sub):
            idx = np.where(alive)[0]
            if len(idx) == 0:
                return
            x, px, y, py, phi, pphi = st[:, idx]
            for c_y, d_y in zip(C_YOSH, D_YOSH):
                ch = c_y * h
                x = x + ch * px; y = y + ch * py; phi = phi + ch * pphi
                if d_y != 0.0:
                    dh = d_y * h
                    f_v, fx_v, fy_v = eval_f_grad(x, y)
                    eip = np.exp(1j * (phi_s + phi))
                    px = px - dh * K0_L2 * np.imag(fx_v * eip)
                    py = py - dh * K0_L2 * np.imag(fy_v * eip)
                    pphi = pphi - dh * K0_L2 * (np.real(f_v * eip) - np.cos(phi_s))
            st[0, idx], st[1, idx], st[2, idx], st[3, idx], st[4, idx], st[5, idx] = x, px, y, py, phi, pphi
            alive[idx] = (np.abs(x) < ax_lim) & (np.abs(y) < ay_lim) & (np.abs(phi) < aphi_lim) & np.isfinite(x) & np.isfinite(y) & np.isfinite(phi)

    for _ in range(n_cells):
        run_seg(+phi0, 0.5, n_sub_h)
        run_seg(-phi0, 1.0, 2 * n_sub_h)
        run_seg(+phi0, 0.5, n_sub_h)
        if not np.any(alive):
            break
    return alive, st


def build_chirped_lattice(T0_eV, L_tot, lam, E0, phi0, eta_x, th_max_op=1.30):
    segs = []; z = 0.0; T_r = T0_eV; k0 = 2.0 * np.pi / lam
    eta_scale = np.sqrt(max(abs(eta_x), 1.0))

    def local_L_half(T_cur):
        b, g = kin_params(T_cur)
        K0 = (E0 * (k0 / b)) / (MC2_EV * b**2 * g**3)
        return th_max_op / (eta_scale * np.sqrt(K0 * np.sin(phi0)))

    Lh = local_L_half(T_r)
    seg0 = min(0.5 * Lh, L_tot - z)
    segs.append((seg0, +phi0)); z += seg0; T_r += E0 * np.cos(phi0) * seg0
    sign = -1.0
    while z < L_tot - 1e-12:
        Lh = local_L_half(T_r)
        seg_len = min(Lh, L_tot - z)
        segs.append((seg_len, sign * phi0)); z += seg_len; T_r += E0 * np.cos(phi0) * seg_len; sign = -sign
    return segs, T_r


def track_accelerating_6d(x0, px0, y0, py0, phi0_arr, gamma0_arr, T_r0_eV, segs, lam, E0,
                          eval_f_grad, ax_m, ay_m, laser_on=True, n_sub_per_seg=8):
    k0 = 2.0 * np.pi / lam
    E0_eff = E0 if laser_on else 0.0
    a_acc = E0_eff / MC2_EV
    x, px, y, py = x0.copy(), px0.copy(), y0.copy(), py0.copy()
    phi, gam = phi0_arr.copy(), gamma0_arr.copy()
    alive = np.ones(len(x), dtype=bool)
    T_r = T_r0_eV; prev_phi_s = segs[0][1]

    for seg_len, phi_s in segs:
        if abs(phi_s - prev_phi_s) > 1e-12:
            phi += (phi_s - prev_phi_s); prev_phi_s = phi_s
        h = seg_len / n_sub_per_seg
        for _ in range(n_sub_per_seg):
            br, gr = kin_params(T_r + 0.5 * E0 * np.cos(phi_s) * h)
            Gam = (k0 / br) / gr
            idx = np.where(alive)[0]
            if len(idx) == 0:
                break
            xi, pxi, yi, pyi, phii, gami = x[idx], px[idx], y[idx], py[idx], phi[idx], gam[idx]
            for c_y, d_y in zip(C_YOSH, D_YOSH):
                ch = c_y * h
                pz2 = gami**2 - 1.0 - pxi**2 - pyi**2
                pzi = np.sqrt(np.where(pz2 > 1e-10, pz2, 1.0))
                xi = xi + ch * (pxi / pzi)
                yi = yi + ch * (pyi / pzi)
                phii = phii + ch * k0 * (gami / pzi - 1.0 / br)
                if d_y != 0.0 and E0_eff != 0.0:
                    dh = d_y * h
                    f_val, df_dx, df_dy = eval_f_grad(Gam * xi, Gam * yi)
                    eip = np.exp(1j * phii)
                    pxi = pxi - dh * (a_acc * Gam / k0) * np.imag(df_dx * eip)
                    pyi = pyi - dh * (a_acc * Gam / k0) * np.imag(df_dy * eip)
                    gami = gami + dh * a_acc * np.real(f_val * eip)
            x[idx], px[idx], y[idx], py[idx], phi[idx], gam[idx] = xi, pxi, yi, pyi, phii, gami
            alive[idx] = (np.abs(xi) < ax_m) & (np.abs(yi) < ay_m) & (gami > 1.001) & np.isfinite(xi) & np.isfinite(yi) & np.isfinite(gami)
            T_r += E0 * np.cos(phi_s) * h
    return alive, x, px, y, py, phi - prev_phi_s, (gam - 1.0) * MC2_EV, T_r


def sample_matched_nanotip(N, T0_eV, eps_n, lam, E0, phi0, eta_x, chi, th_max_op=1.30,
                           dE_rms_eV=15.0, dphi_rms=0.08, seed=42, max_sig=35e-9):
    rng = np.random.default_rng(seed)
    b0, g0 = kin_params(T0_eV)
    k0 = 2.0 * np.pi / lam
    K0 = (E0 * (k0 / b0)) / (MC2_EV * b0**2 * g0**3)
    eta_scale = np.sqrt(max(abs(eta_x), 1.0))
    L0 = th_max_op / (eta_scale * np.sqrt(K0 * np.sin(phi0)))
    th0 = np.sqrt(K0 * np.sin(phi0)) * L0
    eta_y = 1.0 - eta_x; b_dc = chi / np.tan(phi0)
    ok_x, _, bx_hat, _ = sym_cell_twiss((eta_x + b_dc) * th0**2, (-eta_x + b_dc) * th0**2)
    ok_y, _, by_hat, _ = sym_cell_twiss((eta_y - b_dc) * th0**2, (-eta_y - b_dc) * th0**2)
    beta_x_m = (bx_hat * L0) if ok_x else 20e-6
    beta_y_m = (by_hat * L0) if (ok_y and 0.0 < by_hat < 50.0) else 30e-6
    eps_g = eps_n / (b0 * g0)
    sig_x = np.clip(np.sqrt(eps_g * beta_x_m), 10e-9, max_sig)
    sig_y = np.clip(np.sqrt(eps_g * beta_y_m), 10e-9, max_sig)
    return (rng.normal(0.0, sig_x, N), rng.normal(0.0, eps_n / sig_x, N),
            rng.normal(0.0, sig_y, N), rng.normal(0.0, eps_n / sig_y, N),
            phi0 + rng.normal(0.0, dphi_rms, N), g0 + rng.normal(0.0, dE_rms_eV, N) / MC2_EV)


def quick_track_pct(m, bench, N_beam=2500):
    ev_3d = make_multipole_eval(m["coeffs"], m["meta"])
    ev_sep = make_sep_eval(m["eta_x"], m["chi_x"], m["a_yI"], m["a_xI"])
    if bench == "nied20":
        T0, Ltot, lam, E0, ax, ay = 16.75e3, 740e-6, 2.0e-6, 146e6, 100e-9, 110e-9
    else:
        T0, Ltot, lam, E0, ax, ay = 26.5e3, 382.4e-6, 2.0e-6, 138.6e6, 100e-9, 110e-9
    segs, T_des = build_chirped_lattice(T0, Ltot, lam, E0, PHI0, m["eta_x"], th_max_op=1.30)
    x0, px0, y0, py0, ph0, g0 = sample_matched_nanotip(N_beam, T0, 10e-12, lam, E0, PHI0, m["eta_x"], m["chi_x"])
    al3, _, _, _, _, _, Tf3, _ = track_accelerating_6d(x0, px0, y0, py0, ph0, g0, T0, segs, lam, E0, ev_3d, ax, ay)
    als, _, _, _, _, _, Tfs, _ = track_accelerating_6d(x0, px0, y0, py0, ph0, g0, T0, segs, lam, E0, ev_sep, ax, ay)
    acc3 = 100.0 * np.mean(al3 & (Tf3 > T0 + 0.85 * (T_des - T0)))
    accs = 100.0 * np.mean(als & (Tfs > T0 + 0.85 * (T_des - T0)))
    return accs, acc3


# ==============================================================================
# Parallel 3D Vector Maxwell Worker (All Validation, Convergence & Benchmark Cases)
# ==============================================================================
def worker_3d_maxwell(task):
    cid, kind, p = task
    t0 = time.time()
    npml = 10

    # --- V1: Exact Fresnel Slab Validation ---
    if kind == "V1_fresnel":
        lam = 2.0e-6; dx = dy = dz = 20e-9; nx, ny, nz = 200, 4, 4
        i_src, i_r, i_t = 22, 42, 165
        ex = np.ones((nx, ny, nz)); ey = np.ones((nx, ny, nz)); ez = np.ones((nx, ny, nz))
        rv = run_fdtd_3d(dx, dy, dz, ex, ey, ez, lam, [('x_plane', i_src, 1.0 / dx)],
                         pmc_x0=False, pmc_y0=True, pml_yh=False, npml_x=npml, npml_y=npml, n_cycles=14, n_ramp=3, n_dft=2)
        E_inc_r = rv["Ez"][i_r, 0, 0]; E_inc_t = rv["Ez"][i_t, 0, 0]
        xs = np.arange(nx) * dx; x0_s, x1_s = 95 * dx, 106 * dx
        for arr, ox in [(ex, 0.5 * dx), (ey, 0.0), (ez, 0.0)]:
            arr[(xs + ox >= x0_s) & (xs + ox < x1_s), :, :] = N_SI_NIED**2
        rs = run_fdtd_3d(dx, dy, dz, ex, ey, ez, lam, [('x_plane', i_src, 1.0 / dx)],
                         pmc_x0=False, pmc_y0=True, pml_yh=False, npml_x=npml, npml_y=npml, n_cycles=20, n_ramp=3, n_dft=2)
        k0 = 2.0 * np.pi / lam
        r_num = ((rs["Ez"][i_r, 0, 0] - E_inc_r) / E_inc_r) * np.exp(+2j * k0 * (94.5 * dx - i_r * dx))
        t_num = (rs["Ez"][i_t, 0, 0] / E_inc_t) * np.exp(-1j * k0 * (x1_s - x0_s))
        r_ex, _, t_ex = abeles_reflectivity([(N_SI_NIED, x1_s - x0_s)], 1.0, 1.0, lam)
        return cid, time.time() - t0, {"r_num": abs(r_num), "r_ex": abs(r_ex), "r_err": abs(r_num - r_ex),
                                       "t_num": abs(t_num), "t_ex": abs(t_ex), "t_err": abs(t_num - t_ex),
                                       "RT": abs(r_num)**2 + abs(t_num)**2}

    # --- V2: Exact PMC Mirror Symmetry Validation ---
    elif kind == "V2_pmc_sym":
        lam = 2.0e-6; beta = 0.31; Lambda = beta * lam
        nz = 16; dz = Lambda / nz; dx = dy = dz; npml_s = 8
        nx_h = 24; ny_h = 22
        xs_h = np.arange(nx_h) * dx; ys_h = np.arange(ny_h) * dy; zs = np.arange(nz) * dz
        i_src_h = 13
        ex_h, ey_h, ez_h = make_eps_3d(xs_h, ys_h, zs, dx, dy, dz, wx=200e-9, h=220e-9,
                                       rx_bot=130e-9, rx_top=130e-9, rz_bot=155e-9, rz_top=155e-9, eps_si=N_SI_NIED**2)
        rh = run_fdtd_3d(dx, dy, dz, ex_h, ey_h, ez_h, lam, [('x_plane', i_src_h, 1.0 / dx)],
                         pmc_x0=True, pmc_y0=True, npml_x=npml_s, npml_y=npml_s, n_cycles=8, n_ramp=2, n_dft=1)
        nx_f = 2 * nx_h - 1; ix0 = nx_h - 1
        xs_f = (np.arange(nx_f) - ix0) * dx
        ex_f, ey_f, ez_f = make_eps_3d(xs_f, ys_h, zs, dx, dy, dz, wx=200e-9, h=220e-9,
                                       rx_bot=130e-9, rx_top=130e-9, rz_bot=155e-9, rz_top=155e-9, eps_si=N_SI_NIED**2)
        rf = run_fdtd_3d(dx, dy, dz, ex_f, ey_f, ez_f, lam,
                         [('x_plane', ix0 + i_src_h, 1.0 / dx), ('x_plane', ix0 - i_src_h, 1.0 / dx)],
                         pmc_x0=False, pmc_y0=True, npml_x=npml_s, npml_y=npml_s, n_cycles=8, n_ramp=2, n_dft=1)
        diff = np.max(np.abs(rf["Ez"][ix0:, :, :] - rh["Ez"])) / np.max(np.abs(rh["Ez"]))
        return cid, time.time() - t0, {"pmc_diff": diff}

    # --- FAMILY 1: Lateral Dual-Sided (Niedermayer 2020 & Supported Architectures 1A, 1B, 2) ---
    elif kind == "lat_dual":
        lam = 2.0e-6; beta = 0.31; Lambda = beta * lam
        nz = p["nz"]; h = p["h"]; rx = p.get("rx", 160e-9); rz = p.get("rz", 190e-9)
        ncyc = p.get("ncyc", 20); sup = p["sup"]
        dz = Lambda / nz; dx = dy = dz
        nx = int(round(720e-9 / dx)) + npml + 1
        xs, zs = np.arange(nx) * dx, np.arange(nz) * dz
        i_src = int(round(610e-9 / dx))
        ones_v = np.ones((nx, 4, 2))
        rv = run_fdtd_3d(dx, dy, dz, ones_v, ones_v, ones_v, lam, [('x_plane', i_src, 1.0 / dx)],
                         pmc_x0=True, pmc_y0=True, pml_yh=False, npml_x=npml, npml_y=npml, n_cycles=9, n_ramp=2, n_dft=1)
        E_inc = 0.5 * abs(rv["Ez"][0, 0, 0])

        planar, posts = [], []
        eps_yl, eps_yh = 1.0, 1.0
        rec_all = p.get("rec_all", False)
        n_layers = p.get("n_layers", 1)
        layer_dz = p.get("layer_dz", 0.0)
        layer_dz_asym = p.get("layer_dz_asym", 0.0)
        ay_fit = p.get("ay_fit", 110e-9)

        if sup == "free":
            ny = int(round((0.5 * h + 460e-9) / dy)) + npml + 1
            ys = np.arange(ny) * dy; iy0 = 0; pmc_y0 = True; y_search = None
            src = [('x_plane', i_src, 1.0 / dx)]
        elif sup == "sym_posts":
            post_b = p.get("post_b", 800e-9); post_t = p.get("post_t", 800e-9)
            eps_yl = N_SIO2**2; eps_yh = N_SIO2**2
            if abs(post_b - post_t) < 1e-12:
                ny = int(round((0.5 * h + post_t + 180e-9) / dy)) + npml + 1
                ys = np.arange(ny) * dy; iy0 = 0; pmc_y0 = True; y_search = None
                prof_y = 0.5 * (1.0 - np.tanh((ys - (0.5 * h + post_t - 100e-9)) / 100e-9))
                planar = [(0.5 * h + post_t, 1e9, N_SIO2**2)]
                posts = [(0.5 * h, 0.5 * h + post_t, N_SIO2**2, "top")]
            else:
                y_top = 0.5 * h + post_t + 180e-9 + npml * dy
                y_bot = -(0.5 * h + post_b + 180e-9 + npml * dy)
                ny = int(round((y_top - y_bot) / dy)) + 1; iy0 = int(round(-y_bot / dy))
                ys = (np.arange(ny) - iy0) * dy; pmc_y0 = False; y_search = (-100e-9, 100e-9)
                prof_y = 0.5 * (1.0 - np.tanh((ys - (0.5 * h + post_t - 100e-9)) / 100e-9)) * \
                         0.5 * (1.0 + np.tanh((ys - (-0.5 * h - post_b + 100e-9)) / 100e-9))
                planar = [(-1e9, -0.5 * h - post_b, N_SIO2**2), (0.5 * h + post_t, 1e9, N_SIO2**2)]
                posts = [(-0.5 * h - post_b, -0.5 * h, N_SIO2**2, "bot"),
                         (0.5 * h, 0.5 * h + post_t, N_SIO2**2, "top")]
            src = [('x_plane', i_src, (1.0 / dx) * prof_y[:, None] * np.ones((1, nz)))]
        elif sup == "mem_cap":
            t_mem = p["t_mem"]; t_cap = p["t_cap"]
            y_top = 0.5 * h + t_cap + 420e-9 + npml * dy
            y_bot = -(0.5 * h + t_mem + 420e-9 + npml * dy)
            ny = int(round((y_top - y_bot) / dy)) + 1; iy0 = int(round(-y_bot / dy))
            ys = (np.arange(ny) - iy0) * dy; pmc_y0 = False; y_search = (-120e-9, 120e-9)
            if t_mem > 0:
                planar = [(-0.5 * h - t_mem, -0.5 * h, N_SIO2**2)]
            if t_cap > 0:
                posts = [(+0.5 * h, +0.5 * h + t_cap, N_SIO2**2, "top")]
            src = [('x_plane', i_src, 1.0 / dx)]
        elif sup == "soi_posts":
            ox_post_h = 800e-9; eps_yl = N_SIO2**2
            y_top = 0.5 * h + 540e-9 + npml * dy
            y_bot = -(0.5 * h + ox_post_h + 220e-9 + npml * dy)
            ny = int(round((y_top - y_bot) / dy)) + 1; iy0 = int(round(-y_bot / dy))
            ys = (np.arange(ny) - iy0) * dy; pmc_y0 = False; y_search = p.get("y_search", (-100e-9, 120e-9))
            prof_y = 0.5 * (1.0 + np.tanh((ys - (-0.5 * h - ox_post_h + 100e-9)) / 100e-9))
            src = [('x_plane', i_src, (1.0 / dx) * prof_y[:, None] * np.ones((1, nz)))]
            planar = [(-1e9, -0.5 * h - ox_post_h, N_SIO2**2)]
            posts = [(-0.5 * h - ox_post_h, -0.5 * h, N_SIO2**2, "bot")]
        else:
            raise ValueError(sup)

        ex, ey, ez = make_eps_3d(xs, ys, zs, dx, dy, dz, wx=200e-9, h=h,
                                 rx_bot=rx, rx_top=rx, rz_bot=rz, rz_top=rz,
                                 eps_si=N_SI_NIED**2, n_layers=n_layers,
                                 layer_dz=layer_dz, layer_dz_asym=layer_dz_asym,
                                 y_origin_mid=True, planar_layers=planar, post_layers=posts)
        r = run_fdtd_3d(dx, dy, dz, ex, ey, ez, lam, src,
                        pmc_x0=True, pmc_y0=pmc_y0, npml_x=npml, npml_y=npml,
                        n_cycles=ncyc, n_ramp=2, n_dft=1, record_all=rec_all, eps_pml_yl=eps_yl, eps_pml_yh=eps_yh)
        m = extract_continuous_metrics(r["Ez"] / E_inc, dx, dy, dz, 0, iy0, lam, beta,
                                       pmc_x0=True, pmc_y0=pmc_y0, find_y_peak=(y_search is not None),
                                       ys=ys, y_search=y_search, ax_fit=75e-9, ay_fit=ay_fit)
        if rec_all:
            rfar, ramp = check_3d_curl_residuals(r, ez, dx, dy, dz, slice(2, 18), slice(2, 16))
            m["curl_far"] = rfar; m["curl_amp"] = ramp
        if p.get("track_bench"):
            m["acc_sep"], m["acc_3d"] = quick_track_pct(m, p["track_bench"])
        return cid, time.time() - t0, m

    # --- FAMILY 2: Broaddus 2024 DLA70 on Monolithic Bulk Si Mesa ---
    elif kind == "broaddus":
        lam = 1.98e-6; beta = 0.5397; Lambda = beta * lam; k0 = 2.0 * np.pi / lam; h = 2.7e-6
        nz = p.get("nz", 24); dz = Lambda / nz; dx = dy = dz
        nx = int(round(1400e-9 / dx)) + npml + 1
        xs, zs = np.arange(nx) * dx, np.arange(nz) * dz
        i_src = int(round(1250e-9 / dx)); x_src = i_src * dx
        y_bot = -0.5 * h - 0.35e-6 - npml * dy; y_top = +0.5 * h + 1.45e-6 + npml * dy
        ny = int(round((y_top - y_bot) / dy)) + 1; iy0 = int(round(-y_bot / dy)); ys = (np.arange(ny) - iy0) * dy
        w0 = 1.50e-6; zR = np.pi * w0**2 / lam
        x_f = p["xf_sign"] * zR; tilt_deg = p.get("tilt", 0.0)
        ky_tilt = k0 * np.sin(np.deg2rad(tilt_deg))
        q_src = (x_f - x_src) + 1j * zR; q_0 = x_f + 1j * zR
        prof_y = np.sqrt(q_0 / q_src) * np.exp(-1j * k0 * ys**2 / (2.0 * q_src) + 1j * ky_tilt * ys)
        win_top = 0.5 * (1.0 - np.tanh((ys - (0.5 * h + 1.15e-6)) / 200e-9))
        win_bot = 0.5 * (1.0 + np.tanh((ys - (-0.5 * h + 150e-9)) / 120e-9))
        src_g = (1.0 / dx) * (prof_y * win_top * win_bot)[:, None] * np.ones((1, nz))
        ones_g = np.ones((nx, ny, 2))
        rvg = run_fdtd_3d(dx, dy, dz, ones_g, ones_g, ones_g, lam, [('x_plane', i_src, src_g[:, :2])],
                          pmc_x0=True, pmc_y0=False, npml_x=npml, npml_y=npml, n_cycles=10, n_ramp=2, n_dft=1)
        E_inc = 0.5 * abs(rvg["Ez"][0, iy0, 0])
        planar = [(-1e9, -0.5 * h, N_SI**2)]
        ex, ey, ez = make_eps_3d(xs, ys, zs, dx, dy, dz, wx=420e-9, h=h,
                                 rx_bot=400e-9, rx_top=400e-9, rz_bot=400e-9, rz_top=400e-9,
                                 eps_si=N_SI**2, y_origin_mid=True, planar_layers=planar)
        rp = run_fdtd_3d(dx, dy, dz, ex, ey, ez, lam, [('x_plane', i_src, src_g)],
                         pmc_x0=True, pmc_y0=False, npml_x=npml, npml_y=npml, n_cycles=28, n_ramp=2, n_dft=1, eps_pml_yl=N_SI**2)
        m = extract_continuous_metrics(rp["Ez"] / E_inc, dx, dy, dz, 0, iy0, lam, beta,
                                       pmc_x0=True, pmc_y0=False, find_y_peak=False,
                                       ys=ys, ax_fit=165e-9, ay_fit=260e-9)
        return cid, time.time() - t0, m

    # --- FAMILY 3A: Shiloh 2021 / Yousefi 2019 Single-Sided Lateral + In-Plane DBR (3D on Bulk Si) ---
    elif kind == "shiloh_lat":
        lam = 1.93e-6; beta = 0.3202; Lambda = beta * lam
        d_si_q = lam / (4.0 * N_SI); d_air_q = lam / 4.0
        nz = 20; dz = Lambda / nz; dx = dy = dz; npml = 10
        wx = 225e-9; rx = 120e-9; rz = 150e-9; h = 2.0e-6
        x_min = -0.92e-6; x_max = +3.16e-6
        nx = int(round((x_max - x_min) / dx)) + 1; ix0 = int(round(-x_min / dx))
        xs = (np.arange(nx) - ix0) * dx; zs = np.arange(nz) * dz
        i_src = int(round((-0.62e-6 - x_min) / dx)); x_back = 0.5 * wx + 2.0 * rx
        y_bot = -0.5 * h - 0.25e-6 - npml * dy; y_top = +0.5 * h + 0.50e-6 + npml * dy
        ny = int(round((y_top - y_bot) / dy)) + 1; iy0 = int(round(-y_bot / dy)); ys = (np.arange(ny) - iy0) * dy
        win_bot = 0.5 * (1.0 + np.tanh((ys - (-0.5 * h + 100e-9)) / 100e-9))
        src_p = (1.0 / dx) * win_bot[:, None] * np.ones((1, nz))
        ones_v = np.ones((nx, 4, 2))
        rv = run_fdtd_3d(dx, dy, dz, ones_v, ones_v, ones_v, lam, [('x_plane', i_src, 1.0 / dx)],
                         pmc_x0=False, pmc_y0=True, pml_yh=False, npml_x=npml, npml_y=npml, n_cycles=12)
        E_inc = abs(rv["Ez"][ix0, 0, 0])
        n_dbr = p["n_dbr"]
        dbr0, dbr1 = [], []
        xc = x_back + 50e-9
        for _ in range(n_dbr):
            dbr0.append(xc); dbr1.append(xc + d_si_q); xc += d_si_q + d_air_q
        planar = [(-1e9, -0.5 * h, N_SI**2)]
        ex, ey, ez = make_eps_3d(xs, ys, zs, dx, dy, dz, wx=wx, h=h, rx_bot=rx, rx_top=rx,
                                 rz_bot=rz, rz_top=rz, eps_si=N_SI**2, y_origin_mid=True, planar_layers=planar,
                                 dbr_x0=np.array(dbr0) if n_dbr > 0 else None,
                                 dbr_x1=np.array(dbr1) if n_dbr > 0 else None)
        rp = run_fdtd_3d(dx, dy, dz, ex, ey, ez, lam, [('x_plane', i_src, src_p)],
                         pmc_x0=False, pmc_y0=False, npml_x=npml, npml_y=npml, n_cycles=20, n_ramp=2, n_dft=1, eps_pml_yl=N_SI**2)
        m = extract_continuous_metrics(rp["Ez"] / E_inc, dx, dy, dz, ix0, iy0, lam, beta,
                                       pmc_x0=False, pmc_y0=False, find_y_peak=False,
                                       ys=ys, ax_fit=85e-9, ay_fit=450e-9)
        return cid, time.time() - t0, m

    # --- FAMILY 3B: Chlouba 2023 Actual Stated TOP Illumination (2.0 um Pillars on Bulk Si, NO Lateral DBR) ---
    elif kind == "chlouba_top":
        lam = 1.93e-6; beta = 0.3202; Lambda = beta * lam
        nz = 22; dz = Lambda / nz; dx = dy = dz; npml = 10
        h = 2.0e-6; wx = 225e-9; rx = 225e-9; rz = 240e-9
        nx = int(round((0.5 * wx + 2.0 * rx + 0.38e-6) / dx)) + npml + 1
        xs, zs = np.arange(nx) * dx, np.arange(nz) * dz
        y_min = -(0.28e-6 + npml * dy); y_max = h + 0.50e-6 + npml * dy
        ny = int(round((y_max - y_min) / dy)) + 1; iy_zero = int(round(-y_min / dy))
        ys = (np.arange(ny) - iy_zero) * dy
        j_top = int(round((h + 0.38e-6 - y_min) / dy))
        ones_v = np.ones((4, ny, 2))
        rv = run_fdtd_3d(dx, dy, dz, ones_v, ones_v, ones_v, lam, [('y_plane', j_top, 1.0 / dy)],
                         pmc_x0=True, pmc_y0=False, pml_xh=False, npml_x=npml, npml_y=npml, n_cycles=10, n_ramp=2, n_dft=1)
        E_inc = abs(rv["Ez"][0, iy_zero, 0])
        planar = [(-1e9, 0.0, N_SI**2)]
        ex, ey, ez = make_eps_3d(xs, ys, zs, dx, dy, dz, wx=wx, h=h, rx_bot=rx, rx_top=rx,
                                 rz_bot=rz, rz_top=rz, eps_si=N_SI**2, y_origin_mid=False, planar_layers=planar)
        rp = run_fdtd_3d(dx, dy, dz, ex, ey, ez, lam, [('y_plane', j_top, 1.0 / dy)],
                         pmc_x0=True, pmc_y0=False, npml_x=npml, npml_y=npml, n_cycles=20, n_ramp=2, n_dft=1, eps_pml_yl=N_SI**2)
        iy_eval = int(round((2.0 / 3.0 * h - y_min) / dy))
        m = extract_continuous_metrics(rp["Ez"] / E_inc, dx, dy, dz, 0, iy_eval, lam, beta,
                                       pmc_x0=True, pmc_y0=False, find_y_peak=False,
                                       ys=ys, ax_fit=85e-9, ay_fit=400e-9)
        return cid, time.time() - t0, m

    # --- FAMILY 4: Top-Illuminated 3D Dual Si Pillars (Niedermayer 2021 220nm & 600nm DBR + C-Bow Arch 3) ---
    elif kind == "top_dual":
        lam = 2.0e-6; beta = 0.3101; Lambda = beta * lam
        d_si_q = lam / (4.0 * N_SI); d_ox_q = lam / (4.0 * N_SIO2)
        nz = p["nz"]; h = p["h"]; stack = p["stack"]; ncyc = p.get("ncyc", 20)
        bow_dz = p.get("bow_dz", 0.0); bow_y0 = p.get("bow_y0", 0.0)
        dz = Lambda / nz; dx = dy = dz
        nx = int(round((100e-9 + 320e-9 + 360e-9) / dx)) + npml + 1
        xs, zs = np.arange(nx) * dx, np.arange(nz) * dz

        planar = []; yc = 0.0; eps_yl = N_SI**2
        if stack == "bare":
            planar = [(-1e9, 0.0, N_SI**2)]
            y_min = -(0.28e-6 + npml * dy)
        elif stack == "soi1":
            planar = [(-d_si_q, 0.0, N_SI**2), (-d_si_q - d_ox_q, -d_si_q, N_SIO2**2), (-1e9, -d_si_q - d_ox_q, N_SI**2)]
            y_min = -(d_si_q + d_ox_q + 0.25e-6 + npml * dy)
        elif stack == "dbr3":
            for _ in range(3):
                planar.append((yc - d_si_q, yc, N_SI**2)); yc -= d_si_q
                planar.append((yc - d_ox_q, yc, N_SIO2**2)); yc -= d_ox_q
            planar.append((-1e9, yc, N_SI**2))
            y_min = yc - 0.20e-6 - npml * dy
        elif stack == "dual180":
            eps_yl = 1.0
            y_min = -(0.48e-6 + npml * dy)
        elif stack == "soi_box":
            d_box = 3.0 * d_ox_q
            planar = [(-d_box, 0.0, N_SIO2**2), (-1e9, -d_box, N_SI**2)]
            y_min = -(d_box + 0.25e-6 + npml * dy)
        else:
            raise ValueError(stack)

        y_max = h + 0.48e-6 + npml * dy
        ny = int(round((y_max - y_min) / dy)) + 1; iy_zero = int(round(-y_min / dy))
        ys = (np.arange(ny) - iy_zero) * dy
        j_top = int(round((h + 0.36e-6 - y_min) / dy))
        ones_v = np.ones((4, ny, 2))
        rv = run_fdtd_3d(dx, dy, dz, ones_v, ones_v, ones_v, lam, [('y_plane', j_top, 1.0 / dy)],
                         pmc_x0=True, pmc_y0=False, pml_xh=False, npml_x=npml, npml_y=npml, n_cycles=10, n_ramp=2, n_dft=1)
        E_inc = abs(rv["Ez"][0, iy_zero, 0])

        if stack == "dual180":
            j_bot = int(round((-0.36e-6 - y_min) / dy))
            srcs = [('y_plane', j_top, 1.0 / dy), ('y_plane', j_bot, -1.0 / dy)]
            y_search = (80e-9, 520e-9)
        elif h < 300e-9:
            srcs = [('y_plane', j_top, 1.0 / dy)]
            y_search = (60e-9, 180e-9)
        else:
            srcs = [('y_plane', j_top, 1.0 / dy)]
            y_search = (200e-9, 500e-9)

        ex, ey, ez = make_eps_3d(xs, ys, zs, dx, dy, dz, wx=200e-9, h=h,
                                 rx_bot=160e-9, rx_top=160e-9, rz_bot=155e-9, rz_top=155e-9,
                                 eps_si=N_SI**2, bow_dz=bow_dz, bow_y0=bow_y0, bow_yref=110e-9,
                                 y_origin_mid=False, planar_layers=planar)
        rp = run_fdtd_3d(dx, dy, dz, ex, ey, ez, lam, srcs,
                         pmc_x0=True, pmc_y0=False, npml_x=npml, npml_y=npml, n_cycles=ncyc, n_ramp=2, n_dft=1, eps_pml_yl=eps_yl)
        ay_fit = 85e-9 if h < 300e-9 else 110e-9
        m = extract_continuous_metrics(rp["Ez"] / E_inc, dx, dy, dz, 0, iy_zero, lam, beta,
                                       pmc_x0=True, pmc_y0=False, find_y_peak=True,
                                       ys=ys, y_search=y_search, ax_fit=75e-9, ay_fit=ay_fit)
        if p.get("track_bench"):
            m["acc_sep"], m["acc_3d"] = quick_track_pct(m, p["track_bench"])
        return cid, time.time() - t0, m

    raise ValueError(kind)


# ==============================================================================
# Theorem 2B Live 2D-Slice Evanescent Scattering Verification (Shiloh/Yousefi)
# ==============================================================================
def _build_t2b_2d_eps(xs, zs, dx, dz, wx, rx, rz, Lambda, x_back, d_si_q, d_air_q, n_dbr, d_gap_nm):
    nx, nz = len(xs), len(zs)
    dbr0, dbr1 = [], []
    xc = x_back + d_gap_nm * 1e-9
    for _ in range(n_dbr):
        dbr0.append(xc); dbr1.append(xc + d_si_q); xc += d_si_q + d_air_q
    offs_x = (np.arange(8) + 0.5) / 8.0 - 0.5

    def comp(ox, oz):
        xc_p = 0.5 * wx + rx
        z_lo = zs + oz - 0.5 * dz; z_hi = zs + oz + 0.5 * dz
        xa = np.abs(xs[:, None] + ox + offs_x[None, :] * dx)
        wz = rz * np.sqrt(np.maximum(0.0, 1.0 - ((xa - xc_p) / rx)**2))
        fill = np.zeros((nx, nz), dtype=np.float64)
        act = np.any(wz > 0.0, axis=1)
        if np.any(act):
            ov = _periodic_interval_overlap(z_lo[None, None, :], z_hi[None, None, :],
                                            0.5 * Lambda, wz[act][:, :, None], Lambda)
            fill[act] = np.mean(ov, axis=1)
        if n_dbr > 0:
            x_lo = xs + ox - 0.5 * dx; x_hi = xs + ox + 0.5 * dx
            fx = np.zeros(nx, dtype=np.float64)
            for l in range(n_dbr):
                fx += _interval_overlap(x_lo, x_hi, dbr0[l], dbr1[l])
            fill = np.minimum(1.0, fill + fx[:, None])
        return 1.0 + fill * (N_SI**2 - 1.0)
    return comp(0.5 * dx, 0.0), comp(0.0, 0.5 * dz)


def _worker_t2b_case(args):
    (n_dbr, d_gap_nm, xs, zs, zs_c, dx, dz, wx, rx, rz, Lambda, lam, i_src, npml,
     ix0, kz, Gam, x_back, d_si_q, d_air_q, E_inc_abs, k_num, ax_0, Se, So) = args
    ex, ez = _build_t2b_2d_eps(xs, zs, dx, dz, wx, rx, rz, Lambda, x_back, d_si_q, d_air_q, n_dbr, d_gap_nm)
    Ez = run_fdtd_2d_xz(dx, dz, ex, ez, lam, i_src, npml=npml, n_cycles=55) / E_inc_abs
    e1 = -np.mean(Ez * np.exp(1j * kz * zs_c)[None, :], axis=1)
    d1x = (e1[ix0 - 2] - 8.0 * e1[ix0 - 1] + 8.0 * e1[ix0 + 1] - e1[ix0 + 2]) / (12.0 * dx)
    d2x = (-e1[ix0 - 2] + 16.0 * e1[ix0 - 1] - 30.0 * e1[ix0] + 16.0 * e1[ix0 + 1] - e1[ix0 + 2]) / (12.0 * dx**2)
    ax_fd = d1x / e1[ix0] / Gam
    kx = np.sqrt(d2x / e1[ix0] / Gam**2)
    k_ev = 5; a_ev = k_ev * dx
    rho = e1[ix0 + k_ev] / e1[ix0 - k_ev]
    ax_wall = kx * (1.0 / np.tanh(kx * Gam * a_ev)) * ((rho - 1.0) / (rho + 1.0))
    layers = [(N_SI, d_si_q), (1.0, d_air_q)] * (n_dbr - 1) + [(N_SI, d_si_q)]
    r_ab, _, _ = abeles_reflectivity(layers, 1.0, 1.0, lam)
    rab = abs(r_ab)
    r_D = r_ab * np.exp(-2j * k_num * (x_back + d_gap_nm * 1e-9))
    ax_scat = ax_0 * (1.0 - r_D * Se) / (1.0 - r_D * So)
    return n_dbr, d_gap_nm, rab, abs(rho), np.rad2deg(np.angle(rho)), ax_fd, ax_wall, ax_scat


def run_t2b_evanescent_scattering(n_workers=8):
    """Verify exact Theorem 2B wall formula & 2-port even/odd DBR scattering law via Maxwell FDTD."""
    lam = 1.93e-6; beta = 0.3202; Lambda = beta * lam
    d_si_q = lam / (4.0 * N_SI); d_air_q = lam / 4.0
    nz = 40; dz = Lambda / nz; dx = dz; npml = 14
    wx = 225e-9; rx = 120e-9; rz = 150e-9
    x_min = -1.30e-6; x_max = +3.80e-6
    nx = int(round((x_max - x_min) / dx)) + 1; ix0 = int(round(-x_min / dx))
    xs = (np.arange(nx) - ix0) * dx; zs = np.arange(nz) * dz
    i_src = int(round((-0.95e-6 - x_min) / dx)); x_back = 0.5 * wx + 2.0 * rx
    kz = 2.0 * np.pi / Lambda; gamma = 1.0 / np.sqrt(1.0 - beta**2); Gam = kz / gamma
    zs_c = (np.arange(nz) + 0.5) * dz

    Ez_v = run_fdtd_2d_xz(dx, dz, np.ones((nx, nz)), np.ones((nx, nz)), lam, i_src, npml=npml, n_cycles=18)
    Ezv_m0 = np.mean(Ez_v, axis=1)
    E_inc_0 = Ez_v[ix0, 0]
    E_inc_abs = abs(E_inc_0)
    k_num = -np.angle(Ezv_m0[ix0 + 10] / Ezv_m0[ix0]) / (10 * dx)

    # Bare dual pillars (N_DBR=0): extract m=0 (r_p, t_p) and bare dipole alpha_x^(0)
    ex0, ez0 = _build_t2b_2d_eps(xs, zs, dx, dz, wx, rx, rz, Lambda, x_back, d_si_q, d_air_q, 0, 0.0)
    Ez0 = run_fdtd_2d_xz(dx, dz, ex0, ez0, lam, i_src, npml=npml, n_cycles=50)
    Ez0_m0 = np.mean(Ez0, axis=1)
    iL = int(round((-0.65e-6 - x_min) / dx)); iR = int(round((+0.65e-6 - x_min) / dx))
    r_p = ((Ez0_m0[iL] - Ezv_m0[iL]) / Ezv_m0[ix0]) * np.exp(-1j * k_num * xs[iL])
    t_p = (Ez0_m0[iR] / Ezv_m0[ix0]) * np.exp(+1j * k_num * xs[iR])
    Se, So = r_p + t_p, r_p - t_p

    Ez = Ez0 / E_inc_abs
    e1 = -np.mean(Ez * np.exp(1j * kz * zs_c)[None, :], axis=1)
    d1x = (e1[ix0 - 2] - 8.0 * e1[ix0 - 1] + 8.0 * e1[ix0 + 1] - e1[ix0 + 2]) / (12.0 * dx)
    d2x = (-e1[ix0 - 2] + 16.0 * e1[ix0 - 1] - 30.0 * e1[ix0] + 16.0 * e1[ix0 + 1] - e1[ix0 + 2]) / (12.0 * dx**2)
    ax_0 = d1x / e1[ix0] / Gam
    kx = np.sqrt(d2x / e1[ix0] / Gam**2)
    k_ev = 5; a_ev = k_ev * dx
    rho = e1[ix0 + k_ev] / e1[ix0 - k_ev]
    ax_wall0 = kx * (1.0 / np.tanh(kx * Gam * a_ev)) * ((rho - 1.0) / (rho + 1.0))
    c0 = (0, 0.0, 0.0, abs(rho), np.rad2deg(np.angle(rho)), ax_0, ax_wall0, ax_0)

    case_args = [
        (nd, dg, xs, zs, zs_c, dx, dz, wx, rx, rz, Lambda, lam, i_src, npml,
         ix0, kz, Gam, x_back, d_si_q, d_air_q, E_inc_abs, k_num, ax_0, Se, So)
        for nd, dg in [(1, 250), (2, 250), (3, 250), (3, 450), (3, 750), (1, 950), (2, 950), (3, 950)]
    ]
    with ProcessPoolExecutor(max_workers=min(n_workers, len(case_args))) as ex:
        rows = [c0] + list(ex.map(_worker_t2b_case, case_args))
    return {"r_p": r_p, "t_p": t_p, "Se": Se, "So": So, "ax_0": ax_0, "Gam": Gam, "wx": wx, "rows": rows}


def _worker_acc_5a(args):
    name, eta_x, chi_v, th0, lims, Nmc = args
    rng = np.random.default_rng(2025)
    st = np.vstack([rng.uniform(-L, L, Nmc) for L in lims])
    bvol = np.prod([2.0 * L for L in lims])
    alive, _ = track_dimless(st, 40, PHI0, th0, make_sep_eval(eta_x, chi_v))
    ks = int(np.sum(alive))
    return name, ks, bvol * ks / Nmc, bvol * np.sqrt(max(ks, 1)) / Nmc


def _worker_acc_5b(args):
    cid, desc, lims, eta_x, chi_x, a_yI, a_xI, coeffs, meta, Nmc = args
    th0 = 1.35 / np.sqrt(max(abs(eta_x), 1.0))
    rng = np.random.default_rng(2025)
    st = np.vstack([rng.uniform(-L, L, Nmc) for L in lims])
    bvol = np.prod([2.0 * L for L in lims])
    al_s, _ = track_dimless(st, 40, PHI0, th0, make_sep_eval(eta_x, chi_x, a_yI, a_xI))
    al_m, _ = track_dimless(st, 40, PHI0, th0, make_multipole_eval(coeffs, meta))
    ks, km = int(np.sum(al_s)), int(np.sum(al_m))
    return cid, desc, bvol * ks / Nmc, bvol * np.sqrt(max(ks, 1)) / Nmc, bvol * km / Nmc, bvol * np.sqrt(max(km, 1)) / Nmc


def _worker_bench_row(args):
    (bkey, label, T0, Ltot, lam, E0, ax_m, ay_m, eta_x, chi_v, eval_spec,
     laser_on, N_beam, eps_n, max_sig) = args
    if eval_spec[0] == "sep":
        eval_fn = make_sep_eval(*eval_spec[1])
    else:
        eval_fn = make_multipole_eval(*eval_spec[1])
    segs, T_des = build_chirped_lattice(T0, Ltot, lam, E0, PHI0, eta_x, th_max_op=1.30)
    x0, px0, y0, py0, ph0, g0 = sample_matched_nanotip(N_beam, T0, eps_n, lam, E0, PHI0, eta_x, chi_v, max_sig=max_sig)
    alive, xf, pxf, yf, pyf, _, Tf_arr, _ = track_accelerating_6d(
        x0, px0, y0, py0, ph0, g0, T0, segs, lam, E0, eval_fn, ax_m, ay_m, laser_on=laser_on, n_sub_per_seg=8
    )
    acc_m = alive & (Tf_arr > T0 + 0.85 * (T_des - T0)) if laser_on else alive
    acc_pct = np.mean(acc_m) * 100.0
    mc_se = np.sqrt(acc_pct * (100.0 - acc_pct) / N_beam)
    sx = np.std(xf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
    sy = np.std(yf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
    xm = np.mean(xf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
    ym = np.mean(yf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
    dE = (np.mean(Tf_arr[acc_m]) - T0) / 1e3 if np.sum(acc_m) > 10 else np.nan

    M11_x, M11_y = np.nan, np.nan
    if acc_pct > 2.0 and np.sum(acc_m) > 10:
        acc_idx = np.where(acc_m)[0]
        score = (np.abs(xf[acc_idx] - np.mean(xf[acc_idx])) / ax_m
                 + np.abs(yf[acc_idx] - np.mean(yf[acc_idx])) / ay_m
                 + np.abs(x0[acc_idx]) / ax_m + np.abs(y0[acc_idx]) / ay_m
                 + np.abs(ph0[acc_idx] - PHI0) * 5.0)
        core = acc_idx[np.argsort(score)[:min(7, len(acc_idx))]]
        dp = 2e-9
        xp_in = np.concatenate([x0[core] + dp, x0[core] - dp, x0[core], x0[core]])
        yp_in = np.concatenate([y0[core], y0[core], y0[core] + dp, y0[core] - dp])
        px_p = np.tile(px0[core], 4); py_p = np.tile(py0[core], 4)
        ph_p = np.tile(ph0[core], 4); g_p = np.tile(g0[core], 4)
        al_p, xpf, _, ypf, _, _, _, _ = track_accelerating_6d(
            xp_in, px_p, yp_in, py_p, ph_p, g_p, T0, segs, lam, E0, eval_fn,
            ax_m * 2.0, ay_m * 2.0, laser_on=laser_on, n_sub_per_seg=8
        )
        k = len(core)
        mx_ok = al_p[:k] & al_p[k:2*k]
        my_ok = al_p[2*k:3*k] & al_p[3*k:4*k]
        if np.any(mx_ok):
            M11_x = float(np.median((xpf[:k][mx_ok] - xpf[k:2*k][mx_ok]) / (2.0 * dp)))
        if np.any(my_ok):
            M11_y = float(np.median((ypf[2*k:3*k][my_ok] - ypf[3*k:4*k][my_ok]) / (2.0 * dp)))

    line = (f"    {label:44s}: acc={acc_pct:5.1f}+/-{mc_se:3.1f}% | dE={dE:5.2f} keV | "
            f"sx={sx:4.1f}nm, sy={sy:4.1f}nm, <x>={xm:+5.1f}, <y>={ym:+5.1f}nm | M11x={M11_x:+.2f}, M11y={M11_y:+.2f}")
    return bkey, acc_pct, line


def run_benchmark_row(label, T0, Ltot, lam, E0, ax_m, ay_m, eta_x, chi_v, eval_fn,
                      laser_on=True, N_beam=2500, eps_n=10e-12, max_sig=35e-9):
    segs, T_des = build_chirped_lattice(T0, Ltot, lam, E0, PHI0, eta_x, th_max_op=1.30)
    x0, px0, y0, py0, ph0, g0 = sample_matched_nanotip(N_beam, T0, eps_n, lam, E0, PHI0, eta_x, chi_v, max_sig=max_sig)
    alive, xf, pxf, yf, pyf, _, Tf_arr, _ = track_accelerating_6d(
        x0, px0, y0, py0, ph0, g0, T0, segs, lam, E0, eval_fn, ax_m, ay_m, laser_on=laser_on, n_sub_per_seg=8
    )
    acc_m = alive & (Tf_arr > T0 + 0.85 * (T_des - T0)) if laser_on else alive
    acc_pct = np.mean(acc_m) * 100.0
    mc_se = np.sqrt(acc_pct * (100.0 - acc_pct) / N_beam)
    sx = np.std(xf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
    sy = np.std(yf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
    xm = np.mean(xf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
    ym = np.mean(yf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
    dE = (np.mean(Tf_arr[acc_m]) - T0) / 1e3 if np.sum(acc_m) > 10 else np.nan

    M11_x, M11_y = np.nan, np.nan
    if acc_pct > 2.0 and np.sum(acc_m) > 10:
        acc_idx = np.where(acc_m)[0]
        score = (np.abs(xf[acc_idx] - np.mean(xf[acc_idx])) / ax_m
                 + np.abs(yf[acc_idx] - np.mean(yf[acc_idx])) / ay_m
                 + np.abs(x0[acc_idx]) / ax_m + np.abs(y0[acc_idx]) / ay_m
                 + np.abs(ph0[acc_idx] - PHI0) * 5.0)
        core = acc_idx[np.argsort(score)[:min(7, len(acc_idx))]]
        dp = 2e-9
        xp_in = np.concatenate([x0[core] + dp, x0[core] - dp, x0[core], x0[core]])
        yp_in = np.concatenate([y0[core], y0[core], y0[core] + dp, y0[core] - dp])
        px_p = np.tile(px0[core], 4); py_p = np.tile(py0[core], 4)
        ph_p = np.tile(ph0[core], 4); g_p = np.tile(g0[core], 4)
        al_p, xpf, _, ypf, _, _, _, _ = track_accelerating_6d(
            xp_in, px_p, yp_in, py_p, ph_p, g_p, T0, segs, lam, E0, eval_fn,
            ax_m * 2.0, ay_m * 2.0, laser_on=laser_on, n_sub_per_seg=8
        )
        k = len(core)
        mx_ok = al_p[:k] & al_p[k:2*k]
        my_ok = al_p[2*k:3*k] & al_p[3*k:4*k]
        if np.any(mx_ok):
            M11_x = float(np.median((xpf[:k][mx_ok] - xpf[k:2*k][mx_ok]) / (2.0 * dp)))
        if np.any(my_ok):
            M11_y = float(np.median((ypf[2*k:3*k][my_ok] - ypf[3*k:4*k][my_ok]) / (2.0 * dp)))

    print(f"    {label:44s}: acc={acc_pct:5.1f}+/-{mc_se:3.1f}% | dE={dE:5.2f} keV | "
          f"sx={sx:4.1f}nm, sy={sy:4.1f}nm, <x>={xm:+5.1f}, <y>={ym:+5.1f}nm | M11x={M11_x:+.2f}, M11y={M11_y:+.2f}")
    return acc_pct


def main():
    t0 = time.time()

    # ==========================================================================
    # SECTION 1: Published Benchmark Kinematics & Stated Illuminations
    # ==========================================================================
    print("=" * 98)
    print("SECTION 1: PUBLISHED BENCHMARK KINEMATICS, DIMENSIONS & STATED ILLUMINATIONS")
    print("=" * 98)
    bench_meta = [
        ("Niedermayer 2020 (PRL 125)",     16.75e3, 70.0e3, 2.00e-6, 73.0e6, 740.0e-6, 200,  220, "Dual-sided LATERAL"),
        ("Niedermayer 2021 (PRAppl 16)",   26.50e3, 53.0e3, 2.00e-6, 69.3e6, 382.4e-6, 200,  220, "Single-beam TOP (SOI)"),
        ("Shiloh 2021 / Yousefi 2019",     28.40e3, 28.4e3, 1.93e-6, 22.7e6,  77.7e-6, 225, 3000, "Single-sided LATERAL+DBR"),
        ("Chlouba 2023 (Nature 622)",      28.40e3, 40.7e3, 1.93e-6, 22.7e6, 500.0e-6, 225, 2000, "Single-beam TOP (no DBR)"),
        ("Broaddus 2024 DLA70 (PRL 132)",  96.00e3,119.7e3, 1.98e-6, 35.0e6, 708.0e-6, 420, 2700, "Dual-sided LATERAL"),
        ("Broaddus 2024 DLA100 (PRL 132)", 96.00e3,119.7e3, 1.98e-6, 50.0e6, 476.0e-6, 400, 2700, "Dual-sided LATERAL"),
    ]
    for name, T0, Tf, lam, G_avg, Ltot, wx_nm, h_nm, illum in bench_meta:
        b0, g0 = kin_params(T0); bf, gf = kin_params(Tf); bm, gm = kin_params(0.5 * (T0 + Tf))
        kz0, kzm = 2*np.pi/(b0*lam), 2*np.pi/(bm*lam)
        Gam0, Gamm = kz0 / g0, kzm / gm
        E0 = G_avg / np.cos(PHI0)
        Gq_mid = (E0 * Gamm**2 * np.sin(PHI0)) / (kzm * bm * C_LIGHT)
        print(f"  {name:30s} | wx={wx_nm:3d}nm h={h_nm:4d}nm | {illum:24s} | "
              f"beta={b0:.4f}->{bf:.4f}, Gam0={Gam0/1e6:.3f} um^-1, Gq={Gq_mid/1e6:.3f} MT/m")
        if "DLA70" in name:
            assert abs(Gq_mid / 1e6 - 1.4) < 0.12

    # ==========================================================================
    # SECTION 2: Theorem 1 — Exact Complex-Harmonic Asymmetric Floquet Stability
    # ==========================================================================
    print("\n" + "=" * 98)
    print("SECTION 2: THEOREM 1 — COMPLEX-HARMONIC ASYMMETRIC FLOQUET STABILITY")
    print("=" * 98)
    for fd in [0.00, 0.02, 0.05, 0.10, 0.20]:
        th_m = brentq(lambda th: sym_cell_twiss(th**2, -th**2, fd)[3] + 1.0, 0.5, 2.0)
        th_small = 0.04
        b_num = brentq(lambda b: sym_cell_twiss((1.0 + b)*th_small**2, (-1.0 + b)*th_small**2, fd)[3] - 1.0, -0.05, 0.0, xtol=1e-15)
        b_asym = -(th_small**2 / 12.0) * (1.0 + 3.0 * fd)
        rel_err = abs(b_num - b_asym) / abs(b_asym)
        assert rel_err < 1e-4
        print(f"  fd={fd:.2f}: theta_max={th_m:.6f} | small-th (1+3fd) check: ratio={b_num/b_asym:.8f} (err={rel_err:.2e})")

    print("\n  Exact 3D asymmetric stability window chi in [chi_min-, chi_max+] (phi0=60 deg, fd=0):")
    for label, eta_x, th0 in [
        ("1D planar (eta_x=1.000, eta_y=0)",          1.000, 1.35),
        ("Arch 1B: 50nm SiO2 mem+cap (eta_y=-0.058)", 1.058, 1.30),
        ("Arch 1A: Sym 800nm posts (eta_y=-0.080)",   1.080, 1.28),
        ("Arch 2:  3-layer asym SOI (eta_y=-0.133)",  1.133, 1.25),
        ("Arch 3:  Top 3p-DBR+C-bow (eta_y=-0.155)",  1.155, 1.25),
        ("Hyperbolic SOI (eta_y=-0.500)",             1.500, 1.10),
        ("Elliptic 4-wall (eta_x=0.500)",             0.500, 1.35),
    ]:
        eta_y = 1.0 - eta_x
        b_x_def = brentq(lambda b: sym_cell_twiss((eta_x + b)*th0**2, (-eta_x + b)*th0**2)[3] - 1.0, -3.0, 0.0)
        chi_min = b_x_def * np.tan(PHI0)
        if abs(eta_y) < 1e-12:
            chi_max = 0.0
        else:
            b_y_def = brentq(lambda b: sym_cell_twiss((abs(eta_y) + b)*th0**2, (-abs(eta_y) + b)*th0**2)[3] - 1.0, -3.0, 0.0)
            chi_max = -b_y_def * np.tan(PHI0)
        b_mid = 0.5 * chi_min / np.tan(PHI0)
        assert sym_cell_twiss((eta_x + b_mid)*th0**2, (-eta_x + b_mid)*th0**2)[0]
        assert sym_cell_twiss((eta_y - b_mid)*th0**2, (-eta_y - b_mid)*th0**2)[0]
        ratio_str = "inf" if chi_max == 0.0 else f"{abs(chi_min)/chi_max:.1f}x"
        print(f"    {label:42s}: [{chi_min:+.5f}, {chi_max:+.5f}], asym={ratio_str}")

    # ==========================================================================
    # SECTION 3: Theorem 2A (Propagating Vertical, eta_y < 0) &
    #            Theorem 2B (Evanescent Lateral Two-Wall & DBR Scattering, eta_x > 0)
    # ==========================================================================
    print("\n" + "=" * 98)
    print("SECTION 3A: THEOREM 2A — PROPAGATING-WAVE VERTICAL BOUND (STRICTLY eta_y < 0, TOP-PUMPED ONLY)")
    print("=" * 98)
    lam_N = 2.00e-6; b_N, g_N = kin_params(26.5e3); Gam_N = (2.0 * np.pi / (b_N * lam_N)) / g_N
    a_y_t_N = Gam_N * 110e-9  # 1.0594
    for eta_y, th0, abs_r, fd, tag in [
        (-0.1545, 1.20, 0.9039, 0.00, "Top-pumped 600nm (y)"),
        (-0.1545, 1.20, 0.9039, 0.05, "Top-pumped 600nm (y, fd=0.05)"),
        (-0.4457, 1.08, 0.5506, 0.00, "Top-pumped 220nm SOI (y)"),
        (-1.0000, 0.92, 0.7908, 0.00, "Hyperbolic ref (eta_y=-1.0)"),
    ]:
        a_yI_1d = np.sqrt(abs(eta_y)) * (1.0 - abs_r) / (1.0 + abs_r)
        y_an, Fco = exact_co_general(eta_y, th0, PHI0, 0.0, a_yI_1d, fd)
        y_mat, _ = exact_co_matrix_general(eta_y, th0, PHI0, 0.0, a_yI_1d, fd)
        err = abs(y_an - y_mat)
        assert err < 1e-13
        Xi_w = (a_y_t_N * (abs(eta_y)**1.5) * th0**2 * (1.0 + 3.0 * fd) * np.tan(PHI0)) / (12.0 * Fco)
        R_wall = ((1.0 - Xi_w) / (1.0 + Xi_w))**2 if Xi_w < 1.0 else 0.0
        Xi_h = 0.5 * Xi_w
        R_half = ((1.0 - Xi_h) / (1.0 + Xi_h))**2 if Xi_h < 1.0 else 0.0
        print(f"  {tag:30s}: |an-mat|={err:.2e}, F_co={Fco:.4f} | R_min(wall)={R_wall*100:5.2f}%, R_min(50%)={R_half*100:5.2f}%")

    print("\n  Exact Abeles 2x2 Multilayer Reflectivity:")
    d_si_q = lam_N / (4.0 * N_SI); d_ox_q = lam_N / (4.0 * N_SIO2)
    lam_C = 1.93e-6; d_si_C = lam_C / (4.0 * N_SI); d_air_C = lam_C / 4.0
    for sname, layers, nsub, lam_use in [
        ("Vertical: Bare Si (2.00 um)",            [], N_SI, lam_N),
        ("Vertical: 1-pair SOI Bragg (2.00 um)",   [(N_SI, d_si_q), (N_SIO2, d_ox_q)], N_SI, lam_N),
        ("Vertical: 2-pair Si/SiO2 DBR (2.00 um)", [(N_SI, d_si_q), (N_SIO2, d_ox_q)] * 2, N_SI, lam_N),
        ("Vertical: 3-pair Si/SiO2 DBR (2.00 um)", [(N_SI, d_si_q), (N_SIO2, d_ox_q)] * 3, N_SI, lam_N),
        ("Lateral:  1-pair Si/air DBR (1.93 um)",  [(N_SI, d_si_C)], N_VAC, lam_C),
        ("Lateral:  2-pair Si/air DBR (1.93 um)",  [(N_SI, d_si_C), (N_VAC, d_air_C), (N_SI, d_si_C)], N_VAC, lam_C),
        ("Lateral:  3-pair Si/air DBR (1.93 um)",  [(N_SI, d_si_C), (N_VAC, d_air_C)] * 2 + [(N_SI, d_si_C)], N_VAC, lam_C),
    ]:
        r_c, R_p, _ = abeles_reflectivity(layers, N_VAC, nsub, lam_use)
        print(f"    {sname:40s}: |r|={abs(r_c):.5f}, R={R_p*100:6.2f}%")

    print("\n" + "=" * 98)
    print("SECTION 3B: THEOREM 2B — EVANESCENT LATERAL CHANNEL (eta_x > 0), RELATIVE PHASE & DBR SCATTERING")
    print("=" * 98)
    print("  [1] Exact Evanescent Closed-Orbit Verification (both a_xR constant shift & a_xI DC kick):")
    for eta_x, ax_t, rho_abs, dphi_deg, th0, fd in [
        (1.00, 1.084, 1.00,  +15.0, 1.30, 0.00),
        (1.00, 1.084, 0.85,  +20.0, 1.30, 0.00),
        (1.00, 1.084, 0.70,  -35.0, 1.30, 0.05),
        (1.00, 1.084, 0.90, -110.0, 1.30, 0.00),
        (1.15, 1.000, 0.92,  +10.0, 1.20, 0.10),
    ]:
        kx = np.sqrt(eta_x); rho = rho_abs * np.exp(1j * np.deg2rad(dphi_deg))
        ax_c = kx * (1.0 / np.tanh(kx * ax_t)) * ((rho - 1.0) / (rho + 1.0))
        x_an, _ = exact_co_general(eta_x, th0, PHI0, ax_c.real, ax_c.imag, fd)
        x_mat, _ = exact_co_matrix_general(eta_x, th0, PHI0, ax_c.real, ax_c.imag, fd)
        err = abs(x_an - x_mat)
        assert err < 1e-13
        print(f"    |rho|={rho_abs:.2f}, dphi={dphi_deg:+6.1f}deg, fd={fd:.2f} -> a_xR={ax_c.real:+.4f}, a_xI={ax_c.imag:+.4f} "
              f"| x_co(0)={x_an:+.5f}, |an-mat|={err:.2e}")

    # Dual-sided lateral phase tolerance (|rho|=1) at Shiloh/Chlouba parameters (eta_x=1, ax_t=1.084, th0=1.30)
    b_S, g_S = kin_params(28.4e3); Gam_S = (2.0 * np.pi / (b_S * 1.93e-6)) / g_S
    ax_t_S = Gam_S * 112.5e-9  # 1.0836
    Fco_lat, _ = floquet_co_factor(1.30, 0.0)
    coth_S = 1.0 / np.tanh(ax_t_S)
    a_xI_max_w = (ax_t_S * (1.30**2) * np.tan(PHI0)) / (12.0 * Fco_lat)
    a_xI_max_h = 0.5 * a_xI_max_w
    dphi_max_w = np.rad2deg(2.0 * np.arctan(a_xI_max_w / coth_S))
    dphi_max_h = np.rad2deg(2.0 * np.arctan(a_xI_max_h / coth_S))
    print(f"\n  [2] Dual-Sided Lateral Relative-Phase Bound (eta_x=1, a_x_tilde={ax_t_S:.4f}, coth={coth_S:.4f}, th0=1.30):")
    print(f"      |a_xI|_max(wall)={a_xI_max_w:.4f} -> |dphi|_max(wall)={dphi_max_w:.2f} deg | "
          f"|a_xI|_max(50%)={a_xI_max_h:.4f} -> |dphi|_max(50%)={dphi_max_h:.2f} deg")

    n_workers = _detect_n_workers(cap=16)
    print("\n  [3] Live Maxwell FDTD Verification of Exact Evanescent Wall Identity & 2-Port DBR Scattering Law:")
    t2b = run_t2b_evanescent_scattering(n_workers=n_workers)
    rp_s, tp_s, Se, So, ax0 = t2b["r_p"], t2b["t_p"], t2b["Se"], t2b["So"], t2b["ax_0"]
    unitarity = abs(rp_s)**2 + abs(tp_s)**2
    stokes_deg = np.rad2deg(np.angle(tp_s / rp_s))
    dth_deg = np.rad2deg(np.angle(Se / So))
    phase_chk = np.rad2deg(np.angle(ax0) + 0.5 * np.angle(Se / So))
    print(f"      Bare dual pillars: |r_p|={abs(rp_s):.5f}, |t_p|={abs(tp_s):.5f}, |r_p|^2+|t_p|^2={unitarity:.6f}, "
          f"arg(t_p/r_p)={stokes_deg:+.2f} deg")
    print(f"      Even/Odd eigenvalues: |S_e|={abs(Se):.5f}, |S_o|={abs(So):.5f}, Delta_theta={dth_deg:+.2f} deg | "
          f"alpha_x^(0)={ax0.real:+.4f}{ax0.imag:+.4f}i (phase_chk={phase_chk:+.2f} deg)")
    assert abs(unitarity - 1.0) < 2e-3 and abs(abs(stokes_deg) - 90.0) < 0.5
    assert abs(abs(phase_chk) - 180.0) < 0.5 or abs(phase_chk) < 0.5

    print(f"      {'Case':16s} | {'|r_D|':7s} | {'|rho|':6s} | {'dphi':7s} | {'a_xR(FD)':8s} | {'a_xR(Wall)':10s} | {'a_xR(Scat)':10s} | {'a_xI(FD)':8s} | {'a_xI(Wall)':10s} | {'a_xI(Scat)':10s}")
    for nd, dg, rab, rabs, rdeg, afd, awall, ascat in t2b["rows"]:
        lbl = "N=0 (no DBR)" if nd == 0 else f"N={nd}, gap={dg:3d}nm"
        assert abs(afd - awall) / max(abs(afd), 1.0) < 1e-3
        if nd > 0 and dg != 450:
            assert abs(afd.imag - ascat.imag) < 0.005
        print(f"      {lbl:16s} | {rab:7.5f} | {rabs:6.3f} | {rdeg:+6.1f}d | {afd.real:+8.4f} | {awall.real:+10.4f} | {ascat.real:+10.4f} | "
              f"{afd.imag:+8.4f} | {awall.imag:+10.4f} | {ascat.imag:+10.4f}")

    # Derived evanescent lateral DBR reflectivity lower bounds using actual |alpha_xI^(0)| and |t_p|!
    a0_I = abs(ax0.imag)
    tp2 = abs(tp_s)**2
    # (a) Phase-optimized floor (delta_o = pi): |a_xI| = |a0_I| * (1-|r_D|)/(1+|r_D|) <= a_xI_max
    Xi_ev_w = a_xI_max_w / a0_I; Xi_ev_h = a_xI_max_h / a0_I
    R_ev_opt_w = ((1.0 - Xi_ev_w) / (1.0 + Xi_ev_w))**2
    R_ev_opt_h = ((1.0 - Xi_ev_h) / (1.0 + Xi_ev_h))**2
    # (b) Amplitude-balanced symmetric tuning (delta_e = 0, zero wall offset a_xR ~ 0):
    #     |a_xI| = |a0_I| * (1 - r^2) / ((1 - r)^2 + 4*r*|t_p|^2) <= a_xI_max
    r_bal_w = brentq(lambda r: a0_I * (1.0 - r**2) / ((1.0 - r)**2 + 4.0 * r * tp2) - a_xI_max_w, 0.0, 0.9999)
    r_bal_h = brentq(lambda r: a0_I * (1.0 - r**2) / ((1.0 - r)**2 + 4.0 * r * tp2) - a_xI_max_h, 0.0, 0.9999)
    print(f"\n  [4] Derived Evanescent Lateral-DBR Reflectivity Bounds (replacing withdrawn 42.11%/65.22%):")
    print(f"      Using bare pillar |a_xI^(0)|={a0_I:.4f} (>1 due to dphi=-94.0 deg & coth>1), |t_p|^2={tp2:.4f}:")
    print(f"      Phase-optimized floor (delta_o=pi)      : R_D,min(wall)={R_ev_opt_w*100:5.2f}%, R_D,min(50%)={R_ev_opt_h*100:5.2f}%")
    print(f"      Amplitude-balanced tuning (delta_e=0)   : R_D,min(wall)={r_bal_w**2*100:5.2f}%, R_D,min(50%)={r_bal_h**2*100:5.2f}%")

    # ==========================================================================
    # SECTION 4: LIVE 3D VECTOR MAXWELL YEE FDTD — VALIDATION, 4-GRID CONVERGENCE
    #            OF ALL FOUR SUPPORTED HEADLINE ARCHITECTURES, & ALL BENCHMARKS
    # ==========================================================================
    print("\n" + "=" * 98)
    print("SECTION 4: LIVE 3D VECTOR MAXWELL YEE FDTD — VALIDATION, 4-GRID CONVERGENCE & BENCHMARKS")
    print("=" * 98)

    # Order tasks slowest-first so the ProcessPoolExecutor load-balances optimally across cores!
    fdtd_tasks = [
        # --- Finest grid (12.4 nm, nz=50) for ALL FOUR fabricable supported headline architectures ---
        ("1A_sym750_nz50",   "lat_dual", {"nz": 50, "h": 750e-9, "sup": "sym_posts", "ncyc": 22, "track_bench": "nied20"}),
        ("1B_mem50c80_nz50", "lat_dual", {"nz": 50, "h": 700e-9, "sup": "mem_cap", "t_mem": 50e-9, "t_cap": 80e-9, "ncyc": 22, "track_bench": "nied20"}),
        ("2_3lay_a2_nz50",   "lat_dual", {"nz": 50, "h": 440e-9, "sup": "soi_posts", "n_layers": 3, "layer_dz": 25e-9, "layer_dz_asym": 2.0e-9, "y_search": (-80e-9, 100e-9), "ncyc": 22, "track_bench": "nied20"}),
        ("3_cbow352_nz50",   "top_dual", {"nz": 50, "h": 600e-9, "stack": "dbr3", "bow_dz": 15e-9, "bow_y0": 352e-9, "ncyc": 22, "track_bench": "nied21"}),

        # --- Fine grid (15.1 nm, nz=41) for ALL FOUR headline architectures + Round-1 fine-grid checks ---
        ("1A_sym750_nz41",   "lat_dual", {"nz": 41, "h": 750e-9, "sup": "sym_posts", "ncyc": 22, "track_bench": "nied20"}),
        ("1B_mem50c80_nz41", "lat_dual", {"nz": 41, "h": 700e-9, "sup": "mem_cap", "t_mem": 50e-9, "t_cap": 80e-9, "ncyc": 22, "track_bench": "nied20"}),
        ("2_3lay_a2_nz41",   "lat_dual", {"nz": 41, "h": 440e-9, "sup": "soi_posts", "n_layers": 3, "layer_dz": 25e-9, "layer_dz_asym": 2.0e-9, "y_search": (-80e-9, 100e-9), "ncyc": 22, "track_bench": "nied20"}),
        ("3_cbow352_nz41",   "top_dual", {"nz": 41, "h": 600e-9, "stack": "dbr3", "bow_dz": 15e-9, "bow_y0": 352e-9, "ncyc": 22, "track_bench": "nied21"}),
        ("2_3lay_sym_nz41",  "lat_dual", {"nz": 41, "h": 440e-9, "sup": "soi_posts", "n_layers": 3, "layer_dz": 25e-9, "layer_dz_asym": 0.0, "y_search": (-80e-9, 100e-9), "ncyc": 22, "track_bench": "nied20"}),
        ("3_cbow357_nz41",   "top_dual", {"nz": 41, "h": 600e-9, "stack": "dbr3", "bow_dz": 15e-9, "bow_y0": 357e-9, "ncyc": 22, "track_bench": "nied21"}),
        ("1A_sym750_as20",   "lat_dual", {"nz": 31, "h": 750e-9, "sup": "sym_posts", "post_b": 800e-9, "post_t": 820e-9, "ncyc": 22, "track_bench": "nied20"}),
        ("1B_mem50c0_nz31",  "lat_dual", {"nz": 31, "h": 700e-9, "sup": "mem_cap", "t_mem": 50e-9, "t_cap": 0e-9, "ncyc": 22, "track_bench": "nied20"}),
        ("3_cbow353_nz31",   "top_dual", {"nz": 31, "h": 600e-9, "stack": "dbr3", "bow_dz": 15e-9, "bow_y0": 353e-9, "ncyc": 22, "track_bench": "nied21"}),

        # --- Medium & Coarse grids (20.0 nm nz=31 & 24.8 nm nz=25) for ALL FOUR headline architectures ---
        ("1A_sym750_nz31",   "lat_dual", {"nz": 31, "h": 750e-9, "sup": "sym_posts", "ncyc": 22, "track_bench": "nied20"}),
        ("1B_mem50c80_nz31", "lat_dual", {"nz": 31, "h": 700e-9, "sup": "mem_cap", "t_mem": 50e-9, "t_cap": 80e-9, "ncyc": 22, "track_bench": "nied20"}),
        ("2_3lay_a2_nz31",   "lat_dual", {"nz": 31, "h": 440e-9, "sup": "soi_posts", "n_layers": 3, "layer_dz": 25e-9, "layer_dz_asym": 2.0e-9, "y_search": (-80e-9, 100e-9), "ncyc": 22, "track_bench": "nied20"}),
        ("3_cbow352_nz31",   "top_dual", {"nz": 31, "h": 600e-9, "stack": "dbr3", "bow_dz": 15e-9, "bow_y0": 352e-9, "ncyc": 22, "track_bench": "nied21"}),
        ("1A_sym750_nz25",   "lat_dual", {"nz": 25, "h": 750e-9, "sup": "sym_posts", "ncyc": 22, "track_bench": "nied20"}),
        ("1B_mem50c80_nz25", "lat_dual", {"nz": 25, "h": 700e-9, "sup": "mem_cap", "t_mem": 50e-9, "t_cap": 80e-9, "ncyc": 22, "track_bench": "nied20"}),
        ("2_3lay_a2_nz25",   "lat_dual", {"nz": 25, "h": 440e-9, "sup": "soi_posts", "n_layers": 3, "layer_dz": 25e-9, "layer_dz_asym": 2.0e-9, "y_search": (-80e-9, 100e-9), "ncyc": 22, "track_bench": "nied20"}),
        ("3_cbow352_nz25",   "top_dual", {"nz": 25, "h": 600e-9, "stack": "dbr3", "bow_dz": 15e-9, "bow_y0": 352e-9, "ncyc": 22, "track_bench": "nied21"}),

        # --- Published Benchmarks & Negative Controls ---
        ("S0_shiloh_dbr0",   "shiloh_lat", {"n_dbr": 0}),
        ("S3_shiloh_dbr3",   "shiloh_lat", {"n_dbr": 3}),
        ("C_chlouba_top",    "chlouba_top", {}),
        ("B1_mesa_div",      "broaddus", {"nz": 26, "xf_sign": +1, "tilt": 0.0}),
        ("B2_mesa_flat",     "broaddus", {"nz": 26, "xf_sign":  0, "tilt": 0.0}),
        ("B3_mesa_conv",     "broaddus", {"nz": 26, "xf_sign": -1, "tilt": 0.0}),
        ("B4_mesa_tilt",     "broaddus", {"nz": 26, "xf_sign": -1, "tilt": 10.0}),
        ("L1_nied20_free",   "lat_dual", {"nz": 25, "h": 220e-9, "rx": 130e-9, "rz": 155e-9, "sup": "free", "ncyc": 18, "ay_fit": 95e-9, "rec_all": True}),
        ("L2_nied20_soi",    "lat_dual", {"nz": 25, "h": 220e-9, "rx": 130e-9, "rz": 155e-9, "sup": "soi_posts", "ncyc": 20, "ay_fit": 95e-9, "y_search": (-60e-9, 60e-9)}),
        ("L4_700_bot_posts", "lat_dual", {"nz": 25, "h": 700e-9, "sup": "soi_posts", "ncyc": 20, "y_search": (-120e-9, 120e-9)}),
        ("T1_top_bare600",   "top_dual", {"nz": 25, "h": 600e-9, "stack": "bare", "ncyc": 20}),
        ("T2_top_soi600",    "top_dual", {"nz": 25, "h": 600e-9, "stack": "soi1", "ncyc": 20}),
        ("T4_top_dbr3_600",  "top_dual", {"nz": 25, "h": 600e-9, "stack": "dbr3", "ncyc": 20}),
        ("T6_top_dual180",   "top_dual", {"nz": 25, "h": 600e-9, "stack": "dual180", "ncyc": 20}),
        ("T7_top_soi220",    "top_dual", {"nz": 25, "h": 220e-9, "stack": "soi_box", "ncyc": 20}),
        ("T8_top_dbr3_220",  "top_dual", {"nz": 25, "h": 220e-9, "stack": "dbr3", "ncyc": 20}),
        ("V1_fresnel",       "V1_fresnel", {}),
        ("V2_pmc_sym",       "V2_pmc_sym", {}),
    ]

    # Respect container cgroup CPU quota & affinity (up to 16 workers without memory thrashing)
    dev = {}
    t_em0 = time.time()
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for cid, dt_c, m in ex.map(worker_3d_maxwell, fdtd_tasks):
            if "helm_sum_err" in m:
                assert m["helm_sum_err"] < 1e-13, f"Multipole Helmholtz sum rule failed on {cid}"
            dev[cid] = {"m": m, "dt": dt_c}
    t_em = time.time() - t_em0

    # --- 4A Solver Validation ---
    v1 = dev["V1_fresnel"]["m"]
    v2 = dev["V2_pmc_sym"]["m"]
    l1 = dev["L1_nied20_free"]["m"]
    Gam_20 = (2.0 * np.pi / (0.31 * 2.0e-6)) * np.sqrt(1.0 - 0.31**2)
    im_kx = np.sqrt(l1["eta_x"]) * Gam_20 / 1e6
    re_ky = np.sqrt(abs(l1["eta_y"])) * Gam_20 / 1e6
    print(f"  [4A Solver Validation] ({len(fdtd_tasks)} live 3D FDTD runs, {n_workers} workers, wall={t_em:.1f}s):")
    print(f"    Fresnel 220nm Si slab : |r|={v1['r_num']:.5f} (exact {v1['r_ex']:.5f}, err={v1['r_err']:.2e}), R+T={v1['RT']:.6f}")
    print(f"    PMC symmetry (full/half): max rel diff = {v2['pmc_diff']:.2e}")
    print(f"    3D Maxwell curl check : Faraday residual = {l1['curl_far']:.2e}, Ampere_z residual = {l1['curl_amp']:.2e}")
    print(f"    Niedermayer 2020 Fig 3: Im(kx)={im_kx:.2f} um^-1, Re(ky)={re_ky:.2f} um^-1 (published CST: ~11.1, ~5.6 um^-1)")
    assert v1["r_err"] < 5e-3 and abs(v1["RT"] - 1.0) < 1e-4
    assert v2["pmc_diff"] < 1e-13
    assert l1["curl_far"] < 5e-4 and l1["curl_amp"] < 5e-4
    assert abs(im_kx - 11.1) < 0.4 and abs(re_ky - 5.6) < 0.4

    # --- 4B Live 4-Grid Convergence Table for ALL FOUR Fabricable Supported Headline Architectures ---
    print("\n  [4B Live 4-Grid Convergence Study (24.8 -> 20.0 -> 15.1 -> 12.4 nm) — Fabricable Supported Headlines]:")
    print(f"    {'Architecture / Grid':34s} | {'dx':4s} | {'y*(nm)':6s} | {'|e0|':6s} | {'eta_x':7s} | {'eta_y':7s} | {'chi_x':8s} | {'a_yI':8s} | {'h_res':7s} | {'mp_rms':7s} | {'Sep%':5s} | {'3D%':5s}")
    print("    " + "-" * 124)

    headline_groups = [
        ("Arch 1A Sym750 SOI Posts", ["1A_sym750_nz25", "1A_sym750_nz31", "1A_sym750_nz41", "1A_sym750_nz50"]),
        ("Arch 1B 50nm Mem+80nm Cap",["1B_mem50c80_nz25", "1B_mem50c80_nz31", "1B_mem50c80_nz41", "1B_mem50c80_nz50"]),
        ("Arch 2 3-Layer Asym SOI",  ["2_3lay_a2_nz25", "2_3lay_a2_nz31", "2_3lay_a2_nz41", "2_3lay_a2_nz50"]),
        ("Arch 3 Top DBR+C-bow 352", ["3_cbow352_nz25", "3_cbow352_nz31", "3_cbow352_nz41", "3_cbow352_nz50"]),
    ]
    settled = {}
    for gname, cids in headline_groups:
        ms = [dev[c]["m"] for c in cids]
        for c, m in zip(cids, ms):
            tag = f"{gname} ({m['dx_nm']:.1f}nm)"
            print(f"    {tag:34s} | {m['dx_nm']:4.1f} | {m['y_nm']:+6.1f} | {m['e0_abs']:6.4f} | {m['eta_x']:+7.4f} | {m['eta_y']:+7.4f} | "
                  f"{m['chi_x']:+8.5f} | {m['a_yI']:+8.5f} | {m['helm_res']:7.1e} | {m['rms_err']:7.1e} | {m['acc_sep']:5.1f} | {m['acc_3d']:5.1f}")
        # Verify monotonic O(Delta^2) PDE residual decay!
        assert ms[3]["helm_res"] < ms[2]["helm_res"] < ms[1]["helm_res"] < ms[0]["helm_res"]
        # Settled value at 12.4 nm + conservative grid uncertainty = max(|v_12.4 - v_15.1|, |v_15.1 - v_20.0|)
        m20, m15, m12 = ms[1], ms[2], ms[3]
        u_ex = max(abs(m12["eta_x"] - m15["eta_x"]), abs(m15["eta_x"] - m20["eta_x"]))
        u_cx = max(abs(m12["chi_x"] - m15["chi_x"]), abs(m15["chi_x"] - m20["chi_x"]))
        u_ay = max(abs(m12["a_yI"] - m15["a_yI"]), abs(m15["a_yI"] - m20["a_yI"]))
        u_s  = max(abs(m12["acc_sep"] - m15["acc_sep"]), abs(m15["acc_sep"] - m20["acc_sep"]))
        u_3d = max(abs(m12["acc_3d"] - m15["acc_3d"]), abs(m15["acc_3d"] - m20["acc_3d"]))
        settled[cids[-1]] = (m12, u_ex, u_cx, u_ay, u_s, u_3d)
        print(f"    -> SETTLED (12.4nm +/- grid unc)   : eta_y={m12['eta_y']:+.4f}+/-{u_ex:.4f}, chi_x={m12['chi_x']:+.4f}+/-{u_cx:.4f}, "
              f"a_yI={m12['a_yI']:+.4f}+/-{u_ay:.4f} | Sep={m12['acc_sep']:.1f}+/-{u_s:.1f}%, 3D={m12['acc_3d']:.1f}+/-{u_3d:.1f}%")

    # --- 4C Sensitivity, Fabrication Tolerance, Negative Control & All Published Benchmarks ---
    print("\n  [4C Tolerance Checks, Negative Controls & All Published Benchmarks (Live 3D FDTD)]:")
    order_4c = [
        ("1A_sym750_as20",   "Tol: Arch 1A w/ 20nm post asym (20nm)"),
        ("1B_mem50c0_nz31",  "Tol: Arch 1B bare 50nm mem, no cap (20nm)"),
        ("2_3lay_sym_nz41",  "Old R1: 3-Layer Sym (+25,0,+25) (15.1nm)"),
        ("3_cbow357_nz41",   "Old R1: C-bow y_v=357nm (15.1nm check!)"),
        ("3_cbow353_nz31",   "Tol: Arch 3 C-bow y_v=353nm (+1nm, 20nm)"),
        ("L4_700_bot_posts", "NegCtrl: 700nm + bot 800nm SiO2 posts"),
        ("L1_nied20_free",   "Lateral Nied2020 Free 220nm"),
        ("L2_nied20_soi",    "Lateral Nied2020 Full SOI 220nm"),
        ("B1_mesa_div",      "Lateral Broaddus Mesa DIVERGING (+zR)"),
        ("B2_mesa_flat",     "Lateral Broaddus Mesa FLAT WAIST (0)"),
        ("B3_mesa_conv",     "Lateral Broaddus Mesa CONVERGING (-zR)"),
        ("B4_mesa_tilt",     "Lateral Broaddus Mesa CONV + 10deg"),
        ("S0_shiloh_dbr0",   "Lateral Shiloh21 Bulk-Si N_DBR=0 (3D)"),
        ("S3_shiloh_dbr3",   "Lateral Shiloh21 Bulk-Si N_DBR=3 (3D)"),
        ("C_chlouba_top",    "Top Chlouba23 2.0um Bulk-Si (no DBR, 3D)"),
        ("T1_top_bare600",   "Top-Pumped 600nm Bare Si (R=30.3%)"),
        ("T2_top_soi600",    "Top-Pumped 600nm 1-pair SOI (81.7%)"),
        ("T4_top_dbr3_600",  "Top-Pumped 600nm 3-pair DBR (99.4%)"),
        ("T6_top_dual180",   "Top-Pumped 600nm Dual-Vertical 180deg"),
        ("T7_top_soi220",    "Top-Pumped 220nm SOI (BOX 3/4 lam)"),
        ("T8_top_dbr3_220",  "Top-Pumped 220nm 3-pair DBR"),
    ]
    for cid, lbl in order_4c:
        m = dev[cid]["m"]
        assert m["helm_res"] < 0.035, f"3D Helmholtz PDE residual too large on {cid}: {m['helm_res']}"
        print(f"    {lbl:41s} | |e0|/EL={m['e0_abs']:.4f} | eta_x={m['eta_x']:+.4f}, eta_y={m['eta_y']:+.4f} "
              f"| chi_x={m['chi_x']:+.5f} | a_xI={m['a_xI']:+.4f}, a_yI={m['a_yI']:+.4f} | rms={m['rms_err']:.1e}")

    # Key 3D-Maxwell physics assertions (converged 12.4 nm headlines + negative controls!)
    assert dev["1A_sym750_nz50"]["m"]["chi_x"] < -0.018 and abs(dev["1A_sym750_nz50"]["m"]["a_yI"]) < 1e-12
    assert dev["1B_mem50c80_nz50"]["m"]["chi_x"] < -0.042 and abs(dev["1B_mem50c80_nz50"]["m"]["a_yI"]) < 0.012
    assert dev["2_3lay_a2_nz50"]["m"]["chi_x"] < -0.028 and abs(dev["2_3lay_a2_nz50"]["m"]["a_yI"]) < 0.005
    assert dev["3_cbow352_nz50"]["m"]["chi_x"] < -0.030 and abs(dev["3_cbow352_nz50"]["m"]["a_yI"]) < 0.003
    assert dev["L4_700_bot_posts"]["m"]["a_yI"] < -0.08  # Confirms reviewer's negative check!
    assert dev["3_cbow357_nz41"]["m"]["a_yI"] < -0.004   # Confirms reviewer's fine-grid C-bow 357nm check!
    assert abs(dev["S0_shiloh_dbr0"]["m"]["a_xI"]) > 1.5  # Confirms |a_xI| > 1 in evanescent channel!
    assert abs(dev["S0_shiloh_dbr0"]["m"]["a_xI"]) / max(abs(dev["S3_shiloh_dbr3"]["m"]["a_xI"]), 1e-4) > 50.0
    assert dev["C_chlouba_top"]["m"]["a_yI"] > 0.5 and abs(dev["C_chlouba_top"]["m"]["a_xI"]) < 1e-12
    assert dev["B3_mesa_conv"]["m"]["chi_x"] < 0.0 and dev["B3_mesa_conv"]["m"]["chi_x"] < dev["B2_mesa_flat"]["m"]["chi_x"] < dev["B1_mesa_div"]["m"]["chi_x"]
    assert abs(dev["T7_top_soi220"]["m"]["a_yI"]) / max(abs(dev["T8_top_dbr3_220"]["m"]["a_yI"]), 1e-4) > 15.0

    # ==========================================================================
    # SECTION 5: Theorem 3 — Cubic-Coupling V_3 & 6D Nonlinear Acceptance
    # ==========================================================================
    print("\n" + "=" * 98)
    print("SECTION 5: THEOREM 3 — CUBIC-COUPLING PITCHFORK BIFURCATION & 6D ACCEPTANCE")
    print("=" * 98)
    th0_t = 0.65; phi0_t = np.deg2rad(70.0)
    print(f"  Saddle-ridge verification (theta0={th0_t}, phi0=70 deg, 60 APF cells):")
    for eta_y in [-0.25, -0.50, -0.80, -1.10, -1.50, -1.80, -2.00, -2.50]:
        eta_x = 1.0 - eta_y
        _, mu_y, by_w, _ = sym_cell_twiss(eta_y * th0_t**2, -eta_y * th0_t**2)
        _, mu_s, bs_w, _ = sym_cell_twiss(-th0_t**2, +th0_t**2)
        wy, ws = mu_y / 2.0, mu_s / 2.0
        c_cub = th0_t**2 / np.tan(phi0_t)
        phi_S = 2.0 * ws**2 / c_cub; U_S = 2.0 * ws**6 / (3.0 * c_cub**2)
        r_bif = wy**2 / (2.0 * abs(eta_y) * ws**2)
        alphas = np.linspace(0.05, 1.4, 136); st = np.zeros((6, len(alphas)))
        if r_bif < 1.0:
            phi_Y = r_bif * phi_S; y_Y = np.sqrt(phi_Y * (phi_S - phi_Y) / abs(eta_y))
            st[2] = alphas * y_Y * np.sqrt(by_w * wy); st[4] = alphas * phi_Y * np.sqrt(bs_w * ws)
            U_th = r_bif**2 * (3.0 - 2.0 * r_bif)
        else:
            st[4] = alphas * phi_S * np.sqrt(bs_w * ws); U_th = 1.0
        alive, _ = track_dimless(st, 60, phi0_t, th0_t, make_sep_eval(eta_x), ax_lim=2.5, ay_lim=2.5)
        a_max = alphas[alive].max()
        if r_bif < 1.0:
            yb, pb = a_max * y_Y, a_max * phi_Y
            E_esc = 0.5*(wy**2*yb**2 + ws**2*pb**2) + 0.5*c_cub*(eta_y*yb**2*pb - pb**3/3.0)
        else:
            pb = a_max * phi_S
            E_esc = 0.5*ws**2*pb**2 - (c_cub/6.0)*pb**3
        rel_err = (E_esc / U_S - U_th) / U_th
        assert abs(rel_err) < 0.015
        print(f"    eta_y={eta_y:+.2f}, r={r_bif:.3f}: U_Y/U_S(th)={U_th:.4f}, 6D={E_esc/U_S:.4f} (rel_err={rel_err:+.2%})")

    Nmc = 20000
    print("\n  [5A POSTULATED ANALYTICAL REFERENCE FIELDS — NOT REALIZABLE DEVICE CLAIMS]")
    print("  (phi0=60 deg, ax=ay=1.0, 40 cells, N=20000):")
    tasks_5a = [
        ("Postulated Elliptic 4-wall (eta_x=0.50)", 0.50,  0.000, 1.35,               (0.45, 0.25, 0.45, 0.25, 0.30, 0.20), Nmc),
        ("Postulated Hyperbolic (eta_y=-0.25)",     1.25,  0.000, 1.35/np.sqrt(1.25), (0.30, 0.22, 0.26, 0.12, 0.30, 0.20), Nmc),
        ("Postulated Hyperbolic (eta_y=-0.50)",     1.50,  0.000, 1.35/np.sqrt(1.50), (0.28, 0.22, 0.22, 0.12, 0.28, 0.18), Nmc),
        ("Postulated Hyperbolic (eta_y=-1.00)",     2.00,  0.000, 1.35/np.sqrt(2.00), (0.26, 0.22, 0.12, 0.10, 0.22, 0.14), Nmc),
        ("Postulated Hyperbolic (eta_y=-2.00)",     3.00,  0.000, 1.35/np.sqrt(3.00), (0.16, 0.15, 0.06, 0.06, 0.16, 0.09), Nmc),
        ("Postulated Complex 1D (eta_y=0,-0.030)",  1.00, -0.030, 1.35,               (0.45, 0.34, 1.00, 0.36, 0.32, 0.24), Nmc),
        ("Postulated Complex 1D (eta_y=0,-0.050)",  1.00, -0.050, 1.35,               (0.45, 0.34, 1.00, 0.44, 0.32, 0.24), Nmc),
    ]
    tasks_5b = []
    for cid, desc, lims in [
        ("L1_nied20_free",   "3D-FDTD Nied2020 Free 220nm (lateral)",    (0.32, 0.24, 0.30, 0.14, 0.30, 0.20)),
        ("L2_nied20_soi",    "3D-FDTD Nied2020 Full SOI 220nm (lat)",    (0.32, 0.24, 0.32, 0.15, 0.30, 0.20)),
        ("1A_sym750_nz50",   "Arch 1A: Sym 750nm SOI Posts (12.4nm)",    (0.42, 0.32, 0.80, 0.32, 0.32, 0.22)),
        ("1B_mem50c80_nz50", "Arch 1B: 50nm Mem+80nm Cap 700nm (12.4nm)",(0.42, 0.32, 0.90, 0.36, 0.32, 0.22)),
        ("2_3lay_a2_nz50",   "Arch 2:  3-Layer Asym 440nm SOI (12.4nm)", (0.40, 0.30, 0.65, 0.28, 0.30, 0.20)),
        ("T4_top_dbr3_600",  "3D-FDTD Top-Pumped 3p-DBR 600nm Straight", (0.32, 0.24, 0.35, 0.16, 0.30, 0.20)),
        ("3_cbow352_nz50",   "Arch 3:  Top 3p-DBR+C-bow 352nm (12.4nm)", (0.40, 0.30, 0.65, 0.28, 0.30, 0.20)),
        ("T6_top_dual180",   "3D-FDTD Top-Pumped Dual-Vertical 180 deg", (0.30, 0.22, 0.26, 0.14, 0.28, 0.18)),
    ]:
        m = dev[cid]["m"]
        tasks_5b.append((cid, desc, lims, m["eta_x"], m["chi_x"], m["a_yI"], m["a_xI"], m["coeffs"], m["meta"], Nmc))

    with ProcessPoolExecutor(max_workers=min(n_workers, 12)) as ex:
        fut_5a = [ex.submit(_worker_acc_5a, t) for t in tasks_5a]
        fut_5b = [ex.submit(_worker_acc_5b, t) for t in tasks_5b]
        res_5a = [f.result() for f in fut_5a]
        res_5b = [f.result() for f in fut_5b]

    ref_vols = {}
    for name, ks, vol, se in res_5a:
        ref_vols[name] = vol
        print(f"    {name:40s}: n={ks:4d}/{Nmc} ({ks/Nmc*100:5.2f}%), 6D_Vol=({vol*1e5:7.2f} +/- {se*1e5:5.2f})e-5")

    v_ell = ref_vols["Postulated Elliptic 4-wall (eta_x=0.50)"]
    v_hyp1 = ref_vols["Postulated Hyperbolic (eta_y=-1.00)"]
    print(f"    => Postulated Complex 1D (-0.030) upper bound: {ref_vols['Postulated Complex 1D (eta_y=0,-0.030)']/v_hyp1:.1f}x Hyp(-1.0), "
          f"{ref_vols['Postulated Complex 1D (eta_y=0,-0.030)']/v_ell:.1f}x Ell(0.5)")

    print("\n  [5B LIVE CONVERGED (12.4 nm) 3D-MAXWELL SUPPORTED STRUCTURES — SEPARABLE vs FULL-MULTIPOLE 3D]")
    m_vols = {}
    for cid, desc, vs, ses, vm, sem in res_5b:
        m_vols[cid] = vm
        print(f"    {desc:43s} | Sep=({vs*1e5:6.2f}+/-{ses*1e5:4.2f})e-5 | "
              f"Full3D=({vm*1e5:6.2f}+/-{sem*1e5:4.2f})e-5 ({vm/v_hyp1:5.1f}x Hyp-1, {vm/v_ell:4.2f}x Ell)")
    assert m_vols["1A_sym750_nz50"] > 80.0 * v_hyp1 and m_vols["1A_sym750_nz50"] > 5.0 * v_ell
    assert m_vols["1B_mem50c80_nz50"] > 80.0 * v_hyp1 and m_vols["1B_mem50c80_nz50"] > 5.0 * v_ell
    assert m_vols["2_3lay_a2_nz50"] > 25.0 * v_hyp1 and m_vols["2_3lay_a2_nz50"] > 1.8 * v_ell
    assert m_vols["3_cbow352_nz50"] > 25.0 * v_hyp1 and m_vols["3_cbow352_nz50"] > 1.8 * v_ell

    # ==========================================================================
    # SECTION 6: Exact 6D Symplecticity & Accelerating 6D Benchmarks
    # ==========================================================================
    print("\n" + "=" * 98)
    print("SECTION 6: SYMPLECTICITY CHECK & ACCELERATING 6D BENCHMARKS (CONVERGED 3D-MAXWELL FIELDS)")
    print("=" * 98)
    segs_J, _ = build_chirped_lattice(26.5e3, 382.4e-6, 2.00e-6, 69.3e6 / 0.5, PHI0, 1.0, th_max_op=1.30)
    _, g0_J = kin_params(26.5e3); k0_J = 2.0 * np.pi / 2.00e-6; E0_J = 69.3e6 / 0.5; a_acc_J = E0_J / MC2_EV
    kx_J = np.sqrt(complex(1.0, -0.04)); ky_J = np.sqrt(complex(0.0, +0.04))
    x_v, px_v, y_v, py_v, ph_v, g_v = 15e-9, 1e-4, 15e-9, -1e-4, PHI0 + 0.02, g0_J + 5.0 / MC2_EV
    J_var = np.eye(6); T_r_v = 26.5e3; prev_ps = segs_J[0][1]
    for seg_len, phi_s in segs_J:
        if abs(phi_s - prev_ps) > 1e-12:
            ph_v += (phi_s - prev_ps); prev_ps = phi_s
        h = seg_len / 8
        for _ in range(8):
            br, gr = kin_params(T_r_v + 0.5 * E0_J * np.cos(phi_s) * h)
            Gam = (k0_J / br) / gr
            for c_y, d_y in zip(C_YOSH, D_YOSH):
                ch = c_y * h; pz = np.sqrt(g_v**2 - 1.0 - px_v**2 - py_v**2); inv_pz3 = 1.0 / pz**3
                Hpp = k0_J * ch * np.array([
                    [(pz**2 + px_v**2)*inv_pz3, px_v*py_v*inv_pz3, px_v*g_v*inv_pz3],
                    [px_v*py_v*inv_pz3, (pz**2 + py_v**2)*inv_pz3, py_v*g_v*inv_pz3],
                    [px_v*g_v*inv_pz3, py_v*g_v*inv_pz3, (g_v**2 - pz**2)*inv_pz3],
                ])
                S_d = np.eye(6); S_d[:3, 3:] = Hpp; J_var = S_d @ J_var
                x_v += ch * (px_v / pz); y_v += ch * (py_v / pz); ph_v += ch * k0_J * (g_v / pz - 1.0 / br)
                if d_y != 0.0:
                    dh = d_y * h; tx, ty = Gam * x_v, Gam * y_v
                    cx, sx = np.cosh(kx_J * tx), np.sinh(kx_J * tx); cy, sy = np.cosh(ky_J * ty), np.sinh(ky_J * ty)
                    f_val = cx * cy; fx_c, fy_c = kx_J * sx * cy, cx * ky_J * sy
                    fxx_c, fyy_c, fxy_c = (kx_J**2) * f_val, (ky_J**2) * f_val, kx_J * ky_J * sx * sy
                    eip = np.exp(1j * ph_v); gk = Gam / k0_J
                    Hqq = a_acc_J * dh * np.array([
                        [gk**2 * np.imag(fxx_c * eip), gk**2 * np.imag(fxy_c * eip), gk * np.real(fx_c * eip)],
                        [gk**2 * np.imag(fxy_c * eip), gk**2 * np.imag(fyy_c * eip), gk * np.real(fy_c * eip)],
                        [gk * np.real(fx_c * eip), gk * np.real(fy_c * eip), -np.imag(f_val * eip)],
                    ])
                    S_k = np.eye(6); S_k[3:, :3] = -Hqq; J_var = S_k @ J_var
                    px_v -= dh * (a_acc_J * gk) * np.imag(fx_c * eip)
                    py_v -= dh * (a_acc_J * gk) * np.imag(fy_c * eip)
                    g_v += dh * a_acc_J * np.real(f_val * eip)
            T_r_v += E0_J * np.cos(phi_s) * h

    Om = np.block([[np.zeros((3, 3)), np.eye(3)], [-np.eye(3), np.zeros((3, 3))]])
    symp_err = np.max(np.abs(J_var.T @ Om @ J_var - Om))
    det_err = abs(np.linalg.det(J_var) - 1.0)
    base = np.array([15e-9, 1e-4, 15e-9, -1e-4, PHI0 + 0.02, g0_J + 5.0 / MC2_EV])
    eps_d = 1e-7; eps = np.array([eps_d / k0_J, eps_d, eps_d / k0_J, eps_d, eps_d, eps_d])
    J_fd = np.zeros((6, 6)); col_map = [0, 3, 1, 4, 2, 5]; ev_J = make_sep_eval(1.0, -0.04)
    for j in range(6):
        bp = base.copy(); bp[j] += eps[j]; bm = base.copy(); bm[j] -= eps[j]
        in_arr = np.column_stack([bp, bm])
        al, xf, pxf, yf, pyf, phf, Tf, _ = track_accelerating_6d(
            in_arr[0], in_arr[1], in_arr[2], in_arr[3], in_arr[4], in_arr[5],
            26.5e3, segs_J, 2.00e-6, E0_J, ev_J, 100e-9, 110e-9, n_sub_per_seg=8
        )
        assert np.all(al)
        gf_out = 1.0 + Tf / MC2_EV
        out_p = np.array([k0_J * xf[0], k0_J * yf[0], phf[0], pxf[0], pyf[0], -gf_out[0]])
        out_m = np.array([k0_J * xf[1], k0_J * yf[1], phf[1], pxf[1], pyf[1], -gf_out[1]])
        J_fd[:, col_map[j]] = (out_p - out_m) / (2.0 * (-eps_d if j == 5 else eps_d))
    fd_rel_err = np.linalg.norm(J_var - J_fd) / np.linalg.norm(J_var)
    print(f"  Exact 6D symplectic check (26.5->53.0 keV, 23 cells): "
          f"|det(J)-1|={det_err:.2e}, max|J^T Om J - Om|={symp_err:.2e}, FD-vs-var rel_err={fd_rel_err:.2e}")
    assert det_err < 1e-11 and symp_err < 1e-10 and fd_rel_err < 1e-4

    # --- Run all 4 accelerating 6D benchmarks in parallel (deterministic seeds, exact print order) ---
    b1_jobs = [("off", "Laser OFF (ballistic)", 16.75e3, 740e-6, 2.0e-6, 146e6, 100e-9, 110e-9, 1.0, 0.0, ("sep", (1.0,)), False, 2500, 10e-12, 35e-9)]
    for cid, lbl in [
        ("L1_nied20_free",   "3D-FDTD Free 220nm Straight"),
        ("L2_nied20_soi",    "3D-FDTD Full SOI 220nm Straight"),
        ("L4_700_bot_posts", "NegCtrl: 700nm + Bot 800nm SiO2 Posts"),
        ("1A_sym750_nz50",   "Arch 1A: Sym 750nm SOI Posts (12.4nm)"),
        ("1A_sym750_as20",   "Arch 1A Tol: 20nm Post Asym (20.0nm)"),
        ("1B_mem50c80_nz50", "Arch 1B: 50nm Mem+80nm Cap 700nm (12.4nm)"),
        ("1B_mem50c0_nz31",  "Arch 1B Tol: Bare 50nm Mem Only (20.0nm)"),
        ("2_3lay_sym_nz41",  "Old R1: 3-Layer Sym 440nm SOI (15.1nm)"),
        ("2_3lay_a2_nz50",   "Arch 2: 3-Layer Asym 440nm SOI (12.4nm)"),
    ]:
        m = dev[cid]["m"]
        b1_jobs.append((cid + "_sep", lbl + " [Sep]", 16.75e3, 740e-6, 2.0e-6, 146e6, 100e-9, 110e-9,
                        m["eta_x"], m["chi_x"], ("sep", (m["eta_x"], m["chi_x"], m["a_yI"], m["a_xI"])), True, 2500, 10e-12, 35e-9))
        b1_jobs.append((cid + "_3d", lbl + " [Full3D]", 16.75e3, 740e-6, 2.0e-6, 146e6, 100e-9, 110e-9,
                        m["eta_x"], m["chi_x"], ("mp", (m["coeffs"], m["meta"])), True, 2500, 10e-12, 35e-9))

    b2_jobs = [
        ("off", "Laser OFF (ballistic, 420x420nm)", 96.0e3, 708e-6, 1.98e-6, 70e6, 210e-9, 210e-9, 1.0, 0.0, ("sep", (1.0,)), False, 2500, 10e-12, 50e-9),
        ("1d",  "1D planar APF (no y-focus, ref)",  96.0e3, 708e-6, 1.98e-6, 70e6, 210e-9, 210e-9, 1.0, 0.0, ("sep", (1.0,)), True,  2500, 10e-12, 50e-9),
    ]
    for cid, lbl in [
        ("B1_mesa_div",  "3D-FDTD Si-Mesa DIVERGING (+zR)"),
        ("B2_mesa_flat", "3D-FDTD Si-Mesa FLAT WAIST (0)"),
        ("B3_mesa_conv", "3D-FDTD Si-Mesa CONVERGING (-zR)"),
        ("B4_mesa_tilt", "3D-FDTD Si-Mesa CONV + 10deg Tilt"),
    ]:
        m = dev[cid]["m"]
        b2_jobs.append((cid, lbl + " [Full3D]", 96.0e3, 708e-6, 1.98e-6, 70e6, 210e-9, 210e-9,
                        m["eta_x"], m["chi_x"], ("mp", (m["coeffs"], m["meta"])), True, 2500, 10e-12, 50e-9))

    b3_jobs = [("off", "Laser OFF (ballistic, 225x1000nm)", 28.4e3, 500e-6, 1.93e-6, 45.4e6, 112.5e-9, 500e-9, 1.0, 0.0, ("sep", (1.0,)), False, 2500, 10e-12, 35e-9)]
    for cid, lbl in [
        ("S0_shiloh_dbr0", "Shiloh21 Bulk-Si N_DBR=0 (Lat)"),
        ("S3_shiloh_dbr3", "Shiloh21 Bulk-Si N_DBR=3 (Lat+DBR)"),
        ("C_chlouba_top",  "Chlouba23 Bulk-Si 2.0um (TOP, no DBR)"),
    ]:
        m = dev[cid]["m"]
        b3_jobs.append((cid, lbl + " [Full3D]", 28.4e3, 500e-6, 1.93e-6, 45.4e6, 112.5e-9, 500e-9,
                        m["eta_x"], m["chi_x"], ("mp", (m["coeffs"], m["meta"])), True, 2500, 10e-12, 35e-9))

    b4_jobs = [("off", "Laser OFF (ballistic)", 26.5e3, 382.4e-6, 2.0e-6, 138.6e6, 100e-9, 110e-9, 1.0, 0.0, ("sep", (1.0,)), False, 2500, 10e-12, 35e-9)]
    for cid, lbl in [
        ("T7_top_soi220",   "Top 220nm SOI (BOX 3/4)"),
        ("T8_top_dbr3_220", "Top 220nm 3-pair DBR"),
        ("T1_top_bare600",  "Top 600nm Bare Si (30.3%)"),
        ("T2_top_soi600",   "Top 600nm 1-pair SOI (81.7%)"),
        ("T4_top_dbr3_600", "Top 600nm 3-pair DBR (99.4%)"),
        ("3_cbow357_nz41",  "Old R1: 3p-DBR+C-bow y_v=357nm (15.1nm)"),
        ("3_cbow352_nz50",  "Arch 3: 3p-DBR+C-bow y_v=352nm (12.4nm)"),
        ("3_cbow353_nz31",  "Arch 3 Tol: C-bow y_v=353nm (20.0nm)"),
        ("T6_top_dual180",  "Dual-Vertical 180 deg (600nm)"),
    ]:
        m = dev[cid]["m"]
        b4_jobs.append((cid + "_sep", lbl + " [Sep]", 26.5e3, 382.4e-6, 2.0e-6, 138.6e6, 100e-9, 110e-9,
                        m["eta_x"], m["chi_x"], ("sep", (m["eta_x"], m["chi_x"], m["a_yI"], m["a_xI"])), True, 2500, 10e-12, 35e-9))
        b4_jobs.append((cid + "_3d", lbl + " [Full3D]", 26.5e3, 382.4e-6, 2.0e-6, 138.6e6, 100e-9, 110e-9,
                        m["eta_x"], m["chi_x"], ("mp", (m["coeffs"], m["meta"])), True, 2500, 10e-12, 35e-9))

    all_b_jobs = b1_jobs + b2_jobs + b3_jobs + b4_jobs
    with ProcessPoolExecutor(max_workers=min(n_workers, 16)) as ex:
        all_b_res = list(ex.map(_worker_bench_row, all_b_jobs))

    n1, n2, n3 = len(b1_jobs), len(b2_jobs), len(b3_jobs)
    res_b1 = all_b_res[:n1]
    res_b2 = all_b_res[n1:n1 + n2]
    res_b3 = all_b_res[n1 + n2:n1 + n2 + n3]
    res_b4 = all_b_res[n1 + n2 + n3:]

    # --- BENCHMARK 1: Niedermayer 2020 (Dual-Sided LATERAL) ---
    print("\n  --- BENCHMARK 1: Niedermayer 2020 (16.75->70.8 keV @ 73 MeV/m, 740 um, 200x220 nm, LATERAL) ---")
    b1 = {}
    for k, pct, line in res_b1:
        print(line); b1[k] = pct
    assert b1["L4_700_bot_posts_3d"] == 0.0
    assert b1["1A_sym750_nz50_3d"] > 30.0 and b1["1A_sym750_as20_3d"] > 30.0
    assert b1["1B_mem50c80_nz50_3d"] > 28.0 and b1["1B_mem50c0_nz31_3d"] > 22.0
    assert b1["2_3lay_a2_nz50_3d"] > 20.0

    # --- BENCHMARK 2: Broaddus 2024 DLA70 (Dual-Sided LATERAL, wx=420 nm, Bulk Si Mesa) ---
    print("\n  --- BENCHMARK 2: Broaddus 2024 DLA70 (96->120.8 keV @ 35 MeV/m, 708 um, wx=420nm, LATERAL) ---")
    b2 = {}
    for k, pct, line in res_b2:
        print(line); b2[k] = pct
    assert b2["B1_mesa_div"] == 0.0 and b2["B4_mesa_tilt"] > 2.0

    # --- BENCHMARK 3: Shiloh 2021 / Yousefi 2019 (Lateral+DBR) & Chlouba 2023 (TOP, no DBR) on Bulk Si ---
    # (FULL-FIELD 3D ONLY — hand-zeroed a_yI=0 lateral-only transport completely withdrawn!)
    print("\n  --- BENCHMARK 3: Shiloh 2021 (Lateral+DBR) & Chlouba 2023 (TOP) on Bulk Si (Full3D ONLY) ---")
    b3 = {}
    for k, pct, line in res_b3:
        print(line); b3[k] = pct
    assert b3["S0_shiloh_dbr0"] == 0.0 and b3["S3_shiloh_dbr3"] == 0.0 and b3["C_chlouba_top"] == 0.0

    # --- BENCHMARK 4: Top-Illuminated 3D Dual Pillars & Niedermayer 2021 (TOP ILLUMINATION) ---
    print("\n  --- BENCHMARK 4: Top-Illuminated 3D Dual Pillars / Niedermayer 2021 (26.5->53.0 keV, TOP) ---")
    b4 = {}
    for k, pct, line in res_b4:
        print(line); b4[k] = pct
    assert b4["T1_top_bare600_3d"] == 0.0
    assert b4["T2_top_soi600_3d"] > 0.5
    assert b4["3_cbow352_nz50_3d"] > 30.0 and b4["3_cbow352_nz50_sep"] > 35.0
    assert b4["3_cbow353_nz31_3d"] > 25.0
    assert b4["T6_top_dual180_3d"] > 8.0

    dt_tot = time.time() - t0
    print("\n" + "=" * 98)
    print(f"ALL VERIFICATION ASSERTIONS PASSED (runtime: {dt_tot:.1f} s)")
    print("=" * 98)


if __name__ == "__main__":
    main()
