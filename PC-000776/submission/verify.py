#!/usr/bin/env python3
"""
Verification script for PC-000776 (Issue #11599 Revision Round 2):
Three-Dimensional Storage, Helicity-Constrained Release Bounds,
Multi-Height Magnetometry Error Bounds, and Macroscopic Flare/CME
Energy Partitioning Diagnostics in the Solar Corona.

Requirements: Python 3 + standard library + numpy + scipy only.
Zero network calls, zero external files, deterministic, runtime < 90 s.
"""

import time
import numpy as np
from scipy.fft import dctn, idctn, dct, idct, dst, idst, fft2, ifft2
from scipy.integrate import solve_ivp, quad
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize_scalar
from scipy.sparse.linalg import LinearOperator, eigsh, cg
from scipy.special import spherical_jn, spherical_yn
from scipy.stats import spearmanr

T0_GLOBAL = time.time()


# =============================================================================
# Core 3D Mimetic Staggered Yee-Grid Box Operator (Machine-Precision Symmetric)
# =============================================================================
class BoxYeeSolver:
    """
    Mimetic staggered Yee-grid solver on [0, Lx] x [0, Ly] x [0, Lz].
    Face fields u in H_sigma satisfy div(u)=0 and u.n=0 on all 6 faces.
    The discrete inverse-curl K = P_sigma I_{e->f} (-Delta_edge)^{-1} C^T P_sigma
    is self-adjoint to machine precision (~1e-15) and O(h^2)-accurate.
    """

    def __init__(self, Nx, Ny, Nz, Lx=2.0, Ly=2.0, Lz=2.0):
        self.Nx, self.Ny, self.Nz = Nx, Ny, Nz
        self.Lx, self.Ly, self.Lz = Lx, Ly, Lz
        self.hx, self.hy, self.hz = Lx / Nx, Ly / Ny, Lz / Nz
        self.dV = self.hx * self.hy * self.hz

        self.lam_c_x = (4.0 / self.hx**2) * np.sin(0.5 * np.pi * np.arange(Nx) / Nx)**2
        self.lam_c_y = (4.0 / self.hy**2) * np.sin(0.5 * np.pi * np.arange(Ny) / Ny)**2
        self.lam_c_z = (4.0 / self.hz**2) * np.sin(0.5 * np.pi * np.arange(Nz) / Nz)**2

        self.lam_s_x = (4.0 / self.hx**2) * np.sin(0.5 * np.pi * np.arange(1, Nx) / Nx)**2
        self.lam_s_y = (4.0 / self.hy**2) * np.sin(0.5 * np.pi * np.arange(1, Ny) / Ny)**2
        self.lam_s_z = (4.0 / self.hz**2) * np.sin(0.5 * np.pi * np.arange(1, Nz) / Nz)**2

        eig_cell = (self.lam_c_x[:, None, None]
                    + self.lam_c_y[None, :, None]
                    + self.lam_c_z[None, None, :])
        self.inv_eig_cell = np.zeros_like(eig_cell)
        self.inv_eig_cell[eig_cell > 0] = 1.0 / eig_cell[eig_cell > 0]

        self.inv_eig_ex = 1.0 / (self.lam_c_x[:, None, None]
                                 + self.lam_s_y[None, :, None]
                                 + self.lam_s_z[None, None, :])
        self.inv_eig_ey = 1.0 / (self.lam_s_x[:, None, None]
                                 + self.lam_c_y[None, :, None]
                                 + self.lam_s_z[None, None, :])
        self.inv_eig_ez = 1.0 / (self.lam_s_x[:, None, None]
                                 + self.lam_s_y[None, :, None]
                                 + self.lam_c_z[None, None, :])

        self.n_fx = (Nx - 1) * Ny * Nz
        self.n_fy = Nx * (Ny - 1) * Nz
        self.n_fz = Nx * Ny * (Nz - 1)
        self.n_tot = self.n_fx + self.n_fy + self.n_fz

    def unpack(self, v):
        i1 = self.n_fx
        i2 = i1 + self.n_fy
        return (v[:i1].reshape(self.Nx - 1, self.Ny, self.Nz),
                v[i1:i2].reshape(self.Nx, self.Ny - 1, self.Nz),
                v[i2:].reshape(self.Nx, self.Ny, self.Nz - 1))

    def pack(self, ux, uy, uz):
        return np.concatenate([ux.ravel(), uy.ravel(), uz.ravel()])

    def div_int(self, ux, uy, uz):
        d = np.zeros((self.Nx, self.Ny, self.Nz))
        d[:-1, :, :] += ux / self.hx
        d[1:, :, :] -= ux / self.hx
        d[:, :-1, :] += uy / self.hy
        d[:, 1:, :] -= uy / self.hy
        d[:, :, :-1] += uz / self.hz
        d[:, :, 1:] -= uz / self.hz
        return d

    def grad_cells(self, phi):
        return ((phi[1:, :, :] - phi[:-1, :, :]) / self.hx,
                (phi[:, 1:, :] - phi[:, :-1, :]) / self.hy,
                (phi[:, :, 1:] - phi[:, :, :-1]) / self.hz)

    def solve_neumann(self, rhs):
        hat = dctn(rhs, type=2, norm='ortho')
        hat *= self.inv_eig_cell
        return idctn(hat, type=2, norm='ortho')

    def project_sigma(self, ux, uy, uz):
        phi = self.solve_neumann(-self.div_int(ux, uy, uz))
        gx, gy, gz = self.grad_cells(phi)
        return ux - gx, uy - gy, uz - gz

    def potential_field_from_boundary(self, bx_lo, bx_hi, by_lo, by_hi, bz_lo, bz_hi):
        rhs = np.zeros((self.Nx, self.Ny, self.Nz))
        rhs[0, :, :] -= bx_lo / self.hx
        rhs[-1, :, :] += bx_hi / self.hx
        rhs[:, 0, :] -= by_lo / self.hy
        rhs[:, -1, :] += by_hi / self.hy
        rhs[:, :, 0] -= bz_lo / self.hz
        rhs[:, :, -1] += bz_hi / self.hz
        phi = self.solve_neumann(rhs - np.mean(rhs))
        gx, gy, gz = self.grad_cells(phi)
        Bpx = np.zeros((self.Nx + 1, self.Ny, self.Nz))
        Bpy = np.zeros((self.Nx, self.Ny + 1, self.Nz))
        Bpz = np.zeros((self.Nx, self.Ny, self.Nz + 1))
        Bpx[0] = bx_lo; Bpx[-1] = bx_hi; Bpx[1:-1] = gx
        Bpy[:, 0] = by_lo; Bpy[:, -1] = by_hi; Bpy[:, 1:-1] = gy
        Bpz[:, :, 0] = bz_lo; Bpz[:, :, -1] = bz_hi; Bpz[:, :, 1:-1] = gz
        return Bpx, Bpy, Bpz, phi

    def energy_full(self, Bx, By, Bz):
        ex = np.sum(Bx[1:-1]**2) + 0.5 * (np.sum(Bx[0]**2) + np.sum(Bx[-1]**2))
        ey = np.sum(By[:, 1:-1]**2) + 0.5 * (np.sum(By[:, 0]**2) + np.sum(By[:, -1]**2))
        ez = np.sum(Bz[:, :, 1:-1]**2) + 0.5 * (np.sum(Bz[:, :, 0]**2) + np.sum(Bz[:, :, -1]**2))
        return (ex + ey + ez) * self.dV

    def energy_int(self, ux, uy, uz):
        return (np.sum(ux**2) + np.sum(uy**2) + np.sum(uz**2)) * self.dV

    def inner_int(self, u, v):
        return (np.sum(u[0] * v[0]) + np.sum(u[1] * v[1]) + np.sum(u[2] * v[2])) * self.dV

    def curl_faces_to_edges(self, ux, uy, uz):
        cx = ((uz[:, 1:, :] - uz[:, :-1, :]) / self.hy
              - (uy[:, :, 1:] - uy[:, :, :-1]) / self.hz)
        cy = ((ux[:, :, 1:] - ux[:, :, :-1]) / self.hz
              - (uz[1:, :, :] - uz[:-1, :, :]) / self.hx)
        cz = ((uy[1:, :, :] - uy[:-1, :, :]) / self.hx
              - (ux[:, 1:, :] - ux[:, :-1, :]) / self.hy)
        return cx, cy, cz

    def curl_edges_to_faces(self, Ax, Ay, Az):
        Nx, Ny, Nz = self.Nx, self.Ny, self.Nz
        fx = np.zeros((Nx - 1, Ny, Nz))
        fx[:, :-1, :] += Az / self.hy; fx[:, 1:, :] -= Az / self.hy
        fx[:, :, :-1] -= Ay / self.hz; fx[:, :, 1:] += Ay / self.hz
        fy = np.zeros((Nx, Ny - 1, Nz))
        fy[:, :, :-1] += Ax / self.hz; fy[:, :, 1:] -= Ax / self.hz
        fy[:-1, :, :] -= Az / self.hx; fy[1:, :, :] += Az / self.hx
        fz = np.zeros((Nx, Ny, Nz - 1))
        fz[:-1, :, :] += Ay / self.hx; fz[1:, :, :] -= Ay / self.hx
        fz[:, :-1, :] -= Ax / self.hy; fz[:, 1:, :] += Ax / self.hy
        return fx, fy, fz

    def solve_edge_laplacian(self, rx, ry, rz):
        hx = dst(dst(dct(rx, type=2, axis=0, norm='ortho'), type=1, axis=1, norm='ortho'), type=1, axis=2, norm='ortho')
        Ax = idct(idst(idst(hx * self.inv_eig_ex, type=1, axis=2, norm='ortho'), type=1, axis=1, norm='ortho'), type=2, axis=0, norm='ortho')

        hy = dst(dct(dst(ry, type=1, axis=0, norm='ortho'), type=2, axis=1, norm='ortho'), type=1, axis=2, norm='ortho')
        Ay = idst(idct(idst(hy * self.inv_eig_ey, type=1, axis=2, norm='ortho'), type=2, axis=1, norm='ortho'), type=1, axis=0, norm='ortho')

        hz = dct(dst(dst(rz, type=1, axis=0, norm='ortho'), type=1, axis=1, norm='ortho'), type=2, axis=2, norm='ortho')
        Az = idst(idst(idct(hz * self.inv_eig_ez, type=2, axis=2, norm='ortho'), type=1, axis=1, norm='ortho'), type=1, axis=0, norm='ortho')
        return Ax, Ay, Az

    def edges_to_faces(self, Ax, Ay, Az):
        ax_x = 0.5 * (Ax[:-1] + Ax[1:])
        tmp = np.zeros((self.Nx - 1, self.Ny, self.Nz - 1))
        tmp[:, :-1, :] += 0.5 * ax_x; tmp[:, 1:, :] += 0.5 * ax_x
        ux = np.zeros((self.Nx - 1, self.Ny, self.Nz))
        ux[:, :, :-1] += 0.5 * tmp; ux[:, :, 1:] += 0.5 * tmp

        ay_y = 0.5 * (Ay[:, :-1] + Ay[:, 1:])
        tmp = np.zeros((self.Nx, self.Ny - 1, self.Nz - 1))
        tmp[:-1, :, :] += 0.5 * ay_y; tmp[1:, :, :] += 0.5 * ay_y
        uy = np.zeros((self.Nx, self.Ny - 1, self.Nz))
        uy[:, :, :-1] += 0.5 * tmp; uy[:, :, 1:] += 0.5 * tmp

        az_z = 0.5 * (Az[:, :, :-1] + Az[:, :, 1:])
        tmp = np.zeros((self.Nx, self.Ny - 1, self.Nz - 1))
        tmp[:-1, :, :] += 0.5 * az_z; tmp[1:, :, :] += 0.5 * az_z
        uz = np.zeros((self.Nx, self.Ny, self.Nz - 1))
        uz[:, :-1, :] += 0.5 * tmp; uz[:, 1:, :] += 0.5 * tmp
        return ux, uy, uz

    def faces_to_edges(self, ux, uy, uz):
        tx = 0.25 * (ux[:, :-1, :-1] + ux[:, 1:, :-1] + ux[:, :-1, 1:] + ux[:, 1:, 1:])
        Ax = np.zeros((self.Nx, self.Ny - 1, self.Nz - 1))
        Ax[:-1, :, :] += 0.5 * tx; Ax[1:, :, :] += 0.5 * tx
        ty = 0.25 * (uy[:-1, :, :-1] + uy[1:, :, :-1] + uy[:-1, :, 1:] + uy[1:, :, 1:])
        Ay = np.zeros((self.Nx - 1, self.Ny, self.Nz - 1))
        Ay[:, :-1, :] += 0.5 * ty; Ay[:, 1:, :] += 0.5 * ty
        tz = 0.25 * (uz[:-1, :-1, :] + uz[1:, :-1, :] + uz[:-1, 1:, :] + uz[1:, 1:, :])
        Az = np.zeros((self.Nx - 1, self.Ny - 1, self.Nz))
        Az[:, :, :-1] += 0.5 * tz; Az[:, :, 1:] += 0.5 * tz
        return Ax, Ay, Az

    def apply_K(self, ux, uy, uz):
        px, py, pz = self.project_sigma(ux, uy, uz)
        rx, ry, rz = self.curl_faces_to_edges(px, py, pz)
        Ax, Ay, Az = self.solve_edge_laplacian(rx, ry, rz)
        fx, fy, fz = self.edges_to_faces(Ax, Ay, Az)
        return self.project_sigma(fx, fy, fz)

    def apply_KT(self, ux, uy, uz):
        px, py, pz = self.project_sigma(ux, uy, uz)
        rx, ry, rz = self.faces_to_edges(px, py, pz)
        Ax, Ay, Az = self.solve_edge_laplacian(rx, ry, rz)
        return self.curl_edges_to_faces(Ax, Ay, Az)

    def compute_ap_devore(self, Bpx, Bpy, Bpz, from_top=False):
        """
        Construct discrete DeVore edge vector potential A_p (A_z = 0)
        satisfying C A_p = B_p on all 3D faces, then project onto H_sigma to obtain
        the unique gauge-invariant Coulomb-tangential potential a_p = P_sigma(A_p)
        (MacTaggart 2025, Eq. 17).
        """
        Nx, Ny, Nz = self.Nx, self.Ny, self.Nz
        hx, hy, hz = self.hx, self.hy, self.hz
        Ax = np.zeros((Nx, Ny + 1, Nz + 1))
        Ay = np.zeros((Nx + 1, Ny, Nz + 1))
        eig2d = self.lam_c_x[:, None] + self.lam_c_y[None, :]
        inv2d = np.zeros_like(eig2d)
        inv2d[eig2d > 0] = 1.0 / eig2d[eig2d > 0]
        yj = np.arange(Ny + 1) * hy
        xi = np.arange(Nx + 1) * hx

        if not from_top:
            bz_ref = Bpz[:, :, 0]
            mean_bz = np.mean(bz_ref)
            chi = idctn(dctn(bz_ref - mean_bz, type=2, norm='ortho') * inv2d, type=2, norm='ortho')
            Ax[:, 1:-1, 0] = (chi[:, 1:] - chi[:, :-1]) / hy
            Ax[:, :, 0] -= 0.5 * mean_bz * yj[None, :]
            Ay[1:-1, :, 0] = -(chi[1:, :] - chi[:-1, :]) / hx
            Ay[:, :, 0] += 0.5 * mean_bz * xi[:, None]
            for k in range(Nz):
                Ax[:, :, k + 1] = Ax[:, :, k] + hz * Bpy[:, :, k]
                Ay[:, :, k + 1] = Ay[:, :, k] - hz * Bpx[:, :, k]
        else:
            bz_ref = Bpz[:, :, -1]
            mean_bz = np.mean(bz_ref)
            chi = idctn(dctn(bz_ref - mean_bz, type=2, norm='ortho') * inv2d, type=2, norm='ortho')
            Ax[:, 1:-1, -1] = (chi[:, 1:] - chi[:, :-1]) / hy
            Ax[:, :, -1] -= 0.5 * mean_bz * yj[None, :]
            Ay[1:-1, :, -1] = -(chi[1:, :] - chi[:-1, :]) / hx
            Ay[:, :, -1] += 0.5 * mean_bz * xi[:, None]
            for k in range(Nz - 1, -1, -1):
                Ax[:, :, k] = Ax[:, :, k + 1] - hz * Bpy[:, :, k]
                Ay[:, :, k] = Ay[:, :, k + 1] + hz * Bpx[:, :, k]

        curl_x = -(Ay[:, :, 1:] - Ay[:, :, :-1]) / hz
        curl_y = (Ax[:, :, 1:] - Ax[:, :, :-1]) / hz
        curl_z = (Ay[1:, :, :] - Ay[:-1, :, :]) / hx - (Ax[:, 1:, :] - Ax[:, :-1, :]) / hy
        bmax = max(np.max(np.abs(Bpx)), np.max(np.abs(Bpy)), np.max(np.abs(Bpz)))
        err_curl = max(
            np.max(np.abs(curl_x - Bpx)),
            np.max(np.abs(curl_y - Bpy)),
            np.max(np.abs(curl_z - Bpz)),
        ) / bmax

        ax_x = 0.5 * (Ax[:-1] + Ax[1:])
        ax_xy = 0.5 * (ax_x[:, :-1] + ax_x[:, 1:])
        fx = 0.5 * (ax_xy[:, :, :-1] + ax_xy[:, :, 1:])

        ay_y = 0.5 * (Ay[:, :-1] + Ay[:, 1:])
        ay_xy = 0.5 * (ay_y[:-1] + ay_y[1:])
        fy = 0.5 * (ay_xy[:, :, :-1] + ay_xy[:, :, 1:])

        fz = np.zeros((Nx, Ny, Nz - 1))
        return self.project_sigma(fx, fy, fz), err_curl


