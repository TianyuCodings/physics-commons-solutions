#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-001962 (Revised):
  "Optical confinement in both transverse directions of a dielectric laser accelerator"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (NO numba, NO network access).
Reproduces every analytical, 3D vector Maxwell Yee FDTD, full-multipole modified-Helmholtz,
and exact 6D relativistic symplectic tracking result in SOLUTION.md.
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
N_SI = 3.45                        # Si at lambda ~ 1.93-2.00 um (Broaddus/Chlouba/top-DBR)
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
# Kinematics, Floquet Transfer Matrices, Theorem 2 Closed-Orbit & Abeles DBR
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


def exact_closed_orbit_formula(eta_u, th0, phi0, abs_r, fd=0.0):
    """Exact closed-form Theorem 2 periodic closed-orbit peak |u_tilde_co|_max."""
    th = np.sqrt(abs(eta_u)) * th0
    g_DC = (th0**2 / np.tan(phi0)) * np.sqrt(abs(eta_u)) * ((1.0 - abs_r) / (1.0 + abs_r))
    u = 0.5 * th
    Delta = np.sin(u) * np.cosh(u) - np.cos(u) * np.sinh(u) + fd * th * np.sin(u) * np.sinh(u)
    u_max = (g_DC / th**2) * (1.0 + 2.0 * np.sinh(u) / Delta)
    F_co = (th**2 * (1.0 + 3.0 * fd) / 12.0) * (1.0 + 2.0 * np.sinh(u) / Delta)
    return u_max, F_co


def exact_closed_orbit_matrix(eta_u, th0, phi0, abs_r, fd=0.0):
    """Independent inhomogeneous 2x2 transfer-matrix solver for periodic closed orbit."""
    g_DC = (th0**2 / np.tan(phi0)) * np.sqrt(abs(eta_u)) * ((1.0 - abs_r) / (1.0 + abs_r))
    k_foc = abs(eta_u) * th0**2
    k_def = -abs(eta_u) * th0**2

    def seg_inh(k, L):
        M = seg_matrix(k, L)
        if k > 0.0:
            w = np.sqrt(k)
            v = np.array([g_DC * (1.0 - np.cos(w * L)) / k, g_DC * np.sin(w * L) / w])
        else:
            w = np.sqrt(-k)
            v = np.array([g_DC * (np.cosh(w * L) - 1.0) / (-k), g_DC * np.sinh(w * L) / w])
        return M, v

    Mfh, vfh = seg_inh(k_foc, 0.5)
    Md_s, vd_s = seg_inh(k_def, 1.0)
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
# Pure-NumPy 3D Vector Yee FDTD Solver (Periodic in z, CPML in x & y, Optional PMC)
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


def run_fdtd_3d(dx, dy, dz, eps_x, eps_y, eps_z, lam, sources,
                pmc_x0=False, pmc_y0=False, pml_xh=True, pml_yh=True, npml=10, cfl=0.95,
                n_cycles=18, n_ramp=3, n_dft=2, record_all=False,
                eps_pml_xl=1.0, eps_pml_xh=1.0, eps_pml_yl=1.0, eps_pml_yh=1.0):
    """Pure-NumPy 3D Vector Yee FDTD with PML-only auxiliary psi slabs (c = eps0 = mu0 = 1)."""
    nx, ny, nz = eps_x.shape
    k0 = 2.0 * np.pi / lam
    inv_dx, inv_dy, inv_dz = 1.0 / dx, 1.0 / dy, 1.0 / dz
    dt_max = 1.0 / np.sqrt(inv_dx**2 + inv_dy**2 + inv_dz**2)
    spp = int(np.ceil(lam / (cfl * dt_max)))
    dt = lam / spp
    omega_num = (2.0 / dt) * np.sin(0.5 * k0 * dt)

    xl, xh = make_cpml_1d(nx, dx, dt, k0, npml, not pmc_x0, pml_xh, eps_pml_xl, eps_pml_xh)
    yl, yh = make_cpml_1d(ny, dy, dt, k0, npml, not pmc_y0, pml_yh, eps_pml_yl, eps_pml_yh)

    Ex = np.zeros((nx, ny, nz)); Ey = np.zeros((nx, ny, nz)); Ez = np.zeros((nx, ny, nz))
    Hx = np.zeros((nx, ny, nz)); Hy = np.zeros((nx, ny, nz)); Hz = np.zeros((nx, ny, nz))
    dt_ex = dt / eps_x; dt_ey = dt / eps_y; dt_ez = dt / eps_z

    ix_h0, ix_e0 = nx - 1 - npml, nx - npml
    iy_h0, iy_e0 = ny - 1 - npml, ny - npml
    i0_ez = 0 if pmc_x0 else 1
    j0_ez = 0 if pmc_y0 else 1

    has_xl = xl is not None
    has_xh = xh is not None
    if has_xl:
        bx_el = xl[0][1:, None, None]; cx_el = xl[1][1:, None, None]
        bx_hl = xl[2][:, None, None]; cx_hl = xl[3][:, None, None]
        psi_Hy_xl = np.zeros((npml, ny, nz)); psi_Hz_xl = np.zeros((npml, ny - 1, nz))
        psi_Ey_xl = np.zeros((npml - 1, ny, nz)); psi_Ez_xl = np.zeros((npml - 1, ny - 1, nz))
    if has_xh:
        bx_eh = xh[0][:-1, None, None]; cx_eh = xh[1][:-1, None, None]
        bx_hh = xh[2][:, None, None]; cx_hh = xh[3][:, None, None]
        psi_Hy_xh = np.zeros((npml, ny, nz)); psi_Hz_xh = np.zeros((npml, ny - 1, nz))
        psi_Ey_xh = np.zeros((npml - 1, ny, nz)); psi_Ez_xh = np.zeros((npml - 1, ny - 1, nz))

    has_yl = yl is not None
    has_yh = yh is not None
    if has_yl:
        by_el = yl[0][None, 1:, None]; cy_el = yl[1][None, 1:, None]
        by_hl = yl[2][None, :, None]; cy_hl = yl[3][None, :, None]
        psi_Hx_yl = np.zeros((nx, npml, nz)); psi_Hz_yl = np.zeros((nx - 1, npml, nz))
        psi_Ex_yl = np.zeros((nx, npml - 1, nz)); psi_Ez_yl = np.zeros((nx - 1, npml - 1, nz))
    if has_yh:
        by_eh = yh[0][None, :-1, None]; cy_eh = yh[1][None, :-1, None]
        by_hh = yh[2][None, :, None]; cy_hh = yh[3][None, :, None]
        psi_Hx_yh = np.zeros((nx, npml, nz)); psi_Hz_yh = np.zeros((nx - 1, npml, nz))
        psi_Ex_yh = np.zeros((nx, npml - 1, nz)); psi_Ez_yh = np.zeros((nx - 1, npml - 1, nz))

    d_z1 = np.empty((nx, ny, nz)); d_z2 = np.empty((nx, ny, nz))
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

    for n in range(total_steps):
        # 1) H update
        dEz_dy = Ez[:, 1:, :] - Ez[:, :-1, :]; dEz_dy *= inv_dy
        dEx_dy = Ex[:, 1:, :] - Ex[:, :-1, :]; dEx_dy *= inv_dy
        dEz_dx = Ez[1:, :, :] - Ez[:-1, :, :]; dEz_dx *= inv_dx
        dEy_dx = Ey[1:, :, :] - Ey[:-1, :, :]; dEy_dx *= inv_dx
        d_z1[:, :, :-1] = Ey[:, :, 1:] - Ey[:, :, :-1]; d_z1[:, :, -1] = Ey[:, :, 0] - Ey[:, :, -1]; d_z1 *= inv_dz
        d_z2[:, :, :-1] = Ex[:, :, 1:] - Ex[:, :, :-1]; d_z2[:, :, -1] = Ex[:, :, 0] - Ex[:, :, -1]; d_z2 *= inv_dz

        Hx[:, :-1, :] -= dt * (dEz_dy - d_z1[:, :-1, :])
        Hy[:-1, :, :] -= dt * (d_z2[:-1, :, :] - dEz_dx)
        Hz[:-1, :-1, :] -= dt * (dEy_dx[:, :-1, :] - dEx_dy[:-1, :, :])

        if has_yl:
            psi_Hx_yl *= by_hl; psi_Hx_yl += cy_hl * dEz_dy[:, :npml, :]; Hx[:, :npml, :] -= dt * psi_Hx_yl
            psi_Hz_yl *= by_hl; psi_Hz_yl += cy_hl * dEx_dy[:-1, :npml, :]; Hz[:-1, :npml, :] += dt * psi_Hz_yl
        if has_yh:
            psi_Hx_yh *= by_hh; psi_Hx_yh += cy_hh * dEz_dy[:, iy_h0:, :]; Hx[:, iy_h0:ny - 1, :] -= dt * psi_Hx_yh
            psi_Hz_yh *= by_hh; psi_Hz_yh += cy_hh * dEx_dy[:-1, iy_h0:, :]; Hz[:-1, iy_h0:ny - 1, :] += dt * psi_Hz_yh

        if has_xl:
            psi_Hy_xl *= bx_hl; psi_Hy_xl += cx_hl * dEz_dx[:npml, :, :]; Hy[:npml, :, :] += dt * psi_Hy_xl
            psi_Hz_xl *= bx_hl; psi_Hz_xl += cx_hl * dEy_dx[:npml, :-1, :]; Hz[:npml, :-1, :] -= dt * psi_Hz_xl
        if has_xh:
            psi_Hy_xh *= bx_hh; psi_Hy_xh += cx_hh * dEz_dx[ix_h0:, :, :]; Hy[ix_h0:nx - 1, :, :] += dt * psi_Hy_xh
            psi_Hz_xh *= bx_hh; psi_Hz_xh += cx_hh * dEy_dx[ix_h0:, :-1, :]; Hz[ix_h0:nx - 1, :-1, :] -= dt * psi_Hz_xh

        if record_all and n >= dft_start:
            ang = -k0 * (n + 0.5) * dt
            cr, ci = np.cos(ang), np.sin(ang)
            Hx_re += Hx * cr; Hx_im += Hx * ci
            Hy_re += Hy * cr; Hy_im += Hy * ci
            Hz_re += Hz * cr; Hz_im += Hz * ci

        # 2) E update
        dHz_dy = Hz[:, 1:-1, :] - Hz[:, :-2, :]; dHz_dy *= inv_dy
        dHx_dy = Hx[:, 1:-1, :] - Hx[:, :-2, :]; dHx_dy *= inv_dy
        dHz_dx = Hz[1:-1, :, :] - Hz[:-2, :, :]; dHz_dx *= inv_dx
        dHy_dx = Hy[1:-1, :, :] - Hy[:-2, :, :]; dHy_dx *= inv_dx
        d_z1[:, :, 1:] = Hy[:, :, 1:] - Hy[:, :, :-1]; d_z1[:, :, 0] = Hy[:, :, 0] - Hy[:, :, -1]; d_z1 *= inv_dz
        d_z2[:, :, 1:] = Hx[:, :, 1:] - Hx[:, :, :-1]; d_z2[:, :, 0] = Hx[:, :, 0] - Hx[:, :, -1]; d_z2 *= inv_dz

        Ex[:, 1:-1, :] += dt_ex[:, 1:-1, :] * (dHz_dy - d_z1[:, 1:-1, :])
        Ey[1:-1, :, :] += dt_ey[1:-1, :, :] * (d_z2[1:-1, :, :] - dHz_dx)
        Ez[1:-1, 1:-1, :] += dt_ez[1:-1, 1:-1, :] * (dHy_dx[:, 1:-1, :] - dHx_dy[1:-1, :, :])

        if pmc_y0:
            Ex[:, 0, :] += dt_ex[:, 0, :] * (2.0 * Hz[:, 0, :] * inv_dy - d_z1[:, 0, :])
            Ez[1:-1, 0, :] += dt_ez[1:-1, 0, :] * (dHy_dx[:, 0, :] - 2.0 * Hx[1:-1, 0, :] * inv_dy)
        if pmc_x0:
            Ey[0, :, :] += dt_ey[0, :, :] * (d_z2[0, :, :] - 2.0 * Hz[0, :, :] * inv_dx)
            Ez[0, 1:-1, :] += dt_ez[0, 1:-1, :] * (2.0 * Hy[0, 1:-1, :] * inv_dx - dHx_dy[0, :, :])
            if pmc_y0:
                Ez[0, 0, :] += dt_ez[0, 0, :] * (2.0 * Hy[0, 0, :] * inv_dx - 2.0 * Hx[0, 0, :] * inv_dy)

        if has_yl:
            psi_Ex_yl *= by_el; psi_Ex_yl += cy_el * dHz_dy[:, :npml - 1, :]
            Ex[:, 1:npml, :] += dt_ex[:, 1:npml, :] * psi_Ex_yl
            psi_Ez_yl *= by_el; psi_Ez_yl += cy_el * dHx_dy[:-1, :npml - 1, :]
            Ez[i0_ez:nx - 1, 1:npml, :] -= dt_ez[i0_ez:nx - 1, 1:npml, :] * psi_Ez_yl[i0_ez:, :, :]
        if has_yh:
            psi_Ex_yh *= by_eh; psi_Ex_yh += cy_eh * dHz_dy[:, iy_e0 - 1:, :]
            Ex[:, iy_e0:ny - 1, :] += dt_ex[:, iy_e0:ny - 1, :] * psi_Ex_yh
            psi_Ez_yh *= by_eh; psi_Ez_yh += cy_eh * dHx_dy[:-1, iy_e0 - 1:, :]
            Ez[i0_ez:nx - 1, iy_e0:ny - 1, :] -= dt_ez[i0_ez:nx - 1, iy_e0:ny - 1, :] * psi_Ez_yh[i0_ez:, :, :]

        if has_xl:
            psi_Ey_xl *= bx_el; psi_Ey_xl += cx_el * dHz_dx[:npml - 1, :, :]
            Ey[1:npml, :, :] -= dt_ey[1:npml, :, :] * psi_Ey_xl
            psi_Ez_xl *= bx_el; psi_Ez_xl += cx_el * dHy_dx[:npml - 1, :-1, :]
            Ez[1:npml, j0_ez:ny - 1, :] += dt_ez[1:npml, j0_ez:ny - 1, :] * psi_Ez_xl[:, j0_ez:, :]
        if has_xh:
            psi_Ey_xh *= bx_eh; psi_Ey_xh += cx_eh * dHz_dx[ix_e0 - 1:, :, :]
            Ey[ix_e0:nx - 1, :, :] -= dt_ey[ix_e0:nx - 1, :, :] * psi_Ey_xh
            psi_Ez_xh *= bx_eh; psi_Ez_xh += cx_eh * dHy_dx[ix_e0 - 1:, :-1, :]
            Ez[ix_e0:nx - 1, j0_ez:ny - 1, :] += dt_ez[ix_e0:nx - 1, j0_ez:ny - 1, :] * psi_Ez_xh[:, j0_ez:, :]

        # Sources (e^{+i wt} phasor convention: Jz(t) = Re[J_phasor * e^{+i k0 t}])
        t_src = (n + 0.5) * dt
        env = 0.5 * (1.0 - np.cos(np.pi * (n + 0.5) / ramp_steps)) if n < ramp_steps else 1.0
        c_wt = env * np.cos(k0 * t_src); s_wt = env * np.sin(k0 * t_src)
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
            ang = -k0 * (n + 1) * dt
            cr, ci = np.cos(ang), np.sin(ang)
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


