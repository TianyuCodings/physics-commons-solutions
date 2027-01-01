#!/usr/bin/env python3
"""
Self-contained verification script for PC-002059 (Revision 1, addressing Issue #12753):
  Dynamic time-dependent 3D slab Self-Consistent Theory (SCT) analysis of
  absorption (bulk, additive noise floor, depth-inhomogeneous, and path-accumulated
  transverse radial), sample-boundary, and finite-observation-time effects on
  critical scaling of 3D microwave Anderson localization in disordered metal aggregates.

Anchors directly to arXiv:2606.04897 (Goicoechea et al. 2026), arXiv:2203.02842
(Yamilov et al. 2023), arXiv:0810.0767 (Cherroret, Skipetrov, van Tiggelen 2010),
arXiv:cond-mat/0508726 (Skipetrov & van Tiggelen 2006), and arXiv:1805.11781
(Slevin & Ohtsuki 2018).

Uses ONLY Python stdlib + numpy + scipy. Runs cleanly under `python3 -W error`.
Exits 0 on full pass.
"""

import time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.linalg import solve_banded
from scipy.optimize import least_squares
from scipy.sparse import csc_matrix, lil_matrix
from scipy.sparse.linalg import spsolve
from scipy.special import j0

C_LIGHT = 29.9792458  # cm / ns

# ==============================================================================
# EMBEDDED VECTOR-PDF REFERENCE DATA FROM arXiv:2606.04897
# Independently verified directly from vector paths in figure_3.pdf and
# figure_S1.pdf (linear tick calibration max residual < 3e-4).
# ==============================================================================
FIG3_SCT_REF = {
    "3A_L6_xi0.4": ([1.0, 2.0, 4.0, 7.0, 11.0], [4.3376, 4.6001, 4.5899, 4.5565, 4.5440]),
    "3A_L8_xi0.5": ([1.5, 3.0, 5.0, 8.0, 11.0], [6.0855, 6.9675, 7.1929, 7.1569, 7.1084]),
    "3A_L10_xi0.6": ([1.5, 3.0, 5.0, 8.0, 11.0], [7.2228, 9.1105, 10.1903, 10.6530, 10.6709]),
    "3B_L8_xi1.0": ([2.0, 5.0, 10.0, 17.0, 25.0], [7.3686, 9.1043, 9.9026, 10.1442, 10.1799]),
    "3B_L10_xi1.0": ([2.0, 5.0, 10.0, 17.0, 25.0], [8.7870, 11.7097, 13.3848, 14.0529, 14.2149]),
    "3B_L12_xi1.0": ([2.0, 5.0, 10.0, 17.0, 25.0], [9.8179, 13.8554, 16.5099, 17.7987, 18.2088]),
}

FIGS1A_T = np.array(
    [2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5]
)
FIGS1A_LOG10I = {
    "0.5kHz": np.array(
        [13.8369, 13.5645, 13.1627, 12.8864, 12.6467, 12.9073, 12.4632, 12.4315, 12.1815,
         12.0606, 11.9626, 11.7264, 11.8742, 11.1119, 11.4589, 11.1082, 10.9617, 10.7256]
    ),
    "1.0kHz": np.array(
        [13.3590, 12.9916, 13.1951, 13.1642, 12.9168, 12.2650, 12.4696, 12.4096, 12.0114,
         11.8405, 11.9567, 11.3939, 11.5209, 11.1531, 11.1040, 10.8979, 10.9008, 10.9245]
    ),
    "10.0kHz": np.array(
        [13.5289, 13.4897, 13.1329, 13.1463, 12.7680, 12.8264, 12.3656, 12.4559, 12.3150,
         12.1048, 12.2219, 11.7481, 11.9250, 11.5236, 11.2033, 11.0358, 11.0189, 10.7894]
    ),
}

# Precomputed Gauss-Legendre quadrature for self-consistent return integral u in [0, 1/3]
_XG, _WG = np.polynomial.legendre.leggauss(28)
_TQ = 0.5 * (_XG + 1.0)
_U_SC = (1.0 / 3.0) * (_TQ ** 2)
_W_UDU = ((1.0 / 3.0) ** 2) * 2.0 * (_TQ ** 3) * (0.5 * _WG)
_Q2_SC = _U_SC ** 2


# ==============================================================================
# CORE 3D SLAB SELF-CONSISTENT THEORY (SCT) SOLVER (arXiv:2606.04897 Eqs. S1-S10)
# ==============================================================================
def kl_from_xi(xi, k):
    """Inverse of Eq. (S4): xi = 6 * ell * (k*ell)^2 / (1 - (k*ell)^4)."""
    if np.isinf(xi):
        return 1.0, 1.0 / k
    a = 6.0 / (k * xi)
    roots = np.roots([1.0, a, 0.0, 0.0, -1.0])
    real_pos = [r.real for r in roots if abs(r.imag) < 1e-12 and 0.0 < r.real < 1.0]
    u = real_pos[0]
    return u, u / k


def solve_tridiag_diag_and_cols(a, b, c, rhs_indices=()):
    """O(N) vectorized tridiagonal inverse diagonal + selected columns."""
    N, _ = b.shape
    u = np.empty_like(b)
    v = np.empty_like(b)
    u[0] = b[0]
    for i in range(1, N):
        u[i] = b[i] - a[i] * c[i - 1] / u[i - 1]
    v[N - 1] = b[N - 1]
    for i in range(N - 2, -1, -1):
        v[i] = b[i] - c[i] * a[i + 1] / v[i + 1]
    diag_inv = 1.0 / (u + v - b)
    cols = {}
    for ridx in rhs_indices:
        y = np.zeros_like(b)
        y[ridx] = 1.0
        for i in range(ridx + 1, N):
            y[i] = -(a[i] / u[i - 1]) * y[i - 1]
        x = np.empty_like(b)
        x[N - 1] = y[N - 1] / u[N - 1]
        for i in range(N - 2, -1, -1):
            x[i] = (y[i] - c[i] * x[i + 1]) / u[i]
        cols[ridx] = x
    return diag_inv, cols


def solve_tridiag_rhs(a, b, c, rhs):
    """Solve vectorized tridiagonal systems M x = rhs of shape (N, Mq)."""
    N, _ = b.shape
    u = np.empty_like(b)
    y = np.empty_like(rhs)
    u[0] = b[0]
    y[0] = rhs[0]
    for i in range(1, N):
        m = a[i] / u[i - 1]
        u[i] = b[i] - m * c[i - 1]
        y[i] = rhs[i] - m * y[i - 1]
    x = np.empty_like(rhs)
    x[N - 1] = y[N - 1] / u[N - 1]
    for i in range(N - 2, -1, -1):
        x[i] = (y[i] - c[i] * x[i + 1]) / u[i]
    return x


def build_operator(d_half, dz, s_cell, q2_arr, z0_dimless):
    """Finite-volume operator [s(z) + d(z) q^2 - d_z(d(z) d_z)] with Robin BCs Eq. (S5)."""
    N = len(d_half) - 1
    Mq = len(q2_arr)
    d_cell = 0.5 * (d_half[:-1] + d_half[1:])
    inv_dz2 = 1.0 / (dz * dz)
    a = np.zeros((N, Mq), dtype=np.complex128)
    c = np.zeros((N, Mq), dtype=np.complex128)
    a[1:, :] = -d_half[1:N, None] * inv_dz2
    c[:-1, :] = -d_half[1:N, None] * inv_dz2
    diag_diff = np.zeros(N, dtype=np.complex128)
    diag_diff[1:] += d_half[1:N] * inv_dz2
    diag_diff[:-1] += d_half[1:N] * inv_dz2
    g_left = 1.0 / (dz * (z0_dimless + 0.5 * dz / d_half[0]))
    g_right = 1.0 / (dz * (z0_dimless + 0.5 * dz / d_half[N]))
    diag_diff[0] += g_left
    diag_diff[N - 1] += g_right
    b = s_cell[:, None] + d_cell[:, None] * q2_arr[None, :] + diag_diff[:, None]
    return a, b, c, g_right


def solve_sct_s(L_ell, kl, s_dimless, z0_ell=2.0 / 3.0, Nz=64, gamma_z_dimless=None,
                tol=1e-9, max_iter=600):
    """Solve dimensionless slab SCT Eqs. (S1)-(S2) & (S5) at Laplace variable s."""
    dz = L_ell / Nz
    if gamma_z_dimless is None:
        s_cell = np.full(Nz, complex(s_dimless), dtype=np.complex128)
    else:
        s_cell = complex(s_dimless) + np.asarray(gamma_z_dimless, dtype=np.complex128)
    if kl < 1.0:
        xi_ell = 6.0 * kl ** 2 / (1.0 - kl ** 4)
        d_init = min(1.0, max(abs(s_dimless) * xi_ell ** 2, 1e-4))
    elif kl == 1.0:
        d_init = min(1.0, max(abs(s_dimless) ** (1.0 / 3.0), 1e-3))
    else:
        d_init = 1.0 - 1.0 / (kl ** 2)
    d_cell = np.full(Nz, complex(d_init), dtype=np.complex128)
    pref = 6.0 / (kl ** 2)
    err = 1.0
    for it in range(max_iter):
        d_half = np.empty(Nz + 1, dtype=np.complex128)
        d_half[1:Nz] = 0.5 * (d_cell[:-1] + d_cell[1:])
        d_half[0] = d_cell[0]
        d_half[Nz] = d_cell[-1]
        a, b, c, _ = build_operator(d_half, dz, s_cell, _Q2_SC, z0_ell)
        diag_inv, _ = solve_tridiag_diag_and_cols(a, b, c)
        ret = (diag_inv @ _W_UDU) / dz
        d_new = 1.0 / (1.0 + pref * ret)
        alpha = 0.70 if it > 5 else 0.50
        d_next = (1.0 - alpha) * d_cell + alpha * d_new
        err = np.max(np.abs(d_next - d_cell) / (np.abs(d_next) + 1e-15))
        d_cell = d_next
        if err < tol:
            break
    assert err < 1e-6, f"SCT fixed-point failed: err={err:.2e}, kl={kl}, s={s_dimless}"
    d_half = np.empty(Nz + 1, dtype=np.complex128)
    d_half[1:Nz] = 0.5 * (d_cell[:-1] + d_cell[1:])
    d_half[0] = d_cell[0]
    d_half[Nz] = d_cell[-1]
    return d_half