# =============================================================================
# Independent Continuous Fourier-Sine/Cosine Spectral Galerkin Solver on Boxes
# =============================================================================
def spectral_box_curl_eigs(M, parity_A, Lx=1.0, Ly=1.0, Lz=1.0, k_eigs=3):
    """
    Completely independent continuous Rayleigh-Ritz Galerkin solver for the
    inverse-curl operator K on V = [0, Lx] x [0, Ly] x [0, Lz].

    Basis functions u^{(l,m,n)} = (Ux s_l c_m c_n, Uy c_l s_m c_n, Uz c_l c_m s_n)
    with k . U = 0 satisfy div(u)=0 and u.n=0 identically on dV, and their exact
    continuous vector potentials A_u = (U x k)/k^2 (with A_u x n = 0, div A_u = 0)
    give exact matrix elements <K u_I, u_J> = <A_{u_I}, u_J> in closed form.
    By Courant-Fischer, 1/sigma_max(B_ab) is a mathematically guaranteed
    variational UPPER bound on lambda_1(V) converging monotonically as O(M^-3).
    """
    J = np.zeros((M + 1, M + 1))
    for a in range(M + 1):
        for b in range(1, M + 1):
            if (a + b) % 2 == 1:
                norm = np.sqrt(2.0) if a == 0 else 2.0
                J[a, b] = norm * (2.0 * b) / (np.pi * (b * b - a * a))

    px, py, pz = parity_A
    la = np.arange(px, M + 1, 2); ma = np.arange(py, M + 1, 2); na = np.arange(pz, M + 1, 2)
    lb = np.arange(1 - px, M + 1, 2); mb = np.arange(1 - py, M + 1, 2); nb = np.arange(1 - pz, M + 1, 2)
    J_cs_x = J[np.ix_(la, lb)]; J_sc_x = J[np.ix_(lb, la)].T
    J_cs_y = J[np.ix_(ma, mb)]; J_sc_y = J[np.ix_(mb, ma)].T
    J_cs_z = J[np.ix_(na, nb)]; J_sc_z = J[np.ix_(nb, na)].T

    def build_basis(ll, mm, nn):
        shp = (len(ll), len(mm), len(nn))
        L3, M3, N3 = np.meshgrid(ll, mm, nn, indexing='ij')
        kx = L3 * (np.pi / Lx); ky = M3 * (np.pi / Ly); kz = N3 * (np.pi / Lz)
        k2 = kx**2 + ky**2 + kz**2
        n_zero = (L3 == 0).astype(int) + (M3 == 0).astype(int) + (N3 == 0).astype(int)
        idx1 = np.argwhere(n_zero <= 1)
        idx2 = np.argwhere(n_zero == 0)

        a = kx[idx1[:, 0], idx1[:, 1], idx1[:, 2]]
        b = ky[idx1[:, 0], idx1[:, 1], idx1[:, 2]]
        c = kz[idx1[:, 0], idx1[:, 1], idx1[:, 2]]
        kk = k2[idx1[:, 0], idx1[:, 1], idx1[:, 2]]
        U1 = np.zeros((len(idx1), 3))
        m_a0 = (a == 0)
        m_b0 = (~m_a0) & (b == 0)
        m_rest = (~m_a0) & (~m_b0)
        if np.any(m_a0):
            h = np.hypot(b[m_a0], c[m_a0])
            U1[m_a0, 1] = c[m_a0] / h; U1[m_a0, 2] = -b[m_a0] / h
        if np.any(m_b0):
            h = np.hypot(a[m_b0], c[m_b0])
            U1[m_b0, 0] = c[m_b0] / h; U1[m_b0, 2] = -a[m_b0] / h
        if np.any(m_rest):
            h = np.hypot(a[m_rest], b[m_rest])
            U1[m_rest, 0] = b[m_rest] / h; U1[m_rest, 1] = -a[m_rest] / h
        A1 = np.column_stack([-b * U1[:, 2] + c * U1[:, 1],
                              -c * U1[:, 0] + a * U1[:, 2],
                              -a * U1[:, 1] + b * U1[:, 0]]) / kk[:, None]

        a2 = kx[idx2[:, 0], idx2[:, 1], idx2[:, 2]]
        b2 = ky[idx2[:, 0], idx2[:, 1], idx2[:, 2]]
        c2 = kz[idx2[:, 0], idx2[:, 1], idx2[:, 2]]
        kk2 = k2[idx2[:, 0], idx2[:, 1], idx2[:, 2]]
        h2 = np.hypot(a2, b2)
        v1 = np.column_stack([b2 / h2, -a2 / h2, np.zeros_like(a2)])
        U2 = np.cross(np.column_stack([a2, b2, c2]), v1)
        U2 /= np.linalg.norm(U2, axis=1, keepdims=True)
        A2 = np.column_stack([-b2 * U2[:, 2] + c2 * U2[:, 1],
                              -c2 * U2[:, 0] + a2 * U2[:, 2],
                              -a2 * U2[:, 1] + b2 * U2[:, 0]]) / kk2[:, None]
        return shp, idx1, idx2, U1, A1, U2, A2

    shpA, i1A, i2A, U1A, A1A, U2A, A2A = build_basis(la, ma, na)
    shpB, i1B, i2B, U1B, A1B, U2B, A2B = build_basis(lb, mb, nb)
    nB = len(i1B) + len(i2B)

    def unpack_g(vec, shp, i1, i2, C1, C2):
        n1 = len(i1)
        G = np.zeros(shp + (3,))
        if n1 > 0:
            G[i1[:, 0], i1[:, 1], i1[:, 2]] += vec[:n1, None] * C1
        if len(i2) > 0:
            G[i2[:, 0], i2[:, 1], i2[:, 2]] += vec[n1:, None] * C2
        return G[..., 0], G[..., 1], G[..., 2]

    def pack_g(Gx, Gy, Gz, i1, i2, C1, C2):
        n1, n2 = len(i1), len(i2)
        out = np.empty(n1 + n2)
        if n1 > 0:
            out[:n1] = (Gx[i1[:, 0], i1[:, 1], i1[:, 2]] * C1[:, 0]
                        + Gy[i1[:, 0], i1[:, 1], i1[:, 2]] * C1[:, 1]
                        + Gz[i1[:, 0], i1[:, 1], i1[:, 2]] * C1[:, 2])
        if n2 > 0:
            out[n1:] = (Gx[i2[:, 0], i2[:, 1], i2[:, 2]] * C2[:, 0]
                        + Gy[i2[:, 0], i2[:, 1], i2[:, 2]] * C2[:, 1]
                        + Gz[i2[:, 0], i2[:, 1], i2[:, 2]] * C2[:, 2])
        return out

    def contract3(T, Mx, My, Mz):
        X = np.tensordot(Mx, T, axes=([1], [0]))
        Y = np.tensordot(My, X, axes=([1], [1])).transpose(1, 0, 2)
        return np.tensordot(Y, Mz, axes=([2], [1]))

    def mv_B(vB):
        ux, uy, uz = unpack_g(vB, shpB, i1B, i2B, U1B, U2B)
        rx = contract3(ux, J_cs_x, J_sc_y, J_sc_z)
        ry = contract3(uy, J_sc_x, J_cs_y, J_sc_z)
        rz = contract3(uz, J_sc_x, J_sc_y, J_cs_z)
        return pack_g(rx, ry, rz, i1A, i2A, A1A, A2A)

    def mv_BT(vA):
        ax, ay, az = unpack_g(vA, shpA, i1A, i2A, A1A, A2A)
        rx = contract3(ax, J_cs_x.T, J_sc_y.T, J_sc_z.T)
        ry = contract3(ay, J_sc_x.T, J_cs_y.T, J_sc_z.T)
        rz = contract3(az, J_sc_x.T, J_sc_y.T, J_cs_z.T)
        return pack_g(rx, ry, rz, i1B, i2B, U1B, U2B)

    op = LinearOperator((nB, nB), matvec=lambda v: mv_BT(mv_B(v)), dtype=float)
    evals, _ = eigsh(op, k=k_eigs, which='LA', tol=1e-11)
    return 1.0 / np.sqrt(np.maximum(evals, 0.0))[::-1]


# =============================================================================
# Low & Lou (1990) P_{1,1} Semi-Analytic 3D NLFFF Benchmark
# =============================================================================
def solve_lowlou_P11(Pprime1=-10.0, eps=1e-6):
    """Solve (1 - mu^2) P'' + 2 P + 2 a^2 P^3 = 0, P(+-1)=0, P(0)=0, P'(1)=Pprime1."""
    def shoot(a2_unit):
        x = eps
        P0 = x - 0.5 * x**2 - (a2_unit / 12.0) * x**4
        dP0 = -(1.0 - x - (a2_unit / 3.0) * x**3)
        sol = solve_ivp(
            lambda mu, y: [y[1], -(2.0 * y[0] + 2.0 * a2_unit * (y[0]**3)) / (1.0 - mu * mu)],
            [1.0 - eps, 0.0], [P0, dP0], method='DOP853', rtol=1e-12, atol=1e-13
        )
        return sol.y[0, -1]

    a2_unit = brentq(shoot, 20.0, 60.0, xtol=1e-13)
    mu_pos = np.linspace(0.0, 1.0 - eps, 2001)
    sol_dense = solve_ivp(
        lambda mu, y: [y[1], -(2.0 * y[0] + 2.0 * a2_unit * (y[0]**3)) / (1.0 - mu * mu)],
        [1.0 - eps, 0.0],
        [eps - 0.5 * eps**2 - (a2_unit / 12.0) * eps**4, -(1.0 - eps - (a2_unit / 3.0) * eps**3)],
        t_eval=mu_pos[::-1], method='DOP853', rtol=1e-12, atol=1e-13
    )
    P_pos = np.append(sol_dense.y[0][::-1], 0.0)
    dP_pos = np.append(sol_dense.y[1][::-1], -1.0)
    mu_pos = np.append(mu_pos, 1.0)
    scale = abs(Pprime1)
    a_val = np.sqrt(a2_unit) / scale
    P_pos *= scale; dP_pos *= scale
    mu_all = np.concatenate([-mu_pos[:0:-1], mu_pos])
    P_all = np.concatenate([-P_pos[:0:-1], P_pos])
    dP_all = np.concatenate([dP_pos[:0:-1], dP_pos])
    return a_val, a2_unit / scale**2, CubicSpline(mu_all, P_all), CubicSpline(mu_all, dP_all)


def eval_lowlou_B(x, y, z, a_val, sp_P, sp_dP, l=0.3, Phi=np.pi / 4):
    cP, sP = np.cos(Phi), np.sin(Phi)
    zp_raw = z + l
    xp = x * cP - zp_raw * sP
    yp = y
    zp = x * sP + zp_raw * cP
    r = np.sqrt(xp**2 + yp**2 + zp**2)
    rho = np.sqrt(xp**2 + yp**2)
    mu = zp / r
    sin_th = np.sqrt(np.maximum(1.0 - mu**2, 1e-30))
    P = sp_P(mu); dP = sp_dP(mu)
    inv_r3 = 1.0 / (r**3)
    Br = -dP * inv_r3
    P_over_sin = P / sin_th
    Bth = P_over_sin * inv_r3
    Bph = a_val * P * P_over_sin * inv_r3
    cos_ph = np.where(rho > 1e-14, xp / rho, 1.0)
    sin_ph = np.where(rho > 1e-14, yp / rho, 0.0)
    Bxp = (Br * sin_th + Bth * mu) * cos_ph - Bph * sin_ph
    Byp = (Br * sin_th + Bth * mu) * sin_ph + Bph * cos_ph
    Bzp = Br * mu - Bth * sin_th
    return Bxp * cP + Bzp * sP, Byp, -Bxp * sP + Bzp * cP