def make_eps_3d(xs, ys, zs, dx, dy, dz, wx, h, rx_bot, rx_top, rz_bot, rz_top,
                eps_si, eps_ox=N_SIO2**2,
                bow_dz=0.0, bow_y0=0.0, bow_yref=110e-9,
                n_layers=1, layer_dz=0.0,
                with_soi=False, ox_post_h=0.0,
                y_layers_top=None, y_layers_bot=None, y_layers_eps=None,
                eps_sub=1.0, y_origin_mid=True,
                dbr_x0=None, dbr_x1=None, subpixel=3):
    """Vectorized pure-NumPy 3D subpixel permittivity builder for dual pillars + gap + substrate/DBR."""
    nx, ny, nz = len(xs), len(ys), len(zs)
    Lambda = nz * dz
    half_wx = 0.5 * wx
    half_h = 0.5 * h
    y_bot_p = -half_h if y_origin_mid else 0.0
    y_top_p = +half_h if y_origin_mid else h
    y_sub_top = (y_bot_p - ox_post_h) if with_soi else (0.0 if not y_origin_mid else -1e9)
    n_yl = 0 if y_layers_top is None else len(y_layers_top)
    n_dbr = 0 if dbr_x0 is None else len(dbr_x0)

    sp = max(int(subpixel), 1)
    offs = (np.arange(sp) + 0.5) / sp - 0.5
    inv_sp3 = 1.0 / (sp**3)

    def build_comp(ox, oy, oz):
        acc = np.zeros((nx, ny, nz), dtype=np.float64)
        for oy_s in offs:
            yv = ys + oy + oy_s * dy
            in_pil = (yv >= y_bot_p) & (yv <= y_top_p)
            in_post = with_soi & (yv >= y_sub_top) & (yv < y_bot_p)
            in_sub = (yv < y_sub_top)

            bg_y = np.ones(ny, dtype=np.float64)
            if np.any(in_sub):
                bg_y[in_sub] = eps_sub
                for l in range(n_yl):
                    bg_y[in_sub & (yv >= y_layers_bot[l]) & (yv < y_layers_top[l])] = y_layers_eps[l]
            acc += (sp * sp) * bg_y[None, :, None]

            idx_pil = np.where(in_pil)[0]
            if len(idx_pil) > 0:
                yp = yv[idx_pil]
                t = (yp - y_bot_p) / h
                r_x = rx_bot + (rx_top - rx_bot) * t
                r_z = rz_bot + (rz_top - rz_bot) * t
                if n_layers == 3 and abs(layer_dz) > 0.0:
                    zc = np.where((t < 1.0 / 3.0) | (t > 2.0 / 3.0), 0.5 * Lambda + layer_dz, 0.5 * Lambda)
                elif abs(bow_dz) > 0.0:
                    zc = 0.5 * Lambda + bow_dz * ((yp - bow_y0) / bow_yref)**2
                else:
                    zc = np.full_like(yp, 0.5 * Lambda)
                xc = half_wx + r_x

                cnt = np.zeros((nx, len(idx_pil), nz), dtype=np.float64)
                for ox_s in offs:
                    xa = np.abs(xs + ox + ox_s * dx)
                    dx_n = ((xa[:, None] - xc[None, :]) / r_x[None, :])**2
                    for oz_s in offs:
                        zv = (zs + oz + oz_s * dz) % Lambda
                        dz_raw = np.abs(((zv[None, :] - zc[:, None] + 0.5 * Lambda) % Lambda) - 0.5 * Lambda)
                        cnt += (dx_n[:, :, None] + (dz_raw / r_z[:, None])[None, :, :]**2) <= 1.0
                acc[:, idx_pil, :] += cnt * (eps_si - bg_y[None, idx_pil, None])

                if n_dbr > 0:
                    cnt_dbr = np.zeros(nx, dtype=np.float64)
                    for ox_s in offs:
                        xv = xs + ox + ox_s * dx
                        m_d = np.zeros(nx, dtype=bool)
                        for l in range(n_dbr):
                            m_d |= (xv >= dbr_x0[l]) & (xv <= dbr_x1[l])
                        cnt_dbr += m_d * sp
                    acc[:, idx_pil, :] += cnt_dbr[:, None, None] * (eps_si - bg_y[None, idx_pil, None])

            idx_post = np.where(in_post)[0]
            if len(idx_post) > 0:
                xc_b = half_wx + rx_bot; zc_b = 0.5 * Lambda
                cnt_p = np.zeros((nx, nz), dtype=np.float64)
                for ox_s in offs:
                    xa = np.abs(xs + ox + ox_s * dx)
                    dx_n = ((xa - xc_b) / rx_bot)**2
                    for oz_s in offs:
                        zv = (zs + oz + oz_s * dz) % Lambda
                        dz_raw = np.abs(((zv - zc_b + 0.5 * Lambda) % Lambda) - 0.5 * Lambda)
                        cnt_p += (dx_n[:, None] + (dz_raw / rz_bot)[None, :]**2) <= 1.0
                acc[:, idx_post, :] += cnt_p[:, None, :] * (eps_ox - bg_y[None, idx_post, None])

        return acc * inv_sp3

    return build_comp(0.5 * dx, 0.0, 0.0), build_comp(0.0, 0.5 * dy, 0.0), build_comp(0.0, 0.0, 0.5 * dz)