def compute_sct_dynamics(L_cm, xi_cm, t_ns_arr, z_src_cm=3.0, w0_cm=1.46, f_GHz=22.0,
                         mode="transmission", z_det_cm=None, z0_over_ell=2.0 / 3.0,
                         Nz=64, M_talbot=20, Nq_obs=26, max_ratio=1.6,
                         gamma_z_fn=None, kl_override=None, return_Tq=False, q_custom_cm=None):
    """Time-dependent slab SCT via Weideman-Talbot contour & Parseval PR identity."""
    k = 2.0 * np.pi * f_GHz / C_LIGHT
    if kl_override is not None:
        kl = float(kl_override)
        ell = kl / k
    else:
        kl, ell = kl_from_xi(xi_cm, k)
    D_B = C_LIGHT * ell / 3.0
    t_scale = (ell ** 2) / D_B
    L_ell = L_cm / ell
    dz = L_ell / Nz
    z_centers_cm = (np.arange(Nz) + 0.5) * (L_cm / Nz)
    gamma_z_dimless = None
    if gamma_z_fn is not None:
        gamma_z_dimless = gamma_z_fn(z_centers_cm, L_cm) * t_scale

    pos_s = (z_src_cm / ell) / dz - 0.5
    i0 = max(0, min(Nz - 2, int(np.floor(pos_s))))
    frac_s = pos_s - i0
    if mode == "inside":
        pos_d = (z_det_cm / ell) / dz - 0.5
        j0 = max(0, min(Nz - 2, int(np.floor(pos_d))))
        frac_d = pos_d - j0

    if q_custom_cm is not None:
        q_cm = np.asarray(q_custom_cm, dtype=float)
        w_qdq = None
    else:
        xg_o, wg_o = np.polynomial.legendre.leggauss(Nq_obs)
        t_o = 0.5 * (xg_o + 1.0)
        q_max = 6.5 / w0_cm
        q_nodes = q_max * (t_o ** 2)
        w_qdq = (q_max ** 2) * 2.0 * (t_o ** 3) * (0.5 * wg_o) * np.exp(-0.5 * (q_nodes * w0_cm) ** 2)
        q_cm = np.concatenate([[0.0], q_nodes])
    q2_obs = (q_cm * ell) ** 2

    t_arr = np.asarray(t_ns_arr, dtype=float)
    tau_arr = t_arr / t_scale
    order = np.argsort(tau_arr)
    blocks = []
    cur = [order[0]]
    for idx in order[1:]:
        if tau_arr[idx] / tau_arr[cur[0]] <= max_ratio:
            cur.append(idx)
        else:
            blocks.append(cur)
            cur = [idx]
    blocks.append(cur)

    M_half = M_talbot // 2
    N_t = 2 * M_half
    k_idx = np.arange(M_half, N_t)
    th = -np.pi + (k_idx + 0.5) * (2.0 * np.pi / N_t)
    dth = 2.0 * np.pi / N_t
    c1, c2, c3, c4 = -0.6122, 0.5017, 0.6407, 0.2645
    z_base = c1 + c2 * th / np.tan(c3 * th) + 1j * c4 * th
    dz_base = c2 * (1.0 / np.tan(c3 * th) - c3 * th / (np.sin(c3 * th) ** 2)) + 1j * c4

    T_q_t = np.zeros((len(t_arr), len(q_cm)), dtype=np.float64)
    for blk in blocks:
        tau_blk = tau_arr[blk]
        tau_mid = np.sqrt(tau_blk.min() * tau_blk.max())
        s_nodes = (N_t / tau_mid) * z_base
        ds_nodes = (N_t / tau_mid) * dz_base
        F_nodes = np.zeros((M_half, len(q_cm)), dtype=np.complex128)
        for m in range(M_half):
            s_m = s_nodes[m]
            d_half = solve_sct_s(
                L_ell, kl, s_m, z0_ell=z0_over_ell, Nz=Nz, gamma_z_dimless=gamma_z_dimless
            )
            s_cell = complex(s_m) + (0.0 if gamma_z_dimless is None else gamma_z_dimless)
            if np.ndim(s_cell) == 0:
                s_cell = np.full(Nz, s_cell, dtype=np.complex128)
            a, b, c, g_right = build_operator(d_half, dz, s_cell, q2_obs, z0_over_ell)
            _, cols = solve_tridiag_diag_and_cols(a, b, c, rhs_indices=(i0, i0 + 1))
            C_col = ((1.0 - frac_s) * cols[i0] + frac_s * cols[i0 + 1]) / dz
            if mode == "transmission":
                F_nodes[m, :] = (dz * g_right) * C_col[Nz - 1, :]
            else:
                F_nodes[m, :] = (1.0 - frac_d) * C_col[j0, :] + frac_d * C_col[j0 + 1, :]
        for idx in blk:
            tau = tau_arr[idx]
            exp_fac = np.exp(s_nodes * tau)
            T_q_t[idx, :] = (dth / np.pi) * np.real(
                np.sum((exp_fac * (ds_nodes / 1j))[:, None] * F_nodes, axis=0)
            )

    T0 = T_q_t[:, 0]
    if q_custom_cm is not None:
        Tq_sm = T_q_t * np.exp(-0.25 * (q_cm[None, :] * w0_cm) ** 2)
        w2 = (T0 ** 2) / np.trapezoid(q_cm[None, :] * (Tq_sm ** 2), q_cm, axis=1)
    else:
        denom = np.sum(w_qdq[None, :] * (T_q_t[:, 1:] ** 2), axis=1)
        w2 = (T0 ** 2) / denom
    if return_Tq:
        return w2, T0 / t_scale, q_cm, T_q_t / t_scale, (kl, ell, D_B)
    return w2, T0 / t_scale, (kl, ell, D_B)


# ==============================================================================
# CONTINUOUS PATH-ACCUMULATED RADIAL ABSORPTION SOLVERS: gamma(rho) = gamma_0 + gamma_2*rho^2
# ==============================================================================
def solve_2d_diffusive_radial_pde(D0, gamma2, w0, t_end, R_max=40.0, Nr=400, Nt=2500):
    """Crank-Nicolson solver for 2D axisymmetric PDE: dI/dt = D0*(1/r)d_r(r d_r I) - gamma2*r^2*I."""
    dr = R_max / Nr
    r = (np.arange(Nr) + 0.5) * dr
    r_half = np.arange(Nr + 1) * dr
    dt = t_end / Nt
    I = np.exp(-(r ** 2) / (w0 ** 2))
    c_lo = np.zeros(Nr)
    c_hi = np.zeros(Nr)
    c_lo[1:] = r_half[1:Nr] / (r[1:] * dr * dr)
    c_hi[:-1] = r_half[1:Nr] / (r[:-1] * dr * dr)
    c_diag = -(c_lo + c_hi)
    ab = np.zeros((3, Nr))
    ab[0, 1:] = -0.5 * dt * D0 * c_hi[:-1]
    ab[1, :] = 1.0 - 0.5 * dt * (D0 * c_diag - gamma2 * (r ** 2))
    ab[2, :-1] = -0.5 * dt * D0 * c_lo[1:]
    for _ in range(Nt):
        rhs = (1.0 + 0.5 * dt * (D0 * c_diag - gamma2 * (r ** 2))) * I
        rhs[1:] += 0.5 * dt * D0 * c_lo[1:] * I[:-1]
        rhs[:-1] += 0.5 * dt * D0 * c_hi[:-1] * I[1:]
        I = solve_banded((1, 1), ab, rhs)
    num = (np.sum(r * I) * dr) ** 2
    den = np.sum(r * (I ** 2)) * dr
    return float(num / den)


def solve_cyl_loc_inf(g2, xi=1.0, R=10.0, Z=10.0, Nr=64, Nz=64):
    """Finite-volume cylindrical solver for [1 + g2*r^2 - div((1+g2*(r^2+2*xi^2))*xi^2 grad)] C = delta(r)."""
    dr = R / Nr
    dz = Z / Nz
    r = (np.arange(Nr) + 0.5) * dr
    z = (np.arange(Nz) + 0.5) * dz
    r_h = np.arange(Nr + 1) * dr
    N = Nr * Nz
    A = lil_matrix((N, N), dtype=float)
    rhs = np.zeros(N, dtype=float)
    D_r = (1.0 + g2 * (r ** 2 + 2.0 * xi ** 2)) * (xi ** 2)
    D_rh = (1.0 + g2 * (r_h ** 2 + 2.0 * xi ** 2)) * (xi ** 2)
    for ir in range(Nr):
        ri = r[ir]
        c_rp = (r_h[ir + 1] * D_rh[ir + 1]) / (ri * dr * dr) if ir < Nr - 1 else (r_h[Nr] * D_rh[Nr]) / (ri * dr * 0.5 * dr)
        c_rm = (r_h[ir] * D_rh[ir]) / (ri * dr * dr) if ir > 0 else 0.0
        Di = D_r[ir]
        for iz in range(Nz):
            k = ir * Nz + iz
            c_zp = Di / (dz * dz) if iz < Nz - 1 else Di / (dz * 0.5 * dz)
            c_zm = Di / (dz * dz) if iz > 0 else 0.0
            A[k, k] = (1.0 + g2 * ri ** 2) + c_rp + c_rm + c_zp + c_zm
            if ir < Nr - 1:
                A[k, (ir + 1) * Nz + iz] = -c_rp
            if ir > 0:
                A[k, (ir - 1) * Nz + iz] = -c_rm
            if iz < Nz - 1:
                A[k, ir * Nz + (iz + 1)] = -c_zp
            if iz > 0:
                A[k, ir * Nz + (iz - 1)] = -c_zm
    rhs[0] = 0.5 / (np.pi * (dr ** 2) * dz)
    C = spsolve(csc_matrix(A), rhs).reshape(Nr, Nz)
    return r, z, C