# =============================================================================
# MODULE 1: Spherical-Shell Bounds vs. MacTaggart (2025) & Yeates & Hornig (2026)
# =============================================================================
def run_module1_spherical_shell():
    print("=" * 78)
    print("MODULE 1: SPHERICAL-SHELL BOUNDS — YEATES & HORNIG (2026) vs. MACTAGGART (2025) vs. W_sym")
    print("=" * 78)

    def shell_lambda1(r0, r1=1.0):
        def det(k):
            return (spherical_jn(1, k * r0) * spherical_yn(1, k * r1)
                    - spherical_jn(1, k * r1) * spherical_yn(1, k * r0))
        k_lo = 0.8 * np.pi / (r1 - r0)
        k_grid = np.linspace(k_lo, k_lo + 4.0 * np.pi / (r1 - r0), 400)
        vals = [det(k) for k in k_grid]
        for i in range(len(k_grid) - 1):
            if vals[i] * vals[i + 1] < 0:
                return brentq(det, k_grid[i], k_grid[i + 1], xtol=1e-13)
        raise RuntimeError("Root not found")

    def yh26_dipole_lfff(r0, alpha, r1=1.0, nr=4000):
        r = np.linspace(r0, r1, nr)
        c = (r0**3) / (2.0 * (r0**3 + 2.0 * r1**3))
        fp = c * (r**2 + 2.0 * (r1**3) / r)
        fp_p = 2.0 * c * (r - (r1**3) / (r**2))
        u1 = r * spherical_jn(1, alpha * r)
        u2 = r * spherical_yn(1, alpha * r)
        A, B = np.linalg.solve(np.array([[u1[0], u2[0]], [u1[-1], u2[-1]]]), np.array([fp[0], fp[-1]]))
        f = A * u1 + B * u2
        df = f - fp
        df_p = np.gradient(df, r, edge_order=2)
        fac = 8.0 * np.pi / 3.0
        nap2 = fac * np.trapezoid(fp**2, r)
        E8p = fac * np.trapezoid(2.0 * (fp**2) / (r**2) + fp_p**2, r)
        E8f_direct = fac * np.trapezoid(2.0 * (df**2) / (r**2) + df_p**2 + (alpha * f)**2, r)
        HR = 2.0 * alpha * fac * np.trapezoid(f**2, r)
        HJ = 2.0 * alpha * fac * np.trapezoid(df * f, r)
        HPJ = 2.0 * alpha * fac * np.trapezoid(fp * f, r)
        E8f = alpha * (HJ + 0.5 * HPJ)
        assert abs(E8f_direct - E8f) / E8f < 1e-5, f"Direct energy mismatch: {E8f_direct} vs {E8f}"
        return E8p, E8f, HR, HJ, HPJ, nap2

    lam_04 = shell_lambda1(0.4)
    a_test = 0.5 * lam_04
    da = 1e-4 * lam_04
    _, E_m, H_m, _, _, _ = yh26_dipole_lfff(0.4, a_test - da)
    _, E_p, H_p, _, _, _ = yh26_dipole_lfff(0.4, a_test + da)
    dEdH = (E_p - E_m) / (H_p - H_m)
    assert abs(dEdH - a_test) / a_test < 1e-6
    print(f"Thermodynamic identity at r0/r1=0.4, a=0.5*lam1: d(8pi Ef)/dHR = {dEdH:.6f} vs alpha = {a_test:.6f} (err={abs(dEdH-a_test)/a_test:.2e})")
    print("Note: W_MT25 is MacTaggart (2025, doi:10.1007/s11038-025-09578-8, Eqs. 18-19) inverted for free energy.")
    print("      W_sym is our reflection-symmetric dual sharpening strictly beyond MacTaggart (2025).")

    print("\nr0/r1  lam1   L_AR/r1  a/lam1  W3/Ef   W_MT25/Ef  W_sym/Ef  MT25/W3  Wsym/MT25  GapClosed  (pi*r1/2L)^2  dlnE/dlnH")
    for r0 in [0.05, 0.10, 0.20, 0.40, 0.60, 0.80]:
        lam1 = shell_lambda1(r0)
        for frac in [0.20, 0.50, 0.80]:
            alpha = frac * lam1
            E8p, E8f, HR, HJ, HPJ, nap2 = yh26_dipole_lfff(r0, alpha)
            L_AR = np.sqrt(nap2 / E8p)
            W3 = E8p * (np.sqrt(1.0 + 2.0 * abs(HR) / (np.pi * E8p)) - 1.0)**2
            W_MT25 = (lam1**2) * nap2 * (np.sqrt(1.0 + abs(HR) / (lam1 * nap2)) - 1.0)**2
            res_sym = minimize_scalar(
                lambda a: -(a * abs(HR) - (a**2) * nap2 / (1.0 - (a / lam1)**2)),
                bounds=(0.0, 0.9999 * lam1), method='bounded'
            )
            W_sym = -res_sym.fun
            asymp = (np.pi / (2.0 * L_AR))**2
            dlnE_dlnH = alpha * HR / E8f
            # Reflection-symmetric dipole has even Phi_p (kappa_p = 0) => dlnE/dln|H| strictly in (1, 2)
            assert 1.0 < dlnE_dlnH < 2.0
            assert 0 < W3 < W_MT25 < W_sym <= E8f * (1.0 + 1e-8)
            gap_closed = (W_sym - W_MT25) / (E8f - W_MT25)
            print(f"{r0:5.2f}  {lam1:6.3f}  {L_AR:6.4f}   {frac:4.2f}  {100*W3/E8f:6.3f}%   {100*W_MT25/E8f:6.2f}%   {100*W_sym/E8f:6.2f}%  "
                  f"{W_MT25/W3:7.1f}x   {W_sym/W_MT25:6.3f}x    {100*gap_closed:5.1f}%     {asymp:8.1f}x     {dlnE_dlnH:.4f}")
    print("[PASS] Module 1: W3 (YH26) < W_MT25 (MacTaggart 2025) < W_sym (new) <= 8pi E_free verified across all 18 cases.")


# =============================================================================
# MODULE 2: 3D Cartesian-Box Curl Eigenvalue (Two Independent Solvers) & Arnol'd
# =============================================================================
def run_module2_cartesian_box():
    print("\n" + "=" * 78)
    print("MODULE 2: CARTESIAN-BOX INVERSE-CURL, TWO-SOLVER lambda_1 & ARNOL'D BOUND")
    print("=" * 78)

    # 2a. Discrete mimetic identities, Beltrami eigenmode check & O-symmetry multiplicities (N=16)
    rng = np.random.default_rng(2026)
    op16 = BoxYeeSolver(16, 16, 16, 1.0, 1.0, 1.0)
    u1 = op16.project_sigma(*op16.unpack(rng.standard_normal(op16.n_tot)))
    u2 = op16.project_sigma(*op16.unpack(rng.standard_normal(op16.n_tot)))
    max_div = np.max(np.abs(op16.div_int(*u1)))
    rx, ry, rz = op16.curl_faces_to_edges(*u1)
    Ax, Ay, Az = op16.solve_edge_laplacian(rx, ry, rz)
    cu1 = op16.curl_edges_to_faces(Ax, Ay, Az)
    p1 = op16.pack(*u1); p2 = op16.pack(*u2)
    err_curl = np.linalg.norm(op16.pack(*cu1) - p1) / np.linalg.norm(p1)
    k1 = op16.pack(*op16.apply_K(*u1))
    kt1 = op16.pack(*op16.apply_KT(*u1))
    k2 = op16.pack(*op16.apply_K(*u2))
    sym_op = np.linalg.norm(k1 - kt1) / np.linalg.norm(k1)
    sym_ip = abs(np.dot(k1, p2) - np.dot(p1, k2)) / abs(np.dot(k1, p2))
    ux_p, uy_p, uz_p = np.transpose(u1[2], (2, 0, 1)), np.transpose(u1[0], (2, 0, 1)), np.transpose(u1[1], (2, 0, 1))
    k_orig = op16.apply_K(*u1)
    k_perm = op16.apply_K(ux_p, uy_p, uz_p)
    cyc_err = max(np.max(np.abs(k_perm[0] - np.transpose(k_orig[2], (2, 0, 1)))),
                  np.max(np.abs(k_perm[1] - np.transpose(k_orig[0], (2, 0, 1)))),
                  np.max(np.abs(k_perm[2] - np.transpose(k_orig[1], (2, 0, 1))))) / np.max(np.abs(k1))
    lin16 = LinearOperator((op16.n_tot, op16.n_tot), matvec=lambda v: op16.pack(*op16.apply_K(*op16.unpack(v))), dtype=float)
    ev16, vec16 = eigsh(lin16, k=7, which='LA', tol=1e-10)
    ev16_s = np.sort(ev16)[::-1]
    lams16 = 1.0 / ev16_s
    assert abs(lams16[0] - lams16[2]) < 1e-8 and lams16[3] - lams16[2] > 1.0
    assert abs(lams16[3] - lams16[4]) < 1e-8 and lams16[5] - lams16[4] > 0.3
    e_h = op16.unpack(vec16[:, np.argmax(ev16)])
    ce_h = op16.curl_faces_to_edges(*e_h)
    fe_h = op16.faces_to_edges(*e_h)
    norm_ce = np.sqrt((np.sum(ce_h[0]**2) + np.sum(ce_h[1]**2) + np.sum(ce_h[2]**2)) * op16.dV)
    res_beltrami = np.sqrt((np.sum((ce_h[0] - lams16[0] * fe_h[0])**2)
                            + np.sum((ce_h[1] - lams16[0] * fe_h[1])**2)
                            + np.sum((ce_h[2] - lams16[0] * fe_h[2])**2)) * op16.dV) / norm_ce
    assert max_div < 1e-12 and err_curl < 1e-14 and sym_op < 1e-14 and sym_ip < 1e-14 and cyc_err < 1e-14 and res_beltrami < 1e-11
    print(f"[2a] Mimetic Yee-grid (N=16): max|div|={max_div:.2e}, ||C A-u||/||u||={err_curl:.2e}, "
          f"||(K-K^T)u||/||Ku||={sym_op:.2e}, ip_sym={sym_ip:.2e}, cyc_sym={cyc_err:.2e}")
    print(f"     Beltrami eigenmode residual ||curl_h e_h - lam1 I_(f->e) e_h||/||curl_h e_h|| = {res_beltrami:.2e}")
    print(f"     Yee N=16 positive curl spectrum: {np.round(lams16[:6], 6)} (T1 mult=3, E mult=2 confirmed)")

    # 2b. Solver 1: Staggered Yee-grid O(h^2) convergence on [0,1]^3 (N=12..40)
    print("\n[2b] Solver 1 — Staggered Yee-Grid O(h^2) Convergence of lambda_1([0,1]^3):")
    lams_yee = {}
    for N in [12, 16, 24, 32, 40]:
        if N == 16:
            lams_yee[16] = lams16[0]
        else:
            op = BoxYeeSolver(N, N, N, 1.0, 1.0, 1.0)
            lin = LinearOperator((op.n_tot, op.n_tot), matvec=lambda v, o=op: o.pack(*o.apply_K(*o.unpack(v))), dtype=float)
            ev, _ = eigsh(lin, k=1, which='LA', tol=1e-8)
            lams_yee[N] = 1.0 / ev[0]
        print(f"  N={N:2d}: lambda_1 = {lams_yee[N]:.6f}")
    lam_yee_24_32 = (32**2 * lams_yee[32] - 24**2 * lams_yee[24]) / (32**2 - 24**2)
    lam_yee_24_40 = (40**2 * lams_yee[40] - 24**2 * lams_yee[24]) / (40**2 - 24**2)
    lam_yee_32_40 = (40**2 * lams_yee[40] - 32**2 * lams_yee[32]) / (40**2 - 32**2)
    print(f"  O(h^2) Richardson extrapolations: (24,32)={lam_yee_24_32:.6f}, (24,40)={lam_yee_24_40:.6f}, (32,40)={lam_yee_32_40:.6f}")

    # 2c. Solver 2: Independent Continuous Fourier-Sine/Cosine Spectral Galerkin Rayleigh-Ritz Cross-Check
    print("\n[2c] Solver 2 — Independent Continuous Spectral Galerkin Upper Bounds on [0,1]^3:")
    lams_spec = {}
    prev_val = np.inf
    for M in [12, 16, 24, 32, 40, 50]:
        ev_t1 = spectral_box_curl_eigs(M, (0, 0, 1), 1.0, 1.0, 1.0, k_eigs=2)
        lams_spec[M] = ev_t1[0]
        assert ev_t1[0] < prev_val
        prev_val = ev_t1[0]
        print(f"  M={M:2d}: lambda_1(T1, mult=3) <= {ev_t1[0]:.7f} | lambda_3(T2, mult=3) <= {ev_t1[1]:.6f}")
    ev_e30 = spectral_box_curl_eigs(30, (0, 0, 0), 1.0, 1.0, 1.0, k_eigs=3)
    assert abs(ev_e30[0] - ev_e30[1]) < 1e-9
    lam_spec_32_40 = (40**3 * lams_spec[40] - 32**3 * lams_spec[32]) / (40**3 - 32**3)
    lam_spec_40_50 = (50**3 * lams_spec[50] - 40**3 * lams_spec[40]) / (50**3 - 40**3)
    diff_two_solvers = abs(lam_spec_40_50 - lam_yee_32_40)
    assert diff_two_solvers < 2e-4
    lam_poinc = np.sqrt(2.0) * np.pi
    lam_sphere_eq = 4.4934094579 / ((3.0 / (4.0 * np.pi))**(1.0 / 3.0))
    assert lam_poinc < lam_sphere_eq < lam_spec_40_50 <= lams_spec[50]
    C_box_anal = (1.0 + np.sqrt(5.0)) / (2.0 * lam_poinc)
    C_box_sharp = 0.5 / lam_spec_40_50 + np.sqrt(0.25 / lam_spec_40_50**2 + 1.0 / (lam_poinc**2))
    print(f"  Spectral O(M^-3) extrap: (32,40)={lam_spec_32_40:.7f}, (40,50)={lam_spec_40_50:.7f} (rigorous upper bound <= {lams_spec[50]:.6f})")
    print(f"  Second & third irreps (M=30): lambda_2(E, mult=2)={ev_e30[0]:.6f}, lambda_3(T2, mult=3)={ev_t1[1]:.6f}, lambda_4(A, mult=1)={ev_e30[2]:.6f}")
    print(f"  TWO-SOLVER CROSS-CHECK: Spectral {lam_spec_40_50:.6f} vs Yee {lam_yee_32_40:.6f} (diff={diff_two_solvers:.2e}, {100*diff_two_solvers/lam_spec_40_50:.4f}%)")
    print(f"  Analytical Poincare sqrt(2)*pi = {lam_poinc:.6f} | Equal-volume sphere = {lam_sphere_eq:.6f} (cube exceeds by +{100*(lam_spec_40_50/lam_sphere_eq-1):.2f}%)")
    print(f"  Cartesian Arnol'd constant C_box([0,1]^3): analytical = {C_box_anal:.5f}, sharpened = {C_box_sharp:.5f}")

    # 2d. General Aspect-Ratio Solar Active-Region Boxes [0,Lx]x[0,Ly]x[0,Lz]
    print("\n[2d] General Aspect-Ratio Solar Active-Region Boxes (Spectral Galerkin M=20,28 + O(M^-3)):")
    print("  (Lx,Ly,Lz)      sqrt(mu_box)  lam1(M=28)  lam1(extrap)  mult  C_anal   C_sharp")
    for Lx, Ly, Lz in [(1.0, 1.0, 1.0), (1.0, 1.0, 0.5), (1.0, 1.0, 0.25), (2.0, 1.0, 1.0), (2.0, 1.0, 0.5)]:
        Ls = sorted([Lx, Ly, Lz], reverse=True)
        mu_box = np.pi**2 * (Ls[0]**-2 + Ls[1]**-2)
        sq_mu = np.sqrt(mu_box)
        if Lx == Ly == Lz == 1.0:
            l28, l_ext, mult = lams_spec[32], lam_spec_40_50, 3
        else:
            pars = [(0, 0, 1), (0, 1, 0), (1, 0, 0), (0, 0, 0)]
            r20 = {p: spectral_box_curl_eigs(20, p, Lx, Ly, Lz, k_eigs=2)[0] for p in pars}
            bp = min(r20, key=r20.get)
            l20 = r20[bp]
            mult = sum(1 for v in r20.values() if abs(v - l20) < 1e-5)
            pair28 = spectral_box_curl_eigs(28, bp, Lx, Ly, Lz, k_eigs=2)
            l28 = pair28[0]
            if abs(pair28[1] - pair28[0]) < 1e-5:
                mult *= 2
            l_ext = (28**3 * l28 - 20**3 * l20) / (28**3 - 20**3)
        C_a = (1.0 + np.sqrt(5.0)) / (2.0 * sq_mu)
        C_s = 0.5 / l_ext + np.sqrt(0.25 / l_ext**2 + 1.0 / mu_box)
        assert l_ext > sq_mu and C_s < C_a
        print(f"  ({Lx:4.2f},{Ly:4.2f},{Lz:4.2f})   {sq_mu:8.5f}    {l28:9.5f}    {l_ext:9.5f}     {mult:2d}   {C_a:.5f}  {C_s:.5f}")
    op_flat = BoxYeeSolver(24, 24, 12, 1.0, 1.0, 0.5)
    lin_flat = LinearOperator((op_flat.n_tot, op_flat.n_tot), matvec=lambda v: op_flat.pack(*op_flat.apply_K(*op_flat.unpack(v))), dtype=float)
    lam_flat_yee = 1.0 / eigsh(lin_flat, k=1, which='LA', tol=1e-7)[0][0]
    assert 9.34 < lam_flat_yee < 9.60
    print(f"  Yee-grid cross-check on flattened AR box (1,1,0.5) at 24x24x12: lambda_1 = {lam_flat_yee:.5f} (converges to spectral 9.3499)")

    # 2e. Direct stress-test of |H_R| <= C_box ||B||^2 and ||a_p|| <= mu_box^{-1/2} ||B_p|| on 20 random fields (N=16)
    max_ap_ratio = 0.0
    max_arnold_ratio = 0.0
    for _ in range(20):
        bz_lo = rng.standard_normal((16, 16)); bz_lo -= np.mean(bz_lo)
        bz_hi = rng.standard_normal((16, 16)); bz_hi -= np.mean(bz_hi)
        zeros = np.zeros((16, 16))
        Bpx, Bpy, Bpz, _ = op16.potential_field_from_boundary(zeros, zeros, zeros, zeros, bz_lo, bz_hi)
        ap, _ = op16.compute_ap_devore(Bpx, Bpy, Bpz)
        norm_Bp = np.sqrt(op16.energy_full(Bpx, Bpy, Bpz))
        norm_ap = np.sqrt(op16.energy_int(*ap))
        max_ap_ratio = max(max_ap_ratio, norm_ap / norm_Bp)
        bj = op16.project_sigma(*op16.unpack(rng.standard_normal(op16.n_tot)))
        s_fac = 10.0**rng.uniform(-1.0, 1.0) * norm_Bp / np.sqrt(op16.energy_int(*bj))
        bj = tuple(c * s_fac for c in bj)
        HJ = op16.inner_int(op16.apply_K(*bj), bj)
        HPJ = 2.0 * op16.inner_int(ap, bj)
        HR = HJ + HPJ
        B2 = norm_Bp**2 + op16.energy_int(*bj)
        max_arnold_ratio = max(max_arnold_ratio, abs(HR) / B2)
    assert max_ap_ratio <= 1.0 / lam_poinc and max_arnold_ratio <= C_box_sharp
    print(f"\n[2e] 20 random 3D box fields: max ||a_p||/||B_p|| = {max_ap_ratio:.5f} <= {1/lam_poinc:.5f}; "
          f"max |H_R|/||B||^2 = {max_arnold_ratio:.5f} <= {C_box_sharp:.5f}")
    print("[PASS] Module 2: Mimetic symmetry, two-solver lambda_1([0,1]^3), aspect-ratio boxes & Arnol'd bound verified.")
    return lam_spec_40_50


