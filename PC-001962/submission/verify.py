#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-001962:
  "Optical confinement in both transverse directions of a dielectric laser accelerator"

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
Reproduces every analytical, electromagnetic, and 6D symplectic numerical result in SOLUTION.md.
"""
import time
import numpy as np
from scipy.optimize import brentq
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve

# ==============================================================================
# Physical Constants (CODATA 2018/2022) & Optical Indices at lambda ~ 1.93-2.00 um
# ==============================================================================
C_LIGHT = 299792458.0              # m/s
E_CHARGE = 1.602176634e-19         # C
M_E = 9.1093837015e-31             # kg
MC2_EV = M_E * C_LIGHT**2 / E_CHARGE  # 510998.95000 eV
N_SI = 3.45
N_SIO2 = 1.44
N_VAC = 1.0
EPS_SI = N_SI**2
EPS_SIO2 = N_SIO2**2

# 4th-order Yoshida symplectic integrator coefficients
CBRT2 = 2.0 ** (1.0 / 3.0)
W1 = 1.0 / (2.0 - CBRT2)
W0 = -CBRT2 * W1
C_YOSH = np.array([W1 / 2.0, (W0 + W1) / 2.0, (W0 + W1) / 2.0, W1 / 2.0])
D_YOSH = np.array([W1, W0, W1, 0.0])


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
    """
    Symmetric APF cell starting at center of +phi0 segment:
      [seg(kp, 0.5), drift(fd), seg(km, 1.0), drift(fd), seg(kp, 0.5)].
    Returns (stable, mu, beta_waist, tau).
    """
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
    beta_w = M[0, 1] / np.sin(mu)
    return True, mu, beta_w, tau


def exact_closed_orbit_formula(eta_y, th0, phi0, abs_r, fd=0.0):
    """Exact closed-form Theorem 2 periodic closed-orbit peak |y_tilde_co|_max."""
    th = np.sqrt(abs(eta_y)) * th0
    g_DC = (th0**2 / np.tan(phi0)) * np.sqrt(abs(eta_y)) * ((1.0 - abs_r) / (1.0 + abs_r))
    u = 0.5 * th
    Delta = np.sin(u) * np.cosh(u) - np.cos(u) * np.sinh(u) + fd * th * np.sin(u) * np.sinh(u)
    y_max = (g_DC / th**2) * (1.0 + 2.0 * np.sinh(u) / Delta)
    F_co = (th**2 * (1.0 + 3.0 * fd) / 12.0) * (1.0 + 2.0 * np.sinh(u) / Delta)
    return y_max, F_co


def exact_closed_orbit_matrix(eta_y, th0, phi0, abs_r, fd=0.0):
    """Independent inhomogeneous 2x2 transfer-matrix solver for periodic closed orbit."""
    g_DC = (th0**2 / np.tan(phi0)) * np.sqrt(abs(eta_y)) * ((1.0 - abs_r) / (1.0 + abs_r))
    k_foc = abs(eta_y) * th0**2
    k_def = -abs(eta_y) * th0**2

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
    """Exact 2x2 Abeles transfer-matrix normal-incidence Fresnel reflectivity."""
    M = np.eye(2, dtype=np.complex128)
    k0 = 2.0 * np.pi / lam
    for n_j, d_j in layers:
        delta = k0 * n_j * d_j
        c_d, s_d = np.cos(delta), np.sin(delta)
        Mj = np.array([[c_d, -1j * s_d / n_j], [-1j * n_j * s_d, c_d]], dtype=np.complex128)
        M = M @ Mj
    A = (M[0, 0] + M[0, 1] * n_sub) * n_inc
    B = M[1, 0] + M[1, 1] * n_sub
    r = (A - B) / (A + B)
    return r, abs(r)**2


def run_2d_tm_fdfd(lam, beta, pillar_h, duty=0.5, stack_type="bare_si",
                   dual_sided=False, dual_phase=np.pi, dz_bow_nm=0.0,
                   subpixel=False, nz=36, dy_target=12e-9):
    """First-principles 2D TM (H_x, E_y, E_z) Yee-grid FDFD Bloch solver with PML."""
    Lambda = beta * lam
    k0 = 2.0 * np.pi / lam
    kz = 2.0 * np.pi / Lambda
    gamma = 1.0 / np.sqrt(1.0 - beta**2)
    Gamma = kz / gamma

    d_si_q = lam / (4.0 * N_SI)
    d_ox_q = lam / (4.0 * N_SIO2)
    y_top_vac = 1.2e-6
    pml_len = 0.8e-6
    y_max = pillar_h + y_top_vac + pml_len

    layers_below = []
    y_cur = 0.0
    if dual_sided:
        y_min = -1.2e-6 - pml_len
        eps_sub = 1.0
    elif stack_type == "bare_si":
        y_min = -0.8e-6 - pml_len
        eps_sub = EPS_SI
    elif stack_type.startswith("dbr_"):
        n_pairs = int(stack_type.split("_")[1])
        for _ in range(n_pairs):
            layers_below.append((y_cur, y_cur - d_si_q, EPS_SI))
            y_cur -= d_si_q
            layers_below.append((y_cur, y_cur - d_ox_q, EPS_SIO2))
            y_cur -= d_ox_q
        eps_sub = EPS_SI
        y_min = y_cur - 0.8e-6 - pml_len
    else:
        raise ValueError(stack_type)

    ny = int(np.ceil((y_max - y_min) / dy_target)) + 1
    ys = np.linspace(y_min, y_max, ny)
    dy = ys[1] - ys[0]
    dz = Lambda / nz
    zs = np.arange(nz) * dz
    dz_bow = dz_bow_nm * 1e-9
    y_mid_p = 307e-9

    def get_eps(yv, zv):
        if yv >= pillar_h:
            return 1.0
        elif yv >= 0.0:
            zc = 0.5 * Lambda + dz_bow * ((yv - y_mid_p) / 110e-9)**2
            diff = abs(((zv - zc + 0.5 * Lambda) % Lambda) - 0.5 * Lambda)
            hw = 0.5 * duty * Lambda
            if subpixel:
                frac = np.clip((hw + 0.5 * dz - diff) / dz, 0.0, 1.0)
                return 1.0 + frac * (EPS_SI - 1.0)
            return EPS_SI if diff <= hw else 1.0
        else:
            for yt, yb, ep in layers_below:
                if yb <= yv < yt:
                    return ep
            return eps_sub

    eps_z = np.array([[get_eps(ys[iy] + 0.5 * dy, zs[iz]) for iz in range(nz)] for iy in range(ny)])
    eps_y = np.array([[get_eps(ys[iy], (zs[iz] + 0.5 * dz) % Lambda) for iz in range(nz)] for iy in range(ny)])

    sigma_max = 18.0 / (k0 * pml_len)

    def sy_val(yv):
        if yv > y_max - pml_len:
            return 1.0 - 1j * sigma_max * ((yv - (y_max - pml_len)) / pml_len)**3
        elif yv < y_min + pml_len:
            return 1.0 - 1j * sigma_max * (((y_min + pml_len) - yv) / pml_len)**3
        return 1.0 + 0.0j

    sy_int = np.array([sy_val(yv) for yv in ys])
    sy_half = np.array([sy_val(yv + 0.5 * dy) for yv in ys])

    def solve_with_eps(ez_arr, ey_arr, include_bot=False):
        N = ny * nz
        A = lil_matrix((N, N), dtype=np.complex128)
        rhs = np.zeros(N, dtype=np.complex128)
        def idx(iy, iz): return iy * nz + (iz % nz)
        for iy in range(ny):
            if iy == 0 or iy == ny - 1:
                for iz in range(nz):
                    A[idx(iy, iz), idx(iy, iz)] = 1.0
                continue
            inv_sy_i = 1.0 / (sy_int[iy] * dy)
            for iz in range(nz):
                k = idx(iy, iz)
                cy_p = inv_sy_i / (ez_arr[iy, iz] * sy_half[iy] * dy)
                cy_m = inv_sy_i / (ez_arr[iy - 1, iz] * sy_half[iy - 1] * dy)
                cz_p = 1.0 / (ey_arr[iy, iz] * dz**2)
                cz_m = 1.0 / (ey_arr[iy, (iz - 1) % nz] * dz**2)
                A[k, k] = -(cy_p + cy_m + cz_p + cz_m) + k0**2
                A[k, idx(iy + 1, iz)] = cy_p
                A[k, idx(iy - 1, iz)] = cy_m
                A[k, idx(iy, iz + 1)] = cz_p
                A[k, idx(iy, iz - 1)] = cz_m
        iy_src_top = np.argmin(np.abs(ys - (pillar_h + 0.8 * y_top_vac)))
        for iz in range(nz):
            rhs[idx(iy_src_top, iz)] = 1.0 / dy
        if include_bot:
            iy_src_bot = np.argmin(np.abs(ys - (-0.8 * 1.2e-6)))
            amp_bot = np.exp(1j * dual_phase)
            for iz in range(nz):
                rhs[idx(iy_src_bot, iz)] = amp_bot / dy
        H = spsolve(csr_matrix(A), rhs).reshape((ny, nz))
        Ez = (H[1:, :] - H[:-1, :]) / (1j * k0 * ez_arr[:-1, :] * sy_half[:-1, None] * dy)
        return Ez

    Ez_vac = solve_with_eps(np.ones_like(eps_z), np.ones_like(eps_y), include_bot=False)
    iy_ref = np.argmin(np.abs(ys[:-1] - 0.5 * pillar_h))
    E_inc = abs(np.mean(Ez_vac[iy_ref, :]))

    Ez = solve_with_eps(eps_z, eps_y, include_bot=dual_sided) / E_inc
    ys_ez = ys[:-1] + 0.5 * dy
    e1_y = np.mean(Ez * np.exp(1j * kz * zs)[None, :], axis=1)
    return ys_ez, e1_y, Gamma, dy


def project_fdfd_to_axis(ys, e1_wall, Gam, wx, y_win_min=-200e-9, y_win_max=800e-9):
    """Exact 2D (x,y) vacuum-channel modified-Helmholtz PDE driven by FDFD sidewall harmonic."""
    mask = (ys >= y_win_min) & (ys <= y_win_max)
    yw = ys[mask]
    ew = e1_wall[mask]
    ny = len(yw)
    nx = 41
    xs = np.linspace(-wx / 2.0, wx / 2.0, nx)
    dx = xs[1] - xs[0]
    dy = yw[1] - yw[0]
    N = nx * ny
    A = lil_matrix((N, N), dtype=np.complex128)
    b = np.zeros(N, dtype=np.complex128)
    def idx(iy, ix): return iy * nx + ix
    inv_dx2 = 1.0 / dx**2
    inv_dy2 = 1.0 / dy**2
    for iy in range(ny):
        for ix in range(nx):
            k = idx(iy, ix)
            if ix == 0 or ix == nx - 1:
                A[k, k] = 1.0
                b[k] = ew[iy]
            elif iy == 0:
                A[k, k] = 1.0
                b[k] = ew[0] * np.cosh(Gam * xs[ix]) / np.cosh(Gam * wx / 2.0)
            elif iy == ny - 1:
                A[k, k] = 1.0
                b[k] = ew[-1] * np.cosh(Gam * xs[ix]) / np.cosh(Gam * wx / 2.0)
            else:
                A[k, k] = -2.0 * inv_dx2 - 2.0 * inv_dy2 - Gam**2
                A[k, idx(iy, ix - 1)] = inv_dx2
                A[k, idx(iy, ix + 1)] = inv_dx2
                A[k, idx(iy - 1, ix)] = inv_dy2
                A[k, idx(iy + 1, ix)] = inv_dy2
    E = spsolve(csr_matrix(A), b).reshape((ny, nx))
    ix0 = nx // 2
    e_axis = E[:, ix0]
    imask = (yw >= 100e-9) & (yw <= 500e-9)
    idxs = np.where(imask)[0]
    peaks = [i for i in idxs if abs(e_axis[i]) >= abs(e_axis[i - 1]) and abs(e_axis[i]) >= abs(e_axis[i + 1])]
    ip = max(peaks, key=lambda i: abs(e_axis[i])) if peaks else idxs[np.argmax(np.abs(e_axis[idxs]))]
    e0 = E[ip, ix0]
    d2x = (-E[ip, ix0 - 2] + 16 * E[ip, ix0 - 1] - 30 * E[ip, ix0] + 16 * E[ip, ix0 + 1] - E[ip, ix0 + 2]) / (12 * dx**2)
    d2y = (-E[ip - 2, ix0] + 16 * E[ip - 1, ix0] - 30 * E[ip, ix0] + 16 * E[ip + 1, ix0] - E[ip + 2, ix0]) / (12 * dy**2)
    d1y = (E[ip - 2, ix0] - 8 * E[ip - 1, ix0] + 8 * E[ip + 1, ix0] - E[ip + 2, ix0]) / (12 * dy)
    return {
        "y_nm": yw[ip] * 1e9,
        "e0_norm": abs(e0),
        "eta_x": (d2x / e0 / Gam**2).real,
        "eta_y": (d2y / e0 / Gam**2).real,
        "chi_x": (d2x / e0 / Gam**2).imag,
        "chi_y": (d2y / e0 / Gam**2).imag,
        "a_yR": (d1y / e0 / Gam).real,
        "a_yI": (d1y / e0 / Gam).imag,
        "res": abs((d2x + d2y) / e0 - Gam**2) / Gam**2,
    }


def solve_helmholtz_tall_bow(wx, hy, Gam, dphi_deg, nx=51, ny=161):
    """Exact 2D (x,y) modified Helmholtz PDE for tall Chlouba-2023 pillar with sidewall phase bow."""
    pad = 200e-9
    xs = np.linspace(-wx / 2.0, wx / 2.0, nx)
    ys = np.linspace(-hy / 2.0 - pad, hy / 2.0 + pad, ny)
    dx, dy = xs[1] - xs[0], ys[1] - ys[0]
    dphi_rad = np.deg2rad(dphi_deg)
    a_ref = 110e-9
    N = nx * ny
    A = lil_matrix((N, N), dtype=np.complex128)
    b = np.zeros(N, dtype=np.complex128)
    def idx(iy, ix): return iy * nx + ix
    inv_dx2, inv_dy2 = 1.0 / dx**2, 1.0 / dy**2
    for iy, yv in enumerate(ys):
        for ix, xv in enumerate(xs):
            k = idx(iy, ix)
            if ix == 0 or ix == nx - 1:
                if abs(yv) <= hy / 2.0 + 1e-12:
                    A[k, k] = 1.0
                    b[k] = np.exp(1j * dphi_rad * (yv / a_ref)**2)
                else:
                    A[k, k] = 1.0 / dx + Gam
                    A[k, idx(iy, 1 if ix == 0 else nx - 2)] = -1.0 / dx
            elif iy == 0:
                A[k, idx(1, ix)] = 1.0 / dy
                A[k, k] = -1.0 / dy - Gam
            elif iy == ny - 1:
                A[k, k] = 1.0 / dy + Gam
                A[k, idx(ny - 2, ix)] = -1.0 / dy
            else:
                A[k, k] = -2.0 * inv_dx2 - 2.0 * inv_dy2 - Gam**2
                A[k, idx(iy, ix - 1)] = inv_dx2
                A[k, idx(iy, ix + 1)] = inv_dx2
                A[k, idx(iy - 1, ix)] = inv_dy2
                A[k, idx(iy + 1, ix)] = inv_dy2
    E = spsolve(csr_matrix(A), b).reshape((ny, nx))
    ix0, iy0 = nx // 2, ny // 2
    e0 = E[iy0, ix0]
    d2x = (-E[iy0, ix0 - 2] + 16 * E[iy0, ix0 - 1] - 30 * E[iy0, ix0] + 16 * E[iy0, ix0 + 1] - E[iy0, ix0 + 2]) / (12 * dx**2)
    d2y = (-E[iy0 - 2, ix0] + 16 * E[iy0 - 1, ix0] - 30 * E[iy0, ix0] + 16 * E[iy0 + 1, ix0] - E[iy0 + 2, ix0]) / (12 * dy**2)
    return (d2x / e0 / Gam**2).real, (d2y / e0 / Gam**2).real, (d2x / e0 / Gam**2).imag, (d2y / e0 / Gam**2).imag


def make_dimless_forces(eta_x, chi=0.0):
    eta_y = 1.0 - eta_x
    kx = np.sqrt(complex(eta_x, chi))
    ky = np.sqrt(complex(eta_y, -chi))
    assert abs(kx**2 + ky**2 - 1.0) < 1e-13

    def forces(x, y, phi, phi_s, K0_L2):
        cx, sx = np.cosh(kx * x), np.sinh(kx * x)
        cy, sy = np.cosh(ky * y), np.sinh(ky * y)
        f_val = cx * cy
        df_dx = kx * sx * cy
        df_dy = cx * ky * sy
        eip = np.exp(1j * (phi_s + phi))
        return (-K0_L2 * np.imag(df_dx * eip),
                -K0_L2 * np.imag(df_dy * eip),
                -K0_L2 * (np.real(f_val * eip) - np.cos(phi_s)))
    return forces


def track_dimless(st0, n_cells, phi0, th0, forces, ax_lim=1.0, ay_lim=1.0, aphi_lim=np.pi, n_sub_h=6):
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
                x = x + ch * px
                y = y + ch * py
                phi = phi + ch * pphi
                if d_y != 0.0:
                    dh = d_y * h
                    fx, fy, fphi = forces(x, y, phi, phi_s, K0_L2)
                    px = px + dh * fx
                    py = py + dh * fy
                    pphi = pphi + dh * fphi
            st[0, idx], st[1, idx] = x, px
            st[2, idx], st[3, idx] = y, py
            st[4, idx], st[5, idx] = phi, pphi
            alive[idx] = (np.abs(x) < ax_lim) & (np.abs(y) < ay_lim) & (np.abs(phi) < aphi_lim) & np.isfinite(x) & np.isfinite(y) & np.isfinite(phi)

    for _ in range(n_cells):
        run_seg(+phi0, 0.5, n_sub_h)
        run_seg(-phi0, 1.0, 2 * n_sub_h)
        run_seg(+phi0, 0.5, n_sub_h)
        if not np.any(alive):
            break
    return alive, st


def build_chirped_lattice(T0_eV, L_tot, lam, E0, phi0, eta_x, th_max_op=1.30):
    """Adiabatically chirped APF lattice tracking exact reference energy T_r(z)."""
    segs = []
    z = 0.0
    T_r = T0_eV
    k0 = 2.0 * np.pi / lam
    eta_scale = np.sqrt(max(abs(eta_x), 1.0))

    def local_L_half(T_cur):
        b, g = kin_params(T_cur)
        kz = k0 / b
        K0 = (E0 * kz) / (MC2_EV * b**2 * g**3)
        return th_max_op / (eta_scale * np.sqrt(K0 * np.sin(phi0)))

    Lh = local_L_half(T_r)
    seg0 = min(0.5 * Lh, L_tot - z)
    segs.append((seg0, +phi0))
    z += seg0
    T_r += E0 * np.cos(phi0) * seg0
    sign = -1.0
    while z < L_tot - 1e-12:
        Lh = local_L_half(T_r)
        seg_len = min(Lh, L_tot - z)
        segs.append((seg_len, sign * phi0))
        z += seg_len
        T_r += E0 * np.cos(phi0) * seg_len
        sign = -sign
    return segs, T_r


def track_accelerating_6d(x0, px0, y0, py0, phi0_arr, gamma0_arr, T_r0_eV, segs, lam, E0,
                          eta_x, chi, alpha_yI, ax_m, ay_m, laser_on=True, n_sub_per_seg=8):
    """Exact 4th-order Yoshida symplectic integration of separable relativistic 6D Hamiltonian H_z."""
    k0 = 2.0 * np.pi / lam
    eta_y = 1.0 - eta_x
    kx = np.sqrt(complex(eta_x, chi))
    ky = np.sqrt(complex(eta_y, -chi))
    c_odd = (1j * alpha_yI / ky) if abs(ky) > 1e-12 else 0.0
    E0_eff = E0 if laser_on else 0.0
    a_acc = E0_eff / MC2_EV

    x, px = x0.copy(), px0.copy()
    y, py = y0.copy(), py0.copy()
    phi, gam = phi0_arr.copy(), gamma0_arr.copy()
    alive = np.ones(len(x), dtype=bool)
    T_r = T_r0_eV
    prev_phi_s = segs[0][1]

    for seg_len, phi_s in segs:
        dphi_jump = phi_s - prev_phi_s
        if abs(dphi_jump) > 1e-12:
            phi += dphi_jump
            prev_phi_s = phi_s
        h = seg_len / n_sub_per_seg
        for _ in range(n_sub_per_seg):
            T_mid = T_r + 0.5 * E0 * np.cos(phi_s) * h
            br, gr = kin_params(T_mid)
            kz = k0 / br
            Gam = kz / gr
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
                    tx, ty = Gam * xi, Gam * yi
                    cx, sx = np.cosh(kx * tx), np.sinh(kx * tx)
                    cy, sy = np.cosh(ky * ty), np.sinh(ky * ty)
                    if abs(alpha_yI) > 0.0:
                        fy_w = cy + c_odd * sy
                        dfy_w = ky * (sy + c_odd * cy)
                    else:
                        fy_w = cy
                        dfy_w = ky * sy
                    f_val = cx * fy_w
                    df_dx = kx * sx * fy_w
                    df_dy = cx * dfy_w
                    eip = np.exp(1j * phii)
                    pxi = pxi - dh * (a_acc * Gam / k0) * np.imag(df_dx * eip)
                    pyi = pyi - dh * (a_acc * Gam / k0) * np.imag(df_dy * eip)
                    gami = gami + dh * a_acc * np.real(f_val * eip)
            x[idx], px[idx], y[idx], py[idx], phi[idx], gam[idx] = xi, pxi, yi, pyi, phii, gami
            alive[idx] = (np.abs(xi) < ax_m) & (np.abs(yi) < ay_m) & (gami > 1.001) & np.isfinite(xi) & np.isfinite(yi) & np.isfinite(gami)
            T_r += E0 * np.cos(phi_s) * h

    return alive, x, px, y, py, phi - prev_phi_s, (gam - 1.0) * MC2_EV, T_r


def sample_matched_nanotip(N, T0_eV, eps_n, lam, E0, phi0, eta_x, chi, th_max_op=1.30,
                           dE_rms_eV=15.0, dphi_rms=0.08, seed=42):
    rng = np.random.default_rng(seed)
    b0, g0 = kin_params(T0_eV)
    bg0 = b0 * g0
    k0 = 2.0 * np.pi / lam
    kz0 = k0 / b0
    K0 = (E0 * kz0) / (MC2_EV * b0**2 * g0**3)
    eta_scale = np.sqrt(max(abs(eta_x), 1.0))
    L0 = th_max_op / (eta_scale * np.sqrt(K0 * np.sin(phi0)))
    th0 = np.sqrt(K0 * np.sin(phi0)) * L0
    eta_y = 1.0 - eta_x
    b_dc = chi / np.tan(phi0)
    ok_x, _, bx_hat, _ = sym_cell_twiss((eta_x + b_dc) * th0**2, (-eta_x + b_dc) * th0**2)
    ok_y, _, by_hat, _ = sym_cell_twiss((eta_y - b_dc) * th0**2, (-eta_y - b_dc) * th0**2)
    beta_x_m = (bx_hat * L0) if ok_x else 20e-6
    beta_y_m = (by_hat * L0) if (ok_y and 0.0 < by_hat < 50.0) else 30e-6
    eps_g = eps_n / bg0
    sig_x = np.clip(np.sqrt(eps_g * beta_x_m), 10e-9, 35e-9)
    sig_y = np.clip(np.sqrt(eps_g * beta_y_m), 10e-9, 35e-9)
    sig_px = eps_n / sig_x
    sig_py = eps_n / sig_y
    return (rng.normal(0.0, sig_x, N), rng.normal(0.0, sig_px, N),
            rng.normal(0.0, sig_y, N), rng.normal(0.0, sig_py, N),
            phi0 + rng.normal(0.0, dphi_rms, N),
            g0 + rng.normal(0.0, dE_rms_eV, N) / MC2_EV)


def main():
    t0 = time.time()
    phi0 = np.deg2rad(60.0)

    # --------------------------------------------------------------------------
    # SECTION 1: Published Benchmark Kinematics & 1D APF Reproduction
    # --------------------------------------------------------------------------
    print("=" * 78)
    print("SECTION 1: PUBLISHED BENCHMARK PARAMETERS & 1D APF REPRODUCTION")
    print("=" * 78)
    bench_meta = [
        ("Chlouba 2023 (Nature 622)",   28.4e3, 40.7e3, 1.93e-6, 22.7e6, 500.0e-6, 225e-9, 2000e-9),
        ("Niedermayer 2021 (PRAppl 16)",26.5e3, 53.0e3, 2.00e-6, 69.3e6, 382.4e-6, 200e-9,  220e-9),
        ("Broaddus 2024 DLA70 (PRL 132)",96.0e3,119.7e3,1.98e-6, 35.0e6, 708.0e-6, 225e-9, 2000e-9),
        ("Broaddus 2024 DLA100 (PRL 132)",96.0e3,119.7e3,1.98e-6,50.0e6, 708.0e-6, 225e-9, 2000e-9),
    ]
    for name, T0, Tf, lam, G_avg, Ltot, wx, wy in bench_meta:
        b0, g0 = kin_params(T0)
        bf, gf = kin_params(Tf)
        bm, gm = kin_params(0.5 * (T0 + Tf))
        kz0, kzf, kzm = 2*np.pi/(b0*lam), 2*np.pi/(bf*lam), 2*np.pi/(bm*lam)
        Gam0, Gamm = kz0 / g0, kzm / gm
        E0 = G_avg / np.cos(phi0)
        K0_0 = (E0 * kz0) / (MC2_EV * b0**2 * g0**3)
        K0_f = (E0 * kzf) / (MC2_EV * bf**2 * gf**3)
        Gq_mid = (E0 * Gamm**2 * np.sin(phi0)) / (kzm * bm * C_LIGHT)
        print(f"  {name:32s}: beta={b0:.4f}->{bf:.4f}, Gam0={Gam0/1e6:.3f} um^-1, "
              f"E0={E0/1e6:5.1f} MV/m, K0(Tf)/K0(T0)={K0_f/K0_0:.3f}, Gq_mid={Gq_mid/1e6:.3f} MT/m")
        if "DLA70" in name:
            # Broaddus 2024 reports 1.4 +/- 0.1 MT/m for DLA70
            assert abs(Gq_mid / 1e6 - 1.4) < 0.12, f"Broaddus DLA70 quad mismatch: {Gq_mid/1e6}"

    # --------------------------------------------------------------------------
    # SECTION 2: Theorem 1 — Exact Complex-Harmonic Floquet Stability
    # --------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 2: THEOREM 1 — COMPLEX-HARMONIC ASYMMETRIC FLOQUET STABILITY")
    print("=" * 78)
    for fd in [0.00, 0.02, 0.05, 0.10, 0.20]:
        th_m = brentq(lambda th: sym_cell_twiss(th**2, -th**2, fd)[3] + 1.0, 0.5, 2.0)
        # Verify exact small-theta asymptotic identity b_defoc = -(eta^2 th0^2 / 12)*(1 + 3*fd)
        th_small = 0.04
        b_num = brentq(lambda b: sym_cell_twiss((1.0 + b)*th_small**2, (-1.0 + b)*th_small**2, fd)[3] - 1.0, -0.05, 0.0, xtol=1e-15)
        b_asym = -(th_small**2 / 12.0) * (1.0 + 3.0 * fd)
        rel_err = abs(b_num - b_asym) / abs(b_asym)
        assert rel_err < 1e-4, f"Asymptotic drift identity failed: {rel_err}"
        print(f"  fd={fd:.2f}: theta_max={th_m:.6f} | small-th (1+3fd) check: ratio={b_num/b_asym:.8f} (err={rel_err:.2e})")

    print("\n  Exact 3D asymmetric stability window chi in [chi_min-, chi_max+] (phi0=60 deg, fd=0):")
    th1_cases = [
        ("1D planar (eta_x=1.000, eta_y=0)",   1.000, 1.35),
        ("FDFD 3-pair DBR (eta_y=-0.168)",     1.1675, 1.25),
        ("Hyperbolic SOI (eta_y=-0.500)",      1.500, 1.10),
        ("Hyperbolic SOI (eta_y=-1.000)",      2.000, 0.95),
        ("Elliptic 4-wall (eta_x=0.500)",      0.500, 1.35),
    ]
    for label, eta_x, th0 in th1_cases:
        eta_y = 1.0 - eta_x
        def stab3d(chi_v):
            b = chi_v / np.tan(phi0)
            return (sym_cell_twiss((eta_x + b)*th0**2, (-eta_x + b)*th0**2)[0]
                    and sym_cell_twiss((eta_y - b)*th0**2, (-eta_y - b)*th0**2)[0]
                    and sym_cell_twiss(-th0**2, +th0**2)[0])
        # Exact root for chi_min- (<0) and chi_max+ (>0)
        b_x_def = brentq(lambda b: sym_cell_twiss((eta_x + b)*th0**2, (-eta_x + b)*th0**2)[3] - 1.0, -3.0, 0.0)
        chi_min = b_x_def * np.tan(phi0)
        if abs(eta_y) < 1e-12:
            chi_max = 0.0
        else:
            b_y_def = brentq(lambda b: sym_cell_twiss((abs(eta_y) + b)*th0**2, (-abs(eta_y) + b)*th0**2)[3] - 1.0, -3.0, 0.0)
            chi_max = -b_y_def * np.tan(phi0)
        # Verify stability inside and instability outside
        assert stab3d(0.5 * chi_min)
        assert not stab3d(chi_min - 1e-3)
        assert not stab3d(chi_max + 1e-3)
        chi_p_sm = (eta_y**2 * th0**2 / 12.0) * np.tan(phi0)
        chi_m_sm = -(eta_x**2 * th0**2 / 12.0) * np.tan(phi0)
        ratio_str = "inf" if chi_max == 0.0 else f"{abs(chi_min)/chi_max:.1f}x"
        print(f"    {label:32s}: [{chi_min:+.5f}, {chi_max:+.5f}] (smooth [{chi_m_sm:+.5f}, {chi_p_sm:+.5f}]), asym={ratio_str}")

    # --------------------------------------------------------------------------
    # SECTION 3: Theorem 2 — Exact Closed-Orbit & Minimum Substrate Reflectivity
    # --------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 3: THEOREM 2 — CLOSED-ORBIT WALL-CRASH & MINIMUM REFLECTIVITY R_min")
    print("=" * 78)
    lam_N = 2.00e-6
    b_N, g_N = kin_params(26.5e3)
    Gam_N = (2.0 * np.pi / (b_N * lam_N)) / g_N
    a_y_t_N = Gam_N * 110e-9  # 220 nm height -> 110 nm half-height -> a_y_tilde = 1.0594

    for eta_y, th0, abs_r, fd in [
        (-0.1678, 1.20, 0.9039, 0.00),
        (-0.1678, 1.20, 0.9039, 0.05),
        (-0.5000, 1.06, 0.5506, 0.00),
        (-1.0000, 0.92, 0.7908, 0.00),
        (-2.0000, 0.75, 0.9826, 0.10),
    ]:
        y_an, Fco = exact_closed_orbit_formula(eta_y, th0, phi0, abs_r, fd)
        y_mat, _ = exact_closed_orbit_matrix(eta_y, th0, phi0, abs_r, fd)
        err = abs(y_an - y_mat)
        assert err < 1e-13, f"Theorem 2 matrix mismatch: {err}"
        Xi_w = (a_y_t_N * (abs(eta_y)**1.5) * th0**2 * (1.0 + 3.0 * fd) * np.tan(phi0)) / (12.0 * Fco)
        R_wall = ((1.0 - Xi_w) / (1.0 + Xi_w))**2 if Xi_w < 1.0 else 0.0
        Xi_h = 0.5 * Xi_w
        R_half = ((1.0 - Xi_h) / (1.0 + Xi_h))**2 if Xi_h < 1.0 else 0.0
        dI_half = 1.0 - R_half
        print(f"  eta_y={eta_y:+.4f}, th0={th0:.2f}, fd={fd:.2f}: |y_an-y_mat|={err:.2e}, F_co={Fco:.4f} | "
              f"R_min(wall)={R_wall*100:5.2f}%, R_min(50%)={R_half*100:5.2f}%, |dI/I|_50%={dI_half*100:4.2f}%")

    print("\n  Exact Abeles 2x2 Multilayer Reflectivity at lambda = 2.00 um (n_Si=3.45, n_SiO2=1.44):")
    d_si_q = lam_N / (4.0 * N_SI)
    d_ox_q = lam_N / (4.0 * N_SIO2)
    for sname, layers, nsub in [
        ("Bare Si substrate", [], N_SI),
        ("SiO2 (lam/4) on Si", [(N_SIO2, d_ox_q)], N_SI),
        ("1-pair SOI Bragg (Si/SiO2/Si)", [(N_SI, d_si_q), (N_SIO2, d_ox_q)], N_SI),
        ("2-pair Si/SiO2 DBR on Si", [(N_SI, d_si_q), (N_SIO2, d_ox_q)] * 2, N_SI),
        ("3-pair Si/SiO2 DBR on Si", [(N_SI, d_si_q), (N_SIO2, d_ox_q)] * 3, N_SI),
        ("4-pair Si/SiO2 DBR on Si", [(N_SI, d_si_q), (N_SIO2, d_ox_q)] * 4, N_SI),
    ]:
        r_c, R_p = abeles_reflectivity(layers, N_VAC, nsub, lam_N)
        print(f"    {sname:32s}: |r|={abs(r_c):.5f}, R={R_p*100:6.2f}%")

    # --------------------------------------------------------------------------
    # SECTION 4: Coupled 2D TM Maxwell FDFD -> 2D (x,y) Vacuum Channel Helmholtz
    # --------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 4: FULL-WAVE 2D TM FDFD -> 2D (x,y) HELMHOLTZ EM EXTRACTION")
    print("=" * 78)
    wx_N = 200e-9
    fdfd_axis = {}
    for label, key, kw in [
        ("Bare Si (R=30.3%)",    "bare_si",  dict(stack_type="bare_si")),
        ("1-pair SOI (R=81.7%)", "soi_1",    dict(stack_type="dbr_1")),
        ("2-pair DBR (R=96.5%)", "dbr_2",    dict(stack_type="dbr_2")),
        ("3-pair DBR (R=99.4%)", "dbr_3",    dict(stack_type="dbr_3")),
        ("Dual-sided (180 deg)", "dual_180", dict(dual_sided=True, dual_phase=np.pi)),
    ]:
        ys_w, e1_w, Gam_w, _ = run_2d_tm_fdfd(lam_N, b_N, 600e-9, nz=36, dy_target=12e-9, **kw)
        p = project_fdfd_to_axis(ys_w, e1_w, Gam_w, wx_N)
        fdfd_axis[key] = p
        assert abs(p["eta_x"] + p["eta_y"] - 1.0) < 1e-3, "Helmholtz real sum rule violated"
        assert abs(p["chi_x"] + p["chi_y"]) < 1e-3, "Helmholtz imag sum rule violated"
        assert p["res"] < 1e-3, f"Helmholtz PDE residual too large: {p['res']}"
        print(f"  {label:22s}: y*={p['y_nm']:5.1f}nm, |e0|/E_inc={p['e0_norm']:.3f} | "
              f"eta_x={p['eta_x']:+.4f}, eta_y={p['eta_y']:+.4f} | chi_x={p['chi_x']:+.4f} | a_yI={p['a_yI']:+.4f}")

    # Verify Bare Si fails Theorem 1 AND 3-pair DBR flips chi_x < 0 and suppresses a_yI by >35x
    assert fdfd_axis["bare_si"]["chi_x"] > 0.025
    assert fdfd_axis["dbr_3"]["chi_x"] < 0.0
    assert abs(fdfd_axis["bare_si"]["a_yI"]) / abs(fdfd_axis["dbr_3"]["a_yI"]) > 35.0

    print("\n  Sub-pixel smooth C-bowed Si pillar on 3-pair DBR (2D TM FDFD, h=600nm, nz=48, dy=12nm):")
    cbow_chi = {}
    for dzb in [-6.0, 0.0, +6.0, +8.0]:
        ys_c, e1_c, Gam_c, dy_c = run_2d_tm_fdfd(lam_N, b_N, 600e-9, stack_type="dbr_3",
                                                 dz_bow_nm=dzb, subpixel=True, nz=48, dy_target=12e-9)
        ip = np.argmin(np.abs(ys_c - 307e-9))
        loc = np.arange(ip - 3, ip + 4)
        ip = loc[np.argmax(np.abs(e1_c[loc]))]
        ev = e1_c[ip]
        d1 = (e1_c[ip - 2] - 8*e1_c[ip - 1] + 8*e1_c[ip + 1] - e1_c[ip + 2]) / (12 * dy_c)
        d2 = (-e1_c[ip - 2] + 16*e1_c[ip - 1] - 30*e1_c[ip] + 16*e1_c[ip + 1] - e1_c[ip + 2]) / (12 * dy_c**2)
        ayI = (d1 / ev / Gam_c).imag
        ky2 = d2 / ev / Gam_c**2
        cbow_chi[dzb] = -ky2.imag
        print(f"    C-bow dz={dzb:+4.1f} nm @110nm: eta_y={ky2.real:+.4f}, chi_x={-ky2.imag:+.4f}, a_yI={ayI:+.4f}")
    assert cbow_chi[-6.0] > +0.025 and cbow_chi[+6.0] < -0.025 and cbow_chi[+8.0] < -0.045

    print("\n  Tall Chlouba-2023 pillar (wx=225nm, hy=2000nm) sidewall phase bow (2D Helmholtz PDE):")
    for ddeg in [-1.5, 0.0, +1.5, +3.0]:
        ex, ey, cx, cy = solve_helmholtz_tall_bow(225e-9, 2000e-9, 9.632e6, ddeg)
        assert abs(ex + ey - 1.0) < 1e-3 and abs(cx + cy) < 1e-3
        print(f"    Phase bow {ddeg:+4.1f} deg @110nm: eta_x={ex:+.4f}, eta_y={ey:+.4f}, chi_x={cx:+.5f}, chi_y={cy:+.5f}")

    # --------------------------------------------------------------------------
    # SECTION 5: Theorem 3 — Exact V_3 Pitchfork Bifurcation & 6D Acceptance Volume
    # --------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 5: THEOREM 3 — CUBIC-COUPLING PITCHFORK BIFURCATION & 6D ACCEPTANCE")
    print("=" * 78)
    th0_t = 0.65
    phi0_t = np.deg2rad(70.0)
    print(f"  Saddle-ridge verification (theta0={th0_t}, phi0=70 deg, 60 APF cells):")
    for eta_y in [-0.25, -0.50, -0.80, -1.10, -1.50, -1.80, -2.00, -2.50]:
        eta_x = 1.0 - eta_y
        _, mu_y, by_w, _ = sym_cell_twiss(eta_y * th0_t**2, -eta_y * th0_t**2)
        _, mu_s, bs_w, _ = sym_cell_twiss(-th0_t**2, +th0_t**2)
        wy, ws = mu_y / 2.0, mu_s / 2.0
        c_cub = th0_t**2 / np.tan(phi0_t)
        phi_S = 2.0 * ws**2 / c_cub
        U_S = 2.0 * ws**6 / (3.0 * c_cub**2)
        r_bif = wy**2 / (2.0 * abs(eta_y) * ws**2)
        forces = make_dimless_forces(eta_x)
        alphas = np.linspace(0.05, 1.4, 136)
        st = np.zeros((6, len(alphas)))
        if r_bif < 1.0:
            phi_Y = r_bif * phi_S
            y_Y = np.sqrt(phi_Y * (phi_S - phi_Y) / abs(eta_y))
            st[2] = alphas * y_Y * np.sqrt(by_w * wy)
            st[4] = alphas * phi_Y * np.sqrt(bs_w * ws)
            U_th = r_bif**2 * (3.0 - 2.0 * r_bif)
        else:
            st[4] = alphas * phi_S * np.sqrt(bs_w * ws)
            U_th = 1.0
        alive, _ = track_dimless(st, 60, phi0_t, th0_t, forces, ax_lim=2.5, ay_lim=2.5)
        a_max = alphas[alive].max()
        if r_bif < 1.0:
            yb, pb = a_max * y_Y, a_max * phi_Y
            E_esc = 0.5*(wy**2*yb**2 + ws**2*pb**2) + 0.5*c_cub*(eta_y*yb**2*pb - pb**3/3.0)
        else:
            pb = a_max * phi_S
            E_esc = 0.5*ws**2*pb**2 - (c_cub/6.0)*pb**3
        rel_err = (E_esc / U_S - U_th) / U_th
        assert abs(rel_err) < 0.015, f"Theorem 3 saddle mismatch: {rel_err}"
        print(f"    eta_y={eta_y:+.2f}, r={r_bif:.3f}: U_Y/U_S(th)={U_th:.4f}, 6D={E_esc/U_S:.4f} (rel_err={rel_err:+.2%})")

    print("\n  Matched 6D nonlinear acceptance volume comparison (phi0=60 deg, ax=ay=1.0, 40 cells, N=20000):")
    acc_cfgs = [
        ("Elliptic 4-wall (eta_x=0.50)",      0.50,  0.000, 1.35,               (0.45, 0.25, 0.45, 0.25, 0.30, 0.20)),
        ("Hyperbolic SOI (eta_y=-0.25)",     1.25,  0.000, 1.35/np.sqrt(1.25), (0.30, 0.22, 0.26, 0.12, 0.30, 0.20)),
        ("Hyperbolic SOI (eta_y=-0.50)",     1.50,  0.000, 1.35/np.sqrt(1.50), (0.28, 0.22, 0.22, 0.12, 0.28, 0.18)),
        ("Hyperbolic SOI (eta_y=-1.00)",     2.00,  0.000, 1.35/np.sqrt(2.00), (0.26, 0.22, 0.12, 0.10, 0.22, 0.14)),
        ("Hyperbolic SOI (eta_y=-2.00)",     3.00,  0.000, 1.35/np.sqrt(3.00), (0.16, 0.15, 0.06, 0.06, 0.16, 0.09)),
        ("FDFD 2-pair DBR (chi=0 ref)",      1.1674,0.000, 1.35/np.sqrt(1.1674),(0.32,0.24, 0.30, 0.12, 0.30, 0.20)),
        ("FDFD 2-pair DBR (chi=-0.0076)",    1.1674,-0.0076,1.35/np.sqrt(1.1674),(0.34,0.26,0.40, 0.18, 0.30, 0.20)),
        ("Hybrid DBR+C-bow (chi=-0.045)",    1.1675,-0.045,1.35/np.sqrt(1.1675),(0.38,0.28, 0.65, 0.28, 0.30, 0.20)),
        ("Complex 1D (eta_y=0, chi=-0.030)", 1.00, -0.030, 1.35,               (0.45, 0.34, 1.00, 0.36, 0.32, 0.24)),
        ("Complex 1D (eta_y=0, chi=-0.060)", 1.00, -0.060, 1.35,               (0.42, 0.32, 1.00, 0.45, 0.32, 0.24)),
    ]
    Nmc = 20000
    vols = {}
    for name, eta_x, chi_v, th0, lims in acc_cfgs:
        rng = np.random.default_rng(2025)
        st = np.vstack([rng.uniform(-L, L, Nmc) for L in lims])
        box_vol = np.prod([2.0 * L for L in lims])
        alive, _ = track_dimless(st, 40, phi0, th0, make_dimless_forces(eta_x, chi_v), ax_lim=1.0, ay_lim=1.0)
        k_surv = int(np.sum(alive))
        vol = box_vol * (k_surv / Nmc)
        se = box_vol * np.sqrt(max(k_surv, 1)) / Nmc
        vols[name] = vol
        print(f"    {name:34s}: n={k_surv:4d}/{Nmc} ({k_surv/Nmc*100:5.2f}%), 6D_Vol=({vol*1e5:7.2f} +/- {se*1e5:5.2f})e-5")
    ratio_vs_hyp1 = vols["Complex 1D (eta_y=0, chi=-0.030)"] / vols["Hyperbolic SOI (eta_y=-1.00)"]
    ratio_vs_ell = vols["Complex 1D (eta_y=0, chi=-0.030)"] / vols["Elliptic 4-wall (eta_x=0.50)"]
    print(f"  => Complex 1D (chi=-0.03) / Hyp(-1.0) = {ratio_vs_hyp1:.1f}x | / Elliptic(0.5) = {ratio_vs_ell:.1f}x")
    assert ratio_vs_hyp1 > 300.0 and ratio_vs_ell > 25.0

    # --------------------------------------------------------------------------
    # SECTION 6: Symplectic Jacobian Check & Full Accelerating 6D Benchmarks
    # --------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 6: SYMPLECTICITY CHECK & ACCELERATING 6D PUBLISHED BENCHMARKS")
    print("=" * 78)
    # Verify exact 6D symplecticity (J^T Omega J = Omega and det(J) = 1) via exact variational
    # tangent map of the 4th-order Yoshida propagator across full 26.5 -> 53.0 keV acceleration
    # (and cross-check against centered finite differences)!
    segs_J, _ = build_chirped_lattice(26.5e3, 382.4e-6, 2.00e-6, 69.3e6 / 0.5, phi0, 1.0, th_max_op=1.30)
    _, g0_J = kin_params(26.5e3)
    k0_J = 2.0 * np.pi / 2.00e-6
    E0_J = 69.3e6 / 0.5
    a_acc_J = E0_J / MC2_EV
    kx_J = np.sqrt(complex(1.0, -0.04))
    ky_J = np.sqrt(complex(0.0, +0.04))
    # Propagate single trajectory + exact 6x6 tangent map in canonical (q1,q2,q3,p1,p2,p3) = (k0*x,k0*y,phi,px,py,-gamma)
    x_v, px_v, y_v, py_v, ph_v, g_v = 15e-9, 1e-4, 15e-9, -1e-4, phi0 + 0.02, g0_J + 5.0 / MC2_EV
    J_var = np.eye(6)
    T_r_v = 26.5e3
    prev_ps = segs_J[0][1]
    for seg_len, phi_s in segs_J:
        if abs(phi_s - prev_ps) > 1e-12:
            ph_v += (phi_s - prev_ps)
            prev_ps = phi_s
        h = seg_len / 8
        for _ in range(8):
            T_mid = T_r_v + 0.5 * E0_J * np.cos(phi_s) * h
            br, gr = kin_params(T_mid)
            Gam = (k0_J / br) / gr
            for c_y, d_y in zip(C_YOSH, D_YOSH):
                ch = c_y * h
                pz = np.sqrt(g_v**2 - 1.0 - px_v**2 - py_v**2)
                # Exact drift map: dq/dp = ch * k0 * H_pp (in (k0*x, k0*y, phi, px, py, -gamma))
                # q_dot = k0 * (px/pz, py/pz, g/pz - 1/br) -> d(q_dot)/d(px,py,-g):
                inv_pz3 = 1.0 / pz**3
                Hpp = k0_J * ch * np.array([
                    [(pz**2 + px_v**2) * inv_pz3, px_v * py_v * inv_pz3,       px_v * g_v * inv_pz3],
                    [px_v * py_v * inv_pz3,       (pz**2 + py_v**2) * inv_pz3, py_v * g_v * inv_pz3],
                    [px_v * g_v * inv_pz3,        py_v * g_v * inv_pz3,       (g_v**2 - pz**2) * inv_pz3],
                ])
                S_d = np.eye(6); S_d[:3, 3:] = Hpp
                J_var = S_d @ J_var
                x_v += ch * (px_v / pz)
                y_v += ch * (py_v / pz)
                ph_v += ch * k0_J * (g_v / pz - 1.0 / br)
                if d_y != 0.0:
                    dh = d_y * h
                    tx, ty = Gam * x_v, Gam * y_v
                    cx, sx = np.cosh(kx_J * tx), np.sinh(kx_J * tx)
                    cy, sy = np.cosh(ky_J * ty), np.sinh(ky_J * ty)
                    f_val = cx * cy
                    fx_c, fy_c = kx_J * sx * cy, cx * ky_J * sy
                    fxx_c, fyy_c = (kx_J**2) * f_val, (ky_J**2) * f_val
                    fxy_c = kx_J * ky_J * sx * sy
                    eip = np.exp(1j * ph_v)
                    # H_kick = (a_acc/k0) * Im[f * exp(i*phi)], q=(k0*x, k0*y, phi), p=(px, py, -gamma)
                    # dp/dq = -dh * d^2(k0 * H_kick)/dq^2 (uniform canonical scaling by k0!)
                    # Wait: p_dot = -d H_kick / d(x, y, phi/k0) = -k0 * d H_kick / d(k0*x, k0*y, phi)
                    # So d(dp)/d(q) = -dh * a_acc * H_qq where H_qq = d^2(Im[f*eip])/d(k0*x, k0*y, phi)^2!
                    gk = Gam / k0_J
                    Hqq = a_acc_J * dh * np.array([
                        [gk**2 * np.imag(fxx_c * eip), gk**2 * np.imag(fxy_c * eip), gk * np.real(fx_c * eip)],
                        [gk**2 * np.imag(fxy_c * eip), gk**2 * np.imag(fyy_c * eip), gk * np.real(fy_c * eip)],
                        [gk * np.real(fx_c * eip),     gk * np.real(fy_c * eip),    -np.imag(f_val * eip)],
                    ])
                    S_k = np.eye(6); S_k[3:, :3] = -Hqq
                    J_var = S_k @ J_var
                    px_v -= dh * (a_acc_J * gk) * np.imag(fx_c * eip)
                    py_v -= dh * (a_acc_J * gk) * np.imag(fy_c * eip)
                    g_v += dh * a_acc_J * np.real(f_val * eip)
            T_r_v += E0_J * np.cos(phi_s) * h

    Om = np.block([[np.zeros((3, 3)), np.eye(3)], [-np.eye(3), np.zeros((3, 3))]])
    symp_err = np.max(np.abs(J_var.T @ Om @ J_var - Om))
    det_err = abs(np.linalg.det(J_var) - 1.0)
    # Cross-check J_var against finite-difference Jacobian of track_accelerating_6d
    base = np.array([15e-9, 1e-4, 15e-9, -1e-4, phi0 + 0.02, g0_J + 5.0 / MC2_EV])
    eps_d = 1e-7
    eps = np.array([eps_d / k0_J, eps_d, eps_d / k0_J, eps_d, eps_d, eps_d])
    J_fd = np.zeros((6, 6))
    col_map = [0, 3, 1, 4, 2, 5]  # map [x,px,y,py,phi,g] -> [q1,q2,q3,p1,p2,p3]
    for j in range(6):
        bp = base.copy(); bp[j] += eps[j]
        bm = base.copy(); bm[j] -= eps[j]
        in_arr = np.column_stack([bp, bm])
        al, xf, pxf, yf, pyf, phf, Tf, _ = track_accelerating_6d(
            in_arr[0], in_arr[1], in_arr[2], in_arr[3], in_arr[4], in_arr[5],
            26.5e3, segs_J, 2.00e-6, E0_J, 1.0, -0.04, 0.0, 100e-9, 110e-9, n_sub_per_seg=8
        )
        assert np.all(al), "Jacobian probe lost"
        gf_out = 1.0 + Tf / MC2_EV
        out_p = np.array([k0_J * xf[0], k0_J * yf[0], phf[0], pxf[0], pyf[0], -gf_out[0]])
        out_m = np.array([k0_J * xf[1], k0_J * yf[1], phf[1], pxf[1], pyf[1], -gf_out[1]])
        dq = -eps_d if j == 5 else eps_d
        J_fd[:, col_map[j]] = (out_p - out_m) / (2.0 * dq)
    fd_rel_err = np.linalg.norm(J_var - J_fd) / np.linalg.norm(J_var)
    print(f"  Exact 6D symplectic check (26.5->53.0 keV, 23 cells): "
          f"|det(J)-1|={det_err:.2e}, max|J^T Om J - Om|={symp_err:.2e}, FD-vs-var rel_err={fd_rel_err:.2e}")
    assert det_err < 1e-11 and symp_err < 1e-10 and fd_rel_err < 1e-4, f"Symplecticity failed: {det_err}, {symp_err}, {fd_rel_err}"

    # Full accelerating 6D benchmarks feeding LIVE FDFD parameters from Section 4!
    N_beam = 2500
    eps_n = 10e-12  # 10 pm rad nanotip beam
    p_bare = fdfd_axis["bare_si"]
    p_soi1 = fdfd_axis["soi_1"]
    p_dbr2 = fdfd_axis["dbr_2"]
    p_dbr3 = fdfd_axis["dbr_3"]
    p_dual = fdfd_axis["dual_180"]

    benchmarks_acc = [
        ("Chlouba 2023 (28.4->39.7 keV @ 22.7 MeV/m, 500 um, 225x225 nm)", 28.4e3, 500.0e-6, 1.93e-6, 22.7e6/0.5, 112.5e-9, 112.5e-9),
        ("Niedermayer 2021 (26.5->53.0 keV @ 69.3 MeV/m, 382 um, 200x220 nm)", 26.5e3, 382.4e-6, 2.00e-6, 69.3e6/0.5, 100.0e-9, 110.0e-9),
        ("Broaddus 2024 DLA70 (96->120.8 keV @ 35 MeV/m, 708 um, 225x225 nm)", 96.0e3, 708.0e-6, 1.98e-6, 70.0e6, 112.5e-9, 112.5e-9),
    ]
    for bname, T0, Ltot, lam, E0, ax_m, ay_m in benchmarks_acc:
        print(f"\n  --- {bname} ---")
        cases = [
            ("Laser OFF (ballistic)",           1.0000,  0.0000,         0.0000,         False),
            ("1D planar APF (baseline)",        1.0000,  0.0000,         0.0000,         True),
            ("Bare Si (live FDFD, R=30.3%)",    p_bare["eta_x"], p_bare["chi_x"], p_bare["a_yI"], True),
            ("1-pair SOI (live FDFD, 81.7%)",   p_soi1["eta_x"], p_soi1["chi_x"], p_soi1["a_yI"], True),
            ("2-pair DBR (live FDFD, 96.5%)",   p_dbr2["eta_x"], p_dbr2["chi_x"], p_dbr2["a_yI"], True),
            ("3-pair DBR (live FDFD, 99.4%)",   p_dbr3["eta_x"], p_dbr3["chi_x"], p_dbr3["a_yI"], True),
            ("Dual-sided 180 deg (live FDFD)",  p_dual["eta_x"], p_dual["chi_x"], p_dual["a_yI"], True),
            ("Hyperbolic ideal (eta_y=-0.5)",   1.5000,  0.0000,         0.0000,         True),
            ("Hybrid 3p-DBR + C-bow (chi=-0.04)",p_dbr3["eta_x"],-0.0400,p_dbr3["a_yI"], True),
            ("Complex 1D (eta_y=0, chi=-0.04)", 1.0000, -0.0400,         0.0000,         True),
        ]
        res_map = {}
        for cname, eta_x, chi_v, ayI, lon in cases:
            segs, T_des = build_chirped_lattice(T0, Ltot, lam, E0, phi0, eta_x, th_max_op=1.30)
            x0, px0, y0, py0, ph0, g0 = sample_matched_nanotip(N_beam, T0, eps_n, lam, E0, phi0, eta_x, chi_v)
            alive, xf, pxf, yf, pyf, dphf, Tf_arr, _ = track_accelerating_6d(
                x0, px0, y0, py0, ph0, g0, T0, segs, lam, E0, eta_x, chi_v, ayI, ax_m, ay_m, laser_on=lon, n_sub_per_seg=8
            )
            acc_m = alive & (Tf_arr > T0 + 0.85 * (T_des - T0)) if lon else alive
            acc_pct = np.mean(acc_m) * 100.0
            res_map[cname] = acc_pct
            sx = np.std(xf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
            sy = np.std(yf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
            ym = np.mean(yf[acc_m]) * 1e9 if np.sum(acc_m) > 10 else np.nan
            dE = (np.mean(Tf_arr[acc_m]) - T0) / 1e3 if np.sum(acc_m) > 10 else np.nan
            # Bias-free synchronous-core transfer matrix elements M11_x = dx_out/dx_in, M11_y = dy_out/dy_in
            # around the mean surviving closed orbit (using +/- 4 nm probes with zero initial angle),
            # plus adiabatic vertical betatron phase advance Psi_y / pi:
            if acc_pct > 2.0:
                yc = float(np.mean(y0[acc_m])) if np.sum(acc_m) > 10 else 0.0
                # For shifted closed orbits (e.g. 3-pair DBR), pick the best-centered surviving particle's initial y0
                if abs(ayI) > 1e-3 and np.sum(acc_m) > 10:
                    i_best = np.where(acc_m)[0][np.argmin(np.abs(yf[acc_m] - np.mean(yf[acc_m])) + np.abs(pyf[acc_m]) * 1e-4)]
                    yc = float(y0[i_best])
                dp = 4e-9
                xp_in = np.array([+dp, -dp, 0.0, 0.0])
                yp_in = np.array([yc, yc, yc + dp, yc - dp])
                z0_p = np.zeros(4)
                ph_p = np.full(4, phi0)
                g_p = np.full(4, kin_params(T0)[1])
                al_p, xpf, _, ypf, _, _, _, _ = track_accelerating_6d(
                    xp_in, z0_p, yp_in, z0_p, ph_p, g_p, T0, segs, lam, E0, eta_x, chi_v, ayI,
                    ax_m * 1.5, ay_m * 1.5, laser_on=lon, n_sub_per_seg=8
                )
                M11_x = (xpf[0] - xpf[1]) / (2.0 * dp) if (al_p[0] and al_p[1]) else np.nan
                M11_y = (ypf[2] - ypf[3]) / (2.0 * dp) if (al_p[2] and al_p[3]) else np.nan
            else:
                M11_x, M11_y = np.nan, np.nan
            print(f"    {cname:35s}: acc={acc_pct:5.1f}% | dE={dE:5.2f} keV | "
                  f"sx={sx:4.1f}nm, sy={sy:4.1f}nm, <y>={ym:+5.1f}nm | M11x={M11_x:+.2f}, M11y={M11_y:+.2f}")
        # Key assertions on every published benchmark:
        assert res_map["Bare Si (live FDFD, R=30.3%)"] == 0.0
        assert res_map["1-pair SOI (live FDFD, 81.7%)"] == 0.0
        assert res_map["3-pair DBR (live FDFD, 99.4%)"] > 5.0
        assert res_map["Dual-sided 180 deg (live FDFD)"] > 10.0
        assert res_map["Complex 1D (eta_y=0, chi=-0.04)"] > 2.0 * res_map["Hyperbolic ideal (eta_y=-0.5)"]
        assert res_map["Complex 1D (eta_y=0, chi=-0.04)"] > 2.5 * res_map["1D planar APF (baseline)"]

    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED (runtime: {dt:.1f} s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