def extract_metrics_3d(Ez_norm, dx, dy, dz, ix0, iy0, lam, beta,
                       pmc_x0=False, pmc_y0=False, find_y_peak=False, ys=None, y_search=None):
    nz = Ez_norm.shape[2]
    Lambda = nz * dz
    kz = 2.0 * np.pi / Lambda
    gamma = 1.0 / np.sqrt(1.0 - beta**2)
    Gam = kz / gamma
    zs = (np.arange(nz) + 0.5) * dz
    e1 = -np.mean(Ez_norm * np.exp(1j * kz * zs)[None, None, :], axis=2)

    if find_y_peak and ys is not None and y_search is not None:
        idxs = np.where((ys >= y_search[0]) & (ys <= y_search[1]))[0]
        ea = np.abs(e1[ix0, :])
        pks = [j for j in idxs if 2 <= j < len(ys) - 2 and ea[j] >= ea[j - 1] and ea[j] >= ea[j + 1]]
        iy = max(pks, key=lambda j: ea[j]) if pks else idxs[np.argmax(ea[idxs])]
    else:
        iy = iy0

    e0 = e1[ix0, iy]
    if pmc_x0 and ix0 == 0:
        d2x = (-2.0 * e1[2, iy] + 32.0 * e1[1, iy] - 30.0 * e1[0, iy]) / (12.0 * dx**2)
        d1x = 0.0j
    else:
        d2x = (-e1[ix0 - 2, iy] + 16.0 * e1[ix0 - 1, iy] - 30.0 * e1[ix0, iy] + 16.0 * e1[ix0 + 1, iy] - e1[ix0 + 2, iy]) / (12.0 * dx**2)
        d1x = (e1[ix0 - 2, iy] - 8.0 * e1[ix0 - 1, iy] + 8.0 * e1[ix0 + 1, iy] - e1[ix0 + 2, iy]) / (12.0 * dx)

    if pmc_y0 and iy == 0:
        d2y = (-2.0 * e1[ix0, 2] + 32.0 * e1[ix0, 1] - 30.0 * e1[ix0, 0]) / (12.0 * dy**2)
        d1y = 0.0j
    else:
        d2y = (-e1[ix0, iy - 2] + 16.0 * e1[ix0, iy - 1] - 30.0 * e1[ix0, iy] + 16.0 * e1[ix0, iy + 1] - e1[ix0, iy + 2]) / (12.0 * dy**2)
        d1y = (e1[ix0, iy - 2] - 8.0 * e1[ix0, iy - 1] + 8.0 * e1[ix0, iy + 1] - e1[ix0, iy + 2]) / (12.0 * dy)

    kx2 = d2x / e0 / Gam**2; ky2 = d2y / e0 / Gam**2
    ax = d1x / e0 / Gam; ay = d1y / e0 / Gam
    return {
        "y_nm": (ys[iy] * 1e9) if ys is not None else 0.0,
        "e0_abs": abs(e0),
        "eta_x": kx2.real, "eta_y": ky2.real,
        "chi_x": kx2.imag, "chi_y": ky2.imag,
        "a_xR": ax.real, "a_xI": ax.imag,
        "a_yR": ay.real, "a_yI": ay.imag,
        "helm_res": abs((kx2 + ky2) - 1.0),
        "e1": e1, "Gam": Gam,
    }


def check_3d_curl_residuals(res, eps_z, dx, dy, dz, ix_slice, iy_slice):
    """Verify discrete 3D Faraday & Ampere curl equations directly in the interior 3D unit cell."""
    Ex, Ey, Ez = res["Ex"], res["Ey"], res["Ez"]
    Hx, Hy, Hz = res["Hx"], res["Hy"], res["Hz"]
    om = res["omega_num"]
    # Faraday Hx: (dEz/dy - dEy/dz) + i * om * Hx = 0 (under e^{+i wt})
    dEz_dy = (Ez[ix_slice, iy_slice.start + 1:iy_slice.stop + 1, :] - Ez[ix_slice, iy_slice, :]) / dy
    Ey_p = np.roll(Ey[ix_slice, iy_slice, :], -1, axis=2)
    dEy_dz = (Ey_p - Ey[ix_slice, iy_slice, :]) / dz
    r_far = np.linalg.norm((dEz_dy - dEy_dz) + 1j * om * Hx[ix_slice, iy_slice, :]) / np.linalg.norm(om * Hx[ix_slice, iy_slice, :])
    # Ampere Ez: (dHy/dx - dHx/dy) - i * om * eps_z * Ez = 0
    dHy_dx = (Hy[ix_slice, iy_slice, :] - Hy[ix_slice.start - 1:ix_slice.stop - 1, iy_slice, :]) / dx
    dHx_dy = (Hx[ix_slice, iy_slice, :] - Hx[ix_slice, iy_slice.start - 1:iy_slice.stop - 1, :]) / dy
    r_amp = np.linalg.norm((dHy_dx - dHx_dy) - 1j * om * eps_z[ix_slice, iy_slice, :] * Ez[ix_slice, iy_slice, :]) / np.linalg.norm(om * eps_z[ix_slice, iy_slice, :] * Ez[ix_slice, iy_slice, :])
    return r_far, r_amp


# ==============================================================================
# Exact Modified-Helmholtz Multipole Expansion & 6D Relativistic Symplectic Tracker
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


def fit_helmholtz_multipoles(e1_2d, xs, ys, Gam, ax_fit, ay_fit, y_center=0.0,
                             x_sym=True, y_sym=False, n_modes=5):
    """Fit full 3D-FDTD channel harmonic e1(x,y)/e1(0,y*) to exact modified-Helmholtz modes."""
    mx = (xs >= (-0.01e-9 if x_sym else -ax_fit)) & (xs <= ax_fit)
    my = (ys >= y_center - ay_fit) & (ys <= y_center + ay_fit)
    xf = xs[mx]; yf = ys[my] - y_center
    sub = e1_2d[np.ix_(mx, my)]
    ix0 = np.argmin(np.abs(xf)); iy0 = np.argmin(np.abs(yf))
    sub_n = sub / sub[ix0, iy0]

    TX, TY = np.meshgrid(Gam * xf, Gam * yf, indexing='ij')
    tx_v, ty_v, y_vec = TX.ravel(), TY.ravel(), sub_n.ravel()

    ay_t = Gam * ay_fit
    L_basis = max(2.2 * ay_t, 2.5)
    ky_list = [0.0] + [m * np.pi / L_basis for m in range(1, n_modes)]
    cols, meta = [], []
    for ky in ky_list:
        qx = np.sqrt(1.0 + ky**2)
        cx, cy = np.cosh(qx * tx_v), np.cos(ky * ty_v)
        cols.append(cx * cy); meta.append((qx, ky, 0, 0))
        if not y_sym and ky > 0.0:
            sy = np.sin(ky * ty_v)
            cols.append(cx * sy); meta.append((qx, ky, 0, 1))
        if not x_sym:
            sx = np.sinh(qx * tx_v)
            cols.append(sx * cy); meta.append((qx, ky, 1, 0))
            if not y_sym and ky > 0.0:
                sy = np.sin(ky * ty_v)
                cols.append(sx * sy); meta.append((qx, ky, 1, 1))
    a_ell = 0.5; qx_e = np.sqrt(1.0 - a_ell**2)
    cols.append(np.cosh(qx_e * tx_v) * np.cosh(a_ell * ty_v))
    meta.append((qx_e, 1j * a_ell, 0, 0))

    M = np.column_stack(cols)
    coeffs = np.linalg.solve(M.conj().T @ M + 1e-10 * np.eye(M.shape[1]), M.conj().T @ y_vec)
    f0 = sum(c for c, (_, _, xk, yk) in zip(coeffs, meta) if xk == 0 and yk == 0)
    coeffs /= f0

    pred = M @ coeffs
    rms_err = np.linalg.norm(pred - y_vec) / np.linalg.norm(y_vec)
    d2x0 = sum(c * (qx**2) for c, (qx, ky, xk, yk) in zip(coeffs, meta) if xk == 0 and yk == 0)
    d2y0 = sum(c * (-(ky**2)) for c, (qx, ky, xk, yk) in zip(coeffs, meta) if xk == 0 and yk == 0)

    return {
        "eval_f_grad": make_multipole_eval(coeffs, meta),
        "coeffs": coeffs, "meta": meta,
        "rms_err": rms_err,
        "helm_sum_err": abs((d2x0 + d2y0) - 1.0),
        "eta_x": d2x0.real, "eta_y": d2y0.real,
        "chi_x": d2x0.imag, "chi_y": d2y0.imag,
    }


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