# =============================================================================
# MODULE 3: Low & Lou 3D Benchmark, WT Floor, Flux-Rope Family, Gupta+21,
#           AND Theorem 1.4 Counterexample & Symmetry Condition Verification
# =============================================================================
def run_module3_lowlou_and_ars(lam1_cube):
    print("\n" + "=" * 78)
    print("MODULE 3: LOW & LOU 3D FLOOR, FLUX-ROPE FAMILY, GUPTA (2021) & THM 1.4 CHECK")
    print("=" * 78)

    a_val, a2_val, sp_P, sp_dP = solve_lowlou_P11(Pprime1=-10.0)
    assert abs(a2_val - 0.42740838) < 1e-6
    print(f"Low & Lou P_(1,1) (P'(1)=-10): a^2 = {a2_val:.8f}, a = {a_val:.8f}")

    # 3a. Grid convergence & gauge invariance of a_p (N=24, 32, 48, 64)
    print("\n[3a] Low & Lou Case I ([-1,1]^2 x [0,2]) Grid Convergence & Gauge Invariance of a_p:")
    saved_32 = None
    saved_48 = None
    saved_64 = None
    gamma_p_64 = None
    for N in [24, 32, 48, 64]:
        solver = BoxYeeSolver(N, N, N, 2.0, 2.0, 2.0)
        xf = np.linspace(-1.0, 1.0, N + 1); yf = np.linspace(-1.0, 1.0, N + 1); zf = np.linspace(0.0, 2.0, N + 1)
        xc = 0.5 * (xf[:-1] + xf[1:]); yc = 0.5 * (yf[:-1] + yf[1:]); zc = 0.5 * (zf[:-1] + zf[1:])
        X, Y, Z = np.meshgrid(xf, yc, zc, indexing='ij'); Bx, _, _ = eval_lowlou_B(X, Y, Z, a_val, sp_P, sp_dP)
        X, Y, Z = np.meshgrid(xc, yf, zc, indexing='ij'); _, By, _ = eval_lowlou_B(X, Y, Z, a_val, sp_P, sp_dP)
        X, Y, Z = np.meshgrid(xc, yc, zf, indexing='ij'); _, _, Bz = eval_lowlou_B(X, Y, Z, a_val, sp_P, sp_dP)
        Bpx, Bpy, Bpz, _ = solver.potential_field_from_boundary(Bx[0], Bx[-1], By[:, 0], By[:, -1], Bz[:, :, 0], Bz[:, :, -1])
        BJ = solver.project_sigma(Bx[1:-1] - Bpx[1:-1], By[:, 1:-1] - Bpy[:, 1:-1], Bz[:, :, 1:-1] - Bpz[:, :, 1:-1])
        ap, err_curl = solver.compute_ap_devore(Bpx, Bpy, Bpz, from_top=False)
        ap_top, _ = solver.compute_ap_devore(Bpx, Bpy, Bpz, from_top=True)
        norm_ap = np.sqrt(solver.energy_int(*ap))
        g_diff = np.sqrt(solver.energy_int(ap[0] - ap_top[0], ap[1] - ap_top[1], ap[2] - ap_top[2])) / norm_ap

        E8_tot = solver.energy_full(Bx, By, Bz)
        E8_pot = solver.energy_full(Bpx, Bpy, Bpz)
        E8_free = solver.energy_int(*BJ)
        K_BJ = solver.apply_K(*BJ)
        K_ap = solver.apply_K(*ap)
        H_J = solver.inner_int(K_BJ, BJ)
        H_PJ = 2.0 * solver.inner_int(ap, BJ)
        H_R = H_J + H_PJ
        kappa_p = solver.inner_int(K_ap, ap) / norm_ap**2
        sigma_p = np.sqrt(solver.energy_int(*K_ap)) / norm_ap
        c_par = solver.inner_int(ap, BJ) / norm_ap**2
        BJ_perp = tuple(BJ[m] - c_par * ap[m] for m in range(3))
        E8_PJ = H_PJ**2 / (4.0 * norm_ap**2)
        E8_perp = solver.energy_int(*BJ_perp)
        pyth_err = abs((E8_PJ + E8_perp) - E8_free) / E8_free
        assert pyth_err < 1e-13
        Phi_half = 0.5 * np.sum(np.abs(Bz[:, :, 0])) * solver.hx * solver.hy
        gamma_p = norm_ap * np.sqrt(E8_pot) / Phi_half**2
        print(f"  N={N:2d}: E/2={E8_tot/2:6.2f} Ep/E={E8_pot/E8_tot:.4f} Ef/E={E8_free/E8_tot:.4f} | "
              f"curl_err={err_curl:.2e} gauge_diff={g_diff:.2e} pyth_err={pyth_err:.2e} | "
              f"||a_p||={norm_ap:.5f} H_R={H_R:.3f} |HJ/HR|={abs(H_J/H_R):.4f} kappa_p={kappa_p:+.5f} E_PJ/Ef={E8_PJ/E8_free:.4f} gamma_p={gamma_p:.5f}")
        if N == 32:
            saved_32 = (solver, E8_pot, E8_free, norm_ap, H_R, kappa_p, sigma_p, ap)
        if N == 48:
            saved_48 = (solver, Bpx, Bpy, Bpz, BJ, ap, E8_pot, E8_free, norm_ap, H_J, H_PJ, H_R, kappa_p, sigma_p)
        if N == 64:
            gamma_p_64 = gamma_p
            saved_64 = (solver, Bpx, Bpy, Bpz, BJ, ap, E8_tot, E8_pot, E8_free, norm_ap, H_J, H_PJ, H_R, kappa_p, sigma_p, zf, zc)
            assert abs(E8_tot / 2.0 - 524.7) < 1.0 and abs(E8_pot / E8_tot - 0.75) < 0.005 and g_diff < 1e-4

    # 3b. 3D Woltjer-Taylor Floor via Warm-Started CG & Closed-Form Bound Hierarchy (N=48 + N=32/64 convergence)
    print("\n[3b] 3D Woltjer-Taylor Floor, Bound Hierarchy & Release Efficiency Curve eta_rel^max(f_H) (N=48):")
    solver, Bpx, Bpy, Bpz, BJ, ap, E8_pot, E8_free, norm_ap, H_J, H_PJ, H_R, kappa_p, sigma_p = saved_48
    lam1_box = lam1_cube / 2.0
    lam1_poinc = np.sqrt(2.0) * np.pi / 2.0
    ap_vec = solver.pack(*ap)

    def eval_WMT25(H, nap, lam):
        return (lam**2) * (nap**2) * (np.sqrt(1.0 + abs(H) / (lam * nap**2)) - 1.0)**2

    def eval_Wspec2(H, nap, kp, sp, lam):
        res = minimize_scalar(
            lambda a: -(a * H - (a**2) * (nap**2) * (1.0 + kp * a + (sp**2) * (a**2) / (1.0 - abs(a) / lam))),
            bounds=(-0.999 * lam, 0.999 * lam), method='bounded'
        )
        return -res.fun

    W_poinc_only = E8_pot * (np.sqrt(1.0 + lam1_poinc * abs(H_R) / E8_pot) - 1.0)**2
    W_MT25_poinc = eval_WMT25(H_R, norm_ap, lam1_poinc)
    W_MT25_exact = eval_WMT25(H_R, norm_ap, lam1_box)
    W_spec2_poinc = eval_Wspec2(H_R, norm_ap, kappa_p, sigma_p, lam1_poinc)
    W_spec2_exact = eval_Wspec2(H_R, norm_ap, kappa_p, sigma_p, lam1_box)

    alphas = np.array([0.0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.3, 2.5, 2.75])
    HR_c = [0.0]; E8_c = [0.0]; HJ_c = [0.0]; bj_sols = [np.zeros(solver.n_tot)]
    x_prev = np.zeros(solver.n_tot)
    for a in alphas[1:]:
        def mv(v, alpha=a):
            return v - alpha * solver.pack(*solver.apply_K(*solver.unpack(v)))
        Aop = LinearOperator((solver.n_tot, solver.n_tot), matvec=mv, dtype=float)
        sol_v, info = cg(Aop, a * ap_vec, x0=x_prev, rtol=1e-8, maxiter=80)
        assert info == 0
        x_prev = sol_v
        bj = solver.unpack(sol_v)
        kbj = solver.apply_K(*bj)
        e8 = solver.energy_int(*bj)
        hj = solver.inner_int(kbj, bj)
        hpj = 2.0 * solver.inner_int(ap, bj)
        assert abs(e8 - a * (hj + 0.5 * hpj)) / e8 < 1e-6
        HR_c.append(hj + hpj); E8_c.append(e8); HJ_c.append(hj); bj_sols.append(sol_v)

    HR_c = np.array(HR_c); E8_c = np.array(E8_c); HJ_c = np.array(HJ_c)
    sp_EWT = CubicSpline(HR_c, E8_c)
    sp_aWT = CubicSpline(HR_c, alphas)
    sp_HJWT = CubicSpline(HR_c, HJ_c)

    E8_WT0 = float(sp_EWT(H_R))
    a_WT0 = float(sp_aWT(H_R))
    HJ_WT0 = float(sp_HJWT(H_R))
    L_H0 = E8_WT0 / E8_free
    assert W_poinc_only < W_MT25_poinc < W_MT25_exact < W_spec2_exact < E8_WT0 < E8_free
    gap_closed_ll = (W_spec2_exact - W_MT25_exact) / (E8_WT0 - W_MT25_exact)
    print("  Bound hierarchy (fraction of Low & Lou E_free | fraction of 3D WT floor, N=48):")
    print(f"    Poincare-only (W3 box analogue):            {W_poinc_only/E8_free:.5f} ({100*W_poinc_only/E8_WT0:5.2f}% of WT)")
    print(f"    W_MT25 (MacTaggart 2025, Poincare lam1):    {W_MT25_poinc/E8_free:.5f} ({100*W_MT25_poinc/E8_WT0:5.2f}% of WT, {W_MT25_poinc/W_poinc_only:.2f}x over Poincare-only)")
    print(f"    W_MT25 (MacTaggart 2025 + our cube lam1):   {W_MT25_exact/E8_free:.5f} ({100*W_MT25_exact/E8_WT0:5.2f}% of WT, {W_MT25_exact/W_poinc_only:.2f}x over Poincare-only)")
    print(f"    W_spec^(2) (new, Poincare lam1):            {W_spec2_poinc/E8_free:.5f} ({100*W_spec2_poinc/E8_WT0:5.2f}% of WT, {W_spec2_poinc/W_MT25_poinc:.3f}x over W_MT25)")
    print(f"    W_spec^(2) (new, cube lam1):                {W_spec2_exact/E8_free:.5f} ({100*W_spec2_exact/E8_WT0:5.2f}% of WT, {W_spec2_exact/W_MT25_exact:.3f}x over W_MT25, closes {100*gap_closed_ll:.2f}% of WT gap)")
    print(f"    3D WT floor (a={a_WT0:.4f}):                    {L_H0:.5f} (100.00% of WT | |HJ*/HR|={abs(HJ_WT0/H_R):.4f} vs actual {abs(H_J/H_R):.4f})")

    # Grid convergence of L_H and W_spec^(2)/WT across N=32, 48, 64 via fast 2-point secant CG
    def quick_wt_at_H(s_obj, ap_f, H_target, E8_f, a_init):
        ap_v = s_obj.pack(*ap_f)
        def solve_a(a_v, x0=None):
            opA = LinearOperator((s_obj.n_tot, s_obj.n_tot),
                                 matvec=lambda v: v - a_v * s_obj.pack(*s_obj.apply_K(*s_obj.unpack(v))), dtype=float)
            sol, inf = cg(opA, a_v * ap_v, x0=x0, rtol=1e-7, maxiter=80)
            assert inf == 0
            bj_u = s_obj.unpack(sol)
            kbj_u = s_obj.apply_K(*bj_u)
            e8_u = s_obj.energy_int(*bj_u)
            hr_u = s_obj.inner_int(kbj_u, bj_u) + 2.0 * s_obj.inner_int(ap_f, bj_u)
            return hr_u, e8_u, sol
        H1, E1, x1 = solve_a(a_init - 0.03)
        H2, E2, _ = solve_a(a_init + 0.03, x0=x1)
        a_wt = (a_init - 0.03) + 0.06 * (H_target - H1) / (H2 - H1)
        dH = H_target - H2
        dE_dH_mid = 0.5 * (a_wt + (a_init + 0.03))
        E_wt = E2 + dE_dH_mid * dH
        return E_wt / E8_f, E_wt, a_wt

    s32, E8p32, E8f32, nap32, HR32, kp32, sp32, ap32 = saved_32
    L_H32, EWT32, aWT32 = quick_wt_at_H(s32, ap32, HR32, E8f32, 2.417)
    Ws32 = eval_Wspec2(HR32, nap32, kp32, sp32, lam1_box)

    s64, _, _, _, _, ap64, _, E8p64, E8f64, nap64, _, _, HR64, kp64, sp64, _, _ = saved_64
    L_H64, EWT64, aWT64 = quick_wt_at_H(s64, ap64, HR64, E8f64, 2.424)
    Ws64 = eval_Wspec2(HR64, nap64, kp64, sp64, lam1_box)
    L_H_rich = (64**2 * L_H64 - 48**2 * L_H0) / (64**2 - 48**2)
    Ws_rich = (64**2 * (Ws64 / EWT64) - 48**2 * (W_spec2_exact / E8_WT0)) / (64**2 - 48**2)
    assert abs(L_H64 - L_H0) < 0.002 and abs(Ws64 / EWT64 - W_spec2_exact / E8_WT0) < 0.001
    print("\n  Grid convergence of WT floor L_H and W_spec^(2)/WT (N=32 -> 48 -> 64 -> Richardson):")
    print(f"    N=32: L_H={L_H32:.5f} (eta_max(0)={100*(1-L_H32):5.2f}%) | a_WT={aWT32:.4f} | W_spec2/WT={100*Ws32/EWT32:5.2f}%")
    print(f"    N=48: L_H={L_H0:.5f} (eta_max(0)={100*(1-L_H0):5.2f}%) | a_WT={a_WT0:.4f} | W_spec2/WT={100*W_spec2_exact/E8_WT0:5.2f}%")
    print(f"    N=64: L_H={L_H64:.5f} (eta_max(0)={100*(1-L_H64):5.2f}%) | a_WT={aWT64:.4f} | W_spec2/WT={100*Ws64/EWT64:5.2f}%")
    print(f"    O(h^2) Richardson (48,64): L_H -> {L_H_rich:.5f} (eta_max(0) -> {100*(1-L_H_rich):5.2f}%) | W_spec2/WT -> {100*Ws_rich:5.2f}%")

    # Verify Low & Lou satisfies Theorem 1.4 sufficient condition H_R * kappa_p >= 0
    assert H_R * kappa_p > 0
    print(f"\n  Release efficiency curve eta_rel^max(f_H) (N=48; Low & Lou satisfies H_R*kappa_p = {H_R*kappa_p:+.4f} > 0, so quad UB holds):")
    print("    f_H     E_WT(H_rem)/Ef  DeltaE_WT/Ef   Bounds [lin, quad*]      eta_rel^max(WT)")
    ll_wt_drops = {}
    for f_H in [0.00, 0.014, 0.02, 0.023, 0.05, 0.10, 0.115, 0.130, 0.20, 0.30, 0.50]:
        E8_rem = float(sp_EWT((1.0 - f_H) * H_R))
        dE_wt = (E8_WT0 - E8_rem) / E8_free
        ll_wt_drops[f_H] = dE_wt
        lin_b = L_H0 * f_H
        quad_b = L_H0 * (2.0 * f_H - f_H**2)
        assert lin_b - 1e-6 <= dE_wt <= quad_b + 1e-6
        if f_H in (0.00, 0.02, 0.05, 0.10, 0.115, 0.130, 0.20, 0.30, 0.50):
            print(f"    {f_H:5.3f}      {E8_rem/E8_free:7.5f}       {100*dE_wt:6.2f}%      [{100*lin_b:5.2f}%, {100*quad_b:5.2f}%]         {100*(1-E8_rem/E8_free):6.2f}%")

    # 3c. Half-space Aly-Sturrock Upper Bound & Molodenskii Force-Free Check (M=512 on [-6,6]^2)
    print("\n[3c] Half-Space Aly-Sturrock Upper Bound E_open & Molodenskii Force-Free Check (M=512):")
    L_ext = 6.0; M = 512; dx = 2.0 * L_ext / M; dS = dx * dx
    xg = (np.arange(M) + 0.5) * dx - L_ext
    XX, YY = np.meshgrid(xg, xg, indexing='ij')
    Bx0, By0, Bz0 = eval_lowlou_B(XX, YY, np.zeros_like(XX), a_val, sp_P, sp_dP)
    E8_vir_HS = 2.0 * np.sum((XX * Bx0 + YY * By0) * Bz0) * dS
    F0_HS = np.sum(Bx0**2 + By0**2 + Bz0**2) * dS
    Fx_HS = 2.0 * np.sum(Bx0 * Bz0) * dS
    Fy_HS = 2.0 * np.sum(By0 * Bz0) * dS
    Fz_HS = np.sum(Bx0**2 + By0**2 - Bz0**2) * dS
    assert max(abs(Fx_HS), abs(Fy_HS), abs(Fz_HS)) / F0_HS < 1e-5

    Ksize = 2 * M
    ix = np.fft.fftfreq(Ksize) * Ksize * dx
    IX, IY = np.meshgrid(ix, ix, indexing='ij')
    R = np.sqrt(IX**2 + IY**2)
    c_madelung_2d = 3.900264920001956
    G = np.zeros_like(R); G[R > 0] = 1.0 / R[R > 0]; G[0, 0] = c_madelung_2d / dx
    G_hat = fft2(G)
    def coulomb_8pi(sig):
        pad = np.zeros((Ksize, Ksize)); pad[:M, :M] = sig
        conv = np.real(ifft2(fft2(pad) * G_hat))[:M, :M] * dS
        return np.sum(sig * conv) * dS / (2.0 * np.pi)
    E8_pot_HS = coulomb_8pi(Bz0)
    E8_open_HS = coulomb_8pi(np.abs(Bz0))
    Bz_dip = (2.0 * 0.3**2 - (XX**2 + YY**2)) / (XX**2 + YY**2 + 0.3**2)**2.5
    E8_dip_num = coulomb_8pi(Bz_dip); E8_dip_ex = np.pi / (2.0 * 0.3**3)
    assert abs(E8_dip_num / E8_dip_ex - 1.0) < 5e-4
    sat_frac = (E8_vir_HS - E8_pot_HS) / (E8_open_HS - E8_pot_HS)
    print(f"  Dipole calibration: 8pi E_pot num={E8_dip_num:.4f} vs analytical={E8_dip_ex:.4f} (rel err={abs(E8_dip_num/E8_dip_ex-1):.4e})")
    print(f"  Low & Lou half-space force-free check: Fx/F0={Fx_HS/F0_HS:+.2e}, Fy/F0={Fy_HS/F0_HS:+.2e}, Fz/F0={Fz_HS/F0_HS:+.2e}")
    print(f"  E_pot^HS/2={E8_pot_HS/2:.2f} | E_LL^HS/2={E8_vir_HS/2:.2f} (Ef/E={100*(E8_vir_HS-E8_pot_HS)/E8_vir_HS:.2f}%) | E_open^HS/2={E8_open_HS/2:.2f} (E_open/E_pot={E8_open_HS/E8_pot_HS:.4f})")
    print(f"  Aly-Sturrock saturation: E_free / (E_open - E_pot) = {100*sat_frac:.2f}%")

    # 3d. 3D Sheared Arcade + Orthogonal Twisted Core Family (H_PJ^fr = 0, same-sign H_J & H_PJ)
    print("\n[3d] 3D Sheared Arcade + Pure Current-Carrying Twisted Core (H_PJ^fr=0, same-sign H_J, H_PJ):")
    bj_bg = solver.unpack(bj_sols[3])
    E8_bg = solver.energy_int(*bj_bg)
    N = 48
    xf = np.linspace(-1.0, 1.0, N + 1); yf = np.linspace(-1.0, 1.0, N + 1); zf = np.linspace(0.0, 2.0, N + 1)
    xc = 0.5 * (xf[:-1] + xf[1:]); yc = 0.5 * (yf[:-1] + yf[1:]); zc = 0.5 * (zf[:-1] + zf[1:])
    r0_fr = 0.28; z0_fr = 0.55
    xe_x = xc[:, None, None]; ye_x = yf[1:-1][None, :, None]; ze_x = zf[1:-1][None, None, :]
    xe_y = xf[1:-1][:, None, None]; ye_y = yc[None, :, None]; ze_y = zf[1:-1][None, None, :]
    xe_z = xf[1:-1][:, None, None]; ye_z = yf[1:-1][None, :, None]; ze_z = zc[None, None, :]
    Ax_r = -(ze_x - z0_fr) * np.exp(-(xe_x**2 + ye_x**2 + (ze_x - z0_fr)**2) / (2.0 * r0_fr**2))
    Ay_r = 1.2 * r0_fr * np.exp(-(xe_y**2 + ye_y**2 + (ze_y - z0_fr)**2) / (2.0 * r0_fr**2))
    Az_r = +xe_z * np.exp(-(xe_z**2 + ye_z**2 + (ze_z - z0_fr)**2) / (2.0 * r0_fr**2))
    u_fr = solver.project_sigma(*solver.curl_edges_to_faces(Ax_r, Ay_r, Az_r))
    proj_ap = solver.inner_int(u_fr, ap) / norm_ap**2
    u_fr = tuple(u_fr[m] - proj_ap * ap[m] for m in range(3))
    u_fr_scale = np.sqrt(solver.energy_int(*u_fr) / E8_bg)
    u_fr = tuple(c / u_fr_scale for c in u_fr)
    if solver.inner_int(solver.apply_K(*u_fr), u_fr) < 0:
        u_fr = solver.project_sigma(*solver.curl_edges_to_faces(Ax_r, -Ay_r, Az_r))
        proj_ap = solver.inner_int(u_fr, ap) / norm_ap**2
        u_fr = tuple(u_fr[m] - proj_ap * ap[m] for m in range(3))
        u_fr_scale = np.sqrt(solver.energy_int(*u_fr) / E8_bg)
        u_fr = tuple(c / u_fr_scale for c in u_fr)
    K_bg = solver.apply_K(*bj_bg); K_fr = solver.apply_K(*u_fr)
    assert solver.inner_int(K_fr, u_fr) > 0 and abs(solver.inner_int(ap, u_fr)) < 1e-10
    E_bb = solver.energy_int(*bj_bg); E_ff = solver.energy_int(*u_fr); E_bf = solver.inner_int(bj_bg, u_fr)
    HJ_bb = solver.inner_int(K_bg, bj_bg); HJ_ff = solver.inner_int(K_fr, u_fr); HJ_bf = solver.inner_int(K_bg, u_fr)
    HPJ_b = 2.0 * solver.inner_int(ap, bj_bg)
    print("  beta   Ef/E_tot   |H_J/H_R|   E_PJ/Ef   L_H(WT)   eta_max(fH=0)  eta_max(fH=0.15)  Regime")
    prev_hj_hr = -1.0; prev_lh = 2.0
    for beta in [0.0, 0.3, 0.6, 1.0, 1.5, 2.2, 3.0]:
        e8f = E_bb + 2.0 * beta * E_bf + beta**2 * E_ff
        hj = HJ_bb + 2.0 * beta * HJ_bf + beta**2 * HJ_ff
        hpj = HPJ_b
        hr = hj + hpj
        e8_wt = float(sp_EWT(hr))
        e8_rem = float(sp_EWT(0.85 * hr))
        lh = e8_wt / e8f
        hj_hr = hj / hr
        assert hj_hr >= prev_hj_hr - 1e-9 and lh <= prev_lh + 1e-9
        prev_hj_hr = hj_hr; prev_lh = lh
        epj_f = (hpj**2 / (4.0 * norm_ap**2)) / e8f
        reg = "Confined-like (arcade)" if hj_hr < 0.08 else ("Transitional" if hj_hr < 0.14 else "Eruptive-like (twisted FR)")
        print(f"  {beta:4.1f}    {100*e8f/(E8_pot+e8f):5.2f}%     {hj_hr:.4f}     {epj_f:.4f}    {lh:.4f}       {100*(1-lh):5.2f}%          {100*(1-e8_rem/e8f):5.2f}%        {reg}")

    # 3e. Verbatim Gupta et al. (2021, A&A 653, A69, arXiv:2106.08781) Table 3 Locking Proxy
    print(f"\n[3e] Gupta et al. (2021, Table 3) Scale-Free Helicity-Locking Proxy (10 ARs, gamma_p={gamma_p_64:.5f}):")
    gupta_t3 = [
        ("12673", "Eruptive", "X9.3", 0.12, 0.25, 4.35, 0.54),
        ("11158", "Eruptive", "X2.2", 0.20, 0.22, 2.78, 0.57),
        ("11429", "Eruptive", "X5.4", 0.16, 0.35, 8.92, 1.38),
        ("12297", "Eruptive", "X2.1", 0.17, 0.29, 5.16, 0.89),
        ("11890", "Eruptive", "X1.1", 0.06, 0.05, 1.55, 0.09),
        ("12192", "Confined", "X3.1", 0.03, 0.11, 6.48, 0.18),
        ("12268", "Confined", "M2.0", 0.06, 0.08, 2.14, 0.12),
        ("11302", "Confined", "M4.0", 0.02, 0.08, 2.50, 0.04),
        ("11339", "Confined", "M1.8", 0.02, 0.05, 1.02, 0.03),
        ("11166", "Confined", "X1.5", 0.14, 0.11, 0.39, 0.03),
    ]
    print(f"  NOAA   Type      Class  |HJ/HV|  EF/E  |HV|/phi'^2  Lambda_H   L_H(gamma_p={gamma_p_64:.4f})")
    lam_by_ar = {}
    for noaa, typ, cls, hrat, ef_e, hv_n, hj_n in gupta_t3:
        hv = hv_n * 1e-2
        lam_H = (hv**2) * ((1.0 - ef_e) / ef_e)
        lam_by_ar[noaa] = lam_H
        est_LH = lam_H / (4.0 * gamma_p_64**2)
        print(f"  {noaa}  {typ:8s}  {cls:4s}   {hrat:5.2f}  {ef_e:4.2f}    {hv_n:5.2f}e-2   {lam_H:.5f}     {100*est_LH:5.1f}%")
    assert lam_by_ar["12192"] == max(lam_by_ar.values())
    print(f"  AR 12192 (confined X3.1) achieves maximum Lambda_H = {lam_by_ar['12192']:.5f} "
          f"({lam_by_ar['12192']/lam_by_ar['11429']:.2f}x AR 11429, {lam_by_ar['12192']/lam_by_ar['12673']:.2f}x AR 12673)")

    # 3f. Theorem 1.4 Exact Condition alpha*Phi_p'(alpha) >= 0, Unit-Cube Counterexample & Parity Symmetry Check
    print("\n[3f] Theorem 1.4 Exact Condition alpha*Phi_p'(alpha) >= 0 & Unit-Cube Counterexample:")
    ce_res = {}
    for N_ce in [16, 24, 32]:
        sc = BoxYeeSolver(N_ce, N_ce, N_ce, 1.0, 1.0, 1.0)
        xc = (np.arange(N_ce) + 0.5) / N_ce
        yc = (np.arange(N_ce) + 0.5) / N_ce
        Xc, Yc = np.meshgrid(xc, yc, indexing='ij')
        bz_ce = (-np.cos(3.0 * np.pi * Yc)
                 - 0.37 * np.cos(np.pi * Xc)
                 - 0.35 * np.cos(2.0 * np.pi * Xc) * np.cos(np.pi * Yc)
                 + 0.57 * np.cos(2.0 * np.pi * Xc) * np.cos(3.0 * np.pi * Yc)
                 + 0.39 * np.cos(3.0 * np.pi * Xc) * np.cos(2.0 * np.pi * Yc))
        z0 = np.zeros((N_ce, N_ce))
        Bpx_c, Bpy_c, Bpz_c, _ = sc.potential_field_from_boundary(z0, z0, z0, z0, bz_ce, z0)
        ap_c, _ = sc.compute_ap_devore(Bpx_c, Bpy_c, Bpz_c, from_top=False)
        nap2_c = sc.energy_int(*ap_c)
        Kap_c = sc.apply_K(*ap_c)
        kp_c = sc.inner_int(Kap_c, ap_c) / nap2_c
        sp_c = np.sqrt(sc.energy_int(*Kap_c) / nap2_c)
        ap_cv = sc.pack(*ap_c)

        def solve_wt_ce(a_v, x0=None):
            opA = LinearOperator((sc.n_tot, sc.n_tot),
                                 matvec=lambda v: v - a_v * sc.pack(*sc.apply_K(*sc.unpack(v))), dtype=float)
            sol, inf = cg(opA, a_v * ap_cv, x0=x0, rtol=1e-11, maxiter=120)
            assert inf == 0
            bj = sc.unpack(sol)
            kbj = sc.apply_K(*bj)
            e8 = sc.energy_int(*bj)
            hj = sc.inner_int(kbj, bj)
            hpj = 2.0 * sc.inner_int(ap_c, bj)
            return hj + hpj, e8, hj, hpj, sol

        def find_H_ce(H_target):
            a0 = H_target / (2.0 * nap2_c)
            h0, e0, hj0, hpj0, x0 = solve_wt_ce(a0)
            a1 = a0 + (H_target - h0) / (2.0 * nap2_c)
            h1, e1, hj1, hpj1, x1 = solve_wt_ce(a1, x0=x0 * (a1 / a0))
            for _ in range(4):
                if abs(h1 - H_target) < 1e-11:
                    break
                a2 = a1 + (H_target - h1) * (a1 - a0) / (h1 - h0)
                h2, e2, hj2, hpj2, x2 = solve_wt_ce(a2, x0=x1 * (a2 / a1))
                a0, h0 = a1, h1
                a1, h1, e1, hj1, hpj1, x1 = a2, h2, e2, hj2, hpj2, x2
            return a1, h1, e1, hj1, hpj1

        # Verify asymptotic expansion at small negative alpha = -0.10
        hr_sm, e_sm, hj_sm, hpj_sm, _ = solve_wt_ce(-0.10)
        dln_sm = (-0.10) * hr_sm / e_sm
        dln_sm_asymp2 = 2.0 - kp_c * (-0.10) - 2.0 * (sp_c**2 - kp_c**2) * (0.10**2)
        assert abs(dln_sm - dln_sm_asymp2) < 1e-6

        # Reviewer's exact point H_R = -0.001360 and f_H = 0.5
        a_neg, hr_neg, e_neg, hj_neg, hpj_neg = find_H_ce(-0.001360)
        _, _, e_neg_h, _, _ = find_H_ce(-0.000680)
        dln_neg = a_neg * hr_neg / e_neg
        phi_a = hpj_neg / (2.0 * a_neg)
        phip_a = hj_neg / (a_neg**2)
        dln_neg_id = 2.0 - (a_neg * phip_a) / (phi_a + a_neg * phip_a)
        dln_neg_hj = 2.0 - (a_neg * hj_neg) / e_neg
        ratio_neg = (e_neg - e_neg_h) / e_neg
        assert abs(dln_neg - dln_neg_id) < 1e-9 and abs(dln_neg - dln_neg_hj) < 1e-9
        assert hj_neg > 0 and hr_neg < 0 and a_neg * phip_a < 0 and dln_neg > 2.0 and ratio_neg > 0.7505

        ce_res[N_ce] = (kp_c, dln_neg, ratio_neg, a_neg, hj_neg, a_neg * phip_a)
        print(f"  N={N_ce:2d}: ||a_p||^2={nap2_c:.8f} kappa_p={kp_c:+.6f} | a=-0.10: dlnE/dln|H|={dln_sm:.7f} (2-kp*a-2(sp^2-kp^2)a^2={dln_sm_asymp2:.7f})")
        print(f"        H_R={hr_neg:.6f}: a={a_neg:+.5f}, H_J*={hj_neg:+.3e} (>0 opposite to H_R!), a*Phi_p'={a_neg*phip_a:+.3e} < 0")
        print(f"        dlnE/dln|H|={dln_neg:.6f} > 2 (id err={abs(dln_neg-dln_neg_id):.1e}) | f=0.5: dE_WT/E_WT={ratio_neg:.6f} > 0.750000")

        if N_ce == 24:
            # Verify opposite sign H_R = +0.001360 satisfies H_R*kappa_p > 0 => dlnE/dln|H| < 2 & dE_WT/E_WT < 0.75
            a_pos, hr_pos, e_pos, hj_pos, _ = find_H_ce(+0.001360)
            _, _, e_pos_h, _, _ = find_H_ce(+0.000680)
            dln_pos = a_pos * hr_pos / e_pos
            ratio_pos = (e_pos - e_pos_h) / e_pos
            assert hj_pos > 0 and dln_pos < 2.0 and 0.5 < ratio_pos < 0.75
            print(f"  N=24 positive-sign check (H_R=+0.001360, H_R*kappa_p > 0): dlnE/dln|H|={dln_pos:.6f} < 2, f=0.5: dE_WT/E_WT={ratio_pos:.6f} < 0.750000")

    kp_rich = (32**2 * ce_res[32][0] - 24**2 * ce_res[24][0]) / (32**2 - 24**2)
    dln_rich = (32**2 * ce_res[32][1] - 24**2 * ce_res[24][1]) / (32**2 - 24**2)
    rat_rich = (32**2 * ce_res[32][2] - 24**2 * ce_res[24][2]) / (32**2 - 24**2)
    assert dln_rich > 2.005 and rat_rich > 0.751
    print(f"  O(h^2) Richardson (24,32): kappa_p -> {kp_rich:+.6f}, dlnE/dln|H| -> {dln_rich:.6f} > 2, f=0.5 dE_WT/E_WT -> {rat_rich:.6f} > 0.750000")

    # Parity-symmetric unit-cube check: B_z = cos(pi*x)*cos(pi*y) is invariant under x->1-x (with sign -1) and y->1-y (-1)
    s_sym = BoxYeeSolver(16, 16, 16, 1.0, 1.0, 1.0)
    xc16 = (np.arange(16) + 0.5) / 16.0
    X16, Y16 = np.meshgrid(xc16, xc16, indexing='ij')
    bz_sym = np.cos(np.pi * X16) * np.cos(np.pi * Y16)
    z16 = np.zeros((16, 16))
    Bpx_s, Bpy_s, Bpz_s, _ = s_sym.potential_field_from_boundary(z16, z16, z16, z16, bz_sym, z16)
    ap_s, _ = s_sym.compute_ap_devore(Bpx_s, Bpy_s, Bpz_s, from_top=False)
    nap2_s = s_sym.energy_int(*ap_s)
    kp_s = s_sym.inner_int(s_sym.apply_K(*ap_s), ap_s) / nap2_s
    assert abs(kp_s) < 1e-13
    ap_sv = s_sym.pack(*ap_s)
    for sgn in (-1.0, +1.0):
        a_s = sgn * 1.0
        opS = LinearOperator((s_sym.n_tot, s_sym.n_tot),
                             matvec=lambda v, av=a_s: v - av * s_sym.pack(*s_sym.apply_K(*s_sym.unpack(v))), dtype=float)
        sol_s, inf = cg(opS, a_s * ap_sv, rtol=1e-11, maxiter=100)
        assert inf == 0
        bj_s = s_sym.unpack(sol_s)
        e8_s = s_sym.energy_int(*bj_s)
        hj_s = s_sym.inner_int(s_sym.apply_K(*bj_s), bj_s)
        hr_s = hj_s + 2.0 * s_sym.inner_int(ap_s, bj_s)
        dln_s = a_s * hr_s / e8_s
        assert 1.0 < dln_s < 2.0 and hr_s * hj_s > 0
    print(f"  Parity-symmetric check B_z=cos(pi*x)cos(pi*y) (N=16): |kappa_p|={abs(kp_s):.2e} (exact 0), dlnE/dln|H|={dln_s:.6f} < 2 for BOTH signs of H_R!")
    print("[PASS] Module 3: Low & Lou 3D floor, flux-rope family, Gupta+21 & Theorem 1.4 condition/counterexample verified.")
    return saved_64, L_H64, L_H0, ll_wt_drops, (a_val, sp_P, sp_dP)