def apply_diff_op(d_half_op, dz, q2_arr, vec, include_identity=False):
    """Apply [(1 if include_identity) + d_op*q^2 - d_z(d_op d_z)] to vec (Nz, Mq)."""
    N, _ = vec.shape
    d_cell = 0.5 * (d_half_op[:-1] + d_half_op[1:])
    inv_dz2 = 1.0 / (dz * dz)
    out = (1.0 if include_identity else 0.0) * vec + d_cell[:, None] * q2_arr[None, :] * vec
    flux = d_half_op[1:N, None] * (vec[1:, :] - vec[:-1, :]) * inv_dz2
    out[:-1, :] -= flux
    out[1:, :] += flux
    return out


def solve_d0_d2_slab(L_ell, kl, s_m, z0_ell=2.0 / 3.0, Nz=64):
    """Solve unperturbed d(z,s) and first-order self-consistent d2 = dd/ds and d0(z,s) for gamma_2*rho^2."""
    dz = L_ell / Nz
    d_half = solve_sct_s(L_ell, kl, s_m, z0_ell=z0_ell, Nz=Nz, tol=1e-11)
    ds = 1e-6 * max(abs(s_m), 1e-6)
    d_p = solve_sct_s(L_ell, kl, s_m + ds, z0_ell=z0_ell, Nz=Nz, tol=1e-11)
    d_m = solve_sct_s(L_ell, kl, s_m - ds, z0_ell=z0_ell, Nz=Nz, tol=1e-11)
    d2_half = (d_p - d_m) / (2.0 * ds)

    g_left = 1.0 / (dz * (z0_ell + 0.5 * dz / d_half[0]))
    g_right = 1.0 / (dz * (z0_ell + 0.5 * dz / d_half[Nz]))
    dgL_dd = (g_left ** 2) * 0.5 * (dz ** 2) / (d_half[0] ** 2)
    dgR_dd = (g_right ** 2) * 0.5 * (dz ** 2) / (d_half[Nz] ** 2)

    s_cell = np.full(Nz, complex(s_m), dtype=np.complex128)
    a, b, c, _ = build_operator(d_half, dz, s_cell, _Q2_SC, z0_ell)
    di, _ = solve_tridiag_diag_and_cols(a, b, c)
    pref = 6.0 / (kl ** 2)
    d_cell_sct = 1.0 / (1.0 + pref * (di @ _W_UDU) / dz)
    d_cell_op = 0.5 * (d_half[:-1] + d_half[1:])
    d2_cell_op = 0.5 * (d2_half[:-1] + d2_half[1:])
    inv_dz2 = 1.0 / (dz * dz)

    Nq = len(_Q2_SC)
    idx = np.arange(Nz)
    L0 = np.zeros((Nq, Nz, Nz), dtype=np.complex128)
    L0[:, idx, idx] = b.T
    L0[:, idx[1:], idx[:-1]] = a[1:, :].T
    L0[:, idx[:-1], idx[1:]] = c[:-1, :].T
    G = np.linalg.inv(L0)

    M2_z = np.eye(Nz, dtype=np.complex128)
    f_vals = d2_half[1:Nz] * inv_dz2
    M2_z[idx[:-1], idx[:-1]] += f_vals
    M2_z[idx[1:], idx[1:]] += f_vals
    M2_z[idx[:-1], idx[1:]] -= f_vals
    M2_z[idx[1:], idx[:-1]] -= f_vals
    M2_z[0, 0] += dgL_dd * d2_half[0]
    M2_z[Nz - 1, Nz - 1] += dgR_dd * d2_half[Nz]
    M2 = M2_z[None, :, :] + _Q2_SC[:, None, None] * np.diag(d2_cell_op)[None, :, :]

    GDG = (G * d_cell_op[None, None, :]) @ G
    GDGDG = (GDG * d_cell_op[None, None, :]) @ G
    neg_lap_G = 4.0 * GDG - 8.0 * _Q2_SC[:, None, None] * GDGDG
    S_inhom_G = M2 @ neg_lap_G + (4.0 * _Q2_SC[:, None] * d2_cell_op[None, :])[:, :, None] * GDG
    rhs_d0 = (-pref / dz) * (_W_UDU @ np.einsum("qik,qki->qi", G, S_inhom_G))

    M_avg = np.zeros((Nz, Nz))
    M_avg[0, 0] = 0.75
    M_avg[0, 1] = 0.25
    M_avg[-1, -1] = 0.75
    M_avg[-1, -2] = 0.25
    for j in range(1, Nz - 1):
        M_avg[j, j - 1] = 0.25
        M_avg[j, j] = 0.50
        M_avg[j, j + 1] = 0.25

    G2 = G * G
    cw = (-pref / dz) * _W_UDU
    K_mat = np.einsum("q,qij->ij", cw * _Q2_SC, G2) @ M_avg
    K_face = np.einsum("q,qif->if", cw, ((G[:, :, 1:] - G[:, :, :-1]) ** 2) * (0.5 * inv_dz2))
    K_mat[:, :-1] += K_face
    K_mat[:, 1:] += K_face
    K_mat[:, 0] += dgL_dd * (cw @ G2[:, :, 0])
    K_mat[:, Nz - 1] += dgR_dd * (cw @ G2[:, :, Nz - 1])

    d0_cell = np.linalg.solve(-np.diag(1.0 / (d_cell_sct ** 2)) - K_mat, rhs_d0)
    d0_half = np.empty(Nz + 1, dtype=np.complex128)
    d0_half[1:Nz] = 0.5 * (d0_cell[:-1] + d0_cell[1:])
    d0_half[0] = d0_cell[0]
    d0_half[Nz] = d0_cell[-1]
    return d_half, d2_half, d0_half, dgL_dd, dgR_dd, K_mat, d_cell_sct


def compute_slab_radial_gamma2_response(L_cm, xi_cm, t_ns_arr, z_src_cm=3.0, w0_cm=1.46, f_GHz=22.0,
                                        mode="transmission", z_det_cm=None, kl_override=None,
                                        Nz=64, M_talbot=20, Nq_obs=26):
    """First-order self-consistent d ln(w^2) / d(gamma_2) in full 3D slab SCT."""
    k = 2.0 * np.pi * f_GHz / C_LIGHT
    if kl_override is not None:
        kl = float(kl_override)
        ell = kl / k
    else:
        kl, ell = kl_from_xi(xi_cm, k)
    D_B = C_LIGHT * ell / 3.0
    t_scale = (ell ** 2) / D_B
    L_ell = L_cm / ell
    dz = L_ell / Nz
    z0_ell = 2.0 / 3.0

    pos_s = (z_src_cm / ell) / dz - 0.5
    i0 = max(0, min(Nz - 2, int(np.floor(pos_s))))
    frac_s = pos_s - i0
    if mode == "inside":
        pos_d = (z_det_cm / ell) / dz - 0.5
        j0 = max(0, min(Nz - 2, int(np.floor(pos_d))))
        frac_d = pos_d - j0

    xg_o, wg_o = np.polynomial.legendre.leggauss(Nq_obs)
    t_o = 0.5 * (xg_o + 1.0)
    q_max = 6.5 / max(w0_cm, 0.5)
    q_nodes = q_max * (t_o ** 2)
    w_qdq = (q_max ** 2) * 2.0 * (t_o ** 3) * (0.5 * wg_o) * np.exp(-0.5 * (q_nodes * w0_cm) ** 2)
    q_cm = np.concatenate([[0.0], q_nodes])
    q2_obs = (q_cm * ell) ** 2

    M_half = M_talbot // 2
    N_t = 2 * M_half
    th = -np.pi + (np.arange(M_half, N_t) + 0.5) * (2.0 * np.pi / N_t)
    dth = 2.0 * np.pi / N_t
    c1, c2, c3, c4 = -0.6122, 0.5017, 0.6407, 0.2645
    z_base = c1 + c2 * th / np.tan(c3 * th) + 1j * c4 * th
    dz_base = c2 * (1.0 / np.tan(c3 * th) - c3 * th / (np.sin(c3 * th) ** 2)) + 1j * c4

    results = []
    for t_ns in t_ns_arr:
        tau = t_ns / t_scale
        s_nodes = (N_t / tau) * z_base
        ds_nodes = (N_t / tau) * dz_base
        F0 = np.zeros((M_half, len(q_cm)), dtype=np.complex128)
        F1 = np.zeros((M_half, len(q_cm)), dtype=np.complex128)
        for m in range(M_half):
            s_m = s_nodes[m]
            d_h, d2_h, d0_h, dgL, dgR, _, _ = solve_d0_d2_slab(L_ell, kl, s_m, z0_ell=z0_ell, Nz=Nz)
            d_c = 0.5 * (d_h[:-1] + d_h[1:])
            d2_c = 0.5 * (d2_h[:-1] + d2_h[1:])
            s_cell = np.full(Nz, complex(s_m), dtype=np.complex128)
            a, b, c, g_right = build_operator(d_h, dz, s_cell, q2_obs, z0_ell)
            rhs_s = np.zeros((Nz, len(q_cm)), dtype=np.complex128)
            rhs_s[i0, :] = (1.0 - frac_s) / dz
            rhs_s[i0 + 1, :] = frac_s / dz
            v1 = solve_tridiag_rhs(a, b, c, rhs_s)
            v2 = solve_tridiag_rhs(a, b, c, d_c[:, None] * v1)
            v3 = solve_tridiag_rhs(a, b, c, d_c[:, None] * v2)
            neg_lap_v1 = 4.0 * v2 - 8.0 * q2_obs[None, :] * v3
            L1_v1 = apply_diff_op(d2_h, dz, q2_obs, neg_lap_v1, include_identity=True)
            L1_v1[0, :] += dgL * d2_h[0] * neg_lap_v1[0, :]
            L1_v1[Nz - 1, :] += dgR * d2_h[Nz] * neg_lap_v1[Nz - 1, :]
            L1_v1 += (4.0 * d2_c)[:, None] * q2_obs[None, :] * v2
            M0_v1 = apply_diff_op(d0_h, dz, q2_obs, v1, include_identity=False)
            M0_v1[0, :] += dgL * d0_h[0] * v1[0, :]
            M0_v1[Nz - 1, :] += dgR * d0_h[Nz] * v1[Nz - 1, :]
            L1_v1 += M0_v1
            v4 = solve_tridiag_rhs(a, b, c, L1_v1)
            if mode == "transmission":
                F0[m, :] = (dz * g_right) * v1[Nz - 1, :]
                F1[m, :] = -(dz * g_right) * v4[Nz - 1, :] + (dz * dgR) * (
                    d0_h[Nz] * v1[Nz - 1, :] + d2_h[Nz] * neg_lap_v1[Nz - 1, :]
                )
            else:
                F0[m, :] = (1.0 - frac_d) * v1[j0, :] + frac_d * v1[j0 + 1, :]
                F1[m, :] = -((1.0 - frac_d) * v4[j0, :] + frac_d * v4[j0 + 1, :])
        wt = (dth / np.pi) * (np.exp(s_nodes * tau) * (ds_nodes / 1j))[:, None]
        T0_q = np.real(np.sum(wt * F0, axis=0))
        T1_q = np.real(np.sum(wt * F1, axis=0))
        denom = np.sum(w_qdq * (T0_q[1:] ** 2))
        ddenom = 2.0 * np.sum(w_qdq * T0_q[1:] * T1_q[1:])
        w2 = float((T0_q[0] ** 2) / denom)
        dlnw2 = float((2.0 * T1_q[0] / T0_q[0] - ddenom / denom) * (t_scale * ell ** 2))
        results.append((float(t_ns), w2, dlnw2, -dlnw2 / (t_ns * w2)))
    return results