# ==============================================================================
# Parallel 3D Vector Maxwell Worker (Pure NumPy!)
# ==============================================================================
def worker_3d_maxwell(case_id):
    t0 = time.time()
    npml = 10

    # --- V1: 3D Yee FDTD Fresnel Slab Validation (220 nm Si, n=3.67, lam=2.0 um) ---
    if case_id == "V1_fresnel":
        lam = 2.0e-6; dx = dy = dz = 20e-9; nx, ny, nz = 200, 4, 4
        i_src, i_r, i_t = 22, 42, 165
        ex = np.ones((nx, ny, nz)); ey = np.ones((nx, ny, nz)); ez = np.ones((nx, ny, nz))
        rv = run_fdtd_3d(dx, dy, dz, ex, ey, ez, lam, [('x_plane', i_src, 1.0 / dx)],
                         pmc_x0=False, pmc_y0=True, pml_yh=False, npml=npml, n_cycles=14, n_ramp=3, n_dft=2)
        E_inc_r = rv["Ez"][i_r, 0, 0]; E_inc_t = rv["Ez"][i_t, 0, 0]
        # 220 nm Si slab spanning indices 95..105 (11 cells = 220 nm)
        xs = np.arange(nx) * dx; x0_s, x1_s = 95 * dx, 106 * dx
        for arr, ox in [(ex, 0.5 * dx), (ey, 0.0), (ez, 0.0)]:
            arr[(xs + ox >= x0_s) & (xs + ox < x1_s), :, :] = N_SI_NIED**2
        rs = run_fdtd_3d(dx, dy, dz, ex, ey, ez, lam, [('x_plane', i_src, 1.0 / dx)],
                         pmc_x0=False, pmc_y0=True, pml_yh=False, npml=npml, n_cycles=20, n_ramp=3, n_dft=2)
        k0 = 2.0 * np.pi / lam
        r_num = ((rs["Ez"][i_r, 0, 0] - E_inc_r) / E_inc_r) * np.exp(+2j * k0 * (94.5 * dx - i_r * dx))
        t_num = (rs["Ez"][i_t, 0, 0] / E_inc_t) * np.exp(-1j * k0 * (x1_s - x0_s))
        r_ex, R_ex, t_ex = abeles_reflectivity([(N_SI_NIED, x1_s - x0_s)], 1.0, 1.0, lam)
        r_err = abs(r_num - r_ex)
        t_err = abs(t_num - t_ex)
        return case_id, time.time() - t0, {"r_num": abs(r_num), "r_ex": abs(r_ex), "r_err": r_err,
                                           "t_num": abs(t_num), "t_ex": abs(t_ex), "t_err": t_err,
                                           "RT": abs(r_num)**2 + abs(t_num)**2}, None

    # --- V2: Exact PMC Mirror Symmetry Verification (Full-x vs Half-x) ---
    elif case_id == "V2_pmc_sym":
        lam = 2.0e-6; beta = 0.31; Lambda = beta * lam
        nz = 16; dz = Lambda / nz; dx = dy = dz; npml_s = 8
        nx_h = 24; ny_h = 22
        xs_h = np.arange(nx_h) * dx; ys_h = np.arange(ny_h) * dy; zs = np.arange(nz) * dz
        i_src_h = 13
        ex_h, ey_h, ez_h = make_eps_3d(xs_h, ys_h, zs, dx, dy, dz, wx=200e-9, h=220e-9,
                                       rx_bot=130e-9, rx_top=130e-9, rz_bot=155e-9, rz_top=155e-9,
                                       eps_si=N_SI_NIED**2, subpixel=2)
        rh = run_fdtd_3d(dx, dy, dz, ex_h, ey_h, ez_h, lam, [('x_plane', i_src_h, 1.0 / dx)],
                         pmc_x0=True, pmc_y0=True, npml=npml_s, n_cycles=8, n_ramp=2, n_dft=1)
        nx_f = 2 * nx_h - 1; ix0 = nx_h - 1
        xs_f = (np.arange(nx_f) - ix0) * dx
        ex_f, ey_f, ez_f = make_eps_3d(xs_f, ys_h, zs, dx, dy, dz, wx=200e-9, h=220e-9,
                                       rx_bot=130e-9, rx_top=130e-9, rz_bot=155e-9, rz_top=155e-9,
                                       eps_si=N_SI_NIED**2, subpixel=2)
        rf = run_fdtd_3d(dx, dy, dz, ex_f, ey_f, ez_f, lam,
                         [('x_plane', ix0 + i_src_h, 1.0 / dx), ('x_plane', ix0 - i_src_h, 1.0 / dx)],
                         pmc_x0=False, pmc_y0=True, npml=npml_s, n_cycles=8, n_ramp=2, n_dft=1)
        diff = np.max(np.abs(rf["Ez"][ix0:, :, :] - rh["Ez"])) / np.max(np.abs(rh["Ez"]))
        return case_id, time.time() - t0, {"pmc_diff": diff}, None

    # --- FAMILY 1: Niedermayer 2020 Dual-Sided Lateral (lam=2.0 um, beta=0.31, wx=200 nm, dx=24.8 nm) ---
    elif case_id in ("L1_nied20_free", "L2_nied20_soi", "L3_3layer_soi", "L4_straight_700"):
        lam = 2.0e-6; beta = 0.31; Lambda = beta * lam
        nz = 25; dz = Lambda / nz; dx = dy = dz
        nx = int(round(720e-9 / dx)) + npml + 1
        xs, zs = np.arange(nx) * dx, np.arange(nz) * dz
        i_src = int(round(600e-9 / dx))
        ones_v = np.ones((nx, 4, 2))
        rv = run_fdtd_3d(dx, dy, dz, ones_v, ones_v, ones_v, lam, [('x_plane', i_src, 1.0 / dx)],
                         pmc_x0=True, pmc_y0=True, pml_yh=False, npml=npml, n_cycles=10)
        E_inc = 0.5 * abs(rv["Ez"][0, 0, 0])

        if case_id == "L1_nied20_free":
            h = 220e-9; ny = int(round((0.5 * h + 580e-9) / dy)) + npml + 1
            ys = np.arange(ny) * dy; iy0 = 0; pmc_y0 = True; eps_yl = 1.0
            ex, ey, ez = make_eps_3d(xs, ys, zs, dx, dy, dz, wx=200e-9, h=h, rx_bot=130e-9, rx_top=130e-9,
                                     rz_bot=155e-9, rz_top=155e-9, eps_si=N_SI_NIED**2, subpixel=3)
            src = [('x_plane', i_src, 1.0 / dx)]; ncyc = 18; y_search = None; ay_fit = 95e-9; rec_all = True
        elif case_id == "L2_nied20_soi":
            h = 220e-9; ox_post_h = 800e-9
            y_top = 0.5 * h + 580e-9 + npml * dy; y_bot = -(0.5 * h + ox_post_h + 240e-9 + npml * dy)
            ny = int(round((y_top - y_bot) / dy)) + 1; iy0 = int(round(-y_bot / dy)); ys = (np.arange(ny) - iy0) * dy
            pmc_y0 = False; eps_yl = N_SIO2**2
            prof_y = 0.5 * (1.0 + np.tanh((ys - (-0.5 * h - ox_post_h + 100e-9)) / 100e-9))
            src = [('x_plane', i_src, (1.0 / dx) * prof_y[:, None] * np.ones((1, nz)))]
            ex, ey, ez = make_eps_3d(xs, ys, zs, dx, dy, dz, wx=200e-9, h=h, rx_bot=130e-9, rx_top=130e-9,
                                     rz_bot=155e-9, rz_top=155e-9, eps_si=N_SI_NIED**2, eps_ox=N_SIO2**2,
                                     with_soi=True, ox_post_h=ox_post_h, eps_sub=N_SIO2**2, subpixel=3)
            ncyc = 20; y_search = (-60e-9, 60e-9); ay_fit = 95e-9; rec_all = False
        elif case_id == "L3_3layer_soi":
            h = 440e-9; ox_post_h = 800e-9
            y_top = 0.5 * h + 580e-9 + npml * dy; y_bot = -(0.5 * h + ox_post_h + 240e-9 + npml * dy)
            ny = int(round((y_top - y_bot) / dy)) + 1; iy0 = int(round(-y_bot / dy)); ys = (np.arange(ny) - iy0) * dy
            pmc_y0 = False; eps_yl = N_SIO2**2
            prof_y = 0.5 * (1.0 + np.tanh((ys - (-0.5 * h - ox_post_h + 100e-9)) / 100e-9))
            src = [('x_plane', i_src, (1.0 / dx) * prof_y[:, None] * np.ones((1, nz)))]
            ex, ey, ez = make_eps_3d(xs, ys, zs, dx, dy, dz, wx=200e-9, h=h, rx_bot=160e-9, rx_top=160e-9,
                                     rz_bot=190e-9, rz_top=190e-9, eps_si=N_SI_NIED**2, eps_ox=N_SIO2**2,
                                     n_layers=3, layer_dz=25e-9, with_soi=True, ox_post_h=ox_post_h,
                                     eps_sub=N_SIO2**2, subpixel=3)
            ncyc = 22; y_search = (-80e-9, 100e-9); ay_fit = 110e-9; rec_all = False
        else:  # L4_straight_700
            h = 700e-9; ny = int(round((0.5 * h + 580e-9) / dy)) + npml + 1
            ys = np.arange(ny) * dy; iy0 = 0; pmc_y0 = True; eps_yl = 1.0
            ex, ey, ez = make_eps_3d(xs, ys, zs, dx, dy, dz, wx=200e-9, h=h, rx_bot=160e-9, rx_top=160e-9,
                                     rz_bot=190e-9, rz_top=190e-9, eps_si=N_SI_NIED**2, subpixel=3)
            src = [('x_plane', i_src, 1.0 / dx)]; ncyc = 22; y_search = None; ay_fit = 120e-9; rec_all = False

        r = run_fdtd_3d(dx, dy, dz, ex, ey, ez, lam, src, pmc_x0=True, pmc_y0=pmc_y0, npml=npml,
                        n_cycles=ncyc, record_all=rec_all, eps_pml_yl=eps_yl)
        m = extract_metrics_3d(r["Ez"] / E_inc, dx, dy, dz, 0, iy0, lam, beta, pmc_x0=True, pmc_y0=pmc_y0,
                               find_y_peak=(y_search is not None), ys=ys, y_search=y_search)
        if rec_all:
            rfar, ramp = check_3d_curl_residuals(r, ez, dx, dy, dz, slice(2, 18), slice(2, 16))
            m["curl_far"] = rfar; m["curl_amp"] = ramp
        e1 = m.pop("e1"); Gam = m.pop("Gam")
        return case_id, time.time() - t0, m, {"e1": e1, "xs": xs, "ys": ys, "Gam": Gam,
                                              "ax_fit": 75e-9, "ay_fit": ay_fit, "y_c": m["y_nm"] * 1e-9,
                                              "x_sym": True, "y_sym": pmc_y0}

    # --- FAMILY 2: Broaddus 2024 DLA70 on Monolithic Bulk Si Mesa (lam=1.98 um, 96 keV, wx=420 nm, h=2.7 um) ---
    elif case_id in ("B1_mesa_div", "B2_mesa_flat", "B3_mesa_conv", "B4_mesa_conv_tilt"):
        lam = 1.98e-6; beta = 0.5397; Lambda = beta * lam; k0 = 2.0 * np.pi / lam; h = 2.7e-6
        nz = 28; dz = Lambda / nz; dx = dy = dz  # ~38.2 nm
        nx = int(round(1450e-9 / dx)) + npml + 1
        xs, zs = np.arange(nx) * dx, np.arange(nz) * dz
        i_src = int(round(1300e-9 / dx)); x_src = i_src * dx
        y_bot = -0.5 * h - 0.45e-6 - npml * dy; y_top = +0.5 * h + 1.60e-6 + npml * dy
        ny = int(round((y_top - y_bot) / dy)) + 1; iy0 = int(round(-y_bot / dy)); ys = (np.arange(ny) - iy0) * dy

        w0 = 1.50e-6; zR = np.pi * w0**2 / lam
        x_f = +zR if "div" in case_id else (0.0 if "flat" in case_id else -zR)
        tilt_deg = 10.0 if "tilt" in case_id else 0.0
        ky_tilt = k0 * np.sin(np.deg2rad(tilt_deg))
        q_src = (x_f - x_src) + 1j * zR; q_0 = x_f + 1j * zR
        prof_y = np.sqrt(q_0 / q_src) * np.exp(-1j * k0 * ys**2 / (2.0 * q_src) + 1j * ky_tilt * ys)
        win_top = 0.5 * (1.0 - np.tanh((ys - (0.5 * h + 1.25e-6)) / 200e-9))
        win_bot = 0.5 * (1.0 + np.tanh((ys - (-0.5 * h + 150e-9)) / 120e-9))
        src_g = (1.0 / dx) * (prof_y * win_top * win_bot)[:, None] * np.ones((1, nz))

        ones_g = np.ones((nx, ny, 2))
        rvg = run_fdtd_3d(dx, dy, dz, ones_g, ones_g, ones_g, lam, [('x_plane', i_src, src_g[:, :2])],
                          pmc_x0=True, pmc_y0=False, npml=npml, n_cycles=12)
        E_inc = 0.5 * abs(rvg["Ez"][0, iy0, 0])

        ex, ey, ez = make_eps_3d(xs, ys, zs, dx, dy, dz, wx=420e-9, h=h,
                                 rx_bot=400e-9, rx_top=400e-9, rz_bot=400e-9, rz_top=400e-9,
                                 eps_si=N_SI**2, with_soi=True, ox_post_h=0.0,
                                 eps_sub=N_SI**2, y_origin_mid=True, subpixel=3)
        rp = run_fdtd_3d(dx, dy, dz, ex, ey, ez, lam, [('x_plane', i_src, src_g)],
                         pmc_x0=True, pmc_y0=False, npml=npml, n_cycles=32, eps_pml_yl=N_SI**2)
        m = extract_metrics_3d(rp["Ez"] / E_inc, dx, dy, dz, 0, iy0, lam, beta, pmc_x0=True, pmc_y0=False, ys=ys)
        e1 = m.pop("e1"); Gam = m.pop("Gam")
        return case_id, time.time() - t0, m, {"e1": e1, "xs": xs, "ys": ys, "Gam": Gam,
                                              "ax_fit": 165e-9, "ay_fit": 260e-9, "y_c": 0.0,
                                              "x_sym": True, "y_sym": False}

    # --- FAMILY 3: Chlouba 2023 Single-Sided Lateral + 3D In-Plane DBR on Bulk Si ---
    elif case_id in ("C0_chlouba_dbr0", "C3_chlouba_dbr3"):
        lam = 1.93e-6; beta = 0.3202; Lambda = beta * lam
        d_si_q = lam / (4.0 * N_SI); d_air_q = lam / 4.0
        nz = 20; dz = Lambda / nz; dx = dy = 30e-9
        wx = 225e-9; rx = 120e-9; rz = 150e-9; h = 2.0e-6
        x_min = -0.96e-6; x_max = +3.24e-6
        nx = int(round((x_max - x_min) / dx)) + 1; ix0 = int(round(-x_min / dx))
        xs = (np.arange(nx) - ix0) * dx; zs = np.arange(nz) * dz
        i_src = int(round((-0.66e-6 - x_min) / dx)); x_back = 0.5 * wx + 2.0 * rx
        y_bot = -0.5 * h - 0.30e-6 - npml * dy; y_top = +0.5 * h + 0.60e-6 + npml * dy
        ny = int(round((y_top - y_bot) / dy)) + 1; iy0 = int(round(-y_bot / dy)); ys = (np.arange(ny) - iy0) * dy
        win_bot = 0.5 * (1.0 + np.tanh((ys - (-0.5 * h + 100e-9)) / 100e-9))
        src_p = (1.0 / dx) * win_bot[:, None] * np.ones((1, nz))

        ones_v = np.ones((nx, 4, 2))
        rv = run_fdtd_3d(dx, dy, dz, ones_v, ones_v, ones_v, lam, [('x_plane', i_src, 1.0 / dx)],
                         pmc_x0=False, pmc_y0=True, pml_yh=False, npml=npml, n_cycles=12)
        E_inc = abs(rv["Ez"][ix0, 0, 0])

        n_dbr = 3 if "dbr3" in case_id else 0
        dbr0, dbr1 = [], []
        xc = x_back + 50e-9
        for _ in range(n_dbr):
            dbr0.append(xc); dbr1.append(xc + d_si_q); xc += d_si_q + d_air_q
        ex, ey, ez = make_eps_3d(xs, ys, zs, dx, dy, dz, wx=wx, h=h, rx_bot=rx, rx_top=rx,
                                 rz_bot=rz, rz_top=rz, eps_si=N_SI**2,
                                 with_soi=True, ox_post_h=0.0, eps_sub=N_SI**2, y_origin_mid=True,
                                 dbr_x0=np.array(dbr0) if n_dbr > 0 else None,
                                 dbr_x1=np.array(dbr1) if n_dbr > 0 else None, subpixel=3)
        rp = run_fdtd_3d(dx, dy, dz, ex, ey, ez, lam, [('x_plane', i_src, src_p)],
                         pmc_x0=False, pmc_y0=False, npml=npml, n_cycles=24, eps_pml_yl=N_SI**2)
        m = extract_metrics_3d(rp["Ez"] / E_inc, dx, dy, dz, ix0, iy0, lam, beta, pmc_x0=False, pmc_y0=False, ys=ys)
        e1 = m.pop("e1"); Gam = m.pop("Gam")
        return case_id, time.time() - t0, m, {"e1": e1, "xs": xs, "ys": ys, "Gam": Gam,
                                              "ax_fit": 85e-9, "ay_fit": 550e-9, "y_c": 0.0,
                                              "x_sym": False, "y_sym": False}

    # --- FAMILY 4: Top-Illuminated 3D Dual Si Pillars (lam=2.0 um, 26.5 keV, wx=200 nm, dx=24.8 nm) ---
    else:
        lam = 2.0e-6; beta = 0.3101; Lambda = beta * lam
        d_si_q = lam / (4.0 * N_SI); d_ox_q = lam / (4.0 * N_SIO2)
        nz = 25; dz = Lambda / nz; dx = dy = dz
        h = 220e-9 if case_id in ("T7_top_soi220", "T8_top_dbr3_220") else 600e-9
        nx = int(round((100e-9 + 320e-9 + 460e-9) / dx)) + npml + 1
        xs, zs = np.arange(nx) * dx, np.arange(nz) * dz

        yt, yb, ye = [], [], []
        yc = 0.0; eps_sub = N_SI**2; eps_yl = N_SI**2; bow_dz = 0.0; bow_y0 = 0.0
        if case_id == "T1_top_bare600":
            y_min = -(0.40e-6 + npml * dy)
        elif case_id == "T2_top_soi600":
            yt, yb, ye = [0.0, -d_si_q], [-d_si_q, -d_si_q - d_ox_q], [N_SI**2, N_SIO2**2]
            y_min = -(d_si_q + d_ox_q + 0.40e-6 + npml * dy)
        elif case_id in ("T4_top_dbr3_600", "T5_top_cbow_600", "T8_top_dbr3_220"):
            for _ in range(3):
                yt.append(yc); yb.append(yc - d_si_q); ye.append(N_SI**2); yc -= d_si_q
                yt.append(yc); yb.append(yc - d_ox_q); ye.append(N_SIO2**2); yc -= d_ox_q
            y_min = yc - 0.40e-6 - npml * dy
            if case_id == "T5_top_cbow_600":
                bow_dz = 15e-9; bow_y0 = 357e-9
        elif case_id == "T6_top_dual180":
            y_min = -(0.65e-6 + npml * dy); eps_sub = 1.0; eps_yl = 1.0
        elif case_id == "T7_top_soi220":
            d_box = 3.0 * d_ox_q
            yt, yb, ye = [0.0], [-d_box], [N_SIO2**2]
            y_min = -(d_box + 0.40e-6 + npml * dy)
        else:
            raise ValueError(case_id)

        y_max = h + 0.65e-6 + npml * dy
        ny = int(round((y_max - y_min) / dy)) + 1
        iy_zero = int(round(-y_min / dy))
        ys = (np.arange(ny) - iy_zero) * dy
        j_top = int(round((h + 0.48e-6 - y_min) / dy))

        ones_v = np.ones((4, ny, 2))
        rv = run_fdtd_3d(dx, dy, dz, ones_v, ones_v, ones_v, lam, [('y_plane', j_top, 1.0 / dy)],
                         pmc_x0=True, pmc_y0=False, pml_xh=False, npml=npml, n_cycles=12)
        E_inc = abs(rv["Ez"][0, iy_zero, 0])

        if case_id == "T6_top_dual180":
            j_bot = int(round((-0.48e-6 - y_min) / dy))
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
                                 eps_si=N_SI**2, eps_ox=N_SIO2**2,
                                 bow_dz=bow_dz, bow_y0=bow_y0, bow_yref=110e-9,
                                 y_layers_top=np.array(yt) if yt else None,
                                 y_layers_bot=np.array(yb) if yb else None,
                                 y_layers_eps=np.array(ye) if ye else None,
                                 eps_sub=eps_sub, y_origin_mid=False, subpixel=3)
        rp = run_fdtd_3d(dx, dy, dz, ex, ey, ez, lam, srcs, pmc_x0=True, pmc_y0=False, npml=npml,
                         n_cycles=22, eps_pml_yl=eps_yl)
        m = extract_metrics_3d(rp["Ez"] / E_inc, dx, dy, dz, 0, iy_zero, lam, beta, pmc_x0=True, pmc_y0=False,
                               find_y_peak=True, ys=ys, y_search=y_search)
        e1 = m.pop("e1"); Gam = m.pop("Gam")
        ay_fit = 85e-9 if h < 300e-9 else 110e-9
        return case_id, time.time() - t0, m, {"e1": e1, "xs": xs, "ys": ys, "Gam": Gam,
                                              "ax_fit": 75e-9, "ay_fit": ay_fit, "y_c": m["y_nm"] * 1e-9,
                                              "x_sym": True, "y_sym": False}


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