# =============================================================================
# MODULE 4: Pillar 2 — Vertical Storage, Toroidal Dominance, Finite-Box
#           Maxwell-Stress Identity & Minkowski Bound, DeRosa Caveats, Multi-Height
# =============================================================================
def run_module4_pillar2(saved_64, ll_params):
    print("\n" + "=" * 78)
    print("MODULE 4: PILLAR 2 — TOROIDAL DOMINANCE, FINITE-BOX MAXWELL STRESS & MULTI-HEIGHT")
    print("=" * 78)

    # 4a. Analytical LFFF toroidal-dominance & vertical scale-height identity check via quadrature
    print("[4a] Analytical LFFF Toroidal-Dominance & Scale-Height Theorem Verification (Quadrature):")
    for s in [0.2, 0.5, 0.8]:
        gam = np.sqrt(1.0 - s**2)
        I_tor, _ = quad(lambda z: s**2 * np.exp(-2.0 * gam * z), 0, np.inf)
        I_pol, _ = quad(lambda z: (np.exp(-gam * z) - np.exp(-z))**2 + (gam * np.exp(-gam * z) - np.exp(-z))**2, 0, np.inf)
        I_pot, _ = quad(lambda z: 2.0 * np.exp(-2.0 * z), 0, np.inf)
        z_free, _ = quad(lambda z: z * (s**2 * np.exp(-2.0 * gam * z) + (np.exp(-gam * z) - np.exp(-z))**2 + (gam * np.exp(-gam * z) - np.exp(-z))**2), 0, np.inf)
        frac_tor_num = I_tor / (I_tor + I_pol)
        frac_tor_exact = 0.5 * (1.0 + gam)
        ef_ep_num = (I_tor + I_pol) / I_pot
        ef_ep_exact = 1.0 / gam - 1.0
        z_ratio_num = (z_free / (I_tor + I_pol)) / 0.5
        z_ratio_exact = 1.0 / gam + (1.0 - gam) / (1.0 + gam)
        assert abs(frac_tor_num - frac_tor_exact) < 1e-11
        assert abs(ef_ep_num - ef_ep_exact) < 1e-11
        assert abs(z_ratio_num - z_ratio_exact) < 1e-11
        print(f"  alpha/k={s:.1f} (gamma={gam:.4f}): Ef/Ep={ef_ep_num:.4f} | E_tor/Ef = {100*frac_tor_num:.2f}% (exact {(1+gam)/2*100:.2f}%) | <z>_free/<z>_pot = {z_ratio_num:.4f} (exact {z_ratio_exact:.4f})")

    # 4b. Discrete 2D horizontal Helmholtz-Hodge decomposition on nonlinear 3D Low & Lou (N=64)
    solver, Bpx, Bpy, Bpz, BJ, ap, E8_tot, E8_pot, E8_free, norm_ap, H_J, H_PJ, H_R, kappa_p, sigma_p, zf, zc = saved_64
    N = solver.Nx
    BJx, BJy, BJz = BJ
    eig2d = solver.lam_c_x[:, None] + solver.lam_c_y[None, :]
    inv2d = np.zeros_like(eig2d); inv2d[eig2d > 0] = 1.0 / eig2d[eig2d > 0]
    E8_tor = 0.0; E8_pol_h = 0.0; E8_pol_z = np.sum(BJz**2) * solver.dV
    for k in range(N):
        ux = BJx[:, :, k]; uy = BJy[:, :, k]
        d2 = np.zeros((N, N))
        d2[:-1, :] += ux / solver.hx; d2[1:, :] -= ux / solver.hx
        d2[:, :-1] += uy / solver.hy; d2[:, 1:] -= uy / solver.hy
        psi = idctn(dctn(-d2, type=2, norm='ortho') * inv2d, type=2, norm='ortho')
        gx = (psi[1:, :] - psi[:-1, :]) / solver.hx
        gy = (psi[:, 1:] - psi[:, :-1]) / solver.hy
        tx, ty = ux - gx, uy - gy
        E8_tor += (np.sum(tx**2) + np.sum(ty**2)) * solver.dV
        E8_pol_h += (np.sum(gx**2) + np.sum(gy**2)) * solver.dV
    E8_pol = E8_pol_h + E8_pol_z
    assert abs((E8_tor + E8_pol) / E8_free - 1.0) < 1e-13

    Bpx_c = 0.5 * (Bpx[:-1] + Bpx[1:]); Bpy_c = 0.5 * (Bpy[:, :-1] + Bpy[:, 1:]); Bpz_c = 0.5 * (Bpz[:, :, :-1] + Bpz[:, :, 1:])
    BJx_f = np.zeros((N + 1, N, N)); BJx_f[1:-1] = BJx
    BJy_f = np.zeros((N, N + 1, N)); BJy_f[:, 1:-1] = BJy
    BJz_f = np.zeros((N, N, N + 1)); BJz_f[:, :, 1:-1] = BJz
    BJx_c = 0.5 * (BJx_f[:-1] + BJx_f[1:]); BJy_c = 0.5 * (BJy_f[:, :-1] + BJy_f[:, 1:]); BJz_c = 0.5 * (BJz_f[:, :, :-1] + BJz_f[:, :, 1:])
    e_pot_z = np.sum(Bpx_c**2 + Bpy_c**2 + Bpz_c**2, axis=(0, 1)) * solver.dV
    e_free_z = np.sum(BJx_c**2 + BJy_c**2 + BJz_c**2, axis=(0, 1)) * solver.dV
    cum_pot = np.cumsum(e_pot_z) / np.sum(e_pot_z)
    cum_free = np.cumsum(e_free_z) / np.sum(e_free_z)
    z_mp = np.sum(zc * e_pot_z) / np.sum(e_pot_z)
    z_mf = np.sum(zc * e_free_z) / np.sum(e_free_z)
    assert z_mf > z_mp and E8_tor / E8_free > 0.70
    print("\n[4b] Nonlinear 3D Low & Lou Case I (N=64) Toroidal Split & Vertical Storage Profile:")
    print(f"  E_free^tor / E_free = {100*E8_tor/E8_free:.2f}% | horiz poloidal = {100*E8_pol_h/E8_free:.2f}% | vertical B_Jz^2 = {100*E8_pol_z/E8_free:.2f}% (sum err={abs((E8_tor+E8_pol)/E8_free-1):.2e})")
    print(f"  Mean height: <z>_pot = {z_mp:.4f}, <z>_free = {z_mf:.4f} (ratio = {z_mf/z_mp:.4f})")
    for pix in [4, 8, 16, 32, 48]:
        print(f"    z <= {zf[pix]:.3f} (Jarolim+24 pix {pix:2d}/64): E_pot = {100*cum_pot[pix-1]:5.2f}% | E_free = {100*cum_free[pix-1]:5.2f}%")

    # 4c. Theorem 2.1: Exact Finite-Box Vertical Maxwell-Stress Balance & Minkowski Bound on Low & Lou Case I
    print("\n[4c] Theorem 2.1 Exact Finite-Box Vertical Maxwell-Stress Balance (Low & Lou Case I, M=128):")
    a_val, sp_P, sp_dP = ll_params
    M_fb = 128
    for L, H in [(1.0, 2.0), (0.5, 1.0), (0.3, 0.6)]:
        hx = 2.0 * L / M_fb; hz = H / M_fb
        A_bot = (2.0 * L)**2
        xc_b = -L + (np.arange(M_fb) + 0.5) * hx
        zc_b = (np.arange(M_fb) + 0.5) * hz
        Xb, Yb = np.meshgrid(xc_b, xc_b, indexing='ij')
        Bx_b, By_b, Bz_b = eval_lowlou_B(Xb, Yb, np.zeros_like(Xb), a_val, sp_P, sp_dP)
        F0_b = np.sum(Bx_b**2 + By_b**2 + Bz_b**2) * hx * hx
        Fz_bot = np.sum(Bx_b**2 + By_b**2 - Bz_b**2) * hx * hx
        Bx_t, By_t, Bz_t = eval_lowlou_B(Xb, Yb, H * np.ones_like(Xb), a_val, sp_P, sp_dP)
        Fz_top = np.sum(Bz_t**2 - Bx_t**2 - By_t**2) * hx * hx
        Ys, Zs = np.meshgrid(xc_b, zc_b, indexing='ij')
        Bx_p, _, Bz_p = eval_lowlou_B(L * np.ones_like(Ys), Ys, Zs, a_val, sp_P, sp_dP)
        Bx_m, _, Bz_m = eval_lowlou_B(-L * np.ones_like(Ys), Ys, Zs, a_val, sp_P, sp_dP)
        Xs, Zs2 = np.meshgrid(xc_b, zc_b, indexing='ij')
        _, By_p, Bz_yp = eval_lowlou_B(Xs, L * np.ones_like(Xs), Zs2, a_val, sp_P, sp_dP)
        _, By_m, Bz_ym = eval_lowlou_B(Xs, -L * np.ones_like(Xs), Zs2, a_val, sp_P, sp_dP)
        Fz_sides = 2.0 * (np.sum(Bz_p * Bx_p) - np.sum(Bz_m * Bx_m)
                          + np.sum(Bz_yp * By_p) - np.sum(Bz_ym * By_m)) * hx * hz
        Fz_ext = Fz_top + Fz_sides
        assert abs(Fz_bot + Fz_ext) / F0_b < 2e-5
        Bz_rms = np.sqrt(np.mean(Bz_b**2))
        Bh_rms = np.sqrt(np.mean(Bx_b**2 + By_b**2))
        # Naive half-space formula (ignoring Fz_ext) wrongly predicts d_min^HS > 0 for an EXACT force-free field!
        d_min_hs = Bz_rms - Bh_rms
        # Exact finite-box fixed-Bz formula with 8pi*Fz_ext/A = Fz_ext / A_bot (since Fz_ext here is in 8pi units!)
        d_min_box_exact = np.sqrt(max(Bz_rms**2 - Fz_ext / A_bot, 0.0)) - Bh_rms
        assert abs(d_min_box_exact) / Bz_rms < 1e-4
        print(f"  Box [-{L:.1f},{L:.1f}]^2x[0,{H:.1f}]: Fz_bot/F0={Fz_bot/F0_b:+.5f}, Fz_top/F0={Fz_top/F0_b:+.5f}, "
              f"Fz_sides/F0={Fz_sides/F0_b:+.5f}, (Fz_bot+Fz_ext)/F0={(Fz_bot+Fz_ext)/F0_b:+.2e}")
        print(f"    Exact FF field (Delta=0): naive HS d_min={d_min_hs:.4f} (FALSE if applied to box!) vs exact finite-box d_min={d_min_box_exact:+.2e}")

        if abs(L - 0.3) < 1e-9:
            # 1) Collinear scaling test (achieves equality in triangle inequality up to M=128 quadrature error < 1e-3)
            Bx_obs, By_obs, Bz_obs = 0.65 * Bx_b, 0.65 * By_b, 1.10 * Bz_b
            Bh_obs_rms = np.sqrt(np.mean(Bx_obs**2 + By_obs**2))
            Bz_obs_rms = np.sqrt(np.mean(Bz_obs**2))
            Dh_act = np.sqrt(np.mean((Bx_b - Bx_obs)**2 + (By_b - By_obs)**2))
            Dz_act = np.sqrt(np.mean((Bz_b - Bz_obs)**2))
            # Exact discrete balance uses -Fz_bot (= Fz_ext to 8e-6 * F0): check both!
            rhs_tight = (Bz_obs_rms - Bh_obs_rms) - (Fz_ext / A_bot) / (Bz_rms + Bh_rms)
            rhs_indep = (Bz_obs_rms - Bh_obs_rms) - np.sqrt(max(Fz_ext, 0.0) / A_bot)
            assert abs((Dh_act + Dz_act) - rhs_tight) / (Dh_act + Dz_act) < 1e-4
            assert Dh_act + Dz_act >= rhs_indep - 1e-10
            # 2) Non-collinear perturbation (shear rotation + scaling): strict inequality holds!
            Bx_rot = 0.65 * (np.cos(0.3) * Bx_b - np.sin(0.3) * By_b)
            By_rot = 0.65 * (np.sin(0.3) * Bx_b + np.cos(0.3) * By_b)
            Dh_rot = np.sqrt(np.mean((Bx_b - Bx_rot)**2 + (By_b - By_rot)**2))
            assert Dh_rot + Dz_act > rhs_tight + 1.0 and rhs_tight > rhs_indep
            print(f"    Perturbed non-FF test on [-0.3,0.3]^2 (collinear equality check): Dh+Dz={Dh_act+Dz_act:.4f} vs tight finite-box bound {rhs_tight:.4f} (rel diff={abs(Dh_act+Dz_act-rhs_tight)/(Dh_act+Dz_act):.2e}) >= FF-indep {rhs_indep:.4f}")
            print(f"    Perturbed non-FF test (rotated Bh, 0.3 rad): Dh+Dz={Dh_rot+Dz_act:.4f} > tight bound {rhs_tight:.4f} > FF-indep bound {rhs_indep:.4f}")

    # 4d. DeRosa et al. (2015, ApJ 811:107) Order-of-Magnitude Half-Space Scale & Explicit Caveats
    # NOTE: Rigorous bounding percentages from issue #11599 are WITHDRAWN because:
    #   (1) DeRosa+2015 does not report side/top boundary stress Fz_ext (or post-extrapolation Fz_bot), and
    #   (2) Table 1 (F0, Fz/F0) uses the full magnetogram while Table 3 (Dh, Dz) uses the smaller analysis footprint V.
    print("\n[4d] DeRosa et al. (2015) AR 10978 Half-Space Diagnostic Scale (Qualitative Comparison Only):")
    # Columns: (Bin, full_nx, full_ny, V_nx, V_ny, scale_Mm, Fz/F0, F0_1e19N, Opt_dh, Opt_dz, MF_dh, MF_dz, CFIT_P, XTR_P, FEMQ_P)
    derosa_rows = [
        ( 2, 564, 418, 457, 265, 0.212, -0.37, 2.4, 365.0,  33.4, 239., 84.9, 408., 382., 386.),
        ( 3, 375, 278, 305, 177, 0.318, -0.36, 2.5, 301.0,  72.4, None, None, 401., 362., 375.),
        ( 4, 282, 209, 229, 133, 0.424, -0.36, 2.4, 337.0,  80.9, 237., 83.9, 395., 349., 366.),
        ( 6, 187, 138, 152,  88, 0.635, -0.36, 2.5, 289.0, 117.0, 234., 82.9, 384., 332., 352.),
        ( 8, 141, 104, 115,  67, 0.847, -0.35, 2.7, 322.0, 117.0, 231., 82.4, 381., 323., 339.),
        (10, 112,  82,  91,  53, 1.06,  -0.35, 2.6, 286.0, 103.0, 229., 82.2, 370., 317., 335.),
        (12,  93,  68,  77,  45, 1.27,  -0.35, 2.8, 319.0, 134.0, 226., 80.6, 354., 308., 328.),
        (14,  80,  58,  65,  38, 1.48,  -0.35, 2.8, 281.0, 117.0, 228., 81.2, 342., 306., 327.),
        (16,  70,  52,  58,  34, 1.69,  -0.35, 2.9, 307.0, 161.0, 225., 80.0, 348., 304., 322.),
    ]
    d_hs_list = []
    area_fracs = []
    for b, nx, ny, vnx, vny, sc, fz_f0, F0_19, odh, odz, mdh, mdz, cfit, xtr, femq in derosa_rows:
        A_full_cm2 = (nx * sc * 1e8) * (ny * sc * 1e8)
        area_frac = (vnx * vny) / (nx * ny)
        area_fracs.append(area_frac)
        B_rms = np.sqrt(8.0 * np.pi * (F0_19 * 1e24) / A_full_cm2)
        Bh_rms = B_rms * np.sqrt(0.5 * (1.0 + fz_f0))
        eps_F = np.sqrt((1.0 - fz_f0) / (1.0 + fz_f0)) - 1.0
        d_hs = Bh_rms * eps_F
        d_hs_list.append(d_hs)
        if b in (2, 8, 16):
            print(f"  Bin {b:2d}: A_V/A_full={100*area_frac:4.1f}% | full-FOV B_rms={B_rms:5.1f} G, eps_F={100*eps_F:4.1f}%, "
                  f"HS ref scale d_min^HS(full)={d_hs:5.1f} G vs Table 3 Dh={min(xtr,cfit,femq,odh,mdh):.0f}-{max(xtr,cfit,femq,odh):.0f} G")
    print(f"  Summary across Bins 2-16: full-FOV HS scale = {min(d_hs_list):.1f}-{max(d_hs_list):.1f} G (footprint ratio A_V/A_full = {100*min(area_fracs):.1f}%-{100*max(area_fracs):.1f}%);")
    print("  NOT a rigorous lower bound on Table 3 changes due to unmeasured Fz_ext and Table 1 vs Table 3 area mismatch.")

    # 4e. Multi-Height Spectral Stabilization & Direct Numerical Verification of Cauchy vs 2-Point BVP
    print("\n[4e] Multi-Height Spectral Error Collapse (Cauchy vs 2-pt Vector BVP) & LOS-vs-Vector Fisher Ratio:")
    z_grid = np.linspace(0.0, 1.0, 2001)
    for kz1 in [0.25, 0.50, 1.00, 1.50, 2.00]:
        s = 0.45; gam = np.sqrt(1.0 - s**2); kap_z1 = gam * kz1
        I_ratio = (s * kz1 / (gam + s**2 * kz1))**2
        num_cf = (1.0 / np.tanh(kap_z1)) - kap_z1 / (np.sinh(kap_z1)**2)
        den_cf = 0.5 * np.sinh(2.0 * kap_z1) + kap_z1
        R_cf = num_cf / den_cf
        u_2pt = np.sinh(kap_z1 * (1.0 - z_grid)) / np.sinh(kap_z1)
        u_cauchy = np.cosh(kap_z1 * z_grid)
        R_num = np.trapezoid(u_2pt**2, z_grid) / np.trapezoid(u_cauchy**2, z_grid)
        assert abs(R_cf - R_num) / R_cf < 1e-5
        print(f"  k*z1={kz1:4.2f} (s=0.45): I_vec/I_LOS = {1/I_ratio:5.1f}x | 2-pt/Cauchy noise var = {R_cf:.4f} ({1/R_cf:5.1f}x collapse, quad err={abs(R_cf-R_num)/R_cf:.1e})")
    print("[PASS] Module 4: Pillar 2 toroidal dominance, finite-box Maxwell stress, DeRosa caveats & spectral stabilization verified.")