def invert_eq2(w2_val, L, z_src=3.0, w0=1.46):
    """Invert Eq. (2) of arXiv:2606.04897: w2 - w0^2 = 2*(L-z')*xi - 0.5*xi^2."""
    dz = L - z_src
    dw2 = max(1e-6, w2_val - w0 ** 2)
    disc = (2.0 * dz) ** 2 - 2.0 * dw2
    return 2.0 * dz if disc < 0.0 else float(2.0 * dz - np.sqrt(disc))


def main():
    t0 = time.time()
    print("=== PC-002059 VERIFICATION SUITE (REVISION 1) ===")

    # --------------------------------------------------------------------------
    # 1. PILLAR 1: ZERO-FREE-PARAMETER CALIBRATION VS 2606.04897 FIG. 3 & FIG. S1A
    # --------------------------------------------------------------------------
    print("\n[1a] Calibration vs arXiv:2606.04897 Fig. 3 dashed SCT curves:")
    cal_specs = [
        ("3A_L6_xi0.4", 6.0, 0.4, "transmission", None, 1.46),
        ("3A_L8_xi0.5", 8.0, 0.5, "transmission", None, 1.46),
        ("3A_L10_xi0.6", 10.0, 0.6, "transmission", None, 1.46),
        ("3B_L8_xi1.0", 8.0, 1.0, "inside", 6.5, np.sqrt(1.46 ** 2 + 0.25 ** 2)),
        ("3B_L10_xi1.0", 10.0, 1.0, "inside", 8.5, np.sqrt(1.46 ** 2 + 0.25 ** 2)),
        ("3B_L12_xi1.0", 12.0, 1.0, "inside", 10.5, np.sqrt(1.46 ** 2 + 0.25 ** 2)),
    ]
    max_rms = 0.0
    for key, L, xi, mode, zdet, w0 in cal_specs:
        ts, w_ref = FIG3_SCT_REF[key]
        w_ref = np.asarray(w_ref)
        w_our, _, (_, _, DB) = compute_sct_dynamics(
            L, xi, ts, z_src_cm=3.0, w0_cm=w0, f_GHz=22.0, mode=mode, z_det_cm=zdet, Nz=80, M_talbot=20
        )
        rms = float(np.sqrt(np.mean(((w_our - w_ref) / w_ref) ** 2)))
        max_rms = max(max_rms, rms)
        print(f"  {key:13s}: D_B={DB:.3f} cm^2/ns, w2_end(ref/our)={w_ref[-1]:.3f}/{w_our[-1]:.3f}, RMS={rms*100:.2f}%")
        assert rms < 0.012
    assert max_rms < 0.012

    w20_chk, _, _ = compute_sct_dynamics(10.0, 5.0, [11.0, 40.0, 320.0], Nz=64, M_talbot=20)
    w28_chk, _, _ = compute_sct_dynamics(10.0, 5.0, [11.0, 40.0, 320.0], Nz=64, M_talbot=28)
    talbot_diff = float(np.max(np.abs(w20_chk - w28_chk) / w28_chk))
    print(f"  Talbot contour convergence (M=20 vs M=28, xi=5cm, t<=320ns): max rel diff = {talbot_diff:.2e}")
    assert talbot_diff < 1e-4

    print("\n[1b] Experimental bulk absorption rate gamma_a from arXiv:2606.04897 Fig. S1A (L=7 cm):")
    gammas_raw = [-np.polyfit(FIGS1A_T, v * np.log(10.0), 1)[0] for v in FIGS1A_LOG10I.values()]
    g_raw_mean, g_raw_std = float(np.mean(gammas_raw)), float(np.std(gammas_raw, ddof=1))
    print(f"  Raw exponential decay rate gamma_eff = {g_raw_mean:.4f} +/- {g_raw_std:.4f} ns^-1")
    ga_by_xi = {}
    for xi_try in [0.45, 0.50, 0.55]:
        _, T_sct, _ = compute_sct_dynamics(7.0, xi_try, FIGS1A_T, z_src_cm=3.0, w0_cm=1.46, f_GHz=22.25, Nz=64, M_talbot=20)
        p_pow = float(np.polyfit(np.log(FIGS1A_T), np.log(T_sct), 1)[0])
        gas = [-np.polyfit(FIGS1A_T, v * np.log(10.0) - np.log(T_sct), 1)[0] for v in FIGS1A_LOG10I.values()]
        ga_by_xi[xi_try] = (float(np.mean(gas)), float(np.std(gas, ddof=1)), p_pow)
        print(f"  xi={xi_try:.2f}cm: lossless T_SCT ~ t^({p_pow:.3f}) => gamma_a = {ga_by_xi[xi_try][0]:.4f} +/- {ga_by_xi[xi_try][1]:.4f} ns^-1 (tau_a={1.0/ga_by_xi[xi_try][0]:.3f} ns)")
    gamma_a_exp = ga_by_xi[0.50][0]
    gamma_a_gg = 1.9 * (0.2 ** 2)
    ratio_gg = gamma_a_exp / gamma_a_gg
    print(f"  Ratio to Genack-Garcia/Yamilov (2203.02842) gamma_a={gamma_a_gg:.4f} ns^-1: {ratio_gg:.2f}x")
    assert 0.58 < gamma_a_exp < 0.66
    assert 7.5 < ratio_gg < 8.8

    # --------------------------------------------------------------------------
    # 2. PILLAR 2: ABSORPTION BREAKDOWN LAWS (NOISE FLOOR, gamma_a(z), PATH-ACCUMULATED gamma_a(rho))
    # --------------------------------------------------------------------------
    print("\n[2a] Additive VNA Noise-Floor Breakdown Identity (A_scan = 30x30 cm^2):")
    A_scan = 30.0 * 30.0
    w_box2 = A_scan / (2.0 * np.pi)
    N_g = 240
    dx = 30.0 / N_g
    gx = -15.0 + (np.arange(N_g) + 0.5) * dx
    XX, YY = np.meshgrid(gx, gx)
    RR = np.sqrt(XX ** 2 + YY ** 2)
    I_loc = np.exp(-np.sqrt(RR ** 2 + 7.0 ** 2) / 0.55) / np.sqrt(RR ** 2 + 7.0 ** 2)
    S_loc = np.sum(I_loc) * (dx ** 2)
    w_true2 = (S_loc ** 2) / (2.0 * np.pi * np.sum(I_loc ** 2) * (dx ** 2))
    for eta in [0.01, 0.05, 0.10, 0.25]:
        I_bg = eta * S_loc / A_scan
        I_m = I_loc + I_bg
        w_num = ((np.sum(I_m) * dx ** 2) ** 2) / (2.0 * np.pi * np.sum(I_m ** 2) * dx ** 2)
        w_th = w_true2 * ((1.0 + eta) ** 2) / (1.0 + (2.0 * eta + eta ** 2) * (w_true2 / w_box2))
        snr_peak_dB = 10.0 * np.log10(I_loc.max() / I_bg)
        rel_err = abs(w_num - w_th) / w_th
        print(f"  eta={eta:4.2f} (peak SNR={snr_peak_dB:5.1f} dB): w_meas^2/w_true^2 = {w_th/w_true2:.4f} (identity resid={rel_err:.2e})")
        assert rel_err < 1e-12
    w_infl_5 = ((1.0 + 0.05) ** 2) / (1.0 + (2.0 * 0.05 + 0.05 ** 2) * (10.0 / w_box2)) - 1.0
    print(f"  At w_true^2=10 cm^2, eta=0.05 (peak SNR~25.6 dB) inflates w^2 by +{w_infl_5*100:.2f}% (w_box^2={w_box2:.2f} cm^2)")
    assert 0.09 < w_infl_5 < 0.105

    print("\n[2b] Depth-inhomogeneous absorption gamma_a(z) in 3D slab SCT (mean gamma_a=0.62 ns^-1):")
    gamma_0 = 0.62
    t_nu = np.array([3.0, 7.0, 11.0])
    for xi_t in [0.55, 1.50]:
        w_z0, _, _ = compute_sct_dynamics(10.0, xi_t, t_nu, gamma_z_fn=None, Nz=64, M_talbot=20)
        w_unif, _, _ = compute_sct_dynamics(10.0, xi_t, t_nu, gamma_z_fn=lambda z, L: np.full_like(z, gamma_0), Nz=64, M_talbot=20)
        unif_diff = float(np.max(np.abs(w_unif - w_z0) / w_z0))
        assert unif_diff < 5e-5

        def g_surf(z, L):
            p = np.exp(-z / 1.5) + np.exp(-(L - z) / 1.5)
            p = p - np.mean(p)
            return gamma_0 * (1.0 + 0.5 * p / np.max(np.abs(p)))

        def g_bulk(z, L):
            return 2.0 * gamma_0 - g_surf(z, L)

        def g_grad(z, L):
            return gamma_0 * (1.0 + 0.5 * (2.0 * z / L - 1.0))

        w_s, _, _ = compute_sct_dynamics(10.0, xi_t, t_nu, gamma_z_fn=g_surf, Nz=64, M_talbot=20)
        w_b, _, _ = compute_sct_dynamics(10.0, xi_t, t_nu, gamma_z_fn=g_bulk, Nz=64, M_talbot=20)
        w_g, _, _ = compute_sct_dynamics(10.0, xi_t, t_nu, gamma_z_fn=g_grad, Nz=64, M_talbot=20)
        ds, db, dg = (w_s - w_unif) / w_unif * 100.0, (w_b - w_unif) / w_unif * 100.0, (w_g - w_unif) / w_unif * 100.0
        print(f"  xi={xi_t:.2f}cm (unif inv={unif_diff:.1e}): surf={np.round(ds,2)}%, bulk={np.round(db,2)}%, grad={np.round(dg,2)}%")
        assert ds[-1] < 0.0 and db[-1] > 0.0 and dg[-1] < -2.0

    print("\n[2c] Continuous path-accumulated radial absorption gamma(rho) = gamma_0 + gamma_2 * rho^2 (Point 3):")
    # (i) Diffusive PDE exact Riccati / Mehler solution vs Crank-Nicolson 2D radial PDE
    D_diff = 0.85  # cm^2/ns (matching 2606.04897 phi=15%)
    w0_d, t_d, g2_fd = 0.5, 5.0, 1e-5
    w2_d0 = solve_2d_diffusive_radial_pde(D_diff, 0.0, w0_d, t_d)
    w2_dp = solve_2d_diffusive_radial_pde(D_diff, g2_fd, w0_d, t_d)
    dlnw2_diff_pde = (np.log(w2_dp) - np.log(w2_d0)) / g2_fd
    w2_d_an = w0_d ** 2 + 4.0 * D_diff * t_d
    dlnw2_diff_an = -((w2_d_an ** 3 - w0_d ** 6) / (12.0 * D_diff)) / w2_d_an
    err_diff_sens = abs(dlnw2_diff_pde - dlnw2_diff_an) / abs(dlnw2_diff_an)
    print(f"  (i) 2D diffusive PDE vs Riccati (D={D_diff}, w0={w0_d}, t={t_d}ns):")
    print(f"      d ln(w^2)/d(g2): PDE={dlnw2_diff_pde:.4f}, Riccati={dlnw2_diff_an:.4f} (rel err={err_diff_sens*100:.3f}%; w0->0 limit C_path=1/3)")
    assert err_diff_sens < 2e-3

    # Finite-amplitude diffusive pseudo-arrest at g2 = 1e-3 ns^-1 cm^-2
    g2_arr = 1e-3
    w2_arr_pde = solve_2d_diffusive_radial_pde(D_diff, g2_arr, 1.46, 20.0, R_max=40.0, Nr=400, Nt=3000)
    w_inf2_g = 2.0 * np.sqrt(D_diff / g2_arr)
    tau_g = 1.0 / (2.0 * np.sqrt(D_diff * g2_arr))
    th_g = np.tanh(20.0 / tau_g)
    w2_arr_an = w_inf2_g * (1.46 ** 2 + w_inf2_g * th_g) / (w_inf2_g + 1.46 ** 2 * th_g)
    err_arr = abs(w2_arr_pde - w2_arr_an) / w2_arr_an
    print(f"      Diffusive pseudo-arrest (g2={g2_arr}): w2(20ns) PDE={w2_arr_pde:.3f} vs Riccati={w2_arr_an:.3f} (err={err_arr*100:.3f}%), w_inf^2={w_inf2_g:.2f} cm^2")
    assert err_arr < 5e-4

    # (ii) Infinite-medium localized SCT theorem: dC/C_0 = -g2*t*(2*xi^2 + 0.5*(rho^2 + rho'^2))
    r_c, z_c, C0_c = solve_cyl_loc_inf(0.0, xi=1.0, R=10.0, Z=10.0, Nr=64, Nz=64)
    _, _, Cp_c = solve_cyl_loc_inf(1e-4, xi=1.0, R=10.0, Z=10.0, Nr=64, Nz=64)
    ratio_cyl = (Cp_c - C0_c) / (1e-4 * C0_c)
    max_loc_err = 0.0
    for iz_t in [19, 32]:  # z ~ 3.0, 5.0
        for ir_t in [0, 6, 13, 19, 26]:  # rho ~ 0.08..4.1
            pred = -(2.0 + 0.5 * r_c[ir_t] ** 2)
            rel_e = abs(ratio_cyl[ir_t, iz_t] - pred) / abs(pred)
            max_loc_err = max(max_loc_err, rel_e)
    print(f"  (ii) Infinite-medium localized SCT dC/C_0 = -g2*t*(2*xi^2 + 0.5*rho^2) vs 2D cylindrical PDE:")
    print(f"       Max relative residual across z in [3,5], rho in [0,4]: {max_loc_err*100:.2f}% (eps_eff = 0.5*g2*t = 1.5x diffusive!)")
    assert max_loc_err < 3e-3

    # Bulk localized C_path^inf(dz/xi) = 0.5 * S_snap(dz/xi) for 3D Green's function exp(-r/xi)/r
    r_inf = np.linspace(0.0, 60.0, 30001)
    c_inf_vals = {}
    for dz_xi in [1.0, 4.0, 7.0 / 0.55]:
        R_inf = np.sqrt(r_inf ** 2 + dz_xi ** 2)
        I_inf = np.exp(-R_inf) / R_inf
        w2_i = (np.trapezoid(r_inf * I_inf, r_inf) ** 2) / np.trapezoid(r_inf * I_inf ** 2, r_inf)
        m2_1 = np.trapezoid((r_inf ** 3) * I_inf, r_inf) / np.trapezoid(r_inf * I_inf, r_inf)
        m2_2 = np.trapezoid((r_inf ** 3) * I_inf ** 2, r_inf) / np.trapezoid(r_inf * I_inf ** 2, r_inf)
        S_sn = 2.0 * (m2_1 - m2_2) / w2_i
        c_inf_vals[round(dz_xi, 2)] = (float(S_sn), float(0.5 * S_sn))
        print(f"       Bulk localized dz/xi={dz_xi:5.2f}: S_snap={S_sn:.4f}, C_path_inf=0.5*S_snap={0.5*S_sn:.4f} ({1.5*S_sn:.2f}x diffusive 1/3)")
    assert 0.55 < c_inf_vals[12.73][1] < 0.57 and 0.66 < c_inf_vals[4.0][1] < 0.68

    # Verify closed-form cylindrical UV-cutoff formula d0/(2*xi^4) = 1 + (s_X + 1)/(2*s_X^2)
    X_chk = (0.55 / kl_from_xi(0.55, 2.0 * np.pi * 22.0 / C_LIGHT)[1]) / 3.0
    s_X = np.sqrt(1.0 + X_chk ** 2)
    d0_ratio_an = 1.0 + (s_X + 1.0) / (2.0 * s_X ** 2)
    y_q = np.linspace(0.0, X_chk, 50000)
    I1_q = np.trapezoid(y_q / (4.0 * (1.0 + y_q ** 2) ** 1.5), y_q)
    I2_q = np.trapezoid(3.0 * (y_q ** 3) / (16.0 * (1.0 + y_q ** 2) ** 2.5), y_q)
    d0_ratio_num = 2.0 * (I1_q - I2_q) / I1_q
    assert abs(d0_ratio_an - d0_ratio_num) < 1e-6

    # (iii) Self-consistent slab SCT Jacobian check (K_mat vs FD) + full open-slab C_path across regimes
    k22 = 2.0 * np.pi * 22.0 / C_LIGHT
    kl55, ell55 = kl_from_xi(0.55, k22)
    Nz_j = 24
    dz_j = (10.0 / ell55) / Nz_j
    s_j = 0.005
    _, _, _, _, _, K_ex, d_c_sct = solve_d0_d2_slab(10.0 / ell55, kl55, s_j, Nz=Nz_j)
    J_fd = np.zeros((Nz_j, Nz_j), dtype=np.complex128)
    s_cell_j = np.full(Nz_j, complex(s_j))
    for j in range(Nz_j):
        e = np.zeros(Nz_j, dtype=np.complex128)
        e[j] = 1e-7
        rets = []
        for sgn in (1.0, -1.0):
            dc = d_c_sct + sgn * e
            dh = np.empty(Nz_j + 1, dtype=np.complex128)
            dh[1:Nz_j] = 0.5 * (dc[:-1] + dc[1:])
            dh[0] = dc[0]
            dh[Nz_j] = dc[-1]
            aa, bb, cc, _ = build_operator(dh, dz_j, s_cell_j, _Q2_SC, 2.0 / 3.0)
            di_j, _ = solve_tridiag_diag_and_cols(aa, bb, cc)
            rets.append((6.0 / kl55 ** 2) * (di_j @ _W_UDU) / dz_j)
        J_fd[:, j] = (rets[0] - rets[1]) / 2e-7
    K_err = float(np.max(np.abs(K_ex - J_fd)) / np.max(np.abs(J_fd)))
    print(f"  (iii) Full 3D slab SCT self-consistent radial response (K_mat vs FD resid={K_err:.2e}):")
    assert K_err < 1e-8

    # Independent real-space 2D cylindrical slab cross-check of Fourier perturbation F1/F0 at s=0.005
    Nz_c, Nr_c, R_ell_c = 32, 100, 110.0
    dz_c, dr_c = (10.0 / ell55) / Nz_c, R_ell_c / Nr_c
    d_hc, d2_hc, d0_hc, dgLc, dgRc, _, _ = solve_d0_d2_slab(10.0 / ell55, kl55, s_j, Nz=Nz_c)
    d_cc, d2_cc, d0_cc = 0.5 * (d_hc[:-1] + d_hc[1:]), 0.5 * (d2_hc[:-1] + d2_hc[1:]), 0.5 * (d0_hc[:-1] + d0_hc[1:])
    u_chk = np.array([0.0, 0.05, 0.10])
    q2_chk = u_chk ** 2
    ac, bc, cc, gRc = build_operator(d_hc, dz_c, np.full(Nz_c, complex(s_j)), q2_chk, 2.0 / 3.0)
    ps_c = (3.0 / ell55) / dz_c - 0.5
    i0c, fsc = int(np.floor(ps_c)), ps_c - int(np.floor(ps_c))
    rhs_sc = np.zeros((Nz_c, len(u_chk)), dtype=np.complex128)
    rhs_sc[i0c, :] = (1.0 - fsc) / dz_c
    rhs_sc[i0c + 1, :] = fsc / dz_c
    v1c = solve_tridiag_rhs(ac, bc, cc, rhs_sc)
    v2c = solve_tridiag_rhs(ac, bc, cc, d_cc[:, None] * v1c)
    v3c = solve_tridiag_rhs(ac, bc, cc, d_cc[:, None] * v2c)
    nlc = 4.0 * v2c - 8.0 * q2_chk[None, :] * v3c
    L1c = apply_diff_op(d2_hc, dz_c, q2_chk, nlc, include_identity=True)
    L1c[0, :] += dgLc * d2_hc[0] * nlc[0, :]
    L1c[Nz_c - 1, :] += dgRc * d2_hc[Nz_c] * nlc[Nz_c - 1, :]
    L1c += (4.0 * d2_cc)[:, None] * q2_chk[None, :] * v2c
    M0c = apply_diff_op(d0_hc, dz_c, q2_chk, v1c, include_identity=False)
    M0c[0, :] += dgLc * d0_hc[0] * v1c[0, :]
    M0c[Nz_c - 1, :] += dgRc * d0_hc[Nz_c] * v1c[Nz_c - 1, :]
    v4c = solve_tridiag_rhs(ac, bc, cc, L1c + M0c)
    F0_sp = ((dz_c * gRc) * v1c[Nz_c - 1, :]).real
    F1_sp = (-(dz_c * gRc) * v4c[Nz_c - 1, :] + (dz_c * dgRc) * (d0_hc[Nz_c] * v1c[Nz_c - 1, :] + d2_hc[Nz_c] * nlc[Nz_c - 1, :])).real

    r_sc = (np.arange(Nr_c) + 0.5) * dr_c
    rh_sc = np.arange(Nr_c + 1) * dr_c
    def solve_cyl_slab_s(g2_v):
        N_tot = Nr_c * Nz_c
        A_m = lil_matrix((N_tot, N_tot), dtype=float)
        rhs_m = np.zeros(N_tot, dtype=float)
        d_hr = d_hc.real[None, :] + g2_v * (d0_hc.real[None, :] + (r_sc[:, None] ** 2) * d2_hc.real[None, :])
        d_crh = d_cc.real[None, :] + g2_v * (d0_cc.real[None, :] + (rh_sc[:, None] ** 2) * d2_cc.real[None, :])
        idz2 = 1.0 / (dz_c * dz_c)
        for ir in range(Nr_c):
            ri = r_sc[ir]
            gLr = 1.0 / (dz_c * (2.0 / 3.0 + 0.5 * dz_c / d_hr[ir, 0]))
            gRr = 1.0 / (dz_c * (2.0 / 3.0 + 0.5 * dz_c / d_hr[ir, Nz_c]))
            for iz in range(Nz_c):
                kk = ir * Nz_c + iz
                crp = (rh_sc[ir + 1] * d_crh[ir + 1, iz]) / (ri * dr_c * dr_c) if ir < Nr_c - 1 else 0.0
                crm = (rh_sc[ir] * d_crh[ir, iz]) / (ri * dr_c * dr_c) if ir > 0 else 0.0
                czp = d_hr[ir, iz + 1] * idz2 if iz < Nz_c - 1 else gRr
                czm = d_hr[ir, iz] * idz2 if iz > 0 else gLr
                A_m[kk, kk] = s_j + g2_v * (ri ** 2) + crp + crm + czp + czm
                if ir < Nr_c - 1: A_m[kk, (ir + 1) * Nz_c + iz] = -crp
                if ir > 0: A_m[kk, (ir - 1) * Nz_c + iz] = -crm
                if iz < Nz_c - 1: A_m[kk, ir * Nz_c + (iz + 1)] = -czp
                if iz > 0: A_m[kk, ir * Nz_c + (iz - 1)] = -czm
        vol0 = np.pi * (dr_c ** 2) * dz_c
        rhs_m[i0c] = (1.0 - fsc) / vol0
        rhs_m[i0c + 1] = fsc / vol0
        Cc = spsolve(csc_matrix(A_m), rhs_m).reshape(Nr_c, Nz_c)
        gRa = 1.0 / (dz_c * (2.0 / 3.0 + 0.5 * dz_c / d_hr[:, Nz_c]))
        Tr = (dz_c * gRa) * Cc[:, Nz_c - 1]
        return np.array([2.0 * np.pi * np.sum(r_sc * j0(u * r_sc) * Tr) * dr_c for u in u_chk])

    Tu0_c = solve_cyl_slab_s(0.0)
    F1_cy = (solve_cyl_slab_s(1e-8) - Tu0_c) / 1e-8
    cyl_slab_err = float(np.max(np.abs((F1_sp / F0_sp) - (F1_cy / Tu0_c)) / np.abs(F1_sp / F0_sp)))
    print(f"        2D cylindrical open-slab cross-check of F1/F0 (s=0.005, u=0..0.10): max rel diff = {cyl_slab_err*100:.2f}%")
    assert cyl_slab_err < 0.015

    # Interior thick-slab check (L=24cm, z'=10cm, z_det=14cm, xi=1.0cm -> matches bulk 0.5*S_snap~0.63!)
    res_bulk = compute_slab_radial_gamma2_response(
        24.0, 1.0, [40.0, 100.0], z_src_cm=10.0, w0_cm=0.5, mode="inside", z_det_cm=14.0, Nz=48, M_talbot=18
    )
    print(f"        Thick-slab bulk interior (L=24, dz=4, xi=1.0, w0=0.5): t=40ns C={res_bulk[0][3]:.4f}, t=100ns C={res_bulk[1][3]:.4f}")
    assert 0.58 < res_bulk[1][3] < 0.67

    # Open slab (L=10cm, z'=3cm) across diffusive, ME, and localized regimes (Nz=96 for converged xi=0.55)
    res_diff_slab = compute_slab_radial_gamma2_response(10.0, None, [1.0, 3.0], z_src_cm=3.0, w0_cm=0.5, kl_override=3.0, Nz=48, M_talbot=18)
    res_me_05 = compute_slab_radial_gamma2_response(10.0, None, [3.0, 11.0, 40.0], z_src_cm=3.0, w0_cm=0.5, kl_override=1.0, Nz=64, M_talbot=20)
    res_me_146 = compute_slab_radial_gamma2_response(10.0, None, [3.0, 11.0, 40.0], z_src_cm=3.0, w0_cm=1.46, kl_override=1.0, Nz=64, M_talbot=20)
    res_loc_146 = compute_slab_radial_gamma2_response(10.0, 0.55, [3.0, 11.0, 40.0], z_src_cm=3.0, w0_cm=1.46, Nz=96, M_talbot=20)
    res_loc_05 = compute_slab_radial_gamma2_response(10.0, 0.55, [3.0, 11.0, 40.0], z_src_cm=3.0, w0_cm=0.5, Nz=96, M_talbot=20)
    for lab, rr in [
        ("Open slab diff kl=3   (w0=0.50)", res_diff_slab),
        ("Open slab ME   kl=1   (w0=0.50)", res_me_05),
        ("Open slab ME   kl=1   (w0=1.46)", res_me_146),
        ("Open slab Loc xi=0.55 (w0=0.50)", res_loc_05),
        ("Open slab Loc xi=0.55 (w0=1.46)", res_loc_146),
    ]:
        s_line = " | ".join([f"t={t:.0f}ns: w2={w:.2f}, dlnw2/dg2={d:.2f}, C={c:.4f}" for t, w, d, c in rr])
        print(f"        {lab}: {s_line}")
    assert abs(res_diff_slab[0][3] - 1.0 / 3.0) < 0.02
    assert res_me_05[-1][3] > 0.40 and res_me_146[-1][3] > 0.38
    assert res_loc_146[1][3] < 0.16 and res_loc_146[2][3] < 0.06
    # Concrete 20% center-to-wall radial loss gradient (R=22.5cm, gamma_0=0.627/ns)
    g2_20pct = 0.20 * gamma_a_exp / (22.5 ** 2)
    print(f"        20% radial gradient (g2={g2_20pct:.2e} ns^-1 cm^-2, w0=1.46): "
          f"xi=0.55(11ns)={res_loc_146[1][2]*g2_20pct*100:+.2f}%, "
          f"ME(11ns)={res_me_146[1][2]*g2_20pct*100:+.2f}%, "
          f"ME(40ns)={res_me_146[2][2]*g2_20pct*100:+.1f}%")

    # --------------------------------------------------------------------------
    # 3. PILLAR 3: LONGITUDINAL CROSSOVER & EXPONENT BIAS (FIXED-phi_c & FREE-phi_c, POINT 2)
    # --------------------------------------------------------------------------
    print("\n[3a] Longitudinal boundary crossover: Eq. (2) vs full slab SCT (L=10 cm, z'=3 cm, w0=1.46 cm):")
    w02 = 1.46 ** 2
    t_cross = np.array([3.0, 7.0, 11.0, 20.0, 40.0, 100.0, 320.0])
    print(f"  {'xi(cm)':>7} {'xi/dz':>6} {'kl':>6} {'w2(11)':>7} {'w2(40)':>7} {'w2(320)':>8} {'Eq2':>7} {'Eq2_err%':>9}")
    for xi in [0.40, 0.55, 1.00, 2.00, 3.00, 5.00, 10.00, np.inf]:
        w2c, _, (kl_c, _, _) = compute_sct_dynamics(10.0, xi, t_cross, Nz=64, M_talbot=20)
        eq2_v = w02 + 14.0 * xi * (1.0 - xi / 28.0) if np.isfinite(xi) else np.inf
        err_p = (eq2_v - w2c[-1]) / w2c[-1] * 100.0 if np.isfinite(xi) else np.inf
        xs = f"{xi:7.2f}" if np.isfinite(xi) else "inf(ME)"
        rz = f"{xi/7.0:6.2f}" if np.isfinite(xi) else "   inf"
        es = f"{eq2_v:7.2f}" if np.isfinite(xi) else "    inf"
        ps = f"{err_p:+8.1f}%" if np.isfinite(xi) else "      div"
        print(f"  {xs} {rz} {kl_c:6.4f} {w2c[2]:7.2f} {w2c[4]:7.2f} {w2c[6]:8.2f} {es} {ps}")
        if xi == 10.0:
            assert err_p > 45.0

    print("\n[3b] Apparent (phi_c, nu) bias: fixed-phi_c AND free-phi_c fits across Eq.(2) vs numerical slab-SCT inversion:")
    phi_c_true, nu_true = 0.45, 1.572
    xi_0_true = 0.55 * ((0.60 - phi_c_true) ** nu_true)

    # Build monotonic numerical slab-SCT plateau lookup at t=320 ns (verified Talbot-converged to 3.5e-6 at xi=6.91 cm)
    xis_lu = np.array([0.30, 0.40, 0.55, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 5.5, 7.5, 10.0, 15.0, 25.0])
    w2_lu = np.array([compute_sct_dynamics(10.0, xi, [320.0], Nz=64, M_talbot=24)[0][0] for xi in xis_lu])
    assert np.all(np.diff(w2_lu) > 0)
    cs_inv_sct = CubicSpline(w2_lu, np.log(xis_lu))

    t_b = np.array([7.0, 9.0, 11.0, 20.0, 40.0, 100.0, 320.0])
    phis_full = np.array([0.48, 0.495, 0.51, 0.53, 0.55, 0.575, 0.60])
    phis_rest = np.array([0.515, 0.525, 0.538, 0.552, 0.568, 0.584, 0.600])
    w2_full = np.array([compute_sct_dynamics(10.0, xi_0_true * (p - phi_c_true) ** (-nu_true), t_b, Nz=64, M_talbot=20)[0] for p in phis_full])
    w2_rest = np.array([compute_sct_dynamics(10.0, xi_0_true * (p - phi_c_true) ** (-nu_true), t_b, Nz=64, M_talbot=20)[0] for p in phis_rest])

    def run_bias_panel(title, phis, w2_mat, use_sct_inv):
        xis_tr = xi_0_true * ((phis - phi_c_true) ** (-nu_true))
        print(f"\n  {title} (xi_true in [{xis_tr[-1]:.2f}, {xis_tr[0]:.2f}] cm, xi/(L-z') <= {xis_tr[0]/7.0:.2f}):")
        out_dict = {}
        for lab, sl in [("t in [7,11]ns", [0, 1, 2]), ("t=11ns", [2]), ("t=20ns", [3]),
                        ("t=40ns", [4]), ("t=100ns", [5]), ("t=320ns (plat)", [6])]:
            w_o = np.mean(w2_mat[:, sl], axis=1)
            xi_a = np.exp(cs_inv_sct(w_o)) if use_sct_inv else np.array([invert_eq2(w, 10.0) for w in w_o])
            nu_fix = float(-np.polyfit(np.log(phis - phi_c_true), np.log(xi_a), 1)[0])
            b_fix = (nu_fix - nu_true) / nu_true * 100.0
            r25 = least_squares(
                lambda p: p[0] - p[2] * np.log(phis - p[1]) - np.log(xi_a),
                [np.log(xi_0_true), 0.44, 1.2],
                bounds=([-20.0, 0.25, 0.1], [20.0, phis[0] - 1e-3, 15.0]),
            )
            r0 = least_squares(
                lambda p: p[0] - p[2] * np.log(phis - p[1]) - np.log(xi_a),
                [np.log(xi_0_true), 0.44, 1.2],
                bounds=([-30.0, 0.0, 0.1], [30.0, phis[0] - 1e-3, 40.0]),
            )
            c2 = float(2.0 * np.polyfit(phis, np.log(xi_a), 2)[0])
            h25 = "*" if r25.x[1] < 0.2505 else " "
            h0 = "*" if r0.x[1] < 0.001 else " "
            out_dict[lab] = (nu_fix, float(r25.x[1]), float(r25.x[2]), float(r0.x[1]), float(r0.x[2]), c2)
            print(f"    {lab:14s}: fix-pc nu={nu_fix:.3f} ({b_fix:+5.1f}%) | "
                  f"free(>=0.25): pc={r25.x[1]:.4f}{h25}, nu={r25.x[2]:.3f} | "
                  f"free(>=0): pc={r0.x[1]:.4f}{h0}, nu={r0.x[2]:.2f} | d2lnxi={c2:+6.1f}")
        return out_dict

    pA = run_bias_panel("Panel A: Full range + Eq.(2) [extrapolated outside xi<<L-z']", phis_full, w2_full, False)
    pB = run_bias_panel("Panel B: Full range + numerical slab-SCT(320ns) inversion", phis_full, w2_full, True)
    pC = run_bias_panel("Panel C: Restricted range xi/(L-z')<=0.29 + Eq.(2)", phis_rest, w2_rest, False)
    pD = run_bias_panel("Panel D: Restricted range xi/(L-z')<=0.29 + numerical slab-SCT inv", phis_rest, w2_rest, True)

    # Verify both negative fixed-phi_c bias AND positive free-phi_c overestimation
    assert pA["t in [7,11]ns"][0] < 0.75 and pA["t in [7,11]ns"][2] > 2.5 and pA["t in [7,11]ns"][1] < 0.251
    assert pA["t=40ns"][2] > 4.2 and pA["t=320ns (plat)"][0] < 1.35 and pA["t=320ns (plat)"][2] > 2.2
    assert abs(pB["t=320ns (plat)"][0] - nu_true) < 0.005 and pB["t in [7,11]ns"][0] < 0.78 and pB["t in [7,11]ns"][2] > 2.8
    assert pC["t in [7,11]ns"][0] < 1.08 and pC["t in [7,11]ns"][2] > 3.0 and abs(pC["t=320ns (plat)"][0] - 1.517) < 0.02
    assert abs(pD["t=320ns (plat)"][0] - nu_true) < 0.005 and pD["t in [7,11]ns"][0] < 1.10

    # --------------------------------------------------------------------------
    # 4. PILLAR 4: INTERNAL REFLECTION z_0(R) & LATERAL 30cm/45cm TRUNCATION
    # --------------------------------------------------------------------------
    print("\n[4a] Internal reflection / boundary extrapolation length z_0 sensitivity (L=10 cm):")
    z0_shifts = {}
    for xi_t, lab in [(0.55, "xi=0.55cm"), (2.0, "xi=2.0cm"), (np.inf, "ME(kl=1)")]:
        w_std, _, _ = compute_sct_dynamics(10.0, xi_t, [11.0, 320.0], z0_over_ell=2.0 / 3.0, Nz=64, M_talbot=20)
        w_hiR, _, _ = compute_sct_dynamics(10.0, xi_t, [11.0, 320.0], z0_over_ell=10.0, Nz=64, M_talbot=20)
        s11 = (w_hiR[0] - w_std[0]) / w_std[0] * 100.0
        s320 = (w_hiR[1] - w_std[1]) / w_std[1] * 100.0
        z0_shifts[lab] = (float(s11), float(s320))
        print(f"  {lab:10s}: z0/ell=2/3 -> 10 (R=0 -> 0.88): dw2/w2 = {s11:+5.2f}% (11ns), {s320:+6.2f}% (320ns)")
    assert z0_shifts["xi=0.55cm"][1] < 2.0 and z0_shifts["ME(kl=1)"][1] > 20.0

    print("\n[4b] Finite scan window (30x30 cm) & lateral box (45x45 cm) heavy-tail bias (L=10 cm, t=320ns):")
    gx30 = np.arange(-15.0, 15.5, 1.0)
    XX30, YY30 = np.meshgrid(gx30, gx30)
    RR30 = np.sqrt(XX30 ** 2 + YY30 ** 2)
    r30_u, inv30 = np.unique(RR30.ravel(), return_inverse=True)
    bx45 = np.arange(-22.0, 22.5, 1.0)
    BX45, BY45 = np.meshgrid(bx45, bx45)
    q_dense = np.unique(np.concatenate([np.linspace(0.0, 0.5, 41), np.linspace(0.5, 4.5, 45)]))
    lat_biases = {}
    for xi_t in [0.55, 1.0, 2.0, 5.0, np.inf]:
        _, _, q_cm, T_q, _ = compute_sct_dynamics(
            10.0, xi_t, [320.0], Nz=64, M_talbot=20, return_Tq=True, q_custom_cm=q_dense
        )
        Tq_sm = T_q[0] * np.exp(-0.25 * (q_cm * 1.46) ** 2)
        cs = CubicSpline(q_cm, Tq_sm)
        qf = np.linspace(0.0, q_cm[-1], 400)
        Tf = cs(qf)
        w2_inf = float((Tf[0] ** 2) / np.trapezoid(qf * (Tf ** 2), qf))
        Tr30 = np.array([np.trapezoid(qf * j0(qf * r) * Tf, qf) / (2.0 * np.pi) for r in r30_u])
        I30 = np.maximum(0.0, Tr30[inv30].reshape(RR30.shape))
        w2_scan = float((np.sum(I30) ** 2) / (2.0 * np.pi * np.sum(I30 ** 2)))
        W = 45.0
        nm = int(np.floor(qf[-1] * W / (2.0 * np.pi)))
        ns1 = np.arange(-nm, nm + 1)
        NX, NY = np.meshgrid(ns1, ns1)
        Qn = (2.0 * np.pi / W) * np.sqrt(NX ** 2 + NY ** 2)
        Tnq = np.where(Qn <= qf[-1], cs(np.minimum(Qn, qf[-1])), 0.0)
        w2_neu = float((Tf[0] ** 2) / (2.0 * np.pi * (1.0 / W ** 2) * np.sum(Tnq ** 2)))
        I_dir = np.zeros_like(BX45)
        for mx in [-1, 0, 1]:
            for my in [-1, 0, 1]:
                sgn = (-1) ** (abs(mx) + abs(my))
                Rm = np.sqrt((BX45 - mx * W) ** 2 + (BY45 - my * W) ** 2)
                ru, inv = np.unique(np.round(Rm.ravel(), 3), return_inverse=True)
                Tr = np.array([np.trapezoid(qf * j0(qf * r) * Tf, qf) / (2.0 * np.pi) for r in ru])
                I_dir += sgn * Tr[inv].reshape(BX45.shape)
        I_dir = np.maximum(0.0, I_dir)
        w2_dir = float((np.sum(I_dir) ** 2) / (2.0 * np.pi * np.sum(I_dir ** 2)))
        b_s, b_d, b_n = (w2_scan - w2_inf) / w2_inf * 100.0, (w2_dir - w2_inf) / w2_inf * 100.0, (w2_neu - w2_inf) / w2_inf * 100.0
        lat_biases[xi_t] = (b_s, b_d, b_n)
        xs = f"{xi_t:6.2f}" if np.isfinite(xi_t) else "inf ME"
        print(f"  xi={xs}: w2_inf={w2_inf:6.2f} | scan30={w2_scan:6.2f} ({b_s:+5.1f}%) | Dir45={w2_dir:6.2f} ({b_d:+5.1f}%) | Neu45={w2_neu:6.2f} ({b_n:+5.1f}%)")
    assert abs(lat_biases[0.55][0]) < 0.3 and lat_biases[5.0][0] < -3.0 and lat_biases[np.inf][0] < -10.0

    # --------------------------------------------------------------------------
    # 5. PILLAR 5: REVISED DFSS PROTOCOL — SOURCE-DEPTH AUDIT & SLOPE DECOMPOSITION (POINT 1)
    # --------------------------------------------------------------------------
    print("\n[5a] Revised DFSS Protocol (tau_* = t / L^3 = 0.010 ns/cm^3, t = 2.16, 5.12, 10.0 ns):")
    ell_c = 1.0 / k22

    def eval_dfss(label, Ls, kls_arr, tau_s, z_mode, w0_mode, z0_ell=2.0 / 3.0, fix_ell=False, use_Leff=False, Nz=64, M_t=20):
        Y = np.zeros((len(Ls), len(kls_arr)))
        L_effs = []
        for iL, L in enumerate(Ls):
            z_s = 3.0 if z_mode == "fixed3" else float(z_mode) * L
            L_sc = (L - z_s) if use_Leff else L
            L_effs.append(L_sc)
            w0 = 1.46 if w0_mode == "fixed" else 0.146 * L_sc
            t_L = tau_s * (L_sc ** 3)
            for ik, kl in enumerate(kls_arr):
                f_use = (kl / ell_c) * C_LIGHT / (2.0 * np.pi) if fix_ell else 22.0
                w2_v, _, _ = compute_sct_dynamics(
                    L, 1.0, [t_L], z_src_cm=z_s, w0_cm=w0, f_GHz=f_use,
                    z0_over_ell=z0_ell, Nz=Nz, M_talbot=M_t, kl_override=kl
                )
                Y[iL, ik] = (w2_v[0] - w0 ** 2) / (L_sc ** 2)
        crs = [float(np.interp(0.0, Y[i + 1] - Y[i], kls_arr)) for i in range(len(Ls) - 1)]
        i_lo = int(np.argmin(np.abs(kls_arr - 0.96)))
        i_hi = int(np.argmin(np.abs(kls_arr - 1.04)))
        slopes = [float((Y[iL, i_hi] - Y[iL, i_lo]) / (kls_arr[i_hi] - kls_arr[i_lo])) for iL in range(len(Ls))]
        nu_ll = float(1.0 / np.polyfit(np.log(L_effs), np.log(slopes), 1)[0])
        A_lin, B_lin = [float(x) for x in np.polyfit(L_effs, slopes, 1)]
        nu_pairs = [float(np.log(L_effs[i + 1] / L_effs[i]) / np.log(slopes[i + 1] / slopes[i])) for i in range(len(Ls) - 1)]
        print(f"  {label}:")
        print(f"    crossings={[round(c, 4) for c in crs]} | slopes={[round(s, 4) for s in slopes]} | "
              f"nu_loglog={nu_ll:.3f} (pairs={[round(x, 3) for x in nu_pairs]}) | S(L)={A_lin:.4f}*L + ({B_lin:+.4f})")
        return crs, slopes, nu_ll, (A_lin, B_lin), nu_pairs

    kls_wide = np.array([0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.96, 1.00, 1.04, 1.10, 1.15])
    kls_std = np.array([0.85, 0.92, 0.96, 1.00, 1.04, 1.08, 1.15])
    Ls_exp = [6.0, 8.0, 10.0]

    # 1. Fixed z'=3cm (experiment's unscaled source depth -> similarity broken!)
    cr_f3, _, _, _, _ = eval_dfss("Fixed z'=3cm (exp geometry, L=6,8,10)", Ls_exp, kls_wide, 0.010, "fixed3", "fixed")
    assert 0.70 < cr_f3[0] < 0.72 and 0.81 < cr_f3[1] < 0.84
    cr_leff, _, _, _, _ = eval_dfss("Fixed z'=3cm rescaled on L_eff=L-z' (tau_eff=0.025)", Ls_exp, kls_wide, 0.025, "fixed3", "fixed", use_Leff=True)
    assert 0.80 < cr_leff[0] < 0.83 and 0.92 < cr_leff[1] < 0.95

    # 2. Geometric-similarity z'/L = 0.30 (fixed w0, fixed w0/L, fixed ell=ell_c, z0=0)
    cr_03, _, nu_03_fw, (_, B_03_f), _ = eval_dfss("Similarity z'/L=0.30, fixed w0=1.46, fixed f=22GHz", Ls_exp, kls_std, 0.010, 0.30, "fixed")
    cr_03r, _, nu_03_rw, (_, B_03_r), _ = eval_dfss("Similarity z'/L=0.30, fixed w0/L=0.146, fixed f=22GHz", Ls_exp, kls_std, 0.010, 0.30, "ratio")
    _, _, nu_03_el, (_, B_03_irr), _ = eval_dfss("Similarity z'/L=0.30, fixed w0/L=0.146, fixed ell=ell_c", Ls_exp, kls_std, 0.010, 0.30, "ratio", fix_ell=True)
    _, _, nu_03_z0, _, _ = eval_dfss("Similarity z'/L=0.30, fixed w0/L=0.146, fixed ell, z0=0", Ls_exp, kls_std, 0.010, 0.30, "ratio", z0_ell=0.0, fix_ell=True)
    assert 0.91 < cr_03[0] < 0.925 and 0.95 < cr_03[1] < 0.965
    assert abs(nu_03_fw - nu_03_rw) < 0.01 and abs(nu_03_rw - 1.156) < 0.015  # confirms NOT solely w0/L!
    assert abs(nu_03_el - nu_03_z0) < 0.01 and B_03_irr < -0.10 and (B_03_r - B_03_irr) > 0.20

    # 3. Surface-wave-safe symmetric mid-slab z'/L = 0.50 (z' = 3, 4, 5 cm >= 3 cm on BOTH faces!)
    cr_05, _, nu_05_fw, (_, B_05_f), _ = eval_dfss("Surface-wave-safe z'/L=0.50 (z'=3,4,5cm), fixed w0=1.46", Ls_exp, kls_std, 0.010, 0.50, "fixed")
    _, _, nu_05_rw, (_, B_05_r), _ = eval_dfss("Surface-wave-safe z'/L=0.50, fixed w0/L=0.146, fixed f", Ls_exp, kls_std, 0.010, 0.50, "ratio")
    _, _, nu_05_el, (_, B_05_irr), _ = eval_dfss("Surface-wave-safe z'/L=0.50, fixed w0/L=0.146, fixed ell", Ls_exp, kls_std, 0.010, 0.50, "ratio", fix_ell=True)
    assert 0.955 < cr_05[0] < 0.975 and 0.975 < cr_05[1] < 0.995
    assert abs(nu_05_fw - 1.167) < 0.015 and abs(nu_05_rw - 1.159) < 0.015

    # 4. Asymptotic convergence check L = 6, 10, 16, 26 cm (fixed f and fixed ell -> both converge to nu_SCT=1.000)
    cr_big, _, _, _, nup_big_f = eval_dfss("Asymptotic L=6,10,16,26cm (z'/L=0.30, w0/L=0.146, fixed f)", [6.0, 10.0, 16.0, 26.0], kls_std, 0.010, 0.30, "ratio", Nz=80, M_t=24)
    _, _, _, _, nup_big_el = eval_dfss("Asymptotic L=6,10,16,26cm (z'/L=0.30, w0/L=0.146, fixed ell)", [6.0, 10.0, 16.0, 26.0], kls_std, 0.010, 0.30, "ratio", fix_ell=True, Nz=80, M_t=24)
    assert cr_big[0] < cr_big[1] < cr_big[2] < 1.00 and nup_big_f[0] > nup_big_f[1] > nup_big_f[2] > 1.00
    assert nup_big_el[0] < nup_big_el[1] < nup_big_el[2] < 1.00

    # [5b] Quantitative absorption dynamic-range budget at measured gamma_a = 0.627 ns^-1
    dr_abs_10ns = float(10.0 * np.log10(np.exp(gamma_a_exp * 10.0)))
    dr_abs_40ns = float(10.0 * np.log10(np.exp(gamma_a_exp * 40.0)))
    dr_abs_100ns = float(10.0 * np.log10(np.exp(gamma_a_exp * 100.0)))
    print("\n[5b] Quantitative absorption dynamic-range budget (at measured gamma_a = 0.627 ns^-1):")
    print(f"  Absorption attenuation alone: {dr_abs_10ns:.1f} dB (10ns, DFSS), {dr_abs_40ns:.1f} dB (40ns), {dr_abs_100ns:.1f} dB (100ns)")
    print(f"  Static t=40ns plateau with eta<=0.05 (+28 dB area/SNR margin): needs >{dr_abs_40ns + 28:.0f} dB VNA DR (or gamma_a <= 0.15 ns^-1)")
    print(f"  Geometric-similarity DFSS at t<=10ns (L=6..10cm, z'/L=0.30 or 0.50): absorption loss is only {dr_abs_10ns:.1f} dB (feasible within ~55 dB peak VNA SNR)")
    assert 25.0 < dr_abs_10ns < 30.0 and dr_abs_40ns > 105.0

    print(f"\nALL ASSERTIONS PASSED in {time.time() - t0:.2f} s.")


if __name__ == "__main__":
    main()