def run_benchmark_row(label, T0, Ltot, lam, E0, ax_m, ay_m, eta_x, chi_v, eval_fn,
                      laser_on=True, N_beam=2500, eps_n=10e-12, max_sig=35e-9):
    segs, T_des = build_chirped_lattice(T0, Ltot, lam, E0, PHI0, eta_x, th_max_op=1.30)
    x0, px0, y0, py0, ph0, g0 = sample_matched_nanotip(N_beam, T0, eps_n, lam, E0, PHI0, eta_x, chi_v, max_sig=max_sig)
    alive, xf, pxf, yf, pyf, _, Tf_arr, _ = track_accelerating_6d(
        x0, px0, y0, py0, ph0, g0, T0, segs, lam, E0, eval_fn, ax_m, ay_m, laser_on=laser_on, n_sub_per_seg=8
    )
    acc_m = alive & (Tf_arr > T0 + 0.85 * (T_des - T0)) if laser_on else alive
    acc_pct = np.mean(acc_m) * 100.0
    sx = np.std(xf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
    sy = np.std(yf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
    xm = np.mean(xf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
    ym = np.mean(yf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
    dE = (np.mean(Tf_arr[acc_m]) - T0) / 1e3 if np.sum(acc_m) > 10 else np.nan

    M11_x, M11_y = np.nan, np.nan
    if acc_pct > 2.0 and np.sum(acc_m) > 10:
        i_best = np.where(acc_m)[0][np.argmin(
            np.abs(xf[acc_m] - np.mean(xf[acc_m])) + np.abs(yf[acc_m] - np.mean(yf[acc_m]))
            + (np.abs(pxf[acc_m]) + np.abs(pyf[acc_m])) * 1e-4
        )]
        xc, yc = float(x0[i_best]), float(y0[i_best])
        dp = 4e-9
        xp_in = np.array([xc + dp, xc - dp, xc, xc])
        yp_in = np.array([yc, yc, yc + dp, yc - dp])
        z0_p = np.zeros(4); ph_p = np.full(4, PHI0); g_p = np.full(4, kin_params(T0)[1])
        al_p, xpf, _, ypf, _, _, _, _ = track_accelerating_6d(
            xp_in, z0_p, yp_in, z0_p, ph_p, g_p, T0, segs, lam, E0, eval_fn,
            ax_m * 1.5, ay_m * 1.5, laser_on=laser_on, n_sub_per_seg=8
        )
        if al_p[0] and al_p[1]:
            M11_x = (xpf[0] - xpf[1]) / (2.0 * dp)
        if al_p[2] and al_p[3]:
            M11_y = (ypf[2] - ypf[3]) / (2.0 * dp)

    print(f"    {label:40s}: acc={acc_pct:5.1f}% | dE={dE:5.2f} keV | "
          f"sx={sx:4.1f}nm, sy={sy:4.1f}nm, <x>={xm:+5.1f}, <y>={ym:+5.1f}nm | M11x={M11_x:+.2f}, M11y={M11_y:+.2f}")
    return acc_pct


def main():
    t0 = time.time()

    # ==========================================================================
    # SECTION 1: Published Benchmark Kinematics & Stated Illuminations
    # ==========================================================================
    print("=" * 92)
    print("SECTION 1: PUBLISHED BENCHMARK KINEMATICS, DIMENSIONS & STATED ILLUMINATIONS")
    print("=" * 92)
    bench_meta = [
        ("Niedermayer 2020 (PRL 125)",   16.75e3, 70.0e3, 2.00e-6, 73.0e6, 740.0e-6, 200,  220, "Dual-sided LATERAL"),
        ("Niedermayer 2021 (PRAppl 16)", 26.50e3, 53.0e3, 2.00e-6, 69.3e6, 382.4e-6, 200,  220, "Single-beam TOP (SOI)"),
        ("Chlouba 2023 (Nature 622)",    28.40e3, 40.7e3, 1.93e-6, 22.7e6, 500.0e-6, 225, 2000, "Single-sided LATERAL+DBR"),
        ("Broaddus 2024 DLA70 (PRL 132)",96.00e3,119.7e3, 1.98e-6, 35.0e6, 708.0e-6, 420, 2700, "Dual-sided LATERAL"),
        ("Broaddus 2024 DLA100 (PRL 132)",96.00e3,119.7e3,1.98e-6, 50.0e6, 476.0e-6, 400, 2700, "Dual-sided LATERAL"),
    ]
    for name, T0, Tf, lam, G_avg, Ltot, wx_nm, h_nm, illum in bench_meta:
        b0, g0 = kin_params(T0); bf, gf = kin_params(Tf); bm, gm = kin_params(0.5 * (T0 + Tf))
        kz0, kzf, kzm = 2*np.pi/(b0*lam), 2*np.pi/(bf*lam), 2*np.pi/(bm*lam)
        Gam0, Gamm = kz0 / g0, kzm / gm
        E0 = G_avg / np.cos(PHI0)
        K0_0 = (E0 * kz0) / (MC2_EV * b0**2 * g0**3)
        K0_f = (E0 * kzf) / (MC2_EV * bf**2 * gf**3)
        Gq_mid = (E0 * Gamm**2 * np.sin(PHI0)) / (kzm * bm * C_LIGHT)
        print(f"  {name:30s} | wx={wx_nm:3d}nm h={h_nm:4d}nm | {illum:24s} | "
              f"beta={b0:.4f}->{bf:.4f}, Gam0={Gam0/1e6:.3f} um^-1, Gq={Gq_mid/1e6:.3f} MT/m")
        if "DLA70" in name:
            assert abs(Gq_mid / 1e6 - 1.4) < 0.12

    # ==========================================================================
    # SECTION 2: Theorem 1 — Exact Complex-Harmonic Asymmetric Floquet Stability
    # ==========================================================================
    print("\n" + "=" * 92)
    print("SECTION 2: THEOREM 1 — COMPLEX-HARMONIC ASYMMETRIC FLOQUET STABILITY")
    print("=" * 92)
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
        ("1D planar (eta_x=1.000, eta_y=0)",      1.000, 1.35),
        ("3D-FDTD 700nm straight (eta_y=-0.055)", 1.055, 1.30),
        ("3D-FDTD 3-layer SOI (eta_y=-0.142)",    1.142, 1.25),
        ("3D-FDTD Top 3p-DBR (eta_y=-0.157)",     1.157, 1.25),
        ("Hyperbolic SOI (eta_y=-0.500)",         1.500, 1.10),
        ("Elliptic 4-wall (eta_x=0.500)",         0.500, 1.35),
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
        print(f"    {label:38s}: [{chi_min:+.5f}, {chi_max:+.5f}], asym={ratio_str}")

    # ==========================================================================
    # SECTION 3: Theorem 2 — Closed-Orbit Wall-Crash & Minimum Reflectivity R_min
    # (Scoped strictly to 1D standing-wave models: Top-Pumped & Single-Sided Lateral DBR!)
    # ==========================================================================
    print("\n" + "=" * 92)
    print("SECTION 3: THEOREM 2 — CLOSED-ORBIT BOUND R_min (TOP-PUMPED & SINGLE-SIDED LATERAL DBR)")
    print("=" * 92)
    lam_N = 2.00e-6; b_N, g_N = kin_params(26.5e3); Gam_N = (2.0 * np.pi / (b_N * lam_N)) / g_N
    a_y_t_N = Gam_N * 110e-9  # 1.0594
    for eta_u, th0, abs_r, fd, tag in [
        (-0.1574, 1.20, 0.9039, 0.00, "Top-pumped 600nm (y)"),
        (-0.1574, 1.20, 0.9039, 0.05, "Top-pumped 600nm (y, fd=0.05)"),
        (-0.4457, 1.08, 0.5506, 0.00, "Top-pumped 220nm SOI (y)"),
        (-1.0000, 0.92, 0.7908, 0.00, "Hyperbolic ref (eta=-1.0)"),
        (+1.0000, 1.30, 0.9000, 0.00, "Single-sided lateral DBR (x)"),
    ]:
        y_an, Fco = exact_closed_orbit_formula(eta_u, th0, PHI0, abs_r, fd)
        y_mat, _ = exact_closed_orbit_matrix(eta_u, th0, PHI0, abs_r, fd)
        err = abs(y_an - y_mat)
        assert err < 1e-13
        Xi_w = (a_y_t_N * (abs(eta_u)**1.5) * th0**2 * (1.0 + 3.0 * fd) * np.tan(PHI0)) / (12.0 * Fco)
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

    # ==========================================================================
    # SECTION 4: LIVE 3D VECTOR MAXWELL YEE FDTD & FULL-MULTIPOLE EXTRACTION
    # ==========================================================================
    print("\n" + "=" * 92)
    print("SECTION 4: LIVE 3D VECTOR MAXWELL YEE FDTD (ALL 4 ILLUMINATION FAMILIES)")
    print("=" * 92)
    fdtd_cases = [
        "V1_fresnel", "V2_pmc_sym",
        "L1_nied20_free", "L2_nied20_soi", "L3_3layer_soi", "L4_straight_700",
        "B1_mesa_div", "B2_mesa_flat", "B3_mesa_conv", "B4_mesa_conv_tilt",
        "C0_chlouba_dbr0", "C3_chlouba_dbr3",
        "T1_top_bare600", "T2_top_soi600", "T4_top_dbr3_600", "T5_top_cbow_600",
        "T6_top_dual180", "T7_top_soi220", "T8_top_dbr3_220",
    ]
    n_workers = min(os.cpu_count() or 1, 19)
    dev = {}
    t_em0 = time.time()
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for cid, dt_c, m, fd in ex.map(worker_3d_maxwell, fdtd_cases):
            if fd is not None:
                fit = fit_helmholtz_multipoles(
                    fd["e1"], fd["xs"], fd["ys"], fd["Gam"], fd["ax_fit"], fd["ay_fit"],
                    y_center=fd["y_c"], x_sym=fd["x_sym"], y_sym=fd["y_sym"], n_modes=5
                )
                assert fit["helm_sum_err"] < 1e-13, f"Multipole Helmholtz sum rule failed on {cid}"
                assert fit["rms_err"] < 5e-3, f"Multipole RMS fit error too large on {cid}: {fit['rms_err']}"
                dev[cid] = {"m": m, "fit": fit, "dt": dt_c}
            else:
                dev[cid] = {"m": m, "dt": dt_c}
    t_em = time.time() - t_em0

    # Print 4A validation metrics
    v1 = dev["V1_fresnel"]["m"]
    v2 = dev["V2_pmc_sym"]["m"]
    l1 = dev["L1_nied20_free"]["m"]
    Gam_20 = (2.0 * np.pi / (0.31 * 2.0e-6)) * np.sqrt(1.0 - 0.31**2)
    im_kx = np.sqrt(l1["eta_x"]) * Gam_20 / 1e6
    re_ky = np.sqrt(abs(l1["eta_y"])) * Gam_20 / 1e6
    print(f"  [4A Solver Validation] (parallel {n_workers} workers, wall={t_em:.1f}s):")
    print(f"    Fresnel 220nm Si slab : |r|={v1['r_num']:.5f} (exact {v1['r_ex']:.5f}, err={v1['r_err']:.2e}), R+T={v1['RT']:.6f}")
    print(f"    PMC symmetry (full/half): max rel diff = {v2['pmc_diff']:.2e}")
    print(f"    3D Maxwell curl check : Faraday residual = {l1['curl_far']:.2e}, Ampere_z residual = {l1['curl_amp']:.2e}")
    print(f"    Niedermayer 2020 Fig 3: Im(kx)={im_kx:.2f} um^-1, Re(ky)={re_ky:.2f} um^-1 (published CST: ~11.1, ~5.6 um^-1)")
    assert v1["r_err"] < 5e-3 and abs(v1["RT"] - 1.0) < 1e-4
    assert v2["pmc_diff"] < 1e-13
    assert l1["curl_far"] < 5e-4 and l1["curl_amp"] < 5e-4
    assert abs(im_kx - 11.1) < 0.4 and abs(re_ky - 5.6) < 0.4

    # Print 4B all 17 live 3D-Maxwell devices
    print("\n  [4B Live 3D Vector Maxwell Channel Harmonics & Exact Multipole Fits]:")
    order_4b = [
        ("L1_nied20_free",    "Lateral Nied2020 Free 220nm"),
        ("L2_nied20_soi",     "Lateral Nied2020 Full SOI 220nm"),
        ("L3_3layer_soi",     "Lateral Buildable 3-Layer 440nm SOI"),
        ("L4_straight_700",   "Lateral Buildable Straight 700nm"),
        ("B1_mesa_div",       "Lateral Broaddus Mesa DIVERGING (+zR)"),
        ("B2_mesa_flat",      "Lateral Broaddus Mesa FLAT WAIST (0)"),
        ("B3_mesa_conv",      "Lateral Broaddus Mesa CONVERGING (-zR)"),
        ("B4_mesa_conv_tilt", "Lateral Broaddus Mesa CONV + 10deg"),
        ("C0_chlouba_dbr0",   "Lateral Chlouba Bulk-Si N_DBR=0"),
        ("C3_chlouba_dbr3",   "Lateral Chlouba Bulk-Si N_DBR=3"),
        ("T1_top_bare600",    "Top-Pumped 600nm Bare Si (R=30.3%)"),
        ("T2_top_soi600",     "Top-Pumped 600nm 1-pair SOI (81.7%)"),
        ("T4_top_dbr3_600",   "Top-Pumped 600nm 3-pair DBR (99.4%)"),
        ("T5_top_cbow_600",   "Top-Pumped 600nm 3p-DBR+C-bow (+15nm)"),
        ("T6_top_dual180",    "Top-Pumped 600nm Dual-Vertical 180deg"),
        ("T7_top_soi220",     "Top-Pumped 220nm SOI (BOX 3/4 lam)"),
        ("T8_top_dbr3_220",   "Top-Pumped 220nm 3-pair DBR"),
    ]
    for cid, lbl in order_4b:
        m = dev[cid]["m"]; fit = dev[cid]["fit"]
        assert m["helm_res"] < 0.03, f"3D Helmholtz PDE residual too large on {cid}: {m['helm_res']}"
        print(f"    {lbl:38s} | |e0|/EL={m['e0_abs']:.4f} | eta_x={m['eta_x']:+.4f}, eta_y={m['eta_y']:+.4f} "
              f"| chi_x={m['chi_x']:+.5f} | a_xI={m['a_xI']:+.4f}, a_yI={m['a_yI']:+.4f} | mp_rms={fit['rms_err']:.1e}")

    # Key 3D-Maxwell physics assertions
    assert dev["L3_3layer_soi"]["m"]["chi_x"] < -0.030 and abs(dev["L3_3layer_soi"]["m"]["a_yI"]) < 0.008
    assert dev["L4_straight_700"]["m"]["chi_x"] < -0.035 and abs(dev["L4_straight_700"]["m"]["a_yI"]) < 1e-6
    assert dev["T5_top_cbow_600"]["m"]["chi_x"] < -0.030 and abs(dev["T5_top_cbow_600"]["m"]["a_yI"]) < 0.008
    assert dev["T1_top_bare600"]["m"]["chi_x"] > 0.015 and dev["T1_top_bare600"]["m"]["a_yI"] > 0.06
    assert abs(dev["C0_chlouba_dbr0"]["m"]["a_xI"]) / max(abs(dev["C3_chlouba_dbr3"]["m"]["a_xI"]), 1e-6) > 50.0
    assert dev["B3_mesa_conv"]["m"]["chi_x"] < dev["B2_mesa_flat"]["m"]["chi_x"] < dev["B1_mesa_div"]["m"]["chi_x"]
    assert abs(dev["T7_top_soi220"]["m"]["a_yI"]) / max(abs(dev["T8_top_dbr3_220"]["m"]["a_yI"]), 1e-5) > 20.0

    # ==========================================================================
    # SECTION 5: Theorem 3 — Cubic-Coupling V_3 & 6D Nonlinear Acceptance
    # ==========================================================================
    print("\n" + "=" * 92)
    print("SECTION 5: THEOREM 3 — CUBIC-COUPLING PITCHFORK BIFURCATION & 6D ACCEPTANCE")
    print("=" * 92)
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
        ("L3_3layer_soi",    "3D-FDTD Buildable 3-Layer 440nm SOI",      (0.40, 0.30, 0.65, 0.28, 0.30, 0.20)),
        ("L4_straight_700",  "3D-FDTD Buildable Straight 700nm (lat)",   (0.42, 0.32, 0.90, 0.36, 0.32, 0.22)),
        ("T4_top_dbr3_600",  "3D-FDTD Top-Pumped 3p-DBR 600nm Straight", (0.32, 0.24, 0.35, 0.16, 0.30, 0.20)),
        ("T5_top_cbow_600",  "3D-FDTD Top-Pumped 3p-DBR + C-bow (+15nm)",(0.40, 0.30, 0.65, 0.28, 0.30, 0.20)),
        ("T6_top_dual180",   "3D-FDTD Top-Pumped Dual-Vertical 180 deg", (0.30, 0.22, 0.26, 0.14, 0.28, 0.18)),
    ]:
        m, fit = dev[cid]["m"], dev[cid]["fit"]
        tasks_5b.append((cid, desc, lims, m["eta_x"], m["chi_x"], m["a_yI"], m["a_xI"], fit["coeffs"], fit["meta"], Nmc))

    with ProcessPoolExecutor(max_workers=min(n_workers, 14)) as ex:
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

    print("\n  [5B LIVE 3D-MAXWELL BUILDABLE STRUCTURES — SEPARABLE-FDTD vs FULL-MULTIPOLE 3D-FDTD]")
    m_vols = {}
    for cid, desc, vs, ses, vm, sem in res_5b:
        m_vols[cid] = vm
        print(f"    {desc:40s} | Sep=({vs*1e5:6.2f}+/-{ses*1e5:4.2f})e-5 | "
              f"Full3D=({vm*1e5:6.2f}+/-{sem*1e5:4.2f})e-5 ({vm/v_hyp1:5.1f}x Hyp-1, {vm/v_ell:4.2f}x Ell)")
    assert m_vols["L4_straight_700"] > 100.0 * v_hyp1 and m_vols["L4_straight_700"] > 8.0 * v_ell
    assert m_vols["L3_3layer_soi"] > 20.0 * v_hyp1 and m_vols["L3_3layer_soi"] > 1.5 * v_ell
    assert m_vols["T5_top_cbow_600"] > 10.0 * v_hyp1

    # ==========================================================================
    # SECTION 6: Exact 6D Symplecticity & Accelerating 6D Benchmarks (Live 3D-FDTD!)
    # ==========================================================================
    print("\n" + "=" * 92)
    print("SECTION 6: SYMPLECTICITY CHECK & ACCELERATING 6D BENCHMARKS (LIVE 3D-MAXWELL FIELDS)")
    print("=" * 92)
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

    # --- BENCHMARK 1: Niedermayer 2020 (Dual-Sided LATERAL) ---
    print("\n  --- BENCHMARK 1: Niedermayer 2020 (16.75->70.8 keV @ 73 MeV/m, 740 um, 200x220 nm, LATERAL) ---")
    b1 = {}
    b1["off"] = run_benchmark_row("Laser OFF (ballistic)", 16.75e3, 740e-6, 2.0e-6, 146e6, 100e-9, 110e-9, 1.0, 0.0, make_sep_eval(1.0), laser_on=False)
    for cid, lbl in [
        ("L1_nied20_free",  "3D-FDTD Free 220nm Straight"),
        ("L2_nied20_soi",   "3D-FDTD Full SOI 220nm Straight"),
        ("L3_3layer_soi",   "3D-FDTD 3-Layer Offset 440nm SOI"),
        ("L4_straight_700", "3D-FDTD Straight Single-Etch 700nm"),
    ]:
        m, fit = dev[cid]["m"], dev[cid]["fit"]
        b1[cid + "_sep"] = run_benchmark_row(lbl + " [Sep]", 16.75e3, 740e-6, 2.0e-6, 146e6, 100e-9, 110e-9,
                                             m["eta_x"], m["chi_x"], make_sep_eval(m["eta_x"], m["chi_x"], m["a_yI"], m["a_xI"]))
        b1[cid + "_3d"] = run_benchmark_row(lbl + " [Full3D]", 16.75e3, 740e-6, 2.0e-6, 146e6, 100e-9, 110e-9,
                                            m["eta_x"], m["chi_x"], fit["eval_f_grad"])
    assert b1["L3_3layer_soi_3d"] > 12.0 and b1["L4_straight_700_3d"] > 35.0
    assert b1["L4_straight_700_3d"] > 5.0 * b1["L1_nied20_free_3d"]

    # --- BENCHMARK 2: Broaddus 2024 DLA70 (Dual-Sided LATERAL, CORRECTED wx=420 nm, Bulk Si Mesa) ---
    print("\n  --- BENCHMARK 2: Broaddus 2024 DLA70 (96->120.8 keV @ 35 MeV/m, 708 um, wx=420nm, LATERAL) ---")
    b2 = {}
    b2["off"] = run_benchmark_row("Laser OFF (ballistic, 420x420nm)", 96.0e3, 708e-6, 1.98e-6, 70e6, 210e-9, 210e-9, 1.0, 0.0, make_sep_eval(1.0), laser_on=False, max_sig=50e-9)
    b2["1d"] = run_benchmark_row("1D planar APF (no y-focus, ref)", 96.0e3, 708e-6, 1.98e-6, 70e6, 210e-9, 210e-9, 1.0, 0.0, make_sep_eval(1.0), laser_on=True, max_sig=50e-9)
    for cid, lbl in [
        ("B1_mesa_div",       "3D-FDTD Si-Mesa DIVERGING (+zR)"),
        ("B2_mesa_flat",      "3D-FDTD Si-Mesa FLAT WAIST (0)"),
        ("B3_mesa_conv",      "3D-FDTD Si-Mesa CONVERGING (-zR)"),
        ("B4_mesa_conv_tilt", "3D-FDTD Si-Mesa CONV + 10deg Tilt"),
    ]:
        m, fit = dev[cid]["m"], dev[cid]["fit"]
        b2[cid] = run_benchmark_row(lbl + " [Full3D]", 96.0e3, 708e-6, 1.98e-6, 70e6, 210e-9, 210e-9,
                                    m["eta_x"], m["chi_x"], fit["eval_f_grad"], max_sig=50e-9)
    assert b2["B1_mesa_div"] == 0.0 and b2["B4_mesa_conv_tilt"] > 3.0

    # --- BENCHMARK 3: Chlouba 2023 (Single-Sided LATERAL + 3D In-Plane Lateral DBR on Bulk Si) ---
    print("\n  --- BENCHMARK 3: Chlouba 2023 (28.4->39.8 keV @ 22.7 MeV/m, 500 um, wx=225nm, LATERAL+DBR) ---")
    b3 = {}
    b3["off"] = run_benchmark_row("Laser OFF (ballistic, 225x1000nm)", 28.4e3, 500e-6, 1.93e-6, 45.4e6, 112.5e-9, 500e-9, 1.0, 0.0, make_sep_eval(1.0), laser_on=False)
    for cid, lbl in [
        ("C0_chlouba_dbr0", "3D-FDTD Chlouba N_DBR=0 (no DBR)"),
        ("C3_chlouba_dbr3", "3D-FDTD Chlouba N_DBR=3 (in-plane DBR)"),
    ]:
        m, fit = dev[cid]["m"], dev[cid]["fit"]
        # Pure lateral-DBR effect (set ayI=0 in Sep to isolate lateral x-confinement) AND Full3D (incl. bulk-Si vertical dipole)
        b3[cid + "_lat"] = run_benchmark_row(lbl + " [Lat-only]", 28.4e3, 500e-6, 1.93e-6, 45.4e6, 112.5e-9, 500e-9,
                                             m["eta_x"], m["chi_x"], make_sep_eval(m["eta_x"], m["chi_x"], 0.0, m["a_xI"]))
        b3[cid + "_3d"] = run_benchmark_row(lbl + " [Full3D]", 28.4e3, 500e-6, 1.93e-6, 45.4e6, 112.5e-9, 500e-9,
                                            m["eta_x"], m["chi_x"], fit["eval_f_grad"])
    assert b3["C0_chlouba_dbr0_lat"] == 0.0 and b3["C3_chlouba_dbr3_lat"] > 10.0

    # --- BENCHMARK 4: Top-Illuminated 3D Dual Pillars & Niedermayer 2021 (TOP ILLUMINATION) ---
    print("\n  --- BENCHMARK 4: Top-Illuminated 3D Dual Pillars / Niedermayer 2021 (26.5->53.0 keV, TOP) ---")
    b4 = {}
    b4["off"] = run_benchmark_row("Laser OFF (ballistic)", 26.5e3, 382.4e-6, 2.0e-6, 138.6e6, 100e-9, 110e-9, 1.0, 0.0, make_sep_eval(1.0), laser_on=False)
    for cid, lbl in [
        ("T7_top_soi220",   "3D-FDTD Top 220nm SOI (BOX 3/4)"),
        ("T8_top_dbr3_220", "3D-FDTD Top 220nm 3-pair DBR"),
        ("T1_top_bare600",  "3D-FDTD Top 600nm Bare Si (30.3%)"),
        ("T2_top_soi600",   "3D-FDTD Top 600nm 1-pair SOI (81.7%)"),
        ("T4_top_dbr3_600", "3D-FDTD Top 600nm 3-pair DBR (99.4%)"),
        ("T5_top_cbow_600", "3D-FDTD Top 600nm 3p-DBR+C-bow (+15nm)"),
        ("T6_top_dual180",  "3D-FDTD Dual-Vertical 180 deg (600nm)"),
    ]:
        m, fit = dev[cid]["m"], dev[cid]["fit"]
        b4[cid + "_sep"] = run_benchmark_row(lbl + " [Sep]", 26.5e3, 382.4e-6, 2.0e-6, 138.6e6, 100e-9, 110e-9,
                                             m["eta_x"], m["chi_x"], make_sep_eval(m["eta_x"], m["chi_x"], m["a_yI"], m["a_xI"]))
        b4[cid + "_3d"] = run_benchmark_row(lbl + " [Full3D]", 26.5e3, 382.4e-6, 2.0e-6, 138.6e6, 100e-9, 110e-9,
                                            m["eta_x"], m["chi_x"], fit["eval_f_grad"])
    assert b4["T1_top_bare600_3d"] == 0.0
    assert b4["T2_top_soi600_3d"] > 0.5  # True 3D Maxwell disproves old 2D-slab 0% claim on 1-pair SOI!
    assert b4["T5_top_cbow_600_3d"] > 20.0 and b4["T5_top_cbow_600_sep"] > 25.0
    assert b4["T6_top_dual180_3d"] > 8.0

    dt_tot = time.time() - t0
    print("\n" + "=" * 92)
    print(f"ALL VERIFICATION ASSERTIONS PASSED (runtime: {dt_tot:.1f} s)")
    print("=" * 92)


if __name__ == "__main__":
    main()