# =============================================================================
# MODULE 5: Pillar 3 — Verbatim Emslie+2012 (38 SEEs, All 12 Table 3 Rows),
#           Phenomenological Two-Channel Closure Discrepancy Audit,
#           Catalog Normalization Diagnostics, Chen+2020b EOVSA
# =============================================================================
def run_module5_pillar3(L_H_64, L_H_48, ll_wt_drops):
    print("\n" + "=" * 78)
    print("MODULE 5: PILLAR 3 — EMSLIE (2012) 38 SEEs, CLOSURE DISCREPANCY & DIAGNOSTICS")
    print("=" * 78)

    emslie = [
        ( 1, "M5.1", 0.043,  1.2,  13.0, None, None, None,   17.0,   5.6,  6.3, 0.13, 1200.0),
        ( 2, "X1.5", 1.2,   38.0, 150.0, 13.0, 20.0, None,  230.0, 160.0,  5.0, 23.0,  660.0),
        ( 3, "C5.0", 0.048,  5.6,   9.0, None, None, None,   84.0,  45.0, 10.0,  2.7,  260.0),
        ( 4, "X3.0", 0.31,   6.4,  44.0,  2.2,  3.6, None,  160.0,  76.0, 10.0,  3.8, 1500.0),
        ( 5, "X3.3", 1.5,   26.0, 210.0, None, None, None,  260.0, 170.0, None, None,   None),
        ( 6, "X4.8", 1.2,   19.0, 150.0,  2.5, 32.0, 39.0,  260.0, 150.0, 20.0, 30.0, 2000.0),
        ( 7, "X3.1", 1.1,   24.0, 160.0,  5.9, 11.0, None,  210.0, 130.0, 16.0,  3.9, 2500.0),
        ( 8, "M4.6", 0.11,   5.0,   8.0,  1.3, 60.0, None,  180.0, 110.0, 20.0, 0.51,  550.0),
        ( 9, "X1.4", 0.16,   3.6,  16.0,  2.8,  7.4, 0.19,   None,  None, None, None,  260.0),
        (10, "M6.9", 0.21,   4.6,  17.0,  2.4,  4.6,  6.7,   None,  None, None, None,  140.0),
        (11, "X1.2", 1.2,   31.0,  88.0, None, None, None,  240.0, 130.0, 32.0, 0.75, 1700.0),
        (12, "X17",  4.4,   68.0, 362.0, 19.0, 56.0,190.0, 1200.0, 850.0, 63.0, 43.0, 2900.0),
        (13, "X10",  1.9,   31.0, 137.0, 11.0,110.0, 30.0,  340.0, 220.0, 25.0,  9.7, 2900.0),
        (14, "X8.3", 1.8,   24.0, 130.0,  9.3,130.0, 68.0,  270.0, 200.0, 10.0,  9.3, 2800.0),
        (15, "X3.9", 1.1,   17.0,  97.0,  2.4,120.0,  3.1,   None,  None, None, None,  780.0),
        (16, "X28",  4.8,   72.0, 426.0,  3.1, 21.0, None,  610.0, 410.0, 25.0,  5.3, 2800.0),
        (17, "X1.6", 0.16,   4.1,   8.0, 0.93, 42.0,  0.1,   None,  None, None, None,  820.0),
        (18, "M7.1", 0.069,  1.3,  10.0, None, None, None,   None,  None, None,  2.9, 2300.0),
        (19, "X2.0", 0.32,   5.0,  56.0,  3.0, 43.0, None,  220.0, 130.0, 25.0,  4.2,  610.0),
        (20, "X2.5", 0.32,   7.7,  15.0,  2.0, 20.0,  3.4,  230.0, 180.0, 16.0,  2.4,  610.0),
        (21, "X1.2", 0.23,   4.7,  23.0,  5.0, 32.0, None,   None,  None, None, None, 1500.0),
        (22, "X2.6", 1.3,   22.0,  78.0,  7.1, 63.0, 15.0,  730.0, 540.0, None, None, 1600.0),
        (23, "X3.8", 1.8,   34.0, 150.0, 17.0, 48.0, 13.0, 1000.0, 730.0, 50.0, 11.0, 1600.0),
        (24, "X1.3", 0.43,   7.0,  54.0,  5.9, 82.0, 29.0,   None,  None, None, None, 1600.0),
        (25, "X7.1", 2.9,   43.0, 150.0, 10.0, 25.0,120.0,   47.0,  34.4,  2.0,  7.8, 1600.0),
        (26, "M8.0", 0.44,  14.0,  49.0,  3.1, 13.0, None,   39.0,  22.0,  4.0,  7.3,  400.0),
        (27, "X1.2", 0.64,  12.0,  87.0,  4.3, 24.0, None,  100.0,  66.0,  6.3,  2.9,  310.0),
        (28, "M3.7", 0.16,   4.5,  30.0,  1.3, 12.0, None,  100.0,  62.0, 10.0, None,  310.0),
        (29, "M5.6", 0.34,   9.8,  35.0,  3.2,  6.3, None,  110.0,  76.0, 10.0,  6.4,  390.0),
        (30, "M6.4", 0.050,  1.2,  11.0,  1.1, 16.0,  1.9,   None,  None, None, None,  110.0),
        (31, "X17",  4.9,   68.0, 322.0,  5.6, 10.0,  0.7,   None,  None, None, None, 1400.0),
        (32, "X6.2", 3.1,   44.0, 250.0,  7.9,120.0,  1.7,   None,  None, None, None, 1300.0),
        (33, "X2.1", 0.99,  17.0,  82.0,  6.0, 13.0,  1.0,   None,  None, None, None, 1300.0),
        (34, "X1.5", 1.1,   25.0,  85.0, None, None, None,  330.0, 200.0, 32.0,  3.0, 1400.0),
        (35, "X1.7", 0.23,   4.7,  21.0,  2.3, 32.0,  0.1,   None,  None, None, None, 1400.0),
        (36, "X9.0", 1.4,   19.0,  92.0,  5.1,360.0,  4.5,   None,  None, None, None,  400.0),
        (37, "X6.5", 1.1,   18.0,  59.0,  6.8, 40.0, 36.0,   None,  None, None, None,  410.0),
        (38, "X3.0", 1.1,   17.0,  75.0,  4.8, 13.0, 14.0,   74.0,  44.0,  6.3,  3.2,  570.0),
    ]
    lim_peak = {4, 12, 16, 31, 32, 36}
    lim_elec = {4, 12, 16, 31, 32, 36}
    lim_ion = {12, 17, 30, 31, 32, 35, 36}
    lim_sep = {6}

    def centroid(pairs):
        xs = np.array([p[0] for p in pairs]); ys = np.array([p[1] for p in pairs])
        X = 10.0**np.mean(np.log10(xs)); Y = 10.0**np.mean(np.log10(ys))
        rho, _ = spearmanr(xs, ys)
        return len(xs), X, Y, Y / X, rho

    checks = [
        ("1a T-rad vs SXR",   [(e[3], e[2]) for e in emslie], 38, 0.05, 0.01),
        ("1b Peak vs T-rad",  [(e[5], e[3]) for e in emslie if e[5] and e[0] not in lim_peak], 26, 2.7, 0.15),
        ("1c (e+i) vs Peak",  [(e[6] + (e[7] if (e[7] and e[0] not in lim_ion) else 0.0), e[5]) for e in emslie if e[6] and e[0] not in lim_elec], 26, 0.11, 0.02),
        ("1d (e+i) vs T-rad", [(e[6] + (e[7] if (e[7] and e[0] not in lim_ion) else 0.0), e[3]) for e in emslie if e[6] and e[0] not in lim_elec], 26, 0.31, 0.02),
        ("2a Elec vs Ion",    [(e[6], e[7]) for e in emslie if e[6] and e[7] and e[0] not in lim_elec and e[0] not in lim_ion], 14, 0.34, 0.02),
        ("2b SW-KE vs SEP",   [(e[9], e[11]) for e in emslie if e[9] and e[11] and e[0] not in lim_sep], 20, 0.04, 0.01),
        ("2c Ion vs SEP",     [(e[7], e[11]) for e in emslie if e[7] and e[11] and e[0] not in lim_ion and e[0] not in lim_sep], 6, 0.27, 0.02),
        ("2d Mag vs Bol",     [(e[12], e[4]) for e in emslie if e[12]], 37, 0.06, 0.01),
        ("3a Mag vs CME",     [(e[12], e[8] + (e[10] or 0.0)) for e in emslie if e[12] and e[8]], 23, 0.19, 0.015),
        ("3b CME vs Bol",     [(e[8] + (e[10] or 0.0), e[4]) for e in emslie if e[8]], 24, 0.35, 0.015),
        ("3c Bol vs (e+i)",   [(e[4], e[6] + (e[7] if (e[7] and e[0] not in lim_ion) else 0.0)) for e in emslie if e[6] and e[0] not in lim_elec], 26, 0.71, 0.02),
        ("3d Bol vs T-rad",   [(e[4], e[3]) for e in emslie], 38, 0.21, 0.01),
    ]
    print("[5a] Verbatim Emslie+2012 Table 1 -> ALL 12 Table 3 Centroids Verification:")
    for label, pairs, n_pub, R_pub, tol in checks:
        n, X, Y, R, rho = centroid(pairs)
        assert n == n_pub and abs(R - R_pub) <= tol, f"Mismatch in {label}: N={n} ({n_pub}), R={R:.3f} ({R_pub})"
        print(f"  {label:18s}: N={n:2d} (pub {n_pub:2d}) | X={X:6.1f}, Y={Y:5.1f} | R={R:.3f} (pub {R_pub:.2f}) | rho={rho:.2f}")
    _, _, _, R3a_geom, rho3a_geom = centroid([(e[12], (np.sqrt(15.0 * 79.0) if e[0] == 25 else e[8]) + (e[10] or 0.0)) for e in emslie if e[12] and e[8]])
    print(f"  Event 25 geometric-midpoint sensitivity (3a Mag vs CME): R={R3a_geom:.3f}, rho={rho3a_geom:.2f} (pub R=0.19, rho=0.68)")

    tot_f, cme_f, bol_f, cme_bol = [], [], [], []
    for e in emslie:
        if e[12] and e[8]:
            ec = e[8] + (e[10] or 0.0); eb = e[4]; em = e[12]
            tot_f.append((ec + eb) / em); cme_f.append(ec / em); bol_f.append(eb / em); cme_bol.append(ec / eb)
    gm_tot = 10.0**np.mean(np.log10(tot_f))
    gm_cme = 10.0**np.mean(np.log10(cme_f))
    gm_bol = 10.0**np.mean(np.log10(bol_f))
    gm_ratio = 10.0**np.mean(np.log10(cme_bol))
    assert np.max(tot_f) < 1.0
    print(f"\n[5b] 23 Complete Emslie+2012 SEEs: (E_CME+E_bol)/E_free geom={gm_tot:.3f}, med={np.median(tot_f):.3f}, max={np.max(tot_f):.3f} < 1.0")
    print(f"     E_CME/E_free={gm_cme:.3f}, E_bol/E_free={gm_bol:.3f}, E_CME/E_bol={gm_ratio:.2f} (E_CME/(E_CME+E_bol)={10**np.mean(np.log10([c/(c+b) for c,b in zip(cme_f,bol_f)])):.3f})")

    # 5c. Simplified Two-Channel Phenomenological Closure vs. Observed Flare/CME Averages
    # NOTE (Revision Round 2): Confined-flare agreement (5.45% at f_H=0) is BY CALIBRATION to the midpoint
    # of Thalmann+25 (5.2+-2.5%) and Moraitis+25 (5.7+-2.1%). Against observed eruptive M5+ averages, the
    # closure OVERPREDICTS total free-energy release by +5.0 to +9.9 pp (+1.0 to +5.5 sigma), so the prior
    # claim that this closure reconciles these eruptive-flare datasets is WITHDRAWN.
    L_H = L_H_64
    dE_rec_base = 0.0545  # calibrated midpoint of 5.2% (Thalmann+25) and 5.7% (Moraitis+25) confined means
    zeta_rec = dE_rec_base / (1.0 - L_H)
    chi_mech = 0.75
    print(f"\n[5c] Simplified Two-Channel Phenomenological Closure vs. Observed Averages (Side-by-Side Audit):")
    print(f"     Model params: Low & Lou L_H={L_H:.5f} (N=64; N=48 L_H={L_H_48:.5f}), CALIBRATED dE_rec/Ef=5.45% (zeta_rec={zeta_rec:.4f}), chi_mech={chi_mech:.2f} [0.65-0.85].")
    print("     Quadratic WT: dE_tot^q = 5.45% + L_H*(2f-f^2). Exact Low & Lou WT (N=48): dE_tot^LL = 5.45% + dE_WT^LL(f).")
    print("  f_H    dE_WT^q  dE_tot^q   dE_WT^LL  dE_tot^LL   Obs dEf/Ef        Diff(Quad)          Diff(Exact LL)       E_CME^q [0.65-0.85]  E_CME^LL [0.65-0.85]  Benchmark")
    closure_cases = [
        (0.000, None,  None,  "Confined baseline (f_H=0, CALIBRATED to 5.2-5.7% midpoint)"),
        (0.014, 0.052, 0.025, "Thalmann+25 confined mean (arXiv:2501.05116, f_H=1.4+-1.9%)"),
        (0.023, 0.057, 0.021, "Moraitis+25 confined mean (arXiv:2509.19864, f_H=2.3+-1.3%, med 6.5%)"),
        (0.115, 0.133, 0.050, "Thalmann+25 eruptive mean (arXiv:2501.05116, f_H=11.5+-5.0%)"),
        (0.130, 0.122, 0.018, "Moraitis+25 eruptive mean (arXiv:2509.19864, f_H=13.0+-2.8%, med 13.7%)"),
        (0.200, gm_tot, None, "Emslie+12 23 SEEs (f_H unmeasured; obs CME=19.7%, Bol=6.7%, sum=28.6%, med=37.8%)"),
    ]
    closure_out = {}
    for f_H, obs_mean, obs_sig, desc in closure_cases:
        dE_WT_q = L_H * (2.0 * f_H - f_H**2)
        dE_WT_ll = ll_wt_drops[f_H]
        dE_tot_q = dE_rec_base + dE_WT_q
        dE_tot_ll = dE_rec_base + dE_WT_ll
        E_cme_q = chi_mech * dE_WT_q
        E_cme_ll = chi_mech * dE_WT_ll
        cme_q_lo, cme_q_hi = 0.65 * dE_WT_q, 0.85 * dE_WT_q
        cme_ll_lo, cme_ll_hi = 0.65 * dE_WT_ll, 0.85 * dE_WT_ll
        closure_out[f_H] = (dE_WT_q, dE_tot_q, dE_WT_ll, dE_tot_ll, E_cme_q, E_cme_ll)

        if obs_mean is None:
            obs_s = "5.2-5.7% (cal)"
            dq_s = "calibrated (0.0 pp)"
            dll_s = "calibrated (0.0 pp)"
        elif obs_sig is not None:
            obs_s = f"{100*obs_mean:4.1f}+-{100*obs_sig:3.1f}%"
            dq_pp = 100.0 * (dE_tot_q - obs_mean)
            dll_pp = 100.0 * (dE_tot_ll - obs_mean)
            dq_sig = (dE_tot_q - obs_mean) / obs_sig
            dll_sig = (dE_tot_ll - obs_mean) / obs_sig
            dq_s = f"{dq_pp:+6.2f} pp ({dq_sig:+5.2f}s)"
            dll_s = f"{dll_pp:+6.2f} pp ({dll_sig:+5.2f}s)"
        else:
            obs_s = f"{100*obs_mean:4.1f}% (sum)"
            dq_s = f"{100*(dE_tot_q - obs_mean):+6.2f} pp (sum)"
            dll_s = f"{100*(dE_tot_ll - obs_mean):+6.2f} pp (sum)"

        print(f"  {f_H:5.3f}   {100*dE_WT_q:5.2f}%   {100*dE_tot_q:6.2f}%    {100*dE_WT_ll:5.2f}%    {100*dE_tot_ll:6.2f}%   "
              f"{obs_s:14s}   {dq_s:19s}  {dll_s:19s}  "
              f"{100*E_cme_q:5.2f}% [{100*cme_q_lo:4.1f}-{100*cme_q_hi:4.1f}%]  "
              f"{100*E_cme_ll:5.2f}% [{100*cme_ll_lo:4.1f}-{100*cme_ll_hi:4.1f}%]  {desc}")

    # Explicit assertions verifying the exact overprediction discrepancies & Emslie f_H~0.20 release
    assert abs(closure_out[0.115][1] - 0.2026) < 5e-4 and abs(closure_out[0.115][3] - 0.1824) < 5e-4
    assert abs(closure_out[0.130][1] - 0.2206) < 5e-4 and abs(closure_out[0.130][3] - 0.1985) < 5e-4
    assert abs(closure_out[0.200][1] - 0.3004) < 5e-4 and abs(closure_out[0.200][3] - 0.2716) < 5e-4
    assert (closure_out[0.115][1] - 0.133) > 0.069 and (closure_out[0.115][3] - 0.133) > 0.049
    assert (closure_out[0.130][1] - 0.122) / 0.018 > 5.4 and (closure_out[0.130][3] - 0.122) / 0.018 > 4.2
    # Check grid-scaling difference between N=48 L_H and N=64 L_H on exact LL curve (<0.04 pp)
    max_n48_n64_shift = max(abs(ll_wt_drops[f] * (1.0 - L_H_64 / L_H_48)) for f in (0.115, 0.130, 0.200))
    assert max_n48_n64_shift < 5e-4
    # Diagnostic: effective L_H needed to match observed eruptive means at fixed 5.45% rec (for physical discussion)
    LH_eff_th = (0.133 - dE_rec_base) / (2.0 * 0.115 - 0.115**2)
    LH_eff_mo = (0.122 - dE_rec_base) / (2.0 * 0.130 - 0.130**2)
    # Exact CME/E_bol ratios at f_H = 0.115, 0.130, 0.200
    r_cme_bol_20_q = closure_out[0.200][4] / dE_rec_base
    r_cme_bol_20_ll = closure_out[0.200][5] / dE_rec_base
    print(f"  Discrepancy summary: At f_H=0.115 (Thalmann+25, obs 13.3+-5.0%), model overpredicts by +{100*(closure_out[0.115][1]-0.133):.2f} pp (quad) / +{100*(closure_out[0.115][3]-0.133):.2f} pp (exact LL).")
    print(f"                       At f_H=0.130 (Moraitis+25, obs 12.2+-1.8%), model overpredicts by +{100*(closure_out[0.130][1]-0.122):.2f} pp (+{(closure_out[0.130][1]-0.122)/0.018:.2f}s, quad) / +{100*(closure_out[0.130][3]-0.122):.2f} pp (+{(closure_out[0.130][3]-0.122)/0.018:.2f}s, exact LL).")
    print(f"                       At f_H=0.200 (assumed for Emslie+12), E_CME/E_bol = {r_cme_bol_20_q:.2f} (quad) / {r_cme_bol_20_ll:.2f} (exact LL) vs obs 2.95, with total release 30.04% (quad) / 27.16% (exact LL).")
    print(f"  Physical diagnostic: Matching observed M5+ means with fixed 5.45% rec would require effective L_H = {LH_eff_th:.3f} (Thalmann+25) / {LH_eff_mo:.3f} (Moraitis+25) vs Low & Lou L_H = {L_H:.3f},")
    print(f"                       or partial relaxation onto the post-CME WT floor (N=48->64 scaling shift on exact LL curve <= {100*max_n48_n64_shift:.3f} pp).")

    # 5d. Catalog-Normalization & Cutoff-Scaling Diagnostics (Emslie+12 <-> Aschwanden+16/17 <-> Warmuth & Mann 2020)
    print("\n[5d] Catalog-Normalization & Cutoff-Scaling Diagnostics (Emslie+12 <-> Aschwanden+16/17 <-> Warmuth & Mann 2020):")
    e_co, e_wt = 21.0, 6.2
    delta_eff = 2.0 + np.log(41.0) / np.log(e_co / e_wt)
    assert abs(delta_eff - 5.04) < 0.02
    e_c_min = e_co * (0.12)**(1.0 / (delta_eff - 2.0))
    _, _, _, R_tr_pk, _ = centroid([(e[5], e[3]) for e in emslie if e[5] and e[0] not in lim_peak])
    _, _, _, R_bol_tr, _ = centroid([(e[3], e[4]) for e in emslie if e[5] and e[0] not in lim_peak])
    _, _, _, R_bol_pk, _ = centroid([(e[5], e[4]) for e in emslie if e[5] and e[0] not in lim_peak])
    assert abs(R_tr_pk * R_bol_tr - R_bol_pk) / R_bol_pk < 1e-12
    print(f"  1) Denominator: Emslie normalizes to total E_free; Aschwanden to Delta E_free (~{gm_tot:.3f}*E_free => {1/gm_tot:.2f}x boost).")
    print(f"  2) Cutoff scaling: Aschwanden Paper III E_wt/E_co = 0.41/0.01 = 41 at e_co=21, e_wt=6.2 keV => delta={delta_eff:.2f} (gamma={delta_eff-1:.2f} vs Paper III gamma~4).")
    print(f"     Warm-target T_e scaling (e_wt ~ T_e): raising T_e from 8.6 MK to 15-25 MK scales E_nt by {(8.6/15)**(delta_eff-2):.3f}x-{(8.6/25)**(delta_eff-2):.3f}x.")
    print(f"     Strict conservation E_nt(e_c) <= Delta E_rec sets hard lower bound e_c >= {e_c_min:.1f} keV (for E_nt(21 keV)/Delta E_rec = 0.12, delta=5.04).")
    print(f"  3) Thermal/Bolometric (matched 26-event sample): E_bol/E_peak = {R_bol_pk:.2f} (= E_T-rad/E_peak [{R_tr_pk:.2f}] x E_bol/E_T-rad [{R_bol_tr:.2f}]) vs Aschwanden E_bol/E_th = 1.14.")

    # 5e. Direct EOVSA Coronal Microwave RCS Benchmark (Chen et al. 2020b, arXiv:2005.12757)
    print("\n[5e] Direct Coronal Microwave RCS Poynting Flux (Chen+2020b, Nature Astron. 4, 1140, verbatim l_y=40 Mm, l_z=10 Mm):")
    v_in = 1.0e7
    A_two_sided = 2.0 * (4.0e9) * (1.0e9)
    for B_G in [300.0, 400.0, 500.0]:
        S_in = v_in * B_G**2 / (4.0 * np.pi)
        P_in = S_in * A_two_sided
        E_3m = P_in * 180.0
        assert 5e10 <= S_in <= 3e11 and 1e29 <= P_in <= 3e30
        print(f"  B={B_G:3.0f} G, v_in=100 km/s: S_in={S_in:.2e} erg/cm^2/s | P_in(2*l_y*l_z=8e18 cm^2)={P_in:.2e} erg/s | E(180s)={E_3m:.2e} erg")
    print("[PASS] Module 5: All 38 Emslie events (12 Table 3 rows), closure discrepancy audit, catalog diagnostics & EOVSA RCS verified.")


def main():
    run_module1_spherical_shell()
    lam1_cube = run_module2_cartesian_box()
    saved_64, L_H64, L_H48, ll_wt_drops, ll_params = run_module3_lowlou_and_ars(lam1_cube)
    run_module4_pillar2(saved_64, ll_params)
    run_module5_pillar3(L_H64, L_H48, ll_wt_drops)
    elapsed = time.time() - T0_GLOBAL
    print("\n" + "=" * 78)
    print(f"ALL 5 VERIFICATION MODULES PASSED (exit 0) in {elapsed:.2f} s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
